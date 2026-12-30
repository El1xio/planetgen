"""Style "neon", the racks: twelve towers more (tour11 ... tour18, large5 ... large8). Each is one figure on the plan and
one against the sky, wide in the crust and thin at its end; dark piers bear the trays, what people have hung on them is
laid on. None of them needs a sign: they stand by their masses."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, grown, lerp, rect, ring, square
from recettes_neon import PAINTS, SUNK, laid, less, stand
from recettes_neon_tours import FLATS, drum, front, piece, yard


# ---- Words ----

@contextmanager
def kept(k):
    """What is laid here goes before the rest when room is short: the masses that make the figure."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    for x in h[m:]:
        x.hi = [a + 900.0 for a in x.hi]


def dice(*key):
    """Dice of their own for each thing: what is drawn for one level of detail leaves the others as they are."""
    return random.Random(" ".join(str(q) for q in key))


def earth(k, o, tall, z):
    """What is one with the crust, under all of it."""
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, PIERS], ROOF, TRIM)


def flight(lows, top, plan):
    """Stages one on the other: (from, to, outline)."""
    return [(a, b, plan(i)) for i, (a, b) in enumerate(zip(lows, list(lows[1:]) + [top]))]


def rim(k, o, d, z, r, full=.85, sides=None):
    """A terrace that goes round an outline: lots along its edge, `d` deep."""
    if not k.near or d < 4:
        return
    for i in range(len(o)):
        a, b = o[i], o[(i + 1) % len(o)]
        l = math.dist(a, b)
        if l > 12 and (sides is None or sides[i]):
            with k.wall(a, b), k.upright():
                yard(k, (1.5, l - 1.5 - min(d, l * .3), 1.2, min(d, 14)), z, r, full)


def house(k, st, key, much=.9, tall=(5, 9), gap=3.6, walls=FLATS, open_=None, loose=1.4, step=6.0, heart=True, bands=.08, pairs=1, up=0.0, own=""):
    """Flats by stages: trays one over the other, a dark heart that shows between them, yards on what each stage leaves of
    the one below. open_: the sides that look out; pairs: how many stages are one from afar; own: what tells
    its rooms from those of a neighbour with the same trays."""
    st = [(a + up, b + up, o) for a, b, o in st]
    if k.far:
        with laid(k), kept(k):
            for i in range(0, len(st), pairs):
                piece(k, st[i][2], st[i][0] - 2, st[min(i + pairs, len(st)) - 1][1], None, wall=walls[i % len(walls)])
                less(k, 0 if len(st[i][2]) == 4 else -2)
        return
    if heart:
        with k.heap("body"):
            rings = [(grown(st[0][2], -2.6), st[0][0] - 12)] + [(grown(o, -2.6), z0) for z0, _, o in st[1:]]
            k.loft(rings + [(grown(st[-1][2], -2.6), st[-1][1] - 5)], PLATES, ROOF, TRIM)
    with laid(k):
        for i, (z0, z1, o) in enumerate(st):
            q, z, j = dice(key, i), z0 - (.5 if i else 0), q0(key, i)
            while z < z1 - 6:
                h = 4.0 * q.randint(*tall) * k.by(1, 1.5, 1) // 4 * 4 + gap
                if z1 - z - h < 4 * tall[0]:
                    h = z1 - .5 - z + gap
                g = grown(o, -q.uniform(0, loose))
                wall = BANDS if q.random() < bands else walls[j % len(walls)]
                piece(k, g, z, z + h - gap, dice(key, i, j, own), much, None, wall, open_)
                if not k.near:
                    lumps(k, g, z, z + h - gap, dice(key, i, j, own, "lumps"), open_)
                z, j = z + h, j + 1
            if i:
                rim(k, st[i - 1][2], step, z0 - .5, dice(key, i, "rim"), sides=open_)


def lumps(k, o, z0, z1, r, open_=None):
    """At a middle distance: what has been pushed out of the fronts, two or three storeys in one."""
    for i in range(len(o)):
        a, b = o[i], o[(i + 1) % len(o)]
        l = math.dist(a, b)
        if l > 9 and (open_ is None or open_[i]):
            w, h = min(l * .5, r.uniform(8, 20)), 4.0 * r.choice((1, 2, 3))
            u, v = r.uniform(.5, l - w - .5), z0 + 4 * r.randrange(max(1, int((z1 - z0 - h) / 4)))
            with k.wall(a, b):
                k.box(u, u + w, v + .4, v + h - .4, -SUNK, r.uniform(1.5, 3), r.choice((STONE, SHELL, PIERS, HULL, PLATES)), r.choice(PAINTS))
                less(k, 0)


def q0(key, i):
    return dice(key, i, "first").randrange(4)


def pier(k, way, mat=PLATES, collars=0):
    """A dark pier from the deep to its own end: (x, y, z, half its width) from below to above."""
    if k.far:
        way = [way[0], way[-1]]
    k.loft([(square(x, y, 2 * w), z) for x, y, z, w in way], mat, TRIM, TRIM)
    less(k, -2)
    if k.near and collars:
        for a, b in zip(way, way[1:]):
            n = max(1, round((b[2] - a[2]) / collars))
            for j in range(n):
                x, y, z, w = (lerp(p, q, (j + .5) / n) for p, q in zip(a, b))
                k.prism(square(x, y, 2 * w + 1.5), z, z + 2.0, TRIM, TRIM, TRIM)


def slab(k, o, z0, z1, mat=WATER, top=TRIM):
    """A sheer black wall."""
    k.loft([(o, z0), (o, z1)], mat, top, TRIM)
    less(k, -2)


def head(k, x, y, w, d, z, r, high=16.0, mast=30.0):
    """What ends a house: plant in two steps, tanks beside it, one mast. No light."""
    stand(k, x - w * .36, x + w * .36, y - d * .36, y + d * .36, z, z + high * .55, MACHINE, TRIM)
    if not k.far:
        stand(k, x - w * .22, x + w * .22, y - d * .22, y + d * .22, z + high * .55, z + high, PLATES, TRIM)
    if k.near:
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.box(x + sx * w * .3 - .4, x + sx * w * .3 + .4, y + sy * d * .3 - .4, y + sy * d * .3 + .4, z + high * .5, z + high * 1.3, TRIM)
            less(k, 0)
        k.box(x - w * .32, x + w * .32, y - d * .32, y + d * .32, z + high * 1.27, z + high * 1.35, TRIM)
        drum(k, x + w * .28, y - d * .42, z, min(w, d) * .1, 4, SHELL)
    if mast:
        k.mast(x, y, z + high * (.5 if k.far else .95), max(.8, mast * .03), mast, 5)


def span(k, a, b, z, w, h, mat=BANDS):
    """A covered way from wall to wall."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(-1, l + 1, -w / 2, w / 2, z, z + h, mat, ROOF)
        if k.near:
            for u in (z - .8, z + h - .1):
                k.box(-1, l + 1, -w / 2 - .5, w / 2 + .5, u, u + .9, TRIM)


# ---- Towers ----

def tour11(k, p, s):
    """Seven thin houses side by side with a black wall between each two, the one in the middle the highest and the deepest: a
    stair to the sky from the front, a single blade from the side."""
    t = 940.0
    tops = (296, 500, 702, 884, 776, 588, 388)
    deep = (40, 48, 57, 66, 60, 51, 43)
    lows = (28, 196, 340, 496, 650, 780)
    f = lambda i: 1 - .115 * i
    earth(k, rect(-80, 80, -72, 72), t, 64)
    for i, (top, d) in enumerate(zip(tops, deep)):
        x = (i - 3) * 20.5
        zs = [z for z in lows if z < top - 60]
        house(k, flight(zs, top, lambda j: rect(x - 8.1, x + 8.1, -d * f(j), d * f(j))), ("orgue", i), .55, open_=(1, i > 2, 1, i < 4), step=5, pairs=3 if len(zs) < 6 else 2)
        with laid(k), kept(k):
            if k.far and i != 3:
                continue
            head(k, x, 0, 13, 2 * d * f(len(zs) - 1) * .7, top - .4, dice("orgue", i, "head"), 14, (0, 0, 24, 36, 0, 20, 0)[i])
    with laid(k), kept(k):
        # The black walls: each a little deeper and higher than the lower of the houses beside it.
        for i in range(6):
            x, lo, d = (i - 2.5) * 20.5, min(tops[i], tops[i + 1]), max(deep[i], deep[i + 1])
            zs = [z for z in lows if z < lo - 60]
            if k.far:
                e = d * f(len(zs) - 1) + 3.4
                k.loft([(rect(x - 2.6, x + 2.6, -d - 5, d + 5), 20), (rect(x - 2.6, x + 2.6, -e, e), lo + 17)], WATER, TRIM, TRIM)
                less(k, -2)
                continue
            m = 1
            for j in range(0, len(zs), m):
                z1 = (zs + [lo + 17] * 4)[j + m]
                slab(k, rect(x - 2.1, x + 2.1, -d * f(j) - 3.4, d * f(j) + 3.4), 20 if j == 0 else zs[j] - 1, z1 + (9 if z1 < lo else 0))


def tour12(k, p, s):
    """Eight buttresses of flats set like the spokes of a wheel round one black shaft, going back step by step as they climb
    to it, every second one shorter: a star from the air, a keep from the street."""
    t = 640.0
    lows = (28, 142, 220, 304, 392)
    ends = (100, 86, 72, 58, 46)
    earth(k, ring(0, 0, 103, 8, PI / 8), t, 24)
    core = lambda z: lerp(41, 25, z / 590)
    with k.heap("body"):
        zs = (10, 300, 590) if not k.far else (10, 590)
        k.loft([(ring(0, 0, core(z) * k.by(1, 1, 1.15), k.by(8, 8, 4), PI / 8), z) for z in zs], WATER, TRIM, TRIM)
    for i in range(8):
        top = (486, 330, 456, 300, 498, 346, 440, 288)[i]
        zs = [z for z in lows if z < top - 40]
        with k.at(turn=i * PI / 4):
            w = lambda j: (15.5 if i % 2 == 0 else 13) - 1.5 * j
            e = lambda j: ends[j] - (0 if i % 2 == 0 else 8)
            house(k, flight(zs, top, lambda j: rect(20, e(j), -w(j), w(j))), ("roue", i), .7, open_=(1, 1, 1, 0), step=11, pairs=3 if i % 2 else 2)
            with laid(k):
                # Two dark piers on the end of each, that go back with it.
                for c in (-1, 1) if not k.far else ():
                    for j, z in enumerate(zs):
                        z1 = (zs + [top])[j + 1] + 7
                        stand(k, e(j) - 3, e(j) + 1.8, *sorted((c * (w(j) - 3.6), c * (w(j) + 1.2))), z - 6, z1, PLATES, TRIM)
                if not k.far:
                    stand(k, core(top) + 1, e(len(zs) - 1) - 6, -5, 5, top - .5, top + 9, MACHINE, TRIM)
    with laid(k), kept(k):
        # The shaft over them: belts of plant, a head drawn in twice.
        for z in (522, 556) if not k.far else ():
            o = ring(0, 0, core(z), 8, PI / 8)
            k.prism(grown(o, 1.0), z, z + 8, MACHINE, TRIM, TRIM)
            k.prism(grown(o, 1.8), z + 7.6, z + 9, TRIM, TRIM, TRIM)
        if not k.far:
            k.loft([(ring(0, 0, 18, 8, PI / 8), 589), (ring(0, 0, 15, 8, PI / 8), 608)], BANDS, TRIM, TRIM)
        k.mast(0, 0, 589 if k.far else 607, 1.2, 50 if k.far else 32, 5)


def tour13(k, p, s):
    """One round tower cut in two from top to bottom, and the halves slid along the cut: flats round the outside, in the
    cleft the floors lie open between black piers, ways across it."""
    t = 700.0
    lows = (28, 176, 292, 408, 520)
    n = k.by(9, 7, 4)
    half = lambda R, g: [(g + R * math.cos(a), R * math.sin(a)) for a in (lerp(-PI / 2, PI / 2, i / n) for i in range(n + 1))]
    rad = (74, 65, 56, 47, 39)
    earth(k, ring(0, 0, 87, 12 if not k.far else 8, PI / 12), t, 24)
    for i, (top, turn) in enumerate(((656, 0), (486, PI))):
        zs = [z for z in lows if z < top - 40]
        with k.at(0, (9, -9)[i], 0, turn):
            house(k, flight(zs, top, lambda j: half(rad[j], 8)), ("fendue", i), .75, step=8, pairs=2)
            with laid(k), kept(k):
                # The cut: its floors lie open, held at both edges and twice between by black piers.
                for j in range(0, len(zs), k.by(1, 1, 2)):
                    z1, R = (zs + [top + 9] * 2)[j + k.by(1, 1, 2)], rad[j]
                    for y, w in ((-R - .6, 3.4), (R + .6, 3.4), (-.28 * R, 2.2), (.36 * R, 2.2))[:k.by(4, 4, 2)]:
                        slab(k, rect(5.4, 12.4, y - w, y + w), 20 if j == 0 else zs[j] - 1, z1 + (7 if z1 < top else 0))
            with laid(k), kept(k):
                R = rad[len(zs) - 1]
                head(k, 8 + R * .42, 0, R * .8, R * 1.2, top - .5, dice("fendue", i), 20, (24, 0)[i])
    if k.far:
        return
    with laid(k):
        for j, (y, z) in enumerate(((-34, 116), (22, 158), (-8, 214), (30, 262), (-22, 318), (12, 372), (-10, 436))):
            span(k, (-6, y), (6, y), z, 7, 8, (BANDS, STONE)[j % 2])


def tour14(k, p, s):
    """Three dark piers that lean together over nine hundred metres; between them hang six houses with three sides, each
    smaller than the one below, and the wind goes through where one ends and the next begins."""
    t = 980.0
    R = lambda z: 57 - 41 * (max(z - 60, 0) / 880) ** .82
    earth(k, [(x, y - 2.5) for x, y in ring(0, 0, 62, 6, PI / 6)], t, 24)
    tri = lambda R, c: [(R * math.cos(a) - c * math.sin(a) * e, R * math.sin(a) + c * math.cos(a) * e) for a in (PI / 6, PI / 6 + TAU / 3, PI / 6 + 2 * TAU / 3) for e in (-1, 1)]
    hung = ((28, 214), (242, 380), (408, 530), (556, 662), (686, 776), (798, 872))
    for i, (z0, z1) in enumerate(hung):
        house(k, [(z0, z1, tri(R(z1) * .97, max(2.2, R(z1) * .16)))], ("trepied", i), .9, heart=False, tall=(4, 8), gap=3.0, loose=1.0)
        if k.near:
            with laid(k):
                o = tri(R(z1) * .97, max(2.2, R(z1) * .16))
                rim(k, o, 7, z1 - .6, dice("trepied", i, "rim"), .7, (0, 1) * 3)
    with k.heap("body"):
        k.loft([(ring(0, 0, R(z) * .36, 3 if k.far else 6, PI / 6), z) for z in ((10, 900) if k.far else (10, 300, 600, 900))], TRIM, TRIM, TRIM)
    with laid(k), kept(k):
        for q in range(3):
            with k.at(turn=PI / 6 + q * TAU / 3):
                pier(k, [(R(z), 0, z, lerp(5.4, 1.9, z / 950)) for z in (10, 150, 300, 460, 620, 780, (944, 918, 930)[q])], PLATES, 34)
    with laid(k):
        if not k.far:
            # In the gaps: a floor of girders under each house.
            for z0, _ in hung[1:]:
                k.prism(tri(R(z0) * .99, R(z0) * .12), z0 - 5, z0 - 1.5, TRIM, TRIM, TRIM)
        k.mast(0, 0, 899, 1.3, 78, 5)


def tour15(k, p, s):
    """A ladder: two straight racks stand face to face, unlike in height, going back on their outer sides; three houses lie
    between them like rungs, each thinner than the one below, and square pieces of sky are left over."""
    t = 420.0
    lows = (28, 126, 206, 282, 344)
    out, deep = (65, 58, 51, 44, 38), (32, 28, 24, 20, 16.5)
    rungs = ((112, 146), (208, 236), (290, 312))
    earth(k, rect(-68, 68, -36, 36), t, 24)
    for i, (c, top) in enumerate(((-1, 396), (1, 326))):
        zs = [z for z in lows if z < top - 30]
        q = lambda j: rect(*sorted((c * 19, c * out[j])), -deep[j], deep[j])
        house(k, flight(zs, top, q), ("echelle", i), .85, step=6, pairs=2, tall=(4, 8), walls=FLATS[i:] + FLATS[:i], up=.4 * i)
        with laid(k), kept(k):
            # Two dark piers up the inner edge of each, which bear the rungs.
            for y in (-1, 1):
                for j in range(0, len(zs), k.by(1, 1, 5)):
                    z1 = (zs + [top + 8])[j + 1] if not k.far else top + 8
                    d = deep[j] if not k.far else deep[2]
                    stand(k, *sorted((c * 15.5, c * 22)), *sorted((y * (d - 5), y * (d + 2.2))), 20 if j == 0 else zs[j] - 1, z1 + (7 if j < len(zs) - 1 else 0), PLATES, TRIM)
            head(k, c * (19 + out[len(zs) - 1]) / 2, 0, 18, 26, top - .1, dice("echelle", "head", i), 12, (8, 0)[i])
    with laid(k), kept(k):
        for j, (z0, z1) in enumerate(rungs):
            d = deep[j + 1] - 2.5
            piece(k, rect(-19.5, 19.5, -d, d), z0, z1, dice("echelle", "rung", j), .8, None, (STONE, PIERS, STONE)[j], (1, 0, 1, 0))
            if not k.far:
                # The girder each lies on.
                k.box(-19.5, 19.5, -d - 1, d + 1, z0 - 4, z0 - .3, TRIM)
    if k.near:
        with laid(k):
            for j, (z0, z1) in enumerate(rungs):
                d = deep[j + 1] - 2.5
                for y in (-1, 1):
                    yard(k, (-14, 14, *sorted((y * 4, y * (d - 1.5)))), z1, dice("echelle", "yard", j, y), .95)


def tour16(k, p, s):
    """A tower with the plan of an almond: two bellied fronts of flats that meet in two black edges as sharp as a bow; its head is
    a cage of black slats with a little light behind them."""
    t = 480.0
    lows = (28, 150, 226, 294, 352)
    n = k.by(7, 6, 3)

    def lens(L, B):
        up = [(L * math.cos(PI * i / n), B * math.sin(PI * i / n) ** .8 * (1 if 0 < i < n else 0)) for i in range(n)]
        return up + [(-x, -y) for x, y in up]
    size = ((69, 39), (61, 34), (53, 29.5), (45, 25), (37, 20.5))
    earth(k, lens(73, 46), t, 24)
    house(k, flight(lows, 404, lambda j: lens(*size[j])), "amande", .75, step=8, pairs=2)
    with laid(k), kept(k):
        for c in (-1, 1):
            for j in range(0, 5, k.by(1, 1, 2)):
                L, z1 = size[j][0], (list(lows) + [414, 414])[j + k.by(1, 1, 2)]
                o = [(L - 15, -5.5), (L + 2.8, -.7), (L + 2.8, .7), (L - 15, 5.5)]
                with k.at(turn=0 if c > 0 else PI):
                    slab(k, o, 20 if j == 0 else lows[j] - 1, z1 + (7 if z1 < 410 else 0))
        # The cage.
        k.loft([(lens(25, 13.5), 403), (lens(20, 11), 446)], BANDS, TRIM, TRIM)
        less(k, -2)
    if k.far:
        return
    with laid(k):
        m = k.by(9, 5, 0)
        for j in range(m):
            f = j / (m - 1)
            k.prism(lens(lerp(29, 23, f), lerp(16.5, 13, f)), 406 + 40 * f, 406 + 40 * f + k.by(2.2, 3.4, 0), TRIM, TRIM, TRIM)
        k.mast(0, 0, 447, 1.0, 32, 5)


def tour17(k, p, s):
    """Three long houses shut a court with three sides; a dark ribbed tower stands in each corner, higher than the roofs, and in the
    middle of each house a gate as high as a street of houses lets the wind in."""
    t = 300.0
    out = (59, 53, 47, 41)
    lows = (28, 128, 172, 212)
    r3 = math.sqrt(3)
    hexa = [(R * math.cos(a), R * math.sin(a)) for R, a in ((105, -PI / 2 + PI / 3 * i + e * .155) for i in (1, 3, 5) for e in (-1, 1))]
    earth(k, hexa, t, 24)
    for i, top in enumerate((236, 212, 246)):
        with k.at(turn=i * TAU / 3):
            # (Each looks towards -y; its ends run into the towers.)
            zs = [z for z in lows if z < top - 20]
            for c in (-1, 1):
                x = lambda j: sorted((c * 23, c * (86 - 3.4 * j)))
                house(k, [(lows[0], lows[1], rect(*x(0), -out[0], -23))], ("triangle", i, c), .5, open_=(1, c < 0, 1, c > 0), up=.45 * i + .2 * (c > 0))
            house(k, flight(zs[1:], top, lambda j: rect(-88 + 6 * j, 88 - 6 * j, -out[j + 1], -23.5)), ("triangle", i), .5, open_=(1, 0, 1, 0), step=5.5, pairs=3, tall=(4, 8), up=.45 * i)
            with laid(k):
                if k.near:
                    yard(k, (-70, 70, -36, -26), top - .6, dice("triangle", i, "roof"))
                    for c in (-1, 1):
                        stand(k, *sorted((c * 21, c * 24.5)), -out[0] - 1.5, -21, 22, 130, TRIM)
                if not k.far:
                    k.box(-25, 25, -out[0] - 1.2, -22, 124.5 + .3 * i, 128.2 + .3 * i, TRIM)
    with laid(k), kept(k):
        for i, top in enumerate((290, 262, 276)):
            with k.at(turn=PI / 6 + i * TAU / 3):
                o = lambda f: [(86 + (x - 86) * f, y * f) for x, y in ([(64, -20), (100, -14), (100, 14), (64, 20)])]
                marks = ((14, 1), (118, .86), (186, .72), (238, .56)) if not k.far else ((14, 1), (150, .74))
                for j, (z, f) in enumerate(marks):
                    z1 = marks[j + 1][0] if j < len(marks) - 1 else top
                    k.loft([(o(f), z - 1), (o(f * .97), z1)], (PLATES, PLATES, STONE, WATER)[j], TRIM, TRIM)
                    less(k, -2)
                    if not k.far:
                        k.prism(grown(o(f * .97), .9), z1 - 7, z1 - 2, MACHINE, TRIM, TRIM)
                        # Ribs, and between two of them a strip of windows from floor to floor.
                        q = o(f)
                        for u, v in zip(q, q[1:] + q[:1]) if k.near else ():
                            l = math.dist(u, v)
                            with k.wall(u, v):
                                for x in (.08, .36, .64, .92):
                                    k.box(l * x - .7, l * x + .7, z, z1 + 3, -1.2, .9, TRIM)
                                    less(k, 0)
                                k.box(l * .39, l * .61, z + 6, z1 - 10, -1, .3, BANDS, TRIM)
                                less(k, 0)
                if not k.far:
                    head(k, 86, 0, 14, 16, top - .3, dice("triangle", "head", i), 7, 0)


def tour18(k, p, s):
    """A fan: eight terraces in a quarter round come down from the corner where two black walls meet, black ribs between
    their bays; behind, the walls go sheer down, a few rooms hung on them."""
    t = 360.0
    cx, cy = -83.0, -83.0
    n = k.by(8, 8, 3)
    R = lambda j: 187 - 20 * j
    lows = [27.0, 94, 124, 156, 190, 226, 264, 302]
    fan = lambda r_, a=0.0: [(cx - a, cy - a)] + [(cx + r_ * math.cos(PI / 2 * i / n), cy + r_ * math.sin(PI / 2 * i / n)) for i in range(n + 1)]
    earth(k, fan(191, 9), t, 24)
    st = flight(lows, 336, lambda j: fan(R(j)))
    house(k, st, "eventail", .45, tall=(6, 9), open_=(0,) + (1,) * n + (0,), step=18, pairs=2, loose=.8)
    with laid(k), kept(k):
        m = k.by(1, 1, 2)
        ends = [(lows + [346, 346])[j + m] + 12 for j in range(0, 8, m)]
        for turn in (0, PI / 2):
            # The two walls, in the steps of the fan, each length set on the one below.
            with k.at(cx, cy, 0, turn):
                y = (-9, -2) if not turn else (2, 9)
                for j, z1 in enumerate(ends):
                    slab(k, rect(-9 if not turn else -2.01, R(j * m) + 4, *y), 20 if j == 0 else ends[j - 1] - .1, z1)
        for i in range(1, 4):
            if k.far and i != 2:
                continue
            for j, z1 in enumerate(ends):
                with k.at(cx, cy, 0, PI / 2 * i / 4):
                    slab(k, rect(max(3, R(j * m) - 60), R(j * m) + 2.6, -1.7 - .02 * j, 1.7 + .02 * j), 20 if j == 0 else ends[j - 1] - 8, z1 - 7)
    if not k.far:
        # What the walls show behind: piers all the way up, belts of plant, and those who hang their rooms on them.
        with laid(k):
            for w, (p0, p1) in enumerate((((cx - 9, cy - 9), (cx + R(0), cy - 9)), ((cx - 9, cy + R(0)), (cx - 9, cy - 9)))):
                l = math.dist(p0, p1)
                far_ = lambda u: u if w == 0 else l - u
                high = lambda u: max([z for j, z in enumerate(ends) if R(j) + 13 > far_(u)] or [90])
                with k.wall(p0, p1):
                    for i in range(11):
                        u = far_(4 + 18.2 * i)
                        k.box(u - 1.6, u + 1.6, 22, high(u) + 1.6, -SUNK, 2.6, PLATES, TRIM)
                        less(k, 0)
                    for j, z in enumerate((78, 142, 206, 270)):
                        e = R(j * 2 + 1) - 6
                        k.box(*sorted((far_(1), far_(e))), z, z + 7, -SUNK, 1.4, MACHINE, TRIM)
                        less(k, 0)
                    q = dice("eventail", "back", w)
                    for i in range(10):
                        for z in range(30, 330, 4):
                            t0, h, v, o = q.random(), 4 * q.choice((1, 2, 3, 5)), q.uniform(0, 3), q.uniform(1.6, 4.6)
                            u = far_(4 + 18.2 * i + 9.1)
                            if t0 < k.by(.13, .05, 0) and z + h < high(far_(4 + 18.2 * i + 18)) - 4:
                                k.box(u - 7.2 + v, u + 7.2 - v * .5, z + .3, z + h - .3, -SUNK, o, q.choice(FLATS + (BANDS, SHELL)), ROOF)
                                less(k, 0)
    with laid(k):
        head(k, cx + 15, cy + 15, 22, 22, 337.5, dice("eventail"), 12, 6)


# ---- As wide as several blocks ----

def large5(k, p, s):
    """Three towers with six sides on one ground, unlike in height, held together by one great floor half way up and by a bridge
    higher still; the wind has the shaft between them."""
    t = 700.0
    lows = (28, 168, 280, 396, 510)
    rad = (56, 49, 42, 35, 28.5)
    earth(k, [(R * math.cos(a), R * math.sin(a)) for R, a in ((127, TAU / 6 * i + PI / 6) for i in range(6))], t, 24)
    spot = [(70 * math.cos(a), 70 * math.sin(a)) for a in (PI / 2, PI / 2 + TAU / 3, PI / 2 + 2 * TAU / 3)]
    for i, (top, (x, y)) in enumerate(zip((650, 500, 390), spot)):
        zs = [z for z in lows if z < top - 60]
        with k.at(x, y):
            house(k, flight(zs, top, lambda j: ring(0, 0, rad[j], 6, PI / 6)), ("soeurs", i), .5, step=7, pairs=2, walls=(FLATS, FLATS[1:] + FLATS[:1], FLATS[2:] + FLATS[:2])[i])
            with laid(k):
                # Dark piers on three of its corners.
                for q in range(6) if not k.far else ():
                    a = PI / 6 + q * PI / 3
                    if q % 2 == i % 2:
                        for j, z in enumerate(zs):
                            with k.at(rad[j] * math.cos(a), rad[j] * math.sin(a), 0, a):
                                stand(k, -4.5, 2.2, -3.2, 3.2, z - 6, (zs + [top])[j + 1] + 9, PLATES, TRIM)
                R = rad[len(zs) - 1]
                head(k, 0, 0, R * 1.2, R * 1.2, top - .5, dice("soeurs", "head", i), 18, (32, 0, 18)[i])
    with laid(k), kept(k):
        # The floor they share: a black slab with a town on it, round an open middle.
        for i in range(3):
            a, b = spot[i], spot[(i + 1) % 3]
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            with k.at(*m, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                k.box(-38, 38, -20, 17, 252, 276, WATER, ROOF)
                if k.near:
                    yard(k, (-34, 34, -18, -9), 276, dice("soeurs", "deck", i))
                    yard(k, (-34, 34, 5, 15), 276, dice("soeurs", "deck", i, 2))
                    for z in (251, 275.4):
                        k.box(-38, 38, -20.8, 17.8, z, z + 1.2, TRIM)
        a, b = spot[0], spot[1]
        span(k, (lerp(a[0], b[0], .25), lerp(a[1], b[1], .25)), (lerp(a[0], b[0], .75), lerp(a[1], b[1], .75)), 402, 15, 16, STONE)


def large6(k, p, s):
    """One long house folded five times: its roof is a street that walks down, bend after bend, from the highest end to the lowest,
    and between its folds lie four canyons open by turns to one side and the other."""
    t = 380.0
    earth(k, rect(-152, 152, -132, 132), t, 24)
    # The way: leg by leg, three lengths to a leg, one across to the next.
    parts = []
    for i in range(5):
        x, up = -122 + 61 * i, 1 if i % 2 == 0 else -1
        for j in range(3):
            a, b = up * (-130 + 260 / 3 * j), up * (-130 + 260 / 3 * (j + 1))
            parts.append((x - 18, x + 18, min(a, b), max(a, b), i))
        if i < 4:
            parts.append((x + 18, x + 43, *sorted((up * 130, up * 95)), i))
    n = len(parts)
    tops = [round(350 - 244 * (j / (n - 1)) ** .86) for j in range(n)]
    for j, ((x0, x1, y0, y1, i), top) in enumerate(zip(parts, tops)):
        across = j % 4 == 3
        d = lambda z: .05 * (z - 28)
        # (It goes back a little to each open side as it climbs, by stages.)
        def plan(z):
            e = d(z)
            return rect(x0 + (0 if across else e), x1 - (0 if across else e), y0 + (e if y0 < -129 else 0), y1 - (e if y1 > 129 else 0))
        zs = [z for z in (28, 150, 236) if z < top - 24]
        ends = (y0 < -129 or across, not across, y1 > 129 or across, not across)
        if k.far:
            with laid(k), kept(k):
                piece(k, plan((40 + top) / 2), 22, top, None, wall=FLATS[(i + (top > 200)) % 4])
            continue
        house(k, flight(zs, top, lambda q: plan(zs[q])), ("meandre", i), .26, own=j, open_=ends, tall=(6, 10), step=5, walls=FLATS[i % 4:] + FLATS[:i % 4], loose=1.0)
        with laid(k):
            q = plan(zs[-1])
            a, b, c, e = q[0][0], q[1][0], q[0][1], q[2][1]
            r = dice("meandre", j, "roof")
            if across:
                yard(k, (a + 1, b - 1, c + 3, c + 12), top - .5, r)
                yard(k, (a + 1, b - 1, e - 12, e - 3), top - .5, r)
            else:
                yard(k, (a + 2, a + 10, c + 2, e - 2), top - .5, r, .95)
                yard(k, (b - 10, b - 2, c + 2, e - 2), top - .5, r, .95)
            if j and k.near:
                # The stair up to the length before.
                up, x = 1 if i % 2 == 0 else -1, (x0 + x1) / 2
                if not across and j % 4:
                    y = y0 if up > 0 else y1
                    k.bar((x, y + up * 16, top - .5), (x, y, tops[j - 1]), 4.4, .8, TRIM)
    with laid(k), kept(k):
        # Black piers: a pair at each free end and at each bend.
        for i in range(5):
            x = -122 + 61 * i
            for up in (-1, 1):
                j = min(n - 1, 4 * i + (0 if (up < 0) == (i % 2 == 0) else 2))
                top = tops[j] + (11 if up * (1 if i % 2 == 0 else -1) < 0 else 6)
                slab(k, rect(x - 6, x + 6, *sorted((up * 118, up * 132.8))), 20, top)
    if k.near:
        with laid(k):
            for i in range(4):
                x = -122 + 61 * i
                for j, (y, z) in enumerate(((-70, 84), (-20, 104), (34, 90), (72, 112))):
                    if z < tops[4 * i + 4] - 20:
                        span(k, (x + 17, y), (x + 44, y), z + 3 * i, 6, 7, (BANDS, STONE)[(i + j) % 2])


def large7(k, p, s):
    """A black shaft nine hundred metres high in a broken sheath: four curved walls of flats stand free round it, each higher than
    the last, and lean in towards it; what lies between is filled with flats, a quarter at a time, in four great steps."""
    t = 900.0
    tops = (330, 464, 596, 718)
    out = lambda z: 134 - 66 * ((z - 60) / 700) ** .9 if z > 60 else 134
    thick = lambda z: lerp(31, 17, z / 740)
    A = lambda z: lerp(.62, .50, z / 740)
    lows = (28, 158, 252, 346, 440, 534, 628)
    earth(k, ring(0, 0, 137, 12 if not k.far else 6, PI / 12), t, 24)
    core = lambda z: lerp(50, 17, (z / 850) ** .9)
    with k.heap("body"):
        k.loft([(ring(0, 0, core(z), k.by(12, 10, 4), PI / 12), z) for z in ((10, 200, 420, 640, 850) if not k.far else (10, 850))], WATER, TRIM, TRIM)
    for i, top in enumerate(tops):
        zs = [z for z in lows if z < top - 40]
        with k.at(turn=PI / 4 + (i * 2 % 4 + (i > 1)) * PI / 2):
            pt = lambda R, a: (R * math.cos(a), R * math.sin(a))
            m = k.by(1, 1, 4 if i == 1 else 3)
            for j in range(0, len(zs), m):
                z0, z1 = zs[j], (zs + [top] * 3)[j + m]
                Ro, Ri, a = out(z0), out(z0) - thick(z0), A(z0)
                n = k.by(5, 3, 2)
                q, z, f = dice("calice", i, j), z0 - (2 if k.far else .5), j + i
                with laid(k), kept(k):
                    while z < z1 - 6:
                        h = 1e9 if k.far else 4.0 * q.randint(*k.by((5, 9), (11, 15), (0, 1))) + 3.6
                        if z1 - z - h < 24:
                            h = z1 - z + 3.1
                        e = q.uniform(0, 1.4)
                        k.hoop([(Ri, z), (Ro - e, z), (Ro - e, z + h - 3.6), (Ri, z + h - 3.6)], n, [TRIM, FLATS[f % 4], ROOF, (STONE, PIERS)[f % 2]], (0, 0), (-a, a))
                        if k.near:
                            for c in range(n):
                                u, v = lerp(-a, a, c / n), lerp(-a, a, (c + 1) / n)
                                front(k, pt(Ro - e, u), pt(Ro - e, v), z, z + h - 3.6, dice("calice", i, j, f, c), .42)
                        z, f = z + h, f + 1
                if not k.far:
                    # Its heart, seen between the trays, and the dark piers at its two edges.
                    with laid(k), kept(k):
                        k.hoop([(Ri + 2, z0 - 8), (Ro - 3, z0 - 8), (Ro - 3, z1 - 4), (Ri + 2, z1 - 4)], n, [TRIM, PLATES, ROOF, PLATES], (0, 0), (-a + .03, a - .03))
                        for c in (-1, 1):
                            with k.at(turn=c * a):
                                stand(k, Ri - 2, Ro + 2.4, *sorted((c * 2.6, -c * 2.6)), 20 if j == 0 else z0 - 2, z1 + 8, PLATES, TRIM)
                if k.near:
                    if j:
                        o = [pt(out(zs[j - 1]), lerp(-a, a, c / n)) for c in range(n + 1)]
                        for c in range(n):
                            with laid(k), k.wall(o[c], o[c + 1]), k.upright():
                                yard(k, (1, math.dist(o[c], o[c + 1]) - 1, .8, out(zs[j - 1]) - Ro - .6), z0 - .5, dice("calice", i, j, "rim", c), .8)
            # The quarter behind it, filled up to a roof of its own: nowhere does one look down a shaft.
            j = (2, 3, 5, 6)[i]
            fill = lows[j] - 4.5
            Rq = out(lows[j]) - thick(lows[j]) + 1.5
            wedge = [(1, 0), pt(Rq, -PI / 4 + .012), pt(Rq, -PI / 12), pt(Rq, PI / 12), pt(Rq, PI / 4 - .012)]
            if k.far:
                with laid(k), kept(k):
                    k.loft([([wedge[0], wedge[1], pt(Rq, 0), wedge[4]], 22), ([wedge[0], wedge[1], pt(Rq, 0), wedge[4]], fill)], FLATS[i], ROOF, TRIM)
                    less(k, -2)
            else:
                house(k, [(28, fill, wedge)], ("calice", "fill", i), .3, loose=.6, up=.4 * i)
                if k.near:
                    with laid(k), k.at(turn=PI / 2):
                        yard(k, (-34, 34, -Rq + 5, -core(fill) - 5), fill + .4 * i - .5, dice("calice", "court", i), .95)
            if not k.far:
                with laid(k):
                    Ro, Ri = out(zs[-1]), out(zs[-1]) - thick(zs[-1])
                    if k.near:
                        with k.at((Ro + Ri) / 2, 0, 0, PI / 2):
                            yard(k, (-22, 22, -6, 6), top - .5, dice("calice", i, "roof"), 1)
                    # Ways from it to the shaft.
                    for j, z in enumerate(range(int(fill) + 50, top - 30, 110)):
                        span(k, (core(z) - 2, 0), (out(z) - thick(z) + 9, 0), z, 8, 9, (BANDS, STONE)[j % 2])
    with laid(k), kept(k):
        if not k.far:
            for z in (400, 540, 676, 760, 806):
                o = ring(0, 0, core(z), k.by(12, 10, 5), PI / 12)
                k.prism(grown(o, 1.0), z, z + 9, MACHINE, TRIM, TRIM)
                k.prism(grown(o, 1.8), z + 8.6, z + 10.2, TRIM, TRIM, TRIM)
        if not k.far:
            k.loft([(ring(0, 0, 12, 6), 849), (ring(0, 0, 9, 6), 868)], MACHINE, TRIM, TRIM)
        k.mast(0, 0, 849 if k.far else 867, 1.4, 50 if k.far else 32, 5)


def large8(k, p, s):
    """Four long walls of flats laid across one another like the lines of a game board, no two of a height, their eight ends going
    back in great steps; in the middle square a well down to the crust."""
    t = 540.0
    lows = (28, 146, 226, 306, 386)
    ends = (145, 122, 99, 78, 62)
    earth(k, rect(-148, 148, -148, 148), t, 24) if k.far else None
    if not k.far:
        for i in range(2):
            with k.heap("body"):
                for c in (-1, 1):
                    o = rect(-148, 148, *sorted((c * 28, c * 72))) if i == 0 else rect(*sorted((c * 28.1, c * 72.1)), -147.9, 147.9)
                    k.loft([(o, -.35 * t + i), (o, 0), (o, 24 - .5 * i)], [UNDER, PIERS], ROOF, TRIM)
    for i, (top, turn, c) in enumerate(((506, 0, 1), (416, 0, -1), (330, PI / 2, 1), (262, PI / 2, -1))):
        zs = [z for z in lows if z < top - 40]
        with k.at(turn=turn):
            w = lambda j: 19 - 1.7 * j
            y = c * 46 + .1 * i
            house(k, flight(zs, top, lambda j: rect(-ends[j], ends[j], y - w(j), y + w(j))), ("croisee", i), .34, step=6, pairs=2, tall=(6, 10), walls=FLATS[i:] + FLATS[:i], up=.45 * i)
            with laid(k):
                # A black wall closes each end, step by step.
                for e in (-1, 1) if not k.far else ():
                    for j, z in enumerate(zs):
                        stand(k, *sorted((e * (ends[j] - 7), e * (ends[j] + 2.4))), y - 6, y + 6, 20 if j == 0 else z - 2, (zs + [top])[j + 1] + 10, WATER, TRIM)
                        if j:
                            yard(k, (*sorted((e * (ends[j] + 5), e * (ends[j - 1] - 9))), y - w(j) + 1, y + w(j) - 1), z - .5, dice("croisee", i, e, j), 1)
                if k.near:
                    m = len(zs) - 1
                    yard(k, (-ends[m] + 10, ends[m] - 10, y - w(m) + 1, y - 2), top - .5, dice("croisee", i, "roof"), .9)
                head(k, 0, y, 26, 18, top - .5, dice("croisee", i, "head"), 16, (18, 0, 0, 0)[i])
