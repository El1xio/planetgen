"""Style "utopie": twelve more monuments, each with a plan of its own: a clover in stages, a trunk on eight roots, a
fork, a star of three points, four three-sided houses turned on one another, seven shafts cut in stairs, a compass of
ridges, a pinwheel; then, as wide as several blocks, sails in echelon, a hill in a net, a cone quartered by gorges, a
wall that winds. All widest at the foot, finest at the top. The words are those of recettes_utopie.py and, below, those
of a skin given by a function."""
import math
import random
from mathutils import Vector
from kit import BANDS, ENGINE, HULL, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, lerp, ring
from recettes_neon import laid, less
from recettes_utopie import AMBER, COLD, CORE, CYAN, LEAVES, WARM, arc_bed, at_height, crownlights, cut, drum, gorge, halo, inside, link, lit, pad, patch, pool, street, tube, wing
from recettes_utopie import bed as any_bed


def tree(k, x, y, z, r, rnd, kind=None):
    """A tree of a tower, in leaf from the ground up: the plan draws a tower out to three times its height, and a crown
    on a pale thin trunk would seem to float before the wall."""
    n = k.by(7, 5, 4)
    a, j = rnd.uniform(0, TAU), [rnd.uniform(.84, 1.14) for _ in range(7)]
    tall = r * rnd.uniform(1.35, 2.0)
    o = lambda q: [(x + r * q * j[i] * math.cos(a + TAU * i / n), y + r * q * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    k.loft([(o(.52), z - .15), (o(.80), z + tall * .30), (o(.58), z + tall * .68), ([(x, y)], z + tall)] if k.near else [(o(.66), z - .15), (o(.74), z + tall * .4), ([(x, y)], z + tall)], TRIM, flags=(1,))
    less(k, -1)
    lit(k, LEAVES)


def bed(k, o, z, rnd, h=.8, trees=0, bushes=0, size=(1.6, 2.8), kind=None, free=None):
    """A bed with such trees in it; free: where none may stand."""
    if k.near or k.far:
        any_bed(k, o, z, rnd, h, 0, bushes, size)
    else:
        k.loft([(o, z - .2), (o, z + h)], STONE, TRIM, TRIM)
        less(k, -2)
        lit(k, LEAVES, -1)
    xs, ys = [p[0] for p in o], [p[1] for p in o]
    for _ in range(trees if k.near else 0):
        for _ in range(12):
            x, y, q = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys)), rnd.uniform(*size)
            if inside(o, x, y, q * .5) and not (free and free(x, y)):
                tree(k, x, y, z + h + .2, q, rnd)
                break


def tufts(k, cx, cy, r0, r1, z, r, n, size=(2.4, 4.2)):
    """Such trees in a ring, on a terrace."""
    m = k.by(n, max(2, n // 5), 0)
    for i in range(m):
        a, q = TAU * (i + r.uniform(-.3, .3)) / m, r.uniform(r0, r1)
        tree(k, cx + q * math.cos(a), cy + q * math.sin(a), z, r.uniform(*size), r)


def kept(k, since=-1):
    """What has been laid last goes before the rest when room is short."""
    for x in k.heaps[k.into][since:]:
        x.hi = [a + 900.0 for a in x.hi]


# ---- Words: a skin, S(u, z, e): where it is at u (0 to 1, all round), at a height, e metres out of it ----

def way_of(prof, n=40):
    """Measures by height, smoothed: (height, one, another...)."""
    w = curve(prof, n)
    return lambda z: at_height(w, z)


def around(k, near, middle, far, off=0.0):
    n = k.by(near, middle, far)
    return [(i + off) / n for i in range(n)]


def heights(z0, z1, n):
    return [lerp(z0, z1, i / n) for i in range(n + 1)]


def hull(k, S, us, zs, mat=SHELL, top=STONE, marks=None, belts=(), under=False):
    """The skin itself. belts: (from, to) of what is rooms, for the levels where `belt` lays nothing."""
    if k.far and belts:
        zs = sorted(set(zs) | {z for b in belts for z in b if zs[0] < z < zs[-1]})
    mats = [BANDS if k.far and any(a - .1 <= lo and hi <= b + .1 for a, b in belts) else mat for lo, hi in zip(zs, zs[1:])]
    k.loft([([S(u, z, 0) for u in us], z) for z in zs], mats, top, TRIM, (1,), None, marks)
    if not under:
        less(k, -2)
    kept(k)


def belt(k, S, us, z, floors, deep=1.0, lip=2.4):
    """Storeys all round behind their balconies: a floor of pale stone to every second one."""
    if k.far:
        return
    n = max(1, floors // 2) if k.near else 1
    h = 4.0 * floors
    if not k.near:
        q = [(deep, 0), (deep, h - 1), (lip, h)] if floors < 5 else [(deep, 0), (deep, h * .46), (lip, h * .46), (lip, h * .56), (deep, h * .58), (deep, h - 1), (lip, h)]
        k.loft([([S(u, z + y, e) for u in us], z + y) for e, y in q], [BANDS, STONE, STONE, STONE, BANDS, STONE] if floors > 4 else [BANDS, STONE], STONE, STONE, (1, 0))
        return less(k, -2)
    k.loft([([S(u, z + h * j / n, deep) for u in us], z + h * j / n) for j in range(n + 1)], BANDS, TRIM, TRIM, (1,))
    less(k, -1, -2)
    for j in range(n + 1):
        e, y = lip + (.8 if j in (0, n) else 0), z + h * j / n
        o = [S(u, y, e) for u in us]
        k.loft([(o, y - 1.1), (o, y + 1.1)], STONE, STONE, STONE)


def lip(k, S, us, z, out=1.6, tall=3.0, mat=STONE):
    """A rim that crowns a stage, a hair out of it."""
    k.loft([([S(u, z - tall, .05) for u in us], z - tall), ([S(u, z - tall * .5, out) for u in us], z - tall * .5), ([S(u, z, out) for u in us], z + .5), ([S(u, z, out - 1.2) for u in us], z + .5)] if k.near else [([S(u, z - tall, .05) for u in us], z - tall), ([S(u, z, out) for u in us], z + .5)], mat, ROOF, TRIM)
    less(k, -2)


def seam(k, S, u, z0, z1, colour, n=(10, 4, 1), r=(.55, .8, 1.3), e=.35):
    """A line of light up a skin."""
    p = [(*S(u, z, e), z) for z in heights(z0, z1, k.by(*n))]
    for a, b in zip(p, p[1:]):
        tube(k, a, b, k.by(*r), colour)


def crown(k, S, us, z, colour, e=.4, r=(.4, .5, .6)):
    """A line of light round a skin."""
    if k.far:
        return
    w = k.by(*r)
    k.loft([([S(u, z, e) for u in us], z - w), ([S(u, z, e + w) for u in us], z), ([S(u, z, e) for u in us], z + w)], TRIM, flags=(1,))
    less(k, -1, -2)
    lit(k, colour)


def sheet(k, S, u0, u1, z0, z1, d, mat, edge=STONE, n=(4, 3)):
    """A plate that follows a skin."""
    patch(k, [(0, 0), (3000, 0)], lambda z, *_: (None, lambda y, e: S(y, z, e)), u0, u1, z0, z1, d, mat, edge, n)


def dressed(k, S, r, n, z0, z1, size, free=(), deep=1.0):
    """What gives a skin its scale: long plates, galleries of rooms under ledges, a plate of paint now and then. size:
    how much of the round one takes; free: (from, to) of the round where nothing goes."""
    for i in range(k.by(n, n // 5, 0)):
        for _ in range(14):
            a = r.random()
            b = a + size * r.uniform(.6, 1.5)
            if not any(a < d + q and c + q < b for c, d in free for q in (-1, 0, 1)):
                break
        else:
            continue
        z, what = 4 * round(lerp(z0, z1, (i + r.random()) / k.by(n, max(1, n // 5), 1)) / 4), r.random()
        if what < .42:
            sheet(k, S, a, b, z, z + r.uniform(20, 60), r.uniform(1.0, 2.2) * deep, r.choice((SHELL, STONE, SHELL, PLATES)))
        elif what < .93:
            m = r.choice((2, 3, 4, 5))
            sheet(k, S, a, b, z, z + 8 * m, .5, BANDS)
            for j in range(m + 1) if k.near else (0, m):
                sheet(k, S, a - size * .03, b + size * .03, z + 8 * j - .6, z + 8 * j + .7, (2.6 if j % m else 3.2) * deep, STONE, STONE, (4, 1))
        else:
            sheet(k, S, a, a + (b - a) * .45, z, z + r.uniform(20, 46), .8, HULL, HULL)


def plinth(k, S, us, z, tall, line=WARM):
    """The foot of a monument, by its own outline: storeys between belts, a rim, a line of light."""
    o = lambda e: [S(u, z, e) for u in us]
    with k.heap("body"):
        if k.far:
            k.loft([(o(0), -.35 * tall), (o(0), 0), (o(0), z)], [UNDER, PIERS], ROOF, TRIM)
        else:
            p = [(-2.4, -.35 * tall), (-2.4, 0), (-2.4, z * .44), (0, z * .48), (0, z * .55), (-3, z * .55), (-3, z * .78), (0, z * .83), (0, z * .92), (-1.2, z)] if k.near else [(-2.4, -.35 * tall), (-2.4, 0), (-2.4, z * .46), (0, z * .52), (-3, z * .56), (-3, z * .78), (0, z * .85), (0, z)]
            k.loft([(o(e), h) for e, h in p], [UNDER, PIERS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE] if k.near else [UNDER, PIERS, STONE, STONE, BANDS, STONE, STONE], ROOF, TRIM, (1,))
    with laid(k):
        crown(k, S, us, z * .875, line, .1)


def open_(k, v, f):
    """Faces as they are given, open or not."""
    k.put(v, list(f))
    k.heaps[k.into][-1].f = [(tuple(c), m, g, uv) for c, m, g, uv in f]


def swept(k, S, us, rows, mats, stripe=None, colour=HULL):
    """A skin open at both ends whose bands may rise and fall as they go round. rows: (height, how far out, lift):
    lift is multiplied by S.lift(u); mats: one to a band; stripe: the side that is painted where it is not rooms."""
    n = len(us)
    v = [(*S(u, z, e), z + up * S.lift(u)) for z, e, up in rows for u in us]
    f, u = [], [0.0]
    for q in range(n):
        u.append(u[-1] + math.dist(v[q][:2], v[(q + 1) % n][:2]))
    for j, m in enumerate(mats):
        for q in range(n):
            c = (j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q)
            uv = [(u[q], v[c[0]][2]), (u[q + 1], v[c[1]][2]), (u[q + 1], v[c[2]][2]), (u[q], v[c[3]][2])]
            f.append((c, colour if q == stripe and m == SHELL else m, 1, uv))
    open_(k, v, f)
    kept(k)


# ---- Towers ----

def tour11(k, p, s):
    """A clover in five stages: three round lobes grown together, drawn in five times on the way up, a garden on every
    lobe; in the three creases a thread of light from the foot to the head."""
    r, t = random.Random(s * 7 + 1101), 940.0
    A = .5

    def clover(R, turn=.35):
        def S(u, z, e=0.0):
            a = TAU * u
            f = (a + PI / 3) % (TAU / 3) - PI / 3
            q = R(z) * (A * math.cos(f) + math.sqrt((1 - A) ** 2 - (A * math.sin(f)) ** 2)) + e
            return q * math.cos(a + turn), q * math.sin(a + turn)
        return S
    us = around(k, 36, 12, 6)
    plinth(k, clover(lambda z: 84.0), us, 92, t, COLD)
    stages = [(92, 318, 70, 64), (318, 512, 55, 50), (512, 676, 42, 38), (676, 806, 30.5, 27), (806, 890, 20, 17)]
    rows = [[(100, 4)], [(428, 7)], [(632, 4)], [], []]
    with laid(k):
        for i, (z0, z1, R0, R1) in enumerate(stages):
            S = clover(lambda z, a=z0, b=z1, c=R0, d=R1: lerp(c, d, max(0, min(1, (z - a) / (b - a)))))
            hull(k, S, us, heights(z0 - .3, z1, k.by(4, 2, 1)), SHELL, ROOF, belts=[(rows[i][-1][0], rows[i][-1][0] + 4 * rows[i][-1][1])] if i < 2 else ())
            for j in range(3):
                if not k.far or i < 2:
                    seam(k, S, (j + .5) / 3, z0 + 4, z1 - 5, COLD, (1, 1, 1), (.9, 1.2, 1.6), 1.2)
                    kept(k)
            if k.far:
                continue
            lip(k, S, us, z1)
            for z, f in rows[i]:
                belt(k, S, us, z, f)
            if k.near:
                # A long plate of paint on one lobe, plates between the belts.
                sheet(k, S, .315, .352, z0 + 6, z1 - 6, 3.4, HULL, HULL, (2, 5))
                dressed(k, S, r, (12, 9, 6, 3, 0)[i], z0 + 30, z1 - 50, .07, [(q / 3 + 1 / 6 - .03, q / 3 + 1 / 6 + .03) for q in range(3)] + [(.30, .37)])
            if i < 4:
                Rn = stages[i + 1][2]
                for j in range(3):
                    a = j * TAU / 3 + .35
                    c = (A * R1 * math.cos(a), A * R1 * math.sin(a))
                    q = (1 - A) * R1
                    w = min(R1 - Rn - 3, 8)
                    if w > 2.5:
                        arc_bed(k, *c, q - w - 1.6, q - 1.6, a - .8, a + .8, z1 + .3, 1.0, 6, r)
                        for e in (-.6, -.2, .2, .6) if k.near else (0,):
                            tree(k, c[0] + (q - w * .5 - 1.6) * math.cos(a + e), c[1] + (q - w * .5 - 1.6) * math.sin(a + e), z1 + 1.2, r.uniform(2.2, 3.4), r)
        S = clover(lambda z: lerp(14, 1.0, max(0, (z - 890) / 40)))
        k.loft([([S(u, z, 0) for u in us], z) for z in ((889.7, 912, 930) if not k.far else (889.7, 930))], [SHELL, STONE], STONE, TRIM, (1,))
        less(k, -2)
        crownlights(k, 0, 0, 926, 12, .5)
        if k.far:
            return
        for j in range(3):
            a = j * TAU / 3 + .35
            c = (.5 * 84 * math.cos(a), .5 * 84 * math.sin(a))
            tufts(k, *c, 33, 38, 92, r, 5, (2.4, 3.6)) if k.near else None
            pad(k, 73 * math.cos(a), 73 * math.sin(a), 98, 8.5, j, 5.8)


def tour12(k, p, s):
    """A trunk that stands on eight roots: a broad round shaft held by eight great curved buttresses that spring from
    it and come down far out; one sees through under them, and a line of light runs up the shaft behind each."""
    r, t = random.Random(s * 5 + 1102), 640.0
    drum(k, 104, 84, t, r, trees=30, inner=60, n=32, lines=WARM)
    R = way_of([(60, 50), (150, 46), (280, 43), (400, 38), (500, 29), (570, 17), (612, 6)])
    S = lambda u, z, e=0.0: ((R(z)[0] + e) * math.cos(TAU * u), (R(z)[0] + e) * math.sin(TAU * u))
    us = around(k, 32, 16, 8, .5)
    N = 8
    with laid(k):
        hull(k, S, us, k.by(heights(83.7, 612, 20), [83.7, 190, 260, 330, 404, 466, 505, 560, 612], [83.7, 420, 520, 612]), SHELL, STONE, belts=[(420, 456)])
        for z, f in ((92, 5), (200, 9), (420, 9), (524, 4)) if not k.far else ():
            belt(k, S, us, z, f)
            if z == 420:
                kept(k)
        for z, c in ((408, WARM), (512, COLD)):
            crown(k, S, us, z, c, .6, (.6, .8, 1))
        crownlights(k, 0, 0, 610, 26, .7)
    back = way_of([(20, 101), (100, 99), (150, 91), (210, 77), (280, 61), (350, 49), (420, 40.6), (470, 35)])
    for i in range(N if not k.far else 8):
        a = TAU * i / N
        top = 470 if i % 2 == 0 else 408
        with laid(k), k.at(0, 0, 0, a):
            zs = heights(80, top, k.by(14, 6, 3))
            rings = []
            for z in zs:
                f = (z - 80) / 390
                b, d, w = back(z)[0], lerp(23, 9, f), lerp(19, 6, f)
                if z == top:
                    b, d, w = back(z)[0] - 1, 3, 1.4
                c = min(w * .3, d * .3)
                x0, x1 = b - d, b
                rings.append(([(x0, -w * .36), (x1 - c, -w / 2), (x1, -w / 2 + c), (x1, w / 2 - c), (x1 - c, w / 2), (x0, w * .36)] if not k.far else [(x0, -w * .4), (x1, -w * .5), (x1, w * .5), (x0, w * .4)], z))
            k.loft(rings, SHELL, STONE, TRIM, (0,) if k.far else (1,), None, {2: HULL} if i % 4 == 0 and not k.far else {1: HULL} if i % 4 == 0 else {5: PIERS} if not k.far else None)
            less(k, -1, -2) if k.far else less(k, -2)
            # The line on the shaft behind it, seen under the arch.
            q = [(R(z)[0] + .8, 0, z) for z in heights(92, 300 if i % 2 else 356, k.by(6, 3, 1))]
            if not k.far or i % 2 == 0:
                for b, c in zip(q, q[1:]):
                    tube(k, b, c, k.by(.8, 1.1, 1.8), (COLD, WARM)[i % 2])
            if k.far:
                continue
            for j, z in enumerate((132, 188, 244)):
                # Ways of rooms from the shaft to the root, trees on them.
                if (i + j) % 2 == 0 and back(z)[0] - 20 > R(z)[0] + 3:
                    link(k, (R(z)[0] - 1, 0), (back(z)[0] - 14, 0), z, z, 9, 8, line=(WARM, CYAN)[j % 2])
                    if k.near:
                        tree(k, (R(z)[0] + back(z)[0] - 16) / 2, 0, z + 7.8, 2.4, r)
            if k.near:
                # Galleries in its two cheeks, ledges across its back.
                for j in (0, 1, 3, 4):
                    z = 100 + 44 * j + 6 * (i % 3)
                    f = (z - 80) / 390
                    b, w = back(z)[0], lerp(19, 6, f)
                    if z < top - 40:
                        k.box(b - lerp(17, 7, f), b - lerp(5, 2, f), -w / 2 - .7, w / 2 + .7, z, z + 12, BANDS, STONE)
                        for y in (z - .8, z + 5.6, z + 12):
                            k.box(b - lerp(18, 8, f), b - lerp(4, 1.6, f), -w / 2 - 1.7, w / 2 + 1.7, y, y + .9, STONE)
    with laid(k):
        if not k.far:
            for i in range(4):
                a = TAU * (2 * i + .5) / N
                pad(k, 90 * math.cos(a), 90 * math.sin(a), 92, 10, i % 3, 8)


def tour13(k, p, s):
    """A fork: one broad body to a third of its height, then two horns, one higher than the other, a deep curved cleft
    between them; gardens slung across it, the cleft edged with light that goes on down the front as a thread."""
    r, t = random.Random(s * 3 + 1103), 700.0
    oval_ = lambda u, z, e=0.0: ((88 + e) * math.copysign(abs(math.cos(TAU * u)) ** .85, math.cos(TAU * u)), (62 + e) * math.copysign(abs(math.sin(TAU * u)) ** .85, math.sin(TAU * u)))
    plinth(k, oval_, around(k, 32, 16, 8, .5), 90, t, WARM)
    Z = 288.0
    skins = []
    for i, h in enumerate((700, 596)):
        g = 1 if i == 0 else -1
        a_ = way_of([(60, 78), (180, 75), (300, 69), (420, 60.5), (540, 49), (640, 37), (700, 28)])
        b_ = way_of([(60, 47), (200, 43), (340, 36), (480, 27), (600, 17), (700, 8)])
        c_ = lambda z, h=h: 0.0 if z <= Z else (a_(h)[0] - 2.0) * ((z - Z) / (h - Z)) ** .43

        def S(u, z, e=0.0, g=g, h=h, c_=c_):
            # u from 0 to 1: the round back, from front to rear; its two ends are the lips of the cleft.
            f = PI * (u - .5)
            a, b, c = a_(z)[0], b_(z)[0], c_(z)
            b *= 1 if z < Z else max(.12, 1 - ((z - Z) / (h - Z)) ** 2.2 * .75)
            x, y = c + (a - c + e) * math.cos(f) ** .8, (b + e) * math.sin(f)
            return (g * x, g * y)
        skins.append((S, h, c_, g))
        n = k.by(14, 7, 3)
        us = [i_ / n for i_ in range(n + 1)]
        zs = [89.7, 150, 220, Z] + [Z + (h - Z) * f for f in ((.02, .06, .13, .22, .33, .45, .58, .70, .81, .90, .96, 1) if k.near else (.06, .22, .45, .70, .90, 1) if not k.far else (.12, .5, 1))]
        if k.far:
            zs = [89.7] + zs[3:]
        with laid(k):
            k.loft([([S(u, z) for u in us], z) for z in zs], SHELL, STONE, TRIM, (1,), None, {n: PIERS, **({n // 2 + 1: HULL} if i == 0 and not k.far else {})})
            less(k, -2)
            # The lip of the cleft, lit; one to a horn, at the front of one and the rear of the other.
            q = [z for z in zs if z >= Z and z < h * .94] if not k.far else zs[1:-1]
            for e in ((0, 1) if not k.far else (0,)):
                way = [(*S(e, z, .5), z) for z in q]
                if e == 0:
                    way = [(*S(e, 104, .6), 104)] + way
                for a, b in zip(way, way[1:]):
                    tube(k, a, b, k.by(.6, .9, 1.5), (COLD, WARM)[i])
            if k.far:
                continue
            for z, f in ((100, 5), (148, 7), (228, 5), (316, 6), (404, 5), (468, 6), (532, 4)):
                if z < h - 90:
                    belt_half(k, S, us, z, f)
            if k.near:
                dressed(k, S, r, 16, 130, h * .72, .13, [(-.02, .06), (.94, 1.02), (.46, .60)])
    with laid(k):
        if k.far:
            return
        for z in (330, 392, 456, 512):
            # Gardens slung from horn to horn.
            w0, w1 = skins[0][2](z), skins[1][2](z)
            d = b_(z)[0] * .62
            k.box(-w1 - 2, w0 + 2, -d, d, z, z + 1.8, STONE, ROOF)
            k.box(-w1 - 2, w0 + 2, -d + 2, d - 2, z - 8, z + .1, BANDS, STONE)
            tube(k, (-w1, -d - .3, z + .9), (w0, -d - .3, z + .9), k.by(.3, .45, .6), WARM)
            tube(k, (-w1, d + .3, z + .9), (w0, d + .3, z + .9), k.by(.3, .45, .6), WARM)
            for i in range(k.by(6, 2, 0)):
                tree(k, lerp(-w1 + 4, w0 - 4, i / k.by(5, 1, 1)), r.uniform(-.5, .5) * d, z + 1.7, r.uniform(2.6, 4.0), r)
        for x, y in ((0, 52), (0, -52)):
            bed(k, cut(x - 22, x + 22, y - 5, y + 5, 4), 90, r, 1.0, 7, 3, (2.2, 3.4))
        for x, y in ((56, 40), (-56, -40)):
            pad(k, x * 1.08, y * 1.08, 97, 8, 2, 6.8)


def belt_half(k, S, us, z, floors):
    """`belt`, on a skin that is a back and not a round: its inner side stays bare."""
    n = max(1, floors // 2) if k.near else 1
    h = 4.0 * floors
    sheet(k, S, .05, .95, z, z + h, .8, BANDS, STONE, (12, 2) if k.near else (5, 1))
    for j in range(n + 1):
        y = z + h * j / n
        o = [S(lerp(.03, .97, u), y, 2.4 + (.8 if j in (0, n) else 0)) for u in us]
        k.loft([(o, y - .7), (o, y + .7)], STONE, STONE, STONE)


def tour14(k, p, s):
    """A spear with three edges: a star of three thin points drawn out to nearly a kilometre in four lengths, each a
    little slimmer than the one it comes out of; round gardens fill the hollows between the points."""
    r, t = random.Random(s * 11 + 1104), 980.0
    HOL = .28

    def star(R, turn=.5):
        def S(u, z, e=0.0):
            a = TAU * u
            q = R(z) * (HOL + (1 - HOL) * (1 - abs(math.sin(1.5 * a))) ** 1.45) + e
            return q * math.cos(a + turn), q * math.sin(a + turn)
        return S
    us = [(i + f) / 3 for i in range(3) for f in k.by((-.5, -.36, -.22, -.12, -.055, -.012, .012, .055, .12, .22, .36), (-.5, -.2, -.012, .012, .2), (-.5, 0))]
    tri = lambda u, z, e=0.0: (lambda q, a: (q * math.cos(a + .5), q * math.sin(a + .5)))((62 + e) * (1 - .20 * abs(math.sin(1.5 * TAU * u)) ** 1.4), TAU * u)
    plinth(k, tri, around(k, 30, 18, 9), 88, t, CYAN)
    parts = [(87.7, 352, 56, 47), (352, 588, 41, 33), (588, 786, 28, 20.5), (786, 940, 16.5, 5)]
    with laid(k):
        for i, (z0, z1, R0, R1) in enumerate(parts):
            S = star(lambda z, a=z0, b=z1, c=R0, d=R1: lerp(c, d, max(0, min(1, (z - a) / (b - a)))))
            hull(k, S, us, heights(z0 - .3, z1, k.by(4, 2, 1)), SHELL, STONE, None)
            for j in range(3):
                # The hollows: a thread of light from the foot to the head.
                if not k.far or i < 3:
                    seam(k, S, (j + .5) / 3, z0 + (4 if i else 2), z1 - 2, COLD, (1, 1, 1), (.7, .9, 1.4), .8)
            if k.far:
                continue
            m = (5, 4, 3, 1)[i]
            for j in range(m):
                z = 4 * round(lerp(z0 + 26, z1 - 30, j / max(1, m - 1)) / 4) if m > 1 else z0 + 40
                q = S(0, z)
                R = math.hypot(*q) * (.66 if i < 3 else .6)
                n = k.by(24, 12, 5)
                f = 8 if i < 2 else 4
                k.lathe([(R * .5, z - R * .30), (R - .5, z - 1), (R, z), (R - 1.4, z), (R - 1.4, z + f), (R, z + f + .6), (R, z + f + 1.8)] if k.near else [(R * .5, z - R * .30), (R, z), (R, z + f + 1.8)], n, [STONE, STONE, STONE, BANDS, STONE, STONE] if k.near else [STONE, BANDS], top=ROOF)
                less(k, -2)
                if j % 2 == 0:
                    halo(k, R, z - .4, n, k.by(.3, .45, .6), WARM)
                for e in range(3):
                    a = (e + .5) * TAU / 3 + .5
                    for d in (-.28, 0, .28) if k.near and i < 3 else (0,) if i < 2 else ():
                        tree(k, R * .78 * math.cos(a + d), R * .78 * math.sin(a + d), z + f + 1.7, r.uniform(.7, 1.1) * R * .085 + .8, r)
            if k.near:
                # Galleries on the flanks of the points; the edge of one of them painted.
                dressed(k, S, r, (16, 12, 7, 0)[i], z0 + 10, z1 - 50, .05, [(q / 3 + 1 / 6 - .06, q / 3 + 1 / 6 + .06) for q in range(3)] + [(q / 3 - .022, q / 3 + .022) for q in range(3)], .7)
            sheet(k, S, -.012, .012, z0 + 1, z1 - 1, .5, HULL, HULL, (1, 2))
        crownlights(k, 0, 0, 936, 42, .8)
        if k.far:
            return
        for j in range(3):
            a = (j + .5) * TAU / 3 + .5
            pad(k, 41 * math.cos(a), 41 * math.sin(a), 95, 7.5, j, 6.8)
            for d in (-.5, .5):
                tree(k, 45 * math.cos(a + d), 45 * math.sin(a + d), 88, 2.8, r)


def tour15(k, p, s):
    """Four houses with three bowed sides, one upon another, each turned half round on the one below and standing clear
    of it on straight pillars: under each an open hall, on every corner left free a garden, a line of light up each edge."""
    r, t = random.Random(s * 13 + 1105), 420.0
    plinth(k, lambda u, z, e=0.0: ((68 + e) * math.cos(TAU * u), (68 + e) * math.sin(TAU * u)), around(k, 36, 18, 7), 82, t, AMBER)

    def three(R, turn):
        # Three arcs, each drawn about the corner that faces it; the corners a hair blunt.
        def S(u, z, e=0.0):
            f = (TAU * u + PI / 3) % (TAU / 3) - PI / 3  # 0: a corner
            g = PI / 3 - abs(f)
            q = R(z)
            d = min(.965 * q, q * (math.sqrt(3 - math.sin(g) ** 2) - math.cos(g))) + e
            return d * math.cos(TAU * u + turn), d * math.sin(TAU * u + turn)
        S.lift = lambda u: math.cos(3 * TAU * u)
        return S
    # (From, to, corner at the foot and at the head, height of the hall, bands of rooms by share, how much they swing.)
    stages = [(82, 200, 62, 57.5, 19, ((.30, .62),), 4.5), (200, 296, 41.5, 38, 16, ((.34, .62),), 3.5), (296, 362, 27.4, 25, 13, (), 0), (362, 403, 18, 14.5, 9, (), 0)]
    us = around(k, 36, 18, 6)
    with laid(k):
        for i, (z0, z1, R0, R1, H, bands, A) in enumerate(stages):
            S = three(lambda z, a=z0, b=z1, c=R0, d=R1: lerp(c, d, max(0, min(1, (z - a) / (b - a)))), .3 + i * PI / 3)
            y0 = z0 + H if not k.far or i < 2 else z0 - .3
            # The hall: glass set far back, pillars at the edge.
            if not k.far or i < 2:
                k.loft([([S(u, z0, -.24 * R0) for u in us], z0 - .3), ([S(u, z0, -.24 * R0) for u in us], y0 + .2)], BANDS, ROOF, TRIM)
                less(k, -1, -2)
                kept(k)
            for j in range(k.by((21, 15, 12, 9)[i], (6, 6, 3, 3)[i], 0)):
                u = j / k.by((21, 15, 12, 9)[i], (6, 6, 3, 3)[i], 3)
                x, y = S(u, z0, -(2.6, 2.2, 1.8, 1.4)[i] - k.by(0, 0, 2))
                w = (1.7, 1.4, 1.1, .8)[i] * k.by(1, 1.2, 2)
                with k.at(x, y, 0, TAU * u + .3 + i * PI / 3):
                    k.box(-w * 1.4, w * 1.4, -w * .7, w * .7, z0 - .2, y0 + .2, STONE)
                    less(k, 0, 1)
                kept(k)
            # The house: its long lines swing up to the corners.
            if k.far:
                b = bands[-1] if i < 2 else None
                rows = [(y0, 0, 0)] + ([(lerp(y0, z1, b[0]), 0, 0), (lerp(y0, z1, b[1]), 0, 0)] if b else []) + [(z1, 0, 0)]
                swept(k, S, us, rows, [SHELL, BANDS, SHELL] if b else [SHELL])
            elif not k.near:
                rows, mats = [(y0, 0, 0)], []
                for b0, b1 in bands:
                    rows += [(lerp(y0, z1, b0), 0, A), (lerp(y0, z1, b0) + .3, -1.0, A), (lerp(y0, z1, b1), -1.0, A), (lerp(y0, z1, b1) + .3, .4, A)]
                    mats += [SHELL, STONE, BANDS, STONE]
                swept(k, S, us, rows + [(z1 + .9, .3, 0)], mats + [SHELL], 1 if i in (0, 2) else None)
            else:
                rows, mats = [(y0, -1.2, 0), (y0 + 1.2, .3, 0), (y0 + 3.4, 0, 0)], [STONE, STONE]
                for b0, b1 in bands:
                    h0, h1 = lerp(y0, z1, b0), lerp(y0, z1, b1)
                    n = max(1, round((h1 - h0) / 8)) if k.near else 1
                    rows += [(h0 - 1.2, 0, A), (h0 - .8, 1.0, A), (h0, 1.0, A)]
                    mats += [SHELL, STONE, STONE]
                    for q in range(n):
                        a, b = lerp(h0, h1, q / n), lerp(h0, h1, (q + 1) / n)
                        rows += [(a + .1, -1.7, A), (b - 1.2, -1.7, A), (b - 1.0, .9, A), (b, .9, A)]
                        mats += [STONE, BANDS, STONE, STONE]
                    rows += [(h1 + .3, 0, A)]
                    mats += [STONE]
                rows += [(z1 - 5, 0, 0), (z1 - 4.4, .9, 0), (z1 + .9, .5, 0), (z1 + .9, -.9, 0), (z1 - .2, -.9, 0)]
                mats += [SHELL, STONE, STONE, STONE, STONE]
                swept(k, S, us, rows, mats, k.by(5, 2, 0) if i in (0, 2) else None)
            # What closes it under and over.
            if not k.far:
                o = [(*S(u, y0, -1.2), y0) for u in us]
                open_(k, o, [(tuple(reversed(range(len(us)))), PLATES, 0, None)])
                kept(k)
            o = [(*S(u, z1, 0 if k.far else -.8), z1) for u in us]
            open_(k, o, [(tuple(range(len(us))), ROOF, 0, None)])
            kept(k)
            # Light: up each corner, and round the hall from above.
            for j in range(3 if not k.far else (3, 0, 0, 0)[i]):
                seam(k, S, j / 3, y0 + 2, z1 - 6, (COLD, WARM)[i % 2], (3, 1, 1), (.55, .85, 1.5), 1.3)
                kept(k, -k.by(3, 1, 1))
            if k.far:
                continue
            if k.near or i == 0:
                crown(k, S, us, y0 + .4, WARM, -.9, (.35, .5, .6))
            if i == 3:
                continue
            # Its three corners, left free by the next: earth, trees; over the greatest, a pad.
            Rn = stages[i + 1][2]
            for j in range(3):
                q0 = .74 * Rn + 2.2
                a = .3 + i * PI / 3 + j * TAU / 3
                wide = (.085, .080, .070)[i]
                o = [S(j / 3 + d, z1, -3.2) for d in (-wide, -wide * .45, 0, wide * .45, wide)]
                side = lambda g: (q0 * math.cos(a) - g * math.sin(a), q0 * math.sin(a) + g * math.cos(a))
                g = Rn * .42
                bed(k, o + [side(g), side(-g)], z1, r, 1.0, (8, 5, 2)[i], (4, 2, 0)[i], ((2.6, 4.2), (2.2, 3.2), (1.5, 2.1))[i], 0)
        # The head: its last house drawn in to a point.
        S = three(lambda z: lerp(12.5, 1.2, max(0, min(1, (z - 403) / 9))), .3 + PI)
        k.loft([([S(u, z) for u in us], z) for z in k.by((402.8, 405, 412), (402.8, 412), (402.8, 412))], k.by([BANDS, SHELL], SHELL, SHELL), STONE, TRIM)
        less(k, -2)
        kept(k)
        crownlights(k, 0, 0, 411.8, 7.4, .5)
        if k.far:
            return
        for j in range(3):
            # On the foot, off the middle of each side: gardens, a pad.
            a = .3 + PI / 3 + j * TAU / 3
            if j == 0:
                pad(k, 57 * math.cos(a), 57 * math.sin(a), 88, 8.5, 1, 5.8)
            for d in ((-.37, .37) if j == 0 else (0,)):
                w = .13 if j == 0 else .40
                arc_bed(k, 0, 0, 52, 62, a + d - w, a + d + w, 82, 1.0, 6, r)
                for e in range(k.by(3 if j == 0 else 7, 1, 0)):
                    b = a + d + lerp(-w * .8, w * .8, (e + .5) / k.by(3 if j == 0 else 7, 1, 1))
                    q = r.uniform(55, 59)
                    tree(k, q * math.cos(b), q * math.sin(b), 83, r.uniform(2.2, 3.4), r)


def tour16(k, p, s):
    """Seven round shafts in a bundle, the head of each cut in straight steps like a flight of stairs, a garden on every
    tread: six that climb in their turn about the seventh, which stands over them all, its own steps edged with light."""
    r, t = random.Random(s * 17 + 1106), 480.0
    drum(k, 74, 84, t, r, trees=12, inner=66, n=28, lines=AMBER)
    D = 41.0
    tops = [150, 190, 234, 282, 332, 380]
    shafts = [(D * math.cos(i * TAU / 6 + .2), D * math.sin(i * TAU / 6 + .2), h, i) for i, h in enumerate(tops)] + [(0, 0, 440, 6)]
    with laid(k):
        for x, y, h, i in shafts:
            R = lambda z, h=h: 21.5 * (1 - .34 * max(0, z - 84) / 380)
            S = lambda u, z, e=0.0, x=x, y=y, R=R: (x + (R(z) + e) * math.cos(TAU * u), y + (R(z) + e) * math.sin(TAU * u))
            n = k.by(20, 10, 5)
            us, a = around(k, 20, 10, 5), i * TAU / 6 + .2 if i < 6 else .2 + 5 * TAU / 6
            # The head: its low step outward, its high one against the middle of the bundle.
            Rh, N = R(h), k.by(5, 5, 1)
            low, high = 4 * round((h - Rh * 1.15) / 4), 4 * round((h + Rh * 1.10) / 4)
            zs = heights(83.7, low, k.by(4, 2, 1))
            v = [(*S(u, z), z) for z in zs for u in us]
            fs, l = [], TAU * 21.5 / n
            for j in range(len(zs) - 1):
                for q in range(n):
                    c = (j * n + q, j * n + (q + 1) % n, (j + 1) * n + (q + 1) % n, (j + 1) * n + q)
                    uv = [(l * q, v[c[0]][2]), (l * (q + 1), v[c[1]][2]), (l * (q + 1), v[c[2]][2]), (l * q, v[c[3]][2])]
                    fs.append((c, HULL if (i == 6 and not k.far or i == 2 and k.near) and q == 4 else (SHELL, SHELL, PLATES)[i % 3], 1, uv))
            fs.append((tuple((len(zs) - 1) * n + q for q in range(n)), ROOF, 0, None))
            open_(k, v, fs)
            kept(k)
            ca, sa = math.cos(a), math.sin(a)
            to = lambda g, w: (x + g * ca - w * sa, y + g * sa + w * ca)
            # (How far out each step goes: the first is the whole round, less its tread.)
            edge = lambda j: lerp(Rh, -Rh, j / (N + .35)) if j else Rh
            for j in range(1, N + 1):
                g = edge(j) if not k.far else .1 * Rh
                z0, z1 = (4 * round(lerp(low, high, (j + d) / N) / 4) for d in (-1, 0)) if not k.far else (low, lerp(low, high, .8))
                b = math.acos(max(-1, min(1, g / R(low))))
                m = k.by(9, 4, 3)

                def flat(z, e, b=b, m=m, g=g):
                    # What is left of the round behind the straight front of the step.
                    q = (R(low) + e)
                    return [to(q * math.cos(f), q * math.sin(f)) for f in (lerp(b, TAU - b, w / m) for w in range(m + 1))]
                if not k.near:
                    k.loft([(flat(0, 0), z0 - .2), (flat(0, 0), z1)], (SHELL, SHELL, PLATES)[i % 3], ROOF, TRIM, (1,), None, {m: BANDS})
                else:
                    k.loft([(flat(0, 0), z0 - .2), (flat(0, 0), z1 - 1.4), (flat(0, 0), z1 + .4)], [(SHELL, SHELL, PLATES)[i % 3], STONE], ROOF, TRIM, (1,), None, {m: STONE})
                    # Its front, straight: rooms that look over the garden below.
                    s_ = k.heaps[k.into][-1]
                    c, _, fl, uv = s_.f[m]
                    s_.f[m] = (c, BANDS, fl, uv)
                less(k, -2)
                kept(k)
                w = math.sqrt(max(0, R(low) ** 2 - g * g))
                if not k.far and (i == 6 or j == N):
                    tube(k, (*to(g + .6, -w * .96), z1 - .6), (*to(g + .6, w * .96), z1 - .6), k.by(.35, .5, .6), (AMBER, WARM)[i % 2])
                # The tread before it, planted.
                if not k.far:
                    f1 = edge(j - 1) if j > 1 else R(low)
                    bw = lambda q: math.sqrt(max(0, R(low) ** 2 - q * q)) - 2.0
                    q0, q1 = g + 1.8, f1 - (1.4 if j > 1 else 3.4)
                    if q1 - q0 > 2 and min(bw(q0), bw(q1)) > 2:
                        o = [to(q0, -bw(q0)), to(q1, -bw(q1)), to(q1, bw(q1)), to(q0, bw(q0))]
                        if k.near:
                            bed(k, o, z0, r, .8, 2 if j % 2 else 1, 0, (1.9, 2.7), 0)
                        else:
                            open_(k, [(*c, z0 + .8) for c in o], [((0, 1, 2, 3), TRIM, 0, None)])
                            lit(k, LEAVES)
            if k.near or not k.far and i > 1:
                for f, floors in ((.42, 5), (.84, 4)) if i % 2 and h > 260 else ((.68, 6),):
                    z = 4 * int(lerp(92, low - 24, f) / 4) + .3 * i
                    if z > 90:
                        belt(k, S, us, z, floors, 1.0, 2.2)
            if k.near:
                dressed(k, S, r, 4, 100, h - 60, .12, [(.12, .24)], .7)
        for i in range(6):
            # In every joint, up to the lower of the two.
            a = (i + .5) * TAU / 6 + .2
            h = min(tops[i], tops[(i + 1) % 6])
            q = D * math.cos(PI / 6) + 8.5
            if not k.far or i in (1, 3):
                tube(k, (q * math.cos(a), q * math.sin(a), 86), ((q - 3) * math.cos(a), (q - 3) * math.sin(a), h - 26), k.by(1.0, 1.3, 1.8), (COLD, AMBER)[i % 2])
                kept(k)
        crownlights(k, -11 * math.cos(.2 + 5 * TAU / 6), -11 * math.sin(.2 + 5 * TAU / 6), 456, 20, .5)


def tour17(k, p, s):
    """A compass: four long ridges that cross at the summit and come down in one sweep to the four quarters; between
    them, in each angle, hollow terraces go down like a theatre, planted, with water falling through two of them."""
    r, t = random.Random(s * 19 + 1107), 300.0
    Z, L, rot = 62, k.by(103.0, 102.0, 96.0), .12
    plinth(k, lambda u, z, e=0.0: ((107 + e) * math.cos(TAU * u), (107 + e) * math.sin(TAU * u)), around(k, 40, 20, 8), Z, t, WARM)
    H = lambda d: Z + 13 + 214 * (1 - d / L) ** 1.8
    W = lambda d, z: max(1.6, lerp(12, 6.5, d / L) * (1 - .72 * max(0, (z - Z) / 230) ** 1.1))
    turn = lambda a, x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
    ds = [L * f for f in k.by([0, .05, .11, .18, .26, .35, .46, .58, .71, .85, 1], [0, .10, .22, .37, .56, .78, 1], [0, .3, 1])]
    # A cheek, from its foot to the crest: (metres under the crest, how far out), what each band is.
    rows = k.by([(0, 0), (27, 0), (26.4, 1.3), (25, 1.3), (24.8, -.9), (13, -.9), (12.8, 1.3), (11, 1.3), (10.8, 0), (2.6, 0), (2.4, 1.0), (0, .8)], [(0, 0), (26, 0), (12, 0), (0, .8)], [(0, 0), (26, 0), (0, 0)])
    mats = k.by([SHELL, STONE, STONE, STONE, BANDS, STONE, STONE, STONE, SHELL, STONE, STONE], [SHELL, BANDS, SHELL], [SHELL, SHELL])
    with laid(k):
        for i in range(4):
            a = rot + i * PI / 2

            def spot(d, j, side):
                h, (deep, e) = H(d), rows[j]
                z = Z - .3 if j == 0 else max(Z + .02 * j, h - deep * min(1, (h - Z) / 48))
                return (*turn(a, d, side * (W(d, z) + e)), z)
            n, m = len(ds), len(rows)
            for side in (-1, 1):
                v = [spot(d, j, side) for d in ds for j in range(m)]
                f, along = [], 0.0
                for q in range(n - 1):
                    l = ds[q + 1] - ds[q]
                    for j in range(m - 1):
                        c = (q * m + j, (q + 1) * m + j, (q + 1) * m + j + 1, q * m + j + 1)
                        uv = [(along, v[c[0]][2]), (along + l, v[c[1]][2]), (along + l, v[c[2]][2]), (along, v[c[3]][2])]
                        f.append((c, mats[j], 1, uv) if side < 0 else (c[::-1], mats[j], 1, uv[::-1]))
                    along += l
                open_(k, v, f)
                kept(k)
            # Its crest, and the end that looks out.
            v = [spot(d, m - 1, side) for d in ds for side in (-1, 1)]
            open_(k, v, [((2 * q, 2 * q + 2, 2 * q + 3, 2 * q + 1), HULL if i in (0, 2) and not k.far else ROOF, 0, None) for q in range(n - 1)])
            kept(k)
            # (One plate, a hair wider than the ridge.)
            w = W(L, Z) + k.by(1.6, .4, .1)
            v = [(*turn(a, L + .1, y), z) for y, z in ((-w, Z - .4), (w, Z - .4), (w * .93, H(L) + .3), (-w * .93, H(L) + .3))]
            open_(k, v, [((0, 1, 2, 3), STONE, 0, None)])
            kept(k)
            # Light along one side of the crest.
            q = [spot(d, m - 1, 1) for d in (ds if not k.far else ds if i % 2 == 0 else ())]
            for b, c in zip(q, q[1:]):
                tube(k, b, c, k.by(.5, .7, 1.7), (COLD, WARM)[i % 2])
            kept(k, -len(q) + 1) if q else None
        # The four hollows.
        D = k.by([24, 38, 52, 67, 82, 97], [24, 38, 52, 67, 82, 97], [38, 74])
        tall = [4 * round((H(d) - 7 - 2) / 4) + 2 for d in D]
        T = k.by(8, 4, 2)
        ts = [lerp(.03, PI / 2 - .03, q / T) for q in range(T + 1)]
        R = lambda d, f: d * (1 - .40 * math.sin(2 * f) ** .9)
        for i in range(4):
            a = rot + i * PI / 2
            at = lambda q, f, z: (*turn(a, q * math.cos(f), q * math.sin(f)), z)
            for j, d in enumerate(D):
                z0, z1 = (tall[j + 1] if j + 1 < len(D) else Z) - .3, tall[j]
                rise = z1 - z0
                if k.far:
                    prof, ms = [(0, z0), (0, z1)], [PIERS if j == 0 else STONE]
                else:
                    # Rooms to half its height, whole storeys, under a broad pale front.
                    fl = max(1, int(rise * .55 / 4)) * 4
                    prof = [(-1.8, z0), (-1.8, z0 + fl)]
                    ms = [BANDS]
                    if k.near:
                        prof += [(.9, z0 + fl + .2), (.9, z0 + fl + 1.6), (0, z0 + fl + 1.8), (0, z1 - 1.4), (.7, z1 - 1.2), (.7, z1 + .9), (-.7, z1 + .9)]
                        ms += [STONE, STONE, STONE, SHELL, STONE, STONE, STONE]
                    else:
                        prof += [(0, z0 + fl + .4), (0, z1 + .4)]
                        ms += [STONE, SHELL]
                w = len(prof)
                v = [at(R(d, f) + e, f, z) for f in ts for e, z in prof]
                fs, along = [], 0.0
                for q in range(T):
                    l = math.dist(v[q * w], v[(q + 1) * w])
                    for y in range(w - 1):
                        c = (q * w + y, (q + 1) * w + y, (q + 1) * w + y + 1, q * w + y + 1)
                        fs.append((c, ms[y], 1, [(along, v[c[0]][2]), (along + l, v[c[1]][2]), (along + l, v[c[2]][2]), (along, v[c[3]][2])]))
                    along += l
                open_(k, v, fs)
                kept(k)
                # Its floor, back to the front of the one above.
                back = lambda f, j=j: R(D[j - 1], f) - 2.2 if j else 1.0
                v = [at(q, f, z1) for f in ts for q in (back(f), R(d, f))]
                open_(k, v, [((2 * q, 2 * q + 1, 2 * q + 3, 2 * q + 2), ROOF, 0, None) for q in range(T)])
                kept(k)
                # Earth in the middle of it, or water.
                if j == 0:
                    f0 = .5
                else:
                    f0 = math.asin(min(.7, (W(D[j - 1], Z) + 3.0) / (d * .8)))
                if k.far:
                    continue
                n = k.by(6, 3, 1)
                gs = [lerp(f0, PI / 2 - f0, q / n) for q in range(n + 1)]
                in_ = (lambda f: back(f) + 3.6) if j else (lambda f: 9.0)
                wet = i % 2 == 0
                v = [at(q, f, z1 + y) for f in gs for q, y in ((in_(f), -.1), (in_(f), 1.0), (R(d, f) - 1.6, 1.0), (R(d, f) - 1.6, -.1))]
                fs = [((4 * q + y, 4 * q + y + 1, 4 * q + y + 5, 4 * q + y + 4)[::1 if y != 1 else 1], STONE, 0, None) for q in range(n) for y in range(3)]
                # (Which way they look: checked by the first of each.)
                out = []
                for c, mt, g, uv in fs:
                    p_ = [Vector(v[x]) for x in c]
                    nn = (p_[1] - p_[0]).cross(p_[2] - p_[0])
                    y = c[0] % 4
                    good = nn.z > 0 if y == 1 else (nn.x * p_[0].x + nn.y * p_[0].y) * (1 if y == 2 else -1) > 0
                    out.append((c if good else c[::-1], mt, g, uv))
                water = [wet and n > 2 and n // 2 - n // 6 - 1 <= q <= n // 2 + n // 6 for q in range(n)]
                out = [(c, WATER if c_i % 3 == 1 and water[c_i // 3] else mt, g, uv) for c_i, (c, mt, g, uv) in enumerate(out)]
                open_(k, v, out)
                dry = [3 * q + 1 for q in range(n) if not water[q]]
                if dry:
                    lit(k, LEAVES, *dry)
                kept(k)
                if k.far:
                    continue
                # A thread of light down the middle of the hollow: it is the water's, where there is water.
                if wet and j + 1 < len(D):
                    for e in (-.05, .05):
                        f = PI / 4 + e
                        q = R(d, f) + 1.1
                        tube(k, at(q, f, z0 + 1), at(q, f, z1 + .8), k.by(.4, .6, .8), CYAN)
                        kept(k)
                elif j % 2 == 0:
                    e = [at(R(d, f) + .9, f, z1 - .4) for f in gs]
                    for b, c in zip(e, e[1:]):
                        tube(k, b, c, k.by(.3, .5, .6), WARM)
                for q in range(k.by((1, 2, 2, 3, 3, 4)[j], j // 4, 0)):
                    f = lerp(gs[0] + .06, gs[-1] - .06, (q + r.uniform(.25, .75)) / k.by((1, 2, 2, 3, 3, 4)[j], 1, 1))
                    if wet and abs(f - PI / 4) < .30:
                        continue
                    b, c = in_(f), R(d, f) - 1.6
                    if c - b > 2:
                        tree(k, *at(lerp(b, c, r.uniform(.35, .65)), f, z1 + .95), min(3.4, (c - b) * .55) * r.uniform(.75, 1.0), r)
            # On the ground of it: a park, a lake or a pad.
            if k.far:
                continue
            x, y, _ = at(82, PI / 4, 0)
            if wet:
                o = [at(q, f, 0)[:2] for q, f in ((66, .62), (93, .52), (99, PI / 4), (93, PI / 2 - .52), (66, PI / 2 - .62))]
                pool(k, o, Z, 1.2, .9)
            elif k.near:
                pad(k, x, y, Z + 8, 11, i % 3, 7.9)
            for f0, f1 in ((.20, .46), (PI / 2 - .46, PI / 2 - .20)):
                arc_bed(k, 0, 0, 84, 99, a + f0, a + f1, Z, 1.0, 4, r)
                for e in range(k.by(2, 1, 0)):
                    f = a + lerp(f0 + .04, f1 - .04, (e + .5) / k.by(2, 1, 1))
                    q = r.uniform(88, 95)
                    tree(k, q * math.cos(f), q * math.sin(f), Z + 1, r.uniform(2.6, 4.0), r)
        # Where they cross.
        k.lathe([(6.5, 250), (4.6, 280), (2.2, 291), (1.2, 293)], k.by(12, 8, 4), [SHELL, STONE, STONE], top=STONE)
        less(k, -2)
        kept(k)
        crownlights(k, 0, 0, 292.5, 6.8, .5)


def tour18(k, p, s):
    """A wheel of three wings: from a slender core three long hills of terraces sweep out and curl the same way round,
    each going down in seven broad steps from the shoulder of the core to the roofs of the city."""
    r, t = random.Random(s * 23 + 1108), 360.0
    base = lambda u, z, e=0.0: ((110 + e) * math.cos(TAU * u) * (1 - .06 * math.cos(3 * TAU * u - .9)), (110 + e) * math.sin(TAU * u) * (1 - .06 * math.cos(3 * TAU * u - .9)))
    Z = 66
    plinth(k, base, around(k, 40, 20, 9), Z, t, CYAN)
    M = 6 if not k.far else 4
    H = lambda f: lerp(300, 88, f ** .80)

    def mid(q, side, a0, e=0.0):
        # A point of a wing: q from the core out, side -1 (hollow) to 1 (round).
        a, R, w = a0 + 1.75 * q ** 1.1, lerp(12, 92, q), lerp(19, 15, q)
        d = (74 * math.cos(a) - R * 1.45 * math.sin(a), 74 * math.sin(a) + R * 1.45 * math.cos(a))
        l = math.hypot(*d)
        w += e
        return R * math.cos(a) + d[1] / l * w * side, R * math.sin(a) - d[0] / l * w * side
    with laid(k):
        for g in range(3):
            a0 = g * TAU / 3 + .4
            for i in range(M):
                q0, q1, h = i / M, (i + 1) / M, H((i + .5) / M)
                n = k.by(3, 2, 1)
                fs = [lerp(q0, q1, j / n) for j in range(n + 1)]
                o = [mid(q, 1, a0) for q in fs] + [mid(q, -1, a0) for q in reversed(fs)]
                big = lambda e: [mid(q, 1, a0, e) for q in fs] + [mid(q, -1, a0, e) for q in reversed(fs)]
                if k.far:
                    k.loft([(o, Z - .3), (o, h)], (PIERS, PLATES)[(i + g) % 2], ROOF, TRIM)
                    less(k, -2)
                    continue
                # (The storeys run at the same heights all along a wing, whatever its steps.)
                ps, ms, z = [(0, Z - .3)], [], Z + 10
                while z + 26 < h:
                    ps += [(0, z), (1.0, z + .2), (1.0, z + 1.4), (-1.4, z + 1.5), (-1.4, z + 11), (0, z + 12)] if k.near else [(0, z), (0, z + 12)]
                    ms += [SHELL, STONE, STONE, STONE, BANDS, STONE] if k.near else [SHELL, BANDS]
                    z += 36
                ps, ms = ps + [(0, h)], ms + [SHELL]
                k.loft([(big(e), y) for e, y in ps], ms, ROOF, TRIM)
                less(k, -2)
                kept(k)
                # The rim, lit along the round side; the garden.
                e = big(.3)[: n + 1]
                for a, b in zip(e, e[1:]):
                    tube(k, (*a, h - 1.6), (*b, h - 1.6), k.by(.4, .6, .8), (CYAN, WARM)[i % 2])
                if k.near:
                    c = big(.2)
                    for a, b in zip(c, c[1:] + c[:1]):
                        k.bar((*a, h + .4), (*b, h + .4), .8, 1.4, STONE)
                        less(k, 0, 1)
                f0, f1 = q0 + .025, q1 - .012
                d = [mid(f0, .80, a0), mid(f1, .80, a0), mid(f1, -.80, a0), mid(f0, -.80, a0)]
                if i == M - 1:
                    x, y = mid((f0 + f1) / 2, 0, a0)
                    pad(k, x, y, h + 5, 10, g, 4.9)
                elif (i + g) % 4 == 2:
                    pool(k, d, h, 1.0, .8)
                else:
                    bed(k, d, h, r, 1.0, 7 if k.near else 0, 3, (2.6, 4.6), free=lambda x, y: math.hypot(x, y) < 37)
        # The core.
        R = way_of([(60, 33), (180, 30), (270, 25), (310, 19), (340, 9), (352, 2.5)])
        S = lambda u, z, e=0.0: ((R(z)[0] * (1 + .13 * math.cos(3 * TAU * u - .3)) + e) * math.cos(TAU * u + .9), (R(z)[0] * (1 + .13 * math.cos(3 * TAU * u - .3)) + e) * math.sin(TAU * u + .9))
        us = around(k, 24, 12, 6)
        hull(k, S, us, heights(Z - .3, 352, k.by(14, 7, 1)) if not k.far else [Z, 270, 325, 352], SHELL, STONE, {2: HULL} if not k.far else None)
        for j in range(3):
            u = j / 3 + .19
            if not k.far or j == 0:
                seam(k, S, u, 200, 338, COLD, (6, 3, 1), (.7, .9, 1.5))
                kept(k, -k.by(6, 3, 1))
        if k.far:
            return
        crownlights(k, 0, 0, 350, 9, .5)


# ---- As wide as several blocks ----

def large5(k, p, s):
    """Four sails in echelon: great thin slabs that stand side by side, each slid past the last and none of a height,
    one edge upright, the other a long curve; between them canyons of light crossed by gardens."""
    r, t = random.Random(s * 29 + 1201), 700.0
    Z = 82
    gorge(k, cut(-127, 127, -127, 127, 34, 34, 34, 34), Z, t, 1, body=True)
    slabs = [(-90, 456, -1, 14), (-31, 700, 1, -12), (30, 596, -1, 12), (89, 372, 1, -16)]
    skins = []
    for i, (y0, h, g, dx) in enumerate(slabs):
        L = (92, 110, 106, 86)[i]
        T = (19, 22, 21, 18)[i]

        def m(z, h=h, L=L, T=T, dx=dx):
            # (Half its length, where its middle is, half its thickness: the upright edge draws in but little.)
            f = max(0, min(1, (z - Z) / (h - Z)))
            hi = (L - 10) * (1 - .16 * f)
            lo = -(L - 10) + ((L - 10) * 1.84 - 1.5) * (1 - math.sqrt(max(0, 1 - f ** 1.75)))
            return (hi - lo) / 2, (hi + lo) / 2, max(1.2, T * (1 - f ** 1.7) + 1.2)

        def S(u, z, e=0.0, m=m, g=g, y0=y0, dx=dx):
            a, (l, c, d) = TAU * u, m(z)
            x, y = math.cos(a), math.sin(a)
            x, y = (l + e) * math.copysign(abs(x) ** .55, x), (d + e) * math.copysign(abs(y) ** .8, y)
            return g * (x + c) + dx * .6, g * y + y0
        skins.append((S, m, h, g, y0, dx))
        us = around(k, 24, 12, 6)
        zs = [Z - .3 + (h - Z + .3) * f for f in ((0, .12, .25, .38, .5, .61, .71, .80, .87, .93, .975, 1) if k.near else (0, .3, .55, .75, .9, 1) if not k.far else (0, .5, .82, 1))]
        with laid(k):
            hull(k, S, us, zs, SHELL, STONE, {0: HULL} if i in (1, 3) and not k.far else None)
            # The curved edge, a line of light; another up the flat of it.
            if not k.far or i in (1, 2):
                seam(k, S, .5, Z + 6, h * .97, (COLD, WARM)[i % 2], (14, 6, 3), (.8, 1.1, 2.0), .5)
                kept(k, -k.by(14, 6, 3))
            if k.far:
                continue
            for j, (f, n) in enumerate(((.05, 6), (.24, 6), (.43, 4), (.60, 6), (.75, 4))):
                z = 4 * round(lerp(Z, h, f) / 4) + 1.0 * i
                if j < 4 or h > 500:
                    belt(k, S, us, z, n, .9, 2.6)
            if k.near:
                dressed(k, S, r, 5, Z + 20, h * .72, .13, [(.46, .54), (-.02, .06)], 1.0)
    with laid(k):
        if k.far:
            return
        for i in range(3):
            # Across the canyons: rooms with a garden on them, a line of light under.
            (S0, m0, h0, g0, ya, d0), (S1, m1, h1, g1, yb, d1) = skins[i], skins[i + 1]
            for j in range(4):
                z = (138, 196, 254, 312)[j] + 9 * i
                if z > min(h0, h1) * .82:
                    continue
                x = (-34, 30, -12, 18)[(j + i) % 4]
                link(k, (x, ya + m0(z)[2] - 3), (x, yb - m1(z)[2] + 3), z, z, 24, 10, line=(WARM, CYAN)[j % 2])
                for e in range(k.by(4, 1, 0)):
                    tree(k, x + r.uniform(-6, 6), lerp(ya, yb, lerp(.36, .64, (e + .5) / k.by(4, 1, 1))), z + 9.8, r.uniform(2.4, 3.6), r)
            y = (ya + yb) / 2
            for x0, x1 in ((-92, -44), (40, 90)):
                bed(k, cut(x0, x1, y - 5.5, y + 5.5, 4), Z, r, 1.0, 10, 3, (2.4, 3.8))
            pool(k, cut(-34, 32, y - 5, y + 5, 3), Z, .9, .8)
        for x, y in ((108, -76), (-108, 74), (104, 58)):
            pad(k, x, y, Z + 9, 12, 1, 8.9)


def large6(k, p, s):
    """A hill under a net: a broad bell of pale lattice, open to the wind, over terraces planted from the street to
    the summit; one sees the gardens and their lights through its meshes."""
    r, t = random.Random(s * 31 + 1202), 380.0
    drum(k, 156, 74, t, r, gardens=False, n=40, lines=CYAN)
    R = way_of([(40, 151), (74, 150), (130, 145), (190, 131), (245, 107), (295, 74), (335, 41), (362, 17), (374, 8)])
    N, zs = k.by(24, 12, 9), k.by([74, 100, 126, 152, 178, 203, 227, 250, 272, 293, 313, 332, 350, 366], [74, 135, 195, 252, 300, 338, 366], [74, 190, 290, 366])
    P = lambda i, j: (R(zs[j])[0] * math.cos(TAU * (i + .5 * (j % 2)) / N), R(zs[j])[0] * math.sin(TAU * (i + .5 * (j % 2)) / N), zs[j])
    with laid(k):
        for j in range(len(zs) - 1):
            f = j / (len(zs) - 1)
            w = lerp(k.by(4.2, 5.0, 11), k.by(1.8, 2.4, 7), f)
            for i in range(N):
                for d in ((0, 1) if j % 2 else (0, -1)):
                    a, b = Vector(P(i, j)), Vector(P(i + d, j + 1))
                    lattice(k, a, b, w, HULL if i % N == 0 and d == 0 else SHELL)
                    kept(k)
            if j and j % 3 == 0 and not k.far:
                # A hoop at some of the knots, lit.
                q = R(zs[j])[0]
                n = 2 * N if k.near else N
                k.hoop([(q - 1.6, zs[j] - 1.4), (q + 1.8, zs[j] - 1.4), (q + 1.8, zs[j] + 1.4), (q - 1.6, zs[j] + 1.4)], n, STONE)
                halo(k, q + 1.8, zs[j], n, k.by(.5, .7, 1), (WARM, COLD)[j // 3 % 2])
        # The hill: rounds of terraces, each a little askew.
        M = k.by(7, 7, 3)
        for i in range(M):
            z0, z1 = lerp(74, 318, i / M), lerp(74, 318, (i + 1) / M)
            z1 = 4 * round(z1 / 4)
            z0 = 4 * round(z0 / 4) if i else 74
            q = R(z1)[0] - lerp(20, 13, i / M) if not k.far else R(z1)[0] - 12
            n = k.by(36, 12, 6)
            c = (3 * math.sin(i * 2.2), 3 * math.cos(i * 1.6)) if not k.far else (0, 0)
            k.lathe([(q - 2, z0 - .3), (q - 2, z0 + 9), (q - 4, z0 + 9), (q - 4, z0 + 21), (q - 1, z0 + 22), (q, z1 - 9), (q, z1 + 1), (q - .9, z1 + 1), (q - .9, z1)] if k.near else [(q - 2, z0 - .3), (q - 2, z0 + 9), (q - 4, z0 + 10), (q - 4, z0 + 21), (q, z0 + 22), (q, z1)] if not k.far else [(q, z0), (q, lerp(z0, z1, .55)), (q, z1)], n, [PLATES, STONE, BANDS, STONE, SHELL, STONE, STONE] if k.near else [PLATES, STONE, BANDS, STONE, PLATES] if not k.far else (PLATES, BANDS), c, top=ROOF)
            less(k, -2)
            kept(k)
            if k.far:
                continue
            if i % 2 == 0:
                halo(k, q, z1 - 5, n, k.by(.45, .6, .7), WARM, c)
            q0 = R(4 * round(lerp(74, 318, (i + 2) / M) / 4))[0] - 13 if i < M - 1 else 6
            w = min(q - q0 - 2, 15)
            for j in range(k.by(6, 3, 0)):
                a = TAU * (j + .1 + .13 * i) / k.by(6, 3, 1)
                b = a + TAU * .8 / k.by(6, 3, 1)
                if w > 4:
                    arc_bed(k, *c, q - w - 1, q - 2, a, b, z1, 1.0, 5, r)
                    for e in range(k.by(5, 1, 0)):
                        u, v = lerp(a, b, (e + .5) / k.by(5, 1, 1)), q - 1.6 - w * r.uniform(.35, .65)
                        tree(k, c[0] + v * math.cos(u), c[1] + v * math.sin(u), z1 + 1, r.uniform(2.6, 4.2), r)
        # The eye of the net: a collar, a lamp under it.
        q = R(366)[0]
        k.lathe([(q - 1, 364.5), (q + 1.5, 366), (q + 1.5, 369), (q - 3, 374)], k.by(16, 8, 4), [STONE, SHELL, SHELL], top=STONE)
        less(k, -2)
        k.lathe([(9, 318), (7, 352)] if not k.far else [(16, 290), (9, 360)], k.by(12, 7, 4), ENGINE, top=STONE)
        less(k, -2)
        lit(k, CORE + 2, *range(k.by(12, 7, 4)))
        kept(k)


def lattice(k, a, b, w, mat):
    """A bar of the net: broad outside, sharp inside; from afar its outer face alone."""
    z = (b - a).normalized()
    n = Vector((a.x + b.x, a.y + b.y, 0)).normalized()
    x = n.cross(z).normalized() * (w / 2)
    n = z.cross(x).normalized()
    n = n if n.x * a.x + n.y * a.y > 0 else -n
    if k.far:
        v = [tuple(q) for q in (a - x, a + x, b + x, b - x)]
        c = (0, 1, 2, 3)
        if (Vector(v[1]) - Vector(v[0])).cross(Vector(v[3]) - Vector(v[0])).dot(n) < 0:
            c = c[::-1]
        return open_(k, v, [(c, mat, 0, None)])
    d = n * (w * .7)
    v = [tuple(q) for p_ in (a, b) for q in (p_ - x, p_ + x, p_ - d)]
    c = [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
    if (Vector(v[1]) - Vector(v[0])).cross(Vector(v[3]) - Vector(v[0])).dot(n) < 0:
        c = [q[::-1] for q in c]
    open_(k, v, [(q, mat if i == 0 else STONE, 0, None) for i, q in enumerate(c)])


def large7(k, p, s):
    """A colossus quartered: a great round spire cut from top to bottom by two gorges that cross, its four quarters
    broken off one after another as it climbs, so that the last alone comes to a point; light in the cut."""
    r, t = random.Random(s * 37 + 1203), 900.0
    drum(k, 138, 88, t, r, trees=36, inner=118, n=40, lines=COLD)
    R = way_of([(60, 114), (180, 109), (320, 98), (460, 83), (600, 65), (730, 45), (830, 25), (890, 6)])
    G = 8.5
    m = k.by(12, 5, 2)
    rot = .35
    tops = (888, 640, 470, 330)
    for i, h in enumerate(tops):
        a0 = i * PI / 2

        def S(u, z, e=0.0, a0=a0):
            # u from 0 to 1 round the quarter: its corner by the gorges, one cheek, the round back, the other cheek.
            q, b = R(z)[0], G / max(R(z)[0], G * 1.6)
            b = math.asin(min(.62, b))
            c = G
            pts = [(c - e, c - e)] + [((q + e) * math.cos(lerp(b, PI / 2 - b, j / m)), (q + e) * math.sin(lerp(b, PI / 2 - b, j / m))) for j in range(m + 1)]
            pts[1] = (pts[1][0], pts[1][1] - e)
            pts[-1] = (pts[-1][0] - e, pts[-1][1])
            n = len(pts)
            f = (u % 1) * n
            j = int(f + 1e-6) % n
            x, y = (lerp(pts[j][w], pts[(j + 1) % n][w], max(0, f - j) if f - j > 1e-5 else 0) for w in (0, 1))
            a = a0 + rot
            return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        n = m + 2
        us = [j / n for j in range(n)]
        zs = heights(87.7, h, k.by((14, 10, 7, 5)[i], (6, 4, 3, 2)[i], (3, 2, 1, 1)[i]))
        with laid(k):
            hull(k, S, us, zs, SHELL, ROOF if i else STONE, {0: PIERS, n - 1: PIERS, **({(m + 2) // 2: HULL} if i == 0 else {})})
            # The corner that looks into the cut, lit from the garden to its head.
            if not k.far or i < 2:
                c = [(*S(0, z, 1.0), z) for z in (92, h * .5, h - 8)]
                for a, b in zip(c[:-1] if k.far else c, c[2:] if k.far else c[1:]):
                    tube(k, a, b, k.by(1.0, 1.4, 2.6), (COLD, WARM)[i % 2])
                    kept(k)
            if k.far:
                continue
            lip(k, S, us, h, 1.6, 4) if i else None
            z, j = 104 + 1.0 * i, 0
            while z < h - 60 and z < 760:
                f = (5, 8, 4, 6)[(i + j) % 4]
                belt(k, S, us, z, f, 1.0, 2.8)
                z += 4 * f + (104, 168, 88)[(i + 2 * j) % 3]
                j += 1
            if k.near:
                dressed(k, S, r, (16, 12, 8, 5)[i], 120, h * .8, .10, [(-.12, .13), (.44, .56)], 1.2)
            if i:
                # The park on what is left of it, a pad.
                q = R(h)[0]
                a = a0 + rot + PI / 4
                arc_bed(k, 0, 0, q * .62, q - 5, a - .55, a + .10, h + .5, 1.2, 7, r)
                for e in range(k.by(10, 3, 0)):
                    b, w = a + r.uniform(-.48, .04), q * r.uniform(.68, .86)
                    tree(k, w * math.cos(b), w * math.sin(b), h + 1.6, r.uniform(3.0, 5.0), r)
                w = q * .70
                pad(k, w * math.cos(a + .40), w * math.sin(a + .40), h + 7, min(11, q * .16), i, 6.4)
    with laid(k):
        if k.far:
            return
        for i, z in enumerate((150, 208, 266, 392, 560)):
            # Ways across the gorges, while there is a quarter on either side.
            for j in range(4):
                a, b = tops[j], tops[(j + 1) % 4]
                if z < min(a, b) - 20 and (i + j) % 2 == 0:
                    c = rot + (j + 1) * PI / 2
                    w = R(z)[0] * .62
                    u, v = math.cos(c), math.sin(c)
                    link(k, (w * u + (G + 3) * v, w * v - (G + 3) * u), (w * u - (G + 3) * v, w * v + (G + 3) * u), z, z, 15, 10, line=(WARM, CYAN)[i % 2])
                    if k.near:
                        for e in (-3.5, 3.5):
                            tree(k, (w + e) * u, (w + e) * v, z + 9.8, 2.8, r)
        q = R(860)[0]
        a = rot + PI / 4
        crownlights(k, G * 1.35 * math.cos(a), G * 1.35 * math.sin(a), 884, 14, .8)


def large8(k, p, s):
    """A wall that winds: one long house bent in an S, that rises like a wave from two low ends to its middle, its
    storeys drawn in long lines that rise with it; a walk under trees along the crest, a bay with its lake on
    either hand."""
    r, t = random.Random(s * 41 + 1204), 540.0
    Z = 78
    gorge(k, cut(-146, 146, -146, 146, 40, 40, 40, 40), Z, t, 2, body=True)
    n = k.by(44, 22, 12)
    TOP = lambda f: Z + 58 + 394 * math.exp(-((f - .5) / .185) ** 2)
    WID = lambda f: lerp(21, 27, math.exp(-((f - .5) / .25) ** 2))

    def line_(f):
        # The way of the wall: two bends, one after the other.
        q = 2 * f - 1
        return 92 * math.sin(PI * q * 1.02), 118 * q

    def across(f):
        (x0, y0), (x1, y1) = line_(f - .004), line_(f + .004)
        l = math.hypot(x1 - x0, y1 - y0)
        return (y1 - y0) / l, (x0 - x1) / l
    # The section: (how far out of its foot, share of its height), from below to above, and what each band is.
    if k.near:
        prof = [(0, 0), (0, .06), (-1.8, .062), (-1.8, .13), (.8, .137), (0, .15), (0, .24), (-1.8, .243), (-1.8, .33), (.8, .337), (0, .35), (0, .46), (-1.8, .463), (-1.8, .56), (.8, .567), (0, .58), (0, .70), (-1.8, .703), (-1.8, .78), (.8, .787), (0, .80), (0, .965), (.8, .97), (.8, 1)]
        mats = [SHELL, STONE, BANDS, STONE, STONE] * 4 + [SHELL, STONE, STONE]
    elif not k.far:
        prof = [(0, 0), (0, .06), (-1.5, .13), (0, .15), (0, .24), (-1.5, .33), (0, .35), (0, .46), (-1.5, .56), (0, .58), (0, .70), (-1.5, .78), (0, .80), (0, .97), (.6, 1)]
        mats = [SHELL, BANDS, STONE] * 4 + [SHELL, STONE]
    else:
        prof, mats = [(0, 0), (0, .46), (0, .62), (0, 1)], [SHELL, BANDS, SHELL]
    fs = [i / n for i in range(n + 1)]

    def spot(f, e, g, side):
        # On a cheek of the wall: a share g of its height there, e out of it.
        (x, y), (u, v), h = line_(f), across(f), TOP(f) - Z
        z = Z + h * g
        w = WID(f) * (1 - .74 * ((z - Z) / 455) ** 1.15)
        w = max(3.0, w) + e
        return x + side * u * w, y + side * v * w, z - (.3 if g == 0 else 0)
    with laid(k):
        W = len(prof)
        for side in (1, -1):
            v = [spot(f, e, g, side) for f in fs for e, g in prof]
            fa, along = [], 0.0
            for i in range(n):
                l = math.dist(v[i * W][:2], v[(i + 1) * W][:2])
                for j in range(W - 1):
                    c = (i * W + j, (i + 1) * W + j, (i + 1) * W + j + 1, i * W + j + 1)
                    uv = [(along, v[c[0]][2]), (along + l, v[c[1]][2]), (along + l, v[c[2]][2]), (along, v[c[3]][2])]
                    m = HULL if j == W - 2 and side > 0 and not k.far else mats[j]
                    fa.append((c, m, 1, uv) if side > 0 else (c[::-1], m, 1, uv[::-1]))
                along += l
            open_(k, v, fa)
            kept(k)
        # Its crest, and its two ends.
        v = [spot(f, prof[-1][0], 1, side) for f in fs for side in (-1, 1)]
        open_(k, v, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), ROOF, 0, None) for i in range(n)])
        kept(k)
        for f, g in ((0, 1), (1, -1)):
            a, b = [spot(f, e, q, -1) for e, q in prof], [spot(f, e, q, 1) for e, q in prof]
            c = [(j, W + j, W + j + 1, j + 1) for j in range(W - 1)]
            open_(k, a + b, [(q if g > 0 else q[::-1], mats[j], 0, None) for j, q in enumerate(c)])
            kept(k)
        # Light along the crest, and in two of the long lines.
        for side, g, colour in ((1, .995, WARM), (-1, .995, WARM), (1, .345, COLD), (-1, .573, COLD)):
            if k.far and (g < .9 or side < 0):
                continue
            q = [spot(f, 1.1, g, side) for f in (fs if not k.far else fs[2:-2:2])]
            for a, b in zip(q, q[1:]):
                tube(k, a, b, k.by(.5, .7, 1.8), colour)
        if k.far:
            for x, y in ((62, 66), (-62, -66)):
                pool(k, ring(x, y, 34, 6), Z, 1, .9)
            return
        # The walk on the crest.
        for i in range(n if k.near else 0):
            f = (i + .5) / n
            z = (TOP(fs[i]) + TOP(fs[i + 1])) / 2
            steep = abs(TOP(fs[i]) - TOP(fs[i + 1]))
            if steep < 8 and 0 < i < n - 1:  # (elsewhere the crest is a slope that no tree would hold on)
                for e in (-.35, .35) if WID(f) * (1 - .74 * ((z - Z) / 455) ** 1.15) > 8 else (0,):
                    # (On the roof as it is cut, between its two ends.)
                    (x0, y0), (x1, y1) = (tuple(c + e * 22 * d for c, d in zip(line_(q), across(q))) for q in (fs[i], fs[i + 1]))
                    tree(k, (x0 + x1) / 2, (y0 + y1) / 2, z - .3, r.uniform(2.2, 3.6), r)
        for sx in (1, -1):
            # A bay on either side: its lake, its island, its woods, a pad.
            x, y = 58 * sx, -62 * sx
            x, y = -x, y
            pool(k, ring(x, y, 30, k.by(26, 12, 6)), Z, 1.2, .9)
            for a0 in (0.2, 2.3, 4.4):
                arc_bed(k, x, y, 34, 43, a0, a0 + 1.3, Z, 1.0, 7, r)
                for e in range(k.by(6, 2, 0)):
                    a = a0 + .15 + 1.0 * e / k.by(5, 1, 1)
                    u, v, q = x + 38.5 * math.cos(a), y + 38.5 * math.sin(a), r.uniform(2.6, 4.2)
                    # (Not where the wall comes through the bed.)
                    if min(math.dist(line_(f), (u, v)) - WID(f) for f in fs) > 2.5:
                        tree(k, u, v, Z + 1, q, r)
            pad(k, x * 1.85, y * .2, Z + 10, 13, 0, 9.9)
        if k.near:
            street(k, cut(-146, 146, -146, 146, 40, 40, 40, 40), 10, 60, r, 1.3)
