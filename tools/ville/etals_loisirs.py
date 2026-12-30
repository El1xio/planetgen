"""Six commerces de loisirs et de machines de plus pour etals.py : réparateur de téléphones et de petits robots, opticien, bandes dessinées, jouets, instruments
de musique, atelier de vélos et de motos. Chacun est fait de morceaux d'un mètre (`MODULES`, qui servent aussi aux boutiques tirées au sort) et d'une pièce
maîtresse. Les images sont dessinées par `images`, que Blender fait lancer par le Python de départ, le seul qui ait Pillow. Aucune vraie marque."""
import contextlib
import math
import os
import random
import subprocess
import sys
from types import SimpleNamespace

# (Set by the first Python, before Blender is started; Blender keeps what it finds.)
os.environ.setdefault("ETALS_PYTHON", sys.executable)
TAU = math.tau

METIERS = ['mobiles', 'opticien', 'bd', 'jouets', 'musique', 'atelier']
# (Twice as many: a first name for each, then a second.)
NOMS = [("#0c2a33", "#ffb52e", "ariblk", "CLINIQUE DU MOBILE"), ("#f4f3ee", "#0b6f73", "georgiaz", "Mille & Une Montures"), ("#ffd21f", "#c4161c", "impact", "BULLES & BASTON !"),
        ("#d8322a", "#fff1cf", "georgiaz", "La Malle aux Merveilles"), ("#2a1220", "#f3b04a", "georgiab", "CORDES & CUIVRES"), ("#e8e1d3", "#d2491a", "impact", "GARAGE DES DEUX ROUES"),
        ("#f0ece2", "#e0402a", "bahnschrift", "ÉCRAN CASSÉ ? ENTREZ."), ("#123a52", "#e9f7f4", "bahnschrift", "LE POINT DE VUE"), ("#1c1b4a", "#ff8f3f", "ariblk", "PLANÈTE PHYLACTÈRE"),
        ("#17566b", "#ffd76a", "ariblk", "TOUPIES & FUSÉES"), ("#e2b23a", "#23151c", "ariblk", "LE LARSEN JOYEUX"), ("#1d2a26", "#8fe3b0", "bahnschrift", "WATTS & PÉDALES")]
LAMPES = [((.80, .90, 1), .75), ((1, .97, .93), 1.0), ((1, .88, .72), .90), ((1, .87, .68), .98), ((1, .78, .56), .88), ((1, .86, .70), .85)]
# Pieces a metre wide, for the shops made up at random: MODULES[trade] = dict(mur=[f], comptoir=[f], vitrine=[f], plafond=[f], vendeur=[f]), each f(r, x0, p).
MODULES = {}


# ---------------------------------------------------------------- outside of Blender: what is drawn

ALBUMS = ["NOVA BLEUE", "TÔLE", "MINUIT CAPE", "BADABOUM", "KRAKEN", "L'ŒIL", "PLEIN GAZ", "PHARE NOIR", "ORBITE 9", "GÉANTS", "RENARDE", "FOUDRE", "SOUS-MARIN", "JUNGLE 88", "GLACE", "CHAT DE FER"]


def couverture(d, W, H, k):
    """The cover of an album that does not exist, one picture to each."""
    from etals import police
    from etals_rue import ell, lisse
    r = random.Random(k * 7 + 1)
    a, b, c, e = [("#0d2b6b", "#ffcf3f", "#f04a3e", "#f6efe0"), ("#e8452c", "#f7d9a0", "#2b2e38", "#fff3dc"), ("#241247", "#ff5fa0", "#ffd15c", "#0c0820"), ("#ffd21f", "#e3241d", "#14233f", "#ffffff"), ("#0d5a63", "#f28f3b", "#f4e3c0", "#062d33"),
                  ("#f2e6cf", "#c8252f", "#17202e", "#2f8f8a"), ("#ff7a2a", "#20284f", "#fff0cf", "#e0262b"), ("#16283f", "#f4c95d", "#d94a34", "#eef0ea"), ("#2a1a5e", "#3fd0c9", "#ff9f45", "#f8f0dc"), ("#d99a4e", "#7a2230", "#33203a", "#ffe9b8"),
                  ("#1f6b52", "#f06a2b", "#fbe7c4", "#0e2a24"), ("#191a22", "#ffe14a", "#e8edf2", "#e5352b"), ("#0a4f8a", "#ffd54a", "#e5e9e2", "#062a4d"), ("#e34a7b", "#2ba56a", "#ffe07a", "#123b2b"), ("#a9dbe6", "#254b8c", "#f0563f", "#ffffff"), ("#4a4f8f", "#f3b63f", "#d7dbe6", "#1a1b35")][k]
    P = lambda q: [(x * W, y * H) for x, y in q]
    E = lambda x, y, R, f, q=None, w=0: d.ellipse((x * W - R * W, y * H - (q or R) * W, x * W + R * W, y * H + (q or R) * W), None if w else f, f if w else None, w)
    L = lambda q, f, w: d.line(P(q), f, int(w * W), "curve")
    d.rectangle((0, 0, W, H), a)
    if k == 0:
        E(.68, .70, .52, b), E(.60, .66, .40, c), L([(.05, .92), (.5, .72), (1, .60)], e, .045), d.polygon(P([(.30, .72), (.24, .48), (.36, .30), (.48, .48), (.42, .72)]), e), d.polygon(P([(.24, .58), (.12, .78), (.29, .72)]), c), d.polygon(P([(.48, .58), (.60, .78), (.43, .72)]), c), E(.36, .48, .055, a), d.polygon(P([(.30, .73), (.42, .73), (.36, .92)]), b)
    elif k == 1:
        d.rounded_rectangle((W * .14, H * .30, W * .86, H * .86), W * .1, b, c, 9), E(.34, .50, .13, c), E(.66, .50, .13, c), E(.34, .50, .07, a), E(.66, .50, .07, e), d.rectangle((W * .46, H * .20, W * .54, H * .30), c), E(.5, .20, .07, a, None, 0), E(.5, .20, .05, e)
        for i in range(7):
            d.rectangle((W * (.26 + i * .07), H * .68, W * (.30 + i * .07), H * .78), c)
    elif k == 2:
        E(.60, .46, .34, c)
        x = 0
        while x < 1:
            w, h = r.uniform(.08, .17), r.uniform(.14, .40)
            d.rectangle((x * W, H * (1 - h), (x + w) * W, H), e)
            for _ in range(int(h * 34)):
                u, v = x + r.uniform(.01, w - .03), 1 - r.uniform(.02, h - .02)
                d.rectangle((u * W, v * H, (u + .022) * W, (v + .013) * H), c)
            x += w
        d.polygon(P(lisse([(.40, .36), (.46, .34), (.52, .44), (.86, .62), (.66, .66), (.70, .78), (.52, .72), (.48, .86), (.42, .72), (.34, .74), (.36, .50)], n=5)), b), E(.43, .34, .065, e), d.polygon(P([(.36, .42), (.50, .42), (.48, .72), (.38, .72)]), e)
    elif k == 3:
        for i in range(24):
            if i % 2:
                d.polygon([(W * .5, H * .58), (W * .5 + 700 * math.cos(TAU * i / 24), H * .58 + 700 * math.sin(TAU * i / 24)), (W * .5 + 700 * math.cos(TAU * (i + 1) / 24), H * .58 + 700 * math.sin(TAU * (i + 1) / 24))], "#ff9a1f")
        q = [(W * .5 + W * (.46 if i % 2 else .27) * math.cos(TAU * i / 26), H * .58 + W * (.46 if i % 2 else .27) * math.sin(TAU * i / 26)) for i in range(26)]
        d.polygon(q, b, c, 8), d.text((W * .5, H * .58), "BOUM", e, police("impact", W * .24), anchor="mm")
    elif k == 4:
        for i in range(5):
            q = [(.02 + i * .24, 1.05), (.10 + i * .18, .80), (.0 + i * .26, .62 - .08 * (i % 2)), (.16 + i * .17, .44 + .06 * (i % 3)), (.10 + i * .20, .36)]
            t = lisse(q, False, 10)
            for j, (x, y) in enumerate(t):
                E(x, y, .075 * (1 - .8 * j / len(t)), b if i % 2 else "#d9622b")
        d.polygon(P([(.28, .60), (.74, .56), (.66, .70), (.36, .72)]), c), L([(.50, .58), (.48, .36)], c, .02), d.polygon(P([(.50, .37), (.68, .53), (.50, .55)]), c)
    elif k == 5:
        d.polygon(P(lisse([(.02, .58), (.5, .36), (.98, .58), (.5, .80)], n=9)), "#fffaf0", c, 8), E(.5, .58, .24, b), E(.5, .58, .16, e), E(.5, .58, .09, c), E(.43, .53, .045, "#ffffff")
        for i in range(9):
            t = math.pi * (i + 1) / 10
            L([(.5 - .50 * math.cos(t), .53 - .22 * math.sin(t)), (.5 - .60 * math.cos(t), .50 - .31 * math.sin(t))], c, .03)
    elif k == 6:
        for i in range(12):
            y = .28 + i * .062
            L([(r.uniform(-.1, .4), y), (r.uniform(.6, 1.1), y)], c if i % 2 else b, .012)
        d.polygon(P(lisse([(.06, .72), (.10, .60), (.34, .56), (.46, .46), (.70, .46), (.80, .58), (.95, .62), (.95, .73), (.5, .76)], n=5)), e), d.polygon(P([(.42, .57), (.50, .49), (.67, .49), (.73, .58)]), c)
        for x in (.27, .76):
            E(x, .74, .115, b), E(x, .74, .05, c)
    elif k == 7:
        d.polygon(P([(.5, .34), (1.1, .16), (1.1, .52)]), b), d.polygon(P([(.5, .34), (-.1, .22), (-.1, .48)]), "#c9a24b"), d.polygon(P([(.42, .40), (.58, .40), (.66, .90), (.34, .90)]), e)
        for y in (.48, .64, .80):
            d.polygon(P([(.42 - (y - .40) * .16, y), (.58 + (y - .40) * .16, y), (.595 + (y - .40) * .16, y + .07), (.405 - (y - .40) * .16, y + .07)]), c)
        d.rectangle((W * .43, H * .30, W * .57, H * .40), "#fff6cf"), d.polygon(P([(.40, .30), (.60, .30), (.5, .22)]), c), d.polygon(P(lisse([(-.1, .92), (.2, .86), (.5, .90), (.8, .85), (1.1, .92), (1.1, 1.1), (-.1, 1.1)], n=5)), "#0a1626")
    elif k == 8:
        E(.5, .58, .40, e), E(.5, .56, .30, "#171232"), E(.62, .48, .09, b), E(.38, .64, .13, c), L([(.20, .66), (.56, .62)], b, .02), E(.5, .58, .40, "#b9b3c9", None, 10), d.polygon(P([(.12, 1), (.22, .84), (.78, .84), (.88, 1)]), e), d.rectangle((W * .38, H * .88, W * .62, H * .95), c)
        for _ in range(40):
            x, y = r.random(), r.random()
            E(x, y, .006, b) if (x - .5) ** 2 + ((y - .58) * 1.5) ** 2 > .19 else None
    elif k == 9:
        E(.70, .40, .16, e)
        for i, f in enumerate((b, c)):
            d.polygon(P([(0, 1), (0, .74 + i * .1)] + [(x / 10, .70 + i * .13 + .06 * math.sin(x * 1.3 + i * 2)) for x in range(11)] + [(1, 1)]), f)
        for x, s in ((.30, 1.0), (.66, .55)):
            for q in (-.17, -.02, .15):
                L([(x, .44 + (1 - s) * .18), (x + q * s * 1.2, .60), (x + q * s, .44 + s * .44 + (1 - s) * .18)], "#1b1020", .022 * s)
            E(x, .42 + (1 - s) * .18, .14 * s, "#1b1020", .08 * s), E(x - .04 * s, .42 + (1 - s) * .18, .03 * s, "#ff5a2a")
    elif k == 10:
        d.polygon(P([(.10, .28), (.36, .42), (.64, .42), (.90, .28), (.88, .62), (.5, .92), (.12, .62)]), b), d.polygon(P([(.14, .62), (.36, .60), (.5, .92)]), c), d.polygon(P([(.86, .62), (.64, .60), (.5, .92)]), c), d.polygon(P([(.18, .36), (.31, .44), (.20, .50)]), e), d.polygon(P([(.82, .36), (.69, .44), (.80, .50)]), e)
        d.polygon(P([(.24, .56), (.40, .60), (.30, .63)]), e), d.polygon(P([(.76, .56), (.60, .60), (.70, .63)]), e), E(.5, .885, .045, e)
    elif k == 11:
        d.polygon(P([(.62, .20), (.22, .58), (.46, .58), (.30, .98), (.82, .48), (.55, .48), (.74, .20)]), b, c, 6), d.polygon(P([(.0, 1), (.10, .80), (.22, .84), (.30, 1)]), e), E(.16, .77, .06, e)
    elif k == 12:
        d.polygon(P(lisse([(.08, .60), (.24, .48), (.74, .48), (.94, .58), (.76, .70), (.24, .72)], n=6)), b), d.rounded_rectangle((W * .40, H * .36, W * .60, H * .52), 12, b), L([(.50, .36), (.50, .27), (.58, .27)], b, .03), d.polygon(P([(0, 1), (.2, .9), (.5, .96), (.8, .88), (1, .95), (1, 1)]), e)
        for x in (.30, .48, .66):
            E(x, .595, .065, e), E(x, .595, .045, "#bfe9ff")
        for _ in range(16):
            E(r.uniform(.05, .95), r.uniform(.24, .92), r.uniform(.008, .022), c, None, 3)
    elif k == 13:
        for i in range(9):
            x, y, t = r.random(), .30 + .08 * i, r.uniform(-.6, .6)
            d.polygon(P(lisse([(x, y), (x + .34 * math.cos(t) - .06, y + .24 * math.sin(t) + .10), (x + .55 * math.cos(t), y + .40 * math.sin(t) + .06), (x + .34 * math.cos(t) + .06, y + .24 * math.sin(t) - .04)], n=5)), b if i % 2 else e)
        E(.34, .62, .10, c), E(.60, .62, .10, c), E(.36, .62, .045, "#111111"), E(.58, .62, .045, "#111111")
    elif k == 14:
        d.polygon(P([(-.1, .92), (.28, .34), (.44, .58), (.62, .26), (1.1, .92)]), e), d.polygon(P([(.28, .34), (.44, .58), (.36, .72), (.24, .60), (.14, .56)]), "#c3dfee"), d.polygon(P([(.62, .26), (.82, .54), (.70, .60), (.60, .50), (.54, .40)]), "#c3dfee"), d.rectangle((0, H * .86, W, H), b)
        d.polygon(P([(.40, .80), (.52, .80), (.50, .93), (.42, .93)]), c), E(.46, .77, .05, c), L([(.54, .74), (.57, .95)], "#17202e", .015)
    else:
        E(.5, .62, .33, c), d.polygon(P([(.22, .48), (.24, .28), (.42, .42)]), c), d.polygon(P([(.78, .48), (.76, .28), (.58, .42)]), c), E(.37, .58, .085, b), E(.63, .58, .085, b), d.rectangle((W * .36, H * .54, W * .385, H * .62), e), d.rectangle((W * .62, H * .54, W * .645, H * .62), e), d.polygon(P([(.46, .68), (.54, .68), (.5, .72)]), e)
        for s in (-1, 1):
            for i in range(3):
                L([(.5 + s * .10, .72 + i * .015), (.5 + s * .46, .66 + i * .05)], e, .012)
        for q in ((.30, .82), (.42, .86), (.58, .86), (.70, .82)):
            E(*q, .018, e)
    # Its title over a band of its own colours, a small seal.
    d.rectangle((0, 0, W, H * .20), (b, c, c, b, b, b, b, c, c, b, b, "#e5352b", b, b, b, b)[k])
    t = W * (.24 if k == 1 else .30)
    while d.textlength(ALBUMS[k], police("impact" if k % 3 else "ariblk", t)) > W * .90:
        t -= 2
    d.text((W * .5, H * (.115 if k == 1 else .105)), ALBUMS[k], (a, "#ffffff", "#241247", c, "#062d33", "#ffffff", "#fff0cf", "#ffffff", "#2a1a5e", "#ffe9b8", "#ffffff", "#ffffff", "#062a4d", "#ffffff", "#ffffff", "#1a1b35")[k], police("impact" if k % 3 else "ariblk", t), anchor="mm")
    E(.89, .945, .055, "#ffffff"), d.text((W * .89, H * .945), str(k % 7 + 1), "#17171b", police("ariblk", W * .07), anchor="mm")


def lettres_test(d, W, H, encre="#14161a"):
    """The chart one reads at the optician's, smaller and smaller."""
    from etals import police
    y = H * .10
    for i, l in enumerate(("E", "F P", "T O Z", "L P E D", "P E C F D", "E D F C Z P", "F E L O P Z D")):
        t = H * (.17, .125, .098, .078, .062, .050, .040)[i]
        d.text((W * .5, y + t * .5), l, encre, police("ariblk", t), anchor="mm")
        y += t * 1.22
        if i in (3, 5):
            d.rectangle((W * .16, y - t * .10, W * .84, y - t * .03), ("#d8322a", "#1f9a5a")[i == 5])


def images(dossier):
    """`loisirs.png`, sixty-four pictures, eight by eight: 0 to 15 albums, 16 to 23 boxes of toys, 24 to 31 cases of telephones, 32 to 39 their screens, 40 to 43 optics, 44 to 49 concerts, 50 to 53 the workshop, 54 to 63 the rest.
    `lettres.png`: the chart. `fresque_bd.png`: the wall of the comics."""
    from PIL import Image, ImageDraw
    from etals import police
    from etals_rue import ell, lisse
    N, tout = 512, Image.new("RGB", (2048, 2048), "#888")
    for k in range(64):
        r = random.Random(k * 13 + 5)
        W, H = (344, 512) if k < 16 or 60 <= k else (256, 512) if 24 <= k < 40 else (512, 512)
        im = Image.new("RGB", (W, H), "#f3ead6")
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c, nom="ariblk", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
        E = lambda x, y, R, f=None, o=None, w=1: d.ellipse((x - R, y - R, x + R, y + R), f, o, w)
        if k < 16:
            couverture(d, W, H, k)
        elif k < 24:
            f, c, e = (("#d8322a", "#ffd76a", "#fff4dc"), ("#17566b", "#ff9f45", "#eaf6f2"), ("#ffc42e", "#d8322a", "#20284f"), ("#2ba06a", "#fff0c2", "#123b2b"), ("#5b3a94", "#ffd15c", "#f6eaff"), ("#e9782c", "#20284f", "#fff4dc"), ("#8ecbe0", "#d8322a", "#20405f"), ("#f2e7cf", "#17566b", "#d8322a"))[k - 16]
            im.paste(f, (0, 0, N, N))
            for i in range(0, 28, 2):
                d.polygon([(256, 290), (256 + 600 * math.cos(TAU * i / 28), 290 + 600 * math.sin(TAU * i / 28)), (256 + 600 * math.cos(TAU * (i + 1) / 28), 290 + 600 * math.sin(TAU * (i + 1) / 28))], tuple(int(int(f[m:m + 2], 16) * .86) for m in (1, 3, 5)))
            j = k - 16
            if j == 0:
                d.rounded_rectangle((120, 250, 320, 350), 40, c), d.rectangle((300, 190, 410, 350), c), d.rectangle((325, 215, 385, 270), f), d.rectangle((150, 190, 185, 255), c), d.rectangle((285, 175, 425, 195), e)
                for x in (160, 240, 320, 385):
                    E(x, 362, 34, e, "#20284f", 8)
            elif j == 1:
                d.rounded_rectangle((170, 170, 342, 280), 18, e), E(220, 222, 24, c), E(292, 222, 24, c), d.rounded_rectangle((150, 290, 362, 420), 18, c), d.rectangle((195, 320, 317, 390), e), d.line([(256, 170), (256, 130)], e, 10), E(256, 126, 14, c)
            elif j == 2:
                d.polygon([(200, 400), (180, 260), (256, 130), (332, 260), (312, 400)], e), E(256, 262, 34, f), d.polygon([(184, 310), (110, 420), (200, 400)], c), d.polygon([(328, 310), (402, 420), (312, 400)], c), d.polygon([(215, 405), (297, 405), (256, 480)], c)
            elif j == 3:
                for x, y, l, q in ((110, 280, "A", c), (270, 280, "B", "#ffc42e"), (190, 130, "C", "#ff8f6a")):
                    d.rounded_rectangle((x, y, x + 145, y + 145), 14, q, e, 9), T(x + 72, y + 72, l, 110, e)
            elif j == 4:
                E(256, 290, 130, c), E(160, 180, 52, c), E(352, 180, 52, c), E(256, 330, 62, e), E(205, 260, 17, "#241239"), E(307, 260, 17, "#241239"), E(256, 310, 20, "#241239"), d.arc((226, 315, 286, 365), 20, 160, "#241239", 8)
            elif j == 5:
                d.polygon([(256, 110), (380, 250), (256, 420), (132, 250)], c), d.polygon([(256, 110), (256, 250), (132, 250)], e), d.polygon([(256, 420), (256, 250), (380, 250)], "#ffd15c"), d.line(lisse([(256, 420), (300, 450), (250, 480), (330, 505)], False), e, 7)
            elif j == 6:
                E(256, 235, 120, c)
                for x in (-60, 60):
                    d.ellipse((256 + x - 30, 115, 256 + x + 30, 355), e)
                d.polygon([(190, 330), (322, 330), (285, 385), (227, 385)], e), d.rounded_rectangle((222, 395, 290, 440), 8, "#8a5a2a")
            else:
                d.polygon(lisse([(90, 390), (120, 300), (210, 250), (290, 260), (330, 170), (420, 150), (440, 200), (370, 220), (360, 330), (330, 420), (290, 420), (280, 360), (210, 360), (200, 420), (160, 420), (150, 360)], n=6), c), E(392, 178, 9, e)
                for i in range(6):
                    d.polygon([(150 + i * 32, 285 - i * 8), (166 + i * 32, 245 - i * 8), (184 + i * 32, 278 - i * 6)], e)
            T(256, 62, ("EXPRESS 27", "TIC-TAC", "ALUNIR", "ABC", "GROS OURS", "BON VENT", "BALLON", "DINO")[j], (68, 80, 88, 100, 62, 66, 80, 100)[j], e)
        elif k < 32:
            c = (("#ff5a3c", "#ffd15c", "#20284f"), ("#0c3b46", "#3fd0c9", "#f6efe0"), ("#f2b3c6", "#7c1f3a", "#fff3e0"), ("#17171c", "#e8b52a", "#e8e4da"), ("#2f6fb0", "#fff0c2", "#e5352b"), ("#e9e2d2", "#2ba06a", "#d2491a"), ("#5b3a94", "#ff9f45", "#8fe3ff"), ("#1f5a45", "#ffb0a0", "#f6e4bd"))[k - 24]
            im.paste(c[0], (0, 0, W, H))
            j = k - 24
            if j in (0, 6):
                for i in range(7):
                    d.line([(x, 60 + i * 72 + 28 * math.sin(x / 40 + i * (1 + j))) for x in range(-10, 270, 6)], c[1 + i % 2], 30, "curve")
            elif j == 1:
                E(128, 300, 100, c[1]), E(128, 300, 62, c[0]), E(128, 300, 30, c[2])
            elif j == 2:
                for i in range(20):
                    E(r.uniform(0, 256), r.uniform(100, 512), r.uniform(12, 30), c[1 + i % 2])
            elif j == 3:
                for i in range(6):
                    d.polygon([(0, 90 + i * 80), (128, 150 + i * 80), (256, 90 + i * 80), (256, 120 + i * 80), (128, 180 + i * 80), (0, 120 + i * 80)], c[1 + i % 2])
            elif j == 4:
                d.polygon([(0, 512), (0, 380), (90, 260), (160, 350), (210, 300), (256, 360), (256, 512)], c[1]), E(180, 190, 44, c[2])
            elif j == 5:
                for i in range(5):
                    for q in range(9):
                        d.rectangle((i * 52, q * 58, i * 52 + 50, q * 58 + 56), c[r.randrange(3)])
            else:
                for i in range(12):
                    x, y, t = r.uniform(0, 256), r.uniform(90, 512), r.uniform(0, 6)
                    d.polygon(lisse([(x, y), (x + 40 * math.cos(t) - 14 * math.sin(t), y + 40 * math.sin(t) + 14 * math.cos(t)), (x + 90 * math.cos(t), y + 90 * math.sin(t)), (x + 40 * math.cos(t) + 14 * math.sin(t), y + 40 * math.sin(t) - 14 * math.cos(t))], n=4), c[1 + i % 2])
        elif k < 40:
            j = k - 32
            im.paste(("#122a55", "#101418", "#f2efe6", "#3a1450", "#07301f", "#f5a13a", "#0e4c5e", "#c8283a")[j], (0, 0, W, H))
            if j in (0, 3, 5):
                for i in range(4):
                    for q in range(5):
                        d.rounded_rectangle((22 + i * 56, 120 + q * 66, 66 + i * 56, 164 + q * 66), 11, r.choice(["#ff5a3c", "#ffd15c", "#3fd0c9", "#ffffff", "#8f7bff", "#59d86f"]))
                T(128, 66, ("08:42", "", "", "23:10", "", "12:00")[j], 62, "#ffffff", "bahnschrift")
            elif j == 1:
                E(128, 230, 84, None, "#59d86f", 18), T(128, 230, "87%", 58, "#ffffff", "bahnschrift"), T(128, 380, "BATTERIE", 38, "#59d86f", "bahnschrift")
            elif j == 2:
                for i in range(6):
                    d.line([(0, r.uniform(60, 480)), (256, r.uniform(60, 480))], "#d9c9a0", 22), d.line([(r.uniform(0, 256), 0), (r.uniform(0, 256), 512)], "#c3d7c0", 18)
                d.line([(40, 460), (90, 330), (170, 300), (190, 160)], "#2f6fd0", 16, "curve"), E(190, 140, 24, "#e5352b")
            elif j == 4:
                for i in range(20):
                    h = 20 + 110 * abs(math.sin(i * .7) * math.cos(i * .23))
                    d.rectangle((14 + i * 12, 250 - h, 21 + i * 12, 250 + h), "#5dffa0")
                E(128, 430, 36, "#5dffa0")
            elif j == 6:
                E(128, 200, 70, "#ffd15c"), d.polygon([(0, 512), (0, 330), (80, 290), (150, 340), (256, 270), (256, 512)], "#062b36"), T(128, 420, "21°", 90, "#ffffff", "bahnschrift")
            else:
                d.polygon([(128, 130), (150, 240), (256, 260), (150, 290), (128, 400), (106, 290), (0, 260), (106, 240)], "#ffe9c9"), T(128, 460, "APPEL", 44, "#ffffff", "bahnschrift")
        elif k == 40:
            im.paste("#fbfbf6", (0, 0, N, N)), lettres_test(d, N, N)
        elif k == 41:
            # An eye in section.
            im.paste("#0b4f55", (0, 0, N, N)), E(270, 256, 170, "#f3ead6"), E(270, 256, 150, "#e8a08a"), E(270, 256, 134, "#f7efe0"), d.polygon(lisse([(150, 170), (90, 210), (72, 256), (90, 302), (150, 342)], n=6), "#bfe3ea"), d.ellipse((130, 190, 185, 322), "#5fb0c0"), d.rectangle((130, 232, 150, 280), "#0b1a1c"), d.polygon([(420, 235), (512, 215), (512, 300), (420, 280)], "#e8a08a")
            for y in (170, 256, 342):
                d.line([(0, y), (120, 256 + (y - 256) * .5), (404, 256 - (y - 256) * .15)], "#ffd15c", 5)
            T(256, 40, "VOIR LOIN, VOIR PRÈS", 34, "#ffffff", "bahnschrift")
        elif k == 42:
            # A test of colours: a number among dots.
            im.paste("#f6f1e4", (0, 0, N, N))
            masque = Image.new("L", (N, N), 0)
            ImageDraw.Draw(masque).text((256, 256), "74", 255, police("ariblk", 250), anchor="mm")
            for _ in range(2600):
                x, y, R = r.uniform(20, 492), r.uniform(20, 492), r.uniform(5, 13)
                if (x - 256) ** 2 + (y - 256) ** 2 < 230 ** 2:
                    E(x, y, R, r.choice(["#e0652f", "#e98a3c", "#d9482c"] if masque.getpixel((int(x), int(y))) else ["#7fa34a", "#a3b85c", "#5f8f58", "#b9c47e"]))
        elif k == 43:
            im.paste("#ffcf4a", (0, 0, N, N))
            for s in (-1, 1):
                E(256 + s * 112, 270, 98, "#17343c"), E(256 + s * 112, 270, 76, "#3fb0b0"), d.polygon([(256 + s * 112 - 50, 300), (256 + s * 112 + 10, 215), (256 + s * 112 + 34, 220), (256 + s * 112 - 26, 318)], "#a9e6dc")
            d.arc((216, 225, 296, 300), 190, 350, "#17343c", 18), T(256, 90, "SOLAIRES", 80, "#17343c"), T(256, 440, "LA 2e PAIRE À 1 €", 40, "#17343c")
        elif k < 50:
            j = k - 44
            f, c, e = (("#1d1430", "#ff5a7a", "#ffd15c"), ("#e8a21c", "#20141c", "#c8283a"), ("#0d4f55", "#f6e4bd", "#ff8a3c"), ("#c8283a", "#f7e6c4", "#1a1216"), ("#e9e0cc", "#1f4f8a", "#e0522a"), ("#17171b", "#3fd0c9", "#f4efe2"))[j]
            im.paste(f, (0, 0, N, N))
            if j == 0:
                for i in range(9):
                    E(256, 290, 172 - i * 19, None, c if i % 2 else e, 10)
            elif j == 1:
                for i in range(6):
                    d.rectangle((70 + i * 66, 150, 120 + i * 66, 430), c), d.rectangle((108 + i * 66, 150, 142 + i * 66, 320), e) if i % 3 != 2 else None
            elif j == 2:
                d.polygon(lisse([(150, 460), (130, 360), (180, 300), (160, 230), (230, 200), (300, 230), (290, 300), (350, 360), (320, 460)], n=6), c), E(238, 330, 34, f), d.line([(238, 330), (390, 130)], e, 22)
            elif j == 3:
                E(170, 390, 58, c), E(360, 350, 58, c), d.line([(222, 390), (222, 170), (412, 130), (412, 350)], c, 20), d.line([(222, 180), (412, 140)], c, 46)
            elif j == 4:
                E(256, 290, 150, c), E(256, 290, 120, f), E(256, 290, 26, e)
                for i in range(8):
                    d.line([(256 + 126 * math.cos(TAU * i / 8), 290 + 126 * math.sin(TAU * i / 8)), (256 + 150 * math.cos(TAU * i / 8), 290 + 150 * math.sin(TAU * i / 8))], e, 14)
                d.line([(90, 130), (270, 280)], e, 15), d.line([(430, 120), (240, 290)], e, 15)
            else:
                for i in range(26):
                    h = 30 + 130 * abs(math.sin(i * .55) * math.cos(i * .19 + 1))
                    d.rectangle((44 + i * 17, 300 - h, 54 + i * 17, 300 + h), c if i % 4 else e)
            T(256, 66, ("LES LARSENS", "PIANO DEBOUT", "BOIS & NERFS", "FANFARE N° 5", "GROSSE CAISSE", "ONDES CARRÉES")[j], (58, 52, 56, 56, 50, 50)[j], c), T(256, 480, ("samedi 21 h", "vendredi minuit", "dimanche 17 h", "place du marché", "tous les mardis", "sous-sol, 2 h")[j], 36, e, "georgiaz")
        elif k == 50:
            im.paste("#d2491a", (0, 0, N, N)), E(256, 280, 150, None, "#fff1cf", 20), E(256, 280, 34, "#fff1cf")
            for i in range(12):
                d.line([(256, 280), (256 + 145 * math.cos(TAU * i / 12), 280 + 145 * math.sin(TAU * i / 12))], "#fff1cf", 6)
            T(256, 66, "RÉVISION", 86, "#fff1cf"), T(256, 476, "vélo, moto, tandem", 38, "#fff1cf", "georgiaz")
        elif k == 51:
            im.paste("#1d2a26", (0, 0, N, N)), d.rectangle((16, 16, 495, 495), None, "#8fe3b0", 5), T(256, 66, "TARIFS", 74, "#8fe3b0", "bahnschrift")
            for i, (a, b) in enumerate((("Crevaison", 9), ("Freins", 24), ("Chaîne", 18), ("Batterie", 79), ("Vidange", 0))):
                T(46, 155 + i * 70, a, 50, "#f4efe2", "bahnschrift", "lm"), T(466, 155 + i * 70, str(b) if b else "?!", 50, "#ffb52e", "bahnschrift", "rm")
        elif k == 52:
            im.paste("#ffc42e", (0, 0, N, N)), d.polygon([(290, 60), (130, 290), (240, 290), (200, 460), (385, 215), (270, 215)], "#1a1a1a"), T(256, 480, "72 VOLTS", 52, "#1a1a1a")
        elif k == 53:
            im.paste("#f2ead8", (0, 0, N, N))
            for i in range(4):
                E(110 + i % 2 * 290, 140 + i // 2 * 230, 82, None, "#1b1b1e", 20), E(110 + i % 2 * 290, 140 + i // 2 * 230, 18, "#d2491a")
            T(256, 256, "PNEUS", 100, "#1b1b1e", "impact")
        elif k == 54:
            # A rug for the readers.
            im.paste("#1c1b4a", (0, 0, N, N))
            for i, c in enumerate(("#ff8f3f", "#1c1b4a", "#ffd21f", "#e3241d", "#1c1b4a", "#fff3dc")):
                E(256, 256, 250 - i * 40, c)
        elif k == 55:
            im.paste("#fffaf0", (0, 0, N, N))
            for j in range(6):
                for i in range(5):
                    d.line([(30, 60 + j * 78 + i * 9), (482, 60 + j * 78 + i * 9)], "#2a2622", 2)
                for i in range(12):
                    x, y = 60 + i * 35, 60 + j * 78 + r.randrange(0, 36)
                    d.ellipse((x - 7, y - 5, x + 7, y + 5), "#1a1614"), d.line([(x + 6, y), (x + 6, y - 30)], "#1a1614", 3)
        elif k == 56:
            im.paste("#101820", (0, 0, N, N)), T(256, 150, "ÉCRAN", 116, "#ffb52e", "impact"), T(256, 270, "20 MIN", 130, "#ffffff", "impact"), T(256, 400, "pendant le café", 54, "#59d8e8", "georgiaz")
        elif k == 57:
            im.paste("#0c3b46", (0, 0, N, N))
            for i in range(4):
                d.rounded_rectangle((60 + i * 22, 60 + i * 92, 380 + i * 22, 130 + i * 92), 14, ("#e8e4da", "#ffb52e", "#3fd0c9", "#17171c")[i], "#ffffff", 4), d.line([(395 + i * 22, 95 + i * 92), (470, 95 + i * 92)], "#ffffff", 4)
        elif k < 60:
            im.paste(("#ffffff", "#e5352b")[k - 58], (0, 0, N, N)), T(256, 200, ("NOUVEAU", "SOLDES")[k - 58], (90, 112)[k - 58], ("#e5352b", "#ffffff")[k - 58], "impact"), T(256, 350, ("cette semaine", "tout doit rouler")[k - 58], 62, ("#17171b", "#ffe14a")[k - 58], "georgiaz")
        else:
            # Pages: frames, balloons.
            y = 14
            for j in range(3):
                h, x, cut = 154, 14, r.uniform(110, 230)
                for a, b in ((x, cut), (cut + 8, W - 14)):
                    f = r.choice(["#ffd15c", "#8ecbe0", "#e98a6a", "#c9b8e0", "#8fc79a", "#20284f"])
                    d.rectangle((a, y, b, y + h), f, "#17171b", 4)
                    u = r.uniform(a + 24, b - 24)
                    d.ellipse((u - 20, y + 62, u + 20, y + 102), "#f2c9a0", "#17171b", 3), d.polygon([(u - 30, y + h - 2), (u - 18, y + 104), (u + 18, y + 104), (u + 30, y + h - 2)], r.choice(["#e5352b", "#2f6fb0", "#2ba06a"]), "#17171b", 3), d.ellipse((a + 8, y + 8, min(a + 90, b - 6), y + 48), "#ffffff", "#17171b", 3)
                y += h + 10
        tout.paste(im.resize((256, 256), Image.LANCZOS), (k % 8 * 256, k // 8 * 256))
    tout.save(os.path.join(dossier, "loisirs.png"))

    im = Image.new("RGB", (900, 1100), "#fcfcf8")
    lettres_test(ImageDraw.Draw(im), 900, 1100)
    im.save(os.path.join(dossier, "lettres.png"))

    # The wall of the comics: a giant of tin over a town, someone on their machine, a sky in rays and dots.
    W, H = 1900, 1500
    im = Image.new("RGB", (W, H), "#ffc42e")
    d = ImageDraw.Draw(im)
    for i in range(0, 48, 2):
        d.polygon([(1180, 760), (1180 + 2600 * math.cos(TAU * i / 48), 760 + 2600 * math.sin(TAU * i / 48)), (1180 + 2600 * math.cos(TAU * (i + 1) / 48), 760 + 2600 * math.sin(TAU * (i + 1) / 48))], "#ff9a2a")
    for i in range(60):
        for j in range(26):
            R = 13 * (1 - j / 26)
            d.ellipse((i * 34 + 17 * (j % 2) - R, j * 30 - R, i * 34 + 17 * (j % 2) + R, j * 30 + R), "#e8452c")
    r, x = random.Random(3), 0
    for t, c in ((0, "#7a2f6b"), (1, "#2a1a4e")):
        x = -20
        while x < W:
            w, h = r.uniform(90, 190), r.uniform(260, 640) * (1 - .36 * t)
            d.rectangle((x, H - h, x + w, H), c)
            for _ in range(int(h * w / 5200)):
                a, b = x + r.uniform(10, w - 26), H - r.uniform(20, h - 26)
                d.rectangle((a, b, a + 15, b + 22), "#ffd76a" if t else "#c4567a")
            x += w + r.uniform(-6, 14)
    o = "#1b1230"
    def bloc_(q, c):
        d.polygon(q, c), d.line(q + q[:2], o, 14, "curve")
    bloc_([(980, 640), (1380, 640), (1430, 1080), (930, 1080)], "#c9d4d8"), bloc_([(1040, 330), (1320, 330), (1340, 600), (1020, 600)], "#dfe7e6"), bloc_([(1010, 1080), (1160, 1080), (1150, 1420), (1000, 1420)], "#9fb0b8"), bloc_([(1200, 1080), (1350, 1080), (1370, 1420), (1220, 1420)], "#9fb0b8")
    bloc_(lisse([(960, 680), (800, 640), (640, 440), (560, 300), (640, 250), (740, 400), (900, 560)], n=6), "#9fb0b8"), bloc_(lisse([(1400, 680), (1560, 760), (1660, 980), (1600, 1040), (1480, 880), (1390, 820)], n=6), "#9fb0b8")
    for x in (1110, 1250):
        d.ellipse((x - 52, 400, x + 52, 504), "#ffe14a", o, 12), d.ellipse((x - 18, 434, x + 18, 470), "#e5352b")
    for i in range(8):
        d.rectangle((1066 + i * 29, 535, 1084 + i * 29, 575), o)
    d.line([(1180, 330), (1180, 240)], o, 14), d.ellipse((1148, 190, 1212, 254), "#e5352b", o, 10), d.ellipse((1090, 740, 1270, 920), "#e5352b", o, 14), d.polygon([(1195, 765), (1130, 845), (1175, 845), (1160, 900), (1235, 815), (1190, 815)], "#ffe14a"), d.ellipse((500, 190, 640, 330), "#c9d4d8", o, 14)
    # (Who flies before it.)
    bloc_(lisse([(150, 830), (420, 760), (640, 800), (700, 850), (420, 900), (200, 900)], n=6), "#17566b"), bloc_([(170, 830), (90, 720), (230, 810)], "#e5352b"), bloc_(lisse([(350, 780), (370, 620), (450, 590), (500, 690), (500, 780)], n=5), "#e5352b"), d.ellipse((390, 490, 500, 600), "#8a4f33", o, 12), bloc_(lisse([(400, 520), (440, 470), (510, 500), (500, 530)], n=5), "#1b1230"), bloc_(lisse([(390, 640), (240, 600), (120, 660), (230, 680), (370, 700)], n=5), "#ffe14a")
    for i in range(6):
        d.line([(0, 860 + i * 16), (150 - i * 18, 860 + i * 10)], "#ffffff", 7)
    im.resize((1425, 1125), Image.LANCZOS).save(os.path.join(dossier, "fresque_bd.png"))


def petit(im, d, k):
    """The six small signs, then six bills."""
    from PIL import Image, ImageDraw
    from etals import police
    from etals_rue import lisse
    N = 512
    T = lambda x, y, mot, t, c, nom="ariblk", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
    E = lambda x, y, R, f=None, o=None, w=1: d.ellipse((x - R, y - R, x + R, y + R), f, o, w)
    if k < 6:
        f, c = NOMS[k][:2]
        im.paste(f, (0, 0, N, N)), d.rounded_rectangle((16, 16, N - 17, N - 17), 40, None, c, 9)
    if k == 0:
        d.rounded_rectangle((165, 66, 347, 406), 30, "#ffffff"), d.rounded_rectangle((182, 98, 330, 372), 8, "#12424f"), d.line([(182, 160), (240, 200), (215, 250), (285, 270), (330, 340)], "#ffffff", 8), d.line([(240, 200), (330, 150)], "#ffffff", 6), d.line([(215, 250), (182, 300)], "#ffffff", 6), T(256, 454, "RÉPARÉ !", 58, c)
    elif k == 1:
        for s in (-1, 1):
            E(256 + s * 104, 225, 86, "#bfe3de", c, 24), d.line([(256 + s * 60, 255), (256 + s * 105, 180)], "#ffffff", 16)
        d.arc((206, 165, 306, 265), 200, 340, c, 20), T(256, 410, "EXAMEN DE VUE", 44, c)
    elif k == 2:
        q = [(256 + (218 if i % 2 else 150) * math.cos(TAU * i / 24), 220 + (165 if i % 2 else 112) * math.sin(TAU * i / 24)) for i in range(24)]
        d.polygon(q, "#ffffff", "#17171b", 9), d.polygon([(180, 320), (110, 430), (250, 335)], "#ffffff"), T(256, 222, "BD", 150, c, "impact"), T(320, 446, "& FIGURINES", 44, c)
    elif k == 3:
        E(256, 270, 128, c), E(160, 158, 54, c), E(352, 158, 54, c), E(160, 158, 28, f), E(352, 158, 28, f), E(256, 312, 62, "#e8b46a"), E(205, 238, 17, "#33160e"), E(307, 238, 17, "#33160e"), E(256, 290, 21, "#33160e"), d.arc((224, 295, 288, 350), 20, 160, "#33160e", 9), T(256, 452, "JOUETS", 70, c)
    elif k == 4:
        d.ellipse((90, 300, 210, 392), c), d.ellipse((300, 262, 420, 354), c), d.rectangle((188, 110, 210, 346), c), d.rectangle((398, 72, 420, 308), c), d.polygon([(188, 110), (420, 72), (420, 130), (188, 168)], c), T(256, 446, "MUSIQUE", 60, c)
    elif k == 5:
        for x in (140, 372):
            E(x, 290, 92, None, c, 20), E(x, 290, 16, c)
        d.line([(140, 290), (205, 170), (330, 170), (372, 290)], c, 16), d.line([(205, 170), (262, 290), (330, 170)], c, 16), d.line([(140, 290), (262, 290)], c, 16), d.line([(330, 170), (318, 120), (365, 112)], c, 16), d.line([(178, 146), (232, 146)], c, 20), T(256, 446, "ATELIER", 66, c)
    elif k == 6:
        im.paste("#ff5a3c", (0, 0, N, N)), d.polygon([(60, 512), (200, 60), (330, 60), (190, 512)], "#ffcf4a"), d.rounded_rectangle((170, 100, 342, 330), 24, "#17171c"), E(225, 175, 18, "#59d8e8"), E(287, 175, 18, "#59d8e8"), d.arc((215, 200, 297, 270), 200, 340, "#59d8e8", 10), T(256, 398, "TÉLÉPHONE TRISTE ?", 40, "#17171c"), T(256, 456, "on l'opère, 7 j / 7", 40, "#17171c", "georgiaz")
    elif k == 7:
        im.paste("#eef4f0", (0, 0, N, N)), lettres_test(d, N, 400), d.rectangle((0, 400, N, N), "#0b6f73"), T(256, 456, "lisez-vous encore ?", 46, "#ffffff", "georgiaz")
    elif k == 8:
        im.paste("#1c1b4a", (0, 0, N, N))
        for i in range(3):
            m = Image.new("RGB", (344, 512))
            couverture(ImageDraw.Draw(m), 344, 512, (4, 0, 10)[i])
            im.paste(m.resize((150, 223)), (22 + i * 160, 120))
        T(256, 62, "FESTIVAL DES BULLES", 38, "#ffd21f"), T(256, 410, "dédicaces, 14 h", 52, "#ff8f3f", "georgiaz"), T(256, 466, "entrée libre", 36, "#ffffff", "georgiai")
    elif k == 9:
        im.paste("#8ecbe0", (0, 0, N, N))
        for x, y, e, c in ((150, 200, 1, "#d8322a"), (350, 160, .8, "#ffc42e"), (300, 330, .6, "#5b3a94")):
            d.polygon([(x, y - 90 * e), (x + 70 * e, y), (x, y + 110 * e), (x - 70 * e, y)], c), d.polygon([(x, y - 90 * e), (x + 70 * e, y), (x, y)], "#fff4dc"), d.line(lisse([(x, y + 110 * e), (x + 30, y + 150 * e), (x - 20, y + 190 * e), (x + 20, y + 230 * e)], False), "#20405f", 5)
        T(256, 52, "FÊTE DES CERFS-VOLANTS", 33, "#20405f"), T(256, 472, "sur les toits, dimanche", 40, "#20405f", "georgiaz")
    elif k == 10:
        im.paste("#c8283a", (0, 0, N, N)), E(256, 262, 170, "#f7e6c4"), d.polygon(lisse([(196, 400), (176, 330), (214, 288), (200, 240), (256, 214), (312, 240), (298, 288), (336, 330), (316, 400)], n=6), "#1a1216"), E(256, 318, 24, "#f7e6c4"), d.line([(256, 300), (256, 96)], "#1a1216", 18), d.rectangle((238, 76, 274, 112), "#1a1216"), T(256, 42, "COURS DE GUITARE", 44, "#f7e6c4"), T(256, 470, "les voisins sont prévenus", 38, "#f7e6c4", "georgiaz")
    elif k == 11:
        im.paste("#1d2a26", (0, 0, N, N))
        for i in range(8):
            d.line([(0, 130 + i * 30), (512, 90 + i * 38)], "#2f4a41", 8)
        for x in (150, 365):
            E(x, 320, 72, "#1d2a26", "#8fe3b0", 16), E(x, 320, 14, "#8fe3b0")
        d.polygon(lisse([(130, 290), (180, 215), (290, 200), (400, 220), (420, 250), (330, 262), (290, 330), (210, 330)], n=5), "#ffb52e"), T(256, 66, "NUIT DU GUIDON", 52, "#8fe3b0"), T(256, 460, "départ 22 h, casque exigé", 38, "#f4efe2", "georgiaz")


# ---------------------------------------------------------------- in Blender

def modeler(o):
    # The tools of etals.modeler, of etals_table and of etals_cafe become the names of this module (what it defines itself keeps its name); Q: those of etals_rue.
    import etals_cafe
    import etals_rue
    import etals_table
    for d in (o, vars(etals_table), vars(etals_cafe)):
        globals().update({k: v for k, v in d.items() if not k.startswith("_") and k not in ICI_})
    globals()["Q"] = SimpleNamespace(**etals_rue.OUTILS)
    faites.clear()
    MODULES.update(
        mobiles=dict(mur=[coques, appareils, eclates], comptoir=[etabli_mobile, vitrine_montres], vitrine=[etal_mobiles, etal_robots], plafond=[enseignes_mobiles], vendeur=[reparateur]),
        opticien=dict(mur=[lunetier, tetes, ordonnance], comptoir=[comptoir_optique], vitrine=[etal_tetes, etal_montures], plafond=[pendu_optique], vendeur=[opticienne]),
        bd=dict(mur=[albums, figurines, bacs_bd], comptoir=[comptoir_bd], vitrine=[etal_albums, etal_heros], plafond=[pendu_bd], vendeur=[bouquiniste]),
        jouets=dict(mur=[rayon_jouets, casiers], comptoir=[petit_train, bocaux_jouets], vitrine=[etal_cubes, etal_ours], plafond=[cerfs_volants], vendeur=[marchande]),
        musique=dict(mur=[guitares, lutherie, claviers], comptoir=[comptoir_musique], vitrine=[etal_cuivres, etal_synthe], plafond=[pendu_musique], vendeur=[luthier]),
        atelier=dict(mur=[outillage, roues, velo_mur], comptoir=[etabli_atelier], vitrine=[etal_casques, etal_pneus], plafond=[pendu_atelier], vendeur=[mecanicienne]),
        # (Five older trades, whose pieces are in etals.py and etals_rue.py.)
        composants=dict(mur=[rayon_pieces, panneau_pieces, baie_pieces], comptoir=[etabli_pieces], vitrine=[etal_pieces], plafond=[pendu_pieces]),
        protheses=dict(mur=[rayon_protheses, plan_protheses], comptoir=[comptoir_protheses], vitrine=[etal_protheses], plafond=[pendu_protheses]),
        jeux=dict(mur=[mur_bornes], comptoir=[comptoir_boules], vitrine=[etal_peluches, etal_consoles], plafond=[pendu_pixels]),
        disquaire=dict(mur=[Q.mur_pochettes, Q.mur_son], comptoir=[Q.comptoir_disques], vitrine=[Q.etal_platine, Q.etal_radio], plafond=[Q.pendu_disques]),
        quincaillerie=dict(mur=[Q.panneau_outils, Q.tiroirs_vis, Q.serrurerie], comptoir=[Q.etabli_vis], vitrine=[Q.etal_peinture, Q.etal_machine], plafond=[Q.pendu_outils]))
    return [etals_cafe.pendu(f) for f in (mobiles, opticien, bd, jouets, musique, atelier)]


faites = []
BLANC_, NOIR_, LAITON_, INOX_, VERT_ = (.74, .73, .69), (.028, .029, .033), (.78, .53, .20), (.58, .59, .60), (.03, .22, .12)
VIFS = [(.58, .045, .03), (.68, .36, .02), (.03, .20, .46), (.03, .30, .15), (.34, .08, .40), (.70, .20, .03), (.02, .32, .36), (.66, .22, .28)]
PAL = dict(mobiles=dict(mur=(.030, .075, .095), bois=(.075, .082, .092), accent=(.80, .32, .02), metal=INOX_, lueur=(.25, .80, 1)), opticien=dict(mur=(.70, .70, .67), bois=(.62, .40, .21), accent=(.02, .26, .27), metal=INOX_, lueur=(1, .95, .86)),
           bd=dict(mur=(.075, .060, .20), bois=(.42, .20, .075), accent=(.70, .38, .01), metal=NOIR_, lueur=(1, .74, .42)), jouets=dict(mur=(.035, .17, .20), bois=(.50, .25, .095), accent=(.58, .05, .03), metal=LAITON_, lueur=(1, .76, .46)),
           musique=dict(mur=(.17, .040, .040), bois=(.24, .10, .040), accent=(.72, .36, .05), metal=LAITON_, lueur=(1, .66, .36)), atelier=dict(mur=(.25, .11, .070), bois=(.34, .18, .080), accent=(.64, .20, .02), metal=(.30, .31, .32), lueur=(1, .80, .55)))


# ---- What the six share.

def dessine_():
    if not faites:
        subprocess.run([os.environ["ETALS_PYTHON"], "-W", "ignore", os.path.abspath(__file__), tmp], check=True)
        faites.append(1)


def feuille_(k, x, y, z, w, h, brille=0.0, tilt=0.0, turn=0.0, penche=0.0, ep=.004):
    """One of the sixty-four pictures; x: its left, z: its foot."""
    dessine_()
    me = boite(w, ep, h, "mat", 0)
    me.materials[0] = papier(brille, "loisirs.png")
    a = objet(me, (x + w / 2, y, z), BLANC, k)
    a.rotation_euler = (tilt, penche, turn)
    return a


def affiche_(k, x, y, z, w, h=None, c=NOIR_):
    """The same in its frame."""
    h = h or w
    bloc(x - .016, x + w + .016, y, y + .025, z - .016, z + h + .016, c, "laque", .004), feuille_(k, x, y - .004, z, w, h)


@contextlib.contextmanager
def penche_(x, y, z, a, e=1.0):
    """What is made inside, around the origin, is turned as the hand of a clock by `a`, then set there."""
    ici = bpy.context.scene.collection.objects
    n = len(ici)
    yield
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Scale(e, 4)
    for p in list(ici)[n:]:
        p.matrix_basis = m @ p.matrix_basis


def fond_(x0, c, y=1.42):
    bloc(x0, x0 + 1, y, 1.46, 0, 3.2, c, "mat", 0)


def sol_(c):
    bloc(0, 4, 0, 1.42, -.05, 0, c, "laque", 0)


def tablette_(x0, x1, z, p, y=1.06, y1=1.40, neon=True, mat="bois"):
    bloc(x0, x1, y, y1, z - .026, z, p["bois"], mat, .004)
    if neon:
        bloc(x0 + .03, x1 - .03, y + .02, y + .034, z - .037, z - .027, p["lueur"], "neon", 0)


def tiroirs_(x0, x1, z0, z1, c, nx, nz, y=1.04, metal=INOX_, mat="laque"):
    """A block of drawers against the wall."""
    bloc(x0, x1, y + .02, 1.42, z0, z1, clair(c, .6), mat, .003)
    w, h = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            a, b = x0 + i * w, z0 + j * h
            bloc(a + .005, a + w - .005, y, y + .025, b + .005, b + h - .005, clair(c, 1 + .12 * ((i * 3 + j * 5) % 3 - 1)), mat, .006), tube([(a + w * .34, y - .018, b + h * .66), (a + w * .66, y - .018, b + h * .66)], min(.006, h * .05), metal, "chrome", 8)


def telephone_(x, y, z, k, e=1.0, tilt=0.0, turn=0.0, c=NOIR_, brille=.8):
    """A telephone that stands on its edge, lit."""
    with groupe(x, y, z, tilt=tilt, turn=turn, e=e):
        bloc(-.040, .040, 0, .010, 0, .165, c, "laque", .005), feuille_(k, -.0365, -.0018, .005, .073, .155, brille, ep=.002)


def coque_(x, y, z, c, k=None, e=1.0):
    """A case, its back to us: a picture or a plain colour, the hole of its eyes."""
    with groupe(x, y, z, e=e):
        bloc(-.040, .040, 0, .012, 0, .160, c, "laque", .006)
        if k is not None:
            feuille_(k, -.037, -.0016, .004, .074, .152, ep=.002)
        bloc(-.033, -.003, -.006, 0, .112, .150, NOIR_, "laque", .004)
        for q in (.121, .140):
            objet(boule(.0065, "chrome"), (-.018, -.006, q), INOX_)


def montre_(x, y, z, c, k=32, e=1.0, ronde=True):
    """A watch on its cushion, its face lit."""
    with groupe(x, y, z, e=e):
        bloc(-.013, .013, 0, .012, -.058, .058, c, "mat", .004)
        if ronde:
            rond(0, -.002, 0, [(.026, 0), (.027, .006), (.024, .012), (.001, .012)], INOX_, "chrome", 28, math.pi / 2), plat_(0, -.0145, 0, .0215, (.03, .10, .14))
            for a, l in ((.9, .012), (-.7, .017)):
                tube([(0, -.0155, 0), (l * math.sin(a), -.0155, l * math.cos(a))], .0014, BLANC_, "lampe", 5)
        else:
            bloc(-.023, .023, -.010, 0, -.027, .027, NOIR_, "laque", .006), feuille_(k, -.019, -.012, -.023, .038, .046, .9, ep=.002)


def plat_(x, y, z, R, c, mat="laque", tilt=0.0):
    """A flat disc, its face to the street."""
    return objet(maille([(R * math.cos(TAU * i / 44), 0, R * math.sin(TAU * i / 44)) for i in range(44)], [tuple(range(44))], [mat]), (x, y, z), c, tilt=tilt)


def en_rang(r, x0, x1, faits):
    """Things of several kinds, one after the other from x0 to x1: `faits` = (how wide, what makes it at x)."""
    x = x0
    while True:
        w, f = r.choice(faits)
        if x + w > x1:
            w, f = min(faits, key=lambda q: q[0])
            if x + w > x1:
                return
        f(x + w / 2)
        x += w + r.uniform(.004, .02)


def boite_jouet(r, x, y, z, k=None, h=.20):
    """A box with its picture."""
    k = r.choice(range(16, 24)) if k is None else k
    bloc(x - h * .5, x + h * .5, y + .003, y + .11, z, z + h, VIFS[k % 8], "mat", .002), feuille_(k, x - h * .49, y, z + .004, h * .98, h * .98)


def cube_(x, y, z, a, l, c, turn=0.0):
    """A block of wood, its letter."""
    with groupe(x, y, z, turn=turn):
        bloc(-a / 2, a / 2, -a / 2, a / 2, 0, a, clair((.72, .48, .22), 1), "bois", a * .06), bloc(-a * .40, a * .40, -a / 2 - .002, -a / 2 + .001, a * .10, a * .90, c, "mat", 0), lettres(l, 0, -a / 2 - .004, a * .5, a * .62, BLANC_, "mat", "ariblk", 0, .002)


def toupie_(x, y, z, e=1.0, cs=((.58, .045, .03), (.70, .46, .04), (.03, .20, .46))):
    with groupe(x, y, z, e=e, tilt=.10, turn=.6):
        for (a, b, c, d), q in zip(((.004, .0, .05, .035), (.05, .035, .085, .062), (.085, .062, .088, .080), (.088, .080, .040, .108)), (cs[0], cs[1], cs[2], cs[0])):
            rond(0, 0, 0, [(a, b), (c, d)], q, n=40)
        rond(0, 0, .106, [(.040, 0), (.008, .010), (.007, .060), (.016, .066), (.016, .078), (.001, .082)], INOX_, "chrome", 24)


def rails_(x0, x1, y, z):
    for i in range(int((x1 - x0) / .035)):
        bloc(x0 + i * .035, x0 + i * .035 + .014, y - .045, y + .045, z, z + .006, (.10, .045, .02), "bois", 0)
    for e in (-.030, .030):
        bloc(x0, x1, y + e - .003, y + e + .003, z + .006, z + .013, INOX_, "chrome", 0)


def ballon_(x, y, z, R, c, c2):
    """A balloon one flies in, its gores, its basket."""
    n = 12
    for k in range(n):
        a0, a1 = TAU * k / n, TAU * (k + 1) / n
        f = lambda t: (R * math.sin(math.pi * min(t, .80)) ** .8 * (1 if t < .5 else 1 - .5 * max(t - .5, 0)), R * math.cos(math.pi * t * .86))
        objet(tole(1, 1, lambda s, t: (f(t + .001)[0] * math.cos(a0 + (a1 - a0) * s), f(t + .001)[0] * math.sin(a0 + (a1 - a0) * s), f(t + .001)[1]), "tissu", (5, 24)), (x, y, z), c2 if k % 2 else c)
    for k in range(4):
        a = TAU * k / 4 + .7
        tube([(x + R * .26 * math.cos(a), y + R * .26 * math.sin(a), z - R * .86), (x + R * .15 * math.cos(a), y + R * .15 * math.sin(a), z - R * 1.32)], .0025, NOIR_, "mat", 5)
    rond(x, y, z - R * 1.58, [(R * .15, 0), (R * .19, R * .26), (R * .16, R * .26)], (.40, .20, .07), "bois", 20)


def ampli_guitare(x, y, z, w, h, c=(.05, .05, .055), toile=(.16, .13, .10)):
    """An amplifier for guitars: its cloth, its strip of knobs, its corners."""
    bloc(x - w / 2, x + w / 2, y, y + .24, z, z + h, c, "mat", .012), bloc(x - w / 2 + .025, x + w / 2 - .025, y - .006, y, z + .03, z + h * .72, toile, "tissu", .004), bloc(x - w / 2 + .02, x + w / 2 - .02, y - .010, y, z + h * .78, z + h * .94, LAITON_, "metal", .003)
    for i in range(6):
        rond(x - w * .36 + i * w * .13, y - .010, z + h * .86, [(.011, 0), (.010, .016), (.001, .017)], NOIR_, n=16, tilt=math.pi / 2)
    objet(boule(.008, "neon"), (x + w * .40, y - .014, z + h * .86), (1, .12, .03))
    for a in (-1, 1):
        for b in (0, 1):
            objet(boule(.02, "chrome"), (x + a * (w / 2 - .010), y + .010, z + .012 + b * (h - .024)), INOX_, scale=.9)
    tube(courbe([(x - .07, y + .12, z + h), (x - .05, y + .12, z + h + .03), (x + .05, y + .12, z + h + .03), (x + .07, y + .12, z + h)]), .008, NOIR_, "mat")


def synthe_(x, y, z, L=.80, c=NOIR_, tilt=.75, e=1.0):
    """A keyboard that leans to us: its keys, its knobs, its window."""
    with groupe(x, y, z, tilt=tilt, e=e):
        bloc(-L / 2, L / 2, 0, .27, -.055, 0, c, "laque", .010)
        for s in (-1, 1):
            bloc(s * L / 2 - .014, s * L / 2 + .014, -.004, .275, -.062, .010, (.36, .17, .06), "bois", .006)
        n = int((L - .12) / .0235)
        for i in range(n):
            u = -L / 2 + .085 + i * .0235
            bloc(u, u + .0215, .008, .128, 0, .010, BLANC_, "laque", .002)
            if i % 7 not in (2, 6) and i < n - 1:
                bloc(u + .0155, u + .0295, .056, .128, .010, .020, NOIR_, "laque", .002)
        for i in range(int(L / .055) - 3):
            u = -L / 2 + .05 + i * .055
            if abs(u - .02) < .10:
                continue
            for j in range(2):
                rond(u, .165 + j * .045, 0, [(.013, 0), (.011, .016), (.001, .017)], (INOX_, (.72, .30, .03), (.02, .40, .44))[(i + j) % 3], "laque", 16)
            bloc(u + .020, u + .026, .148, .230, 0, .003, (.10, .10, .11), "mat", 0), bloc(u + .016, u + .030, .160 + .012 * (i * 5 % 5), .172 + .012 * (i * 5 % 5), 0, .010, (1, .16, .05), "lampe", .002)
        bloc(-.075, .095, .150, .228, 0, .004, NOIR_, "laque", .003), bloc(-.066, .086, .158, .220, .004, .006, (.05, .55, .70), "lampe", 0)
        for i in range(12):
            h = .008 + .036 * abs(math.sin(i * .9 + L * 9))
            bloc(-.058 + i * .0115, -.050 + i * .0115, .164, .164 + h, .006, .0075, (.90, .98, 1), "lampe", 0)


def cymbale_(x, y, z, R, tilt=.0, pied=None):
    rond(x, y, z, [(R, 0), (R * .98, .004), (R * .60, .016), (R * .22, .026), (R * .18, .040), (R * .05, .046)], (.86, .58, .18), "metal", 48, tilt)
    if pied:
        tube([(x, y + .01, pied), (x, y + .01, z + .07)], .010, INOX_, "chrome")


def fut_(x, y, z, R, h, c, tilt=0.0, turn=0.0):
    """A drum on its foot: its skin, its hoops, its lugs."""
    with groupe(x, y, z, tilt=tilt, turn=turn):
        rond(0, 0, 0, [(R, 0), (R, h), (.001, h)], c, "laque", 48), rond(0, 0, h - .004, [(R * .985, 0), (R * .985, .008), (.001, .008)], (.76, .74, .68), "mat", 48)
        for q in (0, h):
            tube([(R * 1.03 * math.cos(TAU * i / 40), R * 1.03 * math.sin(TAU * i / 40), q) for i in range(41)], .009, INOX_, "chrome", 8)
        for i in range(8):
            a = TAU * i / 8 + .2
            tube([(R * 1.05 * math.cos(a), R * 1.05 * math.sin(a), 0), (R * 1.05 * math.cos(a), R * 1.05 * math.sin(a), h)], .0045, INOX_, "chrome", 6)


def batterie_(x, y, c=(.50, .03, .025)):
    """A set of drums, seen from the street."""
    with groupe(x, y, .27, tilt=math.pi / 2):
        fut_(0, 0, -.02, .265, .36, c)
    plat_(x, y - .355, .27, .246, (.74, .71, .62), "mat"), plat_(x, y - .361, .27, .150, c, "mat"), feuille_(48, x - .092, y - .366, .178, .184, .184)
    fut_(x - .20, y - .16, .60, .135, .19, c, .22, .18), fut_(x + .16, y - .16, .60, .150, .20, c, .22, -.18), fut_(x + .50, y - .12, .22, .185, .34, c, .06), fut_(x - .50, y - .16, .50, .165, .12, (.62, .62, .62), .10)
    for s in (-1, 1):
        for q in (-.12, .12):
            tube([(x + s * .50, y - .14, .50 if s < 0 else .24), (x + s * .50 + q, y - .14 + abs(q), .01)], .009, INOX_, "chrome")
    cymbale_(x - .52, y - .02, 1.06, .20, .22, 0), cymbale_(x + .56, y - .02, 1.12, .23, .26, 0), cymbale_(x - .74, y - .20, .82, .150, .06, 0), cymbale_(x - .74, y - .20, .86, .150, .06)


def roue_(x, y, z, R=.31, c=INOX_, ep=.014, rayons=20):
    """A wheel of a bicycle, face to us."""
    tube(cercle(x, y, z, R, 0, 360, 56), ep, (.032, .032, .034), "mat", 10), tube(cercle(x, y, z, R - ep * 1.6, 0, 360, 56), ep * .55, c, "chrome", 8), rond(x, y + .02, z, [(.018, 0), (.022, .02), (.012, .04), (.001, .04)], INOX_, "chrome", 20, math.pi / 2)
    for i in range(rayons):
        a = TAU * i / rayons
        tube([(x + .018 * math.cos(a + 1.3 * (-1) ** i), y, z + .018 * math.sin(a + 1.3 * (-1) ** i)), (x + (R - ep) * math.cos(a), y, z + (R - ep) * math.sin(a))], .0016, INOX_, "chrome", 5)


def pneu_(x, y, z, R=.29, e=.055, couche=False):
    """A big tyre, its tread; lying down it is seen from its side."""
    n = 48
    with groupe(x, y, z, tilt=0 if couche else math.pi / 2):
        tube([((R - e) * math.cos(TAU * i / n), (R - e) * math.sin(TAU * i / n), 0) for i in range(n + 1)], e, (.050, .050, .053), "mat", 16)
        for i in range(n):
            a = TAU * i / n
            for s in (-1, 1):
                with groupe(R * math.cos(a) * .995, R * math.sin(a) * .995, s * e * .32, turn=a + .35 * s):
                    bloc(-.006, .005, -.009, .009, -.014, .014, (.022, .022, .024), "mat", 0)


def feu_(x, y, z, R=.07, c=(1, .90, .66)):
    """A headlamp, lit."""
    rond(x, y, z, [(R * .5, -.08), (R, -.02), (R * 1.04, .01), (R * .94, .016), (R * .92, .008), (.001, .008)], INOX_, "chrome", 36, math.pi / 2), plat_(x, y - .012, z, R * .92, (.46, .30, .12), "lampe"), plat_(x, y - .014, z, R * .30, (.85, .62, .30), "lampe"), tube([(x - R * .9, y - .016, z), (x + R * .9, y - .016, z)], .003, INOX_, "chrome", 6)


# ---- Mender of telephones, watches and small robots.

def coques(r, x0, p):
    """Cases by the hundred, on hooks; drawers of spares below."""
    fond_(x0, p["mur"]), bloc(x0 + .01, x0 + .99, 1.385, 1.42, .98, 2.92, clair(p["mur"], 1.7), "laque", .004)
    for i in range(18):
        bloc(x0 + .01, x0 + .99, 1.380, 1.386, 1.05 + i * .105, 1.058 + i * .105, clair(p["mur"], .5), "mat", 0)
    decale, uni = r.randrange(8), r.randrange(3)
    seul = int(x0) % 2  # (On every other wall, one large bill in the middle.)
    if seul:
        affiche_(56, x0 + .27, 1.33, 1.70, .46, .56, p["accent"])
    for j in range(9):
        rang = r.randrange(24, 32)
        for i in range(9):
            if r.random() < .05 or (seul and 1 < i < 7 and 2 < j < 6):
                continue
            k = 24 + (i + j * 3 + decale) % 8 if (j + uni) % 3 else None
            c = VIFS[(j * 3 + i // 3 + decale) % 8] if k is None else [(.60, .10, .05), (.02, .07, .09), (.50, .22, .28), NOIR_, (.03, .14, .30), BLANC_, (.12, .05, .24), (.02, .10, .06)][k - 24]
            coque_(x0 + .082 + i * .1045, 1.355, 1.075 + j * .205, c, k, 1.08), tube([(x0 + .082 + i * .1045, 1.39, 1.262 + j * .205), (x0 + .082 + i * .1045, 1.335, 1.262 + j * .205)], .0025, INOX_, "chrome", 5)
    bloc(x0, x0 + 1, 1.16, 1.42, 2.93, 2.965, p["bois"], "laque", .005), bloc(x0 + .03, x0 + .97, 1.18, 1.20, 2.918, 2.930, p["lueur"], "neon", 0)
    tiroirs_(x0 + .01, x0 + .99, .04, .92, clair(p["bois"], 1.3), 6, 8), bloc(x0, x0 + 1, 1.0, 1.42, .92, .955, p["accent"], "laque", .006)


def appareils(r, x0, p):
    """Shelves: telephones that show their screens, watches, helmets for the ears, small robots."""
    fond_(x0, clair(p["mur"], 1.4))
    for x in (x0, x0 + .975):
        bloc(x, x + .025, 1.03, 1.42, 0, 2.95, p["bois"], "laque", .003)
    niveaux = [.10, .50, .90, 1.24, 1.58, 1.92, 2.26, 2.60]
    sortes = ["cartons", "cartons"] + r.sample(["telephones", "montres", "robots", "casques", "telephones", "tablettes"], 6)
    for z, s in zip(niveaux, sortes):
        tablette_(x0 + .02, x0 + .98, z, p, 1.05, mat="laque")
        if s == "telephones":
            for i in range(7):
                telephone_(x0 + .11 + i * .13, 1.12, z + .018, 32 + (i * 3 + r.randrange(2)) % 8, 1.25, -.12, c=r.choice([NOIR_, BLANC_, p["accent"]])), bloc(x0 + .075 + i * .13, x0 + .145 + i * .13, 1.09, 1.20, z, z + .018, INOX_, "chrome", .003)
        elif s == "montres":
            for i in range(6):
                x = x0 + .13 + i * .148
                rond(x, 1.19, z, [(.045, 0), (.040, .02), (.022, .05), (.022, .14), (.001, .145)], BLANC_, n=24), montre_(x, 1.158, z + .125, VIFS[(i * 3) % 8], 32 + i % 8, 1.55, i % 2 == 0)
        elif s == "robots":
            for i in range(5):
                c = VIFS[(i * 3 + r.randrange(3)) % 8]
                sculpte("robot", x0 + .13 + i * .185, 1.16, z, r.uniform(.72, .90), r.uniform(-.4, .4), c={"corps": c, "pieds": c, "tete": r.choice([BLANC_, INOX_])})
        elif s == "casques":
            for i in range(4):
                Q.casque(x0 + .16 + i * .225, 1.20, z + .02, r.choice([NOIR_, BLANC_, *VIFS]), 1.35)
        elif s == "tablettes":
            for i in range(3):
                x = x0 + .055 + i * .305
                bloc(x, x + .28, 1.16, 1.175, z + .008, z + .215, NOIR_, "laque", .008), ecran_(x + .010, x + .270, 1.152, z + .018, z + .205, ECRANS[(i * 2 + 1) % 5].__name__, ECRANS[(i * 2 + 1) % 5])
        else:
            en_rang(r, x0 + .04, x0 + .96, [(.20, lambda x: (bloc(x - .097, x + .097, 1.10, 1.30, z, z + .24, r.choice([BLANC_, clair(p["accent"], .8), (.06, .14, .18)]), "mat", .004), feuille_(r.choice([32, 35, 37, 56, 57]), x - .075, 1.096, z + .05, .15, .15))), (.15, lambda x: (bloc(x - .073, x + .073, 1.12, 1.30, z, z + .17, r.choice(VIFS), "mat", .004), feuille_(r.randrange(32, 40), x - .035, 1.116, z + .02, .07, .13)))])
    bloc(x0, x0 + 1, 1.03, 1.42, 2.93, 2.965, p["bois"], "laque", .005)


def eclates(r, x0, p):
    """Telephones taken apart, each piece pinned in its frame; the tools of the bench; reels, glasses, batteries."""
    fond_(x0, clair(p["mur"], 1.15))
    for j in range(2):
        z, c = 2.02 + j * .47, (BLANC_, (.035, .040, .050))[(j + int(x0)) % 2]
        bloc(x0 + .05, x0 + .95, 1.36, 1.42, z, z + .43, p["accent"] if j else INOX_, "laque", .008), bloc(x0 + .07, x0 + .93, 1.352, 1.36, z + .02, z + .41, c, "mat", 0)
        # (Its case, its plate, its battery, its board, its glass, its screen, in the order they come out.)
        for i in range(5):
            x, y = x0 + .15 + i * .175, 1.335
            if i == 0:
                coque_(x, y, z + .10, VIFS[(j * 4 + 2) % 8], 24 + (j * 5 + int(x0)) % 8, 1.35)
            elif i == 1:
                bloc(x - .050, x + .050, y, y + .008, z + .10, z + .315, (.42, .43, .45), "metal", .006), bloc(x - .034, x + .034, y - .008, y, z + .125, z + .235, (.05, .05, .055), "laque", .004), bloc(x - .028, x + .028, y - .010, y - .008, z + .17, z + .20, (.72, .52, .05), "mat", 0)
            elif i == 2:
                bloc(x - .046, x + .046, y, y + .006, z + .10, z + .315, (.02, .15, .09), "laque", .004)
                for _ in range(9):
                    u, v = r.uniform(-.034, .020), r.uniform(.12, .28)
                    bloc(x + u, x + u + r.uniform(.010, .024), y - .006, y, z + v, z + v + r.uniform(.010, .03), r.choice([NOIR_, INOX_, (.62, .42, .12)]), "laque", .001)
            elif i == 3:
                for q in range(9):
                    a, b = x - .035 + q % 3 * .035, z + .13 + q // 3 * .07
                    (rond(a, y, b, [(.013, 0), (.013, .008), (.001, .010)], NOIR_, n=16, tilt=math.pi / 2) if q % 2 else bloc(a - .012, a + .012, y - .004, y, b - .010, b + .010, (INOX_, (.62, .42, .12))[q % 4 // 2], "chrome", .002))
            else:
                telephone_(x, y, z + .10, 32 + (j * 3 + int(x0) * 2) % 8, 1.35)
            bloc(x - .03, x + .03, 1.348, 1.352, z + .050, z + .060, clair(c, .4 if c[0] > .3 else 6), "mat", 0)
    # The board of tools.
    Q.perfore(x0 + .02, x0 + .98, 1.02, 1.96, 1.385, clair(p["mur"], 2.4))
    for i in range(12):
        Q.tournevis(x0 + .085 + i * .075, 1.355, 1.90, .13 + .012 * (i * 5 % 4), VIFS[(i // 3 + int(x0)) % 8])
    for i in range(6):
        Q.pince(r, x0 + .10 + i * .16, 1.355, 1.66, .15, VIFS[(i * 3) % 8], i % 2 == 0)
    for i in range(4):
        x, c = x0 + .14 + i * .24, VIFS[(i * 3 + 1) % 8]
        for q in range(4):
            tube(cercle(x, 1.35 - q * .006, 1.36, .058 + .003 * (q % 2), 0, 360, 28), .005, c, "laque", 6)
    for i in range(7):
        x = x0 + .07 + i * .125
        bloc(x, x + .105, 1.34, 1.37, 1.05, 1.21, clair(BLANC_, .9 + .1 * (i % 2)), "mat", .002), bloc(x + .012, x + .093, 1.336, 1.34, 1.07, 1.16, ((.02, .10, .14), (.62, .42, .05), (.03, .03, .035))[i % 3], "laque", .002)
    tablette_(x0, x0 + 1, .96, p, 1.0, mat="laque")
    for j in range(3):
        z = .06 + j * .29
        tablette_(x0 + .02, x0 + .98, z, p, 1.04, mat="laque")
        for i in range(5):
            c = VIFS[(i * 2 + j * 3 + int(x0)) % 8]
            bloc(x0 + .04 + i * .188, x0 + .215 + i * .188, 1.06, 1.36, z, z + .17, c, "laque", .010), bloc(x0 + .075 + i * .188, x0 + .18 + i * .188, 1.054, 1.06, z + .075, z + .13, BLANC_, "mat", .002)
            for _ in range(5):
                a = x0 + r.uniform(.06, .19) + i * .188
                r.choice([lambda: bloc(a - .02, a + .02, 1.10, 1.11, z + .10, z + .215, NOIR_, "laque", .003), lambda: tube(courbe([(a - .03, 1.12, z + .15), (a, 1.09, z + .22), (a + .03, 1.12, z + .15)]), .005, r.choice(VIFS), "laque", 6)])()


def etabli_mobile(r, x0, p):
    """The bench: mat, microscope, iron, telephones opened."""
    bloc(x0, x0 + 1, .46, 1.02, .93, .975, clair(p["bois"], 2.0), "laque", .008), bloc(x0, x0 + 1, .50, 1.0, 0, .93, p["bois"], "laque", .004), bloc(x0, x0 + 1, .452, .460, .945, .955, p["lueur"], "neon", 0)
    s = r.choice((-1, 1))
    # (In the front of it, screens that wait, under glass.)
    bloc(x0 + .05, x0 + .95, .488, .50, .16, .84, (.015, .017, .020), "laque", .010)
    for i in range(6):
        for j in range(3):
            telephone_(x0 + .135 + i * .146, .474, .195 + j * .215, 32 + (i * 3 + j * 5 + int(x0) * 2) % 8, 1.15, c=NOIR_, brille=.7 if (i + j * 2) % 5 else .08)
    m = x0 + .5
    with groupe(m, .52, .978, tilt=.42):
        bloc(-.24, .24, 0, .22, -.006, 0, (.02, .22, .24), "mat", .004)
        for i in range(3):
            x = -.17 + i * .15
            if i == 1:
                bloc(x - .04, x + .04, .03, .20, 0, .010, NOIR_, "laque", .006), bloc(x - .032, x + .010, .045, .15, .010, .016, (.03, .20, .11), "laque", .002), bloc(x + .014, x + .032, .045, .15, .010, .018, (.62, .42, .05), "mat", .002)
                for _ in range(8):
                    bloc(x - .030 + r.uniform(0, .03), x - .022 + r.uniform(0, .03), .05 + r.uniform(0, .08), .06 + r.uniform(0, .08), .016, .021, INOX_, "chrome", 0)
            else:
                bloc(x - .035, x + .035, .03, .17, 0, .008, (.40, .41, .43), "metal", .005), bloc(x - .02, x + .02, .06, .13, .008, .013, NOIR_, "laque", .002)
        for i in range(14):
            objet(boule(.004, "chrome"), (r.uniform(.16, .23), r.uniform(.02, .20), .004), INOX_)
    sculpte("microscope", m + s * .27, .70, .975, 1.15, math.pi if s < 0 else 0)
    bloc(m - s * .36 - .075, m - s * .36 + .075, .60, .74, .975, 1.085, NOIR_, "laque", .008), bloc(m - s * .36 - .055, m - s * .36 + .025, .595, .60, 1.02, 1.065, (1, .30, .05), "lampe", .002), rond(m - s * .36 + .048, .60, 1.04, [(.014, 0), (.012, .014), (.001, .015)], INOX_, "chrome", 18, math.pi / 2)
    x = m - s * .22
    tube([(x + .018 * math.cos(k * .9), .64 + .018 * math.sin(k * .9), .985 + k * .0022) for k in range(50)], .0025, INOX_, "chrome", 6), tube([(x, .64, 1.02), (x + s * .03, .60, 1.17)], .010, p["accent"]), tube(courbe([(x + s * .03, .60, 1.17), (x + s * .02, .62, 1.23), (x - s * .05, .68, 1.12), (m - s * .32, .68, 1.0)]), .004, NOIR_, "mat", 6)


def vitrine_montres(r, x0, p):
    """A case of glass: watches on their cushions, telephones; on it, a tray of straps and a small robot."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .30, p["bois"], "laque", .006), bloc(x0, x0 + 1, .47, 1.02, .93, .965, INOX_, "chrome", .006), bloc(x0, x0 + 1, .96, 1.0, .30, .93, clair(p["mur"], .7), "mat", 0)
    for x in (x0 + .004, x0 + .982):
        bloc(x, x + .014, .48, .50, .30, .93, INOX_, "chrome", .002)
    for j, z in enumerate((.31, .62)):
        bloc(x0 + .02, x0 + .98, .56, .96, z - .012, z, BLANC_, "laque", .003), bloc(x0 + .04, x0 + .96, .58, .59, z + .285, z + .295, (1, .96, .88), "neon", 0)
        for i in range(8):
            if (j + int(x0)) % 2:
                rond(x0 + .085 + i * .118, .70, z, [(.040, 0), (.036, .06), (.030, .11)], (.03, .05, .09), "tissu", 24), montre_(x0 + .085 + i * .118, .655, z + .125, r.choice([NOIR_, (.30, .12, .04), *VIFS]), 32 + i % 8, 1.6, (i + j) % 3 > 0)
            else:
                telephone_(x0 + .085 + i * .118, .68, z + .01, 32 + (i * 5 + j) % 8, 1.25, -.10, c=r.choice([NOIR_, BLANC_, *VIFS[:3]]))
    habille(bloc(x0 + .015, x0 + .985, .484, .490, .30, .93, BLANC_, "laque", 0), cristal())
    c = r.choice(VIFS)
    sculpte("robot", x0 + .20, .72, .965, 1.0, .25, c={"corps": c, "pieds": c})
    bloc(x0 + .40, x0 + .66, .60, .80, .965, .985, NOIR_, "tissu", .004)
    for i in range(6):
        with groupe(x0 + .43 + i * .04, .60, .985, tilt=.5):
            bloc(-.012, .012, 0, .16, 0, .006, VIFS[(i * 3) % 8], "mat", .002)
    telephone_(x0 + .82, .72, .968, 33, 1.5, -.15), feuille_(56, x0 + .72, .90, .965, .2, .2, .5)


def etal_mobiles(r, x0, p):
    """In the window: telephones on steps, watches, a price or two."""
    bloc(x0 + .02, x0 + .98, .10, .56, .44, .50, p["bois"], "laque", .006), bloc(x0 + .02, x0 + .98, .093, .10, .465, .475, p["lueur"], "neon", 0)
    bloc(x0 + .06, x0 + .94, .32, .54, .50, .66, clair(p["bois"], 1.8), "laque", .008)
    s, d = r.randrange(8), r.randrange(2)
    for i in range(5):
        telephone_(x0 + .16 + i * .17, .40, .665, 32 + (i * 3 + s) % 8, 1.55 if i != 2 else 1.9, -.10, c=r.choice([NOIR_, BLANC_, *VIFS]))
    for i in range(6):
        x = x0 + .11 + i * .155
        if (i + d) % 2:
            rond(x, .22, .50, [(.040, 0), (.034, .02), (.024, .05), (.024, .10)], BLANC_, n=24), montre_(x, .19, .585, VIFS[(i + s) % 8], 32 + (i + s) % 8, 1.4, i % 3 > 0)
        else:
            coque_(x, .20, .50, VIFS[(i + s) % 8], 24 + (i * 3 + s) % 8, .95)


def etal_robots(r, x0, p):
    """In the window: small robots made well again, one still open, boxes."""
    bloc(x0 + .02, x0 + .98, .10, .56, .44, .50, p["bois"], "laque", .006), bloc(x0 + .02, x0 + .98, .093, .10, .465, .475, p["accent"], "neon", 0)
    q = r.sample(VIFS, 5)
    for i in range(3):
        x, e = x0 + .20 + i * .30, (1.35, 1.75, 1.2)[(i + int(x0)) % 3]
        sculpte("robot", x, .34, .50, e, (.35, -.1, -.4)[i], c={"corps": q[i], "pieds": q[i], "tete": (BLANC_, INOX_, q[3])[i]})
    for i in range(4):
        x = x0 + .10 + i * .265
        bloc(x - .05, x + .05, .16, .24, .50, .515, INOX_, "chrome", .003), (Q.casque(x, .20, .515, q[i], .95) if (i + int(x0)) % 2 else telephone_(x, .18, .515, 32 + i * 2, 1.05, -.2))


def enseignes_mobiles(r, x0, p, mot=None):
    """Shapes of light: a telephone, a bolt, a watch, waves; cables between."""
    mot = mot or ["ÉCRANS", "BATTERIES", "COQUES", "MONTRES"][int(x0) % 4]
    c, d = r.sample([(1, .10, .30), (.05, .70, 1), (1, .42, .02), (.10, .90, .35)], 2)
    x, z = x0 + r.uniform(.26, .32), 2.84
    if mot in ("ÉCRANS", "COQUES"):
        q = [(-.085, -.15), (.085, -.15), (.095, -.14), (.095, .14), (.085, .15), (-.085, .15), (-.095, .14), (-.095, -.14), (-.085, -.15)]
        tube([(x + u, .20, z + v) for u, v in q], .0075, c, "neon"), tube([(x - .03, .20, z + .12), (x + .03, .20, z + .12)], .006, c, "neon"), tube([(x + u, .20, z + v) for u, v in ((-.05, .06), (.01, .02), (-.02, -.03), (.05, -.08))], .006, d, "neon")
    elif mot == "BATTERIES":
        tube([(x + u, .20, z + v) for u, v in ((.03, .16), (-.06, 0), (.0, 0), (-.03, -.16), (.07, .03), (.01, .03), (.03, .16))], .0080, c, "neon")
    else:
        tube(cercle(x, .20, z, .10, 0, 360, 40), .008, c, "neon"), tube([(x, .20, z + .06), (x, .20, z), (x + .05, .20, z - .02)], .006, d, "neon")
        for s in (-1, 1):
            tube([(x - .045, .20, z + s * .09), (x - .035, .20, z + s * .17), (x + .035, .20, z + s * .17), (x + .045, .20, z + s * .09)], .0065, c, "neon")
    bloc(x0 + .04, x0 + .96, .215, .235, 2.63, 3.05, (.012, .020, .028), "laque", .012), lettres(mot, x0 + .655, .20, 2.86, {6: .135, 7: .118, 9: .092}.get(len(mot), .11), d, "neon", "bahnschrift", 0, .003), tube([(x0 + .42, .20, 2.76), (x0 + .90, .20, 2.76)], .005, c, "neon")
    for u in (.12, .88):
        tube([(x0 + u, .22, 3.05), (x0 + u, .22, 3.2)], .005, INOX_, "chrome", 8)
    a, b = r.uniform(2.95, 3.1), r.uniform(.05, .12)
    tube(courbe([(x0, .24, 3.12), (x0 + .3, .24, 3.12 - b), (x0 + .7, .24, a), (x0 + 1, .24, 3.12)]), .006, NOIR_, "mat", 6)


def reparateur(r, x0, p):
    personne(r, x0 + .5, 1.18, (.10, .13, .16), (.03, .03, .04), tablier=clair(p["accent"], .55), peau=(.42, .25, .16), poil=(.03, .02, .015), barbe=True, lunettes=True, mains=((-.17, -.42, 1.10), (.15, -.42, 1.12, .10)), manches=.55)
    tube([(x0 + .66, .74, 1.14), (x0 + .61, .66, 1.04)], .004, INOX_, "chrome", 6)


def mobiles(r, plan):
    p = PAL["mobiles"]
    if plan == "fond":
        sol_((.03, .04, .05)), coques(r, 0, p), eclates(r, 1, p), appareils(r, 2, p), coques(r, 3, p)
    elif plan == "milieu":
        etabli_mobile(r, .10, p), etabli_mobile(r, 1.10, p), vitrine_montres(r, 2.80, p)
        bloc(2.10, 2.80, .46, 1.02, .93, .975, clair(p["bois"], 2.0), "laque", .008), bloc(2.10, 2.80, .50, 1.0, 0, .93, p["bois"], "laque", .004), bloc(2.10, 2.80, .452, .460, .945, .955, p["lueur"], "neon", 0), affiche_(57, 2.20, .485, .24, .50, .56, p["accent"])
        reparateur(r, 1.12, p)
        # A robot as tall as a child on the bench, its chest open, its wires out.
        c = (.72, .30, .03)
        n = len(bpy.context.scene.collection.objects)
        sculpte("robot", 2.44, .74, .975, 2.75, -.10, c={"corps": c, "pieds": c, "tete": BLANC_, "plaque": (.05, .055, .065)})
        with groupe(2.44, .74, .975, turn=-.10):
            bloc(-.105, .105, -.135, -.122, .335, .500, (.015, .10, .07), "laque", .004)
            for i in range(10):
                bloc(-.09 + i % 5 * .036, -.066 + i % 5 * .036, -.142, -.134, .36 + i // 5 * .07, .40 + i // 5 * .07, (NOIR_, INOX_, (.62, .42, .10))[i % 3], "laque", .002)
            for i in range(6):
                objet(boule(.006, "neon"), (-.08 + i * .032, -.140, .480), ((.1, 1, .3), (1, .2, .05))[i % 2])
            for i in range(6):
                tube(courbe([(-.08 + i * .030, -.14, .34), (-.10 + i * .045, -.22, .28 - .03 * (i % 2)), (-.13 + i * .055, -.24, .12), (-.16 + i * .06, -.20, .01)]), .005, VIFS[i], "laque", 6)
        lueur(1.3, -.1, 1.45, (.9, .97, 1), 5, .12), lueur(2.5, -.2, 1.5, (1, .92, .82), 5, .12)
        with groupe(.28, .62, .975):
            sculpte("robot", 0, 0, 0, .7, .4, c={"corps": VIFS[6], "pieds": VIFS[6]})
    else:
        etal_mobiles(r, .02, p), etal_robots(r, 2.98, p), T_vitrine(8, 1.2)
        for x0, m in ((0, "ÉCRANS"), (.98, "BATTERIES"), (2.0, "MONTRES"), (2.96, "COQUES")):
            enseignes_mobiles(r, x0, p, m)


# ---- Optician.

def monture_(r, x, y, z, e=1.25, turn=0.0, tilt=0.0, sorte=None, c=None):
    s = sorte or r.choice(["ronde", "papillon", "ronde", "papillon", "visiere"])
    c = c or r.choice([NOIR_, (.26, .09, .025), (.50, .03, .05), (.03, .16, .34), LAITON_, (.60, .60, .60), (.02, .24, .20), (.62, .28, .33), (.42, .18, .04)])
    v = r.choice([(.55, .72, .74), (.08, .07, .07), (.45, .20, .05), (.10, .22, .20), (.05, .12, .30)])
    sculpte("lunettes_" + s, x, y, z, e, turn, tilt, c={"monture": c, "verres": v} if s != "visiere" else {"monture": r.choice([BLANC_, NOIR_, INOX_]), "trait": r.choice([(.05, .75, 1), (1, .15, .35), (1, .45, .03)])})


def tete_(r, x, y, z, e=1.0, c=BLANC_, turn=0.0, sorte=None):
    """A head and what it wears."""
    sculpte("tete", x, y, z, e, turn, c={"tete": c})
    with groupe(x, y, z, e=e, turn=turn):
        monture_(r, 0, -.098, .262, 1.12, sorte=sorte)


def lunetier(r, x0, p):
    """The wall of frames, lit from behind."""
    fond_(x0, p["mur"]), bloc(x0 + .05, x0 + .95, 1.39, 1.41, .98, 2.92, (.66, .66, .62), "lampe", 0)
    for x in (x0, x0 + .95):
        bloc(x, x + .05, 1.20, 1.42, .92, 2.98, p["bois"], "bois", .004)
    n = 9
    for j in range(n):
        z = 1.0 + j * .212
        bloc(x0 + .05, x0 + .95, 1.21, 1.39, z - .012, z, (.60, .74, .74), "laque", .002)
        s, c = r.choice(["ronde", "papillon", None, None]), r.choice([None, None, NOIR_, LAITON_])
        for i in range(5):
            if r.random() > .05:
                monture_(r, x0 + .15 + i * .175, 1.245, z + .046, 1.16, r.uniform(-.08, .08), sorte=s, c=c)
    bloc(x0, x0 + 1, 1.18, 1.42, 2.94, 2.985, p["bois"], "bois", .005)
    tiroirs_(x0 + .01, x0 + .99, .10, .88, (.70, .70, .67), 2, 5, metal=LAITON_), bloc(x0, x0 + 1, 1.0, 1.42, .88, .92, p["bois"], "bois", .006), bloc(x0, x0 + 1, 1.08, 1.42, 0, .10, clair(p["accent"], .6), "laque", 0)


def tetes(r, x0, p):
    """Heads in their niches, each on its own colour."""
    fond_(x0, p["mur"])
    c = r.sample([p["accent"], (.62, .20, .10), (.68, .42, .10), (.10, .16, .32), (.40, .10, .20), (.16, .30, .18)], 6)
    for j in range(3):
        for i in range(2):
            x, z = x0 + .03 + i * .48, 1.02 + j * .64
            bloc(x, x + .46, 1.38, 1.41, z, z + .60, c[j * 2 + i], "mat", 0)
            for a in ((x - .02, x, z - .02, z + .62), (x + .46, x + .48, z - .02, z + .62), (x, x + .46, z - .02, z), (x, x + .46, z + .60, z + .62)):
                bloc(a[0], a[1], 1.08, 1.42, a[2], a[3], BLANC_, "laque", .002)
            bloc(x + .02, x + .44, 1.10, 1.115, z + .586, z + .598, p["lueur"], "neon", 0)
            tete_(r, x + .23, 1.24, z + .02, 1.18, (BLANC_, NOIR_, (.46, .32, .19), (.30, .13, .05))[(i + j * 3) % 4], r.uniform(-.45, .45))
    tiroirs_(x0 + .01, x0 + .99, .10, .90, p["bois"], 1, 3, metal=INOX_, mat="bois"), bloc(x0, x0 + 1, 1.0, 1.42, .90, .94, BLANC_, "laque", .006), bloc(x0, x0 + 1, 1.08, 1.42, 0, .10, clair(p["accent"], .6), "laque", 0)


def ordonnance(r, x0, p):
    """The chart of letters, lit; a mirror, an eye explained, bottles."""
    fond_(x0, clair(p["accent"], 1.5))
    bloc(x0 + .10, x0 + .90, 1.36, 1.42, 1.90, 2.90, BLANC_, "laque", .012), feuille_(40, x0 + .13, 1.352, 1.93, .74, .94, .8)
    k = r.choice([41, 42])
    affiche_(k, x0 + .08, 1.39, 1.36, .40, .40, BLANC_), rond(x0 + .73, 1.40, 1.56, [(.19, 0), (.195, .012), (.18, .020), (.175, .012), (.001, .012)], LAITON_, "chrome", 48, math.pi / 2), plat_(x0 + .73, 1.384, 1.56, .172, (.40, .50, .52))
    tablette_(x0 + .02, x0 + .98, 1.24, dict(p, bois=p["bois"]), 1.12)
    en_rang(r, x0 + .05, x0 + .95, [(.07, lambda x: (rond(x, 1.22, 1.24, [(.028, 0), (.029, .01), (.029, .10), (.012, .115), (.012, .14), (.001, .14)], r.choice([(.55, .74, .78), BLANC_, (.05, .30, .34)]), n=22), bloc(x - .022, x + .022, 1.188, 1.192, 1.27, 1.33, BLANC_, "mat", 0))), (.13, lambda x: bloc(x - .06, x + .06, 1.18, 1.26, 1.24, 1.285, r.choice(VIFS), "laque", .018)), (.10, lambda x: (bloc(x - .046, x + .046, 1.20, 1.28, 1.24, 1.36, BLANC_, "mat", .003), bloc(x - .046, x + .046, 1.198, 1.2, 1.27, 1.30, p["accent"], "mat", 0)))])
    tiroirs_(x0 + .01, x0 + .99, .10, .92, (.70, .70, .67), 3, 4), bloc(x0, x0 + 1, 1.0, 1.42, .92, .96, p["bois"], "bois", .006), bloc(x0, x0 + 1, 1.08, 1.42, 0, .10, clair(p["accent"], .6), "laque", 0)
    sculpte("microscope", x0 + .25, 1.18, .96, .72, math.pi)
    for i in range(4):
        monture_(r, x0 + .50 + i * .13, 1.10 + .03 * (i % 2), .99, .9, .2)


def miroir_pied(x, y, z, R=.10, c=LAITON_):
    rond(x, y, z, [(.06, 0), (.055, .010), (.010, .018), (.008, .11)], c, "chrome", 28), rond(x, y, z + .10 + R, [(R, 0), (R * 1.04, .010), (R * .95, .016), (.001, .012)], c, "chrome", 44, math.pi / 2 - .12), plat_(x, y - .019, z + .10 + R + .002, R * .92, (.36, .46, .48), tilt=-.12)


def comptoir_optique(r, x0, p):
    """White and oak; a drawer of glass where frames lie; a mirror, a tray, a case or two."""
    bloc(x0, x0 + 1, .52, 1.0, .08, .72, BLANC_, "laque", .008), bloc(x0, x0 + 1, .56, 1.0, 0, .08, clair(p["accent"], .6)), bloc(x0, x0 + 1, .48, 1.02, .93, .965, p["bois"], "bois", .008), bloc(x0, x0 + 1, .94, 1.0, .72, .93, BLANC_, "laque", 0)
    for i in range(12):
        bloc(x0 + .03 + i * .080, x0 + .085 + i * .080, .508, .522, .12, .68, p["bois"], "bois", .006)
    with groupe(x0 + .5, .54, .725, tilt=.45):
        bloc(-.48, .48, 0, .36, -.01, 0, p["accent"], "tissu", .003)
        for i in range(5):
            for j in range(2):
                with groupe(-.38 + i * .19, .05 + j * .15, .030, tilt=-math.pi / 2 + .5):
                    monture_(r, 0, 0, 0, 1.05)
    bloc(x0 + .03, x0 + .97, .53, .54, .915, .925, (1, .96, .88), "neon", 0), habille(bloc(x0 + .004, x0 + .996, .500, .506, .72, .93, BLANC_, "laque", 0), cristal())
    s = r.choice((0, 1))
    miroir_pied(x0 + (.20 if s else .80), .72, .965), bloc(x0 + .36, x0 + .64, .60, .80, .965, .980, (.10, .045, .02), "tissu", .004)
    for i in range(3):
        monture_(r, x0 + .42 + i * .085, .64 + .05 * i, 1.005, .95, .3)
    for i in range(3):
        bloc(x0 + (.72 if s else .10) + .006 * i, x0 + (.90 if s else .28) + .006 * i, .66, .74, .965 + i * .042, 1.003 + i * .042, VIFS[(i * 3 + int(x0)) % 8], "laque", .016)


def etal_tetes(r, x0, p):
    """In the window: heads on plinths of three heights."""
    bloc(x0 + .02, x0 + .98, .10, .56, .44, .50, BLANC_, "laque", .008), bloc(x0 + .02, x0 + .98, .093, .10, .46, .47, LAITON_, "chrome", .002)
    h = r.sample((.04, .16, .24), 3)
    c = r.sample([BLANC_, NOIR_, (.46, .32, .19), (.30, .13, .05), p["accent"]], 3)
    for i in range(3):
        x = x0 + .19 + i * .31
        rond(x, .34, .50, [(.125, 0), (.125, h[i] - .004), (.120, h[i]), (.001, h[i])], (p["accent"], p["bois"], (.68, .42, .10))[i], "laque", 44), tete_(r, x, .32, .50 + h[i], 1.18, c[i], (.35, 0, -.35)[i], (None, "visiere", "papillon")[(i + int(x0)) % 3])
    for i in range(3):
        monture_(r, x0 + .20 + i * .30, .16, .535, 1.1, .1)


def etal_montures(r, x0, p):
    """In the window: steps of oak, frames, a big pair that is only a sign."""
    bloc(x0 + .02, x0 + .98, .10, .56, .44, .50, BLANC_, "laque", .008), bloc(x0 + .02, x0 + .98, .093, .10, .46, .47, LAITON_, "chrome", .002)
    for j in range(3):
        bloc(x0 + .06 + j * .04, x0 + .94 - j * .04, .22 + j * .11, .54, .50 + j * .115, .615 + j * .115 if j < 2 else .75, (p["bois"], BLANC_, p["bois"])[j], ("bois", "laque", "bois")[j], .006)
        for i in range(4 - j % 2):
            monture_(r, x0 + .22 + i * .19 + .09 * (j % 2), .165 + j * .11, .53 + j * .115 + (.01 if j else 0), 1.16, r.uniform(-.2, .2))
    c = r.choice([p["accent"], (.55, .05, .05), (.05, .05, .055)])
    sculpte("lunettes_ronde", x0 + .5, .46, .955, 5.2, 0, c={"monture": c, "verres": (.40, .70, .72)}), bloc(x0 + .44, x0 + .56, .44, .52, .75, .80, NOIR_, "laque", .006)


def pendu_optique(r, x0, p, k=None):
    """A globe or two, and a frame in light."""
    k = r.randrange(3) if k is None else k
    if k == 0:
        c, x, z = (.03, .85, .75), x0 + .5, 2.82
        for s in (-1, 1):
            tube(cercle(x + s * .20, .20, z, .145, 0, 360, 44), .0095, c, "neon"), tube([(x + s * .345, .20, z + .03), (x + s * .42, .20, z + .06)], .0085, c, "neon"), tube(cercle(x + s * .20, .20, z, .10, 110, 165, 14), .006, (1, .95, .85), "neon")
        tube(cercle(x, .20, z + .01, .055, 20, 160, 14), .0095, c, "neon")
        for u in (-.20, .20):
            tube([(x + u, .20, z + .15), (x + u, .20, 3.2)], .0025, INOX_, "chrome", 5)
    else:
        for i, u in enumerate((.22, .52, .80)):
            z = 2.62 + .20 * ((i + k) % 2) + r.uniform(-.03, .03)
            globe(x0 + u, .34, z, (.11, .085, .075)[(i + k) % 3], (.62, .50, .33))


def opticienne(r, x0, p):
    personne(r, x0 + .5, 1.20, (.34, .52, .52), (.08, .09, .12), veste=(.74, .74, .71), long=.52, chignon=True, longs=True, lunettes=True, poil=(.22, .08, .03), peau=(.38, .21, .13), mains=((-.24, -.30, 1.16), (.20, -.34, 1.26, .10)), manches=.9)
    monture_(r, x0 + .70, .80, 1.30, 1.25, .2, sorte="papillon", c=(.55, .04, .06))


def opticien(r, plan):
    p = PAL["opticien"]
    if plan == "fond":
        sol_((.42, .30, .18)), lunetier(r, 0, p), tetes(r, 1, p), lunetier(r, 2, p), ordonnance(r, 3, p)
        for x0 in (0, 1, 2):
            bloc(x0, x0 + 1, 1.36, 1.42, 3.0, 3.2, p["accent"], "laque", 0)
    elif plan == "milieu":
        comptoir_optique(r, .04, p), comptoir_optique(r, 1.04, p), opticienne(r, .56, p)
        # Where one is examined: the chair, the column, the arm that brings the two turrets of lenses.
        x, c = 3.02, (.03, .20, .22)
        rond(x, .62, 0, [(.27, 0), (.26, .02), (.07, .05), (.055, .07), (.055, .40)], INOX_, "chrome", 44), coussin(x, .60, .50, .56, .52, .15, c, "cuir", .30), coussin(x, .86, .90, .54, .14, .72, c, "cuir", .28, -.10), coussin(x, .90, 1.36, .30, .12, .20, c, "cuir", .40)
        for s in (-1, 1):
            coussin(x + s * .30, .58, .70, .09, .42, .07, c, "cuir", .35), tube([(x + s * .30, .66, .46), (x + s * .30, .66, .68)], .016, INOX_, "chrome")
        bloc(x - .20, x + .20, .20, .40, .13, .16, INOX_, "chrome", .008), tube([(x, .30, .16), (x, .50, .40)], .022, INOX_, "chrome")
        rond(3.72, .82, 0, [(.20, 0), (.19, .03), (.06, .05), (.045, .07), (.045, 1.80), (.001, 1.81)], BLANC_, "laque", 36), bloc(3.60, 3.84, .56, .94, .74, .80, BLANC_, "laque", .012), bloc(3.62, 3.82, .55, .56, .75, .79, (.05, .75, .85), "lampe", .002)
        tube([(3.72, .76, 1.70), (3.36, .52, 1.74), (x, .44, 1.74)], .022, BLANC_, "laque", 16), tube([(x, .44, 1.76), (x, .44, 1.62)], .014, INOX_, "chrome"), sculpte("refracteur", x, .44, 1.24, 1.30)
        tube(courbe([(3.72, .80, 1.78), (3.62, .72, 1.93), (3.46, .60, 1.93)]), .010, INOX_, "chrome"), rond(3.44, .58, 1.86, [(.075, 0), (.07, .02), (.03, .06), (.015, .08)], c, n=32), rond(3.44, .58, 1.856, [(.062, 0), (.062, .004)], (1, .92, .76), "lampe", 28)
        with groupe(3.72, .60, .80, tilt=.45):
            bloc(-.10, .10, 0, .15, 0, .010, NOIR_, "laque", .005), feuille_(41, -.09, 0, .011, .18, .13, .7, -math.pi / 2)
        # A low table for those who wait.
        rond(2.36, .30, .40, [(.20, 0), (.20, .025), (.001, .025)], p["bois"], "bois", 44), tube([(2.36, .30, 0), (2.36, .30, .40)], .018, INOX_, "chrome"), rond(2.36, .30, 0, [(.13, 0), (.12, .012), (.02, .02)], INOX_, "chrome", 32), sculpte("tete", 2.36, .32, .425, 1.0, .3, c={"tete": (.46, .32, .19)})
        for x_ in (.5, 1.5, 2.9, 3.4):
            lueur(x_, -.2, 1.5, (1, .96, .90), 4, .15)
        for x_ in (.3, .8, 1.3, 1.8):
            lueur(x_, .56, .88, (1, .95, .88), .4, .03)
    else:
        etal_tetes(r, .02, p), etal_montures(r, 2.98, p), T_vitrine(9, 1.2)
        pendu_optique(r, 0, p, 1), pendu_optique(r, 1.5, p, 0)


# ---- Comics and figures.

def album_(k, x, y, z, h=.29, tilt=0.0, penche=0.0):
    """x: its middle."""
    feuille_(k % 16, x - h * .336, y, z, h * .672, h, .10, tilt, 0, penche, .010)


def dos_(r, x0, x1, y, z, h):
    """Backs of albums, one against the other."""
    x = x0
    while x < x1 - .02:
        if r.random() < .06:
            x += .012
            continue
        n, c, g, a = r.randint(2, 9), r.choice(VIFS + [NOIR_, BLANC_, (.62, .50, .30)]), r.uniform(.010, .022), h * r.uniform(.84, .98)
        for i in range(n):
            if x + g > x1:
                return
            bloc(x, x + g * .94, y + r.uniform(0, .008), y + .18, z, z + a, clair(c, r.uniform(.85, 1.15)), "mat", .001), bloc(x + g * .2, x + g * .74, y - .003, y, z + a * .40, z + a * .86, clair(c, 2.6) if max(c) < .3 else (.05, .05, .06), "mat", 0), bloc(x + g * .1, x + g * .84, y - .003, y, z + a * .08, z + a * .16, BLANC_, "mat", 0)
            x += g


def albums(r, x0, p):
    """Albums, faces to us, on narrow ledges; rows of backs under them."""
    fond_(x0, p["mur"])
    ks = r.sample(range(16), 16)
    for x in (x0, x0 + .975):
        bloc(x, x + .025, 1.12, 1.42, 0, 2.93, p["bois"], "bois", .003)
    for j in range(5):
        z = 1.02 + j * .375
        bloc(x0 + .02, x0 + .98, 1.30, 1.42, z - .02, z, p["bois"], "bois", .003), bloc(x0 + .02, x0 + .98, 1.295, 1.305, z - .02, z + .018, p["bois"], "bois", .002)
        for i in range(4):
            album_(ks[(j * 4 + i + j // 4 * 5) % 16], x0 + .145 + i * .236, 1.335, z + .003, .325, -.10, r.gauss(0, .008))
            if r.random() < .28:
                plat_(x0 + .215 + i * .236, 1.30, z + .06, .028, p["accent"], "mat")
    bloc(x0, x0 + 1, 1.10, 1.42, 2.90, 2.94, p["bois"], "bois", .005), bloc(x0 + .03, x0 + .97, 1.12, 1.135, 2.888, 2.899, p["lueur"], "neon", 0)
    bloc(x0, x0 + 1, 1.02, 1.42, .96, .99, p["bois"], "bois", .005)
    for j in range(3):
        z = .06 + j * .31
        bloc(x0 + .02, x0 + .98, 1.05, 1.42, z - .02, z, p["bois"], "bois", .003), dos_(r, x0 + .03, x0 + .97, 1.08, z, .27)


def figurines(r, x0, p):
    """Figures behind glass: robots, ships, rockets, helmets, each row under its light."""
    fond_(x0, clair(p["mur"], .6)), bloc(x0, x0 + 1, 1.05, 1.42, 0, .08, NOIR_)
    for x in (x0, x0 + .97):
        bloc(x, x + .03, 1.03, 1.42, 0, 2.94, p["accent"], "laque", .004)
    n = 7
    rangs = r.sample(["robot", "vaisseau", "fusee", "melange", "casque", "robot", "melange", "vaisseau"], n)
    for j in range(n + 1):
        z = .08 + j * .408
        bloc(x0 + .02, x0 + .98, 1.05, 1.42, z - .022, z, NOIR_, "laque", .003)
        if j == n:
            break
        bloc(x0 + .05, x0 + .95, 1.07, 1.082, z + .370, z + .382, p["lueur"], "neon", 0)
        s, m = rangs[j], 4 if rangs[j] in ("casque", "vaisseau") else 5
        w = .94 / m
        for i in range(m):
            q, x = ("robot", "fusee", "vaisseau")[(i + j) % 3] if s == "melange" else s, x0 + .03 + w * (i + .5)
            c, d, h = r.choice(VIFS), r.choice(VIFS + [BLANC_, NOIR_, LAITON_]), r.choice((0, 0, .035))
            if h:
                bloc(x - .075, x + .075, 1.12, 1.28, z, z + h, clair(p["accent"], .5), "laque", .003)
            if q == "robot":
                sculpte("robot", x, 1.21, z + h, r.uniform(.85, 1.08), r.uniform(-.5, .5), c={"corps": c, "pieds": c, "tete": d})
            elif q == "fusee":
                sculpte("fusee", x, 1.21, z + h, r.uniform(.72, .90), r.uniform(-.5, .5), c={"nez": c, "bandes": c, "ailes": c, "corps": d if max(d) > .2 else BLANC_})
            elif q == "vaisseau":
                sculpte("vaisseau", x, 1.20, z + h + .02, 1.0, r.choice((-.75, .75, .9)), .30, c={"ailes": c, "coque": d if max(d) > .2 else BLANC_, "bouts": r.choice(VIFS)})
            else:
                sculpte("casque_moto", x, 1.22, z + h - .02, .80, r.uniform(-.6, .6), c={"coque": c, "bande": d, "visiere": (.70, .40, .05)})
    bloc(x0, x0 + 1, 1.03, 1.42, 2.93, 3.2, clair(p["accent"], .9), "laque", .004)
    for i in range(12):
        plat_(x0 + .06 + i * .08, 1.026, 3.065 + .045 * (-1) ** i, .026, NOIR_, "mat")


def bacs_bd(r, x0, p):
    """Bills on the wall, comics in bins below, a few open at the good page."""
    fond_(x0, p["mur"])
    lames(x0, x0 + 1, 0, 1.10, .125, p["bois"], r, 1.42)
    k = r.sample(range(16), 9)
    affiche_(k[0], x0 + .06, 1.39, 1.98, .56, .83, p["accent"]), affiche_(k[1], x0 + .70, 1.39, 2.42, .25, .37), affiche_(k[2], x0 + .70, 1.39, 1.98, .25, .37, BLANC_)
    bloc(x0 + .02, x0 + .98, 1.20, 1.42, 1.50, 1.525, p["bois"], "bois", .003)
    for i in range(5):
        album_(k[3 + i], x0 + .12 + i * .19, 1.30, 1.527, .26, -.14)
    for j, z in enumerate((.30, .82)):
        bloc(x0 + .02, x0 + .98, .98 + j * .10, 1.0 + j * .10, z - .10, z + .12, p["accent"] if j else (.03, .20, .46), "laque", .006), bloc(x0 + .02, x0 + .98, .98 + j * .10, 1.40, z - .11, z - .09, p["bois"], "bois", .003)
        for i in range(4):
            for q in range(6):
                album_(r.randrange(16), x0 + .145 + i * .236 + r.uniform(-.006, .006), 1.03 + j * .10 + q * .045, z - .08 + q * .022, .30, -.16, r.gauss(0, .015))
    bloc(x0 + .02, x0 + .98, 1.02, 1.42, 0, .19, clair(p["bois"], .6), "bois", .004)


def comptoir_bd(r, x0, p):
    """A counter faced with pages, piles on it, a till, a hero."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .92, clair(p["mur"], 1.2), "laque", .004), bloc(x0, x0 + 1, .46, 1.02, .92, .96, p["bois"], "bois", .008), bloc(x0, x0 + 1, .49, .50, 0, .07, NOIR_)
    d = r.randrange(16)
    for i in range(4):
        for j in range(2):
            k = 60 + (i + j * 2 + d) % 4 if (i + j + d) % 3 else (d + i * 5 + j * 3) % 16
            feuille_(k, x0 + .02 + i * .243, .488, .09 + j * .41, .232, .395, 0, penche=0)
    bloc(x0, x0 + 1, .478, .490, .485, .500, p["accent"], "laque", .002)
    for q, n in ((.17, r.randint(5, 9)), (.84, r.randint(3, 7))):
        for i in range(n):
            bloc(x0 + q - .10 + r.uniform(-.008, .008), x0 + q + .10 + r.uniform(-.008, .008), .58, .84, .96 + i * .016, .975 + i * .016, r.choice(VIFS + [BLANC_]), "mat", .001)
        album_((d + int(q * 9)) % 16, x0 + q, .74, .965 + n * .016, .27, -.18)
    c = r.choice(VIFS)
    r.choice([lambda: sculpte("vaisseau", x0 + .50, .70, .96, 1.1, .8, c={"ailes": c}), lambda: sculpte("fusee", x0 + .50, .70, .96, .95, .2, c={"ailes": c, "nez": c, "bandes": c})])()


def etal_albums(r, x0, p):
    """In the window: a bin, easels, what has just come out."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .008), bloc(x0 + .10, x0 + .90, .40, .56, .50, .74, p["accent"], "laque", .006)
    k = r.sample(range(16), 8)
    for i in range(3):
        album_(k[i], x0 + .24 + i * .26, .46, .742, .36, -.12)
    for i in range(4):
        album_(k[3 + i], x0 + .15 + i * .235, .22, .502, .27, -.22)
    feuille_(58, x0 + .72, .125, .50, .11, .08)


def etal_heros(r, x0, p):
    """In the window: the great rocket or the great robot among small ones."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .008)
    c, d, k = *r.sample(VIFS, 2), r.sample(range(16), 3)
    g = r.random() < .5
    x = x0 + (.30 if g else .70)
    rond(x, .36, .50, [(.18, 0), (.18, .05), (.17, .055), (.001, .055)], NOIR_, n=44)
    (sculpte("fusee", x, .36, .555, 1.85, .2, c={"ailes": c, "nez": c, "bandes": c}) if r.random() < .5 else sculpte("robot", x, .36, .555, 2.0, -.2, c={"corps": c, "pieds": c}))
    s = 1 if g else -1
    for i in range(3):
        u = x + s * (.27 + i * .155)
        r.choice([lambda: sculpte("robot", u, .24, .50, .85, .3, c={"corps": d, "pieds": d}), lambda: sculpte("vaisseau", u, .26, .50, .75, .8, .1, c={"ailes": d})])()
    album_(k[0], x + s * .34, .47, .50, .42, -.08), album_(k[1], x + s * .57, .50, .50, .34, -.08) if 0 < x + s * .57 - x0 < .9 else None


def pendu_bd(r, x0, p, mot=None):
    """A cry in its star, a ship on its threads."""
    mot = mot or ["BOUM !", "ZAP !", "VLAN !", "HOP !", "CRAC !"][(int(x0) * 2 + r.randrange(2)) % 5]
    c = {"BOUM !": (.62, .04, .03), "ZAP !": (.03, .18, .46), "VLAN !": (.68, .26, .02), "HOP !": (.03, .28, .15)}.get(mot, (.34, .06, .36))
    x, z, n = x0 + .34, 2.82, 15
    q = [(x + (.27 if i % 2 else .185) * r.uniform(.92, 1.08) * math.cos(TAU * i / (2 * n)), z + (.205 if i % 2 else .135) * r.uniform(.92, 1.08) * math.sin(TAU * i / (2 * n))) for i in range(2 * n)]
    prisme(q, .200, .215, (.72, .60, .06), "mat", 0), prisme([(x + (a - x) * .86, z + (b - z) * .86) for a, b in q], .188, .198, c, "mat", 0), lettres(mot, x, .182, z, .145, (.95, .92, .80), "lampe", "impact", 0, .004)
    sculpte("vaisseau", x0 + .78, .26, 2.62 + r.uniform(0, .12), 1.25, r.choice((-.8, .8)), .45, c={"ailes": r.choice(VIFS), "socle": NOIR_})
    for a, b in ((x - .12, 2.98), (x + .12, 2.98), (x0 + .74, 2.84), (x0 + .84, 2.84)):
        tube([(a, .24, b), (a, .24, 3.2)], .0018, NOIR_, "mat", 5)


def bouquiniste(r, x0, p):
    personne(r, x0 + .5, 1.18, (.70, .42, .03), (.05, .07, .14), veste=(.10, .16, .30), long=.80, peau=(.60, .40, .29), poil=(.42, .12, .03), barbe=True, lunettes=True, mains=((-.18, -.34, 1.24), (.18, -.34, 1.24)), manches=.75)
    for s, k in ((-1, 5), (1, 9)):
        feuille_(k, x0 + .5 + (0 if s > 0 else -.13), .80, 1.20, .13, .20, .1, -.1)


def bd(r, plan):
    p = PAL["bd"]
    if plan == "fond":
        sol_((.16, .08, .035)), albums(r, 0, p), figurines(r, 3, p)
        # The great wall between: a giant of tin over the town, a bench of bins under it.
        fond_(1, p["mur"]), fond_(2, p["mur"]), dessine_(), grande("fresque_bd.png", 1.03, 2.97, 1.40, 1.36, 2.89, .10)
        cadre(1.0, 3.0, 1.33, 2.92, 1.41, NOIR_, .035, "laque"), bloc(1.0, 3.0, 1.38, 1.42, 2.92, 3.2, p["accent"], "laque", 0)
        for x in (1.5, 2.5):
            tube(courbe([(x, 1.38, 3.05), (x, 1.18, 3.12), (x, 1.06, 3.05)]), .010, NOIR_, "metal"), rond(x, 1.05, 2.98, [(.075, 0), (.070, .02), (.03, .06), (.018, .08)], NOIR_, n=32)
        for x0 in (1, 2):
            tiroirs_(x0 + .01, x0 + .99, .04, .56, (VIFS[2], VIFS[0])[x0 - 1], 3, 2), bloc(x0, x0 + 1, 1.0, 1.42, .56, .60, p["bois"], "bois", .005), dos_(r, x0 + .03, x0 + .97, 1.12, .60, .29), bloc(x0, x0 + 1, 1.06, 1.42, .92, .95, p["bois"], "bois", .004)
            for i in range(5):
                album_(r.randrange(16), x0 + .12 + i * .19, 1.24, .952, .27, -.14, r.gauss(0, .02))
    elif plan == "milieu":
        comptoir_bd(r, .06, p), bouquiniste(r, .10, p)
        # The corner where one reads: a rug, a red armchair, a reader; the rocket taller than they.
        rond(2.35, .52, .0, [(.62, 0), (.62, .012), (.001, .012)], (.60, .28, .03), "tissu", 60)
        for q, c in ((.50, (.03, .03, .16)), (.38, (.66, .46, .02)), (.26, (.55, .03, .02))):
            rond(2.35, .52, .004, [(q, 0), (q, .012), (.001, .012)], c, "tissu", 56)
        club(2.12, .76, (.52, .035, .025), .12, .86)
        assis(r, 2.12, .66, .48, (.05, .30, .28), (.06, .08, .15), .12, chignon=True, longs=True, poil=(.03, .018, .012), peau=(.33, .18, .11), mains=((-.13, -.36, .86), (.13, -.36, .86)), manches=.8, col="capuche", chaussures=(.62, .10, .04))
        feuille_(10, 2.02, .26, .82, .125, .20, .1, -.15, .12), feuille_(4, 2.145, .275, .82, .125, .20, .1, -.15, .12)
        rond(3.14, .66, 0, [(.33, 0), (.33, .07), (.32, .08), (.001, .08)], NOIR_, n=52), sculpte("fusee", 3.14, .66, .08, 4.6, .15, c={"ailes": (.56, .04, .025), "corps": (.72, .68, .56)}), lueur(3.14, .20, .20, (1, .5, .1), 1.2, .05)
        for i in range(7):
            bloc(2.62 + .01 * (i % 2), 2.86 - .012 * (i % 3), .18, .36, i * .022, .021 + i * .022, VIFS[(i * 3) % 8], "mat", .002)
        album_(12, 2.74, .28, .156, .28, -.25)
        sculpte("robot", 3.70, .44, 0, 2.0, -.35, c={"corps": VIFS[6], "pieds": VIFS[6], "tete": (.70, .42, .04)}), sculpte("robot", 3.52, .24, 0, 1.0, .2, c={"corps": VIFS[5], "pieds": VIFS[5]})
        lueur(.6, -.3, 1.5, p["lueur"], 6, .15), lueur(2.1, -.4, 1.4, p["lueur"], 8, .15), lueur(3.3, -.3, 1.5, p["lueur"], 6, .15)
    else:
        etal_albums(r, .02, p), etal_heros(r, 2.98, p), T_vitrine(9, 1.2)
        pendu_bd(r, .02, p, "ZAP !"), pendu_bd(r, 2.94, p, "VLAN !")
        # (Before the wall of the giant: small lamps only.)
        for x, z in ((1.30, 2.86), (1.76, 3.0), (2.22, 2.84), (2.68, 3.0)):
            suspendue(x, .34, z, ((.60, .28, .02), (.50, .03, .02), (.03, .16, .40), (.03, .24, .13))[int(x * 2) % 4], .10)


# ---- Toys.

def rayon_jouets(r, x0, p):
    """Shelves in an arch of colour: bears, boxes, rockets, blocks, tops."""
    c = VIFS[(int(x0) * 3 + r.randrange(2)) % 8]
    fond_(x0, p["mur"]), bloc(x0 + .04, x0 + .96, 1.40, 1.42, .06, 2.84, clair(c, .75), "mat", 0)
    for x in (x0 + .01, x0 + .95):
        bloc(x, x + .04, 1.02, 1.42, 0, 2.62, p["bois"], "bois", .006)
    prisme([(x0, 2.60), (x0 + 1, 2.60)] + [(q[0], q[2]) for q in cercle(x0 + .5, 0, 2.60, .5, 0, 180, 28, .34)] , 1.00, 1.42, p["bois"], "bois", .010)
    prisme([(x0 + .06, 2.60), (x0 + .94, 2.60)] + [(q[0], q[2]) for q in cercle(x0 + .5, 0, 2.60, .44, 0, 180, 28, .27)], .994, 1.0, clair(c, .9), "laque", 0)
    for i in range(7):
        a = math.pi * (i + .5) / 7
        objet(boule(.016, "neon"), (x0 + .5 + .47 * math.cos(a), .995, 2.60 + .305 * math.sin(a)), p["lueur"])
    boite_jouet(r, x0 + .5, .982, 2.622, 16 + (int(x0) * 3 + r.randrange(3)) % 8, h=.19)
    zs = [.06, .42, .80, 1.16, 1.52, 1.88, 2.24]
    faits = lambda z: [(.17, lambda x: peluche(r, x, 1.20, z, r.uniform(.88, 1.02))), (.19, lambda x: sculpte("fusee", x, 1.20, z, .72, .3, c=(lambda q: {"ailes": q, "nez": q, "bandes": q})(r.choice(VIFS)))), (.17, lambda x: sculpte("robot", x, 1.20, z, .86, r.uniform(-.4, .4), c=(lambda q: {"corps": q, "pieds": q})(r.choice(VIFS)))), (.22, lambda x: boite_jouet(r, x, 1.12, z, h=.215)),
                       (.19, lambda x: toupie_(x, 1.18, z, 1.0, r.sample(VIFS, 3))), (.20, lambda x: [cube_(x - .05 + .10 * i if i < 2 else x, 1.16, z + (.092 if i == 2 else 0), .09, r.choice("ABCDEFGHKLMOPRSTUVZ"), r.choice(VIFS), r.uniform(-.3, .3)) for i in range(3)]), (.26, lambda x: sculpte("loco", x, 1.16, z, .95, 0, c={"chaudiere": (q := r.choice(VIFS)), "cabine": q})), (.24, lambda x: sculpte("cheval", x - .01, 1.18, z - .045, .72, 0, c={"selle": r.choice(VIFS), "tapis": r.choice(VIFS)})), (.15, lambda x: Q.boul(x, 1.18, z + .070, .070, r.choice(VIFS)))]
    for j, z in enumerate(zs):
        tablette_(x0 + .05, x0 + .95, z, p, 1.04), en_rang(r, x0 + .07, x0 + .93, r.sample(faits(z), 4))


def casiers(r, x0, p):
    """Pigeon-holes, each of its colour, each its toy; great boxes on top."""
    fond_(x0, clair(p["mur"], 1.3))
    d = r.randrange(8)
    for j in range(6):
        for i in range(3):
            x, z, c = x0 + .015 + i * .325, .06 + j * .372, VIFS[(i * 3 + j * 2 + d) % 8]
            bloc(x, x + .32, 1.38, 1.41, z, z + .36, clair(c, .8), "mat", 0)
            for a in ((x, x + .014, z, z + .36), (x + .306, x + .32, z, z + .36), (x, x + .32, z, z + .014), (x, x + .32, z + .346, z + .36)):
                bloc(a[0], a[1], 1.05, 1.40, a[2], a[3], BLANC_, "laque", .003)
            m, z = x + .16, z + .015
            q = r.choice([a for a in VIFS if a != c])
            lueur(m, 1.0, z + .28, (1, .88, .7), .22, .02)
            f = (i * 5 + j * 7 + d) % 9
            if f == 0:
                peluche(r, m, 1.22, z, 1.12)
            elif f == 1:
                sculpte("cheval", m, 1.20, z - .055, .84, 0, c={"selle": q})
            elif f == 2:
                sculpte("robot", m - .06, 1.2, z, .95, .3, c={"corps": q, "pieds": q}), sculpte("robot", m + .085, 1.15, z, .62, -.3, c={"corps": c, "pieds": c})
            elif f == 3:
                boite_jouet(r, m, 1.18, z, h=.27)
            elif f == 4:
                for a, b, e in ((-.075, 0, .10), (.045, 0, .10), (-.02, .10, .10), (-.01, .20, .085)):
                    cube_(m + a, 1.18, z + b, e, r.choice("ABCDEFGHKLMOPRSTUVZ"), r.choice(VIFS), r.uniform(-.25, .25))
            elif f == 5:
                sculpte("fusee", m, 1.2, z, .84, .4, c={"ailes": q, "nez": q, "bandes": q})
            elif f == 6:
                toupie_(m - .05, 1.2, z, 1.05, (q, BLANC_, c)), Q.boul(m + .095, 1.12, z + .045, .045, q)
            elif f == 7:
                ballon_(m, 1.2, z + .215, .10, q, BLANC_)
            else:
                sculpte("loco", m, 1.18, z, .98, 0, c={"chaudiere": q, "cabine": q})
    bloc(x0, x0 + 1, 1.03, 1.42, 2.30, 2.335, p["bois"], "bois", .006)
    k = r.sample(range(16, 24), 3)
    for i, h in enumerate(r.sample((.30, .24, .27), 3)):
        x = x0 + .17 + i * .33
        peluche(r, x, 1.20, 2.335, 1.4) if (i + int(x0)) % 3 == 0 else boite_jouet(r, x, 1.12, 2.335, k[i], h)


def sapin_(x, y, z, e=1.0):
    for i in range(3):
        rond(x, y, z + (.02 + i * .030) * e, [((.040 - .010 * i) * e, 0), (.001, .050 * e)], (.02, .16, .07), "mat", 14)
    rond(x, y, z, [(.006 * e, 0), (.006 * e, .03 * e)], (.14, .06, .025), "bois", 8)


def petit_train(r, x0, p):
    """A stretch of the counter where the train runs: rails, a hill and its tunnel, firs, houses that are lit."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .90, clair(p["mur"], 1.4), "laque", .004), bloc(x0, x0 + 1, .44, 1.02, .90, .945, p["bois"], "bois", .008), bloc(x0, x0 + 1, .49, .50, 0, .07, p["bois"], "bois")
    d = r.randrange(8)
    for i in range(4):
        x = x0 + .03 + i * .245
        bloc(x, x + .205, .490, .50, .13, .82, VIFS[(i * 3 + d) % 8], "laque", .008)
        with penche_(x + .1025, .486, .475, math.pi / 4):
            bloc(-.062, .062, 0, .006, -.062, .062, BLANC_, "laque", .004), bloc(-.040, .040, -.004, .002, -.040, .040, VIFS[(i * 3 + d + 4) % 8], "laque", .003)
    bloc(x0, x0 + 1, .48, .98, .945, .952, (.06, .20, .05), "mat", 0), rails_(x0, x0 + 1, .60, .952)
    s = r.random() < .5
    # (Behind the rails, so as to hide nothing: hills, firs, a village.)
    for i in range(3):
        a = r.uniform(.12, .20)
        Q.boul(x0 + .18 + i * .31, .86, .952, (a * 1.2, .10, a * .8), (.05, .17 + .03 * i, .05), "mat")
    for i in range(7):
        sapin_(x0 + .06 + i * .142 + r.uniform(-.02, .02), r.uniform(.70, .76), .952, r.uniform(.7, 1.2))
    for i in range(3):
        x, c = x0 + (.12 if s else .48) + i * .165, r.choice([BLANC_, (.60, .36, .14), (.52, .16, .08)])
        bloc(x - .045, x + .045, .71, .78, .952, 1.030, c, "mat", .002), prisme([(x - .055, 1.028), (x + .055, 1.028), (x, 1.082)], .70, .79, r.choice([(.40, .07, .03), (.08, .10, .16)]), "mat", 0)
        for a in (-.022, .012):
            bloc(x + a, x + a + .014, .707, .711, .985, 1.005, (1, .66, .25), "lampe", 0)
    c = r.choice(VIFS)
    if s:
        sculpte("loco", x0 + .24, .60, .963, 1.05, 0, c={"chaudiere": c, "cabine": c})
        for i in range(2):
            sculpte("wagon", x0 + .50 + i * .235, .60, .963, 1.05, 0, c={"caisse": VIFS[(d + i * 3) % 8]})
    else:
        for i in range(4):
            sculpte("wagon", x0 + .12 + i * .235, .60, .963, 1.05, 0, c={"caisse": VIFS[(d + i * 2) % 8]})


def bocaux_jouets(r, x0, p):
    """Marbles, tops and small soldiers of tin in jars; the till of old brass; a drum of ribbons."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .90, p["accent"], "laque", .004), bloc(x0, x0 + 1, .44, 1.02, .90, .945, p["bois"], "bois", .008), bloc(x0, x0 + 1, .49, .50, 0, .07, p["bois"], "bois")
    for i, k in enumerate(r.sample(range(16, 24), 3)):
        affiche_(k, x0 + .045 + i * .32, .488, .28, .27, .40, p["bois"])
    for i in range(4):
        x, R, h = x0 + .12 + i * .15, .058, .20
        for _ in range(46):
            a, q = r.uniform(0, TAU), r.uniform(.2, 1) ** .5 * R * .72
            objet(boule(.013, "laque"), (x + q * math.cos(a), .66 + q * math.sin(a), .96 + r.uniform(0, h * .72)), VIFS[(i * 2 + r.randrange(3)) % 8])
        habille(rond(x, .66, .945, [(R * .9, 0), (R, .01), (R, h), (R * .8, h + .015)], BLANC, n=36), cristal()), rond(x, .66, .945 + h + .012, [(R * .84, 0), (R * .86, .02), (.012, .028), (.014, .045), (.001, .052)], p["metal"], "chrome", 30)
    bloc(x0 + .68, x0 + .94, .60, .84, .945, 1.06, p["metal"], "metal", .012), bloc(x0 + .72, x0 + .90, .68, .84, 1.06, 1.20, p["metal"], "metal", .03), bloc(x0 + .74, x0 + .88, .674, .68, 1.12, 1.175, (1, .90, .65), "lampe", 0)
    for i in range(10):
        rond(x0 + .715 + i % 5 * .048, .60 + .025 * (i // 5), 1.055 - .045 * (1 - i // 5), [(.013, 0), (.011, .012), (.001, .013)], (BLANC_, NOIR_)[i % 3 == 0], n=14, tilt=.9)


def etal_cubes(r, x0, p):
    """In the window: a tower of blocks, a top, a rocket, a ball."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .092, .10, .455, .465, p["metal"], "chrome", .002)
    m = r.choice(["JOUER", "RÊVER", "ZINZIN", "HOPLA"])
    for i, l in enumerate(m):
        cube_(x0 + .5 + (i - (len(m) - 1) / 2) * .158, .22, .50, .14, l, VIFS[(i * 3 + len(m)) % 8], r.uniform(-.12, .12))
    s, c = r.choice((-1, 1)), r.choice(VIFS)
    sculpte("fusee", x0 + .5 + s * .26, .44, .50, 1.55, .3, c={"ailes": c, "nez": c, "bandes": c}), toupie_(x0 + .5, .42, .64, 1.5, r.sample(VIFS, 3)), bloc(x0 + .40, x0 + .60, .34, .52, .50, .64, r.choice(VIFS), "laque", .008), Q.boul(x0 + .5 - s * .30, .44, .63, .13, r.choice(VIFS))
    for q in range(3):
        tube([(x0 + .5 - s * .30 + .132 * math.cos(TAU * i / 32) * math.cos(q * 1.05), .44 + .132 * math.sin(TAU * i / 32), .63 + .132 * math.cos(TAU * i / 32) * math.sin(q * 1.05)) for i in range(33)], .005, BLANC_, "mat", 6)


def etal_ours(r, x0, p):
    """In the window: a rocking horse, bears about it."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .008), bloc(x0 + .02, x0 + .98, .092, .10, .455, .465, p["metal"], "chrome", .002)
    x, c = x0 + .52, r.choice(VIFS)
    q = r.choice([BLANC_, (.36, .16, .06), (.10, .07, .06)])
    sculpte("cheval", x, .36, .56, 1.75, 0, c={"selle": c, "tapis": r.choice(VIFS), "corps": q, "oreilles": q})
    for y in (.29, .43):
        tube([(x + .40 * math.sin(a), y, 1.10 - .59 * math.cos(a) + .03) for a in [(-.62 + 1.24 * i / 24) for i in range(25)]], .017, c, "laque", 12)
    for s in (-1, 1):
        tube([(x + s * .20, .29, .555), (x + s * .20, .43, .555)], .012, p["bois"], "bois")
    for u, e in ((.10, 1.05), (.90, .95), (.50, .72)):
        peluche(r, x0 + u, .20, .50, e)


def cerfs_volants(r, x0, p, k=None):
    """What flies: a kite and its tail, a balloon, a biplane made of kites."""
    k = r.randrange(3) if k is None else k
    a, b, c = r.sample(VIFS, 3)
    def cerf(x, z, e, t):
        with penche_(x, .24, z, t, e):
            for q, f in (([(0, .20), (0, .04), (-.15, .04)], a), ([(0, .20), (.15, .04), (0, .04)], b), ([(-.15, .04), (0, .04), (0, -.24)], c), ([(0, .04), (.15, .04), (0, -.24)], BLANC_)):
                q = q if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) > 0 else q[::-1]
                prisme(q, 0, .004, f, "tissu", 0)
            tube([(-.15, -.004, .04), (.15, -.004, .04)], .004, (.45, .24, .09), "bois", 6), tube([(0, -.004, .20), (0, -.004, -.24)], .004, (.45, .24, .09), "bois", 6)
            t_ = courbe([(0, 0, -.24), (.05, 0, -.30), (-.03, 0, -.36), (.04, 0, -.43)])
            tube(t_, .003, NOIR_, "mat", 5)
            for i in (6, 14, 22):
                prisme([(t_[i].x - .03, t_[i].z - .014), (t_[i].x, t_[i].z), (t_[i].x - .03, t_[i].z + .014)], -.004, 0, (a, b, c)[i // 8], "tissu", 0), prisme([(t_[i].x + .03, t_[i].z + .014), (t_[i].x, t_[i].z), (t_[i].x + .03, t_[i].z - .014)], -.004, 0, (a, b, c)[i // 8], "tissu", 0)
        tube([(x, .25, z + .1), (x, .25, 3.2)], .0016, NOIR_, "mat", 5)
    if k == 0:
        cerf(x0 + .27, 2.86, .98, -.25), cerf(x0 + .73, 2.80, .82, .3)
    elif k == 1:
        ballon_(x0 + .30, .26, 2.88, .165, a, b), tube([(x0 + .30, .26, 3.03), (x0 + .30, .26, 3.2)], .0016, NOIR_, "mat", 5), cerf(x0 + .74, 2.84, .86, .22)
    else:
        ballon_(x0 + .24, .26, 2.78, .12, a, BLANC_), ballon_(x0 + .70, .28, 2.90, .15, b, c)
        for x, z in ((x0 + .24, 2.89), (x0 + .70, 3.04)):
            tube([(x, .26, z), (x, .26, 3.2)], .0016, NOIR_, "mat", 5)


def marchande(r, x0, p):
    personne(r, x0 + .5, 1.20, (.66, .52, .30), (.10, .05, .04), tablier=clair(p["accent"], .9), chignon=True, longs=True, coiffe=None, poil=(.36, .34, .32), peau=(.56, .35, .25), lunettes=True, mains=((-.20, -.32, 1.20), (.20, -.32, 1.20)), manches=.55)
    peluche(r, x0 + .5, .84, 1.15, 1.15, (.52, .28, .10), "ours")


def manege_(r, x, y, z, e=1.0):
    """A roundabout small enough for a counter: its roof in slices, its lamps, its horses on their poles."""
    with groupe(x, y, z, e=e):
        rond(0, 0, 0, [(.44, 0), (.44, .06), (.42, .075), (.001, .075)], (.50, .035, .03), n=64), rond(0, 0, .060, [(.452, 0), (.452, .010), (.44, .012)], LAITON_, "chrome", 64)
        for i in range(24):
            a = TAU * i / 24
            objet(boule(.010, "neon"), (.445 * math.cos(a), .445 * math.sin(a), .032), (1, .70, .32))
        rond(0, 0, .075, [(.10, 0), (.085, .02), (.085, .62), (.13, .66)], (.70, .60, .40), n=40)
        for i in range(8):
            a = TAU * (i + .5) / 8
            with groupe(.088 * math.cos(a), .088 * math.sin(a), .16, turn=a + math.pi / 2):
                bloc(-.028, .028, -.004, .002, 0, .42, (.55, .66, .70), "lampe", .004)
        n = 16
        for i in range(n):
            a0, a1, c = TAU * i / n, TAU * (i + 1) / n, ((.56, .04, .03), (.74, .68, .54))[i % 2]
            f = lambda R, h, a: (R * math.cos(a), R * math.sin(a), h)
            objet(tole(1, 1, lambda s, t: f(.47 * (1 - t) + .02, .76 + .24 * t ** 1.5, a0 + (a1 - a0) * s), "tissu", (6, 14)), (0, 0, 0), c)
            objet(tole(1, 1, lambda s, t: f(.49, .76 - (.075 + .030 * math.sin(math.pi * s)) * (1 - t), a0 + (a1 - a0) * s), "laque", (10, 3)), (0, 0, 0), ((.03, .22, .26), (.70, .44, .08))[i % 2])
            objet(boule(.011, "neon"), f(.497, .766, a0), (1, .70, .32)), rond(*f(.494, .712, (a0 + a1) / 2), [(.014, 0), (.001, .014)], LAITON_, "chrome", 14, math.pi / 2)
        rond(0, 0, .985, [(.03, 0), (.045, .02), (.03, .045), (.008, .06), (.006, .13), (.001, .135)], LAITON_, "chrome", 28), prisme([(.004, 1.05), (.10, 1.075), (.004, 1.115)], -.003, .003, (.03, .22, .46), "tissu", 0)
        robes = [BLANC_, (.36, .15, .05), (.10, .07, .06), (.62, .42, .22), (.40, .40, .42), BLANC_, (.36, .15, .05), (.62, .42, .22)]
        for i in range(8):
            a = TAU * (i + .25) / 8
            u, v, h = .32 * math.cos(a), .32 * math.sin(a), .085 + .05 * math.sin(i * 2.2)
            tube([(u, v, .07), (u, v, .77)], .0075, LAITON_, "chrome", 10)
            # (Before, they gallop to the left; behind, to the right.)
            sculpte("cheval", u, v, h, .80, (0 if v < 0 else math.pi) - (math.cos(a) * .45 if v < 0 else -math.cos(a) * .45), c={"corps": robes[i], "oreilles": robes[i], "selle": VIFS[i], "tapis": VIFS[(i + 3) % 8], "criniere": (.70, .42, .08) if robes[i][0] > .3 else BLANC_, "queue": (.70, .42, .08) if robes[i][0] > .3 else BLANC_})


def jouets(r, plan):
    p = PAL["jouets"]
    if plan == "fond":
        sol_((.22, .10, .045)), rayon_jouets(r, 0, p), casiers(r, 1, p), rayon_jouets(r, 2, p), casiers(r, 3, p)
    elif plan == "milieu":
        petit_train(r, .02, p), petit_train(r, 1.02, p), bocaux_jouets(r, 2.98, p), marchande(r, .34, p)
        # The roundabout on its drum.
        rond(2.49, .62, 0, [(.42, 0), (.42, .03), (.36, .05), (.36, .50), (.44, .53), (.44, .56), (.001, .56)], (.03, .20, .24), n=56)
        for i in range(12):
            a = TAU * i / 12
            tube([(2.49 + .365 * math.cos(a), .62 + .365 * math.sin(a), .06), (2.49 + .365 * math.cos(a), .62 + .365 * math.sin(a), .50)], .012, (.74, .60, .30), "laque", 10)
        manege_(r, 2.49, .62, .56, 1.08), lueur(2.49, .0, 1.25, (1, .80, .5), 3, .05)
        lueur(.7, -.3, 1.5, p["lueur"], 6, .15), lueur(2.2, -.4, 1.6, p["lueur"], 6, .15), lueur(3.5, -.3, 1.5, p["lueur"], 5, .15)
    else:
        etal_ours(r, .02, p), etal_cubes(r, 2.98, p), T_vitrine(9, 1.2)
        for x0, k in ((0, 0), (1.0, 1), (2.0, 2), (3.0, 0)):
            cerfs_volants(r, x0, p, k)


# ---- Music.

def guitare_(r, x, y, z, e=.92, sorte=None, c=None):
    """One guitar, upright, its foot at z; it hangs from its head."""
    s = sorte or r.choice(["guitare_e", "guitare_e", "guitare_v", "guitare_a"])
    c = c or r.choice([(.50, .03, .02), (.62, .30, .03), (.03, .22, .30), (.70, .66, .54), (.03, .03, .035), (.30, .07, .16), (.05, .24, .13), (.60, .16, .03)])
    if s == "guitare_a":
        t = r.choice([(.62, .34, .11), (.40, .15, .04), (.70, .46, .20), (.10, .045, .025)])
        sculpte(s, x, y, z, e, c={"table": t, "eclisse": clair(t, .45)})
    else:
        sculpte(s, x, y, z, e, c={"corps": c, "plaque": r.choice([BLANC_, NOIR_, (.26, .08, .03)])})
    h = z + e * .80
    bloc(x - .035, x + .035, y + .02, 1.42, h + .035, h + .065, NOIR_, "laque", .004)
    for s in (-1, 1):
        tube([(x + s * .034, y + .04, h + .05), (x + s * .034, y - .045, h + .05), (x + s * .030, y - .055, h + .065)], .0055, NOIR_, "mat", 8)


def guitares(r, x0, p):
    """Two rows of guitars on slats of wood, amplifiers at their feet."""
    fond_(x0, p["mur"]), lames(x0, x0 + 1, 1.0, 2.98, .0833, p["bois"], r, 1.42)
    s = r.sample(["guitare_e", "guitare_v", "guitare_a", "guitare_e", "guitare_a", "guitare_e"], 6)
    c = r.sample([(.50, .03, .02), (.62, .30, .03), (.03, .22, .30), (.70, .66, .54), (.03, .03, .035), (.30, .07, .16), (.05, .24, .13), (.60, .16, .03)], 6)
    for j in range(2):
        for i in range(3):
            q = j * 3 + i
            guitare_(r, x0 + .175 + i * .325, 1.34, 1.03 + j * .97 + (.03 if i == 1 else 0), .94 if s[q] != "guitare_a" else .92, s[q], c[q])
    bloc(x0 + .05, x0 + .95, 1.16, 1.20, 2.985, 3.01, p["metal"], "chrome", .004), bloc(x0 + .07, x0 + .93, 1.165, 1.195, 2.976, 2.986, p["lueur"], "neon", 0)
    k = int(x0) % 2
    ampli_guitare(x0 + (.30 if k else .70), 1.08, 0, .56, .58, r.choice([NOIR_, (.36, .17, .06), (.05, .14, .16)]), r.choice([(.16, .13, .10), (.36, .26, .13), (.10, .02, .02)])), ampli_guitare(x0 + (.80 if k else .20), 1.10, 0, .36, .42, r.choice([(.44, .10, .03), (.55, .50, .38)]), (.10, .08, .06)), ampli_guitare(x0 + (.30 if k else .70), 1.10, .60, .42, .30, NOIR_, (.20, .16, .11))
    bloc(x0 + (.66 if k else .06), x0 + (.94 if k else .34), 1.12, 1.34, .45, .60, NOIR_, "laque", .01), objet(boule(.008, "neon"), (x0 + (.70 if k else .10), 1.115, .56), (.1, 1, .3))


def lutherie(r, x0, p):
    """The corner of the maker: violins, a sax and a trumpet, moulds, gouges, sheets of music."""
    fond_(x0, clair(p["mur"], 1.25))
    bloc(x0 + .02, x0 + .98, 1.33, 1.35, 2.74, 2.78, p["metal"], "chrome", .004)
    t = [(.40, .11, .022), (.24, .055, .018), (.55, .22, .04), (.14, .04, .02)]
    r.shuffle(t)
    for i in range(4):
        sculpte("violon", x0 + .14 + i * .24, 1.34, 2.18 + .03 * (i % 2), 1.0, c={"corps": t[i], "manche": t[i]}), tube([(x0 + .14 + i * .24, 1.33, 2.745), (x0 + .14 + i * .24, 1.33, 2.70)], .004, NOIR_, "mat", 6)
    for i in range(3):
        x = x0 + .26 + i * .24
        tube([(x, 1.35, 2.08), (x, 1.35, 2.74)], .0045, (.26, .09, .03), "bois", 8), tube([(x - .012, 1.35, 2.12), (x - .010, 1.35, 2.70)], .002, BLANC_, "mat", 5), bloc(x - .016, x + .004, 1.342, 1.358, 2.08, 2.12, NOIR_, "laque", .003)
    tablette_(x0 + .02, x0 + .98, 2.06, p, 1.16)
    k = r.random() < .5
    # Brass on its hooks.
    sculpte("saxo", x0 + (.22 if k else .78), 1.28, 1.34, 1.02), sculpte("trompette", x0 + (.68 if k else .32), 1.28, 1.86, .92), sculpte("trompette", x0 + (.68 if k else .32), 1.28, 1.64, .92, c={"laiton": (.62, .62, .62)})
    for i in range(3):
        # (Tambourines, their small cymbals.)
        x = x0 + (.46 if k else .10) + i * .19
        Q.disque(x, 1.30, 1.355, .085, .045, r.choice(VIFS), "laque", 40), plat_(x, 1.252, 1.355, .074, (.70, .64, .50), "mat")
        for q in range(6):
            a = TAU * q / 6
            bloc(x + .080 * math.cos(a) - .008, x + .080 * math.cos(a) + .008, 1.248, 1.256, 1.355 + .080 * math.sin(a) - .008, 1.355 + .080 * math.sin(a) + .008, LAITON_, "chrome", .002)
    tablette_(x0 + .02, x0 + .98, 1.24, p, 1.10)
    for i in range(9):
        x, h = x0 + .08 + i * .105, r.uniform(.05, .08)
        rond(x, 1.20, 1.0, [(.008, 0), (.013, .02), (.010, .08), (.006, .085)], r.choice([(.46, .22, .08), (.30, .10, .04)]), "bois", 14), tube([(x, 1.20, 1.085), (x, 1.20, 1.085 + h)], .0045, INOX_, "chrome", 8)
    bloc(x0 + .02, x0 + .98, 1.14, 1.27, 1.0, 1.035, p["bois"], "bois", .004), bloc(x0, x0 + 1, 1.0, 1.42, .95, 1.0, p["bois"], "bois", .006)
    for j in range(2):
        z = .06 + j * .45
        tablette_(x0 + .02, x0 + .98, z, p, 1.04)
        if j:
            dos_(r, x0 + .04, x0 + .52, 1.10, z, .30)
            for i in range(3):
                feuille_(55, x0 + .57 + i * .135, 1.12 + .01 * i, z, .20 if i == 2 else .13, .30, 0, -.08)
        else:
            for i in range(3):
                bloc(x0 + .05 + i * .31, x0 + .34 + i * .31, 1.08, 1.36, z, z + .32, ((.05, .035, .03), (.22, .06, .03), (.05, .07, .10))[i], "mat", .02), bloc(x0 + .16 + i * .31, x0 + .23 + i * .31, 1.07, 1.08, z + .20, z + .23, LAITON_, "chrome", .003), tube(courbe([(x0 + .15 + i * .31, 1.07, z + .17), (x0 + .17 + i * .31, 1.05, z + .14), (x0 + .22 + i * .31, 1.05, z + .14), (x0 + .24 + i * .31, 1.07, z + .17)]), .007, NOIR_, "mat")


def claviers(r, x0, p):
    """Keyboards one over the other, pedals in rows, headphones, a loudspeaker or two."""
    fond_(x0, clair(p["mur"], .7)), bloc(x0 + .03, x0 + .97, 1.39, 1.42, .1, 2.95, (.045, .040, .045), "tissu", 0)
    for x in (x0 + .03, x0 + .95):
        bloc(x, x + .02, 1.12, 1.42, 0, 2.96, p["metal"], "chrome", .003)
    c = r.sample([NOIR_, (.62, .58, .48), (.44, .07, .03), (.03, .16, .22), (.60, .30, .04)], 4)
    for j in range(4):
        synthe_(x0 + .5, 1.10, 1.10 + j * .36, .84, c[j], .95)
        for u in (.12, .88):
            tube([(x0 + u, 1.40, 1.05 + j * .36), (x0 + u, 1.10, 1.05 + j * .36)], .009, p["metal"], "chrome")
    tablette_(x0 + .02, x0 + .98, 2.56, p, 1.12)
    for i in range(2):
        Q.enceinte(x0 + .20 + i * .60, 1.14, 2.56, .24, .42, p["bois"], r.choice([(.62, .40, .10), (.60, .58, .52)]))
    Q.casque(x0 + .5, 1.20, 2.58, r.choice(VIFS), 1.6), feuille_(49, x0 + .42, 1.36, 2.82, .16, .16)
    for j in range(3):
        z = .08 + j * .29
        tablette_(x0 + .02, x0 + .98, z, p, 1.02)
        with groupe(x0 + .5, 1.05, z + .004, tilt=.45):
            for i in range(7):
                u, q = -.40 + i * .133, r.choice(VIFS + [NOIR_, BLANC_])
                bloc(u - .052, u + .052, 0, .18, 0, .045, q, "laque", .008), rond(u, .045, .045, [(.016, 0), (.014, .014), (.001, .016)], INOX_, "chrome", 18), objet(boule(.006, "neon"), (u, .085, .050), (1, .1, .05))
                for a in (-.025, .025):
                    rond(u + a, .130, .045, [(.015, 0), (.013, .016), (.001, .017)], NOIR_ if max(q) > .1 else BLANC_, n=16)


def comptoir_musique(r, x0, p):
    """Studs of brass on red leather; under its glass strings, reeds, mouthpieces; on it a trumpet, a metronome, sheets."""
    bloc(x0, x0 + 1, .50, 1.0, 0, .92, clair(p["bois"], .8), "bois", .004), capiton(x0 + .04, x0 + .96, .505, .14, .84, clair(p["mur"], 1.9), 4, 3, .035), bloc(x0, x0 + 1, .44, 1.02, .92, .965, p["bois"], "bois", .010), tube([(x0, .435, .925), (x0 + 1, .435, .925)], .006, p["metal"], "chrome")
    for x in (x0, x0 + .98):
        bloc(x, x + .02, .48, .50, .0, .92, p["metal"], "chrome", .003)
    s = r.choice((-1, 1))
    m = x0 + .5
    sculpte("trompette", m + s * .24, .66, 1.09, .95, .25 * s, c=None), rond(m + s * .24, .70, .965, [(.05, 0), (.045, .01), (.008, .02), (.008, .05)], NOIR_, "metal", 24)
    # (The metronome, its arm aside.)
    x = m - s * .30
    prisme([(x - .055, .965), (x + .055, .965), (x + .020, 1.165), (x - .020, 1.165)], .64, .74, (.28, .10, .035), "bois", .004), prisme([(x - .038, .985), (x + .038, .985), (x + .014, 1.145), (x - .014, 1.145)], .634, .641, BLANC_, "mat", 0), tube([(x, .628, .99), (x + .045, .628, 1.15)], .0025, LAITON_, "chrome", 6), bloc(x + .022, x + .042, .620, .630, 1.075, 1.095, LAITON_, "chrome", .002)
    with groupe(m - s * .06, .56, .967, tilt=.45):
        for i in range(3):
            with groupe(-.03 + i * .02, .01 + i * .008, i * .003, turn=.12 * (i - 1)):
                feuille_(55, -.09, 0, 0, .18, .24, 0, -math.pi / 2)


def etal_cuivres(r, x0, p):
    """In the window: a sax on its stand, trumpets, a violin in its open case."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .092, .10, .455, .465, p["metal"], "chrome", .002)
    s = r.choice((0, 1))
    x = x0 + (.22 if s else .74)
    sculpte("saxo", x, .36, .52, 1.12), tube([(x + .02, .42, .50), (x + .02, .40, .86)], .009, NOIR_, "metal"), rond(x + .02, .40, .50, [(.10, 0), (.09, .012), (.012, .02)], NOIR_, "metal", 28)
    u = x0 + (.50 if s else .06)
    bloc(u, u + .44, .44, .52, .50, .96, (.05, .035, .03), "mat", .02), bloc(u + .02, u + .42, .434, .44, .52, .94, (.36, .02, .03), "tissu", 0), sculpte("violon", u + .22, .42, .53, .74, c={"corps": (.42, .13, .03)}), bloc(u + .02, u + .42, .20, .40, .50, .56, (.05, .035, .03), "mat", .015)
    sculpte("trompette", u + .23, .20, .65, .78, c={"laiton": r.choice([(.80, .50, .14), (.64, .64, .63)])})
    for a in (-.06, .06):
        tube([(u + .23 + a, .24, .56), (u + .23 + a, .20, .60)], .006, NOIR_, "metal", 6)


def etal_synthe(r, x0, p):
    """In the window: a keyboard, an old microphone, small amplifiers."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .092, .10, .455, .465, p["metal"], "chrome", .002)
    synthe_(x0 + .5, .16, .555, .86, r.choice([(.62, .58, .48), (.44, .07, .03), (.03, .16, .22)]), .85)
    s = r.choice((-1, 1))
    ampli_guitare(x0 + .5 + s * .24, .42, .70, .34, .30, r.choice([(.44, .10, .03), (.55, .50, .38)]), (.16, .12, .08)), bloc(x0 + .06, x0 + .94, .42, .56, .50, .70, clair(p["bois"], .6), "bois", .006)
    x = x0 + .5 - s * .26
    rond(x, .46, .70, [(.055, 0), (.05, .012), (.012, .02), (.010, .16)], INOX_, "chrome", 28), Q.boul(x, .45, .93, (.050, .046, .075), INOX_, "chrome")
    for i in range(5):
        bloc(x - .044 + i * .020, x - .036 + i * .020, .400, .412, .885, .975, NOIR_, "mat", .002)
    bloc(x - .052, x + .052, .398, .41, .924, .936, INOX_, "chrome", .002)


def pendu_musique(r, x0, p, k=None):
    """Notes in light, or a cymbal and a trumpet on their threads."""
    k = r.randrange(4) if k is None else k
    if k == 0:
        c, d = r.sample([(1, .16, .10), (1, .50, .04), (.05, .70, .80), (1, .10, .40)], 2)
        x, z = x0 + .28, 2.80
        for u, v in ((-.10, -.12), (.10, -.08)):
            tube([(x + u + .052 * math.cos(TAU * i / 24), .20, z + v + .036 * math.sin(TAU * i / 24) + .012 * math.cos(TAU * i / 24)) for i in range(25)], .0085, c, "neon")
        tube([(x - .050, .20, z - .11), (x - .050, .20, z + .13), (x + .150, .20, z + .17), (x + .150, .20, z - .07)], .0085, c, "neon"), tube([(x - .050, .20, z + .085), (x + .150, .20, z + .125)], .0085, c, "neon")
        x = x0 + .74
        tube([(x - .03 + .046 * math.cos(TAU * i / 24), .20, z - .08 + .034 * math.sin(TAU * i / 24)) for i in range(25)], .008, d, "neon"), tube(courbe([(x + .016, .20, z - .08), (x + .016, .20, z + .17), (x + .07, .20, z + .10), (x + .09, .20, z + .02)]), .008, d, "neon")
        for u in (x0 + .30, x0 + .756):
            tube([(u, .20, z + .15), (u, .20, 3.2)], .0022, NOIR_, "mat", 5)
    elif k == 1:
        for u, z, R in ((.24, 2.74, .165), (.66, 2.90, .13)):
            cymbale_(x0 + u, .28, z, R, .85 + r.uniform(-.1, .1)), tube([(x0 + u, .28, z), (x0 + u, .28, 3.2)], .0022, NOIR_, "mat", 5)
        suspendue(x0 + .90, .34, 2.70, p["metal"], .085)
    elif k == 3:
        suspendue(x0 + .28, .34, 2.86, p["metal"], .12), suspendue(x0 + .72, .34, 2.72, p["metal"], .10)
    else:
        sculpte("trompette", x0 + .42, .28, 2.86, 1.15, .2), suspendue(x0 + .84, .34, 2.66, p["metal"], .10)
        for u in (.24, .56):
            tube([(x0 + u, .28, 2.87), (x0 + u, .28, 3.2)], .0022, NOIR_, "mat", 5)


def luthier(r, x0, p):
    personne(r, x0 + .5, 1.18, (.56, .50, .38), (.06, .045, .04), tablier=(.20, .085, .035), gilet=(.20, .05, .04), peau=(.62, .42, .32), poil=(.46, .44, .41), moustache=True, lunettes=True, mains=((-.24, -.34, 1.14), (.16, -.34, 1.30, .10)), manches=.55)
    with penche_(x0 + .40, .80, 1.10, .62):
        sculpte("violon", 0, 0, 0, .78, c={"corps": (.62, .34, .10), "manche": (.62, .34, .10)})


def musique(r, plan):
    p = PAL["musique"]
    if plan == "fond":
        sol_((.13, .055, .025)), guitares(r, 0, p), lutherie(r, 1, p), claviers(r, 2, p), guitares(r, 3, p)
    elif plan == "milieu":
        comptoir_musique(r, .06, p), luthier(r, .08, p)
        # The drums on their rug, someone who tries a guitar against a wall of amplifiers.
        bloc(1.18, 2.92, .10, 1.10, 0, .012, (.30, .03, .03), "tissu", .003), bloc(1.24, 2.86, .13, 1.07, .010, .015, (.55, .34, .12), "tissu", 0), bloc(1.30, 2.80, .16, 1.04, .013, .018, (.05, .10, .15), "tissu", 0)
        batterie_(2.10, .72), rond(2.10, 1.10, 0, [(.13, 0), (.02, .03), (.02, .48), (.15, .50), (.15, .56), (.001, .57)], NOIR_, n=32)
        ampli_guitare(3.46, .78, 0, .66, .66, NOIR_, (.17, .14, .10)), ampli_guitare(3.46, .80, .68, .66, .38, NOIR_, (.17, .14, .10))
        personne(r, 3.22, .60, (.62, .14, .04), (.045, .06, .11), chignon=True, longs=True, poil=(.05, .30, .32), peau=(.36, .20, .13), mains=((-.31, -.24, 1.34), (.12, -.27, 1.02, .14)), manches=.55, chaussures=(.62, .60, .54))
        with penche_(3.40, .36, .90, -1.02):
            sculpte("guitare_e", 0, 0, 0, .88, c={"corps": (.66, .44, .05), "plaque": NOIR_})
        tube(courbe([(3.42, .34, .95), (3.62, .26, .55), (3.72, .22, .10), (3.60, .30, .03), (3.52, .74, .56)]), .008, (.55, .05, .03), "mat", 8)
        lueur(.6, -.3, 1.5, p["lueur"], 6, .15), lueur(2.1, -.4, 1.5, p["lueur"], 9, .15), lueur(3.3, -.4, 1.5, p["lueur"], 7, .15)
    else:
        etal_cuivres(r, .02, p), etal_synthe(r, 2.98, p), T_vitrine(9, 1.2)
        for x0, k in ((0, 1), (1.0, 0), (2.02, 3), (3.0, 2)):
            pendu_musique(r, x0, p, k)


# ---- Bicycles and motorcycles.

def briques(x0, z0, z1, c, r):
    carreaux(x0, x0 + 1, z0, z1, .20, .0667, lambda i, j: clair(c, r.uniform(.72, 1.22)), 1.405, True, "mat")


def outillage(r, x0, p):
    """The board: every tool in its painted shadow; tins, a radio, red drawers."""
    fond_(x0, p["mur"])
    c = r.choice([(.62, .42, .10), (.05, .24, .26), (.46, .44, .38)])
    Q.perfore(x0 + .02, x0 + .98, 1.34, 2.90, 1.38, c)
    y, f = 1.35, int(x0) % 4 > 1
    X = lambda u: x0 + (1 - u if f else u)  # (Every other board is the other way round.)
    for q in range(8):
        Q.cle_mixte(X(.10 + q * .080), y, 2.84, .17 + .024 * (7 - q))
    for q in range(2):
        Q.cle_molette(X(.79 + q * .11), y, 2.84, .30 - .05 * q)
    for q in range(4):
        Q.marteau(r, X(.18 + q * .15), y, 2.36 if not f else 2.02, .27, (0, 1, 2, 0)[(q + f) % 4])
    # (A chain-ring, a chain.)
    x = X(.82)
    tube(cercle(x, y, 2.32, .085, 0, 360, 40), .009, INOX_, "chrome")
    for i in range(24):
        a = TAU * i / 24
        bloc(x + .097 * math.cos(a) - .006, x + .097 * math.cos(a) + .006, y - .004, y + .004, 2.32 + .097 * math.sin(a) - .006, 2.32 + .097 * math.sin(a) + .006, INOX_, "chrome", .001)
    for i in range(5):
        a = TAU * i / 5
        tube([(x, y, 2.32), (x + .08 * math.cos(a), y, 2.32 + .08 * math.sin(a))], .008, NOIR_, "metal", 8)
    for q in range(10):
        Q.tournevis(X(.09 + q * .058), y, 2.02 if not f else 2.44, .16 + .012 * (q % 4), VIFS[q // 3])
    for q in range(3):
        Q.pince(r, X(.72 + q * .095), y, 2.04, .19, VIFS[q * 2], q % 2 == 0)
    for q in range(3):
        x = X(.12 + q * .12)
        for k in range(20):
            a = math.pi * (k + .5) / 20
            objet(boule(.0075, "metal"), (x + .045 * math.cos(a), y - .006, 1.66 - .10 * math.sin(a)), (.42, .42, .44))
        for s in (-1, 1):
            tube([(x + s * .045, y - .006, 1.66), (x + s * .036, y - .006, 1.76), (x, y - .006, 1.79)], .006, (.40, .40, .42), "metal", 6)
    Q.scie_metaux(x0 + (.18 if f else .62), y, 1.76), Q.niveau(x0 + (.06 if f else .52), y, 1.60, .42, (.55, .04, .02)), Q.equerre(x0 + (.10 if f else .75), y, 1.50, .13)
    tablette_(x0 + .02, x0 + .98, 1.28, p, 1.16)
    bloc(x0 + .06, x0 + .36, 1.22, 1.34, 1.28, 1.46, r.choice([(.55, .10, .03), (.03, .22, .24)]), "laque", .020), rond(x0 + .14, 1.222, 1.37, [(.055, 0), (.050, .006), (.001, .008)], (.10, .08, .06), "mat", 32, math.pi / 2), bloc(x0 + .22, x0 + .34, 1.214, 1.222, 1.38, 1.42, (1, .72, .30), "lampe", .002), tube([(x0 + .33, 1.30, 1.46), (x0 + .42, 1.30, 1.70)], .003, INOX_, "chrome", 6)
    en_rang(r, x0 + .42, x0 + .96, [(.09, lambda x: (rond(x, 1.24, 1.28, [(.036, 0), (.038, .01), (.038, .13), (.026, .145), (.012, .15), (.004, .20), (.002, .21)], r.choice(VIFS), n=24), bloc(x - .026, x + .026, 1.200, 1.204, 1.32, 1.39, BLANC_, "mat", 0))), (.11, lambda x: Q.pot(r, x, 1.24, 1.28, .050, .11, r.choice(VIFS))), (.13, lambda x: bloc(x - .058, x + .058, 1.20, 1.32, 1.28, 1.40, r.choice([(.44, .28, .14), (.50, .06, .03), (.05, .16, .30)]), "mat", .004))])
    lames(x0, x0 + 1, .96, 1.25, .25, clair(p["bois"], .8), r, 1.42), tiroirs_(x0 + .02, x0 + .98, .10, .92, r.choice([(.50, .035, .025), (.04, .15, .28), (.05, .20, .14)]), 2, 6, 1.02), bloc(x0, x0 + 1, .98, 1.42, .92, .96, p["bois"], "bois", .008), bloc(x0 + .03, x0 + .97, 1.08, 1.42, 0, .10, NOIR_)


def roues(r, x0, p):
    """Bricks, wheels hung over one another, tyres on their rack, helmets."""
    fond_(x0, p["mur"]), briques(x0, .0, 3.2, p["mur"], r)
    f = 1 if r.random() < .5 else -1
    m = x0 + .5
    for q, (u, z, c) in enumerate(((-.16, 2.62, INOX_), (.16, 2.40, p["accent"]))):
        roue_(m + f * u, 1.36 - .05 * q, z, .315, c), bloc(m + f * u - .012, m + f * u + .012, 1.28, 1.42, z + .27, z + .294, NOIR_, "metal", .002)
    tablette_(x0 + .02, x0 + .98, 1.62, p, 1.08)
    c = r.sample(VIFS + [NOIR_, BLANC_], 3)
    for i in range(3):
        sculpte("casque_moto", x0 + .19 + i * .31, 1.24, 1.60, .98, (.5, 0, -.5)[i] * f, c={"coque": c[i], "bande": BLANC_ if c[i] != BLANC_ else p["accent"]})
    for z in (.34, .98):
        tube([(x0 + .03, 1.08, z), (x0 + .97, 1.08, z)], .014, p["metal"], "metal")
    for z, n, R in ((.06, 7, .275), (.74, 9, .245)):
        for i in range(n):
            # (Seen on edge: treads side by side.)
            x = x0 + .04 + (i + .5) * .92 / n
            w = .92 / n * .44
            a = rond(x - w, 1.18 + .02 * (i % 2), z + R, [(R * .62, 0), (R * .90, .004), (R, w * .5), (R, w * 1.5), (R * .90, w * 2 - .004), (R * .62, w * 2)], (.050, .050, .053), "mat", 44)
            a.rotation_euler = (0, math.pi / 2, 0)
            for k in range(13):
                t = -.95 - 2.1 * k / 13 + .5
                for s in (-1, 1):
                    b = bloc(-w * .42, w * .42, -.004, .004, -.008, .008, (.016, .016, .018), "mat", 0)
                    b.location, b.rotation_euler = (x + s * w * .42, 1.18 + .02 * (i % 2) + (R + .001) * math.sin(-math.pi / 2 + (k - 6) * .16), z + R + (R + .001) * math.sin((k - 6) * .16)), (0, .5 * s, 0)
    for x in (x0 + .01, x0 + .97):
        bloc(x, x + .02, 1.06, 1.42, 0, 1.62, p["metal"], "metal", .003)


def velo_mur(r, x0, p):
    """Bricks, a bicycle hung by its wheel, a bill, a lamp."""
    fond_(x0, p["mur"]), briques(x0, 0, 3.2, p["mur"], r)
    c, f = r.choice(VIFS), r.random() < .5
    with penche_(x0 + (.98 if not f else .02), 1.26, 1.96, -math.pi / 2 if not f else math.pi / 2, .96):
        if not f:
            with groupe(0, 0, 0, turn=math.pi):
                sculpte("velo", 0, 0, 0, c={"cadre": c})
        else:
            sculpte("velo", 0, 0, 0, c={"cadre": c})
    k = x0 + (.40 if f else .58)
    tube(courbe([(k, 1.42, 2.80), (k, 1.24, 2.82), (k, 1.20, 2.74)]), .009, NOIR_, "metal")
    # A bench on the ground: tins of oil, a pump, a box.
    bloc(x0 + .04, x0 + .96, 1.02, 1.40, .40, .44, p["bois"], "bois", .006)
    for q in (.08, .88):
        bloc(x0 + q, x0 + q + .04, 1.05, 1.38, 0, .40, p["metal"], "metal", .003)
    Q.coffre(r, x0 + .28, 1.10, .44, .36, .20, r.choice(VIFS))
    en_rang(r, x0 + .50, x0 + .94, [(.10, lambda q: Q.pot(r, q, 1.18, .44, .045, .12, r.choice(VIFS))), (.12, lambda q: rond(q, 1.20, .44, [(.05, 0), (.05, .10), (.02, .13), (.018, .16)], r.choice(VIFS), n=24))])
    for i in range(3):
        x = x0 + .10 + i * .29
        bloc(x, x + .26, 1.10, 1.36, .02, .30, r.choice([(.42, .27, .14), (.36, .22, .11)]), "mat", .005), feuille_(r.choice([50, 52, 53]), x + .06, 1.095, .08, .14, .14)


def etabli_atelier(r, x0, p):
    """The bench: thick wood, a vice, drawers open, a wheel being trued, rags."""
    bloc(x0, x0 + 1, .42, 1.02, .87, .95, p["bois"], "bois", .012), bloc(x0 + .02, x0 + .60, .50, 1.0, .08, .87, clair(p["accent"], .75), "laque", .006)
    for j in range(5):
        o_ = .05 if j == 3 else 0
        bloc(x0 + .04, x0 + .58, .485 - o_, .50, .10 + j * .152, .24 + j * .152, clair(p["accent"], .95), "laque", .006), tube([(x0 + .18, .468 - o_, .20 + j * .152), (x0 + .44, .468 - o_, .20 + j * .152)], .007, INOX_, "chrome")
    for i in range(6):
        Q.boul(x0 + .10 + i * .08, .47, .700, .016, (INOX_, LAITON_)[i % 2], "chrome")
    bloc(x0 + .93, x0 + .99, .48, .98, 0, .87, p["bois"], "bois", .008)
    bloc(x0 + .60, x0 + .94, .50, .98, .22, .25, p["bois"], "bois", .004), Q.coffre(r, x0 + .77, .54, .25, .30, .20, r.choice(VIFS)), bloc(x0 + .64, x0 + .90, .54, .84, 0, .20, (.40, .26, .13), "mat", .005)
    Q.etau(x0 + .22, .60, .95, 1.05, r.choice([(.03, .13, .26), (.42, .05, .03)]))
    # (The rag, a tin, screws in a saucer.)
    coussin(x0 + .50, .54, .962, .16, .12, .030, (.50, .08, .05), "tissu", .7), Q.pot(r, x0 + .62, .74, .95, .055, .12, r.choice(VIFS)), rond(x0 + .80, .58, .95, [(.03, 0), (.060, .014), (.056, .012), (.001, .004)], INOX_, "chrome", 28)
    for _ in range(9):
        Q.boul(x0 + .80 + r.uniform(-.03, .03), .58 + r.uniform(-.03, .03), .966, .008, r.choice((INOX_, LAITON_)), "chrome")
    feu_(x0 + .80, .74, 1.05, .07)


def etal_casques(r, x0, p):
    """In the window: helmets, gloves of leather, a lamp."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .092, .10, .462, .472, p["accent"], "neon", 0)
    c = r.sample(VIFS + [NOIR_, BLANC_], 3)
    for i in range(3):
        h = (.06, .24, .13)[(i + int(x0)) % 3]
        x = x0 + .19 + i * .31
        rond(x, .36, .50, [(.09, 0), (.085, .012), (.018, .02), (.018, h - .01), (.08, h), (.001, h)], INOX_, "chrome", 32), sculpte("casque_moto", x, .36, .48 + h, 1.10, (.55, .1, -.55)[i], c={"coque": c[i], "bande": BLANC_ if c[i] != BLANC_ else p["accent"], "visiere": r.choice([(.02, .06, .08), (.62, .32, .04), (.05, .25, .32)])})
    for i in range(3):
        x, q = x0 + .16 + i * .33, r.choice([(.26, .10, .035), NOIR_, (.45, .22, .08)])
        with groupe(x, .15, .505, tilt=.55):
            for s in (-1, 1):
                coussin(s * .036, .05, .010, .060, .09, .026, q, "cuir", .6)
                for k in range(4):
                    tube([(s * .036 - .022 + k * .015, .09, .012), (s * .036 - .024 + k * .016, .135 - .008 * abs(k - 1.5), .010)], .0075, q, "mat", 8)


def etal_pneus(r, x0, p):
    """In the window: tyres in a heap, a wheel, a battery, a pump."""
    bloc(x0 + .02, x0 + .98, .10, .58, .44, .50, p["bois"], "bois", .010), bloc(x0 + .02, x0 + .98, .092, .10, .462, .472, p["accent"], "neon", 0)
    s = r.choice((-1, 1))
    x = x0 + .5 + s * .22
    for i in range(3):
        pneu_(x + r.uniform(-.012, .012), .36, .555 + i * .100, .215, .052, True)
    feu_(x, .30, .87, .085), rond(x, .36, .79, [(.06, 0), (.05, .02), (.02, .03)], NOIR_, n=24)
    u = x0 + .5 - s * .24
    roue_(u, .42, .50 + .285, .27, p["accent"], .015, 18)
    bloc(u - .09, u + .09, .16, .26, .50, .66, (.05, .053, .060), "laque", .010), bloc(u - .07, u + .07, .155, .16, .53, .60, (.05, .75, .45), "lampe", .003), tube(courbe([(u - .05, .21, .66), (u - .03, .21, .70), (u + .03, .21, .70), (u + .05, .21, .66)]), .007, INOX_, "chrome")


def pendu_atelier(r, x0, p, k=None):
    """A wheel, chains, a lamp of the workshop."""
    k = r.randrange(3) if k is None else k
    bloc(x0, x0 + 1, .28, .32, 3.13, 3.17, p["metal"], "metal", .003)
    if k == 0:
        roue_(x0 + .30, .30, 2.80, .25, r.choice([INOX_, *VIFS]), .013, 16), suspendue(x0 + .78, .34, 2.66, clair(p["accent"], .8), .12)
        tube([(x0 + .30, .30, 3.05), (x0 + .30, .30, 3.15)], .004, INOX_, "chrome", 6)
    elif k == 1:
        for q, (u, L) in enumerate(((.16, .52), (.32, .40), (.48, .58))):
            for i in range(int(L / .021)):
                bloc(x0 + u - .007, x0 + u + .007, .294, .306, 3.12 - i * .021 - .017, 3.12 - i * .021, (INOX_, (.30, .30, .32))[i % 2], "metal", .003)
        suspendue(x0 + .80, .34, 2.74, clair(p["accent"], .8), .12)
    else:
        suspendue(x0 + .24, .34, 2.72, clair(p["accent"], .8), .12)
        for i in range(3):
            x, c = x0 + .52 + i * .15, r.choice(VIFS)
            for q in range(4):
                tube(cercle(x + r.uniform(-.006, .006), .30 + .01 * q, 2.90, .062, 0, 360, 26, .15), .007, clair(c, .6 + .1 * q) if i % 2 else (.03, .03, .035), "mat", 6)


def mecanicienne(r, x0, p):
    personne(r, x0 + .5, 1.20, (.05, .15, .28), (.05, .15, .28), chignon=True, coiffe=None, poil=(.05, .02, .012), peau=(.46, .28, .19), lunettes=False, tablier=(.16, .07, .03), mains=((-.26, -.36, 1.12), (.24, -.36, 1.20, .10)), manches=.45, echarpe=(.55, .05, .03))
    with penche_(x0 + .74, .78, 1.20, -.5):
        Q.cle_mixte(0, 0, .16, .26)


def atelier(r, plan):
    p = PAL["atelier"]
    if plan == "fond":
        sol_((.15, .14, .13)), roues(r, 0, p), outillage(r, 1, p), velo_mur(r, 2, p), outillage(r, 3, p)
    elif plan == "milieu":
        # The motorcycle on its lift, its flank open; she works behind it.
        x, z = 1.62, .42
        bloc(.62, 2.62, .30, .82, z - .06, z, (.50, .04, .03), "laque", .010), bloc(.62, 2.62, .294, .30, z - .05, z - .015, (.62, .44, .03), "laque", 0), bloc(.86, 2.40, .30, .82, 0, .05, NOIR_, "metal", .008)
        for i in range(20):
            prisme([(.64 + i * .10, z - .048), (.68 + i * .10, z - .048), (.71 + i * .10, z - .017), (.67 + i * .10, z - .017)], .290, .295, NOIR_, "mat", 0)
        for y in (.36, .74):
            for a, b in ((1.0, 2.2), (2.2, 1.0)):
                tube([(a, y, .05), (b, y, z - .06)], .020, (.30, .31, .32), "metal", 12)
        tube([(1.0, .55, .06), (1.75, .55, .30)], .030, INOX_, "chrome", 14)
        personne(r, 1.86, 1.08, (.05, .15, .28), (.05, .15, .28), chignon=True, poil=(.05, .02, .012), peau=(.46, .28, .19), mains=((-.30, -.34, 1.26), (.28, -.36, 1.27, .10)), manches=.45, echarpe=(.55, .05, .03), z=.16)
        sculpte("moto", x, .55, z, 1.0)
        with penche_(2.16, .66, 1.44, -.5):
            Q.cle_mixte(0, 0, .16, .26)
        for i in range(5):
            tube(courbe([(1.34 + i * .06, .445, .80 + z - .20), (1.28 + i * .07, .32, .86), (1.22 + i * .09, .26, .60), (1.30 + i * .05, .28, z + .01)]), .006, VIFS[i], "laque", 6)
        # (The flank that was taken off leans on the lift; a tray of tools, a tyre.)
        with groupe(1.10, .22, .0, tilt=-.18):
            prisme([(-.20, .02), (.18, 0), (.22, .12), (.18, .33), (-.18, .36), (-.23, .28)], 0, .012, (.62, .24, .03), "laque", .004), lettres("72 V", 0, -.004, .18, .10, BLANC_, "mat", "impact", 0, .002)
        pneu_(2.30, .20, .215, .215, .050)
        etabli_atelier(r, 2.94, p), Q.lampe_bras(3.72, .90, .95, [(3.62, .90, 1.36), (3.82, .84, 1.74), (3.60, .76, 1.70)], (.60, .20, .02), .11)
        # A trolley of tools on the left, helmets on it.
        for q in (.06, .46):
            for y in (.44, .84):
                tube([(q, y, .08), (q, y, .92)], .012, INOX_, "chrome"), rond(q, y, 0, [(.02, 0), (.035, .01), (.035, .05), (.02, .06)], NOIR_, n=18)
        for j, zz in enumerate((.12, .42, .78)):
            bloc(.04, .48, .42, .86, zz, zz + (.22 if j == 1 else .05), (.04, .15, .28), "laque", .008)
        for i in range(2):
            tube([(.14, .405, .49 + i * .10), (.38, .405, .49 + i * .10)], .007, INOX_, "chrome")
        sculpte("casque_moto", .26, .62, .81, 1.0, .5, c={"coque": (.03, .20, .24), "bande": (.70, .42, .04)}), Q.pot(r, .14, .56, .17, .055, .13), Q.pot(r, .32, .56, .17, .055, .13)
        lueur(.5, -.3, 1.4, p["lueur"], 5, .15), lueur(1.4, -.6, 1.1, (1, .93, .84), 12, .2), lueur(2.3, -.5, 1.3, (1, .90, .78), 9, .2), lueur(3.4, -.3, 1.4, p["lueur"], 6, .15)
    else:
        etal_pneus(r, .02, p), etal_casques(r, 2.98, p), T_vitrine(9, 1.2)
        for x0, k in ((0, 2), (1.0, 1), (2.0, 1), (3.0, 0)):
            pendu_atelier(r, x0, p, k)


# (The names above are this module's own: `modeler` never replaces them.)
ICI_ = set(globals()) | {"ICI_", "Q", "o", "faire", "plus"}

if __name__ == "__main__":
    images(sys.argv[1])
