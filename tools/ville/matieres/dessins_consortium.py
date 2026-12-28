"""Les matières du style « consortium » : tôles soudées, nervures et persiennes, fentes de lumière, ponts brun-rouge,
ocre des arêtes. Mêmes couches et mêmes cases que dessins.py ; les autres couches restent communes."""
from dessins import OUT, UP, risers, works
from pieces import CONCRETE, DARK, GLASS, PAINT, STEEL, Panel


# ---------------------------------------------------------------- mots

def bead(p, x0, x1, y0, y1, z, w=0.035, up=0.018):
    """Un cordon de soudure, d'un coin à l'autre."""
    if x1 - x0 > y1 - y0:
        p.rail([(y0 - w, z - 0.02), (y0 - 0.5 * w, z + up), (y0 + 0.5 * w, z + up), (y0 + w, z - 0.02)][::-1], x0, x1, STEEL, tone=0.05)
    else:
        p.rail([(x0 - w, z - 0.02), (x0 - 0.5 * w, z + up), (x0 + 0.5 * w, z + up), (x0 + w, z - 0.02)], y0, y1, STEEL, True, tone=0.05)


def sheet(p, x0, x1, y0, y1, z, wide, tall, kind=PAINT, tone=0.0, spread=0.035):
    """Des tôles bord à bord, les joints soudés, montés en quinconce."""
    r = p.r
    ny = max(round((y1 - y0) / tall), 1)
    h = (y1 - y0) / ny
    for j in range(ny):
        a = y0 + j * h
        cuts = [x0]
        x = x0 + wide * (0.5 if j % 2 else 1.0)
        while x < x1 - 0.8:
            cuts.append(x)
            x += wide
        cuts.append(x1)
        for u, v in zip(cuts, cuts[1:]):
            # (Le soudage les gondole un peu.)
            p.box(u + 0.004, v - 0.004, a + 0.004, a + h - 0.004, -1.6, z, 0.006, kind, tone=tone + r.gauss(0, spread), tilt=(r.gauss(0, 0.0015), r.gauss(0, 0.0015)))
        for u in cuts[1:-1]:
            bead(p, u, u, a, a + h, z)
        if j:
            bead(p, x0, x1, a, a, z)


def slit(p, x0, x1, y, tall, z, step=1.0, dark=0.10):
    """Une fente vitrée sous sa casquette de tôle, au fond d'un cadre."""
    r = p.r
    p.box(x0, x1, y, y + tall, -1.6, z - 0.42, 0.0, DARK)
    n = max(round((x1 - x0) / step), 1)
    w, own, left = (x1 - x0) / n, 0.0, 0
    for i in range(n):
        if left == 0:
            own, left = r.random(), r.choice((1, 2, 3))
        left -= 1
        a, b = x0 + i * w, x0 + (i + 1) * w
        if r.random() < dark:
            p.box(a + 0.03, b - 0.03, y, y + tall, -1.0, z - 0.30, 0.01, PAINT, tone=-0.08)
        else:
            p.box(a + 0.02, b - 0.02, y, y + tall, -1.0, z - 0.34, 0.0, GLASS, own=own)
        p.box(a - 0.03, a + 0.03, y, y + tall, -1.0, z - 0.22, 0.01, STEEL, tone=-0.05)
    q = y + tall
    p.rail([(q, z - 0.6), (q, z + 0.16), (q + 0.04, z + 0.22), (q + 0.20, z + 0.17), (q + 0.26, z - 0.02), (q + 0.26, z - 0.6)][::-1], x0, x1, STEEL, tone=0.03)
    p.rail([(y - 0.14, z - 0.6), (y - 0.14, z + 0.05), (y - 0.08, z + 0.08), (y, z - 0.02), (y, z - 0.6)][::-1], x0, x1, STEEL)


def rib(p, x, w, z, side, tone=0.0):
    """Une nervure en I qui monte sans fin : âme, semelle, un cordon de chaque côté."""
    p.run(x - 0.35 * w, x + 0.35 * w, -1.6, z - 0.10, 0.02, STEEL, True, tone=tone - 0.05)
    p.run(x - w, x + w, z - 0.10, z, 0.018, PAINT, True, tone=tone)


def blades(p, x0, x1, y0, y1, z, pitch, tone):
    """Une persienne à lames droites : vue de face, elle ne penche ni vers le haut ni vers le bas."""
    p.box(x0, x1, y0, y1, -1.5, z - 0.34, 0.0, DARK)
    n = max(round((y1 - y0) / pitch), 1)
    w, part = (y1 - y0) / n, p.r.random()
    for i in range(n):
        p.box(x0, x1, y0 + (i + 0.18) * w, y0 + (i + 0.74) * w, z - 0.30, z, 0.02, STEEL, part=part, tone=tone + p.r.uniform(-0.015, 0.015))


def hatch(p, x, y, z):
    z += p.r.uniform(0.0, 0.01)
    p.soft(x - 0.45, x + 0.45, y - 0.70, y + 0.70, -0.1, z + 0.05, 0.16, 0.02, STEEL)
    p.soft(x - 0.37, x + 0.37, y - 0.62, y + 0.62, 0, z + 0.09, 0.12, 0.02, PAINT, tone=-0.03)
    p.disc(x, y, 0.13, 0, z + 0.14, 0.02, STEEL, n=16)
    p.bolts(x - 0.41, x + 0.41, y - 0.66, y + 0.66, z + 0.05, 0.3, 0.018)


def patch(p, x0, x1, y0, y1, z, tone):
    """Une pièce rapportée, soudée tout autour, ses coins arrondis."""
    # (Jamais deux au même niveau : l'une peut mordre sur l'autre.)
    z += p.r.uniform(0.0, 0.012)
    p.soft(x0, x1, y0, y1, -0.1, z + 0.030, 0.14, 0.012, PAINT, tone=tone)
    p.soft(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, -0.1, z + 0.0145, 0.17, 0.01, STEEL, tone=0.04)


# ---------------------------------------------------------------- 30 : nervures et persiennes

def piliers(side, seed):
    """Trois cases de 8 m : des nervures tous les deux mètres, entre elles tôle, persiennes, une fente qui monte. Tout
    s'y répète d'étage en étage : une case peut reprendre à n'importe lequel."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.5, DARK)
    for k in range(3):
        x0 = 8.0 * k
        # (Une demi-nervure à chaque bord : elle rencontre celle de la case voisine.)
        for i in range(5):
            x = x0 + 2.0 * i
            if i in (0, 4):
                a, b = (x, x + 0.20) if i == 0 else (x - 0.20, x)
                p.run(a, b, -1.5, 0.30, 0.0, PAINT, True)
            else:
                rib(p, x, 0.17 if i % 2 else 0.24, 0.24 if i % 2 else 0.36, side, r.gauss(0, 0.02))
        for i in range(4):
            a, b = x0 + 2.0 * i + 0.26, x0 + 2.0 * i + 1.74
            kind = [("plate", "glass", "louvre", "plate"), ("louvre", "louvre", "plate", "pipes"), ("plate", "louvre", "glass", "plate")][k][i]
            for f in range(6):
                y = 4.0 * f
                p.box(a - 0.1, b + 0.1, y + 3.80, y + 4.0, -1.5, 0.02, 0.03, STEEL, tone=0.02)
                if kind == "plate":
                    p.box(a, b, y, y + 3.8, -1.5, -0.20, 0.01, PAINT, tone=r.gauss(-0.02, 0.03))
                    bead(p, a, b, y + 1.9, y + 1.9, -0.20)
                    if r.random() < 0.22:
                        patch(p, a + 0.25, b - 0.25, y + 0.5, y + 1.5, -0.20, 0.06)
                    elif r.random() < 0.25:
                        hatch(p, 0.5 * (a + b), y + 1.0, -0.20)
                elif kind == "louvre":
                    blades(p, a, b, y + 0.12, y + 3.72, -0.06, 0.26, r.uniform(-0.05, 0.02))
                elif kind == "pipes":
                    p.box(a, b, y, y + 3.8, -1.5, -0.55, 0.0, CONCRETE, tone=-0.10)
                else:
                    p.box(a, b, y, y + 3.8, -1.5, -0.42, 0.0, DARK)
                    own = r.random()
                    for g in range(2):
                        p.box(a + 0.32, b - 0.32, y + 0.5 + 1.5 * g, y + 1.9 + 1.5 * g, -1.0, -0.36, 0.0, GLASS, own=own)
                    p.frame(a + 0.24, b - 0.24, y + 0.42, y + 3.48, 0.09, -0.6, -0.20, 0.015, STEEL)
            if kind == "pipes":
                for j, (q, z) in enumerate(((0.13, -0.30), (0.22, -0.26), (0.09, -0.36))):
                    x = a + 0.24 + 0.46 * j + (0.06 if j == 1 else 0)
                    p.pipe([(x, 0, z), (x, side, z)], q, (STEEL, PAINT, STEEL)[j], caps=False, tone=0.05 * j)
                    for f in range(6):
                        p.pipe([(x, 4.0 * f + 2.0, z), (x, 4.0 * f + 2.14, z)], q * 1.22 + 0.01, STEEL, n=18)
    return p


# ---------------------------------------------------------------- 31 : tôles sombres

def plaques(side, seed):
    """Seize cases de 8 m : bordés soudés, raidis, ouverts de fentes, couverts de coffrets."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.60, DARK)
    kinds = ["calm", "slit", "ribs", "calm", "boxes", "calm", "slit", "works", "ribs", "slit", "calm", "boxes", "calm", "chase", "slit", "calm"]
    for k, kind in enumerate(kinds):
        x0, y0 = 8.0 * (k % 4) + 0.012, 8.0 * (k // 4) + 0.012
        x1, y1 = x0 + 7.976, y0 + 7.976
        t = r.gauss(0, 0.02)
        if kind == "calm":
            sheet(p, x0, x1, y0, y1, 0.0, 4.0, 2.0, tone=t)
            for _ in range(r.choice((1, 2, 3))):
                x, y, w, h = r.uniform(x0 + 0.4, x1 - 2.4), r.uniform(y0 + 0.4, y1 - 1.8), r.uniform(0.7, 1.9), r.uniform(0.6, 1.4)
                patch(p, x, x + w, y, y + h, 0.0, r.choice((-0.06, 0.07, 0.04)))
            if r.random() < 0.5:
                hatch(p, r.uniform(x0 + 1, x1 - 1), y0 + 1.0, 0.0)
        elif kind == "slit":
            for f in (0.0, 4.0):
                a, b = y0 + f, min(y0 + f + 4.0, y1)
                sheet(p, x0, x1, a, a + 1.55, 0.0, 4.0, 1.55, tone=t)
                sheet(p, x0, x1, a + 2.75, b, 0.0, 4.0, 1.2, tone=t)
                u, v = r.choice(((0.5, 7.4), (0.5, 5.2), (2.4, 7.4), (1.2, 6.6)))
                for c, d in ((x0, x0 + u), (x0 + v, x1)):
                    p.box(c, d, a + 1.55, a + 2.75, -1.6, 0.0, 0.006, PAINT, tone=t + r.gauss(0, 0.03))
                slit(p, x0 + u, x0 + v, a + 1.70, 0.75, 0.0)
        elif kind == "ribs":
            sheet(p, x0, x1, y0, y1, -0.05, 4.0, 4.0, tone=t)
            for i in range(8):
                x = x0 + 0.5 + i * 0.997
                p.box(x - 0.09, x + 0.09, y0 + 0.25, y1 - 0.25, -0.2, 0.20, 0.03, PAINT, tone=t + 0.02)
                p.box(x - 0.03, x + 0.03, y0 + 0.10, y1 - 0.10, -0.2, 0.05, 0.02, STEEL)
            for y in (y0 + 0.25, y0 + 4.0, y1 - 0.25):
                p.box(x0 + 0.1, x1 - 0.1, y - 0.10, y + 0.10, -0.2, 0.26, 0.03, STEEL, tone=0.02)
        elif kind == "boxes":
            sheet(p, x0, x1, y0, y1, 0.0, 4.0, 2.0, tone=t)
            for i, j in r.sample([(i, j) for i in range(2) for j in range(2)], 3):
                w, h = r.uniform(1.8, 3.4), r.uniform(1.4, 3.2)
                x, y, out = x0 + 4.0 * i + r.uniform(0.2, 3.7 - w), y0 + 4.0 * j + r.uniform(0.2, 3.7 - h), r.uniform(0.35, 0.8)
                p.box(x, x + w, y, y + h, 0, out, 0.06, PAINT, tone=r.gauss(0, 0.05))
                p.bolts(x + 0.12, x + w - 0.12, y + 0.12, y + h - 0.12, out, 0.45, 0.024)
                if r.random() < 0.7:
                    p.frame(x + 0.24, x + w - 0.24, y + 0.26, y + h - 0.26, 0.08, out - 0.1, out + 0.08, 0.02, STEEL)
                    p.slats(x + 0.32, x + w - 0.32, y + 0.34, y + h - 0.34, out + 0.06, 0.20, 0.14, STEEL, tone=-0.05)
        elif kind == "works":
            sheet(p, x0, x1, y0, y0 + 2.4, 0.0, 4.0, 2.4, tone=t)
            works(p, x0 + 0.1, x1 - 0.1, y0 + 2.5, y1 - 0.1, 0.0)
        else:
            s = x0 + 2.4
            sheet(p, x0, s, y0, y1, 0.0, 4.0, 2.0, tone=t), sheet(p, s + 3.4, x1, y0, y1, 0.0, 4.0, 2.0, tone=t)
            risers(p, s, s + 3.4, y0, y1, 0.0)
    return p


# ---------------------------------------------------------------- 32 : grandes tôles claires

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : le bordé d'une coque, à peine ouvert, rouillé sous ce qui dépasse."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.40, DARK)
    for k in range(8):
        x0, y0 = 8.0 * (k % 4) + 0.010, 16.0 * (k // 4) + 0.010
        x1, y1 = x0 + 7.98, y0 + 15.98
        sheet(p, x0, x1, y0, y1, 0.0, 8.0, 3.196, tone=r.gauss(0, 0.012), spread=0.022)
        # Une lisse : une cornière longue, un étage sur deux.
        for y in (y0 + 3.2, y0 + 9.6):
            p.rail([(y + 0.05, -0.1), (y + 0.05, 0.16), (y + 0.09, 0.19), (y + 0.24, 0.05), (y + 0.24, -0.1)][::-1], x0, x1, STEEL, tone=0.02)
        for _ in range(r.choice((2, 3))):
            x, y, w, h = r.uniform(x0 + 0.5, x1 - 3.0), y0 + 3.2 * r.randrange(5) + r.uniform(0.5, 1.2), r.uniform(1.0, 2.5), r.uniform(0.8, 1.6)
            patch(p, x, x + w, y, y + h, 0.0, r.choice((-0.05, 0.05, 0.03)))
        # Dalots : ce qui en coule marque la tôle.
        for i in range(r.choice((1, 2, 3))):
            x, y = r.uniform(x0 + 0.8, x1 - 0.8), y0 + r.choice((6.1, 12.5))
            p.soft(x - 0.34, x + 0.34, y - 0.13, y + 0.13, -0.1, 0.070 + 0.002 * i, 0.12, 0.02, STEEL)
            p.soft(x - 0.26, x + 0.26, y - 0.07, y + 0.07, -0.1, 0.075 + 0.002 * i, 0.06, 0.0, DARK, tone=-0.1)
        if k in (1, 4, 6):
            # Des hublots en ligne, chacun sa bride.
            y, n = y0 + r.choice((4.9, 11.3)), 5
            for i in range(n):
                x = x0 + 1.4 + i * 1.3
                p.disc(x, y, 0.36, -0.1, 0.09, 0.03, STEEL, n=28)
                p.disc(x, y, 0.25, -0.1, 0.095, 0.0, GLASS, n=28)
        if k in (2, 7):
            # Une échelle.
            x = x0 + r.uniform(2, 6)
            for s in (-0.22, 0.22):
                p.box(x + s - 0.03, x + s + 0.03, y0 + 0.2, y1 - 0.2, 0.0, 0.22, 0.01, STEEL)
            for i in range(48):
                p.box(x - 0.20, x + 0.20, y0 + 0.4 + 0.32 * i, y0 + 0.44 + 0.32 * i, 0.12, 0.17, 0.0, STEEL)
    return p


# ---------------------------------------------------------------- 33 : fentes de lumière

def bandeaux(side, seed):
    """Trois cases sur six étages : à chaque étage la fente court d'un bout à l'autre, à une hauteur à elle."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.2, DARK)
    floors = [(1.30, 0.95, "sheet"), (0.70, 1.55, "slats"), (1.30, 0.95, "ribs"), (1.55, 0.60, "sheet"), (0.70, 1.55, "ribs"), (1.30, 0.95, "slats")]
    for f, (y, tall, low) in enumerate(floors):
        a = 4.0 * f
        for k in range(3):
            x0, x1 = 8.0 * k + 0.010, 8.0 * k + 7.990
            slit(p, x0, x1, a + y, tall, 0.0, 1.0, 0.14)
            top = a + y + tall + 0.26
            t = r.gauss(0, 0.025)
            sheet(p, x0, x1, top, a + 4.0 - 0.02, -0.04, 4.0, 2.0, tone=t)
            b = a + y - 0.14
            if low == "sheet" or b - a < 0.8:
                sheet(p, x0, x1, a + 0.02, b, -0.04, 4.0, 2.0, tone=t)
            elif low == "slats":
                blades(p, x0 + 0.2, x1 - 0.2, a + 0.16, b - 0.10, 0.0, 0.20, -0.05)
                p.frame(x0, x1, a + 0.02, b, 0.14, -1.2, 0.03, 0.02, STEEL)
            else:
                sheet(p, x0, x1, a + 0.02, b, -0.10, 8.0, 2.0, tone=t)
                for i in range(8):
                    p.box(x0 + 0.42 + i, x0 + 0.56 + i, a + 0.06, b - 0.04, -0.3, 0.05, 0.02, PAINT, tone=t + 0.02)
            if r.random() < 0.6:
                u = r.uniform(x0 + 0.5, x1 - 2.5)
                q = a + 4.0 - 0.62
                if q - top > 0.1:
                    p.box(u, u + r.uniform(0.8, 1.9), q, q + 0.42, 0, 0.16, 0.03, STEEL, tone=-0.03)
        # Un rebord de tôle à l'étage.
        p.run(a - 0.05, a + 0.06, -1.2, 0.10, 0.02, STEEL, tone=0.03)
    return p


# ---------------------------------------------------------------- 35 : pont

def dalles(side, seed):
    """Le pont où l'on se pose : tôles brun-rouge larmées, anneaux, grilles, peintures passées, de petites lampes à ras."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.10, DARK)
    wide, tall = 6.0, 2.4
    for j in range(10):
        for i in range(4):
            a, c = wide * i + (3.0 if j % 2 else 0.0) + 0.006, tall * j + 0.006
            b, d = a + wide - 0.012, c + tall - 0.012
            t, z = r.gauss(0, 0.040) - (0.09 if r.random() < 0.12 else 0.0), r.uniform(-0.002, 0.002)
            q = r.random()
            if q < 0.07:
                # Une grille au-dessus du vide.
                p.box(a, b, c, d, -0.4, -0.16, 0.0, DARK, tone=-0.08)
                p.frame(a, b, c, d, 0.12, -0.4, 0.012, 0.01, STEEL)
                for k in range(int((b - a) / 0.16)):
                    p.box(a + 0.08 + 0.16 * k, a + 0.11 + 0.16 * k, c + 0.05, d - 0.05, -0.12, 0.004, 0.0, STEEL)
                for k in range(1, 4):
                    p.box(a + 0.05, b - 0.05, c + k * tall / 4 - 0.02, c + k * tall / 4 + 0.02, -0.12, -0.004, 0.0, STEEL)
                continue
            p.box(a, b, c, d, -0.4, z, 0.004, CONCRETE, tone=t, tilt=(r.gauss(0, 0.0008), r.gauss(0, 0.0008)))
            if q < 0.30:
                # (Larmes : des grains couchés un sens sur deux.)
                for u in range(int(wide / 0.30)):
                    for v in range(int(tall / 0.30)):
                        x, y, s = a + 0.17 + 0.30 * u, c + 0.17 + 0.30 * v, (u + v) % 2
                        w, h = (0.085, 0.022) if s else (0.022, 0.085)
                        p.box(x - w, x + w, y - h, y + h, z - 0.01, z + 0.007, 0.004, CONCRETE, tone=t + 0.03, part=0.3)
            elif q < 0.44:
                x, y = r.uniform(a + 0.8, b - 0.8), r.uniform(c + 0.6, d - 0.6)
                p.disc(x, y, 0.21, -0.2, z + 0.006, 0.003, STEEL, n=24)
                p.disc(x, y, 0.15, -0.2, z + 0.008, 0.0, DARK, n=24)
                p.box(x - 0.14, x + 0.14, y - 0.03, y + 0.03, -0.1, z + 0.014, 0.006, STEEL)
            elif q < 0.52:
                patch(p, a + 0.6, a + 0.6 + r.uniform(1.0, 2.6), c + 0.5, d - 0.5, z - 0.012, t + r.choice((-0.08, 0.08)))
    # Peinture : une file de tirets, un angle, une rangée de hachures ; elle est à moitié partie.
    for i in range(6):
        p.box(11.2, 11.5, 4.0 * i + 0.4, 4.0 * i + 2.9, -0.05, 0.0075, 0.0, PAINT, tone=0.27)
    for i, (x0, x1, y0, y1) in enumerate(((2.0, 5.0, 14.0, 14.3), (2.0, 2.3, 11.6, 14.3), (17.2, 20.8, 3.0, 3.3), (20.5, 20.8, 3.0, 6.0))):
        p.box(x0, x1, y0, y1, -0.05, 0.0080 + 0.0004 * i, 0.0, PAINT, tone=0.27)
    for i in range(7):
        x = 14.4 + 0.9 * i
        p.prism([(x, 18.4), (x + 0.42, 18.4), (x + 1.3, 19.7), (x + 0.88, 19.7)], -0.05, 0.0078, 0.0, PAINT, tone=0.27)
    for x, y in ((11.35, 3.45), (11.35, 15.45), (23.3, 9.45), (23.3, 21.45)):
        p.soft(x - 0.24, x + 0.24, y - 0.14, y + 0.14, -0.1, 0.012, 0.08, 0.004, STEEL)
        p.soft(x - 0.17, x + 0.17, y - 0.08, y + 0.08, -0.1, 0.0125, 0.05, 0.0, GLASS)
    return p


# ---------------------------------------------------------------- 36 : l'ocre des arêtes

def coque(side, seed):
    """Seize cases de 10 m : tôles peintes, écaillées aux joints ; quelques-unes barrées de larges chevrons."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.40, DARK)
    for k in range(16):
        x0, y0 = 10.0 * (k % 4) + 0.012, 10.0 * (k // 4) + 0.012
        x1, y1 = x0 + 9.976, y0 + 9.976
        sheet(p, x0, x1, y0, y1, 0.0, 5.0, 2.494, tone=r.gauss(0, 0.015), spread=0.020)
        if k in (2, 7, 13):
            # Des barres d'acier nu dans la peinture.
            for i in range(5):
                x = x0 + 0.6 + 1.62 * i
                p.prism([(x, y0 + 0.4), (x + 0.75, y0 + 0.4), (x + 2.55, y0 + 2.2), (x + 1.80, y0 + 2.2)], -0.05, 0.010, 0.0, STEEL, tone=-0.30)
        elif k in (4, 9, 15):
            x, y = r.uniform(x0 + 1, x1 - 3.4), r.uniform(y0 + 1, y1 - 2.4)
            patch(p, x, x + r.uniform(1.2, 2.4), y, y + r.uniform(0.8, 1.5), 0.0, -0.05)
        elif k in (0, 11):
            hatch(p, x0 + r.uniform(1.5, 8.5), y0 + 1.25, 0.0)
        elif k in (5, 10):
            for i in range(4):
                p.box(x0 + 1.0 + 2.2 * i, x0 + 1.5 + 2.2 * i, y0 + 5.4, y0 + 5.7, -0.1, 0.16, 0.03, STEEL)
        if r.random() < 0.4:
            p.bolts(x0 + 0.15, x1 - 0.15, y0 + 0.15, y0 + 2.34, 0.0, 0.62, 0.026)
    return p


# nom : (couche, côté en mètres, d'où vient le jour, rayons)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "bandeaux": (3, 24.0, UP, 48),
    "dalles": (5, 24.0, OUT, 48),
    "coque": (6, 40.0, UP, 48),
}
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "bandeaux": (8, 4), "coque": (10, 10)}
# Le pont vieillit comme un toit : l'eau y reste.
PATINES = {"dalles": "toits"}
