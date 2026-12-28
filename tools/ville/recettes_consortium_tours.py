"""Towers of the yards (style "consortium"), more of them: tour1 to tour10, and large1 to large4, as wide as several
blocks. The words are those of recettes_consortium.py and the few below. All of them stand wide in the crust and end
thin: plates that rake back, keels that end one after the other, drums drawn in, decks each smaller than the last."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, facet, lerp, rect, ring, square
from mathutils import Matrix, Vector
from recettes_consortium import SUNK, across, berth, brow, crane, flood, freight, gantry, lattice, laid, less, mains, mouth, panel, rooted, ship, stack, stand, tole


# ---- Words ----

def way(pts, z):
    """What a line through (height, value) is worth at a height."""
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if z <= b:
            return lerp(u, v, max(0.0, (z - a) / (b - a)))
    return pts[-1][1]


def plank(k, pts, out, mat, top=None):
    """In the frame of a wall: a caisson cut to any outline, no back to it."""
    k.plate(pts, -SUNK, out, mat, mat, top=top)
    less(k, -1)


def bare(k, pts, mat):
    """Where a wall is left as it is: one face of its own, a hand's breadth out. (The light of a great flat is known at
    its corners only, and what is laid there puts them in the dark.)"""
    k.plate(pts, -SUNK, .15, mat, mat)
    less(k, 0, 1, 2, 3, 5)


# What a wall is clothed with, by shares: windows, blind plates, ribs, halls open on the light, ochre plates.
YARD, OFFICES, PLANT, HULLS = (.36, .30, .13, .07, .02), (.66, .16, .08, .02, .01), (.14, .40, .32, .06, .02), (.22, .62, .04, .03, .02)


def clothe(k, side, y0, y1, r, rows=(13, 17, 21, 25), step=15.0, mix=YARD, ledge=1.4, coarse=2.4, blind=(PLATES, PLATES, PIERS, PIERS, STONE), wall=None):
    """In the frame of a wall, its flat made to live, plates cut to its raking sides: storeys between ledges, caissons
    that stand out more or less. side: from where to where it goes at a height; wall: its own matter."""
    if k.far:
        return
    wall = wall or (PLATES if STONE in blind else STONE)
    y = y0
    while y < y1 - 4:
        h = r.choice(rows) * k.by(1, coarse, 1)
        h = y1 - y if y1 - y - h < 6 else h
        lo, hi = side(y + .6), side(y + h - 1.4)
        y, z = y + h, y
        if not lo or not hi or min(lo[1] - lo[0], hi[1] - hi[0]) < 4.5:
            continue

        def cut(a, b, low, high, inset=.55):
            f, g = [(q - z - .6) / (h - 2) for q in (low, high)]
            e = [(lerp(lo[0], hi[0], t), lerp(lo[1], hi[1], t)) for t in (f, g)]
            return [(lerp(*e[0], a) + inset, low), (lerp(*e[0], b) - inset, low), (lerp(*e[1], b) - inset, high), (lerp(*e[1], a) + inset, high)]
        if k.near and ledge:
            plank(k, cut(0, 1, z + h - 1.2, z + h - .1, .1), ledge, TRIM, ROOF)
        w = lo[1] - lo[0]
        n = max(1, round(w / step / r.uniform(.8, 1.25) / k.by(1, 1.7, 1)))
        cuts = [0] + sorted((i + r.uniform(-.22, .22)) / n for i in range(1, n)) + [1]
        for a, b in zip(cuts, cuts[1:]):
            what, low, high = r.random(), z + .8, z + h - 1.8
            wide = min(lo[1] - lo[0], hi[1] - hi[0]) * (b - a)
            if wide < 3:
                continue
            c = [sum(mix[:i + 1]) for i in range(5)]
            if what < c[0]:
                plank(k, cut(a, b, low, high), r.uniform(1.0, 2.4), BANDS, ROOF)
            elif what < c[1] or (what < c[4] and not k.near):
                plank(k, cut(a, b, low, high), r.uniform(.8, 2.0), r.choice(blind), ROOF)
            elif what < c[2]:
                m = max(2, int(wide / 3.4))
                bare(k, cut(a, b, low, high, .2), wall)
                for i in range(m):
                    t, e = lerp(a, b, (i + .5) / m), .45 / wide * (b - a)
                    plank(k, cut(t - e, t + e, z + .3, z + h - 1.2, 0), 1.7, TRIM)
            elif what < c[3] and wide > 9 and h > 10:
                (p, _), (q, _), *_ = cut(a, b, low, high)
                mouth(k, (p + q) / 2, min(wide - 5, 15), z + 1.8, min(h - 5.5, 8), 2.6)
            elif what < c[4]:
                plank(k, cut(a, b, low, high), .8, SHELL)
            else:
                bare(k, cut(a, b, low, high, .2), wall)


@contextmanager
def slope(k, a, b, c, d):
    """Work on a flat face that may rake, its corners from the foot on the left (from outside) round to the head: x along
    its foot, y up it, z out of it. Gives its length and what `clothe` asks for."""
    a, b, c, d = map(Vector, (a, b, c, d))
    x = (b - a).normalized()
    n = x.cross((d - a) + (c - b)).normalized()
    m = Matrix((x, n.cross(x), n)).transposed().to_4x4()
    m.translation = a
    p = [((v - a).dot(x), (v - a).dot(n.cross(x))) for v in (a, b, c, d)]
    with k.frame(m):
        yield (p[2][1] + p[3][1]) / 2, lambda t: (lerp(p[0][0], p[3][0], t / p[3][1]), lerp(p[1][0], p[2][0], t / p[2][1]))


def skin(k, a, b, c, d, r, y0=0.0, **say):
    """`clothe` on such a face."""
    if not k.far:
        with slope(k, a, b, c, d) as (h, side):
            clothe(k, side, y0, h, r, **say)


def flat(k, prof, y, face, z0, z1, r, inner=None, outer=None, **say):
    """`clothe` on the flat of a plate on edge; face: -1 looks to -y, +1 to +y. inner, outer: the x between which it
    shows, at a height."""
    if k.far:
        return

    def side(z):
        q = across(prof, z)
        if not q:
            return None
        a, b = q[0] + .8, q[1] - .8
        if inner is not None:
            a = max(a, inner(z) if callable(inner) else inner)
        if outer is not None:
            b = min(b, outer(z))
        return (a, b) if face < 0 else (-b, -a)
    with k.wall((0, y), (1, y)) if face < 0 else k.wall((0, y), (-1, y)):
        clothe(k, side, z0, z1, r, **say)


def hazard(k, x0, x1, y0, y1, out=.7, pitch=5.0):
    """On a wall: a band of slanting stripes, ochre on black."""
    if k.far:
        return
    panel(k, x0, x1, y0, y1, out, TRIM)
    if k.near:
        h, n = y1 - y0, max(1, int((x1 - x0 - 1) / pitch))
        w = (x1 - x0 - h * .6) / n
        for i in range(n):
            a = x0 + w * i + .2
            plank(k, [(a, y0 + .15), (a + w * .5, y0 + .15), (a + w * .5 + h * .6, y1 - .15), (a + h * .6, y1 - .15)], out + .22, SHELL)


def rim(k, o, z, h=1.6, mat=SHELL, over=.5):
    """The edge of a deck, all round an outline: an ochre lip."""
    if k.far:
        return
    for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
        with k.wall(a, b):
            l = math.dist(a, b)
            panel(k, -over * .4, l + over * .4, z - h, z + .16 + .02 * (i % 3), over + .02 * (i % 2), mat, mat)


def perch(k, x0, x1, w, z, r, load="ship", strut=26.0):
    """A deck thrown out along x, its nose cut; two raking struts, an ochre lip, what stands on it."""
    if k.far:
        return
    n = w * .28
    o = [(x0, -w / 2), (x1 - n, -w / 2), (x1, -w / 2 + n), (x1, w / 2 - n), (x1 - n, w / 2), (x0, w / 2)]
    i = [(x0, -w * .36), (x1 - n - 3, -w * .36), (x1 - 4, -w * .2), (x1 - 4, w * .2), (x1 - n - 3, w * .36), (x0, w * .36)]
    k.loft([(i, z - 4.5), (o, z - 1.7), (o, z)], [PLATES, SHELL], DECK, TRIM)
    for y in (-w * .3, w * .3) if k.near and strut else ():
        k.bar((x0, y, z - strut), (lerp(x0, x1, .7), y, z - 3), 1.5, 1.5, TRIM)
    if k.near:
        stand(k, x1 - 1.4, x1 - .7, -w * .12, w * .12, z, z + 1.0, ENGINE)
    c = (x0 + x1) / 2
    if load == "ship":
        ship(k, c, 0, z, r.uniform(-.2, .2), min(x1 - x0, w * 1.3) / 38)
    elif load == "freight":
        freight(k, (x0 + 1, x1 - n, -w / 2 + 1.4, w / 2 - 1.4), z, r, 2, .7)
    elif load == "shed":
        stand(k, x0, lerp(x0, x1, .6), -w * .34, w * .3, z, z + 7, BANDS, ROOF)


def pylon(k, x, y, z0, z1, w0, w1, n, mat=TRIM, t=.7):
    """A mast of lattice drawn in to its head."""
    if not k.near:
        return k.loft([(square(x, y, w0 * .8), z0), (square(x, y, w1 * .8), z1)], mat, mat, mat)
    c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]

    def at(q, f):
        w = lerp(w0, w1, f) / 2
        return (x + c[q % 4][0] * w, y + c[q % 4][1] * w, lerp(z0, z1, f))
    for q in range(4):
        k.bar(at(q, 0), at(q, 1), t, t, mat)
        # (Panels as high as they are wide: shorter and shorter.)
        f = [1 - (w1 / w0) ** (i / n) for i in range(n + 1)] if w1 < w0 * .8 else [i / n for i in range(n + 1)]
        f = [g / f[-1] for g in f]
        k.beam([at(q + i % 2, f[i]) for i in range(n + 1)], t * .7, t * .8, mat, (0, 1, 0) if q % 2 == 0 else (1, 0, 0))
        less(k, -1, -2)


def plots(k, outlines, z1, tall, cut=8):
    """Several feet, a street between them that goes down into the dark; at the very bottom they are one."""
    for i, o in enumerate(outlines):
        if k.far and i > 0:
            with laid(k):
                k.prism(o, -.35 * tall, z1, PIERS, DECK)
            continue
        rooted(k, o if k.far else facet(o, cut)[0], z1 + .15 * i, tall)
    if not k.far:
        xs, ys = [x for o in outlines for x, _ in o], [y for o in outlines for _, y in o]
        with k.heap("body"):
            k.box(min(xs) + 14, max(xs) - 14, min(ys) + 14, max(ys) - 14, -.35 * tall + 2, -.35 * tall + 8, UNDER)


def strip(k, a, b, y0, y1, mat=SHELL, t=.5):
    """What covers a steep edge of a plate, from a to b (x, z)."""
    tole(k, [(a[0] - t, a[1]), (a[0] + t, a[1]), (b[0] + t, b[1]), (b[0] - t, b[1])], y0, y1, mat, mat, mat, mat)


def crown(k):
    """What must not be the first to go when there is little room: at the middle distance, of the mass itself."""
    return k.heap("add") if k.lod == 1 else laid(k)


def line(k, a, b, w, mat=ENGINE):
    """A line of light, or an edge, from point to point."""
    if not k.far:
        k.bar(a, b, w, w, mat)


def sheds(k, p, z, r, n=3, tall=(4, 9), mats=(BANDS, MACHINE, STONE, PIERS)):
    """Small plant in a row on a level."""
    x0, x1, y0, y1 = p
    along = x1 - x0 > y1 - y0
    for i in range(k.by(n, max(1, n // 2), 0)):
        a, b = (i + r.uniform(.04, .2)) / k.by(n, max(1, n // 2), 1), (i + r.uniform(.75, .95)) / k.by(n, max(1, n // 2), 1)
        c, d = r.uniform(0, .2), r.uniform(.75, 1)
        if not along:
            a, b, c, d = c, d, a, b
        stand(k, lerp(x0, x1, a), lerp(x0, x1, b), lerp(y0, y1, c), lerp(y0, y1, d), z, z + r.uniform(*tall), r.choice(mats), ROOF)


# ---- Towers ----

def tour1(k, p, s):
    """The four keels: the seat of the yards. Four great keels of two plates each lean together against a mast and end one
    after the other; their stems step back, a deck on each step; low houses in the angles between them."""
    r = random.Random(s * 7 + 1)
    keels = ((0.0, 77.0, 764.0), (PI / 2, 74.0, 560.0), (PI, 78.0, 662.0), (PI * 1.5, 73.0, 440.0))
    core = ((60, 20), (430, 16), (700, 10), (796, 7))
    rooted(k, facet(rect(-77, 77, -77, 77), 24)[0] if not k.far else rect(-72, 72, -72, 72), 70, 860)

    def stem(top, reach, n=6):
        """Its profile: a curve that hollows as it climbs, cut in steps."""
        x = lambda f: 11 + (reach - 11) * (1 - f) ** 2.1
        z = lambda f: lerp(84, top, f ** .92)
        out = [(4, 30), (reach, 30)]
        for j in range(n):
            a, b = x(j / n), x((j + 1) / n)
            out += [(a, z(j / n) if j else 74), (lerp(a, b, .30), z((j + 1) / n))]
        return out + [(4, top)]
    with laid(k) if k.far else k.heap("body"):
        k.loft([(square(0, 0, 2 * w), z) for z, w in core], [PLATES, STONE, PLATES], ROOF, TRIM)
    for i, (turn, reach, top) in enumerate(keels):
        with k.at(turn=turn):
            if k.far:
                with laid(k):
                    tole(k, [(4, 60), (reach, 60), (lerp(reach, 11, .62), lerp(84, top, .3)), (lerp(reach, 11, .92), lerp(84, top, .7)), (11, top), (4, top)], -9, 9, STONE if i % 2 else PLATES)
                continue
            for y0, y1, f in ((-9.5, -1.7, 1.0), (1.7, 9.5, .93)):
                q = stem(lerp(84, top, f), reach - 3 * (f < 1))
                tole(k, q, y0, y1, STONE if i % 2 else PLATES)
                with laid(k):
                    steps = [(a, b) for a, b in zip(q[3:-1:2], q[4:-1:2])]
                    for j, (a, b) in enumerate(steps):
                        # The lip of the deck, and storeys that stand out of the raking stem over it.
                        k.bar((a[0] - .3, (y0 + y1) / 2, a[1] - .7), (a[0] + .5, (y0 + y1) / 2, a[1] - .7), y1 - y0 + .8, 1.7, SHELL)
                        if j < 3 and a[0] - b[0] > 7:
                            (freight if (i + j) % 2 else sheds)(k, (b[0] + 1, a[0] - 1, y0 + .6, y1 - .6), a[1], r)
                    if k.near:
                        for (x0, z0), (x1, z1) in zip(q[2:-1:2], q[3:-1:2]):
                            m = max(1, int((z1 - z0) / 30))
                            for u in range(m):
                                g = (u + .4) / m
                                x, z = lerp(x0, x1, g), lerp(z0, z1, g)
                                k.box(x - 3, x + 2.2, y0 + 1, y1 - 1, z, z + 9, BANDS, DECK)
                    b, t = q[-2][0], q[-1][1]
                    k.box(4, b - .6, y0 + .8, y1 - .8, t - .1, t + 5, BANDS, ROOF)
                    k.box(4, b + .8, y0 - .5, y1 + .5, t + 4.9, t + 6, PLATES, ROOF)
                flat_ = lambda z: way(core, z) + .6
                with laid(k):
                    flat(k, q, y0 if y0 < 0 else y1, -1 if y0 < 0 else 1, 78, q[-1][1] - 2, r, flat_, rows=(25, 33, 42), step=19, mix=((.34, .10, .10, .06, .02), (.44, .08, .08, .04, .02))[i % 2], blind=(PIERS, PIERS, PLATES), wall=STONE if i % 2 else PLATES)
            with laid(k):
                # The slot between its plates, lit all the way up.
                for a, b in zip(q[2:-1:2], q[3:-1:2]):
                    line(k, (a[0] - 5, 0, a[1] + 4), (b[0] - 5, 0, b[1] - 3), .8, ENGINE if i % 2 else LAMP)
        # The houses of the angle after it.
        with k.at(turn=turn):
            a, h, g = (46, 42, 48, 40)[i], (104, 132, 116, 150)[i], (138, 186, 162, 224)[i]
            with laid(k) if k.far else k.heap("body"):
                k.box(5, a, 5, a - 4, 60, h, (PLATES, STONE)[i % 2], DECK)
                k.box(5, a - 17, 5, a - 19, 60, g, (STONE, PLATES)[i % 2], DECK)
            with laid(k):
                for e, d, lo, hi in ((a, a - 4, 74, h), (a - 17, a - 19, h, g)):
                    skin(k, (e, 10, lo), (e, d, lo), (e, d, hi), (e, 10, hi), r, rows=(17, 25), step=16, mix=OFFICES)
                    skin(k, (e, d, lo), (10, d, lo), (10, d, hi), (e, d, hi), r, rows=(17, 25), step=16, mix=YARD)
                    rim(k, rect(9.5, e, 9.5, d), hi, 1.4)
                if not k.far:
                    sheds(k, (a - 14, a - 3, 12, a - 8), h, r, 3)
                    (ship(k, 19, 17, g, .8, .42) if i % 2 else sheds(k, (12, a - 20, 12, a - 21), g, r, 2, (5, 11)))
    with laid(k):
        # The mast over them all.
        for j, z in enumerate((596, 676, 730)):
            w = way(core, z) + 3.4
            k.box(-w, w, -w, w, z, z + 2.2, SHELL if j == 1 else TRIM, DECK)
        if k.near:
            for i in range(4):
                with k.at(turn=i * PI / 2):
                    w = lambda z: way(core, z)
                    for z0, z1 in ((446, 594), (600, 674), (680, 728), (734, 794)):
                        # (Beside the keel that is still there, or right across.)
                        for e, g in ((-1, -.45), (.45, 1)) if keels[i][2] > z1 - 20 and z0 < 700 else ((-1, 1),):
                            skin(k, (w(z0), e * w(z0), z0), (w(z0), g * w(z0), z0), (w(z1), g * w(z1), z1), (w(z1), e * w(z1), z1), r, rows=(13, 21) if z0 > 590 else (21, 29), step=9 if z0 > 590 else 12, mix=OFFICES)
        for i in range(k.by(4, 0, 0)):
            with k.at(turn=(i + .5) * PI / 2):
                freight(k, (64, 78, -11, 11), 70, r, 3)
    with crown(k):
        pylon(k, 0, 0, 795, 859, 9, 1.2, 9, SHELL)


def tour2(k, p, s):
    """The sheaf: seven six-sided hull tubes stood on end side by side, a slot of light between them; round the highest the
    six others go down like a stair, a different trade on the head of each."""
    r = random.Random(s * 5 + 2)
    rooted(k, facet(rect(-93, 93, -90, 90), 30)[0] if not k.far else rect(-84, 84, -82, 82), 68, 720)
    big, gap = 31.0, 2.6
    ap = big * math.cos(PI / 6)
    far = 2 * ap + gap
    tops = [540, 462, 390, 318, 246, 176]
    tubes = [(0.0, 0.0, 632)] + [(far * math.cos(i * PI / 3), far * math.sin(i * PI / 3), t) for i, t in enumerate(tops)]
    six = lambda x, y, q: ring(x, y, q, 6, PI / 6)
    for n, (x, y, t) in enumerate(tubes):
        # Each draws in a little, toward the one in the middle.
        up = lambda z: lerp(1.0, .80, (z - 60) / 580)
        c = lambda z: (x * up(z), y * up(z), big * up(z))
        mat = (STONE, PLATES, STONE, PLATES, PLATES, STONE, PLATES)[n]
        with laid(k) if k.far else k.heap("add"):
            k.loft([(six(*c(60)), 60), (six(*c(t)), t)] if k.far else [(six(*c(60)), 60), (six(*c(t - 9)), t - 9), (six(*c(t)[:2], c(t)[2] * .80), t)], [mat, SHELL if n % 3 == 1 else mat], DECK, TRIM)
        if k.far:
            continue
        with laid(k):
            for i in range(6):
                # A side of it: what shows is over the head of the next one.
                if n == 0:
                    z0 = tops[i]
                else:
                    a = i - (n - 1)
                    o = {0: 0, 1: 0, 5: 0, 2: tops[n % 6], 4: tops[(n - 2) % 6], 3: 632}[a % 6]
                    z0 = max(72, o)
                z1 = t - 10
                if z1 - z0 < 20:
                    continue
                z0 += 3
                lo, hi = [[(*q, z) for q in six(*c(z))] for z in (z0, z1)]
                j = (i - 1) % 6
                skin(k, lo[j], lo[i], hi[i], hi[j], r, rows=((17, 25, 34), (13, 21), (34, 42))[n % 3], step=28, mix=(HULLS, OFFICES, PLANT, YARD)[n % 4], ledge=1.0)
                if k.near:
                    # Its edge, planed: a rib from foot to head.
                    q = 1.012
                    e0, e1 = [((v[0] - c(z)[0]) * q + c(z)[0], (v[1] - c(z)[1]) * q + c(z)[1], z) for v, z in ((lo[i], z0), (hi[i], z1))]
                    k.bar(e0, e1, 1.5, 1.5, TRIM)
                    less(k, 0, 1)
            for j, z in enumerate(range(130, int(t) - 20, k.by(68, 136, 1))):
                o = c(z)
                k.loft([(six(o[0], o[1], o[2] + 1.7), z), (six(o[0], o[1], o[2] + 1.7), z + 2.4)], SHELL if (j + n) % 4 == 0 else TRIM, ROOF, TRIM)
    if k.far:
        with laid(k):
            k.mast(0, 0, 632, 2.0, 86)
        return
    head = lambda i: (tubes[i][0] * lerp(1.0, .80, (tubes[i][2] - 60) / 580), tubes[i][1] * lerp(1.0, .80, (tubes[i][2] - 60) / 580), tubes[i][2])
    with laid(k):
        # Light in the slots, from the crust up.
        for i in range(6):
            z0, z1, a = 74, min(tops[i], tops[(i + 1) % 6]) - 4, (i + .5) * PI / 3
            f0, f1 = [lerp(1.0, .80, (z - 60) / 580) * far / math.sqrt(3) for z in (z0, z1)]
            line(k, (f0 * math.cos(a), f0 * math.sin(a), z0), (f1 * math.cos(a), f1 * math.sin(a), z1), 1.6, ENGINE if i % 2 else LAMP)
        # The heads: a berth, tanks, a berth, stacks, the bridge, a crane; the mast on the highest.
        for i in (6, 4):
            x, y, z = head(i)
            berth(k, (x - 14, x + 14, y - 13, y + 13), z, True, .5 * i)
            flood(k, x - 16, y + 10, z, 11)
        x, y, z = head(5)
        for a in range(k.by(3, 2, 1)):
            q = a * TAU / 3 + .4
            k.lathe([(6.0, z - .1), (6.0, z + 9), (4.6, z + 11.5), (0, z + 12.4)], k.by(12, 6, 4), [STONE, TRIM, TRIM], (x + 9 * math.cos(q), y + 9 * math.sin(q)))
        mains(k, [(x + 8, y, z + 6), (x + 8, y, z + 15), (x - 8, y, z + 15), (x - 8, y, z)], .8, SHELL)
        x, y, z = head(3)
        for a, b, q, h in ((-7, -5, 3.6, 44), (6, -6, 2.8, 34), (0, 8, 3.2, 27)):
            stack(k, x + a, y + b, z, q, h, 3)
        x, y, z = head(2)
        if k.near:
            brow(k, x - 13, x + 13, y - 11, y + 11, z, 7, r, 2, 26, 715)
        x, y, z = head(1)
        if k.near:
            sheds(k, (x - 14, x + 6, y - 13, y - 2), z, r, 2)
            crane(k, x + 4, y + 6, z, 31.5, 30, 2.2, r, SHELL)
        else:
            with crown(k):
                k.box(x + 3, x + 5, y + 5, y + 7, z - 4, z + 36, SHELL)
                k.bar((x + 10, y - 2.2, z + 34.5), (x - 13.6, y + 30.2, z + 34.5), 1.4, 1.6, SHELL)
        if k.near:
            brow(k, -14, 14, -12, 12, 632, 8, r, 3, 34, 715)
        # At the foot, freight; walks from tube to tube.
        rim(k, facet(rect(-93, 93, -90, 90), 30)[0], 68)
        for i in range(6):
            with k.at(turn=(i + .5) * PI / 3):
                freight(k, (70, 83, -14, 14), 68, r, 3)
        for i, z in ((1, 300), (2, 236), (3, 196), (0, 380), (4, 130)):
            a = (i + .5) * PI / 3
            f = lerp(1.0, .80, (z - 60) / 580) * far * .80
            with k.at(f * math.cos(a), f * math.sin(a), 0, a):
                perch(k, -14, 13, 17, z, r, ("ship", "shed")[i % 2], 18)
    with crown(k):
        if not k.near:
            k.box(-14, 14, -12, 12, 631, 646, BANDS, ROOF)
        pylon(k, 0, 0, 645, 719, 9, 1.4, 8, SHELL)


def tour3(k, p, s):
    """The sheerlegs: two legs of raking plates lean upon each other over an open shaft; a hull goes up between them on its
    cables, from the crust to the slips; decks tie the legs together, shorter and shorter."""
    r = random.Random(s * 3 + 4)
    xo = lambda z: lerp(76, 9, (z - 60) / 590)
    xi = lambda z: max(-1.0, lerp(41, -1, (z - 60) / 420))
    plots(k, [rect(*sorted((g * 34, g * 79)), -44, 44) for g in (-1, 1)], 68, 760, 7)
    # Legs: which way, from y to y, how high, what of.
    legs_ = ((1, -34, -13.5, 392, PLATES), (1, -11, 11, 662, STONE), (1, 13.5, 34, 566, PLATES), (-1, -34, -13.5, 510, STONE), (-1, -11, 11, 648, PLATES), (-1, 13.5, 34, 330, STONE))
    for i, (g, y0, y1, t, m) in enumerate(legs_):
        half = [(xi(60), 30), (xo(60), 30), (xo(60), 60), (xo(t), t)] + ([(-1, t), (-1, 480)] if t > 480 else [(xi(t), t)]) + [(xi(60), 60)]
        q = half if g > 0 else [(-x, z) for x, z in half[::-1]]
        if k.far:
            if i in (0, 2, 3, 5):
                with laid(k):
                    y0, y1 = (y0, 0) if y0 < 0 else (0, y1)
                    tole(k, q, y0, y1, m)
            continue
        tole(k, q, y0, y1, m)
        with laid(k):
            a, b = sorted((g * xo(t), g * xi(t)))
            k.box(a + 1, b - 1, y0 + 1, y1 - 1, t - .5, t + 6, BANDS, ROOF)
            k.box(a - .3, b + .3, y0 - .4, y1 + .4, t + 5.9, t + 7.2, PLATES, ROOF)
            if t < 600:
                k.box(lerp(a, b, .3), lerp(a, b, .7), y0 + 4, y1 - 4, t + 7.1, t + 11, MACHINE, ROOF)
                k.mast(lerp(a, b, .5), (y0 + y1) / 2, t + 11, .5, 26)
            # Its back, seen from without: storeys, ochre along both edges.
            e = [(g * xo(z), y, z) for z, y in ((74, y0), (74, y1), (t - 3, y1), (t - 3, y0))]
            e = e if g > 0 else [e[1], e[0], e[3], e[2]]
            skin(k, *e, r, rows=(17, 25, 34), step=24, mix=(OFFICES, PLANT, YARD)[i % 3])
            for y in (y0, y1) if k.near else ():
                line(k, (g * (xo(74) + .5), y, 74), (g * (xo(t) + .5), y, t), 1.3, SHELL if i % 2 else TRIM)
            # The face over the shaft: blades, a line of light.
            top = min(t, 470) - 4
            for y in (lerp(y0, y1, .2), lerp(y0, y1, .5), lerp(y0, y1, .8)) if k.near else ():
                line(k, (g * (xi(74) - .6), y, 74), (g * (xi(top) - .6), y, top), 1.5, TRIM)
            line(k, (g * (xi(90) - .5), lerp(y0, y1, .35), 90), (g * (xi(top) - .5), lerp(y0, y1, .35), top - 8), .8, ENGINE)
            if abs(y0) > 12 or abs(y1) > 12:
                flat(k, q, y0 if y0 < 0 else y1, -1 if y0 < 0 else 1, 74, t - 3, r, rows=(13, 17, 25), step=15, mix=(YARD, OFFICES, YARD, HULLS, YARD, PLANT)[i])
    # What shows of the middle plates over their neighbours.
    if k.far:
        with laid(k):
            tole(k, [(-xo(400), 400), (xo(400), 400), (xo(656), 656), (-xo(656), 656)], -11, 11, STONE)
            for z in (150, 330):
                k.box(-xi(z) - 1, xi(z) + 1, -24, 24, z - 6, z, SHELL, DECK)
            k.mast(0, 0, 656, 4.0, 102)
        return
    with laid(k):
        for g, y, lo, t in ((1, -11, 404, 656), (1, 11, 578, 656), (-1, -11, 522, 642), (-1, 11, 342, 642)):
            q = [(0, lo - 9), (xo(lo - 9), lo - 9), (xo(t), t), (0, t)] if g > 0 else [(-xo(lo - 9), lo - 9), (0, lo - 9), (0, t), (-xo(t), t)]
            flat(k, q, y, -1 if y < 0 else 1, lo, t, r, rows=(13, 17, 25), step=13, mix=OFFICES)
        # The ties: decks from leg to leg, ships and freight on them.
        for i, (z, w) in enumerate(((132, 27), (296, 24), (372, 20))):
            x = xi(z) + 1.5
            tole(k, [(-x, z - 9), (x, z - 9), (x - 1, z), (1 - x, z)], -w, w, PLATES, TRIM, DECK)
            for y in (-w, w):
                with k.wall((-x, y), (x, y)) if y < 0 else k.wall((x, y), (-x, y)):
                    hazard(k, 2, 2 * x - 2, z - 3.6, z - .4, .6, 5)
            if k.near:
                lattice(k, (-x, 0, z - 13), (x, 0, z - 13), 5, 7, max(4, int(x / 3)), TRIM, .5)
            if i == 0:
                berth(k, (-x + 4, -4, -w + 2, w - 2), z, True, 1.57)
                freight(k, (1, x - 4, -w + 2, w - 2), z, r, 3)
            else:
                sheds(k, (-x + 4, x - 4, -w + 2, w - 8), z, r, 3)
        # The hull on its way up, its cables, the head of the hoist.
        with k.at(0, 0, 214, .0), k.frame(Matrix.Rotation(-PI / 2, 4, "Y")):
            ship(k, 0, 0, -10, 0, 1.9)
        for x, y in ((-5, -6), (5, -6), (5, 6), (-5, 6)):
            line(k, (x, y, 236), (x, y, 288), .5, TRIM)
        for g in (-1, 1):
            rim(k, facet(rect(*sorted((g * 34, g * 79)), -44, 44), 7)[0], 68)
            for y in (-40, 38):
                freight(k, (*sorted((g * 40, g * 72)), y, y + 3.4), 68, r, 2)
    with crown(k):
        k.box(-6, 6, -8, 8, 661, 684, MACHINE, ROOF)
        k.box(-7, 7, -10, 10, 683.8, 686, SHELL, DECK)
        pylon(k, 0, 0, 685.8, 757, 11, 1.4, 9, SHELL)


def tour4(k, p, s):
    """The hull on its stern: a ship's hull stood on end and split down its keel; one half is whole, of the other the
    plating stops at two thirds and the ribs go on alone. Offices of the shipwrights."""
    r = random.Random(s * 9 + 5)
    rooted(k, facet(rect(-68, 68, -67, 67), 18)[0] if not k.far else rect(-64, 64, -64, 64), 66, 600)
    n, half = k.by(7, 7, 4), 4.2
    size = lambda z: max(.10, (1 - ((z - 60) / 545) ** 2.1) ** .72) if z < 590 else .10

    def shell_(g, z):
        """Half its section at a height, from one end of the slot round to the other."""
        f = size(z)
        o = [(62 * f * math.cos(PI * i / n), half + 54 * f * math.sin(PI * i / n) ** .85) for i in range(n + 1)]
        return o if g > 0 else [(-x, -y) for x, y in o]
    for g, m in ((1, STONE), (-1, PLATES)):
        zs = [60, 150, 230, 305, 375, 440, 500, 545, 572] if g > 0 else [60, 150, 230, 305, 350, 392]
        if k.far:
            zs = [60, 240, 440, 572] if g > 0 else [60, 240, 392]
        with laid(k) if k.far else k.heap("body"):
            k.loft([(shell_(g, z), z) for z in zs], m, DECK, TRIM)
        if k.far:
            continue
        with laid(k):
            for j, (a, b) in enumerate(zip(zs, zs[1:])):
                lo, hi = shell_(g, max(a, 72)), shell_(g, b)
                for i in range(n):
                    e = [(*lo[i], max(a, 72)), (*lo[i + 1], max(a, 72)), (*hi[i + 1], b), (*hi[i], b)]
                    skin(k, *e, r, rows=(18.7, 25) if b - a > 50 else (17,), step=24, mix=(HULLS if g > 0 else YARD, OFFICES, HULLS)[(i + j) % 3], ledge=.9 if j % 2 else 0, blind=(STONE, STONE, PLATES, PIERS) if g > 0 else (PLATES, PLATES, STONE, PIERS))
                    if k.near:
                        # A frame at each edge of the plating.
                        q = lambda v, z: (v[0] * 1.012, v[1] * 1.012, z)
                        k.bar(q(lo[i], max(a, 72)), q(hi[i], b), 1.3, 1.3, TRIM)
                        less(k, 0, 1)
                        # A strake where one tier of plates ends.
                        k.bar(q(hi[i], b), q(hi[i + 1], b), 1.8, 2.2, SHELL if j % 3 == 2 else TRIM)
                        less(k, 0, 1)
    if k.far:
        with laid(k):
            for i in (1, 2, 3):
                a, b = shell_(-1, 380)[i], shell_(-1, 505)[i]
                k.bar((*a, 380), (*b, 505), 3, 3, TRIM)
            k.mast(0, 6, 570, 2.4, 29)
        return
    with laid(k):
        # The ribs without plates, their stringers, the crane that hangs the next.
        zs = [390, 418, 446, 474, 502, 530]
        fine = 2 * n
        def rib(i, z):
            f, a = size(z), PI * i / fine
            return (-62 * f * math.cos(a), -half - 54 * f * math.sin(a) ** .85, z)
        ends = [502, 530, 474, 530, 502, 530, 530, 502, 530, 530, 474, 502, 446, 474, 418]
        with crown(k):
            for i in range(0, fine + 1, k.by(1, 2, 9)):
                for z0, z1 in zip(zs[::k.by(1, 2, 1)], zs[k.by(1, 2, 1)::k.by(1, 2, 1)]):
                    if z1 <= ends[i % 15] + k.by(0, 20, 0):
                        k.bar(rib(i, z0), rib(i, z1), k.by(2.2, 3, 3), k.by(2.2, 3, 3), SHELL if i % 4 == 1 else TRIM)
                        if k.near:
                            less(k, 0, 1)
        for z in zs[1:]:
            for i in range(fine if k.near else 0):
                if z <= min(ends[i % 15], ends[(i + 1) % 15]):
                    k.bar(rib(i, z), rib(i + 1, z), 1.6, 1.6, SHELL if z == 446 else TRIM)
                    less(k, 0, 1)
            if k.near and z < 510:
                k.bar(rib(0, z), rib(fine, z), 1.6, 1.6, TRIM)
        o = shell_(-1, 392)
        rim(k, o, 392, 2.0)
        berth(k, (-22, 6, -31, -6), 392, True, .1)
        sheds(k, (10, 27, -22, -7), 392, r, 2)
        crane(k, 26, -10, 392, 40, 30, 2.5, r, SHELL)
        # The slot: light, walks across it.
        for x in (-1, 1):
            for z0, z1 in ((74, 230), (236, 384)):
                line(k, (x * (62 * size(z0) - 5), 0, z0), (x * (62 * size(z1) - 5), 0, z1), 1.0, ENGINE)
        for i, z in enumerate((112, 168, 224, 280, 336)):
            x = 62 * size(z) - 2
            for g in (-1, 1):
                k.box(min(g * x, g * (x - 9)), max(g * x, g * (x - 9)), -half - .4, half + .4, z, z + 5, (PLATES, SHELL)[i % 2], DECK)
        # What shows of the whole half over the other: the keel plate, offices along it.
        if k.near:
            with k.wall((0, half), (1, half)):
                clothe(k, lambda z: (-62 * size(z) + 2, 62 * size(z) - 2), 400, 560, r, rows=(13, 17), step=14, mix=OFFICES)
        # Shores: the cradle that holds it upright.
        for i in range(k.by(12, 6, 0)):
            a = TAU * (i + .5) / k.by(12, 6, 1)
            c, q = math.cos(a), math.sin(a)
            f = size(168)
            k.bar((67 * max(-.98, min(.98, c * 1.25)), 66 * max(-.98, min(.98, q * 1.25)), 66), (62 * f * c, (half + 54 * f * abs(q) ** .85) * (1 if q > 0 else -1), 168), 2.2, 2.2, SHELL if i % 3 == 0 else TRIM)
        rim(k, facet(rect(-68, 68, -67, 67), 18)[0], 66)
        for x, y in ((-60, -52), (46, -52), (-60, 40), (46, 40)) if k.near else ():
            freight(k, (x, x + 13, y, y + 9), 66, r, 3)
    with crown(k):
        k.box(-4, 4, 6, 12, 571, 578, BANDS, ROOF)
        pylon(k, 0, 9, 577.9, 599, 4, 1, 4, SHELL)


def tour5(k, p, s):
    """The pilots' mast: a three-sided needle on three raking keels, from which all that flies over the yards is guided; it
    draws in four times, a striped collar and a cabin at each."""
    r = random.Random(s * 11 + 6)
    tri = lambda q, c, turn=0.0: facet(ring(0, 0, q, 3, turn), c)[0]
    rooted(k, ring(0, 0, 59.6, 6) if not k.far else ring(0, 0, 59, 6), 70, 900)
    stages = ((60, 34, 330, 27), (330, 22, 520, 18), (520, 14.5, 680, 11.5), (680, 9, 806, 6.4))
    for j, (z0, a, z1, b) in enumerate(stages):
        m = (PLATES, STONE, PLATES, STONE)[j]
        with laid(k) if k.far else k.heap("body"):
            if k.far:
                k.loft([(ring(0, 0, a * .93, 3), z0 - 1), (ring(0, 0, b * .93, 3), z1)], m, DECK, TRIM)
                continue
            k.loft([(tri(a, a * .3), z0 - 1), (tri(b, b * .3), z1)], m, DECK, TRIM)
        with laid(k):
            lo, hi = tri(a, a * .3), tri(b, b * .3)
            for i in range(3):
                # A side: two fields of storeys and a spine between them; a blade on each planed corner.
                u, v = lo[2 * i + 1], lo[(2 * i + 2) % 6]
                uu, vv = hi[2 * i + 1], hi[(2 * i + 2) % 6]
                z = max(z0, 74)
                f = (z - z0) / (z1 - z0)
                u, v = [(lerp(e[0], g[0], f), lerp(e[1], g[1], f)) for e, g in ((u, uu), (v, vv))]
                skin(k, (*u, z), (*v, z), (*vv, z1), (*uu, z1), r, rows=(17, 21, 29) if j < 2 else (13, 21), step=(15, 13, 11, 9)[j], mix=(YARD, OFFICES, PLANT, OFFICES)[(j + i) % 4], ledge=1.0)
                if k.near:
                    a0, a1 = [((e[0] + g[0]) / 2, (e[1] + g[1]) / 2) for e, g in ((lo[2 * i], lo[2 * i + 1]), (hi[2 * i], hi[2 * i + 1]))]
                    q = 1.03
                    k.bar((a0[0] * q, a0[1] * q, z0 + 2), (a1[0] * q, a1[1] * q, z1), 2.4 - .4 * j, 3.0 - .5 * j, TRIM if j % 2 else SHELL)
            if j < 3:
                # The collar: a deck, stripes on its lip, the cabin on it, a pad thrown out.
                w = b * 1.32
                o = tri(w, w * .34)
                k.loft([(tri(b, b * .3), z1 - 11), (o, z1 - 4), (o, z1 + .2)], [PLATES, TRIM], DECK, TRIM)
                for e, g in zip(o, o[1:] + o[:1]):
                    with k.wall(e, g):
                        l = math.dist(e, g)
                        if l > 9:
                            hazard(k, .4, l - .4, z1 - 3.8, z1 - .2, .5, 4.4)
                if k.near:
                    for i in range(3):
                        with k.at(turn=i * TAU / 3):
                            stand(k, stages[j + 1][1] * .5, w * .80, -4, 4, z1, z1 + 8, BANDS, ROOF)
                            stand(k, w * .93, w * .93 + .8, -.4, .4, z1, z1 + 2.2, ENGINE)
    tops = (352, 296, 408)
    for i in range(3):
        with k.at(turn=i * TAU / 3):
            t = tops[i]
            q = [(6, 30), (57.5, 30), (57, 84), (40, 170), (28, 262), (22, t), (6, t)]
            if k.far:
                with laid(k):
                    tole(k, [(6, 60), (57, 60), (57, 84), (30, 240), (20, t), (6, t)], -5.5, 5.5, STONE if i == 1 else PLATES)
                continue
            for y0, y1 in ((-6.6, -1.4), (1.4, 6.6)):
                tole(k, q, y0, y1, STONE if i == 1 else PLATES)
            with laid(k):
                for a, b in zip(q[2:5], q[3:6]):
                    for y in (-4, 4) if k.near else ():
                        strip(k, a, b, y - 2.8, y + 2.8)
                    line(k, (a[0] - 4, 0, a[1]), (b[0] - 4, 0, b[1] - 3), .8, LAMP if i else ENGINE)
                flat(k, q, -6.6, -1, 76, t - 3, r, lambda z: 16, rows=(13, 21, 29), step=13, mix=YARD)
                flat(k, q, 6.6, 1, 76, t - 3, r, lambda z: 16, rows=(13, 21, 29), step=13, mix=PLANT)
                k.box(8, 23, -7.4, 7.4, t - .5, t + 4, BANDS, ROOF)
                k.box(7, 24, -8, 8, t + 3.9, t + 5, PLATES, ROOF)
                perch(k, way(((84, 57), (170, 40), (262, 28), (408, 22)), 176) - 3, 56, 19, 176 + 10 * i, r, ("ship", "shed", "freight")[i], 20)
        # Between two keels, at the foot.
        with k.at(turn=(i + .5) * TAU / 3):
            with laid(k):
                k.box(8, 30, -17, 17, 68, 118 + 16 * i, STONE if i % 2 else PLATES, DECK) if not k.far else None
                e, h = 30, 118 + 16 * i
                skin(k, (e, -17, 71), (e, 17, 71), (e, 17, h), (e, -17, h), r, rows=(13, 17), step=12, mix=OFFICES)
                if not k.far:
                    rim(k, rect(14, 30, -17, 17), h, 1.5)
                    sheds(k, (19, 28, -14, 14), h, r, 2)
    with laid(k):
        rim(k, ring(0, 0, 59.6, 6), 70, over=.2)
        for i in range(k.by(3, 0, 0)):
            with k.at(turn=(i + .5) * TAU / 3):
                freight(k, (34, 48, -16, 16), 70, r, 3)
    with crown(k):
        k.box(-6, 6, -6, 6, 805, 811, BANDS, ROOF)
        k.box(-7, 7, -7, 7, 810.8, 812.4, SHELL, DECK)
        if k.near:
            pylon(k, 0, 0, 812, 899, 6.4, .9, 14, TRIM, .6)
            for z in (838, 862):
                k.box(-4.4, 4.4, -.5, .5, z, z + 1, SHELL)
        else:
            k.mast(0, 0, 812, 2.6, 87)


def tour6(k, p, s):
    """The sail: a mast with the lifts in it, and hung from it three blades with one curved edge, battens across them, each
    lower than the next: the drawing offices, long decks where the edge draws back."""
    r = random.Random(s * 13 + 8)
    rooted(k, facet(rect(-48, 48, -32, 32), 8)[0] if not k.far else rect(-48, 48, -32, 32), 68, 700)
    mast_ = 30.0  # where the mast begins

    def leaf(top, foot, m):
        """Its edge: nearly upright at the foot, more and more drawn back to the mast."""
        x = lambda f: lerp(foot, mast_ - 9, 1 - (1 - f ** 1.9) ** .80)
        return [(foot, 30), (mast_ + 2, 30), (mast_ + 2, top)] + [(x(j / m), lerp(72, top, j / m)) for j in range(m, -1, -1)]
    leaves = ((-19.5, -8, 452, -45, PLATES), (-5, 6.5, 636, -47, STONE), (9.5, 20.5, 330, -44, PLATES))
    m = k.by(11, 6, 4)
    with laid(k) if k.far else k.heap("body"):
        k.loft([(rect(mast_, 47, -12, 13), 60), (rect(mast_, 46, -11, 12), 420), (rect(mast_, 42, -6, 8), 660)], [PLATES, PIERS], ROOF, TRIM)
    for i, (y0, y1, t, a, mat) in enumerate(leaves):
        q = leaf(t, a, m)
        if k.far:
            with laid(k):
                tole(k, q, y0, y1, mat)
            continue
        tole(k, q, y0, y1, mat)
        edge = q[3:]  # from the head down
        with laid(k):
            for j, (u, v) in enumerate(zip(edge, edge[1:])):
                # The leading edge: glazed storeys behind lips, ochre up its two sides.
                if k.near:
                    d = math.dist(u, v)
                    for g in range(max(1, int(d / 21))):
                        f = (g + .5) / max(1, int(d / 21))
                        x, z = lerp(u[0], v[0], f), lerp(u[1], v[1], f)
                        k.box(x - 1.9, x + 5, y0 + 1.1, y1 - 1.1, z - 5, z + 4, BANDS, DECK)
                    for y in (y0 + .2, y1 - .2):
                        k.bar((u[0], y, u[1]), (v[0], y, v[1]), .9, 1.6, SHELL)
                        less(k, 0, 1)
            # Battens across the blade, a walk on each; between them its storeys.
            for face, y in ((-1, y0), (1, y1)):
                low = 76
                other = [l for l in leaves if (l[0] > y1 if face > 0 else l[1] < y0)]
                next_ = [leaf(l[2], l[3], m) for l in other if l[2] < t]
                before = lambda h: min([mast_] + [across(o, h)[0] - 2.5 for o in next_ if across(o, h)])
                z = low
                flat(k, q, y, face, z, t - 5, r, None, before, rows=(19,), step=17, mix=(OFFICES, HULLS, YARD)[i], ledge=0, coarse=2)
                b = z
                while b < t - 12 and k.near:
                    e = across(q, b + .1)
                    if before(b) - e[0] < 3:
                        b += 19
                        continue
                    k.box(e[0] - 2.4, before(b) + 1, min(y, y + face * 2.4), max(y, y + face * 2.4), b - .9, b + .5, SHELL if round((b - z) / 19) % 3 == 0 else TRIM, DECK)
                    b += 19
            # Its slot of light, against the mast.
            line(k, (mast_ - 3, y1 + 1.4, 76), (mast_ - 3, y1 + 1.4, min(t, 440) - 4), .8, ENGINE if i else LAMP) if i < 2 else None
            e = across(q, t - .5)
            k.box(e[0] + .5, mast_ + 1, y0 + 1, y1 - 1, t - .2, t + 5, BANDS, ROOF)
            k.box(e[0] - .5, mast_ + 1, y0 - .4, y1 + .4, t + 4.9, t + 6, PLATES, ROOF)
    with laid(k):
        if not k.far:
            # The mast: guides, the lifts, landings that stand out behind.
            for y in (-8, -3, 3, 9) if k.near else ():
                line(k, (47.6, y, 72), (46.6, y * .96, 420), 1.0, TRIM)
                line(k, (46.6, y * .96, 420), (42.7, y * .60, 656), 1.0, TRIM)
            for y in (-5.5, 6):
                line(k, (47.4, y, 72), (46.3, y * .96, 420), .9, ENGINE)
            for j, z in enumerate(range(112, 650, k.by(62, 124, 1))):
                f = way(((60, 1), (420, .92), (660, .55)), z)
                x = way(((60, 47), (420, 46), (660, 42)), z)
                k.box(x - 7, min(x + 2.8, 49.6), -13 * f, 14 * f, z, z + 8, BANDS if j % 3 else MACHINE, DECK)
                k.box(x - 7.4, min(x + 3.2, 49.9), -13.6 * f, 14.6 * f, z - 1.2, z + .2, SHELL if j % 3 == 0 else TRIM, DECK)
            skin(k, (32, -12, 72), (46.8, -12, 72), (45.6, -11, 419), (32, -11, 419), r, rows=(25, 33), step=14, mix=PLANT, ledge=0)
            skin(k, (46.8, 13, 72), (32, 13, 72), (32, 12, 419), (45.6, 12, 419), r, rows=(25, 33), step=14, mix=PLANT, ledge=0)
            for y0, y1, x0, x1 in ((-31, -22, -44, 20), (23, 31, -44, 20)):
                freight(k, (x0, x1, y0, y1), 68, r, 3)
            # Pads on the lower leaves' heads.
            for z, y in ((210, -20), (150, 21), (300, -20)):
                with k.at(4 if z < 300 else 10, y, 0, -PI / 2 if y < 0 else PI / 2):
                    perch(k, -1, 11.5, 22, z, r, "shed" if z == 300 else "ship", 16)
    with crown(k):
        k.box(31, 40.6, -4.6, 6.6, 659, 664, BANDS, ROOF)
        k.box(30.4, 41.2, -5.2, 7.2, 663.9, 665.4, SHELL, DECK)
        pylon(k, 35.5, 1, 665.3, 699, 7, 1.0, 6, TRIM)


def tour7(k, p, s):
    """The gate of the locks: two raking piers and what they carry, cut through from side to side; hulls pass under it on a
    gantry; over the opening the house of the lock-keepers steps back, plate before plate, to the arm of a crane."""
    r = random.Random(s * 5 + 11)
    plots(k, [rect(*sorted((g * 22, g * 54)), -46, 46) for g in (-1, 1)], 66, 480, 6)
    # A deck between the feet, lower: the lock.
    if not k.far:
        with laid(k):
            k.box(-22.4, 22.4, -40, 40, 48, 56, PLATES, DECK)
    # Plates across the street, each a gate; from front to back: y to y, head, half width at the foot and at the head.
    gates = ((-44, -31, 196, 53, 45, PLATES), (-28, -13, 312, 52, 34, STONE), (-10, 10, 424, 51, 17, PLATES), (13, 27, 356, 52, 29, STONE), (30, 43, 238, 53, 42, PLATES))

    def gate(t, a, b):
        """Its outline: out by the raking sides, a step, back by the opening with its hood of raking plates."""
        out = [(24, 30), (a, 30), (a, 74), (lerp(a, b, .42), lerp(74, t, .42)), (lerp(a, b, .42) - (a - b) * .16, lerp(74, t, .42)), (b + 3, t - 9), (b, t)]
        in_ = [(24, 128), (13, 168)]
        return out + [(-x, z) for x, z in out[::-1]] + [(-x, z) for x, z in in_] + in_[::-1]
    if k.far:
        with laid(k):
            for y0, y1, t, a, b, m in ((-44, -29, *gates[0][2:]), (-29, 12, *gates[2][2:]), (12, 43, 330, 52, 31, STONE)):
                for g in (-1, 1):
                    q = [(24, 60), (a, 60), (lerp(a, b, .25), 151), (22, 151)]
                    tole(k, q if g > 0 else [(-x, z) for x, z in q[::-1]], y0, y1, m)
                w = lerp(a, b, .25)
                tole(k, [(-w, 150), (w, 150), (b, t), (-b, t)], y0, y1, m)
            k.mast(-6, 0, 424, 2.6, 54)
        return
    for i, (y0, y1, t, a, b, m) in enumerate(gates):
        q = gate(t, a, b)
        tole(k, q, y0, y1, m)
        with laid(k):
            k.box(-b + 1.5, b - 1.5, y0 + 1, y1 - 1, t - .3, t + 5, BANDS, ROOF)
            k.box(-b + .3, b - .3, y0 - .3, y1 + .3, t + 4.9, t + 6, PLATES, ROOF)
            if i != 2:
                sheds(k, (-b + 4, b - 6, y0 + 3, y1 - 3), t + 6, r, 3, (3, 6))
            # The raking ends: storeys that stand out, ochre along their corners.
            for g in (-1, 1):
                ends = [q[2], q[3]], [q[4], q[5]]
                for (u, v) in ends:
                    if k.near:
                        n = max(1, int((v[1] - u[1]) / 34))
                        for j in range(n):
                            f = (j + (.3, .5, .4, .6, .35)[i]) / n
                            x, z = g * lerp(u[0], v[0], f), lerp(u[1], v[1], f)
                            k.box(x - 2.2, x + 2.2, y0 + 1.2, y1 - 1.2, z, z + 10, BANDS if (i + j) % 3 else MACHINE, DECK)
                        for y in (y0 + .3, y1 - .3):
                            k.bar((g * (u[0] + .2), y, u[1]), (g * (v[0] + .2), y, v[1]), 1.0, 1.0, SHELL if i % 2 else TRIM)
                x = q[3][0]
                k.box(min(g * x, g * (x - 6)) - .3, max(g * x, g * (x - 6)) + .3, y0 - .3, y1 + .3, q[3][1] - 1.6, q[3][1] + .15, SHELL, DECK)
                # The jambs, lit from above.
                if k.near:
                    for y in (lerp(y0, y1, .25), lerp(y0, y1, .75)):
                        line(k, (g * 23.8, y, 66), (g * 23.8, y, 127), 1.2, TRIM)
                    line(k, (g * 23.8, (y0 + y1) / 2, 70), (g * 23.8, (y0 + y1) / 2, 124), .8, ENGINE if i % 2 else LAMP)
            if k.near:
                k.box(-12, 12, (y0 + y1) / 2 - .6, (y0 + y1) / 2 + .6, 167.2, 168.1, ENGINE)
    with laid(k):
        # The flats: on the first and the last whole, of the others what stands over their neighbours.
        for i, face, low in ((0, -1, 74), (1, -1, 206), (2, -1, 322), (4, 1, 74), (3, 1, 248), (2, 1, 366)):
            y0, y1, t, a, b, m = gates[i]
            q, y = gate(t, a, b), y0 if face < 0 else y1
            say = dict(rows=(13, 17), step=13, mix=(YARD, OFFICES, OFFICES, YARD, HULLS)[i])
            if low < 100:
                for g in (-1, 1):
                    side = [(24, 30)] + q[1:7] + [(13, t), (13, 168), (24, 128)]
                    side = side if g > 0 else [(-x, z) for x, z in side[::-1]]
                    flat(k, side, y, face, 72, 168, r, **say)
                flat(k, q, y, face, 184, t - 4, r, **say)
                with k.wall((-60, y), (60, y)) if face < 0 else k.wall((60, y), (-60, y)):
                    # The hood of the opening.
                    hazard(k, 26, 94, 170, 176, 1.4, 7)
                    for g in (-1, 1):
                        pts = [(60 + g * 24, 60), (60 + g * 26.5, 60), (60 + g * 26.5, 129), (60 + g * 14, 170), (60 + g * 11.5, 168), (60 + g * 24, 127)]
                        plank(k, pts if g > 0 else pts[::-1], 1.1, SHELL)
            else:
                flat(k, q, y, face, low, t - 3, r, **say)
        # In the opening: rails, the travelling gantry, a hull under it.
        for x in (-19, 19):
            k.box(x - 1, x + 1, -43, 43, 55.9, 58, TRIM)
        with k.at(0, 0, 0, PI / 2):
            gantry(k, 14, -19, 19, 58, 44, r, False)
        ship(k, 0, -6, 64, PI / 2, 2.0)
        for x in (-15, 15):
            for y in (-24, 12):
                k.bar((x, y, 58), (x * .6, y, 72), 1.4, 1.4, TRIM)
        # On the crown: the crane, its arm raised.
        berth(k, (-13, 7, -8, 8), 430, False)
    with crown(k):
        k.box(4, 13, -6, 6, k.by(430, 420, 420), 441, MACHINE, ROOF)
        if not k.near:
            k.bar((8, 0, 439), (-9, 0, 474), 3, 3, SHELL)
    with laid(k):
        if k.near:
            lattice(k, (8, 0, 440), (-9, 0, 474), 3.6, 3.6, 10, SHELL, .4)
            lattice(k, (10, 0, 440), (12.5, 0, 456), 3, 3, 4, SHELL, .4)
            line(k, (12.5, 0, 456), (-8.6, 0, 474), .4, TRIM)
            line(k, (-9, 0, 474), (-9, 0, 446), .3, TRIM)
            k.box(-12.5, -5.5, -2, 2, 441, 446, HULL)
        # Pads on the piers' shoulders.
        for g, y, z in ((1, -4, 262), (-1, 20, 214)):
            with k.at(0, y, 0, 0 if g > 0 else PI):
                perch(k, 34, 54, 21, z, r, "ship", 20)
        # The gap between two plates is a slot of light.
        for i, (u, v) in enumerate(zip(gates, gates[1:])):
            y, t = (u[1] + v[0]) / 2, min(u[2], v[2])
            for g in (-1, 1):
                line(k, (g * (u[3] - 6), y, 74), (g * (lerp(min(u[3], v[3]), min(u[4], v[4]), .9) - 5), y, t - 14), .8, (LAMP, ENGINE)[i % 2])


def tour8(k, p, s):
    """The retort: round drums that slide one into the other, each thinner than the last, in a ring of guides; pipes wind up
    round them, three stacks lean on them, and the last drum burns."""
    r = random.Random(s * 7 + 13)
    rooted(k, ring(0, 0, 64, k.by(24, 12, 7), PI / 24), 66, 520)
    n = k.by(16, 12, 7)
    drums = ((60, 158, 53, 51), (158, 246, 43, 41.5), (246, 322, 34, 32.5), (322, 388, 26, 25), (388, 440, 19, 18), (440, 486, 12.5, 11.5))
    turn = PI / n
    if k.far:
        with laid(k):
            for i, (z0, z1, a, b) in enumerate(((60, 158, 53, 51), (157, 246, 43, 41.5), (245, 322, 36, 34), (321, 440, 28, 20), (439, 518, 14, 7))):
                k.lathe([(a, z0), (b, z1)], n if i < 2 else 5, STONE if i % 2 else PLATES, top=DECK if i < 4 else LAMP, flags=(1,))
            for a, h in ((-.9, 326), (2.6, 236)):
                k.bar((57 * math.cos(a), 57 * math.sin(a), 60), (57 * math.cos(a), 57 * math.sin(a), h), 8, 8, STONE)
        return
    with k.heap("add"):
        for i, (z0, z1, a, b) in enumerate(drums):
            o = lambda q: ring(0, 0, q, n, turn)
            k.loft([(o(a), z0 - 2), (o(b), z1)], STONE if i % 2 else PLATES, DECK, TRIM)
    with laid(k):
        for i, (z0, z1, a, b) in enumerate(drums):
            o = lambda q: ring(0, 0, q, n, turn)
            z = max(z0, 68)
            lo, hi = o(lerp(a, b, (z - z0) / (z1 - z0))), o(b)
            for j in range(n):
                e = [(*lo[j], z), (*lo[(j + 1) % n], z), (*hi[(j + 1) % n], z1 - 4), (*hi[j], z1 - 4)]
                if i == 0:
                    # Halls all round, storeys over them.
                    with slope(k, *e) as (h, side):
                        w = side(4)
                        if j % 2 == 0:
                            mouth(k, sum(w) / 2, w[1] - w[0] - 6, 5, 22, 3)
                        clothe(k, side, 34, h, r, rows=(17, 21), step=26, mix=YARD)
                elif i in (1, 4):
                    # Louvres and windows, turn about, all the way round.
                    skin(k, *e, r, rows=(17,) if i == 1 else (16,), step=40, mix=(1, 0, 0, 0, 0) if j % 4 else (0, 0, 0, 0, 1), ledge=1.8, coarse=2)
                elif i in (2, 5):
                    skin(k, *e, r, rows=(24,) if i == 2 else (21,), step=40, mix=(.3, .5, .2, 0, 0), ledge=1.0, blind=(PIERS, PLATES, STONE), coarse=1.6)
                else:
                    skin(k, *e, r, rows=(15,), step=40, mix=(.5, .5, 0, 0, 0), ledge=1.0, coarse=2)
                # A guide on every other corner.
                if k.near and j % 2 == 0:
                    k.bar((lo[j][0] * 1.02, lo[j][1] * 1.02, z), (hi[j][0] * 1.02, hi[j][1] * 1.02, z1), 1.5, 1.8, TRIM)
                    less(k, 0, 1)
            # The gallery at its head: hoops, ochre, posts; lamps under it.
            q = b + (3.4 if i < 4 else 2)
            m = k.by(24, 12, 7)
            k.hoop([(b - .4, z1 - 3.6), (q, z1 - 1.6), (q, z1 + .15), (b - .4, z1 + .15)], m, [TRIM, SHELL if i % 2 == 0 else TRIM, DECK, TRIM])
            if k.near:
                k.hoop([(q - .5, z1 + .1), (q - .1, z1 + .1), (q - .1, z1 + 1.5), (q - .5, z1 + 1.5)], m, TRIM)
                for j in range(8):
                    c, d = math.cos(TAU * j / 8 + .2), math.sin(TAU * j / 8 + .2)
                    if i < 5:
                        k.box(c * (q - .9) - .5, c * (q - .9) + .5, d * (q - .9) - .5, d * (q - .9) + .5, z1, z1 + 3, ENGINE if j % 2 else TRIM)
        # On the ledges between two drums: tanks, houses, ships.
        for i, (a, z) in enumerate(((47, 158), (38, 246), (29.6, 322))):
            m = (9, 7, 5)[i]
            for j in range(k.by(m, 4, 0)):
                with k.at(turn=TAU * (j + .3 * i) / k.by(m, 4, 1)):
                    if j % 3 == 0:
                        k.lathe([(3.1, z - .1), (3.1, z + 8), (2.2, z + 9.8), (0, z + 10.4)], k.by(8, 5, 4), [STONE, TRIM, TRIM], (a, 0))
                    else:
                        stand(k, a - 3.4, a + 3, -5, 5, z, z + (5, 8, 6)[j % 3], (MACHINE, BANDS, STONE)[(i + j) % 3], ROOF)
        # The mains that wind up: from the crust round to the third drum.
        for a0, sp, q, mat in ((.4, 1.0, 2.0, SHELL), (3.4, 1.0, 1.7, STONE), (2.0, -1.0, 1.5, TRIM)) if k.near else ():
            path, a = [], a0
            for i, (z0, z1, u, v) in enumerate(drums[:4]):
                z0 = max(z0, 64)
                for j in range(6):
                    f = j / 5
                    path.append(((lerp(u, v, f) + 3.4 + q) * math.cos(a), (lerp(u, v, f) + 3.4 + q) * math.sin(a), lerp(z0 + (4 if i else 0), z1 + (5 if i < 3 else -8), f)))
                    a += sp * .17
            k.pipe(path, q, 6, mat)
        # The stacks, lower and lower, tied to the drums.
        for a, h, q, d in ((-.9, 326, 5.2, 57), (-1.45, 278, 4.4, 58), (2.6, 236, 4.8, 57)):
            c, e = math.cos(a), math.sin(a)
            stack(k, d * c, d * e, 66, q, h - 66, 3)
            for z in (150, 238, 314):
                if z < h - 8 and k.near:
                    b = way(((158, 51), (246, 41), (322, 32)), z)
                    k.bar((b * c, b * e, z), (d * c, d * e, z), 1.6, 1.6, TRIM)
        # The outer guides: six masts of lattice, a hoop from one to the next.
        for j in range(6):
            a = TAU * (j + .5) / 6
            c, e = math.cos(a), math.sin(a)
            if k.near:
                lattice(k, (60 * c, 60 * e, 66), (47 * c, 47 * e, 238), 3.6, 3.6, 11, TRIM, .55, False)
                k.box(47 * c - 2.6, 47 * c + 2.6, 47 * e - 2.6, 47 * e + 2.6, 237, 240, SHELL, DECK)
            else:
                k.bar((60 * c, 60 * e, 66), (47 * c, 47 * e, 238), 2.6, 2.6, TRIM)
        for i, (a, z) in enumerate(((.95, 200), (3.9, 284))):
            with k.at(turn=a):
                perch(k, 40 - 9 * i, 64 - 12 * i, 24, z, r, "ship", 22)
    with crown(k):
        k.lathe([(9, 485), (8, 494), (6, 500), (6, 512), (7.4, 513), (7.4, 518), (5.2, 518), (4.8, 515)] if k.near else [(9, 485), (6, 500), (7, 518)], k.by(12, 7, 5), [STONE, SHELL, PLATES, TRIM, TRIM, TRIM, TRIM], top=LAMP)


def tour9(k, p, s):
    """The stacked decks: hulls laid one across another like timber, each shorter than that under it and turned a little
    further, prows out over the streets; their backs are landing decks, their sides hangars."""
    r = random.Random(s * 3 + 17)
    rooted(k, facet(rect(-84, 84, -84, 84), 34)[0] if not k.far else ring(0, 0, 86, 8, PI / 8), 56, 360)
    # From z to z, half length, half width, which way.
    hulls = ((55, 104, 82, 51, .28), (104, 150, 73, 46, 1.12), (150, 194, 63, 40, 1.96), (194, 236, 53, 34, 2.80), (236, 274, 43, 28, 3.64), (274, 308, 33, 21, 4.48))

    def plan(l, w, f=1.0):
        """Seen from above: a prow, long sides, a stern cut square."""
        return [(-l * f, -w * .62), (-l * .86 * f, -w), (l * .42 * f, -w), (l * .84 * f, -w * .42), (l * f, 0), (l * .84 * f, w * .42), (l * .42 * f, w), (-l * .86 * f, w), (-l * f, w * .62)]
    for i, (z0, z1, l, w, a) in enumerate(hulls):
        mat = (PLATES, STONE)[i % 2]
        with k.at(turn=a):
            low = [(x - l * .05, y) for x, y in plan(l * .93, w * .95)]
            o = plan(l, w)
            if k.far:
                with laid(k):
                    pick = (0, 2, 4, 6, 8)
                    k.loft([([low[j] for j in pick], z0 - .5), ([o[j] for j in pick], z1 - 1)], mat, DECK, TRIM)
                continue
            with k.heap("add"):
                mid = [(lerp(x, u, .78), lerp(y, v, .78)) for (x, y), (u, v) in zip(low, o)]
                k.loft([(low, z0 - 2), (mid, z0 + (z1 - z0) * .55), (o, z1 - 7), (o, z1)], [mat, mat, STONE if i % 2 else PLATES], DECK, TRIM)
            with laid(k):
                rim(k, o, z1, 1.8)
                zm = z0 + (z1 - z0) * .55
                m = len(o)
                for j in range(m):
                    g = (j + 1) % m
                    say = dict(step=17, ledge=1.0, coarse=1.4)
                    long = j in (1, 6)
                    if long:
                        # The long sides: hangars open on the light, storeys over them.
                        with slope(k, (*low[j], z0), (*low[g], z0), (*mid[g], zm), (*mid[j], zm)) as (h, side):
                            u, v = side(h / 2)
                            q = max(2, round((v - u) / 24))
                            for c in range(q):
                                x = lerp(u, v, (c + .5) / q)
                                if (c + i) % 4 != 3:
                                    mouth(k, x, (v - u) / q - 7, h * .22, h * .56, 3.2)
                                else:
                                    panel(k, x - 7, x + 7, 2, h - 3, 2, BANDS, ROOF)
                        skin(k, (*mid[j], zm), (*mid[g], zm), (*o[g], z1 - 7), (*o[j], z1 - 7), r, rows=(13,), mix=OFFICES, **say)
                    else:
                        skin(k, (*low[j], z0), (*low[g], z0), (*mid[g], zm), (*mid[j], zm), r, rows=(12, 24), mix=YARD, **say)
                        skin(k, (*mid[j], zm), (*mid[g], zm), (*o[g], z1 - 7), (*o[j], z1 - 7), r, rows=(13,), mix=HULLS, **say)
                    with k.wall(o[j], o[g]):
                        e = math.dist(o[j], o[g])
                        if j in (2, 3, 4, 5):
                            hazard(k, .8, e - .8, z1 - 6.2, z1 - 2.4, .5, 5)
                        elif k.near:
                            for c in range(max(1, int(e / 9))):
                                x = e * (c + .5) / max(1, int(e / 9))
                                panel(k, x - 3.4, x + 3.4, z1 - 6, z1 - 2.6, .6, BANDS if c % 3 else MACHINE)
                # On the prow: a berth, lamps to its tip; on the stern: plant.
                if i < 5:
                    e = min(26, w * 1.05)
                    berth(k, (l * .48, l * .48 + e, -e * .42, e * .42), z1, True, 0)
                    sheds(k, (-l * .96, -l * .70, -w * .6, w * .6), z1, r, 3)
                    if k.near:
                        for f in (.42, .3):
                            for y in (-1, 1):
                                stand(k, l * f - .5, l * f + .5, y * w * .93 - .5, y * w * .93 + .5, z1, z1 + 2.4, ENGINE)
                        freight(k, (-l * .3, l * .3, w * .78, w * .78 + 3.2), z1, r, 2)
                        flood(k, l * .80, w * .30, z1, 8)
                if k.near:
                    # Raking ribs up its sides, from the deck below to the lip.
                    for g in (-1, 1):
                        for f in (-.84, -.42, 0, .40):
                            k.bar((l * (f * .93 - .05), g * (w * .95 + 1.4), z0 + .1), (l * f, g * (w + .9), z1 - 2.4), 2.0, 2.6, TRIM)
                    k.box(l * .88, l * .92, -3, 3, z1 - 7.6, z1 - 6.9, ENGINE)
    # The bridge on the last deck, its mast.
    with crown(k):
        with k.at(turn=hulls[-1][4]):
            k.box(-22, 6, -9, 9, 307.5, 322, BANDS, ROOF)
            k.box(-20, 0, -7, 7, 321.5, 332, PLATES, ROOF)
            pylon(k, -10, 0, 331.5, 359, 7, 1.1, 5, SHELL)
    with laid(k):
        if k.near:
            with k.at(turn=hulls[-1][4]):
                k.box(-22.6, 6.6, -9.6, 9.6, 320.6, 322.2, PLATES, ROOF)
                k.box(-20.6, .6, -7.6, 7.6, 326, 330.6, BANDS, ROOF)
                berth(k, (9, 23, -7, 7), 308, True)
            for i in range(8):
                with k.at(turn=i * PI / 4 + PI / 8):
                    freight(k, (72, 84, -14, 14), 56, r, 2)
            rim(k, facet(rect(-84, 84, -84, 84), 34)[0], 56)


def tour10(k, p, s):
    """The ramp: a road for freight that winds three times and a half round a square hill of halls, from the crust to the
    deck where the great crane stands; convoys climb it, every wall over it opens on the light."""
    r = random.Random(s * 11 + 19)
    rooted(k, rect(-99, 99, -99, 99), 44, 320, PLATES)
    turns, road = 14, 20.0
    # Half its side at each quarter of a turn, and how high the road is there.
    half = [95.0 - 4.9 * j for j in range(turns + 5)]
    rise = [44.0]
    for j in range(turns):
        rise.append(rise[-1] + 9 + half[j] * .092)
    grow = (276 - 44) / (rise[-1] - 44)
    rise = [44 + (z - 44) * grow for z in rise]
    if k.far:
        with laid(k):
            for j in (0, 3, 6, 10):
                h = half[j] - 5
                k.box(-h, h, -h, h, 42, rise[j + 2], STONE if j % 2 else PLATES, DECK)
            h = half[turns] - 1
            k.box(-h, h, -h, h, 200, 276, PLATES, DECK)
            k.mast(6, 6, 276, 4, 43)
        return
    for j in range(turns):
        # One side of the hill: the wall outside, the road on its head going up to the next corner.
        h, z0, z1 = half[j], rise[j], rise[j + 1]
        mat = (PLATES, STONE)[(j // 2) % 2]
        with k.at(turn=j * PI / 2):
            # (Along x from -h to h, the outside at -y; level at the corners, where convoys turn.)
            a, b = -h, h - 5
            prof = [(a, 40), (b + 5, 40), (b + 5, z1), (b - road, z1), (a + road - 5, z0), (a, z0)]
            with k.heap("add"):
                tole(k, prof, -h, -h + road + 6.5, mat)
            with laid(k):
                # Its wall over the road below: halls at the foot, storeys over them.
                top = lambda x: way(((a, z0), (a + road - 5, z0), (b - road, z1), (b + 5, z1)), x)
                under = lambda x: (way(((-half[j - 4], rise[j - 4]), (-half[j - 4] + road - 5, rise[j - 4]), (half[j - 4] - 5 - road, rise[j - 3]), (half[j - 4], rise[j - 3])), x) if j >= 4 else 44.0)
                n = max(2, round((b - a) / 22))
                with k.wall((a, -h), (b + 5, -h)):
                    for q in range(n if k.near else max(1, n // 2)):
                        w = (b + 5 - a) / (n if k.near else max(1, n // 2))
                        x0, x1 = w * q + .8, w * (q + 1) - .8
                        lo = max(under(a + x0), under(a + x1)) + .8
                        hi = [top(a + x) - 2.4 for x in (x0, x1)]
                        z, c = lo, 0
                        while z < min(hi) - 5:
                            t = min(13 if c else 17, min(hi) - z)
                            t = t if min(hi) - z - t > 5 else min(hi) - z
                            last = z + t > min(hi) - 1
                            pts = [(x0, z), (x1, z), (x1, hi[1] if last else z + t - 1.4), (x0, hi[0] if last else z + t - 1.4)]
                            what = r.random()
                            if c == 0 and (q + j) % 2 and t > 12:
                                mouth(k, (x0 + x1) / 2, min(x1 - x0 - 5, 15), z + .6, min(t - 5, 10), 2.2)
                            elif what < .55:
                                plank(k, pts, r.uniform(1, 2.2), BANDS, ROOF)
                            elif what < .9 or not k.near:
                                plank(k, pts, r.uniform(.8, 1.8), r.choice((PLATES, PIERS, STONE)), ROOF)
                            else:
                                bare(k, pts, mat)
                                for g in range(4):
                                    x = lerp(x0, x1, (g + .5) / 4)
                                    panel(k, x - .5, x + .5, z, z + t - 1.6, 1.8, TRIM)
                            z, c = z + t, c + 1
                # The end of it, round the corner; raking buttresses against the wall, stripes at the corner.
                e = max(rise[max(0, j - 3)], 45) + 1
                skin(k, (b + 5, -h, e), (b + 5, -h + road + 5, e), (b + 5, -h + road + 5, z1 - 2), (b + 5, -h, z1 - 2), r, rows=(13, 17), step=22, mix=(.5, .25, .1, .1, 0))
                with k.wall((a, -h), (b + 5, -h)):
                    for q in range(1, n) if k.near else ():
                        x = (b + 5 - a) * q / n
                        lo, hi = under(a + x), top(a + x)
                        if q % 2 == j % 2 and hi - lo > 14:
                            k.bar((x, lo, 3.4), (x, hi - 1.6, .7), 1.8, 1.6, SHELL if (q + j) % 5 == 0 else TRIM)
                    hazard(k, b + 5 - a - road + 2, b + 5 - a - 1, z1 - 5.4, z1 - 1.4, 1.0, 5)
                # The parapet of the road, ochre; lamps along it; what climbs.
                pts = [(a, z0), (a + road - 5, z0), (b - road, z1), (b + 4, z1)]
                for (x0, u), (x1, v) in zip(pts, pts[1:]):
                    k.bar((x0, -h + .5, u + .4), (x1, -h + .5, v + .4), 1.5, 2.6, SHELL if j % 4 < 2 or j < 4 else TRIM)
                if k.near:
                    l, f = pts[2][0] - pts[1][0], math.atan2(z1 - z0, pts[2][0] - pts[1][0])
                    for q in range(max(1, int(l / 34))):
                        x = lerp(pts[1][0], pts[2][0], (q + .5) / max(1, int(l / 34)))
                        z = way(pts, x)
                        k.box(x - .3, x + .3, -h + 1.2, -h + 1.8, z, z + 7, TRIM)
                        k.box(x - .4, x + .4, -h + 1.2, -h + 4.2, z + 6.8, z + 7.4, ENGINE)
                    # A convoy: a tractor and its boxes, on the slope.
                    m = max(1, int(l / 40))
                    for q in range(m if j < turns - 3 else 0):
                        x = lerp(pts[1][0], pts[2][0], (q + r.uniform(.12, .3)) / m)
                        with k.at(x, -h + r.uniform(6, 13), way(pts, x) + .2), k.frame(Matrix.Rotation(-f, 4, "Y")):
                            paint = r.choice((HULL, SHELL, HULL, STONE))
                            for c in range(min(r.choice((2, 3, 3)), max(1, int(l / m / 15)))):
                                k.box(-6 + 13 * c, 6 + 13 * c, -2.2, 2.2, .4, 5.4, paint if c else TRIM, paint if c else SHELL)
    # The heart of the hill, and its head.
    h = half[turns] + 1
    with k.heap("body"):
        k.box(-h, h, -h, h, 40, 276, PLATES, DECK)
    with laid(k):
        o = rect(-h, h, -h, h)
        rim(k, o, 276, 2.0)
        for j in range(turns - 4, turns):
            with k.at(turn=j * PI / 2):
                z = rise[j + 1] + 1
                skin(k, (-h, -h, z), (h, -h, z), (h, -h, 274), (-h, -h, 274), r, rows=(13, 17), step=11, mix=OFFICES)
        if k.near:
            berth(k, (-h + 2, 2, -h + 2, 2), 276, True, .7)
            sheds(k, (-h + 2, 0, h - 9, h - 1), 276, r, 3)
            stand(k, h - 9, h - 1, -h + 2, -h + 14, 276, 285, BANDS, ROOF)
        # Stacks that come up through the road at the corners; gantries astride it.
        for j, q, u in ((1, 3.4, 62), (2, 2.8, 50), (6, 2.6, 44)):
            with k.at(turn=j * PI / 2):
                stack(k, half[j] - 8, -half[j] + 14, rise[j + 1] - 2, q, u, 3)
                if j == 2:
                    stack(k, half[j] - 8, -half[j] + 21, rise[j + 1] - 2, 2.1, 38, 2)
        for j in (0, 5, 8) if k.near else ():
            with k.at(turn=j * PI / 2):
                h, z = half[j], (rise[j] + rise[j + 1]) / 2
                for y in (-h + 2.6, -h + 18.5):
                    for d in (-6, 6):
                        k.bar((d, y, z - 2), (d * .4, y, z + 15), 1.1, 1.1, SHELL)
                for d in (-2.2, 2.2):
                    lattice(k, (d, -h - 2, z + 16), (d, -h + 20, z + 16), 1.4, 2.4, 6, SHELL, .26)
                k.box(-4, 4, -h + 7, -h + 13, z + 17, z + 20, MACHINE, TRIM)
    with crown(k):
        if k.near:
            pylon(k, 6, 6, 276, 308, 6, 4.6, 7, SHELL)
            with k.at(6, 6, 0, 2.5):
                k.box(-3, 3, -3, 3, 307.8, 311, MACHINE, TRIM)
                lattice(k, (-10, 0, 312), (24, 0, 312), 2.2, 2.4, 10, SHELL, .3)
                k.box(-11, -6, -2.2, 2.2, 307.5, 311, MACHINE)
                line(k, (0, 0, 311), (0, 0, 319), .8, SHELL)
                for x in (20, -9):
                    line(k, (0, 0, 318.6), (x, 0, 313), .3, TRIM)
                line(k, (17, 0, 311), (17, 0, 296), .3, TRIM)
                k.box(13, 21, -1.6, 1.6, 291, 296, HULL)
        else:
            pylon(k, 6, 6, 275, 318, 7, 3, 6, SHELL)


# ---- Wider than a block ----

def terraces(z0, top, reach, inner, n, back=.35, bend=1.0):
    """The stem of a great plate, from the foot up: raking tiers, a deck where each ends. (x, z), without its foot."""
    x = lambda f: lerp(inner, reach, (1 - f) ** bend)
    out = []
    for j in range(n):
        a, b = x(j / n), x((j + 1) / n)
        out += [(a, lerp(z0, top, j / n)), (lerp(a, b, back), lerp(z0, top, (j + 1) / n))]
    return out


def tiers(k, stem, y0, y1, r, z=0, mats=(BANDS, BANDS, MACHINE), every=26):
    """What is on such a stem: the lip of each deck, storeys that stand out of the rake between two."""
    for j, (a, b) in enumerate(zip(stem[::2], stem[1::2])):
        m = (y0 + y1) / 2
        k.bar((b[0] - .3, m, b[1] - .8), (b[0] + .6, m, b[1] - .8), y1 - y0 + .8, 1.9, SHELL if (j + z) % 3 else TRIM)
        for i in range(max(1, int((b[1] - a[1]) / every)) if k.near else 0):
            f = (i + .4) / max(1, int((b[1] - a[1]) / every))
            x, h = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
            k.box(x - 3.5, x + 2.4, y0 + 1, y1 - 1, h, h + 10, mats[(i + j) % len(mats)], DECK)


def onto(k, j, p, z, r):
    """Something on a deck, in turn: a ship on its berth, freight, plant, tanks."""
    x0, x1, y0, y1 = p
    w = min(x1 - x0, y1 - y0)
    if w < 7 or k.far:
        return
    if j % 4 == 0 and w > 13:
        c, d = (x0 + x1) / 2, (y0 + y1) / 2
        berth(k, (c - w / 2, c + w / 2, d - w / 2, d + w / 2), z, True, r.uniform(-.2, .2))
    elif j % 4 == 1:
        freight(k, p, z, r, 3, .7)
    elif j % 4 == 2:
        sheds(k, p, z, r, 3, (4, 10))
    else:
        for i in range(k.by(2, 1, 0)):
            q = min(w * .34, 5.4)
            c = (lerp(x0, x1, (i + .5) / 2), (y0 + y1) / 2) if x1 - x0 > y1 - y0 else ((x0 + x1) / 2, lerp(y0, y1, (i + .5) / 2))
            k.lathe([(q, z - .1), (q, z + q * 1.5), (0, z + q * 2)], k.by(9, 5, 4), [STONE, TRIM], c)


def large1(k, p, s):
    """The crossroads: four yards, one to a block, whose plates turn round like the arms of a wheel; two streets cross
    under them, open to a hundred and seventy metres; over the crossing the four lean together into one tower."""
    r = random.Random(s * 3 + 23)
    core = ((168, 33), (330, 26), (330.1, 22), (470, 16), (470.1, 13), (566, 9))
    # Of each arm, from the crossing outward: from y to y, how high, how far out.
    tops = (512, 420, 340, 268)
    rows_ = ((13.5, 41, 1.0, 123, 7), (45, 72, .66, 124, 5), (76, 101, .46, 124, 3), (105, 123.5, .33, 121, 2))
    quarter = facet(rect(12.5, 128, 12.5, 128), 9)[0]
    plots(k, [[(x * math.cos(i * PI / 2) - y * math.sin(i * PI / 2), x * math.sin(i * PI / 2) + y * math.cos(i * PI / 2)) for x, y in rect(12.5, 128, 12.5, 128)] for i in range(4)], 66, 620, 9)
    with laid(k) if k.far else k.heap("body"):
        for (z0, a), (z1, b) in zip(core[::2], core[1::2]):
            k.loft([(square(0, 0, 2 * a), z0 - 1), (square(0, 0, 2 * b), z1)], PLATES if z0 < 400 else STONE, DECK, TRIM)
    for i, top in enumerate(tops):
        with k.at(turn=i * PI / 2):
            made = []
            for j, (y0, y1, f, reach, n) in enumerate(rows_):
                t = max(top * f, 104 + 6 * i)
                stem = terraces(74, t, reach, 15 if j == 0 else 34 + 8 * j, n, .3, 1.15)
                foot = [(13.5, 30), (reach, 30)]
                # The one along the street leans over it, once ships have room to pass, and meets the next arm.
                back = [(13.5, t)] if j else [(-6, t), (-6, 214), (13.5, 168)]
                made.append((foot + stem + back, stem, t, y0, y1))
            for j, (q, stem, t, y0, y1) in enumerate(made):
                m = (STONE, PLATES)[(i + j) % 2]
                if k.far:
                    if j < 2:
                        with laid(k):
                            q = [(13, 62), (stem[0][0], 62)] + ([] if j else [(lerp(stem[0][0], stem[-1][0], .55), lerp(74, t, .55))]) + [(stem[-1][0], t), (13 if j else -4, t)]
                            tole(k, q, y0, y1 if j < 1 else 104, m)
                    continue
                tole(k, q, y0, y1, m)
                with laid(k):
                    tiers(k, stem, y0, y1, r, i + j)
                    for u, (a, b) in enumerate(zip(stem[1::2], stem[2::2])):
                        onto(k, u + i + j, (b[0] + 2, a[0] - 1.5, y0 + 1.5, y1 - 1.5), a[1], r)
                    if j:
                        onto(k, i + j, (15, stem[-1][0] - 2, y0 + 2, y1 - 2), t, r)
                    else:
                        k.box(0, stem[-1][0] - 1, y0 + 2, y1 - 2, t - .4, t + 6, BANDS, ROOF)
                        k.box(-1, stem[-1][0] + .4, y0 + .8, y1 - .8, t + 5.9, t + 7.2, PLATES, ROOF)
                    # Its flat, where the next one out does not hide it.
                    say = dict(rows=(21, 29, 37), step=21, mix=((.40, .12, .10, .05, .02), OFFICES, (.34, .14, .12, .08, .02))[(i + j) % 3], blind=(PIERS, PLATES) if m == STONE else (PIERS, STONE))
                    if j < 3:
                        nq = made[j + 1][0]
                        flat(k, q, y1, 1, 96 if j else 110, t - 3, r, lambda z: (across(nq, z) or (0, 13))[1] + 1.5, **say)
                    else:
                        flat(k, q, y1, 1, 70, t - 3, r, **say)
                    # Down each slot between two plates, light.
                    if j and k.near:
                        for x in (14.5, stem[0][0] - 7):
                            line(k, (x, y0 - 2, 70), (x, y0 - 2, stem[1][1] - 5 if x > 20 else min(made[j - 1][2], t, 150) - 6), .9, LAMP if j % 2 else ENGINE)
            if k.far:
                continue
            with laid(k):
                # The wall on the street: halls at its foot, the raking hood over it.
                q, stem, t, y0, y1 = made[0]
                flat(k, [(13, 60), (120, 60), (112, 168), (13, 168)], y0, -1, 68, 150, r, rows=(21, 25), step=20, mix=(.35, .2, .1, .25, .02))
                flat(k, q, y0, -1, 232, t - 4, r, lambda z: max(way(core, z) + 1, 1), rows=(21, 29, 37), step=20, mix=(.42, .14, .12, .05, .02), blind=(PIERS, PLATES, STONE))
                if k.near:
                    out_ = across(q, 169)[1] - 3
                    for a, b in ((14, 40), (46, 72), (77, 100)):
                        if b > out_:
                            continue
                        with k.wall((13.5, b), (13.5, a)):
                            hazard(k, 1, b - a - 1, 160, 166, 1.0, 7)
                            for u in (.3, .7):
                                panel(k, lerp(1, b - a - 1, u) - 4, lerp(1, b - a - 1, u) + 4, 74, 150, 1.6, BANDS, ROOF)
                    for u in (u for u in (22, 40, 58, 76, 94) if u < out_):
                        k.bar((u, 13.8, 138), (u, -1, 169), 2.4, 2.4, SHELL if u == 58 else TRIM)
                # Over the street, a gantry; walks from yard to yard.
                k.box(70 + 8 * i, 78 + 8 * i, -13.8, 13.8, 118 + 9 * i, 126 + 9 * i, (BANDS, PLATES)[i % 2], DECK)
                k.box(69.5 + 8 * i, 78.5 + 8 * i, -13.7, 13.7, 116.6 + 9 * i, 118.2 + 9 * i, SHELL, DECK)
                if k.near:
                    lattice(k, (40, -13, 154), (40, 13, 154), 4, 6, 6, SHELL, .5)
                    k.box(39.6, 40.4, -9, 9, 150, 150.6, ENGINE)
                rim(k, quarter, 66 + .15 * i, 1.8)
                # The flank of the tower over the arms.
                for u, ((z0, a), (z1, b)) in enumerate(zip(core[::2], core[1::2])):
                    # (Beside the arm that leans on it, then right across.)
                    arm = tops[(i - 1) % 4] + 9
                    for lo, hi, wide in ((max(z0, 232), min(z1, arm), False), (max(z0, arm), z1, True)):
                        if hi - lo > 14:
                            u0, u1 = [lerp(a, b, (z - z0) / (z1 - z0)) for z in (lo, hi - 3)]
                            e0, e1 = (u0, u1) if wide else (min(u0, 12.5), min(u1, 12.5))
                            skin(k, (-u0, -u0, lo), (e0, -u0, lo), (e1, -u1, hi - 3), (-u1, -u1, hi - 3), r, rows=(17, 25), step=13, mix=OFFICES)
                    w = b + 2.6
                    with k.wall((-w, -w), (w, -w)):
                        hazard(k, .4, 2 * w - .4, z1 - 5, z1 - .6, .4, 5)
    with laid(k):
        if not k.far:
            for u, (z, w) in enumerate(((330, 28.4), (470, 18.4), (566, 11.4))):
                k.prism(square(0, 0, 2 * w), z - 6, z + .1, TRIM, DECK, TRIM)
        for x, y, h in ((-5, 4, 26), (-5, -4, 19)):
            stack(k, x, y, 566, 2.0, h, 2)
    with crown(k):
        pylon(k, 2, 0, 565.5, 619, 9, 1.4, 7, SHELL)


def large2(k, p, s):
    """The great slip: two ranges of plates climb like stairs on either side of a slipway where a hull as long as two
    blocks is building, and close behind it in a head house; a street goes through the ranges, another under the head."""
    r = random.Random(s * 7 + 29)
    o4 = [rect(*sorted((g * 60, g * 148)), *sorted((h * 12, h * 148))) for g in (-1, 1) for h in (-1, 1)]
    rooted(k, rect(-60.5, 60.5, -146, 146), 44, 460)
    for i, o in enumerate(o4):
        rooted(k, o if k.far else facet(o, 8)[0], 62, 460, apart=k.far)
    # Ranges, seen along y (south to north): what each plate is, from the slipway outward.
    ranges = ((62, 88, 1.0, STONE), (92, 116, .74, PLATES), (120, 143.5, .47, STONE))

    def stair(f, g):
        """Up to the north in six steps, a gate through its foot for the street."""
        top = lambda y: 84 + (366 - 84) * f * (max(0, y + 146) / 246) ** 1.25
        ys = [-146, -104, -62, -14, 34, 78, 146] if g else [-146, -112, -56, -20, 26, 84, 146]
        out = [(-146, 30), (-13, 30), (-13, 99), (-7, 113), (7, 113), (13, 99), (13, 30), (146, 30), (146, lerp(74, top(100), .86)), (134, top(100))]
        for a, b in list(zip(ys, ys[1:]))[::-1][1:]:
            z = top(b)
            out += [(b + (6 if out[-1][0] > b + 12 else 2), out[-1][1]), (b - 2, z)]
        return out + [(-143, out[-1][1]), (-146, out[-1][1] - 8)]
    if k.far:
        with laid(k):
            for g in (-1, 1):
                for x0, x1, f in ((62, 104, .92), (104, 143, .55)):
                    q = stair(f, g > 0)
                    t = q[9][1]
                    q = [(-146, 58), (143, 58), (140, t), (70, t), (20, t * .72), (-60, t * .42), (-146, 104)]
                    with k.at(turn=-PI / 2 if g < 0 else PI / 2):
                        tole(k, q if g > 0 else [(-y, z) for y, z in q[::-1]], -x1, -x0, STONE if x0 < 100 else PLATES)
            tole(k, [(-126, 110), (126, 110), (84, 300), (34, 424), (-34, 424), (-84, 300)], 96, 140, PLATES)
            k.mast(0, 118, 424, 3, 35)
            tole(k, [(-120, 60), (40, 60), (62, 96), (-126, 92)], -28, 28, STONE)
        return
    for g in (-1, 1):
        # (In a frame where x runs north and the street side is -y.)
        with k.at(turn=PI / 2):
            side = -g
            for j, (a, b, f, m) in enumerate(ranges):
                q = stair(f, g > 0)
                y0, y1 = sorted((side * a, side * b))
                tole(k, q, y0, y1, m)
                with laid(k):
                    # Decks: a lip to each, something on it.
                    top = q[9:-2]
                    for u, (c, d) in enumerate(zip(top[::2], top[1::2])):
                        x0, x1 = d[0], c[0]
                        k.bar((x0 + .4, (y0 + y1) / 2, d[1] - .8), (x0 - .5, (y0 + y1) / 2, d[1] - .8), b - a + .8, 1.9, SHELL if (u + j) % 3 else TRIM)
                        if x1 - x0 > 14:
                            onto(k, u + 2 * j + (g > 0), (x0 + 3, x1 - 6, y0 + 2, y1 - 2), d[1], r)
                    # Risers: storeys that stand out of them.
                    for c, d in zip(top[1::2], top[2::2]):
                        n = max(1, int((c[1] - d[1]) / 17))
                        for u in range(n if k.near else 0):
                            t = (u + .35) / n
                            x, z = lerp(d[0], c[0], t), lerp(d[1], c[1], t)
                            k.box(x - 2.6, x + 3, y0 + 1.2, y1 - 1.2, z, z + 9, BANDS if u % 3 != 2 else MACHINE, DECK)
                    # Outward: what the next plate leaves bare; toward the slip, the whole wall.
                    say = dict(rows=(17, 25, 33), step=21, mix=((.46, .18, .14, .08, .02), OFFICES, (.44, .20, .14, .14, .02))[(j + (g > 0)) % 3], blind=(PIERS, PLATES) if m == STONE else (PIERS, STONE))
                    out_ = y1 if side > 0 else y0
                    if j < 2:
                        low = stair(ranges[j + 1][2], g > 0)
                        # (By the steps of the plate below: over each its own strip.)
                        lt, qt = low[9:-2], q[9:-2]
                        for (c, d), (e, h) in zip(zip(lt[::2], lt[1::2]), zip(qt[::2], qt[1::2])):
                            if h[1] - d[1] > 9:
                                flat(k, [(h[0] + 1, d[1]), (e[0] - 3, d[1]), (e[0] - 3, h[1]), (h[0] + 1, h[1])], out_, side, d[1] + 1.5, h[1] - 2, r, **say)
                    else:
                        for lo, hi in ((-146, -14), (14, 146)):
                            qt = [(lo, 60), (hi, 60), (hi, 96), (lo, 96)]
                            flat(k, qt, out_, side, 64, 96, r, rows=(16,), step=22, mix=(.3, .2, .1, .35, 0))
                        for c, d in zip(q[9:-2:2], q[10:-2:2]):
                            # (A buttress to each step, from the street to its deck.)
                            for x in (d[0] + 3.5, c[0] - 6.5) if k.near and abs(d[0] + 3.5) > 20 else ():
                                k.bar((x, out_ + side * 1.4, 60), (x, out_ + side * .2, d[1] - 3), 3.0, 2.6, TRIM if x < c[0] - 7 else SHELL)
                            if d[1] > 112:
                                flat(k, [(d[0] + 1, 100), (c[0] - 4, 100), (c[0] - 4, d[1]), (d[0] + 1, d[1])], out_, side, 120, d[1] - 2, r, **say)
                        with k.wall((-16, out_), (16, out_)) if side < 0 else k.wall((16, out_), (-16, out_)):
                            for pts in ([(0, 60), (3, 60), (3, 99), (0, 100)], [(29, 60), (32, 60), (32, 100), (29, 99)], [(0, 100), (3, 99), (9, 113), (7, 116.5)], [(23, 113), (29, 99), (32, 100), (25, 116.5)], [(7, 116.5), (9, 113), (23, 113), (25, 116.5)]):
                                plank(k, pts, 1.6, SHELL)
                    if j == 0:
                        in_ = y0 if side > 0 else y1
                        for c, d in zip(q[9:-2:2], q[10:-2:2]):
                            if c[0] < 92:
                                flat(k, [(d[0] + 1, 50), (c[0] - 3, 50), (c[0] - 3, d[1]), (d[0] + 1, d[1])], in_, -side, 124, d[1] - 2, r, rows=(21, 29), step=24, mix=YARD)
                        # Along the slip: lines of light, landings.
                        for z in (62, 92) if k.near else ():
                            for lo, hi in ((-140, -18), (18, 66)):
                                k.box(lo, hi, min(in_, in_ - side * 5), max(in_, in_ - side * 5), z, z + 1.6, TRIM, DECK)
                                k.box(lo, hi, min(in_, in_ - side * 1), max(in_, in_ - side * 1), z - 5, z - 4, ENGINE)
    # The head house: plates across the north end, a gate under them.
    heads = ((70, 91, 322, 118, 70, PLATES), (94, 117, 420, 116, 40, STONE), (120, 145, 296, 120, 62, PLATES))
    for j, (y0, y1, t, a, b, m) in enumerate(heads):
        half = [(a, 200), (lerp(a, b, .45), lerp(200, t, .55)), (lerp(a, b, .62), lerp(200, t, .55)), (b, t)]
        q = [(13, 30), (61, 30), (61, 190)] + half + [(-x, z) for x, z in half[::-1]] + [(-61, 190), (-61, 30), (-13, 30), (-13, 130), (-6, 148), (6, 148), (13, 130)]
        tole(k, q, y0, y1, m)
        with laid(k):
            k.box(-b + 3, b - 3, y0 + 2, y1 - 2, t - .4, t + 6, BANDS, ROOF)
            k.box(-b + 1.6, b - 1.6, y0 + .8, y1 - .8, t + 5.9, t + 7.3, PLATES, ROOF)
            sheds(k, (-b + 8, b - 8, y0 + 5, y1 - 5), t + 7.2, r, 3, (3, 7))
            for g in (-1, 1):
                x0, x1 = half[1][0], half[2][0]
                k.box(*sorted((g * x0 + g * .5, g * (x0 - 2))), y0 - .4, y1 + .4, half[1][1] - 1.8, half[1][1] + .15, SHELL, DECK)
                for u, v in ((half[0], half[1]), (half[2], half[3])):
                    n = max(1, int((v[1] - u[1]) / 24))
                    for c in range(n if k.near else 0):
                        f = (c + .4) / n
                        x, z = g * lerp(u[0], v[0], f), lerp(u[1], v[1], f)
                        k.box(x - 3, x + 3, y0 + 1.2, y1 - 1.2, z, z + 9.5, BANDS if c % 3 else MACHINE, DECK)
            for y, face, low in ((y0, -1, (92, 330, 990)[j]), (y1, 1, (990, 306, 70)[j])):
                if low < 900:
                    say = dict(rows=(17, 25), step=19, mix=(YARD, OFFICES, YARD)[j])
                    if low < 100:
                        for g in (-1, 1):
                            w = [(16, 60), (60, 60), (60, 190), (16, 190)]
                            flat(k, w if g > 0 else [(-x, z) for x, z in w[::-1]], y, face, low, 188, r, rows=(21, 25), step=22, mix=(.3, .2, .1, .3, .02))
                        flat(k, [(-a, 196), (a, 196)] + half[1:] + [(-x, z) for x, z in half[:0:-1]], y, face, 202, t - 3, r, **say)
                        with k.wall((-60, y), (60, y)) if face < 0 else k.wall((60, y), (-60, y)):
                            hazard(k, 2, 118, 189, 196, 1.2, 8)
                            for g in (-1, 1):
                                pts = [(60 + g * 13, 60), (60 + g * 16.5, 60), (60 + g * 16.5, 131), (60 + g * 8.4, 152), (60, 152), (60, 148), (60 + g * 6, 148), (60 + g * 13, 130)]
                                plank(k, pts if g > 0 else pts[::-1], 1.5, SHELL)
                    else:
                        flat(k, q, y, face, low, t - 3, r, **say)
    with laid(k):
        # On the slip: a hull, half plated, its frames still bare toward the stern; stocks, gantries over it.
        with k.at(0, -44, 0, PI / 2):
            tole(k, [(-92, 58), (52, 58), (96, 84), (90, 92), (66, 96), (-20, 96), (-20, 82), (-94, 82)], -15, 15, STONE, STONE, STONE, PLATES)
            tole(k, [(-84, 62), (30, 62), (62, 82), (54, 90), (-18, 90), (-18, 78), (-86, 78)], -27, 27, PLATES, STONE, STONE, PLATES)
            tole(k, [(4, 95), (40, 95), (30, 112), (14, 112)], -9, 9, STONE, BANDS, ROOF)
            for i in range(k.by(9, 4, 0)):
                x = lerp(-88, -26, i / 8)
                for g in (-1, 1):
                    k.bar((x, g * 24, 77), (x, g * 22, 97), 1.8, 1.8, SHELL if i % 3 == 0 else TRIM)
                k.bar((x, -22.5, 97), (x, 22.5, 97), 1.6, 1.6, TRIM)
            for i in range(k.by(10, 4, 0)):
                x = lerp(-86, 40, i / 9)
                for g in (-1, 1):
                    k.bar((x, g * 44, 44), (x, g * 25, 66), 2.0, 2.0, TRIM)
                    k.box(x - 1.4, x + 1.4, g * 12 - 2, g * 12 + 2, 43.9, 58.2, TRIM)
            freight(k, (-98, -40, 38, 52), 44, r, 3)
            freight(k, (-98, -30, -54, -40), 44, r, 3)
        for y, z in ((-92, 132), (-26, 176)):
            # What spans the slip, from range to range.
            for d in (-4.5, 4.5):
                lattice(k, (-64, y + d, z), (64, y + d, z), 4, 8, 16, SHELL, .7)
            k.box(-14, -2, y - 7, y + 7, z + 4, z + 10, MACHINE, ROOF)
            k.box(-10, -6, y - 5, y + 5, z - 5.4, z - 4.6, ENGINE)
            if k.near:
                for d in (-3, 3):
                    line(k, (-8, y + d, z + 4), (-8, y + d, z - 26), .5, TRIM)
                k.box(-17, 1, y - 5, y + 5, z - 34, z - 26, HULL)
            for g in (-1, 1):
                k.box(*sorted((g * 60, g * 66)), y - 9, y + 9, z - 8, z + 7, PLATES, DECK)
        for x, y, q, h in ((-52, 134, 4.2, 74), (-42, 134, 3.2, 58)):
            stack(k, x, y, 296, q, h, 3)
        crane(k, 104, -120, 116, 30, 46, 2.7, r, SHELL)
        for o in o4:
            rim(k, facet(o, 8)[0], 62, 1.8)
    with crown(k):
        pylon(k, 0, 105.5, k.by(427, 418, 418), 459, 10, 1.6, 5, SHELL)


def large3(k, p, s):
    """The elbow: three blocks round a port. On the middle one two sheaves of plates cross in a tower; down each arm of the
    elbow a wing goes in great steps; in the angle, low, the port: berths, freight, a crane, all of it under their eyes."""
    r = random.Random(s * 9 + 31)
    # The tower, in its own axes: from y to y, how high, half its width at the foot; the ones along x, then those along y.
    along = ((-61, -39, 262, 62, STONE), (-34, -13, 566, 62, PLATES), (-9, 9, 772, 60, STONE), (13, 34, 640, 62, PLATES), (39, 61, 330, 62, STONE))
    cross_ = ((-50, -30, 300, 61, PLATES), (-20, -4, 690, 61, STONE), (5, 22, 508, 61, PLATES), (31, 51, 384, 61, STONE))
    wings = ((0.0, 1, 400), (-PI / 2, -1, 306))
    rows_ = ((13, 38, .86, 5), (42, 78, 1.0, 6), (82, 110, .72, 5), (114, 134, .46, 3))

    def peak(t, a, n=4):
        """Drawn in to its head by raking tiers, a step to each."""
        e = max(8.0, a * (1 - .90 * (t / 800) ** .62))
        half = [(a, 30)] + terraces(78, t, a, e, n, .45, .85)
        return half + [(-x, z) for x, z in half[::-1]]
    plots(k, [rect(-138, -12, 12, 138), rect(12, 138, 12, 138), rect(-138, -12, -138, -12)], 68, 820, 9)
    rooted(k, rect(12.5, 138, -138, -12.5), 64, 820, apart=True)
    with k.at(-73, 73):
        for turn, plates in ((0.0, along), (PI / 2, cross_)):
            with k.at(turn=turn):
                for i, (y0, y1, t, a, m) in enumerate(plates):
                    if k.far:
                        if (turn == 0 and i in (1, 2, 3)) or (turn and i in (1, 3)):
                            e = max(8.0, a * (1 - .90 * (t / 800) ** .62)) + 3
                            with laid(k):
                                tole(k, [(-a, 60), (a, 60), (e, t), (-e, t)], y0 - (6 if i == 1 else 0), y1 + (6 if i == 3 else 0), m)
                        continue
                    q = peak(t, a)
                    tole(k, q, y0, y1, m)
                    n = len(q) // 2
                    with laid(k):
                        for g in (-1, 1):
                            stem = q[1:n]
                            if k.near:
                                for c, d in zip(stem[::2], stem[1::2]):
                                    k.bar((g * d[0], (y0 + y1) / 2, d[1] - .8), (g * (d[0] + .7), (y0 + y1) / 2, d[1] - .8), y1 - y0 + .8, 1.9, SHELL if i % 2 else TRIM)
                                    for f in ((.35,) if d[1] - c[1] < 90 else (.22, .62)):
                                        x, z = lerp(c[0], d[0], f), lerp(c[1], d[1], f)
                                        k.box(*sorted((g * (x - 3), g * (x + 2.4))), y0 + 1, y1 - 1, z, z + 13, BANDS, DECK)
                        e = q[n - 1][0]
                        k.box(-e + 1, e - 1, y0 + 1, y1 - 1, t - .4, t + 6, BANDS, ROOF)
                        k.box(-e - .2, e + .2, y0 - .2, y1 + .2, t + 5.9, t + 7.2, PLATES, ROOF)
                        # Its flats: the ends outside, the others over their neighbour.
                        lo = 76 if i == 0 else plates[i - 1][2] + 9
                        hi = 76 if i == len(plates) - 1 else plates[i + 1][2] + 9
                        say = dict(rows=(17, 25, 33), step=17, mix=(OFFICES, (.42, .14, .10, .04, .02), YARD)[i % 3], blind=(PIERS, PLATES) if m == STONE else (PIERS, STONE))
                        for y, face, low in ((y0, -1, lo), (y1, 1, hi)):
                            # (Behind it the other sheaf shows on either side: only what stands clear.)
                            if t - low > 16:
                                if turn == 0 or low < 80 or low > 560:
                                    flat(k, q, y, face, low, t - 3, r, **say)
    for w, (turn, g, high) in enumerate(wings):
        with k.at(turn=turn):
            o = rect(12, 138, *sorted((g * 12, g * 138)))
            made = []
            for j, (a, b, f, n) in enumerate(rows_):
                # From the street outward; the highest second, over the port the lower ones.
                y0, y1 = sorted((g * a, g * b))
                t = high * f
                stem = terraces(76, t, 135 - 3 * (j % 2), 40, n, .22, 1.0)
                made.append(([(13, 30), (stem[0][0], 30)] + stem + [(13, t)], stem, t, y0, y1))
            for j, (q, stem, t, y0, y1) in enumerate(made):
                m = (PLATES, STONE)[(j + w) % 2]
                if k.far:
                    if j in (1, 2):
                        with laid(k):
                            y0, y1 = (made[0][3], y1) if j == 1 and g > 0 else (y0, made[0][4]) if j == 1 else (y0, g * 134) if g > 0 else (-134, y1)
                            tole(k, [(12, 60), (stem[0][0], 60), (lerp(137, 40, .5), t * .62), (44, t), (12, t)], y0, y1, m)
                    continue
                tole(k, q, y0, y1, m)
                with laid(k):
                    tiers(k, stem, y0, y1, r, j)
                    for u, (c, d) in enumerate(zip(stem[1::2], stem[2::2])):
                        onto(k, u + j + w, (d[0] + 2, c[0] - 1.5, y0 + 2, y1 - 2), c[1], r)
                    onto(k, j + 2 * w, (15, stem[-1][0] - 2, y0 + 2, y1 - 2), t, r)
                    say = dict(rows=(17, 25, 33), step=20, mix=(YARD, OFFICES, (.38, .14, .12, .08, .02))[(j + w) % 3], blind=(PIERS, PLATES) if m == STONE else (PIERS, STONE))
                    for nb, y, face in ((j + 1, y1 if g > 0 else y0, g), (j - 1, y0 if g > 0 else y1, -g)):
                        if 0 <= nb < 4:
                            nq = made[nb][0]
                            flat(k, q, y, face, 130, t - 3, r, lambda z: (across(nq, z) or (0, 12))[1] + 1.5, **say)
                        else:
                            flat(k, q, y, face, 72, t - 3, r, **say)
            if k.far:
                continue
            with laid(k):
                rim(k, facet(o, 9)[0], 68.15 + .15 * w, 1.8)
                # Over the street that parts it from the tower: walks, one great hall.
                for u, (z, y, d) in enumerate(((150, 58, 9), (204, 60, 12), (262, 56, 8))):
                    if z < high - 20:
                        k.box(-14, 13, g * y - d, g * y + d, z, z + (9, 16, 8)[u], (PLATES, BANDS, PLATES)[u], DECK)
                        k.box(-14, 13, g * y - d - .6, g * y + d + .6, z - 1.6, z + .3, SHELL, DECK)
                for y in (20, 60, 100) if k.near else ():
                    line(k, (11.6, g * y, 74), (11.6, g * y, 146), 1.0, ENGINE if y != 60 else LAMP)
    if k.far:
        with laid(k):
            k.mast(-73, 73, 772, 3.4, 47)
        return
    # The port.
    with laid(k):
        z = 64
        rim(k, rect(12.5, 138, -138, -12.5), z, 2.0)
        for x, y, q, a in ((38, -112, 36, .3), (38, -68, 36, .1), (84, -114, 36, 1.4), (120, -78, 26, 1.5)):
            berth(k, (x - q / 2, x + q / 2, y - q / 2, y + q / 2), z, True, a)
        freight(k, (62, 102, -88, -58), z, r, 3)
        freight(k, (62, 126, -50, -36), z, r, 3)
        if k.near:
            gantry(k, 82, -92, -54, z, 17, r)
            crane(k, 108, -114, z, 52, 40, 2.3, r, SHELL)
            for x, y in ((18, -18), (18, -134), (134, -134), (134, -18), (62, -132)):
                flood(k, x, y, z, 15)
        k.box(112, 134, -62, -52, z - .1, z + 14, BANDS, ROOF)
        k.box(118, 128, -60, -54, z + 13.9, z + 26, PLATES, ROOF)
        k.box(116, 130, -62, -52, z + 25.9, z + 31, BANDS, ROOF)
        k.box(115, 131, -63, -51, z + 30.9, z + 32, PLATES, ROOF)
        for i, (x0, x1) in enumerate(((14, 24), (26, 40), (43, 58))):
            stand(k, x0, x1, -42, -30, z, z + (8, 6, 10)[i], (BANDS, MACHINE, STONE)[i], ROOF)
        # Decks thrown out of the tower toward it.
        with k.at(-73, 73, 0, -PI / 4):
            for i, z in enumerate((196, 292, 392)):
                perch(k, 44 - 11 * i, (76, 62, 48)[i], 30 - 4 * i, z, r, ("ship", "ship", "shed")[i], 34)
    with crown(k):
        k.box(-80, -66, 67, 79, 771, 783, MACHINE, ROOF)
        k.box(-81, -65, 66, 80, 782.8, 785, SHELL, DECK)
        pylon(k, -73, 73, 784.8, 819, 10, 1.6, 5, SHELL)


def large4(k, p, s):
    """The four holds: one tower to each of four blocks, all of plates that draw in by tiers, round a cross of clefts lit
    from below; they stop one after the other, like a stair that turns, and the last goes on alone to a thousand metres."""
    r = random.Random(s * 5 + 37)
    # Tiers of each: up to where, how far out at its foot and at its head.
    holds = (
        ((210, 118, 108), (400, 96, 88), (590, 77, 69), (760, 59, 52), (890, 43, 37), (952, 30, 27)),
        ((230, 116, 106), (430, 95, 86), (610, 75, 67), (734, 58, 52)),
        ((186, 118, 109), (350, 98, 90), (498, 79, 72)),
        ((168, 117, 109), (306, 97, 90)),
    )
    inner = lambda z: lerp(11, 5.5, min(1, max(0, (z - 70) / 520)))
    mixes = (OFFICES, YARD, PLANT, (.42, .16, .10, .08, .02))

    def plan(z, e, c):
        """An outline with its outer corner cut."""
        i, c = inner(z), min(c, (e - inner(z)) * .4)
        return [(i, i), (e, i), (e, e - c), (e - c, e), (i, e)]
    quarter = facet(rect(10, 119, 10, 119), 12)[0]
    plots(k, [[(x * math.cos(n * PI / 2) - y * math.sin(n * PI / 2), x * math.sin(n * PI / 2) + y * math.cos(n * PI / 2)) for x, y in rect(10, 119, 10, 119)] for n in range(4)], 68, 1000, 12)
    for n, hold in enumerate(holds):
        with k.at(turn=n * PI / 2):
            z0 = 60
            nxt, prv = holds[(n + 1) % 4][-1][0], holds[(n - 1) % 4][-1][0]
            for j, (z1, a, b) in enumerate(hold):
                m = (PLATES, STONE)[(n + j) % 2]
                lo, hi = plan(z0, a, 26), plan(z1, b, 24)
                if k.far:
                    if j % 2 == 0 or j == len(hold) - 1:
                        e, z2 = (hold[j + 1][1], hold[j + 1][0]) if j + 1 < len(hold) and j % 2 == 0 else (b, z1)
                        z2 = z2 if j % 2 == 0 else z1
                        with laid(k):
                            i0, i1 = inner(z0), inner(z2)
                            f = hold[j + 1][2] if z2 != z1 else b
                            if j % 2 == 0:
                                k.loft([(rect(i0, a - 4, i0, a - 4), z0 - 2 * j), (rect(i1, f, i1, f), z2)], m, DECK, TRIM)
                    z0 = z1
                    continue
                with k.heap("add"):
                    k.loft([(lo, z0 - (0 if j == 0 else 3)), (hi, z1)], m, DECK, TRIM)
                    # Plates on edge against its two outer sides: they rake to nothing at the head of the tier.
                    for u in ((.30, .68) if a > 60 and k.near else (.42,)):
                        c = lerp(inner(z0), a - 20, u)
                        w = 3.2 if a > 60 else 2.4
                        out = min(119.6, a + (7 if j else 1.6))
                        q = [(b - 6, z0 - 2), (out, z0 - 2), (out - .4, lerp(z0, z1, .3)), (b + 1.2, z1 + 5), (b - 6, z1 + 5)]
                        tole(k, q, c - w, c + w, STONE if m == PLATES else PLATES, None, ROOF)
                        with k.frame(Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))):
                            tole(k, q, c - w, c + w, STONE if m == PLATES else PLATES, None, ROOF)
                with laid(k):
                    say = dict(rows=(25, 33, 41) if j < 3 else (21, 29), step=23 if j < 3 else 15, mix=mixes[n], blind=(PIERS, PLATES) if m == STONE else (PIERS, STONE))
                    g = max(z0, 72)
                    at = lambda i, z: (lerp(lo[i][0], hi[i][0], (z - z0) / (z1 - z0)), lerp(lo[i][1], hi[i][1], (z - z0) / (z1 - z0)), z)
                    for i in range(5):
                        # Its sides: two on the clefts, only over the neighbour; two outside and the cut corner between.
                        low = max(g, {0: prv + 6, 4: nxt + 6}.get(i, 0))
                        if z1 - low > 14:
                            u = (i + 1) % 5
                            skin(k, at(i, low), at(u, low), at(u, z1 - 3), at(i, z1 - 3), r, **say)
                    # The lip of the deck, stripes on the cut corner, what stands on it.
                    rim(k, hi, z1, 2.0, SHELL if j % 2 == 0 else TRIM)
                    with k.wall(hi[2], hi[3]):
                        l = math.dist(hi[2], hi[3])
                        hazard(k, 1, l - 1, z1 - 8, z1 - 3, .9, 6)
                    if j + 1 < len(hold):
                        e = hold[j + 1][1]
                        i = inner(z1)
                        if b - e > 7:
                            onto(k, n + j + 1, (i + 2, e - 14, e + 1.5, b - 1.5), z1, r)
                            onto(k, n + j + 2, (e + 1.5, b - 1.5, i + 2, e - 14), z1, r)
                z0 = z1
            if k.far:
                continue
            with laid(k):
                rim(k, quarter, 68 + .15 * n, 1.8)
                t, a, b = hold[-1]
                i = inner(t)
                if n == 3:
                    berth(k, (i + 4, i + 36, i + 4, i + 36), t, True, .5)
                    berth(k, (i + 40, i + 68, i + 8, i + 36), t, True, .1)
                    freight(k, (i + 6, i + 46, i + 42, i + 60), t, r, 3)
                    if k.near:
                        crane(k, i + 60, i + 48, t, 40, 40, 2.4, r, SHELL)
                elif n == 2:
                    for x, y, q, h in ((20, 22, 7, 96), (42, 20, 5.6, 72), (22, 46, 6, 80), (46, 44, 4.6, 54)):
                        stack(k, i + x, i + y, t, q, h, 3)
                elif n == 1:
                    brow(k, i + 3, i + 34, i + 4, i + 30, t, 9, r, 3, 44, 999)
                    onto(k, 1, (i + 4, i + 40, i + 33, i + 44), t, r)
                # In the cleft after it: decks from hold to hold, higher and higher.
                for u, z in enumerate(range(128 + 14 * n, int(min(t, nxt)) - 14, k.by(96, 192, 1))):
                    y, w = lerp(80, 26, min(1, z / 640)) - 10 * (u % 2), 7
                    k.box(-inner(z) - 1, inner(z) + 1, y - w, y + w, z, z + (8, 12)[u % 2], (BANDS, PLATES)[(u + n) % 2], DECK)
                    k.box(-inner(z) - .6, inner(z) + .6, y - w - .5, y + w + .5, z - 1.5, z + .3, SHELL, DECK)
                for y in (24, 70):
                    line(k, (0, y, 60), (0, y, min(t, nxt) * (.5 if y > 30 else .9)), 1.2, ENGINE if y < 30 else LAMP)
                # Pads thrown out over the streets.
                if n in (0, 2):
                    with k.at(0, 48, 0, 0):
                        z = (238, 214)[n // 2]
                        perch(k, 92, 118.5, 32, z, r, "ship", 30)
    if k.far:
        with laid(k):
            k.loft([(rect(6, 40, 6, 40), 756), (rect(6, 27, 6, 27), 952)], STONE, DECK, TRIM)
            k.mast(16, 16, 952, 3.4, 47)
        return
    with crown(k):
        k.box(8, 24, 8, 24, 951.6, 962, BANDS, ROOF)
        k.box(7, 25, 7, 25, 961.8, 964, SHELL, DECK)
        pylon(k, 16, 16, 963.8, 999, 9, 1.4, 6, SHELL)
