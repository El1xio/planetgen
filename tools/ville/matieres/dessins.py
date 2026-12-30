"""Les panneaux des matières, un dessin par fonction : côté en mètres, graine -> Panel.
Presque tous sont faits de cases (CASES) que le programme mêle et retourne sur les murs : ce qui passe d'une case
à l'autre doit y être à la même place dans toutes, le reste ne quitte pas sa case."""
import math

from pieces import BRONZE, CONCRETE, DARK, GLASS, MORTAR, NEON, PAINT, STEEL, STONE, Panel


def parts(r, long, least, most, step=0.1):
    """`long` cut into unequal lengths."""
    out, left = [], long
    while left > most:
        a = round(r.uniform(least, min(most, left - least)) / step) * step
        out.append(a)
        left -= a
    out.append(left)
    r.shuffle(out)
    return out


def ring(r, long, least, most, step=0.1):
    """The same round the tile: (from, to) pairs begun anywhere."""
    at = round(r.uniform(0, long) / step) * step
    out = []
    for a in parts(r, long, least, most, step):
        out.append((at, at + a))
        at += a
    # (Each begins inside the tile.)
    return [(a - long * math.floor(a / long), b - long * math.floor(a / long)) for a, b in out]


# ---------------------------------------------------------------- 35: a square

def paving(r, n, sizes):
    """Fills a torus of n x n cells with slabs of these sizes: no joint crosses it all."""
    for _ in range(4000):
        own = [[None] * n for _ in range(n)]
        out = []

        def lay(x, y, w, h):
            cells = [((x + i) % n, (y + j) % n) for i in range(w) for j in range(h)]
            if w > n or h > n or any(own[b][a] is not None for a, b in cells):
                return False
            for a, b in cells:
                own[b][a] = len(out)
            out.append((x, y, w, h))
            return True

        # A first row that weaves about the edge, then whatever fits, lowest cell first.
        x, bad = r.randrange(n), 0
        end = x + n
        while x < end:
            w, h = r.choice([s for s in sizes if s[0] == end - x or s[0] <= end - x - 2] or [(end - x, 2)])
            lay(x, -r.randrange(1, h) if h > 1 else 0, w, h)
            x += w
        for y in range(n):
            for x in range(n):
                if own[y][x] is not None:
                    continue
                # (From the left end of the gap: the row wraps.)
                free = 1
                while free < 8 and own[y][(x + free) % n] is None:
                    free += 1
                tries = [s for s in sizes if s[0] <= free and free - s[0] != 1]
                r.shuffle(tries)
                if not any(lay(x, y, *s) for s in tries):
                    if not any(lay(x, y, *s) for s in ((2, 1), (1, 2), (1, 1))):
                        return out
                    bad += 1
        if bad <= 7 and all(c is not None for row in own for c in row):
            return out
    raise SystemExit("no paving found")


def spread(r, slabs, n, many):
    """Slabs far from one another: the eye finds no cluster to come back to."""
    at = [(x + 0.5 * w, y + 0.5 * h) for x, y, w, h in slabs]
    far = lambda a, b: math.hypot(*[(s - t + n / 2) % n - n / 2 for s, t in zip(a, b)])
    out = [r.randrange(len(slabs))]
    while len(out) < many:
        out.append(max(range(len(slabs)), key=lambda i: min(far(at[i], at[j]) for j in out) + r.uniform(0, 2.5)))
    return set(out)


def dalles(side, seed):
    p = Panel(side, seed)
    r = p.r
    cell, n = 0.8, 30
    slabs = paving(r, n, [(2, 3), (3, 2), (3, 3), (3, 4), (4, 3), (2, 4), (4, 2), (4, 4), (5, 3), (3, 5), (2, 2)])
    p.ground(-0.022, MORTAR)
    p.ground(-0.3, DARK)
    g = 0.010
    drains = lamps = covers = 0
    order = list(range(len(slabs)))
    r.shuffle(order)
    dark = spread(r, slabs, n, 14)
    for k in order:
        cx, cy, w, h = slabs[k]
        x0, y0, x1, y1 = cx * cell, cy * cell, (cx + w) * cell, (cy + h) * cell
        big = min(w, h) >= 3
        part, turn = r.random(), float(r.randrange(4))
        # Honed, polished, or left rough; one in nine of a darker bed, a few replaced since.
        q = r.random()
        rough = -0.44 if q < 0.55 else -0.54 if q < 0.82 else -0.30
        tone = r.gauss(0.0, 0.034)
        if k in dark:
            tone -= r.uniform(0.10, 0.17)
        elif r.random() < 0.07:
            tone += 0.08
        a = dict(rough=rough, tone=tone, part=part, turn=turn, own=r.random())
        z, tilt = r.uniform(-0.002, 0.002), (r.gauss(0, 0.0012), r.gauss(0, 0.0012))
        # A slot drain along one side of a few.
        if drains < 3 and w >= 4:
            drains += 1
            p.box(x0 + g, x1 - g, y0 + g, y0 + 0.13, -0.3, -0.016, 0, DARK, tone=-0.1)
            m = round((x1 - x0) / 0.075)
            for i in range(m):
                c = x0 + (i + 0.5) * (x1 - x0) / m
                p.box(c - 0.018, c + 0.018, y0 + 0.02, y0 + 0.125, -0.10, -0.004, 0.006, BRONZE, part=part)
            p.box(x0 + g, x1 - g, y0 + 0.008, y0 + 0.026, -0.10, 0.0, 0.004, BRONZE, part=part)
            p.box(x0 + g, x1 - g, y0 + 0.118, y0 + 0.136, -0.10, 0.0, 0.004, BRONZE, part=part)
            y0 += 0.13
        p.box(x0 + g, x1 - g, y0 + g, y1 - g, -0.3, z, 0.011, STONE, tilt=tilt, **a)
        top = z + 0.0006 + 0.5 * (abs(tilt[0]) * (x1 - x0) + abs(tilt[1]) * (y1 - y0))
        u = r.random()
        if big and u < 0.20:
            # A thread of bronze, set in from the edge.
            i = 0.24
            p.frame(x0 + i, x1 - i, y0 + i, y1 - i, 0.030, z - 0.05, top, 0.001, BRONZE)
        elif big and u < 0.28:
            # Two threads that cross only one way.
            for t in (0.30, 0.36) if w > h else (0.64, 0.70):
                if w > h:
                    c = x0 + t * (x1 - x0)
                    p.box(c - 0.014, c + 0.014, y0 + g, y1 - g, z - 0.05, top, 0.001, BRONZE)
                else:
                    c = y0 + t * (y1 - y0)
                    p.box(x0 + g, x1 - g, c - 0.014, c + 0.014, z - 0.05, top, 0.001, BRONZE)
        elif lamps < 10 and u < 0.45 and max(w, h) >= 3:
            # A low light let in flush by the joint.
            lamps += 1
            own, m = r.random(), 0.5 * (x0 + x1)
            if w >= h:
                b = (m - 0.40, m + 0.40, y1 - 0.20, y1 - 0.09)
            else:
                m = 0.5 * (y0 + y1)
                b = (x1 - 0.20, x1 - 0.09, m - 0.40, m + 0.40)
            p.box(b[0] - 0.03, b[1] + 0.03, b[2] - 0.03, b[3] + 0.03, z - 0.05, top, 0.002, BRONZE)
            p.box(*b, z - 0.05, top + 0.0008, 0.001, GLASS, own=own)
        elif big and u > 0.94 and covers < 2:
            covers += 1
            # A cover, for whoever looks after the pipes below.
            x, y = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            p.disc(x, y, 0.36, z - 0.05, top, 0.002, BRONZE, n=40)
            p.disc(x, y, 0.33, z - 0.05, top + 0.0004, 0.001, DARK, n=40)
            p.disc(x, y, 0.318, z - 0.05, top + 0.004, 0.004, STONE, n=40, tone=-0.05, rough=-0.35)
            for i in range(12):
                t = math.pi * i / 6
                p.disc(x + 0.22 * math.cos(t), y + 0.22 * math.sin(t), 0.026, z - 0.05, top + 0.0046, 0.001, DARK, n=8)
    # Small dark squares where four joints nearly meet, now and then.
    for (cx, cy, w, h) in slabs:
        if r.random() < 0.20:
            x, y, d = cx * cell, cy * cell, 0.135
            p.prism([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], -0.05, 0.0024, 0.004, BRONZE, own=0.5)
            d = 0.108
            p.prism([(x, y - d), (x + d, y), (x, y + d), (x - d, y)], -0.05, 0.0030, 0.001, STONE, tone=-0.22, rough=-0.50, own=0.5)
    return p


# ---------------------------------------------------------------- 30: piers and slits

def pier(p, x0, x1, z, leaves=()):
    """Stone, block upon block: a core, and leaves laid on its face as (from, to, how far out), each block
    slid a little. A joint at every storey, others where they fell."""
    r, side = p.r, p.side
    for a, b, out in [(x0, x1, z)] + [(x0 + a, x0 + b, z + o) for a, b, o in leaves]:
        y = 0.0
        tone = 0.0
        while y < side - 0.1:
            tall = r.choice(([4.0], [4.0], [1.6, 2.4], [2.8, 1.2], [2.0, 2.0]))
            for h in tall:
                slid = r.choice((0.0, 0.0, 0.03, 0.06)) if (a, b) != (x0, x1) else 0.0
                if len(tall) > 1 or r.random() < 0.6:
                    tone = r.gauss(0, 0.040) + (0.09 if r.random() < 0.06 else 0.0)
                p.box(a, b, y + 0.011, y + h - 0.011, -2.2, out + slid, 0.028, STONE, tone=tone, turn=float(r.randrange(4)), tilt=(0.0, r.uniform(-0.003, 0.003)))
                y += h
        p.run(a + 0.03, b - 0.03, -2.2, out - 0.035, 0.0, MORTAR, True)


def opening(p, x0, x1, y0, y1, z, rooms):
    """A slit: bronze frame, glass well back, thin rails; one number for each room behind."""
    r = p.r
    w = 0.045
    p.box(x0, x1, y0, y1, -2.2, z - 0.22, 0.0, DARK)
    p.frame(x0, x1, y0, y1, w, -2.2, z, 0.014, BRONZE, tone=-0.05)
    n = max(round((y1 - y0) / 4.0), 1)
    for i in range(n):
        a, b = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
        if r.random() < 0.09:
            p.slats(x0 + w, x1 - w, a + w, b - w, z - 0.03, 0.17, 0.12, BRONZE, tone=-0.08)
            continue
        own = rooms(i)
        cut = a + r.choice((0.62, 0.62, 0.70)) * (b - a)
        for lo, hi in ((a, cut), (cut, b)):
            p.box(x0 + w, x1 - w, lo, hi, -2.2, z - 0.10, 0.0, GLASS, own=own)
        p.box(x0 + w, x1 - w, cut - 0.018, cut + 0.018, -2.2, z - 0.045, 0.008, BRONZE, tone=-0.05)
        if i:
            p.box(x0 + w, x1 - w, a - 0.04, a + 0.04, -2.2, z - 0.01, 0.012, BRONZE)


def apron(p, x0, x1, y0, y1, z, way):
    """The panel under a slit."""
    p.box(x0, x1, y0, y1, -2.2, z, 0.02, BRONZE)
    if way == 0:
        n = max(round((x1 - x0) / 0.17), 2)
        w = (x1 - x0 - 0.10) / n
        for i in range(n):
            c = x0 + 0.05 + (i + 0.5) * w
            p.box(c - 0.30 * w, c + 0.30 * w, y0 + 0.10, y1 - 0.14, z - 0.05, z + 0.07, 0.03, BRONZE, tone=0.03)
    elif way == 1:
        p.box(x0 + 0.07, x1 - 0.07, y0 + 0.10, y1 - 0.14, z - 0.05, z + 0.05, 0.03, BRONZE)
        p.box(x0 + 0.13, x1 - 0.13, y0 + 0.18, y1 - 0.22, z - 0.05, z + 0.09, 0.03, BRONZE, tone=0.04)
    else:
        for i in range(4):
            c = y0 + 0.12 + i * (y1 - y0 - 0.26) / 3.4
            p.box(x0 + 0.05, x1 - 0.05, c, c + 0.09, z - 0.05, z + 0.06, 0.03, BRONZE, tone=0.02)


def bay(p, x0, x1, n, turn, order):
    """Slits side by side between two piers, storeys gathered by ones, twos, now and then a blind one."""
    r, side = p.r, p.side
    pitch = (x1 - x0) / n
    fin = 0.19
    y = 4.0 * turn
    p.run(x0 - 0.1, x1 + 0.1, -2.4, -1.0, 0.0, DARK, True)
    for kind, tall in order:
        a, b = y, y + 4.0 * tall
        y = b
        way = r.randrange(3)
        if kind == "blind":
            # A storey shut by stone, cut in upright leaves.
            p.box(x0, x1, a + 0.45, b, -2.2, -0.20, 0.03, STONE, tone=-0.07)
            m = 2 * n
            for i in range(m):
                c = x0 + (i + 0.5) * (x1 - x0) / m
                p.box(c - 0.36 * pitch / 2, c + 0.36 * pitch / 2, a + 0.80, b - 0.35, -0.3, -0.08 + r.choice((0, 0, 0.05)), 0.03, STONE, tone=r.gauss(-0.05, 0.02))
        elif kind == "louvre":
            p.slats(x0 + 0.10, x1 - 0.10, a + 0.60, b - 0.15, -0.30, 0.24, 0.32, BRONZE, tone=-0.04)
            for i in range(n + 1):
                c = min(max(x0 + i * pitch, x0 + 0.05), x1 - 0.05)
                p.box(c - 0.05, c + 0.05, a + 0.45, b, -2.2, -0.16, 0.02, BRONZE)
        else:
            rooms = {}
            for i in range(n):
                s, t = x0 + i * pitch + (fin if i else 0.05), x0 + (i + 1) * pitch - (fin if i < n - 1 else 0.05)
                foot = a + 1.02
                # Two slits in three share their room.
                def own(f, i=i):
                    k = (i // 2 if way else i, f)
                    return rooms.setdefault(k, r.random())
                opening(p, s, t, foot, b + 0.02, -0.52, own)
                apron(p, s, t, a + 0.10, foot - 0.10, -0.40, way)
                # The sill sheds its rain.
                p.rail([(foot + 0.05, -1.0), (foot + 0.05, -0.36), (foot + 0.00, -0.26), (foot - 0.09, -0.24), (foot - 0.12, -0.30), (foot - 0.12, -1.0)][::-1], s, t, STONE, tone=0.03)
        for i in range(1, n):
            c = x0 + i * pitch
            if kind == "slit":
                # A fin: stone, a bronze edge on it.
                for lo, hi in ((a + 0.45, a + 0.45 + 0.5 * (b - a)), (a + 0.45 + 0.5 * (b - a), b)):
                    p.box(c - fin, c + fin, lo + 0.008, hi - 0.008, -2.2, -0.12, 0.03, STONE, tone=r.gauss(0, 0.02))
                p.box(c - 0.035, c + 0.035, a + 0.5, b - 0.1, -0.3, 0.02, 0.015, BRONZE, tone=0.02)
        # The beam that carries them; under some a deep ledge on brackets.
        heavy = tall > 1 or kind == "blind"
        z = 0.10 if heavy else -0.06
        p.rail([(a - 0.05, -2.2), (a - 0.05, z - 0.08), (a - 0.01, z - 0.02), (a + 0.05, z), (a + 0.36, z), (a + 0.42, z - 0.05), (a + 0.46, z - 0.30), (a + 0.46, -2.2)][::-1], x0, x1, STONE, tone=0.02 + r.gauss(0, 0.015))
        if heavy:
            p.rail([(a + 0.30, -0.5), (a + 0.30, z + 0.16), (a + 0.34, z + 0.20), (a + 0.46, z + 0.20), (a + 0.52, z + 0.12), (a + 0.53, -0.5)][::-1], x0 - 0.04, x1 + 0.04, STONE, tone=0.04)
            m = 2 * n
            for i in range(m):
                c = x0 + (i + 0.5) * (x1 - x0) / m
                p.box(c - 0.07, c + 0.07, a - 0.16, a + 0.32, -0.6, z + 0.10, 0.03, STONE)


def flute(p, x, z, storeys):
    """A strip of bronze between two leaves of stone, a light on some storeys."""
    p.run(x - 0.085, x + 0.085, -1.0, z - 0.02, 0.01, BRONZE, True, tone=-0.06)
    for k in storeys:
        a = 4.0 * k + 0.75
        p.soft(x - 0.075, x + 0.075, a - 0.08, a + 2.58, -0.5, z + 0.035, 0.07, 0.015, BRONZE)
        p.soft(x - 0.036, x + 0.036, a, a + 2.5, -0.5, z + 0.04, 0.03, 0.004, NEON)


def piliers(side, seed):
    """Three cases of 8 m, half a pier at each end; each may begin again at the foot of some of its storeys
    (`FEET` in ground_city_tones.wgsl)."""
    p = Panel(side, seed)
    p.ground(-1.9, DARK)
    S, B, L, g = "slit", "blind", "louvre", 0.018
    # One wide bay.
    pier(p, g, 1.25, 0.06, [(0.10, 0.62, 0.16)])
    pier(p, 6.95, 8.0 - g, 0.02, [(0.20, 0.92, 0.20)])
    flute(p, 0.81, 0.14, (1, 5))
    bay(p, 1.25, 6.95, 6, 0, [(S, 1), (S, 2), (S, 1), (S, 1), (S, 1)])
    # Two unequal ones.
    pier(p, 8.0 + g, 9.0, 0.10, [(0.0, 0.66, 0.14)])
    pier(p, 12.15, 12.85, -0.02, [(0.14, 0.56, 0.14)])
    pier(p, 14.95, 16.0 - g, 0.04, [(0.28, 1.03, 0.22)])
    bay(p, 9.0, 12.15, 3, 0, [(S, 2), (S, 1), (S, 2), (L, 1)])
    bay(p, 12.85, 14.95, 2, 0, [(S, 1), (S, 1), (S, 1), (S, 1), (S, 1), (S, 1)])
    # A narrow one, and the cleft.
    pier(p, 16.0 + g, 17.6, 0.12, [(0.0, 0.70, 0.16), (0.94, 1.46, 0.10)])
    flute(p, 16.84, 0.20, (0, 4))
    pier(p, 20.55, 21.2, 0.02)
    pier(p, 22.3, 24.0 - g, 0.10, [(0.34, 1.68, 0.18)])
    bay(p, 17.6, 20.55, 3, 0, [(S, 1), (S, 1), (B, 1), (S, 2), (S, 1)])
    x0, x1 = 21.2, 22.3
    p.run(x0 - 0.1, x1 + 0.1, -2.6, -1.75, 0.0, BRONZE, True, tone=-0.14)
    n = 30
    for i in range(n):
        y = (i + 0.5) * side / n
        p.box(x0, x1, y - 0.07, y + 0.07, -2.2, -1.15 + (0.35 if i % 5 == 2 else 0.0), 0.03, BRONZE, tone=-0.02)
    for x in (x0 + 0.06, x1 - 0.06):
        p.run(x - 0.06, x + 0.06, -2.2, -0.35, 0.02, BRONZE, True, tone=0.02)
    for a, b in ((0.5, 3.5), (12.4, 19.6), (20.4, 23.5)):
        p.box(x0 + 0.40, x0 + 0.54, a, b, -2.2, -0.98, 0.01, BRONZE)
        p.box(x0 + 0.435, x0 + 0.505, a + 0.06, b - 0.06, -2.2, -0.965, 0.004, NEON)
    p.pipe([(x1 - 0.30, 0, -1.0), (x1 - 0.30, side, -1.0)], 0.06, STEEL, caps=False)
    return p


# ---------------------------------------------------------------- 39: the walls of the canyons

def plain(p, x0, x1, y0, y1, z):
    """Concrete as it was cast, holes of its ties, a plate laid on later."""
    r = p.r
    at = y0
    for h in parts(r, y1 - y0, 1.2, 2.8, 0.2):
        for (a, w) in zip([0.0] + [0.5 * (x1 - x0)] * 1, [0.5 * (x1 - x0)] * 2) if x1 - x0 > 3.4 else [(0.0, x1 - x0)]:
            t = r.gauss(0, 0.035)
            p.box(x0 + a + 0.012, x0 + a + w - 0.012, at + 0.012, at + h - 0.012, -2.5, z + r.uniform(-0.03, 0.03), 0.02, CONCRETE, tone=t)
            for i in (0.22, 0.78):
                for j in (0.25, 0.75):
                    p.disc(x0 + a + i * w, at + j * h, 0.045, z - 0.2, z + 0.034, 0.004, DARK, n=8, tone=0.05)
        at += h
    if r.random() < 0.65 and min(x1 - x0, y1 - y0) > 1.8:
        w, h = r.uniform(0.7, 1.5), r.uniform(0.7, 1.6)
        x, y = r.uniform(x0 + 0.2, x1 - 0.2 - w), r.uniform(y0 + 0.2, max(y1 - 0.2 - h, y0 + 0.21))
        p.box(x, x + w, y, y + h, z - 0.2, z + 0.075, 0.015, STEEL, tone=r.uniform(-0.10, 0.10))
        p.bolts(x + 0.07, x + w - 0.07, y + 0.07, y + h - 0.07, z + 0.075, 0.36, 0.024)


def lights(p, x0, x1, y0, y1, z):
    """Dwellings behind thin panes, a hood over each row, bars before some."""
    r = p.r
    p.box(x0, x1, y0, y1, -2.5, z, 0.03, CONCRETE, tone=r.gauss(-0.02, 0.03))
    n = max(int((y1 - y0) / 2.0), 1)
    for i in range(n):
        a = y0 + (i + 0.30) * (y1 - y0) / n
        b = a + min(0.85, 0.48 * (y1 - y0) / n)
        s, t = x0 + 0.22, x1 - 0.22
        if t - s > 2.6 and r.random() < 0.5:
            c = r.uniform(0.35, 0.65)
            s, t = (s, s + c * (t - s)) if r.random() < 0.5 else (s + c * (t - s), t)
        p.frame(s - 0.09, t + 0.09, a - 0.09, b + 0.09, 0.09, z - 0.2, z + 0.10, 0.025, STEEL, tone=-0.05)
        p.box(s, t, a, b, z - 0.1, z + 0.004, 0.0, DARK)
        m = max(round((t - s) / 0.62), 1)
        room, left = r.random(), 0
        for j in range(m):
            if left == 0:
                room, left = r.random(), r.choice((1, 2, 2, 3))
            left -= 1
            q0, q1 = s + (t - s) * j / m + 0.025, s + (t - s) * (j + 1) / m - 0.025
            if r.random() < 0.14:
                p.box(q0, q1, a + 0.02, b - 0.02, z - 0.1, z + 0.03, 0.01, PAINT, tone=r.uniform(-0.16, 0.05))
            else:
                p.box(q0, q1, a + 0.025, b - 0.025, z - 0.1, z + 0.010, 0.0, GLASS, own=room)
        if r.random() < 0.35:
            for j in range(3):
                y = a + (j + 1) * (b - a) / 4
                p.pipe([(s - 0.06, y, z + 0.13), (t + 0.06, y, z + 0.13)], 0.016, STEEL, n=6)
        p.rail([(b + 0.14, z - 0.1), (b + 0.14, z + 0.34), (b + 0.18, z + 0.36), (b + 0.30, z + 0.10), (b + 0.30, z - 0.1)][::-1], s - 0.16, t + 0.16, STEEL, tone=0.02)
        p.rail([(a - 0.20, z - 0.1), (a - 0.20, z + 0.18), (a - 0.12, z + 0.22), (a - 0.09, z + 0.10), (a - 0.09, z - 0.1)][::-1], s - 0.12, t + 0.12, CONCRETE, tone=0.03)


def cabin(p, x0, x1, y0, y1, z):
    """Rooms hung on the wall, slid over one another."""
    r = p.r
    p.box(x0, x1, y0, y1, -2.5, z - 0.05, 0.0, CONCRETE, tone=-0.05)
    at = y0 + 0.1
    for h in parts(r, y1 - y0 - 0.2, 1.8, 2.8, 0.1):
        a, b = x0 + r.choice((0.05, 0.05, 0.45, 0.8)), x1 - r.choice((0.05, 0.05, 0.4, 0.75))
        out = z + r.uniform(0.35, 0.85)
        kind, tone = r.choice((PAINT, STEEL, PAINT)), r.uniform(-0.14, 0.12)
        p.box(a, b, at + 0.05, at + h - 0.05, -0.5, out, 0.05, kind, tone=tone)
        p.box(a - 0.05, b + 0.05, at + h - 0.16, at + h - 0.04, -0.5, out + 0.10, 0.03, STEEL, tone=-0.06)
        s, t = a + 0.25, b - 0.25
        lo = at + 0.42 * h
        hi = lo + min(0.62, 0.34 * h)
        p.box(s - 0.05, t + 0.05, lo - 0.05, hi + 0.05, 0, out + 0.03, 0.02, STEEL, tone=-0.08)
        m = max(round((t - s) / 0.7), 1)
        own = r.random()
        for j in range(m):
            q0, q1 = s + (t - s) * j / m + 0.02, s + (t - s) * (j + 1) / m - 0.02
            if r.random() < 0.18:
                p.slats(q0, q1, lo, hi, out + 0.07, 0.10, 0.05, STEEL)
            else:
                p.box(q0, q1, lo, hi, 0, out + 0.034, 0.0, GLASS, own=own)
        for x in (a + 0.10, b - 0.10):
            p.box(x - 0.03, x + 0.03, at + 0.08, at + h - 0.18, 0, out + 0.045, 0.015, STEEL)
        if r.random() < 0.6:
            w = min(0.55, 0.3 * (b - a))
            x = r.choice((a + 0.2, b - 0.2 - w))
            p.box(x, x + w, at + 0.12, at + 0.12 + 0.22 * h, 0, out + 0.22, 0.03, STEEL, tone=0.05)
            p.slats(x + 0.05, x + w - 0.05, at + 0.16, at + 0.08 + 0.22 * h, out + 0.27, 0.08, 0.04, DARK, tone=0.1)
        at += h


def shutters(p, x0, x1, y0, y1, z):
    r = p.r
    p.box(x0, x1, y0, y1, -2.5, z, 0.03, CONCRETE, tone=r.gauss(0, 0.03))
    p.frame(x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, 0.12, z - 0.2, z + 0.24, 0.03, STEEL)
    p.slats(x0 + 0.26, x1 - 0.26, y0 + 0.26, y1 - 0.26, z + 0.21, r.choice((0.16, 0.24, 0.34)), 0.20, STEEL, r.random() < 0.3, tone=r.uniform(-0.08, 0.06))
    p.bolts(x0 + 0.20, x1 - 0.20, y0 + 0.20, y1 - 0.20, z + 0.24, 0.6, 0.024)


def works(p, x0, x1, y0, y1, z, depth=0):
    """Boxes of every size, bolted, with their lids, dials and small pipes."""
    r = p.r
    w, h = x1 - x0, y1 - y0
    if depth == 0:
        p.box(x0, x1, y0, y1, -2.5, z - 0.12, 0.0, DARK, tone=0.06)
    if max(w, h) > 1.5 and depth < 5 and (depth < 2 or r.random() < 0.72):
        c = r.uniform(0.32, 0.68)
        if w > h:
            works(p, x0, x0 + c * w, y0, y1, z, depth + 1), works(p, x0 + c * w, x1, y0, y1, z, depth + 1)
        else:
            works(p, x0, x1, y0, y0 + c * h, z, depth + 1), works(p, x0, x1, y0 + c * h, y1, z, depth + 1)
        return
    x0, x1, y0, y1 = x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05
    w, h, k = x1 - x0, y1 - y0, r.random()
    if min(w, h) < 0.15:
        return
    if k < 0.18:
        p.slats(x0, x1, y0, y1, z + 0.10, 0.12, 0.14, STEEL, h > w)
    elif k < 0.36:
        up = h > w
        n = max(int((w if up else h) / 0.24), 1)
        for i in range(n):
            c = (x0 if up else y0) + (i + 0.5) * (w if up else h) / n
            d = r.uniform(0.05, 0.10)
            a, b = ((c, y0, z + d), (c, y1, z + d)) if up else ((x0, c, z + d), (x1, c, z + d))
            if r.random() < 0.9:
                p.flanged([a, b], d, z - 0.12, 1.1, r.choice((STEEL, STEEL, BRONZE, DARK)), r.uniform(-0.08, 0.10), n=10)
    elif k < 0.50 and min(w, h) > 0.6:
        # A drum lying in its cradle.
        up, q = h > w, 0.40 * min(w, h)
        c = 0.5 * (x0 + x1) if up else 0.5 * (y0 + y1)
        a, b = ((c, y0 + 0.1, z + q), (c, y1 - 0.1, z + q)) if up else ((x0 + 0.1, c, z + q), (x1 - 0.1, c, z + q))
        t = r.uniform(-0.06, 0.12)
        p.pipe([a, b], q, PAINT, n=24, tone=t - 0.08, rough=0.15)
        for f in (0.08, 0.5, 0.92):
            m = [s + (u - s) * f for s, u in zip(a, b)]
            d = (0.0, 0.03, 0.0) if up else (0.03, 0.0, 0.0)
            p.pipe([tuple(s - u for s, u in zip(m, d)), tuple(s + u for s, u in zip(m, d))], q + 0.025, STEEL, n=24)
    else:
        out = z + r.uniform(0.02, 0.45)
        t = r.uniform(-0.10, 0.10)
        kind = r.choice((STEEL, PAINT, PAINT))
        p.box(x0, x1, y0, y1, -0.6, out, 0.03, kind, tone=t)
        if min(w, h) > 0.45:
            p.box(x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0, out + 0.03, 0.015, kind, tone=t - 0.04)
            p.bolts(x0 + 0.05, x1 - 0.05, y0 + 0.05, y1 - 0.05, out, 0.3, 0.016)
            if r.random() < 0.4:
                p.box(x0 + 0.16, x0 + 0.24, y1 - 0.26, y1 - 0.18, 0, out + 0.036, 0.004, GLASS)
            if r.random() < 0.5:
                p.pipe([(x1 - 0.2, y0 + 0.2, out), (x1 - 0.2, y0 + 0.2, out + 0.16), (x1 - 0.2, y0 - 0.5, out + 0.16), (x1 - 0.2, y0 - 0.5, -0.4)], 0.035, DARK, tone=0.12, n=8)


def risers(p, x0, x1, y0, y1, z):
    """A chase full of pipes that turn into the wall at both ends."""
    r = p.r
    p.box(x0, x1, y0, y1, -2.5, z - 0.75, 0.0, CONCRETE, tone=-0.14)
    p.frame(x0, x1, y0, y1, 0.16, -2.5, z + 0.05, 0.03, CONCRETE)
    x = x0 + 0.2
    while x < x1 - 0.32:
        q = min(r.choice((0.07, 0.09, 0.14, 0.20, 0.30)), 0.5 * (x1 - 0.2 - x))
        c = x + q
        x += 2 * q + r.uniform(0.03, 0.14)
        a, b = y0 + r.uniform(0.35, 0.7), y1 - r.uniform(0.35, 0.7)
        up = z - 0.75 + q + r.uniform(0.05, 0.25)
        path = [(c, a, -2.0), (c, a, up), (c, b, up), (c, b, -2.0)]
        p.flanged(path, q, z - 0.75, 2.4, r.choice((STEEL, STEEL, BRONZE, PAINT)), r.uniform(-0.10, 0.12), bend=1.5 * q)


def sign(p, x0, x1, y0, y1, z):
    """A lit box, read downwards, in letters of nobody's."""
    r = p.r
    w = min(0.36, 0.5 * (x1 - x0) - 0.15)
    x, step = r.uniform(x0 + w + 0.15, x1 - w - 0.15), 2 * w + 0.12
    n = max(int((y1 - y0 - 0.4) / step), 1)
    tall, y = n * step, 0.5 * (y0 + y1)
    a = y - 0.5 * tall
    for s in (0.2, 0.8):
        p.box(x - 0.05, x + 0.05, a + s * tall - 0.05, a + s * tall + 0.05, z - 0.1, z + 0.35, 0.01, STEEL)
    p.box(x - w - 0.10, x + w + 0.10, a - 0.08, a + tall + 0.08, z + 0.24, z + 0.42, 0.03, DARK, tone=0.03)
    p.frame(x - w - 0.10, x + w + 0.10, a - 0.08, a + tall + 0.08, 0.04, z + 0.3, z + 0.46, 0.01, STEEL)
    own = r.random()
    for i in range(n):
        c, u = a + (i + 0.5) * step, 0.80 * w
        t = 0.17 * w
        strokes = [(-u, -u + 2 * t, -u, u), (u - 2 * t, u, -u, u), (-u, u, u - 2 * t, u), (-u, u, -u, -u + 2 * t), (-u, u, -t, t), (-t, t, -u, u)]
        for s in r.sample(strokes, r.choice((2, 3, 3))):
            k = r.choice((1.0, 1.0, 0.55))
            p.box(x + s[0], x + s[1], c + s[2] * k, c + s[3] * k, z + 0.3, z + 0.435, 0.003, NEON, own=own)


def ledge(p, x0, x1, y, out, z, grated=True):
    """A walk along the wall: slab, kerb, brackets, a rail."""
    r = p.r
    p.box(x0, x1, y, y + 0.22, -1.0, out, 0.03, CONCRETE, tone=0.03)
    p.box(x0, x1, y + 0.20, y + 0.34, -1.0, out + 0.05, 0.02, STEEL, tone=-0.03)
    n = max(round((x1 - x0) / 1.6), 1)
    for i in range(n):
        x = x0 + (i + 0.5) * (x1 - x0) / n
        p.prism([(x - 0.07, y - 0.55), (x + 0.07, y - 0.55), (x + 0.10, y + 0.02), (x - 0.10, y + 0.02)], -1.0, z + 0.55 * (out - z), 0.03, STEEL, tilt=(0.0, 0.5), tone=-0.05)
        p.box(x - 0.022, x + 0.022, y + 0.3, y + 1.25, 0, out + 0.02, 0.01, STEEL)
    for h in (0.78, 1.25):
        p.pipe([(x0, y + h, out), (x1, y + h, out)], 0.026, STEEL, n=8)


def fonds(side, seed):
    """Five cases of 6.4 m, half a buttress at each end. The walk at the foot, the mains, run through them all."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-2.0, DARK)
    case = 6.4
    cells = {"plain": plain, "lights": lights, "cabin": cabin, "shutters": shutters, "works": works, "risers": risers}
    bag = []
    for k in range(5):
        at = k * case
        wide = [r.choice((0.42, 0.55, 0.80, 0.95)) for _ in range(2)]
        for q, w in enumerate(wide):
            a, b = (at + 0.02, at + w) if q == 0 else (at + case - w, at + case - 0.02)
            z = 0.55 + 0.45 * w
            lit = w > 0.7 and r.random() < 0.6
            for lo, hi in ring(r, side, 3.2, 6.4, 0.4):
                t = r.gauss(0, 0.03)
                p.box(a, b, lo + 0.015, hi - 0.015, -2.5, z - 0.20, 0.08, CONCRETE, tone=t)
                p.box(a + (0.0 if q == 0 else 0.16), b - (0.16 if q == 0 else 0.0), lo + 0.015, hi - 0.015, -1.0, z + r.choice((0, 0, 0.05)), 0.05, CONCRETE, tone=t + 0.02)
                for y in (lo + 0.5, hi - 0.5):
                    p.disc(a + 0.16 if q == 0 else b - 0.16, y, 0.045, 0, z + 0.056, 0.006, DARK, n=10, tone=0.05)
            p.run(a + 0.05, b - 0.05, -2.5, z - 0.28, 0.0, MORTAR, True)
            if lit:
                x, y, l = b - 0.32 if q == 0 else a + 0.32, r.choice((r.uniform(1.5, 5), r.uniform(12, 18), r.uniform(25, 27))), r.uniform(2.4, 4.6)
                p.soft(x - 0.11, x + 0.11, y - 0.12, y + l + 0.12, 0, z + 0.10, 0.10, 0.02, STEEL, tone=-0.08)
                p.soft(x - 0.05, x + 0.05, y, y + l, 0, z + 0.13, 0.045, 0.02, NEON)
        x0, x1 = at + wide[0], at + case - wide[1]
        # Each case has storeys of its own.
        y, last = 0.5, None
        for h in parts(r, side - 1.1, 3.0, 6.6, 0.2):
            row, x = parts(r, x1 - x0, 1.8, 6.0, 0.1), x0
            for w in row:
                if not bag:
                    bag = ["plain"] * 3 + ["lights"] * 4 + ["cabin"] * 3 + ["shutters"] * 2 + ["works"] * 3 + ["risers"] * 3
                    r.shuffle(bag)
                kind = bag.pop()
                if kind == last:
                    bag.insert(0, kind)
                    kind = bag.pop()
                last = kind
                z = r.uniform(-0.25, 0.10)
                cells[kind](p, x + 0.02, x + w - 0.02, y + 0.02, y + h - 0.02, z)
                if kind in ("plain", "shutters") and r.random() < 0.28:
                    sign(p, x, x + w, y, y + h, z)
                x += w
            y += h
            if y < side - 3 and r.random() < 0.55:
                ledge(p, x0, x1, y - 0.12, 0.62, -0.1)
        # Small lines that wander up the case, one stout one in some.
        for _ in range(3):
            x, q = r.uniform(x0 + 0.3, x1 - 0.3), r.choice((0.04, 0.05, 0.07))
            s = min(max(x + r.choice((-0.8, 0.7, 1.1)), x0 + 0.2), x1 - 0.2)
            a = r.uniform(4, 12)
            b = a + r.uniform(8, 16)
            p.pipe([(x, a, -1.0), (x, a, 0.30), (x, 0.5 * (a + b), 0.30), (s, 0.5 * (a + b), 0.30), (s, b, 0.30), (s, b, -1.0)], q, r.choice((STEEL, DARK, BRONZE)), tone=r.uniform(0, 0.1), n=10)
        if k in (1, 3):
            x = r.uniform(x0 + 0.6, x1 - 0.6)
            p.flanged([(x, 1.2, -1.5), (x, 1.2, 1.0), (x, side - 1.6, 1.0), (x, side - 1.6, -1.5)], (0.24, 0, 0.13)[k - 1], 0.0, 5.0, DARK, 0.12, n=20)
        # Slack cables, from buttress to buttress.
        for _ in range(2):
            y, sag, d = r.uniform(3, side - 3), r.uniform(0.4, 1.2), r.uniform(-1.2, 1.2)
            a, w = x0 - 0.1, x1 - x0 + 0.2
            p.pipe([(a, y, 0.5)] + [(a + w * t, y + d * t - 4 * sag * t * (1 - t), 1.15) for t in [i / 14 for i in range(15)]] + [(a + w, y + d, 0.5)], 0.028, DARK, bend=0.0, n=6)
    # The walk that hides where one height of wall meets the next.
    p.run(-0.45, 0.10, -2.5, 0.80, 0.05, CONCRETE, tone=-0.03)
    ledge(p, 0.0, side, 0.02, 1.15, 0.0)
    whole = dict(caps=False)
    p.flanged([(0, -0.80, 0.55), (side, -0.80, 0.55)], 0.17, 0.0, case, STEEL, -0.04, **whole)
    # Mains before it all, held off the buttresses.
    p.flanged([(0, 9.6, 1.45), (side, 9.6, 1.45)], 0.32, 0.6, case, DARK, 0.10, n=24, **whole)
    p.flanged([(0, 10.32, 1.30), (15.0, 10.32, 1.30), (15.0, 11.7, 1.30), (17.2, 11.7, 1.30), (17.2, 10.32, 1.30), (side, 10.32, 1.30)], 0.14, 0.6, case / 2, BRONZE, 0.0, **whole)
    p.flanged([(0, 22.9, 1.35), (side, 22.9, 1.35)], 0.24, 0.6, case, PAINT, -0.14, n=20, **whole)
    p.flanged([(0, 23.40, 1.25), (side, 23.40, 1.25)], 0.11, 0.6, case / 2, STEEL, 0.0, **whole)
    return p


# ---------------------------------------------------------------- 32: great stone

def ashlar(p, x0, x1, y0, y1, z, least=1.6, most=4.6, tone=0.0):
    """Courses of large blocks, breaking joint."""
    r, y, shift = p.r, y0, 0.0
    if x1 - x0 < 0.05 or y1 - y0 < 0.05:
        return
    p.box(x0, x1, y0, y1, -1.3, z - 0.07, 0.0, MORTAR)
    for h in parts(r, y1 - y0, 0.9, 2.1, 0.1) if y1 - y0 > 2.1 else [y1 - y0]:
        x = x0
        for w in parts(r, x1 - x0, least, most, 0.1) if x1 - x0 > most else [x1 - x0]:
            t = tone + r.gauss(0, 0.032) + (0.08 if r.random() < 0.05 else 0.0)
            p.box(x + 0.009, x + w - 0.009, y + 0.009, y + h - 0.009, -2.0, z + r.uniform(-0.010, 0.010), 0.022, STONE, tone=t, turn=float(r.randrange(4)), tilt=(r.gauss(0, 0.0015), r.gauss(0, 0.0015)))
            x += w
        y += h


def slits(p, cx, y0, tall, n, pitch, wide, z, x0, x1, ya, yb):
    """Windows cut deep into stone, side by side, the masonry round them, a sill below, a hood above."""
    r = p.r
    a, b = cx - 0.5 * n * pitch, cx + 0.5 * n * pitch
    ashlar(p, x0, a, ya, yb, z), ashlar(p, b, x1, ya, yb, z)
    ashlar(p, a, b, ya, y0, z), ashlar(p, a, b, y0 + tall, yb, z)
    p.box(a, b, y0, y0 + tall, -2.0, z - 0.75, 0.0, DARK)
    w = 0.5 * wide
    edges = [a] + [a + (i + 0.5) * pitch + s * w for i in range(n) for s in (-1, 1)] + [b]
    for k in range(0, len(edges), 2):
        for lo, hi in ((y0, y0 + 0.5 * tall), (y0 + 0.5 * tall, y0 + tall)):
            p.box(edges[k], edges[k + 1], lo + 0.006, hi - 0.006, -2.0, z - 0.06, 0.05, STONE, tone=r.gauss(0.0, 0.02))
    m = max(round(tall / 4.0), 1)
    for i in range(n):
        c = a + (i + 0.5) * pitch
        for k in range(m):
            lo, hi = y0 + k * tall / m, y0 + (k + 1) * tall / m
            p.box(c - w, c + w, lo, hi, -2.0, z - 0.62, 0.0, GLASS)
            p.box(c - w, c + w, lo - 0.05, lo + 0.05, -2.0, z - 0.50, 0.015, BRONZE)
            p.box(c - w, c + w, lo + 0.62 * (hi - lo), lo + 0.62 * (hi - lo) + 0.035, -2.0, z - 0.55, 0.008, BRONZE)
        for s in (-1, 1):
            p.box(c + s * w - 0.02, c + s * w + 0.02, y0, y0 + tall, -2.0, z - 0.52, 0.008, BRONZE)
    p.rail([(y0 + 0.06, -1.0), (y0 + 0.06, z - 0.30), (y0 - 0.02, z + 0.14), (y0 - 0.20, z + 0.16), (y0 - 0.26, z + 0.08), (y0 - 0.26, -1.0)][::-1], a - 0.18, b + 0.18, STONE, tone=0.03)
    y = y0 + tall
    p.rail([(y, -1.0), (y, z + 0.04), (y + 0.05, z + 0.10), (y + 0.28, z + 0.10), (y + 0.33, z + 0.04), (y + 0.33, -1.0)][::-1], a - 0.10, b + 0.10, STONE, tone=0.02)


def pierre(side, seed):
    """Eight cases, 8 by 16 m, a groove between them, a moulding at the foot of each."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.4, DARK)
    g = 0.020
    for k in range(4):
        p.run(8.0 * k, 8.0 * k + 0.06, -1.3, -0.055, 0.0, MORTAR, True), p.run(8.0 * k + 7.94, 8.0 * k + 8.0, -1.3, -0.055, 0.0, MORTAR, True)
    kinds = ["plain", "slits", "strata", "plain", "five", "leaf", "grate", "plain"]
    for k, kind in enumerate(kinds):
        x0, y0 = 8.0 * (k % 4) + g, 16.0 * (k // 4) + 0.92
        x1, y1 = x0 + 8.0 - 2 * g, y0 + 15.08
        if kind == "plain":
            ashlar(p, x0, x1, y0, y1, 0.0, 1.8, 5.2)
        elif kind == "slits":
            slits(p, x0 + 3.1, y0 + 3.1, 8.0, 3, 1.0, 0.42, 0.0, x0, x1, y0, y1)
        elif kind == "five":
            slits(p, x0 + 4.5, y0 + 7.1, 4.0, 5, 0.86, 0.38, 0.0, x0, x1, y0, y1)
        elif kind == "strata":
            # Slabs slid over one another, one leaning out over the next.
            y, a = y0, x0 + 1.4
            ashlar(p, x0, x1, y0, y1, -0.04)
            for h in (3.2, 2.0, 4.0, 2.6):
                s, w, out = r.uniform(-0.5, 1.6), r.uniform(3.4, 5.0), r.uniform(0.18, 0.55)
                p.box(a + s, min(a + s + w, x1 - 0.25), y + 0.9, y + 0.9 + h - 0.03, -0.5, out, 0.04, STONE, tone=r.gauss(0.02, 0.03), turn=float(r.randrange(4)))
                y += h
        elif kind == "leaf":
            # A tall leaf standing out, off centre, a thread of bronze by it.
            c = x0 + 2.6
            ashlar(p, x0, c, y0, y1, 0.0), ashlar(p, c + 0.16, x1, y0, y1, 0.0)
            p.box(c, c + 0.16, y0, y1, -1.0, -0.09, 0.0, BRONZE, tone=-0.06)
            y = y0
            for h in parts(r, y1 - y0, 2.4, 5.0, 0.2):
                p.box(c + 0.16, c + 2.1, y + 0.01, y + h - 0.01, 0.0, 0.30 + r.choice((0, 0.03, 0.05)), 0.035, STONE, tone=r.gauss(0.01, 0.03))
                y += h
        else:
            # A breathing hole of the plant behind: bronze slats in a deep frame.
            a, b, c, d = x0 + 4.6, x0 + 6.9, y0 + 4.1, y0 + 9.1
            ashlar(p, x0, a, y0, y1, 0.0), ashlar(p, b, x1, y0, y1, 0.0), ashlar(p, a, b, y0, c, 0.0), ashlar(p, a, b, d, y1, 0.0)
            p.frame(a, b, c, d, 0.16, -2.0, -0.10, 0.03, STONE, tone=0.03)
            p.slats(a + 0.16, b - 0.16, c + 0.16, d - 0.16, -0.32, 0.26, 0.30, BRONZE, tone=-0.05)
    # The mouldings; the second shallower.
    for y, s in ((0.0, 1.0), (16.0, 1.0)):
        p.run(y + 0.02, y + 0.90, -1.0, 0.03, 0.02, STONE, tone=-0.02)
        for a, b, z in ((0.06, 0.22, 0.12), (0.34, 0.66, 0.34), (0.70, 0.84, 0.20)):
            x = 0.0
            for w in (2.6, 2.9, 2.5) * 4:
                p.box(x + 0.006, x + w - 0.006, y + a, y + b, -0.5, z * s, 0.045, STONE, tone=r.gauss(0.03, 0.02))
                x += w
    return p


# ---------------------------------------------------------------- 33: floor upon floor

def bandeaux(side, seed):
    """Three cases across, six storeys: any case may stand by any other, any storey over any other."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-1.6, DARK)
    kinds = ["long", "long", "twin", "bays", "plant", "long"]
    for s, kind in enumerate(kinds):
        y = 4.0 * s
        lo, hi = {"twin": (1.30, 3.05), "plant": (1.20, 3.10)}.get(kind, (1.45, 2.80))
        for c in range(3):
            x0, x1 = 8.0 * c, 8.0 * c + 8.0
            # Aprons under and over the glass.
            for a, b in ((0.0, lo - 0.16), (hi + 0.20, 4.0)):
                x = x0
                for w in parts(r, 8.0, 1.2, 4.0, 0.4):
                    t = r.gauss(0, 0.030) + (0.07 if r.random() < 0.05 else 0.0)
                    p.box(x + 0.012, x + w - 0.012, y + a + 0.012, y + b - 0.012, -1.5, r.uniform(-0.015, 0.015), 0.025, CONCRETE, tone=t)
                    q = r.random()
                    if b - a > 0.9 and w > 1.1:
                        if q < 0.16:
                            p.frame(x + 0.20, x + w - 0.20, y + a + 0.30, y + b - 0.25, 0.05, -0.2, 0.09, 0.02, STEEL)
                            p.slats(x + 0.25, x + w - 0.25, y + a + 0.35, y + b - 0.30, 0.075, 0.13, 0.05, STEEL, tone=-0.06)
                        elif q < 0.36:
                            p.box(x + 0.14, x + w - 0.14, y + a + 0.20, y + b - 0.18, -0.2, 0.055, 0.03, CONCRETE, tone=t + 0.02)
                    x += w
            p.box(x0, x1, y + lo - 0.2, y + hi + 0.24, -1.5, -0.62, 0.0, DARK, own=0.5)
            # The glass, in rooms of a few panes.
            if kind == "plant":
                x = x0 + 0.2
                for w in parts(r, 7.6, 1.6, 3.4, 0.2):
                    q = r.random()
                    if q < 0.6:
                        p.slats(x + 0.06, x + w - 0.06, y + lo + 0.05, y + hi - 0.05, -0.20, 0.21, 0.26, STEEL, q < 0.2, tone=r.uniform(-0.06, 0.03))
                    else:
                        for i, q in enumerate((0.16, 0.11, 0.20, 0.13)):
                            d = lo + 0.28 + 0.44 * i
                            p.pipe([(x + 0.05, y + d, -0.40), (x + w - 0.05, y + d, -0.40)], q, r.choice((STEEL, BRONZE, DARK)), tone=r.uniform(-0.05, 0.08))
                    p.box(x - 0.05, x + 0.05, y + lo, y + hi, -1.5, -0.14, 0.02, STEEL)
                    x += w
            else:
                bands = ((lo, 2.02), (2.34, hi)) if kind == "twin" else ((lo, hi),)
                if kind == "twin":
                    p.box(x0, x1, y + 2.02, y + 2.34, -1.5, -0.16, 0.03, CONCRETE, tone=0.02)
                out = [c_ for c_ in (r.sample((0.55, 3.0, 5.3), 2) if kind == "bays" else [])]
                for a, b in bands:
                    left, own = 0, 0.0
                    for i in range(8):
                        q0, q1 = x0 + i, x0 + i + 1.0
                        if left == 0:
                            left, own, shut = r.choice((1, 2, 2, 3)), r.random(), r.random() < 0.07
                        left -= 1
                        if shut:
                            p.box(q0 + 0.03, q1 - 0.03, y + a, y + b, -1.5, -0.44, 0.015, STEEL, tone=-0.08)
                        else:
                            p.box(q0, q1, y + a, y + b, -1.5, -0.56, 0.0, GLASS, own=own)
                        thick = 0.055 if left == 0 else 0.028
                        p.box(q1 - thick, q1 + thick if i < 7 else q1, y + a, y + b, -1.5, -0.40 if left == 0 else -0.46, 0.01, STEEL, tone=-0.08)
                    if kind != "twin":
                        p.box(x0, x1, y + b - 0.36, y + b - 0.32, -1.5, -0.47, 0.008, STEEL, tone=-0.08)
                for o in out:
                    # A box pushed out of the wall, glazed on its face.
                    a, b = x0 + o, x0 + o + 1.95
                    p.box(a, b, y + lo - 0.32, y + hi + 0.34, -0.5, 0.42, 0.05, CONCRETE, tone=r.gauss(0.03, 0.02))
                    p.box(a + 0.12, b - 0.12, y + lo - 0.02, y + hi + 0.06, 0, 0.44, 0.01, STEEL, tone=-0.10)
                    own = r.random()
                    for i in range(2):
                        w = 0.5 * (b - a - 0.32)
                        q = a + 0.16 + i * w
                        p.box(q + 0.02, q + w - 0.02, y + lo + 0.03, y + hi, 0, 0.445, 0.0, GLASS, own=own)
        # Sill and hood, from end to end.
        q = y + lo
        p.rail([(q + 0.02, -1.0), (q + 0.02, 0.02), (q - 0.04, 0.17), (q - 0.14, 0.18), (q - 0.18, 0.10), (q - 0.18, -1.0)][::-1], 0, side, CONCRETE, caps=False, tone=0.04)
        q = y + hi
        p.rail([(q - 0.02, -1.0), (q - 0.02, 0.24), (q + 0.02, 0.30), (q + 0.16, 0.30), (q + 0.22, 0.20), (q + 0.22, -1.0)][::-1], 0, side, CONCRETE, caps=False, tone=0.03)
    # Strips that tie the floors together: half of one at each end of a case.
    for c in range(3):
        for a, b in ((8.0 * c + 0.012, 8.0 * c + 0.24), (8.0 * c + 7.76, 8.0 * c + 7.988)):
            for s in range(6):
                p.box(a, b, 4.0 * s + 0.01, 4.0 * s + 3.99, -1.5, 0.40, 0.035, CONCRETE, tone=r.gauss(0.03, 0.02))
    return p


# ---------------------------------------------------------------- 31: plates

def panels(p, x0, x1, y0, y1, z, least=1.6, depth=0):
    """Plates of every size, a few raised, bolted, slatted."""
    r = p.r
    w, h = x1 - x0, y1 - y0
    if max(w, h) >= 2 * least and (depth < 2 or r.random() < 0.55):
        c = round(r.uniform(0.32, 0.68) * max(w, h) / 0.25) * 0.25
        if w > h * r.uniform(0.7, 1.4):
            panels(p, x0, x0 + c, y0, y1, z, least, depth + 1), panels(p, x0 + c, x1, y0, y1, z, least, depth + 1)
        else:
            panels(p, x0, x1, y0, y0 + c, z, least, depth + 1), panels(p, x0, x1, y0 + c, y1, z, least, depth + 1)
        return
    q, t, kind = r.random(), r.gauss(0, 0.036) + (0.08 if r.random() < 0.05 else 0.0), r.choice((PAINT, PAINT, STEEL, CONCRETE))
    out = z + r.choice((0.0, 0.0, 0.04, 0.08, 0.14, -0.06))
    p.box(x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, -1.8, out, 0.022, kind, tone=t)
    if min(w, h) < 0.7:
        return
    if q < 0.16:
        p.bolts(x0 + 0.12, x1 - 0.12, y0 + 0.12, y1 - 0.12, out, 0.5, 0.024)
    elif q < 0.32:
        p.frame(x0 + 0.16, x1 - 0.16, y0 + 0.16, y1 - 0.16, 0.08, out - 0.2, out + 0.18, 0.025, STEEL)
        p.slats(x0 + 0.24, x1 - 0.24, y0 + 0.24, y1 - 0.24, out + 0.15, 0.19, 0.13, STEEL, r.random() < 0.3, tone=-0.06)
    elif q < 0.40 and w > 1.0:
        n = max(round(w / 0.42), 2)
        for i in range(1, n):
            s = x0 + w * i / n
            p.box(s - 0.07, s + 0.07, y0 + 0.16, y1 - 0.16, out - 0.1, out + 0.14, 0.04, kind, tone=t)
    elif q < 0.54:
        p.box(x0 + 0.18, x1 - 0.18, y0 + 0.18, y1 - 0.18, out - 0.1, out + r.uniform(0.05, 0.22), 0.03, kind, tone=t + 0.02)
        p.bolts(x0 + 0.26, x1 - 0.26, y0 + 0.26, y1 - 0.26, out + 0.08, 9.0, 0.03, corners=True)
    elif q < 0.60:
        x, y = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
        p.soft(x - 0.42, x + 0.42, y - 0.55, y + 0.55, out - 0.1, out + 0.07, 0.12, 0.02, STEEL)
        p.soft(x - 0.35, x + 0.35, y - 0.48, y + 0.48, out, out + 0.10, 0.09, 0.02, PAINT, tone=-0.03)
        p.box(x + 0.20, x + 0.27, y - 0.10, y + 0.10, out, out + 0.15, 0.015, STEEL)


def strip(p, x0, x1, y, tall, z, step=0.95):
    """A long thin window under a hood."""
    r = p.r
    p.box(x0 - 0.10, x1 + 0.10, y - 0.10, y + tall + 0.10, -1.0, z + 0.06, 0.03, STEEL, tone=-0.04)
    p.box(x0, x1, y, y + tall, -1.0, z + 0.064, 0.0, DARK)
    n = max(round((x1 - x0) / step), 1)
    w, own, left = (x1 - x0) / n, 0.0, 0
    for i in range(n):
        if left == 0:
            own, left = r.random(), r.choice((1, 2, 3))
        left -= 1
        a, b = x0 + i * w + 0.025, x0 + (i + 1) * w - 0.025
        if r.random() < 0.10:
            p.box(a, b, y + 0.02, y + tall - 0.02, 0, z + 0.09, 0.01, PAINT, tone=-0.08)
        else:
            p.box(a, b, y + 0.025, y + tall - 0.025, 0, z + 0.068, 0.0, GLASS, own=own)
    q = y + tall
    p.rail([(q + 0.04, z), (q + 0.04, z + 0.30), (q + 0.09, z + 0.34), (q + 0.20, z + 0.14), (q + 0.20, z)][::-1], x0 - 0.14, x1 + 0.14, STEEL, tone=0.02)


def plaques(side, seed):
    """Sixteen cases of 8 m."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.60, DARK)
    kinds = ["strips", "calm", "strips", "lights", "boxes", "strips", "works", "strips", "strips", "boxes", "calm", "strips", "lights", "works", "chase", "strips"]
    for k, kind in enumerate(kinds):
        x0, y0 = 8.0 * (k % 4) + 0.02, 8.0 * (k // 4) + 0.02
        x1, y1 = x0 + 7.96, y0 + 7.96
        if kind == "calm":
            panels(p, x0, x1, y0, y1, 0.0, 1.9)
        elif kind == "strips":
            for f in (0.0, 4.0):
                a, b = y0 + f + 1.45, y0 + f + 2.55
                panels(p, x0, x1, y0 + f, a, 0.0, 1.3), panels(p, x0, x1, b, min(y0 + f + 4.0, y1), 0.0, 1.3)
                p.box(x0 + 0.015, x1 - 0.015, a + 0.015, b - 0.015, -1.8, -0.30, 0.022, PAINT, tone=r.gauss(-0.03, 0.03))
                cuts = r.choice((((0.35, 7.6),), ((0.35, 3.1), (4.0, 7.6)), ((0.9, 5.6),), ((2.6, 7.6),), ((0.35, 1.7), (2.4, 7.6))))
                for s, t in cuts:
                    strip(p, x0 + s, x0 + t, a + 0.24, 0.55, -0.30)
        elif kind == "lights":
            # A riser of small lights, plates beside it.
            w = r.choice((2.6, 3.4))
            s = x0 + r.uniform(0.6, 7.9 - w - 0.6)
            panels(p, x0, s, y0, y1, 0.0, 1.5), panels(p, s + w, x1, y0, y1, 0.0, 1.5)
            for f in (0.0, 4.0):
                p.box(s, s + w, y0 + f, y0 + f + 3.94, -1.8, 0.32, 0.05, CONCRETE, tone=r.gauss(0.02, 0.03))
                n = int((w - 0.3) / 0.6)
                for i in range(n):
                    for j in range(3):
                        x, y = s + 0.5 * w + (i - 0.5 * (n - 1)) * 0.6, y0 + f + 0.85 + 1.1 * j
                        p.box(x - 0.17, x + 0.17, y - 0.40, y + 0.40, 0, 0.36, 0.02, STEEL, tone=-0.04)
                        p.box(x - 0.11, x + 0.11, y - 0.34, y + 0.34, 0, 0.364, 0.0, DARK if r.random() < 0.2 else GLASS)
        elif kind == "boxes":
            panels(p, x0, x1, y0, y1, 0.0, 1.6)
            for i, j in r.sample([(i, j) for i in range(2) for j in range(2)], 3):
                w, h = r.uniform(1.8, 3.6), r.uniform(1.4, 3.4)
                x, y, out = x0 + 4.0 * i + r.uniform(0.1, 3.9 - w), y0 + 4.0 * j + r.uniform(0.1, 3.9 - h), r.uniform(0.35, 0.8)
                p.box(x, x + w, y, y + h, 0, out, 0.05, PAINT, tone=r.gauss(0, 0.05))
                p.box(x + 0.14, x + w - 0.14, y + 0.14, y + h - 0.14, 0, out + 0.04, 0.025, PAINT, tone=r.gauss(0, 0.04))
                if r.random() < 0.6:
                    p.frame(x + 0.22, x + w - 0.22, y + 0.24, y + 0.30 + 0.4 * h, 0.06, out - 0.1, out + 0.15, 0.02, STEEL)
                    p.slats(x + 0.28, x + w - 0.28, y + 0.30, y + 0.24 + 0.4 * h, out + 0.13, 0.16, 0.09, STEEL, tone=-0.06)
        elif kind == "works":
            panels(p, x0, x1, y0, y0 + 2.2, 0.0, 1.4)
            works(p, x0 + 0.1, x1 - 0.1, y0 + 2.3, y1 - 0.1, 0.0)
        else:
            w = 3.2
            s = x0 + 2.7
            panels(p, x0, s, y0, y1, 0.0, 1.5), panels(p, s + w, x1, y0, y1, 0.0, 1.5)
            risers(p, s, s + w, y0, y1, 0.0)
    return p


# ---------------------------------------------------------------- 36: shells

def coque(side, seed):
    """Sixteen cases of 10 m: belts of long plates, a groove of small lights at the foot of each."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.30, DARK)
    for k in range(16):
        x0, y0 = 10.0 * (k % 4), 10.0 * (k // 4)
        for lo, hi, least in ((0.58, 2.7, 1.8), (2.7, 6.7, 3.0), (6.7, 9.98, 2.4)):
            # Plates lapped like scales, each course over the one below; their ends lean, all one way.
            lean, tall = r.choice((-0.34, 0.0, 0.0, 0.34)) * (hi - lo), hi - lo
            x, n = x0, 0
            widths = parts(r, 10.0, least, 8.0, 0.1)
            z = 0.0
            for w in widths:
                s, e = (0.0 if n == 0 else 0.5 * lean), (0.0 if n == len(widths) - 1 else 0.5 * lean)
                n += 1
                a, b, c, d = x + 0.014, x + w - 0.014, y0 + lo + 0.012, y0 + hi - 0.012
                tone, q, kind = r.gauss(0, 0.024) + (0.06 if r.random() < 0.06 else 0.0), r.random(), PAINT
                p.prism([(a - s, c), (b - e, c), (b + e, d), (a + s, d)], -1.0, z + r.uniform(-0.006, 0.006), 0.022, kind, tone=tone, tilt=(0.0, -0.028))
                a, b = a + abs(s), b - abs(e)
                x += w
                if b - a < 1.3:
                    continue
                z1 = z + 0.02
                if q < 0.26:
                    # A long inner plate, round at the ends.
                    u = r.uniform(0.25, 0.45) * tall
                    m = 0.5 * (c + d)
                    p.soft(a + 0.3, b - 0.3, m - u - 0.05, m + u + 0.05, -0.1, z1 + 0.035, u, 0.02, kind, tone=tone - 0.03, seg=10)
                    p.soft(a + 0.37, b - 0.37, m - u + 0.02, m + u - 0.02, -0.1, z1 + 0.07, u, 0.03, kind, tone=tone + 0.01, seg=10)
                elif q < 0.40:
                    m = max(round((b - a) / 0.7), 2)
                    for i in range(1, m):
                        o = a + (b - a) * i / m
                        p.soft(o - 0.09, o + 0.09, c + 0.28, d - 0.28, -0.1, z1 + 0.13, 0.085, 0.04, kind, tone=tone)
                elif q < 0.50:
                    o = a + r.uniform(0.2, max(0.21, b - a - 2.6))
                    e = min(o + 2.4, b - 0.2)
                    p.frame(o - 0.08, e + 0.08, c + 0.40, d - 0.40, 0.08, -0.1, z1 + 0.16, 0.025, STEEL)
                    p.slats(o, e, c + 0.48, d - 0.48, z1 + 0.14, 0.2, 0.12, STEEL, r.random() < 0.4, tone=-0.06)
                elif q < 0.55 and tall > 3.0:
                    works(p, a + 0.4, min(b - 0.4, a + 4.4), c + 0.5, d - 0.5, z1 + 0.04)
                elif q < 0.66:
                    o, e = r.uniform(a + 0.65, b - 0.65), 0.5 * (c + d)
                    p.disc(o, e, 0.60, -0.1, z1 + 0.05, 0.03, STEEL, n=32)
                    p.disc(o, e, 0.50, -0.1, z1 + 0.09, 0.03, kind, n=32, tone=tone - 0.02)
                    p.soft(o - 0.17, o + 0.17, e - 0.035, e + 0.035, 0, z1 + 0.13, 0.03, 0.01, STEEL)
                elif q < 0.80:
                    p.bolts(a + 0.13, b - 0.13, c + 0.13, d - 0.13, z1, 0.45, 0.022)
        for i in range(16):
            x = x0 + (i + 0.5) * 0.625
            if r.random() < 0.80:
                p.soft(x - 0.19, x + 0.19, y0 + 0.14, y0 + 0.31, -1.0, -0.17, 0.04, 0.01, GLASS, own=r.random())
    for k in range(4):
        y = 10.0 * k
        p.run(y + 0.0, y + 0.09, -1.0, 0.02, 0.02, STEEL)
        p.rail([(y + 0.36, -1.0), (y + 0.36, 0.10), (y + 0.40, 0.15), (y + 0.50, 0.15), (y + 0.56, 0.06), (y + 0.56, -1.0)][::-1], 0, side, STEEL, caps=False, tone=0.02)
    return p


# ---------------------------------------------------------------- 34: roofs

def cover(p, x0, x1, y0, y1, z, depth=0):
    """A roof in plates, and all that was put on it since."""
    r = p.r
    w, h = x1 - x0, y1 - y0
    if max(w, h) > 3.4 and (depth < 3 or max(w, h) > 7 or r.random() < 0.6):
        c = round(r.uniform(0.30, 0.70) * max(w, h) / 0.25) * 0.25
        if depth == 1:
            # Terraces: whole stretches a step up or down.
            z += r.choice((0.0, 0.0, 0.0, 0.35, 0.7, -0.35))
        if w > h * r.uniform(0.75, 1.3):
            cover(p, x0, x0 + c, y0, y1, z, depth + 1), cover(p, x0 + c, x1, y0, y1, z, depth + 1)
        else:
            cover(p, x0, x1, y0, y0 + c, z, depth + 1), cover(p, x0, x1, y0 + c, y1, z, depth + 1)
        return
    g, q, t = 0.03, r.random(), r.gauss(0, 0.045) + (0.07 if r.random() < 0.06 else 0.0)
    out = z + r.choice((0.0, 0.0, 0.0, 0.05, 0.12))
    small, up = min(w, h), h > w
    a, b, c, d = x0 + g, x1 - g, y0 + g, y1 - g
    if q < 0.09 and small > 2.0:
        # A well under crossed bars.
        p.frame(a, b, c, d, 0.35, -2.0, out + 0.30, 0.05, CONCRETE, tone=t + 0.02)
        p.box(a, b, c, d, -2.0, out - 1.1, 0.0, DARK)
        n = max(round((h if up else w) / 1.2), 1)
        for i in range(1, n):
            s = (y0 + h * i / n) if up else (x0 + w * i / n)
            p.box(*((a, b, s - 0.05, s + 0.05) if up else (s - 0.05, s + 0.05, c, d)), -2.0, out + 0.12, 0.02, STEEL)
        m = 0.5 * (x0 + x1) if up else 0.5 * (y0 + y1)
        p.box(*((m - 0.07, m + 0.07, c, d) if up else (a, b, m - 0.07, m + 0.07)), -2.0, out + 0.16, 0.02, STEEL)
    elif q < 0.145 and small > 1.6:
        # Glass over the hall below, in ridges.
        p.box(a, b, c, d, -2.0, out + 0.10, 0.04, CONCRETE, tone=t)
        p.frame(a + 0.25, b - 0.25, c + 0.25, d - 0.25, 0.10, out - 0.2, out + 0.42, 0.03, STEEL)
        n = max(round(((h if up else w) - 0.7) / 0.95), 1)
        own = r.random()
        for i in range(n):
            s, e = [(c if up else a) + 0.35 + ((h if up else w) - 2 * g - 0.7) * (i + f) / n for f in (0.02, 0.98)]
            if r.random() < 0.25:
                own = r.random()
            f = (a + 0.36, b - 0.36, s, e) if up else (s, e, c + 0.36, d - 0.36)
            # (Each ridge has two slopes, their panes crossed by thin bars.)
            m, blind = 0.5 * (s + e), r.random() < 0.16
            for g_, tilt in ((((s, m), 0.45)), ((m, e), -0.45)):
                f = (a + 0.36, b - 0.36, *g_) if up else (*g_, c + 0.36, d - 0.36)
                p.box(*f, out - 0.2, out + 0.36, 0.0, STEEL if blind else GLASS, own=own, tone=-0.06 if blind else 0.0, tilt=(0.0, tilt) if up else (tilt, 0.0))
            p.box(*((a + 0.36, b - 0.36, m - 0.04, m + 0.04) if up else (m - 0.04, m + 0.04, c + 0.36, d - 0.36)), out, out + 0.50, 0.015, STEEL)
            for i_ in range(1, max(round((w if up else h) / 1.1), 1)):
                u = (x0 + w * i_ / max(round(w / 1.1), 1)) if up else (y0 + h * i_ / max(round(h / 1.1), 1))
                p.box(*((u - 0.03, u + 0.03, s, e) if up else (s, e, u - 0.03, u + 0.03)), out, out + 0.45, 0.01, STEEL)
    elif q < 0.27:
        # Vents in rows.
        p.box(a, b, c, d, -2.0, out, 0.03, CONCRETE, tone=t)
        nx, ny = max(int((w - 0.5) / 1.35), 1), max(int((h - 0.5) / 1.35), 1)
        for i in range(nx):
            for j in range(ny):
                if r.random() < 0.80:
                    x, y, s = x0 + w * (i + 0.5) / nx, y0 + h * (j + 0.5) / ny, 0.44
                    top = out + r.choice((0.22, 0.30, 0.45))
                    if r.random() < 0.3:
                        p.disc(x, y, s, out - 0.1, top, 0.04, STEEL, n=24)
                        p.disc(x, y, s - 0.08, out, top + 0.005, 0.0, DARK, n=24)
                        for m in range(5):
                            f = 2 * math.pi * (m + r.random() * 0.2) / 5
                            p.prism([(x, y), (x + 0.33 * math.cos(f), y + 0.33 * math.sin(f)), (x + 0.33 * math.cos(f + 0.8), y + 0.33 * math.sin(f + 0.8))], out, top + 0.02, 0.01, STEEL, tone=-0.04)
                        p.disc(x, y, 0.09, out, top + 0.05, 0.02, STEEL, n=12)
                    else:
                        p.box(x - s, x + s, y - s, y + s, out - 0.1, top, 0.04, STEEL, tone=r.uniform(-0.05, 0.05))
                        p.slats(x - s + 0.09, x + s - 0.09, y - s + 0.09, y + s - 0.09, top + 0.05, 0.13, 0.05, STEEL, r.random() < 0.5)
    elif q < 0.37 and small > 1.4:
        # Sunk, pipes crossing.
        p.frame(a, b, c, d, 0.20, -2.0, out + 0.06, 0.04, CONCRETE, tone=t)
        p.box(a, b, c, d, -2.0, out - 0.55, 0.0, CONCRETE, tone=-0.12)
        s, e = (x0, x1) if up else (y0, y1)
        x = s + 0.35
        while x < e - 0.5:
            u = min(r.choice((0.08, 0.12, 0.18, 0.28)), 0.5 * (e - 0.35 - x))
            x += u
            lo, hi, f = (c + 0.1, d - 0.1, out - 0.50 + u) if up else (a + 0.1, b - 0.1, out - 0.50 + u)
            p.flanged([(x, lo, f), (x, hi, f)] if up else [(lo, x, f), (hi, x, f)], u, out - 0.55, 2.2, r.choice((STEEL, STEEL, PAINT, BRONZE)), r.uniform(-0.08, 0.10))
            x += u + r.uniform(0.04, 0.22)
    elif q < 0.46 and small > 1.4:
        # A low shed.
        out += r.uniform(0.35, 0.9)
        p.box(a + 0.15, b - 0.15, c + 0.15, d - 0.15, -2.0, out, 0.06, PAINT, tone=t)
        p.box(a, b, c, d, -2.0, z, 0.03, CONCRETE, tone=t - 0.03)
        if small > 2.0:
            p.box(a + 0.40, b - 0.40, c + 0.40, d - 0.40, 0, out + 0.05, 0.03, PAINT, tone=t + 0.02)
            x, y = r.uniform(a + 0.95, b - 0.95), r.uniform(c + 0.95, d - 0.95)
            p.disc(x, y, 0.40, 0, out + 0.14, 0.04, STEEL, n=28)
            p.disc(x, y, 0.32, 0, out + 0.18, 0.04, PAINT, n=28)
    else:
        p.box(a, b, c, d, -2.0, out, 0.03, CONCRETE, tone=t)
        f = r.random()
        if f < 0.16 and small > 1.2:
            m = 0.18
            p.box(a + m, b - m, c + m, d - m, 0, out + 0.045, 0.02, STEEL, tone=t * 0.5)
            p.bolts(a + m + 0.12, b - m - 0.12, c + m + 0.12, d - m - 0.12, out + 0.045, 0.6, 0.035)
        elif f < 0.30 and small > 2.0:
            # Paint, for whoever lands there or must not step there.
            m = 0.28
            p.frame(a + m, b - m, c + m, d - m, 0.12, out - 0.1, out + 0.0025, 0.0, PAINT, tone=0.26)
        elif f < 0.37 and small > 2.6:
            x, y, s = 0.5 * (x0 + x1), 0.5 * (y0 + y1), 0.40 * small
            p.disc(x, y, s, out - 0.1, out + 0.002, 0.0, PAINT, n=48, tone=0.26)
            p.disc(x, y, s - 0.12, out - 0.1, out + 0.004, 0.0, CONCRETE, n=48, tone=t)
        elif f < 0.48 and small > 1.2:
            x, y = r.uniform(a + 0.55, b - 0.55), r.uniform(c + 0.55, d - 0.55)
            p.soft(x - 0.42, x + 0.42, y - 0.42, y + 0.42, out - 0.1, out + 0.10, 0.08, 0.03, STEEL)
            p.soft(x - 0.34, x + 0.34, y - 0.34, y + 0.34, out - 0.1, out + 0.13, 0.06, 0.02, PAINT, tone=-0.02)
            p.box(x - 0.10, x + 0.10, y + 0.18, y + 0.24, 0, out + 0.17, 0.01, STEEL)


def toits(side, seed):
    """Nine cases of 16 m, a gutter round each."""
    p = Panel(side, seed)
    r = p.r
    p.ground(-0.14, MORTAR)
    for k in range(9):
        x0, y0, e = 16.0 * (k % 3) + 0.07, 16.0 * (k // 3) + 0.07, 15.86
        cover(p, x0, x0 + e, y0, y0 + e, 0.0)
        # A duct or two over the plates, elbows and all.
        for _ in range(r.choice((0, 1, 1))):
            w, h = r.uniform(0.28, 0.45), r.uniform(1.1, 1.35)
            x, y, s = r.uniform(x0 + 2, x0 + e - 2), r.uniform(y0 + 1.5, y0 + 5), r.uniform(5, 9.5)
            x2 = min(max(x + r.choice((-4.5, -3, 3, 4.5)), x0 + 1), x0 + e - 1)
            t = r.uniform(-0.05, 0.06)
            for h, a in ((h, (x - w, x + w, y, y + s - 2 * w - 0.01)), (h + 0.03, (min(x, x2) - w, max(x, x2) + w, y + s - 2 * w, y + s))):
                p.box(*a, -0.3, h, 0.05, STEEL, tone=t)
                long = a[1] - a[0] > a[3] - a[2]
                n = max(int((a[1] - a[0] if long else a[3] - a[2]) / 1.5), 1)
                for i in range(n):
                    f = (i + 0.5) / n
                    if long:
                        q = a[0] + f * (a[1] - a[0])
                        p.box(q - 0.05, q + 0.05, a[2] - 0.05, a[3] + 0.05, -0.3, h + 0.05, 0.02, STEEL, tone=t + 0.03)
                    else:
                        q = a[2] + f * (a[3] - a[2])
                        p.box(a[0] - 0.05, a[1] + 0.05, q - 0.05, q + 0.05, -0.3, h + 0.05, 0.02, STEEL, tone=t + 0.03)
    return p


# ---------------------------------------------------------------- 41 : ce qu'on accroche aux murs

def equipements(side, seed):
    """Seize cases de 4 m d'appareils posés sur un mur nu (z = 0), que le programme sème sur les façades. Cases 0 à 4 : la même
    descente de gaines et de tuyaux, qui se suit d'étage en étage, avec sa fin en haut (3) et en bas (4). Les autres tiennent seules."""
    p = Panel(side, seed)
    r = p.r
    p.ground(0.0, CONCRETE)
    tubes = ((2.25, 0.11, STEEL), (2.60, 0.075, BRONZE), (2.86, 0.055, STEEL), (3.06, 0.055, DARK))

    def gaine(x, y0, y1, t=0.0):
        """Une gaine en caissons, ses brides, ses cornières."""
        n = max(round((y1 - y0) / 1.0), 1)
        h = (y1 - y0) / n
        for i in range(n):
            p.box(x + 0.98, x + 1.72, y0 + h * i + 0.02, y0 + h * (i + 1) - 0.02, 0, 0.44, 0.05, STEEL, tone=t + r.gauss(0.05, 0.02))
            p.box(x + 0.93, x + 1.77, y0 + h * i - 0.035, y0 + h * i + 0.035, 0, 0.49, 0.015, STEEL, tone=t)

    def appareil(x, y, w, h, z=0.55):
        """Un climatiseur : son coffre, sa grille carrée, ses pattes, son tuyau."""
        t = r.gauss(0.08, 0.03)
        for a in (x + 0.12, x + w - 0.20):
            p.box(a, a + 0.08, y - 0.16, y + 0.02, 0, z + 0.03, 0.01, DARK, tone=0.05)
        p.soft(x, x + w, y, y + h, 0, z, 0.05, 0.04, PAINT, tone=t)
        g = min(h - 0.18, w * 0.62)
        p.frame(x + 0.08, x + 0.08 + g, y + 0.09, y + h - 0.09, 0.035, z - 0.1, z + 0.035, 0.01, STEEL, tone=-0.05)
        p.slats(x + 0.115, x + 0.045 + g, y + 0.125, y + h - 0.125, z + 0.012, 0.075, 0.05, STEEL, tone=-0.08)
        p.box(x + 0.18 + g, x + w - 0.08, y + 0.5 * h, y + h - 0.12, z - 0.1, z + 0.012, 0.01, PAINT, tone=t - 0.05)
        p.pipe([(x + w - 0.10, y + 0.12, z - 0.2), (x + w + 0.10, y + 0.12, z - 0.2), (x + w + 0.10, y - 0.25, 0.06), (x + w + 0.10, y - 0.42, 0.05)], 0.028, DARK, tone=0.1)

    def coffret(x, y, w, h, z=0.22):
        t = r.gauss(0.03, 0.05)
        p.box(x, x + w, y, y + h, 0, z, 0.02, PAINT, tone=t)
        p.box(x + 0.04, x + w - 0.04, y + 0.04, y + h - 0.04, z - 0.05, z + 0.022, 0.012, PAINT, tone=t + 0.03)
        p.box(x + w - 0.13, x + w - 0.09, y + 0.42 * h, y + 0.58 * h, z, z + 0.055, 0.01, DARK)
        p.box(x - 0.03, x + w + 0.03, y + h, y + h + 0.035, 0, z + 0.07, 0.01, STEEL)

    def ventelles(x, y, w, h, z=0.16):
        p.frame(x, x + w, y, y + h, 0.09, 0, z, 0.02, STEEL, tone=r.gauss(0, 0.03))
        p.box(x + 0.08, x + w - 0.08, y + 0.08, y + h - 0.08, 0, 0.03, 0.0, DARK, tone=-0.08)
        n = max(round((h - 0.18) / 0.15), 1)
        for i in range(n):
            c = y + 0.10 + (h - 0.20) * i / n
            p.rail([(c, 0.03), (c, z - 0.01), (c + 0.03, z), (c + 0.115, 0.05), (c + 0.115, 0.03)][::-1], x + 0.08, x + w - 0.08, STEEL, tone=r.gauss(-0.02, 0.02))

    for k in range(16):
        x, y = 4.0 * (k % 4), 4.0 * (k // 4)
        if k < 5:
            haut, bas = 4.0 if k != 3 else 2.6, 0.0 if k != 4 else 1.4
            gaine(x, y + bas, y + haut)
            for q, rayon, quoi in tubes:
                a, b, z = y + bas + (q - 2.2 if bas else 0), y + haut - (q - 2.2 if haut < 4 else 0), 0.16 + rayon
                chemin = [(x + q, a, z), (x + q, b, z)]
                if haut < 4:
                    chemin += [(x + q, b + 0.35, z), (x + q, b + 0.35, -0.3)]
                if bas:
                    chemin = [(x + q, a - 0.35, -0.3), (x + q, a - 0.35, z)] + chemin
                p.pipe(chemin, rayon, quoi, tone=r.gauss(0.03, 0.04), caps=False)
            # (Aux mêmes hauteurs dans toutes : les colliers.)
            for c in (0.95, 2.55):
                if bas - 0.1 < c < haut:
                    p.box(x + 2.05, x + 3.22, y + c, y + c + 0.09, 0, 0.13, 0.01, DARK, tone=0.1)
                    for q, rayon, _ in tubes:
                        p.box(x + q - 1.3 * rayon, x + q + 1.3 * rayon, y + c, y + c + 0.09, 0.1, 0.17 + 2.15 * rayon, 0.02, STEEL, tone=0.04)
            if haut < 4:
                p.box(x + 0.90, x + 1.80, y + haut - 0.02, y + haut + 0.42, 0, 0.56, 0.10, STEEL, tone=0.04)
            if bas:
                p.prism([(x + 0.90, y + bas - 0.5), (x + 1.80, y + bas - 0.5), (x + 1.80, y + bas + 0.02), (x + 0.90, y + bas + 0.02)], 0, 0.55, 0.08, STEEL, tone=0.02)
            if k == 1:
                coffret(x + 0.28, y + 1.6, 0.50, 0.85)
                p.box(x + 2.02, x + 2.48, y + 1.45, y + 1.95, 0, 0.50, 0.04, STEEL, tone=0.08)
                p.box(x + 1.08, x + 1.62, y + 1.25, y + 1.75, 0.3, 0.475, 0.015, STEEL, tone=-0.04)
            if k == 2:
                p.pipe([(x + 2.25, y + 3.3, 0.27), (x + 3.62, y + 3.3, 0.27), (x + 3.62, y + 3.3, -0.2)], 0.09, STEEL, tone=0.06)
                p.disc(x + 2.60, y + 1.75, 0.15, 0.30, 0.36, 0.02, PAINT, tone=-0.1)
                ventelles(x + 0.20, y + 0.6, 0.62, 1.5, 0.12)
        elif k == 5:
            appareil(x + 0.55, y + 0.75, 1.15, 0.85), appareil(x + 2.15, y + 0.75, 1.15, 0.85), appareil(x + 1.30, y + 2.35, 1.35, 0.95, 0.62)
        elif k == 6:
            ventelles(x + 0.5, y + 0.6, 3.0, 2.7, 0.22)
        elif k == 7:
            for a, b in ((0.45, 0.6), (2.05, 0.6), (0.45, 2.1), (2.05, 2.1)):
                appareil(x + a, y + b, 1.2, 0.8, 0.46)
        elif k == 8:
            # Une échelle à crinoline carrée, sa trappe.
            for a in (1.0, 1.52):
                p.pipe([(x + a, y + 0.35, 0.25), (x + a, y + 3.65, 0.25)], 0.03, STEEL, tone=0.1)
                for c in (0.6, 2.0, 3.4):
                    p.box(x + a - 0.03, x + a + 0.03, y + c, y + c + 0.05, 0, 0.27, 0.01, STEEL)
            for i in range(11):
                p.pipe([(x + 1.0, y + 0.5 + 0.29 * i, 0.25), (x + 1.52, y + 0.5 + 0.29 * i, 0.25)], 0.018, STEEL, tone=0.12, n=8)
            p.frame(x + 2.2, x + 3.4, y + 0.9, y + 3.0, 0.10, 0, 0.12, 0.02, STEEL)
            p.box(x + 2.3, x + 3.3, y + 1.0, y + 2.9, 0, 0.07, 0.02, PAINT, tone=0.05)
            p.bolts(x + 2.42, x + 3.18, y + 1.12, y + 2.78, 0.07, 0.55, 0.025)
        elif k == 9:
            coffret(x + 0.5, y + 1.9, 0.8, 1.2, 0.30), coffret(x + 1.6, y + 2.2, 0.55, 0.75), coffret(x + 2.5, y + 1.7, 0.95, 1.5, 0.34)
            for a, b in ((0.7, 1.9), (0.85, 1.9), (1.8, 2.2), (2.8, 1.7), (3.1, 1.7)):
                p.pipe([(x + a, y + b, 0.07), (x + a, y + 0.5 + 0.25 * r.random(), 0.07), (x + a, y + 0.45, -0.2)], 0.035, DARK, tone=0.14)
        elif k == 10:
            # Une passerelle de service : dalle, consoles, garde-corps devant sa porte.
            p.box(x + 1.35, x + 2.35, y + 0.95, y + 3.1, 0, 0.05, 0.01, PAINT, tone=-0.06)
            p.frame(x + 1.25, x + 2.45, y + 0.9, y + 3.2, 0.10, 0, 0.13, 0.02, STEEL)
            p.box(x + 0.4, x + 3.6, y + 0.78, y + 0.93, 0, 0.85, 0.02, STEEL, tone=0.02)
            for a in (0.55, 2.0, 3.35):
                p.box(x + a, x + a + 0.10, y + 0.38, y + 0.80, 0, 0.55, 0.05, STEEL, tone=-0.04)
            for c in (1.35, 1.90):
                p.pipe([(x + 0.45, y + c, 0.80), (x + 3.55, y + c, 0.80)], 0.028, STEEL, tone=0.14)
            for i in range(8):
                p.box(x + 0.43 + 0.44 * i, x + 0.47 + 0.44 * i, y + 0.93, y + 1.92, 0.76, 0.82, 0.005, STEEL, tone=0.1)
        elif k == 11:
            # Une grosse centrale d'air.
            p.soft(x + 0.45, x + 3.5, y + 0.8, y + 2.9, 0, 0.70, 0.08, 0.06, PAINT, tone=0.06)
            for a in (0.6, 2.05):
                p.frame(x + a, x + a + 1.28, y + 1.0, y + 2.7, 0.06, 0.5, 0.75, 0.015, STEEL)
                p.slats(x + a + 0.06, x + a + 1.22, y + 1.06, y + 2.64, 0.72, 0.13, 0.12, STEEL, tone=-0.05)
            p.box(x + 1.5, x + 2.4, y + 2.88, y + 3.5, 0, 0.45, 0.05, STEEL, tone=0.03)
        elif k == 12:
            for a, b, h in ((0.7, 1.0, 1.6), (1.35, 0.8, 2.1), (2.0, 1.1, 1.4)):
                p.box(x + a, x + a + 0.38, y + b, y + b + h, 0.18, 0.36, 0.05, PAINT, tone=0.14)
                for c in (0.25, h - 0.3):
                    p.box(x + a + 0.12, x + a + 0.26, y + b + c, y + b + c + 0.1, 0, 0.2, 0.01, DARK, tone=0.05)
            coffret(x + 2.75, y + 1.2, 0.6, 0.9)
            p.pipe([(x + 0.9, y + 1.0, 0.1), (x + 0.9, y + 0.55, 0.08), (x + 3.0, y + 0.55, 0.08), (x + 3.0, y + 1.2, 0.08)], 0.03, DARK, tone=0.12)
        elif k == 13:
            ventelles(x + 0.4, y + 2.5, 3.2, 0.65), ventelles(x + 0.4, y + 1.0, 1.4, 0.65), ventelles(x + 2.2, y + 1.0, 1.4, 0.65)
        elif k == 14:
            # Des tuyaux coudés qui sortent du mur et y rentrent.
            for a, b, q in ((0.7, 3.2, 0.13), (1.1, 2.85, 0.10), (1.45, 2.55, 0.07)):
                p.flanged([(x + a, y + 0.6, -0.2), (x + a, y + 0.6, 0.12 + q), (x + a, y + b, 0.12 + q), (x + 3.3, y + b, 0.12 + q), (x + 3.3, y + b, -0.2)], q, 0.0, 1.1, STEEL, tone=r.gauss(0.05, 0.05))
            coffret(x + 2.1, y + 0.9, 1.0, 0.9)
        else:
            # Un auvent et sa goulotte, un projecteur éteint.
            p.box(x + 0.5, x + 3.5, y + 2.7, y + 2.82, 0, 0.60, 0.03, STEEL, tone=0.05)
            for a in (0.8, 1.95, 3.1):
                p.box(x + a, x + a + 0.08, y + 2.82, y + 3.2, 0, 0.35, 0.03, STEEL)
            ventelles(x + 0.8, y + 0.7, 2.4, 1.6, 0.14)
    return p


# ---------------------------------------------------------------- 42 : ce qu'on pose sur les toits

def terrasses(side, seed):
    """Seize cases de 8 m d'appareils posés sur un toit nu. Les hauteurs sont à la moitié : le programme les double."""
    p = Panel(side, seed)
    r = p.r
    p.ground(0.0, CONCRETE)

    def centrale(x, y, w, h, z, grilles=2):
        """Une centrale d'air : socle, caissons, grilles carrées, trappes."""
        t = r.gauss(0.08, 0.03)
        p.box(x - 0.12, x + w + 0.12, y - 0.12, y + h + 0.12, 0, 0.07, 0.01, CONCRETE, tone=0.05)
        n = max(round(w / 1.5), 1)
        for i in range(n):
            p.box(x + w * i / n + 0.015, x + w * (i + 1) / n - 0.015, y, y + h, 0, z, 0.05, PAINT, tone=t + r.gauss(0, 0.02))
        for i in range(grilles):
            a = x + w * (i + 0.5) / grilles
            q = 0.36 * min(h, w / grilles)
            p.frame(a - q, a + q, y + 0.5 * h - q, y + 0.5 * h + q, 0.06, z - 0.1, z + 0.09, 0.02, STEEL)
            p.slats(a - q + 0.06, a + q - 0.06, y + 0.5 * h - q + 0.06, y + 0.5 * h + q - 0.06, z + 0.05, 0.13, 0.09, STEEL, tone=-0.08)
        p.bolts(x + 0.07, x + w - 0.07, y + 0.07, y + h - 0.07, z, 0.6, 0.025)

    def gaine(points, l, z=0.42):
        """Une gaine carrée posée sur ses pieds, bridée tous les mètres et demi."""
        t = r.gauss(0.10, 0.03)
        for (a, b), (c, d) in zip(points, points[1:]):
            x0, x1, y0, y1 = min(a, c) - l, max(a, c) + l, min(b, d) - l, max(b, d) + l
            p.box(x0, x1, y0, y1, 0.08, z + r.uniform(0, 0.004), 0.05, STEEL, tone=t)
            long = x1 - x0 > y1 - y0
            n = int((max(x1 - x0, y1 - y0) - 2 * l) / 1.5)
            for i in range(1, n + 1):
                s = (x0 if long else y0) + l + 1.5 * i - 0.75
                q = (s - 0.04, s + 0.04, y0 - 0.05, y1 + 0.05) if long else (x0 - 0.05, x1 + 0.05, s - 0.04, s + 0.04)
                p.box(*q, 0, z + 0.04, 0.012, STEEL, tone=t - 0.05)

    def tuyaux(x0, x1, y, n, q=0.07):
        for i in range(n):
            e = q * r.choice((0.7, 1.0, 1.3))
            p.pipe([(x0, y + 0.30 * i, -0.2), (x0, y + 0.30 * i, 0.12 + e), (x1, y + 0.30 * i, 0.12 + e), (x1, y + 0.30 * i, -0.2)], e, r.choice((STEEL, STEEL, BRONZE, DARK)), tone=r.gauss(0.06, 0.05))
        for i in range(int((x1 - x0) / 1.4)):
            p.box(x0 + 0.6 + 1.4 * i, x0 + 0.72 + 1.4 * i, y - 0.18, y + 0.30 * n - 0.12, 0, 0.12, 0.01, DARK, tone=0.1)

    def verriere(x, y, w, h):
        p.frame(x, x + w, y, y + h, 0.16, 0, 0.22, 0.03, CONCRETE, tone=0.05)
        own, n = r.random(), max(round(w / 0.9), 1)
        p.box(x + 0.15, x + w - 0.15, y + 0.15, y + h - 0.15, 0, 0.17, 0.0, GLASS, own=own)
        for i in range(1, n):
            p.box(x + w * i / n - 0.035, x + w * i / n + 0.035, y + 0.1, y + h - 0.1, 0, 0.24, 0.012, STEEL)
        p.box(x + 0.1, x + w - 0.1, y + 0.5 * h - 0.05, y + 0.5 * h + 0.05, 0, 0.27, 0.02, STEEL)

    def souche(x, y, q=0.32, z=0.30):
        p.box(x - q, x + q, y - q, y + q, 0, z, 0.03, STEEL, tone=0.02)
        p.box(x - 1.3 * q, x + 1.3 * q, y - 1.3 * q, y + 1.3 * q, z + 0.02, z + 0.10, 0.04, STEEL, tone=r.gauss(0.08, 0.04))

    for k in range(16):
        x, y = 8.0 * (k % 4), 8.0 * (k // 4)
        if k == 0:
            centrale(x + 1.2, y + 2.4, 5.4, 2.7, 0.80, 2), gaine([(x + 2.2, y + 6.8), (x + 2.2, y + 5.2)], 0.45, 0.5), tuyaux(x + 3.6, x + 6.6, y + 5.8, 3)
        elif k == 1:
            centrale(x + 0.9, y + 0.9, 2.6, 2.2, 0.62, 1), centrale(x + 4.4, y + 0.9, 2.6, 2.2, 0.62, 1)
            gaine([(x + 2.2, y + 3.5), (x + 2.2, y + 6.4), (x + 6.6, y + 6.4)], 0.38), souche(x + 5.4, y + 4.6)
        elif k == 2:
            verriere(x + 1.0, y + 1.0, 6.0, 2.6), verriere(x + 1.0, y + 4.4, 6.0, 2.6)
        elif k == 3:
            gaine([(x + 1.0, y + 1.0), (x + 1.0, y + 4.0), (x + 6.9, y + 4.0), (x + 6.9, y + 7.0)], 0.42, 0.55), tuyaux(x + 2.2, x + 5.6, y + 1.2, 4), souche(x + 2.4, y + 6.0), souche(x + 4.0, y + 6.0)
        elif k == 4:
            # Deux réservoirs à pans coupés, leurs cerces, leur échelle.
            for a in (1.2, 4.4):
                c, d, e = x + a, y + 2.0, 0.55
                pan = lambda g: [(c + e + g, d + g), (c + 2.5 - e - g, d + g), (c + 2.5 - g, d + e + g), (c + 2.5 - g, d + 3.4 - e - g), (c + 2.5 - e - g, d + 3.4 - g), (c + e + g, d + 3.4 - g), (c + g, d + 3.4 - e - g), (c + g, d + e + g)]
                p.prism(pan(0.0), 0, 0.74, 0.10, PAINT, tone=0.10)
                p.prism(pan(0.35), 0.7, 0.80, 0.04, PAINT, tone=0.05)
                p.box(c + 0.95, c + 1.55, d + 1.4, d + 2.0, 0.7, 0.88, 0.03, STEEL)
            tuyaux(x + 1.6, x + 6.6, y + 1.0, 2)
        elif k == 5:
            tuyaux(x + 0.8, x + 7.2, y + 1.6, 6, 0.09), tuyaux(x + 0.8, x + 5.0, y + 5.0, 3), souche(x + 6.4, y + 5.6, 0.45)
        elif k == 6:
            # L'édicule de l'escalier, sa porte, ses lampes éteintes.
            p.box(x + 1.4, x + 4.8, y + 2.0, y + 5.6, 0, 0.88, 0.05, CONCRETE, tone=0.04)
            p.frame(x + 1.3, x + 4.9, y + 1.9, y + 5.7, 0.22, 0.6, 0.90, 0.03, STEEL, tone=0.02)
            souche(x + 6.2, y + 2.6), souche(x + 6.2, y + 4.2), souche(x + 6.2, y + 5.8)
        elif k == 7:
            for i in range(3):
                for j in range(3):
                    souche(x + 1.6 + 2.4 * i, y + 1.6 + 2.4 * j, r.choice((0.3, 0.42)), r.choice((0.25, 0.4)))
        elif k == 8:
            for j in range(4):
                for i in range(4):
                    a, b = x + 0.9 + 1.6 * i, y + 0.9 + 1.65 * j
                    p.box(a, a + 1.5, b, b + 1.05, 0.05, 0.24, 0.015, DARK, tilt=(0, 0.16), tone=0.0, rough=-0.45)
                    p.box(a + 0.73, a + 0.77, b + 0.02, b + 1.03, 0.1, 0.255, 0.005, STEEL, tilt=(0, 0.16))
        elif k == 9:
            for i in range(4):
                a = x + 1.0 + 1.55 * i
                p.box(a, a + 1.3, y + 1.4, y + 2.5, 0, 0.72, 0.04, PAINT, tone=r.gauss(0.05, 0.05))
                p.box(a + 0.1, a + 1.2, y + 1.5, y + 2.4, 0.6, 0.745, 0.02, PAINT, tone=r.gauss(0.05, 0.05))
            for q in (3.4, 5.6):
                p.box(x + 0.8, x + 7.2, y + q, y + q + 0.5, 0, 0.16, 0.02, STEEL, tone=0.05)
                for i in range(16):
                    p.box(x + 0.9 + 0.4 * i, x + 0.97 + 0.4 * i, y + q + 0.05, y + q + 0.45, 0.1, 0.18, 0.005, DARK)
        elif k == 10:
            for a in (0.9, 4.2):
                for b in (0.9, 4.2):
                    centrale(x + a, y + b, 2.8, 2.8, 0.82, 1)
        elif k == 11:
            p.box(x + 2.2, x + 5.8, y + 2.2, y + 5.8, 0, 0.35, 0.04, CONCRETE, tone=0.03)
            for a, b in ((2.8, 2.8), (4.6, 2.8), (2.8, 4.6), (4.6, 4.6)):
                p.box(x + a, x + a + 0.55, y + b, y + b + 0.55, 0.3, 0.88, 0.06, PAINT, tone=0.14)
            for a, b, c, d in ((2.2, 2.2, 0.8, 0.8), (5.8, 2.2, 7.2, 0.8), (2.2, 5.8, 0.8, 7.2), (5.8, 5.8, 7.2, 7.2)):
                p.pipe([(x + a, y + b, 0.33), (x + c, y + d, 0.02)], 0.03, STEEL, tone=0.1)
        elif k == 12:
            # Une passerelle de caillebotis entre ses garde-corps.
            p.box(x + 0.6, x + 7.4, y + 3.2, y + 4.8, 0, 0.14, 0.01, DARK)
            for i in range(27):
                p.box(x + 0.65 + 0.25 * i, x + 0.72 + 0.25 * i, y + 3.22, y + 4.78, 0.1, 0.19, 0.004, STEEL, tone=0.05)
            for b in (3.15, 4.85):
                p.pipe([(x + 0.6, y + b, 0.55), (x + 7.4, y + b, 0.55)], 0.04, STEEL, tone=0.14)
                for i in range(5):
                    p.box(x + 0.6 + 1.67 * i, x + 0.68 + 1.67 * i, y + b - 0.04, y + b + 0.04, 0, 0.55, 0.01, STEEL, tone=0.08)
            souche(x + 2.0, y + 1.6), souche(x + 5.6, y + 6.4), tuyaux(x + 3.4, x + 7.0, y + 1.2, 3)
        elif k == 13:
            p.box(x + 1.0, x + 7.0, y + 1.0, y + 7.0, 0, 0.18, 0.04, CONCRETE, tone=0.06)
            for a, b in ((1.5, 1.5), (4.4, 1.5), (1.5, 4.4)):
                p.frame(x + a, x + a + 2.1, y + b, y + b + 2.1, 0.12, 0.1, 0.30, 0.02, STEEL)
                p.box(x + a + 0.12, x + a + 1.98, y + b + 0.12, y + b + 1.98, 0.1, 0.24, 0.02, PAINT, tone=0.02)
            centrale(x + 4.6, y + 4.6, 1.8, 1.8, 0.65, 1)
        elif k == 14:
            for i in range(11):
                a, b, w, h = x + r.uniform(0.7, 5.6), y + r.uniform(0.7, 5.8), r.uniform(0.5, 1.6), r.uniform(0.5, 1.3)
                p.box(a, a + w, b, b + h, 0, r.uniform(0.15, 0.6), 0.03, r.choice((PAINT, STEEL, CONCRETE)), tone=r.gauss(0.05, 0.08))
        else:
            verriere(x + 0.9, y + 0.9, 3.0, 6.2), centrale(x + 4.9, y + 1.0, 2.2, 3.0, 0.7, 1), gaine([(x + 6.0, y + 4.4), (x + 6.0, y + 6.8)], 0.4, 0.45)
    return p


# name: (layer, metres a side, which way the light comes from, samples)
UP, OUT = (0.0, 0.62, 0.78), (0.0, 0.0, 1.0)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "bandeaux": (3, 24.0, UP, 48),
    "toits": (4, 48.0, OUT, 48),
    "dalles": (5, 24.0, OUT, 48),
    "coque": (6, 40.0, UP, 48),
    "fonds": (9, 32.0, UP, 48),
    "equipements": (11, 16.0, UP, 64),
    "terrasses": (12, 32.0, OUT, 64),
}
# Metres of the cases, across and up, that the program shuffles (CELL in ground_city_tones.wgsl).
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "bandeaux": (8, 4), "toits": (16, 16), "coque": (10, 10), "fonds": (6.4, 32)}
