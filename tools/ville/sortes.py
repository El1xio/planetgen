"""What the generator can make: number of the kind in the program (CityForm), size in metres, height of the
roofs round it (blocks only: how deep its streets are), most triangles near, middle and far, the finest cut
for the shade, how high the blocks across the street hide the foot of what is not a block (croute; "air": it
flies, "mur": it hangs on a wall), whether people walk on it (marche: nothing there is too small), and the
parameters of its recipe (a function of the same name in recettes.py)."""

BLOC, TOUR, REPERE = (16000, 2000, 220), (14000, 2000, 220), (26000, 3000, 300)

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
}
