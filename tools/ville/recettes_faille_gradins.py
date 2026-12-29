"""The city's own style: the homes in steps, six megablocks that stand for one another in the quarters where people live (sortes.py: gradin1
to gradin6). The masses are cut by clefts lined with bronze and lit from below; what is left between the clefts goes up in terraces, whatever
its outline: each storey is a slab of pale stone slid a little over the one beneath, and between two slabs dwellings are pushed in like
drawers, some of them half out. Ribs of bronze climb the slopes and fly from one to the other. Six figures: a slanting valley, a horseshoe that
climbs as it turns, a hill of six sides split in three, three beams laid in a triangle, two slopes slid along a cleft, a carpet of herringbone.

An outline here is a list of corners (x, y, side), turning left; side names the wall that starts at the corner: "f..." a front in
terraces, "o..." an outer wall with rooms plugged in it, "c..." the wall of a cleft, "n..." one nobody sees."""
import math
import random
from kit import BANDS, DECK, ENGINE, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, UNDER, lerp, ring
from grammaire import basin, glass_house
from recettes_faille_quartiers import ground, loose
from recettes_neon import less, stand
from recettes_verre import raw
from recettes_acier import kept

F = 4.0    # a storey (that of the windows in BANDS and PIERS)
W = 48.9   # the walls of the block; rooms hang out of them
CELL = 6.4


# ---- Words: outlines ----

SQUARE = [(-W, -W, "o0"), (W, -W, "o1"), (W, W, "o2"), (-W, W, "o3")]


def way_(a):
    return math.cos(math.radians(a)), math.sin(math.radians(a))


def clip(o, p, n, side):
    """What is left of an outline on the side of the line through p that n points away from; the new wall is called `side`."""
    out = []
    for a, b in zip(o, o[1:] + o[:1]):
        da, db = ((q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] for q in (a, b))
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t), side if da < 0 else a[2]))
    return [q for q, w in zip(out, out[1:] + out[:1]) if math.dist(q[:2], w[:2]) > .3] if len(out) > 2 else []


def area(o):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))) / 2 if len(o) > 2 else 0.0


def split(o, p, a, w, side):
    """An outline cut in two by a cleft w wide along the angle a through p: what is on its left, what is on its right."""
    (c, s) = way_(a)
    n = (s, -c)
    return clip(o, (p[0] - n[0] * w / 2, p[1] - n[1] * w / 2), n, side), clip(o, (p[0] + n[0] * w / 2, p[1] + n[1] * w / 2), (-n[0], -n[1]), side)


def climb(o, ways, n, least=45.0, first=0):
    """The storeys of a mass that draws back as it climbs. ways: (angle it climbs to, where its foot is along that way, its step);
    first: how many go straight up before."""
    out = []
    for i in range(n):
        q = o
        for j, (a, x, step) in enumerate(ways):
            u = way_(a)
            d = x + step * max(0, i - first)
            q = clip(q, (u[0] * d, u[1] * d), (-u[0], -u[1]), f"f{j}") if q else q
        if area(q) < least:
            break
        out.append(q)
    return out


def middle(o):
    return sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o)


# ---- Words: lights, rooms, slabs ----

def pane(k, a, b, u0, u1, z0, z1, d, mat=LAMP):
    """On the wall from a to b (left to right from outside): a flat face, d out of it."""
    with k.wall(a[:2], b[:2]):
        raw(k, [(u0, z0, d), (u1, z0, d), (u1, z1, d), (u0, z1, d)], [((0, 1, 2, 3), mat, 0, None)])


def shone(r, share):
    """Lit or not, and how: most of those who are up have a warm lamp, a few a cold one."""
    return None if r.random() > share else ENGINE if r.random() < .10 else LAMP


def drawer(k, r, a, b, u0, u1, z, out, mat, share=.5):
    """A dwelling pushed out of a wall: its box, its great window, the part of it that is lit."""
    with k.wall(a[:2], b[:2]):
        k.box(u0, u1, z + .12, z + F - .85, -.1, out, mat, STONE)
        less(k, 0)
    l = u1 - u0
    pane(k, a, b, u0 + .45, u1 - .45, z + .6, z + 2.75, out + .05, BANDS)
    m = shone(r, share)
    if m:
        w = l * r.choice((.24, .34, .46))
        c = r.choice((.7, l - w - .7, l * .5 - w / 2))
        sashes(k, r, a, b, u0 + c, w, z, out + .10, m)


def sashes(k, r, a, b, u, w, z, d, m):
    """A lit window: a sash or two of it alight, bronze between them, a line of dark glass over them."""
    pane(k, a, b, u, u + w, z + .8, z + 2.35, d, m)
    pane(k, a, b, u + w * .5 - .11, u + w * .5 + .11, z + .7, z + 2.7, d + .05, TRIM)


def rules(kind, seed):
    """How a house pushes out its rooms: rule(file, storey) is 1 out, 0 in line, -1 missing (a loggia)."""
    def rule(j, i):
        if random.Random(seed + 131 * j + i).random() < .07:
            return -1
        return ((i + j) % 2, i // 2 % 2, (j + 1) % 2, int((i + j) % 3 > 0), int((i - j) % 4 < 2))[kind % 5]
    return rule


def slabs(k, r, a, b, z, i, reach=(.6, 2.0), lamp=.4, mat=STONE):
    """Along a front, over a storey: slabs of stone slid out one more than the next, each the floor of a terrace and its parapet; under the
    lip of some a line of light."""
    l = math.dist(a[:2], b[:2])
    m = max(1, round(l / (CELL * (2.2 if i % 2 else 3.1))))
    y = z + F
    u = 0.0
    for j in range(m):
        w = l / m
        d = reach[(i + j) % 2] + .22 * ((i * 3 + j) % 3)
        u0, u1 = u - (.5 if j == 0 else -.05), u + w + (.5 if j == m - 1 else -.05)
        with k.wall(a[:2], b[:2]):
            k.box(u0, u1, y - .75, y + .95, d - .35, d, mat, STONE)
            raw(k, [(u0, y, -.1), (u1, y, -.1), (u1, y, d - .3), (u0, y, d - .3), (u0, y - .7, -.1), (u1, y - .7, -.1), (u1, y - .7, d - .3), (u0, y - .7, d - .3)],
                [((3, 2, 1, 0), DECK, 0, None), ((4, 5, 6, 7), STONE, 0, None)])
            if r.random() < lamp:
                c, e = u0 + w * r.choice((.08, .3)), w * r.choice((.4, .6))
                # (Seen from up the slope: on the inner side of the parapet.)
                raw(k, [(c, y + .30, d - .40), (c + e, y + .30, d - .40), (c + e, y + .55, d - .40), (c, y + .55, d - .40)], [((3, 2, 1, 0), LAMP, 0, None)])
        u += w


# ---- Words: the mass itself ----

def mass(k, r, P, z, n_=2, wall=BANDS, side=PIERS, mat=STONE, kind=0, share=.5, reach=(.6, 2.0), top=ROOF, floor=DECK, under=False, few=.75, ribs=0, shop=False, group=4, lip=True, dim=1.0):
    """A mass whose storeys have the outlines P: its walls and terraces, its slabs and drawers, its plugged rooms, what lights its clefts. ribs: every
    so many files a rib of bronze up its outer walls."""
    if not P:
        return z
    n, g = len(P), k.by(1, 2, group)
    H = z + F * n
    base = {s: (P[0][j], P[0][(j + 1) % len(P[0])]) for j, (*_, s) in enumerate(P[0])}
    mats = {"f": wall, "o": side, "c": TRIM, "n": STONE}
    q_ = r.randrange(10 ** 6)
    rule = rules(kind, q_)
    # ---- the body
    i = 0
    while i < n:
        o, m = P[i], min(i + g, n)
        # (Straight walls of several storeys are one.)
        while m < n and P[m] == o:
            m += 1
        c = len(o)
        z0, z1 = z + F * i, z + F * m
        v = [(x, y, h) for h in (z0, z1) for x, y, _ in o]
        f = [((j, (j + 1) % c, c + (j + 1) % c, c + j), mats[o[j][2][0]], 0, None) for j in range(c)]
        f.append((tuple(range(c, 2 * c)), top if m == n else floor, 0, None))
        if under and i == 0:
            f.append((tuple(reversed(range(c))), TRIM, 0, None))
        with kept(k):
            raw(k, v, f)
        i = m
    # ---- from afar: the lights, the pale lines of the slabs
    if not k.near:
        for i in range(0, n, g):
            o = P[i]
            for a, b in zip(o, o[1:] + o[:1]):
                l, h = math.dist(a[:2], b[:2]), z + F * i
                s = a[2][0]
                if s == "f" and l > 5:
                    if k.far:
                        with kept(k):
                            pane(k, a, b, l * .15, l * r.uniform(.5, .8), h + 1, h + 2.6, .4)
                        continue
                    y = z + F * min(i + g, n)
                    with kept(k), k.wall(a[:2], b[:2]):
                        d = 1.0 + .8 * (i // g % 2)
                        raw(k, [(-.3, y - .8, d), (l + .3, y - .8, d), (l + .3, y + .8, d), (-.3, y + .8, d), (l + .3, y + .2, -.1), (-.3, y + .2, -.1)], [((0, 1, 2, 3), mat, 0, None), ((3, 2, 4, 5), STONE, 0, None)])
                    for j in range(max(1, round(l / 11))):
                        if r.random() < .8 * dim:
                            u = l * (j + r.uniform(.1, .5)) / max(1, round(l / 11))
                            with kept(k):
                                pane(k, a, b, u, min(u + r.choice((2.4, 3.6, 5.5)), l), h + .9 + F * (j % g), h + 2.7 + F * (j % g), .3)
                elif s == "o" and not k.far and l > 8 and r.random() < .8 * dim:
                    u = l * r.uniform(.05, .7)
                    e = i + r.randrange(min(g, n - i))
                    if r.random() < .5:
                        with kept(k), k.wall(a[:2], b[:2]):
                            k.box(u, u + 6, z + F * e, z + F * (e + 1), -.1, 1.8, mat, STONE)
                            less(k, 0, 1)
                    with kept(k):
                        pane(k, a, b, u + 1.4, u + 4.4, z + F * e + .9, z + F * e + 2.8, 1.9)
        return H
    # ---- near: its fronts, its outer walls, its clefts
    for i, o in enumerate(P):
        h = z + F * i
        for a, b in zip(o, o[1:] + o[:1]):
            l, s = math.dist(a[:2], b[:2]), a[2]
            if l < 3:
                continue
            if s[0] == "f":
                m = max(1, round(l / CELL))
                c = l / m
                for j in range(m):
                    e = rule(j, i)
                    if shop and i == 0:
                        pane(k, a, b, c * j + .5, c * (j + 1) - .5, h + .3, h + 2.9, .1, UNDER if (j + kind) % 3 else LAMP)
                    elif e > 0:
                        drawer(k, r, a, b, c * j + .22, c * (j + 1) - .22, h, 1.5 if (i + j) % 3 else 2.3, (mat, mat, PLATES)[(i + 2 * j) % 3], share)
                    elif e < 0:
                        pane(k, a, b, c * j + .5, c * (j + 1) - .5, h + .3, h + 2.8, .08, LAMP)
                        for u in (.36, .7):
                            pane(k, a, b, c * (j + u) - .16, c * (j + u) + .16, h + .3, h + 2.8, .14, TRIM)
                    else:
                        t = shone(r, share * .8)
                        if t:
                            u = c * (j + r.choice((.15, .45)))
                            sashes(k, r, a, b, u, c * r.choice((.22, .36)), h, .1, t)
                if i < n - 1 or lip:
                    slabs(k, r, a, b, h, i, reach, .45 * dim, mat)
            elif s[0] == "o":
                A, B = base.get(s, (a, b))
                L = math.dist(A[:2], B[:2])
                if L < 4:
                    continue
                m = max(1, round(L / CELL))
                c = L / m
                u0, u1 = math.dist(A[:2], a[:2]), math.dist(A[:2], b[:2])
                for j in range(m):
                    if c * j < u0 - .3 or c * (j + 1) > u1 + .3 or random.Random(q_ + 17 * j + 5 * i).random() > few:
                        continue
                    e = rule(j + 1, i)
                    if e > 0:
                        drawer(k, r, A, B, c * j + .3, c * (j + 1) - .3, h, (1.3, 1.9)[(i // 2 + j) % 2], (mat, PLATES, mat)[(i + j) % 3], share)
                    else:
                        t = shone(r, share * .7)
                        if t:
                            u = c * (j + r.choice((.2, .5)))
                            sashes(k, r, A, B, u, c * r.choice((.2, .34)), h, .1, t)
            elif s[0] == "c" and i % 2 == 0:
                # The cleft: bays of bronze, lamps low and high.
                m = max(1, round(l / 9))
                for j in range(m):
                    u = l * (j + .5) / m
                    if (i // 2 + j) % 2:
                        pane(k, a, b, u - .5, u + .5, h + .6, h + 6.4, .12)
                    with k.wall(a[:2], b[:2]):
                        k.box(u + 1.1, u + 1.9, h, h + 2 * F, -.1, .5, TRIM)
                        less(k, 0)
    if ribs:
        for s, (a, b) in base.items():
            L = math.dist(a[:2], b[:2])
            if s[0] != "o" or L < 14:
                continue
            m = max(1, round(L / CELL))
            for j in range(ribs // 2 + 1, m, ribs):
                u = L * j / m
                p = (lerp(a[0], b[0], j / m), lerp(a[1], b[1], j / m))
                t = max([i + 1 for i, o in enumerate(P) if inside(o, (p[0] * .995 + middle(o)[0] * .005, p[1] * .995 + middle(o)[1] * .005))] or [0])
                if t > 1:
                    with kept(k), k.wall(a[:2], b[:2]):
                        k.box(u - .45, u + .45, z - 3, z + F * t + 2.2, -.4, 2.1, TRIM)
    # The rim of its roof.
    o = P[-1]
    for a, b in zip(o, o[1:] + o[:1]):
        l = math.dist(a[:2], b[:2])
        if a[2][0] != "f" and l > 2:
            with k.wall(a[:2], b[:2]):
                k.box(0, l, H - .5, H + 1.0, -.4, .12, mat, STONE)
                less(k, 0)
    return H


def inside(o, p):
    return all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-6 for a, b in zip(o, o[1:] + o[:1]))


def shrunk(o, d):
    """An outline drawn in by d on all its sides (its sides keep their names)."""
    q = o
    for a, b in zip(o, o[1:] + o[:1]):
        l = math.dist(a[:2], b[:2]) or 1.0
        n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
        q = clip(q, (a[0] - n[0] * d, a[1] - n[1] * d), n, a[2])
        if not q:
            return []
    return q


def field(k, o, z, mat, d=1.0):
    """A field of another matter on a roof: what makes the figure of a block from high up."""
    q = shrunk(o, d)
    if q:
        with kept(k):
            raw(k, [(x, y, z + .14) for x, y, _ in q], [(tuple(range(len(q))), mat, 0, None)])


def heads(k, r, o, z, seed, many=4, high=3.4):
    """What stands on a roof: stair heads with their door lit, louvres in bronze, tanks; on a grid of its own, turned as the roof is."""
    if k.far:
        return
    q = shrunk(o, 2.0)
    if not q:
        return
    a, b = max(zip(q, q[1:] + q[:1]), key=lambda e: math.dist(e[0][:2], e[1][:2]))
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    c, s = math.cos(t), math.sin(t)
    put = 0
    for v in range(4):
        for u in range(int(math.dist(a[:2], b[:2]) / 4.6)):
            x, y = 2.4 + 4.6 * u, 1.6 + 4.4 * v
            p = (a[0] + c * x - s * y, a[1] + s * x + c * y)
            if put >= k.by(many, 1, 0) or r.random() < .35 or not inside(shrunk(o, 3.4) or q, p) or not inside(q, p):
                continue
            put += 1
            w = (u + v + seed) % 4
            with k.at(*p, 0, t):
                if w == 0 or not k.near:
                    stand(k, -1.9, 1.9, -1.5, 1.5, z, min(z + high, 88.4), STONE, SHELL)
                    if k.near:
                        pane(k, (-1.9, -1.5), (1.9, -1.5), .5, 1.8, z + .1, z + 2.3, .08)
                elif w == 1:
                    for e in range(3):
                        stand(k, -1.8 + 1.3 * e, -1.0 + 1.3 * e, -1.6, 1.6, z, z + 1.7, TRIM)
                elif w == 2:
                    k.lathe([(1.4, z - .1), (1.4, z + 2.2), (.4, z + 2.8)], 9, [STONE, TRIM], (0, 0), top=TRIM, flags=(1, 0))
                    less(k, -2)
                else:
                    stand(k, -1.7, 1.5, -1.3, 1.3, z, z + 1.2, MACHINE, ROOF)


def turret(k, r, x, y, a, w, d, z, n, kind, mat=STONE, side=BANDS):
    """A stack of rooms that stands by itself, turned by the angle a: w by d, n storeys."""
    (c, s) = way_(a)
    o = [(x + c * u - s * v, y + s * u + c * v, f"o{j}") for j, (u, v) in enumerate(((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)))]
    H = mass(k, r, [o] * n, z, mat=mat, side=side, kind=kind, few=.95, share=.6, group=9)
    if not k.far:
        field(k, o, H, SHELL, 1.2)
    heads(k, r, o, H, kind, 1, 2.8)
    return H


def lamps_(k, a, b, w=.5, z=0.0):
    """A line of light in the floor of a street or of a cleft."""
    w = k.by(w, w * 1.8, w * 3)
    l = math.dist(a, b)
    n = ((b[1] - a[1]) / l * w / 2, (a[0] - b[0]) / l * w / 2)
    with kept(k):
        raw(k, [(a[0] + n[0], a[1] + n[1], z), (b[0] + n[0], b[1] + n[1], z), (b[0] - n[0], b[1] - n[1], z), (a[0] - n[0], a[1] - n[1], z)], [((0, 1, 2, 3), LAMP, 0, None)])


def rib(k, path, w=1.0, t=(1.8, 1.0)):
    """A rib of bronze along points, thinner and thinner."""
    if k.far:
        return
    m = len(path) - 1
    with kept(k):
        k.beam(path, k.by(w, w * 1.3, w), [lerp(t[0], t[1], i / m) for i in range(m + 1)], TRIM)


def crossing(k, a, b, z, w=2.4):
    """A footbridge: a slab, two parapets, a line of light."""
    if k.far:
        return
    with kept(k):
        k.bar((*a, z), (*b, z), w, .7, STONE, DECK)
    if k.near:
        l = math.dist(a, b)
        n = ((b[1] - a[1]) / l * w / 2, (a[0] - b[0]) / l * w / 2)
        for m in (-1, 1):
            k.bar((a[0] + n[0] * m, a[1] + n[1] * m, z + .8), (b[0] + n[0] * m, b[1] + n[1] * m, z + .8), .2, 1.1, TRIM)
    lamps_(k, a, b, .25, z + .42)


def low_ground(k, z, tall, s):
    ground(k, z, 6, tall, PIERS, DECK, s, 0, True)


# ---- The blocks ----

def gradin1(k, p, s):
    """The slanting valley: a street runs askew through the block between two slopes; two clefts of bronze split them again, and the four
    pieces have slid, each to a height of its own. Ribs fly over the street; two bridges of rooms cross it."""
    r, z = random.Random(s * 7 + 101), 24
    low_ground(k, z, 90, s + 1)
    a, c0 = 76, (-3.0, 0.0)
    left, right = split(SQUARE, c0, a, 11.0, "f0")
    # (Left is where the slopes climb to the west.)
    u = way_(a)
    n = (u[1], -u[0])
    d0 = c0[0] * n[0] + c0[1] * n[1]
    parts = [*split(right, (20, 7), a - 86, 3.4, "c0"), *split(left, (-28, -11), a - 98, 3.4, "c1")]
    spec = ((11, 0, 1, 3.1, STONE), (12, 2.2, 0, 3.05, PLATES), (9, 2.0, 2, 3.3, STONE), (12, 0, 4, 2.95, STONE))
    with loose(k):
        tops = []
        for i, (o, (m, d, kind, step, mat)) in enumerate(zip(parts, spec)):
            east = i < 2
            way = a - 90 if east else a + 90
            P = climb(o, [(way, (d0 if east else -d0) + 5.5 + d, step)], m)
            e = random.Random(s * 13 + i)
            H = mass(k, e, P, z, kind=kind, mat=mat, side=(PIERS, BANDS)[i % 2], shop=True, ribs=5, group=4, floor=(DECK, ROOF)[i % 2])
            field(k, P[-1], H, (SHELL, DECK, SHELL, DECK)[i], 1.4)
            heads(k, e, P[-1], H, i, 4)
            if not k.near and i in (0, 3):
                x, y = middle(P[-1])
                with kept(k):
                    stand(k, x - 5, x + 5, y - 7, y + 7, H, H + 3.4, STONE, ROOF)
            tops.append((P, H))
        # The street and the clefts.
        for g in (-3.6, 3.6) if not k.far else (0,):
            f = lambda t: (c0[0] + u[0] * t + n[0] * g, c0[1] + u[1] * t + n[1] * g)
            lamps_(k, f(-50), f(50), .8, z + .25)
        for q, b in (((20, 7), a - 86), ((-28, -11), a - 98)):
            v = way_(b)
            for t0, t1 in (((-19, 28),) if q[0] > 0 else ((-20, 20),)):
                lamps_(k, (q[0] + v[0] * t0, q[1] + v[1] * t0), (q[0] + v[0] * t1, q[1] + v[1] * t1), .9, z + .3)
        if k.far:
            return
        on = lambda t, g: (c0[0] + u[0] * t + n[0] * g, c0[1] + u[1] * t + n[1] * g)
        # Bridges of rooms, their outline askew like the street.
        for t, w, fl, m, e0 in ((-24, 9.0, 4, 2, 21), (21, 8.0, 5, 3, 24)):
            q = [(*on(t - w / 2, -e0), "o0"), (*on(t - w / 2, e0), "n0"), (*on(t + w / 2 + 1.5, e0), "o1"), (*on(t + w / 2 + 1.5, -e0), "n1")]
            H = mass(k, r, [q] * m, z + F * fl, mat=PLATES, side=BANDS, kind=0, under=True, few=1, share=.7)
            field(k, q, H, SHELL, 1.0)
            lamps_(k, on(t, -e0 + 1), on(t, e0 - 1), .3, H + .3)
        # The ribs: up one slope, over the street, down on the other.
        for t, up in ((-41, 6), (-8, 8), (5, 6), (38, 7)) if k.near else ((-8, 8), (38, 7)):
            P0, P1 = (*on(t, -36), z + F * 9.4), (*on(t + 3, 30), z + F * 6.6)
            q = [(lerp(P0[0], P1[0], f), lerp(P0[1], P1[1], f), lerp(P0[2], P1[2], f) + up * v) for f, v in ((0, -.4), (.14, .5), (.32, .92), (.5, 1), (.7, .72), (.88, .25), (1, -.2))]
            rib(k, q if k.near else q[::2], 1.1, (2.4, 1.2))
        crossing(k, on(-3, -22), on(-1, 22), z + F * 6 + .4)


def gradin2(k, p, s):
    """The horseshoe: terraces turn round a sunk court and climb as they turn, from three storeys at the gate to eleven where the turn ends on
    a cleft of bronze; a lantern of glass stands in the water of the court, not in its middle."""
    r, z = random.Random(s * 9 + 102), 20
    low_ground(k, z, 90, s + 2)
    c = (2.0, 3.0)
    N = (3, 4, 6, 7, 9, 10, 11)
    A0, each = -62.0, 41.5
    with loose(k):
        for i, m in enumerate(N):
            a0, a1 = A0 + each * i, A0 + each * (i + 1)
            u, v = way_(a0), way_(a1)
            o = clip(SQUARE, c, (u[1], -u[0]), "n0")
            o = clip(o, c, (-v[1], v[0]), "n1" if i < 6 else "c0")
            mid = (a0 + a1) / 2
            w = way_(mid)
            step = (3.3, 3.3, 3.1, 3.0, 2.9, 2.9, 2.95)[i]
            P = climb(o, [(mid, c[0] * w[0] + c[1] * w[1] + 14.0, step)], m)
            e = random.Random(s * 15 + i)
            H = mass(k, e, P, z, kind=(2, 0, 1, 3, 0, 4, 1)[i], mat=(STONE, PLATES, STONE)[i % 3], side=(PIERS, BANDS)[i % 2], shop=True, group=6 if m > 6 else 8, ribs=4 if i % 2 else 0, floor=(DECK, ROOF)[i % 2])
            if not k.far:
                field(k, P[-1], H, SHELL if i % 2 else DECK, 1.5)
            heads(k, e, P[-1], H, i, 4)
            if i in (0, 1, 3):
                # On the wide roofs of the lower turn, stacks of rooms.
                x, y = middle(P[-1])
                q = (x - w[1] * (3 if i % 2 else -4), y + w[0] * (3 if i % 2 else -4))
                turret(k, e, *q, mid, 13.4, 13, H, (5, 4, 0, 2, 2)[i], (1, 0, 0, 2, 3)[i], (PLATES, STONE)[i % 2])
        # The court.
        m = k.by(24, 14, 7)
        if k.far:
            with kept(k):
                raw(k, [(x, y, z + .4) for x, y in ring(*c, 11, m)], [(tuple(range(m)), LAMP, 0, None)])
            return
        for R, w in ((13.2, .5), (8.6, .35)):
            q = ring(*c, R, m)
            for a, b in zip(q, q[1:] + q[:1]):
                lamps_(k, a, b, w, z + .3)
        with kept(k):
            k.lathe([(8.0, z - .1), (8.0, z + .5), (7.2, z + .5)], m, [STONE, STONE], (c[0] - 1, c[1] + .5), top=DECK, flags=(0,))
            less(k, -2)
        # The gate: a way of light down to the canyon, two rows of booths.
        for g in (-3.2, 3.2):
            f = lambda t: (c[0] + (t - c[1]) * -.06 + g, t)
            lamps_(k, f(-10), f(-49), .45, z + .3)
        for i, y in enumerate((-18, -26.5, -35, -43.5)):
            for m_ in (-1, 1):
                w = (3.0, 4.4, 6.0, 7.5)[i]
                x = sorted((c[0] + m_ * 5.0, c[0] + m_ * (5.0 + w)))
                with kept(k):
                    stand(k, *x, y - 3.2, y + 3.2, z, z + 3.8, STONE, SHELL if i % 2 else ROOF)
                    b = ((x[0], y + 3.2), (x[0], y - 3.2)) if m_ > 0 else ((x[1], y - 3.2), (x[1], y + 3.2))
                    pane(k, *b, .4, 6.0, z + .4, z + 3.0, .1, UNDER if i % 2 else LAMP)
        # Ribs lean over the turn, from the crest down to the rim of the court.
        for i, a in enumerate((20, 62, 103, 145, 186, 217)):
            w = way_(a)
            t = N[min(6, int((a - A0) / each))]
            q = [(c[0] + w[0] * R, c[1] + w[1] * R, h) for R, h in ((13.6, z), (14.6, z + 9), (20, z + F * t * .62 + 5), (30, z + F * t + 1.5), (43, z + F * t + 1.0))]
            rib(k, q, .9, (1.1, 2.0))
    if not k.far:
        x, y = c[0] + 2.6, c[1] - 1.6
        basin(k, [(c[0] - 1 + 6.2 * math.cos(PI * (i + .3) / 4), c[1] + .5 + 6.2 * math.sin(PI * (i + .3) / 4)) for i in range(8)], z + .5)
        glass_house(k, x, y, 2.4, z + .5, z + 19, 6, .4, .3)


def gradin3(k, p, s):
    """The hill of six sides: terraces close in on all sides round a spire of bronze; three clefts of light that meet at its foot split the
    hill, and the three pieces have slid up and down."""
    r, z = random.Random(s * 9 + 103), 24
    low_ground(k, z, 90, s + 3)
    c = (3.0, -4.0)
    rays = (97.0, 213.0, 338.0)
    spec = ((14, 3.0, 0, STONE, 0), (11, 3.45, 2, PLATES, 1.6), (13, 3.2, 4, STONE, 0))
    crest = []
    with loose(k):
        for i, (m, step, kind, mat, d) in enumerate(spec):
            a, b = rays[i], rays[(i + 1) % 3]
            u, v = way_(a), way_(b)
            o = clip(SQUARE, (c[0] - u[1] * 1.9, c[1] + u[0] * 1.9), (u[1], -u[0]), "c0")
            o = clip(o, (c[0] + v[1] * 1.9, c[1] - v[0] * 1.9), (-v[1], v[0]), "c1")
            P = climb(o, [(t, -W + 1.0 + d, step) for t in range(30, 390, 60)], m, 60)
            e = random.Random(s * 17 + i)
            H = mass(k, e, P, z, kind=kind, mat=mat, side=(PIERS, BANDS)[i % 2], group=4, share=.55, ribs=0, floor=(DECK, ROOF, DECK)[i], few=.9)
            field(k, P[-1], H, SHELL if i != 1 else DECK, 1.2)
            heads(k, e, P[-1], H, i, 3)
            crest.append((middle(P[-1]), H))
            lamps_(k, (c[0] + u[0] * 3, c[1] + u[1] * 3), (c[0] + u[0] * 46, c[1] + u[1] * 46), 1.2, z + .3)
        # In the corners of the block, between it and the canyon, low rows that look at the hill.
        for i, t in enumerate((30, 150, 210, 330)):
            u = way_(t)
            o = clip(SQUARE, (u[0] * 51.0, u[1] * 51.0), (-u[0], -u[1]), "f9")
            e = random.Random(s * 18 + i)
            P = climb(o, [(t, 51.0, 3.0)], (4, 3, 4, 3)[i], 16)
            mass(k, e, P, z, kind=i, mat=(PLATES, STONE)[i % 2], side=BANDS, group=9, shop=True, reach=(.3, 1.0), dim=.7)
            v = (-u[1], u[0])
            lamps_(k, (u[0] * 49.6 - v[0] * 19, u[1] * 49.6 - v[1] * 19), (u[0] * 49.6 + v[0] * 19, u[1] * 49.6 + v[1] * 19), .4, z + .3) if not k.far else None
        # The spire: its foot in the light, lifts in it, a lantern under its point; a rib to each piece.
        with kept(k):
            n = k.by(9, 6, 4)
            k.lathe([(3.3, z), (2.9, z + 40), (2.2, 80)], n, [TRIM, TRIM], c, top=TRIM, flags=(0,))
            less(k, -2)
            k.lathe([(2.9, 79.9), (2.9, 80.5)], n, [STONE], c, top=STONE, flags=(0,))
            k.lathe([(1.5, 80.4), (1.5, 84)], n, [LAMP], c, top=TRIM, flags=(0,))
            k.lathe([(2.4, 83.9), (0, 88.8)], n, [TRIM], c, flags=(0,))
        if k.far:
            return
        for i, ((x, y), H) in enumerate(crest):
            rib(k, [(lerp(x, c[0], f), lerp(y, c[1], f), lerp(H - .5, 77, f) + g) for f, g in ((0, 0), (.12, 4), (.45, 5.5), (.8, 2.5), (1, 0))], 1.0, (2.2, 1.2))
        # Footbridges over the clefts, from terrace to terrace.
        for i, (R, h) in enumerate(((20, 8), (33, 4), (24, 7), (36, 3), (17, 8), (31, 5))):
            u = way_(rays[i // 2])
            q = (c[0] + u[0] * R, c[1] + u[1] * R)
            crossing(k, (q[0] - u[1] * 3.4, q[1] + u[0] * 3.4), (q[0] + u[1] * 3.4, q[1] - u[0] * 3.4), z + F * h + .4, 2.2)


def gradin4(k, p, s):
    """The three beams: long houses laid on one another in a triangle, each one storey-house higher than the last, on feet in terraces; in the
    middle, open to the sky, a market of three sides."""
    r, z = random.Random(s * 9 + 104), 24
    low_ground(k, z, 90, s + 4)
    R, w = 21.0, 13.0
    G = (0.0, -3.0)
    beams = ((-90, 3, 3, 0), (30, 6, 3, 2), (150, 9, 3, 1))  # (which way it lies from the middle, its first storey, how many, its order)
    out = []
    with loose(k):
        for i, (a, lo, m, kind) in enumerate(beams):
            u = way_(a)
            o = clip(SQUARE, (G[0] + u[0] * (R + w), G[1] + u[1] * (R + w)), u, "o4")
            o = clip(o, (G[0] + u[0] * R, G[1] + u[1] * R), (-u[0], -u[1]), "o5")
            e = random.Random(s * 19 + i)
            y = z + F * lo
            H = mass(k, e, [o] * m, y, mat=(STONE, PLATES, STONE)[i], side=BANDS, kind=kind, under=True, few=.95, share=.6, ribs=0)
            field(k, o, H, (SHELL, STONE, SHELL)[i], 1.6)
            heads(k, e, o, H, i, 7)
            v = (-u[1], u[0])
            q = (G[0] + u[0] * (R + w / 2), G[1] + u[1] * (R + w / 2))
            lamps_(k, (q[0] - v[0] * 40, q[1] - v[1] * 40), (q[0] + v[0] * 40, q[1] + v[1] * 40), .4, H + .35)
            if not k.far:
                # Its belly: two girders of bronze, a line of light between them.
                for g in (-3.4, 3.4):
                    k.bar((q[0] - v[0] * 44 + u[0] * g, q[1] - v[1] * 44 + u[1] * g, y - .5), (q[0] + v[0] * 44 + u[0] * g, q[1] + v[1] * 44 + u[1] * g, y - .5), .9, 1.2, TRIM)
            out.append((u, v, q, H))
        # The feet, in terraces, where two beams cross and at their ends.
        T = 2 * (R + w / 2)
        for i, (a, m, kind) in enumerate(((-30, 3, 1), (90, 6, 0), (210, 3, 3))):
            u = way_(a)
            q = (G[0] + u[0] * T, G[1] + u[1] * T)
            hexa = [(x, y, f"f{j}") for j, (x, y) in enumerate(ring(*q, 21.5 if m > 3 else 18, 6, math.radians(a)))]
            P = []
            for f in range(m):
                o = shrunk(hexa, 2.3 * f)
                for x, y, side in ((W, 0, "o0"), (-W, 0, "o1"), (0, W, "o2"), (0, -W, "o3")):
                    o = clip(o, (x, y), (x / W, y / W), side) if o else o
                if area(o) > 30:
                    P.append(o)
            e = random.Random(s * 23 + i)
            mass(k, e, P, z, kind=kind, mat=(STONE, STONE, PLATES)[i], side=PIERS, shop=True, group=8, reach=(.5, 1.6), few=.9)
        # Outside the triangle, rows in steps that climb away from the beams.
        for i, (a, m, step, lim) in enumerate(((30, 6, 3.4, ((-17, 0), (-1, 0))), (150, 5, 3.6, ((17, 0), (1, 0))))):
            u = way_(a)
            d = G[0] * u[0] + G[1] * u[1] + R + w + 4.2
            o = clip(SQUARE, (u[0] * d, u[1] * d), (-u[0], -u[1]), "f9")
            o = clip(o, (lim[0][0] * -1, 0), (-1 if i == 0 else 1, 0), "o8")
            o = clip(o, (0, -8), (0, -1), "o9")
            e = random.Random(s * 25 + i)
            P = climb(o, [(a, d, step)], m, 20)
            H = mass(k, e, P, z, kind=2 + i, mat=(PLATES, STONE)[i], side=(PIERS, BANDS)[i], group=6, shop=True, floor=(ROOF, DECK)[i])
            heads(k, e, P[-1], H, i, 2)
        # A pillar of lifts at each crossing, to the beam above.
        for i, (a, z0, z1) in enumerate(((-30, z + F * 6, z + F * 9 + .2), (90, z, 75), (210, z, 78))):
            u = way_(a)
            q = (G[0] + u[0] * min(T, 40), G[1] + u[1] * min(T, 40))
            with k.at(*q, 0, math.radians(a)), kept(k):
                stand(k, -4, 4, -4, 4, z0, z1, TRIM, STONE)
                if not k.far:
                    for m in range(4):
                        b = [(-4, -4), (4, -4), (4, 4), (-4, 4)]
                        pane(k, b[m], b[(m + 1) % 4], 3.4, 4.6, z0 + 1, z1 - 1.2, .1)
        # The market: a triangle of light, booths in rows along its sides.
        tri = [(G[0] + way_(a)[0] * 2 * (R - 3), G[1] + way_(a)[1] * 2 * (R - 3)) for a in (-30, 90, 210)]
        for a, b in zip(tri, tri[1:] + tri[:1]):
            lamps_(k, a, b, .9, z + .3)
        if k.far:
            return
        for f in (.52, .16):
            q = [(lerp(G[0], x, f), lerp(G[1], y, f)) for x, y in tri]
            for a, b in zip(q, q[1:] + q[:1]):
                lamps_(k, a, b, .4, z + .3)
        for i, (u, v, q, _) in enumerate(out):
            # Between the beams and the rows outside, a street; from it ways under the beams to the market.
            d = R + w + 2.2
            e = (17, 30)[i > 0]
            if i:
                lamps_(k, (G[0] + u[0] * d - v[0] * e, G[1] + u[1] * d - v[1] * e), (G[0] + u[0] * d + v[0] * e, G[1] + u[1] * d + v[1] * e), .5, z + .3)
            for g in (-9, 0, 9):
                lamps_(k, (G[0] + u[0] * (R - 3) + v[0] * g, G[1] + u[1] * (R - 3) + v[1] * g), (G[0] + u[0] * (d - .6) + v[0] * g, G[1] + u[1] * (d - .6) + v[1] * g), .35, z + .3)
        for i in range(3):
            u, v, q, _ = out[i]
            for j in range(-3, 4):
                for d, l in ((R - 8, 3), (R - 15, 1)):
                    if abs(j) > l:
                        continue
                    x, y = G[0] + u[0] * d + v[0] * 6.2 * j, G[1] + u[1] * d + v[1] * 6.2 * j
                    t = 3.6 + 3.4 * ((i + j) % 3 == 0)
                    with k.at(x, y, 0, math.atan2(v[1], v[0])), kept(k):
                        stand(k, -2.5, 2.5, -2.2, 2.2, z, z + t, STONE if (i + j) % 2 else PLATES, SHELL if t > 4 else ROOF)
                        pane(k, (-2.5, -2.2), (2.5, -2.2), .4, 4.6, z + .4, z + 2.9, .1, UNDER if j % 2 else LAMP)
                        pane(k, (2.5, 2.2), (-2.5, 2.2), .4, 4.6, z + .4, z + 2.9, .1, LAMP if j % 2 else BANDS)


def gradin5(k, p, s):
    """The two cliffs: along a slanting cleft the block has slid: on one side the slope climbs east, on the other west, each to a crest sixty
    metres up; ribs run up the slopes and leap the cleft; the backs are walls of rooms."""
    r, z = random.Random(s * 9 + 105), 24
    low_ground(k, z, 90, s + 5)
    a, c0 = 11.0, (0.0, 1.5)
    north, south = split(SQUARE, c0, a, 5.0, "c0")
    u = way_(a)
    n = (u[1], -u[0])
    with loose(k):
        # (Each again in two, slid half a step.)
        for i, (o, way, m, step, d, kind, mat) in enumerate((
                (clip(south, (0, -27), (0, 1), "n0"), 0, 15, 5.35, 0.0, 0, STONE), (clip(south, (0, -27), (0, -1), "n0"), 0, 13, 5.5, 2.6, 2, PLATES),
                (clip(north, (0, 29), (0, -1), "n0"), 180, 14, 5.4, 0.0, 1, STONE), (clip(north, (0, 29), (0, 1), "n0"), 180, 12, 5.7, 2.6, 4, STONE))):
            P = climb(o, [(way, -W + d, step)], m)
            e = random.Random(s * 27 + i)
            H = mass(k, e, P, z, kind=kind, mat=mat, side=(PIERS, BANDS)[i % 2], shop=True, group=5, reach=(1.0, 2.8), ribs=5, floor=(DECK, ROOF)[i % 2], few=.8)
            field(k, P[-1], H, (SHELL, DECK, SHELL, DECK)[i], 1.4)
            heads(k, e, P[-1], H, i, 5)
        on = lambda t, g: (c0[0] + u[0] * t + n[0] * g, c0[1] + u[1] * t + n[1] * g)
        lamps_(k, on(-49, 0), on(49, 0), 1.6, z + .3)
        if k.far:
            return
        for g, x0, sx in ((-24.5, -1, 1), (-39, -1, 1), (18, 1, -1), (38, 1, -1)):
            # Up the slope, over the terraces, beyond the crest.
            q = [(sx * x, g, h) for x, h in ((-48.5, z), (-46, z + 8), (-20, z + 27), (10, z + 48.5), (30, z + 61), (38, z + 62))]
            rib(k, q, .8, (2.0, 1.5))
        for t, h0, h1, up in ((-30, 14, 50, 6), (-12, 26, 40, 8), (8, 40, 28, 8), (28, 52, 16, 6)):
            A, B = (*on(t, 8), z + h0), (*on(t + 5, -8), z + h1)
            rib(k, [(lerp(A[0], B[0], f), lerp(A[1], B[1], f), lerp(A[2], B[2], f) + up * v) for f, v in ((0, 0), (.2, .7), (.5, 1), (.8, .6), (1, 0))], .9, (1.6, 1.0))
        for t, h in ((-20, 7), (2, 9), (18, 6)):
            crossing(k, on(t, -3.6), on(t + 1.5, 3.6), z + F * h + .4, 2.6)


def gradin6(k, p, s):
    """The herringbone: low houses lie aslant on both sides of a market street sunk between walls of bronze, like the bones of a fish; each goes
    up in terraces, one toward the street, the next toward the canyon, so that no two that touch are of one height."""
    r, z = random.Random(s * 9 + 106), 24
    low_ground(k, z, 90, s + 6)
    lean, pitch, wide, half = 28.0, 14.6, 9.4, 5.0
    with loose(k):
        for e_ in (-1, 1):
            side = clip(SQUARE, (e_ * half, 0), (-e_, 0), "c0")
            a = lean if e_ > 0 else 180 - lean
            u = way_(a)
            n = (-u[1] * e_, u[0] * e_)
            for j in range(-5, 6):
                d = pitch * (j + (0 if e_ > 0 else .5))
                o = clip(side, (n[0] * (d + wide / 2), n[1] * (d + wide / 2)), n, "o4")
                o = clip(o, (n[0] * (d - wide / 2), n[1] * (d - wide / 2)), (-n[0], -n[1]), "o5") if o else o
                if area(o) < 70:
                    continue
                e = random.Random(s * 29 + 11 * j + e_)
                m, fl = ((7, 3), (5, 2), (6, 2), (7, 2), (5, 3))[(2 * j + (e_ > 0)) % 5]
                up = a if j % 2 else a + 180
                w = way_(up)
                at = [q[0] * w[0] + q[1] * w[1] for q in o]
                low, deep = min(at), max(at) - min(at)
                if k.far:
                    H = mass(k, e, [o] * (7 if j % 2 else 6), z, side=BANDS, group=8)
                    if j % 2:
                        field(k, o, H, SHELL, 1)
                    continue
                if deep < 24:
                    m = min(m, 4)
                P = climb(o, [(up, low + .1, (deep - 5) / (m - fl + .3))], m, 24, fl - 1)
                H = mass(k, e, P, z, kind=(j + (e_ > 0)) % 5, mat=(STONE, PLATES, STONE)[j % 3], side=(BANDS, PIERS)[j % 2], share=.6, few=.8, reach=(.5, 1.7), floor=(DECK, ROOF)[j % 2])
                field(k, P[-1], H, (SHELL, STONE)[j % 2], 1.0)
                heads(k, e, P[-1], H, j, 2, 2.4)
                # On its terraces, now and then a cabin with its door lit; at its side the street, a line of light.
                for i in range(fl, len(P)) if k.near else ():
                    x = low + (deep - 5) / (m - fl + .3) * (i - fl + .55)
                    q = (w[0] * x + n[0] * (d + (1.8, -1.8)[i % 2]), w[1] * x + n[1] * (d + (1.8, -1.8)[i % 2]))
                    if inside(shrunk(o, 1.8) or o, q):
                        with k.at(*q, 0, math.radians(up)):
                            stand(k, -1.6, 1.4, -1.3, 1.3, z + F * i, z + F * i + (2.5, 1.2)[i % 2], (STONE, MACHINE)[i % 2], (SHELL, ROOF)[i % 2])
                            if i % 2 == 0:
                                pane(k, (-1.6, 1.3), (-1.6, -1.3), .7, 1.9, z + F * i + .1, z + F * i + 2.0, .07)
            for j in range(-6, 6):
                d = pitch * (j + (.5 if e_ > 0 else 1))
                ts = sorted(((e_ * (half + .4) - n[0] * d) / u[0], (e_ * 48.6 - n[0] * d) / u[0]))
                t0, t1 = max(ts[0], (-48.6 - n[1] * d) / u[1]), min(ts[1], (48.6 - n[1] * d) / u[1])
                if t1 - t0 > 9 and not k.far:
                    lamps_(k, (n[0] * d + u[0] * t0, n[1] * d + u[1] * t0), (n[0] * d + u[0] * t1, n[1] * d + u[1] * t1), .6, z + .3)
                    x = (e_ * half - n[0] * d) / u[0] + 17
                    if k.near and j % 2 and t0 < x < t1 - 4:
                        c = (n[0] * d + u[0] * x, n[1] * d + u[1] * x)
                        crossing(k, (c[0] - n[0] * 3.2, c[1] - n[1] * 3.2), (c[0] + n[0] * 3.2, c[1] + n[1] * 3.2), z + F * 2 + .4, 2.0)
        # The market street: two lines of light, booths between them, ribs of bronze over it.
        for g in (-3.7, 3.7) if not k.far else (0,):
            lamps_(k, (g, -48.8), (g, 48.8), .7, z + .3)
        if k.far:
            return
        for i in range(8):
            y = -43 + 12.2 * i
            with kept(k):
                stand(k, -1.7, 1.7, y - 3.4, y + 3.4, z, z + 3.4, (STONE, PLATES)[i % 2], (SHELL, ROOF)[i % 2])
                pane(k, (1.7, y - 3.4), (1.7, y + 3.4), .4, 6.4, z + .4, z + 2.7, .1, (UNDER, LAMP)[i % 2])
                pane(k, (-1.7, y + 3.4), (-1.7, y - 3.4), .4, 6.4, z + .4, z + 2.7, .1, (LAMP, UNDER)[i % 2])
            y += 6.1
            if y < 46:
                rib(k, [(-half - .6, y, z - .2), (-half + .2, y, z + 9), (-half * .45, y, z + 12.6), (half * .3, y, z + 13.4), (half * .85, y, z + 11), (half + .8, y, z + 7.5)], .8, (1.5, .9))
