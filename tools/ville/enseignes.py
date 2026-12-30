"""Ce que disent les enseignes et les écrans de la ville de néon : une planche de caractères japonais pour les gargotes et
les petites boutiques, et douze fausses réclames en français (aucune vraie marque), en large et en haut. Écrit crates/planetgen-render/src/assets/enseignes-*.png et
shaders/city_words.wgsl (les mots, par leur place sur la planche).

    python tools/ville/enseignes.py [--planche apercu.png]

Il faut numpy et Pillow, et la police libre Noto Sans CJK que Blender apporte (POLICE_CJK pour une autre)."""
import glob
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
RENDU = os.path.join(ICI, "..", "..", "crates", "planetgen-render", "src")
POLICE = os.environ.get("POLICE_CJK") or (sorted(glob.glob("C:/Program Files/Blender Foundation/*/*/datafiles/fonts/Noto Sans CJK*")) or [None])[-1]

# Huit mots de chaque longueur : une enseigne de n lettres en prend un juste assez long (`letter_at`, ground_city_neon.wgsl).
MOTS = [
    "麺 酒 湯 茶 肉 龍 星 夜".split(),
    "寿司 焼肉 薬局 酒場 電脳 夜市 銭湯 喫茶".split(),
    "居酒屋 ホテル ゲーム 映画館 営業中 極楽湯 天ぷら 案内所".split(),
    "ラーメン カラオケ 新宿酒場 未来電脳 カラオケ 中華そば ラーメン 龍宮温泉".split(),
]
COTE, CASE, PORTEE = 1024, 128, 16  # the sheet, a letter, how far from its edge distances are told (texels)


def lettres():
    return list(dict.fromkeys("".join("".join(m) for m in MOTS)))


def police(taille):
    return ImageFont.truetype(POLICE, max(int(taille), 4))


def distance(plein):
    """From each texel to the edge of a shape, more inside: 0.5 on the edge, a byte."""
    def vers(m):
        bord = np.argwhere(m).astype(np.float32)
        y, x = np.mgrid[0:CASE, 0:CASE].astype(np.float32)
        out = np.full((CASE, CASE), 1e9, np.float32)
        for k in range(0, len(bord), 256):
            b = bord[k:k + 256]
            out = np.minimum(out, ((y[..., None] - b[:, 0]) ** 2 + (x[..., None] - b[:, 1]) ** 2).min(-1))
        return np.sqrt(out)
    d = np.where(plein, vers(~plein) - 0.5, 0.5 - vers(plein))
    return np.clip(127.5 + d / PORTEE * 127.5, 0, 255).astype(np.uint8)


def planche_lettres():
    tout = lettres()
    assert len(tout) <= 64, f"{len(tout)} lettres : 64 au plus"
    a = np.zeros((COTE, COTE), np.uint8)
    for k, l in enumerate(tout):
        i = Image.new("L", (CASE, CASE))
        ImageDraw.Draw(i).text((CASE / 2, CASE / 2 + 2), l, 255, police(104), anchor="mm")
        y, x = (7 - k // 8) * CASE, k % 8 * CASE
        a[y:y + CASE, x:x + CASE] = distance(np.asarray(i) > 127)
    # (Rows from the foot up, as all the matters.)
    return Image.fromarray(a).transpose(Image.FLIP_TOP_BOTTOM)


def mots_wgsl():
    tout = lettres()
    nombres = [sum(tout.index(l) << 8 * i for i, l in enumerate(m)) for longueur in MOTS for m in longueur]
    assert len(nombres) == 32
    return ("// (Written by tools/ville/enseignes.py.) Words of one to four letters, eight of each, each letter by its place on the sheet.\n"
            f"const WORDS: array<u32, 32> = array<u32, 32>({', '.join(f'{n}u' for n in nombres)});\n"
            f"// The long stroke, laid down where one writes from above to below.\nconst LONG_STROKE: u32 = {tout.index('ー')}u;\n")


# ---------------------------------------------------------------- les réclames

SUR = 3  # drawn so many times larger


class Toile:
    """A picture of `w` x `h` where one draws in parts of its smaller side."""
    def __init__(self, w, h):
        self.w, self.h, self.u = w * SUR, h * SUR, min(w, h) * SUR
        self.i = Image.new("RGB", (self.w, self.h))

    def fond(self, bas, haut, rayon=None):
        y = np.linspace(1, 0, self.h)[:, None, None]
        a = np.broadcast_to(np.array(bas) * y + np.array(haut) * (1 - y), (self.h, self.w, 3)).copy()
        if rayon:
            (cx, cy), teinte, r = rayon
            yy, xx = np.mgrid[0:self.h, 0:self.w]
            g = np.exp(-((xx - cx * self.w) ** 2 + (yy - cy * self.h) ** 2) / (r * self.u) ** 2)[..., None]
            a += g * np.array(teinte)
        self.i = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def lueur(self, trace, rayon, force=1.0):
        """Draws, and lets it spread its light around."""
        c = Image.new("RGB", self.i.size)
        trace(ImageDraw.Draw(c))
        halo = c.filter(ImageFilter.GaussianBlur(rayon * self.u)).point(lambda v: min(int(v * force), 255))
        self.i = ImageChops.add(self.i, halo)
        trace(ImageDraw.Draw(self.i))

    @property
    def d(self):
        return ImageDraw.Draw(self.i)


def motif(f):
    """A figure drawn round (cx, cy), `r` its half size, in texels: p gives points, e the box of an ellipse."""
    def fait(t, cx, cy, r, c):
        def p(*xy):
            return [(cx + x * r, cy + y * r) for x, y in zip(xy[::2], xy[1::2])]

        def e(x, y, a, b=None):
            b = a if b is None else b
            return [cx + (x - a) * r, cy + (y - b) * r, cx + (x + a) * r, cy + (y + b) * r]
        f(t, p, e, r, c)
    return fait


def sombre(c, k):
    return tuple(int(v * k) for v in c)


def clair(c, k):
    return tuple(int(v + (255 - v) * k) for v in c)


@motif
def bol(t, p, e, r, c):
    d = t.d
    for x in (-.35, 0, .35):
        v = [(x + .09 * math.sin(k * .8 + x * 9), -.55 - k * .055) for k in range(9)]
        t.lueur(lambda g: g.line([q for a in v for q in p(*a)], (150, 120, 110), int(r * .035)), .02)
    d = t.d
    d.pieslice(e(0, -.05, .92, .95), 0, 180, c[0])
    d.pieslice(e(0, -.05, .92, .95), 20, 75, clair(c[0], .18))
    d.rectangle(p(-.36, .78, .36, .93), sombre(c[0], .6))
    d.ellipse(e(0, -.05, .92, .30), clair(c[0], .55))
    d.ellipse(e(0, -.04, .82, .24), (196, 104, 34))
    for k in range(9):
        d.arc(e(-.25 + k * .055, -.02 + .02 * (k % 3), .34, .13), 180 + 9 * k, 380, (255, 214, 120), int(r * .028))
    d.ellipse(e(.38, -.07, .21, .12), (255, 250, 240))
    d.ellipse(e(.38, -.07, .10, .06), (255, 150, 20))
    d.polygon(p(-.72, -.10, -.42, -.42, -.24, -.36, -.46, -.02), (22, 60, 44))
    for k in range(7):
        d.ellipse(e(.02 + .05 * math.cos(k * 2.4) * k * .4, -.13 + .012 * k, .04, .022), (90, 220, 90))
    for s in (0, .10):
        d.line(p(.12 + s, -.12, .92 + s * .6, -.98), (225, 60, 50), int(r * .045))


@motif
def canette(t, p, e, r, c):
    d = t.d
    d.ellipse(e(0, .86, .42, .11), sombre(c[0], .5))
    for k in range(60):
        x = -.42 + .84 * k / 59
        b = .35 + .65 * math.sin(math.acos(max(-1, min(1, x / .425)))) ** 1.2 + (.5 if .60 < k / 59 < .68 else 0)
        d.rectangle(p(x, -.72, x + .016, .86), tuple(min(int(v * b), 255) for v in c[0]))
    d.ellipse(e(0, -.72, .42, .11), (190, 200, 210))
    d.ellipse(e(0, -.72, .34, .08), (110, 120, 132))
    t.lueur(lambda g: g.polygon(p(.10, -.45, -.26, .14, -.02, .14, -.12, .62, .28, -.04, .04, -.04), (255, 250, 200)), .03)
    h = random.Random(4)
    for _ in range(70):
        x, y, q = h.uniform(-.4, .4), h.uniform(-.62, .8), h.uniform(.006, .02)
        t.d.ellipse(e(x, y, q, q * 1.3), clair(c[0], .7))
    for k in range(10):
        a = k * .63
        t.d.line(p(.62 * math.cos(a), .95 * math.sin(a), .80 * math.cos(a), 1.15 * math.sin(a)), c[1], int(r * .03))


@motif
def oeil(t, p, e, r, c):
    n = 40
    haut = [(-1 + 2 * k / n, -.50 * math.sin(PI * k / n) ** .8) for k in range(n + 1)]
    bas = [(1 - 2 * k / n, .42 * math.sin(PI * k / n) ** .9) for k in range(n + 1)]
    m = [q for a in haut + bas for q in p(*a)]
    t.d.polygon(m, (226, 236, 244))
    masque = Image.new("L", t.i.size)
    ImageDraw.Draw(masque).polygon(m, 255)
    avant = t.i.copy()
    t.lueur(lambda g: g.ellipse(e(0, -.04, .44), c[0]), .03)
    d = t.d
    for k in range(48):
        a = TAU * k / 48
        d.line(p(.20 * math.cos(a), -.04 + .20 * math.sin(a), .41 * math.cos(a), -.04 + .41 * math.sin(a)), clair(c[0], .45 if k % 3 else .1), int(r * .012))
    d.ellipse(e(0, -.04, .19), (6, 8, 16))
    for q, (a, b) in ((.27, (20, 150)), (.33, (190, 300)), (.38, (320, 440))):
        d.arc(e(0, -.04, q), a, b, c[1], int(r * .022))
    d.ellipse(e(.13, -.17, .055), (255, 255, 255))
    t.i = Image.composite(t.i, avant, masque)
    t.d.line([q for a in haut for q in p(*a)], (14, 10, 24), int(r * .06), joint="curve")
    for x, y in ((-1.05, -.5), (1.05, -.5), (-1.05, .5), (1.05, .5)):
        s, v = -1 if x > 0 else 1, -1 if y > 0 else 1
        t.d.line(p(x, y + .2 * v, x, y, x + .2 * s, y), c[1], int(r * .025))


@motif
def lune(t, p, e, r, c):
    t.lueur(lambda g: g.ellipse(e(0, .05, .78), (236, 226, 200)), .08, .9)
    d = t.d
    for x, y, q in ((-.3, -.2, .16), (.22, .1, .22), (-.15, .42, .12), (.38, -.36, .10), (-.5, .2, .08), (.05, -.45, .07)):
        d.ellipse(e(x, y, q), (206, 194, 168))
        d.arc(e(x, y, q), 120, 300, (168, 156, 136), int(r * .02))
    for k, (x, h) in enumerate(((-.62, .42), (-.42, .72), (-.24, .55), (-.05, .95), (.16, .62), (.36, .80), (.56, .45))):
        d.rectangle(p(x, .98 - h, x + .17, .98), (16, 14, 40))
        for a in range(int(h / .085)):
            for b in range(3):
                if (a * 7 + b * 5 + k * 3) % 4:
                    d.rectangle(p(x + .025 + b * .045, 1.0 - h + a * .08, x + .05 + b * .045, 1.03 - h + a * .08), c[1])
    d.line(p(.035, .03, .035, -.20), c[1], int(r * .015))


@motif
def sushi(t, p, e, r, c):
    d = t.d
    d.rounded_rectangle(p(-1.0, .52, 1.0, .66), r * .04, (150, 92, 48))
    for x in (-.7, .55):
        d.rectangle(p(x, .66, x + .15, .80), (104, 60, 30))
    for x, chair in ((-.46, (255, 112, 62)), (.46, (222, 38, 58))):
        d.rounded_rectangle(p(x - .40, .14, x + .40, .52), r * .16, (248, 246, 238))
        for k in range(22):
            d.ellipse(e(x - .33 + (k * .137) % .66, .24 + (k * .083) % .24, .04, .022), (222, 220, 210))
        d.pieslice(e(x, .24, .47, .42), 180, 360, chair)
        d.rounded_rectangle(p(x - .47, .16, x + .47, .30), r * .06, chair)
        for k in range(5):
            d.line(p(x - .36 + k * .17, .24, x - .24 + k * .17, -.10), clair(chair, .45), int(r * .028))
    d.rectangle(p(-.54, -.16, -.38, .52), (16, 44, 34))
    t.lueur(lambda g: g.arc(e(0, .1, .98, .92), 200, 340, c[1], int(r * .03)), .03)


@motif
def casque(t, p, e, r, c):
    d = t.d
    for k in range(25):
        h = .12 + .34 * abs(math.sin(k * 1.7) * math.cos(k * .6))
        d.rounded_rectangle(p(-1.02 + k * .085, .1 - h, -.98 + k * .085, .1 + h), r * .02, sombre(c[1], .55))
    d.arc(e(0, .05, .72, .82), 180, 360, clair(c[0], .1), int(r * .12))
    d.arc(e(0, .05, .69, .79), 190, 350, clair(c[0], .6), int(r * .025))
    for s in (-1, 1):
        d.rounded_rectangle(p(*sorted((s * .52, s * .86))[:1], -.12, *sorted((s * .52, s * .86))[1:], .58), r * .15, c[0])
        d.rounded_rectangle(p(*sorted((s * .42, s * .60))[:1], -.06, *sorted((s * .42, s * .60))[1:], .52), r * .08, (26, 24, 34))
        t.lueur(lambda g: g.arc(e(s * .72, .23, .10, .22), 0, 360, c[1], int(r * .03)), .025)


@motif
def voiture(t, p, e, r, c):
    for k in range(6):
        y = -.35 + k * .17
        t.d.line(p(-1.25, y, -.5 - .1 * (k % 3), y), sombre(c[1], .35 + .1 * (k % 3)), int(r * .02))
    t.lueur(lambda g: g.ellipse(e(0, .44, .85, .07), c[1]), .07, 1.6)
    d = t.d
    d.polygon(p(-1.0, .10, -.72, -.10, -.30, -.16, .02, -.40, .48, -.36, .80, -.04, 1.06, .08, 1.02, .28, .70, .36, -.80, .36, -1.02, .26), c[0])
    d.polygon(p(-.20, -.16, .05, -.35, .20, -.35, .20, -.10, -.18, -.10), (22, 32, 54))
    d.polygon(p(.26, -.35, .46, -.32, .68, -.08, .26, -.10), (22, 32, 54))
    d.polygon(p(-1.0, .10, 1.06, .08, 1.04, .18, -1.01, .20), clair(c[0], .35))
    for x in (-.55, .58):
        d.rounded_rectangle(p(x - .24, .26, x + .24, .42), r * .06, (30, 32, 44))
    t.lueur(lambda g: g.polygon(p(.92, .06, 1.05, .09, 1.04, .15, .88, .13), (255, 250, 225)), .05, 2)
    t.lueur(lambda g: g.rectangle(p(-1.0, .12, -.90, .17), (255, 40, 50)), .04, 2)


@motif
def rouge(t, p, e, r, c):
    d = t.d
    for k in range(5):
        a = k * 1.256 - 1.57
        d.ellipse(e(.50 * math.cos(a), .05 + .50 * math.sin(a), .42), sombre(c[0], .32 + .05 * k))
    d.rectangle(p(-.22, .18, .22, .92), (24, 20, 28))
    d.rectangle(p(-.16, .18, -.08, .92), (84, 76, 94))
    d.rectangle(p(-.19, -.10, .19, .20), (222, 178, 92))
    d.rectangle(p(-.12, -.10, -.05, .20), (255, 236, 176))
    d.polygon(p(-.15, -.10, -.15, -.52, .02, -.84, .15, -.70, .15, -.10), c[0])
    d.polygon(p(-.15, -.52, .02, -.84, .15, -.70, .04, -.42), clair(c[0], .35))


@motif
def robot(t, p, e, r, c):
    d = t.d
    d.rounded_rectangle(p(-.62, .55, .62, 1.05), r * .2, sombre(c[0], .75))
    d.rectangle(p(-.14, .38, .14, .60), (70, 76, 92))
    d.rounded_rectangle(p(-.60, -.58, .60, .42), r * .30, c[0])
    d.rounded_rectangle(p(-.52, -.52, .10, -.36), r * .08, clair(c[0], .5))
    d.rounded_rectangle(p(-.47, -.28, .47, .22), r * .18, (14, 18, 34))
    t.lueur(lambda g: [g.arc(e(x, .02, .11, .12), 180, 360, c[1], int(r * .05)) for x in (-.22, .22)], .035, 1.5)
    t.lueur(lambda g: g.arc(e(0, .06, .09, .07), 10, 170, c[1], int(r * .03)), .03)
    for s in (-1, 1):
        d = t.d
        d.ellipse(e(s * .66, -.05, .10, .17), sombre(c[0], .6))
    t.d.line(p(0, -.58, 0, -.82), (120, 128, 146), int(r * .03))
    t.lueur(lambda g: g.ellipse(e(0, -.86, .06), (255, 70, 80)), .04, 2)


@motif
def mars(t, p, e, r, c):
    t.lueur(lambda g: g.ellipse(e(.10, .22, .70), (206, 82, 40)), .07, .8)
    d = t.d
    for y, h, k in ((-.18, .05, 1.2), (.05, .08, .82), (.26, .05, 1.15), (.48, .09, .78), (.68, .04, 1.1)):
        x = math.sqrt(max(.49 - (y - .22) ** 2, 0)) * .97
        d.ellipse(e(.10, y, x, h), tuple(min(int(v * k), 255) for v in (206, 82, 40)))
    masque = Image.new("L", t.i.size)
    ImageDraw.Draw(masque).ellipse(e(.10, .22, .70), 150)
    ImageDraw.Draw(masque).ellipse(e(-.14, .04, .74), 0)
    t.i.paste((16, 6, 20), mask=masque.filter(ImageFilter.GaussianBlur(r * .05)))
    v = [(-1.0 + 1.35 * k / 24, .75 - 1.35 * (k / 24) ** .55) for k in range(25)]
    t.lueur(lambda g: g.line([q for a in v for q in p(*a)], c[1], int(r * .025)), .03, 1.4)
    t.d.polygon(p(.32, -.72, .62, -.84, .50, -.55), (240, 244, 250))
    t.d.polygon(p(.32, -.72, .24, -.60, .42, -.62), c[1])


@motif
def cachet(t, p, e, r, c):
    for q in (.98, .80):
        t.d.ellipse(e(0, 0, q), sombre(c[1], .20 if q > .9 else .32))
    m = Image.new("RGBA", t.i.size)
    g = ImageDraw.Draw(m)
    g.rounded_rectangle(p(-.72, -.27, .72, .27), r * .27, (*c[0], 255))
    g.rounded_rectangle(p(-.72, -.27, .10, .27), r * .27, (246, 246, 252, 255))
    g.rectangle(p(-.10, -.27, .10, .27), (246, 246, 252, 255))
    g.rectangle(p(.0, -.27, .10, .27), (*c[0], 255))
    g.rounded_rectangle(p(-.58, -.19, .58, -.10), r * .045, (255, 255, 255, 150))
    x, y = p(0, 0)[0]
    m = m.rotate(32, center=(x, y), resample=Image.BICUBIC)
    t.i.paste(m, mask=m.split()[3])
    for k in range(7):
        a = k * .9
        x, y = .9 * math.cos(a), .82 * math.sin(a)
        t.d.polygon(p(x, y - .09, x + .022, y, x, y + .09, x - .022, y), (255, 255, 255))
        t.d.polygon(p(x - .09, y, x, y + .022, x + .09, y, x, y - .022), (255, 255, 255))


@motif
def poisson(t, p, e, r, c):
    for q in (.95, .70, .45):
        t.d.arc(e(.05, .1, q, q * .8), 0, 360, sombre(c[1], .45), int(r * .018))
    d = t.d
    d.polygon(p(.40, 0, .98, -.52, .86, -.04, 1.02, .50, .38, .12), clair(c[0], .3))
    d.polygon(p(-.15, -.28, .15, -.66, .38, -.22), clair(c[0], .3))
    d.polygon(p(-.10, .30, .06, .66, .24, .26), clair(c[0], .3))
    d.ellipse(e(-.12, .02, .64, .36), c[0])
    d.chord(e(-.12, .02, .64, .36), 20, 160, clair(c[0], .55))
    for a in range(4):
        for b in range(3):
            d.arc(e(-.12 + a * .15, -.16 + b * .14, .09, .09), 270, 90, sombre(c[0], .72), int(r * .016))
    d.ellipse(e(-.52, -.06, .10), (255, 255, 255))
    d.ellipse(e(-.54, -.06, .055), (10, 10, 16))
    for x, y, q in ((-.92, -.30, .06), (-.84, -.52, .04), (-1.0, -.62, .03)):
        d.arc(e(x, y, q), 0, 360, (220, 240, 255), int(r * .015))


PI, TAU = math.pi, math.tau
# Figure, name of the house, what it cries, what it adds, a button; the foot and the head of its ground, two tints, letters.
PUBS = [
    (bol, "BOL DE MINUIT", "Un bol\net au lit.", "Bouillon de 72 heures", "9,80 cr", (120, 14, 20), (24, 4, 14), ((200, 34, 34), (255, 196, 60)), (255, 226, 150)),
    (oeil, "OPTIQUE IRIS", "Voyez\ntout.", "Même ce qu'il ne faut pas.", "Essai gratuit", (4, 52, 86), (6, 6, 30), ((0, 170, 230), (255, 40, 130)), (170, 240, 255)),
    (canette, "VOLT ZÉRO", "Dormir ?\nPlus tard.", "Caféine : 900 %", "Nouveau", (6, 92, 82), (2, 18, 34), ((0, 196, 160), (220, 255, 60)), (232, 255, 120)),
    (lune, "HÔTEL SÉLÉNÉ", "La Lune\nau réveil", "Chambres avec vue", "Réserver", (62, 34, 110), (8, 8, 34), ((120, 90, 220), (255, 206, 110)), (255, 236, 196)),
    (robot, "GUSTAVE", "Votre\nmeilleur ami", "Ni repris, ni échangé.", "49 cr / mois", (240, 120, 40), (120, 26, 60), ((236, 240, 246), (60, 240, 255)), (255, 255, 255)),
    (sushi, "SUSHI EXPRESS", "Livré avant\nla faim", "Trois minutes, montre en main", "Ouvert 24 h", (10, 60, 110), (4, 16, 44), ((255, 112, 62), (255, 80, 110)), (255, 255, 255)),
    (voiture, "ALTAÏR X7", "Le ciel est\nune route.", "Adieu, bouchons.", "Essayer", (190, 24, 96), (22, 8, 52), ((240, 36, 72), (60, 220, 255)), (255, 255, 255)),
    (cachet, "ONIRIL", "Rêvez\nsur commande", "Une nuit, un comprimé.", "En pharmacie", (214, 224, 240), (150, 190, 236), ((236, 40, 110), (90, 110, 230)), (28, 30, 90)),
    (mars, "CAP SUR MARS", "Aller\nsimple", "Plus que douze places", "Partir", (54, 14, 30), (8, 6, 20), ((206, 82, 40), (90, 220, 255)), (255, 214, 176)),
    (casque, "SILENCE", "Écoutez\nle vide.", "La ville ? Quelle ville ?", "À l'écoute", (250, 196, 40), (250, 130, 30), ((36, 34, 48), (255, 255, 255)), (26, 20, 30)),
    (rouge, "ROUGE BRAISE", "Ça brûle.\nTant mieux.", "Tenue : une vie entière", "Édition rare", (92, 6, 40), (30, 2, 22), ((240, 24, 70), (255, 190, 120)), (255, 206, 214)),
    (poisson, "BUBULLE", "Le poisson\nsans bocal", "Hologramme garanti à vie", "Adopter", (4, 104, 128), (4, 26, 66), ((255, 84, 40), (130, 240, 255)), (255, 255, 255)),
]


def ecrit(t, xy, texte, taille, teinte, large, ancre="lm", gras=0.0, lueur=0.0):
    """One line or two, no wider than `large`."""
    f = police(taille)
    trait = int(taille * gras)
    vu = max(map(f.getlength, texte.split("\n"))) + 2 * trait
    if vu > large:
        taille *= large / vu
        f, trait = police(taille), int(taille * gras)

    def trace(d):
        d.text(xy, texte, teinte, f, anchor=ancre, stroke_width=trait, stroke_fill=teinte, spacing=-taille * .16, align="center" if ancre[0] == "m" else "left")
    t.lueur(trace, lueur) if lueur else trace(t.d)


def reclame(n, w, h):
    figure, maison, cri, ajout, bouton, bas, haut, teintes, encre = PUBS[n]
    t = Toile(w, h)
    pale = sum(bas) > 380
    large = w > h
    u = t.u
    t.fond(bas, haut, (((.27, .52) if large else (.5, .36)), sombre(teintes[1], .10 if pale else .30), .5))
    vif = teintes[0] if pale else teintes[1]
    if large:
        figure(t, t.w * .27, t.h * .52, u * .37, teintes)
        x, l = t.w * .54, t.w * .42
        ecrit(t, (x, t.h * .13), maison, u * .105, encre, l, gras=.03)
        ecrit(t, (x, t.h * .39), cri, u * .19, encre, l, gras=.04, lueur=0 if pale else .025)
        ecrit(t, (x, t.h * .655), ajout, u * .08, encre, l, gras=.01)
        a, b, y, g = x, x + l * .74, t.h * .83, u * .075
    else:
        figure(t, t.w * .5, t.h * .335, u * .30, teintes)
        ecrit(t, (t.w * .5, t.h * .065), maison, u * .13, encre, t.w * .88, "mm", .03)
        ecrit(t, (t.w * .5, t.h * .65), cri, u * .165, encre, t.w * .88, "mm", .04, 0 if pale else .025)
        ecrit(t, (t.w * .5, t.h * .80), ajout, u * .085, encre, t.w * .88, "mm", .01)
        a, b, y, g = t.w * .22, t.w * .78, t.h * .91, u * .075
    t.d.rounded_rectangle([a, y - g, b, y + g], g, vif)
    ecrit(t, ((a + b) / 2, y), bouton, g * 1.15, (16, 10, 20) if sum(vif) > 330 else (255, 255, 255), (b - a) * .84, "mm", .02)
    return t.i.resize((w, h), Image.LANCZOS)


def planches_pubs():
    """Four sheets: the ads lying, 2 x 3, six to a sheet, then those standing, 3 x 2; rows from the foot up."""
    out = []
    for cols, rangs in ((2, 3), (3, 2)):
        w, h = COTE // cols, COTE // rangs
        for debut in (0, 6):
            a = Image.new("RGB", (COTE, COTE))
            for k in range(6):
                # (To its true edges, not to leave a seam: the shader goes by thirds of the sheet.)
                x0, x1 = (round(COTE * (k % cols + j) / cols) for j in (0, 1))
                y0, y1 = (round(COTE * (k // cols + j) / rangs) for j in (0, 1))
                a.paste(reclame(debut + k, x1 - x0, y1 - y0).transpose(Image.FLIP_TOP_BOTTOM), (x0, y0))
            out.append(a)
    return out


if __name__ == "__main__":
    assert POLICE, "Noto Sans CJK introuvable : donner son chemin dans POLICE_CJK"
    lus, pubs = planche_lettres(), planches_pubs()
    lus.save(os.path.join(RENDU, "assets", "enseignes-lettres.png"), optimize=True)
    toutes = Image.new("RGB", (COTE, COTE * 4))
    for k, a in enumerate(pubs):
        toutes.paste(a, (0, k * COTE))
    toutes.save(os.path.join(RENDU, "assets", "enseignes-pubs.png"), optimize=True)
    with open(os.path.join(RENDU, "shaders", "city_words.wgsl"), "w", encoding="utf-8", newline="\n") as f:
        f.write(mots_wgsl())
    if "--planche" in sys.argv:
        vue = Image.new("RGB", (COTE * 3, COTE * 2))
        for k, a in enumerate(pubs):
            vue.paste(a.transpose(Image.FLIP_TOP_BOTTOM), (k % 2 * COTE, k // 2 * COTE))
        vue.paste(lus.transpose(Image.FLIP_TOP_BOTTOM).convert("RGB"), (2 * COTE, 0))
        vue.save(sys.argv[sys.argv.index("--planche") + 1])
