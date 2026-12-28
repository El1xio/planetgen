"""Les matières du style « acier » : longues tôles qui montent d'un trait, bordés vissés, grandes feuilles presque lisses,
meurtrières entre des linteaux épais, pont usiné, blindage nervuré. Presque pas de fenêtres. Mêmes noms, mêmes couches et mêmes
cases que dessins.py ; la dalle (35) reste celle de tous."""
from dessins import OUT, UP
from pieces import DARK, GLASS, PAINT, STEEL, Panel


# ---------------------------------------------------------------- mots

def fenetre(p, x0, x1, y0, y1, z, own=None, creux=0.22):
    """Une petite vitre au fond d'un trou net, son cadre à peine visible."""
    p.box(x0, x1, y0, y1, -1.2, z - creux - 0.03, 0.0, DARK)
    p.frame(x0, x1, y0, y1, 0.05, z - creux - 0.1, z - creux + 0.05, 0.008, STEEL, tone=-0.08)
    p.box(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, -0.8, z - creux, 0.0, GLASS, own=own)


def acier(p, peintes=0.12):
    """Presque toutes les tôles sont nues ; quelques-unes, peintes, plus mates."""
    return PAINT if p.r.random() < peintes else STEEL


def trous(p, x0, x1, y0, y1, z, percees, b=0.008, kind=STEEL, tone=0.0, **k):
    """Une tôle d'un seul ton, percée : (de, à, bas, haut) de chaque trou, rangés de bas en haut sur une seule file."""
    part, y = p.r.random(), y0
    for a, c, d, e in sorted(percees, key=lambda q: q[2]):
        p.box(x0, x1, y, d, -1.0, z, b, kind, tone=tone, part=part, **k)
        p.box(x0, a, d, e, -1.0, z, b, kind, tone=tone, part=part, **k)
        p.box(c, x1, d, e, -1.0, z, b, kind, tone=tone, part=part, **k)
        y = e
    p.box(x0, x1, y, y1, -1.0, z, b, kind, tone=tone, part=part, **k)


def trappe(p, x, y, w, h, z, tone=0.0):
    """Une trappe de visite : son cadre, ses vis, sa poignée."""
    p.soft(x, x + w, y, y + h, z - 0.2, z + 0.018, 0.07, 0.01, STEEL, tone=tone - 0.10)
    p.soft(x + 0.05, x + w - 0.05, y + 0.05, y + h - 0.05, z - 0.2, z + 0.034, 0.05, 0.008, STEEL, tone=tone)
    p.bolts(x + 0.11, x + w - 0.11, y + 0.11, y + h - 0.11, z + 0.034, 0.32, 0.018)
    if w > 0.5:
        p.box(x + w - 0.26, x + w - 0.20, y + 0.4 * h, y + 0.4 * h + 0.24, z, z + 0.08, 0.01, DARK)


def signes(p, x, y, h, n, z, tone=0.30, kind=PAINT):
    """Un matricule peint, dans une écriture à personne : des traits de quelques sortes sur une grille de deux sur trois."""
    r, e = p.r, 0.16 * h
    for i in range(n):
        a = x + i * 0.72 * h
        w = 0.5 * h
        traits = [(0, e, 0, h), (w - e, w, 0, h), (0, w, 0, e), (0, w, h - e, h), (0, w, 0.5 * h - e / 2, 0.5 * h + e / 2), (w / 2 - e / 2, w / 2 + e / 2, 0, h), (0, w * 0.5, 0.5 * h - e / 2, 0.5 * h + e / 2)]
        for t, (u0, u1, v0, v1) in enumerate(r.sample(traits, r.choice((2, 3, 3)))):
            p.box(a + u0, a + u1, y + v0, y + v1, z - 0.05, z + 0.0050 + 0.0006 * t, 0.0, kind, tone=tone)


# ---------------------------------------------------------------- 30 : les longues tôles

def piliers(side, seed):
    """Trois cases de 8 m : des tôles de largeurs inégales, l'une un peu en avant de l'autre, qui montent sans fin entre des joints
    creux ; une saignée où passent les tuyaux ; dans une case sur trois une file de très petites fenêtres."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.9, DARK)
    # Dans chaque case : (de, à, avancée, ce que c'est). Au bord toujours le même joint.
    plans = [
        [(0.05, 1.55, 0.10, "tole"), (1.63, 2.05, -0.05, "tole"), (2.13, 5.10, 0.20, "tole"), (5.22, 6.02, -0.62, "saignee"), (6.14, 7.95, 0.06, "tole")],
        [(0.05, 2.60, 0.06, "tole"), (2.66, 4.02, 0.16, "file"), (4.08, 5.44, 0.16, "file"), (5.50, 7.95, 0.02, "tole")],
        [(0.05, 0.95, 0.00, "tole"), (1.03, 4.55, 0.14, "tole"), (4.61, 5.05, 0.30, "tole"), (5.13, 7.20, 0.04, "tole"), (7.28, 7.95, 0.12, "tole")]]
    for k, plan in enumerate(plans):
        x0 = 8.0 * k
        for a, b, z, genre in plan:
            a, b, t = x0 + a, x0 + b, r.gauss(0, 0.030)
            if genre == "tole":
                # Trois longueurs, un joint d'un cheveu entre elles, chacun à son étage.
                pas = r.choice((8.0, 12.0, 24.0)) if b - a > 1 else 12.0
                y = 4.0 * r.randrange(6)
                for i in range(round(side / pas)):
                    c = y + pas * i
                    p.box(a, b, c + 0.012, c + pas - 0.012, -0.9, z, 0.014, acier(p), tone=t + r.gauss(0, 0.014), rough=r.gauss(0, 0.03), tilt=(r.gauss(0, 0.002), 0))
                if b - a > 2:
                    for i in range(6):
                        if r.random() < 0.30:
                            w = r.uniform(0.5, 1.0)
                            trappe(p, r.uniform(a + 0.2, b - w - 0.2), 4.0 * i + r.uniform(0.6, 1.6), w, r.uniform(0.8, 1.6), z, t + 0.03)
            elif genre == "file":
                percees = []
                for i in range(6):
                    # (La première file presque entière, la seconde à peine commencée.)
                    c, u = 4.0 * i + 1.35, 0.5 * (a + b)
                    if (i == 4) == (b - x0 < 4.5):
                        continue
                    percees.append((u - 0.38, u + 0.38, c, c + 1.30))
                    fenetre(p, *percees[-1], z)
                trous(p, a, b, 0.004, side - 0.004, z, percees, 0.010, STEEL, tone=t)
            else:
                p.box(a, b, 0, side, -0.9, z - 0.10, 0.0, DARK, tone=0.04)
                for i, (q, f) in enumerate(((0.11, 0.24), (0.07, 0.55), (0.09, 0.80))):
                    x = a + (b - a) * f
                    p.pipe([(x, 0, z + 0.10), (x, side, z + 0.10)], q, STEEL, caps=False, tone=r.gauss(0.0, 0.05))
                    for j in range(6):
                        p.pipe([(x, 4.0 * j + 1.7 + 0.3 * i, z + 0.10), (x, 4.0 * j + 1.82 + 0.3 * i, z + 0.10)], q * 1.35, STEEL, tone=0.05)
                for j in range(6):
                    p.box(a, b, 4.0 * j + 0.1, 4.0 * j + 0.28, -0.9, z + 0.05, 0.01, STEEL, tone=-0.05)
    return p


# ---------------------------------------------------------------- 31 : le bordé

def plaques(side, seed):
    """Seize cases de 8 m : des tôles de toutes tailles, plus hautes que larges, vissées ou soudées, des trappes, une grille ;
    trois cases ont une poignée de petites fenêtres jamais en ligne."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.5, DARK)
    genres = ["haut", "nu", "lames", "trappes", "vues", "haut", "nu", "double", "haut", "vues", "nu", "lames", "double", "trappes", "haut", "vues"]
    for k, genre in enumerate(genres):
        x0, y0 = 8.0 * (k % 4) + 0.012, 8.0 * (k // 4) + 0.012
        x1, y1 = x0 + 7.976, y0 + 7.976
        t = r.gauss(0, 0.02)
        tole = lambda a, b, c, d, z, s=0.03: p.box(a + 0.012, b - 0.012, c + 0.012, d - 0.012, -0.8, z, 0.012, acier(p), tone=t + r.gauss(0, 0.7 * s), rough=r.gauss(0, 0.04), tilt=(r.gauss(0, 0.0015), r.gauss(0, 0.0015)))
        if genre in ("haut", "double", "lames"):
            n = {"haut": 3, "double": 2, "lames": 7}[genre]
            cuts = [x0] + sorted(x0 + 7.976 * (i + 1 + r.uniform(-0.25, 0.25)) / n for i in range(n - 1)) + [x1]
            for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
                m = y0 + r.choice((0.3, 0.45, 0.62, 0.8)) * 7.976
                z = 0.0 if i in (0, n - 1) else r.choice((-0.10, 0.0, 0.05, 0.10))
                if genre == "lames":
                    z += 0.06 * (i % 2)
                    tole(a, b, y0, y1, z)
                else:
                    tole(a, b, y0, m, z)
                    tole(a, b, m, y1, z + r.choice((0.0, 0.0, 0.03)))
                    if b - a > 1.6 and r.random() < 0.6:
                        p.bolts(a + 0.12, b - 0.12, y0 + 0.14, m - 0.14, z, 0.8, 0.022)
        elif genre == "nu":
            m = y0 + r.choice((0.0, 0.38, 0.7)) * 7.976
            if m > y0 + 1:
                tole(x0, x1, y0, m, 0.0, 0.015)
            tole(x0, x1, m, y1, 0.0, 0.015)
            if r.random() < 0.7:
                a, c = r.uniform(x0 + 0.5, x1 - 3), r.uniform(y0 + 0.5, y1 - 1.4)
                signes(p, a, c, r.uniform(0.45, 0.9), r.choice((2, 3)), 0.002, 0.20)
        elif genre == "trappes":
            c = x0 + r.choice((2.6, 4.4))
            tole(x0, c, y0, y1, 0.0), tole(c, x1, y0, y1, 0.0)
            for _ in range(3):
                w = r.uniform(0.6, 1.3)
                trappe(p, r.choice((r.uniform(x0 + 0.2, c - w - 0.2), r.uniform(c + 0.2, x1 - w - 0.2))), r.uniform(y0 + 0.3, y1 - 2.3), w, r.uniform(0.9, 1.9), r.uniform(0.0, 0.01), t)
            a = c + 0.4
            p.frame(a, a + 1.9, y0 + 5.9, y0 + 7.3, 0.08, -0.1, 0.06, 0.01, STEEL, tone=-0.04)
            p.slats(a + 0.08, a + 1.82, y0 + 5.98, y0 + 7.22, 0.03, 0.17, 0.12, STEEL, tone=-0.05)
        else:
            # Deux files, des trous ici et là, aux étages.
            bords = [x0, x0 + r.uniform(1.6, 2.4), x0 + r.uniform(3.6, 4.4), x0 + r.uniform(5.6, 6.4), x1]
            for i, (a, b) in enumerate(zip(bords, bords[1:])):
                percees = []
                for f in range(2):
                    for h in (0.45, 1.95):
                        if r.random() < (0.62 if i in (1, 2) else 0.22):
                            u = 0.5 * (a + b) + r.choice((-0.3, 0.0, 0.3))
                            c = y0 + 4.0 * f + h
                            q = (u - 0.40, u + 0.40, c, c + 1.15)
                            percees.append(q)
                            fenetre(p, *q, 0.0)
                trous(p, a + 0.012, b - 0.012, y0 + 0.012, y1 - 0.012, 0.0, percees, 0.010, acier(p), tone=t + r.gauss(0, 0.03))
    return p


# ---------------------------------------------------------------- 32 : les grandes feuilles

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : une ou deux feuilles d'acier par case, des joints d'un cheveu, une lisse, des dalots d'où l'eau coule."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.3, DARK)
    for k in range(8):
        x0, y0 = 8.0 * (k % 4) + 0.008, 16.0 * (k // 4) + 0.008
        x1, y1 = x0 + 7.984, y0 + 15.984
        t = r.gauss(0, 0.012)
        cuts = [[x0, x1], [x0, x0 + 5.3, x1], [x0, x0 + 2.7, x1], [x0, x0 + 4.0, x1]][(k * 3 + k // 4) % 4]
        for a, b in zip(cuts, cuts[1:]):
            m = y0 + 15.984 * r.choice((0.25, 0.5, 0.62, 0.81, 1.0))
            for c, d in ((y0, m), (m, y1)):
                if d - c > 0.5:
                    p.box(a + 0.007, b - 0.007, c + 0.007, d - 0.007, -0.5, r.uniform(-0.004, 0.004), 0.008, acier(p, 0.0), tone=t + r.gauss(0, 0.010), rough=r.gauss(-0.04, 0.03), tilt=(r.gauss(0, 0.0011), r.gauss(0, 0.0008)))
            # Des points de soudure, à peine.
            if r.random() < 0.5:
                for i in range(int((b - a) / 0.5)):
                    p.disc(a + 0.25 + 0.5 * i, m - 0.16 if m < y1 else y1 - 0.2, 0.016, -0.1, 0.010, 0.004, STEEL, n=6, part=0.4)
        for i in range(r.choice((0, 1, 2))):
            x, y = r.uniform(x0 + 0.8, x1 - 0.8), y0 + r.uniform(8, 15)
            p.soft(x - 0.32, x + 0.32, y - 0.11, y + 0.11, -0.1, 0.100 + 0.002 * i, 0.10, 0.02, STEEL, tone=-0.05)
            p.soft(x - 0.25, x + 0.25, y - 0.06, y + 0.06, -0.1, 0.104 + 0.002 * i, 0.05, 0.0, DARK, tone=-0.1)
        if k in (2, 5):
            trappe(p, x0 + r.uniform(1, 5.5), y0 + 0.7, 0.9, 1.9, 0.006, t - 0.02)
        if k == 6:
            signes(p, x0 + r.uniform(0.8, 3), y0 + r.uniform(4, 10), 1.2, 3, 0.006, 0.15)
    return p


# ---------------------------------------------------------------- 33 : les meurtrières

def bandeaux(side, seed):
    """Six étages : entre des linteaux d'acier épais un ruban sombre et étroit, à une hauteur à lui ; des tôles pleines le bouchent
    par endroits."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.9, DARK)
    # (bas du ruban, sa hauteur) : jamais deux fois de suite le même.
    rubans = [(1.30, 1.30), (1.70, 0.85), (1.10, 1.60), (1.50, 1.05), (1.30, 1.30), (1.75, 0.75)]
    for f, (bas, tall) in enumerate(rubans):
        y = 4.0 * f
        c, d = y + bas, y + bas + tall
        p.run(y - 0.03, y + 0.03, -0.9, -0.05, 0.0, DARK)
        for k in range(3):
            x0 = 8.0 * k
            # Les linteaux, en deux longueurs.
            m = x0 + r.uniform(2.5, 5.5)
            for a, b in ((x0, m), (m, x0 + 8.0)):
                p.box(a + 0.010, b - 0.010, y + 0.03, c, -0.9, 0.04, 0.03, STEEL, tone=r.gauss(0, 0.03), rough=r.gauss(0, 0.03))
                p.box(a + 0.010, b - 0.010, d, y + 3.97, -0.9, 0.0, 0.02, STEEL, tone=r.gauss(0, 0.03), rough=r.gauss(0, 0.03))
            left, own = 0, 0.0
            for i in range(8):
                a, b = x0 + i, x0 + i + 1.0
                if left == 0:
                    own, left = r.random(), r.choice((1, 1, 2, 3))
                    plein = r.random() < 0.30
                left -= 1
                if plein:
                    p.box(a + 0.01, b - 0.01, c, d, -0.9, -0.10, 0.01, STEEL, tone=-0.05 + r.gauss(0, 0.02))
                else:
                    p.box(a + 0.05, b - 0.05, c, d, -0.9, -0.34, 0.0, GLASS, own=own)
                    p.box(a - 0.05, a + 0.05, c, d, -0.9, -0.20, 0.01, STEEL, tone=-0.04)
        # La lèvre qui coupe la pluie.
        p.rail([(d + 0.02, -0.4), (d + 0.02, 0.15), (d + 0.06, 0.18), (d + 0.20, 0.03), (d + 0.20, -0.4)][::-1], 0, side, STEEL, caps=False, tone=0.04)
    return p


# ---------------------------------------------------------------- 34 : le pont usiné

def toits(side, seed):
    """Neuf cases de 16 m : des tôles à plusieurs niveaux, de longues rainures et des rails qui les traversent, trappes, grilles,
    évents, matricules à demi effacés."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.45, DARK)
    for k in range(9):
        x0, y0 = 16.0 * (k % 3) + 0.012, 16.0 * (k // 3) + 0.012
        x1, y1 = x0 + 15.976, y0 + 15.976
        # La case fendue en bandes inégales, une rainure ou un joint entre elles ; chaque bande en tôles.
        long = k % 2 == 0
        cuts, u = [0.0], 0.0
        while u < 13.0:
            u += r.choice((0.7, 1.2, 1.8, 2.6, 3.4, 4.4))
            cuts.append(min(u, 15.976))
        if cuts[-1] < 15.976:
            cuts.append(15.976)
        for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
            if b - a < 0.3:
                continue
            bord = i == 0 or b > 15.9
            z = 0.0 if bord else r.choice((0.0, 0.0, 0.06, 0.12, -0.08, 0.20))
            t = r.gauss(0, 0.03) + (0.03 if z > 0 else 0.0)
            put = (lambda c, d, e, f, z0, z1, bv, kind, **q: p.box(x0 + c, x0 + d, y0 + e, y0 + f, z0, z1, bv, kind, **q)) if long else (lambda c, d, e, f, z0, z1, bv, kind, **q: p.box(x0 + e, x0 + f, y0 + c, y0 + d, z0, z1, bv, kind, **q))
            if not bord and b - a < 1.0:
                # Une rainure : deux rails, des tuyaux au fond.
                put(0.0, 15.976, a, b, -0.45, -0.34, 0.0, DARK, tone=0.05)
                for e in (a + 0.02, b - 0.10):
                    put(0.0, 15.976, e, e + 0.08, -0.45, 0.05, 0.01, STEEL, tone=0.06)
                for q in (0.32, 0.55, 0.75):
                    e = a + (b - a) * q
                    put(0.0, 15.976, e - 0.05, e + 0.05, -0.4, -0.18, 0.04, STEEL, tone=r.gauss(0, 0.05))
                for j in range(8):
                    put(2.0 * j + 0.9, 2.0 * j + 1.1, a, b, -0.4, 0.02, 0.01, STEEL, tone=-0.03)
                continue
            c = 0.0
            while c < 15.9:
                d = min(c + r.choice((2.0, 3.0, 4.0, 5.5, 8.0)), 15.976)
                if 15.976 - d < 0.9:
                    d = 15.976
                q = 0.0 if bord or c == 0.0 or d > 15.9 else r.choice((0.0, 0.0, 0.0, 0.05, -0.06))
                put(c + 0.012, d - 0.012, a + 0.012, b - 0.012, -0.45, z + q, 0.014, acier(p, 0.4), tone=t + r.gauss(0, 0.026) - (0.07 if r.random() < 0.08 else 0.0), rough=r.gauss(0.03, 0.04))
                w, h, m = d - c, b - a, r.random()
                if w > 1.8 and h > 1.1:
                    e, g, o = c + 0.5 * w, a + 0.5 * h, z + q
                    if m < 0.16:
                        # Une grille.
                        l, n = min(0.8, 0.36 * w), min(0.6, 0.32 * h)
                        put(e - l, e + l, g - n, g + n, -0.1, o + 0.010, 0.0, DARK, tone=-0.08)
                        for j in range(9):
                            s = e - l + 2 * l * (j + 0.5) / 9
                            put(s - 0.03, s + 0.03, g - n, g + n, -0.1, o + 0.04, 0.0, STEEL)
                    elif m < 0.32:
                        l, n = min(0.55, 0.36 * w), min(0.55, 0.32 * h)
                        put(e - l, e + l, g - n, g + n, -0.1, o + 0.07, 0.03, STEEL, tone=0.05)
                        put(e - 0.8 * l, e + 0.8 * l, g - 0.8 * n, g + 0.8 * n, -0.1, o + 0.10, 0.02, STEEL, tone=0.02)
                        put(e - 0.10, e + 0.10, g - 0.04, g + 0.04, -0.1, o + 0.15, 0.01, DARK)
                    elif m < 0.42:
                        for j in range(3):
                            s = c + w * (j + 1) / 4
                            put(s - 0.22, s + 0.22, g - 0.36 * h, g + 0.36 * h, -0.1, o + 0.16, 0.05, STEEL, tone=0.04)
                    elif m < 0.52 and h > 1.4:
                        put(c + 0.25, d - 0.25, a + 0.22, a + 0.32, -0.1, o + 0.006, 0.0, PAINT, tone=0.26)
                        put(c + 0.25, d - 0.25, b - 0.32, b - 0.22, -0.1, o + 0.006, 0.0, PAINT, tone=0.26)
                c = d
        if k in (0, 4, 7):
            signes(p, r.uniform(x0 + 1, x0 + 8), r.uniform(y0 + 1, y1 - 3), r.uniform(1.0, 2.2), r.choice((2, 3, 4)), 0.205, 0.30)
        for _ in range(r.choice((1, 2))):
            # Un tuyau sur ses selles, qui reste dans sa case.
            y, q = r.uniform(y0 + 1, y1 - 1), r.uniform(0.08, 0.16)
            a, b = x0 + r.uniform(0.4, 4), x1 - r.uniform(0.4, 4)
            p.pipe([(a, y, 0.1), (a, y, 0.36), (b, y, 0.36), (b, y, 0.1)], q, STEEL, tone=r.gauss(0.04, 0.04))
            for j in range(int((b - a) / 1.8)):
                p.box(a + 1.8 * j + 0.8, a + 1.8 * j + 0.9, y - 1.4 * q, y + 1.4 * q, -0.1, 0.40, 0.01, DARK, tone=0.08)
        if k in (1, 6):
            # Quatre lampes à ras.
            y = y0 + r.uniform(3, 13)
            for j in range(4):
                x = x0 + 2.5 + 3.6 * j
                p.soft(x - 0.30, x + 0.30, y - 0.14, y + 0.14, -0.1, 0.225, 0.06, 0.01, STEEL, tone=0.05)
                p.soft(x - 0.22, x + 0.22, y - 0.08, y + 0.08, -0.1, 0.227, 0.04, 0.0, GLASS)
    return p


# ---------------------------------------------------------------- 36 : le blindage

def coque(side, seed):
    """Seize cases de 10 m : de lourdes nervures tous les 2,5 m, des plaques bombées entre elles, une ceinture ; quelques fentes.
    La même vue dans un miroir : les cases se touchent dans n'importe quel ordre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.9, DARK)
    n = round(side / 2.5)
    for i in range(n):
        w, z = (0.42, 0.62) if i % 4 == 0 else (0.24, 0.40)
        p.run(2.5 * i - w, 2.5 * i + w, -0.9, z - 0.10, 0.05, STEEL, True, tone=-0.04)
        p.run(2.5 * i - 0.62 * w, 2.5 * i + 0.62 * w, z - 0.12, z, 0.04, STEEL, True, tone=0.04)
    for k in range(16):
        x0, y0 = 10.0 * (k % 4), 10.0 * (k // 4)
        for i in range(4):
            a, b = x0 + 2.5 * i + (0.44 if i == 0 else 0.26), x0 + 2.5 * i + 2.5 - (0.44 if i == 3 else 0.26)
            c = y0 + 0.36
            while c < y0 + 9.4:
                d = c + r.choice((1.8, 2.4, 3.4, 4.6))
                d = y0 + 9.64 if d > y0 + 8.2 else d
                t, q = r.gauss(0, 0.03), r.random()
                if q < 0.13 and d - c < 3:
                    p.box(a, b, c, d, -0.9, -0.45, 0.0, DARK)
                    own = r.random()
                    for j in range(2):
                        e = c + 0.35 + 0.5 * j * (d - c - 0.3)
                        p.box(a + 0.20, b - 0.20, e, e + 0.42, -0.8, -0.38, 0.0, GLASS, own=own)
                    p.frame(a, b, c, d, 0.18, -0.9, 0.0, 0.03, STEEL, tone=t)
                    p.box(a + 0.18, b - 0.18, 0.5 * (c + d) - 0.16, 0.5 * (c + d) + 0.16, -0.9, -0.12, 0.03, STEEL, tone=t)
                elif q < 0.24:
                    p.slats(a, b, c + 0.05, d - 0.05, 0.05, 0.28, 0.26, STEEL, tone=t - 0.04)
                else:
                    p.box(a, b, c + 0.03, d - 0.03, -0.9, -0.02 + r.choice((0.0, 0.05)), 0.09, acier(p), tone=t, rough=r.gauss(0, 0.04))
                    if q > 0.8:
                        p.bolts(a + 0.2, b - 0.2, c + 0.25, d - 0.25, 0.0, 0.7, 0.03)
                c = d
    for j in range(round(side / 10)):
        p.run(10.0 * j - 0.34, 10.0 * j + 0.34, -0.9, 0.30, 0.06, STEEL, tone=0.0)
        p.run(10.0 * j - 0.06, 10.0 * j + 0.06, 0.2, 0.36, 0.02, STEEL, tone=0.05)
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
# (L'acier garde moins la trace de l'eau que la pierre : tous ses murs vieillissent comme une coque.)
PATINES = {"piliers": "coque", "plaques": "coque", "pierre": "coque", "bandeaux": "coque"}
