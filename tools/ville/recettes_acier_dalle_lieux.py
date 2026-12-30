"""Style "acier", what is set on the great slab where one walks between the towers of the affairs quarters: shops, places with a
monument, small things. (The slab itself: recettes_acier_dalle_sols.py.) z = 0 is the pavement and nothing goes under it; one walks
round each of them and through most. Great plain masses first, planed by sculta where they are hollow or cut (sculta/lieu_*), then what
a hand can touch: doors, counters, benches, rails, people. Little light, warm and low, behind panes; HULL is the pale metal of trims."""
import math
import random
from contextlib import contextmanager
from kit import DECK, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, WATER, grown, lerp, rect, square
from recettes_neon import LETTERS, SHEET, STALL, TUBE, board, less, stand, tube
from recettes_neon import laid as laid_
from recettes_verre import one, raw, sheet, someone
from recettes_acier import AMBER, FLOOD, HALL, ICE, WARM, at_z, hull, kept, seat
from sculta_pieces import forme, pose


# ---- Words ----

@contextmanager
def laid(k):
    """What is set on the pavement: nothing of it goes under z = 0, where the program draws all things out into the deep."""
    with laid_(k):
        yield k
    for x in k.laid:
        for q in x.v:
            q.z = max(q.z, 0.0)


def plaque(k, o, z0, z1, mat=STONE, top=None, e=.08, foot=True):
    """A thick plate, its upper edge planed. foot: it stands on something, no under side to it."""
    top = mat if top is None else top
    hull(k, [at_z(o, z0), at_z(o, z1 - e), at_z(grown(o, -e), z1)] if k.near else [at_z(o, z0), at_z(o, z1)], mat, top, TRIM)
    if foot:
        less(k, -2)


def flanc(k, x0, x1, prof, mat, top=None):
    """A shape of the plane (y, z) drawn out along x."""
    n = len(prof)
    v = [(x, y, z) for x in (x0, x1) for y, z in prof]
    f = [((j, (j + 1) % n, n + (j + 1) % n, n + j), mat, 0, None) for j in range(n)] + [(tuple(reversed(range(n))), mat, 0, None), (tuple(range(n, 2 * n)), mat, 0, None)]
    k.put(v, f)
    if top is not None:
        s = k.heaps[k.into][-1]
        s.f = [(c, k.matter(c, v, m, top, m), g, uv) for c, m, g, uv in s.f]


def marches(k, x0, x1, y0, y1, z0, z1, n, mat=STONE, light=None):
    """A flight that climbs from y0 to y1, treads and risers alone; under some a thread of light."""
    n = k.by(n, max(2, n // 3), 1)
    v, f = [], []
    for i in range(n):
        a, b, c, d = lerp(y0, y1, i / n), lerp(y0, y1, (i + 1) / n), lerp(z0, z1, i / n), lerp(z0, z1, (i + 1) / n)
        m = len(v)
        v += [(x0, a, c), (x1, a, c), (x1, a, d), (x0, a, d), (x1, b, d), (x0, b, d)]
        f += [((m, m + 1, m + 2, m + 3), mat, 0, None), ((m + 3, m + 2, m + 4, m + 5), mat, 0, None)]
    raw(k, v, f)
    for i in range(1, n, 3) if k.near and light is not None else ():
        y, z = lerp(y0, y1, i / n), lerp(z0, z1, i / n)
        tube(k, (x0 + .2, y - .02, z + .1), (x1 - .2, y - .02, z + .1), .016, light)


def garde(k, pts, z):
    """A rail one leans on: a flat bar at 1.1 m, thin plates under it, posts."""
    for a, b in zip(pts, pts[1:]):
        l = math.dist(a, b)
        with k.wall(a, b):
            if not k.near:
                k.box(0, l, z + .1, z + 1.1, -.04, .04, STONE)
                less(k, 2)
                continue
            k.box(-.03, l + .03, z + 1.03, z + 1.1, -.06, .06, HULL)
            n = max(1, round(l / 2.2))
            for i in range(n):
                u0, u1 = l * i / n, l * (i + 1) / n
                k.box(u0 + .08, u1 - .08, z + .12, z + .9, -.018, .018, PLATES)
                k.box(u0 - .035, u0 + .035, z, z + 1.04, -.035, .035, TRIM)
                less(k, 2, 4)
            k.box(l - .035, l + .035, z, z + 1.04, -.035, .035, TRIM)
            less(k, 2, 4)


def auvent(k, a, b, z, out, t=.42, tip=.07, mat=STONE, light=True, rise=0.0):
    """A canopy on the wall from a to b: a plate planed from under to a thin edge, a thread of light at its root."""
    l = math.dist(a, b)
    with k.wall(a, b):
        s = [(0, z), (out, z + t - tip + rise), (out, z + t + rise), (0, z + t)]
        v = [(x, y, o) for x in (0, l) for o, y in s]
        k.put(v, [((0, 1, 5, 4), TRIM, 0, None), ((1, 2, 6, 5), HULL if k.near else mat, 0, None), ((2, 3, 7, 6), mat, 0, None), ((3, 0, 4, 7), mat, 0, None), ((3, 2, 1, 0), mat, 0, None), ((4, 5, 6, 7), mat, 0, None)])
        less(k, 3)
        if k.near and light:
            tube(k, (.3, z - .04, .16), (l - .3, z - .04, .16), .02, WARM)
        for x in (.25, l - .25) if k.near and l > 3 else ():
            k.bar((x, z + t + .85, .02), (x, z + t + rise - .02, out * .8), .05, .05, TRIM)
            less(k, 0, 1)


def vitrine(k, a, b, z, h, r, which=None, door=True, step=1.5):
    """A shop front from a to b: goods behind a low sill of stone, thin uprights, a door in its frame, a bar across over it."""
    l = math.dist(a, b)
    w = r.randrange(8) if which is None else which
    dw, dx = (1.9 if l > 5.5 else 1.1), r.choice((.18, .5, .78))
    dx = min(max(dx * l - dw / 2, .35), l - dw - .35)
    with k.wall(a, b):
        with kept(k):
            sheet(k, (.1, z + (.06 if k.near else .3), .10), (l - .2, 0, 0), (0, h - (.1 if k.near else .5), 0), STALL, w, (l - .2, h - .1))
        if not k.near:
            return
        for u0, u1 in ((0, dx - .1), (dx + dw + .1, l)) if door else ((0, l),):
            if u1 - u0 > .2:
                k.box(u0, u1, z, z + .48, .02, .42, STONE)
                less(k, 0, 2)
                n = max(1, round((u1 - u0) / step))
                for i in range(1, n):
                    u = lerp(u0, u1, i / n)
                    k.box(u - .035, u + .035, z + .48, z + h, .05, .24, TRIM)
                    less(k, 0, 2, 4)
        if door:
            for u in (dx - .1, dx + dw):
                k.box(u, u + .1, z, z + h, .05, .42, HULL)
                less(k, 0, 2, 4)
            if dw > 1.5:
                k.box(dx + dw / 2 - .03, dx + dw / 2 + .03, z + .02, z + 2.4, .05, .2, TRIM)
                less(k, 0, 2, 4)
            for u in (dx + dw / 2 - .16, dx + dw / 2 + .11) if dw > 1.5 else (dx + .15,):
                k.box(u, u + .05, z + .8, z + 1.7, .2, .26, HULL)
        k.box(0, l, z + 2.42, z + 2.54, .05, .30, TRIM)
        less(k, 0)


def nom_(k, a, b, u, z, h, r, which=None, out=.3):
    """A name over a door, few letters, small."""
    n = r.choice((4, 5, 6, 7))
    with k.wall(a, b):
        board(k, (u, z, out), (n * h * .8, 0, 0), (0, h, 0), LETTERS, r.choice((2, 7, 4, 2)) if which is None else which, (n, 1), .07)


def drapeau(k, a, b, u, z, r, h=1.3):
    """A sign held out from a wall on two short arms, read from both sides."""
    with k.wall(a, b):
        board(k, (u, z, .75), (0, 0, -.42), (0, h, 0), LETTERS, 8 + r.choice((2, 7, 4)), (1, 3), .1, True)
        for y in (z + .12, z + h - .12):
            k.box(u - .1, u, y - .025, y + .025, -.05, .4, TRIM)
            less(k, 0, 1)


def toit(k, q, z, r, glass=True):
    """What is on a small roof, all square to it: a long skylight in its frame, a box of plant with its slats, a duct."""
    x0, x1, y0, y1 = q
    if not k.near or x1 - x0 < 2 or y1 - y0 < 2:
        return
    v = x1 - x0 > y1 - y0
    l, w = max(x1 - x0, y1 - y0), min(x1 - x0, y1 - y0)
    P = lambda a0, a1, u0, u1: (x0 + a0, x0 + a1, y0 + u0, y0 + u1) if v else (x0 + u0, x0 + u1, y0 + a0, y0 + a1)
    e = r.random() < .5
    F = lambda a0, a1: (a0, a1) if e else (l - a1, l - a0)
    if glass:
        a = P(*F(.08 * l, .56 * l), .28 * w, .72 * w)
        plaque(k, rect(*a), z, z + .42, HULL, WATER, .12)
        for i in range(1, 4):
            t = lerp(a[0], a[1], i / 4) if v else lerp(a[2], a[3], i / 4)
            stand(k, *((t - .04, t + .04, a[2] - .02, a[3] + .02) if v else (a[0] - .02, a[1] + .02, t - .04, t + .04)), z + .1, z + .52, TRIM)
    b = P(*F(.66 * l, .9 * l), .16 * w, .56 * w)
    stand(k, *b, z, z + 1.0, MACHINE, TRIM)
    for i in range(4):
        t = lerp(b[2], b[3], (i + .5) / 4)
        stand(k, b[0] + .1, b[1] - .1, t - .05, t + .05, z + 1.0, z + 1.12, HULL)
    c = P(*F(.62 * l, .94 * l), .70 * w, .80 * w)
    stand(k, *c, z, z + .38, PLATES)


def plateau(k, o, z0, z1, mat=STONE, rim=.5, e=.16, sunk=.4, under=TRIM):
    """The lid of a building: a thick planed slab, its roof a step under its rim."""
    with kept(k):
        if k.far or not k.near:
            hull(k, [at_z(o, z0), at_z(o, z1)], mat, ROOF, under)
            if k.far:
                less(k, -2)
            return
        i = grown(o, -rim)
        hull(k, [at_z(o, z0), at_z(o, z1 - e), at_z(grown(o, -e), z1), at_z(i, z1), at_z(i, z1 - sunk)], [mat, mat, mat, TRIM], ROOF, under)


def echoppe(k, x0, x1, d, z, h, r, up=0.0, mat=STONE, both=True, blade=(True, True), out=1.5):
    """A shop between two blades of steel, its fronts at y = 0 and y = d: a dark room set back, a thick lid over it, a canopy, a small
    name; up: a lesser storey on it, behind a terrace."""
    a, b, f = x0 + .22, x1 - .22, 1.0
    with kept(k):
        stand(k, a, b, f, d - (f if both else 0), z, z + h - .9, TRIM)
        less(k, 0)
    plateau(k, rect(a, b, 0, d), z + h - 1.25, z + h, mat)
    for i, (x, on) in enumerate(((x0, blade[0]), (x1, blade[1]))):
        if on and not k.far:
            t = z + h + (up * .5 if up else .55)
            flanc(k, x - .2, x + .2, [(-.55, z), (d + .55, z), (d + .55, t - 1.3), (d + .1, t), (-.1, t), (-.55, t - 1.3)], PLATES if mat == STONE else STONE)
    sidez = [((a, f), (b, f), (a, 0), (b, 0))] + ([((b, d - f), (a, d - f), (b, d), (a, d))] if both else [])
    for p, q, p0, q0 in sidez:
        vitrine(k, p, q, z, h - 1.25, r)
        if k.far:
            continue
        auvent(k, p0, q0, z + h - 1.3, out, .40)
        if k.near:
            l = b - a
            nom_(k, p0, q0, r.uniform(.4, max(.5, l - 3.4)), z + h - .78, .46, r, out=.12)
            if r.random() < .5:
                drapeau(k, p0, q0, l - .3 if r.random() < .5 else .5, z + h - 3.0, r)
    if up:
        y0, y1, g, t = 2.6, d - (2.6 if both else .4), z + h - (.4 if k.near else 0), z + h + up
        with kept(k):
            stand(k, a + .3, b - .3, y0, y1, g, t - .5, PLATES)
        plateau(k, rect(a - .1, b + .1, y0 - .7, y1 + (.7 if both else .2)), t - .55, t, mat, .4, .12, .25)
        for p, q in [((a + .7, y0), (b - .7, y0))] + ([((b - .7, y1), (a + .7, y1))] if both else []):
            if k.far:
                continue
            with k.wall(p, q):
                l = math.dist(p, q)
                with kept(k):
                    sheet(k, (0, g + .75, .1), (l, 0, 0), (0, up - 1.7, 0), STALL, HALL + r.randrange(4), (l, up - 1.7))
                for i in range(max(2, round(l / 1.1)) + 1 if k.near else 0):
                    x = l * i / max(2, round(l / 1.1))
                    k.box(x - .05, x + .05, g + .4, t - .5, -.05, .34, TRIM)
                    less(k, 0, 2, 4)
        if k.near:
            garde(k, [(a + .1, .55), (b - .1, .55)], z + h)
            if both:
                garde(k, [(b - .1, d - .55), (a + .1, d - .55)], z + h)
        toit(k, (a + .7, b - .7, y0 + .2, y1 - .2), t - .25, r)
    else:
        toit(k, (a + 1, b - 1, 1.2, d - 1.2), z + h - .4, r)


def mat_(k, x, y, z, h, turn=0.0, which=WARM):
    """A tall lamp: a planed post, a thin blade held out of it with the light under."""
    with one(k), k.at(x, y, z, turn):
        if not k.near:
            stand(k, -.12, .12, -.12, .12, 0, h, TRIM)
            stand(k, -.2, .2, -1.9, .3, h - .25, h - .05, HULL)
            return
        hull(k, [at_z(square(0, 0, .5), 0), at_z(square(0, 0, .5), .5), at_z(square(0, 0, .2), .62), at_z(square(0, 0, .14), h)], [STONE, STONE, TRIM], TRIM)
        less(k, -2)
        k.put([(-.22, -2.1, h - .12), (.22, -2.1, h - .12), (.22, .4, h - .3), (-.22, .4, h - .3), (-.22, -2.1, h - .06), (.22, -2.1, h - .06), (.22, .4, h - .02), (-.22, .4, h - .02)],
              [((0, 3, 2, 1), TRIM, 0, None), ((4, 5, 6, 7), HULL, 0, None), ((0, 1, 5, 4), HULL, 0, None), ((1, 2, 6, 5), HULL, 0, None), ((2, 3, 7, 6), HULL, 0, None), ((3, 0, 4, 7), HULL, 0, None)])
        tube(k, (0, -1.95, h - .19), (0, -.5, h - .31), .05, which)


def banc(k, x, y, z, turn, l=3.6):
    """A bench: that of the squares of steel, whole or not at all."""
    with one(k):
        if k.near:
            return seat(k, x, y, z, turn, l)
        with k.at(x, y, z, turn):
            stand(k, -l / 2, l / 2, -.3, .3, 0, .46, STONE)


def tablee(k, x, y, z, r, n=3, big=False):
    """A square table on one foot, its stools with a low back; now and then a square shade of steel over it."""
    if not k.near:
        if big:
            with one(k):
                stand(k, x - 1.45, x + 1.45, y - 1.45, y + 1.45, z + 2.5, z + 2.62, HULL)
        return
    with one(k), k.at(x, y, z, r.choice((0, 0, PI / 4))):
        plaque(k, square(0, 0, .8), .70, .75, HULL, None, .02, False)
        stand(k, -.05, .05, -.05, .05, 0, .7, TRIM)
        stand(k, -.25, .25, -.25, .25, 0, .04, TRIM)
        for i in r.sample(range(4), n):
            with k.at(0, 0, 0, i * PI / 2):
                stand(k, -.2, .2, -.95, -.55, .36, .44, PLATES)
                k.box(-.2, .2, -.98, -.93, .44, .8, PLATES)
                stand(k, -.04, .04, -.79, -.71, 0, .38, TRIM)
    if big:
        with one(k):
            s = 1.45
            hull(k, [at_z(square(x, y, .3), z + 2.42), at_z(square(x, y, 2 * s), z + 2.62), at_z(square(x, y, 2 * s), z + 2.67), at_z(square(x, y, .1), z + 2.86)], [TRIM, HULL, STONE], STONE)
            stand(k, x - .04, x + .04, y - .04, y + .04, z + .7, z + 2.5, TRIM)


def lignes(k, u0, u1, z0, z1, out, r, n=6, mat=HULL):
    """Lines of an invented writing in relief on a wall: bars of uneven lengths, in rows."""
    if not k.near:
        return
    with one(k):
        for i in range(n):
            y, u = lerp(z1, z0, (i + .5) / n), u0
            t = (z1 - z0) / n * .22
            while u < u1 - .1 * (u1 - u0):
                w = min(r.uniform(.12, .42) * (u1 - u0), u1 - u)
                k.box(u, u + w, y - t, y + t, out - .05, out + .035, mat)
                less(k, 0, 2)
                u += w + .05 * (u1 - u0)


def gens(k, places, z, r):
    """People, each looking somewhere."""
    if k.far:
        return
    for x, y in places if k.near else ():
        someone(k, x, y, z, r.uniform(0, TAU), r)


def gradins(k, w, n, tread, rise=.16, d=None, mat=STONE, top=DECK):
    """The body of a monument's place: square steps that rise from all four sides. Its height, half its last width."""
    m = k.by(n, max(1, n // 3), 1)
    d = d or w
    rings = []
    for i in range(m):
        e = tread * n * i / m
        o = rect(-w + e, w - e, -d + e, d - e)
        rings += [(o, rise * n * i / m), (o, rise * n * (i + 1) / m)]
    with k.heap("body"):
        k.loft(rings, [mat] * (2 * m - 1), top, TRIM)
    return rise * n, w - tread * n * (m - 1) / m


# ---- Shops ----

def boutiques1(k, p, s):
    """A lane of shops one walks through: two rows of small shops of one storey or two between blades of steel, their goods behind panes on
    the lane and outside alike, frames of steel that stand astride the lane one after the other, a way across in the middle."""
    k.scale = .1
    r = random.Random(s * 7 + 122)
    rows = [[(7.4, 5.2, 0), (6.2, 4.7, 3.7), (8.6, 5.6, 0), (6.3, 4.8, 0)], [(6.0, 4.8, 0), (8.8, 5.4, 4.0), (6.4, 4.6, 0), (7.3, 5.2, 3.6)],
            [(8.2, 5.0, 3.8), (6.1, 4.6, 0), (7.0, 5.3, 0), (7.2, 4.9, 3.9)], [(6.6, 5.4, 0), (7.2, 4.8, 0), (6.0, 5.0, 4.2), (8.7, 4.7, 0)]]
    d, lane, foot = 14.0, 5.8, .15
    # (Each block: where its row begins, which way it runs.)
    at_ = [(-lane, 4.5, PI / 2), (-lane, -33, PI / 2), (lane, -4.5, -PI / 2), (lane, 33, -PI / 2)]
    P = lambda: k.prism(rect(-.55, 29.05, -.95, d + .95), 0, foot, STONE, DECK, TRIM)
    with k.heap("body"), k.at(*at_[0][:2], 0, at_[0][2]):
        P()
    with laid(k):
        for x, y, t in at_[1:]:
            with kept(k), k.at(x, y, 0, t):
                P()
        for q, (x, y, t) in enumerate(at_):
            with k.at(x, y, 0, t):
                u = 0.0
                if k.far:
                    # (The heights of the row stay, two and two.)
                    for a, b in ((0, 2), (2, 4)):
                        l = sum(c[0] for c in rows[q][a:b])
                        with kept(k):
                            stand(k, u, u + l, 0, d, foot, 5.2, PLATES if (a + q) % 2 else STONE, ROOF)
                        for w, h, up in rows[q][a:b]:
                            if up:
                                with kept(k):
                                    stand(k, u + .5, u + w - .5, 2, d - 2, 5.2, 5 + up, STONE, ROOF)
                            u += w
                    vitrine(k, (0, -.1), (28.5, -.1), .3, 2.6, r)
                    vitrine(k, (28.5, d + .1), (0, d + .1), .3, 2.6, r)
                    continue
                for i, (w, h, up) in enumerate(rows[q]):
                    echoppe(k, u, u + w, d, foot, h, r, up, STONE if (i + q) % 2 else PLATES, True, (True, i == 3))
                    u += w
                # At both ends of the row a last window, turned on the walks that cross.
                for a, b in (((-.2, d - 2.6), (-.2, 2.6)), ((28.7, 2.6), (28.7, d - 2.6))):
                    vitrine(k, a, b, foot, 3.2, r, None, False)
                    auvent(k, a, b, foot + 3.25, 1.3, .4)
                    if k.near:
                        nom_(k, a, b, .4, foot + 3.95, .6, r, out=.12)
        if k.far:
            return
        # The frames astride the lane, a thread of light under each.
        for i, y in enumerate((-30, -22.5, -15, -7.5, 7.5, 15, 22.5, 30)):
            t = 6.9 + .5 * (i % 2)
            with kept(k):
                for e in (-1, 1):
                    k.put([(e * a, y + b, z) for z, a0, a1 in ((0, 3.86, 4.22), (t, 3.76, 4.06)) for a, b in ((a0, -.2), (a1, -.2), (a1, .2), (a0, .2))], [((0, 3, 2, 1), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None)] + [((j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j), HULL if j % 2 else TRIM, 0, None) for j in range(4)])
                k.box(-4.5, 4.5, y - .23, y + .23, t, t + .55, STONE)
            if k.near:
                tube(k, (-3.6, y, t - .05), (3.6, y, t - .05), .025, WARM)
        for x in (-3.0, -1.0, 1.0, 3.0):
            for y0, y1 in ((-31, -6.5), (6.5, 31)):
                k.box(x - .09, x + .09, y0, y1, 7.95, 8.2, TRIM)
        # In the way across and on the two outer walks: lamps, benches, tables.
        for i, (x, y, t) in enumerate(((-26.5, -26, PI / 2), (-26.5, 10, PI / 2), (26.5, 26, -PI / 2), (26.5, -10, -PI / 2))):
            mat_(k, x, y, 0, 7.2, t)
            for e in (-4, 4):
                banc(k, x + .2 * (1 if x > 0 else -1), y + e, 0, PI / 2)
        for i, (x, y) in enumerate(((-24, -14), (-24.6, -18), (-27.6, -16.2), (24.2, 14), (24.8, 18.2), (27.8, 16), (-24.4, 22), (24.4, -22.5))):
            tablee(k, x, y, 0, r, 3, i % 3 == 0)
        gens(k, [(-1.5, -27), (-.7, -26.6), (1.8, -17), (-2.4, -11), (.4, 1.5), (3.1, 9.5), (2.4, 27), (3, 27.6), (-23.6, -14.6), (24.9, 13.6), (23, -4)], 0, r)


def etal(k, x, y, turn, l, r, z=0.0):
    """A stall of the market: a counter of stone, a wall of goods behind, a flat roof on four thin posts."""
    with k.at(x, y, z, turn):
        with kept(k):
            stand(k, -l / 2, l / 2, .55, 1.6, 0, 2.55, PLATES, TRIM)
        vitrine(k, (-l / 2 + .15, .55), (l / 2 - .15, .55), .75, 1.6, r, None, False, 9)
        if not k.near:
            stand(k, -l / 2 - .2, l / 2 + .2, -1.9, 1.9, 2.75, 2.95, STONE)
            return
        hull(k, [at_z(rect(-l / 2, l / 2, -1.1, -.45), .12), at_z(rect(-l / 2, l / 2, -1.25, -.4), .86), at_z(rect(-l / 2, l / 2, -1.25, -.4), .96)], [STONE, HULL], HULL)
        less(k, -2)
        plaque(k, rect(-l / 2 - .3, l / 2 + .3, -2.0, 1.8), 2.72, 2.95, STONE, ROOF, .08, False)
        tube(k, (-l / 2 + .2, -.8, 2.69), (l / 2 - .2, -.8, 2.69), .03, WARM)
        for a in (-l / 2, l / 2):
            for b in (-1.7, .4):
                stand(k, a - .04, a + .04, b - .04, b + .04, 0, 2.74, TRIM)
                less(k, 4)
        for i in range(3):
            # Trays on the counter.
            a = lerp(-l / 2 + .2, l / 2 - .2, i / 3)
            stand(k, a, a + l / 3 - .35, -1.15, -.55, .96, .96 + r.uniform(.08, .3), r.choice((MACHINE, HULL, TRIM)))
        if r.random() < .6:
            nom_(k, (-l / 2, -2.0), (l / 2, -2.0), .1, 2.62, .36, r, out=.1)


def boutiques2(k, p, s):
    """The market hall: five great frames of planed steel one after the other, three naves under them open on all sides, a roof of long
    tilted blades with the sky between; below, stalls in straight rows and at its corners four small shops."""
    k.scale = .1
    r = random.Random(s * 11 + 123)
    ys, foot = (-30, -15, 0, 15, 30), .15
    with k.heap("body"):
        k.prism(rect(-31.6, 31.6, -32.5, 32.5), 0, foot, STONE, DECK, TRIM)
    q = forme("lieu_portique", k.lod)["cadre"]
    with laid(k):
        with kept(k):
            if k.far:
                for x in (-29, -8.3, 8.3, 29):
                    for y in (-30, 30):
                        stand(k, x - .8, x + .8, y - .6, y + .6, 0, 10.4, STONE)
                for y in (-30, 0, 30):
                    k.box(-29.5, 29.5, y - .6, y + .6, 10.4, 12.4, STONE)
                for x in (-22, -9, 9, 22):
                    k.box(x - 5, x + 5, -32, 32, 12.5, 13.0, PLATES, ROOF)
                    less(k, 0)
                return [stand(k, x - 3, x + 3, -26, 26, foot, 3, PLATES) for x in (-19, 19)]
            for y in ys:
                with k.at(0, y, foot):
                    pose(k, q, True)
        # The roof: blades that lean all one way on each side of the great nave, over it flat ones closer together.
        n = k.by(11, 6, 0)
        for e in (-1, 1):
            for i in range(n):
                x = lerp(9.6, 25.6, i / (n - 1))
                w = 1.7 * 11 / n * .55
                v = [(e * (x + a), y, 13.35 + c) for y in (-33, 33) for a, c in ((-w, -.62), (w, .55), (w, .67), (-w, -.5))]
                k.put(v, [((0, 1, 5, 4), TRIM, 0, None), ((1, 2, 6, 5), HULL, 0, None), ((2, 3, 7, 6), STONE, 0, None), ((3, 0, 4, 7), STONE, 0, None), ((3, 2, 1, 0), HULL, 0, None), ((4, 5, 6, 7), HULL, 0, None)])
        for i in range(k.by(9, 5, 0)):
            x = lerp(-6.4, 6.4, i / (k.by(9, 5, 2) - 1))
            k.box(x - .5, x + .5, -31.5, 31.5, 12.75, 12.95, PLATES)
        for x in (-30.0, -8.3, 8.3, 30.0):
            # What ties the frames.
            k.box(x - .16, x + .16, -30, 30, 9.0, 9.6, TRIM)
            if k.near:
                tube(k, (x, -29, 8.96), (x, 29, 8.96), .03, WARM)
        # Four shops at the corners, facing out and in.
        for x, y, t in ((-27.4, -29.2, 0), (15.6, -29.2, 0), (27.4, 29.2, PI), (-15.6, 29.2, PI)):
            with k.at(x, y, 0, t):
                echoppe(k, 0, 11.8, 9.0, foot, 4.4, r, 0, STONE, True, out=1.2)
        for x in (-18.2, 18.2):
            for i, y in enumerate((-13.5, -8.2, -2.7, 2.7, 8.2, 13.5)):
                etal(k, x + 4.1, y, PI / 2, 4.2, r, foot)
                etal(k, x - 4.1, y, -PI / 2, 4.2, r, foot)
        if not k.near:
            return
        for y in (-22, -7.5, 7.5, 22):
            banc(k, 0, y, foot, PI / 2, 4.4)
            plaque(k, square(0, y + 3.6, 1.1), foot, foot + .5, PLATES)
        for i, (x, y) in enumerate(((-18.2, 18.2), (-15.4, 18.6), (18.2, -18.2), (21.2, -18), (15.3, -18.4))):
            tablee(k, x, y, foot, r, 3)
        gens(k, [(-3, -28), (2.4, -18), (3.1, -17.6), (-2, -3), (3.6, 4), (-3.4, 12), (1.8, 27), (-18, 0), (-17.6, -9), (18.4, 5), (17.9, 11), (18.6, -4), (11.4, -7), (-11.2, 8)], foot, r)


def pavillon(k, q, z, h, r, faces=(0, 1, 2, 3), mat=STONE, over=.9, lit=None, out=1.6, names=True):
    """A pavilion that stands alone: a dark room, piers at its corners, a thick lid that reaches out over panes."""
    x0, x1, y0, y1 = q
    with kept(k):
        stand(k, x0, x1, y0, y1, z, z + h - .9, TRIM)
        less(k, 0)
    c = rect(*q)
    plateau(k, grown(c, over), z + h - 1.05, z + h, mat, .7)
    for j in range(4):
        a, b = c[j], c[(j + 1) % 4]
        l = math.dist(a, b)
        if not k.far:
            # (A pier at each corner, planed.)
            x, y = a
            plaque(k, square(x, y, .95), z, z + h - 1.05, PLATES if mat == STONE else STONE, None, .02)
        u, v = [(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for t in (.7 / l, 1 - .7 / l)]
        if j not in faces:
            if not k.near and not k.far:
                with k.wall(u, v):
                    k.box(0, l - 1.4, z, z + h - 1.1, -.05, .16, STONE)
                    less(k, 0, 2, 4)
            if k.near:
                with k.wall(u, v):
                    n = max(2, round((l - 1.4) / 1.6))
                    for i in range(n):
                        w = (l - 1.4) / n
                        k.box(w * i + .04, w * (i + 1) - .04, z, z + h - 1.1, -.05, .16 + .07 * (i % 2), STONE)
                        less(k, 0, 2, 4)
            continue
        vitrine(k, u, v, z, h - 1.05, r, lit)
        if k.near and names and j == faces[0]:
            nom_(k, *[(p + (0, over, 0, -over)[j], w + (-over, 0, over, 0)[j]) for p, w in (u, v)], .6, z + h - .74, .44, r, out=.1)


def boutiques3(k, p, s):
    """A court of pavilions, each of its own size: a long house one climbs on by a broad stair, with a terrace and a room above it and at its
    corner a tall split blade; a low hall under one great planed roof; two small ones; between them tables in the open."""
    k.scale = .1
    r = random.Random(s * 13 + 124)
    foot = .15
    A, B, C, D = (-31, -7, 12, 30), (10, 29, 13.5, 24.5), (15.5, 29, -28.5, -11.5), (-29.5, -15.5, -28, -16)
    with k.heap("body"):
        k.prism(rect(-33.2, -4.6, 6.2, 32.4), 0, foot, STONE, DECK, TRIM)
    with laid(k):
        for o in ((6.2, 32.8, 9.7, 28.3), (13, 31.5, -31, -9), (-32, -13, -30.5, -13.5)):
            with kept(k):
                k.prism(rect(*o), 0, foot, STONE, DECK, TRIM)
        roof = forme("lieu_toit", k.lod)["toit"]
        if k.far:
            with kept(k):
                stand(k, *A, foot, 5.2, STONE, ROOF)
                stand(k, -30.4, -16, 17, 29.4, 5.2, 9.8, PLATES, ROOF)
                stand(k, -33, -31.2, 24, 31, foot, 17.5, STONE)
                stand(k, *B, foot, 4.6, PLATES, ROOF)
                hull(k, [at_z(rect(6.5, 32.5, 10, 28), 5.4), at_z(rect(10.5, 28.5, 18.8, 21.8), 7.8)], STONE, STONE)
                stand(k, *C, foot, 8.8, PLATES, ROOF)
                stand(k, *D, foot, 5, STONE, ROOF)
            for a, b in (((-31, 11.9), (-7, 11.9)), ((10, 13.4), (29, 13.4)), ((15.4, -11.5), (15.4, -28.5)), ((-15.4, -28), (-15.4, -16))):
                vitrine(k, a, b, foot, 3, r)
            return
        # The long house, its terrace, the room on it.
        pavillon(k, A, foot, 5.05, r, (1, 2, 3, 0), STONE, .9)
        pavillon(k, (-29.6, -17.5, 17.5, 28.8), 4.8 if k.near else 5.2, 5.0, r, (1, 0), PLATES, .8, HALL + 1, names=False)
        toit(k, (-28.6, -18.5, 18.5, 27.8), 9.45, r)
        # Its stair: up along the court to the terrace, cheeks as thick as walls.
        z = 5.2
        with k.at(-8.6, 6.8, 0, PI / 2):
            marches(k, 0, 3.6, 0, 10.4, foot, z - .06, 30, STONE, WARM)
            for x in (-.35, 3.6):
                flanc(k, x, x + .35, [(-.5, foot), (11.0, foot), (11.0, z + .15), (10.4, z + .15), (-.5, foot + .6)], PLATES)
                if k.near:
                    for i in range(6):
                        t = i / 5
                        k.box(x + .14, x + .2, lerp(-.2, 10.3, t), lerp(-.2, 10.3, t) + .06, lerp(foot + .6, z, t), lerp(foot + 1.4, z + 1.1, t), TRIM)
                        less(k, 0, 1)
                    k.bar((x + .17, -.3, foot + 1.42), (x + .17, 10.5, z + 1.16), .1, .07, HULL)
        stand(k, -23.0, -19.0, 7.1, 11.3, z - .55, z, STONE, DECK)
        for x in (-22.6, -19.6):
            stand(k, x, x + .3, 7.4, 7.7, foot, z - .5, TRIM)
        if k.near:
            garde(k, [(-19.0, 11.0), (-6.4, 11.4), (-6.4, 30.6), (-16.6, 30.6)], z)
            garde(k, [(-31.6, 11.4), (-23.0, 11.4), (-23.0, 7.2), (-19.2, 7.2)], z)
            for i, (x, y) in enumerate(((-10, 15), (-13, 18.4), (-9.6, 21.8), (-13, 25.4), (-9.8, 28), (-26, 14.4), (-21.4, 14.6))):
                tablee(k, x, y, z - .4, r, 3, i in (0, 2, 5))
        # The split blade at its corner, a thread of light in the split.
        for x0, x1, t in ((-33.0, -32.3, 17.8), (-31.95, -31.25, 15.6)):
            with kept(k):
                flanc(k, x0, x1, [(23.4, foot), (31.8, foot), (30.6, t - 1.4), (25.6, t)], STONE if x0 < -32.5 else PLATES)
        tube(k, (-32.12, 24.6, 5.4), (-32.12, 25.9, 15.0), k.by(.09, .16, .2), WARM)
        # The low hall and its roof.
        x0, x1, y0, y1 = B
        with kept(k):
            stand(k, x0, x1, y0, y1, foot, 4.7, TRIM)
            with k.at((x0 + x1) / 2, (y0 + y1) / 2, 4.4):
                pose(k, roof, True)
        for a, b in ((rect(*B)[j], rect(*B)[(j + 1) % 4]) for j in range(4)):
            vitrine(k, a, b, foot, 4.2, r)
        if k.near:
            stand(k, 12.2, 26.8, 19.65, 20.95, 6.9, 7.55, WATER)
            for x in (7.4, 31.6):
                for y in (10.9, 27.1):
                    plaque(k, square(x, y, .42), foot, 5.45, TRIM)
        # The narrow house, two storeys.
        pavillon(k, C, foot, 4.6, r, (3, 1, 2), PLATES, .7)
        pavillon(k, (16.6, 27.9, -27.4, -15.6), 4.35 if k.near else 4.75, 4.3, r, (3, 2), STONE, .7, HALL + 2, names=False)
        toit(k, (17.6, 26.9, -26.4, -16.6), 8.25, r)
        pavillon(k, D, foot, 4.7, r, (1, 2, 0), STONE, 1.1)
        toit(k, (-28.6, -16.4, -27, -17), 4.45, r)
        if k.near:
            garde(k, [(15.2, -15.2), (15.2, -11.3), (29.3, -11.3), (29.3, -15.2)], 4.75)
            tablee(k, 19, -13.4, 4.35, r, 3)
            tablee(k, 25, -13.4, 4.35, r, 2)
        # The court.
        for i, (x, y) in enumerate(((-9.5, -20), (-6, -22.6), (-6.4, -17.4), (-2.6, -20.2), (6.4, -14.5), (9.8, -17.4), (6.2, -21.4), (9.6, -24.4), (1.8, 13.2), (3.6, 17.2), (1.6, 21.2), (-10, -26))):
            tablee(k, x, y, 0, r, 2 + i % 2, i % 3 == 0)
        for x, y, t in ((-2, 3.2, 0), (4, 3.2, 0), (-2, -6.8, PI), (4, -6.8, PI)):
            banc(k, x, y, 0, t)
        # In the midst a low square of stone, black water in it.
        plaque(k, rect(-4.6, 6.6, -4.2, .6), 0, .42, STONE, STONE, .06)
        sheet_ = [(-4.2, -3.8, .53), (6.2, -3.8, .53), (6.2, .2, .53), (-4.2, .2, .53)]
        raw(k, sheet_, [((0, 1, 2, 3), WATER, 0, None)])
        for q_ in ((-4.6, 6.6, -4.2, -3.8), (-4.6, 6.6, .2, .6), (-4.6, -4.2, -3.8, .2), (6.2, 6.6, -3.8, .2)):
            stand(k, *q_, .42, .62, HULL)
        for x, y, t in ((-12.6, -9.5, .75 * PI), (11.2, 6.5, -PI / 4)):
            mat_(k, x, y, 0, 7.6, t)
        gens(k, [(-9, 2), (-8.4, 2.5), (0, 8), (9, -2), (9.7, -1.4), (-5, -11), (13, -20), (-12, -10), (2, -30), (-20, 4), (31, 2), (-5.4, -20), (6.9, -13.2), (4.6, 26)], 0, r)


# ---- Places with a monument ----

def monument1(k, p, s):
    """The needle: a square shaft that turns by an eighth as it climbs and ends in one bright slant, round its foot a jacket of four thicker
    plates cut each at its own height; it stands on square steps, four engraved slabs at the corners."""
    k.scale = .1
    r = random.Random(s * 17 + 125)
    h, w = gradins(k, 25, 9, .62)
    q = forme("lieu_aiguille", min(k.lod, 1)) if not k.far else None
    with laid(k):
        with kept(k):
            if k.far:
                with k.at(0, 0, h):
                    a, b = square(0, 0, 13.4), square(0, 0, 11.4)
                    hull(k, [at_z(a, 0), at_z(b, 12)], PLATES, TRIM)
                    c = [(5.2, -5.2), (5.2, 5.2), (-5.2, 5.2), (-5.2, -5.2)]
                    d = [(2.35, 0), (0, 2.35), (-2.35, 0), (0, -2.35)]
                    v = [(*o, 1) for o in c] + [(d[0][0], 0, 64.7), (0, d[1][1], 65.6), (d[2][0], 0, 66.6), (0, d[3][1], 65.6)]
                    # (Eight long triangles from the square to the one that is turned.)
                    k.put(v, [((j, (j + 1) % 4, 4 + j), STONE, 0, None) for j in range(4)] + [(((j + 1) % 4, 4 + (j + 1) % 4, 4 + j), STONE, 0, None) for j in range(4)] + [((4, 5, 6, 7), HULL, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])
                for x in (-14.4, 14.4):
                    for y in (-14.4, 14.4):
                        stand(k, x - 1.6, x + 1.6, y - 1.6, y + 1.6, h, h + 4.4, STONE)
                return
            with k.at(0, 0, h - 1):
                pose(k, q["fut"])
                pose(k, q["jaquette"])
            plaque(k, rect(-8.4, 8.4, -8.4, 8.4), h, h + .5, STONE, DECK, .1)
            # The light: a thread at the bottom of the long slots, two of the four.
            for t in (0, PI):
                with k.at(0, 0, h - 1, t):
                    tube(k, (0, -3.32, 10), (0, -3.32, 51), k.by(.09, .2, .3), FLOOD)
        for t in range(4):
            with k.at(0, 0, 0, t * PI / 2):
                # A slab with its lines at each corner, a low wall of black water before it.
                x, y = 14.2, -14.2
                with kept(k):
                    flanc(k, x - 1.7, x + 1.7, [(y - .55, h), (y + .75, h), (y + .45, h + 4.6), (y - .1, h + 5.1)], STONE)
                if k.near:
                    # (Its lines, leaning as it leans.)
                    for i in range(9):
                        z = h + 4.2 - .38 * i
                        yy = y - .55 + .45 * (z - h) / 5.1
                        u = x - 1.35
                        while u < x + 1.1:
                            l = min(r.uniform(.25, 1.0), x + 1.35 - u)
                            k.box(u, u + l, yy - .035, yy + .05, z, z + .13, HULL)
                            less(k, 0, 4)
                            u += l + .14
                    tube(k, (x - 1.6, y - .72, h + .05), (x + 1.6, y - .72, h + .05), .03, WARM)
                    # On the axis: a plate of steel let into the steps, a rail on either side of it.
                    for e in (-1, 1):
                        a, b = (e * 3.4, -25.2), (e * 3.4, -18.6)
                        for m in range(4):
                            f = m / 3
                            yy, zz = lerp(a[1], b[1], f), lerp(0, h, min(1, f * 1.1))
                            stand(k, a[0] - .03, a[0] + .03, yy - .03, yy + .03, zz, zz + 1.0, TRIM)
                            less(k, 4)
                        k.bar((a[0], a[1], 1.0), (a[0], b[1], h + 1.0), .08, .07, HULL)
                    banc(k, 9.6, -13.6, h, 0, 3.4)
                    banc(k, -9.6, -13.6, h, 0, 3.4)
                    for x in (-6, 0, 6):
                        # Writing on the foot of the needle itself, and joints.
                        stand(k, x - 1.6, x + 1.6, -8.62, -8.38, h, h + .22, HULL)
                mat_(k, 21.8, -31.5, 0, 9.0, .25 * PI)
                banc(k, 12, -31, 0, 0, 4.4)
                banc(k, -12, -31, 0, 0, 4.4)
        gens(k, [(-3, -22 + 6), (0, -28), (.8, -28.3), (12, 12), (-18, 3), (-29, -9), (30, 14), (6, 31), (6.8, 31.4), (17.5, -8)][1:3] + [(-29, -9), (30, 14), (6, 31), (6.8, 31.4)], 0, r)
        gens(k, [(-3, -11.4), (10, 11.5), (-13, 4), (15, -6), (15.7, -5.6)], h, r)


def monument2(k, p, s):
    """The two squares: a colossal gate of two set squares of steel let one into the other, the pale arm held in a notch of the dark pier and
    coming out beyond it; under it one crosses on a broad way of stone between low walls."""
    k.scale = .1
    r = random.Random(s * 19 + 126)
    foot = .32
    with k.heap("body"):
        o = rect(-36, 36, -15, 15)
        k.loft([(o, 0), (o, .16), (grown(o, -.7), .16), (grown(o, -.7), foot)] if k.near else [(o, 0), (o, foot)], STONE, DECK, TRIM)
    with laid(k):
        with kept(k):
            if k.far:
                hull(k, [at_z(rect(-29, -15.5, -6.4, 6.4), 0), at_z(rect(-22.6, -12.6, -4.4, 4.4), 53)], STONE)
                k.box(-22, 33.5, -4.5, 4.5, 40, 52.9, STONE)
                hull(k, [at_z(rect(14.6, 29.4, -9.6, 9.6), 0), at_z(rect(18, 26.6, -6.6, 6.6), 56.5)], PLATES)
            else:
                q = forme("lieu_equerres", k.lod)
                with k.at(0, 0, foot):
                    pose(k, q["claire"], True)
                    pose(k, q["sombre"], True)
            # The light: lines along the bottom of the coffers over the way, one up each cheek of the pier.
            for x in (-6, 5.6) if not k.far else (0,):
                for y in (-2.2, 2.2):
                    sheet(k, (x - 4.4, y + .12, foot + 40.95), (8.8, 0, 0), (0, -.24 * k.by(1, 1.5, 4), 0), TUBE, WARM, (1, 1))
            for e in (0, PI):
                with k.at(0, 0, 0, e):
                    m = 1 if e == 0 else -1
                    tube(k, (m * 21.5, -8.88, 5), (m * 21.5, -7.12, 41.5), k.by(.08, .18, .5), FLOOD)
        # Joints of its plates, a hair proud: at the same heights all round the pale pier.
        if k.far:
            return
        for z in (10.5, 21, 31.5) if k.near else ():
            t = z / 53
            q_ = rect(-29 + 6.4 * t - .05, -15.5 + 2.3 * z / 39.5 + .05, -6.4 + 2 * t - .05, 6.4 - 2 * t + .05)
            for a, b in zip(q_, q_[1:] + q_[:1]):
                with k.wall(a, b):
                    k.box(0, math.dist(a, b), foot + z, foot + z + .16, -.1, .03, TRIM)
                    less(k, 0)
        # A door in the foot of each pier, facing the way, and the lines of the dead language beside it.
        for (a, b), mm in ((((-15.25, 1.4), (-15.25, -1.4)), 1), (((14.35, -1.4), (14.35, 1.4)), -1)):
            a, b = (b, a) if mm > 0 else (b, a)
            with k.wall(a, b):
                k.box(-.5, 3.3, foot, foot + 4.1, -.8, .55, STONE if mm < 0 else PLATES)
                less(k, 0)
                sheet(k, (.2, foot + .1, .66), (2.4, 0, 0), (0, 2.9, 0), STALL, HALL, (2.4, 2.9))
                if k.near:
                    k.box(-.62, 3.42, foot + 3.2, foot + 3.45, .4, 1.5, HULL)
                    for u in (.1, 1.37, 2.6):
                        k.box(u, u + .08, foot, foot + 3.1, .5, .82, TRIM)
                        less(k, 0, 2, 4)
        # Plinths round the two feet, on which one sits.
        for x0, x1, d in ((-31.2, -16.6, 8.4), (15.8, 31.4, 11.6)):
            for e in (-1, 1):
                y0, y1 = sorted((e * d, e * (d + 1.0)))
                plaque(k, rect(x0, x1, y0, y1), foot, foot + .5, PLATES, HULL if k.near else None, .06)
                if k.near:
                    tube(k, (x0 + .2, e * (d + 1.06), foot + .07), (x1 - .2, e * (d + 1.06), foot + .07), .025, WARM)
        for e in (-1, 1):
            for x in (-9.5, 9.0):
                # Low slabs along the way, engraved.
                with k.at(x, e * 21.5, 0, 0 if e < 0 else PI):
                    with kept(k):
                        flanc(k, -2.6, 2.6, [(-.7, 0), (.7, 0), (.7, 1.5), (-.1, 1.5)], STONE)
                    if k.near:
                        for i in range(5):
                            z = 1.28 - .22 * i
                            y, u = -.7 + .4 * z, -2.3
                            while u < 1.9:
                                l = min(r.uniform(.3, 1.3), 2.3 - u)
                                k.box(u, u + l, y - .035, y + .05, z, z + .09, HULL)
                                less(k, 0, 4)
                                u += l + .16
            for x in (-20, 0, 20):
                banc(k, x, e * 24.5, 0, 0, 4.4)
            for x in (-31, 31):
                mat_(k, x, e * 22, 0, 9.5, PI if e < 0 else 0)
        gens(k, [(-3, -3), (2, 2.5), (2.8, 2.7), (-7, 7), (6, -9), (0, 11.5)], foot, r)
        gens(k, [(-4, -19), (12, -26), (-22, 19), (3, 20), (3.8, 20.5), (34, -18)], 0, r)


def monument3(k, p, s):
    """The stairs of water: five square basins of black water one over the other toward a corner, thin sheets of it falling from lip to lip,
    and at their head a tall split slab with water down its cleft; one crosses the lowest dry-shod on slabs."""
    k.scale = .1
    r = random.Random(s * 23 + 127)
    T = [(-39, 39, -39, 39, .42), (-19, 36, -19, 36, 2.3), (-6, 33, -6, 33, 4.9), (6, 30, 6, 30, 8.3), (15, 27, 15, 27, 12.6)]
    with k.heap("body"):
        k.prism(grown(rect(*T[0][:4]), -.4), 0, .14, STONE, TRIM, TRIM)
    with laid(k):
        for i, (x0, x1, y0, y1, t) in enumerate(T):
            o, low, rim = rect(x0, x1, y0, y1), T[i - 1][4] - .4 if i else .1, .55 if i else 1.2
            lip = .16
            if k.far:
                with kept(k):
                    if i:
                        stand(k, x0, x1, y0, y1, low, t, STONE)
                    raw(k, [(x, y, t + .12) for x, y in grown(o, -1.0)], [((0, 1, 2, 3), WATER, 0, None)])
                    if i:
                        for a, b in (((x0 - .15, y1 - 4), (x0 - .15, y0 + 2)), ((x0 + 2, y0 - .15), (x1 - 4, y0 - .15))):
                            raw(k, [(*a, low + .4), (*b, low + .4), (*b, t), (*a, t)], [((0, 1, 2, 3), WATER, 0, None)])
                continue
            with kept(k):
                e = .5 if i else 0
                g = grown(o, -rim)
                hull(k, [at_z(o, low - .1), at_z(grown(o, -e * .6), t - .5 if i else t - .06), at_z(grown(o, .12 if i else 0), t - .34 if i else t - .05), at_z(grown(o, .12 if i else 0), t - .04), at_z(grown(o, .06 if i else -.05), t), at_z(g, t), at_z(g, t - lip - .1)] if k.near else [at_z(o, low), at_z(o, t), at_z(g, t), at_z(g, t - lip - .1)], [PLATES if i % 2 else STONE, TRIM, STONE] if k.near and i else [STONE], TRIM if i and k.near else STONE, TRIM)
                less(k, -2)
            # Its water, in four pieces round the next.
            z = t - lip
            a0, a1, b0, b1 = g[0][0], g[1][0], g[0][1], g[2][1]
            if i < 4:
                n = T[i + 1]
                parts = [(a0, a1, b0, n[2]), (a0, a1, n[3], b1), (a0, n[0], n[2], n[3]), (n[1], a1, n[2], n[3])]
            else:
                parts = [(a0, a1, b0, b1)]
            for c in parts:
                if c[1] - c[0] > .2 and c[3] - c[2] > .2:
                    with kept(k):
                        raw(k, [(x, y, z) for x, y in rect(*c)], [((0, 1, 2, 3), WATER, 0, None)])
            if not i:
                continue
            # Where it falls: a lip of bright metal, the sheet of water before the wall, a thread of light behind its foot.
            l = x1 - x0
            for a, b in (((x0, lerp(y1, y0, .18)), (x0, lerp(y1, y0, .80))), ((lerp(x0, x1, .20), y0), (lerp(x0, x1, .82), y0))) + ((((x1, y0 + .3 * l), (x1, y0 + .7 * l)), ((x1 - .3 * l, y1), (x1 - .7 * l, y1))) if i in (2, 4) else ()):
                m = math.dist(a, b)
                with k.wall(a, b):
                    with kept(k):
                        w0 = T[i - 1][4] - lip + .02
                        n = k.by(4, 1, 1)
                        for q in range(n):
                            u0, u1 = m * q / n + .12, m * (q + 1) / n - .12
                            raw(k, [(u0, w0, .62), (u1, w0, .62), (u1, t - .02, .36), (u0, t - .02, .36)], [((0, 1, 2, 3), WATER, 0, None)])
                    if k.near:
                        k.box(-.1, m + .1, t - .02, t + .06, -.62, .42, HULL)
                        tube(k, (.2, T[i - 1][4] + .1, .16), (m - .2, T[i - 1][4] + .1, .16), .03, ICE)
        # At the head of it: two slabs, the cleft between them.
        top = T[4][4]
        for m, h in ((-1, 32.5), (1, 28.0)):
            with kept(k):
                lo, hi = [sorted((21 + m * a, 21 + m * b)) for a, b in ((.5, 3.9), (.5, 2.5))]
                hull(k, [at_z(rect(*lo, 18.2, 23.8), top - .5), [(x, y, h - (2.2 if abs(x - 21) > 1 else 0)) for x, y in rect(*hi, 19.4, 22.6)]], STONE if m < 0 else PLATES, HULL)
                less(k, -2)
        with kept(k):
            for y, e in ((18.9, -1), (23.1, 1)):
                yy = y + e * -.55
                c = [(20.6, y, top - .1), (21.4, y, top - .1), (21.4, yy + (-e) * .3, 27.4), (20.6, yy + (-e) * .3, 27.4)]
                raw(k, c, [((0, 1, 2, 3) if e < 0 else (3, 2, 1, 0), WATER, 0, None)])
            tube(k, (21, 21, top + .5), (21, 21, 27), k.by(.12, .2, .4), ICE)
        if k.far:
            return
        # The ways across: slabs a stride apart, on both sides of the stairs of water.
        for v in (0, 1):
            c = k.by(4.55, 9.1, 0)
            for i in range(k.by(16, 8, 0)):
                a = -29 + c * (i - 1 if k.near else i)
                l = c / 2 - .14
                q = (a - l, a + l, -30.6, -27.4)
                if v:
                    if a == -29:
                        continue
                    q = (-30.6, -27.4, a - l, a + l)
                plaque(k, rect(*q), .1, .44, STONE, DECK, .05)
                if k.near and i % 2:
                    tube(k, (q[0] + .3, q[2] - .03, .30), (q[1] - .3, q[2] - .03, .30), .02, WARM) if not v else tube(k, (q[0] - .03, q[2] + .3, .30), (q[0] - .03, q[3] - .3, .30), .02, WARM)
        if not k.near:
            return
        for x, y, t in ((-35, -10, PI / 2), (-35, 8, PI / 2), (-10, -35, 0), (8, -35, 0)):
            # Broad seats that stand in the water.
            with k.at(x, y, 0, t):
                plaque(k, rect(-3.4, 3.4, -.9, .9), .1, .62, PLATES, STONE, .06)
        for x, y, t in ((-41.6, -24, -PI / 2), (-41.6, 20, -PI / 2), (24, -41.6, 0), (-20, -41.6, 0), (41.6, 0, PI / 2), (0, 41.6, PI)):
            mat_(k, x, y, 0, 8.0, t + PI)
            banc(k, x + (4 if abs(y) > 40 else 0), y + (4 if abs(x) > 40 else 0), 0, t, 3.6)
        gens(k, [(-29, -29), (-29.6, -8), (-10, -29.2), (14, -28.8), (14.8, -29.2), (-29, 21)], .44, r)
        gens(k, [(-41, -6), (30, -42), (42, 12), (-12, 42)], 0, r)


def monument4(k, p, s):
    """The figure: someone thirty metres high in a long open coat, cut in flat planes of steel, one hand on the chest, the head raised, on a
    plain battered block; before them a court of low engraved slabs in straight rows, that one walks between."""
    k.scale = .1
    r = random.Random(s * 29 + 128)
    h, w = gradins(k, 15.5, 5, .7)
    t = 12.6
    with laid(k):
        with kept(k):
            # The block it stands on: dark, with a pale cap.
            a, b = square(0, .3, 17.5, 16.5), square(0, .3, 14.6, 13.6)
            if k.far:
                hull(k, [at_z(a, h), at_z(b, t)], PLATES, STONE)
                less(k, -2)
                o = lambda z, rx, ry: [(x * rx, y * ry + .3, z) for x, y in ((-.45, -1), (.45, -1), (1, .05), (.45, 1), (-.45, 1), (-1, .05))]
                hull(k, [o(t, 5.4, 4.3), o(t + 17.6, 3.3, 2.4), o(t + 23.6, 5.0, 2.2), o(t + 26, 1.4, 1.4)], STONE, STONE)
                less(k, -2)
                hull(k, [o(t + 26, 1.0, 1.2), o(t + 29, 1.5, 1.8), o(t + 31.4, .8, 1)], [STONE, PLATES], PLATES)
                k.bar((-4.6, .2, t + 23.2), (-5.4, .4, t + 17), 2.6, 2.6, STONE)
                k.bar((-5.2, .2, t + 17.6), (-.6, -2.4, t + 20.4), 2.2, 2.2, STONE)
                k.bar((4.6, .2, t + 23.2), (5.3, -.6, t + 11), 2.6, 2.6, STONE)
                for x in (-22, 22):
                    stand(k, x - 7, x + 7, -26, 8, 0, 1.1, PLATES)
                return
            hull(k, [at_z(a, h), at_z(square(0, .3, 15.2, 14.2), t - 1.7)], PLATES, TRIM)
            less(k, -2)
            hull(k, [at_z(square(0, .3, 14.2, 13.2), t - 1.75), at_z(square(0, .3, 14.2, 13.2), t - 1.3)], TRIM, TRIM)
            plaque(k, square(0, .3, 15.4, 14.4), t - 1.3, t, STONE, STONE, .18, False)
            q = forme("lieu_figure", k.lod)
            with k.at(0, .3, t):
                for n in ("robe", "manteau", "col", "bras", "peau", "cheveux"):
                    pose(k, q[n], True)
        # On each side of the block a great plate in a dark joint, on the front one lines of writing.
        for j in range(4):
            a_, b_ = rect(-8.75, 8.75, -7.95, 8.55), rect(-7.6, 7.6, -6.8, 7.4)
            lo = [(*a_[j], h), (*a_[(j + 1) % 4], h)]
            hi = [(*b_[(j + 1) % 4], t - 1.7), (*b_[j], t - 1.7)]
            P = lambda u, v, d=0.0: tuple(lerp(lerp(lo[0][e], lo[1][e], u), lerp(hi[1][e], hi[0][e], u), v) + d * ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[j][e] for e in range(3))
            c = [(.10, .12), (.90, .12), (.90, .90), (.10, .90)]
            v = [P(u, w_, -.05) for u, w_ in c] + [P(u, w_, .16) for u, w_ in c]
            raw(k, v, [((4, 5, 6, 7), STONE, 0, None)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), TRIM, 0, None) for i in range(4)])
            for i in range(9 if k.near and j in (0, 2) else 0):
                u, v0 = .16, .80 - .075 * i
                while u < .80:
                    l = min(r.uniform(.05, .20), .84 - u)
                    c = [(u, v0), (u + l, v0), (u + l, v0 + .032), (u, v0 + .032)]
                    v = [P(*e, .13) for e in c] + [P(*e, .23) for e in c]
                    raw(k, v, [((4, 5, 6, 7), HULL, 0, None)] + [((e, (e + 1) % 4, 4 + (e + 1) % 4, 4 + e), HULL, 0, None) for e in range(4)])
                    u += l + .022
            if k.near:
                tube(k, P(.02, 0, .14), P(.98, 0, .14), .05, WARM)
        # The court: on either hand two files of long low slabs, planed toward the way between them, each with its lines.
        for e in (-1, 1):
            for i, x in enumerate((21.0, 30.5)):
                for m in range(3):
                    y, z = -25 + 17.5 * m, (1.0, 1.7)[i]
                    # (Along x here what runs along y there: its low edge toward the middle.)
                    with k.at(e * x, y, 0, e * PI / 2):
                        M = PLATES if (i + m) % 2 else STONE
                        if not k.near:
                            stand(k, -6.2, 6.2, -2.0, 2.0, 0, z * .8, M)
                            continue
                        prof = [(2.0, 0), (-2.0, 0), (-2.0, z), (-1.0, z), (2.0, .42)]
                        flanc(k, -6.2, 6.2, prof, M)
                        sl = (z - .42) / 3.0
                        for n in range(3):
                            yy = 1.5 - .75 * n
                            zz, u = .42 + sl * (2.0 - yy), -5.6
                            while u < 5.0:
                                l = min(r.uniform(.6, 2.6), 5.6 - u)
                                c = [(u, yy - .2), (u + l, yy - .2), (u + l, yy), (u, yy)]
                                raw(k, [(cx, cy, zz + sl * (yy - cy) + .03) for cx, cy in c], [((0, 1, 2, 3), HULL, 0, None)])
                                u += l + .22
            banc(k, e * 11, -24, 0, 0, 4.2)
            banc(k, e * 11, 24, 0, 0, 4.2)
            mat_(k, e * 15.5, -24, 0, 8.4, 0)
            mat_(k, e * 15.5, 24, 0, 8.4, PI)
            # Lamps in the ground that look up at the figure.
            hull(k, [at_z(square(e * 7, -19.5, 1.1), 0), at_z(square(e * 7, -19.5, .9), .5)], TRIM)
            sheet(k, (e * 7 - .35, -19.85, .61), (.7, 0, 0), (0, .7, 0), TUBE, WARM, (1, 1))
        gens(k, [(-2.4, -26), (-1.6, -26.3), (4, -17.5), (25.7, -14), (-15.6, -4), (-25.8, 9), (3, 22), (15, -29)], 0, r)
        gens(k, [(-3, -11.2)], h, r)


# ---- Small things ----

def mobilier(k, p, s):
    """A corner to rest in, mostly empty: two walls one sits on, set square to each other, three tall lamps, and on a low plate a post
    of steel that turns upon itself in triangles."""
    k.scale = .1
    r = random.Random(s * 31 + 129)
    with k.heap("body"):
        k.prism(square(4.2, 3.6, 5.6), 0, .16, STONE, DECK, TRIM)
    with laid(k):
        with kept(k):
            if k.far:
                raw(k, [(3.3, 2.7, .1), (5.1, 2.7, .1), (5.1, 4.5, .1), (3.3, 4.5, .1), (4.2, 3.6, 7.2)], [((j, (j + 1) % 4, 4), HULL, 0, None) for j in range(4)])
            else:
                with k.at(4.2, 3.6, .16, .3):
                    pose(k, forme("lieu_pli", k.lod)["pli"], True)
            for x0, x1, y0, y1, v in ((-12, -1.5, 9.6, 10.2, 0), (-12.6, -12, -3, 10.2, 1)):
                stand(k, x0, x1, y0, y1, 0, 1.5 if not v else 1.9, STONE)
        for x, y, h, t in ((-9.6, -11, 8.4, PI / 2), (11.4, -8, 8.4, 0), (10.6, 12, 8.4, PI)):
            mat_(k, x, y, 0, h, t)
        if k.far:
            return
        # What one sits on, along both walls.
        for q in ((-11.4, -2.2, 8.5, 9.35), (-11.75, -10.9, -2.2, 7.2)):
            plaque(k, rect(*q), .14, .46, STONE, HULL if k.near else None, .04)
            if k.near:
                stand(k, q[0] + .2, q[1] - .2, q[2] + .15, q[3] - .15, 0, .2, TRIM)
        if not k.near:
            return
        tube(k, (-11.2, 8.46, .12), (-2.4, 8.46, .12), .022, WARM)
        tube(k, (-10.86, -2, .12), (-10.86, 7, .12), .022, WARM)
        plaque(k, rect(-12.05, -1.45, 9.55, 10.25), 1.5, 1.6, HULL, None, .03)
        plaque(k, rect(-12.65, -11.95, -3.05, 9.5), 1.9, 2.0, HULL, None, .03)
        with k.wall((-12, 9.6), (-1.5, 9.6)):
            lignes(k, 6.8, 9.8, .7, 1.35, 0, r, 4)
        for x, y, t in ((4.2, -2.4, 0), (9.6, 3.6, PI / 2), (-3.2, -9.2, 0)):
            banc(k, x, y, 0, t, 3.8)
        for x, y in ((-7.4, 3.2), (-4.6, 5.6)):
            # Low square tables of stone.
            plaque(k, square(x, y, 1.3), .1, .42, PLATES, HULL, .05)
            stand(k, x - .5, x + .5, y - .5, y + .5, 0, .12, TRIM)
        for x, y in ((-14.5, -13), (14.2, 14.2)):
            stand(k, x - .3, x + .3, y - .3, y + .3, 0, 1.0, PLATES, HULL)
            stand(k, x - .2, x + .2, y - .2, y + .2, 1.0, 1.04, TRIM)
        # A board that tells the way.
        with k.at(13.6, -13, 0, -PI / 6):
            stand(k, -.45, .45, -.08, .08, 0, 2.6, TRIM)
            sheet(k, (-.35, -.18, 1.0), (.7, 0, 0), (0, 0, 1.4), SHEET, 12, (1, 3))
        gens(k, [(-8.4, 5.2), (1.2, -.6), (1.9, -.3), (7.6, -11.6), (-2.6, -8.2)], 0, r)


def kiosque(k, p, s):
    """A small house for coffee, alone: panes on three sides under one wide thin roof, a counter open on the terrace, a few square tables."""
    k.scale = .1
    r = random.Random(s * 37 + 130)
    foot = .15
    with k.heap("body"):
        k.prism(rect(-9.4, 9.4, -6.2, 8.6), 0, foot, STONE, DECK, TRIM)
    q = (-5.6, 4.0, -.6, 5.6)
    with laid(k):
        o = rect(-8.8, 8.8, -5.6, 8.0)
        with kept(k):
            stand(k, *q, foot, 4.0, TRIM if not k.far else PLATES)
            # The roof: planed under to a thin edge, a step up in its midst.
            hull(k, [at_z(rect(-6.2, 4.6, -1.2, 6.2), 3.75), at_z(o, 4.25), at_z(o, 4.42), at_z(grown(o, -1.2), 4.6)] if not k.far else [at_z(o, 4.1), at_z(o, 4.5)], [TRIM, HULL, STONE] if not k.far else STONE, ROOF, TRIM)
            plaque(k, rect(-4.6, 3.0, .6, 4.6), 4.5, 5.7, PLATES, ROOF, .15)
            stand(k, -7.4, -6.7, 1.2, 4.4, foot, 7.6, STONE)
        if k.far:
            return vitrine(k, (-5.6, -.7), (4.0, -.7), foot, 3.4, r, 1)
        c = rect(*q)
        vitrine(k, (4.0, -.6), (4.0, 5.6), foot, 3.6, r)
        vitrine(k, (4.0, 5.6), (-5.6, 5.6), foot, 3.6, r, None, False)
        vitrine(k, (-5.6, 5.6), (-5.6, -.6), foot, 3.6, r, None, False)
        # The open side: goods behind, the counter before, whoever serves between.
        vitrine(k, (-5.6, -.6), (4.0, -.6), foot + 1.0, 2.5, r, None, False, 3.2)
        with k.wall((-7.4, 4.4), (-7.4, 1.2)):
            board(k, (1.1, 5.6, .1), (.9, 0, 0), (0, 1.7, 0), LETTERS, 10, (1, 2), .05) if k.near else None
        if not k.near:
            return
        hull(k, [at_z(rect(-4.8, 2.6, -2.5, -1.8), foot), at_z(rect(-4.8, 2.6, -2.6, -1.7), foot + .95), at_z(rect(-5.0, 2.8, -2.75, -1.6), foot + 1.0), at_z(rect(-5.0, 2.8, -2.75, -1.6), foot + 1.1)], [PLATES, HULL], HULL)
        less(k, -2)
        for i in range(14):
            x = lerp(-4.7, 2.35, i / 13)
            k.box(x, x + .16, -2.68, -2.5, foot + .08, foot + .86, TRIM)
            less(k, 0, 4)
        tube(k, (-4.8, -2.72, foot + .93), (2.6, -2.72, foot + .93), .02, WARM)
        stand(k, 1.2, 2.2, -2.5, -1.9, foot + 1.1, foot + 1.6, HULL, TRIM)
        stand(k, -4.6, -3.1, -2.45, -1.95, foot + 1.1, foot + 1.38, WATER, HULL)
        for x in (-3.4, -2.2, -1.0, .2):
            with one(k):
                stand(k, x - .19, x + .19, -3.6, -3.22, foot + .7, foot + .78, HULL)
                stand(k, x - .04, x + .04, -3.45, -3.37, foot, foot + .7, TRIM)
        for x, y in ((8.2, -5.0), (8.2, 7.4), (-8.2, -5.0), (-8.2, 7.4)):
            plaque(k, square(x, y, .24), foot, 4.32, TRIM, None, .01)
        for x in (-3, 0, 3):
            tube(k, (x - 1.1, -3.9, 4.0), (x + 1.1, -3.9, 4.0), .03, WARM)
        toit(k, (-4.3, 2.7, .9, 4.3), 5.7, r, False)
        # The terrace, out in the open.
        for i, (x, y) in enumerate(((-10.6, -9.6), (-6.6, -8.8), (-2.2, -10.4), (2.4, -8.8), (6.8, -10.2), (11.6, -4.6), (12.4, .6))):
            tablee(k, x, y, 0, r, 2 + i % 2, i in (0, 2, 4, 6))
        for x0, x1, y in ((-13, -7.8, -13.2), (4.0, 9.4, -13.2)):
            plaque(k, rect(x0, x1, y, y + .6), 0, .8, STONE, HULL, .05)
        gens(k, [(-1.6, -5.4), (1.0, -1.2), (6.2, -9.2), (-12, -4), (-3, -9.8), (10, 10)], 0, r)


def bouche(k, p, s):
    """The way down to the trains: one great folded sheet of steel over a stair that goes down between two moving ones into a lit throat; one
    comes up three strides first, on a plinth with a rail round it."""
    k.scale = .1
    r = random.Random(s * 41 + 131)
    h, X, Y0, Y1, W = 1.26, 6.4, -9.4, 11.4, 4.3
    with k.heap("body"):
        # (Round the well on three sides.)
        o = [(-X, Y0), (X, Y0), (X, Y1), (W, Y1), (W, -6.6), (-W, -6.6), (-W, Y1), (-X, Y1)]
        k.loft([(o, 0), (o, h)], STONE, DECK, TRIM)
    q = forme("lieu_auvent", k.lod)["toit"]
    with laid(k):
        with kept(k):
            pose(k, q, not k.far)
        if k.far:
            return sheet(k, (-W, 3, .2), (2 * W, 0, 0), (0, 0, 3.2), STALL, HALL, (8, 3))
        # Up to the plinth, down into the well.
        marches(k, -5.2, 5.2, -12.4, Y0, 0, h - .01, 8, STONE, WARM)
        for x in (-6.0, 5.2):
            flanc(k, x, x + .8, [(-12.8, 0), (Y0, 0), (Y0, h + .12), (Y0 - .3, h + .12), (-12.8, .5)], PLATES)
        with k.at(0, 0, 0, PI):
            marches(k, -1.7, 1.7, 3.0, 6.6, .1, h - .01, 8, STONE, WARM)
        for e in (-1, 1):
            a, b = sorted((e * 2.0, e * 4.0))
            with k.at(0, 0, 0, PI):
                marches(k, -b, -a, 2.4, 6.6, .1, h - .01, 10, TRIM)
            for x in (e * 1.85, e * 4.12):
                # Cheeks of the moving stairs, their dark hand-rail.
                flanc(k, x - .13, x + .13, [(-7.4, h), (-6.7, h), (-2.4, .1), (.6, .1), (.6, 1.1), (-2.2, 1.15), (-6.5, h + 1.0), (-7.4, h + 1.0)], HULL)
                for u, v in (((-7.5, h + 1.04), (-6.5, h + 1.04)), ((-6.5, h + 1.04), (-2.2, 1.19)), ((-2.2, 1.19), (.7, 1.14))) if k.near else ():
                    k.bar((x, *u), (x, *v), .16, .09, TRIM)
        raw(k, [(-W, -3.0, .12), (W, -3.0, .12), (W, 9.5, .12), (-W, 9.5, .12)], [((0, 1, 2, 3), DECK, 0, None)])
        # The throat: a hood whose roof comes down, ribs of light one behind the other, at its end the hall below.
        for x0, x1 in ((-W - .9, -W + .02), (W - .02, W + .9)):
            flanc(k, x0, x1, [(-1.6, h - .1), (10.2, h - .1), (10.2, 4.0), (1.0, 5.6), (-.4, 5.3)], PLATES)
        flanc(k, -W, W, [(-.4, 5.3), (1.0, 5.6), (10.2, 4.0), (10.2, 2.9), (-.2, 4.7)], TRIM, STONE)
        with kept(k):
            sheet(k, (-W + .1, 9.4, .2), (2 * W - .2, 0, 0), (0, 0, 2.9), STALL, HALL, (8.4, 2.9))
        for i in range(k.by(4, 2, 0)):
            y = 1.0 + 2.3 * i * k.by(1, 2, 0)
            z = 4.5 - .173 * (y + .2)
            sheet(k, (-W + .3, y + .2, z - .12), (2 * W - .6, 0, 0), (0, -.14 * k.by(1, 2, 0), 0), TUBE, WARM, (1, 1))
            for e in (-1, 1):
                x = e * (W - .12)
                k.box(min(x, x - e * .1), max(x, x - e * .1), y - .15, y + .15, .1, z - .1, HULL)
        if not k.near:
            return
        for x in (-1.9, 1.9):
            for y in (4.2, 7.2):
                stand(k, x - .2, x + .2, y - .2, y + .2, .1, 3.7, STONE)
        # Its name over the way in, a map beside it, rails.
        nom_(k, (-W, -.4), (W, -.4), .6, 4.76, .5, r, 7, .2)
        with k.wall((W, -1.62), (W + .9, -1.62)):
            sheet(k, (.12, 2.2, .1), (.66, 0, 0), (0, 1.5, 0), SHEET, 12, (1, 3))
        for e in (1, -1):
            pts = [(e * (X - .15), Y0 + .15), (e * (X - .15), Y1 - .2)]
            garde(k, pts if e > 0 else pts[::-1], h)
        for e in (-1, 1):
            banc(k, e * 9.6, 0, 0, PI / 2, 4.0)
            banc(k, e * 9.6, 6, 0, PI / 2, 4.0)
            with k.at(e * 11, -12.6, 0, -e * PI / 7):
                stand(k, -.5, .5, -.09, .09, 0, 3.0, TRIM)
                sheet(k, (-.38, -.2, 1.1), (.76, 0, 0), (0, 0, 1.6), SHEET, 10, (1, 3))
        mat_(k, -13.4, 4, 0, 8.6, -PI / 2)
        mat_(k, 13.4, 4, 0, 8.6, PI / 2)
        gens(k, [(-1, -8.4), (3.4, -8.2)], h, r)
        gens(k, [(-.6, 1.6), (.8, 4.8)], .12, r)
        gens(k, [(-4, -14.4), (9, -6)], 0, r)
