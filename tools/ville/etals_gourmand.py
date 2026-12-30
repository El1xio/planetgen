"""Huit commerces de bouche de plus pour etals.py : pâtisserie, chocolatier, salon de thé, grill, bar à cocktails, cave à vin, primeur, poissonnerie ; et les morceaux
d'un mètre (MODULES) dont le générateur fait des boutiques au hasard, les huit anciens commerces de bouche compris.
Les images (étiquettes, ardoises, menus, papier peint, carreaux peints) sont dessinées par `images`, que Blender fait lancer par le Python de départ, le seul qui ait Pillow.
Les formes qui n'existaient pas viennent de sculta/boutiques. Aucune vraie marque."""
import math
import os
import random
import subprocess
import sys

TAU = math.tau
METIERS = ['patisserie', 'chocolatier', 'salondethe', 'grill', 'cocktails', 'caveavin', 'primeur', 'poissonnerie']
# (Twice as many: a first name for each, then a second.)
NOMS = [("#f3d3d0", "#7a2236", "georgiaz", "Maison Églantine"), ("#1f0d08", "#e2ae54", "georgiab", "L'OR BRUN"), ("#cfe0d6", "#7c2433", "georgiaz", "The Crooked Teapot"), ("#c71f12", "#fff0b8", "impact", "LA BROCHE D'OR"),
        ("#0d0b22", "#ff5fb0", "bahnschrift", "MINUIT MOINS LE QUART"), ("#33101a", "#e7c98e", "georgiab", "LES TROIS TONNEAUX"), ("#1f6a35", "#fff3c9", "ariblk", "AU PANIER PERCÉ"), ("#0e3b6b", "#f1f7f5", "ariblk", "LA MARÉE DU MATIN"),
        ("#7d2f45", "#fbe6d8", "georgiaz", "Un Dimanche en Sucre"), ("#5b1420", "#f0cf8a", "georgiaz", "Truffes & Merveilles"), ("#8a3a4a", "#fbf0dc", "georgiab", "MRS PEABODY'S TEA ROOM"), ("#141414", "#ff9a1f", "impact", "GRILL DE NUIT"),
        ("#0b2a2e", "#f0c26a", "georgiab", "THE VELVET CIRCUIT"), ("#e9ddc4", "#5c1222", "georgiaz", "Le Bouchon Volant"), ("#f0a81e", "#23401f", "impact", "LA BELLE CAGETTE"), ("#e8f1f0", "#c2402a", "georgiab", "CHEZ LE PÈRE CORAIL")]
LAMPES = [((1, .88, .80), .92), ((1, .74, .48), .85), ((1, .86, .68), .90), ((1, .82, .62), .95), ((.86, .60, 1), .55), ((1, .74, .46), .80), ((1, .92, .78), 1.0), ((.84, .95, 1), 1.0)]
# Pieces a metre wide, for the shops made up at random: MODULES[trade] = dict(mur=[f], comptoir=[f], vitrine=[f], plafond=[f], vendeur=[f]), each f(r, x0, p).
MODULES = {}


# ---------------------------------------------------------------- outside of Blender: what is drawn

THES = ["EARL GREY", "DARJEELING", "ASSAM", "BREAKFAST", "CAMOMILLE", "MENTHE", "CHAÏ", "ROOIBOS"]
TABLETTES = ["NOIR 72", "LAIT", "ORANGE", "PRALINÉ", "CAFÉ", "MENTHE", "FLEUR DE SEL", "ROSE"]
VINS = ["Clos Lanterne", "Vieux Chai", "Côte Rousse", "Les Embruns", "La Comète", "Grand Cèdre", "Nuit Blanche", "Mas du Loup"]
FRUITS_ = [("Tomates", "3.20"), ("Pommes", "2.40"), ("Bananes", "2.90"), ("Oranges", "2.80"), ("Raisin", "4.50"), ("Citrons", "3.10"), ("Poivrons", "3.60"), ("Ananas", "4.00")]
MER = [("Homard", "48"), ("Tourteau", "18"), ("Bar", "26"), ("Dorade", "22"), ("Huîtres", "12"), ("Moules", "7"), ("Saumon", "29"), ("St-Jacques", "34")]


def broche_(d, x, y, e, viande="#a8491c", fer="#d9d9d4"):
    """Meat on its spit, `e` half its height."""
    d.rectangle((x - e * .04, y - e * 1.15, x + e * .04, y + e * 1.15), fer), d.rounded_rectangle((x - e * .62, y + e * .98, x + e * .62, y + e * 1.10), e * .05, fer)
    for i in range(9):
        w, v = e * (.62 - .036 * i), y - e * .88 + i * e * .205
        d.rounded_rectangle((x - w, v, x + w, v + e * .19), e * .08, viande), d.line([(x - w * .7, v + e * .06), (x + w * .5, v + e * .06)], "#d98a4a", max(int(e * .03), 1))


def sandwich_(d, x, y, e):
    """A flat bread, open, filled."""
    for i, c in enumerate(("#5f9a34", "#c9331f", "#f3ead2", "#7fb347", "#d0402a")):
        d.ellipse((x - e * .80 + i * e * .30, y - e * .62 + (i % 2) * e * .08, x - e * .36 + i * e * .30, y - e * .10), c)
    for i in range(6):
        d.rounded_rectangle((x - e * .74 + i * e * .24, y - e * .42, x - e * .52 + i * e * .24, y + e * .05), e * .05, ("#8a3d17", "#a8541f")[i % 2])
    d.pieslice((x - e, y - e * .98, x + e, y + e * .78), 0, 180, "#e0b06a"), d.arc((x - e, y - e * .98, x + e, y + e * .78), 0, 180, "#a86f30", max(int(e * .05), 1))
    for i in range(5):
        d.ellipse((x - e * .5 + i * e * .22, y + e * (.18 + .16 * (i % 2)), x - e * .38 + i * e * .22, y + e * (.26 + .16 * (i % 2))), "#b9803c")


def frites_(d, x, y, e, cornet="#c71f12"):
    for i in range(9):
        a = -.34 + i * .085
        d.line([(x + a * e * 1.1, y + e * .2), (x + a * e * 2.0, y - e * (.72 + .22 * ((i * 5) % 3)))], ("#f4c542", "#e5a92c")[i % 2], max(int(e * .15), 2))
    d.polygon([(x - e * .62, y - e * .12), (x + e * .62, y - e * .12), (x + e * .40, y + e), (x - e * .40, y + e)], cornet), d.pieslice((x - e * .62, y - e * .34, x + e * .62, y + e * .12), 0, 180, "#f7efe0")


def verre_(d, x, y, e, c, bord="#f4f0ff", sorte=0):
    """A cocktail, `e` half its height: a cone, a coupe, a tall one."""
    w = max(int(e * .05), 2)
    if sorte == 2:
        d.polygon([(x - e * .36, y - e * .55), (x + e * .36, y - e * .55), (x + e * .30, y + e * .95), (x - e * .30, y + e * .95)], c), d.polygon([(x - e * .40, y - e * .9), (x + e * .40, y - e * .9), (x + e * .30, y + e), (x - e * .30, y + e)], None, bord, w)
        d.line([(x, y + e * .7), (x + e * .45, y - e * 1.35)], "#ffd45e", w * 2)
    else:
        if sorte == 0:
            d.polygon([(x - e * .62, y - e * .62), (x + e * .62, y - e * .62), (x, y + e * .12)], c), d.line([(x - e * .8, y - e * .8), (x, y + e * .14), (x + e * .8, y - e * .8), (x - e * .8, y - e * .8)], bord, w, "curve")
        else:
            d.chord((x - e * .74, y - e * 1.25, x + e * .74, y + e * .05), 8, 172, c), d.arc((x - e * .76, y - e * 1.28, x + e * .76, y + e * .08), 0, 180, bord, w)
        d.line([(x, y + e * .1), (x, y + e * .95)], bord, w), d.line([(x - e * .42, y + e * .97), (x + e * .42, y + e * .97)], bord, w), d.ellipse((x + e * .3, y - e * 1.05, x + e * .66, y - e * .69), "#ffb33e", bord, w)


def poisson_(d, x, y, e, c, ventre=None):
    """A fish, its head to the left, `e` half its length."""
    P = lambda t: [(x + u * e, y + v * e) for u, v in t]
    corps = [(-1 + 1.62 * i / 20, -.34 * math.sin(math.pi * (i / 20) ** .75)) for i in range(21)]
    d.polygon(P([(.50, 0), (1, -.34), (.90, 0), (1, .34)]), c), d.polygon(P([(-.35, -.28), (-.05, -.55), (.32, -.18)]), c), d.polygon(P([(-.15, .28), (.05, .50), (.20, .20)]), c)
    d.polygon(P(corps + [(u, -v) for u, v in corps[::-1]]), c)
    if ventre:
        d.polygon(P([(u, .02) for u, _ in corps[1:-3]] + [(u, -v * .86) for u, v in corps[1:-3][::-1]]), ventre)
    d.arc((x - e * .74, y - e * .22, x - e * .46, y + e * .22), 290, 70, ventre or "#fff", max(int(e * .04), 1)), d.ellipse((x - e * .84, y - e * .13, x - e * .73, y - e * .02), "#fff"), d.ellipse((x - e * .81, y - e * .10, x - e * .76, y - e * .05), "#111")


def theiere_(d, x, y, e, c, orne=None):
    d.arc((x + e * .55, y - e * .45, x + e * 1.25, y + e * .40), 250, 110, c, max(int(e * .14), 2)), d.line([(x - e * .7, y + e * .15), (x - e * 1.05, y - e * .15), (x - e * 1.22, y - e * .52)], c, max(int(e * .22), 3), "curve")
    d.ellipse((x - e * .85, y - e * .66, x + e * .85, y + e * .74), c), d.rounded_rectangle((x - e * .45, y + e * .62, x + e * .45, y + e * .80), e * .06, c), d.ellipse((x - e * .13, y - e * .98, x + e * .13, y - e * .72), c), d.chord((x - e * .5, y - e * .86, x + e * .5, y - e * .30), 180, 360, c)
    if orne:
        for i in range(5):
            a = TAU * i / 5
            d.ellipse((x + e * (.24 * math.cos(a) - .17), y + e * (.24 * math.sin(a) - .13), x + e * (.24 * math.cos(a) + .17), y + e * (.24 * math.sin(a) + .21)), orne)
        d.ellipse((x - e * .12, y - e * .08, x + e * .12, y + e * .16), "#f3d27a")


def images(dossier):
    """(`burger0..3.png`, `fournil0..4.png`: menus and slates of older trades.) `gourmand.png`: sixty-four pictures, eight by eight; `grill0..2.png`: menus lit from behind; `tenture.png`: a wallpaper; `faience.png`: a harbour on tiles."""
    from PIL import Image, ImageDraw
    from etals import police
    N, tout = 512, Image.new("RGB", (2048, 2048), "#888")
    for k in range(64):
        im = Image.new("RGB", (N, N), "#f3ead6")
        d, i, r = ImageDraw.Draw(im), k % 8, random.Random(k)
        def T(x, y, mot, t, c, nom="georgiab", large=440):
            while d.textlength(mot, police(nom, t)) > large:
                t -= 2
            d.text((x, y), mot, c, police(nom, t), anchor="mm")
        if k < 8:
            # Tins of tea.
            a, b = (("#1f4a3c", "#e9c46f"), ("#7c2433", "#f0d9b0"), ("#1f2c54", "#e6b85a"), ("#c9862a", "#33180c"), ("#e8d9a8", "#8a5a1a"), ("#2f7a5c", "#f3ecd2"), ("#a83a1c", "#f7d98a"), ("#4a2036", "#e9b7b0"))[i]
            im.paste(a, (0, 0, N, N)), d.rectangle((22, 22, 489, 489), None, b, 7)
            for q in range(24):
                t = TAU * q / 24
                d.line([(256 + 60 * math.cos(t), 190 + 60 * math.sin(t)), (256 + 128 * math.cos(t), 190 + 128 * math.sin(t))], b, 6)
            theiere_(d, 262, 196, 62, b), d.rectangle((44, 330, 468, 440), b), T(256, 385, THES[i], 76, a, large=400)
        elif k < 16:
            a, b = (("#2a120a", "#e2ae54"), ("#c98a4a", "#fff3dc"), ("#e2701c", "#2a120a"), ("#7a4a24", "#f6dca4"), ("#3b2a24", "#d9b48a"), ("#1f6a52", "#dff3e2"), ("#2c4a6a", "#f0ece0"), ("#c9566e", "#fff0ea"))[i]
            im.paste(a, (0, 0, N, N))
            for q in range(-6, 12):
                d.line([(q * 64, 0), (q * 64 + 256, 512)], b, 4) if i % 2 else d.arc((256 - abs(q) * 44, 90 - abs(q) * 44, 256 + abs(q) * 44, 90 + abs(q) * 44), 0, 360, b, 4)
            d.rectangle((40, 170, 472, 350), b), d.rectangle((52, 182, 460, 338), None, a, 5), T(256, 260, TABLETTES[i], 90, a, large=380)
        elif k < 24:
            im.paste(("#f4ecd8", "#efe2c2", "#1c1a1c", "#f6f1e6", "#5c1222", "#f1e6cc", "#20304a", "#e8dcc0")[i], (0, 0, N, N))
            c, o = ("#5c1222", "#2a2018", "#e2ae54", "#1f3a5a", "#f0cf8a", "#23401f", "#e9e2d0", "#7a2a18")[i], ("#c9a24a", "#8a2a1c", "#f4ecd8", "#c9402a", "#fff0d0", "#c9862a", "#e2ae54", "#2a2018")[i]
            d.rectangle((16, 16, 495, 495), None, o, 8)
            if i % 4 == 0:
                d.polygon([(110, 270), (110, 170), (160, 170), (160, 120), (200, 80), (240, 120), (240, 190), (300, 190), (300, 140), (350, 90), (400, 140), (400, 270)], c)
            elif i % 4 == 1:
                d.ellipse((166, 70, 346, 250), o), d.polygon([(60, 280), (190, 170), (290, 250), (360, 190), (452, 280)], c)
            elif i % 4 == 2:
                d.polygon([(256 + (110 if q % 2 == 0 else 46) * math.sin(TAU * q / 16), 170 - (110 if q % 2 == 0 else 46) * math.cos(TAU * q / 16)) for q in range(16)], o)
            else:
                for q in range(4):
                    d.line([(x, 120 + q * 40 + 14 * math.sin(x / 26 + q)) for x in range(60, 460, 6)], c, 11, "curve")
            T(256, 345, VINS[i], 88, c, "georgiaz", 420), T(256, 432, ("2091", "2098", "2102", "2087", "2110", "2095", "2099", "2104")[i], 56, o)
        elif k < 40:
            # Slates with a price.
            mot, prix = (FRUITS_ + MER)[k - 24]
            im.paste("#1e2321" if k < 32 else "#17334a", (0, 0, N, N)), d.rectangle((0, 0, 511, 511), None, "#9a6a34" if k < 32 else "#e9eef0", 26)
            T(256, 170, mot, 130, "#f4ecda", "segoescb", 420), T(256, 350, prix, 190, ("#ffd45e", "#ff9d6a", "#b8e07a", "#ffd45e")[i % 4], "segoescb", 420)
        elif k < 48:
            im.paste(("#ffd45e", "#fff0c8", "#c71f12", "#1b1b1d", "#fff0c8", "#c71f12", "#ffd45e", "#1b1b1d")[i], (0, 0, N, N))
            if i in (0, 4):
                sandwich_(d, 256, 240, 180), T(256, 440, ("GALETTE", "PITA")[i // 4], 100, "#c71f12", "impact")
            elif i in (1, 6):
                frites_(d, 256, 240, 160), T(256, 454, ("FRITES", "GRANDE FRITE")[i // 6], 84, "#c71f12", "impact")
            elif i in (2, 5):
                broche_(d, 256, 200, 150, "#f0a04a"), T(256, 446, ("GRILLÉ", "À LA BROCHE")[i // 5], 96, "#fff0c8", "impact")
            else:
                T(256, 170, ("OUVERT", "SAUCE")[i // 7], 130, "#ff9a1f", "impact"), T(256, 340, ("5 H", "MAISON")[i // 7], 170, "#fff0c8", "impact")
        elif k < 56:
            # Frames of the tea room.
            im.paste(("#f0e2d0", "#dfe9e2", "#f3dcd6", "#efe6c8", "#d9e2ea", "#f3ead6", "#e6d3c8", "#dcd6c4")[i], (0, 0, N, N))
            c = ("#7c2433", "#1f4a3c", "#8a3a4a", "#2a3a5a", "#7c2433", "#5a2a1c", "#1f4a3c", "#7c2433")[i]
            if i in (0, 4):
                theiere_(d, 262, 262, 140, c, "#f0c8c0")
            elif i == 1:
                # (A cat, seated, from behind.)
                d.ellipse((160, 210, 352, 450), c), d.ellipse((186, 110, 326, 250), c), d.polygon([(190, 160), (196, 74), (250, 124)], c), d.polygon([(322, 160), (316, 74), (262, 124)], c), d.arc((310, 330, 440, 460), 300, 150, c, 26)
            elif i in (2, 6):
                # (A silhouette in an oval.)
                d.ellipse((90, 40, 422, 472), None, c, 12), d.ellipse((186, 110, 326, 270), c), d.ellipse((262, 84, 344, 170), c), d.polygon([(196, 190), (166, 214), (196, 226)], c), d.polygon([(232, 250), (286, 250), (300, 320), (380, 420), (136, 420), (216, 320)], c)
            elif i in (3, 7):
                for q, (w, h) in enumerate(((180, 90), (130, 80), (84, 70))):
                    y = 400 - sum((90, 80, 70)[:q])
                    d.rounded_rectangle((256 - w, y - h, 256 + w, y), 10, c)
                    for u in range(-w + 18, w, 36):
                        d.ellipse((256 + u - 14, y - h - 6, 256 + u + 14, y - h + 26), "#fff4e6")
                d.ellipse((236, 116, 276, 156), "#c9333f")
            else:
                T(256, 170, "TEA", 170, c, "georgiaz"), T(256, 330, "first", 130, c, "georgiaz")
        else:
            if i < 4:
                im.paste("#100c24", (0, 0, N, N)), verre_(d, 256, 256, 170, ("#ff4fa0", "#39d6d0", "#ffb03a", "#8a5cff")[i], "#f4f0ff", (0, 1, 2, 1)[i])
            elif i == 4:
                im.paste("#c9a878", (0, 0, N, N)), T(256, 180, "GRAND CRU", 60, "#4a1a14"), T(256, 300, "12 BOUTEILLES", 52, "#4a1a14"), d.ellipse((206, 350, 306, 450), None, "#4a1a14", 9)
            elif i == 5:
                im.paste("#1f6a35", (0, 0, N, N)), T(256, 150, "RÉCOLTE", 100, "#fff3c9", "impact"), T(256, 260, "DU MATIN", 100, "#ffd45e", "impact"), d.ellipse((196, 340, 316, 460), "#d8421e"), d.line([(256, 350), (276, 310)], "#fff3c9", 10)
            elif i == 6:
                im.paste("#f1f4f0", (0, 0, N, N)), poisson_(d, 256, 220, 180, "#0e3b6b", "#7fb0c8"), T(256, 420, "SARDINES", 84, "#c2402a", "ariblk")
            else:
                im.paste("#0e3b6b", (0, 0, N, N)), T(256, 170, "PÊCHE", 130, "#f1f7f5", "ariblk"), T(256, 330, "DU JOUR", 104, "#ffd45e", "ariblk")
        tout.paste(im.resize((256, 256), Image.LANCZOS), (k % 8 * 256, k // 8 * 256))
    tout.save(os.path.join(dossier, "gourmand.png"))

    for k in range(3):
        im = Image.new("RGB", (900, 560), ("#fff0c8", "#c71f12", "#fff0c8")[k])
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c, a="mm", nom="impact": d.text((x, y), mot, c, police(nom, t), anchor=a)
        e, f = (("#c71f12", "#2a120a"), ("#ffd45e", "#fff0c8"), ("#c71f12", "#2a120a"))[k]
        d.rectangle((0, 0, 900, 104), e), T(450, 54, ("SANDWICHS", "ASSIETTES", "À CÔTÉ")[k], 82, ("#fff0c8", "#c71f12", "#fff0c8")[k])
        for i in range(3):
            x = 150 + i * 300
            if k == 0:
                sandwich_(d, x, 260, 104)
            elif k == 1:
                d.ellipse((x - 125, 170, x + 125, 350), "#fbf4e2"), sandwich_(d, x - 26, 250, 62), frites_(d, x + 66, 262, 46, "#e5a92c")
            else:
                (frites_(d, x, 250, 92, "#c71f12") if i == 0 else [d.rounded_rectangle((x - 46 + q * 50, 180, x - 6 + q * 50, 340), 12, ("#d8421e", "#f4c542")[q]) for q in range(2)] + [d.polygon([(x - 36 + q * 50, 180), (x - 16 + q * 50, 180), (x - 26 + q * 50, 140)], "#f7efe0") for q in range(2)] if i == 1
                 else [d.rounded_rectangle((x - 50, 160, x + 50, 345), 14, "#1f6f8f"), d.rectangle((x - 50, 220, x + 50, 285), "#fff"), T(x, 252, "SODA", 40, "#1f6f8f")])
            T(x, 420, (("Galette", "Pita", "Double"), ("Broche", "Poulet", "Mixte"), ("Frites", "Sauces", "Boisson"))[k][i], 58, f), T(x, 496, (("8.50", "7.90", "11.00"), ("13.50", "12.90", "15.00"), ("3.50", "0.60", "2.50"))[k][i], 68, e)
        im.save(os.path.join(dossier, f"grill{k}.png"))

    # For the older trades: menus of burgers, a screen where one orders, slates of the baker, bills of the pub.
    from etals import burger
    for k in range(4):
        im = Image.new("RGB", (900, 600), ("#fff4dc", "#c71f12", "#fff4dc", "#1b1b1d")[k])
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c, nom="impact": d.text((x, y), mot, c, police(nom, t), anchor="mm")
        e, f = (("#c71f12", "#2a120a"), ("#ffd45e", "#fff4dc"), ("#c71f12", "#2a120a"), ("#ffd45e", "#fff4dc"))[k]
        T(450, 62, ("LES BURGERS", "MENU GÉANT", "ET AVEC ÇA ?", "COMMANDEZ ICI")[k], 88, e)
        if k == 1:
            burger(d, 270, 330, 190), frites_(d, 560, 330, 118, "#fff4dc"), d.rounded_rectangle((690, 220, 820, 450), 18, "#ffd45e"), d.rectangle((680, 200, 830, 226), "#fff4dc"), d.line([(760, 200), (790, 120)], "#fff4dc", 12), T(450, 540, "14.90", 96, "#ffd45e")
        else:
            for i in range(3):
                x = 150 + i * 300
                if k == 2 and i:
                    frites_(d, x, 270, 90) if i == 1 else (d.rounded_rectangle((x - 52, 200, x + 52, 370), 14, "#c71f12"), d.rectangle((x - 60, 184, x + 60, 206), "#2a120a"), d.line([(x + 6, 184), (x + 30, 120)], "#c71f12", 10))
                elif k == 2:
                    for q in range(6):
                        d.ellipse((x - 80 + (q % 3) * 54, 210 + q // 3 * 66, x - 24 + (q % 3) * 54, 266 + q // 3 * 66), "#d9912f", "#a8641c", 5)
                else:
                    burger(d, x, 280, (96, 110, 124)[i])
                T(x, 440, (("Simple", "Double", "Triple"), ("",) * 3, ("Croquettes", "Frites", "Milk-shake"), ("1", "2", "3"))[k][i], 60, f), T(x, 524, (("7.50", "10.90", "13.50"), ("",) * 3, ("4.50", "3.20", "5.00"), ("choisir", "payer", "dévorer"))[k][i], 66, e)
        im.save(os.path.join(dossier, f"burger{k}.png"))
    for k, (titre, lignes) in enumerate((("Les pains", (("Tradition", "1.30"), ("Campagne", "4.20"), ("Seigle", "4.80"), ("Six céréales", "5.10"))), ("Viennoiseries", (("Croissant", "1.40"), ("Brioche", "2.10"), ("Chausson", "2.60"), ("Suisse", "2.90"))), ("Le goûter", (("Éclair", "3.80"), ("Tarte fraise", "4.50"), ("Religieuse", "4.20"), ("Flan", "3.40"))),
                                        ("Quiz night", (("every Tuesday", "8 pm"), ("teams of six", "max"), ("no phones", "!"), ("first prize", "a pie"))), ("Sunday roast", (("Beef", "16"), ("Lamb", "17"), ("Nut roast", "14"), ("Crumble", "7"))))):
        im = Image.new("RGB", (900, 600), "#1d211f")
        d = ImageDraw.Draw(im)
        d.text((450, 80), titre, "#f0b765", police("georgiaz", 104), anchor="mm"), d.line([(200, 156), (700, 156)], "#f1eadb", 4)
        for i, (a, b) in enumerate(lignes):
            d.text((70, 226 + i * 96), a, "#f1eadb", police("segoescb", 66), anchor="lm"), d.text((830, 226 + i * 96), b, "#f0b765", police("segoescb", 66), anchor="rm")
        im.save(os.path.join(dossier, f"fournil{k}.png"))

    # A wallpaper: stripes, garlands, small teapots in ovals.
    im = Image.new("RGB", (2048, 1024), "#335f5c")
    d = ImageDraw.Draw(im)
    for i in range(16):
        d.rectangle((i * 128, 0, i * 128 + 63, 1024), "#3b6a66"), d.line([(i * 128, 0), (i * 128, 1024)], "#c9a562", 3), d.line([(i * 128 + 64, 0), (i * 128 + 64, 1024)], "#2a504d", 3)
        for j in range(9):
            x, y = i * 128 + 32, j * 128 + (64 if i % 2 else 0)
            if (i + j) % 2:
                d.ellipse((x - 28, y - 36, x + 28, y + 36), "#ead9bd", "#c9a562", 4), theiere_(d, x + 2, y + 2, 15, "#8a3a4a")
            else:
                for q in range(5):
                    a = TAU * q / 5 - .3
                    d.ellipse((x + 13 * math.cos(a) - 9, y + 13 * math.sin(a) - 9, x + 13 * math.cos(a) + 9, y + 13 * math.sin(a) + 9), "#d9909a")
                d.ellipse((x - 7, y - 7, x + 7, y + 7), "#f3d27a")
        for j in range(120):
            q = i * 128 + 96
            d.ellipse((q + 15 * math.sin(j * .28) - 3, j * 9 - 3, q + 15 * math.sin(j * .28) + 3, j * 9 + 3), "#8fb59f")
    im.save(os.path.join(dossier, "tenture.png"))

    # Blue on white, on tiles: a harbour, its boats, what swims below.
    im = Image.new("RGB", (1920, 1280), "#e6eeee")
    d, r = ImageDraw.Draw(im), random.Random(4)
    B = ("#123f7a", "#2a62a4", "#5f93c4", "#a9c8dd")
    for i in range(9):
        d.rectangle((0, 60 + i * 50, 1920, 110 + i * 50), tuple(int(a + (b - a) * i / 9) for a, b in zip((120, 168, 200), (222, 206, 176))))
    d.ellipse((1330, 150, 1530, 350), "#f0c26a")
    for x, y in ((250, 170), (820, 120), (1150, 220)):
        for q in range(5):
            d.ellipse((x + q * 60 - 60, y - 34 * math.sin(math.pi * (q + .5) / 5) - 20, x + q * 60 + 60, y + 34), "#f6f8f6")
    for i, (x, w, h) in enumerate(((40, 130, 210), (170, 110, 270), (280, 150, 190), (430, 110, 240), (1640, 120, 220), (1760, 130, 290))):
        c = B[1 + i % 2]
        d.rectangle((x, 560 - h, x + w, 560), c), d.polygon([(x - 10, 560 - h), (x + w + 10, 560 - h), (x + w / 2, 500 - h)], B[0])
        for u in range(2):
            for v in range(int(h / 70)):
                d.rectangle((x + 24 + u * (w - 76), 590 - h + v * 64, x + 52 + u * (w - 76), 626 - h + v * 64), "#f4e3b0")
    d.polygon([(1560, 560), (1580, 250), (1630, 250), (1650, 560)], "#f1f4f2"), d.rectangle((1572, 330, 1638, 380), "#c2402a"), d.rectangle((1566, 440, 1644, 490), "#c2402a"), d.rectangle((1584, 205, 1626, 250), "#f0c26a"), d.polygon([(1576, 205), (1634, 205), (1605, 168)], B[0])
    d.rectangle((0, 560, 1920, 1280), B[2])
    for i in range(7):
        d.polygon([(0, 1280)] + [(x, 590 + i * 100 + 16 * math.sin(x / 70 + i * 2)) for x in range(0, 1940, 16)] + [(1920, 1280)], tuple(int(a + (b - a) * i / 6) for a, b in zip((95, 147, 196), (18, 55, 110))))
    for x, y, e, c in ((720, 640, 1.15, "#c2402a"), (1200, 620, .85, "#f0c26a")):
        d.polygon([(x - 190 * e, y - 60 * e), (x + 210 * e, y - 80 * e), (x + 150 * e, y + 40 * e), (x - 140 * e, y + 40 * e)], c), d.rectangle((x - 60 * e, y - 150 * e, x + 60 * e, y - 62 * e), "#f1f4f2"), d.rectangle((x - 40 * e, y - 130 * e, x + 36 * e, y - 96 * e), B[0])
        d.line([(x + 110 * e, y - 70 * e), (x + 110 * e, y - 330 * e)], B[0], 10), d.polygon([(x + 104 * e, y - 320 * e), (x + 104 * e, y - 110 * e), (x - 60 * e, y - 170 * e)], "#f1f4f2"), d.line([(x - 190 * e, y - 40 * e), (x + 200 * e, y - 56 * e)], "#f1f4f2", 9)
    for i in range(17):
        poisson_(d, 130 + (i * 379) % 1680, 850 + (i * 97) % 360, r.uniform(54, 110), ("#e6eeee", "#a9c8dd", "#f0c26a", "#dce8ea")[i % 4], (B[2], B[1], "#c2402a", B[0])[i % 4])
    for i in range(0, 1920, 128):
        d.line([(i, 0), (i, 1280)], "#9fb6c2", 5), d.line([(i + 4, 0), (i + 4, 1280)], "#f8fbfa", 2)
    for j in range(0, 1280, 128):
        d.line([(0, j), (1920, j)], "#9fb6c2", 5), d.line([(0, j + 4), (1920, j + 4)], "#f8fbfa", 2)
    im.save(os.path.join(dossier, "faience.png"))


def petit(im, d, k):
    """The eight small signs, then eight bills."""
    from etals import police
    N = 512
    T = lambda x, y, mot, t, c, nom="georgiab", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
    if k < 8:
        fond, encre = NOMS[k][:2]
        im.paste(fond, (0, 0, N, N)), d.rounded_rectangle((14, 14, N - 15, N - 15), 30, None, encre, 8)
        if k == 0:
            for i, c in enumerate(("#c9566e", "#7fae8a", "#e9b45a")):
                y = 330 - i * 100
                d.chord((130 + i * 14, y - 74, 382 - i * 14, y + 50), 180, 360, c), d.rounded_rectangle((132 + i * 14, y - 10, 380 - i * 14, y + 14), 10, "#fff6ea"), d.chord((130 + i * 14, y - 46, 382 - i * 14, y + 66), 0, 180, c)
            T(256, 446, "Macarons", 66, encre, "georgiaz")
        elif k == 1:
            d.rectangle((126, 170, 386, 360), encre), d.rectangle((110, 140, 402, 200), encre), d.rectangle((238, 140, 274, 360), "#5b1420")
            for e in (-1, 1):
                d.ellipse((256 + e * 56 - 50, 76, 256 + e * 56 + 50, 140), None, encre, 18)
            T(256, 430, "CHOCOLATS", 60, encre)
        elif k == 2:
            theiere_(d, 262, 220, 128, encre, "#e9b7b0"), T(256, 424, "Tea & Scones", 62, encre, "georgiaz")
        elif k == 3:
            broche_(d, 256, 200, 140, "#f0a04a"), T(256, 440, "À TOUTE HEURE", 66, encre, "impact")
        elif k == 4:
            verre_(d, 256, 220, 140, "#39d6d0", encre, 0), T(256, 436, "COCKTAILS", 66, encre, "bahnschrift")
        elif k == 5:
            # (A bunch.)
            for j in range(5):
                for i in range(5 - j):
                    d.ellipse((256 + (i - (4 - j) / 2) * 62 - 32, 130 + j * 52 - 32, 256 + (i - (4 - j) / 2) * 62 + 32, 130 + j * 52 + 32), encre)
            d.line([(256, 100), (270, 50)], encre, 14), T(256, 442, "VINS", 90, encre)
        elif k == 6:
            for i, c in enumerate(("#d8421e", "#f0a81e", "#d8421e", "#8fbf3f", "#f0a81e")):
                d.ellipse((90 + i * 66, 150 + (i % 2) * -46, 190 + i * 66, 250 + (i % 2) * -46), c)
            d.polygon([(70, 220), (442, 220), (400, 350), (112, 350)], "#c98a4a")
            for j in range(3):
                d.line([(80 + j * 12, 252 + j * 32), (432 - j * 12, 252 + j * 32)], "#8a5a24", 8)
            T(256, 424, "PRIMEUR", 74, encre, "ariblk")
        else:
            poisson_(d, 256, 220, 190, encre, "#7fb0c8"), T(256, 424, "POISSONS", 66, encre, "ariblk")
        return
    k -= 8
    if k == 0:
        im.paste("#f7dfe0", (0, 0, N, N)), T(256, 74, "Entremets du mois", 48, "#7a2236", "georgiaz"), d.chord((110, 150, 402, 480), 180, 360, "#c9566e"), d.rectangle((90, 316, 422, 344), "#e9b45a"), d.ellipse((230, 120, 282, 172), "#a81f36"), d.chord((150, 180, 250, 300), 190, 260, "#f0a8b4")
        T(256, 420, "framboise, rose, litchi", 38, "#7a2236", "georgiaz")
    elif k == 1:
        im.paste("#1f0d08", (0, 0, N, N))
        for j in range(4):
            for i in range(6):
                d.rounded_rectangle((60 + i * 66, 120 + j * 66, 118 + i * 66, 178 + j * 66), 8, "#6b3a1c", "#a8683a", 5)
        d.polygon([(330, 110), (470, 110), (470, 260), (420, 230), (390, 250), (360, 190)], "#1f0d08"), T(256, 62, "72 % DE BONHEUR", 48, "#e2ae54"), T(256, 440, "goûtez, c'est gratuit", 40, "#e2ae54", "georgiaz")
    elif k == 2:
        im.paste("#cfe0d6", (0, 0, N, N)), theiere_(d, 262, 250, 120, "#8a3a4a", "#f3dcd6"), T(256, 70, "FIVE O'CLOCK", 58, "#7c2433"), T(256, 440, "every hour, really", 48, "#7c2433", "georgiaz")
    elif k == 3:
        im.paste("#141414", (0, 0, N, N)), broche_(d, 150, 230, 130, "#ff9a1f"), T(350, 170, "SAUCE", 88, "#fff0b8", "impact"), T(350, 264, "BLANCHE", 82, "#fff0b8", "impact"), T(256, 440, "JUSQU'À 5 H", 84, "#ff9a1f", "impact")
    elif k == 4:
        im.paste("#0d0b22", (0, 0, N, N))
        for i in range(3):
            verre_(d, 112 + i * 144, 250, 84, ("#ff4fa0", "#ffb03a", "#39d6d0")[i], "#f4f0ff", i)
        T(256, 74, "HAPPY HOUR", 70, "#ff5fb0", "bahnschrift"), T(256, 434, "23 H 45 - 0 H 45", 54, "#39d6d0", "bahnschrift")
    elif k == 5:
        im.paste("#e9ddc4", (0, 0, N, N)), d.ellipse((130, 110, 382, 362), "#5c1222"), d.ellipse((150, 130, 362, 342), None, "#e9ddc4", 5), T(256, 236, "ROUGE", 58, "#e9ddc4"), T(256, 60, "Foire aux vins", 60, "#5c1222", "georgiaz"), T(256, 432, "six achetés, sept bus", 42, "#5c1222", "georgiaz")
    elif k == 6:
        im.paste("#f0a81e", (0, 0, N, N)), d.ellipse((96, 110, 416, 400), "#1f6a35"), d.ellipse((116, 128, 396, 382), "#e8f0c0"), d.ellipse((130, 140, 382, 370), "#d8322a")
        for i in range(12):
            a = TAU * i / 12
            d.ellipse((256 + 80 * math.cos(a) - 7, 255 + 74 * math.sin(a) - 11, 256 + 80 * math.cos(a) + 7, 255 + 74 * math.sin(a) + 11), "#20140f")
        T(256, 62, "MÛR À POINT", 72, "#23401f", "impact"), T(256, 452, "2 POUR 3.00", 72, "#23401f", "impact")
    else:
        im.paste("#0e3b6b", (0, 0, N, N))
        for i in range(5):
            poisson_(d, 256 + (i % 2) * 40 - 20, 176 + i * 58, 118, ("#f1f7f5", "#7fb0c8", "#f0c26a")[i % 3], ("#7fb0c8", "#f1f7f5", "#c2402a")[i % 3])
        T(256, 68, "CRIÉE", 100, "#ffd45e", "ariblk"), T(256, 470, "tous les matins, 6 h", 38, "#f1f7f5", "georgiaz")


# ---------------------------------------------------------------- in Blender

def modeler(o):
    # The tools of etals.modeler, of etals_table and of etals_cafe become the names of this module.
    import etals_cafe as C
    import etals_table as T
    for d in (o, vars(T), vars(C)):
        globals().update({k: v for k, v in d.items() if not k.startswith("_") and k not in ICI_})
    # (Two of them bear this name.)
    globals()["pot_carton"] = o["gobelet"]
    images_faites.clear()
    MODULES.clear()
    MODULES.update(
        patisserie=dict(mur=[pat_etagere, pat_miroir], comptoir=[pat_froid], vitrine=[pat_montees, pat_boites], plafond=[pat_lustre], vendeur=[pat_chef]),
        chocolatier=dict(mur=[cho_boites, cho_tiroirs], comptoir=[cho_comptoir], vitrine=[cho_tablettes, cho_coffrets], plafond=[cho_lanternes], vendeur=[cho_dame]),
        salondethe=dict(mur=[the_boites, the_cadres], comptoir=[the_comptoir], vitrine=[the_table, the_theieres], plafond=[the_abatjour], vendeur=[the_vieille]),
        grill=dict(mur=[gri_friteuse, gri_etagere], comptoir=[gri_comptoir], vitrine=[gri_plateau, gri_sauces], plafond=[gri_lampes], vendeur=[gri_cuisinier]),
        cocktails=dict(mur=[coc_bouteilles, coc_niche], comptoir=[coc_comptoir], vitrine=[coc_verres, coc_seau], plafond=[coc_pendus], vendeur=[coc_barman]),
        caveavin=dict(mur=[cav_croisillons, cav_debout], comptoir=[cav_comptoir], vitrine=[cav_caisses, cav_carafe], plafond=[cav_roue], vendeur=[cav_caviste]),
        primeur=dict(mur=[pri_gradins, pri_bocaux], comptoir=[pri_pyramide], vitrine=[pri_cagettes, pri_gros], plafond=[pri_bache], vendeur=[pri_marchand]),
        poissonnerie=dict(mur=[poi_etagere, poi_aquarium], comptoir=[poi_glace], vitrine=[poi_crustaces, poi_huitres], plafond=[poi_filet], vendeur=[poi_marin]),
        superette=dict(mur=[anc_rayon, anc_froid], comptoir=[anc_caisse], vitrine=[anc_cartons], plafond=[anc_plafonnier]),
        burger=dict(mur=[bur_cuisine], comptoir=[bur_comptoir], vitrine=[bur_plateau], plafond=[bur_plafond], vendeur=[bur_equipier]),
        boulangerie=dict(mur=[bou_pains], comptoir=[bou_vitre], vitrine=[bou_pyramide], plafond=[bou_lampes], vendeur=[bou_boulanger]),
        pub=dict(mur=[pub_bar], comptoir=[pub_comptoir], vitrine=[pub_pintes], plafond=[pub_vitrail], vendeur=[pub_patron]),
        diner=dict(mur=[din_mur], comptoir=[din_comptoir], vitrine=[din_shakes], plafond=[din_auvent], vendeur=[din_serveuse]),
        pizzeria=dict(mur=[piz_mur], comptoir=[piz_comptoir], vitrine=[piz_pizzas], plafond=[piz_pendus], vendeur=[piz_pizzaiolo]),
        brasserie=dict(mur=[bra_mur], comptoir=[bra_zinc], vitrine=[bra_table], plafond=[bra_globes], vendeur=[bra_garcon]),
        cremerie=dict(mur=[cre_mur], comptoir=[cre_froid], vitrine=[cre_meules], plafond=[cre_jambons], vendeur=[cre_boucher]))
    return [pendu(f) for f in (patisserie, chocolatier, salondethe, grill, cocktails, caveavin, primeur, poissonnerie)]


images_faites = []
OR_, CREME_, NOIR2, ACIER = (.78, .53, .20), (.74, .69, .59), (.022, .023, .025), (.55, .56, .57)
PALETTES = dict(
    patisserie=dict(mur=(.66, .36, .36), bois=(.74, .66, .58), accent=(.62, .16, .24), metal=OR_, lueur=(1, .78, .58)),
    chocolatier=dict(mur=(.13, .030, .022), bois=(.105, .038, .018), accent=(.48, .030, .040), metal=OR_, lueur=(1, .62, .30)),
    salondethe=dict(mur=(.05, .13, .12), bois=(.70, .64, .52), accent=(.52, .10, .15), metal=OR_, lueur=(1, .74, .46)),
    grill=dict(mur=(.70, .68, .62), bois=(.46, .025, .018), accent=(.80, .36, .03), metal=ACIER, lueur=(1, .30, .06)),
    cocktails=dict(mur=(.022, .022, .060), bois=(.050, .018, .030), accent=(.85, .06, .36), metal=OR_, lueur=(1, .16, .50)),
    caveavin=dict(mur=(.30, .235, .17), bois=(.20, .080, .030), accent=(.30, .015, .035), metal=(.10, .09, .085), lueur=(1, .62, .30)),
    primeur=dict(mur=(.055, .19, .095), bois=(.50, .31, .14), accent=(.72, .10, .05), metal=ACIER, lueur=(1, .82, .52)),
    poissonnerie=dict(mur=(.045, .17, .34), bois=(.62, .66, .66), accent=(.70, .13, .04), metal=ACIER, lueur=(.62, .88, 1)))


def fichier_():
    if not images_faites:
        subprocess.run([os.environ["ETALS_PYTHON"], "-W", "ignore", os.path.abspath(__file__), tmp], check=True)
        images_faites.append(1)


def image(k, x, y, z, w, h, brille=0.0, tilt=0.0, turn=0.0, penche=0.0, ep=.004):
    """One of the sixty-four of `images`, its left foot there."""
    fichier_()
    me = boite(w, ep, h, "mat", 0)
    me.materials[0] = papier(brille, "gourmand.png")
    a = objet(me, (x + w / 2, y, z), BLANC, k)
    a.rotation_euler = (tilt, penche, turn)
    return a


def tableau(nom, x0, x1, y, z0, z1, u0=0.0, u1=1.0, v0=0.0, v1=1.0, brille=0.0):
    """A whole picture, or a part of it."""
    fichier_()
    me = maille([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], ["mat"])
    for l, q in zip(me.uv_layers[0].data, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        l.uv = q
    me.materials[0] = papier(brille, nom)
    return objet(me, (0, 0, 0), BLANC, 56)


def autour(k, x, y, z, R, h, a0=200.0, a1=340.0):
    fichier_()
    me = tole(1, 1, lambda s, t: (R * math.cos(math.radians(a0 + (a1 - a0) * s)), R * math.sin(math.radians(a0 + (a1 - a0) * s)), h * t), "mat", (14, 2))
    me.materials[0] = papier(0.0, "gourmand.png")
    return objet(me, (x, y, z), BLANC, k)


def ton(r, c, e=.12):
    return clair(c, r.uniform(1 - e, 1 + e))


def dos(x0, c, mat="mat", x1=None):
    """The wall itself, behind a column."""
    bloc(x0, x1 or x0 + 1, 1.41, 1.46, 0, 3.2, c, mat, 0)


def filons(nom, v, ech, large, rough=.16):
    """Stone with thin veins: where the noise crosses its middle."""
    neuf = not bpy.data.materials.get(nom)
    m = veine(nom, v, ech, large, 0, rough, 0, (1, 1, 1.7))
    if neuf:
        t = m.node_tree
        n, w = [[q for q in t.nodes if q.type == k][0] for k in ("TEX_NOISE", "MAP_RANGE")]
        a, b = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMath")
        a.operation, b.operation, n.inputs["Distortion"].default_value = "SUBTRACT", "ABSOLUTE", 1.4
        a.inputs[1].default_value = .5
        t.links.new(n.outputs[0], a.inputs[0]), t.links.new(a.outputs[0], b.inputs[0]), t.links.new(b.outputs[0], w.inputs["Value"])
    return m


def marbre(x0, x1, y0, y1, z0, z1, c, v=(.88, .70, .62), nom="marbre_r"):
    habille(bloc(x0, x1, y0, y1, z0, z1, c, "laque", .006), filons(nom, v, 1.7, .016))


def tablette(x0, x1, z, y0, y1, c, mat="bois", lueur_=None, ep=.03):
    bloc(x0, x1, y0, y1, z - ep, z, c, mat, .006)
    if lueur_:
        bloc(x0 + .03, x1 - .03, y0 + .015, y0 + .028, z - ep - .011, z - ep - .001, lueur_, "neon", 0)


def placard(x0, x1, p, h=.92, y=1.02, dessus_=None, portes=2, c=None):
    """A low cupboard: panels in their mouldings, knobs, a top."""
    c = c or p["bois"]
    bloc(x0, x1, y, 1.42, .07, h - .04, c, "laque", .006), bloc(x0, x1, y + .03, 1.42, 0, .07, clair(c, .4), "laque", 0)
    w = (x1 - x0) / portes
    for i in range(portes):
        a, b = x0 + i * w + .025, x0 + (i + 1) * w - .025
        bloc(a, b, y - .014, y, .12, h - .08, clair(c, 1.08), "laque", .007), bloc(a + .05, b - .05, y - .017, y - .012, .19, h - .15, clair(c, .72), "laque", .003), bloc(a + .062, b - .062, y - .024, y - .014, .202, h - .162, clair(c, 1.02), "laque", .008)
        boul(b - .030 if i % 2 == 0 else a + .030, y - .028, h * .55, .013, p["metal"], "chrome")
    if dessus_:
        dessus_(x0, x1, y - .04, 1.42, h - .04, h)
    else:
        bloc(x0, x1, y - .04, 1.42, h - .04, h, clair(c, 1.15), "laque", .010)


def corniche(x0, x1, c, y=1.16, z=3.0, metal=None):
    """Mouldings under the ceiling."""
    for a, b, d in ((.0, .06, .10), (.06, .13, .05), (.13, .2, 0)):
        bloc(x0, x1, y + d, 1.42, z + a, z + b + .002, c, "laque", .008)
    if metal:
        bloc(x0, x1, y + .092, y + .104, z + .004, z + .018, metal, "chrome", .003)


def fronton(mot, x, z, w, h, c, encre, y=1.10, nom="georgiab", t=.17, mat="laque", metal=None):
    """The name of what is sold here, on a board."""
    bloc(x - w / 2, x + w / 2, y, y + .06, z - h / 2, z + h / 2, c, "laque", .015)
    if metal:
        cadre(x - w / 2 + .02, x + w / 2 - .02, z - h / 2 + .02, z + h / 2 - .02, y, metal, .014)
    lettres(mot, x, y - .008, z, t, encre, mat, nom, 0, .006)


def vin(x, y, z, k=0, c=(.035, .10, .04), e=1.0, cire=(.30, .015, .03), champ=False):
    """A bottle that stands, its label."""
    q = 1.18 if champ else 1
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.033 * q, 0), (.037 * q, .004), (.037 * q, .175), (.032 * q, .20), (.016, .235 + .02 * champ), (.0135, .29), (.0135, .30)], c, "laque", 26), rond(0, 0, .245 + .01 * champ, [(.0165, 0), (.0150, .052), (.0165, .054), (.0165, .070), (.012, .073)], cire, "laque", 20)
        autour(16 + k % 8, 0, 0, .055, .0376 * q, .085)


def culot(r, x, y, z, R=.040, c=None):
    """The foot of a bottle that lies, towards the street."""
    c = c or r.choice([(.030, .085, .035), (.045, .10, .03), (.10, .030, .025), (.16, .11, .02), (.025, .045, .035)])
    rond(x, y, z, [(R, 0), (R * 1.0, .012), (R * .86, .020), (R * .62, .016), (R * .30, -.004), (.001, -.008)], c, "laque", 22, math.pi / 2)
    if r.random() < .55:
        boul(x - R * .35, y - .016, z + R * .5, (R * .16, .004, R * .10), clair(c, 5), "laque")


def coupette(x, y, z, c, e=1.0, sorte=0, orne=None):
    """A cocktail: a cone, a coupe or a tall glass; a slice, a cherry, a twist."""
    with groupe(x, y, z, e=e):
        if sorte == 2:
            habille(rond(0, 0, 0, [(.030, 0), (.034, .004), (.037, .15), (.036, .152)], BLANC), cristal()), habille(rond(0, 0, .010, [(.028, 0), (.0335, .118), (.001, .119)], c, "laque", 28), matiere("elixir", .15, brille=.45))
            tube([(.004, 0, .03), (.034, -.01, .205)], .0035, (.78, .74, .66), "laque", 8), boul(-.012, -.018, .125, .012, (.75, .82, .85))
            h = .155
        else:
            prof = [(.030, 0), (.028, .003), (.004, .008), (.0035, .085)] + ([(.054, .148), (.056, .150)] if sorte == 0 else [(.030, .093), (.048, .112), (.053, .140), (.052, .142)])
            habille(rond(0, 0, 0, prof, BLANC, n=36), cristal()), habille(rond(0, 0, .088, [(.003, 0), (.044, .049), (.001, .050)] if sorte == 0 else [(.012, .006), (.042, .022), (.049, .044), (.001, .045)], c, "laque", 32), matiere("elixir", .15, brille=.45))
            h = .148
        if orne:
            rond(.040, -.006, h - .002, [(.021, 0), (.021, .005), (.001, .005)], orne, "laque", 24, math.pi / 2), rond(.040, -.012, h - .002, [(.017, 0), (.017, .001), (.001, .001)], clair(orne, 1.5), "laque", 24, math.pi / 2)
        else:
            boul(-.016, -.012, h - .002, .010, (.50, .01, .02)), tube([(-.040, -.012, h + .010), (.030, -.012, h - .012)], .0022, OR_, "chrome", 6)


def boite_or(r, x, y, z, e=1.0, c=None, ruban=OR_):
    """A box with its bow."""
    c = c or r.choice([(.10, .030, .018), (.48, .03, .04), (.72, .64, .50), (.05, .10, .10)])
    sculpte("cadeau", x, y, z, e, r.uniform(-.12, .12), c={"boite": c, "couvercle": clair(c, 1.25), "tissu": ruban})


def tour_macarons(r, x, y, z, R=.10, H=.42, cs=None):
    """A cone of them, each leaning on it."""
    cs = cs or [(.72, .28, .36), (.40, .56, .32), (.78, .62, .28), (.50, .36, .58), (.78, .70, .58), (.30, .14, .07)]
    rond(x, y, z, [(R * .7, 0), (R * .6, .008), (.014, .016), (.014, .05), (R * 1.25, .058), (R * 1.3, .066), (.001, .066)], OR_, "chrome", 44), rond(x, y, z + .06, [(R, 0), (R * .2, H - .02), (.001, H)], (.76, .68, .60), "mat", 32)
    n, k0 = max(3, round(H / .056)), r.randrange(6)
    for j in range(n):
        q = R * (1 - .80 * j / n) + .010
        m = max(3, round(TAU * q / .056))
        for i in range(m):
            a = -math.pi / 2 + TAU * (i + .5 * (j % 2)) / m
            if math.sin(a) < .35:
                c = cs[(j + k0 + (i % 2) * (k0 % 2)) % len(cs)]
                sculpte("macaron", x + q * math.cos(a), y + q * math.sin(a), z + .072 + j * H / n, 1.0, a + math.pi / 2, .30, {"coques": ton(r, c), "collerettes": clair(c, .85)})
    boul(x, y, z + .065 + H, .018, (.62, .05, .10))


def entremets(r, x, y, z, sorte, e=1.0):
    """What a great pastry cook sets in his case."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.062, 0), (.062, .004), (.001, .004)], OR_, "chrome", 36)
        if sorte == "dome":
            c = r.choice([(.50, .015, .05), (.62, .30, .04), (.10, .030, .012), (.42, .52, .18), (.70, .46, .48)])
            rond(0, 0, .004, [(.056, 0), (.055, .014), (.048, .038), (.030, .054), (.001, .060)], c, "laque", 40), rond(0, 0, .002, [(.060, 0), (.060, .008), (.054, .010)], (.55, .30, .09), "mat", 36)
            boul(0, -.004, .066, .009, (.60, .02, .05)), boul(.012, -.008, .064, .006, OR_, "chrome"), prisme([(-.020, .060), (-.002, .062), (-.012, .100)], -.004, -.001, (.10, .034, .014), "laque", .001)
        elif sorte == "buche":
            c, d = r.choice([((.10, .030, .012), (.74, .62, .44)), ((.70, .30, .34), (.78, .70, .62)), ((.74, .68, .58), (.50, .28, .10))])
            for i in range(3):
                bloc(-.075, .075, -.032, .032, .004 + i * .016, .020 + i * .016, d if i % 2 else c, "laque", .005)
            for i in range(5):
                boul(-.058 + i * .029, -.006, .060, (.013, .013, .012), clair(d, 1.05), "mat"), boul(-.058 + i * .029, -.006, .073, .005, c)
        elif sorte == "couronne":
            bagel(r, 0, .02, .030, .056, .95, (.58, .30, .09), (.52, .30, .13))
        elif sorte == "charlotte":
            for i in range(20):
                a = TAU * i / 20
                rond(.050 * math.cos(a), .050 * math.sin(a), .004, [(.0085, 0), (.0085, .050), (.006, .057), (.001, .059)], ton(r, (.74, .54, .28)), "mat", 10)
            tube([(.060 * math.cos(TAU * i / 30), .060 * math.sin(TAU * i / 30), .026) for i in range(31)], .005, (.62, .10, .18), "tissu", 6)
            for i in range(9):
                boul(.030 * math.cos(i * 2.4) * (i > 0), .030 * math.sin(i * 2.4) * (i > 0), .064, .011, r.choice([(.55, .015, .035), (.10, .02, .12), (.60, .06, .02)]))
        else:
            with groupe(0, .01, .024, tilt=.62):
                tarte(r, 0, 0, 0, .062)


SUCRES = ("dome", "buche", "couronne", "charlotte", "tarte")


def vitre(x0, x1, y, z0, z1):
    habille(bloc(x0, x1, y, y + .006, z0, z1, BLANC, "laque", 0), cristal())


def lampes_bas(x0, c=(1, .86, .68), e=8, z=1.2):
    """So that what is low in the window shows."""
    for q in (.28, .76):
        lueur(x0 + q, -.35, z, c, e, .15)


# ---- The pastry shop.

def pat_haut(x0, x1, p):
    marbre(x0, x1, 1.40, 1.46, .9, 3.2, p["mur"]), corniche(x0, x1, p["bois"], metal=p["metal"])


def pat_etagere(r, x0, p):
    pat_haut(x0, x0 + 1, p), placard(x0 + .02, x0 + .98, p, dessus_=lambda a, b, c, d, e, f: marbre(a, b, c, d, e, f, p["mur"]))
    x = x0 + .5
    prisme(arche(x, 1.0, .86, 1.86), 1.385, 1.40, clair(p["bois"], 1.1), "laque", 0)
    tube([(x - .43, 1.37, 1.0)] + [(a, 1.37, c) for a, _, c in reversed(cercle(x, 0, 2.43, .43, 0, 180, 30))] + [(x + .43, 1.37, 1.0)], .014, p["metal"], "chrome", 12), lueur(x, 1.0, 2.55, p["lueur"], 2.5, .08)
    for z in (1.40, 1.80, 2.20):
        tablette(x0 + .08, x0 + .92, z, 1.12, 1.40, (.62, .66, .64), "laque", p["lueur"], .014)
        for q in (.12, .88):
            tube([(x0 + q, 1.38, z - .10), (x0 + q, 1.14, z - .016)], .006, p["metal"], "chrome")
    lots = ["tour", "boites", "gateau", "sucres", "bocaux"]
    r.shuffle(lots)
    for z, lot in zip((.92, 1.40, 1.80, 2.20), lots):
        if lot == "tour":
            for q, h in ((.24, .24), (.50, .29), (.76, .24)):
                tour_macarons(r, x0 + q, 1.24, z, .068, h * (.72 if z > .92 else 1))
        elif lot == "boites":
            for q in range(3):
                boite_or(r, x0 + .22 + q * .27, 1.26, z, 1.0, r.choice([p["accent"], p["bois"], p["mur"]]), p["metal"])
            boite_or(r, x0 + .36, 1.27, z + .125, .85, p["accent"], p["bois"])
        elif lot == "gateau":
            for q in (.28, .72):
                presentoir(r, x0 + q, 1.25, z, "gateau", .115, .05, z == .92)
        elif lot == "sucres":
            for q in range(5):
                entremets(r, x0 + .18 + q * .16, 1.24, z, r.choice(SUCRES), 1.15)
        else:
            for q in range(6):
                c = r.choice([(.70, .30, .36), (.42, .56, .34), (.76, .60, .28), (.52, .40, .60)])
                rond(x0 + .18 + q * .128, 1.26, z, [(.048, 0), (.050, .01), (.050, .15), (.040, .17)], c, n=26), rond(x0 + .18 + q * .128, 1.26, z + .168, [(.046, 0), (.046, .02), (.012, .028), (.012, .045), (.001, .05)], p["metal"], "chrome", 26)


def pat_miroir(r, x0, p):
    pat_haut(x0, x0 + 1, p), placard(x0 + .02, x0 + .98, p, dessus_=lambda a, b, c, d, e, f: marbre(a, b, c, d, e, f, p["mur"]))
    x = x0 + .5
    for q in (.09, .91):
        # Pilasters, fluted.
        bloc(x0 + q - .07, x0 + q + .07, 1.30, 1.42, .92, 1.0, p["bois"], "laque", .010), bloc(x0 + q - .07, x0 + q + .07, 1.28, 1.42, 2.84, 2.98, p["bois"], "laque", .012), rond(x0 + q, 1.36, 2.80, [(.05, 0), (.075, .04)], p["metal"], "chrome", 32)
        for k in range(5):
            rond(x0 + q - .046 + k * .023, 1.35, 1.0, [(.0125, 0), (.0125, 1.80)], clair(p["bois"], 1.06), "laque", 12)
    # An oval glass in gilt, a wreath of sugar flowers over it, lamps.
    objet(tourne([(.30, 0), (.30, .01), (.001, .012)], ["chrome"], 52), (x, 1.375, 2.16), (.62, .56, .54), tilt=math.pi / 2, scale=(.92, 1.42, 1))
    for q, e in ((.300, .020), (.268, .007)):
        tube([(x + .92 * q * math.cos(TAU * k / 60), 1.355, 2.16 + 1.42 * q * math.sin(TAU * k / 60)) for k in range(61)], e, p["metal"], "chrome", 12)
    for k in range(9):
        a = math.pi * (.18 + .64 * k / 8)
        for j in range(5):
            boul(x + .285 * math.cos(a) + .022 * math.cos(TAU * j / 5), 1.33, 2.16 + 1.42 * .305 * math.sin(a) + .022 * math.sin(TAU * j / 5), (.017, .010, .017), clair(r.choice([p["accent"], p["mur"], (.76, .66, .58)]), 1.1))
        boul(x + .285 * math.cos(a), 1.315, 2.16 + 1.42 * .305 * math.sin(a), .010, p["metal"], "chrome")
    for q in (.22, .78):
        globe(x0 + q, 1.22, 2.05, .055, p["lueur"], 1.38), lueur(x0 + q, 1.0, 2.05, p["lueur"], 3, .06)
    if r.random() < .5:
        boite_or(r, x - .22, 1.22, .92, 1.25, p["accent"], p["metal"]), boite_or(r, x - .21, 1.22, 1.075, 1.0, p["bois"], p["accent"]), boite_or(r, x - .22, 1.22, 1.20, .75, p["mur"], p["metal"]), tour_macarons(r, x + .20, 1.20, .92, .095, .36)
    else:
        sculpte("serviteur", x + .18, 1.20, .92, 1.0)
        for z, n, q in ((.955, 5, .10), (1.125, 4, .075), (1.275, 3, .05)):
            for k in range(n):
                entremets(r, x + .18 - q + 2 * q * k / (n - 1), 1.14, z, r.choice(SUCRES), .62)
        presentoir(r, x - .22, 1.20, .92, "gateau", .15, .10)


def pat_froid(r, x0, p):
    """The cold case, its glass bent, on a foot of marble."""
    a, b = x0 + .01, x0 + .99
    marbre(a, b, .50, 1.0, .06, .40, p["mur"]), bloc(a, b, .53, 1.0, 0, .06, p["metal"], "chrome", .004), bloc(a, b, .485, 1.0, .40, .425, p["metal"], "chrome", .006)
    for q in range(5):
        bloc(x0 + .06 + q * .18, x0 + .20 + q * .18, .492, .502, .11, .35, clair(p["mur"], 1.15), "laque", .006), bloc(x0 + .115 + q * .18, x0 + .145 + q * .18, .486, .494, .20, .26, p["metal"], "chrome", .004)
    bloc(a, b, .94, 1.0, .42, 1.06, clair(p["bois"], .8), "laque", 0), marbre(a, b, .60, 1.02, 1.06, 1.095, p["mur"]), bloc(a, b, .592, .604, 1.062, 1.092, p["metal"], "chrome", .002)
    sortes = list(SUCRES)
    r.shuffle(sortes)
    for j, z in enumerate((.43, .755)):
        tablette(a + .01, b - .01, z + .008, .50 + .06 * j, .94, (.72, .74, .72), "laque", None, .010), bloc(a + .03, b - .03, .56 + .06 * j, .572 + .06 * j, z + .285, z + .295, (1, .90, .80), "neon", 0)
        for i in range(2):
            s = sortes[(j * 2 + i) % 5]
            for v in range(2):
                for u in range(3):
                    entremets(r, x0 + .115 + i * .465 + u * .142, .62 + .06 * j + v * .15, z + .008 + v * .045, s, 1.10)
            etiquette(x0 + .26 + i * .465, .52 + .06 * j, z + .008)
        lueur(x0 + .5, .56 + .06 * j, z + .27, (1, .88, .76), 1.2, .05)
    vitre(a, b, .492, .425, 1.06)


def pat_chef(r, x0, p):
    """The pastry cook, his bag of cream over a cake."""
    personne(r, x0 + .5, 1.20, (.74, .72, .68), tablier=clair(p["accent"], .9), coiffe="toque", moustache=r.random() < .5, peau=r.choice([(.60, .38, .28), (.42, .25, .16)]), poil=(.08, .035, .015), mains=((-.10, -.34, 1.26), (.13, -.34, 1.36)), manches=.8)
    x = x0 + .50
    tube([(x + .10, .84, 1.44), (x + .06, .82, 1.36), (x - .02, .80, 1.25)], lambda t: .034 * (1 - t) ** .7 + .006, (.76, .74, .70), "tissu", 16), rond(x - .02, .80, 1.215, [(.004, 0), (.011, .04)], ACIER, "chrome", 16)
    rond(x - .06, .80, 1.095, [(.07, 0), (.10, .012), (.001, .012)], p["metal"], "chrome", 40), rond(x - .06, .80, 1.107, [(.075, 0), (.078, .01), (.078, .06), (.070, .068), (.001, .070)], (.74, .30, .36), "laque", 40)
    for k in range(9):
        q = -math.pi * k / 8
        rond(x - .06 + .058 * math.cos(q), .80 + .058 * math.sin(q), 1.174, [(.013, 0), (.014, .008), (.007, .018), (.001, .024)], (.78, .74, .66), "laque", 14)


def pat_socle(x0, p):
    marbre(x0 + .02, x0 + .98, .06, .54, .44, .50, p["mur"]), bloc(x0 + .015, x0 + .985, .052, .062, .447, .462, p["metal"], "chrome", .002), lampes_bas(x0)


def pat_montees(r, x0, p):
    pat_socle(x0, p)
    a, b = r.sample(["piecemontee", "noces", "tour"], 2)
    for q, k in ((.27, a), (.73, b)):
        rond(x0 + q, .32, .50, [(.15, 0), (.13, .012), (.03, .03), (.025, .055), (.17, .066), (.20, .074), (.001, .074)], p["metal"], "chrome", 48)
        if k == "tour":
            tour_macarons(r, x0 + q, .30, .572, .13, .52)
        elif k == "noces":
            sculpte(k, x0 + q, .32, .572, 1.0, c={"etages": r.choice([(.78, .73, .68), clair(p["mur"], 1.15), (.52, .66, .58)]), "guirlandes": clair(p["accent"], 1.2)})
        else:
            sculpte(k, x0 + q, .32, .572, .98)
    for q in range(4):
        entremets(r, x0 + .30 + q * .135, .13, .50, r.choice(SUCRES), .95)


def pat_boites(r, x0, p):
    pat_socle(x0, p)
    boite_or(r, x0 + .22, .34, .50, 1.45, p["accent"], p["metal"]), boite_or(r, x0 + .23, .34, .68, 1.15, p["bois"], p["accent"]), boite_or(r, x0 + .22, .34, .825, .85, p["mur"], p["metal"])
    sculpte("serviteur", x0 + .70, .30, .50, 1.35)
    for z, n, q in ((.545, 5, .15), (.778, 4, .11), (.98, 3, .07)):
        for k in range(n):
            entremets(r, x0 + .70 - q + 2 * q * k / (n - 1), .22, z, r.choice(SUCRES), .80)


def pat_lustre(r, x0, p):
    """A chandelier: arms of brass, globes, drops of glass."""
    x, z, n = x0 + .5, 2.72 + r.uniform(-.05, .05), r.choice((6, 8))
    tube([(x, .36, z), (x, .36, 3.2)], .008, p["metal"], "chrome"), rond(x, .36, z - .06, [(.004, 0), (.028, .02), (.034, .05), (.016, .08), (.012, .16), (.030, .19), (.010, .23)], p["metal"], "chrome", 28)
    for k in range(n):
        a = TAU * (k + .5) / n
        q = lambda d, h: (x + d * math.cos(a), .36 + d * .6 * math.sin(a), z + h)
        tube(courbe([q(.02, 0), q(.12, -.07), q(.24, -.03), q(.27, .06)], 6), .007, p["metal"], "chrome", 8), rond(*q(.27, .055), [(.012, 0), (.030, .012), (.028, .020)], p["metal"], "chrome", 20), boul(*q(.27, .115), .042, p["lueur"], "lampe")
        for j in range(3):
            boul(*q(.27, .03 - j * .026), (.006, .006, .011), (.75, .80, .82), "verre")
        tube(courbe([q(.27, .05), q(.14, -.02), q(.03, .12)], 5), .0035, (.72, .78, .80), "verre", 6)


def patisserie(r, plan):
    p = PALETTES["patisserie"]
    if plan == "fond":
        mur(p["mur"]), pat_etagere(r, 0, p), pat_miroir(r, 3, p)
        # The great niche: a shell of gilt over three tiers of marble, the cakes of a wedding.
        pat_haut(1, 3, p), placard(1.02, 2.98, p, portes=4, dessus_=lambda a, b, c, d, e, f: marbre(a, b, c, d, e, f, p["mur"]))
        prisme(arche(2, .92, 1.72, 1.96, 44), 1.36, 1.40, (.30, .075, .10), "laque", 0)
        for k in range(23):
            a = math.pi * (k + .5) / 23
            objet(tole(1, 1, lambda s, t: (2 + (.10 + .74 * t) * math.cos(a + (s - .5) * .132), 1.36 - .050 * math.sin(math.pi * s) * t ** .5, 2.02 + (.10 + .74 * t) * math.sin(a + (s - .5) * .132)), "laque", (6, 12)), (0, 0, 0), clair(p["mur"], 1.18) if k % 2 else clair(p["bois"], 1.05))
        for q, e in ((.86, .026), (.80, .009)):
            tube([(2 - q, 1.33, .92)] + [(a, 1.33, c) for a, _, c in reversed(cercle(2, 0, 2.02, q, 0, 180, 44))] + [(2 + q, 1.33, .92)], e, p["metal"], "chrome", 14)
        marbre(1.22, 2.78, 1.06, 1.36, .92, 1.02, p["mur"]), marbre(1.58, 2.42, 1.10, 1.36, 1.02, 1.20, p["mur"])
        for a, b, z in ((1.22, 2.78, 1.02), (1.58, 2.42, 1.20)):
            bloc(a - .01, b + .01, 1.05, 1.07, z - .022, z - .004, p["metal"], "chrome", .003)
        sculpte("noces", 2, 1.16, 1.20, 1.32), sculpte("piecemontee", 1.40, 1.16, 1.02, 1.04), sculpte("piecemontee", 2.60, 1.16, 1.02, 1.04)
        for q in (1.16, 2.84):
            tour_macarons(r, q, 1.02, .92, .055, .22)
        lueur(2, .8, 2.3, p["lueur"], 12, .1), lueur(1.4, .8, 1.7, p["lueur"], 4, .08), lueur(2.6, .8, 1.7, p["lueur"], 4, .08)
        fronton("Haute Pâtisserie", 2, 3.045, 1.55, .20, p["accent"], p["metal"], 1.08, "georgiaz", .135, metal=p["metal"])
    elif plan == "milieu":
        vitrine(7, 1.3)
        for x in (0, 1, 2):
            pat_froid(r, x, p)
        pat_chef(r, .95, p)
        # The till, at its end: a register of brass, boxes tied, someone who ties them.
        placard(3.04, 3.96, dict(p, bois=p["accent"]), 1.02, .56, lambda a, b, c, d, e, f: marbre(a, b, c, 1.02, e, f, p["mur"]))
        sculpte("caisse", 3.36, .74, 1.02, .82), boite_or(r, 3.78, .68, 1.02, 1.0, p["mur"], p["metal"]), boite_or(r, 3.78, .69, 1.14, .75, p["bois"], p["accent"])
        personne(r, 2.55, 1.20, (.74, .70, .66), tablier=clair(p["mur"], .9), chignon=True, poil=(.30, .10, .03), peau=(.62, .42, .33), mains=((-.18, -.36, 1.22), (.16, -.36, 1.22)), manches=.5)
        boite_or(r, 2.55, .74, 1.095, 1.15, p["bois"], p["accent"])
        for x in (.22, 1.75):
            presentoir(r, x, .78, 1.095, "gateau", .13, .08)
    else:
        pat_montees(r, 0, p), pat_boites(r, 3, p), pat_lustre(r, .1, p), pat_lustre(r, 2.9, p)


# ---- The chocolate maker.

def boiserie_(x0, x1, z0, z1, n, p, y=1.40):
    boiserie(x0, x1, z0, z1, n, p["bois"], y)
    w = (x1 - x0) / n
    for i in range(n):
        cadre(x0 + i * w + .05, x0 + (i + 1) * w - .05, z0 + .05, z1 - .05, y - .012, p["metal"], .008)


def praline(r, x, y, z, k, e=1.0):
    c = (((.115, .036, .012), (.30, .125, .045), (.78, .68, .50))[(k * 5 + k // 3) % 3])
    s = k % 5
    with groupe(x, y, z, e=e):
        if s == 0:
            rond(0, 0, 0, [(.017, 0), (.017, .008), (.011, .017), (.001, .019)], c, n=18), tube(cercle(0, 0, .0185, .006, 0, 300, 10), .0018, clair(c, 2.2), "laque", 5)
        elif s == 1:
            bloc(-.016, .016, -.016, .016, 0, .016, c, "laque", .004), tube([(-.014, -.010, .0165), (.014, .004, .0165)], .0018, clair(c, 2.6), "laque", 5), tube([(-.014, .0, .0165), (.014, .012, .0165)], .0018, clair(c, 2.6), "laque", 5)
        elif s == 2:
            boul(0, 0, .014, .0165, clair(c, .8), "mat")
        elif s == 3:
            boul(0, 0, .013, .016, OR_, "chrome")
        else:
            bloc(-.020, .020, -.012, .012, 0, .014, c, "laque", .004), boul(0, 0, .016, (.007, .005, .004), (.62, .40, .18), "mat")


def plateau_pralines(r, x0, x1, y, z, tilt=.75, d=.24, fond=None):
    """A tray that leans, its rows."""
    n, m = max(2, int((x1 - x0) / .046)), int(d / .044)
    with groupe((x0 + x1) / 2, y, z, tilt=tilt):
        w = x1 - x0
        bloc(-w / 2, w / 2, 0, d, -.012, 0, fond or OR_, "chrome" if not fond else "laque", .003)
        for j in range(m):
            k = r.randrange(30)
            for i in range(n):
                praline(r, -w / 2 + (i + .5) * w / n, (j + .5) * d / m, 0, k, 1.05)


def ballotin(r, x, y, z, e=1.0, c=None, ruban=OR_):
    """A box that is taller than wide, flaps folded in a crest, a ribbon."""
    c = c or r.choice([(.48, .03, .04), (.72, .60, .40), (.055, .022, .015), (.04, .11, .10)])
    with groupe(x, y, z, e=e, turn=r.uniform(-.15, .15)):
        prisme([(-.050, 0), (.050, 0), (.060, .095), (.040, .118), (-.040, .118), (-.060, .095)], -.032, .032, c, "laque", .005), bloc(-.008, .008, -.034, .034, 0, .119, ruban, "tissu", .001), bloc(-.058, .058, -.0335, -.0325, .046, .060, ruban, "tissu", 0)
        for s in (-1, 1):
            tube(courbe([(0, -.02, .120), (s * .026, -.024, .146), (s * .046, -.024, .134), (s * .024, -.022, .120), (0, -.02, .120)], 5), .0052, ruban, "tissu", 6)
        boul(0, -.024, .122, .008, clair(ruban, .8), "tissu")


def cho_boites(r, x0, p):
    dos(x0, p["mur"]), corniche(x0, x0 + 1, p["bois"], metal=p["metal"]), placard(x0, x0 + 1, p)
    for q in (0, .955):
        bloc(x0 + q, x0 + q + .045, 1.04, 1.42, .92, 3.0, p["bois"], "bois", .006), bloc(x0 + q + .015, x0 + q + .030, 1.032, 1.042, .98, 2.94, p["metal"], "chrome", .002)
    lots = [0, 1, 2, 3, 0, 1]
    r.shuffle(lots)
    for j, z in enumerate((.92, 1.29, 1.64, 1.99, 2.34, 2.69)):
        if j:
            tablette(x0 + .045, x0 + .955, z, 1.06, 1.41, p["bois"], "bois", p["lueur"])
        k = lots[j]
        if k == 0:
            for i in range(4):
                boite_or(r, x0 + .15 + i * .232, 1.24, z, .92)
                if j < 5 and i % 2 == r.randrange(2):
                    boite_or(r, x0 + .15 + i * .232, 1.25, z + .113, .68)
        elif k == 1:
            for i in range(7):
                ballotin(r, x0 + .11 + i * .13, 1.20, z, 1.12)
                ballotin(r, x0 + .16 + i * .12, 1.33, z, 1.55) if i < 6 else None
        elif k == 2:
            for i in range(8):
                q = 8 + (i // 2 + j * 3) % 8
                image(q, x0 + .07 + i * .108, 1.24 - .02 * (i % 2), z, .098, .19, ep=.02), image(q, x0 + .07 + i * .108, 1.17, z, .098, .11, ep=.02) if i % 3 else None
        else:
            for i in range(5):
                x, c = x0 + .145 + i * .178, r.choice([(.62, .30, .34), (.12, .040, .015), (.74, .62, .42), (.32, .14, .05), (.40, .52, .36)])
                habille(rond(x, 1.22, z, [(.070, 0), (.074, .01), (.074, .17), (.055, .20), (.055, .215)], BLANC, n=36), cristal()), rond(x, 1.22, z + .212, [(.060, 0), (.060, .018), (.020, .030), (.018, .045), (.001, .05)], p["metal"], "chrome", 30)
                for u in range(46):
                    a, q = r.uniform(math.pi, TAU), r.uniform(.036, .058)
                    boul(x + q * math.cos(a), 1.22 + q * math.sin(a), z + .018 + r.random() * .135, (.015, .013, .012), ton(r, c))


def cho_tiroirs(r, x0, p):
    dos(x0, p["mur"]), corniche(x0, x0 + 1, p["bois"], metal=p["metal"])
    bloc(x0, x0 + 1, 1.10, 1.42, 0, 1.96, clair(p["bois"], .7), "bois", 0), bloc(x0, x0 + 1, 1.06, 1.42, 0, .10, clair(p["bois"], .5), "bois", .006)
    n, m = 4, 7
    w, h = .95 / n, 1.82 / m
    for j in range(m):
        for i in range(n):
            a, z = x0 + .025 + i * w, .12 + j * h
            sorti = .09 if r.random() < .10 else 0
            bloc(a + .008, a + w - .008, 1.084 - sorti, 1.12, z + .008, z + h - .008, ton(r, clair(p["bois"], 1.25), .16), "bois", .007), bloc(a + .024, a + w - .024, 1.079 - sorti, 1.088, z + .026, z + h - .026, clair(p["bois"], .9), "bois", .004)
            bloc(a + w / 2 - .046, a + w / 2 + .046, 1.070 - sorti, 1.080, z + h * .56, z + h * .56 + .046, (.72, .64, .46), "mat", .002), cadre(a + w / 2 - .052, a + w / 2 + .052, z + h * .56 - .006, z + h * .56 + .052, 1.078 - sorti, p["metal"], .006)
            bloc(a + w / 2 - .030, a + w / 2 + r.uniform(.005, .032), 1.069 - sorti, 1.071, z + h * .56 + .019, z + h * .56 + .027, (.08, .03, .02), "mat", 0)
            rond(a + w / 2, 1.074 - sorti, z + h * .30, [(.014, 0), (.008, .008), (.016, .020), (.001, .026)], p["metal"], "chrome", 16, math.pi / 2)
    tablette(x0, x0 + 1, 2.0, 1.02, 1.41, p["bois"], "bois")
    # Over the drawers: moulds of copper on the panelling, jars, a plate of gold.
    boiserie_(x0, x0 + 1, 2.0, 3.0, 2, p)
    q = r.randrange(3)
    if q == 0:
        for i in range(3):
            x = x0 + .20 + i * .30
            rond(x, 1.20, 2.0, [(.070, 0), (.090, .02), (.095, .10), (.060, .13), (.064, .14)], (.72, .30, .13), "chrome", 40), tube(courbe([(x + .092, 1.20, 2.10), (x + .16, 1.18, 2.15), (x + .19, 1.16, 2.16)]), .010, p["metal"], "chrome")
    elif q == 1:
        sculpte("caisse", x0 + .5, 1.22, 2.0, .85)
    else:
        for i in range(4):
            ballotin(r, x0 + .17 + i * .22, 1.20, 2.0, 1.9)
    globe(x0 + .5, 1.16, 2.62, .075, p["lueur"], 1.38), lueur(x0 + .5, .95, 2.60, p["lueur"], 6, .08)


def cho_comptoir(r, x0, p):
    bloc(x0, x0 + 1, .52, 1.0, 0, .74, p["bois"], "bois", .004), bloc(x0, x0 + 1, .48, 1.0, 0, .09, clair(p["bois"], .6), "bois", .008), bloc(x0, x0 + 1, .46, 1.02, .715, .75, clair(p["bois"], 1.4), "laque", .010)
    for i in range(2):
        a = x0 + .03 + i * .48
        bloc(a, a + .46, .505, .52, .13, .68, clair(p["bois"], 1.2), "bois", .010), bloc(a + .05, a + .41, .498, .508, .18, .63, clair(p["bois"], .8), "bois", .004), cadre(a + .07, a + .39, .20, .61, .500, p["metal"], .012)
        rond(a + .23, .498, .405, [(.060, 0), (.055, .010), (.030, .006), (.022, .016), (.001, .020)], p["metal"], "chrome", 36, math.pi / 2)
    # Under glass, trays that lean; on it, what is taken away.
    for i in range(2):
        plateau_pralines(r, x0 + .035 + i * .475, x0 + .490 + i * .475, .55, .775, .80, .27)
        etiquette(x0 + .26 + i * .475, .50, .75)
    bloc(x0 + .01, x0 + .99, .58, .59, 1.028, 1.036, (1, .80, .55), "neon", 0), bloc(x0, x0 + 1, .56, 1.0, 1.045, 1.075, clair(p["bois"], 1.4), "laque", .008), bloc(x0, x0 + 1, .552, .562, 1.050, 1.070, p["metal"], "chrome", .002)
    vitre(x0 + .01, x0 + .99, .478, .75, 1.045), lueur(x0 + .5, .56, 1.01, (1, .80, .56), 1.6, .05)
    k = r.randrange(3)
    if k == 0:
        for i in range(4):
            ballotin(r, x0 + .14 + i * .14, .74, 1.075, 1.2)
        rond(x0 + .80, .72, 1.075, [(.05, 0), (.03, .02), (.025, .05), (.11, .10), (.12, .13), (.10, .115), (.001, .10)], p["metal"], "chrome", 40)
        for i in range(26):
            a, q = r.uniform(0, TAU), .085 * r.random() ** .5
            praline(r, x0 + .80 + q * math.cos(a), .72 + q * math.sin(a), 1.18 + .05 * (1 - q / .085), i, 1.1)
    elif k == 1:
        sculpte("caisse", x0 + .30, .76, 1.075, .80), boite_or(r, x0 + .74, .74, 1.075, 1.2)
    else:
        balance(x0 + .28, .66, 1.075, clair(p["accent"], 1.1), .72)
        for i in range(3):
            boite_or(r, x0 + .74, .74, 1.075 + i * .125 * (1.1 - .15 * i), 1.1 - .2 * i)


def cho_dame(r, x0, p):
    personne(r, x0 + .5, 1.22, (.70, .66, .60), tablier=(.12, .040, .022), chignon=True, peau=r.choice([(.36, .20, .13), (.60, .39, .29)]), poil=(.045, .020, .010), mains=((-.16, -.34, 1.24), (.20, -.34, 1.30)), manches=.55)
    ballotin(r, x0 + .34, .82, 1.19, 1.3, p["accent"], p["metal"]), praline(r, x0 + .705, .80, 1.345, 3, 1.4)


def cho_socle(x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .052, .062, .452, .464, p["metal"], "chrome", .002), lampes_bas(x0, (1, .82, .60), 9)


def cho_tablettes(r, x0, p):
    """Bars in stairs, a great egg, a bowl of truffles."""
    cho_socle(x0, p)
    for j in range(3):
        bloc(x0 + .05, x0 + .56, .20 + j * .10, .52, .50 + j * .09, .59 + j * .09, clair(p["bois"], 1.3), "bois", .004)
        k = r.randrange(8)
        for i in range(4):
            image(8 + (k + i) % 8, x0 + .065 + i * .124, .23 + j * .10, .59 + j * .09, .112, .22, tilt=-.12, ep=.022)
    x = x0 + .77
    rond(x, .33, .50, [(.10, 0), (.085, .02), (.05, .035), (.06, .06), (.055, .075)], p["metal"], "chrome", 44), objet(boule(.1, "laque"), (x, .33, .74), (.15, .048, .016), scale=(1.25, 1.25, 1.75))
    for k in range(4):
        a = -math.pi / 2 + (k - 1.5) * .42
        tube([(x + .127 * math.cos(b) * math.cos(a), .33 + .127 * math.cos(b) * math.sin(a), .74 + .177 * math.sin(b)) for b in [-1.3 + 2.6 * u / 20 for u in range(21)]], .0035, p["metal"], "chrome", 6)
    tube([(x + .126 * math.cos(TAU * u / 40), .33 + .126 * math.sin(TAU * u / 40), .74) for u in range(41)], .016, p["accent"], "tissu", 8)
    for s in (-1, 1):
        tube(courbe([(x, .195, .74), (x + s * .055, .18, .80), (x + s * .10, .18, .775), (x + s * .05, .185, .735), (x, .195, .74)], 6), .012, p["accent"], "tissu", 8)
    for i in range(14):
        praline(r, x0 + .60 + (i % 7) * .052, .10 + .05 * (i // 7), .50, r.randrange(5), 1.25)


def cho_coffrets(r, x0, p):
    """Boxes open towards the street, boxes tied, a bowl on its foot."""
    cho_socle(x0, p)
    for i, (q, e) in enumerate(((.24, .40), (.66, .34))):
        c = r.choice([p["accent"], (.055, .022, .015), (.70, .58, .38)])
        with groupe(x0 + q, .22, .52, tilt=.95):
            bloc(-e / 2 - .012, e / 2 + .012, -.012, .252, -.03, -.013, c, "laque", .004)
            for a in ((-e / 2 - .012, -e / 2, -.012, .252), (e / 2, e / 2 + .012, -.012, .252), (-e / 2, e / 2, -.012, 0), (-e / 2, e / 2, .240, .252)):
                bloc(*a, -.03, .022, c, "laque", .003)
        plateau_pralines(r, x0 + q - e / 2, x0 + q + e / 2, .22, .52, .95, .24, (.74, .62, .42))
    boite_or(r, x0 + .24, .44, .72, 1.3, p["accent"], p["metal"]), boite_or(r, x0 + .24, .44, .88, 1.0, (.72, .62, .46), p["accent"]), boite_or(r, x0 + .62, .44, .70, 1.15)
    x = x0 + .88
    rond(x, .28, .50, [(.06, 0), (.05, .02), (.016, .04), (.014, .20), (.08, .25), (.10, .30), (.085, .28), (.001, .27)], p["metal"], "chrome", 40)
    for i in range(34):
        a, q = r.uniform(0, TAU), .070 * r.random() ** .5
        boul(x + q * math.cos(a), .28 + q * math.sin(a), .795 + .060 * (1 - q / .07), .018, r.choice([(.10, .034, .014), (.24, .10, .035), (.70, .60, .44)]), "mat")


def cho_lanternes(r, x0, p):
    for q, h in ((.27, r.uniform(2.55, 2.75)), (.73, r.uniform(2.40, 2.60))):
        x = x0 + q
        tube([(x, .36, h + .27), (x, .36, 3.2)], .005, p["metal"], "chrome", 6), rond(x, .36, h + .17, [(.085, 0), (.09, .012), (.045, .055), (.020, .075), (.018, .10)], p["metal"], "chrome", 6), rond(x, .36, h - .02, [(.020, 0), (.075, .012), (.080, .025), (.001, .026)], p["metal"], "chrome", 6)
        for k in range(6):
            a = TAU * k / 6
            tube([(x + .076 * math.cos(a), .36 + .076 * math.sin(a), h), (x + .084 * math.cos(a), .36 + .084 * math.sin(a), h + .175)], .005, p["metal"], "chrome", 6)
        boul(x, .36, h + .085, (.045, .045, .062), p["lueur"], "lampe")


def chocolatier(r, plan):
    p = PALETTES["chocolatier"]
    if plan == "fond":
        mur(p["mur"]), cho_boites(r, 0, p), cho_tiroirs(r, 3, p)
        # The fountain in its alcove, a peacock's tail of gilt behind it.
        dos(1, p["mur"], "mat", 3), corniche(1, 3, p["bois"], metal=p["metal"]), boiserie_(1, 3, 0, .86, 4, p, 1.10), bloc(1, 3, 1.0, 1.42, .86, .92, clair(p["bois"], 1.5), "laque", .012)
        for q in (1.0, 2.90):
            bloc(q, q + .10, 1.10, 1.42, .92, 3.0, p["bois"], "bois", .012), bloc(q + .042, q + .058, 1.09, 1.10, 1.0, 2.9, p["metal"], "chrome", .002)
        bloc(1.10, 2.90, 1.385, 1.41, .92, 3.0, (.20, .022, .026), "laque", 0)
        for k in range(25):
            a = math.pi * (k + .5) / 25
            for q, e, c, m in ((.92, .046, p["metal"], "chrome"), (.60, .032, (.72, .30, .13), "chrome")):
                L = q * (1 if k % 2 == 0 else .88)
                tube([(2 + .30 * math.cos(a), 1.37, 1.36 + .30 * math.sin(a)), (2 + L * math.cos(a), 1.36, 1.36 + L * 1.28 * math.sin(a))], lambda t: .004 + e * .30 * t, c, m, 8), rond(2 + L * math.cos(a), 1.345, 1.36 + L * 1.28 * math.sin(a), [(e, 0), (e * .9, .012), (e * .45, .014), (.001, .022)], c, m, 24, math.pi / 2)
        marbre(1.55, 2.45, 1.02, 1.38, .92, 1.0, (.10, .035, .025), (.55, .36, .20), "marbre_n"), sculpte("fontaine", 2, 1.12, 1.0, 1.55), lueur(2, .7, 2.0, p["lueur"], 11, .1), lueur(2, .7, 1.2, p["lueur"], 4, .1)
        # What is dipped into it.
        for s, k in ((-1, 0), (1, 1)):
            x = 2 + s * .62
            rond(x, 1.14, .92, [(.07, 0), (.05, .02), (.02, .04), (.02, .11), (.14, .15), (.16, .17), (.001, .165)], p["metal"], "chrome", 40)
            for i in range(16):
                a, q = r.uniform(0, TAU), .115 * r.random() ** .5
                u = (x + q * math.cos(a), 1.12 + q * .5 * math.sin(a), 1.10)
                tube([u, (u[0] + (u[0] - x) * .4, u[1], 1.29)], .003, (.62, .42, .20), "mat", 5), boul(u[0] + (u[0] - x) * .3, u[1], 1.235, .021, (.60, .02, .02) if k == 0 else (.80, .74, .66), "laque" if k == 0 else "mat")
        fronton("Maître Chocolatier", 2, 3.045, 1.56, .20, (.055, .020, .012), p["metal"], 1.08, "georgiaz", .125, metal=p["metal"])
    elif plan == "milieu":
        vitrine(9, 1.3)
        for x in (0, 1, 2, 3):
            cho_comptoir(r, x, p)
        cho_dame(r, .62, p)
        personne(r, 2.95, 1.22, (.055, .030, .024), gilet=p["accent"], coiffe=None, moustache=True, peau=(.62, .40, .30), poil=(.30, .28, .26), lunettes=True, mains=((-.18, -.34, 1.26), (.20, -.30, 1.42)), manches=.95)
        plateau_pralines(r, 2.62, 2.92, .80, 1.26, .35, .10), praline(r, 3.17, .84, 1.465, 0, 1.5)
    else:
        cho_tablettes(r, 0, p), cho_coffrets(r, 3, p), cho_lanternes(r, .05, p), cho_lanternes(r, 2.95, p)


# ---- The tea room.

def the_haut(x0, x1, p, r=None):
    """Paper above, panels of wood below."""
    dos(x0, p["mur"], "mat", x1)
    u = (r.randrange(4) / 4 if r else 0)
    tableau("tenture.png", x0, x1, 1.405, 1.0, 3.2, u, u + (x1 - x0) / 4, 0, 1.0).color = (1, 1, 1, 1)
    corniche(x0, x1, p["bois"], z=3.02, metal=p["metal"])


def the_lambris(x0, x1, p):
    n = max(1, round((x1 - x0) / .5))
    bloc(x0, x1, 1.36, 1.41, 0, 1.0, p["bois"], "laque", .004), bloc(x0, x1, 1.31, 1.41, 1.0, 1.05, clair(p["bois"], 1.08), "laque", .012), bloc(x0, x1, 1.32, 1.41, 0, .14, clair(p["bois"], .9), "laque", .010)
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + .05, x0 + (x1 - x0) * (i + 1) / n - .05
        cadre(a, b, .22, .92, 1.36, clair(p["bois"], .92), .030, "laque")


def porcelaine(r, k=None):
    return ((.74, .71, .65), (.62, .30, .34), (.30, .48, .56), (.72, .60, .30), (.42, .56, .46))[r.randrange(5) if k is None else k % 5]


def assiette(x, y, z, R, c, fleur=(.55, .10, .15), tilt=-.18):
    """A plate that stands against the wall."""
    with groupe(x, y, z + R, tilt=tilt):
        rond(0, 0, 0, [(R * .5, 0), (R, .014), (R, .018), (R * .66, .010), (.001, .010)], (.76, .73, .67), n=44, tilt=math.pi / 2)
        tube(cercle(0, -.018, 0, R * .94, 0, 360, 40), R * .035, c, "laque", 6), tube(cercle(0, -.012, 0, R * .64, 0, 360, 36), R * .015, OR_, "chrome", 6)
        for k in range(5):
            a = TAU * k / 5
            boul(R * .20 * math.cos(a), -.013, R * .20 * math.sin(a), (R * .15, .003, R * .15), fleur)
        boul(0, -.016, 0, (R * .10, .003, R * .10), OR_)


def tasse_the(r, x, y, z, e=1.0, c=None):
    c = c or porcelaine(r)
    tasse(x, y, z, e, c, False), rond(x, y, z + .062 * e, [(.036 * e, 0), (.001, .001)], (.34, .11, .02), "laque", 24)


def napperon(x, y, z, R):
    rond(x, y, z, [(R, 0), (R, .003), (.001, .003)], (.76, .74, .70), "mat", 48)
    for k in range(22):
        boul(x + R * math.cos(TAU * k / 22), y + R * math.sin(TAU * k / 22), z - .004, (R * .13, R * .13, .012), (.76, .74, .70), "mat")


def scone(r, x, y, z, e=1.0):
    c = ton(r, (.66, .42, .17))
    with groupe(x, y, z, e=e):
        habille(rond(0, 0, 0, [(.034, 0), (.038, .010), (.036, .022), (.039, .030), (.033, .044), (.001, .048)], c, "mat", 26), veine("mie", (.20, .085, .03), 60, .52, .70, .75, .35))
        for _ in range(4):
            a = r.uniform(math.pi, TAU)
            boul(.036 * math.cos(a), .036 * math.sin(a), r.uniform(.012, .038), .0045, (.06, .018, .016), "mat")


def garnir(r, x, y, z, e=1.0):
    """The stand of three tiers and what goes on it: scones, small cakes, sandwiches."""
    sculpte("serviteur", x, y, z, e)
    for h, n, q, k in ((.052, 5, .105, 0), (.222, 4, .075, 1), (.372, 3, .045, 2)):
        for i in range(n):
            u = x + (-q + 2 * q * i / (n - 1)) * e
            if k == 0:
                scone(r, u, y - .06 * e, z + h * e, .78 * e)
            elif k == 1:
                for j in range(4):
                    bloc(u - .021 * e, u + .021 * e, y - .05 * e, y - .01, z + (h + j * .011) * e, z + (h + .010 + j * .011) * e, (.74, .68, .54) if j % 2 == 0 else r.choice([(.30, .46, .14), (.66, .26, .22)]), "mat", .002)
            else:
                douceur(r, u, y - .03 * e, z + h * e, ("fraise", "macaron", "religieuse")[(i + r.randrange(3)) % 3], .52 * e)


def boite_the(k, x, y, z, e=1.0):
    """A tin, its lid."""
    c = ((.030, .10, .065), (.25, .02, .035), (.018, .032, .11), (.58, .24, .025), (.72, .62, .36), (.035, .22, .13), (.40, .055, .015), (.075, .02, .042))[k % 8]
    bloc(x - .058 * e, x + .058 * e, y, y + .10 * e, z, z + .125 * e, c, "laque", .006), bloc(x - .060 * e, x + .060 * e, y - .002, y + .102 * e, z + .125 * e, z + .148 * e, clair(c, .85), "laque", .008), bloc(x - .061 * e, x + .061 * e, y - .003, y + .10 * e, z + .122 * e, z + .127 * e, OR_, "chrome", .001)
    rond(x, y + .05 * e, z + .148 * e, [(.010, 0), (.006, .008), (.010, .016), (.001, .02)], OR_, "chrome", 16), image(k % 8, x - .050 * e, y - .003, z + .010 * e, .100 * e, .104 * e, ep=.003)


def the_boites(r, x0, p):
    the_haut(x0, x0 + 1, p, r), placard(x0, x0 + 1, p, portes=2)
    for q in (0, .94):
        bloc(x0 + q, x0 + q + .06, 1.10, 1.41, .92, 2.62, p["bois"], "laque", .008)
    bloc(x0 - .0, x0 + 1, 1.06, 1.41, 2.60, 2.70, p["bois"], "laque", .015)
    k = r.randrange(8)
    for j, z in enumerate((.92, 1.27, 1.62, 1.95, 2.28)):
        if j:
            tablette(x0 + .04, x0 + .96, z, 1.10, 1.41, p["bois"], "laque", p["lueur"])
        if j == r.choice((0, 2)) or j == 0:
            for i in range(3):
                theiere(x0 + .21 + i * .29, 1.24, z, porcelaine(r), 1.05, r.choice((-1, 1)))
        elif j == 4 or r.random() < .25:
            for i in range(5):
                tasse_the(r, x0 + .16 + i * .17, 1.22, z, 1.05)
        else:
            for i in range(6):
                q = k + j * 3 + i // 2
                boite_the(q, x0 + .135 + i * .146, 1.17, z, 1.0), boite_the(q, x0 + .135 + i * .146, 1.17, z + .150, .92) if i % 3 != r.randrange(3) else None


def the_cadres(r, x0, p):
    the_haut(x0, x0 + 1, p, r), the_lambris(x0, x0 + 1, p)
    k = r.randrange(8)
    for q, z, w, h in ((.08, 1.98, .38, .46), (.56, 2.12, .32, .38), (.58, 1.66, .28, .34), (.10, 1.60, .30, .28)):
        cadre(x0 + q, x0 + q + w, z, z + h, 1.40, r.choice([p["metal"], (.12, .045, .02)]), .032), image(48 + k % 8, x0 + q + .03, 1.375, z + .03, w - .06, h - .06), bloc(x0 + q + w * .3, x0 + q + w * .7, 1.33, 1.36, z + h + .02, z + h + .035, p["metal"], "chrome", .004)
        k += 3
    # A small table of wood against the wall, a lamp, a service.
    bloc(x0 + .06, x0 + .94, 1.08, 1.38, .80, .835, (.13, .050, .022), "bois", .010), bloc(x0 + .10, x0 + .90, 1.10, 1.36, .69, .80, (.11, .042, .019), "bois", .006)
    for q in (.11, .89):
        tube(courbe([(x0 + q, 1.12, .72), (x0 + q + (.03 if q > .5 else -.03), 1.09, .52), (x0 + q, 1.12, .22), (x0 + q + (.03 if q > .5 else -.03), 1.09, .0)]), lambda t: .026 - .012 * t, (.12, .046, .020), "bois", 12)
    napperon(x0 + .55, 1.18, .836, .16), theiere(x0 + .50, 1.18, .84, porcelaine(r, 1), 1.2, 1), tasse_the(r, x0 + .72, 1.14, .84, 1.1), tasse_the(r, x0 + .84, 1.22, .836, 1.0)
    rond(x0 + .22, 1.24, .835, [(.06, 0), (.05, .02), (.018, .05), (.03, .12), (.016, .17), (.012, .26)], porcelaine(r, 2), n=32)
    rond(x0 + .22, 1.24, 1.07, [(.135, 0), (.137, .004), (.075, .17), (.073, .172)], clair(p["accent"], 1.6), "lampe", 44), lueur(x0 + .22, 1.0, 1.10, p["lueur"], 5, .08)
    for i in range(24):
        a = TAU * i / 24
        tube([(x0 + .22 + .136 * math.cos(a), 1.24 + .136 * math.sin(a), 1.072), (x0 + .22 + .136 * math.cos(a), 1.24 + .136 * math.sin(a), 1.045)], .005, p["metal"], "tissu", 5)


def the_comptoir(r, x0, p):
    bloc(x0, x0 + 1, .52, 1.0, .06, .96, p["bois"], "laque", .006), bloc(x0, x0 + 1, .50, 1.0, 0, .09, clair(p["bois"], .8), "laque", .010), bloc(x0, x0 + 1, .45, 1.04, .955, 1.0, (.14, .055, .025), "bois", .014)
    for i in range(2):
        a = x0 + .04 + i * .48
        cadre(a, a + .44, .16, .88, .520, clair(p["bois"], .92), .034, "laque")
        with groupe(a + .22, .512, .52):
            tube(cercle(0, 0, 0, .115, 0, 360, 40), .008, p["metal"], "chrome", 8), theiere(0, .035, -.075, clair(p["accent"], 1.1), .80, 1, p["metal"])
    q = [0, 1, 2, 3]
    r.shuffle(q)
    for i, k in enumerate(q[:2]):
        x = x0 + .27 + i * .47
        napperon(x, .70, 1.0, .165)
        if k == 0:
            garnir(r, x, .70, 1.003, .95)
        elif k == 1:
            presentoir(r, x, .70, 1.003, "gateau", .16, .09)
        elif k == 2:
            rond(x, .70, 1.003, [(.15, 0), (.165, .010), (.001, .008)], (.76, .73, .67), n=44)
            for j in range(13):
                a = j * 2.4
                scone(r, x + .098 * math.cos(a) * (j < 8), .70 + .085 * math.sin(a) * (j < 8), 1.012 + .042 * (j > 7) + .035 * (j > 11), 1.05)
        else:
            for j in range(3):
                boite_the(r.randrange(8), x - .13 + j * .13, .70, 1.0, 1.05)
            boite_the(r.randrange(8), x, .71, 1.157, 1.0)


def the_vieille(r, x0, p):
    """She who has kept the place for fifty years."""
    personne(r, x0 + .5, 1.20, (.40, .22, .34), tablier=(.74, .71, .66), chignon=True, lunettes=True, poil=(.62, .60, .57), peau=(.64, .43, .34), mains=((-.24, -.34, 1.26, .10), (.20, -.36, 1.36)), manches=.8)
    x = x0 + .5
    for k in range(17):
        a = math.pi + math.pi * k / 16
        boul(x + .066 * math.cos(a), 1.20 + .095 * math.sin(a), 1.445 - .030 * math.sin(math.pi * k / 16), .0078, (.78, .74, .66))
    boul(x, 1.078, 1.36, (.022, .006, .028), clair(p["accent"], 1.2)), theiere(x + .22, .80, 1.335, porcelaine(r, 0), 1.25, 1), tasse_the(r, x - .24, .80, 1.21, 1.3, porcelaine(r, 1))
    for k in range(5):
        a = TAU * k / 5
        boul(x + .22 + .026 * math.cos(a), .80 - .078, 1.405 + .026 * math.sin(a), (.017, .006, .017), clair(p["accent"], 1.3))
    boul(x + .22, .80 - .084, 1.405, (.012, .005, .012), OR_)


def the_nappe(r, x0, p, c):
    """A cloth over the sill, its hem in lace."""
    bloc(x0 + .02, x0 + .98, .10, .52, .485, .50, c, "tissu", .006), lampes_bas(x0, (1, .84, .62), 9)
    objet(tole(1, 1, lambda s, t: (x0 + .02 + .96 * s, .085 + .010 * math.sin(s * 46), .44 + .060 * t), "tissu", (120, 4)), (0, 0, 0), c)
    for k in range(20):
        boul(x0 + .044 + k * .048, .078, .447, (.025, .005, .018), (.76, .74, .69), "mat")


def the_table(r, x0, p):
    the_nappe(r, x0, p, clair(p["accent"], 1.2)), napperon(x0 + .30, .30, .50, .19), garnir(r, x0 + .30, .30, .503, 1.25)
    theiere(x0 + .72, .32, .50, porcelaine(r, 0), 1.7, -1)
    for q, e in ((.62, 1.25), (.86, 1.3)):
        tasse_the(r, x0 + q, .15, .50, e)
    rond(x0 + .91, .34, .50, [(.030, 0), (.045, .02), (.042, .06), (.034, .075)], porcelaine(r, 2), n=28)
    for j in range(6):
        bloc(x0 + .88 + .012 * j, x0 + .895 + .012 * j, .33, .35, .56 + .004 * j, .582 + .004 * j, (.78, .76, .70), "mat", .002)


def the_theieres(r, x0, p):
    """A stair of teapots, no two alike; a cake under glass."""
    the_nappe(r, x0, p, (.62, .56, .44))
    for j, (a, b) in enumerate(((.05, .56), (.12, .49))):
        bloc(x0 + a, x0 + b, .30 + j * .10, .50, .50 + j * .14, .64 + j * .14, (.12, .046, .020), "bois", .006)
    for i in range(2):
        theiere(x0 + .18 + i * .25, .19, .50, porcelaine(r, i), 1.05, 1 - 2 * i), theiere(x0 + .18 + i * .25, .35, .64, porcelaine(r, 2 + i), 1.05, 2 * i - 1)
    theiere(x0 + .305, .42, .78, porcelaine(r, 4), 1.25, 1), napperon(x0 + .77, .32, .50, .20), presentoir(r, x0 + .77, .32, .503, "gateau", .185, .15)
    for i in range(3):
        scone(r, x0 + .63 + i * .10, .13, .50, 1.05)


def the_abatjour(r, x0, p):
    """A shade of pleated cloth, its fringe; flags on a string."""
    x, z = x0 + .5 + r.uniform(-.06, .06), 2.56
    tube([(x, .36, z + .2), (x, .36, 3.2)], .006, p["metal"], "chrome", 6), habille(objet(tole(1, 1, lambda s, t: ((.235 - .135 * t ** .8) * (1 + .018 * math.cos(s * TAU * 40)) * math.cos(TAU * s), (.235 - .135 * t ** .8) * (1 + .018 * math.cos(s * TAU * 40)) * math.sin(TAU * s), .21 * t), "tissu", (240, 8)), (x, .36, z), r.choice([(.92, .52, .36), (.90, .66, .34), (.80, .40, .42)])), matiere("abat", .8, brille=.75))
    for t, q in ((0, .236), (1, .101)):
        tube([(x + q * math.cos(TAU * k / 40), .36 + q * math.sin(TAU * k / 40), z + .21 * t) for k in range(41)], .007, p["metal"], "tissu", 8)
    for k in range(40):
        a = TAU * k / 40
        tube([(x + .236 * math.cos(a), .36 + .236 * math.sin(a), z), (x + .236 * math.cos(a), .36 + .236 * math.sin(a), z - .045)], .0055, p["metal"], "tissu", 5)
    for k in range(7):
        a, b = x0 + k / 7 + .012, x0 + (k + 1) / 7 - .012
        h = lambda u: 3.02 - .10 * math.sin(math.pi * (u - x0))
        objet(maille([(a, .30, h(a)), (b, .30, h(b)), ((a + b) / 2, .30, h((a + b) / 2) - .135)], [(0, 2, 1)], ["tissu"]), (0, 0, 0), [clair(p["accent"], 1.2), (.74, .70, .60), (.10, .26, .24)][(k + r.randrange(2)) % 3])
    tube([(x0 + k / 12, .30, 3.022 - .10 * math.sin(math.pi * k / 12)) for k in range(13)], .005, (.74, .70, .60), "mat", 6)


def salondethe(r, plan):
    p = PALETTES["salondethe"]
    if plan == "fond":
        mur(p["mur"]), the_boites(r, 0, p), the_cadres(r, 3, p)
        # The hearth, its fire; the dresser's plates on the mantel; the urn of copper.
        the_haut(1, 3, p, r), the_lambris(1, 3, p)
        for q in (1.22, 2.50):
            bloc(q, q + .28, 1.12, 1.40, 0, 1.18, p["bois"], "laque", .010), bloc(q - .02, q + .30, 1.09, 1.40, 0, .12, clair(p["bois"], .92), "laque", .010), cadre(q + .03, q + .25, .18, 1.08, 1.12, clair(p["bois"], .92), .024, "laque")
        bloc(1.18, 2.82, 1.10, 1.40, 1.02, 1.22, p["bois"], "laque", .012), bloc(1.10, 2.90, 1.02, 1.41, 1.22, 1.28, (.70, .66, .58), "laque", .014)
        bloc(1.50, 2.50, 1.38, 1.41, 0, 1.02, (.035, .025, .022), "mat", 0)
        for j in range(8):
            for i in range(5):
                bloc(1.50 + i * .2 + .004, 1.70 + i * .2 - .004, 1.36, 1.38, .02 + j * .125, .137 + j * .125, ton(r, (.10, .035, .022), .3), "mat", .005)
        for k in range(9):
            tube([(1.62 + k * .095, 1.12, .14), (1.62 + k * .095, 1.12, .32)], .010, NOIR2, "metal", 8)
        bloc(1.58, 2.42, 1.10, 1.14, .13, .155, NOIR2, "metal", .004), bloc(1.58, 2.42, 1.10, 1.14, .30, .325, NOIR2, "metal", .004)
        for k in range(7):
            a = 1.68 + k * .105
            tube([(a - .10, 1.24, .20 + .03 * (k % 3)), (a + .12, 1.22, .24 + .035 * ((k + 1) % 3))], .034, (.10, .042, .022), "bois", 10)
        for k in range(17):
            a, h = 1.68 + .64 * r.random(), r.uniform(.10, .30)
            c = r.choice([(1, .30, .03), (1, .48, .06), (1, .16, .02)])
            objet(tole(1, 1, lambda s, t: (.036 * (1 - t) ** .6 * (s * 2 - 1) * (t + .35) + .02 * math.sin(t * 5 + k), .012 * math.cos((s - .5) * 3), h * t), "neon", (5, 10)), (a, 1.17 + .04 * r.random(), .27), c).data.materials[0] = tube_neon()
        lueur(2, 1.0, .42, (1, .42, .10), 9, .1)
        # On the mantel and over it.
        sculpte("samovar", 2, 1.20, 1.28, 1.12), lueur(2, .75, 1.75, p["lueur"], 7, .1)
        for s in (-1, 1):
            theiere(2 + s * .36, 1.18, 1.28, porcelaine(r, 1 if s > 0 else 2), 1.25, s), rond(2 + s * .74, 1.20, 1.28, [(.05, 0), (.04, .012), (.012, .03), (.012, .17), (.028, .18), (.028, .19)], p["metal"], "chrome", 28), rond(2 + s * .74, 1.20, 1.47, [(.012, 0), (.011, .13), (.003, .135)], (.78, .70, .54), n=16), boul(2 + s * .74, 1.19, 1.628, (.008, .008, .019), (1, .55, .15), "neon")
            boite_the(3 if s > 0 else 5, 2 + s * .57, 1.16, 1.28, .95)
        for z, n in ((2.16, 5), (2.52, 4)):
            tablette(1.20 + (2.52 == z) * .16, 2.80 - (2.52 == z) * .16, z, 1.22, 1.41, p["bois"], "laque", p["lueur"])
            for i in range(n):
                assiette(2 + (i - (n - 1) / 2) * .33, 1.33, z, .135, porcelaine(r, i + 1), r.choice([(.55, .10, .15), (.10, .22, .40), (.60, .36, .06)]))
        for i in range(8):
            tube([(1.30 + i * .20, 1.235, 2.125), (1.30 + i * .20, 1.215, 2.105)], .003, p["metal"], "chrome", 5), rond(1.30 + i * .20, 1.22, 2.035, [(.020, 0), (.036, .03), (.038, .062)], porcelaine(r), n=24)
    elif plan == "milieu":
        vitrine(8, 1.3)
        for x in (.0, 1.0, 2.0):
            the_comptoir(r, x, p)
        the_vieille(r, 1.02, p)
        # A table by the counter, someone who takes their time.
        club(3.52, .92, clair(p["accent"], .8), w=.86, h=.98)
        assis(r, 3.52, .80, .48, (.055, .075, .13), (.10, .085, .07), veste=(.16, .13, .09), long=.98, moustache=True, poil=(.36, .34, .32), peau=(.60, .39, .30), coiffe=None, mains=((-.18, -.30, .80), (.16, -.32, .98)), manches=.95)
        tasse(3.68, .40, .955, 1.1, porcelaine(r, 1), False)
        rond(3.52, .26, .0, [(.17, 0), (.05, .03), (.028, .06), (.028, .56), (.10, .60)], (.12, .046, .020), "bois", 32), rond(3.52, .26, .60, [(.30, 0), (.31, .012), (.30, .024), (.001, .025)], (.14, .055, .025), "bois", 52), napperon(3.52, .24, .626, .22)
        garnir(r, 3.42, .26, .63, .80), theiere(3.67, .20, .63, porcelaine(r, 0), .95, 1)
    else:
        the_table(r, 0, p), the_theieres(r, 3, p), the_abatjour(r, .05, p), the_abatjour(r, 2.95, p)


# ---- Meat on the spit and fries, all night.

def carreaux_(r, x0, x1, z0, z1, p, w=.10, h=.10, motif=.06):
    dos(x0, clair(p["mur"], .6), "mat", x1)
    carreaux(x0, x1, z0, z1, w, h, lambda i, j: clair(p["bois"], 1.3) if r.random() < motif else ton(r, p["mur"], .06), 1.40)


def gri_menu(k, x0, x1, z0, z1, p, y=1.30):
    bloc(x0, x1, y, y + .10, z0, z1, NOIR2, "laque", .010), tableau(f"grill{k}.png", x0 + .025, x1 - .025, y - .003, z0 + .025, z1 - .025, brille=.85), bloc(x0, x1, y - .012, y, z0 - .012, z0 + .008, p["metal"], "chrome", .003)


def meuble_inox(x0, x1, p, h=.92, y=1.0):
    bloc(x0, x1, y, 1.42, .08, h - .035, clair(p["metal"], .75), "metal", .004), bloc(x0, x1, y + .04, 1.42, 0, .08, NOIR2, "mat", 0), bloc(x0, x1, y - .03, 1.42, h - .035, h, p["metal"], "metal", .008)
    n = max(1, round((x1 - x0) / .5))
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n + .012, x0 + (x1 - x0) * (i + 1) / n - .012
        bloc(a, b, y - .012, y, .11, h - .06, clair(p["metal"], .95), "metal", .006), tube([(a + .06, y - .035, h - .13), (b - .06, y - .035, h - .13)], .009, p["metal"], "chrome", 10)


def flacon_sauce(r, x, y, z, k=None, e=1.0):
    c = ((.58, .025, .014), (.80, .52, .03), (.78, .75, .68), (.22, .36, .06), (.34, .10, .02))[r.randrange(5) if k is None else k % 5]
    rond(x, y, z, [(.030 * e, 0), (.034 * e, .006 * e), (.034 * e, .13 * e), (.026 * e, .15 * e), (.012 * e, .156 * e), (.005 * e, .20 * e), (.003 * e, .202 * e)], c, n=26)


def galette(r, x, y, z, e=1.0, tilt=.30, papier_=True):
    """A flat bread folded over meat, leaves and tomato, half in its paper."""
    with groupe(x, y, z, e=e, tilt=tilt, turn=r.uniform(-.15, .15)):
        for k in range(16):
            a = math.pi * (.10 + .80 * k / 15)
            u, v = -.078 * math.cos(a), .085 + .052 * math.sin(a)
            c = r.choice([(.40, .15, .045), (.34, .12, .035), (.20, .42, .06), (.60, .05, .02), (.76, .72, .60), (.46, .19, .06)])
            objet(boule(.02, "mat"), (u, -.012 + r.uniform(-.012, .012), v), ton(r, c), None, r.uniform(0, 6), r.uniform(-.5, .5), (r.uniform(.8, 1.2), r.uniform(.6, .9), r.uniform(.4, .9)))
        for s, d in ((-1, .032), (1, 0)):
            habille(objet(tole(1, 1, lambda a, t: ((.100 + .004 * math.sin(a * 21)) * t * math.cos(math.pi + math.pi * a), s * -.022 * (1 - t ** 4) ** .5 + d * .4 + s * -.006, .100 + (.092 * t * math.sin(math.pi + math.pi * a) + (.034 * (1 - abs(2 * a - 1) ** 2) * (1 - t) if s > 0 else .020 * (1 - t)))), "mat", (40, 10)), (0, 0, 0), (.72, .48, .22)), veine("brule", (.26, .11, .035), 26, .56, .68, .8, .2))
        if papier_:
            objet(tole(1, 1, lambda a, t: ((.106 - .022 * (1 - t)) * math.cos(math.pi + math.pi * a), -.040 + .012 * t + .004 * math.sin(a * 40 + t * 9), .008 + .078 * t + .006 * math.sin(a * 23) * t), "mat", (50, 6)), (0, 0, 0), (.76, .72, .62)), bloc(-.055, .055, -.043, -.040, .028, .040, (.55, .03, .02), "mat", 0)


def cornet_frites(r, x, y, z, e=1.0, c=(.55, .025, .015)):
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.026, 0), (.028, .004), (.050, .115), (.048, .116)], c, "laque", 28), bloc(-.028, .028, -.050, -.044, .045, .075, (.80, .56, .08), "mat", .002)
        for k in range(30):
            a, q = r.uniform(0, TAU), .040 * r.random() ** .5
            tube([(q * .7 * math.cos(a), q * .7 * math.sin(a), .06), (q * 1.45 * math.cos(a), q * 1.3 * math.sin(a), r.uniform(.145, .200))], .0062, ton(r, (.80, .48, .09)), "mat", 4)


def gri_friteuse(r, x0, p):
    """A fryer under its hood, a menu that glows."""
    carreaux_(r, x0, x0 + 1, .9, 2.30, p), bloc(x0, x0 + 1, 1.36, 1.42, 2.30, 3.2, p["bois"], "laque", 0), gri_menu(p.get("menu", r.randrange(3)), x0 + .04, x0 + .96, 2.35, 2.90, p)
    objet(maille([(x0 + .06, .86, 1.98), (x0 + .94, .86, 1.98), (x0 + .84, 1.40, 2.32), (x0 + .16, 1.40, 2.32)], [(0, 1, 2, 3)], ["metal"]), (0, 0, 0), p["metal"]), bloc(x0 + .05, x0 + .95, .85, 1.40, 1.90, 1.99, p["metal"], "metal", .008), bloc(x0 + .14, x0 + .86, .92, .96, 1.885, 1.90, (1, .86, .66), "neon", 0), lueur(x0 + .5, .9, 1.8, (1, .82, .58), 5, .1)
    for k in range(9):
        bloc(x0 + .12 + k * .086, x0 + .17 + k * .086, .845, .851, 1.915, 1.975, clair(p["metal"], .3), "mat", 0)
    s = r.choice((0, 1))
    a = x0 + (.30 if s else .70)
    sculpte("friteuse", a, 1.16, 0, .98), meuble_inox(x0 + (.60 if s else .01), x0 + (.99 if s else .40), p)
    b = x0 + (.80 if s else .20)
    # Beside it, a grill with what is on it.
    bloc(b - .18, b + .18, 1.0, 1.36, .92, 1.03, NOIR2, "metal", .010)
    for k in range(9):
        tube([(b - .165 + k * .041, 1.0, 1.04), (b - .165 + k * .041, 1.32, 1.06)], .006, p["metal"], "chrome", 6)
    for j in range(3):
        tube([(b - .15, 1.02 + j * .09, 1.065), (b + .16, 1.02 + j * .09, 1.075)], .004, p["metal"], "chrome", 6)
        for k in range(6):
            boul(b - .11 + k * .046, 1.02 + j * .09, 1.07, (.021, .019, .017), ton(r, ((.36, .12, .035), (.56, .07, .02), (.40, .16, .05), (.66, .40, .06))[(k + j) % 4]), "mat")
    bloc(b - .16, b + .16, .995, 1.002, .95, .985, (1, .20, .03), "lampe", .003)
    for k in range(3):
        x = x0 + .22 + k * .28
        tube([(x, 1.37, 1.78), (x, 1.36, 1.50)], .007, p["metal"], "chrome", 8), (rond(x, 1.35, 1.46, [(.045, 0), (.045, .010), (.001, .012)], p["metal"], "chrome", 28, math.pi / 2) if k % 2 else bloc(x - .035, x + .035, 1.35, 1.356, 1.40, 1.52, p["metal"], "chrome", .004))
    tube([(x0 + .1, 1.38, 1.78), (x0 + .9, 1.38, 1.78)], .008, p["metal"], "chrome", 8)


def gri_etagere(r, x0, p):
    """Sauces, breads in piles, cans in a cold case."""
    carreaux_(r, x0, x0 + 1, .9, 2.30, p), bloc(x0, x0 + 1, 1.36, 1.42, 2.30, 3.2, p["bois"], "laque", 0), meuble_inox(x0, x0 + 1, p)
    k = r.randrange(8)
    for i in range(3):
        bloc(x0 + .035 + i * .32, x0 + .325 + i * .32, 1.30, 1.36, 2.42, 2.78, NOIR2, "laque", .008), image(40 + (k + i * 3) % 8, x0 + .045 + i * .32, 1.295, 2.43, .27, .34, .85)
    for z, n in ((2.02, 0), (1.66, 1)):
        tablette(x0 + .02, x0 + .98, z, 1.08, 1.40, p["metal"], "metal", p["lueur"] if n else (1, .86, .66), .024)
        if n == 0:
            for i in range(9):
                flacon_sauce(r, x0 + .10 + i * .10, 1.20, z, (i // 2 + k) % 5, 1.12)
        else:
            for i in range(4):
                c = r.choice([(.60, .035, .020), (.10, .24, .08), (.74, .50, .08)])
                rond(x0 + .16 + i * .226, 1.22, z, [(.078, 0), (.080, .006), (.080, .20), (.078, .206), (.001, .206)], c, "laque", 36)
                rond(x0 + .16 + i * .226, 1.22, z + .06, [(.0808, 0), (.0808, .09)], (.76, .72, .60), "mat", 36), boul(x0 + .16 + i * .226, 1.14, z + .105, (.026, .004, .030), r.choice([(.58, .03, .02), (.20, .30, .05), (.70, .40, .06)]))
    s = r.choice((0, 1))
    a = x0 + (.02 if s else .48)
    for i in range(9):
        habille(rond(a + .24 + .006 * math.sin(i * 2), 1.16, .92 + i * .020, [(.135, 0), (.142, .008), (.135, .018), (.001, .020)], ton(r, (.70, .47, .21)), "mat", 40), veine("brule", (.26, .11, .035), 26, .56, .68, .8, .2))
    a = x0 + (.50 if s else .02)
    bloc(a, a + .48, 1.08, 1.40, .92, 1.52, NOIR2, "laque", .012), bloc(a + .03, a + .45, 1.074, 1.082, .96, 1.40, (.30, .36, .40), "laque", 0), bloc(a + .02, a + .46, 1.066, 1.078, 1.42, 1.50, p["bois"], "lampe", .004)
    for j in range(3):
        bloc(a + .03, a + .45, 1.0, 1.08, .955 + j * .15, .963 + j * .15, p["metal"], "metal", 0)
        for i in range(6):
            c = r.choice([(.55, .03, .02), (.04, .24, .40), (.78, .50, .04), (.10, .34, .14)])
            rond(a + .065 + i * .070, 1.035, .963 + j * .15, [(.026, 0), (.031, .008), (.031, .112), (.026, .122), (.001, .122)], c, "laque", 20), rond(a + .065 + i * .070, 1.035, 1.0 + j * .15, [(.0314, 0), (.0314, .028)], (.76, .74, .68), "laque", 20)
    lueur(a + .24, .95, 1.36, (.9, .95, 1), 1.5, .05)


def gri_comptoir(r, x0, p):
    """Steel, tiles in points, tubs of salad behind glass."""
    bloc(x0, x0 + 1, .52, 1.0, 0, .92, p["bois"], "laque", 0), bloc(x0, x0 + 1, .47, 1.02, .90, .94, p["metal"], "metal", .008), bloc(x0, x0 + 1, .50, .53, 0, .09, p["metal"], "metal", .004), bloc(x0, x0 + 1, .492, .502, .872, .884, p["lueur"], "neon", 0)
    for i in range(10):
        for j in range(8):
            c = ((p["mur"], p["accent"], p["mur"], clair(p["bois"], 1.4))[(i % 5 + j) % 4])
            bloc(x0 + i * .1 + .003, x0 + i * .1 + .097, .508, .522, .095 + j * .096, .188 + j * .096, ton(r, c, .06), "laque", .004)
    fonds = [("salade", (.22, .44, .07)), ("tomate", (.60, .05, .02)), ("oignon", (.72, .50, .60)), ("chou", (.36, .06, .24)), ("poivron", (.80, .42, .03)), ("creme", (.78, .75, .68))]
    r.shuffle(fonds)
    for i in range(4):
        x, (nom, c) = x0 + .135 + i * .243, fonds[i]
        with groupe(x, .58, .955, tilt=.42):
            bloc(-.112, .112, 0, .24, 0, .055, p["metal"], "chrome", .008)
            if nom == "creme":
                bloc(-.10, .10, .012, .228, .050, .062, c, "laque", .01), tube([(.05, .10, .06), (.08, .16, .17)], .006, p["metal"], "chrome", 8)
            else:
                for _ in range(70):
                    objet(boule(.02, "laque"), (r.uniform(-.090, .090), r.uniform(.02, .22), .058 + r.uniform(0, .020)), ton(r, c, .35), None, r.uniform(0, 6), r.uniform(-.8, .8), (r.uniform(.5, 1.0), r.uniform(.5, .9), .30))
    vitre(x0 + .005, x0 + .995, .50, .94, 1.20), tube([(x0, .503, 1.205), (x0 + 1, .503, 1.205)], .010, p["metal"], "chrome", 10)


def gri_cuisinier(r, x0, p):
    personne(r, x0 + .5, 1.20, (.045, .045, .050), tablier=clair(p["bois"], 1.2), coiffe=r.choice(["visiere", "calot"]), couvre=clair(p["bois"], 1.2), moustache=True, barbe=r.random() < .5, peau=r.choice([(.50, .30, .20), (.58, .36, .25)]), poil=(.018, .012, .010), mains=((-.16, -.36, 1.24), (.22, -.34, 1.30)), manches=.5)
    galette(r, x0 + .36, .78, 1.24, 1.25, .1), tube([(x0 + .72, .80, 1.33), (x0 + .74, .78, 1.40)], .012, NOIR2, "laque", 10), bloc(x0 + .725, x0 + .755, .778, .782, 1.40, 1.66, ACIER, "chrome", .001)


def gri_socle(x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .455, .50, p["metal"], "metal", .010), bloc(x0 + .02, x0 + .98, .050, .062, .462, .474, p["lueur"], "neon", 0), lampes_bas(x0, (1, .88, .70), 9)


def gri_plateau(r, x0, p):
    gri_socle(x0, p)
    for i in range(3):
        a = x0 + .17 + i * .30
        bloc(a - .13, a + .13, .14, .46, .50, .515, r.choice([clair(p["bois"], 1.2), (.05, .05, .05)]), "laque", .010)
        galette(r, a - .02, .26, .52, 1.15 if i != 1 else 1.3), cornet_frites(r, a + .10, .36, .515, 1.05) if i != 1 else flacon_sauce(r, a + .12, .20, .515, None, .8)
    for i in range(3):
        flacon_sauce(r, x0 + .30 + i * .33, .46, .50, None, 1.5)


def gri_sauces(r, x0, p):
    """Great cones of fries in a rack, sauces as tall as they are, skewers."""
    gri_socle(x0, p)
    bloc(x0 + .06, x0 + .58, .28, .44, .60, .625, p["metal"], "metal", .006)
    for q in (.07, .56):
        tube([(x0 + q, .36, .5), (x0 + q, .36, .60)], .010, p["metal"], "chrome", 8)
    for i in range(4):
        cornet_frites(r, x0 + .13 + i * .126, .36, .575, 1.25, r.choice([(.55, .025, .015), (.74, .70, .58), (.04, .04, .045)]))
    for i in range(4):
        flacon_sauce(r, x0 + .13 + i * .126, .16, .50, i, .95)
    a = x0 + .79
    with groupe(a, .20, .515, tilt=.60):
        bloc(-.17, .17, 0, .30, -.012, 0, (.20, .085, .035), "bois", .006)
        for i in range(4):
            q = -.12 + i * .08
            tube([(q, .0, .022), (q, .33, .022)], .004, p["metal"], "chrome", 6)
            for k in range(6):
                boul(q, .035 + k * .042, .024, (.024, .020, .020), ton(r, ((.36, .13, .04), (.60, .05, .02), (.40, .15, .05), (.66, .46, .06))[(k + i) % 4]), "mat")
    galette(r, a, .42, .72, 1.3, .1)


def gri_lampes(r, x0, p):
    """Lamps that keep the plates warm, ropes of peppers and onions."""
    for q in (.24, .76):
        x, z = x0 + q, 2.92 + r.uniform(-.03, .03)
        tube([(x + .012 * math.sin(k * 1.3), .36, z + .2 + k * .03) for k in range(5)], .006, NOIR2, "laque", 6), rond(x, .36, z, [(.115, 0), (.118, .008), (.085, .10), (.040, .17), (.035, .22)], clair(p["bois"], 1.3) if r.random() < .5 else p["metal"], "laque", 40), boul(x, .35, z + .004, (.060, .060, .045), (1, .42, .14), "neon")
    piments(r, x0 + .5, .34, 3.24, 17)
    for q in (.06, .94):
        ail(r, x0 + q, .36, 3.22, 5)


def grill(r, plan):
    p = PALETTES["grill"]
    if plan == "fond":
        mur(p["mur"]), gri_friteuse(r, 0, dict(p, menu=2)), gri_etagere(r, 3, p)
        # Two spits before their embers, copper over them, a menu that glows.
        carreaux_(r, 1, 3, .9, 2.30, p), bloc(1, 3, 1.36, 1.42, 2.30, 3.2, p["bois"], "laque", 0), meuble_inox(1, 3, p)
        gri_menu(0, 1.04, 1.76, 2.50, 2.95, p), gri_menu(1, 2.24, 2.96, 2.50, 2.95, p)
        # Between them, in light: a flame.
        bloc(1.80, 2.20, 1.30, 1.36, 2.42, 3.10, NOIR2, "laque", .02)
        for e, c in ((1, (1, .16, .02)), (.58, (1, .55, .05))):
            tube(courbe([(2 + u * e, 1.27, 2.50 + v * e) for u, v in ((0, 0), (-.13, .09), (-.115, .23), (-.045, .31), (-.03, .48), (.07, .34), (.085, .23), (.13, .15), (.09, .04), (0, 0))], 6), .011, c, "neon")
        prisme([(1.14, 2.02), (2.86, 2.02), (2.62, 2.36), (1.38, 2.36)], 1.0, 1.38, (.72, .29, .12), "metal", .010), bloc(1.10, 2.90, .94, 1.38, 1.94, 2.03, (.76, .33, .14), "chrome", .010)
        for k in range(17):
            boul(1.16 + k * .105, .935, 1.985, .010, p["metal"], "chrome")
        sculpte("broche", 1.52, 1.14, .92, 1.12), sculpte("broche", 2.48, 1.14, .92, 1.12, c={"viande": (.56, .26, .07), "gras": (.76, .50, .22), "tomate": (.72, .50, .03)})
        for x in (1.52, 2.48):
            lueur(x - .22, .82, 1.45, (1, .40, .12), 5, .08), lueur(x + .22, .82, 1.45, (1, .40, .12), 5, .08)
        bloc(1.88, 2.12, 1.10, 1.38, .92, 1.10, p["metal"], "metal", .010), galette(r, 2, 1.12, 1.10, 1.4, .1, False)
        for k in range(3):
            flacon_sauce(r, 1.92 + k * .08, 1.06, .92, k, .8)
    elif plan == "milieu":
        vitrine(7, 1.3)
        for x in (0, 1, 2, 3):
            gri_comptoir(r, x, p)
        gri_cuisinier(r, .42, p)
        personne(r, 2.55, 1.20, clair(p["bois"], 1.1), tablier=(.045, .045, .05), coiffe="visiere", couvre=(.045, .045, .05), longs=True, peau=(.40, .24, .16), poil=(.03, .016, .012), mains=((-.22, -.34, 1.26), (.20, -.34, 1.28)), manches=.5)
        cornet_frites(r, 2.32, .80, 1.24, 1.2), cornet_frites(r, 2.76, .78, 1.26, 1.2)
        # The till.
        bloc(3.42, 3.72, .60, .80, .94, .965, NOIR2, "laque", .006), tube([(3.57, .72, .96), (3.57, .72, 1.06)], .012, NOIR2, "laque")
        with groupe(3.57, .68, 1.03, tilt=.2):
            bloc(-.17, .17, 0, .02, 0, .22, NOIR2, "laque", .008), image(42, -.155, -.004, .014, .31, .192, .8)
    else:
        gri_plateau(r, 0, p), gri_sauces(r, 3, p), gri_lampes(r, .05, p), gri_lampes(r, 2.95, p)


# ---- The cocktail bar.

def flacon_(r, x, y, z, e=1.0, c=None):
    """A bottle of spirits, lit through: five silhouettes."""
    c = c or r.choice([(.62, .22, .02), (.10, .42, .50), (.60, .05, .12), (.30, .50, .12), (.72, .62, .40), (.36, .12, .50), (.55, .10, .02)])
    prof = [[(.036, 0), (.040, .006), (.040, .15), (.034, .18), (.013, .20), (.013, .27)], [(.050, 0), (.055, .01), (.052, .10), (.030, .15), (.014, .17), (.014, .24)], [(.030, 0), (.033, .006), (.031, .21), (.014, .235), (.013, .30)],
            [(.038, 0), (.046, .05), (.044, .11), (.030, .13), (.032, .15), (.014, .18), (.014, .25)], [(.045, 0), (.045, .13), (.020, .16), (.016, .17), (.016, .22)]][r.randrange(5)]
    with groupe(x, y, z, e=e):
        habille(rond(0, 0, 0, prof, c, "laque", 24 if prof[0][0] != .045 else 6), matiere("elixir", .15, brille=.45)), rond(0, 0, prof[-1][1], [(.016, 0), (.018, .006), (.018, .030), (.001, .034)], r.choice([OR_, NOIR2, (.70, .66, .58)]), "chrome", 18)
        h, R = prof[1][1] + .035, max(q for q, _ in prof) + .0012
        rond(0, 0, h, [(R, 0), (R, .055)], r.choice([(.74, .70, .60), (.04, .04, .06), (.40, .03, .10)]), "mat", 24), rond(0, 0, h + .018, [(R + .0006, 0), (R + .0006, .010)], OR_, "chrome", 24)


def coc_fond(x0, x1, p):
    dos(x0, p["mur"], "laque", x1), bloc(x0, x1, 1.16, 1.42, 0, .92, p["bois"], "laque", .004), bloc(x0, x1, 1.10, 1.42, .90, .94, clair(p["mur"], 2), "laque", .008), bloc(x0, x1, 1.095, 1.103, .908, .918, p["lueur"], "neon", 0)
    n = round((x1 - x0) * 14)
    for k in range(n):
        rond(x0 + (k + .5) * (x1 - x0) / n, 1.16, .04, [(.022, 0), (.022, .85)], clair(p["bois"], 1.5), "laque", 12)
    for z in (2.98, 3.06, 3.14):
        bloc(x0, x1, 1.30, 1.42, z, z + .035, p["metal"], "chrome", .008)


def coc_bouteilles(r, x0, p):
    """Bottles on glass before a wall that glows."""
    coc_fond(x0, x0 + 1, p)
    a, b = p["lueur"], (.06, .42, .62)
    for k in range(16):
        t = k / 15
        bloc(x0 + .07, x0 + .93, 1.395, 1.41, .96 + k * .122, 1.082 + k * .122, tuple((u + (v - u) * t) * .50 for u, v in zip(a, b)), "lampe", 0)
    for q in (.03, .97):
        tube([(x0 + q, 1.30, .94), (x0 + q, 1.30, 2.98)], .020, p["metal"], "chrome", 12), tube([(x0 + q, 1.272, .94), (x0 + q, 1.272, 2.98)], .006, a, "neon", 8)
    for z in (1.0, 1.40, 1.78, 2.16, 2.54):
        tablette(x0 + .05, x0 + .95, z, 1.12, 1.38, (.45, .55, .62), "laque", None, .012), bloc(x0 + .05, x0 + .95, 1.113, 1.121, z - .012, z, p["metal"], "chrome", .002)
        x = x0 + .11
        while x < x0 + .92:
            flacon_(r, x, 1.24 - .05 * r.random(), z, r.uniform(.92, 1.10))
            x += r.uniform(.092, .118)


def coc_niche(r, x0, p):
    """A round niche ringed with light, a great flask of brass in it; velvet, lamps like fans."""
    coc_fond(x0, x0 + 1, p), capiton(x0 + .02, x0 + .98, 1.40, .96, 2.96, clair(p["accent"], .22), 4, 8, .030)
    x, z = x0 + .5, 2.02
    objet(tourne([(.36, 0), (.36, .02), (.001, .021)], ["laque"], 56), (x, 1.365, z), (.012, .012, .03), tilt=math.pi / 2)
    tube(cercle(x, 1.335, z, .36, 0, 360, 64), .022, p["metal"], "chrome", 14), tube(cercle(x, 1.325, z, .325, 0, 360, 64), .011, p["lueur"], "neon", 10), tablette(x - .30, x + .30, z - .17, 1.14, 1.37, (.45, .55, .62), "laque", None, .012)
    c = r.choice([(.10, .55, .60), (.80, .32, .03), (.70, .06, .30)])
    habille(rond(x, 1.22, z - .17, [(.07, 0), (.085, .01), (.105, .10), (.085, .19), (.030, .24), (.024, .33)], c, "laque", 40), matiere("elixir", .15, brille=.45)), rond(x, 1.22, z + .16, [(.028, 0), (.030, .012), (.014, .03), (.030, .06), (.001, .09)], p["metal"], "chrome", 28), tube([(x + .108 * math.cos(TAU * k / 40), 1.22 + .108 * math.sin(TAU * k / 40), z - .07) for k in range(41)], .006, p["metal"], "chrome", 8)
    for q in (-.20, .20):
        coupette(x + q, 1.20, z - .17, clair(c, 1.2), 1.2, 1)
    lueur(x, 1.0, z, p["lueur"], 3, .05)
    for q in (.16, .84):
        for k in range(5):
            u = math.radians(90 + (k - 2) * 24)
            tube([(x0 + q, 1.33, 2.54), (x0 + q + .16 * math.cos(u), 1.32, 2.54 + .20 * math.sin(u))], lambda t: .006 + .010 * t, p["metal"] if k % 2 else (1, .66, .34), "chrome" if k % 2 else "neon", 8)
        boul(x0 + q, 1.32, 2.54, .024, p["metal"], "chrome"), lueur(x0 + q, 1.1, 2.6, (1, .62, .34), 2, .05)
    for i in range(6):
        flacon_(r, x0 + .13 + i * .148, 1.24, .94, 1.0) if i not in (2, 3) else coupette(x0 + .13 + i * .148, 1.22, .94, r.choice([(.80, .10, .30), (.85, .45, .04)]), 1.15, 0, (.80, .50, .06))


def coc_comptoir(r, x0, p):
    """A stone that light goes through, between ribs of brass."""
    m = filons("onyx", (1, .74, .34), 1.5, .055, .12)
    b = m.node_tree.nodes["Principled BSDF"]
    if not b.inputs["Emission Color"].links:
        m.node_tree.links.new(b.inputs["Base Color"].links[0].from_socket, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = .62
    bloc(x0, x0 + 1, .56, 1.0, 0, 1.0, (.02, .015, .02), "mat", 0)
    for i in range(4):
        habille(bloc(x0 + i * .25 + .012, x0 + i * .25 + .238, .52, .56, .13, .94, clair(p["accent"], .50), "laque", .012), m)
    for i in range(5):
        if True:
            a = x0 + min(max(i * .25, .007), .993)
            tube([(a, .51, .06), (a, .51, .98)], .013, p["metal"], "chrome", 12)
    for k in range(4):
        # (A fan of brass on each panel.)
        for j in range(5):
            u = math.radians(90 + (j - 2) * 26)
            tube([(x0 + .125 + k * .25, .512, .14), (x0 + .125 + k * .25 + .105 * math.cos(u), .512, .14 + .28 * math.sin(u))], .0036, p["metal"], "chrome", 6)
    bloc(x0, x0 + 1, .50, 1.0, 0, .12, (.03, .02, .03), "laque", .008), bloc(x0, x0 + 1, .42, 1.04, .99, 1.045, (.030, .026, .045), "laque", .016), bloc(x0, x0 + 1, .425, .435, .976, .988, p["lueur"], "neon", 0), tube([(x0, .40, .20), (x0 + 1, .40, .20)], .020, p["metal"], "chrome", 14)
    cs = [(.85, .05, .28), (.05, .62, .60), (.88, .42, .03), (.45, .12, .75), (.80, .72, .50)]
    r.shuffle(cs)
    if r.random() < .5:
        sculpte("shaker", x0 + .20, .70, 1.045, 1.1), coupette(x0 + .42, .60, 1.045, cs[0], 1.25, 0, (.82, .52, .06)), coupette(x0 + .60, .66, 1.045, cs[1], 1.25, 1), rond(x0 + .82, .68, 1.045, [(.06, 0), (.085, .05), (.088, .052), (.001, .040)], (.45, .55, .62), n=36)
        for k in range(7):
            fruit(r, x0 + .82 + .045 * math.cos(k * 1.05) * (k < 6), .68 + .045 * math.sin(k * 1.05) * (k < 6), 1.085 + .03 * (k == 6), "citron", .72)
    else:
        for i in range(3):
            coupette(x0 + .16 + i * .17, .62 + .05 * (i % 2), 1.045, cs[i], 1.25, (i + r.randrange(3)) % 3, (.82, .52, .06) if i % 2 else (.30, .55, .06))
        sculpte("seau", x0 + .78, .74, 1.045, .95)


def coc_barman(r, x0, p):
    """The shaker over the shoulder."""
    personne(r, x0 + .5, 1.20, (.70, .68, .66), gilet=(.030, .028, .055), barbe=r.random() < .6, moustache=True, peau=r.choice([(.34, .19, .12), (.58, .37, .27)]), poil=(.025, .014, .010), mains=((-.20, -.30, 1.30, .11), (.15, -.32, 1.44, .12)), manches=.62)
    x = x0 + .5
    for s in (-1, 1):
        prisme([(x, 1.452), (x + s * .052, 1.430), (x + s * .052, 1.482)][:: s], 1.058, 1.070, clair(p["accent"], .8), "tissu", .002)
    with groupe(x + .02, .84, 1.33, roll=0):
        for o_ in sculpte("shaker", 0, 0, 0, 1.0)[:3]:
            o_.rotation_euler = (0, -.9, 0)
            o_.location = (.13, 0, -.02)


def coc_socle(x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .45, .50, (.030, .026, .045), "laque", .010), bloc(x0 + .02, x0 + .98, .050, .062, .456, .468, p["lueur"], "neon", 0), lampes_bas(x0, (1, .80, .86), 8)


def coc_verres(r, x0, p):
    coc_socle(x0, p)
    for j in range(2):
        bloc(x0 + .06, x0 + .94, .26 + j * .12, .50, .50 + j * .11, .61 + j * .11, (.040, .034, .060), "laque", .006), bloc(x0 + .06, x0 + .94, .252 + j * .12, .260 + j * .12, .590 + j * .11, .600 + j * .11, p["metal"], "chrome", .002)
    cs = [(.88, .05, .28), (.05, .62, .60), (.88, .42, .03), (.45, .12, .75), (.80, .72, .50), (.30, .62, .08)]
    k = r.randrange(6)
    for j, (n, y, z, e) in enumerate(((4, .16, .50, 1.35), (3, .32, .61, 1.45), (4, .43, .72, 1.6))):
        for i in range(n):
            coupette(x0 + .5 + (i - (n - 1) / 2) * .225, y, z, cs[(k + i * 2 + j) % 6], e, (i + j + k) % 3, r.choice([(.82, .52, .06), (.30, .55, .06), None]))


def coc_seau(r, x0, p):
    coc_socle(x0, p), sculpte("seau", x0 + .26, .32, .50, 1.65)
    for i in range(4):
        flacon_(r, x0 + .54 + i * .125, .40, .50, 1.55)
    sculpte("shaker", x0 + .55, .22, .50, 1.35)
    for i in range(2):
        coupette(x0 + .76 + i * .145, .16, .50, r.choice([(.88, .05, .28), (.05, .62, .60), (.88, .42, .03)]), 1.4, i, (.82, .52, .06))


def coc_pendus(r, x0, p):
    """Glasses head down in a rack of brass, tubes of light."""
    bloc(x0 + .06, x0 + .94, .26, .50, 2.96, 2.985, p["metal"], "chrome", .006)
    for q in (.10, .90):
        tube([(x0 + q, .38, 2.98), (x0 + q, .38, 3.2)], .008, p["metal"], "chrome", 8)
    for i in range(7):
        x = x0 + .14 + i * .12
        with groupe(x, .34, 2.96, tilt=math.pi):
            habille(rond(0, 0, 0, [(.030, 0), (.028, .003), (.004, .008), (.0035, .085)] + ([(.030, .093), (.046, .125), (.040, .175)] if (i // 2) % 2 else [(.054, .148), (.056, .150)]), (.7, .7, .75), n=32), cristal())
    for i in range(3):
        x, z = x0 + .22 + i * .28, 2.42 + r.uniform(0, .20)
        c = (p["lueur"], (.05, .55, .75), (1, .56, .20))[(i + r.randrange(3)) % 3]
        tube([(x, .22, z + .30), (x, .22, 3.2)], .004, NOIR2, "laque", 6), rond(x, .22, z + .27, [(.020, 0), (.022, .04), (.008, .05)], p["metal"], "chrome", 20), rond(x, .22, z, [(.001, 0), (.012, .004), (.014, .02), (.014, .27)], c, "lampe", 20), rond(x, .22, z - .015, [(.010, 0), (.018, .004), (.018, .02)], p["metal"], "chrome", 20)


def cocktails(r, plan):
    p = PALETTES["cocktails"]
    if plan == "fond":
        mur(p["mur"]), coc_bouteilles(r, 0, p), coc_niche(r, 3, p), coc_fond(1, 3, p)
        # A sun of glass and brass, bottles on its rays.
        x, z = 2, 1.80
        for R, c in ((.98, (.26, .02, .10)), (.76, (.50, .05, .16)), (.54, (.80, .16, .16)), (.32, (1.0, .42, .16))):
            objet(tourne([(R, 0), (R, .006), (.001, .007)], ["lampe"], 72), (x, 1.40 - (1 - R) * .02, z), c, tilt=math.pi / 2)
        for k in range(28):
            a = TAU * k / 28
            tube([(x + .33 * math.cos(a), 1.37, z + .33 * math.sin(a)), (x + 1.0 * math.cos(a), 1.37, z + 1.0 * math.sin(a))], .0055 if k % 2 else .010, p["metal"], "chrome", 8)
        for R, e, c, m in ((1.0, .022, p["metal"], "chrome"), (.965, .009, p["lueur"], "neon"), (.33, .014, p["metal"], "chrome")):
            tube(cercle(x, 1.35, z, R, 0, 360, 90), e, c, m, 12)
        for h in (.94, 1.27, 1.60, 1.93, 2.26):
            L = (max(.97 ** 2 - (h - z) ** 2, 0)) ** .5 if h > .95 else .90
            tablette(x - L, x + L, h, 1.10, 1.36, (.40, .48, .58), "laque", None, .012) if h > .95 else None, bloc(x - L, x + L, 1.092, 1.101, h - .012, h, p["metal"], "chrome", .002)
            u = x - L + .09
            while u < x + L - .06:
                if h != 1.93 or abs(u - x) > .20:
                    flacon_(r, u, 1.21, h, r.uniform(.95, 1.12))
                u += r.uniform(.098, .125)
        sculpte("shaker", x - .02, 1.20, 1.93, 1.25), lueur(x, .8, 1.9, (1, .55, .45), 5, .2)
        lettres("L'HEURE BLEUE", 2, 1.26, 2.93, .17, (.10, .62, .80), "neon", "bahnschrift", 0, .004)
    elif plan == "milieu":
        for x in (.5, 2, 3.5):
            lueur(x, -.3, 1.7, (1, .74, .80), 9, .2)
        for x in (1.20, 3.45):
            lueur(x, .35, 1.95, (1, .86, .76), 5, .15)
        for x in (0, 1, 2, 3):
            coc_comptoir(r, x, p)
        coc_barman(r, .70, p)
        personne(r, 2.95, 1.20, (.030, .028, .055), tablier=clair(p["accent"], .35), longs=True, peau=(.60, .40, .31), poil=(.30, .03, .10), mains=((-.18, -.34, 1.20), (.22, -.32, 1.30)), manches=.6)
        coupette(3.17, .80, 1.29, (.05, .62, .60), 1.25, 0, (.82, .52, .06))
        for x in (.55, 1.45, 2.40, 3.35):
            rond(x, .16, 0, [(.18, 0), (.175, .014), (.04, .03), (.022, .06), (.022, .66)], p["metal"], "chrome", 40), rond(x, .16, .66, [(.15, 0), (.180, .02), (.180, .07), (.15, .095), (.001, .10)], clair(p["accent"], .30), "tissu", 44), tube([(x + .182 * math.cos(TAU * k / 40), .16 + .182 * math.sin(TAU * k / 40), .672) for k in range(41)], .008, p["metal"], "chrome", 8), tube([(x + .13 * math.cos(TAU * k / 30), .16 + .13 * math.sin(TAU * k / 30), .24) for k in range(31)], .010, p["metal"], "chrome", 8)
    else:
        coc_verres(r, 0, p), coc_seau(r, 3, p), coc_pendus(r, 0, p), coc_pendus(r, 3, p)
        coupe_ = lambda x, z, e, c, d: (tube([(x - .13 * e, .20, z + .13 * e), (x, .20, z), (x + .13 * e, .20, z + .13 * e), (x - .13 * e, .20, z + .13 * e)], .0065, c, "neon"), tube([(x, .20, z), (x, .20, z - .15 * e), (x - .06 * e, .20, z - .15 * e), (x + .06 * e, .20, z - .15 * e)], .0065, c, "neon"), tube(cercle(x + .085 * e, .20, z + .15 * e, .035 * e, 0, 360, 20), .006, d, "neon"))
        coupe_(1.18, 2.80, 1.0, (1, .05, .35), (1, .55, .05)), coupe_(2.82, 2.80, 1.0, (.05, .60, .85), (1, .55, .05))


# ---- The wine cellar.

def pierre(r, x0, x1, p, z1=3.2):
    """Cut stone, its joints."""
    dos(x0, clair(p["mur"], .35), "mat", x1)
    m = veine("pierre", (.12, .085, .055), 7, .46, .72, .85, .7)
    z, j = 0, 0
    while z < z1 - .02:
        h = (.24, .20, .27)[j % 3]
        x = x0
        while x < x1 - .01:
            w = min(r.uniform(.28, .46), x1 - x)
            w = w if x1 - x - w > .14 else x1 - x
            habille(bloc(x + .006, x + w - .006, 1.385, 1.42, z + .006, min(z + h, z1) - .006, ton(r, p["mur"], .16), "mat", .012), m)
            x += w
        z, j = z + h, j + 1


def cav_croisillons(r, x0, p):
    """Wood crossed in diamonds, a bottle's foot in each place."""
    pierre(r, x0, x0 + 1, p)
    a, b, z0, z1 = x0 + .03, x0 + .97, .10, 2.62
    bloc(a, b, 1.36, 1.385, z0, z1, clair(p["bois"], .3), "bois", 0)
    for u in (a, b - .045):
        bloc(u, u + .045, 1.02, 1.38, 0, z1 + .04, p["bois"], "bois", .008)
    for z in (.06, z1):
        bloc(a - .02, b + .02, 1.0, 1.39, z, z + .05, clair(p["bois"], 1.15), "bois", .010)
    pas = (b - a - .09) / 2
    n = round((z1 - .11) / (pas * 1.0))
    dz = (z1 - .11) / n
    X = [a + .045 + pas * i / 2 for i in range(5)]
    for j in range(n):
        for i in range(2):
            u, z = a + .045 + i * pas, .11 + j * dz
            for s in (0, 1):
                tube([(u + (pas if s else 0), 1.05, z), (u + (0 if s else pas), 1.05, z + dz)], .011, ton(r, p["bois"]), "bois", 6)
            c = r.choice([None, None, (.030, .085, .035), (.10, .030, .025)])
            # (Four piles in each square: one in each corner of the cross.)
            for (cx, cz), places in (((.5, .19), ((-.13, -.055), (0, -.055), (.13, -.055), (0, .06))), ((.5, .80), ((0, -.05), (-.10, .055), (.10, .055))), ((.17, .5), ((-.05, -.11), (-.05, .02), (.06, -.02), (-.05, .14))), ((.83, .5), ((.05, -.11), (.05, .02), (-.06, -.02), (.05, .14)))):
                if r.random() > .03:
                    for q, h in places:
                        if r.random() > .06:
                            culot(r, u + cx * pas + q * .74, 1.09 + .02 * r.random(), z + cz * dz + h * .74, .040, c)
    for i in range(3):
        k = r.randrange(8)
        vin(x0 + .20 + i * .30, 1.20, z1 + .05, k, r.choice([(.035, .10, .04), (.09, .025, .02), (.62, .46, .10)]), 1.12)
    lueur(x0 + .5, .7, 2.5, p["lueur"], 5, .1)


def caisse_vin(r, x, y, z, w=.46, h=.20, d=.30, k=None, plein=True):
    """A crate of pine, burnt with its mark, straw and bottles in it."""
    c = (.52, .33, .15)
    bloc(x, x + w, y, y + d, z, z + .012, c, "bois", .002)
    for a in ((x, x + w, y, y + .014), (x, x + w, y + d - .014, y + d), (x, x + .014, y, y + d), (x + w - .014, x + w, y, y + d)):
        bloc(*a, z, z + h, ton(r, c), "bois", .003)
    e = min(h * .86, w * .5)
    image(16 + (r.randrange(8) if k is None else k), x + w / 2 - e / 2, y - .003, z + h * .07, e, e, ep=.003)
    for q in (.03, w - .055):
        for v in (.25, .75):
            boul(x + q + .012, y - .002, z + h * v, .005, (.12, .10, .09), "metal")
    if plein:
        paillon(r, x + .02, x + w - .02, y + .06, z + h - .03, 50)
        n = int(w / .092)
        for i in range(n):
            vin(x + (i + .5) * w / n, y + d * .5, z + .035, r.randrange(8), r.choice([(.035, .10, .04), (.09, .025, .02)]), 1.05, r.choice([(.30, .015, .03), OR_, (.04, .04, .05)]))


def cav_debout(r, x0, p):
    """Shelves of thick planks, bottles that show their names; crates below."""
    pierre(r, x0, x0 + 1, p)
    for u in (.02, .93):
        bloc(x0 + u, x0 + u + .05, 1.04, 1.38, 0, 2.86, p["bois"], "bois", .010)
    for j, z in enumerate((.86, 1.28, 1.70, 2.12, 2.54)):
        tablette(x0 + .02, x0 + .98, z, 1.02, 1.38, clair(p["bois"], 1.15), "bois", p["lueur"], .040)
        k = r.randrange(8)
        for i in range(8):
            q = k + i // 3
            if r.random() > .07:
                vin(x0 + .125 + i * .107, 1.17, z, q, ((.035, .10, .04), (.09, .025, .02), (.60, .44, .10), (.50, .16, .14))[q % 4], 1.02, ((.30, .015, .03), OR_, (.04, .04, .05))[q % 3], q % 5 == 0)
            if i % 3 == 1:
                etiquette(x0 + .125 + i * .107, 1.012, z - .042)
    caisse_vin(r, x0 + .10, 1.04, 0, .80, .30, .30, None, False), caisse_vin(r, x0 + .14, 1.05, .30, .72, .26, .28)
    lueur(x0 + .5, .7, 2.4, p["lueur"], 5, .1)


def verre_vin(x, y, z, c=(.20, .005, .012), e=1.0):
    ballon(x, y, z, c, e)


def cav_comptoir(r, x0, p):
    """A counter on the side of a barrel, copper round its edge."""
    bloc(x0, x0 + 1, .60, 1.0, 0, .94, clair(p["bois"], .7), "bois", 0)
    n = 9
    for i in range(n):
        a = x0 + (i + .5) / n
        c = ton(r, clair(p["bois"], 1.5), .16)
        objet(tole(1, 1, lambda s, t: (a + (s - .5) * (1 / n - .005), .60 - .085 * math.sin(math.pi * t) - .010 * (1 - (2 * s - 1) ** 2), .03 + .90 * t), "bois", (4, 16)), (0, 0, 0), c)
    for z in (.10, .27, .68, .85):
        d = .60 - .085 * math.sin(math.pi * (z - .03) / .90) - .016
        bloc(x0, x0 + 1, d, d + .012, z, z + .045, (.16, .15, .15), "metal", .002)
        for i in range(4):
            boul(x0 + .125 + i * .25, d - .002, z + .022, .009, (.30, .28, .27), "metal")
    bloc(x0, x0 + 1, .46, 1.04, .935, .985, clair(p["bois"], 1.2), "bois", .016)
    s = r.randrange(3)
    if s == 0:
        for i in range(4):
            verre_vin(x0 + .14 + i * .11, .66, .985, ((.20, .005, .012), (.62, .46, .10), None, (.52, .14, .12))[(i + r.randrange(2)) % 4], 1.25)
        for i in range(3):
            vin(x0 + .64 + i * .11, .74, .985, r.randrange(8), r.choice([(.035, .10, .04), (.09, .025, .02)]), 1.1)
    elif s == 1:
        # Cheese and ham on a board, a carafe.
        bloc(x0 + .08, x0 + .52, .54, .80, .985, 1.005, (.36, .18, .08), "bois", .008), coupe(r, x0 + .20, .66, 1.005, .10, .07), saucisson(r, x0 + .40, .68, 1.27, .16, .026, None, .04), carafe(x0 + .68, .70, .985, (.16, .005, .012), 1.25)
        for i in range(2):
            verre_vin(x0 + .82 + i * .10, .60, .985, (.20, .005, .012), 1.2)
    else:
        caisse_vin(r, x0 + .10, .58, .985, .48, .15, .26), verre_vin(x0 + .70, .64, .985, (.20, .005, .012), 1.3), verre_vin(x0 + .84, .68, .985, (.62, .46, .10), 1.3)


def cav_caviste(r, x0, p):
    """Someone who looks at the colour of it."""
    personne(r, x0 + .5, 1.20, (.62, .58, .50), tablier=clair(p["accent"], .8), barbe=r.random() < .5, moustache=True, coiffe=r.choice([None, "casquette"]), peau=(.62, .39, .30), poil=r.choice([(.30, .28, .26), (.14, .055, .02)]), mains=((-.24, -.32, 1.18), (.20, -.34, 1.42, .10)), manches=.6)
    verre_vin(x0 + .735, .80, 1.40, (.26, .008, .02), 1.4), vin(x0 + .245, .80, 1.06, 0, e=1.15)


def cav_socle(x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .44, .50, clair(p["bois"], .9), "bois", .012), lampes_bas(x0, (1, .80, .56), 9)


def cav_caisses(r, x0, p):
    cav_socle(x0, p), caisse_vin(r, x0 + .06, .22, .50, .50, .20, .28), caisse_vin(r, x0 + .58, .26, .50, .37, .17, .24)
    for i in range(3):
        verre_vin(x0 + .66 + i * .11, .14, .50, ((.20, .005, .012), (.62, .46, .10), (.52, .14, .12))[i], 1.35)
    for i in range(11):
        rond(x0 + .10 + .035 * i + r.uniform(-.01, .01), .13 + .03 * (i % 2), .50, [(.011, 0), (.012, .003), (.012, .030), (.001, .032)], ton(r, (.56, .37, .19)), "mat", 12, r.choice((0, 1.4)))


def cav_carafe(r, x0, p):
    """A small barrel, a carafe, a bunch, a wheel of cheese."""
    cav_socle(x0, p), sculpte("tonneau", x0 + .29, .42, .50, .62)
    carafe(x0 + .64, .32, .50, (.16, .005, .012), 1.75), vin(x0 + .80, .36, .50, r.randrange(8), e=1.45), vin(x0 + .91, .32, .50, r.randrange(8), (.60, .44, .10), 1.4, OR_)
    for q in (.54, .74, .86):
        verre_vin(x0 + q, .15, .50, (.20, .005, .012), 1.25)
    for q in (.10, .46):
        fruit(r, x0 + q, .13, .50, "raisin", 1.3)


def cav_roue(r, x0, p):
    """A hoop of iron on its chains, candles of glass; bunches hung to dry."""
    x, z = x0 + .5, 2.62
    for h, c in ((0, p["metal"]), (.045, (.17, .07, .028))):
        tube([(x + .33 * math.cos(TAU * k / 48), .38 + .20 * math.sin(TAU * k / 48), z + h) for k in range(49)], .020, clair(c, 1.6), "metal" if h == 0 else "bois", 10)
    for k in range(8):
        a = TAU * (k + .5) / 8
        u = (x + .33 * math.cos(a), .38 + .20 * math.sin(a))
        rond(*u, z + .055, [(.030, 0), (.034, .01), (.016, .014), (.016, .070)], (.74, .66, .50), "laque", 18), boul(*u, z + .150, (.018, .018, .030), p["lueur"], "neon")
        if k % 2:
            tube([(*u, z + .05), (x, .38, z + .44)], .005, p["metal"], "metal", 6)
    tube([(x, .38, z + .43), (x, .38, 3.2)], .008, p["metal"], "metal", 6), rond(x, .38, z - .02, [(.030, 0), (.020, .02), (.024, .05)], p["metal"], "metal", 20)


def caveavin(r, plan):
    p = PALETTES["caveavin"]
    if plan == "fond":
        mur(p["mur"]), cav_croisillons(r, 0, p), cav_debout(r, 3, p)
        # The vault: dressed stones in an arch, barrels piled in its light.
        pierre(r, 1, 3, p), prisme(arche(2, 0, 1.72, 2.62, 44), 1.36, 1.39, (.075, .045, .028), "mat", 0)
        m = veine("pierre", (.12, .085, .055), 7, .46, .72, .85, .7)
        for k in range(15):
            a, b = math.pi * k / 15 + .012, math.pi * (k + 1) / 15 - .012
            c = [(2 + q * math.cos(u), 1.76 + q * math.sin(u)) for q, u in [(.86, a)] + [(1.08 + .05 * (k == 7), a + (b - a) * t / 5) for t in range(6)] + [(.86, b - (b - a) * t / 5) for t in range(5)]]
            habille(prisme(c, 1.27, 1.39, ton(r, clair(p["mur"], 1.25), .14), "mat", .012), m)
        for j in range(7):
            for s in (-1, 1):
                a, b = sorted((2 + s * .86, 2 + s * (1.0 if j % 2 else .985)))
                habille(bloc(a, b, 1.27, 1.39, j * .25 + .006, (j + 1) * .25 - .006, ton(r, clair(p["mur"], 1.25), .14), "mat", .012), m)
        sculpte("tonneau", 1.58, 1.0, 0, 1.12), sculpte("tonneau", 2.42, 1.0, 0, 1.12, c={"fut": (.24, .10, .035)}), sculpte("tonneau", 2.0, 1.02, .73, 1.12, c={"fut": (.36, .165, .06)})
        for s in (-1, 1):
            rond(2 + s * .52, 1.0, .885, [(.02, 0), (.055, .006), (.058, .016), (.018, .022), (.014, .05), (.022, .055)], p["metal"], "metal", 24), rond(2 + s * .52, 1.0, .94, [(.022, 0), (.020, .13), (.004, .136)], (.76, .66, .48), "laque", 16), boul(2 + s * .52, .99, 1.105, (.010, .010, .024), (1, .55, .15), "neon"), lueur(2 + s * .52, .85, 1.16, (1, .60, .26), 4, .05)
        lueur(2, .7, 2.2, p["lueur"], 8, .1)
        for z, L in ((1.70, .82), (2.12, .72)):
            tablette(2 - L, 2 + L, z, 1.12, 1.38, clair(p["bois"], 1.2), "bois", p["lueur"], .040)
            for i in range(int(L * 15)):
                q = i // 3 + int(z)
                if (i + int(z * 3)) % 7 != 3:
                    vin(2 - L + .10 + i * (2 * L - .20) / (int(L * 15) - 1), 1.24, z, q, ((.035, .10, .04), (.09, .025, .02), (.60, .44, .10))[q % 3], 1.05, ((.30, .015, .03), OR_, (.04, .04, .05))[q % 3], q % 4 == 0)
        fronton("Vins de garde", 2, 3.03, 1.10, .19, clair(p["bois"], .8), OR_, 1.20, "georgiaz", .13)
    elif plan == "milieu":
        vitrine(9, 1.3)
        for x in (0, 1, 2):
            cav_comptoir(r, x, p)
        cav_caviste(r, .98, p)
        # A barrel on end for a table, those who taste.
        personne(r, 3.30, .92, (.055, .10, .11), (.05, .055, .08), longs=True, veste=(.24, .10, .05), peau=(.60, .40, .31), poil=(.42, .24, .08), mains=((-.16, -.30, 1.02), (.18, -.34, 1.30)), manches=.95)
        verre_vin(3.50, .52, 1.28, (.62, .46, .10), 1.3)
        for k in range(22):
            a, b = TAU * k / 22, TAU * (k + .94) / 22
            q = lambda s, t: (lambda R, h: (3.60 + R * math.cos(a + (b - a) * s), .30 + R * math.sin(a + (b - a) * s), h))(.25 + .055 * math.sin(math.pi * t), .86 * t)
            objet(tole(1, 1, q, "bois", (3, 14)), (0, 0, 0), ton(r, clair(p["bois"], 1.6), .16))
        for t in (.08, .26, .74, .92):
            R = .254 + .055 * math.sin(math.pi * t)
            objet(tole(1, 1, lambda s, v: (3.60 + R * math.cos(TAU * s), .30 + R * math.sin(TAU * s), .86 * t + .045 * (v - .5)), "metal", (48, 2)), (0, 0, 0), (.20, .19, .19))
        rond(3.60, .30, .86, [(.29, 0), (.295, .012), (.29, .030), (.001, .031)], clair(p["bois"], 1.3), "bois", 48), verre_vin(3.44, .24, .89, (.20, .005, .012), 1.3), coupe(r, 3.66, .22, .892, .095, .065), vin(3.78, .34, .89, 3, e=1.15)
    else:
        cav_caisses(r, 0, p), cav_carafe(r, 3, p), cav_roue(r, .05, p), cav_roue(r, 2.95, p)


# ---- Fruit and vegetables.

FRUITS = ["tomate", "pomme", "orange", "citron", "pommev", "raisin", "banane", "aubergine", "poivron", "carotte"]
PRIX_ = {"tomate": 24, "pomme": 25, "pommev": 25, "banane": 26, "orange": 27, "raisin": 28, "citron": 29, "poivron": 30}


def ardoise_(k, x, y, z, w=.17, h=.13, pic=True):
    """A slate with its price, on a pick or on an edge."""
    if pic:
        tube([(x, y + .008, z - .10), (x, y + .008, z + .02)], .004, ACIER, "chrome", 6)
    image(k, x - w / 2, y, z, w, h, tilt=-.10, ep=.008)


def planches_(r, x0, x1, p, z0=0, z1=3.2):
    dos(x0, clair(p["mur"], .6), "mat", x1), lames(x0, x1, z0, z1, .125, p["mur"], r, 1.41, "bois")


def cageot_(r, x, y, z, w, sorte, tilt=.55):
    """The crate of etals.py, without its own price where a slate says it."""
    cageot(r, x, y, z, w, sorte, tilt, .32)


def pri_gradins(r, x0, p):
    """Crates in stairs up to the eye, baskets, slates."""
    planches_(r, x0, x0 + 1, p)
    s = r.sample([f for f in FRUITS if f != "aubergine"], 8)
    for j, (y, z) in enumerate(((.98, .30), (1.02, .78), (1.06, 1.26), (1.08, 1.74))):
        bloc(x0 + .01, x0 + .99, y + .02, 1.40, z - .05, z - .015, clair(p["bois"], .55), "bois", .006)
        for i in range(2):
            cageot_(r, x0 + .255 + i * .49, y, z, .46, s[(j * 2 + i) % 8])
            if s[(j * 2 + i) % 8] in PRIX_:
                ardoise_(PRIX_[s[(j * 2 + i) % 8]], x0 + .16 + i * .49, y - .125, z + .035, .15, .115, False)
        lueur(x0 + .5, .72, z + .42, p["lueur"], 1.6, .06)
    for q in (0, .965):
        bloc(x0 + q, x0 + q + .035, 1.0, 1.40, 0, 2.18, clair(p["bois"], .7), "bois", .006)
    bloc(x0, x0 + 1, 1.0, 1.40, 2.16, 2.20, clair(p["bois"], .8), "bois", .008), bloc(x0 + .04, x0 + .96, 1.03, 1.045, 2.146, 2.158, p["lueur"], "neon", 0)
    for i in range(3):
        k = r.randrange(3)
        x = x0 + .20 + i * .30
        if k == 0:
            sculpte("ananas", x, 1.18, 2.20, 1.15)
        elif k == 1:
            sculpte("chou", x, 1.18, 2.20, 1.15, r.uniform(-.4, .4))
        else:
            rond(x, 1.18, 2.20, [(.085, 0), (.11, .12), (.115, .13), (.105, .125)], (.46, .26, .10), "tissu", 36)
            for u in range(9):
                fruit(r, x + .06 * math.cos(u * .8) * (u < 8), 1.17 + .06 * math.sin(u * .8) * (u < 8), 2.31 + .03 * (u == 8), "pommev" if i % 2 else "citron", .9)


def pri_bocaux(r, x0, p):
    """Jams and pickles, paper bags, a scale; onions and garlic hung."""
    planches_(r, x0, x0 + 1, p), placard(x0, x0 + 1, dict(p, bois=clair(p["bois"], .8)))
    for j, z in enumerate((1.42, 1.84, 2.26)):
        tablette(x0 + .03, x0 + .97, z, 1.10, 1.40, p["bois"], "bois", p["lueur"])
        c = r.sample([(.50, .02, .02), (.72, .34, .02), (.20, .30, .04), (.18, .02, .10), (.76, .52, .06), (.56, .10, .02)], 4)
        for i in range(8):
            x, q = x0 + .10 + i * .114, c[i // 2]
            rond(x, 1.22, z, [(.044, 0), (.047, .008), (.047, .105), (.040, .125), (.040, .132)], ton(r, q), n=26), rond(x, 1.22, z + .130, [(.050, 0), (.046, .010), (.044, .022), (.001, .024)], r.choice([p["accent"], (.74, .70, .60)]) if i % 2 else clair(p["mur"], 2), "tissu", 26), rond(x, 1.22, z + .036, [(.0476, 0), (.0476, .045)], (.76, .72, .60), "mat", 26)
            if j != 1:
                rond(x + .02, 1.33, z, [(.044, 0), (.047, .008), (.047, .205), (.040, .225), (.040, .245)], ton(r, clair(q, .8)), n=24)
    balance(x0 + .28, 1.10, .92, clair(p["accent"], 1.1), .80)
    for i in range(3):
        fruit(r, x0 + .24 + i * .045, 1.19, 1.36, "pomme", .8)
    for i in range(3):
        bloc(x0 + .54 + i * .13, x0 + .65 + i * .13, 1.10 + .03 * i, 1.18 + .03 * i, .92, 1.12 + .03 * (i % 2), (.44, .27, .13), "mat", .004)
        for u in range(3):
            fruit(r, x0 + .565 + i * .13 + u * .030, 1.12 + .03 * i, 1.10 + .03 * (i % 2), ("carotte", "pommev", "orange")[i], .62)
    for i in range(3):
        x = x0 + .18 + i * .32
        (ail if (i + r.randrange(2)) % 2 else piments)(r, x, 1.20, 3.10)
    tube([(x0 + .04, 1.20, 3.10), (x0 + .96, 1.20, 3.10)], .014, clair(p["bois"], .6), "bois", 10)


def pyramide(r, x, y, z, sorte, n=5, e=1.0):
    """Fruit piled on a square foot."""
    d = {"orange": .072, "pomme": .070, "pommev": .070, "citron": .062, "tomate": .068}.get(sorte, .07) * e
    for j in range(n):
        m = n - j
        for a in range(m):
            for b in range(m):
                if b == 0 or a in (0, m - 1) or j == n - 1:
                    fruit(r, x + (a - (m - 1) / 2) * d, y + (b - (m - 1) / 2) * d * .9, z + j * d * .74, sorte, e)


def pri_pyramide(r, x0, p):
    """A stall: a skirt in stripes, crates that lean, pyramids."""
    bloc(x0 + .01, x0 + .99, .56, 1.0, 0, .72, clair(p["bois"], .5), "bois", 0), bloc(x0, x0 + 1, .50, 1.02, .70, .745, p["bois"], "bois", .010)
    for i in range(10):
        a = x0 + i * .1
        objet(tole(1, 1, lambda s, t: (a + .1 * s, .515 + .012 * math.sin(s * math.pi) * -1 + .02 * (1 - t), .05 + .65 * t), "tissu", (8, 6)), (0, 0, 0), clair(p["accent"], 1.1) if i % 2 else (.74, .71, .62))
        rond(a + .05, .505, .652, [(.050, 0), (.050, .004), (.001, .005)], clair(p["accent"], 1.1) if i % 2 else (.74, .71, .62), "tissu", 24, math.pi / 2)
    bloc(x0, x0 + 1, .488, .502, .66, .735, clair(p["mur"], 1.3), "laque", .004)
    s = r.sample(["orange", "pomme", "citron", "pommev", "tomate"], 3)
    if r.random() < .5:
        for i in range(2):
            pyramide(r, x0 + .26 + i * .48, .76, .765, s[i], 5), ardoise_(PRIX_[s[i]], x0 + .26 + i * .48, .53, .745, .16, .12, False)
    else:
        a, b = r.sample(["raisin", "banane", "poivron", "carotte"], 2)
        cageot_(r, x0 + .26, .60, .75, .46, a, .60), cageot_(r, x0 + .75, .60, .75, .46, b, .60)


def pri_marchand(r, x0, p):
    f = r.random() < .5
    personne(r, x0 + .5, 1.20, r.choice([(.55, .16, .05), (.10, .20, .32)]), tablier=clair(p["mur"], 1.4), coiffe=None if f else "casquette", chignon=f, moustache=not f, peau=r.choice([(.44, .26, .17), (.62, .40, .30)]), poil=(.06, .028, .014), mains=((-.18, -.36, 1.24), (.18, -.36, 1.24)), manches=.5)
    bloc(x0 + .38, x0 + .62, .76, .90, 1.10, 1.12, p["bois"], "bois", .004)
    for i in range(3):
        bloc(x0 + .36, x0 + .64, .75, .762, 1.12 + i * .036, 1.15 + i * .036, ton(r, p["bois"]), "bois", .003)
    for i in range(7):
        fruit(r, x0 + .40 + (i % 4) * .066, .80 + .04 * (i // 4), 1.215 + .022 * (i // 4), r.choice(["pomme", "orange", "tomate"]) if i % 2 else "pommev", .9)


def pri_socle(x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .455, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .048, .062, .44, .50, clair(p["mur"], 1.3), "laque", .004), lampes_bas(x0, (1, .92, .76), 9)


def pri_cagettes(r, x0, p):
    pri_socle(x0, p)
    s = r.sample(["tomate", "citron", "raisin", "pomme", "orange", "banane"], 4)
    for i in range(2):
        cageot_(r, x0 + .26 + i * .48, .14, .51, .45, s[i], .60), cageot_(r, x0 + .26 + i * .48, .34, .76, .45, s[2 + i], .60)
        ardoise_(PRIX_[s[2 + i]], x0 + .26 + i * .48, .40, 1.02, .19, .145)


def pri_gros(r, x0, p):
    """A melon cut open, pineapples, cabbages, a pyramid."""
    pri_socle(x0, p), sculpte("pasteque", x0 + .22, .26, .50, 1.15, .10, .10)
    for i in range(3):
        sculpte("ananas", x0 + .10 + i * .15, .44, .62, 1.35)
    bloc(x0 + .03, x0 + .48, .38, .50, .50, .62, clair(p["bois"], .8), "bois", .004)
    s = r.choice(["orange", "pommev", "tomate"])
    pyramide(r, x0 + .72, .28, .51, s, 5, 1.05)
    for i in range(2):
        sculpte("chou", x0 + .58 + i * .28, .46, .50, 1.3)
    ardoise_(31, x0 + .46, .10, .505, .13, .10, False), ardoise_(PRIX_[s], x0 + .74, .09, .505, .15, .115, False)


def pri_bache(r, x0, p):
    """The striped awning, what hangs from it."""
    for i in range(8):
        a, c = x0 + i / 8, clair(p["accent"], 1.05) if i % 2 else (.70, .67, .58)
        objet(tole(1, 1, lambda s, t: (a + s / 8, .10 + .30 * t, 2.92 + .28 * t), "tissu", (4, 4)), (0, 0, 0), c), objet(tole(1, 1, lambda s, t: (a + s / 8, .098, 2.92 - (.10 + .040 * math.sin(math.pi * s)) * (1 - t)), "tissu", (12, 4)), (0, 0, 0), clair(c, .92))
    tube([(x0, .094, 2.92), (x0 + 1, .094, 2.92)], .008, (.70, .67, .58), "tissu", 8)
    q = [0, 1, 2]
    r.shuffle(q)
    for i, k in enumerate(q):
        x = x0 + .18 + i * .32
        if k == 0:
            ail(r, x, .34, 2.96, 6)
        elif k == 1:
            ficelle(x, .34, 2.62, 2.96)
            for j in range(3):
                fruit(r, x + (j - 1) * .055, .32 - .02 * (j == 1), 2.50 - .05 * (j == 1), "banane", 1.15)
        else:
            tube([(x, .34, 2.72), (x, .34, 2.96)], .005, NOIR2, "laque", 6), rond(x, .34, 2.56, [(.14, 0), (.142, .006), (.09, .07), (.03, .12), (.022, .16)], clair(p["mur"], 1.8), "laque", 40), boul(x, .33, 2.565, .048, p["lueur"], "neon")


def primeur(r, plan):
    p = PALETTES["primeur"]
    if plan == "fond":
        mur(p["mur"]), pri_gradins(r, 0, p), pri_bocaux(r, 3, p), planches_(r, 1, 3, p)
        # The cart: two great wheels, its shafts, a hill of all that grows.
        bloc(1.10, 2.90, .98, 1.38, .62, .70, clair(p["bois"], .9), "bois", .010)
        for z in (.70, .80, .90):
            bloc(1.08, 2.92, .96, .985, z + .01, z + .085, ton(r, clair(p["accent"], .9), .1), "bois", .006)
        for x in (1.12, 1.70, 2.30, 2.86):
            bloc(x, x + .03, .945, .965, .62, 1.02, clair(p["bois"], .8), "bois", .005)
        for x in (1.52, 2.48):
            for R, e, c, m in ((.34, .030, clair(p["mur"], 2.0), "laque"), (.368, .010, (.20, .19, .19), "metal"), (.07, .034, clair(p["accent"], 1.0), "laque")):
                tube(cercle(x, .90, .37, R, 0, 360, 52), e, c, m, 12)
            for k in range(12):
                a = TAU * k / 12
                tube([(x + .07 * math.cos(a), .90, .37 + .07 * math.sin(a)), (x + .33 * math.cos(a), .90, .37 + .33 * math.sin(a))], lambda t: .016 - .004 * math.sin(math.pi * t), clair(p["mur"], 2.0), "laque", 8)
            boul(x, .875, .37, .040, OR_, "chrome")
        for i, s in enumerate(("citron", "tomate", "raisin", "pomme")):
            cageot_(r, 1.32 + i * .455, 1.0, .98, .42, s, .62)
        for i in range(3):
            sculpte("pasteque" if i == 1 else "chou", (1.42, 2.0, 2.58)[i], 1.20, 1.32, (1.25, 1.35, 1.25)[i])
        for x in (1.17, 1.67, 2.33, 2.83):
            sculpte("ananas", x, 1.22, 1.30, 1.45)
        for i, (x, k) in enumerate(((1.32, 29), (1.775, 24), (2.23, 28), (2.685, 25))):
            ardoise_(k, x, .93, .80, .19, .145, False)
        # The board over it, its lamps.
        fronton("Fruits & Légumes", 2, 2.62, 1.86, .34, clair(p["accent"], .55), (.80, .74, .58), 1.30, "georgiaz", .215, "laque", (.76, .60, .30))
        for x in (1.35, 2.0, 2.65):
            tube(courbe([(x, 1.38, 2.92), (x, 1.12, 2.98), (x, 1.02, 2.88)]), .009, NOIR2, "metal"), rond(x, 1.02, 2.82, [(.080, 0), (.074, .02), (.03, .06)], clair(p["mur"], 1.6), n=32), rond(x, 1.02, 2.817, [(.066, 0), (.066, .006)], p["lueur"], "neon", 28), lueur(x, .90, 2.72, p["lueur"], 3, .06)
        for i, k in enumerate((61, 26, 30)):
            bloc(1.40 + i * .44, 1.72 + i * .44, 1.37, 1.40, 1.95, 2.27, clair(p["bois"], .6), "bois", .006), image(k, 1.415 + i * .44, 1.36, 1.965, .29, .29)
        lueur(2, .7, 1.8, p["lueur"], 8, .15)
    elif plan == "milieu":
        vitrine(9, 1.3)
        for x in (0, 1, 2, 3):
            pri_pyramide(r, x, p)
        pri_marchand(r, .55, p), balance(3.0, .68, .745, clair(p["accent"], 1.1), 1.05)
        personne(r, 2.45, 1.20, (.62, .56, .42), tablier=clair(p["mur"], 1.4), coiffe="feutre", couvre=(.62, .46, .22), barbe=True, peau=(.56, .35, .25), poil=(.34, .31, .28), mains=((-.24, -.32, 1.16), (.20, -.34, 1.36)), manches=.55)
        fruit(r, 2.67, .80, 1.37, "tomate", 1.25)
    else:
        pri_cagettes(r, 0, p), pri_gros(r, 3, p)
        for x in range(4):
            pri_bache(random.Random(x * 7 + 1), x, p) if x in (0, 3) else [objet(tole(1, 1, lambda s, t, a=x + i / 8: (a + s / 8, .10 + .30 * t, 2.92 + .28 * t), "tissu", (4, 4)), (0, 0, 0), c) and objet(tole(1, 1, lambda s, t, a=x + i / 8: (a + s / 8, .098, 2.92 - (.10 + .040 * math.sin(math.pi * s)) * (1 - t)), "tissu", (12, 4)), (0, 0, 0), clair(c, .92)) for i in range(8) for c in [clair(p["accent"], 1.05) if i % 2 else (.70, .67, .58)]]
        tube([(0, .094, 2.92), (4, .094, 2.92)], .008, (.70, .67, .58), "tissu", 8)


# ---- The fishmonger.

def carreaux_bleus(r, x0, x1, z0, z1, p, w=.125, h=.125):
    dos(x0, clair(p["mur"], .5), "mat", x1)
    b = clair(p["bois"], .88)
    carreaux(x0, x1, z0, z1, w, h, lambda i, j: ton(r, p["mur"], .22) if (j % 7 in (0, 1) or (i + j) % 9 == 0) else ton(r, b, .06), 1.40)


def glace_pilee(r, x0, x1, y0, y1, z0, z1, n=170):
    """Crushed ice on a slope."""
    g = r.uniform(0, 9)
    fx = lambda s, t: (x0 + (x1 - x0) * s, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t + .008 * math.sin(s * (x1 - x0) * 70 + g) * math.sin(t * 30 + g) + .006 * math.sin(s * (x1 - x0) * 131 + t * 60))
    objet(tole(1, 1, fx, "laque", (60, 24)), (0, 0, 0), (.62, .74, .80)), bloc(x0, x1, y0 - .002, y0 + .004, z0 - .03, z0 + .004, (.62, .74, .80), "laque", 0)
    for _ in range(int(n * (x1 - x0))):
        s, t = r.random(), r.random()
        q = fx(s, t)
        e = r.uniform(.009, .019)
        o_ = objet(boite(.02, .02, .02, "laque", .004), (q[0], q[1], q[2] - .004), r.choice([(.70, .80, .84), (.56, .70, .78), (.78, .84, .86)]), None, r.uniform(0, 6), r.uniform(0, 3), e / .02)
        o_.rotation_euler[1] = r.uniform(0, 3)


def bestiole(r, k, x, y, z, e=1.0, tilt=-.25):
    """One of those that lie on the ice."""
    if k in ("bar", "dorade", "rouget", "saumon"):
        c, d, q = {"bar": ((.46, .50, .54), (.20, .23, .27), .95), "dorade": ((.62, .60, .56), (.40, .34, .26), 1.0), "rouget": ((.74, .20, .12), (.60, .12, .07), .85), "saumon": ((.60, .54, .54), (.26, .24, .28), 1.45)}[k]
        for o_ in sculpte("poisson", x, y, z, e * q, 0, tilt, {"corps": ton(r, c), "queue": d, "dorsale": d}):
            if k == "dorade":
                o_.scale[2] *= 1.30
            if k == "saumon":
                o_.scale[2] *= .80
    elif k == "homard":
        sculpte("homard", x, y, z, e * .95, r.uniform(-.1, .1), tilt)
    elif k == "crabe":
        sculpte("crabe", x, y, z, e, r.uniform(-.2, .2), tilt * .5)
    elif k == "coquille":
        c = r.choice([(.72, .36, .22), (.78, .60, .46), (.60, .24, .20)])
        sculpte("coquille", x, y, z, e, 0, tilt + r.uniform(-.1, .1), {"cotes": c, "fond": clair(c, .75), "oreilles": c})
    elif k == "huitre":
        o_ = sculpte("huitre", x, y, z, e, 0, tilt)
        a = r.uniform(-.7, .7)
        for q in o_:
            q.rotation_euler[1] = a
    elif k == "citron":
        with groupe(x, y, z + .028 * e, e=e, tilt=.2):
            rond(0, 0, 0, [(.030, 0), (.030, .004), (.001, .006)], (.82, .66, .05), "laque", 28, math.pi / 2), rond(0, -.006, 0, [(.026, 0), (.001, .001)], (.84, .80, .56), "laque", 28, math.pi / 2)
            for j in range(8):
                a = TAU * j / 8
                boul(.014 * math.cos(a), -.008, .014 * math.sin(a), (.0065, .002, .0065), (.82, .68, .12))
    elif k == "moules":
        for _ in range(20):
            o_ = objet(boule(.02, "laque"), (x + r.uniform(-.085, .085) * e, y + r.uniform(-.03, .03), z + r.uniform(.005, .040) * e), r.choice([(.018, .020, .045), (.030, .024, .040), (.05, .05, .08)]), None, r.uniform(0, 6), r.uniform(-.6, .6), (1.5 * e, .62 * e, .80 * e))
            o_.rotation_euler[1] = r.uniform(-.8, .8)
    else:
        # Prawns, curled.
        for i in range(7):
            a0, u, v = r.uniform(-.4, .4), x + (i - 3) * .030 * e, y + r.uniform(-.02, .02)
            tube([(u + .022 * e * math.cos(a0 + q * .24), v, z + .028 * e + .022 * e * math.sin(a0 + q * .24)) for q in range(15)], lambda t: e * (.0095 * (1 - t) ** .5 + .0025) * (1 + .12 * abs(math.sin(t * 22))), ton(r, (.78, .30, .16)), "laque", 8)


def persils(r, x0, x1, y, z):
    persil(r, x0, y, z, x1 - x0)


def poi_etagere(r, x0, p):
    """Tiles; tins of sardines in towers, jars, soup in bottles; a rudder's wheel or a buoy."""
    carreaux_bleus(r, x0, x0 + 1, .9, 3.2, p), meuble_inox(x0, x0 + 1, p)
    for j, z in enumerate((1.36, 1.74)):
        tablette(x0 + .04, x0 + .96, z, 1.10, 1.39, clair(p["bois"], 1.0), "laque", p["lueur"], .028)
        if j == 0:
            for i in range(4):
                for u in range(r.choice((3, 4, 5))):
                    a = x0 + .16 + i * .226
                    c = r.choice([(.55, .10, .04), (.05, .20, .40), (.76, .56, .10), (.10, .34, .28)])
                    bloc(a - .078, a + .078, 1.16, 1.28, z + u * .043, z + .041 + u * .043, OR_, "chrome", .016), bloc(a - .066, a + .066, 1.156, 1.162, z + .007 + u * .043, z + .034 + u * .043, c, "laque", .004), bloc(a - .030, a + .034, 1.1545, 1.157, z + .016 + u * .043, z + .025 + u * .043, (.76, .73, .64), "mat", 0)
        else:
            for i in range(7):
                x, c = x0 + .12 + i * .127, r.choice([(.50, .20, .06), (.66, .42, .16), (.40, .10, .04), (.24, .30, .12)])
                rond(x, 1.22, z, [(.042, 0), (.045, .008), (.045, .16), (.030, .195), (.022, .20), (.022, .22)], c, n=26), rond(x, 1.22, z + .218, [(.026, 0), (.026, .022), (.001, .024)], OR_, "chrome", 20), rond(x, 1.22, z + .045, [(.0456, 0), (.0456, .07)], (.76, .74, .66), "mat", 26), boul(x, 1.172, z + .080, (.018, .003, .009), (.05, .17, .34))
    k = r.randrange(3)
    x, z = x0 + .5, 2.55
    if k == 0:
        # A wheel.
        for R, e in ((.26, .024), (.19, .008), (.065, .030)):
            tube(cercle(x, 1.33, z, R, 0, 360, 56), e, (.24, .10, .04) if e > .01 else OR_, "bois" if e > .01 else "chrome", 12)
        for i in range(8):
            a = TAU * i / 8
            tube([(x + .05 * math.cos(a), 1.33, z + .05 * math.sin(a)), (x + .36 * math.cos(a), 1.33, z + .36 * math.sin(a))], lambda t: .013 + .007 * math.sin(t * 14) ** 2, (.26, .11, .045), "bois", 10)
        boul(x, 1.30, z, .038, OR_, "chrome")
    elif k == 1:
        # A lifebuoy, its rope.
        objet(tole(1, 1, lambda s, t: ((.235 + .070 * math.cos(TAU * t)) * math.cos(TAU * s), .055 * math.sin(TAU * t), (.235 + .070 * math.cos(TAU * t)) * math.sin(TAU * s)), "laque", (64, 16)), (x, 1.32, z), (.74, .71, .64))
        for i in range(4):
            a0 = TAU * (i + .5) / 4 - .26
            objet(tole(1, 1, lambda s, t: ((.235 + .074 * math.cos(TAU * t)) * math.cos(a0 + .52 * s), .059 * math.sin(TAU * t), (.235 + .074 * math.cos(TAU * t)) * math.sin(a0 + .52 * s)), "laque", (14, 16)), (x, 1.32, z), clair(p["accent"], 1.0))
        tube([(x + (.325 + .020 * math.sin(4 * TAU * q / 64 + 1.57)) * math.cos(TAU * q / 64), 1.30, z + (.325 + .020 * math.sin(4 * TAU * q / 64 + 1.57)) * math.sin(TAU * q / 64)) for q in range(65)], .009, (.62, .50, .32), "mat", 8)
    else:
        # A great fish of wood.
        for o_ in sculpte("poisson", x + .02, 1.30, z - .10, 2.05, c={"corps": (.10, .28, .42), "queue": clair(p["accent"], 1), "dorsale": clair(p["accent"], 1), "ventrale": clair(p["accent"], 1), "pectorale": (.74, .70, .58)}):
            pass
        tube([(x - .2, 1.33, z + .14), (x, 1.35, z + .42), (x + .2, 1.33, z + .12)], .005, (.62, .50, .32), "mat", 6)
    lueur(x, .9, 2.4, p["lueur"], 4, .1)
    for i in range(3):
        image(56 + 6 + i % 2, x0 + .10 + i * .29, 1.06, .925, .22, .20, tilt=-.10, ep=.01) if i != 1 else rond(x, 1.18, .92, [(.09, 0), (.13, .12), (.135, .13), (.12, .12), (.001, .10)], INOX, "chrome", 40)


def poi_aquarium(r, x0, p):
    """Lit water, those who wait in it."""
    carreaux_bleus(r, x0, x0 + 1, 0, 3.2, p), bloc(x0 + .02, x0 + .98, 1.02, 1.40, 0, .62, clair(p["mur"], .8), "laque", .008), bloc(x0, x0 + 1, .98, 1.40, .60, .67, p["metal"], "metal", .010)
    a, b, z0, z1 = x0 + .04, x0 + .96, .67, 1.98
    for k in range(12):
        t = k / 11
        bloc(a, b, 1.37, 1.39, z0 + (z1 - z0) * k / 12, z0 + (z1 - z0) * (k + 1) / 12, (.010 + .05 * t, .16 + .32 * t, .30 + .34 * t), "lampe", 0)
    for q in (a - .02, b - .015):
        bloc(q, q + .035, .99, 1.40, z0, z1, p["metal"], "metal", .004)
    bloc(x0, x0 + 1, .98, 1.40, z1, z1 + .10, p["metal"], "metal", .010), bloc(a, b, 1.10, 1.13, z1 - .014, z1 - .002, (.70, .95, 1), "neon", 0), lueur(x0 + .5, 1.05, z1 - .12, (.62, .92, 1), 4, .08)
    # Sand, stones, weed, bubbles.
    objet(tole(1, 1, lambda s, t: (a + (b - a) * s, 1.04 + .32 * t, z0 + .035 + .05 * t + .012 * math.sin(s * 17) * math.sin(t * 5 + s * 9)), "mat", (40, 8)), (0, 0, 0), (.56, .42, .24))
    for _ in range(9):
        q = r.uniform(.05, .95)
        boul(a + (b - a) * q, r.uniform(1.12, 1.30), z0 + .06, (r.uniform(.03, .09), .05, r.uniform(.03, .08)), ton(r, (.16, .19, .20), .4), "mat")
    for _ in range(8):
        q, h, g = a + (b - a) * r.uniform(.04, .96), r.uniform(.25, .75), r.uniform(0, 6)
        tube([(q + .025 * math.sin(k * .9 + g), 1.30, z0 + .05 + h * k / 12) for k in range(13)], lambda t: .010 * (1 - t) + .003, r.choice([(.05, .26, .10), (.22, .24, .05), (.30, .06, .10)]), "laque", 6)
    for i in range(6):
        k = r.choice(["bar", "dorade", "rouget"])
        with groupe(a + .13 + r.uniform(0, .62), 1.08 + .06 * (i % 3), z0 + .28 + i * .155, turn=r.choice((0, math.pi)) if i % 2 else 0):
            bestiole(r, k, 0, 0, 0, r.uniform(.45, .72), 0)
    for i in range(2):
        sculpte("homard", a + .24 + i * .42, 1.06, z0 + .03, .74, r.uniform(-.2, .2), -.5)
    sculpte("crabe", a + .47, 1.05, z0 + .04, .72)
    for c in range(2):
        x = a + r.uniform(.1, .85)
        for k in range(14):
            boul(x + .012 * math.sin(k * 1.7), 1.06, z0 + .16 + k * .080, r.uniform(.004, .010), (.70, .88, .92), "verre")
    vitre(a, b, 1.0, z0, z1)
    # Over it: baskets of rope, floats.
    tablette(x0 + .04, x0 + .96, 2.34, 1.12, 1.39, clair(p["bois"], 1.0), "laque", p["lueur"], .028)
    for i in range(4):
        x, R = x0 + .16 + i * .225, r.uniform(.075, .095)
        flotteur(x, 1.24, 2.34 + R, R, r.choice([(.06, .34, .36), (.10, .26, .46), (.42, .52, .30), (.60, .28, .06)]))


def flotteur(x, y, z, R, c):
    """A ball of glass in its net."""
    objet(boule(.1, "laque"), (x, y, z), c, scale=R * 10)
    for i in range(6):
        a = TAU * i / 6
        tube([(x + R * 1.03 * math.cos(b) * math.cos(a), y + R * 1.03 * math.cos(b) * math.sin(a), z + R * 1.03 * math.sin(b)) for b in [-1.5 + 3 * k / 14 for k in range(15)]], .0048, (.60, .48, .30), "mat", 6)
    for h in (-.45, 0, .45):
        q = (1 - h * h) ** .5 * R * 1.03
        tube([(x + q * math.cos(TAU * k / 28), y + q * math.sin(TAU * k / 28), z + h * R) for k in range(29)], .0048, (.60, .48, .30), "mat", 6)


def poi_glace(r, x0, p):
    """The slab: ice that slopes to the street, rows on it."""
    bloc(x0, x0 + 1, .56, 1.0, 0, .74, clair(p["mur"], .7), "laque", 0)
    for i in range(8):
        for j in range(5):
            c = p["mur"] if (i + j) % 2 else clair(p["bois"], 1.08)
            bloc(x0 + i * .125 + .003, x0 + i * .125 + .122, .545, .562, .10 + j * .125 + .003, .10 + j * .125 + .122, ton(r, c, .08), "laque", .004)
    bloc(x0, x0 + 1, .53, 1.0, 0, .10, p["metal"], "metal", .006), bloc(x0, x0 + 1, .47, 1.02, .725, .775, p["metal"], "metal", .010), bloc(x0, x0 + 1, .478, .486, .712, .722, p["lueur"], "neon", 0), glace_pilee(r, x0 + .005, x0 + .995, .49, .98, .785, 1.02)
    a, b, c, d = r.sample(["bar", "dorade", "rouget", "saumon", "crevette", "coquille", "crabe"], 4)
    for (q, k), (y, z) in zip(((.27, a), (.76, b), (.27, c), (.76, d)), ((.56, .80), (.56, .80), (.80, .925), (.80, .925))):
        if k in ("bar", "dorade", "rouget"):
            for i in range(2):
                bestiole(r, k, x0 + q + (i - .5) * .045, y + i * .07, z + i * .045, 1.06, -.55)
        elif k == "saumon":
            bestiole(r, k, x0 + q, y, z, 1.0, -.55)
        elif k == "coquille":
            for i in range(4):
                bestiole(r, k, x0 + q + (i - 1.5) * .115, y, z, .95, -.45)
        elif k == "crabe":
            for i in range(2):
                bestiole(r, k, x0 + q + (i - .5) * .23, y + .02, z, .62, -.2)
        else:
            for i in range(2):
                bestiole(r, k, x0 + q + (i - .5) * .20, y + .05 * i, z + .02 * i, 1.05)
    k = {"bar": 34, "dorade": 35, "rouget": 63, "saumon": 38, "crevette": 63, "coquille": 39, "crabe": 33}
    ardoise_(k[a], x0 + .06, .50, .80, .10, .085), ardoise_(k[d], x0 + .52, .74, .975, .11, .09)
    for q in (.50, .97):
        persils(r, x0 + q - .04, x0 + q + .02, .60, .83)


def poi_marin(r, x0, p):
    """A hat of wool, an apron of oilcloth."""
    personne(r, x0 + .5, 1.20, (.045, .075, .15), tablier=(.72, .44, .03), coiffe="bonnet", couvre=clair(p["accent"], .9), barbe=True, col="roule", peau=r.choice([(.62, .38, .28), (.40, .24, .16)]), poil=r.choice([(.55, .52, .48), (.30, .10, .03)]), mains=((-.20, -.36, 1.22), (.20, -.36, 1.26)), manches=.65)
    bestiole(r, "saumon", x0 + .51, .76, 1.185, 1.25, 0)


def poi_socle(r, x0, p):
    bloc(x0 + .02, x0 + .98, .06, .54, .45, .50, p["metal"], "metal", .010), bloc(x0 + .02, x0 + .98, .048, .062, .456, .468, p["lueur"], "neon", 0), glace_pilee(r, x0 + .03, x0 + .97, .10, .52, .525, .72, 130), lampes_bas(x0, (.92, .97, 1), 8)


def poi_crustaces(r, x0, p):
    poi_socle(r, x0, p)
    for q, e in ((.20, 1.05), (.78, .95)):
        bestiole(r, "homard", x0 + q, .32, .62, e, -.35)
    for q, y, z in ((.49, .16, .56), (.50, .38, .67)):
        bestiole(r, "crabe", x0 + q, y, z, .95)
    for q in (.10, .30, .70, .90):
        bestiole(r, r.choice(["crevette", "coquille"]), x0 + q, .13, .545, .80)
    ardoise_(32, x0 + .20, .036, .472, .13, .10, False), ardoise_(33, x0 + .66, .036, .472, .13, .10, False)


def poi_huitres(r, x0, p):
    """A tower of oysters on ice, its two trays; mussels."""
    poi_socle(r, x0, p)
    x = x0 + .36
    for z, R in ((.60, .24), (.86, .16)):
        rond(x, .32, z, [(R * .5, 0), (R, .014), (R * 1.02, .024), (.001, .016)], INOX, "chrome", 48), rond(x, .32, z + .018, [(R * .94, 0), (R * .80, .020), (.001, .026)], (.66, .76, .82), "laque", 40)
        n = 7 if R > .2 else 5
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2)
            bestiole(r, "huitre" if i % 3 else ("citron" if R > .2 else "coquille"), x + u * R * .84, .32 - (1 - u * u) ** .5 * R * .75, z + .024, .98)
            bestiole(r, r.choice(["huitre", "coquille"]), x + u * R * .55, .33, z + .06, .95) if i % 2 else None
    tube([(x, .32, .52), (x, .32, 1.06)], .011, INOX, "chrome", 10), bestiole(r, "homard", x, .30, .90, .62, -.1)
    bestiole(r, "moules", x0 + .78, .20, .58, 1.25), bestiole(r, "moules", x0 + .80, .32, .64, 1.3), bestiole(r, "dorade", x0 + .78, .44, .70, 1.05, -.45)
    ardoise_(36, x0 + .16, .036, .472, .13, .10, False), ardoise_(37, x0 + .80, .036, .472, .13, .10, False)


def poi_filet(r, x0, p):
    """A net in swags, balls of glass and corks in it; a ship's lamp."""
    c, n = (.50, .38, .22), 11
    g = lambda s, t: (x0 + s, .36 - .06 * math.sin(math.pi * t), 3.16 - .12 * t - .30 * math.sin(math.pi * s) * (.35 + .65 * t))
    for k in range(-7, n + 1):
        for s in (1, -1):
            pts = [((k + (q * 7 / 10 if s > 0 else 7 - q * 7 / 10)) / n, q / 10) for q in range(11)]
            pts = [g(u, t) for u, t in pts if 0 <= u <= 1]
            if len(pts) > 1:
                tube(pts, .0042, c, "mat", 5)
    for t, e in ((0, .008), (1, .011)):
        tube([g(k / 20, t) for k in range(21)], e, c, "mat", 8)
    for k in range(6):
        q = g((k + .5) / 6, 1)
        rond(q[0], q[1], q[2] - .014, [(.020, 0), (.024, .006), (.024, .024), (.020, .030), (.001, .031)], (.60, .34, .14), "mat", 16)
    for q, R in ((.30, .070), (.52, .090), (.72, .060)):
        u = g(q, .80)
        flotteur(u[0], u[1] - .06, u[2] - .02, R, r.choice([(.06, .34, .36), (.10, .26, .46), (.42, .52, .30)]))
    x, z = x0 + r.choice((.10, .90)), 2.50
    tube([(x, .36, z + .24), (x, .36, 3.2)], .006, OR_, "chrome", 6), rond(x, .36, z + .17, [(.075, 0), (.078, .01), (.03, .05), (.02, .075)], OR_, "chrome", 32), rond(x, .36, z - .02, [(.055, 0), (.062, .02), (.05, .03)], OR_, "chrome", 32), rond(x, .36, z, [(.040, 0), (.055, .03), (.055, .13), (.040, .17)], (1, .72, .36), "lampe", 28)
    for k in range(6):
        a = TAU * k / 6
        tube([(x + .062 * math.cos(a), .36 + .062 * math.sin(a), z), (x + .062 * math.cos(a), .36 + .062 * math.sin(a), z + .17)], .004, OR_, "chrome", 6)


def poissonnerie(r, plan):
    p = PALETTES["poissonnerie"]
    if plan == "fond":
        mur(p["mur"]), poi_etagere(r, 0, p), poi_aquarium(r, 3, p)
        # The harbour painted on its tiles, in a border of blue; the sink of steel below.
        carreaux_bleus(r, 1, 3, .9, 3.2, p), meuble_inox(1, 3, p)
        for i in range(16):
            for z in (1.12, 2.50):
                bloc(1.0 + i * .125 + .003, 1.125 + i * .125 - .003, 1.375, 1.395, z, z + .119, ton(r, clair(p["mur"], .9), .12), "laque", .006), boul(1.0625 + i * .125, 1.372, z + .06, (.030, .005, .030), (.62, .46, .14) if i % 2 else (.62, .68, .68))
        tableau("faience.png", 1.0, 3.0, 1.372, 1.245, 2.50, 0, 1, 0, 1), fronton("La Criée", 2, 2.90, 1.10, .30, clair(p["mur"], .8), (.80, .84, .80), 1.26, "georgiaz", .22, "laque", (.70, .74, .74))
        for x in (1.35, 2.65):
            tube(courbe([(x, 1.40, 2.96), (x, 1.14, 3.02), (x, 1.02, 2.90)]), .010, OR_, "chrome"), rond(x, 1.02, 2.82, [(.095, 0), (.088, .02), (.035, .07), (.020, .09)], clair(p["accent"], .9), n=36), rond(x, 1.02, 2.817, [(.078, 0), (.078, .006)], (.92, .97, 1), "neon", 28)
        lueur(2, .6, 2.1, (1, .96, .90), 3, .2)
        bloc(1.30, 1.95, 1.0, 1.36, .90, .925, clair(p["metal"], .4), "metal", .004), tube(courbe([(1.62, 1.34, .92), (1.62, 1.33, 1.16), (1.62, 1.18, 1.20), (1.62, 1.12, 1.12)]), .014, INOX, "chrome"), balance(2.55, 1.06, .92, clair(p["accent"], 1.0), .80)
        for k in range(4):
            bloc(2.10 + k * .050, 2.125 + k * .050, 1.12, 1.125, 1.02, 1.12, (.05, .04, .04), "laque", .003), bloc(2.095 + k * .050, 2.130 + k * .050, 1.12, 1.123, .925, 1.02, INOX, "chrome", 0)
    elif plan == "milieu":
        vitrine(9, 1.4)
        for x in (0, 1, 2, 3):
            poi_glace(r, x, p)
        poi_marin(r, .58, p)
        personne(r, 2.95, 1.20, (.60, .62, .60), tablier=clair(p["mur"], 1.0), chignon=True, rayures=True, peau=(.36, .21, .14), poil=(.022, .013, .010), mains=((-.22, -.34, 1.24), (.18, -.36, 1.30)), manches=.5)
        bestiole(r, "homard", 3.13, .78, 1.27, .80, 0), bestiole(r, "coquille", 2.73, .80, 1.25, 1.1, 0)
    else:
        poi_crustaces(r, 0, p), poi_huitres(r, 3, p), poi_filet(r, .0, p), poi_filet(r, 3.0, p)


# ---------------------------------------------------------------- the eight older trades, a metre at a time

PALETTES.update(
    superette=dict(mur=(.66, .67, .66), bois=(.62, .63, .63), accent=(.03, .26, .36), metal=ACIER, lueur=(.86, .96, 1)),
    burger=dict(mur=(.72, .70, .65), bois=(.50, .025, .02), accent=(.80, .50, .05), metal=ACIER, lueur=(1, .62, .30)),
    boulangerie=dict(mur=(.56, .45, .31), bois=(.26, .12, .055), accent=(.05, .13, .09), metal=OR_, lueur=(1, .70, .38)),
    pub=dict(mur=(.02, .07, .045), bois=(.17, .055, .025), accent=(.42, .04, .03), metal=(.72, .30, .13), lueur=(1, .60, .28)),
    diner=dict(mur=(.045, .25, .26), bois=(.52, .018, .018), accent=(.76, .74, .69), metal=ACIER, lueur=(1, .04, .12)),
    pizzeria=dict(mur=(.66, .47, .27), bois=(.26, .13, .055), accent=(.50, .035, .02), metal=(.72, .30, .13), lueur=(1, .62, .28)),
    brasserie=dict(mur=(.45, .30, .15), bois=(.15, .045, .02), accent=(.33, .022, .026), metal=OR_, lueur=(1, .72, .40)),
    cremerie=dict(mur=(.74, .74, .71), bois=(.44, .25, .11), accent=(.42, .02, .02), metal=ACIER, lueur=(1, .84, .60)))


def rayon(r, x0, x1, y, z, haut, sortes, labs=None, fond=2):
    """`rangee`, its wrappers chosen among those."""
    tous = LABS[:]
    LABS[:] = labs or tous
    rangee(r, x0, x1, y, z, haut, sortes, fond, 1)
    LABS[:] = tous


def alcool(r, haut):
    return bouteille(r, haut, True)


def panneau(nom, x0, x1, z0, z1, c, y=1.36, brille=0.0):
    bloc(x0, x1, y, y + .03, z0, z1, c, "laque", .008), tableau(nom, x0 + .018, x1 - .018, y - .003, z0 + .018, z1 - .018, brille=brille)


def socle(x0, c, metal=OR_, lampe=(1, .86, .68)):
    bloc(x0 + .02, x0 + .98, .08, .56, .44, .50, c, "bois", .008), bloc(x0 + .02, x0 + .98, .070, .082, .452, .466, metal, "chrome", .002), lampes_bas(x0, lampe, 8)


def lampe_(x, z, c, lueur_, R=.15):
    tube([(x, .36, z + .16), (x, .36, 3.2)], .005, NOIR2, "laque", 6), rond(x, .36, z, [(R, 0), (R * 1.02, .010), (R * .60, .10), (.030, .15), (.022, .20)], c, "laque", 40), boul(x, .35, z + .008, .048, lueur_, "neon")


# The grocery.

def anc_rayon(r, x0, p):
    dos(x0, p["mur"]), etagere(r, x0, x0 + 1, .12, 2.42, 6, r.choice([[carton_, sachet, pot_carton], [bouteille, canette, bocal], [carton_, bocal, sachet]]), c=p["bois"], lumiere=p["lueur"])
    for i in range(4):
        bloc(x0 + .04 + i * .235, x0 + .25 + i * .235, 1.06, 1.38, 2.43, 2.43 + r.uniform(.18, .40), ton(r, (.52, .36, .20)), "mat", .006)


def anc_froid(r, x0, p):
    """A cold cupboard, light down its sides."""
    dos(x0, p["mur"]), bloc(x0 + .02, x0 + .98, 1.36, 1.40, .2, 2.3, (.10, .13, .15), "mat", 0), bloc(x0, x0 + 1, .98, 1.42, 0, .20, NOIR2, "laque", .01), bloc(x0, x0 + 1, .98, 1.42, 2.28, 2.62, p["accent"], "laque", .02)
    for u in (0, .94):
        bloc(x0 + u, x0 + u + .06, .98, 1.40, .20, 2.28, p["metal"], "metal", .008)
    for u in (.066, .92):
        bloc(x0 + u, x0 + u + .014, 1.01, 1.03, .24, 2.25, p["lueur"], "neon", 0)
    for j in range(6):
        z = .24 + j * .338
        bloc(x0 + .06, x0 + .94, 1.05, 1.38, z - .012, z, p["metal"], "metal", .002), rayon(r, x0 + .09, x0 + .91, 1.07, z, .31, [[canette], [canette, bouteille], [bouteille]][(j + r.randrange(2)) % 3], BOISSONS)
    vitre(x0 + .07, x0 + .93, .985, .23, 2.25), tube(courbe([(x0 + .88, .97, .95), (x0 + .88, .925, .98), (x0 + .88, .925, 1.55), (x0 + .88, .97, 1.58)]), .012, ACIER, "chrome")
    for i in range(3):
        for k in range(6):
            a = TAU * k / 6
            tube([(x0 + .22 + i * .28, .972, 2.45), (x0 + .22 + i * .28 + .070 * math.sin(a), .972, 2.45 + .070 * math.cos(a))], .006, (.45, .85, 1), "neon", 8)


def anc_caisse(r, x0, p):
    bloc(x0, x0 + 1, .50, 1.0, 0, .86, p["bois"], "laque", .012), bloc(x0, x0 + 1, .46, 1.04, .86, .90, NOIR2, "laque", .010), bloc(x0, x0 + 1, .492, .502, .78, .83, p["accent"], "laque", .003)
    for q in range(3):
        bloc(x0 + .03, x0 + .97, .34, .50, .14 + q * .21, .155 + q * .21, p["metal"], "metal", .003), rayon(r, x0 + .04, x0 + .96, .36, .155 + q * .21, .19, [carton_, canette], None, 1)
    s = r.random() < .5
    a = x0 + (.68 if s else .30)
    bloc(a - .20, a + .20, .62, .95, .90, 1.0, NOIR2, "laque", .012)
    with groupe(a, .66, 1.0, tilt=-.35):
        bloc(-.17, .17, 0, .03, 0, .24, NOIR2, "laque", .012), bloc(-.15, .15, -.003, 0, .02, .22, (.05, .30, .36), "lampe", 0)
        for k in range(4):
            bloc(-.13, -.13 + r.uniform(.08, .16), -.005, -.003, .185 - k * .03, .197 - k * .03, (.75, .90, .92), "lampe", 0)
        bloc(-.02, .13, -.005, -.003, .035, .075, (.30, 1, .45), "lampe", 0)
    b = x0 + (.24 if s else .74)
    for i in range(3):
        bocal_grains(b - .13 + i * .13, .66, .90, .055, .19, 41 + i % 3, p["accent"]) if i != 1 else rayon(r, b - .05, b + .06, .64, .90, .26, [bouteille], None, 1)


def anc_cartons(r, x0, p):
    """In the window: crates, a tower of cans, fruit."""
    lampes_bas(x0)
    for j in range(2):
        for i in range(2 - j):
            bloc(x0 + .03 + i * .30 + j * .15, x0 + .32 + i * .30 + j * .15, .14, .45, .44 + .17 * j, .605 + .17 * j, BLANC, "carton", .006, r.choice(LABS))
    rayon(r, x0 + .20, x0 + .46, .20, .78, .26, [sachet, pot_carton], None, 1), cageot(r, x0 + .80, .16, .45, .34, r.choice(["tomate", "orange", "citron", "pommev"]), .55, .26)
    k, c = r.choice(BOISSONS), r.choice(VIVES)
    for j in range(3):
        for i in range(3 - j):
            objet(tourne([(.028, 0), (.036, .010), (.036, .125), (.030, .135), (.001, .135)], ["laque"], 24), (x0 + .80 + (i - (2 - j) / 2) * .078, .42, .68 + j * .137), c), rond(x0 + .80 + (i - (2 - j) / 2) * .078, .42, .725 + j * .137, [(.0365, 0), (.0365, .035)], (.76, .74, .68), "laque", 24)


def anc_plafonnier(r, x0, p):
    """Tubes of light, flags of the week's bargain."""
    for q in (.03, .97):
        tube([(x0 + q * .94 + .03, .36, 2.98), (x0 + q * .94 + .03, .36, 3.2)], .004, ACIER, "chrome", 6)
    bloc(x0 + .03, x0 + .97, .30, .42, 2.94, 2.99, p["metal"], "metal", .008), bloc(x0 + .06, x0 + .94, .33, .39, 2.915, 2.94, p["lueur"], "neon", 0)
    for i, m in enumerate(r.sample(["-30 %", "2 = 3", "LOT DE 6", "PROMO"], 2)):
        x, c = x0 + .26 + i * .48, ((.36, .02, .015), (.45, .27, .02))[i]
        tube([(x, .34, 2.72), (x, .34, 2.94)], .003, NOIR2, "mat", 5), prisme([(x + (.175 if k % 2 == 0 else .145) * math.sin(TAU * k / 28), 2.58 + (.175 if k % 2 == 0 else .145) * math.cos(TAU * k / 28)) for k in range(28)][::-1], .335, .350, c, "laque", .002), lettres(m, x, .328, 2.58, .105 if len(m) < 6 else .080, (.46, .43, .35), "laque", "impact", 0, .002)


# Burgers.

def bur_cuisine(r, x0, p):
    """Tiles, a bench of steel, buns under the lamps, a menu that glows."""
    carreaux_(r, x0, x0 + 1, .92, 2.22, p, .10, .10, .12), meuble_inox(x0, x0 + 1, p), bloc(x0, x0 + 1, 1.36, 1.42, 2.22, 3.2, p["bois"], "laque", 0), panneau(f"burger{r.randrange(3)}.png", x0 + .07, x0 + .93, 2.26, 2.84, NOIR2, 1.32, .85)
    k = r.randrange(2)
    for j in range(2):
        tablette(x0 + .04, x0 + .96, 1.30 + j * .36, 1.02, 1.40, p["metal"], "metal", p["lueur"], .015)
        for i in range(4):
            c = r.choice([p["bois"], p["accent"], (.70, .68, .62)])
            if (i + j + k) % 3:
                hamburger(r, x0 + .16 + i * .225, 1.14, 1.305 + j * .36, .080)
            else:
                bloc(x0 + .08 + i * .225, x0 + .24 + i * .225, 1.05, 1.20, 1.30 + j * .36, 1.42 + j * .36, c, "laque", .014)
    a = x0 + (.24 if k else .76)
    bloc(a - .20, a + .20, .99, 1.36, .92, 1.08, NOIR2, "metal", .010)
    for i in range(4):
        rond(a - .135 + i * .09, 1.03, 1.08, [(.038, 0), (.041, .006), (.036, .020), (.001, .021)], (.16, .055, .025), "laque", 22)
    b = x0 + (.72 if k else .26)
    for i in range(3):
        cornet_frites(r, b - .12 + i * .12, 1.08, .92, 1.05, p["bois"])
    lueur(x0 + .5, .75, 1.95, p["lueur"], 3)


def bur_comptoir(r, x0, p):
    comptoir(r, x0, x0 + 1, p["bois"], "laque", 1.02), bloc(x0, x0 + 1, .42, .5, .30, .38, p["accent"]), bloc(x0, x0 + 1, .42, .5, .42, .46, (.75, .73, .68))
    x = x0 + r.choice((.28, .72))
    bloc(x - .05, x + .05, .60, .72, 1.02, 1.05, NOIR2, "laque", .010), tube([(x, .66, 1.04), (x, .66, 1.10)], .015, NOIR2)
    with groupe(x, .62, 1.08, tilt=-.22):
        bloc(-.16, .16, 0, .03, 0, .24, NOIR2, "laque", .012)
        for k in range(12):
            bloc(-.145 + k % 4 * .074, -.079 + k % 4 * .074, -.004, 0, .020 + k // 4 * .068, .080 + k // 4 * .068, r.choice([(.85, .45, .10), (.75, .10, .06), (.90, .68, .15), (.20, .50, .18)]), "lampe", .003)
    y = x0 + (.72 if x < x0 + .5 else .28)
    bloc(y - .20, y + .20, .50, .78, 1.02, 1.032, (.30, .12, .05), "laque", .006), hamburger(r, y - .09, .60, 1.035, .080), cornet_frites(r, y + .055, .60, 1.032, .95, p["bois"]), rond(y + .150, .62, 1.032, [(.034, 0), (.046, .11), (.049, .112), (.049, .120), (.001, .122)], (.74, .72, .67), n=28), tube([(y + .15, .62, 1.15), (y + .17, .62, 1.24)], .005, p["bois"], "laque", 8)


def bur_plateau(r, x0, p):
    socle(x0, p["metal"], p["bois"])
    for q in range(2):
        x = x0 + .26 + q * .48
        bloc(x - .21, x + .21, .14, .48, .50, .512, (.30, .12, .05), "laque", .006), hamburger(r, x - .075, .30, .515, .105 + .02 * r.random()), cornet_frites(r, x + .085, .30, .512, 1.15, r.choice([p["bois"], p["accent"], (.74, .71, .62)]))
        rond(x + .175, .38, .512, [(.036, 0), (.048, .13), (.052, .132), (.052, .142), (.001, .144)], r.choice([p["bois"], (.74, .72, .67), p["accent"]]), n=30), tube([(x + .175, .38, .65), (x + .195, .38, .76)], .006, (.76, .74, .68), "laque", 8)


def bur_plafond(r, x0, p):
    if r.random() < .5:
        hamburger(r, x0 + .5, .35, 2.86, .16)
        for x in (.41, .59):
            barre((x0 + x, .35, 3.02), (x0 + x, .35, 3.2), .005, NOIR2)
    else:
        for x in (.25, .75):
            lampe_(x0 + x, 2.92 + r.uniform(-.03, .03), p["bois"], p["lueur"], .12)


def bur_equipier(r, x0, p):
    f = r.random() < .5
    personne(r, x0 + .5, 1.14, p["bois"], (.05, .05, .06), tablier=(.10, .10, .11), coiffe="visiere", couvre=p["bois"], peau=r.choice([(.58, .37, .26), (.30, .17, .10)]), poil=(.10, .04, .015), longs=f, barbe=not f and r.random() < .5, mains=((-.24, -.34, 1.16), (.24, -.34, 1.20)), manches=.40)
    with groupe(x0 + .5, .74, 1.19):
        bloc(-.24, .24, 0, .20, 0, .012, (.30, .12, .05), "laque", .005), hamburger(r, -.08, .08, .014, .078), cornet_frites(r, .09, .09, .012, .95, p["bois"])


# Bread.

def bou_pains(r, x0, p):
    dos(x0, p["mur"]), bloc(x0, x0 + 1, 1.36, 1.40, .1, 2.40, clair(p["bois"], .8), "bois", 0)
    for q in (0, .965):
        bloc(x0 + q, x0 + q + .035, 1.0, 1.4, 0, 2.40, p["bois"], "bois", .004)
    for z in (.56, .98, 1.46, 1.93, 2.40):
        bloc(x0, x0 + 1, 1.0, 1.4, z - .03, z, clair(p["bois"], 1.2), "bois", .004), bloc(x0 + .06, x0 + .94, 1.02, 1.03, z - .045, z - .031, p["lueur"], "neon", 0)
    s = [0, 1, 2, 3]
    r.shuffle(s)
    for z, k in zip((.98, 1.46, 1.93, .56), s):
        if k == 0:
            for q in range(3):
                miche_(r, x0 + .20 + q * .30, 1.14, z + .07, .145, 1.0)
        elif k == 1:
            for t in range(2):
                for q in range(5 - t):
                    viennoise(r, x0 + .14 + (q + t * .5) * .18, 1.10 + t * .08, z + .062 + t * .11, .062, .85)
        elif k == 2:
            for q in range(6):
                brioche_(r, x0 + .12 + q * .152, 1.09, z + .002, .064)
        else:
            for q in range(4):
                miche_(r, x0 + .15 + q * .232, 1.13, z + .05, .108, .95)
        prix(r, x0 + .84, .99, z + .005, 1.1)
    for q in range(3):
        rond(x0 + .19 + q * .31, 1.13, .02, [(.105, 0), (.118, .12), (.132, .30), (.138, .31), (.124, .31)], (.50, .31, .12), "mat", 36, plat=.85)
        for _ in range(7):
            pain(r, x0 + .19 + q * .31 + r.uniform(-.07, .07), 1.12 + r.uniform(-.07, .06), .06, r.uniform(.40, .46), .030, 0, True)
    panneau(f"fournil{r.randrange(3)}.png", x0 + .14, x0 + .86, 2.42, 2.90, clair(p["bois"], .8)), lueur(x0 + .5, .72, 1.7, p["lueur"], 3.2)


def bou_vitre(r, x0, p):
    bloc(x0, x0 + 1, .5, 1.0, 0, .30, p["bois"], "bois"), bloc(x0, x0 + 1, .47, 1.03, 1.18, 1.215, (.72, .69, .62), "laque", .012), bloc(x0, x0 + 1, .985, 1.0, .30, 1.18, (.60, .50, .36), "laque", 0), boiserie(x0, x0 + 1, .02, .30, 2, p["bois"], .50)
    s = r.sample(["fraise", "eclair", "religieuse", "macaron", "fraisier", "millefeuille", "croissant", "brioche"], 6)
    for j, z in enumerate((.30, .60, .90)):
        bloc(x0, x0 + 1, .53, .99, z, z + .012, (.70, .72, .72)), bloc(x0 + .03, x0 + .97, .97, .98, z + .245, z + .258, (1, .82, .60), "neon", 0), tube([(x0, .515, z + .006), (x0 + 1, .515, z + .006)], .007, p["metal"], "chrome")
        for b in range(2):
            k = s[j * 2 + b]
            for t in range(2):
                for q in range(3):
                    x, y, h = x0 + .10 + b * .48 + q * .145, .64 + t * .15, z + .018 + t * .050
                    viennoise(r, x, y, h + .040, .054, .80) if k == "croissant" else brioche_(r, x, y, h, .050) if k == "brioche" else douceur(r, x, y, h, k, 1.08)
            prix(r, x0 + .42 + b * .48, .535, z + .03, .85)
    presentoir(r, x0 + .28, .74, 1.215, r.choice(("gateau", "tarte")), .15, .09), cake(r, x0 + .72, .70, 1.23, .22), plateau(x0 + .56, x0 + .88, .66, 1.215, .20, clair(p["bois"], 1.3))


def bou_pyramide(r, x0, p):
    socle(x0, clair(p["bois"], 1.6), p["metal"])
    x = x0 + .28
    habille(rond(x, .30, .50, [(.19, 0), (.23, .05), (.24, .06), (.21, .055), (.001, .03)], (.52, .32, .12), "mat", 44, plat=.7), damier("osier", (.26, .13, .04), (44, 44, 38), .8))
    if r.random() < .5:
        for t, n in enumerate((4, 3, 2, 1)):
            for q in range(n):
                viennoise(r, x + (q - (n - 1) / 2) * .110, .22 + t * .035, .585 + t * .082, .056, .75)
    else:
        for _ in range(9):
            pain(r, x + r.uniform(-.13, .13), .30 + r.uniform(-.06, .06), .52, r.uniform(.46, .60), .034, 0, True)
    x = x0 + .74
    if r.random() < .5:
        miche_(r, x, .40, .70, .20, 1.1), miche_(r, x - .10, .20, .57, .10, .9), miche_(r, x + .11, .20, .57, .10, .9)
    else:
        presentoir(r, x, .34, .50, "tarte", .19, .14, False)
        for q in range(3):
            brioche_(r, x - .13 + q * .13, .15, .50, .050)
    prix(r, x0 + .50, .10, .515, 1.2)


def bou_lampes(r, x0, p):
    for x in (.26, .74):
        lampe_(x0 + x, 2.93 + r.uniform(-.03, .03), p["accent"], p["lueur"], .12)


def bou_boulanger(r, x0, p):
    f = r.random() < .4
    personne(r, x0 + .5, 1.16, (.72, .70, .65), (.05, .06, .09), tablier=(.09, .13, .22), coiffe=None if f else "toque", chignon=f, moustache=not f, peau=r.choice([(.60, .39, .28), (.36, .21, .13)]), poil=(.20, .10, .04), mains=((-.24, -.30, 1.30), (.24, -.30, 1.30)), manches=.42)
    with groupe(x0 + .5, .80, 1.30, tilt=.35):
        habille(rond(0, 0, 0, [(.20, 0), (.235, .035), (.245, .045), (.22, .040), (.001, .02)], (.52, .32, .12), "mat", 44, plat=.62), damier("osier", (.26, .13, .04), (44, 44, 38), .8))
        for k in range(7):
            viennoise(r, (k % 4 - 1.5) * .092 + .046 * (k // 4), -.02 + .05 * (k // 4), .055 + .045 * (k // 4), .046, .5)


# The pub.

def chope_(r, x, y, z, e=1.0):
    chope(x, y, z, True, r.choice([(.62, .27, .03), (.62, .27, .03), (.07, .025, .012)]))


def pub_bar(r, x0, p):
    dos(x0, p["mur"]), cadre(x0 + .03, x0 + .97, 2.62, 3.12, 1.42, p["bois"], .035, "bois"), bloc(x0 + .09, x0 + .91, 1.385, 1.42, 2.68, 3.06, clair(p["bois"], 1.25), "bois", .015)
    bloc(x0 + .03, x0 + .97, 1.36, 1.37, 1.0, 2.4, (.55, .50, .42), "chrome", 0)
    for q in range(3):
        z = 1.0 + q * .46
        bloc(x0, x0 + 1, 1.05, 1.36, z - .03, z, p["bois"], "bois"), bloc(x0 + .04, x0 + .96, 1.06, 1.07, z + .40, z + .41, p["lueur"], "neon", 0), rayon(r, x0 + .06, x0 + .94, 1.08, z, .38, [alcool], ALCOOLS)
    for x in (x0, x0 + .95):
        bloc(x, x + .05, 1.02, 1.36, 0, 2.5, p["bois"], "bois", .01)
    bloc(x0, x0 + 1, 1.0, 1.4, 2.42, 2.56, p["bois"], "bois", .03), bloc(x0, x0 + 1, .92, 1.4, 0, .88, p["bois"], "bois"), bloc(x0, x0 + 1, .88, 1.4, .88, .92, p["metal"], "metal", .012)
    for k in range(3):
        bloc(x0 + .03 + k * .325, x0 + .33 + k * .325, .905, .925, .08, .82, clair(p["bois"], 1.3), "bois", .014)
    for i in range(7):
        chope_(r, x0 + .12 + i * .125, .98, .92) if r.random() < .8 else None
    lueur(x0 + .5, .7, 2.2, p["lueur"], 4)


def pub_comptoir(r, x0, p):
    comptoir(r, x0, x0 + 1, p["bois"], h=1.10), boiserie(x0 + .02, x0 + .98, .16, 1.0, 2, p["bois"], .50), tube([(x0, .432, 1.075), (x0 + 1, .432, 1.075)], .016, p["metal"], "chrome", 16), tube([(x0, .38, .22), (x0 + 1, .38, .22)], .024, OR_, "chrome", 16)
    if r.random() < .55:
        bloc(x0 + .22, x0 + .78, .60, .72, 1.105, 1.20, clair(p["bois"], 1.2), "bois", .012), bloc(x0 + .20, x0 + .80, .59, .73, 1.20, 1.215, OR_, "chrome", .004)
        for i in range(3):
            x, c = x0 + .32 + i * .18, r.choice([(.40, .03, .02), (.03, .10, .30), (.02, .02, .02), (.05, .22, .09), (.70, .65, .52)])
            rond(x, .66, 1.215, [(.026, 0), (.022, .01), (.014, .03), (.014, .06)], OR_, "chrome", 24), rond(x, .66, 1.27, [(.012, 0), (.018, .05), (.030, .16), (.024, .26), (.010, .29)], c, "laque", 24), rond(x, .594, 1.160, [(.038, 0), (.038, .008), (.001, .010)], c, "laque", 28, math.pi / 2), tube(courbe([(x, .60, 1.215), (x, .545, 1.235), (x, .530, 1.19)]), .008, OR_, "chrome")
    else:
        for i in range(4):
            chope_(r, x0 + .16 + i * .12, .62 + .05 * (i % 2), 1.105)
        rond(x0 + .78, .66, 1.105, [(.09, 0), (.12, .012), (.001, .010)], (.75, .73, .67), n=36), tourte(r, x0 + .78, .66, 1.115, .095)


def tourte(r, x, y, z, R=.10):
    """A pie: its crust pinched all round, a hole for the steam."""
    c = ton(r, (.60, .33, .10))
    rond(x, y, z, [(R * .80, 0), (R * .98, R * .42), (R * .90, R * .56), (R * .5, R * .72), (.001, R * .76)], c, "mat", 40)
    for k in range(22):
        a = TAU * k / 22
        boul(x + R * .97 * math.cos(a), y + R * .97 * math.sin(a), z + R * .46, (R * .13, R * .13, R * .10), clair(c, .85), "mat")
    for k in range(3):
        tube([(x + (k - 1) * R * .3, y - R * .55, z + R * .66), (x + (k - 1) * R * .22, y - R * .15, z + R * .76)], R * .035, (.20, .07, .02), "mat", 6)


def pub_pintes(r, x0, p):
    """A small barrel, pies, pints."""
    socle(x0, p["bois"], OR_, (1, .76, .50))
    s = r.random() < .5
    sculpte("tonneau", x0 + (.28 if s else .72), .42, .50, .62)
    b = x0 + (.76 if s else .26)
    bloc(b - .20, b + .20, .28, .50, .50, .67, clair(p["bois"], 1.4), "bois", .006), tourte(r, b - .09, .38, .67, .105), tourte(r, b + .11, .40, .67, .090)
    for i in range(3):
        chope(b - .13 + i * .13, .17, .50, True, ((.62, .27, .03), (.07, .025, .012), (.62, .27, .03))[i])


def pub_vitrail(r, x0, p):
    """Panes in lead, a lamp of copper."""
    for i in range(6):
        bloc(x0 + i * .2 - .006 * (i > 0), x0 + i * .2 + .006, .05, .06, 2.60, 3.2, NOIR2, "laque", 0) if i < 5 else None
    for j in range(4):
        bloc(x0, x0 + 1, .05, .06, 2.60 + j * .2 - .006, 2.60 + j * .2 + .006, NOIR2, "laque", 0)
    for i in range(5):
        for j in range(3):
            if r.random() < .40:
                bloc(x0 + i * .2 + .006, x0 + i * .2 + .194, .055, .057, 2.606 + j * .2, 2.794 + j * .2, r.choice([(.45, .04, .02), (.05, .22, .10), (.62, .36, .05), (.06, .16, .34)]), "lampe", 0)
    x = x0 + r.choice((.3, .7))
    tube([(x, .4, 2.55), (x, .4, 3.2)], .006, OR_, "chrome"), rond(x, .4, 2.36, [(.17, 0), (.175, .010), (.160, .035), (.075, .135), (.035, .16), (.030, .20)], p["metal"], "chrome", 44), boul(x, .4, 2.38, .05, p["lueur"], "neon")


def pub_patron(r, x0, p):
    personne(r, x0 + .5, 1.18, (.56, .54, .49), gilet=clair(p["mur"], 1.6), peau=(.60, .38, .28), poil=r.choice([(.38, .10, .025), (.30, .27, .24)]), barbe=True, mains=((-.26, -.34, 1.22), (.20, -.32, 1.28)), manches=.50), chope(x0 + .72, .84, 1.27, True, (.07, .025, .012))


# The diner.

def din_mur(r, x0, p):
    dos(x0, p["mur"], "laque")
    carre = lambda i, j: (.022, .022, .025) if (i + j) % 2 else p["accent"]
    carreaux(x0, x0 + 1, 3.0, 3.16, .10, .08, carre), carreaux(x0, x0 + 1, 1.32, 1.48, .10, .08, carre), meuble_inox(x0, x0 + 1, p)
    for i in range(2):
        bloc(x0 + .05 + i * .48, x0 + .47 + i * .48, .972, .988, .16, .72, p["bois"], "laque", .012), bloc(x0 + .11 + i * .48, x0 + .41 + i * .48, .962, .976, .22, .66, p["accent"], "laque", .012)
    for i in range(16):
        rond(x0 + .031 + i * .0625, 1.41, .92, [(.030, 0), (.030, .40)], p["metal"], "metal", 16)
    if r.random() < .5:
        horloge(x0 + .5, 1.40, 2.36, .25, ACIER, ((1, .03, .05), (.04, .75, .9)), (r.randrange(12), r.randrange(12)))
        for x, z in ((.12, 1.90), (.88, 1.90), (.12, 2.82), (.88, 2.82)):
            vinyle(x0 + x, 1.40, z, .095, r.choice([(.10, .4, .5), (.7, .4, .05), (.6, .05, .1), (.1, .35, .15)]))
    else:
        for j in range(4):
            z = 1.62 + j * .33
            tablette(x0 + .06, x0 + .94, z, 1.16, 1.40, p["metal"], "chrome", (.35, .9, 1), .015)
            for k in range(8):
                x = x0 + .13 + k * .106
                if j == 0:
                    shake(r, x, 1.24, z, .85)
                elif j == 3:
                    distributeur(x, 1.20, z) if k in (1, 5) else None
                else:
                    for q in range(3):
                        rond(x, 1.26, z + q * .045, [(.026, 0), (.036, .006), (.040, .06), (.038, .06), (.034, .010), (.001, .008)], (p["accent"], clair(p["mur"], 1.6), p["bois"])[(k // 2 + j) % 3], n=24)
    s = r.random() < .5
    mixeur(x0 + (.18 if s else .82), 1.06, .92, clair(p["mur"], 2)), presentoir(r, x0 + (.46 if s else .54), 1.14, .92, r.choice(("tarte", "gateau")), .14, .09), presentoir(r, x0 + (.80 if s else .20), 1.14, .92, r.choice(("tarte", "gateau")), .13, .09)


def din_comptoir(r, x0, p):
    bloc(x0, x0 + 1, .52, .95, .10, .94, p["bois"], "laque", .01), bloc(x0, x0 + 1, .44, .98, .94, 1.0, (.74, .72, .66), "laque", .01), bloc(x0, x0 + 1, .56, .95, 0, .10, NOIR2)
    for z in (.945, .965, .985):
        tube([(x0, .44, z), (x0 + 1, .44, z)], .0095, p["metal"], "chrome")
    for z in (.14, .19, .24, .80, .85):
        tube([(x0, .515, z), (x0 + 1, .515, z)], .016, p["metal"], "chrome")
    carreaux(x0, x0 + 1, .30, .75, .10, .09, lambda i, j: p["accent"] if (i + j) % 2 else p["bois"], .505)
    for i in range(2):
        tabouret(x0 + .25 + i * .5, .20, p["bois"])
    q = [0, 1, 2]
    r.shuffle(q)
    for i, k in enumerate(q[:2]):
        x = x0 + .26 + i * .48
        if k == 0:
            presentoir(r, x, .66, 1.0, r.choice(("tarte", "gateau")), .16, .10)
        elif k == 1:
            hamburger(r, x - .04, .58, 1.012, .080), rond(x, .60, 1.0, [(.10, 0), (.15, .012), (.001, .010)], (.78, .76, .70), n=36), frites(r, x + .075, .58, 1.012), shake(r, x + .18, .62, 1.0, .95)
        else:
            distributeur(x - .05, .58, 1.0), tasse(x - .19, .56, 1.0)


def crepes(r, x, y, z, n=7, R=.10):
    """Pancakes, butter, syrup that runs."""
    rond(x, y, z, [(R * .8, 0), (R * 1.35, .012), (.001, .010)], (.78, .76, .70), n=40)
    for k in range(n):
        habille(rond(x + r.uniform(-.006, .006), y, z + .012 + k * .021, [(R * .94, 0), (R, .006), (R, .014), (R * .94, .020), (.001, .021)], ton(r, (.62, .34, .10)), "mat", 40), veine("mie", (.20, .085, .03), 60, .52, .70, .75, .35))
    h = z + .012 + n * .021
    bloc(x - .022, x + .022, y - .022, y + .022, h, h + .018, (.84, .70, .26), "laque", .005)
    for k in range(7):
        a, L = -math.pi / 2 + (k - 3) * .38, r.uniform(.03, .11)
        tube([(x + R * .5 * math.cos(a), y + R * .5 * math.sin(a), h), (x + R * 1.0 * math.cos(a), y + R * 1.0 * math.sin(a), h - .004), (x + R * 1.03 * math.cos(a), y + R * 1.03 * math.sin(a), h - L)], .009, (.34, .11, .015), "laque", 8)


def din_shakes(r, x0, p):
    carre = lambda i, j: (.022, .022, .025) if (i + j) % 2 else p["accent"]
    bloc(x0 + .02, x0 + .98, .10, .55, .44, .52, p["accent"], "laque", .008), carreaux(x0 + .02, x0 + .97, .44, .52, .05, .04, carre, .08), tube([(x0 + .02, .075, .525), (x0 + .98, .075, .525)], .009, ACIER, "chrome"), lampes_bas(x0)
    if r.random() < .5:
        crepes(r, x0 + .26, .30, .52, r.randint(6, 9), .125), presentoir(r, x0 + .74, .36, .52, "tarte", .16, .20)
    else:
        presentoir(r, x0 + .26, .34, .52, "gateau", .17, .14), crepes(r, x0 + .74, .30, .52, r.randint(6, 9), .125)
    for x in (.44, .56, .92):
        shake(r, x0 + x, .19, .52, 1.25)


def din_auvent(r, x0, p):
    for i in range(8):
        a, c = x0 + i * .125, p["bois"] if i % 2 else clair(p["accent"], .85)
        objet(tole(1, 1, lambda s, t: (a + .125 * s, .30 - .22 * (1 - t) ** 1.4, 3.0 + .20 * t), "tissu", (4, 8)), (0, 0, 0), c), prisme([(a, 3.0)] + [(q[0], q[2]) for q in cercle(a + .0625, 0, 2.94, .0625, 180, 360, 10)] + [(a + .125, 3.0)], .075, .08, c, "tissu", 0)
    for x in (.26, .74):
        tube([(x0 + x, .40, 2.62), (x0 + x, .40, 3.0)], .006, ACIER, "chrome"), rond(x0 + x, .40, 2.42, [(.15, 0), (.155, .015), (.13, .07), (.06, .13), (.05, .20)], ACIER, "chrome", 40), boul(x0 + x, .40, 2.43, .05, (1, .75, .45), "neon")


def din_serveuse(r, x0, p):
    personne(r, x0 + .5, 1.02, clair(p["mur"], 3), tablier=(.76, .74, .70), coiffe="calot", poil=r.choice([(.24, .07, .02), (.03, .016, .012)]), chignon=True, peau=r.choice([(.62, .41, .31), (.32, .18, .11)]), mains=((-.28, -.24, 1.15), (.27, -.24, 1.12)), manches=.42)
    rond(x0 + .22, .74, 1.19, [(.10, 0), (.13, .010), (.132, .014), (.001, .012)], ACIER, "chrome", 40), shake(r, x0 + .17, .72, 1.20, .85), shake(r, x0 + .27, .73, 1.20, .85)


# Pizzas.

def piz_mur(r, x0, p):
    dos(x0, p["mur"]), habille(bloc(x0, x0 + 1, 1.405, 1.42, 0, 3.2, p["mur"], "mat", 0), veine("platre", (.50, .31, .16), 3, .42, .72, .9, .25))
    carreaux(x0, x0 + 1, .94, 1.44, .125, .125, lambda i, j: (.74, .70, .58) if (i + j) % 2 else (.05, .22, .17), 1.395), placard(x0, x0 + 1, p, .94, .98)
    for j in range(2):
        z = 1.62 + j * .36
        tablette(x0 + .03, x0 + .97, z, 1.10, 1.41, p["bois"], "bois", p["lueur"], .035)
        if (j + r.randrange(2)) % 2:
            for k in range(6):
                fiasque(r, x0 + .13 + k * .15, 1.22, z, .92)
        else:
            rayon(r, x0 + .06, x0 + .95, 1.16, z, .30, [bocal, alcool], None)
    pelle(r, x0 + .28, 1.40, 2.50, .19, .30), pelle(r, x0 + .74, 1.40, 2.54, .17, .30)
    s = r.random() < .5
    cartons(r, x0 + (.24 if s else .76), 1.0, .94, r.randint(8, 13)), bouquet(r, x0 + (.58 if s else .42), 1.12, .94), fiasque(r, x0 + (.82 if s else .18), 1.08, .94, 1.15), lueur(x0 + .5, .6, 2.6, p["lueur"], 5)


def piz_comptoir(r, x0, p):
    bloc(x0, x0 + 1, .52, .98, 0, .86, (.36, .30, .24), "mat", 0), carreaux(x0, x0 + 1, .06, .84, .125, .13, lambda i, j: p["accent"] if j in (0, 5) else (.74, .69, .57) if (i + j) % 2 else (.05, .24, .13), .50)
    marbre(x0, x0 + 1, .44, 1.0, .86, .92, (.72, .70, .66), (.30, .30, .32), "marbre_b")
    if r.random() < .6:
        bloc(x0 + .03, x0 + .97, .60, .98, .92, .96, ACIER, "chrome", .004), bloc(x0 + .02, x0 + .98, .56, .98, 1.33, 1.355, ACIER, "chrome", .006), bloc(x0 + .04, x0 + .96, .60, .62, 1.318, 1.33, (1, .70, .40), "neon", 0)
        for x in (.03, .97):
            tube([(x0 + x, .57, .92), (x0 + x, .57, 1.34)], .010, ACIER, "chrome")
        for k in range(2):
            with groupe(x0 + .27 + k * .46, .74, 1.115, tilt=1.02):
                rond(0, 0, -.012, [(.18, 0), (.188, .008), (.001, .008)], (.46, .27, .12), "bois", 44), gite(r, 0, 0, 0, .175)
            prix(r, x0 + .27 + k * .46, .55, .935, .95)
    else:
        for k, c in enumerate(((.62, .04, .015), (.80, .74, .60), (.02, .016, .022), (.07, .24, .04))):
            bac(r, x0 + .14 + k * .15, .56, .92, c)
        for k in range(4):
            rond(x0 + .74 + k % 2 * .10, .60 + k // 2 * .10, .92, [(.03, 0), (.045, .015), (.042, .042), (.020, .060), (.001, .062)], (.78, .68, .50), "mat", 22)
        tube([(x0 + .22, .50, .945), (x0 + .62, .50, .945)], .018, (.52, .30, .13), "bois", 14)


def piz_pizzas(r, x0, p):
    """Two pizzas and a wheel of hard cheese, or a dish from the oven."""
    socle(x0, p["bois"], p["metal"])
    if r.random() < .5:
        for k in range(2):
            with groupe(x0 + .27 + k * .46, .40, .76, tilt=1.15):
                rond(0, 0, -.014, [(.205, 0), (.21, .010), (.001, .010)], (.50, .29, .13), "bois", 48), gite(r, 0, 0, 0, .20)
        bouquet(r, x0 + .5, .17, .50, 24, .055)
        for k in range(5):
            tomate(r, x0 + r.choice((.10, .30, .72, .88)) + r.uniform(-.05, .05), .16, .50, .038)
    else:
        with groupe(x0 + .28, .38, .76, tilt=1.15):
            rond(0, 0, -.014, [(.215, 0), (.22, .010), (.001, .010)], (.50, .29, .13), "bois", 48), gite(r, 0, 0, 0, .21)
        meule(r, x0 + .74, .40, .50, .18, .17, (.62, .40, .12)), coupe(r, x0 + .74, .36, .67, .15, .11, PATES[0]), fiasque(r, x0 + .92, .20, .50, 1.3, r.random() < .5)
        for k in range(3):
            with groupe(x0 + .56 + k * .10, .16, .50, tilt=.3):
                rond(0, 0, 0, [(.030, 0), (.034, .08), (.032, .082)], (.76, .60, .26), "mat", 18)
                for u in range(12):
                    tube([(r.uniform(-.018, .018), r.uniform(-.018, .018), .04), (r.uniform(-.030, .030), r.uniform(-.03, .03), r.uniform(.15, .19))], .0028, (.82, .62, .24), "mat", 5)


def piz_pendus(r, x0, p):
    tube([(x0, .30, 3.02), (x0 + 1, .30, 3.02)], .014, NOIR2)
    q = [0, 1, 2, 3, 3]
    r.shuffle(q)
    for i, k in enumerate(q):
        x = x0 + .11 + i * .195
        ail(r, x, .28, 3.02, 6) if k == 0 else jambon(r, x, .28, 3.02, .50, .05) if k == 1 else piments(r, x, .28, 3.02, 30) if k == 2 else saucisson(r, x, .28, 3.02, r.uniform(.28, .42), r.uniform(.028, .038), corde=.05)


def piz_pizzaiolo(r, x0, p):
    personne(r, x0 + .5, 1.10, (.74, .72, .67), tablier=p["accent"], coiffe=r.choice(["toque", None]), moustache=True, peau=(.58, .36, .25), poil=(.025, .015, .010), mains=((-.21, -.30, 1.16), (.21, -.30, 1.16)), manches=.45)
    with groupe(x0 + .5, .72, 1.16, tilt=.55):
        habille(rond(0, 0, 0, [(.13, 0), (.165, .008), (.17, .022), (.155, .030), (.14, .018), (.001, .016)], (.80, .70, .52), "mat", 48), veine("pate_crue", (.70, .55, .34), 12, .5, .8, .8, .4))


# The brasserie.

def bra_mur(r, x0, p):
    dos(x0, p["mur"]), boiserie(x0, x0 + 1, 0, 1.0, 2, p["bois"]), boiserie(x0, x0 + 1, 2.86, 3.14, 2, p["bois"]), bloc(x0, x0 + 1, 1.35, 1.42, 2.84, 2.865, p["metal"], "chrome", .006)
    for q in (0, .93):
        bloc(x0 + q, x0 + q + .07, 1.31, 1.42, 0, 2.86, clair(p["bois"], 1.2), "bois", .01), bloc(x0 + q - 0, x0 + q + .07, 1.28, 1.42, 2.74, 2.86, p["metal"], "chrome", .012)
    miroir(r, x0 + .16, x0 + .84, 1.0 if r.random() < .5 else 1.36, 2.66, 1.39)
    if r.random() < .5:
        bloc(x0 + .08, x0 + .92, .98, 1.40, 0, .92, p["bois"], "bois", .006), marbre(x0 + .06, x0 + .94, .94, 1.42, .92, .965, (.72, .70, .66), (.30, .30, .32), "marbre_b")
        for j in range(3):
            z = 1.42 + j * .40
            tablette(x0 + .17, x0 + .83, z, 1.16, 1.37, (.40, .50, .48), "laque", p["lueur"], .014), rayon(r, x0 + .18, x0 + .82, 1.20, z, .36, [alcool], ALCOOLS)
        for k in range(5):
            for q in range(2):
                tasse(x0 + .20 + k * .15, 1.06, .965 + q * .058, .75, turn=.6)
    else:
        capiton(x0 + .08, x0 + .92, 1.24, .50, 1.14, p["accent"], 4, 2, .045), bloc(x0 + .08, x0 + .92, 1.24, 1.36, .48, 1.15, p["accent"], "laque", .02), bloc(x0 + .07, x0 + .93, 1.16, 1.40, 1.15, 1.20, p["bois"], "bois", .012), bloc(x0 + .08, x0 + .92, .96, 1.30, .34, .50, p["accent"], "laque", .05), bloc(x0 + .08, x0 + .92, 1.0, 1.36, .06, .34, p["bois"], "bois", .006)
        horloge(x0 + .5, 1.36, 1.98, .18, p["metal"], None, (r.randrange(12), r.randrange(12)))
    for q in (.10, .90):
        globe(x0 + q, 1.14, 2.42, .080, bras_=1.31), lueur(x0 + q, .92, 2.42, p["lueur"], 3, .1)


def bra_zinc(r, x0, p):
    bloc(x0, x0 + 1, .54, 1.0, 0, 1.0, p["bois"], "bois", .006), bloc(x0, x0 + 1, .50, 1.0, 0, .13, clair(p["bois"], .8), "bois", .008)
    for k in range(2):
        a = x0 + .02 + k * .48
        bloc(a + .03, a + .45, .525, .54, .18, .86, clair(p["bois"], .7), "bois", .008), bloc(a + .055, a + .425, .51, .53, .205, .835, clair(p["bois"], 1.4), "bois", .016)
    zinc = veine("zinc", (.30, .32, .35), 7, .40, .75, .24, .05)
    zinc.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
    habille(bloc(x0, x0 + 1, .44, 1.02, 1.035, 1.075, (.50, .52, .54), "metal", .015), zinc)
    for z, y, R in ((1.045, .445, .030), (.985, .475, .020), (.945, .50, .014)):
        habille(tube([(x0, y, z), (x0 + 1, y, z)], R, (.50, .52, .54), "metal", 18), zinc)
    tube([(x0, .38, .23), (x0 + 1, .38, .23)], .019, p["metal"], "chrome", 16)
    q = [0, 1, 2, 3]
    r.shuffle(q)
    for i, k in enumerate(q[:3]):
        x = x0 + .18 + i * .32
        if k == 0:
            tasse(x - .06, .56, 1.075, .9, turn=.5), croissant(r, x + .08, .58, 1.08, .055)
        elif k == 1:
            ballon(x - .05, .60, 1.075, e=1.1), ballon(x + .05, .62, 1.075, (.72, .55, .20), 1.1)
        elif k == 2:
            carafe(x - .05, .62, 1.075, (.24, .008, .015), 1.1), carafe(x + .08, .66, 1.075, (.60, .66, .66), .95, .4)
        else:
            for u in (-.06, .06):
                rond(x + u, .58, 1.075, [(.030, 0), (.034, .01), (.036, .06), (.044, .13), (.042, .14)], (.70, .36, .05), n=28), rond(x + u, .58, 1.213, [(.043, 0), (.046, .010), (.038, .026), (.001, .030)], (.80, .75, .64), "mat", 24)


def bra_table(r, x0, p):
    """A half curtain, a small table with what was just served: oysters or a sweet."""
    tube([(x0 + .02, .10, 1.24), (x0 + .98, .10, 1.24)], .011, p["metal"], "chrome")
    a, b = ((.03, .20) if r.random() < .5 else (.80, .97))
    g = r.uniform(0, 9)
    objet(tole(1, 1, lambda s, t: (x0 + a + (b - a) * s, .10 + .020 * math.sin(s * 34 + g) * (1.1 - .3 * t), .505 + .725 * t), "tissu", (70, 20)), (0, 0, 0), p["accent"])
    bloc(x0 + .01, x0 + .99, .06, .60, .44, .50, clair(p["bois"], 1.5), "bois", .010), tube([(x0 + .01, .055, .47), (x0 + .99, .055, .47)], .007, p["metal"], "chrome"), lampes_bas(x0)
    x = x0 + (.58 if a < .5 else .42)
    rond(x, .34, .50, [(.12, 0), (.10, .02), (.02, .04), (.02, .14), (.06, .16)], NOIR2, "metal", 32), rond(x, .34, .66, [(.29, 0), (.295, .012), (.29, .024), (.001, .025)], (.74, .72, .67), "laque", 52), tube([(x + .296 * math.cos(TAU * k / 48), .34 + .296 * math.sin(TAU * k / 48), .672) for k in range(49)], .010, p["metal"], "chrome", 8)
    if r.random() < .5:
        rond(x - .08, .28, .685, [(.10, 0), (.15, .012), (.001, .012)], (.66, .76, .82), "laque", 40)
        for k in range(5):
            bestiole(r, "huitre" if k != 2 else "citron", x - .20 + k * .060, .24 - .03 * (k in (1, 3)), .692, .85)
        ballon(x + .13, .26, .685, (.72, .55, .20), 1.25), carafe(x + .22, .34, .685, (.62, .50, .16), 1.1)
    else:
        tasse(x - .15, .24, .685, 1.15, turn=.3), carafe(x + .02, .34, .685, (.24, .008, .015), 1.3), ballon(x + .16, .26, .685, e=1.25), croissant(r, x - .01, .18, .69, .060)


def bra_globes(r, x0, p):
    for x in (.24, .76):
        z = 2.52 + r.uniform(-.06, .08)
        globe(x0 + x, .42, z, .115, clair(p["lueur"], .80)), lueur(x0 + x, .22, z - .16, p["lueur"], 2.5, .1)


def bra_garcon(r, x0, p):
    personne(r, x0 + .5, 1.12, (.76, .75, .72), gilet=(.022, .022, .026), moustache=True, peau=r.choice([(.60, .39, .28), (.34, .19, .12)]), mains=((-.25, -.30, 1.19), (.22, -.32, 1.38)), manches=.8, poil=(.04, .025, .018))
    for e in (-1, 1):
        objet(boule(.02, "tissu"), (x0 + .5 + e * .024, .995, 1.430), NOIR2, scale=(1.4, .5, .9))
    rond(x0 + .74, .78, 1.415, [(.10, 0), (.14, .008), (.142, .016), (.001, .010)], ACIER, "chrome", 44), ballon(x0 + .69, .76, 1.425), tasse(x0 + .80, .76, 1.425, .85, turn=.4)


# Cheeses and meats.

def cre_mur(r, x0, p):
    dos(x0, clair(p["mur"], .55)), carreaux(x0, x0 + 1, .0553, 3.2, .2, .0983, lambda i, j: ton(r, p["accent"]) if j in (28, 30) else ton(r, p["mur"], .05), 1.40, True)
    for x in (x0 + .02, x0 + .94):
        bloc(x, x + .04, 1.0, 1.40, 0, 2.70, p["bois"], "bois", .006)
    s = [0, 1, 2, 3, 0, 1]
    r.shuffle(s)
    for j in range(6):
        z = .42 + j * .38
        tablette(x0 + .02, x0 + .98, z, .98, 1.40, p["bois"], "bois", p["lueur"], .035)
        paillon(r, x0 + .08, x0 + .90, 1.03, z, 40)
        if s[j] == 0:
            for k in range(3):
                meule(r, x0 + .21 + k * .285, 1.16, z, .132, .09, r.choice([(.34, .19, .07), (.25, .21, .16), (.60, .40, .15), (.55, .03, .015)]), True)
        elif s[j] == 1:
            for k in range(2):
                coupe(r, x0 + .27 + k * .45, 1.06, z + .012, .19, .105, r.choice(PATES)), meule(r, x0 + .28 + k * .45, 1.24, z + .125, .15, .075, r.choice([(.34, .19, .07), (.62, .56, .44), (.25, .21, .16)])), prix(r, x0 + .27 + k * .45, 1.0, z + .012)
        elif s[j] == 2:
            for k in range(6):
                for q in range(r.choice((2, 3, 4))):
                    meule(r, x0 + .15 + k * .14, 1.08, z + .012 + q * .052, .058, .050, ((.80, .77, .69), (.72, .40, .14), (.10, .10, .11))[(k // 2 + j) % 3])
        else:
            for k in range(4):
                rond(x0 + .17 + k * .22, 1.15, z, [(.05, 0), (.075, .02), (.085, .09), (.060, .15), (.035, .17), (.045, .20)], ((.10, .16, .28), (.60, .42, .22), (.76, .76, .73))[k % 3], n=32)
    lueur(x0 + .5, .7, 1.8, p["lueur"], 3)


def cre_froid(r, x0, p):
    """The cold case: meats on dishes that lean, or cheeses cut."""
    bloc(x0, x0 + 1, .52, 1.0, .06, .44, p["mur"], "laque", .015), bloc(x0, x0 + 1, .56, 1.0, 0, .06, NOIR2)
    for z in (.12, .16, .40):
        tube([(x0, .515, z), (x0 + 1, .515, z)], .009, p["metal"], "chrome")
    bloc(x0, x0 + 1, .97, 1.0, .44, 1.16, (.60, .62, .62), "laque", 0), bloc(x0, x0 + 1, .60, 1.02, 1.16, 1.20, (.72, .70, .66), "laque", .01), tube([(x0, .60, 1.18), (x0 + 1, .60, 1.18)], .014, p["metal"], "chrome"), bloc(x0 + .02, x0 + .98, .62, .635, 1.142, 1.158, (1, .88, .76), "neon", 0)
    if r.random() < .5:
        for k in range(3):
            for z0, y in ((.52, .60), (.86, .74)):
                s = r.choice(["entrecote", "cote", "saucisses", "roti", "tranches", "hache"])
                with groupe(x0 + .175 + k * .325, y, z0, tilt=.95):
                    bloc(-.150, .150, -.06, .20, -.012, 0, (.74, .75, .74), "laque", .005)
                    if s in ("roti", "hache"):
                        viande(r, 0, .07, 0, s, 1.35)
                    else:
                        for v in ((0, .01), (0, .13)) if s == "saucisses" else ((-.068, .015), (.068, .015), (-.066, .125), (.066, .125)):
                            viande(r, *v, 0, s, .95 if s == "saucisses" else .86)
                persil(r, x0 + .035 + k * .325, y - .035, z0 - .045, .28), prix(r, x0 + .255 + k * .325, y - .05, z0 - .02, .85)
    else:
        for z, y in ((.455, .60), (.815, .74)):
            bloc(x0 + .02, x0 + .98, y, .98, z, z + .02, p["bois"], "bois", .003), paillon(r, x0 + .03, x0 + .94, y + .02, z + .02, 50)
            for k in range(4):
                coupe(r, x0 + .14 + k * .24, y + .04, z + .025, .108, r.uniform(.10, .15), r.choice(PATES), r.uniform(-.08, .08)), prix(r, x0 + .14 + k * .24, y + .01, z + .155, .8)
    k = r.randrange(3)
    if k == 0:
        balance(x0 + .30, .72, 1.20, p["accent"], .85), meule(r, x0 + .74, .80, 1.20, .17, .10, (.34, .19, .07)), coupe(r, x0 + .74, .74, 1.302, .13, .09, r.choice(PATES))
    elif k == 1:
        for i in range(5):
            rond(x0 + .14 + i * .11, .74, 1.20, [(.040, 0), (.045, .01), (.045, .10), (.037, .115), (.040, .12), (.040, .135), (.001, .137)], r.choice([(.46, .05, .03), (.62, .42, .08), (.26, .28, .07)]), n=28)
        meule(r, x0 + .80, .76, 1.20, .13, .12, (.60, .40, .15))
    else:
        tube([(x0 + .20, .72, 1.20), (x0 + .20, .72, 1.61), (x0 + .80, .72, 1.61), (x0 + .80, .72, 1.20)], .008, p["metal"], "chrome")
        for i in range(5):
            saucisson(r, x0 + .28 + i * .11, .72, 1.60, r.uniform(.20, .29), .030, corde=.05)


def cre_meules(r, x0, p):
    """Half wheels in straw; hams and a board on the other side of chance."""
    socle(x0, p["bois"], p["metal"]), paillon(r, x0 + .04, x0 + .94, .16, .50, 70), bloc(x0 + .02, x0 + .98, .34, .56, .50, .70, p["bois"], "bois", .008)
    if r.random() < .5:
        for k in range(2):
            coupe(r, x0 + .26 + k * .48, .24, .51, .17, .13, r.choice(PATES), r.uniform(-.12, .12)), prix(r, x0 + .26 + k * .48, .15, .55, 1.2)
        meule(r, x0 + .25, .50, .71, .20, .10, (.34, .19, .07), True)
        for q in range(3):
            meule(r, x0 + .72, .46, .71 + q * .092, .155 - q * .015, .088, ((.25, .21, .16), (.60, .40, .15), (.80, .77, .69))[q])
    else:
        # What goes on a board: a ham in its stand, sausage in slices, gherkins.
        with groupe(x0 + .30, .44, .74):
            jambon(r, 0, 0, .62, .52, .0)
        bloc(x0 + .54, x0 + .94, .16, .40, .50, .53, clair(p["bois"], 1.2), "bois", .008)
        for k in range(7):
            rond(x0 + .60 + k * .042, .22, .575, [(.040, 0), (.040, .010), (.001, .010)], (.46, .08, .05), "laque", 24, math.pi / 2 - .25)
        coupe(r, x0 + .74, .44, .70, .15, .12, r.choice(PATES)), meule(r, x0 + .74, .48, .82, .12, .08, (.55, .03, .015))
        for k in range(2):
            rond(x0 + .10 + k * .30, .18, .50, [(.042, 0), (.046, .008), (.046, .10), (.040, .11), (.044, .135), (.001, .137)], ((.24, .30, .05), (.62, .42, .08))[k], n=26)


def cre_jambons(r, x0, p):
    tube([(x0, .30, 3.08), (x0 + 1, .30, 3.08)], .016, p["metal"], "chrome")
    k = r.randrange(4)
    for i in range(7):
        x = x0 + .09 + i * .137
        jambon(r, x, .27, 3.06, r.uniform(.54, .64), .05) if (i + k) % 4 == 1 else saucisson(r, x, .28, 3.06, r.uniform(.30, .50), r.uniform(.028, .042), corde=.05)


def cre_boucher(r, x0, p):
    personne(r, x0 + .5, 1.16, (.76, .76, .74), tablier=(.05, .10, .24), rayures=True, coiffe=r.choice(["casquette", "calot"]), moustache=r.random() < .6, peau=(.62, .40, .30), poil=(.16, .13, .11), mains=((-.24, -.28, 1.28), (.23, -.30, 1.30)), manches=.5)
    with groupe(x0 + .5, .80, 1.29, tilt=.5):
        bloc(-.22, .22, -.02, .16, -.016, 0, p["bois"], "bois", .006), viande(r, -.08, .05, 0, "entrecote", 1.1), viande(r, .10, .05, 0, "cote", 1.0)


ICI_ = set(globals()) | {"ICI_", "o"}

if __name__ == "__main__":
    images(sys.argv[1])
