"""What the generator can make: number of the kind in the program (CityForm), size in metres, height of the
roofs round it (blocks only: how deep its streets are), most triangles near, middle and far, the finest cut
for the shade, how high the blocks across the street hide the foot of what is not a block (croute; "air": it
flies, "mur": it hangs on a wall), whether people walk on it (marche: nothing there is too small), and the
parameters of its recipe (a function of the same name in recettes.py)."""

BLOC, TOUR, REPERE, MASSIF = (16000, 2000, 220), (14000, 2000, 220), (26000, 3000, 300), (18000, 2400, 260)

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
    "speeder": dict(numero=14, large=7, haut=2, toits=None, croute="air", triangles=(1200, 230, 12), fin=0.3, params={}),
    "barge": dict(numero=15, large=45, haut=10, toits=None, croute="air", triangles=(1200, 200, 12), fin=0.9, params={}),
    "mast": dict(numero=16, large=1.2, haut=14, toits=None, triangles=(1200, 100, 16), fin=0.4, params={}),
    "bridge": dict(numero=17, large=40, haut=9, toits=None, croute="air", triangles=(1500, 120, 12), fin=0.8, params={}),
    "rail": dict(numero=18, large=8, haut=1.3, toits=None, triangles=(800, 60, 12), fin=0.4, params={}),
    "statue": dict(numero=19, large=5, haut=16, toits=None, triangles=(1500, 200, 24), fin=0.4, params={}),
    "ledge": dict(numero=22, large=46, haut=12, toits=None, croute="mur", triangles=(3000, 260, 44), fin=0.8, params={}),
    "steps": dict(numero=23, large=40, haut=4, toits=None, marche=True, triangles=(1600, 160, 24), fin=0.6, params={}),
    "plaza": dict(numero=20, large=110, haut=90, toits=90, marche=True, triangles=(19000, 2000, 220), fin=0.9, params={}),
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
    # What gives the quarters of a city each a face of its own (recettes_<style>_quartiers.py): the port, industry, the old
    # town, gardens; the seat of power, homes, games. Blocks first, then towers, then the great ones.
    "port1": dict(numero=50, large=110, haut=70, toits=45, triangles=BLOC, fin=1.6, params={}),
    "port2": dict(numero=51, large=110, haut=80, toits=52, triangles=BLOC, fin=1.6, params={}),
    "cuves": dict(numero=52, large=110, haut=80, toits=48, triangles=BLOC, fin=1.6, params={}),
    "vieux1": dict(numero=53, large=110, haut=75, toits=46, triangles=BLOC, fin=1.4, params={}),
    "vieux2": dict(numero=54, large=110, haut=65, toits=44, triangles=BLOC, fin=1.4, params={}),
    "parc": dict(numero=55, large=110, haut=95, toits=70, triangles=BLOC, fin=1.4, params={}),
    "vigie": dict(numero=56, large=90, haut=260, toits=None, croute=48, triangles=TOUR, fin=2.0, params={}),
    "centrale": dict(numero=57, large=240, haut=230, toits=None, croute=50, triangles=TOUR, fin=3.0, params={}),
    "cheminees": dict(numero=58, large=110, haut=420, toits=None, croute=52, triangles=TOUR, fin=2.5, params={}),
    "campanile": dict(numero=59, large=80, haut=380, toits=None, croute=60, triangles=TOUR, fin=2.0, params={}),
    "ruche": dict(numero=60, large=240, haut=290, toits=None, croute=72, triangles=MASSIF, fin=3.0, params={}),
    "palais": dict(numero=61, large=360, haut=190, toits=None, croute=60, triangles=REPERE, fin=5.0, params={}),
    "arene": dict(numero=62, large=320, haut=95, toits=None, croute=50, triangles=REPERE, fin=5.0, params={}),
    "parc2": dict(numero=63, large=110, haut=95, toits=70, triangles=BLOC, fin=1.4, params={}),
}

# Those that must go from the widest, at their foot, to the finest (silhouette.py): all towers.
TOURS = [n for n, s in SORTES.items() if s["triangles"] in (TOUR, MASSIF) or n == "nave"]
