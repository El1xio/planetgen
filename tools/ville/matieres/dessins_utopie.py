"""Les matières du style « utopie » : composite pâle coulé d'une pièce, nervures à fentes profondes, étages en retrait
tout en verre derrière leurs balcons, terrasses dallées, coques des colosses. Propre, mais on y vit : joints, trappes,
marques, coulures. Mêmes couches et mêmes cases que dessins.py ; le sol des places reste commun."""
import math

from dessins import OUT, UP, parts
from pieces import CONCRETE, DARK, GLASS, MORTAR, PAINT, STEEL, Panel


# ---------------------------------------------------------------- mots

def vitres(p, x0, x1, y0, y1, z, pas=1.3, own=None, clos=0.05):
    """Un vitrage en panneaux étroits ; un même numéro pour une pièce de un à quatre d'entre eux."""
    r = p.r
    n = max(round((x1 - x0) / pas), 1)
    w, left, mien = (x1 - x0) / n, 0, own
    for i in range(n):
        if own is None and left == 0:
            mien, left = r.random(), r.choice((1, 2, 2, 3, 4))
        left -= 1
        a, b = x0 + i * w, x0 + (i + 1) * w
        if r.random() < clos:
            p.box(a + 0.03, b - 0.03, y0, y1, -2.4, z + 0.05, 0.015, PAINT, tone=-0.10)
        else:
            p.box(a, b, y0, y1, -2.4, z, 0.0, GLASS, own=mien)
        if i:
            p.box(a - 0.022, a + 0.022, y0, y1, -2.4, z + 0.07, 0.008, STEEL, tone=-0.10)


def marques(p, x, y, z, h=0.34):
    """Un numéro peint, d'une écriture inventée : des traits, un carré, un biseau."""
    r, u, part = p.r, x, p.r.random()
    for i in range(r.choice((3, 4, 5))):
        w = r.choice((0.16, 0.22, 0.30)) * h / 0.34
        k = r.random()
        t = dict(part=part, tone=-0.27)
        if k < 0.35:
            p.box(u, u + 0.055, y, y + h, 0, z + 0.004, 0.0, PAINT, **t), p.box(u + 0.055, u + w, y + h * 0.42, y + h * 0.58, 0, z + 0.004, 0.0, PAINT, **t)
        elif k < 0.65:
            p.box(u, u + w, y + h - 0.055, y + h, 0, z + 0.004, 0.0, PAINT, **t), p.box(u, u + w, y, y + 0.055, 0, z + 0.004, 0.0, PAINT, **t)
        elif k < 0.82:
            p.prism([(u, y), (u + w * 0.45, y), (u + w, y + h), (u + w * 0.55, y + h)], 0, z + 0.004, 0.0, PAINT, **t)
        else:
            p.box(u, u + w, y, y + h * 0.55, 0, z + 0.004, 0.0, PAINT, **t)
        u += w + 0.09 * h / 0.34


def trappe(p, x0, x1, y0, y1, z, tone=0.0):
    """Une trappe à coins ronds, sa rainure, sa poignée."""
    p.soft(x0, x1, y0, y1, -0.3, z + 0.006, 0.12, 0.0, DARK)
    p.soft(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, -0.3, z + 0.02, 0.10, 0.015, PAINT, tone=tone)
    p.soft(x1 - 0.24, x1 - 0.12, y0 + 0.4 * (y1 - y0), y0 + 0.6 * (y1 - y0), 0, z + 0.05, 0.03, 0.012, STEEL)


def fente(p, x0, x1, y0, y1, z, fond=0.34, pas=1.0):
    """Une fente de lumière au fond d'un ébrasement aux bords rabattus."""
    p.frame(x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.12, 0.12, -1.5, z + 0.03, 0.05, PAINT, tone=0.04)
    p.box(x0, x1, y0, y1, -1.5, z - fond - 0.02, 0.0, DARK)
    if x1 - x0 > y1 - y0:
        vitres(p, x0, x1, y0, y1, z - fond, pas)
    else:
        n = max(round((y1 - y0) / 4.0), 1)
        for i in range(n):
            a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            p.box(x0, x1, a, b, -1.5, z - fond, 0.0, GLASS, own=p.r.random())
            if i:
                p.box(x0, x1, a - 0.05, a + 0.05, -1.5, z - 0.12, 0.02, STEEL, tone=-0.08)


# ---------------------------------------------------------------- 30 : nervures et fentes

def piliers(side, seed):
    """Trois cases de 8 m : de hautes nervures pâles, entre elles des fentes profondes où les étages sont allumés."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-2.4, DARK)

    def nervure(a, b, z, bord=0.10):
        # Des longueurs de deux ou trois étages, un joint creux entre elles.
        y = 4.0 * r.randrange(3)
        fin = y + side
        while y < fin - 0.1:
            h = min(4.0 * r.choice((2, 3)), fin - y)
            t = r.gauss(0.02, 0.022)
            for c, d in ((y, min(y + h, side)), (max(y, side), y + h)):
                if c >= side:
                    c, d = c - side, d - side
                if d - c > 0.1:
                    p.box(a, b, c + 0.012, d - 0.012, -2.4, z, bord, CONCRETE, tone=t)
            y += h

    def travee(a, b, balcon=0, fond=-1.25):
        # Entre deux nervures : à chaque étage un nez de dalle, un vitrage, parfois un balcon.
        for f in range(6):
            y = 4.0 * f
            p.box(a, b, y - 0.22, y + 0.24, -2.4, fond + 0.42, 0.04, CONCRETE, tone=-0.04 + r.gauss(0, 0.02))
            vitres(p, a, b, y + 0.24, y + 3.78, fond, 0.9, r.random(), 0.04)
            if balcon and f % balcon == 0:
                p.box(a, b, y - 0.16, y + 0.30, -2.4, -0.34, 0.05, CONCRETE, tone=0.03)
                p.box(a, b, y + 0.30, y + 1.18, -0.44, -0.40, 0.0, STEEL, tone=0.08)
                p.box(a, b, y + 1.18, y + 1.25, -0.48, -0.36, 0.015, STEEL, tone=-0.06)
            elif r.random() < 0.30:
                n = max(round((b - a) / 0.22), 2)
                for i in range(1, n):
                    u = a + (b - a) * i / n
                    p.box(u - 0.02, u + 0.02, y + 0.24, y + 3.78, fond, fond + 0.36, 0.006, STEEL, part=0.3, tone=0.02)
    for k in range(3):
        x = 8.0 * k
        # (Une demi-nervure à chaque bord de case, la même partout.)
        p.run(x - 0.55, x + 0.55, -2.4, 0.0, 0.16, CONCRETE, True, tone=0.02)
        for f in range(0, 6, 2):
            p.box(x - 0.56, x + 0.56, 4.0 * f - 0.018, 4.0 * f + 0.018, -0.2, 0.002, 0.0, MORTAR)
        if k == 0:
            nervure(x + 2.05, x + 2.75, -0.10), nervure(x + 5.25, x + 5.95, -0.10)
            travee(x + 0.55, x + 2.05), travee(x + 2.75, x + 5.25, 2), travee(x + 5.95, x + 7.45)
        elif k == 1:
            nervure(x + 1.75, x + 4.85, -0.22, 0.14)
            nervure(x + 2.9, x + 3.7, 0.06, 0.12)
            nervure(x + 6.05, x + 6.35, -0.40)
            travee(x + 0.55, x + 1.75), travee(x + 4.85, x + 6.05), travee(x + 6.35, x + 7.45)
            for f in (1, 4):
                fente(p, x + 2.10, x + 2.55, 4.0 * f + 0.9, 4.0 * f + 3.1, -0.22, 0.25)
        else:
            nervure(x + 3.75, x + 4.25, -0.05)
            travee(x + 0.55, x + 3.75, 1), travee(x + 4.25, x + 7.45, 3)
    return p


# ---------------------------------------------------------------- 31 : panneaux pâles

def champ(p, x0, x1, y0, y1, z=0.0, coupe=None, tone=0.0):
    """Un panneau, ou deux de part et d'autre d'un joint en biais."""
    r, g = p.r, 0.018
    t = tone + r.gauss(0, 0.022)
    if coupe is None:
        p.box(x0 + g, x1 - g, y0 + g, y1 - g, -0.8, z + r.uniform(-0.008, 0.008), 0.035, PAINT, tone=t)
        return
    a, b = coupe  # where the joint meets the lower and the upper side
    p.prism([(x0 + g, y0 + g), (a - g, y0 + g), (b - g, y1 - g), (x0 + g, y1 - g)], -0.8, z, 0.035, PAINT, tone=t)
    p.prism([(a + g, y0 + g), (x1 - g, y0 + g), (x1 - g, y1 - g), (b + g, y1 - g)], -0.8, z - 0.05, 0.035, PAINT, tone=tone + r.gauss(0, 0.022))


def plaques(side, seed):
    """Seize cases de 8 m : grands panneaux, joints droits ou en biais, trappes, ouïes, numéros ; peu de fentes."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.80, DARK)
    genres = ["calme", "fentes", "biais", "calme", "trappes", "calme", "haut", "biais", "fentes", "calme", "ouies", "calme", "biais", "haut", "calme", "trappes"]
    for k, genre in enumerate(genres):
        x0, y0 = 8.0 * (k % 4), 8.0 * (k // 4)
        x1, y1 = x0 + 8.0, y0 + 8.0
        if genre == "calme":
            c = r.choice((2.0, 4.0, 6.0))
            champ(p, x0, x1, y0, y0 + c), champ(p, x0, x0 + 8.0 - c, y0 + c, y1), champ(p, x0 + 8.0 - c, x1, y0 + c, y1)
            if r.random() < 0.7:
                marques(p, x0 + r.uniform(0.5, 1.6), y0 + c - 0.75, 0.01)
        elif genre == "biais":
            a = r.uniform(2.2, 4.6)
            s = r.choice((-1, 1)) * r.uniform(1.0, 2.0)
            champ(p, x0, x1, y0, y0 + 4, 0.0, (x0 + a, x0 + a + s)), champ(p, x0, x1, y0 + 4, y1, 0.0, (x0 + a + s, x0 + a + 2 * s))
            # Un coffret dont les coins sont coupés.
            u, v = x0 + 0.7, y0 + r.choice((0.7, 4.8))
            p.prism([(u, v), (u + 1.0, v), (u + 1.4, v + 0.4), (u + 1.4, v + 1.5), (u + 0.35, v + 1.5), (u, v + 1.1)], 0, 0.16, 0.05, PAINT, tone=-0.04)
            p.slats(u + 0.2, u + 1.15, v + 0.45, v + 1.1, 0.20, 0.13, 0.06, STEEL, tone=-0.06)
        elif genre == "fentes":
            for f in (0.0, 4.0):
                a, b = y0 + f, y0 + f + 4.0
                u, w = x0 + r.uniform(0.7, 1.8), r.uniform(3.4, 5.4)
                champ(p, x0, x1, a, a + 1.55), champ(p, x0, x1, a + 2.45, b)
                champ(p, x0, u - 0.12, a + 1.55, a + 2.45), champ(p, u + w + 0.12, x1, a + 1.55, a + 2.45)
                fente(p, u, u + w, a + 1.70, a + 2.30, 0.0, 0.30)
        elif genre == "haut":
            # Un joint creux du haut en bas, deux fentes le long.
            c = x0 + r.choice((2.6, 5.0))
            champ(p, x0, c - 0.45, y0, y1), champ(p, c + 0.45, x1, y0, y0 + 5), champ(p, c + 0.45, x1, y0 + 5, y1)
            p.box(c - 0.45, c + 0.45, y0 + 0.01, y1 - 0.01, -0.8, -0.22, 0.02, PAINT, tone=-0.07)
            for f in (0.6, 4.6):
                fente(p, c - 0.17, c + 0.17, y0 + f, y0 + f + 2.8, -0.22, 0.16)
        elif genre == "trappes":
            champ(p, x0, x0 + 5, y0, y0 + 5), champ(p, x0 + 5, x1, y0, y0 + 5), champ(p, x0, x1, y0 + 5, y1)
            trappe(p, x0 + 0.7, x0 + 2.0, y0 + 0.5, y0 + 2.6, 0.0, -0.02), trappe(p, x0 + 5.7, x0 + 7.0, y0 + 2.6, y0 + 3.9, 0.0, 0.03)
            marques(p, x0 + 2.4, y0 + 1.9, 0.01, 0.5)
            for i in range(3):
                p.disc(x0 + 5.9 + 0.55 * i, y0 + 1.2, 0.17, -0.1, 0.05, 0.02, STEEL, n=20)
                p.disc(x0 + 5.9 + 0.55 * i, y0 + 1.2, 0.11, -0.1, 0.055, 0.0, DARK, n=20)
        else:
            champ(p, x0, x1, y0, y0 + 2.6), champ(p, x0, x1, y0 + 5.6, y1)
            champ(p, x0, x0 + 1.4, y0 + 2.6, y0 + 5.6), champ(p, x0 + 6.6, x1, y0 + 2.6, y0 + 5.6)
            for i in range(3):
                a = x0 + 1.4 + 1.733 * i
                p.frame(a + 0.02, a + 1.713, y0 + 2.62, y0 + 5.58, 0.12, -0.8, 0.02, 0.04, PAINT, tone=0.03)
                p.slats(a + 0.14, a + 1.593, y0 + 2.74, y0 + 5.46, -0.08, 0.24, 0.22, STEEL, tone=-0.04)
    return p


# ---------------------------------------------------------------- 32 : composite coulé

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : de grandes pièces lisses, leurs joints creux, les trous de levage ; de loin en loin une
    fente, un pli en biais, une gorge."""
    p = Panel(side, seed)
    r, g = p.r, 0.022
    p.ground(-1.4, DARK)
    genres = ["lisse", "fente", "pli", "lisse", "gorge", "lisse", "fentes", "pli"]
    for k, genre in enumerate(genres):
        x0, y0 = 8.0 * (k % 4), 16.0 * (k // 4)
        x1 = x0 + 8.0
        z = 0.0

        def piece(a, b, c, d, z=0.0, t=None):
            t = r.gauss(0, 0.020) if t is None else t
            p.box(a + g, b - g, c + g, d - g, -1.4, z, 0.055, CONCRETE, tone=t, tilt=(r.gauss(0, 0.0006), r.gauss(0, 0.0006)))
            for x in (a + 0.9, b - 0.9):
                for y in (c + 0.8, d - 0.8):
                    if b - a > 3 and d - c > 3:
                        p.disc(x, y, 0.055, -0.1, z + 0.004, 0.0, DARK, n=14)
        if genre == "lisse":
            cut = r.choice(((4.0, 12.0), (8.0, 12.0), (4.0, 8.0)))
            ys = [0.0, *cut, 16.0]
            for i, (c, d) in enumerate(zip(ys, ys[1:])):
                if i % 2:
                    m = r.choice((3.0, 5.0))
                    piece(x0, x0 + m, y0 + c, y0 + d), piece(x0 + m, x1, y0 + c, y0 + d)
                else:
                    piece(x0, x1, y0 + c, y0 + d)
        elif genre == "fente":
            piece(x0, x0 + 5.2, y0, y0 + 8), piece(x0, x0 + 5.2, y0 + 8, y0 + 16)
            piece(x0 + 6.0, x1, y0, y0 + 4), piece(x0 + 6.0, x1, y0 + 4, y0 + 16)
            p.box(x0 + 5.2, x0 + 6.0, y0 + g, y0 + 16 - g, -1.4, -0.26, 0.03, CONCRETE, tone=-0.05)
            fente(p, x0 + 5.45, x0 + 5.75, y0 + 4.6, y0 + 12.4, -0.26, 0.22)
        elif genre == "fentes":
            piece(x0, x1, y0, y0 + 4), piece(x0, x1, y0 + 8, y0 + 16)
            piece(x0, x0 + 1.6, y0 + 4, y0 + 8), piece(x0 + 6.4, x1, y0 + 4, y0 + 8)
            for i in range(4):
                a = x0 + 1.6 + 1.2 * i
                fente(p, a + 0.40, a + 0.80, y0 + 4.5, y0 + 7.5, -0.05, 0.5)
                p.box(a + 0.02, a + 0.28, y0 + 4 + g, y0 + 8 - g, -1.4, 0.0, 0.05, CONCRETE, tone=0.01)
                p.box(a + 0.92, a + 1.18, y0 + 4 + g, y0 + 8 - g, -1.4, 0.0, 0.05, CONCRETE, tone=0.01)
                p.box(a + 0.28, a + 0.92, y0 + 4 + g, y0 + 4.38, -1.4, -0.03, 0.03, CONCRETE), p.box(a + 0.28, a + 0.92, y0 + 7.62, y0 + 8 - g, -1.4, -0.03, 0.03, CONCRETE)
        elif genre == "pli":
            # Un joint en biais : d'un côté le nu, de l'autre dix centimètres plus creux.
            a, b = (1.6, 6.0) if k == 2 else (6.2, 2.4)
            t = r.gauss(0, 0.02)
            for c, d in ((0.0, 8.0), (8.0, 16.0)):
                u, v = a + (b - a) * c / 16, a + (b - a) * d / 16
                p.prism([(x0 + g, y0 + c + g), (x0 + u - g, y0 + c + g), (x0 + v - g, y0 + d - g), (x0 + g, y0 + d - g)], -1.4, 0.0, 0.08, CONCRETE, tone=t)
                p.prism([(x0 + u + g, y0 + c + g), (x1 - g, y0 + c + g), (x1 - g, y0 + d - g), (x0 + v + g, y0 + d - g)], -1.4, -0.13, 0.05, CONCRETE, tone=t - 0.025)
        else:
            piece(x0, x1, y0, y0 + 6), piece(x0, x1, y0 + 6.9, y0 + 16)
            p.box(x0, x1, y0 + 6, y0 + 6.9, -1.4, -0.42, 0.0, CONCRETE, tone=-0.06)
            for i in range(3):
                p.box(x0 + 1.2 + 2.6 * i, x0 + 1.9 + 2.6 * i, y0 + 6.05, y0 + 6.85, -1.4, -0.12, 0.04, STEEL, tone=-0.03)
    return p


# ---------------------------------------------------------------- 33 : étages en retrait

def bandeaux(side, seed):
    """Trois cases, six étages : un vitrage sans fin au fond de son retrait, une dalle pâle dessous et dessus, des
    balcons, des lames, des joues ; n'importe quelle case va près de n'importe quelle autre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-2.4, DARK)
    genres = ["ouvert", "balcon", "ouvert", "lames", "joues", "balcon", "ouvert", "lames", "ouvert", "joues", "balcon", "ouvert", "lames", "ouvert", "balcon", "ouvert", "joues", "lames"]
    for f in range(6):
        y = 4.0 * f
        # La dalle : son nez en biseau, sa gorge ; la même d'un bout à l'autre.
        p.rail([(y - 0.34, -2.4), (y - 0.34, -0.42), (y - 0.10, -0.06), (y - 0.04, 0.0), (y + 0.26, 0.0), (y + 0.32, -0.06), (y + 0.32, -2.4)][::-1], 0, side, CONCRETE, caps=False, tone=0.05)
        for c in range(3):
            x0, x1, genre = 8.0 * c, 8.0 * c + 8.0, genres[3 * f + c]
            p.box(x0 + 4 * (c % 2) + 0.4, x0 + 4 * (c % 2) + 0.424, y - 0.05, y + 0.27, -0.1, 0.002, 0.0, MORTAR)
            fond = -1.15
            vitres(p, x0, x1, y + 0.32, y + 3.66, fond, 1.333)
            p.box(x0, x1, y + 2.86, y + 2.94, -2.4, fond + 0.06, 0.01, STEEL, tone=-0.10)
            if genre == "ouvert":
                p.box(x0, x1, y + 1.24, y + 1.31, -0.20, -0.12, 0.015, STEEL)
                for i in range(6):
                    u = x0 + 8.0 * (i + 0.5) / 6
                    p.box(u - 0.02, u + 0.02, y + 0.3, y + 1.26, -0.18, -0.14, 0.0, STEEL)
            elif genre == "balcon":
                a = x0 + r.uniform(0.4, 2.4)
                b = a + r.uniform(3.4, 5.0)
                p.box(a, b, y - 0.10, y + 0.34, -1.2, 0.55, 0.08, CONCRETE, tone=0.03)
                p.box(a, b, y + 0.34, y + 1.30, 0.40, 0.47, 0.02, PAINT, tone=0.05)
                for u in (a, b - 0.09):
                    p.box(u, u + 0.09, y + 0.34, y + 1.30, -1.1, 0.47, 0.01, PAINT, tone=0.02)
                p.box(a - 0.05, b + 0.05, y + 1.30, y + 1.36, -0.1, 0.51, 0.015, STEEL)
            elif genre == "lames":
                # Un garde-corps plein, et des lames debout devant le vitrage.
                p.box(x0 + 0.02, x1 - 0.02, y + 0.30, y + 1.05, -0.7, -0.03, 0.06, PAINT, tone=-0.01)
                a = x0 + r.choice((0.3, 2.9, 4.3))
                for i in range(12):
                    p.box(a + 0.28 * i, a + 0.28 * i + 0.07, y + 1.05, y + 3.66, -0.62, -0.36, 0.01, PAINT, part=0.4, tone=0.04)
            else:
                # Des joues de composite entre des loges.
                n = r.choice((3, 4))
                for i in range(n):
                    u = x0 + 8.0 * (i + 0.5) / n
                    p.box(u - 0.10, u + 0.10, y + 0.3, y + 3.68, -2.4, -0.08, 0.04, CONCRETE, tone=0.02)
                p.box(x0, x1, y + 0.32, y + 1.15, -0.62, -0.55, 0.01, STEEL, tone=0.06)
    return p


# ---------------------------------------------------------------- 34 : terrasses

def toits(side, seed):
    """Neuf cases de 16 m : dallage clair et ses caniveaux, bandes plus sombres, bancs, panneaux solaires au ras du sol,
    lignes peintes, trappes ; ce qui monte est bâti dessus."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.40, DARK)
    genres = ["dalles", "solaire", "lignes", "bancs", "dalles", "gravier", "lignes", "bancs", "solaire"]
    for k, genre in enumerate(genres):
        x0, y0 = 16.0 * (k % 3), 16.0 * (k // 3)
        pas = (2.0, 1.0) if k % 2 else (1.0, 2.0)
        fond = r.gauss(0, 0.02)
        nx, ny = round(16 / pas[0]), round(16 / pas[1])
        dark = r.randrange(2, nx - 2)
        for i in range(nx):
            for j in range(ny):
                a, b = x0 + pas[0] * i, y0 + pas[1] * j
                t = fond + r.gauss(0, 0.026) - (0.12 if i == dark else 0) - (0.10 if r.random() < 0.03 else 0)
                p.box(a + 0.010, a + pas[0] - 0.010, b + 0.010, b + pas[1] - 0.010, -0.4, r.uniform(-0.002, 0.002), 0.006, CONCRETE, tone=t)
        # Un caniveau, de bord à bord de la case.
        c = y0 + r.choice((3.0, 7.0, 11.0))
        p.box(x0 + 0.01, x0 + 15.99, c - 0.13, c + 0.13, -0.2, 0.006, 0.0, STEEL, tone=-0.05)
        for i in range(60):
            p.box(x0 + 0.10 + 0.2667 * i, x0 + 0.24 + 0.2667 * i, c - 0.08, c + 0.08, -0.2, 0.010, 0.0, DARK, tone=-0.06)
        if genre == "solaire":
            for j in range(2):
                for i in range(3):
                    a, b = x0 + 0.9 + 4.8 * i, y0 + 0.8 + 7.6 * j + (0.6 if c < y0 + 5 and j == 0 else 0)
                    p.box(a, a + 4.3, b, b + 5.6, -0.1, 0.10, 0.02, STEEL, tone=0.06)
                    for u in range(4):
                        for v in range(5):
                            q = (a + 0.08 + 1.04 * u, a + 1.09 + 1.04 * u, b + 0.08 + 1.09 * v, b + 1.13 + 1.09 * v)
                            p.box(*q, 0, 0.13, 0.008, PAINT, tone=-0.42 + r.gauss(0, 0.012), rough=-0.36, part=0.5)
        elif genre == "lignes":
            # Des lignes d'un jeu, d'un parcours, à demi effacées.
            q = dict(tone=0.30, rough=-0.05)
            p.frame(x0 + 1.2, x0 + 14.8, y0 + 1.2, y0 + 14.8, 0.14, -0.1, 0.006, 0.0, PAINT, **q)
            p.box(x0 + 7.93, x0 + 8.07, y0 + 1.34, y0 + 14.66, -0.1, 0.006, 0.0, PAINT, **q)
            n = 40
            for i in range(n):
                s, t = math.tau * i / n, math.tau * (i + 1) / n
                o = [(x0 + 8 + d * math.cos(e), y0 + 8 + d * math.sin(e)) for d, e in ((2.9, s), (3.04, s), (3.04, t), (2.9, t))]
                p.prism(o, -0.1, 0.007, 0.0, PAINT, part=0.5, **q)
        elif genre == "bancs":
            # De longs bancs, des jours au ras du sol pour ceux d'en dessous.
            for i in range(3):
                b = y0 + 1.6 + 4.6 * i + r.uniform(0, 1.2)
                a = x0 + r.uniform(0.8, 5)
                p.box(a, a + 6.0, b, b + 0.55, -0.1, 0.45, 0.04, CONCRETE, tone=0.06)
                p.box(a + 0.1, a + 5.9, b + 0.08, b + 0.47, 0, 0.47, 0.01, PAINT, tone=-0.10)
                p.frame(a + 6.6, a + 8.4, b - 0.3, b + 0.9, 0.10, -0.1, 0.12, 0.02, STEEL)
                p.box(a + 6.7, a + 8.3, b - 0.2, b + 0.8, -0.1, 0.08, 0.0, GLASS)
        elif genre == "gravier":
            for i in range(2):
                w, h = r.uniform(4, 6.5), r.uniform(5, 10)
                a, b = x0 + 0.8 + 7.4 * i, y0 + r.uniform(0.8, 14 - h)
                p.box(a, a + w, b, b + h, -0.1, 0.03, 0.02, CONCRETE, tone=-0.08, rough=0.1)
                p.box(a + 0.2, a + w - 0.2, b + 0.2, b + h - 0.2, -0.1, 0.034, 0.0, MORTAR, tone=0.12)
        for _ in range(2):
            a, b, s = r.uniform(x0 + 1, x0 + 14), r.uniform(y0 + 1, y0 + 14), r.uniform(0.35, 0.6)
            p.soft(a - s, a + s, b - s, b + s, -0.1, 0.02, 0.1, 0.01, STEEL, tone=0.04)
            p.soft(a - s + 0.05, a + s - 0.05, b - s + 0.05, b + s - 0.05, -0.1, 0.028, 0.08, 0.01, CONCRETE, tone=-0.05)
    return p


# ---------------------------------------------------------------- 36 : coque des colosses

def coque(side, seed):
    """Seize cases de 10 m : de longs panneaux debout, à peine l'un sur l'autre, un pli fin entre eux ; des rangs de
    hublots pas plus grands que la main, vus de loin."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.50, DARK)
    genres = ["lisse", "rangs", "lisse", "fil", "rangs", "lisse", "trappe", "lisse", "lisse", "fil", "rangs", "lisse", "trappe", "lisse", "lisse", "rangs"]
    for k, genre in enumerate(genres):
        x0, y0 = 10.0 * (k % 4), 10.0 * (k // 4)
        # Debout : des lés d'un bord à l'autre de la case, un joint à mi-hauteur de certains.
        x = x0
        for w in parts(r, 10.0, 1.5, 3.5, 0.5):
            t, z, cut = r.gauss(0, 0.020), r.choice((0.0, 0.0, 0.03, -0.03)), r.choice((None, None, 3.0, 6.5))
            for a, b in ((0.0, 10.0),) if cut is None else ((0.0, cut), (cut, 10.0)):
                p.box(x + 0.014, x + w - 0.014, y0 + a + 0.014, y0 + b - 0.014, -0.5, z, 0.03, PAINT, tone=t + r.gauss(0, 0.008), tilt=(0.004 * r.choice((-1, 1)), 0.0))
            x += w
        if genre == "rangs":
            for y in r.choice(((2.0, 3.6), (6.4,), (4.8, 6.4, 8.0))):
                # Un rang : une gorge, ses petites fenêtres.
                p.box(x0 + 0.02, x0 + 9.98, y0 + y - 0.16, y0 + y + 0.78, -0.4, 0.07, 0.05, PAINT, tone=0.02)
                p.box(x0 + 0.12, x0 + 9.88, y0 + y, y0 + y + 0.62, -0.4, 0.072, 0.0, DARK)
                own, left = 0.0, 0
                for i in range(13):
                    if left == 0:
                        own, left = r.random(), r.choice((1, 2, 3))
                    left -= 1
                    a = x0 + 0.2 + 0.74 * i
                    p.soft(a + 0.06, a + 0.68, y0 + y + 0.06, y0 + y + 0.56, -0.4, 0.078, 0.10, 0.0, GLASS, own=own)
        elif genre == "fil":
            c = x0 + r.uniform(2, 8)
            p.box(c - 0.32, c + 0.32, y0 + 0.02, y0 + 9.98, -0.4, 0.10, 0.07, PAINT, tone=0.03)
            for i in range(7):
                p.soft(c - 0.11, c + 0.11, y0 + 0.35 + 1.4 * i, y0 + 1.30 + 1.4 * i, 0, 0.106, 0.09, 0.0, GLASS, own=r.random())
        elif genre == "trappe":
            u, v = x0 + r.uniform(1, 6), y0 + r.uniform(1, 6)
            trappe(p, u, u + 1.8, v, v + 2.4, 0.04, 0.02)
            marques(p, u, v + 2.7, 0.04, 0.6)
            p.frame(u + 2.2, u + 3.4, v, v + 0.8, 0.07, -0.1, 0.10, 0.02, STEEL)
            p.slats(u + 2.27, u + 3.33, v + 0.07, v + 0.73, 0.09, 0.13, 0.07, STEEL, tone=-0.05)
        else:
            if r.random() < 0.5:
                p.bolts(x0 + 0.25, x0 + 9.75, y0 + 0.22, y0 + 9.78, 0.02, 1.1, 0.035)
    for k in range(4):
        # Le pli d'un étage de coque à l'autre.
        y = 10.0 * k
        p.rail([(y - 0.10, -0.5), (y - 0.10, 0.02), (y - 0.03, 0.11), (y + 0.05, 0.11), (y + 0.09, 0.02), (y + 0.09, -0.5)][::-1], 0, side, PAINT, caps=False, tone=0.03)
    return p


# nom : (couche, côté en mètres, d'où vient le jour, rayons)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "bandeaux": (3, 24.0, UP, 48),
    "toits": (4, 48.0, OUT, 48),
    "coque": (6, 40.0, UP, 48),
}
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "bandeaux": (8, 4), "toits": (16, 16), "coque": (10, 10)}
# On lave ces façades : moins de suie que sur la pierre.
PATINES = {"piliers": "coque", "pierre": "coque", "plaques": "coque", "bandeaux": "coque"}
