"""Les matières du style « verre » : logements serrés aux baies en saillie, murs-rideaux, parements clairs, fenêtres en
bandeau, toits techniques, résilles de losanges. Mêmes noms, mêmes couches et mêmes cases que dessins.py ; la dalle (35) reste
celle de tous."""
import math

from dessins import OUT, UP
from pieces import CONCRETE, DARK, GLASS, PAINT, STEEL, STONE, Panel


# ---------------------------------------------------------------- mots

def climatiseur(p, x, y, z, s=1.0):
    """Un climatiseur sur sa console, sa grille ronde, son tuyau."""
    w, h, d = 0.44 * s, 0.30 * s, 0.32 * s
    t = p.r.uniform(0.0, 0.14)
    p.box(x - w, x + w, y, y + 2 * h, z - 0.05, z + d, 0.03, PAINT, tone=t)
    p.disc(x - 0.10 * s, y + h, 0.25 * s, z, z + d + 0.015, 0.01, DARK, n=20)
    for i in range(2):
        p.disc(x - 0.10 * s, y + h, (0.17 - 0.09 * i) * s, z, z + d + 0.025 + 0.004 * i, 0.0, (STEEL, DARK)[i], n=16)
    p.box(x - w * 1.1, x + w * 1.1, y - 0.06, y, z - 0.05, z + d * 1.1, 0.01, STEEL, tone=-0.05)


def vitre(p, x0, x1, y0, y1, z, n, own=None, store=None, bord=0.05, clair=0.04):
    """Un châssis clair, n vantaux, la même pièce derrière ; store : jusqu'où il est descendu."""
    r = p.r
    own = r.random() if own is None else own
    p.box(x0, x1, y0, y1, -1.4, z - 0.09, 0.0, DARK)
    p.frame(x0, x1, y0, y1, bord, z - 0.2, z, 0.008, STEEL, tone=clair)
    w = (x1 - x0 - 2 * bord) / n
    for i in range(n):
        a = x0 + bord + i * w
        p.box(a + (0.02 if i else 0), a + w - (0.02 if i < n - 1 else 0), y0 + bord, y1 - bord, -0.5, z - 0.05, 0.0, GLASS, own=own)
        if i:
            p.box(a - 0.025, a + 0.025, y0 + bord, y1 - bord, z - 0.2, z - 0.01, 0.006, STEEL, tone=clair)
    if store:
        # (Tiré derrière la vitre : on ne voit plus qu'un drap clair.)
        a, b = x0 + bord, x1 - bord
        if store > 0.95 and n > 1:
            b = a + w * r.randint(1, n - 1)
        p.box(a + 0.01, b - 0.01, y1 - bord - store * (y1 - y0 - 2 * bord), y1 - bord, z - 0.2, z - 0.046, 0.0, PAINT, tone=r.uniform(-0.04, 0.16), own=own, rough=-0.2)


def descente(p, x, z, q=0.06, tone=0.0):
    """Un tuyau d'un bord à l'autre, ses colliers à chaque étage."""
    p.pipe([(x, 0, z), (x, p.side, z)], q, PAINT, caps=False, tone=tone, n=10)
    for i in range(round(p.side / 4)):
        p.pipe([(x, 4 * i + 1.9, z), (x, 4 * i + 1.98, z)], q * 1.3, STEEL, n=10)


# ---------------------------------------------------------------- 30 : les logements

def piliers(side, seed):
    """Trois cases de 8 m, six étages : des baies en saillie, un retrait où descendent les tuyaux, un climatiseur
    à chaque pièce, du linge ; un voile étroit d'une case à l'autre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.4, DARK)
    # (baies, retrait, petites fenêtres) : d'où à où, dans chaque case.
    plans = [((0.55, 2.75), (3.25, 4.75), (5.20, 7.45)), ((0.50, 3.10), (6.10, 7.50), (3.60, 5.70)), ((4.80, 7.50), (0.50, 1.75), (2.25, 4.35))]
    for k, (baie, creux, petite) in enumerate(plans):
        x = 8.0 * k
        # Le mur de part et d'autre du retrait, d'un seul jet.
        for a, b in ((0.0, creux[0]), (creux[1], 8.0)):
            if b - a > 0.6:
                p.run(x + a + 0.22, x + b - 0.02 if b < 8 else x + 7.78, -1.4, -0.06, 0.02, CONCRETE, True, tone=0.02)
        p.run(x - 0.22, x + 0.22, -1.4, 0.16, 0.03, CONCRETE, True, tone=0.05)
        p.run(x + creux[0] - 0.05, x + creux[1] + 0.05, -1.5, -0.95, 0.0, CONCRETE, True, tone=-0.10)
        for i, q in enumerate((0.055, 0.075, 0.05)):
            descente(p, x + lerp(creux[0], creux[1], 0.16 + 0.15 * i), -0.80, q, r.gauss(0.02, 0.05))
        for f in range(6):
            y = 4.0 * f
            t = r.gauss(0, 0.02)
            # La baie : une boîte de verre, sa dalle dessus et dessous.
            a, b = x + baie[0], x + baie[1]
            p.box(a - 0.10, b + 0.10, y + 0.62, y + 0.82, -0.3, 0.52, 0.02, CONCRETE, tone=0.06 + t)
            p.box(a - 0.10, b + 0.10, y + 3.02, y + 3.18, -0.3, 0.52, 0.02, CONCRETE, tone=0.06 + t)
            for u in (a, b - 0.12):
                p.box(u, u + 0.12, y + 0.82, y + 3.02, -0.3, 0.42, 0.01, CONCRETE, tone=0.03)
            vitre(p, a + 0.12, b - 0.12, y + 0.82, y + 3.02, 0.40, 3 if b - a > 2.4 else 2, None, r.choice((None, None, 0.3, 0.55, 1.0)))
            p.box(a, b, y + 3.2, y + 3.86, -0.3, 0.02, 0.01, PAINT, tone=(-0.10, 0.07, -0.04)[k] + t)
            # Les petites pièces : une fenêtre, un climatiseur dessous, une grille parfois.
            a, b = x + petite[0], x + petite[1]
            m = a + (b - a) * 0.56
            vitre(p, a + 0.05, m, y + 1.35, y + 2.95, 0.02, 2, None, r.choice((None, None, 0.4, 1.0)))
            vitre(p, m + 0.28, b - 0.02, y + 1.75, y + 2.95, 0.02, 1, None, r.choice((None, 0.5)))
            p.box(a - 0.05, b + 0.05, y + 3.06, y + 3.14, -0.2, 0.30, 0.01, CONCRETE, tone=0.05)
            if r.random() < 0.78:
                climatiseur(p, a + 0.62 + r.uniform(-0.05, 0.1), y + 0.52, 0.0, r.uniform(0.9, 1.1))
            if r.random() < 0.5:
                climatiseur(p, b - 0.45, y + 0.80, 0.0, 0.85)
            if r.random() < 0.34:
                # Une cage de fer devant la fenêtre.
                for i in range(7):
                    u = a + 0.05 + (m - a - 0.05) * i / 6
                    p.box(u - 0.015, u + 0.015, y + 1.25, y + 3.02, 0.0, 0.34, 0.0, STEEL)
                for v in (1.25, 1.9, 2.5, 3.0):
                    p.box(a + 0.03, m + 0.02, y + v - 0.015, y + v + 0.015, 0.30, 0.36, 0.0, STEEL)
            elif r.random() < 0.4:
                # Du linge sur deux perches.
                u = a + 0.1
                while u < b - 0.5:
                    w = r.uniform(0.22, 0.5)
                    p.box(u, u + w, y + 0.95 - r.uniform(0.0, 0.5), y + 1.28, 0.42, 0.46, 0.01, PAINT, tone=r.uniform(-0.18, 0.26), rough=0.25)
                    u += w + r.uniform(0.03, 0.25)
                p.box(a, b, y + 1.28, y + 1.31, 0.40, 0.48, 0.0, STEEL)
            # Au fond du retrait, les cuisines.
            a, b = x + creux[0] + 0.66 * (creux[1] - creux[0]), x + creux[1]
            vitre(p, a, b - 0.06, y + 1.5, y + 2.7, -0.86, 1, None, None)
            p.box(x + creux[0], x + creux[1], y - 0.06, y + 0.10, -1.4, -0.30, 0.01, CONCRETE, tone=-0.04)
        p.run(x + creux[0] - 0.12, x + creux[0], -1.4, -0.02, 0.01, CONCRETE, True, tone=0.03)
        p.run(x + creux[1], x + creux[1] + 0.12, -1.4, -0.02, 0.01, CONCRETE, True, tone=0.03)
    for f in range(6):
        p.run(4.0 * f - 0.04, 4.0 * f + 0.05, -0.2, 0.0, 0.01, CONCRETE, tone=-0.06)
    return p


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- 31 : le mur-rideau

def plaques(side, seed):
    """Seize cases de 8 m : six panneaux à l'étage, une allège émaillée, la même maille partout ; ce qui change : des
    stores, des ailettes, un étage de grilles, un vantail ouvert."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.5, DARK)
    pas = 8.0 / 6
    genres = ["nu", "nu", "ailettes", "nu", "stores", "nu", "nu", "ailettes", "nu", "stores", "nu", "nu", "grilles", "nu", "ailettes", "nu"]
    for k, genre in enumerate(genres):
        x0, y0 = 8.0 * (k % 4), 8.0 * (k // 4)
        for f in range(2):
            y, rooms, left, own = y0 + 4.0 * f, 0, 0, 0.0
            for i in range(6):
                a, b = x0 + i * pas + 0.035, x0 + (i + 1) * pas - 0.035
                if left == 0:
                    own, left = r.random(), r.choice((1, 2, 2, 3, 3))
                left -= 1
                t = r.gauss(0, 0.012)
                # L'allège : un verre émaillé, sombre, devant la dalle.
                p.box(a, b, y + 0.03, y + 0.72, -0.4, -0.055, 0.004, PAINT, tone=-0.24 + t, rough=-0.42)
                if genre == "grilles" and f == 0:
                    p.slats(a, b, y + 0.80, y + 3.97, -0.03, 0.20, 0.16, STEEL, tone=-0.02)
                    continue
                p.box(a, b, y + 0.78, y + 3.97, -0.4, -0.060, 0.0, GLASS, own=own)
                q = r.random()
                if genre == "stores" and q < 0.55 or q < 0.07:
                    h = r.choice((0.5, 0.9, 1.4, 2.3))
                    p.box(a, b, y + 3.97 - h, y + 3.97, -0.4, -0.057, 0.0, PAINT, tone=r.choice((0.02, 0.10, 0.10, -0.08)), rough=-0.35, own=own)
                elif q > 0.985:
                    p.box(a + 0.02, b - 0.02, y + 0.85, y + 1.75, -0.1, 0.10, 0.01, STEEL, tone=0.05)
                    p.box(a + 0.07, b - 0.07, y + 0.90, y + 1.70, -0.1, 0.106, 0.0, GLASS, own=own)
            if genre == "ailettes":
                for i in range(6):
                    u = x0 + (i + 0.5) * pas
                    p.box(u - 0.03, u + 0.03, y + 0.05, y + 3.95, -0.2, 0.34, 0.01, STEEL, tone=0.12)
    n = round(side / pas)
    for i in range(n):
        gros = i % 6 == 0
        w, z = (0.050, 0.10) if gros else (0.032, 0.055)
        p.run(i * pas - w, i * pas + w, -0.4, z, 0.01, STEEL, True, tone=0.10)
    for f in range(8):
        p.run(4.0 * f - 0.045, 4.0 * f + 0.045, -0.4, 0.04, 0.01, STEEL, tone=0.08)
        p.run(4.0 * f + 0.72, 4.0 * f + 0.78, -0.4, 0.0, 0.008, STEEL, tone=0.06)
    return p


# ---------------------------------------------------------------- 32 : le parement clair

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : de grandes plaques claires à joints ouverts, des fenêtres percées en retrait, leur cadre de
    métal ; d'une case à l'autre leur rythme change."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.9, DARK)
    # Où sont les fenêtres : (de, à) à chaque étage, en mètres dans la case.
    rythmes = [[(0.8, 2.6), (3.3, 4.7), (5.4, 7.2)], [(1.0, 3.4), (4.6, 7.0)], [(0.7, 1.7), (2.55, 3.55), (4.45, 5.45), (6.3, 7.3)], [(0.8, 3.0), (3.9, 4.9), (5.8, 7.2)]]
    for k in range(8):
        x0, y0, ry = 8.0 * (k % 4), 16.0 * (k // 4), rythmes[(k + k // 4) % 4]
        for f in range(4):
            y = y0 + 4.0 * f
            decale = 0.0 if k % 3 else (0.25 if f % 2 else 0.0)
            trous = [(a + decale, b + decale) for a, b in ry]
            lo, hi = y + 0.92, y + 3.20
            # Les plaques : deux lits sous les fenêtres, un dessus, des trumeaux entre elles.
            bords = [0.0] + [v for t in trous for v in t] + [8.0]
            for (c, d), lits in (((y, lo), 1), ((hi, y + 4.0), 1)):
                u = 0.0
                m = r.choice((3, 4))
                for i in range(m):
                    a, b = 8.0 * i / m, 8.0 * (i + 1) / m
                    p.box(x0 + a + 0.010, x0 + b - 0.010, c + 0.010, d - 0.010, -1.0, r.uniform(-0.006, 0.006), 0.012, STONE, tone=r.gauss(0.02, 0.030), rough=-0.18)
            for i in range(0, len(bords), 2):
                a, b = bords[i], bords[i + 1]
                p.box(x0 + a + 0.010, x0 + b - 0.010, lo + 0.010, hi - 0.010, -1.0, r.uniform(-0.006, 0.006), 0.012, STONE, tone=r.gauss(0.02, 0.030), rough=-0.18)
            for a, b in trous:
                a, b = x0 + a, x0 + b
                p.box(a, b, lo, hi, -1.0, -0.42, 0.0, DARK)
                # Le cadre, qui sort un peu du mur sur trois côtés.
                p.frame(a, b, lo, hi, 0.07, -0.5, 0.06, 0.01, STEEL, tone=-0.06 if k % 2 else 0.12)
                vitre(p, a + 0.07, b - 0.07, lo + 0.07, hi - 0.07, -0.24, 2 if b - a > 1.3 else 1, None, r.choice((None, None, None, 0.35, 0.6, 1.0)), 0.045, -0.04)
                if r.random() < 0.30:
                    # Un garde-corps de verre, une main courante.
                    p.box(a + 0.03, b - 0.03, lo + 0.86, lo + 0.91, -0.1, 0.10, 0.01, STEEL, tone=0.08)
                    m = max(round((b - a) / 0.14), 1)
                    for i in range(m):
                        u = a + 0.05 + (b - a - 0.10) * (i + 0.5) / m
                        p.box(u - 0.01, u + 0.01, lo + 0.05, lo + 0.86, 0.02, 0.05, 0.0, STEEL)
                elif r.random() < 0.16:
                    climatiseur(p, 0.5 * (a + b), y + 0.22, 0.0, 0.95)
    for f in range(8):
        p.run(4.0 * f - 0.03, 4.0 * f + 0.03, -0.9, -0.05, 0.0, DARK)
    return p


# ---------------------------------------------------------------- 33 : les bandeaux

def bandeaux(side, seed):
    """Six étages, chacun son bandeau : un nez de tôle, le verre d'un bout à l'autre, une visière ou des ailettes."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.9, DARK)
    for f in range(6):
        y, genre = 4.0 * f, ("visiere", "ailettes", "nu", "visiere", "lames", "ailettes")[f]
        bas, haut = y + (0.95, 0.80, 1.15, 0.80, 1.0, 0.95)[f], y + 3.45
        # L'allège, en cassettes ; le linteau.
        p.run(y - 0.02, y + 0.03, -0.9, -0.03, 0.0, DARK)
        for i in range(10):
            a, b = 2.4 * i, 2.4 * (i + 1)
            t = 0.05 + r.gauss(0, 0.012)
            p.box(a + 0.008, b - 0.008, y + 0.03, bas - 0.10, -0.9, 0.0, 0.012, PAINT, tone=t, rough=-0.15, tilt=(r.gauss(0, 0.0012), 0))
            p.box(a + 0.008, b - 0.008, haut + 0.05, y + 3.98, -0.9, -0.02, 0.012, PAINT, tone=t, rough=-0.15)
        p.rail([(bas - 0.12, -0.9), (bas - 0.12, 0.05), (bas - 0.08, 0.08), (bas - 0.01, 0.06), (bas, -0.9)][::-1], 0, side, STEEL, caps=False, tone=0.08)
        p.run(haut, haut + 0.05, -0.9, 0.02, 0.01, STEEL, tone=0.05)
        left, own = 0, 0.0
        for i in range(15):
            a, b = 1.6 * i, 1.6 * (i + 1)
            if left == 0:
                own, left = r.random(), r.choice((1, 2, 2, 3))
            left -= 1
            p.box(a + 0.03, b - 0.03, bas, haut, -0.9, -0.22, 0.0, GLASS, own=own)
            p.box(a - 0.03, a + 0.03, bas, haut, -0.9, -0.16, 0.008, STEEL, tone=0.04)
            if r.random() < 0.24:
                p.box(a + 0.03, b - 0.03, haut - r.choice((0.4, 0.8, 1.5)), haut, -0.9, -0.217, 0.0, PAINT, tone=r.uniform(0.0, 0.14), rough=-0.25, own=own)
        if genre == "visiere":
            p.rail([(haut - 0.10, -0.2), (haut - 0.10, 0.62), (haut - 0.02, 0.62), (haut + 0.05, -0.2)][::-1], 0, side, PAINT, caps=False, tone=0.10)
        elif genre == "lames":
            for i in range(3):
                c = haut - 0.25 - 0.32 * i
                p.rail([(c, 0.05), (c - 0.05, 0.36), (c - 0.02, 0.37), (c + 0.03, 0.05)][::-1], 0, side, STEEL, caps=False, tone=0.10)
            for i in range(10):
                p.box(2.4 * i - 0.03, 2.4 * i + 0.03, haut - 0.95, haut, -0.3, 0.12, 0.0, STEEL)
        elif genre == "ailettes":
            for i in range(30):
                u = 0.8 * i + 0.4
                p.box(u - 0.03, u + 0.03, bas - 0.05, haut + 0.05, -0.25, 0.24, 0.01, STEEL, tone=0.12)
    return p


# ---------------------------------------------------------------- 34 : toits

def toits(side, seed):
    """Neuf cases de 16 m : dalles sur plots, étanchéité en lés, chemins, gaines basses, trappes, lignes peintes ; le reste y
    est bâti."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.25, DARK)
    genres = ["dalles", "les", "dalles", "gravier", "les", "dalles", "les", "bois", "dalles"]
    for k, genre in enumerate(genres):
        x0, y0 = 16.0 * (k % 3) + 0.01, 16.0 * (k // 3) + 0.01
        x1, y1 = x0 + 15.98, y0 + 15.98
        if genre == "dalles":
            m = r.choice((16, 20))
            w = 15.98 / m
            for i in range(m):
                for j in range(m):
                    t = r.gauss(0.05, 0.022) - (0.07 if r.random() < 0.05 else 0.0)
                    p.box(x0 + i * w + 0.012, x0 + (i + 1) * w - 0.012, y0 + j * w + 0.012, y0 + (j + 1) * w - 0.012, -0.3, r.uniform(-0.003, 0.003), 0.008, CONCRETE, tone=t)
        elif genre == "bois":
            for i in range(64):
                c = y0 + 0.25 * i
                p.box(x0, x1, c + 0.008, c + 0.242, -0.3, r.uniform(-0.002, 0.002), 0.006, PAINT, tone=r.gauss(-0.12, 0.03), rough=0.2)
        else:
            n = 12 if genre == "les" else 4
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                p.box(a, b, y0, y1, -0.3, 0.0, 0.002, CONCRETE, tone=(0.10 if genre == "les" else -0.06) + r.gauss(0, 0.02))
                if genre == "les":
                    p.box(a - 0.04 if i else a, a + 0.05, y0, y1, -0.1, 0.018, 0.008, CONCRETE, tone=0.13)
            if genre == "gravier":
                for _ in range(900):
                    x, y, q = r.uniform(x0 + 0.2, x1 - 0.2), r.uniform(y0 + 0.2, y1 - 0.2), r.uniform(0.05, 0.12)
                    p.disc(x, y, q, -0.1, r.uniform(0.01, 0.04), 0.02, STONE, n=6, tone=r.gauss(-0.02, 0.08))
            # Le chemin de ceux qui l'entretiennent.
            c = r.uniform(y0 + 3, y1 - 4)
            for i in range(20):
                p.box(x0 + 0.8 * i + 0.03, x0 + 0.8 * i + 0.77, c, c + 0.8, -0.1, 0.05, 0.01, CONCRETE, tone=0.02 + r.gauss(0, 0.02))
        for _ in range(r.choice((1, 2)) if genre != "bois" else 0):
            # Une gaine basse sur ses plots.
            y, q, z = r.uniform(y0 + 1, y1 - 1), r.uniform(0.18, 0.40), r.uniform(0.35, 0.55)
            a, b = x0 + r.uniform(0.3, 6), x1 - r.uniform(0.3, 6)
            p.box(a, b, y - q, y + q, -0.1, z, 0.03, STEEL, tone=0.12)
            for i in range(int((b - a) / 1.5)):
                p.box(a + 1.5 * i + 0.7, a + 1.5 * i + 0.78, y - q - 0.04, y + q + 0.04, -0.1, z + 0.04, 0.01, STEEL, tone=0.06)
        for _ in range(r.choice((1, 2))):
            y = r.uniform(y0 + 1, y1 - 1)
            for i in range(r.choice((2, 3))):
                p.pipe([(x0 + 0.4, y + 0.16 * i, 0.12), (x1 - 0.4, y + 0.16 * i, 0.12)], 0.05, PAINT, n=8, tone=r.gauss(0.05, 0.06))
        for _ in range(r.choice((1, 2, 3))):
            x, y, s = r.uniform(x0 + 1.4, x1 - 1.4), r.uniform(y0 + 1.4, y1 - 1.4), r.uniform(0.45, 0.8)
            z = r.uniform(0.25, 0.7)
            p.box(x - s, x + s, y - s, y + s, -0.1, z, 0.03, PAINT, tone=r.gauss(0.08, 0.05))
            if r.random() < 0.6:
                p.disc(x, y, s * 0.8, 0, z + 0.05, 0.02, STEEL, n=24)
                for i in range(3):
                    p.disc(x, y, s * (0.7 - 0.2 * i), 0, z + 0.055 + 0.004 * i, 0.0, (DARK, STEEL, DARK)[i], n=20)
        for _ in range(2):
            x, y = r.uniform(x0 + 0.6, x1 - 0.6), r.uniform(y0 + 0.6, y1 - 0.6)
            p.disc(x, y, 0.17, -0.1, 0.012, 0.004, STEEL, n=20)
            p.disc(x, y, 0.12, -0.1, 0.014, 0.0, DARK, n=16)
        if k in (2, 4):
            # Une rangée de lanterneaux au ras du toit.
            x, y = r.uniform(x0 + 1, x1 - 7), r.uniform(y0 + 1, y1 - 3)
            for i in range(4):
                p.box(x + 1.5 * i, x + 1.5 * i + 1.3, y, y + 1.3, -0.1, 0.22, 0.02, STEEL, tone=0.1)
                p.box(x + 1.5 * i + 0.1, x + 1.5 * i + 1.2, y + 0.1, y + 1.2, -0.1, 0.224, 0.0, GLASS)
        if k in (0, 5):
            # Un cadre peint, à demi effacé.
            a, b, c, d = x0 + r.uniform(1, 3), x1 - r.uniform(1, 3), y0 + r.uniform(1, 3), y1 - r.uniform(1, 3)
            p.frame(a, b, c, d, 0.16, -0.1, 0.007, 0.0, PAINT, tone=0.32)
    return p


# ---------------------------------------------------------------- 36 : la résille

def coque(side, seed):
    """Seize cases de 10 m : de grandes croix blanches d'un coin à l'autre, entre elles des triangles de verre, chacun un
    peu tourné. Tout est le même vu dans un miroir : les cases se touchent dans n'importe quel ordre."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.8, DARK)

    def barre(a, b, w, z, tone):
        l = math.dist(a, b)
        nx, ny = -(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w
        ux, uy = (b[0] - a[0]) / l * w, (b[1] - a[1]) / l * w
        p.prism([(a[0] - nx - ux, a[1] - ny - uy), (b[0] - nx + ux, b[1] - ny + uy), (b[0] + nx + ux, b[1] + ny + uy), (a[0] + nx - ux, a[1] + ny - uy)], -0.8, z, 0.03, PAINT, tone=tone, part=0.5)

    e = 0.05
    for k in range(16):
        x0, y0 = 10.0 * (k % 4), 10.0 * (k // 4)
        # Quatre carrés de 5 m, chacun coupé en quatre triangles par ses diagonales.
        for i in range(2):
            for j in range(2):
                a, c = x0 + 5.0 * i, y0 + 5.0 * j
                coins, m = [(a, c), (a + 5, c), (a + 5, c + 5), (a, c + 5)], (a + 2.5, c + 2.5)
                for q in range(4):
                    t = [coins[q], coins[(q + 1) % 4], m]
                    g = (sum(v[0] for v in t) / 3, sum(v[1] for v in t) / 3)
                    t = [(g[0] + (v[0] - g[0]) * 0.955, g[1] + (v[1] - g[1]) * 0.955) for v in t]
                    if r.random() < 0.07:
                        p.prism(t, -0.7, -0.10, 0.004, PAINT, tilt=(r.gauss(0, 0.02), r.gauss(0, 0.02)), tone=r.uniform(-0.06, 0.10), rough=-0.3)
                    else:
                        p.prism(t, -0.7, -0.12, 0.0, GLASS, tilt=(r.gauss(0, 0.02), r.gauss(0, 0.02)))
    # Les barres fines, puis les grandes croix.
    n = round(side / 5)
    for i in range(n):
        p.run(5.0 * i - e, 5.0 * i + e, -0.8, -0.02, 0.01, STEEL, True, tone=0.10)
        p.run(5.0 * i - e, 5.0 * i + e, -0.8, -0.018, 0.01, STEEL, tone=0.10)
    for i in range(n):
        for j in range(n):
            a, c = 5.0 * i, 5.0 * j
            if (i + j) % 2 == 0:
                barre((a, c), (a + 5, c + 5), 0.20, 0.20, 0.24)
                barre((a + 5, c), (a, c + 5), e, 0.0, 0.10)
            else:
                barre((a + 5, c), (a, c + 5), 0.20, 0.20, 0.24)
                barre((a, c), (a + 5, c + 5), e, 0.0, 0.10)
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
# (Un mur de verre vieillit comme un bandeau.)
PATINES = {"plaques": "bandeaux"}
