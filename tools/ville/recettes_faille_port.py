"""The starport of the city's own style: the split deck. Two immense stone floors slid past each other along a cleft that
crosses the whole port from corner to corner, lined with bronze, lit from deep inside. On its north lip the terminal, a
ridge of glass whose ribs leap the cleft; astride it the control tower, two blades that lean on one another with light
between them. The ships are below: one sees the doors of their hangars. Everything is drawn along the cleft or square to
it: u runs with it, v across, the plan being turned by an eighth (the sides of the port cut its corners)."""
import math
import random
from kit import (BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, UNDER, WATER, grown, lerp, rect, ring, soft, square)
from recettes_faille_quartiers import clip, dish, loose, middle


# ---- Words ----

def world(o):
    """An outline of the port's own plan (u, v) in that of the building."""
    c = math.sqrt(0.5)
    return [((u - v) * c, (u + v) * c) for u, v in o]


def ccw(o):
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))
    return list(o) if s > 0 else list(o)[::-1]


def octo(u, v, w, d, c):
    """A rectangle round a point, its corners cut."""
    return soft(u, v, w, d, c, 1)


def bx(k, x0, x1, y0, y1, z0, z1, mat, top=None):
    """A box without its bottom (or, on a wall, its back)."""
    k.box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1, mat, top)
    k.heaps[k.into][-1].f.pop(0)


def spark(k, u, v, z, a=0.9, h=0.8):
    """A lamp on the floor."""
    q = [(u - a / 2, v - a / 2, z), (u + a / 2, v - a / 2, z), (u + a / 2, v + a / 2, z), (u - a / 2, v + a / 2, z), (u, v, z + h)]
    k.put(q, [((3, 2, 1, 0), LAMP, 0, None)] + [((i, (i + 1) % 4, 4), LAMP, 0, None) for i in range(4)])
    k.heaps[k.into][-1].f.pop(0)


def rim(k, a, b, z0, z1, mat, top=None):
    """A kerb between two outlines of as many corners, the second inside the first."""
    n, top = len(a), mat if top is None else top
    v = [(*p, z) for z in (z0, z1) for o in (a, b) for p in o]
    f = [((n + i, i, (i + 1) % n, n + (i + 1) % n), mat, 0, None) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        f += [((i, j, 2 * n + j, 2 * n + i), mat, 0, None), ((n + j, n + i, 3 * n + i, 3 * n + j), mat, 0, None), ((2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), top, 0, None)]
    k.put(v, f)
    del k.heaps[k.into][-1].f[:n]


def strip(a, b, w):
    """The outline of a line of some width."""
    l = math.dist(a, b)
    x, y = (a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2
    return [(a[0] - x, a[1] - y), (b[0] - x, b[1] - y), (b[0] + x, b[1] + y), (a[0] + x, a[1] + y)]


def dashes(a, b, w, on, off):
    l = math.dist(a, b)
    n = max(1, int((l + off) / (on + off)))
    at = lambda t: (lerp(a[0], b[0], t / l), lerp(a[1], b[1], t / l))
    return [strip(at(i * (on + off)), at(i * (on + off) + on), w) for i in range(n)]


def chevron(u, v, w, t, way):
    """A V of paint, its point where it is drawn, looking along `way` (a turn)."""
    c, e, h = math.cos(way), math.sin(way), w / 2
    return [(u + x * c - y * e, v + x * e + y * c) for x, y in ((0, 0), (-h, h), (-h - t, h), (-t, 0), (-h - t, -h), (-h, -h))]


def slant(u0, u1, v0, v1, n, lean):
    """Stripes aslant between two lines of v."""
    s = (u1 - u0) / n
    return [[(u0 + s * i, v0), (u0 + s * (i + 0.5), v0), (u0 + s * (i + 0.5) + lean, v1), (u0 + s * i + lean, v1)] for i in range(n)]


def band(o, d0, d1, mat):
    """A line drawn all along an outline, from d0 to d1 metres outside it (inside: below nought)."""
    a, b, n = grown(o, d0), grown(o, d1), len(o)
    return [([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], mat) for i in range(n)]


def corners(o, d0, d1, mat, reach=0.2):
    """The same, only round its cut corners."""
    out = []
    for i, q in enumerate(band(o, d0, d1, mat)):
        a, b, c, d = q[0]
        if math.dist(a, b) < 0.45 * max(math.dist(x, y) for x, y in zip(o, o[1:] + o[:1])):
            out.append(q)
        else:
            t = lambda p, r, f: (lerp(p[0], r[0], f), lerp(p[1], r[1], f))
            out += [([a, t(a, b, reach), t(d, c, reach), d], mat), ([t(a, b, 1 - reach), b, c, t(d, c, 1 - reach)], mat)]
    return out


def bordered(o, mat, line=TRIM, wide=4.0):
    """A field of the floor and the broad line of bronze round it."""
    o = ccw(o)
    return [(o, line), (grown(o, -wide), mat)]


def floor(k, z, base, shapes):
    k.inlay(z, base, [(world(ccw(o)), m) for o, m in shapes])


# ---- The two floors ----

def bounded(o, d=9.0):
    """An outline kept d metres inside the box."""
    s = (480 - d) * math.sqrt(2)
    for n in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        o = clip(o, (n[0] * s, 0), n)
    return o


def table(k, o, z, top, base=60.0, thick=5.5, back=4.0, slid=None):
    """One slab of the floor: its heavy edge of stone, under it a band of windows set back. slid: a second slab under it,
    pushed out by (u, v), that many metres lower."""
    o = ccw(o)
    if slid and not k.far:
        q = bounded([(u + slid[0], v + slid[1]) for u, v in o], 11.5)
        with k.heap("body"):
            if k.near:
                k.loft([(q, base), (q, z - slid[2] - 0.6), (grown(q, -0.6), z - slid[2])], [STONE, STONE], DECK, TRIM, (0, 2))
            else:
                k.prism(q, base, z - slid[2], STONE, DECK, TRIM)
    with k.heap("body"):
        if k.far:
            return k.prism(o, base, z, STONE, top, TRIM)
        # (In one piece: the band set back, then the slab.)
        q, c = grown(o, -back), 0.7 if k.near else 0.0
        rings = [(q, base), (q, z - thick - 0.8), (o, z - thick), (o, z - c)] + ([(grown(o, -c), z)] if c else [])
        k.loft(rings, [BANDS, TRIM, STONE, STONE], top, TRIM, (0, 0, 0, 2))


def edge(k, o, z, every=20.0, rail=True):
    """What runs along the edge of a slab: a rail, clamps of bronze over its joints."""
    o = ccw(o)
    if k.far:
        return
    for a, b in zip(o, o[1:] + o[:1]):
        l = math.dist(a, b)
        with k.wall(a, b):
            if k.near and rail:
                bx(k, 0.6, l - 0.6, z - 0.3, z + 1.15, -1.45, -1.2, TRIM)
            n = max(1, round(l / (every * k.by(1, 3, 1))))
            for i in range(n):
                x = l * (i + 0.5) / n
                bx(k, x - 1.1, x + 1.1, z - 6.6, z + 0.35, -1.0, 0.8, TRIM)


def door(k, u, v, w, d, z, leaves=4, along=True, seed=0, big=False, out=None):
    """The door of a hangar, closed: a pit with cut corners in the floor, its leaves, a heavy frame, lights. along: its
    leaves part along u."""
    r, c = random.Random(seed), 0.12 * min(w, d)
    o = octo(u, v, w, d, c)
    if k.far:
        return
    with k.heap("cut"):
        k.prism(o, z - 3.4, z + 1, TRIM, TRIM, TRIM)
    out = out or (6.5 if big else 4.5)
    g_ = 2.2 if out > 3 else 0.7
    with loose(k):
        rim(k, grown(o, out), grown(o, 0.05), z - 0.3, z + 1.2, STONE)
        if k.near:
            rim(k, grown(o, 1.4), grown(o, -0.9), z - 2.9, z + 1.7, TRIM)
            for a, b in zip(o, o[1:] + o[:1]):
                # Clamps across the frame; a line of light along its inner side.
                l = math.dist(a, b)
                with k.wall(a, b):
                    m = max(1, round(l / 32))
                    for i in range(m + 1 if l > 40 else 1):
                        x = lerp(4, l - 4, i / m) if l > 40 else l / 2
                        bx(k, x - g_, x + g_, z - 0.3, z + 1.7 + g_ * 0.2, 0.8, out + g_ * 0.4, TRIM)
                    if l > 30:
                        bx(k, 5, l - 5, z - 1.0, z - 0.5, -1.25, -0.8, LAMP)
        n = leaves
        for i in range(n):
            # Its leaves, each a little lower than the one it slides under; ribs, plates and paint on them.
            a, b = lerp(-0.5, 0.5, i / n), lerp(-0.5, 0.5, (i + 1) / n)
            q = rect(u + w * a + 0.4, u + w * b - 0.4, v - d / 2, v + d / 2) if along else rect(u - w / 2, u + w / 2, v + d * a + 0.4, v + d * b - 0.4)
            for j in range(8):
                p, e = o[j], o[(j + 1) % 8]
                q = clip(q, p, (e[1] - p[1], p[0] - e[0]))
            if len(q) < 3:
                continue
            t = z - 1.3 - 0.45 * (i % 2)
            k.prism(q, z - 3.3, t, TRIM, TRIM, TRIM)
            k.heaps[k.into][-1].f.pop(-2)
            if not k.near:
                continue
            m = middle(q)
            lu, lv = (w / n, d) if along else (d / n, w)
            last = i in (0, n - 1)
            half = lv / 2 - (c if last else 0) - 1.5
            with k.at(m[0] if along else u, v if along else m[1], 0, 0 if along else PI / 2):
                # (x across the leaf, y along it.)
                e = lu / 2 - 1.7
                s = max(3, round(2 * half / 11))
                for j in range(s + 1):
                    y = lerp(-half, half, j / s)
                    bx(k, -e, e, y - 0.5, y + 0.5, t - 0.2, t + 0.55, STONE if j % 3 == 0 else TRIM)
                for g in (-1, 1):
                    bx(k, g * e - 0.4, g * e + 0.4, -half, half, t - 0.2, t + 0.4, TRIM)
                if big:
                    y = half * 2 / s * (s // 2 - 0.5 * (s % 2)) - half + half / s
                    for g in (-1, 1):
                        bx(k, -e + 0.6, e - 0.6, g * half * 0.62 - 3.2, g * half * 0.62 + 3.2, t - 0.2, t + 0.28, HULL)
        if k.near:
            for p in o:
                l = math.dist(p, (u, v))
                spark(k, u + (p[0] - u) * (1 + g_ * 1.36 / l), v + (p[1] - v) * (1 + g_ * 1.36 / l), z + 1.1, 0.8 * g_, 0.7 * g_)


def threshold(u, v, w, d, way, seed):
    """Paint before a door, on the side ships come from: stripes, a bar, strokes that count it without a number."""
    r, out = random.Random(seed), []
    if way[1]:
        y = v + way[1] * (d / 2 + 10)
        y0, y1 = sorted((y, y + way[1] * 8))
        out += [(q, STONE) for q in slant(u - w * 0.40, u + w * 0.12, y0, y1, max(4, round(w / 14)), 5)]
        out += [(rect(u + w * 0.24 + 4.4 * i, u + w * 0.24 + 4.4 * i + 2.4, y0, y1), HULL) for i in range(r.randint(2, 4))]
    else:
        x = u + way[0] * (w / 2 + 10)
        x0, x1 = sorted((x, x + way[0] * 8))
        out += [([(b, a) for a, b in q], STONE) for q in slant(v - d * 0.40, v + d * 0.12, x0, x1, max(4, round(d / 14)), 5)]
        out += [(rect(x0, x1, v + d * 0.24 + 4.4 * i, v + d * 0.24 + 4.4 * i + 2.4), HULL) for i in range(r.randint(2, 4))]
    return out


# ---- What is between them ----

def way_of(k, a, b):
    """The frame of a stretch from a to b: x along it."""
    return k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0]))


def plant(k, x0, x1, y0, y1, z, up, r):
    """One machine of the trenches: a case with something on it."""
    what = r.random()
    if what < 0.34:
        bx(k, x0, x1, y0, y1, z - 0.3, z + up, MACHINE, TRIM)
        n = max(2, int((x1 - x0) / 2.4))
        for i in range(n):
            x = lerp(x0, x1, (i + 0.5) / n)
            bx(k, x - 0.35, x + 0.35, y0 - 0.5, y1 + 0.5, z + up * 0.25, z + up + 0.5, TRIM)
    elif what < 0.6:
        bx(k, x0, x1, y0, y1, z - 0.3, z + up * 0.7, PLATES, ROOF)
        n = max(1, round((x1 - x0) / (y1 - y0)))
        for i in range(n):
            q = min((x1 - x0) / n, y1 - y0) * 0.38
            k.lathe([(q, z + up * 0.7 - 0.2), (q, z + up * 0.7 + 1.3), (q * 0.75, z + up * 0.7 + 1.3), (0, z + up * 0.7 + 0.5)], 8, [TRIM, TRIM, MACHINE], (lerp(x0, x1, (i + 0.5) / n), (y0 + y1) / 2), flags=(0,))
    elif what < 0.8:
        q = min(y1 - y0, up) * 0.5
        k.pipe([(x0 + q * 0.4, (y0 + y1) / 2, z + q + 0.6), (x1 - q * 0.4, (y0 + y1) / 2, z + q + 0.6)], q, 8, SHELL)
        for x in (lerp(x0, x1, 0.25), lerp(x0, x1, 0.75)):
            bx(k, x - 0.6, x + 0.6, y0, y1, z - 0.3, z + q + 0.6, STONE)
    else:
        for i in range(3):
            f = 0.12 * i
            bx(k, lerp(x0, x1, f), lerp(x1, x0, f * 0.5), lerp(y0, y1, f * 0.7), lerp(y1, y0, f * 0.7), z - 0.3 + up * 0.3 * i, z + up * (0.42 + 0.29 * i), (MACHINE, BANDS, PLATES)[i], ROOF)


def trench(k, a, b, w, z, seed, up=12.0, bridges=(), mains=5):
    """A trench of the port from a to b: mains on trestles, machines along one side, gangways over it."""
    if k.far:
        return
    r, l = random.Random(seed), math.dist(a, b)
    with loose(k), way_of(k, a, b):
        s = w * 0.42
        for i in range(k.by(mains, 2, 0)):
            t = r.uniform(0.7, 1.7) if k.near else 2.0
            y, h = -s + (i + 0.5) * w * 0.52 / k.by(mains, 2, 1), z + 2.6 + (0, 3.4, 1.2, 4.2, 0.6, 2.6)[i % 6]
            k.pipe([(1, y, h), (l * 0.37, y, h), (l * 0.37 + 4, y, h + r.choice((-1.6, 1.8, 0.01))), (l - 1, y, h)], t, k.by(6, 4, 3), (SHELL, TRIM, STONE, SHELL)[i % 4])
        if not k.near:
            return
        n = max(2, round(l / 13))
        for i in range(n + 1):
            x = lerp(2, l - 2, i / n)
            bx(k, x - 0.4, x + 0.4, -s - 0.6, w * 0.13, z + 0.4, z + 1.5, TRIM)
            for y in (-s - 0.4, w * 0.13 - 0.4):
                bx(k, x - 0.4, x + 0.4, y, y + 0.8, z - 0.3, z + 8.2, TRIM)
            bx(k, x - 0.4, x + 0.4, -s - 0.6, w * 0.13, z + 7.6, z + 8.4, TRIM)
        x = 2.0
        while x < l - 8:
            q = r.uniform(5, 15)
            if r.random() < 0.82:
                plant(k, x, min(x + q, l - 1), w * 0.19, w * 0.41, z, r.uniform(0.25, 0.7) * up, r)
            x += q + r.uniform(1.2, 4)
        m = max(1, round(l / 30))
        for i in range(m):
            x = l * (i + 0.5) / m
            bx(k, x - 5, x + 5, w * 0.155, w * 0.155 + 0.7, z - 0.2, z + 0.5, LAMP)


def gang(k, a, b, za, zb, w=5.0, lit=True):
    """An open gangway from one slab to another."""
    if k.far:
        return
    with loose(k):
        k.bar((*a, za - 0.5), (*b, zb - 0.5), w, 1.3, STONE, DECK)
        if k.near:
            l = math.dist(a, b)
            n = ((a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2)
            for g in (-1, 1):
                k.bar((a[0] + g * n[0], a[1] + g * n[1], za + 0.45), (b[0] + g * n[0], b[1] + g * n[1], zb + 0.45), 0.25, 1.3, TRIM)
                k.bar((a[0] + g * n[0] * 0.6, a[1] + g * n[1] * 0.6, za - 1.8), (b[0] + g * n[0] * 0.6, b[1] + g * n[1] * 0.6, zb - 1.8), 0.8, 1.4, TRIM)


def island(k, u, v, w, d, z, h, seed):
    """What serves the doors: a low house of stone cut square, a second one slid over its end, plant beside it on a kerb."""
    r = random.Random(seed)
    if k.far:
        return
    g, along = r.choice((-1, 1)), w > d
    l, t = max(w, d), min(w, d)
    with loose(k), k.at(u, v, 0, 0 if along else PI / 2):
        # (x along it, from its heavy end.)
        e = lambda f: g * l * f
        if not k.near:
            return bx(k, e(-0.5), e(0.2), -t / 2, t / 2, z - 0.3, z + h, STONE, ROOF)
        bx(k, e(-0.5), e(0.5), -t / 2, t / 2, z - 0.3, z + 0.7, STONE, DECK)
        bx(k, e(-0.47), e(0.06), -t * 0.42, t * 0.42, z + 0.5, z + h * 0.55, BANDS, TRIM)
        bx(k, e(-0.5), e(0.12), -t / 2, t / 2, z + h * 0.45, z + h * 0.72, STONE, ROOF)
        bx(k, e(-0.42), e(-0.14), -t * 0.36, t * 0.5, z + h * 0.7, z + h, PLATES, ROOF)
        bx(k, e(-0.10), e(0.04), -t * 0.3, t * 0.3, z + h * 0.7, z + h * 0.86, MACHINE, TRIM)
        n = max(2, round(l * 0.34 / 5))
        for i in range(n):
            x = e(lerp(0.17, 0.46, i / (n - 1)))
            if r.random() < 0.75:
                bx(k, x - 1.4, x + 1.4, -t * 0.34, t * lerp(-0.05, 0.34, r.random()), z + 0.6, z + r.uniform(1.8, h * 0.55), (MACHINE, TRIM, PLATES)[i % 3], TRIM)
        for y in (-t / 2 - 0.15, t / 2 + 0.15):
            bx(k, e(-0.44), e(0.02), y - 0.2, y + 0.2, z + h * 0.40, z + h * 0.45, LAMP)
        bx(k, e(-0.3) - 0.3, e(-0.3) + 0.3, -0.3, 0.3, z + h - 0.2, z + h + 7, TRIM)


def mast_(k, u, v, z, h):
    """A thin mast with its lights."""
    with loose(k):
        k.loft([(square(u, v, 1.5), z - 0.3), (square(u, v, 0.5), z + h)], TRIM, TRIM, TRIM)
        if k.near:
            bx(k, u - 2.6, u + 2.6, v - 0.4, v + 0.4, z + h - 1, z + h - 0.3, TRIM)
            for g in (-1.7, 0, 1.7):
                bx(k, u + g - 0.6, u + g + 0.6, v - 0.7, v + 0.7, z + h - 0.4, z + h + 0.4, LAMP)


def fence(k, a, b, z, h=4.5):
    """Blast walls: plates that lean, between stays."""
    if not k.near:
        return
    l = math.dist(a, b)
    n = max(1, round(l / 8))
    with loose(k), way_of(k, a, b):
        for i in range(n):
            x0, x1 = l * i / n + 0.3, l * (i + 1) / n - 0.3
            v = [(x0, -1.4, z - 0.2), (x1, -1.4, z - 0.2), (x1, -0.9, z - 0.2), (x0, -0.9, z - 0.2), (x0, 0.8, z + h), (x1, 0.8, z + h), (x1, 1.2, z + h), (x0, 1.2, z + h)]
            k.put(v, [((0, 1, 5, 4), PLATES, 0, None), ((1, 2, 6, 5), TRIM, 0, None), ((2, 3, 7, 6), TRIM, 0, None), ((3, 0, 4, 7), TRIM, 0, None), ((4, 5, 6, 7), HULL if i % 2 else STONE, 0, None)])
            bx(k, x1 - 0.1, x1 + 0.7, -0.8, 2.4, z - 0.2, z + h * 0.6, TRIM)


def posts(k, a, b, z, every=26.0, h=9.0):
    """A row of lamps on their posts."""
    if not k.near:
        return
    n = max(1, round(math.dist(a, b) / every))
    with loose(k):
        for i in range(n + 1):
            u, v = lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)
            k.loft([(square(u, v, 0.7), z - 0.2), (square(u, v, 0.35), z + h)], TRIM, TRIM, TRIM)
            bx(k, u - 1.5, u + 1.5, v - 0.35, v + 0.35, z + h - 0.1, z + h + 0.35, LAMP, TRIM)


def freight(k, u, v, z, nx, ny, seed, along=True):
    """Cases in rows, not two rows alike."""
    if not k.near:
        return
    r = random.Random(seed)
    a, b = (6.1, 2.5) if along else (2.5, 6.1)
    with loose(k):
        for i in range(nx):
            for j in range(ny):
                if r.random() < 0.78:
                    x, y, m = u + i * (a + 0.6), v + j * (b + 0.6), r.choice((HULL, PLATES, PLATES, MACHINE, STONE))
                    bx(k, x, x + a, y, y + b, z - 0.2, z + 2.6 * r.choice((1, 1, 2)), m, ROOF if m == PLATES else m)


# ---- The cleft ----

def cut_cleft(k):
    """The slot between the two floors, from one edge of the port to the other: straight walls of bronze, a floor of light."""
    with k.heap("cut"):
        if k.far:
            return k.box(-700, 700, 36, 64, 22, 130, TRIM)
        for v0, v1, z0, z1 in ((36, 64, 30, 63), (40, 60, 6, 31)):
            k.box(-700, 700, v0, v1, z0, z1, TRIM)
    floor(k, 6, TRIM, [(q, LAMP) for q in dashes((-570, 50), (570, 50), 15, 56, 5)])
    if k.near:
        floor(k, 30, TRIM, [(q, LAMP) for v in (38, 62) for q in dashes((-570, v), (570, v), 2.4, 34, 6)])


def bank(k, u0, u1, g, top):
    """One of its two flanks: bronze that falls from the lip of a floor to the slot, so that it is seen from the air; ribs down
    it, two broad lines of light all along it. g: -1 the south one, 1 the north one."""
    lip, foot, low = 50 + g * 30, 50 + g * 14, 62.0
    at = lambda u, t, e=0.0: (u, lerp(lip, foot, t) - g * e * 0.8, lerp(top, low, t) + e * 0.6)

    def sheet(x0, x1, t0, t1, e, mat, sink=0.6):
        p = [at(u, t, q) for q in (-sink, e) for u, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
        k.put(p, [((0, 1, 2, 3), mat, 0, None), ((4, 7, 6, 5), mat, 0, None)] + [((i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4), mat, 0, None) for i in range(4)])
        k.heaps[k.into][-1].f.pop(0)
    with loose(k):
        p = [(u, *q) for u in (u0, u1) for q in ((lip, top), (foot, low), (foot, low - 1.5), (lip + g * 7, low - 1.5), (lip + g * 7, top))]
        k.put(p, [((0, 1, 2, 3, 4), TRIM, 0, None), ((9, 8, 7, 6, 5), TRIM, 0, None)] + [((i, 5 + i, 5 + (i + 1) % 5, (i + 1) % 5), TRIM, 0, None) for i in range(5)])
        sheet(u0 + 1, u1 - 1, 0.80, 0.97, 0.35, LAMP)
        # (High up too: from far off, low over the floors, one looks no deeper.)
        sheet(u0 + 1, u1 - 1, 0.13, 0.31, 0.35, LAMP)
        if k.far:
            return
        n = max(1, round((u1 - u0) / k.by(13.5, 54, 1)))
        for i in range(n + 1):
            u = lerp(u0 + 1, u1 - 1, i / n)
            sheet(u - 0.8, u + 0.8, 0.0, 1.0, k.by(1.7, 1.2, 1), TRIM)
            if i < n and k.near:
                # A finer blade before the light: by day bronze, by night a grate of gold.
                u += (u1 - u0) / n / 2
                sheet(u - 0.5, u + 0.5, 0.08, 0.36, 1.2, TRIM)
        if k.near:
            sheet(u0 + 1, u1 - 1, 0.74, 0.78, 0.9, TRIM)
            sheet(u0 + 1, u1 - 1, 0.36, 0.39, 0.9, TRIM)


def dress_cleft(k, r):
    """Its two banks; ribs down the walls of the slot, beams from wall to wall, far apart, mains."""
    for u0, u1, g, top in ((-624, 322, -1, 82.2), (350, 508, -1, 91.0), (526, 606, -1, 66.5), (-440, 576, 1, 92.2), (-566, -462, 1, 66.5)):
        bank(k, u0, u1, g, top)
    if k.far:
        return
    with loose(k):
        n = k.by(84, 26, 1)
        for i in range(n):
            u = lerp(-566, 566, (i + 0.5) / n)
            for g in (-1, 1):
                y = lambda d: 50 + g * d
                if k.near:
                    bx(k, u - 0.8, u + 0.8, y(14.5), y(12.4), 29, 61.5, TRIM)
                    if i % 2:
                        bx(k, u - 0.6, u + 0.6, y(10.5), y(8.8), 5, 31.2, TRIM)
        for i in range(k.by(9, 6, 0)):
            u = lerp(-540, 540, (i + 0.5) / k.by(9, 6, 1))
            k.box(u - 2.0, u + 2.0, 32, 68, 61, 65, STONE, DECK)
            k.box(u - 1.2, u + 1.2, 35.4, 64.6, 40, 43, TRIM, DECK)
        if k.near:
            for v, z, t in ((41.4, 31.2, 0.9), (58.8, 31.0, 0.8)):
                k.pipe([(-570, v, z), (570, v, z)], t, 6, SHELL)


# ---- The terminal ----

def crest(u):
    """How high the ridge of the terminal goes: up to the tower, then down again."""
    way = [(-330, 14), (-210, 24), (-60, 34), (60, 44), (180, 37), (290, 24), (380, 14)]
    for (a, x), (b, y) in zip(way, way[1:]):
        if u <= b:
            return lerp(x, y, max(0.0, (u - a) / (b - a)))
    return way[-1][1]


def section(u, z):
    """The ridge cut across: steep over the cleft, long toward the city."""
    h = crest(u)
    return [(84.5, z), (85.5, z + 0.50 * h), (89.5, z + 0.86 * h), (96, z + h), (110, z + 0.90 * h), (126, z + 0.60 * h), (137, z + 0.26 * h), (142, z)]


def ridge(k, z, u0, u1):
    """The great hall: glass and plates between ribs of bronze; one rib in three goes on over the cleft."""
    n = k.by(20, 9, 5)
    us = [lerp(u0, u1, i / n) for i in range(n + 1)]
    m = len(section(0, z))
    v = [(u, *q) for u in us for q in section(u, z)]
    f, mats = [], [BANDS, BANDS, SHELL, BANDS, SHELL, SHELL, BANDS]
    for i in range(n):
        run = 0.0
        for j in range(m - 1):
            a, b, c, d = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1
            t = run + math.dist(v[a][1:], v[d][1:])
            tall = mats[j] == BANDS and j != 3
            p, q = [(v[x][0], v[x][2] if tall else y) for x, y in ((a, run), (b, run), (c, t))], [(v[x][0], v[x][2] if tall else y) for x, y in ((a, run), (c, t), (d, t))]
            f += [((a, b, c), mats[j], 1, p), ((a, c, d), mats[j], 1, q)]
            run = t
    f += [(tuple(range(m)), BANDS, 0, None), (tuple(reversed(range(n * m, n * m + m))), BANDS, 0, None)]
    with loose(k):
        k.put(v, f)
        if k.far:
            # (From afar its great ribs alone.)
            for i in range(11):
                u = lerp(u0 + 10, u1 - 10, i / 10)
                h = crest(u)
                if not 70 < u < 160:
                    k.beam([(u, 112, z + h * 0.92 + 1), (u, 88, z + h + 2), (u, 42, z + h * 0.62), (u, 8, 88)], 3.6, 4.0, TRIM, (1, 0, 0))
            return
        r = k.by(round((u1 - u0) / 9.0), 24, 0)
        for i in range(r + 1):
            u = lerp(u0 + 0.8, u1 - 0.8, i / r)
            q, h = section(u, z), crest(u)
            path = [(u, a + e, b + g) for (a, b), (e, g) in zip(q, ((-1.0, -9), (-1.0, 0), (-0.8, 0.6), (0, 1.0), (0.4, 0.9), (0.9, 0.6), (1.0, 0.2), (1.1, 0)))]
            if i % 3 == 1:
                # (These come down past the halls, to the floor.)
                path[-1:] = [(u, 146, z + 1), (u, 176, 109)]
            if not k.near:
                path = [path[j] for j in (0, 1, 3, 5, -1)]
            k.beam(path, k.by(1.2, 2.2, 1), k.by(2.2, 2.6, 1), TRIM, (1, 0, 0))
            if (i % 3 == 1 or not k.near and i % 2) and not 62 < u < 168:
                # Over the cleft, down on the other floor.
                g = [(96, z + h + 0.8), (85, z + h + 2.4 + h * 0.10), (64, z + h * 0.99), (41, z + h * 0.64 - 1), (21, 92 + h * 0.24), (8, 87)]
                k.beam([(u, a, b) for a, b in (g if k.near else g[::2] + g[-1:])], k.by(2.2, 2.8, 1), [2.2, 3.2, 3.4, 3.2, 3.0, 3.6] if k.near else 3.2, TRIM, (1, 0, 0))
                if k.near:
                    k.loft([(rect(u - 3, u + 3, 0.5, 14.5), 87.7), (rect(u - 3, u + 3, 0.5, 14.5), 89.4), (rect(u - 1.9, u + 1.9, 4, 12), 92.4)], STONE, STONE, STONE)
                    spark(k, u, 2, 89.3, 1.0, 0.8)


def halls(k, r):
    """What the ridge stands on: two long slabs slid over one another, glass between piers toward the city, canopies."""
    for o, z0, z1, m in ((rect(-352, 372, 82.6, 186), 98, 107.5, 80), (rect(-296, 330, 82.2, 160), 107.5, 115.2, 60)):
        u0, u1, v1 = o[0][0], o[1][0], o[2][1]
        o = octo((u0 + u1) / 2, (o[0][1] + v1) / 2, u1 - u0, v1 - o[0][1], 16)
        with loose(k):
            if k.far:
                k.prism(o, z0 - 0.3, z1, STONE, STONE, TRIM)
                continue
            k.prism(grown(o, -3.2), z0 - 0.3, z1 - 3, BANDS, TRIM, TRIM)
            k.prism(o, z1 - 3.4, z1, STONE, STONE, TRIM)
            if k.near:
                for i in range(m):
                    u = lerp(u0 + 18, u1 - 18, (i + 0.5) / m)
                    bx(k, u - 0.6, u + 0.6, v1 - 3.6, v1 - 0.8, z0 - 0.3, z1 - 3.2, TRIM if i % 4 else STONE)
                bx(k, u0 + 18, u1 - 18, v1 - 0.1, v1 + 0.35, z1 - 1.2, z1 - 0.6, LAMP)
    if not k.near:
        return
    with loose(k):
        # Its gates: canopies of bronze on blades of stone, a floor of light under each.
        for u in (-250, -120, 10, 236):
            k.bar((u, 183, 105.4), (u, 206, 107.6), 34, 0.9, TRIM, TRIM)
            for e in (-15, -5, 5, 15):
                k.loft([(rect(u + e - 0.6, u + e + 0.6, 196, 201), 97.7), (rect(u + e - 0.4, u + e + 0.4, 200, 203), 107)], STONE, TRIM, TRIM)
                k.bar((u + e, 183, 106.4), (u + e, 206, 108.6), 0.7, 0.9, TRIM)
            bx(k, u - 15, u + 15, 184, 185, 103.4, 104.2, LAMP)
        # (roofs): lights of glass, plant.
        for i in range(26):
            u = lerp(-330, 350, (i + 0.5) / 26)
            if i % 4 == 3:
                plant(k, u - 9, u + 7, 165, 178, 107.5, r.uniform(3, 6), r)
            elif i % 4 != 1 or r.random() < 0.6:
                bx(k, u - 9, u + 9, 166, 179, 107.2, 108.4, TRIM, BANDS)
                for e in (-5, 0, 5):
                    bx(k, u + e - 0.3, u + e + 0.3, 165.5, 179.5, 108.2, 109, TRIM)


def forecourt(k):
    """The square before the terminal: long still pools in their kerbs, blades of light in two rows, benches of stone."""
    if not k.near:
        return
    with loose(k):
        for q in pools():
            q = ccw(q)
            rim(k, grown(q, 1.6), q, 97.7, 98.8, STONE)
        for i in range(15):
            u = -396 + 26 * i
            if -262 < u < -196:
                continue
            for v in (213, 258):
                k.loft([(rect(u - 0.5, u + 0.5, v - 1.6, v + 1.6), 97.7), (rect(u - 0.2, u + 0.2, v - 0.9, v + 0.2), 108)], TRIM, TRIM, TRIM)
                bx(k, u + 0.3, u + 0.75, v - 0.5, v + 0.5, 100, 105.5, LAMP)
        for i in range(12):
            u = -180 + 48 * i
            if u < 400:
                bx(k, u - 7, u + 7, 206, 207.4, 97.8, 98.6, STONE)


def pools():
    return [[(-392, 222), (-268, 222), (-268, 250), (-366, 250), (-392, 226)], [(-186, 222), (-44, 222), (-44, 236), (-58, 250), (-186, 250)], [(60, 194), (190, 194), (190, 203), (60, 203)]]


# ---- The tower ----

def blades(c, f, up, wide=0.0):
    """The two blades, height by height: (z, u0, u1, v of the inner face, v of the outer one), at a place, for a scale of the
    plan and so many metres higher. wide: how much further apart their feet stand."""
    a = [(80, -62, 42, -23, -56), (98, -48, 34, -22.4, -49), (126, -34, 26, -20.4, -40), (190, -23, 17, -14, -25), (221, -18.6, 12.8, -11, -19.6), (227, -12.5, 6, -10.7, -19), (241, -11.5, 5, -10, -17.6), (249, -10.4, 3.6, -8.2, -11.4), (298.5, -8, -1, -2.6, -5)]
    b = [(90, -36, 72, 23, 62), (106, -22, 62, 22.4, 52), (134, -10, 52, 20.6, 41), (194, -3, 39, 14, 26), (221, 0.4, 32, 10.4, 20), (227, 7.5, 25.5, 10.1, 19.4), (241, 8.4, 24.4, 9.4, 18), (249, 9.6, 21, 7.8, 11.6), (264, 12, 18, 5.6, 7.6)]
    e = lambda z: wide * max(0.0, 1 - max(0, z - 98) / 128)
    return [[(z + up, c[0] + 0.86 * x * f, c[0] + 0.86 * y * f, c[1] + p * f + e(z) * g, c[1] + q * f + e(z) * g) for z, x, y, p, q in o] for o, g in ((a, -1), (b, 1))]


def blade(k, rings, mat, inner):
    """A blade of the tower, drawn to an edge before and behind."""
    def out(u0, u1, a, b):
        m, e = lerp(a, b, 0.35), (u1 - u0) * 0.20
        return [(u0, m), (u0 + e, a), (u1 - e, a), (u1, m), (u1 - e * 1.4, b), (u0 + e * 1.4, b)]
    turn_ = rings[0][3] < rings[0][4]
    if k.far:
        rings = [rings[i] for i in (0, 2, 4, 6, 8)]
    o = [(out(*q) if turn_ else out(*q)[::-1], z) for z, *q in rings]
    k.loft([(o[0][0], o[0][1] - 0.5)] + o, [mat] * len(o), TRIM, TRIM, (0,), None, {1 if turn_ else 3: inner})


def on_blade(rings, z, f, out=0.0, inner=False):
    """A point of the outer face of a blade (or the inner one): at a height, a share of its width, so far out."""
    p, q = next(((p, q) for p, q in zip(rings, rings[1:]) if p[0] <= z <= q[0]), (rings[-2], rings[-1]))
    t = min(max((z - p[0]) / (q[0] - p[0]), 0), 1)
    u0, u1, a, b = (lerp(x, y, t) for x, y in zip(p[1:], q[1:]))
    s, e = (1 if b > a else -1), (u1 - u0) * (0.20 if inner else 0.28)
    return (lerp(u0 + e, u1 - e, f), (a - s * out) if inner else (b + s * out), z)


def leaf(k, rings, z0, z1, f0, f1, t, mat, inner=False, sink=0.5):
    """A plate laid on a blade, as it leans."""
    p = [on_blade(rings, z, f, e, inner) for e in (-sink, t) for z, f in ((z0, f0), (z0, f1), (z1, f1), (z1, f0))]
    k.put(p, [((0, 1, 2, 3), mat, 0, None), ((4, 7, 6, 5), mat, 0, None)] + [((i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4), mat, 0, None) for i in range(4)])
    k.heaps[k.into][-1].f.pop(0)


def watch(k, c, w, d, z, h, f, r):
    """The head of every tower of the port: the room of the watch, panes all round that lean out under a thin roof, a line of
    light over them; on the roof dishes, a radar, masts."""
    o = lambda e, y: (octo(*c, w + e, d + e, 0.24 * d), y)
    if k.far:
        return k.loft([o(-1, z - 2), o(0, z + h)], BANDS, ROOF, TRIM)
    k.loft([o(-0.20 * d, z - 5 * f), o(-1.2, z - 0.8), o(0.4, z - 0.6), o(0.4, z + 0.8)], [TRIM, STONE, STONE], DECK, TRIM)
    # (All of it one band of light, but for a dark sill: LAMP so high would be a beacon.)
    lo, hi = o(-5.6 * f - 1.4, z + 0.7), o(-0.4, z + h - 1.3)
    sill = o(lerp(-5.6 * f - 1.4, -0.4, 0.16), lerp(lo[1], hi[1], 0.16))
    k.loft([lo, sill, hi], [TRIM, ENGINE], TRIM, TRIM)
    k.loft([o(0.6, z + h - 1.35), o(0.6, z + h - 0.2), o(-0.8, z + h)], [STONE, STONE], ROOF, TRIM)
    k.loft([o(-0.42 * d, z + h - 0.2), o(-0.42 * d, z + h + 2.2 * f)], PLATES, ROOF, TRIM)
    if not k.near:
        return
    # The frame of the panes, a rail before them.
    for i in range(8):
        a, b, p, q = lo[0][i], lo[0][(i + 1) % 8], hi[0][i], hi[0][(i + 1) % 8]
        n = max(1, round(math.dist(p, q) / (2.4 + 1.2 * f)))
        for j in range(n):
            t = j / n
            k.bar((lerp(a[0], b[0], t), lerp(a[1], b[1], t), lo[1]), (lerp(p[0], q[0], t), lerp(p[1], q[1], t), hi[1]), 0.4 if j else 0.8, 0.6, TRIM)
        with k.wall(o(0.4, 0)[0][i], o(0.4, 0)[0][(i + 1) % 8]):
            l = math.dist(p, q)
            bx(k, 0.1, l, z + 1.7, z + 1.85, -0.3, -0.16, TRIM)
            for j in range(n + 1):
                bx(k, l * j / n - 0.06, l * j / n + 0.06, z + 0.6, z + 1.8, -0.3, -0.16, TRIM)
    t = z + h
    for x, y, e, a in ((-0.36, -0.30, 2.6, 3.6), (-0.39, 0.22, 1.7, 2.4), (0.37, 0.28, 2.2, 0.9)):
        dish(k, c[0] + x * w, c[1] + y * d, t, e * (0.6 + 0.4 * f), a, 0.6)
    u, v = c[0] + 0.36 * w, c[1] - 0.24 * d
    k.loft([(square(u, v, 1.3), t - 0.2), (square(u, v, 0.7), t + 4.2)], TRIM, TRIM, TRIM)
    with k.at(u, v, 0, 0.6):
        k.box(-4.6 * f - 1, 4.6 * f + 1, -0.35, 0.35, t + 4.1, t + 5.5, MACHINE, TRIM)
        k.box(-4.2 * f - 1, 4.2 * f + 1, 0.3, 0.7, t + 4.3, t + 5.3, STONE)
    for x, y, e in ((-0.20, -0.36, 9), (0.18, 0.38, 12), (0.28, 0.36, 7), (-0.25, 0.38, 6)):
        u, v = c[0] + x * w, c[1] + y * d
        k.loft([(square(u, v, 0.5), t - 0.2), (square(u, v, 0.12), t + e)], TRIM, TRIM, TRIM)
    for i in range(7):
        u, v = c[0] + r.uniform(-0.3, 0.3) * w, c[1] + r.choice((-0.39, 0.39)) * d
        bx(k, u - 1.1, u + 1.1, v - 0.7, v + 0.7, t - 0.1, t + r.uniform(0.8, 1.9), (MACHINE, PLATES, TRIM)[i % 3], TRIM)


def tower(k, c, f, up, r, base, wide=0.0):
    """Two blades astride a cleft, one from each floor, slid past one another as the floors are; rooms of glass hang between
    them, each smaller than the one below, a line of light goes up through all, the watch stands round their necks."""
    two = blades(c, f, up, wide)
    with loose(k):
        for q in two:
            blade(k, q, STONE, TRIM)
        watch(k, (c[0] + 5.6 * f, c[1]), 50 * f, 34 * f, 225 + up, 9 + 5 * f, f, r)
        if k.far:
            return
        for z, u0, u1, h in ((144, -23, 37, 8), (168, -18, 31, 6), (192, -14.5, 26, 9)):
            # The rooms between them.
            d = on_blade(two[1], z + up, 0.5, 0, True)[1] - on_blade(two[0], z + up, 0.5, 0, True)[1] + 1.0
            o = lambda e: octo(c[0] + (u0 + u1) / 2 * f, c[1], (u1 - u0) * f + e, d, 5 * f)
            z += up
            k.prism(o(0), z, z + h, BANDS, ROOF, TRIM)
            if k.near:
                for y, t in ((z - 1.2, 1.4), (z + h - 0.2, 1.1)):
                    k.prism(o(2.2), y, y + t, STONE, ROOF, TRIM)
                bx(k, c[0] + u0 * f - 1.0, c[0] + u1 * f + 1.0, c[1] - 0.12 * d, c[1] + 0.12 * d, z + h, z + h + 2.4, MACHINE, TRIM)
        k.box(c[0] + 5 * f, c[0] + 5 * f + 1.2 + 1.8 * f, c[1] - 0.6 - 0.9 * f, c[1] + 0.6 + 0.9 * f, base, 118, LAMP)
        k.box(c[0] + 5 * f - 1.0, c[0] + 5 * f + 2.2 + 1.8 * f, c[1] - 1.2 - 1.4 * f, c[1] + 1.2 + 1.4 * f, 117.5, 224 + up, BANDS)
        if not k.near:
            return
        for n, q in enumerate(two):
            # Its two edges shod in bronze.
            for e in (1, 2):
                k.beam([(p[e], lerp(p[3], p[4], 0.35), p[0]) for p in q], 0.5 + 0.9 * f, 0.6 + 0.8 * f, TRIM, (0, 1, 0))
            # Plates slid over one another up its outer face, windows in the slot between them.
            z, i, top = q[0][0] + 7, 0, q[4][0] - 8
            while z < top:
                h = min(lerp(15, 9, (z - q[0][0]) / (top - q[0][0])), top + 3 - z)
                g = 0.05 * (1 if (i + n) % 2 else -1)
                leaf(k, q, z, z + h - 0.9, 0.0, 0.33 + g, 0.9 if i % 2 else 0.5, STONE)
                leaf(k, q, z + 2.2, z + h + 1.0, 0.67 + g, 1.0, 0.5 if i % 2 else 0.9, STONE if i % 5 != 3 else PLATES)
                leaf(k, q, z, z + h, 0.36 + g, 0.64 + g, 0.12, BANDS)
                for j in range(int(h / 3.7)):
                    y = z + 0.6 + 3.7 * j
                    leaf(k, q, y, y + 0.7, 0.34 + g, 0.66 + g, 0.7, TRIM)
                for j in range(int(h / 3.7)):
                    if r.random() < 0.55:
                        a = r.choice((0.05, 0.12, 0.72, 0.78))
                        leaf(k, q, z + 1.4 + 3.7 * j, z + 2.6 + 3.7 * j, a, a + 0.17, 1.0, BANDS)
                if i % 4 == 2:
                    leaf(k, q, z - 1.4, z + 0.4, -0.06, 1.06, 1.3, TRIM)
                z += h
                i += 1
            leaf(k, q, q[4][0] - 9, q[4][0] - 5.6, 0.0, 1.0, 0.55, HULL)
            # Within, ribs of bronze.
            for e in (0.1, 0.36, 0.64, 0.9):
                for p, t in zip(q[:4], q[1:5]):
                    leaf(k, q, p[0], t[0], e - 0.02, e + 0.02, 0.8, TRIM, True)
            for z in range(12):
                y = lerp(q[0][0] + 6, q[4][0] - 6, z / 11)
                leaf(k, q, y, y + 0.9, 0.04, 0.96, 0.5, TRIM, True)
        # Ties from one to the other.
        for i in range(9):
            z = lerp(112, 220, i / 8) + up
            e = r.uniform(0.2, 0.8)
            p, q = on_blade(two[0], z, e, 0, True), on_blade(two[1], z + 3, e * 0.7, 0, True)
            k.bar(p, q, 0.7 + 0.8 * f, 0.9 + 0.9 * f, TRIM)
        for q, h in ((two[0], 1.0), (two[1], 14)):
            u, v = (q[-1][1] + q[-1][2]) / 2, (q[-1][3] + q[-1][4]) / 2
            k.loft([(square(u, v, 1.0), q[-1][0] - 0.2), (square(u, v, 0.2), q[-1][0] + h)], TRIM, TRIM, TRIM)
            spark(k, u, v, q[-1][0] + h - 0.4, 0.9, 0.6)


# ---- The sides ----

def mouth(k, x, y, w, h, out=11.0, e=1.0):
    """In the frame of a wall: the mouth of a hangar in the side of the port, its ribbed door, its sill."""
    o = octo(x, y + h / 2, w, h, h * 0.24)
    rim(k, grown(o, 5.5 * e), o, -0.4, out, STONE)
    if not k.near:
        return k.box(x - w / 2, x + w / 2, y, y + h, -0.4, 0.8, TRIM)
    rim(k, grown(o, 2.0 * e), grown(o, -1.0 * e), out - 3, out + 0.8 * e, TRIM)
    k.plate(o, -0.4, 0.8, TRIM, PLATES)
    n = max(3, round(w / 6))
    for i in range(1, n):
        u = lerp(x - w / 2, x + w / 2, i / n)
        g = max(0.0, h * 0.24 - min(u - x + w / 2, x + w / 2 - u))
        bx(k, u - 0.6, u + 0.6, y + g, y + h - g, 0.6, 2.2, TRIM)
    for f in (0.33, 0.67):
        bx(k, x - w / 2, x + w / 2, y + h * f - 0.7, y + h * f + 0.7, 0.6, 1.7, TRIM)
    bx(k, x - w * 0.36, x + w * 0.36, y + h - 1.9, y + h - 1.1, out - 6 * e, out - 5 * e, LAMP)
    k.box(x - w * 0.42, x + w * 0.42, y - 5.0 * e, y - 1.2, -0.4, out + 7 * e, STONE, DECK)
    bx(k, x - w * 0.42, x + w * 0.42, y - 2.4 - e, y - 2.4, out + 6.8 * e, out + 7.3 * e, HULL)
    for g in (-1, 1):
        bx(k, x + g * w * 0.4 - 0.5, x + g * w * 0.4 + 0.5, y - 1.4, y - 0.4, out + 5 * e, out + 6.6 * e, LAMP)
        k.bar((x + g * w * 0.3, y - 4.6 * e, out + 5 * e), (x + g * w * 0.3, y - 16 * e, 0), 2.2 * e, 2.6 * e, TRIM)


def flank(k, a, b, seed, mouths):
    """A side of the port, from the abyss to the floor: calm walls of plates between sheaves of buttresses."""
    if k.far:
        return
    r, l = random.Random(seed), math.dist(a, b)
    with loose(k), k.wall(a, b):
        for x, y, w, h in mouths:
            mouth(k, x, y, w, h)
        free = lambda x, e: all(abs(x - m[0]) > m[2] / 2 + 6 + e for m in mouths)
        x = 6.0
        while x < l - 8:
            # A sheaf of ribs, then a stretch of wall.
            n = r.choice((2, 3, 3, 5)) if k.near else 1
            for i in range(n):
                u, w = x + 5.2 * i, 2.0 if i % 2 else 2.8
                if u < l - 3:
                    top = 61.5 if free(u, 2) else 3
                    k.box(u - w / 2, u + w / 2, -104, top, -0.4, 7.5 - (i % 2) * 2.5, STONE if i % 2 == 0 else TRIM)
            x += 5.2 * n + 1
            q = min(x + r.uniform(26, 52), l - 2)
            m = (x + q) / 2
            if q - x > 12:
                rows = [(-101, r.uniform(-84, -76)), (-70, -40), (-29, 4)] + ([(12, r.uniform(28, 38)), (42, 60)] if free(m, (q - x) / 2) else [])
                for y0, y1 in rows:
                    e, mat = r.uniform(1.2, 5.5), r.choice((PLATES, STONE, BANDS, BANDS, PIERS))
                    bx(k, x, q - 3, y0, y1, -0.4, e, mat, DECK)
                    if k.near and r.random() < 0.6:
                        # A box, a balcony or a bank of louvres on it.
                        w = r.uniform(0.25, 0.6) * (q - x)
                        c, y = r.uniform(x + w / 2, q - 3 - w / 2), lerp(y0, y1, r.uniform(0.2, 0.6))
                        bx(k, c - w / 2, c + w / 2, y, y + r.uniform(4, 8), e - 0.3, e + r.uniform(1.5, 5), r.choice((BANDS, MACHINE, PLATES)), ROOF)
                        for i in range(3):
                            bx(k, c - w / 2, c + w / 2, y - 1.2 - 1.6 * i, y - 0.5 - 1.6 * i, e - 0.3, e + 0.9, TRIM)
            x = q
        for y, h, out in ((5, 3.0, 9.5), (-36, 4.0, 12.5), (-74, 4.0, 10.0)):
            # Ledges, broken, a line of light under them.
            x = 0.0
            while x < l - 10:
                q = min(x + r.uniform(90, 260), l)
                k.box(x + 1, q - 1, y, y + h, -0.4, out, STONE, DECK)
                if k.near:
                    bx(k, x + 1, q - 1, y - 0.5, y + 0.1, out - 1.8, out - 1.2, LAMP)
                    bx(k, x + 1, q - 1, y + h, y + h + 1.1, out - 0.5, out - 0.3, TRIM)
                x = q + r.choice((0, 14))
        for y, t in ((-8, 1.5), (-12, 0.9), (-46, 1.9), (-51, 1.1), (-88, 1.8)) if k.near else ():
            x0, x1 = sorted((r.uniform(0, l), r.uniform(0, l)))
            if x1 - x0 < l * 0.35:
                x0, x1 = 4, l - 4
            k.pipe([(x0, y - 9, 8.8), (x0, y, 8.8), (x1, y, 8.8), (x1, y - 9, 8.8)], t, 6, r.choice((SHELL, TRIM, STONE)))


# ---- The tower that stands alone ----

def tour_port(k, p, s):
    """The control tower of the port, among its blocks: the two blades of the starport on a foot of their own, split by the same
    cleft from corner to corner; the door of a lift on one of its floors, a gate, stairs, a gangway to the quays."""
    r = random.Random(s)
    e = math.sqrt(2)
    box = lambda h, c: [(h * e - c * e / 2 * 1, -c * e / 2), (h * e - c * e / 2, c * e / 2), (c * e / 2, h * e - c * e / 2), (-c * e / 2, h * e - c * e / 2),
                        (c * e / 2 - h * e, c * e / 2), (c * e / 2 - h * e, -c * e / 2), (-c * e / 2, c * e / 2 - h * e), (c * e / 2, c * e / 2 - h * e)]
    foot = box(33.5, 9)
    c, f, up = (-2.4, 0.0), 0.60, -40.0
    with k.at(turn=PI / 4):
        a, b = clip(box(43.6, 12), (0, -8.5), (0, 1)), clip(box(43.6, 12), (0, 8.5), (0, -1))
        a = clip(a, (43, 0), (1, 0))
        b = clip(b, (-43, 0), (-1, 0))
        with k.heap("body"):
            if k.far:
                k.loft([(foot, -91), (foot, 47)], [PIERS], STONE, UNDER)
            else:
                k.loft([(foot, -91), (foot, 0), (foot, 34)], [UNDER, STONE if k.near else PIERS], MACHINE, UNDER)
        if not k.far:
            table(k, a, 46, STONE, 33, 4.0, 3.0)
            table(k, b, 51, STONE, 33, 4.0, 3.0)
            with k.heap("cut"):
                for v, z0, z1 in ((8.5, 22, 35), (5.5, 6, 23)):
                    k.box(-70, 70, -v, v, z0, z1, TRIM)
            floor(k, 6, TRIM, [(q, LAMP) for q in dashes((-60, 0), (60, 0), 5, 14, 3)])
        else:
            with loose(k):
                k.prism(a, 40, 46, STONE, STONE, TRIM)
                k.prism(b, 40, 51, STONE, STONE, TRIM)
        tower(k, c, f, up, random.Random(s + 5), 12)
        if k.far:
            return
        # Its floors: a band inside the edge, a point of colour, the door of a lift.
        for o, z, g in ((a, 46, -1), (b, 51, 1)):
            q = [(grown(o, -1.6), DECK), (grown(o, -3.0), STONE), (rect(-40, 40, *sorted((g * 9.5, g * 40))), DECK), (ccw([(-13, g * 40.5), (13, g * 40.5), (3, g * 55), (-3, g * 55)]), HULL)]
            if g < 0:
                q += [(t, STONE) for t in slant(-9, 9, -39.6, -37.6, 6, 1)]
            floor(k, z, STONE, q)
            with loose(k):
                edge(k, o, z, 9.0)
                if k.near:
                    for i in range(10):
                        x = lerp(-34, 34, i / 9)
                        spark(k, x, g * 10.6, z - 0.1, 0.6, 0.5)
        if k.near:
            door(k, 0, -46, 17, 10, 46, 2, True, s, False, 1.6)
        with loose(k):
            m = [q for q in foot]
            for i, (x, y) in enumerate(zip(m, m[1:] + m[:1])):
                l = math.dist(x, y)
                with k.wall(x, y):
                    if l < 20:
                        for u in (0.22, 0.5, 0.78) if k.near else (0.5,):
                            k.box(l * u - 0.7, l * u + 0.7, -90.5, 32, -0.4, 2.6, TRIM)
                        continue
                    if i != 3:
                        mouth(k, l * 0.5, 10, 24, 14, 4.2, 0.45)
                    for u in (0.03, 0.09, 0.15, 0.85, 0.91, 0.97) if k.near else (0.06, 0.94):
                        k.box(l * u - 0.8, l * u + 0.8, -90.5, 33, -0.4, 4.4 if u in (0.09, 0.91) else 6.6, TRIM if u in (0.09, 0.91) else STONE)
                    for y0, y1, t in ((-88, -52, 1.4), (-46, -6, 2.6), (30, 33, 3.0)):
                        bx(k, l * 0.19, l * 0.81, y0, y1, -0.4, t, r.choice((BANDS, PLATES)), DECK)
                    for y0, t in ((1.5, 7.6), (-51, 8.4), (-28, 6.0)):
                        k.box(0.3, l - 0.3, y0, y0 + 2.4, -0.4, t, STONE, DECK)
                        if k.near:
                            bx(k, 1, l - 1, y0 - 0.4, y0 + 0.1, t - 1.3, t - 0.9, LAMP)
                            bx(k, 0.6, l - 0.6, y0 + 2.4, y0 + 3.5, t - 0.4, t - 0.25, TRIM)
                    if k.near:
                        for u, t in ((0.23, 0.9), (0.27, 0.6), (0.76, 1.1)):
                            k.pipe([(l * u, -90, 5), (l * u, -4, 5), (l * u, -4, 0.5)], t, 6, r.choice((SHELL, STONE)))
                        for _ in range(16):
                            u, y0, w = r.uniform(0.24, 0.72) * l, r.choice((-84, -76, -68, -60, -42, -34, -20, -13)), r.uniform(3, 8)
                            bx(k, u - w / 2, u + w / 2, y0, y0 + r.uniform(2, 5), 1, r.uniform(3.2, 5.6), r.choice((BANDS, MACHINE, PLATES)), ROOF)
            if k.near:
                # The cleft: ribs, beams, mains.
                for i in range(30):
                    u = lerp(-42, 42, i / 29)
                    for g in (-1, 1):
                        bx(k, u - 0.4, u + 0.4, g * 8.8, g * 7.7, 21, 35, TRIM)
                        if i % 2:
                            bx(k, u - 0.3, u + 0.3, g * 5.8, g * 4.9, 5, 22.4, TRIM)
                for i in range(6):
                    u = lerp(-38, 38, i / 5)
                    k.box(u - 0.8, u + 0.8, -9, 9, (30, 38, 33)[i % 3], (31.6, 39.6, 34.6)[i % 3], TRIM, DECK)
                for v in (-6.9, 6.7):
                    k.pipe([(-46, v, 22.8), (46, v, 22.8)], 0.6, 6, SHELL)
                # The gate: a hall against the foot of a blade, its canopy, broad steps up to it.
                bx(k, -14, 16, 36.5, 40.5, 50.8, 57.4, BANDS, ROOF)
                bx(k, -15.5, 17.5, 35.5, 42.6, 57.0, 58.6, STONE, ROOF)
                for i in range(8):
                    x = lerp(-13, 15, i / 7)
                    bx(k, x - 0.35, x + 0.35, 40.3, 41.3, 50.8, 57.2, TRIM)
                bx(k, -12, 14, 42.0, 42.4, 56.6, 57.0, LAMP)
                for i in range(4):
                    bx(k, -10 + i, 12 - i, 41, 45.4 - 0.9 * i, 50.8, 51.35 + 0.35 * i, STONE, DECK)
                # Plant on both floors.
                for i, (u, v, w, d, z) in enumerate(((-31, -20, 9, 7, 46), (30, -15, 11, 8, 46), (-33, 16, 10, 8, 51), (34, 14, 8, 6, 51), (-22, -33, 7, 4, 46), (23, -33, 8, 4, 46))):
                    plant(k, u - w / 2, u + w / 2, v - d / 2, v + d / 2, z, r.uniform(3, 5.5), r)
                for u, v, z in ((-24, -31.5, 46), (24, -31.5, 46), (-26, 31, 51), (27, 31, 51), (0, 57, 51), (0, -57, 46)):
                    k.loft([(square(u, v, 0.5), z - 0.2), (square(u, v, 0.25), z + 7)], TRIM, TRIM, TRIM)
                    bx(k, u - 0.9, u + 0.9, v - 0.3, v + 0.3, z + 6.9, z + 7.3, LAMP)
        # The gangway to the quays, a bed of mains under it.
        gang(k, (-22, 26), (-28.6, 28.6), 51, 51, 5)
        with loose(k):
            for g in (-1.4, 0, 1.4) if k.near else ():
                k.pipe([(18 + g, -20 + g, 44), (29 + g, -29.2 + g, 44)], 0.55, 6, (SHELL, STONE)[int(g) % 2])


# ---- The whole ----

def plates(k):
    """The slabs: outline, height, matter of the floor, the slab slid under it."""
    return dict(
        a1=([(-626, 20), (-626, -34), (-566, -94), (-540, -94), (-402, -232), (-402, -258), (-150, -258), (-94, -202), (250, -202), (322, -130), (322, 20)], 88, STONE, (16, -13, 6.5)),
        a2=([(-138, -306), (-78, -246), (262, -246), (330, -314), (330, -330), (268, -392), (244, -392), (92, -544), (92, -568), (62, -598), (-62, -598), (-180, -480), (-180, -452), (-326, -306)], 78, TRIM, None),
        a3=([(350, 20), (350, -308), (354, -306), (508, -152), (508, 20)], 97, STONE, (12, -10, 7)),
        a4=([(526, 20), (526, -134), (624, -36), (624, 20)], 68, TRIM, None),
        b1=([(-440, 80), (582, 80), (438, 224), (46, 224), (-14, 284), (-376, 284), (-440, 220)], 98, STONE, (-14, 12, 7)),
        b2=([(74, 246), (414, 246), (330, 330), (330, 304), (302, 304), (142, 464), (142, 518), (74, 518)], 105, STONE, (-10, -9, 7)),
        b3=([(52, 312), (52, 608), (-52, 608), (-120, 540), (-120, 510), (-262, 368), (-290, 368), (-346, 312)], 84, ROOF, None),
        b4=([(-580, 80), (-462, 80), (-462, 198)], 68, TRIM, None),
    )


def paint(k, t):
    """What is drawn on the floors: aprons in broken lines, joints, ways, fields of colour, lights."""
    p = {n: [] for n in t}
    if k.near:
        for n, (o, z, top, _) in t.items():
            # Joints, then the line of light and the dark band inside the edge.
            u0, u1, v0, v1 = min(q[0] for q in o) - 7, max(q[0] for q in o) + 7, min(q[1] for q in o) - 7, max(q[1] for q in o) + 7
            dark = TRIM if top == STONE else STONE
            p[n] += [(rect(u, u + 0.9, v0, v1), dark) for u in [u0 + 30 + 60 * i for i in range(int((u1 - u0) / 60))]]
            p[n] += [(rect(u0, u1, v, v + 0.9), dark) for v in [v0 + 25 + 50 * i for i in range(int((v1 - v0) / 50))]]
    # The great floor: one apron to the two great doors, one to the three; a way of colour along the cleft.
    p["a1"] += bordered([(-506, -20), (-506, -116), (-452, -170), (-104, -170), (-76, -142), (-76, -20)], ROOF) + bordered([(-62, -20), (-62, -140), (-32, -170), (232, -170), (264, -138), (264, -20)], TRIM, STONE, 2.0)
    p["a1"] += [(rect(-398, -210, -252, -178), TRIM), ([(-640, 0), (-560, -12), (300, -12), (330, 0)], ROOF)]
    p["a1"] += [([(-600, -9.5), (302, -9.5), (302, -3.5), (-600, -3.5)], HULL)]
    p["a2"] += bordered([(-82, -270), (82, -270), (82, -470), (50, -502), (-50, -502), (-82, -470)], STONE) + bordered([(94, -262), (290, -262), (290, -322), (196, -416), (94, -416)], STONE)
    p["a2"] += bordered([(-94, -320), (-216, -320), (-216, -400), (-184, -432), (-94, -432)], STONE)
    p["a3"] += [([(340, -108), (520, -108), (520, -154), (360, -318), (340, -318)], HULL)] + [(rect(340, 520, -108 + a, -108 + b), HULL) for a, b in ((8, 17), (25, 30))]
    p["b1"] += bordered([(-420, 180), (-420, 212), (-368, 264), (-26, 264), (28, 210), (424, 210), (450, 184), (450, 180)], DECK, wide=2.5) + [(rect(-262, -196, 188, 284), STONE)] + [(q, WATER) for q in pools()]
    p["b2"] += bordered([(92, 252), (300, 252), (300, 376), (284, 392), (92, 392)], TRIM, STONE, 2.0)
    p["b3"] += [([(60, 476), (60, 620), (-60, 620), (-204, 476)], HULL)] + [(rect(-300, 60, 476 - b, 476 - a), HULL) for a, b in ((8, 17), (25, 30))]
    if k.near:
        p["a1"] += [(chevron(-520 - 26 * i, -34, 44, 9, 0), TRIM) for i in range(3)]
        p["a1"] += [(q, HULL) for q in (strip((-150, -190), (-100, -190), 3), strip((-150, -196), (-106, -196), 3))]
        p["a2"] += [(chevron(0, -522 - 18 * i, 40, 7, PI / 2), HULL) for i in range(3)]
        p["a2"] += [(strip((-172, -474 - g), (-58 - g * 0.4, -588 - g * 0.6), 4), STONE) for g in (0, 12)] + [(strip((96, -536), (238, -394), 4), STONE), (strip((110, -470), (182, -398), 9), HULL)]
        p["b2"] += [(chevron(300 - 18 * i, 268, 26, 6, 0), DECK) for i in range(0)] + [(strip((150, 440), (290, 300), 4), TRIM), (strip((150, 428), (290, 288), 1.5), TRIM)]
        p["b1"] += [(rect(-440, 470, 188, 189.2), TRIM), (rect(-440, 470, 191, 191.6), LAMP)]
        p["a2"] += [(q, LAMP) for q in dashes((0, -592), (0, -512), 3, 9, 7)]
        p["a3"] += [(q, LAMP) for q in dashes((430, -112), (430, -226), 3, 12, 8)]
        p["b3"] += [(q, LAMP) for q in dashes((0, 600), (0, 484), 3, 12, 8)]
        p["a1"] += [(q, LAMP) for v in (-98,) for q in dashes((-552, v + 40), (-510, v + 40), 2.4, 8, 6)]
        p["b2"] += [(q, LAMP) for q in dashes((404, 262), (312, 262), 2.4, 9, 7)]
    if not k.far:
        # Last, along every edge: a band of bronze and a line of light.
        for n, (o, z, top, _) in t.items():
            p[n] += band(ccw(o), -3.0, -5.6, TRIM if top != TRIM else STONE) + (band(ccw(o), -6.6, -8.0, LAMP) if k.near else [])
    return p


def spatioport(k, p, s):
    r = random.Random(s)
    base = ccw([(-45, -600), (45, -600), (615, -30), (615, 30), (45, 600), (-45, 600), (-615, 30), (-615, -30)])
    with k.at(turn=PI / 4):
        with k.heap("body"):
            k.loft([(base, -105), (base, 0), (base, 62)], [UNDER, PIERS], MACHINE, UNDER)
        t = plates(k)
        for o, z, top, slid in t.values():
            table(k, o, z, top, slid=slid)
        cut_cleft(k)
        dress_cleft(k, r)
        with loose(k):
            for o, z, top, _ in t.values():
                edge(k, o, z)
        # The doors: (slab, u, v, width, depth, leaves, along, great, the side its threshold is on).
        doors = [("a1", -385, -98, 160, 120, 6, True, True, (0, 1)), ("a1", -185, -98, 160, 120, 6, True, True, (0, 1)),
                 ("a1", -10, -98, 75, 100, 4, False, False, (0, 1)), ("a1", 96, -98, 75, 100, 4, False, False, (0, 1)), ("a1", 202, -98, 75, 100, 4, False, False, (0, 1)),
                 ("a1", -352, -215, 60, 45, 2, True, False, (1, 0)), ("a1", -254, -215, 60, 45, 2, True, False, (-1, 0)),
                 ("a2", 0, -376, 120, 160, 6, False, True, (0, -1)), ("a2", -150, -372, 75, 100, 4, False, False, (0, -1)),
                 ("a2", 142, -296, 60, 45, 2, True, False, (0, -1)), ("a2", 236, -296, 60, 45, 2, True, False, (0, -1)), ("a2", 142, -376, 60, 45, 2, True, False, (1, 0)),
                 ("a3", 430, -30, 100, 75, 4, True, False, (0, -1)),
                 ("b1", 428, 142, 75, 100, 4, False, False, (-1, 0)),
                 ("b2", 200, 316, 160, 104, 6, True, True, (0, 1)), ("b2", 112, 452, 45, 60, 2, False, False, (1, 0)),
                 ("b3", -186, 368, 100, 75, 4, True, False, (1, 0)), ("b3", -52, 368, 100, 75, 4, True, False, (1, 0))]
        q = paint(k, t)
        for i, (n, u, v, w, d, m, along, big, way) in enumerate(doors):
            if k.far:
                q[n] += [(octo(u, v, w + 10, d + 10, 19), TRIM), (octo(u, v, w, d, 16), PLATES)]
            elif k.near:
                e = 6.5 if big else 4.5
                q[n] += threshold(u, v, w, d, way, s + i) + (band(octo(u, v, w, d, 0.12 * min(w, d)), e + 1.4, e + 4.0, LAMP) if big else corners(octo(u, v, w, d, 0.12 * min(w, d)), e + 1.4, e + 3.0, LAMP))
            door(k, u, v, w, d, t[n][1], m, along, s + i, big)
        for n, (o, z, top, _) in t.items():
            floor(k, z, top, q[n])
        halls(k, r)
        forecourt(k)
        ridge(k, 114.8, -285, 318)
        tower(k, (120, 50), 1.0, 0.0, random.Random(s + 5), 30, 8.0)
        # Viaducts: the road to one street, the rails to the next.
        for a, b, w in (((-214, 184), (-345, 315), 26), ((318, 176), (398, 256), 14)):
            with loose(k):
                if not k.far:
                    k.bar((*a, 101.6), (*b, 101.6), w, 4.6, STONE, DECK)
        # The trenches.
        trench(k, (-385, -280), (-134, -280), 24, 62, s + 41, 10)
        trench(k, (-134, -280), (-76, -222), 22, 62, s + 42, 10, mains=4)
        trench(k, (-76, -222), (258, -222), 22, 62, s + 43, 10)
        trench(k, (258, -222), (340, -304), 24, 62, s + 44, 10, mains=4)
        trench(k, (336, 16), (336, -290), 22, 62, s + 45, 16)
        trench(k, (62, 240), (62, 520), 20, 62, s + 46, 14)
        trench(k, (50, 235), (420, 235), 18, 62, s + 47, 18)
        trench(k, (-350, 298), (-10, 298), 22, 62, s + 48, 12)
        for a, b, x, y in (((-420, 10), (-420, 92), 88, 98), ((-120, 10), (-120, 86), 88, 98), ((228, 10), (228, 86), 88, 98), ((-300, -255), (-300, -310), 88, 78), ((40, -199), (40, -250), 88, 78), ((318, -40), (354, -40), 88, 97),
                           ((-120, 280), (-120, 316), 98, 84), ((250, 220), (250, 250), 98, 105), ((78, 400), (48, 400), 105, 84), ((504, -8), (530, -8), 97, 68.6), ((440, 12), (440, 84), 97, 98)):
            gang(k, a, b, x, y, 6)
        for i, (u, v, w, d, z, h) in enumerate(((-285, -98, 14, 96, 88, 8), (-78, -98, 9, 110, 88, 7), (43, -98, 10, 78, 88, 7), (149, -98, 10, 78, 88, 7), (290, -90, 18, 90, 88, 11), (-303, -215, 14, 40, 88, 8), (-540, -30, 60, 24, 88, 12), (-140, -205, 50, 14, 88, 8),
                                                (92, -340, 12, 90, 78, 8), (-104, -330, 16, 60, 78, 8), (236, -345, 50, 16, 78, 8), (-88, -532, 44, 16, 78, 9), (374, 0, 26, 26, 97, 9), (494, -40, 18, 80, 97, 10),
                                                (364, 146, 14, 80, 98, 9), (500, 102, 60, 18, 98, 9), (-400, 150, 40, 60, 98, 10), (350, 284, 40, 24, 105, 11), (163, 410, 26, 16, 105, 8), (-119, 368, 12, 60, 84, 8), (26, 360, 22, 60, 84, 10), (-258, 331, 24, 18, 84, 8))):
            island(k, u, v, w, d, z, h, s + 60 + i)
        c = base
        flank(k, (45, -600), (615, -30), s + 81, [(160, 14, 70, 34), (330, 10, 96, 40), (520, 14, 70, 34)])
        flank(k, (-615, -30), (-45, -600), s + 82, [(210, 10, 96, 40), (420, 14, 70, 34), (560, 14, 70, 34), (690, 14, 60, 30)])
        flank(k, (45, 600), (-45, 600), s + 83, [])
        flank(k, (-615, 30), (-615, -30), s + 87, [])
        flank(k, (615, -30), (615, 30), s + 88, [])
        flank(k, (-45, -600), (45, -600), s + 84, [])
        flank(k, (615, 30), (45, 600), s + 85, [(180, 14, 70, 34), (300, 14, 70, 34), (560, 10, 96, 40)])
        flank(k, (-45, 600), (-615, 30), s + 86, [(150, 14, 70, 34), (380, 10, 96, 40), (640, 14, 70, 34)])
        if k.near:
            for u, v, z, h in ((-600, 12, 88, 34), (-90, -188, 88, 30), (310, 12, 88, 34), (-70, -580, 78, 30), (70, -580, 78, 30), (320, -330, 78, 26), (500, 12, 97, 30), (560, 90, 98, 34), (-430, 90, 98, 34), (400, 256, 105, 26), (90, 506, 105, 34), (-46, 590, 84, 40), (46, 590, 84, 40)):
                mast_(k, u, v, z, h)
            fence(k, (-500, -176), (-470, -176), 88)
            fence(k, (-100, -182), (240, -182), 88)
            fence(k, (-70, -508), (70, -508), 78)
            fence(k, (92, 398), (148, 398), 105)
            posts(k, (-590, -16), (290, -16), 88, 40)
            posts(k, (-420, 206), (-30, 206), 98, 30)
            posts(k, (-190, -444), (-100, -444), 78)
            posts(k, (300, -262), (300, -330), 78)
            posts(k, (60, 440), (-90, 440), 84, 30)
            for q in ((-216, -205, 88, 3, 5, True), (-420, -196, 88, 2, 7, True), (180, -390, 78, 5, 4, True), (208, -376, 78, 3, 6, False), (-236, -350, 78, 2, 8, True), (456, -86, 97, 5, 4, True), (100, 406, 105, 4, 2, True), (-196, 414, 84, 5, 3, True), (-14, 425, 84, 4, 5, False), (470, 118, 98, 4, 4, False)):
                freight(k, *q[:5], s + int(q[0]) % 97, q[5])
