"""More towers of the city's own style: ten slender ones and four that cover several blocks. The same words as in
recettes.py: masses split by a lit cleft, slabs slid over one another, ribs that leave the walls and fly. All of
them are broadest at the foot and finest at the head; no two have the same outline."""
import math
import random
from kit import (BANDS, DECK, LAMP, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, curve, facet, grown, lerp, rect, ring, soft, square)
from grammaire import (SINK, basin, cleft, clutter, flute, glass_house, niche, pad, parapet, rib_hall, span, stratum)
from recettes import rooted


# ---- Words ----

def about(o, f, c=(0.0, 0.0), d=(0.0, 0.0)):
    """An outline drawn in round a point, and slid."""
    return [(c[0] + (x - c[0]) * f + d[0], c[1] + (y - c[1]) * f + d[1]) for x, y in o]


def turned(o, a, c=(0.0, 0.0)):
    s, t = math.sin(a), math.cos(a)
    return [(c[0] + (x - c[0]) * t - (y - c[1]) * s, c[1] + (x - c[0]) * s + (y - c[1]) * t) for x, y in o]


def sweep(k, path, w, h, side, n=(14, 6), mat=TRIM):
    """A bronze rib on a smooth way, from h[0] thick to h[1]. Too thin to be seen from afar."""
    if k.far:
        return
    q = curve(path, k.by(*n, 1))
    k.beam(q, w, [lerp(h[0], h[1], i / (len(q) - 1)) for i in range(len(q))], mat, side)


def fly(k, a, b, w, h, n=(8, 3), mat=TRIM):
    """A flying arch: it leaves a upright and comes level to b, higher up."""
    if k.far:
        return
    m = k.by(*n, 1)
    q = [(lerp(a[0], b[0], 1 - math.cos(PI / 2 * i / m)), lerp(a[1], b[1], 1 - math.cos(PI / 2 * i / m)), lerp(a[2], b[2], math.sin(PI / 2 * i / m))) for i in range(m + 1)]
    k.beam(q, w, [lerp(h[0], h[1], i / m) for i in range(m + 1)], mat, (a[1] - b[1], b[0] - a[0], 0))


def bay(k, o, z0, z1, pitch, open_, back=None, head=6.0, crest=2.6, oriels=0, seed=0, round_=False):
    """A piece of tower as `flute` makes them, grooved only on some of its sides: the others lean on
    something."""
    r, mur, (share, depth) = random.Random(seed * 5 + len(o)), k.style["mur"], k.style["cannelure"]
    back = k.style["fonds"][1] if back is None else back
    with k.part():
        with k.heap("body"):
            if k.near:
                p, e = facet(o, 0.9)
                # (The sides that are not cut have their windows in their matter.)
                k.loft([(p, z0), (p, z0 + 0.02), (p, z1 - 0.9), (grown(p, -0.7), z1)], [mur], ROOF, TRIM, (0, 0, 2), e, {2 * j + 1: PIERS for j in range(len(o)) if j not in open_})
            else:
                k.prism(o, z0, z1, PIERS)
        if not k.near:
            return
        for j in open_:
            a, b = o[j], o[(j + 1) % len(o)]
            l = math.dist(a, b)
            n = max(1, round(l / pitch))
            step, deep = l / n, pitch * depth
            with k.wall(a, b):
                with k.heap("cut"):
                    for i in range(n):
                        niche(k, step * (i + 0.5), step * share, z0 + 1.5, z1 - head, deep, back, round_, mur)
                for i in range(1, n, 2) if crest else ():
                    k.box(step * (i - 0.2), step * (i + 0.2), z1 - head * 0.8, z1 + crest, -1.4, 0.7, mur)
                for _ in range(oriels):
                    m, t = step * 0.44, r.uniform(10, 18)
                    x, y = step * (r.randrange(n) + 0.5), r.uniform(z0 + 4, max(z0 + 5, z1 - head - 20))
                    k.box(x - m, x + m, y, min(y + t, z1 - head - 1), -deep - 0.3, 0.4 * pitch, r.choice(k.style["caissons"]), ROOF)
                    k.box(x - m - 0.5, x + m + 0.5, y - 1.2, y + 0.4, -deep - 0.3, 0.4 * pitch + 0.6, k.style["metal"])


def piece(k, o, z0, z1, pitch, **more):
    """A piece among many: from the middle distance only its mass is left."""
    if k.near:
        flute(k, o, z0, z1, pitch, more.pop("back", None), **more)
    else:
        with k.part(), k.heap("body"):
            k.prism(o, z0, z1, PIERS)


def hung(k, x, y, z0, z1, w):
    """The rod something hangs from (a part of its own: never one of the details left out)."""
    with k.part(late=True), k.heap("body"):
        k.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, TRIM)


def spire(k, *a):
    """The mast at the top (a part of its own: it is never left out)."""
    with k.part(late=True), k.heap("body"):
        k.mast(*a)


def podium(k, q, z0, z1, sides, count=5):
    """The street storeys of one block of several: great piers under a slab, and glass set back behind them, on
    the sides (-y, +x, +y, -x) that look out."""
    x0, x1, y0, y1 = q
    if k.far:
        return
    if not k.near:
        return k.box(*q, z0, z1, PIERS, ROOF)
    w = 4.2
    with k.heap("body"):
        k.box(x0 + w * (3 in sides), x1 - w * (1 in sides), y0 + w * (0 in sides), y1 - w * (2 in sides), z0, z1 - 3, BANDS, ROOF)
        k.mass(*q, z1 - 7, z1, STONE, bevel=0.6)
        for n in sides:
            a, b = (x0, x1) if n in (0, 2) else (y0, y1)
            for i in range(count + 1):
                c = lerp(a + 3.3, b - 3.3, (i / count) ** (1.12 if n % 2 else 0.9))
                p = {0: (c - 2.4, c + 2.4, y0 + 0.4, y0 + w + 1), 1: (x1 - w - 1, x1 - 0.4, c - 2.4, c + 2.4), 2: (c - 2.4, c + 2.4, y1 - w - 1, y1 - 0.4), 3: (x0 + 0.4, x0 + w + 1, c - 2.4, c + 2.4)}[n]
                k.box(*p, z0, z1 - 6.5, STONE)


def slot(k, turn, half, deep, z0, z1, wide, lit=True):
    """A piece of cleft in a mass that turns: cut in from one side, lined with bronze, a line of light in it."""
    with k.at(turn=turn):
        with k.heap("cut"):
            k.box(half - deep, half + 6, -wide / 2, wide / 2, z0, z1, TRIM)
        if lit and k.near:
            with k.heap("last"):
                k.box(half - deep - 0.4, half - deep + 0.35, -0.35, 0.35, z0 + 1.5, z1 - 1.5, LAMP)


def gallery(k, c, r, n, z0, z1, turn=0.0, posts=1):
    """An open storey between two masses: glass set back behind bronze posts, under a slab."""
    o = ring(*c, r, n, turn)
    if k.far:
        return
    k.prism(about(o, 0.86, c), z0 - SINK, z1 + SINK, BANDS)
    k.prism(about(o, 1.06, c), z1 - 1.6, z1 + 0.4, STONE, DECK, TRIM, bevel=0.3)
    if k.near:
        for i in range(n * posts):
            j, t = divmod(i, posts)
            (x0, y0), (x1, y1) = o[j], o[(j + 1) % n]
            x, y = lerp(x0, x1, t / posts), lerp(y0, y1, t / posts)
            with k.at(x, y, 0, math.atan2(y - c[1], x - c[0])):
                k.box(-1.6, 0.3, -0.55, 0.55, z0 - SINK, z1 - 1.4, TRIM)


def bed(k, p, z, r):
    """A garden box of a terrace: a kerb, and what grows in it."""
    k.box(*p, z - SINK, z + 0.7, k.style["mur"], DECK)
    if min(p[1] - p[0], p[3] - p[2]) > 2.4:
        a, b = r.uniform(0.1, 0.4), r.uniform(0.6, 0.9)
        q = (lerp(p[0], p[1], a), lerp(p[0], p[1], b), p[2] + 0.6, p[3] - 0.6) if p[1] - p[0] > p[3] - p[2] else (p[0] + 0.6, p[1] - 0.6, lerp(p[2], p[3], a), lerp(p[2], p[3], b))
        k.box(*q, z + 0.5, z + r.uniform(1.5, 3), SHELL)


def roof(k, p, z, s, what=None):
    """What a terrace of a tower carries: a hall, a garden, water, plant."""
    if k.far:
        return
    r = random.Random(s)
    w, d = p[1] - p[0], p[3] - p[2]
    if min(w, d) < 4:
        return
    what = what or r.choice(("hall", "garden", "water", "garden", "slabs"))
    if not k.near and what != "hall":
        return
    if what == "hall":
        rib_hall(k, p, z, min(min(w, d) * 0.6, 14), 7.5)
    elif what == "water":
        basin(k, rect(p[0], lerp(p[0], p[1], 0.62), p[2], p[3]), z)
        bed(k, (lerp(p[0], p[1], 0.7), p[1], p[2], p[3]), z, r)
    elif what == "garden":
        m = max(2, min(4, int(max(w, d) / 8)))
        for i in range(m):
            a, b = i / m + 0.06, (i + 1) / m - 0.06
            q = (lerp(p[0], p[1], a), lerp(p[0], p[1], b), p[2] + r.uniform(0, 0.35) * d, p[3]) if w > d else (p[0], p[1] - r.uniform(0, 0.35) * w, lerp(p[2], p[3], a), lerp(p[2], p[3], b))
            bed(k, q, z, r)
    elif what == "slabs":
        stratum(k, p, z, z + 5)
        stratum(k, (lerp(p[0], p[1], 0.18), p[1] - 0.6, p[2] + 0.6, lerp(p[2], p[3], 0.72)), z + 5, z + 9)
    else:
        clutter(k, p, z, 7, 4, s, False)


# ---- Towers ----

def tour1(k, p, s):
    """A great sail of dwellings: one edge sheer as a mast, the other drawn in ever faster on the way up; the
    cleft parts it all along, and a rib flies before its curved edge."""
    rooted(k, facet(rect(-78, 78, -70, 66), 12)[0] if not k.far else rect(-78, 78, -70, 66), 58, 860)
    flute(k, rect(-71, 73, -61, 57), 54, 98, 16, head=8, round_=True, crest=0)
    if not k.far:
        flute(k, rect(-62, 60, -48, 45), 94, 130, 13, BANDS, head=5, crest=3)
    flute(k, rect(-50, 8, -44, -16), k.by(126, 126, 94), 236, 11, oriels=2, seed=s + 1, crest=4)
    flute(k, rect(-34, 34, 14, 40), k.by(126, 126, 94), 188, 11, BANDS, oriels=1, seed=s + 2, crest=4)
    z0, z1, low, xm = k.by(126, 126, 94), 800, 668, -47
    m = k.by(9, 7, 4)
    edge = lambda t: xm + 113 * (1 - t ** 1.75) ** 0.78
    marks = [lerp(z0, z1, (i / m) ** 0.93) for i in range(m + 1)]
    marks[min(range(m), key=lambda i: abs(marks[i] - low))] = low
    way = []
    for i, (a, b) in enumerate(zip(marks, marks[1:])):
        t = (lerp(a, b, 0.55) - z0) / (z1 - z0)
        x1, d = edge(t), 29 * (1 - 0.42 * t)
        at = lambda f, y: (lerp(xm, x1, f), y * d)
        o = [at(0, -0.62), at(0.32, -1), at(0.72, -0.72), at(1, 0), at(0.72, 0.72), at(0.32, 1), at(0, 0.62)]
        if k.far:
            o = [at(0, -0.85), at(0.6, -0.85), at(1, 0), at(0.6, 0.85), at(0, 0.85)]
        if a >= low - 1:
            # (Above, only one of its two halves goes on.)
            o = [(xm, 3.4), (x1, 3.4)] + [q for q in o if q[1] > 4]
        flute(k, o, a - 4, b, lerp(9.6, 7.6, t), (PIERS, BANDS)[i % 2], oriels=2 if i in (1, 3, 5) else 0, seed=s + 10 + i, crest=3, head=5)
        way.append((x1 + 3.6, 0, b - 3))
        if not k.far and i < m - 1:
            for y in (-6, 7) if k.near else (-6,) if i % 2 == 0 else ():
                k.bar((x1 - 14, y, b - 9), (x1 + 3.6, 0, b - 5), 0.9, 1.2, TRIM)
    # The rib of the curved edge, those of the mast, which close over the head.
    sweep(k, [(way[0][0] + 3, 0, 96)] + way + [(xm + 13, 0, 838)], 3.4, (7, 2.4), (0, 1, 0), (20, 9))
    for y in (-8.5, 8.5):
        sweep(k, [(xm - 1.6, y, 100), (xm - 1.6, y, 420), (xm - 1.6, y, 640 if y < 0 else 780), (xm + 3, y * 0.9, 690 if y < 0 else 822)], 2.4, (4.5, 2), (0, 1, 0), (6, 3))
    cleft(k, (-154, 90, -3.1, 3.1), 78, 690 if not k.far else 640, 52, top=low, deep=22)
    glass_house(k, xm + 16, -9.5, 6.5, low - 1, low + 22, 6, 0.2, 0.3)
    roof(k, (-26, 4, -40, -20), 236, s + 3, "hall")
    roof(k, (-30, 30, 17, 37), 188, s + 4, "garden")
    roof(k, (38, 58, -44, -14), 130, s + 5, "slabs")
    roof(k, (38, 58, 16, 42), 130, s + 6, "plant")
    roof(k, (12, 56, -58, -50), 98, s + 7, "garden")
    spire(k, xm + 9, 9, 797, 1.6, 62, 6)
    if not k.far:
        k.mast(xm + 5, 11, 797, 0.8, 34, 5)


def tour2(k, p, s):
    """Seven shafts in a bundle that end one after the other, in a spiral round the tallest; from each roof
    an arch flies up to the next."""
    rooted(k, facet(rect(-92, 90, -88, 90), 26)[0] if not k.far else rect(-84, 82, -80, 82), 56 if not k.far else 92, 720)
    if not k.far:
        flute(k, facet(rect(-83, 81, -79, 81), 26)[0], 52, 92, 20, head=7, round_=True, crest=0)
    tops, sizes = (566, 482, 404, 330, 262, 200), (25, 24, 25.5, 24.5, 26, 25)
    shafts = [((0, 0), 28, 648, None)]
    for i, (top, r) in enumerate(zip(tops, sizes)):
        a = 0.35 + TAU * i / 6
        shafts.append(((50 * math.cos(a), 50 * math.sin(a)), r, top, a))
    for i, (c, r, top, a) in enumerate(shafts):
        turn = 0.35 + PI / 6
        o = ring(*c, r, 6, turn)
        if k.far:
            flute(k, turned(square(*c, r * 1.72), 0.35, c) if i else o, 88, top - 16, 9)
            continue
        # Each in three pieces, the upper slid toward the middle.
        cut = ((lerp(88, top, 0.55), 1.0), (lerp(88, top, 0.86), 0.86), (top, 0.66))
        if not k.near or top < 300:
            cut = ((lerp(88, top, 0.80), 1.0), (top, 0.72))
        z, slid = 88, 0.0
        for j, (z1, f) in enumerate(cut):
            q = about(o, f, c, (-slid * math.cos(a), -slid * math.sin(a)) if a is not None else (0, 0))
            piece(k, q, z - 4, z1, 11, back=(PIERS, BANDS)[(i + j) % 2], head=5, crest=3 if j == 0 else 0, oriels=1 if j == 0 else 0, seed=s + 10 * i + j)
            z, slid = z1, slid + r * 0.10
        at = (c[0] - slid * math.cos(a), c[1] - slid * math.sin(a)) if a is not None else c
        if i in (0, 2, 5):
            glass_house(k, *at, r * 0.4, top - 1, top + r * (0.9 if i else 1.1), 6, turn, 0.3)
        else:
            k.mast(*at, top - 1, 0.9, r * 1.9, 5)
    if not k.far:
        for i in range(1, 7):
            (x, y), r, top, a = shafts[i]
            (u, v), q, up, b = shafts[i - 1]
            # Up to the neighbour (the first: to the middle one).
            f = 30 / math.dist((x, y), (u, v))
            for t in ((-0.36, 0.36) if k.near else (0,)):
                nx, ny = (y - v) / 50 * r * t, (u - x) / 50 * r * t
                fly(k, (x + (x - u) * 0.30 + nx, y + (y - v) * 0.30 + ny, lerp(88, top, 0.86) - 6), (lerp(x, u, 1 - 0.45 * f) + nx, lerp(y, v, 1 - 0.45 * f) + ny, min(top + 58, up - 8)), 1.8, (4, 2.2))
        for i in range(1, 7):
            # Light in the seams, and spans across them.
            a, top = shafts[i][3], shafts[i][2]
            with k.at(turn=a):
                if k.near:
                    k.box(20, 26.4, -0.5, 0.5, 96, top * 0.8, LAMP)
                for z in (lerp(100, top, 0.3), lerp(100, top, 0.62))[: k.by(2, 1, 0)]:
                    k.box(20, 34, -4, 4, z, z + 4, TRIM, DECK)
    spire(k, 0, 0, 646 if not k.far else 626, 1.8 if not k.far else 5, 73 if not k.far else 93, 6)


def boat(x0, x1, y, t, c):
    """A long outline with both ends brought to a blunt point."""
    return [(x0, y - t * 0.16), (x0 + c, y - t / 2), (x1 - c, y - t / 2), (x1, y - t * 0.16), (x1, y + t * 0.16), (x1 - c, y + t / 2), (x0 + c, y + t / 2), (x0, y + t * 0.16)]


def tour3(k, p, s):
    """Three thin leaves side by side, slid along the two clefts between them, each cut aslant at its own
    height the other way from the last."""
    rooted(k, facet(rect(-78, 78, -60, 62), 10)[0] if not k.far else rect(-78, 78, -60, 62), 60, 760)
    flute(k, rect(-71, 71, -53, 55), 56, 100, 15, head=8, round_=True, crest=0)
    leaves = ((-25.5, -62, 34, 548, 0.0), (0.0, -45, 48, 716, PI), (25.5, -30, 63, 404, 0.0))
    for i, (y, x0, x1, top, fall) in enumerate(leaves):
        t, z = (20.0, 21.0, 20.0)[i], 96
        cuts = ((0.40, 0.0, 0.0), (0.72, 0.17, 0.05), (1.0, 0.34, 0.12))
        if k.far:
            cuts = cuts[::2] if i == 1 else cuts[1:2] + cuts[2:]
        for j, (f, u, v) in enumerate(cuts):
            # Drawn in at the end its roof falls to.
            a, b = (u, v) if fall else (v, u)
            z1, l = lerp(96, top, f), x1 - x0
            last = j == len(cuts) - 1
            o = boat(x0 + l * a, x1 - l * b, y, t * (1 - 0.08 * j), 13 - 2 * j) if not k.far else rect(x0 + l * a + 2, x1 - l * b - 2, y - t / 2, y + t / 2)
            half = (l * (1 - a - b)) * 0.5
            flute(k, o, z - 4, z1 - (half * 0.55 if last else 0), 8.4 - 0.5 * j, (PIERS, BANDS)[(i + j) % 2], oriels=3 if j < 2 else 0, seed=s + 10 * i + j, crest=4, head=5,
                  beams=(lerp(z, z1, 0.52),) if j == 0 else (), shear=(fall, 0.55) if last else None)
            z = z1
        # A blade of bronze up each end.
        l, e = x1 - x0, x0 if fall else x1
        g = -1 if fall else 1
        q = [(e + g * 1.6, y, 100), (e + g * 1.6, y, lerp(96, top, 0.40)), (e - g * (l * 0.17 - 1.6), y, lerp(96, top, 0.46)), (e - g * (l * 0.17 - 1.6), y, lerp(96, top, 0.72)), (e - g * (l * 0.34 - 1.6), y, lerp(96, top, 0.78))]
        if not k.far:
            k.beam(q, 2.2, 4.0, TRIM, (0, 1, 0))
            e = x1 if fall else x0
            k.beam([(e - g * 1.4, y, 100), (e - g * 1.4, y, lerp(96, top, 0.40)), (e + g * (l * 0.05 - 1.2), y, lerp(96, top, 0.43)), (e + g * (l * 0.05 - 1.2), y, lerp(96, top, 0.72)), (e + g * (l * 0.12 - 1.2), y, lerp(96, top, 0.76)), (e + g * (l * 0.12 + 3), y, top + 12)], 2.2, 3.4, TRIM, (0, 1, 0))
    cleft(k, (-90, 90, -14.9, -10.6), 74, 470, 44, top=430, deep=44)
    cleft(k, (-90, 90, 10.6, 15.2), 74, 420, 40, top=320, deep=44)
    if not k.far:
        # Arches from the low leaf to the middle one, from the south one over its roof.
        for x, z in ((-10, 318), (4, 306), (18, 294))[:: k.by(1, 2, 1)]:
            fly(k, (x, 32.4, z), (x, 7.6, z + 158), 2.0, (5, 2.6))
        for x, z in ((-4, 452), (8, 440), (20, 428))[:: k.by(1, 2, 1)]:
            fly(k, (x, -32.4, z), (x, -7.6, z + 176), 2.0, (5, 2.6))
        for i, (x, z) in enumerate(((-30, 170), (22, 214), (-12, 300), (30, 330), (-38, 372), (14, 420))):
            span(k, (x, -17), (x + 3, -8), z, (8, 5)[i % 2], 3.0)
        for i, (x, z) in enumerate(((36, 150), (-10, 196), (18, 262), (40, 318))):
            span(k, (x, 8), (x - 3, 18), z, (6, 9)[i % 2], 3.0)
        # Boxes slid out of the lower leaves, across.
        for q, z in ((rect(-22, 4, -47, -33), (140, 196)), (rect(12, 40, 33, 48), (120, 168)), (rect(-60, -38, -40, -32), (230, 262))):
            flute(k, q, z[0] if z[0] > 200 else 96, z[1], 8, BANDS, crest=2, head=4)
        k.mast(30, 0, 640, 1.0, 100, 5)
    roof(k, (46, 68, -48, -16), 100, s + 41, "slabs")
    roof(k, (-68, -40, 18, 50), 100, s + 42, "hall")
    roof(k, (-20, 2, -46, -36), 196, s + 43, "garden")
    spire(k, 38 if not k.far else 34, 0, 640, 1.6, 119, 6)


def tour4(k, p, s):
    """Two legs of slid slabs that lean on one another over an empty nave, meet, and go on as one spire; a
    lantern hangs where they part."""
    m, z0, z1 = k.by(9, 7, 3), 88 if not k.far else 54, 424
    rooted(k, facet(rect(-69, 69, -44, 44), 9)[0] if not k.far else rect(-69, 69, -44, 44), 58, 600)
    for g in (-1, 1) if not k.far else ():
        flute(k, rect(*sorted((g * 21, g * 67)), -37, 37), 54, 92, 13, head=7, round_=True, crest=0)
    ins, outs = [], []
    for i in range(m):
        t = (i + 0.3) / m
        a, b = lerp(z0, z1, i / m), lerp(z0, z1, (i + 1) / m)
        w, d = lerp(38, 21, t), lerp(54, 27, t)
        c = max(45 * (1 - t ** 1.5), w / 2 + 2.6)
        for g in (-1, 1):
            slip = 1.6 * math.sin(i * 2.1 + g)
            o = soft(g * c, slip, w, d, 5, 1) if not k.far else square(g * c, slip, w, d)
            piece(k, o, a - 3, b, 7.6, back=(PIERS, BANDS)[(i + (g > 0)) % 2], head=4, crest=2, oriels=1 if i in (1, 2, 4) else 0, seed=s + 2 * i + g)
        ins.append((c - w / 2, a))
        outs.append((c + w / 2, b))
    # The one that they become.
    flute(k, soft(-3, 0, 37, 23, 4, 1) if not k.far else square(-3, 0, 37, 23), z1 - 6, 492, 7, head=4, crest=2.5, seed=s + 31)
    flute(k, soft(-6, 0, 22, 17, 3, 1) if not k.far else square(-6, 0, 22, 17), 488, 532, 6, BANDS, head=4, crest=2, seed=s + 32)
    if not k.far:
        cleft(k, (-2.7, 2.7, -40, 40), 300, 486, 40, top=440, deep=9)
        glass_house(k, -6, 0, 6.4, 530, 552, 6, 0.0, 0.3)
        for g in (-1, 1):
            # A rib down each back, off the wall; two under each belly, which draw the pointed arch.
            path = [(g * (outs[0][0] + 3), 0, 56), (g * (outs[0][0] + 3), 0, outs[0][1])] + [(g * (x + 3), 0, z) for x, z in outs[1:]] + [(g * 17 - 3, 0, 470), (g * 9 - 6, 0, 540)]
            for y in (-9, 9) if k.near else (0,):
                k.beam([(x, y * (1 - 0.4 * j / len(path)), z) for j, (x, _, z) in enumerate(path)], 2.0, [lerp(5.5, 1.8, j / (len(path) - 1)) for j in range(len(path))], TRIM, (0, 1, 0))
            under = [(x, z) for x, z in ins if x > 4]
            for y in (-15, 15) if k.near else (0,):
                k.beam([(g * (under[0][0] - 1), y, 60)] + [(g * (x - 1), y * (1 - 0.25 * j / len(under)), z) for j, (x, z) in enumerate(under)] + [(g * 2.4, y * 0.72, under[-1][1] + 62)], 2.2, 3.0, TRIM, (0, 1, 0))
        # Bridges over the nave, and what hangs in it.
        span(k, (-30, -8), (30, -4), 122, 8, 3.4)
        span(k, (-27, 9), (27, 6), 176, 6, 3.0)
        span(k, (-18, -7), (18, -7), 236, 5, 2.6)
        glass_house(k, 0, 0, 6.4, 196, 222, 6, 0.3, 0.0)
        hung(k, 0, 0, 221, 288, 1.0)
        with k.part(late=True), k.heap("body"):
            k.box(-15, 15, -1, 1, 286, 289, TRIM)
        k.lathe([(0, 186), (3.4, 193), (6.8, 196.2), (0, 196.4)], 6, TRIM, (0, 0), turn=0.3, flags=(0,))
    for g in (-1, 1):
        roof(k, (*sorted((g * 28, g * 62)), 28.5, 35.5), 92, s + 50 + g, "garden")
        roof(k, (*sorted((g * 28, g * 62)), -35.5, -28.5), 92, s + 52 + g, "garden")
    spire(k, -6, 0, 531, 1.5, 68, 6)


def tour5(k, p, s):
    """A needle on a mountain: tiers that shrink fast, then hardly at all, four ribs sweeping up their corners;
    the cleft makes two needles of its upper half."""
    tiers = ((54, 58, 94), (43, 92, 138), (34, 136, 196), (26.5, 194, 276), (21, 274, 384), (17, 382, 510), (13.8, 508, 640), (10.8, 638, 742))
    rooted(k, facet(rect(-59, 59, -59, 59), 14)[0] if not k.far else rect(-59, 59, -59, 59), 62, 900)
    way = [(76, 0), (76, 60)]
    if k.far:
        tiers = (tiers[0], (40, 92, 160), (29, 158, 276), (19.5, 274, 510), (12.8, 508, 742))
    for i, (h, z0, z1) in enumerate(tiers):
        d = (0.8 * math.sin(i * 2.2), 1.2 * math.cos(i * 1.7)) if 0 < i < 5 else (0, 0)
        o = soft(*d, 2 * h, 2 * h, h * 0.30, 1) if not k.far else square(0, 0, 2 * h)
        flute(k, o, z0, z1, lerp(11.5, 6.4, min(1, i / 5)), (PIERS, BANDS)[i % 2], head=5 if i > 2 else 6, crest=3, round_=i in (0, 2), oriels=(0, 0, 1, 1, 2, 2, 1, 0)[i], seed=s + i, beams=(lerp(z0, z1, 0.5),) if z1 - z0 > 100 else ())
        way.append((h * 1.27 + (3.4 if i < 4 else 1.8), z1 - 2))
    cleft(k, (-2.1, 2.1, -70, 70), 74, 760, 46, top=700, deep=10)
    with k.heap("cut"):
        # One of the two ends lower.
        k.box(-30, -2.0, -30, 30, 688, 800, ROOF)
    if not k.far:
        for i in range(4):
            a = PI / 4 + PI / 2 * i
            c, q = math.cos(a), math.sin(a)
            top = (770, 700, 640, 716)[i]
            path = [(r * c, r * q, z) for r, z in way if z < top - 30] + [(9.6 * c, 9.6 * q, top)]
            sweep(k, path, 2.8, (7.5, 1.8), (-q, c, 0), (20, 9))
            if k.near:
                for j in (1, 2, 3, 4):
                    h, z0, z1 = tiers[j]
                    k.bar((h * 0.9 * c, h * 0.9 * q, z1 - 14), ((h * 1.27 + 5) * c, (h * 1.27 + 5) * q, z1 - 8), 1.0, 1.3, TRIM)
        # Collars: a storey of glass and a walk round it.
        for i, (z, h) in enumerate(((276, 23), (510, 15.4), (640, 12.2))):
            o = soft(0, 0, 2 * h + 3, 2 * h + 3, h * 0.3, 1)
            k.prism(o, z - 0.6, z + 1.2, STONE, DECK, TRIM, bevel=0.3)
            parapet(k, o, z + 1.2, 1.1, 0.3, TRIM)
    spire(k, 5.4, 0, 740, 2.4, 159, 6)
    if not k.far:
        glass_house(k, -5.4, 0, 3.6, 687, 702, 6, 0.0, 0.3)
        k.mast(6.4, 5, 740, 0.7, 64, 5)
        k.mast(6.0, -6, 740, 0.6, 44, 5)
    for i, (h, w, z) in enumerate(((54, 43, 94), (43, 34, 138))):
        for g in (-1, 1):
            roof(k, (-w * 0.6, w * 0.6, *sorted((g * (w + 1.6), g * (h - 1.6)))), z, s + 20 + 3 * i + g, ("garden", "water")[(i + (g > 0)) % 2])
            roof(k, (*sorted((g * (w + 1.6), g * (h - 1.6))), -w * 0.6, w * 0.6), z, s + 30 + 3 * i + g, ("hall", "garden")[i])


def tour6(k, p, s):
    """A slender screw: square storeys heaped by fifty metres, each heap turned a little from the last, the cleft
    turning with them and four ribs winding up its corners."""
    m, z0, z1 = k.by(12, 12, 4), 92, 606
    rooted(k, facet(rect(-49, 49, -49, 49), 8)[0] if not k.far else rect(-46, 46, -46, 46), 58 if not k.far else 94, 700)
    if not k.far:
        flute(k, square(0, 0, 88), 54, 96, 12, head=7, round_=True, crest=0)
    half = lambda t: lerp(35, 13.5, t ** 0.85)
    turn = lambda t: 0.25 + 1.75 * t
    corners = []
    for i in range(m):
        t, a, b = i / (m - 1), lerp(z0, z1, i / m), lerp(z0, z1, (i + 1) / m)
        h, g = half(t), turn(t)
        c = (1.2 * math.sin(i * 2.4), 1.2 * math.cos(i * 2.4)) if not k.far else (0, 0)
        o = [(c[0] + x * math.cos(g) - y * math.sin(g), c[1] + x * math.sin(g) + y * math.cos(g)) for x, y in rect(-h, h, -h, h)]
        piece(k, o, a - 3 if i or not k.far else 54, b, lerp(9.4, 6.6, t), back=(PIERS, BANDS)[i % 2], head=4.5, crest=2.2 if i % 2 else 0, oriels=1 if i in (1, 3, 4, 7) else 0, seed=s + i)
        if k.near:
            parapet(k, grown(o, -0.4), b, 1.1, 0.35, TRIM if i % 2 else STONE)
        if not k.far:
            for q in (0, PI):
                slot(k, g + q, h, h * 0.55, a + 2, b - 2, lerp(5.0, 3.2, t), i % 2 == 0)
        corners.append((h * 1.414 + 1.6, g + PI / 4, b - 3))
    # What winds up it: through the corners, from the crust.
    for q in range(4) if k.near else (0, 2) if not k.far else ():
        pts = [((52 if q % 2 else 56) * math.cos(corners[0][1] + PI / 2 * q - 0.2), 52 * math.sin(corners[0][1] + PI / 2 * q - 0.2), 40)]
        pts = [(min(max(x, -48.5), 48.5), min(max(y, -48.5), 48.5), z) for x, y, z in pts]
        pts += [(r * math.cos(a + PI / 2 * q), r * math.sin(a + PI / 2 * q), z) for r, a, z in corners[: (12, 9, 11, 8)[q]]]
        r, a, z = corners[(12, 9, 11, 8)[q] - 1]
        pts += [((r - 7) * math.cos(a + 0.12 + PI / 2 * q), (r - 7) * math.sin(a + 0.12 + PI / 2 * q), z + 16)] if q else []
        r, a, z = corners[-1]
        pts += [(9 * math.cos(a + 0.4 + PI / 2 * q), 9 * math.sin(a + 0.4 + PI / 2 * q), 640)] if q == 0 else []
        k.pipe(pts, 1.5, k.by(5, 3, 3), TRIM)
    if not k.far:
        flute(k, ring(0, 0, 11.5, 6, 0.2), z1 - 3, 634, 6, BANDS, head=3, crest=2, seed=s + 30)
    if not k.far:
        glass_house(k, 0, 0, 5.6, 633, 650, 6, 0.2, 0.3)
        k.mast(6, 4, 633, 0.7, 40, 5)
    for i, q in enumerate(((-41, -20, -41, -30), (24, 41, -41, -26), (-41, -30, 14, 41), (12, 41, 32, 41))):
        roof(k, q, 96, s + 40 + i, ("garden", "plant", "water", "garden")[i])
    spire(k, 0, 0, 633 if not k.far else 600, 1.6 if not k.far else 4, 66 if not k.far else 99, 6)


def tour7(k, p, s):
    """A gate of the city: a street goes through its foot under a vault a hundred metres high, and arches on
    piers of unequal height hold what it carries."""
    rooted(k, facet(rect(-54, 54, -36, 36), 7)[0] if not k.far else rect(-54, 54, -36, 36), 54, 480)
    if not k.far:
        flute(k, rect(-51, 51, -31, 31), 50, 74, 10, head=5, crest=0, round_=True)
    # What it carries, drawn in from one side, then from the other.
    flute(k, rect(-33, 31, -22, 21), k.by(70, 70, 50), 262, 7.6, oriels=3, seed=s, crest=3.5, beams=(214,))
    flute(k, rect(-29, 22, -17, 18), 258, 328, 7.2, BANDS, oriels=2, seed=s + 1, crest=3)
    flute(k, rect(-17, 19, -14, 12), 324, 382, 6.6, oriels=1, seed=s + 2, crest=3)
    flute(k, rect(-12, 11, -10, 9), 378, 414, 6, BANDS, head=4, crest=2.5, seed=s + 3)
    # The vault, right through, and a slit over it.
    with k.heap("cut"), k.wall((-100, 0), (100, 0)):
        k.arch(99, 25, 78, 186, -60, 60, TRIM, TRIM, n=k.by(12, 6, 3))
    cleft(k, (-3.2, 1.2, -60, 60), 196, 420, 40, top=372, deep=9)
    if not k.far:
        for g in (-1, 1):
            with k.wall((-100, 0), (100, 0)) if g < 0 else k.wall((100, 0), (-100, 0)):
                # Its frame: three ribs, each further out, round the opening.
                for j, (r, out) in enumerate(((13.4, 23.4), (15.8, 22.6))[: k.by(2, 1, 0)]):
                    x = 99 if g < 0 else 101
                    n = k.by(10, 5, 1)
                    q = [(x - r, 74, out)] + [(x - r * math.cos(PI * i / n), 173.5 + r * math.sin(PI * i / n), out) for i in range(n + 1)] + [(x + r, 74, out)]
                    k.beam(q, 3.0, 1.8, (TRIM, STONE)[j], (0, 0, 1))
        for i, z in enumerate((112, 146)):
            span(k, (-14, (-9, 8)[i]), (13, (-7, 9)[i]), z, 5, 2.4)
        # A lantern hangs in the vault.
        glass_house(k, -1, 0, 4.2, 132, 150, 6, 0.3, 0.0)
        hung(k, -1, 0, 149, 188, 0.8)
    # The piers and their arches.
    piers = ((-1, -15, 214, 296), (-1, 0, 178, 246), (-1, 15, 196, 300), (1, -14, 156, 240), (1, 1, 226, 306), (1, 14, 142, 226))
    if k.far:
        piers = (piers[0], piers[4])
    for i, (g, y, top, to) in enumerate(piers):
        x0, x1 = sorted((g * 43, g * 54))
        w = 6.4 if not k.far else 24
        o = rect(x0, x1, y - w / 2, y + w / 2)
        if k.far:
            with k.heap("body"):
                k.prism(o, 50, top - 20, STONE)
            continue
        with k.heap("body"):
            k.prism(o, 50, lerp(50, top, 0.62), STONE, bevel=0.4)
            k.prism(rect(x0 + (3 if g < 0 else 0), x1 - (3 if g > 0 else 0), y - w * 0.36, y + w * 0.36), 60, top, STONE, STONE, bevel=0.4)
        inner = -29 if g < 0 else 26
        for a, b, h in ((lerp(50, top, 0.5), lerp(50, to, 0.62), 3.6), (top - 16, to, 4.2)):
            fly(k, (g * 45.5, y, a), ((-29 if b < 262 else -26) if g < 0 else (27 if b < 262 else 20), y, b), 2.4, (h, 2.4))
        if k.near:
            k.mast(g * 46.5, y, top - 0.4, 1.7, 26, 4)
            k.box(x0 - 0.0 + 0.6, x1 - 0.6, y - w / 2 - 0.5, y + w / 2 + 0.5, lerp(50, top, 0.4), lerp(50, top, 0.4) + 2.2, TRIM)
            for t in (0.14, 0.27):
                z = lerp(74, top, t)
                k.box(x0 + 3, x1 - 3, y - w / 2 - 0.3, y + w / 2 + 0.3, z, z + 13, BANDS, TRIM)
    if not k.far:
        glass_house(k, -1, 0, 6, 412, 438, 6, 0.3, 0.3)
        k.mast(7, -6, 412, 0.7, 30, 5)
    roof(k, (-20, 20, 24, 30), 74, s + 21, "garden")
    spire(k, -1 if not k.far else 5, 0, 412, 1.5 if not k.far else 3, 67, 6)


def tour8(k, p, s):
    """A light over the city: a square keep, eight sides on it, then a drum, each a storey of glass under the
    next; arches lead from corner to corner to the lantern."""
    rooted(k, facet(rect(-64, 64, -64, 64), 12)[0] if not k.far else rect(-64, 64, -64, 64), 60, 520)
    if not k.far:
        flute(k, rect(-58, 58, -58, 58), 56, 88, 14, head=6, crest=0, round_=True)
    flute(k, rect(-46, 46, -47, 45), k.by(84, 84, 56), 178 if not k.far else 190, 9.4, oriels=2, seed=s, crest=4, beams=(130,))
    turn = PI / 8
    gallery(k, (0, 0), 39, 8, 178, 192, turn, 3)
    flute(k, ring(1, 0, 40, 8, turn), k.by(191, 191, 186), k.by(296, 296, 308), 8.6, BANDS, oriels=1, seed=s + 1, crest=3, beams=(246,))
    gallery(k, (1, 1), 28, 8, 296, 308, turn, 2)
    flute(k, ring(0, 1, 28.5, 12 if not k.far else 6, 0.1), k.by(307, 307, 304), k.by(388, 388, 398), 7.4, seed=s + 2, crest=3, beams=(350,), oriels=1)
    gallery(k, (0, 0), 20, 12 if not k.far else 6, 388, 398, 0.1, 1)
    flute(k, ring(0, 0, 19.5, 10 if not k.far else 5, 0.1), k.by(397, 397, 394), 430, 6.2, BANDS, head=4, seed=s + 3, crest=2)
    # The cleft in its south face only, in to the stair.
    if not k.far:
        with k.heap("cut"):
            k.box(-3.0, 2.4, -80, -12, 72, 440, TRIM)
        with k.heap("last"):
            k.box(-0.8, 0.2, -12.6, -11.5, 74, 422, LAMP)
            for i, z in enumerate((104, 140, 172, 214, 258, 326, 362)[:: k.by(1, 3, 1)]):
                k.box(-4, 3.4, (-44, -36, -28, -30, -24, -22, -18)[i], (-34, -27, -20, -22, -17, -15, -13)[i], z, z + 2.4, TRIM if i % 3 else BANDS)
        for i in range(8):
            # From the corners of the keep, two and two, onto the eight sides.
            a = PI / 4 + PI / 2 * (i // 2) + (0.16 if i % 2 else -0.16)
            c, q = math.cos(a), math.sin(a)
            if k.near or i % 2 == 0:
                fly(k, (58 * c, 58 * q, 150), (36 * c, 36 * q, 252 + 9 * (i % 3)), 2.4, (5.5, 2.6))
        for i in range(k.by(8, 4, 1)):
            a = turn + TAU * i / k.by(8, 4, 1)
            c, q = math.cos(a), math.sin(a)
            sweep(k, [(41.5 * c, 41.5 * q, 236), (41.5 * c, 41.5 * q, 300), (33 * c, 33 * q, 344 + 8 * (i % 2)), (28 * c, 28 * q, 376 + 6 * (i % 2))], 2.0, (3.6, 2), (-q, c, 0), (8, 4))
    # The light: glass drawn in, ribs that close over it.
    o = ring(0, 0, 14.5, 8 if not k.far else 5, turn)
    k.loft([(o, 428), (about(o, 0.94), 456), (about(o, 0.66), 474), (about(o, 0.2), 484)] if not k.far else [(o, 428), (about(o, 0.86), 460), ([(0, 0)], 519)], BANDS, SHELL, TRIM)
    if not k.far:
        k.box(-1.0, 1.0, -1.0, 1.0, 480, 488, LAMP)
        for i in range(k.by(8, 4, 1)):
            a = turn + TAU * i / k.by(8, 4, 1)
            c, q = math.cos(a), math.sin(a)
            sweep(k, [(17.8 * c, 17.8 * q, 404), (17.8 * c, 17.8 * q, 440), (15.6 * c, 15.6 * q, 464), (9 * c, 9 * q, 484), (0.8 * c, 0.8 * q, 494 + 2 * (i % 3))], 1.4, (3, 1.4), (-q, c, 0), (9, 5))
        for z, f in ((442, 1.02), (457, 1.0)):
            k.prism(about(o, f), z, z + 1.4, TRIM, TRIM, TRIM)
    for i, q in enumerate(((-55, -20, 48.5, 56), (4, 55, 48.5, 56), (48.5, 56, -40, 10), (-56, -48.5, -30, 30))):
        roof(k, q, 88, s + 20 + i, ("garden", "hall", "garden", "water")[i])
    if not k.far:
        spire(k, 0, 0, 480, 1.3, 39.5, 6)


def tour9(k, p, s):
    """A cross of four quarters that climb in stairs to one tower, none by the same steps; gardens on each
    step, halls in the corners between, a cleft along two of the arms."""
    rooted(k, facet(rect(-88, 88, -88, 88), 18)[0] if not k.far else rect(-88, 88, -88, 88), 46, 360)
    # (Turn, how high, its steps: how far each goes out, how high it is.)
    arms = ((0.0, 0, ((83, 0.30), (66, 0.46), (49, 0.68), (33, 0.92))), (PI / 2, 1, ((83, 0.24), (70, 0.36), (52, 0.52), (30, 0.78))),
            (PI, 2, ((82, 0.38), (58, 0.60), (40, 0.80))), (-PI / 2, 3, ((82, 0.21), (69, 0.32), (55, 0.43), (41, 0.55), (29, 0.68))))
    for turn, n, steps in arms:
        wide = (44, 40, 46, 38)[n]
        with k.at(turn=turn):
            z = 42
            for i, (out, up) in enumerate(steps if not k.far else steps[::2]):
                w = wide * (1 - 0.13 * i * k.by(1, 1, 2))
                slide = 1.6 * math.sin(2.2 * i + n)
                top = 42 + 270 * up
                bay(k, rect(6, out, slide - w / 2, slide + w / 2), 42, top, 8.8 if i < 2 else 7.6, (0, 1, 2), (PIERS, BANDS)[(i + n) % 2], head=5, crest=2.6 if i % 2 else 0, oriels=1 if i < 3 else 0, seed=s + 7 * n + i)
                if k.near:
                    parapet(k, rect(8, out - 0.5, slide - w / 2 + 0.5, slide + w / 2 - 0.5), top, 1.1, 0.4)
                # On the step: from the next riser to its edge.
                following = steps[i + 1][0] if i + 1 < len(steps) else 22
                if not k.far and out - following > 9:
                    roof(k, (following + 2, out - 2.6, slide - w / 2 + 3, slide + w / 2 - 3), top, s + 11 * n + i, ("garden", "hall", "water", "garden", "plant")[(i + n) % 5])
                z = top
            if not k.far:
                # A rib up each flight, from step to step.
                q = [(steps[0][0] + 3.4, 0, 44)] + [(o + 3.4, 0, 42 + 270 * u + 3) for o, u in steps] + [(18, 0, min(42 + 270 * steps[-1][1] + 34, 294))]
                for y in (-wide * 0.2, wide * 0.24) if k.near else (0,):
                    sweep(k, [(a, y, c) for a, _, c in q], 1.8, (4.4, 2.0), (0, 1, 0), (13, 6))
    # The tower they climb to.
    flute(k, soft(0, 0, 42, 40, 8, 1) if not k.far else square(0, 0, 40), 42, 300, 7.4, oriels=2, seed=s + 60, crest=3.5, beams=(270,))
    flute(k, soft(-3, 2, 28, 27, 6, 1) if not k.far else square(-3, 2, 27), 296, 326, 6.6, BANDS, head=4, crest=2.5, seed=s + 61)
    cleft(k, (22, 96, -2.4, 2.4), 56, 300, 40, top=150, deep=22)
    cleft(k, (-2.6, 2.0, 22, 96), 56, 280, 40, top=120, deep=22)
    if not k.far:
        glass_house(k, -3, 2, 7, 324, 340, 6, 0.3, 0.3)
        k.mast(9, -9, 299, 0.7, 40, 5)
        # In the corners between the arms: low halls and what lights them.
        for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            q = (*sorted((x * 27, x * 72)), *sorted((y * 27, y * (72 if i % 2 else 60))))
            if k.near:
                flute(k, rect(*q), 42, 64 + 5 * i, 9, BANDS, head=3, crest=0, seed=s + 70 + i)
                rib_hall(k, (q[0] + 4, q[1] - 4, q[2] + 4, q[3] - 14), 64 + 5 * i, 13, 6.5)
                roof(k, (q[0] + 4, q[1] - 4, q[3] - 11, q[3] - 3), 64 + 5 * i, s + 80 + i, "garden")
            else:
                k.box(*q, 42, 70 + 5 * i, BANDS, ROOF)
            fly(k, (x * 46, y * 46, 60), (x * 14.5, y * 14, 236 + 14 * i), 2.6, (6, 2.6), (10, 4))
    spire(k, -3, 2, 324, 1.2, 35.5, 6)


def tour10(k, p, s):
    """A hill of houses wound like a shell round a well of water: each house higher than the last and nearer
    the middle, their ribs drawn to one mast."""
    m = k.by(14, 14, 7)
    n = 18 if not k.far else 6
    rooted(k, ring(0, 0, 98.5, n, 0.1), 34, 320)
    c, begin, whole = (0.0, 0.0), -2.2, TAU * 0.94
    r = random.Random(s)
    tops = []
    for i in range(m):
        t = i / (m - 1)
        a, b = begin + whole * i / m - 0.012, begin + whole * (i + 1) / m + 0.012
        out, top = lerp(94, 62, t ** 1.1), lerp(56, 268, t ** 1.12)
        ins = 27 - 5 * t
        wedge = lambda r0, r1: [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a)), (r1 * math.cos(b), r1 * math.sin(b)), (r0 * math.cos(b), r0 * math.sin(b))]
        # Two or three steps down to the street, the inner the higher.
        steps = [(out, 34 + (top - 34) * 0.46), (lerp(ins, out, 0.68), 34 + (top - 34) * 0.76), (lerp(ins, out, 0.40), top)]
        if top < 90:
            steps = [(out, 34 + (top - 34) * 0.6), (lerp(ins, out, 0.55), top)]
        if k.far:
            steps = [(lerp(ins, out, 0.92), 34 + (top - 34) * 0.6), (lerp(ins, out, 0.5), top)] if i in (3, 5) else [(lerp(ins, out, 0.8), lerp(34, top, 0.85))]
        for j, (q, z) in enumerate(steps):
            last = j == len(steps) - 1
            # (Its flank toward the lower one, where it stands over it.)
            bay(k, wedge(ins, q), 30, z, 9.6 if j else 11, ((0, 1, 3) if i == 0 else (1, 2, 3) if i == m - 1 else (1, 3)) if last else ((0, 1) if i == 0 else (1, 2) if i == m - 1 else (1,)), (PIERS, BANDS)[(i + j) % 2], head=4.5, crest=2.2 if (i + j) % 3 == 0 else 0, oriels=1 if (i + j) % 4 == 1 and z > 80 else 0, seed=s + 5 * i + j)
            if not k.near:
                continue
            o = wedge(ins, q)
            parapet(k, grown(o, -0.6), z, 1.1, 0.4)
            mid, inner = (a + b) / 2, steps[j + 1][0] if not last else ins
            with k.at(turn=mid):
                w = 2 * inner * math.sin((b - a) / 2) * 0.86
                plot = (inner + 1.6, q - 2.4, -w / 2, w / 2)
                if plot[1] - plot[0] > 4:
                    roof(k, plot, z, s + 3 * i + j, ("garden", "water", "hall", "garden", "plant", "water")[(i + 2 * j) % 6])
        tops.append(((a + b) / 2, ins, top, out))
    # The well: water, the mast in it, and the ribs that hang from it.
    if not k.far:
        basin(k, ring(0, 0, 20, 12), 34)
        glass_house(k, 0, 0, 7, 33, 58, 6, 0.3, 0.0)
    k.lathe([(5.4, 30), (4.4, 120), (3.2, 250), (1.6, 292), (0, 319.5)] if not k.far else [(7, 30), (0, 319.5)], k.by(8, 6, 4), [TRIM if not k.far else STONE], (0, 0), flags=(0,))
    if not k.far:
        for i, (a, ins, top, out) in enumerate(tops):
            if i < 2 or (not k.near and i % 3):
                continue
            co, si = math.cos(a), math.sin(a)
            x = lerp(ins, out, 0.40)
            z = lerp(150, 296, i / (m - 1))
            path = [(x + 0.2, min(top * 0.8, top - 14)), (x + 0.6, top + 3), (x * 0.82, top + 12), (ins * 0.6, lerp(top + 14, z, 0.6)), (1.0, min(z, 288))]
            if z < top + 8:
                path[-2:] = [(ins * 0.6, top + 14), (0.6, min(top + 20, 288))]
            sweep(k, [(u * co, u * si, v) for u, v in path], 1.6, (3.4, 1.4), (-si, co, 0), (9, 4))
        # Bridges over the well, one over the other.
        for i, (a, z) in enumerate(((0.6, 74), (2.4, 108), (3.3, 148), (5.0, 60))):
            span(k, (3 * math.cos(a), 3 * math.sin(a)), (27 * math.cos(a), 27 * math.sin(a)), z, 4.5, 2.0)


# ---- Towers of several blocks ----

def quarter(k, q, z1, tall, wall=PIERS):
    """What stands on one block of several: its own foot, down to the street between them."""
    if k.far:
        return
    with k.heap("body"):
        k.mass(*q, -0.35 * tall, z1, wall, foot=0.0, bevel=1.0)


def under(k, half, tall, top=54):
    """The bottom of the streets between them, far down: it holds the blocks together. From afar the streets
    are too narrow to be seen, and the blocks are one."""
    with k.heap("body"):
        if k.far:
            return k.box(-half, half, -half, half, -0.35 * tall, top, PIERS, ROOF)
        k.box(-half, half, -half, half, -0.35 * tall, -60, UNDER, DECK)


def large1(k, p, s):
    """Four quarters on four blocks: the two streets that part them go on under it, below vaults two hundred
    metres high; over them the quarters are one, then two slabs, then one again."""
    under(k, 124, 620, 86)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = (*sorted((x * 13, x * 128)), *sorted((y * 13, y * 128)))
        quarter(k, q, 58, 620)
        podium(k, (*sorted((x * 15, x * 121)), *sorted((y * 15, y * 121))), 54, 88, (0 if y < 0 else 2, 1 if x > 0 else 3))
    # The body, on four legs.
    if k.far:
        with k.heap("body"):
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.box(*sorted((x * 13.5, x * 75)), *sorted((y * 13.5, y * 73)), 54, 214, PIERS, ROOF)
            k.box(-70, 70, -68, 68, 210, 392, PIERS, ROOF)
            for x, y, top, w in ((-1, -1, 236, 44), (1, -1, 162, 50), (1, 1, 282, 42), (-1, 1, 198, 46)):
                k.box(*sorted((x * (118 - w), x * 118)), *sorted((y * (118 - w * 0.9), y * 118)), 54, top - 14, PIERS, ROOF)
            k.box(-54, -5, -48, 42, 390, 506, PIERS, ROOF)
            k.box(5, 52, -36, 52, 390, 456, PIERS, ROOF)
            k.box(-44, -10, -36, 22, 504, 576, PIERS, ROOF)
        return
    flute(k, rect(-76, 74, -72, 75), 84, 318, 14.5, oriels=3, seed=s, crest=5, beams=(286,))
    flute(k, rect(-64, 66, -64, 60), 314, 392, 14, BANDS, oriels=2, seed=s + 1, crest=5)
    with k.heap("cut"):
        with k.wall((-200, 0), (200, 0)):
            k.arch(200, 25.6, 40, 236, -140, 140, TRIM, TRIM, n=k.by(12, 6, 3))
        with k.wall((0, -200), (0, 200)):
            k.arch(200, 25.6, 40, 204, -140, 140, TRIM, TRIM, n=k.by(12, 6, 3))
    # Above: two slabs, the cleft between them over the street.
    flute(k, rect(-54, -5, -50, 44), 388, 506, 11.5, oriels=2, seed=s + 2, crest=4, beams=(446,))
    flute(k, rect(5, 52, -36, 52), 388, 456, 11.5, BANDS, oriels=1, seed=s + 3, crest=4)
    flute(k, rect(-46, -8, -40, 26), 502, 552, 8.6, BANDS, oriels=1, seed=s + 4, crest=3)
    bay(k, rect(-40, -14, -28, 12), 548, 580, 8, (), seed=s + 5)
    cleft(k, (-5.1, 5.1, -120, 120), 250, 520, 44, top=440, deep=34)
    # A house on each block, no two as high, arches from their roofs to the body.
    houses = ((-1, -1, 236, 44), (1, -1, 162, 50), (1, 1, 282, 42), (-1, 1, 198, 46))
    for i, (x, y, top, w) in enumerate(houses):
        a, b = rect(*sorted((x * (118 - w), x * 118)), *sorted((y * (118 - w * 0.9), y * 118))), top * 0.72
        flute(k, a, k.by(84, 84, 54), b if not k.far else top, 13, (PIERS, BANDS)[i % 2], oriels=1, seed=s + 10 + i, crest=4)
        if not k.far:
            c = (x * (118 - w * 0.56), y * (118 - w * 0.52))
            flute(k, square(*c, w * 0.72, w * 0.66), b - 4, top, 11, (BANDS, PIERS)[i % 2], head=5, crest=3, seed=s + 20 + i)
            glass_house(k, *c, w * 0.17, top - 1, top + 18, 6, 0.3, 0.3) if i % 2 == 0 else roof(k, (c[0] - 12, c[0] + 12, c[1] - 9, c[1] + 9), top, s + i, "hall")
            for d in (-0.24, 0.24) if k.near else (0,):
                fly(k, (c[0] + x * w * (d + 0.1), c[1] - y * w * (d - 0.1), top - 5), (x * (62 + w * d * 0.4), y * (60 - w * d * 0.4), 360 - 14 * i), 2.8, (7, 3), (9, 4))
        # Lower ones against the body, one on each street.
        g = rect(*sorted((x * 15, x * (46 + 5 * i))), *sorted((y * 74, y * (98 + 3 * i))))
        if not k.far:
            bay(k, g, 84, 128 + 17 * i, 13, (0 if y < 0 else 2, 1 if x > 0 else 3), (BANDS, PIERS)[i % 2], crest=0, seed=s + 30 + i)
            u = rect(*sorted((x * 74, x * (96 + 3 * i))), *sorted((y * 15, y * (42 + 4 * i))))
            bay(k, u, 84, 166 - 15 * i, 13, (0 if y < 0 else 2, 1 if x > 0 else 3), (PIERS, BANDS)[i % 2], crest=0, seed=s + 40 + i)
            if k.near:
                roof(k, (g[0][0] + 3, g[1][0] - 3, g[0][1] + 3, g[2][1] - 3), 128 + 17 * i, s + 50 + i)
                roof(k, (u[0][0] + 3, u[1][0] - 3, u[0][1] + 3, u[2][1] - 3), 166 - 15 * i, s + 60 + i)
                roof(k, (*sorted((x * 52, x * 70)), *sorted((y * 78, y * 116))), 88, s + 70 + i, ("garden", "water", "slabs", "hall")[i])
    if not k.far:
        # Over the streets: bridges from quarter to quarter, and a great lantern where they cross.
        for i, (x, z) in enumerate(((-104, 96), (-60, 142), (50, 118), (92, 92), (24, 176))):
            span(k, (x, -16), (x + 4, 16), z, (10, 7)[i % 2], 3.4)
        for i, (y, z) in enumerate(((-100, 92), (-46, 156), (40, 126), (86, 98), (60, 200))):
            span(k, (-16, y), (16, y + 4), z, (7, 10)[i % 2], 3.4)
        glass_house(k, 0, 0, 8.4, 150, 184, 6, 0.3, 0.0)
        hung(k, 0, 0, 183, 208, 1.2)
        with k.part(late=True), k.heap("body"):
            k.box(-15, 15, -1.2, 1.2, 206, 209.5, TRIM)
        k.lathe([(0, 138), (5, 146), (9, 150.2), (0, 150.6)], 6, TRIM, (0, 0), turn=0.3, flags=(0,))
        # Ribs out of the body over its shoulders.
        for x in (-46, -20, 22, 44)[:: k.by(1, 2, 1)]:
            sweep(k, [(x, -74, 180), (x, -74.2, 318), (x, -70, 384), (x, -56, 420), (x, -42 if x < 0 else -28, 440)], 2.4, (5, 2.4), (1, 0, 0), (9, 5))
            sweep(k, [(x, 77, 210), (x, 77, 318), (x, 71, 378), (x, 58, 414), (x, 36 if x < 0 else 44, 428)], 2.4, (5, 2.4), (1, 0, 0), (9, 5))
        glass_house(k, -27, -8, 8, 578, 598, 6, 0.2, 0.3)
        for x, y, h in ((-36, 6, 26), (-18, -22, 32)):
            k.mast(x, y, 579, 0.8, h, 5)
    roof(k, (12, 46, -30, 46), 456, s + 81, "slabs")
    spire(k, -27, -8, 578, 1.8, 41, 6)


def large2(k, p, s):
    """A range of towers grown together on four blocks: some thirty, each lower the farther it stands from a
    summit off the middle, streets between them that go through."""
    r = random.Random(s + 5)
    under(k, 146, 460, 56)
    street = (18.0, -14.0)  # where the two streets run: x, y
    for a, b in ((-147, street[0] - 7), (street[0] + 7, 147)):
        for c, d in ((-147, street[1] - 7), (street[1] + 7, 147)):
            quarter(k, (a, b, c, d), 54, 460)
            podium(k, (a + 4, b - 1.4, c + 4, d - 1.4), 50, 78, (0 if c < -100 else 2, 3 if a < -100 else 1), 6)
    peak = (-24.0, 28.0)
    rise = lambda x, y: 430 * max(0.0, 1 - math.hypot(x - peak[0], y - peak[1]) / 218) ** 1.8
    if k.far:
        for x0, x1 in ((-142, -72), (-70, 8), (28, 128)):
            for y0, y1 in ((-128, -24), (-4, 66), (68, 136)):
                x, y = min(max(peak[0], x0 + 14), x1 - 22), min(max(peak[1], y0 + 14), y1 - 22)
                with k.heap("body"):
                    k.box(x0, x1, y0, y1, 50, 78 + 0.8 * rise(x, y), PIERS, ROOF)
        with k.heap("body"):
            k.box(-46, -4, 8, 48, 300, 414, PIERS, ROOF)
        return k.mast(*peak, 412, 3, 46, 4)
    xs, ys = (-142, -96, -48, 9, 27, 66, 104, 141), (-140, -92, -52, -23, -5, 50, 96, 141)
    roofs, feet = [], []
    for i, (x0, x1) in enumerate(zip(xs, xs[1:])):
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            if i == 3 or j == 3:
                continue
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            up = min(rise(cx, cy) * r.uniform(0.86, 1.12), 344)
            if up < 24 or r.random() < 0.10 and up < 200:
                if k.near and r.random() < 0.6:
                    roof(k, (x0 + 5, x1 - 5, y0 + 5, y1 - 5), 78, s + 10 * i + j, ("hall", "slabs")[(i + j) % 2])
                continue
            g0, g1 = r.uniform(1.2, 3.4), r.uniform(1.2, 3.4)
            q = (x0 + g0, x1 - g1, y0 + r.uniform(1.2, 3.4), y1 - r.uniform(1.2, 3.4))
            top = 78 + up
            # In one, two or three pieces, slid toward the summit.
            n = 1 if up < 70 else 2 if up < 230 else 3
            z = 74
            for e in range(n):
                f = 1 - 0.21 * e
                w, d = (q[1] - q[0]) * f, (q[3] - q[2]) * f
                sx, sy = [(q[t] + q[t + 1]) / 2 + (q[t + 1] - q[t]) * (1 - f) * 0.36 * (1 if peak[t // 2] > (cx, cy)[t // 2] else -1) for t in (0, 2)]
                z1 = lerp(78, top, ((1.0,), (0.68, 1.0), (0.56, 0.84, 1.0))[n - 1][e])
                # (Low down, only the sides that no neighbour hides are cut.)
                away = (0, 1, 2, 3) if e or up > 200 else tuple(q for q, out in enumerate((cy < peak[1], cx > peak[0], cy > peak[1], cx < peak[0])) if out)
                if z1 - z < 44:
                    away = ()
                bay(k, square(sx, sy, w, d), z, z1, 13.5 - 1.5 * e, away, (PIERS, BANDS)[(i + j + e) % 2], head=5, crest=3 if e == 0 and n > 1 else 0, oriels=1 if r.random() < 0.3 else 0, seed=s + 31 * i + 7 * j + e)
                z = z1 - 4
            roofs.append((sx, sy, w, d, top, up))
            feet.append(((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2], 74 + (top - 74) * (1.0, 0.66, 0.54)[n - 1]))
    roofs.sort(key=lambda q: -q[4])
    for n, (x, y, w, d, top, up) in enumerate(roofs):
        if n == 0:
            glass_house(k, x, y, 7, top - 1, top + 20, 6, 0.2, 0.3)
            spire(k, x, y, top, 1.8, 459 - top, 6)
        elif n in (2, 5, 9, 14):
            glass_house(k, x, y, min(w, d) * 0.28, top - 1, top + 15, 6, 0.3, 0.3)
        elif k.near:
            roof(k, (x - w / 2 + 2.5, x + w / 2 - 2.5, y - d / 2 + 2.5, y + d / 2 - 2.5), top, s + 90 + n, ("hall", "slabs", "garden", "garden", "water")[n % 5])
        if n % 4 == 1 and not k.far:
            k.mast(x + w * 0.32, y - d * 0.32, top - 0.6, 0.8, 34, 5)
    # Arches from one roof up to the next.
    for n, (x, y, w, d, top, up) in enumerate(roofs[3:]):
        near = [q for q in roofs if top + 20 < q[4] < top + 130 and math.dist(q[:2], (x, y)) < 56]
        if near and (n < 5 or n % (2 if k.near else 4) == 0):
            u, v, a, b, high, _ = near[0]
            l = math.dist((x, y), (u, v))
            fly(k, (x + (x - u) / l * min(w, d) * 0.36, y + (y - v) / l * min(w, d) * 0.36, top - 3), (u + (x - u) / l * a * 0.4, v + (y - v) / l * b * 0.4, min(high - 8, top + 64)), 2.0, (4.4, 2.2), (7, 3))
    # Bridges over the streets, from house to house; lights along them.
    x, y = street
    n = 0
    for i, (ax, ay, aw, ad, high) in enumerate(feet):
        for bx, by, bw, bd, other in feet:
            z = 84 + (min(high, other) - 90) * (0.3, 0.62, 0.45)[i % 3]
            if ax < x < bx and bx - ax < 60 and abs(ay - by) < 6:
                u, v, c = ax + aw / 2 - 1.5, bx - bw / 2 + 1.5, max(ay - ad / 2, by - bd / 2) + (0.3 + 0.4 * (i % 2)) * min(ad, bd)
                a, b = (u, c), (v, c)
            elif ay < y < by and by - ay < 60 and abs(ax - bx) < 6:
                u, v, c = ay + ad / 2 - 1.5, by - bd / 2 + 1.5, max(ax - aw / 2, bx - bw / 2) + (0.7 - 0.4 * (i % 2)) * min(aw, bw)
                a, b = (c, u), (c, v)
            else:
                continue
            n += 1
            if k.near or n % 3 == 0:
                span(k, a, b, z, (9, 6)[n % 2], 3.2)
    if k.near:
        for t in (-96, -30, 60, 108):
            k.box(x - 7.4, x - 6.4, t - 0.5, t + 0.5, 10, 76, LAMP)
            k.box(t - 0.5, t + 0.5, y + 6.4, y + 7.4, 10, 76, LAMP)


def large3(k, p, s):
    """Three blocks in an angle round a low garden roof: two ranges climb, each by its own steps, to the spire
    where they meet; arches come down from them to the garden."""
    # The three blocks and the low one (toward +x, +y), streets between them.
    under(k, 137, 820, 62)
    if k.far:
        with k.heap("body"):
            k.box(-133, 133, -134, -10, 50, 91, PIERS, ROOF)
            k.box(-134, -10, -133, 133, 50, 91, PIERS, ROOF)
    for i, q in enumerate(((-138, -8, -138, -8), (8, 138, -138, -8), (-138, -8, 8, 138), (8, 138, 8, 138))):
        quarter(k, q, 60, 820, PIERS)
        if i < 3:
            podium(k, (q[0] + 4, q[1] - 1.5, q[2] + 4, q[3] - 1.5), 56, 92, ((0, 3), (0, 1), (2, 3))[i])
    # The ranges: (how far along, how high, how deep): nested, each step narrower than the one under it.
    for turn, flip, steps in ((0, 1, ((128, 150, 88), (92, 222, 78), (52, 318, 68), (10, 428, 58))), (PI / 2, -1, ((122, 128, 84), (98, 188, 76), (70, 262, 68), (32, 352, 60), (-6, 470, 52)))):
        with k.at(turn=turn):
            for i, (out, top, deep) in enumerate(steps if not k.far else steps[:: 2]):
                # In the frame of a range it runs along x; its outer side is -y for one, +y for the other.
                a = (-128 + 2 * i, -128 + 2 * i + deep) if flip > 0 else (128 - 2 * i - deep, 128 - 2 * i)
                o = rect(-60, out, *a)
                bay(k, o, k.by(88, 88, 56), top, 14 - 0.8 * i, (0, 1, 2), (PIERS, BANDS)[(i + (flip < 0)) % 2], head=6, crest=4 if i % 2 == 0 else 0, oriels=1, seed=s + 5 * i + flip)
                if k.far:
                    continue
                far_ = steps[i + 1][0] if i + 1 < len(steps) else -30
                if k.near:
                    parapet(k, rect(-58, out - 0.6, a[0] + 0.6, a[1] - 0.6), top, 1.3, 0.5)
                    if out - far_ > 16:
                        plot = (far_ + 3, out - 4)
                        roof(k, (*plot, a[0] + 4, lerp(*a, 0.44)), top, s + 40 + i, ("slabs", "garden", "hall", "water")[(i + (flip < 0)) % 4])
                        roof(k, (*plot, lerp(*a, 0.52), a[1] - 4), top, s + 50 + i, ("garden", "water", "garden", "slabs")[(i + (flip < 0)) % 4])
                # Arches from the step down to the garden's edge.
                inner = a[1] if flip > 0 else a[0]
                for j in range(k.by(2, 1, 0)):
                    x = lerp(max(far_, 14) + 6, out - 6, (j + 0.5) / k.by(2, 1, 1))
                    if out > 40:
                        fly(k, (x, inner + flip * (26 if i < 2 else 18), 86), (x, inner - flip * 1.5, top - 16), 2.4, (6, 2.6), (9, 4))
    # The spire where they meet.
    c = (-70, -70)
    tiers = ((54, 88, 330), (46, 326, 486), (37, 482, 608), (28, 604, 700), (19, 696, 758))
    for i, (h, z0, z1) in enumerate(tiers):
        d = (c[0] + 2.4 * math.sin(i * 2.0), c[1] + 2.4 * math.cos(i * 1.6))
        o = soft(*d, 2 * h, 2 * h, h * 0.26, 1) if not k.far else square(*d, 2 * h)
        flute(k, o, z0 if not k.far or i else 56, z1, 14 - 1.4 * i, (PIERS, BANDS)[i % 2], oriels=(2, 3, 2, 1, 0)[i], seed=s + 20 + i, crest=4, beams=(lerp(z0, z1, 0.5),))
    if not k.far:
        for i in range(4):
            a = PI / 4 + PI / 2 * i
            co, si = math.cos(a), math.sin(a)
            path = [(1.25 * h + 3, z1 - 4) for h, z0, z1 in tiers]
            for j in range((5, 4, 5, 3)[i]):
                h, _, z1 = tiers[j]
                k.bar((c[0] + h * 0.95 * co, c[1] + h * 0.95 * si, z1 - 16), (c[0] + (1.25 * h + 3) * co, c[1] + (1.25 * h + 3) * si, z1 - 8), 2.0, 2.4, TRIM)
            path = [(1.25 * 54 + 3, 250)] + path[: (5, 4, 5, 3)[i]] + [((14, 21, 15, 26)[i], (754, 730, 750, 664)[i])]
            sweep(k, [(c[0] + u * co, c[1] + u * si, z) for u, z in path], 3.0, (6.5, 2.2), (-si, co, 0), (18, 8))
        glass_house(k, *c, 9, 756, 782, 6, 0.2, 0.3)
    # The cleft: from the street through the spire's foot, along the diagonal of the angle.
    if not k.far:
        with k.at(*c, 0, PI / 4):
            cleft(k, (-90, 78, -4.2, 4.2), 100, 690, 56, top=600, deep=26)
    # The low roof: gardens, water, a long vault of glass, a pad.
    if not k.far:
        # (In a part of its own, all of it body: nothing of it is left out.)
        o = facet(rect(20, 126, 20, 126), 10)[0]
        with k.part(), k.heap("body"):
            k.prism(o, 59, 63, STONE, DECK, TRIM, bevel=0.5)
            parapet(k, grown(o, -1), 63, 1.4, 0.6)
            with k.at(74, 74, 0, PI / 4):
                rib_hall(k, (-44, 34, -7, 7), 63, 8, 9)
            if k.near:
                basin(k, [(30, 66), (52, 88), (52, 116), (30, 116)], 63, 0.8, 1.0, 0.3)
                basin(k, rect(92, 118, 30, 44), 63, 0.8, 1.0, 0.3)
                for i, q in enumerate(((96, 118, 56, 66), (100, 118, 74, 82), (62, 72, 104, 118), (78, 90, 108, 118), (40, 58, 28, 36), (28, 36, 40, 54))):
                    bed(k, q, 63, random.Random(s + i))
                pad(k, 108, 101, 9, 63, 5)
                for q in ((62, 72, 26, 40), (75, 85, 24, 33), (74, 84, 37, 47)):
                    k.box(*q, 62.7, 65 + 0.1 * q[0] % 3, PLATES, ROOF)
        for i, (t, z) in enumerate(((40, 78), (76, 96), (112, 72))):
            span(k, (t, -10), (t + 3, 22), min(z, 90), (9, 6)[i % 2], 3)
            span(k, (-10, t + 6), (22, t + 6), min(z + 4, 90), (6, 9)[i % 2], 3)
        for x, y, h in ((-80, -60, 44), (-60, -82, 36)):
            k.mast(x, y, 757, 0.9, h, 5)
    spire(k, *c, 756, 2.2, 63, 6)


def large4(k, p, s):
    """The highest: four quarters back to back round a cross of light, each drawn in from the street by its own
    steps, that leave one another behind until only one is left."""
    g = 6.5
    under(k, 112, 1000, 94)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = (*sorted((x * 10, x * 118)), *sorted((y * 10, y * 118)))
        quarter(k, q, 60, 1000)
        podium(k, (*sorted((x * 11, x * 111)), *sorted((y * 11, y * 111))), 56, 96, (0 if y < 0 else 2, 1 if x > 0 else 3))
    # (Its corner, its top, how far out it stands at the foot, its share of that at each step.)
    four = ((-1, 1, 930, 84), (1, 1, 770, 88), (-1, -1, 610, 86), (1, -1, 452, 90))
    for n, (x, y, top, out) in enumerate(four):
        steps = {930: ((0.15, 1.0), (0.32, 0.86), (0.50, 0.71), (0.67, 0.56), (0.83, 0.43), (1.0, 0.31)), 770: ((0.17, 1.0), (0.38, 0.86), (0.60, 0.70), (0.81, 0.55), (1.0, 0.41)),
                 610: ((0.24, 1.0), (0.50, 0.84), (0.76, 0.68), (1.0, 0.52)), 452: ((0.32, 1.0), (0.66, 0.82), (1.0, 0.64))}[top]
        if k.far:
            steps = steps[1::2] if len(steps) % 2 == 0 else steps[::2]
        z, way = 92 if not k.far else 56, []
        for i, (f, e) in enumerate(steps):
            z1 = lerp(92, top, f)
            # Slid by turns along one street and along the other.
            a, b = out * e, out * e * (0.88 if i % 2 else 1.0) - 2 * (n % 2)
            if (i + n) % 2:
                a, b = b, a
            c = min(a, b) * 0.22
            o = [(x * g, y * g), (x * a, y * g), (x * a, y * (b - c)), (x * (a - c), y * b), (x * g, y * b)]
            if k.far:
                o = [(x * g, y * g), (x * a, y * g), (x * a, y * b), (x * g, y * b)]
            sides = (1, 2, 3) if i < 3 else (0, 1, 2, 3, 4)
            if x * y < 0:
                # (Drawn the other way round.)
                o = o[::-1]
                sides = (0, 1, 2) if i < 3 else sides
            bay(k, o, z - 4, z1, 13.4 - 1.0 * i, sides if not k.far else (), (PIERS, BANDS)[(i + n) % 2], head=6, crest=4 if i % 2 == 0 else 0, oriels=1 if i < 4 else 0, seed=s + 10 * n + i)
            if k.near and i < 3:
                parapet(k, grown(o, -0.7), z1, 1.4, 0.5)
            way.append((a - c * 0.5, b - c * 0.5, z1))
            if k.near and i + 1 < len(steps) and i < 4:
                n1 = steps[i + 1][1] * out
                w = min(a, b) - n1
                if w > 6:
                    roof(k, (*sorted((x * (g + 6), x * (a - c - 4))), *sorted((y * (max(n1, b - 11) + 1.5), y * (b - 2)))), z1, s + 30 + 7 * n + i, ("garden", "hall", "water", "garden")[(i + n) % 4])
            z = z1
        if not k.far:
            # A rib up the corner, off the wall at every step, over the roof at last.
            l = 1 / math.sqrt(2)
            q = [((u + v) / 2 * 1.0 + 2.4, t - 3) for u, v, t in way]
            q = [(q[0][0], 96)] + q + [(q[-1][0] * 0.62, top + (18 if n else 24))]
            sweep(k, [(x * u, y * u, t) for u, t in q], 3.2, (7, 2.4), (-y * l, x * l, 0), (16, 8))
            r = out * steps[-1][1]
            m = (x * (g + r) / 2, y * (g + r) / 2)
            if n:
                glass_house(k, *m, r * 0.20, top - 1, top + 20, 6, 0.3, 0.3)
                k.mast(m[0] + x * r * 0.26, m[1] - y * r * 0.2, top - 0.5, 0.9, 46, 5)
    # The last one, and what is on it.
    if not k.far:
        bay(k, square(-14, 14, 13), 926, 950, 5.6, ())
        glass_house(k, -14, 14, 4.6, 949, 962, 6, 0.2, 0.3)
        # The cross of light: bronze and glass in the middle, seen through the clefts, tied to all four.
        k.prism(ring(0, 0, 4.2, 8, 0.2), -300, 880, BANDS, SHELL, TRIM)
        for a in range(4):
            c, q = math.cos(PI / 2 * a), math.sin(PI / 2 * a)
            k.box(*sorted((c * 4.6 + 0.5, c * 3.4 - 0.5)), *sorted((q * 4.6 + 0.5, q * 3.4 - 0.5)), 96, (440, 760, 590, 600)[a], LAMP)
        for i, z in enumerate((128, 176, 232, 290, 350, 410, 468, 530, 590, 660, 730, 800, 860)[:: k.by(1, 3, 1)]):
            t = 6.9
            if z < 440:
                k.box(-t, t, -t, t, z, z + 4, TRIM, DECK)
            elif z < 600:
                k.prism([(-t, -t), (3, -t), (t, 3), (t, t), (-t, t)], z, z + 4, TRIM, DECK, TRIM)
            elif z < 760:
                k.box(-t, t, 0.5, t, z, z + 4, TRIM, DECK)
            else:
                k.box(-t, 0.5, 0.5, t, z, z + 4, TRIM, DECK)
        # Bridges further out, over the streets, and low houses on the corners of the blocks.
        for i, (t, z) in enumerate(((-100, 90), (-60, 150), (40, 124), (56, 200), (-40, 262), (30, 330))[:: k.by(1, 2, 1)]):
            span(k, (-13, t), (13, t + 3), z, (9, 6)[i % 2], 3.2)
            span(k, (t + 8, -13), (t + 5, 13), z + 12 if z > 90 else 84, (6, 9)[i % 2], 3.2)
        for i, (x, y) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))):
            for (u, v, w, d), z in (((92, 34, 30, 40), 150 + 14 * i), ((36, 94, 42, 28), 184 - 16 * i), ((95, 92, 26, 30), 128 + 9 * i)):
                flute(k, square(x * u, y * v, w, d), 92, z, 10, (BANDS, PIERS)[i % 2], oriels=1 if d > 30 else 0, seed=s + 80 + 3 * i + w, crest=3)
                roof(k, (x * u - w / 2 + 2, x * u + w / 2 - 2, y * v - d / 2 + 2, y * v + d / 2 - 2), z, s + 90 + 5 * i + w)
    spire(k, -14, 14, 948 if not k.far else 928, 1.8 if not k.far else 3, 51 if not k.far else 60, 6)
