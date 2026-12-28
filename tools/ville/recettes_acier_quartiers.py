"""Style "acier": what gives its quarters a face each: the port, the refinery, the old town, a garden; the seat of power, homes,
games. See recettes_acier.py. In `parc` and `parc2` all that grows, and nothing else, is SHELL: the engine draws grass and leaves there;
elsewhere a tree is a light too (a tube numbered LEAVES)."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, Solid, grown, lerp, rect, ring, soft, square, turned
from mathutils import Vector
from recettes_neon import SCREEN, STALL, TUBE, board, laid, less, stand
from recettes_verre import dish, hem, leafy, line, lit, one, raw, rod, sheet, sides, strip
from recettes_acier import AMBER, FLOOD, GREEN, HALL, ICE, TEAL, WARM, at_z, bay, beacon, blind_, chimney, crown, deckmass, frame_, gear, glare, ground, hull, kept, machined, mass, mast_, pips, portal, ramp, ribs, shaft, slab, slot, spot, storey, straight, trench, well


# ---- Words: from afar, ground, small things ----

def afar(k, tall, o, z, wall=PLATES, top=ROOF):
    """From afar: what all the rest stands on, down under the street."""
    k.cap = tall
    hull(k, [at_z(o, -.35 * tall), at_z(o, 0), at_z(o, z)], [UNDER, wall], top, TRIM)


def lump(k, o0, z0, o1, z1, wall=PLATES, top=ROOF):
    """From afar: one plain thing, let into what bears it."""
    hull(k, [at_z(o0, z0 - 1), at_z(o1, z1)], wall, top, TRIM)
    if k.into != "body":
        less(k, -2)


def drum_(k, x, y, prof, n, mats, top=None, turn=0.0):
    """Turned things, their under side left out."""
    k.lathe(prof, n, mats, (x, y), top=top, turn=turn)
    if prof[0][0] > 1e-3:
        less(k, -2 if prof[-1][0] > 1e-3 else -1)


def lamp(k, x, y, z, s=.2, which=WARM):
    """A small light, no more than its box."""
    k.box(x - s, x + s, y - s, y + s, z - s, z + s, TRIM)
    less(k, 0)
    lit(k, which)


def rail_(k, pts, z, h=1.1, step=4.0):
    """A rail along a line of points: posts, one bar."""
    if not k.near:
        return
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / step))
        k.bar((*a, z + h), (*b, z + h), .12, .12, TRIM)
        less(k, 0, 1)
        for i in range(n):
            x, y = lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)
            k.box(x - .06, x + .06, y - .06, y + .06, z - .05, z + h, TRIM)
            less(k, 0, 1)


def gangway(k, a, b, w=3.0, which=ICE):
    """A way through the air from one deck to another: its floor, its two sides, a line of light."""
    a, b = Vector(a), Vector(b)
    k.bar(a, b, w, .8, TRIM, ROOF)
    less(k, 0, 1)
    d = (b - a).cross(Vector((0, 0, 1))).normalized() * w / 2
    if k.far:
        return
    for m in (-1, 1):
        k.bar(a + d * m + Vector((0, 0, .7)), b + d * m + Vector((0, 0, .7)), .25, 1.6, STONE)
        less(k, 0, 1)
    line(k, [a + d * .9 + Vector((0, 0, .5)), b + d * .9 + Vector((0, 0, .5))], k.by(.09, .16, .3), which)


# ---- Words: the port ----

def pie(k, x, y, r0, r1, a0, a1, z0, z1, mat, m=4, top=None):
    """A piece of a round deck between two radii and two angles."""
    p = [(x + R * math.cos(lerp(a, b, i / m)), y + R * math.sin(lerp(a, b, i / m))) for R, a, b in ((r1, a0, a1), (r0, a1, a0)) for i in range(m + 1)]
    v = [(*q, z) for z in (z0, z1) for q in p]
    n = len(p)
    f = [((j, (j + 1) % n, n + (j + 1) % n, n + j), mat, 0, None) for j in range(n)]
    f += [((n + i, n + i + 1, 2 * n - 2 - i, 2 * n - 1 - i), top or mat, 0, None) for i in range(m)]
    raw(k, v, f)


def platform(k, x, y, R, n, z0, z, r, which=ICE, turn=0.0, light=GREEN):
    """A landing deck: a ribbed stem, stays, a disc (or a polygon) as wide as a field, bare; painted rings, lamps let in all
    round, a walk hung under its edge."""
    n = n if n <= 8 else k.by(n, 16, 8)
    o = lambda d: ring(x, y, R + d, n, turn)
    hull(k, [at_z(ring(x, y, R * .60, n, turn), z0 - .1), at_z(ring(x, y, R * .56, n, turn), z - 5)], SHELL, TRIM, TRIM)
    less(k, -1, -2)
    hull(k, [at_z(o(-R * .16), z - 5.2), at_z(o(-.5), z - 3.4), at_z(o(0), z - 1.0), at_z(o(-.8), z)], [TRIM, PLATES, STONE], ROOF, TRIM)
    hem(k, o(.1), z - 2.1, k.by(.11, .24, .5), which)
    q = [i for i in range(n) if n <= 8 or i % 2 == 0]
    for i in q if not k.far else ():
        # The stays.
        a = turn + TAU * i / n
        c, s = math.cos(a), math.sin(a)
        k.bar((x + R * .57 * c, y + R * .57 * s, z - 12), (x + R * .92 * c, y + R * .92 * s, z - 3.6), .9, 1.5, TRIM)
        less(k, 0, 1)
    if k.near:
        # Its floor: plates between two seams, one a finger over the other.
        m = max(6, int(R / 2.4))
        for r0, r1, b in ((.30, .60, 0), (.62, .90, .5)):
            for i in range(m):
                if r.random() < .75:
                    a0, a1 = turn + TAU * (i + b + .02) / m, turn + TAU * (i + b + .98) / m
                    pie(k, x, y, R * r0, R * r1 * (math.cos(PI / n) if n <= 8 else 1), a0, a1, z - .02, z + r.choice((.08, .12, .16)), r.choice((ROOF, ROOF, PLATES, STONE)), 2)
        k.hoop([(R - 1.0, z - 3.9), (R + 1.5, z - 3.9), (R + 1.5, z - 3.6), (R - 1.0, z - 3.6)], n, TRIM, (x, y)) if n > 8 else None
        for i in range(n):
            a, b = turn + TAU * i / n, turn + TAU * (i + 1) / n
            if n > 8:
                e = R + 1.4
                k.bar((x + e * math.cos(a), y + e * math.sin(a), z - 2.8), (x + e * math.cos(b), y + e * math.sin(b), z - 2.8), .1, .1, TRIM)
                less(k, 0, 1)
    m = k.by(24, 12, 8) if n > 8 else n
    # Paint: a ring broken in four, one whole, strokes towards the middle.
    for q_, (R0, R1, whole) in enumerate(((.80, .76, True), (.47, .43, False)) if not k.far else ()):
        c = math.cos(PI / n) if n <= 8 else 1
        for i in range(m):
            if whole or i % (m // 4 or 1) != 0:
                a, b = (turn + TAU * (i + e) / m for e in (0, 1))
                p = [(x + d * R * c * math.cos(e), y + d * R * c * math.sin(e), z + .22) for e, d in ((a, R1), (a, R0), (b, R0), (b, R1))]
                raw(k, p, [((0, 1, 2, 3), HULL, 0, None)])
    for i in range(k.by(12, 6, 0)):
        a = turn + TAU * (i + .5) / k.by(12, 6, 1)
        lamp(k, x + R * .84 * math.cos(a), y + R * .84 * math.sin(a), z + .2, k.by(.22, .5, 1), (light, FLOOD, FLOOD)[i % 3])


def craft(k, x, y, z, turn, l, r, kind=0):
    """A working hull set down on its legs, blunt and patched: a lifter with four pods, or a carrier with its boxes on its back."""
    s = l / 24
    with k.at(x, y, z, turn):
        def sec(X, w, a, b, c):
            return [(X * s, v * s, u * s) for v, u in ((-w + c, a), (w - c, a), (w, a + c), (w, b - c), (w - c, b), (-w + c, b), (-w, b - c), (-w, a + c))]
        if k.far:
            return k.box(-11 * s, 10 * s, -5 * s, 5 * s, .5, 6 * s, STONE)
        if kind == 0:
            S = [(-12, 3.0, 2.0, 4.8, 1.0), (-9, 4.6, 1.3, 6.0, 1.5), (1, 4.9, 1.2, 6.2, 1.6), (7, 3.7, 1.5, 5.2, 1.4), (11, 2.2, 1.9, 3.8, .8), (12.4, 1.2, 2.2, 3.1, .3)]
        else:
            S = [(-12, 4.6, 1.4, 6.4, 1.0), (-5.6, 4.8, 1.2, 6.8, 1.0), (-5.4, 3.0, 1.4, 3.2, .4), (4.8, 3.0, 1.4, 3.2, .4), (5.0, 3.9, 1.2, 6.0, 1.2), (10, 3.2, 1.6, 4.8, 1.0), (12, 1.8, 2.0, 3.4, .5)]
        with kept(k):
            hull(k, [sec(*q) for q in S], [PLATES, STONE, PLATES], under=TRIM, sides={0: TRIM, 4: STONE})
        for m in (-1, 1):
            for X in ((-10, 3.4) if kind == 0 else (-10.6,)):
                # Pods, their mouths still hot.
                Y, R = m * (6.6 if kind == 0 else 5.9) * s, (1.55 if kind == 0 else 1.9) * s
                k.pipe([(X * s, Y, 3.4 * s), ((X + 6.2) * s, Y, 3.4 * s)], R, k.by(8, 5, 4), MACHINE)
                k.box((X + 1.5) * s, (X + 4) * s, *sorted((Y, m * 3.6 * s)), 3.0 * s, 4.0 * s, TRIM)
                if k.near:
                    with k.wall(((X - .06) * s, Y + R * .7), ((X - .06) * s, Y - R * .7)):
                        sheet(k, (0, 3.4 * s - R * .7, .02), (1.4 * R, 0, 0), (0, 1.4 * R, 0), TUBE, ICE if kind == 0 else WARM, (1, 1))
                    k.pipe([((X + 5.4) * s, Y, 3.4 * s), ((X + 5.9) * s, Y, 3.4 * s)], R * 1.1, 8, HULL)
            if k.near:
                for X in (-7.5, 5):
                    k.bar((X * s, m * 3 * s, 2 * s), (X * s, m * 4.2 * s, 0), .5 * s, .5 * s, TRIM)
                    stand(k, (X - .8) * s, (X + .8) * s, (m * 4.2 - .6) * s, (m * 4.2 + .6) * s, 0, .25, TRIM)
        if kind:
            for i in range(3):
                for m in (-1, 1):
                    k.box((-5.0 + 3.35 * i) * s, (-1.95 + 3.35 * i) * s, *sorted((m * .12 * s, m * 3.5 * s)), 3.2 * s, (5.9 + .5 * (i % 2)) * s, r.choice((HULL, SHELL, MACHINE, HULL)))
                    less(k, 0)
        if k.near:
            # The cabin: a sill of light that looks ahead; plant, a stripe of paint, a fin.
            X = 5.6 if kind == 0 else 7.0
            t = 5.6 if kind == 0 else 5.4
            hull(k, [at_z(rect((X - 3) * s, (X + 2.0) * s, -1.9 * s, 1.9 * s), (t - 1.2) * s), at_z(rect((X - 2.6) * s, (X + .8) * s, -1.5 * s, 1.5 * s), (t + 1.2) * s)], STONE, TRIM, TRIM)
            raw(k, [((X + e) * s, u * s, v * s) for e, u, v in ((1.92, -1.5, t - .5), (1.92, 1.5, t - .5), (1.05, 1.3, t + .9), (1.05, -1.3, t + .9))], [((0, 1, 2, 3), LAMP, 0, None)])
            for i in range(4):
                a = -9 + 2.3 * i if kind == 0 else -11 + 1.4 * i
                e = 6.0 if kind == 0 else 6.7
                k.box(a * s, (a + 1.3) * s, -r.uniform(1, 2.6) * s, r.uniform(1, 2.6) * s, (e - .3) * s, (e + r.uniform(.3, 1.1)) * s, r.choice((MACHINE, TRIM, HULL)))
                less(k, 0)
            for m in (-1, 1):
                k.box(-8.4 * s, -7.2 * s, *sorted((m * 4.4 * s, m * 4.95 * s)), 2.6 * s, 4.6 * s, HULL)
            lamp(k, -8 * s, 0, 7.6 * s, .2, 9)


def lift(k, x, y, z0, z1, r, w=4.0):
    """A shaft for people and pallets, lit from top to bottom on one side, plant on its head."""
    stand(k, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, PLATES, ROOF)
    if k.far:
        return
    for a, b in (((x - w * .3, y - w / 2 - .1), (x + w * .3, y - w / 2 - .1)), ((x + w * .3, y + w / 2 + .1), (x - w * .3, y + w / 2 + .1))):
        with k.wall(a, b):
            sheet(k, (0, z0 + 1, .05), (w * .6, 0, 0), (0, z1 - z0 - 2.4, 0), STALL, HALL + 1, (w * .6, z1 - z0 - 2.4))
    if k.near:
        for e in (-1, 1):
            for u in (-1, 1):
                k.box(x + e * w / 2 - .25, x + e * w / 2 + .25, y + u * w / 2 - .25, y + u * w / 2 + .25, z0, z1 + .5, TRIM)
                less(k, 0)
        stand(k, x - w * .3, x + w * .1, y - w * .3, y + w * .3, z1, z1 + 1.6, MACHINE, TRIM)


def pump(k, x, y, z, turn, r):
    """A fuel post: a cabinet, a boom with its hose, a lamp."""
    if not k.near:
        return
    with k.at(x, y, z, turn):
        stand(k, -.9, .9, -.7, .7, 0, 2.4, HULL, TRIM)
        k.bar((0, 0, 2.3), (0, 0, 4.4), .3, .3, TRIM)
        k.bar((0, 0, 4.3), (0, 4.4, 5.0), .3, .4, TRIM)
        rod(k, [(0, 4.3, 4.9), (.2, 4.6, 2.2), (.9, 3.2, .3)], .12, TRIM, 3)
        lamp(k, 0, 0, 4.7, .2, AMBER)


def port1(k, p, s):
    """Four landing decks of a port, no two of a size, a shape or a height, on their stems over the pits where hulls are served;
    ways from one to the next, lifts, fuel; three hulls down."""
    r, z = random.Random(s * 3 + 101), 27
    D = [(-21, -20, 30, 28, 46, 0), (30, 29.5, 21, 8, 52, PI / 8), (33.5, -33.5, 17, 6, 40, 0), (-37, 38, 13.5, 18, 57, 0)]
    if k.far:
        with k.heap("body"):
            afar(k, 70, rect(-51, 51, -51, 51), 31)
            for i, (x, y, R, n, h, t) in enumerate(D):
                lump(k, ring(x, y, R * .55, min(n, 8), t), 30, ring(x, y, R, min(n, 8), t), h, SHELL, (ROOF, STONE, PLATES, DECK)[i])
            lump(k, rect(-6, 4, 20, 50), 31, rect(-6, 4, 20, 50), 50, PIERS)
        with laid(k), kept(k):
            craft(k, -14, -26, 46, .6, 26, r)
            mast_(k, 48.5, 48.5, 27, 40, r)
            mast_(k, -49, 14, 30, 35, r)
        return
    ground(k, r, 70, z)
    with laid(k):
        # The pits: decks low between the stems, light on their floor.
        deckmass(k, (-52, -26, 14, 52), z, 41, r, 1.0, grain=.6)
        deckmass(k, (-6, 6, 14, 52), z, 44, r, 1.0, grain=.7)
        deckmass(k, (13, 52, -13, 5), z, 35, r, 1.0, grain=.65)
        deckmass(k, (-52, 14, -52, -42), z, 33, r, .8, grain=.55)
        deckmass(k, (12, 24, -52, -18), z, 31, r, .8, grain=.7)
        well(k, (-24, -8, 13, 50), z + .5, FLOOD, 3.4)
        trench(k, (9.6, -40), (9.6, 50), 6, z, 40, r, ICE)
        trench(k, (-52, 11.4), (12, 11.4), 5, z, 38, r, AMBER)
        for i, (x, y, R, n, h, t) in enumerate(D):
            platform(k, x, y, R, n, z, h, r, (ICE, FLOOD, ICE, TEAL)[i], t)
        craft(k, -13, -27, 46.2, .7, 27, r, 0)
        craft(k, -33, -8, 46.2, 2.5, 20, r, 1)
        craft(k, 31, 30, 52.2, -.9, 22, r, 1)
        lift(k, 7, 8, z, 55, r, 5)
        lift(k, -46, 17, z, 60, r, 4.4)
        lift(k, 47, -10, z, 46, r, 4.4)
        gangway(k, (5.6, -7.4, 45.6), (22, 12.2, 51.4), 3.2)
        gangway(k, (8.6, -24, 45.4), (20.0, -28, 39.8), 3.2, WARM)
        gangway(k, (-32, 9, 45.6), (-35, 25.6, 56.4), 3.0, TEAL)
        gangway(k, (33, -16, 39.6), (34, 10, 51.4), 2.6)
        # A house that sees it all; masts, work lights, pumps.
        blind_(k, (-5, 5, 27, 49), 44, 55, r, tilt=.5, bevel=1.2)
        storey(k, lambda _: rect(-5, 5, 27, 49), 1, .1, .9, 50, 2.6)
        mast_(k, 48.5, 48.5, z, 40, r)
        mast_(k, -49, 14, 41, 24, r)
        for x, y, h, a in ((8, 47, 44, 2.2), (-50, -48, 33, -.7), (50, -14, 35, 1.2)):
            glare(k, x, y, h, a, 3.6, 1.8, FLOOD, 18)
        for i, (x, y, R, n, h, t) in enumerate(D):
            for j in range((3, 2, 2, 1)[i]):
                a = (3.6, 2.2, .4, 1.9)[i] + .42 * j
                pump(k, x + R * .91 * math.cos(a), y + R * .91 * math.sin(a), h, a + PI / 2, r)
        if k.near:
            for x, y in ((-15, 20), (-15, 34), (-15, 46)):
                k.box(-25, -5, y - .6, y + .6, 36, 37.2, TRIM)
            for i in range(34):
                # Pallets and crates near the hulls, in knots.
                X, Y, R, _, h, _ = D[(0, 0, 1, 0, 2, 3)[i % 6]]
                a, d = (3.5, 5.6, 4.2, 1.5, .3, 5.0)[i % 6] + r.uniform(-.22, .22), R * r.uniform(.60, .74)
                x, y = X + d * math.cos(a), Y + d * math.sin(a)
                with k.at(x, y, h + .1, a):
                    stand(k, -1.2, 1.2, -1, 1, 0, r.choice((.4, 1.4, 2.2)), r.choice((HULL, MACHINE, SHELL)), TRIM)


def boxes_(k, q, z, r, v=True, high=4, full=.85, l=12.2):
    """Containers in rows, stacked up, one colour beside another. v: they lie along x."""
    x0, x1, y0, y1 = q
    a0, a1, u0, u1 = (x0, x1, y0, y1) if v else (y0, y1, x0, x1)
    n, m = max(1, int((a1 - a0) / (l + .5))), max(1, int((u1 - u0) / 2.75))
    for i in range(n):
        for j in range(m):
            t = min(high, int(r.uniform(0, high + 1.2) * (.6 + .5 * math.sin(i * 1.7 + j * .45))) + 1) if r.random() < full else 0
            a, u = lerp(a0, a1, (i + .5) / n), lerp(u0, u1, (j + .5) / m)
            b = (a - l / 2, a + l / 2, u - 1.25, u + 1.25)
            c = b if v else (b[2], b[3], b[0], b[1])
            if not k.near:
                if t:
                    stand(k, *c, z, z + 2.65 * t, r.choice((HULL, SHELL, PLATES, MACHINE)))
                continue
            for e in range(t):
                d = r.uniform(-.12, .12)
                w = (c[0] + d, c[1] + d, c[2], c[3]) if v else (c[0], c[1], c[2] + d, c[3] + d)
                k.box(*w, z + 2.65 * e - (.05 if not e else -.03), z + 2.65 * (e + 1), r.choice((HULL, SHELL, PLATES, MACHINE, HULL, STONE)))
                less(k, 0)


def hangar(k, q, z, eave, top, r, door=1, lights=FLOOD, n=9):
    """A long hall along x: a back in five flat bends, hoops of steel over it, vents along its ridge; at one end (door: +1 or -1
    along x) an opening as high as the hall, its two leaves run aside."""
    x0, x1, y0, y1 = q
    c, w = (y0 + y1) / 2, (y1 - y0) / 2
    sec = [(-w, z - .1), (w, z - .1), (w, eave), (w * .78, lerp(eave, top, .62)), (w * .32, top), (-w * .32, top), (-w * .78, lerp(eave, top, .62)), (-w, eave)]
    v = [(x, c + a, b) for x in (x0, x1) for a, b in sec]
    m = len(sec)
    k.put(v, [((j, (j + 1) % m, m + (j + 1) % m, m + j)[::-1], (TRIM, PLATES, SHELL, SHELL, ROOF, SHELL, SHELL, PLATES)[j], 0, None) for j in range(m)] + [(tuple(range(m)), STONE, 0, None), (tuple(reversed(range(m, 2 * m))), STONE, 0, None)])
    less(k, 0)
    if k.far:
        return
    e = x1 if door > 0 else x0
    a, b = ((e + .1, c - w * .62), (e + .1, c + w * .62)) if door > 0 else ((e - .1, c + w * .62), (e - .1, c - w * .62))
    h = eave - z + 1
    with k.wall(a, b):
        l = math.dist(a, b)
        with kept(k):
            sheet(k, (0, z, .1), (l, 0, 0), (0, h, 0), STALL, int(c) % 4, (l, h))
        k.box(-l * .30, l * 1.30, z + h, z + h + 1.6, -.5, 2.6, TRIM)
        less(k, 0)
        for u0, u1, o in ((-l * .30, l * .10, 1.0), (l * .86, l * 1.30, 1.7)):
            # The leaves, ribbed.
            k.box(u0, u1, z, z + h, .3, o, PLATES)
            less(k, 0)
            for i in range(k.by(5, 0, 0)):
                u = lerp(u0 + .5, u1 - .5, i / 4)
                k.box(u - .25, u + .25, z + .2, z + h - .2, o - .1, o + .45, TRIM)
                less(k, 0)
        if k.near:
            for i in range(4):
                u = lerp(l * .14, l * .82, i / 3)
                k.box(u - .2, u + .2, z + h - 1.4, z + h - .5, .3, 2.8, TRIM)
                lit(k, FLOOD)
    N = k.by(n, n // 2, 0)
    for i in range(N):
        x = lerp(x0 + 1.2, x1 - 1.2, i / (N - 1))
        k.beam([(x, c - w - .5, z), (x, c - w - .5, eave + .3), (x, c - w * .79, lerp(eave, top, .62) + .7), (x, c - w * .33, top + .7), (x, c + w * .33, top + .7), (x, c + w * .79, lerp(eave, top, .62) + .7), (x, c + w + .5, eave + .3), (x, c + w + .5, z)], .8, .9, TRIM)
    for side_ in (-1, 1) if k.near else ():
        # Down its flanks: a main from end to end, doors, boxes, a lamp over each.
        Y = c + side_ * (w + .9)
        rod(k, [(x0 + 2, Y, eave - 1.6), (x1 - 2, Y, eave - 1.6)], .45, STONE, 6)
        for i in range(n - 1):
            x = lerp(x0 + 1.2, x1 - 1.2, (i + .5) / (n - 1))
            if i % 2:
                k.box(x - 1.8, x + 1.8, *sorted((c + side_ * w, Y)), z, z + r.uniform(2.6, 5), r.choice((MACHINE, HULL, STONE)), TRIM)
                less(k, 0)
            else:
                k.box(x - 1.4, x + 1.4, *sorted((c + side_ * w, c + side_ * (w + .3))), z, z + 3.6, TRIM)
                less(k, 0)
            lamp(k, x, Y, z + 5.8, .2, WARM)
            for u in (-.6, .6):
                a, b = (x + u - .4, x + u + .4), c + side_ * w * .9
                k.box(*a, b - .4, b + .4, lerp(eave, top, .3), lerp(eave, top, .3) + 2.4, TRIM)
                less(k, 0)
    sheet(k, (x0 + 5, c - .7, top + .3), (x1 - x0 - 10, 0, 0), (0, 1.4, 0), TUBE, lights, (1, 1))
    for m_ in (-1, 1):
        stand(k, x0 + 4, x1 - 4, c + m_ * 1.4 - .3, c + m_ * 1.4 + .3, top, top + 1.4, TRIM)
        for i in range(k.by(n - 1, 0, 0)):
            x = lerp(x0 + 5, x1 - 5, (i + .5) / (n - 1))
            if r.random() < .9:
                stand(k, x - r.uniform(1, 2.4), x + r.uniform(1, 2.4), c + m_ * w * .25 - .9, c + m_ * w * .25 + .9, top, top + r.uniform(.8, 2.6), r.choice((MACHINE, STONE, HULL)), TRIM)


def derrick(k, x, y, z, h, turn, reach, r):
    """A crane that turns: a mast of four posts and their braces, a jib and its counterweight, a load on its hook."""
    w = 1.1
    if not k.near:
        with kept(k):
            stand(k, x - w, x + w, y - w, y + w, z, z + h, TRIM)
    else:
        for a in (-w, w):
            for b in (-w, w):
                k.box(x + a - .17, x + a + .17, y + b - .17, y + b + .17, z - .1, z + h, TRIM)
                less(k, 0, 1)
        n = max(2, int(h / 4.4))
        for i in range(n):
            a, b, c = lerp(z, z + h, i / n), lerp(z, z + h, (i + 1) / n), 1 if i % 2 else -1
            for m in (-1, 1):
                k.bar((x - w * c, y + w * m, a), (x + w * c, y + w * m, b), .16, .16, TRIM)
                less(k, 0, 1)
                k.bar((x + w * m, y - w * c, a), (x + w * m, y + w * c, b), .16, .16, TRIM)
                less(k, 0, 1)
    with k.at(x, y, z + h, turn):
        stand(k, -1.7, 1.7, -1.5, 1.5, 0, 2.6, HULL, TRIM)
        with kept(k):
            k.bar((-reach * .36, 0, 2.6), (reach, 0, 3.4), .9, .9, TRIM)
        k.box(-reach * .36 - 1.6, -reach * .36 + 1.2, -1.3, 1.3, 1.0, 3.8, MACHINE)
        with kept(k):
            k.bar((0, 0, 2.5), (0, 0, 6.0), .4, .4, TRIM)
        if k.near:
            for e in (reach * .92, -reach * .33):
                k.bar((0, 0, 5.9), (e, 0, 3.4), .14, .14, TRIM)
            u = reach * r.uniform(.5, .85)
            k.bar((u, 0, 3), (u, 0, -h * .4), .1, .1, TRIM)
            k.box(u - 3, u + 3, -1.2, 1.2, -h * .4 - 2.4, -h * .4, HULL)
            k.box(1.6, 3.0, -.9, .9, .4, 2.2, TRIM)
            lit(k, WARM)
            lamp(k, reach - .3, 0, 4.1, .2, 9)


def port2(k, p, s):
    """Two halls for hulls that open on to their aprons, one to each side; between them a field of containers, rails, a gantry
    astride them."""
    r, z = random.Random(s * 5 + 103), 33
    if k.far:
        with k.heap("body"):
            afar(k, 80, rect(-51, 51, -51, 51), 34)
            for (x0, x1, y0, y1), e, h in (((-51, 10, -51, -24), 45, 57), ((-14, 51, 24, 51), 49, 63)):
                c, w = (y0 + y1) / 2, (y1 - y0) / 2
                sec = [(-w, 33), (w, 33), (w, e), (w * .4, h), (-w * .4, h), (-w, e)]
                k.put([(x, c + a, b) for x in (x0, x1) for a, b in sec], [((j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j)[::-1], (TRIM, PLATES, SHELL, ROOF, SHELL, PLATES)[j], 0, None) for j in range(6)] + [(tuple(range(6)), STONE, 0, None), (tuple(reversed(range(6, 12))), STONE, 0, None)])
            for q, h, m in (((-46, -10, -14, 4), 43, SHELL), ((0, 30, -10, 14), 39, HULL), ((22, 48, -46, -26), 40, PLATES), ((-48, -26, 28, 48), 42, MACHINE)):
                lump(k, rect(*q), 34, rect(*q), h, m, m)
        with laid(k):
            portal(k, (-28, -18), (-28, 18), 9, 34, 17, r)
            for x, y, h in ((43.5, -24, 31), (-44.5, 26, 32), (48.6, 20.8, 42)):
                mast_(k, x, y, 33, h, r)
        return
    ground(k, r, 80, z)
    with laid(k):
        hangar(k, (-51, 10, -51, -24), z, 45, 57, r, 1)
        hangar(k, (-14, 51, 24, 51), z, 49, 63, r, -1, ICE)
        # The field: rails from side to side, containers in lots, trucks between.
        for y in (-17.6, 18):
            for e in (-.8, .8):
                stand(k, -51, 51, y + e - .15, y + e + .15, z, z + .3, TRIM)
        boxes_(k, (-50, -10.5, -14.5, 1.5), z, r, True, 5, .95)
        boxes_(k, (-50, -23.5, 5, 14.5), z, r, True, 3)
        boxes_(k, (-6, 20, -14, 14), z, r, False, 4, .95)
        boxes_(k, (24, 50.5, -13, 13), z, r, True, 3, .95)
        portal(k, (-30, -17.6), (-30, 18), 10, z, 19, r)
        portal(k, (12, -17.6), (12, 18), 8, z, 15, r)
        # The aprons: plates, marks, what has just been unloaded.
        for q in ((13, 51, -51, -21), (-51, -17, 22, 51)):
            machined(k, q, z, r, 1.3, .45, .4)
        boxes_(k, (36, 50, -50, -38), z + .7, r, True, 4, 1)
        boxes_(k, (-50, -37, 38, 50), z + .7, r, True, 4, 1)
        craft(k, 24, -34, z + .7, 0, 19, r, 1)
        craft(k, -27, 33, z + .7, PI, 17, r, 0)
        derrick(k, 43.5, -24, z, 25, 2.4, 25, r)
        derrick(k, -44.5, 26, z, 26, -.8, 21, r)
        for i in range(3):
            chimney(k, -44 + 6 * i, -20.6, z, 1.1, 27, r)
        mast_(k, 48.6, 20.8, z, 42, r)
        for x, y, a, h in ((49, -49, .8, 21), (-49, 49, 3.9, 21), (22, 17, 3.1, 14)):
            glare(k, x, y, z, a, 4, 2, FLOOD, h)
        blind_(k, (-51, -43, -23.2, -18.8), z, 43, r, tilt=.2, bevel=.8) if k.near else None
        if k.near:
            for i, (x, y) in enumerate([(-20 + 11 * i, -19.8) for i in range(6)] + [(-8 + 11 * i, 20.7) for i in range(5)] + [(-44 + 11 * i, 3.3) for i in range(2)]):
                # Trucks and their beds, in their lanes.
                x += r.uniform(-1.2, 1.2)
                with k.at(x, y, z + .3, 0):
                    stand(k, -4.5, 2.6, -1.2, 1.2, .5, 1.0, TRIM)
                    stand(k, 3.0, 4.9, -1.2, 1.2, .2, 2.6, HULL, TRIM)
                    if i % 2:
                        stand(k, -4.4, 2.4, -1.2, 1.2, 1.1, 3.6, r.choice((SHELL, HULL, STONE)))


# ---- Words: round things ----

def tank_(k, x, y, z, R, h, r, lid=0, wall=STONE):
    """A tank: hoops, a lid like a cone, a dome or one that floats inside; a stair wound round it, a hatch, a mast."""
    n = k.by(max(10, min(24, int(R * 1.8))), 9, 6)
    top = {0: [(R * 1.02, z + h), (R * .12, z + h + R * .26)], 1: [(R, z + h), (R * .8, z + h + R * .28), (R * .42, z + h + R * .46), (R * .08, z + h + R * .5)], 2: [(R * 1.03, z + h), (R * .95, z + h), (R * .95, z + h - min(3, h * .3))]}[lid]
    with kept(k):
        k.lathe([(R, z - .1), (R, z + h - .3)] + top, n, [wall] + [(STONE, SHELL, TRIM)[lid]] * (1 if lid == 2 else 3) + [PLATES], (x, y), top=ROOF, flags=(1,))
        less(k, -2)
    if not k.near:
        return
    for f in ((.33, .66) if h > 6 else (.5,)):
        drum_(k, x, y, [(R + .16, z + h * f), (R + .16, z + h * f + .35)], n, TRIM, TRIM)
        less(k, -1)
    m = max(5, int(h * 1.1))
    a0 = r.uniform(0, TAU)
    turn = min(2.6, h * 1.5 / R)
    p = [(x + (R + .7) * math.cos(a0 + turn * i / 7), y + (R + .7) * math.sin(a0 + turn * i / 7), z + h * i / 7) for i in range(8)]
    for a, b in zip(p, p[1:]):
        k.bar(a, b, 1.3, .3, TRIM, ROOF)
        less(k, 0, 1)
        k.bar((a[0], a[1], a[2] + 1.2), (b[0], b[1], b[2] + 1.2), .1, .1, HULL)
        less(k, 0, 1)
    if lid != 2:
        for i in range(6):
            a = a0 + TAU * i / 6
            c, s_, e = math.cos(a), math.sin(a), R * (.26 if lid == 0 else .40)
            if lid == 0:
                k.bar((x + R * .2 * c, y + R * .2 * s_, z + h + e * .84), (x + R * .97 * c, y + R * .97 * s_, z + h + .1), .3, .35, TRIM)
        drum_(k, x, y, [(R * .13, z + h + R * .2), (R * .13, z + h + R * (.36 if lid == 0 else .6))], 6, HULL, TRIM)
    lamp(k, x + R * math.cos(a0 + turn), y + R * math.sin(a0 + turn), z + h + 1.0, .2, WARM)


def ball_(k, x, y, z, R, r, legs=8):
    """A sphere on its legs: a belt with a walk, a ladder over its back, a valve on top."""
    c = z + R * 1.28
    n, m = k.by(16, 8, 6), k.by(8, 5, 3)
    with kept(k):
        k.lathe([(R * math.sin(PI * i / m), c - R * math.cos(PI * i / m)) for i in range(m + 1)], n, STONE, (x, y))
    for i in range(k.by(legs, 4, 0)):
        a = TAU * (i + .5) / k.by(legs, 4, 1)
        X, Y = x + R * .97 * math.cos(a), y + R * .97 * math.sin(a)
        k.box(X - .3, X + .3, Y - .3, Y + .3, z - .1, c, TRIM)
        less(k, 0, 1)
        if k.near:
            b = a + TAU / legs
            k.bar((X, Y, z + .4), (x + R * .97 * math.cos(b), y + R * .97 * math.sin(b), c - R * .3), .16, .16, TRIM)
            less(k, 0, 1)
    if k.near:
        k.hoop([(R * .98, c - .2), (R + 1.2, c - .2), (R + 1.2, c + .05), (R * .98, c + .05)], n, TRIM, (x, y))
        a = r.uniform(0, TAU)
        p = [(x + (R + .25) * math.sin(t) * math.cos(a), y + (R + .25) * math.sin(t) * math.sin(a), c + (R + .25) * math.cos(t)) for t in (1.5, 1.1, .7, .3, 0)]
        for u, v in zip(p, p[1:]):
            k.bar(u, v, 1.0, .25, TRIM)
            less(k, 0, 1)
        drum_(k, x, y, [(.9, c + R - .3), (.9, c + R + 1.4)], 6, HULL, TRIM)
        lamp(k, x, y, c + R + 1.8, .22, 9)


def column(k, x, y, z, R, h, r):
    """A column where things part from one another: thicker below, collars with a walk, a pipe down its back."""
    n = k.by(10, 6, 4)
    with kept(k):
        k.lathe([(R * 1.25, z - .1), (R * 1.25, z + h * .24), (R, z + h * .28), (R, z + h * .95), (R * .4, z + h)], n, [PLATES, TRIM, STONE, STONE], (x, y), top=TRIM, flags=(1,))
        less(k, -2)
    if not k.near:
        return
    for i in range(max(2, int(h / 8))):
        u = z + h * .3 + 7 * i
        if u < z + h * .93:
            a = r.uniform(0, TAU)
            drum_(k, x, y, [(R + 1.0, u), (R + 1.0, u + .25)], 8, TRIM, ROOF)
            k.hoop([(R + .92, u + 1.1), (R + 1.02, u + 1.1), (R + 1.02, u + 1.22), (R + .92, u + 1.22)], 6, HULL, (x, y))
            if i % 2 == 0:
                lamp(k, x + (R + .9) * math.cos(a), y + (R + .9) * math.sin(a), u + .6, .18, (WARM, FLOOD)[i % 4 == 0])
    a = r.uniform(0, TAU)
    c, s_ = math.cos(a), math.sin(a)
    rod(k, [(x + R * .5 * c, y + R * .5 * s_, z + h * .97), (x + (R + .9) * c, y + (R + .9) * s_, z + h * .97), (x + (R + 1.5) * c, y + (R + 1.5) * s_, z)], min(.45, R * .35), TRIM, 5)


def rack(k, a, b, w, z, h, r, tiers=2, pipes=5, which=None):
    """Pipes side by side on frames, storey over storey, from a to b along x or y."""
    v = abs(b[0] - a[0]) > abs(b[1] - a[1])
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, 0 if v else PI / 2):
        for i in range(max(2, round(l / k.by(8, 16, 99))) + 1):
            x = lerp(.5, l - .5, i / max(2, round(l / k.by(8, 16, 99))))
            for m in (-1, 1):
                k.box(x - .25, x + .25, m * w / 2 - .25, m * w / 2 + .25, z - .1, z + h + .5, TRIM)
                less(k, 0)
            for t in range(tiers):
                y = z + h * (1 - .42 * t)
                k.box(x - .2, x + .2, -w / 2, w / 2, y - .5, y - .05, TRIM)
        for t in range(tiers):
            y, u = z + h * (1 - .42 * t), -w / 2 + .6
            for j in range(k.by(pipes, 2, 0)):
                R = r.choice((.28, .4, .4, .62, .8)) if k.near else .8
                if u + 2 * R > w / 2 - .2:
                    break
                e0, e1 = r.choice((0, 0, .12, .3)) * l, l * r.choice((1, 1, .85, .7))
                rod(k, [(e0, u + R, y - 2.6), (e0, u + R, y + R), (e1, u + R, y + R), (e1, u + R, y - 2.6)] if k.near else [(0, u + R, y + R), (l, u + R, y + R)], R, r.choice((STONE, TRIM, STONE, HULL, SHELL)) if t == 0 else TRIM, k.by(6, 4, 3))
                u += 2 * R + .35
        if which is not None:
            line(k, [(.5, -w / 2 - .3, z + h - .3), (l - .5, -w / 2 - .3, z + h - .3)], k.by(.08, .2, .3), which)


def bund(k, q, z, h=1.6):
    """The kerb of a basin, a step in one corner."""
    x0, x1, y0, y1 = q
    for a in ((x0, x1, y0, y0 + .7), (x0, x1, y1 - .7, y1), (x0, x0 + .7, y0 + .7, y1 - .7), (x1 - .7, x1, y0 + .7, y1 - .7)):
        stand(k, *a, z, z + h, STONE)


def flame(k, x, y, z, R, h, which=AMBER):
    """What burns at a mouth."""
    k.lathe([(R * .5, z), (R, z + h * .3), (0, z + h)], k.by(6, 5, 4), TRIM, (x + .1, y))
    lit(k, which)


def cuves(k, p, s):
    """Where all is kept and parted: spheres on legs, tanks of every size in their basins, columns with their collars, pipes on
    racks between; over it a flare."""
    r, z = random.Random(s * 7 + 107), 31
    T = [(-37, -37, 13, 15, 0), (-12.5, -42, 8.2, 20, 1), (-13, -23, 7.2, 11, 2), (34, 33, 16.5, 14, 2), (12, 41.5, 7.6, 23, 1), (11, 23, 6.8, 13, 0), (-34, -15, 6.0, 9, 1)]
    B = [(17.5, -40, 8.8), (39, -40, 9.6), (39, -18, 8.2)]
    if k.far:
        with k.heap("body"):
            afar(k, 80, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i, (x, y, R, h, _) in enumerate(T[:5]):
                lump(k, ring(x, y, R, 6), z, ring(x, y, R, 6), z + h, STONE, (ROOF, STONE, ROOF, TRIM, SHELL)[i])
            for x, y, R in B:
                hull(k, [at_z(ring(x, y, R * .5, 5), z), at_z(ring(x, y, R * 1.05, 5), z + R * 1.25), at_z(ring(x, y, R * .45, 5), z + R * 2.2)], STONE)
                less(k, -2)
            stand(k, -43.5, -38, 19, 25, z, z + 40, PLATES)
            stand(k, 46.6, 49.4, 5, 8, z, 74, TRIM)
            flame(k, 48, 6.5, 74, 2.4, 5)
        return
    ground(k, r, 80, z, files=.08)
    with laid(k):
        for q in ((-51, -23.4, -51, -22), (-22, -4, -51, -14.5), (6, 51, -51, -8), (3, 51, 14, 51), (-51, -24, -21, -7)):
            bund(k, q, z, 1.8)
        for x, y, R, h, lid in T:
            tank_(k, x, y, z, R, h, r, lid, (STONE, PLATES, SHELL)[int(R * 3) % 3])
        for x, y, R in B:
            ball_(k, x, y, z, R, r)
        rack(k, (-51, -2.5), (51, -2.5), 7, z, 11, r, 3, 7, AMBER)
        rack(k, (0.2, -50), (0.2, 50), 5.4, z, 15.5, r, 2, 6)
        rack(k, (-50, 11), (-4, 11), 4.4, z, 8, r, 2, 5)
        # The columns, a furnace beneath them.
        deckmass(k, (-51, -5, 17, 51), z, 36, r, .8, grain=.7)
        for x, y, R, h in ((-45, 23, 2.3, 41), (-37.5, 22, 1.5, 33), (-31, 24, 2.7, 28), (-22, 22.5, 1.3, 37), (-45, 34, 1.7, 25), (-14, 24, 2.0, 22)):
            column(k, x, y, 36, R, h, r)
        for i, (x, y) in enumerate(((-37, 43), (-22, 43))):
            hull(k, [at_z(soft(x, y, 13, 11, 2, 1), 35.9), at_z(soft(x, y, 13, 11, 2, 1), 44), at_z(soft(x, y, 5, 4, .8, 1), 50)], [PLATES, STONE], TRIM, TRIM)
            less(k, -2)
            bay(k, (x - 4, y - 5.6), (x + 4, y - 5.6), 37, 3.6, r, i, .1)
            chimney(k, x, y, 49.6, 1.5, 21 + 5 * i, r)
        for x, y, R, l in ((-10, 35, 1.9, 9), (-10, 41, 1.9, 9), (-10, 47, 1.9, 9), (31, 11, 1.7, 12), (17, 11, 1.7, 12)):
            # Drums that lie on saddles.
            k.pipe([(x - l / 2, y, (36 if x < 0 else z) + R + 1), (x + l / 2, y, (36 if x < 0 else z) + R + 1)], R, k.by(10, 6, 4), SHELL)
            for e in (-.3, .3) if k.near else ():
                stand(k, x + e * l - .4, x + e * l + .4, y - R * .8, y + R * .8, 36 if x < 0 else z, (36 if x < 0 else z) + 1.6, TRIM)
        # The flare.
        if k.near:
            for i in range(3):
                a = TAU * i / 3
                k.bar((48 + 2.6 * math.cos(a), 6.5 + 2.6 * math.sin(a), z), (48 + .5 * math.cos(a), 6.5 + .5 * math.sin(a), 73), .3, .3, TRIM)
            for i in range(7):
                t = i / 7
                k.lathe([(2.7 * (1 - t) + .6, z + 42 * t), (2.7 * (1 - t) + .6, z + 42 * t + .3)], 3, TRIM, (48, 6.5))
        k.pipe([(48, 6.5, z), (48, 6.5, 74)], .7, k.by(6, 4, 3), STONE)
        flame(k, 48, 6.5, 73.8, 1.7, 5.6)
        for x, y, a in ((3.6, -12, .4), (-49, 14.4, 2.4), (49.5, 12, -1.0)):
            glare(k, x, y, z, a, 3.4, 1.8, FLOOD, 17)
        if k.near:
            machined(k, (8, 49, -49, -10), z, r, 1.7, .5, .7)
            for i, (x, y, R, h, _) in enumerate(T):
                # From each tank to the racks: a main, a valve.
                t = max(-49, min(49, x + 1.5 * (i % 3 - 1)))
                e = -6.4 if y < 0 else 1.6
                d = R if y < 0 else -R
                rod(k, [(t, y + d * .9, z + 1.3), (t, e, z + 1.3), (t, e, z + 7)], .42, r.choice((STONE, TRIM, HULL)), 5)
                k.box(t - .8, t + .8, (y + d + e) / 2 - .6, (y + d + e) / 2 + .6, z + .4, z + 2.4, HULL)


# ---- Words: the old town ----

def tidy(o, least=1.2):
    """An outline without its shortest sides."""
    out = []
    for p in o:
        if not out or math.dist(p, out[-1]) > least:
            out.append(p)
    while len(out) > 2 and math.dist(out[0], out[-1]) <= least:
        out.pop()
    return out if len(out) > 2 else []


def area_(o):
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(o, o[1:] + o[:1])) / 2


def middle(o):
    return sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)


def holds_(o, x, y):
    """Whether a place is inside a convex outline."""
    return all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0 for a, b in zip(o, o[1:] + o[:1]))


def less_(o, d):
    """A convex outline drawn in by d metres, however small it is."""
    g = grown(o, -d)
    if all((a[0] - b[0]) * (c[0] - e[0]) + (a[1] - b[1]) * (c[1] - e[1]) > 0 for a, b, c, e in zip(o, o[1:] + o[:1], g, g[1:] + g[:1])):
        return g
    x, y = middle(o)
    return [(lerp(x, p[0], .7), lerp(y, p[1], .7)) for p in o]


def halves(o, p, n, g=0.0):
    """A convex outline parted by a line through p (n: the way it looks), a way of g metres left between."""
    def side(s):
        out, d = [], [((x - p[0]) * n[0] + (y - p[1]) * n[1]) * s - g / 2 for x, y in o]
        for i in range(len(o)):
            j = (i + 1) % len(o)
            if d[i] >= 0:
                out.append(o[i])
            if d[i] * d[j] < 0:
                t = d[i] / (d[i] - d[j])
                out.append((lerp(o[i][0], o[j][0], t), lerp(o[i][1], o[j][1], t)))
        return out if len(out) > 2 else []
    return side(-1), side(1)


def drawn(o, d):
    """A convex outline drawn in by d metres, exactly: its short sides go as they must."""
    g = o
    for j in range(len(o)):
        a, b = o[j], o[(j + 1) % len(o)]
        l = math.dist(a, b)
        if l > .01 and g:
            g = halves(g, spot(o, j, .5, -d), ((a[1] - b[1]) / l, (b[0] - a[0]) / l))[1]
    return tidy(g, .8) if g else []


def lots(o, room, r, least, ways, skew=.3, d=0):
    """A piece of town cut and cut again, never square: (ground, what is left of it between its alleys), one to a house."""
    best = (0, 1, 0, 0, 0)
    for a, b in zip(o, o[1:] + o[:1]):
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        u = [x * math.cos(t) + y * math.sin(t) for x, y in o]
        w = [y * math.cos(t) - x * math.sin(t) for x, y in o]
        if max(u) - min(u) > best[0]:
            best = (max(u) - min(u), max(w) - min(w), t, lerp(min(u), max(u), r.uniform(.40, .60)), (min(w) + max(w)) / 2)
    l, w, t, u, m = best
    if area_(o) < least * r.uniform(.8, 1.7) and l < 2.4 * w or l < 6:
        return [(o, tidy(room, 1.5))]
    p = (u * math.cos(t) - m * math.sin(t), u * math.sin(t) + m * math.cos(t))
    t += r.uniform(-skew, skew)
    n, g = (math.cos(t), math.sin(t)), ways[min(d, len(ways) - 1)] * r.uniform(.75, 1.25)
    out = []
    for a, b in zip(halves(o, p, n), halves(room, p, n, g) if room else ([], [])):
        if len(a) > 2:
            out += lots(a, b, r, least, ways, skew, d + 1)
    return out


def pane(k, o, j, f, z, w, h, mat=LAMP, d=.06):
    """A window, or a door: one face on side j of a house."""
    l = math.dist(o[j], o[(j + 1) % len(o)])
    a, b = spot(o, j, f - w / 2 / l, d), spot(o, j, f + w / 2 / l, d)
    raw(k, [(*a, z), (*b, z), (*b, z + h), (*a, z + h)], [((0, 1, 2, 3), mat, 0, None)])


def lean(k, o, z, rise, way, mat, out=.45, thick=.28):
    """A roof in one slope: a sheet that oversteps its walls. Gives back how high it is over any place."""
    x, y = middle(o)
    R = max(math.dist((x, y), p) for p in o)
    up = lambda q: z + rise * (.5 + .5 * ((q[0] - x) * way[0] + (q[1] - y) * way[1]) / R)
    g = grown(o, out)
    hull(k, [[(*q, up(q) + .05) for q in g], [(*q, up(q) + .05 + thick) for q in g]], TRIM, mat, TRIM)
    if not k.near:
        less(k, -2)
    return up


def gable(k, o, z, rise, mat, wall, out=.5):
    """Two slopes on a house of four sides, its ridge along the longer way."""
    if math.dist(o[0], o[1]) < math.dist(o[1], o[2]):
        o = o[1:] + o[:1]
    g = [spot(o, 0, -.06, out), spot(o, 0, 1.06, out), spot(o, 2, -.06, out), spot(o, 2, 1.06, out)]
    m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + rise)
    v = [(*q, z - .12) for q in g] + [m(g[1], g[2]), m(g[3], g[0])]
    raw(k, v, [((0, 1, 4, 5), mat, 0, None), ((2, 3, 5, 4), mat, 0, None), ((1, 2, 4), wall, 0, None), ((3, 0, 5), wall, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])


def hip(k, o, z, rise, mat, out=.7, cap=False):
    """A roof that climbs from all its sides to one point; cap: a lantern on it."""
    x, y = middle(o)
    g = grown(o, out)
    n, t = len(g), .22 if cap else 0
    v = [(*q, z - .1) for q in g] + ([(lerp(x, q[0], t), lerp(y, q[1], t), lerp(z + rise, z, t)) for q in g] if cap else [(x, y, z + rise)])
    raw(k, v, [((j, (j + 1) % n, *((n + (j + 1) % n, n + j) if cap else (n,))), mat, 0, None) for j in range(n)] + [(tuple(reversed(range(n))), TRIM, 0, None)])
    if cap:
        c = [(lerp(x, q[0], t * .8), lerp(y, q[1], t * .8)) for q in g]
        h = lerp(z + rise, z, t)
        for a, b in zip(c, c[1:] + c[:1]):
            raw(k, [(*a, h - .3), (*b, h - .3), (*b, h + 1.0), (*a, h + 1.0)], [((0, 1, 2, 3), LAMP, 0, None)])
        hull(k, [at_z(grown(c, .3), h + 1.0), at_z(less_(c, .5), h + 1.7)], TRIM)


def butt(k, x, y, z, r):
    """A water butt on a roof, on its stand."""
    R, h = r.uniform(.7, 1.2), r.uniform(1.4, 2.4)
    stand(k, x - R * .7, x + R * .7, y - R * .7, y + R * .7, z, z + .6, TRIM)
    drum_(k, x, y, [(R, z + .55), (R, z + .6 + h), (0, z + .9 + h)], 7, [r.choice((HULL, STONE, SHELL)), TRIM])


def washing(k, a, b, r):
    """A line between two poles, what hangs on it."""
    a, b = Vector(a), Vector(b)
    k.bar(a, b, .05, .05, TRIM)
    less(k, 0, 1)
    l = (b - a).length
    u = (b - a) / l
    t = .6
    while t < l - 1.4:
        w, h = r.uniform(.7, 1.5), r.uniform(.8, 1.7)
        if r.random() < .8:
            p, q, m = a + u * t, a + u * (t + w), r.choice((HULL, STONE, STONE, DECK, HULL))
            v = [(p.x, p.y, p.z - h), (q.x, q.y, q.z - h * r.uniform(.85, 1)), tuple(q), tuple(p)]
            raw(k, v, [((0, 1, 2, 3), m, 0, None)])
            raw(k, v, [((3, 2, 1, 0), m, 0, None)])
        t += w + r.uniform(.1, .6)


def hovel(k, o, z0, floors, r):
    """A house of the old town: plates of any age, a storey pushed out over the alley, a roof of its own kind; windows few and
    warm, what people have put on it since. Gives back the height of its terrace, if it has one."""
    q = random.Random(int(r.random() * 1e9))
    wall = q.choice((PLATES, STONE, SHELL, PLATES, DECK, STONE, MACHINE, PIERS))
    skin_ = q.choice((SHELL, SHELL, ROOF, TRIM, PLATES, STONE, MACHINE, DECK))
    z1 = z0 + 3.0 * floors + q.uniform(-.3, .5)
    a = q.uniform(0, TAU)
    way = (math.cos(a), math.sin(a))
    kind = q.random()
    kind = 0 if kind < .40 else 1 if kind < .68 and len(o) == 4 else 2
    if not k.near:
        # (All in one: walls, and a roof with its slope.)
        x, y = middle(o)
        up = [z1 + (1.6 * ((p[0] - x) * way[0] + (p[1] - y) * way[1]) / 5 if kind == 0 else 0) for p in o]
        if kind == 1:
            hull(k, [at_z(o, z0 - 4), at_z(o, z1)], wall, ROOF, TRIM)
            less(k, -1, -2)
            gable(k, o, z1, 2.4, skin_, wall)
            return less(k, -1)
        hull(k, [at_z(o, z0 - 4), [(*p, h) for p, h in zip(o, up)]], wall, skin_, TRIM)
        return less(k, -2)
    jet = floors > 1 and q.random() < .45
    if jet:
        m = z1 - 3.1 * q.choice((1, floors - 1))
        hull(k, [at_z(o, z0 - .3), at_z(o, m + .1)], wall, ROOF, TRIM)
        less(k, -1, -2)
        wall = q.choice((SHELL, PLATES, STONE, wall))
        o = grown(o, q.uniform(.3, .6))
        body_ = [at_z(o, m)]
    else:
        body_ = [at_z(o, z0 - .3)]
    if kind == 0:
        up = lean(k, o, z1, q.uniform(1.2, 3.0), way, skin_, q.uniform(.2, .7))
        hull(k, body_ + [[(*p, up(p) + .1) for p in o]], wall, TRIM, TRIM)
        less(k, -1, *(() if jet else (-2,)))
    elif kind == 1:
        hull(k, body_ + [at_z(o, z1)], wall, TRIM, TRIM)
        less(k, -1, *(() if jet else (-2,)))
        gable(k, o, z1, q.uniform(1.6, 3.4), skin_, wall)
    else:
        i = less_(o, .3)
        hull(k, body_ + [at_z(o, z1 + .9), at_z(i, z1 + .9), at_z(i, z1)], [wall, TRIM, wall], skin_ if skin_ != TRIM else ROOF, TRIM)
        less(k, *(() if jet else (-2,)))
    n = len(o)
    for j in range(n):
        l = math.dist(o[j], o[(j + 1) % n])
        if l < 2.6:
            continue
        for e in range(floors):
            for f in ((.3, .72) if l > 6 else (.5,)):
                if q.random() < .55:
                    pane(k, o, j, f + q.uniform(-.08, .08), z1 - 3.0 * (floors - e) + 1.1, q.uniform(.7, 1.3), q.uniform(.9, 1.3), LAMP if q.random() < .42 else TRIM)
        if q.random() < .4:
            pane(k, o, j, q.uniform(.35, .65), z0 + .02, 1.1, 2.1, TRIM, .09)
        if q.random() < .22:
            # A box on the wall: what cools it, or a cupboard.
            with k.wall(o[j], o[(j + 1) % n]):
                u, h = q.uniform(.6, l - 1.6), z1 - q.uniform(1.6, 2.6)
                k.box(u, u + q.uniform(.8, 1.6), h, h + q.uniform(.7, 1.3), -.06, q.uniform(.5, .9), q.choice((MACHINE, HULL, TRIM)))
                less(k, 0)
    x, y = middle(o)
    if kind != 2:
        if q.random() < .6:
            u = spot(o, q.randrange(n), .5, -1.1)
            k.box(u[0] - .28, u[0] + .28, u[1] - .28, u[1] + .28, z1 - .5, z1 + q.uniform(2.4, 4.4), q.choice((TRIM, STONE)))
            less(k, 0)
        return None
    c = q.random()
    if c < .40:
        butt(k, x + q.uniform(-1, 1), y + q.uniform(-1, 1), z1, q)
    elif c < .70:
        # A hut more, on the roof.
        u = [(lerp(x, p[0], .52), lerp(y, p[1], .52)) for p in o]
        g = lean(k, u, z1 + 2.1, .7, way, q.choice((SHELL, HULL, STONE, TRIM)), .3, .15)
        hull(k, [at_z(u, z1 - .05), [(*p, g(p) + .08) for p in u]], q.choice((SHELL, PLATES, MACHINE)), TRIM, TRIM)
        less(k, -1, -2)
        pane(k, u, 0, .5, z1 + .5, .9, 1.1)
    else:
        a, b = spot(o, 0, .1, -.6), spot(o, 2 % n, .3, -.6)
        for p in (a, b):
            k.box(p[0] - .05, p[0] + .05, p[1] - .05, p[1] + .05, z1, z1 + 2.5, TRIM)
            less(k, 0, 1)
        if math.dist(a, b) > 2:
            washing(k, (*a, z1 + 2.4), (*b, z1 + 2.4), q)
    return z1


def vieux1(k, p, s):
    """The first people here had only plates and a rock: a hill of small houses put up one on the back of another, crooked alleys
    between, one long stair to the top, tiny courts, a water tower."""
    r, z = random.Random(s * 11 + 109), 20
    H = lambda x, y: 24 + 27 * math.exp(-((x - 9) ** 2 + (y - 8) ** 2) / 1500) + 7 * math.exp(-((x + 36) ** 2 + (y + 30) ** 2) / 300) + 1.5 * math.sin(x * .13 + y * .07)
    o = rect(-50.6, 50.6, -50.6, 50.6)
    if k.far:
        with k.heap("body"):
            afar(k, 75, rect(-51, 51, -51, 51), 30, DECK)
        with laid(k):
            lump(k, ring(9, 8, 40, 6, .3), 30, ring(9, 8, 22, 6, .3), 43, DECK, STONE)
            for i, (x, y, w, d, a) in enumerate(((10, 10, 15, 13, .3), (-8, 16, 13, 13, .9), (24, -3, 13, 15, .2), (22, 25, 15, 12, 1.2), (3, -12, 17, 12, .5), (-36, -31, 20, 18, .1), (40, -38, 17, 16, .15), (-38, 36, 18, 19, .1), (38, 40, 20, 15, .1), (6, -40, 20, 14, .1), (-38, 4, 15, 20, .1), (-14, 40, 17, 14, .2), (43, 6, 12, 19, .05), (-16, -14, 13, 15, .6), (-14, -40, 14, 15, .1), (20, 44, 12, 12, .1))):
                c, h = turned(rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2), a, (x, y)), H(x, y) + (11 if i < 5 else 7)
                hull(k, [at_z(c, 28), [(*q, h + (2.6 if (j + i) % 4 < 2 else -1)) for j, q in enumerate(c)]], (PLATES, STONE, DECK)[i % 3], (SHELL, ROOF, STONE, TRIM, DECK)[i % 5], TRIM)
                less(k, -2)
            with kept(k):
                lump(k, ring(12, 14, 3.7, 4), 56, ring(12, 14, 3, 4), 72, TRIM, TRIM)
        return
    ground(k, r, 75, z, wall=STONE, files=.10)
    with laid(k):
        # The long stair goes up across it all; the rest of the town is cut on both sides.
        c, n = (4, 3), (math.cos(1.9), math.sin(1.9))
        cells = []
        for a, b in zip(halves(o, c, n, 3.4), halves(o, c, n, 3.8)):
            cells += lots(a, b, r, 80 if k.near else 104, (2.4, 2.2, 1.7, 1.4, 1.0, .5), .34)
        if not k.near:
            # (The hill under them, plain.)
            m = 9
            at = [lerp(-50.6, 50.6, i / (m - 1)) for i in range(m)]
            with kept(k):
                raw(k, [(x, y, H(x, y) - 1.2) for y in at for x in at], [((j * m + i, j * m + i + 1, j * m + m + i + 1, j * m + m + i), DECK, 0, None) for j in range(m - 1) for i in range(m - 1)])
        flat = []
        for g, room in cells:
            x, y = middle(g)
            lev = z + 3.0 * round((H(x, y) - z) / 3.0) + r.uniform(0, .5)
            if k.near:
                hull(k, [at_z(g, z - .5), at_z(g, lev)], DECK, r.choice((DECK, DECK, ROOF)), TRIM)
                less(k, -2)
            q = r.random()
            if len(room) < 3 or area_(room) < 9 or q < .05:
                if k.near:
                    # A court: a light, a butt, a tree that found its way.
                    lamp(k, x, y, lev + 2.6, .2, WARM)
                    k.box(x - .06, x + .06, y - .06, y + .06, lev, lev + 2.5, TRIM)
                    if area_(g) > 40:
                        bush(k, x + 1.6, y + 1, lev, r.uniform(3.5, 5.5), r, 0, True)
                        butt(k, x - 1.8, y - 1.2, lev, r)
                continue
            with one(k):
                top = hovel(k, room, lev, r.choice((1, 2, 2, 2, 3, 3, 4)), r)
            if top:
                flat.append((x, y, top))
        # The stair, its treads; houses stand astride it here and there.
        d = (-n[1], n[0])
        ends = [t for t in range(-60, 61) if abs(c[0] + d[0] * t) < 50 and abs(c[1] + d[1] * t) < 50]
        m = k.by(64, 24, 0)
        for i in range(m):
            t0, t1 = lerp(ends[0], ends[-1], i / m), lerp(ends[0], ends[-1], (i + 1) / m)
            x, y = c[0] + d[0] * (t0 + t1) / 2, c[1] + d[1] * (t0 + t1) / 2
            with k.at(x, y, 0, math.atan2(d[1], d[0])):
                stand(k, -(t1 - t0) / 2, (t1 - t0) / 2, -1.75, 1.75, z, H(x, y) - .6, DECK)
                if k.near and i % 7 == 3:
                    for e in (-1.6, 1.6):
                        k.box(-.07, .07, e - .07, e + .07, H(x, y) - .7, H(x, y) + 2.4, TRIM)
                    lamp(k, 0, 1.6 if i % 2 else -1.6, H(x, y) + 2.5, .22, WARM)
        for t in (-37, -16, 21) if k.near else ():
            x, y = c[0] + d[0] * t, c[1] + d[1] * t
            h = H(x, y) + 3.2
            u = turned(rect(x - 2.6, x + 2.6, y - 3.4, y + 3.4), math.atan2(d[1], d[0]), (x, y))
            g = lean(k, u, h + 3.2, 1.4, n, SHELL, .4)
            hull(k, [at_z(u, h), [(*p, g(p) + .1) for p in u]], r.choice((STONE, SHELL)), TRIM, TRIM)
            for j in (1, 3):
                pane(k, u, j, .5, h + 1, 1.4, 1.2)
        # The water tower, and thin things over the roofs.
        x, y = 12, 14
        for i in range(k.by(6, 4, 0)):
            a = TAU * i / k.by(6, 4, 1)
            k.bar((x + 3.4 * math.cos(a), y + 3.4 * math.sin(a), 44), (x + 2.6 * math.cos(a), y + 2.6 * math.sin(a), 65), .35, .35, TRIM)
        with kept(k):
            drum_(k, x, y, [(3.0, 64), (3.7, 65), (3.7, 70), (.3, 72.4)], k.by(14, 8, 5), [TRIM, SHELL, TRIM], TRIM)
        if not k.near:
            return
        k.hoop([(3.6, 64.8), (4.7, 64.8), (4.7, 65.0), (3.6, 65.0)], 14, TRIM, (x, y))
        lamp(k, x, y, 73, .25, 9)
        r.shuffle(flat)
        for x, y, h in [q for q in flat if q[2] < 43][:9]:
            mast_(k, x + 1.4, y - 1.2, h, r.uniform(4, 6), r, 1, False)
        for a, b in zip(flat[14:34:2], flat[15:34:2]):
            # Wires from roof to roof.
            if math.dist(a[:2], b[:2]) < 40:
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + 1.0)
                rod(k, [(a[0], a[1], a[2] + 3), m, (b[0], b[1], b[2] + 3)], .05, TRIM, 3)


def cloth(k, a, b, z, deep, drop, r, mats=(HULL, STONE), back=.1):
    """An awning over the side from a to b, in stripes, on two sticks."""
    l = math.dist(a, b)
    n = k.by(max(2, min(3, int(l / 1.8))), 1, 1)
    with k.wall(a, b):
        for i in range(n):
            x0, x1 = l * i / n, l * (i + 1) / n
            v = [(x0, z, -back), (x1, z, -back), (x1, z - drop, deep), (x0, z - drop, deep), (x1, z - drop - .45, deep + .02), (x0, z - drop - .45, deep + .02)]
            m = mats[i % len(mats)]
            raw(k, v, [((3, 2, 1, 0), m, 0, None)] + ([((5, 4, 2, 3), m, 0, None)] if k.near else []))
        if k.near:
            raw(k, [(0, z - .02, -back), (l, z - .02, -back), (l, z - drop - .02, deep), (0, z - drop - .02, deep)], [((0, 1, 2, 3), TRIM, 0, None)])
        for x in (.15, l - .15) if k.near else ():
            k.box(x - .06, x + .06, z - drop - 3.4, z - drop, deep - .2, deep - .08, TRIM)
            less(k, 0, 2, 4)


def stall_(k, o, z, r):
    """A lot of the market: a low house whose sides are open shops, lit; over them awnings on some, a small roof on top."""
    q = random.Random(int(r.random() * 1e9))
    h, n = q.choice((3.4, 3.8, 4.4, 6.4)), len(o)
    wall = q.choice((PLATES, STONE, SHELL, DECK, MACHINE))
    top = q.choice((SHELL, STONE, HULL, TRIM, ROOF, PLATES, DECK, SHELL))
    hull(k, [at_z(o, z - 1.5), at_z(o, z + h)], wall, ROOF, TRIM)
    less(k, -1, -2)
    c = q.random()
    if c < .30 and n == 4:
        gable(k, o, z + h, q.uniform(1.8, 3.2), top, wall, .6)
    elif c < .75:
        hip(k, o, z + h, q.uniform(1.6, 3.6), top, .7, k.near and q.random() < .4)
    else:
        lean(k, o, z + h, q.uniform(.8, 1.8), (math.cos(c * 60), math.sin(c * 60)), top, .6)
        if k.near and q.random() < .6:
            butt(k, *middle(o), z + h + 1.0, q)
    for j in range(n):
        l = math.dist(o[j], o[(j + 1) % n])
        if l < 3:
            continue
        a, b = spot(o, j, .5 / l, .08), spot(o, j, 1 - .5 / l, .08)
        if q.random() < .58:
            with k.wall(a, b):
                sheet(k, (0, z + .9, 0), (l - 1, 0, 0), (0, 1.9, 0), STALL, q.randrange(8), (l - 1, 1.9))
                if k.near:
                    # The counter and what lies on it.
                    k.box(0, l - 1, z - .1, z + .9, -.1, .7, q.choice((TRIM, STONE, HULL)))
                    less(k, 0, 2, 4)
                    u = q.uniform(.1, .5)
                    while u < l - 2:
                        w = q.uniform(.7, 2.2)
                        if q.random() < .45:
                            k.box(u, min(u + w, l - 1.1), z + .88, z + q.uniform(1.1, 1.6), .05, .6, q.choice((HULL, STONE, SHELL, HULL, MACHINE)))
                            less(k, 0, 2)
                        u += w + q.uniform(.1, .6)
            if q.random() < .5:
                cloth(k, spot(o, j, .2 / l, .02), spot(o, j, 1 - .2 / l, .02), z + 3.25, q.uniform(1.3, 2.1), q.uniform(.4, .8), q, q.choice(((HULL, STONE), (STONE, SHELL), (HULL, DECK), (DECK, STONE), (HULL,))))
        elif k.near:
            pane(k, o, j, .4, z + .02, 1.1, 2.1, TRIM, .08)
            if h > 5:
                pane(k, o, j, .6, z + 4, 1.2, 1.2)


def vieux2(k, p, s):
    """The market: little roofs and awnings over a web of alleys that all lead to one small square, an old hall of columns in it,
    lamps strung from house to house."""
    r, z = random.Random(s * 13 + 113), 36
    hx, hy, ht = -5, 5, .28
    if k.far:
        with k.heap("body"):
            afar(k, 65, rect(-51, 51, -51, 51), z, STONE, DECK)
        with laid(k):
            with k.at(hx, hy, 0, ht):
                lump(k, rect(-14, 14, -8, 8), z, rect(-14, 14, -8, 8), 45, STONE, SHELL)
                lump(k, rect(-11, 11, -4, 4), 46, rect(-10, 10, -1, 1), 54, SHELL, TRIM)
                lump(k, square_(1.6), 50, square_(1), 59.5, TRIM, TRIM)
            for i, (x, y, w, d) in enumerate(((-41, -40, 15, 18), (-22, -40, 16, 17), (-3, -39, 15, 20), (18, -41, 20, 15), (41, -38, 16, 20), (-40, -18, 18, 17), (28, -18, 17, 20), (43, -8, 13, 24), (-41, 5, 16, 18), (-37, 28, 24, 17), (-14, 39, 17, 20), (8, 38, 18, 19), (30, 16, 19, 22), (31, 41, 22, 16), (-40, 45, 14, 10))):
                c = turned(rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2), (.1, -.08, .06, -.03)[i % 4], (x, y))
                hull(k, [at_z(c, z - 1), [(*q, 41 + 2 * (i % 3) + (2 if (j + i) % 4 < 2 else -1.5)) for j, q in enumerate(c)]], STONE, (SHELL, HULL, STONE, ROOF, DECK, SHELL, PLATES)[i % 7], TRIM)
                less(k, -2)
        return
    ground(k, r, 65, z - 2, wall=STONE, files=.16)
    o = rect(-50.6, 50.6, -50.6, 50.6)
    sq = turned(rect(hx - 20, hx + 20, hy - 15, hy + 15), ht, (hx, hy))
    with laid(k):
        cells = lots(o, less_(o, .6), r, 86 if k.near else 130, (3.6, 3.4, 3.2, 3.0, 2.8, 2.4), .34)
        if not k.near:
            with kept(k):
                raw(k, at_z(o, z), [((0, 1, 2, 3), DECK, 0, None)])
        roofs = []
        for g, room in cells:
            x, y = middle(g)
            lev = z + (r.choice((0, 0, .35, .7)) if not holds_(sq, x, y) else .15)
            if k.near:
                hull(k, [at_z(g, z - 2.2), at_z(g, lev)], DECK, r.choice((DECK, DECK, STONE)), TRIM)
                less(k, -2)
            if len(room) < 3 or area_(room) < 8 or any(holds_(sq, *q) for q in room + [middle(room)]):
                continue
            with one(k):
                stall_(k, room, lev, r)
            roofs.append((x, y, lev))
        # The hall: columns, a lit floor behind them, two roofs one over the other, a lantern on the ridge.
        with k.at(hx, hy, 0, ht), kept(k):
            h = z + .7
            stand(k, -14.6, 14.6, -8.6, 8.6, z - 1, h + .5, DECK, STONE)
            stand(k, -10.6, 10.6, -4.6, 4.6, h, h + 8, PLATES, TRIM)
            for a, b in sides((-10.7, 10.7, -4.7, 4.7)):
                l = math.dist(a, b)
                with k.wall(a, b):
                    sheet(k, (.6, h + .6, .02), (l - 1.2, 0, 0), (0, 4.6, 0), STALL, HALL + 1, (l - 1.2, 4.6))
            for i in range(k.by(9, 4, 0)):
                x = lerp(-13.4, 13.4, i / k.by(8, 3, 1))
                for y in (-7.6, 7.6):
                    stand(k, x - .45, x + .45, y - .45, y + .45, h + .4, h + 6.4, STONE)
                    if k.near:
                        k.bar((x, y, h + 4.4), (x, y * .72, h + 6.6), .3, .3, TRIM)
            for y in (-3.8, 0, 3.8) if k.near else ():
                for x in (-13.4, 13.4):
                    stand(k, x - .45, x + .45, y - .45, y + .45, h + .4, h + 6.4, STONE)
            q = rect(-14.6, 14.6, -8.6, 8.6)
            hull(k, [at_z(q, h + 6.2), at_z(q, h + 6.8), at_z(rect(-11.4, 11.4, -4.9, 4.9), h + 10.4)], [TRIM, SHELL], TRIM, TRIM)
            stand(k, -11, 11, -4.5, 4.5, h + 10.2, h + 12.6, TRIM)
            for a, b in sides((-11.1, 11.1, -4.6, 4.6)):
                l = math.dist(a, b)
                with k.wall(a, b):
                    sheet(k, (.4, h + 10.6, .02), (l - .8, 0, 0), (0, 1.5, 0), TUBE, WARM, (1, 1))
                    for i in range(k.by(int(l / 1.7), 0, 0)):
                        k.box(1.7 * i + .2, 1.7 * i + .45, h + 10.5, h + 12.3, -.05, .2, TRIM)
                        less(k, 0)
            gable(k, rect(-11.4, 11.4, -5.2, 5.2), h + 12.6, 4.4, SHELL, PLATES, .7)
            stand(k, -1.6, 1.6, -1.6, 1.6, h + 15, h + 19.4, STONE)
            hip(k, rect(-1.6, 1.6, -1.6, 1.6), h + 21.2, 3.4, TRIM, .5)
            k.box(-1.3, 1.3, -1.3, 1.3, h + 19.3, h + 21.2, TRIM)
            lit(k, WARM)
            if k.near:
                for i in range(12):
                    # Stalls of one day, in the square before it.
                    x, y, e = lerp(-17, 17, (i % 6 + .5) / 6) + r.uniform(-.6, .6), (-12.4, 12.2)[i // 6] + r.uniform(-.8, .8), z + .15
                    stand(k, x - 1.4, x + 1.4, y - .6, y + .6, e, e + .95, r.choice((HULL, TRIM)), STONE)
                    c = rect(x - 1.5, x + 1.5, y - 1.0, y + 1.0)
                    hip(k, c, e + 2.8, 1.0, r.choice((HULL, STONE, SHELL, DECK)), .25)
                    for a, b in c:
                        k.box(a - .05, a + .05, b - .05, b + .05, e, e + 2.8, TRIM)
                        less(k, 0, 1)
                    lamp(k, x, y, e + 2.5, .16, WARM)
        for i in range(k.by(26, 9, 0)):
            # Lamps on strings over the alleys.
            (x, y, h), t = r.choice(roofs), r.uniform(0, TAU)
            l = r.uniform(9, 17)
            a, b = (x, y, h + 6.6), (x + l * math.cos(t), y + l * math.sin(t), h + 6.0)
            if max(abs(b[0]), abs(b[1])) > 50:
                continue
            at = lambda e: tuple(lerp(u, v, e) - (5.2 * e * (1 - e) if w == 2 else 0) for w, (u, v) in enumerate(zip(a, b)))
            rod(k, [at(e) for e in (0, .25, .5, .75, 1)], k.by(.05, .10, .1), TRIM, 3)
            if not k.near:
                lit(k, WARM)
                continue
            for e in (.2, .5, .8):
                lamp(k, *at(e), .15, WARM)
            k.box(a[0] - .08, a[0] + .08, a[1] - .08, a[1] + .08, h + 3, a[2] + .1, TRIM)
            less(k, 0)


# ---- Words: what grows ----

def grows(k):
    """The last solid, planted: in a garden SHELL (the engine makes grass and leaves of it), elsewhere a tube numbered so."""
    x = k.heaps[k.into][-1]
    if getattr(k, "garden", False):
        x.f = [(c, SHELL, 0, None) for c, *_ in x.f]
    else:
        leafy(k)


def bush(k, x, y, z, h, r, kind=0, plain=False, few=False):
    """A tree: its trunk, and three lumps of crown (0), or a fir, four skirts one over another (1). From further off, and
    where it is a small thing (plain), one lump; few: one of a wood, a skirt and a lump less."""
    a = r.uniform(0, TAU)
    if plain or not k.near:
        w = h * (.40 if kind == 0 else .26)
        k.lathe([(0, z + h * .16), (w, z + h * (.55 if kind == 0 else .28)), (0, z + h)], k.by(5, 5, 4), TRIM, (x, y), turn=a)
        return grows(k)
    with one(k):
        rod(k, [(x, y, z - .1), (x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), z + h * .6)], .08 + h * .016, MACHINE, 4)
        if kind:
            w = h * r.uniform(.22, .28)
            for i in range(3 if few else 4):
                u, R = z + h * (.13 + (.27 if few else .20) * i), w * (1 - (.28 if few else .22) * i)
                k.lathe([(R * .25, u + h * .03), (R, u), (0, u + h * ((.44 if few else .36) - .03 * i))], 6 if few else 7, TRIM, (x, y), turn=a + i)
                less(k, -1)
                grows(k)
            return
        w = h * r.uniform(.30, .37)
        for u, v, c, s in ((0, 0, .68, 1.0), (.62, .15, .54, .72), (-.50, -.35, .58, .78))[:2 if few else 3]:
            cx, cy = x + w * (u * math.cos(a) - v * math.sin(a)), y + w * (u * math.sin(a) + v * math.cos(a))
            R, m = w * s * r.uniform(.9, 1.1), z + h * c
            k.lathe([(0, m - R * .66), (R * .80, m - R * .34), (R, m + R * .14), (R * .62, m + R * .66), (0, m + R * .84)], 6, TRIM, (cx, cy), turn=a + 3 * u)
            grows(k)


def lawn(k, o, z, rise, r):
    """Grass: an outline with its corners cut, a low mound of turf inside a kerb. Gives back what lies on top of it."""
    if k.near:
        c = []
        for i in range(len(o)):
            p, a, b = o[i], o[i - 1], o[(i + 1) % len(o)]
            for q in (a, b):
                t = min(3.0 / max(math.dist(p, q), .1), .4)
                c.append((lerp(p[0], q[0], t), lerp(p[1], q[1], t)))
        o = tidy(c, .5)
        hull(k, [at_z(grown(o, .35), z - .1), at_z(grown(o, .35), z + .38), at_z(grown(o, -.1), z + .38)], STONE, TRIM, TRIM)
        less(k, -1, -2)
    a = less_(o, 3.2)
    b = less_(a, 3.4)
    loops = [at_z(o, z - .1), at_z(o, z + .42), at_z(a, z + .4 + rise * .7), at_z(b, z + .4 + rise)] if k.near else [at_z(o, z - .1), at_z(a, z + .4 + rise)]
    with kept(k):
        hull(k, loops, TRIM, TRIM, TRIM)
        less(k, -2)
        grows(k)
    return a


def parc(k, p, s):
    """A garden on the deck: mounds of grass, firs and broad crowns in groves, a black lake with its canal, a bridge, a pavilion
    under a planted roof; threads of light along the walks."""
    r, z = random.Random(s * 17 + 127), 64
    k.garden = True
    o = soft(0, 0, 101, 101, 6, 1)
    c, n = (5, -7), (math.cos(1.95), math.sin(1.95))
    d = (-n[1], n[0])
    m = k.by(18, 10, 6)
    lake = [(c[0] + 27 * math.cos(a) * d[0] + 14.5 * math.sin(a) * n[0], c[1] + 27 * math.cos(a) * d[1] + 14.5 * math.sin(a) * n[1]) for a in [TAU * i / m for i in range(m)]]
    if area_(lake) < 0:
        lake = lake[::-1]
    HOUSE = (-44, -20, 27, 41)
    house = rect(*HOUSE)
    if k.far:
        with k.heap("body"):
            afar(k, 95, rect(-51, 51, -51, 51), z, PLATES, DECK)
    else:
        ground(k, r, 95, z)
    with laid(k):
        if not k.far:
            # Its rim: a low wall, a dark joint, light at its foot; under foot stone.
            hull(k, [at_z(grown(o, .9), z - 1.2), at_z(grown(o, .9), z + 1.3), at_z(grown(o, -.4), z + 1.5), at_z(grown(o, -.4), z + .3)], [TRIM, STONE, STONE], DECK, TRIM)
            less(k, -2)
            hem(k, grown(o, -.7), z + .55, k.by(.07, .16, .3), ICE)
        z += .3
        parts = halves(grown(o, -2.2), c, n, 6.0)
        plots = [q for a in parts for q, _ in lots(a, a, r, k.by(330, 420, 1300), (0,), .3)]
        for i, q in enumerate(plots):
            q = tidy(less_(q, 1.05), 2.5)
            for bar in (lake, house):
                # What the lake or the house takes of it.
                if len(q) > 2 and (any(holds_(grown(bar, 2), *v) for v in q) or any(holds_(q, *v) for v in bar)):
                    q = tidy(max((halves(q, a, ((b[1] - a[1]) / math.dist(a, b), (a[0] - b[0]) / math.dist(a, b)), 4.0)[1] for a, b in zip(bar, bar[1:] + bar[:1])), key=lambda v: area_(v) if v else 0), 2.5)
            if len(q) < 3 or area_(q) < 40:
                continue
            rise = r.uniform(.5, 2.6)
            top = lawn(k, q, z, rise, r)
            m = int(area_(top) / k.by(20, 21, 170) * r.choice((.45, 1, 1.25)))
            t, tries = [], 0
            while len(t) < m and tries < 40 * m:
                tries += 1
                x, y = (r.uniform(min(v[e] for v in top), max(v[e] for v in top)) for e in (0, 1))
                if holds_(top, x, y) and all(math.dist((x, y), v) > k.by(3.4, 4.4, 9) for v in t):
                    t.append((x, y))
            kind = i % 3 != 1
            for x, y in t:
                e = int(kind if r.random() < .85 else not kind)
                bush(k, x, y, z + .3 + rise * .8, (r.uniform(8, 12.4) if e else r.uniform(6, 10.4)) if not k.far else r.uniform(12.6, 14), r, e)
        # Water: the lake, a step lower the canal that crosses it all.
        with kept(k):
            if k.near:
                hull(k, [at_z(grown(lake, 1.2), z - .1), at_z(grown(lake, 1.2), z + .45), at_z(grown(lake, .2), z + .45), at_z(grown(lake, .2), z - .1)], STONE, TRIM, TRIM)
                less(k, -1, -2)
            raw(k, at_z(grown(lake, .3), z + .26), [(tuple(range(len(lake))), WATER, 0, None)])
            e = [t for t in range(-60, 61) if abs(c[0] + d[0] * t) < 48.5 and abs(c[1] + d[1] * t) < 48.5]
            for t0, t1 in ((e[0], -25.5), (25.5, e[-1])):
                w = [(c[0] + d[0] * t + n[0] * u, c[1] + d[1] * t + n[1] * u) for t, u in ((t0, -2.2), (t1, -2.2), (t1, 2.2), (t0, 2.2))]
                raw(k, at_z(w if area_(w) > 0 else w[::-1], z + .12), [((0, 1, 2, 3), WATER, 0, None)])
                for u in (-2.6, 2.3) if not k.far else ():
                    with k.at(c[0], c[1], 0, math.atan2(d[1], d[0])):
                        stand(k, t0, t1, u, u + .3, z, z + .4, STONE)
        if k.far:
            return stand(k, *HOUSE, z, z + 6, STONE, SHELL)
        if k.near:
            hem(k, grown(lake, .7), z + .52, .06, ICE)
        # The bridge: a bent plate from shore to shore, two blades beside it.
        with k.at(c[0] - d[0] * 6, c[1] - d[1] * 6, 0, math.atan2(n[1], n[0])):
            m = k.by(9, 4, 2)
            path = [(lerp(-19, 19, i / m), 0, z + .3 + 3.4 * math.sin(PI * i / m)) for i in range(m + 1)]
            k.beam(path, 4.0, .6, STONE, side=(0, 1, 0))
            for e in (-2.1, 2.1):
                k.beam([(x, e, u + .6) for x, _, u in path], .25, 1.7, TRIM, side=(0, 1, 0))
                line(k, [(x, e * .92, u + .5) for x, _, u in path], k.by(.06, .15, .2), WARM)
        # The pavilion: a plate on blades over a lit hall, grass and firs on it.
        x0, x1, y0, y1 = HOUSE
        stand(k, x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, z, z + .5, STONE)
        stand(k, x0 + 2, x1 - 2, y0 + 2, y1 - 2, z + .5, z + 5.2, TRIM)
        for a, b in sides((x0 + 1.9, x1 - 1.9, y0 + 1.9, y1 - 1.9)):
            with k.wall(a, b):
                l = math.dist(a, b)
                sheet(k, (.3, z + .6, .04), (l - .6, 0, 0), (0, 4.3, 0), STALL, HALL + 1, (l - .6, 4.3))
        hull(k, [at_z(grown(house, -1), z + 5.0), at_z(grown(house, .8), z + 5.8), at_z(grown(house, .8), z + 6.8), at_z(house, z + 7.1)], [TRIM, STONE, STONE], ROOF, TRIM)
        lawn(k, grown(house, -1), z + 7, .7, r)
        for i in range(k.by(7, 3, 0)):
            x = lerp(x0 + .6, x1 - .6, i / k.by(6, 2, 1))
            for y in (y0 + .2, y1 - .2):
                stand(k, x - .2, x + .2, y - .9, y + .9, z + .4, z + 5.4, STONE)
        for i in range(k.by(4, 2, 0)):
            bush(k, -39 + 5 * i, 34 + 2 * (i % 2), z + 7.6, r.uniform(3.6, 5), r, i % 2)
        if not k.near:
            return
        for i in range(26):
            # Lamps along the walks.
            t, u = r.uniform(0, TAU), r.uniform(19, 46)
            x, y = c[0] + u * math.cos(t) * 1.1, c[1] + u * math.sin(t)
            if max(abs(x), abs(y)) < 47 and not holds_(grown(lake, 2), x, y) and not holds_(grown(house, 2), x, y):
                k.box(x - .09, x + .09, y - .09, y + .09, z - .1, z + 4.2, TRIM)
                less(k, 0, 1)
                lamp(k, x, y, z + 4.3, .24, WARM)
        for a, h in ((.7, 19), (2.5, 14), (5.2, 14.6)):
            # Three blades of steel by the water, light down their edges.
            x, y = c[0] + 21 * math.cos(a) * 1.5, c[1] + 21 * math.sin(a)
            with k.at(x, y, 0, a):
                hull(k, [at_z(rect(-.6, .6, -2.2, 2.2), z - .1), at_z(rect(-.3, .3, -.4, 1.4), z + h)], STONE)
                less(k, -2)
                strip(k, [(-.66, -2.0, z + 1), (-.36, -.35, z + h - .5)], (-1, 0, 0), .3, FLOOD)


def parc2(k, p, s):
    """The other garden, a wood: five terraces climb to one corner behind walls of old steel, dark with firs, walks along their
    edges; one stair cuts straight up through it, a narrow canal lies at its foot; in a clearing the ribs of a ring that fell in."""
    r, z = random.Random(s * 47 + 167), 58
    k.garden = True
    o = soft(0, 0, 101, 101, 5, 1) if not k.far else rect(-50.5, 50.5, -50.5, 50.5)
    # (Each terrace: what is left of the one below behind a line; no two lines run the same way.)
    T, q = [(o, z + 1.0)], o
    for i, (d, a) in enumerate(((-25, .92), (-3, .66), (17, .95), (36, .70))):
        n = (math.cos(a), math.sin(a))
        q = halves(q, (n[0] * d, n[1] * d), n)[1]
        T.append((q, z + 1.0 + 4.6 * (i + 1)))
    n = (math.cos(.8), math.sin(.8))
    side = (-n[1], n[0])
    clear = [(13, -15, 14.5, 2), (-36, -20, 9.5, 0), (-24, 31, 7.5, 1)]
    mid = (6 + side[0] * 9, -2 + side[1] * 9)

    def low(u):
        """The side of a terrace that looks down the hill."""
        face = lambda a, b: ((a[1] - b[1]) * n[0] + (b[0] - a[0]) * n[1]) / math.dist(a, b)
        return max(range(len(u)), key=lambda j: face(u[j], u[(j + 1) % len(u)]))
    if k.far:
        with k.heap("body"):
            afar(k, 95, o, z + 1.0, PLATES, SHELL)
    else:
        ground(k, r, 95, z)
    with laid(k):
        for i, (q, h) in enumerate(T):
            if k.far:
                # The wood as a whole: on each terrace one lump of crowns to each side of the stair.
                g = q
                if i < 4:
                    u, e = T[i + 1][0], low(T[i + 1][0])
                    a, b = u[e], u[(e + 1) % len(u)]
                    g = halves(q, a, ((b[1] - a[1]) / math.dist(a, b), (a[0] - b[0]) / math.dist(a, b)))[1]
                with kept(k):
                    if i:
                        lump(k, q, h - 5, q, h, STONE, SHELL)
                    g = [v for v in halves(drawn(g, 2.6), mid, side, 6.0) if v]
                    if i == 2:
                        g = [w for v in g for w in halves(v, clear[0][:2], side, 27) if w]
                    for v in g:
                        v = tidy(v, 7)
                        if len(v) > 2 and area_(v) > 60:
                            hull(k, [at_z(v, h - .5), at_z(less_(v, 3), h + (9.6 if i < 3 else 11.2))], SHELL)
                            less(k, -2)
                continue
            # The wall, its planed kerb, stone underfoot behind it, then grass in two or three pieces.
            with kept(k):
                hull(k, [at_z(grown(q, .02 * i), h - 5.2), at_z(grown(q, .02 * i), h - .1), at_z(grown(q, -.5), h + .7), at_z(grown(q, -.9), h + .7), at_z(grown(q, -.9), h)], [(STONE, PLATES)[i % 2], STONE, STONE, TRIM], DECK, TRIM)
                less(k, -2)
            up = T[i + 1][0] if i < 4 else None
            left = q
            if up:
                e = low(up)
                a, b = up[e], up[(e + 1) % len(up)]
                l = math.dist(a, b)
                m = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
                left = halves(q, a, m, 0)[1]
                if i == 0:
                    # The canal, under the first wall from end to end.
                    c, d = spot(up, e, .02, .8), spot(up, e, .98, .8)
                    w = [c, spot(up, e, .02, 3.6), spot(up, e, .98, 3.6), d]
                    w = w if area_(w) > 0 else w[::-1]
                    with kept(k):
                        raw(k, at_z(w, h + .1), [((0, 1, 2, 3), WATER, 0, None)])
                    for f in (.5, 3.6):
                        c, d = spot(up, e, .015, f), spot(up, e, .985, f)
                        k.bar((*c, h + .2), (*d, h + .2), .4, .7, STONE)
                    left = halves(left, spot(up, e, 0, 3.4), m, 0)[1] or left
                if i:
                    # Light at the foot of the next wall, plates that stiffen it.
                    line(k, [(*spot(up, e, .04, .25), h + .4), (*spot(up, e, .96, .25), h + .4)], k.by(.07, .16, .3), ICE)
                for j in range(k.by(int(l / 6), 0, 0)):
                    c = spot(up, e, (j + .5) / int(l / 6), 0)
                    with k.at(c[0], c[1], 0, math.atan2(m[1], m[0])):
                        k.box(-.3, .7, -.5, .5, h, h + 4.2, TRIM)
                        less(k, 0, 5)
            for g in halves(drawn(left, 1.9), mid, side, 5.0):
                if len(g) > 2 and area_(g) > 25:
                    lawn(k, g, h, r.uniform(.3, .8), r)
                    put, tries = [], 0
                    room = drawn(g, 1.3)
                    m = int(area_(g) / k.by(39, 88, 99)) if room else 0
                    while len(put) < m and tries < 60 * m:
                        tries += 1
                        x, y = (r.uniform(min(v[c] for v in room), max(v[c] for v in room)) for c in (0, 1))
                        if holds_(room, x, y) and all(math.dist((x, y), v) > k.by(3.9, 4.8, 9) for v in put) and all(math.dist((x, y), v[:2]) > v[2] for v in clear):
                            put.append((x, y))
                    for x, y in put:
                        e = int(r.random() < (.95, .55, .9, .75, 1.0)[i])
                        bush(k, x, y, h + .5, (r.uniform(8, 13) if e else r.uniform(6.5, 9.5)) * (1 if i < 3 else .82), r, e, few=True)
        if k.far:
            x, y, _, i = clear[0]
            return stand(k, x - 7, x + 7, y - 6, y + 6, T[i][1], T[i][1] + 8, STONE, TRIM)
        # The stair, one flight to a terrace, kerbs and a thread of light.
        for i in range(4):
            h0, h1 = T[i][1], T[i + 1][1]
            up = T[i + 1][0]
            c = Vector(mid)
            t = min((t * .25 for t in range(-400, 400) if holds_(up, c.x + n[0] * t * .25, c.y + n[1] * t * .25)), default=0)
            m = k.by(9, 3, 0)
            with k.at(c.x + n[0] * t, c.y + n[1] * t, 0, math.atan2(n[1], n[0])):
                for j in range(m):
                    stand(k, lerp(-7, .9, j / m), lerp(-7, .9, (j + 1) / m), -1.7, 1.7, h0, lerp(h0, h1, (j + 1) / m) + .05, DECK)
                for e in (-2.1, 1.75):
                    hull(k, [at_z(rect(-7.6, 1.2, e, e + .35), h0), [(-7.6, e, h0 + 1), (1.2, e, h1 + 1), (1.2, e + .35, h1 + 1), (-7.6, e + .35, h0 + 1)]], STONE)
                    less(k, -2)
                line(k, [(-7.4, -1.7, h0 + .9), (1.0, -1.7, h1 + .9)], k.by(.07, .18, .3), WARM)
        # The ring that fell in: ribs that bend to a middle they no longer reach, a broken wall, plates on the ground.
        x, y, _, i = clear[0]
        h = T[i][1] + .3
        with k.at(x, y, 0, .5):
            drum_(k, 0, 0, [(11.6, h), (11.6, h + .5), (11.0, h + .8)], k.by(20, 10, 6), [STONE, STONE], DECK)
            N = 11
            for j in range(N):
                a = TAU * j / N
                top = (1, .9, 1, .35, .8, 1, .55, 1, .95, .28, .7)[j]
                P = [(10.4, 0), (10.9, 4.5), (9.9, 9), (7.4, 12.6), (4.4, 14.4)]
                m = max(2, round(len(P) * top))
                with k.at(turn=a), kept(k):
                    k.beam([(u, 0, h + .7 + v) for u, v in P[:m]], 1.3, [2.2, 2.0, 1.7, 1.3, .8][:m], (STONE, PIERS, STONE)[j % 3], side=(0, 1, 0))
            for j, b in ((0, 5.6), (1, 3.0), (4, 5.0), (5, 6.4), (7, 4.2)):
                # What is left of its skin between two ribs.
                a0, a1 = TAU * (j + .1) / N, TAU * (j + .9) / N
                c, d = (10.9 * math.cos(a0), 10.9 * math.sin(a0)), (10.9 * math.cos(a1), 10.9 * math.sin(a1))
                v = [(*c, h + .7), (*d, h + .7), (*d, h + .7 + b * .6), (*c, h + .7 + b)]
                w = Vector((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)) * .35
                k.put([Vector(u) for u in v] + [Vector(u) - w for u in v], [((0, 1, 2, 3), PLATES, 0, None), ((7, 6, 5, 4), PLATES, 0, None)] + [((e, 4 + e, 4 + (e + 1) % 4, (e + 1) % 4), TRIM, 0, None) for e in range(4)])
            for a, u, l, b in ((3.1, 7.5, 9, .35), (.9, 5.0, 6, .2), (4.9, 14.0, 8, .15)):
                # Ribs that lie where they fell.
                with k.at(u * math.cos(a), u * math.sin(a), 0, a + 1.1):
                    k.bar((-l / 2, 0, h + 1.0), (l / 2, 0, h + 1.2 + l * b * .4), 1.3, 1.5, STONE)
            hem(k, ring(0, 0, 3.2, k.by(14, 8, 5)), h + .95, k.by(.09, .2, .3), FLOOD)
            hull(k, [at_z(square(0, 0, 2.2), h + .7), at_z(square(.5, .2, 1.0), h + 7.4)], TRIM)
        if not k.near:
            return
        for x, y, _, i in clear[1:]:
            # The small clearings: seats in a round, a lamp.
            for j in range(5):
                a = TAU * j / 6 + 1
                with k.at(x + 5 * math.cos(a), y + 5 * math.sin(a), 0, a + PI / 2):
                    stand(k, -1.5, 1.5, -.35, .35, T[i][1] + .6, T[i][1] + 1.5, STONE)
            k.box(x - .1, x + .1, y - .1, y + .1, T[i][1], T[i][1] + 5, TRIM)
            lamp(k, x, y, T[i][1] + 5.1, .3, WARM)
        for i, (q, h) in enumerate(T[1:]):
            # Lamps along the edges, where one looks out over the wood below.
            e = low(q)
            m = max(2, int(math.dist(q[e], q[(e + 1) % len(q)]) / 12))
            for j in range(m):
                x, y = spot(q, e, (j + .5) / m, -1.3)
                k.box(x - .08, x + .08, y - .08, y + .08, h, h + 3.6, TRIM)
                less(k, 0, 1)
                lamp(k, x, y, h + 3.7, .22, WARM)


# ---- Words: towers and great ones ----

@contextmanager
def again(k, *ways):
    """What is put up here is there again, turned (an angle) or seen in a mirror across x (None): plates, lights and all."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    new = []
    for w in ways:
        for x in h[m:]:
            c, s = (1, 0) if w is None else (math.cos(w), math.sin(w))
            v = [Vector((-p.x, p.y, p.z)) if w is None else Vector((p.x * c - p.y * s, p.x * s + p.y * c, p.z)) for p in x.v]
            y = Solid(v, [((0, 0, 0), TRIM, 0, None)])
            y.f = [(tuple(reversed(q)), a, g, uv and list(reversed(uv))) for q, a, g, uv in x.f] if w is None else [(q, a, g, uv) for q, a, g, uv in x.f]
            if x.hi[2] > 1200 or x.hi[0] > 700:
                y.hi = [a + 900.0 for a in y.hi]
            new.append(y)
    h += new


ROUND = (PI / 2, PI, 3 * PI / 2)


def radar(k, x, y, z, w, turn, h=2.4):
    """A long curved ear that turns on its post."""
    stand(k, x - .4, x + .4, y - .4, y + .4, z, z + h, TRIM)
    with k.at(x, y, z + h, turn):
        n = k.by(6, 2, 1)
        path = [(lerp(-w / 2, w / 2, i / n), 1.0 - 1.0 * (2 * i / n - 1) ** 2, .8) for i in range(n + 1)]
        k.beam(path, w * .16, .22, STONE, side=(0, 0, 1))
        if k.near:
            for e in (-.3, 0, .3):
                k.bar((0, -.6, 0), (e * w, .9, .7), .14, .14, TRIM)
            k.box(-.5, .5, -1.4, -.4, -.1, .8, MACHINE)


def globe_(k, x, y, z, R):
    """A dome that hides what turns in it: a ball of plates, a third of it under the deck."""
    n, m = k.by(16, 9, 6), k.by(7, 4, 3)
    drum_(k, x, y, [(R * .9, z - .1), (R * .9, z + R * .35)], n, PLATES)
    k.lathe([(R * math.sin(PI * (.25 + .75 * i / m)) if i < m else 0, z + R * .75 - R * math.cos(PI * (.25 + .75 * i / m))) for i in range(m + 1)], n, STONE, (x, y), flags=(0,))


def cab(k, w, c, z, h, r, which=HALL, rim=ICE, gears=4, lean_=1.0):
    """A deck of a control tower: a floor that oversteps a little, glass all round that leans out, lit; a roof with a walk."""
    o = lambda d: soft(0, 0, 2 * (w + d), 2 * (w + d), c, 1)
    hull(k, [at_z(o(-1.6), z - 2.2), at_z(o(0), z - .6), at_z(o(0), z + .5)], [MACHINE, STONE], ROOF, TRIM)
    a, b = o(-1.0 - lean_), o(-1.0)
    hull(k, [at_z(a, z + .4), at_z(b, z + h)], TRIM)
    less(k, -1, -2)
    for j in range(8):
        p, q = spot(a, j, .02, .12), spot(a, j, .98, .12)
        u = spot(b, j, .5, .12)
        g = spot(a, j, .5, .12)
        l = math.dist(p, q)
        up = Vector((u[0] - g[0], u[1] - g[1], h - 1.6))
        with kept(k):
            sheet(k, Vector((*p, z + 1.0)), Vector((q[0] - p[0], q[1] - p[1], 0)), up, STALL, which, (l, h - 1.6))
        if k.near:
            for i in range(max(1, round(l / 3.2)) + 1):
                f = lerp(.01, .99, i / max(1, round(l / 3.2)))
                k.bar((*spot(a, j, f, .15), z + .4), (*spot(b, j, f, .15), z + h), .22, .5, TRIM)
                less(k, 0, 1)
    hull(k, [at_z(o(-1.2), z + h - .1), at_z(o(.1), z + h + .4), at_z(o(.1), z + h + 1.2), at_z(o(-.8), z + h + 1.6)], [TRIM, STONE, STONE], ROOF, TRIM)
    hem(k, o(.2), z + h + .8, k.by(.10, .2, .4), rim)
    if k.near:
        rail_(k, [*o(-.1), o(-.1)[0]], z + .5, 1.1, 3.4)


def vigie(k, p, s):
    """Who comes down is told from here: over the foot four lit decks one on another, each less than the last, on a shaft that
    grows thin; a blade up one flank, domes and ears that listen, a mast."""
    r, t = random.Random(s * 19 + 131), 260.0
    o = lambda w, c=.30: soft(0, 0, 2 * w, 2 * w, w * c, 1)
    T = [(53, 98, 23, 21), (106, 146, 18.6, 17.2), (153, 184, 14.4, 13.4), (191, 213, 11.0, 10.4)]
    if k.far:
        with k.heap("body"):
            afar(k, t, soft(0, 0, 84, 84, 14, 1)[::2], 50)
            for i, (z0, z1, w0, w1) in enumerate(T):
                lump(k, square_(w0 * .94), z0 - 3 if i else 50, square_(w1 * .94), z1 + (6, 5, 5, 12)[i], (PIERS, PLATES, PIERS, STONE)[i], (STONE, ROOF, TRIM, TRIM)[i])
            lump(k, ring(27, 25, 9, 6), 50, ring(27, 25, 5, 6), 64, STONE, STONE)
        with laid(k):
            k.box(-3.4, 3.4, -3.4, 3.4, 224, 232, TRIM)
            mast_(k, 0, 0, 231, 28, r)
        return
    f = soft(0, 0, 84, 84, 14, 1)
    mass(k, r, [(0, f), (46, f)], t, wide=(4, 12), step=.9, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=1.0, low=4)
    with laid(k):
        hull(k, [at_z(grown(f, .7), 45.6), at_z(grown(f, .7), 47), at_z(grown(f, -1.4), 48.4)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        hem(k, grown(f, .5), 45.2, k.by(.12, .3, .4), ICE)
        for q in ((-38, 38, -38, -25), (-38, -25, -24, 24), (-38, 14, 25, 38)):
            machined(k, q, 48.4, r, .8, .35, 1.6)
        for i, (z0, z1, w0, w1) in enumerate(T):
            at, zs = mass(k, r, [(z0 - 5, o(w0)), (z1, o(w1))], wide=(2.5, 6), step=.5, files=.14, wall=(PIERS, PLATES, PIERS, STONE)[i], mats=(None, STONE, PLATES), over=1.6, low=z0)
            pips(k, at, 1 + 2 * (i % 4), .1, .9, z0, z1 - 4, r, 9)
            slot(k, at, zs, (7, 1, 7, 1)[i], .5, z0 + 5, z1 - 5, .8, (FLOOD, ICE, WARM, FLOOD)[i])
        cab(k, 22.4, 7.0, 99, 5.6, r, HALL, ICE)
        cab(k, 18.2, 5.6, 147, 5.0, r, HALL + 2, TEAL)
        cab(k, 14.4, 4.4, 185, 4.8, r, HALL + 1, ICE)
        cab(k, 11.4, 3.4, 214, 7.6, r, HALL + 3, FLOOD, lean_=1.6)
        # The blade, from the foot to over the last deck, a line of red up its edge.
        k.fin(-2.36, 2.0, [(12, 34, 47), (12, 26, 100), (9, 19.5, 160), (7, 14.6, 212), (6.5, 11.2, 236)], PIERS)
        c, d = math.cos(-2.36), math.sin(-2.36)
        line(k, [(c * u, d * u, z) for u, z in ((26.2, 101), (19.7, 160), (14.8, 212), (11.4, 235))], k.by(.12, .25, .5), AMBER)
        # On the roofs: domes, dishes, ears.
        globe_(k, 27, 25, 48.4, 9)
        globe_(k, 33, 5, 48.4, 5)
        globe_(k, 12, 34, 48.4, 3.6)
        for x, y, z, R, a in ((18.5, -13, 106.6, 2.2, .8), (-14, 17.5, 106.6, 1.8, 2.2), (14.5, 11, 153.6, 1.7, 2.9), (10.6, -10, 191.2, 1.4, .5)):
            dish(k, x, y, z, R, a, .5)
        radar(k, -15.5, 14, 153, 5, 1.0)
        radar(k, 0, 0, 223.4, 16, .5, 4.0)
        radar(k, 6, -6.6, 223.4, 6, 2.0, 1.6)
        frame_(k, -4, 4, -4, 4, 223.2, 231, 2, .4)
        mast_(k, 0, 2.5, 223, 36, r, 3)
        for x, y in ((-8, 6), (8, 7), (-7, -8)):
            mast_(k, x, y, 223, r.uniform(8, 16), r, 2)
        # A small landing deck out over one side of the foot, a hull on it.
        platform(k, 25, -26, 15, 8, 46, 58, r, ICE, PI / 8)
        craft(k, 25, -26, 58.2, .9, 17, r, 0)
        blind_(k, (-41, -27, 26, 40), 46, 64, r, tilt=.6, bevel=1.4)
        chimney(k, -34, -34, 48, 1.8, 14, r)
        glare(k, 6, 38, 48, 0, 3.4, 1.8, FLOOD, 7)
        for j in (1, 3, 5, 7):
            bay(k, spot(f, j, .3, .7), spot(f, j, .62, .7), 30, 9, r, j % 4)


def square_(w):
    return rect(-w, w, -w, w)


def cooler_(k, x, y, z, R, h, r, which=AMBER):
    """A cooling tower, folded out of plates: legs crossed at its foot, a waist, no flare; ribs up its back, its mouth glows."""
    n = k.by(28, 14, 7)
    P = [(R, .07), (R * .86, .30), (R * .74, .58), (R * .69, .82), (R * .68, 1.0)]
    with kept(k):
        k.lathe([(a, z + h * b) for a, b in P] + [(R * .64, z + h), (R * .62, z + h * .72)], n, [SHELL, PLATES, SHELL, PLATES, STONE, MACHINE], (x, y), top=TRIM, flags=(0,))
        less(k, -2)
    if k.far:
        return
    hem(k, ring(x, y, R * .615, n), z + h * .955, k.by(.5, .8, 1), which)
    for a, b in ((P[1], 1.0), (P[2], .9), (P[4], 1.2)):
        drum_(k, x, y, [(a[0] + b, z + h * a[1] - 3.0), (a[0] + b, z + h * a[1] - .4)], n, TRIM, TRIM)
    drum_(k, x, y, [(R * .84, z - .1), (R * .84, z + h * .075)], n, MACHINE)
    less(k, -1)
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        for u, v in ((a, b), (b, a)) if k.near else ((a, b),):
            k.bar((x + R * 1.03 * math.cos(u), y + R * 1.03 * math.sin(u), z - .1), (x + R * .985 * math.cos(v), y + R * .985 * math.sin(v), z + h * .08), .9, .9, STONE)
            less(k, 0, 1)
        if k.near and i % 2 == 0:
            q = [(x + (u + .3) * math.cos(a), y + (u + .3) * math.sin(a), z + h * v) for u, v in P]
            for u, v in zip(q, q[1:]):
                k.bar(u, v, 1.0, 1.6, TRIM)
                less(k, 0, 1)
    for i in range(k.by(4, 2, 0)):
        a = 1 + TAU * i / 4
        beacon(k, x + R * .70 * math.cos(a), y + R * .70 * math.sin(a), z + h + .5, k.by(.6, 1, 1))


def centrale(k, p, s):
    """Where the current is made: two cooling towers of plates, the drum of a reactor held in blades of steel, a long hall for
    what turns, mains as thick as houses between them; one stack over it all."""
    r, t = random.Random(s * 23 + 137), 230.0
    o, z = soft(0, 0, 233, 233, 18, 1), 40
    if k.far:
        with k.heap("body"):
            afar(k, t, o[::2], 46)
            for x, y, R, h in ((-64, -58, 47, 146), (-68, 54, 38, 106)):
                hull(k, [at_z(ring(x, y, R, 6), 40), at_z(ring(x, y, R * .74, 6), 46 + h * .55), at_z(ring(x, y, R * .69, 6), 46 + h)], (SHELL, PLATES), MACHINE, TRIM)
            hull(k, [at_z(ring(52, -52, 38, 7), 40), at_z(ring(52, -52, 35, 7), 96), at_z(ring(52, -52, 15, 7), 122)], STONE, TRIM, TRIM)
            hull(k, [at_z(rect(6, 112, 14, 54), 40), at_z(rect(6, 112, 14, 54), 78), at_z(rect(6, 112, 28, 40), 95)], (PLATES, SHELL), ROOF, TRIM)
            lump(k, rect(10, 108, 64, 106), 40, rect(10, 108, 64, 106), 62, PIERS)
        with laid(k):
            mast_(k, 100, -100, 45, 178, r)
            chimney(k, 100, -100, 45, 5, 178, r)
        return
    ground(k, r, t, z, o, wide=(7, 20), files=.12)
    with laid(k):
        cooler_(k, -64, -58, z, 47, 152, r, AMBER)
        cooler_(k, -68, 54, z, 38, 112, r, WARM)
        # The reactor: a drum let into a square foot, twelve blades that lean on its shoulders, a ring of white under its lid.
        x, y, n = 52, -52, k.by(36, 18, 8)
        deckmass(k, (6, 98, -98, -6), z, 58, r, 1.4, grain=3.4, high=2.6, plates_=False)
        with kept(k):
            k.lathe([(35, 57.9), (35, 92), (33.6, 94)], n, [PLATES, STONE], (x, y), top=TRIM, flags=(0,))
            k.lathe([(33, 93.8), (33, 97)], n, MACHINE, (x, y), flags=(0,))
            k.lathe([(35, 96.6), (34, 101), (27, 111), (16, 118.6), (8, 121.4), (7.4, 125), (6, 126)], n, [STONE, STONE, PLATES, STONE, TRIM, TRIM], (x, y), top=TRIM, flags=(0,))
        hem(k, ring(x, y, 33.6, n), 95.4, k.by(.5, .9, 1), FLOOD)
        for i in range(12):
            with k.at(x, y, 0, TAU * (i + .5) / 12):
                q = [(35.2, 57), (43, 57), (41.5, 74), (37.4, 98), (29, 111.6), (26, 110.2), (34.4, 97), (35.2, 92)]
                m = len(q)
                k.put([(a, e, b) for e in (-1.1, 1.1) for a, b in q], [((j, m + j, m + (j + 1) % m, (j + 1) % m), STONE if j < 4 else TRIM, 0, None) for j in range(m)] + [(tuple(range(m)), PIERS, 0, None), (tuple(reversed(range(m, 2 * m))), PIERS, 0, None)])
                if k.near:
                    k.box(41, 45.4, -2.4, 2.4, 57.8, 63, MACHINE, TRIM)
                    strip(k, [(42.6, 0, 65), (41.9, 0, 73)], (1, 0, 0), .5, ICE) if i % 3 == 0 else None
        for i in range(k.by(5, 2, 0)):
            k.hoop([(35, 62 + 6 * i), (35.7, 62 + 6 * i), (35.7, 62.8 + 6 * i), (35, 62.8 + 6 * i)], n, TRIM, (x, y))
        # The hall of what turns, its great door alight; another, blind, behind; plant on both.
        hangar(k, (6, 112, 14, 54), z, 76, 95, r, 1, FLOOD, 13)
        deckmass(k, (10, 108, 62, 108), z, 60, r, 1.6, grain=3.4, high=2.8)
        blind_(k, (16, 52, 70, 100), 60, 84, r, tilt=1.4)
        for i in range(4):
            tank_(k, 64 + 13 * i, 96, 60, 5.2, (10, 13, 10, 8)[i], r, i % 2, (STONE, PLATES)[i % 2])
        # Mains: from the reactor to the hall, from the hall to the towers.
        N = k.by(10, 6, 4)
        for i in range(3):
            u = 26 + 22 * i
            k.pipe([(u, -30 if i != 1 else -14, 70), (u, 4, 70), (u, 4, 84 + 2 * i), (u, 18, 84 + 2 * i)], 2.6, N, STONE)
        for (a, b, R), y0 in (((-28, 10, 3.0), 22), ((-28, 10, 3.0), 30), ((-26, 10, 2.4), -30)):
            k.pipe([(a - 6, y0, z + 9), (b + 4 if y0 > 0 else b + 6, y0, z + 9)], R, N, SHELL)
            for e in (.2, .5, .8) if k.near else ():
                u = lerp(a, b, e)
                stand(k, u - 1, u + 1, y0 - R - 1, y0 + R + 1, z, z + 7, TRIM)
        rack(k, (-6, -112), (-6, 112), 9, z, 20, r, 2, 5, AMBER)
        # The yard where the current leaves: ribbed boxes, posts, bars.
        for i in range(k.by(6, 4, 0)):
            u = 14 + 13.5 * i * k.by(1, 1.6, 1)
            stand(k, u - 4, u + 4, -112, -104, z, z + 9, MACHINE, TRIM)
            if k.near:
                ribs(k, (u - 3.6, u + 3.6, -113, -103), z + .8, 7.4, 6, False, STONE, .3)
                for e in (-2, 0, 2):
                    drum_(k, u + e, -108, [(.6, z + 9), (.4, z + 12), (.7, z + 12.3), (.2, z + 14)], 5, [HULL, TRIM, TRIM])
        chimney(k, 100, -100, z, 5.4, 183, r)
        for i in range(k.by(4, 0, 0)):
            u = z + 40 + 36 * i
            drum_(k, 100, -100, [(6.8, u), (6.8, u + 1.2)], 10, TRIM, ROOF)
            beacon(k, 106, -100, u + 2, .5)
        for x, y, a in ((112, 58, -1.3), (-112, 0, 1.6), (0, -114, 0), (0, 112, 3.1)):
            glare(k, x, y, z, a, 7, 3.4, FLOOD, 30)
        if not k.near:
            return
        machined(k, (-116, -14, -2, 14), z, r, 3.0, .35, 2.6)
        machined(k, (-22, -12, -112, 110), z, r, 2.4, .35, 2.4)
        for x, y in ((-22, -108), (-22, 108), (4, 8)):
            mast_(k, x, y, z, 52, r, 3)
        for i in range(6):
            x = -108 + 14 * i
            stand(k, x, x + 9, 96, 112, z, z + r.uniform(8, 20), r.choice((PLATES, STONE, MACHINE)), ROOF)


def bound(ps):
    """The convex outline round some circles (x, y, R), in twelve ways."""
    pts = sorted({(round(x + R * math.cos(TAU * i / 8), 3), round(y + R * math.sin(TAU * i / 8), 3)) for x, y, R in ps for i in range(8)})

    def half(q):
        out = []
        for v in q:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (v[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (v[0] - out[-2][0]) <= 1e-6:
                out.pop()
            out.append(v)
        return out[:-1]
    return tidy(half(pts) + half(pts[::-1]), 1.5)


def flue(k, x, y, z0, z1, R0, R1, r, i=0):
    """A tall stack: lengths of plate each a hair finer than the last, painted rings near its mouth, a ladder in its cage, red
    lights."""
    n = k.by(14, 8, 5)
    at = lambda z: lerp(R0, R1, (z - z0) / (z1 - z0))
    m = k.by(max(3, int((z1 - z0) / 46)), 2, 1)
    prof, mats = [], []
    for j in range(m):
        a, b = lerp(z0, z1 - 26, j / m), lerp(z0, z1 - 26, (j + 1) / m)
        prof += [(at(a), a), (at(b) + .25, b)]
        mats += [(PLATES, STONE, SHELL)[(i + j) % 3], TRIM]
    prof += [(at(z1 - 26), z1 - 26), (at(z1 - 18), z1 - 18), (at(z1 - 10), z1 - 10), (at(z1 - 3), z1 - 3), (R1 + .4, z1 - 3), (R1 + .4, z1), (R1 * .72, z1), (R1 * .68, z1 - 4)] if not k.far else [(R1, z1)]
    mats += [HULL, STONE, HULL, TRIM, TRIM, TRIM, MACHINE] if not k.far else []
    with kept(k):
        k.lathe(prof, n, mats, (x, y), top=MACHINE, flags=(1,))
        less(k, -2)
    if k.far:
        return
    a = r.uniform(0, TAU)
    c, s_ = math.cos(a), math.sin(a)
    if k.near:
        for e in (-.45, .45):
            rod(k, [(x + (at(z) + .8) * c - e * s_, y + (at(z) + .8) * s_ + e * c, z) for z in (z0 + 4, z1 - 4)], .10, TRIM, 3)
        for z in range(int(z0) + 8, int(z1) - 6, 9):
            with k.at(x, y, z, a):
                k.box(at(z), at(z) + 1.7, -.8, .8, 0, .25, TRIM)
                less(k, 0, 4)
    for z in (z1 - 2, lerp(z0, z1, .62)):
        for j in range(k.by(3, 1, 0)):
            u = a + 1 + TAU * j / k.by(3, 2, 1)
            lamp(k, x + (at(z) + .8) * math.cos(u), y + (at(z) + .8) * math.sin(u), z, k.by(.4, .9, 1), 9)


def cheminees(k, p, s):
    """Seven stacks in one sheaf, no two of a height, bound with straps of steel; they grow out of a furnace house that has its
    doors open, thick ducts bent up into them."""
    r, t = random.Random(s * 29 + 139), 420.0
    F = [(0, 1, 8.6, 5.6, 411), (15.5, 9, 7.6, 5.0, 366), (-15.5, 10, 7.6, 5.0, 322), (9, -16, 7.2, 4.8, 278), (-11, -16, 6.8, 4.6, 238), (27.5, -7, 5.6, 4.2, 196), (-28.5, -6, 5.6, 4.2, 164)]
    o = soft(0, 0, 103, 103, 9, 1)
    B = [(0, soft(0, 0, 86, 74, 9, 1)), (84, soft(0, 0, 82, 70, 9, 1)), (112, soft(0, 0, 70, 52, 8, 1))]
    if k.far:
        with k.heap("body"):
            afar(k, t, rect(-51, 51, -51, 51), 52)
            lump(k, B[1][1][::2], 52, B[2][1][::2], 112, PIERS)
            for i, (x, y, R0, R1, h) in enumerate(F):
                lump(k, ring(x, y, R0, 4, .5 * i), 100, ring(x, y, R1, 4, .5 * i), h, (STONE, PLATES)[i % 2], MACHINE)
        return
    ground(k, r, t, 46, o, wide=(5, 14))
    with laid(k):
        hull(k, [at_z(grown(o, .8), 45.4), at_z(grown(o, .8), 47), at_z(grown(o, -1.2), 48.2)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        at, zs = mass(k, r, [(47, B[0][1])] + B[1:], wide=(3, 9), step=.8, files=.10, wall=PIERS, mats=(None, STONE, PLATES), over=1.3, low=50)
        hull(k, [at_z(grown(B[2][1], .6), 111), at_z(grown(B[2][1], .6), 113), at_z(grown(B[2][1], -1), 114)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        for i, j in enumerate((5, 1, 7, 3)):
            bay(k, spot(at(56), j, .24, .6), spot(at(56), j, .76, .6), 50, (15, 13, 11, 11)[i], r, i % 4, .5)
            storey(k, at, j, .1, .9, 78, 3.4, HALL + i, 1.4)
        for i, (x, y, R0, R1, h) in enumerate(F):
            flue(k, x, y, 100, h, R0, R1, r, i)
        # The straps, round those that still stand at that height; a walk on each, light under it.
        for i, z in enumerate((146, 182, 222, 262, 306, 350)):
            up = [(x, y, lerp(R0, R1, (z - 100) / (h - 100)) + .5) for x, y, R0, R1, h in F if h > z + 8]
            c = bound(up)
            hull(k, [at_z(c, z), at_z(grown(c, .5), z + 1), at_z(grown(c, .5), z + 3.0), at_z(c, z + 3.6)], [TRIM, STONE, TRIM], TRIM, TRIM)
            hem(k, grown(c, .3), z + .3, k.by(.14, .35, .5), (AMBER, ICE)[i % 2])
            if k.near:
                rail_(k, [*grown(c, .4), grown(c, .4)[0]], z + 3.4, 1.2, 4)
        if k.near:
            for i, z in enumerate((128, 200, 242, 284, 330)):
                # Between two straps, bars from one to the next.
                up = [q for q in F if q[4] > z + 14]
                for a, b in zip(up, up[1:]):
                    k.bar((a[0], a[1], z), (b[0], b[1], z + 9), .8, .8, TRIM)
                    less(k, 0, 1)
        for i, (x, y, a, z, h) in enumerate(((27.5, -7, -.4, 84, 122), (-28.5, -6, 3.5, 84, 124), (15.5, 9, 1.1, 90, 134), (-15.5, 10, 2.0, 90, 138), (9, -16, -1.2, 90, 130), (-11, -16, -1.9, 88, 128))):
            # Ducts that leave the house and bend into the stacks.
            c, d = math.cos(a), math.sin(a)
            e = min(44 / max(abs(c), .01) - abs(x / max(abs(c), .01)) if abs(c) > abs(d) else 40 / max(abs(d), .01) - abs(y / max(abs(d), .01)), 24)
            u = (x + c * e, y + d * e)
            with kept(k):
                k.pipe([(*u, 49), (*u, h - 6), (x + c * e * .8, y + d * e * .8, h), (x + c * 3, y + d * 3, h + 6)], 2.4, k.by(9, 5, 4), SHELL)
            for f in (.3, .6, .9) if k.near else ():
                drum_(k, *u, [(2.9, lerp(49, h - 8, f)), (2.9, lerp(49, h - 8, f) + 1.2)], 9, TRIM, TRIM)
                less(k, -1)
        for i, (x, y) in enumerate(((-44, -44), (44, -44), (44, 44), (-44, 44))):
            if i % 2:
                tank_(k, x * .97, y * .97, 48, 6.0, 15 + 3 * i, r, i // 2, (STONE, SHELL)[i // 2])
            else:
                with kept(k):
                    blind_(k, (x - 6, x + 6, y - 6, y + 6), 47, 70 + 6 * i, r, tilt=.5, bevel=1.2)
        if not k.near:
            return
        for q in ((-36, 36, -50, -39), (-36, 36, 39, 50), (-50, -44, -34, 34), (44, 50, -34, 34)):
            machined(k, q, 48.2, r, .7, .35, 1.8)
        glare(k, -30, -48, 48, 0, 4, 2, FLOOD, 12)
        glare(k, 30, 48, 48, PI, 4, 2, FLOOD, 12)
        pips(k, at, 5, .1, .9, 84, 104, r, 14)


def campanile(k, p, s):
    """The bell of the seat of power: four piers of steel on a stepped foot, a slot of light down each side; high up they stand
    free round a great bell, over it a stepped point."""
    r, t = random.Random(s * 31 + 149), 380.0
    o = lambda w, c=.14: soft(0, 0, 2 * w, 2 * w, w * c, 1)
    if k.far:
        with k.heap("body"):
            afar(k, t, square_(37), 46, STONE)
            for a, z0, b, z1, m in ((29, 45, 28, 62, PLATES), (20, 60, 17.5, 150, PIERS), (17, 148, 15.4, 258, STONE), (14.6, 256, 14, 316, TRIM), (11, 314, 1.0, 368, STONE)):
                lump(k, square_(a), z0, square_(b), z1, m, STONE)
        with laid(k):
            for x, y, n in ((0, -20.4, (0, -1, 0)), (20.4, 0, (1, 0, 0)), (0, 20.4, (0, 1, 0)), (-20.4, 0, (-1, 0, 0))):
                strip(k, [(x, y, 72), (x * .8, y * .8, 250)], n, 2.4, FLOOD)
            mast_(k, 0, 0, 366, 13, r)
        return
    mass(k, r, [(0, o(37.5)), (42, o(37))], t, wide=(4, 10), step=.7, files=.06, wall=STONE, mats=(None, PLATES), over=.8, low=4)
    with laid(k):
        for w, z0, z1, m in ((37.8, 41.4, 44, STONE), (31.5, 43.9, 51, PLATES), (26.5, 50.9, 62, STONE)):
            hull(k, [at_z(o(w), z0), at_z(o(w), z1 - 1.6), at_z(o(w + .5), z1 - 1.4), at_z(o(w + .5), z1 - .5), at_z(o(w - .6), z1)], [m, TRIM, STONE, STONE], ROOF, TRIM)
            less(k, -2)
        # The core, plain; it stops under the bell.
        with kept(k):
            hull(k, [at_z(square_(14.5), 61), at_z(square_(12.2), 262)], PLATES, ROOF, TRIM)
            less(k, -2)
        with again(k, *ROUND):
            # One side of four, one corner of four: all is said once.
            W = lambda z: lerp(14.5, 12.2, (z - 61) / 201)
            for x0, x1, d, m in ((-9.6, -5.4, 1.6, STONE), (5.4, 9.6, 1.6, STONE), (-5.0, -2.2, .8, PIERS), (2.2, 5.0, .8, PIERS)):
                v = [(x0, -W(61) - d, 60.5), (x1, -W(61) - d, 60.5), (x1, -W(61) + 1, 60.5), (x0, -W(61) + 1, 60.5)]
                h = 262 if d > 1 else 250
                g = .84
                hull(k, [v, [(x * g, y + (W(61) - W(h)), h - 3) for x, y, _ in v], [(x * g, max(y + (W(61) - W(h)) + d * (1 if y < -W(61) else 0), -99), h) for x, y, _ in v]], m)
                less(k, -2)
            strip(k, [(0, -W(66) - .5, 68), (0, -W(246) - .5, 246)], (0, -1, 0), k.by(1.5, 1.9, 2.6), FLOOD)
            for e in (-1.25, 1.0):
                k.bar((e + .12, -W(66) - .5, 66), (e * .9 + .12, -W(248) - .5, 248), .4, 1.4, TRIM)
                less(k, 0, 1)
            for i in range(k.by(16, 5, 0)):
                # Ties across the slot, a storey between two windows.
                z = lerp(76, 240, i / k.by(15, 4, 1))
                k.box(-2.3, 2.3, -W(z) - 1.0, -W(z) + .4, z, z + 1.0, TRIM)
                less(k, 0)
                if k.near and i % 2:
                    for x in (-7.0, 7.0):
                        raw(k, [(x - .4, -W(z) - 1.72, z - 3), (x + .4, -W(z) - 1.72, z - 3), (x + .4, -W(z) - 1.72, z - 1.4), (x - .4, -W(z) - 1.72, z - 1.4)], [((0, 1, 2, 3), LAMP, 0, None)])
            # The pier: an angle of steel, in three lengths, each a step finer than the one below.
            for z0, z1, a, b, w in ((60.5, 150, 20.5, 18.6, 7.2), (149, 226, 18.0, 16.8, 6.4), (225, 318, 16.2, 15.2, 5.2)):
                c = [(-a, -a + 1.2), (-a + 1.2, -a), (-a + w, -a), (-a + w, -a + w * .52), (-a + w * .52, -a + w * .52), (-a + w * .52, -a + w), (-a, -a + w)]
                q = [(x + (a - b), y + (a - b)) for x, y in c]
                hull(k, [at_z(c, z0), at_z(q, z1 - 2.5), [(lerp(x, -b + w * .5, .25), lerp(y, -b + w * .5, .25), z1) for x, y in q]], [PIERS, STONE], STONE, TRIM)
                less(k, -2)
                if k.near:
                    for i in range(1, int((z1 - z0) / 7.5)):
                        z = z0 + 7.5 * i
                        g = lerp(0, a - b, (z - z0) / (z1 - z0))
                        k.box(-a + g - .15, -a + g + w * .7, -a + g - .15, -a + g + w * .7, z, z + .8, TRIM)
                        less(k, 0)
            # Round the bell: a floor's edge, tall blades, a lintel.
            with kept(k):
                k.box(-11.5, 11.5, -14.8, -12.2, 260.5, 264, STONE)
                for i in range(k.by(5, 2, 0)):
                    x = lerp(-8, 8, i / 4) if k.near else 9 * i - 4.5
                    k.box(x - k.by(.45, .7, 1), x + k.by(.45, .7, 1), -14.2, -11.6, 263.8, 312, STONE if i % 2 else PIERS)
                    less(k, 0, 1)
                k.box(-10.4, 10.4, -15.0, -11.4, 309, 317.4, STONE)
            if k.near:
                rail_(k, [(-10, -14.6), (10, -14.6)], 264, 1.2, 2.5)
                k.box(-9.8, 9.8, -15.25, -14.9, 312, 313, TRIM)
                lit(k, ICE)
            lamp(k, -13.4, -13.4, 323.4, k.by(.5, .9, 1), 9)
            # On the foot: a stair to a door of light; four low walls.
            for i in range(k.by(9, 3, 0)):
                f = i / k.by(9, 3, 1)
                stand(k, -7, 7, -36.6 + 5.6 * f, -36.6 + 5.6 * f + 6.2 / k.by(8, 2, 1), 43.9, 44.6 + 6.4 * f, DECK)
            for i in range(k.by(9, 3, 0)):
                f = i / k.by(9, 3, 1)
                stand(k, -5, 5, -31.4 + 5.0 * f, -31.4 + 5.0 * f + 5.6 / k.by(8, 2, 1), 50.9, 51.6 + 9.8 * f, DECK)
            for x in (-8.4, 8.4):
                hull(k, [at_z(rect(x - .9, x + .9, -36.8, -27), 43.9), [(x - .9, -36.8, 47), (x + .9, -36.8, 47), (x + .9, -27, 62), (x - .9, -27, 62)]], STONE)
                less(k, -2)
                line(k, [(x, -36.6, 47.3), (x, -27.2, 61.8)], k.by(.12, .3, .4), WARM)
            for x in (-24, 24):
                stand(k, x - 3.4, x + 3.4, -34.6, -28, 43.9, 55.5, PLATES, ROOF)
                if k.near:
                    hull(k, [at_z(rect(x - 3.8, x + 3.8, -35, -31.6), 55.4), at_z(rect(x - 3.8, x + 3.8, -35, -31.6), 56.6), at_z(rect(x - 2.6, x + 2.6, -34, -32.4), 57.6)], [STONE, STONE], STONE, TRIM)
                    strip(k, [(x, -34.66, 45), (x, -34.66, 54.6)], (0, -1, 0), .5, WARM)
            if k.near:
                # Lips across the plates beside the slot; fins on the steps of the head; the deck of the foot; blades down its walls.
                for i in range(26):
                    z = 70 + 7 * i
                    for x in (-7.2, 7.2):
                        k.box(x * .93 - 1.5, x * .93 + 1.5, -W(z) - 2.0, -W(z) - .4, z, z + .5, TRIM)
                        less(k, 0, 4)
                for w, z0, z1 in ((14.4, 317, 321.4), (11.4, 322.8, 327.4), (8.6, 328.8, 333.4)):
                    for i in range(7):
                        x = lerp(-w * .8, w * .8, i / 6)
                        k.box(x - .3, x + .3, -w - .45, -w + .3, z0 + 1.8, z1, TRIM if i % 2 else STONE)
                        less(k, 0, 4)
                machined(k, (10, 35.6, -36.2, -32.4), 44, random.Random(s + 1), .55, .3, 1.2)
                machined(k, (-20.6, -10, -30.6, -27.4), 51, random.Random(s + 2), .5, .3, 1.2)
                machined(k, (10, 20.6, -30.6, -27.4), 51, random.Random(s + 3), .5, .3, 1.2)
                machined(k, (-18, 18, -25.4, -21.4), 62, random.Random(s + 4), .5, .3, 1.0)
                for i in range(9):
                    x = lerp(-30, 30, i / 8)
                    hull(k, [at_z(rect(x - .8, x + .8, -39.4, -36.6), 5), at_z(rect(x - .8, x + .8, -39.0, -36.6), 38), at_z(rect(x - .5, x + .5, -37.6, -36.6), 41)], STONE if i % 2 else PIERS)
                    less(k, -2)
                    if i % 2 and i < 8:
                        strip(k, [(x + 3.7, -38.4, 9), (x + 3.7, -38.4, 36)], (0, -1, 0), .9, FLOOD)
                for x in (-35, -14.5, 14.5):
                    # Thin blades that stand guard on the edge, a lamp at the foot of each.
                    hull(k, [at_z(rect(x - .4, x + .4, -36.6, -34.4), 43.9), at_z(rect(x - .2, x + .2, -36, -35.4), 55 if abs(x) < 30 else 57)], STONE)
                    less(k, -2)
                    lamp(k, x, -37.0, 45, .22, WARM)
                for z in (150, 226, 262):
                    k.box(-10.4, 10.4, -W(z) - 3.0, -W(z) + .3, z - 1.2, z + .4, STONE)
                    less(k, 4)
                    k.box(-10.0, 10.0, -W(z) - 2.6, -W(z) + .3, z - 2.0, z - 1.3, TRIM)
                    less(k, 4)
                for i in range(12):
                    k.bar((-8 + 1.45 * i, -13.0, 264), (-8 + 1.45 * i, -13.0, 266.4), .16, .16, TRIM)
                    less(k, 0, 1)
                raw(k, [(-3.2, -26.9, 58.6), (3.2, -26.9, 58.6), (3.2, -26.9, 61.0), (-3.2, -26.9, 61.0)], [((0, 1, 2, 3), LAMP, 0, None)])
        # The bell, its yoke, white light on the floor under it.
        n = k.by(24, 12, 6)
        k.box(-12.4, 12.4, -12.4, 12.4, 261, 264.2, TRIM, ROOF)
        with kept(k):
            k.lathe([(8.2, 274), (8.5, 275), (6.9, 279), (5.6, 286), (5.0, 293), (4.0, 297.6), (1.6, 299.4)], n, HULL, top=HULL)
        k.lathe([(1.0, 270), (1.5, 272), (.4, 275)], k.by(8, 5, 4), TRIM)
        for z, R in ((277.4, 7.7), (290.4, 5.4)):
            drum_(k, 0, 0, [(R, z), (R, z + .7)], n, TRIM, TRIM)
        k.box(-12, 12, -1.2, 1.2, 299, 302.4, TRIM)
        k.box(-1.2, 1.2, -12, 12, 302.3, 305, TRIM)
        sheet(k, (-7, -7, 264.6), (14, 0, 0), (0, 14, 0), TUBE, WARM, (1, 1))
        hem(k, square_(11.6), 307.6, k.by(.22, .5, .8), WARM)
        # The point: four steps, each with a thread of light under its lip, then one long facet.
        for i, (w, z0, z1) in enumerate(((14.4, 317, 323), (11.4, 322.8, 329), (8.6, 328.8, 335))):
            hull(k, [at_z(o(w), z0), at_z(o(w), z1 - 1.4), at_z(o(w - .9), z1)], [(STONE, PLATES, STONE)[i], STONE], ROOF, TRIM)
            less(k, -2)
            hem(k, o(w + .06), z0 + 1.2, k.by(.12, .3, .4), ICE)
        hull(k, [at_z(o(5.8), 334.8), at_z(o(4.9), 340), at_z(o(.9), 369)], [PLATES, STONE], TRIM, TRIM)
        less(k, -2)
        mast_(k, 0, 0, 368.6, 10.6, r, 1)


def ruche(k, p, s):
    """A mountain of homes: four stepped hills, one twice as high as another, two gorges between them where the streets run and
    the lamps burn; on every step rooms pulled out like drawers, gardens along the edge."""
    r, t = random.Random(s * 37 + 151), 290.0
    G = 8.5
    # (which way it lies, its height, how far out it stands at the foot along x and y)
    Q = [((1, 1), 287, 112, 108), ((-1, 1), 236, 110, 112), ((-1, -1), 192, 112, 106), ((1, -1), 150, 106, 112)]

    def tiers(h, X, Y, q):
        """(z0, z1, inner x, outer x, inner y, outer y) of each step."""
        out, z, n = [], 58, max(3, round((h - 58) / 25))
        for i in range(n):
            z1 = lerp(58, h, (i + 1) / n) + (q.uniform(-4, 4) if i < n - 1 else 0)
            f = i / n
            x, y = lerp(X, 30, f ** .85) + q.uniform(-4, 4), lerp(Y, 30, f ** .85) + q.uniform(-4, 4)
            out.append((z, z1, G + 1.6 * i * (i % 2), min(x, X), G + 1.6 * i * ((i + 1) % 2), min(y, Y)))
            z = z1
        return out
    hills = [(w, tiers(h, X, Y, random.Random(s * 7 + i))) for i, (w, h, X, Y) in enumerate(Q)]
    o = soft(0, 0, 232, 232, 16, 1)
    if k.far:
        with k.heap("body"):
            afar(k, t, o[::2], 58, PLATES)
            for i, (w, T) in enumerate(hills):
                n = len(T)
                for j, (a, b) in enumerate(((0, n // 2), (n // 2, n)) if i < 3 else ((0, n),)):
                    lo, hi = T[a], T[b - 1]
                    c = lambda q, e: rect(*sorted((w[0] * q[2], w[0] * (q[3] + e))), *sorted((w[1] * q[4], w[1] * (q[5] + e))))
                    lump(k, c(lo, 0), lo[0], c(hi, 3), hi[1], (BANDS, PIERS, PLATES)[(i + j) % 3], (ROOF, STONE, DECK)[(i + 2 * j) % 3])
        with laid(k):
            for x, y, a, b in ((0, -100, 0, 90), (0, 10, 0, 90), (-100, 0, 90, 0), (10, 0, 90, 0)):
                sheet(k, (x - 1.5 if b else x, y - 1.5 if a else y, 59), (a or 3, 0, 0), (0, b or 3, 0), TUBE, WARM, (1, 1))
        return
    ground(k, r, t, 50, o, wide=(7, 18), files=.2)
    with laid(k):
        hull(k, [at_z(grown(o, .8), 49.4), at_z(grown(o, .8), 51), at_z(grown(o, -1), 52)], [TRIM, STONE], ROOF, TRIM)
        less(k, -2)
        for i, (w, T) in enumerate(hills):
            q = random.Random(s * 13 + i)
            for j, (z0, z1, x0, x1, y0, y1) in enumerate(T):
                z0 = 51.9 if j == 0 else z0
                c = (*sorted((w[0] * x0, w[0] * x1)), *sorted((w[1] * y0, w[1] * y1)))
                m = (BANDS, PIERS, BANDS, PLATES, STONE)[(i * 2 + j) % 5]
                cut = q.uniform(5, 11)
                X, Y = w[0] * x1, w[1] * y1
                # Its outer corner cut off; the step is a deck behind a parapet.
                g = [(w[0] * x0, w[1] * y0), (X, w[1] * y0), (X, Y - w[1] * cut), (X - w[0] * cut, Y), (w[0] * x0, Y)]
                g = g if w[0] * w[1] > 0 else g[::-1]
                with kept(k):
                    if k.near:
                        hull(k, [at_z(g, z0 - .2), at_z(g, z1 + 1.1), at_z(grown(g, -.7), z1 + 1.1), at_z(grown(g, -.7), z1)], [m, TRIM, STONE], (ROOF, DECK)[j % 2], TRIM)
                    else:
                        hull(k, [at_z(g, z0 - .2), at_z(g, z1)], m, (ROOF, DECK, STONE)[j % 3], TRIM)
                    less(k, -2)
                up = T[j + 1] if j + 1 < len(T) else None
                n = max(1, round((z1 - z0) / 4))
                for a, b in zip(g, g[1:] + g[:1]):
                    l = math.dist(a, b)
                    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    inner = abs(mid[0]) < G + 14 and abs(b[0] - a[0]) < 1 or abs(mid[1]) < G + 14 and abs(b[1] - a[1]) < 1
                    if l < 6:
                        continue
                    with k.wall(a, b):
                        C, taken = max(1, int((l - 2) / 6.4)), set()
                        for e in range(int(C * n * (k.by(.42, .06, 0) if not inner else k.by(.09, .012, 0)))):
                            # A drawer: one room or two, a storey or two high, its window lit or not.
                            c0, n0, c1, n1 = q.randrange(C), q.randrange(n), q.choice((1, 1, 2)), q.choice((1, 1, 2))
                            on = {(x, y) for x in range(c0, c0 + c1) for y in range(n0, n0 + n1)}
                            if c0 + c1 > C or n0 + n1 > n or on & taken:
                                continue
                            taken |= on
                            u, v, W, H = 1 + (l - 2) * c0 / C, z0 + 4 * n0, (l - 2) * c1 / C - .5, 4 * n1 - .4
                            d = q.choice((1.4, 2.2, 3.2)) if not inner else 1.2
                            if v + H > z1:
                                continue
                            k.box(u, u + W, v + .2, v + H, -.1, d, q.choice((PLATES, STONE, SHELL, PIERS, MACHINE)), q.choice((STONE, ROOF, TRIM)))
                            less(k, 0)
                            if k.near and q.random() < .42:
                                x = u + W * q.uniform(.15, .4)
                                raw(k, [(x, v + 1.2, d + .07), (x + min(2.4, W * .5), v + 1.2, d + .07), (x + min(2.4, W * .5), v + 2.8, d + .07), (x, v + 2.8, d + .07)], [((0, 1, 2, 3), LAMP, 0, None)])
                        if j % 2 == (0 if inner else 1) and not (k.lod and not inner):
                            # A storey that is a street: open, lit from end to end.
                            v = z0 + 4 * (n // 2) + .4
                            sheet(k, (2, v, k.by(.12, .2, .2)), (l - 4, 0, 0), (0, 2.8, 0), STALL, HALL + j % 4, (l - 4, 2.8))
                            if k.near:
                                k.box(1, l - 1, v - .5, v, -.1, 2.0, TRIM)
                                less(k, 0)
                    if up and not inner and not (abs(a[0] - b[0]) > 1 and abs(a[1] - b[1]) > 1):
                        # What grows along the edge of the step, a hut or a tank behind it.
                        step = abs(X) - up[3] if abs(b[0] - a[0]) < 1 else abs(Y) - up[5]
                        if step > 4.5:
                            for e in range(max(1, int(l / k.by(11, 30, 99)))):
                                f = (e + .5) / max(1, int(l / k.by(11, 30, 99)))
                                x, y = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
                                nx, ny = ((-w[0], 0) if abs(b[0] - a[0]) < 1 else (0, -w[1]))
                                D = min(step * .32, 3.4)
                                x, y = x + nx * (1.2 + D), y + ny * (1.2 + D)
                                L = q.uniform(3, 4.8) * k.by(1, 2, 1)
                                hx, hy = (D, L) if nx else (L, D)
                                if x * w[0] - hx < G or y * w[1] - hy < G:
                                    continue
                                if q.random() < .74:
                                    stand(k, x - hx, x + hx, y - hy, y + hy, z1, z1 + k.by(1.3, 1.8, 1), TRIM)
                                    leafy(k)
                                    if k.near and q.random() < .5:
                                        bush(k, x, y, z1 + .5, q.uniform(4.5, 7), q, int(q.random() < .6), True)
                                else:
                                    stand(k, x - hx * .7, x + hx * .7, y - hy * .7, y + hy * .7, z1, z1 + q.uniform(2.6, 4.6), q.choice((PLATES, MACHINE, SHELL, STONE)), ROOF)
            z0, z1, x0, x1, y0, y1 = T[-1]
            c = (*sorted((w[0] * (x0 + 2), w[0] * (x1 - 3))), *sorted((w[1] * (y0 + 2), w[1] * (y1 - 3))))
            if k.near:
                gear(k, rect(*c), z1, q, 6, (1.5, 3.0) if i == 0 else (2, 6), 1, 14)
        # The gorges: a street of light at their foot, ways across, higher and higher.
        for v in (0, 1):
            for a, b in ((-114, -11), (11, 114)):
                p0, p1 = ((a, 0), (b, 0)) if v == 0 else ((0, a), (0, b))
                trench(k, p0, p1, 14, 52, 130, r, (WARM, AMBER)[v], light=2.2, pipes=2)
            for i, (e, z) in enumerate(((-66, 84), (-34, 122), (30, 96), (52, 142), (78, 74), (24, 176)) if v else ((-74, 78), (-40, 108), (-26, 158), (28, 116), (60, 88), (34, 142))):
                if k.near or i % 2 == 0:
                    L = G + (4 if z < 120 else 9)
                    c = (e - 2.4, e + 2.4, -L, L) if v == 0 else (-L, L, e - 2.4, e + 2.4)
                    k.box(*c, z, z + 3.8, (PLATES, STONE)[i % 2], ROOF)
                    less(k, *((2, 4) if v == 0 else (3, 5)))
                    for m in (-2.5, 2.5) if k.near else ():
                        a, b = ((e + m, -L), (e + m, L)) if v == 0 else ((-L, e + m), (L, e + m))
                        line(k, [(*a, z + 2.2), (*b, z + 2.2)], .22, WARM)
        for x, y, a in ((112, -108, .8), (-110, 110, 3.9)):
            glare(k, x, y, 52, a, 6, 3, FLOOD, 22)


def palais(k, p, s):
    """The seat of power, and the one thing here that is the same on both its sides: ramps and black water before it, two long
    wings of standing blades, a hall behind eight that are higher, and over all a blind dome with a ring of light under it."""
    r, t = random.Random(s * 41 + 157), 190.0
    o = soft(0, 0, 352, 352, 34, 1)
    H, D = 44, 66  # the forecourt, the great terrace
    if k.far:
        with k.heap("body"):
            afar(k, t, o, H)
            lump(k, rect(-152, 152, -58, 150), H, rect(-150, 150, -56, 148), D, STONE)
            for m in (-1, 1):
                lump(k, rect(*sorted((m * 44, m * 142)), -44, 62), D, rect(*sorted((m * 44, m * 142)), -44, 62), 106, PIERS, STONE)
                lump(k, rect(*sorted((m * 122, m * 156)), -64, -28), H, rect(*sorted((m * 124, m * 154)), -62, -30), 126, STONE)
            lump(k, rect(-46, 46, -62, 72), D, rect(-46, 46, -62, 72), 128, PLATES)
            hull(k, [at_z(ring(0, 8, 42, 8, PI / 8), 126), at_z(ring(0, 8, 41, 8, PI / 8), 144), at_z(ring(0, 8, 24, 8, PI / 8), 166), at_z(ring(0, 8, 6, 8, PI / 8), 174)], STONE, TRIM, TRIM)
        with laid(k):
            for m in (-1, 1):
                raw(k, at_z(rect(*sorted((m * 32, m * 108)), -150, -82), H + .4), [((0, 1, 2, 3), WATER, 0, None)])
            ramp(k, (0, -150, H + .3), (0, -57, D + .3), 40, 3, which=None)
            mast_(k, 0, 8, 172, 17, r)
        return
    with k.heap("body"):
        k.cap = t
        hull(k, [at_z(o, -.35 * t), at_z(o, 0), at_z(o, H - 1.2), at_z(grown(o, -1.4), H)], [UNDER, PLATES, STONE], ROOF, TRIM)
    q = random.Random(s + 5)
    with laid(k):
        with again(k, None):
            # ---- Half of it; the other half is its image.
            # The foot: long plates, a street of light, bays.
            f = lambda _: [(0, -176), (142, -176), (176, -142), (176, 142), (142, 176), (0, 176)]
            for j in range(5):
                l = math.dist(f(0)[j], f(0)[j + 1])
                for i in range(k.by(int(l / 10), int(l / 40), 0)):
                    n = k.by(int(l / 10), int(l / 40), 1)
                    a, b = (i + .12) / n, (i + .12 + q.uniform(.4, .76)) / n
                    slab(k, f, (0, 40), j, a, b, q.uniform(2, 12), q.uniform(28, 40), q.uniform(.6, 1.6), q.choice((STONE, PIERS, PLATES)), .4, .8)
                if l > 60:
                    storey(k, f, j, .06, .94, 31, 4.4, HALL + 1, 1.9)
            for x in (30, 84, 120):
                bay(k, (x, -176.4), (x + 22, -176.4), 8, 16, q, 1, 1.0)
            # The great terrace, two steps of it; its walls planed, a hem of light.
            for a, z0, z1, m in (([(0, -58), (156, -58), (156, 152), (0, 152)], H - .1, 55, STONE), ([(0, -54), (152, -54), (152, 148), (0, 148)], 54.9, D, PLATES)):
                hull(k, [at_z(a, z0), at_z(a, z1 - 1.6), [(x + (.8 if x else 0), y - .8 if y < 0 else y + .8, z1 - 1.3) for x, y in a], [(x + (.8 if x else 0), y - .8 if y < 0 else y + .8, z1) for x, y in a]], [m, TRIM, STONE], ROOF, TRIM)
                less(k, -2)
                line(k, [(x + (.5 if x else 0), y + (-.5 if y < 0 else .5), z0 + 1) for x, y in a], k.by(.2, .5, .8), ICE)
                for i in range(k.by(14, 0, 0)):
                    # Buttresses along its front.
                    x = 26 + 9.4 * i
                    with k.wall((x, a[0][1]), (x + 2, a[0][1])):
                        k.box(0, 2, z0, z1 - 1.8, -.1, 1.4, STONE)
                        less(k, 0)
            # The forecourt: the long stair with its kerbs, black water, blades with a light on their inner edge.
            for i in range(k.by(16, 6, 0)):
                n = k.by(16, 6, 1)
                stand(k, 0, 20.5, lerp(-140, -54, i / n), lerp(-140, -54, (i + 1) / n) + .3, H, lerp(H, D, (i + 1) / n), DECK)
                less(k, 2, 3, 4)
            hull(k, [at_z(rect(20, 25, -146, -52), H - .1), [(20, -146, 49), (25, -146, 49), (25, -52, D + 5), (20, -52, D + 5)]], STONE)
            less(k, -2)
            line(k, [(19.9, -145, 48.4), (19.9, -53, D + 4.2)], k.by(.25, .5, .8), WARM)
            for a in ((32, 108, -151, -149.6), (32, 108, -83.4, -82), (32, 33.4, -149.6, -83.4), (106.6, 108, -149.6, -83.4)):
                stand(k, *a, H, H + 1.2, STONE)
            with kept(k):
                raw(k, at_z(rect(33.2, 106.8, -149.8, -83.2), H + .6), [((0, 1, 2, 3), WATER, 0, None)])
            for i in range(6):
                y = -146 + 12.5 * i
                hull(k, [at_z(rect(27, 30, y - 3, y + 3), H - .1), at_z(rect(27.6, 29.2, y - .4, y + 2.2), H + 21 + 1.6 * i)], STONE)
                less(k, -2)
                strip(k, [(26.95, y - 1, H + 2), (27.55, y + .7, H + 20 + 1.6 * i)], (-1, 0, 0), k.by(.5, .8, 1), FLOOD)
            for i in range(k.by(9, 3, 0)):
                stand(k, 40 + 7.6 * i, 42.4 + 7.6 * i, -118, -115.6, H, H + 3.6 + (4 - abs(i - 4)) * 2.2, STONE) if k.near else None
            for q_ in ((112, 158, -150, -70), (28, 108, -79, -62), (36, 138, -170, -154)):
                machined(k, q_, H, random.Random(9), 3.4, .6, 1.8)
            deckmass(k, (118, 152, -128, -84), H, H + 7, random.Random(4), 1.2, grain=1.6)
            # Slopes at both ends, for what drives.
            ramp(k, (166, -120, H + .3), (166, -20, D + .3), 13, 3, which=ICE)
            stand(k, 152, 172, -22, 100, H, D, PLATES, ROOF)
            # The wing: a wall with slots of white, before it blades that bear one long lintel; a second storey set back.
            stand(k, 44, 142, -36, 62, D, 98, PIERS, ROOF)
            stand(k, 54, 134, -24, 52, 98, 116, STONE, ROOF)
            n = k.by(14, 14, 0)
            for i in range(n):
                x = lerp(48, 119, i / (n - 1))
                v = rect(x - 1.1, x + 1.1, -48.4, -39.6)
                hull(k, [at_z(v, D - .1), [(a, b + (1.6 if b < -45 else 0), 98.4) for a, b in v]], STONE)
                less(k, -1, -2)
                if i < n - 1 and i % 2 == 0 and k.near or i % 4 == 0 and not k.far:
                    with k.wall((x + 1.4, -36), (x + 4.0, -36)):
                        sheet(k, (0, D + 2, .15), (2.6, 0, 0), (0, 25, 0), TUBE, FLOOD, (1, 1))
            hull(k, [at_z(rect(44, 122, -47.6, -35), 98), at_z(rect(44, 122, -49.4, -35), 99.4), at_z(rect(44, 122, -49.4, -35), 105), at_z(rect(44, 122, -47.6, -35), 106.4)], [TRIM, STONE, STONE], ROOF, TRIM)
            line(k, [(44, -49.6, 100.2), (122, -49.6, 100.2)], k.by(.2, .5, .8), ICE)
            for i in range(k.by(11, 5, 0)):
                # Along its flank and its back, plainer ones.
                y = lerp(-20, 56, i / k.by(10, 4, 1))
                k.box(141.9, 145.4, y - 1, y + 1, D, 100 if i % 2 else 95, STONE)
                less(k, 0, 5)
                x = lerp(50, 138, i / k.by(10, 4, 1))
                k.box(x - 1, x + 1, 61.9, 65.4, D, 100 if i % 2 else 95, STONE)
                less(k, 0, 2)
            for a, z in (((57, 131, -21, 49), 116), ((46, 140, -34, -25), 98), ((46, 140, 53.4, 61), 98)):
                machined(k, a, z, random.Random(int(a[2]) + 50), 3.0, .45, 2.6)
            # The pavilion at its end: a block cut back at the head, one door of light.
            a = straight(rect(122, 156, -64, -28), rect(124, 154, -62, -30), H, 126)
            shaft(k, a, (H - .2, 126), random.Random(s + 31), None, (4, 9), .8, .16, .08, STONE, (None, PLATES), over=1.4, low=H)
            crown(k, a(126), 126, random.Random(s + 32), 7, 2.4, 5, FLOOD, n=5, masts=1, high=26)
            slot(k, a, (D, 126), 0, .5, D + 4, 116, 2.4, FLOOD)
            # Behind: a tall slab on each side, thin; low houses.
            b = straight(rect(74, 90, 96, 122), rect(77, 87, 99, 119), D, 158)
            shaft(k, b, (D - .2, 158), random.Random(s + 33), None, (3, 7), .7, .18, .16, PIERS, (None, STONE), over=1.0, low=D)
            crown(k, b(158), 158, random.Random(s + 34), 6, 1.8, 4, ICE, n=3, masts=1, high=20)
            deckmass(k, (8, 60, 92, 140), D, 84, random.Random(s + 35), 1.4, grain=3.0, high=2.4, plates_=False)
            deckmass(k, (102, 144, 74, 140), D, 80, random.Random(s + 36), 1.4, grain=3.0, high=2.4, plates_=False)
            if k.near:
                # Terraces worked all over; along the side a row of low blades and lamps, windows in files, plant on the roofs.
                for q_, z, g in (((6, 40, 76, 90), D, 2.4), ((64, 72, 92, 146), D, 2.0), ((94, 100, 70, 146), D, 2.0), ((148, 151.4, -20, 146), D, 1.4), ((158, 172, 104, 138), H, 2.4), ((8, 134, 156, 172), H, 2.6), ((44, 53, -22, 52), 98, 1.6), ((135, 141.4, -22, 52), 98, 1.6), ((6, 20, -172, -146), H, 2.4)):
                    machined(k, q_, z, random.Random(int(q_[0] * 7 + q_[2])), g * 1.8, .5, 2.4)
                for i in range(16):
                    y = -10 + 10 * i
                    if y < 146:
                        hull(k, [at_z(rect(153, 155.6, y - .5, y + .5), 54.9), at_z(rect(153, 154, y - .3, y + .3), 63 + 2 * (i % 2))], STONE)
                        less(k, -2)
                        lamp(k, 155.2, y + 5, 55.6, .35, WARM) if i % 2 else None
                    x = 12 + 9 * i
                    if x < 150:
                        k.box(x - .7, x + .7, 151.9, 153.8, H, 53.6 if i % 2 else 60, STONE)
                        less(k, 0, 2)
                w_ = lambda z: rect(54, 134, -24, 52)
                for j in (0, 1, 2):
                    pips(k, w_, j, .04, .96, 100, 114, random.Random(s + 60 + j), 12, (.9, 1.6))
                for i in range(15):
                    x = 57 + 5.3 * i
                    k.box(x - .4, x + .4, -25.1, -23.9, 98, 115.4, TRIM if i % 2 else STONE)
                    less(k, 0, 3)
                    k.box(x - .4, x + .4, 51.9, 53.1, 98, 115.4, TRIM if i % 2 else STONE)
                    less(k, 0, 1)
                for i in range(12):
                    # What the great lintel carries: small blades; joints across the walls of the hall.
                    x = 2.2 + 4 * i
                    k.box(x - .35, x + .35, -65.9, -63.2, 131.9, 135.2, STONE)
                    less(k, 0)
                    z = 72 + 5 * i
                    k.box(46, 46.6, -48, 73, z, z + .5, TRIM)
                    less(k, 0, 5)
                gear(k, rect(66, 122, -12, 40), 118, random.Random(s + 41), 6, (2, 6), 1, 12, 2)
                gear(k, rect(14, 54, 98, 134), 86, random.Random(s + 42), 6, (2, 5), 1, 12, 2)
            # ---- The hall: half its front, its giant blades, its flank.
            stand(k, 0, 46, -50, 74, D, 128, PLATES, ROOF)
            for i in range(4):
                x = 6.4 + 11.4 * i
                v = rect(x - 1.8, x + 1.8, -66, -52)
                hull(k, [at_z(v, D - .1), [(a_, b_ + (2.4 if b_ < -60 else 0), 122.4) for a_, b_ in v]], STONE)
                less(k, -1, -2)
                strip(k, [(x, -66.05, D + 2), (x, -63.75, 121)], (0, -1, 0), k.by(.5, .8, 1), FLOOD) if i % 3 == 0 else None
                if i < 3:
                    with k.wall((x + 3.4, -50), (x + 8.0, -50)):
                        sheet(k, (0, D + 1, .2), (4.6, 0, 0), (0, 46, 0), STALL, HALL + 1, (4.6, 46))
                        for j in range(k.by(5, 0, 0)):
                            k.box(-.4, 5.0, D + 9 + 8.6 * j, D + 10 + 8.6 * j, -.1, 1.2, TRIM)
                            less(k, 0)
            hull(k, [at_z(rect(0, 47, -64.6, -49), 122), at_z(rect(0, 48.4, -66.4, -49), 124), at_z(rect(0, 48.4, -66.4, -49), 132), at_z(rect(0, 46.4, -64, -49), 134)], [TRIM, STONE, STONE], ROOF, TRIM)
            line(k, [(0, -66.7, 125), (48.7, -66.7, 125), (48.7, -50, 125)], k.by(.25, .5, .8), WARM)
            for i in range(k.by(10, 4, 0)):
                y = lerp(-40, 70, i / k.by(9, 3, 1))
                k.box(45.9, 49.4, y - 1.4, y + 1.4, 106 if y < 62 else D, 130, STONE)
                less(k, 0, 5)
            machined(k, (4, 44, 52, 72), 128, random.Random(3), 1.8, .4, 2.0)
        # In the middle: the drum, the dome, its blades, what stands on it.
        n = k.by(48, 24, 8)
        x, y = 0, 8
        with kept(k):
            k.lathe([(43, 127.9), (43, 134), (41, 135.4)], n, [STONE, STONE], (x, y), top=ROOF, flags=(0,))
            k.lathe([(37.4, 135.3), (37.4, 143)], n, TRIM, (x, y), top=TRIM, flags=(0,))
            k.lathe([(40.4, 142.8), (40.4, 145), (38.6, 151), (33.4, 159), (25, 166), (14, 170.6), (8.6, 171.8)], n, [STONE, STONE, PLATES, STONE, PLATES, STONE], (x, y), top=TRIM, flags=(0,))
        k.hoop([(37.45, 136.4), (37.7, 136.4), (37.7, 142), (37.45, 142)], n, TRIM, (x, y))
        lit(k, FLOOD)
        for i in range(k.by(24, 24, 0)):
            a = TAU * (i + .5) / 24
            with k.at(x, y, 0, a):
                k.box(37.3, 40.2, -.7, .7, 135.3, 143, STONE)
                less(k, 0, 1, 5)
                if i % 2 == 0 and k.near:
                    P = [(40.9, 144), (39.2, 151.2), (33.8, 159.6), (25.2, 166.8), (14.0, 171.4)]
                    for (u0, z0), (u1, z1) in zip(P, P[1:]):
                        k.bar((u0, 0, z0), (u1, 0, z1), 1.2, 1.4, TRIM)
                        less(k, 0, 1)
        k.lathe([(8.8, 171.6), (8.8, 173), (6.4, 173.4), (6.4, 178), (7.2, 178.4), (7.2, 179.6), (1.2, 184)], k.by(16, 8, 5), [STONE, STONE, TRIM, STONE, STONE, STONE], (x, y), top=TRIM, flags=(0,))
        hem(k, ring(x, y, 6.6, k.by(16, 8, 5)), 175.6, k.by(.5, .7, 1), FLOOD)
        mast_(k, x, y, 183, 6, r, 0)


def arene(k, p, s):
    """The games: a bowl of steel leaning out on its ribs, rows of seats down to an oval of grass ruled with light; a roof over
    each long side, four masts that bend over it, coiled ramps at the corners."""
    r, t = random.Random(s * 43 + 163), 95.0
    A, B = 143.0, 116.0
    q = B / A
    o, z = soft(0, 0, 313, 313, 46, 1), 24
    H = lambda a: 57 + 9 * math.sin(a) ** 2  # its rim: higher along the two long sides
    F = 33  # the field
    fa, fb = 71.0, 71.0 * q
    n = k.by(68, 32, 14)
    oval_ = lambda a, b, m: [(a * math.cos(TAU * i / m), b * math.sin(TAU * i / m)) for i in range(m)]
    masts = [(sx * 122, sy * 106) for sx in (-1, 1) for sy in (-1, 1)]

    def bowl(a):
        """The section, from the foot outside over the rim and down the seats, step by step."""
        h = H(a)
        out = [(120, z - 1), (128, z - 1), (131, 38), (138, h - 7), (A, h - 2), (A, h), (A - 2.4, h + 1.4), (A - 6, h + 1.4)]
        m = k.by((7, 6, 5), (2, 2, 1), (1, 0, 0))
        if k.far:
            return [(120, z - 1), (128, z - 1), (A, h), (A - 5, h + 1), (76, F + 1), (74, z - 1)]
        u, v = A - 6, h - 1.6
        ends = ((112, lerp(F, h, .66)), (92, lerp(F, h, .33)), (77, F + 2.4))
        for (u1, v1), e in zip(ends, m):
            for i in range(e):
                a0, b0 = lerp(u, u1, i / e), lerp(v, v1, i / e)
                out += [(a0, b0), (lerp(u, u1, (i + 1) / e), b0)]
            out += [(u1, v1 - 1.6), (u1 - 3, v1 - 1.6)]
            u, v = u1 - 3, v1 - 2.8
        return out + [(73.4, F - .4), (73.4, z - 1)]
    m = len(bowl(0))
    mats = [TRIM, PIERS, SHELL, STONE, TRIM, STONE, ROOF, PLATES] if not k.far else [TRIM, SHELL, STONE, DECK, TRIM, TRIM]
    if not k.far:
        e = [TRIM] * (m - 8)
        i = 8
        for c, tone in zip(k.by((7, 6, 5), (2, 2, 1), ()), (STONE, DECK, STONE)):
            for j in range(c):
                e[i - 8], e[i - 7] = (tone if j % 3 else HULL if j == 0 else PLATES), TRIM
                i += 2
            e[i - 8], e[i - 7] = ROOF, TRIM
            i += 2
        mats = mats[:8] + e
    if k.far:
        with k.heap("body"):
            afar(k, t, o, z)
        with laid(k):
            with kept(k):
                k.hoop(bowl, n, mats, squash=q)
                x = k.heaps[k.into][-1]
                x.f = [(c, m_, 0, None) for c, m_, *_ in x.f]
                raw(k, at_z(oval_(75, 75 * q, n), F), [(tuple(range(n)), DECK, 0, None)])
                raw(k, at_z(oval_(62, 62 * q, 8), F + .5), [(tuple(range(8)), TRIM, 0, None)])
                leafy(k)
                for sy in (-1, 1):
                    a = sy * PI / 2
                    stand(k, -62, 62, *sorted((sy * 82, sy * 116)), 71, 73, STONE, ROOF)
                for x, y in masts:
                    mast_(k, x, y, 24, 69, r)
        return
    ground(k, r, t, z, o, wide=(8, 22), files=.16)
    with laid(k):
        with kept(k):
            k.hoop(bowl, n, mats, squash=q)
        # The field: a dark track, grass in two tones of mowing, its lines of light.
        raw(k, at_z(oval_(75, 75 * q, n), F), [(tuple(range(n)), DECK, 0, None)])
        with kept(k):
            g = oval_(65, 65 * q, k.by(48, 24, 8))
            hull(k, [at_z(g, F - .1), at_z(g, F + .45)], TRIM, TRIM, TRIM)
            less(k, -2)
            leafy(k)
        for a, b in ((60, 60 * q), (15, 15)):
            c = oval_(a, b, k.by(40, 20, 8))
            for i in range(len(c)):
                e, f = c[i], c[(i + 1) % len(c)]
                d = lambda v, u: (v[0] * (1 - u / math.hypot(*v)), v[1] * (1 - u / math.hypot(*v)), F + .55)
                raw(k, [d(e, .0), d(f, .0), d(f, .7), d(e, .7)], [((0, 1, 2, 3), TRIM, 0, None)])
                lit(k, FLOOD)
        for x0, x1, y0, y1 in ((-.35, .35, -46, 46), (-46, -45.4, -16, 16), (45.4, 46, -16, 16), (-55, -46, -16, -15.4), (-55, -46, 15.4, 16), (46, 55, -16, -15.4), (46, 55, 15.4, 16)):
            sheet(k, (x0, y0, F + .58), (x1 - x0, 0, 0), (0, y1 - y0, 0), TUBE, FLOOD, (1, 1))
        hem(k, oval_(74.6, 74.6 * q, n), F + 1.2, k.by(.18, .5, .8), WARM)
        # What cuts the seats: ways down, mouths where people come in.
        N = k.by(24, 12, 0)
        for i in range(N):
            a = TAU * (i + .5) / N
            c, s_ = math.cos(a), math.sin(a) * q
            h = H(a)
            for (u0, v0), (u1, v1) in zip(((A - 5.4, h - .9), (108, lerp(F, h, .66) - 2)), ((113, lerp(F, h, .66) + .5), (93, lerp(F, h, .33) + .3))):
                k.bar((u0 * c, u0 * s_, v0), (u1 * c, u1 * s_, v1), 1.7, .9, TRIM, DECK)
                less(k, 0, 1)
            if k.near:
                with k.at(110.6 * c, 110.6 * s_, 0, math.atan2(math.sin(a) * A, math.cos(a) * B)):
                    v = lerp(F, h, .66) - 1.7
                    k.box(-1.6, 1.6, -2.4, 2.4, v - .1, v + 3.4, STONE)
                    less(k, 0)
                    with k.wall((-1.7, 1.8), (-1.7, -1.8)):
                        sheet(k, (0, v + .2, 0), (3.6, 0, 0), (0, 2.7, 0), TUBE, WARM, (1, 1))
        for f, w in ((.66, ICE), (.33, ICE)):
            R = 112.1 if f == .66 else 92.1
            pts = [(R * math.cos(TAU * i / n), R * q * math.sin(TAU * i / n), lerp(F, H(TAU * i / n), f) - 1.0) for i in range(n + 1)]
            line(k, pts, k.by(.16, .4, .6), w)
        # Outside: ribs that lean with it, streets of light between them, gates at the foot.
        N = k.by(44, 24, 0)
        for i in range(N):
            a = TAU * (i + .5) / N
            h = H(a)
            c, s_ = math.cos(a), math.sin(a) * q
            d = Vector((-math.sin(a), math.cos(a) * q, 0)).normalized() * .8
            P = [(134.5, z - .2), (135, 38), (141.4, h - 7), (A + 1.6, h + 3), (A - 1.5, h + 4.6), (A - 1.5, h), (134, h - 9), (128, z - .2)]
            v = [Vector((u * c, u * s_, b)) + d * e for e in (-1, 1) for u, b in P]
            e = len(P)
            k.put(v, [((j, (j + 1) % e, e + (j + 1) % e, e + j), STONE if j < 4 else TRIM, 0, None) for j in range(e)] + [(tuple(range(e)), PIERS, 0, None), (tuple(reversed(range(e, 2 * e))), PIERS, 0, None)])
        for u, w, b in ((133.2, WARM, .20), (136.4, ICE, .62)):
            pts = [(u * math.cos(TAU * i / n), u * q * math.sin(TAU * i / n), lerp(38, H(TAU * i / n) - 7, b)) for i in range(n + 1)]
            if k.near:
                for i in range(n):
                    e, f = pts[i], pts[i + 1]
                    with k.wall(e[:2], f[:2]):
                        l = math.dist(e[:2], f[:2])
                        sheet(k, (.2, e[2], .5), (l - .4, 0, 0), (0, 2.6, 0), STALL, HALL + (i // 6) % 4, (l, 2.6))
            else:
                line(k, pts, .7, w)
        for i in range(k.by(16, 8, 0)):
            a = TAU * i / k.by(16, 8, 1)
            c, s_ = math.cos(a), math.sin(a) * q
            with k.at(132.6 * c, 132.6 * s_, 0, math.atan2(math.sin(a) * A, math.cos(a) * B)):
                stand(k, -5, 3.6, -4, 4, z, z + 9, PLATES, ROOF)
                with k.wall((3.7, -3), (3.7, 3)):
                    sheet(k, (0, z + .5, .05), (6, 0, 0), (0, 6.4, 0), STALL, i % 4, (6, 6.4))
        # The roofs over the long sides: petals of plate, each on its two blades.
        for sy in (-1, 1):
            M = k.by(9, 9, 0)
            for i in range(M):
                a0, a1 = (sy * PI / 2 + lerp(-.86, .86, (i + e) / M) for e in (.03, .97))
                R = [(A + 3, 74 - 3 * abs(2 * i / (M - 1) - 1)), (A - 16, 78 - 4 * abs(2 * i / (M - 1) - 1)), (101, 73 - 4 * abs(2 * i / (M - 1) - 1))]
                L = [[(u * math.cos(a), u * q * math.sin(a), b + e) for a, e in ((a0, 0), (a1, 0), (a1, 1.5), (a0, 1.5))] for u, b in R]
                with kept(k):
                    hull(k, L, STONE, sides={0: TRIM, 2: (PLATES, STONE, SHELL)[i % 3]})
                a = (a0 + a1) / 2
                c, s_ = math.cos(a), math.sin(a) * q
                k.bar((A * c, A * s_, H(a) - 4), ((A - 13) * c, (A - 13) * s_, R[1][1]), 1.4, 2.6, TRIM)
                line(k, [(100.8 * math.cos(e), 100.8 * q * math.sin(e), R[2][1] + .5) for e in (a0, a1)], k.by(.25, .5, .8), FLOOD)
                if k.near:
                    for e in (.5,):
                        b = lerp(a0, a1, e)
                        k.bar(((A + 2) * math.cos(b), (A + 2) * q * math.sin(b), R[0][1] + 1.7), ((A - 16) * math.cos(b), (A - 16) * q * math.sin(b), R[1][1] + 1.9), .7, .9, TRIM)
                        less(k, 0, 1)
        # Two great pale screens at the ends.
        for m in (-1, 1):
            a, b = ((m * 126, m * 15), (m * 126, -m * 15))
            with k.wall(a, b):
                board(k, (0, 63, .6), (30, 0, 0), (0, 14, 0), SCREEN, 1, (14, 6.5), 1.2)
                for x in (4, 25):
                    k.box(x, x + 1.6, 48, 64, -2.4, -.8, TRIM)
        for i, (x, y) in enumerate(masts):
            # A mast that bends over the field, its panel of lamps.
            v = Vector((-x, -y, 0)).normalized()
            b = Vector((x, y, 0))
            P = [(*b.xy, z - .2), (*(b - v * 5).xy, 52), (*(b + v * 1).xy, 78), (*(b + v * 11).xy, 89)]
            with kept(k):
                k.beam(P, k.by(2.4, 2.8, 3), [5.0, 4.0, 2.8, 1.8], STONE, side=(-v.y, v.x, 0))
            k.lathe([(6, z - .1), (6, z + 5), (4, z + 6)], k.by(12, 6, 4), PLATES, (x, y), top=ROOF, flags=(0,))
            c = b + v * 11
            d = Vector((v.y, -v.x, 0))
            with kept(k):
                board(k, Vector((c.x, c.y, 82.4)) - d * -9, d * -18, Vector((-v.x * 4, -v.y * 4, 10.4)), TUBE, FLOOD, (1, 1), 1.2)
            if k.near:
                for e in range(4):
                    p0 = Vector((c.x, c.y, 82.4)) + v * .3 + Vector((-v.x * 4, -v.y * 4, 10.4)) * (e / 3)
                    k.bar(p0 + d * 9.4, p0 - d * 9.4, .5, .7, TRIM)
        # Coiled ramps at the corners, ways from them to the bowl; low decks, trees of steel light.
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * 137, sy * 72
                e = k.by(18, 10, 5)
                k.lathe([(5, z - .1), (5, 62), (3.4, 64)], e, PIERS, (x, y), top=TRIM, flags=(0,))
                for i in range(k.by(5, 3, 0)):
                    b = z + 5 + i * k.by(6.4, 10.8, 1)
                    k.hoop([(4.8, b), (15.4, b), (15.4, b + 1.3), (4.8, b + 1.3)], e, [TRIM, STONE, DECK, TRIM], (x, y))
                    if k.near:
                        hem(k, ring(x, y, 15.6, e), b + .3, .13, (WARM, ICE)[i % 2])
                gangway(k, (x - sx * 12, y, 51), (sx * 124, sy * 63, 51), 5)
        for i, c in enumerate(((-150, -100, -152, -128), (96, 150, -152, -130), (-150, -98, 130, 152), (100, 150, 128, 152))):
            deckmass(k, c, z, z + (6, 9, 5, 8)[i], r, 1.2, grain=1.8, high=2.2, plates_=False)
        if not k.near:
            return
        for c in ((-88, 88, -153, -124), (-88, 88, 124, 153)):
            machined(k, c, z, r, 3.2, .7, .8)
        for i in range(14):
            a = TAU * i / 14 + .1
            x, y = 149 * math.cos(a), 140 * math.sin(a)
            if abs(x) + abs(y) < 250 and not any(math.dist((x, y), (sx * 137, sy * 72)) < 20 for sx in (-1, 1) for sy in (-1, 1)):
                k.box(x - .2, x + .2, y - .2, y + .2, z, z + 9, TRIM)
                lamp(k, x, y, z + 9.2, .7, WARM)
