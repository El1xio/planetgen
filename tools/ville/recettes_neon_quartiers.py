"""Style "neon", the racks: what gives its quarters each a face of its own (sortes.py: port1 to arene). The port, the
refinery, the oldest streets, the one garden; the towers that serve them; the house of those who own it all, and the pit
where the others forget it. Said with the words of the other three files, and a few of their own.

What grows is SHELL in `parc`, where nothing else may be (the program draws it green there), painted sheet elsewhere."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, ring, soft, square, turned
from recettes_neon import (ACID, CYAN, GROW, HUES, LETTERS, MAG, PAINTS, RED, SCREEN, SHEET, STALL, SUNK, TUBE, awning, blade, board, cable, coded, huts, laid, lanterns, less, panel,
                           pylon, quilt, screen, skin, someone, stand, tank, tube)
from recettes_neon_blocs import (clip, coolers, dishes, flanks, flight, foot, front, garden, glass, kerb, lid, line, market, mass, pane, pile, plant, post, row, scatter, shift, shops, sides, slats,
                                 tanks, town, walk, yard)
from recettes_neon import ads
from recettes_neon_tours import front as face, lift, piece, yard as lots

LEAF = 99  # what grows, until the garden is done (greened)


# ---- Paint and light on a level ----

def about(o, c, f):
    """An outline drawn in towards a point."""
    return [(c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f) for x, y in o]


def band(k, o, i, z, mat, which=None, skip=0):
    """Paint between two outlines, or light if it has a number; skip: one side in so many is left out."""
    n = len(o)
    v = [(x, y, z) for x, y in o] + [(x, y, z) for x, y in i]
    uv = coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]) if which is not None else None
    k.put(v, [((a, (a + 1) % n, n + (a + 1) % n, n + a), mat if which is None else ENGINE, 0 if which is None else 1, uv and list(uv)) for a in range(n) if not skip or a % skip])


def strip(k, a, b, w, z, mat, which=None):
    """A line on a level from a to b."""
    l = math.dist(a, b)
    x, y = (b[1] - a[1]) / l * w / 2, (a[0] - b[0]) / l * w / 2
    uv = coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]) if which is not None else None
    k.put([(a[0] + x, a[1] + y, z), (b[0] + x, b[1] + y, z), (b[0] - x, b[1] - y, z), (a[0] - x, a[1] - y, z)], [((0, 1, 2, 3), mat if which is None else ENGINE, 0 if which is None else 1, uv)])


def sheet(k, o, z, mat):
    """An outline painted whole."""
    k.put([(x, y, z) for x, y in o], [(tuple(range(len(o))), mat, 0, None)])


# ---- What grows ----

def leafy(k, *which):
    """Faces of the last solid (none said: all) grow."""
    s = k.heaps[k.into][-1]
    for i in which or range(len(s.f)):
        s.f[i] = (s.f[i][0], getattr(k, "grows", HULL), *s.f[i][2:])


def greened(k):
    """In the garden what grows is SHELL, which is drawn as grass and leaves there, and nothing else is."""
    r = random.Random(5)
    for s in [*k.laid, *(q for h in k.heaps.values() for q in h)]:
        other = r.choice((HULL, PLATES, HULL, STONE))
        s.f = [(c, SHELL if m == LEAF else other if m == SHELL else m, g, uv) for c, m, g, uv in s.f]


def lump(k, x, y, z0, z1, q, n, r, lean=0.0):
    """A part of a crown, no two alike."""
    a, j = r.uniform(0, TAU), [r.uniform(.80, 1.18) for _ in range(n)]
    o = lambda f, e=0.0: [(x + e + q * f * j[i] * math.cos(a + TAU * i / n), y + q * f * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    h = z1 - z0
    if k.near:
        k.loft([(o(.64), z0), (o(1), z0 + h * .36), (o(.72, lean), z0 + h * .76), ([(x + lean, y)], z1)], TRIM, flags=(1,))
    else:
        k.loft([(o(.8), z0), (o(1), z0 + h * .4), ([(x, y)], z1)], TRIM, flags=(1,))
    leafy(k)
    if not k.near:
        less(k, -1)


def tree(k, x, y, z, q, r, kind=None):
    """A tree, its crown q metres in radius: 0 a round one, 1 a flat one on a long trunk, 2 a column."""
    kind = r.choice((0, 0, 0, 1, 2)) if kind is None else kind
    if not k.near:
        return lump(k, x, y, z + q * (.4 if kind < 2 else .1), z + q * (2.3, 2.6, 4.0)[kind], q * (1.05 if kind < 2 else .5), k.by(5, 5, 4), r)
    if kind == 2:
        k.loft([(ring(x, y, q * .16, 6), z), (ring(x, y, q * .46, 6, .3), z + q * .8), (ring(x, y, q * .36, 6, .6), z + q * 2.6), ([(x, y)], z + q * 4.1)], TRIM, flags=(1,))
        return leafy(k)
    h = q * (.9 if kind == 0 else 1.8)
    k.loft([(ring(x, y, q * .13, 4), z - SUNK), (ring(x + q * .1, y, q * .07, 4), z + h + q * .3)], MACHINE)
    less(k, -1, -2)
    if kind == 1:
        a = r.uniform(0, TAU)
        lump(k, x + q * .1, y, z + h, z + h + q * .75, q * .95, 7, r)
        return lump(k, x + q * .7 * math.cos(a), y + q * .7 * math.sin(a), z + h * .8, z + h * .8 + q * .55, q * .55, 5, r)
    lump(k, x, y, z + h * .75, z + h + q * 1.35, q * .82, 7, r, q * .12)
    a = r.uniform(0, TAU)
    for i, f in enumerate((.62, .5)[:getattr(k, "lumps", 2)]):
        b = a + 2.4 * i
        lump(k, x + q * .62 * math.cos(b), y + q * .62 * math.sin(b), z + h * (.62 + .2 * i), z + h + q * (.75 - .1 * i), q * f, 5, r)


def grove(k, spots, z, r, kind=None):
    """Trees where they are said to be: (x, y, radius)."""
    for x, y, q, *own in spots:
        tree(k, x, y, z(x, y) if callable(z) else z, q, r, own[0] if own else kind)


def lawn(k, o, z, rise=.5, edge=PLATES):
    """Grass between low kerbs, a little domed."""
    if k.far:
        k.loft([(o, z - .1), (o, z + .5)], TRIM)
        leafy(k, -1)
        return less(k, -2)
    c = (sum(x for x, _ in o) / len(o), sum(y for _, y in o) / len(o))
    if k.near:
        k.loft([(o, z - SUNK), (o, z + .45)], edge, edge)
        less(k, -2)
    k.loft([(about(o, c, .97), z), (about(o, c, .97), z + .55), (about(o, c, .6), z + .55 + rise * .8), ([c], z + .6 + rise)], TRIM, flags=(1,))
    s = k.heaps[k.into][-1]
    s.f = [(c_, m, 1, [(s.v[j].x, -s.v[j].y) for j in c_]) for c_, m, _, _ in s.f]
    leafy(k)
    less(k, -1, *range(len(o)))


# ---- The port ----

def along(k, secs, wall, top=None, under=TRIM):
    """A body lying along x through its sections: (x, outline as (y, z), counter-clockwise seen from ahead)."""
    n, v, f = len(secs[0][1]), [(x, y, z) for x, o in secs for y, z in o], []
    for j in range(len(secs) - 1):
        for i in range(n):
            c = (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
            f.append((c, k.matter(c, v, wall, top or wall, under), 0, None))
    m = len(secs) * n
    k.put(v, f + [(tuple(reversed(range(n))), wall, 0, None), (tuple(range(m - n, m)), wall, 0, None)])


def ship(k, x, y, z, turn, l, r, kind=0):
    """A working craft at rest, l metres long: 0 a lighter with its belly open, 1 a carrier of boxes, 2 a tug, all engine."""
    paint, other = r.sample((SHELL, HULL, PLATES, HULL), 2)
    with k.at(x, y, z, turn):
        if k.far:
            return stand(k, -l / 2, l / 2, -l * .17, l * .17, 0, l * .22, HULL, paint)
        w, h, g = l * .17, l * .2, l * .055
        sec = lambda a, lo, hi, c=.45: [(-a * c, lo), (a * c, lo), (a, lerp(lo, hi, .35)), (a, lerp(lo, hi, .62)), (a * .62, hi), (-a * .62, hi), (-a, lerp(lo, hi, .62)), (-a, lerp(lo, hi, .35))]
        if kind == 0:
            along(k, [(-l * .5, sec(w * .7, g + h * .25, g + h * .8)), (-l * .42, sec(w, g, g + h)), (l * .12, sec(w, g, g + h)), (l * .36, sec(w * .72, g + h * .05, g + h * .8)), (l * .5, sec(w * .34, g + h * .16, g + h * .46))], paint, other if k.near else paint)
        elif kind == 1:
            along(k, [(l * .22, sec(w * .9, g, g + h * 1.05)), (l * .40, sec(w * .86, g, g + h * .95)), (l * .5, sec(w * .5, g + h * .1, g + h * .5))], paint, other)
            k.box(-l * .48, l * .24, -w * .32, w * .32, g + h * .1, g + h * .42, TRIM)
            for i in range(4):
                for t in (-1, 1):
                    if k.near or t > 0:
                        a = -l * .40 + l * .152 * i
                        k.box(a, a + l * .145, *sorted((t * w * .04, t * w * .98)), g + h * .3, g + h * r.choice((.75, 1.05)), r.choice((SHELL, HULL, PLATES, STONE)), r.choice((SHELL, HULL, PLATES)))
            along(k, [(-l * .5, sec(w * .7, g, g + h * .9)), (-l * .41, sec(w * .9, g, g + h))], other)
        else:
            along(k, [(-l * .46, sec(w * 1.1, g, g + h * 1.1, .6)), (-l * .05, sec(w * 1.25, g, g + h * 1.25, .6)), (l * .22, sec(w * .9, g, g + h * .95)), (l * .46, sec(w * .7, g + h * .1, g + h * .5))], paint, other)
        # Its engines at both sides, their mouths alight.
        for t in (-1, 1):
            e = l * (.055 if kind < 2 else .085)
            u = t * (w + e * .7)
            k.pipe([(-l * .52, u, g + h * .5), (-l * (.18 if kind < 2 else 0), u, g + h * .5)], e, k.by(8, 5, 3), other)
            k.box(-l * .52 - .12, -l * .52 + .1, u - e * .6, u + e * .6, g + h * .5 - e * .6, g + h * .5 + e * .6, ENGINE)
            if k.near:
                k.box(-l * .4, -l * .24, *sorted((t * w * .7, u)), g + h * .42, g + h * .58, TRIM)
                for a in (-.32, .2):
                    k.box(l * a - .3, l * a + .3, t * w * .5 - .3, t * w * .5 + .3, -SUNK, g + h * .2, TRIM)
                    less(k, 0, 1)
                    k.box(l * a - .8, l * a + .8, t * w * .5 - .7, t * w * .5 + .7, -SUNK, .3, MACHINE)
                    less(k, 0)
        if k.near:
            # The cabin's windows, a hatch, what is bolted on.
            k.box(l * .36, l * .43, -w * .42, w * .42, g + h * .52, g + h * .80, BANDS, paint)
            k.box(-l * .3, -l * .14, -w * .4, w * .4, g + h * .96, g + h * 1.12 + (.2 * h if kind == 2 else 0), MACHINE, TRIM)
            k.box(l * .0, l * .07, -w * .2, w * .35, g + h * .9, g + h * 1.1, TRIM)
            k.mast(-l * .1, w * .3, g + h, .12, min(1.5, l * .1))
            tube(k, (-l * .3, -w * 1.02, g + h * .3), (l * .1, -w * 1.02, g + h * .3), .07, r.choice((MAG, CYAN, RED)))


def pad(k, o, c, z0, z1, hue, r, top=DECK, wall=STONE, paint=SHELL, marks=True):
    """A deck where ships come down: wider than the drum that bears it, a line of light round it, rings painted on it."""
    if k.far:
        k.loft([(o, z0), (o, z1)], wall, top, TRIM)
        less(k, -2)
        return
    n, d = len(o), grown(o, -4.2)
    k.loft([(d, z0 - .1), (d, z1 - 5.4), (o, z1 - 2.2), (o, z1)], [wall, TRIM, PLATES], top, TRIM)
    less(k, -2)
    for i, (a, b) in enumerate(sides(o)):
        line(k, a, b, z1 - 1.25, hue)
        if k.near:
            u, v = lerp(a[0], b[0], .5), lerp(a[1], b[1], .5)
            with k.at(u, v, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                l = math.dist(a, b) / 2
                # What bears its lip; a net out over the edge.
                k.bar((0, 4.1, z1 - 9), (0, .5, z1 - 2.6), .5, .7, TRIM)
                less(k, 0, 1)
                if i % 3:
                    k.box(-l + .3, l - .3, -1.7, .05, z1 - .75, z1 - .6, TRIM)
                    less(k, 0)
    if marks:
        band(k, about(o, c, .94), about(o, c, .895), z1 + .12, paint)
        if k.near:
            band(k, about(o, c, .80), about(o, c, .785), z1 + .12, None, hue)
            band(k, about(o, c, .62), about(o, c, .56), z1 + .12, STONE, skip=3)
            q = math.dist(o[0], c)
            for i in range(4):
                with k.at(c[0], c[1], 0, i * PI / 2 + .3):
                    strip(k, (q * .20, 0), (q * .46, 0), q * .05, z1 + .13, paint)
                    strip(k, (q * .66, -q * .03), (q * .76, -q * .03), q * .025, z1 + .13, None, RED)
    if k.near:
        for i, (x, y) in enumerate(about(o, c, .975)):
            if n < 13 or i % 2:
                stand(k, x - .2, x + .2, y - .2, y + .2, z1, z1 + .5, TRIM)
                stand(k, x - .14, x + .14, y - .14, y + .14, z1 + .5, z1 + .8, LAMP)


def goods(k, x, y, z, n, r, wide=5.0):
    """What waits: boxes, drums, some under a sheet."""
    if not k.near:
        return
    for _ in range(n):
        a, b, u, v = r.uniform(.9, 2.8), r.uniform(.9, 2.0), r.uniform(-wide, wide), r.uniform(-wide, wide) * .6
        with k.at(x + u, y + v, 0, r.uniform(-.3, .3)):
            stand(k, -a / 2, a / 2, -b / 2, b / 2, z, z + r.uniform(.7, 2.4), r.choice(PAINTS), r.choice(PAINTS))


def lamp(k, x, y, z, h, arm=1.2):
    """A lamp to work by."""
    if k.near:
        stand(k, x - .1, x + .1, y - .1, y + .1, z, z + h, TRIM)
        less(k, 0)
        stand(k, x - arm, x + arm, y - .3, y + .3, z + h, z + h + .3, LAMP)


def hoist(k, x, y, w, z0, z1, hue, r):
    """A lift by itself: four posts, its machine on top, the cabin alight."""
    stand(k, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, PLATES, ROOF)
    if k.far:
        return
    stand(k, x - w / 2 - .5, x + w / 2 + .5, y - w / 2 - .5, y + w / 2 + .5, z1, z1 + 2.6, MACHINE, TRIM)
    if k.near:
        for i in range(4):
            with k.at(x, y, 0, i * PI / 2):
                k.box(-w * .3, w * .3, -w / 2 - .5, -w / 2 + .1, z0, z1 - .4, BANDS)
                less(k, 0)
                k.box(w / 2 - .5, w / 2 + .4, -w / 2 - .4, -w / 2 + .5, z0, z1, TRIM)
                less(k, 0)
        for q in (.25, .5, .75):
            k.prism(square(x, y, w + 1.6), lerp(z0, z1, q), lerp(z0, z1, q) + .6, TRIM, TRIM, TRIM)


def port1(k, p, s):
    """The landing fields: four broad decks, no two of a shape or a height, on the drums they stand on; craft at rest on
    some; in the pits between them the fuel, the mains and the people who live off both."""
    r = random.Random(s * 61 + 50)
    hues, tall, z0 = HUES[(s + 1) % 5], 70, k.by(20, 20, 27)
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, k.by(DECK, DECK, ROOF))
    A, B, C, D = (-19.5, -19.5), (27.5, 22), (31, -28.5), (-27, 31)
    oa, ob, oc = ring(*A, 30, k.by(28, 16, 9)), ring(*B, 24.5, 8, PI / 8), ring(*C, 18.5, 6, .2)
    od = soft(*D, 42, 31, 7, 1)
    za, zb, zc, zd = 42, 48, 36.5, 38.5
    with laid(k):
        pad(k, oa, A, z0, za, hues[0], r, DECK, STONE, SHELL)
        pad(k, ob, B, z0, zb, hues[1], r, k.by(PLATES, PLATES, MACHINE), PIERS, HULL)
        pad(k, oc, C, z0, zc, hues[1], r, k.by(STONE, STONE, PLATES), BANDS, SHELL)
        pad(k, od, D, z0, zd, hues[0], r, DECK, STONE, PLATES, not k.near)
        ship(k, A[0] + 3, A[1] - 2, za, .62, 31, r, 0)
        ship(k, -31, 33, zd, -.25, 19, r, 1)
        ship(k, 34, -29, zc, 2.2, 15, r, 2)
        hoist(k, -1.4, 13.5, 6, z0, k.by(57, 57, 60), hues[0], r)
        for o, z, full in ((oa, za, .75), (ob, zb, .5), (oc, zc, .3), (od, zd, .7)):
            # Those who live under the decks.
            for a, b in sides(grown(o, -4.2)) if k.near else ():
                for lo in range(z0 + 1, int(z) - 9, 8):
                    front(k, a, b, lo, min(lo + 8, z - 6), r, full)
                line(k, a, b, z - 6.1, hues[z > 40])
        if k.far:
            band(k, about(oa, A, .93), about(oa, A, .84), za + .3, SHELL)
            sheet(k, ring(*A, 6, 5), za + .3, STONE)
            band(k, about(ob, B, .92), about(ob, B, .80), zb + .3, HULL)
            sheet(k, square(*B, 11), zb + .3, SHELL)
            quilt(k, (-22, -9, 20, 42), zd, 2, r)
            stand(k, 38, 47, 2, 9, zb - 1, 60, STONE, HULL)
            quilt(k, (-47, 2, 11, 15), z0, 3, r)
            quilt(k, (13, 47, -9, -1), z0, 3, r)
            return
        # On the square deck: berths side by side, one of them taken.
        if k.near:
            for i in range(4):
                x = -44 + 10.6 * i
                strip(k, (x, 18.5), (x, 43.5), .5, zd + .12, SHELL)
                strip(k, (x + 1.5, 20), (x + 9, 20), .35, zd + .12, None, hues[1])
            ship(k, -12.5, 30, zd, PI / 2 + .1, 13, r, 2)
        # The house of those who wait, at the edge of the high deck; the tower of who counts them.
        stand(k, 37, 48.4, 1.6, 8.8, z0, zb + 5, STONE, ROOF)
        front(k, (37, 1.6), (48.4, 1.6), 30, zb + 4.6, r, .8)
        front(k, (48.4, 1.6), (48.4, 8.8), 30, zb + 4.6, r, .8)
        with k.at(42.7, 5.2):
            stand(k, -4, 4, -2.8, 2.8, zb + 5, zb + 8.4, BANDS, ROOF)
            k.box(-4.8, 4.8, -3.6, 3.6, zb + 8.4, zb + 8.9, TRIM, ROOF)
            dishes(k, 8, 6, zb + 8.9, r, hues[0])
        with k.wall((48.6, 2), (48.6, 8)):
            blade(k, 3, 30, 50, .2, 2.8, hues[0], .4)
        # Fuel at the edge of each deck, its hoses.
        for x, y, z, a in ((-44.5, -31, za, .4), (-1, -41, za, 1.1), (5, -8, za, 2.4), (46, 32, zb, 0), (14, 40, zb, 2), (44, -40, zc, .5)):
            with k.at(x, y, z, a):
                stand(k, -1, 1, -.7, .7, 0, 2.1, r.choice((SHELL, HULL)), TRIM)
                if k.near:
                    pane(k, (-.7, -.78, .9), (1.4, 0, 0), (0, 0, 1.1), SHEET, r.choice(hues), (2, 1))
                    k.pipe([(.8, 0, .4), (3, 1, .15), (6, .2, .15), (8, 1.5, .15)], .16, 4, TRIM)
                    less(k, -1, -2)
        for x, y, z in ((-38, -39, za), (4, -30, za), (-6, 5, za), (40, 38, zb), (13, 10, zb), (22, -40, zc), (-9, 42, zd), (-43, 20, zd)):
            goods(k, x, y, z, 6, r, 2.6)
            lamp(k, x + 1.5, y + 2, z, 6.5 if z < zb else 1.7)
        if k.near:
            for z, q in ((za, A), (zb, B), (zc, C), (zd, D)):
                for _ in range(3):
                    someone(k, q[0] + r.uniform(-14, 14), q[1] + r.uniform(4, 12), z, r.uniform(0, TAU), r)
        # Gangways from deck to deck.
        walk(k, (-1, 4), (-1, 10.5), 41.5, 2.2, hues[1])
        k.bar((-1, 16, 41.5), (8, 22, 47.6), 2.2, .5, TRIM)
        walk(k, (8.6, -26), (14, -27), 36, 2.4, hues[0])
        walk(k, (-8, 26), (-4, 17), 38, 2, hues[0])
        # The pits: tanks in a row, mains, huts under the lips.
        for x, y, w, d, kind in ((-43, 11, 9, 8, town), (-30, 13, 14, 5, tanks), (-16, 12.5, 12, 6, town), (21, -5, 15, 9, tanks), (36, -5, 13, 9, plant), (11, -40, 7, 14, town), (7, 40, 7, 12, tanks), (1, 27, 6, 14, town), (45, -10, 6, 7, market)):
            with k.at(x, y):
                stand(k, -w / 2, w / 2, -d / 2, d / 2, z0, z0 + 5, r.choice((PLATES, STONE, MACHINE)), ROOF)
                kind(k, w - 1, d - 1, z0 + 5, r, hues[0])
        for i in range(k.by(6, 3, 0)):
            y = -1.6 + 1.5 * i
            k.pipe([(12 + i, -13 + i, z0 + 6 + i), (12 + i, y, z0 + 6 + i), (50.6, y, z0 + 6 + i), (50.6, y, -20)], .6, k.by(6, 4, 3), (SHELL, HULL, TRIM)[i % 3])
            less(k, -1, -2)
        flanks(k, 1, z0 - 1, r, hues, k.by(8, 6, 0), 34, .5)


def saw(k, x0, x1, y0, y1, z, n, rise, tops):
    """A roof of n teeth along x, each with its panes on the steep side."""
    for i in range(n):
        a, b = lerp(x0, x1, i / n), lerp(x0, x1, (i + 1) / n)
        v = [(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z), (b, y0, z + rise), (b, y1, z + rise)]
        k.put(v, [((0, 4, 5, 3), tops[i % len(tops)], 0, None), ((1, 2, 5, 4), BANDS, 0, None), ((0, 1, 4), PLATES, 0, None), ((2, 3, 5), PLATES, 0, None)])
        if k.near:
            k.box(b - .25, b + .35, y0 - .2, y1 + .2, z + rise - .1, z + rise + .35, TRIM)
            m = max(3, round((y1 - y0) / 6))
            for j in range(1, m):
                y = lerp(y0, y1, j / m)
                k.box(b - .1, b + .3, y - .15, y + .15, z, z + rise, TRIM)
                less(k, 0, 1)
            y = lerp(y0, y1, (.3, .62, .45, .8)[i % 4])
            with k.at((a + b) / 2, y, 0):
                stand(k, -1.2, 1.2, -1.5, 1.5, z + rise * .3, z + rise * .5 + 1.6, MACHINE, TRIM)


def gate(k, a, b, u, w, h, z, r, hue, ajar=.5):
    """A door a ship could go through, in the wall from a to b: the light of the hall, its leaves pushed aside."""
    with k.wall(a, b):
        pane(k, (u, z + .05, .10), (w, 0, 0), (0, h, 0), STALL, r.randrange(17), (w / 2.6, h / 2.6))
        for x0, x1, y0, y1 in ((u - 1, u, z, z + h + 1), (u + w, u + w + 1, z, z + h + 1), (u, u + w, z + h, z + h + 1)):
            k.box(x0, x1, y0, y1, -SUNK, 1.4, TRIM)
            less(k, 0)
        n = k.by(6, 2, 0)
        for i in range(n):
            t = w * ajar / n
            x = u + (i * t if i % 2 else w - (i + 1) * t)
            panel(k, x + .05, x + t - .05, z, z + h - .1, .35 + .2 * (i % 3), (SHELL, PLATES, SHELL, HULL)[i % 4])
        tube(k, (u - 1, z + h + 1.3, 1.3), (u + w + 1, z + h + 1.3, 1.3), k.by(.12, .2, .3), hue)
        if k.near:
            pane(k, (u + w * .2, z + h + 1.9, .5), (w * .6, 0, 0), (0, 2.2, 0), LETTERS, hue, (round(w * .6 / 2), 1))
            for i in range(5):
                x = u + w * (i + .5) / 5
                panel(k, x - .3, x + .3, z + h + .2, z + h + .7, 2.0, LAMP)


def boxes(k, x, y, z, nx, ny, high, r, l=9.6, w=2.6):
    """Freight in stacks, nx along by ny across, no two stacks of a height; in some a light: somebody lives there."""
    for i in range(nx):
        for j in range(ny):
            h = r.choice(high)
            if not h:
                continue
            a, b = x + i * (l + .5), y + j * (w + .35)
            if not k.near:
                stand(k, a, a + l, b, b + w, z, z + 2.9 * h, r.choice((SHELL, HULL, PLATES)), r.choice((SHELL, HULL, PLATES, MACHINE, STONE)))
                continue
            for t in range(h):
                e = r.uniform(-.18, .18)
                k.box(a + e, a + l + e, b, b + w, z + 2.95 * t, z + 2.95 * t + 2.85, r.choice((SHELL, HULL, PLATES, SHELL, HULL, STONE, MACHINE)), r.choice((SHELL, HULL, PLATES, MACHINE)))
                less(k, 0)
            if j == 0 and r.random() < .35:
                pane(k, (a + 1, b - .08, z + .2), (3.4, 0, 0), (0, 0, 2.2), STALL, r.randrange(17), (3.4, 2.5))


def gantry(k, x, y0, y1, z0, z, r, hue, at=.5, turn=0.0):
    """A crane astride a yard: two legs on each side, a beam that runs out over them, a box in its claws."""
    if k.far:
        stand(k, x - 1.4, x + 1.4, y0 - 3, y1 + 3, z - 3, z, HULL, SHELL)
        for y in (y0, y1):
            stand(k, x - 2, x + 2, y - 1, y + 1, z0, z - 3, HULL)
        return
    for t in (-1.8, 1.8):
        k.box(x + t - .5, x + t + .5, y0 - 4, y1 + 4, z - 2.8, z, SHELL, TRIM)
    for y in (y0, y1):
        for t in (-1, 1):
            k.bar((x + 4.6 * t, y, z0), (x + 1.8 * t, y, z - 2.6), k.by(1.1, 1.3, 2), k.by(1.1, 1.3, 2), SHELL)
        k.box(x - 5.6, x + 5.6, y - .8, y + .8, z0 + .2, z0 + 1.6, MACHINE)
        k.box(x - 3.4, x + 3.4, y - .4, y + .4, lerp(z0, z, .5), lerp(z0, z, .5) + .8, SHELL)
    if k.near:
        n = round((y1 - y0) / 5)
        for i in range(n):
            a, b = lerp(y0, y1, i / n), lerp(y0, y1, (i + 1) / n)
            k.bar((x + (1.8 if i % 2 else -1.8), a, z - .3), (x - (1.8 if i % 2 else -1.8), b, z - .3), .28, .28, TRIM)
            less(k, 0, 1)
    y = lerp(y0, y1, at)
    stand(k, x - 2.6, x + 2.6, y - 3, y + 3, z, z + 2.8, MACHINE, TRIM)
    k.box(x + 2.5, x + 5, y - 1.4, y + 1.4, z - 6.2, z - 3, BANDS, HULL)
    for t in (-3.6, 3.6):
        k.box(x - .07, x + .07, y + t - .07, y + t + .07, z - 13, z - 2.8, TRIM)
        less(k, 0, 1)
    k.box(x - 1.3, x + 1.3, y - 4.8, y + 4.8, z - 15.8, z - 13, HULL, SHELL)
    tube(k, (x - 2.5, y0 - 4, z - 1.4), (x - 2.5, y1 + 4, z - 1.4), k.by(.12, .2, .3), hue)


def port2(k, p, s):
    """The sheds: one long hall under a roof like a saw, two vaults beside it, a lower one across; before their doors, as
    high as a house, an apron of wet deck with the freight in stacks, rails, two cranes."""
    r = random.Random(s * 67 + 51)
    hues, tall, z0 = HUES[(s + 2) % 5], 80, 26
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, k.by(DECK, DECK, DECK))
    E = 47.6
    with laid(k):
        # The long hall.
        stand(k, -E, 13, 15, E, z0, 45, STONE, ROOF)
        saw(k, -E, 13, 15.2, E - .2, 45, k.by(8, 8, 4), 5.2, (PLATES, SHELL, ROOF, PLATES, MACHINE, PLATES, HULL))
        # The vaults.
        for i, (y0, y1, h) in enumerate(((18, 32.6, 40), (33, E, 43))):
            stand(k, 13.4, E, y0, y1, z0, h, PLATES, ROOF)
            with k.at(0, (y0 + y1) / 2):
                k.barrel(13.4, E, y1 - y0, h - .1, h - .1, 6.2, PLATES, (HULL, SHELL)[i], BANDS, k.by(9, 5, 3))
                less(k, 0) if not k.far else None
                if k.near:
                    for j in range(6):
                        x = lerp(14, E - .4, j / 5)
                        o = [(x, (y1 - y0) / 2 * 1.02 * math.cos(PI * q / 8), h + 6.4 * math.sin(PI * q / 8)) for q in range(9)]
                        for a, b in zip(o, o[1:]):
                            k.bar(a, b, .5, .4, TRIM)
                            less(k, 0, 1)
                    k.box(20, 41, -1.3, 1.3, h + 5.8, h + 7.4, MACHINE, TRIM)
        # The low one, across.
        stand(k, -E, -20, -E, 6, z0, 40, PIERS, ROOF)
        for t, m in ((-1, SHELL), (1, PLATES)):
            v = [(-33.8 + t * 14.4, -E - .4, 40), (-33.8 + t * 14.4, 6.4, 40), (-33.8, 6.4, 44.5), (-33.8, -E - .4, 44.5)]
            k.put(v, [((0, 1, 2, 3) if t > 0 else (3, 2, 1, 0), m, 0, None)])
        for y in (-E - .35, 6.35):
            k.put([(-48.2, y, 40), (-19.4, y, 40), (-33.8, y, 44.5)], [((0, 1, 2) if y < 0 else (2, 1, 0), PLATES, 0, None)])
        if k.far:
            f = random.Random(s + 81)
            for i, y in enumerate((-46, -30, -14)):
                quilt(k, (-16, 46, y, y + 12), 34 + 3 * (i % 2), 5, f, (SHELL, HULL, PLATES, STONE, SHELL, HULL))
            gantry(k, 26, -44, 8, z0, 57, r, hues[0])
            stand(k, 3, 13, 18, 26, 45, 62, PLATES, HULL)
            return
        # The ridge of the low one: vents, a lane of huts at its eaves.
        for j in range(k.by(9, 3, 0)):
            y = lerp(-43, 2, j / k.by(8, 2, 1))
            stand(k, -35.4, -32.2, y - 1.6, y + 1.6, 43.4, 46.4, MACHINE, TRIM)
            if k.near:
                k.lathe([(1.2, 46.3), (1.2, 47), (0, 46.8)], 8, [TRIM, MACHINE], (-33.8, y))
                less(k, -1)
        if k.near:
            for j in range(11):
                y = lerp(-46.5, 5.5, j / 10)
                for t in (-1, 1):
                    k.bar((-33.8 + t * 14.5, y, 40.15), (-33.8, y, 44.65), .4, .3, TRIM)
                    less(k, 0, 1)
        # Doors.
        gate(k, (-E, 15), (13, 15), 30.5, 13, 13, z0, r, hues[0])
        gate(k, (-E, 15), (13, 15), 46.6, 12, 11, z0, r, hues[1], .7)
        for i, y in enumerate((18, 33)):
            gate(k, (E, y), (E, y + 14.6), 2.2, 10, 11, z0, r, hues[i], .8)
        gate(k, (-20, -E), (-20, 6), 6, 14, 10.5, z0, r, hues[1], .4)
        gate(k, (-20, -E), (-20, 6), 28, 14, 10.5, z0, r, hues[0], .6)
        gate(k, (13.4, 18), (E, 18), 6, 10, 9.5, z0, r, hues[1], .3)
        gate(k, (-E, -E), (-20, -E), 8, 12, 10, z0, r, hues[0], .5)
        # Those who sleep over their work: a rack on the end of the long hall, its sign.
        o, z = pile(k, rect(2, 13, 16, 30), 44.5, 63, r, (1, 1, 1, 1), .55, hues[0], .7)
        kerb(k, o, z)
        with k.at(7.5, 23):
            town(k, 9, 12, z, r, hues[1])
        with k.wall((13.6, 18), (13.6, 28)):
            blade(k, 5, 47, 67, .2, 3.4, hues[1], .5)
        # The blind sides, on the streets: what has been fastened to them.
        for a, b, hi in (((13, E), (-E, E), 44.5), ((-E, E), (-E, 15), 44.5), ((-E, 6), (-E, -E), 39.5), ((E, E), (13.4, E), 42.5)):
            for j in range(k.by(2, 1, 0)):
                front(k, a, b, lerp(z0, hi, j / 2) + .3, lerp(z0, hi, (j + 1) / 2) - .3, r, .72)
        with k.wall((13, E), (-E, E)):
            if k.near:
                board(k, (14, 33, 2.2), (30, 0, 0), (0, 7.5, 0), SHEET, hues[0], (8, 2), .5)
                for j in range(7):
                    k.box(15 + 4.6 * j, 15.4 + 4.6 * j, 31, 42.5, -SUNK, 1.8, TRIM)
                    less(k, 0)
        # The apron.
        own = random.Random(s * 5 + 3)
        for i, (x, y, nx, ny, high) in enumerate(((-15, -46, 3, 3, (2, 3, 4, 3)), (18, -46, 3, 3, (1, 2, 4, 5)), (-15, -31.5, 2, 3, (1, 2, 3, 0)), (18, -31.5, 3, 3, (3, 4, 2, 1)), (-4.5, -17, 1, 3, (1, 2)), (28, -17, 2, 3, (2, 3, 1, 4)), (28, -3, 2, 2, (1, 2, 1)))):
            boxes(k, x, y, z0, nx, ny, high, own)
        gantry(k, 12, -43, 9, z0, 55, r, hues[0], .35)
        gantry(k, 38, -43, 9, z0, 51, r, hues[1], .7)
        for y in (-43, 9):
            for t in (-.5, .5):
                stand(k, -18, 47.5, y + t - .1, y + t + .1, z0, z0 + .25, TRIM)
        for i, x in enumerate((-10.5, 3.5)):
            # Rails into the hall, wagons on them.
            for t in (-.8, .8):
                stand(k, x + t - .1, x + t + .1, -20 if i else -13, 15, z0, z0 + .22, TRIM)
            for j in range(2):
                y = -7 + 11.6 * j - 4 * i
                stand(k, x - 1.5, x + 1.5, y - 5.4, y + 5.4, z0 + .8, z0 + 1.3, TRIM)
                if (i + j) % 3 != 2:
                    k.box(x - 1.35, x + 1.35, y - 4.8, y + 4.8, z0 + 1.3, z0 + 4.2, r.choice((SHELL, HULL)), r.choice((SHELL, HULL, PLATES)))
                if k.near:
                    for t in (-3.8, 3.8):
                        k.box(x - 1.2, x + 1.2, y + t - .9, y + t + .9, z0 + .1, z0 + .9, MACHINE)
        if k.near:
            for y in (-18.5, -4.5):
                strip(k, (-16, y), (46, y), .4, z0 + .12, SHELL)
            for x, y in ((-17, -20), (14, -19), (45, -20), (-16, 10), (22, 12), (45, 12), (15, -47)):
                lamp(k, x, y, z0, 9, 1.8)
            for x, y in ((8, 11), (20, -2), (-14, 6), (22, 14), (15, -34), (-2, -20)):
                goods(k, x, y, z0, 5, r, 2.4)
            scatter(k, -14, 24, -20, 12, z0, r, 9)
            # On the roofs: mains, coolers.
            with k.at(-20, 38):
                for i in range(3):
                    k.pipe([(-24 + i * 2, 9.2, 40), (-24 + i * 2, 9.8, 47 + i), (30, 9.8 - i, 51.5 + i * .6)], .5, 6, (SHELL, TRIM, HULL)[i])
                    less(k, -1, -2)
        flanks(k, 2, z0 - 1, r, hues, k.by(8, 5, 0), 40, .55)


# ---- The refinery ----

def spiral(k, x, y, q, z0, z1, a, sweep, n):
    """A stair that climbs round a tank."""
    if not k.near:
        return
    for i in range(n):
        b, c = a + sweep * i / n, a + sweep * (i + 1) / n
        k.bar((x + q * math.cos(b), y + q * math.sin(b), lerp(z0, z1, i / n)), (x + q * math.cos(c), y + q * math.sin(c), lerp(z0, z1, (i + 1) / n)), 1.0, .3, TRIM)
        less(k, 0, 1)


def vat(k, x, y, q, z0, h, r, wall=SHELL, head=0, hue=None):
    """A tank as wide as a house. head: 0 its lid floats inside it, 1 a dome, 2 a flat cone with what one needs up there."""
    n, z = k.by(26 if q > 9 else 16 if q > 5 else 9, 12 if q > 9 else 7 if q > 5 else 5, 8 if q > 12 else 6), z0 + h
    if k.far:
        k.lathe([(q, z0), (q, z), (0, z + q * (0, .4, .12)[head] + .1)], n, [wall, (MACHINE, wall, PLATES)[head]], (x, y), flags=(0,))
        return less(k, -1)
    if head == 0:
        k.lathe([(q, z0 - .1), (q, z), (q - .5, z), (q - .5, z - h * .2), (q * .3, z - h * .2 + .2), (0, z - h * .2 + .5)], n, [wall, TRIM, TRIM, PLATES, SHELL], (x, y))
    elif head == 1:
        k.lathe([(q, z0 - .1), (q, z), (q * .86, z + q * .22), (q * .5, z + q * .38), (0, z + q * .44)], n, [wall, wall, wall, PLATES], (x, y))
    else:
        k.lathe([(q, z0 - .1), (q, z), (q * .97, z + .4), (0, z + q * .13)], n, [wall, TRIM, PLATES], (x, y))
    less(k, -1)
    if not k.near:
        return
    for i in range(max(1, round(h / 8))):
        w = z0 + h * (i + .9) / max(1, round(h / 8))
        k.hoop([(q - .1, w - .3), (q + .35, w - .3), (q + .35, w + .15), (q - .1, w + .15)], n, TRIM, (x, y))
    a = r.uniform(0, TAU)
    spiral(k, x, y, q + .7, z0, z, a, min(4.5, 1.6 * h / q), max(6, round(h / 2.2)))
    if hue is not None:
        o = ring(x, y, q + .4, n)
        for i, (u, v) in enumerate(sides(o)):
            if i % 4:
                line(k, u, v, z - 1.6, hue, .05)
    if head:
        with k.at(x, y, 0, a + 1):
            stand(k, -1.1, 1.1, -1.1, 1.1, z + q * .05, z + q * (.5 if head == 1 else .16) + 1, MACHINE, TRIM)
            k.box(1, q + .6, -.4, .4, z + (q * .42 if head == 1 else q * .13) + .5, z + (q * .42 if head == 1 else q * .13) + .7, TRIM)


def ball(k, x, y, q, z0, r, wall=SHELL, hue=None):
    """Gas in a sphere, on a ring of legs."""
    c = z0 + q * 1.35
    m = k.by(9, 5, 2)
    n = k.by(18, 9, 6)
    k.lathe([(q * math.sin(PI * i / m) if 0 < i < m else 0, c - q * math.cos(PI * i / m)) for i in range(m + 1)], n, wall, (x, y), flags=(1,) if not k.far else (0,))
    if k.far:
        return
    for i in range(k.by(9, 4, 0)):
        with k.at(x, y, 0, TAU * i / k.by(9, 4, 1)):
            k.box(q * .93 - .35, q * .93 + .35, -.35, .35, z0 - .1, c + q * .1, TRIM)
            less(k, 0)
            if k.near:
                k.bar((q * .93, 0, z0 + .5), (q * .93 * math.cos(TAU / 9), q * .93 * math.sin(TAU / 9), c - q * .5), .22, .22, TRIM)
                less(k, 0, 1)
    if k.near:
        k.hoop([(q - .1, c - .3), (q + 1.1, c - .3), (q + 1.1, c), (q - .1, c)], n, TRIM, (x, y))
        spiral(k, x, y, q + .7, z0, c, r.uniform(0, 4), 2.6, 9)
        stand(k, x - 1.5, x + 1.5, y - 1.5, y + 1.5, c + q * .96, c + q + 1.0, MACHINE, TRIM)
        k.mast(x, y, c + q + .9, .14, 4)
        if hue is not None:
            for u, v in sides(ring(x, y, q + 1.15, n)):
                line(k, u, v, c - .25, hue, .03)


def still(k, x, y, q, z0, z1, r, wall=SHELL, hue=None):
    """A column: rounds with a rail, a ladder, a lamp at each, the thick pipe that comes down from its head."""
    n = k.by(12, 7, 5)
    k.lathe([(q * 1.25, z0 - .1), (q * 1.25, z0 + 3), (q, z0 + 5), (q, z1 - q), (q * .55, z1 - q * .2), (0, z1)] if not k.far else [(q * 1.1, z0), (q, z1 - q), (0, z1)], n, [PLATES, TRIM, wall, wall] if not k.far else [wall], (x, y))
    less(k, -1)
    if not k.near:
        return
    z, a = z0 + 9, r.uniform(0, TAU)
    while z < z1 - 3:
        k.hoop([(q - .1, z), (q + 1.3, z), (q + 1.3, z + .25), (q - .1, z + .25)], 8, TRIM, (x, y), (a, a + 4.4))
        less(k, -1, -2)
        with k.at(x, y, 0, a + 1):
            stand(k, q + 1.0, q + 1.3, -.15, .15, z + .25, z + 1.4, LAMP)
        z, a = z + r.uniform(6.5, 9), a + 1.9
    with k.at(x, y, 0, a):
        k.pipe([(0, 0, z1 - .3), (0, 0, z1 + 1.4), (q + 1.6, 0, z1 + 1.4), (q + 1.6, 0, z0 + 2)], max(.35, q * .28), 6, TRIM)
        less(k, -1, -2)
        k.box(-q - .5, -q + .1, -.4, .4, z0, z1 - q, TRIM)
        less(k, 0)
    if hue is not None:
        tube(k, (x, y - q - .3, z0 + 6), (x, y - q - .3, z1 - q - 1), .12, hue)


def mains(k, a, b, z, n, r, step=8.0, legs=None, low=0.0):
    """A rack of pipes from a to b: frames, two floors of pipes on them, some of one matter, some of another."""
    l = math.dist(a, b)
    w = .9 * n
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if k.far:
            k.box(0, l, -w / 2, w / 2, z - 1, z + 1, MACHINE, SHELL)
            return
        m = max(1, round(l / step))
        for i in range(m + 1):
            x = lerp(.5, l - .5, i / m)
            if k.near or i % 2 == 0:
                for t in (-1, 1):
                    k.box(x - .2, x + .2, t * w / 2 - .2, t * w / 2 + .2, low, z + 2.6, TRIM)
                    less(k, 0)
                for h in (z - .7, z + 1.9):
                    k.box(x - .25, x + .25, -w / 2 - .3, w / 2 + .3, h - .25, h, TRIM)
        for j in range(n if k.near else 2):
            for h in (0, 2.6) if k.near else (0,):
                if r.random() < .84:
                    t = r.uniform(.22, .42) if k.near else w * .2
                    y = lerp(-w / 2 + .5, w / 2 - .5, j / max(1, (n if k.near else 2) - 1))
                    k.pipe([(0, y, z - .68 + t + h), (l, y, z - .68 + t + h)], t, k.by(6, 4, 3), r.choice((SHELL, HULL, TRIM, SHELL, PLATES)))


def bund(k, o, z, h=2.0):
    """The wall round a tank, to hold what it holds."""
    kerb(k, o, z, h, .5, STONE)
    if k.near:
        sheet(k, shift(o, [-.1] * len(o)), z + .1, UNDER)


def cuves(k, p, s):
    """What the town burns: tanks as wide as squares, balls of gas on their legs, stills in a cluster, the pipes from
    each to all of them; a flame that never goes out."""
    r = random.Random(s * 71 + 52)
    hues, tall, z0 = HUES[(s + 4) % 5], 80, 21
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, k.by(DECK, DECK, ROOF))
    with laid(k):
        # The great ones.
        for x, y, q, h, wall, head in ((-28, -27, 19.5, 21, SHELL, 0), (31, 29, 16.5, 25, PLATES, 2), (-35.5, 14.5, 11.5, 30, HULL, 1), (34, -36, 11.5, 18, SHELL, 2), (-37, 39, 8.8, 20, PLATES, 1)):
            vat(k, x, y, q, z0, h, r, wall, head, hues[x > 0])
        for i, (x, y, q) in enumerate(((3.5, -36, 10), (-15.5, 37.5, 9.4), (41.5, -12.5, 6.8))[:k.by(3, 3, 2)]):
            ball(k, x, y, q, z0, r, (HULL, SHELL, PLATES)[i], hues[i % 2])
        # The stills, in the middle.
        for i, (x, y, q, z1) in enumerate(((0, 2, 2.6, 72), (7, -3, 1.9, 60), (-7, -1, 2.1, 55), (5, 9, 3.2, 50), (-5, 12, 1.6, 64), (14, 3, 1.5, 49), (20, -8, 2.2, 57))):
            if not k.far or i in (0, 3):
                still(k, x, y, q * k.by(1, 1, 1.35), z0, z1, r, (SHELL, HULL, PLATES)[i % 3], hues[i % 2] if i in (0, 4, 6) else None)
        if k.far:
            f = random.Random(s + 91)
            sheet(k, ring(-28, -27, 13, 6), z0 + 21.6, HULL)
            k.box(12, 15, -47, 46, 35, 41, MACHINE, SHELL)
            k.loft([(ring(8, 41, 1.8, 3), z0), (ring(8, 41, 1.8, 3), 77)], SHELL, LAMP)
            less(k, -2)
            quilt(k, (-20, 12, -12, 12), z0 + 3, 1, f)
            return
        for o in (rect(-47.6, -8, -47.4, -6.6), rect(20.5, 47.6, -47.6, -23.4), rect(13, 47.6, 11.6, 47.6)):
            bund(k, o, z0)
        # Small ones in a row, and those that lie on their side.
        for i in range(6):
            vat(k, -21.5 + 5.1 * (i % 3), 18 + 5.2 * (i // 3), 2.2, z0, 9 + 3 * ((i * 5) % 3), r, (SHELL, HULL, PLATES, SHELL)[i % 4], 1)
        for i in range(k.by(5, 3, 0)):
            x = 23 + 5 * i
            for z in (z0 + 3, z0 + 8) if k.near else (z0 + 3,):
                k.pipe([(x, 1, z), (x, 2, z), (x, 9, z), (x, 10, z)], 1.9, k.by(10, 5, 3), (HULL, SHELL, PLATES)[(i + int(z)) % 3])
            if k.near:
                for y in (3, 8):
                    k.box(x - 2.2, x + 2.2, y - .3, y + .3, z0, z0 + 9, TRIM)
                    less(k, 0)
        # The racks of pipes: a cross with one arm bent, over it all.
        mains(k, (-47, 1), (47.5, 1), 33, 6, r, 9, low=z0)
        mains(k, (13.5, -47.5), (13.5, 46), 38, 5, r, 9, low=z0)
        mains(k, (-23, 2), (-23, 47), 29, 4, r, 8, low=z0)
        mains(k, (17, -20), (47, -20), 30, 4, r, 8, low=z0)
        for i in range(k.by(5, 3, 0)):
            # Over the edge and down.
            y = -3 + 1.8 * i
            k.pipe([(44, y, 33), (50.5, y, 33), (50.5, y, -24)], .7, k.by(7, 4, 3), (SHELL, HULL, TRIM, PLATES, SHELL)[i])
            less(k, -1, -2)
            k.pipe([(11 + 1.3 * i, -44, 38), (11 + 1.3 * i, -50.6, 38), (11 + 1.3 * i, -50.6, -24)], .5, k.by(6, 4, 3), (HULL, TRIM, SHELL)[i % 3])
            less(k, -1, -2)
        # The flame.
        x, y = 8, 41
        if k.near:
            for i in range(9):
                a, b, w0, w1 = z0 + 5.4 * i, z0 + 5.4 * (i + 1), 2.2 - .19 * i, 2.2 - .19 * (i + 1)
                for t in range(4):
                    with k.at(x, y, 0, t * PI / 2):
                        k.bar((-w0, -w0, a), (-w1, -w1, b), .3, .3, TRIM)
                        less(k, 0, 1)
                        k.bar((-w0, -w0, a), (w1, -w1, b), .16, .16, TRIM)
                        less(k, 0, 1)
        k.pipe([(x, y, z0), (x, y, 72)], .8, k.by(7, 4, 3), SHELL)
        k.lathe([(.7, 71.8), (1.5, 72.6), (1.5, 73.2), (1.1, 73.2), (0, 72.8)], k.by(8, 5, 4), TRIM, (x, y), flags=(0,))
        k.lathe([(.9, 73), (1.25, 75), (.6, 77.4), (0, 79.4)], k.by(7, 5, 4), LAMP, (x + .3, y))
        # Who minds it: a house of three storeys between the tanks, huts in the lee of the bunds.
        o, z = pile(k, rect(-10, 7, 26, 35), z0 - .1, 38, r, (1, 1, 1, 1), .5, hues[0], .8)
        kerb(k, o, z)
        with k.at(-1.5, 30.5):
            coolers(k, 15, 7, z, r, hues[0])
        for x, y, w, d, kind in ((-2, -18, 13, 9, plant), (22, -14, 11, 6, town), (-44, -1.5, 7, 5, town), (43, 5, 8, 10, town), (-27, 44, 6, 6, plant), (-1, 44, 11, 6, market)):
            with k.at(x, y):
                stand(k, -w / 2, w / 2, -d / 2, d / 2, z0, z0 + 4.2, r.choice((PLATES, STONE)), ROOF)
                kind(k, w - .8, d - .8, z0 + 4.2, r, hues[1])
        for x, y in ((-7, -7), (17, -44), (16, 14), (-26, 4), (46, -25), (-46, 27), (-9, 21)):
            lamp(k, x, y, z0, 10, 1.6)
            goods(k, x, y, z0, 3, r, 1.8)
        scatter(k, -20, 12, -8, 16, z0, r, 6)
        flanks(k, 1, z0 - 1, r, hues, k.by(6, 4, 0), 34, .3)


# ---- The oldest streets ----

def within(o, x, y):
    """Whether a point is in an outline."""
    odd = False
    for (ax, ay), (bx, by) in sides(o):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd


def gable(k, w, d, z, rise, a, b, over=.45):
    """Two slopes of old sheet, unlike in colour, their ridge along x."""
    x, y = w / 2 + over, d / 2 + over
    v = [(-x, -y, z), (x, -y, z), (x, 0, z + rise), (-x, 0, z + rise), (x, y, z), (-x, y, z), (-w / 2, -d / 2, z - .1), (w / 2, -d / 2, z - .1), (w / 2, d / 2, z - .1), (-w / 2, d / 2, z - .1)]
    f = [((0, 1, 2, 3), a, 0, None), ((3, 2, 4, 5), b, 0, None), ((1, 4, 2), PLATES, 0, None), ((5, 0, 3), PLATES, 0, None)]
    if k.near:
        f.append(((5, 4, 1, 0), TRIM, 0, None))
    k.put(v, f)


OLD = (STONE, PLATES, STONE, PIERS, PLATES, SHELL)
TILES = (ROOF, PLATES, SHELL, ROOF, STONE, HULL, MACHINE, PLATES)


def house(k, w, d, z, low, storeys, r, hue):
    """One of the old ones, its front to -y: a room or two over one another, none quite over the one below, a roof mended
    with whatever there was."""
    h = 3.3 * storeys + r.uniform(-.2, .5)
    m, e = r.choice(OLD), r.uniform(-.25, .25)
    if not k.near:
        stand(k, -w / 2, w / 2, -d / 2, d / 2, z - low, z + h, m, r.choice(TILES))
        if storeys < 3 and r.random() < .7:
            gable(k, w, d, z + h, r.uniform(1.1, 1.9), r.choice(TILES), r.choice(TILES))
        return
    first = 3.3 if storeys > 1 else h
    stand(k, -w / 2, w / 2, -d / 2, d / 2, z - low, z + first, m, ROOF)
    if storeys > 1:
        # What was built on it since, out over the lane.
        a, b, c, g = -w / 2 + r.uniform(-.3, .9), w / 2 + r.uniform(-.9, .3), -d / 2 - r.uniform(.3, .9), d / 2 - r.uniform(-.1, .8)
        k.box(a, b, c, g, z + first, z + h, r.choice([q for q in OLD if q != m]), ROOF)
        for x in (a + .5, b - .5):
            k.bar((x, -d / 2, z + first - 1.1), (x, c + .15, z + first + .05), .18, .18, TRIM)
            less(k, 0, 1)
        w, d, y0 = b - a, g - c, (c + g) / 2
        x0 = (a + b) / 2
    else:
        x0 = y0 = 0
    # Its door, alight; a window, an awning or a balcony.
    dw = w * .5
    u = r.uniform(-.3, .3) * dw
    front_ = -d / 2 + y0 if storeys == 1 else None
    if front_ is not None:
        pane(k, (u - .6, front_ - .07, z + .05), (1.3, 0, 0), (0, 0, 2.2), STALL, r.randrange(17), (1.3, 2.4))
    if r.random() < .8:
        with k.at(x0, y0), k.wall((-w / 2, -d / 2), (w / 2, -d / 2)):
            t = z + h - 2.6
            if r.random() < .5:
                awning(k, .4, w * r.uniform(.5, .95), t + 1.9, 0, r.uniform(.9, 1.5), .5, r.choice((SHELL, HULL, PLATES)))
            else:
                k.box(w * .1, w * r.uniform(.5, .9), t - .7, t + .3, -SUNK, r.uniform(.6, 1.1), r.choice(PAINTS), TRIM)
                less(k, 0)
            panel(k, w * .62, w * .62 + 1.1, t + .4, t + 1.6, .1, LAMP if r.random() < .5 else BANDS)
    with k.at(x0, y0):
        e = r.random()
        z1 = z + h
        if e < .55:
            rise = r.uniform(1.2, 2.2)
            a, b = r.choice(TILES), r.choice(TILES)
            gable(k, w, d, z1, rise, a, b)
            for t in (-1, 1):
                # A patch.
                if r.random() < .65:
                    u, v, l, g = r.uniform(-.4, .1) * w, r.uniform(.12, .4), r.uniform(.2, .45) * w, r.uniform(.3, .5)
                    q = [(u, v), (u + l, v), (u + l, v + g), (u, v + g)]
                    q = [(x, t * y * d / 2, z1 + rise * (1 - y * d / 2 / (d / 2 + .45)) + .12) for x, y in q]
                    k.put(q if t > 0 else q[::-1], [((0, 1, 2, 3), r.choice(TILES), 0, None)])
            if r.random() < .5:
                x = r.uniform(-.35, .35) * w
                stand(k, x - .3, x + .3, .3, .9, z1 + .2, z1 + rise + 1.0, r.choice((MACHINE, STONE)), TRIM)
        elif e < .75:
            lid(k, -w / 2 - .4, w / 2 + .4, -d / 2 - .5, d / 2 + .3, z1 + .05, r.uniform(.6, 1.5), r.choice(TILES))
            lid(k, -w * .3, w * .15, -d * .35, d * .2, z1 + r.uniform(.5, .8), r.uniform(.4, .9), r.choice(TILES))
        else:
            # A terrace: its parapet, water, a line of washing, a cabin.
            for a, b, c, g in ((-w / 2, w / 2, -d / 2, -d / 2 + .22), (-w / 2, w / 2, d / 2 - .22, d / 2), (w / 2 - .22, w / 2, -d / 2 + .22, d / 2 - .22)):
                stand(k, a, b, c, g, z1, z1 + .9, PLATES, TRIM)
            if r.random() < .5:
                tank(k, -w * .25, d * .2, z1 - .6, min(w, d) * .17, 1.7)
            else:
                stand(k, -w * .4, -w * .02, -d * .05, d * .38, z1, z1 + 2.6, r.choice(OLD), r.choice(TILES))
            for x in (w * .05, w * .42):
                stand(k, x - .05, x + .05, -d * .3, -d * .3 + .1, z1, z1 + 2.2, TRIM)
                less(k, 0)
            for i in range(3):
                x = w * (.08 + .115 * i)
                k.box(x, x + w * .09, -d * .3 + .03, -d * .3 + .08, z1 + r.uniform(.7, 1.2), z1 + 2.1, r.choice((SHELL, HULL, STONE)))


def apart(a, b, gap=0.0):
    """Whether two boxes on a plan keep clear of one another: (x, y, half width, half depth, turn)."""
    for t in (a[4], a[4] + PI / 2, b[4], b[4] + PI / 2):
        c, s = math.cos(t), math.sin(t)
        reach = sum(q[2] * abs(math.cos(q[4] - t)) + q[3] * abs(math.sin(q[4] - t)) for q in (a, b))
        if abs((b[0] - a[0]) * c + (b[1] - a[1]) * s) > reach + gap:
            return True
    return False


def vieux1(k, p, s):
    """Where it began: three knolls of small houses, each on the shoulders of the one below, set as the ground let them;
    between them lanes no wider than two people, stairs, courts a few steps across, an old lamp, a tree that was spared."""
    r = random.Random(s * 73 + 53)
    hues, tall, z0 = HUES[s % 5], 75, 25
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, k.by(DECK, DECK, ROOF))
    knolls = ((-19, 15, 19, 15.5, 1.0), (21, -14, 13.5, 13, .8), (13, 32, 9.5, 11, 1.2), (-27, -30, 7, 11, 1.0))

    def high(x, y):
        return z0 + sum(h * math.exp(-((x - a) ** 2 + ((y - b) * f) ** 2) / (2 * q * q)) for a, b, h, q, f in knolls) + .9 * math.sin(x * .21 + 1) * math.sin(y * .17)
    lanes = [[(-48, -9), (-30, -13), (-15, -8), (-3, -13), (4, 1), (0, 14), (5, 23), (-3, 34), (0, 48)], [(48, 9), (34, 13), (22, 9), (4, 1)], [(-3, -13), (3, -28), (-6, -38), (-4, -48)], [(-15, -8), (-33, 0), (-38, 14), (-31, 28), (-20, 34), (-3, 34)],
             [(3, -28), (20, -33), (36, -29), (40, -14), (34, 13)]]

    def off(x, y):
        """How far from the nearest lane."""
        best = 99
        for lane in lanes:
            for (ax, ay), (bx, by) in zip(lane, lane[1:]):
                t = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
                best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
        return best
    own, homes = random.Random(s * 9 + 2), []
    for some, w0, w1, d0, d1 in ((900, 7, 9.5, 5.5, 7.5), (2200, 5, 7.5, 4.4, 6), (4200, 3.4, 5.2, 3.2, 4.4)):
        for _ in range(some):
            x, y, w, d = own.uniform(-46, 46), own.uniform(-46, 46), own.uniform(w0, w1), own.uniform(d0, d1)
            e = .5
            dx, dy = high(x + e, y) - high(x - e, y), high(x, y + e) - high(x, y - e)
            # (Its front looks down the slope, more or less.)
            a = math.atan2(-dy, -dx) + PI / 2 + own.uniform(-.38, .38) if math.hypot(dx, dy) > .12 else round(own.random() * 4) * PI / 2 + own.uniform(-.3, .3)
            q = (x, y, w / 2, d / 2, a)
            reach = max(abs(math.cos(a)) * w / 2 + abs(math.sin(a)) * d / 2 + abs(x), abs(math.sin(a)) * w / 2 + abs(math.cos(a)) * d / 2 + abs(y))
            if reach > 47.6 or off(x, y) < 1.0 + d / 2 or math.hypot(x + 7, y - 21) < 5 or math.hypot(x - 27, y + 1) < 4.6:
                continue
            if all(math.hypot(x - h[0], y - h[1]) > 12 or apart(q, h, -.25) for h in homes):
                homes.append(q)
    ups = [own.choice((1, 2, 2, 2, 3, 3) if q[2] > 2.6 else (1, 1, 2, 2, 3)) if high(*q[:2]) < z0 + 12 else own.choice((1, 2, 2)) for q in homes]
    with laid(k):
        if k.far:
            f, got = random.Random(s + 101), []
            for q in homes:
                if len(got) < 18 and all(math.hypot(q[0] - x, q[1] - y) > 14 for x, y in got):
                    got.append(q[:2])
                    x, y = q[0] * .93, q[1] * .93
                    g = f.uniform(6.2, 8.6)
                    k.loft([(turned(square(x, y, 2 * g, 1.6 * g), q[4] % (PI / 2), (x, y)), z) for z in (z0, max(high(*h[:2]) + 3.3 * u + 1.2 for h, u in zip(homes, ups) if math.dist(h[:2], q[:2]) < 13))], f.choice((STONE, PLATES, PIERS)), f.choice(TILES), TRIM)
                    less(k, -2)
            return
        # The ground itself, wet, uneven.
        n = k.by(15, 8, 0)
        at = [[(x, y, high(x, y)) for x in (lerp(-47.8, 47.8, i / n) for i in range(n + 1))] for y in (lerp(-47.8, 47.8, j / n) for j in range(n + 1))]
        k.put([q for l in at for q in l], [c for j in range(n) for i in range(n) for a in [j * (n + 1) + i] for c in (((a, a + 1, a + n + 2), DECK, 0, None), ((a, a + n + 2, a + n + 1), DECK, 0, None))])
        for i, (x, y, w, d, a) in enumerate(homes):
            z = high(x, y)
            with k.at(x, y, 0, a):
                house(k, 2 * w, 2 * d, z + .3, 4.5, ups[i], r, hues[i % 2])
        # Stairs in the lanes, strings of lamps over them.
        if k.near:
            for lane in lanes:
                for a, b in zip(lane, lane[1:]):
                    m = max(2, round(math.dist(a, b) / 5))
                    for i in range(m):
                        u, v = [(lerp(a[0], b[0], e), lerp(a[1], b[1], e)) for e in (i / m, (i + 1) / m)]
                        zu, zv = high(*u), high(*v)
                        if abs(zu - zv) > .9 and max(map(abs, (*u, *v))) < 47:
                            flight(k, u, v, 1.9, zu + .1, zv + .1, 4, STONE)
                    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    if max(map(abs, c)) < 44:
                        l = math.dist(a, b)
                        g = ((b[1] - a[1]) / l * 4, (a[0] - b[0]) / l * 4)
                        lanterns(k, (c[0] - g[0], c[1] - g[1], high(*c) + 7), (c[0] + g[0], c[1] + g[1], high(*c) + 7.6), .8, 5, .22)
        # An old court with its tree; another with a lamp as high as the roofs.
        x, y = -7, 21
        tree(k, x, y, high(x, y) - .3, 3.4, r, 0)
        x, y = 27, -1
        k.lathe([(.9, high(x, y) - 1), (.7, high(x, y) + 11), (1.2, high(x, y) + 11.4), (0, high(x, y) + 11.4)], k.by(7, 5, 4), [PLATES, TRIM], (x, y), flags=(0,))
        stand(k, x - .8, x + .8, y - .8, y + .8, high(x, y) + 11.4, high(x, y) + 13.2, LAMP)
        k.lathe([(1.5, high(x, y) + 13.2), (0, high(x, y) + 15)], k.by(6, 5, 4), SHELL, (x, y), flags=(0,))
        if k.near:
            for x, y in ((-10, 17), (25, 3), (29, -4), (-3, 21)):
                goods(k, x, y, high(x, y), 2, r, 1.2)
                someone(k, x, y, high(x, y), r.uniform(0, TAU), r)
            for i in range(9):
                # Lines from roof to roof.
                a, b = r.sample(homes, 2)
                if math.dist(a[:2], b[:2]) < 40:
                    cable(k, (*a[:2], high(*a[:2]) + 10), (*b[:2], high(*b[:2]) + 10), 1.5, .05, 5)
        flanks(k, 2, z0 - 1, r, hues, k.by(6, 4, 0), 30, .45)


def area(o):
    return sum(ax * by - bx * ay for (ax, ay), (bx, by) in sides(o)) / 2


def tidy(o, d=2.2):
    """An outline without its shortest sides."""
    o = list(o)
    while len(o) > 4:
        i = min(range(len(o)), key=lambda i: math.dist(o[i], o[(i + 1) % len(o)]))
        a, b = o[i], o[(i + 1) % len(o)]
        if math.dist(a, b) > d:
            break
        o[i] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        o.pop((i + 1) % len(o))
    return o


def parted(o, big, r):
    """An outline cut by crooked lanes into plots no larger than `big`."""
    if area(o) < big * r.uniform(.75, 1.3):
        return [o]
    a, b = max(sides(o), key=lambda q: math.dist(*q))
    t = r.uniform(.38, .62)
    w = math.atan2(b[1] - a[1], b[0] - a[0]) + r.uniform(-.28, .28)
    n = (math.cos(w), math.sin(w))
    d = n[0] * lerp(a[0], b[0], t) + n[1] * lerp(a[1], b[1], t)
    return parted(clip(o, *n, d), big, r) + parted(clip(o, -n[0], -n[1], -d), big, r)


def awnings(k, o, z, r, wide=4.2, way=None, out=.0, posts=0.0):
    """Sheets side by side over a plot, each with its own fall and its own paint."""
    if way is None:
        a, b = max(sides(o), key=lambda q: math.dist(*q))
        way = math.atan2(b[1] - a[1], b[0] - a[0])
    n = (math.cos(way), math.sin(way))
    if out:
        o = shift(o, [out] * len(o))
    q = [n[0] * x + n[1] * y for x, y in o]
    lo, hi = min(q), max(q)
    m = max(1, round((hi - lo) / wide))
    last = None
    for i in range(m):
        a, b = lerp(lo, hi, i / m), lerp(lo, hi, (i + 1) / m)
        c = clip(clip(o, *n, a + .12), -n[0], -n[1], -b + .12)
        if len(c) < 3 or area(c) < 1.5:
            continue
        h, f = z + r.uniform(-.7, .9), r.choice((-1, 1)) * r.uniform(.12, .32)
        up = [h + f * (n[0] * x + n[1] * y - (a + b) / 2) for x, y in c]
        last = r.choice([t for t in (SHELL, HULL, PLATES, SHELL, ROOF, STONE, HULL, MACHINE) if t != last])
        j = len(c)
        k.put([(*u, g - .14) for u, g in zip(c, up)] + [(*u, g) for u, g in zip(c, up)], [(tuple(range(j, 2 * j)), last, 0, None), (tuple(reversed(range(j))), TRIM, 0, None)] + ([((e, (e + 1) % j, j + (e + 1) % j, j + e), last, 0, None) for e in range(j)] if k.near else []))
        if posts and k.near:
            for (x, y), g in list(zip(about(c, (sum(u for u, _ in c) / j, sum(v for _, v in c) / j), .9), up))[::2]:
                stand(k, x - .08, x + .08, y - .08, y + .08, posts, g - .1, TRIM)
                less(k, 0, -4)


def vieux2(k, p, s):
    """The old market: plots parted by crooked lanes, over all of them sheets and little roofs in every paint there ever
    was; under these the stalls, alight; a small square, and the hall the whole of it grew round."""
    r = random.Random(s * 79 + 54)
    hues, tall, z0 = HUES[(s + 3) % 5], 65, 33
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, k.by(DECK, DECK, ROOF))
    x0, x1, y0, y1 = -13, 14, -15, 9
    plots = [q for o in (rect(-47.6, x1, y1, 47.6), rect(x1, 47.6, y0, 47.6), rect(x0, 47.6, -47.6, y0), rect(-47.6, x0, -47.6, y1)) for q in parted(o, k.by(178, 178, 600), r)]
    with laid(k):
        for i, o in enumerate(plots):
            o = tidy(o)
            if area(o) < 30:
                continue
            own = random.Random(s * 100 + i)
            o = shift(o, [-1.15] * len(o))
            c = (sum(x for x, _ in o) / len(o), sum(y for _, y in o) / len(o))
            if k.far:
                z = z0 + (own.uniform(12, 14) if i % 4 == 1 else own.uniform(3.5, 9))
                k.loft([(o, z0), (o, z)], (STONE, PLATES)[i % 2], own.choice((SHELL, PLATES, HULL, ROOF, MACHINE)), TRIM)
                less(k, -2)
                quilt(k, (c[0] - 7, c[0] + 7, c[1] - 6, c[1] + 6), z, 2, own, (SHELL, HULL, PLATES, STONE, SHELL, HULL, ROOF))
                continue
            what = (i * 7 + 3) % 11
            if what < 5:
                # A house of one or two floors, shops all round it, their awnings over the lane.
                h = own.choice((3.4, 3.8, 4.4, 6.4))
                core = shift(o, [-1.5] * len(o))
                k.loft([(core, z0), (core, z0 + h)], own.choice(OLD), ROOF, TRIM)
                less(k, -2)
                if h > 5 and k.near:
                    for a, b in sides(core):
                        front(k, a, b, z0 + 4.2, z0 + h, own, .7)
                for a, b in sides(core):
                    shops(k, a, b, z0, own, hues, 2.5)
                awnings(k, core, z0 + h + 1.0, own, 4.6, None, .9)
                if k.near and own.random() < .5:
                    stand(k, c[0] - 1.6, c[0] + 1.4, c[1] - 1.4, c[1] + 1.6, z0 + h, z0 + h + 3.6, own.choice(OLD), own.choice(TILES))
            elif what < 10:
                # Tables and trestles under sheets on poles.
                awnings(k, o, z0 + own.uniform(4.2, 5.8), own, 3.7, None, .75, z0)
                a, b = max(sides(o), key=lambda q: math.dist(*q))
                l = math.dist(a, b)
                with k.at(*c, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                    for y in (-2.6, 1.6) if k.near else (0,):
                        for j in range(max(1, int(l * .7 / 3))):
                            x = -l * .36 + 3.1 * j
                            stand(k, x, x + 2.7, y - .55, y + .55, z0, z0 + .95, own.choice(PAINTS), own.choice(PAINTS))
                            if k.near:
                                pane(k, (x + .1, y - .62, z0 + 1.7), (2.5, 0, 0), (0, 0, 1.3), STALL, own.randrange(17), (2.5, 1.6))
                                pane(k, (x + 2.6, y - .60, z0 + 1.7), (-2.5, 0, 0), (0, 0, 1.3), STALL, own.randrange(17), (2.5, 1.6))
                    if k.near:
                        lanterns(k, (-l * .45, -.6, z0 + 3.6), (l * .45, -.4, z0 + 3.6), .4, 6, .2)
            else:
                # An old house, taller than the rest.
                q, z = pile(k, shift(o, [-.6] * len(o)), z0, z0 + own.choice((8, 9, 11)), own, [1] * len(o), .6, hues[i % 2], .5, (1, 2))
                kerb(k, q, z)
                with k.at(*c):
                    lid(k, -3.4, 3.4, -3, 3, z + .6, 1.6, own.choice(TILES))
                for a, b in sides(o):
                    shops(k, a, b, z0, own, hues, 2.7)
        # The hall: two roofs one over the other, a lantern along the ridge.
        X, Y, a, b = 1.5, -4.5, 9.6, 6.6
        hip = lambda z, a, b, g, h, m: (k.loft([(square(X, Y, 2 * a, 2 * b), z), (square(X, Y, 2 * g, 2 * h), z + (a - g) * .62)], m, m, TRIM), less(k, -1) if k.near else None)
        stand(k, X - a + 2, X + a - 2, Y - b + 2, Y + b - 2, z0, z0 + 6, STONE, ROOF)
        hip(z0 + 5.4, a + .8, b + .8, a - 3.2, b - 3.2, SHELL)
        stand(k, X - a + 3.4, X + a - 3.4, Y - b + 3.4, Y + b - 3.4, z0 + 7, z0 + 10.4, BANDS, ROOF)
        hip(z0 + 10.2, a - 2.4, b - 2.4, a - 5.4, .3, SHELL)
        if k.far:
            return
        for i in range(k.by(9, 0, 0)):
            x = lerp(X - a + .2, X + a - .2, i / 8)
            for y in (Y - b + .2, Y + b - .2):
                stand(k, x - .22, x + .22, y - .22, y + .22, z0, z0 + 5.6, TRIM)
                less(k, 0)
        for y, t in ((Y - b + 1.9, 1), (Y + b - 1.9, -1)):
            for i in range(5 if k.near else 0):
                x = X + t * (-6.6 + 2.8 * i)
                pane(k, (x, y - .0, z0 + .1), (t * 2.4, 0, 0), (0, 0, 3), STALL, 3 * i + (t > 0), (2.4, 3.2))
        stand(k, X - 1.2, X + 1.2, Y - 1.2, Y + 1.2, z0 + 13.0, z0 + 16.4, LAMP, SHELL)
        k.lathe([(2.3, z0 + 16.3), (0, z0 + 19)], k.by(6, 5, 4), HULL, (X, Y), flags=(0,))
        k.mast(X, Y, z0 + 18.6, .12, 5)
        # From one side of a lane to the other, wherever there was a nail.
        for i in range(k.by(16, 6, 0)):
            x, y = r.uniform(-42, 42), r.uniform(-42, 42)
            if max(abs(x - X), abs(y - Y)) > 16:
                with k.at(x, y, 0, r.uniform(0, PI)):
                    w, d = r.uniform(2.4, 4.4), r.uniform(1.6, 2.6)
                    lid(k, -w, w, -d, d, z0 + r.uniform(6.2, 8.6), r.uniform(.3, 1.2), r.choice((SHELL, HULL, PLATES, STONE)))
        # The square round it: a pump, tables, strings of lanterns from the hall to the houses.
        if k.near:
            for i in range(10):
                g = TAU * i / 10 + .2
                lanterns(k, (X + a * .9 * math.cos(g), Y + b * .9 * math.sin(g), z0 + 6.4), (X + 18 * math.cos(g), Y + 16.5 * math.sin(g), z0 + 6.8), .9, 6, .2)
            for i in range(12):
                g = TAU * i / 12
                x, y = X + 11.8 * math.cos(g), Y + 9.8 * math.sin(g)
                stand(k, x - .8, x + .8, y - .5, y + .5, z0, z0 + .8, r.choice(PAINTS), PLATES)
            scatter(k, -11, 12, 3, 7.5, z0, r, 5)
            scatter(k, -11, 12, -14.5, -12, z0, r, 5)
        flanks(k, 2, z0 - 1, r, hues, k.by(7, 5, 0), 38, .55)


# ---- The garden ----

def rounded(o, times=1):
    """An outline with its corners worn off."""
    for _ in range(times):
        o = [q for a, b in sides(o) for q in ((lerp(a[0], b[0], .25), lerp(a[1], b[1], .25)), (lerp(a[0], b[0], .75), lerp(a[1], b[1], .75)))]
    return o


def pavilion(k, x, y, z, q, r, hue):
    """A roof on posts over the water, open on all sides, its lamp."""
    n = 6
    if k.far:
        k.lathe([(q, z + 1), (q * 1.2, z + 4), (0, z + 8)], 6, SHELL, (x, y), flags=(0,))
        return less(k, -1)
    k.lathe([(q * 1.05, z - .6), (q * 1.05, z + .5), (0, z + .5)], n, [PLATES, DECK], (x, y), flags=(0,))
    less(k, -1)
    for a, b in sides(ring(x, y, q * .86, n)):
        stand(k, a[0] - .16, a[0] + .16, a[1] - .16, a[1] + .16, z + .5, z + 4.2, TRIM)
        less(k, 0)
        tube(k, (*a, z + 4.0), (*b, z + 4.0), .07, hue)
        k.box(min(a[0], b[0]), max(a[0], b[0]) + .1, min(a[1], b[1]), max(a[1], b[1]) + .1, z + .5, z + .52, TRIM)
        less(k, 0)
    for z1, e, f, h in ((4.1, 1.22, .55, 1.5), (6.2, .74, .06, 2.0)):
        k.loft([(ring(x, y, q * e * .97, n), z + z1), (ring(x, y, q * e, n), z + z1 + .25), (ring(x, y, q * f, n), z + z1 + .25 + h)], [TRIM, SHELL], SHELL, TRIM)
    k.lathe([(q * .5, z + 5.6), (q * .5, z + 6.3)], n, LAMP, (x, y), flags=(0,))
    less(k, -1, -2)
    stand(k, x - .8, x + .8, y - .8, y + .8, z + .5, z + 1.3, HULL, PLATES)


def grounds(k, p, s):
    """The one garden: earth carried up by the basket, grass, a pond with a bridge and a roof on its bank, a mound under
    old trees, hedges that hang over the edge; lines of light along its paths, and people who have come to look at green."""
    r = random.Random(s * 83 + 55)
    hues, tall, z0 = HUES[(s + 1) % 5], 95, 62
    k.grows = LEAF
    foot(k, rect(-48, 48, -48, 48), z0, tall, PIERS, DECK)
    beds = [([(-46.6, 9), (-30, 5), (-17, 11), (-11, 25), (-14, 46.6), (-46.6, 46.6)], 7.5), ([(-8.5, 46.6), (-6, 27), (3, 17.5), (20, 16), (33, 20), (46.6, 17), (46.6, 46.6)], 2.4),
            ([(46.6, 13), (34, 15.5), (30, 5), (33, -9), (28, -20), (30, -27), (46.6, -24)], 1.6), ([(46.6, -28), (27, -31), (13, -26.5), (0, -30), (-9, -46.6), (46.6, -46.6)], 3.0),
            ([(-13, -46.6), (-5, -29), (-12, -18), (-15, -3), (-25, 0), (-46.6, 4), (-46.6, -46.6)], 2.0)]
    pond = rounded([(-8, 9), (-11, -4), (-7, -17), (6, -23), (19, -20), (26, -9), (24, 6), (14, 11), (3, 11)], k.by(1, 1, 0))

    def high(x, y):
        """How high the grass is there."""
        for o, rise in beds:
            c = (sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o))
            if within(o, x, y):
                a = math.atan2(y - c[1], x - c[0])
                d, t = math.hypot(x - c[0], y - c[1]), 4.0
                while t < 90 and within(o, c[0] + t * math.cos(a), c[1] + t * math.sin(a)):
                    t += 1
                f = min(1, d / t)
                return z0 + .55 + (rise * .8 * (1 - f) / .4 if f > .6 else rise * (.8 + .2 * (1 - f / .6)))
        return z0
    with laid(k):
        for o, rise in beds:
            if k.far:
                c = (sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o))
                skin(k, o, z0 + .8, TRIM)
                leafy(k)
                if rise > 5:
                    k.loft([(about(o, c, .8), z0), ([c], z0 + rise + 1)], TRIM)
                    leafy(k)
                    less(k, -1)
            else:
                lawn(k, rounded(o), z0, rise)
        # The water.
        if k.far:
            skin(k, pond, z0 + .5, WATER)
        else:
            sheet(k, pond, z0 + .3, WATER)
            kerb(k, pond, z0, .55, .5, STONE)
        # Trees: where they were given room.
        own, got = random.Random(s * 7 + 4), []
        for _ in range(900):
            if len(got) > 66:
                break
            q = own.uniform(2.3, 4.6)
            x, y = own.uniform(-45, 45), own.uniform(-45, 45)
            o = next((o for o, _ in beds if within(o, x, y)), None)
            c = o and (sum(u for u, _ in o) / len(o), sum(v for _, v in o) / len(o))
            # (Thick in two woods, thin on the open grass by the water.)
            wood = min(math.hypot(x + 32, y - 30), math.hypot(x - 32, y + 38), math.hypot(x + 38, y + 36) + 6, math.hypot(x - 36, y - 40) + 4)
            if o and within(about(o, c, .92), x, y) and max(abs(x), abs(y)) < 48 - q * .5 and own.random() < max(.10, 1.15 - wood / 26) and all(math.hypot(x - a, y - b) > (q + e) * .74 for a, b, e, _ in got):
                got.append((x, y, q, own.choice((0, 0, 0, 1, 2)) if q < 3.4 else own.choice((0, 0, 0, 1))))
        if k.far:
            got = sorted((q for q in got if q[3] != 2), key=lambda q: -q[2])[:11]
            grove(k, [(x, y, q * 1.45) for x, y, q, _ in got], lambda x, y: high(x, y) - 1, r, 0)
        else:
            grove(k, got, high, r)
        pavilion(k, 21, -13, z0 + .6, k.by(4.6, 4.6, 6), r, hues[0])
        if k.far:
            stand(k, -42, -38, -24, -20, z0, 80, PLATES, SHELL)
            return
        # A bridge with a back like a cat's.
        m = k.by(9, 5, 0)
        way = [(lerp(-14, 9, i / m), lerp(-9, 13.5, i / m), z0 + .4 + 3.2 * math.sin(PI * i / m)) for i in range(m + 1)]
        for a, b in zip(way, way[1:]):
            k.bar(a, b, 2.6, .5, PLATES, DECK)
            for t in (-1.2, 1.2):
                u, v = (a[0] + t * .7, a[1] - t * .7, a[2] + 1.2), (b[0] + t * .7, b[1] - t * .7, b[2] + 1.2)
                tube(k, u, v, .07, hues[1])
                if k.near:
                    k.bar((u[0], u[1], u[2] - 1.2), u, .1, .1, TRIM)
                    less(k, 0, 1)
        # Paths: a line of light on the kerbs, lamps, benches.
        for o, _ in beds:
            for a, b in sides(rounded(o)):
                if max(abs(a[0] + b[0]), abs(a[1] + b[1])) < 92 and k.near:
                    line(k, a, b, z0 + .12, hues[0], .06)
        if k.near:
            for x, y in ((-24, 2.6), (-9.8, 18), (-7, 38), (12, 13.6), (32, 12), (28.6, -3), (28, -25), (7, -27), (-8, -23), (-13.4, -9), (-42, 6.4), (43, 15), (43, -26), (-8, -38)):
                stand(k, x - .1, x + .1, y - .1, y + .1, z0, z0 + 3.6, TRIM)
                less(k, 0)
                k.lathe([(.12, z0 + 3.5), (.42, z0 + 3.9), (.3, z0 + 4.5), (0, z0 + 4.6)], 6, LAMP, (x, y))
            for x, y, t in ((-22, 1.0, .3), (-8, 21, 1.3), (17, 13.8, 0), (30, -12, 1.5), (3, -27.8, 0), (-12.6, -13, 1.7)):
                with k.at(x, y, 0, t):
                    k.box(-1.3, 1.3, -.25, .25, z0 + .4, z0 + .5, HULL)
                    for a in (-1, 1):
                        k.box(a - .08, a + .08, -.2, .2, z0, z0 + .4, TRIM)
            # Bushes at the water, on the open grass; lanterns from tree to tree.
            for _ in range(46):
                a, q = r.uniform(0, TAU), r.uniform(.5, 1.25)
                if r.random() < .5:
                    x, y = 7 + 19.5 * math.cos(a), -5.5 + 18 * math.sin(a)
                else:
                    x, y = r.uniform(-45, 45), r.uniform(-45, 45)
                h = high(x, y)
                if h > z0:
                    lump(k, x, y, h - .2, h + q * 1.5, q, 5, r)
            for (a, b, q, _), (c, d, e, _) in zip(got[::3], got[1::3]):
                if 5 < math.hypot(a - c, b - d) < 26:
                    lanterns(k, (a, b, high(a, b) + q * 1.1 + 1), (c, d, high(c, d) + e * 1.1 + 1), 1.4, 7, .2)
            for i in range(11):
                x, y = ((-24 + 3 * i, 2.8 - .1 * i) if i < 4 else (27.6, -22 + 5 * (i - 4)) if i < 7 else (-12 + 5 * (i - 7), -26 - r.uniform(0, 2)))
                someone(k, x, y, z0, r.uniform(0, TAU), r, i % 3 == 0)
        # A pylon of the deep comes up through the grass, green to its shoulders; the keeper's house.
        pylon(k, -40, -22, 4.2, z0 - .5, 80, r, hues[1], False)
        with k.at(-41, -6):
            stand(k, -3.4, 3.4, -4, 4, z0 + .5, z0 + 5, STONE, ROOF)
            shops(k, (3.4, -4), (3.4, 4), z0 + 1.6, r, hues, 2.4)
            with k.at(0, 0, 0, PI / 2):
                gable(k, 8, 6.8, z0 + 5, 2.4, SHELL, PLATES, .7)
        # Over its edge: hedges, what hangs from them, a rail.
        for i, (a, b) in enumerate(sides(rect(-48, 48, -48, 48))):
            with k.wall(a, b):
                x = 0.0
                while x < 95 and not k.far:
                    w = min(96 - x, r.uniform(1.6, 5.5) * k.by(1, 3, 1))
                    if r.random() < .74:
                        k.box(x + .05, x + w - .05, z0 - r.uniform(.6, 1) * r.choice((1, 2, 3, 4, 8)), z0 + r.uniform(.7, 1.7), -.9, r.uniform(.4, 1.1), TRIM)
                        leafy(k)
                        less(k, 0)
                    x += w
        flanks(k, 14, 55, r, hues, k.by(8, 6, 0), 58, .42)
        if k.near:
            for a, b in sides(rect(-48, 48, -48, 48)):
                line(k, a, b, 47.6, hues[0], .3)


def parc(k, p, s):
    """The one garden (`grounds`), its green told apart from its paint."""
    grounds(k, p, s)
    greened(k)


def ruin(k, x, y, z, turn, r, hue):
    """The bones of a rack nobody has claimed: posts, what is left of three floors, each shorter than the last; the wood
    has moved in."""
    with k.at(x, y, z, turn):
        if k.far:
            stand(k, -13, 6, -7, 7, 0, 10, STONE, PLATES)
            return stand(k, -13, -3, -7, 2, 10, 19, PLATES, STONE)
        floors = ((5.6, [(-13, -7), (13, -7), (13, -1), (7, 2), (5, 7), (-13, 7)]), (11.2, [(-13, -7), (4, -7), (6, -2), (0, 1), (-1, 7), (-13, 7)]), (16.8, [(-13, -7), (-3, -7), (-5, 0), (-13, 3)]))
        for i, (h, o) in enumerate(floors):
            for q in ([o[0], o[1], o[2], o[3], o[5]], [o[5], o[3], o[4]]) if len(o) == 6 else (o,):
                # (Outlines are drawn out as they are only if they are convex.)
                k.loft([(q, h - .8), (q, h)], STONE, PLATES, TRIM)
            for q in range(k.by(5, 2, 0)):
                a, b = r.choice(o), r.choice(o)
                w = r.uniform(.2, .7)
                lump(k, lerp(a[0], b[0], w), lerp(a[1], b[1], w), h - .2, h + r.uniform(1.2, 2.6), r.uniform(1.0, 2.0), 5, r)
        for u, v, h in ((-12, -6, 21.5), (-12, 2, 18.6), (-12, 6, 13), (-4, -6, 17.6), (-3, 6, 11), (4, -6, 12.4), (4, 5.5, 6.8), (12, -6, 9), (12, -2, 5.6)):
            k.bar((u, v, -1), (u + r.uniform(-.4, .4), v + r.uniform(-.4, .4), h), 1.1, 1.1, PLATES)
            less(k, 0)
        k.box(-12.6, -6.5, 1.0, 1.4, 0, 5, PLATES)
        k.box(-13, -12.6, -6.4, 1.6, 5.6, 10.4, BANDS)
        k.bar((9, 3, .2), (15, 11, 1.2), 1.1, 1.1, PLATES)
        if k.near:
            k.bar((4, -6, 11), (13, -9, .3), .8, .8, TRIM)
            for i in range(6):
                # What hangs from its edges.
                u = r.uniform(-12, 4)
                k.box(u, u + r.uniform(1, 2.6), -7.5, -7.0, 5.6 + 5.6 * (i % 2) - r.uniform(2, 4.6), 5.8 + 5.6 * (i % 2), TRIM)
                leafy(k)
            for i in range(4):
                k.bar((-12 + 2.2 * i, 6, 11.2), (-12 + 2.2 * i, 6 + r.uniform(-.6, .6), 11.2 + r.uniform(1, 3)), .16, .16, TRIM)
            tube(k, (-13.3, -6.6, 5.4), (-13.3, 1.6, 5.4), .1, hue)


def wood(k, p, s):
    """Terraces of earth between old walls, a step up from one to the next, all of it under trees; a canal as narrow as a
    lane comes down through them in a straight line; paths, stairs, two clearings, a ruin."""
    r = random.Random(s * 127 + 56)
    hues, tall, z0 = HUES[(s + 2) % 5], 95, 57
    k.grows, k.lumps = LEAF, 1  # (so many trees: two lumps to a crown)
    foot(k, rect(-48, 48, -48, 48), z0, tall, PIERS, LEAF)
    walls, rise = [(.50, -21), (.78, 5), (.58, 30)], 5.2
    line_ = [(math.cos(a), math.sin(a), d) for a, d in walls]
    level = lambda x, y: sum(a * x + b * y > d for a, b, d in line_)
    high = lambda x, y: z0 + rise * level(x, y)
    # The canal: straight up the slope, off the middle.
    g, side = (math.cos(.62), math.sin(.62)), -13.0
    bed = lambda u: (g[0] * u + g[1] * side, g[1] * u - g[0] * side)
    ends = [u / 4 for u in range(-280, 280) if max(map(abs, bed(u / 4))) < 45]
    ends = [ends[0]] + [(d - a * g[1] * side + b * g[0] * side) / (a * g[0] + b * g[1]) for a, b, d in line_] + [ends[-1]]
    paths = [[(-47, 22), (-30, 16), (-17, 20), (-4, 13), (3, 2), (17, -6), (24, -21), (22, -47)], [(-47, -27), (-33, -22), (-24, -31), (-27, -47)], [(-4, 13), (4, 25), (0, 38), (6, 47)],
             [(3, 2), (19, 9), (33, 6), (47, 11)], [(19, 9), (24, 24), (38, 33), (40, 47)], [(-33, -22), (-30, -4), (-30, 16)]]
    clear = [(-15, 32, 8.5), (34, -34, 7.5)]
    at = (-13.5, -9.5)

    def off(x, y):
        """How much room there is there, clear of paths, water, clearings and the ruin."""
        best = abs(-g[1] * x + g[0] * y + side) - 2.6
        for way in paths:
            for (ax, ay), (bx, by) in zip(way, way[1:]):
                u = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
                best = min(best, math.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)) - 1.4)
        best = min([best] + [math.hypot(x - a, y - b) - q for a, b, q in clear] + [math.hypot(x - at[0], y - at[1]) - 11.5])
        return min([best] + [abs(a * x + b * y - d) - .4 for a, b, d in line_])
    with laid(k):
        for i, (a, b, d) in enumerate(line_):
            o = clip(rect(-47.9 + .12 * i, 47.9 - .12 * i, -47.9 + .12 * i, 47.9 - .12 * i), a, b, d)
            z = z0 + rise * (i + 1)
            k.loft([(o, z - rise - .2), (o, z)], (STONE, PLATES, STONE)[i], LEAF, TRIM)
            less(k, -2)
            # The wall that holds it: its coping, ivy.
            for u, v in sides(o):
                m = ((u[0] + v[0]) / 2, (u[1] + v[1]) / 2)
                if abs(a * m[0] + b * m[1] - d) < .1 and not k.far:
                    with k.wall(u, v):
                        l = math.dist(u, v)
                        k.box(0, l, z - .5, z + .5, -.7, .4, STONE)
                        x = 1.0
                        while x < l - 3 and k.near:
                            w = r.uniform(1.6, 6)
                            if r.random() < .6:
                                k.box(x, min(x + w, l - .5), z - r.uniform(1.2, rise), z + r.uniform(.6, 1.1), -.3, r.uniform(.5, 1.0), TRIM)
                                leafy(k)
                            x += w + r.uniform(.3, 2)
        # The water, level by level; where it falls, a chute with a line of light down each cheek.
        for i, (u, v) in enumerate(zip(ends, ends[1:])):
            z = z0 + rise * i
            p0, p1 = bed(u + (.9 if i else 0)), bed(v - .3)
            strip(k, p0, p1, 3.4 if not k.far else 5, z + (.3 if not k.far else .6), WATER)
            if k.far:
                continue
            with k.at(*p0, 0, .62):
                l = math.dist(p0, p1)
                for w in (-2.1, 2.1):
                    stand(k, 0, l, w - .35, w + .35, z, z + .65, STONE)
                    if k.near or w > 0:
                        tube(k, (0, w * .78, z + .5), (l, w * .78, z + .5), k.by(.05, .14, .2), hues[0])
                if i < 3:
                    for w in (-2.0, 2.0):
                        k.bar((l - 2.6, w, z + .2), (l + 1.0, w, z + rise + .3), .8, 1.2, STONE)
                    k.bar((l - 2.4, 0, z + .1), (l + .8, 0, z + rise - .2), 3.4, .4, MACHINE)
                    for w in (-1.2, -.4, .4, 1.2) if k.near else (0,):
                        tube(k, (l - 2.4, w, z + .5), (l + .7, w, z + rise + .1), k.by(.07, .3, .4), hues[0])
        # Paths, their stairs.
        for n, way in enumerate(paths if not k.far else ()):
            for a, b in zip(way, way[1:]):
                l = math.dist(a, b)
                m = max(1, int(l / 1.2))
                pts = [(lerp(a[0], b[0], j / m), lerp(a[1], b[1], j / m)) for j in range(m + 1)]
                first = 0
                for j in range(1, m + 1):
                    if j == m or level(*pts[j]) != level(*pts[first]):
                        if j - first > 0:
                            strip(k, pts[first], pts[j], 2.5, high(*pts[first]) + .14 + .11 * (n % 3), DECK)
                        if level(*pts[j]) != level(*pts[first]):
                            # (On the lower ground, up to the wall.)
                            lo, hi = (pts[first], pts[j]) if level(*pts[j]) > level(*pts[first]) else (pts[j], pts[j - 1])
                            up = 1 if level(*pts[j]) > level(*pts[first]) else -1
                            c, w = pts[j], ((b[0] - a[0]) / l * up, (b[1] - a[1]) / l * up)
                            e = (c[0] - w[0] * 6.4, c[1] - w[1] * 6.4)
                            c = (c[0] + w[0] * .8, c[1] + w[1] * .8)
                            zs = sorted((high(*lo), high(*hi)))
                            flight(k, e, c, 2.7, zs[0], zs[1] + .3, k.by(8, 2, 2), STONE)
                        first = j
                c = pts[len(pts) // 2]
                if k.near and max(map(abs, c)) < 45:
                    x, y = c[0] + (b[1] - a[1]) / l * 1.7, c[1] - (b[0] - a[0]) / l * 1.7
                    z = high(x, y)
                    stand(k, x - .1, x + .1, y - .1, y + .1, z, z + 3.4, TRIM)
                    k.lathe([(.12, z + 3.3), (.4, z + 3.7), (.3, z + 4.3), (0, z + 4.4)], 6, LAMP, (x, y))
        # Where a path meets the water, a bridge.
        for n, way in enumerate(paths if not k.far else ()):
            for a, b in zip(way, way[1:]):
                u, v = [-g[1] * q[0] + g[0] * q[1] + side for q in (a, b)]
                if u * v < 0:
                    e = u / (u - v)
                    c, w = (lerp(a[0], b[0], e), lerp(a[1], b[1], e)), math.atan2(b[1] - a[1], b[0] - a[0])
                    with k.at(*c, high(*c), w):
                        k.box(-3.6, 3.6, -1.4, 1.4, .75, 1.15, PLATES, DECK)
                        for y in (-1.4, 1.4):
                            k.box(-3.6, 3.6, y - .08, y + .08, 1.9, 2.05, TRIM)
                            tube(k, (-3.6, y, .85), (3.6, y, .85), k.by(.07, .15, .2), hues[1])
        ruin(k, *at, high(*at), .55, r, hues[1])
        # The trees, as close as they will stand.
        own, got = random.Random(s * 11 + 6), []
        for some, q0, q1 in ((500, 3.9, 5.0), (1500, 2.7, 3.8), (2600, 1.7, 2.6)):
            for _ in range(some):
                q, x, y = own.uniform(q0, q1), own.uniform(-46.5, 46.5), own.uniform(-46.5, 46.5)
                if len(got) < 104 and max(abs(x), abs(y)) + q * .55 < 48.5 and off(x, y) > q * .30 and all(math.hypot(x - a, y - b) > (q + e) * .66 for a, b, e, _ in got):
                    got.append((x, y, q, own.choice((0, 0, 0, 1, 2)) if q < 3.2 else 0))
        if k.far:
            # Whole stands of them, not trees.
            stands = []
            for x, y, q, _ in got:
                if len(stands) < 10 and all(math.hypot(x - a, y - b) > 17 for a, b in stands):
                    stands.append((x, y))
                    x, y, z = x * .92, y * .92, high(x, y)
                    lump(k, x, y, z - 2, z + own.uniform(11.2, 13.2), own.uniform(7.5, 9.8), 4, r)
            return
        for x, y, q, kind in got:
            if k.near:
                tree(k, x, y, high(x, y), q, r, kind)
            else:
                z = high(x, y)
                lump(k, x, y, z + q * .4, z + q * (2.35, 2.6, 4.0)[kind], q * (1.05, 1.05, .5)[kind], 4, r)
        # The clearings: lanterns from side to side, a table; a stone nobody has moved.
        for (x, y, q), kind in zip(clear, (0, 1)):
            z = high(x, y)
            if k.near:
                for i in range(3):
                    a = PI * i / 3 + .3
                    lanterns(k, (x - q * math.cos(a), y - q * math.sin(a), z + 5), (x + q * math.cos(a), y + q * math.sin(a), z + 5.4), 1.1, 7, .2)
                for i in range(4):
                    someone(k, x + r.uniform(-4, 4), y + r.uniform(-4, 4), z, r.uniform(0, TAU), r)
            if kind:
                with k.at(x, y):
                    market(k, 7, 6.5, z, r, hues[1])
            else:
                k.loft([(ring(x, y, 1.7, 6, .3), z), (ring(x + .3, y, 1.5, 6, .5), z + 2.2), (ring(x + .5, y + .2, .8, 6, .2), z + 4.1)], STONE, STONE)
                for i in range(k.by(7, 3, 0)):
                    a = TAU * i / 7
                    stand(k, x + 5 * math.cos(a) - .6, x + 5 * math.cos(a) + .6, y + 5 * math.sin(a) - .5, y + 5 * math.sin(a) + .5, z, z + .6, STONE)
        # Over its edge: hedges, what hangs from them.
        for i, (a, b) in enumerate(sides(rect(-48, 48, -48, 48))):
            with k.wall(a, b):
                x = 0.0
                while x < 95:
                    w = min(96 - x, r.uniform(1.8, 6) * k.by(1, 3, 1))
                    e = (x + w / 2) / 96
                    z = high(lerp(a[0], b[0], e) * .98, lerp(a[1], b[1], e) * .98)
                    if r.random() < .62:
                        k.box(x + .05, x + w - .05, z - r.uniform(1, 1.6) * r.choice((1, 2, 3, 6, 9)), z + r.uniform(.6, 1.5), -.9, r.uniform(.4, 1.1), TRIM)
                        leafy(k)
                        less(k, 0)
                    x += w
        flanks(k, 14, 52, r, hues, k.by(8, 6, 0), 54, .36)
        if k.near:
            for a, b in sides(rect(-48, 48, -48, 48)):
                line(k, a, b, 44.2, hues[1], .3)


def parc2(k, p, s):
    """The other garden, the wild one (`wood`), its green told apart from its paint."""
    wood(k, p, s)
    greened(k)


# ---- The towers that serve the quarters ----

def radar(k, x, y, z, w, turn, h=None):
    """An ear that turns: a bent grid on a post."""
    h = h or w * .4
    stand(k, x - .4, x + .4, y - .4, y + .4, z, z + h * .8, TRIM)
    with k.at(x, y, z + h * .6, turn):
        if not k.near:
            return k.box(-w / 2, w / 2, -.4, .4, 0, h, MACHINE)
        for i in range(5):
            a, b = [(w * (u / 5 - .5), 1.6 * ((u / 5 - .5) * 2) ** 2) for u in (i, i + 1)]
            for j in range(3):
                k.bar((a[0], -a[1] + .5, h * (.12 + .38 * j)), (b[0], -b[1] + .5, h * (.12 + .38 * j)), .22, h * .27, (MACHINE, STONE, MACHINE)[j])
                less(k, 0, 1)
        k.bar((0, .4, h * .5), (0, -w * .3, h * .3), .3, .3, TRIM)
        k.box(-.5, .5, -w * .3 - .6, -w * .3 + .4, h * .3 - .4, h * .3 + .5, SHELL)


def dome(k, x, y, z, q, mat=STONE):
    """A round cover over something that listens."""
    m, n = k.by(6, 4, 3), k.by(14, 8, 6)
    k.lathe([(q * .72, z - .1)] + [(q * math.sin(PI * (.25 + .75 * i / m)), z + q * .72 - q * math.cos(PI * (.25 + .75 * i / m))) for i in range(m)] + [(0, z + q * 1.72)], n, mat, (x, y))
    less(k, -1)


def cabin(k, x, y, q, z0, z1, n, r, hue, wall=BANDS, turn=0.0, roofed=DECK):
    """A round of windows that lean out, a ledge under it, a lid with a rail over it."""
    if k.far:
        k.lathe([(q, z0), (q, z1)], n, wall, (x, y), top=roofed, turn=turn, flags=(0,))
        return
    k.lathe([(q * .72, z0 - 3.4), (q * .93, z0 - .8), (q * .93, z0), (q * .90, z0 + .1), (q * .965, z1 - 1.2), (q, z1 - 1.0), (q, z1)], n, [TRIM, PLATES, TRIM, wall, TRIM, PLATES], (x, y), top=roofed, turn=turn, flags=(0,))
    o, i = ring(x, y, q + .06, n, turn), ring(x, y, q * .93 + .06, n, turn)
    for a, b in sides(o):
        line(k, a, b, z1 - .75, hue)
    if k.near:
        for a, b in sides(i):
            line(k, a, b, z0 - .6, hue)
        kerb(k, ring(x, y, q - .5, n, turn), z1, 1.0, .12, TRIM)
        for (a, b), (c, d) in zip(ring(x, y, q * .905, n, turn), ring(x, y, q * .975, n, turn)):
            k.bar((a, b, z0), (c, d, z1 - 1.1), .4, .4, TRIM)
            less(k, 0, 1)


def vigie(k, p, s):
    """Who comes down and who goes up is told from here: cabins threaded one over another on a shaft, each a little less
    wide than the last, all alight; round them the ears that turn, on the roof of the port's own house."""
    r, t = random.Random(s * 89 + 56), 260.0
    hues = (CYAN, RED)
    n = k.by(16, 12, 7)
    o = facet(rect(-41, 41, -41, 41), 9)[0] if not k.far else rect(-41, 41, -41, 41)
    core = lambda z: lerp(16, 7.5, (z - 40) / 175)
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 47)], [UNDER, PIERS], DECK, TRIM)
        c = facet(square(0, 0, 2), .5)[0] if k.near else square(0, 0, 2)
        k.loft([([(x * core(z), y * core(z)) for x, y in c], z) for z in ((40, 110, 214) if not k.far else (40, 214))], PLATES, ROOF, TRIM)
    decks = ((77, 89, 29, STONE), (112, 120, 23.5, BANDS), (144, 150, 19.6, PIERS), (155, 160, 18.6, BANDS), (179, 195, 16.4, BANDS), (203, 211, 12.2, PLATES))
    leg = lambda z: lerp(26.5, 12.4, (z - 60) / 142)
    with laid(k):
        # The house at its foot, two floors set back, craft on its roof.
        piece(k, rect(-38, 37, -37, 38), 46.5, 58, r, 1.1, hues[0], STONE)
        piece(k, rect(-31, 30, -30, 32), 57.5, 69, r, 1.2, hues[1], PIERS)
        if k.far:
            for i, (z0, z1, q, wall) in enumerate(decks):
                if i != 3:
                    k.lathe([(q, z0), (q, z1 if i != 2 else 160)], n, wall, (0, 0), top=(DECK, ROOF, PLATES, MACHINE)[i % 4], flags=(0,))
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.loft([([(-1.7 + u * leg(z), -1.7 + v * leg(z)), (1.7 + u * leg(z), -1.7 + v * leg(z)), (1.7 + u * leg(z), 1.7 + v * leg(z)), (-1.7 + u * leg(z), 1.7 + v * leg(z))], z) for z in (66, 202)], TRIM)
                less(k, -1, -2)
            k.box(-3, 3, -3, 3, 205, 240, TRIM)
            return
        for q in range(4):
            with k.at(turn=q * PI / 2):
                lots(k, (-36, 10, -36.4, -31), 58, r, 1)
                lots(k, (-29, 26, -29.4, -23.5), 69, r, 1)
                lots(k, (-34, 32, -40.6, -38.2), 47, r, .9)
                # A leg that leans in from the corner, tied to the next: they bear the cabins.
                k.bar((-leg(58), -leg(58), 58), (-leg(204), -leg(204), 204), k.by(2.4, 2.8, 3), k.by(2.4, 2.8, 3), STONE)
                tube(k, (-leg(66) - 1.1, -leg(66) - 1.1, 68), (-leg(204) - 1.1, -leg(204) - 1.1, 203), k.by(.24, .4, .6), hues[q % 2])
                ties = (70, 98, 130, 168, 202)
                for i, z in enumerate(ties):
                    k.bar((-leg(z), -leg(z), z), (leg(z), -leg(z), z), 1.0, 1.4, TRIM)
                    if k.near and i < 4:
                        for a, b in ((-1, 1), (1, -1)):
                            k.bar((a * leg(z), -leg(z), z), (b * leg(ties[i + 1]), -leg(ties[i + 1]), ties[i + 1]), .5, .5, TRIM)
                            less(k, 0, 1)
                # Ribs of the shaft, a line of light in each, mains beside them.
                m = k.by(3, 1, 0)
                for i in range(m):
                    a, b = lerp(66, 212, i / m), lerp(66, 212, (i + 1) / m)
                    k.bar((0, -core(a) - .5, a), (0, -core(b) - .5, b), 3.4, 2.0, TRIM)
                    less(k, 0, 1)
                tube(k, (0, -core(68) - 1.7, 68), (0, -core(210) - 1.7, 210), k.by(.22, .35, .5), hues[q % 2])
                if k.near:
                    for u in (-.55, .6):
                        k.pipe([(u * core(68), -core(68) - .4, 68), (u * core(208), -core(208) - .4, 208)], .55, 5, r.choice((SHELL, HULL, MACHINE)))
                        less(k, -1, -2)
        for i, (z0, z1, q, wall) in enumerate(decks):
            cabin(k, 0, 0, q, z0, z1, n, r, hues[i % 2], wall, .2 * i)
            if i in (1, 3, 4):
                # Those who watch: glass from floor to ceiling, lit.
                for a, b in sides(ring(0, 0, q * .965 + .1, n, .2 * i)):
                    line(k, a, b, z0 + 1.0, ACID)
            if not k.near:
                continue
            # What stands on the roof of each: ears, boxes, a lamp at the rail.
            for j in range((13, 9, 3, 7, 8, 4)[i]):
                a = r.uniform(0, TAU)
                g = max(core(z1) + 2.2, q - r.uniform(2.4, 4.4)) if i < 5 else 8
                x, y = g * math.cos(a), g * math.sin(a)
                e = r.random()
                if e < .3:
                    radar(k, x, y, z1, r.uniform(2.6, 4.2), a - PI / 2)
                elif e < .55:
                    dome(k, x, y, z1, r.uniform(1.0, 1.7))
                else:
                    with k.at(x, y, 0, a):
                        stand(k, -1.1, 1.1, -1.7, 1.7, z1, z1 + r.uniform(1.4, 2.8), r.choice(PAINTS), TRIM)
            if q > 18:
                for j in range(9):
                    # Rooms hung under the ledge.
                    a = r.uniform(0, TAU)
                    with k.at(0, 0, 0, a):
                        k.box(core(z0) - 1, q * .80, -1.8, 1.8, z0 - r.uniform(5, 7), z0 - 1.6, r.choice((MACHINE, STONE, SHELL, HULL)), TRIM)
                        less(k, 5)
        # The lift outside; the great ears at the top; the mast.
        lift(k, (core(70) + 1.6, 3.4), (core(70) + 1.6, 7.0), 66, 74, r, 1)
        radar(k, 0, 0, 212, 14, .5, 5.5)
        k.box(-1.1, 1.1, -1.1, 1.1, 211.8, 232, TRIM)
        for z, w, a in ((221, 10, 2.0), (228, 7, 1.0)):
            with k.at(0, 0, 0, a):
                k.box(-w / 2, w / 2, 1.0, 1.9, z, z + 2.2, MACHINE, TRIM)
        k.mast(0, 0, 231.5, .8, 28.3, 5)
        for z in (219, 226, 233, 243):
            for a, b in sides(square(0, 0, 3.0)):
                tube(k, (*a, z), (*b, z), k.by(.16, .3, .4), RED)
        for i, (x, y) in enumerate(((-34, -34), (33, -33), (34, 34), (-33, 33))):
            if i % 2:
                dome(k, x, y, 58, 5.2, (STONE, SHELL)[i // 2])
            else:
                pad(k, ring(x * .94, y * .94, 9.6, k.by(12, 7, 5)), (x * .94, y * .94), 46, 60, hues[1], r, DECK, PLATES, HULL)
                ship(k, x * .94, y * .94, 60, i, 10, r, 2)
        ads(k, [(41, 14, 0, 6), (-41, -16, PI, 8), (12, -41, -PI / 2, 4)], r, hues, (2.8, 3.3), (34, 38))
        for i in range(4):
            for lo in (14, 30) if k.near else ():
                with k.at(turn=i * PI / 2):
                    face(k, (-32, -41.1), (32, -41.1), lo, lo + 14, r, .6, hues[i % 2] if lo > 20 else None, (1.0, 2.6))


def cooling(k, x, y, q, z0, z1, r, hue, wall=PLATES):
    """A tower that breathes: widest at its foot, drawn in, hardly open again at its lip; it stands on crossed legs."""
    n, m = k.by(36, 16, 8), k.by(11, 6, 2)
    h, neck = z1 - z0, .60
    wide = lambda z: q * neck * math.sqrt(1 + ((z - z0) / h - .80) ** 2 / .36)
    f = wide(z0) / q
    at = lambda z: wide(z) / f
    if k.far:
        k.lathe([(at(z), z) for z in (lerp(z0, z1, i / m) for i in range(m + 1))], n, wall, (x, y), top=UNDER, flags=(0,))
        return less(k, -2)
    leg = h * .075
    zs = [lerp(z0 + leg, z1, i / m) for i in range(m + 1)]
    k.lathe([(at(zs[0]) - 1, zs[0] - .6)] + [(at(z), z) for z in zs] + [(at(z1) - 1.4, z1), (at(z1 - 14) - 1.6, z1 - 14), (0, z1 - 14)], n, [TRIM] + [wall] * m + [TRIM, STONE, UNDER], (x, y))
    k.lathe([(at(z0) * .80, z0 - .1), (at(zs[0]) * .86, zs[0])], n // 2, MACHINE, (x, y), flags=(0,))
    less(k, -1, -2)
    c = n // k.by(1, 2, 1)
    for i in range(c):
        a, b = TAU * i / c, TAU * (i + .5) / c
        for u, v in ((a, b), (b + PI / c, b)):
            k.bar((x + at(z0) * math.cos(u), y + at(z0) * math.sin(u), z0 - .2), (x + (at(zs[0]) - .8) * math.cos(v), y + (at(zs[0]) - .8) * math.sin(v), zs[0]), k.by(.9, 1.3, 2), k.by(.9, 1.3, 2), STONE)
            less(k, 0, 1)
    # Bands of paint under the lip, lines of light, ribs.
    for g, mat in ((.985, SHELL), (.90, SHELL)):
        z = lerp(z0, z1, g)
        k.hoop([(at(z - 5) - .1, z - 5), (at(z - 5) + .5, z - 5), (at(z) + .5, z), (at(z) - .1, z)], n, mat, (x, y))
    for g in (.42, .70, .94):
        z = lerp(z0, z1, g)
        for a, b in sides(ring(x, y, at(z) + .7, n)):
            tube(k, (*a, z), (*b, z), k.by(.3, .45, .6), hue)
    if k.near:
        for i in range(12):
            a = TAU * (i + .5) / 12
            for j in range(0, m, 2):
                u, v = zs[j], zs[min(m, j + 2)]
                k.bar((x + at(u) * math.cos(a), y + at(u) * math.sin(a), u), (x + at(v) * math.cos(a), y + at(v) * math.sin(a), v), 1.0, 1.4, TRIM if i % 4 else MACHINE)
                less(k, 0, 1)
        for i in range(16):
            # People have found that it is warm.
            a, j = r.uniform(0, TAU), r.randrange(0, 4)
            z = zs[0] + 5 * j + 2
            with k.at(x, y, 0, a):
                k.box(at(z) - 2, at(z) + r.uniform(2, 4.5), -r.uniform(3, 6), r.uniform(3, 6), z, z + r.choice((3.6, 3.6, 7.4)), r.choice((STONE, BANDS, SHELL, HULL)), r.choice(PAINTS))


def centrale(k, p, s):
    """What lights every sign: two towers that breathe, unlike in height, the round house of the pile between them, the
    long hall of the wheels; cables from there to the whole town."""
    r, t = random.Random(s * 97 + 57), 230.0
    hues = (ACID, CYAN)
    z0 = 52
    o = facet(rect(-116, 116, -116, 116), 12)[0] if not k.far else rect(-116, 116, -116, 116)
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, z0)], [UNDER, PIERS], DECK, TRIM)
        k.box(-108, 8, -106, -52, 40, 84, PLATES, ROOF)
        k.box(18, 106, -100, -22, 40, 78, PIERS, ROOF)
        k.box(34, 96, -92, -30, 60, 98, STONE, ROOF)
    with laid(k):
        cooling(k, -52, 42, 58, z0, 226, r, hues[0], PLATES)
        cooling(k, 60, 56, 49, z0, 176, r, hues[1], STONE)
        # The pile, under its dome.
        x, y, q = 65, -61, 25
        if k.far:
            stand(k, -96, -4, -92, -66, 84, 101, MACHINE, SHELL)
            for u, z in ((-92, 158), (-72, 140)):
                stand(k, u - 5, u + 5, -48, -38, z0, z, HULL, TRIM)
        m, n = k.by(6, 4, 2), k.by(28, 14, 6)
        k.lathe([(q, 97), (q, 120)] + [(q * math.cos(PI / 2 * i / m), 120 + q * .8 * math.sin(PI / 2 * i / m)) for i in range(1, m)] + [(0, 120 + q * .8)], n, [PLATES] + [SHELL] * m, (x, y), flags=(1,) if not k.far else (0,))
        if k.far:
            return
        for a, b in sides(ring(x, y, q + .3, n)):
            for z in (101, 118):
                line(k, a, b, z, hues[0], .1)
        for i in range(k.by(14, 7, 0)):
            with k.at(x, y, 0, TAU * i / k.by(14, 7, 1)):
                k.box(q - .5, q + 2.4, -1.1, 1.1, 97.5, 121, TRIM)
                less(k, 0)
                if k.near:
                    for j in range(4):
                        u, v = [(q * math.cos(PI / 2 * e / 5) + .2, 120 + q * .8 * math.sin(PI / 2 * e / 5) + .2) for e in (j, j + 1)]
                        k.bar((u[0], 0, u[1]), (v[0], 0, v[1]), .7, .5, TRIM)
                        less(k, 0, 1)
        k.lathe([(4, 139), (4, 144), (0, 145)], k.by(12, 7, 4), [MACHINE, TRIM], (x, y))
        # The hall of the wheels: a long vault of ribs, its gable a wall of light.
        with k.at(0, -79):
            k.barrel(-107.5, 7.5, 50, 83.8, 84, 17, PLATES, SHELL, BANDS, k.by(12, 7, 4))
            for j in range(k.by(13, 5, 0)):
                u = lerp(-107, 7, j / k.by(12, 4, 1))
                e = k.by(10, 5, 4)
                o = [(u, 25.3 * math.cos(PI * i / e), 84 + 17.4 * math.sin(PI * i / e)) for i in range(e + 1)]
                for a, b in zip(o, o[1:]):
                    k.bar(a, b, 1.2, .9, TRIM)
                    less(k, 0, 1)
            for j in range(k.by(6, 3, 0)):
                u = lerp(-98, -4, j / k.by(5, 2, 1))
                stand(k, u - 4, u + 4, -4, 4, 99, 104.5, MACHINE, TRIM)
                k.lathe([(3.1, 104.4), (2.8, 106), (0, 105.2)], k.by(12, 6, 3), [HULL, TRIM], (u, 0))
                less(k, -1)
        with k.wall((8.6, -104), (8.6, -54)):
            screen(k, 8, 42, 58, 80, 1.2, 2, frame=1.0)
        for a, b, lo, hi in (((-108, -106.2), (8, -106.2), z0, 83), ((-108.2, -52), (-108.2, -106), z0, 83), ((18, -100.2), (106, -100.2), z0, 77), ((106.2, -100), (106.2, -22), z0, 77), ((34, -92.2), (96, -92.2), 79, 97), ((96.2, -92), (96.2, -30), 79, 97), ((96, -29.8), (34, -29.8), 79, 97), ((33.8, -30), (33.8, -92), 79, 97)):
            for j in range(k.by(max(1, round((hi - lo) / 11)), 1, 0)):
                face(k, a, b, lo + 11 * j + 1, min(hi, lo + 11 * j + 11), r, .5 if lo < 60 else .9, hues[j % 2] if j == 1 or lo > 60 else None)
        lots(k, (20, 32, -98, -26), 78, r, 1)
        lots(k, (98, 105, -98, -26), 78, r, 1)
        lots(k, (36, 94, -91, -87.5), 98, r, 1)
        lots(k, (36, 94, -34.5, -31), 98, r, 1)
        # Two stacks, a rack of mains from the pile to the wheels and to the towers.
        for x, z in ((-92, 158), (-72, 140)):
            k.lathe([(6.4, z0 - .1), (5.0, z0 + 12), (3.6, z), (3.0, z), (3.0, z - 3), (0, z - 3)], k.by(16, 9, 5), [PLATES, HULL, TRIM, TRIM, UNDER], (x, -43))
            less(k, -1)
            for j in range(k.by(5, 2, 0)):
                w = lerp(z0 + 20, z - 3, j / k.by(4, 1, 1))
                g = lerp(5.0, 3.6, (w - z0 - 12) / (z - z0 - 12))
                k.hoop([(g - .1, w), (g + 1.5, w), (g + 1.5, w + .5), (g - .1, w + .5)], k.by(12, 7, 4), TRIM, (x, -43))
                for a, b in sides(ring(x, -43, g + 1.6, 6)):
                    tube(k, (*a, w), (*b, w), k.by(.2, .4, .5), RED)
        for i in range(k.by(4, 2, 0)):
            g = 1.7 - .15 * i
            y, z = -44 + 4.4 * i, 66 + 3.5 * i
            k.pipe([(33, y, z), (-30 - 3 * i, y, z), (-30 - 3 * i, -6 + i, z)], g, k.by(9, 5, 3), (SHELL, HULL, STONE, SHELL)[i])
            k.pipe([(50 + 7 * i, -29, 70 + 2 * i), (50 + 7 * i, 12 + 1.5 * i, 70 + 2 * i)], g, k.by(9, 5, 3), (HULL, SHELL, SHELL, STONE)[i])
        if k.near:
            for y in (-42, -30):
                for u in range(5):
                    x = -24 + 13 * u
                    k.box(x - .6, x + .6, y - 1, y + 1, z0, 78, TRIM)
                    less(k, 0)
        # The yard where the cables begin: frames, glass, boxes that hum.
        for i in range(k.by(5, 3, 0)):
            x = 4 + 5.5 * i
            y = -4 + 9 * (i % 2)
            stand(k, x - 2, x + 2, 78 + 5 * (i % 3), 86 + 5 * (i % 3), z0, z0 + 8, MACHINE, TRIM)
        for i, (x, y) in enumerate(((3, 108), (4, 20), (-110, -34), (110, -8))):
            for u in (-3, 3):
                k.bar((x + u, y, z0), (x + u * .3, y, z0 + 44), k.by(1.0, 1.3, 2), k.by(1.0, 1.3, 2), TRIM)
            for z, w in ((z0 + 28, 11), (z0 + 36, 8.5), (z0 + 43, 6)):
                k.box(x - (w if abs(x) < 100 else 5), x + (w if abs(x) < 100 else 5), y - .5, y + .5, z, z + 1.0, TRIM)
                for u in (-1, 1) if k.near else ():
                    g = u * (w if abs(x) < 100 else 5) * .92
                    k.lathe([(.4, z - 2.4), (.7, z - 1.2), (.3, z)], 5, HULL, (x + g, y))
        if k.near:
            for (a, b) in (((3, 108), (4, 20)), ((4, 20), (110, -8)), ((4, 20), (-110, -34))):
                for z, w in ((z0 + 26, 9), (z0 + 34, 7)):
                    for u in (-1, 1):
                        cable(k, (a[0] + u * w * (.5 if abs(a[0]) > 100 else 1), a[1], z), (b[0] + u * w * (.5 if abs(b[0]) > 100 else 1), b[1], z), 6, .16, 6)
        # Round the feet: huts, tanks, the flats of the shift.
        for q in range(4):
            with k.at(turn=q * PI / 2):
                for i in range(6):
                    x, w = -100 + 36 * i, r.uniform(9, 15)
                    lots(k, (x, x + w * 1.6, -115, -109.5), z0, r, .95)
        with k.at(0, 60):
            piece(k, rect(-6, 9, -30, 30), z0 - .5, z0 + 22, r, 1.4, hues[1], STONE)
            lots(k, (-5, 8, -29, 29), z0 + 22, r, 1)
        ads(k, [(116, -60, 0, 12), (-116, 20, PI, 14), (50, 116, PI / 2, 10), (-30, -116, -PI / 2, 12)], r, hues, (3, 3.5), (38, 46))


def flue(k, x, y, q0, q1, z0, z1, r, wall, hue):
    """A stack: its bands of paint, its rounds with a rail, a ladder, a glow in its mouth."""
    n = k.by(16, 9, 5)
    at = lambda z: lerp(q0, q1, (z - z0) / (z1 - z0))
    if k.far:
        k.lathe([(q0, z0), (q1, z1)], n, wall, (x, y), top=SHELL, flags=(0,))
        return less(k, -2)
    zs = [z1 - 46, z1 - 34, z1 - 22, z1 - 10]
    k.lathe([(q0 * 1.18, z0 - .1), (q0 * 1.14, z0 + 10), (at(z0 + 14), z0 + 14)] + [(at(z), z) for z in zs] + [(q1, z1), (q1 * .78, z1), (q1 * .72, z1 - 5), (0, z1 - 5)], n, [PLATES, TRIM, wall, SHELL, wall, SHELL, wall, TRIM, UNDER, LAMP], (x, y))
    less(k, -1)
    m = k.by(max(3, round((z1 - z0) / 38)), 3, 0)
    for i in range(m):
        z = lerp(z0 + 40, z1 - 4, i / max(1, m - 1))
        g = at(z)
        k.hoop([(g - .1, z), (g + 1.7, z), (g + 1.7, z + .5), (g - .1, z + .5)], n, TRIM, (x, y))
        for a, b in sides(ring(x, y, g + 1.8, k.by(8, 6, 4))):
            tube(k, (*a, z), (*b, z), k.by(.18, .4, .6), hue if i % 2 else RED)
        if k.near:
            for a, b in sides(ring(x, y, g + 1.6, 8)):
                k.bar((*a, z + 1.7), (*b, z + 1.7), .12, .12, TRIM)
                less(k, 0, 1)
    if k.near:
        a = r.uniform(0, TAU)
        for u, w, mat in ((a, .9, TRIM), (a + 1.2, .5, MACHINE)):
            c, d = math.cos(u), math.sin(u)
            k.bar((x + (q0 + .3) * c, y + (q0 + .3) * d, z0 + 10), (x + (q1 + .3) * c, y + (q1 + .3) * d, z1 - 1), w, w, mat)
            less(k, 0, 1)


def cheminees(k, p, s):
    """A works with seven throats: stacks of every height in one bundle, strapped to one another floor over floor, ducts
    thick as streets into their feet, and huts on the straps where it is always warm."""
    r, t = random.Random(s * 101 + 58), 420.0
    hues = (RED, ACID)
    o = facet(rect(-53, 53, -53, 53), 8)[0] if not k.far else rect(-53, 53, -53, 53)
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 54)], [UNDER, PIERS], ROOF, TRIM)
        k.box(-42, 41, -40, 42, 45, 84, PLATES, ROOF)
        k.box(-33, 34, -34, 32, 70, 112, MACHINE, ROOF)
    stacks = ((-3, 3, 11.5, 6.4, 416, STONE), (15, -8, 9.6, 5.6, 366, PLATES), (-18, -10, 9.2, 5.2, 318, HULL), (13, 14.5, 8.6, 5, 268, STONE), (-19.5, 14, 8, 4.8, 226, PLATES), (0.5, -21, 7.6, 4.6, 190, STONE), (27, 5, 6.6, 4.2, 158, HULL))
    with laid(k):
        for i, (x, y, q0, q1, z, wall) in enumerate(stacks):
            flue(k, x, y, q0, q1, 111, z, r, wall, hues[i % 2])
        if k.far:
            for z in (180, 262):
                k.box(-22, 20 if z < 200 else 16, -16, 17, z, z + 7, TRIM, PLATES)
            return
        # The straps: a floor through which all pass that go so high; what has been built on it.
        for i, z in enumerate((146, 178, 212, 254, 304, 352)):
            some = [(x, y, lerp(q0, q1, (z - 111) / (h - 111))) for x, y, q0, q1, h, _ in stacks if h > z + 8]
            x0, x1 = min(x - q for x, y, q in some) - 2.0, max(x + q for x, y, q in some) + 2.0
            y0, y1 = min(y - q for x, y, q in some) - 2.0, max(y + q for x, y, q in some) + 2.0
            q = facet(rect(x0, x1, y0, y1), 6)[0]
            k.prism(q, z, z + 1.6, TRIM, DECK, TRIM)
            for a, b in sides(q):
                tube(k, (*a, z - .5), (*b, z - .5), k.by(.3, .5, .6), hues[i % 2])
                if k.near:
                    k.bar((*a, z + 2.9), (*b, z + 2.9), .16, .16, TRIM)
                    less(k, 0, 1)
                    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                    k.bar((m[0] * .55, m[1] * .55, z - 9), (*m, z), .8, .8, TRIM)
                    less(k, 0, 1)
            if k.near:
                for (a, b), w in zip(sides(q), range(8)):
                    l = math.dist(a, b)
                    if l > 8:
                        with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                            for j in range(max(1, int(l / 9))):
                                u = 1 + 8.6 * j
                                g = r.uniform(4, 7.4)
                                if u + g < l:
                                    stand(k, u, u + g, .3, r.uniform(2.6, 4), z + 1.6, z + 1.6 + r.choice((3.2, 3.2, 6.4)), r.choice((STONE, BANDS, SHELL, HULL, MACHINE)), r.choice(PAINTS))
        # The works: louvres, fronts, the ducts into the feet.
        for q, lo, hi, wall in ((rect(-42.2, 41.2, -40.2, 42.2), 55, 83, 0), (rect(-33.2, 34.2, -34.2, 32.2), 86, 111, 1)):
            for i, (a, b) in enumerate(sides(q)):
                for j in range(k.by(2, 1, 0)):
                    h = (hi - lo) / k.by(2, 1, 1)
                    face(k, a, b, lo + h * j + .5, lo + h * (j + 1) - .5, r, 1.0, hues[(i + j) % 2] if j == 0 else None, (1.2, 3.4), .04 * i)
        for q in range(4):
            with k.at(turn=q * PI / 2):
                lots(k, (-39, 37, -39.4, -35.2), 84, r, .95)
                lots(k, (-50, 46, -52, -43.4), 54, r, 1)
                for i in range(k.by(3, 2, 0)):
                    x = (-24, 3, 25)[i]
                    k.pipe([(x, -38, 84), (x, -38, 100 + 5 * i), (x * .7, -20, 118 + 4 * i)], 2.6 - .3 * i, k.by(9, 5, 4), (SHELL, STONE, HULL, SHELL)[(i + q) % 4])
        for i, (x, y) in enumerate(((-28, 27), (30, -28), (-27, -29))):
            vat(k, x, y, 5.2, 112, 13 - 2 * i, r, (SHELL, HULL, PLATES)[i], 1)
        ads(k, [(42, -20, 0, 62), (-42, 18, PI, 60), (-14, 42, PI / 2, 64), (22, -40, -PI / 2, 60)], r, (RED, ACID), (5, 6), (42, 46))
        with k.wall((-18, -36), (14, -36)):
            screen(k, 4, 28, 88, 106, 2.0, 1, frame=.9)
        for i in range(k.by(4, 2, 0)):
            k.pipe([(-46 + 5 * i, -44, 62), (-46 + 5 * i, -53.8, 62), (-46 + 5 * i, -53.8, 4)], 1.0, k.by(7, 4, 3), (HULL, SHELL, TRIM, SHELL)[i])


def bell(k, x, y, z, q):
    """A bell, its mouth at z, q metres in radius."""
    k.lathe([(q * .86, z + .1), (q, z), (q * .72, z + q * .7), (q * .56, z + q * 1.35), (q * .3, z + q * 1.75), (0, z + q * 1.85)], k.by(16, 8, 5), [TRIM, SHELL], (x, y))
    k.lathe([(0, z - q * .22), (q * .22, z), (0, z + q * .3)], 6, LAMP, (x, y))
    stand(k, x - .3, x + .3, y - .3, y + .3, z + q * 1.7, z + q * 2.6, TRIM)


def campanile(k, p, s):
    """The voice of those who own it: four piers and black glass between them, drawn in at every stage, one line of light
    up each side; high over the racks an open room with three bells, over that a lantern, a needle."""
    r, t = random.Random(s * 103 + 59), 380.0
    hue = CYAN
    o = facet(rect(-37, 37, -37, 37), 7)[0] if not k.far else rect(-37, 37, -37, 37)
    stages = ((58, 142, 19, 17.6), (142, 208, 16, 15), (208, 252, 13.8, 13.2))
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], DECK, TRIM)
        for z0, z1, a, b in stages:
            w = k.by(1.5, 1.2, 0)
            k.loft([(square(0, 0, 2 * (a - w)), z0 - 6), (square(0, 0, 2 * (b - w)), z1)], WATER, ROOF, TRIM)
    with laid(k):
        for q, z, wall in ((29, 70, PLATES), (24, 80, WATER)):
            o = facet(square(0, 0, 2 * q), 4)[0] if not k.far else square(0, 0, 2 * q)
            k.loft([(o, z - 13), (o, z)], wall, DECK, TRIM)
            less(k, -2)
            for a, b in sides(o) if not k.far else ():
                line(k, a, b, z - 1.2, hue)
        if k.far:
            k.box(-12.4, 12.4, -12.4, 12.4, 251, 284, BANDS, TRIM)
            k.loft([(square(0, 0, 17), 283), (square(0, 0, 13), 318)], PLATES, TRIM)
            k.loft([(square(0, 0, 10), 317), ([(0, 0)], 379)], TRIM)
            return
        for z0, z1, a, b in stages:
            for t_ in range(4):
                with k.at(turn=t_ * PI / 2):
                    # A pier at the corner, its edges planed; between them mullions, a line of light in the middle slot.
                    w0, w1 = a * .30, b * .30
                    k.loft([([(-a, -a + w0), (-a, -a + 1), (-a + 1, -a), (-a + w0, -a), (-a + w0, -a + w0)], z0 - 1), ([(-b, -b + w1), (-b, -b + 1), (-b + 1, -b), (-b + w1, -b), (-b + w1, -b + w1)], z1 - .4)], PLATES, TRIM, TRIM)
                    for u in ((-.42, -.21, .21, .42) if k.near else ()):
                        k.bar((u * a, -a + 1.0, z0 - 1), (u * b, -b + 1.0, z1), .5, 1.6, TRIM)
                        less(k, 0, 1)
                    for u in (-1, 1):
                        k.bar((u * a * .07, -a + .7, z0 - 1), (u * b * .07, -b + .7, z1), k.by(.7, .9, 1), 2.0, STONE)
                        less(k, 0, 1)
                    tube(k, (0, -a + 1.0, z0), (0, -b + 1.0, z1 - 1), k.by(.32, .5, .7), hue)
                    if k.near:
                        n = round((z1 - z0) / 16.5)
                        for i in range(1, n):
                            z = lerp(z0, z1, i / n)
                            e = lerp(a, b, i / n)
                            k.box(-e * .7, e * .7, -e + .3, -e + 1.4, z - .5, z + .6, TRIM)
                            less(k, 0, 4)
                        for i in range(1, round((z1 - z0) / 5.5)):
                            z = z0 + 5.5 * i
                            e = lerp(a, b, (z - z0) / (z1 - z0))
                            for u in (-1, 1):
                                k.box(*sorted((u * e * .1, u * e * .68)), -e + .9, -e + 1.6, z - .15, z + .15, TRIM)
                                less(k, 0, 4)
                        for i in range(11):
                            # What the ledge rests on.
                            u = lerp(-b + .8, b - .8, i / 10)
                            k.bar((u, -b - .0, z1 - 6), (u, -b - .9, z1 - 1.6), .5, .9, STONE)
                            less(k, 0, 1)
                        for i in range(round((z1 - z0) / 5.5)):
                            # The slits of the stair.
                            z = z0 + 5.5 * i + 1
                            e = lerp(a, b, (z - z0) / (z1 - z0))
                            pane(k, (-e * .87, -e - .05, z), (.7, 0, 0), (0, 0, 2.6), STALL, i, (1, 2))
            # The ledge each stage ends in.
            k.loft([(square(0, 0, 2 * b), z1 - 3), (square(0, 0, 2 * b + 2.2), z1 - 1.2), (square(0, 0, 2 * b + 2.2), z1 + .4), (square(0, 0, 2 * b + .6), z1 + 1.4)], [TRIM, STONE, STONE], DECK, TRIM)
            for c, d in sides(square(0, 0, 2 * b + 2.4)):
                tube(k, (*c, z1 - .4), (*d, z1 - .4), k.by(.16, .3, .5), hue)
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if k.near else ():
                k.lathe([(1.0, z1 + 1.3), (.8, z1 + 4), (1.1, z1 + 4.4), (0, z1 + 9)], 6, [PLATES, TRIM, STONE], (u * (b - .6), v * (b - .6)), flags=(0,))
        # The room of the bells.
        z0, z1, a = 253, 283, 12.4
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.loft([(square(u * (a - 1.9), v * (a - 1.9), 3.8), z0), (square(u * (a - 2.2), v * (a - 2.2), 3.4), z1)], PLATES, TRIM, TRIM)
        for q in range(4):
            with k.at(turn=q * PI / 2):
                for u in (-3.2, 3.2):
                    k.box(u - .5, u + .5, -a + .5, -a + 1.7, z0, z1 - 4, STONE)
                    less(k, 0, 1)
                for i, (u, v, w) in enumerate(((-6.6, -3.4, 0), (-2.4, 2.4, 0), (3.4, 6.6, 0))):
                    m = k.by(6, 3, 1)
                    g = (v - u) / 2 + .3
                    arc = [((u + v) / 2 + g * math.cos(PI * i_ / m), -a + 1.1, z1 - 6 + 3.6 * math.sin(PI * i_ / m)) for i_ in range(m + 1)]
                    for c, d in zip(arc, arc[1:]):
                        k.bar(c, d, 1.0, .7, STONE)
                        less(k, 0, 1)
                k.box(-a + 3, a - 3, -a + .4, -a + 1.8, z1 - 2.4, z1, PLATES)
                for i in range(15 if k.near else 0):
                    u = lerp(-a + 4, a - 4, i / 14)
                    k.box(u - .1, u + .1, -a + .6, -a + .8, z0 + 1.4, z0 + 3.4, TRIM)
                    less(k, 0, 1)
                    k.box(u - .3, u + .3, -a - .9, -a + .1, z1 - 1.2, z1 - .1, STONE)
                    less(k, 0)
                k.box(-a + 3, a - 3, -a + .5, -a + .9, z0 + .2, z0 + 1.6, TRIM)
                tube(k, (-a + 3.8, -a + .2, z1 - 1.6), (a - 3.8, -a + .2, z1 - 1.6), k.by(.2, .4, .6), hue)
        k.box(-3.6, 3.6, -3.6, 3.6, z0 - 1, z0 + 1.2, LAMP)
        for x, y, z, q in ((0, 0, 262, 4.6), (-5.6, 4.6, 270, 2.6), (5.6, -4.4, 272, 2.1)):
            bell(k, x, y, z, q)
        for y in (-4.4, 0, 4.6):
            k.box(-a + 2, a - 2, y - .5, y + .5, 275.5, 276.8, TRIM)
        k.loft([(square(0, 0, 2 * a), z1 - .1), (square(0, 0, 2 * a + 1.6), z1 + 1.6), (square(0, 0, 2 * a + 1.6), z1 + 2.8), (square(0, 0, 18), z1 + 8)], [TRIM, STONE, PLATES], PLATES, TRIM)
        # The lantern, the needle.
        n = 8
        k.lathe([(8.4, 290), (8.0, 294), (6.9, 296), (6.4, 314), (7.2, 315), (7.2, 316.4), (4.8, 320), (3.4, 332), (1.4, 352), (0, 379.6)], n, [PLATES, TRIM, BANDS, TRIM, STONE, WATER, WATER, WATER, TRIM], (0, 0), turn=PI / 8, flags=(0,))
        less(k, -1)
        for i, (c, d) in enumerate(zip(ring(0, 0, 7.4, n, PI / 8), ring(0, 0, 6.9, n, PI / 8))):
            k.bar((*c, 294), (*d, 316), .8, .8, STONE)
            less(k, 0, 1)
            if k.near:
                tube(k, (4.9 * math.cos(TAU * i / 8 + PI / 8), 4.9 * math.sin(TAU * i / 8 + PI / 8), 320.2), (3.5 * math.cos(TAU * i / 8 + PI / 8), 3.5 * math.sin(TAU * i / 8 + PI / 8), 332), .12, hue)
        for z, q in ((317, 7.3), (333, 3.6), (353, 1.7)):
            for c, d in sides(ring(0, 0, q, n, PI / 8)):
                tube(k, (*c, z), (*d, z), k.by(.18, .3, .4), hue)
        # Its foot among the roofs: steps on four sides, black fins, the flats under all that.
        for q in range(4):
            with k.at(turn=q * PI / 2):
                for i in range(k.by(9, 3, 0)):
                    m = k.by(9, 3, 1)
                    stand(k, -7 + .02 * i, 7 - .02 * i, -36 + 7 * i / m, -28.8 + .01 * i, 58, 58 + 12 * (i + 1) / m, PLATES, DECK)
                    less(k, 3)
                for u in (-1, 1):
                    k.loft([(rect(*sorted((u * 9.5, u * 12.5)), -33, -23), 58), (rect(*sorted((u * 9.9, u * 12.1)), -27, -18.6), 100)], WATER, TRIM, TRIM)
                    tube(k, (u * 8, -35.8, 58.4), (u * 8, -28.9, 70.6), k.by(.16, .3, .4), hue)
                    lots(k, (*sorted((u * 15, u * 35)), -36.5, -30.5), 58, r, 1)
                if k.near:
                    for i in range(3):
                        face(k, (-30, -37.1), (30, -37.1), 14 + 14 * i, 27 + 14 * i, r, 1.8, (MAG, ACID)[q % 2] if i == 2 else None, (.9, 2.4))
        ads(k, [(37, 22, 0, 14), (-37, -22, PI, 16)], r, (MAG, ACID), (2.0, 2.5), (28, 34))


# ---- The mountain ----

def ruche(k, p, s):
    """The mountain: a hundred houses back to back, higher and higher to a ridge that is not in the middle, every roof the
    yard of the house over it. Two ravines go up into it, lit to their ends, bridges across; what is green grows here on
    ledges."""
    r, t = random.Random(s * 107 + 60), 290.0
    hues = (MAG, CYAN)
    o = facet(rect(-114, 114, -114, 114), 16)[0] if not k.far else rect(-114, 114, -114, 114)
    foot_, top = 66, (14, 10)
    own = random.Random(s * 3 + 60)
    gorges = (((-120, -46), (-74, -34), (-40, -30), (-22, -12)), ((62, 122), (52, 82), (56, 50), (36, 32)))

    def deep(x, y):
        """How near the bed of a ravine: 0 in it, 1 clear of it."""
        best = 99.0
        for way in gorges:
            for i, ((ax, ay), (bx, by)) in enumerate(zip(way, way[1:])):
                u = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
                best = min(best, math.hypot(x - ax - u * (bx - ax), y - ay - u * (by - ay)) + 3 * (i + u))
        return min(1.0, max(0.0, (best - 5) / 13))

    def high(x, y):
        a, b = (x - top[0]) / (117 + top[0] * (1 if x < top[0] else -1)), (y - top[1]) / (117 + top[1] * (1 if y < top[1] else -1))
        d = (abs(a) ** 2.6 + abs(b) ** 2.6) ** (1 / 2.6)
        ridge = 1 - .16 * math.sin(3 * math.atan2(b, a) + 1.1) * d
        return foot_ + 200 * max(0, 1 - (d * ridge) ** 1.45)
    m = k.by(11, 11, 5)
    cuts = [lerp(-112, 112, j / m) + (own.uniform(-3, 3) if 0 < j < m else 0) for j in range(m + 1)]
    cells = []
    for j in range(m):
        slip = own.uniform(-6, 6) if m > 4 else 0
        xs = [lerp(-112, 112, i / m) + (slip + own.uniform(-3.4, 3.4) if 0 < i < m else 0) for i in range(m + 1)]
        for a, b in zip(xs, xs[1:]):
            x, y = (a + b) / 2, (cuts[j] + cuts[j + 1]) / 2
            z = high(x, y)
            if m > 4:
                z = lerp(min(z, foot_ + 2), z + own.uniform(-10, 12), deep(x, y))
            else:
                z += 8
            z = foot_ + 4 * round((min(z, 268) - foot_) / 4) + own.choice((0, 0, .5, 1.1))
            cells.append((a, b, cuts[j], cuts[j + 1], z))
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, foot_ - 4)], [UNDER, PIERS], DECK, TRIM)
    at = lambda x, y: next((q[4] for q in cells if q[0] <= x < q[1] and q[2] <= y < q[3]), foot_ - 4)
    with laid(k):
        k.grows = HULL
        for i, (x0, x1, y0, y1, z) in enumerate(cells):
            wall = (STONE, PIERS, STONE, PLATES, STONE, BANDS, PIERS)[(i * 5 + i // 11) % 7]
            if z < (foot_ + 1 if not k.far else 88):
                continue
            stand(k, x0, x1, y0, y1, foot_ - 4, z, wall, ROOF if not k.far else (ROOF, PLATES, DECK, STONE, MACHINE)[i * 3 % 5])
            if k.far:
                continue
            free = [False] * 4
            for q, (a, b, (u, v)) in enumerate((((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0)))):
                near = [at(lerp(a[0], b[0], f) + u * 4, lerp(a[1], b[1], f) + v * 4) for f in (.2, .8)]
                lo = min(near)
                free[q] = max(near) < z - 3
                if z - lo < 6:
                    continue
                # Storeys that look out over the roofs below, two or three houses to a cliff.
                n = max(1, round((z - lo) / 22))
                for j in range(n):
                    h0, h1 = lerp(lo, z, j / n) + .4, lerp(lo, z, (j + 1) / n) - .6
                    face(k, a, b, h0, h1, r, .42, hues[(i + q) % 2] if (i * 3 + q + j) % 9 == 0 else None, (1.6, 4.6), .05 * (q + i % 3))
            if not k.near:
                if (i * 7 + i // 11) % 5 in (0, 3):
                    stand(k, x0 + 1.4, x1 - 1.4, y0 + 1.4, y1 - 1.4, z, z + 1.6, HULL, HULL)
                elif i % 3 == 0:
                    stand(k, lerp(x0, x1, .15), lerp(x0, x1, .7), lerp(y0, y1, .2), lerp(y0, y1, .6), z, z + 5, r.choice((STONE, MACHINE, SHELL)), r.choice(PAINTS))
                continue
            # The roof: a parapet where it is open, a garden, huts, tanks.
            for q, w in enumerate(((x0, x1, y0, y0 + .4), (x1 - .4, x1, y0 + .4, y1 - .4), (x0, x1, y1 - .4, y1), (x0, x0 + .4, y0 + .4, y1 - .4))):
                if free[q]:
                    stand(k, *w, z, z + 1.1, PLATES, TRIM)
            a, b, c, d = x0 + 1.4, x1 - 1.4, y0 + 1.4, y1 - 1.4
            what = (i * 7 + i // 11) % 5
            if what in (0, 3):
                # Earth between boards, trees in it, some of it hanging over.
                stand(k, a, b, c, d, z, z + .9, PLATES, HULL)
                for j in range(3):
                    g = r.uniform(2.5, 3.7)
                    lump(k, lerp(a + 2, b - 2, (j + r.uniform(.2, .8)) / 3), lerp(c + 2, d - 2, r.random()), z + .7, z + .8 + g * r.uniform(1.6, 2.3), g, 5, r)
                for q in range(4):
                    if free[q] and r.random() < .7:
                        w = ((a, b, y0 - .5, y0 + .5), (x1 - .5, x1 + .5, c, d), (a, b, y1 - .5, y1 + .5), (x0 - .5, x0 + .5, c, d))[q]
                        stand(k, *w, z - r.uniform(2, 7), z + 1.7, HULL, HULL)
            else:
                lots(k, (a, b, c, lerp(c, d, .46)), z, r, .8)
                if i % 2:
                    lots(k, (a, b, lerp(c, d, .54), d), z, r, .8)
        if k.far:
            stand(k, -112, 112, -112, 112, foot_ - 4, 82, PIERS, ROOF)
            return
        # The ravines: bridges people live on, lamps in strings, a line of light along the bed.
        for w, way in enumerate(gorges):
            for i, (a, b) in enumerate(zip(way, way[1:])):
                a, b = [(max(-113, min(113, x)), max(-113, min(113, y))) for x, y in (a, b)]
                l = math.dist(a, b)
                n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
                tube(k, (*a, foot_ + 1.2), (*b, foot_ + 1.2), k.by(.3, .5, .6), hues[w])
                for j in range(k.by(2, 1, 0)):
                    c = (lerp(a[0], b[0], (j + .5) / 2), lerp(a[1], b[1], (j + .5) / 2))
                    u, v = [(c[0] + e * n[0] * 15, c[1] + e * n[1] * 15) for e in (-1, 1)]
                    z = min(at(*u), at(*v)) - r.uniform(5, 9)
                    if z > foot_ + 6:
                        with k.at(*u, 0, math.atan2(v[1] - u[1], v[0] - u[0])):
                            k.box(0, 30, -2.6, 2.6, z, z + 4.1, (STONE, BANDS)[j % 2], r.choice(PAINTS))
                            tube(k, (0, -2.8, z - .3), (30, -2.8, z - .3), k.by(.18, .3, .4), hues[1 - w])
                    if k.near and j:
                        lanterns(k, (*u, foot_ + 15), (*v, foot_ + 14), 2.5, 5, .45)
        # Mains up the slopes; pylons that come out of the roofs; what stands on the summit.
        for i, (x, y) in enumerate(((-58, 44), (70, -40), (-20, -72), (84, 66), (-88, -88), (-84, 90), (20, 84))):
            z = at(x, y)
            pylon(k, x, y, 6.4, z - 1, z + (26, 20, 30, 18, 22, 16, 24)[i], r, hues[i % 2])
        x, y = max(cells, key=lambda q: q[4])[:4:2]
        z = max(q[4] for q in cells)
        pylon(k, x + 8, y + 9, 8, z - 1, z + 12, r, CYAN)
        ads(k, [(114, -20, 0, 26), (-114, 50, PI, 30), (-40, -114, -PI / 2, 24), (40, 114, PI / 2, 24)], r, (MAG, ACID), (4.4, 5.2), (42, 56))
        for q, (x, w) in enumerate(((66, 26), (-20, 24))):
            y = min(c[2] for c in cells if c[0] <= x < c[1] and c[4] > foot_ + 62)
            with k.wall((x - w / 2, y - 4.6), (x + w / 2, y - 4.6)):
                z = at(x, y + 3)
                screen(k, 0, w, z - 24, z - 5, .5, (0, 4)[q], frame=.9)
        # The cliff over the streets, all round.
        for i, (a, b) in enumerate(sides(o)):
            if k.near and math.dist(a, b) > 40:
                for lo in (22, 42):
                    face(k, a, b, lo, lo + 18, r, .42, hues[i // 2 % 2] if lo > 40 else None, (1.2, 3), .05 * (i % 3))


# ---- The seat of power ----

def openly(k, v, f):
    """Faces as they are said: which way they look is not to be guessed from a body they do not close."""
    k.put(v, f)
    k.heaps[k.into][-1].f = list(f)


def beam(k, o, i, z0, z1, mat, top=DECK):
    """A beam all round, between two outlines."""
    n = len(o)
    v = [(x, y, z) for z in (z0, z1) for p in (o, i) for x, y in p]
    f = []
    for a in range(n):
        b = (a + 1) % n
        f += [((a, b, 2 * n + b, 2 * n + a), mat, 0, None), ((n + b, n + a, 3 * n + a, 3 * n + b), mat, 0, None), ((2 * n + a, 2 * n + b, 3 * n + b, 3 * n + a), top, 0, None), ((b, a, n + a, n + b), TRIM, 0, None)]
    k.put(v, f)


def rows(k, a, b, n, w, deep, z0, z1, mat, lit_=None, lean=0.0):
    """Blades of black glass or stone side by side from a to b, the light between them; `deep` outwards."""
    l = math.dist(a, b)
    with k.wall(a, b), k.upright():
        for i in range(n + 1):
            x = lerp(w / 2, l - w / 2, i / n)
            k.loft([(rect(x - w / 2, x + w / 2, -deep, .2), z0), (rect(x - w / 2, x + w / 2, -deep + lean, .2), z1)], mat, TRIM, TRIM)
            less(k, -2, 2)
            if lit_ is not None and i < n and (k.near or i % 2 == 0):
                tube(k, (x + l / n / 2, -.3, z0 + 1), (x + l / n / 2, -.3, z1 - 2), k.by(.16, .3, .5), lit_)


def palais(k, p, s):
    """The house from which it is all owned. Nothing in the racks is straight but this: terrace over terrace of dark stone,
    the left the mirror of the right, a stair as wide as a street between two sheets of black water, colonnades of black
    glass; in the middle the drum and the dome, one ring of light on its brow."""
    r, t = random.Random(s * 109 + 61), 190.0
    hue, m = CYAN, (-1, 1)
    steps = ((-174, 174, -174, 174, 58, 14), (-150, 150, -88, 164, 70, 12), (-116, 116, -58, 150, 84, 9), (-74, 74, -34, 126, 98, 7))
    with k.heap("body"):
        o = facet(rect(-174, 174, -174, 174), 14)[0] if not k.far else rect(-174, 174, -174, 174)
        k.loft([(o, -.35 * t), (o, 0), (o, 58)], [UNDER, PIERS], DECK, TRIM)
        for (x0, x1, y0, y1, z, c), low in zip(steps[1:], (50, 60, 74)):
            o = facet(rect(x0, x1, y0, y1), c)[0] if not k.far else rect(x0, x1, y0, y1)
            k.loft([(o, low), (o, z)], PLATES, DECK, TRIM)
        k.box(-58, 58, -8, 102, 90, 126, BANDS, ROOF)
    with laid(k):
        c = (0, 47)
        q, n = 43, k.by(36, 20, 10)
        # The drum and the dome.
        dome_ = [(q * math.cos(PI / 2 * i / k.by(8, 5, 3)), 142 + 33 * math.sin(PI / 2 * i / k.by(8, 5, 3))) for i in range(k.by(8, 5, 3))]
        k.lathe([(q + 4, 125.6), (q + 4, 129), (q, 129), (q, 142)] + dome_[1:] + [(0, 175)], n, [PLATES, DECK, BANDS] + [PLATES] * 12, c, flags=(0, 0, 0, 1))
        for x in m:
            if k.far:
                stand(k, *sorted((x * 84, x * 140)), 4, 126, 69, 112, PIERS, ROOF)
                stand(k, *sorted((x * 60, x * 72)), -30, -18, 97, 138, WATER, TRIM)
                stand(k, *sorted((x * 60, x * 72)), 108, 120, 97, 138, WATER, TRIM)
                skin(k, rect(*sorted((x * 26, x * 78)), -164, -100), 58.6, WATER)
                stand(k, *sorted((x * 156, x * 168)), -168, -156, 57, 96, WATER, TRIM)
        if k.far:
            k.lathe([(6, 172), (0, 189.5)], 4, TRIM, c)
            stand(k, -20, 20, -122, -40, 57, 76, STONE, DECK)
            return
        for a, b in sides(ring(*c, q + 4.3, n)):
            line(k, a, b, 127.4, hue)
        for a, b in sides(ring(*c, q + .4, n)):
            tube(k, (*a, 142.2), (*b, 142.2), k.by(.5, .7, .9), hue)
        for i in range(k.by(36, 18, 0)):
            with k.at(*c, 0, TAU * (i + .5) / k.by(36, 18, 1)):
                k.box(q - .3, q + 2.6, -.7, .7, 129, 141.6, WATER, TRIM)
                less(k, 0)
                if i % 3 == 0:
                    e = k.by(7, 4, 1)
                    for j in range(e):
                        u, v = [(q * math.cos(PI / 2 * g) + .3, 142 + 33 * math.sin(PI / 2 * g) + .3) for g in (.9 * j / e, .9 * (j + 1) / e)]
                        k.bar((u[0], 0, u[1]), (v[0], 0, v[1]), 1.3, .9, TRIM if i % 2 else STONE)
                        less(k, 0, 1)
        k.lathe([(8.2, 173), (8.2, 175.4), (6.2, 175.4), (5.6, 181), (6.4, 181.6), (3, 184), (0, 189.8)], k.by(12, 8, 5), [STONE, DECK, LAMP, TRIM, STONE, TRIM], c, flags=(0,))
        # The great hall: its colonnades, a cornice, the gate.
        hall = rect(-58, 58, -8, 102)
        for i, (a, b) in enumerate(sides(hall)):
            rows(k, a, b, k.by(16, 8, 1), 2.6, 7, 97.6, 121, WATER, hue if i != 0 else ACID, 1.2)
        for z, e, h in ((121, 8.4, 2.2), (123.2, 6.6, 2.9)):
            # (Four beams: the drum comes up through the roof they frame.)
            f = rect(-58 - e, 58 + e, -8 - e, 102 + e)
            beam(k, f, shift(f, [-e - 1] * 4), z, z + h, STONE if z < 122 else PLATES)
            for a, b in sides(f):
                line(k, a, b, z + h * .4, hue, .1) if z < 122 else None
        with k.wall((-9, -8.2), (9, -8.2)):
            pane(k, (0, 98.2, .1), (18, 0, 0), (0, 20, 0), SCREEN, 1, (3, 4))
        # The wings, each with its own court of columns; behind them two lesser blocks.
        for x in m:
            for (a, b, c0, d0, z0, z1, wall) in ((88, 136, 10, 78, 69.5, 104, PIERS), (92, 132, 86, 140, 69.5, 96, STONE)):
                f = rect(*sorted((x * a, x * b)), c0, d0)
                k.loft([(f, z0), (f, z1)], wall, DECK, TRIM)
                less(k, -2)
                for g, (u, v) in enumerate(sides(f)):
                    if g == 0 or (g == 1) == (x > 0) or g == 2:
                        rows(k, u, v, k.by(max(5, round(math.dist(u, v) / 7)), 4, 1), 1.9, 4.6, z0, z1 - 4, STONE, hue, .8)
                e = shift(f, [5.6] * 4)
                for u, v in sides(e):
                    line(k, u, v, z1 - 2, hue, .1)
                k.loft([(e, z1 - 4), (e, z1), (shift(f, [4.6] * 4), z1 + 1.2)], [STONE, STONE], DECK, TRIM)
                stand(k, *sorted((x * (a + 9), x * (b - 9))), c0 + 10, d0 - 10, z1 + 1.2, z1 + 6.5, BANDS, ROOF)
                f = rect(*sorted((x * (a + 9), x * (b - 9))), c0 + 10, d0 - 10)
                rows(k, f[0], f[1], k.by(6, 3, 1), 1.0, 1.6, z1 + 1.2, z1 + 6.5, TRIM)
            # The four black blades about the dome.
            for y in (-21, 113):
                f = square(x * 66, y, 12)
                k.loft([(f, 97.6), (about(f, (x * 66, y), .74), 146), ([(x * 69, y + (4 if y > 0 else -4))], 156)], WATER, WATER, TRIM)
                less(k, -1)
                for (u, v), (u1, v1) in list(zip(shift(f, [.25] * 4), about(shift(f, [.25] * 4), (x * 66, y), .74)))[::2]:
                    tube(k, (u, v, 98), (u1, v1, 146), k.by(.24, .4, .6), hue)
            # Along the terraces: walls, lamps, the ramps for carriages.
            for (x0, x1, y0, y1, z, _), n_ in zip(steps, (0, 11, 9, 7)):
                if n_:
                    for i in range(k.by(n_, 4, 0)):
                        y = lerp(y0 + 12, y1 - 12, i / (k.by(n_, 4, 2) - 1))
                        k.box(x * x1 - .6, x * x1 + .6, y - 2.2, y + 2.2, z - 11, z + 2.4, STONE)
                        if k.near:
                            stand(k, x * x1 - .5, x * x1 + .5, y - .5, y + .5, z + 2.4, z + 3.6, LAMP)
                    for i in range(k.by(max(3, n_ - 4), 2, 0)):
                        u = lerp(30, x1 - 12, i / max(1, k.by(max(3, n_ - 4), 2, 2) - 1))
                        k.box(x * u - 2.2, x * u + 2.2, y0 - .6, y0 + .6, z - 11, z + 2.4, STONE)
                        if k.near:
                            stand(k, x * u - .5, x * u + .5, y0 - .5, y0 + .5, z + 2.4, z + 3.6, LAMP)
            for (ya, yb), za, zb, u in (((-150, -88), 58, 70, 134), ((-86, -58), 70, 84, 100), ((-57, -34), 84, 98, 62)):
                k.bar((x * u, ya, za - .4), (x * u, yb + 4, zb - .3), 9, .8, PLATES, DECK)
                for e in (-4.7, 4.7):
                    tube(k, (x * u + e, ya, za + .5), (x * u + e, yb + 4, zb + .6), k.by(.14, .3, .4), hue)
            # The forecourt: a sheet of black water, masts of light in a row on both sides of it, a gatehouse.
            f = rect(*sorted((x * 27, x * 78)), -164, -98)
            sheet(k, f, 58.35, WATER)
            kerb(k, f, 58, 1.0, 1.2, STONE)
            for i in range(k.by(9, 4, 0)):
                y = lerp(-162, -100, i / k.by(8, 3, 1))
                for u in (23.6, 84):
                    k.loft([(square(x * u, y, 1.5), 58), (square(x * u, y, .7), 76)], TRIM, TRIM, TRIM)
                    tube(k, (x * (u - .9 if u < 50 else u + .9), y, 60), (x * (u - .9 if u < 50 else u + .9), y, 75), k.by(.13, .3, .4), hue)
            f = square(x * 161, -161, 16)
            for z0, g, z1 in ((58, 1, 78), (78, .8, 96), (96, .58, 110)):
                e = about(f, (x * 161, -161), g)
                k.loft([(e, z0 - .1), (e, z1)], WATER if g < 1 else PLATES, DECK, TRIM)
                less(k, -2)
                for u, v in sides(e):
                    line(k, u, v, z1 - 1.4, hue)
            # The guard's houses along the flank, all alike.
            for i in range(k.by(9, 4, 0)):
                y = lerp(-128, 150, i / k.by(8, 3, 1))
                stand(k, *sorted((x * 157, x * 170)), y - 10, y + 10, 58, 66, STONE, DECK)
                stand(k, *sorted((x * 159, x * 168)), y - 7, y + 7, 66, 70.5, BANDS, ROOF)
                if k.near:
                    f = rect(*sorted((x * 157, x * 170)), y - 10, y + 10)
                    rows(k, *(sides(f)[1 if x < 0 else 3]), 5, 1, 1.4, 58, 65, TRIM, hue)
        # The stair, flight over flight, up to the gate.
        w = 21
        for ya, yb, za, zb in ((-122, -88, 58, 70.01), (-84, -58, 70, 84.01), (-54, -34, 84, 98.01)):
            flight(k, (0, ya), (0, yb), 2 * w, za, zb, k.by(12, 5, 2), DECK)
            for x in m:
                k.loft([(rect(*sorted((x * (w + .1), x * (w + 3.4))), ya - 3, yb + 1), za - .2), (rect(*sorted((x * (w + .1), x * (w + 3.4))), yb - 9, yb + 1), zb + 2)], STONE, STONE, TRIM)
                stand(k, *sorted((x * (w + .2), x * (w + 3.3))), ya - 6, ya - 2.6, za, za + 5, PLATES, LAMP)
        for i in range(k.by(7, 3, 0)):
            strip(k, (0, -170 + 7 * i), (0, -166 + 7 * i), 1.6, 58.14, STONE, hue)
        # The rail of light round each terrace; under it all, the people.
        for (x0, x1, y0, y1, z, cut) in steps:
            for a, b in sides(facet(rect(x0, x1, y0, y1), cut)[0]):
                line(k, a, b, z - 1.5, hue, .15)
        o = facet(rect(-174, 174, -174, 174), 14)[0]
        for i, (a, b) in enumerate(sides(o)):
            if k.near and math.dist(a, b) > 50:
                for lo, much in ((8, 1.0), (32, 1.1)):
                    face(k, a, b, lo, lo + 20, r, much, None, (1.4, 3.6), .05 * (i % 3))
        # The floors: bands of pale stone, square to it all; pilasters on every wall that holds a terrace.
        for x0, x1, y0, y1, z, _ in steps if k.near else ():
            for i in range(1, 7):
                for x in m:
                    u = x * lerp(24, x1, i / 7)
                    strip(k, (u, y0 + 3), (u, y0 + (68 if z < 60 else 22)), 1.1, z + .12, STONE)
            for i in range(3):
                y = y0 + 5 + 7 * i
                for x in m:
                    strip(k, (x * 26, y), (x * (x1 - 8), y), .9, z + .24, STONE) if y > -96 or i == 0 else None
            for i in range(29 if z > 60 else 0):
                u = lerp(y0 + 14, y1 - 14, i / 28)
                for x in m:
                    k.box(*sorted((x * (x1 - .3), x * (x1 + .8))), u - .7, u + .7, z - 11, z - 2.2, TRIM)
                    less(k, 0)
        # Behind: the plant that keeps it cool, in a row, as straight as the rest.
        for i in range(k.by(11, 5, 0)):
            x = lerp(-100, 100, i / k.by(10, 4, 1))
            stand(k, x - 7, x + 7, 153.5, 162, 70, 75, MACHINE, TRIM)
            if k.near:
                k.lathe([(3.2, 74.9), (2.9, 76.6), (0, 75.8)], 10, [STONE, TRIM], (x, 157.7))
                less(k, -1)


def arene(k, p, s):
    """The pit: an oval of steps where eighty thousand look down on a floor of light; over the highest of them a torn ring
    of awnings on cables, six masts that lean in with the lamps, a drum of screens hung in the middle."""
    r, t = random.Random(s * 113 + 62), 95.0
    hues, f = (MAG, CYAN), .82
    n = k.by(64, 32, 12)
    rim = lambda q, e=0.0: ring(0, 0, q, n, e)
    oval_ = lambda q, m, e=0.0: [(x, y * f) for x, y in ring(0, 0, q, m, e)]
    with k.heap("body"):
        prof = [(74, -.35 * t), (152, -.35 * t), (152, 0), (152, 46), (143, 46), (147, 70), (141, 72), (104, 47), (100, 47), (74, 31)]
        if k.far:
            prof = [(74, -.35 * t), (152, -.35 * t), (152, 0), (152, 46), (147, 71), (141, 71), (74, 31)]
        k.hoop(prof, n, [UNDER, UNDER, PIERS, DECK, PLATES, ROOF, STONE, DECK, STONE, UNDER] if not k.far else [UNDER, UNDER, PIERS, PLATES, SHELL, STONE, UNDER], squash=f)
    with laid(k):
        # The floor: a wet deck, a track round it, the ring in the middle.
        sheet(k, oval_(76, n), 26, DECK)
        a, b = oval_(66, n), oval_(48, n)
        band(k, a, b, 26.15, SHELL)
        for u, v, w in ((66.6, 66, MAG), (57.2, 56.8, CYAN), (48, 47.4, MAG))[:k.by(3, 3, 0)]:
            band(k, oval_(u, n), oval_(v, n), 26.3, None, w)
        if k.far:
            sheet(k, oval_(15, 6), 26.6, HULL)
            g = random.Random(s + 141)
            for i in range(16):
                if i % 8 != 5:
                    u, v = TAU * (i + .04) / 16, TAU * (i + .96) / 16
                    o = [(q * math.cos(e), q * math.sin(e) * f) for q, e in ((116, u), (153, u), (153, v), (116, v))]
                    skin(k, o, [74, 80, 80, 74], g.choice((SHELL, PLATES, HULL, STONE, SHELL)))
            for i in range(6):
                e = TAU * (i + .5) / 6
                k.loft([(ring(147 * math.cos(e), 147 * f * math.sin(e), q, 3, e), z) for q, z in ((4, 45), (3, 94))], TRIM, STONE)
                less(k, -2)
            return
        for i in range(k.by(20, 8, 0)):
            e, d = TAU * i / 20, TAU * (i + .35) / 20
            strip(k, (57 * math.cos(e), 57 * f * math.sin(e)), (57 * math.cos(d), 57 * f * math.sin(d)), .7, 26.32, STONE)
        k.lathe([(17, 25.9), (17, 28.4), (16, 28.4), (0, 28.4)], k.by(24, 12, 6), [MACHINE, TRIM, DECK], flags=(0,))
        for q, w in ((17.2, CYAN), (13, MAG)):
            for a, b in sides(ring(0, 0, q, k.by(24, 12, 6))):
                tube(k, (*a, 28.5), (*b, 28.5), k.by(.16, .3, .4), w)
        # The steps, in two tiers and sixteen wedges, each painted by those who sit there.
        m, wedge = 16, (SHELL, HULL, STONE, PLATES, SHELL, STONE, HULL, MACHINE)
        for i in range(m):
            e0, e1 = TAU * (i + .05) / m, TAU * (i + .95) / m
            for q0, z0, q1, z1, some, mat in ((75.5, 32, 100, 47.4, k.by(6, 2, 0), wedge[i % 8]), (105, 48, 140.5, 72, k.by(9, 3, 0), wedge[(i * 3 + 1) % 8])):
                c = k.by(4, 2, 1)
                for j in range(some):
                    u, v = lerp(q0, q1, j / some), lerp(q0, q1, (j + 1) / some)
                    lo, hi = lerp(z0, z1, j / some), lerp(z0, z1, (j + 1) / some)
                    pts = [(q * math.cos(lerp(e0, e1, g / c)), q * f * math.sin(lerp(e0, e1, g / c)), z) for q, z in ((u, lo - .6), (u, hi), (v, hi)) for g in range(c + 1)]
                    own = mat if (i * 5 + j * 3) % 7 else TRIM
                    faces = []
                    for g in range(c):
                        for w in (0, 1):
                            a_, b_ = w * (c + 1) + g, (w + 1) * (c + 1) + g
                            faces.append(((a_ + 1, a_, b_, b_ + 1), PLATES if w == 0 else own, 0, None))
                    openly(k, pts, faces)
                if k.near and i % 2 == 0:
                    # The mouth of a stair, alight.
                    e = (e0 + e1) / 2
                    q = lerp(q0, q1, .42)
                    with k.at(q * math.cos(e), q * f * math.sin(e), lerp(z0, z1, .42), math.atan2(f * math.sin(e), math.cos(e)) + PI / 2):
                        stand(k, -2.4, 2.4, -1.5, 5, -1, 4.6, PLATES, DECK)
                        pane(k, (-1.6, -1.6, .8), (3.2, 0, 0), (0, 0, 2.9), STALL, i, (3.2, 3))
        for q, z, w in ((74.6, 31.8, CYAN), (102.5, 47.5, MAG), (142.4, 72.6, CYAN)):
            for a, b in sides(oval_(q, n)):
                tube(k, (*a, z), (*b, z), k.by(.26, .45, .6), w)
        # The house round it: arcades on the street, shops, ribs, names.
        c = k.by(48, 24, 8)
        o = oval_(145.4, c, PI / c)
        for i, (a, b) in enumerate(sides(o)):
            x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                l = math.dist(a, b)
                k.bar((0, -5.0, 46), (0, -2.2, 73), 1.5, 3.0, TRIM if i % 3 else STONE)
                less(k, 0, 1)
                if k.near:
                    pane(k, (1.6, -.9, 46.2), (l - 3, 0, 0), (0, 0, 3.6), STALL, i % 17, (l - 3, 3.6))
                    awning_ = r.choice((SHELL, HULL, PLATES, STONE))
                    v = [(1.0, -1.0, 51.4), (l - 1, -1.0, 51.4), (l - 1, -4.6, 50.2), (1.0, -4.6, 50.2)]
                    k.put(v, [((3, 2, 1, 0), awning_, 0, None)])
                    pane(k, (l * .2, -1.6, 52.4), (l * .6, 0, 0), (0, 0, 2.2), LETTERS, r.choice((MAG, CYAN, ACID, RED)), (max(3, round(l * .28)), 1)) if i % 2 else None
                    for z in (57, 63.5):
                        k.box(1, l - 1, -2.6, 0, z, z + r.choice((3.4, 4.6)), r.choice((STONE, BANDS, PIERS, MACHINE)), r.choice(PAINTS))
                        less(k, 0, 4)
        # Under it, on the streets: the flats of the quarter, pushed out as everywhere.
        for i, (a, b) in enumerate(sides(oval_(152.1, c))):
            if k.near:
                face(k, a, b, 12, 24, r, .8, None, (1.2, 3), .05 * (i % 3))
                face(k, a, b, 27, 41, r, .8, hues[i % 2] if i % 6 < 2 else None, (1.2, 3), .05 * (i % 3))
        # The awnings: sheets from cable to cable, some gone.
        g = k.by(48, 24, 8)
        for i in range(g):
            u, v = TAU * (i + .03) / g, TAU * (i + .97) / g
            gone = 26 < i * 48 // g < 33 or (i * 48 // g) % 17 == 5
            q0 = 114 + 7 * math.sin(i * 1.3 * 48 / g) * .6
            zz = lambda q: 74.5 + 6.4 * (q - 114) / 38
            if not gone:
                pts = [(q * math.cos(e), q * f * math.sin(e), zz(q) + d) for d in (-.2, 0) for q, e in ((q0, u), (152, u), (152, v), (q0, v))]
                mat = r.choice((SHELL, HULL, PLATES, STONE, SHELL, PLATES, ROOF))
                k.put(pts, [((4, 5, 6, 7), mat, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])
            if k.near or i % 2 == 0:
                e = TAU * i / g
                k.bar((112 * math.cos(e), 112 * f * math.sin(e), zz(112) + .1), (154 * math.cos(e), 154 * f * math.sin(e), zz(154) + .1), .5, .7, TRIM)
                less(k, 0, 1)
                k.bar((146.5 * math.cos(e), 146.5 * f * math.sin(e), 70), (150 * math.cos(e), 150 * f * math.sin(e), zz(150)), .6, .6, TRIM)
                less(k, 0, 1)
        for a, b in sides(oval_(112, g)):
            tube(k, (*a, zz(112)), (*b, zz(112)), k.by(.24, .4, .6), CYAN)
        # The masts, their racks of lamps; the cables that bear the drum of screens.
        for i in range(6):
            e = TAU * (i + .5) / 6
            u, v = math.cos(e), math.sin(e) * f
            for w in (-3.4, 3.4):
                d = (-math.sin(e) * w, math.cos(e) * w)
                k.bar((151 * u + d[0], 151 * v + d[1], 30), (139 * u + d[0] * .3, 139 * v + d[1] * .3, 91), k.by(1.6, 2, 3), k.by(1.6, 2, 3), TRIM)
                less(k, 0, 1)
            for j in range(k.by(6, 2, 0)):
                g_ = (j + 1) / 7
                k.bar((lerp(151, 139, g_) * u - math.sin(e) * 3.4 * (1 - .7 * g_), lerp(151, 139, g_) * v + math.cos(e) * 3.4 * (1 - .7 * g_), lerp(30, 91, g_)), (lerp(151, 139, g_) * u + math.sin(e) * 3.4 * (1 - .7 * g_), lerp(151, 139, g_) * v - math.cos(e) * 3.4 * (1 - .7 * g_), lerp(30, 91, g_)), .7, .7, TRIM)
                less(k, 0, 1)
            with k.at(138 * u, 138 * v, 0, math.atan2(v, u) - PI / 2):
                k.box(-8, 8, -.8, .8, 86, 94.5, TRIM)
                for x in range(k.by(5, 2, 0)):
                    for z in range(k.by(3, 1, 0)):
                        w = 15 / k.by(5, 2, 1)
                        stand(k, -7.5 + w * x + .3, -7.5 + w * (x + 1) - .3, -1.2, -.8, 86.6 + 2.6 * z, 88.6 + 2.6 * z, LAMP)
            cable(k, (138 * u, 138 * v, 90), (13 * u, 13 * v, 66), 5, .22, k.by(8, 4, 2))
        for i in range(k.by(8, 8, 4)):
            a, b = [(14 * math.cos(TAU * (i + e) / 8), 14 * math.sin(TAU * (i + e) / 8)) for e in (.03, .97)]
            with k.wall(a, b):
                board(k, (0, 53, 0), (math.dist(a, b), 0, 0), (0, 10, 0), SCREEN, (0, 4)[i % 2], (3, 3), .8)
            tube(k, (*a, 52.4), (*b, 52.4), .2, CYAN)
            tube(k, (*a, 63.8), (*b, 63.8), .2, MAG)
        k.lathe([(12.6, 53), (13, 64), (9, 66), (0, 66.4)], 8, [MACHINE, TRIM, PLATES], turn=0, flags=(0,))
        # Ways in: ramps over the streets round it, signs as high as its wall, the town at its foot.
        for i in range(8):
            e = TAU * (i + .25) / 8
            x, y = math.cos(e), math.sin(e) * f
            with k.at(152 * x, 152 * y, 0, math.atan2(y, x)):
                for u in (-1, 1):
                    k.bar((3.0, u * 24, 24), (3.0, u * 4, 46), 4.6, .8, PLATES, DECK)
                    tube(k, (5.4, u * 24, 25), (5.4, u * 4, 47), k.by(.16, .3, .4), hues[i % 2])
                k.box(-6, 5.6, -5, 5, 45.2, 46.3, PLATES, DECK)
                stand(k, -6, -1.0, -4.5, 4.5, 46.2, 55, STONE, ROOF)
                pane(k, (-.9, -3.6, 46.5), (0, 7.2, 0), (0, 0, 5), STALL, 2 * i, (4, 3))
            e = TAU * (i + .72) / 8
            ads(k, [(151 * math.cos(e), 151 * f * math.sin(e), math.atan2(math.sin(e) * f, math.cos(e)), 34)], r, (hues[i % 2], ACID), (5, 6.2), (34, 40))
