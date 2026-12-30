"""More towers of the city's own style, eight slender ones and four that cover several blocks. In each the lit cleft goes
another way: it winds round a shaft, runs down a front like a crack, draws an S, slices an obelisk aslant, lies
under the beams of three gates, parts the husks of a core, follows the joints of a basalt hill, comes down a stair, makes a Y, a star, a
gorge, bars across a prow. All of them are broadest at the foot and finest at the head. No solid is cut: what is split is drawn in
halves, and the grooves are in the outline of a tier, so that a tower takes few triangles."""
import math
import random
from kit import (BANDS, DECK, LAMP, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, curve, facet, grown, lerp, rect, ring)
from grammaire import SINK, clutter, glass_house, parapet, rib_hall, span
from recettes import rooted
from recettes_neon import laid
from recettes_acier import kept


# ---- Words ----

def raw(k, v, f):
    """Faces as they are given, open or not: (corners, matter)."""
    f = [(tuple(c), m, 0, None) for c, m in f]
    k.put(v, f)
    k.heaps[k.into][-1].f = f


def arc(r, a0, a1, n, c=(0.0, 0.0)):
    return [(c[0] + r * math.cos(lerp(a0, a1, i / n)), c[1] + r * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]


def height(z, p):
    return z(*p[:2]) if callable(z) else z


def grooved(o, pitch, share, deep, back, wall, bare, lined=()):
    """An outline with grooves let into its sides, and the matter of each of its new sides; bare: {side: matter} of those left
    whole; lined: those between posts of bronze."""
    out, mats = [], []
    for j, a in enumerate(o):
        b = o[(j + 1) % len(o)]
        l = math.dist(a, b)
        out.append(a)
        if j in bare or l < pitch * 0.72:
            mats.append(bare.get(j, wall))
            continue
        wall_ = TRIM if j in lined else wall
        d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        n = max(1, round(l / pitch))
        step = l / n
        for i in range(n):
            for x, y in ((0.5 - share / 2, 0), (0.5 - share / 2, deep), (0.5 + share / 2, deep), (0.5 + share / 2, 0)):
                x = step * (i + x)
                out.append((a[0] + d[0] * x - d[1] * y, a[1] + d[1] * x + d[0] * y))
            mats += [wall_, wall_, PIERS if j in lined else back, wall_]
        mats.append(wall_)
    return out, mats


def shaft(k, o, mats, z0, z1, top=None, under=None, o1=None):
    """Straight walls between two heights (numbers, or functions of the plan), each side in its matter
    (None: nobody sees it)."""
    n, o1 = len(o), o1 or o
    v = [(*p, height(z0, p)) for p in o] + [(*p, height(z1, p)) for p in o1]
    f = [((j, (j + 1) % n, n + (j + 1) % n, n + j), mats[j]) for j in range(n) if mats[j] is not None]
    f += [(tuple(range(n, 2 * n)), top)] if top is not None else []
    f += [(tuple(reversed(range(n))), under)] if under is not None else []
    raw(k, v, f)


def tier(k, o, z0, z1, pitch=10.0, back=PIERS, bronze=(), head=5.0, crest=2.6, belts=(), oriels=0, seed=0, top=ROOF, lip=0.5, o1=None, share=0.54, plain=(), calm=False, free=None, rich=False):
    """A piece of tower on any outline: stone between deep grooves of windows, a plain head, some piers over the roof line.
    bronze: sides that look into the cleft; plain: sides that lean on something; z0, z1: heights, or functions of the plan; o1: the outline at the top, if it leans; calm: no groove
    from the middle distance; free: over what height those of the cleft look out on the city, and are as the others;
    rich: the cleft has its posts from the middle distance too."""
    r = random.Random(seed * 13 + len(o))
    up = lambda z, d: (lambda x, y: z(x, y) + d) if callable(z) else z + d
    if free is not None and not callable(z0):
        bronze = [j for j in bronze if z0 + 4 < (free.get(j, 1e9) if isinstance(free, dict) else free)]
    if not k.near:
        # (Bronze in the cleft; short sides stay whole.)
        bare = {**{j: None for j in plain}, **({j: TRIM for j in bronze} if k.far or not rich else {})}
        a, m = (o, [bare.get(j, PIERS) for j in range(len(o))]) if k.far or o1 or calm else grooved(o, pitch * 2.4, 0.5, pitch * 0.34, PIERS, PIERS, bare, bronze)
        with kept(k):
            if k.far or o1 or calm:
                shaft(k, a, m, z0, z1, top, None, o1)
            else:
                shaft(k, a, m, z0, up(z1, -head))
                shaft(k, o, [STONE] * len(o), up(z1, -head), z1, top, TRIM)
        return
    if len(o) <= 8 and not o1:
        o, _ = facet(o, 1.1)
        bronze, plain = [2 * j + 1 for j in bronze], [2 * j + 1 for j in plain]
    bare = {j: None for j in plain}
    deep = pitch * 0.26
    a, m = grooved(o, pitch, share, deep, back, STONE, bare, bronze)
    b = grooved(o1, pitch, share, deep, back, STONE, bare)[0] if o1 else None
    if o1 and len(b) != len(a):
        raise RuntimeError("a leaning tier: its two outlines have not as many grooves")
    e, q = grown(o1 or o, lip), grown(o1 or o, lip - 0.9)
    with kept(k):
        shaft(k, a, m, z0, up(z1, -head), None, None, b)
        shaft(k, e, [STONE] * len(e), up(z1, -head), up(z1, -0.9), None, TRIM)
        shaft(k, e, [STONE] * len(e), up(z1, -0.9), z1, top, None, q)
    for z in belts:
        shaft(k, grown(o, -0.7), [STONE] * len(o), z, z + 2.4, DECK, TRIM)
    for j, p in enumerate(o):
        q = o[(j + 1) % len(o)]
        l = math.dist(p, q)
        if j in bare or j in bronze or l < pitch * 0.72 or callable(z1) or callable(z0) or o1:
            continue
        n = max(1, round(l / pitch))
        step = l / n
        with k.wall(p, q):
            for i in range(1, n, 2) if crest else ():
                k.box(step * (i - 0.18), step * (i + 0.18), z1 - head * 0.8, z1 + crest, -1.4, lip + 0.6, STONE)
            for _ in range(oriels if n > 1 and z1 - z0 > 50 else 0):
                x, t, d = step * (r.randrange(n) + 0.5), r.uniform(10, 24), r.uniform(0.2, 0.38) * pitch
                y = r.uniform(z0 + 8, max(z0 + 9, z1 - head - 30))
                k.box(x - step * 0.4, x + step * 0.4, y, y + t, -deep - 0.3, d, r.choice(k.style["caissons"]), ROOF)
                k.box(x - step * 0.43, x + step * 0.43, y - 1.2, y + 0.4, -deep - 0.3, d + 0.6, TRIM)


def ribbon(k, path, z, h, w=0.9, mat=LAMP, closed=False, sides=(0, 1, 2)):
    """A line of light along a way: `h` high, `w` thick; z: its foot, or that of each point; sides:
    those that show (right of the way, left, above)."""
    n = len(path)
    zs = z if isinstance(z, (list, tuple)) else [height(z, p) for p in path]
    v, f = [], []
    for i, p in enumerate(path):
        a, b = path[i - 1] if i or closed else p, path[(i + 1) % n] if i < n - 1 or closed else p
        l = math.dist(a, b) or 1.0
        x, y = (b[1] - a[1]) / l * w / 2, (a[0] - b[0]) / l * w / 2
        v += [(p[0] + x, p[1] + y, zs[i]), (p[0] - x, p[1] - y, zs[i]), (p[0] - x, p[1] - y, zs[i] + h), (p[0] + x, p[1] + y, zs[i] + h)]
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n)
        f += [(((a, b, b + 3, a + 3), (b + 1, a + 1, a + 2, b + 2), (a + 3, b + 3, b + 2, a + 2))[q], mat) for q in sides]
    if not closed and len(sides) == 3:
        f += [((1, 0, 3, 2), mat), ((4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1), mat)]
    with kept(k):
        raw(k, v, f)


def glow(k, x, y, turn, z0, z1, wide=1.6, thick=1.0):
    """An upright line of light in a cleft; turn: the way it looks."""
    with kept(k), k.at(x, y, 0, turn):
        k.box(-thick / 2, thick / 2, -wide / 2, wide / 2, z0, z1, LAMP)
        # (Neither its ends nor, from afar, its back.)
        s = k.heaps[k.into][-1]
        s.f = [s.f[j] for j in ((2, 3, 4, 5) if not k.far else (3,))]


def ties(k, a, b, zs, w=3.0, t=2.4):
    """Beams of bronze across a cleft, one over the other."""
    for z in zs[:: k.by(1, 2, 1)] if not k.far else ():
        with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
            k.box(0, math.dist(a, b), -w / 2, w / 2, z, z + t, TRIM, DECK)


def rib(k, path, w, h, side, n=(16, 7)):
    """A rib of bronze on a smooth way, from h[0] thick to h[1]."""
    if k.far:
        return
    q = curve(path, k.by(*n, 1))
    k.beam(q, w, [lerp(h[0], h[1], i / (len(q) - 1)) for i in range(len(q))], TRIM, side)


def tops(k, p, z, seed, what="plant", rise=6.0):
    """What stands on a terrace: plant, slabs, a ribbed hall."""
    w, d = p[1] - p[0], p[3] - p[2]
    if k.far or min(w, d) < 4:
        return
    if what == "hall":
        rib_hall(k, p, z, min(min(w, d) * 0.6, 12), 15)
    elif not k.near:
        k.box(lerp(p[0], p[1], 0.2), lerp(p[0], p[1], 0.7), lerp(p[2], p[3], 0.25), lerp(p[2], p[3], 0.8), z - SINK, z + rise * 0.7, STONE, ROOF)
    else:
        clutter(k, p, z, max(8, min(w, d) * 0.6), rise, seed, False)


def foot(k, o, z1, tall):
    """What it stands on, as broad as all it carries, its foot buried."""
    rooted(k, o, z1 if not k.near else 12, tall)
    if k.near:
        with laid(k):
            # Great piers from the street up, a slab across them, a heavy course over all.
            tier(k, o, 11.8, z1, 15.5, head=8, crest=0, share=0.6, top=DECK, belts=(lerp(12, z1, 0.62),), lip=0.0)
            parapet(k, grown(o, -0.6), z1, 1.6, 0.7)
    elif not k.far:
        with laid(k), kept(k):
            for z, h in ((z1 - 8, 7.6), (lerp(12, z1, 0.62), 3)):
                shaft(k, grown(o, 0.7), [STONE] * len(o), z, z + h, DECK, TRIM)


def spire(k, x, y, z, r, h):
    with kept(k):
        k.mast(x, y, z, r * k.by(1, 1, 1.8), h, 6)


# ---- Towers ----

def tour11(k, p, s):
    """The winding cleft: a round tower drawn in by one long ramp that climbs round it seven times, a line of light in the
    hollow at the foot of the wall over it, from the street to the head."""
    turns, n = 7, k.by(24, 14, 6)
    z = lambda u: 78 + 742 * (max(u, 0) / turns) ** 0.93
    r = lambda u: 80 - 50 * (min(max(u, 0), turns) / turns) ** 0.86
    foot(k, ring(0, 0, 84, k.by(24, 14, 6)), 84, 940)
    at = lambda u, d=0.0: ((r(u) - d) * math.cos(TAU * u), (r(u) - d) * math.sin(TAU * u))
    with laid(k):
        m = turns * n
        v, f, gold = [], [], []

        def quad(a, b, c, d, mat):
            f.append(((len(v), len(v) + 1, len(v) + 2, len(v) + 3), mat))
            v.extend((a, b, c, d))
        slot, sunk = 9.0, 3.4
        for i in range(-n, m):
            u, w = i / n, (i + 1) / n
            hi = lambda q: min(z(q + 1), z(turns))
            if k.far:
                quad((*at(u), z(u)), (*at(w), z(w)), (*at(w + 1), hi(w)), (*at(u + 1), hi(u)), PIERS)
                continue
            foot_ = lambda q: z(q) + slot if q > 0.02 else z(0)
            head = 5.0
            if k.near:
                # A groove of windows between two piers in each bay, a plain course over them.
                x = [lerp(u, w, t) for t in (0, 0.23, 0.77, 1)]
                back = (PIERS, BANDS)[(i // n) % 2]
                for a, b, d, mat in ((x[0], x[1], 0, STONE), (x[1], x[2], 2.6, back), (x[2], x[3], 0, STONE)):
                    pa, pb = at(a, d), at(b, d)
                    quad((*pa, foot_(a)), (*pb, foot_(b)), (*pb, hi(b) - head), (*pa, hi(a) - head), mat)
                for a, g in ((x[1], 1), (x[2], -1)):
                    pa, pb = (at(a), at(a, 2.6))[::g]
                    quad((*pa, foot_(a)), (*pb, foot_(a)), (*pb, hi(a) - head), (*pa, hi(a) - head), STONE)
                quad((*at(u, -0.6), hi(u) - head), (*at(w, -0.6), hi(w) - head), (*at(w, -0.6), hi(w) + 1.2), (*at(u, -0.6), hi(u) + 1.2), STONE)
                quad((*at(w, 2.7), hi(w) - head), (*at(w, -0.6), hi(w) - head), (*at(u, -0.6), hi(u) - head), (*at(u, 2.7), hi(u) - head), TRIM)
                quad((*at(u, -0.6), hi(u) + 1.2), (*at(w, -0.6), hi(w) + 1.2), (*at(w, 0.4), hi(w) + 1.2), (*at(u, 0.4), hi(u) + 1.2), STONE)
                quad((*at(w, 0.4), hi(w)), (*at(u, 0.4), hi(u)), (*at(u, 0.4), hi(u) + 1.2), (*at(w, 0.4), hi(w) + 1.2), STONE)
                if u > 0.02:
                    quad((*at(w, 2.7), foot_(w)), (*at(w, -0.2), foot_(w)), (*at(u, -0.2), foot_(u)), (*at(u, 2.7), foot_(u)), TRIM)
            else:
                quad((*at(u), foot_(u)), (*at(w), foot_(w)), (*at(w), hi(w)), (*at(u), hi(u)), PIERS)
            # The hollow, and the ramp before it (that of the turn below).
            if i >= 1:
                quad((*at(u, sunk), z(u)), (*at(w, sunk), z(w)), (*at(w, sunk), z(w) + slot), (*at(u, sunk), z(u) + slot), TRIM)
            back_ = lambda q: r(q) - r(q + 1) + sunk + 0.4
            quad((*at(u), hi(u)), (*at(w), hi(w)), (*at(w, back_(w)), hi(w)), (*at(u, back_(u)), hi(u)), DECK)
        with kept(k):
            raw(k, v, f)
        q = [i / n for i in range(k.by(1, 1, 9), k.by(m - 1, m - 1, m - 5))]
        if k.far:
            ribbon(k, [at(u, -1.2) for u in q], [z(u) + 1 for u in q], 4.0, 1.0, sides=(0,))
        else:
            ribbon(k, [at(u, sunk - 0.6) for u in q], [z(u) + 2.2 for u in q], k.by(1.1, 1.6, 0), 0.5, sides=(0,))
        # Posts of bronze before the hollow.
        if k.near:
            for i in range(3, m, 2):
                u = (i + 0.12) / n
                with k.at(*at(u, 0.8), 0, TAU * u):
                    k.box(-0.7, 0.7, -0.7, 0.7, z(u) - 0.3, z(u) + slot + 0.3, TRIM)
        # The head: two drums and a lantern.
        with kept(k):
            if k.far:
                shaft(k, ring(0, 0, 25, 6), [PIERS] * 6, z(turns) - 9, 846, ROOF)
            else:
                k.prism(ring(0, 0, r(turns) - 0.3, k.by(24, 14, 6)), z(turns) - 9, z(turns) - 0.2, STONE, ROOF, TRIM)
        g = k.by(16, 10, 5)
        if not k.far:
            tier(k, ring(0, 0, 21, g), 812, 852, 8, BANDS, crest=0, seed=s)
            tier(k, ring(0, 0, 14, k.by(12, 8, 5)), 850, 876, 7, crest=0, seed=s + 1)
            glass_house(k, 0, 0, 6, 875, 893, 6, 0.2, 0.3)
        spire(k, 0, 0, 850 if k.far else 875, 1.7, 62 if not k.far else 88)


def tour12(k, p, s):
    """The crack: a mighty keep split down its broad front by a crooked line of light, that breaks one way and the other
    from the head to the street; one half ends far below the other, great buttresses hold them."""
    foot(k, facet(rect(-101, 101, -84, 84), 16)[0] if not k.far else rect(-101, 101, -84, 84), 90, 640)
    # Height, where the crack is, the outer sides of the two halves, half their depth.
    marks = ((86, 10, -86, 88, 62), (178, -15, -86, 88, 62), (262, 15, -76, 80, 55), (350, -13, -68, 70, 49), (430, 14, -61, 62, 44), (500, -9, -54, None, 39), (556, 8, -47, None, 34), (606, -4, -41, None, 29))
    g = 4.6
    with laid(k):
        for i, (a, b) in enumerate(zip(marks, marks[1:])):
            z0, z1 = a[0] - (3 if i else 0), b[0]
            for side in (-1, 1):
                edge = a[2] if side < 0 else a[3]
                if edge is None or b[3] is None and side > 0:
                    continue
                d = a[4] - (3 if side > 0 else 0)
                x0, x1 = a[1] + side * g, b[1] + side * g
                m = (min if side < 0 else max)(x0, x1) + side * 5
                if side < 0:
                    o = lambda x: [(edge, -d), (m, -d), (x, -d), (x, d), (m, d), (edge, d)]
                    bare, lined = {1: STONE, 3: STONE}, (2,)
                else:
                    o = lambda x: [(x, -d), (m, -d), (edge, -d), (edge, d), (m, d), (x, d)]
                    bare, lined = {0: STONE, 4: STONE}, (5,)
                lo, hi = o(x0), o(x1)
                top = z1
                if k.near:
                    pl, ml = grooved(lo, 11.5, 0.54, 3.2, (PIERS, BANDS)[(i + (side > 0)) % 2], STONE, bare, lined if i < 4 else ())
                    ph = grooved(hi, 11.5, 0.54, 3.2, PIERS, STONE, bare)[0]
                    f = lambda q, t: [(lerp(u[0], v[0], t), lerp(u[1], v[1], t)) for u, v in zip(lo if q else pl, hi if q else ph)]
                    t = 1 - 6 / (z1 - z0)
                    e = grown(f(True, t), 0.5)
                    with kept(k):
                        shaft(k, pl, ml, z0, top - 6, None, None, f(False, t))
                        shaft(k, e, [STONE] * 6, top - 6, top, ROOF, TRIM, grown(hi, 0.5))
                    z = lerp(z0, z1, 0.5)
                    q = grown(f(True, 0.5), -0.8)
                    shaft(k, q, [STONE] * 6, z, z + 2.6, DECK, TRIM)
                else:
                    pick = (lambda q: q) if not k.far else (lambda q: [q[j] for j in ((0, 2, 3, 5))])
                    with kept(k):
                        shaft(k, pick(lo), [TRIM if j in lined and i < 4 else PIERS for j in ((0, 1, 2, 3, 4, 5) if not k.far else (0, 2, 3, 5))], z0, top, ROOF, None, pick(hi))
            # The light: it runs down the middle of the crack, set back from both fronts.
            both = b[3] is not None or i < 4
            if both or True:
                d = b[4] - k.by(7, 6, 1)
                w = k.by(1.5, 2.0, 3.0)
                for y in (-d, d):
                    v = [(x + e, y + t, z) for x, z in ((a[1], z0 + 2), (b[1], z1 + (2 if i < 4 else -8))) for e, t in ((-w / 2, -0.6), (w / 2, -0.6), (w / 2, 0.6), (-w / 2, 0.6))]
                    if i < 4:
                        with kept(k):
                            raw(k, v, [((0, 1, 5, 4), LAMP), ((1, 2, 6, 5), LAMP), ((2, 3, 7, 6), LAMP), ((3, 0, 4, 7), LAMP)] if not k.far else [((0, 1, 5, 4) if y < 0 else (2, 3, 7, 6), LAMP)])
            if not k.far and i < 4:
                for t in (0.3, 0.75)[: k.by(2, 1, 0)]:
                    x, z = lerp(a[1], b[1], t), lerp(a[0], b[0], t)
                    for y in (-0.55, 0.1, 0.6)[: k.by(3, 1, 0)]:
                        k.box(x - g - 1.5, x + g + 1.5, y * b[4] - 2, y * b[4] + 2, z, z + 2.6, TRIM, DECK)
        # On the roof of the lower half the line goes on along the wall of the higher one, to the top.
        for i in range(4, 7):
            a, b = marks[i], marks[i + 1]
            # (The wall leans: the light is laid on it, a gutter of bronze round it.)
            for y in (0,):
                w = k.by(1.5, 2.0, 3.0)
                x0, x1 = a[1] - g + 0.5, b[1] - g + 0.5
                v = [(x + e, y + t, z) for x, z in ((x0, a[0] + 3), (x1, b[0] - 7)) for e, t in ((-0.7, -w / 2), (0.7, -w / 2), (0.7, w / 2), (-0.7, w / 2))]
                with kept(k):
                    raw(k, v, [((0, 1, 5, 4), LAMP), ((1, 2, 6, 5), LAMP), ((2, 3, 7, 6), LAMP)][k.by(0, 0, 1): k.by(3, 3, 2)])
        ribbon(k, [(14, -36), (14, 36)], 424, 3.0, k.by(1.2, 1.6, 3), sides=(0, 1, 2) if not k.far else (2,))
        # The buttresses: two on each front, unlike in height, stepped.
        for x0, x1, y, top in ((-80, -50, -1, 306), (50, 80, 1, 322), (42, 74, -1, 236), (-66, -38, 1, 232))[: k.by(4, 4, 2)]:
            for j, (t, out) in enumerate(((0.55, 80), (0.82, 73), (1.0, 66)) if not k.far else ((0.9, 76),)):
                z1 = lerp(86, top, t)
                o = rect(x0 + 2.5 * j, x1 - 2.5 * j, *sorted((y * 40, y * out)))
                tier(k, o, 84, z1, 10, (BANDS, PIERS)[j % 2], crest=3 if j == 1 else 0, seed=s + j, plain=(2,) if y < 0 else (0,), head=6)
            if not k.far:
                for x in (x0 + 7, x1 - 7):
                    rib(k, [(x, y * 64, top - 8), (x, y * 63, top + 8), (x, y * 54, top + 34), (x, y * 45, top + 46)], 2.2, (5, 2.4), (1, 0, 0), (7, 3))
        # Side houses.
        for x, w, top in ((-1, 34, 214), (1, 40, 166)):
            tier(k, rect(*sorted((x * 80, x * 97)), -w, w), 84, top, 11, BANDS, crest=3, oriels=1, seed=s + 9 + x, plain=(1,) if x < 0 else (3,))
            tops(k, (*sorted((x * 88, x * 96)), -w + 2, w - 2), top, s + 3 + x, "hall" if x < 0 else "plant")
        tops(k, (18, 58, -36, 36), 430, s + 5, "plant", 9)
        tops(k, (-80, -72, -50, 50), 262, s + 6)
        # The head.
        tier(k, rect(-36, -12, -22, 20), 604, 622, 8, BANDS, crest=0, seed=s + 7, head=4)
        spire(k, -27, 6, 620, 1.2, 19)


def tour13(k, p, s):
    """The S: a round tower that one curved cleft parts into two halves like hands that hold one another; each is drawn in
    from the street by its own steps, one ends two hundred metres over the other, a bent line of gold between them."""
    big, amp, gap = 82.0, 25.0, 9.0
    mid = lambda y: amp * math.sin(PI * y / big)
    slope = lambda y: amp * PI / big * math.cos(PI * y / big)
    off = lambda y: gap / 2 * math.sqrt(1 + slope(y) ** 2)

    def end(r, side, up):
        """Where a wall of the cleft meets the circle of radius r."""
        lo, hi = 0.0, r
        for _ in range(40):
            y = (lo + hi) / 2
            if math.hypot(mid(up * y) + side * off(up * y), y) < r:
                lo = y
            else:
                hi = y
        return up * lo

    def half(r, side):
        """The outline of a half of radius r (side: +1 east, -1 west), and its sides on the cleft."""
        y0, y1 = end(r, side, -1), end(r, side, 1)
        m = k.by(12, 6, 3)
        wall = [(mid(y) + side * off(y), y) for y in [lerp(y1, y0, i / m) if side > 0 else lerp(y0, y1, i / m) for i in range(m + 1)]]
        a0 = math.atan2(y0, wall[-1][0]) if side > 0 else math.atan2(y1, wall[-1][0])
        a1 = math.atan2(y1, wall[0][0]) if side > 0 else math.atan2(y0, wall[0][0]) + TAU
        n = max(4, round(r * (a1 - a0) / k.by(12.5, 24, 56)))
        return wall + arc(r, a0, a1, n)[1:-1], tuple(range(m))
    foot(k, ring(0, 0, 88, k.by(24, 14, 7)), 90, 700)
    west = ((82, 150), (76, 236), (68, 342), (60, 452), (52, 548), (43, 622), (34, 664))
    east = ((82, 118), (75, 196), (67, 286), (58, 372), (48, 436))
    with laid(k):
        for side, steps in ((-1, west), (1, east)):
            if k.far:
                steps = steps[1::2] if side < 0 else steps[::2]
            z = 84
            for i, (r, top) in enumerate(steps):
                o, walls = half(r, side)
                tier(k, o, z - 2, top, 12.5, (PIERS, BANDS)[(i + (side > 0)) % 2], walls, crest=0, seed=s + i, belts=(lerp(z, top, 0.5),) if top - z > 80 else (), head=6, free=430 if side < 0 else None, calm=i > 3 or i == 1)
                if k.near:
                    # A box or two hung on it, a rib up the wall that meets the next step.
                    for a in (0.35, 0.95, 1.5, 2.2, 2.8):
                        a = a - PI / 2 if side > 0 else a + PI / 2
                        if i + 1 < len(steps):
                            c, q, d = math.cos(a), math.sin(a), steps[i + 1][0]
                            if any(side * (e * c - mid(e * q)) < off(e * q) + 3 for e in (r, d)):
                                continue
                            rib(k, [(u * c, u * q, v) for u, v in ((r + 1.4, top - 34), (r + 1.8, top - 2), (r - 1, top + 9), (d + 0.8, top + 15))], 1.8, (3.4, 1.8), (-q, c, 0), (6, 3))
                z = top
        # The gold: the S itself, laid low between the walls of the lower half and again up the higher one; upright lines
        # just inside both mouths.
        m = k.by(22, 10, 4)
        low, high = 436, 664
        for z, r in ((low - 9, 46),):
            ribbon(k, [(mid(y), y) for y in (lerp(-r, r, i / m) for i in range(m + 1))], z, k.by(1.0, 1.8, 4), k.by(1.0, 1.6, 4.0))
        for y in (-1, 1):
            for r, z0, z1 in ((70, 92, 196), (54, 196, 372), (40, 372, 432))[: k.by(3, 3, 2)]:
                u = y * r
                glow(k, mid(u), u, math.atan2(y, y * slope(u)), z0, z1, k.by(1.2, 1.8, 3.4), 0.6)
        # Over the lower half the wall of bronze shows, a line of light up it.
        for y in (-14, 14)[: k.by(2, 2, 1)]:
            glow(k, mid(y) - off(y) + 0.5, y, math.atan2(-slope(y), 1), 446, 610, k.by(1.0, 1.6, 3.0), 0.7)
        for i, z in enumerate((120, 168, 214, 262, 310, 356, 402)):
            y = (-44, 20, -12, 40, -30, 8, -20)[i]
            ties(k, (mid(y) - 7, y), (mid(y) + 7, y + 2), (z,), (7, 4)[i % 2], 2.8)
        if not k.far:
            tops(k, (14, 40, -20, 14), 436, s + 4, "plant", 9)
            tier(k, rect(-29, -8, -12, 13), 660, 678, 7, BANDS, crest=0, head=4, seed=s + 8)
        spire(k, -18, 0, 660 if k.far else 676, 1.3, 38 if k.far else 23)


def tour14(k, p, s):
    """The sliced obelisk: a slender square shaft cut through six times aslant, each cut turned a quarter from the last;
    what is over it has slid a little down the slope, and the light of the core shows all round in the cut."""
    # Half its width, the height of the cut under it in the middle.
    parts = ((45, 78), (39, 214), (33.5, 344), (28, 470), (23, 592), (18, 706), (13, 806))
    foot(k, facet(rect(-61, 61, -61, 61), 9)[0] if not k.far else rect(-61, 61, -61, 61), 88, 980)
    tilt, gap, c = 0.62, 8.0, [0.0, 0.0]
    ways = [(math.cos(PI / 2 * i + 0.0), math.sin(PI / 2 * i + 0.0)) for i in range(8)]

    def plane(i, up=0.0):
        """The cut under part i."""
        if i == 0:
            return lambda x, y: 80.0
        (u, v), z = ways[i], parts[i][1]
        return lambda x, y, b=tuple(parts[i][2:]): z + up + tilt * (x * u + y * v)
    with laid(k):
        for i, (h, z) in enumerate(parts):
            if i:
                # (It slides the way the cut falls.)
                c = [c[0] - ways[i][0] * 2.2, c[1] - ways[i][1] * 2.2]
            o = [(c[0] + x, c[1] + y) for x, y in rect(-h, h, -h, h)]
            last = i == len(parts) - 1
            hi = plane(i + 1) if not last else (lambda x, y: 872 + 1.3 * ((x - c[0]) * ways[i + 1][0] + (y - c[1]) * ways[i + 1][1]))
            tier(k, o, plane(i, gap if i else 0), hi, lerp(11, 6.5, i / 6), (PIERS, BANDS)[i % 2], seed=s + i, head=5 if i < 5 else 3.5, top=STONE if not last else SHELL)
            if i:
                # The core in the cut, and the light round it.
                b = parts[i][0] * 0.80
                q = [(c[0] + x, c[1] + y) for x, y in rect(-b, b, -b, b)]
                lo, m = plane(i, -1.0), plane(i, gap + 6)
                with kept(k):
                    if not k.far:
                        shaft(k, q, [TRIM] * 4, lo, m)
                        shaft(k, [(c[0] + x, c[1] + y) for x, y in rect(-h, h, -h, h)], [STONE] * 4, plane(i, gap), plane(i, gap + 2), None, TRIM)
                e = b + (0.4 if not k.far else parts[i][0] * 0.2 - 0.5)
                ribbon(k, [(c[0] + x, c[1] + y) for x, y in rect(-e, e, -e, e)], plane(i, 1.8), k.by(2.4, 3.2, gap - 1), 0.8, closed=True, sides=(0,))
                if k.near:
                    # Struts of bronze that hold the cut open.
                    w = h * 0.93
                    for x, y in ((-w, -w), (w, -w), (w, w), (-w, w), (0, -w), (w, 0), (0, w), (-w, 0)):
                        x, y = c[0] + x, c[1] + y
                        z0 = plane(i)(x, y)
                        k.box(x - 0.9, x + 0.9, y - 0.9, y + 0.9, z0 - 2, z0 + gap + 2, TRIM)
            if k.near and i < 6:
                # Belts, level, across the tall parts.
                t0, t1 = z + tilt * h + 14, parts[i + 1][1] - tilt * h - 12
                for t in ((t0 + t1) / 2,) if t1 > t0 else ():
                    shaft(k, grown(o, -0.7), [STONE] * 4, t, t + 2.6, DECK, TRIM)
        # Its foot: four low houses against its sides.
        for i in range(4):
            with k.at(turn=PI / 2 * i):
                top = (150, 122, 168, 134)[i]
                tier(k, rect(-26, 22, -58, -40), 84, top, 9, BANDS, crest=3, oriels=1, seed=s + 20 + i, plain=(2,))
                tops(k, (-22, 18, -56, -47), top, s + 30 + i, ("hall", "plant")[i % 2])
        e = ways[len(parts)]
        spire(k, c[0] + e[0] * 9, c[1] + e[1] * 9, 868, 1.3, 110)


def tour15(k, p, s):
    """The three gates: a low gate of straight posts and a straight beam over the street, and two tall ones, unlike in height,
    that stand astride it crosswise; light lies under each beam and in the joints where they pass one another."""
    foot(k, facet(rect(-67, 67, -63, 63), 9)[0] if not k.far else rect(-67, 67, -63, 63), 88, 420)

    def beam(o, z0, z1, pitch, back, n, crest=2.6, **kw):
        """What lies on two posts: a soffit of bronze, a heavy course, then storeys."""
        tier(k, o, z0 + k.by(3, 3, 0), z1, pitch, back, crest=crest, seed=s + n, **kw)
        e = grown(o, k.by(1.2, 1.0, 0.1))
        with kept(k):
            shaft(k, e, [STONE] * len(e) if not k.far else [None] * len(e), z0, z0 + 4, None if k.far else DECK, TRIM)
    with laid(k):
        # The low gate: its posts east and west, the street between them.
        for i, x in enumerate((-1, 1)):
            tier(k, rect(*sorted((x * 16, x * 65)), -27, 27), 84, 172, 11, BANDS, crest=0, seed=s + i, belts=(128,), plain=())
        beam(rect(-61, 61, -26, 26), 171.5, 232, 11, PIERS, 2, oriels=1)
        # The two tall ones: posts south and north of it, that draw in once; a beam; a head.
        for x, mid, z0, z1, top in ((-1, 206, 312, 364, 402), (1, 176, 270, 318, 344)):
            a = sorted((x * 18, x * 45))
            b = sorted((x * 19.5, x * 42))
            for i, y in enumerate((-1, 1)):
                tier(k, rect(*a, *sorted((y * 31, y * 60))), 84, mid - 12 * i, 9, (PIERS, BANDS)[i], crest=2.6, oriels=1, seed=s + 5 + i)
                tier(k, rect(*b, *sorted((y * 31, y * 54))), mid - 12 * i - 2, z0 + 1, 8, (BANDS, PIERS)[i], crest=0, seed=s + 7 + i, belts=((mid + z0) / 2,))
                if not k.far:
                    m = mid - 12 * i
                    rib(k, [(x * 31, y * 61.2, m - 40), (x * 31, y * 61.4, m), (x * 31, y * 58, m + 12), (x * 31, y * 55, m + 20)], 2.2, (3.8, 2.0), (1, 0, 0), (7, 3))
            beam(rect(*b, -53, 53), z0, z1, 9, PIERS, 9 + x, oriels=1)
            c = sorted((x * 22, x * 39))
            if not k.far:
                tier(k, rect(*c, -37, 30), z1 - 2, lerp(z1, top, 0.55), 8, BANDS, crest=2, head=4, seed=s + 12 + x)
            tier(k, rect(*c, -24, 14) if not k.far else rect(*c, -30, 22), lerp(z1, top, 0.55 * (not k.far)) - 2, top, 7, PIERS, crest=0, head=4, seed=s + 14 + x)
            tops(k, (b[0] + 2, b[1] - 2, 38, 51), z1, s + 20 + x, "plant", 6)
            # The line under its beam.
            ribbon(k, [(x * 31, -29), (x * 31, 29)], z0 - k.by(1.1, 1.6, 5), k.by(1.0, 1.6, 4), k.by(1.0, 1.4, 22), sides=(0, 1))
            # The joints between its posts and the low gate.
            for y in (-29, 29):
                for e in (x * 41,):
                    glow(k, e, y, 0 if e > 0 and abs(e) > 30 or e < 0 and abs(e) < 30 else PI, 104, 222, k.by(1.0, 1.5, 3.4), 0.6)
        ribbon(k, [(0, -25), (0, 25)], 169.8 - k.by(0, 0, 3), k.by(1.0, 1.6, 4), k.by(1.0, 1.4, 20), sides=(0, 1))
        # What is on the roof of the low gate, and the two beams of bronze that hold the tall ones together.
        for x in (-1, 1):
            tops(k, (*sorted((x * 47, x * 59)), -22, 22), 232, s + 30 + x, "hall" if x < 0 else "plant", 6)
        tops(k, (-14, 14, -20, 20), 232, s + 33, "plant", 5)
        for y in (-42, 42):
            ties(k, (-20, y), (20, y), (262, 286), 6, 3)
        spire(k, -30, -5, 401, 1.0, 17)


def tour16(k, p, s):
    """The husk: three thick husks of storeys wound round a core, full to the heart, each lapping over the next, none as high as
    the last; their roofs come down in broad steps the way they wind, light in the laps, the core over them as a lantern."""
    foot(k, ring(0, 0, 73, k.by(18, 12, 6)), 88, 480)
    c = k.by(12, 8, 4)
    with laid(k):
        # A husk: from its lip, that laps over the one before it with the light between, to where it slips under the next. It is
        # full to the core, and its last storeys come down in three broad steps the way it winds.
        wide, lap = 2.62, 0.22
        out = lambda u: lerp(70, 41, u ** 0.8)
        for j, (a, top) in enumerate(((0.4, 392), (0.4 + TAU / 3, 316), (0.4 + 2 * TAU / 3, 240))):
            way = lambda u: a + wide * u
            lip = lambda u: out(u + 0.8) + 4.4
            at = lambda r, u: (r * math.cos(way(u)), r * math.sin(way(u)))

            def husk(f, u0, u1, n):
                """The outline between two places of its way, and its sides on the cleft."""
                o = [at(out(lerp(u0, u1, i / n)) * f, lerp(u0, u1, i / n)) for i in range(n + 1)]
                if u0 > 0:
                    return o + [at(18, u1), at(18, u0)], (), (n + 1,)
                m = k.by(3, 2, 1)
                o += [at(18, u1), at(18, lap)] + [at(lip(u) * f, u) for u in [lerp(lap, 0, i / m) for i in range(m + 1)]]
                return o, tuple(range(n + 2, n + 3 + m)), (n + 1,)
            steps = ((1.0, 0.50), (0.87, 0.78))
            z = 84
            for i, (f, t) in enumerate(steps if not k.far else steps[1:]):
                z1 = lerp(84, top, t)
                o, walls, core = husk(f, 0, 1, k.by(11, 7, 2))
                tier(k, o, z - 2, z1, 12.5, (BANDS, PIERS)[(i + j) % 2], walls, plain=core, crest=0, head=5, seed=s + i + 5 * j, belts=(lerp(z, z1, 0.5),), top=(ROOF, DECK)[i % 2])
                z = z1
            for i, (u0, u1, fall) in enumerate(((0, 0.40, 0), (0.40, 0.72, 0.075), (0.72, 1, 0.15))):
                o, walls, core = husk(0.75, u0, u1, k.by((5, 4, 3)[i], (3, 2, 2)[i], 1))
                z1 = lerp(84, top, 1 - fall)
                tier(k, o, z - 2, z1, 10.5, (PIERS, BANDS)[(i + j) % 2], walls, plain=core, crest=0, head=5, seed=s + 40 + i + 5 * j, top=(STONE, ROOF, DECK)[i])
                q = (u0 + u1) / 2 + (0.06 if not i else 0)
                r = (out(q) * 0.75 + 24) / 2
                with k.at(*at(r, q), 0, way(q)):
                    tops(k, (-6, 6, -8, 8), z1, s + 60 + i + 3 * j, "plant", 4)
            # The light: upright in the cleft at its mouth, and a short bow along it under the edge.
            u = 0.035
            for f, z0, z1 in ((1.0, 92, lerp(84, top, 0.48)), (0.87, lerp(84, top, 0.52), lerp(84, top, 0.76)), (0.75, lerp(84, top, 0.80), top - 6))[: k.by(3, 3, 1)]:
                glow(k, *at(lip(u) * f - 2.0, u), a - PI / 2, z0, z1, k.by(1.1, 2.0, 5), 0.5)
            m = k.by(5, 3, 1)
            ribbon(k, [at(lip(u) * 0.75 - 1.0, u) for u in [lerp(0.03, lap - 0.02, e / m) for e in range(m + 1)]], top - k.by(7, 5, -0.5), k.by(1.1, 1.8, 0.5), k.by(0.7, 1.0, 4), sides=(0, 1, 2) if not k.far else (2,))
            for q in (0.2, 0.5, 0.8) if k.near else ():
                r, g = out(q), way(q)
                ca, sa = math.cos(g), math.sin(g)
                z0, z1 = lerp(84, top, 0.50), lerp(84, top, 0.78)
                rib(k, [(u * ca, u * sa, v) for u, v in ((r + 1.4, 120), (r + 1.4, z0), (r * 0.87 + 1.6, z0 + 14), (r * 0.87 + 1.4, z1), (r * 0.75 + 1.4, z1 + 12))], 1.8, (3.6, 1.8), (-sa, ca, 0), (9, 3))
        # The core: bronze and glass, then stone, then the lantern.
        for r, z0, z1, back in ((25, 84, 330, PIERS), (21.5, 326, 412, BANDS), (17, 408, 440, PIERS)) if not k.far else ((24, 234, 412, PIERS), (17, 408, 456, PIERS)):
            tier(k, ring(0, 0, r, c), z0, z1, 8, back, crest=0, head=4, seed=s + z1)
        if not k.far:
            for z in (180, 256, 330, 370):
                k.prism(ring(0, 0, 25.8 if z < 330 else 22.6 if z > 330 else 25.8, c), z, z + 2.2, TRIM, DECK)
            with kept(k):
                k.prism(ring(0, 0, 11, k.by(12, 8, 5)), 438, 458, BANDS, ROOF)
                k.prism(ring(0, 0, 12, k.by(12, 8, 5)), 457, 459.6, STONE, ROOF, TRIM)
                k.prism(ring(0, 0, 7, k.by(12, 8, 5)), 459, 465.6, STONE, ROOF)
            for i in range(k.by(6, 3, 0)):
                g = TAU * i / k.by(6, 3, 1)
                k.beam([(12.2 * math.cos(g), 12.2 * math.sin(g), 439), (12.2 * math.cos(g), 12.2 * math.sin(g), 460)], 1.2, 1.6, TRIM, (-math.sin(g), math.cos(g), 0))
            ribbon(k, ring(0, 0, 11.3, k.by(12, 8, 5)), 446, 1.4, 0.4, closed=True, sides=(0,))
        spire(k, 0, 0, 440 if k.far else 465, 0.9 if not k.far else 5, 38 if k.far else 13.5)


def tour17(k, p, s):
    """The causeway: a hill of six-sided columns of stone packed like basalt, from the street up to a summit off the middle;
    a jagged crack follows their joints right through the hill, and glows."""
    foot(k, ring(0, 0, 104, 6, 0.0) if k.far else facet(ring(0, 0, 106, 6, 0.0), 12)[0], 60, 300)
    rnd = random.Random(s + 3)
    rad = 18.4 if not k.far else 36.5
    dx, dy = rad * 1.5, rad * math.sqrt(3)
    peak = (14.0, 16.0)
    cells = []
    for i in range(-4, 5):
        for j in range(-4, 5):
            x, y = dx * i, dy * (j + (i % 2) * 0.5)
            jump = rnd.uniform(-1, 1), rnd.random()
            d = math.hypot(x, y)
            if d > (84 if not k.far else 70):
                continue
            # The crack: which side of a crooked way through the joints.
            side = 1 if y > 0.34 * x + 6 + 15 * math.sin(x * 0.05) else -1
            top = 74 + 206 * max(0.0, 1 - math.hypot(x - peak[0], y - peak[1]) / 118) ** 1.25 * (1 if side > 0 else 0.80)
            top = 13 * round((top + 11 * jump[0]) / 13)
            cells.append((x, y, side, top, jump[1]))
    high = max(cells, key=lambda q: q[3])
    with laid(k):
        gap = 4.0
        for n, (x, y, side, top, u) in enumerate(cells):
            # The halves stand apart, across the way of the crack.
            x, y = x - side * gap * 0.32, y + side * gap * 0.95
            o = ring(x, y, rad - (0.55 if not k.far else 0), 6)
            if (x, y) and n == cells.index(high):
                top = 288
            around = [q[3] for q in cells if 1 < math.dist((q[0], q[1]), cells[n][:2]) < rad * 1.9]
            low = max(56, min(around) - 4 if len(around) == 6 else 56)
            tier(k, o, low, top, 9.2 if not k.far else 30, (BANDS, PIERS, PIERS)[int(u * 3)], crest=0, head=4.5, seed=s + n, top=(ROOF, DECK, STONE)[int(u * 17) % 3], lip=0.0, belts=(lerp(low, top, 0.5),) if k.near and top - low > 90 else ())
            if k.near:
                what = int(u * 97) % 5
                if what == 0 and top < 270:
                    k.prism(ring(x, y, rad * 0.62, 6), top - SINK, top + 3.4, STONE, ROOF, bevel=0.4)
                    k.prism(ring(x, y, rad * 0.4, 6), top + 3, top + 5.4, PLATES, ROOF)
                elif what in (1, 2):
                    tops(k, (x - 9, x + 9, y - 9, y + 9), top, s + n, "plant", 4)
                elif what == 3:
                    parapet(k, grown(o, -1.6), top, 1.3, 0.6)
                    k.prism(ring(x, y, rad * 0.5, 6), top - SINK, top + 1.2, PLATES, DECK)
                else:
                    parapet(k, grown(o, -0.4), top, 1.4, 0.8)
            elif not k.far and int(u * 97) % 5 == 0:
                k.prism(ring(x, y, rad * 0.6, 6), top - SINK, top + 4, STONE, ROOF)
        # The light in the crack: along the joints between the two halves.
        edges = []
        for a in cells:
            for b in cells:
                if a[2] > 0 > b[2] and math.dist(a[:2], b[:2]) < rad * 1.9:
                    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    l = math.dist(a[:2], b[:2])
                    t = (-(b[1] - a[1]) / l * rad / 2, (b[0] - a[0]) / l * rad / 2)
                    edges.append((m, t, min(a[3], b[3])))
        for m, t, top in edges:
            q = [(m[0] - t[0], m[1] - t[1]), (m[0] + t[0], m[1] + t[1])]
            ribbon(k, q, top - k.by(5, 5, 6), k.by(1.4, 2.0, 7), k.by(0.9, 1.4, 4), sides=(0, 1, 2) if not k.far else (2,))
        if k.near:
            for i, (m, t, top) in enumerate(edges):
                if i % 2 == 0:
                    a = math.atan2(t[1], t[0]) + PI / 2
                    ties(k, (m[0] - 5 * math.cos(a), m[1] - 5 * math.sin(a)), (m[0] + 5 * math.cos(a), m[1] + 5 * math.sin(a)), (top - 16, top - 44), 4, 2)
        spire(k, high[0], high[1] + 4, 287, 0.8, 12.5)


def tour18(k, p, s):
    """The corner stair: terraces that all share one sheer corner and come down from it to the street, cut along their
    diagonal by the cleft; its two flights never step at one height, and the light falls down it like water."""
    foot(k, facet(rect(-116, 116, -116, 116), 14)[0] if not k.far else rect(-116, 116, -116, 116), 62, 360)
    e, g = 108.0, 3.6
    right = ((214, 88), (186, 122), (158, 158), (131, 196), (105, 236), (80, 278), (57, 318))
    left = ((214, 104), (184, 140), (154, 176), (125, 214), (97, 252), (71, 288))
    with laid(k):
        for side, steps in ((0, right), (1, left)):
            if k.far:
                steps = steps[side::2]
            z = 56
            for i, (w, top) in enumerate(steps):
                # A triangle with its long side on the diagonal, its sharp ends planed.
                h = g * math.sqrt(2)
                c = min(9.0, w * 0.10)
                o = [(e - w + h, e - w), (e, e - w), (e, e - h - c), (e - c * 0.5, e - h - c * 0.5)]
                o = [(e - w + h + c * 1.0, e - w), (e, e - w), (e, e - h - 4), (e - 2, e - h - 2), (e - w + h + c, e - w + c)]
                walls = (3,)
                if side:
                    o = [(y, x) for x, y in reversed(o)]
                    walls = (0,)
                tier(k, o, z - 2, top, 10.5, (PIERS, BANDS)[(i + side) % 2], walls, free=286 if not side else None, crest=2.6 if i % 2 else 0, oriels=1 if i > 2 else 0, seed=s + i + 9 * side, head=5, top=(ROOF, DECK)[(i + side) % 2])
                if i + 1 < len(steps):
                    n = steps[i + 1][0]
                    # On the terrace: halls and plant in a row.
                    a, b = e - w + 3, e - n - 2
                    row = ((e - n + 6, e - 6),) if n < 90 else ((e - n + 6, e - n / 2 - 3), (e - n / 2 + 3, e - 6))
                    for j, (u, v) in enumerate(row):
                        q = (u, v, a, b) if not side else (a, b, u, v)
                        tops(k, q, top, s + 7 * i + j + 50 * side, ("hall", "plant", "plant")[(i + j + side) % 3], 7)
                    if k.near:
                        for u in (0.25, 0.75):
                            x = lerp(e - n, e, u)
                            t = steps[i + 1][1]
                            q = [(x, e - w - 1.0, top - 22), (x, e - w - 1.0, top + 1), (x, lerp(e - w, e - n, 0.45), top + 11), (x, e - n - 0.6, min(top + 20, t - 6))]
                            q = q if not side else [(y, x_, z_) for x_, y, z_ in q]
                            rib(k, q, 1.8, (3.4, 1.8), (1, 0, 0) if not side else (0, 1, 0), (7, 3))
                z = top
        # The light down the diagonal: it lies on each step of the lower flight, and falls from one to the next.
        d = 0.0
        q = [(e - w + 9, top) for w, top in right]
        for i, (x, top) in enumerate(q if not k.far else q[::2]):
            nxt = (q if not k.far else q[::2])[i + 1][0] if i + 1 < len(q if not k.far else q[::2]) else e - 3
            ribbon(k, [(x - 4, x - 4), (nxt - 4, nxt - 4)], top - k.by(4, 4, 1), k.by(1.2, 1.8, 4), k.by(1.2, 1.8, 4.5), sides=(0, 1, 2) if not k.far else (2,))
            if i:
                last = (q if not k.far else q[::2])[i - 1][1]
                glow(k, x - 5, x - 5, -PI * 0.75, last - 3, top - 3, k.by(1.4, 2.0, 5), 0.6)
        # At the sheer corner the cleft opens from top to foot.
        glow(k, e - 8, e - 8, PI / 4, 70, 306, k.by(1.4, 2.0, 5), 0.6)
        for i, z in enumerate((110, 150, 190, 236, 270)):
            ties(k, (e - 16 - 4, e - 16 + 4), (e - 16 + 4, e - 16 - 4), (z,), 5, 2.4)
        # The head: over the last flight.
        tier(k, rect(e - 34, e - 5, e - 50, e - 13), 316, 340, 8, BANDS, crest=2, head=4, seed=s + 70)
        spire(k, e - 18, e - 28, 339, 0.9, 20)


# ---- Towers of several blocks ----

def large5(k, p, s):
    """Three great prisms back to back, parted by a Y of light: seen from above a cube drawn on the ground; each is drawn in
    toward the middle by its own steps and ends in a roof that rises to the cleft."""
    g = 6.0
    foot(k, ring(0, 0, 128, 6, PI / 6) if k.far else facet(ring(0, 0, 129, 6, PI / 6), 14)[0], 90, 700)
    four = ((0, 684, ((1.0, 0.24), (0.86, 0.46), (0.72, 0.66), (0.58, 0.84), (0.44, 1.0))), (1, 540, ((1.0, 0.32), (0.84, 0.62), (0.68, 0.84), (0.53, 1.0))), (2, 400, ((1.0, 0.42), (0.82, 0.76), (0.64, 1.0))))
    with laid(k):
        for n, top, steps in four:
            if k.far:
                steps = steps[::2] if len(steps) % 2 else steps[1::2]
            mid = PI / 2 + n * TAU / 3
            z = 84
            c, q = math.cos(mid), math.sin(mid)
            for i, (f, t) in enumerate(steps):
                l = 118 * f
                z1 = lerp(84, top, t)
                # A lozenge: its inner corner at the middle, the outer corners cut.
                a, b = mid - PI / 3, mid + PI / 3
                at = lambda u, v: (g * c + u * math.cos(a) + v * math.cos(b), g * q + u * math.sin(a) + v * math.sin(b))
                w = l * 0.14
                o = [at(0, 0), at(l, 0), at(l, l - w), at(l - w, l), at(0, l)] if not k.far else [at(0, 0), at(l, 0), at(l, l), at(0, l)]
                last = i == len(steps) - 1
                hi = (lambda x, y, z1=z1, l=l: z1 - 0.55 * (x * c + y * q - g)) if last else z1
                tier(k, o, z - 2, hi, lerp(14.5, 9.5, i / 4), (PIERS, BANDS)[(i + n) % 2], (0, len(o) - 1), free={0: (400, 1e9, 1e9)[n], len(o) - 1: (540, 400, 1e9)[n]}, rich=True, crest=3.4 if i % 2 == 0 else 0, oriels=2 if i < 3 else 0, seed=s + 10 * n + i, head=6, belts=(lerp(z, z1, 0.5),) if not last and z1 - z > 70 else (), top=ROOF)
                if last and not k.far:
                    # Its sloping roof: bars of bronze along the fall, a hatch between two of them.
                    for e in (0.25, 0.5, 0.75)[: k.by(3, 2, 0)]:
                        d = [(*at(l * u, l * w_), hi(*at(l * u, l * w_)) + 0.6) for u, w_ in ((e * 0.12, (1 - e) * 0.12), (e * 1.62, (1 - e) * 1.62)) if max(u, w_) < 1.3]
                        d = [d[0], tuple(lerp(d[0][q_], d[1][q_], 0.60 if e != 0.5 else 0.94) for q_ in range(3))]
                        k.beam(d, 2.2, 2.6, TRIM, (-q, c, 0))
                    k.box(*sorted((g * c + l * 0.75 * c - 6, g * c + l * 0.75 * c + 6)), g * q + l * 0.75 * q - 6, g * q + l * 0.75 * q + 6, z1 - 0.55 * l * 0.75 - 6, z1 - 0.55 * l * 0.75 + 6, STONE, ROOF)
                if not last:
                    # The terrace on each of its two outer sides.
                    m = 118 * steps[i + 1][0]
                    for side in (-1, 1):
                        h = (l * math.sqrt(3) / 2, m * math.sqrt(3) / 2)
                        with k.at(g * c, g * q, 0, mid + side * PI / 6):
                            if l - m > 12:
                                tops(k, (h[1] + 2, h[0] - 3, *sorted((side * m * 0.36, -side * m * 0.36))), z1, s + 5 * i + n + side, ("hall", "plant")[(i + n + (side > 0)) % 2], 8)
                    # A rib up the blunt corner.
                    r0, r1 = l - w * 0.5 + g, m * (1 - 0.07) + g
                    rib(k, [(u * c, u * q, v) for u, v in ((r0 + 1.6, z1 - 60), (r0 + 1.6, z1), (lerp(r0, r1, 0.5), z1 + 16), (r1 + 1.4, z1 + 26))], 3.0, (6, 2.6), (-q, c, 0), (8, 3))
                z = z1
        # The Y: a low line along each arm, upright ones at its mouths, a mast of bronze and light in the middle.
        for n in range(3):
            a = PI / 2 + PI / 3 + n * TAU / 3
            c, q = math.cos(a), math.sin(a)
            top = (540, 400, 400)[n]
            f = (0.53, 0.64, 0.58)[n]
            ribbon(k, [(6 * c, 6 * q), (118 * f * c, 118 * f * q)], top - 118 * f * 0.29 - 8, k.by(1.6, 2.4, 5), k.by(1.4, 2.0, 6), sides=(0, 1, 2) if not k.far else (2,))
            for r, z0, z1 in ((104, 92, 84 + (top - 84) * 0.36), (78, 84 + (top - 84) * 0.40, 84 + (top - 84) * 0.70))[: k.by(2, 2, 1)]:
                glow(k, r * c, r * q, a, z0, z1, k.by(1.8, 2.4, 6), 0.8)
            for i in range(6):
                z = lerp(110, top - 60, i / 5)
                r = (30, 62, 20, 84, 44, 26)[i] * (1 if z < 260 else 0.6)
                ties(k, (r * c + 7 * q, r * q - 7 * c), (r * c - 7 * q, r * q + 7 * c), (z,), (9, 5)[i % 2], 3.0)
        k.prism(ring(0, 0, 3.6, k.by(8, 5, 3)), 84, 612, TRIM, TRIM)
        # On the wall that looks over the two lower ones: the light goes on.
        for side in (-1, 1):
            a = PI / 2 + side * PI / 3
            c, q = math.cos(a), math.sin(a)
            glow(k, 26 * c - side * -q * 0 + 0, 26 * q + g * 0.52, a - side * PI / 2, (560, 430)[side > 0], 610, k.by(1.6, 2.2, 5), 0.6)
        spire(k, 0, 9, 676, 1.5, 22)


def large6(k, p, s):
    """The star: six long wings round a six-sided keep, each split from end to end by its own cleft; they step down to the
    street in turn, one half before the other, and from the sky the light is a star."""
    foot(k, ring(0, 0, 158, 6, 0) if k.far else facet(ring(0, 0, 158, 6, 0.0), 26)[0], 78, 380)
    reach = ((154, 1.0), (150, 0.80), (154, 0.92), (148, 0.72), (154, 0.86), (150, 0.66))
    with laid(k):
        for n, (out, up) in enumerate(reach):
            with k.at(turn=TAU / 6 * n):
                if k.far:
                    # (The two halves as one, in two steps.)
                    for x1, z0, z1, w in ((out - 14, 72, 80 + 90 * up, 23), (96, 80 + 90 * up, 262 * up, 19)):
                        tier(k, rect(20, x1, -w, w), z0, z1, plain=(3,))
                        ribbon(k, [(x1, 0), (40, 0)], z1, 0.8, 5.0, sides=(2,))
                    continue
                for side in (-1, 1):
                    m = 5
                    z = 72
                    for i in range(m):
                        # Longest low down; the two halves step half a step apart.
                        t = (i + (0.5 if side > 0 else 0)) / m
                        x1 = lerp(out, 52, t ** 0.9)
                        z1 = lerp(98, 292 * up, ((i + (0.45 if side > 0 else 0)) / (m - 0.55)) ** 1.15)
                        w = lerp(25, 17, i / (m - 1))
                        y = sorted((side * 3.4, side * w))
                        o = rect(20, x1, *y)
                        tier(k, o, z - 2, z1, 13.5, (PIERS, BANDS)[(i + n + (side > 0)) % 2], (2,) if side < 0 else (0,), plain=(3,), crest=3 if i % 4 == 0 else 0, head=5.5, seed=s + 12 * n + i, oriels=0, top=(ROOF, DECK)[(i + n) % 2], calm=True)
                        if i + 1 < m:
                            x0 = lerp(out, 52, ((i + 1 + (0.5 if side > 0 else 0)) / m) ** 0.9)
                            if x1 - x0 > 9 and k.near and (i + n + (side > 0)) % 2 == 0:
                                q = (x0 + 1.5, x1 - 3, *sorted((side * 6, side * (w - 2.5))))
                                tops(k, q, z1, s + 7 * n + i, ("hall", "plant", "plant")[(i + n) % 3], 6)
                            if k.near and i % 2 == (side > 0):
                                yy = side * w * 0.55
                                rib(k, [(x1 + 1.4, yy, z1 - 20), (x1 + 1.4, yy, z1), (lerp(x1, x0, 0.5), yy, z1 + 10), (x0 + 0.6, yy, z1 + 17)], 2.0, (3.6, 1.8), (0, 1, 0), (6, 3))
                        z = z1
                # The cleft: a line of light that goes down with the wing, an upright one at its end.
                q = [(lerp(out, 52, (i / 5) ** 0.9), lerp(98, 292 * up, (i / 4.45) ** 1.15) - 5) for i in range(5)] + [(38, 292 * up - 5)]
                for (x0, z0), (x1, z1) in zip(q, q[1:]):
                    ribbon(k, [(x0 - 5, 0), (x1 - 5, 0)], z0, k.by(1.3, 2.0, 4), k.by(1.3, 2.0, 5))
                glow(k, out - 6, 0, 0, 76, 92, k.by(1.8, 2.4, 5), 0.8)
                if k.near:
                    for x, z in ((130, 88), (104, 116), (80, 150), (62, 176)):
                        ties(k, (x, -5), (x, 5), (min(z, 60 + 200 * up),), 5, 2.4)
        # Low halls on the street's roof, in the six corners between the wings, unlike in height.
        for i in range(6) if not k.far else ():
            with k.at(turn=TAU / 12 + TAU / 6 * i):
                top = (128, 104, 142, 112, 134, 100)[i]
                tier(k, rect(54, 104, -15, 15), 76, top, 12, (BANDS, PIERS)[i % 2], crest=0, seed=s + 80 + i, plain=(3,), top=DECK, calm=True)
                tops(k, (60, 100, -12, 12), top, s + 86 + i, "hall", 6)
        # The keep: it turns by a twelfth at each stage.
        for i, (r, z0, z1) in enumerate(((58, 74, 236), (50, 232, 288), (40, 284, 326), (28, 322, 350)) if not k.far else ((54, 74, 280), (33, 276, 350))):
            o = ring(0, 0, r, 6, PI / 6 if i % 2 == 0 else 0.0)
            tier(k, o, z0, z1, 11 - i, (PIERS, BANDS)[i % 2], crest=3 if i < 3 else 0, head=5, seed=s + 90 + i)
            if k.near:
                parapet(k, grown(o, -0.6), z1, 1.4, 0.6)
        if not k.far:
            glass_house(k, 0, 0, 9, 349, 362, 6, 0.2, 0.25)
        spire(k, 0, 0, 350, 1.2, 29)


def large7(k, p, s):
    """The gorge: a mountain that a wedge has opened from the top; its two cliffs go apart in steps as they climb, the light
    lies at the bottom, bridges cross it, and one horn ends well under the other."""
    foot(k, facet(rect(-136, 136, -96, 96), 20)[0] if not k.far else rect(-136, 136, -96, 96), 92, 900)
    # Each cliff: the height of the step, its inner edge, its outer edge, half its depth.
    west = ((190, 6, 129, 88), (300, 11, 121, 80), (410, 17, 112, 71), (520, 23, 103, 62), (630, 29, 94, 53), (730, 35, 85, 44), (812, 41, 76, 35), (868, 47, 68, 26))
    east = ((168, 6, 129, 84), (270, 12, 119, 75), (372, 18, 109, 66), (474, 24, 99, 57), (570, 30, 89, 47), (650, 36, 79, 37), (706, 42, 69, 27))
    with laid(k):
        for side, steps in ((-1, west), (1, east)):
            if k.far:
                steps = steps[1::2] if len(steps) % 2 == 0 else steps[::2]
            z = 86
            for i, (top, a, b, d) in enumerate(steps):
                c = (b - a) * 0.16
                if side > 0:
                    o = [(a, -d), (b - c, -d), (b, -d + c), (b, d - c), (b - c, d), (a, d)] if not k.far else rect(a, b, -d, d)
                    walls = (len(o) - 1,)
                else:
                    o = [(-b + c, -d), (-a, -d), (-a, d), (-b + c, d), (-b, d - c), (-b, -d + c)] if not k.far else rect(-b, -a, -d, d)
                    walls = (1,)
                tier(k, o, z - 2, top, lerp(14, 9, i / 7), (PIERS, BANDS)[(i + (side > 0)) % 2], walls, free=704 if side < 0 else None, rich=i > 2, crest=3.6 if i % 2 == 0 else 0, head=6, oriels=2 if i < 5 else 0, seed=s + i + 20 * (side > 0), belts=(lerp(z, top, 0.5),) if i % 2 == 0 else ())
                if i + 1 < len(steps):
                    # The ledge over the gorge has its wall; the outer one its houses.
                    a1, b1, d1 = steps[i + 1][1:]
                    if k.near:
                        for y in (-1, 1):
                            tops(k, (*sorted((side * (a1 + 6), side * (b1 - 8))), *sorted((y * (d1 + 1), y * (d - 1.6)))), top, s + 3 * i + y, ("hall", "plant")[(i + (y > 0)) % 2], 7)
                    # A rib over the outer shoulder.
                    for y in (-0.45, 0.45)[: k.by(2, 1, 0)]:
                        rib(k, [(side * (b + 1.6), y * d, top - 50), (side * (b + 1.6), y * d, top), (side * lerp(b, b1, 0.5), y * d, top + 14), (side * (b1 + 1.2), y * d, top + 26)], 3.0, (6, 2.6), (0, 1, 0), (7, 3))
                z = top
        # The light: at the bottom of the gorge, and on every other ledge of the higher cliff.
        for y in (-1, 1):
            glow(k, 0, y * 78, y * PI / 2, 98, 176, k.by(2.6, 3.4, 7), 1.0)
            glow(k, 0, y * 62, y * PI / 2, 180, 290, k.by(2.6, 3.4, 9), 1.0)
        for z, d in ((292, 58), (176, 76))[: k.by(2, 1, 1)]:
            ribbon(k, [(0, -d), (0, d)], z, k.by(2.0, 3.0, 5), k.by(2.4, 3.0, 9), sides=(0, 1, 2) if not k.far else (2,))
        for (top, a, b, d), (_, a1, _, d1) in ((west[1], west[2]), (west[3], west[4]), (west[5], west[6]), (east[2], east[3]), (east[4], east[5])) if not k.far else ((west[3], west[4]), (east[4], east[5])):
            g = 1 if (top, a, b, d) in east else -1
            x = g * (a1 - 0.6)
            ribbon(k, [(x, -d1 + 4), (x, d1 - 4)], top + k.by(2, 2, 1), k.by(1.3, 2.0, 7), 0.8, sides=(1 if g > 0 else 0,) if not k.far else (1 if g > 0 else 0,))
        for i, (z, y) in enumerate(((130, -40), (164, 30), (214, -10), (262, 44), (318, -36), (356, 12), (430, -20), (500, 24))):
            j = next(q for q, v in enumerate(west) if v[0] > z)
            l = next(q for q, v in enumerate(east) if v[0] > z)
            if k.near or k.lod == 1 and i % 3 == 2:
                span(k, (-west[j][1] - 1.5, y), (east[l][1] + 1.5, y + 5), z, (9, 6)[i % 2], 4.0)
        tops(k, (46, 64, -22, 22), 706, s + 71, "plant", 9)
        if not k.far:
            glass_house(k, -58, -8, 6, 867, 882, 6, 0.2, 0.3)
        spire(k, -56, 10, 866, 1.4, 33)
        spire(k, 58, 14, 705, 1.1, 60)


def large8(k, p, s):
    """The prow: a solid wedge as broad as four blocks, cut across by three straight clefts into four slices, each higher than the
    one before it, from a low blunt stem to a stern of five hundred metres; their light lies in bars across it."""
    y0, y1 = -136.0, 142.0
    wide = lambda y: lerp(134, 20, (y - y0) / (y1 - y0))
    o = [(-142, -143), (142, -143), (27, 147), (-27, 147)]
    foot(k, o if k.far else facet(o, 10)[0], 88, 540)
    # Each slice: from where to where, then its steps: share of its width, set back behind, before, height.
    slices = (((-136, -72), ((1.0, 0, 0, 196), (0.85, 5, 0, 300), (0.70, 10, 0, 392), (0.55, 15, 0, 464), (0.40, 20, 6, 512))),
              ((-65, -13), ((1.0, 0, 0, 160), (0.84, 0, 0, 256), (0.67, 0, 0, 338), (0.50, 0, 0, 398))),
              ((-6, 44), ((1.0, 0, 0, 182), (0.81, 0, 0, 244), (0.62, 0, 0, 290))),
              ((51, 142), ((1.0, 0, 0, 128), (0.83, 0, 14, 166), (0.64, 0, 30, 200))))
    with laid(k):
        for n, ((a, b), steps) in enumerate(slices):
            over = slices[n + 1][1] if n < 3 else None
            z = 84
            for i, (f, back, fore, top) in enumerate(steps):
                if k.far and len(steps) > 3 and i in (1, 3)[: len(steps) - 3]:
                    continue
                u, v = a + back, b - fore
                p0, p1 = wide(u) * f, wide(v) * f
                o = [(-p0, u), (p0, u), (p1, v), (-p1, v)]
                clefts = ((0,) if n else ()) + ((2,) if n < 3 else ())
                tier(k, o, z - 2, top, lerp(14, 10, i / 4), (PIERS, BANDS)[(i + n) % 2], clefts, free={2: over[-1][3] if over else 0}, crest=3 if (i + n) % 2 == 0 else 0, head=6, oriels=2 if i < 3 else 0, seed=s + 9 * n + i, belts=(lerp(z, top, 0.5),) if top - z > 84 else (), top=(ROOF, DECK)[(i + n) % 2])
                if i + 1 < len(steps):
                    g = steps[i + 1][0]
                    for side in (-1, 1):
                        # The ledge along each flank, that runs aslant with it.
                        m, l = (u + v) / 2, (v - u)
                        x = side * wide(m) * (f + g) / 2
                        d = wide(m) * (f - g)
                        with k.at(x, m, 0, side * math.atan((wide(u) - wide(v)) * (f + g) / 2 / l)):
                            for j, (q0, q1) in enumerate(((-0.40, -0.05), (0.05, 0.40))):
                                tops(k, (-d / 2 + 3, d / 2 - 3.5, q0 * l, q1 * l), top, s + 7 * i + j + n + side, ("hall", "plant", "plant")[(i + j + n) % 3], 7)
                    if n == 3:
                        w = steps[i + 1][2]
                        tops(k, (-p1 * 0.62, p1 * 0.62, b - w + 1.5, v - 3), top, s + 60 + i, "plant", 5)
                        rib(k, [(0, v + 1.4, top - 34), (0, v + 1.6, top), (0, lerp(v, b - w, 0.5), top + 10), (0, b - w + 0.8, top + 18)], 3.0, (5, 2.4), (1, 0, 0), (7, 3))
                    for side in (-1, 1) if n < 3 else ():
                        m = (u + v) / 2
                        c = [wide(m) * q for q in (f, g)]
                        rib(k, [(side * (c[0] + 1.4), m, top - 50), (side * (c[0] + 1.6), m, top), (side * lerp(*c, 0.5), m, top + 14), (side * (c[1] + 1.0), m, top + 25)], 3.0, (5.6, 2.4), (0, 1, 0), (7, 3))
                z = top
            if n == 3:
                break
            # The light in the cleft before it: a bar low down between the roofs, upright lines just inside its two mouths.
            y = b + 3.5
            f, top = over[-1][0], over[-1][3]
            ribbon(k, [(-wide(y) * f, y), (wide(y) * f, y)], top - 9, k.by(1.5, 2.2, 5), k.by(1.5, 2.2, 5.5), sides=(0, 1, 2) if not k.far else (2,))
            low = 92
            for (f, _, _, z1) in over[: k.by(4, 4, 2)]:
                for side in (-1, 1):
                    glow(k, side * (wide(y) * f - 8), y, 0 if side > 0 else PI, low, z1 - 6, k.by(1.7, 2.3, 5.5), 0.7)
                low = z1 + 4
            for i, z in enumerate((120, 158, 204, 262, 318, 366)):
                if z < top - 14:
                    x = (-0.55, 0.4, -0.2, 0.3, -0.25, 0.1)[i] * wide(y)
                    ties(k, (x, y - 5), (x, y + 5), (z,), (9, 5)[i % 2], 3)
            # Over the next slice its wall of bronze has done, and looks on: ribs of bronze come down from it to that roof.
            for x in (-0.6, 0.6):
                x *= wide(y) * f
                rib(k, [(x, b + 0.8, top + 52), (x, b + 9, top + 40), (x, b + 17, top + 20), (x, b + 20, top - 1)], 2.6, (2.6, 4.6), (1, 0, 0), (8, 3))
        # The head of the stern: a last storey, then a mast off the middle.
        tier(k, rect(-30, 22, -110, -88), 510, 524, 8, BANDS, crest=0, head=4, seed=s + 50)
        spire(k, -16, -99, 523, 1.1, 16)
