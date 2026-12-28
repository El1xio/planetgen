"""Les matières du style « béton » : banches, nervures bouchardées, caissons, loges, toits d'étanchéité, dalles
coulées. Mêmes couches et mêmes cases que dessins.py ; les autres couches restent communes."""
from dessins import OUT, UP, paving, spread
from pieces import CONCRETE, DARK, GLASS, MORTAR, PAINT, STEEL, Panel


# ---------------------------------------------------------------- mots

def planks(p, x0, x1, y0, y1, z, wide=0.24, upright=True, tone=0.0, deep=-1.2):
    """Du béton tel que ses planches l'ont laissé : chacune un peu plus haute ou plus creuse que la voisine."""
    r = p.r
    a, b = (x0, x1) if upright else (y0, y1)
    n = max(round((b - a) / wide), 1)
    w = (b - a) / n
    part = r.random()
    for i in range(n):
        s, t = a + i * w + 0.003, a + (i + 1) * w - 0.003
        q = z + r.gauss(0, 0.006)
        k = dict(tone=tone + r.gauss(0, 0.022), part=(part + 0.013 * i) % 1.0, tilt=(r.gauss(0, 0.012), 0.0) if upright else (0.0, r.gauss(0, 0.012)))
        if upright:
            p.box(s, t, y0, y1, deep, q, 0.005, CONCRETE, **k)
        else:
            p.box(x0, x1, s, t, deep, q, 0.005, CONCRETE, **k)


def ties(p, x0, x1, y0, y1, z, every=1.6):
    """Les trous des tirants, bouchés un peu en retrait."""
    r = p.r
    n, m = max(round((x1 - x0) / every), 1), max(round((y1 - y0) / every), 1)
    for i in range(n):
        for j in range(m):
            x, y = x0 + (i + 0.5) * (x1 - x0) / n, y0 + (j + 0.5) * (y1 - y0) / m
            p.disc(x, y, 0.062, z - 0.2, z + 0.020, 0.004, DARK, n=12, tone=-0.02)
            p.disc(x, y, 0.045, z - 0.2, z + 0.022, 0.004, MORTAR, n=10, tone=r.uniform(-0.02, 0.10))


def pane(p, x0, x1, y0, y1, z, own=None, cut=0.0):
    """Une vitre dans son cadre d'acier, au fond ; `cut` : une traverse à cette part de la hauteur."""
    own = p.r.random() if own is None else own
    p.box(x0, x1, y0, y1, -2.6, z - 0.06, 0.0, GLASS, own=own)
    p.frame(x0, x1, y0, y1, 0.055, -2.6, z, 0.01, STEEL, tone=-0.10)
    if cut:
        y = y0 + cut * (y1 - y0)
        p.box(x0, x1, y - 0.025, y + 0.025, -2.6, z - 0.01, 0.008, STEEL, tone=-0.10)


def splay(p, x0, x1, y0, y1, z0, z1, w, tone=0.0, sill=None):
    """Quatre joues qui s'évasent du fond (z0) vers le nu (z1), larges de w au fond, d'un doigt devant."""
    e, d = 0.10, 0.10 if sill is None else sill
    k = dict(tone=tone, part=p.r.random())
    p.rail([(x0, -2.6), (x0, z1), (x0 + e, z1), (x0 + w, z0), (x0 + w, -2.6)], y0, y1, CONCRETE, True, **k)
    p.rail([(x1 - w, -2.6), (x1 - w, z0), (x1 - e, z1), (x1, z1), (x1, -2.6)], y0, y1, CONCRETE, True, **k)
    # (D'un cheveu plus hautes : deux faces au même nu se feraient de l'ombre.)
    q = z1 + 0.004
    p.rail([(y0, -2.6), (y0, q), (y0 + d, q), (y0 + w, z0), (y0 + w, -2.6)][::-1], x0 + 0.005, x1 - 0.005, CONCRETE, tone=tone + 0.02, part=k["part"])
    p.rail([(y1 - w, -2.6), (y1 - w, z0), (y1 - e, q), (y1, q), (y1, -2.6)][::-1], x0 + 0.005, x1 - 0.005, CONCRETE, tone=tone - 0.02, part=k["part"])


# ---------------------------------------------------------------- 30 : nervures bouchardées

def piliers(side, seed):
    """Trois cases de 8 m : des nervures de 50 cm montées sans fin et cassées au marteau ; une levée tous les quatre
    mètres, où une case peut reprendre ; dans la troisième, une fente de vitre étroite, à certains étages."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.40, DARK)
    slit = (21.25, 22.25)
    for a, b in ((0.0, slit[0]), (slit[1], side)):
        p.run(a, b, -0.6, -0.15, 0.0, CONCRETE, True, tone=-0.13)
    for i in range(48):
        x = 0.25 + 0.5 * i
        if slit[0] < x < slit[1]:
            continue
        shift = r.gauss(0, 0.012)
        for f in range(6):
            y = 4.0 * f + 0.05
            while y < 4.0 * f + 3.94:
                # (Cassée : chaque éclat a sa longueur, sa face, son inclinaison.)
                h = min(r.uniform(0.07, 0.26), 4.0 * f + 3.95 - y)
                a, b = r.uniform(0.128, 0.152), r.uniform(0.128, 0.152)
                p.prism([(x - a, y), (x + b, y + r.uniform(-0.02, 0.02)), (x + b - r.uniform(0, 0.03), y + h), (x - a + r.uniform(0, 0.03), y + h)],
                        -0.4, r.uniform(-0.030, 0.022), 0.016, CONCRETE, tone=shift + r.gauss(0, 0.013), part=(0.02 * i) % 1.0, tilt=(r.gauss(0, 0.16), r.gauss(0, 0.10)))
                y += h
    for f in range(6):
        # La levée : une gorge nette, un filet au-dessus.
        p.run(4.0 * f - 0.05, 4.0 * f + 0.05, -0.6, -0.12, 0.02, CONCRETE, tone=-0.03)
        a, b = slit
        y = 4.0 * f
        if f in (1, 2, 4):
            p.box(a, b, y + 0.05, y + 3.95, -1.0, -0.36, 0.0, DARK)
            pane(p, a + 0.22, b - 0.22, y + 0.35, y + 3.65, -0.30, cut=0.62)
            splay(p, a, b, y + 0.06, y + 3.94, -0.30, 0.05, 0.20)
        else:
            planks(p, a, b, y + 0.06, y + 3.94, 0.02, 0.25)
    return p


# ---------------------------------------------------------------- 31 : caissons

def plaques(side, seed):
    """Seize cases de 8 m, quatre caissons chacune : des cadres épais qui descendent en deux gradins ; au fond du béton de
    planches, parfois une lampe, une vitre, une bouche."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-2.0, DARK)
    backs = "plain plain lamp plain glass plain plain vent plain lamp plain plain glass plain plain plain".split()
    for k in range(16):
        x0, y0 = 8.0 * (k % 4), 8.0 * (k // 4)
        for i in range(4):
            a, c = x0 + 4.0 * (i % 2), y0 + 4.0 * (i // 2)
            b, d = a + 4.0, c + 4.0
            t = r.gauss(0, 0.018)
            for w, z, q in ((0.34, 0.0, 0.0), (0.66, -0.55, -0.03), (0.92, -1.10, -0.05)):
                # Un cadre par gradin : deux montants, deux traverses.
                g = 0.006 if w < 0.5 else 0.0
                u = 0.0 if w < 0.5 else 0.30 if w < 0.8 else 0.62
                for o in ((a + g + u, a + w, c + u, d - u), (b - w, b - g - u, c + u, d - u), (a + w - 0.01, b - w + 0.01, c + g + u, c + w), (a + w - 0.01, b - w + 0.01, d - w, d - g - u)):
                    p.box(*o, -2.2, z, 0.03, CONCRETE, tone=t + q + r.gauss(0, 0.012))
            a, b, c, d = a + 0.92, b - 0.92, c + 0.92, d - 0.92
            what = backs[(k * 3 + i * 5) % 16]
            if what == "glass":
                own = r.random()
                for s, e in ((a, 0.5 * (a + b)), (0.5 * (a + b), b)):
                    pane(p, s, e, c, d, -1.42, own)
                continue
            planks(p, a, b, c, d, -1.50, 0.27, k % 2 == 0, t - 0.04, -2.2)
            x, y = 0.5 * (a + b), 0.5 * (c + d)
            if what == "lamp":
                p.soft(x - 0.42, x + 0.42, y - 0.42, y + 0.42, -1.6, -1.36, 0.16, 0.03, STEEL, tone=-0.06)
                p.soft(x - 0.33, x + 0.33, y - 0.33, y + 0.33, -1.6, -1.355, 0.12, 0.0, GLASS)
            elif what == "vent":
                p.frame(x - 0.7, x + 0.7, y - 0.6, y + 0.6, 0.09, -1.7, -1.38, 0.015, STEEL, tone=-0.05)
                p.slats(x - 0.61, x + 0.61, y - 0.51, y + 0.51, -1.40, 0.17, 0.12, STEEL, tone=-0.08)
    return p


# ---------------------------------------------------------------- 32 : banches

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : cinq levées de planches debout, une reprise marquée entre chacune ; ici une rangée
    couchée, un joint creux, une barbacane, une meurtrière."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.50, DARK)
    for k in range(8):
        x0, y0 = 8.0 * (k % 4) + 0.008, 16.0 * (k // 4)
        x1 = x0 + 7.984
        for f in range(5):
            a, b = y0 + 3.2 * f + 0.020, y0 + 3.2 * (f + 1) - 0.020
            t = r.gauss(0, 0.030)
            flat = (k * 2 + f * 3) % 11 == 0
            # Deux banches de quatre mètres côte à côte, jamais tout à fait du même ton.
            for s in (0.0, 3.992):
                u, v = x0 + s + 0.006, x0 + s + 3.986
                z = r.gauss(0, 0.006)
                slot = k in (2, 5) and f in (1, 3) and s > 0
                if slot:
                    # Une meurtrière, évasée dans l'épaisseur.
                    c = u + r.choice((0.9, 2.1))
                    planks(p, u, c, a, b, z, 0.24, True, t), planks(p, c + 1.0, v, a, b, z, 0.24, True, t)
                    p.box(c, c + 1.0, a, a + 0.55, -0.6, z, 0.01, CONCRETE, tone=t), p.box(c, c + 1.0, b - 0.35, b, -0.6, z, 0.01, CONCRETE, tone=t)
                    p.box(c, c + 1.0, a + 0.5, b - 0.3, -0.7, -0.48, 0.0, DARK)
                    pane(p, c + 0.28, c + 0.72, a + 0.83, b - 0.63, -0.42)
                    splay(p, c, c + 1.0, a + 0.55, b - 0.35, -0.42, z, 0.27, t)
                else:
                    planks(p, u, v, a, b, z, 0.24 if not flat else 0.20, not flat, t + r.gauss(0, 0.016))
                    ties(p, u, v, a, b, z, 1.6)
            # La reprise : un bourrelet de laitance.
            p.rail([(b + 0.030, -0.3), (b + 0.030, 0.018), (b - 0.004, 0.024), (b - 0.040, 0.006), (b - 0.040, -0.3)], x0, x1, CONCRETE, tone=0.03)
        if k in (1, 4, 6):
            # Barbacanes : ce qui en coule marque le mur.
            for i in range(3):
                x, y = x0 + 1.3 + 2.7 * i, y0 + r.choice((6.1, 12.5))
                p.box(x - 0.16, x + 0.16, y - 0.12, y + 0.12, -0.3, 0.26, 0.02, CONCRETE, tone=0.02)
                p.box(x - 0.08, x + 0.08, y - 0.02, y + 0.09, -0.3, 0.265, 0.0, DARK, tone=-0.1)
    return p


# ---------------------------------------------------------------- 33 : loges

def bandeaux(side, seed):
    """Trois cases de 8 m sur six étages : deux travées, un voile entre elles, une dalle à chaque étage ; derrière, des
    loges à garde-corps plein, des fenêtres évasées, des baies d'un mur à l'autre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-2.1, DARK)
    floors = [("loge", "loge", "loge"), ("evase", "loge", "evase"), ("loge", "baie", "loge"), ("baie", "loge", "loge"), ("evase", "evase", "loge"), ("loge", "loge", "baie")]
    for f, kinds in enumerate(floors):
        y = 4.0 * f
        # La dalle : son nez, un larmier dessous.
        p.run(y - 0.16, y + 0.18, -2.1, 0.10, 0.025, CONCRETE, tone=0.03)
        p.run(y - 0.26, y - 0.15, -2.1, -0.10, 0.015, CONCRETE, tone=-0.03)
        for k, kind in enumerate(kinds):
            for i in range(2):
                a, b = 8.0 * k + 4.0 * i + 0.22, 8.0 * k + 4.0 * i + 3.78
                c, d = y + 0.17, y + 3.75
                t, own = r.gauss(0, 0.022), r.random()
                if kind == "loge":
                    p.box(a - 0.05, b + 0.05, c, d, -2.1, -1.62, 0.0, CONCRETE, tone=-0.06)
                    s = a + r.choice((0.15, 0.95))
                    pane(p, s, s + 1.30, c + 0.02, d - 0.30, -1.36, own), pane(p, s + 1.30, s + 2.45, c + 0.02, d - 0.30, -1.36, own)
                    # Le garde-corps, coulé d'une pièce, un jour à sa base.
                    out = r.choice((-0.02, 0.05, 0.05, 0.16))
                    planks(p, a - 0.02, b + 0.02, c + 0.14, c + 1.12, out, 0.22, False, t, -0.42)
                    p.box(a - 0.03, b + 0.03, c + 1.10, c + 1.22, -0.46, out + 0.05, 0.02, CONCRETE, tone=t + 0.04)
                    if r.random() < 0.28:
                        p.slats(s + 0.05, s + 2.40, d - 1.30, d - 0.34, -1.24, 0.15, 0.08, STEEL, tone=0.02)
                elif kind == "evase":
                    m = 0.5 * (a + b)
                    for u, v in ((a, m), (m, b)):
                        p.box(u + 0.3, v - 0.3, c + 0.6, d - 0.4, -2.1, -1.0, 0.0, DARK)
                        pane(p, u + 0.42, v - 0.42, c + 0.95, d - 0.52, -0.82, own if r.random() < 0.6 else None)
                        splay(p, u + 0.02, v - 0.02, c + 0.42, d - 0.08, -0.82, 0.02, 0.42, t)
                    planks(p, a - 0.02, b + 0.02, c - 0.01, c + 0.43, -0.03, 0.22, False, t - 0.02)
                else:
                    p.box(a, b, c, d, -2.1, -1.2, 0.0, DARK)
                    for j in range(3):
                        u = a + j * (b - a) / 3
                        pane(p, u, u + (b - a) / 3, c + 0.55, d - 0.10, -0.70, own, 0.74)
                    planks(p, a - 0.02, b + 0.02, c - 0.01, c + 0.56, -0.40, 0.19, False, t - 0.02)
    for i in range(7):
        # Les voiles : ceux du bord des cases à moitié à chacune.
        x = 4.0 * i
        w, z = (0.24, 0.16) if i % 2 == 0 else (0.20, 0.06)
        if i < 6:
            p.run(x - w, x + w, -2.1, z, 0.03, CONCRETE, True, tone=r.gauss(0.01, 0.012))
    return p


# ---------------------------------------------------------------- 34 : toits

def toits(side, seed):
    """Neuf cases de 16 m : une chape en plaques de quatre mètres, ses joints de bitume ; dessus peu de choses, bien
    rangées : des dômes de jour, un caniveau, des plots, une reprise, un chemin de dalles."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.12, DARK)
    kinds = ["bare", "domes", "path", "drain", "bare", "plots", "patch", "domes", "path"]
    for k, kind in enumerate(kinds):
        x0, y0 = 16.0 * (k % 3), 16.0 * (k // 3)
        for j in range(4):
            for i in range(4):
                a, c = x0 + 4.0 * i + 0.022, y0 + 4.0 * j + 0.022
                p.box(a, a + 3.956, c, c + 3.956, -0.4, r.gauss(0, 0.004), 0.012, CONCRETE, tone=r.gauss(0, 0.030), tilt=(r.gauss(0, 0.0022), r.gauss(0, 0.0022)))
        if kind == "domes":
            for i in range(3):
                for j in range(2):
                    x, y = x0 + 4.0 + 4.0 * i, y0 + 6.0 + 4.0 * j
                    p.soft(x - 0.95, x + 0.95, y - 0.95, y + 0.95, -0.1, 0.34, 0.22, 0.05, CONCRETE, tone=0.04)
                    p.soft(x - 0.72, x + 0.72, y - 0.72, y + 0.72, -0.1, 0.42, 0.18, 0.02, STEEL, tone=-0.08)
                    p.soft(x - 0.64, x + 0.64, y - 0.64, y + 0.64, -0.1, 0.425, 0.15, 0.0, GLASS)
        elif kind == "path":
            for i in range(17):
                y = y0 + 1.2 + 0.82 * i
                for x in (5.2, 6.02):
                    p.box(x0 + x, x0 + x + 0.80, y, y + 0.80, -0.1, 0.055 + r.gauss(0, 0.003), 0.01, CONCRETE, tone=0.07 + r.gauss(0, 0.03))
        elif kind == "drain":
            p.box(x0 + 1.0, x0 + 15.0, y0 + 7.75, y0 + 8.25, -0.4, 0.012, 0.004, STEEL, tone=-0.06)
            p.box(x0 + 1.08, x0 + 14.92, y0 + 7.82, y0 + 8.18, -0.4, 0.013, 0.0, DARK, tone=-0.10)
            for i in range(86):
                p.box(x0 + 1.12 + 0.16 * i, x0 + 1.18 + 0.16 * i, y0 + 7.8, y0 + 8.2, -0.1, 0.018, 0.0, STEEL)
            for x in (3.0, 12.6):
                p.box(x0 + x, x0 + x + 1.3, y0 + 10.4, y0 + 11.3, -0.1, 0.55, 0.04, STEEL, tone=0.03)
                p.slats(x0 + x + 0.12, x0 + x + 1.18, y0 + 10.52, y0 + 11.18, 0.58, 0.14, 0.05, STEEL)
        elif kind == "plots":
            for i in range(4):
                for j in range(3):
                    x, y = x0 + 2.0 + 4.0 * i, y0 + 4.0 + 4.0 * j
                    p.box(x - 0.30, x + 0.30, y - 0.30, y + 0.30, -0.1, 0.36, 0.03, CONCRETE, tone=0.05)
            p.pipe([(x0 + 1.4, y0 + 4.0, 0.52), (x0 + 14.6, y0 + 4.0, 0.52)], 0.11, STEEL)
            p.pipe([(x0 + 1.4, y0 + 4.34, 0.48), (x0 + 14.6, y0 + 4.34, 0.48)], 0.07, STEEL, tone=0.06)
        elif kind == "patch":
            for x, y, w, h in ((1.0, 1.2, 5.4, 3.0), (8.6, 6.4, 4.6, 6.8)):
                p.box(x0 + x, x0 + x + w, y0 + y, y0 + y + h, -0.1, 0.016, 0.006, PAINT, tone=-0.09)
                p.frame(x0 + x - 0.12, x0 + x + w + 0.12, y0 + y - 0.12, y0 + y + h + 0.12, 0.24, -0.1, 0.022, 0.006, PAINT, tone=-0.13)
        else:
            x, y = x0 + r.uniform(4, 11), y0 + r.uniform(4, 11)
            p.disc(x, y, 0.42, -0.1, 0.05, 0.02, STEEL, n=24)
            p.disc(x, y, 0.34, -0.1, 0.055, 0.0, DARK, n=20)
    return p


# ---------------------------------------------------------------- 35 : dalles

def dalles(side, seed):
    """Le sol des places : de grandes dalles coulées, brossées, sans deux joints en ligne ; un cadre lissé au bord de
    certaines, des pavés dans d'autres, un trait de laiton, de rares lampes à ras."""
    p = Panel(side, seed)
    r = p.r
    cell, n = 0.8, 30
    slabs = paving(r, n, [(4, 4), (6, 3), (3, 6), (4, 6), (6, 4), (3, 3), (4, 2), (2, 4), (5, 4), (3, 2), (2, 3), (2, 2)])
    p.ground(-0.030, MORTAR)
    p.ground(-0.3, DARK)
    g, lamps = 0.013, 0
    dark = spread(r, slabs, n, 12)
    for k, (cx, cy, w, h) in enumerate(slabs):
        x0, y0, x1, y1 = cx * cell + g, cy * cell + g, (cx + w) * cell - g, (cy + h) * cell - g
        q, t = r.random(), r.gauss(0, 0.032) - (r.uniform(0.09, 0.15) if k in dark else 0.0)
        z, across = r.uniform(-0.002, 0.002), w >= h
        a = dict(tone=t, part=r.random(), turn=float(r.randrange(4)), own=r.random())
        p.box(x0, x1, y0, y1, -0.3, z, 0.012, CONCRETE, tilt=(r.gauss(0, 0.0010), r.gauss(0, 0.0010)), rough=-0.18, **a)
        if min(w, h) >= 3 and q < 0.42:
            # Brossée dans un cadre lissé.
            i, m = 0.16, 0.055
            s0, s1 = (y0 + i, y1 - i) if across else (x0 + i, x1 - i)
            c = s0
            while c < s1 - 0.02:
                if across:
                    p.box(x0 + i, x1 - i, c, c + 0.5 * m, z - 0.02, z + 0.005, 0.002, CONCRETE, rough=-0.05, part=a["part"], tone=t - 0.012)
                else:
                    p.box(c, c + 0.5 * m, y0 + i, y1 - i, z - 0.02, z + 0.005, 0.002, CONCRETE, rough=-0.05, part=a["part"], tone=t - 0.012)
                c += m
        elif min(w, h) >= 3 and q < 0.62:
            # Des pavés de quarante centimètres, dans leur cadre.
            i = 0.17
            m, l = round((x1 - x0 - 2 * i) / 0.40), round((y1 - y0 - 2 * i) / 0.40)
            u, v = (x1 - x0 - 2 * i) / m, (y1 - y0 - 2 * i) / l
            p.box(x0 + i - 0.02, x1 - i + 0.02, y0 + i - 0.02, y1 - i + 0.02, z - 0.05, z + 0.002, 0.0, MORTAR, tone=0.06)
            for s in range(m):
                for e in range(l):
                    p.box(x0 + i + s * u + 0.012, x0 + i + (s + 1) * u - 0.012, y0 + i + e * v + 0.012, y0 + i + (e + 1) * v - 0.012, z - 0.05, z + 0.016 + r.gauss(0, 0.002), 0.010, CONCRETE, tone=t + r.gauss(0.01, 0.030), rough=-0.10)
        elif max(w, h) >= 5 and q < 0.74:
            c = (0.32 * y0 + 0.68 * y1) if across else (0.32 * x0 + 0.68 * x1)
            if across:
                p.box(x0, x1, c - 0.016, c + 0.016, z - 0.05, z + 0.0014, 0.001, STEEL, tone=0.05)
            else:
                p.box(c - 0.016, c + 0.016, y0, y1, z - 0.05, z + 0.0014, 0.001, STEEL, tone=0.05)
        elif lamps < 7 and max(w, h) >= 3 and q > 0.88:
            lamps += 1
            x, y = 0.5 * (x0 + x1), y0 + 0.17
            p.box(x - 0.42, x + 0.42, y - 0.07, y + 0.07, z - 0.1, z + 0.004, 0.003, STEEL, tone=-0.05)
            p.box(x - 0.37, x + 0.37, y - 0.035, y + 0.035, z - 0.1, z + 0.0045, 0.0, GLASS)
    return p


# nom : (couche, côté en mètres, d'où vient le jour, rayons)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "bandeaux": (3, 24.0, UP, 48),
    "toits": (4, 48.0, OUT, 48),
    "dalles": (5, 24.0, OUT, 48),
}
# Les places vieillissent comme les toits : l'eau y reste.
PATINES = {"dalles": "toits"}
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "bandeaux": (8, 4), "toits": (16, 16)}
