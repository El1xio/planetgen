"""Style "neon", the racks: more of its towers (tour1 ... tour10), and those as wide as several blocks (large1 ...
large4). Each stands wide in the crust and ends thin. What is one with the ground (heap "body") has the shape of the
whole, so that nothing is lost from afar; all that people have hung on it since is laid on."""
import math
import random
from kit import BANDS, DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, ring, square, turned
from recettes_neon import ACID, CYAN, GROW, MAG, PAINTS, RED, SCREEN, SUNK, TUBE, ads, blade, board, cable, crown, huts, laid, lanterns, less, pylon, screen, stand, tube

FLATS = (STONE, PIERS, STONE, PLATES)


# ---- Words ----

def front(k, a, b, z0, z1, r, much=1.0, hue=None, deep=(1.2, 3.2), e=0.0):
    """What has been made of one front of a tray, from a to b: the ledge it stands on, rooms pushed out, sometimes
    balconies all along or a duct from top to bottom."""
    l = math.dist(a, b)
    if k.far or l < 3:
        return
    with k.wall(a, b):
        if hue is not None:
            tube(k, (.3, z0 - .8, .95 - e), (l - .3, z0 - .8, .95 - e), k.by(.26, .40, .5), hue)
        if not k.near:
            return
        k.box(-.7, l + .7, z0 - .57 + e, z0 + .43 - e, -SUNK, 1.0 - e, TRIM)
        less(k, 0)
        n = much * l * (z1 - z0) / 190
        n = int(n) + (r.random() < n % 1)
        way = r.random()
        if way < .22 and l > 9:
            # Balconies, storey by storey, in lengths; each painted when its owner had paint.
            for j in range(int((z1 - z0) / 4)):
                u, v = r.uniform(.3, .3 * l), r.uniform(.7 * l, l - .3)
                k.box(u, v, z0 + 4 * j + .6, z0 + 4 * j + 1.9, -SUNK, r.uniform(1.3, 2.0), r.choice((SHELL, PLATES, HULL, MACHINE)), TRIM)
                less(k, 0)
            n = n // 2
        elif way < .42 and l > 8:
            u = r.uniform(1.5, l - 2.5)
            for j in range(r.choice((1, 2, 3))):
                k.pipe([(u + 1.7 * j, z0 + .4, 1.0), (u + 1.7 * j, z1 + 2, 1.0)], .62, 5, (MACHINE, SHELL, TRIM)[j])
                less(k, -1, -2)
        for _ in range(n):
            w, f = min(r.uniform(4, 11), .8 * l), 4.0 * r.randrange(max(1, int((z1 - z0) / 4)))
            u = r.uniform(0, l - w)
            k.box(u, u + w, z0 + f + r.uniform(.2, .5), min(z1 + .5, z0 + f + 4 * r.choice((1, 1, 2)) - r.uniform(.2, .5)), -SUNK, r.uniform(*deep), r.choice((STONE, BANDS, SHELL, PIERS, HULL)), r.choice(PAINTS))
            less(k, 0)


def piece(k, o, z0, z1, r, much=1.0, hue=None, wall=STONE, open_=None, top=ROOF, deep=(1.2, 3.2)):
    """One tray of any outline, and what has been made of its fronts."""
    if len(o) == 4 and abs(o[0][1] - o[1][1]) < 1e-9 and abs(o[1][0] - o[2][0]) < 1e-9:
        k.box(o[0][0], o[1][0], o[1][1], o[2][1], z0, z1, wall, top)
    else:
        k.loft([(o, z0), (o, z1)], wall, top, TRIM)
    for i in range(len(o)):
        if open_ is None or open_[i]:
            front(k, o[i], o[(i + 1) % len(o)], z0, z1, r, much, hue, deep, .04 * (i % 3))


def rack(k, plan, z0, z1, r, hues, tall=(5, 9), gap=3.6, much=1.0, loose=1.8, light=.4, walls=FLATS, open_=(1, 1, 1, 1), most=None):
    """Trays one over the other up a height, none quite over the one below, never wider than they may be: plan(z) says
    how wide (x0, x1, y0, y1)."""
    z, i, q = z0, r.randrange(4), None
    while z < z1 - 6:
        h = 4.0 * r.randint(*tall) + gap if not k.far else 1e9
        if z1 - z - h < 4 * tall[0]:
            h = z1 - z
        q = [v + (r.uniform(0, loose) if o else 0) * s for v, s, o in zip(plan(z), (1, -1, 1, -1), (open_[3], open_[1], open_[0], open_[2]))]
        hue = hues[i % len(hues)] if r.random() < light else None
        piece(k, rect(*q), z, z + h - gap, r, much, hue, walls[i % len(walls)] if r.random() < .85 else BANDS, open_)
        z, i = z + h, i + 1
    return q


def drum(k, x, y, z, r, h, mat=SHELL):
    """A tank set down on a roof."""
    k.lathe([(r, z - SUNK), (r, z + h), (0, z + h + r * .35)], k.by(8, 5, 4), [mat, TRIM], (x, y))
    less(k, -1)


def yard(k, q, z, r, full=.85):
    """A terrace, lot by lot: huts, tanks, coolers, lanterns on a string."""
    if not k.near:
        return
    x0, x1, y0, y1 = q
    if min(x1 - x0, y1 - y0) < 2.5:
        return
    long = x1 - x0 > y1 - y0
    l, d = (x1 - x0, y1 - y0) if long else (y1 - y0, x1 - x0)
    u = r.uniform(.3, 2)
    while u < l - 4:
        w = min(r.uniform(6, 12), l - u)
        p = (x0 + u, x0 + u + w, y0, y1) if long else (x0, x1, y0 + u, y0 + u + w)
        cx, cy, m = (p[0] + p[1]) / 2, (p[2] + p[3]) / 2, min(w, d)
        what = r.random()
        if r.random() > full:
            pass
        elif what < .42:
            huts(k, p, z, r, r.choice((1, 1, 2)))
        elif what < .62:
            drum(k, cx, cy, z, m * r.uniform(.24, .36), r.uniform(3, 6), r.choice((SHELL, SHELL, HULL, PLATES)))
        elif what < .84:
            stand(k, cx - w * .36, cx + w * .3, cy - m * .3, cy + m * .3, z, z + r.uniform(1.8, 3.2), MACHINE, TRIM)
        else:
            a, b = ((p[0], cy, z + 4), (p[1], cy, z + 4)) if long else ((cx, p[2], z + 4), (cx, p[3], z + 4))
            lanterns(k, a, b, .8, 4, .28)
        u += w + r.uniform(1, 4)


def mono(k, o, steps, tall, cut=0.0, way=0.0, foot=UNDER, planed=3.0, start=None):
    """What belongs to those who own it: a black mass without a sill, its edges planed, its head cut aslant.
    steps: (height, share of the outline, how far it has moved); cut: how much higher one side of the head is, way:
    which. Returns its outline at each height."""
    e = None
    if not k.far:
        o, e = facet(o, planed)
    n = len(o)
    cx, cy = sum(p[0] for p in o) / n, sum(p[1] for p in o) / n
    at = lambda f, d=(0, 0): [(cx + (x - cx) * f + d[0], cy + (y - cy) * f + d[1]) for x, y in o]
    f0, d0 = steps[0][1], (steps[0][2] if len(steps[0]) > 2 else (0, 0))
    rings = [(at(f0, d0), start if start is not None else -.35 * tall)] + ([(at(f0, d0), 0)] if start is None else [])
    rings += [(at(s[1], s[2] if len(s) > 2 else (0, 0)), s[0]) for s in steps]
    k.loft(rings, ([foot] if start is None else []) + [WATER], TRIM, TRIM, (0,), e)
    if cut:
        top, h = rings[-1]
        a = [x * math.cos(way) + y * math.sin(way) for x, y in top]
        lo, hi = min(a), max(a)
        v = [(x, y, h - .5) for x, y in top] + [(x, y, h + .5 + (q - lo) / (hi - lo) * cut) for (x, y), q in zip(top, a)]
        k.put(v, [(tuple(reversed(range(n))), TRIM, 0, None), (tuple(range(n, 2 * n)), WATER, 0, None)] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), WATER, 0, None) for i in range(n)])
    return at


def belt(k, o, z, hue=None, high=7.0):
    """A storey of plant round a black mass: louvres between two ledges, a line of light under it."""
    k.prism(grown(o, .6), z, z + high, MACHINE, TRIM, TRIM)
    if k.near:
        for y in (z - .8, z + high - .4):
            k.prism(grown(o, 1.1), y, y + 1.3, TRIM, TRIM, TRIM)
    if hue is not None:
        g = grown(o, .9)
        for i in range(len(g)):
            if math.dist(g[i], g[(i + 1) % len(g)]) > 5:
                tube(k, (*g[i], z - 1.3), (*g[(i + 1) % len(g)], z - 1.3), k.by(.3, .4, .6), hue)


def lift(k, a, b, z0, z1, r, cabins=5):
    """In the open, against a front (a, b: its rails, seen from above): two rails, cabins alight."""
    (ax, ay), (bx, by) = a, b
    for x, y in (a, b):
        k.box(x - .5, x + .5, y - .5, y + .5, z0, z1, TRIM)
        less(k, 0)
    if k.near:
        for i in range(cabins):
            z = lerp(z0, z1 - 8, (i + r.random()) / cabins)
            stand(k, min(ax, bx) - (.0 if ax != bx else 1.6), max(ax, bx) + (0 if ax != bx else 1.6), min(ay, by) - (0 if ay != by else 1.6), max(ay, by) + (0 if ay != by else 1.6), z, z + 6, BANDS, TRIM)


def line(k, pts, w, hue):
    """A line of light through points."""
    for a, b in zip(pts, pts[1:]):
        tube(k, a, b, w, hue)


# ---- Towers ----

def tour1(k, p, s):
    """Three racks set round a well as the arms of a mill, each running on past the next: between them, from the deep up,
    the light of the well. They go back step by step, a yard on every step, and end one after another."""
    r, t = random.Random(s * 13 + 1), 860.0
    hues = (MAG, CYAN)
    steps = (88, 188, 312, 450, 596, 712)
    f = lambda z: 1 - .72 * max(z - 60, 0) / 800
    level = lambda z: max((q for q in steps if q <= z + 1), default=60)

    def plan(z, inner=0.0, smooth=False):
        # (Where it begins on the left: clear of the end of its neighbour.)
        g = f(z if smooth else level(z))
        R, D = 38 * g, 19 * (1 - .52 * (1 - g) / .72)
        return (-max(2.5, (1.5 * (R - D) - 3) / .866) + inner, 62 * g - inner, -R + inner, -R + D - inner * .5)
    tops = (806, 596, 392)
    with k.heap("body"):
        o = [q for i in range(3) for q in turned([(-30, -46), (58, -46)], i * TAU / 3)]
        k.loft([(o, -.35 * t), (o, 0), (o, 60)], [UNDER, PIERS], ROOF, TRIM)
        for i, top in enumerate(tops):
            with k.at(turn=i * TAU / 3):
                if k.far:
                    zs = [z for z in (50, 262, 470, 700) if z < top - 100]
                    with laid(k):
                        for z0, z1 in zip(zs, zs[1:] + [top]):
                            k.box(*plan(z0 + 80), z0 - 2, z1, (PLATES, STONE, PIERS)[(i + zs.index(z0)) % 3], ROOF)
                else:
                    k.loft([(rect(*plan(z, 2.4, True)), z) for z in (50, .55 * top, top - 5)], PLATES, ROOF, TRIM)
    with laid(k):
        # The foot: two storeys of yards that go round it.
        for z0, z1, g in ((59, 74, .93), (73, 88, .84)):
            piece(k, [(x * g, y * g) for x, y in o], z0, z1, r, 1.0, hues[z1 > 80], (STONE, PIERS)[z1 > 80])
        for i, top in enumerate(tops):
            with k.at(turn=i * TAU / 3):
                last = None
                for z0, z1 in zip(steps, steps[1:] + (999,)):
                    z1 = min(z1, top)
                    if z0 >= top - 20:
                        break
                    q = plan(z0)
                    if k.far:
                        break
                    if last:
                        yard(k, (q[1] + .8, last[1] - .8, last[2] + 1, q[3]), z0 - 1, r)
                        yard(k, (q[0] + 2, q[1], last[2] + .8, q[2] - .6), z0 - 1, r)
                    rack(k, lambda z: q, z0 - 1 if last else 87.5, z1 - 1 + 3.6, r, hues[i % 2:] + hues[:i % 2], (4, 8), much=.95, light=.3, loose=2.6, open_=(1, 1, 1, 1) if z0 >= (312, 590, 999)[i] else (1, 1, 0, 0))
                    last = q
                x = lambda z: plan(z)[1] + 1.4
                y = lambda z: (plan(z)[2] + plan(z)[3]) / 2
                # The end of each: letters from top to bottom.
                for j, z in enumerate((92, 316, 454)):
                    if z + 80 < top and not (k.far and j):
                        with k.wall((x(z), y(z) - 1), (x(z), y(z) + 1)):
                            blade(k, 1, z, z + r.uniform(66, 84), .2, 7.5 - j, (hues[(i + j) % 2], ACID)[j == 1], 1.6)
                if k.far:
                    continue
                # The light of the well, on the inner edge of each.
                m = k.by(6, 4, 1)
                line(k, [(plan(z, 0, True)[0] - .8, plan(z, 0, True)[3] + 1.6, z) for z in (lerp(76, top - 6, j / m) for j in range(m + 1))], k.by(.7, .9, 1.2), hues[i % 2])
                if i < 2:
                    q = plan((180, 270)[i])
                    with k.wall((q[1] - 40, q[2] - 2.6), (q[1] - 8, q[2] - 2.6)):
                        screen(k, 2, 30, (194, 290)[i], (232, 344)[i], 1.2, i, frame=1.0)
                if k.near:
                    # Bridges across the well.
                    for j in range(5):
                        z = lerp(130, min(top, 600), (j + r.random() * .6) / 5)
                        q = plan(z)
                        k.box(-2 + 3 * j % 7, 2 + 3 * j % 7, q[3] - 1, q[3] + 1.8 * abs(q[3]), z, z + 3.6, BANDS, ROOF)
                q = plan(top - 1)
                yard(k, (q[0] + 2, q[1] - 14, q[2] + 1, q[3] - 1), top - 1, r)
                crown(k, q[1] - 7, (q[2] + q[3]) / 2, 9 - i, top - 1, r, hues[i % 2])
                k.mast(q[1] - 7, (q[2] + q[3]) / 2, top - 1, 1.5 - .3 * i, (54, 44, 34)[i], 5)


def tour2(k, p, s):
    """A black needle of the owners, and the hill of flats that has climbed it since: a stair of roofs winds round it,
    each house over the last, thinner and thinner, until only the needle goes on."""
    r, t = random.Random(s * 17 + 3), 720.0
    hues = (CYAN, ACID)
    half = lambda z: lerp(31, 13, z / 640)
    n = 19
    top = lambda i: 88.0 + 25 * i if i >= 0 else 40.0
    out = lambda i: half(top(i)) + 58 * (1 - i / (n + 1.0)) ** 1.05
    with k.heap("body"):
        o = rect(-31, 31, -31, 31)
        at = mono(k, o, [(z, half(z) / 31) for z in ((0, 200, 420, 640) if not k.far else (0, 640))], t, 58, .9, start=-.35 * t)
        o = rect(-86, 86, -86, 86)
        k.loft([(o, -.35 * t), (o, 0), (o, 56)], [UNDER, PIERS], ROOF, TRIM)
    with laid(k):
        for i in range(n):
            if k.far and i not in (0, 1, 2, 3, 6, 9, 12, 15):
                continue
            z0, z1, E = top(i - 4) if i > 3 else 55.5, top(i), out(i)
            I = half(z1) - 3
            with k.at(turn=i * PI / 2):
                if k.far:
                    k.box(-I, E, -E, -I, 55.8, z1, FLATS[i % 4], ROOF)
                    continue
                # (Each as deep all the way down: its roof is a yard for the one that comes to stand behind.)
                q = rack(k, lambda z: (-I, E, -E, -I), z0, z1 + 3.6, r, hues, (6, 11), much=.75, loose=1.6, open_=(1, 1, 0, 0), light=.35)
                if i + 4 < n:
                    d = out(i + 4)
                    yard(k, (q[0] + 2, q[1] - 1, q[2] + .8, -d - 1.2), z1, r)
                    yard(k, (d + 1.2, q[1] - .8, -d, -I - 2), z1, r)
                else:
                    yard(k, (q[0] + 2, q[1] - 1, q[2] + 1, -half(z1) - 1), z1, r)
                if i % 4 == 1 and k.near:
                    pylon(k, E - 4, -E + 4, 5, z1 - 1, z1 + r.uniform(20, 34), r, hues[i % 2])
                if i % 3 == 0:
                    # A sign at the corner, one house high.
                    ads(k, [(E + 1, -E + 8, 0, z1 - r.uniform(60, 80))], r, (hues[i % 2], MAG), (6, 8), (48, 62))
                if i in (6, 11):
                    with k.wall((-I, -E - 3), (E, -E - 3)):
                        screen(k, 8, 8 + .55 * E, z1 - 42, z1 - 10, 1.2, i % 5, frame=1.0)
        # The needle: one line of light down two of its edges, belts of plant, the lift.
        for a, b in ((1, 1), (-1, -1)):
            line(k, [(a * (half(z) - .2), b * (half(z) - .2), z) for z in (300, 640)], k.by(.8, 1.0, 1.4), CYAN)
        if k.far:
            return
        for z in (560, 612):
            belt(k, at(half(z) / 31), z, CYAN)
        lift(k, (-4, -half(470) - 1), (4, -half(470) - 1), 430, 606, r, 4)
        k.mast(7, 9, 676, 1.3, 42, 5)


def tour3(k, p, s):
    """Three black blades set back to back, unlike in height, their edges swept from the street to the sky; in the
    valleys between them the flats have silted up."""
    r, t = random.Random(s * 19 + 5), 760.0
    wings = ((.35, 716, 74, 10.5), (.35 + TAU / 3, 566, 72, 11.5), (.35 + 2 * TAU / 3, 430, 73, 12.5))
    edge = lambda z, h, a: 9 + (a - 9) * (1 - min(1, z / h)) ** 1.7
    with k.heap("body"):
        o = ring(0, 0, 76, 12 if not k.far else 6, .1)
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
        for turn, h, a, w in wings:
            with laid(k) if k.far else k.heap("body"), k.at(turn=turn):
                m = k.by(12, 7, 3)
                rings = []
                for j in range(m + 1):
                    z = h * (j / m) ** 1.15
                    g, u = edge(z, h, a), w * lerp(1, .55, z / h)
                    rings.append(([(0, -u), (g - 2.2, -u), (g, -u * .35), (g, u * .35), (g - 2.2, u), (0, u)] if not k.far else [(0, -u), (g, -u), (g, u), (0, u)], z))
                k.loft([(rings[0][0], 40)] + rings[1 if rings[1][1] > 41 else 2:], WATER, WATER, TRIM, (0,), [0, 2, 0, 2, 0, 0] if not k.far else None)
        o = ring(0, 0, 13, 6 if not k.far else 3, .35)
        k.loft([(o, 40), (o, 300), ([(x * .5, y * .5) for x, y in o], 700), ([(x * .22, y * .22) for x, y in o], 736)], [TRIM, PLATES], TRIM, TRIM)
    with laid(k):
        for i, (turn, h, a, w) in enumerate(wings):
            hue = (CYAN, CYAN, MAG)[i]
            with k.at(turn=turn):
                m = k.by(16, 8, 3)
                line(k, [(edge(z, h, a) + .3, 0, z) for z in (lerp(64, h, j / m) for j in range(m + 1))], k.by(.7, .9, 1.4), hue)
                if k.far:
                    continue
                for z in range(150, int(h) - 40, 92):
                    z += .3 * i
                    g, u = edge(z, h, a), w * lerp(1, .55, z / h)
                    k.box(4, g + .8, -u - .8, u + .8, z, z + 7, MACHINE, TRIM)
                    if k.near:
                        k.box(4, edge(z - 1, h, a) + 1.4, -u - 1.4, u + 1.4, z - 1, z + .4, TRIM)
                        k.box(4, g + 1.2, -u - 1.2, u + 1.2, z + 6.6, z + 7.9, TRIM)
                        # Someone has let its roof-line to people of less means.
                        for j in range(4):
                            v = r.uniform(8, max(9, g - 14))
                            c = r.choice((-1, 1))
                            y = sorted((c * u * .9, c * (u + r.uniform(1.5, 4))))
                            k.box(v, v + r.uniform(4, 9), *y, z + 8 + .13 * j, z + r.choice((12, 16)) + .13 * j, r.choice((STONE, SHELL, HULL, BANDS)), r.choice(PAINTS))
                            less(k, 2 if c > 0 else 4)
                if i < 2:
                    u = w * lerp(1, .55, 260 / h) + .2
                    with k.wall((10, -u), (40, -u)) if i == 0 else k.wall((40, u), (10, u)):
                        screen(k, 2, 24, 262, 300 + 50 * (1 - i), 1.6, 2 * i, frame=1.0)
                k.mast(5, 0, h - 1, 1.2, (43, 34, 26)[i], 5)
        if not k.far:
            # Its head: hoops, a few cabins that hang on the shaft.
            for i, z in enumerate((604, 640, 676, 706)):
                o = ring(0, 0, 12.5 - 1.6 * i, 6, .35)
                k.prism(o, z, z + 5, (BANDS, MACHINE)[i % 2], TRIM, TRIM)
                g = grown(o, .4)
                for j in range(6):
                    tube(k, (*g[j], z - .4), (*g[(j + 1) % 6], z - .4), k.by(.25, .35, .5), CYAN)
        if k.near:
            # The rim of the foot: what has been put up round it.
            for i in range(3):
                with k.at(turn=.35 + TAU / 6 + i * TAU / 3 + PI / 2):
                    yard(k, (-30, 30, -71, -63), 58, r, 1)
        for i, h in enumerate((236, 336, 180)):
            with k.at(turn=.35 + TAU / 6 + i * TAU / 3 - PI / 2 + PI):
                f = lambda z: (1 - z / (h * 1.9)) ** 1.0
                plan = lambda z: (-46 * f(z), 46 * f(z), -64 * f(z), -5)
                if k.far:
                    k.box(-32, 32, -46, -5, 57, h * .9, (STONE, PIERS, STONE)[i], ROOF)
                    continue
                z, last = 57.5 + .23 * i, None
                while z < h - 10:
                    z1 = z + 4.0 * r.choice((5, 6, 7))
                    q = plan(z)
                    if last:
                        yard(k, (q[0], q[1], last + .8, q[2] - .8), z, r, .8)
                    rack(k, lambda y: q, z, z1 + 3.6, r, (MAG, ACID), (5, 8), much=1.0, open_=(1, 1, 0, 1), light=.5)
                    last, z = q[2], z1
                yard(k, (q[0] + 2, q[1] - 2, q[2] + 1, q[2] + 12), z, r)
                if k.near:
                    pylon(k, 0, q[2] + 14, 6, z - 1, z + 34, r, MAG)
                q = plan(120)
                ads(k, [(q[1] * .6, q[2] - 3, -PI / 2, 92), (-q[1] * .7, q[2] + 1, -PI / 2, 110)], r, (RED, ACID), (6, 7.5), (44, 60))


def tour4(k, p, s):
    """A house of offices that turns: each owner had his floors set a few degrees off those below, to have a view of his
    own. On the corners that are left over, a stair of gardens and huts winds up to the roof."""
    r, t = random.Random(s * 23 + 7), 600.0
    hues = (CYAN, MAG)
    m = 15
    zs = [84 + 32.6 * i for i in range(m + 1)]
    half = lambda z: 47 - 31 * (z / 580) ** .85
    way = lambda i: .12 + .135 * i
    with k.heap("body"):
        o = square(0, 0, 126)
        o = facet(o, 16)[0]
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
        c = k.by(12, 8, 4)
        k.loft([(ring(0, 0, half(z) * (.93 if c > 4 else 1.2), c, PI / 4), z) for z in (40, 300, 578)], TRIM, ROOF, TRIM)
    with laid(k):
        for j, (e, z0, z1) in enumerate(((58, 57.5, 71), (52, 70.5, 83))):
            piece(k, facet(square(0, 0, 2 * e), 14)[0], z0, z1, r, .9, hues[j], (STONE, PIERS)[j])
            if k.near:
                for i in range(4):
                    with k.at(turn=i * PI / 2):
                        yard(k, (-e + 16, e - 16, -e + 1, -e + 5), z1, r, .7)
        step = k.by(1, 1, 3)
        for i in range(0, m, step):
            z0, z1 = zs[i], zs[min(i + step, m)] - (4.4 if not k.far else 0)
            H = half(z0)
            poor = i % 5 == 3
            with k.at(turn=way(i + (step - 1) / 2)):
                if k.far:
                    k.box(-H, H, -H, H, z0, z1, WATER, TRIM)
                    continue
                o = square(0, 0, 2 * H)
                if poor:
                    piece(k, square(0, 0, 2 * H - 1.5), z0, z1, r, 1.5, None, STONE)
                else:
                    o_, e = facet(o, 2.4)
                    k.loft([(o_, z0), (o_, z1)], WATER, DECK, TRIM, (0,), e)
                g = grown(o, .3)
                for j in range(4):
                    tube(k, (*g[j], z0 - .5), (*g[(j + 1) % 4], z0 - .5), k.by(.32, .42, .5), hues[i % 2])
                if k.near:
                    # The slot between two houses: frames, plant.
                    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        h = H - 3
                        stand(k, sx * h - .8, sx * h + .8, sy * h - .8, sy * h + .8, z1, z1 + 4.4, TRIM)
                    if not poor:
                        for q in range(4):
                            with k.at(turn=q * PI / 2):
                                # A few ribs, a loggia cut across a corner, a storey let to someone.
                                for x in (-.62, -.2, .22, .64):
                                    k.box(x * H - .35, x * H + .35, -H - .7, -H + SUNK, z0 + .5, z1 - .5, TRIM)
                                    less(k, 0, 1, 4)
                                for _ in range(r.choice((1, 2, 3, 4))):
                                    x = r.uniform(-H + 3, H - 14)
                                    z = z0 + 4 * r.randrange(6)
                                    k.box(x, x + r.uniform(5, 13), -H - r.uniform(1.3, 3.4), -H + SUNK, z + .3, z + r.choice((3.8, 3.8, 7.7)), r.choice((BANDS, STONE, SHELL, HULL)), r.choice(PAINTS))
                                    less(k, 4)
                                if r.random() < .4:
                                    x = r.uniform(-H + 4, H - 4)
                                    k.pipe([(x, -H - .9, z0 + 1), (x, -H - .9, z1 + 3)], .6, 5, r.choice((SHELL, MACHINE)))
                                    less(k, -1, -2)
                # What is left over at the corners of the one below.
                for c in range(4 if k.near else 0):
                    with k.at(turn=c * PI / 2 + PI / 4):
                        R = H * 1.414
                        if c == 0:
                            # The stair: a house hung on the same corner all the way up.
                            k.box(R - 9, R + 3.5, -5, 5, z0 + 1, z0 + r.choice((13, 17, 21)), r.choice((STONE, PIERS, BANDS)), ROOF)
                            k.box(R - 8, R + 4.2, -3, 6, z0 + 5, z0 + 9, r.choice(PAINTS), TRIM)
                            k.box(R - 6, R + 4.6, -5.8, 2, z0 + 13.2, z0 + 17, r.choice((SHELL, HULL, BANDS)), ROOF)
                            drum(k, R - 4, 1, z1, 2, 3.6, SHELL)
                        elif r.random() < .75:
                            stand(k, R - 8, R - 3.4, -2.5, 2.5, z1, z1 + 3.2, r.choice((STONE, PLATES, HULL, SHELL)), ROOF)
        for j, z in enumerate((140, 270, 400)):
            i = min(m - 1, max(q for q in range(m) if zs[q] <= z))
            H = half(zs[i])
            if not k.far:
                with k.at(turn=way(i) + PI / 2 * j), k.wall((-H, -H - 2.4), (H, -H - 2.4)):
                    screen(k, H * .4, H * 1.45, zs[i] + 3, zs[i] + 26, 1.6, (0, 2, 4)[j], frame=.8)
            ads(k, [(half(z) * 1.3 * math.cos(2.2 * j), half(z) * 1.3 * math.sin(2.2 * j), 2.2 * j, z - 60)], r, (RED, ACID), (7, 9), (56, 76))
        crown(k, 0, 0, 14, 577, r, CYAN) if not k.far else None
        k.mast(3, 2, 576, 1.0, 23.8, 5)


def tour5(k, p, s):
    """A sail nine hundred metres high: a mast that bears the letters of its owner, and behind it storey upon storey of
    flats cut to one long curve that a line of light runs up."""
    r, t = random.Random(s * 29 + 3), 900.0
    hues = (CYAN, MAG)
    long = lambda z: 90 * (1 - (max(z - 40, 0) / 830) ** 1.45) + 2
    deep = lambda z: lerp(17, 6, z / 860)

    def hull(z, inner=0.0):
        d, x = deep(z) - inner, 40 - long(z) + inner
        n, e = min(7, .4 * (40 - x)), 40.1 - .6 * inner
        return [(x + n, -d), (e, -d), (e, d), (x + n, d), (x, d * .35), (x, -d * .35)]
    with k.heap("body"):
        o = facet(rect(-57, 57, -30, 30), 9)[0]
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
        zs = (40, 160, 300, 440, 560, 660, 740, 800, 846) if not k.far else (40, 330, 600, 760, 846)
        k.loft([(hull(z, 1.6 if not k.far else 0), z) for z in zs], (PLATES, STONE)[k.far], ROOF, TRIM)
        k.loft([(rect(38, 52, -5.5, 5.5), 40), (rect(38, 47, -4, 4), 520), (rect(38, 42.5, -2, 2), 868)], TRIM, TRIM, TRIM)
    with laid(k):
        for e, (z0, z1) in enumerate(((57.5, 70), (69.5, 82))):
            piece(k, rect(-54 + 4 * e, 55 - 2 * e, -27 + 4 * e, 27 - 4 * e), z0, z1, r, 1.0, hues[e], (STONE, PIERS)[e])
        if k.near:
            for y in (-1, 1):
                yard(k, (-48, 50, *sorted((y * 18, y * 22.4))), 82, r, .7)
        z, i = 82.0, 0
        while z < 836 and not k.far:
            h = 4.0 * r.choice((7, 9, 11, 13)) * lerp(1, .7, z / 850)
            h = 4 * round(h / 4)
            if z + h > 824:
                h = 846 - z
            o = hull(z + h * .5, r.uniform(-.4, .8))
            piece(k, o, z, z + h, r, 1.35, hues[i % 2] if i % 3 == 0 else None, (STONE, PIERS, STONE, PLATES, BANDS)[r.randrange(5)], (1, 0, 1, 1, 1, 1), deep=(1.1, 2.8))
            # The batten: a boom that goes out over the curve, what blows about it.
            x = o[4][0]
            k.box(x - 4.5, 50 - 8 * z / 860, -1.1, 1.1, z + h + .4, z + h + 2.6, TRIM)
            if k.near:
                for y in (-1, 1):
                    k.box(x + 5, 40, *sorted((y * (deep(z) - 3), y * (deep(z) - 1.5))), z + h - .1, z + h + 4.6, MACHINE, TRIM)
                    less(k, 0, 1)
                cable(k, (x - 4.2, 0, z + h + 1.5), (x - 1, 0, max(z + h * .3, z + 3)), 0, .16, 1)
            z, i = z + h + 4.4, i + 1
        # The curve, in one line of light.
        m = k.by(22, 11, 4)
        line(k, [(40 - long(z) - 4.6, 0, z) for z in (lerp(78, 852, (j / m) ** .9) for j in range(m + 1))], k.by(.5, .7, 1.2), CYAN)
        # The mast: letters, one word over the other; the lift that serves it.
        for j in range(k.by(5, 5, 2)):
            z0 = 100 + 138 * j if not k.far else 110 + 320 * j
            x = 51.6 - 9.4 * z0 / 860
            with k.wall((x, -1), (x, 1)):
                blade(k, 1, z0, z0 + (118 if not k.far else 290), .6, 7.6 - .6 * j, (MAG, ACID, MAG, CYAN, MAG)[j], 1.5)
        if k.far:
            return
        for y in (-1, 1):
            lift(k, (42, y * 9), (47, y * 9), 82, 420, r, 5)
        for j, y in enumerate((-1, 1)):
            d = deep(250 + 130 * j) + 3.2
            with k.wall(*(((-26, -d), (14, -d)) if y < 0 else ((20, d), (-14, d)))):
                screen(k, 2, 32, 232 + 130 * j, 268 + 130 * j, 1.0, 1 + 2 * j, frame=1.0)
        for j in range(k.by(9, 4, 0)):
            z = 150 + 76 * j
            k.box(37, 51 - 9 * z / 860, -6.4 + 3 * z / 860, 6.4 - 3 * z / 860, z, z + 2, TRIM)
        k.mast(40, 0, 867, 1.2, 33, 5)


def tour6(k, p, s):
    """Seven shafts in a bundle, spread at the foot like roots, each ending higher than the last; cabins of one size are
    plugged into them by the hundred, as many as were sold."""
    r, t = random.Random(s * 31 + 1), 700.0
    hues = (MAG, CYAN)
    tops = (664, 588, 512, 436, 362, 292, 226)
    away = lambda z: 13.5 + 15 * (1 - min(1, z / 330)) ** 1.7
    size = lambda z: lerp(9.2, 6.6, z / 660)

    def axis(i, z):
        if not i:
            return 0.0, 0.0
        a = i * TAU / 6 + .2
        return away(z) * math.cos(a), away(z) * math.sin(a)
    with k.heap("body"):
        o = ring(0, 0, 49, 6, .2)
        k.loft([(o, -.35 * t), (o, 0), (o, 57)], [UNDER, PIERS], ROOF, TRIM)
        n = 6
        for i, top in enumerate(tops if not k.far else ()):
            # (No two in one plane: each a little larger than the last.)
            zs = [z for z in (45, 120, 200, 330) if z < top - 20] + [top]
            k.loft([(ring(*axis(i, z), size(z) * (1 + .012 * i), n, .2), z) for z in zs], PLATES, ROOF, TRIM)
    with laid(k):
        for e, (z0, z1) in enumerate(((56.5, 68), (67.5, 80))):
            piece(k, ring(0, 0, 44 - 6 * e, 6, .2), z0, z1, r, 1.0, hues[e], (STONE, PIERS)[e])
        if k.far:
            for i, top in enumerate(tops):
                z = min(200, top - 60)
                k.loft([(ring(*axis(i, y), size(y) * 1.45, 4, .2 + i), y) for y in (45, z, top)], (STONE, PLATES)[i % 2], ROOF, TRIM)
            tube(k, (9, 0, 380), (7, 0, 640), 1.2, CYAN)
            return
        for i, top in enumerate(tops):
            low = 84
            for q in range(6):
                a = .2 + (q + .5) * TAU / 6
                # (Only those of its sides that look out.)
                if i and math.cos(a - (i * TAU / 6 + .2)) < .4:
                    continue
                z = low if i else 236 + 62 * ((q - 1) % 6) + 6
                paint = r.choice((STONE, STONE, HULL, PLATES, SHELL))
                j = 0
                while z < top - 7:
                    # Rows of eight, then a storey of plant.
                    x, y = axis(i, z)
                    R = size(z) * .866
                    with k.at(x, y, 0, a):
                        if k.near:
                            if j % 9 == 8:
                                k.box(R - .5, R + 2.2, -4.2, 4.2, z + .4, z + 3.4, MACHINE, TRIM)
                                less(k, 5)
                            elif r.random() < .70:
                                o = r.uniform(3.2, 5.4)
                                k.box(R - 1, R + o, -3.4, 3.3, z + .25, z + 3.75, paint if r.random() < .8 else r.choice((STONE, HULL, SHELL, PLATES)), ROOF)
                                less(k, 5)
                                if r.random() < .16:
                                    k.box(R + o - SUNK, R + o + .5, -2.4, 2.3, z + .9, z + 3.1, BANDS, TRIM)
                                    less(k, 5)
                        elif j % 18 == 0:
                            k.box(R - 1, R + 4.4, -3.4, 3.4, z, min(z + 68, top - 4), paint, ROOF)
                            less(k, 5)
                    z, j = z + 4.0, j + 1
            x, y = axis(i, top)
            w = size(top) * 1.3
            crown(k, x, y, w, top - .2, r, hues[i % 2]) if i < 5 or k.near else None
            if k.near:
                k.mast(x, y, top + 13, .8, 22 - 2 * i, 5)
        # The lines that feed them, in the hollows of the bundle.
        for i in range(1, 7):
            a = (i + .5) * TAU / 6 + .2
            top = min(tops[i], tops[i % 6 + 1]) + 30
            m = k.by(5, 3, 1)
            line(k, [((away(z) + 1.5) * math.cos(a), (away(z) + 1.5) * math.sin(a), z) for z in (lerp(82, top, j / m) for j in range(m + 1))], k.by(.4, .55, .8), hues[i % 2])
        ads(k, [(axis(1, 300)[0] + 12, axis(1, 300)[1], 0, 330), (axis(4, 200)[0] - 12, axis(4, 200)[1], PI, 200), (8, 0, 0, 540)], r, (ACID, RED), (6, 7), (70, 90))


def tour7(k, p, s):
    """An iron frame on four feet, wide astride the street and drawn together at the top, never clad: houses, a market, a
    garden and a chapel of screens have been hung inside it at different heights, with the sky between them."""
    r, t = random.Random(s * 37 + 9), 480.0
    hues = (ACID, MAG)
    half = lambda z: 7.5 + 38.5 * (1 - min(1, z / 432)) ** 1.35
    leg = lambda z: lerp(4.4, 2.0, z / 440)
    marks = (56, 108, 160, 212, 262, 310, 354, 396, 432)
    with k.heap("body"):
        o = rect(-52, 52, -52, 52)
        k.loft([(o, -.35 * t), (o, 0), (o, 50)], [UNDER, PIERS], ROOF, TRIM)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = lambda z: square(sx * half(z), sy * half(z), 2 * leg(z) * (1 if not k.far else 1.4))
            if k.far:
                with laid(k):
                    k.loft([(q(56), 48), (q(432), 432)], TRIM, TRIM, TRIM)
                continue
            k.loft([(q(56), 40)] + [(q(z), z) for z in (marks if k.near else (56, 160, 262, 432))[1:]], TRIM, TRIM, TRIM)
        k.box(-5, 5, -5, 5, 40, 440, PLATES, ROOF)
    # What hangs in it: from, to, share of the room there is, matter.
    hung = [(76, 118, .98, STONE), (134, 176, .96, PIERS), (194, 232, .98, STONE), (248, 288, .96, PLATES), (304, 338, 1.0, STONE), (352, 384, 1.0, PIERS), (396, 424, 1.0, BANDS)]
    with laid(k):
        piece(k, rect(-48, 47, -47, 48), 49.5, 62, r, .9, hues[0], STONE)
        for i, (z0, z1, f, wall) in enumerate(hung):
            H = half((z0 + z1) / 2) * f
            if k.far:
                k.box(-H, H, -H, H, z0, z1, wall, ROOF)
                continue
            z, j = z0, 0
            while z < z1 - 5:
                h = min(z1 - z, 4.0 * r.choice((3, 4, 5)))
                if z1 - z - h < 8:
                    h = z1 - z
                g = [H * r.uniform(.86, 1.04) for _ in range(4)]
                piece(k, rect(-g[0], g[1], -g[2], g[3]), z, z + h - 1.6, r, 1.5, hues[(i + j) % 2] if j == 0 else None, wall if r.random() < .6 else r.choice(FLATS))
                k.box(-H + 4, H - 4, -H + 4, H - 4, z + h - 1.7, z + h + .1, TRIM)
                less(k, 0, 1)
                z, j = z + h, j + 1
            z -= 1.6
            if k.near:
                e = min(g) - 1
                for sy in (-1, 1):
                    if e > 12:
                        yard(k, (-e, e, *sorted((sy * 6.5, sy * e))), z, r, .95)
                # It hangs: rods from its corners up to the frame.
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k.bar((sx * H * .8, sy * H * .8, z - 1), (sx * half(z1 + 14) * .98, sy * half(z1 + 14) * .98, z1 + 15), .7, .7, TRIM)
        if k.far:
            return
        # The frame: girders at each mark, braces in the fields left open.
        for j, (za, zb) in enumerate(zip(marks[1:], marks[2:])):
            a, b, w = half(za), half(zb), leg(za) * .7
            for q in range(4):
                with k.at(turn=q * PI / 2):
                    k.box(-a, a, -a - w * .7, -a + w * .7, za - w, za + w, TRIM)
                    if k.near or q % 2 == j % 2:
                        k.bar((-a, -a, za), (b, -b, zb), w, w * .8, TRIM)
                    if k.near:
                        k.bar((a, -a + .5, za), (-b, -b + .5, zb), w, w * .8, TRIM)
                        tube(k, (-a + 4, -a - w * .7 - .3, za), (a - 4, -a - w * .7 - .3, za), .2, hues[j % 2])
        # Up two of its feet a line of light; strings of lamps from foot to foot; screens in the lowest fields.
        for sx, sy, hue in ((-1, -1, ACID), (1, 1, MAG)):
            line(k, [(sx * (half(z) + leg(z) + .3), sy * (half(z) + leg(z) + .3), z) for z in marks[::k.by(1, 2, 4)]], k.by(.4, .5, .7), hue)
        for q, (z, w) in enumerate(((120, 26), (122, 22), (178, 18), (236, 16))):
            with k.at(turn=(0, PI, PI / 2, -PI / 2)[q]):
                y = -half(z) - 5.4
                with k.wall((-w / 2 - 2, y), (w / 2 + 2, y)):
                    screen(k, 2, w + 2, z, z + w * .62, .6, (0, 2, 3, 1)[q], frame=.8)
        if k.near:
            for z in (64, 121, 180, 236):
                h = half(z) - 4
                for a, b in (((-h, -h), (h, -h)), ((h, h), (-h, h)), ((h, -h), (h, h))):
                    lanterns(k, (*a, z + 6), (*b, z + 6), 4, 9, .4)
        ads(k, [(half(80) + 5, 10, 0, 78), (-half(140) - 5, -8, PI, 138), (6, half(200) + 5, PI / 2, 196)], r, (RED, ACID), (4.5, 5.5), (40, 56))
        crown(k, 0, 0, 11, 439, r, ACID)
        k.mast(0, 0, 452, .9, 27.5, 5)


def tour8(k, p, s):
    """The farm: eight-sided tiers, each narrower than the last, a ring of glass houses round the foot of every one, violet
    all night; the water they drink stands in the tank at the top."""
    r, t = random.Random(s * 41 + 5), 520.0
    hues = (MAG, CYAN)
    n = 8
    lows = (58, 104, 154, 206, 258, 308, 354, 396)
    rad = (59.5, 52, 45, 38.5, 32.5, 27, 22, 17.5)
    turn = PI / 8
    with k.heap("body"):
        o = ring(0, 0, 65, n, turn)
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
        for i, (z, R) in enumerate(zip(lows, rad)):
            if not k.far:
                k.loft([(ring(0, 0, R - 5.5, n, turn), z - 4 - .1 * i), (ring(0, 0, R - 5.5, n, turn), (lows + (430,))[i + 1] - .5)], FLATS[i % 4], ROOF, TRIM)
    with laid(k):
        for i, (z, R) in enumerate(zip(lows, rad)):
            z1 = (lows + (430,))[i + 1]
            o, u = ring(0, 0, R, n, turn), ring(0, 0, R - 5.6, n, turn)
            if k.far:
                if i % 2 == 0:
                    k.loft([(ring(0, 0, R - 1, n, turn), z - 1), (ring(0, 0, R - 1, n, turn), (lows + (430, 430))[i + 2])], FLATS[i // 2], ROOF, TRIM)
                continue
            # The tier: flats over the glass, slid a little storey by storey.
            zf = z + 13
            m = k.by(2, 1, 1)
            for j in range(m):
                za, zb = lerp(zf, z1, j / m), lerp(zf, z1, (j + 1) / m)
                g = [(x * f, y * f) for (x, y), f in zip(o, [r.uniform(.955, .99) for _ in o])]
                piece(k, g, za, zb - (1.2 if j < m - 1 else 0), r, 1.35, None, FLATS[(i + j) % 4])
            # The glass: leans on the wall, its ribs of iron, a gutter lit from below.
            for q in range(n):
                a, b, c, d = o[q], o[(q + 1) % n], u[q], u[(q + 1) % n]
                l = math.dist(a, b)
                w = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
                h = .5 * (l - math.dist(c, d))
                p0 = (a[0] + w[0] * .5, a[1] + w[1] * .5, z + .9)
                up = (c[0] + w[0] * h - a[0], c[1] + w[1] * h - a[1], 11.0)
                board(k, p0, (w[0] * (l - 1), w[1] * (l - 1), 0), up, TUBE, GROW, (l - 1, 12.4), .5, edge=BANDS)
                less(k, 1)
                if k.near:
                    for e in range(1, 5):
                        x = lerp(.5, l - .5, e / 5)
                        q0 = (a[0] + w[0] * x, a[1] + w[1] * x, z + .8)
                        k.bar(q0, (q0[0] + up[0], q0[1] + up[1], z + 12), .35, .5, TRIM)
                        less(k, 0, 1)
                    k.bar((p0[0] + up[0] / 2, p0[1] + up[1] / 2, z + 6.5), (p0[0] + up[0] / 2 + w[0] * (l - 1), p0[1] + up[1] / 2 + w[1] * (l - 1), z + 6.5), .35, .4, TRIM)
                    # On the walk before the glass: tanks, huts, trees in boxes.
                tube(k, (*grown(o, .5)[q], z + .4), (*grown(o, .5)[(q + 1) % n], z + .4), k.by(.24, .36, .5), hues[i % 2])
            if k.near:
                # Under each ring a walk of iron, beds on it.
                k.prism(grown(o, 1.5), z - .6, z + .1, TRIM, DECK, TRIM)
            # Mains that bring the water down.
            for q in range(k.by(4, 2, 0)):
                a = turn + PI / 8 + (q * 2 + i % 2) * PI / 4
                c, d = (R * .924 + .6), z1 + 2
                x0, y0 = c * math.cos(a), c * math.sin(a)
                k.pipe([(x0, y0, z + 11), (x0, y0, d)], 1.1, k.by(6, 4, 3), (HULL, SHELL)[q % 2])
                less(k, -1, -2)
        # The tank, on its frame.
        if k.far:
            return k.lathe([(9, 429), (9, 476), (1.5, 484), (0, 512)], 5, [SHELL, HULL, TRIM])
        k.lathe([(4, 429), (4, 438), (9.6, 442), (10, 444), (10, 472), (7.6, 478), (2.2, 484), (1.5, 500)], k.by(16, 10, 5), [TRIM, TRIM, SHELL, SHELL, HULL, HULL, TRIM], top=TRIM)
        for q in range(k.by(8, 4, 0)):
            a = q * TAU / k.by(8, 4, 1) + turn
            k.bar((9.4 * math.cos(a), 9.4 * math.sin(a), 429), (9.4 * math.cos(a), 9.4 * math.sin(a), 444), 1.1, 1.1, TRIM)
        for z, hue in ((444.5, MAG), (471, CYAN)):
            o = ring(0, 0, 10.7, 8, turn)
            for q in range(8):
                tube(k, (*o[q], z), (*o[(q + 1) % 8], z), k.by(.35, .45, .6), hue)
        k.mast(0, 0, 499, .9, 20.5, 5)
        for q, (i, a) in enumerate(((1, 0), (2, PI / 2), (3, PI), (4, -PI / 2), (0, PI))):
            R = rad[i] * .924
            ads(k, [((R + 1.5) * math.cos(a), (R + 1.5) * math.sin(a), a, lows[i] + 15)], r, ((ACID, RED)[q % 2],) * 2, (4.5, 5.5), (28, 33))
        for q, i in enumerate((1, 3)):
            R = rad[i] * .924 + 3.6
            a = (-PI / 4, 3 * PI / 4)[q]
            with k.at(turn=a + PI / 2), k.wall((-13, -R), (13, -R)):
                screen(k, 3, 23, lows[i] + 17, lows[i] + 32, 1.0, 1 + q, frame=.8)


def tour9(k, p, s):
    """Four stairs that climb from four streets to one roof: every step is a market under awnings, with the flats of those
    who sell there below it; at the crossing a tower of plant and signs."""
    r, t = random.Random(s * 43 + 7), 360.0
    hues = (RED, ACID)
    arms = ((0, 84, 27, 8, 262), (PI / 2, 81, 24, 7, 232), (PI, 83, 25, 6, 200), (-PI / 2, 82, 26, 7, 246))
    with k.heap("body"):
        o = rect(-60, 60, -60, 60)
        k.loft([(o, -.35 * t), (o, 0), (o, 48)], [UNDER, PIERS], ROOF, TRIM)
        k.box(-86, 86, -31, 31, -.35 * t + 1, 56, PIERS, ROOF)
        k.box(-30, 30, -85, 85, -.35 * t + 2, 57, PIERS, ROOF)
        k.box(-19, 19, -18, 18, 40, 318, PLATES, ROOF)
    with laid(k):
        for i, (turn, a, w, m, top) in enumerate(arms):
            with k.at(turn=turn):
                m0 = m
                if k.far:
                    m = 3
                last = None
                for j in range(m):
                    f, g = j / m, (j + 1) / m
                    x1, W = lerp(a, 18, f ** .92), w * lerp(1, .62, f)
                    z0, z1 = lerp(56, top, f) + .04 * i, lerp(56, top, g) + .04 * i
                    q = rect(10, x1, -W, W)
                    if k.far:
                        k.box(10, x1, -W, W, 50, z1, FLATS[(i + j) % 4], ROOF)
                        continue
                    piece(k, q, z0 - .5 - 3 * (j > 0), z1, r, .75, hues[(i + j) % 2], FLATS[(i + j) % 4], (1, 1, 1, 0))
                    x2 = lerp(a, 18, g ** .92)
                    if not k.near:
                        continue
                    # The market on it: rows of awnings, each lit from under; a stair of iron up its middle.
                    y = -W + 1.5
                    while y < W - 5:
                        d = r.uniform(5, 8)
                        if abs(y + d / 2) > 4.5 and y + d < W:
                            e = r.uniform(.55, .92) * (x1 - x2)
                            stand(k, x2 + .5, x2 + e, y + .4, y + d - .4, z1, z1 + .9, r.choice(PAINTS), TRIM)
                            h = r.uniform(3.2, 5)
                            v = [(x2 - .1, y, z1 + h + 1.2), (x2 + e + 1, y, z1 + h - .8), (x2 + e + 1, y + d - .3, z1 + h - .8), (x2 - .1, y + d - .3, z1 + h + 1.2)]
                            c = r.choice((SHELL, HULL, SHELL, PLATES))
                            k.put(v + [(x_, y_, z_ - .15) for x_, y_, z_ in v], [((0, 1, 2, 3), c, 0, None), ((7, 6, 5, 4), LAMP, 0, None), ((1, 5, 6, 2), c, 0, None)])
                            if r.random() < .5:
                                with k.wall((x2 + e + 1.1, y), (x2 + e + 1.1, y + d - .3)):
                                    board(k, (.4, z1 + h - .9, .1), (d - 1.2, 0, 0), (0, 1.5, 0), 1, r.choice((RED, ACID, MAG)), (4, 1), .2)
                        y += d + r.uniform(.3, 1)
                    k.bar((x1 + 3, 0, z0 + 4 if j else z1 - 14), (x1 - 4, 0, z1 + .3), 3.4, .8, TRIM)
        # The crossing: plant, storey over storey, narrower as it goes.
        if k.far:
            k.box(-15, 15, -14, 14, 317, 334, MACHINE, TRIM)
            return
        z, j = 200.0, 0
        while z < 316:
            h = (20, 24, 16)[j % 3]
            g = lerp(24, 19.6, (z - 200) / 116)
            piece(k, rect(-g, g, -g + 1, g - 1), z, min(z + h, 318) - 2, r, 1.7, hues[j % 2], (MACHINE, STONE, PLATES)[j % 3])
            z, j = z + h, j + 1
        for j, (x, y, h) in enumerate(((-9, -8, 334), (8, -7, 326), (0, 9, 330))):
            k.lathe([(6, 317.5), (6, h - 4), (4, h), (4, h + 1)], k.by(12, 7, 4), [(SHELL, HULL, SHELL)[j], TRIM], (x, y))
        k.mast(0, 0, 317, 1.1, 42.5, 5)
        # In the angles, over the low roofs: pylons, tents, screens turned to the streets.
        for q in range(4):
            with k.at(turn=q * PI / 2):
                piece(k, rect(30, 58 - 2 * q, 30, 56), 47.5, 64 + 3 * q, r, .9, None, FLATS[q])
                yard(k, (31, 55, 32, 42), 64 + 3 * q, r)
                yard(k, (31, 55, 44, 54), 64 + 3 * q, r)
                pylon(k, 36, 36, 8, 60, (176, 128, 150, 112)[q], r, hues[q % 2])
        for q, (x, y, turn, z) in enumerate(((20, -27, 0, 150), (-27, -20, -PI / 2, 170), (-20, 27, PI, 140), (26, 21, PI / 2, 176))):
            ads(k, [(x, y, turn, z)], r, (MAG, ACID), (6, 7), (46, 60))
        for q, z in enumerate((272, 262)):
            with k.at(turn=(-.0, PI)[q]), k.wall((-13, -23.6), (13, -23.6)):
                screen(k, 2, 24, z, z + 32, 1.4, (0, 4)[q], frame=.9)


def tour10(k, p, s):
    """A crescent of flats, high in the middle and falling to its two horns in terraces, round a square where everyone looks
    at the same screen."""
    r, t = random.Random(s * 47 + 1), 320.0
    hues = (CYAN, MAG)
    m = 9
    fan = lambda f: (2.42 * (1 - f) ** .8 + .30)
    outer = lambda f: 95 - 42 * f
    inner = lambda f: 44 - 5 * f
    zs = [58 + 25.5 * j for j in range(m + 1)]
    c = (0.0, -2.0)
    seg = lambda f: max(2, round(2 * fan(f) / (TAU / k.by(28, 22, 9))))
    with k.heap("body"):
        o = ring(0, 0, 97, k.by(24, 16, 8), PI / 8)
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
    with laid(k):
        for j in range(0, m, k.by(1, 1, 3)):
            f, g = j / m, min(1, (j + k.by(1, 1, 3)) / m)
            z0, z1 = 57.5 if k.far else zs[j] - .5, zs[min(m, j + k.by(1, 1, 3))]
            A, Ro, Ri, n = fan(f), outer(f), inner(f), seg(f)
            a0, a1 = PI / 2 - A * .97, PI / 2 + A
            wall = FLATS[j % 4]
            k.hoop([(Ri, z0), (Ro, z0), (Ro, z1), (Ri, z1)], n, [TRIM, wall, ROOF, (STONE, PIERS)[j % 2]], c, (a0, a1))
            if k.far:
                continue
            at = lambda R, a: (c[0] + R * math.cos(a), c[1] + R * math.sin(a))
            ways = [lerp(a0, a1, i / n) for i in range(n + 1)]
            for a, b in zip(ways, ways[1:]):
                # Outside: rooms, ducts, ledges. Inside: balconies towards the screen.
                front(k, at(Ro, a), at(Ro, b), z0, z1 - .3, r, .62, hues[0] if j % 3 == 0 and k.near else None)
                if k.near:
                    with k.wall(at(Ri, b), at(Ri, a)):
                        l = math.dist(at(Ri, a), at(Ri, b))
                        for q in (1, 4):
                            k.box(-.1, l + .1, z0 + 4 * q + 1.2, z0 + 4 * q + 2.4, -SUNK, 1.7, r.choice((SHELL, PLATES, HULL, STONE)), TRIM)
                            less(k, 0, 3, 5)
                tube(k, (*at(Ri - 1.2, a), z1 - .4), (*at(Ri - 1.2, b), z1 - .4), k.by(.25, .4, .5), hues[1]) if j % 2 else None
            # The ends of the horns: gables with a sign.
            for e, q in ((a0, 0), (a1, 1)):
                x, y = at((Ro + Ri) / 2, e)
                if (j + q) % 2 == 0:
                    ads(k, [(x, y, e + (-PI / 2 if q == 0 else PI / 2), z0 + 3)], r, (ACID, RED), (4, 5), (20, 23))
            if k.near and j < m - 1:
                # On the steps at either horn, and along the rim: yards.
                B, Rn = fan(g), outer(g)
                for e0, e1 in ((a0, PI / 2 - B * .97), (PI / 2 + B, a1)):
                    x, y = at((Ro + Ri) / 2, (e0 + e1) / 2)
                    l = abs(e1 - e0) * (Ro + Ri) / 2
                    with k.at(x, y, 0, (e0 + e1) / 2 + PI / 2):
                        yard(k, (-l / 2 + 1, l / 2 - 1, -14, -3), z1, r, 1)
                        yard(k, (-l / 2 + 1, l / 2 - 1, 3, 13), z1, r, 1)
                # (The rim behind each step: a walk, what stands on it.)
                for i in range(n):
                    a, b = lerp(PI / 2 - B, PI / 2 + B, i / n), lerp(PI / 2 - B, PI / 2 + B, (i + 1) / n)
                    if r.random() < .55:
                        x, y = at(Ro - 2.6, (a + b) / 2)
                        with k.at(x, y, 0, (a + b) / 2 + PI / 2):
                            w = r.uniform(3, 6)
                            stand(k, -w, w, -1.7, 1.6, z1, z1 + r.choice((2.2, 3.2, 3.2)), r.choice((STONE, MACHINE, SHELL, HULL, PLATES)), r.choice(PAINTS))
        top = zs[m]
        if k.far:
            k.box(-9, 9, 38, 50, top - 1, 312, PLATES, TRIM)
            with k.wall((-34, -52), (34, -52)):
                screen(k, 2, 66, 74, 116, 0, 0)
            return
        # The highest house, and its light.
        with k.at(0, 44):
            piece(k, rect(-14, 13, -7, 7), top - .5, top + 12, r, 1.5, hues[0], STONE)
            crown(k, -6, 0, 8, top + 11.8, r, CYAN)
            k.mast(5, 0, top + 11.9, .9, 319.5 - top - 12, 5)
        # The screen, on two pylons, its back a wall of coolers; under it the stage, stalls round the square.
        for x in (-38, 38):
            pylon(k, x, -56, 6, 40, 128, r, MAG)
        with k.wall((34, -54), (-34, -54)):
            screen(k, 2, 66, 74, 116, 0, 0, frame=1.4)
        with k.wall((-34, -56.2), (34, -56.2)):
            for i in range(k.by(22, 6, 0)):
                u, v = r.uniform(2, 58), r.uniform(74, 108)
                k.box(u, u + r.uniform(4, 9), v, v + r.uniform(3, 7), -1, r.uniform(1, 3), r.choice((MACHINE, STONE, SHELL, BANDS)), TRIM)
                less(k, 0)
            for i in range(4):
                blade(k, 8 + 17 * i, 72, 72 + r.uniform(26, 40), 1.4, 4.4, (RED, CYAN, ACID, MAG)[i], .8)
        for x in (-30, -10, 10, 30):
            k.box(x - 1, x + 1, -57, -54.6, 56, 74, TRIM)
        if k.near:
            for i in range(26):
                a, R = r.uniform(0, TAU), r.uniform(10, 38)
                x, y = R * math.cos(a), R * math.sin(a) * .9 - 4
                with k.at(x, y, 0, a):
                    stand(k, -2.6, 2.6, -1.8, 1.8, 58, 60.4, r.choice(PAINTS), TRIM)
                    k.box(-3.2, 3.2, -2.5, 2.5, 61.2, 61.6, r.choice((SHELL, HULL)), None)
            for i in range(7):
                a = PI * (i + .5) / 7
                lanterns(k, (0, -20, 84), (c[0] + 44 * math.cos(a), c[1] + 44 * math.sin(a), 76), 4, 9, .45)
            stand(k, -1, 1, -21, -19, 58, 85, TRIM)


# ---- As wide as several blocks ----

def foot(k, w, tall, z):
    """From afar the plots are one block."""
    o = square(0, 0, 2 * w)
    k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, PIERS], ROOF, TRIM)


def ground(k, w, tall):
    """What holds several plots together, far down under the streets."""
    k.box(-w, w, -w, w, -.35 * tall + 1, -.35 * tall + 12, UNDER, UNDER)


def garden(k, q, z, r):
    """A strip of a terrace under glass, violet; at its ends the tanks."""
    x0, x1, y0, y1 = q
    if k.far or min(x1 - x0, y1 - y0) < 3:
        return
    long = x1 - x0 > y1 - y0
    m = 6 if max(x1 - x0, y1 - y0) > 16 else 0
    p = (x0, x1 - m, y0, y1) if long else (x0, x1, y0, y1 - m)
    board(k, (p[0], p[2], z + 3.4), (p[1] - p[0], 0, 0), (0, p[3] - p[2], 0), TUBE, GROW, (p[1] - p[0], p[3] - p[2]), 3.4, edge=BANDS)
    if not k.near:
        return
    n = max(2, round((p[1] - p[0] if long else p[3] - p[2]) / 6))
    for i in range(n + 1):
        if long:
            x = lerp(p[0], p[1], i / n)
            k.box(x - .2, x + .2, p[2] - .2, p[3] + .2, z + 3.3, z + 3.75, TRIM)
        else:
            y = lerp(p[2], p[3], i / n)
            k.box(p[0] - .2, p[1] + .2, y - .2, y + .2, z + 3.3, z + 3.75, TRIM)
        less(k, 0)
    if m:
        drum(k, x1 - 2.6 if long else (x0 + x1) / 2, (y0 + y1) / 2 if long else y1 - 2.6, z, 2.2, 5, SHELL)


def works_yard(k, q, z, r):
    """A terrace of plant: great tanks, mains from one to the next."""
    x0, x1, y0, y1 = q
    if not k.near:
        return
    long = x1 - x0 > y1 - y0
    l, d = max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0)
    n = max(1, int(l / (d + 2)))
    for i in range(n):
        u = (i + .5) / n
        x, y = (lerp(x0, x1, u), (y0 + y1) / 2) if long else ((x0 + x1) / 2, lerp(y0, y1, u))
        if r.random() < .7:
            R, h = d * r.uniform(.34, .44), r.uniform(6, 15)
            k.lathe([(R, z - SUNK), (R, z + h), (R * .7, z + h + R * .3), (0, z + h + R * .4)], 10, [r.choice((SHELL, SHELL, HULL, PLATES)), TRIM], (x, y))
            less(k, -1)
        else:
            stand(k, x - d * .4, x + d * .4, y - d * .4, y + d * .4, z, z + r.uniform(3, 6), MACHINE, TRIM)
    w = d * .5
    a, b = ((x0, y0 + 1, z + 1.4), (x1, y0 + 1, z + 1.4)) if long else ((x1 - 1, y0, z + 1.4), (x1 - 1, y1, z + 1.4))
    k.pipe([a, b], .8, 6, r.choice((HULL, SHELL, TRIM)))
    less(k, -1, -2)


def large1(k, p, s):
    """Four quarters on four plots, two streets crossing between them under bridges and signs; over the crossing they lean
    on one another and go on as one: flats, plant, gardens, and the black house of those who own the ground."""
    r, t = random.Random(s * 53 + 3), 620.0
    hues = (MAG, CYAN)
    lid = 146.0
    steps = (61, 104, lid, 200, 262, 332, 408, 484, 546)
    env = lambda z: 122 - 96 * (max(0, z - 61) / 545) ** .74
    # (Turned by quarters: each works in the corner +x, -y.)
    quarters = ((588, "flats"), (408, "plant"), (470, "black"), (332, "garden"))
    near_ = lambda z: 9.0 if z < lid else 1.0
    if k.far:
        with k.heap("body"):
            foot(k, 121, t, 60)
    with laid(k) if k.far else k.heap("body"):
        if not k.far:
            ground(k, 118, t)
        for i, (top, what) in enumerate(quarters):
            with k.at(turn=i * PI / 2):
                o = rect(9, 122, -122, -9)
                if not k.far:
                    k.loft([(o, -.35 * t), (o, 0), (o, 60)], [UNDER, PIERS], ROOF, TRIM)
                if what == "black":
                    h0 = env(lid) / 2 - .5
                    at = lambda z: (env(z) - 1) / 2
                    zs = (lid - 2, 262, 408, 470) if not k.far else (lid - 2, 408, 470)
                    mono(k, rect(1, env(lid), -env(lid), -1), [(z, at(z) / h0, (at(z) - h0, h0 - at(z))) for z in zs], t, 46, -PI / 4 + PI, start=50)
                elif not k.far:
                    k.loft([(rect(1.4, env(max(z, lid)) - 9, 9 - env(max(z, lid)), -1.4), z) for z in (50, lid, 262, top - 4)], PLATES, ROOF, TRIM)
    with laid(k):
        for i, (top, what) in enumerate(quarters):
            tint = {"flats": FLATS, "plant": (MACHINE, PLATES, BANDS, PLATES), "garden": (STONE, PIERS, STONE, STONE), "black": FLATS}[what]
            with k.at(turn=i * PI / 2):
                last = None
                zs = [z for z in steps if z < top - 10]
                if k.far:
                    zs = [z for z in (61, lid, 262, 408) if z < top - 10]
                for z0, z1 in zip(zs, zs[1:] + [top]):
                    c, e = near_(z0), env(z0)
                    if what == "black" and z0 >= lid:
                        break
                    if k.far:
                        k.box(c, e, -e, -c, z0 - 2, z1, tint[zs.index(z0) % 4], ROOF)
                        continue
                    q = rack(k, lambda z: (c, e, -e, -c), z0 - .8, z1 - .8 + 3.6, r, hues[i % 2:] + hues[:i % 2], (5, 9), much=.34, loose=2.2, light=.3, walls=tint, open_=(1, 1, 0, 0))
                    if z0 < lid and k.near:
                        # The fronts on the street.
                        front(k, (c, -c), (c, -e), z0 + 2, z1 - 5, r, .35, hues[1])
                        front(k, (e, -c), (c, -c), z0 + 2, z1 - 5, r, .35, hues[0])
                    if last:
                        lots = {"garden": garden, "plant": works_yard}.get(what, yard)
                        lots(k, (c + 2, e, -last + 1.4, -e - 2.2), z0 - .8, r)
                        lots(k, (e + 2.2, last - 1.4, -e, -c - 2), z0 - .8, r)
                    last = e
                if k.far:
                    continue
                if what == "black":
                    o = lambda z: facet(rect(1, env(z), -env(z), -1), 3)[0]
                    for z in (262, 372):
                        belt(k, o(z), z, CYAN)
                    e = env(lid)
                    yard(k, (e + 1, env(104) - 3, -e, -12), lid - .8, r)
                    line(k, [(env(z) + .1, -env(z) - .1, z) for z in (lid, 262, 408, 470)], k.by(.7, .9, 1.2), CYAN)
                    e = env(300) + 1.2
                    with k.wall((4, -e - 1.4), (e, -e - 1.4)):
                        screen(k, 6, 36, 176, 244, 1.0, 0, frame=1.2)
                    lift(k, (env(300) + 3, -30), (env(300) + 3, -22), lid, 366, r, 6)
                else:
                    c, e = 1.0, env(zs[-1])
                    {"garden": garden, "plant": works_yard}.get(what, yard)(k, (c + 2, e - 3, -e + 3, -e + 13), top - .8, r)
                    pylon(k, e - 6, -e + 6, 7, top - 2, top + (6 if what == "flats" else 30), r, hues[i % 2])
                    if what == "plant" and k.near:
                        for j in range(3):
                            u = env(lid) * (.3 + .2 * j)
                            k.pipe([(u, -env(262) - 2, 262), (u, -env(200) - 2.2, 258), (u, -env(200) - 2.2, 152), (u, -env(lid) - 2.6, 148), (u, -env(lid) - 2.6, 104)], 1.7, 7, (SHELL, HULL, SHELL)[j])
                            less(k, -1, -2)
                    e = env(steps[3]) + 3
                    ads(k, [(e, -e * .55, 0, 206), (e * .45, -env(104) - 3, -PI / 2, 108)], r, (hues[i % 2], (ACID, RED)[i % 2]), (7, 9), (56, 74))
                # In the crossing cleft, between each and the next, one line of light.
                a, b = quarters[i][0], quarters[(i + 1) % 4][0]
                m = k.by(4, 2, 1)
                line(k, [(env(z) - 1.2, .0, z) for z in (lerp(lid + 2, min(a, b), j / m) for j in range(m + 1))], k.by(.6, .8, 1.2), hues[i % 2])
        # The two streets: the lid where the quarters meet, bridges under it, signs, lamps from side to side.
        for i in range(2):
            with k.at(turn=i * PI / 2):
                e = env(104) - 6
                k.box(-e, e, -9.2, 9.2, lid - 6 - i, lid + 2 - .3 * i, PLATES, DECK)
                if k.far:
                    continue
                for y in (-9.4, 9.4):
                    tube(k, (-e, y * .8, lid - 7.4 - i), (e, y * .8, lid - 7.4 - i), k.by(.4, .5, .6), hues[i])
                for x, z in ((-92, 84), (-50, 112), (44, 96), (88, 118), (-22, 70), (66, 72)) if k.near else ((-50, 112), (44, 96)):
                    z += 5 * i
                    k.box(x - 3, x + 3, -9.3, 9.3, z, z + 4.4, r.choice((BANDS, PLATES, STONE)), r.choice(PAINTS))
                    tube(k, (x - 3.2, -9, z - .3), (x - 3.2, 9, z - .3), k.by(.16, .3, .3), hues[i])
                if k.near:
                    for j in range(5):
                        x = -104 + 52 * j
                        if abs(x) > 12:
                            lanterns(k, (x, -9, 76), (x + 4, 9, 78), 2, 5, .4)
                    for x, side, z in ((-118, 1, 78), (-70, -1, 74), (-34, 1, 84), (30, -1, 78), (74, 1, 80), (116, -1, 72)):
                        blade_ = (MAG, CYAN, ACID, RED)[int(abs(x)) % 4]
                        with k.at(x, 9 * side, 0, 0 if side < 0 else PI), k.wall((-1, 0), (1, 0)):
                            blade(k, 1, z, z + r.uniform(18, 30), .2, 3.2, blade_, .5)
        if not k.far:
            crown(k, 12, -12, 14, 586, r, MAG)
        k.mast(12, -12, 598, 1.4, 21.6, 5)


def large2(k, p, s):
    """A street that climbs: twelve houses round a square as wide as four blocks, each a flight higher than the last, so that
    from the lowest roof to the black house at the end one walks up a spiral of yards. The two streets of the crust go in
    under it by four gates."""
    r, t = random.Random(s * 59 + 1), 460.0
    hues = (CYAN, ACID)
    cuts = ((-145, -77.6), (-76.4, -9), (9, 76.4), (77.6, 145))
    way = ((0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3), (2, 3), (1, 3), (0, 3), (0, 2), (0, 1))
    tops = (92, 110, 132, 156, 184, 214, 246, 278, 312, 346, 378, 424)
    gate = 106.0
    lean = lambda z: .085 * max(0, z - 60)

    def plan(i, z):
        a, b = way[i]
        (x0, x1), (y0, y1), d = cuts[a], cuts[b], lean(z)
        return (x0 + d if a == 0 else x0, x1 - d if a == 3 else x1, y0 + d if b == 0 else y0, y1 - d if b == 3 else y1)
    with k.heap("body"):
        if k.far:
            k.box(-145, 145, -145, 145, -.35 * t, 60, PIERS, ROOF)
        else:
            ground(k, 140, t)
            for a in (0, 1):
                for b in (0, 1):
                    o = rect(*((-145, -9), (9, 145))[a], *((-145, -9), (9, 145))[b])
                    k.loft([(o, -.35 * t), (o, 0), (o, 57)], [UNDER, PIERS], ROOF, TRIM)
            k.box(-77, 77, -77, 77, 40, 60, TRIM, DECK)
            for i in range(11):
                x0, x1, y0, y1 = plan(i, tops[i])
                k.box(x0 + 2.5, x1 - 2.5 + .1 * (i % 2), y0 + 2.5 - .1 * (i % 3), y1 - 2.5, 50, tops[i] - 5, PLATES, ROOF)
    with laid(k):
        for i in range(12):
            (a, b), top = way[i], tops[i]
            black = i == 11
            if k.far:
                q = plan(i, (60 + top) / 2)
                k.box(*q, 59, top, WATER if black else FLATS[i % 4], TRIM if black else ROOF)
                continue
            # Which way it looks: out over the crust, or in on the square.
            out = (b == 0, a == 3, b == 3, a == 0)
            in_ = (b == 3 and a in (1, 2), a == 0 and b in (1, 2), b == 0 and a in (1, 2), a == 3 and b in (1, 2))
            open_ = tuple(int(x or y) for x, y in zip(out, in_))
            if black:
                # The black house, on the last flight; its feet in a rack.
                rack(k, lambda z: plan(i, z), 56.5, 200, r, hues, (6, 10), much=.8, open_=open_)
                q = plan(i, 200)
                yard(k, (q[0] + 1, q[0] + 7, q[2] + 1, q[3] - 1), 196.4, r, 1)
                o = rect(q[0] + 8, q[1] - 3, q[2] + 3, q[3] - 3)
                at = mono(k, o, [(196, 1), (300, .88, (1, 0)), (412, .74, (3, 0))], t, 46, PI / 4, start=190)
                for z, f, d in ((262, .925, .6), (340, .825, 1.8)):
                    belt(k, at(f, (d, 0)), z, CYAN)
                g = at(.74, (3, 0))
                line(k, [(*at(1)[-1], 198), (*at(.88, (1, 0))[-1], 300), (*g[-1], 412)], k.by(.7, .9, 1.2), CYAN)
                with k.wall((q[1] - 1, -58), (q[1] - 1, -22)):
                    screen(k, 4, 32, 216, 256, 1.2, 0, frame=1.0)
            else:
                rack(k, lambda z: plan(i, z), 56.5 + .07 * i, top + 3.6, r, hues[i % 2:] + hues[:i % 2], (7, 12), much=.26, loose=2.4, light=.35, open_=open_)
                q = plan(i, top)
                # Its yards: a walk down the middle, lots on both sides of it.
                long = b in (0, 3) and a not in (0, 3) or i in (0, 6)
                if long:
                    m = (q[2] + q[3]) / 2
                    yard(k, (q[0] + 2, q[1] - 2, q[2] + 2, (q[2] + m) / 2 - 5), top, r, 1)
                    yard(k, (q[0] + 2, q[1] - 2, (q[2] + m) / 2 - 2, m - 9), top, r, 1)
                    (garden if i % 3 == 1 else works_yard if i % 3 == 2 else yard)(k, (q[0] + 4, q[1] - 4, m + 8, q[3] - 5), top, r)
                else:
                    m = (q[0] + q[1]) / 2
                    yard(k, (q[0] + 2, (q[0] + m) / 2 - 5, q[2] + 2, q[3] - 2), top, r, 1)
                    yard(k, ((q[0] + m) / 2 - 2, m - 9, q[2] + 2, q[3] - 2), top, r, 1)
                    (garden if i % 3 == 1 else works_yard if i % 3 == 2 else yard)(k, (m + 8, q[1] - 5, q[2] + 4, q[3] - 4), top, r)
                if k.near:
                    # Lamps over the walk.
                    if long:
                        for x in (.5,):
                            u = lerp(q[0], q[1], x)
                            lanterns(k, (u, m - 8, top + 7), (u, m + 7, top + 7), 1, 5, .4)
                    else:
                        for x in (.5,):
                            u = lerp(q[2], q[3], x)
                            lanterns(k, (m - 8, u, top + 7), (m + 7, u, top + 7), 1, 5, .4)
            if i:
                # What rises over the one before looks on its yards: a front, a stair up to the next flight.
                (c, d), q = way[i - 1], plan(i, top)
                j = 3 if c < a else 1 if c > a else 0 if d < b else 2
                corner = rect(q[0], q[1], q[2], q[3])
                u, v = corner[j], corner[(j + 1) % 4]
                front(k, u, v, tops[i - 1] + 1, min(top, 200) - 4, r, .8, hues[i % 2])
                n = ((v[1] - u[1]) / math.dist(u, v), (u[0] - v[0]) / math.dist(u, v))
                mx, my = (u[0] + v[0]) / 2, (u[1] + v[1]) / 2
                if k.near and i < 11:
                    h = top - tops[i - 1]
                    t0 = (v[0] - u[0], v[1] - u[1])
                    e = (mx + n[0] * 3 - t0[0] * .30, my + n[1] * 3 - t0[1] * .30, tops[i - 1])
                    f = (mx + n[0] * 3 + t0[0] * .10, my + n[1] * 3 + t0[1] * .10, top)
                    k.bar(e, f, 4.0, .8, TRIM)
                    tube(k, (e[0] + n[0] * 2.1, e[1] + n[1] * 2.1, e[2] + 1), (f[0] + n[0] * 2.1, f[1] + n[1] * 2.1, f[2] + 1), .2, hues[i % 2])
            if i % 2 == 1 and not black:
                q = plan(i, top)
                x, y = (q[0] if a < 2 else q[1]), (q[2] if b < 2 else q[3])
                pylon(k, x + (6 if a < 2 else -6), y + (6 if b < 2 else -6), 6, top - 1, top + 24, r, hues[i % 4 // 2])
        # The gates: over each street a house from pier to pier, a screen or letters on it.
        for i, j, turn in ((1, 2, 0), (4, 5, PI / 2), (7, 8, PI), (10, 11, -PI / 2)):
            top = min(tops[i], tops[j]) - 5
            d = lean(top) + 3
            with k.at(turn=turn):
                if k.far:
                    k.box(-10, 10, -145 + d, -78, gate, top, PLATES, ROOF)
                    continue
                k.box(-9.4, 9.4, -145 + d, -76, min(gate, top - 12), top, PLATES, ROOF)
                tube(k, (-9, -145 + d - .4, min(gate, top - 12) - .6), (9, -145 + d - .4, min(gate, top - 12) - .6), k.by(.5, .7, .8), MAG)
                with k.wall((-9, -145 + d), (9, -145 + d)):
                    if top > 160:
                        blade(k, 9, gate + 6, min(top - 6, gate + 80), .3, 9, (MAG, RED, ACID, CYAN)[i % 4], 1.4)
                if k.near:
                    for z in (64, 80):
                        k.box(-9.3, 9.3, -140, -134, z, z + 3.6, BANDS, ROOF)
                        k.box(-9.3, 9.3, -100, -94, z + 7, z + 10.6, STONE, ROOF)
                    for x in (-128, -112, -88):
                        lanterns(k, (-9, x, 74), (9, x, 74), 2, 4, .45)
        if k.far:
            return
        for i, (x, y, turn) in enumerate(((146, 40, 0), (30, 146, PI / 2), (-146, 34, PI), (-142, -60, PI), (60, -146, -PI / 2))):
            ads(k, [(x - 6 * math.cos(turn), y - 6 * math.sin(turn), turn, (72, 84, 120, 96, 62)[i])], r, (MAG, RED), (7, 8.5), (44, 62))
        # The square: a pylon with a wheel of screens, stalls in rings, lamps down from it.
        pylon(k, 0, 0, 9, 58, 172, r, MAG)
        m = k.by(10, 6, 0)
        for i in range(m):
            a, b = [(24 * math.cos(TAU * (i + e) / m), 24 * math.sin(TAU * (i + e) / m)) for e in (0, 1)]
            with k.wall(a, b):
                l = math.dist(a, b)
                board(k, (.5, 128, 0), (l - 1, 0, 0), (0, 15, 0), SCREEN, (0, 4)[i % 2], (3.2, 3.2), 1.2, True)
            tube(k, (*a, 126.6), (*b, 126.6), .4, MAG)
            if k.near:
                k.bar((0, 0, 150), (*a, 143.4), .5, .5, TRIM)
                g = TAU * i / m
                lanterns(k, (3 * math.cos(g), 3 * math.sin(g), 120), (66 * math.cos(g), 66 * math.sin(g), 84), 8, 7, .6)
        if k.near:
            for R, n in ((34, 10), (56, 16)):
                for i in range(n):
                    a = TAU * (i + .5) / n
                    if abs(math.sin(2 * a)) < .3:
                        continue
                    with k.at(R * math.cos(a), R * math.sin(a), 0, a):
                        stand(k, -2.4, 2.4, -4.6, 4.6, 60, 63.4, r.choice(PAINTS), r.choice((SHELL, HULL, ROOF)))
                        with k.wall((-2.5, 4.4), (-2.5, -4.4)):
                            board(k, (.2, 60.2, .1), (8.4, 0, 0), (0, 2.8, 0), 4, r.randrange(17), (8.4, 3.4), .1)
                            less(k, 1)


def large3(k, p, s):
    """The house of a company and its people: over the block at the bend two black blades that share one corner, and down
    either street the flats, falling in great steps; in the bend a covered market, low, whose roof is all gardens."""
    r, t = random.Random(s * 61 + 7), 820.0
    hues = (CYAN, MAG)
    # Down either street: from, to, top.
    wings = (((9, 52, 318), (52, 94, 226), (94, 132.5, 142)), ((9, 50, 262), (50, 92, 182), (92, 132, 118)))
    hill = ((61, 132.5, 5), (118, 125, 4), (178, 117, 2), (244, 107, -2), (316, 97, -8), (394, 87, -16), (474, 78, -26))
    if k.far:
        with k.heap("body"):
            foot(k, 131, t, 65)
    with laid(k) if k.far else k.heap("body"):
        if not k.far:
            ground(k, 126, t)
        for q in ((-133, -9, -133, -9), (9, 133, -133, -22), (-133, -22, 9, 133)) if not k.far else ():
            o = rect(*q)
            k.loft([(o, -.35 * t), (o, 0), (o, 60)], [UNDER, PIERS], ROOF, TRIM)
        o = rect(9, 130, 9, 130)
        if not k.far:
            k.loft([(o, -.35 * t), (o, 0), (o, 66)], [UNDER, PLATES], ROOF, TRIM)
        # The blades: x, y of the corner they share; each goes in towards it.
        def slab(q, h, cut, way, f):
            x0, x1, y0, y1 = q
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            to = (-74, -74)
            zs = [(z, lerp(1, f, z / h), ((to[0] - cx) * (1 - lerp(1, f, z / h)), (to[1] - cy) * (1 - lerp(1, f, z / h)))) for z in ((40, h * .5, h) if not k.far else (40, h))]
            return mono(k, rect(*q), zs, t, cut, way, start=38)
        A = slab((-116, 4, -96, -62), 742, 64, PI, .42)
        B = slab((-97, -63, -88, 2), 566, 44, -PI / 2, .50)
    blade_a = lambda z: (lerp(1, .42, z / 742))
    with laid(k):
        # The hill they stand on: trays, going back on the two sides that look out and in the bend.
        for i, (z0, e, c) in enumerate(hill):
            z1 = hill[i + 1][0] if i < len(hill) - 1 else 530
            q = (-e, c if i > 1 else -9, -e, c if i > 1 else -9)
            if k.far:
                if i in (0, 2, 4, 6):
                    k.box(q[0], q[1], q[2], q[3], z0 - 2, hill[i + 2][0] if i < 6 else 530, FLATS[i // 2], ROOF)
                continue
            rack(k, lambda z: q, z0 - .8, z1 - .8 + 3.6, r, hues[i % 2:] + hues[:i % 2], (6, 10), much=.44, loose=2.4, light=.35, open_=(1, 1, 1, 1))
            if i:
                e0 = hill[i - 1][1]
                c0 = hill[i - 1][2] if i > 2 else -9
                yard(k, (-e, q[1], -e0 + .8, -e - .6), z0 - .8, r, .75)
                yard(k, (-e0 + .8, -e - .6, -e, q[3]), z0 - .8, r, .75)
        if not k.far:
            yard(k, (-60, -30, -60, -52), 529.2, r)
        # The wings.
        for w, steps in enumerate(wings):
            for i, (a, b, top) in enumerate(steps):
                # (Set along +x, or turned over the diagonal along +y.)
                def lay_(z, a=a, b=b, w=w):
                    d = .12 * (z - 60)
                    q = (a, b, -132.5 + d, -22 - .35 * d)
                    return q if w == 0 else (q[2], q[3], q[0], q[1])
                if k.far:
                    k.box(*lay_((60 + top) / 2), 58, top, FLATS[(i + 2 * w) % 4], ROOF)
                    continue
                open_ = (1, i == 2, 1, 0) if w == 0 else (0, 1, i == 2, 1)
                rack(k, lay_, 59.5 + .1 * i, top + 3.6, r, hues[(i + w) % 2:] + hues[:(i + w) % 2], (5, 9), much=.55, loose=2.2, light=.35, open_=open_)
                q = lay_(top)
                if i < 2:
                    # The front over the next step.
                    n = steps[i + 1][2]
                    u, v = ((q[1], q[2]), (q[1], q[3])) if w == 0 else ((q[1], q[3]), (q[0], q[3]))
                    front(k, u, v, n + 1, top - 4, r, 1.1, hues[w])
                if w == 0:
                    m = (q[2] + q[3]) / 2
                    yard(k, (q[0] + 3, q[1] - 2, q[2] + 2, m - 4), top, r)
                    (garden if i == 1 else yard)(k, (q[0] + 4, q[1] - 4, m + 4, q[3] - 4), top, r)
                else:
                    m = (q[0] + q[1]) / 2
                    yard(k, (q[0] + 2, m - 4, q[2] + 3, q[3] - 2), top, r)
                    (works_yard if i == 1 else yard)(k, (m + 4, q[1] - 4, q[2] + 4, q[3] - 4), top, r)
                if i != 1:
                    pylon(k, q[1] - 6, q[3] - 6, 6, top - 1, top + 26, r, hues[i // 2])
            # Between the wing and the hill the street goes through; over it, what joins them.
            q = (-9.4, 9.4, -112, -30)
            q = q if w == 0 else (q[2], q[3], q[0], q[1])
            k.box(*q, 134 - 6 * w, 206 - 16 * w, PLATES, ROOF)
            if not k.far:
                c = rect(*q)
                e = 0 if w == 0 else 3
                tube(k, (*c[e], 133.2 - 6 * w), (*c[(e + 1) % 4], 133.2 - 6 * w), k.by(.5, .6, .8), hues[w])
                if k.near:
                    for z, u in ((82, -100), (100, -60), (112, -118)):
                        q = (-9.4, 9.4, u, u + 5)
                        k.box(*(q if w == 0 else (q[2], q[3], q[0], q[1])), z, z + 4, r.choice((BANDS, STONE)), ROOF)
        if k.far:
            tube(k, (-75, -98, 100), (-74.5, -82, 736), 1.6, CYAN)
            return
        # The blades: belts, one line of light down each end, the lift, a screen no wider than a banner.
        for z in (600, 676):
            f = blade_a(z)
            belt(k, A(f, ((-74 + 56) * (1 - f), (-74 + 79) * (1 - f))), z, CYAN)
        def end(at, c, z, f, x, y):
            return (c[0] + (-74 - c[0]) * (1 - f) + (x - c[0]) * f, c[1] + (-74 - c[1]) * (1 - f) + (y - c[1]) * f, z)
        line(k, [end(A, (-56, -79), z, lerp(1, .42, z / 742), 4.8, -79) for z in (420, 742)], k.by(.8, 1.0, 1.4), CYAN)
        line(k, [end(A, (-56, -79), z, lerp(1, .42, z / 742), -116.8, -79) for z in (330, 742)], k.by(.8, 1.0, 1.4), CYAN)
        line(k, [end(B, (-80, -43), z, lerp(1, .50, z / 566), -80, 2.8) for z in (320, 566)], k.by(.8, 1.0, 1.4), MAG)
        y = end(A, (-56, -79), 600, blade_a(600), 0, -96)[1]
        with k.wall((-90, y - 1.2), (-60, y - 1.2)):
            screen(k, 6, 22, 552, 592, 1.2, 1, frame=1.0)
        k.mast(-92, -76, 790, 1.4, 29.6, 5)
        for i, (x, y, turn, z) in enumerate(((-60, -137, -PI / 2, 74), (-137, -40, PI, 86), (137, -90, 0, 66), (-90, 135, PI / 2, 64), (-120, -100, PI, 190), (-50, -112, -PI / 2, 252), (0, -40, 0, 330))):
            x, y = max(-131, min(131, x)), max(-131, min(131, y))
            ads(k, [(x, y, turn, z)], r, (hues[i % 2], (ACID, RED)[i % 2]), (6, 7), (46, 70))
        # The market in the bend: halls side by side under gardens, a ring of stalls lit along the street.
        for i in range(4):
            x0, x1 = 11 + 29.6 * i, 11 + 29.6 * i + 27.4
            for j in range(3):
                y0, y1 = 12 + 39 * j, 12 + 39 * j + 36
                h = 66 + r.choice((3.4, 4.2, 5.6))
                if (i + j) % 3 == 0:
                    garden(k, (x0 + 1, x1 - 1, y0 + 1, y1 - 1), 66, r)
                elif (i + j) % 3 == 1:
                    stand(k, x0, x1, y0, y1, 65.9, h, PLATES, ROOF)
                    yard(k, (x0 + 1, x1 - 1, y0 + 2, y0 + 15), h, r)
                    yard(k, (x0 + 1, x1 - 1, y0 + 19, y1 - 2), h, r)
                else:
                    # A roof of sheets on posts, open to the wind.
                    c = r.choice((SHELL, HULL))
                    n = k.by(3, 1, 0)
                    for u in range(n):
                        a, b = lerp(y0, y1, u / n), lerp(y0, y1, (u + 1) / n)
                        v = [(x0, a, 71), (x1, a, 71), (x1, b - .4, 74.5), (x0, b - .4, 74.5)]
                        k.put(v + [(x_, y_, z_ - .2) for x_, y_, z_ in v], [((0, 1, 2, 3), (c, PLATES, c)[u], 0, None), ((7, 6, 5, 4), LAMP, 0, None), ((3, 2, 6, 7), TRIM, 0, None), ((1, 5, 6, 2), c, 0, None), ((0, 3, 7, 4), c, 0, None)])
                    if k.near:
                        for x in (x0 + .5, x1 - .5):
                            for y in (y0 + .5, (y0 + y1) / 2, y1 - .8):
                                stand(k, x - .25, x + .25, y - .25, y + .25, 66, 71.5, TRIM)
        c = rect(9, 130, 9, 130)
        for i in (1, 2):
            with k.wall(c[i], c[(i + 1) % 4]):
                tube(k, (1, 64.8, .5), (120, 64.8, .5), k.by(.3, .4, .5), MAG)
                if k.near:
                    for j in range(5):
                        board(k, (6 + 23 * j, 56, .4), (18, 0, 0), (0, 6, 0), 1, (MAG, RED, ACID, CYAN, MAG)[j], (3, 1), .4)


def large4(k, p, s):
    """The seat of the owners, a kilometre high: four black feet, one on each of four blocks, that lean over the crossing
    of two streets, close on one another and go up as one, to end one after the other. Under the arches, floor over
    floor, the town that serves them."""
    r, t = random.Random(s * 67 + 5), 1000.0
    hues = (CYAN, MAG)
    away = lambda z: 14.6 + 57 * (1 - min(1, max(z, 0) / 430)) ** 1.5 if z < 430 else lerp(14.6, 7.6, (z - 430) / 520)
    half = lambda z: 14 + 19 * (1 - min(1, z / 430)) ** .9 if z < 430 else lerp(14, 7.0, (z - 430) / 520)
    tops = (930, 700, 580, 820)
    grow = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    if k.far:
        with k.heap("body"):
            foot(k, 114, t, 70)
    with laid(k) if k.far else k.heap("body"):
        if not k.far:
            ground(k, 110, t)
        for sx, sy in grow if not k.far else ():
            o = facet(square(sx * 61, sy * 61, 106), 10)[0] if not k.far else square(sx * 61, sy * 61, 106)
            k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], ROOF, TRIM)
        for (sx, sy), top in zip(grow, tops):
            zs = [z for z in ((50, 100, 150, 210, 280, 350, 430) if not k.far else (50, 430)) if z < top] + ([660] if top > 760 and k.near else []) + [top]
            h0 = half(50)
            mono(k, square(sx * away(50), sy * away(50), 2 * h0), [(z, half(z) / h0, (sx * (away(z) - away(50)), sy * (away(z) - away(50)))) for z in zs], t, (34, 26, 24, 30)[grow.index((sx, sy))], math.atan2(-sy, -sx), planed=3.4, start=44)
    with laid(k):
        # On the four plots, round the feet.
        if not k.far:
            for i, (sx, sy) in enumerate(grow):
                q = lambda e: rect(*sorted((sx * 9, sx * (113 - e))), *sorted((sy * 9, sy * (113 - e))))
                piece(k, q(0), 57.5, 72 + i, r, .75, hues[i % 2], FLATS[i])
                piece(k, q(9), 71.5 + i, 86 + 3 * i, r, .75, None, FLATS[(i + 1) % 4])
                c, d = sorted((sx * 14, sx * 100))
                e, f = sorted((sy * 95, sy * 103))
                yard(k, (c, d, e, f), 86 + 3 * i, r)
                yard(k, (e, f, c, d) if sx == sy else (*sorted((sx * 95, sx * 103)), *sorted((sy * 14, sy * 92))), 86 + 3 * i, r)
        # What hangs between the feet: whole quarters, slung from one to the other over the streets.
        for i, (z0, z1) in enumerate(((104, 136), (158, 192), (212, 240), (258, 282), (298, 318))):
            H = away((z0 + z1) / 2) + half((z0 + z1) / 2) * .42
            if k.far:
                if i < 4:
                    k.box(-H, H, -H, H, z0, z1, FLATS[i % 4], ROOF)
                continue
            rack(k, lambda z: (-H, H, -H, H), z0, z1 + 3.6, r, hues[i % 2:] + hues[:i % 2], (3, 4), much=.95, loose=3, light=.7)
            if k.near:
                g = away(z1) - half(z1) - 2
                if g > 6:
                    for q in range(4):
                        with k.at(turn=q * PI / 2):
                            yard(k, (-g, g, -H + 3.4, -H + 12), z1, r, 1)
                # Struts to the feet, under it.
                for q in range(4):
                    with k.at(turn=q * PI / 2):
                        for x in (-.55, .55):
                            k.bar((x * H, -H + 4, z0 - 16), (x * H * .5, -H + 4, z0 + .5), 1.6, 1.6, TRIM)
            for q in range(4):
                if (q + i) % 2 == 0 and i < 4:
                    with k.at(turn=q * PI / 2), k.wall((-16, -H - 3.4), (16, -H - 3.4)):
                        w = min(26, 1.3 * (away(z0) - half(z0)))
                        if w > 7:
                            screen(k, 16 - w / 2, 16 + w / 2, z0 + 4, z0 + 4 + min(22, w * .8), 1.0, (i + q) % 5, frame=.9)
        # The slots between the four: a line of light in each, from the arch to where the lower of the two ends.
        for i in range(4):
            top = min(tops[i], tops[i - 1])
            with k.at(turn=i * PI / 2 + PI / 2 - PI / 2):
                m = k.by(4, 2, 1)
                line(k, [(away(z) + half(z) - 1.0, 0, z) for z in (lerp(372, top, j / m) for j in range(m + 1))], k.by(.55, .8, 1.3), CYAN)
        if k.far:
            return
        for i, ((sx, sy), top) in enumerate(zip(grow, tops)):
            sq = lambda z: facet(square(sx * away(z), sy * away(z), 2 * half(z)), 3.4 * half(z) / half(50))[0]
            for z in (396, 500, 610, 730, 860)[k.by(0, 2, 0):]:
                if z < top - 30:
                    belt(k, sq(z), z + 2.5 * i, hues[0] if z != 500 else None, 6)
            # A line of light down the outer edge of each foot.
            zs = [z for z in (90, 150, 210, 280, 350, 430) if z < top] + [top]
            line(k, [(sx * (away(z) + half(z) - .7), sy * (away(z) + half(z) - .7), z) for z in zs], k.by(.5, .7, 1.0), hues[1] if i == 2 else hues[0])
            if not k.near:
                continue
            # The skin of the black feet, close by: seams, storeys that were let, coolers.
            for z in range(113, 390, 23):
                o = square(sx * away(z), sy * away(z), 2 * half(z) + .9)
                k.prism(o, z, z + .8, TRIM, TRIM, TRIM)
                h, a = half(z + 10), away(z + 10)
                for u, v in ((sx, 0), (0, sy)):
                    if r.random() < .8:
                        w, c = r.uniform(5, 12), r.uniform(-h + 7, h - 7)
                        z0 = z + r.choice((3, 7, 11))
                        out = half(z0) + r.uniform(1.2, 3)
                        if u:
                            q = (*sorted((u * (h - 6), u * out)), c - w / 2, c + w / 2)
                        else:
                            q = (c - w / 2, c + w / 2, *sorted((v * (h - 6), v * out)))
                        a0 = away(z0)
                        k.box(sx * a0 + q[0], sx * a0 + q[1], sy * a0 + q[2], sy * a0 + q[3], z0, z0 + r.choice((3.6, 7.6)), r.choice((STONE, BANDS, SHELL, HULL)), r.choice(PAINTS))
            for z in range(470, int(top) - 20, 47):
                k.prism(square(sx * away(z), sy * away(z), 2 * half(z) + .9), z, z + .8, TRIM, TRIM, TRIM)
        # The lifts, outside, from the town under the arches to the owners.
        for q in range(2):
            with k.at(turn=q * PI):
                d = away(430) + half(430) + 1.4
                lift(k, (11, -d), (18, -d), 372, 560 - 60 * q, r, 6)
        # The two streets under it all: bridges from plot to plot, lamps, signs.
        for q in range(4):
            with k.at(turn=q * PI / 2):
                for x, z in ((106, 66), (84, 78), (62, 64)) if k.near else ((84, 78),):
                    k.box(x - 3, x + 3, -9.4, 9.4, z, z + 4.2, r.choice((BANDS, STONE)), r.choice(PAINTS))
                if k.near:
                    for x in (98, 74, 50):
                        lanterns(k, (x, -9, 84), (x, 9, 84), 2, 5, .4)
                    with k.wall((108, 9.2), (106, 9.2)):
                        blade(k, 1, 64, 88, .2, 3.4, (MAG, ACID, RED, CYAN)[q], .5)
        for i, (x, y, turn, z) in enumerate(((114, -60, 0, 64), (-60, 114, PI / 2, 66), (-114, 50, PI, 62), (50, -114, -PI / 2, 68))):
            ads(k, [(x, y, turn, z)], r, (MAG, ACID), (4.6, 5.4), (40, 58))
        sx, sy = grow[0]
        k.mast(sx * away(930) * .6, sy * away(930) * .6, 929, 1.5, 70.4, 5)
