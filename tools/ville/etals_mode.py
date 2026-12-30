"""Six commerces de mode et de soin de plus pour etals.py : baskets, bijoutier, maroquinier, coiffure, laverie, brocante. Chaque boutique est faite de
morceaux d'un mètre (MODULES, où sont aussi ceux des habits, du barbier, du tatoueur et des quatre cafés) et d'une pièce maîtresse. Les images (tableaux,
affiches, notices) sont dessinées par `images`, que Blender fait lancer par le Python de départ, le seul qui ait Pillow. Aucune vraie marque."""
import math
import os
import random
import subprocess
import sys
from types import SimpleNamespace

# (Set by the first Python, before Blender is started; Blender keeps what it finds.)
os.environ.setdefault("ETALS_PYTHON", sys.executable)
TAU = math.tau

METIERS = ["baskets", "bijoutier", "maroquinier", "coiffure", "laverie", "brocante"]
# (Twice as many: a first name for each, then a second.)
NOMS = [("#15171a", "#ff6a3d", "impact", "PAIRE UNIQUE"), ("#0e2f33", "#f0cf86", "georgiab", "À la Bonne Heure"), ("#5a2513", "#f6dfb4", "georgiaz", "Cuir & Compagnie"), ("#0d6a72", "#ffd1dc", "ariblk", "FOLLES MÈCHES"), ("#10245a", "#7ff0ff", "bahnschrift", "LAVERIE MINUIT"), ("#e2b43c", "#3a1626", "georgiab", "LE GRENIER DU PONT"),
        ("#e9e4d8", "#1b1c20", "bahnschrift", "LACETS DÉFAITS"), ("#3a1030", "#f2d6a0", "georgiaz", "Tic, Tac & Fils"), ("#1d3f38", "#e8b06a", "georgiab", "LA SELLERIE HAUTE"), ("#f2557f", "#fff3e0", "impact", "COUPE-COUPE"), ("#f3efe2", "#d2362a", "ariblk", "BULLES & TAMBOURS"), ("#2f4a63", "#f7dca4", "georgiaz", "Aux Choses Perdues")]
LAMPES = [((.95, .95, 1), .85), ((1, .80, .56), .85), ((1, .83, .62), .92), ((1, .88, .84), .92), ((.74, .88, 1), .60), ((1, .77, .52), .92)]
# Pieces a metre wide, for the shops made up at random: MODULES[trade] = dict(mur=[f], comptoir=[f], vitrine=[f], plafond=[f], vendeur=[f]), each f(r, x0, p).
MODULES = {}


# ---------------------------------------------------------------- outside of Blender: what is drawn

def basket_(d, x, y, e, c, c2, semelle="#f4efe2"):
    """A shoe from its side, `e` its half length."""
    from etals_rue import lisse
    P = lambda t: [(x + u * e, y + v * e) for u, v in t]
    d.polygon(P(lisse([(-.95, .30), (-.98, -.30), (-.80, -.52), (-.45, -.34), (-.12, -.66), (.12, -.50), (.42, -.12), (.86, .02), (1.0, .30)], n=6)), c)
    d.polygon(P([(-.97, .28), (-.97, -.12), (-.72, .02), (-.58, .28)]), c2), d.polygon(P([(.62, .28), (.70, .0), (.90, .06), (1.0, .28)]), c2), d.polygon(P([(-.14, -.60), (.10, -.44), (.40, -.08), (.28, .08), (-.02, -.20), (-.24, -.40)]), c2)
    d.polygon(P([(-.44, .16), (.10, -.06), (.02, .08), (.44, .12), (-.10, .24), (-.04, .10)]), "#1a1a1e")
    for i in range(4):
        d.line(P([(-.10 + i * .11, -.46 + i * .10), (.10 + i * .10, -.36 + i * .09)]), semelle, max(int(e * .055), 2))
    d.rounded_rectangle((x - 1.02 * e, y + .26 * e, x + 1.05 * e, y + .50 * e), .11 * e, semelle), d.rectangle((x - .98 * e, y + .36 * e, x + 1.0 * e, y + .40 * e), c2)


def tete_dessinee(d, x, y, e, peau, cheveu, coupe):
    """A face, flat, and its hair: 0 a square cut, 1 a crest, 2 a cloud, 3 waves."""
    from etals_rue import ell, lisse
    P = lambda t: [(x + u * e, y + v * e) for u, v in t]
    if coupe == 0:
        d.polygon(P(lisse([(-.86, .62), (-.92, -.3), (-.5, -1.02), (.5, -1.02), (.92, -.3), (.86, .62), (.5, .68), (-.5, .68)], n=6)), cheveu)
    elif coupe == 2:
        for i in range(17):
            t = math.pi * (.86 + 1.28 * i / 16)
            d.ellipse((x + .86 * e * math.cos(t) - .42 * e, y - .22 * e + .86 * e * math.sin(t) - .42 * e, x + .86 * e * math.cos(t) + .42 * e, y - .22 * e + .86 * e * math.sin(t) + .42 * e), cheveu)
    elif coupe == 3:
        d.polygon(P(lisse([(-.80, 1.2), (-1.02, .5), (-.84, .0), (-.92, -.6), (-.3, -1.08), (.6, -1.0), (.98, -.4), (.84, .1), (1.04, .6), (.78, 1.2), (.4, .8), (-.4, .8)], n=6)), cheveu)
    d.polygon(P([(-.20, .5), (.20, .5), (.24, 1.2), (-.24, 1.2)]), tuple(int(k * .8) for k in peau)), d.polygon(P(lisse(ell(0, 0, .60, .78, n=20), n=2)), peau)
    if coupe == 1:
        for i in range(7):
            u = (i - 3) * .13
            d.polygon(P([(u - .10, -.66 + abs(u) * .2), (u + .10, -.66 + abs(u) * .2), (u * 1.9 + .05, -1.5 + abs(u) * .8)]), cheveu)
    elif coupe != 2:
        d.polygon(P(lisse([(-.64, .0), (-.62, -.6), (0, -.92), (.62, -.6), (.64, .0), (.52, -.34), (.05, -.46), (-.42, -.30)], n=6)), cheveu)
    for s in (-1, 1):
        d.polygon(P(ell(s * .25, .02, .11, .055, n=16)), "#fbf5ea"), d.polygon(P(ell(s * .25, .02, .05, n=12)), "#201814"), d.line(P([(s * .12, -.13), (s * .27, -.18), (s * .40, -.12)]), "#201814", max(int(.05 * e), 2)), d.line(P([(s * .13, .0), (s * .25, -.05), (s * .38, .01)]), "#201814", max(int(.035 * e), 2))
    d.line(P([(.02, .02), (.07, .22), (-.02, .24)]), tuple(int(k * .72) for k in peau), max(int(.04 * e), 2)), d.polygon(P(lisse([(-.19, .42), (-.06, .37), (0, .40), (.06, .37), (.19, .42), (0, .53)], n=5)), "#c2374a")


def images(dossier):
    """`mode.png`: thirty-two pictures, eight by four: paintings, bills of shoes, heads, notices, rugs, enamelled signs, labels."""
    from PIL import Image, ImageDraw
    from etals_rue import lisse
    N, tout = 512, Image.new("RGB", (2048, 2048), "#777")
    for k in range(32):
        r = random.Random(k * 19 + 5)
        im = Image.new("RGB", (N, N), "#efe6d2")
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c="#1a1512", nom="impact", a="mm": titre(d, x, y, mot, t, c, nom, a, 470)
        onde = lambda h, a, b, c, g=0: d.polygon([(0, N)] + [(x, h + a * math.sin(x / b + g) + a * .4 * math.sin(x / b * 2.7 + g * 3)) for x in range(0, N + 8, 8)] + [(N, N)], c)
        ciel = lambda a, b, h=N: [d.line([(0, y), (N, y)], tuple(int(p + (q - p) * y / h) for p, q in zip(a, b))) for y in range(int(h))]
        if k == 0:
            ciel((38, 52, 92), (240, 150, 84), 330), d.ellipse((300, 210, 380, 290), "#ffe1a0"), onde(300, 16, 60, "#7a4a5a"), onde(350, 20, 90, "#4a2f4a", 2), onde(410, 18, 50, "#2a1c30", 4)
        elif k == 1:
            # A ship under sail.
            ciel((120, 150, 160), (232, 214, 170), 340), onde(330, 6, 30, "#2f6070"), onde(380, 9, 40, "#20485a", 1), onde(440, 12, 50, "#153446", 3)
            d.polygon([(130, 330), (390, 318), (350, 382), (170, 382)], "#4a2616")
            for x, h in ((200, 200), (268, 250), (334, 180)):
                d.line([(x, 330), (x, 330 - h - 20)], "#2a160c", 7), d.polygon([(x - 38, 320 - h * .45), (x + 34, 316 - h * .45), (x + 26, 322 - h), (x - 28, 324 - h)], "#f3e8cc"), d.polygon([(x - 44, 322), (x + 38, 318), (x + 34, 326 - h * .42), (x - 38, 330 - h * .42)], "#e6d5ae")
        elif k == 2:
            # Fruit on a table.
            im.paste("#2a1a14", (0, 0, N, N)), d.rectangle((0, 350, N, N), "#6b3a1e"), d.polygon(lisse([(150, 210), (190, 190), (230, 210), (240, 300), (220, 380), (160, 380), (140, 300)], n=6), "#2f6a62"), d.rectangle((172, 130, 208, 205), "#2f6a62")
            for x, y, R, c in ((300, 350, 52, "#c9402a"), (380, 362, 46, "#d9902a"), (335, 300, 44, "#b8b03a"), (250, 380, 34, "#7a2a4a")):
                d.ellipse((x - R, y - R, x + R, y + R), c), d.ellipse((x - R * .5, y - R * .65, x - R * .1, y - R * .3), "#f6e0b0")
        elif k == 3:
            im.paste("#5a3420", (0, 0, N, N)), tete_dessinee(d, 256, 250, 165, (222, 170, 130), "#3a1c12", 3), d.polygon([(60, N), (150, 420), (362, 420), (452, N)], "#7a1f2a")
        elif k == 4:
            for x, y, w, h, c in ((0, 0, 200, 300, "#d9a53a"), (200, 0, 312, 180, "#1f3f5a"), (0, 300, 290, 212, "#b8402a"), (290, 180, 222, 332, "#e9dfc8"), (200, 180, 90, 120, "#2a2a30")):
                d.rectangle((x, y, x + w, y + h), c, "#17130f", 8)
        elif k == 5:
            # A tower of light in the storm.
            ciel((30, 44, 58), (110, 130, 130), 400), d.polygon([(256, 130), (0, 40), (0, 150)], "#e9d9a0"), d.polygon([(256, 130), (512, 60), (512, 170)], "#e9d9a0"), d.polygon([(226, 170), (286, 170), (310, 420), (202, 420)], "#efe6d2"), d.polygon([(218, 250), (294, 250), (300, 320), (211, 320)], "#b8332a"), d.rectangle((228, 100, 284, 168), "#ffdf80", "#22262a", 7), d.polygon([(216, 102), (296, 102), (256, 60)], "#b8332a"), onde(400, 18, 34, "#1d4450"), onde(450, 14, 44, "#12303a", 2)
        elif k == 6:
            ciel((226, 190, 150), (246, 226, 190)), d.ellipse((190, 90, 330, 230), "#d9583a"), onde(290, 40, 80, "#b58a5a", 1), onde(360, 30, 60, "#7a6a4a", 3), onde(440, 16, 90, "#46523c")
        elif k == 7:
            # A dancer in circles.
            im.paste("#1d2a44", (0, 0, N, N))
            for i in range(11):
                d.arc((60 + i * 16, 90 + i * 14, 450 - i * 16, 470 - i * 14), 200 + i * 9, 480 - i * 7, ("#e9a03a", "#d2483a", "#f3e2c0")[i % 3], 11)
        elif k < 12:
            fond, c, c2 = (("#ff6a3d", "#f6efe0", "#1f3f8a"), ("#d8f04a", "#ff4f7b", "#1a1a1e"), ("#2ad0c0", "#f6efe0", "#e2422a"), ("#23242a", "#ffcf3a", "#f6efe0"))[k - 8]
            im.paste(fond, (0, 0, N, N))
            for i in range(6):
                d.ellipse((256 - 240 + i * 38, 236 - 240 + i * 38, 256 + 240 - i * 38, 236 + 240 - i * 38), None, "#ffffff" if k != 11 else "#3a3b44", 5)
            basket_(d, 250, 258, 200, c, c2), T(256, 452, ("SAUTE", "COURS", "MARCHE", "DANSE")[k - 8], 110, "#17171b" if k != 11 else "#f6efe0")
        elif k < 16:
            fond, h = (("#f6c9b8", "#d2204a"), ("#23b5b0", "#f2e23a"), ("#ffd45a", "#6a2fa0"), ("#e8e0f0", "#1f8fd0"))[k - 12]
            im.paste(fond, (0, 0, N, N)), d.polygon([(90, N), (170, 436), (342, 436), (422, N)], "#1c1c22"), tete_dessinee(d, 256, 270, 160, ((236, 190, 156), (140, 90, 62), (92, 56, 38), (222, 172, 130))[k - 12], h, k - 12)
        elif k == 16:
            im.paste("#f4f6f4", (0, 0, N, N)), d.rectangle((0, 0, N, 92), "#0f5a86"), T(256, 48, "MODE D'EMPLOI", 62, "#fff")
            for i, l in enumerate(("Je remplis", "Je paie", "Je lance", "J'attends")):
                d.ellipse((40, 120 + i * 94, 110, 190 + i * 94), ("#e2422a", "#e0a021", "#1f9a7a", "#0f5a86")[i]), T(75, 155 + i * 94, str(i + 1), 50, "#fff"), T(140, 155 + i * 94, l, 62, "#1a2a34", "bahnschrift", "lm")
        elif k == 17:
            im.paste("#f2d23a", (0, 0, N, N)), T(256, 110, "CHAUSSETTES", 82, "#17303a"), T(256, 190, "PERDUES", 82, "#17303a")
            for i, c in enumerate(("#d2362a", "#1f6f8f", "#2b8b4a")):
                x = 60 + i * 150
                d.polygon(lisse([(x + 20, 250), (x + 74, 250), (x + 76, 350), (x + 118, 400), (x + 100, 446), (x + 50, 440), (x + 18, 390)], n=5), c), d.rectangle((x + 18, 246, x + 78, 274), "#f6efe0"), d.rectangle((x + 20, 304, x + 77, 320), "#f6efe0")
        elif k == 18:
            im.paste("#1a2436", (0, 0, N, N)), T(256, 120, "OUVERT", 120, "#7ff0ff"), T(256, 262, "0 h — 24 h", 92, "#ffd45a", "bahnschrift"), T(256, 400, "7 jours sur 7", 62, "#f4f6f4", "bahnschrift")
        elif k == 19:
            im.paste("#f4f0e4", (0, 0, N, N)), T(256, 70, "COURS DE PIANO", 58, "#1a1a1e", "georgiab"), T(256, 130, "palier 12, porte bleue", 34, "#1a1a1e", "georgiaz")
            for i in range(9):
                d.rectangle((40 + i * 48, 180, 84 + i * 48, 360), "#fff", "#1a1a1e", 4)
            for i in (0, 1, 3, 4, 5, 7):
                d.rectangle((70 + i * 48, 180, 100 + i * 48, 285), "#1a1a1e")
            for i in range(8):
                d.line([(20 + i * 62, 400), (20 + i * 62, N)], "#8a8578", 4)
        elif k < 24:
            # Rugs.
            c = (("#7a1f22", "#1f3a4a", "#d9b36a"), ("#1f4a4a", "#c9602c", "#f0dcb0"), ("#c98a2a", "#5a1f2a", "#f0dcb0"), ("#2a2440", "#c9486a", "#e9c98a"))[k - 20]
            im.paste(c[0], (0, 0, N, N))
            for i in range(4):
                d.rectangle((10 + i * 20, 10 + i * 20, 501 - i * 20, 501 - i * 20), None, c[1 + i % 2], 10)
            for i in range(5):
                for j in range(5):
                    x, y = 120 + i * 68, 120 + j * 68
                    for R, q in ((34, c[1 + (i + j) % 2]), (20, c[0]), (9, c[2])):
                        d.polygon([(x, y - R), (x + R, y), (x, y + R), (x - R, y)], q)
        elif k < 28:
            # Enamelled signs, chipped.
            fond, encre, l = (("#1f4f8a", "#f6efe0", ("LIMONADE", "DU PONT")), ("#c9302a", "#f6e4a0", ("HUILES", "ÉTOILE")), ("#f0c23a", "#1a2a3a", ("TABAC", "JOURNAUX")), ("#17614a", "#f6efe0", ("SAVON", "DE LUNE")))[k - 24]
            im.paste(fond, (0, 0, N, N)), d.rounded_rectangle((18, 18, 493, 493), 40, None, encre, 10)
            titre(d, 256, 180, l[0], 118, encre, "impact", large=400), titre(d, 256, 330, l[1], 118, encre, "impact", large=400)
            for _ in range(16):
                a, x, y = r.randrange(6, 20), *(lambda s, u: (s, u) if r.random() < .5 else (u, s))(r.choice((r.randrange(0, 24), r.randrange(488, 512))), r.randrange(0, 512))
                d.ellipse((x - a, y - a, x + a, y + a), "#3a2018")
        elif k < 32:
            fond, encre = (("#e2422a", "#f6efe0"), ("#f6efe0", "#1a1a1e"), ("#1f6f8f", "#ffd45a"), ("#1c1c22", "#ff6a3d"))[k - 28]
            im.paste(fond, (0, 0, N, N)), basket_(d, 180, 230, 130, encre, fond, encre), T(400, 230, ("41", "38", "44", "42")[k - 28], 130, encre), d.rectangle((40, 400, 472, 430), encre)
        tout.paste(im.resize((256, 256), Image.LANCZOS), (k % 8 * 256, k // 8 * 256))
    tout.save(os.path.join(dossier, "mode.png"))


def titre(d, x, y, mot, t, c, nom, a="mm", large=436):
    """A word, smaller if it would not fit."""
    from etals import police
    while d.textlength(mot, police(nom, t)) > large:
        t -= 2
    d.text((x, y), mot, c, police(nom, t), anchor=a)


def petit(im, d, k):
    """The six small signs, then six bills."""
    from etals_rue import ell, lisse
    N = 512
    T = lambda x, y, mot, t, c, nom="impact": titre(d, x, y, mot, t, c, nom)
    if k < 6:
        fond, encre = NOMS[k][:2]
        im.paste(fond, (0, 0, N, N)), d.rounded_rectangle((14, 14, N - 15, N - 15), 26, None, encre, 8)
    if k == 0:
        basket_(d, 250, 230, 190, encre, "#f4efe2"), T(256, 424, "BASKETS RARES", 68, encre)
    elif k == 1:
        d.ellipse((106, 50, 406, 350), "#f7ecd0", encre, 16)
        for i in range(12):
            t = TAU * i / 12
            d.line([(256 + 112 * math.sin(t), 200 - 112 * math.cos(t)), (256 + 130 * math.sin(t), 200 - 130 * math.cos(t))], fond, 10)
        d.line([(256, 200), (192, 136)], fond, 14), d.line([(256, 200), (344, 170)], fond, 10), d.ellipse((242, 186, 270, 214), "#b8332a"), T(256, 428, "HORLOGER", 74, encre, "georgiab")
    elif k == 2:
        d.rounded_rectangle((116, 150, 396, 350), 26, encre), d.arc((186, 76, 326, 230), 180, 360, encre, 18), d.polygon(lisse([(116, 160), (396, 160), (380, 240), (256, 282), (132, 240)], n=5), fond), d.polygon(lisse([(128, 160), (384, 160), (368, 230), (256, 266), (144, 230)], n=5), encre), d.rounded_rectangle((234, 240, 278, 292), 8, fond), T(256, 426, "SELLIER", 78, encre, "georgiab")
    elif k == 3:
        # Scissors open, a comb.
        for s in (-1, 1):
            a = lambda u, v: (256 + s * (u * .5 + v * .32) * 200, 170 + (v * .9 - abs(u) * .1) * 170)
            d.polygon([a(-.02, .1), a(.10, .1), a(-.55, -.72)], encre), d.ellipse((256 + s * 86 - 42, 262, 256 + s * 86 + 42, 346), None, encre, 16), d.line([(256, 190), (256 + s * 72, 276)], encre, 18)
        d.ellipse((246, 176, 266, 196), fond), T(256, 424, "COIFFURE", 88, encre)
    elif k == 4:
        d.rounded_rectangle((126, 40, 386, 350), 18, None, encre, 12), d.ellipse((166, 110, 346, 290), None, encre, 14), d.line([(180, 72), (250, 72)], encre, 12)
        for x, y, R in ((226, 220, 34), (280, 180, 26), (290, 236, 20)):
            d.ellipse((x - R, y - R, x + R, y + R), None, encre, 7)
        T(256, 424, "LAVERIE 24/24", 62, encre, "bahnschrift")
    elif k == 5:
        # A gramophone.
        d.rectangle((130, 290, 330, 350), encre), d.line([(290, 290), (320, 230), (280, 200)], encre, 14), d.polygon([(300, 214), (270, 196), (150, 60), (110, 200)], encre), d.polygon(lisse(ell(130, 130, 44, 82, n=20), n=2), fond), d.polygon(lisse(ell(130, 130, 28, 62, n=20), n=2), encre), d.ellipse((380, 90, 420, 130), encre), d.line([(418, 110), (418, 236)], encre, 9), d.ellipse((382, 214, 422, 250), encre), T(256, 424, "BROCANTE", 84, encre, "georgiab")
    elif k == 6:
        im.paste("#d8f04a", (0, 0, N, N)), T(256, 84, "TROC DE BASKETS", 72, "#17171b"), basket_(d, 190, 210, 130, "#ff4f7b", "#1f3f8a"), basket_(d, 330, 330, 130, "#17171b", "#ff6a3d"), T(256, 466, "dimanche, sous le viaduc", 38, "#17171b", "bahnschrift")
    elif k == 7:
        im.paste("#123238", (0, 0, N, N))
        for i in range(24):
            t = TAU * i / 24
            d.polygon([(256, 256), (256 + 400 * math.cos(t), 256 + 400 * math.sin(t)), (256 + 400 * math.cos(t + .12), 256 + 400 * math.sin(t + .12))], "#17434a")
        d.ellipse((136, 120, 376, 360), None, "#f0cf86", 20), d.polygon([(190, 96), (322, 96), (362, 144), (256, 236), (150, 144)], "#9fe0f0", "#f6fbff", 5), d.line([(150, 144), (362, 144)], "#f6fbff", 5), d.line([(210, 144), (256, 236), (302, 144)], "#f6fbff", 4)
        T(256, 50, "DITES OUI", 74, "#f0cf86", "georgiab"), T(256, 440, "alliances sur mesure", 42, "#f3efe6", "georgiaz")
    elif k == 8:
        im.paste("#e9b04a", (0, 0, N, N)), d.rounded_rectangle((90, 170, 422, 390), 24, "#5a2513"), d.arc((196, 104, 316, 230), 180, 360, "#5a2513", 18)
        for x in (150, 340):
            d.rectangle((x, 170, x + 24, 390), "#2a120a"), d.rectangle((x - 8, 240, x + 32, 280), None, "#f6dfb4", 7)
        d.ellipse((220, 280, 300, 360), "#1f6f8f"), T(260, 320, "SUD", 30, "#f6efe0"), T(256, 62, "PARTEZ LOIN", 88, "#5a2513"), T(256, 452, "valises garanties cent ans", 36, "#5a2513", "georgiaz")
    elif k == 9:
        im.paste("#6a2fa0", (0, 0, N, N)), tete_dessinee(d, 256, 280, 140, (236, 190, 156), "#ff4f7b", 1), d.rectangle((0, 420, N, N), "#ffd45a"), T(256, 466, "10 h - 23 h, sans rendez-vous", 34, "#2a1040", "bahnschrift"), T(256, 50, "OSEZ LE ROSE", 68, "#ffd45a")
    elif k == 10:
        im.paste("#7ff0ff", (0, 0, N, N))
        for x, y, R in ((90, 150, 60), (420, 130, 44), (400, 330, 70), (110, 350, 40), (256, 110, 26), (470, 230, 22)):
            d.ellipse((x - R, y - R, x + R, y + R), "#c8faff", "#ffffff", 6)
        d.polygon(lisse([(200, 170), (290, 170), (292, 290), (360, 350), (330, 410), (250, 400), (196, 340)], n=6), "#e2422a"), d.rectangle((194, 160, 298, 200), "#fff6e2"), d.rectangle((197, 250, 293, 272), "#fff6e2"), T(256, 60, "LUNDI : MOITIÉ PRIX", 56, "#10245a"), T(256, 462, "même les chaussettes seules", 38, "#10245a", "bahnschrift")
    elif k == 11:
        im.paste("#3a1626", (0, 0, N, N)), T(256, 66, "GRANDE BRADERIE", 64, "#f6e0a0", "georgiab")
        d.polygon([(206, 250), (306, 250), (350, 340), (162, 340)], "#e9a03a"), d.rectangle((248, 340, 264, 400), "#f6e0a0"), d.rectangle((206, 396, 306, 412), "#f6e0a0"), d.rectangle((60, 200, 140, 400), "#8a4a2a", "#f6e0a0", 5), d.ellipse((72, 214, 128, 270), "#f7ecd0"), d.ellipse((376, 190, 470, 284), "#2f8a92"), d.arc((366, 180, 480, 294), 290, 110, "#f6e0a0", 7), d.rectangle((416, 290, 430, 396), "#f6e0a0"), d.rectangle((386, 392, 460, 408), "#f6e0a0"), T(256, 462, "300 greniers vidés, samedi", 38, "#f6e0a0", "georgiaz")


# ---------------------------------------------------------------- in Blender

images_faites = []
LAITON = (.78, .53, .20)
MURS = {
    "baskets": dict(mur=(.27, .27, .28), bois=(.62, .40, .20), accent=(.78, .15, .035), metal=(.035, .036, .04), lueur=(.20, 1, .62)),
    "bijoutier": dict(mur=(.030, .095, .105), bois=(.20, .075, .032), accent=(.33, .020, .060), metal=(.78, .53, .20), lueur=(1, .62, .28)),
    "maroquinier": dict(mur=(.46, .30, .16), bois=(.30, .13, .05), accent=(.030, .14, .17), metal=(.78, .53, .20), lueur=(1, .60, .26)),
    "coiffure": dict(mur=(.055, .30, .32), bois=(.72, .64, .58), accent=(.76, .08, .22), metal=(.62, .63, .64), lueur=(1, .20, .42)),
    "laverie": dict(mur=(.50, .60, .62), bois=(.62, .40, .20), accent=(.03, .20, .42), metal=(.60, .61, .62), lueur=(.12, .75, 1)),
    "brocante": dict(mur=(.17, .055, .070), bois=(.26, .11, .045), accent=(.55, .30, .05), metal=(.78, .53, .20), lueur=(1, .58, .24))}
VIFS = [(.78, .10, .06), (.80, .45, .04), (.05, .32, .55), (.70, .10, .34), (.10, .42, .24), (.32, .12, .52), (.76, .73, .66), (.03, .45, .45)]


def modeler(o):
    # The tools of etals.modeler, those of etals_table (T) and a few of etals_cafe become the names of this module; those of etals_rue are in R, all of the cafés in C.
    import etals_cafe as C
    import etals_rue
    import etals_table as T
    for d in (o, vars(T), {n: getattr(C, n) for n in "coussin boul clair lames club assis panneau".split()}):
        globals().update({k: v for k, v in d.items() if not k.startswith("_") and k not in ICI_})
    globals().update(C=C, R=SimpleNamespace(**etals_rue.OUTILS, lisse=etals_rue.lisse))
    images_faites.clear()
    remplir()
    return [baskets, bijoutier, maroquinier, coiffure, laverie, brocante]


def image(k, x, y, z, w, h, brille=0.0, tilt=0.0, turn=0.0, penche=0.0, ep=.004):
    """One of the pictures, its foot there."""
    if not images_faites:
        subprocess.run([os.environ["ETALS_PYTHON"], "-W", "ignore", os.path.abspath(__file__), tmp], check=True)
        images_faites.append(1)
    m = matiere(f"mode{brille}", .5, etiquette=True, brille=brille)
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = bpy.data.images.load(os.path.join(tmp, "mode.png"), check_existing=True)
    me = boite(w, ep, h, "mat", 0)
    me.materials[0] = m
    a = objet(me, (x + w / 2, y, z), BLANC, k)
    a.rotation_euler = (tilt, penche, turn)
    return a


def fond_(x0, c, mat="mat", y=1.40):
    """The wall behind a piece, a metre of it, and its floor."""
    bloc(x0, x0 + 1, y, y + .04, 0, 3.2, c, mat, 0)


def planche(x0, x1, y0, y1, z, c, lueur_=None, mat="bois", ep=.026):
    bloc(x0, x1, y0, y1, z - ep, z, c, mat, .004)
    if lueur_:
        bloc(x0 + .03, x1 - .03, y0 + .02, y0 + .032, z - ep - .009, z - ep, lueur_, "neon", 0)


def pale(c, k=.55):
    """The same light, washed: what lights goods has to be nearly white."""
    return tuple(1 - (1 - v) * (1 - k) for v in c)


def ciment(p):
    """Concrete, with only a hint of the colour of the room: veined, a strong colour looks mouldy."""
    return tuple(.85 * a + .15 * b for a, b in zip((.36, .35, .335), p["mur"]))


# ---- Shoes.

ROBES = [((.72, .70, .65), (.60, .05, .035), (.72, .70, .65), (.03, .03, .035)), ((.035, .037, .045), (.78, .17, .02), (.72, .70, .65), (.80, .45, .04)), ((.05, .20, .48), (.80, .50, .05), (.72, .70, .65), (.74, .72, .67)), ((.62, .10, .26), (.03, .32, .36), (.72, .70, .65), (.74, .72, .67)),
         ((.10, .36, .24), (.72, .70, .62), (.52, .28, .09), (.80, .50, .05)), ((.72, .50, .06), (.05, .05, .06), (.05, .05, .06), (.72, .70, .65)), ((.42, .40, .38), (.05, .50, .55), (.10, .10, .11), (.78, .17, .10)), ((.72, .68, .62), (.30, .14, .52), (.72, .70, .65), (.10, .55, .50)),
         ((.50, .28, .11), (.18, .07, .03), (.72, .66, .52), (.72, .66, .52)), ((.78, .20, .12), (.76, .72, .66), (.76, .74, .70), (.04, .10, .30))]


def basket(r, x, y, z, e=1.0, sens=1, haute=None, cs=None, turn=None):
    """One shoe of the wall: which of the two shapes, which of its colours."""
    c, d, s, f = cs or r.choice(ROBES)
    ob = sculpte("basket_haute" if (r.random() < .35 if haute is None else haute) else "basket_basse", x, y, z, e, r.uniform(-.14, .14) if turn is None else turn,
                 c={"tige": c, "contrefort": d, "bout": d, "oeillets": d, "languette": d, "eclair": f, "semelle": s, "filet": d, "crampons": clair(d, .7) if sum(s) > 1 else s, "lacets": (.76, .75, .70) if sum(d) < 1.6 else (.05, .05, .06), "boucles": (.76, .75, .70) if sum(d) < 1.6 else (.05, .05, .06)})
    if sens < 0:
        for a in ob:
            a.scale.x = -a.scale.x


def boite_chaussures(r, x, y, z, w=.32, h=.115, ouverte=False):
    """A box, its lid a little wider, its label."""
    k = r.randrange(4)
    c = ((.66, .065, .035), (.76, .72, .64), (.03, .16, .27), (.03, .031, .036))[k]
    bloc(x - w / 2, x + w / 2, y, y + .20, z, z + h, c, "mat", .003)
    if not ouverte:
        bloc(x - w / 2 - .004, x + w / 2 + .004, y - .005, y + .205, z + h * .68, z + h + .003, clair(c, .82), "mat", .003)
    image(28 + k, x - w * .42, y - .0035, z + .012, w * .32, h * .52, ep=.002)


def b_mur_cubes(r, x0, p):
    """Shelves of cubes, each lit for the one shoe it holds."""
    fond_(x0, p["mur"])
    lum = pale(p["lueur"], .72)
    for i in range(2):
        for j in range(7):
            x, z = x0 + .035 + i * .475, .10 + j * .435
            bloc(x, x + .455, 1.36, 1.38, z, z + .40, clair(lum, .55) if (i + j) % 3 else clair(p["accent"], .9), "lampe" if (i + j) % 3 else "mat", 0)
            for a in ((x, x + .455, z - .012, z + .006), (x, x + .455, z + .394, z + .412), (x - .006, x + .010, z, z + .40), (x + .445, x + .461, z, z + .40)):
                bloc(a[0], a[1], 1.02, 1.38, a[2], a[3], (.045, .046, .05), "metal", .002)
            bloc(x + .03, x + .425, 1.05, 1.07, z + .384, z + .393, lum, "neon", 0)
            bloc(x + .06, x + .395, 1.10, 1.30, z + .006, z + .034, (.52, .53, .54), "laque", .004)
            basket(r, x + .2275, 1.19, z + .036, 1.14, 1 if (i + j) % 2 else -1), prix(r, x + .39, 1.05, z + .018, .7)


def b_mur_tablettes(r, x0, p):
    """Concrete, and tablets of steel that hold one shoe each, light behind them."""
    fond_(x0, p["mur"])
    for z0, z1 in ((0, 1.06), (1.06, 2.12), (2.12, 3.2)):
        habille(bloc(x0 + .003, x0 + .997, 1.36, 1.40, z0 + .003, z1 - .003, ciment(p), "mat", .004), C.beton())
        for u in (.10, .90):
            for v in (z0 + .12, z1 - .12):
                rond(x0 + u, 1.359, v, [(.013, 0), (.013, .002), (.001, .002)], (.05, .05, .052), "mat", 16, math.pi / 2)
    for j in range(8):
        for i in range(2):
            z = .30 + j * .355
            x = x0 + .265 + i * .47 + (.035 if j % 2 else -.035)
            bloc(x - .185, x + .185, 1.06, 1.36, z - .014, z, p["metal"], "metal", .003), bloc(x - .17, x + .17, 1.335, 1.350, z + .010, z + .020, p["lueur"], "neon", 0)
            basket(r, x, 1.19, z + .001, 1.10, 1 if (i + j) % 2 else -1)


def b_mur_boites(r, x0, p):
    """The stock: boxes up to the shoulder, a bill in a frame of light over them."""
    fond_(x0, clair(p["mur"], .6))
    for i in range(3):
        for j in range(14):
            if j < 13 - (i * 2 + r.randrange(2)) % 4:
                boite_chaussures(r, x0 + .17 + i * .33 + r.uniform(-.006, .006), 1.10 + r.uniform(0, .02), .02 + j * .120)
    k = r.randrange(8, 12)
    bloc(x0 + .14, x0 + .86, 1.35, 1.39, 2.02, 2.74, (.03, .03, .035), "laque", .006), image(k, x0 + .17, 1.345, 2.05, .66, .66, .25), tube([(x0 + a, 1.335, b) for a, b in ((.115, 1.995), (.885, 1.995), (.885, 2.765), (.115, 2.765), (.115, 1.995))], .009, p["lueur"], "neon")
    for u in (.3, .7):
        rond(x0 + u, 1.16, 2.96, [(.045, 0), (.045, .12)], p["metal"], "metal", 24), objet(boule(.03, "neon"), (x0 + u, 1.16, 2.96), (1, .95, .86))


def b_comptoir(r, x0, p):
    """A block of concrete on a line of light; under its glass, two pairs."""
    habille(bloc(x0, x0 + 1, .48, 1.0, .08, .34, ciment(p), "mat", .008), C.beton()), bloc(x0 + .02, x0 + .98, .52, .96, 0, .08, NOIR), bloc(x0 + .01, x0 + .99, .488, .498, .066, .078, p["lueur"], "neon", 0)
    bloc(x0, x0 + 1, .94, 1.0, .34, .92, clair(p["mur"], .5), "mat", 0), habille(bloc(x0, x0 + 1, .46, 1.02, .92, 1.0, ciment(p), "mat", .008), C.beton())
    for x in (x0 + .004, x0 + .976):
        bloc(x, x + .020, .48, .96, .34, .92, p["metal"], "metal", .003)
    planche(x0 + .02, x0 + .98, .54, .94, .64, (.60, .62, .62), pale(p["lueur"]), "laque", .014), bloc(x0 + .05, x0 + .95, .56, .575, .905, .915, pale(p["lueur"]), "neon", 0)
    for j, z in enumerate((.345, .642)):
        for i in range(3):
            basket(r, x0 + .185 + i * .315, .66, z, .98, 1 if (i + j) % 2 else -1)
    habille(bloc(x0 + .02, x0 + .98, .485, .490, .34, .92, BLANC, "laque", 0), cristal())
    bloc(x0 + .10, x0 + .26, .60, .74, 1.0, 1.02, p["metal"], "metal", .004)
    with groupe(x0 + .18, .66, 1.02, tilt=.25):
        bloc(-.11, .11, 0, .012, 0, .15, NOIR, "laque", .006), bloc(-.10, .10, -.002, 0, .01, .14, pale(p["lueur"], .3), "lampe", 0)
    boite_chaussures(r, x0 + .72, .62, 1.0), boite_chaussures(r, x0 + .70, .63, 1.12), basket(r, x0 + .71, .70, 1.243, 1.0, -1)


def b_banc(r, x0, p):
    """The bench where one tries: oak on steel, an open box, its paper, the measure for the foot."""
    bloc(x0 + .02, x0 + .98, .56, .98, .42, .48, p["bois"], "bois", .010)
    for k in range(3):
        bloc(x0 + .03, x0 + .97, .555 + k * .14, .562 + k * .14, .485, .486, clair(p["bois"], .5), "mat", 0)
    for x in (x0 + .08, x0 + .88):
        tube([(x, .60, .42), (x, .60, .015), (x, .94, .015), (x, .94, .42)], .013, p["metal"], "metal")
    bloc(x0 + .06, x0 + .94, .60, .94, .10, .125, p["metal"], "metal", .004)
    for i in range(2):
        boite_chaussures(r, x0 + .26 + i * .46, .64, .126), boite_chaussures(r, x0 + .27 + i * .45, .65, .246)
    boite_chaussures(r, x0 + .26, .66, .48, ouverte=True)
    for k in range(7):
        g = r.uniform(0, 9)
        objet(tole(1, 1, lambda s, t: ((s - .5) * .13, .03 * math.sin(s * 9 + g) * t, .09 * t + .014 * math.sin(s * 14 + g)), "mat", (14, 5)), (x0 + .16 + k * .034, .73 + .02 * (k % 2), .56), (.78, .77, .73), None, r.uniform(-.8, .8), r.uniform(-.3, .3))
    basket(r, x0 + .70, .62, .482, 1.12, 1), basket(r, x0 + .74, .80, .482, 1.12, 1)


def b_vitrine_blocs(r, x0, p):
    """Blocks of ice in steps, a shoe on each."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, (.045, .046, .05), "laque", .008), bloc(x0 + .02, x0 + .98, .068, .08, .462, .476, p["lueur"], "neon", 0)
    for i, (u, y, h) in enumerate(((.20, .34, .30), (.51, .30, .16), (.82, .36, .42))):
        bloc(x0 + u - .15, x0 + u + .15, y - .10, y + .14, .50, .50 + h, clair(pale(p["lueur"], .30), .42), "lampe", .012), bloc(x0 + u - .156, x0 + u + .156, y - .106, y + .146, .50 + h - .012, .50 + h, INOX, "chrome", .003), basket(r, x0 + u, y, .502 + h, 1.12, (1, -1, 1)[i])
    basket(r, x0 + .24, .14, .502, 1.0, -1), basket(r, x0 + .72, .14, .502, 1.0, 1)


def b_vitrine_disque(r, x0, p):
    """One pair on a disc that turns, a ring of light round it; boxes, rolled socks."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .068, .08, .462, .476, p["lueur"], "neon", 0)
    x = x0 + .36
    rond(x, .34, .50, [(.24, 0), (.245, .01), (.245, .06), (.235, .07), (.001, .07)], (.04, .041, .045), "laque", 60), tube([(x + .246 * math.cos(TAU * k / 60), .34 + .246 * math.sin(TAU * k / 60), .535) for k in range(61)], .008, p["lueur"], "neon"), tube(cercle(x, .50, .84, .27, 0, 360, 64), .011, p["accent"], "neon")
    c = r.choice(ROBES)
    basket(r, x - .02, .24, .572, 1.45, 1, True, c), basket(r, x + .05, .40, .572, 1.45, 1, True, c)
    for j in range(4):
        boite_chaussures(r, x0 + .81 + r.uniform(-.01, .01), .30, .50 + j * .12, .30)
    basket(r, x0 + .81, .36, .983, 1.0, -1)
    for i in range(3):
        c = r.choice(VIFS)
        for q in range(2):
            x = x0 + .69 + i * .11
            rond(x + (q - .5) * .046, .18, .545, [(.034, 0), (.036, .006), (.036, .060), (.034, .066)], c if q else clair(c, .9), "tissu", 24, math.pi / 2), tube([(x + (q - .5) * .046 + (.030 - .0013 * k) * math.cos(k * .8), .112, .545 + (.030 - .0013 * k) * math.sin(k * .8)) for k in range(20)], .0022, clair(c, .5), "mat", 5)


def b_plafond(r, x0, p):
    """Pairs thrown over a cable by their laces, a line of light that breaks."""
    y = -.38
    tube([(x0 + .02, y, 3.02), (x0 + .5, y, 2.985), (x0 + .98, y, 3.02)], .008, p["metal"], "metal")
    for u, h in zip((.24, .72), r.sample((.26, .36, .46), 2)):
        c = r.choice(ROBES)
        for s in (-1, 1):
            z = 2.98 - h - (.05 if s > 0 else 0)
            tube(courbe([(x0 + u, y, 2.995), (x0 + u + s * .02, y - .02, 2.90), (x0 + u + s * .055, y - .02, z + .13)]), .0035, (.76, .75, .70), "mat", 6)
            with groupe(x0 + u + s * .075, y - .04 * s, z, roll=0):
                n = len(bpy.context.scene.collection.objects)
                basket(r, 0, 0, 0, .86, s, True, c)
                for a in list(bpy.context.scene.collection.objects)[n:]:
                    a.matrix_basis = Matrix.Rotation(s * -1.05, 4, "Y") @ a.matrix_basis


def b_vendeur(r, x0, p):
    x = x0 + .5
    personne(r, x, 1.14, clair(p["accent"], .8), (.05, .055, .07), col="capuche", coiffe="bonnet", couvre=(.05, .055, .065), peau=(.40, .23, .15), poil=(.02, .012, .009), barbe=True, mains=((-.24, -.30, 1.18), (.22, -.30, 1.16)), manches=.92)
    basket(r, x, .78, 1.19, 1.15, 1, True)


def mur_suite(r, fs, p):
    for i, f in enumerate(fs):
        f(r, float(i), p)


def baskets(r, plan):
    p = MURS["baskets"]
    if plan == "fond":
        mur(p["mur"]), mur_suite(r, (b_mur_tablettes, b_mur_cubes, b_mur_cubes, b_mur_boites), p)
    elif plan == "milieu":
        vitrine(9, 1.3), b_banc(r, .02, p), b_comptoir(r, 2.95, p), b_vendeur(r, 2.95, p)
        # The one no one has: as big as a dog, on its turning stand, in a ring of light.
        x, y = 1.96, .56
        rond(x, y, 0, [(.52, 0), (.52, .10), (.50, .11), (.44, .11), (.44, .30), (.52, .31), (.53, .33), (.53, .40), (.52, .41), (.001, .41)], (.045, .046, .05), "laque", 80)
        for z in (.105, .365):
            tube([(x + .532 * math.cos(TAU * k / 80), y + .532 * math.sin(TAU * k / 80), z) for k in range(81)], .010, p["lueur"], "neon")
        basket(r, x, y, .415, 3.35, 1, True, ((.74, .72, .67), (.78, .13, .03), (.76, .74, .70), (.03, .42, .46)), 0), lueur(x - .3, -.25, 1.2, (1, .95, .88), 7, .2)
        assis(r, .52, .74, .48, (.10, .30, .32), (.12, .13, .16), col="roule", peau=(.60, .39, .28), poil=(.30, .08, .02), chignon=True, mains=((-.16, -.40, .56), (.17, -.42, .54)), manches=.92, chaussures=(.70, .12, .05))
    else:
        vitrine(12, 1.3), b_vitrine_disque(r, .06, p), b_vitrine_blocs(r, 2.94, p), b_plafond(r, .06, p)
        # A shoe of light, one line; nothing written.
        q = [(-.40, -.12), (.42, -.12), (.44, -.04), (.36, .04), (.16, .08), (.02, .20), (-.06, .27), (-.15, .16), (-.28, .13), (-.38, .22), (-.42, .06), (-.40, -.12)]
        panneau(1.42, 2.58, 2.46, 3.06, (.025, .026, .030), p["metal"], -.40)
        tube([(2 + u, -.43, 2.74 + v) for u, v in q], .010, (1, .20, .05), "neon"), tube([(2 - .41, -.43, 2.66), (2 + .43, -.43, 2.66)], .008, p["lueur"], "neon"), tube([(2 - .02, -.43, 2.94), (2 + .07, -.43, 2.90)], .007, p["lueur"], "neon"), tube([(2 + .03, -.43, 2.89), (2 + .12, -.43, 2.85)], .007, p["lueur"], "neon"), tube([(2 + .08, -.43, 2.84), (2 + .17, -.43, 2.80)], .007, p["lueur"], "neon")


# ---- Jewels and clocks.

GEMMES = [(.55, .85, 1), (.85, .04, .10), (.04, .60, .28), (.10, .20, .85), (.95, .60, .10), (.60, .20, .75), (.9, .9, .92)]


def montre(r, x, y, z, e=1.0, c=None, metal=None):
    """A watch upright on its small cushion, its face to the street."""
    c, metal = c or r.choice([(.20, .07, .03), (.03, .03, .035), (.04, .12, .18), (.36, .03, .04)]), metal or r.choice([LAITON, INOX])
    with groupe(x, y, z, e=e):
        objet(tole(1, 1, lambda s, t: ((s - .5) * (.024 - .006 * abs(2 * t - 1)), -.018 * math.sin(math.pi * t) - .002, .115 * t), "laque", (4, 20)), (0, 0, 0), c), bloc(-.016, .016, .002, .035, 0, .110, (.70, .66, .58), "tissu", .010)
        rond(0, -.014, .0575, [(.0225, 0), (.0240, .003), (.0240, .008), (.0205, .010), (.001, .009)], metal, "chrome", 32, math.pi / 2), rond(0, -.0235, .0575, [(.0195, 0), (.0195, .001), (.001, .001)], (.78, .75, .66) if r.random() < .6 else (.03, .05, .09), "lampe", 28, math.pi / 2)
        a = r.uniform(0, 6)
        for q, L in ((a, .010), (a * 12, .015)):
            tube([(0, -.0255, .0575), (L * math.sin(q), -.0255, .0575 + L * math.cos(q))], .0014, (.05, .03, .03), "mat", 5)
        rond(.0245, -.018, .0575, [(.003, 0), (.003, .006)], metal, "chrome", 10)


def collier(r, x, y, z, e=1.0, sorte=None, velours=None):
    """A bust and what it wears: 0 pearls in rows, 1 a chain and its stone, 2 a collar of drops."""
    sorte = r.randrange(3) if sorte is None else sorte
    sculpte("buste", x, y, z, e, c={"corps": velours or (.05, .045, .055)})
    # (On its breast: aside, out, up.)
    sur = lambda u, v: (u, -.040 - .024 * max(1 - (v / .16) ** 2 if v > 0 else 1, 0) - .012 * (1 - abs(u) / .1), .155 + v)
    ligne = lambda large, bas, n: [(large * math.sin(q * math.pi / 2), -.034 - .030 * math.cos(q * math.pi / 2) ** .8, .212 - bas * math.cos(q * math.pi / 2) ** 1.3 + .010 * abs(q) ** 3) for q in [2 * k / (n - 1) - 1 for k in range(n)]]
    with groupe(x, y, z, e=e):
        if sorte == 0:
            for k in range(3):
                for q in ligne(.046 + .009 * k, .034 + .026 * k, 19 + 5 * k):
                    boul(q[0], q[1], q[2], .0050, (.82, .78, .70))
        elif sorte == 1:
            d, g = r.choice((LAITON, INOX)), r.choice(GEMMES)
            tube(ligne(.052, .082, 24), .0030, d, "chrome", 6), objet(tourne([(.001, 0), (.014, .012), (.017, .022), (.010, .030)], ["lampe"], 8), (0, -.066, .098), g, None, 0, 0), tube([(.019 * math.cos(TAU * k / 16), -.070, .118 + .019 * math.sin(TAU * k / 16)) for k in range(17)], .0030, d, "chrome", 6)
        else:
            g = r.choice(GEMMES)
            l = ligne(.056, .062, 15)
            tube(l, .0036, LAITON, "chrome", 6)
            for k, q in enumerate(l[1:-1]):
                h = .010 + .012 * (1 - abs(k - 6) / 6)
                boul(q[0], q[1] - .003, q[2] - h, (.0058, .005, h * .75), g if k % 2 == 0 else (.9, .88, .80), "lampe")


def horloge_murale(r, x, y, z, R, k=None):
    """A clock of the wall: 0 a brass one, 1 in a sun of rays, 2 eight-sided of wood and its pendulum, 3 square, painted."""
    k = r.randrange(4) if k is None else k
    h = (r.randrange(12), r.randrange(60))
    if k == 1:
        for i in range(28):
            a, L = TAU * i / 28, R * (1.62 if i % 2 else 1.36)
            tube([(x + R * .9 * math.sin(a), y - .015, z + R * .9 * math.cos(a)), (x + L * math.sin(a), y - .015, z + L * math.cos(a))], lambda t: R * .055 * (1 - .8 * t), LAITON, "chrome", 6)
    elif k == 2:
        prisme([(x + R * 1.36 * math.cos(TAU * (i + .5) / 8), z + R * 1.36 * math.sin(TAU * (i + .5) / 8)) for i in range(8)], y - .02, y + .01, (.24, .09, .035), "bois", .012), bloc(x - R * .55, x + R * .55, y - .015, y + .01, z - R * 2.7, z - R * 1.1, (.24, .09, .035), "bois", .010), bloc(x - R * .40, x + R * .40, y - .018, y - .012, z - R * 2.5, z - R * 1.3, (.05, .025, .014), "mat", 0)
        a = r.uniform(-.2, .2)
        tube([(x, y - .024, z - R * 1.2), (x + a * R, y - .024, z - R * 2.1)], R * .03, LAITON, "chrome", 6), rond(x + a * R, y - .020, z - R * 2.15, [(R * .24, 0), (R * .24, .006), (.001, .010)], LAITON, "chrome", 28, math.pi / 2)
    elif k == 3:
        bloc(x - R * 1.2, x + R * 1.2, y - .02, y + .01, z - R * 1.2, z + R * 1.2, r.choice([(.50, .06, .04), (.05, .26, .28), (.62, .42, .08)]), "laque", R * .25)
    horloge(x, y, z, R, INOX if k == 3 else LAITON, None, h)


def roue(x, y, z, R, n, c, ep=.018, a0=0.0, rayons=5):
    """A cogwheel facing the street."""
    pts = []
    for i in range(n):
        for u, q in ((0, .90), (.22, .90), (.34, 1), (.66, 1), (.78, .90)):
            a = a0 + TAU * (i + u) / n
            pts.append((x + R * q * math.cos(a), z + R * q * math.sin(a)))
    trous = []
    d = lambda pts_, m: [(a - x, b - z) for a, b in pts_]
    for k in range(rayons):
        b0, b1 = a0 + TAU * (k + .12) / rayons, a0 + TAU * (k + .88) / rayons
        trous.append([(R * .74 * math.cos(b0 + (b1 - b0) * i / 10), R * .74 * math.sin(b0 + (b1 - b0) * i / 10)) for i in range(11)] + [(R * .28 * math.cos(b1 + (b0 - b1) * i / 4), R * .28 * math.sin(b1 + (b0 - b1) * i / 4)) for i in range(5)])
    R_ = globals()["R"]
    R_.decoupe([d(pts, 0), *trous], x, y, z, ep, c, "chrome", biseau=.002), rond(x, y - ep * .5, z, [(R * .16, 0), (R * .16, .012), (R * .08, .018), (.001, .018)], (.66, .27, .12), "chrome", 24, math.pi / 2)


def j_mur_horloges(r, x0, p):
    """Panelled wood; clocks of every size on it, none at the same hour."""
    fond_(x0, p["mur"]), boiserie(x0, x0 + 1, .04, .92, 2, p["bois"]), bloc(x0, x0 + 1, 1.30, 1.42, .92, .955, p["bois"], "bois", .006)
    bloc(x0, x0 + 1, 1.37, 1.41, 3.06, 3.12, p["metal"], "chrome", .008)
    places = [(.30, 2.72, .20), (.76, 2.78, .13), (.74, 2.30, .15), (.25, 2.12, .13), (.30, 1.66, .15), (.76, 1.80, .14)]
    ks = [1, 0, 2, 3, 2, 1] if r.random() < .5 else [0, 3, 0, 1, 3, 2]
    for (u, z, R_), k in zip(places, ks):
        if k == 1:
            R_ *= .78
        elif k == 2:
            R_ *= .80
        horloge_murale(r, x0 + u, 1.385, z, R_, k)
    sculpte("pendule", x0 + .24, 1.24, .957, 1.05, c={"laque": r.choice([(.045, .11, .09), (.30, .04, .05), (.05, .05, .055)])}), sculpte("pendule", x0 + .74, 1.24, .957, .80, c={"laque": (.52, .46, .36)})
    lueur(x0 + .5, .72, 2.95, (1, .82, .58), 6, .1)


def j_mur_niches(r, x0, p):
    """A cabinet of walnut lit from within: busts, boxes, watches; drawers of brass below."""
    fond_(x0, clair(p["bois"], .6), "bois")
    bloc(x0 + .02, x0 + .98, 1.37, 1.39, .98, 2.86, p["accent"], "tissu", 0)
    for x in (x0, x0 + .965):
        bloc(x, x + .035, 1.0, 1.40, 0, 2.94, p["bois"], "bois", .005)
    for z, d, h in ((2.90, .0, .06), (2.96, .05, .07), (3.03, .08, .04)):
        bloc(x0, x0 + 1, 1.0 - d, 1.42, z, z + h, clair(p["bois"], 1.2), "bois", .008)
    lum = pale(p["lueur"], .5)
    for j, z in enumerate((1.0, 1.42, 1.86, 2.24, 2.56)):
        planche(x0 + .03, x0 + .97, 1.04, 1.38, z, p["bois"], lum if j else None)
        if j in (0, 1):
            for i in range(3):
                e = 1.12 if j else 1.0
                collier(r, x0 + .20 + i * .30, 1.20, z, e, (i + j + r.randrange(3)) % 3, clair(p["mur"], .8) if (i + j) % 2 else (.70, .66, .58))
        elif j == 2:
            for i in range(6):
                sculpte("ecrin", x0 + .13 + i * .148, 1.16, z, 1.45, c={"bas": r.choice([(.30, .02, .05), (.03, .10, .20), (.04, .15, .10)]), "pierre": r.choice(GEMMES)})
        elif j == 3:
            for i in range(9):
                montre(r, x0 + .11 + i * .0975, 1.18, z, 1.55)
        else:
            sculpte("pendule", x0 + .24, 1.22, z, .78), sculpte("chat_bronze", x0 + .52, 1.20, z, .85), collier(r, x0 + .78, 1.20, z, .92, 0)
    bloc(x0 + .05, x0 + .95, 1.03, 1.045, 2.87, 2.88, lum, "neon", 0)
    for j in range(5):
        for i in range(3):
            x, z = x0 + .045 + i * .305, .08 + j * .176
            bloc(x, x + .295, 1.02, 1.04, z, z + .166, clair(p["bois"], 1.25), "bois", .008), rond(x + .1475, 1.02, z + .083, [(.016, 0), (.016, .004), (.010, .010), (.012, .016), (.001, .020)], p["metal"], "chrome", 20, math.pi / 2)


def j_comptoir(r, x0, p):
    """The case where the rings are: walnut below, velvet and light behind the glass; a lens on its arm."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .56, clair(p["bois"], .8), "bois", .006), bloc(x0, x0 + 1, .46, 1.0, 0, .08, NOIR, "laque", .004)
    for i in range(2):
        x = x0 + .03 + i * .49
        bloc(x, x + .45, .488, .50, .12, .52, p["bois"], "bois", .010), bloc(x + .05, x + .40, .478, .49, .17, .47, clair(p["bois"], 1.4), "bois", .012)
    bloc(x0, x0 + 1, .47, 1.0, .56, .585, p["metal"], "chrome", .004), bloc(x0, x0 + 1, .94, .98, .585, .96, p["accent"], "tissu", 0), bloc(x0, x0 + 1, .47, 1.02, .96, .99, p["bois"], "bois", .008), bloc(x0 + .03, x0 + .97, .53, .545, .945, .957, pale(p["lueur"], .55), "neon", 0)
    objet(boite(.96, .20, .20, "tissu", .01), (x0 + .5, .72, .585), clair(p["accent"], 1.2)), objet(boite(.96, .20, .03, "tissu", .008), (x0 + .5, .52, .585), clair(p["accent"], 1.3))
    for i in range(12):
        x = x0 + .075 + i * .0775
        tube([(x + .017 * math.cos(TAU * k / 20), .60, .638 + .017 * math.sin(TAU * k / 20)) for k in range(21)], .0035, LAITON if i % 3 else INOX, "chrome", 6), objet(tourne([(.001, 0), (.011, .010), (.008, .017), (.001, .018)], ["lampe"], 8), (x, .600, .650), r.choice(GEMMES))
    for i in range(8):
        if i in (2, 5):
            sculpte("ecrin", x0 + .10 + i * .115, .80, .785, 1.25, c={"pierre": r.choice(GEMMES)})
        else:
            montre(r, x0 + .10 + i * .115, .80, .785, 1.25)
    habille(bloc(x0 + .012, x0 + .988, .472, .478, .585, .96, BLANC, "laque", 0), cristal())
    for x in (x0, x0 + .982):
        bloc(x, x + .018, .47, .50, .56, .97, p["metal"], "chrome", .003)
    lueur(x0 + .3, .50, .90, (1, .84, .62), .8, .03), lueur(x0 + .7, .50, .90, (1, .84, .62), .8, .03)
    # On top: the lens on its arm, a watch laid open, a tray of tools.
    rond(x0 + .84, .72, .99, [(.06, 0), (.06, .012), (.014, .022), (.010, .05)], p["metal"], "chrome", 32), tube(courbe([(x0 + .84, .72, 1.03), (x0 + .88, .72, 1.18), (x0 + .80, .68, 1.30), (x0 + .70, .62, 1.27)]), .007, p["metal"], "chrome"), tube(cercle(x0 + .64, .60, 1.25, .060, 0, 360, 36), .008, p["metal"], "chrome"), habille(rond(x0 + .64, .602, 1.25, [(.056, 0), (.056, .003), (.001, .008)], BLANC, n=32, tilt=math.pi / 2), cristal())
    bloc(x0 + .52, x0 + .76, .54, .72, .99, 1.004, clair(p["mur"], 1.3), "tissu", .004), rond(x0 + .62, .62, 1.004, [(.040, 0), (.042, .004), (.036, .010), (.001, .008)], LAITON, "chrome", 32), collier(r, x0 + .16, .74, .99, 1.05, 2, (.70, .66, .58))
    for k in range(4):
        tube([(x0 + .30 + k * .035, .56, .998), (x0 + .32 + k * .035, .72, .998)], .0045, (INOX, LAITON)[k % 2], "chrome", 8)
        rond(x0 + .30 + k * .035, .55, .996, [(.007, 0), (.007, .05)], ((.40, .03, .02), (.03, .10, .30), (.05, .22, .09), (.62, .42, .10))[k], "laque", 12, math.pi / 2)


def j_vitrine_bustes(r, x0, p):
    """Velvet in steps, three busts, small boxes that shine."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .068, .08, .458, .484, p["metal"], "chrome", .003)
    for i, (u, y, h) in enumerate(((.20, .36, .14), (.52, .40, .30), (.82, .36, .10))):
        rond(x0 + u, y, .50, [(.15, 0), (.15, h - .012), (.146, h), (.001, h)], p["accent"], "tissu", 44), tube([(x0 + u + .151 * math.cos(TAU * k / 44), y + .151 * math.sin(TAU * k / 44), .506) for k in range(45)], .006, p["metal"], "chrome"), collier(r, x0 + u, y, .50 + h, (1.30, 1.45, 1.25)[i], (i + r.randrange(3)) % 3, ((.70, .66, .58), (.045, .04, .05), clair(p["mur"], .9))[i])
    for i in range(5):
        sculpte("ecrin", x0 + .10 + i * .20, .15, .50, 1.55, c={"bas": ((.30, .02, .05), (.03, .10, .20), (.04, .15, .10))[i % 3], "couvercle": ((.30, .02, .05), (.03, .10, .20), (.04, .15, .10))[i % 3], "pierre": r.choice(GEMMES)})
    lueur(x0 + .5, .0, 1.15, (1, .86, .66), 2.4, .05)


def j_vitrine_montres(r, x0, p):
    """Watches on a stair of leather, a great pocket watch that stands open, a clock of marble."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .068, .08, .458, .484, p["metal"], "chrome", .003)
    for j in range(3):
        bloc(x0 + .42, x0 + .97, .16 + j * .12, .30 + j * .12, .50, .56 + j * .10, clair(p["mur"], 1.2), "tissu", .008)
        for i in range(5):
            montre(r, x0 + .48 + i * .107, .23 + j * .12, .56 + j * .10, 1.45)
    x = x0 + .20
    sculpte("pendule", x0 + .68, .46, .86, .95)
    rond(x, .34, .50, [(.09, 0), (.09, .012), (.02, .03), (.015, .06)], p["metal"], "chrome", 32), horloge(x, .32, .73, .15, LAITON, None, (10, 9)), tube(cercle(x, .30, .915, .035, 0, 360, 24), .008, LAITON, "chrome"), rond(x, .31, .875, [(.016, 0), (.016, .02)], LAITON, "chrome", 20)
    tube(courbe([(x + .03, .30, .93), (x + .13, .22, .80), (x + .17, .14, .52), (x + .06, .13, .508), (x - .06, .15, .508), (x - .12, .12, .508)]), .005, LAITON, "chrome")


def j_plafond(r, x0, p):
    """Bells of brass, a glass drop under each."""
    y = -.38
    for u, z in ((.22, 2.62), (.52, 2.44), (.80, 2.72)):
        tube([(x0 + u, y, z + .18), (x0 + u, y, 3.2)], .004, NOIR, "mat", 6), rond(x0 + u, y, z, [(.100, 0), (.103, .004), (.094, .045), (.050, .110), (.022, .140), (.018, .180)], p["metal"], "chrome", 44), boul(x0 + u, y, z - .010, (.040, .040, .046), (1, .72, .40), "neon")


def j_vendeur(r, x0, p):
    x = x0 + .5
    personne(r, x, 1.14, (.70, .68, .62), (.05, .05, .06), gilet=(.05, .07, .10), peau=(.60, .40, .30), poil=(.48, .46, .43), barbe=True, lunettes=True, mains=((-.18, -.36, 1.16), (.17, -.36, 1.17)), manches=.70)
    montre(r, x - .02, .72, 1.13, 1.2, (.20, .07, .03), LAITON), tube([(x + .13, .76, 1.18), (x + .03, .72, 1.195)], .004, INOX, "chrome", 6)


def bijoutier(r, plan):
    p = MURS["bijoutier"]
    if plan == "fond":
        mur(p["mur"]), j_mur_niches(r, 0., p), j_mur_horloges(r, 3., p), boiserie(1, 3, .04, .92, 4, p["bois"]), bloc(1, 3, 1.28, 1.42, .92, .955, p["bois"], "bois", .006), bloc(1, 3, 1.37, 1.41, 3.06, 3.12, p["metal"], "chrome", .008)
        # The great clock, its works open: wheels that mesh, hands as long as an arm.
        x, z = 2.0, 2.02
        habille(rond(x, 1.395, z, [(.86, 0), (.86, .012), (.001, .012)], (.020, .060, .068), "laque", 90, math.pi / 2), matiere("tain", .16, 1.0)), rond(x, 1.38, z, [(.90, 0), (.92, .02), (.90, .05), (.85, .05), (.84, .02)], p["metal"], "chrome", 90, math.pi / 2), tube(cercle(x, 1.30, z, .955, 0, 360, 100), .011, p["lueur"], "neon")
        for u, v, R_, n, c, a, y in ((-.20, -.16, .42, 40, (.56, .36, .12), .0, 1.345), (.34, -.30, .24, 22, (.70, .30, .13), .07, 1.33), (.20, .26, .34, 32, (.60, .60, .60), .05, 1.355), (-.34, .40, .22, 20, (.56, .36, .12), .1, 1.33), (.52, .10, .14, 13, (.56, .36, .12), 0, 1.32), (-.55, -.50, .15, 14, (.70, .30, .13), .2, 1.335), (.02, -.62, .17, 16, (.60, .60, .60), .1, 1.34)):
            roue(x + u, y, z + v, R_, n, c, .018, a, 4 + n // 14)
        R.decoupe([[(k * math.cos(TAU * i / 90), k * math.sin(TAU * i / 90)) for i in range(90)] for k in (.80, .67)], x, 1.31, z, .012, (.74, .70, .60), "mat", biseau=.003)
        for k, m in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
            a = TAU * k / 12
            lettres(m, x + .74 * math.sin(a), 1.300, z + .74 * math.cos(a), .105, (.05, .025, .018), "mat", "georgiab", 0, .003)
        for a, L, w in ((TAU * (10 / 12 + 9 / 720), .44, .032), (TAU * 9 / 60, .64, .022)):
            s, c = math.sin(a), math.cos(a)
            prisme([(x + s * u + c * v, z + c * u - s * v) for u, v in ((-.12, -w * .6), (L * .72, -w), (L, 0), (L * .72, w), (-.12, w * .6))][::1], 1.285, 1.292, (.05, .05, .055), "laque", .002)
        rond(x, 1.283, z, [(.045, 0), (.045, .01), (.001, .02)], (.55, .04, .03), "laque", 28, math.pi / 2)
        for i, u in enumerate((1.22, 1.52, 1.82, 2.18, 2.48, 2.78)):
            collier(r, u, 1.20, .957, .80, i % 3, ((.70, .66, .58), (.045, .04, .05))[i % 2]) if i % 2 == 0 else sculpte("ecrin", u, 1.20, .957, 1.5, c={"pierre": r.choice(GEMMES)})
    elif plan == "milieu":
        vitrine(7, 1.3), j_comptoir(r, 0., p), j_comptoir(r, 1., p), j_comptoir(r, 3., p), j_vendeur(r, .95, p)
        personne(r, 3.36, 1.16, (.10, .09, .12), (.05, .05, .06), veste=(.20, .02, .05), long=.74, col="roule", chignon=True, peau=(.40, .23, .15), poil=(.02, .012, .01), mains=((-.24, -.30, 1.10), (.20, -.34, 1.16)), manches=.92)
        # An armchair where one thinks it over.
        club(2.50, .70, (.030, .14, .15), -.12, .84, 1, .98, mat="tissu")
    else:
        vitrine(6, 1.3), j_vitrine_bustes(r, .06, p), j_vitrine_montres(r, 2.94, p), j_plafond(r, .0, p), j_plafond(r, 3.0, p)


# ---- Leather.

CUIRS = [(.36, .14, .05), (.20, .07, .028), (.52, .29, .11), (.045, .040, .042), (.34, .035, .035), (.035, .15, .17), (.13, .20, .11)]


def rouleau(x, y, z, R_, L, c):
    """A hide rolled, its spiral to the street."""
    rond(x, y + L, z, [(R_ * .98, 0), (R_, .01), (R_, L)], c, "laque", 32, math.pi / 2), tube([(x + (R_ * .94 - R_ * .0165 * k) * math.cos(k * .42), y - .001, z + (R_ * .94 - R_ * .0165 * k) * math.sin(k * .42)) for k in range(50)], R_ * .040, clair(c, 1.9), "mat", 5)


def ceinture(x, y, z, L, c, boucle=LAITON):
    """A belt hung by its buckle."""
    bloc(x - .018, x + .018, y - .004, y + .004, z - L, z - .035, c, "laque", .002), prisme([(x - .018, z - L), (x, z - L - .022), (x + .018, z - L)], y - .004, y + .004, c, "laque", .001)
    tube([(x + a, y - .008, z + b) for a, b in ((-.026, 0), (.026, 0), (.026, -.05), (-.026, -.05), (-.026, 0))], .005, boucle, "chrome", 8), tube([(x, y - .012, z - .048), (x, y - .012, z - .002)], .0035, boucle, "chrome", 6)
    for k in range(5):
        boul(x, y - .005, z - L + .05 + k * .035, .0035, (.02, .012, .01), "mat")


def gant(x, y, z, e, c, s=1):
    """A glove on its wooden hand, fingers up."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.040, 0), (.034, .02), (.030, .05), (.034, .08)], c, "laque", 24, plat=.75), boul(0, 0, .115, (.044, .024, .052), c)
        for k in range(4):
            L = (.055, .070, .066, .046)[k]
            tube([(s * (k - 1.5) * .021, 0, .145), (s * (k - 1.5) * .025, -.003, .150 + L)], lambda t: .0115 - .002 * t, c, "laque", 12), boul(s * (k - 1.5) * .025, -.003, .150 + L, .0098, c)
        tube(courbe([(-s * .034, -.004, .095), (-s * .060, -.010, .130), (-s * .064, -.012, .160)]), lambda t: .013 - .003 * t, c, "laque", 12), boul(-s * .064, -.012, .160, .0100, c), tube([(.041 * math.cos(TAU * k / 24), .031 * math.sin(TAU * k / 24), .006) for k in range(25)], .005, clair(c, 1.6), "laque", 6)
        for k in (-1, 0, 1):
            tube([(k * .018, -.023, .095), (k * .021, -.021, .135)], .0018, clair(c, .5), "mat", 5)


def sacoche(r, x, y, z, e=1.0, c=None):
    """A satchel, stitched, its flap and two buckles, its strap over it."""
    c = c or r.choice(CUIRS)
    f, k_ = clair(c, .62), tuple(min(q * 1.6 + .06, 1) for q in c)
    with groupe(x, y, z, e=e):
        prisme(boucle([(-.150, .006), (.150, .006), (.160, .05), (.152, .22), (-.152, .22), (-.160, .05)]), 0, .10, c, "laque", .016), prisme(boucle([(-.156, .232), (-.160, .20), (-.150, .105), (0, .092), (.150, .105), (.160, .20), (.156, .232)]), -.012, .06, clair(c, 1.12), "laque", .008)
        tube(courbe([(-.146, -.014, .215), (-.140, -.0145, .118), (0, -.0145, .104), (.140, -.0145, .118), (.146, -.014, .215)]), .0020, k_, "mat", 5), tube(courbe([(-.14, .05, .225), (-.12, .05, .34), (0, .05, .39), (.12, .05, .34), (.14, .05, .225)]), .0075, f, "laque", 8)
        for s in (-1, 1):
            bloc(s * .085 - .013, s * .085 + .013, -.020, -.010, .045, .205, f, "laque", .002), tube([(s * .085 + a, -.024, .100 + b) for a, b in ((-.018, 0), (.018, 0), (.018, .030), (-.018, .030), (-.018, 0))], .0035, LAITON, "chrome", 6)


def m_mur_sacs(r, x0, p):
    """Shelves of bags, lit; cases at the top, wallets in the drawer at the foot."""
    fond_(x0, p["mur"])
    lum = pale(p["lueur"], .5)
    for x in (x0, x0 + .97):
        bloc(x, x + .03, 1.02, 1.40, 0, 2.62, p["bois"], "bois", .005)
    for j, z in enumerate((.10, .52, .94, 1.36, 1.78, 2.20, 2.62)):
        planche(x0 + .02, x0 + .98, 1.02, 1.40, z, p["bois"], lum if j else None)
        if j == 6:
            sculpte("valise", x0 + .33, 1.24, z, 1.0, c={"corps": r.choice(CUIRS[:3])}), sculpte("valise", x0 + .78, 1.24, z, .78, c={"corps": r.choice(CUIRS[4:])})
        elif j < 6:
            for i in range(3):
                k, c = r.randrange(5), r.choice(CUIRS)
                if k < 2:
                    sacoche(r, x0 + .19 + i * .31, 1.14, z, .86, c)
                else:
                    sac_(r, x0 + .19 + i * .31, 1.14, z, .84, c, (0, 1, 3)[k - 2])
                if i == 1:
                    prix(r, x0 + .345, 1.05, z + .01, .7)


def m_mur_cuirs(r, x0, p):
    """The stock of hides: a rack of rolls, their ends to the street; tools in a row; two skins that hang."""
    fond_(x0, clair(p["mur"], .8))
    cs = [r.choice(CUIRS) for _ in range(8)]
    for j in range(6):
        for i in range(6 - j % 2):
            rouleau(x0 + .105 + i * .160 + (.080 if j % 2 else 0), 1.02 + r.uniform(0, .02), .095 + j * .142, .074, .34, clair(cs[(i * 3 + j * 5) % 8], r.uniform(.85, 1.2)))
    bloc(x0, x0 + 1, .99, 1.40, 0, .022, p["bois"], "bois", .004), bloc(x0, x0 + 1, 1.0, 1.40, .905, .94, p["bois"], "bois", .006)
    for x in (x0, x0 + .975):
        bloc(x, x + .025, 1.0, 1.40, 0, .92, p["bois"], "bois", .004)
    # Tools held by a strap on the wall.
    bloc(x0 + .04, x0 + .96, 1.36, 1.39, 1.08, 1.62, clair(p["bois"], .8), "bois", .006)
    for i in range(11):
        x, h = x0 + .10 + i * .080, r.uniform(.10, .15)
        rond(x, 1.335, 1.40, [(.008, 0), (.015, .03), (.012, h * .7), (.015, h)], r.choice([(.42, .20, .07), (.40, .03, .02), (.60, .42, .20)]), "bois", 14), tube([(x, 1.335, 1.40), (x, 1.335, 1.40 - r.uniform(.10, .18))], .0055, INOX, "chrome", 6)
        if i % 3 == 0:
            bloc(x - .020, x + .020, 1.332, 1.338, 1.19, 1.25, INOX, "chrome", .006)
    bloc(x0 + .05, x0 + .95, 1.318, 1.324, 1.425, 1.455, (.20, .07, .028), "laque", .002)
    # The skins: an outline with four legs, on a bar.
    tube([(x0 + .03, 1.26, 2.92), (x0 + .97, 1.26, 2.92)], .012, p["metal"], "chrome")
    for i, u in enumerate((.27, .74)):
        c, g = (CUIRS[0], CUIRS[2], CUIRS[5], CUIRS[1])[(i + r.randrange(2) * 2) % 4], r.uniform(0, 9)
        q = [(.055, 0), (.085, -.055), (.175, -.030), (.232, -.085), (.165, -.175), (.142, -.34), (.150, -.52), (.228, -.60), (.205, -.685), (.110, -.665), (.040, -.72), (.010, -.88)]
        q = R.lisse([(-a, b) for a, b in q] + q[::-1], n=6)
        R.decoupe([q], x0 + u, 1.25 + .03 * i, 2.90 - .16 * i, .012, c, "laque", biseau=.004)
        for s in (-1, 1):
            tube([(x0 + u + s * .040, 1.235, 2.93), (x0 + u + s * .040, 1.235 + .03 * i, 2.87 - .16 * i)], .005, LAITON, "chrome", 6)


def m_mur_ceintures(r, x0, p):
    """Belts by their buckles, hats on pegs above, gloves on wooden hands below."""
    fond_(x0, p["mur"]), lames(x0, x0 + 1, 0, 1.0, .125, clair(p["bois"], .9), r), bloc(x0, x0 + 1, 1.30, 1.42, 1.0, 1.03, p["bois"], "bois", .006)
    for z, n in ((2.92, 3), (2.52, 3)):
        planche(x0 + .03, x0 + .97, 1.04, 1.38, z - .06, p["bois"], pale(p["lueur"], .5))
        for i in range(n):
            chapeau_(r, x0 + .19 + i * .31, 1.20, z - .055, (0, 0, 2)[(i + (n if z > 2.7 else 1)) % 3], r.choice([(.32, .16, .07), (.10, .085, .07), (.36, .035, .035), (.05, .13, .15), (.55, .46, .33)]), .98)
    tube([(x0 + .04, 1.28, 2.24), (x0 + .96, 1.28, 2.24)], .011, p["metal"], "chrome")
    for i in range(11):
        ceinture(x0 + .09 + i * .082, 1.265, 2.215, r.uniform(.86, 1.02), r.choice(CUIRS), r.choice([LAITON, INOX]))
    for i in range(5):
        gant(x0 + .12 + i * .19, 1.20, 1.03, .92, r.choice(CUIRS), 1 if i % 2 else -1)
    for i in range(3):
        rouleau(x0 + .20 + i * .30, 1.14, .12, .10, .20, CUIRS[i])
        sac_(r, x0 + .20 + i * .30, 1.18, .46, .95, CUIRS[(i * 2 + 1) % 7], (0, 1, 3)[i])
    planche(x0 + .03, x0 + .97, 1.06, 1.38, .455, p["bois"], pale(p["lueur"], .5))


def m_etabli(r, x0, p):
    """The bench: a thick board, the machine, what is being sewn, thread, wax."""
    bloc(x0, x0 + 1, .46, 1.02, .86, .94, clair(p["bois"], 1.5), "bois", .010), bloc(x0 + .03, x0 + .97, .56, .98, .16, .19, p["bois"], "bois", .006)
    for x in (x0 + .03, x0 + .90):
        for y in (.50, .92):
            bloc(x, x + .07, y, y + .06, 0, .86, p["bois"], "bois", .008)
    bloc(x0 + .12, x0 + .88, .49, .52, .72, .86, clair(p["bois"], 1.2), "bois", .008)
    for u in (.31, .69):
        rond(x0 + u, .49, .79, [(.018, 0), (.018, .004), (.010, .012), (.013, .020), (.001, .024)], p["metal"], "chrome", 20, math.pi / 2)
    for i in range(4):
        rouleau(x0 + .17 + i * .22, .58, .275, .082, .34, CUIRS[(i * 2 + 1) % 7])
    sculpte("machine_coudre", x0 + .30, .74, .94, 1.12)
    with groupe(x0 + .13, .60, .955, turn=.2):
        objet(tole(1, 1, lambda s, t: ((s - .5) * .24, (t - .5) * .16, .004 + .008 * math.sin(s * 7) * t), "laque", (16, 6)), (0, 0, 0), CUIRS[2])
    sacoche(r, x0 + .78, .74, .945, .78, CUIRS[0])
    for i in range(5):
        x = x0 + .58 + (i % 3) * .052
        rond(x, .55 + (i // 3) * .05, .94, [(.018, 0), (.018, .006), (.010, .008), (.010, .040), (.018, .042), (.018, .048)], (.50, .28, .12), "bois", 20), rond(x, .55 + (i // 3) * .05, .948, [(.016, 0), (.016, .034)], VIFS[(i * 3) % 8], "tissu", 18)
    rond(x0 + .92, .58, .94, [(.036, 0), (.040, .09)], (.05, .13, .15), "laque", 28)
    for i in range(6):
        a = i * 1.05
        tube([(x0 + .92 + .014 * math.cos(a), .58 + .014 * math.sin(a), .96), (x0 + .92 + .045 * math.cos(a), .58 + .03 * math.sin(a), 1.12 + .02 * (i % 3))], .006, ((.42, .20, .07), INOX, (.40, .03, .02))[i % 3], "laque", 8)


def m_malles(r, x0, p):
    """Cases one on the other, a hat on top."""
    sculpte("malle", x0 + .5, .74, 0, 1.38, c={"corps": r.choice([(.10, .17, .15), (.30, .11, .04), (.05, .10, .20)])})
    sculpte("valise", x0 + .40, .74, .53, 1.25, c={"corps": CUIRS[2], "coins": CUIRS[1]}), sculpte("valise", x0 + .84, .78, .53, .82, c={"corps": CUIRS[4]})
    chapeau_(r, x0 + .84, .76, .80, 0, (.50, .42, .30), 1.0)


def m_vitrine_voyage(r, x0, p):
    """A case, a satchel, gloves."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .068, .08, .458, .484, p["metal"], "chrome", .003)
    sculpte("valise", x0 + .29, .38, .50, 1.06, c={"corps": CUIRS[0]}), sculpte("valise", x0 + .27, .40, .885, .72, turn=.12, c={"corps": CUIRS[5], "coins": CUIRS[1]}), sacoche(r, x0 + .74, .32, .50, 1.18, CUIRS[4])
    gant(x0 + .60, .17, .50, .80, CUIRS[1], 1), gant(x0 + .50, .17, .50, .80, CUIRS[1], -1), rouleau(x0 + .88, .12, .550, .050, .07, CUIRS[2]), prix(r, x0 + .16, .13, .51)


def m_vitrine_chapeaux(r, x0, p):
    """Hats on stands of unequal height, belts rolled, small leather."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .068, .08, .458, .484, p["metal"], "chrome", .003)
    for u, y, h, c, k in ((.20, .36, .26, (.36, .035, .035), 0), (.55, .40, .44, (.09, .075, .06), 0), (.84, .36, .16, (.42, .24, .10), 0)):
        rond(x0 + u, y, .50, [(.075, 0), (.070, .012), (.016, .025), (.013, h * .5), (.020, h * .55), (.012, h * .6), (.012, h)], p["metal"], "chrome", 28), chapeau_(r, x0 + u, y, .50 + h - .05, k, c, 1.22)
    for i in range(4):
        c = CUIRS[(i * 3 + 2) % 7]
        rouleau(x0 + .12 + i * .115, .13, .546, .046, .036, c)
    for i in range(4):
        x, c = x0 + .60 + i * .105, CUIRS[(i * 2 + 4) % 7]
        with groupe(x, .20, .50, tilt=-.18):
            bloc(-.044, .044, 0, .016, 0, .105, c, "laque", .005), bloc(-.044, .044, -.004, .002, .040, .062, clair(c, .6), "laque", .002), rond(0, -.004, .051, [(.007, 0), (.007, .004)], LAITON, "chrome", 14, math.pi / 2)


def m_plafond(r, x0, p):
    """A bar of wood on ropes; bags and straps that hang; an enamelled lamp."""
    y = -.38
    tube([(x0 + .05, y, 2.98), (x0 + .95, y, 2.98)], .015, p["bois"], "bois")
    for u in (.10, .90):
        tube([(x0 + u, y, 2.98), (x0 + u, y, 3.2)], .006, (.45, .32, .16), "tissu", 6)
    k = r.randrange(3)
    for i, u in enumerate((.20, .52, .82)):
        if (i + k) % 3 == 0:
            ceinture(x0 + u - .05, y - .02, 2.955, .46, CUIRS[(i + 1) % 7]), ceinture(x0 + u + .02, y - .02, 2.955, .54, CUIRS[(i + 4) % 7], INOX), ceinture(x0 + u + .09, y - .02, 2.955, .42, CUIRS[(i + 2) % 7])
        elif (i + k) % 3 == 1:
            sacoche(r, x0 + u, y - .05, 2.62, .90, r.choice(CUIRS))
        else:
            sac_(r, x0 + u, y - .05, 2.60, .84, r.choice(CUIRS), r.choice((0, 3)))


def m_vendeur(r, x0, p):
    x = x0 + .5
    personne(r, x, 1.18, (.58, .55, .48), (.05, .06, .09), tablier=(.26, .10, .04), barbe=True, poil=(.32, .11, .03), peau=(.58, .38, .28), mains=((-.24, -.34, 1.12), (.22, -.36, 1.14)), manches=.52)


def maroquinier(r, plan):
    p = MURS["maroquinier"]
    if plan == "fond":
        mur(p["mur"]), mur_suite(r, (m_mur_sacs, m_mur_cuirs, m_mur_ceintures, m_mur_sacs), p)
    elif plan == "milieu":
        vitrine(10, 1.3), m_etabli(r, .02, p), m_vendeur(r, .12, p), m_malles(r, 2.98, p)
        # The saddle, on its trestle, on a rug.
        image(20, 1.40, .30, .001, 1.20, .02), bloc(1.35, 2.65, .20, 1.20, 0, .012, (.34, .05, .035), "tissu", 0), sculpte("selle", 2.02, .72, .012, 1.30), lueur(1.9, -.3, 1.6, (1, .84, .62), 8, .2)
        personne(r, 2.76, 1.22, (.62, .58, .50), (.10, .09, .08), veste=(.05, .14, .15), long=.72, chignon=True, longs=True, peau=(.62, .42, .32), poil=(.12, .045, .018), mains=((-.32, -.32, 1.10), (.24, -.12, 1.0)), manches=.92)
    else:
        vitrine(10, 1.3), m_vitrine_voyage(r, .06, p), m_vitrine_chapeaux(r, 2.94, p), m_plafond(r, .02, p), m_plafond(r, 2.98, p)
        panneau(1.24, 2.76, 2.52, 3.02, (.060, .022, .010), y=-.40), lettres("Cousu main", 2, -.43, 2.80, .235, (1, .30, .05), "neon", "georgiaz", .0062)
        tube(courbe([(1.40 + .1 * k, -.43, 2.60 + (.018 if k % 2 else -.018)) for k in range(13)], 5), .006, (1, .62, .30), "neon")


# ---- Hair.

TEINTES = [(.85, .06, .30), (.06, .45, .72), (.92, .55, .04), (.42, .10, .62), (.10, .62, .42), (.88, .20, .04), (.78, .72, .60), (.04, .16, .55)]


def perruque(r, x, y, z, coupe, c, e=1.0, peau=(.66, .60, .54)):
    """A head of plaster on its foot, and its hair."""
    with groupe(x, y, z, e=e):
        rond(0, .01, 0, [(.070, 0), (.072, .010), (.050, .022), (.044, .040), (.046, .13)], peau, "peau", 32), R.visage(0, 0, .205, peau, c, None, coupe)


def bouteille_(r, x, y, z, c, e=1.0, k=0):
    """Shampoo, spray, tube, jar."""
    with groupe(x, y, z, e=e):
        if k == 0:
            rond(0, 0, 0, [(.026, 0), (.030, .006), (.030, .13), (.024, .148), (.012, .152)], c, n=24), rond(0, 0, .150, [(.013, 0), (.013, .022), (.005, .026), (.005, .045)], (.76, .74, .70), n=16), tube([(0, 0, .194), (0, -.034, .194), (0, -.040, .184)], .005, (.76, .74, .70)), rond(0, 0, .045, [(.0306, 0), (.0306, .055)], (.76, .74, .70), "mat", 24), rond(0, 0, .066, [(.0310, 0), (.0310, .014)], clair(c, .7), "mat", 24)
        elif k == 1:
            rond(0, 0, 0, [(.022, 0), (.025, .006), (.025, .17), (.018, .182)], c, "metal", 24), rond(0, 0, .182, [(.018, 0), (.019, .040), (.014, .046), (.001, .046)], (.05, .05, .055), n=20), rond(0, 0, .05, [(.0256, 0), (.0256, .07)], (.76, .74, .70), "mat", 24)
        elif k == 2:
            prisme([(-.022, .02), (.022, .02), (.028, .15), (-.028, .15)], -.012, .012, c, "laque", .006), rond(0, 0, 0, [(.016, 0), (.016, .022)], (.05, .05, .055), n=18), bloc(-.017, .017, -.0145, -.011, .06, .11, (.76, .74, .70), "mat", 0)
        else:
            rond(0, 0, 0, [(.036, 0), (.040, .006), (.040, .046)], c, n=28), rond(0, 0, .046, [(.042, 0), (.042, .020), (.038, .024), (.001, .024)], (.70, .71, .72), "chrome", 28)


def c_mur_miroir(r, x0, p):
    """The mirror, a line of light all round, its board, what dries and what curls."""
    fond_(x0, p["mur"])
    for i in range(8):
        rond(x0 + .0625 + i * .125, 1.41, 0, [(.060, 0), (.060, .84)], clair(p["accent"], .85), "laque", 20)
    bloc(x0, x0 + 1, 1.0, 1.42, .84, .885, p["bois"], "laque", .012)
    q = boucle([(x0 + .14, 1.06), (x0 + .86, 1.06), (x0 + .92, 1.16), (x0 + .92, 2.36), (x0 + .80, 2.62), (x0 + .5, 2.68), (x0 + .20, 2.62), (x0 + .08, 2.36), (x0 + .08, 1.16)])
    prisme(q, 1.365, 1.40, p["metal"], "chrome", .008), habille(prisme([(x0 + .5 + (a - x0 - .5) * .965, 1.87 + (b - 1.87) * .980) for a, b in q], 1.350, 1.366, (.085, .125, .145), "chrome", .002), matiere("tain", .16, 1.0))
    for u, z, k in ((.30, 2.30, .034), (.50, 2.38, .026), (.68, 2.28, .034)):
        rond(x0 + u, 1.349, z, [(k, 0), (k, .001), (.001, .001)], clair(pale(p["lueur"], .35), .55), "lampe", 24, math.pi / 2)
    tube([(x0 + .5 + (a - x0 - .5) * 1.02, 1.335, 1.87 + (b - 1.87) * 1.012) for a, b in q + q[:1]], .013, pale(p["lueur"], .35), "neon")
    for x, y, m in zip([x0 + .12 + i * .072 for i in range(5)], (1.14, 1.20, 1.12, 1.18, 1.14), range(5)):
        bouteille_(r, x, y, .885, r.choice(TEINTES), 1.05, r.randrange(4))
    sculpte("seche_cheveux", x0 + .72, 1.12, .885, 1.05, c={"corps": r.choice(TEINTES)})
    rond(x0 + .56, 1.12, .885, [(.034, 0), (.036, .10)], (.76, .74, .70), n=24)
    for i in range(5):
        a = i * 1.3
        tube([(x0 + .56 + .012 * math.cos(a), 1.12, .90), (x0 + .56 + .035 * math.cos(a), 1.12 + .02 * math.sin(a), 1.06 + .02 * (i % 2))], .007, (NOIR, p["accent"], p["metal"])[i % 3], "laque", 8)
    for u in (.25, .75):
        rond(x0 + u, 1.20, 2.92, [(.05, 0), (.045, .06), (.018, .10), (.012, .28)], p["metal"], "chrome", 28), boul(x0 + u, 1.20, 2.92, .045, (1, .86, .72), "neon")


def c_mur_perruques(r, x0, p):
    """Heads in a row, each in its niche, no two of the same colour."""
    fond_(x0, clair(p["accent"], .45))
    lum, cs, ks = pale(p["lueur"], .5), r.sample(TEINTES, 8), [5, 6, 7, 8, 9, 10, 2, 1]
    r.shuffle(ks)
    for j in range(4):
        z = .62 + j * .60
        planche(x0 + .02, x0 + .98, 1.04, 1.40, z, p["bois"], lum, "laque", .03)
        for i in range(2):
            x = x0 + .26 + i * .48
            prisme(arche(x, z, .42, .54, 24), 1.375, 1.39, clair(p["mur"], 1.2) if (i + j) % 2 else clair(p["bois"], .8), "laque", .003), tube([(x - .205, 1.372, z)] + list(reversed(cercle(x, 1.372, z + .335, .205, 0, 180, 24))) + [(x + .205, 1.372, z)], .006, p["metal"], "chrome", 8)
            perruque(r, x, 1.20, z, ks[j * 2 + i], cs[j * 2 + i], 1.10, ((.66, .60, .54), (.30, .17, .11), (.05, .05, .055))[(i + j) % 3])
    for i in range(3):
        bloc(x0 + .04 + i * .31, x0 + .33 + i * .31, 1.06, 1.08, .06, .55, p["bois"], "laque", .010), rond(x0 + .185 + i * .31, 1.06, .46, [(.016, 0), (.016, .012), (.001, .018)], p["metal"], "chrome", 18, math.pi / 2)
    planche(x0 + .02, x0 + .98, 1.02, 1.40, 3.02, p["bois"], lum, "laque", .03)


def c_mur_produits(r, x0, p):
    """All the colours there are, in their order, from the floor to the lintel."""
    fond_(x0, p["bois"])
    import colorsys
    lum, g = pale(p["lueur"], .6), r.random()
    for j in range(9):
        z = .10 + j * .34
        planche(x0 + .02, x0 + .98, 1.06, 1.40, z, (.74, .72, .68), lum if j else None, "laque", .02)
        k, n = (0, 2, 1, 3)[(j + int(g * 9)) % 4], 12
        for i in range(n):
            if r.random() > .04:
                c = tuple(v ** 2.2 for v in colorsys.hsv_to_rgb((g + (j + i / n) / 9) % 1, .80, .86))
                bouteille_(r, x0 + .075 + i * .0775, 1.16 + r.uniform(-.004, .004), z, c, 1.08, k)
                if k == 3:
                    bouteille_(r, x0 + .075 + i * .0775, 1.16, z + .076, c, 1.08, k)
    for x in (x0, x0 + .982):
        bloc(x, x + .018, 1.05, 1.40, 0, 3.0, p["metal"], "chrome", .003)


def c_comptoir(r, x0, p):
    """The desk: a curve of pink ribs, a board, a head, brushes in glasses, a dryer."""
    for i in range(16):
        rond(x0 + .031 + i * .0625, .52, .08, [(.031, 0), (.031, .84)], p["accent"] if i % 8 < 5 else p["bois"], "laque", 16)
    bloc(x0, x0 + 1, .53, 1.0, 0, .92, clair(p["accent"], .5), "laque", .004), bloc(x0, x0 + 1, .47, .53, 0, .08, p["metal"], "chrome", .004), bloc(x0, x0 + 1, .45, 1.02, .92, .97, p["bois"], "laque", .014), bloc(x0 + .02, x0 + .98, .478, .488, .905, .918, p["lueur"], "neon", 0)
    perruque(r, x0 + .18, .74, .97, r.choice((5, 7, 10)), r.choice(TEINTES), .92)
    sculpte("seche_cheveux", x0 + .52, .62, .97, 1.0, c={"corps": r.choice(TEINTES)})
    for i in range(3):
        x = x0 + .72 + i * .085
        habille(rond(x, .60, .97, [(.032, 0), (.034, .006), (.034, .12), (.031, .122)], BLANC, n=28), cristal()), rond(x, .60, .976, [(.031, 0), (.031, .07)], ((.10, .45, .70), (.80, .12, .30), (.10, .55, .40))[i], "verre", 24)
        for q in (-1, 1):
            bloc(x + q * .010 - .008, x + q * .010 + .008, .598, .602, .985, 1.15 + .02 * q, (NOIR, (.76, .74, .70))[(i + q) % 2], "laque", .002)
    for i in range(5):
        bloc(x0 + .66 + .008 * (i % 2), x0 + .92 + .01 * (i % 3), .78, .96, .97 + i * .012, .981 + i * .012, VIFS[(i * 3 + 1) % 8], "mat", .002)


def c_vitrine_tetes(r, x0, p):
    """Three heads at three heights, a comb as long as an arm."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "laque", .012), bloc(x0 + .02, x0 + .98, .068, .08, .458, .472, p["lueur"], "neon", 0)
    ks, cs = r.sample((5, 6, 7, 8, 10), 3), r.sample(TEINTES, 3)
    for i, (u, h) in enumerate(((.18, .12), (.50, .26), (.82, .06))):
        rond(x0 + u, .36, .50, [(.115, 0), (.115, h - .01), (.108, h), (.001, h)], (p["accent"], p["mur"], (.76, .50, .08))[i], "laque", 44), perruque(r, x0 + u, .36, .50 + h, ks[i], cs[i], 1.22, ((.66, .60, .54), (.05, .05, .055), (.30, .17, .11))[i])
    bloc(x0 + .22, x0 + .80, .16, .175, .555, .600, p["accent"], "laque", .006)
    for i in range(27):
        bloc(x0 + .235 + i * .0205, x0 + .245 + i * .0205, .162, .173, .50, .560, p["accent"], "laque", .002)


def c_vitrine_produits(r, x0, p):
    """A pyramid of bottles, a dryer on its stand, curlers."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "laque", .012), bloc(x0 + .02, x0 + .98, .068, .08, .458, .472, p["lueur"], "neon", 0)
    for j in range(3):
        bloc(x0 + .05 + j * .07, x0 + .57 - j * .07, .24 + j * .09, .52, .50 + j * .14, .64 + j * .14, clair(p["mur"], 1.1 + .3 * j), "laque", .008)
        for i in range(6 - 2 * j + (j == 2)):
            bouteille_(r, x0 + .31 + (i - (5 - 2 * j + (j == 2)) / 2) * .084, .29 + j * .09, .64 + j * .14, TEINTES[(i + j * 3) % 8], 1.15, (0, 1, 0)[j])
    for i in range(6):
        bouteille_(r, x0 + .09 + i * .086, .16, .50, TEINTES[(i * 3 + 2) % 8], .95, 3)
    rond(x0 + .80, .34, .50, [(.11, 0), (.11, .30), (.10, .31), (.001, .31)], p["accent"], "laque", 44), sculpte("seche_cheveux", x0 + .80, .34, .81, 1.35, c={"corps": (.76, .50, .08)})
    for i in range(7):
        x, z = x0 + .68 + (i % 4) * .070 + (.035 if i > 3 else 0), .53 + (i // 4) * .052
        rond(x, .16, z, [(.028, 0), (.028, .09)], TEINTES[(i * 5) % 8], "laque", 22, math.pi / 2), rond(x, .068, z, [(.018, 0), (.018, .002), (.001, .002)], (.05, .05, .055), "mat", 18, math.pi / 2)


def c_plafond(r, x0, p):
    """Balls of coloured glass at every height."""
    for u, z, c in zip((.16, .42, .66, .88), r.sample((2.44, 2.56, 2.70, 2.84), 4), r.sample([(.80, .28, .40), (.24, .62, .64), (.82, .60, .28), (.52, .36, .68), (.80, .44, .26)], 4)):
        globe(x0 + u, -.38, z, .085, c)


def c_vendeur(r, x0, p):
    R.personne(x0 + .5, 1.12, (.05, .05, .06), (.06, .07, .10), (.60, .39, .29), (.88, .10, .36), ((-.31, -.10, 1.16), (.30, -.08, 1.14)), ((-.20, -.36, 1.20), (.20, -.36, 1.12)), None, clair(p["mur"], .7), 0, False, False, 0, 8, True)
    sculpte("seche_cheveux", x0 + .27, .70, 1.10, .92, c={"corps": (.76, .50, .08)})


def ciseaux_neon(x, y, z, e, a, c, c2):
    """Scissors drawn in one line of light, open."""
    for s in (-1, 1):
        d = lambda u, v: (x + e * (u * math.cos(a) + s * v * math.sin(a)), y, z + e * (v * math.cos(a) - s * u * math.sin(a)))
        tube([d(s * .015, -.10), d(s * .028, .45), d(-s * .02, .62), d(-s * .020, -.02), d(s * .015, -.10)], .008, c, "neon"), tube([d(-s * .05 + .10 * math.cos(TAU * k / 28), -.24 + .135 * math.sin(TAU * k / 28)) for k in range(29)], .009, c2, "neon")


def coiffure(r, plan):
    p = MURS["coiffure"]
    if plan == "fond":
        mur(p["mur"]), mur_suite(r, (c_mur_miroir, c_mur_perruques, c_mur_miroir, c_mur_produits), p)
    elif plan == "milieu":
        vitrine(9, 1.3), c_comptoir(r, 2.98, p)
        # Two of them under the bells of heat, one who waits with a magazine; the one who is cut.
        for x, c, cl in ((.44, (.05, .30, .32), (.76, .20, .28)),):
            sculpte("fauteuil_salon", x, .74, 0, 1.12, c={"assise": clair(p["accent"], .9), "dossier": clair(p["accent"], .9), "bras": clair(p["accent"], .9)}), sculpte("casque_salon", x + .02, .98, .02, 1.0, c={"cloche": (.76, .50, .08)})
            assis(r, x, .66, .54, (.60, .52, .12), (.05, .10, .20), peau=(.40, .23, .15), poil=(.02, .012, .01), chignon=True, mains=((-.15, -.36, .74), (.15, -.36, .74)), manches=.60, chaussures=(.70, .08, .20))
            with groupe(x, .30, .72, tilt=.35):
                bloc(-.13, .13, 0, .008, 0, .17, p["accent"], "mat", .003), image(12, -.128, -.003, .004, .125, .162), image(14, .003, -.003, .004, .125, .162)
        x = 1.88
        sculpte("fauteuil_salon", x, .74, 0, 1.12)
        def client():
            cape = lambda s, t: ((.075 + .30 * (1 - t) ** .7 + .014 * math.sin(s * TAU * 8) * (1 - t)) * math.cos(TAU * s), -.10 * (1 - t) + (.075 + .36 * (1 - t) ** .75 + .014 * math.sin(s * TAU * 8) * (1 - t)) * math.sin(TAU * s), .52 + .66 * t - .10 * (1 - t) * math.sin(TAU * s))
            objet(tole(1, 1, cape, "tissu", (90, 24)), (0, 0, 0), (.05, .05, .06)), tube([(.082 * math.cos(TAU * k / 28), .082 * math.sin(TAU * k / 28), 1.165) for k in range(29)], .014, p["accent"], "tissu", 10)
            for k in range(26):
                a, q = r.uniform(math.pi * 1.05, TAU * .98), r.uniform(.15, .85)
                b = cape(a / TAU, q)
                tube([(b[0], b[1] - .008, b[2]), (b[0] + r.uniform(-.03, .03), b[1] - .010, b[2] + r.uniform(-.02, .02))], .0035, (.04, .45, .55), "mat", 5)
            tube([(0, .01, 1.10), (0, .01, 1.24)], .052, (.58, .37, .27), "peau", 20), R.visage(0, 0, 1.325, (.60, .38, .28), (.03, .42, .55), None, 6)
            for s in (-1, 1):
                tube(courbe([(s * .11, -.32, .54), (s * .12, -.44, .40), (s * .11, -.44, .22)]), .058, (.10, .16, .30), "tissu", 16), objet(boite(.10, .26, .08, "laque", .03), (s * .11, -.60, .20), (.74, .72, .68))
        R.groupe(client, x, .74, .03, .10)
        R.personne(2.50, .98, (.05, .05, .06), (.06, .07, .10), (.62, .42, .32), (.88, .10, .36), ((-.30, -.10, 1.18), (.30, -.05, 1.12)), ((-.42, -.24, 1.42), (-.02, -.36, 1.20)), None, (.76, .50, .08), -.10, False, False, 0, 8, True)
        for s in (-1, 1):
            tube([(2.06, .66, 1.50), (2.00 + s * .010, .64, 1.40 + s * .014)], .005, INOX, "chrome", 6)
        # The trolley: curlers, bowls of colour.
        for z in (.32, .58, .84):
            bloc(1.00, 1.38, .52, .82, z, z + .016, (p["accent"], p["bois"], p["accent"])[int(z * 4) % 3], "laque", .010)
            for i in range(4):
                bouteille_(r, 1.06 + i * .085, .60, z + .016, TEINTES[(i * 3 + int(z * 10)) % 8], .95, (i + int(z * 10)) % 4)
        for u in (1.015, 1.365):
            tube([(u, .66, .05), (u, .66, .96)], .010, p["metal"], "chrome"), boul(u, .66, .035, .034, NOIR)
    else:
        vitrine(10, 1.3), c_vitrine_tetes(r, .06, p), c_vitrine_produits(r, 2.94, p), c_plafond(r, 0., p), c_plafond(r, 3., p)
        panneau(1.30, 2.70, 2.44, 3.06, (.018, .050, .058), p["metal"], -.40), ciseaux_neon(1.62, -.43, 2.70, .50, .40, (.30, .85, 1), (1, .10, .30))
        # (A lock that curls away.)
        for k, c in enumerate(((1, .10, .30), (1, .45, .08), (.30, .85, 1))):
            h = 2.90 - .085 * k
            tube(courbe([(1.94, -.43, h), (2.10, -.43, h + .055), (2.26, -.43, h - .02), (2.40, -.43, h - .035), (2.52, -.43, h + .02), (2.60, -.43, h - .03), (2.55, -.43, h - .075), (2.50, -.43, h - .045)], 8), .009, c, "neon")


# ---- Where one washes.

def hublot(r, x, y, z, R_, etat=1):
    """The door of a machine. 0: empty and still; 1: linen that turns in its water; 2: linen that dries, blown about."""
    rond(x, y, z, [(R_ * 1.02, 0), (R_ * 1.06, .010), (R_ * 1.02, .030), (R_ * .86, .036), (R_ * .80, .020), (R_ * .80, 0)], INOX, "chrome", 56, math.pi / 2), rond(x, y + .001, z, [(R_ * .82, 0), (R_ * .82, .001), (.001, .001)], (.030, .034, .040) if etat != 1 else (.045, .13, .18), "laque", 48, math.pi / 2)
    for k in range(18 if etat == 0 else 0):
        q, a = R_ * (.30 + .22 * (k % 3)), k * 2.4
        boul(x + q * math.cos(a), y - .002, z + q * math.sin(a), .008, (.30, .31, .32), "metal")
    if etat:
        g = r.uniform(0, 9)
        for k in range(11 if etat == 1 else 13):
            c = clair(VIFS[int(g * 7 + k * 3) % 8], .9)
            if etat == 1:
                # (Swept round: arcs that follow the drum.)
                a0, q = g + k * .95, R_ * (.20 + .56 * ((k * .37) % 1))
                pts = [(x + q * (1 - .10 * i / 9) * math.cos(a0 + i * .17), y - .006 - .010 * (k % 3), z - R_ * .08 + q * .90 * (1 - .10 * i / 9) * math.sin(a0 + i * .17)) for i in range(10)]
                pts = [(a, b, h) if (a - x) ** 2 + (h - z) ** 2 < (R_ * .74) ** 2 else (x + (a - x) * .84, b, z + (h - z) * .84) for a, b, h in pts]
            else:
                a, q = g + k * 2.4, R_ * .56 * ((k + 1) / 13) ** .5
                u, v = x + q * math.cos(a), z - R_ * .16 + q * .8 * math.sin(a)
                pts = [(u + R_ * .26 * (i / 8 - .5) * math.cos(a * 3), y - .006 - .006 * (k % 4), v + R_ * .22 * (i / 8 - .5) * math.sin(a * 2) + R_ * .06 * math.sin(i * 1.3 + k)) for i in range(9)]
            tube(courbe(pts, 3), lambda t: R_ * (.115 + .035 * math.sin(t * 17 + k)) * max(math.sin(math.pi * (.10 + .80 * t)), .25), c, "tissu", 12)
        if etat == 1:
            # Suds at the line of the water.
            for k in range(26):
                a = r.uniform(-1, 1)
                boul(x + R_ * .70 * a, y - .024, z - R_ * .10 + r.uniform(-.018, .018), r.uniform(.006, .016), (.80, .84, .86))
    habille(rond(x, y - .018, z, [(R_ * .80, 0), (R_ * .74, .014), (R_ * .50, .034), (.001, .044)], BLANC, n=44, tilt=math.pi / 2), cristal()), bloc(x + R_ * .92, x + R_ * 1.10, y - .052, y - .030, z - .045, z + .045, (.05, .05, .055), "laque", .008)


def l_carreaux(x0, p):
    """White tiles, a band of colour at the height of the eyes."""
    fond_(x0, clair(p["mur"], .7))
    carreaux(x0, x0 + 1, 1.92, 3.2, .125, .0800, lambda i, j: p["accent"] if j in (1, 2) else clair(p["mur"], (.80 if (i * 7 + j * 3) % 5 else .70) * (1 - .028 * j)), 1.385)


def l_mur_machines(r, x0, p):
    """Two machines that wash, two that dry on top of them, their numbers."""
    l_carreaux(x0, p)
    n = int(r.uniform(1, 40)) * 2
    for i in range(2):
        x = x0 + .25 + i * .5
        bloc(x - .243, x + .243, 1.0, 1.40, .04, .95, (.74, .74, .72), "laque", .014), bloc(x - .243, x + .243, 1.0, 1.40, .965, 1.90, (.70, .72, .73), "laque", .014), bloc(x - .235, x + .235, .99, 1.01, .78, .93, p["accent"], "laque", .008), bloc(x - .235, x + .235, .99, 1.01, 1.78, 1.885, p["accent"], "laque", .008)
        hublot(r, x, .995, .43, .185, (1, 1, 0, 1)[r.randrange(4)]), hublot(r, x, .995, 1.37, .205, (2, 2, 0)[r.randrange(3)])
        # The panel: a drawer, a figure of light, a dial, keys, the slot for coins.
        bloc(x - .215, x - .085, .982, .992, .805, .905, (.74, .74, .72), "laque", .005), bloc(x - .055, x + .055, .985, .992, .835, .895, (.01, .03, .03), "laque", .003), lettres(f"{r.randrange(3, 48)}", x, .984, .864, .050, (.2, 1, .7), "neon", "bahnschrift", 0, .001)
        rond(x + .105, .992, .855, [(.034, 0), (.034, .010), (.026, .020), (.001, .022)], (.74, .74, .72), "laque", 28, math.pi / 2), tube([(x + .105, .966, .860), (x + .125, .966, .880)], .004, (.70, .08, .04), "mat", 6)
        for k in range(3):
            rond(x + .165 + .026 * (k % 2), .990, .815 + k * .032, [(.009, 0), (.009, .006), (.001, .006)], ((.1, 1, .4), (1, .5, .05), (1, .08, .05))[k], "lampe", 14, math.pi / 2)
        bloc(x - .20, x - .06, .984, .992, 1.805, 1.862, (.01, .03, .03), "laque", .003), lettres(f"{r.randrange(10, 59)}", x - .13, .982, 1.833, .046, (1, .45, .08), "neon", "bahnschrift", 0, .001)
        for k in range(3):
            rond(x + .02 + k * .070, .992, 1.833, [(.022, 0), (.022, .012), (.001, .014)], (.74, .74, .72) if k else (.76, .50, .08), "laque", 22, math.pi / 2)
        bloc(x - .20, x + .20, .99, 1.0, .07, .15, (.30, .31, .32), "metal", .004)
        for k in range(9):
            bloc(x - .18 + k * .042, x - .155 + k * .042, .986, .991, .085, .135, (.05, .05, .055), "mat", 0)
        rond(x, 1.375, 2.33, [(.095, 0), (.095, .012), (.088, .018), (.001, .018)], (.76, .76, .73), "laque", 40, math.pi / 2), lettres(f"{n + i + 1}", x, 1.350, 2.33, .115, p["accent"], "mat", "ariblk", 0, .002)
    bloc(x0, x0 + 1, 1.30, 1.36, 2.60, 2.635, p["metal"], "chrome", .005), bloc(x0 + .02, x0 + .98, 1.31, 1.335, 2.585, 2.598, p["lueur"], "neon", 0)
    tube([(x0, 1.30, 2.92), (x0 + 1, 1.30, 2.92)], .040, INOX, "chrome", 24)
    for u in (.25, .75):
        rond(x0 + u - .012, 1.30, 2.92, [(.044, 0), (.050, .006), (.050, .018), (.044, .024)], INOX, "chrome", 28).rotation_euler = (0, math.pi / 2, 0)


def l_mur_geantes(r, x0, p):
    """The great ones: a drum where a carpet would turn, over it a dryer as large."""
    l_carreaux(x0, p)
    for z0, z1, zc, e in ((.04, 1.0, .46, 1), (1.02, 1.94, 1.44, 2)):
        bloc(x0 + .06, x0 + .94, .96, 1.40, z0, z1, clair(p["accent"], 1.25) if e == 1 else (.72, .73, .73), "laque", .020), hublot(r, x0 + .5, .955, zc, .335 if e == 1 else .325, e)
        for s in (-1, 1):
            for z in (z0 + .06, z1 - .06):
                rond(x0 + .5 + s * .40, .958, z, [(.012, 0), (.012, .004), (.001, .006)], INOX, "chrome", 14, math.pi / 2)
    bloc(x0 + .12, x0 + .40, .945, .962, .855, .965, (.01, .03, .03), "laque", .004), lettres(f"{r.randrange(3, 48)}", x0 + .26, .942, .910, .075, (.2, 1, .7), "neon", "bahnschrift", 0, .001)
    for k in range(4):
        rond(x0 + .56 + k * .085, .958, .910, [(.026, 0), (.026, .014), (.001, .016)], ((.74, .74, .72), (.76, .50, .08), (.74, .74, .72), (.70, .08, .04))[k], "laque", 24, math.pi / 2)
    image(16, x0 + .09, 1.36, 2.00, .37, .37, .12), image(17, x0 + .54, 1.36, 2.00, .37, .37, .12)
    bloc(x0 + .02, x0 + .98, 1.31, 1.335, 2.90, 2.915, p["lueur"], "neon", 0)


def lessive(r, x, y, z, k, e=1.0):
    """Washing powder in its box, or its bottle."""
    c, d = VIFS[k % 8], VIFS[(k * 3 + 2) % 8]
    if k % 2:
        bloc(x - .060 * e, x + .060 * e, y, y + .07 * e, z, z + .19 * e, c, "mat", .003), rond(x, y - .001, z + .105 * e, [(.044 * e, 0), (.044 * e, .002), (.001, .002)], (.78, .77, .73), "mat", 28, math.pi / 2), rond(x, y - .003, z + .105 * e, [(.030 * e, 0), (.030 * e, .002), (.001, .002)], d, "mat", 6, math.pi / 2), bloc(x - .050 * e, x + .050 * e, y - .002, y, z + .022 * e, z + .042 * e, d, "mat", 0)
    else:
        prisme(boucle([(x - .050 * e, z + .004), (x + .050 * e, z + .004), (x + .054 * e, z + .09 * e), (x + .036 * e, z + .165 * e), (x - .020 * e, z + .175 * e), (x - .052 * e, z + .10 * e)]), y, y + .055 * e, c, "laque", .012), rond(x - .002, y + .028 * e, z + .165 * e, [(.018 * e, 0), (.020 * e, .006), (.020 * e, .036), (.001, .038)], d, n=20), bloc(x - .034 * e, x + .034 * e, y - .003, y, z + .04 * e, z + .11 * e, (.78, .77, .73), "mat", .001), rond(x, y - .004, z + .075 * e, [(.020 * e, 0), (.020 * e, .002), (.001, .002)], d, "mat", 20, math.pi / 2)


def l_mur_distributeur(r, x0, p):
    """What sells soap, what gives change, the clock, the board where people pin what they lost."""
    l_carreaux(x0, p), bloc(x0, x0 + 1, 1.36, 1.40, 0, 1.92, clair(p["mur"], .9), "laque", 0)
    bloc(x0 + .05, x0 + .70, .98, 1.40, .03, 1.90, (.62, .07, .05), "laque", .020), bloc(x0 + .09, x0 + .54, .975, .985, .52, 1.70, (.78, .80, .80), "lampe", .004)
    for j in range(5):
        z = .55 + j * .228
        bloc(x0 + .09, x0 + .54, .93, .98, z - .014, z, INOX, "chrome", .002)
        for i in range(4):
            lessive(r, x0 + .148 + i * .112, .945, z, (j * 3 + i // 2 + int(x0)) % 8, .80)
    habille(bloc(x0 + .085, x0 + .545, .925, .930, .52, 1.70, BLANC, "laque", 0), cristal()), bloc(x0 + .10, x0 + .53, .97, .985, .18, .40, (.03, .03, .035), "laque", .008), bloc(x0 + .09, x0 + .66, .972, .985, 1.74, 1.86, (.76, .74, .70), "lampe", .006), lettres("LESSIVES", x0 + .375, .968, 1.80, .085, (.55, .04, .03), "mat", "ariblk", 0, .002)
    bloc(x0 + .575, x0 + .675, .972, .985, 1.36, 1.46, (.01, .03, .03), "laque", .003), lettres("2.50", x0 + .625, .968, 1.41, .038, (.2, 1, .7), "neon", "bahnschrift", 0, .001)
    for k in range(9):
        bloc(x0 + .580 + k % 3 * .034, x0 + .606 + k % 3 * .034, .974, .985, 1.12 + k // 3 * .06, 1.16 + k // 3 * .06, (.72, .72, .70), "laque", .003)
    bloc(x0 + .60, x0 + .65, .974, .985, .98, 1.02, INOX, "chrome", .003)
    bloc(x0 + .74, x0 + .96, 1.20, 1.40, 1.0, 1.62, INOX, "metal", .012), bloc(x0 + .77, x0 + .93, 1.19, 1.20, 1.42, 1.56, (.05, .20, .42), "lampe", .003), rond(x0 + .85, 1.20, 1.28, [(.020, 0), (.020, .006), (.001, .006)], (.76, .50, .08), "laque", 20, math.pi / 2), bloc(x0 + .80, x0 + .90, 1.185, 1.20, 1.06, 1.12, (.03, .03, .035), "laque", .006)
    horloge(x0 + .80, 1.36, 2.24, .15, INOX, None, (2, 40)), bloc(x0 + .06, x0 + .60, 1.35, 1.38, 1.97, 2.55, (.42, .24, .10), "mat", .006), image(18, x0 + .10, 1.342, 2.27, .24, .24, .1), image(19, x0 + .36, 1.342, 2.01, .20, .24, penche=.05), image(6, x0 + .11, 1.342, 2.03, .20, .15, penche=-.06), bloc(x0 + .40, x0 + .52, 1.340, 1.346, 2.33, 2.47, (.80, .74, .30), "mat", 0)


def chemise(x, y, z, c, e=1.0, t=None):
    """A shirt folded, its collar towards us."""
    bloc(x - .13 * e, x + .13 * e, y, y + .22 * e, z, z + .035 * e, c, "tissu", .012), tube(courbe([(x - .055 * e, y - .004, z + .032 * e), (x - .02 * e, y - .012, z + .020 * e), (x, y - .012, z + .012 * e), (x + .02 * e, y - .012, z + .020 * e), (x + .055 * e, y - .004, z + .032 * e)]), .009 * e, clair(c, 1.15), "tissu", 8)


def pile_linge(r, x, y, z, n, e=1.0):
    for k in range(n):
        c = VIFS[(k * 3 + int(x * 10)) % 8] if k % 3 else (.76, .75, .72)
        bloc(x - .13 * e + r.uniform(-.006, .006), x + .13 * e + r.uniform(-.006, .006), y, y + .22, z + k * .042 * e, z + (k + .96) * .042 * e, c, "tissu", .016), tube([(x - .115 * e, y - .003, z + (k + .5) * .042 * e), (x + .115 * e, y - .003, z + (k + .5) * .042 * e)], .0024, clair(c, .55), "tissu", 5)


def panier(r, x, y, z, e=1.0, c=(.62, .40, .20), linge=True):
    """A basket of wicker, linen that overflows."""
    with groupe(x, y, z, e=e):
        for k in range(9):
            q = .150 + .030 * k / 8
            tube([(q * math.cos(TAU * i / 48), q * .72 * math.sin(TAU * i / 48), .014 + k * .025 + .006 * (-1) ** i * (1 if k % 2 else -1)) for i in range(49)], .0135, clair(c, .85 + .14 * (k % 2)), "bois", 8)
        rond(0, 0, 0, [(.145, 0), (.170, .20), (.001, .20)], clair(c, .5), "mat", 40, plat=.72), tube([(.185 * math.cos(TAU * i / 40), .134 * math.sin(TAU * i / 40), .232) for i in range(41)], .016, c, "bois", 10)
        for k in range(12 if linge else 0):
            a, q, g = k * 2.4, .12 * (k / 12) ** .5, r.uniform(0, 9)
            tube(courbe([(q * math.cos(a) + .09 * (i / 6 - .5) * math.cos(g), q * .7 * math.sin(a) - .02 + .04 * (i / 6 - .5), .235 + .050 * (1 - q / .13) + .045 * math.sin(i * 1.2 + g)) for i in range(7)], 4), lambda t: .032 * math.sin(math.pi * (.12 + .76 * t)), VIFS[k % 8] if k % 3 else (.76, .75, .72), "tissu", 12)


def l_table(r, x0, p):
    """The board where one folds: piles, a basket, a kettle of an iron."""
    bloc(x0, x0 + 1, .46, 1.02, .90, .95, (.74, .74, .72), "laque", .012), bloc(x0, x0 + 1, .455, .465, .905, .945, p["accent"], "laque", .003), bloc(x0 + .04, x0 + .96, .54, .98, .30, .33, p["bois"], "bois", .006)
    for x in (x0 + .05, x0 + .92):
        for y in (.52, .94):
            tube([(x, y, 0), (x, y, .90)], .018, p["metal"], "chrome")
    panier(r, x0 + .27, .72, .33, 1.05), panier(r, x0 + .72, .72, .33, 1.05, (.05, .30, .36))
    pile_linge(r, x0 + .17, .60, .95, 7), pile_linge(r, x0 + .46, .62, .95, 4), chemise(x0 + .46, .62, 1.120, (.60, .68, .76)), lessive(r, x0 + .68, .64, .95, 3, 1.05), lessive(r, x0 + .86, .66, .95, 4, 1.1)


def l_banc(r, x0, p):
    """The bench, its slats; under it what is left there."""
    for k in range(5):
        bloc(x0 + .02, x0 + .98, .50 + k * .095, .58 + k * .095, .42, .455, p["bois"], "bois", .008)
    for k in range(3):
        bloc(x0 + .02, x0 + .98, 1.00, 1.03, .60 + k * .11, .68 + k * .11, p["bois"], "bois", .008)
    for x in (x0 + .10, x0 + .88):
        tube(courbe([(x, .52, 0), (x, .52, .38), (x, .56, .41), (x, .96, .41), (x, 1.03, .46), (x, 1.05, .90)], 5), .015, p["metal"], "chrome")
    panier(r, x0 + .74, .78, 0, 1.0, (.55, .10, .08))


def l_vitrine_lessives(r, x0, p):
    """A pyramid of soap, a duck on top."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, (.74, .74, .72), "laque", .012), bloc(x0 + .02, x0 + .98, .068, .08, .458, .474, p["lueur"], "neon", 0)
    g = r.randrange(8)
    for j, n in enumerate((5, 4, 3)):
        for i in range(n):
            lessive(r, x0 + .37 + (i - (n - 1) / 2) * .134, .30 + .02 * j, .50 + j * .192, (g + j * 2 + 1) | 1, 1.0)
    # (The duck.)
    x, z, J = x0 + .37, 1.074, (.85, .58, .04)
    boul(x, .34, z + .048, (.075, .055, .048), J), boul(x - .040, .335, z + .115, .038, J), boul(x + .062, .34, z + .075, (.026, .022, .030), J), objet(boule(.02, "laque"), (x - .082, .33, z + .110), (.80, .20, .03), scale=(1.1, .8, .36)), boul(x - .052, .300, z + .126, .0055, (.02, .02, .025))
    for i in range(3):
        lessive(r, x0 + .78 + (i - 1) * .02, .34, .50, 2 * i + g * 2, 1.0) if i == 0 else None
    pile_linge(r, x0 + .84, .22, .50, 6, .95), chemise(x0 + .84, .22, .742, (.70, .28, .34), .95), rond(x0 + .84, .30, .775, [(.05, 0), (.052, .02), (.048, .030), (.001, .032)], (.62, .80, .70), "laque", 32)


def l_vitrine_panier(r, x0, p):
    """A basket, bottles of colour, an iron, pegs."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, (.74, .74, .72), "laque", .012), bloc(x0 + .02, x0 + .98, .068, .08, .458, .474, p["lueur"], "neon", 0)
    panier(r, x0 + .28, .34, .50, 1.32)
    for i in range(4):
        lessive(r, x0 + .60 + i * .112, .36, .50, i * 2 + 2, 1.35 - .14 * (i % 2))
    for i in range(12):
        x, c = x0 + .55 + i * .034, VIFS[(i * 3) % 8]
        with groupe(x, .20, .50, turn=r.uniform(-.5, .5)):
            bloc(-.007, .007, 0, .010, 0, .070, c, "laque", .002), bloc(-.007, .007, .012, .022, 0, .070, clair(c, .85), "laque", .002)


def l_plafond(r, x0, p):
    """A line from wall to wall: socks, a shirt, held by pegs."""
    y, f = -.38, lambda u: 3.02 - .10 * 4 * u * (1 - u)
    tube([(x0 + k / 16, y, f(k / 16)) for k in range(17)], .005, (.74, .72, .66), "mat", 6)
    k = r.randrange(8)
    for i, u in enumerate((.10, .20, .78, .90) if r.random() < .5 else (.10, .24, .34, .86)):
        c, z = VIFS[(k + i * 3) % 8], f(u) - .012
        q = R.lisse([(-.030, 0), (.030, 0), (.032, -.14), (.050, -.185), (.092, -.215), (.088, -.250), (.030, -.255), (-.020, -.235), (-.034, -.17)], n=5)
        s = 1 if i % 2 else -1
        q = [(a * s, b) for a, b in q][::s]
        R.decoupe([q], x0 + u, y - .006, z, .014, c, "tissu", biseau=.006), bloc(x0 + u - .032, x0 + u + .032, y - .018, y + .006, z - .030, z - .002, (.76, .75, .72), "tissu", .006), bloc(x0 + u - .033, x0 + u + .033, y - .0165, y + .004, z - .10, z - .080, (.76, .75, .72), "tissu", .003), bloc(x0 + u - .006, x0 + u + .006, y - .030, y - .014, z - .020, z + .040, (.62, .40, .20), "bois", .002)
    u = .50 if r.random() < .5 else .60
    c = VIFS[(k + 5) % 8]
    q = [(-.10, 0), (-.045, -.02), (0, -.045), (.045, -.02), (.10, 0), (.215, -.10), (.170, -.185), (.118, -.145), (.122, -.46), (-.122, -.46), (-.118, -.145), (-.170, -.185), (-.215, -.10)]
    R.decoupe([q[::-1]], x0 + u, y - .004, f(u) - .01, .016, c, "tissu", biseau=.007)
    for z in (-.20, -.27):
        bloc(x0 + u - .119, x0 + u + .119, y - .022, y - .010, f(u) + z, f(u) + z + .030, (.76, .75, .72), "tissu", .002)
    for s in (-1, 1):
        bloc(x0 + u + s * .085 - .006, x0 + u + s * .085 + .006, y - .030, y - .014, f(u) - .035, f(u) + .035, (.62, .40, .20), "bois", .002)


def l_vendeur(r, x0, p):
    x = x0 + .5
    personne(r, x, 1.16, clair(p["accent"], 1.5), (.10, .11, .14), tablier=(.74, .72, .66), chignon=True, peau=(.42, .25, .17), poil=(.03, .018, .014), mains=((-.14, -.38, 1.10), (.14, -.38, 1.10)), manches=.45)
    pile_linge(r, x, .60, 1.13, 4, .9)


def laverie(r, plan):
    p = MURS["laverie"]
    if plan == "fond":
        mur(clair(p["mur"], .7)), mur_suite(r, (l_mur_machines, l_mur_geantes, l_mur_machines, l_mur_distributeur), p)
    elif plan == "milieu":
        vitrine(9, 1.3), l_banc(r, .06, p), l_banc(r, 1.04, p), l_table(r, 2.98, p)
        # The one who waits, his book, his cup; a cat in a basket; the trolley and its shirts.
        assis(r, 1.40, .70, .46, (.62, .24, .05), (.07, .10, .17), col="capuche", peau=(.58, .37, .27), poil=(.10, .04, .016), barbe=True, lunettes=True, mains=((-.13, -.34, .78), (.13, -.34, .78)), manches=.94, chaussures=(.72, .70, .65))
        with groupe(1.40, .335, .77, tilt=.42):
            C.image(24, -.140, 0, 0, .138, .190), C.image(20, .002, 0, 0, .138, .190), bloc(-.138, .138, .004, .022, .005, .185, (.76, .72, .60), "mat", .004)
        C.gobelet(1.10, .62, .455, 1.15, (.62, .07, .05)), C.chat(r, 1.86, .70, .48, 1.05, (.62, .58, .52), (.16, .14, .13)), bloc(1.66, 2.06, .56, .92, .455, .485, (.05, .30, .36), "tissu", .008)
        sculpte("chariot_linge", 2.46, .62, 0, 1.12)
        for i, (s, c) in enumerate((("jean", (.10, .20, .34)), ("pull", (.60, .10, .08)), ("blazer", (.62, .60, .54)))):
            veste_(r, 2.30 + i * .16, .84 - .02 * i, 1.70, s, c, .80)
        for k in range(12):
            a, g = k * 2.4, r.uniform(0, 9)
            q = .20 * (k / 12) ** .5
            tube(courbe([(2.46 + q * math.cos(a) + .14 * (i / 6 - .5) * math.cos(g), .60 + .7 * q * math.sin(a), .70 + .06 * (1 - q / .2) + .04 * math.sin(i * 1.3 + g)) for i in range(7)], 4), lambda t: .046 * math.sin(math.pi * (.12 + .76 * t)), VIFS[k % 8] if k % 3 else (.76, .75, .72), "tissu", 12)
    else:
        vitrine(9, 1.3), l_vitrine_lessives(r, .06, p), l_vitrine_panier(r, 2.94, p), l_plafond(r, .02, p), l_plafond(r, 2.98, p)
        panneau(1.22, 2.78, 2.46, 3.04, (.012, .020, .052), p["metal"], -.40), lettres("laver · sécher", 2, -.43, 2.88, .185, (.10, .70, 1), "neon", "georgiab", .0055), lettres("rêver", 2, -.43, 2.62, .215, (1, .12, .32), "neon", "georgiaz", .0062)
        for u, v, R_ in ((1.36, 2.60, .045), (1.46, 2.68, .026), (2.60, 2.62, .050), (2.50, 2.70, .026), (2.68, 2.72, .020)):
            tube(cercle(u, -.43, v, R_, 0, 360, 28), .0055, (.35, .95, 1), "neon")


# ---- What others left.

def tableau_(r, x, y, z, w, h, k, c=None):
    """A picture in its gilt frame."""
    c = c or r.choice([LAITON, (.20, .075, .03), (.05, .045, .05), (.60, .36, .12)])
    image(k, x - w / 2, y - .020, z - h / 2, w, h)
    cadre(x - w / 2 - .035, x + w / 2 + .035, z - h / 2 - .035, z + h / 2 + .035, y, c, .045, "chrome" if c == LAITON else "bois")


def lampe_pied(r, x, y, z, h=.42, c=None, k=None):
    """A lamp of a table: 0 a shade of cloth, 1 of glass in petals of colour, 2 a mushroom."""
    k, c = r.randrange(3) if k is None else k, c or r.choice([(.80, .36, .10), (.10, .48, .30), (.80, .56, .24), (.62, .14, .12)])
    if k == 0:
        rond(x, y, z, [(.060, 0), (.062, .01), (.030, .03), (.050, h * .28), (.030, h * .46), (.010, h * .55), (.010, h * .7)], r.choice([(.05, .16, .18), (.50, .12, .06), (.66, .60, .48)]), n=32), rond(x, y, z + h * .56, [(.130, 0), (.131, .004), (.080, h * .42), (.078, h * .42)], clair(c, 1.1), "lampe", 44)
    elif k == 1:
        rond(x, y, z, [(.070, 0), (.072, .008), (.030, .020), (.014, .05), (.020, h * .3), (.012, h * .6)], (.10, .06, .03), "chrome", 32)
        for i in range(12):
            a0, a1 = TAU * i / 12 + .02, TAU * (i + 1) / 12 - .02
            for j, (R0, z0, R1, z1) in enumerate(((.150, .54, .125, .72), (.123, .73, .070, .90), (.068, .905, .018, .97))):
                objet(tole(1, 1, lambda s, t: ((R0 + (R1 - R0) * t) * math.cos(a0 + (a1 - a0) * s), (R0 + (R1 - R0) * t) * math.sin(a0 + (a1 - a0) * s), (z0 + (z1 - z0) * t) * h), "lampe", (4, 3)), (x, y, z), ((.80, .30, .06), (.12, .42, .22), (.80, .55, .12), (.60, .08, .06))[(i + j * 2) % 4])
        rond(x, y, z + .96 * h, [(.02, 0), (.012, .02), (.001, .03)], LAITON, "chrome", 16)
    else:
        rond(x, y, z, [(.075, 0), (.070, .01), (.030, h * .35), (.026, h * .62)], c, n=36), rond(x, y, z + h * .56, [(.128, 0), (.132, .02)] + [(.132 * math.cos(math.pi / 2 * i / 10) + .001, .02 + .105 * math.sin(math.pi / 2 * i / 10)) for i in range(1, 11)], clair(c, 1.15), "lampe", 44)
    lueur(x, y - .16, z + h * .55, (1, .72, .42), .8, .04)


def assiette(x, y, z, R_, c, c2):
    rond(x, y, z, [(R_ * .6, 0), (R_, .012), (R_, .016), (R_ * .62, .006), (.001, .005)], (.76, .73, .66), "laque", 44, math.pi / 2), tube(cercle(x, y - .015, z, R_ * .90, 0, 360, 40), R_ * .045, c, "laque", 8), tube(cercle(x, y - .009, z, R_ * .58, 0, 360, 36), R_ * .025, c2, "laque", 6)
    for k in range(6):
        a = TAU * k / 6
        boul(x + R_ * .30 * math.cos(a), y - .008, z + R_ * .30 * math.sin(a), (R_ * .13, .003, R_ * .13), c if k % 2 else c2)
    boul(x, y - .008, z, (R_ * .13, .004, R_ * .13), LAITON)


PETITS = ("theiere", "vase", "livres", "bougeoir", "tasses", "appareil")


def bibelot(r, x, y, z, haut, large, vus=()):
    """One of the hundred things that fill a shelf, none of those in `vus`, where it is then noted; how wide it is."""
    choix = {"radio": (.33, .42), "globe": (.32, .48), "pendule": (.30, .33), "chat": (.16, .34), "gramo": (.42, .66), "lampe": (.27, .44), "theiere": (.27, .19), "vase": (.14, .32), "livres": (.22, .24), "casque": (.38, .43), "malle": (.68, .39), "machine": (.46, .36), "appareil": (.17, .16), "telephone": (.24, .20), "bougeoir": (.14, .34), "valise": (.48, .39), "tasses": (.24, .12)}
    bons = [k for k, (w, h) in choix.items() if h * .62 <= haut <= h * 2.7 and w * min(1.05, haut * .94 / h) <= large and (k not in vus or k in PETITS and k != vus[-1])]
    if not bons:
        return large
    k = r.choice(bons)
    if isinstance(vus, list):
        vus.append(k)
    w, h = choix[k]
    e = min(1.05, haut * .94 / h)
    m = x + w * e / 2
    if k == "radio":
        sculpte("radio_bois", m, y, z, e, r.uniform(-.1, .1), c={"corps": r.choice([(.30, .115, .045), (.16, .055, .022), (.50, .24, .09)])})
    elif k == "globe":
        sculpte("mappemonde", m, y, z, e, r.uniform(-.5, .5), c={"mer": r.choice([(.10, .26, .30), (.06, .12, .22), (.46, .36, .20)])})
    elif k == "pendule":
        sculpte("pendule", m, y, z, e, r.uniform(-.1, .1), c={"laque": r.choice([(.045, .11, .09), (.30, .04, .05), (.52, .46, .36), (.03, .03, .035)])})
    elif k == "chat":
        sculpte("chat_bronze", m, y, z, e, r.uniform(-.4, .4), c=r.choice([{}, {"chrome": (.05, .22, .20)}, {"chrome": (.70, .46, .16)}]))
    elif k == "gramo":
        sculpte("gramophone", m, y, z, e, r.uniform(-.2, .2))
    elif k == "lampe":
        lampe_pied(r, m, y, z, .42 * e)
    elif k == "theiere":
        C.theiere(m, y, z, r.choice([(.05, .16, .18), (.62, .56, .44), (.46, .05, .04), (.60, .38, .06)]), e, r.choice((-1, 1)))
    elif k == "vase":
        c = r.choice([(.05, .20, .34), (.10, .34, .24), (.60, .24, .06), (.66, .60, .50), (.34, .05, .10)])
        rond(m, y, z, r.choice([[(.035, 0), (.045, .01), (.066, .10), (.050, .19), (.022, .23), (.030, .29), (.026, .29)], [(.040, 0), (.060, .05), (.062, .14), (.030, .22), (.028, .27), (.044, .30), (.040, .30)], [(.030, 0), (.034, .02), (.020, .06), (.056, .16), (.050, .27), (.046, .27)]]), c, n=36)
        tube([(m + .056 * e * math.cos(TAU * i / 30), y + .056 * math.sin(TAU * i / 30), z + .12) for i in range(31)], .006, LAITON, "chrome", 6)
    elif k == "livres":
        C.livres(r, x, x + w * e, y - .05, z, min(haut, .28))
    elif k == "casque":
        sculpte("scaphandre", m, y, z, e * .98, r.uniform(-.25, .25))
    elif k == "malle":
        sculpte("malle", m, y, z, e, c={"corps": r.choice([(.10, .17, .15), (.30, .11, .04), (.34, .05, .05)])})
    elif k == "machine":
        sculpte("machine_coudre", m, y, z, e)
    elif k == "valise":
        sculpte("valise", m, y, z, e, c={"corps": r.choice(CUIRS)})
    elif k == "appareil":
        bloc(m - .075, m + .075, y - .02, y + .04, z, z + .095, (.03, .03, .035), "laque", .008), bloc(m - .075, m + .075, y - .022, y + .042, z + .070, z + .100, INOX, "chrome", .006), rond(m, y - .020, z + .046, [(.036, 0), (.038, .015), (.036, .045), (.028, .046), (.026, .030), (.001, .030)], (.05, .05, .055), "laque", 32, math.pi / 2), boul(m, y - .046, z + .046, (.024, .008, .024), (.10, .20, .34)), bloc(m - .025, m + .025, y - .01, y + .03, z + .098, z + .125, INOX, "chrome", .006)
    elif k == "telephone":
        c = r.choice([(.03, .03, .035), (.50, .05, .04), (.62, .55, .42), (.04, .18, .20)])
        with groupe(m, y, z, e=e):
            prisme(boucle([(-.095, .004), (.095, .004), (.090, .040), (.050, .110), (-.050, .110), (-.090, .040)]), -.06, .06, c, "laque", .014), rond(0, -.060, .058, [(.042, 0), (.042, .006), (.001, .006)], INOX, "chrome", 32, math.pi / 2)
            for i in range(10):
                boul(.028 * math.cos(.6 + i * .56), -.067, .058 + .028 * math.sin(.6 + i * .56), (.0065, .003, .0065), c)
            tube(courbe([(-.105, 0, .135), (-.06, 0, .152), (.06, 0, .152), (.105, 0, .135)]), .013, c, "laque", 12), rond(-.105, 0, .108, [(.026, 0), (.028, .02), (.012, .034)], c, n=24), rond(.105, 0, .108, [(.026, 0), (.028, .02), (.012, .034)], c, n=24)
    elif k == "bougeoir":
        with groupe(m, y, z, e=e):
            rond(0, 0, 0, [(.045, 0), (.046, .008), (.014, .025), (.018, .06), (.010, .10), (.016, .14), (.026, .17), (.022, .175)], LAITON, "chrome", 28), rond(0, 0, .172, [(.012, 0), (.011, .10), (.001, .105)], (.74, .68, .54), "peau", 16), boul(0, 0, .292, (.008, .008, .020), (1, .45, .10), "neon")
    else:
        for i in range(2):
            tasse(x + .06 + i * .13, y, z, e, r.choice([(.74, .72, .67), (.05, .22, .30), (.60, .16, .10)]), False, r.uniform(0, 3))
    return w * e


def a_mur_etageres(r, x0, p):
    """Shelves too small for all that is on them."""
    fond_(x0, clair(p["bois"], .55), "bois")
    for x in (x0, x0 + .965):
        bloc(x, x + .035, 1.02, 1.40, 0, 2.98, p["bois"], "bois", .006)
    z, lum = .08, pale(p["lueur"], .35)
    hs = r.choice(([.50, .42, .36, .46, .34, .40], [.44, .36, .50, .34, .44, .40], [.40, .46, .34, .44, .48, .36]))
    vus = ["casque"] if r.random() < .7 else []
    for j, h in enumerate(hs):
        planche(x0 + .03, x0 + .97, 1.02, 1.40, z, p["bois"], lum if j else None)
        # (Behind, plates that lean; before, whatever came.)
        if j in (2, 4):
            for i in range(3):
                assiette(x0 + .20 + i * .30, 1.36, z + .15, .115, *r.sample([(.05, .16, .36), (.50, .08, .05), (.08, .30, .22), (.62, .38, .06)], 2))
        x = x0 + .045 + r.uniform(0, .02)
        while x < x0 + .90:
            x += bibelot(r, x, 1.20, z, h - .06, x0 + .955 - x, vus) + r.uniform(.008, .025)
        z += h
    planche(x0, x0 + 1, 1.0, 1.42, z, clair(p["bois"], 1.2), lum)
    # On the very top: what no one can reach.
    sculpte("valise", x0 + .28, 1.22, z, .92, c={"corps": r.choice(CUIRS)}), bibelot(r, x0 + .56, 1.20, z, .36, .40, ["valise", "malle"])


def a_mur_tableaux(r, x0, p):
    """Frames edge to edge, a mirror, the hours that disagree, a chest under them."""
    fond_(x0, p["mur"])
    for i in range(12):
        # (Paper with stripes.)
        bloc(x0 + i / 12 + .002, x0 + (i + .5) / 12, 1.397, 1.401, .84, 3.2, clair(p["mur"], 1.45), "mat", 0)
    ks = r.sample(range(8), 6)
    for (u, z, w, h), k in zip(((.27, 2.66, .40, .40), (.76, 2.80, .28, .28), (.26, 2.08, .34, .42), (.24, 1.52, .32, .32)), ks):
        tableau_(r, x0 + u, 1.395, z, w, h, k)
    horloge_murale(r, x0 + .74, 1.385, 2.34, .125, r.choice((1, 2))), tube(courbe([(x0 + .74 + .16 * math.cos(TAU * k / 28), 1.375, 1.66 + .22 * math.sin(TAU * k / 28)) for k in range(29)], 2), .022, LAITON, "chrome", 12)
    rond(x0 + .74, 1.39, 1.66, [(.16, 0), (.16, .006), (.001, .006)], (.40, .42, .44), "chrome", 48, math.pi / 2).scale = (1, 1.375, 1)
    # The chest of drawers, its marble, what stands on it.
    c = clair(p["bois"], 1.25)
    bloc(x0 + .04, x0 + .96, 1.02, 1.40, .10, .86, c, "bois", .014), bloc(x0 + .02, x0 + .98, .99, 1.40, .86, .90, (.60, .56, .50), "laque", .010)
    for u in (.08, .87):
        rond(x0 + u + .02, 1.08, 0, [(.018, 0), (.030, .04), (.022, .10)], c, "bois", 18)
    for j in range(3):
        bloc(x0 + .08, x0 + .92, 1.0, 1.02, .13 + j * .245, .355 + j * .245, clair(c, 1.3), "bois", .012)
        for u in (.27, .73):
            rond(x0 + u, 1.0, .245 + j * .245, [(.026, 0), (.026, .004), (.001, .006)], LAITON, "chrome", 24, math.pi / 2), tube(courbe([(x0 + u - .022, .985, .245 + j * .245), (x0 + u - .015, .975, .215 + j * .245), (x0 + u + .015, .975, .215 + j * .245), (x0 + u + .022, .985, .245 + j * .245)]), .004, LAITON, "chrome", 6)
    x, vus = x0 + .06, []
    while x < x0 + .90:
        x += bibelot(r, x, 1.16, .90, .38, x0 + .95 - x, vus) + .02


def a_mur_enseignes(r, x0, p):
    """Old signs of enamel, instruments, a bicycle wheel, a rug on its pole."""
    fond_(x0, clair(p["mur"], .7)), lames(x0, x0 + 1, 0, 3.2, .14, clair(p["bois"], .8), r)
    a, b = r.sample(range(24, 28), 2)
    image(a, x0 + .07, 1.35, 2.46, .44, .44, ep=.012), image(b, x0 + .57, 1.35, 2.52, .34, .34, ep=.012)
    horloge(x0 + .74, 1.36, 2.28, .17, LAITON, None, (7, 24)), tableau_(r, x0 + .27, 1.375, 2.22, .32, .26, r.randrange(8))
    tube([(x0 + .05, 1.24, 2.02), (x0 + .95, 1.24, 2.02)], .016, LAITON, "chrome")
    for i, k in enumerate(r.sample(range(20, 24), 2)):
        x = x0 + .07 + i * .45
        image(k, x, 1.27 - .03 * i, .96, .41, 1.04, ep=.010)
        for q in range(20):
            for z0, z1 in ((.96, .91), ):
                tube([(x + .012 + q * .0205, 1.275 - .03 * i, z0), (x + .012 + q * .0205 + r.uniform(-.005, .005), 1.27 - .03 * i, z1)], .0035, (.70, .60, .42), "tissu", 5)
    sculpte("malle", x0 + .42, 1.18, 0, 1.10, c={"corps": r.choice([(.10, .17, .15), (.34, .05, .05)])}), sculpte("valise", x0 + .36, 1.18, .425, 1.0, c={"corps": CUIRS[2]}), sculpte("radio_bois", x0 + .82, 1.18, 0, 1.0), sculpte("mappemonde", x0 + .80, 1.18, .43, .90)


def a_comptoir_commode(r, x0, p):
    """A counter that was a sideboard: carved doors; on it a gramophone, a lamp, a till of nickel."""
    c = clair(p["bois"], 1.15)
    bloc(x0, x0 + 1, .50, 1.0, .06, .92, c, "bois", .010), bloc(x0, x0 + 1, .46, 1.02, .92, .965, clair(c, 1.35), "bois", .014), bloc(x0, x0 + 1, .48, 1.0, 0, .07, clair(c, .7), "bois", .008)
    for i in range(2):
        x = x0 + .04 + i * .48
        bloc(x, x + .44, .485, .50, .12, .66, clair(c, 1.4), "bois", .012), bloc(x + .05, x + .39, .475, .49, .17, .61, clair(c, .9), "bois", .014), rond(x + .22, .478, .39, [(.090, 0), (.095, .008), (.070, .016), (.066, .008), (.001, .012)], clair(c, 1.6), "bois", 40, math.pi / 2)
        for k in range(8):
            a = TAU * k / 8
            boul(x + .22 + .040 * math.cos(a), .464, .39 + .040 * math.sin(a), (.016, .006, .016), clair(c, 1.8), "bois")
        bloc(x, x + .44, .485, .50, .69, .89, clair(c, 1.4), "bois", .012), rond(x + .22, .484, .79, [(.018, 0), (.018, .006), (.010, .014), (.014, .022), (.001, .026)], LAITON, "chrome", 20, math.pi / 2)
    # (Nothing so large that it would hide who sells.)
    x, vus = x0 + .04, ["malle", "valise", "casque", "machine", "lampe"]
    while x < x0 + .90:
        x += bibelot(r, x, .72, .965, .36, x0 + .97 - x, vus) + .015


def a_comptoir_malles(r, x0, p):
    """A heap that holds by habit: trunks, cases, a radio, a lamp still lit."""
    sculpte("malle", x0 + .46, .72, 0, 1.30, c={"corps": (.30, .06, .05)}), sculpte("valise", x0 + .30, .72, .495, 1.02, c={"corps": CUIRS[2]}), sculpte("valise", x0 + .76, .74, .495, .84, .1, c={"corps": CUIRS[5]})
    sculpte("radio_bois", x0 + .24, .72, .825, .92, .08), lampe_pied(r, x0 + .76, .72, .815, .44, None, r.choice((0, 2))), sculpte("chat_bronze", x0 + .50, .66, .835, .85, -.2)


def a_vitrine_gramo(r, x0, p):
    """The gramophone, the world, a pot of brass."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .010), image(r.randrange(20, 24), x0 + .04, .066, .444, .92, .05)
    sculpte("gramophone", x0 + .30, .38, .50, 1.05, .16), sculpte("mappemonde", x0 + .76, .38, .50, 1.05), C.theiere(x0 + .58, .20, .50, (.05, .20, .24), .85)
    for i in range(3):
        tasse(x0 + .72 + i * .095, .16, .50, .80, ((.74, .72, .67), (.50, .08, .05), (.05, .22, .30))[i], False, .5)
    for i in range(4):
        bloc(x0 + .05 + .006 * (i % 2), x0 + .23 - .006 * (i % 3), .12, .24, .50 + i * .026, .525 + i * .026, clair(C.RELIURES[(i * 5) % 12], 1.2), "mat", .003)


def a_vitrine_lampes(r, x0, p):
    """A lamp of coloured glass, the head of a diver, a clock, a telephone."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .010), image(r.randrange(20, 24), x0 + .04, .066, .444, .92, .05)
    sculpte("scaphandre", x0 + .26, .36, .50, 1.12, .14), lampe_pied(r, x0 + .80, .38, .50, .60, None, 1), sculpte("pendule", x0 + .56, .40, .50, .95, c={"laque": (.30, .04, .05)}), sculpte("chat_bronze", x0 + .55, .18, .50, .72, .3)
    x = x0 + .68
    for i in range(2):
        bibelot(random.Random(3 + i), x, .17, .50, .17, .26)
        x += .16


def a_plafond(r, x0, p):
    """A chandelier of crystal, a cage, a chair by its feet."""
    y, k = -.38, r.randrange(2)
    sculpte("lustre", x0 + .34, y, 2.40, 1.05)
    x = x0 + .80
    if k:
        for i in range(12):
            a = TAU * i / 12
            tube([(x + .10 * math.cos(a), y + .10 * math.sin(a), 2.46), (x + .10 * math.cos(a), y + .10 * math.sin(a), 2.68)] + [(x + .10 * math.cos(q) * math.cos(a), y + .10 * math.cos(q) * math.sin(a), 2.68 + .13 * math.sin(q)) for q in (.4, .8, 1.2, 1.5)], .0035, LAITON, "chrome", 6)
        for z in (2.46, 2.57, 2.68):
            tube([(x + .10 * math.cos(TAU * i / 32), y + .10 * math.sin(TAU * i / 32), z) for i in range(33)], .005, LAITON, "chrome", 6)
        rond(x, y, 2.44, [(.105, 0), (.110, .01), (.105, .025)], (.24, .09, .035), "bois", 36), tube([(x - .04, y, 2.60), (x + .04, y, 2.60)], .005, (.42, .23, .10), "bois"), boul(x, y, 2.632, (.016, .022, .024), (.80, .50, .06)), boul(x - .012, y - .004, 2.660, .014, (.80, .50, .06))
        tube([(x, y, 2.81), (x, y, 3.2)], .005, LAITON, "chrome", 6)
    else:
        rond(x, y, 2.56, [(.120, 0), (.122, .004), (.090, .10), (.035, .15), (.012, .18)], r.choice([(.05, .20, .18), (.50, .06, .04)]), n=44), boul(x, y, 2.58, .045, (1, .72, .40), "neon"), tube([(x, y, 2.73), (x, y, 3.2)], .005, NOIR, "mat", 6)


def a_vendeur(r, x0, p):
    x = x0 + .5
    personne(r, x, 1.18, (.62, .56, .44), (.06, .05, .045), gilet=(.30, .06, .05), coiffe="feutre", couvre=(.10, .07, .05), echarpe=(.60, .38, .06), barbe=True, poil=(.52, .50, .46), peau=(.60, .40, .30), lunettes=True, mains=((-.22, -.34, 1.14), (.24, -.30, 1.24, .10)), manches=.86)


def brocante(r, plan):
    p = MURS["brocante"]
    if plan == "fond":
        mur(p["mur"]), mur_suite(r, (a_mur_etageres, a_mur_enseignes, a_mur_etageres, a_mur_tableaux), p)
    elif plan == "milieu":
        vitrine(9, 1.3), a_comptoir_commode(r, 2.98, p), a_vendeur(r, 2.86, p), a_comptoir_malles(r, .02, p)
        # The heap in the middle: the armchair, the great horn on its trunk, a rug under them, a lamp.
        bloc(1.10, 2.90, .10, 1.2, 0, .012, (.34, .05, .035), "tissu", 0), club(1.48, .74, (.035, .15, .13), .16, .92, 1, 1.0, mat="tissu"), coussin(1.42, .62, .58, .34, .12, .30, (.62, .38, .06), "tissu", .55, -.2, .2)
        sculpte("malle", 2.36, .68, .012, 1.12, -.08, c={"corps": (.05, .12, .20)}), sculpte("gramophone", 2.34, .66, .44, 1.62, -.12), C.liseuse(1.98, 1.02, 0, 1.72, (.62, .30, .05), -1)
        lueur(2.2, -.35, 1.5, (1, .80, .56), 7, .2)
    else:
        vitrine(9, 1.3), a_vitrine_gramo(r, .06, p), a_vitrine_lampes(r, 2.94, p), a_plafond(r, .0, p), a_plafond(r, 3.0, p)
        # (The middle: a lantern of the theatre, and nothing written.)
        for i in range(17):
            t = i / 16
            x, z = 1.10 + 1.80 * t, 3.08 - .14 * 4 * t * (1 - t)
            boul(x, -.38, z - .030, (.022, .022, .028), ((1, .50, .12), (1, .20, .08), (.15, .70, .55), (1, .70, .30))[i % 4], "neon"), rond(x, -.38, z - .006, [(.010, 0), (.010, .022)], NOIR, "mat", 12)
        tube([(1.10 + 1.80 * k / 24, -.38, 3.09 - .14 * 4 * (k / 24) * (1 - k / 24)) for k in range(25)], .004, NOIR, "mat", 6)


# ---------------------------------------------------------------- the pieces of the shops that were there before

def serre(f, r, x0, large=1.26):
    """What was made `large` metres wide, brought to one, its foot at the same height."""
    e = 1 / large
    with groupe(x0, .06, .44 * (1 - e), e=e):
        f(r)


def h_mur(r, x0, p):
    """Shoes, bags, hats, on shelves; two jackets that face the street."""
    fond_(x0, p["mur"])
    for x in (x0, x0 + .97):
        bloc(x, x + .03, 1.0, 1.40, 0, 1.86, p["bois"], "bois", .005)
    for j in range(6):
        z = .12 + j * .345
        planche(x0 + .02, x0 + .98, 1.0, 1.40, z, p["bois"], (1, .86, .66) if j else None)
        for k in range(3 if j < 5 else 0):
            x = x0 + .19 + k * .31
            tennis(r, x, 1.08, z, .95, 1 if (j + k) % 2 else -1) if j < 2 else sac_(r, x, 1.14, z, .74, None, r.choice((0, 1, 3))) if j == 3 else chapeau_(r, x, 1.20, z, r.randrange(3)) if j == 4 else None
        if j == 2:
            piles_(r, x0 + .05, x0 + .96, 1.08, z, 8, .29)
    tube([(x0 + .04, 1.16, 2.92), (x0 + .96, 1.16, 2.92)], .013, p["metal"], "chrome")
    for k, s in enumerate(r.sample(("cuir", "capuche", "blazer", "jean", "pull"), 2)):
        veste_(r, x0 + .27 + k * .46, 1.12, 2.90, s, teinte(r, (.03, .028, .03), (.45, .20, .04), (.055, .075, .14), (.09, .17, .30), (.40, .05, .05), (.10, .24, .18)), .90)


def h_comptoir(r, x0, p):
    """The table of oak: wool in piles, a pair, a bag."""
    bloc(x0 + .02, x0 + .98, .46, 1.0, .92, .97, p["bois"], "bois", .008), bloc(x0 + .06, x0 + .94, .52, .96, .30, .33, p["bois"], "bois", .006), bloc(x0 + .06, x0 + .94, .52, .96, .60, .63, p["bois"], "bois", .006)
    for x in (x0 + .04, x0 + .90):
        for y in (.48, .92):
            bloc(x, x + .06, y, y + .05, 0, .92, clair(p["bois"], .8), "bois", .006)
    piles_(r, x0 + .08, x0 + .94, .58, .33, 7, .27), piles_(r, x0 + .08, x0 + .94, .58, .63, 7, .27), piles_(r, x0 + .06, x0 + .34, .56, .97, 6, .27), tennis(r, x0 + .52, .54, .97, 1, 1), sac_(r, x0 + .82, .64, .97, .82, None, 0), chapeau_(r, x0 + .54, .84, .97, 0)


def h_vitrine(r, x0, p):
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .068, .08, .458, .474, (1, .78, .50), "neon", 0)
    bloc(x0 + .06, x0 + .40, .28, .54, .50, .64, (.12, .12, .125), "laque", .008), bloc(x0 + .62, x0 + .94, .28, .54, .50, .76, (.12, .12, .125), "laque", .008)
    sac_(r, x0 + .23, .34, .64, 1.0, None, r.choice((0, 3))), chapeau_(r, x0 + .78, .40, .76, 0, None, 1.15), tennis(r, x0 + .52, .16, .50, 1.05, 1), tennis(r, x0 + .56, .30, .50, 1.05, 1), piles_(r, x0 + .68, x0 + .96, .12, .50, 4, .26)


def k_mur(r, x0, p):
    """Barber: a mirror, and over it a bill in its frame."""
    fond_(x0, p["mur"]), R.travee_barbier(r, x0, r.random() < .5), bloc(x0 + .24, x0 + .76, 1.35, 1.39, 2.64, 3.16, LAITON, "chrome", .006), R.feuille(r.choice((56, 57)), x0 + .26, 1.335, 2.66, .48, .48)


def k_comptoir(r, x0, p):
    """His cabinet: drawers, a basin, towels, bottles."""
    c = clair(p["accent"], .8)
    bloc(x0, x0 + 1, .52, 1.0, .06, .90, c, "laque", .010), bloc(x0, x0 + 1, .54, 1.0, 0, .06, NOIR), bloc(x0, x0 + 1, .46, 1.02, .90, .945, (.76, .74, .70), "laque", .010)
    for j in range(3):
        for i in range(2):
            bloc(x0 + .04 + i * .47, x0 + .49 + i * .47, .505, .52, .10 + j * .265, .345 + j * .265, clair(c, 1.4), "laque", .010), tube([(x0 + .19 + i * .47, .49, .225 + j * .265), (x0 + .34 + i * .47, .49, .225 + j * .265)], .007, p["metal"], "chrome")
    for i in range(7):
        R.flacon(r, x0 + .08 + i * .078, .66 + .05 * (i % 2), .945)
    for t in range(6):
        k = 0 if t < 3 else 1 if t < 5 else 2
        R.serviette(x0 + .72 + (t - (0, 3, 5)[k]) * .085 + k * .042, .60, .945 + k * .062, ((.72, .70, .66), clair(p["accent"], .9), (.45, .06, .05))[t % 3], .22, .040)


def t_mur(r, x0, p):
    fond_(x0, p["mur"]), R.travee_tatoueur(r, x0)


def t_comptoir(r, x0, p):
    """The chest of the tools, red; on it inks, a machine, a lamp."""
    c = p["accent"]
    bloc(x0 + .01, x0 + .99, .50, 1.0, .08, .90, c, "laque", .014), bloc(x0, x0 + 1, .46, 1.02, .90, .94, clair(p["bois"], .8), "bois", .008)
    for q in range(4):
        z = .10 + q * .200
        bloc(x0 + .05, x0 + .95, .485, .50, z, z + .185, clair(c, 1.25), "laque", .008), bloc(x0 + .22, x0 + .78, .465, .478, z + .145, z + .160, INOX, "chrome", .003)
        for _ in range(2):
            R.feuille(r.randrange(24), x0 + r.choice((.08, .15, .74, .82)) + r.uniform(0, .02), .481, z + .02, .11, .11, penche=r.uniform(-.3, .3), ep=.001)
    R.encres(r, x0 + .05, x0 + .62, .62, .94, 1.35), bloc(x0 + .04, x0 + .63, .72, .84, .94, 1.04, NOIR), R.encres(r, x0 + .05, x0 + .62, .78, 1.04, 1.35), R.crane(x0 + .80, .70, .94, 1.15, turn=-.2)


def e_mur(r, x0, p):
    """Coffee: glazed tiles, syrups, cups, bags, a slate above."""
    fond_(x0, p["mur"]), carreaux(x0, x0 + 1, .96, 2.20, .0667, .155, lambda i, j: clair((.70, .67, .58), r.uniform(.82, 1.08)), 1.385), lames(x0, x0 + 1, .04, .92, .1, p["bois"], r, 1.36), bloc(x0, x0 + 1, 1.0, 1.42, .92, .96, (.045, .046, .048), "laque", .008)
    k = r.randrange(4)
    bloc(x0 + .06, x0 + .94, 1.34, 1.39, 2.36, 3.02, p["bois"], "bois", .010), C.grande(f"menu{k}.png", x0 + .09, x0 + .91, 1.332, 2.39, 2.99, .6)
    for z in (1.40, 1.84):
        planche(x0 + .02, x0 + .98, 1.12, 1.39, z, p["bois"], (1, .72, .42), ep=.03)
    for i in range(10):
        C.sirop(x0 + .095 + i * .09, 1.26, 1.84, [(.42, .13, .03), (.62, .36, .08), (.36, .03, .04), (.60, .50, .28), (.05, .18, .09)][(i // 2 + k) % 5])
    for i in range(6):
        C.sac((i * 3 + k) % 8, x0 + .12 + i * .152, 1.26, 1.40, .135, .23)
    C.moulin(x0 + .14, 1.14, .96, NOIR, .66), C.moulin(x0 + .32, 1.14, .96, clair(p["accent"], .8), .66)
    for i in range(5):
        C.pile(x0 + .50 + i * .098, 1.16, .96, 5 + (i * 3 + k) % 5)


def e_comptoir(r, x0, p):
    """The bar: ribs of oak, the machine, cups."""
    bloc(x0, x0 + 1, .50, 1.0, .04, .90, clair(p["bois"], .7), "bois", .006), bloc(x0, x0 + 1, .47, 1.0, 0, .08, NOIR, "laque", .006)
    for i in range(30):
        rond(x0 + .017 + i * .0333, .50, .09, [(.013, 0), (.013, .79)], clair(p["bois"], r.uniform(.88, 1.12)), "bois", 12)
    bloc(x0, x0 + 1, .43, 1.04, .885, .935, (.040, .041, .043), "laque", .010), C.machine(x0 + .44, .54, .935, .74, clair(p["accent"], .7), 2)
    for i in range(2):
        C.gobelet(x0 + .91, .54 + i * .10, .935, 1.05)


def e_vitrine(r, x0, p):
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .495, p["bois"], "bois", .010), presentoir(r, x0 + .80, .34, .495, "gateau", .150, .13)
    for i in range(4):
        C.sac(r.randrange(8), x0 + .11 + i * .135, .40, .495, .125, .225), C.gobelet(x0 + .10 + i * .12, .20, .495, 1.10, (C.KRAFT, p["accent"])[i % 2])
    for i in range(3):
        C.muffin(r, x0 + .62 + i * .11, .16, .495, 1.15)


def v_mur(r, x0, p):
    """Books from floor to lintel."""
    c = p["bois"]
    bloc(x0, x0 + 1, 1.36, 1.40, 0, 3.2, clair(c, .5), "bois", 0)
    for x in (x0, x0 + .965):
        bloc(x, x + .035, 1.02, 1.40, 0, 3.04, clair(c, 1.2), "bois", .006)
    k = r.randrange(2, 7)
    for j in range(9):
        z = .08 + j * .33
        planche(x0 + .03, x0 + .97, 1.04, 1.38, z, c, (1, .72, .42) if j else None)
        if j == k:
            for q in range(3):
                C.theiere(x0 + .20 + q * .30, 1.20, z, ((.05, .16, .17), (.60, .53, .40), (.40, .05, .03))[q], 1.05, 1 if q % 2 else -1)
        else:
            C.livres(r, x0 + .035, x0 + .965, 1.10, z, .285)
    bloc(x0, x0 + 1, .98, 1.42, 3.05, 3.14, clair(c, 1.3), "bois", .010)


def v_comptoir(r, x0, p):
    """The counter of the bookshop: panels, tea, a cake, what one must read."""
    c = p["bois"]
    bloc(x0, x0 + 1, .52, 1.0, 0, .94, clair(c, .9), "bois", .006), bloc(x0, x0 + 1, .46, 1.04, .94, .985, clair(c, 1.6), "bois", .010)
    for k in range(3):
        bloc(x0 + .03 + k * .32, x0 + .33 + k * .32, .505, .52, .10, .87, clair(c, 1.4), "bois", .012), bloc(x0 + .07 + k * .32, x0 + .29 + k * .32, .495, .51, .16, .81, clair(c, .9), "bois", .014)
    presentoir(r, x0 + .16, .70, .985, "gateau", .12, .10), C.theiere(x0 + .44, .62, .985, clair(p["accent"], .9), .95), tasse(x0 + .62, .58, .985, .95, turn=.5)
    z = .985
    for i in range(5):
        bloc(x0 + .74 + .008 * (i % 2), x0 + .95 - .01 * (i % 3), .60, .78, z, z + .034, clair(C.RELIURES[(i * 5 + 2) % 12], 1.2), "mat", .004)
        z += .034
    C.image(r.randrange(16, 32), x0 + .77, .70, z, .15, .21, tilt=-.1, ep=.02)


def v_vitrine(r, x0, p):
    """Books that stand, one that is open, the cat."""
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, p["bois"], "bois", .010), C.livres(r, x0 + .06, x0 + .46, .40, .50, .28), C.ouvert(x0 + .26, .18, .515, .15, .15, .62)
    for i in range(3):
        bloc(x0 + .52, x0 + .72 - .008 * i, .34, .50, .50 + i * .036, .535 + i * .036, clair(C.RELIURES[(i * 7 + 1) % 12], 1.2), "mat", .004)
    C.image(r.randrange(16, 32), x0 + .53, .38, .61, .17, .25, tilt=-.1, ep=.022), coussin(x0 + .76, .22, .55, .40, .26, .11, clair(p["accent"], .8), "tissu", .5), C.chat(r, x0 + .76, .22, .585, .95, (.10, .098, .10), (.025, .025, .028))


def g_mur(r, x0, p):
    """The roaster: beans in tubes of glass over drawers, or bags in order."""
    fond_(x0, p["mur"]), habille(bloc(x0 + .003, x0 + .997, 1.36, 1.40, .003, 3.197, ciment(p), "mat", .004), C.beton())
    bloc(x0 + .05, x0 + .95, 1.06, 1.37, 2.92, 2.96, p["metal"], "chrome", .006), bloc(x0 + .05, x0 + .95, 1.06, 1.37, 1.68, 1.705, p["metal"], "chrome", .005), bloc(x0 + .10, x0 + .90, 1.34, 1.35, 2.895, 2.905, (1, .74, .48), "neon", 0)
    k = r.randrange(4)
    for q in range(5):
        C.silo(x0 + .14 + q * .18, 1.20, 1.73, .070, 1.14, (40, 41, 42, 43)[(q + k) % 4])
    for j, z in enumerate((.98, 1.32)):
        planche(x0 + .04, x0 + .96, 1.08, 1.38, z, p["bois"], (1, .74, .48))
        for q in range(6):
            C.sac(8 + (q // 2 + j * 3 + k) % 8, x0 + .135 + q * .146, 1.22, z, .135, .25)
    for q in range(3):
        for t in range(2):
            bloc(x0 + .04 + q * .31, x0 + .34 + q * .31, 1.04, 1.06, .06 + t * .43, .47 + t * .43, clair(p["bois"], r.uniform(.9, 1.1)), "bois", .006), rond(x0 + .19 + q * .31, 1.036, .27 + t * .43, [(.030, 0), (.030, .004), (.022, .005), (.001, .002)], p["metal"], "chrome", 28, math.pi / 2)


def g_comptoir(r, x0, p):
    """Concrete on a line of light, a bridge of copper and its cones."""
    habille(bloc(x0, x0 + 1, .46, 1.04, .10, .92, ciment(p), "mat", .010), C.beton()), bloc(x0 + .04, x0 + .96, .52, .98, 0, .10, NOIR), bloc(x0 + .02, x0 + .98, .47, .48, .085, .097, p["lueur"], "neon", 0), bloc(x0 + .03, x0 + .80, .60, .82, 1.135, 1.153, p["metal"], "chrome", .005)
    for u in (.07, .76):
        tube([(x0 + u, .71, .92), (x0 + u, .71, 1.14)], .012, p["metal"], "chrome")
    for q in range(3):
        x = x0 + .17 + q * .245
        C.filtre(x, .70, 1.032, 1.0, ((.76, .74, .70), NOIR)[q % 2], False), carafe(x, .70, .92, (.085, .026, .008), .72, .4 + .2 * q)
    C.bouilloire(x0 + .90, .66, .92, NOIR, .95)


def g_vitrine(r, x0, p):
    """A small sack, jars of three roasts, a cone on the scales."""
    habille(bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, ciment(p), "mat", .006), C.beton()), bloc(x0 + .04, x0 + .96, .085, .095, .428, .439, p["lueur"], "neon", 0), C.jute(r, x0 + .22, .34, .50, .32, .30, True, False)
    for q, (h, k) in enumerate(((.38, 42), (.28, 41))):
        C.bocal_grains(x0 + .50 + q * .15, .42, .50, .068, h, k, p["metal"])
    C.filtre(x0 + .84, .34, .50, 1.45, p["metal"])
    for q in range(3):
        C.sac(8 + r.randrange(8), x0 + .46 + q * .14, .20, .50, .125, .20)


def s_mur(r, x0, p):
    """Ices: a niche with a round head, cones, bowls, what is strewn."""
    m, P = x0 + .5, C.PARFUMS
    fond_(x0, p["mur"])
    for j in range(20):
        for i in range(8):
            rond(min(max(x0 + i * .1428 + (.0714 if j % 2 else 0), x0 + .0), x0 + 1), 1.392 - .0009 * (19 - j) + .002, 3.16 - j * .080, [(.0700, 0), (.0700, .008), (.064, .013), (.001, .014)], clair(p["mur"], r.uniform(1.0, 1.35)), "laque", 28, math.pi / 2 - .09)
    bloc(x0, x0 + 1, 1.34, 1.42, 0, 1.58, clair(p["accent"], .9), "laque", 0), prisme(arche(m, .96, .86, 1.98, 40), 1.33, 1.37, p["metal"], "chrome", .008), prisme(arche(m, .99, .80, 1.92, 40), 1.318, 1.332, clair(p["mur"], 1.2), "laque", .002), tube([(m - .385, 1.31, 1.0)] + list(reversed(cercle(m, 1.31, 2.50, .385, 0, 180, 40))) + [(m + .385, 1.31, 1.0)], .008, p["lueur"], "neon", 10)
    for j, z in enumerate((1.02, 1.44, 1.86, 2.30)):
        w = .385 if j < 3 else .36
        planche(m - w, m + w, 1.08, 1.33, z, (.76, .74, .70), (1, .84, .66), "laque", .022)
        for q in range(5 if j != 3 else 3):
            x = m - .30 + q * .15 if j != 3 else m - .20 + q * .20
            if j in (0, 2):
                C.coupe_(r, x, 1.17, z, 1.15)
            elif j == 1:
                for t in range(5):
                    rond(x, 1.17, z + .028 * t, [(.043, 0), (.045, .004), (.043, .010), (.004, .150), (.001, .152)], clair((.58, .30, .09), r.uniform(.85, 1.1)), "mat", 24)
            else:
                C.cornet(r, x, 1.18, z + .02, 1.15), rond(x, 1.18, z, [(.035, 0), (.030, .01), (.018, .06), (.024, .075)], p["metal"], "chrome", 28)
    for i in range(4):
        bloc(x0 + .04 + i * .235, x0 + .255 + i * .235, 1.32, 1.34, .10, .88, clair(p["accent"], 1.2), "laque", .012)


def s_comptoir(r, x0, p):
    """The case: ribs below, tubs under a pane that curves."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .80, clair(p["accent"], .7), "laque", .006)
    for i in range(20):
        rond(x0 + .025 + i * .05, .50, .08, [(.024, 0), (.024, .64)], p["accent"] if (i // 5) % 2 else (.76, .74, .70), "laque", 16)
    bloc(x0, x0 + 1, .42, 1.04, .72, .775, (.76, .74, .70), "laque", .012)
    for j in range(2):
        for i in range(3):
            x, y, z, c, g = x0 + .18 + i * .32, .54 + j * .24, .80 + j * .15, r.choice(C.PARFUMS), r.uniform(0, 9)
            with groupe(x, y, z, tilt=.42):
                bloc(-.145, .145, 0, .20, 0, .055, INOX, "chrome", .008), habille(objet(tole(1, 1, lambda s, t: ((s - .5) * .272, .012 + .176 * t, .050 + (.050 + .012 * math.sin(s * 19 + g + 3 * t) + .010 * math.sin(t * 15 + s * 6 + g)) * (max(4 * s * (1 - s), 0) * max(4 * t * (1 - t), 0)) ** .38), "laque", (40, 24)), (0, 0, 0), c), veine("glace", (.80, .74, .66), 30, .60, .80, .42, .5))
                for _ in range(9):
                    objet(boule(.02, "laque"), (r.uniform(-.10, .10), r.uniform(.05, .15), .104), r.choice([(.55, .02, .04), (.10, .035, .015), (.45, .27, .09)]), None, r.uniform(0, 3), 0, (.6, .4, .32))
    habille(objet(tole(1, 1, lambda s, t: (x0 + s, .43 + .40 * (1 - math.cos(.66 * t)), .775 + .50 * math.sin(.66 * t)), "laque", (4, 20)), (0, 0, 0), BLANC), cristal()), bloc(x0, x0 + 1, .82, 1.02, 1.09, 1.115, (.76, .74, .70), "laque", .006), bloc(x0 + .02, x0 + .98, .83, .84, 1.075, 1.088, (1, .88, .74), "neon", 0)
    for q in range(3):
        C.coupe_(r, x0 + .20 + q * .16, .92, 1.115, .9)
    carafe(x0 + .80, .92, 1.115, (.62, .08, .12), .8)


def s_vitrine(r, x0, p):
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, (.76, .74, .70), "laque", .008), bloc(x0 + .02, x0 + .98, .088, .10, .455, .487, p["metal"], "chrome", .003)
    rond(x0 + .20, .36, .50, [(.10, 0), (.095, .012), (.030, .025), (.028, .05), (.062, .10)], p["metal"], "chrome", 40), C.cornet(r, x0 + .20, .36, .53, 2.70, r.sample(C.PARFUMS, 3))
    for q, h in enumerate((.10, .22, .05)):
        x = x0 + .44 + q * .20
        rond(x, .34, .50, [(.090, 0), (.090, h - .006), (.085, h), (.001, h)], clair(p["accent"], (.8, 1.1, 1.3)[q]), "laque", 44), C.coupe_(r, x, .34, .50 + h, 1.45)


def remplir():
    """Which pieces each trade has."""
    MODULES.clear()
    MODULES.update({
        "baskets": dict(mur=[b_mur_cubes, b_mur_tablettes, b_mur_boites], comptoir=[b_comptoir, b_banc], vitrine=[b_vitrine_blocs, b_vitrine_disque], plafond=[b_plafond], vendeur=[b_vendeur]),
        "bijoutier": dict(mur=[j_mur_horloges, j_mur_niches], comptoir=[j_comptoir], vitrine=[j_vitrine_bustes, j_vitrine_montres], plafond=[j_plafond], vendeur=[j_vendeur]),
        "maroquinier": dict(mur=[m_mur_sacs, m_mur_cuirs, m_mur_ceintures], comptoir=[m_etabli, m_malles], vitrine=[m_vitrine_voyage, m_vitrine_chapeaux], plafond=[m_plafond], vendeur=[m_vendeur]),
        "coiffure": dict(mur=[c_mur_miroir, c_mur_perruques, c_mur_produits], comptoir=[c_comptoir], vitrine=[c_vitrine_tetes, c_vitrine_produits], plafond=[c_plafond], vendeur=[c_vendeur]),
        "laverie": dict(mur=[l_mur_machines, l_mur_geantes, l_mur_distributeur], comptoir=[l_table, l_banc], vitrine=[l_vitrine_lessives, l_vitrine_panier], plafond=[l_plafond], vendeur=[l_vendeur]),
        "brocante": dict(mur=[a_mur_etageres, a_mur_tableaux, a_mur_enseignes], comptoir=[a_comptoir_commode, a_comptoir_malles], vitrine=[a_vitrine_gramo, a_vitrine_lampes], plafond=[a_plafond], vendeur=[a_vendeur]),
        "habits": dict(mur=[h_mur], comptoir=[h_comptoir], vitrine=[h_vitrine]),
        "barbier": dict(mur=[k_mur], comptoir=[k_comptoir], vitrine=[lambda r, x0, p: serre(lambda q: R.etal_barbier(q, 0, 0), r, x0), lambda r, x0, p: serre(lambda q: R.etal_barbier(q, 0, 1), r, x0)]),
        "tatoueur": dict(mur=[t_mur], comptoir=[t_comptoir], vitrine=[lambda r, x0, p: serre(lambda q: R.etal_tatoueur(q, 0, 0), r, x0), lambda r, x0, p: serre(lambda q: R.etal_tatoueur(q, 0, 1), r, x0)]),
        "coffee": dict(mur=[e_mur], comptoir=[e_comptoir], vitrine=[e_vitrine]), "cafelivres": dict(mur=[v_mur], comptoir=[v_comptoir], vitrine=[v_vitrine]),
        "torrefacteur": dict(mur=[g_mur], comptoir=[g_comptoir], vitrine=[g_vitrine]), "glacier": dict(mur=[s_mur], comptoir=[s_comptoir], vitrine=[s_vitrine])})


ICI_ = set(globals()) | {"ICI_", "o", "faire", "plus", "R", "C"}

if __name__ == "__main__":
    images(sys.argv[1])
