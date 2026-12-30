"""Quatre métiers de plus pour etals.py : barbier, tatoueur, disquaire, quincaillier. Les images collées aux murs (planches de tatouage, pochettes,
plans) sont dessinées par `planches`, que Blender fait lancer par le Python de départ, le seul qui ait Pillow. Aucune vraie marque."""
import math
import os
import random
import subprocess
import sys

# (Set by the first Python, before Blender is started; Blender keeps what it finds.)
os.environ.setdefault("ETALS_PYTHON", sys.executable)
TAU = math.tau

METIERS = ["barbier", "tatoueur", "disquaire", "quincaillerie"]
NOMS = [("#7a1218", "#f6e2b0", "georgiaz", "La Lame Dorée"), ("#0d0d10", "#ff3b3b", "georgiab", "ENCRE & ÉPINES"), ("#e8a21c", "#1d1424", "ariblk", "SILLON 33"), ("#1d4a63", "#ffc83a", "impact", "VIS, CLOUS & BOULONS"),
        ("#0f2f4a", "#f3efe6", "georgiab", "BARBIER DU COIN"), ("#2b0a12", "#f2d9a6", "impact", "L'AIGUILLE ROUGE"), ("#17324a", "#ff7a4d", "impact", "DISQUES FACE B"), ("#d9481c", "#fff4dc", "ariblk", "TOUT SE RÉPARE")]
# (What `modeler` makes, for etals_mode.)
OUTILS = {}
LAMPES = [((1, .87, .70), 1.0), ((1, .76, .68), .88), ((1, .82, .62), .95), ((1, .92, .80), 1.0)]


# ---------------------------------------------------------------- outside of Blender: what is printed

def ell(cx, cy, rx, ry=None, a0=0, a1=360, n=40):
    ry = rx if ry is None else ry
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def lisse(p, ferme=True, n=8):
    """A soft line through these points."""
    N, q = len(p), []
    for i in range(N if ferme else N - 1):
        a, b, c, e = (p[j % N] if ferme else p[min(max(j, 0), N - 1)] for j in (i - 1, i, i + 1, i + 2))
        for k in range(n):
            t = k / n
            q.append(tuple(.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - e[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + e[m]) * t ** 3) for m in (0, 1)))
    return q if ferme else q + [p[-1]]


class Plume:
    """Draws in a square of -1 to 1 (y down) laid at (x, y), `e` its half side, turned by `a` degrees."""

    def __init__(s, d, x, y, e, encre="#17130f", gras=.045, a=0):
        s.d, s.x, s.y, s.e, s.encre, s.g, s.c, s.s = d, x, y, e, encre, max(gras * e, 1.2), math.cos(math.radians(a)), math.sin(math.radians(a))

    def p(s, q):
        return [(s.x + s.e * (u * s.c - v * s.s), s.y + s.e * (u * s.s + v * s.c)) for u, v in q]

    def forme(s, polys, fond):
        """Shapes melted into one, inked round."""
        for q in polys:
            q = s.p(q)
            s.d.line(q + q[:2], s.encre, round(2 * s.g), "curve")
        for q in polys:
            s.d.polygon(s.p(q), fond)

    def trait(s, q, k=1.0, c=None):
        s.d.line(s.p(q), c or s.encre, max(round(s.g * k), 1), "curve")

    def plein(s, q, c=None):
        s.d.polygon(s.p(q), c or s.encre)


def m_crane(p, a, b, papier):
    p.forme([ell(0, -.25, .66, .62), [(-.40, .1), (.40, .1), (.36, .74), (.2, .84), (-.2, .84), (-.36, .74)], ell(-.5, .12, .16, .14), ell(.5, .12, .16, .14)], papier)
    for e in (-1, 1):
        p.plein(lisse([(e * .12, -.05), (e * .30, -.24), (e * .50, -.10), (e * .44, .14), (e * .20, .16)]))
        p.plein(ell(e * .30, -.02, .06), a)
    p.plein([(0, .16), (.11, .38), (0, .33), (-.11, .38)])
    for i in range(-3, 4):
        p.trait([(i * .09, .50), (i * .085, .76)], .7)
    p.trait([(-.34, .62), (.34, .62)], .8), p.trait([(.14, -.86), (.05, -.66), (.17, -.55), (.08, -.40)], .7)


def m_ancre(p, a, b, papier):
    p.forme([ell(0, -.78, .17), [(-.07, -.62), (.07, -.62), (.08, .72), (-.08, .72)], [(-.42, -.46), (.42, -.46), (.42, -.33), (-.42, -.33)],
             ell(0, .12, .74, .74, 8, 172) + ell(0, .02, .60, .66, 172, 8), [(-.92, .22), (-.60, -.06), (-.50, .36)], [(.92, .22), (.60, -.06), (.50, .36)]], a)
    p.plein(ell(0, -.78, .08), papier)
    q = lisse([(-.5, -.70), (.12, -.30), (-.20, .10), (.22, .40), (-.12, .75), (.4, .95)], False)
    p.trait(q, 4.2), p.trait(q, 2.4, b)


def m_rose(p, a, b, papier):
    for t in (35, 150, 270):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        f = lambda u, v: (u * c - v * s, u * s + v * c)
        p.forme([lisse([f(.4, 0), f(.72, -.24), f(1.0, 0), f(.72, .24)])], b), p.trait([f(.4, 0), f(.96, 0)], .8)
    for R, n, g in ((.68, 5, 0), (.50, 5, 36), (.32, 4, 10)):
        for i in range(n):
            t = math.radians(g + 360 * i / n)
            p.forme([ell(R * .55 * math.cos(t), R * .55 * math.sin(t), R * .56)], a)
    p.trait([(.20 * (1 - i / 34) * math.cos(i * .42), .20 * (1 - i / 34) * math.sin(i * .42)) for i in range(34)], .9)


def m_poignard(p, a, b, papier):
    p.forme([[(-.13, -.30), (.13, -.30), (.10, .70), (0, .98), (-.10, .70)]], papier), p.trait([(0, -.28), (0, .80)], .8)
    p.forme([lisse([(-.46, -.42), (0, -.34), (.46, -.42), (.40, -.26), (0, -.22), (-.40, -.26)]), [(-.08, -.78), (.08, -.78), (.09, -.36), (-.09, -.36)], ell(0, -.86, .12)], a)
    for i in range(4):
        p.trait([(-.08, -.70 + i * .09), (.08, -.74 + i * .09)], .7)
    p.plein(lisse([(-.03, .62), (.05, .74), (0, .92), (-.07, .76)]), b)


def m_hirondelle(p, a, b, papier):
    p.forme([lisse([(-.10, -.10), (-.45, -.75), (-.98, -.86), (-.70, -.50), (-.36, .10)]), lisse([(.12, -.12), (.42, -.60), (.96, -.52), (.62, -.24), (.26, .18)]),
             [(-.12, .28), (-.44, .98), (-.06, .62), (.10, .94), (.14, .28)], lisse([(.28, -.34), (.40, -.12), (.20, .30), (-.06, .44), (-.20, .20), (-.02, -.18)])], a)
    p.forme([ell(.33, -.28, .16)], a), p.plein([(.46, -.36), (.66, -.30), (.47, -.22)]), p.plein(ell(.35, -.32, .035), papier)
    p.plein(lisse([(.26, -.10), (.22, .14), (.06, .28), (.08, .02)]), b)
    for i in range(4):
        p.trait([(-.30 - i * .13, -.46 - i * .09), (-.36 - i * .09, -.18 - i * .12)], .8), p.trait([(.40 + i * .11, -.42 - i * .02), (.40 + i * .08, -.16 - i * .06)], .8)


def m_serpent(p, a, b, papier):
    q = lisse([(.10, -.62), (.55, -.40), (.10, -.10), (-.55, .06), (-.40, .42), (.30, .34), (.62, .60), (.20, .88), (-.35, .82)], False, 12)
    p.trait(q, 7.5), p.trait(q, 5.2, a)
    for i in range(6, len(q) - 4, 6):
        p.plein([(x, y) for x, y in ell(*q[i], .055, n=8)], b)
    p.forme([lisse([(.16, -.50), (-.16, -.48), (-.40, -.66), (-.20, -.86), (.12, -.80)])], a), p.plein(ell(-.12, -.72, .045), papier)
    p.trait([(-.38, -.66), (-.62, -.62), (-.74, -.70)], .8, "#b3201a"), p.trait([(-.62, -.62), (-.74, -.54)], .8, "#b3201a")


def m_coeur(p, a, b, papier):
    p.forme([lisse([(0, -.42), (.34, -.80), (.80, -.62), (.80, -.10), (.36, .40), (0, .84), (-.36, .40), (-.80, -.10), (-.80, -.62), (-.34, -.80)])], a)
    p.trait(lisse([(-.60, -.52), (-.42, -.64), (-.26, -.56)], False), 1.6, papier)
    p.forme([lisse([(-.98, .02), (-.4, -.12), (.4, .08), (.98, -.10), (.98, .20), (.4, .38), (-.4, .18), (-.98, .32)])], papier)
    for i in range(5):
        x = -.52 + i * .26
        p.trait([(x, .02 + .04 * i), (x + .07, .16 + .035 * i), (x + .13, .02 + .04 * i)], 1)


def m_oeil(p, a, b, papier):
    for i in range(16):
        t = TAU * i / 16
        p.trait([(.72 * math.cos(t), .72 * math.sin(t)), ((.98 - .12 * (i % 2)) * math.cos(t), (.98 - .12 * (i % 2)) * math.sin(t))], 1.2)
    p.forme([[(0, -.70), (.66, .46), (-.66, .46)]], b)
    p.forme([lisse([(-.44, .12), (0, -.16), (.44, .12), (0, .34)])], papier), p.plein(ell(0, .09, .17), a), p.plein(ell(0, .09, .08))


def m_papillon(p, a, b, papier):
    for e in (-1, 1):
        p.forme([lisse([(e * .06, -.20), (e * .50, -.66), (e * .98, -.58), (e * .84, -.08), (e * .40, .12)])], a), p.forme([lisse([(e * .06, .0), (e * .52, .06), (e * .66, .48), (e * .34, .72), (e * .08, .30)])], b)
        p.forme([ell(e * .62, -.36, .13)], papier), p.plein(ell(e * .62, -.36, .06)), p.plein(ell(e * .40, .40, .07))
        p.trait(lisse([(e * .04, -.42), (e * .14, -.72), (e * .32, -.86)], False), 1)
    p.forme([ell(0, .10, .09, .46), ell(0, -.40, .11, .12)], papier)
    for i in range(5):
        p.trait([(-.08, -.08 + i * .13), (.08, -.08 + i * .13)], .8)


def m_lune(p, a, b, papier):
    p.forme([ell(0, 0, .80, .80, 50, 310) + ell(.34, 0, .62, .62, 292, 68)], a)
    p.trait([(-.52, -.10), (-.34, -.04), (-.52, .02)], 1), p.trait(lisse([(-.44, .34), (-.30, .36), (-.20, .28)], False), 1)
    for x, y, r in ((.42, -.20, .22), (.70, .34, .13), (.24, .28, .10)):
        p.forme([[(x + r * (1 if i % 2 == 0 else .38) * math.sin(i * TAU / 10), y - r * (1 if i % 2 == 0 else .38) * math.cos(i * TAU / 10)) for i in range(10)]], b)


def m_as(p, a, b, papier):
    p.forme([[(-.58, -.88), (.58, -.88), (.58, .88), (-.58, .88)]], papier)
    p.plein(lisse([(0, -.46), (.38, .06), (.30, .30), (.04, .18), (-.04, .18), (-.30, .30), (-.38, .06)])), p.plein([(0, .05), (.14, .48), (-.14, .48)])
    for x, y in ((-.42, -.70), (.42, .70)):
        p.plein([(x, y - .13), (x + .11, y + .06), (x, y + .12), (x - .11, y + .06)], a)


def m_sablier(p, a, b, papier):
    p.forme([[(-.46, -.72), (.46, -.72), (.44, -.40), (.06, 0), (.44, .40), (.46, .72), (-.46, .72), (-.44, .40), (-.06, 0), (-.44, -.40)]], papier)
    p.plein([(-.34, -.34), (.34, -.34), (0, .0)], b), p.plein([(-.36, .68), (.36, .68), (.26, .46), (0, .30), (-.26, .46)], b), p.trait([(0, 0), (0, .5)], .8, b)
    p.forme([[(-.58, -.88), (.58, -.88), (.58, -.72), (-.58, -.72)], [(-.58, .72), (.58, .72), (.58, .88), (-.58, .88)]], a)


def m_toile(p, a, b, papier):
    for i in range(8):
        p.trait([(0, 0), (.98 * math.cos(TAU * i / 8), .98 * math.sin(TAU * i / 8))], .8)
        for R in (.25, .45, .66, .88):
            f = lambda t, k: (R * k * math.cos(TAU * t / 8), R * k * math.sin(TAU * t / 8))
            p.trait([f(i, 1), f(i + .5, .82), f(i + 1, 1)], .7)
    for i in range(8):
        t = math.radians(-60 + i * 40 + (30 if i > 3 else 0))
        p.trait([(.18, .1), (.18 + .24 * math.cos(t), .06 + .24 * math.sin(t)), (.18 + .36 * math.cos(t + .3), .10 + .36 * math.sin(t + .3))], 1.3)
    p.forme([ell(.18, .20, .16, .20), ell(.18, -.02, .10)], a), p.plein([(.12, .14), (.24, .14), (.12, .28), (.24, .28)], b)


def m_phare(p, a, b, papier):
    p.plein([(.1, -.62), (.98, -.90), (.98, -.40)], b), p.plein([(-.1, -.62), (-.98, -.90), (-.98, -.40)], b)
    p.forme([[(-.16, -.44), (.16, -.44), (.28, .62), (-.28, .62)], [(-.22, -.52), (.22, -.52), (.22, -.42), (-.22, -.42)], [(-.12, -.74), (.12, -.74), (.12, -.52), (-.12, -.52)], [(-.17, -.74), (0, -.94), (.17, -.74)]], papier)
    for i in range(3):
        u, v = -.30 + i * .32, .17 + .034 * i
        p.plein([(-v, u), (v, u), (v + .018, u + .16), (-v - .018, u + .16)], a)
    p.forme([lisse([(-.80, .78), (-.40, .58), (0, .64), (.44, .56), (.82, .80), (0, .92)])], a)


def m_boussole(p, a, b, papier):
    p.forme([ell(0, 0, .78)], papier), p.trait(ell(0, 0, .62), .8)
    for i in range(24):
        t = TAU * i / 24
        p.trait([(.66 * math.cos(t), .66 * math.sin(t)), (.75 * math.cos(t), .75 * math.sin(t))], .8)
    for i, R in ((1, .5), (3, .5), (5, .5), (7, .5), (0, .95), (2, .95), (4, .95), (6, .95)):
        t = TAU * i / 8
        f = lambda r, u: (r * math.cos(t + u), r * math.sin(t + u))
        p.forme([[f(R, 0), f(.17, .78), (0, 0), f(.17, -.78)]], a), p.plein([f(R, 0), f(.17, .78), (0, 0)], b)


def m_cle(p, a, b, papier):
    p.forme([ell(0, -.58, .30), ell(-.24, -.42, .16), ell(.24, -.42, .16), [(-.07, -.35), (.07, -.35), (.07, .88), (-.07, .88)], [(.05, .50), (.36, .50), (.36, .60), (.22, .60), (.22, .68), (.40, .68), (.40, .82), (.05, .82)]], a)
    p.plein(lisse([(0, -.40), (.15, -.60), (.07, -.72), (0, -.66), (-.07, -.72), (-.15, -.60)]), papier)


def m_bougie(p, a, b, papier):
    p.forme([[(-.22, -.20), (.22, -.20), (.22, .70), (-.22, .70)], lisse([(-.24, -.24), (.24, -.24), (.26, .10), (.18, .22), (.10, .02), (0, .30), (-.10, .04), (-.20, .14)]), lisse([(-.56, .70), (.56, .70), (.40, .90), (-.40, .90)])], papier)
    p.forme([lisse([(0, -.94), (.18, -.56), (.10, -.30), (-.10, -.30), (-.18, -.56)])], a), p.plein(lisse([(0, -.66), (.08, -.46), (0, -.32), (-.08, -.46)]), b)
    p.trait([(0, -.34), (0, -.20)], 1)


def m_scarabee(p, a, b, papier):
    for e in (-1, 1):
        for y, u, v in ((-.18, -.46, -.62), (.12, .14, .30), (.40, .62, .84)):
            p.trait([(e * .30, y), (e * .66, u), (e * .82, v)], 2)
        p.forme([lisse([(0, -.16), (e * .40, -.10), (e * .44, .40), (e * .10, .82), (0, .84)])], a)
    p.forme([lisse([(-.40, -.16), (-.30, -.46), (.30, -.46), (.40, -.16), (0, -.08)])], b), p.forme([ell(0, -.56, .18, .15)], a)
    p.trait([(-.10, -.68), (-.22, -.92)], 1.4), p.trait([(.10, -.68), (.22, -.92)], 1.4), p.trait([(0, -.1), (0, .84)], 1)


def m_main(p, a, b, papier):
    """A hand of steel."""
    p.forme([[(-.30, .10), (.32, .10), (.26, .60), (-.24, .60)]], papier), p.forme([[(-.20, .64), (.22, .64), (.26, .94), (-.24, .94)]], a)
    for i, (x, h) in enumerate(((-.24, .50), (-.07, .66), (.10, .62), (.27, .44))):
        for j in range(3):
            z = .06 - h * (.36 * j)
            p.forme([[(x - .06, z), (x + .06, z), (x + .05, z - h * .28), (x - .05, z - h * .28)]], papier if j != 1 else a)
    p.forme([[(.34, .40), (.44, .46), (.72, .10), (.62, .02)]], papier), p.forme([ell(0, .34, .15)], b), p.trait([(-.05, .34), (.05, .34)], 1), p.trait([(0, .29), (0, .39)], 1)


MOTIFS = [m_crane, m_ancre, m_rose, m_poignard, m_hirondelle, m_serpent, m_coeur, m_oeil, m_papillon, m_lune, m_as, m_sablier, m_toile, m_phare, m_boussole, m_cle, m_bougie, m_scarabee, m_main]


def pochette(im, d, k, N, r):
    """The sleeve of a record: twelve ways, never the same colours."""
    from etals import police
    p = r.choice([("#f2e6c9", "#d8432a", "#1c2b45", "#e9a92f"), ("#101424", "#ff4f7b", "#37c8d8", "#f7d154"), ("#e2572b", "#f6e4bd", "#3a1626", "#f0a43a"), ("#1f5a55", "#f1d9a0", "#e4683a", "#0c2326"), ("#ecebe6", "#1a1a1c", "#c92a2a", "#8d8f93"),
                  ("#3b1c5a", "#ff9a3c", "#e83f6f", "#f5e6c8"), ("#d9c7a8", "#5b2b1d", "#2f6f73", "#c9822e"), ("#0d0d0f", "#e8e4da", "#b9892e", "#59606a"), ("#7fb7be", "#f4efe1", "#c43b2f", "#19324a"), ("#f1b2a5", "#7c1f3a", "#fff3e0", "#2f3b6b")])
    im.paste(p[0], (0, 0, N, N))
    q, f = N / 512, k % 12
    E = lambda x, y, R, c, w=0: d.ellipse(((x - R) * q, (y - R) * q, (x + R) * q, (y + R) * q), None if w else c, c if w else None, int(w * q))
    if f == 0:
        for i in range(9, 0, -1):
            E(256, 330, i * 34, p[1 + i % 3])
    elif f == 1:
        E(256, 250, 170, p[1])
        for i in range(7):
            d.rectangle((0, (250 + i * 26) * q, N, (256 + i * 28 + i * 2) * q), p[0])
        d.rectangle((0, 440 * q, N, N), p[2])
    elif f == 2:
        for i in range(11):
            for j in range(11):
                E(26 + i * 46, 26 + j * 46, 4 + 19 * abs(math.sin(i * .5 + j * .33 + k)), p[1 + (i + j) % 2])
    elif f == 3:
        for i in range(14):
            d.line([(x * q, (120 + i * 26 + 50 * math.sin(x / 70 + i * .22 + k)) * q) for x in range(-10, 530, 8)], p[1 + i % 3], int(13 * q), "curve")
    elif f == 4:
        for j in range(5):
            for i in range(5):
                x, y, c = i * 102, j * 102, r.sample(p[1:], 2)
                d.pieslice((x * q - 102 * q * (r.random() < .5), y * q, (x + 204) * q, (y + 204) * q), 180, 270, c[0]) if (i + j) % 2 else d.polygon([(x * q, y * q), ((x + 102) * q, y * q), (x * q, (y + 102) * q)], c[1])
    elif f == 5:
        for _ in range(5):
            x, y, R = r.uniform(80, 430), r.uniform(80, 430), r.uniform(70, 150)
            d.polygon(lisse([((x + R * r.uniform(.6, 1.2) * math.cos(TAU * i / 7)) * q, (y + R * r.uniform(.6, 1.2) * math.sin(TAU * i / 7)) * q) for i in range(7)]), r.choice(p[1:]))
    elif f == 6:
        E(370, 130, 66, p[1])
        for j in range(3):
            x = -10
            while x < 512:
                w, h = r.uniform(40, 90), r.uniform(80, 300) * (1 - j * .22)
                d.rectangle((x * q, (512 - h) * q, (x + w) * q, N), p[(3, 2, 1)[j]])
                for _ in range(int(h / 26)):
                    a, b = x + r.uniform(8, w - 12), 512 - r.uniform(10, h - 14)
                    d.rectangle((a * q, b * q, (a + 7) * q, (b + 10) * q), p[0])
                x += w + 4
    elif f == 7:
        for j in range(-1, 7):
            for i in range(-1, 7):
                x, y, s = i * 90 + 45 * (j % 2), j * 78, 45
                top, g, dr = [(x, y), (x + s, y + 26), (x, y + 52), (x - s, y + 26)], [(x - s, y + 26), (x, y + 52), (x, y + 104), (x - s, y + 78)], [(x + s, y + 26), (x, y + 52), (x, y + 104), (x + s, y + 78)]
                for poly, c in ((top, p[1]), (g, p[2]), (dr, p[3])):
                    d.polygon([(u * q, v * q) for u, v in poly], c)
    elif f == 8:
        r.choice(MOTIFS)(Plume(d, N / 2, N * .54, N * .40, p[2], .035), p[1], p[3], p[0])
    elif f == 9:
        for i in range(32):
            if i % 2:
                d.polygon([(N / 2, N * .56), (N / 2 + N * math.cos(TAU * i / 32), N * .56 + N * math.sin(TAU * i / 32)), (N / 2 + N * math.cos(TAU * (i + 1) / 32), N * .56 + N * math.sin(TAU * (i + 1) / 32))], p[1])
        E(256, 287, 96, p[2]), E(256, 287, 60, p[3]), E(256, 287, 20, p[0])
    elif f == 10:
        # A face in profile, cut from paper.
        t = [(150, 520), (170, 410), (120, 330), (130, 200), (220, 120), (330, 130), (370, 200), (368, 240), (405, 300), (372, 316), (378, 345), (362, 360), (366, 392), (330, 410), (290, 405), (300, 520)]
        for i, c in enumerate((p[3], p[2], p[1])):
            d.polygon([((x + 50 - i * 45) * q, (y + 10) * q) for x, y in lisse(t, n=5)], c)
        E(330, 80, 34, p[1])
    else:
        for i in range(9):
            a = 24 + i * 27
            d.rectangle((a * q, a * q, (512 - a) * q, (512 - a) * q), p[i % 4])
    mot = ("NUIT NEUVE", "FACE A", "33 TOURS", "VOLUME 4", "STÉRÉO", "LENTO", "MINUIT DIX", "ÉCHOS", "LA PLUIE", "ORBITES", "DOUBLE SIX", "SEL GRIS", "EN DIRECT", "VERTIGES", "LE 9e QUAI", "BASSE FIDÉLITÉ")[k % 16]
    haut = k % 3 != 1
    d.rectangle((0, 0 if haut else 446 * q, N, (66 if haut else 512) * q), p[0]), d.text((22 * q, (34 if haut else 480) * q), mot, p[2], police(("ariblk", "impact", "georgiab", "bahnschrift")[k % 4], 44 * q), anchor="lm")


def tete(d, q, x, y, coupe, peau, cheveu):
    """A head in profile in a barber's bill, one cut to each."""
    P = lambda t: [((x + u * 62) * q, (y + v * 62) * q) for u, v in t]
    d.polygon(P(lisse([(-.55, .30), (-.62, -.30), (-.20, -.86), (.36, -.80), (.60, -.40), (.58, -.16), (.80, .14), (.62, .22), (.64, .44), (.50, .68), (.10, .66), (.0, 1.1), (-.55, 1.1)], n=5)), peau)
    c = [[(-.70, .10), (-.74, -.5), (-.3, -1.05), (.4, -1.08), (.78, -.74), (.52, -.52), (-.02, -.50), (-.12, -.05), (-.36, .02)], [(-.62, -.2), (-.5, -.9), (.1, -1.35), (.9, -1.25), (.66, -.70), (.1, -.66), (-.2, -.4)],
         [(-.84, .9), (-.90, -.3), (-.4, -1.0), (.3, -1.02), (.62, -.6), (.2, -.62), (-.05, -.1), (-.18, .5), (-.4, 1.0)], [(-.62, -.10), (-.60, -.62), (-.2, -.96), (.36, -.92), (.62, -.56), (.2, -.62), (-.24, -.40)]][coupe % 4]
    d.polygon(P(lisse(c, n=5)), cheveu)
    if coupe % 2:
        d.polygon(P(lisse([(-.18, .02), (.10, .30), (.44, .30), (.72, .36), (.62, .86), (.30, 1.05), (-.05, .7)], n=5)), cheveu)
    d.ellipse([(x - 22) * q, (y - 8) * q, (x - 8) * q, (y + 16) * q], peau, cheveu, int(2 * q)), d.line(P([(.36, -.18), (.52, -.16)]), cheveu, int(5 * q))


def planches(chemin):
    """Sixty-four pictures, eight by eight: 0 to 23 tattoo flash, 24 to 55 sleeves, then bills, plans and labels."""
    from PIL import Image, ImageDraw
    from etals import police
    N, tout = 512, Image.new("RGB", (2048, 2048))
    for k in range(64):
        r = random.Random(k * 17 + 3)
        im = Image.new("RGB", (N, N), "#efe3c6")
        d = ImageDraw.Draw(im)
        T = lambda x, y, mot, t, c="#1a1512", nom="impact", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
        if k < 24:
            papier = ("#efe3c6", "#f4efe4", "#e2cda0", "#15151a")[(k * 7 // 3) % 4]
            encre = "#17130f" if papier != "#15151a" else "#f1e6d0"
            im.paste(papier, (0, 0, N, N)), d.rectangle((14, 14, N - 15, N - 15), None, encre, 4)
            col = lambda: r.sample(["#b3241c", "#2f6b4a", "#d9992b", "#2b5574", "#8c2f4a", "#c9602c"], 2)
            m = lambda i, x, y, e, a=0: MOTIFS[(k + i) % 19](Plume(d, x, y, e, encre, .042, a), *col(), papier)
            if k % 3 == 0:
                m(0, 256, 256, 215)
            elif k % 3 == 1:
                m(0, 180, 200, 158), m(5, 395, 390, 96), m(9, 400, 120, 82), m(13, 110, 425, 72)
            else:
                for i in range(4):
                    m(i * 5, 138 + i % 2 * 236, 138 + i // 2 * 236, 104, r.uniform(-9, 9))
        elif k < 56:
            pochette(im, d, k - 24, N, r)
        elif k == 56:
            d.rectangle((14, 14, 497, 497), None, "#7a1218", 8), T(256, 60, "NOS COUPES", 62, "#7a1218")
            for i in range(6):
                tete(d, 1, 100 + i % 3 * 155, 185 + i // 3 * 195, i, ("#c98f68", "#8a5637", "#e2b48c")[i % 3], ("#2a1710", "#17130f", "#8a4a1c")[i // 2])
        elif k == 57:
            im.paste("#12281f", (0, 0, N, N)), d.rectangle((14, 14, 497, 497), None, "#e3b858", 5), T(256, 66, "TARIFS", 74, "#e3b858", "georgiab")
            for i, (a, b) in enumerate((("Coupe", 18), ("Barbe", 12), ("Rasage", 15), ("Taille", 9), ("Teinture", 24))):
                T(50, 155 + i * 70, a, 50, "#f3efe6", "georgiab", "lm"), T(462, 155 + i * 70, str(b), 50, "#e3b858", "georgiab", "rm"), d.line([(300, 170 + i * 70), (385, 170 + i * 70)], "#7f8d76", 3)
        elif k == 58:
            # Plan of a machine that flies.
            im.paste("#14406b", (0, 0, N, N))
            for i in range(0, N, 32):
                d.line([(i, 0), (i, N)], "#1f5384", 1), d.line([(0, i), (N, i)], "#1f5384", 1)
            for x, y in ((120, 120), (392, 120), (120, 392), (392, 392)):
                d.line([(256, 256), (x, y)], "#dcecf7", 16), d.line([(256, 256), (x, y)], "#14406b", 9), d.ellipse((x - 78, y - 78, x + 78, y + 78), None, "#dcecf7", 4), d.ellipse((x - 14, y - 14, x + 14, y + 14), "#14406b", "#dcecf7", 4), d.line([(x - 70, y - 20), (x + 70, y + 20)], "#dcecf7", 6)
            d.rounded_rectangle((196, 176, 316, 336), 26, "#14406b", "#dcecf7", 5), d.ellipse((232, 200, 280, 248), None, "#dcecf7", 5), d.line([(30, 486), (482, 486)], "#dcecf7", 3), T(256, 256 + 40, "1:4", 34, "#dcecf7", "bahnschrift")
        elif k == 59:
            im.paste("#c9a06a", (0, 0, N, N)), d.rectangle((0, 330, N, N), "#c22a20"), T(256, 420, "VIS 4×40", 120, "#fff4dc")
            for i in range(5):
                x = 86 + i * 85
                d.polygon([(x - 30, 60), (x + 30, 60), (x + 11, 92), (x + 11, 250), (x, 288), (x - 11, 250), (x - 11, 92)], "#4a4d52")
                for j in range(8):
                    d.line([(x - 17, 122 + j * 19), (x + 17, 112 + j * 19)], "#d5d8da", 6)
        elif k == 60:
            im.paste("#f1efe8", (0, 0, N, N))
            for i, c in enumerate(("#b3241c", "#e0a021", "#2f6b4a", "#2b5574", "#7a2f52")):
                d.rectangle((i * 103, 0, i * 103 + 103, 300), c), d.ellipse((i * 103 + 8, 250, i * 103 + 90, 350 + 25 * (i % 3)), c)
            T(256, 440, "PEINTURE", 104, "#1c1c20")
        elif k == 61:
            im.paste("#e8b52a", (0, 0, N, N)), d.polygon([(256, 40), (420, 320), (92, 320)], "#1a1a1a"), d.polygon([(256, 92), (372, 296), (140, 296)], "#e8b52a")
            d.polygon([(270, 130), (218, 222), (252, 222), (238, 284), (298, 192), (262, 192)], "#1a1a1a"), T(256, 378, "HAUTE TENSION", 72), T(256, 456, "COUPER LE COURANT", 48)
        elif k == 62:
            im.paste("#0d4a33", (0, 0, N, N))
            for _ in range(46):
                x, y = r.randrange(1, 31) * 16, r.randrange(1, 31) * 16
                q = [(x, y), (x + r.choice((-1, 1)) * 48, y)]
                q.append((q[1][0] + 32, y + 32)), q.append((q[2][0], y + 32 + r.randrange(2, 9) * 16))
                d.line(q, "#2f8a5c", 5), d.ellipse((x - 7, y - 7, x + 7, y + 7), "#d9b44a")
            for x, y, w, h in ((150, 150, 150, 150), (350, 90, 90, 60), (340, 330, 120, 80), (70, 370, 110, 60)):
                d.rectangle((x, y, x + w, y + h), "#121417")
                for i in range(int(w / 16)):
                    d.rectangle((x + 5 + i * 16, y - 10, x + 11 + i * 16, y), "#cfd3d4"), d.rectangle((x + 5 + i * 16, y + h, x + 11 + i * 16, y + h + 10), "#cfd3d4")
        else:
            # The label in the middle of a record.
            im.paste("#d8432a", (0, 0, N, N)), d.ellipse((60, 60, 452, 452), "#f2e6c9"), T(256, 160, "FACE A", 62), T(256, 370, "33 TOURS", 50)
        tout.paste(im.resize((256, 256), Image.LANCZOS), (k % 8 * 256, k // 8 * 256))
    tout.save(chemin)


def petit(im, d, k):
    """The four small signs, then four bills of the street."""
    from etals import police
    N = 512
    T = lambda x, y, mot, t, c, nom="impact", a="mm": d.text((x, y), mot, c, police(nom, t), anchor=a)
    if k < 4:
        fond, encre = NOMS[k][:2]
        im.paste(fond, (0, 0, N, N)), d.rectangle((14, 14, N - 15, N - 15), None, encre, 8)
    if k == 0:
        # Scissors and razor crossed over a moustache.
        for e in (-1, 1):
            p = Plume(d, 256, 172, 150, encre, .05, e * 32)
            p.plein([(-.05, .30), (.05, .30), (.03, -.90), (-.03, -.80)]), p.trait(ell(e * .10, .56, .17, .24), 2.2)
        d.ellipse((246, 162, 266, 182), fond)
        for e in (-1, 1):
            Plume(d, 256, 350, 175, encre).plein(lisse([(0, -.10), (e * .24, -.24), (e * .52, -.02), (e * .92, -.24), (e * .80, .18), (e * .36, .26), (0, .10)]))
        T(256, 447, "COUPE · BARBE", 46, encre, "georgiab")
    elif k == 1:
        m_rose(Plume(d, 350, 300, 105, "#0d0d10", .05), "#ff3b3b", "#2f6b4a", "#f1e6d0"), m_crane(Plume(d, 220, 205, 160, "#0d0d10", .05), "#ff3b3b", "#2f6b4a", "#f1e6d0"), T(256, 440, "TATOUAGE", 98, encre)
    elif k == 2:
        d.ellipse((86, 40, 426, 380), "#141016")
        for R in range(76, 168, 9):
            d.ellipse((256 - R, 210 - R, 256 + R, 210 + R), None, "#3a323e", 2)
        d.ellipse((192, 146, 320, 274), "#d8432a"), d.ellipse((246, 200, 266, 220), fond), d.line([(440, 60), (440, 240), (352, 306)], encre, 14, "curve"), d.polygon([(362, 282), (376, 304), (334, 330), (322, 312)], encre), T(256, 440, "VINYLES", 104, encre)
    elif k == 3:
        for a in (-45, 45):
            p = Plume(d, 256, 200, 175, encre, .05, a)
            if a < 0:
                p.plein([(-.09, -.6), (.09, -.6), (.09, .7), (-.09, .7)]), p.plein(ell(0, -.72, .27, a0=-60, a1=240) + [(-.11, -.66), (.11, -.66)]), p.plein(ell(0, .76, .20)), p.plein(ell(0, .76, .10), fond)
            else:
                p.plein([(-.07, -.5), (.07, -.5), (.10, .95), (-.10, .95)]), p.plein([(-.42, -.86), (.30, -.86), (.46, -.62), (.30, -.50), (-.42, -.50)])
        T(256, 435, "ON RÉPARE", 92, encre)
    elif k == 4:
        # Concert.
        im.paste("#191030", (0, 0, N, N))
        for i in range(8, 0, -1):
            d.ellipse((256 - i * 30, 300 - i * 25, 256 + i * 30, 300 + i * 25), ("#ff5a3c", "#ffb03a", "#e8327c", "#5a2a9a")[i % 4])
        d.rectangle((0, 330, N, N), "#191030")
        for i in range(17):
            h = 26 + 74 * abs(math.sin(i * 1.7)) * (1 - abs(i - 8) / 14)
            d.rounded_rectangle((26 + i * 27.5, 330 - h, 44 + i * 27.5, 330 + 4), 6, "#191030")
        T(256, 52, "SAMEDI 21 H", 66, "#ffd9a0"), T(256, 390, "GRAND BAL", 100, "#ffb03a"), T(256, 468, "PONT 14 · ENTRÉE 6", 46, "#f4e6ff", "bahnschrift")
    elif k == 5:
        # A cat is lost.
        im.paste("#f3efe4", (0, 0, N, N)), T(256, 62, "CHAT PERDU", 100, "#b3201a")
        d.rectangle((96, 122, 416, 366), "#8fa9b0")
        d.polygon(lisse([(170, 366), (178, 300), (206, 262), (306, 262), (334, 300), (342, 366)]), "#2b2623")
        d.polygon([(188, 196), (192, 134), (234, 170)], "#2b2623"), d.polygon([(324, 196), (320, 134), (278, 170)], "#2b2623"), d.ellipse((184, 158, 328, 286), "#2b2623")
        for x in (224, 288):
            d.ellipse((x - 18, 204, x + 18, 236), "#d8c43a"), d.ellipse((x - 5, 205, x + 5, 235), "#101010")
        d.polygon([(248, 244), (264, 244), (256, 254)], "#d98a8a")
        for e in (-1, 1):
            for j in range(3):
                d.line([(256 + e * 20, 254 + j * 4), (256 + e * 86, 244 + j * 13)], "#efe9dc", 2)
        T(256, 402, "répond au nom de Boulon", 32, "#1c1c1c", "georgiab"), T(256, 456, "RÉCOMPENSE", 56, "#1c1c1c", "ariblk")
    elif k == 6:
        # An advertisement for a lift.
        im.paste("#f0b42c", (0, 0, N, N)), d.polygon([(0, 512), (0, 370), (512, 240), (512, 512)], "#1d6a72")
        d.rounded_rectangle((296, 60, 446, 330), 40, "#f6efdc", "#1b1d22", 8), d.line([(371, 0), (371, 60)], "#1b1d22", 10), d.rectangle((318, 110, 364, 300), "#7fc2cc"), d.rectangle((378, 110, 424, 300), "#7fc2cc")
        T(30, 90, "MONTEZ", 84, "#1b1d22", "impact", "lm"), T(30, 178, "PLUS", 84, "#1b1d22", "impact", "lm"), T(30, 266, "HAUT", 84, "#c2301c", "impact", "lm"), T(256, 420, "300 étages en 1 min", 44, "#fff4dc", "georgiab"), T(256, 474, "ASCENSEURS DU PORT", 32, "#f0b42c", "ariblk")
    elif k == 7:
        # Plan of the lines.
        im.paste("#f4f1e8", (0, 0, N, N)), d.rectangle((0, 0, N, 70), "#17324a"), T(256, 35, "PLAN DES LIGNES", 52, "#f4f1e8")
        for q, c in (([(30, 130), (170, 130), (300, 260), (300, 420), (360, 480), (490, 480)], "#c9302c"), ([(40, 440), (150, 440), (330, 260), (480, 260)], "#2b6fb0"), ([(90, 95), (90, 340), (200, 450), (330, 450), (420, 360), (420, 100)], "#2f8a4c"), ([(30, 230), (220, 230), (290, 160), (490, 160)], "#e0982a")):
            d.line(q, c, 13, "curve")
            for (a, b), (u, v) in zip(q, q[1:]):
                for t in (.25, .75):
                    x, y = a + (u - a) * t, b + (v - b) * t
                    d.ellipse((x - 8, y - 8, x + 8, y + 8), "#fff", "#1b1d22", 3)
        for x, y in ((315, 275), (90, 230), (300, 160), (420, 260), (90, 130)):
            d.ellipse((x - 15, y - 15, x + 15, y + 15), "#fff", "#1b1d22", 5)



# ---------------------------------------------------------------- in Blender

def modeler(o):
    import bpy
    from mathutils import Matrix, Vector
    import etals_table as T
    tmp, objet, boite, tourne, tole, barre, bloc, boule, boules, matiere, M_, mur, comptoir, ardoise, suspension, cables, corps, teinte = (o[n] for n in "tmp objet boite tourne tole barre bloc boule boules matiere M mur comptoir ardoise suspension cables corps teinte".split())
    BLANC, NOIR, INOX, BOIS, SOMBRE, VIVES = (o[n] for n in "BLANC NOIR INOX BOIS SOMBRE VIVES".split())
    LAITON, CUIVRE, ACAJOU = (.75, .52, .20), (.72, .30, .14), (.17, .055, .025)
    FEUILLES = os.path.join(tmp, "rue.png")
    faites = []

    # ---- Tools of these four trades.
    def M(n):
        """The matters of the others, and four more: tubes of light that keep their colour, leather, mirrors, thin glass."""
        if n == "tube":
            m = matiere(n, brille=2.4)
            # (Black but for its light, or the lamps of the ceiling wash it out.)
            b = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            for l in b.links:
                m.node_tree.links.remove(l)
            b.default_value = (0, 0, 0, 1)
            return m
        if n == "cuir":
            return matiere(n, .36)
        if n == "miroir":
            return matiere(n, .02, 1.0)
        if n in ("vitre", "globe"):
            m = matiere(n, .04, brille=.9 if n == "globe" else 0)
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = .45 if n == "globe" else .11
            return m
        return M_(n)

    def en(a, n):
        a.data.materials[0] = M(n)
        return a

    def garde(cle, fait):
        """A mesh made once for each picture (`boules` is emptied between them)."""
        if cle not in boules:
            boules[cle] = fait()
        return boules[cle]

    def cyl(x, y, z, R, h, c, mat="laque", n=28):
        e = min(R, h) * .12
        return objet(garde(("cyl", round(R, 4), round(h, 4), mat, n), lambda: tourne([(R - e, 0), (R, e), (R, h - e), (R - e, h)], [mat], n)), (x, y, z), c)

    def disque(x, y, z, R, ep, c, mat="laque", n=36):
        """Round and flat, its face to the street."""
        a = cyl(x, y, z, R, ep, c, mat, n)
        a.rotation_euler = (math.pi / 2, 0, 0)
        return a

    def boul(x, y, z, R, c, mat="laque"):
        """A ball, or an egg if R is three."""
        return objet(boule(.1, mat), (x, y, z), c, scale=tuple(k * 10 for k in (R if isinstance(R, tuple) else (R, R, R))))

    def fil(pts, R=.01, c=NOIR, mat="laque", doux=True, ferme=False):
        """A tube along these points."""
        cu = bpy.data.curves.new("f", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", R, 3, True, 6
        sp = cu.splines.new("NURBS" if doux else "POLY")
        sp.points.add(len(pts) - 1)
        for a, b in zip(sp.points, pts):
            a.co = (*b, 1)
        sp.use_cyclic_u = ferme
        if doux:
            sp.order_u, sp.use_endpoint_u = 3, not ferme
        cu.materials.append(M(mat))
        return objet(cu, (0, 0, 0), c)

    def anneau(x, y, z, R, e, c, mat="chrome", rz=None):
        return fil([(x + R * math.cos(TAU * i / 32), y, z + (rz or R) * math.sin(TAU * i / 32)) for i in range(32)], e, c, mat, False, True)

    def decoupe(contours, x, y, z, ep, c, mat="metal", a=0.0, e=1.0, biseau=.0015):
        """A sheet cut to an outline (and its holes), standing, its face to the street, turned by `a` degrees."""
        cu = bpy.data.curves.new("d", "CURVE")
        cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", ep / 2, biseau, 1
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
        for q in contours:
            sp = cu.splines.new("POLY")
            sp.points.add(len(q) - 1)
            for p, (u, v) in zip(sp.points, q):
                p.co = ((u * k - v * s) * e, (u * s + v * k) * e, 0, 1)
            sp.use_cyclic_u = True
        cu.materials.append(M(mat))
        return objet(cu, (x, y, z), c, tilt=math.pi / 2)

    def mots(txt, x, y, z, t, c, mat="tube", nom="georgiab", trait=.007):
        """Words: a tube of light along their outline, or solid letters where `trait` is 0."""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.align_x = txt, t, "CENTER"
        cu.font = bpy.data.fonts.load(f"C:/Windows/Fonts/{nom}.ttf", check_existing=True)
        if trait:
            cu.fill_mode, cu.bevel_depth, cu.bevel_resolution = "NONE", trait, 2
        else:
            cu.extrude, cu.bevel_depth = .012, .002
        cu.materials.append(M(mat))
        return objet(cu, (x, y, z), c, tilt=math.pi / 2)

    def groupe(fait, x=0, y=0, z=0, turn=0.0, tilt=0.0, roule=0.0, e=1.0):
        """What `fait` puts round the origin, moved there as one thing."""
        tous = bpy.context.scene.collection.objects
        n = len(tous)
        fait()
        T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roule, 4, "Y") @ Matrix.Scale(e, 4)
        for a in tous[n:]:
            a.matrix_basis = T @ a.matrix_basis

    def feuille(k, x, y, z, w, h, brille=0.0, penche=0.0, ep=.004, recul=0.0):
        """One of the sixty-four pictures (`planches`), its foot there."""
        if not faites:
            subprocess.run([os.environ["ETALS_PYTHON"], "-W", "ignore", os.path.abspath(__file__), FEUILLES], check=True)
            faites.append(1)
        m = matiere(f"rue{brille}", .45, etiquette=True, brille=brille)
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image = bpy.data.images.load(FEUILLES, check_existing=True)
        me = boite(w, ep, h, "mat", 0)
        me.materials[0] = m
        a = objet(me, (x + w / 2, y, z), BLANC, k)
        a.rotation_euler = (recul, penche, 0)
        return a

    def chevalet(k, x, y, w, z=.50, h=None):
        """The same on a small easel, which stands at `z`."""
        for u, v in ((.12, .02), (.88, .02), (.5, .10)):
            barre((x + w * u, y + v, z), (x + w * .5 + (u - .5) * w * .35, y + .035, z + w * 1.12), .007, ACAJOU, "bois")
        barre((x + w * .05, y - .008, z + .035), (x + w * .95, y - .008, z + .035), .007, ACAJOU, "bois"), feuille(k, x, y, z + .042, w, h or w, recul=-.05)

    def signe(k, x, y, z, w):
        """The same picture in a frame that hangs."""
        bloc(x - .02, x + w + .02, y, y + .03, z - .02, z + w + .02, SOMBRE, "bois"), feuille(k, x, y - .005, z, w, w)

    def coussin(x, y, z, w, d, h, c, mat="cuir", dur=.45):
        """Upholstery: a box that has been blown up."""
        p = lambda v: math.copysign(abs(v) ** dur, v)
        def fx(s, t):
            a, b = TAU * s, math.pi * (t - .5)
            return (w / 2 * p(math.cos(a)) * p(math.cos(b)), d / 2 * p(math.sin(a)) * p(math.cos(b)), h / 2 * p(math.sin(b)))
        def fait():
            me = tole(1, 1, fx, "mat" if mat == "cuir" else mat, (36, 18))
            if mat == "cuir":
                me.materials[0] = M("cuir")
            return me
        return objet(garde(("coussin", w, d, h, mat, dur), fait), (x, y, z), c)

    def guirlande(x0, x1, y, z, creux, n, cs, R=.022):
        q = [(x0 + (x1 - x0) * i / 24, y, z - creux * 4 * (i / 24) * (1 - i / 24)) for i in range(25)]
        fil(q, .004, NOIR)
        for i in range(n):
            t = (i + .5) / n
            x, h = x0 + (x1 - x0) * t, z - creux * 4 * t * (1 - t)
            cyl(x, y, h - .028, .010, .026, NOIR, "mat", 12), boul(x, y, h - .045, (R, R, R * 1.15), cs[i % len(cs)], "neon")

    def ampoule(x, y, z, R=.045, long=1.0, corde=None, c=(1, .55, .18)):
        """A big bulb whose thread is seen."""
        prof = [(R * math.sin(math.pi * (1 - .82 * i / 14)) + .0005, -R * long * math.cos(math.pi * .82 * i / 14)) for i in range(15)]
        en(objet(tourne(prof, ["verre"], 28), (x, y, z), (1, .30, .05)), "globe"), cyl(x, y, z + R * long * .82, R * .52, R * .8, LAITON, "chrome", 20)
        fil([(x + R * .42 * math.sin(i * 1.25), y - R * .1, z - R * long * .55 + R * long * 1.2 * i / 14) for i in range(15)], .006, (1, .62, .25), "neon")
        if corde:
            barre((x, y, z + R * long), (x, y, corde), .004, NOIR)

    def personne(x, y, haut, bas, peau, cheveu, coudes, mains, barbe=None, tablier=None, turn=0.0, manches=True, lunettes=False, z=0, coupe=0, encre=False):
        """Someone who does something: elbows and hands where they are told (x aside, y to the back, z up), a face."""
        def fait():
            for e in (-1, 1):
                objet(garde(("jambe", 0), lambda: tourne([(.050, 0), (.056, .08), (.066, .44), (.088, .80), (.09, .90)], ["tissu"], 20)), (e * .095, 0, .04), bas), objet(boite(.105, .28, .09, "laque", .03), (e * .10, -.16, 0), NOIR)
            prof = [(.86, .175, .125), (.98, .165, .118), (1.10, .160, .112), (1.24, .182, .122), (1.36, .200, .118), (1.425, .196, .098), (1.465, .128, .078), (1.50, .066, .064)]
            prof = list(zip(lisse([q[:2] for q in prof], False, 6), (q[1] for q in lisse([(q[0], q[2]) for q in prof], False, 6))))
            def tronc(s, t):
                ((u, v), w), a = prof[min(round(t * 42), len(prof) - 1)], TAU * s
                pli = 1 + .022 * math.sin(a * 5 + t * 16) * (1 - t)
                return (v * pli * math.cos(a), w * pli * math.sin(a), u)
            objet(tole(1, 1, tronc, "tissu", (48, 42)), (0, 0, 0), haut)
            fil([(.062 * math.cos(TAU * i / 20), -.01 + .064 * math.sin(TAU * i / 20), 1.495 + .014 * math.sin(TAU * i / 20)) for i in range(20)], .012, tuple(k * .7 for k in haut), "tissu", True, True)
            for e, q, m in zip((-1, 1), coudes, mains):
                p, q, m = Vector((e * .172, .004, 1.392)), Vector(q), Vector(m)
                # (Skin all the way, the sleeve over it, its folds where it bends.)
                ligne = T.courbe([p, p.lerp(q, .55) + Vector((e * .008, .010, 0)), q, q.lerp(m, .55), m], 8)
                n = len(ligne) - 1 if manches else int(len(ligne) * .30)
                T.tube(ligne, lambda t: .043 - .010 * t - .009 * max(t - .75, 0) / .25, peau, "peau", 18)
                T.tube(ligne[:n], (lambda t: .056 - .013 * t + .0028 * math.sin(t * 52 + e) * math.sin(math.pi * t)) if manches else (lambda t: .056 + .004 * t), haut, "tissu", 20), boul(*p, (.060, .058, .054), haut, "tissu"), T.tube(ligne[n - 3:n], .046 if manches else .061, tuple(min(k * 1.25 + .01, 1) for k in haut), "tissu", 20)
                if encre:
                    # (Ink: a stem that winds down the arm, leaves, a few flowers.)
                    bras_ = ligne[int(len(ligne) * .42):-3]
                    T.tube([k + Vector((.016 * math.sin(i * .9), -.034 + .010 * i / len(bras_), 0)) for i, k in enumerate(bras_)], .0034, (.02, .035, .05), "mat", 6)
                    for i, k in enumerate(bras_[1::2]):
                        boul(k.x + .020 * (-1) ** i, k.y - .029 + .008 * i / len(bras_), k.z, (.011, .006, .006), ((.02, .05, .06), (.32, .03, .03), (.03, .12, .09))[i % 3], "mat")
                main_h(q, m, e, peau)
            if tablier:
                objet(tole(1, 1, lambda s, t: ((s - .5) * (.34 - .10 * t), -.135 - .02 * math.cos((s - .5) * 3) - .012 * math.sin(s * 14) * (1 - t), .55 + .78 * t), "tissu", (24, 12)), (0, 0, 0), tablier)
                bloc(-.10, .10, -.178, -.165, .98, 1.10, tuple(k * .75 for k in tablier), "tissu"), barre((-.11, -.14, 1.32), (-.06, -.02, 1.49), .009, tablier, "tissu"), barre((.11, -.14, 1.32), (.06, -.02, 1.49), .009, tablier, "tissu")
            # A collar, its points, the buttons under it.
            for e in (-1, 1):
                T.tube(T.courbe([(e * .054, .045, 1.505), (e * .070, -.025, 1.492), (e * .048, -.082, 1.462), (e * .012, -.112, 1.425)], 6), lambda t: .012 + .004 * t, tuple(min(k * 1.2 + .008, 1) for k in haut), "tissu", 10)
            for i in range(0 if tablier else 5):
                boul(0, -.122 - .004 * (i % 2), 1.36 - i * .085, (.007, .004, .007), (.62, .58, .50))
            visage(0, -.01, 1.635, peau, cheveu, barbe, coupe, lunettes)
            T.tube([(0, .010, 1.44), (0, .004, 1.50), (0, .004, 1.58)], lambda t: .058 - .010 * t, peau, "peau", 24)
        groupe(fait, x, y, z, turn)

    def tete_(phi, h, plus=0.0, fin=0.0):
        """A point of a head round the origin: `phi` from its nose, `h` its height (-.121 to .129), `plus` outwards. `fin`: a finer jaw."""
        q = (h - .004) / .125
        c = max(1 - q * q, 0) ** .5
        bas = max(-q - .05, 0)
        w, d = (.078 * (1 - (.20 + .10 * fin) * bas ** 1.4) * c ** .92 + plus), (.097 * c ** .92 * (1 - .10 * bas) + plus)
        u, y = w * math.sin(phi), -d * math.cos(phi)
        if math.cos(phi) > 0 and plus < .02:
            G = lambda a, a0, sa, z0, sz: math.exp(-((a - a0) / sa) ** 2 - ((h - z0) / sz) ** 2)
            v = abs(u)
            y -= .021 * G(u, 0, .0095, -.022, .015) + .012 * G(u, 0, .0085, .004, .020) + .006 * G(v, .012, .006, -.030, .007) + .004 * G(v, .030, .020, .037, .009) + .005 * G(v, .042, .018, -.020, .018) + .007 * G(u, 0, .026, -.058, .015) + .010 * G(u, 0, .020, -.100, .014) - .009 * G(v, .032, .014, .013, .011) - .003 * G(u, 0, .020, -.078, .006)
        return Vector((u, y, h))

    def meches(cheveu, n, long, gonfle=lambda phi, t: .010, onde=0.0, R=.0085, raie=.02, saut=lambda phi: False):
        """Hair, lock by lock from the parting: `long(phi)`, how low each comes."""
        for k in range(n):
            phi = math.pi * (2 * (k + .5) / n - 1)
            if saut(phi):
                continue
            z1, pts, g = long(phi), [], k * 2.4
            m = 14
            for i in range(m + 1):
                t = i / m
                z = .128 + (z1 - .128) * (t ** 1.7 if z1 > -.04 else t ** 1.35)
                e = gonfle(phi, t) + .0022 * (k % 3)
                p = tete_(phi, max(z, .0), max(e, .003) if z > .02 else max(e, .021))
                if z < 0:
                    p.z = z
                    p.x += onde * math.sin(-z * 42 + g * .3) + .10 * z * -math.sin(phi) * .6
                    p.y += onde * .6 * math.cos(-z * 38 + g * .3)
                p.x += raie * (1 - t) ** 2
                pts.append(tuple(p))
            s = .80 + .38 * ((k * 7) % 5) / 4
            T.tube(T.courbe(pts, 3), lambda t: R * min(.55 + t * 3, 1) * (1 - .82 * max(t - .72, 0) / .28), tuple(min(q * s, 1) for q in cheveu), "mat", 8)

    def coiffure(coupe, cheveu):
        """0: short; 1: swept up; 2: a bun; 5: long, in waves; 6: cut square, a fringe; 7: a cloud of curls; 8: a crest; 9: two buns; 10: ringlets on one side."""
        pres = lambda f, plus: objet(tole(1, 1, lambda s, t: tete_(TAU * (s - .5), f(TAU * (s - .5)) + (.1289 - f(TAU * (s - .5))) * t, plus), "mat", (60, 14)), (0, 0, 0), tuple(k * .72 for k in cheveu))
        # (Where the hair begins: over the brow, before the ear, on the nape.)
        lisiere = lambda phi: .082 - .072 * min(max(abs(phi) - .55, 0) / .55, 1) ** 1.5 - .062 * min(max(abs(phi) - 1.55, 0) / .8, 1)
        if coupe == 0:
            pres(lisiere, .006), meches(cheveu, 54, lambda phi: lisiere(phi) - .002, lambda phi, t: .009 + .007 * (1 - t))
        elif coupe == 1:
            pres(lisiere, .005), meches(cheveu, 60, lambda phi: lisiere(phi) + (.012 if abs(phi) < .8 else 0), lambda phi, t: .009 + .030 * max(math.cos(phi), 0) ** 1.5 * math.sin(math.pi * min(t + .15, 1)) ** .8, R=.0095)
        elif coupe in (2, 9):
            pres(lisiere, .006), meches(cheveu, 60, lambda phi: lisiere(phi) - .004, lambda phi, t: .009)
            for u, h, R in (((0, .146, .046),) if coupe == 2 else ((-.062, .135, .036), (.062, .135, .036))):
                boul(u, .02, h, (R, R, R * .85), tuple(k * .8 for k in cheveu), "mat")
                for k in range(5):
                    T.tube([(u + R * .98 * math.cos(TAU * i / 20) * math.cos(k * .55 - 1.1), .02 + R * .98 * math.sin(TAU * i / 20), h + R * .85 * math.sin(k * .55 - 1.1) + .010 * math.cos(TAU * i / 20)) for i in range(21)], .0065, tuple(min(q * (.9 + .12 * (k % 3)), 1) for q in cheveu), "mat", 7)
        elif coupe == 5:
            pres(lisiere, .006), meches(cheveu, 76, lambda phi: lisiere(phi) + .004 if abs(phi) < .60 else -.215 - .02 * math.sin(phi * 9), lambda phi, t: .012 + .010 * t, .009, .0098, .028)
        elif coupe == 6:
            pres(lisiere, .006), meches(cheveu, 84, lambda phi: .040 if abs(phi) < .74 else -.082, lambda phi, t: .012 + .008 * t, 0, .0090, 0)
        elif coupe == 7:
            pres(lisiere, .010)
            for k in range(230):
                q, phi = 1 - 1.55 * (k + .5) / 230, k * 2.39996
                x, y, z = .135 * (1 - q * q) ** .5 * math.sin(phi), -.135 * (1 - q * q) ** .5 * math.cos(phi) + .022, .055 + .132 * q
                if not (z < .088 and y < -.035 and abs(x) < .080):
                    boul(x, y, z, .021 + .004 * (k % 3), tuple(min(j * (.75 + .16 * (k % 4)), 1) for j in cheveu), "mat")
        elif coupe == 8:
            pres(lisiere, .003)
            for k in range(15):
                b = math.radians(28 + k * 9)
                for e in (-1, 0, 1):
                    a, v = Vector((e * .010, -.098 * math.cos(b), .004 + .124 * math.sin(b))), Vector((e * .12, -math.cos(b), math.sin(b)))
                    T.tube(T.courbe([a, a + v * .045, a + v * .085 + Vector((e * .006, .014, .004))], 4), lambda t: .012 * (1 - t) ** .7 + .0012, tuple(min(q * (.8 + .2 * ((k + e) % 3)), 1) for q in cheveu), "mat", 8)
        elif coupe == 10:
            pres(lisiere, .006), meches(cheveu, 70, lambda phi: lisiere(phi) + .004 if abs(phi) < .5 or phi < 0 else -.19, lambda phi, t: .012, .012, .0100, -.035)

    def visage(x, y, z, peau, cheveu, barbe=None, coupe=0, lunettes=False):
        """A head: sockets, a nose, lids over the eyes, lips; its hair (`coiffure`), or a cap of wool where `coupe` is 3 (4: and a beard)."""
        fin = 1.0 if coupe in (2, 5, 6, 9, 10) else 0.0
        teint = lambda *k: tuple(min(a * b, 1) for a, b in zip(peau, k))
        front = lambda u, h, d=0.0: (lambda p: (p.x, p.y - d, p.z))(tete_(math.asin(max(min(u / max(tete_(math.pi / 2, h, 0, fin).x, .001), 1), -1)), h, 0, fin))
        def fait():
            # (Closer points before, where the nose is.)
            objet(garde(("tete", fin), lambda: tole(1, 1, lambda s, t: tete_(math.pi * (lambda q: .5 * q + .5 * q ** 3)(2 * s - 1), .004 - .1249 * math.cos(math.pi * t), 0, fin), "peau", (120, 84))), (0, 0, 0), peau)
            iris = ((.10, .045, .02), (.05, .12, .16), (.07, .10, .04), (.13, .06, .02))[int(sum(cheveu) * 977) % 4]
            for e in (-1, 1):
                # Ears: a rim, a hollow, a lobe.
                boul(e * .079, .012, -.004, (.008, .017, .027), peau, "peau"), boul(e * .085, .007, -.002, (.004, .009, .015), teint(.55, .45, .42), "peau")
                T.tube(T.courbe([(e * .080, -.004, .008), (e * .088, .004, .023), (e * .091, .020, .018), (e * .088, .024, -.004), (e * .081, .008, -.027)], 5), .0042, teint(1.05, 1, 1), "peau", 8)
                # An eye, its iris, a gleam; the lids are shells a little larger, a line of lashes at the edge of the upper one.
                u, v = e * .0315, .012
                c = Vector(front(u, v)) + Vector((0, .0075, 0))
                boul(*c, .0135, (.70, .67, .63)), boul(c.x - e * .0006, c.y - .0086, c.z - .0004, (.0074, .0056, .0074), iris), boul(c.x - e * .0006, c.y - .0128, c.z - .0004, (.0038, .0020, .0038), (.006, .005, .005)), boul(c.x - .0026, c.y - .0136, c.z + .0028, .0013, (1, 1, 1), "lampe")
                bord = lambda s, R, b0: (c.x + R * math.cos(b0) * math.sin(s), c.y - R * math.cos(b0) * math.cos(s), c.z + R * math.sin(b0))
                haut_ = lambda s: .47 - .42 * abs(s / 1.25) ** 2.2
                for b0, b1, k in ((haut_, 1.45, .90), (lambda s: -.46 + .30 * abs(s / 1.25) ** 2.2, -1.45, .95)):
                    objet(tole(1, 1, lambda s, t: bord((s - .5) * 2.5, .0149, b0((s - .5) * 2.5) + (b1 - b0((s - .5) * 2.5)) * t), "peau", (18, 8)), (0, 0, 0), teint(k, k * .93, k * .90))
                T.tube([bord((i / 12 - .5) * 2.5, .0155, haut_((i / 12 - .5) * 2.5)) for i in range(13)], (lambda t: .0019 + .0010 * (t if e > 0 else 1 - t) * fin), (.018, .012, .010), "mat", 6)
                T.tube(T.courbe([front(e * .013, .0325, .001), front(e * .027, .0395, .002), front(e * .040, .0385, .002), front(e * .053, .0300, .001)], 5), (lambda t: (.0046 - .0012 * fin) * (1 - .75 * t) + .0006), tuple(k * .85 for k in cheveu) if sum(cheveu) > .12 else cheveu, "mat", 8)
                boul(*Vector(front(e * .0065, -.0350, -.0015)), (.0034, .0040, .0022), teint(.32, .24, .22), "mat")
            # Lips, a dark line between them, a smile that begins.
            levre = teint(.88, .40, .40) if fin else teint(.80, .56, .52)
            L = .0245 if fin else .0260
            T.tube(T.courbe([front(-L, -.0530, 0), front(-.010, -.0532, .0018), front(0, -.0548, .0018), front(.010, -.0532, .0018), front(L, -.0530, 0)], 5), lambda t: .0010 + .0040 * math.sin(math.pi * t) ** .8, levre, "peau", 10), T.tube(T.courbe([front(-L * .85, -.0590, 0), front(0, -.0650, .0010), front(L * .85, -.0590, 0)], 7), lambda t: .0010 + .0050 * math.sin(math.pi * t), teint(.95, .48, .46) if fin else teint(.90, .64, .58), "peau", 10)
            T.tube(T.courbe([front(-L * 1.12, -.0548, .0010), front(-.012, -.0585, .0050), front(0, -.0585, .0055), front(.012, -.0585, .0050), front(L * 1.12, -.0548, .0010)], 5), .0013, teint(.22, .12, .11), "mat", 6)
            if coupe in (3, 4):
                c = barbe or NOIR
                meches(cheveu, 40, lambda phi: .0 - .035 * min(max(abs(phi) - 1.4, 0), 1), lambda phi, t: .006, R=.0070, saut=lambda phi: abs(phi) < 1.15)
                objet(tole(1, 1, lambda s, t: (lambda b, k: (.098 * k * math.cos(b) * math.sin(TAU * s), -.114 * k * math.cos(b) * math.cos(TAU * s) + .006, .046 + .105 * math.sin(b)))(math.pi / 2 * t, 1 + .013 * math.cos(TAU * s * 34)), "tissu", (204, 18)), (0, 0, 0), c)
                fil([(.099 * math.cos(TAU * i / 24), .006 + .114 * math.sin(TAU * i / 24), .048) for i in range(24)], .015, tuple(min(k * 1.25, 1) for k in c), "tissu", True, True)
            else:
                coiffure(coupe, cheveu)
            if barbe and coupe not in (3, 4) or coupe == 4:
                haut_b = lambda phi: -.080 + .082 * min(max(abs(phi) - .42, 0) / .75, 1) ** .8
                def poils(s, t):
                    phi = (s - .5) * 3.5
                    h = -.118 + (haut_b(phi) + .118) * t
                    p = tete_(phi, h, (.013 + .008 * (1 - t)) * min((1 - t) * 6 + .15, 1) * (1 + .16 * math.sin(phi * 46 + 5 * math.sin(t * 9))))
                    return (p.x, p.y, h - .026 * (1 - t) ** 2 * max(math.cos(phi), 0))
                objet(tole(1, 1, poils, "mat", (150, 18)), (0, 0, 0), cheveu)
                for e in (-1, 1):
                    for k in range(3):
                        T.tube(T.courbe([front(e * .001, -.0405 - k * .0022, .003), front(e * .016, -.0430 - k * .002, .0055), front(e * .031, -.0530 - k * .003, .003), front(e * .040, -.0660 - k * .004, .002)], 5), lambda t: .0052 * math.sin(math.pi * (.22 + .74 * t)) + .0006, tuple(min(j * (.85 + .16 * k), 1) for j in cheveu), "mat", 7)
            if lunettes:
                for e in (-1, 1):
                    y0 = front(0, .010)[1] - .004
                    fil([(e * .0325 + .0225 * math.cos(TAU * i / 24), y0 + .010 * abs(e * .0325 + .0225 * math.cos(TAU * i / 24)) / .05, .009 + .0200 * math.sin(TAU * i / 24)) for i in range(24)], .0026, LAITON, "chrome", False, True), barre((e * .054, y0 + .010, .012), (e * .083, .008, .012), .0022, LAITON, "chrome", 6)
                barre((-.011, y0 + .001, .013), (.011, y0 + .001, .013), .0022, LAITON, "chrome", 6)
        groupe(fait, x, y, z)

    def main_h(q, m, e, peau):
        """A hand at the end of the arm that comes from `q`: its palm, four fingers that bend, a thumb. `e`: -1 for the one on our left."""
        m, v = Vector(m), (Vector(m) - Vector(q)).normalized()
        boul(*(m + v * .012), (.030, .024, .034), peau, "peau")
        w = v.cross(Vector((0, -1, .35))).normalized()
        w = w if w.length > .1 else Vector((1, 0, 0))
        pli = Vector((0, -.35, -1)).normalized()
        for i in range(4):
            a = m + v * .034 + w * (i - 1.5) * .0145
            L = (.028, .033, .032, .025)[i]
            T.tube(T.courbe([a - v * .012, a + v * L * .55 + pli * .004, a + v * L + pli * .016, a + v * L * .95 + pli * .036], 4), lambda t: .0082 - .0018 * t, peau, "peau", 8)
        s = 1 if (w.x > 0) == (e < 0) else -1
        T.tube(T.courbe([m + w * s * .020, m + w * s * .036 + v * .018, m + w * s * .032 + v * .040 + pli * .012], 4), lambda t: .0100 - .0025 * t, peau, "peau", 8)

    def flacon(r, x, y, z, k=None, c=None):
        """What stands before a barber's mirror."""
        k, c = r.randrange(6) if k is None else k, c or teinte(r, (.42, .15, .02), (.04, .20, .12), (.05, .14, .34), (.62, .60, .55), (.38, .04, .05), (.55, .40, .12), (.03, .03, .035))
        lab = lambda R, a, b: cyl(x, y, z + a, R + .0012, b, (.72, .66, .50) if sum(c) < 1.2 else (.10, .08, .07), "mat")
        if k == 0:
            objet(tourne([(.026, 0), (.029, .01), (.029, .105), (.022, .125), (.011, .135), (.011, .15)], ["verre"], 24), (x, y, z), c), lab(.029, .03, .055), cyl(x, y, z + .15, .014, .032, INOX, "chrome")
        elif k == 1:
            bloc(x - .034, x + .034, y - .02, y + .02, z, z + .10, c, "verre", .008), bloc(x - .026, x + .026, y - .023, y - .02, z + .02, z + .075, (.74, .68, .52), "mat", 0), cyl(x, y, z + .10, .012, .014, LAITON, "chrome"), cyl(x, y, z + .114, .018, .028, NOIR)
        elif k == 2:
            cyl(x, y, z, .038, .048, c), cyl(x, y, z + .048, .039, .018, LAITON, "chrome"), lab(.038, .010, .028)
        elif k == 3:
            cyl(x, y, z, .025, .16, c), lab(.025, .045, .07), objet(tourne([(.024, 0), (.018, .014), (.010, .018), (.010, .034)], ["laque"], 20), (x, y, z + .16), BLANC)
        elif k == 4:
            objet(tourne([(.030, 0), (.032, .012), (.032, .09), (.013, .118), (.013, .13)], ["laque"], 24), (x, y, z), c), lab(.032, .02, .05), cyl(x, y, z + .13, .015, .02, NOIR), barre((x, y, z + .15), (x, y, z + .176), .004, INOX, "chrome", 8), bloc(x - .035, x + .010, y - .007, y + .007, z + .174, z + .186, NOIR)
        else:
            # A brush and its bowl.
            objet(tourne([(.022, 0), (.024, .006), (.040, .045), (.042, .050), (.036, .050)], ["laque"], 28), (x, y, z), (.72, .70, .64)), barre((x + .01, y, z + .035), (x + .034, y, z + .11), .010, ACAJOU), boul(x + .044, y, z + .138, (.020, .020, .032), (.70, .62, .46), "tissu")

    def serviette(x, y, z, c, long=.20, R=.032):
        """A towel, rolled: its spiral to the street."""
        disque(x, y + long, z + R, R, long, c, "tissu"), fil([(x + (R * .9 - .0011 * i) * math.cos(i * .75), y - .001, z + R + (R * .9 - .0011 * i) * math.sin(i * .75)) for i in range(24)], .0022, tuple(k * .45 for k in c), "mat", False)

    def colonne(x, y, z, h, R=.075):
        """The pole of the barbers, its three colours winding up under glass."""
        q = [(R * 1.05, 0), (R * 1.35, .012), (R * 1.35, .05), (R * 1.1, .07), (R * 1.1, .085)]
        objet(tourne(q, ["chrome"], 36), (x, y, z), INOX), objet(tourne([(a, .085 - b) for a, b in reversed(q)], ["chrome"], 36), (x, y, z + h - .085), INOX)
        objet(garde(("dome", R), lambda: tourne([(R * 1.05 * math.cos(math.pi / 2 * i / 10) + .0005, R * .8 * math.sin(math.pi / 2 * i / 10)) for i in range(11)], ["chrome"], 36)), (x, y, z + h), INOX), boul(x, y, z + h + R * .95, R * .30, LAITON, "chrome")
        H = h - .17
        for i, c in enumerate(((.80, .03, .03), (.85, .84, .80), (.04, .12, .55), (.85, .84, .80))):
            objet(tole(1, 1, lambda s, t: (R * math.cos(TAU * (i / 4 + s / 4 + t * H / .42)), R * math.sin(TAU * (i / 4 + s / 4 + t * H / .42)), t * H), "lampe", (10, 90)), (x, y, z + .085), c)

    def fauteuil(x, y, cuir, turn=0.0, z=0):
        """A barber's chair: chrome, enamel, channels of leather."""
        def fait():
            objet(tourne([(.30, 0), (.31, .012), (.30, .028), (.22, .05), (.09, .075), (.07, .11), (.07, .26), (.055, .265), (.055, .40), (.11, .43)], ["chrome"], 48), (0, 0, 0), INOX)
            bloc(-.25, .25, -.24, .24, .42, .47, BLANC, "laque", .015), coussin(0, -.01, .53, .52, .52, .14, cuir)
            fil([(.26 * a, -.27 * b, .535) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))], .006, LAITON, "chrome", False, True)
            for i in range(6):
                coussin(-.205 + i * .082, .27 + .015 * abs(i - 2.5), .88, .088, .11, .62, cuir, dur=.6)
            coussin(0, .315, .88, .54, .07, .68, tuple(k * .55 for k in cuir), dur=.30)
            for e in (-1, 1):
                barre((e * .06, .30, 1.15), (e * .06, .27, 1.30), .010, INOX, "chrome")
                fil([(e * .29, .28, .50), (e * .31, .28, .74), (e * .31, .10, .76), (e * .31, -.22, .75), (e * .31, -.28, .62), (e * .29, -.20, .48)], .017, INOX, "chrome"), coussin(e * .31, -.02, .785, .085, .40, .055, cuir)
                barre((e * .17, -.22, .44), (e * .15, -.46, .16), .014, INOX, "chrome")
            coussin(0, .255, 1.33, .27, .10, .15, cuir), bloc(-.20, .20, -.56, -.40, .13, .155, INOX, "metal", .008)
            for i in range(8):
                bloc(-.175 + i * .046, -.155 + i * .046, -.56, -.40, .155, .163, NOIR, "mat", 0)
            fil([(-.20, -.565, .14), (-.20, -.575, .20), (.20, -.575, .20), (.20, -.565, .14)], .009, INOX, "chrome", False), barre((.24, .05, .40), (.42, -.05, .46), .010, INOX, "chrome"), boul(.42, -.05, .46, .020, NOIR)
        groupe(fait, x, y, z, turn)

    def tableau(x0, x1, z0, z1, c, bord=LAITON, y=.25):
        """The board that hangs behind words of light: whatever the wall is, they are read."""
        bloc(x0, x1, y, y + .03, z0, z1, c, "mat", .012), T.tube([(a, y - .004, b) for a, b in ((x0 + .012, z0 + .012), (x1 - .012, z0 + .012), (x1 - .012, z1 - .012), (x0 + .012, z1 - .012), (x0 + .012, z0 + .012))], .007, bord, "chrome", 8)
        for x in (x0 + .12, x1 - .12):
            barre((x, y + .015, z1), (x, y + .015, 3.2), .005, NOIR)

    def etal_barbier(r, x0, sorte):
        """What stands in a barber's window, a metre and a quarter. 0: a head that wears the cut, his bottles; 1: a mirror on its foot, combs in blue water, towels."""
        bloc(x0, x0 + 1.26, .08, .52, .44, .50, ACAJOU, "bois", .01), bloc(x0, x0 + 1.26, .068, .08, .455, .485, LAITON, "chrome", .003)
        x0 += .02
        if sorte == 0:
            bloc(x0 + .30, x0 + .86, .30, .46, .50, .62, (.72, .70, .64), "laque", .008)
            for i in range(6):
                flacon(r, x0 + .35 + i * .092, .37, .62), flacon(r, x0 + .35 + i * .092, .20 + r.uniform(-.02, .02), .50)
            xb, q = x0 + .54, x0 + 1.06
            cyl(xb, .40, .62, .06, .015, NOIR), cyl(xb, .40, .635, .02, .24, LAITON, "chrome"), visage(xb, .40, 1.02, (.62, .60, .55), (.10, .045, .02), (1, 1, 1), 1), boul(xb, .41, .885, (.10, .055, .035), (.62, .60, .55), "peau")
            bloc(q - .13, q + .17, .36, .48, .50, .72, ACAJOU, "bois", .010), groupe(lambda: (decoupe([[(-.02, -.018), (.17, -.024), (.185, .004), (.17, .020), (-.02, .012), (-.075, .004), (-.075, -.006)]], 0, 0, 0, .004, INOX, "chrome", 28), decoupe([lisse([(-.02, -.012), (.10, -.020), (.20, -.012), (.21, .004), (.10, .012), (-.02, .010)], n=5)], 0, .006, 0, .012, (.05, .012, .010), "laque", 158, biseau=.003), disque(0, -.006, 0, .009, .008, LAITON, "chrome", 16)), q + .03, .38, .765)
            objet(tourne([(.04, 0), (.055, .01)] + [(.012 + .050 * math.sin(math.pi * (.30 + .66 * i / 12)), .01 + .012 * i) for i in range(13)] + [(.014, .175)], ["verre"], 32), (q, .19, .50), (.45, .10, .03)), cyl(q, .19, .675, .019, .022, LAITON, "chrome"), barre((q, .19, .69), (q - .045, .19, .70), .006, LAITON, "chrome"), fil([(q, .19, .69), (q + .05, .19, .72), (q + .075, .18, .66)], .006, (.30, .022, .022), "tissu"), boul(q + .080, .18, .625, (.026, .026, .034), (.30, .022, .022), "tissu")
        else:
            # The mirror of brass, what it sends back; brushes in bowls; towels in a pyramid.
            m = x0 + .24
            objet(tourne([(.095, 0), (.10, .012), (.03, .03), (.014, .06), (.014, .22), (.022, .24)], ["chrome"], 36), (m, .34, .50), LAITON), en(disque(m, .335, .93, .185, .012, (.62, .68, .72), "chrome", 60), "miroir"), anneau(m, .32, .93, .188, .014, LAITON), fil([(m + .205 * math.cos(TAU * i / 40), .335, .93 + .205 * math.sin(TAU * i / 40)) for i in range(21, 40)], .008, LAITON, "chrome")
            for i, c in enumerate(((.05, .30, .42), (.05, .34, .30))):
                x = x0 + .54 + i * .14
                T.habille(objet(tourne([(.048, 0), (.052, .008), (.052, .19), (.047, .195)], ["laque"], 36), (x, .36, .50), (.8, .9, .9)), T.cristal()), cyl(x, .36, .505, .048, .13, c, "verre")
                for k in range(3):
                    bloc(x - .036 + k * .026, x - .020 + k * .026, .345 + k * .006, .350 + k * .006, .52, .78 - .02 * k, ((.05, .025, .012), (.55, .48, .34), (.40, .03, .03))[k], "laque", .002)
            for t in range(6):
                k = 0 if t < 3 else 1 if t < 5 else 2
                serviette(x0 + .92 + (t - (0, 3, 5)[k]) * .092 + k * .046, .17, .50 + k * .068, ((.72, .70, .66), (.10, .28, .30), (.45, .06, .05))[t % 3], .22, .044)
            for i in range(4):
                flacon(r, x0 + .50 + i * .085, .17, .50, (5, 2, 5, 1)[i])
            bloc(x0 + .80, x0 + 1.22, .40, .50, .50, .74, ACAJOU, "bois", .010)
            for i in range(4):
                flacon(r, x0 + .86 + i * .10, .45, .74)

    def etal_tatoueur(r, x0, sorte):
        """0: a skull among roses, a machine under its bell; 1: a heart of brass, its rays, great bottles of ink."""
        ROUGE = (1, .05, .05)
        bloc(x0, x0 + 1.26, .08, .52, .44, .50, (.025, .022, .024), "laque", .01), bloc(x0, x0 + 1.26, .07, .08, .46, .475, ROUGE, "neon", 0)
        def bougies(l):
            for x, h, c in l:
                x += x0
                objet(tourne([(.030, 0), (.030, h * .5), (.027, h * .52), (.027, h), (.018, h - .006), (.001, h - .008)], ["peau"], 24), (x, .26, .50), c), boul(x, .26, .50 + h + .018, (.009, .009, .024), (1, .22, .02), "neon")
                for q in range(4):
                    a = TAU * q / 4 + x
                    barre((x + .027 * math.cos(a), .26 + .027 * math.sin(a), .50 + h), (x + .030 * math.cos(a), .26 + .030 * math.sin(a), .50 + h * (.45 + .1 * q)), .005, c, "peau", 8)
        CIRE, SANG = (.62, .54, .42), (.35, .02, .02)
        if sorte == 0:
            m, x = x0 + .32, x0 + .76
            bloc(m - .15, m + .15, .24, .48, .50, .64, (.10, .045, .025), "bois", .01), crane(m, .34, .64, 1.75, turn=.22)
            for e, h in ((-.16, .60), (.15, .57), (-.05, .55), (.07, .60)):
                rose(r, m + e, .19, h, .058, (.42, .012, .018), .50)
            cyl(x, .30, .50, .12, .035, (.10, .045, .025), "bois"), en(objet(tourne([(.108, 0), (.108, .20)] + [(.108 * math.cos(math.pi / 2 * i / 12) + .004, .20 + .13 * math.sin(math.pi / 2 * i / 12)) for i in range(1, 13)], ["verre"], 40), (x, .30, .535), (.90, .93, .95)), "vitre"), boul(x, .30, .875, .018, LAITON, "chrome"), machine(x + .01, .28, .76, 1.45, turn=.35)
            bougies(((1.00, .16, CIRE), (1.09, .25, CIRE), (1.18, .12, SANG)))
        else:
            m = x0 + .84
            bloc(m - .20, m + .20, .30, .48, .50, .60, (.10, .045, .025), "bois", .01)
            h = lisse([(0, .14), (.08, .23), (.18, .17), (.17, .02), (.07, -.13), (0, -.22), (-.07, -.13), (-.17, .02), (-.18, .17), (-.08, .23)], n=6)
            for i in range(22):
                a, L = TAU * i / 22, .30 if i % 2 else .25
                fil([(m + .10 * math.cos(a), .40, .90 + .10 * math.sin(a)), (m + L * math.cos(a), .40, .90 + L * math.sin(a))], .009, LAITON, "chrome", False)
            decoupe([[(u * .95, v * .95) for u, v in h]], m, .375, .90, .035, LAITON, "chrome", biseau=.012), decoupe([[(u * .72, v * .72) for u, v in h]], m, .350, .905, .03, (.45, .015, .02), "laque", biseau=.012)
            for k, (u, c) in enumerate(((.10, (.02, .02, .025)), (.235, (.36, .02, .02)), (.37, (.03, .16, .20)))):
                H = (.24, .17, .20)[k]
                objet(tourne([(.052, 0), (.056, .008), (.056, H * .62), (.022, H * .80), (.020, H)], ["laque"], 32), (x0 + u, .34, .50), c), cyl(x0 + u, .34, .50 + H, .024, .03, LAITON, "chrome"), cyl(x0 + u, .34, .50 + H * .16, .0575, H * .34, (.72, .66, .50), "mat"), decoupe([[(-.012, 0), (0, -.022), (.012, 0), (0, .022)]], x0 + u, .281, .50 + H * .33, .002, (.05, .02, .02), "mat")
            encres(r, x0 + .05, x0 + .56, .17, .50, 1.25), bougies(((.50, .13, SANG), (1.14, .20, CIRE), (1.21, .10, CIRE)))
            for e in (.66, .76):
                rose(r, x0 + e, .17, .56, .050, (.42, .012, .018), .50)

    def travee_barbier(r, i, bis):
        """A mirror, its cabinet, a metre wide. `bis`: with towels rather than a basin."""
        VERT = (.030, .115, .095)
        m = i + .5
        # The cabinet, its drawers, a slab of marble, the basin.
        bloc(i + .02, i + .98, 1.0, 1.42, .46, .86, VERT, "laque", .008)
        for q in range(2):
            for s in range(2):
                x = i + .06 + s * .45
                bloc(x, x + .43, .985, 1.0, .49 + q * .18, .65 + q * .18, tuple(k * 1.5 for k in VERT), "laque", .008), barre((x + .14, .965, .575 + q * .18), (x + .29, .965, .575 + q * .18), .007, LAITON, "chrome")
        bloc(i, i + 1, .96, 1.42, .86, .90, (.76, .74, .70), "laque", .008)
        for _ in range(5):
            x = i + r.uniform(.05, .9)
            barre((x, .958, .864 + r.uniform(0, .01)), (x + r.uniform(.04, .09), .958, .87 + r.uniform(0, .024)), .0022, (.30, .30, .31), "mat", 5)
        # The mirror: a frame of brass, an arch, its bulbs.
        q = [(-.33, 0), (.33, 0)] + [(.33 * math.cos(math.pi * j / 24), 1.02 + .33 * math.sin(math.pi * j / 24)) for j in range(25)]
        g = [(u * 1.24, -.05 + (v + .05) * 1.055) for u, v in q]
        decoupe([g], m, 1.39, 1.06, .03, ACAJOU, "bois", biseau=.006), setattr(decoupe([q], m, 1.36, 1.06, .004, (.86, .86, .84), "miroir", biseau=0), "rotation_euler", (math.pi / 2 + .09, 0, 0)), fil([(m + u, 1.355 - .10 * v, 1.06 + v) for u, v in q[1:] + q[:1]], .010, LAITON, "chrome", False, True)
        for j in range(17):
            if j < 4 or j > 12:
                u, v = .37 * (1 if j < 4 else -1), .12 + (j if j < 4 else 16 - j) * .27
            else:
                a = math.pi * (j - 3.5) / 9
                u, v = .37 * math.cos(a), 1.02 + .37 * math.sin(a)
            disque(m + u, 1.375, 1.06 + v, .026, .014, LAITON, "chrome", 20), boul(m + u, 1.34, 1.06 + v, .021, (1, .80, .52), "neon")
        # Glass shelf, bottles upon it and on the marble.
        bloc(m - .30, m + .30, 1.20, 1.36, 1.245, 1.255, (.45, .62, .58), "verre", 0)
        for z, y, n, w in ((1.255, 1.27, 7, .54), (.90, 1.22, 10, .92)):
            for j in range(n):
                if z > 1 or abs(j - 4.5) > 1.6:
                    flacon(r, m - w / 2 + w * (j + .5) / n + r.uniform(-.008, .008), y + r.uniform(-.04, .05), z)
        if bis:
            for t in range(6):
                serviette(m - .10 + (t % 3) * .075 + (t // 3) * .037, 1.0, .90 + (t // 3) * .056, (.72, .70, .66) if t % 2 else (.10, .28, .30))
        else:
            objet(tourne([(.10, 0), (.17, .02), (.19, .07), (.18, .07), (.15, .03), (.001, .02)], ["laque"], 40), (m, 1.14, .90), BLANC), fil([(m, 1.32, .90), (m, 1.32, 1.10), (m, 1.24, 1.15), (m, 1.17, 1.07)], .012, LAITON, "chrome")

    # ---- First trade.
    def barbier(r, plan):
        VERT, CREME, SANG = (.030, .115, .095), (.70, .64, .50), (.30, .022, .022)
        if plan == "fond":
            mur(CREME)
            # What the mirrors send back, for they lean a little: the window, seen from inside, the lights of the street, the backs of the chairs.
            b = lambda x0, x1, z0, z1, c, y=-4.6, m="lampe": bloc(x0, x1, y, y + .02, z0 - 1.02, z1 - 1.02, c, m, 0)
            b(-1, 5, -1, 4, (.018, .020, .045), -5.2)
            for i in range(4):
                b(i + .12, i + .88, 2.18, 3.2, (.10, .055, .035)), b(i + .12, i + .88, .8, 1.36, (.085, .045, .028)), b(i + .47, i + .50, 1.3, 2.2, (.06, .03, .02))
                for _ in range(26):
                    x, z, w, h = i + r.uniform(.14, .84), r.uniform(1.36, 2.1), r.choice((.012, .02, .05)), r.uniform(.02, .16)
                    b(x, x + w, z, z + h, r.choice([(1, .10, .35), (.08, .55, 1), (1, .45, .08), (.75, .60, .40), (.45, .12, .9)]), -5.1)
                boul(i + .32, -4.5, 2.28 - 1.02, .055, (1, .72, .40), "lampe"), boul(i + .70, -4.5, 2.28 - 1.02, .055, (1, .72, .40), "lampe")
                for q in range(5):
                    en(coussin(i + .40 + q * .06, -4.4, 1.36 - 1.02, .064, .1, .46 + .03 * (2 - abs(q - 2)), ((.26, .025, .02), (.17, .014, .012))[q % 2], "laque"), "lampe")
                en(coussin(i + .52, -4.4, 1.69 - 1.02, .17, .1, .10, (.24, .02, .02), "laque"), "lampe")
            for i in range(20):
                bloc(i * .2 + .003, i * .2 + .197, 1.40, 1.42, 2.62, 3.2, (.045, .15, .125) if i % 2 else VERT, "laque", .004)
                for j in range(4):
                    bloc(i * .2 + .003, i * .2 + .197, 1.395, 1.42, .02 + j * .10, .117 + j * .10, (.72, .70, .64) if (i + j) % 2 else (.03, .032, .036), "laque", .005)
            bloc(0, 4, 1.33, 1.42, 2.56, 2.62, ACAJOU, "bois", .01), bloc(0, 4, 1.34, 1.42, .42, .46, ACAJOU, "bois", .008)
            for i in range(4):
                travee_barbier(r, i, i % 2)
            for x in (0, 1, 2, 3, 4):
                bloc(x - .035, x + .035, 1.36, 1.42, .9, 2.56, ACAJOU, "bois", .008)
                if 0 < x < 4:
                    fil([(x, 1.36, 1.80), (x, 1.24, 1.78), (x, 1.22, 1.90)], .009, LAITON, "chrome"), objet(tourne([(.028, 0), (.055, .05), (.060, .11), (.045, .15)], ["lampe"], 28), (x, 1.22, 1.90), (1, .78, .50))
            # (No words here: they hang before the window.)
            for x in (.10, 1.10, 2.10, 3.10):
                bloc(x - .02, x + .82, 1.36, 1.39, 2.68, 3.14, LAITON, "chrome", .006), bloc(x, x + .80, 1.35, 1.37, 2.70, 3.12, tuple(k * .8 for k in VERT), "laque", .008)
        elif plan == "milieu":
            fauteuil(.62, .75, SANG, .45), fauteuil(2.55, .75, SANG, -.30)
            # The one who is shaved, under his sheet; the one who shaves.
            def client():
                objet(tole(1, 1, lambda s, t: ((.075 + .30 * (1 - t) ** .7 + .012 * math.sin(s * TAU * 9) * (1 - t)) * math.cos(TAU * s), -.10 * (1 - t) + (.075 + .36 * (1 - t) ** .75 + .012 * math.sin(s * TAU * 9) * (1 - t)) * math.sin(TAU * s), .52 + .66 * t - .10 * (1 - t) * math.sin(TAU * s)), "tissu", (90, 24)), (0, 0, 0), (.66, .66, .64))
                for i in range(10):
                    a = TAU * (.52 + .46 * i / 9)
                    fil([((.080 + .30 * (1 - t) ** .7) * math.cos(a), -.10 * (1 - t) + (.080 + .365 * (1 - t) ** .75) * math.sin(a), .52 + .66 * t - .10 * (1 - t) * math.sin(a)) for t in [j / 10 for j in range(11)]], .006, (.06, .11, .22), "tissu")
                visage(0, .02, 1.32, (.46, .27, .18), (.05, .03, .02), None, 1)
                for a, b, c, R in ((0, -.075, 1.235, .05), (-.05, -.045, 1.25, .04), (.05, -.045, 1.25, .04), (.02, -.09, 1.262, .025), (-.03, -.088, 1.258, .026)):
                    boul(a, b, c, (R, R * .7, R * .85), (.85, .84, .82), "mat")
                for e in (-1, 1):
                    objet(boite(.10, .26, .08, "laque", .03), (e * .11, -.60, .16), (.10, .05, .03)), barre((e * .11, -.42, .20), (e * .12, -.34, .55), .055, (.04, .05, .08), "tissu", 16)
            groupe(client, 2.55, .75, 0, -.30)
            personne(3.12, .95, (.70, .69, .65), (.03, .03, .04), (.58, .36, .25), (.09, .035, .015), ((-.31, -.12, 1.16), (.30, -.05, 1.12)), ((-.36, -.32, 1.30), (.12, -.30, 1.16)), (1, 1, 1), (.05, .10, .11), -.12, False, True, coupe=1, encre=True)
            barre((2.72, .62, 1.30), (2.83, .62, 1.36), .008, NOIR), bloc(2.62, 2.73, .60, .604, 1.285, 1.315, INOX, "chrome", 0)
            # The trolley and its trays.
            for z in (.25, .55, .85):
                bloc(1.38, 1.86, .50, .82, z, z + .02, INOX, "chrome", .006), fil([(1.38, .50, z + .05), (1.86, .50, z + .05), (1.86, .82, z + .05), (1.38, .82, z + .05)], .006, INOX, "chrome", False, True)
            for x in (1.38, 1.86):
                for y in (.50, .82):
                    barre((x, y, .05), (x, y, .92), .010, INOX, "chrome"), boul(x, y, .035, .035, NOIR)
            for z in (.27, .57, .87):
                for i in range(6):
                    flacon(r, 1.43 + i * .076, .64 + r.uniform(-.06, .06), z)
            for t in range(5):
                serviette(1.46 + t * .075, .52, .27, ((.72, .70, .66), (.38, .05, .05))[t % 2])
            # A coat stand, a low table and its papers.
            barre((3.78, .7, 0), (3.78, .7, 1.78), .020, ACAJOU, "bois"), boul(3.78, .7, 1.80, .035, LAITON, "chrome")
            for e in (-1, 1):
                fil([(3.78, .7, 1.58), (3.78 + e * .10, .66, 1.58), (3.78 + e * .13, .64, 1.72)], .010, LAITON, "chrome"), fil([(3.78, .7, .22), (3.78 + e * .10, .66, .20), (3.78 + e * .19, .6, .01)], .016, ACAJOU, "bois")
            def manteau():
                L = [(.62, .165, .070), (.95, .145, .062), (1.20, .150, .065), (1.38, .165, .060), (1.46, .135, .050), (1.50, .055, .040), (1.54, .050, .038)]
                def fx(s, t):
                    k = min(int(t * 6), 5)
                    f, a = t * 6 - k, TAU * s
                    u, v, w = (p + (q - p) * f for p, q in zip(L[k], L[k + 1]))
                    e = 1 + .07 * math.sin(a * 6) * (1 - t) ** 2
                    return (v * e * math.cos(a), w * e * math.sin(a), u)
                T = (.30, .17, .075)
                objet(tole(1, 1, fx, "tissu", (72, 42)), (0, 0, 0), T)
                for e in (-1, 1):
                    fil([(e * .150, 0, 1.42), (e * .185, -.01, 1.20), (e * .180, -.03, .88)], .040, T, "tissu"), bloc(e * .180 - .045, e * .180 + .045, -.076, -.070, .93, .945, (.14, .07, .03), "mat", 0)
                    objet(tole(1, 1, lambda s, t: (e * (.008 + .070 * s * (1 - .3 * t)), -.066 - .004 * s, 1.18 + .33 * t - .06 * s), "tissu", (6, 10)), (0, 0, 0), (.36, .21, .10))
                    for q in range(3):
                        disque(e * .030, -.070, 1.12 - q * .11, .010, .006, (.05, .025, .012), "laque", 14)
                bloc(-.150, .150, -.072, -.066, .985, 1.020, (.22, .12, .05), "tissu", 0), bloc(-.020, .020, -.078, -.070, .980, 1.025, LAITON, "chrome", .003)
            groupe(manteau, 3.70, .60, .06), objet(tourne([(.15, 0), (.15, .008), (.085, .014), (.082, .10), (.06, .12), (.001, .115)], ["tissu"], 36), (3.89, .62, 1.70), (.16, .10, .06), tilt=.25)
        else:
            etal_barbier(r, .04, 0), etal_barbier(r, 2.70, 1), colonne(.17, .22, .50, .78)
            # Above: a moustache and scissors of light, bills of the house.
            q = [(.20, .20), (.46, .04), (.76, .08), (.98, .36), (.94, .02), (.66, -.20), (.28, -.22)]
            t = lisse([(0, .08), *q, (0, -.06), *((-u, v) for u, v in reversed(q))])
            decoupe([[(u * .60, v * .56) for u, v in t]], 2, .25, 2.56, .012, (.10, .035, .015), "laque"), fil([(2 + u * .62, .22, 2.56 + v * .60) for u, v in t], .011, (1, .20, .02), "tube", False, True)
            for e in (-1, 1):
                for k in range(3):
                    fil([(2 + e * .62 * u, .22, 2.56 + .60 * (v - k * .075)) for u, v in ((.10, .06), (.28, .08), (.50, -.03), (.74, -.02 + .02 * k))], .004, (1, .10, .02), "tube")
            tableau(1.26, 2.74, 2.34, 3.13, (.030, .115, .095))
            mots("BARBIER", 2, .22, 2.84, .30, (1, .22, .03))
            for x, k in ((.10, 56), (3.34, 57)):
                signe(k, x, .10, 2.60, .54)
                for u in (x + .06, x + .48):
                    barre((u, .11, 3.16), (u, .11, 3.2), .004, NOIR)
            for x in (.95, 3.05):
                barre((x, .3, 2.72), (x, .3, 3.2), .005, LAITON, "chrome"), boul(x, .3, 2.57, .145, (.92, .60, .30), "lampe"), cyl(x, .3, 2.71, .055, .03, LAITON, "chrome")

    def crane(x, y, z, e=1.0, c=(.62, .55, .42), turn=0.0):
        """A skull that looks at the street, `e` one for a true one."""
        def fait():
            boul(0, .01, .125, (.074, .092, .078), c, "peau"), boul(0, -.045, .085, (.054, .045, .046), c, "peau"), bloc(-.036, .036, -.088, -.03, .035, .070, c, "peau", .012)
            coussin(0, -.045, .018, .078, .075, .036, c, "peau", .6)
            for s in (-1, 1):
                boul(s * .031, -.074, .103, (.021, .020, .020), (.012, .008, .006), "mat"), fil([(s * .012, -.092, .124), (s * .034, -.094, .130), (s * .056, -.074, .116)], .008, c, "peau"), boul(s * .056, -.050, .078, (.014, .030, .013), c, "peau"), barre((s * .058, -.01, .085), (s * .046, -.035, .020), .010, c, "peau")
            decoupe([[(-.011, 0), (.011, 0), (0, .026)]], 0, -.092, .070, .008, (.012, .008, .006), "mat")
            for k in range(8):
                a = (k - 3.5) * .0095
                for q in (.031, .046):
                    bloc(a - .0042, a + .0042, -.094 + a * a * 9, -.080, q, q + .013, (.72, .66, .52), "laque", .002)
        groupe(fait, x, y, z, turn, e=e)

    def rose(r, x, y, z, R, c, tige=None):
        """Petals that open round each other."""
        for n, k, h, ouvre in ((5, 1.0, .55, .62), (5, .74, .75, .40), (4, .50, .88, .22), (3, .28, .95, .08)):
            for i in range(n):
                a0 = TAU * i / n + k * 7
                def fx(s, t):
                    a = a0 + (s - .5) * TAU / n * 1.45
                    q = R * k * (.30 + .70 * t ** .6 + ouvre * .30 * t ** 4) * (1 + .05 * math.cos((s - .5) * 6))
                    return (q * math.cos(a), q * math.sin(a), R * (h * 1.25 * t * (1 - .22 * abs(2 * s - 1) ** 3) - .14 * ouvre * t ** 5))
                objet(tole(1, 1, fx, "tissu", (12, 10)), (x, y, z), teinte(r, c), tilt=.55)
        if tige:
            fil([(x, y + .01, z), (x + .01, y + .02, (z + tige) / 2), (x, y + .02, tige)], .006, (.03, .14, .05))
            for e in (-1, 1):
                objet(tole(1, 1, lambda s, t: ((s - .5) * .05 * math.sin(math.pi * t) ** .8 + e * t * .085, -.01 * math.sin(math.pi * t), t * .05), "tissu", (6, 10)), (x, y + .01, (z + tige) / 2 + e * .02), (.03, .17, .06))

    def encres(r, x0, x1, y, z, e=1.0):
        """Inks in a rank, every colour of them."""
        n = int((x1 - x0) / (.034 * e))
        g = r.random()
        for i in range(n):
            h = (g + i / n * .9) % 1
            c = tuple(max(0, min(1, abs((h * 6 + k) % 6 - 3) - 1)) * .62 + .02 for k in (0, 4, 2)) if i % 9 else r.choice([(.02, .02, .025), (.75, .73, .70)])
            x = x0 + (i + .5) * (x1 - x0) / n
            objet(garde(("encre", e), lambda: tourne([(.0125 * e, 0), (.014 * e, .003), (.014 * e, .062 * e), (.008 * e, .072 * e)], ["laque"], 16)), (x, y, z), c), objet(garde(("bec", e), lambda: tourne([(.009 * e, 0), (.008 * e, .010 * e), (.002, .032 * e)], ["laque"], 14)), (x, y, z + .072 * e), (.70, .69, .66) if i % 3 else NOIR), cyl(x, y, z + .018 * e, .0146 * e, .028 * e, (.72, .70, .64), "mat", 16)

    def machine(x, y, z, e=1.0, c=LAITON, turn=0.0):
        """The needle's machine: two coils in a frame, a grip, a tube."""
        def fait():
            decoupe([[(-.05, 0), (-.03, 0), (-.03, .072), (.045, .072), (.045, .086), (-.05, .086)]], 0, 0, 0, .022, c, "chrome"), bloc(-.05, .042, -.011, .011, -.008, .004, c, "chrome", .002)
            for u, k in ((-.008, (.30, .03, .025)), (.026, (.03, .03, .035))):
                cyl(u, 0, .006, .015, .050, k, "laque", 24), cyl(u, 0, .056, .016, .005, c, "chrome", 24), cyl(u, 0, .003, .016, .005, c, "chrome", 24)
            cyl(-.045, 0, -.075, .013, .070, NOIR, "metal", 20), cyl(-.045, 0, -.125, .0055, .052, INOX, "chrome", 14), barre((-.045, 0, .078), (-.045, 0, -.14), .0022, INOX, "chrome", 6), cyl(.02, -.012, .080, .006, .022, INOX, "chrome", 12)
        groupe(fait, x, y, z, turn, e=e)

    def lampe_bras(x, y, z, pts, c=NOIR, R=.10):
        """A lamp at the end of its arm, from its foot by its joints to its shade, which looks down."""
        q = [(x, y, z), *pts]
        cyl(x, y, z, .06, .025, c)
        for a, b in zip(q, q[1:]):
            for e in (-.012, .012):
                barre((a[0], a[1] + e, a[2]), (b[0], b[1] + e, b[2]), .006, c, "laque", 10)
            disque(b[0], b[1] + .02, b[2], .017, .04, INOX, "chrome", 20)
        x, y, z = q[-1]
        objet(tourne([(R, -.09), (R * .96, -.075), (R * .45, -.01), (R * .30, .02), (.012, .03)], ["laque"], 36), (x, y, z), c), cyl(x, y, z - .088, R * .86, .010, (1, .90, .72), "neon", 32)

    def travee_tatoueur(r, i, creux=()):
        """Drawers, inks, sheets up to the ceiling, a metre wide; those in `creux` leave room for what is of light."""
        bloc(i, i + 1, 1.385, 1.42, 0, .96, (.030, .030, .034), "bois")
        # Under the sheets: chests of drawers, a red one for the tools, a cold case.
        rouge = int(i) % 2 == 0
        bloc(i + .04, i + .96, 1.02, 1.40, .06, .84, (.33, .018, .016) if rouge else (.045, .046, .052), "laque", .012)
        for q in range(5 if rouge else 3):
            h = .74 / (5 if rouge else 3)
            bloc(i + .07, i + .93, 1.0, 1.02, .085 + q * h, .07 + (q + 1) * h, (.42, .025, .02) if rouge else (.075, .076, .085), "laque", .006), bloc(i + .22, i + .78, .975, .99, .045 + (q + 1) * h, .058 + (q + 1) * h, INOX, "chrome", .003)
            for _ in range(3 if rouge else 0):
                feuille(r.randrange(24), i + r.choice((.09, .16, .74, .82)) + r.uniform(0, .03), .996 - r.uniform(0, .004), .090 + q * h, .085, .085, penche=r.uniform(-.3, .3), ep=.001)
            if not rouge:
                feuille(int(i * 5 + q * 7) % 24, i + .40, .998, .10 + q * h, .17, .17)
        bloc(i, i + 1, .98, 1.42, .86, .90, (.10, .045, .025), "bois", .006)
        encres(r, i + .05, i + .95, 1.05, .90, 1.25), bloc(i + .03, i + .97, 1.14, 1.24, .90, 1.0, NOIR), encres(r, i + .05, i + .95, 1.19, 1.0, 1.25)
        bloc(i + .02, i + .98, 1.20, 1.38, 1.155, 1.17, (.10, .045, .025), "bois", .004), bloc(i + .04, i + .96, 1.21, 1.22, 1.143, 1.154, (1, .35, .22), "neon", 0)
        # The sheets, edge to edge, some askew, some over others.
        k = int(i) * 20
        neon = i in creux
        for q in range(5):
            for t in range(4):
                x, z = i + .035 + t * .238, 1.185 + q * .40
                if neon and q in (1, 2) and t in (1, 2):
                    k += 1
                    continue
                w, a = .222, r.gauss(0, .018)
                bloc(x - .006, x + w + .006, 1.385, 1.392, z - .006, z + .376, NOIR if (t + q) % 3 else ACAJOU, "laque", .002) if (t + q) % 2 else None
                feuille(int(k * 7 + i) % 24, x, 1.37, z, w, .37, penche=0 if (t + q) % 2 else a)
                if (t + q) % 2 == 0:
                    boul(x + w / 2, 1.366, z + .355, .008, r.choice(VIVES))
                k += 1

    # ---- Second trade.
    def tatoueur(r, plan):
        MURS, ROUGE = (.050, .018, .024), (1, .05, .05)
        if plan == "fond":
            mur(MURS)
            for i in range(4):
                travee_tatoueur(r, i, (1, 2))
            # In the middle of the two others, a heart and a rose of light on black.
            for m, q in ((1.5, 0), (2.5, 1)):
                bloc(m - .235, m + .235, 1.34, 1.38, 1.59, 2.36, (.012, .012, .015), "laque", .012)
                z = 1.98
                if q == 0:
                    h = lisse([(0, .14), (.08, .23), (.18, .17), (.17, .02), (.07, -.13), (0, -.22), (-.07, -.13), (-.17, .02), (-.18, .17), (-.08, .23)], n=4)
                    fil([(m + u, 1.32, z + v) for u, v in h], .010, ROUGE, "tube", True, True), fil([(m - .20, 1.30, z + .22), (m + .19, 1.30, z - .20)], .008, (.05, .40, 1), "tube"), fil([(m - .17, 1.30, z + .12), (m - .09, 1.30, z + .20)], .008, (1, .40, .05), "tube"), fil([(m + .13, 1.30, z - .20), (m + .20, 1.30, z - .20), (m + .20, 1.30, z - .13)], .008, (.05, .40, 1), "tube", False)
                else:
                    fil([(m + (.155 - .0032 * j) * math.cos(j * .50), 1.32, z + .12 + (.155 - .0032 * j) * math.sin(j * .50)) for j in range(44)], .008, ROUGE, "tube"), fil([(m, 1.32, z - .04), (m + .015, 1.32, z - .16), (m - .01, 1.32, z - .32)], .008, (.03, .75, .12), "tube")
                    for e in (-1, 1):
                        fil([(m, 1.32, z - .22 + e * .04), (m + e * .07, 1.32, z - .11 + e * .04), (m + e * .16, 1.32, z - .13 + e * .04), (m + e * .09, 1.32, z - .21 + e * .04)], .007, (.03, .75, .12), "tube", True, True)
        elif plan == "milieu":
            CUIR = (.045, .042, .046)
            def siege():
                """Its back let down, long, all of black leather."""
                objet(tourne([(.32, 0), (.33, .015), (.30, .03), (.12, .06), (.075, .09), (.075, .34), (.055, .345), (.055, .46)], ["chrome"], 48), (0, 0, 0), INOX), bloc(-.42, .42, -.20, .20, .46, .50, INOX, "metal", .01)
                for i in range(5):
                    coussin(-.38 + i * .165, 0, .56, .178, .54, .125, CUIR, dur=.32)
                for i in range(5):
                    u = i * .145
                    coussin(.46 + u * .80, .0, .64 + u * .60, .186, .52, .125, CUIR, dur=.32).rotation_euler = (0, -.64, 0)
                coussin(1.10, 0, 1.13, .16, .30, .12, CUIR).rotation_euler = (0, -.64, 0)
                for i in range(4):
                    coussin(-.54 - i * .125, 0, .52 - i * .055, .146, .46, .11, CUIR, dur=.32).rotation_euler = (0, -.42, 0)
                fil([(.40, .10, .50), (.75, .10, .74), (1.05, .10, .97)], .018, INOX, "chrome"), fil([(-.42, .1, .47), (-.7, .1, .38), (-.95, .1, .26)], .018, INOX, "chrome"), fil([(-.45, -.27, .565), (0, -.285, .565), (.40, -.27, .57)], .007, (.45, .03, .025))
                # The rest for an arm, with its roll of paper.
                barre((.10, -.32, .50), (.10, -.36, .80), .014, INOX, "chrome"), coussin(.10, -.36, .83, .34, .13, .07, (.33, .02, .018))
            groupe(siege, 1.35, .85, 0)
            personne(2.72, 1.05, (.03, .03, .035), (.05, .06, .09), (.60, .39, .29), (.33, .035, .02), ((-.33, -.06, 1.13), (.31, -.10, 1.13)), ((-.42, -.28, 1.05), (.20, -.33, 1.10)), None, None, -.10, False, coupe=2, encre=True)
            machine(2.20, .72, 1.05, 1.5, turn=.3)
            # A tray on its foot: caps of ink, a machine on its stand, paper; the box that feeds it.
            barre((3.30, .62, .06), (3.30, .62, .88), .018, INOX, "chrome")
            for i in range(5):
                a = TAU * i / 5 + .3
                barre((3.30, .62, .08), (3.30 + .24 * math.cos(a), .62 + .2 * math.sin(a), .05), .012, INOX, "chrome"), boul(3.30 + .24 * math.cos(a), .62 + .2 * math.sin(a), .028, .028, NOIR)
            bloc(2.98, 3.80, .42, .84, .88, .90, INOX, "chrome", .006), bloc(2.98, 3.80, .42, .84, .60, .615, INOX, "chrome", .006), encres(r, 3.02, 3.50, .68, .90, 1.5), bloc(3.02, 3.44, .46, .52, .605, .72, (.70, .69, .66), "laque", .02), encres(r, 3.46, 3.78, .5, .615, 1.4)
            for i in range(7):
                cyl(3.03 + i * .04, .50, .90, .015, .018, r.choice(VIVES), "laque", 16)
            bloc(3.55, 3.76, .54, .72, .90, 1.05, (.06, .06, .07), "laque", .012), bloc(3.575, 3.66, .535, .54, .985, 1.03, (1, .12, .08), "neon", 0), disque(3.71, .54, 1.005, .018, .018, INOX, "chrome"), disque(3.71, .54, .945, .012, .012, (.5, .03, .02))
            barre((3.42, .5, .90), (3.42, .5, 1.12), .006, INOX, "chrome"), machine(3.44, .48, 1.12, 1.35, CUIVRE)
            fil([(3.44, .5, 1.15), (3.52, .5, 1.22), (3.60, .52, .98), (3.62, .55, .92)], .005, NOIR)
            lampe_bras(3.88, .95, .0, [(3.88, .95, 1.10), (3.40, .92, 1.78), (2.95, .88, 1.72)], (.40, .025, .02), .13)
            # A stool, a plant of thorns, a skull on a pile of books.
            cyl(.30, .6, .46, .17, .07, CUIR), cyl(.30, .6, .06, .022, .40, INOX, "chrome")
            for i in range(5):
                barre((.30, .6, .10), (.30 + .20 * math.cos(TAU * i / 5), .6 + .2 * math.sin(TAU * i / 5), .04), .012, INOX, "chrome")
            for i in range(4):
                bloc(.17 + r.uniform(0, .02), .42 + r.uniform(0, .02), .5, .72, .53 + i * .035, .562 + i * .035, r.choice(VIVES), "mat", .004)
            crane(.30, .58, .67, 1.25, turn=.25)
        else:
            etal_tatoueur(r, .04, 0), etal_tatoueur(r, 2.70, 1)
            # Its name in tubes, and sheets that hang.
            tableau(1.28, 2.72, 2.42, 3.10, (.016, .015, .018), (.40, .02, .03)), mots("TATTOO", 2, .22, 2.66, .42, ROUGE, nom="impact", trait=.009), fil([(1.35, .22, 2.57), (2.0, .22, 2.50), (2.65, .22, 2.57)], .009, (.05, .40, 1), "tube")
            for i, x in enumerate((.04, .45, .86, 2.86, 3.26, 3.66)):
                h = (.42, .36, .44)[i % 3]
                feuille((3, 13, 4, 9, 21, 10)[i], x, .12, 3.12 - h, .30, h, penche=r.uniform(-.03, .03))
                for u in (x + .05, x + .25):
                    bloc(u - .008, u + .008, .10, .125, 3.09, 3.15, NOIR), barre((u, .12, 3.14), (u, .12, 3.2), .003, NOIR)

    def vinyle(x, y, z, R=.15, c=(.60, .08, .03), tilt=math.pi / 2, teint=(.014, .013, .016)):
        """A record; upright if not told otherwise."""
        def fait():
            prof = [(R, 0), (R, .003)] + [(R * (1 - .022 * i), .003 + (0 if i in (8, 9, 17, 18) else .0004 * (i % 2))) for i in range(1, 29)] + [(R * .34, .003), (.001, .003)]
            return tourne(prof, ["laque"], 72)
        objet(garde(("vinyle", R), fait), (x, y, z), teint, tilt=tilt)
        d = Vector((0, -math.sin(tilt), math.cos(tilt)))
        for q, h, k in ((.33, .0045, c), (.20, .0060, tuple(min(v * 1.8 + .12, .8) for v in c)), (.03, .0075, NOIR)):
            objet(garde(("rond", R, q), lambda: tourne([(R * q, 0), (R * q, .0012)], ["mat"], 40)), Vector((x, y, z)) + d * (h - .0012), k, tilt=tilt)

    def platine(x, y, z, tilt=0.0, bois=(.26, .11, .05), turn=0.0, c=(.60, .08, .03)):
        """A turntable, a record on it, its arm down."""
        def fait():
            bloc(-.23, .23, -.18, .18, 0, .075, bois, "bois", .010), bloc(-.222, .222, -.172, .172, .075, .080, (.05, .05, .055), "metal", .002), cyl(-.045, 0, .080, .158, .020, INOX, "chrome", 60), vinyle(-.045, 0, .102, .15, c, 0)
            cyl(.165, .105, .080, .035, .022, INOX, "chrome"), cyl(.165, .105, .102, .014, .03, NOIR), fil([(.165, .16, .125), (.165, .105, .127), (.170, -.02, .122), (.12, -.09, .112), (.085, -.10, .110)], .0055, INOX, "chrome"), cyl(.165, .150, .112, .017, .028, NOIR), bloc(.062, .092, -.115, -.090, .103, .116, NOIR, "laque", .003)
            for i in range(3):
                cyl(.185, -.055 - .042 * i, .080, .012, .010, ((.50, .04, .03), INOX, INOX)[i], "laque", 18)
            for e in (-1, 1):
                cyl(e * .18, -.13, -.02, .024, .022, NOIR), cyl(e * .18, .13, -.02, .024, .022, NOIR)
        groupe(fait, x, y, z, turn, tilt)

    def enceinte(x, y, z, w, h, bois=(.24, .10, .045), cone=(.60, .40, .10), n=1):
        """A loudspeaker, its cloth off."""
        bloc(x - w / 2, x + w / 2, y, y + w * .9, z, z + h, bois, "bois", .010), bloc(x - w / 2 + .014, x + w / 2 - .014, y - .004, y + .01, z + .014, z + h - .014, (.028, .028, .032), "mat", .003)
        def hp(cz, R, c):
            objet(garde(("hp", round(R, 3)), lambda: tourne([(R * 1.10, 0), (R * 1.12, R * .34), (R * 1.0, R * .37)] + [(R * (.92 + .08 * math.cos(a)), R * (.37 + .07 * math.sin(a))) for a in [math.pi * i / 8 for i in range(1, 9)]] + [(R * .34, R * .05)] + [(R * .30 * math.cos(a), R * (.08 + .16 * math.sin(a))) for a in [math.pi / 2 * i / 8 for i in range(8)]] + [(.001, R * .24)], ["metal", "mat", "laque"], 48, [0, 0] + [1] * 8 + [2, 2] + [1] * 8)), (x, y - .005, cz), c, tilt=math.pi / 2)
            for i in range(6 if R > .05 else 0):
                a = TAU * i / 6 + .3
                disque(x + R * 1.055 * math.cos(a), y - .008 - R * .35, cz + R * 1.055 * math.sin(a), .0055, .004, INOX, "chrome", 10)
        R = w * .37
        for i in range(n):
            hp(z + R * 1.25 + i * R * 2.35, R, cone)
        haut = z + R * 1.25 + (n - 1) * R * 2.35 + R * 1.2
        if haut + w * .30 < z + h:
            hp(haut + w * .17, w * .13, (.55, .55, .56))
        if haut + w * .62 < z + h:
            for e in (-1, 1):
                disque(x + e * w * .24, y - .003, haut + w * .48, w * .07, .012, (.008, .008, .009), "mat")

    def ampli(r, x, y, z, w=.40, c=(.55, .55, .56)):
        """An amplifier and its valves, lit."""
        bloc(x - w / 2, x + w / 2, y, y + .24, z, z + .075, c, "chrome", .008), bloc(x - w / 2, x + w / 2, y - .006, y, z + .006, z + .069, (.05, .05, .055), "metal", .003)
        for i in range(4):
            disque(x - w * .40 + i * w * .12, y - .006, z + .036, .015, .018, LAITON, "chrome", 24), bloc(x - w * .40 + i * w * .12 - .0015, x - w * .40 + i * w * .12 + .0015, y - .026, y - .024, z + .036, z + .050, NOIR, "mat", 0)
        for i in range(2):
            u = x + w * (.13 + .19 * i)
            bloc(u - w * .08, u + w * .08, y - .009, y - .006, z + .014, z + .060, (1, .66, .28), "lampe", 0), barre((u, y - .011, z + .018), (u + w * .05 * (1 - 2 * i), y - .011, z + .052), .0018, NOIR, "mat", 5)
        for i in range(3):
            u = x - w * .33 + i * w * .33
            bloc(u - w * .13, u + w * .13, y + .14, y + .23, z + .075, z + .165, (.030, .030, .034), "laque", .008)
        for i in range(5):
            u = x - w * .40 + i * w * .20
            cyl(u, y + .06, z + .075, .019, .014, (.04, .035, .03), "mat", 20), objet(garde(("valve", 0), lambda: tourne([(.015, 0), (.021, .015), (.022, .045), (.016, .066), (.009, .076), (.001, .080)], ["verre"], 24)), (u, y + .06, z + .089), (.95, .80, .62)), cyl(u, y + .06, z + .096, .0075, .038, (1, .36, .07), "neon", 12), cyl(u, y + .06, z + .150, .012, .012, (.30, .30, .32), "chrome", 16)

    def casque(x, y, z, c=NOIR, e=1.0, crochet=False):
        """Headphones, their band up."""
        def fait():
            fil([(.078 * math.cos(a), 0, .10 + .092 * math.sin(a)) for a in [math.pi * i / 16 for i in range(17)]], .010, c), fil([(.066 * math.cos(a), 0, .098 + .080 * math.sin(a)) for a in [math.pi * (.15 + .7 * i / 12) for i in range(13)]], .013, tuple(k * .5 for k in c), "tissu")
            for s in (-1, 1):
                barre((s * .078, 0, .10), (s * .082, 0, .055), .006, INOX, "chrome"), coussin(s * .083, 0, .045, .034, .085, .092, c, "laque", .7), coussin(s * .060, 0, .045, .028, .080, .086, (.03, .028, .028), "tissu", .7)
        groupe(fait, x, y, z, .5, e=e)
        if crochet:
            barre((x, y + .1, z + .175 * e), (x, y - .03, z + .175 * e), .007, INOX, "chrome")

    def bac(r, x0, x1, y0, y1, z, n, ks, c, dedans=.24):
        """A bin of sleeves: `n` files side by side, the first of each to the street, the others behind and a little higher."""
        bloc(x0 - .02, x1 + .02, y0 - .02, y0, z, z + .17, c, "bois", .006), bloc(x0 - .02, x1 + .02, y1, y1 + .02, z, z + .24, c, "bois", .006), bloc(x0 - .02, x1 + .02, y0, y1, z - .02, z, c, "bois", .004)
        w = (x1 - x0) / n
        for i in range(n + 1):
            bloc(x0 + i * w - .009, x0 + i * w + .009, y0, y1, z, z + .21, c, "bois", .004)
        for i in range(n):
            x, m = x0 + i * w + (w - .30) / 2, 9
            for j in range(m):
                k = r.choice(ks)
                a = feuille(k, x + r.uniform(-.008, .008), y0 + .02 + (y1 - y0 - .10) * j / m, z + .01 + .018 * j + r.uniform(0, .012), .295, .295, recul=-.13, penche=r.gauss(0, .012), ep=.005)
            # (The card that says what is behind.)
            cc = r.choice(VIVES)
            bloc(x + .02, x + .27, y1 - .05, y1 - .046, z + .30, z + .545, (.72, .69, .60), "mat", .003), bloc(x + .02, x + .27, y1 - .053, y1 - .05, z + .49, z + .545, cc, "mat", 0)
            for q in range(3):
                bloc(x + .06, x + .06 + r.uniform(.08, .17), y1 - .054, y1 - .053, z + .51 - q * .012 + .006, z + .514 - q * .012 + .006, BLANC, "mat", 0)

    # ---- Third trade.
    # (`p`: the colours of a shop made up at random; those of the trade itself if there are none.)
    POCH, NOYER, SARCELLE = list(range(24, 56)), (.22, .095, .04), (.020, .095, .105)

    def bas_disques(r, x0, p):
        NOYER = p["bois"] if p else (.22, .095, .04)
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"] if p else SARCELLE, "mat", 0)
        # Below, everywhere: backs of sleeves, pressed together.
        for z in (.06, .44):
            bloc(x0, x0 + 1, 1.0, 1.42, z - .03, z, NOYER, "bois", .004)
            for x1 in (x0 + .03, x0 + .52):
                x = x1
                while x < x1 + .44:
                    e = r.choice((.004, .006, .006, .008, .012))
                    if r.random() > .02:
                        a = bloc(x, x + e * .92, 1.05 + r.uniform(0, .015), 1.36, z, z + .305 + r.uniform(-.004, .003), teinte(r, *VIVES, (.70, .67, .58), (.03, .03, .035), (.60, .57, .50)), "mat", 0)
                    x += e
                if r.random() < .8:
                    bloc(x1 + .12, x1 + .15, 1.03, 1.05, z + .04, z + .33, (.72, .69, .60), "mat", 0)
        for x in (x0, x0 + .485, x0 + .97):
            bloc(x, x + .03, .99, 1.42, 0, .84, NOYER, "bois", .004)
        bloc(x0, x0 + 1, .97, 1.42, .82, .86, NOYER, "bois", .006)

    def mur_pochettes(r, x0, p=None):
        """Sleeves on their ledges, a lamp over them, their backs below."""
        bas_disques(r, x0, p)
        POCH, NOYER, k = r.sample(range(24, 56), 32), p["bois"] if p else (.22, .095, .04), 0
        # Sleeves on their ledges, each with its little lamp of brass above.
        for q in range(5):
            z = .90 + q * .372
            bloc(x0 + .01, x0 + .99, 1.33, 1.42, z - .022, z - .006, NOYER, "bois", .003), bloc(x0 + .01, x0 + .99, 1.325, 1.335, z - .022, z + .010, NOYER, "bois", .002)
            for t in range(3):
                x = x0 + .035 + t * .318
                if (k * 5 + q) % 11 == 3:
                    vinyle(x + .19, 1.385, z + .155, .148, VIVES[k % 8])
                feuille(POCH[k % 32], x, 1.36, z + .011, .30, .31, .12, r.gauss(0, .006), ep=.006), k and None
                if r.random() < .5:
                    bloc(x + .22, x + .285, 1.35, 1.355, z + .015, z + .045, (.80, .60, .08), "mat", 0)
                k += 1
        bloc(x0 + .05, x0 + .95, 1.18, 1.22, 2.80, 2.83, LAITON, "chrome", .004), bloc(x0 + .07, x0 + .93, 1.185, 1.215, 2.792, 2.80, (1, .72, .40), "neon", 0)
        signe(POCH[(k + 7) % 32], x0 + .06, 1.36, 2.86, .28), signe(POCH[(k + 12) % 32], x0 + .36, 1.36, 2.86, .28), signe(POCH[(k + 19) % 32], x0 + .66, 1.36, 2.86, .28)

    def mur_son(r, x0, p=None, quoi=None, calme=False):
        """Speakers, amplifiers, a tape that turns or helmets and turntables."""
        bas_disques(r, x0, p)
        NOYER, quoi = p["bois"] if p else (.22, .095, .04), r.randrange(2) if quoi is None else quoi
        # The wall of sound: speakers, amplifiers, a tape recorder.
        bloc(x0 + .02, x0 + .98, 1.40, 1.42, .86, 3.2, (.10, .045, .022), "bois", 0)
        for z in (1.42, 1.94, 2.42):
            bloc(x0, x0 + 1, 1.05, 1.42, z - .03, z, NOYER, "bois", .005), bloc(x0 + .05, x0 + .95, 1.07, 1.08, z - .043, z - .031, (1, .60, .28), "neon", 0)
        enceinte(x0 + .17, 1.10, .86, .26, .50, NOYER), enceinte(x0 + .83, 1.10, .86, .26, .50, NOYER), ampli(r, x0 + .5, 1.08, .87, .34), feuille(POCH[r.randrange(32)], x0 + .39, 1.38, 1.09, .22, .22)
        if quoi == 0:
            # Tape that turns.
            bloc(x0 + .27, x0 + .73, 1.12, 1.36, 1.42, 1.86, (.42, .42, .43), "metal", .012), bloc(x0 + .29, x0 + .71, 1.112, 1.12, 1.44, 1.56, NOIR, "laque", .004)
            for e in (-1, 1):
                u = x0 + .5 + e * .108
                disque(u, 1.115, 1.72, .098, .006, INOX, "chrome", 48), disque(u, 1.107, 1.72, .070 if e < 0 else .050, .010, (.10, .045, .025), "laque", 40), disque(u, 1.095, 1.72, .022, .012, INOX, "chrome")
                for j in range(3):
                    a = TAU * j / 3 + e
                    disque(u + .060 * math.cos(a), 1.106, 1.72 + .060 * math.sin(a), .022, .006, (.03, .03, .032), "mat", 20)
                bloc(u - .05, u + .05, 1.105, 1.112, 1.465, 1.525, (1, .70, .32), "lampe", 0)
            for j in range(5):
                bloc(x0 + .455 + j * .02, x0 + .470 + j * .02, 1.10, 1.112, 1.575, 1.595, (.5, .04, .03) if j == 4 else INOX)
            enceinte(x0 + .14, 1.12, 1.42, .20, .40, (.05, .05, .055), (.62, .60, .55)), enceinte(x0 + .86, 1.12, 1.42, .20, .40, (.05, .05, .055), (.62, .60, .55))
        else:
            for q in range(3):
                casque(x0 + .17 + q * .33, 1.22, 1.44, ((.45, .05, .03), (.62, .60, .55), (.05, .16, .30))[q], 1.55)
        for q in range(3 if quoi == 0 else 2):
            w = .32 if quoi == 0 else .48
            if quoi == 0:
                ampli(r, x0 + .18 + q * w, 1.10, 1.94, .28, (.62, .45, .20) if q == 1 else (.55, .55, .56))
            else:
                platine(x0 + .26 + q * w, 1.28, 2.02, 1.05, c=VIVES[q * 5])
        if calme:
            # (Bare slats, where a word hangs before it.)
            for q in range(20):
                bloc(x0 + .012 + q * .049, x0 + .040 + q * .049, 1.34, 1.40, 2.42, 3.18, tuple(k * .62 for k in NOYER), "bois", .004)
        else:
            enceinte(x0 + .20, 1.10, 2.42, .34, .74, NOYER, n=1), enceinte(x0 + .80, 1.10, 2.42, .34, .74, NOYER, n=1)
            vinyle(x0 + .5, 1.36, 2.98, .125, (.62, .44, .05)), vinyle(x0 + .5, 1.36, 2.66, .125, (.05, .22, .36))

    def comptoir_disques(r, x0, p=None):
        """A bin of sleeves, those on its front, a card for each kind."""
        c = p["bois"] if p else NOYER
        bloc(x0 + .01, x0 + .99, .32, 1.0, .06, .60, tuple(q * .5 for q in c), "bois", .008), bloc(x0 + .03, x0 + .97, .36, .96, 0, .06, NOIR)
        for q in range(3):
            feuille(r.choice(POCH), x0 + .035 + q * .318, .30, .20, .285, .285), bloc(x0 + .025 + q * .318, x0 + .335 + q * .318, .30, .32, .15, .19, c, "bois", .004)
        bac(r, x0 + .03, x0 + .97, .34, .86, .62, 3, POCH, c)

    def etal_platine(r, x0, p=None):
        """In the window: a turntable, a loudspeaker, valves, the record of the day."""
        c, k = p["bois"] if p else NOYER, r.sample(POCH, 3)
        bloc(x0 + .02, x0 + .98, .08, .52, .44, .50, c, "bois", .01)
        platine(x0 + .27, .30, .61, .85, c, 0, r.choice(VIVES)), enceinte(x0 + .64, .26, .50, .24, .50, c, r.choice([(.60, .40, .10), (.62, .60, .55)])), casque(x0 + .64, .34, 1.0, r.choice(VIVES), 1.2)
        bloc(x0 + .05, x0 + .50, .44, .52, .50, .92, c, "bois", .008), chevalet(k[0], x0 + .06, .455, .22, .92), chevalet(k[1], x0 + .28, .455, .22, .92), ampli(r, x0 + .87, .22, .50, .20)

    def etal_radio(r, x0, p=None):
        """In the window: the great portable set, its two loudspeakers; a bin of singles, cassettes in piles."""
        c, t = p["bois"] if p else NOYER, r.choice([(.55, .55, .56), (.60, .05, .03), (.04, .16, .20)])
        bloc(x0 + .02, x0 + .98, .08, .52, .44, .50, c, "bois", .01), bloc(x0 + .06, x0 + .60, .34, .50, .50, .60, c, "bois", .006)
        x, z = x0 + .33, .60
        bloc(x - .27, x + .27, .36, .48, z, z + .29, t, "laque", .016), fil([(x - .22, .42, z + .28), (x - .21, .42, z + .36), (x + .21, .42, z + .36), (x + .22, .42, z + .28)], .010, INOX, "chrome", False)
        for e in (-1, 1):
            disque(x + e * .170, .358, z + .125, .088, .012, INOX, "chrome", 40), disque(x + e * .170, .350, z + .125, .078, .010, (.03, .03, .034), "mat", 40), disque(x + e * .170, .342, z + .125, .030, .012, (.40, .40, .42), "metal", 28), disque(x + e * .170, .356, z + .245, .024, .008, NOIR, "mat", 24)
        bloc(x - .070, x + .070, .350, .362, z + .035, z + .125, NOIR, "laque", .005), bloc(x - .054, x + .054, .344, .351, z + .052, z + .108, (.74, .70, .58), "mat", .002), bloc(x - .115, x + .115, .350, .362, z + .200, z + .262, (.05, .05, .055), "laque", .003), bloc(x - .105, x + .105, .347, .351, z + .210, z + .235, (1, .62, .25), "lampe", 0)
        for q in range(9):
            bloc(x - .070 + q * .0165, x - .058 + q * .0165, .346, .356, z + .145, z + .172, (.6, .05, .03) if q == 8 else INOX, "chrome", .002)
        for e in (-1, 1):
            disque(x + e * .022, .343, z + .080, .010, .003, NOIR, "mat", 16)
        # Singles in their box; cassettes.
        for q in range(9):
            feuille(r.choice(POCH), x0 + .66 + r.uniform(-.004, .004), .22 + q * .026, .52 + q * .010, .24, .24, recul=-.14, ep=.004)
        bloc(x0 + .645, x0 + .915, .19, .205, .50, .64, c, "bois", .005), bloc(x0 + .645, x0 + .66, .19, .50, .50, .64, c, "bois", .004), bloc(x0 + .90, x0 + .915, .19, .50, .50, .64, c, "bois", .004)
        for q in range(4):
            u = x0 + .07 + q * .135
            for t_ in range(r.randint(2, 4)):
                a = r.uniform(-.004, .004)
                bloc(u + a, u + .105 + a, .18, .25, .50 + t_ * .019, .517 + t_ * .019, r.choice(VIVES + [BLANC, NOIR]), "laque", .002), bloc(u + .02 + a, u + .085 + a, .178, .18, .504 + t_ * .019, .513 + t_ * .019, BLANC, "mat", 0)

    def pendu_disques(r, x0, p=None):
        """Records on their threads, small lamps of every colour."""
        for i in range(3):
            x, R = x0 + .18 + i * .32, r.choice((.16, .115, .14))
            z = 2.90 - r.uniform(.04, .24)
            vinyle(x, .28 + .04 * (i % 2), z, R, r.choice(VIVES), teint=r.choice([(.014, .013, .016), (.014, .013, .016), (.45, .03, .02), (.62, .40, .04), (.03, .16, .24)])), barre((x, .28 + .04 * (i % 2), z + R), (x, .28 + .04 * (i % 2), 3.2), .0025, INOX, "chrome", 6)
        guirlande(x0, x0 + 1, .12, 3.16, .12, 7, [(1, .12, .015), (1, .02, .02), (.02, .14, 1), (.02, .55, .06)])

    def disquaire(r, plan):
        if plan == "fond":
            mur(SARCELLE), mur_pochettes(r, 0), mur_son(r, 1, None, 0, True), mur_son(r, 2, None, 1, True), mur_pochettes(r, 3)
        elif plan == "milieu":
            for x0 in (.10, 2.62):
                bloc(x0 - .03, x0 + 1.31, .32, 1.0, .06, .60, (.10, .045, .022), "bois", .008), bloc(x0, x0 + 1.28, .36, .96, 0, .06, NOIR)
                for q in range(4):
                    feuille(POCH[int(x0 * 9) % 7 + q * 6], x0 + .02 + q * .318, .30, .20, .285, .285), bloc(x0 + .01 + q * .318, x0 + .315 + q * .318, .30, .32, .15, .19, NOYER, "bois", .004)
                bac(r, x0, x0 + 1.28, .34, .86, .62, 4, POCH, NOYER)
            # Behind: the counter, two turntables, the one who listens.
            bloc(1.50, 2.54, .72, 1.12, 0, .92, NOYER, "bois", .008), bloc(1.46, 2.58, .68, 1.16, .92, .96, (.45, .24, .11), "bois", .008)
            for i in range(5):
                bloc(1.52 + i * .204, 1.70 + i * .204, .70, .72, .10, .84, tuple(k * 1.35 for k in NOYER), "bois", .010)
            signe(27, 1.80, .69, .28, .44)
            platine(1.74, .92, .97, .42), platine(2.32, .92, .97, .42, c=(.05, .22, .36)), bloc(1.985, 2.075, .76, .98, .96, 1.03, (.05, .05, .055), "laque", .006)
            for i in range(4):
                bloc(1.995 + i * .020, 2.005 + i * .020, .752, .76, .975, 1.02, ((.2, 1, .3), (.2, 1, .3), (1, .7, .1), (1, .1, .05))[i], "neon", 0)
            personne(2.03, 1.25, (.52, .24, .035), (.05, .06, .10), (.20, .10, .06), (.012, .010, .010), ((-.30, -.10, 1.15), (.32, -.06, 1.18)), ((-.22, -.30, 1.08), (.16, -.06, 1.60)), (1, 1, 1), None, 0, True, True, coupe=1), casque(2.03, 1.245, 1.565, (.50, .05, .035), 1.15)
        else:
            etal_platine(r, .02), etal_radio(r, 2.98), pendu_disques(r, .02), pendu_disques(r, 3.0)
            # (The word has the middle for itself, before bare slats.)
            mots("VINYLES", 2, .20, 2.72, .29, (1, .14, .02), nom="ariblk", trait=.008)
            for q in range(3):
                anneau(2, .22, 2.60, .50 - q * .06, .006, ((1, .03, .18), (1, .32, .04), (.03, .40, 1))[q], "tube", .055 - q * .015)
            guirlande(1.0, 3.0, .12, 3.16, .08, 13, [(1, .12, .015), (1, .02, .02), (.02, .14, 1), (.02, .55, .06)])

    # ---- What hangs on the boards of the last trade. Each hangs from (x, z), its top.
    def cle_mixte(x, y, z, L, c=INOX):
        R, w = L * .115, L * .042
        decoupe([[(-w, -L * .86), (w, -L * .86), (w * .85, -L * .18), (-w * .85, -L * .18)]], x, y, z, .006, c, "chrome")
        decoupe([[(R * math.cos(a), -R + R * math.sin(a)) for a in [math.radians(128 + 284 * i / 26) for i in range(27)]] + [(R * .50, -R * .15), (R * .50, -R * 1.05), (R * .22, -R * 1.30), (-R * .22, -R * 1.30), (-R * .50, -R * 1.05), (-R * .50, -R * .15)]], x, y - .001, z, .008, c, "chrome", 0)
        q = -L + R * .85
        decoupe([[(R * .85 * math.cos(TAU * i / 32), q + R * .85 * math.sin(TAU * i / 32)) for i in range(32)], [(R * .48 * math.cos(TAU * i / 12), q + R * .48 * math.sin(TAU * i / 12)) for i in range(12)]], x, y - .001, z, .008, c, "chrome")

    def cle_molette(x, y, z, L):
        decoupe([[(u * L, (v - 1) * L) for u, v in lisse([(-.045, .0), (.045, .0), (.055, .30), (.045, .62), (.12, .74), (.13, .86), (.07, .98), (.045, .88), (.045, .80), (-.03, .80), (-.06, .97), (-.13, .92), (-.12, .74), (-.05, .62), (-.055, .30)], n=4)], [(.022 * L * math.cos(TAU * i / 14), (.055 - 1) * L + .022 * L * math.sin(TAU * i / 14)) for i in range(14)]], x, y, z, .010, INOX, "chrome")
        disque(x + .02 * L, y - .005, z - L * .285, L * .030, .008, NOIR, "metal", 20), bloc(x - .026 * L, x + .026 * L, y - .009, y - .004, z - .86 * L, z - .48 * L, (.45, .03, .02), "laque", .003)

    def marteau(r, x, y, z, L=.32, sorte=0):
        manche = teinte(r, (.46, .24, .09), (.52, .29, .12)) if sorte != 1 else (.03, .03, .035)
        objet(tourne([(.013, 0), (.017, .01), (.018, L * .28), (.012, L * .50), (.011, L * .92), (.014, L)], ["bois" if sorte != 1 else "laque"], 20, plat=.75), (x, y, z - L), manche)
        if sorte == 1:
            bloc(x - .020, x + .020, y - .016, y + .016, z - L * .98, z - L * .58, (.55, .20, .02), "laque", .012)
        if sorte == 2:
            bloc(x - .070, x + .070, y - .032, y + .032, z - .055, z + .025, (.50, .30, .13), "bois", .010)
        else:
            decoupe([[(-.020, -.018), (.024, -.018), (.046, -.012), (.046, .014), (.024, .018), (-.018, .020), (-.050, .016), (-.080, -.006), (-.094, -.034), (-.070, -.020), (-.046, -.008)]], x, y, z, .018, (.32, .33, .35), "metal", 0, 1.15)
            a = cyl(x + .050, y, z, .021, .022, INOX, "chrome", 24)
            a.rotation_euler = (0, math.pi / 2, 0)

    def pince(r, x, y, z, L=.19, c=(.50, .03, .02), long=False):
        """Pliers, jaws up."""
        for e in (-1, 1):
            fil([(x + e * .004, y, z - L * .36), (x + e * .022, y, z - L * .48), (x + e * .026, y, z - L * .70), (x + e * .018, y, z - L)], .0085, c), decoupe([[(e * .001, 0 if long else -.012), (e * .008, 0 if long else -.008), (e * .019, -L * .24), (e * .014, -L * .40), (-e * .008, -L * .42), (e * .001, -L * .22)]], x, y - .002 * e, z, .010, (.34, .35, .37), "metal")
        disque(x, y - .005, z - L * .33, .012, .008, INOX, "chrome", 20)

    def tournevis(x, y, z, L, c):
        objet(garde(("manche", 0), lambda: tole(1, 1, lambda s, t: ((.0145 - .004 * abs(2 * t - 1.1) ** 3 + .0016 * math.cos(6 * TAU * s)) * math.cos(TAU * s), (.0145 - .004 * abs(2 * t - 1.1) ** 3 + .0016 * math.cos(6 * TAU * s)) * math.sin(TAU * s), .095 * t), "laque", (48, 14))), (x, y, z - .095), c), cyl(x, y, z - .008, .011, .010, NOIR), barre((x, y, z - .095), (x, y, z - L), .0042, INOX, "chrome", 10), bloc(x - .006, x + .006, y - .002, y + .002, z - L - .010, z - L, INOX, "chrome", 0)

    def scie(r, x, y, z, L=.46, a=0.0):
        """A handsaw, its teeth down."""
        n = 34
        lame = [(0, .055), (0, -.055)] + [(L * (i + .5 * k) / n, -.055 + .028 * (i / n) - (.0 if k else .009)) for i in range(n) for k in (0, 1)] + [(L, -.022), (L, .012)]
        decoupe([lame], x, y, z, .002, (.62, .63, .64), "metal", a, 1, .0006)
        decoupe([lisse([(.05, .070), (-.045, .085), (-.115, .050), (-.105, .012), (-.128, -.050), (-.085, -.085), (-.020, -.066), (.035, -.062), (.028, 0)], n=6), lisse([(-.022, .040), (-.066, .036), (-.070, -.028), (-.030, -.042)], n=6)], x, y - .002, z, .020, teinte(r, (.42, .19, .07), (.48, .05, .03), (.52, .30, .13)), "bois", a, 1, .004)
        s, k = math.sin(math.radians(a)), math.cos(math.radians(a))
        for u, v in ((.012, .035), (.016, -.030)):
            disque(x + u * k - v * s, y - .015, z + u * s + v * k, .007, .004, LAITON, "chrome", 14)

    def scie_metaux(x, y, z):
        fil([(x, y, z - .08), (x, y, z), (x + .03, y, z + .01), (x + .29, y, z + .01), (x + .31, y, z), (x + .31, y, z - .085)], .008, INOX, "chrome", False), bloc(x, x + .31, y - .002, y + .002, z - .092, z - .078, (.10, .16, .36), "laque", 0)
        decoupe([lisse([(0, .012), (-.045, .010), (-.105, -.04), (-.115, -.10), (-.080, -.11), (-.055, -.06), (0, -.03)], n=5)], x, y, z - .07, .018, (.50, .04, .025), "laque", biseau=.004)

    def ciseaux(x, y, z, L=.22, c=(.50, .20, .02)):
        for e in (-1, 1):
            decoupe([[(0, 0), (e * .012, -L * .1), (e * .010, -L * .55), (-e * .012, -L * .60), (-e * .006, -L * .4)]], x, y - .003 * e, z, .003, INOX, "chrome", e * 5), anneau(x - e * .026, y, z - L * .84, .020, .0065, c, "laque", .032)
        disque(x, y - .005, z - L * .50, .007, .005, INOX, "chrome", 14)

    def equerre(x, y, z, L=.22):
        decoupe([[(0, 0), (.026, 0), (.026, -L + .026), (L * .72, -L + .026), (L * .72, -L), (0, -L)]], x, y, z, .003, (.62, .63, .64), "metal")
        for i in range(1, 16):
            bloc(x + (.004 if i % 5 else 0), x + .012, y - .004, y - .003, z - i * .0122, z - i * .0122 + .002, NOIR, "mat", 0)

    def niveau(x, y, z, L=.5, c=(.62, .40, .02)):
        bloc(x, x + L, y - .012, y + .012, z - .055, z, c, "laque", .004), bloc(x + .02, x + L - .02, y - .014, y - .012, z - .047, z - .008, tuple(k * .55 for k in c), "laque", 0)
        for u in (.12, .5, .88):
            disque(x + L * u, y - .012, z - .0275, .021, .006, NOIR), bloc(x + L * u - .017, x + L * u + .017, y - .021, y - .018, z - .034, z - .021, (.50, .95, .10), "lampe", .002)

    def perceuse(x, y, z, c=(.02, .20, .24), turn=0):
        """A drill, from its side, standing on its battery."""
        def fait():
            bloc(-.055, .055, -.035, .035, 0, .055, NOIR, "laque", .010), decoupe([lisse([(-.030, 0), (.022, 0), (.014, .06), (.020, .10), (-.040, .10), (-.044, .05)], n=5)], 0, 0, .05, .036, (.04, .04, .045), "laque", biseau=.006), decoupe([lisse([(-.085, .0), (.09, .0), (.105, .03), (.09, .066), (-.075, .068), (-.095, .034)], n=5)], 0, 0, .145, .046, c, "laque", biseau=.009)
            a = objet(tourne([(.026, 0), (.028, .012), (.027, .030), (.018, .050), (.008, .058)], ["laque"], 28), (.105, 0, .178), NOIR)
            a.rotation_euler = (0, math.pi / 2, 0)
            barre((.16, 0, .178), (.235, 0, .178), .0045, INOX, "chrome"), bloc(.014, .028, -.012, .012, .105, .135, (.50, .04, .02), "laque", .004)
            for i in range(4):
                bloc(-.070 + i * .014, -.063 + i * .014, -.034, -.030, .160, .195, NOIR, "mat", 0)
            for u in (.035, .075):
                disque(u, -.030, .180, .006, .005, INOX, "chrome", 12)
        groupe(fait, x, y, z, turn)

    def pot(r, x, y, z, R=.075, h=.16, c=None, coule=True):
        """A can of paint, some of it down its side."""
        c = c or teinte(r, *VIVES)
        cyl(x, y, z, R, h, INOX, "metal", 40), cyl(x, y, z + .018, R + .0012, h - .042, (.74, .73, .69), "mat", 40), cyl(x, y, z + h * .30, R + .002, h * .34, c, "mat", 40), objet(garde(("bord", R), lambda: tourne([(R * 1.03, 0), (R * 1.05, .005), (R * 1.03, .011), (R * .90, .011), (R * .88, .004), (.001, .004)], ["chrome"], 40)), (x, y, z + h - .006), INOX)
        fil([(x + R * math.cos(a), y - R * .72 * math.sin(a) - .004, z + h * .84 - R * .85 * math.sin(a)) for a in [math.pi * i / 14 for i in range(15)]], .0025, INOX, "chrome")
        if coule and r.random() < .45:
            for _ in range(3):
                a = r.uniform(-2.3, -.9)
                barre((x + R * 1.03 * math.cos(a), y + R * 1.03 * math.sin(a), z + h), (x + R * 1.03 * math.cos(a), y + R * 1.03 * math.sin(a), z + h * r.uniform(.45, .8)), .006, c, "laque", 10)

    def bobine(x0, x1, y, z, R, c, plein=.8):
        """A reel on its rod, seen from its side: the turns of its cable."""
        w, q = x1 - x0, R * plein
        n = max(5, int(w / .021))
        a = objet(tourne([(.02, 0), (R, 0), (R, .008), (q, .009)] + [(q + (.007 if k % 2 else -.004), .009 + (w - .018) * k / (2 * n)) for k in range(1, 2 * n)] + [(q, w - .009), (R, w - .008), (R, w), (.02, w)], ["mat", "laque"], 40, [0, 0, 0] + [1] * (2 * n) + [0, 0, 0]), (x0, y, z), c)
        a.rotation_euler = (0, math.pi / 2, 0)
        for x in (x0 - .001, x1 - .007):
            b = cyl(x, y, z, R * 1.01, .008, (.40, .24, .12), "bois", 40)
            b.rotation_euler = (0, math.pi / 2, 0)

    def perfore(x0, x1, z0, z1, y, c):
        """A board and its holes."""
        bloc(x0, x1, y, y + .02, z0, z1, c, "laque", .004)
        v, f, p = [], [], .045
        for i in range(1, int((x1 - x0) / p)):
            for j in range(1, int((z1 - z0) / p)):
                n = len(v)
                v += [(x0 + i * p + .0065 * math.cos(TAU * k / 8), y - .0008, z0 + j * p + .0065 * math.sin(TAU * k / 8)) for k in range(8)]
                f.append(tuple(range(n, n + 8)))
        objet(o["maille"](v, f, ["mat"]), (0, 0, 0), tuple(k * .16 for k in c))

    def etau(x, y, z, e=1.0, c=(.03, .13, .26)):
        """A vice, from its side."""
        def fait():
            cyl(0, 0, 0, .085, .025, c), cyl(0, 0, .025, .058, .03, c), decoupe([[(-.095, .055), (.055, .055), (.062, .10), (.054, .20), (.016, .20), (.004, .145), (-.115, .138), (-.125, .105)]], 0, 0, 0, .075, c, "laque", biseau=.007)
            decoupe([[(.105, .088), (.205, .088), (.212, .135), (.165, .150), (.158, .20), (.118, .20), (.112, .145)]], 0, 0, 0, .075, c, "laque", biseau=.007), bloc(-.02, .16, -.028, .028, .094, .126, INOX, "metal", .003), bloc(-.10, -.02, -.030, .030, .138, .150, INOX, "metal", .004), bloc(.04, .056, -.055, .055, .165, .205, INOX, "chrome", .003), bloc(.108, .124, -.055, .055, .165, .205, INOX, "chrome", .003)
            barre((.02, 0, .115), (.27, 0, .115), .014, INOX, "chrome", 16), boul(.27, 0, .115, .022, INOX, "chrome"), barre((.268, -.05, .03), (.268, -.05, .20), .0065, INOX, "chrome"), boul(.268, -.05, .03, .012, INOX, "chrome"), boul(.268, -.05, .20, .012, INOX, "chrome")
        groupe(fait, x, y, z, .12, e=e)

    def drone(x, y, z, e=1.0, tilt=.5, ouvert=True, c=(.55, .54, .50), turn=0.0):
        """A machine that flies; opened, its shell off and one arm short of its blades."""
        def fait():
            coussin(0, 0, .035, .20, .26, .075, c, "laque", .55)
            if ouvert:
                bloc(-.082, .082, -.108, .108, .070, .076, NOIR), feuille(62, -.075, .10, .078, .15, .20, .25, recul=-math.pi / 2, ep=.003)
                for u, v, w, h, k in ((-.03, .02, .05, .05, NOIR), (.035, -.04, .03, .04, INOX), (.03, .05, .04, .03, (.55, .40, .06))):
                    bloc(u - w / 2, u + w / 2, v - h / 2, v + h / 2, .080, .095, k, "laque", .003)
                for i in range(5):
                    fil([(-.06 + i * .03, -.09, .085), (-.10 + i * .045, -.14, .13), (-.08 + i * .05, -.19, .06)], .004, ((.6, .03, .02), (.02, .02, .02), (.65, .5, .04), (.03, .2, .5), (.04, .35, .1))[i])
            for i, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                p = (a * .27, b * .23)
                barre((a * .08, b * .09, .04), (*p, .045), .014, (.05, .05, .055)), cyl(*p, .015, .032, .055, (.35, .36, .38), "chrome"), cyl(*p, .070, .012, .018, LAITON, "chrome"), barre((*p, .02), (p[0] * 1.05, p[1] * 1.05, -.07), .008, NOIR), boul(p[0] * .93, p[1] * .93, .066, .009, (.1, 1, .3) if b > 0 else (1, .08, .05), "neon")
                if not (ouvert and i == 1):
                    g = .5 + i * .8
                    objet(tole(1, 1, lambda s, t: ((lambda q, v: (q * math.cos(g) - v * math.sin(g), q * math.sin(g) + v * math.cos(g), .012 * (t - .5) * (1 if q > 0 else -1)))((2 * s - 1) * .155, (t - .5) * .034 * (1 - .55 * abs(2 * s - 1) ** 2) * (1 if abs(2 * s - 1) > .1 else .5))), "laque", (40, 6)), (*p, .086), (.06, .06, .065))
            boul(0, -.15, .02, .035, NOIR), disque(0, -.178, .02, .018, .012, (.05, .15, .30))
        groupe(fait, x, y, z, turn, tilt, e=e)

    def coffre(r, x, y, z, w=.46, h=.20, c=(.42, .022, .018)):
        """A box of tools, its handle up."""
        bloc(x - w / 2, x + w / 2, y, y + .20, z, z + h * .72, c, "laque", .010), decoupe([[(-w / 2, 0), (w / 2, 0), (w / 2 - .02, h * .20), (w / 2 - .07, h * .28), (-w / 2 + .07, h * .28), (-w / 2 + .02, h * .20)]], x, y + .10, z + h * .73, .19, tuple(k * 1.2 for k in c), "laque", biseau=.004)
        fil([(x - .09, y + .10, z + h), (x - .085, y + .10, z + h + .05), (x + .085, y + .10, z + h + .05), (x + .09, y + .10, z + h)], .008, INOX, "chrome")
        for e in (-1, 1):
            bloc(x + e * w * .30 - .017, x + e * w * .30 + .017, y - .008, y, z + h * .56, z + h * .84, INOX, "chrome", .003)
        bloc(x - .07, x + .07, y - .003, y, z + h * .20, z + h * .45, (.72, .70, .62), "mat", 0)

    # ---- Fourth trade.
    TOLE, JAUNE = (.045, .13, .17), (.62, .40, .02)

    def panneau_outils(r, x0, p=None, k_=None):
        """A board of tools, over cans of paint."""
        k_ = r.randrange(2) if k_ is None else k_
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"] if p else (.50, .46, .38), "mat", 0)
        # A board of tools, over cans of paint.
        y = 1.34
        perfore(x0 + .01, x0 + .99, 1.0, 3.02, 1.36, (.58, .55, .47) if k_ else (.62, .44, .16))
        if k_ == 0:
            for q in range(9):
                cle_mixte(x0 + .09 + q * .095, y, 2.94, .15 + .024 * q)
            for q in range(5):
                marteau(r, x0 + .15 + q * .18, y, 2.42, (.32, .30, .36, .30, .33)[q], (0, 1, 2, 0, 1)[q])
            for q in range(7):
                pince(r, x0 + .10 + q * .133, y, 1.96, .20, ((.50, .03, .02), (.03, .12, .36), (.60, .40, .02))[q % 3], q % 2 == 1)
            for q in range(12):
                tournevis(x0 + .07 + q * .078, y, 1.66, .17 + .012 * (q % 5), ((.55, .04, .02), (.62, .42, .03), (.03, .16, .40), (.04, .26, .10))[q // 3])
            niveau(x0 + .06, y, 1.40, .50), scie_metaux(x0 + .67, y + .005, 1.37), cle_molette(x0 + .12, y, 1.32, .26), cle_molette(x0 + .25, y, 1.32, .22), equerre(x0 + .36, y, 1.30), ciseaux(x0 + .62, y, 1.27, .21), ciseaux(x0 + .75, y, 1.25, .19, (.03, .14, .36)), pince(r, x0 + .89, y, 1.25, .20, (.04, .26, .10))
        else:
            for q, a in enumerate((0, 0, 0)):
                scie(r, x0 + .20 + .02 * q, y, 2.90 - q * .185, .62 - q * .06, a)
            scie_metaux(x0 + .16, y, 2.36), scie_metaux(x0 + .62, y, 2.36)
            for q in range(4):
                cle_molette(x0 + .10 + q * .105, y, 2.18, .21 + .035 * q)
            for q in range(3):
                # Rollers for paint, and trowels.
                x = x0 + .57 + q * .155
                a = cyl(x - .055, y, 2.13, .024, .11, teinte(r, *VIVES), "tissu", 24)
                a.rotation_euler = (0, math.pi / 2, 0)
                fil([(x + .06, y, 2.13), (x + .068, y, 2.06), (x, y, 2.04), (x, y, 1.98)], .004, INOX, "chrome", False), cyl(x, y, 1.86, .012, .12, (.50, .04, .02))
            for q in range(5):
                x = x0 + .11 + q * .195
                decoupe([lisse([(-.05, 0), (.05, 0), (.044, -.06), (0, -.15), (-.044, -.06)], n=4)], x, y, 1.80 - .10, .002, INOX, "metal", 180, biseau=.0006), barre((x, y, 1.70), (x, y - .01, 1.66), .005, INOX, "chrome"), cyl(x, y - .01, 1.55, .013, .11, (.42, .20, .08), "bois")
            for q in range(8):
                pince(r, x0 + .08 + q * .118, y, 1.49, .18, VIVES[q % 4], q % 2 == 0)
            niveau(x0 + .05, y, 1.27, .56, (.45, .03, .02)), equerre(x0 + .68, y, 1.29, .24), marteau(r, x0 + .91, y, 1.27, .24, 2)
            for q in range(6):
                anneau(x0 + .09 + q * .09, y - .01, 1.13, .035, .009, VIVES[(q * 3) % 8], "mat")
        for z in (.05, .37, .69):
            bloc(x0 + .01, x0 + .99, 1.0, 1.40, z - .025, z, (.30, .31, .32), "metal", .003)
        bloc(x0 + .01, x0 + .99, 1.0, 1.40, .955, .985, (.30, .15, .07), "bois", .005)
        for z in (.05, .37):
            for q in range(6):
                c = teinte(r, *VIVES)
                pot(r, x0 + .09 + q * .164, 1.12, z, .073, .155, c)
                if q % 2 == 0 or z < .1:
                    pot(r, x0 + .09 + q * .164, 1.13, z + .158, .050, .10, c, False)
        for q in range(5):
            feuille(59 if q % 2 else 60, x0 + .03 + q * .192, 1.02, .69, .18, .16, ep=.2)
            bloc(x0 + .04 + q * .192, x0 + .19 + q * .192, 1.04, 1.2, .855, .925, (.42, .28, .15), "mat", .004)

    def tiroirs_vis(r, x0, p=None, k_=None):
        """Drawers by the hundred, reels of cable, bulbs."""
        k_ = r.randrange(2) if k_ is None else k_
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"] if p else (.50, .46, .38), "mat", 0)
        # Drawers for all that is small, over reels of cable, under bulbs.
        bloc(x0 + .02, x0 + .98, 1.12, 1.40, .98, 2.24, (.10, .13, .12) if k_ else (.20, .055, .03), "laque", .006)
        for q in range(8):
            for t in range(12):
                x, z = x0 + .035 + q * .1165, .995 + t * .1025
                c = teinte(r, TOLE, TOLE, (.06, .18, .15)) if k_ else teinte(r, (.46, .25, .11), (.40, .20, .08))
                sort = r.random() < .06
                y = 1.03 if sort else 1.10
                bloc(x, x + .111, y, y + .1, z, z + .097, c, "laque" if k_ else "bois", .005), bloc(x + .020, x + .091, y - .004, y, z + .052, z + .086, (.76, .72, .60), "mat", 0)
                # (On its card, what is inside: a screw, a nut, a washer.)
                k = (q + t * 3) % 4
                if k == 0:
                    bloc(x + .032, x + .078, y - .006, y - .004, z + .066, z + .072, NOIR, "mat", 0), bloc(x + .030, x + .036, y - .006, y - .004, z + .060, z + .078, NOIR, "mat", 0)
                elif k == 1:
                    anneau(x + .055, y - .005, z + .069, .010, .0035, NOIR, "mat")
                else:
                    bloc(x + .030, x + .030 + .012 * (1 + k), y - .006, y - .004, z + .066, z + .073, (.45, .04, .03), "mat", 0)
                disque(x + .0555, y - .002, z + .025, .010, .018, LAITON if not k_ else INOX, "chrome", 16)
        bloc(x0, x0 + 1, 1.0, 1.42, .94, .975, BOIS, "bois", .006)
        bloc(x0 + .04, x0 + .96, 1.02, 1.03, .915, .930, (1, .80, .55), "neon", 0)
        for z, R, n in ((.18, .135, 4), (.62, .20, 3)):
            barre((x0 + .02, 1.18, z + .06), (x0 + .98, 1.18, z + .06), .012, INOX, "chrome")
            for q in range(n):
                w = .94 / n
                bobine(x0 + .035 + q * w, x0 + .02 + (q + 1) * w, 1.18, z + .06, R, r.choice([(.55, .03, .02), (.60, .42, .02), (.03, .13, .40), (.04, .26, .08), (.02, .02, .025), (.60, .22, .02), (.62, .60, .55)]), r.uniform(.62, .90))
        for x in (x0, x0 + .98):
            bloc(x, x + .02, 1.0, 1.42, 0, 2.30, (.30, .31, .32), "metal", .003)
        # The bulbs to be tried, each lit, on their plank.
        bloc(x0, x0 + 1, 1.05, 1.42, 2.26, 2.30, BOIS, "bois", .006), bloc(x0 + .02, x0 + .98, 1.36, 1.41, 2.32, 3.02, (.14, .07, .035), "bois", .008)
        for q in range(6):
            for t in range(2):
                x, z, k = x0 + .10 + q * .16, 2.42 + t * .34, (q + t * 2 + k_) % 4
                cyl(x, 1.27, z - .05, .021, .045, LAITON if t else INOX, "chrome"), cyl(x, 1.27, z - .115 + .0, .030, .065, NOIR, "laque")
                c = ((.80, .42, .12), (.78, .56, .30), (.45, .62, .80), (.80, .32, .07))[k]
                objet(garde(("amp", k), lambda: tourne([[(.018, 0), (.022, .02), (.045, .065), (.050, .095), (.040, .125), (.018, .142), (.001, .146)], [(.018, 0), (.028, .02), (.062, .07), (.066, .10), (.050, .14), (.022, .158), (.001, .162)], [(.018, 0), (.022, .01), (.022, .15), (.012, .165), (.001, .168)], [(.018, 0), (.022, .015), (.036, .045), (.034, .075), (.014, .125), (.001, .14)]][k], ["lampe"], 28)), (x, 1.27, z - .005), c)
        for q in range(4):
            bloc(x0 + .02 + q * .245, x0 + .25 + q * .245, 1.30, 1.36, 3.03, 3.19, teinte(r, (.42, .28, .15), (.36, .22, .11)), "mat", .004), feuille((59, 61, 60, 59)[q], x0 + .06 + q * .245, 1.29, 3.05, .13, .12)

    def serrurerie(r, x0, p=None):
        """Keys by the hundred on their hooks, padlocks, handles, bolts; pipes and taps of brass below."""
        bois = p["bois"] if p else BOIS
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"] if p else (.50, .46, .38), "mat", 0)
        bloc(x0 + .02, x0 + .98, 1.37, 1.41, 2.10, 3.04, (.42, .035, .025), "laque", .008)
        for j in range(7):
            barre((x0 + .05, 1.36, 2.99 - j * .125), (x0 + .95, 1.36, 2.99 - j * .125), .0035, INOX, "chrome", 6)
            for i in range(15):
                if r.random() < .08:
                    continue
                x, z, c = x0 + .08 + i * .06, 2.985 - j * .125, r.choice([LAITON, LAITON, INOX, CUIVRE])
                anneau(x, 1.352, z - .016, .013, .0045, c), bloc(x - .0035, x + .0035, 1.350, 1.356, z - .088, z - .028, c, "chrome", .001)
                for q in range(r.randint(2, 3)):
                    bloc(x + .003, x + .003 + r.uniform(.006, .013), 1.350, 1.356, z - .086 + q * .013, z - .079 + q * .013, c, "chrome", 0)
        # Padlocks in rows, from the great to the small; handles of doors.
        bloc(x0 + .02, x0 + .98, 1.38, 1.41, 1.42, 2.06, (.05, .13, .15), "laque", .006)
        for i in range(6):
            x, e, c = x0 + .11 + i * .155, 1.25 - .11 * i, (LAITON, INOX, CUIVRE)[i % 3]
            z = 1.80
            bloc(x - .045 * e, x + .045 * e, 1.33, 1.37, z, z + .075 * e, c, "metal", .008), fil([(x + .028 * e * math.cos(q), 1.35, z + .075 * e + .040 * e * math.sin(q)) for q in [math.pi * u / 12 for u in range(13)]], .007 * e, INOX, "chrome"), disque(x, 1.33, z + .040 * e, .008 * e, .003, NOIR, "mat", 14), bloc(x - .003, x + .003, 1.326, 1.33, z + .015 * e, z + .038 * e, NOIR, "mat", 0)
        for i in range(5):
            x, c = x0 + .10 + i * .195, (LAITON, INOX, NOIR, CUIVRE, LAITON)[i]
            bloc(x - .022, x + .022, 1.365, 1.38, 1.47, 1.70, c, "chrome", .008), barre((x, 1.37, 1.63), (x, 1.32, 1.63), .010, c, "chrome"), fil([(x, 1.32, 1.63), (x + .05, 1.315, 1.632), (x + .105, 1.32, 1.622)], .011, c, "chrome"), disque(x, 1.365, 1.55, .009, .003, NOIR, "mat", 14), bloc(x - .003, x + .003, 1.360, 1.365, 1.515, 1.548, NOIR, "mat", 0)
        # Taps on their plank; pipes of copper that go from one to the other.
        bloc(x0, x0 + 1, 1.04, 1.42, 1.34, 1.375, bois, "bois", .006)
        for i in range(4):
            x, c = x0 + .14 + i * .24, (LAITON, INOX, CUIVRE, INOX)[i]
            cyl(x, 1.20, 1.375, .030, .012, c, "chrome"), fil([(x, 1.20, 1.38), (x, 1.20, 1.50), (x, 1.17, 1.545), (x, 1.10, 1.545), (x, 1.08, 1.50)], .012, c, "chrome")
            for e in (-1, 1):
                barre((x, 1.20, 1.43), (x + e * .055, 1.20, 1.43), .008, c, "chrome"), boul(x + e * .060, 1.20, 1.435, .017, (.60, .05, .03) if e < 0 else (.04, .16, .42), "laque")
        for i in range(9):
            z = .96 + .038 * i
            barre((x0 + .03, 1.30 - .02 * (i % 2), z), (x0 + .97, 1.30 - .02 * (i % 2), z), .015, (CUIVRE, INOX, (.62, .60, .55))[i // 3], "metal" if i < 6 else "laque", 16)
        for x in (x0 + .16, x0 + .80):
            bloc(x, x + .04, 1.24, 1.42, .92, 1.31, NOIR, "metal", .003)
        for j in range(3):
            z = .06 + j * .29
            bloc(x0 + .01, x0 + .99, 1.0, 1.42, z - .025, z, (.30, .31, .32), "metal", .003)
            for i in range(4):
                c = r.choice([(.55, .04, .025), (.04, .16, .36), JAUNE, (.05, .24, .12)])
                bloc(x0 + .035 + i * .238, x0 + .255 + i * .238, 1.04, 1.36, z, z + .14, c, "laque", .010), bloc(x0 + .095 + i * .238, x0 + .195 + i * .238, 1.034, 1.04, z + .05, z + .10, BLANC, "mat", .002)
                for _ in range(8):
                    boul(x0 + .06 + i * .238 + r.uniform(0, .17), 1.10 + r.uniform(0, .1), z + .145 + r.uniform(0, .02), r.uniform(.014, .024), r.choice((INOX, LAITON, CUIVRE)), "chrome")

    def etabli_vis(r, x0, p=None):
        """A metre of the bench: planks, drawers, a vice or a drill, trays of screws."""
        c = p["bois"] if p else (.36, .19, .085)
        bloc(x0, x0 + 1, .42, 1.02, .86, .93, c, "bois", .010), bloc(x0, x0 + 1, .46, 1.0, .20, .24, tuple(k * .8 for k in c), "bois", .006)
        for x in (x0 + .02, x0 + .90):
            bloc(x, x + .08, .46, .56, 0, .86, tuple(k * .8 for k in c), "bois", .008)
        for i in range(2):
            bloc(x0 + .13 + i * .38, x0 + .48 + i * .38, .44, .9, .70, .85, p["accent"] if p else TOLE, "laque", .006), bloc(x0 + .23 + i * .38, x0 + .38 + i * .38, .425, .44, .775, .79, INOX, "chrome", .003)
        coffre(r, x0 + .34, .50, .24, .42, .22, r.choice(VIVES))
        for i in range(2):
            pot(r, x0 + .66 + i * .18, .62, .24, .075, .16), pot(r, x0 + .66 + i * .18, .64, .403, .055, .11, None, False)
        r.choice([lambda: etau(x0 + .22, .62, .93, 1.15, r.choice([(.03, .13, .26), (.42, .05, .03)])), lambda: perceuse(x0 + .24, .58, .93, r.choice([(.55, .20, .02), (.02, .20, .24)]))])()
        for i in range(4):
            x, q = x0 + .50 + i * .118, r.choice(VIVES)
            bloc(x, x + .110, .52, .68, .93, .980, q, "laque", .006)
            for _ in range(9):
                boul(x + r.uniform(.018, .092), r.uniform(.54, .66), .982, .010, r.choice((INOX, LAITON, CUIVRE)), "chrome")
        marteau(r, x0 + .56, .84, 1.24, .30, r.randrange(3)), cyl(x0 + .56, .84, .93, .05, .12, (.30, .31, .32), "metal"), tournevis(x0 + .52, .83, 1.16, .17, r.choice(VIVES)), tournevis(x0 + .60, .82, 1.15, .17, r.choice(VIVES))

    def etal_peinture(r, x0, p=None):
        """In the window: cans in a pyramid, drills on their case."""
        bloc(x0 + .02, x0 + .98, .08, .52, .44, .50, p["bois"] if p else BOIS, "bois", .01)
        for q, (n, z) in enumerate(((3, .50), (2, .665), (1, .83))):
            for t in range(n):
                pot(r, x0 + .13 + q * .083 + t * .166, .34, z, .080, .162, r.choice(VIVES))
        bloc(x0 + .56, x0 + .96, .30, .50, .50, .58, (.30, .31, .32), "metal", .006), perceuse(x0 + .68, .36, .58, r.choice([(.55, .20, .02), (.62, .42, .02), (.02, .20, .24)]))
        for i in range(9):
            boul(x0 + .58 + i * .045, .19, .518, .016, (INOX, LAITON, CUIVRE)[i % 3], "chrome")
        # (Brushes in a pot.)
        cyl(x0 + .88, .38, .58, .045, .11, INOX, "metal")
        for i in range(5):
            a = (i - 2) * .16
            barre((x0 + .88, .38, .62), (x0 + .88 + .16 * math.sin(a), .38, .62 + .17 * math.cos(a)), .007, (.46, .24, .09), "bois"), bloc(x0 + .88 + .17 * math.sin(a) - .017, x0 + .88 + .17 * math.sin(a) + .017, .372, .388, .62 + .17 * math.cos(a), .68 + .17 * math.cos(a), r.choice(VIVES), "mat", .004)

    def etal_machine(r, x0, p=None):
        """In the window: a machine that flies on its box, reels, an oil lamp."""
        bloc(x0 + .02, x0 + .98, .08, .52, .44, .50, p["bois"] if p else BOIS, "bois", .01)
        coffre(r, x0 + .30, .24, .50, .46, .24, r.choice([(.42, .022, .018), (.03, .13, .30), (.05, .22, .12)])), drone(x0 + .30, .34, .86, .85, .50, False, r.choice([(.60, .20, .02), (.55, .54, .50), (.03, .22, .30)]))
        for u, z, R in ((.60, .635, .135), (.79, .635, .135), (.69, .885, .115)):
            bobine(x0 + u, x0 + u + .17, .32, z, R, r.choice([(.60, .42, .02), (.55, .03, .02), (.03, .13, .40), (.04, .26, .08)]), .85)

    def lampe_tempete(x, y, z, c, corde=None):
        """An oil lamp: its tank, its glass, its flame, its handle."""
        cyl(x, y, z, .055, .040, c, "laque", 30), cyl(x, y, z + .040, .034, .025, c, "laque", 24), en(objet(garde(("verre_l", 0), lambda: tourne([(.032, 0), (.050, .035), (.050, .065), (.034, .105)], ["verre"], 28)), (x, y, z + .065), (1, .62, .25)), "globe"), boul(x, y, z + .105, (.012, .012, .024), (1, .55, .15), "lampe"), cyl(x, y, z + .170, .040, .022, c, "laque", 24), cyl(x, y, z + .192, .026, .024, c, "laque", 20)
        for e in (-1, 1):
            fil([(x + e * .050, y, z + .03), (x + e * .066, y, z + .10), (x + e * .045, y, z + .18)], .0055, c)
        fil([(x - .055, y, z + .16), (x - .050, y, z + .25), (x, y, z + .285), (x + .050, y, z + .25), (x + .055, y, z + .16)], .0035, INOX, "chrome")
        if corde:
            barre((x, y, z + .285), (x, y, corde), .0035, INOX, "chrome", 6)

    def seau(r, x, y, z, c, corde=None):
        """A bucket, its rim, its handle up."""
        objet(garde(("seau", 0), lambda: tourne([(.075, 0), (.078, .006), (.108, .19), (.115, .196), (.108, .202), (.100, .19), (.072, .012), (.001, .012)], ["laque"], 40)), (x, y, z), c), fil([(x - .110, y, z + .185), (x - .09, y, z + .27), (x, y, z + .31), (x + .09, y, z + .27), (x + .110, y, z + .185)], .004, INOX, "chrome"), cyl(x, y, z + .302, .010, .016, (.40, .20, .08), "bois", 14)
        if corde:
            barre((x, y, z + .31), (x, y, corde), .0035, INOX, "chrome", 6)

    def pendu_outils(r, x0, p=None, k=None):
        """What hangs from the rail: buckets, oil lamps, cable in rings, a saw and hammers."""
        k = r.randrange(3) if k is None else k
        barre((x0, .30, 3.10), (x0 + 1, .30, 3.10), .016, INOX, "chrome", 16)
        if k == 0:
            for u, c in ((.17, JAUNE), (.46, (.03, .13, .40))):
                for q in range(7):
                    anneau(x0 + u + r.uniform(-.008, .008), .30 + .012 * (q % 3 - 1), 2.84 + r.uniform(-.008, .008), .105 + .006 * (q % 4), .007, c, "laque", .16 + .005 * (q % 3))
                bloc(x0 + u - .02, x0 + u + .02, .27, .33, 2.98, 3.03, NOIR), barre((x0 + u, .3, 3.0), (x0 + u, .3, 3.1), .006, INOX, "chrome", 8)
            seau(r, x0 + .80, .30, 2.62, (.55, .06, .03), 3.1)
        elif k == 1:
            lampe_tempete(x0 + .18, .30, 2.62, (.50, .05, .03), 3.1), seau(r, x0 + .50, .30, 2.70, (.42, .46, .46), 3.1), lampe_tempete(x0 + .82, .30, 2.58, (.05, .20, .24), 3.1)
        else:
            for i, u in enumerate((.12, .30, .48)):
                barre((x0 + u, .3, 3.10), (x0 + u, .3, 3.0), .004, INOX, "chrome", 6), marteau(r, x0 + u, .3, 2.98, .40, i)
            for u in (.62, .92):
                barre((x0 + u, .3, 3.1), (x0 + u, .31, 2.86), .003, INOX, "chrome", 6)
            scie_metaux(x0 + .61, .30, 2.86)

    def quincaillerie(r, plan):
        if plan == "fond":
            mur((.50, .46, .38)), panneau_outils(r, 0, None, 0), tiroirs_vis(r, 1, None, 1), panneau_outils(r, 2, None, 1), serrurerie(r, 3)
        elif plan == "milieu":
            # The bench: thick planks, a vice, the machine in pieces.
            bloc(.15, 2.95, .42, 1.02, .86, .93, (.36, .19, .085), "bois", .010)
            for j in range(3):
                bloc(.15, 2.95, .418, .42, .872 + j * .018, .874 + j * .018, (.12, .055, .025), "mat", 0)
            for x in (.22, 1.50, 2.78):
                bloc(x, x + .10, .46, .56, 0, .86, (.28, .14, .06), "bois", .008), bloc(x, x + .10, .88, .98, 0, .86, (.28, .14, .06), "bois", .008)
            bloc(.20, 2.90, .46, 1.0, .20, .24, (.28, .14, .06), "bois", .006)
            for i in range(3):
                bloc(.36 + i * .37, .71 + i * .37, .44, .9, .70, .85, (.045, .13, .17), "laque", .006), bloc(.46 + i * .37, .61 + i * .37, .425, .44, .775, .79, INOX, "chrome", .003)
            coffre(r, .62, .50, .24, .50, .24), coffre(r, 1.15, .52, .24, .40, .20, (.03, .13, .30))
            for i, c in enumerate(((.60, .42, .02), (.50, .04, .02), (.05, .24, .10), (.60, .60, .56), (.04, .14, .36))):
                pot(r, 1.74 + i * .20, .62, .24, .080, .17, c), pot(r, 1.74 + i * .20, .64, .413, .058, .12, c, False)
            for x in (.40, .80, 1.20, 1.60):
                bloc(x - .17, x + .17, .55, .85, .02, .17, teinte(r, (.42, .28, .15), (.36, .22, .11)), "mat", .005), bloc(x - .02, x + .02, .548, .55, .02, .17, (.62, .50, .30), "mat", 0)
            etau(.42, .62, .93, 1.25), drone(1.28, .70, 1.06, 1.25, .70), feuille(58, 1.78, .98, .93, .44, .44, .15, recul=-.12)
            # Trays of screws, the iron and its spring, blades taken off, tools laid down.
            for i in range(5):
                x, c = 1.76 + i * .105, VIVES[(i * 3) % 8]
                bloc(x, x + .098, .48, .62, .93, .975, c, "laque", .006)
                for _ in range(8):
                    boul(x + r.uniform(.018, .080), r.uniform(.50, .60), .977, .010, r.choice((INOX, LAITON, CUIVRE)), "chrome")
            bloc(2.36, 2.52, .60, .74, .93, 1.03, (.05, .05, .055), "laque", .008), bloc(2.38, 2.45, .595, .60, .975, 1.01, (.1, .9, 1), "neon", 0), disque(2.485, .60, .99, .014, .014, INOX, "chrome", 20)
            fil([(2.60 + .020 * math.cos(i * .9), .60 + .020 * math.sin(i * .9), .95 + .0032 * i) for i in range(40)], .003, INOX, "chrome"), barre((2.60, .60, 1.02), (2.66, .57, 1.17), .012, (.55, .20, .02)), fil([(2.66, .57, 1.17), (2.74, .58, 1.20), (2.76, .66, 1.0), (2.52, .72, .98)], .005, NOIR)
            tournevis(.86, .52, 1.12, .185, (.55, .04, .02)), tournevis(.90, .55, 1.12, .185, (.62, .42, .03)), cyl(.88, .54, .93, .045, .11, (.30, .31, .32), "metal"), barre((.905, .53, 1.0), (.925, .53, 1.13), .006, (.62, .40, .02)), barre((.86, .56, 1.0), (.84, .56, 1.14), .006, (.05, .2, .4))
            perceuse(2.76, .54, .93, turn=math.pi)
            lampe_bras(1.68, .92, .93, [(1.58, .92, 1.38), (1.80, .86, 1.80), (1.58, .78, 1.78)], (.05, .26, .16), .11)
            personne(2.28, 1.20, (.10, .16, .26), (.04, .05, .08), (.44, .26, .17), (.42, .40, .37), ((-.31, -.10, 1.16), (.31, -.10, 1.16)), ((-.34, -.30, 1.06), (.22, -.32, 1.12)), (.34, .16, .05), (.30, .15, .06), .05, False, True, coupe=4)
            # Ladder, brooms, a barrel of handles.
            for e in (0, .34):
                barre((3.12 + e, .70, 0), (3.17 + e * .85, .95, 1.92), .019, JAUNE)
            for j in range(6):
                t = (j + .7) / 6.6
                barre((3.12 + .05 * t, .70 + .25 * t, 1.92 * t), (3.46 + .0 * t, .70 + .25 * t, 1.92 * t), .015, INOX, "metal")
            objet(tourne([(.14, 0), (.17, .15), (.18, .28), (.17, .42), (.145, .55), (.13, .55), (.15, .40), (.001, .30)], ["bois"], 36), (3.74, .62, 0), (.30, .14, .05))
            for z in (.10, .44):
                cyl(3.74, .62, z, .177, .03, (.30, .31, .32), "metal", 40)
            for i in range(9):
                a, h = TAU * i / 9, r.uniform(1.05, 1.62)
                p, q = (3.74 + .07 * math.cos(a), .62 + .07 * math.sin(a), .35), (3.74 + .15 * math.cos(a), .62 + .10 * math.sin(a), h)
                barre(p, q, .012, teinte(r, (.46, .24, .09), (.52, .29, .12), (.45, .04, .03)), "bois")
                if i % 3 == 0:
                    bloc(q[0] - .10, q[0] + .10, q[1] - .02, q[1] + .02, h, h + .035, (.30, .15, .07), "bois", .005)
                    for k in range(22):
                        x = q[0] - .092 + k * .0088
                        barre((x, q[1], h + .035), (x + r.uniform(-.008, .008), q[1], h + .13), .0035, (.60, .42, .14) if i else (.05, .25, .30), "mat", 5)
                elif i % 3 == 1:
                    decoupe([lisse([(-.020, -.02), (.020, -.02), (.078, .01), (.080, .13), (.050, .20), (0, .245), (-.050, .20), (-.080, .13), (-.078, .01)], n=5)], q[0], q[1], h, .004, (.30, .31, .33), "metal", biseau=.003), barre((q[0], q[1] - .004, h - .04), (q[0], q[1] - .004, h + .09), .013, (.22, .23, .25), "metal")
        else:
            etal_peinture(r, .02), etal_machine(r, 2.98)
            barre((3, .30, 3.10), (4, .30, 3.10), .016, INOX, "chrome", 16)
            for i in range(3):
                pendu_outils(r, i, None, (0, 2, 1)[i])

    def pendu(f):
        """The same, but what hangs before the window is drawn out from under the lamps of the ceiling, which would burn it."""
        def g(r, plan):
            f(r, plan)
            if plan == "devant":
                bpy.context.view_layer.update()
                for a in bpy.context.scene.collection.objects:
                    if max((a.matrix_world @ Vector(p)).z for p in a.bound_box) > 2.2:
                        a.location.y -= .6
        return g

    OUTILS.update(locals())
    # (For etals_loisirs, which uses the tools of the record dealer and of the ironmonger.)
    globals()["OUTILS"] = dict(locals())
    return [pendu(f) for f in (barbier, tatoueur, disquaire, quincaillerie)]


if __name__ == "__main__":
    planches(sys.argv[1])
