"""Style "acier": eight towers more and four as wide as several blocks, none of them a blade: tubes, stars, cages, twisted shafts,
an arch, discs, a crater, hoods; a sheaf, a winding stair, four legs, a bud. See recettes_acier.py."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, grown, lerp, rect, ring, soft
from mathutils import Matrix, Vector
from recettes_neon import STALL, TUBE, coded, laid, less, stand
from recettes_verre import hem, leafy, line, lit, raw, rod, sheet, strip
from recettes_acier import AMBER, FLOOD, HALL, ICE, ROSE, TEAL, VIOLET, WARM, at_z, bay, beacon, crown, glare, hull, kept, mass, mast_, pips, root, shaft, slot, spot, storey, through
from recettes_acier_quartiers import afar, drum_, lump, tank_


# ---- Words: round and curved things ----

def on(R, a, z=None):
    """A place on a circle."""
    return (R * math.cos(a), R * math.sin(a)) if z is None else (R * math.cos(a), R * math.sin(a), z)


def bent(knots):
    """A number that changes with the height, straight between some heights."""
    def f(z):
        for (z0, a), (z1, b) in zip(knots, knots[1:]):
            if z <= z1:
                break
        return lerp(a, b, min(max((z - z0) / (z1 - z0), 0), 1))
    return f


def stem(k, r, tall, hs, R, n, wall, plain=False, **a):
    """A round shaft that carries all the rest: plated near, plain from further off."""
    if k.near and not plain:
        return mass(k, r, [(z, ring(0, 0, R(z), n)) for z in hs], tall, wall=wall, **a)
    k.cap = tall
    with k.heap("body"):
        k.lathe([(R(0), -.35 * tall)] + [(R(z), z) for z in hs], n, [UNDER, wall], top=ROOF, flags=(0,))


def bulk(k, r, knots, wall=PIERS, **a):
    """One mass of many: plated near, plain from further off."""
    if k.near:
        return mass(k, r, knots, wall=wall, **a)
    with kept(k):
        hull(k, [at_z(o, z) for z, o in knots], wall, ROOF, TRIM)
        less(k, -2)
    return through(knots), tuple(z for z, _ in knots)


def ribbon(k, pts, outs, w, which):
    """A line of light, flat, along any curve; outs: the way it looks at each point."""
    p, v, f = [Vector(q) for q in pts], [], []
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized().cross(Vector(outs[i]).normalized()) * (w / 2)
        v += [tuple(q + d), tuple(q - d)]
    for i in range(len(p) - 1):
        f.append(((2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3), ENGINE, 1, coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)])))
    with kept(k):
        raw(k, v, f)


def belt(k, R, z, w, which, n):
    """A line of light, flat, round a drum."""
    a = [TAU * i / n for i in range(n + 1)]
    ribbon(k, [on(R, q, z) for q in a], [on(1, q, 0) for q in a], w, which)


def skin(k, rows, mat, inside, inward=False):
    """A sheet through rows of points that looks away from a place (or towards it). mat: one, or said by row and column."""
    n, v, f = len(rows[0]), [tuple(p) for l in rows for p in l], []
    m = Vector(inside)
    for i in range(len(rows) - 1):
        for j in range(n - 1):
            c = [i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j]
            c = [q for e, q in enumerate(c) if math.dist(v[q], v[c[e - 1]]) > .01]
            if len(c) < 3:
                continue
            a, b, d = (Vector(v[q]) for q in c[:3])
            if ((b - a).cross(d - a).dot(a - m) < 0) != inward:
                c.reverse()
            f.append((tuple(c), mat(i, j) if callable(mat) else mat, 0, None))
    raw(k, v, f)


def vane(k, a, prof, w, mat, c=(0.0, 0.0), edge=None):
    """A blade that stands out from a middle at an angle: (from, to, height), the lowest first; w: its thickness, one or one
    to each height. edge: a line of light down its outer side."""
    w = w if isinstance(w, (list, tuple)) else [w] * len(prof)
    with k.at(*c, 0, a):
        with kept(k):
            hull(k, [at_z(rect(r0, r1, -e / 2, e / 2), z) for (r0, r1, z), e in zip(prof, w)], mat)
            less(k, -2, *(4 * b + 3 for b in range(len(prof) - 1)))
        if edge is not None:
            ribbon(k, [(r1 + .12, 0, z) for _, r1, z in prof], [(1, 0, 0)] * len(prof), k.by(.8, 1.2, 2.2), edge)


def gallery(k, o, z, h=4.0, which=HALL, out=.12, posts=True, some=None):
    """A storey lit all round an outline, posts at its corners."""
    for j in some if some is not None else range(len(o)):
        a, b = spot(o, j, 0, out), spot(o, j, 1, out)
        l = math.dist(a, b)
        with k.wall(a, b):
            with kept(k):
                sheet(k, (0, z, 0), (l, 0, 0), (0, h, 0), STALL, which, (l, h))
            if k.near and posts:
                k.box(-.3, .3, z - .1, z + h + .1, -.5, .5, TRIM)
                less(k, 0, 2, 4)


def yard(k, m, R0, R1, z, r, high=(3, 12), squash=1.0, skip=()):
    """What lies on a round deck: plant, huts, tanks, one to each slice of it."""
    m = k.by(m, m // 3, 0)
    for i in range(m):
        q, a = r.random(), TAU * (i + r.uniform(.3, .7)) / m
        if any(abs((a - b + PI) % TAU - PI) < d for b, d in skip):
            continue
        d, w = (R1 - R0) * r.uniform(.45, .85), TAU * R0 / m * r.uniform(.25, .42)
        c, h = R0 + (R1 - R0) * .5, r.uniform(*high)
        x, y = on(c, a)
        with k.at(x, y * squash, z, a):
            if q < .22:
                R = min(d, 2 * w) * .45
                k.lathe([(R, -.05), (R, h), (R * .5, h + R * .4)], k.by(10, 6, 4), [STONE if i % 2 else HULL, TRIM], top=TRIM, flags=(0,))
                less(k, -2)
                continue
            stand(k, -d / 2, d / 2, -w, w, 0, h, (PLATES, SHELL, STONE, MACHINE, PIERS)[i % 5], ROOF)
            if k.near:
                stand(k, -d * .3, d * .2, -w * .6, w * .3, h, h + r.uniform(.8, 2.4), MACHINE, TRIM)
                if q > .6:
                    strip(k, [(-d * .4, -w - .06, h * .6), (d * .4, -w - .06, h * .6)], (0, -1, 0), .9, (WARM, ICE, AMBER)[i % 3])


# ---- Towers ----

def tour11(k, p, s):
    """The telescope, a relay for the whole quarter: six tubes drawn one out of another, a collar with its jacks and a floor of light
    at every mouth; eight curved stays hold the lowest."""
    r, t = random.Random(s * 71 + 3), 940.0
    T = [(54, 52, 0, 236), (43.5, 42, 236, 424), (34, 32.8, 424, 584), (25.5, 24.5, 584, 712), (17.6, 16.8, 712, 814), (10.8, 10, 814, 890)]
    M = (PIERS, SHELL, STONE, PLATES, SHELL, STONE)
    if k.far:
        with k.heap("body"):
            afar(k, t, ring(0, 0, 80, 7), 88)
            for i, (R0, R1, z0, z1) in enumerate(T):
                lump(k, ring(0, 0, 70 if i == 0 else R0, 6), max(z0, 76), ring(0, 0, R1, 6), z1, M[i], TRIM)
        with laid(k):
            for _, R1, _, z1 in T[:4]:
                a, b = on(R1 * .9, -2.0), on(R1 * .9, -.6)
                strip(k, [(*a, z1 + 4), (*b, z1 + 4)], (.3, -1, 0), 7, FLOOD)
            mast_(k, 0, 0, 889, 49, r)
        return
    n = k.by(28, 12, 6)
    at, zs = mass(k, r, [(0, ring(0, 0, 54, n)), (236, ring(0, 0, 52, n))], t, wide=(3, 7), step=.8, files=.12, mats=(None, STONE, PLATES), over=1.1)
    with laid(k):
        for i, (R0, R1, z0, z1) in enumerate(T):
            R = lambda z: lerp(R0, R1, (z - z0) / (z1 - z0))
            m = max(12, n - 2 * i) if k.near else (12, 12, 10, 8, 8, 6)[i]
            if i:
                with kept(k):
                    k.lathe([(R0, z0 - .5), (R1, z1)], m, M[i], flags=(0,))
                    less(k, -2)
                # Its ribs, or its guides.
                q = k.by((0, 21, 12, 14, 10, 6)[i], 4 if i < 4 else 0, 0)
                for e in range(q):
                    a = TAU * (e + .5) / q
                    k.bar(on(R0 + .1, a, z0 + 14), on(R1 + .1, a, z1 - 10), 1.5 if i == 1 else .9, 2.0, (TRIM, PLATES, TRIM, STONE)[i % 4])
                    less(k, 0, 1)
                # Two storeys of windows round it, metal over and under them.
                for f, h in ((.34, 11), (.66, 7)):
                    z = lerp(z0, z1, f)
                    drum_(k, 0, 0, [(R(z) + .35, z), (R(z + h) + .35, z + h)], m, BANDS, TRIM)
                    for u in (z - 1.2, z + h) if k.near else ():
                        drum_(k, 0, 0, [(R(u) + 1.3, u), (R(u) + 1.3, u + 1.2)], m, TRIM, TRIM)
            if i == 5:
                break
            # The mouth: a collar, painted once; light over it where the next comes out; jacks.
            N = T[i + 1][0]
            with kept(k):
                k.lathe([(R1 + .1, z1 - 15), (R1 + 2.4, z1 - 11), (R1 + 2.4, z1 - 3), (R1 + .9, z1 + .3), (N + 2.6, z1 + .3), (N + 2.2, z1 - 2)], m, [TRIM, (STONE, PLATES)[i % 2], STONE, TRIM, ROOF], top=ROOF, flags=(0,))
                less(k, -2)
            drum_(k, 0, 0, [(R1 + 2.75, z1 - 8.6), (R1 + 2.75, z1 - 5.6)], m, HULL, TRIM)
            hem(k, ring(0, 0, R1 + 1.0, m), z1 - 14.4, k.by(.3, .6, 1), (AMBER, ICE)[i % 2])
            gallery(k, ring(0, 0, N + .3, m), z1 + .2, 8 - i * .8, HALL + i % 4)
            for e in range(k.by((12, 10, 9, 8, 6)[i], 5 if i < 3 else 0, 0)):
                with k.at(turn=TAU * (e + .5) / k.by((12, 10, 9, 8, 6)[i], 5, 1)):
                    k.box(N - .2, N + 4.6, -1.7, 1.7, z1 - 2, z1 + 17, MACHINE, TRIM)
                    less(k, 0)
                    if k.near:
                        k.box(N + 1.0, N + 3.0, -.6, .6, z1 + 17, z1 + 27, STONE)
                        less(k, 0)
                        k.box(N - .2, N + 3.6, -1.2, 1.2, z1 + 27, z1 + 28.6, TRIM)
        # Slots of white, never one over the other.
        for i, a, f0, f1 in ((0, -1.3, .55, .9), (1, -.5, .1, .92), (2, -2.0, .12, .9), (3, -.9, .12, .9), (1, 2.0, .1, .92), (3, 2.4, .12, .9), (0, 1.2, .5, .9)):
            R0, R1, z0, z1 = T[i]
            z = [lerp(z0, z1, f) for f in (f0, f1)]
            q = [on(lerp(R0, R1, f) + 2.4, a, u) for f, u in zip((f0, f1), z)]
            ribbon(k, q, [on(1, a, 0)] * 2, k.by(1.2, 1.6, 2), (FLOOD, ICE)[i % 2])
            for e in (-1, 1) if k.near else ():
                d = [Vector(on(e * 1.1, a + PI / 2, 0)) + Vector(on(-1.0, a, 0)) + Vector(v) for v in q]
                k.bar(d[0], d[1], .7, 4.4, TRIM)
                less(k, 0, 1)
        for i in range(8):
            vane(k, TAU * (i + .5) / 8, [(46, 79, 60), (46, 78, 100), (46, 67, 142), (46, 59.5, 190), (46, 55.5, 226)], [7, 6, 5, 4, 3], (STONE, PIERS)[i % 2], edge=(None, AMBER)[i % 2])
        # The head: six fins about an open mouth, what listens in it.
        k.lathe([(10, 889.8), (9.2, 893), (7.6, 893), (7.6, 889.9)], k.by(16, 8, 6), [STONE, TRIM, TRIM], top=ROOF, flags=(0,))
        hem(k, ring(0, 0, 7.2, k.by(12, 6, 6)), 892, k.by(.4, .6, 1), FLOOD)
        for i in range(k.by(6, 3, 0)):
            vane(k, TAU * i / k.by(6, 3, 1), [(7.8, 11.4, 872), (7.8, 10.8, 893), (7.6, 8.8, 912)], .8, STONE)
        for i in range(k.by(5, 0, 0)):
            mast_(k, *on(4.6, 1.3 * i), 890, 14 + 5 * i, r, 1, False)
        mast_(k, 0, 0, 889.5, 49, r, 3)
        root(k, ring(0, 0, 80, 12, PI / 12), r, 92)
        yard(k, 24, 60, 75, 92, r, skip=[(TAU * (i + .5) / 8, .07) for i in range(8)])
        for j in range(0, n, 2) if k.near else ():
            pips(k, at, j, 0, 1, 104, 220, r, 5)


def tour12(k, p, s):
    """The radiator, where the heat of a whole quarter goes out into the air: sixteen fins round a core, wide as a square at their foot and
    swept in like a trumpet's bell; half of them stop, the others go on to an open crown."""
    r, t = random.Random(s * 73 + 5), 640.0
    R = lambda z: 13.5 + 80 * math.exp(-(max(z, 90) - 90) / 132)
    C = lambda z: 5 + .52 * R(z)
    H = [58, 96, 124, 160, 210, 280, 380, 500, 596]
    if k.far:
        with k.heap("body"):
            afar(k, t, ring(0, 0, 98, 8), 86)
            for (z0, z1), m in zip(((84, 130), (129, 200), (199, 330), (329, 610)), (SHELL, STONE, PLATES, STONE)):
                lump(k, ring(0, 0, R(z0) * .84, 6), z0, ring(0, 0, R(z1) * .9, 6), z1, m, STONE)
        with laid(k):
            for i in range(6):
                vane(k, TAU * (i + .5) / 6, [(30, 90, 86), (10, R(200), 200), (6, 14, 632)], 4, (STONE, PIERS)[i % 2])
        return
    n = k.by(24, 12, 6)
    hs = [0, 96, 150, 220, 320, 460, 592]
    stem(k, r, t, hs, C, n, PLATES, wide=(3, 6), step=.6, files=.3, mats=(None, BANDS, STONE), over=0)
    with laid(k):
        for i in range(16):
            a = TAU * i / 16
            if i % 2 == 0:
                prof = [(C(z) - 2, R(z) + (3 if z < 100 else 0), z) for z in H] + [(9.6, 13.0, 618), (10.6, 11.4, 636)]
            else:
                prof = [(C(z) - 2, C(z) + (R(z) * .93 - C(z)) * min(1, (420 - z) / 120), z) for z in H[:7]] + [(C(412) - 2, C(412), 412)]
            hold = prof if k.near else [q for j, q in enumerate(prof) if j in (0, 1, 3, 5, 6, 7, 9)]
            vane(k, a, hold, [max(1.5, 4.6 - .0068 * q[2]) for q in hold], (STONE, PIERS, STONE, SHELL)[i % 4], edge=(FLOOD, None, None, None)[i % 4])
            if k.near:
                # Plates on its two cheeks, pipes that run up them.
                with k.at(turn=a):
                    for z0, z1 in ((100, 122), (126, 156), (164, 205), (214, 270), (290, 370)):
                        w = max(1.5, 4.6 - .0068 * z0) / 2
                        g = R if i % 2 == 0 else (lambda z: C(z) + (R(z) * .93 - C(z)) * min(1, (420 - z) / 120))
                        d = g(z1) - C(z0)
                        if d > 5:
                            f = r.uniform(.05, .3)
                            for e in (-1, 1):
                                k.box(C(z0) + d * f, C(z0) + d * r.uniform(.7, .94), *sorted((e * (w - .3), e * (w + .45))), z0, z1, (PLATES, STONE, PIERS, SHELL)[r.randrange(4)])
                                less(k, 0, 5 if e < 0 else 3)
                                if r.random() < .55:
                                    x, z = C(z0) + d * r.uniform(.2, .6), r.uniform(z0 + 2, z1 - 4)
                                    k.box(x, x + 1.4, *sorted((e * w, e * (w + .6))), z, z + 1.1, LAMP)
                                    less(k, 0, 1)
            # Between two of them the core shows its heat.
            b = a + PI / 16
            for z0, z1, w in ((100, 128, .62), (133, 176, .5), (182, 262, .5)):
                g = [on(C(z) * math.cos(PI / n) + .9, b, z) for z in (z0, z1)]
                u = Vector(on(1, b + PI / 2, 0)) * (TAU * C(z1) / 16 * w)
                l = u.length
                if i % 2 == 0 or z0 < 130:
                    with kept(k):
                        sheet(k, Vector(g[0]) - u / 2, u, Vector(g[1]) - Vector(g[0]), STALL, HALL + (i + int(z0)) % 4, (l, z1 - z0))
        # Collars that tie the fins, thinner and closer the higher they are.
        for i, z in enumerate((130, 179, 238, 300, 356, 408, 456, 500, 540, 576)):
            if k.near or i % 3 == 1:
                q = C(z) + (R(z) - C(z)) * .55
                k.hoop([(C(z) - 1, z), (q, z), (q, z + 2.4), (C(z) - 1, z + 2.4)], n, [TRIM, STONE, ROOF, TRIM])
                if k.near:
                    hem(k, ring(0, 0, q + .1, n), z + .5, .16, (AMBER, ICE)[i % 2])
        # The crown is open: a lit well between the last eight points.
        k.lathe([(C(592), 591.8), (C(592) + 1.4, 594), (C(592) + 1.4, 598), (C(592) - .4, 600), (C(592) - 1.6, 600), (C(592) - 2, 594)], n, [TRIM, STONE, STONE, TRIM, PLATES], top=ROOF, flags=(0,))
        q = C(592) - 3.4
        sheet(k, (-q * .7, -q * .7, 594.6), (1.4 * q, 0, 0), (0, 1.4 * q, 0), TUBE, FLOOD, (1, 1))
        mast_(k, 0, 0, 594, 45, r, 3)
        for i in range(8):
            beacon(k, *on(11, TAU * i / 8), 637, k.by(.4, .8, 1))
        root(k, ring(0, 0, 99, 16), r, 95, which=ICE)
        yard(k, 32, 64, 92, 95, r, (2, 7), skip=[(TAU * i / 16, .035) for i in range(16)])


def tour13(k, p, s):
    """The cage: a lattice of steel with six sides, leaning in all the way up, open to the wind; in it, threaded on one thin shaft like beads,
    seven round houses with their windows lit."""
    r, t = random.Random(s * 79 + 7), 700.0
    R = bent([(60, 82), (190, 60), (350, 42), (520, 29), (650, 19)])
    D = [(104, 172), (190, 250), (268, 326), (344, 398), (416, 464), (482, 526), (544, 584)]
    if k.far:
        with k.heap("body"):
            afar(k, t, ring(0, 0, 80, 6), 90)
        with laid(k):
            lump(k, ring(0, 0, 13, 4), 89, ring(0, 0, 9, 4), 660, PIERS, TRIM)
            for (a, b), m in zip(((104, 172), (200, 300), (344, 440)), (BANDS, STONE, SHELL)):
                lump(k, ring(0, 0, R(b) * .66, 6), a, ring(0, 0, R(b) * .62, 6), b, m, STONE)
            for i in range(6):
                a = TAU * i / 6
                for z0, z1 in ((80, 350), (350, 655)):
                    k.bar(on(R(z0) - 1, a, z0), on(R(z1) - 1, a, z1), 5, 5, STONE)
                    less(k, 0, 1)
                    k.heaps[k.into][-1].hi[2] += 900
            mast_(k, 0, 0, 659, 40, r)
        return
    c = lambda z: 13 - 4.5 * z / 660
    stem(k, r, t, [0, 658], c, k.by(10, 6, 4), PIERS, wide=(3, 6), step=.5, files=.2, mats=(None, STONE), over=.5)
    with laid(k):
        L = [60.0]
        while L[-1] < 640:
            L.append(L[-1] + R(L[-1]) * k.by(1.2, 2.3, 3))
        L = [60 + (z - 60) * 592 / (L[-1] - 60) for z in L]
        for i, (z0, z1) in enumerate(zip(L, L[1:])):
            w = lerp(4.6, 1.9, (z0 - 60) / 590) * k.by(1, 1.25, 1)
            for j in range(6):
                a, b = TAU * j / 6, TAU * (j + 1) / 6
                with kept(k):
                    k.bar(on(R(z0), a, z0), on(R(z1), a, z1), w, w, STONE)
                    less(k, 0, 1)
                    k.bar(on(R(z1), a, z1), on(R(z1), b, z1), w * .7, w * .9, PLATES)
                    less(k, 0, 1)
                    m = [Vector(on(R(z), (a + b) / 2, 0)) * math.cos(PI / 6) for z in (z0, z1)]
                    # (Two that cross: one a hand before the other.)
                    for e, (u, v) in enumerate(((a, b), (b, a)) if k.near else ((a, b),)):
                        k.bar(Vector(on(R(z0), u, z0)) + m[0].normalized() * e * .5, Vector(on(R(z1), v, z1)) + m[1].normalized() * e * .5, w * .55, w * .55, TRIM if e else PIERS)
                        less(k, 0, 1)
                if k.near:
                    # The knot: a box of plates, a lamp on some.
                    x, y = on(R(z1), a)
                    k.box(x - w * .75, x + w * .75, y - w * .75, y + w * .75, z1 - w * .9, z1 + w * .9, PLATES if j % 2 else STONE)
                    if (i + j) % 3 == 0:
                        beacon(k, *on(R(z1) + w * 1.1, a), z1, .5, (WARM, AMBER)[j % 2])
                    if z0 < 330:
                        # A lesser lattice in the great one.
                        q = lerp(z0, z1, .5)
                        u, v = Vector(on(R(q), a, q)), Vector(on(R(q), b, q))
                        k.bar(u, v, w * .3, w * .3, TRIM)
                        less(k, 0, 1)
                        for f in (.25, .75):
                            k.bar(u.lerp(v, f), Vector(on(R(z1), a, z1)).lerp(Vector(on(R(z1), b, z1)), .5), w * .22, w * .22, TRIM)
                            less(k, 0, 1)
        for i, (z0, z1) in enumerate(D):
            # A bead: its floor a bowl with light under it, its wall, its roof a dome, a deck or a garden of plant.
            A, B, m = R(z1) * .70, R(z1) * .66, k.by((26, 24, 22, 20, 18, 16, 14)[i], (10, 10, 8, 8, 8, 6, 6)[i], 6)
            w, h = (BANDS, SHELL, STONE, BANDS, PLATES, BANDS, STONE)[i], z1 - z0
            top = [[(B - 1, z1 + 2), (B - 2, z1 + 2), (B - 2.4, z1)], [(B * .8, z1 + h * .10), (B * .45, z1 + h * .18), (B * .3, z1 + h * .19)]][i % 2]
            if not k.near:
                with kept(k):
                    k.lathe([(c(z0), z0 - h * .1), (A, z0), (B, z1), (B * .45, z1 + h * .1)], m, [MACHINE, w, STONE], top=ROOF, flags=(0,))
                    less(k, -1, -2)
                belt(k, lerp(A, B, .5) + .6, z0 + h * .5, 5, (WARM, ICE)[i % 2], m)
                continue
            with kept(k):
                k.lathe([(c(z0), z0 - h * .12), (A * .7, z0 - h * .06), (A, z0), (A, z0 + h * .3), (A - .8, z0 + h * .3 + .8), (B, z1)] + top, m, [MACHINE, TRIM, w, TRIM, (BANDS, PIERS)[w == BANDS]] + ([STONE, TRIM, PLATES] if i % 2 == 0 else [STONE, SHELL, TRIM]), top=ROOF, flags=(0,))
                less(k, -2)
            gallery(k, ring(0, 0, lerp(A, B, .55) + .4, m), z0 + h * .5, 8 - .7 * i, HALL + i % 4, posts=i < 4)
            hem(k, ring(0, 0, A * .7 + .3, m), z0 - h * .06, k.by(.3, .6, 1), (WARM, ICE, AMBER, TEAL)[i % 4])
            for u in ((z0 + h * .5 - 1, .5), (z0 + h * .5 + 8 - .7 * i, .5), (z0 + h * .16, A - lerp(A, B, .55) + .5)) if k.near else ():
                q = lerp(A, B, .55) + u[1] + .5
                drum_(k, 0, 0, [(q, u[0]), (q, u[0] + 1)], m, TRIM, TRIM)
            for j in range(k.by(6, 3, 0)):
                # Spokes to the six posts.
                a = TAU * j / k.by(6, 3, 1)
                k.bar(on(A - .5, a, z0 + h * .3), on(R(z0 + h * .3) - .5, a, z0 + h * .3), 1.4, 2.2, TRIM)
                less(k, 0, 1)
            if k.near and i % 2 == 0:
                for j in range(9 - i):
                    x, y = on(B * .62, TAU * j / (9 - i) + i)
                    stand(k, x - B * .12, x + B * .12, y - B * .09, y + B * .09, z1, z1 + r.uniform(2, 5), (MACHINE, STONE, HULL)[j % 3], ROOF)
        # The head: a small closed house where the six posts meet, open work over it.
        o = ring(0, 0, 21, 6)
        hull(k, [at_z(grown(o, -4), 640), at_z(o, 648), at_z(o, 652)], [PLATES, STONE], ROOF, TRIM)
        crown(k, grown(o, -1.6), 652, r, 9, 3, 5, FLOOD, n=7, masts=3, high=26)
        gallery(k, grown(o, -2.2), 640.6, 5, HALL + 1, .4)
        mast_(k, 0, 0, 656, 43, r, 4)
        root(k, ring(0, 0, 85, 6), r, 88, which=TEAL)
        for j in range(6):
            x, y = on(77, TAU * j / 6)
            hull(k, [at_z(ring(x, y, 9.5, 6), 87.9), at_z(ring(x, y, 9.5, 6), 94), at_z(ring(x - x * .03, y - y * .03, 5, 6), 106)], [PLATES, STONE], TRIM, TRIM)
            less(k, -2)
        yard(k, 22, 40, 60, 88, r)


def tour14(k, p, s):
    """The twist: a shaft with three lobes that turns by a third of a circle and more on its way up, steel on its crests, windows down its hollows;
    a thread of light follows each crest; three horns."""
    r, t = random.Random(s * 83 + 9), 980.0
    R = bent([(0, 47), (90, 45.5), (300, 36), (560, 26), (780, 17), (930, 9.5)])
    T = lambda z: .4 + 4.4 * z / 930
    n = 24
    lobe = lambda z, d=0.0: [on(R(z) * (1 + .30 * math.cos(3 * TAU * j / n)) + d, TAU * j / n + T(z)) for j in range(n)]
    foot = [on(61, e + q) for e in (.6, .6 + TAU / 3, .6 + 2 * TAU / 3) for q in (-.42, .42)]
    if k.far:
        rough = lambda z: [on(R(z) * (1.27 if j % 2 == 0 else .74), TAU * j / 6 + T(z)) for j in range(6)]
        with k.heap("body"):
            k.cap = t
            zs = [0, 200, 400, 600, 780, 930]
            hull(k, [at_z(rough(0), -.35 * t)] + [at_z(rough(z), z) for z in zs], [UNDER, PIERS, STONE, PLATES, STONE, SHELL], TRIM, TRIM)
        with laid(k):
            k.box(-44, 44, -42, 42, 40, 92, PLATES, ROOF)
            less(k, 0)
            for i in range(3):
                q = [z for z in (100, 300, 500, 700, 900)]
                ribbon(k, [on(R(z) * 1.28 + 1, TAU * i / 3 + T(z), z) for z in q], [on(1, TAU * i / 3 + T(z), 0) for z in q], 2.6, (FLOOD, ICE, FLOOD)[i])
            mast_(k, 0, 0, 929, 49, r)
        return
    # (Crests smooth, flanks of plates, hollows of windows.)
    P = []
    for j in range(n):
        e = j % 8
        if e in (0, 7):
            P.append([(0.0, 1.0, 0.0, STONE)])
        elif e in (3, 4):
            P.append([(0.0, .1, 0.0, TRIM), (.1, .9, -1.0, BANDS), (.9, 1.0, 0.0, TRIM)])
        else:
            P.append([(0.0, .46, 0.0, None), (.46, 1.0, .7, (PLATES, SHELL)[e in (2, 5)])] if e < 4 else [(0.0, .54, .7, (PLATES, SHELL)[e in (2, 5)]), (.54, 1.0, 0.0, None)])
    m = k.by(23, 10, 5)
    zs = [0] + [lerp(80, 930, (i / m) ** .96) for i in range(m + 1)]
    shaft(k, lobe, zs, r, t, step=.7, over=0, P=P)
    with laid(k):
        crest = [z for z in zs if z > 90]
        for i in range(3):
            q = [on(R(z) * 1.3 + .5, TAU * i / 3 + T(z), z) for z in crest]
            u = [on(1, TAU * i / 3 + T(z), 0) for z in crest]
            ribbon(k, q, u, k.by(1.5, 1.9, 2), (FLOOD, ICE, FLOOD)[i])
            # The horn that goes on from it.
            z = 929
            a = TAU * i / 3 + T(930)
            h = (975, 962, 950)[i]
            with k.at(turn=a):
                with kept(k):
                    hull(k, [at_z(rect(4.5, 11.0, -2.6, 2.6), z), at_z(rect(5.5, 10.0, -1.9, 1.9), lerp(z, h, .5)), at_z(rect(7.4, 8.4, -.5, .5), h)], [STONE, PLATES], TRIM, TRIM)
                beacon(k, 7.9, 0, h + .5, k.by(.4, .8, 1))
                strip(k, [(4.4, 0, z + 3), (5.4, 0, lerp(z, h, .5))], (-1, 0, 0), k.by(.8, 1, 1), FLOOD)
        for i, z in enumerate((186, 330, 470, 604, 724, 832)):
            # Joints: a ring of steel, over it a storey of light all round.
            g = [at_z(lobe(z + e, d), z + e) for e, d in ((-3, .4), (-2, 1.7), (0, 1.7), (.8, .6))]
            if k.near or i % 2 == 0:
                hull(k, g, [TRIM, STONE, TRIM], TRIM, TRIM)
                less(k, -1, -2)
            if k.near:
                gallery(k, lobe(z + 1), z + .9, 3.0, HALL + i % 4, .8, False)
                q = [at_z(lobe(z + e, d), z + e) for e, d in ((3.8, .4), (3.8, 1.9), (5.6, 1.9), (5.6, .4))]
                hull(k, q, [TRIM, STONE, TRIM], TRIM, TRIM)
                less(k, -1, -2)
        if k.near:
            for i in range(150):
                # Single windows and boxes on its flanks, along the lean of the plates.
                j, z = r.choice([q for q in range(n) if q % 8 in (1, 2, 5, 6)]), r.uniform(110, 900)
                o, u = lobe(z), lobe(z + 1.2)
                f = r.uniform(.15, .75)
                w = r.choice((.8, .8, 1.9)) / max(math.dist(o[j], o[(j + 1) % n]), 1)
                raw(k, [(*spot(o, j, f, .95), z), (*spot(o, j, min(f + w, .95), .95), z), (*spot(u, j, min(f + w, .95), .95), z + 1.2), (*spot(u, j, f, .95), z + 1.2)], [((0, 1, 2, 3), LAMP, 0, None)])
            for i in range(320):
                j, z = r.randrange(n), r.uniform(110, 860)
                h, f = r.uniform(5, 26), r.uniform(.05, .5)
                if j % 8 in (3, 4, 0, 7):
                    continue
                hull(k, [at_z([spot(lobe(y), j, f, .3), spot(lobe(y), j, f, 1.5), spot(lobe(y), j, f + .35, 1.5), spot(lobe(y), j, f + .35, .3)][::-1], y) for y in (z, z + h)], (STONE, PLATES, MACHINE, TRIM)[i % 4])
                less(k, -2)
        k.lathe([(6.5, 929), (6.5, 938), (2, 942)], k.by(10, 6, 5), [MACHINE, STONE], top=TRIM, flags=(0,))
        mast_(k, 0, 0, 940, 38, r, 3)
        root(k, foot, r, 88, which=ICE)


def tour15(k, p, s):
    """The gate of the winds: two bent legs that lean on one another over a street, and in their pointed opening three rotors, one over the
    other, that draw the bad air up out of the city."""
    r, t = random.Random(s * 89 + 1), 420.0
    I = bent([(0, 41), (96, 37), (160, 32), (216, 23.5), (258, 11.5), (284, .2)])
    O = bent([(0, 66), (96, 61.5), (160, 55), (216, 47), (258, 39), (284, 33.5), (336, 21), (386, 10)])
    Y = bent([(0, 32), (96, 29), (160, 26), (216, 23), (284, 19), (336, 14.5), (386, 9)])
    legs = [0, 96, 128, 160, 190, 216, 238, 258, 272, 284]
    def leg(m):
        def at(z):
            a, b, d, c = I(z), O(z), Y(z), 2.2
            q = [(a, -d), (b - c, -d), (b, -d + c), (b, d - c), (b - c, d), (a, d)]
            return q if m > 0 else [(-x, y) for x, y in q][::-1]
        return at
    if k.far:
        with k.heap("body"):
            afar(k, t, rect(-63, 63, -43, 43), 94)
            for m in (-1, 1):
                for z0, z1, w in ((88, 190, PIERS), (189, 284, STONE)):
                    o = [rect(*sorted((m * (I(z) - 1), m * O(z))), -Y(z), Y(z)) for z in (z0, z1)]
                    lump(k, o[0], z0, o[1], z1, w, STONE)
            lump(k, rect(-33, 33, -18.8, 18.8), 283, rect(-10, 10, -9, 9), 392, PLATES, TRIM)
        with laid(k):
            for z, q in ((138, 23), (196, 15)):
                for y in (-3, 3):
                    v = [(q * math.cos(TAU * i / 8), y, z + q * math.sin(TAU * i / 8)) for i in range(8)]
                    raw(k, v, [(tuple(range(8))[::1 if y < 0 else -1], MACHINE, 0, None)])
            mast_(k, 0, 0, 391, 28, r)
        return
    hs = legs if k.near else [0, 96, 160, 216, 258, 284]
    A, B = leg(-1), leg(1)
    shaft(k, A, hs, r, t, (3, 7), .7, .16, .12, PIERS, (None, STONE, PLATES), over=1.1)
    with laid(k):
        shaft(k, B, hs, r, None, (3, 7), .7, .16, .12, PIERS, (None, STONE, PLATES), over=1.1)
        head = lambda z: soft(0, 0, 2 * O(z), 2 * Y(z), 2.2, 1)
        shaft(k, head, (284, 336, 386), r, None, (3, 7), .7, .14, .14, PLATES, (None, STONE, PIERS), over=1.4)
        # A spine over its back: plates on edge, each a step higher.
        for m in (-1, 1):
            for i in range(k.by(9, 3, 0)):
                z = lerp(150, 350, i / k.by(9, 3, 1))
                e = 196 / k.by(9, 3, 1)
                with kept(k):
                    q = [(m * (O(z) - 1), z - 2), (m * (O(z) + 3.6), z), (m * (O(z + e * .55) + 3.6), z + e * .55), (m * (O(z + e) - .6), z + e * .98)]
                    v = [(x, y, u) for y in (-3.2, 3.2) for x, u in q]
                    k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((7, 6, 5, 4), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), (TRIM, PLATES, STONE)[j], 0, None) for j in range(3)])
        # The rim of the opening: a line of light on both its faces.
        z = [97 + (283 - 97) * i / k.by(16, 6, 3) for i in range(k.by(17, 7, 4))]
        for y in (-1, 1):
            for m in (-1, 1):
                ribbon(k, [(m * (I(u) + 1.6), y * (Y(u) + 1.0), u) for u in z], [(0, y, 0)] * len(z), k.by(.9, 1.4, 2), TEAL)
        for i, (c, R, b) in enumerate(((138, 27, 20), (196, 18.5, 16), (235, 11.5, 12))):
            n = k.by((36, 30, 24)[i], (16, 12, 10)[i], 8)
            y0 = (11, 9, 7)[i]
            with k.frame(Matrix.Translation((0, 0, c)) @ Matrix.Rotation(PI / 2, 4, "X")):
                if not k.near:
                    with kept(k):
                        k.hoop([(R - .4, -y0), (R + 2, -y0), (R + 2, y0), (R - .4, y0)], n, [STONE, SHELL, STONE, MACHINE])
                        k.lathe([(R * .24, -y0 * .6), (R * .24, y0 * .6)], 6, STONE, flags=(0,))
                        for j in range(6 if i < 2 else 0):
                            a = TAU * j / 6
                            v = [on(R * .2, a - .3, -2), on(R, a - .22, -2), on(R, a + .22, 2), on(R * .2, a + .3, 2)]
                            raw(k, v * 2, [((0, 1, 2, 3), HULL, 0, None), ((7, 6, 5, 4), HULL, 0, None)])
                    for e in (-1, 1):
                        q = [TAU * j / n for j in range(n + 1)]
                        ribbon(k, [on(R + .8, a, e * (y0 + .1)) for a in q], [(0, 0, e)] * (n + 1), 2, (ICE, FLOOD, ICE)[i])
                    continue
                with kept(k):
                    k.hoop([(R - .4, -y0), (R + .8, -y0 - .8), (R + 2, -y0), (R + 2, y0), (R + .8, y0 + .8), (R - .4, y0)], n, [STONE, STONE, SHELL, STONE, STONE, MACHINE])
                for e in (-1, 1):
                    with kept(k):
                        k.hoop([(R - .9, e * y0 * .8 - 1), (R - .3, e * y0 * .8 - 1), (R - .3, e * y0 * .8 + 1), (R - .9, e * y0 * .8 + 1)], n, TRIM)
                        lit(k, (ICE, FLOOD, ICE)[i])
                h = R * .22
                k.lathe([(0, -y0 * .8), (h * .7, -y0 * .62), (h, -y0 * .3), (h, y0 * .3), (h * .7, y0 * .62), (0, y0 * .8)], k.by(14, 8, 6), [HULL, STONE, PLATES, STONE, HULL], flags=(0,))
                b = k.by(b, b // 2, 0)
                for j in range(b):
                    with k.at(turn=TAU * j / b):
                        # A blade: turned more at its root than at its tip.
                        q = []
                        for x, a, w in ((h * .9, 1.0, .10), (R * .6, .65, .135), (R - 1.2, .4, .16)):
                            u, d = Vector((0, math.cos(a), math.sin(a))) * R * w, Vector((0, -math.sin(a), math.cos(a))) * .22
                            q.append([Vector((x, 0, 0)) + f for f in (-u - d, u - d, u + d, -u + d)])
                        with kept(k):
                            hull(k, q, STONE if j % 2 else HULL)
                            less(k, -1, -2)
                for j in range(k.by(3, 3, 0)):
                    k.bar((0, 0, y0 * .66), on(R + .5, PI / 2 + TAU * j / 3, y0 * .66), 1.0, 1.6, TRIM)
                    less(k, 0, 1)
            for m in (-1, 1):
                # What holds it in the opening.
                a, b = sorted((m * (R + 1), m * (I(c) + 2)))
                k.box(a, b, -y0 * .6, y0 * .6, c - 2.2, c + 2.2, PLATES, ROOF)
                less(k, 0)
        for i, (z, h) in enumerate(((168.4, 4), (217.4, 3.4))):
            # Ways from leg to leg, lit under their roofs.
            w = I(z) + 1
            k.box(-w, w, -8 + 2 * i, 8 - 2 * i, z, z + 1, TRIM, ROOF)
            k.box(-w, w, -6.4 + 2 * i, 6.4 - 2 * i, z + h, z + h + .8, STONE, ROOF)
            for e in (-1, 1):
                a, b = ((-w, e * (6 - 2 * i)), (w, e * (6 - 2 * i)))[::1 if e < 0 else -1]
                with k.wall(a, b):
                    sheet(k, (0, z + 1, 0), (2 * w, 0, 0), (0, h - 1, 0), STALL, HALL + i, (2 * w, h - 1))
        crown(k, head(386), 386, r, 7, 1.8, 4, FLOOD, .2, (0, 1), n=4, masts=2, high=14)
        mast_(k, 0, 0, 388, 31, r, 3)
        root(k, soft(0, 0, 131, 92, 20, 1), r, 95, which=TEAL)
        if k.near:
            for at, j in ((A, 1), (B, 0), (A, 4), (B, 4)):
                pips(k, at, j, .15, .85, 104, 262, r, 26)
            for j, z in ((0, 300), (4, 318)):
                storey(k, head, (5, 1)[j > 0], .1, .9, z, 4, HALL + j % 3)
            for x in (-40, 40):
                for y in (-37, 37):
                    tank_(k, x, y, 95, 4.4, 8, r, 0)


def tour16(k, p, s):
    """The insulator, where the current of the quarter comes down from the sky: eighteen discs on one stem, each a hair less than the one below, light
    in every gap; four pylons at its foot hold the lines."""
    r, t = random.Random(s * 97 + 3), 480.0
    N, step = 18, 19.6
    Z = lambda i: 97 + step * i
    R = lambda i: lerp(61, 12.5, (i / (N - 1)) ** .82) + (3.4 if i % 6 == 0 else 0)
    C = lambda z: lerp(37, 6, min(max((z - 97) / (step * N), 0), 1) ** .82)
    if k.far:
        with k.heap("body"):
            afar(k, t, rect(-70, 70, -70, 70), 88)
        with laid(k):
            for i in range(0, N, 3):
                hull(k, [at_z(ring(0, 0, R(i), 7), Z(i) - (9 if i == 0 else 0)), at_z(ring(0, 0, R(i + 2) * .84, 7), Z(i + 3) - .5)], (STONE, SHELL, PLATES)[(i // 3) % 3], TRIM, MACHINE)
            for i in range(4):
                x, y = on(82, PI / 4 + PI / 2 * i)
                hull(k, [at_z(ring(x, y, 5, 3), 88), at_z(ring(x, y, 1.5, 3), 168)], TRIM)
                less(k, -1, -2)
            for i in (3, 6, 9, 12):
                strip(k, [(-R(i) * .5, -R(i) * .9, Z(i) - 2), (R(i) * .5, -R(i) * .9, Z(i) - 2)], (0, -1, 0), 4, (ICE, FLOOD)[i % 2])
            mast_(k, 0, 0, Z(N) - 2, 30, r)
        return
    n = k.by(30, 12, 6)
    hs = [0, 97] + [Z(i) for i in range(3, N + 1, 3)]
    stem(k, r, t, hs, C, n, BANDS, True)
    with laid(k):
        for i in range(N):
            z, a, b = Z(i), R(i), C(Z(i))
            m = n if k.near and i < 9 else k.by(22, 10, 6)
            big = i % 6 == 0
            mats = [MACHINE, TRIM, (STONE, SHELL, STONE, PLATES, STONE, SHELL)[i % 6], STONE, (STONE, PLATES, SHELL)[i % 3]]
            prof = [(b + 1, z + 1.6), (a * .97, z + .2), (a, z + 1.4), (a, z + 7.0), (a - 1.0, z + 8.2), (b + 1.4, z + 13.4)]
            if not k.near:
                prof, mats = [prof[0], prof[2], prof[3], prof[5]], [MACHINE, mats[2], mats[4]]
            with kept(k):
                k.lathe(prof, m, mats, top=TRIM, flags=(0,))
                less(k, -1, -2)
            # In the gap: the lit stem, a line round the lip.
            gallery(k, ring(0, 0, C(z + 16) + 1.2, m), z + 13.3, 6.2, HALL + i % 4, posts=i < 5)
            if k.near:
                belt(k, a + .12, z + (4 if big else 2.6), 1.1 if big else .5, VIOLET if big else ICE, m)
                q = (16, 14, 12)[i % 3] if i < 13 else 8
                for j in range(q):
                    # Ribs over its back.
                    u = TAU * (j + .5 * (i % 2)) / q
                    k.bar(on(a - 1.4, u, z + 8.3), on(b + 2, u, z + 13.4), .8, 1.3, TRIM if i % 2 else STONE)
                    less(k, 0, 1)
                if big:
                    drum_(k, 0, 0, [(a + .5, z + 4.8), (a + .5, z + 6.4)], m, HULL, TRIM)
                for j in range(r.randrange(2, 6) if i < 12 else 0):
                    u, h = r.uniform(0, TAU), r.uniform(1.6, 3.4)
                    with k.at(turn=u):
                        stand(k, a * .80, a * .80 + 3.4, -2, 2, z + 8, z + 10.4 + h, (MACHINE, PLATES, HULL)[j % 3], ROOF)
        # The point: a spindle, a ball that glows.
        z = Z(N)
        k.lathe([(6.4, z - 6), (6.4, z), (3.2, z + 5), (2.4, z + 14)], k.by(12, 8, 6), [STONE, PLATES, STONE], top=TRIM, flags=(0,))
        with kept(k):
            k.lathe([(3.4 * math.sin(PI * i / 5) + .01, z + 16.6 - 3.4 * math.cos(PI * i / 5)) for i in range(6)], k.by(10, 7, 5), TRIM)
            lit(k, VIOLET)
        mast_(k, 0, 0, z + 19, 10, r, 0)
        o = soft(0, 0, 142, 142, 26, 1)
        root(k, o, r, 95, which=VIOLET)
        for i in range(4):
            # A pylon: four posts drawn together, arms, the lines up to the middle collar.
            x, y = on(82, PI / 4 + PI / 2 * i)
            h = 168
            if not k.near:
                with kept(k):
                    hull(k, [at_z(rect(x - 4, x + 4, y - 4, y + 4), 94), at_z(rect(x - 1, x + 1, y - 1, y + 1), h)], TRIM)
                    less(k, -1, -2)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if k.near else ():
                k.bar((x + 4.6 * a, y + 4.6 * b, 94.9), (x + .8 * a, y + .8 * b, h), .8, .8, TRIM)
                less(k, 0, 1)
            for j in range(k.by(6, 0, 0)):
                w, u = lerp(4.4, 1.0, j / 6), lerp(97, h, j / 6)
                v = lerp(4.4, 1.0, (j + 1) / 6)
                for e in range(4):
                    a, b = rect(-w, w, -w, w)[e], rect(-v, v, -v, v)[(e + 1) % 4]
                    k.bar((x + a[0], y + a[1], u), (x + b[0], y + b[1], lerp(97, h, (j + 1) / 6)), .35, .35, TRIM)
                    less(k, 0, 1)
            beacon(k, x, y, h + 1, k.by(.6, 1, 1))
            for u in (150, 160) if k.near else (156,):
                w = Vector((-y, x, 0)).normalized() * 6
                k.bar(Vector((x, y, u)) - w, Vector((x, y, u)) + w, .7, .9, STONE)
                for e in (-1, 1):
                    a = Vector((x, y, u)) + w * e * .92
                    q = Vector(on(R(6), PI / 4 + PI / 2 * i + .07 * e, Z(6) + 5))
                    p_ = [a.lerp(q, f) - Vector((0, 0, 14 * f * (1 - f))) for f in (0, .25, .5, .75, 1)]
                    with kept(k):
                        rod(k, p_ if k.near else [p_[0], p_[2], p_[4]], k.by(.22, .4, 1), TRIM, 3)
        if k.near:
            for i in range(4):
                a = PI / 2 * i
                x, y = on(65, a)
                for e in (-14, 0, 14):
                    u, v = (x * .985, e) if i % 2 == 0 else (e, y * .985)
                    k.lathe([(2.4, 94.9), (2.4, 101), (1.2, 102), (2.0, 103), (1.2, 104), (1.8, 105), (.6, 108)], 8, [MACHINE, STONE, STONE, STONE, STONE, HULL], (u, v), flags=(0,))
                    less(k, -2)


def road(k, R, a0, turns, z0, z1, w, n, which=WARM, h=1.4):
    """A way wound round a cone: its floor, its outer wall, the light under it. R: the cone at a height."""
    P = [(a0 + TAU * turns * i / n, lerp(z0, z1, i / n)) for i in range(n + 1)]
    row = lambda f: [on(*f(a, z)) for a, z in P]
    rows = [row(lambda a, z: (R(z) - 1.5, a, z)), row(lambda a, z: (R(z) + w - .6, a, z)), row(lambda a, z: (R(z) + w - .6, a, z + h)), row(lambda a, z: (R(z) + w, a, z + h)), row(lambda a, z: (R(z) + w, a, z - 1.8)), row(lambda a, z: (R(z) - 1.5, a, z - 5))]
    v, f, m = [p for l in rows for p in l], [], n + 1
    for b, mat in enumerate((ROOF, STONE, TRIM, STONE, MACHINE)):
        for i in range(n):
            f.append(((b * m + i, b * m + m + i, b * m + m + i + 1, b * m + i + 1), mat, 0, None))
    with kept(k):
        raw(k, v, f)
    ribbon(k, [on(R(z) + w + .1, a, z - .3) for a, z in P], [on(1, a, 0) for a, z in P], k.by(.55, .9, 2), which)
    return P


def tour17(k, p, s):
    """The crater: a broad cone of steel that anyone may drive up, a road wound three times round it with shops hung along its outer side; down its throat,
    deck under deck, the lamps of the night market."""
    r, t = random.Random(s * 101 + 5), 300.0
    R = bent([(0, 98), (60, 96), (110, 80), (180, 62), (262, 46), (280, 43.5)])
    n = k.by(40, 20, 8)
    if k.far:
        with k.heap("body"):
            k.cap = t
            k.lathe([(101, -.35 * t), (101, 0), (101, 62), (92, 70), (R(130), 130), (R(200), 200), (44, 278), (35, 278), (32, 200)], 9, [UNDER, PLATES, ROOF, SHELL, STONE, PLATES, STONE, MACHINE], top=ROOF, flags=(0,))
        with laid(k):
            sheet(k, (-21, -21, 201), (42, 0, 0), (0, 42, 0), TUBE, AMBER, (1, 1))
            for z in (104, 172, 236):
                ribbon(k, [on(R(z + 5 * i) + 3, -3.0 + .7 * i, z + 5 * i) for i in range(5)], [on(1, -3.0 + .7 * i, 0) for i in range(5)], 4, WARM)
        return
    with k.heap("body"):
        k.cap = t
        k.lathe([(104, -.35 * t), (104, 0), (103, 56), (100.5, 60), (92.5, 60), (R(100) - 1, 100), (R(130) - 1, 130), (R(200) - 1, 200), (R(262) - 1, 262), (45.5, 280), (42.5, 284), (38, 284), (35.5, 276), (34.5, 150)], n, [UNDER, PLATES, STONE, ROOF, BANDS, SHELL, PIERS, BANDS, STONE, STONE, TRIM, PLATES, BANDS], top=ROOF, flags=(0,))
    with laid(k):
        P = road(k, R, -.7, 3.1, 62, 279, 7.5, k.by(120, 44, 9))
        # Armour on the slope between two turns: plates, ribs, files of windows, shops.
        for i in range(k.by(420, 40, 0)):
            a, z = r.uniform(0, TAU), r.uniform(66, 262)
            i0 = min(range(len(P)), key=lambda q: 1e9 if P[q][1] < z else abs((P[q][0] - a + PI) % TAU - PI) * 40 + (P[q][1] - z))
            room = P[i0][1] - 6 - z - r.uniform(0, 3)
            h = min(r.choice((10, 18, 30, 44)), room)
            if h < 6 or abs((P[i0][0] - a + PI) % TAU - PI) > .3:
                continue
            w = r.uniform(1.6, 5)
            with k.at(turn=a):
                q = [(rect(R(u) - 3.2, R(u) + d, -w * R(u) / R(z), w * R(u) / R(z)), u) for u, d in ((z, r.uniform(.2, 1.3)), (z + h, r.uniform(.2, 1.2)))]
                hull(k, [at_z(*e) for e in q], (STONE, PLATES, SHELL, PIERS, MACHINE)[i % 5], TRIM)
                less(k, -2, 3)
                if i % 3 == 0 and k.near:
                    x = max(q[0][0][1][0], q[1][0][1][0])
                    strip(k, [(q[0][0][1][0] + .1, 0, z + 1), (q[1][0][1][0] + .1, 0, z + h - 1)], (1, 0, .2), 1.0, (WARM, ICE, AMBER)[i % 9 // 3])
        for i, (a, z) in enumerate(P[2:-3]):
            if (k.near or i % 6 == 0) and r.random() < .95:
                # A shop that hangs over the edge, its window to the road and to the town.
                with k.at(turn=a):
                    x, w, h = R(z) + 7.7, r.uniform(1.4, 2.5) * k.by(1, 1.6, 1), r.uniform(3, 11)
                    k.box(x, x + r.uniform(2.6, 4.2), -w, w, z - 3.4, z + h, (PLATES, STONE, SHELL, HULL, PIERS)[r.randrange(5)], ROOF)
                    e = k.heaps[k.into][-1].hi
                    x1 = max(math.hypot(*q[:2]) for q in k.heaps[k.into][-1].v)
                    if k.near:
                        x1 = math.sqrt(max(x1 * x1 - w * w, 0)) + .12
                        with k.wall((x1, -w * .8), (x1, w * .8)):
                            sheet(k, (0, z - .4, 0), (1.6 * w, 0, 0), (0, min(h - .6, 2.8), 0), STALL, i % 8, (1.6 * w, 2.4))
        # The rim: a crest of blades that lean over the throat, lamps.
        m = k.by(30, 12, 0)
        for i in range(m):
            with k.at(turn=TAU * (i + .5) / m):
                h = 292 + 5 * math.sin(3 * TAU * i / m)
                hull(k, [at_z(rect(39.5, 45.4, -1.1, 1.1), 279), at_z(rect(38, 43.2, -.9, .9), 286), at_z(rect(35, 36.5, -.4, .4), h)], STONE if i % 2 else PLATES)
                less(k, -2)
        hem(k, ring(0, 0, 42, n), 284.5, k.by(.35, .7, 1), AMBER)
        # The throat.
        for i, z in enumerate((258, 232, 206, 180)):
            w = 35.4 - (5 + 2.2 * i)
            k.hoop([(w, z - 1.4), (36.4, z - 1.4), (36.4, z), (w, z)], n, [TRIM, TRIM, DECK, STONE])
            hem(k, ring(0, 0, w - .1, n), z - .7, k.by(.35, .7, 1), (AMBER, WARM)[i % 2])
            for j in range(k.by(16, 6, 0)):
                if r.random() < .75:
                    with k.at(turn=TAU * (j + .3 * i) / k.by(16, 6, 1)):
                        # (Seen from the middle: stalls, their fronts lit.)
                        k.box(w + 1.6, 34.8, -3.4, 3.4, z - .05, z + 5, (PLATES, STONE, HULL)[j % 3], ROOF)
                        less(k, 0)
                        with k.wall((w + 1.5, 3), (w + 1.5, -3)):
                            sheet(k, (0, z + .5, 0), (6, 0, 0), (0, 3.4, 0), STALL, j % 8, (6, 3.4))
        for i in range(k.by(14, 6, 0)):
            x, y = on(r.uniform(4, 24), 2.4 * i)
            sheet(k, (x - 3, y - 3, 150.4 + .08 * i), (6, 0, 0), (0, 6, 0), TUBE, (AMBER, WARM, FLOOD, ROSE)[i % 4], (1, 1))
        for a, z in ((.4, 270), (1.9, 244), (-.6, 218)):
            u = Vector(on(1, a, 0))
            k.bar(u * -35 + Vector((0, 0, z)), u * 35 + Vector((0, 0, z)), 4, 1.4, STONE, ROOF)
            less(k, 0, 1)
            for e in (-2.1, 2.1):
                w = Vector((-u.y, u.x, 0)) * e
                line(k, [u * -34 + w + Vector((0, 0, z)), u * 34 + w + Vector((0, 0, z))], k.by(.14, .35, 1), WARM)
        for i in range(4):
            a = PI / 2 * i + .35
            q = [on(103.6, a + e) for e in (-.075, .075)]
            bay(k, *q, 44, 9, r, i, .8)
        for i in range(3):
            mast_(k, *on(40.4, 1 + 2.1 * i), 284, 15.4, r, 2)
        for i, (a, h) in enumerate(((-1.5, 268), (.55, 196), (2.5, 262))):
            # Lifts, straight up the slope, for those who will not walk; the road goes through them.
            vane(k, a, [(R(z) - 3, R(z) + d, z) for z, d in [(61, 11)] + [(z, 10) for z in (110, 180, 262) if z < h - 8] + [(h, 9.4), (h + 5, 2)]], 6.4, (STONE, PLATES, STONE)[i], edge=ICE)


def hood(k, L, W, H, z, r, which, mats, laps=6):
    """A hood of armour that lies on the ground: open towards x, its back falling away behind it in laps; in its mouth, set back, a wall of lit
    storeys."""
    nv, nu = k.by(20, 12, 5), k.by(laps, max(3, laps // 2), 2)

    def row(u, e, X=None, m=nv):
        c = math.cos(u * PI / 2)
        return [((-L * math.sin(u * PI / 2)) if X is None else X, (W + e) * c * math.cos(PI * j / m), z + max((H + e) * c * math.sin(PI * j / m), 0) ) for j in range(m + 1)]
    with kept(k):
        for i in range(nu):
            # (Each lap a hand over the one behind it.)
            a, b = i / nu * .94, (i + 1) / nu * .94
            m = (lambda i_, j, i=i: mats[(i + (j * 5 // nv)) % len(mats)]) if k.near else mats[i % len(mats)]
            rows = [row(a, 0), row(b, 0)] if k.far or i == 0 else [row(a, -2.2 if k.near else -1), row(a, 0), row(b, 0)]
            skin(k, rows, m, (-L * .5, 0, z))
        if k.far:
            skin(k, [row(.94, 0), row(1, 0)], mats[0], (0, 0, z))
        t = min(4.5, W * .06)
        lip = [row(0, 0), row(0, 0, 1.6), row(0, -t * .5, 2.4), row(0, -t, 1.4)]
        skin(k, lip[:3] if not k.far else [row(0, 0), row(0, -t)], STONE, (-L, 0, z))
        if not k.far:
            skin(k, [lip[2], lip[3]], STONE, (-L, 0, z))
            skin(k, [lip[3], row(0, -t, -9)], PLATES, (0, 0, z), True)
    # The wall in its mouth: columns of light under the curve.
    m = k.by(16, 8, 4)
    w, h, X = W - t, H - t, -1.0 if k.far else -8.0
    f = lambda y: h * math.sqrt(max(0, 1 - (y / w) ** 2))
    # (Halls from the ground to the vault are alight, the rest is a wall of windows.)
    lights = [i in {16: (3, 7, 8, 12), 8: (2, 4), 4: (1,)}[m] for i in range(m)]
    for i in range(m):
        y0, y1 = lerp(-w, w, i / m), lerp(-w, w, (i + 1) / m)
        q = [(y0, 0), (y1, 0), (y1, f(y1)), (y0, f(y0))]
        q = [a for j, a in enumerate(q) if math.dist(a, q[j - 1]) > .1]
        with kept(k):
            raw(k, [(X, y, z + u) for y, u in q], [(tuple(range(len(q))), ENGINE, 1, coded(STALL * 17 + HALL + (which + i // 3) % 4, [(y - y0, u) for y, u in q])) if lights[i] else (tuple(range(len(q))), (BANDS, PIERS)[i % 3 == 0], 0, None)])
        if i and not k.far:
            e = k.by(.7, 1.0, 1)
            k.box(X - 1, X + (3.4 if i % 4 == 0 else 1.6), y0 - e / 2, y0 + e / 2, z, z + f(y0) + .5, STONE if i % 4 == 0 else TRIM)
            less(k, 0, 1)
    for i in range(k.by(max(2, int(h / 17)), 2 if h > 120 else 0, 0)):
        u = 13 + 17 * i if k.near else h * (.35 + .3 * i)
        if u < h - 6:
            y = w * math.sqrt(1 - (u / h) ** 2)
            k.box(X - 1, X + 2.6, -y, y, z + u, z + u + 1.8, PLATES, ROOF)
            less(k, 0)
    if k.far:
        return
    for i in range(int(laps * L / 4.2) if k.near else 0):
        # Plates over the plates, none square to its neighbour.
        a, v = r.uniform(.03, .72), r.uniform(.04, .9)
        b, e = a + r.uniform(.05, .22), v + r.uniform(.03, .1)
        c = [[Vector((-L * math.sin(x * PI / 2), (W + d) * math.cos(x * PI / 2) * math.cos(PI * y), z + (H + d) * math.cos(x * PI / 2) * math.sin(PI * y))) for x, y in ((a, v), (b, v), (b, e), (a, e))] for d in (-.6, r.uniform(.9, 1.9))]
        hull(k, c, (STONE, PLATES, SHELL, PIERS, MACHINE)[i % 5])
        less(k, -2)
        if i % 4 == 0:
            q = [c[1][0].lerp(c[1][1], .5), c[1][3].lerp(c[1][2], .5)]
            u = (c[1][1] - c[1][0]).cross(c[1][3] - c[1][0])
            u = u if u.dot(q[0] - Vector((-L / 2, 0, z))) > 0 else -u
            u.normalize()
            ribbon(k, [g + u * .15 for g in q], [u, u], .8, (WARM, ICE)[i % 8 == 0])
    pts = row(0, .1, .8, k.by(24, 12, 5))
    ribbon(k, pts, [(0, y / W, (u - z) / H) for _, y, u in pts], k.by(.6, 1, 2), (ICE, FLOOD, TEAL, AMBER)[which % 4])
    for v in (.18, .34, .5, .66, .82) if k.near else (.5,):
        # Ribs from the lip back to the ground.
        for i in range(nu):
            a, b = i / nu * .94, (i + 1) / nu * .94
            p, q = (Vector((-L * math.sin(e * PI / 2), (W + d) * math.cos(e * PI / 2) * math.cos(PI * v), z + (H + d) * math.cos(e * PI / 2) * math.sin(PI * v))) for e, d in ((a, .5), (b, .5)))
            k.bar(p, q, 1.7, 2.2, TRIM if v != .5 else STONE)
            less(k, 0, 1)


def tour18(k, p, s):
    """The carapace, a covered harbour for the great lifters: five hoods of armour one before another like the plates of a beast's back, the highest
    as high as a hill; from each mouth falls the light of the halls."""
    r, t = random.Random(s * 103 + 7), 360.0
    q = [(-6, 0, 104, 90, 250), (38, 0, 74, 75, 176), (74, 0, 62, 60, 112), (103, 0, 50, 44, 60), (-92, PI, 46, 60, 118)]
    o = [(-116, -76), (-92, -100), (82, -100), (116, -62), (116, 62), (82, 100), (-92, 100), (-116, 76)]
    M = [(PLATES, STONE, SHELL), (STONE, SHELL, PIERS), (SHELL, PLATES, STONE), (STONE, PLATES), (PLATES, SHELL, STONE)]
    z = 88
    if k.far:
        with k.heap("body"):
            afar(k, t, rect(-113, 113, -95, 95), z)
        with laid(k):
            for i, (x, a, L, W, H) in enumerate(q[:3]):
                with k.at(x, 0, 0, a):
                    hood(k, L, W, H, z, r, i, M[i])
        return
    mass(k, r, [(0, o), (85, o)], t, wide=(6, 16), step=1.0, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=1.0, low=40)
    with laid(k):
        hull(k, [at_z(grown(o, .9), 84.6), at_z(grown(o, .9), 86.4), at_z(grown(o, -1.4), z)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        hem(k, grown(o, 1.0), 85.4, k.by(.2, .4, 1), ICE)
        for i, (x, a, L, W, H) in enumerate(q):
            with k.at(x, 0, 0, a):
                hood(k, L, W, H, z, random.Random(s + i), i, M[i], (9, 7, 6, 4, 4)[i])
        for m in (-1, 1):
            # Along both flanks quays, a row of plant, short stacks.
            for i in range(k.by(9, 3, 0)):
                x = lerp(-86, 74, i / k.by(8, 2, 1))
                h = r.uniform(4, 13)
                stand(k, x - 6, x + 6, *sorted((m * 90, m * 98)), z, z + h, (PLATES, SHELL, MACHINE, STONE)[i % 4], ROOF)
                if k.near:
                    stand(k, x - 3, x + 2, *sorted((m * 92, m * 96)), z + h, z + h + 2, MACHINE, TRIM)
                    a, b = ((x - 5, m * 98.1), (x + 5, m * 98.1))[::1 if m < 0 else -1]
                    with k.wall(a, b):
                        sheet(k, (0, z + 1, 0), (10, 0, 0), (0, 2.6, 0), STALL, i % 8, (10, 2.6))
            for j, x in ((0, -60), (1, 0), (2, 44)):
                y = m * 100.4
                a, b = ((x, y), (x + 26, y))[::1 if m < 0 else -1]
                bay(k, a, b, 62, 13, r, j, 1.4)
        for x, a in ((112, 1.6), (-112, -1.6)):
            for y in (-44, 44):
                glare(k, x, y, z, a, 5, 2.4, FLOOD, 14)
        # Over the highest: a crest, a mast.
        with k.at(-6, 0):
            hull(k, [at_z(rect(-22, 1, -3.4, 3.4), z + 236), at_z(rect(-18, -1, -2.2, 2.2), z + 254), at_z(rect(-12, -6, -1.0, 1.0), z + 262)], [STONE, PLATES], TRIM, TRIM)
            less(k, -2)
            mast_(k, -9, 0, z + 261, 10, r, 1)


# ---- As wide as several blocks ----

def large5(k, p, s):
    """The sheaf: nineteen six-sided columns of steel stood close like basalt, a hair of a street between any two, the middle one highest; each
    head its own: a sunk yard, a cap, a garden of tanks, a slant."""
    r, t = random.Random(s * 107 + 3), 700.0
    cells = [(0, 0)] + [(50 * math.cos(TAU * i / 6), 50 * math.sin(TAU * i / 6)) for i in range(6)]
    cells += [((100 if i % 2 == 0 else 86.6) * math.cos(TAU * i / 12), (100 if i % 2 == 0 else 86.6) * math.sin(TAU * i / 12)) for i in range(12)]
    hs = [646, 548, 392, 474, 330, 508, 366, 298, 212, 262, 178, 236, 152, 284, 196, 228, 166, 272, 206]
    W = (STONE, PIERS, SHELL, PLATES, STONE, BANDS, PIERS, SHELL, PLATES, PIERS, BANDS, STONE, PLATES, STONE, SHELL, PIERS, BANDS, PLATES, SHELL)
    o = soft(0, 0, 252, 232, 44, 1)
    hexa = lambda x, y, R: ring(x, y, R, 6, PI / 6)
    if k.far:
        with k.heap("body"):
            afar(k, t, rect(-120, 120, -110, 110), 92)
        with laid(k):
            for i in range(7):
                hull(k, [at_z(hexa(*cells[i], 26.5), 91), at_z(hexa(*cells[i], 23), hs[i])], W[i], (STONE, ROOF, SHELL)[i % 3], TRIM)
                less(k, -2)
            for i in (7, 8, 9, 11, 13, 14, 15, 16, 17, 18):
                x, y = cells[i]
                a = math.atan2(y, x)
                q = [(x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)) for u, v in ((-21, -23), (21, -23), (21, 23), (-21, 23))]
                hull(k, [at_z(q, 90), at_z(q, hs[i])], W[i], (ROOF, STONE, DECK)[i % 3], TRIM)
                less(k, -2)
            mast_(k, 0, 0, 645, 50, r)
        return
    mass(k, r, [(0, o), (90, o)], t, wide=(7, 18), step=1.0, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=.7, low=40)
    with laid(k):
        hull(k, [at_z(grown(o, .9), 89.6), at_z(grown(o, .9), 91.4), at_z(grown(o, -1.4), 93)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        for i, ((x, y), h) in enumerate(zip(cells, hs)):
            m = .55 * h + 40
            kn = [(92, hexa(x, y, 26.6)), (m, hexa(x, y, 25.4)), (h, hexa(x, y, 22.6))] if h > 240 else [(92, hexa(x, y, 26.6)), (h, hexa(x, y, 25.2))]
            c = math.hypot(x, y)
            # (What looks at the middle is seen by nobody.)
            at, zs = bulk(k, r, kn, wide=(4, 11), step=.9, files=(.08, .16, .22)[i % 3], wall=W[i], mats=(None, STONE, PLATES) if W[i] != BANDS else (None, None, STONE), over=.42 if h > 300 else .28, low=100)
            e = at(h)
            if h > 240 and k.near:
                # Where it is drawn in, a joint and a storey of light.
                g = at(m)
                hull(k, [at_z(grown(g, .4), m - 3), at_z(grown(g, 1.5), m - 2), at_z(grown(g, 1.5), m), at_z(grown(g, .5), m + 1)], [TRIM, STONE, TRIM], TRIM, TRIM)
                less(k, -1, -2)
                gallery(k, grown(g, .8), m + .8, 4, HALL + i % 4, posts=False)
            kind = 0 if i == 0 else i % 4
            a = math.atan2(y, x)
            if not k.near and i and kind != 2:
                # (From further off its slant, or a lid.)
                up = lambda q: h + (6 if kind == 0 else 9 - .4 * ((q[0] - x) * math.cos(a) + (q[1] - y) * math.sin(a)) if kind == 1 else 2)
                hull(k, [at_z(e, h - .2), [(*q, up(q)) for q in grown(e, -1.5)]], (STONE, TRIM, STONE, DECK)[kind], (ROOF, STONE, ROOF, DECK)[kind], TRIM)
                less(k, -2)
            elif kind == 0:
                crown(k, e, h, r, (24 if i == 0 else 8), 3, 6, (FLOOD, ICE)[i % 8 == 4], n=6, masts=1 + 3 * (i == 0), high=22)
            elif kind == 1:
                crown(k, e, h, r, 15, 2.2, 5, (ICE, TEAL)[i % 8 == 1], .5, (-math.cos(a), -math.sin(a)), n=4, masts=1, high=14)
            elif kind == 2:
                # A cap: two steps and a blunt cone, light under its brim.
                for u, z0, z1, w in ((1.2, 0, 4, 1.2), (-2.4, 4, 11, 3), (-7, 11, 20, 7))[::k.by(1, 2, 1)]:
                    hull(k, [at_z(grown(e, u), h + z0 - .1), at_z(grown(e, u), h + (z0 + z1) / 2), at_z(grown(e, u - w), h + z1)], [(STONE, PLATES, SHELL)[z0 % 3], STONE], ROOF, TRIM)
                    less(k, -2)
                hem(k, grown(e, -2.2), h + 4.8, k.by(.25, .6, 1), WARM)
                mast_(k, x, y, h + 20, 16, r)
            else:
                # An open floor: tanks in a ring, a parapet.
                hull(k, [at_z(grown(e, .8), h - 3), at_z(grown(e, .8), h + 1.6), at_z(grown(e, -.6), h + 1.6), at_z(grown(e, -.6), h + .35)], [STONE, TRIM, TRIM], DECK, TRIM)
                less(k, -2)
                for j in range(k.by(6, 3, 0)):
                    a = TAU * j / k.by(6, 3, 1)
                    tank_(k, x + 13.5 * math.cos(a), y + 13.5 * math.sin(a), h, 4.6, 6 + 2 * (j % 3), r, 1, STONE) if k.near and j == i // 4 else drum_(k, x + 13.5 * math.cos(a), y + 13.5 * math.sin(a), [(4.6, h - .1), (4.6, h + 6 + 2 * (j % 3)), (1.6, h + 8 + 2 * (j % 3))], k.by(10, 6, 5), [(STONE, PLATES, SHELL)[j % 3], TRIM], TRIM)
                sheet(k, (x - 4, y - 4, h + .4), (8, 0, 0), (0, 8, 0), TUBE, (AMBER, FLOOD)[i % 2], (1, 1))
            if c > 60 or h > 400:
                # The windows of its outer sides, a slot of light in one.
                j = max(range(6), key=lambda q: spot(e, q, .5)[0] * math.cos(a) + spot(e, q, .5)[1] * math.sin(a))
                for q, n in ((j, 14), ((j + 1) % 6, 8)) if k.near else ():
                    pips(k, at, q, .1, .9, 110, h - 12, r, n)
                if i % 2 == 0:
                    slot(k, at, zs, (j + 5 * (i % 3 == 0)) % 6, .5, lerp(100, h, .35), h - 12, 1.3, (FLOOD, ICE)[i % 4 == 0])
        # Light where three columns meet, down in the streets; ways across.
        for i in range(6):
            a = TAU * (i + .5) / 6
            for R in (28.87, 57.74):
                x, y = on(R, a if R < 30 else TAU * i / 6 + PI / 6)
                z = min(h for (u, v), h in zip(cells, hs) if math.hypot(u - x, v - y) < 32) - 8
                ribbon(k, [(x, y, 94), (x, y, z)], [on(1, a, 0)] * 2, k.by(1.4, 1.6, 2), (FLOOD, ICE, TEAL)[i % 3])
        if k.near:
            for i in range(12):
                a = TAU * (i + .5) / 12
                x, y = on(110, a)
                if i % 3 == 0:
                    glare(k, x, y, 93, a + PI / 2, 4, 2, (FLOOD, WARM)[i % 2], 9)


def large6(k, p, s):
    """The winding stair: fourteen quarters set in a ring about a round court, each as much higher than the last as a house is high, so that the
    roofs make one stair, from the decks to the clouds; a lit street between any two, a dome in the court."""
    r, t = random.Random(s * 109 + 5), 380.0
    N = 14
    h = lambda i: 110 + 246 * (i / (N - 1)) ** 1.12
    O = lambda z: 151 - .16 * max(z - 60, 0)
    I = lambda z: 58 + .05 * max(z - 90, 0)
    W = (BANDS, PIERS, SHELL, STONE, PLATES)

    def wedge(i, g=2.6):
        a0, a1 = TAU * i / N + .3, TAU * (i + 1) / N + .3

        def at(z):
            R0, R1 = I(z), O(z)
            return [on(R0, a0 + g / R0), on(R1, a0 + g / R1), on(R1 * 1.012, (a0 + a1) / 2), on(R1, a1 - g / R1), on(R0, a1 - g / R0)]
        return at
    if k.far:
        with k.heap("body"):
            afar(k, t, ring(0, 0, 154, 8), 88)
        with laid(k):
            for i in range(N):
                at = wedge(i, 0)
                c = lambda z: [q for j, q in enumerate(at(z)) if j != 2]
                hull(k, [at_z(c(88), 86), at_z(c(h(i)), h(i))], W[i % 5], (ROOF, DECK, STONE)[i % 3], TRIM)
                less(k, -2)
            lump(k, ring(0, 0, 28, 6), 87, ring(0, 0, 16, 6), 128, STONE, SHELL)
            mast_(k, *on(80, TAU * 13.5 / N + .3), h(13), 36, r)
        return
    o = ring(0, 0, 155, 20)
    mass(k, r, [(0, o), (86, o)], t, wide=(7, 18), step=1.0, files=.14, wall=PLATES, mats=(None, STONE, PIERS), over=.5, low=40)
    with laid(k):
        hull(k, [at_z(grown(o, .9), 85.6), at_z(grown(o, .9), 87.2), at_z(grown(o, -1.2), 88.4)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        hem(k, grown(o, 1.0), 86.4, k.by(.2, .5, 1), WARM)
        for i in range(N):
            at, H = wedge(i), h(i)
            zs = (88, H) if H < 190 else (88, lerp(88, H, .55), H)
            bulk(k, r, [(z, at(z)) for z in zs], W[i % 5], wide=(4, 11), step=.9, chan=.12, files=.16, mats=(None, None, STONE, PLATES), over=.34, low=92, blind=(0, 3))
            e = at(H)
            a = TAU * (i + .5) / N + .3
            # Its roof: a deck behind a parapet, gardens along the outer side, huts, and the flight up to the next.
            with kept(k):
                g = [(.9, -3.4), (.9, 1.4), (-.5, 1.4), (-.5, .35)] if k.near else [(.9, -3.4), (.9, 1)]
                hull(k, [at_z(grown(e, u), H + z) for u, z in g], [STONE, TRIM, TRIM], (DECK, ROOF)[i % 2], TRIM)
                less(k, -2)
            R0, R1 = I(H), O(H)
            for j in range(k.by(5, 2, 0)):
                f = lerp(.18, .9, j / k.by(4, 1, 1))
                x, w = lerp(R0, R1, f), 6.2
                with k.at(turn=a + r.uniform(-.05, .05)):
                    if j % 2 == i % 2:
                        stand(k, x - 5, x + 5, -w, w * .5, H, H + 1.2, TRIM)
                        leafy(k)
                        if k.near:
                            for u in (-2.8, 2.6):
                                k.lathe([(.3, H + 1), (2.4, H + 3), (1.6, H + 6), (0, H + 7.4)], 6, TRIM, (x + u, r.uniform(-w * .7, 1)), flags=(0,))
                                leafy(k)
                                less(k, -1)
                    else:
                        z = H + r.uniform(4, 10)
                        stand(k, x - 6, x + 5, -w * 1.1, w * .8, H, z, (BANDS, STONE, SHELL, PLATES)[(i + j) % 4], ROOF)
                        if k.near:
                            stand(k, x - 3, x + 2, -w * .5, w * .4, z, z + 2, MACHINE, TRIM)
            if i < N - 1:
                # The flight.
                d = h(i + 1) - H
                b0, b1 = TAU * (i + .30) / N + .3, TAU * (i + 1.04) / N + .3
                R = R0 + 13
                with kept(k):
                    k.bar(on(R, b0, H), on(R, b1, H + d), 5, 1.6, STONE, DECK)
                    less(k, 0, 1)
                for u in (-2.4, 2.4) if k.near else (2.4,):
                    line(k, [on(R + u, b0, H + 1.6), on(R + u, b1, H + d + 1.6)], k.by(.16, .5, 1), WARM)
            if i == N - 1:
                crown(k, grown(e, -9), H, r, 10, 3, 6, FLOOD, n=6, masts=3, high=16)
            elif i in (4, 8, 11):
                x, y = on(lerp(R0, R1, .78), a + .06)
                mast_(k, x, y, H, 30, r, 3)
            # The street beside it, alight from end to end; balconies over the town.
            b = TAU * i / N + .3
            ribbon(k, [on(62, b, 89), on(148, b, 89)], [(0, 0, 1)] * 2, k.by(1.6, 2, 3), (WARM, AMBER, ICE)[i % 3])
            ribbon(k, [on(O(H) - 14, b, 92), on(O(H) - 14, b, H - 6)], [on(1, b, 0)] * 2, k.by(1.8, 2, 3), (FLOOD, ICE)[i % 2])
            z = 100 + r.uniform(0, 20)
            while k.near and z < H - 12:
                f = r.uniform(.05, .5)
                storey(k, at, r.choice((1, 2)), f, min(.94, f + r.uniform(.25, .8)), 4 * round(z / 4), 3.4, HALL + r.randrange(4), 1.5)
                z += r.uniform(22, 58)
            for j in range(int((H - 90) / 17) if k.near else 0):
                q, f, z = r.choice((1, 2)), r.uniform(.06, .7), 92 + 4 * r.randrange(max(1, int((H - 104) / 4)))
                slab_ = [(*spot(at(z + u), q, f + g, d), z + u) for u in (0, 1.4) for g, d in ((0, .2), (0, 3.4), (.24, 3.4), (.24, .2))]
                hull(k, [slab_[:4][::-1], slab_[4:][::-1]], (STONE, HULL, PLATES)[j % 3], DECK, TRIM)
        # The court: rings of steps, a round hall under a dome.
        n = k.by(32, 14, 6)
        k.lathe([(50, 88.3), (50, 89.4), (44, 89.4), (44, 90.6), (38, 90.6), (38, 91.8)], n, [STONE, DECK, STONE, DECK, STONE], top=DECK, flags=(0,))
        with kept(k):
            k.lathe([(27, 91.7), (27, 106), (28.6, 107), (28.6, 109), (26, 110), (24, 118), (18, 126), (9, 131), (4, 132), (4, 137), (1, 142)], n, [BANDS, TRIM, STONE, STONE, SHELL, STONE, SHELL, STONE, TRIM, STONE], flags=(0,))
        gallery(k, ring(0, 0, 27, n), 92, 5, HALL)
        hem(k, ring(0, 0, 28.7, n), 107.6, k.by(.3, .6, 1), AMBER)
        for i in range(k.by(14, 7, 0)):
            a = TAU * i / k.by(14, 7, 1)
            vane(k, a, [(26.8, 34, 91.6), (26.8, 31, 104), (24, 27.6, 114), (17.6, 19.4, 126)], 1.2, STONE)
            if k.near:
                glare(k, *on(46, a + .2), 90, a - PI / 2 + PI, 2, 1, WARM, 5)


def large7(k, p, s):
    """The four legs: a station over a crossing of two avenues, that run on through under it; four bent legs lean in to carry a shaft with eight
    ribs up to the clouds, and between them hangs a round town, lit from below."""
    r, t = random.Random(s * 113 + 7), 900.0
    D = bent([(0, 143), (86, 134), (200, 107), (320, 76), (420, 48), (484, 31)])
    A = bent([(0, 23), (86, 22), (200, 19), (320, 16), (420, 14), (484, 13)])
    B = bent([(0, 26), (86, 25), (200, 21), (320, 17), (420, 14), (484, 12)])
    legs = (0, 86, 200, 320, 420, 484)

    def leg(i):
        a = PI / 4 + PI / 2 * i
        c, s_ = math.cos(a), math.sin(a)
        return lambda z: [(x * c - y * s_, x * s_ + y * c) for x, y in soft(D(z), 0, 2 * A(z), 2 * B(z), 4, 1)]
    foot = lambda i, d=0: [(m * x, n * y) for x, y in ((15 + d, 15 + d), (134 - d, 15 + d), (134 - d, 94 - d), (94 - d, 134 - d), (15 + d, 134 - d)) for m, n in (((1, 1), (-1, 1), (-1, -1), (1, -1))[i],)][::1 if i % 2 == 0 else -1]
    S = [(472, 47, 640, 38), (650, 34.5, 772, 28), (780, 24.5, 850, 20)]
    if k.far:
        with k.heap("body"):
            k.cap = t
            f = lambda i: [q for j, q in enumerate(foot(i)) if j != 2]
            hull(k, [at_z(f(0), -.35 * t), at_z(f(0), 0), at_z(f(0), 84)], [UNDER, PLATES], ROOF, TRIM)
        with laid(k):
            for i in (1, 2, 3):
                hull(k, [at_z(f(i), 0), at_z(f(i), 84)], PLATES, ROOF, TRIM)
                less(k, -2)
            for i in range(4):
                a = PI / 4 + PI / 2 * i
                g = lambda z: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in rect(D(z) - A(z), D(z) + A(z), -B(z), B(z))]
                hull(k, [at_z(g(z), z) for z in (82, 270, 484)], [PIERS, STONE])
                less(k, -1, -2)
            for (z0, R0, z1, R1), m in zip(((472, 48, 650, 36), (649, 34, 860, 20)), (PLATES, STONE)):
                hull(k, [at_z(ring(0, 0, R0, 6), z0), at_z(ring(0, 0, R1, 6), z1)], m, STONE, MACHINE)
            hull(k, [at_z(ring(0, 0, 42, 6), 238), at_z(ring(0, 0, 36, 6), 296)], BANDS, STONE, TRIM)
            mast_(k, 0, 0, 859, 38, r)
        return
    q = foot(0)
    mass(k, r, [(0, q), (82, q)], t, wide=(6, 15), step=1.0, files=.14, wall=PLATES, mats=(None, STONE, PIERS), over=.6, low=20)
    with laid(k):
        for i in range(4):
            q = foot(i)
            if i:
                bulk(k, r, [(0, q), (82, q)], PLATES, wide=(6, 15), step=1.0, files=.14, mats=(None, STONE, PIERS), over=.6, low=20)
            hull(k, [at_z(grown(q, .8), 81.6), at_z(grown(q, .8), 83.4), at_z(grown(q, -1.2), 84.6)], [TRIM, STONE], ROOF, TRIM)
            less(k, -2)
            hem(k, grown(q, .9), 82.4, k.by(.2, .4, 1), AMBER)
            at = leg(i)
            bulk(k, r, [(z, at(z)) for z in (legs[1:] if k.near else (86, 200, 320, 484))], (PIERS, STONE)[i % 2], wide=(4, 11), step=.9, chan=.16, files=.12, mats=(None, STONE, PLATES), over=.55, low=96)
            # A shoe at its foot, a spine up its back, a slot of light on its inner side.
            g = at(86)
            hull(k, [at_z(grown(g, 7), 84), at_z(grown(g, 7), 92), at_z(grown(at(104), 1), 104)], [SHELL, STONE], TRIM, TRIM)
            less(k, -2)
            a = PI / 4 + PI / 2 * i
            vane(k, a, [(D(z) + A(z) - 1, D(z) + A(z) + d, z) for z, d in ((104, 5), (200, 5), (320, 4), (420, 3), (478, 1))], 5, PLATES, edge=(FLOOD, ICE)[i % 2])
            u = Vector(on(1, a, 0))
            ribbon(k, [u * (D(z) - A(z) - .9) + Vector((0, 0, z)) for z in (106, 200, 320, 420, 460)], [-u] * 5, k.by(1.8, 2.2, 3), FLOOD)
            for j, z in enumerate((132, 178, 246, 300, 372)) if k.near else ():
                storey(k, at, (3, 7)[(i + j) % 2], .1, .9, z, 4, HALL + (i + j) % 4, 1.8)
            for j in (1, 3, 5, 7) if k.near else ():
                pips(k, at, j, .1, .9, 110, 430, r, 12)
            # Rings that tie the four.
            b = a + PI / 2
            for z, w in ((168, 8), (348, 6)):
                R = D(z)
                c, d = Vector(on(R - 4, a, z)), Vector(on(R - 4, b, z))
                k.bar(c, d, w, w, (STONE, PLATES)[i % 2], ROOF)
                less(k, 0, 1)
                n_ = Vector(on(1, a + PI / 4, 0))
                e = [c.lerp(d, f) + n_ * (w / 2 + .1) for f in (.22, .78)]
                with k.wall(e[0].to_2d(), e[1].to_2d()):
                    l = (e[1] - e[0]).length
                    sheet(k, (0, z - 1.6, .1), (l, 0, 0), (0, 3.2, 0), STALL, HALL + i, (l, 3.2))
        # The round town, hung in the middle: a dish with light in it, three storeys of windows, a deck of houses, eight stays.
        n = k.by(32, 14, 6)
        with kept(k):
            k.lathe([(9, 226), (24, 229), (39, 238), (43, 246), (43, 262), (41, 263), (40, 280), (43, 281), (43, 285), (41, 286), (41, 284.4)], n, [MACHINE, PLATES, STONE, BANDS, TRIM, SHELL, TRIM, STONE, STONE, TRIM], top=DECK, flags=(0,))
        for R, z, w in ((40, 238.4, WARM), (25, 228.8, FLOOD), (43.1, 283, ICE)):
            hem(k, ring(0, 0, R, n), z, k.by(.5, .8, 1), w)
        gallery(k, ring(0, 0, 41, n), 264, 6, HALL + 2)
        yard(k, 20, 14, 38, 284.4, r, (4, 14))
        k.lathe([(6.5, 84), (6.5, 226)], k.by(12, 8, 6), PIERS, top=TRIM, flags=(0,))
        k.lathe([(9, 284), (8, 474)], k.by(12, 8, 6), STONE, top=TRIM, flags=(0,))
        for i in range(8):
            a = TAU * i / 8
            z = 330 if i % 2 else 400
            R = D(z) - A(z) if i % 2 else 9
            k.bar(on(41, a, 284), on(R, a, z), 1.5, 1.5, TRIM)
            less(k, 0, 1)
        for i in range(4):
            a = PI / 4 + PI / 2 * i
            k.bar(on(42, a, 254), on(D(254) - A(254) + 1, a, 254), 6, 4, STONE, ROOF)
            less(k, 0, 1)
        # The avenues under it.
        for a, b in (((-133, 0), (-8, 0)), ((8, 0), (133, 0)), ((0, -133), (0, -8)), ((0, 8), (0, 133))):
            for e in (-7, 7):
                n_ = (e, 0) if a[0] == b[0] else (0, e)
                line(k, [(a[0] + n_[0], a[1] + n_[1], 30), (b[0] + n_[0], b[1] + n_[1], 30)], k.by(.5, .8, 1.5), WARM)
        k.box(-133, 133, -14.6, 14.6, 10, 28, MACHINE, ROOF)
        k.box(-14.6, 14.6, -133, 133, 10, 28.2, MACHINE, ROOF)
        # The shaft: a shoulder where the four meet, three lengths with eight ribs, a joint of light between them.
        f = lambda R: ring(0, 0, R, 8, PI / 8)
        hull(k, [at_z(f(30), 456), at_z(f(50), 468), at_z(f(50), 474), at_z(f(47), 478)], [MACHINE, STONE, STONE], ROOF, MACHINE)
        hem(k, f(50.2), 471, k.by(.4, .8, 1), FLOOD)
        for i, (z0, R0, z1, R1) in enumerate(S):
            at, zs = bulk(k, r, [(z0, f(R0)), (z1, f(R1))], (PLATES, STONE, SHELL)[i], wide=(4, 9), step=.9, files=.2, mats=(None, STONE, PIERS), over=.8)
            for j in range(0, 8, k.by(1, 2, 2)):
                a = PI / 8 + TAU * j / 8
                vane(k, a, [(R0 - 3, R0 + 5 - i, z0 + 3), (R1 - 3, R1 + 4 - i, z1 - 12), (R1 - 3, R1 - .4, z1 + 2)], 3.4 - .7 * i, (STONE, PIERS)[j % 2], edge=(ICE, None)[j % 2] if i == 1 else None)
            for j in (0, 2, 4, 6):
                slot(k, at, zs, j, .5, lerp(z0, z1, .12), lerp(z0, z1, .9), 1.8 - .4 * i, FLOOD)
            if i < 2:
                o = f(S[i + 1][1])
                hull(k, [at_z(grown(f(R1), .8), z1 - 2), at_z(grown(f(R1), .8), z1), at_z(grown(f(R1), -2), z1 + 1)], [STONE, TRIM], ROOF, TRIM)
                hull(k, [at_z(o, z1 + .8), at_z(o, S[i + 1][0] + .2)], MACHINE)
                less(k, -1, -2)
                gallery(k, o, z1 + 1.6, 5, HALL + i, .4)
        crown(k, f(20), 850, r, 10, 3, 7, FLOOD, n=7, masts=4, high=26)
        for j in range(k.by(8, 4, 0)):
            vane(k, PI / 8 + TAU * j / k.by(8, 4, 1), [(16, 21.4, 848), (15, 19, 866), (13.4, 14.2, 882)], 1.0, STONE)
        mast_(k, 0, 0, 854, 45, r, 4)


def large8(k, p, s):
    """The split shell: one great pointed round of steel, cut in four from its head to the ground by two streets as narrow as they are deep; outside
    armour and ribs, inside sheer walls full of windows; a needle stands where the streets cross."""
    r, t = random.Random(s * 127 + 1), 540.0
    R = lambda z: 141 * (1 - (max(z, 0) / 590) ** 1.75)
    G = 12.0
    tops = (490, 384, 312, 440)
    m = k.by(6, 4, 2)

    def quarter(i, e=1.0, g=G):
        c, s_ = ((1, 0), (0, 1), (-1, 0), (0, -1))[i]

        def at(z):
            q = R(z) * e
            b = math.asin(min(g / q, .7))
            o = [(g, g)] + [on(q, lerp(b, PI / 2 - b, j / m)) for j in range(m + 1)]
            return [(x * c - y * s_, x * s_ + y * c) for x, y in o]
        return at
    if k.far:
        with k.heap("body"):
            afar(k, t, ring(0, 0, 144, 8), 84)
        with laid(k):
            for i in range(4):
                at = quarter(i)
                zs = [82, lerp(82, tops[i], .55), tops[i]]
                hull(k, [at_z(at(z), z) for z in zs], (SHELL, STONE, PIERS, PLATES)[i], STONE, TRIM, {0: BANDS, 3: BANDS})
                less(k, -2)
            hull(k, [at_z(ring(0, 0, 7, 4), 84), at_z(ring(0, 0, 3, 4), 534)], TRIM)
            less(k, -1, -2)
            for x, y, w in ((0, -1, FLOOD), (1, 0, ICE), (0, 1, FLOOD), (-1, 0, ICE)):
                strip(k, [(x * R(z) * .8, y * R(z) * .8, z) for z in (86, 380)], (x, y, 0), 5, w)
        return
    o = ring(0, 0, 146.5, 20)
    mass(k, r, [(0, o), (82, o)], t, wide=(7, 18), step=1.0, files=.14, wall=PLATES, mats=(None, STONE, PIERS), over=.5, low=40)
    with laid(k):
        hull(k, [at_z(grown(o, .8), 81.6), at_z(grown(o, .8), 83.2), at_z(grown(o, -1.2), 84.2)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        hem(k, grown(o, .9), 82.4, k.by(.2, .5, 1), TEAL)
        for i in range(4):
            H = tops[i]
            joints = [84] + [lerp(84, H, f) for f in ((.36, .68) if i != 2 else (.5,))] + [H]
            n = m + 2
            for q, (z0, z1) in enumerate(zip(joints, joints[1:])):
                e = 1 - .035 * q
                at = quarter(i, e, G + 1.2 * q)
                hs = [z0, lerp(z0, z1, .5), z1] if k.near else [z0, z1]
                skin_ = ((SHELL, STONE, PIERS), (PLATES, SHELL, STONE), (STONE, PIERS), (PIERS, PLATES, SHELL))[i][q]
                # (Its two inner walls are of windows from end to end.)
                P = []
                for j in range(n):
                    l = math.dist(at(z0)[j], at(z0)[(j + 1) % n])
                    if j in (0, n - 1):
                        c = max(2, round(l / 13))
                        P.append([(u / c, (u + 1) / c, (0.0, -.9)[u % 2], (STONE, BANDS)[u % 2]) for u in range(c)])
                        P[-1] = [(0.0, .04, 0.0, None)] + [(max(a, .04), min(b, .96), d, w) for a, b, d, w in P[-1]] + [(.96, 1.0, 0.0, None)]
                    else:
                        P.append([(0.0, .07, 0.0, TRIM), (.07, .52, .5, None), (.52, .60, -.8, BANDS), (.60, .93, .9, (STONE, PLATES, SHELL)[(i + j + q) % 3]), (.93, 1.0, 0.0, TRIM)] if k.near else [(0.0, 1.0, 0.0, None)])
                if k.near:
                    shaft(k, at, hs, r, None, step=.8, wall=skin_, over=0, P=P)
                else:
                    with kept(k):
                        hull(k, [at_z(at(z), z) for z in hs], skin_, ROOF, TRIM, {0: BANDS, n - 1: BANDS})
                        less(k, -2)
                # At each joint a terrace, a storey of light under the next length.
                c = at(z1)
                if k.near:
                    hull(k, [at_z(grown(c, .5), z1 - 3), at_z(grown(c, 1.8), z1 - 2), at_z(grown(c, 1.8), z1 + 1.2), at_z(grown(c, .4), z1 + 1.2), at_z(grown(c, .4), z1 + .35)], [TRIM, STONE, TRIM, TRIM], (DECK, ROOF)[q % 2], TRIM)
                    less(k, -2)
                if q + 2 < len(joints):
                    b = quarter(i, e - .035, G + 1.2 * q + 1.2)(z1)
                    gallery(k, grown(b, .9), z1 + .2, 5, HALL + (i + q) % 4, posts=False, some=range(1, n - 1))
                for j in range(k.by(3, 2, 0)):
                    # Ribs over the armour.
                    a = PI / 2 * i + lerp(.32, PI / 2 - .32, j / k.by(2, 1, 1))
                    us = [lerp(z0, z1, f) for f in ((0, .33, .66, .96, 1) if k.near else (0, .5, 1))]
                    vane(k, a, [(R(z) * e * .97, R(z) * e + (4 if z < us[-1] else .4), z) for z in us], 3 - .5 * q, (STONE, PLATES)[j % 2], edge=(None, ICE, None)[j] if q < 2 else None)
                if k.near:
                    for j in range(16):
                        # Boxes and lit rooms that hang out of it.
                        b, z, w = PI / 2 * i + r.uniform(.16, PI / 2 - .16), z0 + 4 * r.randrange(2, max(3, int((z1 - z0) / 4) - 3)), r.uniform(2, 5)
                        with k.at(turn=b):
                            x = R(z) * e
                            k.box(x - 5, x + r.uniform(1.6, 3), -w, w, z, z + r.choice((3.4, 7.4)), (PLATES, STONE, MACHINE, HULL)[j % 4], ROOF)
                            less(k, 0, 5)
                            u = k.heaps[k.into][-1].v
                            d = max(math.cos(b) * v.x + math.sin(b) * v.y for v in u)
                            if j % 2:
                                raw(k, [(d + .06, -w * .7, z + 1), (d + .06, w * .7, z + 1), (d + .06, w * .7, z + 2.6), (d + .06, -w * .7, z + 2.6)], [((0, 1, 2, 3), LAMP, 0, None)])
            # Its head, drawn in.
            c = quarter(i, 1 - .035 * (len(joints) - 2), G + 1.2 * (len(joints) - 2))(H)
            crown(k, grown(c, -1), H, r, (22, 15, 12, 18)[i], 4, 7, (FLOOD, ICE, AMBER, FLOOD)[i], .35, on(-1, PI / 2 * i + PI / 4), n=7, masts=2, high=18)
        # The two streets: lines of light, bridges from wall to wall, never two in line.
        for i in range(4):
            a = PI / 2 * i
            u, w = Vector(on(1, a, 0)), Vector(on(1, a + PI / 2, 0))
            for e in (-8, 8):
                line(k, [u * 14 + w * e + Vector((0, 0, 85)), u * 138 + w * e + Vector((0, 0, 85))], k.by(.4, .7, 1), (WARM, AMBER)[i % 2])
            low = min(tops[i], tops[i - 1])
            ribbon(k, [u * R(z) * .72 + Vector((0, 0, z)) for z in (90, low * .6, low - 14)], [u] * 3, k.by(1.8, 2.4, 3), (FLOOD, ICE)[i % 2])
            for j in range(k.by(9, 4, 0)):
                z = lerp(104, low - 30, j / k.by(8, 3, 1))
                x = R(z) * lerp(.35, .9, (j * .618 + .2 * i) % 1)
                c = u * x + Vector((0, 0, z))
                k.bar(c - w * 17, c + w * 17, 7, 5, (STONE, PLATES, SHELL)[j % 3], ROOF)
                less(k, 0, 1)
                for e in (-3.6, 3.6) if k.near else (3.6,):
                    d = c + u * e
                    with k.wall((d - w * 11.4).to_2d(), (d + w * 11.4).to_2d()) if e > 0 else k.wall((d + w * 11.4).to_2d(), (d - w * 11.4).to_2d()):
                        sheet(k, (0, z - 1.4, .05), (22.8, 0, 0), (0, 2.8, 0), STALL, HALL + j % 4, (22.8, 2.8))
        # The needle.
        n = k.by(12, 8, 6)
        with kept(k):
            k.lathe([(10, 84), (10, 120), (6, 126), (4.6, 330), (3.6, 334), (2.6, 500), (.4, 534)], n, [STONE, TRIM, PIERS, TRIM, STONE, PLATES], flags=(0,))
        for z in range(150, 500, k.by(35, 90, 999)):
            q = 5.8 if z < 330 else 4.0
            drum_(k, 0, 0, [(q, z), (q + 1, z + 1), (q + 1, z + 3), (q, z + 4)], n, [TRIM, STONE, TRIM], TRIM)
            hem(k, ring(0, 0, q + 1.1, n), z + 2, k.by(.25, .6, 1), FLOOD)
        beacon(k, 0, 0, 535, .8)
