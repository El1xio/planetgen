"""Style "utopie": its square as one sees it standing on it (recettes_place.py has the words). From further off it is square_afar in
recettes_utopie.py: the same plan, the same heights, the same lights."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, grown, lerp, rect, ring, square
from mathutils import Vector
from recettes_neon import board, laid, less
from recettes_neon import tube as glow
from recettes_place import chip, disc, fine, frame, handle, lamp_rail, piece, rounded, shut, slab, table, tube, walkers
from recettes_utopie import AMBER, CORE, CYAN, FIELD, LEAVES, WARM, carpet, claw, cut, holo, inside, joined, lit, lodge, mouth, only, rise, square_afar


# ---- Words ----

def lip(r0, r1, z0, z1, b=.05):
    """The section of a kerb bent round a centre, its upper edges rounded, the outer one the more."""
    return [(r0, z0), (r1, z0), (r1, z1 - b), (r1 - .3 * b, z1 - .3 * b), (r1 - b, z1), (r0 + b, z1), (r0, z1 - b)]


def sweep(k, path, side, sizes, mat):
    """A bar with rounded edges bent along a path of one plane; side: the way across it; sizes: (across, thick) at each point."""
    p, s, n = [Vector(q) for q in path], Vector(side).normalized(), len(path)
    rings = []
    for i in range(n):
        d = (p[min(i + 1, n - 1)] - p[max(i - 1, 0)]).normalized()
        u, (w, t) = s.cross(d), sizes(i / (n - 1))
        rings.append([tuple(p[i] + s * a + u * b) for a, b in rounded(rect(-w / 2, w / 2, -t / 2, t / 2), min(w, t) * .3, 1)])
    m, v, along = 8, [q for r in rings for q in r], [0.0]
    for a, b in zip(p, p[1:]):
        along.append(along[-1] + (b - a).length)
    f = [((i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j), mat, 1, [(j * .08, along[i]), (j * .08 + .08, along[i]), (j * .08 + .08, along[i + 1]), (j * .08, along[i + 1])]) for i in range(n - 1) for j in range(m)]
    k.put(v, f + [(tuple(reversed(range(m))), mat, 0, None), (tuple(range(m * n - m, m * n)), mat, 0, None)])


def lump(k, x, y, z0, z1, r, n, rnd, lean=0.0):
    """A mass of leaves, round to the eye, no two alike."""
    a, h = rnd.uniform(0, TAU), z1 - z0
    # (Each point a little in or out of the round, each ring for itself: no row of facets.)
    def o(f, e=0.0):
        a_, q = a + rnd.uniform(-.3, .3), [r * f * rnd.uniform(.88, 1.10) for _ in range(n)]
        return [(x + e + q[i] * math.cos(a_ + TAU * i / n), y + q[i] * math.sin(a_ + TAU * i / n)) for i in range(n)]
    k.loft([([(x, y)], z0 + h * .06), (o(.70), z0 + h * .08), (o(1.0), z0 + h * .34), (o(.90, lean * .5), z0 + h * .64), (o(.55, lean), z0 + h * .90), ([(x + lean, y)], z1)], TRIM, flags=(1,))
    lit(k, LEAVES)


def bush(k, x, y, z0, z1, r, rnd):
    n, a = 8, rnd.uniform(0, TAU)
    o = lambda f: ([(x + r * f * math.cos(a + TAU * i / n), y + r * f * math.sin(a + TAU * i / n)) for i in range(n)])
    k.loft([(o(.85), z0 - .1), (o(1.0), lerp(z0, z1, .35)), (o(.80), lerp(z0, z1, .74)), (o(.42), lerp(z0, z1, .96)), ([(x, y)], z1)], TRIM, flags=(1,))
    less(k, -1)
    lit(k, LEAVES)


def tree(k, x, y, z, r, rnd, flat=False, lumps=3):
    """A tree one walks under: a trunk that spreads at its foot, leans and forks; a crown of round masses with air between them."""
    h, a0 = r * (1.75 if flat else 1.05), rnd.uniform(0, TAU)
    since = len(k.heaps[k.into])
    top = (x + r * .14 * math.cos(a0), y + r * .14 * math.sin(a0))
    k.loft([(ring(x, y, r * .19, 10, a0), z - .1), (ring(x, y, r * .125, 10, a0), z + r * .12), (ring(lerp(x, top[0], .3), lerp(y, top[1], .3), r * .085, 10, a0), z + h * .4), (ring(*top, r * .055, 10, a0), z + h * .92)], STONE, flags=(1,))
    less(k, -1, -2)
    for i in range(lumps + 1):
        a, core = a0 + TAU * i / lumps + rnd.uniform(-.3, .3), i == lumps
        q = 0 if core else r * rnd.uniform(.50, .66)
        u, v, s = top[0] + q * math.cos(a), top[1] + q * math.sin(a), r * (.66 if core else rnd.uniform(.46, .58))
        low = z + h + r * (.26 if core else rnd.uniform(-.06, .26))
        high = low + s * (rnd.uniform(.80, 1.0) if flat else rnd.uniform(1.25, 1.55))
        if not core:
            tube(k, [(*top, z + h * .70), (lerp(top[0], u, .5), lerp(top[1], v, .5), z + h * .95), (u, v, low + s * .4)], r * .034, STONE, 4)
        lump(k, u, v, low, high, s, 10, rnd, s * .1)
    joined(k, since)


def grown_lawn(k, g, z, up):
    """Grass that swells a little from its edge."""
    k.loft([(g, z - .12), (grown(g, -.25), z + up * .35), (grown(g, -.8), z + up * .8), (grown(g, -1.6), z + up)], TRIM, TRIM, TRIM, (1,))
    lit(k, LEAVES)
    less(k, -2)


def planter(k, o, h, up, r, trees, size, bushes=4, flat=None, soft_=.8):
    """A raised bed one can sit on the edge of: a dark foot set back, a kerb of cast stone with rounded lips and corners, grass that
    swells inside it, trees apart from one another."""
    o = rounded(o, soft_, 3)
    k.loft([(grown(o, -.07), h - .02), (grown(o, -.07), h + .12)], TRIM)
    less(k, -1, -2)
    w, b = .55, .06
    arc = [(b * (1 - math.cos(PI / 2 * j / 2)), b * math.sin(PI / 2 * j / 2)) for j in range(3)]
    sect = [(0, .10)] + [(d, up - b + e) for d, e in arc] + [(w - d, up - b + e) for d, e in reversed(arc)] + [(w, up - .25)]
    n, m = len(o), len(sect)
    v = [(*q, h + z) for d, z in sect for q in (grown(o, -d) if d else o)]
    f = [((j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i), STONE, 0 if j == 3 else 2, None) for j in range(m - 1) for i in range(n)]
    f += [(((m - 1) * n + i, (m - 1) * n + (i + 1) % n, (i + 1) % n, i), STONE, 0, None) for i in range(n)]
    k.put(v, f)
    x = k.heaps[k.into][-1]
    x.f = x.f[:(m - 1) * n]
    g = grown(o, -w + .02)
    # (Earth just under it: the leaves of its edge have holes.)
    k.loft([(g, h + up - .2), (g, h + up - .11)], UNDER, UNDER)
    only(k, -1)
    grown_lawn(k, g, h + up - .05, .38)
    x0, x1, y0, y1 = min(p[0] for p in g), max(p[0] for p in g), min(p[1] for p in g), max(p[1] for p in g)
    got = []
    for _ in range(trees * 30):
        s = r.uniform(*size)
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if len(got) < trees and inside(g, x, y, s * .45) and all(math.hypot(x - a, y - b) > (s + c) * .72 for a, b, c in got):
            got.append((x, y, s))
            tree(k, x, y, h + up + .1, s, r, r.random() < .3 if flat is None else flat)
    for _ in range(bushes * 4):
        s = r.uniform(.45, .9)
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if bushes and inside(g, x, y, s * .8) and all(math.hypot(x - a, y - b) > s + .4 for a, b, _ in got):
            bushes -= 1
            bush(k, x, y, h + up + .05, h + up + s * 1.5, s, r)


def seat(k, a, b, h, bow=.35):
    """A bench bent like a bow from a to b: a body of cast composite on two feet, slats along it, light under it."""
    (ax, ay), (bx, by) = a, b
    l = math.dist(a, b)
    R = l * l / (8 * bow) + bow / 2
    half = math.asin(l / 2 / R)
    n, turn = 6, math.atan2(by - ay, bx - ax)
    with k.at((ax + bx) / 2, (ay + by) / 2, h, turn - PI / 2):
        c = (-(R - bow), 0.0)
        body = [(R - .27, .30), (R + .25, .30), (R + .28, .33), (R + .28, .39), (R + .25, .42), (R - .27, .42), (R - .30, .39), (R - .30, .33)]
        k.hoop(body, n, STONE, c, a=(-half, half))
        for q in (-.24, .02):
            k.hoop([(R + q, .41), (R + q + .23, .41), (R + q + .23, .452), (R + q + .22, .46), (R + q + .01, .46), (R + q, .452)], n, TRIM, c, a=(-half * .96, half * .96))
        for t in (-.6, .6):
            with k.at(c[0], c[1], 0, half * t):
                slab(k, R - .19, R + .17, -.05, .05, -.01, .31, TRIM, .012, 1)
        p = [(c[0] + (R + .20) * math.cos(lerp(-half, half, i / 4) * .94), (R + .20) * math.sin(lerp(-half, half, i / 4) * .94), .285) for i in range(5)]
        for u, v in zip(p, p[1:]):
            glow(k, u, v, .012, WARM)


def leaf(k, at, m, w, thick, top, under, edge, mark=None):
    """A thin shell bent two ways: at(t, e) says where it is, t from 0 to 1 along it, e from -1 to 1 across; its rim rounded. mark: a
    matter for the middle of it."""
    v = [Vector(at(a / m, -1 + 2 * b / w)) - Vector((0, 0, d)) for d in (0, thick) for a in range(m + 1) for b in range(w + 1)]
    W, S, f = w + 1, (m + 1) * (w + 1), []
    for a in range(m):
        for b in range(w):
            c = (a * W + b, (a + 1) * W + b, (a + 1) * W + b + 1, a * W + b + 1)
            f.append((c, mark if mark is not None and b in (w // 2, w // 2 - 1) else top, 1, [(v[j].y, v[j].x) for j in c]))
            c = tuple(S + j for j in reversed(c))
            f.append((c, under, 1, [(v[j].y, v[j].x) for j in c]))
    rim = [a * W for a in range(m + 1)] + [m * W + b for b in range(1, W)] + [a * W + w for a in reversed(range(m))] + [b for b in reversed(range(1, w))]
    f += [((rim[(j + 1) % len(rim)], rim[j], S + rim[j], S + rim[(j + 1) % len(rim)]), edge, 0, None) for j in range(len(rim))]
    k.put([tuple(q) for q in v], f)
    mid = [tuple(v[j] - Vector((0, 0, thick / 2))) for j in rim]
    tube(k, mid + mid[:1], thick * .62, edge, 4)


# ---- What is on it ----

def rail(k, h, e, gates):
    """The rail over the void: a rounded kerb, slim posts that lean out, five wires through them, a round hand rail with light under it;
    at each opening two leaves of composite, ochre at the tip, a line of light in a channel; a sill, ribs one feels underfoot."""
    y = -e + .5
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            for a, b in ((-e + .3, at - 7.45), (at + 7.45, e - .3)):
                shut(k, a, b, PLATES, .05, 3)([(y - .32, h - .02), (y + .32, h - .02), (y + .30, h + .24), (y - .30, h + .24)])
                n = max(2, round((b - a) / 4.8))
                for i in range(n + 1):
                    x = lerp(a + .12, b - .12, i / n)
                    sweep(k, [(x, y - .16, h + .22), (x, y - .12, h + .66), (x, y, h + 1.10)], (1, 0, 0), lambda t: (.045, lerp(.13, .06, t)), STONE)
                    less(k, -1, -2)
                for z, d in ((.38, -.15), (.52, -.13), (.66, -.12), (.80, -.08), (.94, -.04)):
                    k.pipe([(a + .1, y + d, h + z), (b - .1, y + d, h + z)], .007, 3, TRIM)
                    less(k, -1, -2)
                tube(k, [(a + .04, y, h + .9), (a + .04, y, h + 1.12), (b - .04, y, h + 1.12), (b - .04, y, h + .9)], .032, TRIM, 8, .10)
                k.box(a + .2, b - .2, y + .012, y + .032, h + 1.075, h + 1.092, LAMP)
            for s in (-1, 1):
                x = at + s * 7
                R = lambda w, d0, d1: rounded(rect(x - w, x + w, y + d0, y + d1), .11, 2)
                E = [2, 2, 0] * 4
                k.loft([(R(.56, -.61, .61), h - .02), (R(.56, -.61, .61), h + .05), (R(.54, -.59, .59), h + .07)], TRIM, None, None, (0, 2), E)
                less(k, -2)
                k.loft([(R(.49, -.55, .55), h + .05), (R(.475, -.54, .49), h + .7), (R(.45, -.525, .40), h + 1.5), (R(.42, -.50, .30), h + 2.18)], STONE, None, None, (2,), E)
                less(k, -2)
                k.loft([(R(.39, -.47, .27), h + 2.17), (R(.39, -.47, .26), h + 2.21)], TRIM, None, None, (0,), E)
                less(k, -1, -2)
                k.loft([(R(.418, -.50, .295), h + 2.20), (R(.36, -.495, .14), h + 2.75), (R(.27, -.49, -.06), h + 3.22), (R(.23, -.47, -.13), h + 3.36), (R(.17, -.42, -.18), h + 3.41)], HULL, None, None, (2,), E)
                lamp_rail(k, (x, y + .555, h + .35), (x, y + .355, h + 1.98), (1, 0, 0), CYAN, .032, STONE)
            o = [(at - 5.9, -e + .08), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 5.9, -e + .08)]
            k.loft([([(lerp(at, x, .8), lerp(-e + .5, yy, .4)) for x, yy in o], h - 2.3), (grown(o, -.05), h - .56)], [TRIM, STONE], TRIM, TRIM)
            piece(k, o, h - .58, h - .004, STONE, .06, 3, .30, top=DECK, under=True)
            slab(k, at - 5.96, at + 5.96, -e - .12, -e + .12, h - .02, h + .010, TRIM, .008)
            for i in range(4):
                chip(k, at - 4.0, at + 4.0, -54.48 + .09 * i, -54.44 + .09 * i, h - .01, h + .005, HULL if i == 3 else TRIM)


def flower(k, x, y, h, r):
    """The water garden: a pool in two rounds with rounded kerbs, slabs across it, in the middle five petals leaning in round a core of
    light; raised beds bent round it, trees in them."""
    n = 44
    k.hoop(lip(16.8, 17.5, h - .02, h + .45), n, STONE, (x, y))
    k.loft([(ring(x, y, 16.85, n), h - .02), (ring(x, y, 16.85, n), h + .26)], TRIM, WATER, TRIM)
    only(k, -1)
    k.hoop(lip(8.8, 9.4, h - .02, h + .80), n, STONE, (x, y))
    k.loft([(ring(x, y, 8.85, n), h), (ring(x, y, 8.85, n), h + .62)], TRIM, WATER, TRIM)
    only(k, -1)
    k.lathe([(4.4, h), (4.4, h + .92), (4.36, h + 1.0), (4.25, h + 1.05), (3.9, h + 1.1)], 32, STONE, (x, y), top=STONE)
    less(k, -2)
    for i in range(5):
        t = (17.6, 14.2, 16.4, 12.6, 15.2)[i]
        claw(k, i * TAU / 5 + .5, [(h + .9, 3.4, 3.0, 1.1), (h + 3.5, 4.3, 3.9, 1.2), (h + 7.0, 3.9, 3.4, .95), (h + t * .75, 2.7, 2.0, .6), (h + t, 1.5, .25, .15)], 7, (-.14, .14) if i % 2 == 0 else None, SHELL, steps=(11, 3, 2), c=(x, y))
    k.lathe([(1.1, h + 1), (1.3, h + 4), (1.1, h + 7), (.7, h + 9.5), (.3, h + 10.6), (0, h + 11)], 18, ENGINE, (x, y))
    less(k, -1)
    lit(k, CORE)
    for i in range(10):
        a = -2.75 + (0 if i < 5 else PI * .62)
        q = 10.3 + 1.75 * (i % 5)
        with k.at(x + q * math.cos(a), y + q * math.sin(a), h, a):
            slab(k, -.80, .80, -1.5, 1.5, .34, .48, STONE, .03, 1, .10, under=True)
            slab(k, -.45, .45, -1.1, 1.1, .1, .35, TRIM, .02, 1)
    for i in range(12):
        a = TAU * i / 12
        disc(k, x + 17.15 * math.cos(a), y + 17.15 * math.sin(a), h + .44, .13, .035, LAMP, 8)
    for i, (a0, a1) in enumerate(((.15, .85), (1.05, 1.85), (2.2, 2.95), (4.25, 4.9), (5.15, 5.95))):
        z = h + .62 + .12 * (i % 2)
        for r0, r1 in ((20.8, 21.35), (23.45, 24.0)):
            k.hoop(lip(r0, r1, h - .02, z) if r0 > 22 else [(44.8 - R - .65, q) for R, q in reversed(lip(23.45, 24.0, h - .02, z))], 9, STONE, (x, y), a=(a0, a1))
        for a, s in ((a0, 1), (a1, -1)):
            with k.at(x, y, 0, a):
                slab(k, 20.8, 24.0, *sorted((-.02 * s, .5 * s)), h - .02, z + .012, STONE, .05, 2, .14)
        k.hoop([(21.3, z - .3), (23.5, z - .3), (23.5, z - .10), (23.0, z + .16), (22.4, z + .26), (21.8, z + .16), (21.3, z - .10)], 9, TRIM, (x, y), a=(a0 + .015, a1 - .015))
        lit(k, LEAVES)
        less(k, -1, -2)
        for j in range(2):
            a = lerp(a0, a1, (j + .5) / 2)
            tree(k, x + 22.4 * math.cos(a), y + 22.4 * math.sin(a), z + .15, r.uniform(1.9, 2.6), r, (i + j) % 2 == 1)
        for j in range(2):
            a, q = lerp(a0 + .08, a1 - .08, (j + .2) / 1.4), r.uniform(21.9, 22.9)
            bush(k, x + q * math.cos(a), y + q * math.sin(a), z + .05, z + r.uniform(.7, 1.1), r.uniform(.45, .7), r)


def gallery(k, h, r):
    """Along the west: a house of glass in two storeys, open to the square, under three petals that overlap; doors with long handles,
    slim posts, a roof with a rounded edge; seats and tables before it, a garden on its roof."""
    o = [(-49.6, 9), (-30, 9), (-25, 15), (-25, 43), (-30, 49.6), (-49.6, 49.6)]
    k.loft([(grown(o, -.6), h), (grown(o, -.6), h + 5)], STONE, ROOF, TRIM)
    less(k, -1, -2)
    piece(k, grown(o, -.2), h - .02, h + .32, STONE, .03, 2, .12)
    piece(k, grown(o, 1.5), h + 4.75, h + 5.6, STONE, .16, 3, .8, top=ROOF, under=True)
    up = [(-49.6, 14), (-36, 14), (-31, 19), (-31, 40), (-36, 45), (-49.6, 45)]
    k.loft([(up, h + 5.5), (up, h + 10)], BANDS, ROOF, TRIM)
    less(k, -1, -2)
    for i in range(4):
        g = grown(o, -.55)
        a, b = g[i], g[i + 1]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.3, h + .5, .1), (l - .6, 0, 0), (0, 4.0, 0), 4, i, (l - .6, 4.0), .1)
            less(k, *range(1, 6))
            m = max(1, round(l / 2.6))
            for j in range(m + 1):
                x, great = l * j / m, j % 2 == 0
                slab(k, x - (.08 if great else .03), x + (.08 if great else .03), h + .3, h + 4.78, 0, .34 if great else .2, STONE if great else TRIM, .02, 1, None if great else 0)
            for z, t in ((3.0, .08), (.36, .10), (4.52, .12)):
                chip(k, 0, l, h + z, h + z + t, .08, .20, TRIM)
            for j in (m // 2,) if l < 20 else (m // 4, 3 * m // 4):
                # A pair of doors.
                u0, u1 = l * j / m + .09, l * (j + 1) / m - .04
                for s in (0, 1):
                    c = sorted(((u0 + u1) / 2 + (s * 2 - 1) * .015, (u0, u1)[s]))
                    frame(k, rect(*c, h + .36, h + 3.0), .07, .1, .26, SHELL, .012)
                    handle(k, (u0 + u1) / 2 + (s * 2 - 1) * .14, h + 1.05, h + 1.95, .26, HULL, .016, .06)
        a, b = up[i], up[i + 1]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.2, h + 6.3, .1), (l - .4, 0, 0), (0, 3.0, 0), 4, i + 3, (l - .4, 3.0), .1)
            less(k, *range(1, 6))
            for z in (6.2, 9.3):
                chip(k, 0, l, h + z, h + z + .1, 0, .22, TRIM)
            for j in range(round(l / 3) + 1):
                chip(k, l * j / round(l / 3) - .04, l * j / round(l / 3) + .04, h + 6.2, h + 9.4, 0, .22, STONE)
    for i in range(9):
        bush(k, -28.2 + r.uniform(-.8, .8), 14 + 3.2 * i, h + 5.55, h + r.uniform(6.6, 7.6), r.uniform(.8, 1.2), r)
    for i, (y0, wide, up_, out) in enumerate(((17.5, 19, 10.6, -19.5), (30, 21, 12.4, -18.2), (42, 17, 10.0, -20.2))):
        def at(t, e, i=i, y0=y0, wide=wide, up_=up_, out=out):
            half = wide / 2 * (1 - .55 * t ** 2.2 - .18 * (1 - t) ** 2)
            return lerp(-50.4, out, t) - 1.4 * t * e * e, y0 + e * half + 1.5 * t * (i - 1), h + up_ * (.80 + .42 * math.sin(PI * min(1, t * .78 + .12))) - 3.6 * t ** 4 - 2.4 * e * e * (1 - .3 * t)
        leaf(k, at, 13, 8, .22, SHELL, STONE, HULL if i == 1 else STONE, HULL if i == 1 else None)
        for t in (-1, 1):
            q = Vector(at(.78, t * .55)) - Vector((0, 0, .2))
            tube(k, [(-24.6, y0 + t * wide * .20, h + 5.5), tuple(q)], .13, STONE, 8)
            disc(k, -24.6, y0 + t * wide * .20, h + 5.58, .26, .08, TRIM, 8)
            disc(k, q.x, q.y, q.z - .10, .24, .10, TRIM, 6)
        for j in range(4):
            q = at(.70 + .06 * j, 0)
            slab(k, q[0] - .55, q[0] + .55, q[1] - .11, q[1] + .11, q[2] - .36, q[2] - .20, TRIM, .02, 1, under=True)
            k.box(q[0] - .5, q[0] + .5, q[1] - .08, q[1] + .08, q[2] - .372, q[2] - .355, LAMP)
    for y in (13, 21, 38):
        x = -21.6 + r.uniform(-.4, .4)
        table(k, x, y, h, r, False, STONE, HULL, TRIM)
        k.lathe([(.05, h + .75), (.06, h + .78), (.055, h + .96), (.03, h + .98)], 8, LAMP, (x, y))


def wood(k, h, r):
    """The south-west: a wood in raised beds with rounded corners, narrow ways between them, seats, a figure of light in a clearing."""
    beds = [([(-49.4, -49.4), (-37, -49.4), (-34, -45), (-34, -36), (-39, -32), (-49.4, -32)], .75, 3), ([(-31, -49.4), (-19.4, -49.4), (-19.4, -39), (-24, -35), (-31, -38)], .55, 2), ([(-49.4, -29), (-40, -29), (-36.5, -25), (-36.5, -20), (-49.4, -20)], .55, 2), ([(-33, -27), (-27, -31.5), (-19.4, -31.5), (-19.4, -20), (-33, -20)], .75, 2)]
    for o, up, n in beds:
        planter(k, o, h, up, r, n, (2.5, 3.6), 2)
        for j in range(len(o)):
            a, b = o[j], o[(j + 1) % len(o)]
            if math.dist(a, b) > 6 and (abs(a[0]) < 49 or abs(b[0]) < 49 and abs(b[1]) < 49):
                with k.wall(a, b):
                    glow(k, (.9, h + .07, -.045), (math.dist(a, b) - .9, h + .07, -.045), .025, WARM)
    seat(k, (-33.2, -36.2), (-31.6, -39.8), h, .2)
    seat(k, (-26.0, -34.0), (-22.0, -34.0), h, .2)
    with k.at(-35.0, -29.5, 0, .8):
        k.lathe([(1.5, h - .02), (1.5, h + .24), (1.46, h + .32), (1.36, h + .36), (.9, h + .42)], 28, STONE)
        less(k, -2)
        with k.frame(k_upright(h + 2.35)):
            k.hoop([(1.55, -.14), (1.80, -.14), (1.87, -.07), (1.87, .07), (1.80, .14), (1.55, .14)], 30, SHELL)
        holo(k, (.06, -1.15, h + 1.2), (0, 2.3, 0), (0, 0, 2.3), 1)


def k_upright(z):
    """A frame whose z looks along x, at this height: for a ring that stands on its edge."""
    from mathutils import Matrix
    return Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, z), (0, 0, 0, 1)))


def ground(k, h, r):
    """The south-east: a sports ground in its kerb, seats in rounded steps along it under a slanting leaf on round stays, a panel of light
    over them; its net on slim posts, goals of tube; a kiosk with a counter; beds towards the rail."""
    x0, x1, y0, y1 = 6.0, 38.0, -39.5, -21.5
    carpet(k, rect(x0, x1, y0, y1), h, FIELD, True, .05, STONE)
    frame(k, rect(x0 - .22, x1 + .22, y0 - .22, y1 + .22), .20, h - .02, h + .075, STONE, .025, 2, .2)
    for i in range(4):
        y, z = -42.2 - 1.55 * i, h + .45 * i
        k.box(4.02, 39.98, y - 1.6, y - .06, z - .02, z + .10, TRIM)
        less(k, 0, 1)
        for j in range(4):
            slab(k, 4 + 9 * j + .006, 13 + 9 * j - .006, y - 1.62, y, z + .08, z + .45, STONE, .035, 1, .05, under=True)
            a = 5 + 8.8 * j
            for s in range(2):
                chip(k, a, a + 7.6, y - .84 + .29 * s, y - .57 + .29 * s, z + .44, z + .495, TRIM)
        k.box(4.4, 39.6, y - .055, y - .035, z + .025, z + .065, LAMP)
        for x in (4.4, 22.0, 39.2):
            # Half steps to climb by.
            if i:
                slab(k, x - .38, x + .38, y - .02, y + .36, z - .01, z + .225, STONE, .02, 1, .04)
    for j in range(6):
        slab(k, 4 + 6 * j + .006, 10 + 6 * j - .006, -50.6, -49.4, h - .02, h + 3.2, PLATES, .05, 1, .06, top=STONE)

    def over(t, e):
        a, q = math.sin(PI * (t * .8 + .1)), (e + 1) / 2
        y = lerp(-51.0, -44.0 + 2.6 * a, q)
        return lerp(2.5, 41.5, t), y, h + lerp(4.4 + 1.6 * a, 5.2 + 1.7 * a, q) + (1.0 + .8 * a) * math.sin(PI * q ** .8) * .75
    # (Drawn the other way across, so that its upper face looks up.)
    leaf(k, lambda t, e: over(t, e), 16, 6, .26, SHELL, STONE, HULL)
    for i in range(5):
        x = lerp(6, 38, i / 4)
        q = Vector(over((x - 2.5) / 39, -.05)) - Vector((0, 0, .24))
        tube(k, [(x, -49.9, h + 3.15), tuple(q)], .14, STONE, 8)
        disc(k, x, -49.9, h + 3.18, .30, .08, TRIM, 8)
        q = Vector(over((x - 2.5) / 39, .65)) - Vector((0, 0, .24))
        tube(k, [(x, -49.9, h + 3.3), tuple(q)], .07, STONE, 8)
    for a, b in (((x0 - .8, y0 - .6), (x0 - .8, y1 + .8)), ((x0 - .8, y1 + .8), (x1 + .8, y1 + .8)), ((x1 + .8, y1 + .8), (x1 + .8, y0 - .6))):
        l = math.dist(a, b)
        with k.wall(a, b):
            for u, w in ((0, l * .42), (l * .58, l)) if a[1] == b[1] else ((0, l),):
                for z in (.35, .8, 1.25, 1.7, 2.1):
                    k.pipe([(u, h + z, 0), (w, h + z, 0)], .008, 3, TRIM)
                    less(k, -1, -2)
                tube(k, [(u, h, 0), (u, h + 2.5, 0), (w, h + 2.5, 0), (w, h, 0)], .03, TRIM, 8, .18)
                n = max(1, round((w - u) / 3.6))
                for i in range(1, n):
                    tube(k, [(lerp(u, w, i / n), h, 0), (lerp(u, w, i / n), h + 2.5, 0)], .024, TRIM, 6)
    for x in (x0 + 1.2, x1 - 1.2):
        tube(k, [(x, -32.2, h), (x, -32.2, h + 2.44), (x, -28.8, h + 2.44), (x, -28.8, h)], .055, HULL, 10, .12)
    for x in (x0 - .8, x1 + .8):
        for y in (y0 + 1, y1 - 1):
            disc(k, x, y, h, .28, .05, TRIM, 8)
            k.lathe([(.14, h + .04), (.075, h + 8.5)], 10, TRIM, (x, y))
            less(k, -1, -2)
            slab(k, x - .85, x + .85, y - .27, y + .27, h + 8.52, h + 8.72, STONE, .04, 2, .12, under=True)
            k.box(x - .75, x + .75, y - .2, y + .2, h + 8.505, h + 8.525, LAMP)
    board(k, (15, -46.9, h + 9.6), (14, 0, 0), (0, 0, 5.2), 3, 2, (7, 2.6), .12, True)
    with k.wall((15, -46.96), (29, -46.96)):
        frame(k, rect(-.14, 14.14, h + 9.46, h + 14.94), .15, -.11, .11, TRIM, .03, 2, .12)
    for x in (15.2, 28.8):
        tube(k, [(x, -47.2, h + 6.2), (x, -47.2, h + 14.8)], .11, TRIM, 10)
    # The kiosk, near the crossing.
    o = [(42.6, -24), (47.6, -26.5), (50.2, -22), (49, -18.6), (43.6, -18.6)]
    k.loft([(rounded(grown(o, -.56), .35, 3), h - .02), (rounded(grown(o, -.56), .35, 3), h + .14)], TRIM)
    less(k, -1, -2)
    k.loft([(rounded(grown(o, -.5), .4, 3), h + .12), (rounded(grown(o, -.5), .4, 3), h + 3.0)], PLATES, None, None, (0,), ([2] * 3 + [0]) * 5)
    less(k, -1, -2)
    piece(k, grown(o, .9), h + 2.9, h + 3.4, STONE, .12, 3, .8, top=ROOF, under=True)
    for i in (0, 3, 4):
        g = grown(o, -.5)
        a, b = g[i], g[(i + 1) % 5]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.5, h + 1.0, .02), (l - 1.0, 0, 0), (0, 1.75, 0), 4, 2 + i, (l - 1.0, 1.75), .06)
            less(k, *range(1, 6))
            frame(k, rect(.42, l - .42, h + .94, h + 2.83), .09, -.02, .09, STONE, .02, 1, .06)
            for j in range(1, 3):
                chip(k, lerp(.5, l - .5, j / 3) - .02, lerp(.5, l - .5, j / 3) + .02, h + 1.0, h + 2.76, 0, .06, TRIM)
            with k.upright():
                slab(k, .30, l - .30, -.62, 0, h + .90, h + .97, STONE, .025, 2, .10, under=True)
            if i == 3:
                board(k, (.4, h + 3.55, .9), (l - .8, 0, 0), (0, .8, 0), 1, AMBER, (round(l), 1), .12, True)
                for x in (.8, l - .8):
                    tube(k, [(x, h + 3.38, .84), (x, h + 3.7, .84)], .03, TRIM, 6)
    planter(k, [(43.4, -49.4), (49.4, -49.4), (49.4, -30), (46.4, -30), (43.4, -34)], h, .6, r, 2, (1.9, 2.6), 4)
    planter(k, [(-1.6, -49.4), (1.8, -49.4), (1.8, -27), (-1.6, -23.5)], h, .6, r, 2, (1.5, 1.7), 5, soft_=.6)


def about(k, h, r):
    """What stands about: lamps in arches over the way north, benches bent like bows, panels that tell the way, trees in round tubs; people."""
    for y in (9, 18, 27, 36, 45):
        way = curve([(-16.0, y, h + .2), (-15.6, y, h + 3.4), (-13.2, y, h + 6.2), (-9.4, y, h + 7.0), (-6.6, y, h + 6.5)], 11)
        sweep(k, way, (0, 1, 0), lambda t: (lerp(.26, .16, t), lerp(.62, .12, t)), PLATES)
        slab(k, -10.7, -6.9, y - .09, y + .09, h + 6.60, h + 6.68, TRIM, .015, 1, under=True)
        k.box(-10.6, -7.0, y - .06, y + .06, h + 6.585, h + 6.605, LAMP)
        slab(k, -16.55, -15.45, y - .38, y + .38, h - .02, h + .40, STONE, .05, 2, .16)
    for a, b in (((-1.6, 6.2), (-1.6, 10.6)), ((-1.6, 42), (-1.6, 46.4)), ((4, 5.0), (9, 5.0)), ((-24, 4.9), (-20, 4.9)), ((-30, -18.4), (-25, -18.4)), ((10, -19.4), (15, -19.4))):
        seat(k, a, b, h)
    for i, (x, y, t) in enumerate(((-17.8, 5.6, .6), (-1.9, -18.9, -2.4), (40.8, 3.9, 0), (-40, 5.8, 0))):
        with k.at(x, y, h, t):
            slab(k, -.68, .68, -.26, .26, -.02, .035, TRIM, .012, 1, .12)
            R = lambda w, d: rounded(rect(-w, w, -d, d), d * .7, 2)
            k.loft([(R(.55, .15), .02), (R(.52, .125), .9), (R(.475, .095), 1.8), (R(.45, .08), 2.42), (R(.44, .07), 2.48), (R(.41, .045), 2.51)], STONE, HULL, None, (2,), [2, 2, 0] * 4)
            less(k, -2)
            for turn in (0, PI):
                with k.at(turn=turn):
                    board(k, (-.36, -.155, .95), (.72, 0, 0), (0, .05, 1.25), 3 if i % 2 else 2, (2, CYAN, 5, WARM)[i], ((1, 1.7), (3, 5))[i % 2 == 0], .04)
                    less(k, *range(1, 6))
                    for u, v in (((-.38, -.160, .92), (-.38, -.105, 2.23)), ((.38, -.160, .92), (.38, -.105, 2.23)), ((-.39, -.160, .92), (.39, -.160, .92)), ((-.39, -.105, 2.23), (.39, -.105, 2.23))):
                        k.bar(u, v, .035, .035, TRIM)
    for x, y in ((8, 47), (47.6, 40), (46, 8.6), (3, 12)):
        # A tree in a round tub that swells, its lip turned in.
        k.lathe([(.62, h - .01), (.66, h + .04), (.95, h + .34), (1.10, h + .66), (1.10, h + .74), (1.06, h + .79), (1.00, h + .78), (.95, h + .64)], 18, PLATES, (x, y), flags=(2,))
        less(k, -1, -2)
        k.lathe([(.98, h + .60), (.60, h + .72), (0, h + .76)], 12, TRIM, (x, y))
        less(k, -1)
        lit(k, LEAVES)
        tree(k, x, y, h + .7, r.uniform(1.2, 1.6), r)
    crowd = [(-7.4, 14, 1.6), (30, -5, 3.1), (16, -9.5, .1), (24 + 18.9 * math.cos(4.6), 27 + 18.9 * math.sin(4.6), 1.5)]
    walkers(k, crowd, h, r, ((TRIM, HULL, SHELL, STONE, TRIM), (TRIM, UNDER, STONE), STONE, (UNDER, UNDER, HULL)))


def plaza(k, p, s):
    """The square: pale stone level with the deck, two broad walks free across it; water in steps round a flower of
    composite with a heart of light, a gallery under three petals, a wood in raised beds, a sports ground and its
    seats; a fine rail over the void."""
    if not k.near:
        return square_afar(k, p, s)
    h, r, e = 90.0, random.Random(s + 3), 52.0
    with k.heap("body"):
        o = cut(-50, 50, -50, 50, 6)
        rise(k, o, [(0, -31.5), (0, 0), (0, 14), (-2.5, 14), (-2.5, 34), (0, 36), (0, 39), (-3, 39), (-3, 59), (0, 61), (0, 63), (-2.5, 63), (-2.5, 79), (0, 81.5)], [UNDER, PIERS, STONE, BANDS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE, PIERS, TRIM], ROOF, TRIM)
        E = lambda d: rect(-e + d, e - d, -e + d, e - d)
        k.loft([(rect(-49.5, 49.5, -49.5, 49.5), h - 9.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 3.6), (E(.03), h - 3), (E(.03), h - .05), (E(.05), h - .015), (E(.08), h)], [PLATES, STONE, STONE], DECK, TRIM, (0, 0, 0, 2, 2))
    walks = [(rect(-51.5, 51.5, y, y + w), m) for y, w, m in ((-17.2, .7, STONE), (3.4, .7, STONE), (-16.2, .16, HULL))] + [(rect(x, x + w, -51.5, 51.5), m) for x, w, m in ((-16.4, .7, STONE), (-3.6, .7, STONE), (-15.4, .16, HULL))]
    dots = [(square(x, y, .34), LAMP) for x in range(-48, 50, 8) for y in (-15.2, 2.9)] + [(square(x, y, .34), LAMP) for y in (-46, -38, -30, -22, 8, 16, 24, 32, 40, 48) for x in (-14.4, -4.4)]
    k.inlay(h, DECK, walks + dots)
    with laid(k), fine(k):
        c = rect(-50, 50, -50, 50)
        for q in range(4):
            with k.wall(c[q], c[(q + 1) % 4]):
                for j in range(4):
                    x, y = 9 + 23 * j + r.uniform(-3, 3), 4 * r.randrange(4, 17)
                    if j == (q * 2 + 1) % 4:
                        mouth(k, x, x + 11, y + 1, y + 7, r, 1.2, 3.0)
                    else:
                        lodge(k, x, x + r.uniform(7, 12), y, y + 8, r.uniform(1.6, 2.6), BANDS if j % 2 else PIERS, None, WARM if j % 2 else None)
                glow(k, (6, 81.0, .4), (94, 81.0, .4), .14, (CYAN, WARM)[q % 2])
        flower(k, 24, 27, h, r)
        gallery(k, h, r)
        wood(k, h, r)
        ground(k, h, r)
        rail(k, h, e, (-9.6, -4.0, 9.6, 12.0))
        about(k, h, r)
