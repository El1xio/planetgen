"""Style "verre", twelve towers more (sortes.py: tour11 to tour18, large5 to large8), with the words of
recettes_verre.py. The ones before are nearly all shafts of blue glass: these are petals, sails, ropes, arches, combs,
domes and hills, most of them pale. All stand on a wide foot and end in a fine head."""
import math
import random
from kit import BANDS, ENGINE, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, STOREYS, TAU, TRIM, WATER, grown, lerp, rect, ring, soft, turned
from mathutils import Vector
from recettes_neon import STALL, SUNK, TUBE, board, coded, laid, less, stand, tube
from recettes_verre import AMBER, CAST, FLOOD, HALL, HOUSE, ICE, LEAVES, POOL, TEAL, WHITE
from recettes_verre import aerial, ball, bed, bridge_to, cap_light, cooler, fins, grown_, hall, hem, inset, kerb, leafy, ledge_round, line, lit, one, oval_, pool, raw, rise, rod, sides, skin, slab_, steps_of, strip
from recettes_verre_quartiers import lawn, water
from recettes_verre_tours import head


# ---- Words ----

def plate_(k, grid, d, out, inn, edge=TRIM, shut=True):
    """A bent plate: its outer face through rows of points (from below up, each from left to right as one sees it), as
    thick as `d` says (row, column); another matter behind. shut: its edges too."""
    P = [[Vector(q) for q in row] for row in grid]
    n, m = len(P), len(P[0])
    thick = d if callable(d) else lambda i, j: d

    def back(i, j):
        a, b = P[i][min(j + 1, m - 1)] - P[i][max(j - 1, 0)], P[min(i + 1, n - 1)][j] - P[max(i - 1, 0)][j]
        return P[i][j] - a.cross(b).normalized() * thick(i, j)
    Q = [[back(i, j) for j in range(m)] for i in range(n)]
    mid, base = m // 2, (k.m @ Vector((0, 0, 0))).z
    up, at = [0.0], []
    for i in range(1, n):
        up.append(up[-1] + (P[i][mid] - P[i - 1][mid]).length)
    for row in P:
        u = [0.0]
        for a, b in zip(row, row[1:]):
            u.append(u[-1] + (b - a).length)
        at.append([x - u[mid] for x in u])
    v = [tuple(q) for S in (P, Q) for row in S for q in row]
    c = lambda s, i, j: s * n * m + i * m + j
    f = []
    for i in range(n - 1):
        for j in range(m - 1):
            q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
            for s, mat in ((0, out), (1, inn)):
                w = q if s == 0 else q[::-1]
                f.append((tuple(c(s, *e) for e in w), mat, 1, [(at[a][b], P[a][b].z + base if mat in STOREYS or mat == WATER else up[a]) for a, b in w]))
        if shut:
            f += [((c(1, i, 0), c(0, i, 0), c(0, i + 1, 0), c(1, i + 1, 0)), edge, 0, None), ((c(0, i + 1, m - 1), c(0, i, m - 1), c(1, i, m - 1), c(1, i + 1, m - 1)), edge, 0, None)]
    for j in range(m - 1) if shut else ():
        f += [((c(0, 0, j + 1), c(0, 0, j), c(1, 0, j), c(1, 0, j + 1)), edge, 0, None), ((c(0, n - 1, j), c(0, n - 1, j + 1), c(1, n - 1, j + 1), c(1, n - 1, j)), edge, 0, None)]
    raw(k, v, f)


def glow(k, lo, hi, what, which, cell=1.0):
    """Something lit between two lines of points, from left to right as one sees it."""
    m, u = len(lo), [0.0]
    for a, b in zip(lo, lo[1:]):
        u.append(u[-1] + math.dist(a, b))
    h = [math.dist(a, b) for a, b in zip(lo, hi)]
    raw(k, [*lo, *hi], [((j, j + 1, m + j + 1, m + j), ENGINE, 1, coded(what * 17 + which, [(u[j] / cell, 0), (u[j + 1] / cell, 0), (u[j + 1] / cell, h[j + 1] / cell), (u[j] / cell, h[j] / cell)])) for j in range(m - 1)])


def bush(k, x, y, z, h, r):
    """A tree as one sees it from the next tower: its crown alone."""
    if k.far:
        return
    w = h * r.uniform(.34, .46)
    k.lathe([(0, z - .1), (w, z + h * .42), (w * .72, z + h * .78), (0, z + h)] if k.near and h > 8 else [(0, z), (w, z + h * .52), (0, z + h)], k.by(5, 3, 3), TRIM, (x, y), turn=r.uniform(0, 1))
    leafy(k)


def foot(k, at, z, r, t, hue, wall=PLATES, green=9.0):
    """What a tower stands on, among the roofs: its outline by the height, piers down its walls, lit halls under its
    eaves, a rail of glass, trees along it."""
    rise(k, at, (0, z), [wall], ROOF, t)
    if k.far:
        return
    o = at(z)
    n = len(o)
    with laid(k):
        hem(k, grown(o, .4), z - .5, k.by(.2, .3, .4), hue)
        if not k.near:
            return
        kerb(k, o, z, 1.2, .3, WATER)
        for i in range(n):
            a, b = Vector(o[i]), Vector(o[(i + 1) % n])
            l = (b - a).length
            if l < 8:
                continue
            hall(k, tuple(a.lerp(b, .05)), tuple(a.lerp(b, .95)), z - 10, 8.4, i, .25, False)
            with k.wall(a, b):
                k.box(0, l, z - 1.4, z - .9, -SUNK, 1.5, HULL)
                less(k, 0)
                for j in range(m := max(1, round(l / 14))):
                    k.box(l * (j + .5) / m - .8, l * (j + .5) / m + .8, z * .35, z - 1.4, -SUNK - .8, 1.2, CAST)
                    less(k, 0)
            for j in range(int(l / green)):
                c = a.lerp(b, (j + .5) / int(l / green)) * .955
                bush(k, c.x, c.y, z, r.uniform(5, 8), r)


def garden(k, o, z, r, n=4, tall=(4, 7), reach=.6):
    """Grass on a roof or a terrace of any shape that bulges, a few trees on it."""
    if k.far:
        return
    lawn(k, o, z + .45)
    c = sum((Vector(q) for q in o), Vector((0, 0))) / len(o)
    for i in range(n if k.near else 0):
        q = c.lerp(Vector(o[(i * len(o)) // max(n, 1)]).lerp(Vector(o[(i * len(o)) // max(n, 1) - 1]), r.random()), reach * r.uniform(.8, 1.15))
        bush(k, q.x, q.y, z + .4, r.uniform(*tall), r)


def block(k, o, z0, z1, mats, top=ROOF):
    """A house on any plan, no bottom to it; mats: one matter, or one to each of its sides."""
    n = len(o)
    mats = [mats] * n if not isinstance(mats, (list, tuple)) else mats
    v = [(*q, z) for z in (z0, z1) for q in o]
    k.put(v, [((i, (i + 1) % n, n + (i + 1) % n, n + i), mats[i], 0, None) for i in range(n)] + [(tuple(range(n, 2 * n)), top, 0, None)] + [(tuple(reversed(range(n))), TRIM, 0, None)])
    less(k, -1)


def home(k, q, z0, z1, wall, r, hue=None, how=None):
    """A house in a quarter of the sky, for few triangles. how: sills, fins, bays; on its roof a garden, a pool or plant."""
    o = rect(*q)
    block(k, o, z0, z1, wall)
    if hue is not None and not k.far:
        hem(k, grown(o, .3), z1 - .3, k.by(.16, .3, .4), hue)
    if not k.near:
        return
    how = how or r.choice(("sills", "fins", "bays"))
    kerb(k, o, z1, 1.2, .35, CAST)
    if how == "sills":
        for z in range(int(z0) + 8, int(z1) - 3, 8 if z1 - z0 < 70 else 12):
            ledge_round(k, o, z + .1, .8, .4, HULL)
    for j, (a, b) in enumerate(sides(q)):
        l = math.dist(a, b)
        if how == "fins":
            fins(k, a, b, z0, z1 + 1.6, l / max(2, round(l / 5)), .7, .25, HULL)
        elif how == "bays" and l > 9:
            with k.wall(a, b):
                for i in range(m := int(l / 6)):
                    u = l * (i + .5) / m
                    k.box(u - 1.7, u + 1.7, z0 + 6, z1 - 3 - 4 * r.randrange(3), -SUNK, 1.3, (BANDS, STONE, HULL)[(i + j) % 3], TRIM)
                    less(k, 0)
    i, what = inset(q, 1.6), r.random()
    if what < .5:
        garden(k, rect(*i), z1, r, 3)
    elif what < .7 and min(i[1] - i[0], i[3] - i[2]) > 9:
        pool(k, i, z1, r)
    else:
        cooler(k, lerp(i[0], i[1], .3), lerp(i[2], i[3], .4), z1, 1.3)
        stand(k, lerp(i[0], i[1], .5), i[1], lerp(i[2], i[3], .3), i[3], z1, z1 + 4, (MACHINE, STONE)[r.randrange(2)], ROOF)


def hoops(k, at, zs, out=.8, h=.5, mat=HULL):
    """Sills round a tower at these heights."""
    for z in zs:
        ledge_round(k, at(z), z, out, h, mat)


# ---- Eight towers ----

def tour11(k, p, s):
    """A bud as high as the clouds: six tiers of six petals, white and pointed, each tier rising out of the clefts of the
    one below; where they part one sees the glass within; the last six stand open round a lamp."""
    r, t, m = random.Random(s * 23 + 1), 940.0, 6
    R = lambda z: lerp(56, 6, max(0, (z - 58) / 822) ** .62)
    foot(k, lambda z: ring(0, 0, lerp(83, 77, z / 54), k.by(16, 12, 6), .1), 54, r, t, AMBER)
    tiers = [(56, 318), (176, 462), (318, 600), (462, 726), (598, 834), (720, 914)]
    n = k.by(16, 12, 6)
    core = lambda z, d=0.0: ring(0, 0, R(z) + d, n, .2)
    with laid(k):
        zs = steps_of(50, 868, k.by(12, 7, 2))
        skin(k, [(core(z), z) for z in zs], WATER, TRIM, TRIM, True)
        if not k.far:
            # A round house at its foot, half in the petals.
            skin(k, [(ring(0, 0, 66, n, .2), 53.9), (ring(0, 0, 64, n, .2), 70)], BANDS, ROOF, TRIM, True)
            hem(k, ring(0, 0, 64.6, n, .2), 70, k.by(.2, .3, .4), WHITE)
        for i, (z0, z1) in enumerate(tiers):
            rows, cols = k.by(6, 3, 2), k.by(4, 2, 1)

            def way(f, e, d=0.0):
                z = lerp(z0, z1, f)
                w = PI / m * .965 * max(0, 1 - f ** 2.5) ** .72 + .012
                # (It goes straight up while the shaft within draws in.)
                q = (R(z0) + 1.9) * lerp(1, .84, f ** 1.5) + d
                a = (j + .5 * (i % 2)) * TAU / m + e * w
                # (Its middle stands out like the keel of a boat.)
                q *= 1 + .05 * (1 - abs(e)) * (1 - f)
                return (q * math.cos(a), q * math.sin(a), z)
            fs = [1 - (1 - x / rows) ** 1.25 for x in range(rows + 1)]
            for j in range(m):
                grid = [[way(f, lerp(-1, 1, c / cols)) for c in range(cols + 1)] for f in fs]
                plate_(k, grid, lambda a, b: lerp(1.5, .5, a / rows), (SHELL, STONE)[i % 2], TRIM, HULL, k.near)
                if k.far:
                    less(k, *[x for x in range(rows * cols * 2) if x % 2])
                    continue
                if k.near or j % 3 == i % 3:
                    for e in (-1, 1):
                        line(k, [way(f, e, .25) for f in fs], k.by(.34, .6, .8), AMBER)
                if k.near:
                    rod(k, [way(f, 0, .2) for f in fs], .42, HULL, 3)
            if not k.far and i:
                # Where a tier begins: a walk round the shaft, planted.
                ledge_round(k, core(z0), z0, 1.4, 1.1)
        if k.far:
            return
        for z in range(96, 860, k.by(32, 999, 999)):
            ledge_round(k, core(z), z, .7, .6)
        cap_light(k, ring(0, 0, 5.2, 8, .2), 868, 18, FLOOD, HULL, 3)
        aerial(k, 0, 0, 886, 50, r, 0)
        for i in range(k.by(7, 0, 0)):
            a = i * TAU / 7
            x, y = 71 * math.cos(a), 71 * math.sin(a)
            pool(k, (x - 4, x + 4, y - 3, y + 3), 54, r) if i % 3 == 0 else bush(k, x, y, 54, 8, r)


def tour12(k, p, s):
    """Four sails set round one mast, bellied by a wind from nowhere: outside white and full of small windows, inside
    sheer glass; the lines that hold them come down from the masthead."""
    r, t = random.Random(s * 23 + 2), 640.0
    foot(k, lambda z: ring(0, 0, lerp(104, 99, z / 48), k.by(20, 12, 8), .1), 48, r, t, WHITE)
    sails = [(.35, 606, 88), (.35 + PI / 2, 486, 84), (.35 + PI, 380, 78), (.35 + 1.5 * PI, 280, 70)]
    with laid(k):
        k.lathe([(10, 47), (6.5, 330), (3, 612), (0, 622)], k.by(12, 6, 4), HULL, flags=(1,))
        for i, (a, h, L) in enumerate(sails):
            rows, cols = k.by(14, 6, 3), k.by(8, 4, 2)
            c, q = math.cos(a), math.sin(a)

            def way(f, u, d=0.0):
                x = 4 + (L * (1 - f ** 1.75) ** .80 + 1.2) * u
                y = -(L * .30 * (1 - .75 * f) + 1) * math.sin(PI * min(1, u * .94 + .03)) - 1.5 - d
                e = .18 * f
                x, y = x * math.cos(e) - y * math.sin(e), x * math.sin(e) + y * math.cos(e)
                return (x * c - y * q, x * q + y * c, lerp(46, h, f))
            fs = [1 - (1 - x / rows) ** 1.3 for x in range(rows + 1)]
            grid = [[way(f, u) for u in steps_of(0, 1, cols)] for f in fs]
            deep = lambda x, y: lerp(14, 2.2, fs[x]) * lerp(1, .32, y / cols)
            plate_(k, grid, deep, (STONE, SHELL)[i % 2], WATER, HULL, not k.far)
            leech = [way(f, 1.004, .2) for f in fs]
            if k.far:
                strip(k, leech, (c, q, 0), 2.4, WHITE)
                continue
            line(k, leech, k.by(.5, .8, 1), WHITE)
            if k.near:
                P = [[Vector(v) for v in row] for row in grid]
                for f in steps_of(.04, .96, 21 - 3 * i):
                    # Battens: a gallery round the belly, storey over storey.
                    rod(k, [way(f, u, .8) for u in steps_of(.02, .99, 8)], .85, HULL, 3)
                for x in range(1, rows - 1):
                    for g in (0, .5):
                        # Sills on the glass within.
                        pts = []
                        for y in range(0, cols + 1, 2):
                            v, w = P[x][y].lerp(P[x + 1][y], g), P[x][min(y + 1, cols)] - P[x][max(y - 1, 0)]
                            pts.append(tuple(v - w.cross(P[x + 1][y] - P[x][y]).normalized() * (lerp(deep(x, y), deep(x + 1, y), g) + .3)))
                        rod(k, pts, .45, TRIM, 3)
                for f in (.10, .34, .56):
                    # Gardens behind glass, four storeys high, in the hollow of the sail.
                    x = max(1, min(rows - 2, next(e for e in range(rows) if fs[e + 1] > f)))
                    lo, hi = [], []
                    for y in range(6, 0, -1):
                        n = (P[x][y + 1] - P[x][y - 1]).cross(P[x + 1][y] - P[x][y]).normalized()
                        g = min(.45, 15 / (P[x + 1][y] - P[x][y]).length)
                        lo.append(tuple(P[x][y] - n * (deep(x, y) + .7)))
                        hi.append(tuple(P[x][y].lerp(P[x + 1][y], g) - n * (deep(x, y) + .7)))
                    glow(k, lo, hi, STALL, HALL + i)
            for f in (.30, .62, .86) if k.near else (.5,):
                rod(k, [way(f, 1), (0, 0, min(616, lerp(46, h, f) + 170))], .22, TRIM, 3)
        if k.far:
            return
        cap_light(k, ring(0, 0, 4.4, 8), 596, 14, FLOOD, HULL, 3)
        aerial(k, 0, 0, 620, 18, r, 0)
        for z in range(110, 590, k.by(60, 240, 999)):
            k.lathe([(8.6 - z / 110, z), (12.5 - z / 75, z + 1), (12.5 - z / 75, z + 5), (8.6 - z / 110, z + 6)], k.by(12, 6, 4), [TRIM, WATER, TRIM])
        for i in range(k.by(12, 4, 0)):
            a = (i + .5) * TAU / k.by(12, 4, 1)
            x, y = 84 * math.cos(a), 84 * math.sin(a)
            bed(k, (x - 6, x + 6, y - 4, y + 4), 48, r, .6, 0) if i % 3 else pool(k, (x - 7, x + 7, y - 5, y + 5), 48, r)


def tour13(k, p, s):
    """A rope: three round houses wound about one another from the street to the clouds, one white, one of clear glass,
    one of stone; in the furrows between them gardens, and a line of light that winds with them."""
    r, t = random.Random(s * 23 + 3), 700.0
    foot(k, lambda z: turned(soft(0, 0, lerp(166, 160, z / 58), lerp(166, 160, z / 58), 60, k.by(5, 3, 1)), .3), 58, r, t, AMBER)
    d = lambda z: lerp(34, 10, (z / t) ** .85)
    q = lambda z: lerp(28.6, 8.2, (z / t) ** .85)
    turn = lambda z: z * TAU * 1.15 / 640
    hs, n = (640, 574, 500), k.by(14, 9, 5)
    with laid(k):
        for i, h in enumerate(hs):
            mid = lambda z: (d(z) * math.cos(i * TAU / 3 + turn(z)), d(z) * math.sin(i * TAU / 3 + turn(z)))
            at = lambda z, e=0.0: ring(*mid(z), q(z) + e, n, i * TAU / 3 + turn(z))
            zs = steps_of(52, h + 12 * k.far, k.by(30 - 2 * i, 13, 4))
            wall = (SHELL, WATER, STONE)[i]
            skin(k, [(at(z), z) for z in zs], wall, TRIM, TRIM, True)
            if k.far:
                less(k, -2)
                continue
            c, a = Vector(mid(h)), i * TAU / 3 + turn(h)
            head(k, at(h), h, lambda o: h + 1 + q(h) * (1.3 + 1.1 * ((o[0] - c.x) * math.cos(a) + (o[1] - c.y) * math.sin(a)) / q(h)), WATER, (WHITE, AMBER, HOUSE)[i], k.by(.35, .6, 1))
            for z in range(74, h - 6, k.by((16, 24, 12)[i], 96, 999)):
                ledge_round(k, at(z), z, .8, .5, (HULL, TRIM, HULL)[i])
            for j in range(k.by((7, 0, 0)[i], 0, 0)):
                rod(k, [(*at(z, .2)[2 * j], z) for z in zs], .4, HULL, 3)
        for i in range(3):
            # The light in the furrow.
            zs = steps_of(60, (504, 580, 506)[i], k.by(30, 9, 5))
            pts = [((d(z) * .5 + q(z) * .42) * math.cos((i + .5) * TAU / 3 + turn(z)), (d(z) * .5 + q(z) * .42) * math.sin((i + .5) * TAU / 3 + turn(z)), z) for z in zs]
            if not k.far:
                line(k, pts, k.by(.55, .8, 1), AMBER)
        if k.far:
            return
        for z in range(112, 500, k.by(48, 128, 999)):
            # A garden in each furrow.
            R = d(z) * .5 + q(z) * .86
            ledge_round(k, ring(0, 0, R, k.by(12, 6, 6), turn(z)), z, .1, 1.4, HULL)
            for i in range(3 if k.near else 0):
                a = (i + .5) * TAU / 3 + turn(z)
                for e in (-.13, .13):
                    bush(k, (R - 2.6) * math.cos(a + e), (R - 2.6) * math.sin(a + e), z + .6, r.uniform(5, 8), r)
        c = Vector((d(640) * math.cos(turn(640)), d(640) * math.sin(turn(640))))
        aerial(k, c.x, c.y, 655, 40, r, 3)
        for i in range(k.by(9, 0, 0)):
            a = i * TAU / 9
            x, y = 67 * math.cos(a), 67 * math.sin(a)
            pool(k, (x - 5, x + 5, y - 5, y + 5), 58, r) if i % 4 == 0 else bed(k, (x - 5, x + 5, y - 4, y + 4), 58, r, .6, 0)


def tour14(k, p, s):
    """Three white keels sweep in from the street and go up side by side to meet round a lamp; between them hang six
    houses of glass one over the other, and under each a garden the wind goes right through; strings from keel to keel."""
    r, t = random.Random(s * 23 + 4), 980.0
    R = lambda z: 40 * math.exp(-max(z, 0) / 200) + 26 * (1 - .56 * z / 900)
    foot(k, lambda z: ring(0, 0, 64, k.by(12, 9, 6), .26), 44, r, t, TEAL)
    arm = lambda j, R_: (R_ * math.cos(j * TAU / 3 + .3), R_ * math.sin(j * TAU / 3 + .3))

    def at(z, deep=.34):
        out, m = [], k.by(4, 2, 2)
        for j in range(3):
            a, b, c = Vector(arm(j, R(z) * .93)), Vector(arm(j + 1, R(z) * .93)), Vector(arm(j + .5, R(z) * deep))
            out += [tuple(a * (1 - u) ** 2 + c * 2 * u * (1 - u) + b * u * u) for u in [x / m for x in range(m)]]
        return out
    houses = [(40, 180, SHELL), (216, 344, STONE), (376, 500, SHELL), (530, 650, PLATES), (676, 780, STONE), (802, 872, SHELL)]
    with laid(k):
        for i, (z0, z1, wall) in enumerate(houses):
            zs = (z0, z1) if k.far else (z0, 75, 120, z1) if i == 0 else (z0, (z0 + z1) / 2, z1)
            skin(k, [(at(z), z) for z in zs], wall, ROOF, TRIM)
            if k.far:
                less(k, -1, -2)
                continue
            if i == 0:
                continue
            # The garden under it: a floor from keel to keel, trees, the stair, a ceiling of light.
            a, b = houses[i - 1][1], z0
            o = [arm(j, R(a) * .97) for j in range(3)]
            o = [q for j in range(3) for q in (tuple(Vector(o[j]).lerp(Vector(o[j - 1]), .1)), tuple(Vector(o[j]).lerp(Vector(o[(j + 1) % 3]), .1)))]
            k.prism(o, a - .1, a + 1.3, HULL, ROOF, HULL)
            hem(k, grown(o, .2), a + .2, k.by(.3, .5, .6), WHITE)
            skin(k, [(ring(0, 0, R(a) * .17, k.by(8, 5, 4)), a + 1), (ring(0, 0, R(a) * .17, k.by(8, 5, 4)), b + .2)], HULL, TRIM, TRIM)
            c = grown_(at(b), -1.2)
            k.put([(*q, b - .5) for q in c] + [(*q, b + .1) for q in c], [((e, (e + 1) % len(c), len(c) + (e + 1) % len(c), len(c) + e), TRIM, 0, None) for e in range(len(c))] + [(tuple(reversed(range(len(c)))), TRIM, 0, None), (tuple(range(len(c), 2 * len(c))), TRIM, 0, None)])
            less(k, -1)
            lit(k, (WHITE, AMBER)[i % 2])
            for z in (z0 + .4, z1 - .2):
                slab_(k, grown_(at(z), 1.5), z - .6, z + .6, HULL)
            if k.near:
                kerb(k, o, a + 1.3, 1.2, .3, WATER)
                for j in range(12):
                    u = Vector(o[(2 * (j // 4) + 1) % 6]).lerp(Vector(o[(2 * (j // 4) + 2) % 6]), (j % 4 + .7) / 4.4) * (.90 if j % 2 else .68)
                    bush(k, u.x, u.y, a + 1.2, lerp(11, 6.5, i / 5) * r.uniform(.8, 1.1), r)
        zk = [38, 60, 85, 120, 170, 240, 340, 480, 640, 780, 880, 925, 966] if not k.far else [38, 120, 340, 880, 966]
        reach = lambda z: R(z) if z < 880 else lerp(R(880), 1.6, ((z - 880) / 86) ** 1.5)
        for j in range(3):
            w = lambda z: lerp(6.4, 2.2, (z / 966) ** .7) * k.by(1, 1, 1.15)
            prof = [(reach(z) * .66, reach(z) + 3 * (1 - z / 1100), z) for z in zk]
            with k.at(turn=j * TAU / 3 + .3):
                # (Thin at its edge, like that of a boat.)
                k.loft([([(a, -w(z) / 2), (b, 0), (a, w(z) / 2)] if k.far else [(a, -w(z) / 2), (b, -w(z) * .22), (b, w(z) * .22), (a, w(z) / 2)], z) for a, b, z in prof], HULL, HULL, HULL)
                less(k, -2)
                if k.far:
                    strip(k, [(b + .3, 0, z) for _, b, z in prof[1:4]], (1, 0, 0), 2.2, TEAL)
                    continue
                line(k, [(b + .3, 0, z) for _, b, z in prof], k.by(.4, .7, 1), TEAL)
                for z in range(64, 868, 24) if k.near else ():
                    # Rungs up its inner edge, a cabin of the lift on one in three.
                    q = R(z) * .66
                    k.box(q - 1.4, q + .5, -w(z) * .7, w(z) * .7, z, z + (5 if z % 72 == 16 else 1), HULL)
        if k.far:
            return k.box(-.5, .5, -.5, .5, 870, 976, TRIM)
        for z0, z1, wall in houses:
            for z in range(int(z0) + 10, int(z1) - 6, k.by(9, 60, 999)):
                if z > 50:
                    slab_(k, grown_(at(z), 1.0), z - .35, z + .35, HULL)
        for j in range(3 if k.near else 0):
            for z in range(70, 850, 13):
                # The strings, slack side and taut side.
                a, b = Vector(arm(j, R(z) * .96)), Vector(arm(j + 1, R(min(z + 46, 868)) * .96))
                rod(k, [(*a, z), (*b, min(z + 46, 868))], .2, TRIM, 3)
        ball(k, 0, 0, 902, 6, 0)
        k.lathe([(8, 871), (8, 888), (3, 896)], 8, [WATER, HULL], top=TRIM)
        k.lathe([(1.0, 906), (.4, 976)], 4, TRIM)


def tour15(k, p, s):
    """Three houses bent like bows, one through the other, crossed under one crown: people live from foot to foot, on
    balconies; under them the wind, a lift on a thread, and a hall of glass like a bubble."""
    r, t = random.Random(s * 23 + 5), 420.0
    z0 = 46
    foot(k, lambda z: ring(0, 0, lerp(69.5, 67, z / z0), k.by(18, 12, 6), .1), z0, r, t, HOUSE)
    bows = [(.2, 404, 64, 366, 43, 24, 13, PIERS), (.2 + PI / 3, 336, 61, 301, 41, 22, 12, STONE), (.2 + 2 * PI / 3, 270, 58, 238, 39, 20, 11, PIERS)]
    with laid(k):
        for i, (a, H, L, Hi, Li, w0, w1, wall) in enumerate(bows):
            deep = lambda z: lerp(w0, w1, min(1, z / H)) / 2
            with k.at(turn=a):
                n = k.by(22, 10, 6)
                us = [math.copysign(abs(x) ** .8, x) * .955 for x in steps_of(-1, 1, n)]
                P = [((L * u, H * (1 - u * u)), (Li * u, Hi * (1 - u * u))) for u in us]
                v, f, long = [], [], 0.0
                for (x, z), (xi, zi) in P:
                    w, wi = deep(z), deep(zi)
                    v += [(x, -w, z), (xi, -wi, zi), (xi, wi, zi), (x, w, z)]
                for j in range(n):
                    b, c = 4 * j, 4 * j + 4
                    d = math.dist(P[j][0], P[j + 1][0])
                    # Its two sides, its back, its belly.
                    f.append(((b, b + 1, c + 1, c), wall, 1, [(v[e][0], v[e][2]) for e in (b, b + 1, c + 1, c)]))
                    f.append(((b + 2, b + 3, c + 3, c + 2), wall, 1, [(-v[e][0], v[e][2]) for e in (b + 2, b + 3, c + 3, c + 2)]))
                    f.append(((b + 3, b, c, c + 3), SHELL, 1, [(v[b + 3][1], long), (v[b][1], long), (v[c][1], long + d), (v[c + 3][1], long + d)]))
                    f.append(((b + 1, b + 2, c + 2, c + 1), SHELL if k.far else HULL, 1, [(v[b + 1][1], long), (v[b + 2][1], long), (v[c + 2][1], long + d), (v[c + 1][1], long + d)]))
                    long += d
                raw(k, v, f)
                if k.far:
                    if i == 0:
                        strip(k, [(x * 1.01, 0, z + 1) for (x, z), _ in P[2:5]], (0, 0, 1), 3, WHITE)
                    continue
                for e in (-1, 1):
                    line(k, [(x * 1.004, e * (deep(z) + .1), z + .3) for (x, z), _ in P], k.by(.32, .5, 1), HOUSE)
                if not k.near:
                    continue
                for z in range(58, H - 10, 8):
                    # Balconies on both fronts, a hedge here and there.
                    x, xi = L * math.sqrt(1 - z / H), Li * math.sqrt(1 - z / Hi) if z < Hi else 0
                    w = deep(z)
                    for lo, hi in ((xi + .6, x - .6), (-x + .6, -xi - .6)) if xi > 1.2 else ((-x + .6, x - .6),):
                        k.box(lo, hi, -w - 1.7, w + 1.7, z - .25, z + .25, CAST)
                        for e in (-1, 1):
                            if r.random() < .55 and hi - lo > 6:
                                b = r.uniform(4, min(12, hi - lo - 1))
                                c = r.uniform(lo, hi - b)
                                k.box(c, c + b, *sorted((e * (w + .7), e * (w + 1.9))), z + .2, z + 1.8, TRIM)
                                less(k, 0)
                                leafy(k)
                for z in range(76, H - 4, 12):
                    # Up its back a stair of gardens, a step to three storeys.
                    x, w = L * math.sqrt(1 - z / H), deep(z)
                    for e in (-1, 1):
                        k.box(*sorted((e * (x - 1.5), e * (x + 2.2))), -w * .86, w * .86, z - 1, z + .8, HULL)
                        less(k, 0)
                        for b in (-.5, .45) if w > 7 else (.1,):
                            bush(k, e * (x + .7), b * w, z + .7, r.uniform(3.4, 5.4), r)
        if k.far:
            return k.lathe([(27, z0 - 1), (17, z0 + 22), (0, z0 + 28)], 5, WATER)
        # The bubble, the thread, its cabins.
        n = k.by(20, 10, 6)
        prof = [(30 * math.cos(x), z0 - .1 + 33 * math.sin(x)) for x in steps_of(0, PI / 2 * .96, k.by(6, 4, 2))]
        k.lathe(prof, n, [WATER, SHELL], top=TRIM)
        less(k, -2)
        for q, z in prof[:-1]:
            hem(k, ring(0, 0, q + .15, n), z + .3, k.by(.18, .3, .4), WHITE) if k.near or z < 60 else None
        tube(k, (0, 0, 78), (0, 0, 239), k.by(.4, .7, 1), WHITE)
        for z in k.by((104, 150, 206), (150,), ()):
            k.lathe([(1, z - 4), (3, z - 2), (3, z + 2), (1, z + 4)], 8, [TRIM, WATER, TRIM], top=TRIM)
            hem(k, ring(0, 0, 3.1, 8), z - 2, .2, HOUSE)
        cap_light(k, ring(0, 0, 5.4, 8, .2), 402, 7, FLOOD, HULL, 3)
        aerial(k, 0, 0, 409, 10, r, 0)
        for i in range(k.by(12, 0, 0)):
            a = i * TAU / 12 + .46
            x, y = 47 * math.cos(a), 47 * math.sin(a)
            i % 2 and bush(k, x, y, z0, 8, r) or i % 4 == 0 and pool(k, (x - 5, x + 5, y - 4, y + 4), z0, r)


def tour16(k, p, s):
    """A comb: a round house whose whole front is cells of six sides, white and deep, some of glass, some lit, some
    planted; its walls go on past the last floor, and there one sees the sky through them."""
    r, t = random.Random(s * 23 + 6), 480.0
    foot(k, lambda z: ring(0, 0, lerp(74.5, 71, z / 50), 6, .2), 50, r, t, AMBER)
    R = lambda z: 59 * (1 - .75 * min(1, max(0, (z - 50) / 420)) ** 1.8)
    m, last, open_ = k.by(12, 7, 8), 470, 404
    if k.far:
        with laid(k):
            zs = [49, 190, 310, 404, 470]
            skin(k, [(ring(0, 0, R(z), m), z) for z in zs], [SHELL, STONE, SHELL, HULL], TRIM, TRIM)
            for j, z in enumerate((92, 144, 194, 242, 288, 331, 371)):
                for i in range(4 if j < 4 else 2):
                    # A few great cells, dark on white.
                    w = R(z) * .30
                    with k.at(turn=PI / 8 + (2 * i * (1 if j < 4 else 2) + j) * PI / 4):
                        raw(k, [(R(z + h) * math.cos(PI / 8) + 1.2, u, z + h) for u, h in ((w * math.cos(PI / 2 + x * PI / 3), w * math.sin(PI / 2 + x * PI / 3)) for x in range(6))], [(tuple(range(6)), WATER, 0, None)])
        return
    # The heights where the cells of one row end and those of the next begin.
    A, B = [51.0], []
    while A[-1] < last:
        h = TAU * R(A[-1]) / m / math.sqrt(3)
        B.append(A[-1] + h / 2)
        A.append(B[-1] + h)
    f = (last - A[0]) / (B[-1] - A[0])
    A, B = [51 + (z - 51) * f for z in A], [51 + (z - 51) * f for z in B]
    way = lambda a, z, d: ((R(z) + d) * math.cos(a), (R(z) + d) * math.sin(a), z)
    n = k.by(24, 12, 8)
    with laid(k):
        skin(k, [(ring(0, 0, R(z) - 3.4, n), z) for z in steps_of(49, open_, k.by(8, 4, 3))], PLATES, ROOF, TRIM, True)
        for j in range(len(B) - 1):
            for i in range(m):
                a = (i + .5 * (j % 2)) * TAU / m
                w = PI / m
                h = [(0, A[j]), (w, B[j]), (w, A[j + 1]), (0, B[j + 1]), (-w, A[j + 1]), (-w, B[j])]
                c = (A[j] + B[j + 1]) / 2
                sky = c > open_ + 6
                if j == len(B) - 2 and i % 2:
                    continue
                g = .74
                O = [way(a + x, z, 2.2) for x, z in h]
                I = [way(a + x * g, c + (z - c) * g, 2.2) for x, z in h]
                J = [way(a + x * g, c + (z - c) * g, -2.0) for x, z in h]
                e = range(6)
                f = [((x, (x + 1) % 6, 6 + (x + 1) % 6, 6 + x), SHELL if not k.near else HULL, 0, None) for x in e]
                if k.near:
                    f += [((6 + x, 6 + (x + 1) % 6, 12 + (x + 1) % 6, 12 + x), HULL, 0, None) for x in e]
                v = O + I + J
                if sky:
                    if k.near:
                        v += [way(a + x, z, -2.0) for x, z in h]
                        f += [((12 + x, 12 + (x + 1) % 6, 18 + (x + 1) % 6, 18 + x), HULL, 0, None) for x in e]
                    raw(k, v, f)
                    if j > len(B) - 5 and k.near:
                        line(k, [*I, I[0]], k.by(.22, .5, .6), AMBER)
                    continue
                q, d = r.random(), 12 if k.near else 6
                uv = [((x * g) * R(z), c + (z - c) * g) for x, z in h]
                if q < .56:
                    f.append((tuple(d + x for x in e), WATER, 1, uv))
                elif q < .68:
                    f.append((tuple(d + x for x in e), SHELL, 1, uv))
                else:
                    what, which = (STALL, HALL + (i + 3 * j) % 8) if q < .90 else (TUBE, LEAVES) if q < .97 else (TUBE, AMBER)
                    lo = (min(u for u, _ in uv), min(z for _, z in uv))
                    f.append((tuple(d + x for x in e), ENGINE, 1, coded(what * 17 + which, [(u - lo[0], z - lo[1]) for u, z in uv])))
                raw(k, v, f)
                if k.near and .68 < q < .97 and R(c) > 26:
                    if q < .82:
                        line(k, [*(Vector(x) * 1.0 for x in I), Vector(I[0])], .28, (AMBER, WHITE)[j % 2])
                    x, y, z = way(a, A[j] + (c - A[j]) * .52, -.6)
                    bush(k, x, y, z, R(c) * .13, r)
                elif k.near and q < .56 and R(c) > 20:
                    # A floor across it.
                    with k.at(turn=a):
                        k.box(R(c) - 2.4, R(c) + 1.2, -R(c) * w * g * .98, R(c) * w * g * .98, c - .4, c + .4, HULL)
                        less(k, 0, 3)
        garden(k, ring(0, 0, R(open_) - 4, 12), open_, r, 8, (6, 11), .7)
        k.lathe([(5, open_ - 1), (4, open_ + 22), (2.5, open_ + 26)], 8, [WATER, HULL], top=TRIM)
        aerial(k, 0, 0, open_ + 26, 48, r, 3)
        for i in range(k.by(6, 0, 0)):
            a = i * PI / 3 + .2
            bed(k, (65 * math.cos(a) - 3, 65 * math.cos(a) + 3, 65 * math.sin(a) - 3, 65 * math.sin(a) + 3), 50, r, .6, 0)


def tour17(k, p, s):
    """A nest of six eggs: domes as high as towers, pressed one against the other, no two with the same shell: white
    lozenges, slats, clear glass in hoops of gold, homes in steps, one all green."""
    r, t = random.Random(s * 23 + 7), 300.0
    foot(k, lambda z: oval_((0, 0), lerp(109, 106, z / 40), lerp(104, 100, z / 40), k.by(22, 12, 8)), 40, r, t, WHITE)
    # (x, y, R, head, which shell)
    eggs = [(-24, -16, 60, 288, "net"), (48, -36, 44, 206, "slats"), (28, 48, 47, 238, "gold"), (-52, 48, 40, 160, "steps"), (84, 22, 22, 112, "green"), (-82, -42, 20, 96, "light")]
    body = lambda f: max(0, 1 - f ** 2.15) ** .60
    with laid(k):
        for i, (x, y, R, h, how) in enumerate(eggs):
            m, n = k.by(10, 5, 3 if R > 50 else 2), k.by(22 if R > 30 else 14, 11, 6 if R > 50 else 5 if R > 30 else 4)
            fs = [.985 * math.sin(PI / 2 * e / m) ** 1.08 for e in range(m + 1)]
            prof = [(R * body(f), lerp(39, h, f)) for f in fs]
            at = lambda z: R * body((z - 39) / (h - 39))
            wall = dict(net=[SHELL] * max(1, m - 3) + [WATER], slats=BANDS, gold=WATER, steps=PIERS, green=SHELL, light=HULL)[how]
            if how != "steps" or k.far:
                k.lathe(prof, n, wall, (x, y), top=TRIM)
                less(k, -2)
            if how == "green" and k.near:
                less(k, -1)
                leafy(k)
            if k.far:
                continue
            if how == "net":
                for e in range(k.by(11, 6, 0)):
                    a = e * TAU / k.by(11, 6, 1)
                    rod(k, [(x + (q + .3) * math.cos(a), y + (q + .3) * math.sin(a), z) for q, z in prof], k.by(.7, 1, 1), HULL, 3)
                for z in k.by((66, 96, 128, 160, 190, 218, 244, 264), (120, 210), ()):
                    ledge_round(k, ring(x, y, at(z), n), z, 1.0, .8, HULL)
                for z in k.by((219, 245, 265), (219,), ()):
                    hem(k, ring(x, y, at(z) + 1.2, n), z, k.by(.25, .5, 1), WHITE)
            elif how == "slats":
                for z in range(48, h - 5, k.by(8, 48, 999)):
                    ledge_round(k, ring(x, y, at(z), 16 if k.near else n), z, 1.8, .7, HULL)
            elif how == "gold":
                # Hoops of light, all of them aslant.
                g = k.by(20, 10, 4)
                for e in range(k.by(13, 3, 0)):
                    zc, pts = lerp(62, h - 26, e / k.by(12, 2, 1)), []
                    for c in range(g + 1):
                        a = c * TAU / g
                        z = max(42, min(h - 5, zc + .34 * at(zc) * math.cos(a - .9)))
                        pts.append((x + (at(z) + .5) * math.cos(a), y + (at(z) + .5) * math.sin(a), z))
                    line(k, pts, .4, AMBER) if e % 2 == 0 or not k.near else rod(k, pts, .55, HULL, 3)
            elif how == "steps":
                q = k.by(10, 5, 3)
                for c in range(q):
                    za, zb = lerp(39, h, c / q), lerp(39, h, (c + 1) / q)
                    e, u = at(lerp(za, zb, .55)), at(lerp(za, zb, 1.55)) if c < q - 1 else 0
                    k.lathe([(e, za), (e, zb)], k.by(16, 10, 8), PIERS, (x, y), top=ROOF)
                    less(k, -2)
                    if k.near:
                        for z in (za + .2, (za + zb) / 2):
                            ledge_round(k, ring(x, y, e, 16), z, 1.5, .4, CAST)
                        for b in range(7 if e - u > 1.5 else 0):
                            a = r.uniform(0, TAU)
                            bush(k, x + (e - 1) * math.cos(a), y + (e - 1) * math.sin(a), zb, r.uniform(4, 6), r)
            else:
                for e in range(k.by(7, 0, 0)):
                    a = e * TAU / 7
                    rod(k, [(x + (q + .2) * math.cos(a), y + (q + .2) * math.sin(a), z) for q, z in prof], .5, HULL, 3)
                for z in range(56, h - 8, k.by(13, 60, 999)):
                    hem(k, ring(x, y, at(z) + .3, n), z, k.by(.25, .4, .5), (WHITE, HOUSE)[i % 2])
            q = prof[-1]
            k.lathe([(q[0] + 1.2, q[1] - 1), (q[0] + 1.2, q[1] + 1.4), (q[0] * .4, q[1] + 3)], 10, [HULL, TRIM], (x, y), top=TRIM)
            less(k, -2)
        if k.far:
            return
        aerial(k, -24, -16, 288, 10, r, 0)
        for (a, b, z) in ((0, 1, 118), (0, 2, 140), (0, 3, 100)):
            u, v = Vector(eggs[a][:2]), Vector(eggs[b][:2])
            bridge_to(k, tuple(u.lerp(v, .3)), tuple(u.lerp(v, .8)), z, 6, 5, WHITE)
        for i in range(k.by(16, 6, 0)):
            a = i * TAU / k.by(16, 6, 1) + .1
            x, y = 95 * math.cos(a), 90 * math.sin(a)
            if min(math.dist((x, y), e[:2]) - e[2] for e in eggs) > 5:
                pool(k, (x - 6, x + 6, y - 4, y + 4), 40, r) if i % 3 == 0 else bed(k, (x - 5, x + 5, y - 4, y + 4), 40, r, .6, 2)


def tour18(k, p, s):
    """A hill cut in slices like bread: nine thin houses side by side, a cleft full of gold light between every two; each
    comes down to the south in gardens and falls away to the north in one long curve."""
    r, t = random.Random(s * 23 + 8), 360.0
    z0 = 42
    foot(k, lambda z: soft(0, 0, lerp(238, 234, z / z0), lerp(222, 216, z / z0), 60, k.by(5, 3, 1)), z0, r, t, AMBER)
    hs = [122, 202, 290, 350, 330, 268, 214, 148, 98]
    walls = [PIERS, STONE, WATER, STONE, SHELL, PIERS, WATER, STONE, PIERS]
    with laid(k):
        for i, h in enumerate(hs):
            x, w = (i - 4) * 24.6, 8.2
            Y = 100 * math.sqrt(1 - (x / 132) ** 2)
            south, north = lambda f: -Y * (1 - .92 * f ** 1.25), lambda f: Y * (1 - .66 * f ** 2.3)
            m = k.by(round((h - z0) / 17), max(2, round((h - z0) / 34)), 3 if h > 340 else 2 if h > 200 else 1)
            pts = []
            for j in range(m):
                a, b = z0 - .1 + (h - z0) * j / m, z0 - .1 + (h - z0) * (j + 1) / m
                f = (j + (.5 if not k.near else .25)) / m
                y0, y1 = south(f), north(f)
                block(k, rect(x - w, x + w, y0, y1), a, b, walls[i])
                pts += [(x, y0 - .4, a), (x, y0 - .4, b)]
                if k.far:
                    continue
                y2 = south((j + 1.25) / m) if j < m - 1 else y0 + 14
                if not k.near:
                    lawn(k, rect(x - w + 1, x + w - 1, y0 + 1, y2), b + .4)
                    continue
                # On the step a garden; before its rooms a balcony; to the north sills.
                k.box(x - w - .5, x + w + .5, y0 - 1.6, y0 + 1, b - .3, b + .9, HULL)
                lawn(k, rect(x - w + .7, x + w - .7, y0 + 1, y2 + .4), b + .4)
                k.box(x - w, x + w, y0 - 1.5, y0 + .5, (a + b) / 2 - .2, (a + b) / 2 + .7, CAST)
                less(k, 0)
                k.box(x - w - .5, x + w + .5, y1 - .5, y1 + 1.0, b - .7, b + .1, HULL)
                for e in range(1 + j % 2):
                    bush(k, x + r.uniform(-w + 2, w - 2), lerp(y0 + 1.5, y2, r.uniform(.2, .8)), b + .2, r.uniform(3.5, 6), r)
                if (j + i) % 4 == 1:
                    with k.wall((x + w, y1), (x - w, y1)):
                        board(k, (1.2, a + .5, .4), (2 * w - 2.4, 0, 0), (0, b - a - 1.6, 0), STALL, HALL + (i + j) % 8, (2 * w - 2.4, b - a - 1.6), .1)
                        less(k, 1, 2, 3, 4, 5)
            if k.far:
                continue
            if i in (0, 2, 4, 6, 8):
                line(k, [(x - w - .3, y - .5, z) for _, y, z in pts], k.by(.28, .5, .6), HOUSE)
            y0, y1 = south((m - .75) / m), north((m - .75) / m)
            hem(k, rect(x - w - .3, x + w + .3, y0 - .3, y1 + .3), h + .1, k.by(.2, .3, .4), WHITE)
            if k.near:
                kerb(k, rect(x - w, x + w, y0, y1), h, 1.1, .3, CAST)
                for e in range(2):
                    y = lerp(y0 + 16, y1 - 8, e)
                    cooler(k, x, y, h, 1.4)
                    stand(k, x - 4, x + 4, y + 3, y + 7, h, h + 3 + e, STONE, ROOF)
            if h > 200:
                aerial(k, x, y1 - 3, h + .1, r.uniform(6, 9), r, 2)
        for i in range(8):
            # The clefts.
            x, h = (i - 3.5) * 24.6, min(hs[i], hs[i + 1])
            if k.far:
                continue
            for y in k.by((-34, 6, 46), (-14, 40), ()):
                top = z0 + (h - z0) * (1 - abs(y / 118 if y < 0 else y / 230))
                tube(k, (x, y, z0), (x, y, top - 14), k.by(.7, 1.0, 1), AMBER)
            for e in range(k.by(2, 1, 0)):
                z = lerp(z0 + 14, h - 20, (e + .5) / k.by(2, 1, 1))
                y = r.uniform(4, 24)
                k.box(x - 4.4, x + 4.4, y - 2.4, y + 2.4, z, z + 4, WATER, ROOF)
                k.box(x - 4.4, x + 4.4, y - 2.8, y + 2.8, z - .5, z, HULL)


# ---- As wide as four blocks ----

def large5(k, p, s):
    """Four quarters one over the other: on each floor of the town streets, houses, gardens round one white trunk; the
    next floor stands on columns over their roofs, a little smaller, turned a little; over the last a cone of glass."""
    r, t = random.Random(s * 23 + 9), 700.0
    foot(k, lambda z: soft(0, 0, lerp(254, 246, z / 72), lerp(254, 246, z / 72), 62, k.by(4, 2, 1)), 72, r, t, WHITE, green=20)
    decks = [(72, 122, 0), (208, 96, .2), (330, 74, .5), (438, 54, .8), (532, 38, 1.1)]
    walls = (STONE, WATER, PIERS, SHELL, PIERS, BANDS, STONE, PLATES)
    n = k.by(16, 10, 6)
    with laid(k):
        if not k.far:
            k.lathe([(24, 71), (17, 330), (11, 533)], k.by(12, 8, 4), HULL)
            less(k, -1, -2)
        for i, (z, R, turn) in enumerate(decks):
            o = ring(0, 0, R, n, turn)
            if i:
                # The floor: its edge a street of shops behind glass, lit from under.
                if k.far:
                    skin(k, [(o, z - 9), (o, z)], HULL, ROOF, HULL)
                    less(k, -2)
                else:
                    skin(k, [(ring(0, 0, R - 5, n, turn), z - 11), (o, z - 8), (o, z)], [HULL, WATER], ROOF, HULL, True)
                if not k.far:
                    hem(k, ring(0, 0, R + .3, n, turn), z - 8.2, k.by(.4, .6, 1), (WHITE, AMBER)[i % 2])
                    hem(k, ring(0, 0, R + .3, n, turn), z, k.by(.25, .5, 1), WHITE)
                if k.near:
                    kerb(k, o, z, 1.3, .4, HULL)
                    glow(k, [(*q, z - 7.4) for q in [*ring(0, 0, R + .15, n, turn), ring(0, 0, R + .15, n, turn)[0]]], [(*q, z - .8) for q in [*ring(0, 0, R + .15, n, turn), ring(0, 0, R + .15, n, turn)[0]]], STALL, HALL + i)
            if i == 4:
                break
            z1, R1, _ = decks[i + 1]
            free = z1 - 12 - z
            for j in range(k.by(10, 5, 0)):
                # Columns that lean in.
                a = j * TAU / k.by(10, 5, 1) + turn
                rod(k, [(R1 * 1.07 * math.cos(a), R1 * 1.07 * math.sin(a), z), (R1 * .95 * math.cos(a + .12), R1 * .95 * math.sin(a + .12), z1 - 9)], lerp(2.3, 1.2, i / 3), HULL, k.by(6, 4, 3))
            m = (12, 9, 7, 5)[i]
            if k.far:
                for j in range(4 if i < 2 else 2):
                    a, u = j * (PI / 2 if i < 2 else PI) + .5 + turn, R * .56
                    with k.at(turn=a):
                        block(k, rect(u - R * .30, u + R * .32, -R * .36, R * .36), z, z + free * ((.96, .72, .9, .6) if i < 2 else (.96, .9))[j], walls[(i + 3 * j) % 8])
                continue
            for j in range(m):
                # Houses in a ring, gable to gable, a street between every two, one storey set on another here and there.
                a = (j + .5) * TAU / m + turn
                w = PI * R * .72 / m - (3.6, 3.2, 2.6, 2.2)[i]
                u0, u1 = R * .50, R * (.93 if j % 2 else .84)
                h = free * r.uniform(.42, .72) if j % 3 else free * .93
                with k.at(turn=a):
                    home(k, (u0, u1, -w, w), z - .1, z + h, walls[(3 * j + i) % 8], r, (None, WHITE, HOUSE)[j % 3])
                    if h < free * .7 and k.near:
                        q = (u0 + 2, lerp(u0, u1, .6), -w + 2, w - 2)
                        block(k, rect(*q), z + h, z + h + free * .2, walls[(3 * j + i + 4) % 8])
                        hem(k, grown(rect(*q), .2), z + h + free * .2, .2, WHITE)
            for j in range(m if k.near else 0):
                # Trees at the street ends; the ring street round the trunk is planted too.
                a = j * TAU / m + turn
                bush(k, R * .90 * math.cos(a), R * .90 * math.sin(a), z, r.uniform(7, 11), r)
                bush(k, R * .40 * math.cos(a), R * .40 * math.sin(a), z, r.uniform(6, 9), r)
        for j in range(4 if k.near else 0):
            # The corners of the lowest floor: a lawn, a basin, a low house.
            with k.at(turn=PI / 4 + j * PI / 2):
                lawn(k, ring(123, 0, 15, 8), 72.4)
                block(k, rect(117, 131, -5, 5), 71.9, 77 + 4 * (j % 2), (WATER, SHELL)[j % 2])
                hem(k, rect(116.7, 131.3, -5.3, 5.3), 77 + 4 * (j % 2), .2, AMBER)
                water(k, rect(104, 113, -8, 8), 72.6)
        # The cone.
        zs, m = steps_of(531, 676, k.by(8, 4, 2)), k.by(16, 10, 4)
        at = lambda z: ring(0, 0, 30 * (1 - ((z - 531) / 150) ** 1.25) + 1.6, m, .3)
        skin(k, [(at(z), z) for z in zs], SHELL, TRIM, TRIM, True)
        if k.far:
            return less(k, -1, -2)
        for j in range(0, m, 2):
            line(k, [(*grown(at(z), .3)[j], z) for z in zs], k.by(.4, .6, 1), WHITE)
        hoops(k, at, range(548, 660, k.by(12, 48, 99)), .8, .6)
        aerial(k, 0, 0, 676, 23, r, 0)


def large6(k, p, s):
    """A gorge: two banks of homes that come down in gardens to one river, storey by storey; outside a cliff of glass;
    water falls from step to step, bridges go over at three heights."""
    r, t = random.Random(s * 23 + 10), 380.0
    z0 = 46
    foot(k, lambda z: soft(0, 0, lerp(319, 313, z / z0), lerp(319, 313, z / z0), 34, k.by(3, 2, 1)), z0, r, t, TEAL, green=16)
    N = 9
    H = {1: [138, 206, 282, 348, 364, 334, 262, 190, 122], -1: [98, 142, 186, 238, 300, 318, 270, 202, 134]}
    bend = lambda x: 24 * math.sin(x / 62)
    inner = lambda x, z, e: bend(x) * max(0, 1 - (z - z0) / 260) + e * lerp(13, 116, max(0, (z - z0) / 330) ** .85)
    outer = lambda x, z, e: e * (154 - 26 * ((z - z0) / 330) - 26 * (x / 152) ** 4)
    X = lambda i: lerp(-152, 152, i / N)
    if k.far:
        with laid(k):
            for e in (1, -1):
                for g in range(3):
                    x0, x1 = X(3 * g), X(3 * g + 3)
                    top = sorted(H[e][3 * g: 3 * g + 3])[2 if g == 1 else 1] + 6
                    for j in range(3):
                        a, b = lerp(z0, top, j / 3), lerp(z0, top, (j + 1) / 3)
                        z = lerp(a, b, .5)
                        o = [(x0, inner(x0, z, e)), (x1, inner(x1, z, e)), (x1, outer(x1, z, e)), (x0, outer(x0, z, e))]
                        block(k, o if e > 0 else o[::-1], a, b, (PIERS, STONE, BANDS)[(g + j) % 3])
        return
    with laid(k):
        dz = k.by(20, 40, 99)
        for e in (1, -1):
            for i in range(N):
                h, x0, x1 = H[e][i], X(i), X(i + 1)
                m = round((h - z0) / dz)
                for j in range(m):
                    a, b = z0 - .1 + (h - z0) * j / m, z0 - .1 + (h - z0) * (j + 1) / m
                    z, zn = a + (b - a) * k.by(.2, .5, .5), b + (b - a) * k.by(.2, .5, .5)
                    y = lambda x, z_: inner(x, z_, e) + e * 3.4 * ((i * 7 + j * 3) % 3 - 1)
                    p0, p1, q1, q0 = (x0, y(x0, z)), (x1, y(x1, z)), (x1, outer(x1, z, e)), (x0, outer(x0, z, e))
                    in_, out = (PIERS, STONE, PIERS, BANDS)[(i + 2 * j) % 4], (WATER, PLATES, WATER)[i % 3]
                    o = [p0, p1, q1, q0]
                    block(k, o if e > 0 else o[::-1], a, b, [in_, STONE, out, STONE] if e > 0 else [out, STONE, in_, STONE])
                    if j == m - 1:
                        c = [q for q in ((x0 + 3, inner(x0, zn, e) + 7 * e), (x1 - 3, inner(x1, zn, e) + 7 * e), (x1 - 3, outer(x1, z, e) - 3 * e), (x0 + 3, outer(x0, z, e) - 3 * e))]
                        garden(k, c if e > 0 else c[::-1], b, r, 4, (5, 9))
                        hem(k, (o if e > 0 else o[::-1]), b, k.by(.25, .4, .5), WHITE)
                        # On the last roof a house or two of their own.
                        for u, w in ((.62, 5 + i % 3), (.84, 7 - i % 3)):
                            x, y_ = lerp(x0, x1, .5), lerp(inner(x0, zn, e), outer(x0, z, e), u)
                            stand(k, x - w, x + w, y_ - 6, y_ + 6, b, b + 5 + 4 * ((i + (u > .7)) % 2) if b < 355 else b + 5, (STONE, BANDS)[i % 2], ROOF)
                    g0, g1 = (x0 + .8, y(x0, zn) if j < m - 1 else 0), (x1 - .8, y(x1, zn) if j < m - 1 else 0)
                    if j < m - 1 and k.near:
                        deep = min(abs(g0[1] - p0[1]), abs(g1[1] - p1[1]))
                        if (g0[1] - p0[1]) * e > 1.5 and (g1[1] - p1[1]) * e > 1.5:
                            c = [(x0 + .8, p0[1] + e * .7), (x1 - .8, p1[1] + e * .7), g1, g0]
                            lawn(k, c if e > 0 else c[::-1], b + .4)
                            for u in (.25, .7) if deep > 7 else (.35,):
                                f = u + r.uniform(-.12, .12)
                                bush(k, lerp(x0, x1, f), lerp(lerp(p0[1], p1[1], f), lerp(g0[1], g1[1], f), .5), b + .2, r.uniform(4, 7), r)
                    if not k.near:
                        continue
                    # Its rail; a balcony half way up; a sill outside.
                    for z_, d0, d1, h_ in ((b - .3, -1.4, .7, 1.2), ((a + b) / 2 - .2, -1.6, .4, .9)):
                        c = [(x0 + .2, p0[1] + e * d0), (x1 - .2, p1[1] + e * d0), (x1 - .2, p1[1] + e * d1), (x0 + .2, p0[1] + e * d1)]
                        block(k, c if e > 0 else c[::-1], z_, z_ + h_, HULL if d1 > .5 else CAST, CAST)
                    c = [(x0, q0[1] - e * .5), (x1, q1[1] - e * .5), (x1, q1[1] + e * .9), (x0, q0[1] + e * .9)]
                    block(k, c if e > 0 else c[::-1], b - .8, b - .1, HULL, HULL)
        # The river, its banks lit; the falls.
        xs = steps_of(-154, 154, k.by(18, 9, 3))
        for a, b in zip(xs, xs[1:]):
            water(k, [(a, bend(a) - 8), (b, bend(b) - 8), (b, bend(b) + 8), (a, bend(a) + 8)], z0 + .5)
        for e in (-1, 1):
            line(k, [(x, bend(x) + e * 8.3, z0 + .7) for x in xs], k.by(.3, .5, .6), TEAL)
        for e, x, h in ((1, -62, 230), (1, 40, 300), (-1, 8, 200), (-1, 78, 170)):
            zs = steps_of(h, z0 + 2, k.by(8, 4, 2))
            for a, b in zip(zs, zs[1:]):
                y, y1 = inner(x, b, e) - e * 5.2, inner(x, a, e) - e * 5.2
                glow(k, [(x - 3 * e, y, b), (x + 3 * e, y, b)], [(x - 3 * e, y1, a), (x + 3 * e, y1, a)], TUBE, POOL)
        for x, z, w in ((-96, 96, 6), (-34, 150, 7), (22, 122, 6), (30, 214, 8), (74, 104, 6)) if k.near else ((-34, 150, 7), (30, 214, 8)):
            bridge_to(k, (x, inner(x, z, -1) - 6), (x + 6, inner(x, z, 1) + 6), z, w, 5, WHITE)
        for e in (1, -1):
            for i in range(N):
                # Up the cliff outside a line of light at every other joint; a mast or a lamp on the highest.
                if i % 2 and k.near:
                    h = min(H[e][i - 1], H[e][i])
                    tube(k, *((X(i), outer(X(i), z, e) + e * 1.1, z) for z in (z0, h)), .4, HOUSE)
                if H[e][i] == max(H[e]):
                    x = (X(i) + X(i + 1)) / 2
                    aerial(k, x, outer(x, H[e][i], e) - 8 * e, H[e][i], 7 if e < 0 else 13, r, 2)


def large7(k, p, s):
    """A town like a star: twenty houses on kites of ground, their prows turned outward, in three rings, each ring twice
    as high as the one before it; streets run in between them from all sides to the one in the middle."""
    r, t = random.Random(s * 23 + 11), 900.0
    z0 = 68
    foot(k, lambda z: ring(0, 0, lerp(139, 136, z / z0), k.by(16, 16, 8), PI / 16 if not k.far else 0), z0, r, t, WHITE, green=13)
    # (how many, first angle, inner point, shoulders, prow, half width, heights, walls)
    rings = [(8, PI / 8, 76, 103, 133, 35, (176, 238, 150, 214, 262, 186, 246, 162), (STONE, SHELL, PIERS, STONE, PIERS, SHELL, STONE, PIERS)),
             (8, 0, 33, 60, 89, 20.5, (436, 352, 486, 392, 526, 368, 458, 330), (WATER, STONE, SHELL, PLATES, WATER, SHELL, STONE, WATER)),
             (4, PI / 8, 3, 25, 45, 18.5, (694, 604, 752, 648), (SHELL, WATER, STONE, WATER))]
    with laid(k):
        for g, (n, a0, ri, rm, ro, w, hs, walls) in enumerate(rings):
            for i, h in enumerate(hs):
                a = a0 + i * TAU / n

                def at(z, d=0.0):
                    f = (z - z0) / (h - z0)
                    e, m = 1.2 * (1 - .4 * f), lerp(1, .74, f)
                    c = lerp(rm, rm * .95 - 2 * g, f)
                    o = [(c - (rm - ri) * m, 0), (c, -w * m), (c + (ro - rm) * m, -e), (c + (ro - rm) * m, e), (c, w * m)]
                    if k.far:
                        o = [o[0], o[1], (o[2][0], 0), o[4]] if g else [o[1], (o[2][0], 0), o[4]]
                    return grown(o, d) if d else o
                with k.at(turn=a):
                    zs = [z0 - .1, h] if k.far else [z0 - .1, lerp(z0, h, .5), h]
                    skin(k, [(at(z), z) for z in zs], walls[i], ROOF, TRIM)
                    if k.far:
                        less(k, -2)
                        continue
                    o = at(h)
                    lo, hi = o[0][0], o[2][0]
                    # Its head slopes to the prow.
                    head(k, o, h, lambda q: h + .6 + (12 + 9 * g) * (hi - q[0]) / (hi - lo), WATER if walls[i] != WATER else SHELL, (WHITE, HOUSE, AMBER)[g] if k.near else None, .3)
                    # The prow: a white blade, a line of light on it.
                    pts = [(at(z)[2][0], 0, z) for z in zs]
                    if k.near:
                        k.loft([(rect(x - 1, x + 2.2, -.7, .7), z) for x, _, z in pts], HULL, HULL)
                        less(k, -2)
                        for j in (1, 4):
                            rod(k, [(*at(z, .2)[j], z) for z in zs], .6, HULL, 4)
                    line(k, [(x + 2.6, 0, z) for x, _, z in pts[::k.by(1, 2, 1)]], k.by(.34, .8, .9), (WHITE, HOUSE, AMBER)[g])
                    step = (8, 13, 14)[g] if k.near else 100
                    for j in range(1, int((h - z0 - 2) / step) + (1 if k.near else 0)):
                        z = z0 + step * j
                        ledge_round(k, at(z), z, .9, .5, HULL if (i + g) % 3 else TRIM)
                    if not k.near:
                        continue
                    for j in range(1 + g):
                        # Winter gardens in its shoulders, where the street is narrowest.
                        z = lerp(z0, h, (j + 1) / (2 + g)) // step * step
                        for b in (1, 3):
                            u, v = Vector(at(z, .5)[b]), Vector(at(z, .5)[b + 1])
                            hall(k, tuple(u.lerp(v, .08)), tuple(u.lerp(v, .92)), z + .6, 12, i + j, .5, False)
                    if g == 0:
                        for b in (-1, 1):
                            bush(k, ro - 4, b * 14, z0, r.uniform(7, 11), r)
                            bush(k, ro - 16, b * 24, z0, r.uniform(7, 11), r)
        # The one in the middle.
        at = lambda z: ring(0, 0, lerp(17, 6.5, (z - z0) / 790), k.by(8, 8, 4), PI / 8)
        zs = steps_of(z0 - .2, 850, k.by(6, 4, 1))
        skin(k, [(at(z), z) for z in zs], [WATER, SHELL] if not k.far else WATER, TRIM, TRIM)
        less(k, -2)
        if k.far:
            return k.loft([(ring(0, 0, 4, 3), 849), (ring(0, 0, .6, 3), 894)], TRIM)
        hoops(k, at, range(600, 845, k.by(10, 80, 999)), .9, .5)
        cap_light(k, ring(0, 0, 6, 8, PI / 8), 850, 20, FLOOD, HULL, 3)
        k.lathe([(5, 870), (1, 884), (.3, 898)], 6, HULL)
        for i in range(8):
            # Over each street a bridge, from roof to wall.
            a, h = i * PI / 4, min(rings[0][6][i], rings[0][6][i - 1]) - 30
            with k.at(turn=a):
                bridge_to(k, (103, -30), (103, 30), h, 5, 4.4, AMBER) if k.near and i % 2 == 0 else None
                k.near and pool(k, (112, 126, -6, 6), z0, r)


def large8(k, p, s):
    """A stair for giants: twelve round houses in a ring round a lake, each a head higher than the one before it, no two
    dressed alike; from roof to roof one goes up from garden to garden, or by the white ramp that winds inside."""
    r, t = random.Random(s * 23 + 12), 540.0
    z0 = 58
    foot(k, lambda z: ring(0, 0, lerp(149, 146, z / z0), k.by(24, 14, 8), .1), z0, r, t, HOUSE, green=13)
    hs = [104, 132, 164, 198, 234, 272, 312, 352, 392, 434, 476, 516]
    Rs = [lerp(24, 31, i / 11) for i in range(12)]
    full, a, places = sum(2 * R + 1.5 for R in Rs) + 16, .4, []
    for R in Rs:
        a += (R + .75) / full * TAU
        places.append((a, (145 - R)))
        a += (R + .75) / full * TAU
    how = ("sills", "net", "homes", "rings", "slats", "stone")
    with laid(k):
        for i, ((a, d), R, full_) in enumerate(zip(places, Rs, hs)):
            # (The taller ones end in a narrower house, a garden round its foot.)
            h = full_ if i < k.by(4, 4, 9) else z0 + 4 * round((full_ - z0) * .84 / 4)
            x, y, what = d * math.cos(a), d * math.sin(a), how[i % 6]
            n = k.by(14, 8, 5)
            q = lambda z: R * lerp(1, .72, (z - z0) / 460)
            at = lambda z, e=0.0: ring(x, y, q(z) + e, n, a)
            wall = dict(sills=STONE, net=SHELL, homes=PIERS, rings=WATER, slats=BANDS, stone=STONE)[what]
            zs = [z0 - .1, h] if not k.near else steps_of(z0 - .1, h, 3)
            skin(k, [(at(z), z) for z in zs], wall, ROOF, TRIM, True)
            less(k, -2)
            if h < full_:
                top = lambda z: ring(x, y, q(h) * lerp(.70, .62, (z - h) / (full_ - h)), n, a)
                skin(k, [(top(z), z) for z in (h - .1, full_)], (WATER, SHELL, STONE)[i % 3], ROOF, TRIM, True)
                less(k, -2)
                if k.near:
                    hem(k, grown(top(full_), .4), full_, k.by(.25, .5, .6), (WHITE, HOUSE, AMBER)[i % 3])
                    if i < 11:
                        garden(k, grown(top(full_), -1), full_, r, 4, (5, 8), .6)
                if k.near:
                    kerb(k, top(full_), full_, 1.2, .4, HULL)
                    for z in range(h + 12, full_ - 4, 12):
                        ledge_round(k, top(z), z, .9, .6, HULL)
            if k.far:
                continue
            if i < 11 or h < full_:
                garden(k, at(h, -1), h, r, 7, (5, 9), .84)
            if k.near or i % 2:
                hem(k, at(h, .5), h, k.by(.25, .6, .6), (WHITE, HOUSE, AMBER)[i % 3])
            if not k.near:
                for z in range(z0 + 60, h - 20, 130):
                    ledge_round(k, at(z), z, .9, .8, HULL)
                continue
            kerb(k, at(h), h, 1.3, .4, HULL)
            step = dict(sills=24, net=48, homes=24, rings=40, slats=20, stone=40)[what]
            for j in range(1, int((h - z0 - 3) / step) + 1):
                z = z0 + step * j
                ledge_round(k, at(z), z, dict(slats=1.9, homes=1.6).get(what, .9), .6, CAST if what == "homes" else HULL)
                if what == "rings":
                    hem(k, at(z, 1.0), z, .26, (ICE, AMBER)[j % 2])
                if what == "homes" and j % 2:
                    e = r.randrange(n)
                    u, v = at(z, 1.2)[e], at(z, 1.2)[(e + 1) % n]
                    k.bar((*u, z + .9), (*v, z + .9), 1.0, 1.4, TRIM)
                    leafy(k)
            if what in ("net", "stone"):
                for e in range(0, n, 2 if what == "net" else 1):
                    rod(k, [(*at(z, .3)[e], z) for z in (z0, h + 1.5)], .55 if what == "net" else .4, HULL, 3)
            if i % 3 == 1:
                z = z0 + (h - z0) * .6 // step * step + .6
                b, c = at(z, .5), at(z + 14, .5)
                glow(k, [(*u, z) for u in [*b, b[0]]], [(*u, z + 14) for u in [*c, c[0]]], STALL, HALL + i % 8)
            if i < 11:
                # The way up to the next roof.
                b, e = places[i + 1]
                u, v = Vector((x, y)), Vector((e * math.cos(b), e * math.sin(b)))
                w = (v - u).normalized()
                k.bar((*(u + w * q(h) * .5), full_ + .4), (*(v - w * Rs[i + 1] * .4), full_ + 13), 3.4, .7, HULL)
        (a, d) = places[-1]
        x, y = d * math.cos(a), d * math.sin(a)
        if k.far:
            return
        cap_light(k, ring(x, y, 12.5, k.by(16, 10, 6), a), 516, 11, FLOOD, HULL, 4)
        k.lathe([(12.9, 527), (3, 532)], k.by(16, 10, 6), HULL, (x, y), top=TRIM)
        aerial(k, x, y, 531.6, 8, r, 0)
        # The ramp: once round the lake, up to the seventh roof.
        m, a0 = k.by(44, 16, 4), places[0][0] + .15
        top = lambda f: lerp(z0 + 2, 300, f)
        pts = [(80 * math.cos(a0 + 5.0 * f), 80 * math.sin(a0 + 5.0 * f), top(f)) for f in steps_of(0, 1, m)]
        for u, v in zip(pts, pts[1:]):
            c, e = Vector(u[:2]), Vector(v[:2])
            o = [tuple(c), tuple(e), tuple(e * .89), tuple(c * .89)]
            q = [(*c, u[2]), (*e, v[2]), (*(e * .89), v[2]), (*(c * .89), u[2])]
            w = [(*b[:2], b[2] - 1.6) for b in q]
            k.put([*w, *q], [((0, 1, 5, 4), HULL, 0, None), ((2, 3, 7, 6), HULL, 0, None), ((4, 5, 6, 7), CAST, 0, None), ((3, 2, 1, 0), HULL, 0, None)])
        line(k, [(x * .885, y * .885, z - .8) for x, y, z in pts], k.by(.35, .6, 1), AMBER)
        for i in range(2, m, k.by(3, 5, 9)):
            x, y, z = pts[i]
            rod(k, [(x * .945, y * .945, z0), (x * .945, y * .945, z - 1.4)], .55, HULL, k.by(5, 3, 3))
            k.near and bush(k, x * .975, y * .975, z, 4.5, r)
        # The lake.
        o = ring(0, 0, 58, k.by(20, 12, 8))
        water(k, o, z0 + .5)
        hem(k, ring(0, 0, 58.4, k.by(20, 12, 8)), z0 + .6, k.by(.3, .5, .6), TEAL)
        k.lathe([(17, z0 + .3), (15, z0 + 9), (8, z0 + 14)], k.by(14, 8, 6), [WATER, SHELL], top=SHELL)
        for i in range(k.by(16, 0, 0)):
            a = i * TAU / 16
            bush(k, 63.5 * math.cos(a), 63.5 * math.sin(a), z0, r.uniform(6, 10), r)
