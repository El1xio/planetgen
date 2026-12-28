"""Les matières du style « neon » : loges habitées jusqu'au bord, balcons fermés de tôles, bardages rapiécés, toits
encombrés, dalles noires où l'eau reste. Mêmes couches et mêmes cases que dessins.py ; les autres couches restent
communes."""
from dessins import OUT, UP
from pieces import CONCRETE, DARK, GLASS, PAINT, STEEL, Panel


# ---------------------------------------------------------------- mots

def ondes(p, x0, x1, y0, y1, z, pas=0.16, creux=0.035, kind=PAINT, tone=0.0, debout=True):
    """Une tôle ondulée, ses plis droits ou couchés."""
    part = p.r.random()
    a, b = (x0, x1) if debout else (y0, y1)
    n = max(round((b - a) / pas), 1)
    w = (b - a) / n
    p.box(x0, x1, y0, y1, -1.4, z - creux, 0.0, kind, part=part, tone=tone - 0.03)
    for i in range(n):
        c, d = a + (i + 0.22) * w, a + (i + 0.78) * w
        p.box(*((c, d, y0, y1) if debout else (x0, x1, c, d)), z - creux - 0.02, z, 0.02, kind, part=part, tone=tone)


def persiennes(p, x0, x1, y0, y1, z, pas=0.11, tone=0.0):
    """Des lames droites sur un fond noir."""
    p.box(x0, x1, y0, y1, -1.4, z - 0.12, 0.0, DARK)
    n = max(round((y1 - y0) / pas), 1)
    w, part = (y1 - y0) / n, p.r.random()
    for i in range(n):
        p.box(x0, x1, y0 + (i + 0.2) * w, y0 + (i + 0.75) * w, z - 0.10, z, 0.01, STEEL, part=part, tone=tone)


def clim(p, x, y, z, s=1.0):
    """Un climatiseur sur sa console, sa grille ronde, son tuyau."""
    w, h, d = 0.46 * s, 0.33 * s, 0.34 * s
    t = p.r.uniform(-0.02, 0.10)
    p.box(x - w, x + w, y, y + 2 * h, z - 0.05, z + d, 0.03, PAINT, tone=t)
    p.disc(x - 0.12 * s, y + h, 0.26 * s, z, z + d + 0.015, 0.01, STEEL, n=20, tone=-0.03)
    for i in range(3):
        p.disc(x - 0.12 * s, y + h, (0.21 - 0.07 * i) * s, z, z + d + 0.02 + 0.004 * i, 0.0, (DARK, STEEL, DARK)[i], n=18)
    p.box(x - w * 0.8, x - w * 0.7, y - 0.12, y, z - 0.05, z + d * 0.9, 0.01, STEEL)
    p.box(x + w * 0.7, x + w * 0.8, y - 0.12, y, z - 0.05, z + d * 0.9, 0.01, STEEL)


def fenetre(p, x0, x1, y0, y1, z, carreaux=2, own=None, store=None):
    """Une fenêtre dans son cadre, à un ou deux vantaux ; store : une part cachée par un store."""
    r = p.r
    own = r.random() if own is None else own
    p.box(x0, x1, y0, y1, -1.4, z - 0.14, 0.0, GLASS, own=own)
    p.frame(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, 0.07, -1.4, z, 0.01, STEEL, tone=r.uniform(-0.06, 0.06))
    for i in range(1, carreaux):
        x = x0 + (x1 - x0) * i / carreaux
        p.box(x - 0.03, x + 0.03, y0, y1, -1.4, z - 0.03, 0.01, STEEL, tone=-0.04)
    if store:
        p.box(x0 + 0.03, x1 - 0.03, y1 - (y1 - y0) * store, y1 - 0.02, -1.4, z - 0.09, 0.0, PAINT, tone=r.uniform(0.0, 0.10))


def garde(p, x0, x1, y0, y1, z, genre, tone=0.0):
    """Le devant d'un balcon : tôle ondulée, panneaux, barreaux, claies."""
    if genre == "barreaux":
        p.box(x0, x1, y1 - 0.06, y1, z - 0.06, z, 0.01, STEEL)
        n = max(round((x1 - x0) / 0.14), 1)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            p.box(max(x - 0.012, x0), min(x + 0.012, x1), y0, y1 - 0.04, z - 0.045, z - 0.015, 0.0, STEEL, part=0.4)
    elif genre == "ondes":
        ondes(p, x0, x1, y0, y1, z, 0.15, 0.03, PAINT, tone)
        p.box(x0, x1, y1 - 0.05, y1 + 0.02, z - 0.10, z + 0.03, 0.01, STEEL)
    elif genre == "claies":
        persiennes(p, x0, x1, y0, y1, z, 0.13, tone)
        p.box(x0, x1, y1 - 0.05, y1 + 0.02, z - 0.10, z + 0.02, 0.01, STEEL)
    else:
        n = max(round((x1 - x0) / 1.25), 1)
        w = (x1 - x0) / n
        for i in range(n):
            p.box(x0 + i * w + 0.012, x0 + (i + 1) * w - 0.012, y0, y1, z - 0.12, z, 0.015, PAINT, tone=tone + p.r.gauss(0, 0.04))
        p.box(x0, x1, y1, y1 + 0.05, z - 0.14, z + 0.04, 0.01, STEEL)


def linge(p, x0, x1, y, z):
    """Du linge sur un fil."""
    p.box(x0, x1, y, y + 0.015, z - 0.01, z + 0.005, 0.0, STEEL)
    x = x0 + 0.15
    while x < x1 - 0.5:
        w, h = p.r.uniform(0.25, 0.55), p.r.uniform(0.4, 0.95)
        p.box(x, x + w, y - h, y, z - 0.03, z + 0.02, 0.015, PAINT, tone=p.r.uniform(-0.12, 0.22), rough=0.25)
        x += w + p.r.uniform(0.04, 0.3)


def tuyau(p, x, y0, y1, z, q=0.07, kind=STEEL, tone=0.0):
    """Une descente et ses colliers."""
    p.pipe([(x, y0, z), (x, y1, z)], q, kind, caps=False, tone=tone, n=12)
    y = y0 + 0.9
    while y < y1:
        p.pipe([(x, y, z), (x, y + 0.08, z)], q * 1.25, STEEL, n=12)
        y += 2.0


# ---------------------------------------------------------------- 30 : les loges

def loge(p, x0, x1, y, r):
    """Une travée d'un étage : le fond d'une loge, et ce qu'on y a mis ; 0 : le nu de la dalle."""
    a, b, fond = x0 + 0.11, x1 - 0.11, -0.95
    quoi = r.random()
    if quoi < 0.34:
        # Fermée : un vitrage de guingois au nu de la dalle.
        h = r.choice((0.85, 1.05))
        garde(p, a, b, y + 0.26, y + 0.26 + h, -0.04, r.choice(("ondes", "panneaux", "panneaux")), r.gauss(0, 0.06))
        n, own = r.choice((2, 3, 4)), r.random()
        w = (b - a) / n
        haut = y + 3.72
        for i in range(n):
            c = a + i * w
            if r.random() < 0.16:
                p.box(c + 0.02, c + w - 0.02, y + 0.33 + h, haut, -1.4, -0.10, 0.01, PAINT, tone=r.gauss(0.02, 0.06))
            else:
                fenetre(p, c + 0.03, c + w - 0.03, y + 0.36 + h, haut - (0.55 if i % 2 else 0.03), -0.06, 1, own if r.random() < 0.7 else None, r.choice((None, None, 0.35, 0.6)))
                if i % 2:
                    p.box(c + 0.03, c + w - 0.03, haut - 0.52, haut, -1.4, -0.08, 0.01, PAINT, tone=-0.04)
    else:
        p.box(a, b, y + 0.24, y + 3.8, -1.4, fond, 0.0, CONCRETE, tone=r.gauss(-0.02, 0.03))
        m = a + (b - a) * r.uniform(0.40, 0.62)
        own = r.random()
        fenetre(p, a + 0.12, m - 0.06, y + 0.30, y + 2.65, fond + 0.20, 2, own, r.choice((None, None, None, 0.4, 0.75)))
        fenetre(p, m + 0.14, b - 0.15, y + 1.10, y + 2.65, fond + 0.20, 1, own if r.random() < 0.6 else None, r.choice((None, 0.5)))
        garde(p, a, b, y + 0.24, y + 1.30, -0.04, r.choice(("barreaux", "ondes", "panneaux", "panneaux", "claies")), r.gauss(0, 0.07))
        for _ in range(r.choice((0, 1, 2))):
            # Des caisses et des pots derrière le garde-corps.
            u, w = r.uniform(a, b - 0.8), r.uniform(0.3, 0.8)
            p.box(u, u + w, y + 0.26, y + r.uniform(1.1, 2.1), fond, fond + r.uniform(0.3, 0.6), 0.03, PAINT, tone=r.gauss(0, 0.09))
        if quoi < 0.52:
            linge(p, a + 0.2, b - 0.2, y + 2.75, -0.18)
        elif quoi < 0.70:
            # Un store de toile, sorti.
            t = r.gauss(0.05, 0.08)
            p.rail([(y + 3.05, 0.42), (y + 3.10, 0.44), (y + 3.52, -0.05), (y + 3.46, -0.10)][::-1], a + 0.05, b - 0.05, PAINT, tone=t)
            p.box(a + 0.05, b - 0.05, y + 2.88, y + 3.08, 0.40, 0.43, 0.0, PAINT, tone=t - 0.05)
    if r.random() < 0.34:
        clim(p, r.uniform(x0 + 0.8, x1 - 0.8), y + r.choice((0.42, 0.50)), 0.0, r.uniform(0.85, 1.05))


def piliers(side, seed):
    """Trois cases de 8 m : deux loges à l'étage, six étages, et rien de semblable d'une loge à l'autre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.4, DARK)
    for f in range(6):
        y = 4.0 * f
        p.run(y - 0.20, y + 0.24, -1.4, 0.0, 0.03, CONCRETE, tone=r.gauss(0, 0.02))
        p.run(y + 0.20, y + 0.235, -0.1, 0.04, 0.01, STEEL, tone=0.02)
        for k in range(6):
            loge(p, 4.0 * k, 4.0 * k + 4.0, y, r)
    for k in range(6):
        # (Le mur de refend, plus large d'une case à l'autre.)
        w = 0.16 if k % 2 == 0 else 0.11
        p.run(4.0 * k - w, 4.0 * k + w, -1.4, 0.045, 0.02, CONCRETE, True, tone=r.gauss(-0.01, 0.02))
    for x, q, t in ((2.2, 0.07, 0.0), (11.0, 0.10, 0.04), (13.1, 0.05, -0.05), (21.4, 0.08, 0.02)):
        tuyau(p, x, 0, side, q + 0.05, q, PAINT if q > 0.06 else STEEL, t)
    return p


# ---------------------------------------------------------------- 31 : bardages rapiécés

def plaques(side, seed):
    """Seize cases de 8 m : tôles de toutes les venues, petites fenêtres, gaines, climatiseurs en grappes."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.80, DARK)
    genres = ["toles", "fenetres", "gaines", "toles", "clims", "fenetres", "toles", "persiennes", "fenetres", "toles", "clims", "gaines", "toles", "fenetres", "persiennes", "toles"]
    for k, genre in enumerate(genres):
        x0, y0 = 8.0 * (k % 4) + 0.012, 8.0 * (k // 4) + 0.012
        x1, y1 = x0 + 7.976, y0 + 7.976
        # Le fond : des panneaux de largeurs inégales, sur deux étages.
        for f in range(2):
            c, d, x = y0 + 3.988 * f, y0 + 3.988 * (f + 1) - 0.012, x0
            while x < x1 - 0.05:
                w = min(r.choice((1.2, 1.6, 2.0, 2.4)), x1 - x)
                if x1 - x - w < 0.8:
                    w = x1 - x
                z, t = r.uniform(-0.05, 0.02), r.gauss(0, 0.05)
                if r.random() < 0.40:
                    ondes(p, x + 0.006, x + w - 0.006, c, d, z, 0.16, 0.03, PAINT, t, r.random() < 0.75)
                else:
                    p.box(x + 0.006, x + w - 0.006, c, d, -1.4, z, 0.01, PAINT, tone=t, tilt=(r.gauss(0, 0.002), r.gauss(0, 0.002)))
                    if r.random() < 0.6:
                        p.bolts(x + 0.09, x + w - 0.09, c + 0.09, d - 0.09, z, 0.62, 0.018)
                x += w
            p.box(x0, x1, d - 0.10, d + 0.012, -1.4, 0.06, 0.02, STEEL, tone=-0.02)
        for _ in range(r.choice((1, 2, 3))):
            # Des pièces rapportées, vissées par-dessus.
            w, h = r.uniform(0.7, 2.0), r.uniform(0.6, 1.8)
            x, y, z = r.uniform(x0 + 0.1, x1 - w - 0.1), r.uniform(y0 + 0.2, y1 - h - 0.2), r.uniform(0.05, 0.09)
            p.box(x, x + w, y, y + h, -0.2, z, 0.008, PAINT, tone=r.gauss(0.0, 0.10))
            p.bolts(x + 0.07, x + w - 0.07, y + 0.07, y + h - 0.07, z, 0.5, 0.016)
        if genre == "fenetres":
            for f in range(2):
                x = x0 + r.uniform(0.4, 1.2)
                while x < x1 - 1.6:
                    w = r.choice((0.9, 1.3, 1.9))
                    y = y0 + 4.0 * f + 1.05
                    if x + w < x1 - 0.2:
                        fenetre(p, x, x + w, y, y + 1.55, 0.13, 1 if w < 1 else 2, None, r.choice((None, None, 0.4)))
                        p.rail([(y + 1.66, -0.1), (y + 1.60, 0.42), (y + 1.65, 0.43), (y + 1.86, -0.1)][::-1], x - 0.12, x + w + 0.12, STEEL, tone=0.03)
                        if r.random() < 0.4:
                            clim(p, x + 0.5 * w, y - 0.85, 0.07, 0.9)
                    x += w + r.uniform(0.5, 1.6)
        elif genre == "gaines":
            x = x0 + r.uniform(0.8, 3.0)
            for j in range(3):
                w, z = r.uniform(0.45, 0.9), 0.30 + 0.05 * j
                p.box(x, x + w, y0 - 0.012, y1 + 0.012, -0.1, z, 0.03, PAINT, tone=r.gauss(0.04, 0.04))
                for q in range(4):
                    p.box(x - 0.04, x + w + 0.04, y0 + 0.9 + 2.0 * q, y0 + 0.98 + 2.0 * q, -0.1, z + 0.04, 0.01, STEEL)
                x += w + r.uniform(0.15, 0.7)
            for j in range(3):
                q = r.uniform(0.04, 0.09)
                tuyau(p, x + 0.22 * j + 0.15, y0 - 0.012, y1 + 0.012, 0.1 + q, q, r.choice((PAINT, STEEL)), r.gauss(0, 0.05))
        elif genre == "clims":
            for i in range(4):
                for j in range(3):
                    if r.random() < 0.72:
                        clim(p, x0 + 1.1 + 1.92 * i + r.uniform(-0.2, 0.2), y0 + 0.7 + 2.5 * j + r.uniform(-0.2, 0.3), 0.10, r.uniform(0.95, 1.3))
            for i in range(3):
                p.pipe([(x0 + 0.1, y0 + 2.2 + 2.4 * i, 0.14), (x1 - 0.1, y0 + 2.2 + 2.4 * i, 0.14)], 0.045, STEEL, n=8)
        elif genre == "persiennes":
            for f in range(2):
                u = r.uniform(0.3, 2.0)
                c, d = x0 + u, x1 - r.uniform(0.3, 1.6)
                p.frame(c, d, y0 + 4.0 * f + 0.6, y0 + 4.0 * f + 3.3, 0.12, -0.2, 0.20, 0.02, STEEL)
                persiennes(p, c + 0.12, d - 0.12, y0 + 4.0 * f + 0.72, y0 + 4.0 * f + 3.18, 0.16, 0.18, -0.02)
    return p


# ---------------------------------------------------------------- 32 : balcons d'un bout à l'autre

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : à chaque étage un balcon filant, ses garde-corps de toutes les tôles, ses stores."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.4, DARK)
    for f in range(8):
        p.run(4.0 * f - 0.16, 4.0 * f + 0.20, -1.4, 0.0, 0.03, CONCRETE, tone=r.gauss(0, 0.02))
    for k in range(4):
        for f in range(8):
            x0, y = 8.0 * k + 0.012, 4.0 * f
            x1, x = x0 + 7.976, x0
            fond = -0.85
            p.box(x0, x1, y + 0.2, y + 3.84, -1.4, fond, 0.0, CONCRETE, tone=r.gauss(-0.03, 0.03))
            while x < x1 - 0.05:
                w = min(r.choice((1.6, 2.0, 2.4, 3.2)), x1 - x)
                if x1 - x - w < 1.2:
                    w = x1 - x
                a, b, q = x + 0.03, x + w - 0.03, r.random()
                h, t = r.uniform(0.95, 1.2), r.gauss(0.0, 0.08)
                if q < 0.30:
                    garde(p, a, b, y + 0.2, y + 0.2 + h, 0.02, "panneaux", t)
                    n = 2 if w > 1.8 else 1
                    for i in range(n):
                        c = a + (b - a) * i / n
                        fenetre(p, c + 0.03, c + (b - a) / n - 0.03, y + 0.32 + h, y + 3.78, -0.02, 1, None, r.choice((None, None, 0.3, 0.7)))
                else:
                    garde(p, a, b, y + 0.2, y + 0.2 + h, 0.0, r.choice(("ondes", "panneaux", "barreaux", "claies", "ondes")), t)
                    fenetre(p, a + 0.15, b - 0.15, y + 0.3, y + 2.75, fond + 0.20, 2 if w > 1.8 else 1, None, r.choice((None, None, 0.5)))
                    if q < 0.50:
                        s = r.gauss(0.04, 0.09)
                        p.rail([(y + 2.95, 0.50), (y + 3.00, 0.52), (y + 3.56, -0.05), (y + 3.50, -0.10)][::-1], a, b, PAINT, tone=s)
                        p.box(a, b, y + 2.76, y + 2.98, 0.48, 0.51, 0.0, PAINT, tone=s - 0.06)
                    elif q < 0.66:
                        linge(p, a, b, y + 2.8, -0.14)
                    elif q < 0.80:
                        clim(p, 0.5 * (a + b), y + 0.45, 0.04, 0.95)
                if r.random() < 0.4:
                    p.box(x - 0.05, x + 0.05, y + 0.2, y + 3.84, -1.4, 0.03, 0.02, CONCRETE, tone=-0.02)
                x += w
    return p


# ---------------------------------------------------------------- 34 : toits

def toits(side, seed):
    """Neuf cases de 16 m : des lés de goudron, des tôles posées dessus, des gaines, des coffres ; peu de chose en saillie,
    le reste y est bâti."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.25, DARK)
    for k in range(9):
        x0, y0 = 16.0 * (k % 3) + 0.01, 16.0 * (k // 3) + 0.01
        x1, y1 = x0 + 15.98, y0 + 15.98
        n = 8
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            c = y0
            while c < y1 - 0.1:
                d = min(c + r.uniform(4, 9), y1)
                d = y1 if y1 - d < 2 else d
                p.box(a - 0.05 if i else a, b, c, d, -0.3, 0.006 * (i % 2) + r.uniform(0, 0.004), 0.004, CONCRETE, tone=r.gauss(-0.02, 0.035))
                c = d
        for _ in range(r.choice((3, 4, 5))):
            w, h = r.uniform(1.5, 5), r.uniform(1.2, 4)
            x, y, z = r.uniform(x0 + 0.3, x1 - w - 0.3), r.uniform(y0 + 0.3, y1 - h - 0.3), r.uniform(0.05, 0.14)
            if r.random() < 0.6:
                ondes(p, x, x + w, y, y + h, z, 0.2, 0.035, PAINT, r.gauss(0.06, 0.08), r.random() < 0.5)
            else:
                p.box(x, x + w, y, y + h, -0.1, z, 0.02, PAINT, tone=r.gauss(0.04, 0.07))
        for _ in range(r.choice((2, 3))):
            y, z = r.uniform(y0 + 1, y1 - 1), r.uniform(0.35, 0.55)
            a, b, q = x0 + r.uniform(0.3, 5), x1 - r.uniform(0.3, 5), r.uniform(0.18, 0.36)
            if r.random() < 0.5:
                p.box(a, b, y - q, y + q, -0.1, z, 0.03, STEEL, tone=0.08)
                for i in range(int((b - a) / 1.6)):
                    p.box(a + 1.6 * i + 0.8, a + 1.6 * i + 0.88, y - q - 0.04, y + q + 0.04, -0.1, z + 0.04, 0.01, STEEL, tone=0.02)
            else:
                p.flanged([(a, y, q * 0.6 + 0.08), (b, y, q * 0.6 + 0.08)], q * 0.6, 0.0, 2.4, PAINT, tone=r.gauss(0, 0.05))
        for _ in range(r.choice((2, 3, 4))):
            x, y, s = r.uniform(x0 + 1.4, x1 - 1.4), r.uniform(y0 + 1.4, y1 - 1.4), r.uniform(0.6, 1.1)
            z = r.uniform(0.60, 0.95)
            p.box(x - s, x + s, y - s, y + s, -0.1, z, 0.04, PAINT, tone=r.gauss(0.05, 0.05))
            p.disc(x, y, s * 0.78, 0, z + 0.05, 0.02, STEEL, n=24)
            p.disc(x, y, s * 0.68, 0, z + 0.055, 0.0, DARK, n=24)
            for i in range(3):
                p.disc(x, y, s * (0.55 - 0.18 * i), 0, z + 0.06 + 0.004 * i, 0.0, (STEEL, DARK, STEEL)[i], n=20)
        if k in (1, 5, 6):
            # Une verrière au ras du toit.
            x, y = r.uniform(x0 + 1, x1 - 5), r.uniform(y0 + 1, y1 - 3.5)
            for i in range(4):
                p.box(x + i, x + i + 0.94, y, y + 2.4, -0.1, 0.24, 0.0, GLASS)
            p.frame(x - 0.1, x + 4.04, y - 0.1, y + 2.5, 0.1, -0.1, 0.30, 0.02, STEEL)
    return p


# ---------------------------------------------------------------- 35 : la dalle mouillée

def dalles(side, seed):
    """De grandes dalles noires, presque polies, des joints où l'eau court, un caniveau, une grille ; quelques pavés de
    lumière."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.10, DARK)
    for j in range(12):
        long = r.choice((3.0, 4.0))
        n = round(side / long)
        shift = r.uniform(0, long)
        for i in range(n):
            a, c = long * i + shift + 0.008, 2.0 * j + 0.008
            z = r.uniform(-0.0015, 0.0015)
            p.box(a, a + long - 0.016, c, c + 1.984, -0.4, z, 0.005, CONCRETE, tone=r.gauss(0, 0.045) - (0.08 if r.random() < 0.10 else 0.0), rough=r.uniform(-0.40, -0.25), tilt=(r.gauss(0, 0.0007), r.gauss(0, 0.0007)))
    # Le caniveau, d'un bord à l'autre.
    p.run(9.80, 10.20, -0.4, 0.004, 0.003, STEEL, tone=-0.05)
    for i in range(int(side / 0.12)):
        p.box(0.12 * i + 0.03, 0.12 * i + 0.09, 9.86, 10.14, -0.1, 0.014, 0.0, DARK, tone=-0.05)
    for x, y in ((5.0, 3.0), (17.0, 15.0)):
        p.disc(x, y, 0.36, -0.2, 0.006, 0.003, STEEL, n=32)
        p.disc(x, y, 0.29, -0.2, 0.008, 0.0, CONCRETE, n=32, tone=-0.1)
        for i in range(5):
            p.box(x - 0.18, x + 0.18, y - 0.17 + 0.08 * i, y - 0.14 + 0.08 * i, -0.1, 0.012, 0.003, STEEL)
    for x, y in ((2.0, 10.0), (8.0, 10.0), (14.0, 10.0), (20.0, 10.0)):
        p.box(x - 0.30, x + 0.30, y - 0.11, y + 0.11, -0.1, 0.0075, 0.0, GLASS)
    return p


# ---------------------------------------------------------------- 36 : tôle peinte

def coque(side, seed):
    """Seize cases de 10 m : tôles peintes, vissées, repeintes par morceaux ; une sur trois ondulée."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.40, DARK)
    for k in range(16):
        x0, y0 = 10.0 * (k % 4) + 0.010, 10.0 * (k // 4) + 0.010
        for j in range(4):
            a, x = y0 + 2.495 * j, x0
            while x < x0 + 9.9:
                w = min(r.choice((1.25, 2.5, 2.5)), x0 + 9.98 - x)
                w = x0 + 9.98 - x if x0 + 9.98 - x - w < 1.0 else w
                t = r.gauss(0, 0.035)
                if r.random() < 0.30:
                    ondes(p, x + 0.005, x + w - 0.005, a + 0.005, a + 2.49, 0.0, 0.14, 0.03, PAINT, t)
                else:
                    z = r.uniform(-0.01, 0.01)
                    p.box(x + 0.005, x + w - 0.005, a + 0.005, a + 2.49, -1.4, z, 0.008, PAINT, tone=t)
                    if r.random() < 0.7:
                        p.bolts(x + 0.07, x + w - 0.07, a + 0.08, a + 2.42, z, 0.6, 0.016)
                x += w
        if k % 3 == 0:
            w, h = r.uniform(1.0, 3.0), r.uniform(0.8, 1.8)
            x, y = r.uniform(x0 + 0.2, x0 + 9.7 - w), r.uniform(y0 + 0.2, y0 + 9.7 - h)
            p.box(x, x + w, y, y + h, -0.1, 0.035, 0.008, PAINT, tone=r.choice((-0.12, 0.12)))
            p.bolts(x + 0.07, x + w - 0.07, y + 0.07, y + h - 0.07, 0.035, 0.45, 0.016)
    return p


# nom : (couche, côté en mètres, d'où vient le jour, rayons)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "toits": (4, 48.0, OUT, 48),
    "dalles": (5, 24.0, OUT, 48),
    "coque": (6, 40.0, UP, 48),
}
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "toits": (16, 16), "coque": (10, 10)}
# Rien ne ruisselle sur une dalle : l'eau y reste, comme sur un toit.
PATINES = {"dalles": "toits"}
