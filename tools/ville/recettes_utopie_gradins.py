"""Style "utopie", the homes in steps (sortes.py: gradin1 to gradin6): six megablocks that stand for one another in the quarters where
people live. They are built as all the rest of this city: broad plain bands of pale composite over storeys set back in deep shade, great
smooth shells and domes on top, large beds of green. What makes them homes: they go up in a few tall terraces, a garden on each, and here
and there a bay of rooms comes out under its band, bushes on its roof. Six figures: a stream between two hillsides, a flower, round hives,
two rings in the air, a scallop, a honeycomb. The words are those of recettes_utopie.py; here is only what bends them round a figure."""
import math
import random
from contextlib import nullcontext
from kit import BANDS, PI, ROOF, SHELL, STONE, TAU, TRIM, WATER, grown, lerp, ring
from mathutils import Vector
from recettes_acier import kept
from recettes_neon import laid, less
from recettes_utopie import AMBER, CYAN, LEAVES, VIOLET, WARM, bed, carpet, cut, gorge, halo, leaf, lit, lodge, pool, spike, street, tree, tube
from recettes_verre import raw

Z = 24     # the roof of the megablock
FULL = 90


# ---- Words ----

def base(k, r, o, which=0, lines=(CYAN, WARM)):
    """The megablock: the wall of the gorges, as everywhere in this city."""
    gorge(k, o, Z, FULL, which, body=True)
    with laid(k):
        street(k, o, 3, 21, r, 2, lines)


def way_round(o):
    """An outline without its double points, turning left."""
    p = [q for i, q in enumerate(o) if math.dist(q, o[i - 1]) > .3]
    a = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return p if a > 0 else p[::-1]


def bent(o, most=7.5):
    """The flag of each side of an outline: round where it is one of many short ones, each a little further turned."""
    n = len(o)
    d = [math.atan2(o[(i + 1) % n][1] - o[i][1], o[(i + 1) % n][0] - o[i][0]) for i in range(n)]
    turn = lambda a, b: abs((d[b % n] - d[a % n] + PI) % TAU - PI)
    return [1 if math.dist(o[i], o[(i + 1) % n]) < most and min(turn(i - 1, i), turn(i, i + 1)) < .6 else 0 for i in range(n)]


def tier(k, o, z0, z1, band=3.8, deep=2.2, wall=BANDS, lip=STONE, top=ROOF, soft=False, line=None, afar=None):
    """One terrace of homes: storeys set back in the shade, over them a broad plain band whose edge stands up round the garden.
    soft: that band is a shell, its edges round; line: a thread of light under it."""
    if k.far:
        with kept(k):
            k.loft([(o, z0 - .4), (o, z1 + 1.4)], afar or wall, top, TRIM)
            return less(k, -2)
    e = bent(o)
    if not k.near:
        p, m = [(-deep, z0 - .4), (-.4, z1 - band - .2), (0, z1 + .5)], [wall, SHELL if soft else lip]
    elif soft:
        p = [(-deep, z0 - .4), (-deep, z1 - band - .5), (-.7, z1 - band), (0, z1 - band * .70), (0, z1 - band * .20), (-.55, z1 + .6), (-1.5, z1 + .9), (-1.7, z1)]
        m = [wall, TRIM, SHELL, SHELL, SHELL, SHELL, STONE]
    else:
        p = [(-deep, z0 - .4), (-deep, z1 - band - .9), (0, z1 - band), (0, z1 + .4), (-.5, z1 + .9), (-1.1, z1 + .9), (-1.1, z1)]
        m = [wall, lip, lip, lip, lip, lip]
    with kept(k):
        k.loft([(grown(o, d) if d else o, z) for d, z in p], m, top, TRIM, (0,), e)
        less(k, -2)
        if line is not None:
            q, y, w = grown(o, .05), z1 - band + (.25 if not soft else band * .28), k.by(.13, .3, 1)
            k.loft([(q, y - w), (q, y + w)], TRIM)
            less(k, -1, -2)
            lit(k, line)


def bays(k, r, o, z0, z1, n, band=3.8, deep=2.2, wide=(8.0, 12.0), out=1.5, keep=lambda x, y: True, green=.35):
    """A few large bays of rooms in the shade of a band, out of it by a step; bushes on most of them."""
    if k.far:
        return
    q = grown(o, -deep)
    m = len(q)
    s = [0.0]
    for i in range(m):
        s.append(s[-1] + math.dist(q[i], q[(i + 1) % m]))

    def at(d):
        d %= s[-1]
        i = next(j for j in range(m) if s[j + 1] >= d)
        t = (d - s[i]) / max(1e-6, s[i + 1] - s[i])
        return lerp(q[i][0], q[(i + 1) % m][0], t), lerp(q[i][1], q[(i + 1) % m][1], t)
    n = k.by(n, n // 3, 0)
    for i in range(n):
        w = r.uniform(*wide)
        d = s[-1] * (i + r.uniform(.15, .75)) / n
        a, b, c = at(d), at(d + w), at(d + w / 2)
        l = math.dist(a, b)
        if l < w * .97 or not keep(*c) or math.dist(c, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) > .8:
            continue
        with k.wall(a, b), kept(k) if k.near else nullcontext():
            lodge(k, 0, l, z0 + .3, z1 - band + 1.1, deep + out, BANDS, r if r.random() < green else None, None)


def lawn(k, A, B, z, r, h=.8, trees=0, size=(1.8, 3.0), kind=None, mat=STONE, high=False):
    """A planted bed between two lines of as many points: its kerb, grass a little domed, trees. high: on a last roof, where its trees
    are seen from everywhere."""
    n = len(A)
    up = (A[1][0] - A[0][0]) * (B[0][1] - A[0][1]) - (A[1][1] - A[0][1]) * (B[0][0] - A[0][0]) > 0
    if not up:
        A, B = B, A
    if k.far:
        if high:
            i = n // 2
            with kept(k):
                spike(k, (A[i][0] + B[i][0]) / 2, (A[i][1] + B[i][1]) / 2, z, 2.0, size[1] * 2.6)
        return
    if not k.near:
        # (Over a roof that has no low wall there.)
        h += .5
    if not k.near and n > 3:
        A, B, n = A[::2] + A[-1:] * (1 - n % 2), B[::2] + B[-1:] * (1 - n % 2), (n + 2) // 2
    e = lambda a, b, d: (a[0] + (b[0] - a[0]) * d / math.dist(a, b), a[1] + (b[1] - a[1]) * d / math.dist(a, b))
    sect = lambda a, b: [(*a, z - .1), (*a, z + h), (*e(a, b, .5), z + h), (*e(a, b, .5), z + h - .12), (*e(a, b, math.dist(a, b) / 2), z + h + .4), (*e(b, a, .5), z + h - .12), (*e(b, a, .5), z + h), (*b, z + h), (*b, z - .1)] if k.near else [(*a, z - .1), (*a, z + h), (*b, z + h), (*b, z - .1)]
    v = [p for a, b in zip(A, B) for p in sect(a, b)]
    m = len(v) // n
    green = (3, 4) if k.near else (1,)
    f = [((m * i + j, m * (i + 1) + j, m * (i + 1) + j + 1, m * i + j + 1), TRIM if j in green else mat, 0, None) for i in range(n - 1) for j in range(m - 1)]
    if k.near:
        f += [(tuple(reversed(range(m))), mat, 0, None), (tuple(range(m * (n - 1), m * n)), mat, 0, None)]
    # (a before b, the way going so that b is on the left: every face looks out.)
    raw(k, v, f)
    s = k.heaps[k.into][-1]
    s.v = [Vector(p) for p in s.v]
    lit(k, LEAVES, *[i * (m - 1) + j for i in range(n - 1) for j in green])
    few = k.by(trees, 1 if high or trees > 4 else 0, 0)
    for i in range(few):
        t = (i + r.uniform(.25, .75)) / few * (n - 1)
        j = min(n - 2, int(t))
        a, b = [(lerp(P[j][0], P[j + 1][0], t - j), lerp(P[j][1], P[j + 1][1], t - j)) for P in (A, B)]
        u = r.uniform(.35, .65)
        with kept(k) if high else nullcontext():
            tree(k, lerp(a[0], b[0], u), lerp(a[1], b[1], u), z + h, min(r.uniform(*size), math.dist(a, b) * .62) * k.by(1, 1.25, 1), r, 0 if high and kind is None else kind)


def cap(k, x, y, z, R, r, which=0, flat=.56):
    """A low dome of shell between ribs, a belt of light at its foot, an eye at its top; further off its shape alone."""
    m, n = 5, 24
    way = [(R * math.cos(PI / 2 * j / m * .88), z + R * .10 + R * flat * math.sin(PI / 2 * j / m * .88)) for j in range(m + 1)]
    with kept(k):
        if not k.near:
            k.lathe([(R * 1.03, z - .1), (R * .99, z + R * .18), (R * .66, z + R * (flat * .74 + .10)), (0, z + R * (flat + .10))] if not k.far else [(R * 1.05, z - .1), (R * .78, z + R * flat * .7), (0, z + R * (flat + .12))], k.by(0, 10, 5), [STONE, SHELL], (x, y), flags=(1,))
            return less(k, -1)
        k.lathe([(R * 1.05, z - .1), (R * 1.05, z + R * .10)] + way, n, [STONE, STONE] + [SHELL] * m, (x, y), top=WATER, flags=(0, 0, 1))
        less(k, -2)
        halo(k, R * 1.05, z + R * .06, n, .16, (WARM, CYAN, AMBER)[which], (x, y))
        for i in range(8):
            a = TAU * i / 8
            k.beam([(x + (q + .1) * math.cos(a), y + (q + .1) * math.sin(a), h + .08) for q, h in way], .5, .5, STONE, (-math.sin(a), math.cos(a), 0))


def arc(c, R, a0, a1, n):
    return [(c[0] + R * math.cos(lerp(a0, a1, i / n)), c[1] + R * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]


def round_bed(k, c, R0, R1, a0, a1, z, r, trees=4, size=(1.8, 3.0), h=.8, kind=None, high=False):
    """A bed bent round a centre."""
    n = max(1, round(abs(a1 - a0) * R1 / k.by(4.5, 10, 30)))
    lawn(k, arc(c, R1, a0, a1, n), arc(c, R0, a0, a1, n), z, r, h, trees, size, kind, STONE, high)


def band_way(k, pts, w, z, mat):
    """A strip laid along a way."""
    v, n = [], len(pts)
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        l = math.dist(a, b)
        nx, ny = (a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2
        v += [(x - nx, y - ny, z), (x + nx, y + ny, z)]
    raw(k, v, [((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), mat, 0, None) for i in range(n - 1)])


def bow(k, a, b, z, rise, w=5.0, which=WARM):
    """A bridge: one broad bow of pale shell, a line of light under its edge."""
    n = k.by(8, 4, 1)
    a, b = Vector((*a, z)), Vector((*b, z))
    d = (b - a).normalized()
    s = Vector((d.y, -d.x, 0))
    p = [a.lerp(b, i / n) + Vector((0, 0, rise * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    with kept(k):
        k.beam([tuple(q) for q in p], w, 1.2, STONE, tuple(s))
        if k.near:
            for m in (-1, 1):
                k.beam([tuple(q + s * m * (w / 2 - .2) + Vector((0, 0, .9))) for q in p], .4, 1.2, SHELL, tuple(s))
    if not k.far:
        for i in range(n):
            tube(k, tuple(p[i] + s * (w / 2 + .05)), tuple(p[i + 1] + s * (w / 2 + .05)), k.by(.12, .25, .4), which)


# ---- The blocks ----

def gradin1(k, p, s):
    """The meander: a stream winds between two hillsides, four tall terraces on the outside of each bend, two on the inside, all of them bent
    along it; two bows of shell cross it."""
    r = random.Random(s * 11 + 911)
    base(k, r, cut(-50, 50, -50, 50, 9), 0)
    mid = lambda y: 14 * math.sin(TAU * (y / 98 + .56) * 1.05)
    W, H = (8.0, 18.5, 29.0, 39.5), (0, 11, 21.5, 32, 42)
    n = k.by(18, 9, 8)

    def side(e, i):
        """The outlines of terrace i on one bank: where there is room for it."""
        end = 49.3 - (0, 0, 4.0, 9.0)[i]
        Y = [lerp(-end, end, j / n) for j in range(n + 1)]
        room = lambda y: 49.3 - e * mid(y) - W[i]
        out, now = [], []
        for y in Y + [None]:
            if y is not None and room(y) > 8.5:
                now.append(y)
            else:
                if len(now) > 2:
                    out.append(now)
                now = []
        return [(way_round([(mid(y) + e * W[i], y) for y in q] + [(e * 49.3, q[-1]), (e * 49.3, q[0])]), q) for q in out]
    with laid(k):
        for e in (-1, 1):
            for i in range(4):
                for o, q in side(e, i):
                    z0, z1 = Z + H[i], Z + H[i + 1]
                    if k.far:
                        if i == 0:
                            continue
                        z0 = Z if i == 1 else z0
                    tier(k, o, z0, z1, 4.0, line=(CYAN if e > 0 else WARM) if i == 0 else None)
                    if k.far and i < 3:
                        continue
                    bays(k, r, o, z0, z1, (6, 5, 4, 3)[i], 4.0)
                    # Its garden, along the edge.
                    if i < 3:
                        way = [y for y in q[1:-1] if 49.3 - e * mid(y) - W[i] > 9]
                        cuts = [way[:len(way) // 2], way[len(way) // 2 + 1:]] if len(way) > 7 else [way]
                        for c in cuts:
                            if len(c) > 1:
                                lawn(k, [(mid(y) + e * (W[i] + 1.7), y) for y in c], [(mid(y) + e * (W[i] + 5.8), y) for y in c], z1, r, .8, 5, (1.8, 2.8))
                    else:
                        y = (q[0] + q[-1]) / 2
                        x = (mid(y) + e * W[i] + e * 49.3) / 2
                        cap(k, x, y, z1, 6.4, r, 1)
                        for t in (-1, 1):
                            u = y + t * 14.5
                            if q[0] + 5 < u < q[-1] - 5 and not k.far:
                                a, b = sorted((mid(u) + e * (W[i] + 2.4), e * 47))
                                if b - a > 5:
                                    bed(k, cut(a, b, u - 4.5, u + 4.5, 2), z1, r, .8, 4, 2, (1.8, 2.8))
        way = [lerp(-49.5, 49.5, j / k.by(18, 9, 4)) for j in range(k.by(19, 10, 5))]
        with kept(k):
            band_way(k, [(mid(y), y) for y in way], 9.0, Z + .3, WATER)
            for e in (-1, 1) if not k.far else ():
                lawn(k, [(mid(y) + e * 4.5, y) for y in way], [(mid(y) + e * 7.2, y) for y in way], Z, r, .7, 6, (1.4, 1.9), 0)
        if not k.far:
            for y, z in ((-27, Z + H[1] + .5), (22, Z + H[1] + .5)):
                bow(k, (mid(y) - 10, y), (mid(y) + 10, y), z, 2.6)


def gradin2(k, p, s):
    """The flower: six petals round a pond, three broad terraces to each, behind every one a great leaf of shell that bends over the last;
    between them planted ways go down to the water."""
    r = random.Random(s * 11 + 922)
    base(k, r, cut(-50, 50, -50, 50, 18), 2, (WARM, CYAN))
    R, H = (17.5, 28.0, 38.0), (0, 11, 22, 33)

    def petal(a, i):
        w, q0 = (.44, .40, .35)[i], R[i]
        m, b = k.by(8, 4, 2), k.by(6, 3, 1)
        nose = [(q0 + (44 - q0) * .42 * abs(t) ** 2.6, w * (1 - .16 * (1 - abs(t))) * t) for t in (lerp(1, -1, j / m) for j in range(m + 1))]
        back = [(48.8, lerp(-w, w, j / b)) for j in range(b + 1)]
        return way_round([(q * math.cos(a + t), q * math.sin(a + t)) for q, t in back + nose])
    with laid(k):
        for c in range(6):
            a = TAU * (c + .5) / 6
            for i in range(3):
                if k.far and i != 1:
                    continue
                o = petal(a, i)
                z0, z1 = (Z + H[i], Z + H[i + 1]) if not k.far else (Z, Z + 30)
                tier(k, o, z0, z1, 4.2, soft=True, line=VIOLET if i == 0 and c % 2 == 0 else None)
                if k.far:
                    continue
                bays(k, r, o, z0, z1, (3, 2, 2)[i], 4.2, keep=lambda x, y: math.hypot(x, y) > R[0] + 6)
                if i < 2:
                    round_bed(k, (0, 0), R[i] + 2.8, R[i] + 7.6, a - (.24, .22)[i], a + (.24, .22)[i], z1, r, (4, 4)[i], (1.8, 2.8))

            def f(u, v, a=a):
                e = (u - .5) * 2
                t = e * .43 * (1 - .10 * v * v)
                q = 49.4 - 17 * v ** 1.5
                return q * math.cos(a + t), q * math.sin(a + t), Z + 27 + 14.5 * math.sin(v * PI / 2 * 1.15) * (1 - .36 * e * e)
            with kept(k):
                leaf(k, f, k.by(8, 4, 2), k.by(7, 3, 1), .8, SHELL, STONE, STONE)
            b = TAU * c / 6
            q = lambda R_, d: (R_ * math.cos(b) - d * math.sin(b), R_ * math.sin(b) + d * math.cos(b))
            if not k.far:
                lawn(k, [q(24, -1.4), q(34, -1.8), q(45, -1.8)], [q(24, 1.4), q(34, 1.8), q(45, 1.8)], Z, r, .7, 3, (1.8, 2.3), 0)
        with kept(k):
            pool(k, ring(0, 0, 13.2, k.by(30, 12, 6)), Z, .9, .8)
            halo(k, 13.2, Z + .5, k.by(30, 12, 6), k.by(.14, .3, 1), CYAN)
            k.lathe([(4.6, Z), (4.6, Z + 1.2), (1.3, Z + 1.8), (.7, Z + 9), (2.2, Z + 12), (1.6, Z + 15), (0, Z + 18)] if not k.far else [(3, Z), (0, Z + 18)], k.by(14, 8, 4), [STONE, STONE, STONE, SHELL, SHELL, SHELL], (0, 0), flags=(1,))
            if not k.far:
                halo(k, 2.3, Z + 12, 12, k.by(.16, .3, 1), WARM)


def hive(k, r, x, y, radii, z, high, head, sides=36, which=None, turn=0.0, beds=True, busy=1.0):
    """A round hill of homes: tiers of so many metres, a dome on the last."""
    n = k.by(sides, max(10, sides // 2 - 4), 6)
    for i, R in enumerate(radii):
        z0, z1 = z + high * i, z + high * (i + 1)
        if k.far:
            # (Two and two.)
            m = len(radii)
            if (i + m) % 2 and m > 1 and i > 0 or m == 2 and i:
                continue
            two = m == 2 or (i + m) % 2 == 0
            R = (R + radii[i + 1]) / 2 if two and m > 1 else R
            z1 = z1 + high if two and m > 1 else z1
        o = ring(x, y, R, n, turn)
        tier(k, o, z0, z1, high * .40, soft=True, line=which if i == 0 else None)
        if k.far:
            continue
        bays(k, r, o, z0, z1, max(2, round(R / 6 * busy)), high * .40, keep=lambda u, v: max(abs(u), abs(v)) < 47.5)
        if beds and i + 1 < len(radii) and R - radii[i + 1] > 4.5:
            m = 4 if R > 24 else 3
            for j in range(m):
                a = turn + TAU * (j + .5 * (i % 2)) / m
                round_bed(k, (x, y), radii[i + 1] + 1.2, R - 2.3, a + .22, a + TAU / m - .35, z1, r, 3, (1.6, 2.5))
    top = z + high * len(radii)
    if head:
        cap(k, x, y, top, head, r, 0)
    return top


def gradin3(k, p, s):
    """The hives: three round hills grown into one another and a small one, each of a few tall storeys of shell, a dome on every head."""
    r = random.Random(s * 11 + 933)
    base(k, r, cut(-50, 50, -50, 50, 9), 1)
    with laid(k):
        hive(k, r, -14, 13, (35.0, 27.0, 18.8), Z, 11.4, 16.0, 36, CYAN)
        hive(k, r, 25.5, -21, (23.6, 16.2), Z + .05, 10.6, 13.6, 30, WARM, .1)
        hive(k, r, -27.5, -30.5, (18.6,), Z + .11, 10.2, 15.4, 28, None, .2)
        hive(k, r, 35, 33, (14.2,), Z + .16, 8.3, 11.4, 24, AMBER, .3)
        # What is left of the ground.
        if not k.far:
            bed(k, cut(-6, 5, -49, -36, 3), Z, r, .9, 4, 3, (2.0, 3.2))
            bed(k, cut(38, 49, 4, 15, 3), Z, r, .9, 4, 3, (2.0, 3.0))
            pool(k, cut(-49, -40, -10, -2, 2), Z, .7, .7)
            pool(k, cut(20.5, 28, 14, 22, 2), Z, .7, .7)


def gradin4(k, p, s):
    """The rings: two great smooth rings of homes hang one over the other above a garden, on round hills and their stems."""
    r = random.Random(s * 11 + 944)
    base(k, r, cut(-50, 50, -50, 50, 9), 3, (AMBER, CYAN))
    great = (((-10.0, -9.0), 27.0, 39.3, Z + 17, Z + 30), ((9.6, 9.6), 27.0, 39.6, Z + 34, Z + 47))
    with laid(k):
        for i, (c, R0, R1, lo, hi) in enumerate(great):
            n = k.by(36, 14, 7)
            if k.near:
                half = [(R1 - 4.2, lo), (R1 - 1.2, lo + 1.0), (R1, lo + 2.6), (R1, lo + 4.0), (R1 - 2.2, lo + 4.8), (R1 - 2.2, hi - 4.4), (R1 - .4, hi - 3.9), (R1, hi - 3.0), (R1, hi - .4), (R1 - .5, hi + .6), (R1 - 1.2, hi + .9), (R1 - 1.6, hi + .6), (R1 - 1.6, hi)]
                m = [SHELL, SHELL, SHELL, TRIM, BANDS, TRIM, SHELL, SHELL, SHELL, SHELL, SHELL, STONE]
            elif k.far:
                half, m = [(R1, lo), (R1, hi + 1.4)], [BANDS]
            else:
                half = [(R1 - 1.0, lo), (R1, lo + 4.2), (R1 - 1.5, lo + 4.5), (R1 - .3, hi - 4.0), (R1, hi + .9)]
                m = [SHELL, TRIM, BANDS, SHELL]
            prof = half + [(R0 + R1 - q, z) for q, z in reversed(half)]
            with kept(k):
                k.hoop(prof, n, m + [ROOF] + m[::-1] + [STONE], c)
            if k.far:
                f = k.heaps[k.into][-1].f
                k.heaps[k.into][-1].f = [c for j, c in enumerate(f) if j % 4 in ((0, 1) if i == 0 else (0, 1, 2))]
                for a in (.8, 2.9, 5.0) if i else ():
                    with kept(k):
                        spike(k, c[0] + 33 * math.cos(a), c[1] + 33 * math.sin(a), hi, 2.0, 7)
                continue
            with kept(k):
                halo(k, R1 + .02, lo + 3.3, n, k.by(.13, .3, 1), (WARM, VIOLET)[i], c)
            for q, z0 in ((ring(*c, R1, n), 1),):
                bays(k, r, q, lo + 4.6, hi, 9, 3.6, out=1.2, keep=lambda u, v: max(abs(u), abs(v)) < 47)
            for j in range(5):
                a = TAU * j / 5 + .3 + i
                round_bed(k, c, R0 + 2.6, R1 - 2.6, a, a + .95, hi, r, 4, (1.8, 2.8), high=i == 1)
        # What bears them: a round hill of homes, a stem that opens under the ring.
        for i, (x, y, R, tall, top) in enumerate(((-34, -32.5, 14.5, 2, Z + 17), (15, -31, 15.0, 2, Z + 17), (-38.6, 9, 10.2, 1, Z + 17), (33.6, 33.4, 14.6, 2, Z + 34), (38.4, -7.5, 10.6, 1, Z + 34), (-13, 35.0, 13.6, 2, Z + 34))):
            if k.far and tall < 2:
                continue
            hive(k, r, x, y, (R, R * .66)[:tall], Z + .03 * i, 7.0, 0, 24, None, .2 * i, beds=tall > 1 and k.near, busy=.8)
            t = Z + 7.0 * tall
            if top - t > 2:
                with kept(k):
                    k.lathe([(4.2, t - .2), (2.7, t + (top - t) * .3), (2.7, t + (top - t) * .6), (5.6, top + .6)] if k.near else [(2.7, t - .2), (4, top + .3)], k.by(16, 6, 3), SHELL, (x, y))
                    less(k, -1, -2)
        # The garden under them, two roofs of shell on their stems.
        if not k.far:
            carpet(k, ring(1, 0, 13.5, k.by(28, 12, 6)), Z, LEAVES, thick=.5, side=STONE)
            for i, (x, y, R, h) in enumerate(((-3.5, -4, 7.5, 7.0), (7, 6, 6.0, 9.0))):
                with kept(k):
                    k.lathe([(.9, Z), (.7, Z + h * .6), (R * .9, Z + h - .6), (R, Z + h), (R * .5, Z + h + 1.2), (0, Z + h + 1.6)], k.by(20, 9, 5), [STONE, STONE, STONE, SHELL, SHELL], (x, y))
                    halo(k, R * .96, Z + h - .3, k.by(20, 9, 5), k.by(.14, .3, 1), AMBER, (x, y))
            for i in range(k.by(7, 4, 0)):
                a = TAU * i / k.by(7, 4, 1) + .5
                tree(k, 1 + 11 * math.cos(a), 11 * math.sin(a), Z + .5, r.uniform(2.0, 3.0), r, 0)
            pool(k, cut(-28, -17, 14, 24, 3), Z, .8, .7)


def gradin5(k, p, s):
    """The scallop: from a pool in one corner four broad terraces go up and out like a shell, three ribs of pale composite over them from the
    water to the ridge; a dome on the furthest corner."""
    r = random.Random(s * 11 + 955)
    base(k, r, cut(-50, 50, -50, 50, 0, 6, 6, 6), 1, (WARM, CYAN))
    o_ = (-49.3, -49.3)
    R, H = (21.0, 38.5, 56.0, 75.0), (0, 12.6, 25.0, 37.2, 49.4)
    n = k.by(20, 10, 4)
    # (The two outer walls swell in one long bow each.)
    D = lambda a: 98.6 / max(math.cos(a), math.sin(a)) - 5.0 * (1 - abs(math.sin(2 * a - PI / 2)) ** .8) ** 2 - 6.5 * max(0, math.sin(2 * a)) ** 12
    at = lambda q, a: (o_[0] + q * math.cos(a), o_[1] + q * math.sin(a))
    with laid(k):
        for i, q0 in enumerate(R):
            if k.far and i == 0:
                continue
            m = n // 2 * 2
            o = way_round([at(q0, PI / 2 * j / m) for j in range(m + 1)] + [at(D(a), a) for a in (PI / 2 * (1 - j / m) for j in range(m + 1))])
            z0, z1 = Z + H[i if not k.far or i > 1 else 0], Z + H[i + 1]
            tier(k, o, z0, z1, 5.6, line=(WARM, None, CYAN, None)[i])
            if k.far:
                for a in (.25, 1.32) if i == 3 else ():
                    with kept(k):
                        spike(k, *at(86, a), z1, 2.0, 7.5)
                continue
            bays(k, r, o, z0, z1, (4, 6, 6, 6)[i], 5.6, keep=lambda x, y: x > -45 and y > -45)
            # Its garden: one long bed between each two ribs.
            e = q0 + 2.0, q0 + 8.6
            for j in range(4):
                if (i + j) % 4 == 3:
                    continue
                g = 3.0 / q0
                round_bed(k, o_, *e, PI / 2 * j / 4 + g, PI / 2 * (j + 1) / 4 - g, z1, r, 2 + i, (1.8, 2.9), high=i == 3)
        for j in (1, 2, 3):
            a = PI / 2 * j / 4
            u, v = math.cos(a), math.sin(a)
            pts = [(17.5, Z + 1), (21, Z + H[1] + 1.4), (38.5, Z + H[2] + 1.6), (56, Z + H[3] + 1.6), (75, Z + H[4] + 1.6), (86, Z + H[4] + 1.0)]
            pts = pts if k.near else pts[:2] + pts[4:] if not k.far else [pts[1], pts[4]]
            with kept(k):
                k.beam([(*at(q, a), z) for q, z in pts], 2.6, 2.6, SHELL, (-v, u, 0))
                if not k.far:
                    for (q0, z0), (q1, z1) in zip(pts[1:-1], pts[2:-1]):
                        tube(k, (*at(q0, a), z0 + 1.45), (*at(q1, a), z1 + 1.45), k.by(.14, .3, .5), (WARM, CYAN, WARM)[j - 1])
        with kept(k):
            cap(k, *at(108, PI / 4), Z + H[4], 10.5, r, 0)
        c = [at(16.5, PI / 2 * j / k.by(8, 5, 3)) for j in range(k.by(9, 6, 4))]
        with kept(k):
            pool(k, [(o_[0] + .4, o_[1] + .4)] + [(x + .4, y + .4) for x, y in c], Z, .8, .8)
        if not k.far:
            for x, y in ((37.5, -7), (-7, 37.5)):
                bed(k, cut(x - 5, x + 5, y - 5, y + 5, 3), Z + H[4], r, 1.0, 2, 3, (1.6, 2.2), 0)
            cap(k, -42.5, -42.5, Z + .6, 3.8, r, 1)


def gradin6(k, p, s):
    """The honeycomb: seven six-sided houses close together, each a tall step round a court and another that
    winds two thirds of the way about it, a third on two of them; in the courts a garden, a pond
    or a dome of shell."""
    r = random.Random(s * 11 + 966)
    base(k, r, cut(-50, 50, -50, 50, 5), 2)
    R, gap, well = 17.3, 3.6, 7.6
    a_ = R * math.sqrt(3) + gap
    sites = [(0, 0)] + [(a_ * math.cos(PI / 3 * c), a_ * math.sin(PI / 3 * c)) for c in range(6)]
    c_ = lambda c: PI / 6 + PI / 3 * c

    def corner(x, y, e, c, f=.16):
        """A corner of a house, cut round."""
        at = lambda c: (x + e * math.cos(c_(c)), y + e * math.sin(c_(c)))
        o, a, b = at(c), at(c - 1), at(c + 1)
        g = lambda q, t: (lerp(o[0], q[0], t), lerp(o[1], q[1], t))
        if not k.near:
            return [g(a, f * .8), g(b, f * .8)] if not k.far else [o]
        m = ((g(a, f)[0] + g(b, f)[0]) / 2, (g(a, f)[1] + g(b, f)[1]) / 2)
        return [g(a, f), (lerp(m[0], o[0], .45), lerp(m[1], o[1], .45)), g(b, f)]

    def part(x, y, c0, c1):
        """The wings from corner c0 to corner c1 of a house, its court left out."""
        out = [q for c in range(c0, c1 + 1) for q in (corner(x, y, R, c) if c0 < c < c1 else [(x + R * math.cos(c_(c)), y + R * math.sin(c_(c)))])]
        return out + [(x + well * math.cos(c_(c)), y + well * math.sin(c_(c))) for c in range(c1, c0 - 1, -1)]
    with laid(k):
        for i, (x, y) in enumerate(sites):
            low, kind = (9.0, 10.5, 8.6, 11.4, 9.4, 12.0, 8.2)[i], (0, 1, 2, 0, 1, 2, 0)[i]
            high = i in (2, 5)          # (Two of them have a third step.)
            z1, z2 = Z + low, Z + low + 9.8
            z3 = z2 + 8.8 if high else z2
            whole = way_round([q for c in range(6) for q in corner(x, y, R, c)])
            # (All wind the same way, high to the north-west: a pattern.)
            if k.far:
                tier(k, whole, Z, z1)
                if i:
                    less(k, 6 - (6 - i - 1 + 4) % 6 - 1)
                tier(k, way_round([(x + R * math.cos(c_(c)), y + R * math.sin(c_(c))) for c in ((1, 2, 3, 4) if high else (0, 1, 3, 4))]), z1, z3)
                continue
            tier(k, whole, Z, z1, 4.0, line=(CYAN, None, WARM)[kind] if i else VIOLET)
            two, three = way_round(part(x, y, 0, 4)), way_round(part(x, y, 2, 4))
            tier(k, two, z1, z2, 4.0, 1.6)
            if high:
                tier(k, three, z2, z3, 4.0, 1.6)
                bays(k, r, three, z2, z3, 3, 4.0, 1.6, keep=lambda u, v: math.hypot(u - x, v - y) > well + 3)
            bays(k, r, whole, Z, z1, 4, 4.0)
            bays(k, r, two, z1, z2, 5, 4.0, 1.6, keep=lambda u, v: math.hypot(u - x, v - y) > well + 3)
            m = lambda e, c: (x + e * math.cos(c_(c)), y + e * math.sin(c_(c)))
            f = lambda c, t, e: (lerp(m(e, c)[0], m(e, c + 1)[0], t), lerp(m(e, c)[1], m(e, c + 1)[1], t))
            for c, z in ((4, z1), (5, z1), (0, z2), (1, z2), (2, z3), (3, z3)):
                if (c + i) % 3 != 1:
                    lawn(k, [f(c, .16, R - 2), f(c, .84, R - 2)], [f(c, .16, well + 2.2), f(c, .84, well + 2.2)], z, r, .8, 3 if z == z1 or z < z3 else 0, (1.7, 2.6))
            if kind == 0:
                cap(k, x, y, z1, 6.0, r, 1)
            elif kind == 1:
                pool(k, ring(x, y, 5.6, 18), z1, .7, .8) if k.near else k.loft([(ring(x, y, 5.6, 7), z1), (ring(x, y, 5.6, 7), z1 + 1.0)], STONE, WATER)
                less(k, -2) if not k.near else None
            elif not k.near:
                carpet(k, ring(x, y, 5.6, 7), z1, LEAVES, thick=1.2)
            else:
                bed(k, ring(x, y, 5.6, k.by(12, 8, 6)), z1, r, .8, 2, 2, (2.4, 3.2), 0)
        for x, y in ((-44.5, 44), (44.5, 44), (44.5, -44), (-44.5, -44)) if not k.far else ():
            bed(k, cut(x - 4.4, x + 4.4, y - 4.6, y + 4.6, 2), Z, r, .9, 0, 6)
