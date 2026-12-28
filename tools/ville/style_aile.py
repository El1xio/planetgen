"""Aile: a city of shells that turn round light. Each block is a pale flower of two or three great petals wound
round a well; each petal rises to a lip and shows, under it, a crescent of glass. Towers are pairs of petals twisted
round a hollow full of light, held by a white net of ribs that grows out of the ground. Nothing has a corner; blocks
narrow downward like hulls, so the streets are seams of sky. At night the edges of the shells are drawn in
one long line of light and the hollows glow."""
import math
import random
from mathutils import Matrix, Vector
from kit import BANDS, DECK, LAMP, PI, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, lerp, oval
import etalage as V
from etalage import ACCENT, DEEP, FROST, GLASS, GLOW, LEAF, RIB, SKIN, SOIL, windows

TABLE = dict(numero=4, mur=SHELL, fonds=(BANDS, BANDS), caissons=(SHELL, BANDS, SHELL), metal=TRIM, panneaux=("slots",), pilier=(1.0, 1.0),
             nervures=0, cannelure=(0.5, 0.1), crete=0.0, biseau=0.0, toits=(0.5, 0.5, 0.5, 0.9, 0.9, 0.9, 1.0), lampes=1.0)
PITCH = 128.0


def smooth(x, a=0.0, b=1.0):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def curve(marks, z):
    """A smooth value through (height, value) marks."""
    if z <= marks[0][0]:
        return marks[0][1]
    for (z0, a), (z1, b) in zip(marks, marks[1:]):
        if z <= z1:
            return lerp(a, b, smooth(z, z0, z1))
    return marks[-1][1]


def ribbon(k, pts, outs, w, h, mat, closed=False):
    """A rounded band along points, h thick along `outs` (each way out), w across: a rib or a line of light."""
    n = len(pts)
    pts, outs = [Vector(p) for p in pts], [Vector(o).normalized() for o in outs]
    v, f = [], []
    sect = ((-0.5, -0.5), (-0.5, 0.2), (-0.28, 0.5), (0.28, 0.5), (0.5, 0.2), (0.5, -0.5))
    m = len(sect)
    along = [0.0]
    for a, b in zip(pts, pts[1:]):
        along.append(along[-1] + (b - a).length)
    for i in range(n):
        a = pts[i - 1] if i or closed else pts[0]
        b = pts[(i + 1) % n] if i < n - 1 or closed else pts[-1]
        t = (b - a).normalized()
        s = t.cross(outs[i]).normalized()
        ww, hh = (w(i / (n - 1)) if callable(w) else w), (h(i / (n - 1)) if callable(h) else h)
        v += [tuple(pts[i] + s * (x * ww) + outs[i] * (y * hh)) for x, y in sect]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        l0, l1 = along[i], along[i + 1] if i + 1 < n else along[i] + 1
        for q in range(m):
            r = (q + 1) % m
            f.append(((i * m + q, i * m + r, j * m + r, j * m + q), mat, 1, [(q * 0.4, l0), (q * 0.4 + 0.4, l0), (q * 0.4 + 0.4, l1), (q * 0.4, l1)]))
    if not closed:
        f.append((tuple(reversed(range(m))), mat, 0, None))
        f.append((tuple(range((n - 1) * m, n * m)), mat, 0, None))
    k.put(v, f)


# ---- Blocks ----

HALF = 57.0


def edge(a, half=HALF, power=5.0):
    """The rim of a block: a square with great round corners."""
    c, s = abs(math.cos(a)), abs(math.sin(a))
    return half / (c ** power + s ** power) ** (1 / power)


def hull(k, s, half=HALF, top=56.0):
    """What a block stands on: a hull narrowing downward, floors of glass between pale lines, down to the abyss."""
    r = random.Random(s)
    marks = [(top, 1.0), (top - 5, 1.015), (top - 22, 0.95), (top - 60, 0.80), (top - 130, 0.69), (top - 420, 0.62), (DEEP, 0.60)]
    rib = 0.0
    zs, z = [top], top
    while z > DEEP:
        z -= 3.0 if z > top - 40 else 7.0 if z > -90 else 26 if z > -500 else 240
        zs.append(max(z, DEEP))

    def f(u, v, more=0.0):
        z = zs[round(v * (len(zs) - 1))]
        a = -u * TAU
        q = curve(marks[::-1], z) * edge(a, half) + more + 1.6 * math.sin(3 * a + z * 0.02 + s) * smooth(top - z, 5, 60)
        return (q * math.cos(a), q * math.sin(a), z)
    k.skin(f, 96, len(zs) - 1, lambda i, j: GLASS if zs[j] > -70 else UNDER, close=True, uv=lambda u, v: (u * TAU * half, zs[round(v * (len(zs) - 1))]))
    # Pale lips at each few floors, closer near the top, breaking into balconies.
    z, i = top - 7.0, 0
    while z > -900:
        out = 2.6 if i % 3 == 0 else 1.5
        th = 1.7 if i % 3 == 0 else 0.9
        ph = r.uniform(0, TAU)

        def lip(t, z=z, out=out, ph=ph):
            a = t * TAU
            q = curve(marks[::-1], z) * edge(a, half)
            w = out * (0.55 + 0.75 * max(0.0, math.sin(a * 2 + ph)) ** 2)
            return q, w
        n = 96
        v, fc = [], []
        for j in range(n):
            q, w = lip(j / n)
            a = TAU * j / n
            for rr, zz in ((q - 3.5, z - th * 0.5), (q + w * 0.55, z - th * 0.5), (q + w, z), (q + w * 0.8, z + th * 0.5), (q - 3.5, z + th * 0.5)):
                v.append((rr * math.cos(a), rr * math.sin(a), zz))
        for j in range(n):
            j1 = (j + 1) % n
            for p in range(5):
                p1 = (p + 1) % 5
                m = SKIN
                if p == 0 and i % 3 == 0:
                    m = GLOW if z > -400 else SKIN
                fc.append(((j * 5 + p, j1 * 5 + p, j1 * 5 + p1, j * 5 + p1), m, 1, [(j * 3.7, p), (j * 3.7 + 3.7, p), (j * 3.7 + 3.7, p + 1), (j * 3.7, p + 1)]))
        k.put(v, fc)
        z -= (4.2 if z > top - 34 else 8.4 if z > -60 else 21 if z > -260 else 60)
        i += 1


def well(k, c, rx, ry, top, s, turn=0.0, floors=26, deep=None):
    """A twisted well: thin floors one under the other, each turned a little on the last; gardens on some."""
    r = random.Random(s)
    n = 60
    for j in range(floors):
        z = top - 1.0 - 4.4 * j
        a0 = turn + 0.075 * j
        sh = 1.0 - 0.012 * j
        w = 3.4 + 2.2 * math.sin(j * 0.7 + s)

        def f(q, grow=0.0, z=z, a0=a0, sh=sh):
            t = TAU * q / n
            x, y = (rx * sh + grow) * math.cos(t), (ry * sh + grow) * math.sin(t)
            ca, sa = math.cos(a0), math.sin(a0)
            return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)
        v, fc = [], []
        for q in range(n):
            i, o, b = f(q, 0.0), f(q, 13.0), f(q, w + 1.0)
            v += [(*i, z), (*i, z - 0.9), (*o, z - 0.9), (*o, z), (*b, z), (*b, z - 0.9)]
        for q in range(n):
            q1 = (q + 1) % n
            uv = [(q * 2.0, 0), (q * 2.0 + 2.0, 0), (q * 2.0 + 2.0, 1), (q * 2.0, 1)]
            fc.append(((q * 6, q * 6 + 1, q1 * 6 + 1, q1 * 6), GLOW if j % 2 == 0 else SKIN, 1, uv))
            fc.append(((q * 6 + 1, q * 6 + 2, q1 * 6 + 2, q1 * 6 + 1), SKIN, 0, None))
            fc.append(((q * 6 + 2, q * 6 + 3, q1 * 6 + 3, q1 * 6 + 2), SKIN, 0, None))
            fc.append(((q * 6 + 3, q * 6 + 4, q1 * 6 + 4, q1 * 6 + 3), DECK, 0, None))
            fc.append(((q * 6 + 4, q * 6, q1 * 6, q1 * 6 + 4), DECK, 0, None))
        k.put(v, fc)
        # The glass behind each balcony.
        k.skin(lambda u, vv, z=z, w=w, f=f: (*f(-u * n, w + 1.0), z - 4.4 + 3.6 * vv), n, 1, FROST, close=True, uv=lambda u, vv: (u * 130, 3.6 * vv))
        if j % 3 == 0 and j < 12:
            for q in range(0, n, 2):
                if math.sin(q * 0.35 + j) > 0.1:
                    p = f(q, 1.4)
                    k.bush(p[0], p[1], z, r.uniform(1.0, 2.0))


def petals(k, eye, marks, top, s, lean=0.9, half=HALF, mats=(SKIN,)):
    """The petals of a block round its eye (cx, cy, rx, ry, turn). marks: (where it begins, how far it goes, both
    in turns, how high its lip rises, where along the way out it is highest)."""
    cx, cy, rx, ry, turn = eye

    def inner(a):
        t = a - turn
        q = 1 / math.sqrt((math.cos(t) / rx) ** 2 + (math.sin(t) / ry) ** 2)
        return (cx + q * math.cos(a), cy + q * math.sin(a))

    def outer(a):
        # Where the ray from the eye meets the rim.
        lo, hi = 0.0, 200.0
        for _ in range(26):
            m = (lo + hi) / 2
            x, y = cx + m * math.cos(a), cy + m * math.sin(a)
            if math.hypot(x, y) < edge(math.atan2(y, x), half):
                lo = m
            else:
                hi = m
        return (cx + lo * math.cos(a), cy + lo * math.sin(a))
    nu, nv = 26, 40
    for q, (a0, da, high, peak) in enumerate(marks):
        def height(t, r, high=high, peak=peak):
            # t from the tucked edge (0) to the lip (1); r from the eye to the rim.
            up = r / peak if r < peak else (1 - r) / (1 - peak)
            bell = smooth(up) * 0.86 + 0.14 * smooth(up * 4)
            fall = smooth(r, 0.86, 1.0)
            return top + 1.2 + (high * bell * (t ** 1.7) + 2.6 * math.sin(PI * min(1, t * 1.02)) * (1 - fall)) * 1.0 - 2.0 * fall * (1 - 0.6 * t)

        def at(r, t, dz=0.0, a0=a0, da=da):
            a = TAU * (a0 + da * t) + lean * (r - 0.5) * (0.55 + 0.45 * t)
            i, o = inner(a), outer(a)
            e = r
            return Vector((lerp(i[0], o[0], e), lerp(i[1], o[1], e), height(t, r) + dz))
        over = 1.08  # the lip runs out over the next petal
        k.skin(lambda u, v: tuple(at(u, v * over)), nu, nv, mats[q % len(mats)], uv=lambda u, v: (u * 46 + 1000, (v - 1) * da * TAU * 36))
        # Its under side near the lip, then the glass set back below it.
        k.skin(lambda u, v: tuple(at(1 - u, lerp(over, 0.86, v), lerp(-0.9, -2.2, v))), nu, 4, SKIN)
        k.skin(lambda u, v: tuple(Vector((*at(1 - u, 0.925)[:2], lerp(top - 1.5, height(0.925, 1 - u) - 0.6, v)))), nu * 2, 8, FROST, uv=lambda u, v: ((1 - u) * 52, v * max(high, 4)))
        lipline = [at(r / 40, over, -0.35) for r in range(41)]
        outs = []
        for r in range(41):
            d = at(r / 40, over) - at(r / 40, over - 0.04)
            outs.append(Vector((d.x, d.y, d.z * 0.5)))
        ribbon(k, lipline, outs, 1.5, 1.3, SKIN)
        ribbon(k, [p + Vector((0, 0, -1.05)) + o.normalized() * 0.15 for p, o in zip(lipline, outs)], outs, 0.5, 0.7, GLOW)
        # Ribs behind the glass, leaning with the lip.
        for i in range(3, 25):
            r = i / 26
            foot, head = at(r, 0.93), at(r, 0.985, -1.5)
            foot.z = top - 1
            if head.z - top > 3.5:
                ribbon(k, [foot, lerp(foot, head, 0.5) + Vector((0, 0, 0.6)), head], [Vector((math.cos(TAU * a0), math.sin(TAU * a0), 0.1))] * 3, 0.45, 0.9, RIB)
    # A hem all round, and one round the eye.
    ring_ = [Vector((edge(TAU * i / 120, half) * math.cos(TAU * i / 120), edge(TAU * i / 120, half) * math.sin(TAU * i / 120), top - 0.6)) for i in range(120)]
    ribbon(k, ring_, [Vector((p.x, p.y, 0)) for p in ring_], 3.4, 2.4, SKIN, closed=True)
    ribbon(k, [p - Vector((0, 0, 2.2)) for p in ring_], [Vector((p.x, p.y, 0)) for p in ring_], 0.6, 1.6, GLOW, closed=True)
    eye_ = [Vector((*inner(TAU * i / 80), top + 0.6)) for i in range(80)]
    ribbon(k, eye_, [Vector((cx, cy, 0)) - Vector((p.x, p.y, 0)) for p in eye_], 2.6, 2.6, SKIN, closed=True)


def slip(k, a, b, z, rise=5.0, w=3.2, side=6.0):
    """A thin bridge that bends in plan and in height, a line of light under it."""
    a, b = Vector((*a, z)), Vector((*b, z))
    d = b - a
    n = Vector((-d.y, d.x, 0)).normalized()
    pts = [a + d * t + n * (side * math.sin(PI * t)) + Vector((0, 0, rise * math.sin(PI * t))) for t in (i / 24 for i in range(25))]
    ribbon(k, pts, [Vector((0, 0, 1))] * 25, w, 1.1, SKIN)
    ribbon(k, [p - Vector((0, 0, 0.7)) for p in pts], [Vector((0, 0, -1))] * 25, 0.6, 0.4, GLOW)
    ribbon(k, [p + Vector((0, 0, 1.6)) for p in pts], [Vector((0, 0, 1))] * 25, w * 0.75, 2.4, GLASS)


def pool(k, c, rx, ry, z, turn=0.0, mat=WATER):
    """A still pool, its lip."""
    n = 48
    o = [(c[0] + rx * math.cos(TAU * i / n) * math.cos(turn) - ry * math.sin(TAU * i / n) * math.sin(turn),
          c[1] + rx * math.cos(TAU * i / n) * math.sin(turn) + ry * math.sin(TAU * i / n) * math.cos(turn)) for i in range(n)]
    p = [Vector((*q, z + 0.35)) for q in o]
    ribbon(k, p, [Vector((c[0], c[1], 0)) * -1 + Vector((q.x, q.y, 0)) for q in p], 1.0, 1.4, SKIN, closed=True)
    k.loft([(o, z - 5.0), (o, z + 0.45)], SKIN, None, None, (1,))
    s = k.heaps[k.into][-1]
    s.f[-1] = (s.f[-1][0], mat, 0, None)


def isle(k, c, rx, ry, z, turn, s, tall=8.0, n=14):
    """A mound of earth with a rounded lip, bushes, trees."""
    r = random.Random(s)
    pool(k, c, rx, ry, z, turn, SOIL)
    for i in range(n * 3):
        a, q = r.uniform(0, TAU), math.sqrt(r.random()) * 0.92
        x, y = rx * q * math.cos(a), ry * q * math.sin(a)
        p = (c[0] + x * math.cos(turn) - y * math.sin(turn), c[1] + x * math.sin(turn) + y * math.cos(turn))
        if i < n:
            k.tree(*p, z + 0.3, r.uniform(0.6, 1.15) * tall)
        else:
            k.bush(*p, z + 0.4, r.uniform(1.0, 2.2))


def deck(k, z, eye, half=HALF):
    """The floor of a block round its eye."""
    cx, cy, rx, ry, turn = eye

    def f(u, v):
        a = u * TAU
        t = a - turn
        q = 1 / math.sqrt((math.cos(t) / rx) ** 2 + (math.sin(t) / ry) ** 2)
        i = (cx + q * math.cos(a), cy + q * math.sin(a))
        e = edge(a, half) - 0.5
        return (lerp(i[0], e * math.cos(a), v), lerp(i[1], e * math.sin(a), v), z)
    k.skin(lambda u, v: f(-u, v), 80, 3, DECK, close=True, uv=lambda u, v: f(-u, v)[:2], flag=0)


def bloc_iris(k, s=1):
    """Three petals wound round a twisted well."""
    hull(k, s)
    eye = (-6, 4, 25, 15.5, 0.6)
    deck(k, 56, eye)
    well(k, eye[:2], eye[2], eye[3], 56, s, eye[4])
    petals(k, eye, ((0.02, 0.36, 29, 0.64), (0.38, 0.30, 12, 0.60), (0.68, 0.34, 20, 0.62)), 56, s)
    slip(k, (-24, -5), (11, 13), 50, 3, 3.2, 3)
    slip(k, (-20, 14), (6, -4), 32, 2, 2.6, -3)
    isle(k, (-43, -7), 4.6, 9.5, 62.0, 0.1, s, 7, 9)
    pool(k, (9, -45), 8.5, 5.5, 63.0, 0.2, DECK)
    pool(k, (9, -45), 5.6, 3.4, 63.3, 0.2, GLOW)
    pool(k, (9, -45), 5.2, 3.0, 63.5, 0.2, DECK)


def bloc_vagues(k, s=2):
    """Long petals one behind the other, like waves coming in; glass under each crest, a garden in one trough."""
    hull(k, s)
    top = 56.0
    k.skin(lambda u, v: ((edge(u * TAU) - 0.5) * v * math.cos(u * TAU), (edge(u * TAU) - 0.5) * v * math.sin(u * TAU), top), 80, 3, DECK, close=True, flag=0, uv=lambda u, v: (v * 50 * math.cos(u * TAU), v * 50 * math.sin(u * TAU)))
    lines = (-57, -31, -6, 22, 57)
    highs = (13, 21, 28, 17)
    bend = lambda y, j: 9 * math.sin(y * 0.035 + 0.4 + j * 0.25) - 4 * math.cos(y * 0.05 + j)

    def x_at(j, y):
        x = lines[j] + (bend(y, j) if 0 < j < 4 else 0)
        e = 57.0
        lim = (max(0.0, e ** 5 - abs(y) ** 5)) ** 0.2
        return max(-lim, min(lim, x))
    for j in range(4):
        h, gap = highs[j], (5.5 if j == 1 else 1.5)

        def bell(v, j=j):
            c = 0.42 + 0.12 * math.sin(j * 2.1)
            return smooth(v / c if v < c else (1 - v) / (1 - c)) ** 0.8

        def at(t, v, dz=0.0, j=j, h=h, gap=gap):
            y = lerp(-56.6, 56.6, v)
            a, b = x_at(j, y) + (gap if j else 0), x_at(j + 1, y)
            z = top + 0.8 + h * bell(v) * (t if t < 1 else 1 + (t - 1) * 0.6) ** 2.1 + 2.0 * math.sin(PI * min(t, 1.0)) * math.sin(PI * v)
            return Vector((lerp(a, b, t) + 7.0 * bell(v) * max(0, t - 0.4) ** 2 * 1.5, y, z + dz))
        nv = 44
        k.skin(lambda u, v: tuple(at(u * 1.05, v)), 18, nv, ACCENT if j in (0, 2) else SKIN, uv=lambda u, v: (v * 46 + 1000, (u - 1) * 32))
        k.skin(lambda u, v: tuple(at(lerp(1.05, 0.8, u), v, lerp(-0.9, -2.4, u))), 4, nv, SKIN)
        k.skin(lambda u, v: tuple(Vector((*at(0.9, u)[:2], lerp(top - 0.5, at(0.9, u).z - 0.8, v)))), nv, 6, FROST, uv=lambda u, v: (u * 113, v * h * 0.8))
        lip = [at(1.05, i / 50, -0.35) for i in range(51)]
        outs = [Vector((1, 0, 0.35))] * 51
        ribbon(k, lip, outs, 1.5, 1.3, SKIN)
        ribbon(k, [p + Vector((0.1, 0, -1.05)) for p in lip], outs, 0.5, 0.7, GLOW)
        for i in range(4, 48):
            f, g = at(0.905, i / 52), at(1.0, i / 52, -1.4)
            f.z = top - 0.5
            if g.z - top > 4:
                ribbon(k, [f, lerp(f, g, 0.5) + Vector((-0.6, 0, 0)), g], [Vector((1, 0, 0))] * 3, 0.4, 0.8, RIB)
    isle(k, (-1.5, -36), 5, 13, top, 0.18, s + 1, 7, 8)
    pool(k, (1, 30), 4.5, 15, top, -0.25)
    ring_ = [Vector((edge(TAU * i / 120) * math.cos(TAU * i / 120), edge(TAU * i / 120) * math.sin(TAU * i / 120), top - 0.6)) for i in range(120)]
    ribbon(k, ring_, [Vector((p.x, p.y, 0)) for p in ring_], 3.4, 2.4, SKIN, closed=True)
    ribbon(k, [p - Vector((0, 0, 2.2)) for p in ring_], [Vector((p.x, p.y, 0)) for p in ring_], 0.6, 1.6, GLOW, closed=True)


def bloc_lagune(k, s=3):
    """Low: a pale deck of pools and isles, crossed by one ribbon that lifts off, turns over and lands."""
    hull(k, s)
    eye = (20, 18, 15, 10, -0.5)
    top = 56.0
    deck(k, top, eye)
    well(k, eye[:2], eye[2], eye[3], top, s, eye[4], 20)
    petals(k, eye, ((0.80, 0.22, 17, 0.5),), top, s, 0.5)
    pool(k, (-22, -20), 21, 9, top, 0.7)
    pool(k, (-34, 14), 10, 5.5, top, 1.3)
    isle(k, (-8, -39), 15, 6, top, 0.15, s + 1, 9, 16)
    isle(k, (-39, -8), 5, 12, top, 0.2, s + 2, 8, 10)
    isle(k, (-16, 36), 13, 7, top, -0.3, s + 3, 9, 16)
    isle(k, (36, -22), 8, 14, top, 0.4, s + 4, 9, 16)
    n = 80
    pts, outs = [], []
    for i in range(n + 1):
        t = i / n
        a = lerp(-0.6, 3.9, t)
        p = Vector((-6 + 44 * math.cos(a) * (0.75 + 0.25 * t), -2 + 38 * math.sin(a), top + 46 * math.sin(PI * t) ** 1.4))
        pts.append(p)
        w = PI * t
        outs.append(Vector((math.cos(a) * math.cos(w), math.sin(a) * math.cos(w), 0.25 + abs(math.sin(w)))))
    ribbon(k, pts, outs, lambda t: 9 - 4.5 * math.sin(PI * t), 1.6, SKIN)
    ribbon(k, [p + o.normalized() * 0.9 for p, o in zip(pts, outs)], outs, lambda t: 5.6 - 3 * math.sin(PI * t), 0.6, FROST)
    ribbon(k, [p - o.normalized() * 1.0 for p, o in zip(pts, outs)], [-o for o in outs], 0.6, 0.5, GLOW)


def bloc_calice(k, s=4):
    """Two tall petals face to face like a cup held open, a tower's beginning, gardens between them."""
    hull(k, s)
    eye = (0, 0, 13, 24, 0.35)
    top = 56.0
    deck(k, top, eye)
    well(k, eye[:2], eye[2], eye[3], top, s, eye[4], 24)
    petals(k, eye, ((0.06, 0.40, 40, 0.58), (0.56, 0.40, 15, 0.62)), top, s, 0.55, mats=(ACCENT, SKIN))
    slip(k, (-12, -10), (13, 6), 54, 4, 3.0, 4)
    slip(k, (-13, 12), (13, 16), 40, 2, 2.6, -4)
    isle(k, (-37, -39), 9, 5, top + 1, 0.8, s, 8, 9)
    isle(k, (38, 38), 9, 5, top + 1, 0.8, s, 8, 9)


def bloc_voile(k, s=5):
    """One single petal, wide and low, wound once round a small eye: the rest between the others."""
    hull(k, s)
    eye = (14, 10, 13, 9, 0.4)
    top = 56.0
    deck(k, top, eye)
    well(k, eye[:2], eye[2], eye[3], top, s, eye[4], 16)
    petals(k, eye, ((0.30, 0.92, 15, 0.66),), top, s, 0.6, mats=(ACCENT if s % 2 else SKIN,))


# ---- Towers ----

def stem(k, z0, z1, mid, wide, deep, turn, parts=((0.0, 1.0),), nu=56, step=6.0, ribs=9, sweep=0.55, cut=0.0, mat=GLASS, s=0, inner=True, foot=1.0):
    """A shaft of glass: an oval `wide` x `deep` at each height, its middle and its turn changing with it. parts:
    the stretches of its round that are built (two halves: a hollow between them, its faces of light). A net of ribs
    winds both ways over it, wide apart above, gathered below; pale rails close the edges. cut: how much its
    head is cut aslant."""
    nz = max(8, int((z1 - z0) / step))
    zs = [lerp(z0, z1, j / nz) for j in range(nz + 1)]

    def at(t, z, more=0.0):
        a = TAU * t
        # (The head sinks on one side: a sail, not a stump.)
        zz = z - cut * smooth(z, z1 - 3.2 * cut, z1) * (0.5 - 0.5 * math.cos(a)) if cut else z
        w, d, tr, (mx, my) = wide(z) + more, deep(z) + more, turn(z), mid(z)
        x, y = w * math.cos(a), d * math.sin(a)
        return Vector((mx + x * math.cos(tr) - y * math.sin(tr), my + x * math.sin(tr) + y * math.cos(tr), zz))

    def out(t, z):
        a, tr = TAU * t, turn(z)
        x, y = math.cos(a) * deep(z), math.sin(a) * wide(z)
        return Vector((x * math.cos(tr) - y * math.sin(tr), x * math.sin(tr) + y * math.cos(tr), 0.0))
    for t0, t1 in parts:
        whole = t1 - t0 > 0.999
        n = max(12, int(nu * (t1 - t0)))
        k.skin(lambda u, v: tuple(at(lerp(t0, t1, u), lerp(z0, z1, v))), n, nz, mat, close=whole, uv=lambda u, v: (lerp(t0, t1, u) * TAU * 30, lerp(z0, z1, v)))
        if not whole:
            # The face on the hollow, a little sunk.
            def face(u, v):
                z = lerp(z0, z1, v)
                a, b = at(t1, z), at(t0, z)
                m = Vector((*mid(z), 0)) - Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, 0))
                return tuple(a.lerp(b, u) - m * (0.35 * math.sin(PI * u)))
            k.skin(face, 10, nz, FROST, uv=lambda u, v: (u * 44, lerp(z0, z1, v)))
            # The head: a lit lid, a pale lip.
            arc = [at(lerp(t0, t1, q / n), z1) for q in range(n + 1)]
            k.skin(lambda u, v: tuple(arc[round(u * n)].lerp(Vector(face(1 - u, 1.0)), v) - Vector((0, 0, 0.8))), n, 3, FROST, uv=lambda u, v: (u * 40, v * 10))
            ribbon(k, [p + Vector((0, 0, 0.4)) for p in arc], [out(lerp(t0, t1, q / n), z1) for q in range(n + 1)], 2.0, 1.8, SKIN)
            for t in (t0, t1):
                p = [at(t, z, 0.3) for z in zs]
                o = [out(t, z) for z in zs]
                ribbon(k, p, o, lambda v: 3.0 - 1.4 * v, 2.6, SKIN)
                ribbon(k, [a + b.normalized() * 1.5 for a, b in zip(p, o)], o, 0.7, 0.4, GLOW)
        # The net.
        if ribs:
            for way in (1, -1):
                for i in range(-ribs, 2 * ribs):
                    p, o = [], []
                    for j in range(2 * nz + 1):
                        q = j / (2 * nz)
                        z = lerp(z0, z1, q)
                        t = lerp(t0, t1, i / ribs) + way * sweep * (q ** 0.75) * (t1 - t0)
                        if whole or t0 + 0.004 <= t <= t1 - 0.004:
                            p.append(at(t, z, 0.35))
                            o.append(out(t, z))
                        elif p:
                            break
                    if whole and not 0 <= i < ribs:
                        continue
                    if len(p) > 3:
                        ribbon(k, p, o, lambda v: lerp(2.2, 0.8, v), lambda v: lerp(1.9, 0.9, v), RIB)
        if whole:
            head = [at(q / 48, z1, 0.3) for q in range(48)]
            ribbon(k, head, [out(q / 48, z1) for q in range(48)], 2.2, 2.4, SKIN, closed=True)
            ribbon(k, [p - Vector((0, 0, 1.5)) for p in head], [out(q / 48, z1) for q in range(48)], 0.6, 2.7, GLOW, closed=True)
            c = at(0.25, z1).lerp(at(0.75, z1), 0.5)
            k.skin(lambda u, v: tuple(at(u, z1).lerp(Vector((c.x, c.y, (at(u, z1).z + c.z) / 2 - 3)), v)), 48, 4, FROST, close=True, uv=lambda u, v: (u * 90, v * 20))
    return at, out


def skirt(k, z0, z1, r0, r1, mat=SKIN, power=2.4, wobble=0.0):
    """Where a tower grows out of its block: a trumpet, with crescents of glass."""
    def f(u, v):
        a = u * TAU
        r = lerp(r0, r1, 1 - (1 - v) ** power)
        r *= 1 + wobble * math.sin(3 * a + 1) * (1 - v)
        e = edge(a)
        return (min(r, e) * math.cos(a), min(r, e) * math.sin(a), lerp(z0, z1, v ** power))
    k.skin(f, 72, 20, mat, close=True, uv=lambda u, v: (u * TAU * r1, v * (z1 - z0)))


def tour_ailes(k, s=1):
    """Two petals twisted round a hollow of light from the ground to the tips, one far above the other."""
    hull(k, s)
    eye = (0, 0, 24, 24, 0)
    deck(k, 56, eye)
    petals(k, (0, 0, 31, 31, 0), ((0.10, 0.36, 17, 0.42), (0.60, 0.36, 24, 0.42)), 56, s, 0.7)
    wide = lambda z: curve(((40, 30), (150, 23), (300, 25), (470, 22), (690, 11), (800, 3)), z)
    deep = lambda z: curve(((40, 36), (150, 27), (300, 31), (470, 29), (690, 14), (800, 3)), z)
    turn = lambda z: 0.3 + 2.5 * smooth(z, 40, 820)
    part = lambda z: curve(((40, 3), (150, 6), (330, 13), (520, 10), (800, 3)), z)
    for side, h, cut in ((1, 800, 40), (-1, 640, 34)):
        mid = lambda z, side=side: (part(z) * side * math.cos(turn(z)), part(z) * side * math.sin(turn(z)))
        q = (-0.25, 0.25) if side > 0 else (0.25, 0.75)
        stem(k, 44, h, mid, wide, deep, turn, (q,), nu=60, step=6.5, ribs=4, sweep=1.1, s=s)
    # Halls hung in the hollow, bridges.
    for i, z in enumerate((112, 176, 247, 318, 392, 470, 545)):
        w, d = part(z) + 3, deep(z) * 0.72
        a = turn(z)
        o = [(w * math.cos(TAU * j / 28) * math.cos(a) - d * math.sin(TAU * j / 28) * math.sin(a), w * math.cos(TAU * j / 28) * math.sin(a) + d * math.sin(TAU * j / 28) * math.cos(a)) for j in range(28)]
        b = [(x * 0.8, y * 0.8) for x, y in o]
        k.loft([(b, z - 4), (o, z - 1), (o, z + 0.6), (b, z + 1.2)], [SKIN, SKIN, SKIN], SKIN, SKIN, (1,))
        k.loft([(b, z + 0.8), (b, z + 7)], GLOW, SKIN, SKIN, (1,))
        k.loft([(o, z + 6.6), (b, z + 9)], SKIN, SKIN, SKIN, (1,))


def tour_chas(k, s=2):
    """A blade that opens like the eye of a needle: two stems part, hold a lens of air with halls hung in it, and
    close again."""
    hull(k, s)
    deck(k, 56, (0, 0, 20, 20, 0))
    petals(k, (0, 0, 30, 30, 0), ((0.0, 0.42, 20, 0.45), (0.5, 0.42, 15, 0.45)), 56, s, 0.7)
    open_ = lambda z: 11 + 27 * smooth(z, 150, 330) * (1 - smooth(z, 330, 520))
    turn = lambda z: -0.35 + 0.5 * smooth(z, 40, 660)
    size = lambda z: curve(((40, 21), (170, 15.5), (330, 11.5), (520, 14), (670, 6)), z)
    for side, h in ((1, 670), (-1, 596)):
        mid = lambda z, side=side: (open_(z) * side * math.cos(turn(z)), open_(z) * side * math.sin(turn(z)))
        stem(k, 44, h, mid, size, lambda z: size(z) * 1.18, turn, ((0.0, 1.0),), nu=48, step=6.5, ribs=6, sweep=0.7 * side, cut=30, s=s)
    for z in (238, 292, 340, 386, 436):
        a, w = turn(z), open_(z) - size(z) * 0.5
        d = Vector((math.cos(a), math.sin(a), 0))
        n = Vector((-d.y, d.x, 0))
        pts = [d * lerp(-w, w, i / 20) + n * (3.5 * math.sin(PI * i / 20) * (1 if z % 4 else -1)) + Vector((0, 0, z + 4 * math.sin(PI * i / 20))) for i in range(21)]
        ribbon(k, pts, [Vector((0, 0, 1))] * 21, 5.0, 1.6, SKIN)
        ribbon(k, [p + Vector((0, 0, 2.0)) for p in pts], [Vector((0, 0, 1))] * 21, 3.8, 3.2, GLASS)
        ribbon(k, [p - Vector((0, 0, 1.0)) for p in pts], [Vector((0, 0, -1))] * 21, 0.8, 0.5, GLOW)
    # The pearl in the eye.
    k.lathe([(0, 300), (7, 303), (11.5, 310), (13, 318), (11.5, 326), (7, 333), (0, 336)], 32, [SKIN, SKIN, FROST, FROST, SKIN, SKIN], (0, 0))


def tour_gerbe(k, s=3):
    """A sheaf: five stems from one foot, leaning apart as reeds do, their heads cut aslant."""
    hull(k, s)
    deck(k, 56, (0, 0, 20, 20, 0))
    petals(k, (0, 0, 33, 33, 0), ((0.2, 0.3, 14, 0.45), (0.53, 0.3, 18, 0.45), (0.87, 0.3, 14, 0.45)), 56, s, 0.6)
    for i, (a, h, r, w) in enumerate(((0.3, 560, 13, 13.5), (1.75, 430, 16, 12), (2.9, 500, 14, 12), (4.2, 330, 18, 11.5), (5.4, 390, 17, 11))):
        far = lambda z, r=r: r * 0.95 + 19 * smooth(z, 90, 620) ** 1.2 + 3 * math.sin(z * 0.006 + i)
        turn = lambda z, a=a: a + 0.5 * smooth(z, 40, 600)
        mid = lambda z, a=a, far=far: (far(z) * math.cos(a + z * 0.0011), far(z) * math.sin(a + z * 0.0011))
        size = lambda z, w=w, h=h: curve(((40, w * 1.35), (140, w * 0.92), (h * 0.7, w), (h, w * 0.66)), z)
        stem(k, 46, h, mid, size, lambda z, size=size: size(z) * 0.86, turn, ((0.0, 1.0),), nu=40, step=7, ribs=5, sweep=0.55 if i % 2 else -0.55, cut=26, s=s)


# ---- Matters ----

def flow(g, u, v, w, h):
    """Scales: diamonds in staggered rows; how far one is from the middle of its own (0 to 1), and its number."""
    y = v / h
    row = g.floor(y)
    x = u / w + g.fract(row * 0.5)
    d = g.abs(g.fract(x) - 0.5) * 2.0
    # Two sets of rows, half a step apart: a net of diamonds.
    a, b = u / w + v / h, u / w - v / h
    fa, fb = g.abs(g.fract(a) - 0.5) * 2.0, g.abs(g.fract(b) - 0.5) * 2.0
    return g.max(fa, fb), g.floor(a), g.floor(b), d


def matter(g, m, sky):
    if m in (SKIN, RIB):
        u, v = g.uv
        n = g.noise(g.at, 0.05, 3.0)
        c = g.mix(n, (0.60, 0.585, 0.555), (0.72, 0.71, 0.69))
        if m == SKIN:
            # Block by block: pearl, sand, rose grey, pale sea-green.
            q = g.own
            c = g.mix((q > 0.42) * (q < 0.62), c, g.mix(n, (0.56, 0.48, 0.385), (0.67, 0.585, 0.48)))
            c = g.mix((q > 0.62) * (q < 0.78), c, g.mix(n, (0.50, 0.455, 0.45), (0.62, 0.565, 0.555)))
            c = g.mix(q > 0.85, c, g.mix(n, (0.40, 0.475, 0.465), (0.51, 0.585, 0.57)))
        rough, h = 0.32 + 0.12 * n, 0.0
        if m == SKIN:
            # Long panels along the flow; toward the crests rows of lens-shaped lights open in them.
            seam = g.max(g.smooth(g.abs(g.fract(v / 3.2) - 0.5), 0.482, 0.496), g.smooth(g.abs(g.fract(u / 9.0 + 0.5 * g.fract(g.floor(v / 3.2) * 0.5)) - 0.5), 0.492, 0.498))
            pane = g.white(g.xyz(g.floor(u / 9.0), g.floor(v / 3.2), g.own * 7.0))
            c = g.shade(c, 0.96 + 0.07 * pane[0])
            c = g.mix(seam * 0.45, c, (0.32, 0.31, 0.30))
            h = 0.0 - seam
            fine = g.smooth(g.ao(5.0), 0.8, 0.3)
            c = g.mix(fine * 0.25, c, (0.42, 0.40, 0.38))
            run = g.smooth(g.noise(g.xyz(u * 0.05, v * 0.9, 1.0), 1.0, 4.0), 0.5, 0.75)
            c = g.mix(run * 0.16, c, (0.45, 0.44, 0.42))
            # (A petal: its uv begins at 1000, its v is 0 at the lip.)
            net, a, b, _ = flow(g, u, v * 0.5, 4.6, 4.6)
            open_ = (u > 900.0) * g.smooth(v, -34.0, -5.0) * g.smooth(g.abs(u - 1024.0), 19.0, 8.0) * 0.84
            hole = g.smooth(net, open_, open_ - 0.10) * (open_ > 0.12)
            ch = g.white(g.xyz(a, b, g.own * 13.0))
            c = g.mix(hole, c, (0.035, 0.055, 0.065))
            rough = g.mix_(hole, rough, 0.06)
            h = h - hole * 3.0
            lit = hole * (0.35 + 0.65 * ch[1]) * g.smooth(v, -30.0, -4.0) * sky["rooms"] * max(0.0, sky["lit"] - 0.115) * 4.0
            return g.surface(c, rough, coat=0.25, normal=g.bump(h, 0.06), glow=(1.0, 0.80, 0.56), power=lit)
        return g.surface(c, rough, coat=0.25)
    if m == ACCENT:
        # Scales: glass in a pale net, each a little turned; closer to the lip they open wide.
        u, v = g.uv
        net, a, b, _ = flow(g, u, v * 0.62, 5.2, 5.2)
        open_ = 0.52 + 0.36 * g.smooth(v, -34.0, -4.0)
        hole = g.smooth(net, open_, open_ - 0.05)
        ch = g.white(g.xyz(a, b, g.own * 13.0))
        n = g.noise(g.at, 0.02, 1.0)
        c = g.mix(hole, (0.62, 0.61, 0.585), g.shade(g.mix(n, (0.030, 0.085, 0.10), (0.085, 0.155, 0.155)), 0.6 + 0.8 * ch[0]))
        lean = (g.fract(u / 5.2 + v * 0.62 / 5.2) * (ch[1] - 0.5) + g.fract(u / 5.2 - v * 0.62 / 5.2) * (ch[2] - 0.5)) * 1.2 - hole * 0.6
        lit = hole * (0.03 + g.smooth(g.noise(g.at, 0.035, 2.0), 0.42, 0.72) * (0.6 + 0.4 * ch[1])) * sky["rooms"] * max(0.02, sky["lit"] - 0.115) * 5.5
        return g.surface(c, 0.34 - 0.29 * hole, coat=0.3, spec=0.7, normal=g.bump(lean, 0.18), glow=(1.0, 0.78, 0.52), power=lit)
    if m in (GLASS, FROST):
        u, v = g.uv
        fv, fu = g.fract(v / 4.2), g.fract(u / 2.4)
        j, i = g.floor(v / 4.2), g.floor(u / 2.4)
        ch = g.white(g.xyz(i, j, g.own * 61.0))
        flat = g.white(g.xyz(g.floor(i / 13.0 + j * 0.37), j, g.own * 19.0))
        bar = g.max(fv > 0.86, g.abs(fu - 0.5) > 0.46)
        tilt = g.noise(g.at, 0.03, 1.0)
        body = g.mix(tilt, (0.03, 0.065, 0.075), (0.075, 0.13, 0.14)) if m == GLASS else g.mix(tilt, (0.10, 0.125, 0.125), (0.17, 0.19, 0.185))
        c = g.mix(bar, g.shade(body, 0.75 + 0.5 * ch[0]), (0.58, 0.57, 0.55))
        lit = sky["lit"] * (1.25 if m == GLASS else 2.6)
        area = g.smooth(g.noise(g.at, 0.02, 1.0), 0.32, 0.6)
        on = (0.12 * ch[1] + 0.88 * flat[0]) < lit * (0.25 + 1.2 * area)
        base = 0.0 if m == GLASS else 0.35 * sky["halls"]
        # (And at each ceiling a thin line, all round: the floors are read even where nobody is.)
        line = (fv > 0.74) * (0.05 + 0.5 * sky["lit"]) * (0.4 + area)
        power = ((on * (0.35 + 0.65 * fv) * (0.4 + 0.6 * ch[2]) * 0.7 + line * 1.6) * sky["rooms"] + base * (0.5 + 0.5 * fv)) * (1.0 - bar)
        hue = g.mix(g.smooth(g.noise(g.at, 0.012, 1.0), 0.50, 0.68), (1.0, 0.66, 0.38), (0.70, 0.90, 1.0))
        # Each pane leans a hair its own way: the sky breaks in it like in scales.
        lean = g.fract(u / 2.4) * (ch[2] - 0.5) + g.fract(v / 4.2) * (ch[3] - 0.5)
        return g.surface(c, 0.05 + 0.4 * bar, coat=0.3, spec=0.8, normal=g.bump(lean + bar * 0.6, 0.10), glow=hue, power=power)
    if m == GLOW:
        # The line: white, turning to rose and to sea-green from place to place.
        n = g.noise(g.at, 0.010, 1.0)
        hue = g.mix(g.smooth(n, 0.50, 0.62), g.mix(g.smooth(n, 0.36, 0.48), (1.0, 0.52, 0.42), (1.0, 0.82, 0.62)), (0.42, 0.90, 0.92))
        return g.surface((0.7, 0.7, 0.7), 0.4, glow=hue, power=sky["lamps"] * (0.22 + 0.78 * (g.own > 0.5)) * (0.35 + 1.1 * g.smooth(g.noise(g.at, 0.03, 1.0), 0.35, 0.65)))
    if m == UNDER:
        return V.under(g, sky, (0.22, 0.225, 0.225), warm=(1.0, 0.70, 0.42), lamps=((1.0, 0.45, 0.35), (0.3, 0.9, 0.9)))
    if m == DECK:
        u, v = g.uv
        n = g.noise(g.at, 0.09, 3.0)
        wave = g.abs(g.fract((g.noise(g.at, 0.018, 1.0) * 60.0 + u * 0.06)) - 0.5)
        c = g.mix(n, (0.50, 0.485, 0.455), (0.60, 0.585, 0.56))
        c = g.mix(g.smooth(wave, 0.30, 0.34), c, (0.40, 0.385, 0.36))
        return g.surface(c, 0.42, normal=g.bump(n, 0.02))
    if m == LEAF:
        x, y, z = g.split(g.at)
        r = g.white(g.xyz(g.floor(x * 1.5), g.floor(y * 1.5), g.floor(z * 1.5)))[0]
        kind = g.noise(g.xyz(x * 0.11, y * 0.11, 0.0), 1.0, 0.0)
        c = g.mix(g.noise(g.at, 0.35, 2.0), (0.045, 0.085, 0.022), (0.13, 0.17, 0.05))
        c = g.mix(g.smooth(kind, 0.56, 0.60), c, g.mix(r, (0.42, 0.15, 0.13), (0.62, 0.33, 0.27)))
        return g.surface(g.shade(c, 0.6 + 0.7 * r), 0.6, spec=0.25, through=0.3)
    if m == WATER:
        return g.surface((0.03, 0.13, 0.14), 0.02, normal=g.bump(g.noise(g.at, 0.7, 2.0), 0.02))


# ---- Light ----

JOUR = dict(sun=(0.66, -0.50, 0.46), sun_power=5.4, sun_color=(1.0, 0.89, 0.74), sun_wide=0.7,
            zenith=(0.085, 0.20, 0.42), haze_color=(0.56, 0.645, 0.72), haze_sun=(1.0, 0.90, 0.76), glow=0.4, sky_light=0.95,
            clouds=0.55, cloud_scale=0.75, cloud_long=0.45, cloud_lit=(0.98, 0.96, 0.93), cloud_dark=(0.55, 0.60, 0.67), cloud_max=0.8,
            haze=1 / 5200.0, haze_high=380.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.022, 0.042, 0.052), mist_low=(0.09, 0.11, 0.10),
            lit=0.12, rooms=0.8, halls=0.5, deep=1.0, lamp=(1.0, 0.8, 0.6), lamps=1.6, cars=3.0, exposure=-0.3, bloom=0.12, bloom_from=2.5, look="AgX - High Contrast")
SOIR = dict(sun=(0.42, 0.90, 0.075), sun_power=0.7, sun_color=(1.0, 0.50, 0.32), sun_wide=1.5, night=True,
            zenith=(0.008, 0.024, 0.066), haze_color=(0.048, 0.072, 0.120), haze_sun=(0.22, 0.125, 0.14), glow=0.95, glow_tight=16.0, sky_light=0.55, sky_curve=0.42,
            clouds=0.45, cloud_scale=0.75, cloud_long=0.45, cloud_lit=(0.10, 0.075, 0.085), cloud_dark=(0.022, 0.03, 0.055), cloud_max=0.8,
            haze=1 / 3600.0, haze_high=420.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.014, 0.022, 0.030), mist_low=(0.22, 0.17, 0.13),
            lit=0.22, rooms=1.0, halls=0.55, deep=1.0, lamp=(1.0, 0.8, 0.6), lamps=4.0, cars=9.0, exposure=0.45, bloom=0.4, bloom_from=1.3)

def pont(k, s=1):
    """Over a street, from block to block."""
    slip(k, (-19, 0), (19, 0), 0, 2.5, 3.6, 4)


BLOCS = (bloc_iris, bloc_vagues, bloc_lagune, bloc_calice, bloc_voile)
TOURS = (tour_ailes, tour_chas, tour_gerbe)


# ---- Pictures ----

def traffic(st, pitch, reach, seed, levels=((22, 26), (-30, 34), (-110, 40))):
    n = 0
    for i in range(-3, 4):
        for z, gap in levels:
            n += 1
            for d in (-4, 4):
                y = (i + 0.5) * pitch + d
                a, b = (-reach, y, z + d), (reach, y, z + d)
                V.lane(st, *((a, b) if d > 0 else (b, a)), gap, seed + n * 7 + d, 0.8)
                if i % 2:
                    a, b = (y, -reach, z + 9 + d), (y, reach, z + 9 + d)
                    V.lane(st, *((a, b) if d > 0 else (b, a)), gap, seed + n * 11 + d, 0.8)


def bloc(st):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    st.add(b[0], turn=0.75, own=0.8)
    p = 176.0
    for i in range(-3, 9):
        for j in range(-3, 9):
            if (i, j) != (0, 0) and not (i < 0 and j < 0) and not (i <= 0 and j <= 0):
                st.add(b[(i * 2 + j * 3) % 4], i * p, j * p, -12 - 5 * ((i + j) % 3), (i + 2 * j) % 4 * PI / 2)
    V.lane(st, (-900, -88, 30), (900, -88, 26), 40, 5, 0.6)
    V.lane(st, (88, 900, 6), (88, -900, 12), 44, 6, 0.6)
    V.lane(st, (-900, 84, -60), (900, 84, -60), 40, 7, 0.6)
    return dict(JOUR, haze=1 / 9000.0, mist=1 / 650.0, mist_low=(0.085, 0.11, 0.105)), dict(eye=(-150, -196, 250), aim=(4, 4, 34), angle=41), (1600, 1000)


def tour(st):
    t = [st.mesh(f, i + 1) for i, f in enumerate(TOURS)]
    st.add(t[0])
    V.city(st, PITCH, [st.mesh(BLOCS[q], q + 1) for q in (0, 0, 1, 1, 2, 3, 4, 4, 4)], t, {}, 9, 40, keep={(0, 0)}, front=-1)
    return JOUR, dict(eye=(-560, -1010, 300), aim=(0, 0, 395), angle=40), (800, 1000)


def cime(st):
    r = tour(st)
    return JOUR, dict(eye=(-250, -330, 800), aim=(4, 0, 655), angle=36), (800, 1000)


def quartier(st, sky):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    t = [st.mesh(f, i + 1) for i, f in enumerate(TOURS)]
    lay = {}
    order = ((1, 4, 1, 3, 2), (3, 2, 4, 0, 1), (4, 1, 3, 2, 4), (0, 4, 2, 1, 0), (2, 1, 0, 4, 3))
    for j in range(5):
        for i in range(5):
            lay[i - 2, j - 2] = (b[order[j][i]], ((i + j) % 2) * PI / 2 + ((i * 3 + j) % 2) * PI, 0)
    lay[0, -2] = (b[0], 0.0, 0)
    lay[1, 4] = (t[0], 0, 0)
    lay[-2, 2] = (t[1], -0.5, 0)
    lay[4, 3] = (t[2], 1.0, 0)
    V.city(st, PITCH, [b[q] for q in (0, 0, 1, 1, 2, 3, 4, 4, 4)], t, lay, 4, 46, wells=[(0, -1), (4, 1), (-4, 3)], links=st.mesh(pont, 1))
    traffic(st, PITCH, 1500, 3)
    return sky, dict(eye=(-270, -760, 325), aim=(0, 0, 306), angle=68), (1600, 1000)


VUES = dict(bloc=bloc, tour=tour, cime=cime, jour=lambda st: quartier(st, JOUR), nuit=lambda st: quartier(st, SOIR))
