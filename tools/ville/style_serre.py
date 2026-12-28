"""Serre: a city grown rather than built. Its crust is terraced like rice fields, line of level over line of
level, each with its edge of leaves; under and over them frames of laminated wood that branch, and glasshouses.
Towers are plants: a woven stem, round gardens set about it as leaves are about a stalk, a bud of glass at the tip.
At night the glasshouses are lanterns, gold and leaf-green, and the terraces dark hedges with low lamps."""
import math
import random
from mathutils import Matrix, Vector
from kit import BANDS, DECK, LAMP, PI, PIERS, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, lerp, rect, ring
import etalage as V
from etalage import DEEP, FROST, GLASS, GLOW, LEAF, RIB, SOIL, WOOD, windows
from style_aile import curve, edge, ribbon, smooth

TABLE = dict(numero=5, mur=STONE, fonds=(BANDS, BANDS), caissons=(STONE, BANDS, STONE), metal=TRIM, panneaux=("screen", "grid"), pilier=(0.8, 1.6),
             nervures=2, cannelure=(0.4, 0.5), crete=0.5, biseau=0.0, toits=(0.3, 0.4, 0.45, 0.6, 0.95, 0.97, 1.0), lampes=0.6)
PITCH = 134.0
HALF = 55.0


# ---- Words ----

def level(k, o, z, h, s, back=2.6, plant=1.0, fins=True, soil=False):
    """One terrace: an outline (a list of points) as a planted edge, wood posts and glass set back under it."""
    n = len(o)
    cx, cy = sum(p[0] for p in o) / n, sum(p[1] for p in o) / n

    def inn(p, d):
        l = math.hypot(p[0] - cx, p[1] - cy) or 1.0
        t = max(0.05, 1 - d / l)
        return (cx + (p[0] - cx) * t, cy + (p[1] - cy) * t)
    wall = [inn(p, back) for p in o]
    k.loft([(wall, z - 0.5), (wall, z + h - 0.9)], BANDS, None, None, (1,))
    lip = [inn(p, 0.5) for p in o]
    k.loft([(lip, z + h - 1.0), (o, z + h - 0.55), (o, z + h + 0.35), ([inn(p, 0.35) for p in o], z + h + 0.35), ([inn(p, 0.4) for p in o], z + h)], [RIB, STONE, STONE, STONE], None, None, (1,))
    s_ = k.heaps[k.into][-1]
    s_.f[-1] = (s_.f[-1][0], SOIL if soil else DECK, 0, None)
    r = random.Random(s)
    acc = 0.0
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]
        l = math.dist(a, b)
        if fins:
            while acc < l:
                p = (lerp(a[0], b[0], acc / l), lerp(a[1], b[1], acc / l))
                q, w = inn(p, 0.7), inn(p, back + 0.2)
                k.bar((*w, z), (*w, z + h - 0.9), 0.5, 0.5, RIB)
                if h > 3:
                    k.bar((*w, z + h * 0.45), (*q, z + h - 0.9), 0.35, 0.45, RIB)
                acc += 4.6
            acc -= l
        if plant:
            m = max(1, int(l / 1.25))
            for j in range(m):
                t = (j + r.random()) / m
                p = inn((lerp(a[0], b[0], t), lerp(a[1], b[1], t)), 0.9)
                g = 0.5 + 0.5 * math.sin(p[0] * 0.13 + s) * math.cos(p[1] * 0.11)
                if r.random() < 0.75 * plant:
                    k.bush(*p, z + h, r.uniform(0.9, 1.7) + 1.3 * g)
                if r.random() < 0.15 * plant * (0.4 + g):
                    k.tree(*inn(p, 1.2), z + h, r.uniform(4.5, 9.0))


def blob(c, r, s, n=44, power=2.0, amp=0.16):
    """A soft outline, like a line of level."""
    out = []
    for i in range(n):
        a = TAU * i / n
        q = r * (1 + amp * math.sin(2 * a + s) + amp * 0.6 * math.sin(3 * a + s * 2.3))
        out.append((c[0] + q * math.cos(a), c[1] + q * math.sin(a)))
    return out


def within(o, half=HALF):
    """An outline kept on its block."""
    out = []
    for x, y in o:
        a, d = math.atan2(y, x), math.hypot(x, y)
        e = edge(a, half, 7.0)
        out.append((x, y) if d < e else (e * math.cos(a), e * math.sin(a)))
    return out


def roots(k, s, top=50.0, half=HALF):
    """What a block stands on: sheaves of wooden stems branching at the head, round a dark core of terraces that
    goes down for ever, green running down it."""
    r = random.Random(s)
    core = [(edge(TAU * i / 40, 41, 6.0) * math.cos(TAU * i / 40), edge(TAU * i / 40, 41, 6.0) * math.sin(TAU * i / 40)) for i in range(40)]
    k.loft([(core, DEEP), (core, -4), (core, top)], [UNDER, BANDS], None, None, (1,))
    z, i = top - 9.0, 0
    while z > -1300:
        q = 45.5 + 4.5 * math.sin(i * 1.9 + s) * (1 if z < 20 else 0.3)
        o = [((q + 2.2 * math.sin(3 * a + i)) / 41 * edge(a, 41, 6.0) * math.cos(a), (q + 2.2 * math.sin(3 * a + i)) / 41 * edge(a, 41, 6.0) * math.sin(a)) for a in (TAU * j / 56 for j in range(56))]
        k.loft([(o, z), (o, z + 1.3)], STONE, SOIL if z > -200 else STONE, RIB, (1,))
        if z > -170:
            for j in range(56):
                for t in (0.2, 0.7):
                    if math.sin(j * 0.33 + i * 1.7) > -0.35:
                        p = (lerp(o[j][0], o[(j + 1) % 56][0], t), lerp(o[j][1], o[(j + 1) % 56][1], t))
                        k.bush(p[0] * 0.985, p[1] * 0.985, z + 1.0, r.uniform(1.1, 2.7))
        for j in range(0, 56, 7):
            k.bar((*[x * 0.99 for x in o[j]], z - 0.3), (*[x * 0.99 for x in o[(j + 2) % 56]], z - 0.3), 0.5, 0.3, LAMP)
        z -= 9 if z > -10 else 17 if z > -120 else 42 if z > -400 else 130
        i += 1
    for n in range(4):
        with k.side(n, half):
            for x in (14, 41, 69, 96):
                foot = Vector((x, -60, -10.5))
                for d in (-1, 1):
                    k.bar((x + d * 1.4, DEEP, -10.5), (x + d * 1.4, top - 28, -10.5), 1.7, 1.7, RIB)
                for dx, dz in ((-12, -1), (-5.5, 0.2), (5.5, 0.2), (12, -1), (0, -7)):
                    p = [Vector((x + dx * 0.10, top - 30, -10.5)), Vector((x + dx * 0.22, top - 20, -9.6)), Vector((x + dx * 0.60, top - 9, lerp(-10, dz, 0.55))), Vector((x + dx, top - 1.5, dz))]
                    ribbon(k, p, [Vector((0, 0, 1))] * 4, 1.2, 1.5, RIB)


def glasshouse(k, a, b, w, z, h, s=0, every=6.0, trees=True):
    """A long house of glass from a to b under ribs of wood that cross like fingers, its ends round, trees in it."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0))
    l = (b - a).length

    def at(u, v, more=0.0):
        # u along (0 to 1), v over (0 to 1).
        e = math.sqrt(max(0.0, 1 - max(0.0, abs(2 * u - 1) * l / 2 - (l / 2 - w * 0.5)) ** 2 / (w * 0.5) ** 2)) if l > w else math.sqrt(max(0, 1 - (2 * u - 1) ** 2))
        c = math.cos(PI * (1 - v))
        ww, hh = (w / 2 + more) * max(e, 0.02), (h + more) * max(e, 0.02) ** 0.7
        p = a + d * (l * u) + n * (ww * c)
        return Vector((p.x, p.y, z + hh * math.sin(PI * v) ** 0.72))
    k.skin(lambda u, v: tuple(at(u, v)), max(10, int(l / 3)), 16, GLASS, uv=lambda u, v: (u * l, v * w * 1.5))
    m = max(3, int(l / every))
    for i in range(m + 1):
        for way in (-1, 1):
            p = []
            for j in range(17):
                u = (i + way * (j / 16 - 0.5) * 1.7) / m
                if 0.004 < u < 0.996:
                    p.append((at(u, j / 16, 0.15), at(u, j / 16, 1.0) - at(u, j / 16, -0.5)))
            if len(p) > 3:
                ribbon(k, [q[0] for q in p], [q[1] + Vector((0, 0, 0.01)) for q in p], 0.45, 0.8, RIB)
    for v in (0.0, 1.0):
        p = [at(i / 40, v, 0.4) + Vector((0, 0, 0.4)) for i in range(41)]
        ribbon(k, p, [Vector((0, 0, 1))] * 41, 1.6, 1.4, STONE)
    ridge = [at(0.06 + 0.88 * i / 30, 0.5, 0.3) for i in range(31)]
    ribbon(k, ridge, [Vector((0, 0, 1))] * 31, 1.0, 1.0, RIB)
    r = random.Random(s)
    k.bar(tuple(a + d * w * 0.4 + Vector((0, 0, z + 0.3))), tuple(b - d * w * 0.4 + Vector((0, 0, z + 0.3))), w * 0.62, 0.8, SOIL)
    if trees:
        for i in range(int(l / 4)):
            t = (i + 0.5) / int(l / 4)
            p = a + d * l * lerp(0.1, 0.9, t) + n * r.uniform(-0.24, 0.24) * w
            k.tree(p.x, p.y, z + 0.5, h * r.uniform(0.42, 0.72))
        k.bar(tuple(a + d * w * 0.5 + Vector((0, 0, z + h * 0.80))), tuple(b - d * w * 0.5 + Vector((0, 0, z + h * 0.80))), 0.5, 0.3, GLOW)


def dish(k, c, r, z, s, stem=None, trees=6, depth=3.4, n=40):
    """A round garden: a shallow bowl of wood staves, a lip, earth, trees; carried, if stem is given, by branches
    from there."""
    rr = random.Random(s)
    k.lathe([(0, z - depth), (r * 0.35, z - depth), (r * 0.8, z - depth * 0.42), (r, z - 0.3), (r + 0.25, z + 0.8), (r - 0.5, z + 0.8), (r - 0.6, z + 0.2), (0, z + 0.6)], n, [RIB, RIB, RIB, STONE, STONE, STONE, SOIL], c)
    for i in range(int(TAU * r / 1.9)):
        a = i * 1.9 / r
        k.bush(c[0] + (r - 1.2) * math.cos(a), c[1] + (r - 1.2) * math.sin(a), z + 0.3, rr.uniform(0.9, 2.3))
    for i in range(trees):
        a, q = i * 2.4 + s, r * 0.72 * math.sqrt((i + 0.5) / trees)
        k.tree(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z + 0.4, rr.uniform(5.5, 10.5))
    k.hoop([(r * 0.62, z - depth * 0.9), (r * 0.66, z - depth * 0.9), (r * 0.66, z - depth * 0.55), (r * 0.62, z - depth * 0.55)], n, GLOW, c)
    if stem:
        for i in range(6):
            a = TAU * i / 6 + s
            e = Vector((c[0] + r * 0.72 * math.cos(a), c[1] + r * 0.72 * math.sin(a), z - depth * 0.5))
            f = Vector(stem)
            p = [f, f.lerp(e, 0.35) - Vector((0, 0, (e.z - f.z) * 0.12)), f.lerp(e, 0.72) - Vector((0, 0, (e.z - f.z) * 0.10)), e]
            ribbon(k, p, [Vector((math.cos(a), math.sin(a), 0.01))] * 4, 0.9, 1.1, RIB)


def canal(k, pts, z, w):
    """A slow water between two kerbs."""
    p = [Vector((*q, z)) for q in pts]
    ribbon(k, [q + Vector((0, 0, -0.25)) for q in p], [Vector((0, 0, 1))] * len(p), w, 1.0, WATER)
    for s in (-1, 1):
        o = []
        for i in range(len(p)):
            d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
            o.append(p[i] + Vector((-d.y, d.x, 0)) * s * w * 0.52 + Vector((0, 0, 0.2)))
        ribbon(k, o, [Vector((0, 0, 1))] * len(o), 0.6, 0.9, STONE)


# ---- Blocks ----

def bloc_vallon(k, s=1):
    """A hill in lines of level, hollowed by a dell where a glasshouse lies."""
    roots(k, s)
    top = 50.0
    r = random.Random(s)
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 0.4, 56, amp=0.05)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    c1, c2 = (17, 18), (-26, -10)
    for i in range(10):
        q = 1 - i / 11.5
        o = within(blob((c1[0] + 1.3 * i, c1[1] + 1.0 * i), 38 * q ** 0.8, 0.9 + 0.13 * i, 48, amp=0.17), HALF - 1.5)
        level(k, o, z + 4.3 * i, 4.4, s + i, 2.8, 0.95)
    for i in range(4):
        o = within(blob((c2[0] - i, c2[1] + 9 + i), 25 - 5.0 * i, 2.2 + 0.2 * i, 40, amp=0.14), HALF - 1.5)
        level(k, o, z + 4.3 * i, 4.4, s + 20 + i, 2.6, 0.95)
    glasshouse(k, (-46, -39), (22, -34), 18, z, 13, s)
    t = z + 43
    dish(k, (c1[0] + 13, c1[1] + 10), 9, t + 14, s, (c1[0] + 13, c1[1] + 10, t - 1), 5)
    canal(k, [(-52, -24), (-34, -26), (-14, -24.5), (4, -25.5), (26, -26)], z + 0.1, 3.4)
    for i in range(16):
        k.tree(r.uniform(30, 50), r.uniform(-50, -30), z, r.uniform(6, 10))


def bloc_halles(k, s=2):
    """Three long glasshouses on a deck of orchards, one higher, on branching posts."""
    roots(k, s)
    top = 50.0
    r = random.Random(s)
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 1.4, 56, amp=0.04)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    glasshouse(k, (-49, 34), (49, 38), 27, z, 21, s)
    glasshouse(k, (-49, 1), (22, 5), 21, z, 15, s + 1)
    o = within(blob((-18, -36), 30, 0.3, 44, amp=0.2), HALF - 1.5)
    for i in range(3):
        level(k, [(lerp(x, -18, 0.13 * i), lerp(y, -36, 0.13 * i)) for x, y in o], z + 4.3 * i, 4.4, s + i, 2.6)
    canal(k, [(-50, 17.5), (-20, 19), (10, 18), (50, 20)], z + 0.1, 3.0)
    for i in range(6):
        for j in range(8):
            if r.random() < 0.9:
                k.tree(27 + 4.6 * i, -48 + 6.6 * j, z, r.uniform(5.5, 7.5))
    dish(k, (36, -6), 11, z + 22, s + 3, (36, -6, z), 5)


def bloc_plateaux(k, s=3):
    """Round gardens at all heights, each on its branching stem, overlapping like lily leaves over a pond."""
    roots(k, s)
    top = 50.0
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 2.4, 56, amp=0.04)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    pond = blob((-6, -10), 27, 1.0, 48, amp=0.2)
    k.loft([(pond, z - 0.5), (pond, z + 0.3)], STONE, None, None, (1,))
    q = k.heaps[k.into][-1]
    q.f[-1] = (q.f[-1][0], WATER, 0, None)
    for i, (x, y, r, h) in enumerate(((22, 24, 20, 37), (-24, 26, 17, 24), (-30, -18, 15, 15), (8, -8, 13, 27), (32, -22, 17, 19), (0, -39, 13, 11), (-6, 6, 9, 45))):
        dish(k, (x, y), r, z + h, s + i, (x, y, z - 1), int(r * 0.55))
        for a in range(3):
            t = TAU * a / 3 + i
            k.bar((x + 1.0 * math.cos(t), y + 1.0 * math.sin(t), z - 1), (x + 0.7 * math.cos(t + 1.6), y + 0.7 * math.sin(t + 1.6), z + h - 3), 0.9, 0.9, RIB)
    for i in range(3):
        level(k, within(blob((38, 40), 21 - 5 * i, 0.5 * i, 36, amp=0.1), HALF - 1.5), z + 4.3 * i, 4.4, s + 30 + i, 2.4)
    for i in range(14):
        k.tree(k.rnd.uniform(-50, -36), k.rnd.uniform(-50, 50), z, k.rnd.uniform(6, 10))


# ---- Towers ----

def weave(k, z0, z1, rad, n, mat=RIB, w=1.3, turns=1.0, cx=0.0, cy=0.0, steps=None):
    """A stem woven of staves that wind both ways."""
    m = steps or int((z1 - z0) / 7)
    for way in (-1, 1):
        for i in range(n):
            p, o = [], []
            for j in range(m + 1):
                z = lerp(z0, z1, j / m)
                a = TAU * i / n + way * turns * TAU * j / m
                q = rad(z)
                p.append(Vector((cx + q * math.cos(a), cy + q * math.sin(a), z)))
                o.append(Vector((math.cos(a), math.sin(a), 0)))
            ribbon(k, p, o, w, w * 1.1, mat)


def tour_tige(k, s=1):
    """A woven stem, gardens set round it at the angle of leaves, smaller and closer upward, a bud at the tip."""
    roots(k, s)
    top = 50.0
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 0.4, 56, amp=0.05)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    for i in range(6):
        level(k, blob((0, 0), 47 - 5.6 * i, 0.4 + 0.2 * i, 48, amp=0.09), z + 4.3 * i, 4.4, s + i, 2.8, 0.9)
    H = 610.0
    rad = lambda y: curve(((40, 21), (150, 12.5), (330, 11), (500, 8.5), (600, 6.5)), y)
    k.lathe([(0, z)] + [(rad(y) - 2.2, y) for y in range(int(z), 600, 10)] + [(0, 600)], 30, BANDS)
    weave(k, z, 600, rad, 7, RIB, 1.5, 1.6)
    for y in range(80, 600, 26):
        k.hoop([(rad(y) - 2.4, y), (rad(y) + 0.9, y), (rad(y) + 0.9, y + 1.2), (rad(y) - 2.4, y + 1.2)], 30, STONE)
    y, i = 108.0, 0
    while y < 575:
        t = (y - 100) / 480
        a = i * 2.39996
        r = lerp(31, 11.5, t ** 0.85) * (1.0 + 0.12 * math.sin(i * 1.7))
        d = rad(y) + r * 0.70
        c = (d * math.cos(a), d * math.sin(a))
        f = rad(y - 24) * 0.9
        dish(k, c, r, y, s + i, None, max(3, int(r * 0.42)), 3.6, 36)
        for q in (-0.75, -0.25, 0.25, 0.75):
            e = Vector((c[0] + r * 0.62 * math.cos(a + q * 1.9), c[1] + r * 0.62 * math.sin(a + q * 1.9), y - 2.4))
            g = Vector((f * math.cos(a + q * 0.8), f * math.sin(a + q * 0.8), y - 30 + 6 * t))
            p = [g, g.lerp(e, 0.4) - Vector((0, 0, 3.5)), g.lerp(e, 0.75) - Vector((0, 0, 3.0)), e]
            ribbon(k, p, [Vector((math.cos(a), math.sin(a), 0.01))] * 4, 0.9, 1.3, RIB)
        # Rooms of glass between garden and stem.
        if i % 3 == 1:
            k.lathe([(0, y + 0.2), (r * 0.46, y + 0.2), (r * 0.50, y + 4), (r * 0.34, y + 7.5), (0, y + 9)], 20, GLASS, (c[0] * 0.78, c[1] * 0.78))
        y += lerp(21, 11, t)
        i += 1
    bud = lambda q: curve(((590, 6.5), (618, 14.5), (650, 11.5), (700, 1.0)), q)
    k.lathe([(0, 591)] + [(bud(q), q) for q in range(592, 700, 6)] + [(0, 701)], 28, GLASS)
    weave(k, 590, 699, lambda q: bud(q) + 0.4, 9, RIB, 0.8, 0.35, steps=20)
    k.lathe([(0, 604), (4, 604), (4, 660), (0, 662)], 14, GLOW)
    for q in (610, 626, 642):
        dish(k, (0, 0), bud(q) - 2.0, q, s + q, None, 4, 2.0, 28)


def tour_ogive(k, s=2):
    """A tall glasshouse: an ogive of crossed wood, floors of gardens in it drawing back as they rise."""
    k.leafy = 0.4
    roots(k, s)
    top = 50.0
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 1.4, 56, amp=0.04)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    for i in range(3):
        level(k, blob((0, 0), 49 - 5 * i, 1.4 + 0.2 * i, 48, amp=0.07), z + 4.3 * i, 4.4, s + i, 2.8, 0.9)
    rad = lambda y: 33.0 * max(0.02, 1 - ((y - 50) / 380) ** 2.3) ** 0.62
    k.lathe([(0, z)] + [(rad(y), y) for y in range(52, 430, 9)] + [(0, 430.5)], 44, GLASS)
    weave(k, 52, 429, lambda y: rad(y) + 0.5, 15, RIB, 1.0, 0.42, steps=60)
    for y in range(66, 420, 5):
        r = rad(y)
        if (y - 66) % 15 == 0:
            k.hoop([(r - 0.5, y - 0.6), (r + 0.9, y - 0.6), (r + 0.9, y + 0.6), (r - 0.5, y + 0.6)], 44, STONE)
            q = r * (0.80 + 0.12 * math.sin(y * 0.21))
            if q > 4:
                k.lathe([(0, y - 1), (q, y - 0.8), (q + 0.3, y + 0.6), (0, y + 0.6)], 30, [RIB, STONE, SOIL], (0, 0))
                k.hoop([(q * 0.6, y - 1.5), (q * 0.66, y - 1.5), (q * 0.66, y - 1.0), (q * 0.6, y - 1.0)], 30, GLOW)
                for i in range(int(q * 1.1)):
                    a = i * 2.4 + y
                    k.tree(q * 0.82 * math.cos(a), q * 0.82 * math.sin(a), y + 0.6, k.rnd.uniform(5, 9))
    k.lathe([(0, z), (7, z), (5, 400), (0, 402)], 20, BANDS)


def tour_gradins(k, s=3):
    """Two leaning stacks of terraces, back to back, a glasshouse at their feet between them."""
    k.leafy = 0.4
    roots(k, s)
    top = 50.0
    base = within([(x * 1.2, y * 1.2) for x, y in blob((0, 0), 55, 2.4, 56, amp=0.04)])
    level(k, base, top - 3.5, 4.4, s, 3.0)
    z = top + 0.9
    for side, floors in ((1, 62), (-1, 44)):
        for i in range(floors):
            t = i / floors
            c = (side * (27 - 10 * t + 7 * math.sin(t * 5 + side)), side * 6 * math.sin(t * 4.2))
            r = lerp(23, 11, t ** 1.3) * (1 + 0.10 * math.sin(i * 0.8))
            h = 6.2
            level(k, within(blob(c, r, 0.6 + i * 0.16, 30, amp=0.15), HALF - 1), z + h * i, h, s + i, 2.8, 0.75 if i % 2 else 0.35, fins=i % 2 == 0)
    glasshouse(k, (0, -48), (0, 48), 17, z, 16, s)


# ---- Matters ----

def matter(g, m, sky):
    if m in (RIB, WOOD) or m == TRIM:
        u, v = g.uv
        n = g.noise(g.xyz(u * 3.0, v * 0.12, g.own), 1.0, 4.0)
        c = g.mix(n, (0.235, 0.120, 0.055), (0.43, 0.245, 0.12))
        c = g.mix(g.smooth(g.noise(g.at, 0.05, 3.0), 0.45, 0.7) * 0.5, c, (0.30, 0.27, 0.235))
        c = g.mix(g.smooth(g.world[2], -20.0, -300.0) * 0.85, c, (0.03, 0.022, 0.016))
        return g.surface(c, 0.55, normal=g.bump(n, 0.03), spec=0.35)
    if m == STONE:
        u, v = g.uv
        drop, rise = g.drop
        bed = g.noise(g.xyz(g.noise(g.at, 0.03) * 2.0, 0.0, v * 1.4), 1.0, 4.0)
        c = g.mix(g.smooth(bed, 0.3, 0.7), (0.40, 0.29, 0.205), (0.54, 0.43, 0.325))
        run = g.smooth(g.noise(g.xyz(u * 0.7, v * 0.05, g.own), 1.0, 4.0), 0.45, 0.7)
        c = g.mix(run * 0.45, c, (0.13, 0.12, 0.07))
        c = g.mix(g.smooth(g.ao(3.0), 0.8, 0.3) * 0.5, c, (0.10, 0.08, 0.05))
        c = g.shade(c, 0.13 + 0.87 * g.smooth(g.world[2], -230.0, 45.0))
        return g.surface(c, 0.85, normal=g.bump(bed, 0.05))
    if m == BANDS:
        u, v = g.uv
        c, r, hue, p, _ = windows(g, u, v, 2.3, 4.3, sky, 0.06, warm=(1.0, 0.62, 0.28), metal=(0.22, 0.12, 0.06), dark=(0.02, 0.028, 0.024))
        c = g.mix(g.smooth(g.up, 0.6, 0.8), c, (0.30, 0.25, 0.19))
        return g.surface(c, r, glow=hue, power=p * (g.up < 0.5))
    if m == GLASS:
        # Seen through: the wood and the trees are behind it.
        u, v = g.uv
        bar = g.max(g.abs(g.fract(u / 2.0) - 0.5) > 0.465, g.abs(g.fract(v / 2.0) - 0.5) > 0.465)
        ch = g.white(g.xyz(g.floor(u / 2.0), g.floor(v / 2.0), 1.0))
        lean = g.fract(u / 2.0) * (ch[0] - 0.5) + g.fract(v / 2.0) * (ch[1] - 0.5)
        shine = g.surface(g.mix(bar, (0.10, 0.135, 0.12), (0.50, 0.47, 0.42)), 0.06 + 0.4 * bar, coat=0.3, normal=g.bump(lean, 0.10), glow=g.mix(g.smooth(g.noise(g.at, 0.016, 1.0), 0.45, 0.62), (1.0, 0.60, 0.17), (0.62, 0.80, 0.22)), power=sky["halls"] * 0.09 * (0.6 + 0.8 * ch[2]) * (0.12 + 1.5 * g.smooth(g.noise(g.at, 0.045, 2.0), 0.36, 0.68)))
        clear = g.node("ShaderNodeBsdfTransparent")
        g.put(clear.inputs[0], (0.86, 0.95, 0.90))
        f = g.node("ShaderNodeLayerWeight")
        f.inputs[0].default_value = 0.35
        mix = g.node("ShaderNodeMixShader")
        g.put(mix.inputs[0], g.max(bar, 0.16 + 0.75 * V.E(g, f.outputs["Facing"]) ** 2.0))
        g.t.links.new(clear.outputs[0], mix.inputs[1])
        g.put(mix.inputs[2], shine)
        return V.E(g, mix.outputs[0])
    if m == GLOW:
        n = g.noise(g.at, 0.02, 1.0)
        return g.surface((0.6, 0.55, 0.4), 0.5, glow=g.mix(g.smooth(n, 0.42, 0.6), (1.0, 0.70, 0.28), (0.72, 1.0, 0.42)), power=sky["lamps"])
    if m == UNDER:
        return V.under(g, sky, (0.17, 0.145, 0.115), lamps=((1.0, 0.55, 0.15), (0.5, 0.95, 0.4)))
    if m == DECK:
        u, v = g.uv
        n = g.noise(g.at, 0.1, 4.0)
        plank = g.white(g.xyz(g.floor(u / 0.4), g.floor(v / 5.0), 0.0))
        c = g.shade(g.mix(n, (0.26, 0.19, 0.125), (0.42, 0.33, 0.235)), 0.8 + 0.35 * plank[0])
        c = g.mix(g.smooth(g.noise(g.at, 0.06, 4.0), 0.50, 0.58), c, (0.055, 0.075, 0.025))
        return g.surface(c, 0.8)
    if m == WATER:
        return g.surface((0.012, 0.035, 0.028), 0.02, normal=g.bump(g.noise(g.at, 0.7, 2.0), 0.03))
    if m == SOIL:
        n = g.noise(g.at, 0.35, 5.0)
        return g.surface(g.mix(n, (0.028, 0.05, 0.014), (0.10, 0.115, 0.04)), 0.95, normal=g.bump(n, 0.6))
    if m == LEAF:
        x, y, z = g.split(g.at)
        r = g.white(g.xyz(g.floor(x * 1.5), g.floor(y * 1.5), g.floor(z * 1.5)))[0]
        kind = g.noise(g.xyz(x * 0.10, y * 0.10, z * 0.04), 1.0, 0.0)
        c = g.mix(g.noise(g.at, 0.35, 2.0), (0.034, 0.088, 0.016), (0.115, 0.190, 0.035))
        c = g.mix(g.smooth(kind, 0.67, 0.70), c, g.mix(r, (0.32, 0.16, 0.03), (0.48, 0.29, 0.06)))
        c = g.mix(g.smooth(kind, 0.36, 0.32), c, (0.06, 0.11, 0.075))
        c = g.shade(c, 0.2 + 0.8 * g.smooth(g.world[2], -200.0, 30.0))
        return g.surface(g.shade(c, 0.6 + 0.8 * r), 0.6, spec=0.25, through=0.35)


# ---- Light ----

JOUR = dict(sun=(0.68, -0.50, 0.44), sun_power=7.6, sun_color=(1.0, 0.87, 0.68), sun_wide=0.7,
            zenith=(0.075, 0.180, 0.36), haze_color=(0.58, 0.64, 0.655), haze_sun=(1.0, 0.88, 0.68), glow=0.45, sky_light=1.0,
            clouds=0.52, cloud_scale=0.9, cloud_long=0.8, cloud_lit=(0.97, 0.95, 0.90), cloud_dark=(0.50, 0.55, 0.60), cloud_max=0.88,
            haze=1 / 5200.0, haze_high=360.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.020, 0.032, 0.026), mist_low=(0.11, 0.085, 0.03),
            lit=0.12, rooms=0.9, halls=0.4, deep=1.0, lamp=(1.0, 0.75, 0.4), lamps=2.0, cars=3.0, exposure=0.0, bloom=0.12, bloom_from=2.5, look="AgX - High Contrast")
SOIR = dict(sun=(0.42, 0.90, 0.075), sun_power=1.3, sun_color=(1.0, 0.50, 0.24), sun_wide=1.5, night=True,
            zenith=(0.012, 0.028, 0.060), haze_color=(0.075, 0.090, 0.105), haze_sun=(0.38, 0.205, 0.105), glow=0.95, glow_tight=15.0, sky_light=1.3, sky_curve=0.42,
            clouds=0.5, cloud_scale=0.9, cloud_long=0.8, cloud_lit=(0.11, 0.075, 0.065), cloud_dark=(0.022, 0.028, 0.045), cloud_max=0.85,
            haze=1 / 2500.0, haze_high=420.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.010, 0.013, 0.010), mist_low=(0.24, 0.17, 0.05),
            lit=0.34, rooms=2.2, halls=8.5, deep=1.4, lamp=(1.0, 0.70, 0.32), lamps=4.5, cars=10.0, exposure=0.7, bloom=0.4, bloom_from=1.4)

def pont(k, s=1):
    """Over a street: a planted deck on two bent beams."""
    for y in (-3.4, 3.4):
        p = [Vector((x, y, 3.0 * math.cos(x / 20 * PI / 2))) for x in range(-20, 21, 4)]
        ribbon(k, p, [Vector((0, 0, 1))] * len(p), 0.7, 1.8, RIB)
        ribbon(k, [q + Vector((0, 0, -4.5 * math.cos(q.x / 20 * PI / 2) ** 0.5)) for q in p], [Vector((0, 0, 1))] * len(p), 0.7, 1.2, RIB)
    p = [Vector((x, 0, 3.4 * math.cos(x / 20 * PI / 2))) for x in range(-20, 21, 4)]
    ribbon(k, p, [Vector((0, 0, 1))] * len(p), 7.4, 0.9, STONE)
    for i in range(20):
        x = -18 + 1.9 * i
        for y in (-2.9, 2.9):
            k.bush(x, y, 3.4 * math.cos(x / 20 * PI / 2) + 0.3, k.rnd.uniform(1.0, 2.0))
    for x in (-12, -2, 9):
        k.tree(x, 2.4, 3.3 * math.cos(x / 20 * PI / 2), 5)


BLOCS = (bloc_vallon, bloc_halles, bloc_plateaux)
TOURS = (tour_tige, tour_ogive, tour_gradins)


# ---- Pictures ----

def bloc(st):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    st.add(b[0], own=0.5)
    p = 180.0
    for i in range(-3, 9):
        for j in range(-3, 9):
            if (i, j) != (0, 0) and not (i < 0 and j < 0) and not (i <= 0 and j <= 0):
                st.add(b[(i + j * 2) % 3], i * p, j * p, -12 - 5 * ((i + j) % 3), (i + 2 * j) % 4 * PI / 2)
    V.lane(st, (-900, -90, 30), (900, -90, 26), 44, 5, 0.8)
    V.lane(st, (90, 900, 6), (90, -900, 12), 48, 6, 0.8)
    return dict(JOUR, haze=1 / 9000.0, mist=1 / 650.0, mist_low=(0.20, 0.15, 0.05), exposure=0.3), dict(eye=(-160, -214, 205), aim=(5, 2, 40), angle=41), (1600, 1000)


def tour(st):
    t = [st.mesh(f, i + 1) for i, f in enumerate(TOURS)]
    st.add(t[0])
    V.city(st, PITCH, [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)], t, {}, 9, 34, keep={(0, 0)}, front=-1)
    return JOUR, dict(eye=(-610, -1010, 300), aim=(0, 0, 350), angle=36), (800, 1000)


def cime(st):
    tour(st)
    return JOUR, dict(eye=(-215, -300, 690), aim=(4, 0, 575), angle=36), (800, 1000)


def quartier(st, sky):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    t = [st.mesh(f, i + 1) for i, f in enumerate(TOURS)]
    lay = {}
    order = ((0, 1, 2, 0, 1), (1, 2, 0, 1, 0), (2, 0, 1, 0, 2), (0, 1, 2, 0, 1), (1, 0, 0, 2, 0))
    for j in range(5):
        for i in range(5):
            lay[i - 2, j - 2] = (b[order[j][i]], ((i * 3 + j) % 4) * PI / 2, 0)
    lay[1, 3] = (t[0], 0, 0)
    lay[-2, 2] = (t[1], 0, 0)
    lay[4, 3] = (t[2], 0.6, 0)
    V.city(st, PITCH, b, t, lay, 4, 36, wells=[(0, -1), (4, 1), (-4, 3)], links=st.mesh(pont, 1))
    from style_aile import traffic
    traffic(st, PITCH, 1500, 3)
    return sky, dict(eye=(-270, -760, 325), aim=(0, 0, 283), angle=68), (1600, 1000)


VUES = dict(bloc=bloc, tour=tour, cime=cime, jour=lambda st: quartier(st, JOUR), nuit=lambda st: quartier(st, SOIR))
