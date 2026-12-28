"""Style "verre", what gives the quarters of the town of glass each a face of its own (sortes.py: port1 to arene, parc2), with
the words of recettes_verre.py. Blocks that come forty at a time, side by side: one strong trait each, nothing in them
one would know again; then the towers and the great ones that stand alone among them.

Green: lawns, hedges and crowns are ENGINE coded LEAVES, but SHELL in the gardens (parc, parc2). Old: STONE and PIERS walls, roofs of ROOF, TRIM and HULL sheet."""
import math
import random
from kit import BANDS, ENGINE, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, grown, lerp, rect, ring, soft, square, turned
from mathutils import Matrix, Vector
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, SUNK, TUBE, board, cable, coded, laid, less, panel, stand, tube
from recettes_verre import AMBER, BLUE, CAST, FIRE, FLOOD, GOLD, GREEN, HALL, HOUSE, ICE, LEAVES, PALE, PINK, POOL, RED, ROSE, WHITE
from recettes_verre import aerial, arc, bed, blinker, bridge_to, cap_light, cooler, cooling, dish, fins, grown_, hall, hem, inset, kerb, leafy, line, lit, name_on, one, oval_, pool, raw, rise, rod, roof, sheet, sides, skin, slab_, steps_of, transformers, tree

E = 49.4
ALL = (-E, E, -E, E)


# ---- Words: ground, lawns, paint ----

def flat(k, o, z, mat=ROOF):
    """A face laid level: paving, paint."""
    raw(k, [(*q, z) for q in o], [(tuple(range(len(o))), mat, 0, None)])


def lawn(k, o, z):
    """Grass, of any outline."""
    raw(k, [(*q, z) for q in o], [(tuple(range(len(o))), ENGINE, 1, coded(TUBE * 17 + LEAVES, [q[:2] for q in o]))])


def water(k, o, z):
    """Water lit from under, of any outline."""
    raw(k, [(*q, z) for q in o], [(tuple(range(len(o))), ENGINE, 1, coded(TUBE * 17 + POOL, [q[:2] for q in o]))])


def hoop(k, c, R0, R1, z, n, mat=HULL, a0=0.0, a1=TAU):
    """A ring painted on a deck, or a piece of one."""
    p = [(c[0] + R * math.cos(lerp(a0, a1, i / n)), c[1] + R * math.sin(lerp(a0, a1, i / n)), z) for R in (R1, R0) for i in range(n + 1)]
    raw(k, p, [((i, i + 1, n + 2 + i, n + 1 + i), mat, 0, None) for i in range(n)])


def stripe(k, a, b, w, z, mat=HULL):
    """A line of paint from a to b."""
    u = Vector((b[0] - a[0], b[1] - a[1])).normalized() * (w / 2)
    raw(k, [(a[0] + u.y, a[1] - u.x, z), (b[0] + u.y, b[1] - u.x, z), (b[0] - u.y, b[1] + u.x, z), (a[0] - u.y, a[1] + u.x, z)], [((0, 1, 2, 3), mat, 0, None)])


def blob(c, R, n, r, rough=.18, squash=1.0, a=0.0):
    """An outline no compass drew."""
    f = [1 + r.uniform(-rough, rough) for _ in range(n)]
    f = [(f[i - 1] + 2 * f[i] + f[(i + 1) % n]) / 4 for i in range(n)]
    return turned([(c[0] + R * f[i] * math.cos(TAU * i / n), c[1] + R * squash * f[i] * math.sin(TAU * i / n)) for i in range(n)], a, c)


def mound(k, c, R, h, z, n, squash=1.0, a=0.0):
    """A swell of grass."""
    k.loft([(turned(oval_(c, R * f, R * squash * f, n), a, c), z + h * g) for f, g in ((1, -.02), (.72, .52), (.38, .88))] + [([c], z + h)], TRIM)
    leafy(k)
    less(k, -1)


def bulb(k, x, y, z, R, n, m, mat=HULL):
    """A ball, its poles closed."""
    k.lathe([(R * math.sin(PI * i / m), z - R * math.cos(PI * i / m)) for i in range(m + 1)], n, mat, (x, y))


def gable(k, w, d, z, h, mat, out=.4, end=None):
    """A roof of two slopes along x, on a house w by d, its ends closed."""
    a, b = w / 2 + out, d / 2 + out
    v = [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z), (-a, 0, z + h), (a, 0, z + h)]
    k.put(v, [((0, 1, 5, 4), mat, 0, None), ((2, 3, 4, 5), mat, 0, None), ((1, 2, 5), end or mat, 0, None), ((3, 0, 4), end or mat, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])


def slope(k, w, d, z, h, mat, t=.25, out=.5):
    """A sheet that leans from front (-y) to back."""
    a, b = w / 2 + out, d / 2 + out
    v = [(x, y, z + (h if y > 0 else 0) + e) for e in (0, t) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]
    k.put(v, [((4, 5, 6, 7), mat, 0, None), ((3, 2, 1, 0), TRIM, 0, None)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), mat, 0, None) for i in range(4)])


def cloth(k, pts, mat):
    """Four corners of cloth or tin, seen from both sides."""
    p = [Vector(q) for q in pts]
    n = (p[1] - p[0]).cross(p[2] - p[0]).normalized() * .03
    raw(k, [tuple(q + n) for q in p] + [tuple(q - n) for q in p], [((0, 1, 2, 3), mat, 0, None), ((7, 6, 5, 4), mat, 0, None)])


def flight(k, a, b, w, n):
    """Steps from a up to b."""
    l = math.dist(a[:2], b[:2])
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            k.box(l * i / n, l, -w / 2, w / 2, a[2] - .3 if i == 0 else lerp(a[2], b[2], i / n) - .05, lerp(a[2], b[2], (i + 1) / n), CAST)
            less(k, 0, 3)


def post3(k, x, y, z0, z1, R, mat=TRIM, head=1.0):
    """From afar: a mast, a column, of three sides."""
    k.loft([(ring(x, y, R, 3, .5), z0), (ring(x, y, R * head, 3, .5), z1)], mat)
    less(k, -2)


def can(k, x, y, R, z0, z1, n=5, mat=HULL, top=TRIM, foot=1.0):
    """From afar: a tank, a deck."""
    k.loft([(ring(x, y, R * foot, n, .3), z0), (ring(x, y, R, n, .3), z1)], mat, top)
    less(k, -2)


def chest(k, x, y, w, d, z0, z1, turn=0.0, mat=STONE, top=ROOF):
    """A box set down askew, no bottom to it."""
    with k.at(x, y, 0, turn):
        k.box(-w / 2, w / 2, -d / 2, d / 2, z0, z1, mat, top)
        less(k, 0)


# ---- Words: ports and works ----

def plinth(k, q, z, tall, r, wall=PLATES, hue=WHITE, top=ROOF):
    """What a quarter of work stands on: great doors, buttresses, a gallery half way up, pipes that come down."""
    o, k.cap = rect(*q), tall
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, wall], top, TRIM)
    if k.far:
        return
    with laid(k):
        hem(k, grown(o, .30), z - .6, k.by(.14, .22, .3), hue)
        for i, (a, b) in enumerate(sides(q)):
            l = math.dist(a, b)
            with k.wall(a, b):
                n = k.by(7, 3, 1)
                m = 4 * round(z * .55 / 4)
                k.box(.2, l - .2, m, m + .5, -SUNK, 3.0, TRIM)
                less(k, 0)
                for j in range(n + 1):
                    u = min(max(l * j / n, .9), l - .9)
                    k.box(u - .8, u + .8, 1, z - 1.6, -SUNK, 1.6, (CAST, TRIM)[(i + j) % 2])
                    less(k, 0, 2)
                if not k.near:
                    continue
                k.box(.2, l - .2, m + 1.5, m + 1.6, 2.9, 3.0, TRIM)
                less(k, 0)
                for j in range(n):
                    u0, u1, e = l * j / n + 1.6, l * (j + 1) / n - 1.6, r.random()
                    if e < .42:
                        # A door for lorries, lit from over it.
                        h = r.choice((7, 9, 11))
                        panel(k, u0, u1, m + .5, m + h, .35, MACHINE)
                        panel(k, u0 - .4, u1 + .4, m + h, m + h + .5, .9, HULL)
                        tube(k, (u0 + 1, m + h - .2, .8), (u1 - 1, m + h - .2, .8), .10, hue)
                    elif e < .70:
                        for v in range(3):
                            x = lerp(u0, u1, (v + .5) / 3)
                            k.pipe([(x, 2, .9), (x, z - 3 - 2 * v, .9)], .45, 5, (TRIM, HULL, TRIM)[v])
                            less(k, -1, -2)
                    elif e < .86:
                        sheet(k, (u0, m + 1, .14), (u1 - u0, 0, 0), (0, 5, 0), STALL, HALL + r.randrange(8), (u1 - u0, 5))
                    else:
                        panel(k, u0, u1, 6, m - 4, 1.4, MACHINE, ROOF)


def lamps(k, x, y, z, h, turn, n=2, which=FLOOD):
    """A mast, its floodlights turned down on the ground before it."""
    if k.far:
        return
    if k.near:
        k.box(x - .28, x + .28, y - .28, y + .28, z - .1, z + h, TRIM)
        less(k, 0, 1)
    else:
        return post3(k, x, y, z, z + h, .7)
    with k.at(x, y, z + h, turn):
        k.box(-1.9, 1.9, -.25, .25, -.2, .3, TRIM)
        for i in range(n if k.near else 1):
            u = lerp(-1.2, 1.2, i / max(1, n - 1)) if k.near else 0
            w = .55 if k.near else 1.7
            v = [(u - w, -.75, -.55), (u + w, -.75, -.55), (u + w, -.35, .45), (u - w, -.35, .45), (u - w, .1, -.2), (u + w, .1, -.2)]
            k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 5, 4), TRIM, 0, None), ((0, 4, 5, 1), TRIM, 0, None), ((0, 3, 4), TRIM, 0, None), ((1, 5, 2), TRIM, 0, None)])
            sheet(k, (u - w * .85, -.80, -.50), (2 * w * .85, 0, 0), (0, .36, .86), TUBE, which, (1, 1))


def along(k):
    """x ahead: what is drawn in the plan is a section across the way, z of it the way."""
    return k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))


def craft(k, x, y, z, turn, L, r, kind=0):
    """A working ship at rest on its legs, L metres long. 0: a fat hold, a cab under its brow, an engine on each flank.
    1: two thin hulls with the freight slung between them. 2: a flat one with short wings folded up."""
    s = L / 30
    with k.at(x, y, z, turn):
        def spine(rows, mat=HULL, c=0.0, fine=2):
            """(x, wide, high, middle of its height) from stern to nose."""
            if not k.near and len(rows) > 4:
                rows = [rows[1], rows[-3], rows[-1]]
            with along(k):
                k.loft([(soft(c, h * s, w * s, t * s, min(w, t) * s * .30, k.by(fine, 1, 1)), a * s) for a, w, t, h in rows], mat, flags=(1,))
        if k.far:
            return k.box(-L * .45, L * .42, -L * .17, L * .17, .5, L * .2, HULL)
        if kind == 0:
            spine([(-14, 5.0, 3.6, 5.0), (-13, 9.4, 6.0, 4.8), (4, 10, 6.4, 4.8), (9.5, 8.0, 5.4, 4.5), (13.6, 4.8, 3.0, 3.8), (15, 2.6, 1.5, 3.5)])
            for e in (-1, 1):
                spine([(-15, 2.6, 2.6, 4.4), (-14, 3.6, 3.8, 4.4), (-4, 3.6, 3.8, 4.4), (-2, 2.2, 2.6, 4.3)], TRIM, e * 6.4 * s, 1)
        elif kind == 1:
            for e in (-1, 1):
                spine([(-15, 2.6, 2.8, 4.0), (-13.5, 3.8, 4.2, 4.0), (6, 3.6, 4.0, 4.0), (13, 2.0, 2.0, 3.4), (14.6, .8, .9, 3.2)], HULL, e * 6.0 * s, 1)
            spine([(4, 7.0, 3.0, 4.6), (6, 8.4, 4.4, 4.8), (9, 6.4, 3.6, 4.8), (11, 3.6, 1.8, 4.3)], TRIM)
            k.box(-12 * s, 5 * s, -4.6 * s, 4.6 * s, 3.2 * s, 3.9 * s, MACHINE)
        else:
            spine([(-13, 8.0, 1.6, 4.0), (-12, 12.0, 3.4, 3.9), (0, 11.0, 4.0, 4.0), (9, 6.4, 3.0, 3.7), (14, 2.4, 1.2, 3.2)])
            for e in (-1, 1):
                k.bar((-7 * s, e * 5.2 * s, 4.2 * s), (-9.5 * s, e * 9.4 * s, 9.4 * s), 7.0 * s, .5 * s, HULL)
        if not k.near:
            return
        # Its panes, its nozzles, its legs, what is bolted on its back.
        if kind == 0:
            k.loft([(rect(8.2 * s, 12.6 * s, -2.7 * s, 2.7 * s), 5.6 * s), (rect(8.0 * s, 10.6 * s, -2.0 * s, 2.0 * s), 7.1 * s)], WATER, TRIM)
            k.box(-9 * s, -3 * s, -2.6 * s, 2.6 * s, 7.8 * s, 8.8 * s, TRIM)
            k.box(-1 * s, 5 * s, -1.5 * s, 1.5 * s, 7.8 * s, 8.3 * s, MACHINE)
            jets, feet = ((-6.4, 4.4, 1.5, -15), (6.4, 4.4, 1.5, -15), (0, 5, 1.7, -14)), ((9, 0), (-9, -3.8), (-9, 3.8), (2, -3.8), (2, 3.8))
            for e in (-1, 1):
                k.box(-6 * s, 1 * s, *sorted((e * 4.9 * s, e * 5.35 * s)), 3.2 * s, 6.2 * s, MACHINE)
        elif kind == 1:
            k.loft([(rect(7 * s, 11 * s, -2.6 * s, 2.6 * s), 5.4 * s), (rect(6.6 * s, 9.4 * s, -1.9 * s, 1.9 * s), 7.4 * s)], WATER, TRIM)
            for i in range(3):
                for j in range(2):
                    if (i, j) != (2, 1):
                        k.box((-11.6 + 5.4 * i) * s, (-6.6 + 5.4 * i) * s, (-4.3 + 4.4 * j) * s, (-.1 + 4.4 * j) * s, 3.8 * s, (6.6 + .1 * i) * s, (TRIM, HULL, MACHINE)[(i + 2 * j) % 3])
                        less(k, 0)
            jets, feet = ((-6, 4, 1.2, -15), (6, 4, 1.2, -15)), ((9, -6), (9, 6), (-10, -6), (-10, 6))
        else:
            k.loft([(rect(6 * s, 11.4 * s, -2.4 * s, 2.4 * s), 4.8 * s), (rect(5.6 * s, 8.8 * s, -1.6 * s, 1.6 * s), 6.3 * s)], WATER, TRIM)
            k.box(-11 * s, -2 * s, -2.0 * s, 2.0 * s, 5.6 * s, 6.6 * s, MACHINE)
            jets, feet = ((-3.2, 4, 1.1, -13), (0, 4, 1.1, -13), (3.2, 4, 1.1, -13)), ((8, 0), (-8, -4.4), (-8, 4.4))
        for c, h, R, a in jets:
            with along(k):
                k.lathe([(R * s * 1.15, (a - 1.6) * s), (R * s * .8, (a + .3) * s)], 8, MACHINE, (c * s, h * s))
                lit_end = [(c * s + R * s * .8 * math.cos(TAU * i / 8), h * s + R * s * .8 * math.sin(TAU * i / 8)) for i in range(8)]
                k.box(lit_end[4][0] + .1, lit_end[0][0] - .1, h * s - .1, h * s + .1, (a - 1.75) * s, (a - 1.6) * s, TRIM)
                lit(k, ICE)
        for u, v in feet:
            k.box((u - .3) * s, (u + .3) * s, (v - .3) * s, (v + .3) * s, .2, 2.6 * s, TRIM)
            k.box((u - .9) * s, (u + .9) * s, (v - .7) * s, (v + .7) * s, 0, .3, TRIM)
        for e in (-1, 1):
            k.box(4 * s, 4.5 * s, *sorted((e * 5.0 * s, e * 5.4 * s)), 4.6 * s, 5.0 * s, TRIM)
            lit(k, RED if e > 0 else GREEN)


def landing(k, x, y, z, R, n, r, z0, hue=AMBER, turn=0.0, mark=0, clear=None):
    """A deck to land on: its drum and struts, a pale rim, rings and bars of paint, lamps in its edge, a hatch where
    things go down."""
    c = (x, y)
    m = n if n < 9 else k.by(n, n // 2, n // 3)
    k.lathe([(R * .88, z - 3.0), (R, z - 1.6), (R, z)], m, [MACHINE, TRIM], c, top=CAST, turn=turn, flags=(0,))
    flat(k, ring(*c, R * .74, m, turn), z + .08, ROOF)
    k.lathe([(R * .42, z0 - .05), (R * .36, z - 2.9)], k.by(12, 6, 4), PLATES, c)
    less(k, -1, -2)
    if k.far:
        return
    hoop(k, c, R * .80, R * .87, z + .10, m, HULL, turn, turn + TAU)
    hem(k, ring(*c, R + .10, m, turn), z - .7, k.by(.13, .24, .3), hue)
    if not k.near:
        return
    p = z + .16
    if mark == 0:
        hoop(k, c, R * .34, R * .40, p, 20)
        for i in range(4):
            a = turn + (i + .5) * PI / 2
            u = Vector((math.cos(a), math.sin(a)))
            stripe(k, tuple(Vector(c) + u * R * .46), tuple(Vector(c) + u * R * .68), R * .07, p)
    elif mark == 1:
        for i in range(3):
            hoop(k, c, R * .50, R * .58, p, 6, HULL, turn + i * TAU / 3, turn + i * TAU / 3 + 1.5)
        stripe(k, (x - R * .3, y), (x + R * .3, y), R * .09, p)
        stripe(k, (x, y - R * .3), (x, y - R * .05), R * .09, p)
    else:
        o = ring(*c, R * .60, m, turn)
        for i in range(m):
            a, b = Vector(o[i]), Vector(o[(i + 1) % m])
            stripe(k, tuple(a.lerp(b, .1)), tuple(a.lerp(b, .9)), R * .05, p)
        stripe(k, (x - R * .2, y - R * .2), (x + R * .2, y + R * .2), R * .06, p)
        stripe(k, (x + R * .2, y - R * .2), (x - R * .2, y + R * .2), R * .06, p + .05)
    # The hatch of the lift, its frame.
    a = r.uniform(0, TAU) if clear is None else clear
    with k.at(x, y, 0, a):
        q = (R * .44, R * .70, -R * .12, R * .12)
        flat(k, rect(*q), z + .22, MACHINE)
        for i in range(4):
            u = lerp(q[0], q[1], (i + .5) / 4)
            stripe(k, (u - .3, q[2] + .2), (u + .3, q[3] - .2), .35, z + .27)
    for i in range(24):
        # Lamps let into the edge.
        a = turn + TAU * (i + .5) / 24
        g = R * .93 * (math.cos(PI / m) / math.cos((a - turn) % (TAU / m) - PI / m) if m < 9 else 1)
        u, v = x + g * math.cos(a), y + g * math.sin(a)
        k.box(u - .20, u + .20, v - .20, v + .20, z - .05, z + .28, TRIM)
        less(k, 0)
        lit(k, (hue, WHITE)[i % 2])
    q = 9 if m > 8 else m
    for i in range(q):
        # Struts from the drum to the rim; under the rim a gutter of pipes.
        a = turn + TAU * i / q
        u, v = math.cos(a), math.sin(a)
        k.bar((x + R * .38 * u, y + R * .38 * v, lerp(z0, z, .25)), (x + R * .86 * u, y + R * .86 * v, z - 2.4), .8, 1.0, TRIM)
        less(k, 0, 1)
    k.lathe([(R * .43, z0 + 1), (R * .43, z0 + 1.6)], 12, HULL, c)
    less(k, -1, -2)


def cart(k, x, y, z, turn, r, l=4.2):
    """What drives about on a deck, with something on it or not."""
    if not k.near:
        return
    with one(k), k.at(x, y, z, turn):
        k.box(-l / 2, l / 2, -.95, .95, .35, 1.0, HULL)
        k.box(l * .22, l * .48, -.85, .85, .95, 2.1, WATER, HULL)
        less(k, 0)
        if r.random() < .7:
            k.box(-l * .46, l * .12, -.85, .85, .98, r.uniform(1.6, 2.6), r.choice((TRIM, MACHINE, STONE)))
            less(k, 0)
        for e in (-l * .3, l * .3):
            k.box(e - .4, e + .4, -1.0, 1.0, 0, .5, MACHINE)
            less(k, 0, 1)


def freight(k, q, z, r, high=3, full=.85, turn=False, gap=.35):
    """Boxes twelve metres long in rows, stacked as they came."""
    l, w, h = 6.1, 2.44, 2.7
    if not k.near:
        l, w = 12.2, 5.0
    a, b = (w, l) if turn else (l, w)
    nx, ny = max(1, int((q[1] - q[0]) / (a + gap))), max(1, int((q[3] - q[2]) / (b + gap)))
    for i in range(nx):
        for j in range(ny):
            if r.random() > (full if k.near else .97):
                continue
            x, y = q[0] + (a + gap) * i, q[2] + (b + gap) * j
            m = r.randint(1, high)
            if not k.near:
                k.box(x, x + a, y, y + b, z - .05, z + h * m * .8, r.choice((HULL, TRIM, MACHINE)))
                less(k, 0)
                continue
            for c in range(m):
                e = r.uniform(-.1, .1)
                k.box(x + e, x + a + e, y, y + b, z + h * c, z + h * c + h - .06, r.choice((HULL, HULL, TRIM, MACHINE, PLATES, CAST)))
                less(k, 0)


def crane(k, x0, x1, y0, y1, z, h, over, r, at=.5):
    """A gantry on rails: four legs, two beams that go on past them, a cab and what hangs from it."""
    ym = lerp(y0, y1, .5)
    if k.far:
        k.box(x0 - over, x1 + over, ym - 1.6, ym + 1.6, z + h - 2.4, z + h, HULL)
        for x in (x0, x1):
            k.box(x - .8, x + .8, y0, y1, z, z + h - 2.4, HULL)
            less(k, 0, 1)
        return
    for x in (x0, x1):
        for y in (y0, y1):
            k.bar((x, y, z), (x, lerp(y, ym, .55), z + h - 2.2), 1.0, 1.0, HULL)
            k.box(x - .9, x + .9, y - 1.6, y + 1.6, z, z + 1.0, MACHINE)
        k.box(x - .4, x + .4, y0 + .8, y1 - .8, z + h * .32, z + h * .32 + .9, HULL)
        stripe(k, (x, -48), (x, 48), .30, z + .14, TRIM)
    for e in (-1.7, 1.7):
        k.box(x0 - over, x1 + over, ym + e - .5, ym + e + .5, z + h - 2.4, z + h, HULL)
    for x in (x0 - over, x1 + over, (x0 + x1) / 2):
        k.box(x - .5, x + .5, ym - 1.7, ym + 1.7, z + h - 1.9, z + h - .4, TRIM)
    u = lerp(x0, x1, at)
    k.box(u - 2.4, u + 2.4, ym - 2.4, ym + 2.4, z + h - .1, z + h + 1.6, MACHINE, TRIM)
    if k.near:
        k.box(u + 2.6, u + 4.6, ym - 1, ym + 1, z + h - 5, z + h - 2.5, WATER, HULL)
        for a in (-1.8, 1.8):
            for b in (-.9, .9):
                rod(k, [(u + a, ym + b, z + h * .55), (u + a, ym + b, z + h - .1)], .06, TRIM, 3)
        k.box(u - 3.05, u + 3.05, ym - 1.22, ym + 1.22, z + h * .55 - 2.7, z + h * .55, HULL)
        for x in (x0, x1):
            for y in (y0, y1):
                blinker(k, x, y, z + 1.4, .22)
        tube(k, (x0 - over, ym - 2.3, z + h - 2.2), (x1 + over, ym - 2.3, z + h - 2.2), .09, AMBER)
        n = 9
        for i in range(n):
            x = lerp(x0 - over, x1 + over, (i + .5) / n)
            k.box(x - .08, x + .08, ym + 2.15, ym + 2.3, z + h, z + h + 1.1, TRIM)
            less(k, 0, 1)
        k.box(x0 - over, x1 + over, ym + 2.15, ym + 2.3, z + h + 1.05, z + h + 1.15, TRIM)


def drums(k, pts, z, r, mats=(HULL, TRIM)):
    """Tanks: (x, y, R, h). A sill, a stair wound round, a rail, a hatch."""
    for i, (x, y, R, h) in enumerate(pts):
        n = k.by(20 if R > 7 else 12, 9, 6)
        k.lathe([(R, z - .05), (R, z + h), (R * .5, z + h + R * .13), (0, z + h + R * .17)], n, [mats[i % len(mats)], TRIM, TRIM], (x, y))
        if not k.near:
            continue
        for f in (.33, .66, 1.0):
            k.lathe([(R + .22, z + h * f - .25), (R + .22, z + h * f + .1)], n, TRIM, (x, y), top=TRIM)
            less(k, -2)
        m, a0 = max(6, int(h * .8)), r.uniform(0, TAU)
        for j in range(m):
            a, b = a0 + j * 1.6 / R, a0 + (j + 1) * 1.6 / R
            k.bar(((R + .6) * math.cos(a) + x, (R + .6) * math.sin(a) + y, z + h * j / m), ((R + .6) * math.cos(b) + x, (R + .6) * math.sin(b) + y, z + h * (j + 1) / m), .9, .25, TRIM)
            less(k, 0, 1)
        hoop(k, (x, y), R - .25, R - .15, z + h + 1.0, n, TRIM)
        k.box(x + R * .3, x + R * .3 + 1.2, y - .6, y + .6, z + h, z + h + R * .2 + .8, MACHINE)
        if R > 7:
            blinker(k, x, y, z + h + R * .17 + .4, .3)


def rack(k, a, b, z, h, w, n, r, step=8.0):
    """Pipes side by side on their frames, from a to b (along x or y)."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if k.far:
            return k.box(0, l, -w / 2, w / 2, z + h - .6, z + h + .6, TRIM)
        for i in range(k.by(n, max(2, n // 3), 1)):
            y = lerp(-w / 2 + .5, w / 2 - .5, (i + .5) / k.by(n, max(2, n // 3), 1))
            R = r.choice((.30, .42, .62)) if k.near else .8
            up = z + h + R + (1.7 if i % 3 == 2 and k.near else 0)
            k.pipe([(0, y, up), (l, y, up)], R, k.by(6, 4, 3), (HULL, TRIM, MACHINE)[i % 3])
            less(k, -1, -2)
        m = max(1, round(l / step))
        for i in range(m + 1 if k.near else 0):
            x = lerp(.3, l - .3, i / m)
            for y in (-w / 2, w / 2):
                k.box(x - .2, x + .2, y - .2, y + .2, z - .1, z + h + 1.8, TRIM)
                less(k, 0, 1)
            for u in (z + h - .35, z + h + 1.4):
                k.box(x - .2, x + .2, -w / 2, w / 2, u, u + .3, TRIM)


def port1(k, p, s):
    """Where one lands: four decks, unlike in size, in height and in outline, over a yard of tanks and pits; a ship on
    two of them, a glass lounge between, gangways to all."""
    r, z = random.Random(s * 23 + 1), 34
    plinth(k, ALL, z, 70, r, PLATES, AMBER, CAST)
    D = [(-20.5, -18.0, 47, 27.5, 28, .1, 0, AMBER), (27.5, 27.5, 41, 20.0, 8, PI / 8, 1, ICE), (31.5, -29.0, 50.5, 16.0, 24, 0, 2, WHITE), (-31.0, 31.0, 40, 16.0, 6, .2, 1, AMBER)]
    M = ((-47, -47, z, 26, .8), (4.5, -36, z, 25, -1.0), (47.5, 8, z, 22, 2.8), (-47.5, 13.5, z, 22, 2.2), (6, 47, z, 20, 1.2), (47.6, -47.6, z, 27, .54))
    if k.far:
        with laid(k):
            for (x, y, h, R, *_), n in zip(D, (8, 7, 6, 6)):
                can(k, x, y, R, h - 3.2, h, n, HULL, ROOF, .86)
            for x, y, h, L, a in ((-20, -20, 47, 28, .55), (28, 28, 41, 19, -2.2), (31.5, -30, 50.5, 13, 1.9)):
                chest(k, x, y, L, L * .38, h, h + L * .24, a, HULL, TRIM)
            can(k, 1.5, 17, 11, z, 47.5, 6, WATER, HULL)
            can(k, 12.5, -42, 5.2, z, z + 7.5, 5)
            for x, y, zz, h, _ in M:
                post3(k, x, y, zz, zz + h, .6)
        return
    with laid(k):
        for x, y, h, R, n, a, m, hue in D:
            landing(k, x, y, h, R, n, r, z, hue, a, m, {0: 2.6, 1: 2.2, 2: .7}.get(m) if n > 8 else 3.9)
        craft(k, -19, -20, 47.1, .55, 31, r, 0)
        craft(k, 28.5, 28, 41.1, -2.2, 21, r, 1)
        craft(k, 31.5, -30, 50.6, 1.9, 15, r, 2)
        # The lounge between them: a lens of glass, a roof that hovers.
        n = k.by(18, 10, 6)
        c = (1.5, 17)
        o = oval_(c, 8.5, 12.5, n)
        skin(k, [(o, z), (grown(o, .9), 47)], WATER, ROOF, wound=True)
        k.loft([(grown(o, 2.2), 47), (grown(o, 2.4), 47.6)], HULL, ROOF, TRIM)
        hem(k, grown(o, 2.5), 47.2, k.by(.10, .2, .3), WHITE)
        # Gangways.
        for a, b, h in (((-1, 6), (-4.5, 2.0), 44.4), ((9, 20), (12, 22), 39.6), ((-7, 20), (-17, 26), 38.6), ((7, 6), (22, -18), 44.4)):
            bridge_to(k, a, b, h, 3.0, 3.0, WHITE)
        # The yard under them.
        drums(k, [(12.5, -42, 5.2, 7.5), (1.5, 40.5, 4.8, 6.5), (45, 2.5, 3.6, 8), (45, -5.5, 3.2, 6)], z, r)
        rack(k, (13.5, -48), (13.5, 2), z, 4.2, 4.4, k.by(5, 3, 1), r)
        rack(k, (-48.5, 11.8), (-9, 11.8), z, 3.2, 3.2, k.by(4, 2, 1), r)
        # Pits, their grates and their lit throats.
        for x, y, w, d in ((-36, 2.5, 13, 8), (-41, -41, 9, 9), (13, -19, 7, 12), (43.5, 45, 8, 6)) if not k.far else ():
            stand(k, x - w / 2 - .6, x + w / 2 + .6, y - d / 2 - .6, y + d / 2 + .6, z, z + .7, HULL, TRIM)
            flat(k, rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2), z + .78, UNDER)
            for i in range(k.by(6, 0, 0)):
                u = lerp(x - w / 2, x + w / 2, (i + .5) / 6)
                k.box(u - .2, u + .2, y - d / 2 - .2, y + d / 2 + .2, z + .6, z + 1.0, MACHINE)
                less(k, 0)
            tube(k, (x - w / 2, y - d / 2 - .1, z + .9), (x + w / 2, y - d / 2 - .1, z + .9), k.by(.12, .2, .3), AMBER)
        if k.near:
            kerb(k, rect(*ALL), z, 1.2, .3, TRIM)
            freight(k, (-47.5, -20, 39, 47), z, r, 2, .5)
            transformers(k, (18, 34, 4, 14), z, r)
            for i in range(7):
                x, y = ((-48, -28), (-48, -6), (-12, -47.8), (-34, -47.5), (24, -47), (47.6, 22), (14, 47))[i]
                cooler(k, x + (1.2 if x < 0 else -1.2), y, z, .8)
            roof(k, (c[0] - 5, c[0] + 5, c[1] - 8, c[1] + 8), 47.6, r, ("plant", "light", "dishes"), 8, False)
            freight(k, (20, 45, -10, 2), z, r, 2, .6)
            for x, y, a in ((18, 4, .3), (24, 6, 1.4), (-44, 9, 0), (-46, -46, .8), (8, -46, 1.5), (-10, 44, .2), (-12, 47, .1), (6, 31, 1.2)):
                cart(k, x, y, z, a, r)
            for x, y, h, a in ((-20.5 + 27.5 * math.cos(b) * .97, -18 + 27.5 * math.sin(b) * .97, 47, b) for b in (-2.3, -.75, 3.6)):
                # Fuel posts at the edge, a hose to each.
                k.box(x - .6, x + .6, y - .6, y + .6, h, h + 2.2, HULL)
                k.box(x - .3, x + .3, y - .3, y + .3, h + 2.1, h + 2.6, TRIM)
                lit(k, WHITE)
                cable(k, (x, y, h + 1.8), (x - 6 * math.cos(a) + 2, y - 6 * math.sin(a), h + .4), 1.0, .12, 5)
            for x, y, a in ((-12, 2.5, .2), (-9.5, 2.0, .2), (24, 41, .8), (37, 15, 2)):
                cart(k, x, y, 47.1 if y < 5 else 41.1, a, r, 3.4)
            # Fences that turn the blast away.
            for x, y, h, R, a0, a1 in ((-20.5, -18, 47, 27.0, 3.7, 4.9), (31.5, -29, 50.5, 15.6, -.9, .5), (27.5, 27.5, 41, 18.2, .5, 1.0)):
                m = 9
                for i in range(m):
                    a, b = lerp(a0, a1, i / m), lerp(a0, a1, (i + .9) / m)
                    k.bar((x + R * math.cos(a), y + R * math.sin(a), h + 1.5), (x + R * math.cos(b), y + R * math.sin(b), h + 1.5), .3, 2.8, TRIM)
        for x, y, zz, h, a in M:
            lamps(k, x, y, zz, h, a, 3)


def port2(k, p, s):
    """Freight: three hangars under round roofs with their doors on the apron, one of them open; a long shed of saw
    teeth; boxes by the hundred under a gantry, a train."""
    r, z = random.Random(s * 23 + 2), 36
    plinth(k, ALL, z, 80, r, PLATES, WHITE, CAST)
    with laid(k):
        # The hangars, their doors to -y.
        xs = ((-48.6, -23, 57, 0), (-22, 3, 60, 1), (4, 25, 54, 0))
        for i, (a, b, top, open_) in enumerate(xs):
            y0, y1, c, w = 13 + 2.5 * (i % 2), 48.6, (a + b) / 2, b - a
            with k.at(c, 0, 0, PI / 2):
                k.barrel(y0, y1, w, z - .05, top - 9, 8.4 if not k.far else 10.4, PLATES, (TRIM, HULL, TRIM)[i], PLATES, k.by(14, 6, 3))
                for j in range(k.by(9, 0, 0)):
                    x = lerp(y0 + .4, y1 - .4, j / 8)
                    q = [(x, (w / 2 + .1) * math.cos(PI * e / 8), top - 9 + 8.6 * math.sin(PI * e / 8)) for e in range(9)]
                    rod(k, q, .28, TRIM, 3)
            if k.far:
                continue
            with k.wall((a, y0), (b, y0)):
                h = top - 10 - z
                if open_:
                    sheet(k, (1.6, z + .1, .12), (w - 3.2, 0, 0), (0, h, 0), STALL, HALL + 2, (w - 3.2, h))
                else:
                    n = k.by(5, 1, 1)
                    for j in range(n):
                        # Leaves of the door, one before the other.
                        panel(k, lerp(1.4, w - 1.4, j / n) + .1, lerp(1.4, w - 1.4, (j + 1) / n) - .1, z, z + h, .35 + .3 * (j % 2), (MACHINE, TRIM)[(i + j) % 2 if k.near else 0])
                panel(k, .6, w - .6, z + h, z + h + 1.1, 1.0, HULL)
                tube(k, (1, z + h - .1, 1.2), (w - 1, z + h - .1, 1.2), k.by(.12, .22, .3), (WHITE, AMBER, WHITE)[i])
            if k.near:
                with k.wall((a, y0 + 1), (b, y0 + 1)):
                    # A window in the brow of each, a walk under it, lamps on arms.
                    k.plate([(w / 2 + w * .34 * math.cos(PI * e / 8), top - 8.6 + 6.0 * math.sin(PI * e / 8)) for e in range(9)], .5, 1.12, TRIM, WATER)
                    for e in range(5):
                        u = lerp(w * .24, w * .76, e / 4)
                        k.box(u - .1, u + .1, top - 8.6, top - 8.6 + 6 * math.sqrt(max(0, 1 - ((u - w / 2) / (w * .34)) ** 2)), 1.1, 1.25, TRIM)
                        less(k, 0)
                    for u in (2, w - 2):
                        k.box(u - .1, u + .1, z + 9, z + 9.2, 0, 3.4, TRIM)
                        k.box(u - .4, u + .4, z + 8.7, z + 9, 2.8, 3.6, TRIM)
                        lit(k, WHITE)
                for y in (y0 + 7, y0 + 15, y0 + 23):
                    for e in (-1, 1):
                        k.box(c + e * 3.0 - 1.1, c + e * 3.0 + 1.1, y - 2.4, y + 2.4, top - 2.6, top - .1 - w * .004, WATER, WATER)
                        less(k, 0)
                for j in range(4):
                    y = lerp(y0 + 5, y1 - 4, j / 3)
                    k.lathe([(.9, top - 1.6), (.9, top + .4), (1.4, top + .9), (0, top + 1.6)], 8, [TRIM, TRIM, HULL], (c, y))
                with k.wall((a, y0), (b, y0)):
                    name = r.choice((GOLD, BLUE, PALE))
                    board(k, (w * .28, top - 6.4, .25), (w * .44, 0, 0), (0, 2.6, 0), LETTERS, name, (5, 1), .2)
        # The shed of saw teeth along +x.
        x0, x1, m = 29, 48.6, k.by(7, 7, 3)
        for i in range(m):
            a, b = lerp(-48.6, 48.6, i / m), lerp(-48.6, 48.6, (i + 1) / m)
            h = 48 + (1.5 if i % 3 == 1 else 0)
            v = [(x, y, zz) for x in (x0, x1) for y, zz in ((a, z - .05), (b, z - .05), (b, h + 7.0), (b - 1.0, h + 7.2), (a, h))]
            k.put(v, [((1, 6, 7, 2), WATER, 0, None), ((2, 7, 8, 3), TRIM, 0, None), ((3, 8, 9, 4), ROOF, 0, None), ((4, 9, 5, 0), PLATES, 0, None), ((0, 1, 2, 3, 4), PLATES, 0, None), ((9, 8, 7, 6, 5), PLATES, 0, None)])
            if k.near:
                with k.wall((x0, b), (x0, a)):
                    # Docks: a door, a roof over it, a lorry now and then.
                    for u in (3.4, 9.6):
                        panel(k, u - 2, u + 2, z + 1.1, z + 5.6, .25, (MACHINE, HULL)[(i + int(u)) % 2])
                        k.box(u - 2.4, u + 2.4, z + 6, z + 6.2, -SUNK, 2.4, HULL)
                        less(k, 0)
                    tube(k, (.8, z + 7.2, .3), (13, z + 7.2, .3), .08, AMBER)
                for u in (3.4, 9.6):
                    if r.random() < .55:
                        cart(k, x0 - 5.6, b - u, z, PI, r, 9)
                for j in range(9):
                    # Bars before the glass of each tooth; a gutter at its foot.
                    u = lerp(x0 + .2, x1 - .2, j / 8)
                    k.box(u - .09, u + .09, b - .05, b + .16, h, h + 7.0, TRIM)
                    less(k, 0, 1)
                k.box(x0 - .3, x1 + .3, b - 1.1, b + .3, h + 6.95, h + 7.4, TRIM)
                k.box(x0 - .3, x0 + .1, a, b, h + .1, h + .5, TRIM)
                for u in (.3, .7):
                    stand(k, lerp(x0, x1, u) - 1.3, lerp(x0, x1, u) + 1.3, a + 3, a + 6, h + 1, h + 3.2, MACHINE, TRIM)
        if k.far:
            for q, h in (((-45, -18, -46, -26), 7.5), ((-14, 15, -46, -37), 9.0), ((-45, -10, -23, -15), 6)):
                k.box(*q, z - .1, z + h, (HULL, TRIM)[int(h) % 2], (HULL, MACHINE)[int(h) % 2])
                less(k, 0)
            k.box(-48.6, 19.8, -37.7, -34.3, z + 24.6, z + 27.4, HULL)
            k.box(-48.6, 19.8, -18.7, -15.3, z + 19.6, z + 22, HULL)
            for x in (-47.4, 18.6):
                for y, h in ((-36, 24.6), (-17, 19.6)):
                    post3(k, x, y, z, z + h, 1.1, HULL)
            return
        # The yard of boxes, the gantry, the rails.
        freight(k, (-45.5, 15.5, -46.5, -37), z, r, 5, .92)
        freight(k, (-45.5, 15.5, -35, -26), z, r, 4, .88)
        freight(k, (-45.5, 15.5, -23.5, -14.5), z, r, 4, .74)
        crane(k, -47.4, 18.6, -42, -30, z, 27, 1.2, r, .34)
        crane(k, -47.4, 18.6, -22, -12, z, 22, 1.2, r, .72)
        for y in (-8.5, -4.5):
            for e in (-.75, .75):
                stripe(k, (-48.8, y + e), (26, y + e), .22, z + .12, TRIM)
            x = -46 + r.uniform(0, 8)
            for i in range(k.by(5, 2, 0)):
                # Wagons.
                k.box(x, x + 11, y - 1.4, y + 1.4, z + .7, z + 1.3, MACHINE)
                if r.random() < .8:
                    k.box(x + .4, x + 5.3, y - 1.25, y + 1.25, z + 1.25, z + 4, r.choice((HULL, TRIM, CAST)))
                    less(k, 0)
                if r.random() < .8:
                    k.box(x + 5.7, x + 10.6, y - 1.25, y + 1.25, z + 1.25, z + 4, r.choice((HULL, TRIM, MACHINE)))
                    less(k, 0)
                x += 12
        craft(k, -10, 6.5, z, -PI / 2 + 1.5, 20, r, 1)
        craft(k, -37, 6.5, z, .25, 15, r, 2)
        if not k.near:
            return
        # Paint on the apron, trolleys, lamps.
        for x in (-34, -9.5, 14.5):
            stripe(k, (x, -1.5), (x, 13), .5, z + .10)
            hoop(k, (x, 4.5), 5.6, 6.2, z + .13, 16)
        stripe(k, (-48.5, -1.8), (26, -1.8), .6, z + .16)
        for i in range(46):
            # Pallets, waiting.
            x, y = r.uniform(-46, 25), r.choice((r.uniform(.5, 2), r.uniform(9.5, 12), r.uniform(-12.4, -11)))
            k.box(x - .7, x + .7, y - .6, y + .6, z + .1, z + r.uniform(.7, 1.9), r.choice((HULL, TRIM, STONE, MACHINE)))
            less(k, 0)
        for i in range(14):
            cart(k, r.uniform(-46, 24), r.choice((0, 11, -11.0)), z, r.uniform(-.3, .3), r, r.choice((4, 4, 7)))
        for x, y, a in ((-48, 0, 1.2), (26.6, -11, -1.4), (26.6, 9.5, -1.2), (-3, -10.4, PI), (-28, -10.4, 0), (21, -47, 2.2)):
            lamps(k, x, y, z, 21, a, 3)
        for x, y in ((22.5, -40), (22.5, -28), (22.5, -16)):
            stand(k, x - 1.6, x + 1.6, y - 3, y + 3, z, z + 3.2, WATER, HULL)
        kerb(k, rect(*ALL), z, 1.2, .3, TRIM)


def cuves(k, p, s):
    """A refinery: balls on their legs, tanks in their basins, columns of steel with rings of walkways, racks of pipes
    that tie it all, a flame at the end of a mast."""
    r, z = random.Random(s * 23 + 3), 30
    plinth(k, ALL, z, 80, r, STONE, AMBER, CAST)
    B = [(-34, 34.5, 11.5), (-9.5, 37, 9.0), (-37, 10.5, 8.6)]
    T = [(29, 29, 16.5, 13), (36, -5, 10.5, 19), (-37, -36, 10.2, 23), (-16.5, -39.5, 7.6, 17), (-.5, -41, 6.4, 25), (15, 41.5, 5.6, 17), (-38, -14, 7.2, 12)]
    C = [(-3, 7, 2.5, 74), (4, 11.5, 1.9, 66), (-8.5, 14, 2.2, 60), (5.5, 3, 1.5, 70), (-14, 4.5, 3.2, 52)]
    if k.far:
        with laid(k):
            for x, y, R in B:
                k.lathe([(R * .55, z + R * .3), (R, z + R * 1.3), (R * .62, z + R * 2.15)], 5, HULL, (x, y), top=HULL)
                less(k, -2)
            for x, y, R, h in T[:4]:
                can(k, x, y, R, z, z + h + 1, 6 if R > 9 else 5)
            for x, y, R, h in C[:3]:
                post3(k, x, y, z, h, R * 1.5, HULL)
            post3(k, 21.5, -38.5, z, 71, 2.2, HULL)
            post3(k, 44, -44, z, 78.5, 2.4, TRIM, .3)
            chest(k, 25.5, -38.5, 17, 17, z, z + 13, 0, PLATES)
            chest(k, 0, -25.5, 97, 6, z + 5.5, z + 8, 0, TRIM, MACHINE)
        return
    with laid(k):
        for x, y, R in B:
            n, h = k.by(20, 10, 6), z + R * 1.32
            bulb(k, x, y, h, R, n, k.by(10, 6, 3))
            for i in range(k.by(8, 4, 0)):
                a = TAU * i / k.by(8, 4, 1)
                u, v = x + R * .92 * math.cos(a), y + R * .92 * math.sin(a)
                k.box(u - .35, u + .35, v - .35, v + .35, z, h + R * .1, TRIM)
                less(k, 0, 1)
                if k.near:
                    b = a + TAU / 8
                    k.bar((u, v, z + 1), (x + R * .92 * math.cos(b), y + R * .92 * math.sin(b), h - 1), .18, .18, TRIM)
                    less(k, 0, 1)
            if k.near:
                k.lathe([(R + .15, h - .2), (R + 1.2, h - .1), (R + 1.2, h + .15), (R + .1, h + .15)], n, TRIM, (x, y))
                less(k, -1, -2)
                k.lathe([(R * .22, h + R * .95), (R * .22, h + R + .9)], 8, TRIM, (x, y))
                for j in range(10):
                    # The stair over its back.
                    a, b = PI * .5 * j / 10, PI * .5 * (j + 1) / 10
                    k.bar((x + (R + .5) * math.cos(a), y, h + (R + .5) * math.sin(a)), (x + (R + .5) * math.cos(b), y, h + (R + .5) * math.sin(b)), 1.0, .25, TRIM)
                    less(k, 0, 1)
                blinker(k, x, y, h + R + 1.3, .3)
        drums(k, T, z, r, (TRIM, HULL, HULL, TRIM))
        for i, (x, y, R, h) in enumerate(C):
            n = k.by(12, 6, 4)
            k.lathe([(R * 1.25, z), (R * 1.25, z + 5), (R, z + 7), (R, h - R), (R * .55, h - R * .25), (0, h)] if not k.far else [(R * 1.3, z), (R * 1.3, h)], n, (HULL, TRIM)[i % 2], (x, y))
            if not k.near:
                continue
            m = int((h - z) / 8)
            for j in range(1, m):
                # A walkway round each, its rail, now and then a lamp.
                a, zz = 1.9 * j + i, z + 8 * j + i * .6
                k.lathe([(R - .1, zz - .15), (R + 1.4, zz - .15), (R + 1.4, zz + .1), (R - .1, zz + .1)], 12, TRIM, (x, y))
                less(k, -1, -2)
                hoop(k, (x, y), R + 1.3, R + 1.42, zz + 1.1, 12, TRIM)
                k.box(x + (R + 1.3) * math.cos(a) - .2, x + (R + 1.3) * math.cos(a) + .2, y + (R + 1.3) * math.sin(a) - .2, y + (R + 1.3) * math.sin(a) + .2, zz + .9, zz + 1.4, TRIM)
                lit(k, (WHITE, AMBER)[j % 2])
            k.pipe([(x + R + .7, y, z + 3), (x + R + .7, y, h - 2), (x, y, h + .6)], .38, 5, TRIM)
            less(k, -1, -2)
            k.box(x - R - .75, x - R - .15, y - .35, y + .35, z, h - 3, TRIM)
            less(k, 0, 1)
            blinker(k, x, y, h + .3, .3)
        # The furnace, its two flues.
        k.box(17, 34, -47, -30, z - .1, z + 13, PLATES, ROOF)
        less(k, 0)
        for x, h in ((21.5, 71), (29, 66)):
            k.lathe([(2.1, z + 12.9), (1.5, h)], k.by(12, 7, 4), HULL, (x, -38.5), top=MACHINE)
            less(k, -2)
            if not k.far:
                hem(k, ring(x, -38.5, 1.75, k.by(10, 6, 4)), h - 1, .14, RED)
                k.lathe([(1.95, h - 8), (1.9, h - 5)], k.by(12, 7, 4), TRIM, (x, -38.5))
                less(k, -1, -2)
        # The flare.
        x, y = 44, -44
        if k.far:
            k.loft([(square(x, y, 4.0), z), (square(x, y, .8), 78)], TRIM)
        else:
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.bar((x + 2.4 * a, y + 2.4 * b, z), (x + .4 * a, y + .4 * b, 74), .4, .4, TRIM)
                less(k, 0, 1)
            m = k.by(8, 3, 0)
            for i in range(m):
                f, g = i / m, (i + 1) / m
                u, v, a, b = lerp(2.4, .4, f), lerp(2.4, .4, g), lerp(z, 74, f), lerp(z, 74, g)
                k.box(x - v, x + v, y - v, y + v, b - .12, b + .12, TRIM)
                if k.near:
                    for q in range(4):
                        with k.at(x, y, 0, q * PI / 2):
                            k.bar((-u, -u, a), (v, -v, b), .16, .16, TRIM)
                            less(k, 0, 1)
            k.pipe([(x, y, z), (x, y, 75.5)], .45, 5, HULL)
            k.lathe([(0, 75), (1.2, 76.2), (.8, 77.6), (0, 79.6)], 6, TRIM, (x, y))
            lit(k, AMBER)
        # The racks that tie it all.
        rack(k, (-48.8, -25.5), (48.8, -25.5), z, 7, 6.4, k.by(7, 3, 1), r)
        rack(k, (13.5, -25), (13.5, 34), z, 9.6, 5.0, k.by(5, 2, 1), r)
        if k.far:
            return
        rack(k, (-25, -25), (-25, 48), z, 5, 4.0, k.by(4, 2, 1), r)
        for i in range(k.by(5, 3, 0)):
            # Bullets on their saddles.
            y = -20.5 + (3.4 if k.near else 6) * i
            with along(k):
                k.lathe([(0, -21), (1.1, -20.4), (1.4, -19), (1.4, -7), (1.1, -5.6), (0, -5)], k.by(10, 6, 4), HULL, (y, z + 2.4))
            if k.near:
                for x in (-18, -8.5):
                    k.box(x - .4, x + .4, y - 1.1, y + 1.1, z, z + 1.6, CAST)
                    less(k, 0)
        if not k.near:
            return
        # Basins, pumps, elbows.
        for q in ((11.6 + 5, 48.4, 11.5, 48.0), (24, 48.4, -17.5, 7), (-48.6, 7.5, -48.8, -30)):
            kerb(k, rect(*q), z, 1.8, .45, CAST)
        for i in range(16):
            x, y = r.choice(((r.uniform(-20, 10), r.uniform(20, 26)), (r.uniform(16, 22), r.uniform(-20, 8)), (r.uniform(-46, -28), r.uniform(-4, 0))))
            stand(k, x - 1.0, x + 1.0, y - .6, y + .6, z, z + 1.3, r.choice((HULL, MACHINE)), TRIM)
            k.pipe([(x, y, z + 1.2), (x, y, z + r.uniform(2.4, 5)), (x + r.uniform(-7, 7), y, z + 3)], .22, 4, TRIM)
            less(k, -1, -2)
        for (x, y, R, h), t in zip(T, ((13.5, 29), (36, -23), (-37, -25), (-16.5, -25), (-.5, -25), (13.5, 30), (-26, -14))):
            # From every tank a pipe to the nearest rack.
            u = Vector(t) - Vector((x, y))
            if u.length > R:
                e = Vector((x, y)) + u.normalized() * R * .95
                k.pipe([(*e, z + 2), (*(Vector((x, y)) + u.normalized() * (R + 1.6)), z + 2), (*t, z + 8)], .4, 5, TRIM)
                less(k, -1, -2)
        for x, y, a in ((-24, -47, 2.4), (10, -20, .4), (47.5, 9.5, -1.4), (-47.5, 22.5, 1.0), (3, 47.5, 0)):
            lamps(k, x, y, z, 17, a, 2, WHITE)


# ---- The old town, the market ----

def shack(k, x, y, w, d, z0, z1, turn, r, wall, cap, how, trim=1.0):
    """A small old house: walls, a roof of whatever there was, what a family adds to it. how: gable, lean, flat."""
    lo, hi = (z0, z1)
    with k.at(x, y, 0, turn):
        k.box(-w / 2, w / 2, -d / 2, d / 2, lo, hi, wall, cap if how == "flat" else TRIM)
        less(k, 0)
        if how == "gable":
            gable(k, w, d, hi - .1, min(w, d) * r.uniform(.24, .40), cap, .35, wall)
        elif how == "lean":
            slope(k, w, d, hi - .05, d * r.uniform(.14, .26), cap)
            if k.near:
                k.box(-w / 2 + .1, w / 2 - .1, 0, d / 2 - .1, hi - .1, hi + d * .06, wall)
                less(k, 0, 1)
        if not k.near:
            return
        if how == "flat":
            kerb(k, rect(-w / 2, w / 2, -d / 2, d / 2), hi, r.uniform(.5, 1.1), .3, wall if wall != PIERS else CAST)
            e = r.random()
            if e < .34:
                # A room more, under tin.
                a = r.choice((-1, 1)) * w * .18
                k.box(a - w * .26, a + w * .26, -d * .1, d * .42, hi - .05, hi + 2.5, r.choice((STONE, PLATES, MACHINE)), TRIM)
                less(k, 0)
                with k.at(a, d * .16, 0):
                    slope(k, w * .52, d * .52, hi + 2.45, .5, r.choice((TRIM, HULL, ROOF)), .12, .3)
            elif e < .62:
                # Washing.
                u = w * .38
                for t in (-u, u):
                    k.box(t - .05, t + .05, -.05, .05, hi, hi + 2.1, TRIM)
                    less(k, 0, 1)
                t = -u + .2
                while t < u - .8:
                    g = r.uniform(.5, 1.3)
                    c, m = hi + 2.0 - r.uniform(.8, 1.4), r.choice((HULL, HULL, TRIM, ROOF))
                    cloth(k, [(t, .03, c), (t + g, .03, c), (t + g, .03, hi + 2.05), (t, .03, hi + 2.05)], m)
                    t += g + r.uniform(.1, .5)
            elif e < .84:
                # A roof of vine or sheet on four posts.
                q = (-w * .34, w * .30, -d * .34, d * .30)
                for a, b in rect(*q):
                    k.box(a - .07, a + .07, b - .07, b + .07, hi, hi + 2.3, TRIM)
                    less(k, 0, 1)
                k.box(q[0] - .3, q[1] + .3, q[2] - .3, q[3] + .3, hi + 2.3, hi + 2.5, TRIM)
                if r.random() < .6:
                    leafy(k)
            else:
                bed(k, (-w * .36, w * .36, d * .18, d * .36), hi, r, .4, 1, (2.2, 3.2), .5)
        if r.random() < .42 * trim:
            # A butt of water on its stand.
            a, b, R = r.choice((-1, 1)) * w * .30, r.uniform(-.25, .1) * d, r.uniform(.6, .95)
            g = hi + (.9 if how == "flat" else min(w, d) * .22)
            k.box(a - R * .7, a + R * .7, b - R * .7, b + R * .7, hi - .1, g, TRIM)
            less(k, 0)
            k.lathe([(R, g - .02), (R, g + 1.5), (0, g + 1.9)], 7, r.choice((MACHINE, HULL, TRIM)), (a, b))
            less(k, -1)
        if r.random() < .30 * trim:
            # A flue.
            a = r.uniform(-.3, .3) * w
            k.box(a - .3, a + .3, d * .22, d * .22 + .6, hi - .2, hi + r.uniform(1.6, 3.0), CAST, MACHINE)
            less(k, 0)
        # Its front: a door alight or a stall, an awning, a room hung out over the lane.
        for side in range(4):
            e, l, o = r.random(), (w, d)[side % 2], (d, w)[side % 2] / 2
            with k.at(0, 0, 0, side * PI / 2), k.wall((-l / 2, -o), (l / 2, -o)):
                f = lo + (hi - lo) * .5 if hi - lo > 6 else lo + 1.2
                if e < .30 and hi - lo > 5:
                    g = r.uniform(.45, .8) * l
                    u = r.uniform(.1, l - g - .1)
                    k.box(u, u + g, hi - 3.3, hi - .5, -SUNK, r.uniform(.7, 1.4), r.choice((BANDS, PIERS, PLATES)), r.choice((TRIM, HULL)))
                    less(k, 0)
                elif e < .62:
                    u, c = r.uniform(.1, .3) * l, hi - r.uniform(2.6, 3.0)
                    g, m = l * r.uniform(.5, .8), r.choice((HULL, TRIM, HULL, ROOF))
                    cloth(k, [(u, c, 1.7), (u + g, c, 1.7), (u + g, c + .7, 0), (u, c + .7, 0)], m)
                elif e < .74:
                    sheet(k, (l * .3, hi - 2.7, .08), (l * .4, 0, 0), (0, 1.9, 0), STALL, r.randrange(8), (l * .4, 1.9))
                elif e < .84:
                    u = r.uniform(.2, .7) * l
                    k.box(u, u + .9, hi - 2.4, hi - 1.7, -SUNK, .5, HULL)
                    less(k, 0)


def hamlet(s, top, c, reach, n, least, avoid):
    """Where the houses of an old town stand: (x, y, w, d, turn, how high the ground), the same near and far. avoid:
    lanes nobody built on, (path, half its width)."""
    r, out = random.Random(s), []

    def free(x, y, R):
        for path, w in avoid:
            for a, b in zip(path, path[1:]):
                a, b, q = Vector(a), Vector(b), Vector((x, y))
                t = max(0, min(1, (q - a).dot(b - a) / max((b - a).length_squared, 1e-6)))
                if (q - a.lerp(b, t)).length < w + R:
                    return False
        return True
    for i in range(6000):
        if len(out) >= n:
            break
        x, y = r.uniform(-46, 46), r.uniform(-46, 46)
        w, d = r.uniform(5.2, 11.0), r.uniform(5.0, 8.4)
        if i > 2500:
            w, d = r.uniform(4.6, 6.5), r.uniform(4.4, 6)
        # (Along the edge they stand in line with it.)
        rim = max(abs(x), abs(y)) > 38
        if rim:
            a = (0 if abs(y) > abs(x) else PI / 2) + r.uniform(-.07, .07)
            if abs(y) > abs(x):
                y = math.copysign(48.9 - d / 2 - r.uniform(0, .8), y)
            else:
                x = math.copysign(48.9 - d / 2 - r.uniform(0, .8), x)
        if min(abs(x), abs(y)) > 48.5 - w / 2 or not free(x, y, min(w, d) * .42):
            continue
        if any(math.dist((x, y), q[:2]) < (min(w, d) + min(q[2], q[3])) * least for q in out):
            continue
        if not rim:
            a = math.atan2(y - c[1], x - c[0]) + PI / 2 + r.uniform(-.30, .30)
        out.append((x, y, w, d, a, top(x, y)))
    return out


def vieux1(k, p, s):
    """The old town nobody dared to clear: a hill of small houses heaped up on one another over the centuries, no two
    walls square, lanes that wind and climb between them, tin and tile patched over and over; not one pane of new glass."""
    r, tall = random.Random(s * 23 + 4), 75
    k.cap = tall
    c = (5, 6)
    rl = random.Random(s * 5 + 3)
    # Terraces, one on the other.
    zs = (27, 32, 37, 42, 47)
    T = [rect(*ALL)] + [blob((c[0] * f, c[1] * f), R, 13, rl, .16) for f, R in ((.2, 43.5), (.6, 33), (1.0, 23), (1.2, 12.5))]

    def ground(x, y):
        h = zs[0]
        for o, z in zip(T[1:], zs[1:]):
            if all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0 for a, b in zip(o, o[1:] + o[:1])):
                h = z
        return h
    with k.heap("body"):
        k.loft([(T[0], -.35 * tall), (T[0], 0), (T[0], zs[0])], [UNDER, PIERS], CAST, TRIM)
        for i in range(1, 5) if not k.far else ():
            k.loft([(T[i], zs[i - 1] - 1), (T[i], zs[i])], [STONE], CAST, TRIM)
    # Lanes: one that winds up, two that cross it.
    up = [(c[0] * lerp(0, 1.2, f) + 45 * (1 - f) * math.cos(-2.3 + 5.6 * f), c[1] * lerp(0, 1.2, f) + 45 * (1 - f) * math.sin(-2.3 + 5.6 * f)) for f in steps_of(0, .92, 16)]
    lanes = [(up, 1.1), ([(-49, 14), (-30, 9), (-19, 14), (-6, 9), (5, 8)], 1.0), ([(26, -49), (21, -34), (25, -20), (14, -8), (8, 4)], 1.1), ([(49, 26), (36, 21), (27, 26), (14, 16)], .9), ([(-20, 49), (-14, 37), (-17, 27), (-8, 17)], .9)]
    H = hamlet(s * 31 + 7, ground, c, 47, 146, .46, lanes)
    if k.far:
        # Heaps of roofs, every one askew.
        with laid(k):
            for i in range(4):
                for j in range(4):
                    x, y = -35.5 + 23.7 * i + rl.uniform(-2, 2), -35.5 + 23.7 * j + rl.uniform(-2, 2)
                    e = 1 if max(i, j) == 3 or min(i, j) == 0 else 1.18
                    chest(k, x, y, rl.uniform(18, 21.5) * e, rl.uniform(16, 20) * e, 26.5, ground(x, y) + rl.choice((7, 9, 11, 13.5)) + (4 if ground(x, y) > 41 else 0), rl.uniform(-.16, .16) if e == 1 else rl.uniform(-.5, .5), rl.choice((STONE, PIERS, STONE)), rl.choice((ROOF, TRIM, HULL, CAST, ROOF)))
            post3(k, 14, 12, 47, 71, 2.6, STONE)
        return
    with laid(k):
        order = sorted(range(len(H)), key=lambda i: -H[i][2] * H[i][3])
        big = set(order[:k.by(999, 118, 0)])
        for i, (x, y, w, d, a, g) in enumerate(H):
            q = random.Random(s * 1000 + i)
            wall, cap = q.choice((STONE, STONE, PIERS, STONE, PLATES, PIERS, MACHINE)), q.choice((ROOF, ROOF, TRIM, HULL, CAST, ROOF, MACHINE))
            h, how = g + q.choice((4, 4, 6.5, 8, 8, 10.5, 12)) + q.uniform(-.6, .6), q.choice(("gable", "lean", "flat", "flat", "gable"))
            if i in big:
                h += 0 if k.near else 2.4
                shack(k, x, y, w, d, g - 5.5, h, a, q, wall, cap, how if k.near or i in order[:55] else "flat")
                if k.near and w > 7 and q.random() < .5:
                    # What was built on top when a son married.
                    with k.at(x, y, 0, a):
                        t = q.uniform(-.18, .18) * w
                        shack(k, t, 0, w * .5, d * .6, h - .3, h + 3.4, q.uniform(-.1, .1), q, q.choice((STONE, PLATES, MACHINE)), q.choice((TRIM, HULL, ROOF)), "lean", .3)
        # An old water tower, thin as a finger; a mast.
        for x, y, z0, h, R in ((14, 12, 47, 71, 2.3), (-33, -30, 27, 53, 1.8)):
            for i in range(4):
                a = i * PI / 2 + .4
                k.bar((x + R * 1.1 * math.cos(a), y + R * 1.1 * math.sin(a), z0), (x + R * .7 * math.cos(a), y + R * .7 * math.sin(a), h - 6), .4, .4, TRIM)
                less(k, 0, 1)
            k.lathe([(R * .6, h - 6.4), (R, h - 5.4), (R, h - 1.8), (R * 1.15, h - 1.7), (0, h)], k.by(12, 6, 4), [TRIM, HULL, TRIM, ROOF], (x, y))
        if not k.near:
            return
        # Stairs where a lane climbs.
        for path, w in lanes:
            for a, b in zip(path, path[1:]):
                for j in range(4):
                    u, v = Vector(a).lerp(Vector(b), j / 4), Vector(a).lerp(Vector(b), (j + 1) / 4)
                    g0, g1 = ground(*u), ground(*v)
                    if g0 != g1:
                        if g0 > g1:
                            u, v, g0, g1 = v, u, g1, g0
                        e = (v - u).normalized()
                        flight(k, (*(v - e * 6.0), g0), (*(v + e * .4), g1), 2.0, 9)
        # Lamps in the lanes, wires from roof to roof, a tree in every court that has room.
        for path, w in lanes:
            for a, b in zip(path, path[1:]):
                x, y = Vector(a).lerp(Vector(b), .5)
                z = ground(x, y)
                k.box(x + .8 - .06, x + .8 + .06, y - .06, y + .06, z, z + 3.2, TRIM)
                less(k, 0, 1)
                k.box(x + .55, x + 1.05, y - .25, y + .25, z + 3.0, z + 3.5, TRIM)
                lit(k, AMBER)
        for i in range(26):
            a, b = r.sample(range(len(H)), 2)
            if 9 < math.dist(H[a][:2], H[b][:2]) < 22:
                cable(k, (H[a][0], H[a][1], H[a][5] + 9.5), (H[b][0], H[b][1], H[b][5] + 9.5), 1.2, .07, 5)
        m = 0
        for i in range(500):
            x, y = r.uniform(-46, 46), r.uniform(-46, 46)
            if m < 15 and all(math.dist((x, y), q[:2]) > min(q[2], q[3]) * .5 + 1.4 for q in H):
                tree(k, x, y, ground(x, y), r.uniform(6, 9), r)
                m += 1


def tent(k, x, y, w, d, z, h, turn, mat, how, r):
    """A roof over a stall, on its posts. how: ridge, lean, dish (hung from its corners), parasol."""
    with k.at(x, y, 0, turn):
        if how == "ridge":
            gable(k, w, d, z, h, mat, .3)
        elif how == "lean":
            slope(k, w, d, z, h, mat, .12, .3)
        elif how == "parasol":
            k.lathe([(w * .62, z), (0, z + h * 1.2)], k.by(8, 6, 4), mat, turn=.4)
            less(k, -1)
        else:
            a, b = w / 2 + .3, d / 2 + .3
            v = [(-a, -b, z + h), (a, -b, z), (a, b, z + h), (-a, b, z), (0, 0, z + h * .25)]
            v += [(x_, y_, z_ - .05) for x_, y_, z_ in v]
            raw(k, v, [((i, (i + 1) % 4, 4), mat, 0, None) for i in range(4)] + [((5 + (i + 1) % 4, 5 + i, 9), mat, 0, None) for i in range(4)])


def vieux2(k, p, s):
    """The covered market: awnings, tin and cloth from one wall to the other over a web of lanes; out of them rises the
    old hall on its columns, beside it a small square with one tree; round it all old houses, their backs to the town."""
    r, z, tall = random.Random(s * 23 + 5), 32, 65
    k.cap = tall
    with k.heap("body"):
        k.loft([(rect(*ALL), -.35 * tall), (rect(*ALL), 0), (rect(*ALL), z)], [UNDER, PIERS], CAST, TRIM)
    hx, hy, ha, hl, hw = -13, 8, .22, 34, 17
    sq = (23, -13, 9.5)
    with laid(k):
        # The houses round it, with gaps where the lanes go out.
        x, i = 0.0, 0
        rim = random.Random(s * 11 + 1)
        for side in range(4):
            t = -48.8
            while t < 36:
                w, d, g = rim.uniform(7, 13), rim.uniform(7.5, 11.5), rim.choice((.3, .3, .3, 3.4))
                w = min(w, 48.6 - 9 - t)
                if w < 5:
                    break
                h = z + rim.choice((8, 8, 12, 12, 16)) + rim.uniform(0, 1.5)
                q = random.Random(s * 77 + i)
                i += 1
                with k.at(turn=side * PI / 2):
                    x, y, a = t + w / 2, -48.8 + d / 2 + .15, rim.uniform(-.03, .03)
                    wall, cap = q.choice((STONE, PIERS, STONE, STONE, PIERS)), q.choice((ROOF, TRIM, ROOF, HULL))
                    if k.far:
                        if i % 3 == 1:
                            chest(k, min(x + 6, 36), -43, 21, 10.5, z - .1, h + 4, 0, wall, cap)
                    else:
                        shack(k, x, y, w - .2, d, z - .1, h + (0 if k.near else 1.6), a, q, wall, cap, q.choice(("flat", "flat", "gable")) if k.near else ("flat", "gable")[i % 2])
                        if k.near:
                            with k.wall((x + w / 2 - .3, y + d / 2 + .25), (x - w / 2 + .3, y + d / 2 + .25)):
                                sheet(k, (.3, z + .1, .08), (w - 1.2, 0, 0), (0, 2.9, 0), STALL, q.randrange(8), (w - 1.2, 2.9))
                                board(k, (w * .2, z + 4.4, .3), (w * .5, 0, 0), (0, 1.0, 0), q.choice((LETTERS, SHEET)), q.choice((PINK, BLUE, GOLD, FIRE)), (5, 1), .12)
                t += w + g
        # The hall.
        with k.at(hx, hy, 0, ha):
            if k.far:
                k.barrel(-hl / 2, hl / 2, hw, z, 43, 7, STONE, ROOF, STONE, 3)
            else:
                k.barrel(-hl / 2, hl / 2, hw, z + 6, 45, 6.5, STONE, TRIM, BANDS, k.by(12, 6, 3))
                for e in (-1, 1):
                    # Its aisles, on columns.
                    with k.at(0, e * (hw / 2 + 2.6), 0, 0 if e < 0 else PI):
                        slope(k, hl + 1, 5.4, z + 6.2, 2.4, HULL, .25, .3)
                    for j in range(k.by(10, 4, 0)):
                        u = lerp(-hl / 2 + .6, hl / 2 - .6, j / k.by(9, 3, 1))
                        k.lathe([(.42, z), (.34, z + 6.4)], k.by(7, 4, 3), CAST, (u, e * (hw / 2 + 4.8)))
                        less(k, -1, -2)
                k.box(-hl / 2 + 2, hl / 2 - 2, -hw / 2 + .5, hw / 2 - .5, z - .1, z + 6.2, STONE)
                less(k, 0, 1)
                k.box(-hl * .36, hl * .36, -1.7, 1.7, 50.6, 53.2, BANDS, TRIM)
                less(k, 0)
                k.lathe([(2.6, 51), (2.4, 57), (3.0, 57.2), (0, 60.6)], k.by(8, 6, 4), [BANDS, TRIM, HULL], (-hl * .5 + 4, 0))
                if k.near:
                    with k.at(0, 0, 53.1):
                        gable(k, hl * .72, 3.4, 0, 1.0, HULL, .3)
                    for j in range(9):
                        x = lerp(-hl / 2 + .3, hl / 2 - .3, j / 8)
                        rod(k, [(x, (hw / 2 + .1) * math.cos(PI * e / 8), 45 + 6.7 * math.sin(PI * e / 8)) for e in range(9)], .16, TRIM, 3)
                    for e in (-1, 1):
                        with k.wall((-hl / 2 + 2, -hw / 2 + .45), (hl / 2 - 2, -hw / 2 + .45)) if e < 0 else k.wall((hl / 2 - 2, hw / 2 - .45), (-hl / 2 + 2, hw / 2 - .45)):
                            for j in range(7):
                                sheet(k, ((hl - 4) * j / 7 + .3, z + .1, .08), ((hl - 4) / 7 - .6, 0, 0), (0, 4.4, 0), STALL, r.randrange(8), ((hl - 4) / 7 - .6, 4.4))
        if k.far:
            can(k, 13, 30, 15, z, z + 4.6, 6, TRIM, HULL)
            can(k, -4, -23, 17, z, z + 5.4, 7, TRIM, ROOF)
            can(k, 31, 9, 9, z, z + 4.2, 5, TRIM, TRIM)
            post3(k, hx - 12.7, hy - 2.8, 48, 60, 2.6, HULL, .3)
            k.lathe([(2, z + 4), (6, z + 9), (0, z + 15)], 5, TRIM, sq[:2])
            leafy(k)
            return
        # The stalls: a roof to each, no two alike, set along lanes that bend.
        A = random.Random(s * 13 + 9)
        m = 0
        for i in range(-7, 8):
            for j in range(-7, 8):
                x = 5.7 * i + 1.5 * math.sin(j * .8 + 1) + A.uniform(-.5, .5)
                y = 5.5 * j + 1.7 * math.sin(i * .6) + A.uniform(-.5, .5)
                w, d, a, h, how, mat = A.uniform(3.8, 5.6), A.uniform(3.4, 5.2), A.uniform(-.25, .25) + .3 * math.sin(i * .5), A.uniform(2.8, 4.6), A.choice(("ridge", "lean", "dish", "ridge", "parasol", "lean")), A.choice((HULL, TRIM, HULL, ROOF, CAST, MACHINE, HULL))
                u = turned([(x - hx, y - hy)], -ha)[0]
                if max(abs(x), abs(y)) > 36.5 or abs(u[0]) < hl / 2 + 1.5 and abs(u[1]) < hw / 2 + 7 or math.dist((x, y), sq[:2]) < sq[2] + 1:
                    continue
                m += 1
                if not k.near:
                    if m % 3:
                        tent(k, x, y, w * 1.15, d * 1.15, z + h, 1.3, a, mat, "lean" if m % 2 else "ridge", A)
                    continue
                q = random.Random(s * 500 + m)
                tent(k, x, y, w, d, z + h, q.uniform(.7, 1.5), a, mat, how, q)
                with k.at(x, y, 0, a):
                    if how == "parasol":
                        rod(k, [(0, 0, z), (0, 0, z + h + 1)], .06, TRIM, 3)
                    else:
                        for u, v in rect(-w / 2, w / 2, -d / 2, d / 2):
                            k.box(u - .06, u + .06, v - .06, v + .06, z, z + h + (.6 if how != "ridge" else .05), TRIM)
                            less(k, 0, 1)
                    # The counter, heaped; its lamp.
                    e = q.choice((-1, 1)) * d * .22
                    k.box(-w * .42, w * .42, e - .55, e + .55, z, z + .95, q.choice((HULL, CAST, TRIM)))
                    less(k, 0)
                    for b in range(q.choice((1, 2, 2, 3))):
                        u = lerp(-w * .36, w * .30, b / 3)
                        k.box(u, u + w * .18, e - .4, e + .35, z + .9, z + q.uniform(1.1, 1.6), q.choice((HULL, STONE, MACHINE, TRIM)))
                        less(k, 0)
                    k.box(-.3, .3, -.12, .12, z + h - .45, z + h - .2, TRIM)
                    lit(k, q.choice((HOUSE, AMBER, WHITE, ROSE)))
                    if q.random() < .35:
                        with k.wall((-w / 2, -d / 2 - .3), (w / 2, -d / 2 - .3)):
                            board(k, (w * .15, z + h - .3, .05), (w * .7, 0, 0), (0, .8, 0), q.choice((LETTERS, SHEET)), q.choice((PINK, BLUE, GOLD, FIRE)), (4, 1), .1)
        # The square: its tree, a well, benches.
        x, y, R = sq
        k.lathe([(2.6, z), (2.6, z + .7), (2.2, z + .7), (2.2, z + .3)], k.by(12, 6, 4), CAST, (x, y), top=CAST)
        for a in (0, 2.1, 4.2):
            tree(k, x + .6 * math.cos(a), y + .6 * math.sin(a), z, 14 - a, r)
        water(k, ring(x + 5.2, y - 3.4, 1.9, k.by(12, 6, 4)), z + .62)
        k.hoop([(1.9, z), (2.4, z), (2.4, z + .75), (1.9, z + .75)], k.by(12, 6, 4), CAST, (x + 5.2, y - 3.4))
        if k.near:
            hoop(k, (x, y), R - 1.2, R - .6, z + .08, 24, TRIM)
            for i in range(7):
                a = TAU * i / 7 + .3
                stand(k, x + 6.6 * math.cos(a) - .8, x + 6.6 * math.cos(a) + .8, y + 6.6 * math.sin(a) - .3, y + 6.6 * math.sin(a) + .3, z, z + .45, HULL)
            # Strings of lamps from house to house.
            for i in range(15):
                a = r.uniform(0, PI)
                c = (r.uniform(-20, 20), r.uniform(-20, 20))
                g = [(c[0] + e * 15 * math.cos(a), c[1] + e * 15 * math.sin(a), z + r.uniform(8, 10)) for e in (-1, 1)]
                for x1, y1, z1 in cable(k, *g, 1.6, .05, 6)[1:-1]:
                    k.box(x1 - .16, x1 + .16, y1 - .16, y1 + .16, z1 - .4, z1 - .08, TRIM)
                    less(k, 0, 1)
                    lit(k, HOUSE)


# ---- The garden ----

def wood(k, c, R, n, z, r, tall, squash=1.0):
    """Trees close together, the highest in the midst."""
    for i in range(k.by(n, n, 0)):
        a, f = 2.4 * i + r.uniform(-.3, .3), math.sqrt((i + .5) / n)
        h = lerp(tall[1], tall[0], f) * r.uniform(.85, 1.1)
        tree(k, c[0] + R * f * math.cos(a), c[1] + R * squash * f * math.sin(a), z(c[0] + R * f * math.cos(a), c[1] + R * squash * f * math.sin(a)) if callable(z) else z, h * k.by(1, 1.12, 1), r)
    if k.far:
        x, y = c
        g = z(x, y) if callable(z) else z
        k.lathe([(R * .9, g + .2), (R * 1.05, g + tall[1] * .5), (0, g + tall[1] * .95)], 6, TRIM, c)
        leafy(k)
        less(k, -1)


def walk(k, pts, w, z, n):
    """A path of pale stone through points."""
    p = curve([(*q, 0) for q in pts], n)
    v = []
    for i, q in enumerate(p):
        d = Vector(p[min(i + 1, n)]) - Vector(p[max(i - 1, 0)])
        d = Vector((d.y, -d.x)).normalized() * w / 2
        # (It ends where the garden does.)
        v += [tuple(max(-48.2, min(48.2, u)) for u in (q[0] + e * d.x, q[1] + e * d.y)) + (z,) for e in (1, -1)]
    raw(k, v, [((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), CAST, 0, None) for i in range(n)])


def greened(k):
    """All that grows here is SHELL, which the program draws as grass and leaves in this kind (and nothing else is)."""
    for x in k.laid:
        x.f = [(c, SHELL, 1, [(u - 1000 * (TUBE * 17 + LEAVES), v) for u, v in uv]) if m == ENGINE and uv and round(uv[0][0] / 1000) == TUBE * 17 + LEAVES else (c, m, g, uv) for c, m, g, uv in x.f]


def hanging(k, z, r):
    """What hangs over the edge of a garden, hedges along it, balconies full of green lower down."""
    for q in range(4):
        with k.at(turn=q * PI / 2):
            for i in range(k.by(13, 5, 0)):
                m = k.by(13, 5, 1)
                u = lerp(-46, 46, (i + r.uniform(.2, .8)) / m)
                l = r.uniform(2.5, 6) * k.by(1, 2, 1)
                u = max(-48 + l / 2, min(48 - l / 2, u))
                if k.near or i % 2:
                    k.box(u - l / 2, u + l / 2, -50.6 + .05 * (i % 4), -48.2, z - r.uniform(4, 26), z + r.uniform(1.2, 2.0), TRIM)
                    leafy(k)
                if k.near and i % 2:
                    zz = z - 4 * r.randrange(4, 12)
                    k.box(u - 5, u + 5, -51.4, -49.3, zz, zz + .5, CAST)
                    k.box(u - 4.6, u + 4.6, -51.2, -49.3, zz + .4, zz + r.uniform(1.4, 2.6), TRIM)
                    leafy(k)


def parc(k, p, s):
    """The great garden: grass from edge to edge, a lake no compass drew with an isle in it, woods, a hill to roll down,
    paths of pale stone; a house of glass by the water, a bridge, hardly anything else."""
    gardens(k, s)
    greened(k)


def gardens(k, s):
    """What there is in it."""
    r, z, tall = random.Random(s * 23 + 6), 64, 95
    k.cap = tall
    o = soft(0, 0, 2 * E, 2 * E, 3, k.by(2, 1, 1))
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, BANDS], CAST, TRIM)
    L = random.Random(s * 3 + 11)
    lake, isle = blob((13, -10), 22.5, k.by(26, 14, 8), L, .22, .74, .5), (21, -7)
    if k.far:
        with laid(k):
            lawn(k, rect(-47.4, 47.4, -47.4, 47.4), z + .3)
            for i, (a, b) in enumerate((((-47, -10), (-4, -6)), ((-13, -6), (-9, 47)), ((40, 8), (47, 9)), ((14, 8), (12, 47)))):
                stripe(k, a, b, 3.4, z + .5 + .05 * i, CAST)
            water(k, lake, z + .8)
            for c, R, h, q in (((-31, 14), 14, 5.2, .9), ((31, 32), 11, 3, .8)):
                k.loft([(oval_(c, R, R * q, 6), z + .2), ([c], z + h)], TRIM)
                leafy(k)
                less(k, -1)
            for c, R, h in (((-34, -37), 10, 14), ((-24, -25), 8, 12), ((-39, 34), 9, 13), ((22, 38), 7, 11), ((39, -39), 8, 12), ((41, 15), 6.5, 13), ((21, -7), 4.5, 11)):
                k.loft([(ring(*c, R * .8, 5), z + .4), (ring(*c, R, 5), z + h * .5), ([c], z + h)], TRIM)
                leafy(k)
                less(k, -1)
            with k.at(-5, -23, 0, .5 + PI / 2):
                k.barrel(-8.5, 8.5, 9, z, z + 7, 4.6, WATER, WATER, WATER, 3)
                k.box(-6, 6, -11, 11, z, z + 6, WATER, WATER)
                less(k, 0)
        return
    PATHS = [([(-49, -8), (-34, -12), (-22, -4), (-10, 4), (2, 13), (16, 15), (30, 12), (49, 17)], 2.6), ([(-14, 49), (-17, 34), (-12, 20), (-10, 4), (-13, -8), (-18, -20), (-12, -36), (-15, -49)], 2.4), ([(-12, -36), (2, -36), (18, -34), (32, -29), (40, -16), (40, -2), (30, 12)], 2.0), ([(16, 15), (17, 28), (10, 38), (14, 49)], 2.2), ([(49, -27), (40, -26), (32, -29)], 2.0), ([(-49, 31), (-36, 29), (-24, 27), (-17, 34)], 1.8)]
    with laid(k):
        # Grass from edge to edge, the paths laid over it.
        lawn(k, rect(-47.9, 47.9, -47.9, 47.9), z + .30)
        for i, (pts, w) in enumerate(PATHS):
            walk(k, pts, w, z + .42 + .03 * i, k.by(16, 7, 3))
        water(k, lake, z + .62)
        if not k.far:
            v = [(*q, z + .4) for q in grown_(lake, .45)] + [(*q, z + .72) for q in grown_(lake, .3)] + [(*q, z + .72) for q in lake]
            n = len(lake)
            raw(k, v, [((j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i), CAST, 0, None) for j in range(2) for i in range(n)])
        mound(k, isle, 5.6, 1.7, z + .6, k.by(12, 8, 5), .8, .3)
        mound(k, (-31, 14), 14, 5.2, z + .3, k.by(18, 10, 7), .9, .4)
        mound(k, (31, 32), 11, 3.0, z + .3, k.by(16, 8, 6), .8, -.4)
        # The woods.
        for c, R, n, t, q in (((-32, -31), 14, 22, (8, 14), .95), ((-39, 40), 8, 9, (8, 13), .8), ((30, 39), 11, 12, (7, 12), .6), ((40, -40), 7.5, 9, (8, 13), .8), ((43, 5), 4.5, 6, (8, 12), 2.0), ((-2, 40), 6, 7, (7, 11), .9), ((4, -43), 12, 7, (6, 9), .3), ((-43, 5), 4.5, 6, (7, 11), 2.0), ((4, 25), 6, 5, (6, 9), .7)):
            wood(k, c, R, n, z + .4, r, t, q)
        wood(k, isle, 3.0, 3, z + 1.6, r, (8, 11))
        wood(k, (-31, 15), 5, 4, z + 3.6, r, (7, 10))
        # The house of glass: three vaults, the middle one the highest.
        gx, gy = -5, -23
        for i, (x, w, l, h) in enumerate(((-7.6, 7, 12, 7.5), (0, 8.4, 17, 11.5), (7.6, 7, 12, 7.5))):
            with k.at(gx, gy, 0, .5), k.at(x, 0, 0, PI / 2):
                k.barrel(-l / 2, l / 2, w, z + .2, z + h - w * .45, w * .45, WATER, WATER, WATER, k.by(10, 6, 3))
                if k.near:
                    for j in range(7):
                        u = lerp(-l / 2 + .1, l / 2 - .1, j / 6)
                        rod(k, [(u, w / 2 + .08, z + .3)] + [(u, (w / 2 + .08) * math.cos(PI * e / 6), z + h - w * .45 + (w * .45 + .1) * math.sin(PI * e / 6)) for e in range(7)] + [(u, -w / 2 - .08, z + .3)], .11, TRIM, 3)
                    for u in (-l / 2, l / 2):
                        line(k, [(u, (w / 2 + .1) * math.cos(PI * e / 6), z + h - w * .45 + (w * .45 + .15) * math.sin(PI * e / 6)) for e in range(7)], .09, HOUSE)
        hem(k, grown(o, .35), z - .5, k.by(.14, .22, .3), GREEN)
        # The bridge, one arch.
        a, b = Vector((30.5, 9.5)), Vector((23, -6))
        m = k.by(10, 5, 1)
        pts = [(*a.lerp(b, i / m), z + .7 + 2.6 * math.sin(PI * i / m)) for i in range(m + 1)]
        k.beam(pts, 2.6, .35, CAST)
        e = Vector(((b - a).y, -(b - a).x)).normalized() * 1.25
        for w in (-1, 1):
            rod(k, [(x + w * e.x, y + w * e.y, q + 1.15) for x, y, q in pts], .08, TRIM, 3)
            line(k, [(x + w * e.x * 1.04, y + w * e.y * 1.04, q - .1) for x, y, q in pts], k.by(.07, .14, .2), WHITE)
            for x, y, q in pts if k.near else ():
                k.box(x + w * e.x - .05, x + w * e.x + .05, y + w * e.y - .05, y + w * e.y + .05, q, q + 1.15, TRIM)
                less(k, 0, 1)
        hanging(k, z, r)
        # A terrace over the water, steps down to it; beds of flowers; hedges.
        k.box(-13, -5.5, -11, -1.5, z - .05, z + .9, CAST, CAST)
        less(k, 0)
        if not k.near:
            return
        kerb(k, o, z, 1.2, .25, WATER)
        for i in range(4):
            x, y = -11.5 + 1.7 * i, -9.5 + 2.2 * (i % 3)
            k.lathe([(1.25, z + 3.0), (0, z + 3.7)], 8, HULL, (x, y))
            less(k, -1)
            rod(k, [(x, y, z + .8), (x, y, z + 3.4)], .05, TRIM, 3)
            stand(k, x - .4, x + .4, y - .4, y + .4, z + .9, z + 1.6, TRIM)
        for i, (x, y, a, l) in enumerate(((-13, 23, .3, 9), (-15, -9, 1.3, 8), (13, 18, -.2, 10), (24, 14.5, .5, 7), (-46, -5, 1.55, 12), (45.8, -20, 1.57, 14), (12, 46.3, 0, 22), (-22, 46.4, 0, 16), (-46.4, 40, 1.57, 9), (-10, -47, 0, 18), (18, -47, 0, 14))):
            with k.at(x, y, 0, a):
                k.box(-l / 2, l / 2, -.7, .7, z + .1, z + r.uniform(1.0, 1.9), TRIM)
                less(k, 0)
                leafy(k)
        for i in range(24):
            # Lamps and benches along the paths.
            a = TAU * i / 24
            x, y = 13 + 28.5 * math.cos(a + .5) * 1.0, -10 + 21.5 * math.sin(a + .5)
            if abs(x) < 47 and abs(y) < 47:
                if i % 2:
                    k.box(x - .06, x + .06, y - .06, y + .06, z, z + 3.2, TRIM)
                    less(k, 0, 1)
                    k.lathe([(0, z + 3.1), (.32, z + 3.4), (0, z + 3.7)], 6, TRIM, (x, y))
                    lit(k, WHITE)
                else:
                    with k.at(x, y, z, a + 2.07):
                        k.box(-1.3, 1.3, -.25, .25, .1, .5, HULL)
        for i in range(22):
            # Boats; trees that stand alone.
            x, y = r.uniform(-44, 44), r.uniform(-44, 44)
            if math.dist((x, y), (13, -10)) > 27 and math.dist((x, y), (gx, gy)) > 14:
                tree(k, x, y, z + .3, r.uniform(6, 9), r)
        for x, y, a in ((6, -9, .3), (12, -16, 1.2), (10, -2, 2.2)):
            with k.at(x, y, z + .5, a):
                k.loft([(oval_((0, 0), 1.3, .5, 6), 0), (oval_((0, 0), 1.7, .7, 6), .6)], HULL)


def parc2(k, p, s):
    """The other garden: a wood in terraces that climb from one corner to the opposite one, their walls bent like the lines
    of a map; a canal as narrow as a lane falls straight down through them all; in a clearing the bones of an old hall."""
    slopes(k, s)
    greened(k)


def slopes(k, s):
    """What there is in it."""
    r, z, tall = random.Random(s * 23 + 8), 58, 95
    k.cap = tall
    o = soft(0, 0, 2 * E, 2 * E, 3, k.by(2, 1, 1))
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, BANDS], CAST, TRIM)
    # The walls of the terraces: from where to where, how high, how they bend.
    W = [((-1, -14), (-16, -1), 62.5, 3.4, 5.1), ((-1, 20), (18, -1), 67, 4.4, 6.3), ((-26, 1), (1, -28), 71.5, 4.0, 7.2), ((6, 1), (1, 3), 76, 2.6, 4.4)]
    n = k.by(18, 9, 2)

    def edge(i, inside=0.0, n=n):
        a, b, _, bend, turns = W[i]
        g = 48.7 - .35 * i
        a, b = (Vector([g * q if abs(q) == 1 else q for q in e]) for e in (a, b))
        d = (b - a).normalized()
        u, out = Vector((-d.y, d.x)), []
        for j in range(n + 1):
            f = j / n
            e = bend * math.sin(turns * f + i) * math.sin(PI * f) ** .5 if 0 < f < 1 else 0
            q = a.lerp(b, f) + u * (e + inside)
            out.append((max(-g, min(g, q.x)), max(-g, min(g, q.y))))
        return out

    def step(i):
        g = 48.7 - .35 * i
        return edge(i) + ([(g, -g), (g, g), (-g, g)] if i < 2 else [(g, g)])
    S = [step(i) for i in range(4)]

    def inside(o, x, y):
        hit = False
        for (a, b), (c, d) in zip(o, o[1:] + o[:1]):
            if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
                hit = not hit
        return hit

    def ground(x, y):
        return max([z] + [w[2] for w, q in zip(W, S) if inside(q, x, y)])
    hall, bare = (24, -20), (-23, 23)
    if not k.far:
        with k.heap("body"):
            for i, q in enumerate(S):
                k.loft([(q, z - 1), (q, W[i][2])], [CAST], CAST, TRIM)
    # Where a tree stands: nowhere on the paths, the water, the clearings.
    ways = [edge(i, 4.6, 12) for i in range(4)]
    T, luck = [], random.Random(s * 41 + 5)
    for i in range(5000):
        x, y = luck.uniform(-47, 47), luck.uniform(-47, 47)
        if abs(x - y) < 6.4 or math.dist((x, y), hall) < 14.5 or math.dist((x, y), bare) < 9.5 or len(T) > 142:
            continue
        if any(math.dist((x, y), q[:2]) < 3.7 for q in T) or any(math.dist((x, y), Vector(a).lerp(Vector(b), f)) < 2.5 for w in ways for a, b in zip(w, w[1:]) for f in (0, .33, .67)):
            continue
        T.append((x, y, luck.uniform(8.5, 14)))
    with laid(k):
        lawn(k, rect(-48.2, 48.2, -48.2, 48.2), z + .25)
        for i, q in enumerate(S):
            if k.far:
                k.loft([(q, z), (q, W[i][2])], CAST)
                less(k, -1, -2)
            lawn(k, q if k.far else grown_(q, -.7), W[i][2] + .22)
        if k.far:
            for x, y, R, h in ((-34, 2, 13.5, 12), (-6, -35, 13, 12), (-39, 39, 10, 13), (4, 25, 13, 13), (23, 5, 11, 13), (32, 34, 13, 12), (41, -41, 9, 11)):
                g = ground(x, y)
                k.loft([(ring(x, y, R, 4, x), g), (ring(x, y, R * .94, 4, x), g + h * .8), ([(x, y)], g + h + 1.5)], TRIM)
                leafy(k)
                less(k, -1)
            for a, b, g in ((-48, -34, 58), (-29, -3, 62.5), (3, 19, 67)):
                water(k, [(a + 1.8, a - 1.8), (b + 1.8, b - 1.8), (b - 1.8, b + 1.8), (a - 1.8, a + 1.8)], g + .6)
            return chest(k, *hall, 22, 12, 66, 78, .35, STONE, CAST)
        for x, y, h in T:
            # (One in four with a crown of many lumps; the others of one, they stand so close.)
            k.plain = not (k.near and h > 12.8)
            tree(k, x, y, ground(x, y), h, luck)
        # The canal: a reach on each terrace, a fall at each wall.
        u, v = Vector((1, 1)).normalized(), Vector((1, -1)).normalized()
        reach, at0, g0 = [], -46.5, ground(-46.5, -46.5)
        for i in range(1, 361):
            c = lerp(-46.5, 41, i / 360)
            if ground(c, c) != g0 or i == 360:
                reach.append((at0, c, g0))
                at0, g0 = c, ground(c, c)
        for i, (a, b, g) in enumerate(reach):
            P = [Vector((a, a)) + v * 1.7, Vector((b, b)) + v * 1.7, Vector((b, b)) - v * 1.7, Vector((a, a)) - v * 1.7]
            water(k, [tuple(q) for q in P], g + .55)
            for e in (-1, 1):
                k.bar((a + v.x * 2.1 * e, a + v.y * 2.1 * e, g + .4), (b + v.x * 2.1 * e, b + v.y * 2.1 * e, g + .4), .8, .9, CAST)
                line(k, [(a + v.x * 1.75 * e, a + v.y * 1.75 * e, g + .75), (b + v.x * 1.75 * e, b + v.y * 1.75 * e, g + .75)], k.by(.06, .14, .2), WHITE)
            if i:
                lo = reach[i - 1][2]
                q = Vector((a, a)) - u * .25
                board(k, (*(q - v * 1.7), lo + .5), (*(v * 3.4), 0), (0, 0, g - lo + .1), TUBE, POOL, (3.4, g - lo), .2)
                for e in (-1, 1):
                    k.box(q.x + v.x * 2.6 * e - .7, q.x + v.x * 2.6 * e + .7, q.y + v.y * 2.6 * e - .7, q.y + v.y * 2.6 * e + .7, lo, g + 1.8, CAST)
                    less(k, 0)
        # The paths that follow the walls; stairs from one to the next; bridges where they meet the water.
        for i in range(4):
            g = W[i][2]
            w = [q for q in edge(i, 4.6, 12) if inside(S[i], *q)]
            walk(k, w, 2.3, g + .34 + .02 * i, k.by(20, 8, 3))
            if k.near:
                e = edge(i, 1.2, 14)
                for a, b in zip(e, e[1:]):
                    # The wall goes on over the grass, low enough to sit on.
                    if inside(S[i], *a) and inside(S[i], *b) and abs(a[0] - a[1]) > 4 and abs(b[0] - b[1]) > 4:
                        k.bar((*a, g + .4), (*b, g + .4), .6, 1.0, CAST)
                        less(k, 0, 1)
                for f in (.2, .8):
                    a, b = Vector(edge(i, 0, 50)[int(50 * f)]), Vector(edge(i, 3.4, 50)[int(50 * f)])
                    d = (b - a).normalized()
                    lo = ground(*(a - d * 3))
                    if lo < g:
                        flight(k, (*(a - d * 6.0), lo), (*(a + d * .6), g + .05), 2.4, 10)
            c = min(w, key=lambda q: abs(q[0] - q[1]))
            c = (c[0] + c[1]) / 2
            m = k.by(8, 4, 1)
            P = [(*(Vector((c, c)) + v * lerp(-4, 4, j / m)), g + .4 + 1.3 * math.sin(PI * j / m)) for j in range(m + 1)]
            k.beam(P, 2.2, .35, CAST)
            for e in (-1, 1) if k.near else ():
                rod(k, [(x + u.x * e, y + u.y * e, h + 1.1) for x, y, h in P], .08, TRIM, 3)
                for x, y, h in P[::2]:
                    k.box(x + u.x * e - .06, x + u.x * e + .06, y + u.y * e - .06, y + u.y * e + .06, h, h + 1.1, TRIM)
                    less(k, 0, 1)
        # The old hall: two walls with their arches, broken off as they broke; columns, some lying; a gable, half a tower.
        g = ground(*hall)
        with one(k), k.at(*hall, g, .35):
            flat(k, rect(-11.5, 11.5, -6.8, 6.8), .30, CAST)
            q = random.Random(s * 7 + 2)
            for side, tops in ((-6.4, (9.5, 8.2, 8.8, 5.0, 2.2, 1.2)), (6.4, (11, 11.4, 9.0, 9.6, 6.4, 3.0))):
                for i, h in enumerate(tops):
                    x = -11 + 4 * i
                    k.loft([(rect(x - .9, x + .9, side - .7, side + .7), 0), (rect(x - .8, x + .8, side - .6, side + .6), h), (rect(x - .5, x + .2, side - .5, side + .4), h + .9)], CAST, CAST, CAST)
                    less(k, -2)
                    if i < 5 and min(h, tops[i + 1]) > 6:
                        # An arch still up, what is left of the wall on it.
                        R, y0 = 1.2, 4.2
                        A = [(x + .8, y0)] + [(x + 2 - R * math.cos(PI * j / 6), y0 + R * math.sin(PI * j / 6)) for j in range(7)] + [(x + 3.2, y0), (x + 3.2, min(h, tops[i + 1]) - .3), (x + 2.1, min(h, tops[i + 1]) + q.uniform(-1.6, .6)), (x + .8, h - .4)]
                        with k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                            k.plate(A, -side - .45, -side + .45, CAST, CAST)
                    if k.near and q.random() < .6:
                        # Creepers up it.
                        k.box(x - 1.05, x + .4, side - .85, side + .85, .1, h * q.uniform(.4, .95), TRIM)
                        leafy(k)
            k.put([(x, y, h) for x in (-12.3, -11.3) for y, h in ((-6.2, 0), (6.2, 0), (6.2, 10.5), (2.4, 13.6), (.6, 14.6), (-1.4, 11.2), (-6.2, 9))], [(tuple(range(7)), CAST, 0, None), (tuple(range(13, 6, -1)), CAST, 0, None)] + [((j, 7 + j, 7 + (j + 1) % 7, (j + 1) % 7), CAST, 0, None) for j in range(7)])
            k.box(-12.5, -11.1, -1.3, 1.3, 3.5, 9.6, UNDER)
            k.lathe([(3.2, 0), (2.9, 9), (2.9, 14.5)], k.by(10, 7, 4), STONE, (-13.6, -8.2), top=MACHINE)
            less(k, -2)
            if k.near:
                for i in range(7):
                    k.box(-13.6 + 2.5 * math.cos(i * .8) - .7, -13.6 + 2.5 * math.cos(i * .8) + .7, -8.2 + 2.5 * math.sin(i * .8) - .6, -8.2 + 2.5 * math.sin(i * .8) + .6, 14.3, 14.6 + .55 * i, CAST)
                    less(k, 0)
                for i in range(5):
                    for e in (-2.6, 2.6):
                        h = q.choice((1.2, 2.6, 5.6, 7.4, .7))
                        k.lathe([(.75, .2), (.75, .6), (.52, .7), (.48, .6 + h)], 8, HULL, (-8 + 4 * i, e), top=CAST)
                        less(k, -2)
                for x, y, a in ((3, 0, .5), (-4, .8, 2.2), (8, -9.5, 1.0), (12.5, 2, 1.7)):
                    with k.at(x, y, .75, a), along(k):
                        k.lathe([(.5, -1.8), (.47, 1.8)], 8, HULL)
                for i in range(26):
                    x, y, h = q.uniform(-14, 14), q.uniform(-10.5, 10.5), q.uniform(.3, 1.1)
                    with k.at(x, y, 0, q.uniform(0, 3)):
                        k.box(-h, h, -h * .7, h * .7, .1, h * .9 + .2, q.choice((CAST, STONE, HULL)))
                        less(k, 0)
                tree(k, 5, .6, .2, 9, q)
                for x in (-7, 1, 9):
                    k.box(x - .3, x + .3, -.3, .3, .3, .5, TRIM)
                    lit(k, HOUSE)
        hem(k, grown(o, .35), z - .5, k.by(.14, .22, .3), HOUSE)
        hanging(k, z, r)
        # The clearing: one great tree, stones to sit on round it.
        k.plain = False
        x, y = bare
        g = ground(x, y)
        for i in range(k.by(3, 2, 0)):
            tree(k, x + 1.3 * math.cos(2.1 * i), y + 1.3 * math.sin(2.1 * i), g, 14.5 - i, r)
        if not k.near:
            return
        for i in range(11):
            a = TAU * i / 11
            with k.at(x + 7 * math.cos(a), y + 7 * math.sin(a), g, a):
                k.box(-.5, .5, -1.1, 1.1, .1, .8, CAST)
                less(k, 0)
        for i in range(4):
            # Lamps along the paths.
            for j, (a, b) in enumerate(edge(i, 6.2, 9)):
                if inside(S[i], a, b) and abs(a - b) > 4:
                    k.box(a - .06, a + .06, b - .06, b + .06, W[i][2], W[i][2] + 3.2, TRIM)
                    less(k, 0, 1)
                    k.lathe([(0, W[i][2] + 3.1), (.32, W[i][2] + 3.4), (0, W[i][2] + 3.7)], 6, TRIM, (a, b))
                    lit(k, HOUSE)


# ---- Towers of the quarters ----

def cabin(k, R, z, h, hue, n, r, lean=.10):
    """A round deck behind glass, hung about a shaft: its undercut, its panes that lean out, a lid, a walk with a rail."""
    k.lathe([(R * .62, z - 2.0), (R + .9, z - .5), (R + .9, z)], n, [MACHINE, TRIM], top=TRIM, flags=(0,))
    skin(k, [(ring(0, 0, R * (1 - lean), n), z - .05), (ring(0, 0, R, n), z + h - .7)], WATER, ROOF, wound=True)
    k.lathe([(R + .5, z + h - .75), (R + .3, z + h)], n, HULL, top=ROOF, flags=(0,))
    if k.far:
        return
    hem(k, ring(0, 0, R + 1.0, n), z - .25, k.by(.14, .24, .3), hue)
    if not k.near:
        return
    for i in range(n):
        a = TAU * i / n
        u, v = math.cos(a), math.sin(a)
        rod(k, [(u * (R * (1 - lean) + .05), v * (R * (1 - lean) + .05), z), (u * (R + .05), v * (R + .05), z + h - .7)], .12, TRIM, 3)
        k.box((R + .75) * u - .05, (R + .75) * u + .05, (R + .75) * v - .05, (R + .75) * v + .05, z, z + 1.1, TRIM)
        less(k, 0, 1)
    hoop(k, (0, 0), R + .68, R + .82, z + 1.12, n, TRIM)


def radar(k, x, y, z, w, turn):
    """A bar that sweeps the sky, on its post."""
    k.box(x - .5, x + .5, y - .5, y + .5, z - .1, z + 2.2, TRIM)
    less(k, 0)
    with k.at(x, y, z + 2.2, turn):
        k.plate([(-w / 2, 0), (w / 2, 0), (w / 2 * .8, .5), (-w / 2 * .8, .5)], 0, 1.7, HULL, HULL)
        if k.near:
            for i in range(5):
                u = lerp(-w * .4, w * .4, i / 4)
                k.box(u - .07, u + .07, -.25, .05, .1, 1.6, TRIM)


def vigie(k, p, s):
    """The eye of the port: a shaft of glass held by three white legs, round it decks behind leaning panes, the lower
    ones for the many, the highest for the few who say who may land; ears and drums on all their lids."""
    r, t = random.Random(s * 29 + 1), 260.0
    o = soft(0, 0, 84, 84, 16, k.by(4, 2, 1))
    rise(k, lambda z: grown(o, -.03 * z), (0, 50), [PLATES], ROOF, t)
    n = k.by(22, 10, 6)
    S = lambda z: lerp(10.5, 6.0, (z - 50) / 160)
    D = [(80, 24.0, 6.6, AMBER), (108, 21.0, 6.6, WHITE), (134, 18.4, 6.4, WHITE), (158, 16.0, 6.4, WHITE), (181, 13.8, 6.2, WHITE), (203, 12.0, 6.2, ICE)]
    leg = lambda f: (lerp(37, 7.2, f ** .62), 50 + 160 * f)
    with laid(k):
        drum_ = ring(0, 0, 29, n)
        skin(k, [(drum_, 49.9), (ring(0, 0, 27.5, n), 66)], BANDS, ROOF, wound=True)
        skin(k, [(ring(0, 0, S(z), k.by(12, 8, 5)), z) for z in ((60, 212) if not k.near else (60, 100, 150, 212))], WATER, TRIM, wound=True)
        if k.far:
            for i, (z, R, h, hue) in enumerate(D[:4]):
                can(k, 0, 0, R + .8, z - 1, z + h, 5, WATER, HULL, .8)
            for j in range(3):
                a = j * TAU / 3 + .5
                for f, g in ((0, .3), (.3, 1)):
                    (p0, z0), (p1, z1) = leg(f), leg(g)
                    k.bar((p0 * math.cos(a), p0 * math.sin(a), z0), (p1 * math.cos(a), p1 * math.sin(a), z1), 3.6, 3.6, HULL)
                    less(k, 0, 1)
            can(k, 0, 0, 9.6, 200, 221, 5, WATER, HULL)
            return post3(k, 0, 0, 220, 258, 2.6, TRIM, .4)
        for z, R, h, hue in D:
            cabin(k, R, z, h, hue, n, r)
        for j in range(3):
            a = j * TAU / 3 + .5
            u, v = math.cos(a), math.sin(a)
            m = k.by(12, 6, 2)
            pts = [(leg(i / m)[0] * u, leg(i / m)[0] * v, leg(i / m)[1]) for i in range(m + 1)]
            k.beam(pts, 3.4, [lerp(4.6, 2.0, i / m) for i in range(m + 1)], HULL, (-v, u, 0))
            if not k.far:
                line(k, [(x + u * 2.5 * lerp(1, .5, i / m), y + v * 2.5 * lerp(1, .5, i / m), z) for i, (x, y, z) in enumerate(pts)], k.by(.16, .3, .4), AMBER)
        # The head: a smaller cab, what turns over it.
        cabin(k, 8.6, 214, 5.4, ICE, k.by(16, 9, 5), r, .16)
        k.lathe([(4.2, 219), (3.6, 226), (3.6, 226.6)], k.by(12, 6, 4), [MACHINE, TRIM], top=ROOF)
        bulb(k, 0, 0, 230.2, 3.9, k.by(16, 9, 5), k.by(8, 5, 3))
        aerial(k, 0, 0, 234, 24, r, 4) if k.near else post3(k, 0, 0, 205, 258, 4.6, TRIM, .12)
        for (x, y, R) in ((27, -27, 7.4), (-28, -26, 5.6)):
            k.lathe([(R * .7, 49.9), (R * .7, 50.8)] + [(R * math.cos(e), 50 + R * .75 + R * math.sin(e)) for e in steps_of(-.70, PI / 2 - .01, k.by(8, 5, 3))], k.by(18, 10, 5), HULL, (x, y))
            hem(k, ring(x, y, R * .78, k.by(18, 10, 5)), 50.5, k.by(.12, .2, .3), WHITE)
        landing(k, 26, 27, 55, 11.5, 20, r, 50, AMBER, .1, 0, 2.2) if k.near else can(k, 26, 27, 11.5, 50, 55, 8, TRIM, ROOF, .8)
        hem(k, grown(o, -1.2), 49.5, k.by(.18, .28, .4), AMBER)
        for i, (z, R, h, _) in enumerate(D):
            zz = z + h
            nd = D[i + 1][1] if i < 5 else 9
            for j in range(k.by(6, 0, 0)):
                # What stands on the lid of each.
                a = 2.4 * j + i
                x, y = (S(zz) + R) * .5 * math.cos(a), (S(zz) + R) * .5 * math.sin(a)
                if j % 3 == 0:
                    dish(k, x, y, zz, 1.7, a + PI / 2, .7)
                elif j % 3 == 1:
                    cooler(k, x, y, zz, .75)
                else:
                    aerial(k, x, y, zz, r.uniform(5, 8), r, 1)
        if not k.near:
            return
        radar(k, 0, 8.0, 219.4, 7, .3)
        kerb(k, grown(o, -1.5), 50, 1.2, .3, WATER)
        kerb(k, ring(0, 0, 27.5, n), 66, 1.2, .3, TRIM)
        roof(k, (-18, 18, -26, -12), 66, r, ("plant", "dishes", "tanks", "hut"), 11, False)
        roof(k, (-18, 18, 12, 26), 66, r, ("garden", "plant", "panels"), 11, False)
        radar(k, -24, 4, 66, 8, 1.1)
        roof(k, (-39, -14, 22, 39), 50, r, ("plant", "hut", "tanks", "dishes"), 11, False)
        for a in (0.0, 2.1, 4.2):
            # Lifts in their tubes, up to the third deck.
            x, y = (S(100) + 1.2) * math.cos(a - .5), (S(100) + 1.2) * math.sin(a - .5)
            rod(k, [(x * 1.12, y * 1.12, 66), (x * .8, y * .8, 200)], .9, TRIM, 6)
            tube(k, (x * 1.28, y * 1.28, 68), (x * .95, y * .95, 198), .16, ICE)
        for i in range(4):
            a, b = sides((-41, 41, -41, 41))[i]
            hall(k, tuple(Vector(a).lerp(Vector(b), .22)), tuple(Vector(a).lerp(Vector(b), .78)), 40, 7.5, i, .3)
            with k.wall(a, b):
                for j in range(7):
                    u = lerp(17, 65, j / 6)
                    k.box(u - .6, u + .6, 2, 39, -1.6, 1.0 - .02, CAST)
                    less(k, 0)


def flue(k, x, y, z, R0, R1, h, r, i, hue=RED):
    """A stack: its shaft, painted bands under its lip, walkways, a ladder in its cage, red lights."""
    n = k.by(15, 8, 5)
    at = lambda q: lerp(R0, R1, ((q - z) / (h - z)) ** .8)
    if k.far:
        k.loft([(ring(x, y, R0, n), z), (ring(x, y, R1, n), h)], HULL, MACHINE)
        return less(k, -2)
    zs = [z, lerp(z, h, .3), lerp(z, h, .65), h - 46, h - 34, h - 22, h - 10, h]
    k.lathe([(at(q), q) for q in zs] + [(R1 * .78, h), (R1 * .74, h - 5), (0, h - 5.1)], n, [HULL, HULL, HULL, MACHINE, HULL, MACHINE, TRIM, TRIM, MACHINE, MACHINE], (x, y))
    less(k, -1)
    hem(k, ring(x, y, R1 + .25, n), h - .5, k.by(.2, .32, .5), hue)
    m = int((h - z) / k.by(42, 126, 999))
    for j in range(1, m + 1):
        q = z + (h - z) * j / (m + .6)
        k.lathe([(at(q) - .1, q - .3), (at(q) + 1.5, q - .3), (at(q) + 1.5, q + .1), (at(q) - .1, q + .1)], n, TRIM, (x, y))
        less(k, -1, -2)
        if k.near:
            hoop(k, (x, y), at(q) + 1.35, at(q) + 1.5, q + 1.2, n, TRIM)
            for e in range(3 if j % 2 else 0):
                a = e * TAU / 3 + j
                blinker(k, x + (at(q) + 1.4) * math.cos(a), y + (at(q) + 1.4) * math.sin(a), q + 1.3, .3)
    if k.near:
        for a, w in ((i * 1.3, .5), (i * 1.3 + 2.4, .32), (i * 1.3 + 2.9, .32)):
            # The ladder, two pipes.
            rod(k, [(x + (at(q) + w + .1) * math.cos(a), y + (at(q) + w + .1) * math.sin(a), q) for q in (z, lerp(z, h, .3), lerp(z, h, .65), h - 6)], w, TRIM, 4)
        a = i * 1.3 + 4.4
        line(k, [(x + (at(q) + .2) * math.cos(a), y + (at(q) + .2) * math.sin(a), q) for q in (z + 20, lerp(z, h, .3), lerp(z, h, .65), h - 50)], .22, AMBER)


def cheminees(k, p, s):
    """Five stacks in one bundle, none as high as its neighbour, tied together by frames of steel; ducts as wide as a
    street climb out of the works at their feet and go into them."""
    r, t = random.Random(s * 29 + 2), 420.0
    o = soft(0, 0, 102, 102, 7, k.by(2, 1, 1))
    rise(k, lambda z: o, (0, 54), [STONE], ROOF, t)
    F = [(0, 0, 12.5, 6.6, 417), (-23, -11, 10.5, 5.8, 352), (20.5, -16, 10.0, 5.4, 296), (20, 18, 9.4, 5.2, 238), (-15, 22.5, 9.0, 5.0, 182)]
    with laid(k):
        for i, (x, y, a, b, h) in enumerate(F):
            flue(k, x, y, 53, a, b, h, r, i)
        # The works at their feet: halls round the bundle.
        H = [((-48, 48, -48, -29), 82, PLATES), ((30, 48, -28, 30), 74, BANDS), ((-48, 20, 32, 48), 90, PLATES), ((-48, -33, -28, 31), 70, MACHINE)]
        for i, (q, h, m) in enumerate(H):
            stand(k, *q, 54, h, m, ROOF)
            if k.far:
                continue
            hem(k, grown(rect(*q), .3), h - .8, k.by(.16, .28, .4), AMBER)
            if k.near:
                kerb(k, rect(*q), h, 1.2, .4, TRIM)
                for a, b in sides(q):
                    fins(k, a, b, 54, h - 1.5, 13, 1.4, 1.2, CAST)
                roof(k, q, h, r, ("hut", "tanks", "light", "panels", "tanks", "hut"), 13, False)
        if k.far:
            for z, x0, x1, y0, y1 in ((150, -26, 24, -22, 24), (230, -26, 23, -20, 18)):
                k.box(x0, x1, y0, y1, z - 2, z + 2, TRIM)
            return
        # The frames that tie them.
        for j, z in enumerate((104, 140, 176, 212, 248, 284, 318)):
            if not k.near and j % 2:
                continue
            L = [(x, y, lerp(a, b, ((z - 53) / (h - 53)) ** .8)) for x, y, a, b, h in F if h > z + 8]
            for x, y, R in L:
                k.lathe([(R + .1, z - 1.6), (R + 1.2, z - 1.6), (R + 1.2, z + 1.6), (R + .1, z + 1.6)], k.by(14, 8, 5), TRIM, (x, y))
                less(k, -1, -2)
            for i in range(len(L)):
                for q in range(i):
                    (x0, y0, a), (x1, y1, b) = L[i], L[q]
                    if q and abs(i - q) != 1 and (i, q) != (4, 1):
                        continue
                    d = (Vector((x1, y1)) - Vector((x0, y0))).normalized()
                    u, v = Vector((x0, y0)) + d * a, Vector((x1, y1)) - d * b
                    for e in (-1.2, 1.2):
                        k.bar((*u, z + e), (*v, z + e), .7, .5, TRIM)
                    if k.near:
                        k.bar((*u, z - 1.2), (*v, z + 1.2), .35, .35, TRIM)
                        k.box(*sorted((u.x, v.x)), *sorted((u.y, v.y)), z + 1.45, z + 1.6, TRIM) if min(abs(u.x - v.x), abs(u.y - v.y)) < 3 else None
        # The ducts.
        for i, (a, b, R) in enumerate((((-10, -29), (-19, -17), 3.6), ((14, -29), (17, -21), 3.4), ((30, 14), (23, 15), 3.2), ((-6, 32), (-13, 26), 3.0), ((-33, 4), (-9, 1), 3.4))):
            z = (82, 82, 74, 90, 70)[i]
            u = Vector(a) + (Vector(a) - Vector(b)).normalized() * 6
            k.pipe([(*u, z - 1), (*u, z + 9), (*b, z + 20), (*Vector(b).lerp(Vector(F[(1, 2, 3, 4, 0)[i]][:2]), .8), z + 24)], R, k.by(12, 7, 4), (HULL, TRIM)[i % 2])
            less(k, -1, -2)
            if k.near:
                k.lathe([(R + .9, z - .1), (R + .9, z + 2)], 12, TRIM, tuple(u), top=TRIM)
        cooling(k, 39, 39, 54, 10.5, 30)
        if not k.near:
            return
        rack(k, (-30, -27), (-30, 30), 54, 6, 4, 4, r)
        rack(k, (26.5, -27), (26.5, 26), 54, 8, 4, 4, r)
        for i, (a, b) in enumerate(sides((-51, 51, -51, 51))):
            with k.wall(a, b):
                for j in range(8):
                    u = lerp(9, 93, j / 7)
                    k.box(u - 1.1, u + 1.1, 1, 50, -SUNK, 2.0 if abs(u - 51) < 60 else 1, CAST)
                    less(k, 0)
                    if j < 7:
                        panel(k, u + 1.6, u + 10.4, 30, 47, .5, (MACHINE, BANDS)[(i + j) % 2])
                        if (i + j) % 3 == 0:
                            sheet(k, (u + 2, 6, .12), (8, 0, 0), (0, 9, 0), STALL, HALL + (i + j) % 8, (8, 9))
                line(k, [(8, 51.6, .4), (94, 51.6, .4)], .16, AMBER)


def centrale(k, p, s):
    """What the whole town hangs on: three cooling towers wide as squares, a round hall under a dome where the fire is,
    long halls of glass for the machines that turn, a yard of wires; water in canals between them."""
    r, t = random.Random(s * 29 + 3), 230.0
    o = soft(0, 0, 234, 234, 18, k.by(3, 2, 1))
    rise(k, lambda z: o, (0, 44), [PLATES], ROOF, t)
    W = [(-60, -58, 50, 183), (-66, 47, 42, 146), (14, 72, 34, 118)]
    with laid(k):
        for x, y, R, h in W:
            if k.far:
                k.lathe([(R, 44), (R * .72, 44 + h * .62), (R * .76, 44 + h)], 7, HULL, (x, y), top=MACHINE)
                less(k, -2)
                continue
            cooling(k, x, y, 44, R, h)
            n = k.by(28, 0, 0)
            at = lambda f: R * (lerp(1.0, .80, (f - .10) / .32) if f < .42 else lerp(.80, .70, (f - .42) / .28) if f < .70 else lerp(.70, .76, (f - .7) / .3))
            for i in range(n):
                # Ribs up its flank; walkways round it.
                a = TAU * (i + .5) / n
                rod(k, [(x + (at(f) * .995 + .1) * math.cos(a), y + (at(f) * .995 + .1) * math.sin(a), 44 + h * f) for f in (.11, .42, .70, .99)], .42, HULL, 3)
            for f in k.by((.24, .56, .84), (.5,), ()):
                k.lathe([(at(f) + .2, 44 + h * f - .5), (at(f) + 2.0, 44 + h * f - .5), (at(f) + 2.0, 44 + h * f + .3), (at(f) + .2, 44 + h * f + .3)], k.by(24, 12, 5), TRIM, (x, y))
                less(k, -1, -2)
                if k.near:
                    hem(k, ring(x, y, at(f) + 2.1, 24), 44 + h * f, .16, (WHITE, AMBER, WHITE)[int(f * 3)])
            if k.near:
                # The basin at its foot.
                k.hoop([(R * 1.02, 43.9), (R * 1.12, 43.9), (R * 1.12, 46), (R * 1.02, 46)], 24, CAST, (x, y))
        # The fire.
        c, n = (62, -58), k.by(32, 16, 6)
        k.lathe([(37, 44), (37, 70), (33, 71), (33, 104), (30, 118), (22, 129), (11, 135.5), (0, 138)] if not k.far else [(38, 44), (36, 104), (21, 131)], n, [STONE, CAST, BANDS, HULL, HULL, HULL, HULL] if not k.far else [STONE, HULL], c, top=HULL)
        less(k, -1 if not k.far else -2)
        if not k.far:
            for R, z, w in ((37.4, 69.4, AMBER), (33.5, 103.6, ICE), (11.4, 135.4, RED)):
                hem(k, ring(*c, R, n), z, k.by(.28, .45, .7), w)
            for i in range(k.by(16, 8, 0)):
                a = TAU * i / k.by(16, 8, 1)
                u, v = math.cos(a), math.sin(a)
                k.bar((c[0] + 36 * u, c[1] + 36 * v, 44), (c[0] + 34 * u, c[1] + 34 * v, 106), 2.2, 2.6, CAST)
                less(k, 0)
                if k.near:
                    rod(k, [(c[0] + q * u, c[1] + q * v, z) for q, z in ((33.2, 104), (30.2, 118.2), (22.2, 129.3), (11.2, 135.8))], .4, TRIM, 3)
        # The halls of the machines.
        for i, (x0, x1, y0, y1, h) in enumerate(((56, 112, 8, 40, 92), (56, 112, 46, 74, 82), (56, 112, 80, 108, 74))):
            with k.at(0, (y0 + y1) / 2, 0):
                w = y1 - y0
                if k.far and i:
                    k.box(x0, x1, -w / 2, w / 2, 43.9, h - 3, PLATES, TRIM)
                    less(k, 0)
                    continue
                k.barrel(x0, x1, w, 43.9, h - w * .3, w * .3, PLATES, (TRIM, SHELL, TRIM)[i], WATER, k.by(12, 6, 3))
                if k.far:
                    continue
                for j in range(k.by(9, 3, 0)):
                    x = lerp(x0 + .5, x1 - .5, j / k.by(8, 2, 1))
                    rod(k, [(x, w / 2 + .15, 44)] + [(x, (w / 2 + .15) * math.cos(PI * e / 8), h - w * .3 + (w * .3 + .3) * math.sin(PI * e / 8)) for e in range(9)] + [(x, -w / 2 - .15, 44)], .5, TRIM, k.by(4, 3, 3))
                if k.near:
                    for j in range(7):
                        x = lerp(x0 + 5, x1 - 5, j / 6)
                        stand(k, x - 1.6, x + 1.6, -1.6, 1.6, h - .4, h + 2.4, MACHINE, TRIM)
                    with k.wall((x0, w / 2 - 2), (x0, -w / 2 + 2)):
                        sheet(k, (1, 45, .3), (w - 6, 0, 0), (0, 14, 0), STALL, HALL + i, (w - 6, 14))
        k.lathe([(5.5, 43.9), (3.4, 206)], k.by(16, 8, 3), HULL, (4, 2), top=MACHINE)
        less(k, -2)
        k.box(-14, 14, -112, -78, 43.9, 76, WATER, ROOF)
        less(k, 0)
        if k.far:
            return
        for z in (120, 160, 204):
            k.lathe([(5.4, z - 1), (5.4, z)], k.by(16, 8, 4), TRIM, (4, 2), top=TRIM)
            hem(k, ring(4, 2, 5.5, k.by(16, 8, 4)), z + .3, k.by(.25, .4, .6), RED)
        name_on(k, (-14, -112), (14, -112), 64, 7, BLUE, r)
        # Mains from the fire to the machines, on their portals.
        for i in range(k.by(6, 3, 0)):
            x = 60 + 7 * i * (1 if k.near else 2.2)
            k.pipe([(x, -24, 58), (x, -8, 58), (x, -8, 66 + (i % 2) * 3), (x, 9, 66 + (i % 2) * 3)], 1.5, k.by(8, 5, 3), (HULL, TRIM)[i % 2])
            less(k, -1, -2)
        for i, (x0, y0, x1, y1) in enumerate(((-10, -20, 25, -40), (-24, 4, 0, 4), (8, 8, 14, 36))):
            k.pipe([(x0, y0, 52 + 3 * i), (x1, y0, 52 + 3 * i), (x1, y1, 52 + 3 * i)], 2.2, k.by(9, 5, 3), HULL)
            less(k, -1, -2)
        hem(k, grown(o, .5), 43.2, k.by(.25, .4, .6), WHITE)
        # The canals.
        for q in ((-6, 22, -72, -48), (-112, -20, 2, 6), (28, 48, 12, 104)):
            stand(k, *q, 44, 44.8, CAST, CAST)
            water(k, rect(*inset(q, 1.2)), 44.95)
        if not k.near:
            return
        kerb(k, o, 44, 1.5, .4, TRIM)
        roof(k, (-14, 14, -112, -78), 76, r, ("plant", "dishes", "garden", "hut"), 14)
        for a, b in sides((-14, 14, -112, -78)):
            fins(k, a, b, 44, 77, 4, .8, .25)
        transformers(k, (-20, 4, -44, -26), 44, r)
        transformers(k, (24, 50, -14, 6), 44, r)
        transformers(k, (-112, -88, 92, 112), 44, r)
        transformers(k, (-84, -60, 92, 112), 44, r)
        drums(k, [(-30, 104, 8, 16), (-48, 100, 6, 12), (108, -100, 6, 22), (108, -86, 5, 18), (-6, 30, 6, 20), (-104, -108, 5, 14)], 44, r)
        for i in range(8):
            cart(k, r.uniform(-20, 50), r.uniform(-110, -76) if i % 2 else 5, 44, r.uniform(0, 3), r, 8)
        for i, (a, b) in enumerate(sides((-117, 117, -117, 117))):
            with k.wall(a, b):
                for j in range(11):
                    u = lerp(20, 214, j / 10)
                    k.box(u - 1.6, u + 1.6, 1, 41, -SUNK, 1.6, CAST)
                    less(k, 0)
                    if j < 10:
                        if (i + j) % 3 == 0:
                            sheet(k, (u + 3, 24, .15), (13.4, 0, 0), (0, 13, 0), STALL, HALL + (i + j) % 8, (13.4, 13))
                        else:
                            panel(k, u + 2.5, u + 17, 20, 38, .7, (MACHINE, BANDS)[(i + j) % 2])


def campanile(k, p, s):
    """The bells of the seat of power: four piers of white stone from the street to the bells, glass deep between them,
    every stage less than the one it stands on; the bells hang in the open, over them a lamp and a needle."""
    r, t = random.Random(s * 29 + 4), 380.0
    o = soft(0, 0, 72, 72, 9, k.by(3, 2, 1))
    rise(k, lambda z: grown(o, -.02 * z), (0, 60), [STONE], CAST, t)
    # (from, to, half its width, how wide its piers)
    S = [(60, 118, 21, 7.6), (118, 196, 17.6, 6.2), (196, 262, 14.6, 5.0)]
    with laid(k):
        stand(k, -27, 27, -27, 27, 58.8, 70, STONE, CAST)
        for i, (z0, z1, w, c) in enumerate(S):
            if k.far:
                k.box(-w, w, -w, w, z0, z1, (HULL, WATER, HULL)[i], HULL)
                less(k, 0)
                continue
            q = w - 2.4
            k.box(-q, q, -q, q, z0, z1 - 1, WATER, ROOF)
            less(k, 0)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                # The piers, a groove down each.
                a, b = sorted((sx * w, sx * (w - c))), sorted((sy * w, sy * (w - c)))
                k.box(*a, *b, z0, z1 + 5, HULL)
                less(k, 0)
                if k.near:
                    e, g = sx * (w - c / 2), sy * (w - c / 2)
                    k.loft([(square(e, g, c), z1 + 5), (square(e, g, c * .5), z1 + 10)], TRIM, TRIM)
                    less(k, -2)
                    k.lathe([(c * .16, z1 + 9.9), (c * .10, z1 + 12), (c * .2, z1 + 12.8), (0, z1 + 15)], 6, HULL, (e, g))
                    for j in range(int((z1 - z0) / 9)):
                        # Courses of the stone, a shade proud.
                        k.box(e - c * .53, e + c * .53, g - c * .53, g + c * .53, z0 + 6 + 9 * j, z0 + 7 + 9 * j, HULL)
                        less(k, 0)
                    for x in (-1, 1):
                        for y in (-1, 1):
                            k.box(e + x * c * .44 - .28, e + x * c * .44 + .28, g + y * c * .44 - .28, g + y * c * .44 + .28, z1 + 5, z1 + 7.6, HULL)
                            less(k, 0)
                    for (x, y, X, Y) in ((e, sy * (w + .02), c * .16, .25), (sx * (w + .02), g, .25, c * .16)):
                        k.box(x - X, x + X, y - Y, y + Y, z0 + 3, z1 + 2, TRIM)
                        less(k, 0)
            for q in range(4):
                with k.at(turn=q * PI / 2), k.wall((-(w - c), -(w - 2.4)), (w - c, -(w - 2.4))):
                    l = 2 * (w - c)
                    m = k.by((7, 6, 5)[i], 0, 0)
                    for j in range(m):
                        # Blades of stone before the glass.
                        u = l * (j + .5) / m
                        k.box(u - .45, u + .45, z0, z1 - 4, -SUNK, 1.5, HULL)
                        less(k, 0)
                    for j in range(1, k.by(int((z1 - z0) / 12), 0, 0)):
                        k.box(0, l, z0 + 12 * j, z0 + 12 * j + .8, -SUNK, 1.0, TRIM)
                        less(k, 0)
                    tube(k, (l / 2, z0 + 3, 2.0), (l / 2, z1 - 6, 2.0), k.by(.26, .42, .6), (HOUSE, WHITE, HOUSE)[i])
                    if k.near:
                        sheet(k, (.6, z0 + .6, .25), (l - 1.2, 0, 0), (0, 9, 0), STALL, HALL + q, (l - 1.2, 9))
                        # Round heads over the panes, a rail on the ledge.
                        for j in range(m):
                            u, R = l * (j + .5) / m, l / m / 2
                            if j < m - 1:
                                k.pipe([(u + R + R * math.cos(PI * h / 5), z1 - 8 + R * math.sin(PI * h / 5), 1.1) for h in range(6)], .3, 4, HULL)
                                less(k, -1, -2)
                        for j in range(12):
                            u = l * (j + .5) / 12
                            k.box(u - .12, u + .12, z1, z1 + 1.3, 1.6, 1.9, HULL)
                            less(k, 0, 1)
                        k.box(0, l, z1 + 1.25, z1 + 1.55, 1.5, 2.0, HULL)
                        less(k, 0)
            k.box(-w - .9, w + .9, -w - .9, w + .9, z1 - 2.2, z1, HULL, CAST)
            hem(k, rect(-w - 1.0, w + 1.0, -w - 1.0, w + 1.0), z1 - 1.0, k.by(.18, .3, .4), WHITE)
        # Where the bells hang.
        w = 12.6
        if k.far:
            k.box(-w, w, -w, w, 262, 306, BANDS, HULL)
            k.box(-8.4, 8.4, -8.4, 8.4, 305, 330, HULL, CAST)
            k.lathe([(6.5, 329), (3.4, 346), (0, 378)], 4, TRIM, turn=PI / 4)
            return
        k.box(-w, w, -w, w, 262, 266, HULL)
        k.box(-w, w, -w, w, 300, 306, HULL, CAST)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.box(*sorted((sx * w, sx * (w - 3.4))), *sorted((sy * w, sy * (w - 3.4))), 265, 301, HULL)
            less(k, 0, 1)
        for q in range(4):
            with k.at(turn=q * PI / 2):
                for u in k.by((-4.4, 0, 4.4), (0,), ()):
                    k.lathe([(.8, 265.9), (.62, 293)], k.by(8, 4, 3), TRIM, (u, -w + 1.3))
                    less(k, -1, -2)
                if k.near:
                    for u in (-6.75, -2.2, 2.2, 6.75):
                        # Round heads between the columns.
                        k.pipe([(u + 2.2 * math.cos(PI * e / 6), -w + 1.3, 293 + 3.4 * math.sin(PI * e / 6)) for e in range(7)], .5, 4, HULL)
                        less(k, -1, -2)
                    k.box(-w + .3, w - .3, -w + .28, -w + .42, 266, 267.3, WATER)
                    less(k, 0)
                hem(k, rect(-w - .2, w + .2, -w - .2, w + .2), 303, k.by(.2, .35, .5), HOUSE) if q == 0 else None
        k.box(-1.0, 1.0, -w + 1, w - 1, 296, 297.6, TRIM)
        k.box(-w + 1, w - 1, -1.0, 1.0, 297.7, 299.2, TRIM)
        for x, y, R in ((0, 0, 5.0), (-7.2, 0, 2.7), (7.2, 0, 2.5), (0, -7.4, 2.2), (0, 7.4, 2.0)):
            z = 296 - R * 2.1
            k.lathe([(R, z), (R * .98, z + R * .12), (R * .72, z + R * .55), (R * .58, z + R * 1.2), (R * .46, z + R * 1.6), (R * .2, z + R * 1.8), (0, z + R * 1.85)], k.by(18, 9, 5), HULL, (x, y))
            k.box(x - .3, x + .3, y - .3, y + .3, z + R * 1.7, 297, TRIM)
            less(k, 0, 1)
        k.box(-3, 3, -3, 3, 266, 266.4, TRIM)
        lit(k, AMBER)
        # The lamp over them, the needle.
        k.box(-9.4, 9.4, -9.4, 9.4, 306, 309, HULL)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.loft([(square(sx * 11.2, sy * 11.2, 2.4), 305.9), (square(sx * 11.2, sy * 11.2, 1.8), 314), (square(sx * 11.2, sy * 11.2, .2), 321)], HULL)
            less(k, -2)
        cap_light(k, ring(0, 0, 8.2, 8, PI / 8), 309, 18, FLOOD, CAST, 3)
        k.lathe([(8.6, 327.6), (6.6, 334), (4.0, 344), (2.0, 356), (.5, 372), (0, 374)], 8, [TRIM, TRIM, HULL, HULL, TRIM], turn=PI / 8, flags=(0,))
        for z, R in ((334, 7.0), (344, 4.4), (356, 2.4)):
            hem(k, ring(0, 0, R, 8, PI / 8), z, k.by(.16, .3, .4), HOUSE)
        blinker(k, 0, 0, 374.6, .5)
        for i in range(k.by(8, 0, 0)):
            # Ribs of the needle, knobs on them.
            a = PI / 8 + i * PI / 4
            P = [(R * math.cos(a), R * math.sin(a), z) for R, z in ((8.7, 327.8), (6.7, 334), (4.1, 344), (2.1, 356), (.6, 372))]
            rod(k, P, .22, HULL, 4)
            for x, y, z in P[1:4]:
                k.lathe([(0, z - .2), (.55, z + .5), (0, z + 1.7)], 5, HULL, (x, y))
        # Its foot: stairs on four sides, lit halls, trees and basins.
        hem(k, grown(o, -.8), 59.4, k.by(.2, .3, .4), HOUSE)
        for q in range(4):
            with k.at(turn=q * PI / 2):
                hall(k, (-14, -27), (14, -27), 60.4, 8, q, .3)
                if not k.near:
                    continue
                stand(k, -13, 13, -34.2, -27, 60, 60.5, HULL)
                for x in (-22, 22):
                    k.lathe([(1.3, 69.9), (1.3, 73), (2.2, 74), (0, 74.6)], 8, CAST, (x, -23))
                    tree(k, x * .72, -23.4, 70, 6, r)
                pool(k, (-30, -17, -34, -29), 60, r)
                bed(k, (18, 30, -34, -29.5), 60, r, .7, 3, (5, 8))
                with k.wall((-35, -35.4), (35, -35.4)):
                    for j in range(9):
                        u = lerp(8, 62, j / 8)
                        k.box(u - 1.1, u + 1.1, 1, 56, -.8, 1.2, HULL)
                        less(k, 0)
                        if j < 8:
                            sheet(k, (u + 1.4, 42, -.45), (3.9, 0, 0), (0, 13, 0), STALL, HALL + (j + q) % 8, (3.9, 13))
        kerb(k, grown(o, -1.3), 60, 1.2, .35, CAST)


def ruche(k, p, s):
    """A mountain people live in: rooms by the ten thousand heaped up like cubes of sugar, a garden on every step; streets
    cut it from side to side, and shafts where the daylight goes down to the lowest."""
    r, t = random.Random(s * 29 + 5), 290.0
    o = soft(0, 0, 236, 236, 14, k.by(2, 1, 1))
    rise(k, lambda z: o, (0, 40), [PIERS], ROOF, t)
    N, c = 13, 17.6
    luck = random.Random(s * 71)
    G = {}
    for i in range(N):
        for j in range(N):
            x, y = (i - (N - 1) / 2) * c, (j - (N - 1) / 2) * c
            d = (abs(x / 118) ** 2.6 + abs(y / 118) ** 2.6) ** (1 / 2.6)
            h = 40 + 244 * max(0.0, 1 - d) ** .86 * luck.uniform(.80, 1.04) + luck.uniform(2, 18)
            if (i, j) == (6, 6):
                h = 280
            if i == 4 and j < 11 or j == 8 and i > 2 or (i, j) in ((9, 4), (9, 5), (2, 3), (7, 11), (1, 9)):
                h = 40 + (h - 40) * .14  # a street, a well
            G[i, j] = 40 + 4 * round((h - 40) / 4)
    if k.far:
        with laid(k):
            cut = (0, 3, 5, 8, 10, 13)
            for i in range(5):
                for j in range(5):
                    if i in (0, 4) and j in (0, 4) or (i, j) in ((0, 1), (4, 3)):
                        continue
                    q = sorted(G[e, g] for e in range(cut[i], cut[i + 1]) for g in range(cut[j], cut[j + 1]))
                    x0, x1, y0, y1 = ((cut[e] - N / 2) * c for e in (i, i + 1, j, j + 1))
                    k.box(x0, x1, y0, y1, 39.9, q[len(q) * 3 // 5] + 6 + .1 * (i + j), (PIERS, BANDS, STONE)[(i + 2 * j) % 3], ROOF)
                    less(k, 0)
            k.box(-11, 13, -14, 9, 200, 282, PIERS, ROOF)
            less(k, 0)
        return
    with laid(k):
        for (i, j), h in G.items():
            x, y = (i - (N - 1) / 2) * c, (j - (N - 1) / 2) * c
            q = random.Random(s * 900 + 40 * i + j)
            e = c / 2 + q.uniform(-.7, .5)
            Q = (x - e, x + e, y - e, y + e)
            h += q.uniform(0, .6)
            low = min(G.get((i + a, j + b), 40) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            k.box(*Q, max(39.9, low - 6), h, q.choice((PIERS, PIERS, BANDS, STONE)), ROOF)
            less(k, 0)
            street = G[i, j] < 40 + .5 * (max(G.get((i + a, j + b), 40) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) - 40)
            # The garden on it.
            g = q.random()
            if g < .74 or street:
                lawn(k, rect(*inset(Q, 1.6)), h + .5)
                if k.near:
                    kerb(k, rect(*inset(Q, .1)), h, 1.0, 1.4, CAST)
                    for a in range(2 if not street else 3):
                        tree(k, q.uniform(Q[0] + 3.5, Q[1] - 3.5), q.uniform(Q[2] + 3.5, Q[3] - 3.5), h + .4, q.uniform(6, 9), q)
            elif k.near:
                roof(k, Q, h, q, ("hut", "tanks", "panels", "plant"), 14, True, CAST)
            if (i, j) == (6, 6):
                aerial(k, x + 5, y + 5, h, 8, q, 1)
            for a, b, turn in ((0, -1, 0), (1, 0, 1), (0, 1, 2), (-1, 0, 3)):
                # Each front that sees the day: rooms hung out of it, balconies, a hedge.
                o_ = G.get((i + a, j + b), 40)
                if h - o_ < 7:
                    continue
                with k.at(x, y, 0, turn * PI / 2), k.wall((-e, -e), (e, -e)):
                    n = min(5, int((h - o_) / 9)) if k.near else 0
                    for m in range(n):
                        z0 = o_ + 4 * q.randrange(1, max(2, int((h - o_) / 4) - 1)) + .3 * m
                        w = q.choice((4, 5.4, 8))
                        u = q.uniform(.4, 2 * e - w - .4)
                        k.box(u, u + w, z0, min(z0 + q.choice((3.6, 7.6, 7.6, 11.6)), h - .4), -SUNK, q.uniform(1.6, 3.6), q.choice((PIERS, BANDS, STONE, HULL, PLATES)), ROOF)
                        less(k, 0)
                    if k.near:
                        z0 = o_ + 4 * q.randrange(1, max(2, int((h - o_) / 4)))
                        k.box(.3, 2 * e - .3, z0 - .2, z0 + .9, -SUNK, 1.7, CAST)
                        less(k, 0)
                        if q.random() < .5:
                            k.box(1.2, 2 * e - 5, z0 + .8, z0 + 1.6, .9, 1.9, TRIM)
                            leafy(k)
                    if street is False and G[i, j] - o_ > 30 and q.random() < k.by(.8, .5, 0):
                        tube(k, (.8, o_ + 5, .4), (.8, h - 2, .4), k.by(.16, .34, .4), q.choice((HOUSE, WHITE, AMBER)))
                    if q.random() < .22:
                        sheet(k, (2, h - 9.4, .2), (2 * e - 4, 0, 0), (0, 7.6, 0), STALL, HALL + q.randrange(8), (2 * e - 4, 7.6))
        # Bridges across the streets.
        for (i, j), a in (((4, 5), 0), ((4, 2), 0), ((4, 7), 0), ((7, 8), 1), ((9, 8), 1), ((5, 8), 1)):
            x, y = (i - (N - 1) / 2) * c, (j - (N - 1) / 2) * c
            z = min(G[i - 1, j], G[i + 1, j]) if a == 0 else min(G[i, j - 1], G[i, j + 1])
            for f in k.by((.55, .85), (.7,), ()):
                zz = lerp(G[i, j], z, f)
                bridge_to(k, *(((x - 10, y + 6 * f), (x + 10, y + 6 * f)) if a == 0 else ((x + 6 * f, y - 10), (x + 6 * f, y + 10))), zz, 4, 4, HOUSE)
        hem(k, grown(o, .5), 39.2, k.by(.25, .4, .5), HOUSE)


# ---- The great ones ----

def column(k, x, y, z0, z1, R, mat=HULL, n=8):
    k.lathe(([(R * 1.25, z0), (R * 1.25, z0 + R * .6)] if n > 8 else [(R * 1.25, z0)]) + [(R, z0 + R * .8), (R * .84, z1 - R * .9), (R * 1.25, z1)] if k.near else [(R, z0), (R * .9, z1)], n if k.near else 3, mat, (x, y))
    less(k, -1, -2)


def palais(k, p, s):
    """The seat of power, the one thing in this town that is the same on its left as on its right: terraces one behind the
    other, wings behind rows of columns, two arms that hold the forecourt, and in the midst a hall under a dome of glass."""
    r, t = random.Random(s * 29 + 6), 190.0
    k.cap = t
    o = soft(0, 0, 350, 350, 30, k.by(4, 2, 1))
    T1, T2 = (-150, 150, -34, 166), (-128, 128, -8, 158)
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 44)], [UNDER, STONE], CAST, TRIM)
        k.box(*T1, 30, 58, STONE, CAST)
        k.box(*T2, 50, 72, STONE, CAST)
    c, n = (0, 74), k.by(48, 24, 9)
    with laid(k):
        # The great hall: a drum behind columns, a dome of glass on ribs, a lamp.
        prof = [(46, 71.9), (46, 112), (49, 112.4), (49, 116), (44, 116.2), (44, 124), (43, 125), (40, 139), (33.5, 152), (24, 162.5), (12, 169), (7, 170.5)]
        mats = [WATER, HULL, HULL, HULL, BANDS, HULL, WATER, WATER, SHELL, SHELL, TRIM]
        if k.far:
            prof, mats, n = [(47, 71.9), (47, 119), (38, 145), (9, 170)], [STONE, WATER, WATER], 7
        k.lathe(prof, n, mats, c, top=TRIM)
        less(k, -2)
        k.lathe([(6.4, 170), (6.0, 178), (7.4, 178.4), (0, 187)], k.by(12, 8, 4), [BANDS, HULL, TRIM], c) if not k.far else post3(k, *c, 169, 187, 7, HULL, .2)
        if not k.far:
            for R, z, w in ((49.3, 114, WHITE), (43.4, 125, HOUSE), (24.4, 162.8, HOUSE), (7.7, 178.4, FLOOD)):
                hem(k, ring(*c, R, k.by(48, 16, 9) if R > 10 else k.by(12, 6, 4)), z, k.by(.28, .5, .8), w)
        m = k.by(24, 12, 0)
        for i in range(m):
            a = TAU * i / m
            u, v = math.cos(a), math.sin(a)
            rod(k, [(c[0] + (R + .3) * u, c[1] + (R + .3) * v, z) for R, z in prof[6 if k.near else 6:]], k.by(.55, .8, 1), TRIM, 3)
            column(k, c[0] + 50 * u * .985, c[1] + 50 * v * .985, 72, 112.5, 1.6) if v < .55 else None
        # The porch: a row of giants under a slab, steps from side to side.
        k.box(-34, 34, 12, 30, 104, 112, HULL, CAST)
        if not k.far:
            k.box(-30, 30, 24, 32, 71.9, 104.1, WATER)
            less(k, 0, 1)
        else:
            k.box(-126, 126, 118, 150, 71.9, 94, STONE, ROOF)
            less(k, 0)
        for i in range(k.by(10, 6, 0)):
            column(k, lerp(-31, 31, i / k.by(9, 5, 1)), 14.6, 72, 104.1, 2.1, n=12)
        if not k.far:
            hem(k, rect(-34.3, 34.3, 11.7, 30.3), 104.6, k.by(.22, .4, .6), HOUSE)
            with k.wall((-34, 12), (34, 12)):
                k.box(6, 62, 105.4, 110.6, -SUNK, .5, TRIM)
                less(k, 0)
        # The wings: a front of columns, glass behind, a house higher than they are at each end.
        for sx in (-1, 1):
            X = lambda a, b: sorted((sx * a, sx * b))
            k.box(*X(40, 108), 52, 100, 71.9, 106, WATER if not k.far else PLATES, ROOF)
            less(k, 0)
            k.box(*X(100, 127), 34, 112, 71.9, 124, STONE, CAST)
            less(k, 0)
            if not k.far:
                k.box(*X(108, 119), 50, 96, 123.9, 138, BANDS, HULL)
                less(k, 0)
            if not k.far:
                k.box(*X(44, 126), 118, 150, 71.9, 94, STONE, ROOF)
                less(k, 0)
            # Two needles before it all.
            x = sx * 74
            if k.far:
                post3(k, x, -14, 57.9, 160, 6, HULL, .3)
            else:
                k.loft([(square(x, -14, 8), 57.9), (square(x, -14, 4.6), 150), (square(x, -14, .4), 160)], HULL)
                less(k, -2)
            # The arms: a bent roof on columns.
            m = k.by(18, 9, 2)
            A = arc((sx * 60, -60), 72, 86, *((-.9, .72) if sx > 0 else (PI - .72, PI + .9)), m)
            slab_(k, A, 66 if not k.far else 43.9, 70, HULL)
            if k.far:
                continue
            if k.near:
                hem(k, grown_(A, .3), 66.6, .22, HOUSE)
            for i in range(k.by(17, 9, 0)):
                f = lerp(-.88, .70, i / k.by(16, 8, 1))
                a = f if sx > 0 else PI - f
                for R in (73.6, 84.4) if k.near else (84.4,):
                    column(k, sx * 60 + R * math.cos(a), -60 + R * math.sin(a), 44, 66.1, 1.15, n=7)
            k.box(*X(40, 104), 44, 53, 101, 106.6, HULL, CAST)
            m = k.by(13, 7, 0)
            for i in range(m):
                column(k, sx * lerp(46, 98, i / (m - 1)), 46.2, 72, 101.1, 1.4)
            hem(k, rect(*X(39.7, 104.3), 43.7, 53.3), 101.6, k.by(.2, .35, .5), HOUSE)
            line(k, [(x + e * 4.2, -14 + g * 4.2, 58) for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], k.by(.2, .3, .5), WHITE)
            tube(k, (x, -18.3, 60), (x, -16.6, 148), k.by(.3, .5, .7), HOUSE)
            q = (*X(100, 127), 34, 112)
            for e, (a, b) in enumerate(sides(q)):
                l = math.dist(a, b)
                with k.wall(a, b):
                    m = k.by(round(l / 6), round(l / 20), 0)
                    for i in range(m + 1):
                        u = min(max(l * i / m, .9), l - .9)
                        k.box(u - .8, u + .8, 72, 121, -SUNK, 1.8, HULL)
                        less(k, 0)
                    k.box(-1.8, l + 1.8, 120.5, 124.6, -SUNK, 2.6, HULL)
                    less(k, 0)
                    if k.near:
                        for i in range(m):
                            sheet(k, (l * i / m + 1.2, 74, .15), (l / m - 2.4, 0, 0), (0, 13, 0), STALL, HALL + (i + e) % 8, (l / m - 2.4, 13))
            k.box(*X(107, 120), 49, 97, 137.8, 139, TRIM, HULL)
            if k.near:
                q = (*X(56, 98), 60, 98)
                roof(k, q, 106, r, ("light", "garden", "panels", "light", "light", "garden"), 15, False)
                kerb(k, rect(*X(40.2, 107.8), 53.2, 99.8), 106, 1.4, .5, CAST)
                roof(k, (*X(48, 122), 122, 146), 94, r, ("garden", "light", "garden", "light", "panels"), 15)
                for a, b in (((sx * 40, 100), (sx * 108, 100)), ((sx * 44, 150), (sx * 126, 150))) if sx < 0 else (((sx * 108, 100), (sx * 40, 100)), ((sx * 126, 150), (sx * 44, 150))):
                    fins(k, *((a, b) if (b[0] - a[0]) < 0 else (b, a)), 72, 95, 7, 1.4, 1.2, HULL)
        # Steps: wide flights on the axis, ramps at both sides of them.
        for y0, y1, z0, z1, w in ((-62, -33.8, 44, 58, 46), (-20, -7.8, 58, 72, 56)) if not k.far else ():
            m = k.by(14, 5, 1)
            for i in range(m):
                k.box(-w / 2, w / 2, lerp(y0, y1, i / m), y1, lerp(z0, z1, i / m) - .1, lerp(z0, z1, (i + 1) / m), HULL)
                less(k, 0, 3)
            for sx in (-1, 1):
                k.box(*sorted((sx * w / 2, sx * (w / 2 + 3.4))), y0 - 1, y1, z0 - .1, z1 + 1.4, STONE, CAST)
                less(k, 0)
                tube(k, (sx * (w / 2 - .1), y0, z0 + .8), (sx * (w / 2 - .1), y1, z1 + .8), k.by(.14, .3, .4), HOUSE)
        if k.far:
            k.put([(x, y, z) for x in (-25, 25) for y, z in ((-62, 44), (-7.8, 44), (-7.8, 71.8))], [((0, 3, 5, 2), CAST, 0, None), ((0, 2, 1), STONE, 0, None), ((3, 4, 5), STONE, 0, None)])
            water(k, rect(-14, 14, -160, -76), 44.6)
            for sx in (-1, 1):
                lawn(k, rect(*sorted((sx * 24, sx * 62)), -160, -80), 44.5)
            return
        # The forecourt: a long water on the axis, lawns, trees in rows, paving in bands.
        stand(k, -15, 15, -161, -75, 44, 45.0, HULL, CAST)
        water(k, rect(-13.4, 13.4, -159.4, -76.6), 45.12)
        for sx in (-1, 1):
            X = lambda a, b: sorted((sx * a, sx * b))
            for y0, y1 in ((-160, -122), (-116, -80)):
                stand(k, *X(23, 60), y0, y1, 44, 44.7, HULL, CAST)
                lawn(k, rect(*X(24, 59), y0 + 1, y1 - 1), 44.85)
            for i in range(k.by(11, 0, 0)):
                f = i / 10
                tree(k, sx * 20, lerp(-157, -80, f), 44, 10, r)
                tree(k, sx * 64, lerp(-160, -108, f), 44, 11, r)
            if k.near:
                for i in range(6):
                    tree(k, sx * lerp(140, 160, i % 2), lerp(-20, 150, i / 5), 44, 13, r)
                    bed(k, (*X(128 + 3, 148), -26 + 32 * i, -10 + 32 * i), 58, r, .8, 1, (7, 10))
                for i in range(5):
                    y = lerp(-150, -86, i / 4)
                    k.lathe([(.7, 45.1), (.4, 46.4), (0, 51 + i % 2)], 6, TRIM, (sx * 8, y))
                    lit(k, WHITE)
        hem(k, grown(o, .5), 43.2, k.by(.3, .5, .7), HOUSE)
        for q, z in ((T1, 58), (T2, 72)):
            hem(k, grown(rect(*q), .4), z - .6, k.by(.22, .4, .6), WHITE)
        if not k.near:
            return
        kerb(k, o, 44, 1.4, .5, CAST)
        for q, z in ((T1, 58), (T2, 72)):
            for x0, x1 in ((q[0], -30), (30, q[1])):
                k.box(x0, x1, q[2] + .1, q[2] + .6, z, z + 1.3, HULL)
                less(k, 0)
        for q, z0, z1 in ((T1, 45, 56), (T2, 59, 70)):
            for a, b in sides(q)[:2] + sides(q)[3:]:
                l = math.dist(a, b)
                with k.wall(a, b):
                    m = round(l / 18)
                    for i in range(m + 1):
                        u = min(max(l * i / m, 1.2), l - 1.2)
                        k.box(u - 1, u + 1, z0 - 1, z1, -SUNK, 1.6, HULL)
                        less(k, 0)
        for i, (a, b) in enumerate(sides((-175, 175, -175, 175))):
            with k.wall(a, b):
                for j in range(14):
                    u = lerp(32, 318, j / 13)
                    k.box(u - 1.8, u + 1.8, 1, 41, -SUNK, 1.9, HULL)
                    less(k, 0)
                    if j < 13:
                        sheet(k, (u + 3, 20, .2), (16, 0, 0), (0, 16, 0), STALL, HALL + (i + j) % 8, (16, 16))


def arene(k, p, s):
    """The arena: a bowl open to the sky, its seats in two rings and in colours, grass at the bottom with its lines; over
    the long sides two wings of glass hung from masts, six walls of lamps, ramps wound at its corners."""
    r, t = random.Random(s * 29 + 7), 95.0
    k.cap, k.plain = t, True
    o = soft(0, 0, 312, 312, 70, k.by(6, 3, 1))
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 26)], [UNDER, PLATES], CAST, TRIM)
    n = k.by(64, 28, 10)
    A, B, e = 134.0, 108.0, 2.5

    def at(a, f, z, g=0.0):
        """A place of the bowl: which way, how far out, how high."""
        u, v = math.cos(a), math.sin(a)
        q = 1 / (abs(u) ** e + abs(v) ** e) ** (1 / e)
        return ((A * f + g) * q * u, (B * f + g) * q * v, z)
    up = lambda a: 66 + 8 * math.sin(a) ** 2
    with laid(k):
        def rows(R, mats, uvs=5.0):
            v = [at(TAU * i / n, f, z(TAU * i / n) if callable(z) else z) for f, z in R for i in range(n)]
            f, d = [], 0.0
            for j in range(len(R) - 1):
                high, u = math.dist(v[j * n], v[j * n + n]), 0.0
                for i in range(n):
                    c = (j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i)
                    m = mats[j % len(mats)]
                    m = m(i) if callable(m) else m
                    w = math.dist(v[c[0]], v[c[1]])
                    f.append((c, m, 1, [(u, d), (u + w, d), (u + w, d + high), (u, d + high)]))
                    u += w
                d += high
            raw(k, v, f)
        # The outer skin, the rim.
        rows([(.93, 25.9), (1.0, 40), (1.05, lambda a: up(a) - 3), (1.05, up), (.99, up)], [WATER, SHELL, CAST, CAST])
        # The seats: two rakes, a glazed gallery between.
        if k.far:
            rows([(.99, up), (.74, 47), (.50, 27)], [HULL, HULL])
        else:
            for f0, z0, f1, z1, m in ((.985, lambda a: up(a) - .6, .765, 50.0, k.by(10, 4, 1)), (.735, 44.0, .515, 28.2, k.by(10, 4, 1))):
                R = []
                for i in range(m + 1):
                    g = i / m
                    z = lambda a, g=g, z0=z0: lerp(z0(a) if callable(z0) else z0, z1, g)
                    z_ = lambda a, g=(i - 1) / m, z0=z0: lerp(z0(a) if callable(z0) else z0, z1, g)
                    if i:
                        R.append((lerp(f0, f1, g), z_))
                    R.append((lerp(f0, f1, g), z))
                w = max(1, n // 16)
                seats = lambda i: (CAST if k.near and i % w == 0 and w > 2 else (HULL, HULL, TRIM, HULL)[(i // w) % 4])
                rows(R, [seats, CAST])
            rows([(.765, 50), (.765, 44.6), (.735, 44)], [WATER, CAST])
            for f, z, w in ((.762, 49.8, HOUSE), (.513, 28.4, WHITE)):
                line(k, [at(TAU * i / n, f, z) for i in range(n + 1)], k.by(.22, .4, .7), w)
            line(k, [at(TAU * i / n, 1.055, up(TAU * i / n) + .3) for i in range(n + 1)], k.by(.4, .6, .9), HOUSE)
        # The ground: a track round the grass.
        if not k.far:
            rows([(.515, 28.2), (.51, 26.35), (.43, 26.4)], [CAST, ROOF])
        g = [at(TAU * i / n, .435 if not k.far else .50, 26.6)[:2] for i in range(n)]
        lawn(k, g, 26.6)
        if k.far:
            for sy in (-1, 1):
                k.put([(x, sy * y, z) for x, y, z in ((-70, 110, 77), (70, 110, 77), (56, 66, 82), (-56, 66, 82), (-70, 110, 75), (70, 110, 75), (56, 66, 80), (-56, 66, 80))], [((0, 1, 2, 3) if sy < 0 else (3, 2, 1, 0), WATER, 0, None), ((7, 6, 5, 4) if sy < 0 else (4, 5, 6, 7), TRIM, 0, None)])
            for a in (.62, PI - .62, PI + .62, -.62):
                x, y, _ = at(a, 1.0, 0, 13)
                can(k, x, y, 15, 26, 62, 5, BANDS, CAST)
                x, y, _ = at(a, 1.0, 0, 2)
                post3(k, x, y, 60, 94, 2.4)
            return
        for a, b, w in (((-41, -29), (41, -29), .5), ((-41, 29), (41, 29), .5), ((-41, -29), (-41, 29), .5), ((41, -29), (41, 29), .5), ((0, -29), (0, 29), .5), ((-41, -14), (-28, -14), .4), ((-41, 14), (-28, 14), .4), ((-28, -14), (-28, 14), .4), ((41, -14), (28, -14), .4), ((41, 14), (28, 14), .4), ((28, -14), (28, 14), .4)):
            stripe(k, a, b, w, 26.72 + .004 * abs(a[0]) + .003 * abs(b[1]))
        hoop(k, (0, 0), 8.6, 9.1, 26.70, k.by(24, 12, 6))
        for j in range(1, 5) if k.near else ():
            f = lerp(.44, .505, j / 5)
            rows([(f, 26.45 + .01 * j), (f - .0025, 26.46 + .01 * j)], [HULL])
        # The wings over the long sides: panes on trusses, hung from masts.
        for sy in (-1, 1):
            m = k.by(14, 6, 1)
            P = []
            for i in range(m + 1):
                a = sy * PI / 2 + lerp(-.86, .86, i / m)
                h = math.cos(lerp(-.86, .86, i / m)) * 4
                P.append((at(a, 1.035, up(a) + 2.5), at(a, lerp(.86, .66, h / 4 if h > 0 else 0), up(a) + 5.5 + .5 * h)))
            for i in range(m):
                q = [P[i][0], P[i + 1][0], P[i + 1][1], P[i][1]]
                v = q + [(x, y, z - .5) for x, y, z in q]
                raw(k, v, [((0, 1, 2, 3), WATER, 0, None), ((7, 6, 5, 4), TRIM, 0, None), ((3, 2, 6, 7), TRIM, 0, None), ((1, 0, 4, 5), TRIM, 0, None)])
            line(k, [q[1] for q in P], k.by(.35, .55, .8), FLOOD)
            line(k, [q[0] for q in P], k.by(.3, .5, .8), HOUSE)
            for i in range(0, m + 1, k.by(1, 3, 1)):
                a, b = Vector(P[i][0]), Vector(P[i][1])
                k.bar(tuple(a + Vector((0, 0, -.6))), tuple(b + Vector((0, 0, -.6))), .7, 1.4, TRIM)
                if i % 2 == 0 and 0 < i < m:
                    # A mast behind, two stays.
                    f = Vector((a.x, a.y, 0)).normalized()
                    foot = Vector((a.x, a.y, 26)) + f * 9
                    head = Vector((a.x, a.y, 93.4)) + f * 1
                    k.bar(tuple(foot), tuple(head), 1.3, 1.3, HULL)
                    if k.near:
                        for w in (.35, .92):
                            rod(k, [tuple(head - Vector((0, 0, 1))), tuple(a.lerp(b, w))], .16, TRIM, 3)
                        rod(k, [tuple(head - Vector((0, 0, 1))), tuple(foot + f * 9 + Vector((0, 0, .2)))], .2, TRIM, 3)
        # The lamps: walls of them on lattice masts.
        for a in (.30, .62 + .1, PI - .30, PI - .72, PI + .30, PI + .72, -.30, -.72):
            x, y, _ = at(a, 1.0, 0, 3)
            u = Vector((x, y)).normalized()
            k.bar((x + u.x * 5, y + u.y * 5, 26), (x, y, 88), 1.8, 1.8, HULL)
            with k.at(x, y, 0, math.atan2(-y, -x) + PI / 2), k.wall((-7, -1.0), (7, -1.0)):
                k.box(0, 14, 84, 94, -.9, -.1, TRIM)
                for i in range(k.by(5, 1, 0)):
                    for j in range(k.by(3, 1, 0)):
                        sheet(k, (.5 + 2.7 * i, 84.6 + 3.1 * j, 0) if k.near else (.6, 84.6, 0), (2.2 if k.near else 12.8, 0, 0), (0, 2.6 if k.near else 8.8, 0), TUBE, FLOOD, (1, 1))
        # Ramps wound at the corners, bridges from them to the galleries.
        for q, a in enumerate((.98, PI - .98, PI + .98, -.98)):
            x, y, _ = at(a, 1.0, 0, 17)
            m, R = k.by(22, 10, 5), 13.5
            k.lathe([(5.5, 25.9), (5.5, 60)], k.by(12, 7, 5), WATER, (x, y), top=ROOF)
            turns = 3
            if not k.near:
                can(k, x, y, R, 26, 57, 9, BANDS, CAST)
                bridge_to(k, (x, y), at(a, 1.03, 0)[:2], 52, 6, 4.5, HOUSE)
                continue
            v, f = [], []
            for i in range(turns * m + 1):
                b, z = a + TAU * i / m, 26 + 31 * i / (turns * m)
                for g, h in ((6.0, .0), (R, .0), (R, 1.3), (R - .3, 1.3), (R - .3, .5), (6.0, .5)):
                    v.append((x + g * math.cos(b), y + g * math.sin(b), z + h))
            for i in range(turns * m):
                for j, mt in ((0, TRIM), (1, HULL), (2, TRIM), (3, HULL), (4, CAST)):
                    f.append(((6 * i + 6 + j, 6 * i + j, 6 * i + j + 1, 6 * i + 6 + j + 1)[::-1], mt, 0, None))
            raw(k, v, f)
            for i in range(k.by(9, 0, 0)):
                b = a + TAU * i / 9
                k.box(x + 13 * math.cos(b) - .4, x + 13 * math.cos(b) + .4, y + 13 * math.sin(b) - .4, y + 13 * math.sin(b) + .4, 25.9, 56, TRIM)
                less(k, 0, 1)
            w = at(a, 1.03, 0)
            bridge_to(k, (x, y), w[:2], 52, 6, 4.5, HOUSE)
        # Ribs up the skin; screens over the ends.
        for i in range(k.by(32, 0, 0)):
            a = TAU * i / 32
            k.bar(at(a, .945, 26), at(a, 1.0, 40, .5), 1.0, 1.0, TRIM)
            less(k, 0, 1)
            k.bar(at(a, 1.0, 40, .4), at(a, 1.05, up(a) - 1, .5), .9, .9, HULL)
            less(k, 0, 1)
        for sx in (-1, 1):
            with k.wall((sx * 128, 19 * sx), (sx * 128, -19 * sx)):
                board(k, (2, 68, 0), (34, 0, 0), (0, 15, 0), SCREEN, 3, (7, 3.2), 1.6)
                for u in (6, 32) if k.near else ():
                    k.box(u - .7, u + .7, 60, 80, -3.0, -1.5, TRIM)
        # The esplanade.
        hem(k, grown(o, .5), 25.2, k.by(.25, .4, .6), HOUSE)
        for i in range(k.by(20, 0, 0)):
            a = TAU * (i + .5) / 20
            x, y = 146 * math.cos(a), 141 * math.sin(a)
            g = .8 if abs(math.cos(a)) > .5 and abs(math.sin(a)) > .5 else 1
            if abs(y) > 118 and g == 1:
                bed(k, (x - 8, x + 8, y - 3.5, y + 3.5), 26, r, .8, k.by(4, 2, 0), (8, 12))
        if k.near:
            kerb(k, o, 26, 1.2, .4, WATER)
            for i in range(24):
                # Gates in the foot of the skin, lit, a canopy to each; lamps before them.
                a = TAU * (i + .5) / 24
                p, q = Vector(at(a - .032, .955, 26, .7)), Vector(at(a + .032, .955, 26, .7))
                with k.wall(tuple(p), tuple(q)):
                    l = math.dist(p, q)
                    sheet(k, (.3, 26.1, 0), (l - .6, 0, 0), (0, 5.4, 0), STALL, HALL + i % 8, (l - .6, 5.4))
                    k.box(-.4, l + .4, 31.8, 32.3, -3, 3.4, HULL)
                p = at(a, 1.10, 26)
                if max(abs(p[0]), abs(p[1])) < 150:
                    k.box(p[0] - .16, p[0] + .16, p[1] - .16, p[1] + .16, 26, 32, TRIM)
                    less(k, 0, 1)
                    k.lathe([(0, 31.8), (.7, 32.2), (0, 32.6)], 6, TRIM, p[:2])
                    lit(k, WHITE)
            for i, (x, y, a) in enumerate(((-140, -20, .1), (-140, 14, -.1), (142, -30, 0), (142, 8, .2), (142, 40, 0), (-140, 44, .1))):
                # Kiosks under sheets of cloth.
                with k.at(x, y, 0, a):
                    stand(k, -4, 4, -5, 5, 26, 30, WATER, HULL)
                    k.box(-5, 5, -6, 6, 30, 30.6, HULL)
                    with k.wall((-4, -5), (4, -5)):
                        board(k, (1, 31, .4), (6, 0, 0), (0, 1.6, 0), LETTERS, (PINK, BLUE, GOLD)[i % 3], (5, 1), .2)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for i in range(3):
                        tree(k, sx * (118 + 9 * i), sy * (134 - 12 * i), 26, 11, r)
                    pool(k, (*sorted((sx * 84, sx * 60)), *sorted((sy * 134, sy * 126))), 26, r)
            for i, (a, b) in enumerate(sides((-156, 156, -156, 156))):
                with k.wall(a, b):
                    for j in range(9):
                        u = lerp(76, 236, j / 8)
                        k.box(u - 1.4, u + 1.4, 1, 24, -SUNK, 1.6, CAST)
                        less(k, 0)
                        if j < 8:
                            sheet(k, (u + 2.4, 10, .2), (15.2, 0, 0), (0, 12, 0), STALL, HALL + (i + j) % 8, (15.2, 12))
