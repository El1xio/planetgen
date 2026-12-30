"""The words buildings are made of: sides of blocks, what stands on roofs, pieces of towers. A recipe
(recettes.py) is a few sentences of them; how they sound is up to the style (k.style, styles.py).
Everything is sunk a little into what bears it."""
import math
import random
from contextlib import contextmanager
from mathutils import Matrix, Vector
from kit import (BANDS, DECK, EMPTY, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, curve, grown, lerp, rect, ring, soft, square)

SINK = 0.3


# ---- On a wall (x along it, y up, z out of it) ----

def cornice(k, x0, x1, y, h, out, mat=STONE):
    """A ledge along the wall: a drip under it, its face, its planed top."""
    p = [(0.4, y), (0.4, y + h), (-out * 0.8, y + h), (-out, y + h * 0.75), (-out, y + h * 0.3), (-out * 0.5, y)] if k.near else [(0.4, y), (0.4, y + h), (-out, y + h), (-out, y)]
    m = Matrix(((0, 0, 1, x0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))
    f = [0, 0, 2, 0, 2, 0] if k.near else None
    if k.round:
        # (Its nose round, its drip hollowed.)
        nose = [(-out * (0.7 + 0.3 * math.sin(PI / 6 * j)), y + h * (0.62 + 0.38 * math.cos(PI / 6 * j))) for j in range(4)]
        p, f = p[:2] + nose + [(-out, y + h * 0.34), (-out * 0.72, y + h * 0.22), (-out * 0.5, y)], [0, 0, 2, 2, 2, 0, 2, 2, 0]
    with k.frame(m):
        k.plate(p, 0, x1 - x0, mat, mat, f)


def pier(k, x, w, out, y0, y1, mat=STONE, head=1.0):
    """A pier against the wall, its corners planed, its head sloping back into the wall."""
    a, b = x - w / 2, x + w / 2
    with k.upright():
        if not k.near:
            return k.prism(rect(a, b, -out, 0.4), y0, y1, mat, mat)
        c = min(w, out) * 0.16
        o = [(a, -out + c), (a + c, -out), (b - c, -out), (b, -out + c), (b, 0.4), (a, 0.4)]
        t = [(a, min(-0.05, -out + c + out * head)), (a + c, min(-0.05, -out + out * head)), (b - c, min(-0.05, -out + out * head)), (b, min(-0.05, -out + c + out * head)), (b, 0.4), (a, 0.4)]
        e = [2, 0, 2, 0, 0, 0]
        if k.round:
            o, e = filleted(rect(a, b, -out, 0.4), c, 3, (0, 1))
            t = [(x_, max(y_, min(-0.05, y_ + out * head))) for x_, y_ in o]
        k.loft([(o, y0), (o, y1 - out * head), (t, y1)], [mat, STONE], mat, mat, (0,), e)


def niche(k, x, w, y0, y1, deep, back=BANDS, round_=False, mat=STONE):
    """Something to cut: a recess, its back of windows."""
    if round_:
        k.arch(x, w, y0, y1, -deep, 0.6, mat, back, n=6)
    else:
        k.plate(rect(x - w / 2, x + w / 2, y0, y1), -deep, 0.6, mat, back)


def conduits(k, l, y1, seed, x0=4.0):
    """Pipes and boxes low on a wall."""
    if not k.near:
        return
    r, x = random.Random(seed), x0
    while x < l - 9:
        q = r.random()
        if q < 0.18:
            t = r.uniform(0.5, 0.8)
            y = r.uniform(y1 * 0.5, y1 - 2)
            k.pipe([(x, -1, t + 0.25), (x, y, t + 0.25), (x, y + 1, -0.5)], t, 6, TRIM)
            x += 2 * t + 0.8
        elif q < 0.45:
            w, y, h = r.uniform(3, 8), r.uniform(y1 * 0.2, y1 * 0.6), r.uniform(2.5, 5.5)
            k.box(x, x + w, y, min(y + h, y1 - 0.8), -0.4, r.uniform(0.8, 1.7), MACHINE if q < 0.5 else PLATES, TRIM)
            x += w + 1
        else:
            x += r.uniform(9, 22)


def rib_over(k, x, y0, h, rise, back, w=1.6):
    """A rib that climbs the wall, leaves it at the eaves and comes down on the roof."""
    p = [(x, y0, 1.6), (x, h - 5, 2.4), (x, h + rise * 0.55, 2.0), (x, h + rise, -back * 0.16), (x, h + rise * 0.86, -back * 0.5), (x, h + rise * 0.4, -back * 0.85), (x, h - 0.5, -back)]
    if not k.near:
        p = [p[0], p[2], p[4], p[6]]
    q = p[:1] + curve(p[1:], 9) if k.near else p
    k.beam(q, w, [2.6] + [lerp(2.6, 1.4, i / 9) for i in range(10)] if k.near else 2.0, k.style["metal"], (1, 0, 0), edge=0.12 if k.round else 0.0)


def side_rhythm(k, n, h, foot, seed, gaps=(), ribs=None):
    """A side of a block, cut in panels of unequal width between strong piers, each with its own filling
    and its belt at its own height. gaps: stretches (metres along the side) left to something else; ribs:
    how many of its piers go on over the roof."""
    r, wide, out = random.Random(seed), *k.style["pilier"]
    marks, x = [0.0], 0.0
    while x < 100:
        x += r.uniform(13, 25)
        marks.append(x)
    marks = [m * 100 / marks[-1] for m in marks]
    for a, b in gaps:
        marks = [m for m in marks if m < a - 7 or m > b + 7] + [a, b]
    marks = sorted({0.0, 100.0, *marks})
    free = range(1, len(marks) - 1)
    over = r.sample(free, min(k.style["nervures"] if ribs is None else ribs, len(free)))
    if k.far:
        return
    last = None
    with k.side(n):
        for x0, x1 in zip(marks, marks[1:]):
            if any(x0 >= a - 0.1 and x1 <= b + 0.1 for a, b in gaps):
                continue
            w = x1 - x0
            last = r.choice([q for q in k.style["panneaux"] if q != last and (q != "cleft" or w < 21) and (q not in ("loft", "screen") or w > 9)])
            panel(k, last, x0 + wide * 0.68, x1 - wide * 0.68, foot, foot + (h - foot) * r.uniform(0.38, 0.66), h - 5.5, random.Random(r.random()))
        for i, x in enumerate(marks):
            if any(a < x < b for a, b in gaps):
                continue
            if i in over and 6 < x < 94:
                rib_over(k, x, foot * 0.4 if k.near else foot, h, r.uniform(4, 8), r.uniform(8, 15))
            elif k.near or i % 3 == 0:
                pier(k, min(max(x, wide * 0.7), 100 - wide * 0.7), wide, out, -1 if k.near else foot, h - 3.2, k.style["mur"])
        runs = [(0.4, 99.6)]
        for a, b in gaps:
            runs = [q for p in runs for q in (((p[0], a), (b, p[1])) if p[0] < a and b < p[1] else (p,))]
        for a, b in runs:
            cornice(k, a, b, h - 4, 2.4, out + 0.9)
            if k.near:
                cornice(k, a, b, foot - 0.8, 2, out + 0.4)
        conduits(k, 100, foot - 1.4, seed)


def panel(k, what, a, b, foot, belt, top, r):
    """What fills a stretch of wall from a to b."""
    w, c, (low, high), metal, mur = b - a, (a + b) / 2, k.style["fonds"], k.style["metal"], k.style["mur"]
    if not k.near:
        # The large hollows and bulges only: windows are in the matter of the wall.
        if what in ("loft", "screen"):
            with k.heap("cut"):
                k.plate(rect(a + 1, b - 1, foot + 3, top), -2.6, 0.6, mur, low)
        elif what == "cleft":
            with k.heap("cut"):
                k.plate(rect(c - 2, c + 2, foot, top), -9, 0.6, metal, metal)
        elif what == "oriel":
            k.box(a + w * 0.1, b - w * 0.2, belt - 6, top - 4, -0.4, 3.2, k.style["caissons"][0], ROOF)
        return
    if what == "slots":
        n = max(2, round(w / 5.2))
        with k.heap("cut"):
            for i in range(n):
                x = a + w * (i + 0.5) / n
                niche(k, x, w / n * 0.55, foot + 2.6, belt - 1.6, 2.2, low)
                niche(k, x, w / n * 0.55, belt + 1.6, top - (i % 2) * 3, 2.2, high)
        k.box(a, b, belt - 0.6, belt + 0.7, -0.4, 1.3, mur)
        for _ in range(2):
            x, y = a + w * (r.randrange(n) + 0.5) / n, r.uniform(foot + 5, top - 8)
            k.box(x - w / n * 0.42, x + w / n * 0.42, y, y + 1, -2.6, 1.1, metal, DECK)
    elif what == "loft":
        rad = (w - 1.6) / 2
        with k.heap("cut"):
            k.arch(c, w - 1.6, foot + 2.4, top, -4.2, 0.6, mur, low, n=8)
        with k.heap("last"):
            n = max(2, round(w / 4.6))
            for i in range(n):
                t = (i + 1) / (n + 1) * 2 - 1
                k.box(c + t * rad - 0.3, c + t * rad + 0.3, foot + 2, top - rad + rad * math.sqrt(1 - t * t) + 0.3, -4.6, -3.4, metal)
            for t in (0.3, 0.62):
                y = lerp(foot + 2, top - rad, t)
                k.box(c - rad - 0.3, c + rad + 0.3, y, y + 1, -4.6, -0.7 - 1.6 * (t > 0.5), mur, DECK)
    elif what == "grid":
        nx, ny = max(2, round(w / 6)), max(2, round((top - foot) / 12))
        with k.heap("cut"):
            for i in range(nx):
                for j in range(ny):
                    if r.random() > 0.12:
                        y = foot + 2.5 + (top - foot - 3) * (j + 0.28 * (i % 2)) / ny
                        niche(k, a + w * (i + 0.5) / nx, w / nx * 0.62, y, min(y + (top - foot) / ny * 0.6, top), 1.7, low)
    elif what == "oriel":
        with k.heap("cut"):
            niche(k, a + w * 0.12, w * 0.12, foot + 3, top, 2.0, low)
            niche(k, b - w * 0.12, w * 0.12, foot + 3, top, 2.0, low)
        y = foot + r.uniform(1, 4)
        while y < top - 8:
            t = min(r.uniform(9, 17), top - y)
            d, s = r.uniform(1.8, 3.5), r.uniform(-0.08, 0.08) * w
            x0, x1 = a + w * 0.2 + s, b - w * 0.2 + s
            k.box(x0, x1, y, y + t - 1.6, -0.4, d, r.choice(k.style["caissons"]), ROOF)
            k.box(x0 - 0.5, x1 + 0.5, y - 0.8, y + 0.3, -0.4, d + 0.5, metal)
            if r.random() < 0.7:
                k.box(x0 + 0.6, x0 + (x1 - x0) * 0.4, y + 1.6, y + t * 0.55, -0.4, d + 1.2, mur, DECK)
            y += t
    elif what == "screen":
        with k.heap("cut"):
            k.plate(rect(a + 0.8, b - 0.8, foot + 3, top), -3.4, 0.6, mur, low)
        with k.heap("last"):
            n, sill = max(3, round(w / 3.5)), r.uniform(0.2, 0.5)
            for i in range(n):
                x = a + 0.8 + (w - 1.6) * (i + 0.5) / n
                k.box(x - 0.28, x + 0.28, lerp(foot + 2.6, belt, sill * i / n), top + 0.3, -2.0, 0.9, metal if i % 4 == 1 else mur)
            k.box(a + 0.4, b - 0.4, belt, belt + 1.2, -3.7, -0.4, mur, DECK)
    elif what == "cleft":
        with k.heap("cut"):
            k.plate(rect(c - 2.1, c + 2.1, foot, top), -13, 0.6, metal, metal)
            for s in (-1, 1):
                if w > 11:
                    niche(k, c + s * (w / 4 + 1), w * 0.13, foot + 3, belt, 2, low)
                    niche(k, c + s * (w / 4 + 1), w * 0.13, belt + 2.4, top, 2, high)
        with k.heap("last"):
            if r.random() < k.style["lampes"]:
                k.box(c - 0.35, c + 0.35, foot + 2, top, -13.3, -12.6, LAMP)
            for i in range(4):
                y = lerp(foot + 5, top - 4, (i + r.random() * 0.6) / 4)
                k.box(c - 2.4, c + 2.4, y, y + 0.9, -9 + 1.6 * i, -7 + 1.6 * i, metal)


def side_arcade(k, n, h, foot, count, seed, deep=4.0, head=6.0):
    """A giant arcade over a blind base; in each arch two floors and mullions before the glass."""
    step = 100 / count
    w = step * 0.64
    with k.side(n):
        if k.far:
            return
        with k.heap("cut"):
            for i in range(count):
                k.arch(step * (i + 0.5), w, foot, h - head, -deep, 0.6, STONE, BANDS, n=k.by(8, 2, 2))
        for i in range(count + 1):
            pier(k, min(max(step * i, 1.6), 98.4), 2.4, 2.0, -1 if k.near else foot, h - 2.4)
        cornice(k, 0.4, 99.6, foot - 1.9, 1.9, 3.0)
        cornice(k, 0.4, 99.6, h - 3.2, 2.0, 2.8)
        if k.near:
            conduits(k, 100, foot - 3, seed)
            with k.heap("last"):
                for i in range(count):
                    c, spring = step * (i + 0.5), h - head - w / 2
                    for t in (-0.25, 0, 0.25):
                        k.box(c + t * w - 0.3, c + t * w + 0.3, foot - 0.3, spring + w * math.sqrt(0.25 - t * t) + 0.3, -deep - 0.3, -deep + 0.6, TRIM)
                    for f in (0.36, 0.7):
                        y = lerp(foot, spring, f)
                        k.box(c - w / 2 - 0.3, c + w / 2 + 0.3, y, y + 0.9, -deep - 0.3, -deep * 0.35, TRIM, DECK)


# ---- On a roof (x, y the plan, z up) ----

def lots(r, p, least, out):
    """Cuts a plot (x0, x1, y0, y1) into lots, none narrower than `least`."""
    w, d = p[1] - p[0], p[3] - p[2]
    t, go, long, short = r.uniform(0.32, 0.68), r.random(), max(w, d), min(w, d)
    if long < least * 2 or (long < least * 3.2 and go < 0.25 and long < short * 2.2):
        out.append(p)
        return out
    c = lerp(p[0], p[1], t) if w > d else lerp(p[2], p[3], t)
    a, b = ((p[0], c, p[2], p[3]), (c, p[1], p[2], p[3])) if w > d else ((p[0], p[1], p[2], c), (p[0], p[1], c, p[3]))
    return lots(r, b, least, lots(r, a, least, out))


def parapet(k, o, z, h, w, mat=STONE):
    """A low wall just inside an outline."""
    if k.far:
        return
    i, n = grown(o, -w), len(o)
    lo, hi = z - SINK, z + h
    v = [(x, y, q) for q in (lo, hi) for p in (o, i) for x, y in p]
    f = []
    for a in range(n):
        b = (a + 1) % n
        f += [((a, b, 2 * n + b, 2 * n + a), mat, 0, None), ((n + b, n + a, 3 * n + a, 3 * n + b), mat, 0, None),
              ((2 * n + a, 2 * n + b, 3 * n + b, 3 * n + a), STONE, 0, None), ((b, a, n + a, n + b), mat, 0, None)]
    k.put(v, f)


def fans(k, p, z):
    """Rows of round fans in a frame."""
    k.box(*p, z - SINK, z + 0.9, MACHINE, ROOF, bevel=0.12)
    if not k.near:
        return
    w, d = p[1] - p[0], p[3] - p[2]
    s = max(min(max(min(w, d) * 0.9, 2.6), 4.6), math.sqrt(w * d / 5))
    nx, ny = max(1, int(w / s)), max(1, int(d / s))
    q = min(w / nx, d / ny) * 0.42
    for i in range(nx):
        for j in range(ny):
            k.lathe([(0, z + 0.6), (q, z + 0.6), (q, z + 1.5), (q * 0.78, z + 1.5), (0, z + 1.0)], 8, [TRIM, TRIM, TRIM, MACHINE], (p[0] + w * (i + 0.5) / nx, p[2] + d * (j + 0.5) / ny))


def tank(k, x, y, r, z, h):
    prof = [(0, -SINK), (r, -SINK), (r, h * 0.6), (r * 1.07, h * 0.62), (r, h * 0.72), (r, h - r * 0.4), (r * 0.72, h - r * 0.1), (0, h)] if k.near else [(0, -SINK), (r, -SINK), (r, h - r * 0.4), (0, h)]
    k.lathe([(a, b + z) for a, b in prof], k.by(10, 7, 4), [TRIM, SHELL, TRIM, TRIM, SHELL, SHELL] if k.near else SHELL, (x, y))


def duct(k, a, b, z, h, w):
    """A square duct on frames, along x or y."""
    if k.far:
        return
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    along = x1 - x0 > y1 - y0
    p = (x0, x1, y0 - w / 2, y1 + w / 2) if along else (x0 - w / 2, x1 + w / 2, y0, y1)
    k.box(*p, z + h - w * 0.4, z + h + w * 0.4, MACHINE)
    if k.near:
        l = max(x1 - x0, y1 - y0)
        n = min(4, max(1, int(l / 7)))
        for i in range(n + 1):
            t = lerp(0.04, 0.96, i / n)
            c = (lerp(x0, x1, t), lerp(y0, y1, t))
            s = (0.25, w * 0.68) if along else (w * 0.68, 0.25)
            k.box(c[0] - s[0], c[0] + s[0], c[1] - s[1], c[1] + s[1], z - SINK, z + h + w * 0.52, TRIM)


def shed(k, p, z, h, mat, r):
    """A shed: walls, a rim round a sunk roof, plant on it."""
    w, d = p[1] - p[0], p[3] - p[2]
    if not k.near or min(w, d) < 5:
        return k.box(*p, z - SINK, z + h, mat, ROOF, bevel=0.2)
    k.box(*p, z - SINK, z + h - 0.8, mat, ROOF)
    parapet(k, rect(*p), z + h - 0.8, 0.8, 0.55)
    cx, cy, top, q = (p[0] + p[1]) / 2, (p[2] + p[3]) / 2, z + h - 0.8, r.random()

    def crate(x, y, a, b, t, m, cap=TRIM):
        k.box(x - a / 2, x + a / 2, y - b / 2, y + b / 2, top - SINK, top + t, m, cap, bevel=0.12)
    if q < 0.35:
        fans(k, (cx - w * 0.32, cx + w * 0.12, cy - d * 0.25, cy + d * 0.25), top)
        crate(cx + w * 0.28, cy, w * 0.16, d * 0.4, 1.6, MACHINE)
    elif q < 0.7:
        crate(cx - w * 0.12, cy + d * 0.1, w * 0.45, d * 0.42, 2, PLATES, ROOF)
    else:
        tank(k, cx - w * 0.2, cy, min(min(w, d) * 0.2, 2.4), top, 2.6)
        crate(cx + w * 0.2, cy, w * 0.28, d * 0.5, 1.5, MACHINE, ROOF)


def skylight(k, p, z, h):
    """A ribbed glass vault along the longer side."""
    w, d = p[1] - p[0], p[3] - p[2]
    l, s, turn = (w, d, 0.0) if w >= d else (d, w, PI / 2)
    with k.at((p[0] + p[1]) / 2, (p[2] + p[3]) / 2, 0, turn):
        k.barrel(-l / 2, l / 2, s, z - SINK, z + h * 0.4, h * 0.6, STONE, SHELL, BANDS)
        if k.near and s > 5:
            n = int(l / 6) + 2
            for i in range(n):
                x = lerp(-l / 2 + 0.3, l / 2 - 0.3, i / max(1, n - 1))
                k.barrel(x - 0.22, x + 0.22, s + 0.5, z - SINK, z + h * 0.4, h * 0.6 + 0.25, TRIM, TRIM, TRIM)


def pad(k, x, y, r, z, h):
    """A landing pad: a disc on a drum, a rim."""
    if k.far:
        return
    prof = [(0, -SINK), (r * 0.6, -SINK), (r * 0.6, h * 0.35), (r, h * 0.72), (r, h), (r * 0.93, h), (r * 0.91, h - 0.25), (0, h - 0.25)] if k.near else [(0, -SINK), (r * 0.6, 0), (r, h * 0.7), (r, h), (0, h)]
    k.lathe([(a, b + z) for a, b in prof], k.by(20, 10, 6), [MACHINE, MACHINE, TRIM, TRIM, STONE, TRIM, DECK] if k.near else [MACHINE, TRIM, TRIM, DECK], (x, y))


def lantern(k, x, y, z, h):
    k.box(x - 0.15, x + 0.15, y - 0.15, y + 0.15, z - SINK, z + h, TRIM)
    k.box(x - 0.35, x + 0.35, y - 0.35, y + 0.35, z + h - 0.02, z + h + 0.4, LAMP)


def gangway(k, a, b, z, w):
    """A covered gangway between two points: ribs over a barrel, a parapet on each side."""
    l = math.dist(a, b)
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if k.far:
            return k.box(0, l, -w / 2, w / 2, z - 0.8, z + w * 0.6, STONE, SHELL)
        k.box(0, l, -w * 0.62, w * 0.62, z - 1, z, STONE, DECK)
        k.barrel(0.1, l - 0.1, w * 0.84, z - SINK, z + w * 0.2, w * 0.36, STONE, SHELL, BANDS)
        if k.near:
            for s in (-1, 1):
                k.box(0.05, l - 0.05, s * w * 0.56 - 0.13, s * w * 0.56 + 0.13, z - SINK, z + 1, STONE)
            n = int(l / 5) + 1
            for i in range(n):
                x = lerp(0.6, l - 0.6, i / (n - 1))
                k.barrel(x - 0.2, x + 0.2, w * 0.84 + 0.5, z - SINK, z + w * 0.2, w * 0.36 + 0.25, TRIM, TRIM, TRIM)


def stratum(k, p, z0, z1, gap=1.4, wall=None, top=ROOF, lip=True):
    """A slab that seems to float: a dark band of windows set back under it."""
    x0, x1, y0, y1 = p
    wall = wall or k.style["mur"]
    if k.far:
        return k.box(*p, z0 - SINK, z1, wall, top)
    k.box(x0 + 1.5, x1 - 1.5, y0 + 1.5, y1 - 1.5, z0 - SINK, z0 + gap + 0.2, BANDS)
    if not k.near:
        return k.box(*p, z0 + gap, z1, wall, top)
    k.mass(*p, z0 + gap, z1, wall, top, bevel=0.35)
    if lip:
        parapet(k, rect(x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5), z1, 0.9, 0.5)


def rib_hall(k, p, z, h, every=7.0, skew=0.75, over=0.0, low=0.0, glass=True):
    """A ribbed hall along the longer side of a plot, steeper on one side. over: its ribs go on past the
    steep foot, that far out and `low` metres down."""
    w, d = p[1] - p[0], p[3] - p[2]
    l, s, turn = (w, d, 0.0) if w >= d else (d, w, PI / 2)
    n = k.sides(max(s / 2, h), k.by(7, 4, 3), 0.4)
    # Half its section: from the steep foot over the top.
    o = [(s / 2 - s * i / n, h * math.sin(PI * (i / n) ** skew) ** 0.8 if 0 < i < n else -SINK) for i in range(n + 1)]
    with k.at((p[0] + p[1]) / 2, (p[2] + p[3]) / 2, z, turn):
        with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            k.plate(o, -l / 2, l / 2, SHELL, BANDS if glass else k.style["mur"], [1] * n + [0])
        if k.far:
            return
        m = max(2, round(l / (every * k.by(1.2, 4, 1))))
        for i in range(m + 1):
            x = lerp(-l / 2 + 0.6, l / 2 - 0.6, i / m)
            path = [(x, y * (1 + 1.1 / s), q * (1 + 0.55 / h)) for y, q in o]
            if not k.near:
                path = path[:-1:2] + [path[-1]]
            if over:
                path = [(x, s / 2 + over, -low), (x, s / 2 + over, 0.35 * h)] + path[1:]
            k.beam(path, k.by(0.8, 1.2, 1), 1.5, k.style["metal"], (1, 0, 0))
        if k.near and glass:
            # Its crown opens in a strip of glass.
            y, q = max(o, key=lambda p: p[1])
            k.box(-l / 2 + 2, l / 2 - 2, y - s * 0.07, y + s * 0.07, q - 1, q + 0.7, BANDS, SHELL)


def glass_house(k, x, y, r, z0, z1, n=6, turn=0.3, slope=0.0, ribs=True):
    """A lantern: facets of glass between ribs, under a roof cut aslant."""
    metal, w = k.style["metal"], r * 0.13
    with k.at(x, y, 0, turn):
        o = ring(0, 0, r, n)
        with k.part(late=True):
            with k.heap("body"):
                k.loft([(o, z0 - SINK), (o, z1 + slope * r)], BANDS, SHELL, TRIM)
            if slope:
                with k.heap("cut"), k.at(0, 0, z1), k.frame(Matrix.Rotation(math.atan(slope), 4, "Y")):
                    k.box(-3 * r, 3 * r, -3 * r, 3 * r, 0, 3 * r, SHELL)
        if not ribs or not k.near:
            return
        for i in range(n):
            c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
            top = z1 - slope * r * c
            k.beam([(c * r, s * r, z0 - SINK), (c * r * 1.02, s * r * 1.02, top + r * 0.1), (c * r * 0.72, s * r * 0.72, top + r * 0.4 + slope * r * c * 0.3), (c * w * 0.7, s * w * 0.7, z1 + r * 0.55)], w, w * 1.6, metal, (-s, c, 0), edge=w * 0.1 if k.round else 0.0)
        k.lathe([(0, z1 + r * 0.40), (w * 1.5, z1 + r * 0.44), (w * 1.5, z1 + r * 0.68), (0, z1 + r * 0.8)], 6, metal, flags=(0,))
        for t in (0.33, 0.66):
            q = lerp(z0, z1 - slope * r, t)
            k.loft([(ring(0, 0, r * 1.05, n), q), (ring(0, 0, r * 1.05, n), q + r * 0.09)], metal, metal, metal)


def basin(k, o, z, rim=0.45, wide=0.6, water=0.18):
    """Still water in a stone rim (a convex outline)."""
    if k.far:
        return k.prism(o, z - SINK, z + rim, WATER, WATER)
    k.prism(grown(o, -wide * 0.5), z - SINK, z + water, WATER, WATER)
    parapet(k, o, z, rim, wide)


def span(k, a, b, z, w, t=1.4, rail=True):
    """An open bridge between two points, thicker at its ends."""
    l, metal = math.dist(a, b), k.style["metal"]
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            return k.box(0, l, -w / 2, w / 2, z - t, z, k.style["mur"], DECK)
        k.box(0, l, -w / 2, w / 2, z - t * 0.55, z, k.style["mur"], DECK)
        k.beam([(0.1, 0, z - t * 1.6), (l * 0.3, 0, z - t * 0.75), (l * 0.7, 0, z - t * 0.75), (l - 0.1, 0, z - t * 1.6)], w * 0.3, t * 0.8, metal, (0, 1, 0))
        for s in (-1, 1) if rail else ():
            k.box(0.05, l - 0.05, s * (w / 2 - 0.12) - 0.1, s * (w / 2 - 0.12) + 0.1, z - SINK, z + 1, metal)


def upright_section(k):
    """x along, y up, drawn out toward -y of the plan."""
    return k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def louvres(k, p, z, h):
    """A bank of slanted blades in a frame, along x or y."""
    k.box(*p, z - SINK, z + h * 0.35, MACHINE, TRIM, bevel=0.1)
    if not k.near:
        return
    w, d = p[1] - p[0], p[3] - p[2]
    l, s, turn = (w, d, 0.0) if w >= d else (d, w, PI / 2)
    n = max(3, min(9, int(l / 1.9)))
    with k.at((p[0] + p[1]) / 2, (p[2] + p[3]) / 2, 0, turn), upright_section(k):
        for i in range(n):
            x = l * ((i + 0.5) / n - 0.5) - 0.55
            k.plate([(x, z), (x + 0.28, z), (x + 1.15, z + h), (x + 0.87, z + h)], -s / 2 + 0.4, s / 2 - 0.4, TRIM, TRIM)


def saw(k, p, z, h, n):
    """North lights: a saw of glass and shell along x."""
    w = (p[1] - p[0]) / n
    with upright_section(k):
        for i in range(n):
            x = p[0] + w * i
            k.plate([(x, z - SINK), (x + w - 0.6, z - SINK), (x + w - 0.6, z + 0.5), (x + 0.5, z + h), (x, z + h)], -p[3], -p[2], SHELL, k.style["mur"])
            q = k.heaps[k.into][-1]
            q.f = [(c, BANDS if j == 4 else m, g, uv) for j, (c, m, g, uv) in enumerate(q.f)]


def tray(k, p, z, r):
    """A garden box: a kerb, earth, a few low things in it."""
    k.box(*p, z - SINK, z + 0.7, k.style["mur"], DECK, bevel=0.1)
    if k.near and min(p[1] - p[0], p[3] - p[2]) > 2.5:
        for _ in range(2):
            k.lathe([(0, z + 0.4), (0.7, z + 0.6), (0.5, z + 1.7), (0, z + 2.1)], 6, SHELL, (r.uniform(p[0] + 0.8, p[1] - 0.8), r.uniform(p[2] + 0.8, p[3] - 0.8)))


def clutter(k, p, z, least, rise, seed, lift=True):
    """Fills a plot of roof: first plates of unequal height, then on each what stands on roofs, in lots of
    at least `least` metres, `rise` high at most."""
    r = random.Random(seed)
    small = k.by(0, max(95, least * least), 420)
    beds = lots(r, p, max(least * 1.9, 15), []) if lift and min(p[1] - p[0], p[3] - p[2]) > 9 else [p]
    for bed in beds:
        up = r.choice((0.0, 0.7, 1.5, 2.6)) if len(beds) > 1 else 0.0
        if up and not k.far:
            k.box(bed[0] + 0.3, bed[1] - 0.3, bed[2] + 0.3, bed[3] - 0.3, z - SINK, z + up, k.style["mur"], ROOF, bevel=0.2)
        for q in lots(r, bed, least, []):
            furnish(k, q, z + up, small, rise, r)


def furnish(k, q, z, small, rise, r):
    """One lot of a roof."""
    what, how, gap, own = r.random(), r.random(), r.uniform(0.6, 1.4), random.Random(r.random())
    q = (q[0] + gap, q[1] - gap, q[2] + gap, q[3] - gap)
    w, d = q[1] - q[0], q[3] - q[2]
    if w * d < small or min(w, d) < 1.2:
        return
    h, along, mur = rise * (0.3 + 0.7 * how * how), w > d, k.style["mur"]
    kind = next(i for i, t in enumerate(k.style["toits"]) if what <= t)
    if k.far:
        k.box(*q, z - SINK, z + h, mur, ROOF)
    elif kind == 0:
        # Two or three slabs slid over one another.
        t = min(max(h * 0.42, 0.8), 1.8)
        s = own.uniform(-0.12, 0.12) * w, own.uniform(-0.12, 0.12) * d
        for i in range(3 if how > 0.5 else 2):
            f, c = 1 - 0.2 * i, ((q[0] + q[1]) / 2 + s[0] * i, (q[2] + q[3]) / 2 + s[1] * i)
            k.box(c[0] - w * f / 2, c[0] + w * f / 2, c[1] - d * f / 2, c[1] + d * f / 2, z - SINK + (t + 0.12) * i, z + (t + 0.12) * i + t, PLATES if i == 1 else mur, ROOF, bevel=0.15)
    elif kind == 1:
        shed(k, q, z, max(h, 2.4), PLATES if how < 0.5 else BANDS, own)
    elif kind == 2:
        fans(k, q, z)
    elif kind == 3:
        louvres(k, q, z, min(max(h, 1.8), 3.2))
    elif kind == 4:
        if min(w, d) < 13 and max(w, d) > 7:
            rib_hall(k, q, z, min(min(w, d) * 0.6, rise * 1.2), 5.0)
        else:
            shed(k, q, z, max(h, 2.6), PIERS, own)
    elif kind == 5:
        n = int(min(max((d if along else w) / 2.4, 1), 4))
        for i in range(n):
            t = (i + 0.5) / n
            if along:
                duct(k, (q[0] + 1, lerp(q[2], q[3], t)), (q[1], lerp(q[2], q[3], t)), z, 1.1, 1)
            else:
                duct(k, (lerp(q[0], q[1], t), q[2] + 1), (lerp(q[0], q[1], t), q[3]), z, 1.1, 1)
        k.box(*((q[0], q[0] + w * 0.25, q[2], q[3]) if along else (q[0], q[1], q[2], q[2] + d * 0.25)), z - SINK, z + 2.4, MACHINE, ROOF, bevel=0.18)
    elif min(w, d) > 3:
        t = min(min(w, d) * 0.42, 3.4)
        n = max(1, int(max(w, d) / (t * 2.3)))
        for i in range(n):
            f = (i + 0.5) / n
            tank(k, lerp(q[0], q[1], f) if along else (q[0] + q[1]) / 2, (q[2] + q[3]) / 2 if along else lerp(q[2], q[3], f), t, z, min(t * 1.7, rise + 1))
    else:
        k.box(*q, z - SINK, z + 1, MACHINE, TRIM, bevel=0.12)


# ---- Towers ----

def flute(k, o, z0, z1, pitch, back=None, head=6.0, crest=2.6, beams=(), round_=False, oriels=0, seed=0, shear=None):
    """A piece of tower on any convex outline: stone between deep grooves of windows, some of its piers
    rising over the roof line, beams across the grooves, boxes hung out of it. Its own part: its grooves
    end where another mass begins. shear: (way it falls, slope) of a roof cut aslant from z1 at the middle."""
    r, mur, (share, depth) = random.Random(seed * 7 + len(o)), k.style["mur"], k.style["cannelure"]
    back = k.style["fonds"][1] if back is None else back
    size = max(math.dist(a, b) for a in o for b in o)
    mid = (sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o))
    fall = shear[1] * size * 0.5 if shear else 0.0
    with k.part():
        with k.heap("body"):
            if k.near:
                c = min(1.2, pitch * k.style["biseau"])
                p, e = filleted(o, c, 3) if k.round else facet(o, c)
                k.loft([(p, z0), (p, z1 + fall - c), (grown(p, -c * 0.8), z1 + fall)], [mur], ROOF, TRIM, (0, 2), e)
            else:
                k.prism(o, z0, z1 + fall, PIERS)
        if shear:
            with k.heap("carve"), k.at(*mid, z1, shear[0]), k.frame(Matrix.Rotation(math.atan(shear[1]), 4, "Y")):
                k.box(-2 * size, 2 * size, -2 * size, 2 * size, 0, 2 * size, ROOF)
        if k.far:
            return
        for a, b in zip(o, o[1:] + o[:1]):
            l = math.dist(a, b)
            if l < pitch * 0.8:
                continue
            n = max(1, round(l / pitch))
            step, deep = l / n, pitch * depth
            with k.wall(a, b):
                if not k.near:
                    for x in (step * 0.3, l - step * 0.3) if l > size * 0.42 else ():
                        k.box(x - step * 0.3, x + step * 0.3, z0, z1 - 2 - fall, -0.4, pitch * 0.2, mur)
                    continue
                with k.heap("cut"):
                    for i in range(n):
                        # (Under a roof cut aslant they run out through it.)
                        niche(k, step * (i + 0.5), step * share, z0 + 1.5, z1 - head + fall, deep, back, round_, mur)
                for z in beams:
                    if z0 < z < z1 - head - fall:
                        k.box(1, l - 1, z, z + 3, -deep - 0.5, -deep * 0.35, mur)
                for _ in range(oriels if n > 1 and z1 - z0 > 60 else 0):
                    m, t = step * r.choice((0.42, 0.42, 0.9)), r.uniform(12, 26)
                    x = min(max(step * (r.randrange(n) + 0.5), m + 0.6), l - m - 0.6)
                    y, d = r.uniform(z0 + 8, z1 - head - fall - 30), r.uniform(0.25, 0.5) * pitch
                    k.box(x - m, x + m, y, y + t, -deep - 0.3, d, r.choice(k.style["caissons"]), ROOF)
                    k.box(x - m - 0.5, x + m + 0.5, y - 1.2, y + 0.4, -deep - 0.3, d + 0.6, k.style["metal"])
                for i in range(1 + (n // 2 + 1) % 2, n, 2) if not shear else ():
                    k.box(step * (i - 0.2), step * (i + 0.2), z1 - head * 0.8, z1 + crest * k.style["crete"], -1.4, 0.7, mur)


def fluted(k, cx, cy, w, d, z0, z1, pitch, back=None, **more):
    flute(k, square(cx, cy, w, d), z0, z1, pitch, back, **more)


def cleft(k, p, z0, z1, every=48.0, spans=True, top=None, deep=None):
    """The slot that splits every great mass: lined with bronze, lit from inside, beams across it. p: its
    plot; it runs along the longer side. top: how high the lower of its two walls goes; deep: how far from
    its middle they go along it."""
    x0, x1, y0, y1 = p
    along, metal = x1 - x0 > y1 - y0, k.style["metal"]
    with k.heap("cut"):
        k.box(*p, z0, z1 + 30, metal)
    if k.far:
        return
    w, half = min(x1 - x0, y1 - y0) / 2, deep or max(x1 - x0, y1 - y0) / 2
    z1 = top or z1
    with k.heap("last"), k.at((x0 + x1) / 2, (y0 + y1) / 2, 0, 0 if along else PI / 2):
        t = min(max(w * 0.07, 0.12), 0.7)
        if k.style["lampes"] > 0:
            for s, x in ((1, -half * 0.35), (-1, half * 0.25)) if k.near else ((1, 0),):
                a, b = sorted((s * (w + 0.4), s * (w - t)))
                k.box(x - t, x + t, a, b, z0 + 2, z1 - (z1 - z0) * 0.06, LAMP)
        n = max(1, int((z1 - z0) / (every * k.by(1, 3, 1)))) if spans else 0
        for i in range(n):
            z, x = lerp(z0, z1, (i + 0.55) / n), half * 0.55 * math.sin(i * 2.4)
            k.box(x - w * 0.5, x + w * 0.5, -w - 3.4, w + 3.4, z, z + w * 0.35, metal if i % 3 else BANDS)


def aerials(k, z, r, top, n):
    """Aerials close together: the crown of many towers."""
    n = k.by(n, 3, 1)
    k.mast(0, 0, z, r * 0.16, top - z, 6)
    for i in range(1, n):
        q = r * (0.35 + 0.6 * i / n)
        k.mast(q * math.cos(2.4 * i), q * math.sin(2.4 * i), z, r * 0.07, (top - z) * (0.72 - 0.42 * i / n), 4)


# ---- Where people walk ----
# Near only: things of the size of a hand, their edges worn round, with joints, feet, hinges. Of DECK, TRIM and MACHINE:
# the other matters have a relief as deep as a wall's (ground_city_relief.wgsl), which tears small things to ribbons.

@contextmanager
def by_hand(k, floor):
    """Set down on what is there, not made one with it, and true to two millimetres; without the faces under the floor."""
    was, k.scale, heaps, k.heaps, into, k.into = k.scale, 0.15, k.heaps, EMPTY(), k.into, "add"
    yield k
    new = [s for h in k.heaps.values() for s in h]
    for s in new:
        s.f = [f for f in s.f if any(s.v[i].z > floor for i in f[0])]
    k.laid = getattr(k, "laid", []) + new
    k.scale, k.heaps, k.into = was, heaps, into


def without(k, *which):
    """The last solid without some of its faces: those nobody will see."""
    f = k.heaps[k.into][-1].f
    for i in sorted({w % len(f) for w in which}, reverse=True):
        f.pop(i)


def filleted(o, r, n=2, only=None):
    """An outline with its corners (or only some) rounded, and the flags of its sides."""
    out, flags = [], []
    for i, p in enumerate(o):
        a, b = (Vector(q) - Vector(p) for q in (o[i - 1], o[(i + 1) % len(o)]))
        half = a.angle(b) / 2
        if (only is not None and i not in only) or half > 1.5 or r <= 0:
            out.append(p)
            flags.append(0)
            continue
        t = min(r / math.tan(half), 0.45 * a.length, 0.45 * b.length)
        a, b = a.normalized(), b.normalized()
        c = (a + b).normalized() * (t / math.cos(half))
        u, v = a * t - c, b * t - c
        turn = u.angle(v)
        for j in range(n + 1):
            q = Vector(p) + c + (u * math.sin(turn * (1 - j / n)) + v * math.sin(turn * j / n)) / math.sin(turn)
            out.append((q.x, q.y))
            flags.append(2 if j < n else 0)
    return out, flags


def eased(k, o, z0, z1, mat, r=0.02, n=1, corner=None, under=False, top=None):
    """A block on an outline, the edges of its top (and of its under side) worn round by r. No under side otherwise."""
    corner = max(1.5 * r, 0.012) if corner is None else corner
    o, e = filleted(o, corner, 1 if corner < 0.06 else min(6, max(2, round(corner / 0.08))))
    up = [(grown(o, -r * (1 - math.cos(PI / 2 * j / n))), z1 - r + r * math.sin(PI / 2 * j / n)) for j in range(n + 1)]
    low = [(q, z0 + z1 - z) for q, z in reversed(up)] if under else [(o, z0)]
    k.loft(low + up, mat, top or mat, mat, [2] * (len(low) - 1) + [0] + [2] * n, e)
    if not under:
        without(k, -2)


def nosed(d0, d1, z0, z1, r=0.02, n=2, low=False):
    """The section of a kerb or a tread, (out, up): its upper corners round, its lower ones too if told."""
    return filleted(rect(d0, d1, z0, z1), r, n, None if low else (2, 3))


def stretch(k, a, u, s0, s1, t0, t1, sect, mat, open_=False, blind=(0,)):
    """A section drawn from s0 to s1 along the way u from a, its ends cut aslant by t0 and t1 (0: square). open_: without
    its ends; blind: its sides nobody sees (0: the lower one)."""
    (o, flags), m = sect, len(sect[0])
    v = [(a[0] + u[0] * (s + d * t) + u[1] * d, a[1] + u[1] * (s + d * t) - u[0] * d, z) for s, t in ((s0, -t0), (s1, t1)) for d, z in o]
    f = [((j, (j + 1) % m, m + (j + 1) % m, m + j), mat, flags[j], None) for j in range(m)]
    k.put(v, f + [(tuple(reversed(range(m))), mat, 0, None), (tuple(range(m, 2 * m)), mat, 0, None)])
    without(k, *blind, *((m, m + 1) if open_ else ()))


def along(path, closed=False):
    """The sides of a path of the plan: where each begins, its way, its length, how its ends are cut to meet the next."""
    p = [Vector(q) for q in path]
    m = len(p) if closed else len(p) - 1
    way = [(p[(i + 1) % len(p)] - p[i]).normalized() for i in range(m)]

    def cut(i, j):
        a, b = way[i % m], way[j % m]
        return math.tan(math.atan2(a.x * b.y - a.y * b.x, a.dot(b)) / 2)
    return [(p[i], way[i], (p[(i + 1) % len(p)] - p[i]).length, cut(i - 1, i) if closed or i else 0.0, cut(i, i + 1) if closed or i < m - 1 else 0.0) for i in range(m)]


def run(k, path, sect, mat, closed=False, blind=(0,)):
    """A section drawn along a path in one piece to a side; out is to its right."""
    for a, u, l, t0, t1 in along(path, closed):
        stretch(k, a, u, 0, l, t0, t1, sect, mat, closed, blind)


def coursed(k, path, sect, mat, every=1.8, gap=0.012, closed=False, blind=(0,), free=None):
    """The same in stones of about one length, open joints between them, round a curve one to each of its sides. free:
    whether one may lie there."""
    for a, u, l, t0, t1 in along(path, closed):
        n = max(1, round(l / every))
        for i in range(n):
            if free is None or free(a + u * (l * (i + 0.5) / n)):
                stretch(k, a, u, l * i / n + gap / 2, l * (i + 1) / n - gap / 2, 0 if i else t0, 0 if i < n - 1 else t1, sect, mat, True, blind)


def upright_(k, o, z0, z1, mat, r=0.03, ends=(-1, -2)):
    """An upright between two other pieces: its edges worn, without its ends (or with its top: ends=(-2,))."""
    q, e = filleted(o, r, 1)
    k.loft([(q, z0), (q, z1)], mat, mat, mat, edges=e)
    without(k, *ends)


def bolts(k, x, y, w, d, z, r=0.022):
    """Four bolt heads at the corners of a foot plate."""
    for a in (-1, 1):
        for b in (-1, 1):
            k.loft([(ring(x + a * w / 2, y + b * d / 2, r, 5), z - 0.01), (ring(x + a * w / 2, y + b * d / 2, r * 0.8, 5), z + 0.02)], TRIM)
            without(k, -2)


def seat(k, x0, x1, y0, y1, z, back=0, high=0.46):
    """A bench: slabs of stone with joints on a sunk bronze frame, cheeks of stone under it. back: 1 or -1, the side of its
    back; the seat is at `high`."""
    w, d = x1 - x0, y1 - y0
    l, s = max(w, d), min(w, d)
    with k.at((x0 + x1) / 2, (y0 + y1) / 2, z, 0.0 if w >= d else PI / 2):
        n = max(1, round(l / 1.5))
        k.box(-l / 2 + 0.16, l / 2 - 0.16, -s / 2 + 0.13, s / 2 - 0.13, high - 0.17, high - 0.08, TRIM)
        without(k, 0, 1)
        for i in range(n + 1):
            x = lerp(-l / 2 + 0.30, l / 2 - 0.30, i / n)
            upright_(k, square(x, 0, 0.26, s - 0.14), -0.02, high - 0.08, DECK, 0.02)
        for i in range(n):
            # (No under side: it is not seen from where people stand.)
            eased(k, rect(-l / 2 + l * i / n + 0.006, -l / 2 + l * (i + 1) / n - 0.006, -s / 2, s / 2), high - 0.11, high, DECK, 0.025)
        if back:
            y = back * (s / 2 - 0.07)
            for i in range(n + 1):
                x = lerp(-l / 2 + 0.30, l / 2 - 0.30, i / n)
                k.beam([(x, y - back * 0.05, high - 0.06), (x, y + back * 0.10, high + 0.46)], 0.05, [0.05, 0.03], TRIM, (1, 0, 0))
            for q in (0.16, 0.30, 0.44):
                with k.frame(Matrix.Translation((0, y + back * (q * 0.24 - 0.055), high + q))):
                    k.box(-l / 2 + 0.1, l / 2 - 0.1, -0.018, 0.018, -0.045, 0.045, TRIM, bevel=0.012)


def door(k, x, y, w, h, leaves=2):
    """In the frame of a wall: a door of bronze in its frame, with sill, hinges, fields, handles."""
    for a, b, c, d in ((x - w / 2 - 0.16, x - w / 2, y, y + h + 0.16), (x + w / 2, x + w / 2 + 0.16, y, y + h + 0.16), (x - w / 2, x + w / 2, y + h, y + h + 0.16)):
        eased(k, rect(a, b, c, d), -0.05, 0.12, TRIM, 0.012)
    eased(k, rect(x - w / 2 - 0.24, x + w / 2 + 0.24, y - 0.06, y + 0.035), -0.05, 0.38, DECK, 0.015)
    l = w / leaves
    for i in range(leaves):
        a, b = x - w / 2 + l * i + 0.006, x - w / 2 + l * (i + 1) - 0.006
        k.box(a, b, y + 0.04, y + h - 0.008, -0.05, 0.03, TRIM)
        for c, d in ((0.12, 0.36), (0.42, 0.93)):
            eased(k, rect(a + 0.10, b - 0.10, y + h * c, y + h * d), 0.02, 0.048, TRIM, 0.012)
        edge, inner = (a, b) if i == 0 else (b, a)
        s = 1 if i == 0 else -1
        for t in (0.12, 0.5, 0.88):
            k.box(edge - 0.018, edge + 0.018, y + h * t - 0.07, y + h * t + 0.07, 0.0, 0.065, TRIM)
        q = inner - s * 0.055
        for t in (0.88, 1.32):
            k.box(q - 0.012, q + 0.012, y + t - 0.012, y + t + 0.012, 0.0, 0.10, TRIM)
        k.pipe([(q, y + 0.82, 0.10), (q, y + 1.38, 0.10)], 0.016, 9, TRIM)
        k.box(q - 0.028, q + 0.028, y + 1.40, y + 1.52, 0.0, 0.04, TRIM)


def cabinet(k, x, y, z, w=1.3, d=0.5, h=1.3, turn=0.0):
    """A technical cupboard on its plinth: two doors with louvres, hinges and a lock; its front looks to -y."""
    with k.at(x, y, z, turn):
        eased(k, square(0, 0, w + 0.14, d + 0.14), -0.02, 0.10, DECK, 0.02)
        eased(k, square(0, 0, w, d), 0.08, h, MACHINE, 0.03)
        eased(k, square(0, 0, w + 0.05, d + 0.05), h - 0.10, h - 0.06, TRIM, 0.01)
        with k.wall((-w / 2, -d / 2), (w / 2, -d / 2)):
            for i in (0, 1):
                a, b = w * (0.05 + 0.455 * i), w * (0.495 + 0.455 * i)
                eased(k, rect(a, b, 0.17, h - 0.14), -0.02, 0.018, MACHINE, 0.008)
                for j in range(5):
                    y_ = h - 0.30 - 0.055 * j
                    k.box(a + 0.08, b - 0.08, y_, y_ + 0.022, 0.0, 0.034, TRIM)
                for t in (0.30, h - 0.24):
                    q = a if i == 0 else b
                    k.box(q - 0.012, q + 0.012, t - 0.05, t + 0.05, 0.0, 0.036, TRIM)
            k.box(w * 0.525, w * 0.545, h * 0.42, h * 0.56, 0.0, 0.05, TRIM)


def spun(k, x, y, prof, n, mats, z=0.0):
    """Turned like a baluster: (radius, height), the under side left out."""
    k.lathe([(0, z + prof[0][1])] + [(r, z + h) for r, h in prof], n, mats, (x, y))


def bollard(k, x, y, z, h=0.92):
    spun(k, x, y, [(0.15, -0.02), (0.15, 0.05), (0.095, 0.09), (0.085, h - 0.17), (0.11, h - 0.15), (0.11, h - 0.08), (0.075, h - 0.02), (0.0, h)], 11, [TRIM, TRIM, TRIM, MACHINE, TRIM], z)


def litter(k, x, y, z):
    """A litter bin: a drum of bronze staves round a pail, on a foot, under a ring."""
    spun(k, x, y, [(0.17, -0.02), (0.17, 0.06), (0.21, 0.07), (0.21, 0.80), (0.17, 0.80), (0.16, 0.50), (0.0, 0.50)], 12, MACHINE, z)
    for i in range(12):
        with k.at(x, y, z, TAU * i / 12):
            k.box(0.20, 0.24, -0.038, 0.038, 0.09, 0.80, TRIM)
            without(k, 0, 1, 5)
    k.hoop([(0.17, z + 0.79), (0.26, z + 0.79), (0.26, z + 0.835), (0.24, z + 0.85), (0.17, z + 0.85)], 16, TRIM, (x, y))


def grate(k, a, b, z, w=0.22):
    """A drain: long bars over a dark bed, a bar across each metre, between two irons."""
    l = math.dist(a, b)
    with k.at(*a, z, math.atan2(b[1] - a[1], b[0] - a[0])):
        for y, t in ((-w / 2, 0.022), (w / 2, 0.022), (-w / 6, 0.012), (w / 6, 0.012)):
            k.box(0, l, y - t, y + t, -0.02, 0.012, TRIM)
            without(k, 0, 3, 5)
        n = int(l / 3)
        for i in range(n + 1):
            k.box(i * l / n - 0.015, i * l / n + 0.015, -w / 2, w / 2, -0.02, 0.008, TRIM)
            without(k, 0, 2, 4)


def basin_rim(k, o, z, h, wide, every=2.3):
    """The rim of a basin (a convex outline, its outer side): a foot, a wall set back, a coping of jointed stones."""
    run(k, o, nosed(-0.12, 0.05, z - 0.02, z + 0.09, 0.03, 1), DECK, True, (0, 5))
    run(k, o, (rect(-wide + 0.05, -0.05, z - 0.02, z + h - 0.06), [0] * 4), DECK, True, (0, 2))
    coursed(k, o, nosed(-wide, 0.0, z + h - 0.085, z + h, 0.03, 1), DECK, every, 0.012, True)
