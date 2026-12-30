"""Quatre cafés de plus pour etals.py : le coffee-shop de bois clair et de vert sapin, le café-librairie, le torréfacteur de béton et de cuivre, le glacier.
Les images (menus à la craie, fresque, couvertures, étiquettes) sont dessinées par `images`, que Blender fait lancer par le Python de départ, le seul qui
ait Pillow. Les outils viennent de etals.modeler et de etals_table (T). Aucune vraie marque."""
import math
import os
import random
import subprocess
import sys

# (Set by the first Python, before Blender is started; Blender keeps what it finds.)
os.environ.setdefault("ETALS_PYTHON", sys.executable)
TAU = math.tau

METIERS = ["coffee", "cafelivres", "torrefacteur", "glacier"]
NOMS = [("#12291f", "#f3e6cc", "ariblk", "SLOW MORNING COFFEE"), ("#1f2c44", "#f0d9a4", "georgiaz", "Le Chat qui Lit"), ("#d9d5cd", "#8a3f1d", "bahnschrift", "CUIVRE & GRAINS"), ("#f6b9c4", "#7a1f3d", "ariblk", "CORNET CLUB"),
        ("#e9dcc3", "#17382b", "georgiab", "LA PAUSE LONGUE"), ("#4a1f16", "#f3e2bd", "georgiab", "CAFÉ DES PAGES"), ("#1b1b1d", "#e39a63", "bahnschrift", "ATELIER 19 GRAMMES"), ("#a9ddd0", "#a3264d", "georgiaz", "Glaces Mirabelle")]
LAMPES = [((1, .84, .66), .95), ((1, .78, .54), .90), ((1, .92, .84), .90), ((1, .94, .90), .95)]


# ---------------------------------------------------------------- outside of Blender: what is drawn

def gobelet_(d, x, y, e, papier="#f6efe0", manchon="#b98350", couvercle="#23201d"):
    """A paper cup, `e` its half height."""
    P = lambda t: [(x + u * e, y + v * e) for u, v in t]
    d.polygon(P([(-.56, -.74), (.56, -.74), (.40, 1), (-.40, 1)]), papier), d.polygon(P([(-.525, -.34), (.525, -.34), (.445, .52), (-.445, .52)]), manchon)
    d.rounded_rectangle((x - .64 * e, y - .86 * e, x + .64 * e, y - .70 * e), .06 * e, couvercle), d.polygon(P([(-.50, -1), (.50, -1), (.55, -.84), (-.55, -.84)]), couvercle)


def tasse_(d, x, y, e, c, cafe="#6b3a1c"):
    d.arc((x + .5 * e, y - .32 * e, x + 1.15 * e, y + .36 * e), 0, 360, c, max(int(.13 * e), 2)), d.pieslice((x - .8 * e, y - 1.12 * e, x + .8 * e, y + .72 * e), 0, 180, c), d.rounded_rectangle((x - 1.05 * e, y + .78 * e, x + 1.05 * e, y + .92 * e), .07 * e, c), d.ellipse((x - .8 * e, y - .34 * e, x + .8 * e, y - .06 * e), c), d.ellipse((x - .68 * e, y - .29 * e, x + .68 * e, y - .11 * e), cafe)


def vapeur_(d, x, y, e, c, w, n=3):
    for i in range(n):
        u = x + (i - (n - 1) / 2) * e * .5
        d.line([(u + e * .11 * math.sin(k * .5 + i), y - e * k * .07) for k in range(14)], c, w, "curve")


def grain_(d, x, y, e, a, c, fente):
    """A bean, its slit."""
    f = lambda u, v: (x + e * (u * math.cos(a) - v * math.sin(a)), y + e * (u * math.sin(a) + v * math.cos(a)))
    d.polygon([f(math.cos(TAU * i / 26), .66 * math.sin(TAU * i / 26)) for i in range(26)], c), d.line([f(-.92 + .23 * i, .15 * math.sin(i * .8)) for i in range(9)], fente, max(int(.13 * e), 1), "curve")


def cornet_(d, x, y, e, boules, gaufre="#d9963f"):
    """A cone, its balls, `e` the half height of the cone."""
    d.polygon([(x - .56 * e, y), (x + .56 * e, y), (x, y + 1.7 * e)], gaufre)
    for i in range(-4, 5):
        for s in (-1, 1):
            a, b = (x + i * .20 * e, y), (x + i * .20 * e + s * .62 * e, y + 1.7 * e)
            q = [(a[0] + (b[0] - a[0]) * t / 30, a[1] + (b[1] - a[1]) * t / 30) for t in range(31)]
            q = [p for p in q if abs(p[0] - x) < .56 * e * (1 - (p[1] - y) / (1.7 * e))]
            if len(q) > 1:
                d.line(q, "#a9672a", max(int(.035 * e), 1))
    n = len(boules)
    for i, c in enumerate(boules):
        u, v = x + (0 if n == 1 or i == 2 else (i - .5) * .62 * e), y - .32 * e - (.62 * e if i == 2 else 0)
        d.ellipse((u - .50 * e, v - .50 * e, u + .50 * e, v + .50 * e), c)
        for k in range(5):
            d.ellipse((u + (-.50 + k * .2) * e, v + .24 * e, u + (-.28 + k * .2) * e, v + .48 * e), c)
        d.arc((u - .36 * e, v - .36 * e, u + .30 * e, v + .30 * e), 190, 255, "#ffffff", max(int(.06 * e), 1))


def images(dossier):
    """`cafe.png`: sixty-four pictures, eight by eight. `fresque.png`: the wall of the coffee shop. `menu0..3.png`: its slates."""
    from PIL import Image, ImageDraw
    from etals import police
    from etals_rue import Plume, ell, lisse, m_boussole, m_hirondelle, m_lune, m_oeil, m_phare, m_cle, m_papillon
    N, tout = 512, Image.new("RGB", (2048, 2048), "#888")
    craie, ambre = "#f1eadb", "#f0b765"

    def poudre(im, r, n=900):
        """Chalk that was wiped."""
        voile = Image.new("L", im.size, 0)
        v = ImageDraw.Draw(voile)
        for _ in range(n // 30):
            x, y = r.uniform(0, im.width), r.uniform(0, im.height)
            v.line([(x, y), (x + r.uniform(80, 300), y + r.uniform(-20, 20))], r.randrange(6, 16), r.randrange(14, 50))
        im.paste("#cfcabd", (0, 0), voile)

    for k in range(4):
        r = random.Random(k)
        im = Image.new("RGB", (900, 620), "#20241f")
        poudre(im, r)
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c=craie, nom="segoescb", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
        T(450, 66, ("Espresso", "Lattes", "Glacés", "Fournil")[k], 84, ambre), d.line([(150, 132), (380, 128), (520, 134), (750, 130)], craie, 4, "curve")
        for i, (a, b) in enumerate(((("Espresso", "2.2"), ("Allongé", "2.6"), ("Noisette", "2.8"), ("Cortado", "3.4"), ("Cappuccino", "4.0")), (("Vanille", "4.8"), ("Caramel salé", "5.2"), ("Noisette", "5.2"), ("Épices d'hiver", "5.5"), ("Moka blanc", "5.6")),
                                    (("Cold brew", "4.5"), ("Latte glacé", "5.0"), ("Tonic espresso", "5.4"), ("Citronnade", "4.2"), ("Thé pêche", "4.0")), (("Muffin myrtille", "3.2"), ("Cookie XXL", "2.9"), ("Bagel", "6.5"), ("Cake citron", "3.8"), ("Roulé cannelle", "3.9")))[k]):
            y = 192 + i * 84
            T(60, y, a, 50, craie, "segoescb", "lm"), T(652, y, b, 52, ambre, "segoescb", "rm")
        if k == 0:
            tasse_(d, 760, 420, 78, craie, "#20241f"), vapeur_(d, 750, 370, 90, craie, 5)
        elif k == 1:
            gobelet_(d, 775, 390, 130, craie, "#b98350", craie)
        elif k == 2:
            d.polygon([(700, 260), (850, 260), (828, 540), (722, 540)], None, craie, 6), d.line([(790, 250), (815, 160)], ambre, 9)
            for a, b in ((735, 330), (780, 380), (745, 430)):
                d.polygon([(a, b), (a + 40, b - 12), (a + 52, b + 28), (a + 12, b + 40)], None, craie, 4)
        else:
            d.pieslice((690, 240, 860, 410), 180, 360, craie), d.polygon([(700, 335), (850, 335), (826, 460), (724, 460)], ambre)
            for a, b in ((740, 290), (780, 268), (812, 300), (765, 312)):
                d.ellipse((a, b, a + 16, b + 16), "#20241f")
        im.save(os.path.join(dossier, f"menu{k}.png"))

    # The wall: a cup at dawn whose steam becomes a river between the hills.
    F = Image.new("RGB", (1400, 2000), "#e9c793")
    d = ImageDraw.Draw(F)
    for i in range(26, 0, -1):
        c = tuple(int(a + (b - a) * i / 26) for a, b in zip((250, 226, 170), (226, 150, 92)))
        d.ellipse((760 - i * 46, 560 - i * 46, 760 + i * 46, 560 + i * 46), c)
    d.ellipse((590, 390, 930, 730), "#fbf0d2")
    r = random.Random(4)
    for j, (h, c) in enumerate(((820, "#c9774a"), (930, "#a9532f"), (1050, "#5f6b4a"), (1180, "#2f4f3e"), (1320, "#183328"))):
        g = r.uniform(0, 9)
        d.polygon([(0, 2000)] + [(x, h + (90 - j * 8) * math.sin(x / (190 + 25 * j) + g) + 34 * math.sin(x / 77 + g * 2)) for x in range(0, 1420, 10)] + [(1400, 2000)], c)
        for q in range(4):
            d.line([(x, h + 40 + q * 26 + (90 - j * 8) * math.sin(x / (190 + 25 * j) + g) + 34 * math.sin(x / 77 + g * 2)) for x in range(0, 1420, 10)], tuple(max(int(int(c[m:m + 2], 16) * .86), 0) for m in (1, 3, 5)), 5, "curve")
    # (Steam: a broad ribbon, light on one side.)
    axe = lisse([(700, 1500), (560, 1330), (820, 1180), (640, 1010), (900, 860), (760, 640), (980, 420), (860, 180), (1010, -60)], False, 60)
    for w, c in ((150, "#fbf0d2"), (104, "#f3d9a8"), (46, "#fbf0d2")):
        for i, (x, y) in enumerate(axe):
            R = w / 2 * (1 - .72 * i / len(axe))
            d.ellipse((x - R, y - R, x + R, y + R), c)
    tasse_(d, 690, 1640, 330, "#f6efe0", "#4a2413"), d.rectangle((0, 1944, 1400, 2000), "#0f241b")
    for i in range(5):
        d.line([(530 + i * 80, 1700), (540 + i * 75, 1790 - 9 * abs(i - 2) ** 2)], "#c9774a", 12)
    for x, y, a in ((180, 420, .4), (300, 250, 1.2), (150, 700, 2.1), (1210, 760, .3), (1260, 1010, 1.8), (330, 940, .9)):
        grain_(d, x, y, 52, a, "#5a2c18", "#e2a06a")
    for x, y in ((420, 420), (500, 360), (1180, 300), (1090, 400)):
        d.line([(x - 40, y - 14), (x - 14, y - 22), (x, y), (x + 14, y - 22), (x + 40, y - 14)], "#5a2c18", 8, "curve")
    F.save(os.path.join(dossier, "fresque.png"))

    for k in range(64):
        r = random.Random(k * 13 + 1)
        im = Image.new("RGB", (N, N), "#efe6d2")
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c="#1a1512", nom="impact", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
        if k < 8:
            # Bags of the coffee shop.
            fond, encre, vif = (("#17382b", "#f3e6cc", "#d98a3f"), ("#d9a860", "#17382b", "#f6efe0"), ("#8f3a22", "#f6e3c0", "#e9b45a"), ("#23282b", "#f3e6cc", "#7fae96"), ("#f0e4cb", "#17382b", "#c9662f"), ("#2f5a6b", "#f3e6cc", "#e9b45a"), ("#6b4a34", "#f6e3c0", "#c9d6c0"), ("#c9662f", "#fff4dc", "#17382b"))[k]
            im.paste(fond, (0, 0, N, N)), d.ellipse((146, 60, 366, 280), vif)
            for i in range(3):
                d.polygon([(60 + i * 90, 300), (170 + i * 90, 130 + 30 * (i % 2)), (290 + i * 90, 300)], (encre, fond, encre)[i], encre)
            d.rectangle((0, 300, N, 312), encre), T(256, 362, ("AUBE", "MIEL", "BRAISE", "MINUIT", "CLAIRE", "MARÉE", "SENTIER", "ZESTE")[k], 76, encre, "ariblk"), T(256, 432, "café en grains · 250 g", 36, encre, "georgiab")
            for i in range(5):
                grain_(d, 160 + i * 48, 480, 15, .6, vif, fond)
        elif k < 16:
            # Bags of the roaster: next to nothing.
            i = k - 8
            fond, encre = (("#f1eee8", "#1b1b1d"), ("#1b1b1d", "#f1eee8"), ("#c8743f", "#1b1b1d"), ("#d9d5cd", "#8a3f1d"), ("#e9b9a0", "#1b1b1d"), ("#f1eee8", "#c8743f"), ("#2f3a3f", "#e39a63"), ("#b9c4bf", "#1b1b1d"))[i]
            im.paste(fond, (0, 0, N, N))
            if i % 4 == 0:
                d.ellipse((130, 60, 382, 312), encre)
            elif i % 4 == 1:
                for j in range(9):
                    d.line([(90, 80 + j * 27), (422, 80 + j * 27)], encre, 3 + j * 2)
            elif i % 4 == 2:
                d.pieslice((110, 60, 410, 360), 180, 360, encre), d.pieslice((180, 120, 340, 280), 0, 180, encre)
            else:
                for a in range(4):
                    d.rectangle((120 + a * 70, 300 - 60 * (a + 1), 172 + a * 70, 300), encre)
            T(60, 380, ("LOT 07", "LOT 12", "LOT 19", "LOT 23", "LOT 31", "LOT 42", "LOT 56", "LOT 64")[i], 84, encre, "bahnschrift", "lm"), T(60, 444, ("1 900 m — lavé", "2 100 m — nature", "1 650 m — miel", "1 800 m — lavé")[i % 4], 36, encre, "bahnschrift", "lm")
        elif k < 32:
            # Books, their faces.
            i = k - 16
            p = (("#1f3a5a", "#f0d9a4", "#c9432f"), ("#c9432f", "#f6ecd6", "#1f2c44"), ("#e9dcc3", "#1f3a5a", "#c9662f"), ("#2f5a4a", "#f0d9a4", "#e08a3f"), ("#e0a12f", "#2a1b16", "#8f2a22"), ("#5a2440", "#f3d9c0", "#e08a6b"), ("#171a20", "#e9e2d0", "#c9a24a"), ("#8fb4b0", "#1f2c44", "#f6ecd6"))[i % 8]
            im.paste(p[0], (0, 0, N, N)), d.rectangle((26, 20, 486, 492), None, p[1], 6)
            f = (m_boussole, m_hirondelle, m_lune, m_phare, m_cle, m_papillon, m_oeil)[i % 7]
            f(Plume(d, 256, 300, 140, p[1], .04), p[2], p[1], p[0]), T(256, 96, ("LE LONG HIVER", "MARÉE HAUTE", "SEPT ÉTAGES", "LA LANTERNE", "UN ÉTÉ DE FER", "NOCTURNES", "L'ESCALIER", "SOUS LA PLUIE", "LA VILLE BASSE", "LETTRES D'EN HAUT", "LE VERGER", "PAPIER BLEU", "CENT FENÊTRES", "LA TRAVERSÉE", "BRUMES", "AU REVOIR, HIER")[i], 38, p[1], "georgiab"), T(256, 462, "roman", 32, p[1], "georgiaz")
        elif k < 40:
            # Bills of the ice maker, his labels.
            i = k - 32
            fond, c = (("#fdeef0", "#a3264d"), ("#dff3ec", "#1f6b5a"), ("#fff4d6", "#b3602a"), ("#e8e0f5", "#5a3a8a"))[i % 4]
            im.paste(fond, (0, 0, N, N))
            if i < 4:
                d.rectangle((16, 16, 495, 495), None, c, 6), cornet_(d, 256, 250, 118, (("#f59ab0", "#fbe6b8", "#8fd0b8"), ("#8fd0b8", "#6b3a24"), ("#f2b04a", "#f59ab0", "#fff4dc"), ("#b79ae0", "#f59ab0"))[i]), T(256, 66, ("TROIS BOULES", "MENTHE-CHOCO", "ABRICOT", "MYRTILLE")[i], 48, c, "ariblk")
            else:
                T(256, 60, ("PARFUMS", "COUPES", "SORBETS", "TOPPINGS")[i - 4], 72, c, "ariblk")
                for j, l in enumerate((("Vanille", "Pistache", "Fraise", "Café", "Caramel"), ("Sundae  6.5", "Pêche  7", "Banane  8", "Liégeois  7", "Royale  9"), ("Citron", "Mangue", "Cassis", "Poire", "Framboise"), ("Noisettes", "Chantilly", "Coulis", "Meringue", "Éclats"))[i - 4]):
                    d.ellipse((58, 124 + j * 74, 104, 170 + j * 74), (("#fbe6b8", "#a9cf8f", "#f59ab0", "#6b3a24", "#e0a04a"), ("#f59ab0", "#f6b07a", "#fbe08a", "#6b3a24", "#d9486b"), ("#fbe86a", "#f2a63a", "#5a2a5a", "#d9e0a0", "#d9486b"), ("#b98350", "#fffaf0", "#c9203a", "#f6efe0", "#4a2413"))[i - 4][j], c, 3), T(130, 147 + j * 74, l, 48, c, "georgiab", "lm")
        elif k < 44:
            # Roasted beans, three shades of them, and green ones.
            im.paste(("#1a0c07", "#2a140b", "#3a1e10", "#59603f")[k - 40], (0, 0, N, N))
            c = (("#3a1c10", "#4a2616", "#2c140b"), ("#5a2f1a", "#6b3a21", "#472313"), ("#7a4526", "#8a5230", "#643619"), ("#9aa477", "#adb58a", "#858f63"))[k - 40]
            for _ in range(900):
                grain_(d, r.uniform(0, N), r.uniform(0, N), 20, r.uniform(0, 3.1), r.choice(c), ("#150805", "#2a120a", "#3f1f0e", "#5f683f")[k - 40])
        elif k < 46:
            # Terrazzo.
            im.paste(("#f3e6e0", "#e4ece6")[k - 44], (0, 0, N, N))
            for _ in range(330):
                x, y, R = r.uniform(0, N), r.uniform(0, N), r.choice((4, 6, 9, 14))
                d.polygon([(x + R * r.uniform(.6, 1.2) * math.cos(TAU * i / 6), y + R * r.uniform(.6, 1.2) * math.sin(TAU * i / 6)) for i in range(6)], r.choice(("#e58a9a", "#7fbfae", "#d9a24a", "#8a4a58", "#ffffff", "#5f7f8f", "#c9b8a8")))
        elif k < 48:
            # What a screen shows.
            im.paste(("#f4f6f8", "#1c2230")[k - 46], (0, 0, N, N)), d.rectangle((0, 0, 120, N), ("#dfe6ec", "#141926")[k - 46])
            for j in range(9):
                d.rectangle((150, 50 + j * 50, 150 + r.uniform(120, 330), 68 + j * 50), ("#8f9fae", ("#6fd0a0", "#e0a04a", "#7fa8f0")[j % 3])[k - 46])
        elif k < 51:
            # The top of a cup: a leaf, a heart, a tulip.
            im.paste("#7a4322", (0, 0, N, N))
            for R in range(250, 0, -10):
                d.ellipse((256 - R, 256 - R, 256 + R, 256 + R), tuple(int(a + (b - a) * R / 250) for a, b in zip((176, 108, 58), (112, 58, 28))))
            if k == 48:
                for j in range(6):
                    w = 150 - j * 20
                    d.polygon(lisse([(256 - w, 340 - j * 46), (256, 300 - j * 46), (256 + w, 340 - j * 46), (256, 372 - j * 46)]), "#f6ead2"), d.polygon(lisse([(256 - w * .8, 350 - j * 46), (256, 318 - j * 46), (256 + w * .8, 350 - j * 46), (256, 384 - j * 46)]), "#a8683a")
                d.line([(256, 60), (256, 420)], "#f6ead2", 12)
            else:
                for j in range(1 if k == 49 else 3):
                    e = (1.5 if k == 49 else 1) - .22 * j
                    y = 260 if k == 49 else 330 - j * 92
                    d.polygon([(256 + e * u, y + e * v) for u, v in lisse([(0, -40), (40, -78), (92, -50), (78, 10), (0, 88), (-78, 10), (-92, -50), (-40, -78)])], "#f6ead2")
        elif k == 51:
            im.paste("#5a2320", (0, 0, N, N))
            for i, c in enumerate(("#d9b36a", "#1f3a4a", "#d9b36a", "#8f3a2a")):
                d.rectangle((14 + i * 18, 14 + i * 18, 498 - i * 18, 498 - i * 18), None, c, 9)
            for j in range(3):
                for i in range(3):
                    x, y = 146 + i * 110, 146 + j * 110
                    d.polygon([(x, y - 46), (x + 46, y), (x, y + 46), (x - 46, y)], ("#1f3a4a", "#d9b36a")[(i + j) % 2]), d.polygon([(x, y - 22), (x + 22, y), (x, y + 22), (x - 22, y)], "#8f3a2a")
        elif k == 52:
            # What is stamped on jute.
            im.paste("#a58455", (0, 0, N, N))
            for i in range(0, N, 8):
                d.line([(i, 0), (i, N)], "#8f7046", 2), d.line([(0, i), (N, i)], "#b8976a", 2)
            T(256, 130, "GRAINS VERTS", 62, "#33241a"), T(256, 384, "60 KG", 110, "#33241a"), d.rectangle((60, 186, 452, 194), "#33241a"), grain_(d, 256, 258, 48, .5, "#33241a", "#a58455")
        elif k < 56:
            # Frames for the readers.
            i = k - 53
            im.paste(("#f0e2c4", "#1f2c44", "#8f3a2a")[i], (0, 0, N, N))
            c = ("#1f2c44", "#f0e2c4", "#f6e3c0")[i]
            if i == 0:
                T(256, 130, "« encore", 74, c, "georgiaz"), T(256, 230, "un chapitre", 74, c, "georgiaz"), T(256, 330, "et j'arrive »", 74, c, "georgiaz"), d.line([(150, 420), (362, 420)], c, 6)
            elif i == 1:
                m_lune(Plume(d, 256, 220, 150, c, .04), "#e0b04a", "#c9432f", "#1f2c44"), T(256, 440, "OUVERT TARD", 60, c, "georgiab")
            else:
                tasse_(d, 240, 270, 120, c, "#5a2a1c"), vapeur_(d, 240, 210, 130, c, 9), T(256, 452, "THÉ · CAFÉ", 60, c, "georgiab")
        else:
            i = k - 56
            im.paste(("#17382b", "#f3e6cc", "#c9662f", "#23282b", "#f1eee8", "#f3e6cc", "#dfe9e2", "#6b4a34")[i], (0, 0, N, N))
            if i == 0:
                T(256, 150, "WIFI", 130, "#f3e6cc"), T(256, 290, "gratuit", 80, "#f3e6cc", "segoescb"), T(256, 400, "sourires aussi", 56, "#e9b45a", "segoescb")
            elif i == 1:
                gobelet_(d, 256, 270, 170), vapeur_(d, 256, 80, 60, "#17382b", 7)
            elif i == 2:
                T(256, 140, "PRENEZ", 100, "#fff4dc"), T(256, 256, "VOTRE", 100, "#fff4dc"), T(256, 372, "TEMPS", 100, "#fff4dc")
            elif i == 3:
                for j in range(7):
                    for q in range(7):
                        grain_(d, 58 + q * 66, 58 + j * 66, 24, (q + j) * .7, "#e39a63" if (q * j) % 5 == 1 else "#8a5230", "#23282b")
            elif i == 4:
                T(256, 256, "19 g", 190, "#1b1b1d", "bahnschrift")
            else:
                for j in range(4):
                    d.line([(x, 90 + j * 110 + 30 * math.sin(x / 60 + j)) for x in range(-10, 530, 10)], ("#17382b", "#c9662f", "#5f7f6b", "#e9b45a")[(j + i) % 4], 46, "curve")
        tout.paste(im.resize((256, 256), Image.LANCZOS), (k % 8 * 256, k // 8 * 256))
    tout.save(os.path.join(dossier, "cafe.png"))


def petit(im, d, k):
    """The four small signs, then four bills."""
    from etals import police
    from etals_rue import Plume, m_lune
    N = 512
    T = lambda x, y, mot, t, c, nom="ariblk", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
    if k < 4:
        fond, encre = NOMS[k][:2]
        im.paste(fond, (0, 0, N, N)), d.rounded_rectangle((16, 16, N - 17, N - 17), 34, None, encre, 8)
    if k == 0:
        gobelet_(d, 256, 262, 118), vapeur_(d, 256, 132, 72, encre, 9), T(256, 438, "À EMPORTER", 50, encre)
    elif k == 1:
        for e in (-1, 1):
            d.polygon([(256, 330), (256 + e * 60, 300), (256 + e * 176, 306), (256 + e * 176, 160), (256 + e * 60, 152), (256, 186)], encre)
            for j in range(4):
                d.line([(256 + e * 34, 212 + j * 27), (256 + e * 150, 194 + j * 28)], fond, 7)
        vapeur_(d, 256, 140, 60, encre, 8), T(256, 420, "CAFÉ & LIVRES", 46, encre, "georgiab")
    elif k == 2:
        grain_(d, 256, 200, 142, -.7, encre, fond), T(256, 400, "TORRÉFIÉ", 60, encre, "bahnschrift"), T(256, 456, "SUR PLACE", 44, encre, "bahnschrift")
    elif k == 3:
        cornet_(d, 256, 200, 112, ("#fff4dc", "#8fd0b8", "#d9486b")), T(256, 440, "GLACES", 72, encre)
    elif k == 4:
        im.paste("#17223a", (0, 0, N, N))
        d.ellipse((40, 130, 300, 390), "#e9a23f"), tasse_(d, 200, 290, 92, "#f6ecd6"), vapeur_(d, 200, 230, 110, "#f6ecd6", 8)
        d.line([(330, 180), (330, 360)], "#f6ecd6", 12), d.line([(330, 186), (440, 160), (440, 336)], "#f6ecd6", 12), d.ellipse((276, 338, 338, 384), "#f6ecd6"), d.ellipse((386, 314, 448, 360), "#f6ecd6")
        T(256, 68, "JAZZ AU COMPTOIR", 44, "#f6ecd6"), T(256, 446, "tous les jeudis, 20 h", 42, "#e9a23f", "georgiaz")
    elif k == 5:
        im.paste("#f0e2c4", (0, 0, N, N)), d.rectangle((18, 18, 493, 493), None, "#8f2a22", 6)
        T(256, 84, "CLUB DE LECTURE", 44, "#8f2a22", "georgiab")
        for i, (w, c) in enumerate(((300, "#1f3a5a"), (250, "#c9662f"), (320, "#2f5a4a"), (270, "#e0a12f"), (220, "#8f2a22"))):
            y = 360 - i * 44
            d.rounded_rectangle((256 - w / 2 + (i % 2) * 14, y, 256 + w / 2 + (i % 2) * 14, y + 40), 5, c), d.rectangle((256 - w / 2 + 30 + (i % 2) * 14, y, 256 - w / 2 + 38 + (i % 2) * 14, y + 40), "#f0e2c4")
        d.rounded_rectangle((226, 146, 286, 184), 6, "#1f2c44"), d.arc((276, 150, 306, 178), 270, 90, "#1f2c44", 6)
        T(256, 446, "un livre, un thé, vingt avis", 30, "#1f2c44", "georgiaz")
    elif k == 6:
        im.paste("#d9d5cd", (0, 0, N, N))
        for i in range(5):
            x = 76 + i * 90
            d.rectangle((x - 30, 330 - (70, 130, 190, 110, 160)[i], x + 30, 330), ("#c8743f", "#1b1b1d")[i % 2]), grain_(d, x, 366, 20, -.7, "#1b1b1d", "#d9d5cd")
        T(40, 72, "CINQ ORIGINES", 54, "#1b1b1d", "bahnschrift", "lm"), T(40, 446, "dégustation, samedi 10 h", 38, "#8a3f1d", "bahnschrift", "lm")
    elif k == 7:
        im.paste("#8fd6c6", (0, 0, N, N))
        for i in range(0, 32, 2):
            d.polygon([(256, 270), (256 + 520 * math.cos(TAU * i / 32), 270 + 520 * math.sin(TAU * i / 32)), (256 + 520 * math.cos(TAU * (i + 1) / 32), 270 + 520 * math.sin(TAU * (i + 1) / 32))], "#a9e2d5")
        cornet_(d, 150, 230, 92, ("#f59ab0", "#fff4dc")), cornet_(d, 362, 230, 92, ("#6b3a24", "#fbe08a"))
        T(256, 66, "2 BOULES", 78, "#a3264d"), T(256, 456, "LA 3e OFFERTE", 50, "#a3264d")


# ---------------------------------------------------------------- in Blender

def modeler(o):
    # The tools of etals.modeler, and those etals_table made from them, become the names of this module.
    import etals_table as T
    # (What this one defines itself keeps its name.)
    for d in (o, vars(T)):
        globals().update({k: v for k, v in d.items() if not k.startswith("_") and k not in ICI_})
    images_faites.clear()
    return [pendu(f) for f in (coffee, cafelivres, torrefacteur, glacier)]


images_faites = []
CHENE, NOYER, SAPIN, NOIR_, CUIVRE, LAITON_, CUIR, KRAFT, CREME = (.86, .49, .22), (.17, .075, .035), (.018, .070, .048), (.022, .023, .025), (.80, .33, .15), (.78, .53, .20), (.30, .105, .035), (.42, .25, .12), (.74, .68, .56)


def pendu(f):
    """The same, but what hangs before the window is drawn out from under the lamps of the ceiling, which would burn it."""
    def g(r, plan):
        f(r, plan)
        if plan == "devant":
            bpy.context.view_layer.update()
            for a in bpy.context.scene.collection.objects:
                if a.type != "LIGHT" and max((a.matrix_world @ Vector(p)).z for p in a.bound_box) > 2.25:
                    a.location.y -= .6
    return g


def fichier(nom):
    if not images_faites:
        subprocess.run([os.environ["ETALS_PYTHON"], "-W", "ignore", os.path.abspath(__file__), tmp], check=True)
        images_faites.append(1)
    return bpy.data.images.load(os.path.join(tmp, nom), check_existing=True)


def papier(brille=0.0, nom="cafe.png", rough=.5):
    """What bears a picture of `images`; the object says which (`lab`)."""
    m = matiere(f"{nom}{brille}{rough}", rough, etiquette=True, brille=brille)
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.image = fichier(nom)
    return m


def image(k, x, y, z, w, h, brille=0.0, tilt=0.0, turn=0.0, penche=0.0, ep=.004):
    """One of the sixty-four, its foot there."""
    me = boite(w, ep, h, "mat", 0)
    me.materials[0] = papier(brille)
    a = objet(me, (x + w / 2, y, z), BLANC, k)
    a.rotation_euler = (tilt, penche, turn)
    return a


def grande(nom, x0, x1, y, z0, z1, brille=0.0):
    """A whole picture, by itself."""
    me = maille([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], ["mat"])
    for l, q in zip(me.uv_layers[0].data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = q
    me.materials[0] = papier(brille, nom)
    return objet(me, (0, 0, 0), BLANC, 56)


def enroule(k, x, y, z, R, h, a0=180.0, a1=360.0, R1=None, brille=0.0):
    """One of the sixty-four, round something."""
    me = tole(1, 1, lambda s, t: ((R + ((R1 or R) - R) * t) * math.cos(math.radians(a0 + (a1 - a0) * s)), (R + ((R1 or R) - R) * t) * math.sin(math.radians(a0 + (a1 - a0) * s)), h * t), "mat", (30, 2))
    me.materials[0] = papier(brille)
    return objet(me, (x, y, z), BLANC, k)


def coussin(x, y, z, w, d, h, c, mat="cuir", dur=.42, tilt=0.0, turn=0.0):
    """Upholstery: a box that has been blown up."""
    p = lambda v: math.copysign(abs(v) ** dur, v)
    cle = ("coussin", w, d, h, mat, dur)
    if cle not in boules:
        def fx(s, t):
            a, b = TAU * s, math.pi * (t - .5)
            return (w / 2 * p(math.cos(a)) * p(math.cos(b)), d / 2 * p(math.sin(a)) * p(math.cos(b)), h / 2 * p(math.sin(b)))
        boules[cle] = tole(1, 1, fx, "mat" if mat == "cuir" else mat, (40, 20))
        if mat == "cuir":
            boules[cle].materials[0] = matiere("cuir", .38)
    a = objet(boules[cle], (x, y, z), c)
    a.rotation_euler = (tilt, 0, turn)
    return a


def boul(x, y, z, R, c, mat="laque"):
    return objet(boule(.1, mat), (x, y, z), c, scale=tuple(k * 10 for k in (R if isinstance(R, tuple) else (R, R, R))))


def clair(c, k):
    return tuple(min(q * k, 1) for q in c)


def panneau(x0, x1, z0, z1, c, bord=LAITON_, y=.23):
    """The board that hangs behind words of light: whatever the wall is, they are read."""
    bloc(x0, x1, y, y + .03, z0, z1, c, "mat", .012), tube([(a, y - .004, b) for a, b in ((x0 + .012, z0 + .012), (x1 - .012, z0 + .012), (x1 - .012, z1 - .012), (x0 + .012, z1 - .012), (x0 + .012, z0 + .012))], .007, bord, "chrome", 8)
    for x in (x0 + .12, x1 - .12):
        tube([(x, y + .015, z1), (x, y + .015, 3.2)], .005, NOIR_, "mat", 6)


def lames(x0, x1, z0, z1, w, c, r, y=1.40, mat="bois"):
    """Boards side by side, each a little of its own colour."""
    n = max(1, round((x1 - x0) / w))
    w = (x1 - x0) / n
    for i in range(n):
        bloc(x0 + i * w + .002, x0 + (i + 1) * w - .002, y - .018, y, z0, z1, clair(c, r.uniform(.82, 1.14)), mat, .004)


# ---- Coffee, and what goes with it.

def gobelet(x, y, z, e=1.0, manchon=KRAFT, couvercle=NOIR_, papier_=(.76, .73, .66), signe=True):
    """A paper cup, its sleeve, its lid."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.028, 0), (.0285, .004), (.040, .112), (.001, .112)], papier_, "mat", 32), rond(0, 0, .030, [(.0318, 0), (.0325, .001), (.0385, .056), (.0375, .057)], manchon, "mat", 32)
        if couvercle:
            rond(0, 0, .110, [(.0425, 0), (.0435, .004), (.0425, .010), (.039, .012), (.037, .024), (.034, .026), (.033, .021), (.001, .021)], couvercle, n=32)
        if signe:
            enroule(59, 0, 0, .042, .0342, .032, 235, 305, .0376)


def pile(x, y, z, n, e=1.0, c=(.76, .73, .66)):
    """Paper cups one in the other, upside down."""
    for i in range(n):
        rond(x, y, z + i * .014 * e, [(.043 * e, 0), (.044 * e, .003 * e), (.042 * e, .006 * e), (.030 * e, .108 * e), (.028 * e, .112 * e), (.001, .112 * e)], clair(c, 1 - .06 * (i % 2)), "mat", 28)


def mug(x, y, z, c, e=1.0, cote=1):
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.034, 0), (.038, .004), (.040, .02), (.040, .088), (.037, .090), (.036, .080), (.001, .080)], c, n=30), tube(courbe([(cote * .038, 0, .075), (cote * .064, 0, .070), (cote * .064, 0, .030), (cote * .037, 0, .022)], 6), .0055, c, "laque", 8)


def sirop(x, y, z, c, e=1.0):
    """A bottle and its pump."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.032, 0), (.035, .006), (.035, .15), (.028, .18), (.013, .205), (.013, .23)], c, n=26), rond(0, 0, .045, [(.0355, 0), (.0356, .075)], (.74, .69, .56), "mat", 26), rond(0, 0, .072, [(.0360, 0), (.0360, .018)], clair(c, .9), "mat", 26)
        rond(0, 0, .228, [(.016, 0), (.016, .02), (.006, .024), (.006, .055)], NOIR_, n=18), tube([(0, 0, .280), (.012, -.03, .280), (.014, -.048, .268)], .005, NOIR_)


def bocal_grains(x, y, z, R, h, k=41, couv=LAITON_):
    """Beans behind glass."""
    enroule(k, x, y, z + .008, R * .94, h * .80), rond(x, y, z + .008 + h * .80, [(R * .94, 0), (R * .6, .008), (.001, .012)], (.07, .03, .015), "mat", 28)
    habille(rond(x, y, z, [(R * .94, 0), (R, .008), (R, h * .92), (R * .84, h)], BLANC, n=40), cristal()), rond(x, y, z + h, [(R * .88, 0), (R * .90, .006), (R * .90, .024), (R * .84, .030), (.001, .030)], couv, "chrome" if couv in (LAITON_, CUIVRE) else "bois", 36), boul(x, y, z + h + .040, R * .20, couv, "chrome")


def sac(k, x, y, z, w=.13, h=.21, tilt=0.0, turn=0.0, c=None):
    """A bag of coffee: its front, pleats, its top folded, a tie."""
    d = w * .62
    with groupe(x, y, z, tilt=tilt, turn=turn):
        g = k * 1.7
        def fx(s, t):
            b = (max(4 * s * (1 - s), 0) ** .30) * (1 - .55 * max(t - .80, 0) / .20)
            return ((s - .5) * w * (1 - .03 * math.sin(math.pi * t)), -d / 2 * b - .003 * math.sin(s * 9 + g) * math.sin(t * 13 + g), h * .86 * t)
        me = tole(1, 1, fx, "mat", (24, 20))
        me.materials[0] = papier(0.0, rough=.42)
        objet(me, (0, 0, 0), BLANC, k)
        coul = c or [(.018, .055, .035), (.62, .38, .13), (.26, .045, .02), (.022, .026, .030), (.72, .65, .50), (.035, .10, .14), (.15, .075, .037), (.55, .13, .035), (.76, .73, .68), (.02, .02, .022), (.55, .17, .06), (.62, .58, .53), (.70, .42, .29), (.76, .73, .68), (.035, .05, .055), (.42, .49, .45)][k % 16]
        objet(boite(w * .985, d * .7, h * .80, "mat", .012), (0, -d * .12, 0), coul), bloc(-w * .49, w * .49, -d * .24, d * .10, h * .84, h * .97, clair(coul, .85), "mat", .006), bloc(-w * .52, w * .52, -d * .27, -d * .22, h * .885, h * .915, LAITON_, "chrome", .002)


def machine(x, y, z, L=.92, c=SAPIN, groupes=3):
    """The espresso machine: chrome round a painted shell, its groups, dials, wands, cups that warm on top."""
    with groupe(x, y, z):
        for e in (-1, 1):
            for v in (.05, .40):
                rond(e * (L / 2 - .07), v, 0, [(.028, 0), (.024, .03), (.018, .07)], INOX, "chrome", 20)
        prisme([(-L / 2, .07), (L / 2, .07), (L / 2, .13), (L / 2 - .015, .14), (-L / 2 + .015, .14), (-L / 2, .13)], 0, .46, INOX, "chrome", .010), bloc(-L / 2 + .05, L / 2 - .05, .22, .46, .13, .34, (.30, .31, .32), "metal", .01)
        for i in range(30):
            bloc(-L / 2 + .06 + i * (L - .12) / 30, -L / 2 + .06 + (i + .55) * (L - .12) / 30, .01, .20, .142, .146, NOIR_, "mat", 0)
        # The shell, its cheeks, a band of keys.
        prisme([(-L / 2 - .01, .33), (L / 2 + .01, .33), (L / 2 + .025, .40), (L / 2 + .01, .53), (-L / 2 - .01, .53), (-L / 2 - .025, .40)], .02, .46, c, "laque", .020), bloc(-L / 2 - .02, L / 2 + .02, .01, .03, .385, .397, LAITON_, "chrome", .003), bloc(-L / 2 - .005, L / 2 + .005, .01, .03, .505, .515, LAITON_, "chrome", .003)
        for e in (-1, 1):
            prisme([(e * (L / 2 - .005) - .022, .10), (e * (L / 2 - .005) + .022, .10), (e * (L / 2 - .005) + .022, .36), (e * (L / 2 - .005) - .022, .36)], .10, .46, clair(c, 1.4), "laque", .010)
        lettres("lente", 0, .012, .452, .062, LAITON_, "chrome", "georgiaz", 0, .003)
        for i in range(groupes):
            q = (i - (groupes - 1) / 2) * L * .26
            rond(q, .08, .245, [(.036, 0), (.044, .010), (.044, .050), (.052, .055), (.052, .085)], INOX, "chrome", 32), rond(q, .08, .222, [(.030, 0), (.040, .006), (.040, .030)], INOX, "chrome", 32), tube(courbe([(q, .045, .240), (q + .004, -.03, .236), (q + .008, -.115, .222)]), lambda t: .009 + .008 * t, NOYER, "bois", 14), boul(q + .008, -.118, .221, .018, LAITON_, "chrome")
            for e in (-1, 1):
                tube([(q + e * .013, .075, .222), (q + e * .015, .072, .200)], .006, INOX, "chrome", 10)
                if i != 1:
                    tube([(q + e * .015, .072, .200), (q + e * .012, .072, .172)], .0022, (.10, .035, .010), "laque", 6)
            if i != 1:
                tasse(q, .072, .146, .62)
            for j in range(4):
                rond(q - .036 + j * .024, .020, .357, [(.008, 0), (.008, .006), (.001, .007)], (1, .72, .30) if j == i else (.75, .74, .70), "lampe", 14, math.pi / 2)
        for e in (-1, 1):
            rond(e * L * .37, .020, .455, [(.030, 0), (.031, .008), (.027, .012), (.001, .010)], LAITON_, "chrome", 28, math.pi / 2), rond(e * L * .37, .009, .455, [(.025, 0), (.025, .002), (.001, .002)], (.76, .73, .64), "lampe", 24, math.pi / 2), tube([(e * L * .37 - .003, .005, .450), (e * L * .37 + .012, .005, .469)], .002, NOIR_, "mat", 5)
            tube(courbe([(e * L * .45, .04, .33), (e * L * .46, -.02, .31), (e * L * .455, -.03, .22), (e * L * .44, -.05, .155)]), .007, INOX, "chrome"), boul(e * L * .45, -.005, .355, (.020, .016, .020), NOIR_)
        # Cups on top, behind their rail.
        for i in range(int(L / .078)):
            u = -L / 2 + .06 + i * .078
            for j in range(1 + (i % 3 != 1)):
                rond(u, .20 + .02 * (i % 2), .532 + j * .045, [(.022, 0), (.026, .004), (.036, .040), (.036, .046), (.033, .046), (.001, .02)], ((.76, .73, .66), clair(SAPIN, 1.6), (.62, .30, .10))[(i * 2 + j) % 3], n=24)
        tube([(-L / 2 + .02, .06, .585), (L / 2 - .02, .06, .585)], .006, INOX, "chrome")
        for e in (-1, 0, 1):
            tube([(e * (L / 2 - .02), .06, .53), (e * (L / 2 - .02), .06, .585)], .005, INOX, "chrome")


def moulin(x, y, z, c=NOIR_, e=1.0):
    """A grinder: beans in its hopper."""
    with groupe(x, y, z, e=e):
        bloc(-.075, .075, 0, .20, 0, .030, INOX, "chrome", .008), prisme([(-.062, .03), (.062, .03), (.070, .16), (.070, .33), (.050, .36), (-.050, .36), (-.070, .33), (-.070, .16)], .03, .19, c, "laque", .014)
        enroule(41, 0, .11, .385, .050, .11, 180, 360, .078), habille(rond(0, .11, .36, [(.040, 0), (.052, .02), (.085, .16), (.085, .175)], BLANC, n=36), cristal()), rond(0, .11, .53, [(.088, 0), (.088, .010), (.02, .016), (.014, .030), (.001, .032)], NOIR_, n=32)
        rond(0, .0, .175, [(.034, 0), (.036, .06), (.030, .07)], INOX, "chrome", 28), tube([(-.030, .02, .115), (-.030, -.035, .115)], .006, INOX, "chrome"), tube([(.030, .02, .115), (.030, -.035, .115)], .006, INOX, "chrome")
        rond(0, .028, .28, [(.022, 0), (.022, .006), (.001, .006)], (.76, .72, .62), "lampe", 24, math.pi / 2), bloc(-.05, .05, .024, .03, .235, .243, LAITON_, "chrome", .002)


def muffin(r, x, y, z, e=1.0, c=None):
    c = c or r.choice([((.48, .24, .08), (.03, .04, .16)), ((.12, .045, .02), (.04, .015, .008)), ((.60, .36, .12), (.50, .05, .04)), ((.42, .19, .06), (.10, .035, .015))])
    with groupe(x, y, z, e=e, turn=r.uniform(0, 6)):
        objet(tole(1, 1, lambda s, t: ((.026 + .012 * t) * (1 + .035 * math.cos(s * TAU * 22)) * math.cos(TAU * s), (.026 + .012 * t) * (1 + .035 * math.cos(s * TAU * 22)) * math.sin(TAU * s), .042 * t), "mat", (132, 3)), (0, 0, 0), r.choice([(.70, .62, .46), (.10, .05, .03), (.55, .36, .18)]))
        g = r.uniform(0, 9)
        def dome(s, t):
            a, b = TAU * s, math.pi / 2 * (1.24 * t - .24)
            q = 1 + .05 * math.sin(a * 4 + g) * math.cos(b) + .03 * math.sin(a * 9 + t * 14 + g)
            return (.047 * q * math.cos(b) * math.cos(a), .047 * q * math.cos(b) * math.sin(a), .050 + .036 * q * math.sin(b))
        habille(objet(tole(1, 1, dome, "mat", (40, 16)), (0, 0, 0), c[0]), veine("mie", (.20, .085, .03), 60, .52, .70, .75, .35))
        for _ in range(15):
            a, b = r.uniform(0, TAU), r.uniform(.15, 1.4)
            boul(.047 * math.cos(b) * math.cos(a), .047 * math.cos(b) * math.sin(a), .050 + .036 * math.sin(b), r.uniform(.005, .008), c[1])


def cookie(r, x, y, z, R=.055, tilt=0.0, c=None):
    c = c or r.choice([(.55, .30, .10), (.62, .38, .15), (.15, .06, .025)])
    with groupe(x, y, z, tilt=tilt, turn=0):
        g = r.uniform(0, 9)
        habille(objet(tole(1, 1, lambda s, t: ((lambda q: (q * math.cos(TAU * s), q * math.sin(TAU * s), R * .24 * math.sin(math.pi * min(t * 1.0, .5) if t < .5 else math.pi * .5) * (1 if t < .5 else 1 + .08 * math.sin(s * 30 + t * 20))))(R * (min(t / .22, 1) * .06 + .94 if t < .5 else 1 - (t - .5) * 2 + .0005) * (1 + .025 * math.sin(TAU * s * 5 + g)))), "mat", (40, 16)), (0, 0, 0), c), veine("mie", (.20, .085, .03), 60, .52, .70, .75, .35))
        for _ in range(11):
            a, q = r.uniform(0, TAU), R * .82 * r.random() ** .5
            boul(q * math.cos(a), q * math.sin(a), R * .25, (R * .13, R * .11, R * .10), (.055, .020, .010) if c[0] > .2 else (.72, .62, .46))


def bagel(r, x, y, z, R=.055, tilt=0.0, c=(.55, .27, .08), glace=None):
    """A ring of bread, or a doughnut if it is iced."""
    with groupe(x, y, z, tilt=tilt):
        g = r.uniform(0, 9)
        f = lambda e, h, a0, a1: (lambda s, t: ((R * .64 + R * .40 * e * math.cos(a0 + (a1 - a0) * t)) * math.cos(TAU * s), (R * .64 + R * .40 * e * math.cos(a0 + (a1 - a0) * t)) * math.sin(TAU * s), R * .36 + h * R * .36 * e * math.sin(a0 + (a1 - a0) * t) * (1 + .04 * math.sin(s * 25 + g))))
        objet(tole(1, 1, f(1, 1, 0, TAU), "laque", (40, 16)), (0, 0, 0), clair(c, r.uniform(.85, 1.15)))
        if glace:
            objet(tole(1, 1, lambda s, t: f(1.07, 1, -.12 + .20 * math.sin(s * TAU * 6 + g), math.pi + .12 - .20 * math.sin(s * TAU * 5 + g))(s, t), "laque", (60, 12)), (0, 0, 0), glace)
        for _ in range(34):
            a, b = r.uniform(0, TAU), r.uniform(.5, 2.6)
            q = R * .64 + R * .43 * math.cos(b)
            boul(q * math.cos(a), q * math.sin(a), R * .36 + R * .40 * math.sin(b), (.0026, .0016, .0016) if not glace else (.0036, .0018, .0018), r.choice([(.78, .70, .50)] if not glace else [(.80, .75, .60), (.75, .20, .25), (.15, .45, .55), (.80, .55, .10)]))


def part(r, x, y, z, c=((.60, .36, .13), (.78, .74, .64)), e=1.0):
    """A slice, its layers to the street."""
    with groupe(x, y, z, e=e):
        for k in range(5):
            bloc(-.050, .050, 0, .09, k * .015, (k + 1) * .015, c[k % 2], "mat", .003)
        bloc(-.052, .052, -.002, .092, .075, .086, c[1], "laque", .005), boul(.0, .03, .094, .011, (.55, .02, .02))


def cake(r, x, y, z, L=.17, c=(.58, .32, .10), glace=None):
    """A loaf, cracked along its back."""
    g = r.uniform(0, 9)
    def fx(s, t):
        a = math.pi * t
        e = min(1, (1 - abs(2 * s - 1) ** 6) ** .5 + .02)
        return ((s - .5) * L, -.042 * math.cos(a) * e, (.050 + .030 * math.sin(a) ** .6 + .006 * math.sin(s * 12 + g) * math.sin(a)) * (e if math.sin(a) > .1 else 1) * min(1, math.sin(a) * 12))
    habille(objet(tole(1, 1, fx, "mat", (30, 20)), (x, y + .045, z), c), veine("mie", (.20, .085, .03), 60, .52, .70, .75, .35))
    if glace:
        objet(tole(1, 1, lambda s, t: ((s - .5) * L * .95, -.036 * math.cos(math.pi * (.10 + .8 * t)), .0865 - .018 * abs(2 * t - 1) ** 2 * (1 + .6 * math.sin(s * 26 + g))), "laque", (50, 10)), (x, y + .045, z), glace)


def etiquette(x, y, z):
    with groupe(x, y, z, tilt=-.15):
        bloc(-.034, .034, 0, .004, 0, .038, (.035, .038, .036), "mat", .002), bloc(-.024, .012, -.001, 0, .022, .027, (.75, .72, .64), "mat", 0), bloc(-.024, .024, -.001, 0, .010, .014, (.72, .48, .18), "mat", 0)


def plateau(x0, x1, y, z, d=.20, c=(.40, .23, .10)):
    bloc(x0, x1, y, y + d, z, z + .012, c, "bois", .004)


def suspendue(x, y, z, c=NOIR_, R=.115, haut=3.2, nu=False):
    """A lamp whose thread is seen, in its shade or bare."""
    tube([(x, y, z + .13), (x, y, haut)], .0045, NOIR_, "mat", 6), rond(x, y, z + .075, [(.018, 0), (.020, .01), (.020, .055), (.010, .070)], LAITON_, "chrome", 20)
    if not nu:
        rond(x, y, z - .01, [(R, 0), (R * 1.01, .004), (R * .90, .045), (R * .55, .085), (R * .24, .105), (R * .22, .115)], c, n=40), rond(x, y, z - .008, [(R * .96, 0), (R * .86, .04)], LAITON_, "chrome", 40)
    b = habille(rond(x, y, z - .085, [(.001, 0), (.020, .005), (.040, .028), (.046, .055), (.040, .085), (.024, .120), (.018, .160)], (1, .42, .10), n=28), matiere("ambre", .08, brille=.55))
    b.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .42
    for e in range(4):
        a = TAU * e / 4 + .4
        tube([(x + .020 * math.cos(a), y - .03 + .010 * math.sin(a), z - .050), (x + .012 * math.cos(a + .6), y - .03 + .010 * math.sin(a), z + .045)], .0034, (1, .55, .18), "lampe" if nu is None else "neon", 6)


# ---- Those who sit, and on what.

def club(x, y, c=CUIR, turn=0.0, w=.90, n=1, h=.86, z=0.0, mat="cuir"):
    """An armchair of the clubs, or a sofa of `n` cushions."""
    with groupe(x, y, z, turn=turn):
        for e in (-1, 1):
            for v in (-.30, .30):
                rond(e * (w / 2 - .09), v, 0, [(.020, 0), (.028, .09)], NOYER, "bois", 16)
        coussin(0, .02, .22, w * .97, .78, .26, clair(c, .85), mat, .26), coussin(0, .33, .54, w * .94, .20, h - .24, c, mat, .34)
        u = (w - .36) / n
        for i in range(n):
            q = -(w - .36) / 2 + (i + .5) * u
            coussin(q, -.06, .405, u * 1.01, .62, .17, clair(c, 1.10), mat, .36), coussin(q, .20, .66, u * .98, .17, h - .44, clair(c, 1.06), mat, .42, -.12)
            boul(q, .105, .69, (.011, .006, .011), clair(c, .55))
        for e in (-1, 1):
            coussin(e * (w / 2 - .10), -.04, .42, .19, .74, .44, c, mat, .34)
            q = objet(tourne([(.001, 0), (.085, .004), (.098, .016), (.100, .05)], ["mat"], 36), (e * (w / 2 - .10), -.385, .575), clair(c, 1.04), tilt=math.pi / 2)
            q.data.materials[0] = matiere("cuir", .38) if mat == "cuir" else M(mat)
            q.rotation_euler = (math.pi / 2, 0, 0)
            q.location.y = -.37
            for k in range(18):
                a = TAU * k / 18
                boul(e * (w / 2 - .10) + .086 * math.cos(a), -.418, .575 + .086 * math.sin(a), .0055, LAITON_, "chrome")


def assis(r, x, y, siege, haut, bas, turn=0.0, **k):
    """Someone who sits: the one of etals_table, let down till the legs that stand go under the floor, and two legs that are bent. Hands count from the seat."""
    d = siege - .90
    k["mains"] = tuple((a, b, c - d, *q) for a, b, c, *q in k["mains"])
    c = k.get("chaussures", (.06, .035, .02))
    with groupe(x, y, 0, turn=turn):
        ici = bpy.context.scene.collection.objects
        n = len(ici)
        personne(r, 0, 0, haut, bas, z=d, **k)
        # (Its own legs would come through the seat.)
        for q in list(ici)[n:]:
            if q.type == "MESH" and max((q.matrix_basis @ v.co).z for v in q.data.vertices) < d + .895:
                bpy.data.objects.remove(q)
        for e in (-1, 1):
            g = e * (.12 + .02 * r.random())
            tube(courbe([(e * .09, .0, siege + .07), (g, -.24, siege + .085), (g * 1.05, -.46, siege + .05), (g * 1.05, -.50, siege - .06), (g * 1.0, -.47, siege * .5), (g, -.48, .09)]), lambda t: .086 - .036 * t, bas, "tissu", 20)
            objet(boite(.095, .27, .026, "mat", .012), (g, -.66, 0), (.60, .58, .53)), objet(boule(.05, "laque"), (g, -.575, .045), c, scale=(.92, 1.62, .86)), objet(boule(.05, "laque"), (g, -.47, .062), c, scale=(.88, 1.2, 1.2))


def portable(x, y, z, turn=0.0, c=(.42, .43, .45), e=1.0, autocollant=True):
    """A laptop, the back of its screen to the street."""
    with groupe(x, y, z, turn=turn, e=e):
        bloc(-.16, .16, 0, .22, 0, .014, c, "metal", .005)
        with groupe(0, 0, .012, tilt=.28):
            bloc(-.16, .16, 0, .008, 0, .21, c, "metal", .004)
            if autocollant:
                image(2, -.13, -.003, .09, .055, .055, penche=.2, ep=.001), image(59, .04, -.003, .12, .06, .06, penche=-.15, ep=.001), image(61, -.035, -.003, .03, .06, .06, penche=.05, ep=.001)
        bloc(-.145, .145, .012, .016, .02, .20, (.62, .74, .90), "lampe", 0)


def table_basse(x, y, h=.40, R=.30, c=CHENE):
    rond(x, y, h - .035, [(R, 0), (R * 1.01, .010), (R, .034), (.001, .035)], c, "bois", 52)
    for k in range(3):
        a = TAU * k / 3 + .5
        tube([(x + R * .45 * math.cos(a), y + R * .45 * math.sin(a), h - .035), (x + R * .95 * math.cos(a), y + R * .95 * math.sin(a), 0)], .013, NOIR_, "metal", 12)


def dessus(k, x, y, z, R=.045, tilt=.9, c=(.76, .73, .66)):
    """A cup that leans so that its milk is seen."""
    with groupe(x, y, z, tilt=tilt):
        rond(0, 0, 0, [(R * .5, 0), (R * .62, R * .1), (R, R * .9), (R, R * 1.1), (R * .92, R * 1.1), (R * .90, R)], c, n=36)
        me = maille([(R * .91 * math.cos(TAU * i / 32), R * .91 * math.sin(TAU * i / 32), R * 1.02) for i in range(32)], [tuple(range(32))], ["mat"])
        for i, l in enumerate(me.loops):
            p = me.vertices[l.vertex_index].co
            me.uv_layers[0].data[i].uv = ((p.x / R / 1.9 + .5) / 8, (p.y / R / 1.9 + .5) / 8)
        me.materials[0] = papier(0.0, rough=.25)
        objet(me, (0, 0, 0), BLANC, k), tube(courbe([(R * .98, 0, R * .9), (R * 1.55, 0, R * .8), (R * 1.45, 0, R * .3), (R * .75, 0, R * .3)], 6), R * .10, c)


# ---------------------------------------------------------------- the coffee shop

def coffee(r, plan):
    if plan == "fond":
        mur(SAPIN), lames(0, 4, 2.18, 3.2, .125, SAPIN, r, 1.42, "laque")
        # Behind the bar: glazed tiles set upright, oak below and above.
        carreaux(0, 2.72, .96, 2.18, .068, .1525, lambda i, j: clair((.70, .67, .58), r.uniform(.82, 1.08)))
        lames(0, 2.72, .06, .90, .09, CHENE, r, 1.12), bloc(0, 2.72, 1.0, 1.42, .90, .955, (.045, .046, .048), "laque", .008), bloc(0, 2.72, 1.06, 1.12, 0, .06, NOIR_), bloc(0, 2.74, 1.28, 1.42, 2.17, 2.21, CHENE, "bois", .006)
        for k in range(3):
            # Slates in oak, a small lamp of black iron over each.
            x = .03 + k * .895
            bloc(x, x + .86, 1.33, 1.38, 2.27, 2.93, CHENE, "bois", .010), grande(f"menu{(0, 1, 3)[k]}.png", x + .035, x + .825, 1.322, 2.305, 2.895, .75)
            for e in (.22, .64):
                tube(courbe([(x + e, 1.38, 3.08), (x + e, 1.24, 3.12), (x + e, 1.14, 3.05)]), .008, NOIR_, "metal"), rond(x + e, 1.13, 2.985, [(.062, 0), (.058, .02), (.026, .055), (.018, .075)], NOIR_, n=30), rond(x + e, 1.13, 2.982, [(.050, 0), (.050, .006)], (1, .74, .42), "neon", 24)
        # Shelves: syrups, cups, mugs that hang, bags, beans.
        for z, x0, x1 in ((1.78, .06, 1.72), (1.42, .06, 1.72)):
            bloc(x0, x1, 1.14, 1.40, z - .032, z, CHENE, "bois", .006), bloc(x0 + .03, x1 - .03, 1.17, 1.185, z - .043, z - .033, (1, .62, .28), "neon", 0)
            for x in (x0 + .12, (x0 + x1) / 2, x1 - .12):
                tube([(x, 1.39, z - .14), (x, 1.17, z - .035)], .007, LAITON_, "chrome")
        COUL = [(.42, .13, .03), (.62, .36, .08), (.36, .03, .04), (.10, .035, .015), (.60, .50, .28), (.05, .18, .09), (.55, .20, .22), (.30, .16, .05)]
        for i in range(17):
            sirop(.14 + i * .092, 1.27, 1.78, COUL[(i // 2) % 8])
        for i in range(8):
            for j in range(2):
                pile(.12 + i * .096, 1.22 + j * .10, 1.42, 4 + (i * 3 + j) % 3)
        for i in range(5):
            sac((0, 1, 2, 4, 5)[i], .98 + i * .155, 1.28, 1.42, .14, .235)
        tube([(.08, 1.20, 1.335), (1.70, 1.20, 1.335)], .007, LAITON_, "chrome")
        for i in range(12):
            x = .16 + i * .135
            tube(courbe([(x, 1.20, 1.342), (x, 1.185, 1.325), (x, 1.20, 1.305), (x, 1.215, 1.315)], 4), .0035, LAITON_, "chrome", 6)
            with groupe(x, 1.20, 1.305, roll=0):
                mug(-.050, 0, -.088, ((.72, .69, .60), clair(SAPIN, 1.8), (.55, .20, .06), (.05, .05, .055))[i % 4])
        # On the board: grinders, jugs of steel, jars, filters, a tap.
        for i, c in enumerate((NOIR_, SAPIN, (.55, .17, .06))):
            moulin(.14 + i * .20, 1.10, .955, c, .62)
        for i in range(4):
            x, e = .76 + i * .105, 1.1 - .12 * i
            rond(x, 1.14, .955, [(.040 * e, 0), (.042 * e, .01), (.034 * e, .085 * e), (.036 * e, .11 * e)], INOX, "chrome", 28), tube(courbe([(x + .036 * e, 1.14, .955 + .095 * e), (x + .068 * e, 1.14, .955 + .085 * e), (x + .045 * e, 1.14, .955 + .025 * e)]), .005, INOX, "chrome")
        for i in range(4):
            bocal_grains(1.24 + i * .135, 1.16, .955, .055, .20, 40 + i % 3)
        # The brewer, its two jugs; more shelves on the right with jars of sweet things.
        bloc(1.80, 2.18, 1.08, 1.36, .955, 1.00, INOX, "chrome", .010), bloc(1.80, 2.18, 1.24, 1.36, 1.0, 1.36, NOIR_, "laque", .015), bloc(1.79, 2.19, 1.05, 1.36, 1.32, 1.46, INOX, "chrome", .018)
        for i in range(2):
            x = 1.90 + i * .18
            rond(x, 1.14, 1.0, [(.058, 0), (.070, .02), (.068, .10), (.046, .16), (.048, .175)], (.075, .028, .010), n=32), rond(x, 1.14, 1.16, [(.050, 0), (.052, .02), (.03, .03)], NOIR_, n=28), rond(x, 1.13, 1.255, [(.030, 0), (.066, .06)], NOIR_, n=28), tube(courbe([(x - .02, 1.075, 1.16), (x - .01, 1.02, 1.13), (x - .005, 1.04, 1.04), (x, 1.075, 1.03)]), .009, NOIR_), bloc(x - .03, x + .03, 1.044, 1.05, 1.375, 1.405, (1, .45, .12), "lampe", .002)
        for z in (1.52, 1.86):
            bloc(1.80, 2.66, 1.16, 1.40, z - .03, z, CHENE, "bois", .006), bloc(1.83, 2.63, 1.18, 1.195, z - .041, z - .031, (1, .62, .28), "neon", 0)
        for i in range(6):
            bocal_grains(1.88 + i * .140, 1.27, 1.86, .058, .17, (41, 42, 40, 41, 43, 42)[i], CHENE)
        for i in range(5):
            sac((6, 3, 7, 1, 0)[i], 1.90 + i * .165, 1.27, 1.52, .15, .24)
        for i in range(7):
            pile(2.27 + i % 4 * .105, 1.10 + i // 4 * .11, .955, 7 + (i * 5) % 4)
        for k in range(5):
            x = .03 + k * .54
            if k % 2 == 0:
                bloc(x + .02, x + .50, 1.085, 1.10, .12, .84, clair(CHENE, .92), "bois", .008), tube([(x + .16, 1.07, .74), (x + .36, 1.07, .74)], .007, NOIR_, "metal")
                continue
            # (Two of them open: cups in reserve, milk, bags.)
            bloc(x + .02, x + .50, 1.09, 1.10, .12, .84, (.05, .03, .018), "mat", 0)
            for z in (.12, .48):
                bloc(x + .02, x + .50, .98, 1.10, z - .015, z + .008, CHENE, "bois", .004), bloc(x + .04, x + .48, 1.075, 1.085, z + .335, z + .343, (1, .66, .34), "neon", 0)
            for e in (.02, .488):
                bloc(x + e, x + e + .012, .98, 1.10, .12, .84, CHENE, "bois", .003)
            for q in range(4):
                sac((k + q * 3) % 8, x + .09 + q * .113, 1.06, .488, .105, .20), pile(x + .09 + q * .113, 1.04, .128, 9 + (q * 3 + k) % 4, 1.05, ((.76, .73, .66), KRAFT)[(q + k) % 2])
        # The other end: the painted wall in its frame of oak over a bench, small frames, a lamp of brass.
        lames(2.76, 4, .0, 1.02, .10, CHENE, r, 1.40), bloc(2.74, 4, 1.28, 1.42, 1.02, 1.055, CHENE, "bois", .006), bloc(2.70, 2.76, 1.22, 1.42, 0, 3.2, CHENE, "bois", .010)
        bloc(2.80, 3.98, 1.37, 1.41, 1.10, 2.98, CHENE, "bois", .012), grande("fresque.png", 2.84, 3.94, 1.362, 1.14, 2.94)
        for x in (3.10, 3.68):
            tube(courbe([(x, 1.40, 3.06), (x, 1.26, 3.13), (x, 1.12, 3.07)]), .009, LAITON_, "chrome"), rond(x, 1.11, 3.00, [(.075, 0), (.070, .02), (.03, .06), (.018, .08)], LAITON_, "chrome", 32), rond(x, 1.11, 2.997, [(.062, 0), (.062, .006)], (1, .76, .46), "neon", 28)
        capiton(2.80, 3.98, 1.26, .50, .98, CUIR, 6, 2, .035), bloc(2.80, 3.98, 1.26, 1.38, .48, .99, CUIR, "laque", .02), bloc(2.80, 3.98, 1.0, 1.32, .34, .50, CUIR, "laque", .05), bloc(2.82, 3.96, 1.04, 1.36, .06, .34, CHENE, "bois", .006)
        for i, c in enumerate(((.05, .15, .10), (.62, .52, .36), (.52, .20, .05))):
            coussin(2.98 + i * .36, 1.12, .66, .30, .12, .28, c, "tissu", .55, -.18)
        for i in range(4):
            gobelet(3.42 + i * .12, 1.33, 1.055)
        for i in range(5):
            bloc(3.10 + .01 * (i % 2), 3.30 + .012 * (i % 3), 1.30, 1.40, 1.055 + i * .022, 1.076 + i * .022, clair(VIVES[(i * 3) % 8], .8), "mat", .003)
    elif plan == "milieu":
        lueur(.65, -.4, 1.5, (1, .84, .62), 9, .2), lueur(2.0, -.4, 1.6, (1, .84, .62), 9, .2), lueur(3.3, -.5, 1.5, (1, .80, .56), 9, .2)
        # The bar: ribs of oak, a slab of black stone, a rail of brass.
        bloc(1.10, 2.44, .50, 1.0, 0, .90, clair(CHENE, .7), "bois", .006), bloc(0, 2.46, .46, 1.02, 0, .09, NOIR_, "laque", .006)
        for i in range(40):
            x = 1.12 + i * .0332
            rond(x + .014, .50, .10, [(.013, 0), (.013, .76)], clair(CHENE, r.uniform(.88, 1.12)), "bois", 12)
        bloc(1.08, 2.50, .42, 1.04, .885, .935, (.040, .041, .043), "laque", .010), bloc(1.10, 2.48, .425, .435, .872, .884, LAITON_, "chrome", .002)
        # In light on the bar: a cup, its steam, a few words.
        X, Z = 1.47, .55
        lettres("d'abord,", 2.02, .468, .62, .165, (1, .22, .03), "neon", "georgiaz", .0050), lettres("un café", 2.02, .468, .42, .165, (1, .22, .03), "neon", "georgiaz", .0050)
        for q, R_, c in (([(-.085, .07), (.085, .07), (.060, -.12), (-.060, -.12), (-.085, .07)], .0065, (1, .15, .02)), ([(-.098, .09), (.098, .09)], .0075, (1, .15, .02)), ([(-.074, 0), (.074, 0)], .0055, (.03, .55, .22)), ([(-.066, -.06), (.066, -.06)], .0055, (.03, .55, .22))):
            tube([(X + u, .468, Z + v) for u, v in q], R_, c, "neon")
        for e in (-1, 0, 1):
            tube(courbe([(X + e * .045, .468, Z + .12), (X + e * .045 + .016, .468, Z + .16), (X + e * .045 - .010, .468, Z + .20), (X + e * .045 + .010, .468, Z + .24)]), .005, (1, .62, .34), "neon")
        # The case: glass, oak, three boards of cakes.
        bloc(.02, 1.08, .44, .98, .09, .22, SAPIN, "laque", .010), bloc(.02, 1.08, .92, .98, .22, 1.22, clair(CHENE, .8), "bois", .004), bloc(0, 1.10, .42, 1.0, 1.215, 1.255, CHENE, "bois", .010), lettres("fait ce matin", .55, .436, .155, .075, LAITON_, "chrome", "georgiaz", 0, .003)
        for x in (.02, 1.055):
            bloc(x, x + .025, .44, .47, .22, 1.22, NOIR_, "metal", .003)
        for j, z in enumerate((.24, .565, .885)):
            bloc(.04, 1.06, .50, .92, z - .012, z, (.60, .62, .60), "laque", .003), bloc(.05, 1.05, .52, .53, z + (.31 if j < 2 else .315), z + (.318 if j < 2 else .325), (1, .72, .42), "neon", 0)
            for i in range(3):
                x = .065 + i * .335
                plateau(x, x + .315, .56, z, .26, NOYER if (i + j) % 2 else (.66, .62, .52))
                q = j * 3 + i
                for v in range(2):
                    for u in range(3):
                        a, y, h = x + .055 + u * .102, .60 + v * .11, z + .012 + v * .035
                        if q in (0, 5):
                            cookie(r, a, y + .02, h + .042, .047, 1.05, (.55, .30, .10) if q else (.15, .06, .025))
                        elif q in (1, 6):
                            muffin(r, a, y, h, 1.12, ((.48, .24, .08), (.03, .04, .16)) if q == 1 else ((.12, .045, .02), (.62, .50, .34)))
                        elif q == 2:
                            bagel(r, a, y + .02, h + .040, .050, 1.05)
                        elif q == 3:
                            part(r, a, y, h, r.choice([((.60, .36, .13), (.78, .74, .64)), ((.13, .045, .02), (.72, .60, .42)), ((.42, .03, .03), (.80, .76, .68))]), .92)
                        elif q == 4:
                            bagel(r, a, y + .02, h + .040, .050, 1.05, (.58, .32, .12), ((.72, .26, .32), (.09, .03, .015), (.78, .74, .66))[u])
                        elif q == 7:
                            croissant(r, a, y, h, .046)
                        elif u == 0:
                            cake(r, x + .16, y - .02, h, .25, (.58, .32, .10) if v else (.52, .26, .08), (.80, .77, .70) if v == 0 else None)
                etiquette(x + .16, .535, z + .002)
        habille(bloc(.045, 1.055, .445, .452, .22, 1.215, BLANC, "laque", 0), cristal())
        for z in (.50, .82, 1.15):
            for x in (.25, .55, .85):
                lueur(x, .49, z, (1, .80, .56), .9, .03)
        # On the case: a bell with its cake, a jar of biscuits, straws; at the till: a tablet, a card reader.
        presentoir(r, .22, .66, 1.255, "gateau", .125, .07), bocal_grains(1.03, .62, 1.255, .055, .15, 41, CHENE)
        for i in range(5):
            cookie(r, .62 + (i % 2) * .012, .62, 1.262 + i * .015, .055)
        gobelet(.42, .84, 1.27, 1.05), rond(.80, .60, 1.255, [(.030, 0), (.034, .09)], NOIR_, n=24)
        for i in range(12):
            tube([(.80 + r.uniform(-.018, .018), .60, 1.28), (.80 + r.uniform(-.045, .045), .60 + r.uniform(-.02, .02), 1.44)], .0032, ((.72, .69, .60), SAPIN, (.60, .25, .08))[i % 3], "mat", 6)
        pile(.91, .66, 1.255, 6)
        bloc(1.18, 1.30, .56, .66, .935, .95, INOX, "chrome", .004), tube([(1.24, .62, .95), (1.24, .62, 1.06)], .009, INOX, "chrome")
        with groupe(1.24, .58, 1.03, tilt=.22):
            bloc(-.12, .12, 0, .012, 0, .17, NOIR_, "laque", .006), image(56, -.105, -.003, .012, .21, .146, .6)
        machine(1.93, .52, .935, .90)
        for i in range(3):
            gobelet(1.38 + (i % 2) * .05, .52 + i * .05, .935, 1.05)
        # Those who make it.
        personne(r, 1.33, 1.16, (.70, .67, .60), tablier=(.022, .080, .054), chignon=True, poil=(.16, .055, .02), peau=(.58, .37, .27), mains=((-.22, -.30, 1.06), (.20, -.34, 1.16)), manches=.7)
        gobelet(1.52, .80, 1.10, 1.05)
        personne(r, .66, 1.20, (.045, .048, .052), tablier=(.30, .15, .06), coiffe="bonnet", couvre=(.03, .11, .075), barbe=True, poil=(.05, .025, .012), peau=(.36, .20, .13), mains=((-.24, -.26, 1.33), (.22, -.30, 1.30)), manches=.6, lunettes=True)
        # The corner where one stays: a sofa of leather, low tables, someone at work, someone with a book.
        club(3.30, .84, w=1.36, n=2, h=.86)
        assis(r, 3.02, .72, .48, (.42, .20, .055), (.05, .065, .11), col="roule", longs=True, chignon=False, poil=(.05, .022, .012), peau=(.60, .39, .28), mains=((-.15, -.36, .69), (.15, -.36, .69)), manches=.95, lunettes=True)
        portable(3.02, .27, .60, 0, e=.92)
        assis(r, 3.60, .74, .48, (.62, .58, .50), (.13, .10, .07), veste=(.030, .085, .070), long=.98, barbe=True, poil=(.10, .042, .016), peau=(.52, .32, .22), mains=((-.16, -.32, .74), (.17, -.30, .93)), manches=.95, chaussures=(.55, .53, .48))
        gobelet(3.785, .40, .90, 1.05)
        with groupe(3.44, .36, .70, tilt=.35):
            bloc(-.085, 0, 0, .012, 0, .13, (.72, .68, .56), "mat", .003), bloc(0, .085, 0, .012, 0, .13, (.72, .68, .56), "mat", .003), image(19, -.088, -.006, -.004, .086, .138), image(23, .002, -.006, -.004, .086, .138)
        table_basse(2.86, .20, .34, .20), table_basse(3.42, .14, .27, .25, NOYER)
        dessus(48, 2.80, .10, .355, .050, .95), cookie(r, 2.94, .10, .375, .042, 1.0), rond(2.94, .12, .342, [(.03, 0), (.062, .006), (.001, .006)], (.74, .71, .64), n=30)
        gobelet(3.30, .10, .27, 1.0), muffin(r, 3.44, .08, .278, 1.0), rond(3.44, .08, .270, [(.03, 0), (.060, .006), (.001, .006)], (.05, .15, .11), n=30), bloc(3.52, 3.66, .06, .16, .27, .284, (.05, .11, .16), "mat", .003), bloc(3.53, 3.65, .06, .15, .284, .296, (.55, .16, .05), "mat", .003)
        # A lamp that stands behind the sofa.
        tube([(3.92, 1.05, 0), (3.92, 1.05, 1.52)], .012, LAITON_, "chrome"), rond(3.90, 1.05, 1.50, [(.155, 0), (.156, .004), (.105, .22), (.104, .224)], (.95, .66, .36), "lampe", 44), lueur(3.90, .80, 1.40, (1, .68, .36), 4, .1)
    else:
        # Boards of oak in the window; on the left what is drunk, on the right what is eaten and read.
        for x0 in (.04, 2.68):
            bloc(x0, x0 + 1.28, .06, .56, .44, .495, CHENE, "bois", .010), bloc(x0, x0 + 1.28, .05, .06, .455, .463, LAITON_, "chrome", .002)
        bloc(.08, .62, .32, .52, .495, .68, SAPIN, "laque", .010), bloc(.08, .40, .40, .53, .68, .86, SAPIN, "laque", .010)
        for i in range(4):
            sac((0, 1, 2, 7)[i], .16 + i * .130, .40, .68 if i > 1 else .86, .125, .215)
        for i in range(5):
            gobelet(.13 + i * .100, .22, .495, 1.12, (KRAFT, clair(SAPIN, 1.6), (.52, .16, .05))[i % 3], (NOIR_, (.74, .71, .64))[i % 2])
        lettres("en grains", .215, .398, .765, .052, LAITON_, "chrome", "georgiaz", 0, .003)
        moulin(.76, .28, .495, (.55, .17, .06), .92)
        for i, (n, c) in enumerate(((9, (.76, .73, .66)), (12, clair(SAPIN, 1.7)), (7, KRAFT))):
            pile(.93 + i * .115, .34 - .05 * (i % 2), .495, n, 1.1, c)
        dessus(49, 1.20, .13, .515, .055, .95), dessus(48, 1.04, .13, .515, .055, .95, (.05, .16, .11))
        presentoir(r, 2.90, .30, .495, "gateau", .165, .13)
        for i in range(3):
            muffin(r, 3.14 + i * .105, .22, .56, 1.25)
        plateau(3.08, 3.42, .12, .548, .24, NOYER), rond(3.25, .24, .495, [(.09, 0), (.02, .015), (.02, .055)], NOIR_, n=24)
        rond(3.25, .40, .495, [(.10, 0), (.10, .20), (.001, .20)], CHENE, "bois", 40)
        for i in range(4):
            bagel(r, 3.17 + i * .052, .36, .76 + .010 * (i % 2), .062, 1.25, (.58, .32, .12), ((.72, .26, .32), None, (.09, .03, .015), (.78, .74, .66))[i])
        for i in range(6):
            cookie(r, 3.52 + .008 * (i % 2), .20, .500 + i * .017, .062)
        for i in range(4):
            bloc(3.62 + .01 * (i % 2), 3.92 - .012 * (i % 3), .26, .46, .495 + i * .034, .527 + i * .034, ((.05, .15, .11), (.62, .50, .32), (.50, .15, .05), (.06, .09, .15))[i], "mat", .004)
        gobelet(3.77, .34, .631, 1.35)
        # In light: a cup, its steam, a few words; lamps whose thread is seen.
        # (Nothing before the slates of the wall, which are read.)
        for x, z, c in ((2.92, 2.44, NOIR_), (3.22, 2.70, LAITON_), (3.54, 2.44, clair(SAPIN, 1.6)), (3.86, 2.62, NOIR_)):
            suspendue(x, .34, z, c)
        T_vitrine(9, 1.2)


def T_vitrine(e, z):
    """Small lamps on this side of the glass, for what is low."""
    for x in (.35, 1.05, 2.95, 3.65):
        lueur(x, -.35, z, (1, .86, .68), e, .15)


# ---------------------------------------------------------------- the café where one reads

RELIURES = [(.20, .035, .025), (.035, .075, .14), (.045, .11, .07), (.30, .15, .05), (.50, .40, .24), (.10, .045, .025), (.33, .20, .05), (.12, .03, .07), (.60, .54, .42), (.03, .035, .045), (.42, .10, .04), (.07, .15, .16)]


def livres(r, x0, x1, y, z, haut, plein=.96):
    """A shelf of books: runs of them upright, some that lean, some laid down, a few with their face to the street."""
    x = x0
    while x < x1 - .03:
        g = r.random()
        if g < .07 and x < x1 - .20:
            h, zz = .15, z
            for i in range(r.randint(3, 5)):
                e = r.uniform(.022, .040)
                if zz + e > z + haut - .03:
                    break
                w = r.uniform(.13, .17)
                bloc(x, x + w, y + r.uniform(0, .02), y + .16, zz, zz + e, r.choice(RELIURES), "mat", .003), bloc(x + .02, x + .026, y - .001, y + .01, zz + .002, zz + e - .002, LAITON_, "metal", 0)
                zz += e
            x += .185
        elif g < .13 and x < x1 - .19:
            image(r.randrange(16, 32), x, y - .01, z, .155, min(.225, haut - .03), tilt=-.10, ep=.02)
            x += .170
        elif g < .16:
            x += r.uniform(.03, .07)
        else:
            serie = r.random() < .30
            c, h0, e0 = r.choice(RELIURES), r.uniform(.70, .93) * haut, r.uniform(.020, .036)
            for i in range(r.randint(4, 8) if serie else r.randint(2, 5)):
                e = e0 if serie else r.uniform(.014, .042)
                h = h0 if serie else min(r.uniform(.62, .95) * haut, .29)
                if x + e > x1 - .003:
                    x = x1
                    break
                k = c if serie else r.choice(RELIURES)
                k = clair(k, r.uniform(.8, 1.2))
                yy = y + r.uniform(0, .018)
                penche = 0
                ob = objet(boite(e * .95, .15, h, "mat", .003), (x + e / 2, yy, z), k)
                d = LAITON_ if sum(k) < .75 else (.10, .05, .03)
                for q in r.choice(((.12, .80), (.18, .22, .78), (.70, .86), (.5,))):
                    bloc(x + e * .06, x + e * .90, yy - .0012, yy + .002, z + h * q, z + h * q + .005, d, "metal" if d == LAITON_ else "mat", 0)
                if e > .022:
                    bloc(x + e * .2, x + e * .76, yy - .0012, yy + .002, z + h * .56, z + h * .68, d if r.random() < .5 else (.66, .60, .46), "mat", 0)
                x += e


def theiere(x, y, z, c, e=1.0, cote=1, d=LAITON_):
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.045, 0), (.050, .006), (.078, .040), (.084, .068), (.074, .100), (.045, .122), (.042, .126)], c, n=40), rond(0, 0, .122, [(.046, 0), (.044, .010), (.020, .024), (.001, .028)], c, n=32), boul(0, 0, .160, .012, d, "chrome"), rond(0, 0, .064, [(.0845, 0), (.0845, .006)], d, "chrome", 40)
        tube(courbe([(cote * .070, 0, .045), (cote * .115, 0, .060), (cote * .122, 0, .100), (cote * .148, 0, .125)]), lambda t: .018 - .010 * t, c, "laque", 14), tube(courbe([(-cote * .068, 0, .105), (-cote * .125, 0, .112), (-cote * .128, 0, .055), (-cote * .076, 0, .040)]), .0075, c, "laque", 12)


def chat(r, x, y, z, e=1.0, c=(.42, .18, .05), raie=(.20, .07, .02), turn=0.0):
    """A cat asleep, rolled up, its head on its paws."""
    with groupe(x, y, z, e=e, turn=turn):
        poil = lambda m: habille(m, veine("pelage" + str(raie), raie, 7, .50, .62, .95, .25, (3.2, .6, .6)))
        poil(boul(.02, .06, .085, (.175, .13, .088), c, "tissu")), poil(boul(.115, .03, .080, (.085, .10, .080), c, "tissu"))
        tube(courbe([(.17, .02, .05), (.20, -.06, .035), (.10, -.115, .030), (-.03, -.12, .030), (-.12, -.10, .036)]), lambda t: .027 - .010 * t, clair(c, .8), "tissu", 16)
        # The head, low, to the left.
        poil(boul(-.125, -.030, .078, (.066, .058, .056), c, "tissu")), boul(-.135, -.080, .062, (.030, .022, .020), (.74, .66, .54), "tissu"), boul(-.135, -.101, .070, (.007, .005, .005), (.50, .18, .16))
        for s in (-1, 1):
            prisme([(-.125 + s * .045 - .024, .108), (-.125 + s * .045 + .024, .108), (-.125 + s * .056, .163)], -.045, -.028, c, "tissu", .005), prisme([(-.125 + s * .045 - .013, .113), (-.125 + s * .045 + .013, .113), (-.125 + s * .053, .148)], -.0475, -.043, (.55, .28, .22), "tissu", .002)
            tube([(-.130 + s * (.016 + .024 * q / 6), -.086 + .004 * q / 6, .084 - .007 * math.sin(math.pi * q / 6)) for q in range(7)], .0026, (.06, .025, .012), "mat", 6)
            for q in range(3):
                tube([(-.135 + s * .022, -.098, .064 - .004 * q), (-.135 + s * .085, -.100, .072 - .014 * q)], .0011, (.78, .74, .66), "mat", 4)
        for s in (-.04, .015):
            boul(-.12 + s, -.095, .022, (.032, .028, .020), (.74, .66, .54), "tissu")
        for k in range(3):
            tube([(-.145 + k * .02, -.050 - .012, .128), (-.145 + k * .02, -.072, .112)], .0035, raie, "tissu", 6)


def liseuse(x, y, z0, z, c=(.05, .13, .09), cote=-1):
    """A lamp of brass that leans over the reader."""
    rond(x, y, z0, [(.13, 0), (.13, .015), (.03, .03), (.012, .05)], LAITON_, "chrome", 40), tube(courbe([(x, y, z0 + .04), (x, y, z - .15), (x + cote * .05, y, z + .05), (x + cote * .20, y - .04, z + .05), (x + cote * .24, y - .05, z - .02)]), .010, LAITON_, "chrome")
    rond(x + cote * .24, y - .05, z - .13, [(.105, 0), (.107, .004), (.085, .06), (.035, .10), (.016, .12)], c, n=40), rond(x + cote * .24, y - .05, z - .135, [(.090, 0), (.090, .008)], (1, .74, .40), "neon", 32), lueur(x + cote * .24, y - .12, z - .22, (1, .72, .42), 3, .05)


def ouvert(x, y, z, w=.17, h=.13, tilt=.5, c=(.20, .035, .025)):
    """An open book, its pages to the street."""
    with groupe(x, y, z, tilt=tilt):
        bloc(-w - .006, w + .006, .010, .016, -.006, h + .006, c, "mat", .003)
        for e in (-1, 1):
            objet(tole(1, 1, lambda s, t: (e * w * s, -.016 * math.sin(math.pi * min(s * 1.25, 1)) + .008 * s, h * t), "mat", (16, 2)), (0, 0, 0), (.76, .70, .56))
            for k in range(8):
                bloc(e * w * .16 if e > 0 else -w * .88, w * .88 if e > 0 else -w * .16, -.0135, -.012, h * (.88 - k * .10), h * (.88 - k * .10) + .0035, (.16, .13, .10), "mat", 0)


def cafelivres(r, plan):
    BOIS_ = (.13, .052, .024)
    if plan == "fond":
        mur((.05, .022, .012))
        for i in range(4):
            c = clair(BOIS_, 1.1)
            bloc(i, i + 1, 1.36, 1.40, 0, 3.0, clair(BOIS_, .55), "bois", 0)
            Z = [.10, .46, .80, 1.12, 1.44, 1.76, 2.08, 2.40, 2.70]
            for j, z in enumerate(Z):
                if (i, j) == (2, 4):
                    continue
                bloc(i + .03, i + .97, 1.04, 1.38, z - .028, z, c, "bois", .005)
                if 1 <= j:
                    bloc(i + .06, i + .94, 1.045, 1.055, z - .039, z - .029, (1, .58, .24), "neon", 0)
                if j == len(Z) - 1:
                    break
                h = Z[j + 1] - z - .045
                if i == 2 and j in (3, 4):
                    continue
                if (i, j) == (1, 3):
                    for q in range(4):
                        theiere(1.17 + q * .225, 1.20, z, ((.05, .16, .17), (.60, .53, .40), (.40, .05, .03), (.03, .06, .13))[q], 1.0, 1 if q % 2 else -1)
                elif (i, j) == (3, 5):
                    for q in range(6):
                        rond(3.13 + q * .148, 1.18, z, [(.050, 0), (.054, .006), (.054, .17), (.050, .176)], ((.05, .13, .09), (.40, .05, .03), (.62, .42, .10), (.03, .06, .13), (.60, .53, .40), (.20, .07, .03))[q], "metal", 32), rond(3.13 + q * .148, 1.18, z + .176, [(.052, 0), (.050, .02), (.012, .026), (.010, .036), (.001, .038)], LAITON_, "chrome", 28), enroule(21 + q, 3.13 + q * .148, 1.18, z + .045, .0550, .09, 225, 315)
                elif (i, j) == (0, 6):
                    livres(r, i + .035, i + .52, 1.10, z, h), boul(i + .74, 1.20, z + .15, .105, (.10, .25, .32)), rond(i + .74, 1.20, z, [(.06, 0), (.05, .02), (.012, .035), (.012, .05)], NOYER, "bois", 28), tube(cercle(i + .74, 1.20, z + .15, .116, -80, 100, 24), .006, LAITON_, "chrome")
                    for q in range(6):
                        a, b = r.uniform(-.8, .8), r.uniform(-1, 1)
                        boul(i + .74 + .1 * math.sin(a) * math.cos(b), 1.20 - .098 * math.cos(a) * math.cos(b), z + .15 + .1 * math.sin(b), (.035, .012, .024), (.42, .30, .10), "mat")
                else:
                    livres(r, i + .035, i + .965, 1.10, z, h)
            bloc(i + .02, i + .98, 1.02, 1.06, 0, .10, c, "bois", .005)
        # A niche in the third case: a picture, a clock.
        bloc(2.03, 2.97, 1.34, 1.36, 1.12, 1.72, (.045, .10, .085), "laque", 0), bloc(2.10, 2.50, 1.31, 1.335, 1.19, 1.66, LAITON_, "chrome", .006), image(54, 2.12, 1.30, 1.21, .36, .43), horloge(2.74, 1.32, 1.45, .15, LAITON_, None, (4, 38))
        for x in (0, 1, 2, 3, 4):
            a, b = max(x - .035, 0), min(x + .035, 4)
            bloc(a, b, 1.0, 1.40, 0, 2.74, clair(BOIS_, 1.35), "bois", .006)
            for e in (-.013, .013):
                if 0 < x < 4:
                    bloc(x + e - .004, x + e + .004, .994, 1.002, .18, 2.62, clair(BOIS_, .8), "bois", .002)
            if 0 < x < 4:
                tube(courbe([(x, 1.0, 2.58), (x, .92, 2.60), (x, .88, 2.54)]), .008, LAITON_, "chrome"), rond(x, .88, 2.42, [(.060, 0), (.061, .003), (.050, .06), (.020, .10), (.014, .12)], (.045, .13, .09), n=32), rond(x, .88, 2.418, [(.052, 0), (.052, .006)], (1, .72, .40), "neon", 28)
        for z, d, h in ((2.74, .05, .05), (2.79, .08, .10), (2.89, .12, .04)):
            bloc(0, 4, 1.02 - d, 1.42, z, z + h, clair(BOIS_, 1.25), "bois", .008)
        for i in range(16):
            x = .125 + i * .25
            bloc(x - .10, x + .10, .930, .942, 2.812, 2.868, clair(BOIS_, .8), "bois", .006), rond(x, .932, 2.84, [(.020, 0), (.018, .006), (.001, .009)], LAITON_, "chrome", 20, math.pi / 2)
        for i in range(9):
            livres(r, .05 + i * .44, .43 + i * .44, 1.10, 2.93, .25) if i % 3 != 2 else [bloc(.10 + i * .44, .42 + i * .44, 1.0, 1.3, 2.93, 3.10, (.30, .17, .08), "bois", .008), bloc(.20 + i * .44, .32 + i * .44, .994, 1.0, 2.98, 3.03, (.62, .56, .42), "mat", 0)]
        # The ladder on its rail.
        tube([(0, .90, 2.70), (4, .90, 2.70)], .012, LAITON_, "chrome")
        for x in (1.36, 1.72):
            tube([(x - .0, .72, .02), (x, .88, 2.74)], .019, clair(CHENE, .72), "bois", 14), rond(x, .885, 2.70, [(.030, 0), (.030, .02), (.001, .02)], LAITON_, "chrome", 24, math.pi / 2), rond(x, .71, .035, [(.034, 0), (.034, .02), (.001, .02)], NOIR_, "metal", 24, math.pi / 2)
        for k in range(8):
            z = .28 + k * .30
            bloc(1.35, 1.73, .73 + .16 * z / 2.74, .79 + .16 * z / 2.74, z, z + .024, clair(CHENE, .8), "bois", .005)
    elif plan == "milieu":
        VELOURS, BLEU = (.055, .16, .12), (.045, .085, .17)
        lueur(1.0, -.4, 1.5, (1, .80, .56), 9, .2), lueur(3.2, -.4, 1.5, (1, .80, .56), 9, .2)
        # A rug under all of it, its fringe.
        bloc(.35, 2.55, .02, 1.3, 0, .012, (.26, .045, .035), "tissu", 0), bloc(.38, 2.52, .018, .02, .002, .010, (.62, .44, .16), "tissu", 0)
        # Two armchairs of velvet: one reads, the cat has the other.
        club(.72, .78, VELOURS, .22, .92, 1, 1.02, mat="tissu"), club(2.10, .82, (.36, .085, .045), -.22, .92, 1, 1.02, mat="tissu")
        assis(r, .74, .66, .48, (.60, .52, .38), (.045, .055, .09), turn=.18, col="roule", chignon=True, lunettes=True, poil=(.30, .28, .26), peau=(.60, .40, .30), mains=((-.13, -.32, .80), (.13, -.32, .80)), manches=.95, echarpe=(.36, .06, .04), chaussures=(.14, .05, .025))
        with groupe(.79, .285, .80, tilt=.42, turn=.18):
            image(22, -.150, 0, 0, .148, .205), image(17, .002, 0, 0, .148, .205), bloc(-.148, .148, .004, .022, .005, .20, (.76, .70, .56), "mat", .004)
        chat(r, 2.08, .58, .492, 1.18, turn=-.10)
        coussin(2.24, .78, .76, .34, .12, .32, (.62, .42, .12), "tissu", .55, -.2, -.2)
        # Between them: a low table, tea for two; books in heaps on the floor.
        gueridon(r, 1.42, .50, .56, .26), theiere(1.38, .46, .56, (.04, .13, .14), 1.05), tasse(1.58, .36, .56, 1.0, turn=.3), tasse(1.25, .34, .56, 1.0, turn=2.6)
        for x, n in ((1.04, 7), (1.72, 5), (2.60, 9), (.12, 6)):
            zz = 0
            for i in range(n):
                e, w = r.uniform(.026, .046), r.uniform(.17, .22)
                u = x + r.uniform(-.012, .012)
                bloc(u - w / 2, u + w / 2, .26, .42, zz, zz + e, clair(r.choice(RELIURES), 1.1), "mat", .004), bloc(u - w / 2 + .026, u - w / 2 + .033, .258, .262, zz + .002, zz + e - .002, LAITON_, "metal", 0), bloc(u + w * .22, u + w * .40, .258, .262, zz + e * .3, zz + e * .7, (.66, .58, .42), "mat", 0)
                zz += e
        tasse(2.60, .34, .335, .95, turn=.4)
        liseuse(.16, 1.0, 0, 1.70, cote=1), liseuse(2.66, 1.0, 0, 1.64, (.36, .05, .03), -1)
        # The counter: cakes, teapots, the one who serves.
        bloc(2.92, 4, .52, 1.0, 0, .94, clair(BOIS_, 1.2), "bois", .006), bloc(2.88, 4.02, .48, 1.04, .94, .985, (.30, .14, .06), "bois", .010)
        for k in range(3):
            x = 2.95 + k * .35
            bloc(x + .02, x + .33, .505, .52, .10, .87, clair(BOIS_, 1.6), "bois", .012), bloc(x + .05, x + .30, .495, .51, .16, .81, clair(BOIS_, 1.0), "bois", .014)
        ardoise(3.17, .52, .478, .24, .52, 33)
        personne(r, 3.42, 1.18, (.16, .045, .035), tablier=(.05, .055, .065), barbe=True, lunettes=True, gilet=(.10, .095, .06), poil=(.42, .40, .37), peau=(.56, .36, .26), mains=((-.26, -.32, 1.09), (.26, -.34, 1.09)), manches=.65)
        presentoir(r, 3.06, .68, .985, "gateau", .12, .10), presentoir(r, 3.82, .70, .985, "tarte", .12, .08, False), theiere(3.36, .62, .985, (.60, .53, .40), .9), tasse(3.54, .58, .985, .95, turn=.5), tasse(3.64, .62, .985, .95, turn=.5), etiquette(3.06, .54, .985), etiquette(3.82, .54, .985)
    else:
        for x0 in (.04, 2.68):
            bloc(x0, x0 + 1.28, .06, .58, .44, .50, NOYER, "bois", .010), bloc(x0, x0 + 1.28, .05, .06, .462, .470, LAITON_, "chrome", .002)
        def tas(x, y, n, w=.21, z=.50):
            for i in range(n):
                e, u, q = r.uniform(.028, .046), x + r.uniform(-.012, .012), w * r.uniform(.86, 1.02)
                bloc(u - q / 2, u + q / 2, y, y + .16, z, z + e, clair(r.choice(RELIURES), 1.15), "mat", .004), bloc(u - q / 2 + .026, u - q / 2 + .034, y - .002, y + .01, z + .002, z + e - .002, LAITON_, "metal", 0), bloc(u + q * .1, u + q * .38, y - .002, y + .01, z + e * .3, z + e * .68, (.66, .58, .42), "mat", 0)
                z += e
            return z
        z = tas(.17, .30, 7)
        theiere(.17, .37, z, (.40, .05, .03), 1.05, 1)
        z = tas(.45, .34, 4, .24)
        image(18, .355, .40, z, .19, .27, tilt=-.10, ep=.025)
        livres(r, .62, 1.02, .36, .50, .27), bloc(1.02, 1.05, .34, .52, .50, .70, LAITON_, "chrome", .006), ouvert(.80, .18, .515, .15, .15, .62), tasse(1.18, .22, .50, 1.3, turn=.4), image(27, 1.10, .46, .62, .17, .24, tilt=-.08, ep=.022), bloc(1.09, 1.28, .44, .52, .50, .62, NOYER, "bois", .006)
        # The other cat, on its cushion, in the best place.
        coussin(3.02, .30, .555, .56, .40, .13, (.33, .05, .035), "tissu", .5), chat(r, 3.02, .28, .600, 1.42, (.10, .098, .10), (.025, .025, .028))
        z = tas(3.44, .32, 5, .20)
        image(26, 3.36, .40, z, .16, .23, tilt=-.10, ep=.022)
        z = tas(3.76, .34, 8, .22)
        tasse(3.76, .42, z, 1.2, turn=.5), ouvert(3.62, .16, .515, .14, .14, .62, (.04, .09, .15))
        # Books that fly under the lintel, words of brass, shades of glass.
        panneau(1.02, 2.98, 2.55, 3.02, (.018, .030, .050))
        lettres("Café · Librairie", 2, .20, 2.80, .265, (1, .22, .03), "neon", "georgiaz", .0065), tube(courbe([(1.12, .20, 2.68), (1.6, .20, 2.645), (2.0, .20, 2.67), (2.4, .20, 2.645), (2.88, .20, 2.68)]), .006, (.10, .55, .62), "neon")
        for i, (x, zz) in enumerate(((.16, 2.50), (.50, 2.72), (.84, 2.46), (3.16, 2.46), (3.50, 2.72), (3.84, 2.54))):
            if i % 3 == 1:
                # (A book hung by the corners, open as a bird.)
                for e in (-1, 1):
                    tube([(x + e * .13, .36, zz + .10), (x + e * .05, .36, 3.2)], .003, NOIR_, "mat", 6)
                ouvert(x, .34, zz - .10, .165, .21, .22, ((.36, .05, .03), (.04, .10, .16))[i // 3])
            else:
                tube([(x, .34, zz + .16), (x, .34, 3.2)], .005, LAITON_, "chrome", 6), rond(x, .34, zz + .13, [(.030, 0), (.026, .03), (.008, .045)], LAITON_, "chrome", 24), rond(x, .34, zz, [(.125, 0)] + [(.022 + .104 * math.cos(math.pi / 2 * k / 12) ** .8, .135 * math.sin(math.pi / 2 * k / 12)) for k in range(13)], ((.05, .30, .19), (.75, .36, .08))[i // 2 % 2], "lampe", 44), rond(x, .34, zz - .006, [(.127, 0), (.128, .008)], LAITON_, "chrome", 44)
        T_vitrine(9, 1.2)


# ---------------------------------------------------------------- the roaster

def beton():
    return veine("beton", (.20, .195, .185), 3.5, .42, .74, .82, .18)


def coffrage(x0, x1, z0, z1, y=1.40, c=(.40, .39, .37)):
    """A slab as it came out of its mould, the four holes of its ties."""
    habille(bloc(x0 + .003, x1 - .003, y - .03, y, z0 + .003, z1 - .003, c, "mat", .004), beton())
    for u in (.13, .87):
        for v in (.12, .88):
            rond(x0 + (x1 - x0) * u, y - .029, z0 + (z1 - z0) * v, [(.013, 0), (.013, .002), (.010, .0021), (.001, .0021)], (.09, .088, .085), "mat", 20, math.pi / 2)


def silo(x, y, z, R, h, k):
    """Beans in a tube of glass, copper at both ends, a chute."""
    enroule(k, x, y, z + .10, R * .95, (h - .16) / 2), enroule(k, x, y, z + .10 + (h - .16) / 2, R * .95, (h - .16) / 2 * r_silo(x)), rond(x, y, z + .10 + (h - .16) / 2 * (1 + r_silo(x)) - .004, [(R * .95, 0), (R * .5, .02), (.001, .026)], (.06, .025, .012), "mat", 28)
    habille(rond(x, y, z + .09, [(R, 0), (R, h - .10)], BLANC, n=40), cristal())
    for q, e in ((z + .07, .035), (z + h - .02, .035)):
        rond(x, y, q, [(R * 1.02, 0), (R * 1.09, .006), (R * 1.09, e - .006), (R * 1.02, e)], CUIVRE, "chrome", 40)
    rond(x, y, z + h + .012, [(R * 1.05, 0), (R * .9, .02), (R * .2, .035), (R * .16, .05), (.001, .055)], CUIVRE, "chrome", 36), rond(x, y, z - .02, [(.018, 0), (.020, .02), (R * .98, .092)], CUIVRE, "chrome", 36), tube([(x, y - .02, z + .0), (x + .055, y - .045, z + .012)], .006, NOIR_, "metal"), boul(x + .058, y - .047, z + .013, .011, NOYER)


def r_silo(x):
    return .45 + .5 * ((x * 7.3) % 1)


def bouilloire(x, y, z, c=NOIR_, e=1.0, cote=-1):
    """A kettle with the neck of a swan."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.074, 0), (.078, .006), (.070, .06), (.054, .115), (.050, .125)], c, "laque" if c == NOIR_ else "chrome", 40), rond(0, 0, .122, [(.052, 0), (.050, .008), (.014, .016), (.010, .026)], c, "laque" if c == NOIR_ else "chrome", 32), boul(0, 0, .158, .013, NOYER)
        tube(courbe([(cote * .070, 0, .030), (cote * .112, 0, .034), (cote * .118, 0, .080), (cote * .128, 0, .128), (cote * .158, 0, .148), (cote * .176, 0, .138)]), lambda t: .009 - .004 * t, c, "laque" if c == NOIR_ else "chrome", 12), tube(courbe([(-cote * .052, 0, .118), (-cote * .120, 0, .134), (-cote * .128, 0, .100), (-cote * .118, 0, .045)]), .0085, NOYER, "bois", 12)


def filtre(x, y, z, e=1.0, c=(.76, .74, .70), carafe_=True):
    """A cone, its paper, a jug of glass under it."""
    with groupe(x, y, z, e=e):
        if carafe_:
            habille(rond(0, 0, 0, [(.050, 0), (.062, .012), (.064, .050), (.042, .105), (.044, .120)], BLANC, n=36), cristal()), rond(0, 0, .004, [(.048, 0), (.060, .012), (.061, .042), (.001, .043)], (.085, .026, .008), n=36)
        rond(0, 0, .122, [(.052, 0), (.054, .004), (.050, .008), (.020, .010), (.018, .018), (.058, .090), (.060, .094), (.056, .094)], c, n=40), objet(tole(1, 1, lambda s, t: ((.022 + .042 * t) * (1 + .02 * math.cos(s * TAU * 20)) * math.cos(TAU * s), (.022 + .042 * t) * (1 + .02 * math.cos(s * TAU * 20)) * math.sin(TAU * s), .150 + .078 * t), "mat", (120, 3)), (0, 0, 0), (.72, .66, .54)), rond(0, 0, .205, [(.054, 0), (.02, -.004), (.001, -.004)], (.09, .035, .015), "mat", 28)
        tube(courbe([(.052, 0, .205), (.084, 0, .200), (.078, 0, .150), (.042, 0, .150)], 6), .005, c)


def jute(r, x, y, z, w=.46, h=.60, plein=True, signe=True, turn=0.0):
    """A sack, its neck turned down, full of beans."""
    g = r.uniform(0, 9)
    with groupe(x, y, z, turn=turn):
        def fx(s, t):
            a = TAU * s
            q = (.86 + .24 * math.sin(math.pi * min(t * .92 + .06, 1)) - .10 * t) * (1 + .030 * math.sin(a * 5 + g + t * 3) + .018 * math.sin(a * 9 + t * 11 + g))
            c, d = math.cos(a), math.sin(a)
            return (w / 2 * q * math.copysign(abs(c) ** .72, c), w * .36 * q * math.copysign(abs(d) ** .72, d), h * t)
        toile = habille(objet(tole(1, 1, fx, "mat", (72, 30)), (0, 0, 0), (.36, .235, .11)), veine("jute", (.20, .12, .05), 120, .42, .62, .95, .5))
        for k in range(3):
            tube([(p[0] * (1.03 - .02 * k), p[1] * (1.03 - .02 * k), h - .018 + .022 * k - .008 * math.sin(i * .8 + k)) for i, p in enumerate(fx(q / 40, 1) for q in range(41))], .021, clair((.40, .265, .13), 1 - .08 * k), "tissu", 12)
        if plein:
            objet(tole(1, 1, lambda s, t: (w / 2 * .84 * (1 - t) * math.cos(TAU * s), w * .30 * (1 - t) * math.sin(TAU * s), h + .02 + .085 * (1 - (1 - t) ** 2)), "mat", (30, 8)), (0, 0, 0), (.055, .022, .010))
            for _ in range(190):
                a, q = r.uniform(math.pi, TAU) if r.random() < .8 else r.uniform(0, math.pi), r.random() ** .5
                objet(boule(.02, "laque"), (w / 2 * .84 * q * math.cos(a), w * .30 * q * math.sin(a) - .004, h + .026 + .085 * (1 - q * q)), clair((.13, .050, .020), r.uniform(.7, 1.5)), None, r.uniform(0, 3), r.uniform(-.8, .8), (.75, .55, .42))
        if signe:
            objet(tole(1, 1, lambda s, t: (lambda p: (p[0], p[1] - .006, p[2]))(fx(.75 + (s - .5) * .21, .22 + .52 * t)), "mat", (16, 12)), (0, 0, 0), BLANC, 52).data.materials[0] = papier(0.0, rough=.95)


def torrefacteur_(r, x, y):
    """The roaster: a drum of copper on its iron, a funnel for the beans, a pane to watch them, the tray where they cool."""
    with groupe(x, y, 0):
        FONTE = (.030, .031, .034)
        # Iron below: feet, the box of the burner, its door and its fire.
        for e in (-.52, .30):
            for v in (.06, .56):
                bloc(e - .035, e + .035, v - .035, v + .035, 0, .50, FONTE, "metal", .006), bloc(e - .055, e + .055, v - .055, v + .055, 0, .025, FONTE, "metal", .006)
        bloc(-.58, .36, .04, .60, .30, .56, FONTE, "laque", .014), bloc(-.50, -.10, .025, .04, .345, .515, (.10, .10, .105), "metal", .008)
        for i in range(7):
            bloc(-.465 + i * .049, -.440 + i * .049, .018, .026, .375, .485, (1, .24, .03), "lampe", .003)
        rond(.12, .035, .43, [(.058, 0), (.060, .012), (.052, .018), (.001, .016)], LAITON_, "chrome", 36, math.pi / 2), rond(.12, .016, .43, [(.048, 0), (.048, .003), (.001, .003)], (.76, .73, .64), "lampe", 32, math.pi / 2), tube([(.10, .010, .41), (.15, .010, .465)], .003, (.50, .03, .02), "mat", 6), rond(.26, .035, .43, [(.022, 0), (.022, .02), (.016, .026)], (.50, .03, .02), "laque", 24, math.pi / 2)
        # The drum, seen from its face: copper, brass, rivets, the pane.
        for R, y0, L, c, m in ((.40, .10, .52, CUIVRE, "chrome"), (.425, .085, .05, LAITON_, "chrome"), (.36, .055, .05, clair(CUIVRE, .9), "chrome"), (.30, .045, .02, FONTE, "laque")):
            rond(-.12, y0 + L, .93, [(R, 0), (R, L - .01), (R - .012, L), (.001, L)], c, m, 72, math.pi / 2)
        for k in range(28):
            a = TAU * k / 28
            boul(-.12 + .392 * math.cos(a), .058, .93 + .392 * math.sin(a), .0085, LAITON_, "chrome")
        rond(-.12, .040, 1.02, [(.125, 0), (.128, .012), (.112, .022), (.106, .014)], LAITON_, "chrome", 48, math.pi / 2), rond(-.12, .034, 1.02, [(.106, 0), (.106, .002), (.001, .002)], (.10, .035, .012), "mat", 40, math.pi / 2)
        for _ in range(60):
            a, q = r.uniform(math.pi * .95, TAU * 1.02), .098 * r.random() ** .5
            objet(boule(.02, "laque"), (-.12 + q * math.cos(a), .026, 1.02 + q * math.sin(a)), clair((.17, .065, .025), r.uniform(.7, 1.5)), None, 0, r.uniform(-1, 1), (.60, .3, .42))
        # The hatch and its weight, the spoon that tastes, the plate.
        bloc(-.215, -.025, .016, .045, .67, .83, clair(LAITON_, .9), "chrome", .012), bloc(-.20, -.04, .010, .018, .685, .815, FONTE, "laque", .008), tube(courbe([(-.03, .012, .80), (.10, -.03, .84), (.20, -.04, .80)]), .010, INOX, "chrome"), boul(.215, -.042, .795, .028, NOYER)
        tube([(.12, .05, 1.02), (.12, -.07, 1.00)], .013, NOYER, "bois"), bloc(-.20, -.04, .030, .040, 1.205, 1.245, LAITON_, "chrome", .004), lettres("N° 19", -.12, .026, 1.225, .034, FONTE, "mat", "bahnschrift", 0, .001)
        # The funnel on its neck, beans at its brim; the chimney and its elbow.
        rond(-.12, .32, 1.31, [(.075, 0), (.070, .05), (.085, .07), (.235, .27), (.245, .275), (.245, .295), (.232, .295), (.22, .27)], CUIVRE, "chrome", 60), rond(-.12, .32, 1.575, [(.225, 0), (.12, .035), (.001, .045)], (.08, .032, .014), "mat", 40)
        for _ in range(60):
            a, q = r.uniform(math.pi, TAU), .215 * r.random() ** .5
            objet(boule(.02, "laque"), (-.12 + q * math.cos(a), .32 + q * math.sin(a), 1.585 + .045 * (1 - (q / .22) ** 2)), clair((.30, .32, .17), r.uniform(.7, 1.3)), None, r.uniform(0, 3), 0, (.72, .5, .42))
        rond(-.12, .32, 1.33, [(.090, 0), (.092, .008), (.090, .016)], LAITON_, "chrome", 40), tube([(-.12, .23, 1.40), (-.12, .13, 1.40)], .009, INOX, "chrome"), boul(-.12, .125, 1.40, .018, NOYER)
        tube([(.24, .40, 1.10), (.32, .42, 1.28), (.34, .42, 2.05)], .062, CUIVRE, "chrome", 28)
        for z in (1.36, 1.72):
            rond(.34, .42, z, [(.064, 0), (.069, .005), (.069, .02), (.064, .025)], LAITON_, "chrome", 32)
        # The tray: a drum of copper where arms turn the beans, on its foot.
        rond(.62, .10, 0, [(.17, 0), (.165, .02), (.05, .05), (.045, .44), (.11, .50)], FONTE, "metal", 40), rond(.62, .10, .50, [(.30, 0), (.325, .02), (.33, .15), (.338, .155), (.338, .172), (.322, .172), (.32, .12)], CUIVRE, "chrome", 72), rond(.62, .10, .625, [(.32, 0), (.16, .035), (.001, .045)], (.055, .022, .010), "mat", 48)
        for _ in range(330):
            a, q = r.uniform(math.pi * .9, TAU * 1.05), .305 * r.random() ** .5
            objet(boule(.02, "laque"), (.62 + q * math.cos(a), .10 + q * math.sin(a), .632 + .045 * (1 - q / .32)), clair((.14, .052, .020), r.uniform(.7, 1.6)), None, r.uniform(0, 3), r.uniform(-.8, .8), (.72, .52, .42))
        rond(.62, .10, .63, [(.020, 0), (.020, .14), (.032, .145), (.032, .165), (.001, .175)], LAITON_, "chrome", 28)
        for e in (-1, 1):
            tube([(.62, .10, .765), (.62 + e * .20, .02, .76), (.62 + e * .28, -.02, .70)], .009, INOX, "chrome"), bloc(.62 + e * .28 - .035, .62 + e * .28 + .035, -.03, -.02, .665, .715, NOYER, "bois", .004)
        for k in range(20):
            a = math.pi + math.pi * (k + .5) / 20
            boul(.62 + .331 * math.cos(a), .10 + .331 * math.sin(a), .545, .006, LAITON_, "chrome")


def torrefacteur(r, plan):
    if plan == "fond":
        mur((.34, .33, .31))
        for i in range(4):
            for z0, z1 in ((0, 1.0), (1.0, 2.1), (2.1, 3.2)):
                coffrage(i, i + 1, z0, z1)
        # Two walls of silos, two of bags in order, a line of light round it all.
        for i in (0, 2):
            bloc(i + .05, i + .95, 1.08, 1.37, 2.80, 2.84, CUIVRE, "chrome", .006), bloc(i + .05, i + .95, 1.08, 1.37, 1.50, 1.525, CUIVRE, "chrome", .005)
            for q in range(5):
                silo(i + .14 + q * .18, 1.20, 1.55, .070, 1.20, (40, 41, 42, 43, 41, 42, 40, 43)[(q + i) % 8]), bloc(i + .095 + q * .18, i + .185 + q * .18, 1.074, 1.08, 1.500, 1.526, NOIR_, "mat", 0)
            tube([(i + .5, 1.30, 2.84), (i + .5, 1.30, 3.2)], .030, CUIVRE, "chrome", 24), bloc(i + .08, i + .92, 1.35, 1.36, 1.56, 2.74, (.13, .125, .12), "mat", 0), bloc(i + .10, i + .90, 1.34, 1.35, 2.765, 2.775, (1, .70, .42), "neon", 0)
            # Below: drawers of raw oak, scoops, scales, jars on the board.
            habille(bloc(i + .02, i + .98, 1.0, 1.40, .86, .92, (.40, .39, .37), "mat", .005), beton())
            for q in range(3):
                for t in range(2):
                    bloc(i + .04 + q * .31, i + .34 + q * .31, 1.04, 1.06, .10 + t * .375, .465 + t * .375, clair(CHENE, r.uniform(.85, 1.05)), "bois", .005), rond(i + .19 + q * .31, 1.036, .29 + t * .375, [(.030, 0), (.030, .004), (.022, .005), (.001, .002)], CUIVRE, "chrome", 28, math.pi / 2)
            for q in range(4):
                filtre(i + .16 + q * .155, 1.18, .92, .95, ((.76, .74, .70), NOIR_, CUIVRE, (.76, .74, .70))[q])
            bouilloire(i + .83, 1.16, .92, (NOIR_, CUIVRE)[i // 2], 1.05)
            for q in range(3):
                mug(i + .16 + q * .10, 1.10, .92, ((.76, .74, .70), (.30, .29, .28), (.55, .20, .08))[q], .75)
        for i in (1, 3):
            for j, z in enumerate((.10, .46, .82, 1.18, 1.54, 1.90, 2.26)):
                bloc(i + .06, i + .94, 1.10, 1.37, z - .018, z, NOIR_ if j else CUIVRE, "metal", .003), bloc(i + .08, i + .92, 1.30, 1.31, z - .027, z - .019, (1, .74, .48), "neon", 0)
                if j < 6:
                    if j in (2, 4) and i == 3 or j == 3 and i == 1:
                        for q in range(4 if j != 4 else 5):
                            (bouilloire(i + .22 + q * .195, 1.20, z, (NOIR_, CUIVRE, INOX, CUIVRE)[q % 4], .84) if j != 4 else filtre(i + .16 + q * .17, 1.20, z, 1.02, (CUIVRE, (.76, .74, .70), NOIR_, CUIVRE, (.76, .74, .70))[q]))
                    else:
                        for q in range(6):
                            sac(8 + (q // 2 + j * 3 + i) % 8, i + .135 + q * .146, 1.23, z, .135, .235 if j % 2 else .25)
            for x in (i + .06, i + .925):
                bloc(x, x + .015, 1.10, 1.12, 0, 2.38, NOIR_, "metal", .002)
            R = .27
            tube(cercle(i + .5, 1.33, 2.74, R, 0, 360, 72), .008, (1, .24, .05), "neon", 10)
            objet(boule(.1, "laque"), (i + .5, 1.34, 2.74), (.30, .11, .045), scale=(1.15, .3, 1.75)).rotation_euler = (0, .6, 0)
            tube([(i + .5 + (.170 * t) * math.sin(.6) + .022 * math.sin(t * 3.1) * math.cos(.6), 1.306, 2.74 + (.170 * t) * math.cos(.6) - .022 * math.sin(t * 3.1) * math.sin(.6)) for t in [k / 10 - 1 for k in range(21)]], .0075, (.09, .030, .012), "mat")
        tube([(0, 1.26, 3.08), (4, 1.26, 3.08)], .024, CUIVRE, "chrome", 20)
        for x in (.18, 1.0, 2.0, 3.0, 3.82):
            rond(x - .015, 1.26, 3.08, [(.028, 0), (.034, .004), (.034, .026), (.028, .030)], LAITON_, "chrome", 28).rotation_euler = (0, math.pi / 2, 0)
    elif plan == "milieu":
        lueur(.7, -.5, 1.5, (1, .90, .78), 14, .3), lueur(3.0, -.4, 1.5, (1, .90, .78), 9, .2)
        torrefacteur_(r, .72, .42)
        jute(r, 1.78, .72, 0, .46, .62), jute(r, 1.62, .30, 0, .40, .40, True, True, .15)
        with groupe(1.70, .16, .505, tilt=.5, turn=.5):
            rond(0, 0, 0, [(.034, 0), (.040, .02), (.042, .09)], CUIVRE, "chrome", 28), tube([(0, 0, 0), (0, 0, -.10)], .009, NOYER, "bois")
        # The bar: a block of concrete on a line of light, a bridge of copper with its cones.
        habille(bloc(2.12, 3.98, .46, 1.04, .10, .92, (.42, .41, .39), "mat", .010), beton()), bloc(2.18, 3.92, .52, .98, 0, .10, NOIR_), bloc(2.14, 3.96, .47, .48, .085, .097, (1, .52, .20), "neon", 0)
        for x in (2.74, 3.36):
            bloc(x, x + .004, .458, .47, .10, .92, (.14, .135, .13), "mat", 0)
        lettres("SLOW", 3.05, .456, .30, .24, CUIVRE, "chrome", "bahnschrift", 0, .008), bloc(2.76, 3.34, .452, .46, .185, .193, CUIVRE, "chrome", .001)
        bloc(2.24, 3.20, .60, .82, 1.135, 1.153, CUIVRE, "chrome", .005)
        for x in (2.28, 3.16):
            tube([(x, .71, .92), (x, .71, 1.14)], .012, CUIVRE, "chrome")
        for q in range(4):
            filtre(2.38 + q * .225, .70, 1.032, 1.0, ((.76, .74, .70), NOIR_)[q % 2], False)
            habille(rond(2.38 + q * .225, .70, .922, [(.050, 0), (.064, .012), (.066, .060), (.044, .130), (.046, .145)], BLANC, n=36), cristal()), rond(2.38 + q * .225, .70, .926, [(.048, 0), (.061, .012), (.062, .03 + .012 * q), (.001, .031 + .012 * q)], (.085, .026, .008), n=36), tube([(2.38 + q * .225, .70, 1.14), (2.38 + q * .225, .70, .96)], .0022, (.10, .030, .010), "laque", 6)
        personne(r, 2.76, 1.20, (.62, .60, .56), bas=(.05, .05, .055), tablier=(.045, .046, .050), barbe=False, chignon=True, poil=(.012, .010, .010), peau=(.30, .165, .105), mains=((-.25, -.28, 1.10), (.12, -.36, 1.40)), manches=.55)
        bouilloire(2.80, .80, 1.345, CUIVRE, .95), tube([(2.633, .76, 1.475), (2.618, .72, 1.40), (2.612, .70, 1.27)], .0022, (.70, .74, .76), "laque", 6)
        moulin(3.42, .60, .92, CUIVRE, .86), bloc(3.56, 3.72, .56, .74, .92, .945, NOIR_, "laque", .006), bloc(3.60, 3.68, .552, .56, .926, .940, (.60, .9, 1), "lampe", 0), mug(3.64, .65, .945, (.55, .20, .08), .8)
        for q in range(2):
            sac((10, 8)[q], 3.80 + q * .11, .62 + q * .06, .92, .115, .21)
        mug(2.20, .56, .92, (.30, .29, .28), .8)
    else:
        for x0, h in ((.04, .50), (2.70, .50)):
            habille(bloc(x0, x0 + 1.26, .08, .58, .44, .50, (.42, .41, .39), "mat", .006), beton()), bloc(x0 + .02, x0 + 1.24, .085, .095, .428, .439, (1, .52, .20), "neon", 0)
        # Plinths, each with one thing on it, as in a museum.
        for x, w, h in ((.20, .26, .30), (.52, .26, .16)):
            habille(bloc(x - w / 2, x + w / 2, .26, .52, .50, .50 + h, (.46, .45, .43), "mat", .006), beton())
        bouilloire(.21, .38, .80, CUIVRE, 1.45, 1), filtre(.52, .38, .66, 1.55, CUIVRE)
        for q, k in enumerate((8, 9, 10)):
            sac(k, .76 + q * .195, .36, .50, .180, .32)
        # On the right, what comes before: a small sack that spills, jars of three roasts, the scales.
        jute(r, 2.98, .34, .50, .34, .30, True, False, .2)
        for _ in range(70):
            a, u = r.uniform(0, TAU), .15 * r.random() ** .6
            objet(boule(.02, "laque"), (3.20 + u * 1.2 * math.cos(a), .18 + u * .6 * math.sin(a), .505 + r.uniform(0, .012)), clair((.13, .050, .020), r.uniform(.7, 1.5)), None, r.uniform(0, 3), r.uniform(-.5, .5), (.62, .45, .36))
        for q, (h, k) in enumerate(((.40, 42), (.30, 41), (.22, 40))):
            bocal_grains(3.36 + q * .155, .40, .50, .070, h, k, CUIVRE)
        bloc(3.56, 3.90, .16, .34, .50, .535, NOIR_, "laque", .008), bloc(3.66, 3.80, .154, .162, .507, .528, (.55, .85, 1), "lampe", 0), rond(3.73, .25, .535, [(.055, 0), (.085, .006), (.082, .012), (.001, .010)], CUIVRE, "chrome", 40), filtre(3.73, .25, .545, 1.30, CUIVRE), bouilloire(3.24, .17, .50, NOIR_, 1.0)
        for x0 in (.12,):
            for q in range(5):
                x = x0 + q * .235
                rond(x, .17, .50, [(.030, 0), (.062, .016), (.060, .018), (.001, .010)], CUIVRE, "chrome", 36)
                for _ in range(16):
                    a, u = r.uniform(0, TAU), r.uniform(0, .042)
                    objet(boule(.02, "laque"), (x + u * math.cos(a), .17 + u * math.sin(a), .520 + r.uniform(0, .014)), clair(((.30, .32, .17), (.32, .15, .06), (.20, .08, .03), (.11, .042, .017), (.055, .02, .010))[q], r.uniform(.8, 1.3)), None, r.uniform(0, 3), r.uniform(-.5, .5), (.62, .45, .36))
        # Domes of copper, and one thin line of light that draws a cone, a drop, a cup.
        for x, z in ((.24, 2.52), (.74, 2.74), (3.26, 2.60), (3.74, 2.78)):
            tube([(x, .34, z + .16), (x, .34, 3.2)], .004, NOIR_, "mat", 6), rond(x, .34, z, [(.190, 0), (.191, .004)] + [(.190 * math.cos(math.pi / 2 * k / 14) + .002, .004 + .150 * math.sin(math.pi / 2 * k / 14)) for k in range(1, 14)] + [(.012, .155), (.012, .185)], CUIVRE, "chrome", 60), rond(x, .34, z - .004, [(.150, 0), (.150, .006)], (1, .74, .46), "lampe", 44)
        N_ = (1, .26, .06)
        panneau(1.06, 2.94, 2.42, 3.08, (.030, .029, .028), CUIVRE)
        tube([(1.12, .20, 2.66), (1.72, .20, 2.66), (1.80, .20, 2.98), (2.20, .20, 2.98), (2.08, .20, 2.80), (1.92, .20, 2.80), (1.80, .20, 2.98)], .0065, N_, "neon"), tube([(2.20, .20, 2.98), (2.28, .20, 2.66), (2.88, .20, 2.66)], .0065, N_, "neon")
        tube(courbe([(2.0, .20, 2.77), (2.022, .20, 2.725), (2.0, .20, 2.70), (1.978, .20, 2.725), (2.0, .20, 2.77)]), .0055, N_, "neon"), tube(courbe([(1.90, .20, 2.655), (1.91, .20, 2.57), (1.96, .20, 2.53), (2.04, .20, 2.53), (2.09, .20, 2.57), (2.10, .20, 2.655)]), .0065, N_, "neon"), tube([(1.90, .20, 2.655), (2.10, .20, 2.655)], .0065, N_, "neon"), tube(courbe([(2.10, .20, 2.63), (2.15, .20, 2.62), (2.14, .20, 2.57), (2.09, .20, 2.57)]), .0055, N_, "neon")
        lettres("grains", 1.42, .20, 2.77, .15, N_, "neon", "bahnschrift", 0, .003), lettres("cuivre", 2.60, .20, 2.77, .15, N_, "neon", "bahnschrift", 0, .003)
        T_vitrine(9, 1.2)


# ---------------------------------------------------------------- the ice maker

PARFUMS = [(.80, .30, .38), (.76, .66, .40), (.36, .62, .34), (.14, .05, .025), (.80, .42, .12), (.42, .28, .62), (.30, .66, .62), (.78, .74, .64), (.62, .07, .14), (.50, .27, .10), (.80, .66, .12), (.72, .46, .52)]
ROSE, MENTHE, PECHE, BLANC_ = (.76, .36, .40), (.30, .62, .52), (.80, .48, .30), (.76, .74, .70)


def glace(r, x, y, z, R, c):
    """A ball as the spoon leaves it, its skirt torn."""
    g = r.uniform(0, 9)
    def fx(s, t):
        a, b = TAU * s, math.pi * (t * .86 + .14 - .5)
        q = 1 + .030 * math.sin(a * 3 + b * 5 + g) + .018 * math.sin(a * 11 + b * 13 + g) + (.16 + .10 * math.sin(a * 7 + g) * math.sin(a * 3 + g)) * max(1 - abs(b + .72) / .30, 0)
        return (R * q * math.cos(b) * math.cos(a), R * q * math.cos(b) * math.sin(a), R * q * math.sin(b))
    habille(objet(tole(1, 1, fx, "laque", (48, 28)), (x, y, z), clair(c, r.uniform(.92, 1.08))), veine("glace", (.80, .74, .66), 30, .60, .80, .42, .5))


def cornet(r, x, y, z, e=1.0, boules_=None, garni=True, roll=0.0):
    """A cone of waffle, its foot at z, balls on it."""
    with groupe(x, y, z, e=e):
        GAUFRE = (.58, .30, .09)
        n = 9
        rond(0, 0, 0, [(.002, 0), (.036, .125), (.038, .130), (.034, .130)], GAUFRE, "mat", 36)
        for s in (-1, 1):
            for k in range(n):
                tube([((.0365 * t + .001) * math.cos(TAU * k / n + s * t * 1.5), (.0365 * t + .001) * math.sin(TAU * k / n + s * t * 1.5), .125 * t) for t in [q / 10 for q in range(1, 11)]], .0016, clair(GAUFRE, .72), "mat", 5)
        rond(0, 0, .118, [(.036, 0), (.040, .004), (.040, .014), (.036, .016)], clair(GAUFRE, 1.1), "mat", 36)
        b = boules_ or r.sample(PARFUMS, r.choice((1, 2, 2, 3)))
        for i, c in enumerate(b):
            u, v = ((0, 0) if len(b) == 1 else ((-.021, 0), (.021, .004), (0, -.002))[i]), (.156 if i < 2 else .200)
            glace(r, u[0], u[1], v, .036, c)
        if garni:
            h = .232 if len(b) == 3 else .190
            for _ in range(16):
                a, q = r.uniform(0, TAU), r.uniform(.2, .95)
                objet(boule(.02, "laque"), (.030 * q * math.cos(a), .034 * q * math.sin(a), h - .004 - .018 * q * q), r.choice([(.75, .10, .15), (.10, .45, .60), (.80, .60, .08), (.78, .76, .70)]), None, r.uniform(0, 3), r.uniform(-1, 1), (.22, .07, .07))


def coupe_(r, x, y, z, e=1.0, c=None):
    """A sundae in its glass: balls, cream, sauce, a wafer, a cherry."""
    c = c or r.sample(PARFUMS, 3)
    with groupe(x, y, z, e=e):
        habille(rond(0, 0, 0, [(.040, 0), (.038, .006), (.008, .014), (.007, .045), (.020, .058), (.050, .115), (.060, .135)], BLANC, n=40), cristal()), rond(0, 0, .058, [(.012, 0), (.020, .006), (.046, .056), (.001, .056)], clair(c[2], .9), n=36)
        glace(r, -.026, -.006, .135, .034, c[0]), glace(r, .026, -.004, .135, .034, c[1]), glace(r, 0, .022, .150, .034, c[2])
        def creme(s, t):
            a, q = TAU * s, .032 * (1 - t) ** .7 * (1 + .20 * math.cos(6 * TAU * s + t * 9))
            return (q * math.cos(a), q * math.sin(a), .165 + .062 * t)
        objet(tole(1, 1, creme, "laque", (60, 18)), (0, 0, 0), (.80, .77, .71)), objet(boule(.012, "laque"), (0, 0, .232), (.58, .012, .02)), tube(courbe([(0, 0, .243), (.004, 0, .262), (.015, 0, .272)], 4), .0015, (.12, .16, .03), "laque", 6)
        sauce = r.choice([(.09, .028, .012), (.50, .02, .05), (.55, .22, .03)])
        for k in range(9):
            a = TAU * k / 9
            tube(courbe([(.012 * math.cos(a), .012 * math.sin(a), .205), (.036 * math.cos(a), .036 * math.sin(a), .172), (.056 * math.cos(a), .056 * math.sin(a), .150 - .012 * (k % 3))], 4), lambda t: .0038 + .002 * t, sauce, "laque", 8)
        with groupe(.030, .010, .150, roll=0):
            q = tube([(0, 0, 0), (.040, .0, .115)], .009, (.60, .33, .11), "mat", 16)
        bloc(-.052, -.030, .01, .014, .155, .235, (.62, .36, .13), "mat", .002)


def tabouret_(x, y, c):
    tabouret(x, y, c, .70)


def glacier(r, plan):
    if plan == "fond":
        mur((.74, .52, .50))
        for i in range(4):
            image(44, i, 1.36, 0, .5, .48, ep=.03), image(44, i + .5, 1.36, 0, .5, .48, ep=.03), image(44, i, 1.36, .48, .5, .44, ep=.03), image(44, i + .5, 1.36, .48, .5, .44, ep=.03)
        bloc(0, 4, 1.32, 1.42, .92, .955, LAITON_, "chrome", .006)
        # Scales of enamel, row on row, from white to pink.
        me = {}
        for j in range(18):
            for i in range(29):
                x, z = i * .1428 + (.0714 if j % 2 else 0), 3.16 - j * .080
                if z < 1.0:
                    continue
                t = j / 17
                c = tuple(a + (b - a) * t for a, b in zip((.76, .72, .68), (.74, .30, .34)))
                if "e" not in me:
                    me["e"] = tourne([(.0700, 0), (.0700, .008), (.064, .013), (.001, .014)], ["laque"], 36)
                objet(me["e"], (min(x, 4), 1.392 - .0009 * (17 - j) + .002, z), clair(c, r.uniform(.92, 1.06)), tilt=math.pi / 2 - .09)
        # Niches with round heads: cones, bowls, jars of sprinkles.
        for i in (0, 2):
            m = i + .5
            prisme(arche(m, 1.10, .86, 1.72, 40), 1.33, 1.37, LAITON_, "chrome", .008), prisme(arche(m, 1.13, .80, 1.66, 40), 1.318, 1.332, clair(MENTHE, .85) if i else clair(PECHE, .9), "laque", .002)
            tube([(m - .385, 1.31, 1.14)] + [q for q in reversed(cercle(m, 1.31, 2.40, .385, 0, 180, 40))] + [(m + .385, 1.31, 1.14)], .008, (1, .40, .45) if i else (1, .55, .25), "neon", 10)
            for j, z in enumerate((1.16, 1.56, 1.96, 2.32)):
                w = .385 if j < 3 else .34
                bloc(m - w, m + w, 1.08, 1.33, z - .022, z, BLANC_, "laque", .005), bloc(m - w + .02, m + w - .02, 1.10, 1.11, z - .031, z - .023, (1, .80, .62), "neon", 0)
                if j == (0 if i else 2):
                    for q in range(5):
                        coupe_(r, m - .30 + q * .15, 1.17, z, 1.12)
                elif j == (2 if i else 0):
                    for q in range(6):
                        x = m - .31 + q * .124
                        habille(rond(x, 1.18, z, [(.050, 0), (.054, .008), (.054, .19), (.044, .21)], BLANC, n=32), cristal()), rond(x, 1.18, z + .205, [(.048, 0), (.050, .02), (.012, .03), (.010, .042), (.001, .046)], LAITON_, "chrome", 28), rond(x, 1.18, z + .006, [(.050, 0), (.050, .12), (.001, .13)], PARFUMS[q * 2 % 12], "mat", 28)
                        for _ in range(26):
                            a, h = r.uniform(math.pi, TAU), r.uniform(.01, .13)
                            objet(boule(.02, "laque"), (x + .050 * math.cos(a), 1.18 + .050 * math.sin(a), z + h), r.choice([(.75, .10, .15), (.10, .45, .60), (.80, .60, .08), (.78, .76, .70), (.35, .62, .25)]), None, r.uniform(0, 3), r.uniform(-1, 1), (.35, .12, .12))
                elif j == 1:
                    # (Cones one in the other, lying in their stands.)
                    for q in range(6):
                        x = m - .32 + q * .128
                        for t in range(5):
                            rond(x, 1.17, z + .028 * t, [(.043, 0), (.045, .004), (.043, .010), (.004, .150), (.001, .152)], clair((.58, .30, .09), r.uniform(.85, 1.1)), "mat", 28)
                else:
                    for q in range(3):
                        cornet(r, m - .20 + q * .20, 1.18, z + .02, 1.10), rond(m - .20 + q * .20, 1.18, z, [(.035, 0), (.030, .01), (.018, .06), (.024, .075)], LAITON_, "chrome", 28)
        for i in (1, 3):
            m = i + .5
            # The list of flavours, lit; a great cone in tubes above.
            h = .56 if i == 1 else .40
            bloc(m - .40, m + .40, 1.33, 1.37, 1.12 + h, 1.94 + h, LAITON_, "chrome", .010), image(36 if i == 1 else 37, m - .37, 1.318, 1.15 + h, .74, .76, .15)
            if i == 1:
                continue
            ici = bpy.context.scene.collection.objects
            debut = len(ici)
            C, z = (1, .26, .04), 2.32
            rond(m, 1.375, 2.48, [(.42, 0), (.42, .010), (.41, .014), (.001, .014)], (.50, .36, .34) if i == 1 else (.28, .42, .38), "laque", 72, math.pi / 2), tube(cercle(m, 1.35, 2.48, .435, 0, 360, 72), .010, (1, .16, .30) if i == 1 else (.10, .75, .62), "neon", 10)
            tube([(m - .13, 1.33, z + .06), (m + .13, 1.33, z + .06), (m, 1.33, z - .24), (m - .13, 1.33, z + .06)], .010, C, "neon")
            for e in (-1, 1):
                for k in range(1, 4):
                    t = k / 4
                    tube([(m + e * .13 * (1 - 2 * t), 1.335, z + .06), (m + e * .13 * (1 - t), 1.335, z + .06 - .30 * t)], .005, C, "neon")
            for (u, v), c in zip(((-.075, .16), (.075, .16), (0, .29)), ((1, .10, .26), (.12, .85, .62), (1, .62, .30))):
                tube(cercle(m + u, 1.33, z + v, .088, -40 if v < .2 else -20, 220 if v < .2 else 200, 30), .010, c, "neon")
            boul(m, 1.325, z + .405, .020, (.60, .02, .03))
            k = Matrix.Translation((m, 0, 2.70)) @ Matrix.Diagonal((.66, 1, .66, 1)) @ Matrix.Translation((-m, 0, -2.48))
            for q in list(ici)[debut:]:
                q.matrix_basis = k @ q.matrix_basis
    elif plan == "milieu":
        lueur(.9, -.5, 1.5, (1, .92, .86), 10, .3), lueur(2.4, -.5, 1.5, (1, .92, .86), 10, .3)
        # The case: ribs of pink below, a pane that curves, two tiers of tubs.
        bloc(.04, 2.86, .44, 1.02, 0, .10, LAITON_, "chrome", .006), bloc(.05, 2.85, .50, 1.0, .10, .80, clair(ROSE, .75), "laque", .006)
        for i in range(56):
            rond(.076 + i * .05, .50, .10, [(.024, 0), (.024, .62)], ROSE if (i // 7) % 2 == 0 else BLANC_, "laque", 16)
        bloc(.02, 2.88, .42, 1.04, .72, .775, BLANC_, "laque", .012), bloc(.02, 2.88, .412, .42, .742, .754, LAITON_, "chrome", .001)
        for j in range(2):
            for i in range(9):
                x, y, z = .20 + i * .312, .54 + j * .24, .80 + j * .150
                c = PARFUMS[(i * 5 + j * 4 + i // 5) % 12]
                with groupe(x, y, z, tilt=.42):
                    bloc(-.145, .145, 0, .20, 0, .055, INOX, "chrome", .008)
                    g = r.uniform(0, 9)
                    habille(objet(tole(1, 1, lambda s, t: ((s - .5) * .272, .012 + .176 * t, .050 + (.050 + .012 * math.sin(s * 19 + g + 3 * t) + .010 * math.sin(t * 15 + s * 6 + g)) * (max(4 * s * (1 - s), 0) * max(4 * t * (1 - t), 0)) ** .38), "laque", (40, 24)), (0, 0, 0), c), veine("glace", (.80, .74, .66), 30, .60, .80, .42, .5))
                    deco = [(.55, .02, .04), (.10, .035, .015), (.45, .27, .09), (.40, .55, .12), (.10, .06, .22)][(i + j * 2) % 5]
                    for _ in range(11):
                        objet(boule(.02, "laque"), (r.uniform(-.10, .10), r.uniform(.05, .15), .104), clair(deco, r.uniform(.8, 1.3)), None, r.uniform(0, 3), r.uniform(-.5, .5), (r.uniform(.4, .8), .4, .32))
                    if (i + j) % 3 == 0:
                        for k in range(3):
                            tube([(-.11 + q * .022, .06 + k * .035 + .012 * math.sin(q * 1.4), .108) for q in range(11)], .0045, clair(deco, .9), "laque", 8)
                    tube([(.07, .15, .09), (.11, .19, .20)], .006, INOX, "chrome"), boul(.112, .192, .205, .012, BLANC_)
                if j == 0:
                    with groupe(x, .455, .792, tilt=-.12):
                        bloc(-.055, .055, 0, .004, 0, .036, (.76, .74, .70), "mat", .002), bloc(-.040, .026, -.001, 0, .014, .021, (.45, .04, .12), "mat", 0)
        habille(objet(tole(1, 1, lambda s, t: (.05 + 2.80 * s, .43 + .40 * (1 - math.cos(.66 * t)), .775 + .50 * math.sin(.66 * t)), "laque", (4, 20)), (0, 0, 0), BLANC), cristal())
        tube([(.05, .514, 1.082), (2.85, .514, 1.082)], .007, LAITON_, "chrome")
        bloc(.04, 2.86, .82, 1.02, 1.265, 1.29, BLANC_, "laque", .006), bloc(.06, 2.84, .83, .84, 1.250, 1.264, (1, .88, .74), "neon", 0)
        for x in (.045, 2.835):
            bloc(x, x + .02, .82, .86, .775, 1.27, LAITON_, "chrome", .003)
        # On top: cones in their stand, bowls, a jar of wafers, the till.
        for q in range(5):
            rond(.24 + q * .115, .92, 1.29, [(.036, 0), (.030, .008), (.014, .06), (.030, .085)], LAITON_, "chrome", 28)
            for t in range(4):
                rond(.24 + q * .115, .92, 1.300 + .024 * t, [(.004, 0), (.042, .150), (.044, .155), (.040, .155)], clair((.58, .30, .09), r.uniform(.85, 1.1)), "mat", 28)
        for q in range(4):
            coupe_(r, 1.10 + q * .15, .92, 1.29, .88)
        habille(rond(1.78, .92, 1.29, [(.055, 0), (.060, .01), (.060, .19), (.05, .20)], BLANC, n=36), cristal())
        for q in range(16):
            tube([(1.78 + r.uniform(-.035, .035), .92 + r.uniform(-.03, .03), 1.30), (1.78 + r.uniform(-.045, .045), .92 + r.uniform(-.03, .03), 1.55)], .008, clair((.62, .36, .13), r.uniform(.8, 1.1)), "mat", 10)
        personne(r, 2.42, 1.22, (.76, .50, .52), tablier=(.76, .74, .70), coiffe="calot", chignon=True, poil=(.20, .07, .025), peau=(.60, .40, .30), mains=((-.23, -.26, 1.34), (.24, -.26, 1.30)), manches=.4)
        cornet(r, 2.19, .90, 1.31, 1.25, [PARFUMS[0], PARFUMS[2], PARFUMS[7]]), tube([(2.66, .94, 1.31), (2.74, .90, 1.44)], .009, INOX, "chrome"), glace(r, 2.75, .89, 1.46, .036, PARFUMS[4])
        # A small bar on the right: stools of three colours, two bowls.
        rond(3.44, .60, .0, [(.20, 0), (.19, .015), (.05, .035), (.035, .06), (.035, .93), (.12, .955)], LAITON_, "chrome", 44)
        t = rond(3.44, .60, .955, [(.36, 0), (.365, .008), (.365, .030), (.36, .036), (.001, .036)], (.78, .70, .66), "mat", 60)
        for _ in range(60):
            a = r.uniform(math.pi, TAU)
            objet(boule(.02, "mat"), (3.44 + .364 * math.cos(a), .60 + .364 * math.sin(a), .973 + r.uniform(-.012, .012)), r.choice([ROSE, MENTHE, (.62, .40, .10), (.25, .08, .11)]), None, a, 0, (r.uniform(.3, .7), .12, r.uniform(.2, .45)))
        tabouret_(3.08, .42, ROSE), tabouret_(3.46, .28, MENTHE), tabouret_(3.80, .44, PECHE)
        coupe_(r, 3.32, .46, .991, 1.35), coupe_(r, 3.58, .50, .991, 1.35)
    else:
        for x0 in (.04, 2.70):
            bloc(x0, x0 + 1.26, .10, .58, .44, .50, BLANC_, "laque", .008), bloc(x0, x0 + 1.26, .088, .10, .455, .487, LAITON_, "chrome", .003)
        # On each side: a cone as tall as a child, bowls at three heights, small cones in a rack.
        for x, b in ((.24, [PARFUMS[0], PARFUMS[7], PARFUMS[2]]),):
            rond(x, .36, .50, [(.10, 0), (.095, .012), (.030, .025), (.028, .05), (.062, .10)], LAITON_, "chrome", 40), cornet(r, x, .36, .53, 3.05, b)
        # (On the right one great bowl, jars of what is strewn, a tray of iced sticks.)
        coupe_(r, 3.66, .36, .50, 2.75, [PARFUMS[6], PARFUMS[4], PARFUMS[0]])
        for q in range(3):
            x = 2.84 + q * .17
            habille(rond(x, .42, .50, [(.062, 0), (.066, .008), (.066, .24 - .04 * q), (.054, .26 - .04 * q)], BLANC, n=36), cristal()), rond(x, .42, .755 - .04 * q, [(.056, 0), (.058, .02), (.014, .03), (.012, .045), (.001, .05)], LAITON_, "chrome", 28), rond(x, .42, .506, [(.061, 0), (.061, .15 - .02 * q), (.001, .16 - .02 * q)], PARFUMS[(0, 6, 10)[q]], "mat", 28)
            for _ in range(40):
                a, h = r.uniform(math.pi, TAU), r.uniform(.01, .15 - .02 * q)
                objet(boule(.02, "laque"), (x + .061 * math.cos(a), .42 + .061 * math.sin(a), .506 + h), r.choice([(.75, .10, .15), (.10, .45, .60), (.80, .60, .08), (.78, .76, .70)]), None, r.uniform(0, 3), r.uniform(-1, 1), (.42, .14, .14))
        for q in range(5):
            x, c = 2.80 + q * .125, PARFUMS[(8, 1, 2, 5, 4)[q]]
            bloc(x - .034, x + .034, .16, .185, .56, .70, c, "laque", .012), prisme([(x - .034, .655), (x + .034, .655), (x + .034, .700), (x + .020, .722), (x - .020, .722), (x - .034, .700)], .155, .190, PARFUMS[3] if q % 2 else BLANC_, "laque", .008), bloc(x - .008, x + .008, .168, .176, .50, .56, (.62, .42, .20), "bois", .002)
        for x0, s in ((.52, 1),):
            for q, (dx, h) in enumerate(((0, .10), (.22, .22), (.44, .06))):
                x = x0 + s * dx
                rond(x, .32, .50, [(.095, 0), (.095, h - .006), (.090, h), (.001, h)], (ROSE, MENTHE, PECHE)[q], "laque", 44), coupe_(r, x, .32, .50 + h, 1.55)
        for x0 in (.62,):
            bloc(x0, x0 + .56, .13, .19, .575, .59, LAITON_, "chrome", .003)
            for e in (.02, .54):
                tube([(x0 + e, .16, .50), (x0 + e, .16, .58)], .006, LAITON_, "chrome")
            for q in range(5):
                cornet(r, x0 + .07 + q * .105, .16, .503, .80, r.sample(PARFUMS, 1 + q % 2))
        # An awning in scallops, words of light, balls of milk glass in every colour.
        for i in range(32):
            c = (ROSE, BLANC_, MENTHE, BLANC_)[i % 4]
            objet(tole(1, 1, lambda s, t: (i * .125 + .125 * s, .30 - .05 * (1 - t), 3.2 - .20 * (1 - t) - (.055 * (max(1 - (2 * s - 1) ** 2, 0)) ** .5 * (1 - t))), "tissu", (14, 6)), (0, 0, 0), c)
        panneau(1.02, 2.98, 2.47, 2.90, (.115, .014, .045))
        lettres("glaces & sorbets", 2, .20, 2.72, .235, (1, .14, .26), "neon", "georgiaz", .0062), tube(courbe([(1.16, .20, 2.60), (1.5, .20, 2.565), (2.0, .20, 2.59), (2.5, .20, 2.565), (2.84, .20, 2.60)]), .006, (.10, .75, .60), "neon")
        for x, z, c in ((.16, 2.52, (.80, .34, .38)), (.44, 2.72, (.80, .62, .34)), (.74, 2.50, (.30, .64, .54)), (3.26, 2.50, (.80, .44, .24)), (3.56, 2.72, (.44, .34, .66)), (3.84, 2.52, (.80, .34, .38))):
            globe(x, .34, z, .095, c)
        T_vitrine(9, 1.2)


ICI_ = set(globals()) | {"ICI_", "o", "faire", "plus"}

if __name__ == "__main__":
    images(sys.argv[1])
