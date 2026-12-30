"""Style "neon", the racks, for the program: the 24 kinds of sortes.py as people have filled them in. Dark pylons
come up from the deep, trays of dwellings hang between them, each further out than the last; what was added since is
what one sees: closed balconies, awnings, coolers, huts on the roofs, signs hung out on blades. Over it stand the
sheer slabs of those who own it, with one line of light. (style_neon.py: the pictures it was chosen from.)

Matters: PIERS the fronts of flats, STONE balconies one above the other, PLATES patched cladding, BANDS strips of
windows, SHELL and HULL painted sheet, ROOF tar and all that lies on it, DECK wet stone, TRIM dark steel; LAMP a
lantern, ENGINE all that is a sign: which one, `board` and `tube` say (neon_sign in ground_city_neon.wgsl)."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, EMPTY, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, ring, soft, square
from mathutils import Matrix, Vector
from recettes_mobilier import bench, bent, bin_, bolt, cooler, crate, fine, footing, goods, grille, parasol, pole, railing, raw, rod, sheet, soft_box, spun, stool, trunk

SUNK = 0.06  # how deep what is laid on goes into what bears it
TUBE, LETTERS, SHEET, SCREEN, STALL = range(5)  # what a sign may be
SOLAR = 14  # not a light: solar sheets (`sunned`)
MAG, CYAN, ACID, RED = 0, 1, 3, 5  # numbers of signs that have that colour (hue_of in the shader); 8 more: upright
GROW = 16  # a tube that is a glass house
PAINTS = (SHELL, HULL, PLATES, SHELL, MACHINE)


# ---- Words ----

@contextmanager
def laid(k):
    """What is set on the mass as it stands, not made one with it: details by the hundred, for few triangles."""
    was, k.heaps, into, k.into = k.heaps, EMPTY(), k.into, "add"
    yield k
    k.laid = getattr(k, "laid", []) + [s for h in k.heaps.values() for s in h]
    k.heaps, k.into = was, into


def less(k, *which):
    """The last solid without some of its faces: those nobody will see."""
    f = k.heaps[k.into][-1].f
    for i in sorted((w % len(f) for w in which), reverse=True):
        f.pop(i)


def panel(k, x0, x1, y0, y1, out, mat, top=None, deep=SUNK):
    """In the frame of a wall: a caisson, no back to it."""
    k.box(x0, x1, y0, y1, -deep, out, mat, top)
    less(k, 0)


def stand(k, x0, x1, y0, y1, z0, z1, mat, top=None):
    """On a level: a box without a bottom."""
    k.box(x0, x1, y0, y1, z0 - SUNK, z1, mat, top)
    less(k, 0)


def coded(code, uv):
    """A place on a sign with the number of the sign (undone by `signs` in atelier.py)."""
    return [(u + 1000 * code, v) for u, v in uv]


def sunned(w, d, a=1.6, b=1.7):
    """The uv of a sheet that drinks the sun, w by d metres, from its first corner round: whole modules of about a by b
    metres (`solar` in ground_city_towns.wgsl: towns of glass and to come)."""
    m, n = max(1, round(w / a)), max(1, round(d / b))
    return coded(SOLAR, [(0, 0), (m, 0), (m, n), (0, n)])


def board(k, p, across, up, what, which, cells, thick=0.2, both=False, edge=TRIM):
    """A sign: p its lower left corner seen from the front, across and up its sides; cells: how many of its own
    measure it has each way (letters, metres of a stall, folds of a screen)."""
    p, a, u = Vector(p), Vector(across), Vector(up)
    n = a.cross(u).normalized() * thick
    v = [p, p + a, p + a + u, p + u, p - n, p + a - n, p + a + u - n, p + u - n]
    uv = coded(what * 17 + which, [(0, 0), (cells[0], 0), cells, (0, cells[1])])
    k.put([tuple(q) for q in v], [((0, 1, 2, 3), ENGINE, 1, uv), ((5, 4, 7, 6), ENGINE if both else edge, 1 if both else 0, list(uv) if both else None)] + [(c, edge, 0, None) for c in ((1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4))])


def tube(k, a, b, r, which, only=None):
    """A line of light; only: the sides that are seen of it (0 to 3)."""
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = Vector((1, 0, 0)) if abs(z.z) > 0.99 else Vector((z.y, -z.x, 0)).normalized()
    y = z.cross(x)
    v = [tuple(q + x * (s * r) + y * (t * r)) for q in (a, b) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    uv = coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)])
    f = [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), ENGINE, 1, list(uv)) for i in range(4)]
    k.put(v, f + [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None)])
    less(k, 4, 5)


def cable(k, a, b, sag, r=0.05, n=7):
    p = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    k.pipe(p, r, 3, TRIM)
    less(k, -1, -2)
    return p


def lanterns(k, a, b, sag, n, size=0.17):
    """Lamps on a string."""
    p = cable(k, a, b, sag, 0.028, n)
    for x, y, z in p[1:-1]:
        k.box(x - size, x + size, y - size, y + size, z - .10 - 2.3 * size, z - .10, LAMP)


def awning(k, x0, x1, y, out0, out1, drop, mat):
    """In the frame of a wall: a sheet that slopes away from it."""
    v = [(x0, y, out0), (x1, y, out0), (x1, y - drop, out1), (x0, y - drop, out1)]
    v += [(a, b - .07, c) for a, b, c in v]
    k.put(v, [((0, 3, 2, 1), mat, 0, None), ((4, 5, 6, 7), TRIM, 0, None), ((3, 7, 6, 2), mat, 0, None), ((0, 4, 7, 3), mat, 0, None), ((1, 2, 6, 5), mat, 0, None), ((0, 1, 5, 4), mat, 0, None)])
    less(k, 5)


def blade(k, x, y0, y1, out0, w, which, thick=0.32, what=LETTERS, over=1.0):
    """In the frame of a wall: a sign hung out from it, letters one above the other, a line of light down its edge."""
    n = max(2, round((y1 - y0) / w))
    board(k, (x + thick / 2, y0, out0 + w), (0, 0, -w), (0, y1 - y0, 0), what, which + 8, (1, n), thick, True)
    tube(k, (x, y0 - over, out0 + w + .16), (x, y1 + over, out0 + w + .16), max(.07, w * .035), which)
    if k.near:
        for y in (lerp(y0, y1, .12), lerp(y0, y1, .88)):
            k.box(x - .09, x + .09, y - .09, y + .09, -SUNK, out0 + .1, TRIM)
            less(k, 0, 1)


def screen(k, x0, x1, y0, y1, out, which, legs=True, frame=0.5):
    """In the frame of a wall: a great screen on its frame, a metre or two before it."""
    w, h = x1 - x0, y1 - y0
    m = max(w, h)
    board(k, (x0, y0, out), (w, 0, 0), (0, h, 0), SCREEN, which, (7 * w / m, 7 * h / m), .4)
    if k.far:
        return
    for a, b, c, d in ((x0 - frame, x1 + frame, y0 - frame, y0 - .02), (x0 - frame, x1 + frame, y1 + .02, y1 + frame), (x0 - frame, x0 - .02, y0, y1), (x1 + .02, x1 + frame, y0, y1)):
        k.box(a, b, c, d, out - .45, out + .18, TRIM)
    if k.near and legs:
        for f in (.14, .5, .86):
            for y in (y0 + h * .12, y0 + h * .85):
                k.box(x0 + w * f - .2, x0 + w * f + .2, y - .2, y + .2, -SUNK, out - .3, TRIM)
                less(k, 0, 1)


def someone(k, x, y, z, turn, r, shade=False):
    """Someone, for the scale: a long coat, a hood, perhaps an umbrella."""
    h = r.uniform(1.56, 1.86)
    coat = r.choice((HULL, MACHINE, SHELL, HULL, UNDER))
    with k.at(x, y, z, turn):
        if not k.near:
            return k.box(-.18, .18, -.25, .25, -.02, h, coat)
        o = lambda a, b: [(a * math.cos(i * PI / 3 + .52), b * math.sin(i * PI / 3 + .52)) for i in range(6)]
        k.loft([(o(.17, .22), -.02), (o(.24, .31), .30), (o(.19, .29), h * .80), (o(.08, .10), h * .87)], [TRIM, coat], coat, coat, (1,))
        less(k, -1, -2)
        k.lathe([(0, h * .84), (.12, h * .91), (0, h)], 6, coat)
        if shade:
            k.box(.18, .205, -.012, .012, h * .6, h + .5, TRIM)
            k.lathe([(.60, h + .22), (.34, h + .45), (0, h + .55)], 7, r.choice((SHELL, HULL, PLATES)), (.19, 0))


def stalls(k, l, h, first=0, deep=2.6, blades=()):
    """In the frame of a wall, from its left end to `l`, on the floor `h`: stalls side by side, each lit, each with
    its counter, its awning and its name over it."""
    r = random.Random(first * 7 + 11)
    m = round(l / 6.3)
    cuts = [0.0] + [l * i / m + r.uniform(-.35, .35) for i in range(1, m)] + [l]
    for i, (x, end) in enumerate(zip(cuts, cuts[1:]), first):
        a, b = x + .16, end - .16
        c = (RED, MAG, CYAN, ACID, MAG, RED, CYAN)[i % 7]
        board(k, (a, h + .02, .12), (b - a, 0, 0), (0, 3.45, 0), STALL, r.randrange(17), (b - a, 3.45), .1)
        less(k, 1)
        n = max(3, round((end - x - .5) / 1.05))
        board(k, (x + .25, h + 3.72, deep + .14), (end - x - .5, 0, 0), (0, 1.05, 0), SHEET if i % 3 == 2 else LETTERS, c, (n, 1), .16)
        paint = r.choice(PAINTS)
        if k.near:
            # (Not PLATES: the lines of light the program draws on walls would fall anywhere on it.)
            with k.upright(), fine(k):
                shop(k, x, end, h, deep, HULL if paint == PLATES else paint, random.Random(first * 100 + i))
        else:
            k.box(x - .11, x + .11, h - .05, h + 5.1, -SUNK, deep, paint)
            less(k, 0, 2)
        if i - first in blades:
            top, wide = blades[i - first]
            blade(k, (x + end) / 2, h + 5.6, h + top, deep + .1, wide, c, .30)
    if k.near:
        with k.upright(), fine(k):
            soft_box(k, l - .11, l + .11, -deep, .05, h - .05, h + 5.1, SHELL, r=.028)
    else:
        k.box(l - .11, l + .11, h - .05, h + 5.1, -SUNK, deep, SHELL)
        less(k, 0, 2)


def shop(k, x, end, h, deep, paint, r):
    """What a stall is made of, x along it and -y toward the walk: its wall, a floor of boards, shelves and what is on them
    before the light, a counter, a shutter half up in its rails, a sheet drawn over its frame, a hood over the lamp."""
    a, b, front = x + .13, end - .13, -deep
    soft_box(k, x - .11, x + .11, front, .05, h - .05, h + 5.1, paint, r=.028)
    k.box(a, b, front + .42, -.10, h - .02, h + .085, DECK)
    less(k, 0, 3, 4, 5)
    # Shelves on a post, where those drawn on the lit wall are.
    u = (a + b) / 2
    k.box(u - .02, u + .02, -.52, -.48, h + .08, h + 2.62, TRIM)
    less(k, 0, 1, 4)
    for j in range(2, 5):
        z = h + .02 + .55 * j
        k.box(a + .02, b - .02, -.50, -.13, z, z + .028, TRIM)
        less(k, 3, 4, 5)
    # The counter: a foot drawn back, boards, a slab with a round lip; a till, what is for sale.
    c0, c1 = (a + .10, a + (b - a) * r.uniform(.56, .72)) if r.random() < .5 else (b - (b - a) * r.uniform(.56, .72), b - .10)
    y0, y1, m = front + .38, front + .98, r.choice((SHELL, HULL, SHELL, MACHINE))
    k.box(c0 + .05, c1 - .05, y0 + .07, y1 - .03, h, h + .12, TRIM)
    less(k, 0, 1, 4)
    soft_box(k, c0, c1, y0, y1, h + .10, h + .985, m, r=.022)
    q = max(2, round((c1 - c0) / .95))
    for i in range(q):
        k.box(lerp(c0, c1, i / q) + .045, lerp(c0, c1, (i + 1) / q) - .045, y0 - .016, y0 + .02, h + .17, h + .90, m)
        less(k, 4)
    soft_box(k, c0 - .06, c1 + .06, y0 - .10, y1 + .04, h + .985, h + 1.045, TRIM, r=.03, under=True)
    t = c0 + .10
    k.put([(t + .33 * p, y0 + u, h + w) for p in (0, 1) for u, w in ((.14, 1.04), (.14, 1.12), (.33, 1.34), (.44, 1.34), (.44, 1.04))], [((0, 4, 3, 2, 1), MACHINE, 0, None), ((5, 6, 7, 8, 9), MACHINE, 0, None), ((0, 1, 6, 5), MACHINE, 0, None), ((1, 2, 7, 6), TRIM, 0, None), ((2, 3, 8, 7), MACHINE, 0, None), ((3, 4, 9, 8), MACHINE, 0, None), ((4, 0, 5, 9), MACHINE, 0, None)])
    less(k, 6)
    goods(k, t + .5, c1 - .1, y0 + .06, y0 + .40, h + 1.043, .34, r, (SHELL, HULL, DECK, MACHINE), .42)
    # The shutter: its drum, its rails, a few blades let down.
    y = front + .20
    soft_box(k, a, b, y - .14, y + .16, h + 3.24, h + 3.56, MACHINE, r=.05, under=True)
    for u in (a, b - .06):
        k.box(u, u + .06, y - .035, y + .035, h, h + 3.25, TRIM)
        less(k, 0, 1)
    low, blades_ = h + 3.25, r.choice((3, 4, 6, 9))
    v, f = [], []
    for i in range(blades_ + 1):
        for d, z in ((0, 0.0), (-.018, -.028), (-.018, -.062)):
            v += [(u, y + d, low - .09 * i + z) for u in (a + .05, b - .05)]
    for i in range(3 * blades_):
        f.append(((2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i), SHELL, 2, None))
    raw(k, v[:6 * blades_ + 2], f)
    low -= .09 * blades_
    k.box(a + .045, b - .045, y - .03, y + .02, low - .07, low + .01, TRIM)
    less(k, 1, 3, 5)
    # The lamp under its hood, hung from two rods.
    u0, u1 = lerp(a, b, .3), lerp(a, b, .7)
    k.box(u0, u1, front + 1.1, front + 1.3, h + 2.98, h + 3.05, LAMP)
    less(k, 1)
    v = [(u, front + 1.2 + p, h + q) for u in (u0 - .04, u1 + .04) for p, q in ((-.17, 3.02), (-.10, 3.13), (.10, 3.13), (.17, 3.02))]
    k.put(v, [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), TRIM, 0, None) for i in range(4)])
    less(k, 3)
    for u in (lerp(u0, u1, .15), lerp(u0, u1, .85)):
        rod(k, [(u, front + 1.2, h + 3.12), (u, front + 1.2, h + 5.2)], .008, 3)
    # The awning: arms, ribs, the sheet, its hem.
    out, drop, m = front - r.uniform(.80, 1.05), r.uniform(.30, .55), r.choice((SHELL, HULL))
    bays = max(2, round((b - a) / 1.8))
    sheet(k, a, b, (front - .02, h + 3.64), (out, h + 3.64 - drop), bays, m, .20, round((b - a) / .55) if r.random() < .5 else 0)
    for i in range(1, bays):
        u = lerp(a + .02, b - .02, i / bays)
        rod(k, [(u, front, h + 3.60), (u, out + .02, h + 3.60 - drop)], .014, 3)
    for u in (a + .03, b - .03):
        rod(k, [(u, front + .01, h + 2.75), (u, lerp(front, out, .82), h + 3.60 - drop * .82)], .014, 5)
    # The name has a frame.
    for z0, z1 in ((3.665, 3.715), (4.775, 4.825)):
        k.box(x + .21, end - .21, front - .19, front + .05, h + z0, h + z1, TRIM)
        less(k, 4)
    for u in (x + .21, end - .25):
        k.box(u, u + .035, front - .185, front + .03, h + 3.71, h + 4.78, TRIM)
        less(k, 0, 1, 4)
    # On the pavement, against the counter or the wall, in line.
    u, what = c0 + .15 if c0 - a > .5 else c0 + .3, r.randrange(5)
    y = front - .06
    if what == 0:
        crate(k, u, u + .60, y - .42, y, h, .30, DECK, SHELL)
        crate(k, u + .68, u + 1.28, y - .42, y, h, .30, DECK, HULL)
    elif what == 1:
        for i in range(2):
            stool(k, c0 + .5 + .9 * i, y - .30, h, HULL)
    elif what == 2:
        trunk(k, u, u + .82, y - .52, y, h, .52, SHELL)
        trunk(k, u + .06, u + .72, y - .48, y - .04, h + .52, .38, HULL)
    elif what == 3:
        bin_(k, u + .3, y - .28, h, MACHINE)
    elif what == 4:
        # Fruit of the vats, on a slope.
        k.put([(p, y - d, h + z) for p in (u, u + 1.1) for d, z in ((0, 0), (.62, 0), (.62, .42), (0, .80))], [((0, 3, 2, 1), m, 0, None), ((4, 5, 6, 7), m, 0, None), ((1, 0, 4, 5), m, 0, None), ((2, 1, 5, 6), m, 0, None), ((3, 2, 6, 7), DECK, 0, None), ((0, 3, 7, 4), m, 0, None)])
        with k.frame(Matrix.Translation((u, y - .62, h + .42)) @ Matrix.Rotation(math.atan2(.38, .62), 4, "X")):
            for i in range(2):
                crate(k, .04 + .52 * i, .51 + .52 * i, .03, .69, .004, .15, TRIM, (HULL, SHELL)[i])


def balconies(k, l, y0, y1, r, full=0.8, storey=None):
    """In the frame of a wall: what each has made of the front of his flat, storey by storey."""
    n = max(1, round((y1 - y0) / (storey or 4.0)))
    t = (y1 - y0) / n
    m = max(1, round(l / 5.2))
    w = l / m
    if k.far:
        return
    for j in range(n):
        y = y0 + j * t
        # A parapet all along, in lengths: each painted when its owner had paint.
        i = 0
        while i < m:
            run = min(m - i, r.choice((1, 2, 2, 3)))
            if r.random() < full:
                a, b, o = i * w + .1, (i + run) * w - .1, r.uniform(.9, 1.35)
                k.box(a, b, y - .12, y + r.uniform(.95, 1.2), -SUNK, o, r.choice((SHELL, PLATES, HULL, MACHINE, SHELL)), TRIM)
                less(k, 0)
                if k.near:
                    for q in range(run):
                        a, b, e = (i + q) * w + .25, (i + q + 1) * w - .25, r.random()
                        if e < .26:
                            # Closed in with windows, and pushed out a little.
                            k.box(a, b, y + .9, y + t - .5, -SUNK, o + r.uniform(.1, .8), STONE if r.random() < .5 else BANDS, HULL)
                            less(k, 0)
                        elif e < .52:
                            awning(k, a, b, y + t - .55, -SUNK, o + r.uniform(.1, .7), r.uniform(.3, .7), r.choice((SHELL, HULL, PLATES)))
                        elif e < .74:
                            c = r.uniform(a + .6, b - .6)
                            k.box(c - .55, c + .55, y + .05, y + .95, o - .05, o + .55, MACHINE)
                            less(k, 0)
            i += run


def tank(k, x, y, z, r, h):
    n = k.by(16, 6, 4)
    if k.near:
        for a in range(4):
            c, s = x + math.cos(a * PI / 2 + .8) * r * .78, y + math.sin(a * PI / 2 + .8) * r * .78
            k.box(c - .1, c + .1, s - .1, s + .1, z - SUNK, z + 1.7, TRIM)
            less(k, 0, 1)
    k.lathe([(r, z + 1.6), (r, z + 1.6 + h), (0, z + 1.8 + h + r * .35)], n, [SHELL if r > 1.6 else HULL, TRIM], (x, y))
    less(k, -1)


def huts(k, p, z, r, tall=2):
    """People have built on the roof: a few rooms heaped up, sheets over them."""
    x0, x1, y0, y1 = p
    w, d = x1 - x0, y1 - y0
    for j in range(tall):
        q = (x0 + r.uniform(0, .22) * w, x1 - r.uniform(0, .25) * w, y0 + r.uniform(0, .22) * d, y1 - r.uniform(0, .25) * d)
        stand(k, *q, z, z + 3.4, r.choice((STONE, PLATES, BANDS)), ROOF)
        if k.near:
            k.box(q[0] - .4, q[1] + .5, q[2] - .6, q[3] + .3, z + 3.36, z + 3.56, r.choice(PAINTS))
        z += 3.5
        if min(w, d) < 6:
            break
    return z


def roof(k, p, z, r, which=None):
    """The roof of a tray: a kerb, then lots with alleys between: huts, tanks, coolers, a glass house for plants."""
    x0, x1, y0, y1 = p
    if k.far:
        return
    for a, b, c, d in ((x0, x1, y0, y0 + .35), (x0, x1, y1 - .35, y1), (x0, x0 + .35, y0 + .35, y1 - .35), (x1 - .35, x1, y0 + .35, y1 - .35)):
        if k.near:
            stand(k, a, b, c, d, z, z + 1.0, PLATES, TRIM)
    x0, x1, y0, y1 = x0 + 1.5, x1 - 1.5, y0 + 1.5, y1 - 1.5
    w, d = x1 - x0, y1 - y0
    n = max(1, round(max(w, d) / 11))
    kinds = ["huts", "coolers", "tanks", "grow", "huts", "plant", "yard"]
    r.shuffle(kinds)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        q = (lerp(x0, x1, a) + .7, lerp(x0, x1, b) - .7, y0, y1) if w > d else (x0, x1, lerp(y0, y1, a) + .7, lerp(y0, y1, b) - .7)
        cx, cy, sx, sy = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2]
        what = kinds[i % 7]
        if what == "huts":
            m = q[2] + sy * r.uniform(.45, .7)
            huts(k, (q[0], q[1], q[2], m), z, r, r.choice((1, 2, 2, 3)))
            if q[3] - m > 5:
                tank(k, cx, (m + q[3]) / 2 + .6, z, min(sx, q[3] - m) * .3, r.uniform(2.5, 4))
        elif what == "coolers" and k.near:
            nx, ny = min(3, max(1, int(sx / 4.2))), min(3, max(1, int(sy / 5.4)))
            for u in range(nx):
                for v in range(ny):
                    a, b = q[0] + (u + .5) * sx / nx, q[2] + (v + .5) * sy / ny
                    stand(k, a - 1.5, a + 1.5, b - 2.0, b + 2.0, z, z + 2.0, MACHINE, TRIM)
                    k.lathe([(1.2, z + 1.9), (1.2, z + 2.4), (0, z + 2.2)], 7, [TRIM, MACHINE], (a, b))
                    less(k, -1)
            stand(k, q[0], q[1], cy - .4, cy + .4, z, z + 1.0, TRIM)
        elif what == "tanks":
            t = min(sx, sy) * .24
            for u, v in ((-.24, -.25), (.25, -.2), (0, .26)):
                tank(k, cx + u * sx, cy + v * sy, z, t * r.uniform(.8, 1.1), r.uniform(3, 5.5))
        elif what == "grow":
            # Under glass, a violet light by day and by night.
            stand(k, q[0] + .8, q[1] - .8, q[2] + .8, q[3] - .8, z, z + 1.0, PLATES)
            board(k, (q[0] + 1, q[2] + .9, z + 3.2), (sx - 2, 0, 0), (0, sy - 1.8, 0), TUBE, GROW, (sx - 2, sy - 1.8), 2.4, edge=BANDS)
            if k.near:
                for j in range(4):
                    x = lerp(q[0] + 1, q[1] - 1, j / 3)
                    k.box(x - .12, x + .12, q[2] + .8, q[3] - .8, z + 3.1, z + 3.35, TRIM)
                for j in range(5):
                    y = lerp(q[2] + 1, q[3] - 1, j / 4)
                    k.box(q[0] + .9, q[1] - .9, y - .1, y + .1, z + 3.1, z + 3.33, TRIM)
        elif what == "plant":
            stand(k, q[0], q[1], q[2], q[2] + sy * .5, z, z + 4.6, PLATES, ROOF)
            if k.near:
                panelled = q[2] - .2
                k.box(q[0] + .8, q[1] - .8, panelled, panelled + .4, z + .8, z + 3.8, MACHINE)
                for u in range(3):
                    x = lerp(q[0], q[1], .25 + .25 * u)
                    k.pipe([(x, q[2] + sy * .4, z + 2.4 + u * .4), (x, q[3] - 1, z + 2.4 + u * .4), (x, q[3] - 1, z - .1)], .42, 9, r.choice((SHELL, HULL, TRIM)))
                    less(k, -1, -2)
                k.mast(q[0] + 1.3, q[2] + 1.3, z + 4.5, .22, r.uniform(5, 9))
        elif k.near:
            for v in (.15, .55, .95):
                y = lerp(q[2], q[3], v)
                lanterns(k, (q[0], y, z + 3.4), (q[1], y, z + 3.4), .6, 5, .2)
                for x in q[:2]:
                    stand(k, x - .07, x + .07, y - .07, y + .07, z, z + 3.5, TRIM)


def pylon(k, x, y, w, z0, z1, r, which=None, head=True):
    """What bears it all: a shaft with planed corners, its ribs, its collars, a head of frames."""
    o = facet(square(x, y, w), w * .2)[0] if k.near else square(x, y, w)
    k.loft([(o, z0), (o, z1)], PLATES, ROOF, TRIM)
    less(k, -1, -2) if not head and k.near else less(k, -2)
    if k.far:
        return
    for a in range(4):
        with k.at(x, y, 0, a * PI / 2):
            if k.near:
                k.box(-w * .13, w * .13, -w / 2 - .5, -w / 2 + .1, z0, z1 - 2, TRIM)
                less(k, 0, 4)
            if which is not None and a in (0, 2):
                tube(k, (0, -w / 2 - .62, z0 + 10), (0, -w / 2 - .62, z1 - 3), .13, which)
    if not k.near:
        return
    z = z0 + 9
    while z < z1 - 8:
        k.prism(square(x, y, w + 1.7), z, z + 1.1, TRIM, TRIM, TRIM)
        z += r.uniform(15, 26)
    if head:
        q = w * .5
        k.prism(square(x, y, w + 1.8), z1 - .2, z1 + .5, PLATES, ROOF, TRIM)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            stand(k, x + sx * q - .25, x + sx * q + .25, y + sy * q - .25, y + sy * q + .25, z1 + .4, z1 + 5.2, TRIM)
        k.prism(square(x, y, w + 1.4), z1 + 5.0, z1 + 5.7, TRIM, TRIM, TRIM)
        stand(k, x - w * .3, x + w * .3, y - w * .3, y + w * .3, z1 + .4, z1 + 4.0, MACHINE)
        k.mast(x + w * .2, y - w * .1, z1 + 5.6, .26, r.uniform(5, 9))
        if which is not None:
            for a in range(4):
                c = square(x, y, w + 1.5)
                tube(k, (*c[a], z1 + 5.35), (*c[(a + 1) % 4], z1 + 5.35), .12, which)


# ---- The square ----

# What its signs throw on it: x, y, height over the floor, strength; colour; how wide they are, metres, squared.
# (SOURCES in ground_city_neon.wgsl.)
SOURCES = [
    (-14.6, 14, 9.5, 60, MAG, 10), (-14.6, 27, 9.5, 60, CYAN, 10), (-14.6, 40, 9.5, 60, ACID, 10), (-14.8, 20, 4.0, 30, RED, 6),
    (-14.8, 35, 4.0, 30, MAG, 6), (-29, 2.6, 9.0, 55, CYAN, 10), (-41, 3.0, 4.0, 34, RED, 6), (14, -10.6, 8.0, 50, ACID, 9),
    (28, -10.8, 4.2, 36, MAG, 7), (43, -10.6, 8.0, 50, CYAN, 9), (30, 40, 9.0, 130, MAG, 60), (-33, -27, 4.2, 40, RED, 8)]


def plaza(k, p, s):
    """The square: a wet floor level with the deck, two broad walks free across it. Stalls along one corner under
    three storeys of flats, more of them across; a great screen, a kitchen under lanterns, a rail over the void."""
    h, r, e = 90.0, random.Random(s + 3), 52.0
    with k.heap("body"):
        o = rect(-50, 50, -50, 50)
        k.loft([(o, -31.5), (o, 0), (o, h - 9)], [UNDER, PIERS], ROOF, TRIM)
        k.loft([(rect(-49.9, 49.9, -49.9, 49.9), h - 9.4), (rect(-51.2, 51.2, -51.2, 51.2), h - 3), (rect(-e, e, -e, e), h - 2.4), (rect(-e, e, -e, e), h)], [PLATES, TRIM, TRIM], DECK, TRIM)
    gates = (-9.6, -4.0, 9.6, 12.0)
    with laid(k):
        # Its flanks, over the streets: balconies, signs that show the way up.
        for q in range(4):
            c = rect(-50, 50, -50, 50)
            with k.wall(c[q], c[(q + 1) % 4]):
                if not k.far:
                    # (Nobody can lean out so far as to see these from close by.)
                    was, k.near = k.near, False
                    balconies(k, 100, 34, 78, r, .5, 5.5)
                    k.near = was
                for j in range(k.by(3, 2, 0)):
                    blade(k, 18 + 31 * j + r.uniform(-5, 5), r.uniform(28, 40), r.uniform(56, 76), 1.4, r.uniform(2.4, 3.0), (MAG, CYAN, ACID, RED)[(q + j) % 4])
                if k.near:
                    tube(k, (1, 81.2, .35), (99, 81.2, .35), .13, (MAG, CYAN)[q % 2])
        # A step out over the canyon at each opening of the rail.
        for q, at in enumerate(gates if not k.far else ()):
            with k.at(turn=q * PI / 2):
                o = [(at - 6, -e + .5), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 6, -e + .5)]
                k.loft([([(lerp(at, x, .8), lerp(-e + .5, y, .4)) for x, y in o], h - 2.3), (o, h - .6), (o, h)], TRIM, DECK, TRIM)
    if k.far:
        k.box(-50, -18, 6, 50, h - .3, h + 16, STONE, ROOF)
        k.box(6, 50, -22, -13, h - .3, h + 9, STONE, ROOF)
        return
    with laid(k):
        flats(k, (-50, -19, 6, 50), h, r)
        # Across the walk: a lower row, a single storey over it.
        x0, x1, y0, y1 = 6, 50, -23, -14.6
        if k.near:
            soft_box(k, x0, x1, y0, y1, h - SUNK, h + 5.3, PLATES, ROOF, r=.05)
            soft_box(k, x0 - .8, x1 + .6, y0 + .8, y1 + 1.6, h + 5.34, h + 9.0, STONE, ROOF, r=.05, under=True)
        else:
            stand(k, x0, x1, y0, y1, h, h + 5.3, PLATES, ROOF)
            stand(k, x0 - .8, x1 + .6, y0 + .8, y1 + 1.6, h + 5.4, h + 9.0, STONE, ROOF)
        stand(k, x0 + 4, x0 + 21, y0 + 1.5, y1 + .3, h + 9.0, h + 12.4, PIERS, ROOF)
        roof(k, (x0 + 22, x1, y0 + 1, y1 + 1), h + 9.0, r)
        with k.wall((x1, y1), (x0, y1)):
            stalls(k, x1 - x0, h, 1, 2.4, {1: (11.5, 1.35), 5: (12.5, 1.5)})
        with k.wall((x1 + .6, y1 + 1.6), (x0 - .8, y1 + 1.6)):
            homes(k, x1 - x0 + 1.4, h + 5.5, h + 9.0, r, 3)
        with k.wall((x0, y0), (x1, y0)):
            for i in range(k.by(9, 0, 0)):
                panel(k, 2 + 4.7 * i, 3.4 + 4.7 * i, h + 2.2, h + 3.3, .6, MACHINE)
        # The great screen, on its legs, over a bench.
        with k.wall((19, 45), (43, 45)):
            screen(k, 0, 24, h + 3.6, h + 16.2, .5, 0, False, .55)
            for x in (2, 12, 22):
                if k.near:
                    with k.upright(), fine(k):
                        bearer(k, x, h, 16)
                    continue
                k.box(x - .45, x + .45, h - .05, h + 16, -.9, .1, TRIM)
                less(k, 0)
            if k.near:
                with k.upright(), fine(k):
                    behind(k, 0, 24, h + 3.6, h + 16.2, .1)
            tube(k, (-.5, h + 3.0, .7), (24.5, h + 3.0, .7), .08, CYAN)
        kitchen(k, -33, -30, h, r)
        # A pylon of the deep comes up through the floor; signs on it.
        pylon(k, -44, -19, 4.6, h - .5, h + 12.6, r, CYAN, False)
        if k.near:
            with fine(k), k.at(-44, -19, h):
                climb(k, 2.3, 12.6)
        with k.wall((-41.7, -21.3), (-41.7, -16.7)):
            blade(k, 2.3, h + 3.6, h + 14.6, .1, 1.7, MAG)
        with k.wall((-46.3, -21.3), (-41.7, -21.3)):
            blade(k, 2.3, h + 5, h + 12, .1, 1.4, ACID)
        edges(k, h, e, gates)
        if k.near:
            fittings(k, h, r)


def homes(k, l, y0, y1, r, seed, high=False):
    """In the frame of a wall, one storey over the square: its balconies one by one, a slab, a rail of bars or a painted
    parapet, a window in its frame, and what each has hung there. high: a storey nobody sees from close by."""
    if not k.near:
        return balconies(k, l, y0, y1, r, .85, 3.5)
    r = random.Random(seed * 31 + 7)
    m = max(1, round(l / 5.2))
    w, last = l / m, None
    with k.upright(), fine(k):
        for i in range(m):
            a, b, out = i * w + .12, (i + 1) * w - .12, r.uniform(1.0, 1.35)
            what = r.choice([q for q in range(5) if q != last])
            last, paint = what, r.choice(PAINTS)
            if high:
                k.box(a, b, -out, .05, y0 - .13, y0 + .06, DECK, TRIM)
                less(k, 4)
            else:
                soft_box(k, a, b, -out, .05, y0 - .13, y0 + .06, DECK, TRIM, r=.03, under=True)
            if what == 0:
                # Closed in, with windows of their own.
                k.box(a, b, -out, .05, y0 + .06, y0 + 1.05, paint)
                less(k, 0, 4)
                k.box(a + .05, b - .05, -out + .05, .05, y0 + 1.05, y1 - .42, BANDS)
                less(k, 0, 1, 4)
                k.box(a - .04, b + .04, -out - .10, .05, y1 - .42, y1 - .32, HULL)
                less(k, 4)
                for j in range(4):
                    u = lerp(a + .03, b - .03, j / 3)
                    k.box(u - .03, u + .03, -out + .01, -out + .07, y0 + 1.05, y1 - .42, TRIM)
                    less(k, 0, 1, 4)
                continue
            # The window: a frame that stands out, a post, its panes lie back.
            c, d = lerp(a, b, .10), lerp(a, b, .62)
            for u0, u1 in ((c - .09, c), (d, d + .09), ((c + d) / 2 - .04, (c + d) / 2 + .04)):
                k.box(u0, u1, -.12, .02, y0 + .06, y0 + 2.42, TRIM)
                less(k, 0, 1, 4)
            k.box(c - .09, d + .09, -.12, .02, y0 + 2.42, y0 + 2.54, TRIM)
            less(k, 1, 4)
            k.box(c, d, -.035, .02, y0 + .10, y0 + 2.42, BANDS)
            less(k, 0, 1, 3, 4, 5)
            if what in (1, 3):
                k.box(a, b, -out, -out + .06, y0 + .06, y0 + 1.02, paint)
                less(k, 0, 1)
            else:
                n = round((b - a) / (1.5 if high else .75))
                for j in range(n + 1):
                    u = lerp(a + .03, b - .03, j / n)
                    k.box(u - .014, u + .014, -out + .016, -out + .044, y0 + .06, y0 + 1.0, TRIM)
                    less(k, 0, 1, 4)
            rod(k, [(a, -out + .03, y0 + 1.05), (b, -out + .03, y0 + 1.05)], .035, 4 if high else 6, ends=not high)
            if what == 2:
                u = r.uniform(.60, .72)
                cooler(k, lerp(a, b, u), lerp(a, b, u) + 1.05, y0 + 1.5, y0 + 2.25, .02, .46, high=True)
            if what in (3, 4):
                sheet(k, a + .1, b - .1, (.02, y1 - .30), (-out - .35, y1 - .80), 1 if high else 2, r.choice((SHELL, HULL)), .16)
                for u in (a + .12, b - .12):
                    rod(k, [(u, .02, y1 - 1.0), (u, -out - .30, y1 - .84)], .014, 3)
            if what == 4 or (what == 2 and high):
                # The washing.
                rod(k, [(a + .1, -out + .1, y0 + 1.75), (b - .1, -out + .1, y0 + 1.75)], .008, 3)
                u = a + .3
                while u < b - .8:
                    q, g, paint = r.uniform(.40, .75), r.uniform(.5, .62), r.choice((HULL, SHELL, DECK))
                    for back in (0, 1):
                        v = [(p, -out + .1 + .012 * back, y0 + z) for p, z in ((u, 1.758 - g), (u + q, 1.758 - g), (u + q, 1.758), (u, 1.758))]
                        raw(k, v, [((3, 2, 1, 0) if back else (0, 1, 2, 3), paint, 0, None)])
                    u += q + r.uniform(.05, .3)


def flats(k, p, h, r):
    """Stalls round a corner, and three storeys over them, each pushed out as it could be."""
    x0, x1, y0, y1 = p
    if k.near:
        soft_box(k, x0, x1, y0, y1, h - SUNK, h + 5.4, PLATES, ROOF, r=.05)
    else:
        stand(k, x0, x1, y0, y1, h, h + 5.4, PLATES, ROOF)
    z = h + 5.3
    for j, o in enumerate((1.4, 2.7, 1.9)):
        q = (x0 + .3 * j, x1 + o, y0 - o * .8, y1 + .7 - .5 * j)
        if k.near:
            soft_box(k, *q, z, z + 3.6, (STONE, PIERS, STONE)[j], ROOF, r=.04, under=True)
        else:
            k.box(*q, z, z + 3.6, (STONE, PIERS, STONE)[j], ROOF, 0)
        with k.wall((q[1], q[2]), (q[1], q[3])):
            homes(k, q[3] - q[2], z + .1, z + 3.6, r, j, j > 0)
        with k.wall((q[0], q[2]), (q[1], q[2])):
            homes(k, q[1] - q[0], z + .1, z + 3.6, r, j + 5, j > 0)
        if j == 1:
            tube(k, (q[1] + .1, q[2], z - .12), (q[1] + .1, q[3], z - .12), .09, MAG)
            tube(k, (q[0], q[2] - .1, z - .12), (q[1], q[2] - .1, z - .12), .09, MAG)
        z += 3.62
    if k.near:
        # Under what is pushed out: pipes and a tray of cables, clipped to it.
        with fine(k):
            for i, q in enumerate((.055, .09, .055)):
                rod(k, [(x1 + .35 + .26 * i, y0 - .9, h + 5.30 - q), (x1 + .35 + .26 * i, y1 + .5, h + 5.30 - q)], q, 9, (TRIM, HULL, STONE)[i])
                rod(k, [(x0 + .2, y0 - .30 - .24 * i, h + 5.30 - q), (x1 + 1.2, y0 - .30 - .24 * i, h + 5.30 - q)], q, 9, (TRIM, HULL, STONE)[i])
            for i in range(8):
                y = lerp(y0 + 1.5, y1 - 1.5, i / 7)
                k.box(x1 + .22, x1 + 1.02, y - .025, y + .025, h + 5.08, h + 5.12, TRIM)
        for i in range(7):
            x, y = r.uniform(x0 + 3, x1 - 4), y0 + 4 + 6 * i
            stand(k, x, x + 2.4, y, y + 2.2, z, z + r.uniform(.8, 1.25), MACHINE, TRIM)
    with k.wall((x1, y0), (x1, y1)):
        stalls(k, y1 - y0, h, 0, 2.5, {1: (13.5, 1.6), 3: (12.0, 1.35), 5: (14.5, 1.75)})
    with k.wall((x0, y0), (x1, y0)):
        stalls(k, x1 - x0, h, 2, 2.5, {1: (11.0, 1.3), 3: (13.2, 1.5)})


def kitchen(k, x, y, h, r):
    """A bar under a roof of sheets, stools round it, lanterns out to four posts."""
    if k.near:
        with fine(k):
            soft_box(k, x - 3.1, x + 3.1, y - 1.9, y + 1.9, h, h + .13, TRIM, r=.01)
            soft_box(k, x - 3.2, x + 3.2, y - 2, y + 2, h + .12, h + .99, SHELL, r=.05, n=3, under=True)
            soft_box(k, x - 3.32, x + 3.32, y - 2.14, y + 2.14, h + .99, h + 1.05, TRIM, r=.026, n=2, under=True)
            for t in (-1, 1):
                for i in range(5):
                    u = x - 2.44 + 1.22 * i
                    k.box(u - .56, u + .56, y + t * 2 - .016, y + t * 2 + .016, h + .20, h + .90, SHELL)
                    less(k, 0)
            rod(k, bent([(x - 3.0, y - 2.2, h + .30), (x + 3.0, y - 2.2, h + .30)], .1), .022, 8, ends=True)
            rod(k, bent([(x - 3.0, y + 2.2, h + .30), (x + 3.0, y + 2.2, h + .30)], .1), .022, 8, ends=True)
            for t in (-1, 1):
                for i in range(7):
                    # Bowls.
                    u = x - 2.7 + .9 * i
                    spun(k, [(.035, h + 1.048), (.080, h + 1.115), (.03, h + 1.08)], 8, (HULL, SHELL)[(i + t) % 2], (u, y + t * 1.72)) if (i + t) % 3 else None
    else:
        stand(k, x - 3.2, x + 3.2, y - 2, y + 2, h, h + 1.05, SHELL, TRIM)
    stand(k, x - 2, x + 2, y - 1, y + 1, h, h + 2.9, PLATES)
    for q in ((x - 3, y - 1.9), (x + 3, y - 1.9), (x + 3, y + 1.9), (x - 3, y + 1.9)):
        if k.near:
            rod(k, [(*q, h + 1.04), (*q, h + 3.0)], .05, 10)
            footing(k, *q, h + 1.05, .20, thick=.014, r=.012)
        else:
            k.box(q[0] - .06, q[0] + .06, q[1] - .06, q[1] + .06, h, h + 3.0, TRIM)
            less(k, 0, 1)
    c = rect(x - 2, x + 2, y - 1, y + 1)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.05, h + 1.0, .06), (l - .1, 0, 0), (0, 1.8, 0), STALL, 3 + i, (l, 2.4), .06)
            less(k, 1)
    if k.near:
        # The roof: a round gutter all along, folds from ridge to eaves, bearers under it.
        with fine(k):
            soft_box(k, x - 4, x + 4, y - 2.9, y + 2.9, h + 3.02, h + 3.12, HULL, r=.045, under=True, both=True)
            for i in range(9):
                u = x - 3.8 + .95 * i
                k.box(u - .05, u + .05, y - 2.86, y + 2.86, h + 2.93, h + 3.03, TRIM)
                less(k, 1)
    else:
        k.prism(rect(x - 4, x + 4, y - 2.9, y + 2.9), h + 2.95, h + 3.12, HULL, HULL, TRIM)
    c = rect(x - 3.6, x + 3.6, y - 2.6, y + 2.6)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.1, h + 3.2, .08), (l - .2, 0, 0), (0, 1.0, 0), LETTERS, RED if i % 2 == 0 else ACID, (round(l - .2), 1), .14)
    if not k.near:
        return
    posts = [(x - 14, y - 11), (x + 9, y - 14), (x + 15.5, y + 12), (x - 5, y + 14)]
    with fine(k):
        for i in range(7):
            for t in (-1, 1):
                if i % 6 or t < 0:
                    stool(k, x - 2.7 + .9 * i, y + t * 2.75, h, HULL)
        for i, q in enumerate(posts):
            pole(k, *q, h, 6.3, box=math.atan2(q[1] - y, q[0] - x) - PI / 2 if i % 2 else None)
        for q in posts:
            lampions(k, (x, y, h + 5.2), (*q, h + 6.2), 1.0, 7)
        rod(k, [(x, y, h + 3), (x, y, h + 5.3)], .05, 9)
        for i in range(5):
            # Tables, each with its lamp.
            a = i * TAU / 5 + .4
            u, v = x + 8.2 * math.cos(a), y + 7.4 * math.sin(a)
            k.lathe([(.27, h), (.26, h + .016)], 20, TRIM, (u, v))
            less(k, -2)
            rod(k, [(u, v, h + .01), (u, v, h + .70)], .036, 8)
            parasol(k, u, v, h, a, (HULL, SHELL)[i % 2])
            k.lathe([(.52, h + .70), (.55, h + .74), (.535, h + .76)], 20, [TRIM, DECK], (u, v), DECK)
            k.box(u - .07, u + .07, v - .07, v + .07, h + .79, h + .97, LAMP)
            for z in (.758, .968):
                k.box(u - .085, u + .085, v - .085, v + .085, h + z, h + z + .034, TRIM)
            for c, d in ((-.95, 0), (.95, 0)):
                stool(k, u + c, v + d, h, HULL, .45, .19)


def lampions(k, a, b, sag, n):
    """Lamps of paper on a string: as bright as those of `lanterns`, round."""
    p = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    rod(k, p, .028, 3)
    for x, y, z in p[1:-1]:
        k.lathe([(.09, z - .54), (.175, z - .46), (.21, z - .31), (.175, z - .16), (.08, z - .08)], 6, LAMP, (x, y), TRIM, flags=(2,))


def bearer(k, x, h, tall):
    """A leg of the screen: two flanges and a web, stiffeners, a foot plate with its bolts, a brace behind."""
    for y in (-.06, .86):
        soft_box(k, x - .32, x + .32, y - .035, y + .035, h, h + tall, TRIM, r=.014)
    k.box(x - .03, x + .03, -.03, .83, h, h + tall, TRIM)
    less(k, 0, 1, 2, 4)
    for i in range(3):
        z = h + .9 + 1.3 * i
        k.box(x - .28, x + .28, -.02, .82, z, z + .03, TRIM)
        less(k, 2, 4)
    footing(k, x, .4, h, 1.0, 1.5, thick=.05, r=.045)
    rod(k, [(x, .85, h + 7.5), (x, 4.0, h + .08)], .09, 10)
    footing(k, x, 4.0, h, .50, thick=.03, r=.03)


def behind(k, x0, x1, z0, z1, y):
    """The back of a great screen: a frame of bars, cases with their blades, a tray of cables down to the floor."""
    for i in range(7):
        x = lerp(x0 + .2, x1 - .2, i / 6)
        k.box(x - .06, x + .06, y - .14, y + .08, z0, z1, TRIM)
    for i in range(5):
        z = lerp(z0 + .2, z1 - .2, i / 4)
        k.box(x0, x1, y - .10, y + .05, z - .05, z + .05, TRIM)
    for i in range(6):
        for j in range(2):
            x, z = lerp(x0 + .2, x1 - .2, (i + .5) / 6), lerp(z0 + .2, z1 - .2, (j * 2 + .5) / 4)
            k.box(x - 1.1, x + 1.1, y - .08, y + .34, z - .8, z + .8, MACHINE)
            with k.at(x, y + .34, 0, PI):
                grille(k, -.8, .8, -.012, z - .5, z + .5, 3, TRIM, .02)
    for i in range(3):
        rod(k, bent([(x0 + 3.2 + .09 * i, y + .20, z1 - 2), (x0 + 3.2 + .09 * i, y + .20, z0 - .3), (x0 + 2.45, y + .55, z0 - .8), (x0 + 2.45, y + .55 + .06 * i, z0 - 3.55)], .3, 1), .025, 5)


def climb(k, half, tall):
    """On the shaft that comes up through the floor: a collar bolted down, a ladder, pipes in their clips."""
    for a in range(4):
        with k.at(turn=a * PI / 2):
            soft_box(k, -half * .8, half * .8, -half - .34, -half + .1, -.03, .07, TRIM, r=.015)
            for i in range(2):
                bolt(k, lerp(-half * .7, half * .7, i), -half - .22, .07, .04, .03)
    with k.at(turn=PI):
        for u in (-1.25, -.85):
            rod(k, [(u, -half - .20, .05), (u, -half - .20, tall + .9)], .022, 7, ends=True)
        for i in range(int(tall / .30)):
            k.box(-1.25, -.85, -half - .212, -half - .188, .34 + .30 * i, .364 + .30 * i, TRIM)
            less(k, 3, 4, 5)
    with k.at(turn=-PI / 2):
        for i, q in enumerate((.10, .07, .05)):
            u = 1.0 + .26 * i
            rod(k, bent([(u, -half - .2, 0), (u, -half - .2, tall - 1.0 - .5 * i), (u, -half + .2, tall - 1.0 - .5 * i)], .3), q, 9, (SHELL, TRIM, HULL)[i])
        for i in range(4):
            k.box(.84, 1.66, -half - .33, -half + .02, 1.2 + 2.1 * i, 1.26 + 2.1 * i, TRIM)


def edges(k, h, e, gates):
    """A rail with an opening on each side, never in the middle; a line of light at its foot."""
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            y, up = -e + .5, h + .02 * q
            for a, b in ((-e + .3, at - 7), (at + 7, e - .3)):
                tube(k, (a, y + .36, up + .10), (b, y + .36, up + .10), .045, (CYAN, MAG)[q % 2])
                if k.near:
                    with fine(k):
                        railing(k, a, b, y, h, up)
                    continue
                stand(k, a, b, y - .3, y + .3, h, up + .18, TRIM)
                k.box(a, b, y - .06, y + .06, up + 1.04, up + 1.14, TRIM)
            for x in (at - 7, at + 7):
                if k.near:
                    with fine(k):
                        gatepost(k, x, y, h, q)
                else:
                    stand(k, x - .4, x + .4, y - .4, y + .4, h, h + 2.3, TRIM)
                tube(k, (x, y + .44, h + .3), (x, y + .44, h + 2.1), .05, (CYAN, MAG)[q % 2])


def gatepost(k, x, y, h, q):
    """At an opening of the rail: a post of the services. A foot of stone, four angles with panels set back between them, a
    door, blades, a groove where the tube is, a lid that throws the rain."""
    with k.at(x, y, h):
        soft_box(k, -.48, .48, -.48, .40, -.03, .16, DECK, r=.035, n=2)
        for sx in (-1, 1):
            for sy in (-1, 1):
                a, b = sorted((sx * .39, sx * .30)), sorted((sy * .39, sy * .30))
                soft_box(k, *a, *b, .155, 2.15, TRIM, r=.022)
                bolt(k, sx * .44, sy * .40 - .04, .16, .021, .018)
            # The sides: a panel, a band of blades under the lid.
            with k.at(turn=-sx * PI / 2 + PI):
                soft_box(k, -.29, .29, -.352, -.25, .20, 1.62, SHELL, r=.015)
                k.box(-.31, .31, -.33, -.32, 1.6, 2.15, UNDER)
                less(k, 0, 1, 3, 4, 5)
                grille(k, -.30, .30, -.365, 1.68, 2.08, 4)
        # To the walk: a door each side of the groove; to the void, one panel.
        for u0, u1 in ((-.29, -.10), (.10, .29)):
            k.box(u0, u1, .25, .352, .20, 2.05, SHELL)
            less(k, 0, 1, 2)
        k.box(-.12, .12, .25, .33, .15, 2.15, MACHINE)
        less(k, 0, 1, 2, 3, 5)
        for u in (-.085, .055):
            k.box(u, u + .03, .32, .43, .20, 2.12, TRIM)
            less(k, 0, 4 if u > 9 else 2)
        k.box(-.29, .29, -.352, -.25, .20, 2.05, SHELL)
        less(k, 0, 1, 4)
        rod(k, [(.13, .345, .95), (.13, .378, .97), (.13, .378, 1.13), (.13, .345, 1.15)], .009, 4)
        soft_box(k, -.44, .44, -.44, .42, 2.14, 2.20, TRIM, r=.02, under=True)
        k.loft([(square(0, 0, .80), 2.195), (square(0, 0, .72), 2.235), (square(0, 0, .30), 2.30)], TRIM, flags=(2,))
        less(k, -2)


def seller(k, x, y, h, turn, i, mat):
    """A machine that sells: a case on four feet, its window set back in a round frame, rows of tins, keys, a tray."""
    with k.at(x, y, h, turn):
        for u in (-.46, .46):
            for v in (-.26, .30):
                k.box(u - .04, u + .04, v - .04, v + .04, -.01, .11, TRIM)
                less(k, 0, 1)
        soft_box(k, -.55, .55, -.32, .40, .10, 1.95, mat, r=.04, n=2, under=True)
        # Its door, a frame round the window and the tray.
        w0, w1, z0, z1 = -.47, .22, .74, 1.80
        for a, b, c, d in ((-.53, .53, z1, 1.92), (-.53, .53, .60, z0), (-.53, .53, .13, .34)):
            soft_box(k, a, b, -.41, -.30, c, d, mat, r=.018, under=c > .7)
        for a, b in ((-.53, w0), (w1, .53)):
            k.box(a, b, -.408, -.30, z0 - .01, z1 + .01, mat)
            less(k, 0, 1, 4)
        for a, b in ((-.53, -.36), (.12, .53)):
            k.box(a, b, -.405, -.30, .335, .605, mat)
            less(k, 0, 1, 4)
        board(k, (w0, -.345, z0), (w1 - w0, 0, 0), (0, 0, z1 - z0), (SCREEN, SHEET, STALL)[i % 3], (CYAN, MAG, ACID, 6)[i % 4], ((1.6, 2) if i % 3 == 0 else (2, 2.4) if i % 3 == 1 else (1.6, 2)), .03)
        less(k, 1, 2, 3, 4, 5)
        for j in range(4):
            z = z0 + .02 + .262 * j
            k.box(w0, w1, -.385, -.345, z, z + .022, TRIM)
            less(k, 3, 4, 5)
            for t in range(4):
                u = w0 + .10 + .163 * t
                if j < 3 and (t * 5 + j * 3 + i) % 6:
                    k.loft([(ring(u, -.366, .034, 6), z + b) for b in (.02, .15)], (SHELL, HULL, DECK, SHELL)[(j + t // 2 + i) % 4], TRIM, flags=(2,))
                    less(k, -2)
        # The tray and its flap.
        k.box(-.36, .12, -.33, -.32, .34, .60, UNDER)
        less(k, 0, 1, 3, 4, 5)
        k.box(-.35, .11, -.385, -.365, .44, .595, TRIM)
        with k.wall((0, -.41), (1, -.41)):
            k.box(.27, .49, 1.18, 1.66, -.004, .012, TRIM)
            less(k, 0)
            for a in range(3):
                for b in range(2):
                    k.box(.300 + .058 * a, .342 + .058 * a, 1.26 + .10 * b, 1.32 + .10 * b, .010, .022, DECK)
                    less(k, 0)
            k.box(.30, .46, 1.51, 1.62, .010, .018, MACHINE)
            less(k, 0)
            k.box(.33, .43, .92, 1.08, -.004, .018, DECK)
            less(k, 0)


def vent(k, x, y, h, q):
    """Where the deep breathes: a low round-cornered curb with a grating of blades, a horn, a mast of light."""
    soft_box(k, x - 1.6, x + 1.6, y - 1.6, y + 1.6, h, h + .10, TRIM, r=.02)
    for a in range(4):
        with k.at(x, y, h, a * PI / 2):
            soft_box(k, -1.52, 1.20, -1.52, -1.20, .09, .52, DECK, r=.05)
            k.box(-1.1, .8, -1.525, -1.51, .17, .38, UNDER)
            less(k, 0, 1, 3, 4, 5)
            grille(k, -1.1, .8, -1.545, .17, .38, 3, TRIM, .012)
    for i in range(7):
        u = x - 1.05 + .35 * i
        k.box(u - .014, u + .014, y - 1.2, y + 1.2, h + .28, h + .40, TRIM)
        less(k, 0, 2, 4)
    for a in ((0,) if q == CYAN else (1,)):
        with k.at(x, y, h, a * PI + PI / 4):
            z = 1.05 + .28 * a
            rod(k, bent([(.95, 0, .30), (.95, 0, z), (1.30, 0, z)], .26, 2), .15, 9, (HULL, SHELL)[a])
            with k.frame(Matrix.Translation((1.29, 0, z)) @ Matrix.Rotation(PI / 2, 4, "Y")):
                k.lathe([(.185, -.03), (.185, .04), (.12, -.01)], 10, TRIM)
                less(k, -2)
            k.lathe([(.21, .39), (.21, .43)], 10, TRIM, (.95, 0))
            less(k, -2)
    spun(k, [(.14, h + .30), (.14, h + .62), (.09, h + .74)], 10, TRIM, (x, y))
    tube(k, (x, y, h + .7), (x, y, h + 4.6), .07, q)
    rod(k, [(x + .115, y, h + .66), (x + .115, y, h + 4.62)], .018, 5)
    for z in (1.6, 3.1, 4.6):
        k.box(x - .085, x + .135, y - .085, y + .085, h + z, h + z + .03, TRIM)


def fittings(k, h, r):
    """What stands about: strings of lanterns over the walks, machines that sell, benches, vents."""
    with fine(k):
        for i, y in enumerate((9, 17, 25, 33, 41, 48)):
            pole(k, -3.2, y, h, 6.4, box=PI / 2 if i % 2 else None)
            lampions(k, (-3.2, y, h + 6.3), (-16.4, y + r.uniform(-2, 2), h + 7.2), 1.1, 7)
        for i, x in enumerate((9, 19, 29, 39, 48)):
            pole(k, x, 2.7, h, 6.2, box=PI if i % 2 else None)
            lampions(k, (x, 2.7, h + 6.1), (x + r.uniform(-2, 2), -12.6, h + 6.6), 1.1, 7)
        for i, (x, y, t) in enumerate(((2.2, 47, 0), (3.5, 47, 0), (4.8, 47, 0), (-21, -11.2, PI), (-22.3, -11.2, PI), (48.4, 24, -PI / 2), (48.4, 25.3, -PI / 2))):
            seller(k, x, y, h, t, i, SHELL if i % 2 else HULL)
        for x, y, t in ((6, 8, 0), (13, 8, 0), (6, 30, .5), (14, 26, .5), (-8, -30, 1.57), (-1, -30, 1.57), (34, 12, 0), (42, 30, 1.2)):
            bench(k, x, y, h, t)
        for x, y in ((8.6, 8), (-20.2, -11.2), (6, 47), (36.4, 12)):
            bin_(k, x, y, h, SHELL)
        for x, y in ((12, 17), (31, 24), (4, -34), (22, -38), (38, -33)):
            vent(k, x, y, h, (CYAN, MAG)[int(x) % 2])


# ---- The crust: from the deck down into the streets, by the hundred ----

def core(k, q, tall, h, wall=PLATES):
    """The mass something is hung on, its foot buried."""
    with k.heap("body"):
        k.loft([(rect(*q), -0.35 * tall), (rect(*q), 0), (rect(*q), h)], [UNDER, wall], ROOF, TRIM)


def tray(k, q, z0, z1, r, open_=(1, 1, 1, 1), full=.8, wall=STONE, which=None, storey=4.0, bare=False):
    """One tray of flats, hung on what is behind it: its body, what has been made of its fronts (-y, +x, +y, -x)."""
    k.box(*q, z0, z1, wall, ROOF)
    if k.far:
        return
    c = rect(*q)
    for i in range(4):
        if open_[i]:
            a, b = c[i], c[(i + 1) % 4]
            l = math.dist(a, b)
            with k.wall(a, b):
                if k.near and not bare:
                    balconies(k, l, z0, z1, r, full, storey)
                if which is not None:
                    tube(k, (.2, z0 - .22, .1), (l - .2, z0 - .22, .1), k.by(.12, .16, .2), which)


def stack(k, q0, out, z0, top, r, reach, roofs=True, which=None, most=51.4, floors=(2, 3, 3, 4, 5)):
    """A pile of trays, each further out over the street than the last; out: the sides that look on it."""
    z, n, q = z0, 0, q0
    while z < top - 5:
        z1 = min(z + 4.0 * r.choice(floors), top)
        if top - z1 < 6:
            z1 = top
        o = reach * max(0.0, (z - z0) / max(top - z0, 1)) ** 1.2 + (r.uniform(-1.6, 1.8) if n else 0)
        g = r.uniform(-.6, .8)
        lim = lambda v: max(-most, min(most, v))
        q = (lim(q0[0] - (o if out[3] else g)), lim(q0[1] + (o if out[1] else g)), lim(q0[2] - (o if out[0] else g)), lim(q0[3] + (o if out[2] else g)))
        tray(k, q, z, z1 - 1.3, r, out, r.uniform(.6, .9), r.choice((STONE, STONE, PIERS, PLATES)), which if n and r.random() < .30 else None)
        if not k.far:
            # A dark storey between two trays, where the ducts run.
            k.box(q0[0] + .8, q0[1] - .8, q0[2] + .8, q0[3] - .8, z1 - 1.35, z1 + .05, TRIM)
            less(k, 0, 1)
        z, n = z1, n + 1
    if roofs:
        roof(k, q, z - 1.3, r, which)
    return q, z - 1.3


def struts(k, a, b, z, out, n, down=8.0):
    """In the frame of a wall: what bears that which leans out."""
    l = b - a
    for i in range(n):
        u = a + l * (i + .5) / n
        k.bar((u, z - down, -.1), (u, z, out), .5, .5, TRIM)


def coped(k, p, z, r, which=None, sheet=0.0):
    """A roof whose kerb stands just outside its edge: over its corners it leaves the whole of it in the dark. sheet:
    how far inside it a second skin begins, where the neighbours come over its corners."""
    heap = k.heaps[k.into]
    n = len(heap)
    roof(k, p, z, r, which)
    if not k.near:
        return
    del heap[n:n + 4]
    hairs, o = k.slack.getstate(), rect(*p)
    out, in_ = grown(o, .32), grown(o, -.03)
    v = [(x, y, q) for q in (z - .4, z + 1.0) for e in (out, in_) for x, y in e]
    f = []
    for a in range(4):
        b = (a + 1) % 4
        f += [((a, b, 8 + b, 8 + a), PLATES, 0, None), ((4 + b, 4 + a, 12 + a, 12 + b), PLATES, 0, None), ((8 + a, 8 + b, 12 + b, 12 + a), TRIM, 0, None), ((b, a, 4 + a, 4 + b), PLATES, 0, None)]
    k.put(v, f)
    if sheet:
        stand(k, p[0] + sheet, p[1] - sheet, p[2] + sheet, p[3] - sheet, z, z + .12, TRIM, ROOF)
    k.slack.setstate(hairs)


def room(k, p, z0, z1, wall=STONE, mast=0.0):
    """Middle and far: what stands on a roof, as one plain room towards its outer corner, perhaps a mast."""
    if k.near:
        return
    a, b = [(u, v) if abs(u) > abs(v) else (v, u) for u, v in (p[:2], p[2:])]
    q = sorted((lerp(*a, .08), lerp(*a, .80))) + sorted((lerp(*b, .08), lerp(*b, .52)))
    stand(k, *q, z0, z1, wall, ROOF)
    if mast:
        k.mast(lerp(*a, .15), lerp(*b, .6), z0 - .1, .45, mast - z0)


def skin(k, o, z, mat):
    """The top alone of something, for what is seen from far above. z: one height, or one to each corner."""
    n, zs = len(o), z if isinstance(z, (list, tuple)) else [z] * len(o)
    v = [(x, y, h - 1.0) for (x, y), h in zip(o, zs)] + [(x, y, h) for (x, y), h in zip(o, zs)]
    k.put(v, [(tuple(range(n, 2 * n)), mat, 0, None), (tuple(reversed(range(n))), mat, 0, None)] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), mat, 0, None) for i in range(n)])
    s = k.heaps[k.into][-1]
    s.f = s.f[:1]


def quilt(k, q, z, n, r, tones=(PLATES, SHELL, MACHINE, HULL, DECK, PLATES, SHELL, HULL, MACHINE, STONE)):
    """What people have put on a roof, from afar: patches of all colours in a row, two triangles each."""
    x0, x1, y0, y1 = q
    last = None
    for i in range(n):
        a, b, c, d = (i + r.uniform(.03, .14)) / n, (i + 1 - r.uniform(.03, .14)) / n, r.uniform(.05, .32), r.uniform(.68, .95)
        last = r.choice([m for m in tones if m != last])
        a, b, c, d = (a, b, c, d) if x1 - x0 > y1 - y0 else (c, d, a, b)
        skin(k, rect(lerp(x0, x1, a), lerp(x0, x1, b), lerp(y0, y1, c), lerp(y0, y1, d)), z + r.uniform(.6, 1.6), last)


HUES = ((MAG, CYAN), (CYAN, MAG), (ACID, RED), (MAG, ACID), (CYAN, RED))


def hung(k, sides, z0, z1, r, hues, n, wide=(2.0, 3.0), out=.4):
    """Signs hung out over the streets. sides: (a, b) of the walls that take them."""
    for i in range(n):
        a, b = sides[i % len(sides)]
        l = math.dist(a, b)
        lo = r.uniform(z0, lerp(z0, z1, .45))
        hi = min(z1, lo + r.uniform(12, 26))
        with k.wall(a, b):
            blade(k, l * r.uniform(.12, .88), lo, hi, out, r.uniform(*wide), hues[i % 2] if r.random() < .7 else r.choice((MAG, CYAN, ACID, RED)), .4)


def court(k, p, s):
    """The racks: eight piles round a well without a floor, no two of a height, bridges across it."""
    r = random.Random(s * 7 + 1)
    hues, e = HUES[s % 5], 47.0
    w = [r.uniform(15, 19) for _ in range(4)]
    x0, x1, y0, y1 = -w[0], w[1], -w[2] + 2, w[3] - 2
    with k.heap("body"):
        k.loft([(rect(-e, e, -e, e), -31.5), (rect(-e, e, -e, e), 0), (rect(-e, e, -e, e), 34)], [UNDER, PIERS], ROOF, TRIM)
    with k.heap("cut"):
        k.box(x0, x1, y0, y1, 6 if not k.far else 14, 60, STONE, UNDER)
    a, b, c, f = lerp(-e, x1, r.uniform(.4, .6)), lerp(-e, y1, r.uniform(.4, .6)), lerp(x0, e, r.uniform(.4, .6)), lerp(y0, e, r.uniform(.4, .6))
    piles = [((-e, a, -e, y0), (1, 0, 0, 1)), ((a, x1, -e, y0), (1, 0, 0, 0)), ((x1, e, -e, b), (1, 1, 0, 0)), ((x1, e, b, y1), (0, 1, 0, 0)),
             ((c, e, y1, e), (0, 1, 1, 0)), ((x0, c, y1, e), (0, 0, 1, 0)), ((-e, x0, f, e), (0, 0, 1, 1)), ((-e, x0, y0, f), (0, 0, 0, 1))]
    tops = [57, 62, 66, 69, 72, 75, 60, 76]
    r.shuffle(tops)
    with laid(k):
        for (q, out), top in zip(piles, tops):
            if k.far:
                k.box(*q, 33, top, STONE, r.choice((ROOF, PLATES, ROOF, MACHINE, DECK)))
                less(k, 0)
                if top < 68:
                    quilt(k, (lerp(*q[:2], .1), lerp(*q[:2], .75), lerp(*q[2:], .15), lerp(*q[2:], .7)), top, 1, r)
                if top > 71:
                    room(k, q, top, top + 4.5, PLATES, 84 if top > 75 else 0)
                continue
            hue = r.choice(hues)
            q1, z = stack(k, q, out, 33.5, top - 4, r, 6.5, False, hue)
            coped(k, q1, z, r, hue)
            if top > 71:
                room(k, q, z, top + 4.5, PLATES, 84 if top > 75 else 0)
        for x, y in ((x0 - 1, y1 + 1), (x1 + 1, y0 - 1)) if not k.near else ():
            # The heads of the two pylons of the well.
            stand(k, x - 3.2, x + 3.2, y - 3.2, y + 3.2, k.by(0, 73, 56), 82, PLATES, ROOF)
        if not k.far:
            # The low fronts, and what bears the trays over them.
            for i, (q, out) in enumerate(piles):
                cc = rect(*q)
                for j in range(4):
                    if out[j]:
                        with k.wall(cc[j], cc[(j + 1) % 4]):
                            l = math.dist(cc[j], cc[(j + 1) % 4])
                            if k.near:
                                balconies(k, l, 10, 33, r, .5, 4.6)
                            struts(k, 0, l, 41, 3.0, k.by(3, 2, 0), 12)
            for i, (x, y) in enumerate(((x0 - 1, y1 + 1), (x1 + 1, y0 - 1), (-48.5, r.uniform(-24, -8)), (r.uniform(8, 24), -48.5), (48.5, r.uniform(-8, 20)))):
                pylon(k, x, y, 5.2 if i < 2 else 4.4, 6 if i < 2 else 0, r.uniform(74, 79) if i < 2 else r.uniform(60, 76), r, hues[i % 2] if i in (0, 3) else None, i < 2)
            for i, z in enumerate((16, 27, 40, 52)):
                u = r.uniform(.2, .8)
                q = (x0 - 1, x1 + 1, lerp(y0, y1, u) - 1.6, lerp(y0, y1, u) + 1.6) if i % 2 else (lerp(x0, x1, u) - 1.6, lerp(x0, x1, u) + 1.6, y0 - 1, y1 + 1)
                k.box(*q, z, z + 1.5, PLATES, ROOF)
                if i % 2:
                    tube(k, (q[0], q[2] - .15, z + .2), (q[1], q[2] - .15, z + .2), .13, hues[1])
                else:
                    tube(k, (q[0] - .15, q[2], z + .2), (q[0] - .15, q[3], z + .2), .13, hues[0])
            cable(k, (x0 - 1, y1 + 1, 77), (x1 + 1, y0 - 1, 75), 7, .12)
        o = rect(-49.6, 49.6, -49.6, 49.6)
        hung(k, [(o[i], o[(i + 1) % 4]) for i in range(4)], 14, 72, r, hues, k.by(8, 6, 2), out=1.0)
        if s % 2 == 0 or k.near:
            i = s % 4
            with k.wall(o[i], o[(i + 1) % 4]):
                screen(k, 40, 56, 44, 66, 4.3, r.choice((0, 1, 2, 4)))


def terrace(k, p, s):
    """Racks in steps: from low yards on one side, storey upon storey back to a high corner, each roof a yard for
    those over it."""
    r = random.Random(s * 5 + 2)
    hues, e, tall = HUES[(s + 1) % 5], 48.0, 100
    with k.heap("body"):
        o = rect(-e, e, -e, e)
        k.loft([(o, -35), (o, 0), (o, 30)], [UNDER, PIERS], ROOF, TRIM)
    cuts = [-e, -25, -4, 16, e]
    tops = [(40, 48, 58, 68), (46, 56, 66, 79), (52, 63, 74, 82)]
    rows = [-e, -17, 15, e]
    with laid(k):
        for j in range(3):
            for i in range(4):
                q = (cuts[i], cuts[i + 1], rows[j], rows[j + 1])
                top = tops[j][i] + r.uniform(-3, 3)
                if k.far:
                    k.box(*q, 29, top, STONE, (ROOF, PLATES, MACHINE, ROOF, DECK)[(3 * i + 2 * j + s) % 5])
                    less(k, 0)
                    if tops[j][i] > 73:
                        room(k, q, top, tops[j][i] + 5, PLATES)
                    continue
                out = (j == 0, i == 3, j == 2, i == 0)
                hue = r.choice(hues)
                q1, z = stack(k, q, out, 29.5, top, r, 5.0, False, hue, floors=(2, 3, 4))
                coped(k, q1, z, r, hue, 1.3)
                # What rises over the neighbour looks on its yard.
                if k.near:
                    c = rect(*q1)
                    for side, there in ((3, i > 0 and tops[j][i - 1]), (0, j > 0 and tops[j - 1][i])):
                        if there and z - there > 6:
                            with k.wall(c[side], c[(side + 1) % 4]):
                                balconies(k, math.dist(c[side], c[(side + 1) % 4]), there + 1, z - .5, r, .75)
        if k.far:
            # (The pylon in the middle, with its head.)
            stand(k, 14.8, 21.2, 10.8, 17.2, 62, 86.7, PLATES, ROOF)
        else:
            for i, (x, y) in enumerate(((49.4, 44), (-14, 49.4), (18, 14))):
                pylon(k, x, y, 5.0, 0 if i < 2 else 30, (78, 72, 81)[i], r, hues[i % 2], i == 2)
            for i in range(k.by(5, 2, 0)):
                a, b = (r.uniform(-40, -10), r.uniform(-40, 30), 62), (r.uniform(10, 40), r.uniform(10, 40), 88)
                cable(k, a, b, 5, .09)
            if k.near:
                # Stairs of iron from yard to yard.
                for i in range(3):
                    x, y = cuts[i + 1] - 2.0, r.uniform(-40, 0)
                    k.bar((x - 7, y, tops[0][i] - 1), (x, y, tops[0][i + 1] - 2), 1.6, .4, TRIM)
        o = rect(-49.6, 49.6, -49.6, 49.6)
        hung(k, [(o[1], o[2]), (o[0], o[1]), (o[2], o[3])], 14, 84, r, hues, k.by(8, 5, 1), out=1.0)
        with k.wall((-20, 14.6), (12, 14.6)):
            screen(k, 6, 28, 68 if not k.far else 70, 82, 2.0, 1 + s % 4)


def works(k, p, s):
    """What feeds the racks: halls of plant under a roof of tanks and coolers, glass houses lit violet, mains thick as
    a street, a tower of louvres that smokes."""
    r = random.Random(s * 3 + 4)
    hues, e = HUES[(s + 2) % 5], 48.5
    with k.heap("body"):
        o = rect(-e, e, -e, e)
        k.loft([(o, -29.7), (o, 0), (o, 44)], [UNDER, PLATES], ROOF, TRIM)
    halls = [(-e, -6, -e, 4, 58), (-2, e, -e, -14, 64), (2, e, -8, 20, 54), (-e, -14, 10, e, 66), (-8, e, 26, e, 60)]
    with laid(k):
        for i, (x0, x1, y0, y1, z) in enumerate(halls):
            z += r.uniform(-2, 2) if k.near else 2
            k.box(x0, x1, y0, y1, 43.5, z, (PLATES, MACHINE, PIERS, STONE, PLATES)[i], ROOF if not k.far else (ROOF, TRIM, DECK, PLATES, ROOF)[i])
            less(k, 0)
            if i == 3:
                room(k, (x0, x1, y0, y1), z, z + 7, PLATES)
            if k.far and i < 4:
                if i == 1:
                    stand(k, x0 + 1, x1 - 1, y0 + 2, y1 - 2, z, z + 6, MACHINE, DECK)
                    quilt(k, (x0 + 1, x1 - 1, y0 + 2, y1 - 2), z + 6, 5, r, (MACHINE, SHELL, TRIM, PLATES))
                elif i == 2:
                    board(k, (x0 + 2, y0 + 2, z + 4.0), (x1 - x0 - 4, 0, 0), (0, y1 - y0 - 4, 0), TUBE, GROW, (x1 - x0 - 4, y1 - y0 - 4), .2)
                    less(k, 1, 2, 3, 4, 5)
                else:
                    quilt(k, (x0, x1, y0, y1), z, 5 if i == 0 else 2, r)
                continue
            if i in (0, 3):
                coped(k, (x0, x1, y0, y1), z, r, hues[0])
            elif i == 1:
                # Coolers in rows, their fans turned to the sky.
                n = k.by(5, 3, 0)
                for a in range(n):
                    for b in range(2):
                        x, y = lerp(x0 + 5, x1 - 5, a / max(1, n - 1)), lerp(y0 + 8, y1 - 8, b)
                        stand(k, x - 4.2, x + 4.2, y - 6, y + 6, z, z + 5.5, MACHINE, TRIM)
                        k.lathe([(3.6, z + 5.4), (3.2, z + 7.2), (0, z + 6.2)], k.by(12, 6, 3), [SHELL, TRIM], (x, y))
                        less(k, -1)
            elif i == 2:
                # A glass house from end to end.
                board(k, (x0 + 2, y0 + 2, z + 4.0), (x1 - x0 - 4, 0, 0), (0, y1 - y0 - 4, 0), TUBE, GROW, (x1 - x0 - 4, y1 - y0 - 4), 4, edge=BANDS)
                for a in range(k.by(12, 5, 0)):
                    x = lerp(x0 + 2, x1 - 2, a / k.by(11, 4, 1))
                    k.box(x - .2, x + .2, y0 + 1.8, y1 - 1.8, z + 3.9, z + 4.4, TRIM)
                for a in range(k.by(7, 3, 0)):
                    y = lerp(y0 + 2, y1 - 2, a / k.by(6, 2, 1))
                    k.box(x0 + 1.8, x1 - 1.8, y - .18, y + .18, z + 3.9, z + 4.35, TRIM)
            else:
                for a in range(3):
                    x = lerp(x0 + 9, x1 - 9, a / 2)
                    k.lathe([(7.5, z - .1), (7.5, z + 9), (5, z + 11.5), (0, z + 12)], k.by(16, 8, 5), [SHELL, TRIM, TRIM], (x, (y0 + y1) / 2))
                    less(k, -1)
        if k.far:
            k.box(-13, -2, 6, 20, 43, 83, MACHINE, TRIM)
            return
        # The tower that breathes.
        k.box(-13, -1, 6, 20, 43, 82, MACHINE, TRIM)
        for z in (54, 66, 78):
            k.box(-13.8, -.2, 5.2, 20.8, z, z + 1.4, TRIM)
        for x in (-10, -4):
            k.lathe([(2.0, 81), (2.0, 84.6)], k.by(10, 6, 3), TRIM, (x, 13))
        with k.wall((-1, 6), (-1, 20)):
            blade(k, 7, 52, 80, .6, 5, hues[0], .6)
        # Mains, over the edge and down.
        for i in range(k.by(5, 3, 0)):
            x = -44 + 6.5 * i
            k.pipe([(x, 2, 60 - i), (x, -50.6, 60 - i), (x, -50.6, -28)], 1.5, k.by(8, 5, 3), (SHELL, HULL, TRIM, SHELL, HULL)[i])
            less(k, -1, -2)
        for i in range(k.by(4, 2, 0)):
            y = 30 + 5 * i
            k.pipe([(12, y, 58 + i), (50.8, y, 58 + i), (50.8, y, -28)], 1.3, k.by(8, 5, 3), (HULL, TRIM, SHELL, HULL)[i])
            less(k, -1, -2)
        c = rect(-e, e, -e, e)
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                if k.near:
                    balconies(k, 40, 12 + 5 * i, 32 + 5 * i, r, .55, 5)
                    for j in range(4):
                        panel(k, 46 + 12 * j, 54 + 12 * j, r.uniform(8, 14), r.uniform(24, 40), r.uniform(1, 2.4), r.choice((MACHINE, STONE, SHELL, PLATES)), TRIM)
                tube(k, (1, 43.2, .4), (96, 43.2, .4), k.by(.14, .18, .2), hues[i % 2])
        o = rect(-49, 49, -49, 49)
        hung(k, [(o[i], o[(i + 1) % 4]) for i in (1, 2, 3)], 12, 58, r, hues, k.by(6, 4, 0), out=1.2)


def vaults(k, p, s):
    """Two bars of flats that lean apart from one another, a street of stalls slung between them storey over storey,
    screens at its ends."""
    r = random.Random(s * 9 + 5)
    hues, e = HUES[(s + 3) % 5], 48.0
    with k.heap("body"):
        o = rect(-e, e, -e, e)
        k.loft([(o, -33.2), (o, 0), (o, 26)], [UNDER, PIERS], ROOF, TRIM)
    with laid(k):
        for side, top in ((-1, 75), (1, 68)):
            y0, y1 = (-e, -13) if side < 0 else (13, e)
            for i, (x0, x1) in enumerate(((-e, -17), (-17, 14), (14, e))):
                t = top + (0, 8, -7)[i] * side * -1
                if t > 74:
                    room(k, (x0, x1, y0, y1), t - (1.4 if not k.far else 0), t + 3.5, PLATES, t + 10 if t < 80 else 0)
                if k.far:
                    k.box(x0, x1, y0 - (4 if side < 0 else 0), y1 + (4 if side > 0 else 0), 25, t, STONE, (ROOF, PLATES, MACHINE, DECK, ROOF, PLATES)[i + 3 * (side > 0)])
                    less(k, 0)
                    quilt(k, (x0, x1, y0, (y0 + y1) / 2), t, 2, r)
                    quilt(k, (x0, x1, (y0 + y1) / 2, y1), t, 2, r)
                    continue
                q, z = stack(k, (x0, x1, y0, y1), (side < 0, i == 2, side > 0, i == 0), 25.5, t, r, 6.0, False, hues[i % 2], floors=(3, 4, 5))
                coped(k, q, z, r, hues[i % 2])
        if k.far:
            k.box(-e, e, -13, 13, 25, 50, PLATES, ROOF)
            quilt(k, (-e, e, -13, 13), 50, 7, r)
            return
        # The street between: decks, stalls lit from end to end.
        for j, z in enumerate((26, 38, 50)):
            q = (-e + 3 * j, e - 4 * j, -13.2, 13.2)
            if j:
                k.box(q[0], q[1], -5, 5, z - 1, z, PLATES, DECK)
            if k.near:
                l = q[1] - q[0] - 2
                for n, (a, b) in enumerate((((q[1], -12.98), (q[0], -12.98)), ((q[0], 12.98), (q[1], 12.98)))):
                    with k.wall(a, b):
                        for u in range(2):
                            board(k, (1 + u * l / 2, z + .2, .1), (l / 2, 0, 0), (0, 3.4, 0), STALL, 3 * j + n + 7 * u, (l / 2, 3.4), .1)
                            less(k, 1)
            tube(k, (q[0], -5.1, z - .5), (q[1], -5.1, z - .5), .13, hues[0])
            tube(k, (q[0], 5.1, z - .5), (q[1], 5.1, z - .5), .13, hues[1])
        for i in range(k.by(7, 3, 0)):
            x = lerp(-42, 40, i / k.by(6, 2, 1))
            k.box(x - 1.3, x + 1.3, -14, 14, 58 + 3 * (i % 3), 59.4 + 3 * (i % 3), PLATES, ROOF)
            if k.near:
                lanterns(k, (x + 3, -13, 48), (x + 4, 13, 49), 2, 6, .35)
        for side, hue in ((-1, 1), (1, 2)):
            with k.wall((side * 49.6, -11 * side), (side * 49.6, 11 * side)):
                screen(k, 2, 20, 30, 54, 1.6, hue)
        for i, (x, y) in enumerate(((-30, -49.6), (22, 49.6), (49.6, -30))):
            pylon(k, x, y, 4.6, 0, (72, 64, 66)[i], r, hues[i % 2] if i < 2 else None, False)
        o = rect(-50, 50, -50, 50)
        hung(k, [(o[0], o[1]), (o[2], o[3])], 14, 66, r, hues, k.by(8, 5, 0), out=1.0)


# ---- Towers: from the floor of the streets up; the crust hides them to about 90 m ----

def rooted(k, o, z1, tall, wall=PLATES, top=ROOF, apart=False):
    """What stands in the crust, its foot buried; apart: away from the rest."""
    with laid(k) if apart else k.heap("body"):
        k.loft([(o, -0.35 * tall), (o, 0.0), (o, z1)], [UNDER, wall], top, TRIM)


def pods(k, q, z0, z1, r, n):
    """Rooms pushed out of the fronts of a tray, here and there; a ledge over and under it."""
    c = rect(*q)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        with k.wall(a, b):
            e = .04 * (i % 2)
            k.box(-.8, l + .8, z0 - .5 + e, z0 + .5 + e, -SUNK, 1.0 - e, TRIM)
            less(k, 0)
            for _ in range(n):
                w, f = r.uniform(4, 11), 4.0 * r.randrange(max(1, int((z1 - z0) / 4)))
                u = r.uniform(0, max(.1, l - w))
                k.box(u, u + w, z0 + f + r.uniform(.2, .5), z0 + f + 4 * r.choice((1, 1, 2)) - r.uniform(.2, .5), -SUNK, r.uniform(1.2, 3.2), r.choice((STONE, BANDS, SHELL, PIERS, HULL)), r.choice(PAINTS))
                less(k, 0)


def cluster(k, cx, cy, w, d, z, floors, r, hues, body=(STONE, PIERS, STONE, PLATES), roofs=True):
    """Trays hung one over the other round a pylon, askew."""
    q = None
    for j in range(floors):
        a, b = w * r.uniform(.86, 1.12), d * r.uniform(.86, 1.12)
        u, v = cx + r.uniform(-3, 3), cy + r.uniform(-3, 3)
        q, t = (u - a, u + a, v - b, v + b), 4.0 * r.choice((2, 3, 3, 4))
        k.box(*q, z, z + t, body[j % len(body)] if r.random() < .8 else BANDS, ROOF)
        if not k.far:
            if k.near:
                pods(k, q, z, z + t, r, 4)
            if j in (0, floors - 1):
                c = rect(*q)
                for i in range(4):
                    e = [(x + (.9 if x > u else -.9), y + (.9 if y > v else -.9)) for x, y in (c[i], c[(i + 1) % 4])]
                    tube(k, (*e[0], z - .9), (*e[1], z - .9), k.by(.32, .40, .5), hues[j > 0])
            k.box(q[0] + 3, q[1] - 3, q[2] + 3, q[3] - 3, z + t - .1, z + t + 2.4, TRIM)
            less(k, 0, 1)
        z += t + 2.3
    if roofs and k.near:
        roof(k, q, z - 2.3, r)
    return z


def shafts(k, pyl, tall, r, hues):
    """Pylons side by side, tied; the first is what all the rest is one with."""
    for i, (x, y, w, h) in enumerate(pyl):
        o = facet(square(x, y, w), w * .2)[0] if not k.far else square(x, y, w)
        rooted(k, o, h, tall, PLATES, ROOF, i > 0)
        with laid(k):
            if k.far:
                continue
            for a in range(4):
                with k.at(x, y, 0, a * PI / 2):
                    k.box(-w * .13, w * .13, -w / 2 - .8, -w / 2 + .2, 30, h - 4, TRIM)
                    less(k, 0, 4)
                    if a in (0, 2) and i < 2:
                        tube(k, (0, -w / 2 - 1.1, 60), (0, -w / 2 - 1.1, h - 6), k.by(.35, .45, .6), hues[i])
            if k.near:
                z = 70
                while z < h - 10:
                    k.prism(square(x, y, w + 1.8), z, z + 2.2, TRIM, TRIM, TRIM)
                    z += r.uniform(24, 46)


def crown(k, x, y, w, h, r, hue):
    """The head of a pylon: frames, hoops of light, masts."""
    for i in range(3):
        z = h + 3 + 7 * i
        c = square(x, y, w + 4 - i)
        for a in range(4):
            tube(k, (*c[a], z), (*c[(a + 1) % 4], z), k.by(.3, .4, .6), hue)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        k.box(x + sx * w * .45 - .4, x + sx * w * .45 + .4, y + sy * w * .45 - .4, y + sy * w * .45 + .4, h - .2, h + 20, TRIM)
        less(k, 0)
    k.box(x - w * .3, x + w * .3, y - w * .3, y + w * .3, h - .1, h + 14, MACHINE, TRIM)
    less(k, 0)


def ads(k, spots, r, hues, wide, high):
    """Great signs on a tower. spots: (x, y, turn, foot): each hung out from there."""
    for i, (x, y, turn, z) in enumerate(spots):
        w, h = r.uniform(*wide), r.uniform(*high)
        with k.at(x, y, 0, turn), k.wall((0, -1), (0, 1)):
            blade(k, 1, z, z + h, 0, w, hues[i % 2], max(.8, w * .12))


def deco(k, p, s):
    """The rack as a tower: three pylons of unequal height on a broad foot, clusters of trays hung on them turn by turn,
    each smaller than the last; at the top a sign as high as a house."""
    r, t = random.Random(s * 11 + 3), 900.0
    hues = HUES[0]
    pyl = [(-15, -11, 14, 815), (17, -8, 13, 740), (-1, 18, 13, 640)]
    foot = facet(rect(-78, 78, -70, 70), 16)[0] if not k.far else rect(-78, 78, -70, 70)
    rooted(k, foot, 60, t, PIERS)
    shafts(k, pyl, t, r, hues)
    with laid(k):
        k.box(-7, 8, -6, 9, 10, 650, BANDS, ROOF)
        less(k, 0)
        for i, (q, z0, z1) in enumerate((((-68, 66, -60, 61), 59.5, 78), ((-57, 58, -52, 49), 77.5, 98))):
            k.box(*q, z0, z1, (STONE, PIERS)[i], ROOF)
            if k.near:
                pods(k, q, z0, z1, r, 6)
                x0, x1, y0, y1 = q
                for a in range(4):
                    huts(k, (x0 + 5 + 29 * a, x0 + 23 + 29 * a, y0 + .8, y0 + 8), z1, r, 1 + a % 2)
        z, n, turn = 104.0, 0, r.uniform(0, TAU)
        while z < 690:
            f = (z - 104) / 600
            big = (1.52 - .98 * f ** .85) * k.by(1, 1.05, 1)
            cx, cy = 9 * math.cos(turn) * big, 9 * math.sin(turn) * big
            if k.far:
                k.box(cx - 30 * big, cx + 30 * big, cy - 26 * big, cy + 26 * big, z, z + 84, (STONE, PIERS, PLATES)[n % 3], ROOF)
                z, turn, n = z + 96, turn + 2.1, n + 1
                continue
            z1 = cluster(k, cx, cy, 30 * big, 26 * big, z, r.choice((3, 3, 4)) if k.near else 4, r, hues, roofs=n % 3 == 0)
            if n % 3 and k.near:
                # (The lid of those that have no yard, a hut or two on it.)
                k.box(cx - 27 * big, cx + 27 * big, cy - 23 * big, cy + 23 * big, z1 - .4, z1 + .5, PLATES, ROOF)
                huts(k, (cx + 13 * big, cx + 26 * big, cy - 22 * big, cy - 4 * big), z1 + .5, r, 2)
                huts(k, (cx - 26 * big, cx - 12 * big, cy + 5 * big, cy + 22 * big), z1 + .5, r, 2)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if k.near else ():
                k.bar((sx * 8, sy * 8, z - 17), (cx + sx * 22 * big, cy + sy * 19 * big, z + .5), 1.8, 1.8, TRIM)
            a = r.choice((0, PI / 2, PI, -PI / 2))
            if k.near or n % 2:
                ads(k, [(cx + math.cos(a) * 31 * big, cy + math.sin(a) * 27 * big, a, z - 6)], r, (hues[n % 2], ACID), (6, 8), (46, 58))
            if n in (1, 3, 4)[:k.by(3, 2, 0)] and big > .8:
                a = (-PI / 2, 0, PI, PI / 2)[(n + s) % 4]
                with k.at(cx + math.cos(a) * 34 * big, cy + math.sin(a) * 30 * big, 0, a), k.wall((0, -17), (0, 17)):
                    screen(k, 4, 30, z + 2, z + 36, 2.5, n, frame=1.0)
            z = z1 + r.uniform(12, 20)
            turn += r.uniform(1.7, 2.5)
            n += 1
        ads(k, [(-9, -11, 0, 730), (-15, -5, PI / 2, 700)][:k.by(2, 2, 1)], r, hues, (9, 10), (84, 100))
        if k.far:
            return
        if k.near:
            crown(k, -15, -11, 14, 815, r, hues[0])
            for i in range(4):
                z = r.uniform(180, 680)
                a = r.uniform(0, TAU)
                cable(k, (8 * math.cos(a), 8 * math.sin(a), z), (62 * math.cos(a), 62 * math.sin(a), 90), 8, .3)
        k.mast(-15, -11, 828, 1.5, 68, 5)


def twin(k, p, s):
    """Those who own it: two black slabs without a sill or a seam, one slid along the other, each cut aslant;
    between them, from the deep to the sky, the only light they show."""
    r, t = random.Random(s), 700.0

    def slab(x0, x1, y0, y1, h, cut, lean):
        o, e = facet(rect(x0, x1, y0, y1), 3.2) if not k.far else (rect(x0, x1, y0, y1), None)
        cx, cy, n = (x0 + x1) / 2, (y0 + y1) / 2, len(o)
        at = lambda z, f: [(cx + (x - cx) * f, cy + (y - cy) * f + lean * z / t) for x, y in o]
        k.loft([(at(-10, 1), -.35 * t), (at(0, 1), 0), (at(0, 1), 50), (at(h * .45, .97), h * .45), (at(h, .87), h)], [UNDER, PLATES, WATER, WATER], TRIM, TRIM, (0,), e)
        top = at(h, .87)
        lo, hi = min(q[0] for q in top), max(q[0] for q in top)
        v = [(x, y, h - .5) for x, y in top] + [(x, y, h + ((x - lo) if cut > 0 else (hi - x)) / (hi - lo) * abs(cut) + .5) for x, y in top]
        k.put(v, [(tuple(reversed(range(n))), TRIM, 0, None), (tuple(range(n, 2 * n)), WATER, 0, None)] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), WATER, 0, None) for i in range(n)])
        return at
    with k.heap("body"):
        a = slab(-56, 44, -29, -4, 610, 78, 6)
        b = slab(-32, 62, 3, 28, 480, -46, -5)
        k.box(-50, 40, -5, 4, -20, 455, TRIM, TRIM)
    with laid(k):
        for x in (-48, 40.4):
            tube(k, (x, -1, 60), (x, -1, 478), k.by(.9, 1.0, 1.4), CYAN)
        if k.far:
            return
        tube(k, (-46, -.5, 456), (40, -.5, 456), .8, CYAN)
        for z, u in ((160, a), (330, a), (470, a), (238, b), (392, b)):
            o = u(z, .985 if z < 300 else .94)
            k.prism(grown(o, 1.0), z, z + 1.4, TRIM, TRIM, TRIM)
            k.prism(grown(o, 1.0), z + 8, z + 9.4, TRIM, TRIM, TRIM)
            k.prism(grown(o, .6), z + 1.2, z + 8.2, MACHINE, TRIM, TRIM)
        # The lift that climbs outside, its cabins alight; a screen as narrow as a banner.
        for x in (6, 16):
            k.box(x, x + 1.2, -33, -26, 40, 560, TRIM)
        for i in range(k.by(9, 4, 0)):
            z = r.uniform(80, 540)
            k.box(7.4, 15.8, -32.6, -27, z, z + 8, BANDS, TRIM)
        with k.wall((-44, -30.2), (-14, -30.2)):
            screen(k, 4, 26, 320, 440, 2.0, s % 5, frame=1.0)
        # The foot: steps of black plate among the roofs.
        for e, z in ((70, 74), (63, 90), (57, 104)):
            o, ee = facet(rect(-e, e, -e * .62, e * .62), 5)
            k.loft([(o, 0 if z == 74 else z - 18), (o, z)], PLATES if z == 74 else WATER, DECK, TRIM, edges=ee)
            m = len(o)
            for i in range(m):
                g = grown(o, .3)
                tube(k, (*g[i], z - 1.4), (*g[(i + 1) % m], z - 1.4), .22, CYAN)
        k.mast(34, -22, 676, 1.2, 22, 5)


def fin(k, p, s):
    """A bar of flats as thin as a blade, eight hundred metres high: storeys in lengths slid one over another, each a
    little shorter, on a foot that fills its block; a sign from top to bottom of one edge."""
    r, t = random.Random(s * 4 + 1), 800.0
    hues = HUES[2]
    f = lambda z: 1.0 - .56 * max(0, z - 60) / 660
    foot = facet(rect(-53, 53, -34, 34), 8)[0] if not k.far else rect(-53, 53, -34, 34)
    rooted(k, foot, 56, t, PIERS)
    with k.heap("body"):
        k.loft([(rect(-44 * f(z) + 2, 34, -13 * f(z), 13 * f(z)), z) for z in (40, 700)], PLATES, ROOF, TRIM)
    with laid(k):
        for i, (q, z0, z1) in enumerate((((-51, 50, -29, 30), 55.5, 68), ((-49, 47, -23, 24), 67.5, 82))):
            k.box(*q, z0, z1, (STONE, PIERS)[i], ROOF)
            if k.near:
                pods(k, q, z0, z1, r, 5)
                for a in range(6):
                    x = q[0] + 4 + 16 * a
                    huts(k, (x, x + 11, q[2] + .6, q[2] + 5.6), z1, r, 1 + a % 2)
                    if a % 2:
                        tank(k, x, q[3] - 3, z1, 1.9, 3.5)
        z, i = 84.0, 0
        while z < 690:
            h = 4.0 * r.choice((9, 11, 13, 16)) if not k.far else 100
            h = min(h, 706 - z)
            g = f(z)
            a, b, d = -48 * g + r.uniform(0, 5), 45 * g + 4 * (1 - g) - r.uniform(0, 5), 19 * g - r.uniform(0, 2)
            q = (a, max(b, 26), -d, d)
            k.box(*q, z, z + h, (PIERS, STONE, PLATES, STONE)[i % 4], ROOF)
            if k.near:
                pods(k, q, z, z + h, r, 11)
                if i % 3 != 1:
                    # Balconies all along, in lengths.
                    for y in range(3, int(h) - 5, 4):
                        for u, v in ((lerp(a, q[1], .02), lerp(a, q[1], r.uniform(.3, .55))), (lerp(a, q[1], r.uniform(.58, .7)), lerp(a, q[1], .97))):
                            o = r.uniform(1.1, 1.8)
                            if r.random() < .75:
                                k.box(u, v, -d - o, -d + SUNK, z + y, z + y + 1.2, r.choice((SHELL, PLATES, HULL, MACHINE)), TRIM)
                                less(k, 4)
                            if r.random() < .75:
                                k.box(u, v, d - SUNK, d + o, z + y, z + y + 1.2, r.choice((SHELL, PLATES, HULL, MACHINE)), TRIM)
                                less(k, 2)
                for y in range(12, int(h) - 7, 12):
                    k.box(a - .4, q[1] + .4, -d - .9, d + .9, z + y - .4, z + y + .5, TRIM)
                k.box(a + 5, q[1] - 5, -d + 2, d - 2, z + h - .1, z + h + 7, MACHINE, TRIM)
                less(k, 0)
            if not k.far:
                for y in (-d - 1.1, d + 1.1):
                    tube(k, (a, y, z - 1), (q[1], y, z - 1), k.by(.32, .4, .5), hues[i % 2])
            z += h + (6.8 if not k.far else 1)
            i += 1
        # The edge: a spine, on it signs one above the other.
        k.box(28, 35, -2.4, 2.4, 20, 752, TRIM)
        for j in range(k.by(5, 5, 2)):
            z0 = 110 + 122 * j if not k.far else 120 + 300 * j
            x = max(34.5, 45 * f(z0) + 4 * (1 - f(z0)) + 1)
            with k.wall((x, -1), (x, 1)):
                blade(k, 1, z0, z0 + (104 if not k.far else 270), .8, 9 - j, (ACID, MAG, RED, CYAN, ACID)[j], 1.8)
        if k.far:
            return
        for j in range(k.by(14, 6, 0)):
            z = 100 + 45 * j
            k.box(26, 36, -3, 3, z, z + 1.4, TRIM)
        d = 19 * f(400) + 1
        with k.wall((-24, -d), (4, -d)):
            screen(k, 0, 28, 400, 440, 3.0, 2, frame=1.0)
        k.mast(31, 0, 751, 1.2, 46, 5)


def arch(k, p, s):
    """A gate: two racks, broad at the foot, lean towards one another and share their last storeys, each of these smaller
    than the one below; under them the wind, and the signs of both sides."""
    r, t = random.Random(s * 6 + 5), 450.0
    hues = HUES[1]
    lean = lambda z: (max(0, min(z, 330)) / 330) ** 1.2
    outer = lambda z: lerp(41, 25, lean(z))
    inner = lambda z: lerp(17, 1, lean(z))
    deep = lambda z: lerp(27, 17, lean(z))
    with k.heap("body"):
        k.loft([(rect(-43, 43, -35, 35), -.35 * t), (rect(-43, 43, -35, 35), 0), (rect(-43, 43, -35, 35), 52)], [UNDER, PIERS], ROOF, TRIM)
        for side in (-1, 1):
            o = lambda z: rect(*sorted((side * (outer(z) - 2), side * inner(z))), 2 - deep(z), deep(z) - 2)
            zs = (44, 120, 180, 240, 300, 330) if not k.far else (44, 180, 330)
            k.loft([(o(z), z) for z in zs], PLATES, ROOF, TRIM)
        k.box(-16, 16, -11, 11, 326, 402, PIERS, ROOF)
    with laid(k):
        for side in (-1, 1):
            z, n = 51.5, 0
            while z < 322 and not k.far:
                h = min(4.0 * r.choice((4, 5, 6)), 332 - z)
                a, b, d = outer(z) - r.uniform(0, 2), inner(z) + .6, deep(z) - r.uniform(0, 2)
                q = (*sorted((side * a, side * b)), -d, d)
                k.box(*q, z, z + h - 3, (STONE, PIERS, PLATES)[n % 3], ROOF)
                if k.near:
                    pods(k, q, z, z + h - 3, r, 4)
                    with k.wall((q[0], -d), (q[1], -d)) if n % 2 else k.wall((q[1], d), (q[0], d)):
                        for y in range(4, int(h) - 6, 4):
                            panel(k, r.uniform(.3, 4), q[1] - q[0] - r.uniform(.3, 5), z + y - .1, z + y + 1.1, r.uniform(1.0, 1.7), r.choice((SHELL, PLATES, HULL, MACHINE)), TRIM)
                if n % 3 == 0:
                    c = rect(*q)
                    for i in range(4):
                        tube(k, (*c[i], z - .3), (*c[(i + 1) % 4], z - .3), k.by(.3, .4, .5), hues[side > 0])
                z += h
                n += 1
        if k.near:
            # The street that goes through: stalls, lamps, bridges from one side to the other.
            for i, z in enumerate((104, 152, 196, 236)):
                b = inner(z) + 1.6
                k.box(-b, b, -9 + 5 * i, -5 + 5 * i, z, z + 3.8, (BANDS, STONE)[i % 2], ROOF)
                lanterns(k, (-b, 12 - 5 * i, z - 12), (b, 12 - 5 * i, z - 11), 2, 6, .35)
            for i in range(7):
                huts(k, (-40 + 11.6 * i, -31 + 11.6 * i, -34.4, -28), 52, r, 1 + i % 2)
                huts(k, (-40 + 11.6 * i, -31 + 11.6 * i, 28, 34.4), 52, r, 1 + (i + 1) % 2)
            for side in (-1, 1):
                with k.wall((side * 15.6, 14 * side), (side * 15.6, -14 * side)):
                    for i in range(4):
                        board(k, (1 + 7 * i, 52.4, .4), (6, 0, 0), (0, 3.4, 0), STALL, i + 5, (6, 3.4), .1)
                        board(k, (1.4 + 7 * i, 56.4, 1), (5.2, 0, 0), (0, 1.3, 0), LETTERS, hues[i % 2], (4, 1), .2)
        for j, (z, h) in enumerate(((332, 18), (352, 20), (374, 20), (396, 17))):
            g = (-21.5 + 3.7 * j, 22 - 4.0 * j, -14.8 + 1.9 * j, 15 - 1.8 * j)
            k.box(*g, z, z + h, (STONE, PIERS, STONE, PLATES)[j], ROOF)
            if k.near:
                pods(k, g, z, z + h, r, 4)
        if k.far:
            return
        with k.at(0, 0):
            pylon(k, -4, 2, 6, 410, 428, r, hues[1])
            if k.near:
                stand(k, 2, 9, -8, 6, 413, 418, MACHINE, TRIM)
                tank(k, 5, 8, 413, 2, 4)
        for i in range(k.by(9, 4, 0)):
            # What hangs under the arch: lines of light, down into the wind.
            x = lerp(-11, 11, i / k.by(8, 3, 1))
            tube(k, (x, 0, 330 - (r.uniform(24, 60) if abs(x) < 7 else 14)), (x, 0, 331), .22, hues[i % 2])
        for side in (-1, 1):
            with k.wall((11 * side, 17.8 * side), (-11 * side, 17.8 * side)):
                screen(k, 0, 22, 336, 368, 1.5, 0 if side < 0 else 4, frame=.8)
        ads(k, [(outer(100) - .5, -8, 0, 92), (-outer(170) + .5, 6, PI, 160), (30, deep(190), PI / 2, 180), (-28, -deep(100), -PI / 2, 84)], r, hues, (3.2, 3.8), (50, 70))


def needle(k, p, s):
    """A single pylon out of a root of cabins; rings of them threaded on it, each finer than the last, a ribbon of light
    round them all the way up."""
    r, t = random.Random(s + 8), 900.0
    n = k.by(16, 8, 4)
    wide = lambda z: lerp(17.2, 6.0, max(0, z - 60) / 740)
    prof = [(18.6, 0), (18.4, 60), (wide(66) * .84, 62), (wide(300) * .8, 300), (wide(560) * .78, 560), (6, 690), (3.6, 800)]
    with k.heap("body"):
        if k.far:
            prof = [(19, 0), (19, 70), (wide(200) * 1.2, 200), (wide(520) * 1.15, 520), (8.4, 670), (5.5, 800)]
        k.lathe([(prof[0][0], -.35 * t)] + prof, n, [UNDER, PIERS, ROOF, PLATES, STONE, PIERS] if not k.far else [UNDER, PLATES, PLATES, STONE, PIERS], top=ROOF)
    with laid(k):
        z, i = 62.0, 0
        while z < 770 and not k.far:
            R = wide(z) - r.uniform(0, 1.2)
            f = r.choice((3, 4, 6, 8)) * 4.0
            if not k.near:
                f = 32
                k.lathe([(R, z), (R, z + f)], n, (STONE, BANDS, PIERS)[i % 3], top=ROOF)
            else:
                k.lathe([(R * .6, z - 3.5), (R, z), (R, z + f), (R * .8, z + f + 2.5)], n, [TRIM, (STONE, BANDS, PIERS)[i % 3], TRIM], top=ROOF)
                k.lathe([(R + .4, z - .5), (R + .4, z + .1)], n, ENGINE)
                paint(k, (CYAN, MAG, ACID)[i % 3])
            if k.near:
                for j in range(15):
                    a, u = r.uniform(0, TAU), 4 * r.randrange(int(f / 4))
                    with k.at(0, 0, z + u, a):
                        k.box(R - 1, R + r.uniform(.8, 1.9), -1.8, 1.8, r.uniform(.2, .5), 4 - r.uniform(.2, .5), r.choice((STONE, SHELL, HULL, BANDS)), r.choice(PAINTS))
                        less(k, 5)
            z += f + r.choice((5, 7, 11, 16))
            i += 1
        if not k.far:
            m = k.by(130, 40, 0)
            way = [((wide(z) + 1.7) * math.cos(a), (wide(z) + 1.7) * math.sin(a), z) for z, a in ((lerp(70, 800, i / m), i / m * TAU * 7) for i in range(m + 1))]
            for a, b in zip(way, way[1:]):
                tube(k, a, b, k.by(.28, .4, .5), CYAN)
            for i in range(0, m, k.by(5, 10, 1)):
                x, y, z = way[i]
                k.bar((x * .2, y * .2, z), (x, y, z), .4, .4, TRIM)
        with k.wall((1.0, -1), (1.0, 1)):
            blade(k, 1, 803, 852, .1, 3.6, MAG, 1.0)
        k.mast(0, 0, 799, 1.6, 98, 5)


def paint(k, which):
    """The last solid all of one light."""
    x = k.heaps[k.into][-1]
    uv = coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1), (.5, .5), (.5, .4)])
    x.f = [(c, ENGINE, 1, (uv * 8)[:len(c)]) for c, *_ in x.f]


def lantern_tower(k, p, s):
    """Drums of unlike width piled askew on one shaft, broad below and narrow above, each ringed with balconies; a ribbon
    of light winds round the whole."""
    r, t = random.Random(s * 5 + 2), 550.0
    n = k.by(18, 10, 6)
    wide = lambda z: lerp(53, 15, (max(0, z - 56) / 420) ** .85)
    with k.heap("body"):
        k.lathe([(55, -.35 * t), (55, 0), (55, 54)] + ([(48, 54.5), (wide(180) - 9, 180), (wide(320) - 7, 320), (17, 400), (11, 470)] if not k.far else []), n, [UNDER, PIERS, ROOF, PLATES, PLATES, PLATES, BANDS], top=ROOF)
    with laid(k):
        z, way, i = 56.0, [], 0
        while z < 460:
            R = wide(z) - r.uniform(0, 2.5)
            c, f = (r.uniform(-2.5, 2.5), r.uniform(-2.5, 2.5)), r.choice((4, 5, 6, 8)) if not k.far else 19
            k.lathe([(R - 5, z - 4), (R, z), (R, z + 4 * f), (R - 2, z + 4 * f + 1.5)] if k.near else [(R, z - 1), (R * (.92 if k.far else .99), z + 4 * f + 1.5)], n, [TRIM, (STONE, PIERS, STONE, PLATES)[i % 4], TRIM] if k.near else (STONE, PIERS, STONE, PLATES)[i % 4], c, top=ROOF)
            if k.near or not k.far and i % 2:
                k.lathe([(R + .7, z - .8), (R + .7, z)], n, ENGINE, c)
                paint(k, (MAG, CYAN, ACID, MAG)[i % 4])
                if k.near:
                    for j in range(1, f, 3):
                        k.hoop([(R - .2, z + 4 * j - .2), (R + 1.8, z + 4 * j - .2), (R + 1.8, z + 4 * j + 1.1), (R - .2, z + 4 * j + .2)], n, [TRIM, r.choice(PAINTS), TRIM, TRIM], c)
                    for j in range(13):
                        with k.at(*c, z + 4 * r.randrange(f), r.uniform(0, TAU)):
                            k.box(R - 1, R + r.uniform(1.5, 3.6), -3, 3, r.uniform(.2, .5), r.uniform(3.5, 3.8), r.choice((STONE, BANDS, HULL, SHELL)), r.choice(PAINTS))
                            less(k, 5)
                    for j in range(2):
                        a = r.uniform(0, TAU)
                        tank(k, c[0] + math.cos(a) * R * .82, c[1] + math.sin(a) * R * .82, z + 4 * f + 1.5, min(2.2, R * .1), 3)
            way.append((c, R + 3.0, z, z + 4 * f))
            z += 4 * f + (r.choice((5, 7, 10)) if not k.far else 2)
            i += 1
        if k.far:
            k.lathe([(8, z - 3), (0, 548)], 4, TRIM)
            return
        m = k.by(100, 32, 0)
        path = []
        for i in range(m + 1):
            zz = lerp(60, 458, i / m)
            q = min(way, key=lambda q: abs((q[2] + q[3]) / 2 - zz))
            a = i / m * TAU * 4.5
            R = min(58, q[1] + 1)
            path.append((q[0][0] + math.cos(a) * R, q[0][1] + math.sin(a) * R, zz))
        path = [tuple(sum(path[max(0, min(m, i + j))][q] for j in range(-2, 3)) / 5 for q in range(3)) for i in range(m + 1)]
        for a, b in zip(path, path[1:]):
            tube(k, a, b, k.by(.55, .65, .8), CYAN)
        for i in range(0, m, k.by(6, 11, 1)):
            x, y, z = path[i]
            k.bar((x * .4, y * .4, z), (x, y, z), .7, .7, TRIM)
        with k.at(0, 0, 0, .3), k.wall((1.2, -1), (1.2, 1)):
            blade(k, 1, 476, 516, 0, 5, MAG, 1.4)
        k.mast(0, 0, 469, 1.8, 78, 5)
        for i in range(k.by(5, 2, 0)):
            k.mast(r.uniform(-6, 6), r.uniform(-6, 6), 469, .5, r.uniform(18, 44))


def strata(k, p, s):
    """Long trays laid across one another like the logs of a pile that narrows as it goes up, pylons at the crossings,
    yards on what sticks out."""
    r, t = random.Random(s * 3 + 5), 320.0
    hues = HUES[3]
    foot = facet(rect(-95, 95, -92, 92), 14)[0] if not k.far else rect(-95, 95, -92, 92)
    rooted(k, foot, 44, t, PIERS)
    with k.heap("body"):
        k.loft([(rect(-46, 46, -44, 44), 40), (rect(-19, 19, -18, 18), 288)], BANDS, ROOF, TRIM)
    with laid(k):
        z, i = 43.2, 0
        while z < 286:
            h = 4.0 * r.choice((4, 5, 6)) if not k.far else 33
            h = min(h, 304 - z)
            f = 1 - .66 * (z - 43) / 250
            for side in (-1, 1):
                off = r.uniform(27, 31) * side * f
                a, b, w = -92 * f + r.uniform(0, 7) * f, 92 * f - r.uniform(0, 7) * f, r.uniform(19, 23) * f
                w = min(w, abs(off) - 1.3)
                q = (a, b, off - w, off + w) if i % 2 == 0 else (off - w, off + w, a, b)
                k.box(*q, z + .05 * side, z + h - 3 + .05 * side, (STONE, PIERS, PLATES)[(i + (side > 0)) % 3], ROOF)
                if k.near:
                    pods(k, q, z, z + h - 3, r, 4)
                    roofed = z + h - 3
                    for j in (-1, 1):
                        u = j * r.uniform(68, 76) * f
                        x, y = (u, off) if i % 2 == 0 else (off, u)
                        huts(k, (x - 9 * f, x + 9 * f, y - 8 * f, y + 8 * f), roofed, r, 2)
                        u = j * r.uniform(50, 58) * f
                        x, y = (u, off) if i % 2 == 0 else (off, u)
                        tank(k, x, y, roofed, 2.4 * f ** .5, 4)
                if not k.far:
                    c = rect(*q)
                    for j in range(4):
                        if (j % 2 == 0) == (i % 2 == 0) and (k.near or (j < 2) == (side < 0)):
                            tube(k, (*c[j], z - .3), (*c[(j + 1) % 4], z - .3), k.by(.3, .4, .5), hues[i % 2])
            z += h
            i += 1
        if k.far:
            return
        for i, (x, y) in enumerate(((-60, -56), (60, -56), (60, 56), (-60, 56))):
            pylon(k, x, y, 9, 0, 122 + 16 * (i % 3), r, hues[i % 2])
        pylon(k, 0, 0, 10, 286, 306, r, hues[0])
        ads(k, [(70, -20, 0, 70), (-64, 22, PI, 96), (18, 70, PI / 2, 80), (-22, -64, -PI / 2, 92)], r, hues, (6, 8), (46, 66))
        with k.wall((-22, -58), (22, -58)):
            screen(k, 6, 38, 176, 212, 1.5, 0, frame=1.0)
        with k.wall((56, -14), (56, 14)):
            screen(k, 2, 26, 196, 226, 1.5, 1, frame=.8)


def cascade(k, p, s):
    """A hill of flats: terraces that come down on three sides, each with its yards, a wall of signs at the back where it
    was cut off."""
    r, t = random.Random(s * 2 + 9), 300.0
    hues = HUES[4]
    levels = 9 if not k.far else 4
    with k.heap("body"):
        o = rect(-106, 106, -104, 60)
        k.loft([(o, -.35 * t), (o, 0), (o, 52)], [UNDER, PIERS], ROOF, TRIM)
        for i in range(1, levels):
            f = i / levels
            a, b = 104 * (1 - .78 * f ** 1.1), -102 + 128 * f ** .9
            k.box(-a, a * (1 - .10 * (i % 2)), b, 58, 48, 52 + 214 * f, (STONE, PIERS, STONE, PLATES)[i % 4], ROOF)
    with laid(k):
        k.box(-34, 30, 24, 62, 200, 292, PIERS, ROOF)
        if k.far:
            return
        for i in range(levels):
            f, g = i / levels, (i + 1) / levels
            a, b, z = 104 * (1 - .78 * f ** 1.1) if i else 106, -102 + 128 * f ** .9 if i else -104, 52 + 214 * f
            b1 = -102 + 128 * g ** .9
            tube(k, (-a, b - .3, z - 1), (a * (1 - .10 * (i % 2)) if i else a, b - .3, z - 1), k.by(.3, .4, .5), hues[i % 2])
            if not k.near:
                continue
            with k.wall((-a, b), (a * .9, b)):
                for _ in range(9):
                    w, u = r.uniform(5, 14), r.uniform(0, a * 1.9 - 15)
                    panel(k, u, u + w, z - 4 * r.choice((2, 3, 4)), z - r.uniform(.5, 4), r.uniform(1.4, 3.4), r.choice((STONE, BANDS, SHELL, HULL)), r.choice(PAINTS))
            x = -a + 6
            while x < a * .86 - 10:
                w = r.uniform(8, 15)
                if r.random() < .72 and b1 - b > 9:
                    huts(k, (x, x + w, b + 3, min(b1 - 1, b + 12)), z, r, r.choice((1, 2, 3)))
                else:
                    tank(k, x + 4, b + 6, z, 2.4, 4.5)
                x += w + r.uniform(1.5, 5)
        # The back: a cliff, its signs, its pylons.
        with k.wall((104, 60), (-104, 60)):
            for j in range(k.by(24, 8, 0)):
                w, u = r.uniform(8, 24), r.uniform(60, 130)
                panel(k, u, u + w, *(lambda q: (q, q + r.choice((8, 12, 20))))(r.uniform(40, 190)), r.uniform(1.5, 5), r.choice((STONE, BANDS, MACHINE, SHELL, PIERS)), TRIM)
            screen(k, 84, 124, 150, 200, 6.5, 3, frame=1.2)
            for j in range(4):
                blade(k, 40 + 38 * j, 60, 60 + r.uniform(50, 90), 1.5, 8, (MAG, CYAN, RED, ACID)[j], 1.2)
        for i, (x, y) in enumerate(((-38, 64), (36, 64), (-70, 60), (70, 60))):
            pylon(k, x, y, 9, 0, (272, 262, 180, 160)[i], r, hues[i % 2])


# ---- Landmarks ----

def shell(k, p, s):
    """The great market: a field of awnings on masts, a street of light between every two, round a floor that nothing
    covers."""
    r, t = random.Random(s + 21), 75.0
    hues = HUES[0]
    W, D = 204.0, 120.0
    with k.heap("body"):
        o = soft(0, 0, 2 * W, 2 * D, 44, k.by(4, 2, 1))
        k.loft([(o, -.35 * t), (o, 0), (o, 24)], [UNDER, PIERS], DECK, TRIM)
    with laid(k):
        g = grown(o, .4)
        if not k.far:
            for i in range(len(g)):
                tube(k, (*g[i], 23.2), (*g[(i + 1) % len(g)], 23.2), .25, hues[0])
        nx, ny = k.by(12, 8, 5), k.by(6, 5, 3)
        dx, dy = 2 * (W - 14) / nx, 2 * (D - 10) / ny
        for i in range(nx):
            for j in range(ny):
                x, y = -W + 14 + (i + .5) * dx, -D + 10 + (j + .5) * dy
                if abs(x) < 52 and abs(y) < 34 or abs(x) > W - 40 and abs(y) > D - 36:
                    continue
                z, h = 24, r.uniform(9, 17)
                a, b = dx * .44, dy * .44
                # A sheet on four posts, drawn up to a mast, or a shed of flats.
                if r.random() < .70 or k.far:
                    v = [(x - a, y - b, z + h), (x + a, y - b, z + h * .9), (x + a, y + b, z + h), (x - a, y + b, z + h * .85), (x + r.uniform(-3, 3), y + r.uniform(-3, 3), z + h + r.uniform(7, 14)), (x, y, z + h * .8)]
                    k.put(v, [((n, (n + 1) % 4, 4), (SHELL, HULL, PLATES)[(i + j) % 3], 0, None) for n in range(4)] + [(((n + 1) % 4, n, 5), (SHELL, HULL, PLATES)[(i + j) % 3], 0, None) for n in range(4)])
                    if k.far:
                        continue
                    for u, w in ((-a, -b), (a, -b), (a, b), (-a, b)):
                        k.box(x + u * .96 - .3, x + u * .96 + .3, y + w * .96 - .3, y + w * .96 + .3, z - .1, z + h * .92, TRIM)
                        less(k, 0, 1)
                    for (q0, q1) in (((x - a * .8, y - b * .8), (x + a * .8, y - b * .8)), ((x + a * .8, y + b * .8), (x - a * .8, y + b * .8))):
                        with k.wall(q0, q1):
                            l = math.dist(q0, q1)
                            board(k, (0, z, 0), (l, 0, 0), (0, r.uniform(4.2, 4.6), 0), STALL, r.randrange(17), (l, 3.4), 3)
                            if k.near:
                                board(k, (l * .1, z + 5.0, .4), (l * .8, 0, 0), (0, 2.2, 0), LETTERS, r.choice((MAG, CYAN, ACID, RED)), (round(l * .8 / 2.2), 1), .3)
                else:
                    q = (x - a, x + a, y - b, y + b)
                    k.box(*q, z - .1, z + h + 6, r.choice((STONE, PIERS)), ROOF)
                    if k.near:
                        pods(k, q, z, z + h + 6, r, 3)
                        huts(k, q, z + h + 6, r, 2)
        # Masts, a hoop of screens over the middle.
        for i in range(k.by(10, 6, 0)):
            a = TAU * i / k.by(10, 6, 1)
            x, y = 58 * math.cos(a), 40 * math.sin(a)
            k.box(x - .8, x + .8, y - .8, y + .8, 23, 68, TRIM)
            cable(k, (x, y, 67), (x * 2.2, y * 2.2, 40), 3, .2)
        m = 12
        for i in range(m if not k.far else 0):
            a, b = [(46 * math.cos(TAU * (i + e) / m), 30 * math.sin(TAU * (i + e) / m)) for e in (0, 1)]
            with k.wall(a, b):
                board(k, (0, 50, 0), (math.dist(a, b), 0, 0), (0, 12, 0), SCREEN, 2 * (i % 2), (3, 2), .8, True)
            tube(k, (*a, 49.6), (*b, 49.6), .3, hues[1])


def assembly(k, p, s):
    """A ring of racks round a hole a quarter of a mile across: from its rim one looks down into the light. Pylons all
    round it, a great wheel of screens inside."""
    r, t = random.Random(s + 31), 260.0
    hues = HUES[1]
    n = k.by(48, 24, 12)
    with k.heap("body"):
        k.hoop([(214, -.35 * t), (440, -.35 * t), (440, 0), (438, 74), (400, 96), (214, 96), (206, 0)], n, [UNDER, UNDER, PIERS, ROOF, DECK, PIERS, UNDER])
    with laid(k):
        m = k.by(36, 24, 12)
        for i in range(m):
            a = TAU * i / m
            h = 26 + 88 * (.5 + .5 * math.sin(3 * a + .8)) * r.uniform(.75, 1.1) + r.uniform(0, 14)
            w = math.pi * 300 / m * .92
            with k.at(0, 0, 0, a):
                z, j = 94.0 + .06 * (i % 5), 0
                while z < 94 + h:
                    f = 4.0 * r.choice((4, 5, 6)) if not k.far else h
                    f = max(8, min(f, 96 + h - z))
                    o = r.uniform(-5, 9) + .07 * (i % 3)
                    q = (244 - o * .6, 340 + o + 26 * (j % 2), -w, w * r.uniform(.8, 1))
                    k.box(*q, z, z + f - 2.6, (STONE, PIERS, STONE, PLATES)[(i + j) % 4], ROOF)
                    if k.near and r.random() < .5:
                        for (y0, x0, out) in ((-w, q[0], -1), (-w, q[1], 1)):
                            with k.wall(*(((x0, q[3]), (x0, q[2])) if out < 0 else ((x0, q[2]), (x0, q[3])))):
                                # (No two as deep or as high: they may stand in front of one another.)
                                for n in range(3):
                                    u, v = r.uniform(0, 1.2 * w), r.uniform(6, 14)
                                    panel(k, u, min(u + v, 1.75 * w), z + 1 + .35 * n, z + r.choice((6, 10, 13)) + .35 * n, 1.5 + 1.25 * n + r.uniform(0, .9), r.choice((STONE, BANDS, SHELL, HULL)), r.choice(PAINTS))
                    if not k.far:
                        tube(k, (q[1] + .5, q[2], z - .5), (q[1] + .5, q[3], z - .5), .5, hues[(i + j) % 2])
                    z, j = z + f, j + 1
                if k.near:
                    huts(k, (262, 318, -w * .7, w * .5), z - 2.6, r, 2)
                if not k.far and i % 3 == 0:
                    with k.wall((q[1] + 2, -1), (q[1] + 2, 1)):
                        blade(k, 1, 80, min(250, z + 30), 0, 11, r.choice((MAG, CYAN, ACID, RED)), 1.8)
                if not k.far and i % 4 == 1:
                    with k.wall((q[0] - 1, 18), (q[0] - 1, -18)):
                        screen(k, 2, 34, 104, 150, 5.6, i % 5, frame=1.2)
                if not k.far and i % 3 == 2:
                    pylon(k, 422.6, 0, 12.4, 0, r.uniform(150, 226), r, hues[i % 2])
                # The rim, and storey under storey down the hole.
                if not k.far:
                    l = 214 * math.tan(PI / m)
                    for d, z1 in enumerate((95, 70, 42, 12, -22)):
                        if d < k.by(5, 2, 0):
                            k.box(196 + 2 * d, 214, -l, l, z1 - 2.5, z1 - .6, PLATES, DECK)
                            tube(k, (195.5 + 2 * d, -l, z1 - 1.6), (195.5 + 2 * d, l, z1 - 1.6), .45, hues[d % 2])
        if k.far:
            return
        # The wheel: a hoop hung on cables over the hole.
        q = k.by(24, 16, 0)
        for i in range(q):
            a, b = [(118 * math.cos(TAU * (i + e) / q), 118 * math.sin(TAU * (i + e) / q)) for e in (0, 1)]
            with k.wall(a, b):
                l = math.dist(a, b)
                board(k, (.6, 128, 0), (l - 1.2, 0, 0), (0, 26, 0), SCREEN, (0, 4, 1)[i // 8 % 3], (4.5, 3.6), 2.0, True)
            tube(k, (*a, 126), (*b, 126), .6, hues[0])
            tube(k, (*a, 156), (*b, 156), .6, hues[1])
            if i % 2 == 0:
                cable(k, (*a, 156), (a[0] * 2.1, a[1] * 2.1, 176), 6, .5, 5)


def nave(k, p, s):
    """The house of the owners: three black prows set back to back, unlike in height, on a mount of flats that has grown
    round their feet; one line of light down each edge."""
    r, t = random.Random(s + 41), 420.0
    hues = HUES[4]
    with k.heap("body"):
        o = [(-330, -190), (300, -230), (340, 60), (180, 220), (-240, 240), (-344, 60)]
        k.loft([(o, -.35 * t), (o, 0), (o, 62)], [UNDER, PIERS], ROOF, TRIM)
        prows = [((-60, 0), 118, 92, 405, .20), ((95, -40), 96, 76, 320, 1.9), ((-10, 105), 104, 70, 262, 3.6)]
        for (x, y), a, b, h, turn in prows:
            c, d = math.cos(turn), math.sin(turn)
            f = lambda u, v: (x + u * c - v * d, y + u * d + v * c)
            low = [f(-a, -b), f(a * .7, -b * .8), f(a * 1.5, 0), f(a * .7, b * .8), f(-a, b)]
            top = [f(-a * .3, -b * .35), f(a * .25, -b * .24), f(a * .50, 0), f(a * .25, b * .24), f(-a * .3, b * .35)]
            k.loft([(low, 40), (low, 66), (top, h)], [PLATES, WATER], WATER, TRIM)
    with laid(k):
        for i, ((x, y), a, b, h, turn) in enumerate(prows):
            c, d = math.cos(turn), math.sin(turn)
            f = lambda u, v, z: (x + u * c - v * d, y + u * d + v * c, z)
            tube(k, f(a * 1.5 + .6, 0, 66), f(a * .50 + .6, 0, h + .5), k.by(1.1, 1.2, 1.8), CYAN)
            for v in (-1, 1):
                tube(k, f(-a - .6, v * (b + .4), 66), f(-a * .3 - .6, v * (b * .35 + .4), h + .5), k.by(.8, .9, 1.4), CYAN)
            if k.far:
                continue
            for e in range(1, 5):
                # Belts of plant, sunk in the skin: the only scale they give.
                w, z = e / 5.2, lerp(66, h, e / 5.2)
                ring_ = [f(lerp(p0, p1, w) * 1.012, lerp(q0, q1, w) * 1.012, 0)[:2] for (p0, q0), (p1, q1) in zip(((-a, -b), (a * .7, -b * .8), (a * 1.5, 0), (a * .7, b * .8), (-a, b)), ((-a * .3, -b * .35), (a * .25, -b * .24), (a * .5, 0), (a * .25, b * .24), (-a * .3, b * .35)))]
                k.prism(ring_, z, z + 7, MACHINE, TRIM, TRIM)
        # The mount: racks heaped against them.
        for i in range(k.by(74, 46, 14)):
            a = r.uniform(0, TAU)
            R = r.uniform(.60, .95)
            x, y = 316 * math.cos(a) * R, 212 * math.sin(a) * R
            w, d, z = r.uniform(13, 26), r.uniform(12, 24), 61.0
            h = r.uniform(12, 52) * (1.45 - R)
            hues_ = HUES[i % 5]
            for j in range(r.choice((1, 2, 3)) if not k.far else 1):
                q = (x - w + r.uniform(-3, 3), x + w + r.uniform(-3, 3), y - d + r.uniform(-3, 3), y + d + r.uniform(-3, 3))
                k.box(*q, z, z + h * .8, (STONE, PIERS, STONE, PLATES)[(i + j) % 4], ROOF)
                less(k, 0)
                if k.near and j == 0:
                    pods(k, q, z, z + h * .8, r, 1)
                if not k.far and i % 2 == 0:
                    c = rect(*q)
                    m = (i // 2) % 4
                    tube(k, (*c[m], z + h * .8 + .3), (*c[(m + 1) % 4], z + h * .8 + .3), .35, hues_[j % 2])
                z += h * .8
            if k.near and i % 2:
                huts(k, (x - w * .6, x + w * .6, y - d * .6, y + d * .6), z, r, 2)
            if not k.far and i % 5 == 0:
                with k.wall((x + w + 3, y - 1), (x + w + 3, y + 1)):
                    blade(k, 1, 66, min(z + 24, 160), 0, 7, r.choice((MAG, CYAN, ACID, RED)), 1.2)
        if not k.far:
            with k.wall((-180, -214), (-60, -219)):
                screen(k, 20, 92, 8, 54, 3, 4, frame=1.5)


# ---- Small things ----

def speeder(k, p, s):
    """A flying car: a low wedge, a bubble, a line of light under each side."""
    if k.far:
        with k.heap("body"):
            k.loft([(rect(-3.3, 3.3, -1.1, 1.1), .2), (rect(-2.4, 1.6, -.8, .8), 1.7)], HULL, HULL, HULL)
        return
    n = k.by(2, 1, 1)
    with k.heap("body"):
        k.loft([(soft(0, 0, 6.3, 2.2, .6, n), .15), (soft(-.05, 0, 6.8, 2.6, .8, n), .62), (soft(-.4, 0, 5.4, 2.2, .7, n), 1.05), (soft(-.7, 0, 2.6, 1.5, .5, n), 1.72)], [TRIM, HULL, WATER], HULL, TRIM, (1,) if k.near else (0,))
    with laid(k):
        k.box(3.02, 3.30, -.95, .95, .42, .58, LAMP)
        k.box(-3.36, -3.10, -1.0, 1.0, .50, .72, ENGINE)
        for y in (-1.36, 1.24):
            k.box(-2.2, 2.0, y, y + .12, .36, .46, ENGINE if k.near else TRIM)
        if k.near:
            for x in (-1.9, 1.5):
                for y in (-1.45, .95):
                    k.box(x - .5, x + .5, y, y + .5, .02, .34, TRIM)
            k.box(-2.9, -1.9, -.9, .9, 1.0, 1.35, MACHINE)
            k.box(-3.2, -2.9, -1.2, 1.2, 1.28, 1.36, HULL)
            # What its owner put on it: a rack and a bag, fins, a scoop, mirrors, an aerial.
            for y in (-.42, .34):
                k.box(-1.5, .1, y, y + .08, 1.70, 1.78, TRIM)
            k.box(-1.3, -.5, -.34, .30, 1.76, 1.97, MACHINE)
            for y in (-1.06, 1.0):
                k.box(-3.0, -2.4, y, y + .06, .9, 1.62, SHELL)
                k.box(.45, .6, y - .12, y + .18, 1.12, 1.26, TRIM)
            for y in (-1.33, 1.29):
                for x in (-.95, .5):
                    k.box(x, x + .04, y, y + .04, .5, .8, TRIM)
            k.box(1.5, 2.1, -.3, .3, .8, 1.06, MACHINE)
            for i in range(3):
                k.box(3.28, 3.40, -.5 + .4 * i, -.3 + .4 * i, .62, .72, TRIM)
            k.mast(-2.5, .5, 1.3, .015, .65, 3)


def barge(k, p, s):
    """What brings the goods: a spine of boxes in all paints under a frame, a cabin ahead."""
    if k.far:
        with k.heap("body"):
            k.box(-21, 21, -4, 4, 1.5, 8, HULL)
        return
    with k.heap("body"):
        k.box(-21, 17, -1.6, 1.6, 1.4, 4.0, TRIM)
        k.loft([(soft(18, 0, 7, 6.4, 1.2, 1), 1.0), (soft(18.4, 0, 7.6, 7, 1.4, 1), 3.4), (soft(17.4, 0, 5, 5, 1, 1), 6.2)], [SHELL, WATER], SHELL, TRIM)
    with laid(k):
        r = random.Random(5)
        for i in range(5):
            for y in (-4.0, .35):
                k.box(-20.4 + 7.0 * i, -14.0 + 7.0 * i, y, y + 3.65, 2.4, r.choice((5.0, 7.6)), r.choice((HULL, SHELL, PLATES, HULL)))
        k.box(-22, -20.8, -3.4, 3.4, 2.0, 6.0, ENGINE)
        if k.near:
            for i in range(6):
                k.box(-21.0 + 7 * i, -20.6 + 7 * i, -4.6, 4.6, 1.2, 8.6, TRIM)
            for y in (-4.7, 4.3):
                k.box(-21, 15, y, y + .4, 8.2, 8.6, TRIM)
            for x in (-16, -2, 12):
                for y in (-5.6, 3.8):
                    k.box(x - 1.6, x + 1.6, y, y + 1.8, .4, 2.2, MACHINE)


def mast(k, p, s):
    """A street lamp: a post, an arm of light, a box of letters no larger than a hand."""
    if k.near:
        # Bolted down, its door, its collars; the light on clips, the letters in a frame held by two arms.
        with k.heap("body"):
            k.lathe([(.15, 0), (.135, 5.7), (.10, 13.3)], 14, TRIM, top=TRIM)
        with laid(k), fine(k):
            soft_box(k, -.30, .30, -.30, .30, -.02, .10, DECK, r=.025, n=2)
            for a in (-1, 1):
                for b in (-1, 1):
                    bolt(k, a * .24, b * .24, .10, .022, .022)
            k.lathe([(.215, .09), (.205, .62), (.16, .70)], 14, TRIM)
            less(k, -2)
            k.box(-.07, .07, -.222, -.18, .20, .52, SHELL)
            for r_, z in ((.165, 1.2), (.155, 5.8), (.14, 9.2)):
                k.lathe([(r_, z), (r_, z + .10)], 14, TRIM)
            soft_box(k, -.45, -.12, -.12, .12, 2.6, 3.3, MACHINE, r=.02, n=2, under=True)
            grille(k, -.41, -.17, -.135, 2.72, 2.98, 4, TRIM, .02)
            rod(k, bent([(-.30, 0, 3.28), (-.30, 0, 3.6), (-.10, 0, 3.8)], .1, 2), .016, 5)
            tube(k, (0, -.19, 3.2), (0, -.19, 12.0), .035, CYAN)
            for i in range(6):
                k.box(-.05, .05, -.235, -.08, 3.15 + 1.75 * i, 3.19 + 1.75 * i, TRIM)
            for a in (-1, 1):
                soft_box(k, *sorted((a * .08, a * .58)), -.09, .09, 12.30, 12.42, TRIM, r=.02, under=True)
                k.box(*sorted((a * .11, a * .55)), -.06, .06, 12.18, 12.30, LAMP)
                less(k, 1)
            k.lathe([(.09, 13.28), (.115, 13.40), (.115, 13.90), (.09, 13.98)], 12, LAMP, top=TRIM)
            for z in (13.24, 13.62, 13.965):
                k.lathe([(.125, z), (.125, z + .03)], 12, TRIM)
            board(k, (.155, -.05, 6.2), (.40, 0, 0), (0, 0, 2.6), LETTERS, MAG + 8, (1, 6), .1, True)
            for z in (6.17, 8.79):
                k.box(.10, .585, -.07, .07, z, z + .03, TRIM)
            for x in (.133, .558):
                k.box(x, x + .02, -.07, .07, 6.18, 8.80, TRIM)
        return
    with k.heap("body"):
        k.loft([(square(0, 0, .30), 0), (square(0, 0, .16), 13.4)], TRIM, TRIM, TRIM)
    with laid(k):
        k.box(-.09, .09, -.09, .09, 13.2, 14.0, LAMP)
        if k.far:
            return
        tube(k, (0, -.14, 3.2), (0, -.14, 12.6), .035, CYAN)
        k.box(-.55, .55, -.07, .07, 12.3, 12.42, TRIM)
        k.box(-.55, .55, -.06, .06, 12.18, 12.30, LAMP)


def bridge(k, p, s):
    """From wall to wall: a covered way with its windows, pipes under it, a line of light."""
    if k.far:
        with k.heap("body"):
            k.box(-19.97, 19.97, -2.4, 2.4, 1.5, 6, BANDS, ROOF)
        return
    with k.heap("body"):
        k.box(-19.97, 19.97, -2.6, 2.6, 2.0, 6.2, STONE, ROOF)
    with laid(k):
        for y in (-2.9, 2.9):
            tube(k, (-19.97, y, 1.8), (19.97, y, 1.8), .10, MAG if y < 0 else CYAN)
        if k.near:
            r = random.Random(3)
            for i in range(9):
                x = lerp(-19.6, 19.6, i / 8)
                k.box(x - .2, x + .2, -3.1, 3.1, 1.5, 6.8, TRIM)
            for i in range(4):
                k.pipe([(-19.97, -1.8 + 1.2 * i, 1.2), (19.97, -1.8 + 1.2 * i, 1.2)], .42, 6, (SHELL, TRIM, HULL, SHELL)[i])
                less(k, -1, -2)
            for i in range(4):
                x = -16 + 9 * i
                stand(k, x, x + r.uniform(2, 5), -1.8, 1.4, 6.2, 6.2 + r.uniform(.8, 2.2), r.choice((MACHINE, STONE, SHELL)), ROOF)
            with k.wall((-19.97, -3.0), (19.97, -3.0)):
                board(k, (14, 2.6, .2), (12, 0, 0), (0, 2.4, 0), LETTERS, CYAN, (5, 1), .3)
        else:
            k.pipe([(-19.97, 0, 1.0), (19.97, 0, 1.0)], .6, 4, SHELL)


def rail(k, p, s):
    """Four metres and four of rail, a line of light at its foot."""
    if k.far:
        with k.heap("body"):
            k.box(-4, 4, -.05, .05, 0, 1.1, TRIM)
        return
    with k.heap("body"):
        k.box(-4, 4, -.14, .14, 0, .16, TRIM)
    with laid(k):
        k.box(-4, 4, -.05, .05, 1.06, 1.16, TRIM)
        tube(k, (-4, .17, .10), (4, .17, .10), .03, CYAN)
        for i in range(k.by(5, 3, 0)):
            x = lerp(-3.9, 3.9, i / k.by(4, 2, 1))
            k.box(x - .04, x + .04, -.04, .04, .1, 1.1, TRIM)
        if k.near:
            for z in (.42, .74):
                k.box(-4, 4, -.02, .02, z, z + .04, TRIM)
            k.box(.4, 3.4, -.09, -.05, .30, 1.0, SHELL)


def statue(k, p, s):
    """What they put up in place of a statue: a mast of screens and signs, a bench round its foot."""
    if k.far:
        with k.heap("body"):
            k.box(-1, 1, -1, 1, 0, 15, PLATES)
        return
    with k.heap("body"):
        k.box(-.6, .6, -.6, .6, 0, 15.2, TRIM)
        if not k.near:
            k.box(-2.4, 2.4, -2.4, 2.4, 0, .5, PLATES, HULL)
    with laid(k):
        for i in range(4):
            with k.at(turn=i * PI / 2), k.wall((-1.1, -.62), (1.1, -.62)):
                board(k, (0, 5.2 + .9 * i, .5), (2.2, 0, 0), (0, 3.6, 0), (SCREEN, LETTERS, SCREEN, SHEET)[i], (MAG, CYAN, 4, RED)[i], ((3, 5), (2, 3), (3, 5), (2, 3))[i], .3)
                if k.near:
                    board(k, (.7, 10.4, .3), (.8, 0, 0), (0, 4.0, 0), LETTERS, (CYAN, MAG, ACID, CYAN)[i] + 8, (1, 5), .2)
                    tube(k, (.0, .6, .1), (.0, 5.0, .1), .05, CYAN)
        if k.near:
            # The bench: a foot drawn back, a skirt, slats all round; the mast has corners of angle, frames round what shines.
            with fine(k):
                for i in range(4):
                    with k.at(turn=i * PI / 2):
                        k.box(-2.19, 2.19, -2.2, -2.0, 0, .30, TRIM)
                        less(k, 0, 4)
                        soft_box(k, -2.39, 2.39, -2.4, -2.28, .16, .43 - .004 * (i % 2), DECK, r=.02, under=True)
                        for j in range(3):
                            soft_box(k, -2.42 + .45 * j, 1.99 - .45 * j, -2.42 + .45 * j, -2.01 + .45 * j, .43, .50 + .004 * (i % 2), HULL, r=.02, under=True)
                        soft_box(k, -.66, -.52, -.66, -.52, 0, 15.25, TRIM, r=.02)
                        k.box(-.94, .94, -.95, -.6, 0, .75 + .004 * (i % 2), TRIM)
                        less(k, 0, 4)
                        for u in (-.8, 0, .8):
                            bolt(k, u, -.86, .75, .035, .03)
                        with k.wall((-1.1, -.62), (1.1, -.62)):
                            y = 5.2 + .9 * i
                            for a, b, c, d in ((-.09, 2.29, y - .09, y - .01), (-.09, 2.29, y + 3.61, y + 3.69), (-.09, -.01, y - .01, y + 3.61), (2.21, 2.29, y - .01, y + 3.61)):
                                k.box(a, b, c, d, .16, .58, TRIM)
                            for c in (.6, 1.6):
                                k.box(c - .05, c + .05, y - .35, y - .09, -.04, .45, TRIM)


def ledge(k, p, s):
    """Hung on a wall over the deep: a street of stalls under an awning, flats over it. Its back at y = 23, its floor at
    z = 6."""
    r = random.Random(s + 6)
    if k.far:
        with k.heap("body"):
            k.box(-22, 22, 12, 23, 4.4, 6, PLATES, DECK)
            k.box(-22, 22, 19, 22.98, 6, 11.6, STONE, ROOF)
        return
    with k.heap("body"):
        k.box(-22.6, 22.6, 11.6, 22.98, 4.6, 6, PLATES, DECK)
    with laid(k):
        stand(k, -22, 20, 18.6, 22.98, 6, 11.8, STONE, ROOF)
        for i in range(k.by(6, 4, 0)):
            x = lerp(-20.5, 20.5, i / k.by(5, 3, 1))
            k.bar((x, 22.9, .3), (x, 12.6, 4.7), .5, .7, TRIM)
        tube(k, (-22.6, 11.4, 5.0), (22.6, 11.4, 5.0), .10, MAG)
        k.box(-22.6, 22.6, 11.7, 11.82, 7.0, 7.12, TRIM)
        x, i = -21.8, 0
        with k.wall((-22, 18.6), (20, 18.6)):
            while x < 15:
                w = r.uniform(5, 8)
                u = x + 22
                board(k, (u, 6.05, .12), (w - .5, 0, 0), (0, 3.0, 0), STALL, i * 3, (w - .5, 3.2), .1)
                less(k, 1)
                board(k, (u + .1, 9.3, 1.0), (w - .7, 0, 0), (0, 1.0, 0), LETTERS, (RED, CYAN, MAG, ACID)[i % 4], (max(3, round(w - .7)), 1), .2)
                if k.near:
                    awning(k, u, u + w - .5, 9.25, .6, r.uniform(1.6, 2.6), .5, r.choice((SHELL, HULL)))
                    k.box(u + .3, u + w * .6, 5.95, 7.0, 1.0, 1.7, r.choice(PAINTS))
                x, i = x + w, i + 1
        if k.near:
            for i in range(15):
                x = lerp(-22.4, 22.4, i / 14)
                k.box(x - .04, x + .04, 11.72, 11.80, 5.9, 7.1, TRIM)
                less(k, 0, 1)
            for i in range(8):
                someone(k, r.uniform(-20, 20), r.uniform(12.8, 16), 6, r.uniform(0, TAU), r, i % 3 == 0)
            for i in range(3):
                k.pipe([(-22 + i * .7, 21.5, .2), (-22 + i * .7, 21.5, 11.6)], .22, 6, (SHELL, TRIM, HULL)[i])


def steps(k, p, s):
    """The way up to a square, from the front (y = -8, at the foot) to the back (y = 8, 4 m up): wet treads between
    low walls, a line of light down each side."""
    k.scale = .1
    across_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    n, l, top = k.by(25, 6, 1), 19.8, 4.0
    o = [(-8.0, 0.0), (8.0, 0.0), (8.0, top)]
    if k.far:
        o += [(4.0, top)]
    else:
        o += [q for i in reversed(range(n)) for q in ((lerp(-8, 4, i / n), top * (i + 1) / n), (lerp(-8, 4, i / n), top * i / n))][:-1]
    with k.heap("body"), k.frame(across_):
        k.plate(o, -l + .7, l - .7, PLATES, TRIM, None, DECK)
    if k.far:
        return
    for x0, x1, e in ((-l, -l + .8, .6), (-.35, .35, .3), (l - .8, l, .6)):
        with k.frame(across_):
            k.plate([(-8.0, 0.01), (7.98, 0.01), (7.98, top + e), (4.2, top + e), (-7.6, e + .1), (-8.0, e + .1)], x0, x1, PLATES, PLATES)
    with laid(k):
        for x, which in ((-l + .86, CYAN), (-.41, MAG), (.41, MAG), (l - .86, CYAN)):
            tube(k, (x, -7.6, .42), (x, 4.1, top + .30), .035, which)
        if k.near:
            for x in (-l + .4, 0, l - .4):
                e = .3 if x == 0 else .6
                for f in (0, .25, .5, .75, 1):
                    y, z = lerp(-7.7, 4.1, f), lerp(e, top + e, f)
                    k.box(x - .05, x + .05, y - .05, y + .05, z - .2, min(z + .5, 4.78), TRIM)
                k.bar((x, -7.7, e + .5), (x, 4.1 if e < .5 else 1.9, top + .75 if e < .5 else 4.68), .08, .07, TRIM)
