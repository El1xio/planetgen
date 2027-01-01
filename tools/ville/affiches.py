"""Les affiches de l'empire sur les panneaux de secteur de l'écuménopole à plancher : ce que ground_city_posters.wgsl lit.
    python tools/ville/affiches.py (Python ordinaire, avec numpy et Pillow ; police EB Garamond installée, licence OFL)
Écrit assets/plancher-affiches.png, deux feuilles de 1024 x 1024 l'une sous l'autre, et shaders/city_roman.wgsl, la chasse des lettres.
Première feuille, quatre dessins, un par couleur, chacun un champ de distances étroit (PORTEE points de part et d'autre du bord) :
- rouge et vert, les capitales et les chiffres romains, vingt cases de 256 x 204 par couleur ; en bas du vert, l'aigle en petit, à
  champ large, pour son ombre portée ;
- bleu, l'aigle, puis les trois devises ; transparence, le soleil.
Seconde feuille : un soldat et sa lance, trois fois côte à côte, en couleurs (multipliées par leur opacité).
Les emblèmes (affiches/aigle.png, affiches/soleil.png) sont ceux de l'utilisateur."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "..", "..", "crates", "planetgen-render", "src")
POLICES = (r"C:\Windows\Fonts", os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts"))
POLICE = next(p for p in (os.path.join(d, "EBGaramond-VariableFont_wght.ttf") for d in POLICES) if os.path.exists(p))
GRAS = 800
COTE, FIN, PORTEE = 1024, 4, 4
SUITE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
# Une lettre : points par cadratin, sa marge à gauche, sa ligne de pied, dans une case de 256 x 204.
CORPS, MARGE, PIED = 196, 24, 146
DEVISES = ("MALIGAR MALITIA VORTUM", "MALITA NA FERRI", "VIVE L'IMPÉRATRICE !")
# Les devises : points par unité de l'affiche (640 x 1920), première rangée, hauteur d'une rangée, ligne de pied.
NET, RANG, HAUT, LIGNE = 1.8, 612, 88, 70


def police(corps):
    p = ImageFont.truetype(POLICE, corps)
    p.set_variation_by_axes([GRAS])
    return p


def champ(plein, portee=PORTEE, fin=FIN):
    """D'un dessin `fin` fois trop grand, le champ de distances : 0,5 au bord, plus dedans."""
    r = portee * fin
    def loin(m):
        g = np.where(m, 0, r + 1).astype(np.int32)
        for _ in range(r):
            g[1:] = np.minimum(g[1:], g[:-1] + 1)
            g[:-1] = np.minimum(g[:-1], g[1:] + 1)
        b = g * g
        for k in range(1, r + 1):
            b[:, k:] = np.minimum(b[:, k:], g[:, :-k] ** 2 + k * k)
            b[:, :-k] = np.minimum(b[:, :-k], g[:, k:] ** 2 + k * k)
        return np.sqrt(b)
    d = np.clip((loin(~plein) - loin(plein)) / r, -1, 1)
    h, w = d.shape
    return .5 + .5 * d.reshape(h // fin, fin, w // fin, fin).mean((1, 3))


def embleme(nom, large):
    im = Image.open(os.path.join(ICI, "affiches", nom))
    return im.resize((round(large * FIN), round(large * FIN * im.height / im.width)), Image.LANCZOS)


def feuille():
    n = COTE * FIN
    dessins = [Image.new("L", (n, n)) for _ in range(4)]
    romaine = police(CORPS * FIN)
    chasses = []
    for k, c in enumerate(SUITE):
        x, y = k % 20 % 4 * 256 + MARGE, k % 20 // 4 * 204 + PIED
        ImageDraw.Draw(dessins[k // 20]).text((x * FIN, y * FIN), c, 255, romaine, anchor="ls")
        g, h, d, b = romaine.getbbox(c, anchor="ls")
        assert g > -(MARGE - 5) * FIN and d < (256 - MARGE - 5) * FIN and h > -(PIED - 5) * FIN and b < (204 - PIED - 5) * FIN, (c, g, h, d, b)
        chasses.append(romaine.getlength(c) / CORPS / FIN)
    aigle = embleme("aigle.png", 1008)
    assert aigle.height < (RANG - 12) * FIN, aigle.size
    dessins[2].paste(aigle, (8 * FIN, 4 * FIN))
    for k, t in enumerate(DEVISES):
        # (Réduite, pas écrasée, quand elle est longue : 552 unités au plus.)
        corps = 44
        while True:
            p = police(round(corps * NET * FIN))
            pas = corps * .15 * NET * FIN
            large = sum(p.getlength(c) + pas for c in t) - pas
            if large <= 552 * NET * FIN:
                break
            corps -= 1
        x = (n - large) / 2
        for c in t:
            ImageDraw.Draw(dessins[2]).text((x, (RANG + k * HAUT + LIGNE) * FIN), c, 255, p, anchor="ls")
            x += p.getlength(c) + pas
    s = embleme("soleil.png", 1008)
    dessins[3].paste(s, (8 * FIN, (n - s.height) // 2))
    f = np.stack([champ(np.asarray(d) > 127) for d in dessins], 2)
    # L'aigle de l'ombre : 200 points de large au milieu de 340 x 204, champ de 64 points.
    petit = Image.new("L", (340 * 2, 204 * 2))
    a = Image.open(os.path.join(ICI, "affiches", "aigle.png"))
    a = a.resize((400, round(400 * a.height / a.width)), Image.LANCZOS)
    petit.paste(a, (140, 204 - a.height // 2))
    f[816:1020, :340, 1] = champ(np.asarray(petit) > 127, 64, 2)
    return f, chasses, aigle.height / aigle.width


def soldat():
    """Trois soldats sur 1024 points ; un soldat tient en 104 * 190 / 196 unités, ses pieds à la ligne 1016."""
    k = 2
    u = COTE * k / 3 / (104 * 190 / 196)
    CR, P3, P4, SO, LA, NO, RO = ("#ebe3cf", "#a89f8b", "#5d564b", "#332d26", "#8d8472", "#0e0c0b", "#9c1213")
    im = Image.new("RGBA", (COTE * k, COTE * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for n in range(-1, 5):
        x0 = (n - .5 + .5) * COTE * k / 3 + COTE * k / 6 * 1
        def poly(p, c, m=1):
            d.polygon([(x0 + m * a * u, 1016 * k + b * u) for a, b in p], c)
        for m, c in ((-1, P4), (1, SO)):
            poly([(5, -82), (25, -82), (25, 0), (5, 0)], c, m)
        for p, g, r in (([(0, -148), (-17, -146), (-40, -132), (-34, -76), (0, -70)], P3, SO), ([(-14, -146), (-44, -138), (-50, -112), (-30, -118)], CR, P4),
                        ([(-48, -114), (-34, -116), (-32, -74), (-44, -72)], P3, SO), ([(0, -200), (-15, -194), (-21, -176), (-18, -150), (-7, -140), (0, -138)], CR, P4)):
            poly(p, g)
            poly(p, r, -1)
        poly([(-21, -178), (0, -183), (21, -178), (20, -170), (5, -170), (0, -160), (-5, -170), (-20, -170)], NO)
        poly([(-3, -212), (3, -212), (3, -182), (-3, -182)], RO)
        poly([(41, -262), (46, -262), (46, 0), (41, 0)], LA)
        poly([(43.5, -292), (36, -262), (51, -262)], CR)
    a = np.asarray(im).astype(float) / 255
    a[..., :3] *= a[..., 3:]
    return a.reshape(COTE, k, COTE, k, 4).mean((1, 3))


if __name__ == "__main__":
    f, chasses, aigle = feuille()
    tout = np.concatenate([f, soldat()])
    Image.fromarray(np.uint8(np.round(tout * 255)), "RGBA").save(os.path.join(SRC, "assets", "plancher-affiches.png"), optimize=True)
    with open(os.path.join(SRC, "shaders", "city_roman.wgsl"), "w", encoding="utf-8", newline="\n") as s:
        s.write("// Written by tools/ville/affiches.py: how far each roman capital and digit goes, in parts of its body; how tall the eagle is for its width.\n")
        s.write("const ROMAN: array<f32, 36> = array<f32, 36>(%s);\nconst EAGLE: f32 = %.4f;\n" % (", ".join("%.4f" % c for c in chasses), aigle))
    print(tout.shape, aigle, dict(zip(SUITE, (round(c, 2) for c in chasses))))
