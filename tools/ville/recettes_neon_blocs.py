"""Style "neon", the racks: twelve more blocks of the crust (sortes.py: bloc1 to bloc12), said with the words of
recettes_neon.py and a few of their own. There the piles are square; here they follow any outline, and each tray is
a little less wide than the one that bears it. From the air each is one great figure, from the street a heap of lives.

An outline goes counter-clockwise. A side is `on` when it looks on something: it gets its balconies, its boxes, its
pipes; the others are against a neighbour."""
import math
import random
from kit import BANDS, DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, lerp, rect, ring, square
from recettes_neon import (ACID, CYAN, GROW, HUES, LETTERS, MAG, PAINTS, RED, SCREEN, SHEET, STALL, SUNK, TUBE, awning, balconies, blade, board, cable,
                           laid, lanterns, less, panel, pylon, quilt, screen, skin, someone, stand, tank, tube)
from mathutils import Matrix

TILT = Matrix.Rotation(1.0, 4, "X")
E = 47.5  # half of what a block fills; what hangs on it goes out to 54


# ---- Outlines ----

def clip(o, nx, ny, d):
    """What is left of a convex outline where nx x + ny y > d."""
    out = []
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        a, b = nx * ax + ny * ay - d, nx * bx + ny * by - d
        if a >= 0:
            out.append((ax, ay))
        if (a > 0) != (b > 0) and abs(a - b) > 1e-9 and a != 0:
            t = a / (a - b)
            out.append((lerp(ax, bx, t), lerp(ay, by, t)))
    return out


def shift(o, ds):
    """An outline with each of its sides moved out by its own measure."""
    n, sides, out = len(o), [], []
    for i in range(n):
        (ax, ay), (bx, by) = o[i], o[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay) or 1.0
        nx, ny = (by - ay) / l, (ax - bx) / l
        sides.append((nx, ny, nx * ax + ny * ay + ds[i]))
    for i in range(n):
        (a, b, c), (d, e, f) = sides[i - 1], sides[i]
        det = a * e - b * d
        if abs(det) < .1:
            m = (ds[i - 1] + ds[i]) / 2
            out.append((o[i][0] + (a + d) / 2 * m, o[i][1] + (b + e) / 2 * m))
        else:
            out.append(((c * e - b * f) / det, (a * f - c * d) / det))
    return out


def sector(cx, cy, r0, r1, a0, a1, n):
    """A piece of a ring, from one angle to another (degrees)."""
    at = lambda r, i: (cx + r * math.cos(math.radians(lerp(a0, a1, i / n))), cy + r * math.sin(math.radians(lerp(a0, a1, i / n))))
    return [at(r1, i) for i in range(n + 1)] + [at(r0, i) for i in range(n, -1, -1)]


def sides(o):
    return [(o[i], o[(i + 1) % len(o)]) for i in range(len(o))]


# ---- Small words ----

def pane(k, p, across, up, what, which, cells):
    """A sign of which one sees the front alone."""
    board(k, p, across, up, what, which, cells, .05)
    less(k, 1, 2, 3, 4, 5)


def line(k, a, b, h, which, out=.12):
    """A line of light laid on a wall from a to b (seen from outside, left to right), its foot at h."""
    l = math.dist(a, b)
    with k.wall(a, b):
        pane(k, (.1, h, out), (l - .2, 0, 0), (0, k.by(.24, .34, .6), 0), TUBE, which, (1, 1))


def lid(k, x0, x1, y0, y1, z, rise, mat):
    """A sheet over something, one of its long sides higher than the other."""
    v = [(x0, y0, z), (x1, y0, z), (x1, y1, z + rise), (x0, y1, z + rise)]
    v += [(a, b, c + .16) for a, b, c in v]
    k.put(v, [((0, 3, 2, 1), TRIM, 0, None), ((4, 5, 6, 7), mat, 0, None)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), mat, 0, None) for i in range(4)])


def kerb(k, o, z, h=.9, w=.3, mat=PLATES):
    """A low wall round a roof, just outside it: over its corners it would leave the whole roof in the dark."""
    if not k.near:
        return
    o, i, n = shift(o, [w - .03] * len(o)), shift(o, [-.03] * len(o)), len(o)
    v = [(x, y, q) for q in (z - .4, z + h) for p in (o, i) for x, y in p]
    f = []
    for a in range(n):
        b = (a + 1) % n
        f += [((a, b, 2 * n + b, 2 * n + a), mat, 0, None), ((n + b, n + a, 3 * n + a, 3 * n + b), mat, 0, None), ((2 * n + a, 2 * n + b, 3 * n + b, 3 * n + a), TRIM, 0, None), ((b, a, n + a, n + b), mat, 0, None)]
    k.put(v, f)


# ---- The front of a tray ----

def capsules(k, l, y0, y1, r, full):
    """Rooms of sheet pushed out of the front one by one."""
    nx, ny = max(1, round(l / 4.7)), max(1, round((y1 - y0) / 4.0))
    w, t = l / nx, (y1 - y0) / ny
    for j in range(ny):
        i = 0
        while i < nx:
            run = min(nx - i, r.choice((1, 1, 1, 2)))
            if r.random() < full + .1:
                k.box(i * w + .22, (i + run) * w - .22, y0 + j * t + .3, y0 + (j + 1) * t - .35, -SUNK, r.uniform(.8, 2.5), r.choice((BANDS, STONE, BANDS, SHELL, PIERS, HULL)), r.choice(PAINTS))
                less(k, 0)
            i += run


def trunks(k, l, y0, y1, r, full):
    """Ducts from below to above, a cooler at each storey beside them."""
    n = max(2, round(l / 4))
    for i in range(n):
        x = l * (i + .5) / n
        if i % 2 == 0:
            a = r.uniform(.5, .85)
            k.box(x - a, x + a, y0 - .3, y1 + r.uniform(-1.5, .4), -SUNK, r.uniform(1.1, 1.9), r.choice((MACHINE, SHELL, HULL, TRIM)), TRIM)
            less(k, 0)
        else:
            y = y0 + .5
            while y < y1 - 1.6:
                if r.random() < full:
                    panel(k, x - .8, x + .8, y, y + 1.35, r.uniform(.8, 1.15), MACHINE, TRIM)
                y += r.choice((2, 4))
    for y in (lerp(y0, y1, .3), lerp(y0, y1, .82)):
        k.box(.3, l - .3, y, y + .3, -SUNK, 2.1, TRIM)
        less(k, 0)


def hoarding(k, l, y0, y1, r, full):
    """Sheets of all colours over a front that had gone, a lit name on them."""
    x, h = .3, y1 - y0
    while x < l - 1:
        w = min(r.uniform(2.5, 6), l - .3 - x)
        panel(k, x, x + w - .1, y0 + r.uniform(.2, .8), y1 - r.uniform(.2, 1.5), r.uniform(.25, .7), r.choice((SHELL, PLATES, HULL, PLATES, MACHINE)), TRIM)
        x += w
    if h > 6 and l > 8:
        w, t = min(l - 2, r.uniform(7, 11)), min(h * .45, 3.4)
        u, y = r.uniform(.8, l - w - .8), r.uniform(y0 + .8, y1 - t - .8)
        board(k, (u, y, 1.05), (w, 0, 0), (0, t, 0), SHEET, r.choice((MAG, CYAN, ACID, RED)), (round(w / t * 2), 2), .5)
        less(k, 1)


def front(k, a, b, z0, z1, r, full=.7):
    """What people have made of a wall, in lengths each of its own kind."""
    l = math.dist(a, b)
    if k.far or l < 2.5 or z1 - z0 < 2.5:
        return
    with k.wall(a, b):
        if not k.near:
            if l * (z1 - z0) > 90 and r.random() < full:
                w = min(l * .6, r.uniform(6, 12))
                u, y = r.uniform(.5, l - w - .5), r.uniform(z0, lerp(z0, z1, .5))
                panel(k, u, u + w, y, min(y + r.choice((3.4, 7.4)), z1), 1.4, r.choice((SHELL, HULL, BANDS, PLATES)), TRIM)
            return
        x = 0.0
        while x < l - .5:
            w = min(r.uniform(10, 19), l - x)
            if l - x - w < 6:
                w = l - x
            e = r.random()
            what = balconies if w < 5 or e < .55 else capsules if e < .75 else trunks if e < .89 else hoarding
            with k.at(x):
                what(k, w, z0, z1, r, full)
            x += w


def pile(k, o, z0, top, r, on, full=.7, hue=None, lean=1.5, floors=(2, 3, 3, 4), walls=(STONE, STONE, PIERS, PLATES), light=.35, low={}):
    """Trays one over the other on an outline, the highest the least wide, a dark storey between two of them. on: its
    sides that are seen (the same number: they move together); low: from what height, by that number, if a roof hides
    the rest; gives the last outline and its height."""
    f, z, n = k.by(1, 2, 9), z0, 0
    own = random.Random(r.random())
    while z < top - 1:
        z1 = min(z + 4.0 * own.choice(floors) * f, top)
        if top - z1 < 7:
            z1 = top
        t = (z - z0) / max(top - z0, 1)
        d = {i: lerp(lean, -lean * .55, t) + own.uniform(-.55, .55) for i in {*on}}
        q = shift(o, [d[i] if i else own.uniform(-.28, -.04) for i in on])
        k.loft([(q, z), (q, z1 - (1.2 if z1 < top else 0))], own.choice(walls), ROOF, TRIM)
        if n == 0:
            less(k, -2)
        lit = hue is not None and n and own.random() < light
        for i, (a, b) in enumerate(sides(q)):
            if on[i] and z1 > low.get(on[i], 0) + 2:
                front(k, a, b, z + .1, z1 - 1.3, r, full * (.45 + .55 * min(1, max(0, (z - 22) / 22))))
                if lit and not k.far:
                    line(k, a, b, z + .02, hue)
        if z1 < top:
            g = shift(o, [d[i] - 1.7 if i else -.5 for i in on])
            k.loft([(g, z1 - 1.25), (g, z1 + .05)], TRIM, TRIM, TRIM)
            less(k, -1, -2)
        z, n = z1, n + 1
    return q, top


def post(k, x, y, w, z0, z1, r, hue=None):
    """A pylon that ends in a cap and a lamp."""
    pylon(k, x, y, w, z0, z1, r, hue, False)
    stand(k, x - w / 2 - .7, x + w / 2 + .7, y - w / 2 - .7, y + w / 2 + .7, z1, z1 + .8, TRIM, ROOF)
    if k.near:
        stand(k, x - w * .3, x + w * .3, y - w * .3, y + w * .3, z1 + .8, z1 + 2.6, MACHINE, TRIM)
        if hue is not None:
            for a, b in sides(square(x, y, w + 1.4)):
                line(k, a, b, z1 + .3, hue, .04)


# ---- What stands on a roof: each in a plot w by d round where one is, on the level z ----

def town(k, w, d, z, r, hue):
    """Huts with alleys between, a sheet over each, a light behind a door."""
    nx, ny = max(1, round(w / k.by(5.6, 9, 9))), max(1, round(d / k.by(5.4, 9, 9)))
    for i in range(nx):
        for j in range(ny):
            if nx * ny > 2 and r.random() < .13:
                continue
            a, b = w / nx * r.uniform(.70, .90) / 2, d / ny * r.uniform(.70, .90) / 2
            x, y = w * ((i + .5) / nx - .5) + r.uniform(-.3, .3), d * ((j + .5) / ny - .5) + r.uniform(-.3, .3)
            h = r.choice((2.9, 3.2, 3.2, 5.9)) if k.near else 5.6
            stand(k, x - a, x + a, y - b, y + b, z, z + h, r.choice((STONE, PLATES, BANDS, STONE, SHELL)), ROOF if k.near else r.choice(PAINTS))
            if not k.near:
                continue
            e = r.random()
            if e < .7 or h > 4:
                lid(k, x - a - .3, x + a + .3, y - b - .5, y + b + .3, z + h + .03, r.uniform(.3, .9), r.choice(PAINTS))
            else:
                stand(k, x - a * .5, x + a * .8, y - b * .8, y + b * .4, z + h, z + h + 2.7, r.choice((SHELL, HULL, STONE)), ROOF)
            if r.random() < .6:
                pane(k, (x - a * .6, y - b - .07, z + .1), (a * 1.1, 0, 0), (0, 0, 2.2), STALL, r.randrange(17), (a * 1.1, 2.4))


def tanks(k, w, d, z, r, hue):
    """Water, and what brings it."""
    n = max(2, min(4, round(w * d / 26))) if k.near else 2
    for i in range(n):
        x, y = w * ((i + .5) / n - .5), d * r.uniform(-.2, .2)
        tank(k, x, y, z, min(w / n * .42, d * .4, 2.7), r.uniform(2.6, 4.6))
    if k.near:
        stand(k, -w / 2, w / 2, d / 2 - .5, d / 2, z, z + .8, r.choice((SHELL, HULL)), TRIM)
        stand(k, w / 2 - 2, w / 2, -d / 2, -d / 2 + 2, z, z + 2.2, MACHINE, TRIM)


def coolers(k, w, d, z, r, hue):
    """Coolers in rows, a duct between."""
    if not k.near:
        return stand(k, -w * .4, w * .4, -d * .35, d * .35, z, z + 2.4, MACHINE, TRIM)
    nx, ny = max(1, min(4, int(w / 3.9))), max(1, min(3, int(d / 4.6)))
    for i in range(nx):
        for j in range(ny):
            x, y = w * ((i + .5) / nx - .5), d * ((j + .5) / ny - .5)
            stand(k, x - 1.5, x + 1.5, y - 1.8, y + 1.8, z, z + 2.0, MACHINE, TRIM)
            k.lathe([(1.2, z + 1.9), (1.2, z + 2.4), (0, z + 2.15)], 12, [SHELL, TRIM], (x, y))
            less(k, -1)
    stand(k, -w / 2, w / 2, -.3, .3, z, z + 1.2, TRIM)


def glass(k, w, d, z, r, hue):
    """A glass house, its ridge along its longer side; the light in it is violet."""
    if w < d:
        w, d, turn = d, w, PI / 2
    else:
        turn = 0.0
    w, d = w - .8, d - .8
    h = min(2.6, d * .28)
    with k.at(turn=turn):
        k.loft([(rect(-w / 2, w / 2, -d / 2, d / 2), z - SUNK), (rect(-w / 2, w / 2, -d / 2, d / 2), z + 1.6), (rect(-w / 2, w / 2, -.05, .05), z + 1.5 + h)], [PLATES, BANDS], BANDS, TRIM)
        less(k, 4, 6, 8, 9)
        for s in (-1, 1):
            pane(k, (s * w / 2, s * d / 2, z + 1.62), (-s * w, 0, 0), (0, -s * d / 2, h), TUBE, GROW, (w, d / 2))
        if k.near:
            n = max(2, round(w / 3.4))
            for i in range(n + 1):
                x = lerp(-w / 2 + .1, w / 2 - .1, i / n)
                for s in (-1, 1):
                    k.bar((x, s * (d / 2 + .05), z + 1.66), (x, 0, z + 1.68 + h), .16, .16, TRIM)
                    less(k, 0, 1)
            k.box(-w / 2 - .1, w / 2 + .1, -.2, .2, z + 1.5 + h, z + 1.8 + h, TRIM)


def plant(k, w, d, z, r, hue):
    """A hall of plant, its louvres, its pipes, a mast."""
    m = d * r.uniform(.35, .55)
    stand(k, -w / 2, w / 2, -d / 2, -d / 2 + m, z, z + 4.4, PLATES, ROOF)
    if not k.near:
        return
    k.box(-w / 2 + .7, w / 2 - .7, -d / 2 - .2, -d / 2 + .3, z + .8, z + 3.7, MACHINE)
    n = max(2, min(4, int(w / 2.6)))
    for i in range(n):
        x, t = w * ((i + .5) / n - .5), .34 + .1 * (i % 2)
        k.pipe([(x, -d / 2 + m - .2, z + 2.2 + .4 * (i % 2)), (x, d / 2 - .8, z + 2.2 + .4 * (i % 2)), (x, d / 2 - .8, z - .1)], t, 9, (SHELL, HULL, TRIM, SHELL)[(i + n) % 4])
        less(k, -1, -2)
    stand(k, -w * .3, w * .1, -d / 2 + m * .25, -d / 2 + m * .75, z + 4.4, z + 5.9, MACHINE, TRIM)


def yard(k, w, d, z, r, hue):
    """Tables under strings of lanterns."""
    if not k.near:
        return
    for y in (-d * .32, d * .3):
        lanterns(k, (-w / 2, y, z + 3.2), (w / 2, y + r.uniform(-1, 1), z + 3.2), .6, 5, .2)
        for x in (-w / 2, w / 2):
            stand(k, x - .07, x + .07, y - .07, y + .07, z, z + 3.3, TRIM)
            less(k, 0)
    for i in range(3):
        x, y = w * r.uniform(-.38, .38), d * r.uniform(-.2, .2)
        stand(k, x - .9, x + .9, y - .45, y + .45, z, z + .75, r.choice((SHELL, HULL)), PLATES)
    stand(k, -w / 2, -w / 2 + 2.6, d / 2 - 2.2, d / 2, z, z + 2.7, r.choice((SHELL, HULL)), ROOF)
    pane(k, (-w / 2 + .1, d / 2 - 2.27, z + .9), (2.4, 0, 0), (0, 0, 1.6), STALL, r.randrange(17), (2.4, 2))


def garden(k, w, d, z, r, hue):
    """Boxes of earth, what grows in them, a light over it."""
    n = max(1, round(d / 3.6))
    for j in range(n):
        y = d * ((j + .5) / n - .5)
        stand(k, -w / 2 + .4, w / 2 - .4, y - 1.0, y + 1.0, z, z + .7, PLATES, UNDER)
        if k.near:
            m = max(2, round(w / 2.7))
            for i in range(m):
                q = r.uniform(.6, 1.0)
                k.lathe([(q * .7, z + .6), (q, z + 1.3), (0, z + r.uniform(1.9, 3.0))], 5, HULL, (w * ((i + r.uniform(.3, .7)) / m - .5), y))
                less(k, -1)
            tube(k, (-w / 2 + .6, y + 1.15, z + 2.6), (w / 2 - .6, y + 1.15, z + 2.6), .06, GROW if j % 2 else hue)
            for x in (-w / 2 + .6, w / 2 - .6):
                stand(k, x - .05, x + .05, y + 1.1, y + 1.2, z, z + 2.6, TRIM)
                less(k, 0)


def slats(k, w, d, z, r, hue):
    """Rows of panels that lean to the light."""
    n = max(2, round(d / k.by(2.4, 5, 5)))
    for j in range(n):
        y = d * ((j + .5) / n - .5)
        t = d / n
        lid(k, -w / 2 + .2, w / 2 - .2, y - t * .36, y + t * .3, z + .5, t * .42, PLATES)
        if k.near:
            stand(k, -w / 2 + .5, w / 2 - .5, y - .1, y + .1, z, z + .7, TRIM)


def dishes(k, w, d, z, r, hue):
    """Ears turned to the sky, a cabin for whoever listens."""
    stand(k, -w * .22, w * .22, -d * .2, d * .2, z, z + 3.2, PLATES, ROOF)
    if not k.near:
        return
    for i in range(3):
        a = i * TAU / 3 + r.uniform(-.4, .4)
        x, y, q = w * .33 * math.cos(a), d * .33 * math.sin(a), r.uniform(1.1, 1.9)
        stand(k, x - .12, x + .12, y - .12, y + .12, z, z + 1.6, TRIM)
        with k.at(x, y, z + 1.5 + q * .5, r.uniform(0, TAU)), k.frame(TILT):
            k.lathe([(0, -.2), (q, .35), (q, .45), (0, 0)], 8, [MACHINE, TRIM, STONE])
    k.mast(w * .05, d * .05, z + 3.1, .2, r.uniform(4, 7))


def market(k, w, d, z, r, hue):
    """Two rows of stalls face to face, sheets over them, a string of lanterns down the middle."""
    n = max(1, round(w / k.by(3.2, 9, 9)))
    t = min(3.0, d * .3)
    for s in (-1, 1):
        for i in range(n):
            a, b = w * (i / n - .5) + .15, w * ((i + 1) / n - .5) - .15
            y0, y1 = sorted((s * d / 2, s * (d / 2 - t)))
            if k.near:
                stand(k, a, b, *sorted((s * d / 2, s * (d / 2 - t * .5))), z, z + 2.6, r.choice(PAINTS))
                p, c = ((a, d / 2 - t * .5 - .08, z + .2), (b - a, 0, 0)) if s > 0 else ((b, -d / 2 + t * .5 + .08, z + .2), (a - b, 0, 0))
                pane(k, p, c, (0, 0, 2.2), STALL, r.randrange(17), (b - a, 2.6))
                stand(k, a + .3, b - .3, *sorted((s * (d / 2 - t * .8), s * (d / 2 - t))), z, z + .95, r.choice(PAINTS))
                lid(k, a, b, y0 - .2, y1 + .2, z + 2.86 - .24 * s, .5 * s, r.choice(PAINTS))
            else:
                stand(k, a, b, y0, y1, z, z + 3, r.choice(PAINTS))
    if k.near and w > 6:
        lanterns(k, (-w / 2, 0, z + 3.9), (w / 2, 0, z + 3.9), .5, 5, .18)


def landing(k, w, d, z, r, hue):
    """A pad for small ships, a ring of light round it."""
    q, n = min(w, d) * .46, k.by(14, 7, 5)
    k.lathe([(q * .7, z - .05), (q, z + .9), (q, z + 1.3)], n, [TRIM, MACHINE], top=DECK, flags=(0,))
    less(k, -2)
    if k.near:
        o = ring(0, 0, q * .82, n)
        for a, b in sides(o):
            pane(k, (*a, z + 1.36), (b[0] - a[0], b[1] - a[1], 0), (-a[0] * .06, -a[1] * .06, 0), TUBE, hue, (1, 1))
        stand(k, q * .9, min(q * .9 + 2.4, w / 2 + 1), -1.4, 1.4, z, z + 3.4, SHELL, ROOF)
        for a in (.8, 2.4, 4.0, 5.5):
            x, y = q * 1.05 * math.cos(a), q * 1.05 * math.sin(a)
            stand(k, x - .1, x + .1, y - .1, y + .1, z, z + 2.4, TRIM)
            stand(k, x - .18, x + .18, y - .18, y + .18, z + 2.4, z + 2.8, LAMP)


def row(k, a, b, deep, z, r, kinds, hue=MAG, wide=12.0, gap=.7):
    """Plots along a side of a roof, `deep` metres into it, each with what comes next of `kinds`."""
    if k.far:
        return
    l = math.dist(a, b)
    n = max(1, round(l / wide))
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            with k.at(l * (i + .5) / n, deep / 2):
                kinds[i % len(kinds)](k, l / n - 2 * gap, deep - 2 * gap, z, random.Random(r.random()), hue)


def shops(k, a, b, z, r, hues, tall=3.0):
    """Lit shops along a wall, seen from its front, an awning and a name to each."""
    l = math.dist(a, b)
    if k.far or l < 3:
        return
    n = max(1, round(l / k.by(4.6, 14, 14)))
    w = l / n
    with k.wall(a, b):
        for i in range(n):
            x = i * w
            pane(k, (x + .15, z + .05, .1), (w - .3, 0, 0), (0, tall, 0), STALL, r.randrange(17), (w - .3, 3.4))
            if k.near:
                panel(k, x - .1, x + .12, z, z + tall + 1.2, .9, r.choice(PAINTS))
                awning(k, x + .15, x + w - .15, z + tall + .1, 0, r.uniform(1.1, 1.8), r.uniform(.3, .6), r.choice((SHELL, HULL, PLATES)))
                if r.random() < .7:
                    pane(k, (x + .5, z + tall + .25, .5), (w - 1, 0, 0), (0, .9, 0), LETTERS, r.choice(hues), (max(3, round(w - 1)), 1))


def flight(k, a, b, w, za, zb, n=None, mat=DECK):
    """Steps from one place to another, w wide."""
    l = math.dist(a, b)
    n = n or max(3, round(abs(zb - za) / .8))
    lo = min(za, zb)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            stand(k, l * i / n, l * (i + 1) / n - .01, -w / 2 - .01 * (i % 2), w / 2 + .01 * (i % 2), lo - .5, lerp(za, zb, (i + .5) / n), TRIM, mat)


def span(k, a, b, w, z, storeys, r, hue, full=.6, top=(), wall=STONE):
    """A bridge people live in, from a to b, its roof used too."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        z1 = z + 4.0 * storeys + .5
        k.box(0, l, -w / 2, w / 2, z, z1, wall, ROOF)
        if k.far:
            return
        front(k, (0, -w / 2), (l, -w / 2), z + .5, z1, r, full)
        front(k, (l, w / 2), (0, w / 2), z + .5, z1, r, full)
        for s in (-1, 1):
            k.box(-.1, l + .1, s * (w / 2 + .15) - .2, s * (w / 2 + .15) + .2, z - .8, z + .3, TRIM)
            tube(k, (0, s * (w / 2 + .4), z - .6), (l, s * (w / 2 + .4), z - .6), k.by(.11, .15, .2), hue)
        if top:
            row(k, (0, -w / 2), (l, -w / 2), w, z1, r, top, hue, 10)
    return z1


def foot(k, o, z, tall, wall=PIERS, top=DECK):
    """What the figure stands on: down into the deep, up to the floor of its yards."""
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, wall], top, TRIM)


def mass(k, o, z0, z1, wall=PIERS, top=ROOF):
    """A solid part of the figure; from afar only set on the foot: a box of ten triangles."""
    if k.far:
        with laid(k):
            k.loft([(o, z0), (o, z1)], wall, top, TRIM)
            less(k, -2)
        return
    with k.heap("body"):
        k.loft([(o, z0), (o, z1)], wall, top, TRIM)


def flanks(k, z0, z1, r, hues, n, high=70, full=.35, low=()):
    """The four sides under the trays: a few balconies, mains that go down, signs hung out as high as the wall goes.
    low: where a side stops lower (its number: -y, +x, +y, -x; from, to; the height of what is there)."""
    def wall(i, x):
        """Under a place along a side, counted from its left."""
        return min([z for s, a, b, z in low if s == i and a - 1.5 < (x - 48 if i < 2 else 48 - x) < b + 1.5] or [999])
    o = rect(-48, 48, -48, 48)
    for i, (a, b) in enumerate(sides(o) if k.near else ()):
        cuts = sorted({0, 96, *[min(96, max(0, x + 48 if i < 2 else 48 - x)) for s, u, v, _ in low if s == i for x in (u, v)]})
        for u, v in zip(cuts, cuts[1:]):
            f = lambda x: (lerp(a[0], b[0], x / 96), lerp(a[1], b[1], x / 96))
            front(k, f(u), f(v), z0, min(z1, wall(i, (u + v) / 2) - .8), r, full)
        with k.wall(a, b):
            for j in range(3):
                x, t = r.uniform(4, 92), r.uniform(.6, 1.0)
                y = min(z1, wall(i, x) - 3)
                k.pipe([(x, y + min(3, r.uniform(0, 4)), -.6), (x, y - 2, t + 1.6), (x, -12, t + 1.6)], t, 6, r.choice((SHELL, HULL, TRIM)))
                less(k, -1, -2)
    o = sides(rect(-50, 50, -50, 50))
    for i in range(n):
        x = r.uniform(8, 92)
        top = min(high, wall(i % 4, x - 2))
        lo = r.uniform(min(z0, top - 18), max(z0, lerp(z0, top, .35)))
        with k.wall(*o[i % 4]):
            blade(k, x, lo, min(top, lo + r.uniform(12, 26)), .9, r.uniform(2, 3), hues[i % 2] if r.random() < .7 else r.choice((MAG, CYAN, ACID, RED)), .4)


def scatter(k, x0, x1, y0, y1, z, r, n):
    """People about."""
    if k.near:
        for _ in range(n):
            someone(k, r.uniform(x0, x1), r.uniform(y0, y1), z, r.uniform(0, TAU), r)


# ---- In the place of the court: the great quarters ----

def bloc1(k, p, s):
    """The winding market: one street on the roofs of one long house, which climbs round and round from the rim to the
    sign in the middle; between its turns a canyon as wide as a lane, open to the west."""
    r = random.Random(s * 13 + 1)
    hues = HUES[s % 5]
    foot(k, rect(-48, 48, -48, 48), k.by(16, 16, 47), 90, PIERS, k.by(DECK, DECK, ROOF))
    way = [(-E, -E), (E, -E), (E, E), (-E, E), (-E, -21), (21, -21), (21, 21), (-20, 21), (-20, 8), (6, 8), (6, -6), (-31, -6), (-31, 31), (31, 31), (31, -31), (-E, -31)]
    # Its lengths: plot, which way it climbs (0 along x, 1 along y; and back), how many houses, the side of the street.
    legs = [((-E, E, -E, -31), 0, 1, 5, 2), ((31, E, -31, E), 1, 1, 4, 3), ((-E, 31, 31, E), 0, -1, 4, 0), ((-E, -31, -21, 31), 1, -1, 3, 1),
            ((-31, 21, -21, -6), 0, 1, 3, 2), ((6, 21, -6, 21), 1, 1, 2, 3), ((-20, 6, 8, 21), 0, -1, 2, 0)]
    if k.far:
        f = random.Random(s + 11)
        for q, z, wall, top, n in (((-E, E, -E, -31), 53, PIERS, ROOF, 6), ((31, E, -31, E), 58, STONE, MACHINE, 5), ((-E, 31, 31, E), 64, PIERS, ROOF, 5), ((-E, -31, -21, 31), 68, STONE, PLATES, 4),
                                   ((-31, 21, -21, -6), 71, PIERS, ROOF, 4), ((6, 21, -6, 21), 73.5, STONE, MACHINE, 2), ((-20, 6, 8, 21), 76, PIERS, ROOF, 2)):
            mass(k, rect(*q), 45, z, wall, top)
            with laid(k):
                quilt(k, q, z, n, f)
    else:
        mass(k, way, 10, 40)
    with laid(k):
        i = 0
        for (x0, x1, y0, y1), axis, on_, n, street in legs if not k.far else ():
            for j in range(n):
                f, g = (j / n, (j + 1) / n) if on_ > 0 else (1 - (j + 1) / n, 1 - j / n)
                q = (lerp(x0, x1, f), lerp(x0, x1, g), y0, y1) if axis == 0 else (x0, x1, lerp(y0, y1, f), lerp(y0, y1, g))
                on = [0] * 4
                on[street], on[(street + 2) % 4] = 1, 2
                # (Where it turns, its end looks out too.)
                if j == n - 1:
                    on[{(0, 1): 1, (0, -1): 3, (1, 1): 2, (1, -1): 0}[axis, on_]] = 2
                if i == 0:
                    on[3] = 2
                top = 47.5 + 1.06 * i
                o, z = pile(k, rect(*q), 39.5, top, r, on, .34, hues[i % 2])
                kerb(k, o, z)
                a, b = o[street], o[(street + 1) % 4]
                l, deep = math.dist(a, b), min(y1 - y0, x1 - x0) if n > 2 else 13
                with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                    stand(k, .2, l - .2, .5, 4.4, z, z + .14, PLATES, DECK)
                    tube(k, (.3, .2, z + 1.1), (l - .3, .2, z + 1.1), k.by(.1, .16, .2), hues[i % 2])
                    if i % 3 != 2:
                        stand(k, .5, l - .5, 5.2, 8.6, z, z + 4.3, r.choice((STONE, PLATES, SHELL, STONE)), ROOF)
                        shops(k, (.5, 5.2), (l - .5, 5.2), z, r, hues)
                        if deep > 14:
                            row(k, (0, 9), (l, 9), deep - 9.6, z, r, [(tanks, town, slats, coolers, garden)[(i * 3 + j) % 5]], hues[1], 40)
                    else:
                        row(k, (0, 5), (l, 5), deep - 5.6, z, r, [(town, glass, market, landing)[i // 3 % 4]], hues[0], 40)
                i += 1
        # The sign everybody finds their way by.
        x, y = -13, 14.5
        post(k, x, y, 5, 65, 77, r)
        for a in range(4 if not k.far else 1):
            with k.at(x, y, 0, a * PI / 2), k.wall((2.4, -1), (2.4, 1)):
                blade(k, 1, 74, 88, .1, 2.6, hues[a % 2], .5)
        if k.near:
            for x, y, z in ((-26, -26, 30), (0, -26, 36), (26, 0, 33), (26, 20, 41), (0, 26, 37), (-26, 12, 43)):
                # From one bank of the lane to the other.
                q = (x - 1.2, x + 1.2, y - 5.6, y + 5.6) if abs(y) > 25 else (x - 5.6, x + 5.6, y - 1.2, y + 1.2)
                k.box(*q, z, z + .5, PLATES, DECK)
                lanterns(k, (q[0], q[2], z + 4), (q[1], q[3], z + 4), .8, 5, .22)
        # Sheets stretched over the lane, from roof to roof.
        f = random.Random(s + 12)
        for x0, x1, y0, y1, z, along in ((-41, -29, -31.5, -20.5, 47, 0), (-22, -6, -31.5, -20.5, 48, 0), (6, 13, -31.5, -20.5, 49, 0), (20.5, 31.5, -15, -4, 52, 1), (20.5, 31.5, 5, 15, 54, 1), (4, 17, 20.5, 31.5, 57, 0), (-19, -9, 20.5, 31.5, 60, 0), (-31.5, -19.5, 10, 18, 62, 1), (-14, -3, -6.5, 8.5, 65, 0), (-31.5, -19.5, -4, 3, 61, 1), (-2, 6.5, -1, 8.5, 66, 0)):
            m = k.by(3, 1, 1)
            for i in range(m):
                a, b = i / m + .02, (i + 1) / m - .02
                q = (lerp(x0, x1, a), lerp(x0, x1, b), y0, y1) if along == 0 else (x0, x1, lerp(y0, y1, a), lerp(y0, y1, b))
                mat = f.choice((SHELL, HULL, PLATES, STONE, MACHINE))
                if k.near:
                    lid(k, *q, z + f.uniform(-.5, .8), f.uniform(-.6, .9), mat)
                else:
                    skin(k, rect(*q), z, mat)
        if not k.far:
            shops(k, (21, -21), (-E + 3, -21), 16, r, hues, 3.4)
            shops(k, (-E + 3, -31), (30, -31), 16, r, hues, 3.4)
        flanks(k, 16, 38, r, hues, k.by(8, 6, 0), 50, .2, ((3, -31, -21, 16),))


def bloc2(k, p, s):
    """The pit: a round of racks shoulder to shoulder about a sunken arena, its steps, its stage, four screens hung
    over it on cables; a gap in the ring, with a name across it, lets the crowd in."""
    r = random.Random(s * 17 + 2)
    hues, tall = HUES[(s + 1) % 5], 90
    cx, cy = -2, 2
    tops = [57, 64, 71, 63, 69, 74, 66, 71, 61, 54]
    if k.far:
        foot(k, rect(-48, 48, -48, 48), 36, tall, PIERS, ROOF)
        f = random.Random(s + 21)
        for i in range(5):
            z = max(tops[2 * i: 2 * i + 2]) + 3 - (6 if i in (0, 4) else 0)
            mass(k, sector(cx, cy, 30, 45, -25 + 62 * i, 36.5 + 62 * i, 2), 34, z, (STONE, PIERS)[i % 2], (MACHINE, ROOF, PLATES, ROOF, DECK)[i])
            with laid(k):
                for j in range(4):
                    a = math.radians(-25 + 62 * i + 15.5 * j + 7.7)
                    with k.at(cx + 36.5 * math.cos(a), cy + 36.5 * math.sin(a), 0, a + PI / 2):
                        quilt(k, (-5, 5, -5.5, 5.5), z, 1, f)
        for x, y, z in ((41, 41, 40), (-41.4, 41.4, 45), (-41.4, -41, 38)):
            mass(k, square(x, y, 12.2), 34, z, PIERS, MACHINE)
        with laid(k):
            # The arena in rings of its own colours, a stage, the crowd's stalls in the gap.
            skin(k, ring(cx, cy, 27.5, 8, .2), 43, ROOF)
            skin(k, ring(cx - 1, cy + 1, 18, 7), 44, PLATES)
            for q, m in (((-19, -8, -13, 1), SHELL), ((4, 15, 4, 17), HULL), ((-10, 1, 11, 19), MACHINE), ((2, 14, -20, -11), MACHINE), ((16, 30, -26, -17), SHELL), ((22, 38, -36, -28), HULL), ((36, 46, -46, -36), PLATES), ((12, 22, -45, -39), STONE), ((38, 46, -26, -14), MACHINE), ((-34, -18, -47, -41), SHELL)):
                skin(k, rect(*q), 45, m)
    else:
        foot(k, rect(-48, 48, -48, 48), 36, tall, PIERS, ROOF)
        with k.heap("cut"):
            k.lathe([(30, 20), (30, 60)], k.by(24, 12, 8), [STONE], (cx, cy), UNDER)
    with laid(k):
        q, h = 7.0, 5.2
        for a in range(4):
            with k.at(cx, cy, 0, a * PI / 2 + .35), k.wall((-q, -q), (q, -q)):
                (pane if k.far else board)(k, (0, 45, .1), (2 * q, 0, 0), (0, 2 * h, 0), SCREEN, (1, 4, 2, 0)[a], (7, 7 * h / q), *(() if k.far else (.4,)))
                if not k.far:
                    k.box(-.4, 2 * q + .4, 44.3, 44.9, -.6, .6, TRIM)
                    k.box(-.4, 2 * q + .4, 45.1 + 2 * h, 45.8 + 2 * h, -.6, .6, TRIM)
        if k.far:
            with k.at(cx, cy, 0, .35):
                skin(k, rect(-q, q, -q, q), 45 + 2 * h, MACHINE)
            return
        with k.at(cx, cy, 0, .35):
            stand(k, -q + .5, q - .5, -q + .5, q - .5, 45.5, 45.3 + 2 * h, MACHINE, ROOF)
        for i in range(10):
            a0 = -25 + 31 * i
            o = sector(cx, cy, 30.4, 45, a0, a0 + 31, 3)
            on = [1, 1, 1, 3 if i == 9 else 0, 2, 2, 2, 4 if i == 0 else 0]
            o, z = pile(k, o, 35.5, tops[i], r, on, .40, hues[i % 2], 1.6)
            kerb(k, o, z)
            a = math.radians(a0 + 15.5)
            with k.at(cx + 37.6 * math.cos(a), cy + 37.6 * math.sin(a), 0, a + PI / 2):
                kind = (landing, town, glass, tanks, town, slats, coolers, garden, town, market)[i]
                kind(k, 17.5 if kind is not landing else 13, 11.6, z, r, hues[i % 2])
            x, y = cx + 46.6 * math.cos(math.radians(a0)), cy + 46.6 * math.sin(math.radians(a0))
            if i % 3 == 0:
                post(k, x, y, 3.6, 20, tops[i] - 5, r, hues[i // 3 % 2])
        # The steps, the floor, the stage.
        n = k.by(24, 12, 8)
        k.hoop([(18, 19), (30.2, 19), (30.2, 34), (26, 34), (26, 30), (22, 30), (22, 26), (18, 26)], n, [TRIM, TRIM, DECK, STONE, DECK, STONE, DECK, STONE], (cx, cy))
        if k.near:
            s_ = k.heaps[k.into][-1]
            s_.f = [f for j, f in enumerate(s_.f) if j % 8 > 1]
        k.lathe([(18.4, 19.8), (18.4, 20.3)], n, TRIM, (cx, cy), DECK, 0, (0,))
        k.lathe([(6.5, 20), (6.5, 21.6)], k.by(16, 8, 6), PLATES, (cx, cy), DECK, 0, (0,))
        for rad, z, hue in ((25.94, 32.9, 0), (21.94, 28.9, 1), (17.94, 24.6, 0)) if k.near else ((25.9, 32.9, 0),):
            o = ring(cx, cy, rad, n)
            for a, b in sides(o):
                with k.wall(b, a):
                    pane(k, (.05, z, .08), (math.dist(a, b) - .1, 0, 0), (0, k.by(.3, .5, 1), 0), TUBE, hues[hue], (1, 1))
        for a in (40, 95, 150, 205, 260):
            # Stairs down through the steps.
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            if k.near:
                flight(k, (cx + 17 * c, cy + 17 * d), (cx + 29 * c, cy + 29 * d), 2.2, 22, 34.6, 9)
        for i, a in enumerate((20, 110, 200, 290)):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            cable(k, (cx + 8.5 * c, cy + 8.5 * d, 56), (cx + 34 * c, cy + 34 * d, (62, 64, 72, 58)[i]), 1.5, k.by(.16, .2, .3), k.by(5, 2, 1))
        # The gap: two pylons, the name between them, steps up from the street.
        a, b = math.radians(-27), math.radians(-73)
        g = [(cx + 45 * math.cos(t), cy + 45 * math.sin(t)) for t in (b, a)]
        for i, (x, y) in enumerate(g):
            pylon(k, x, y, 4.4, 30, 58, r, hues[i])
        l = math.dist(*g)
        with k.wall(*g):
            board(k, (3, 50, .5), (l - 6, 0, 0), (0, 4.6, 0), LETTERS, hues[0], (round((l - 6) / 4.6), 1), .5, True)
            for y in (49.2, 55.1):
                k.box(2, l - 2, y, y + .6, -.3, .9, TRIM)
        with k.at(cx, cy, 0, math.radians(-50)):
            # Before the gap those who sell to those who wait.
            with k.at(39, -1, 0, PI / 2):
                market(k, 20, 8, 36, r, hues[1])
            with k.at(54, 1, 0, PI / 2):
                garden(k, 17, 7, 36, r, hues[0])
        for (x, y), kind, z in (((39.5, 39.5), town, 38), ((-40.3, 40.3), tanks, 43), ((-40.3, -39), garden, 37)):
            stand(k, x - 7.4, x + 7.4, y - 7.4, y + 7.4, 36, z, PIERS, ROOF)
            with k.at(x, y):
                kind(k, 13, 13, z, r, hues[0])
        shops(k, (47, -34), (47, -47), 36, r, hues)
        flanks(k, 12, 36, r, hues, k.by(7, 5, 0), 56, .22, [(i, *q, 36) for i in range(4) for q in ((-48, -17), (13, 48))])
        scatter(k, cx - 12, cx + 12, cy - 12, cy - 7.5, 20.3, r, 7)


def bloc3(k, p, s):
    """The house of screens: two great racks face to face, joined half way by a third that stands on its gate; on
    one side of it steps as wide as the square, on the other a basin with stalls on its islands."""
    r = random.Random(s * 19 + 3)
    hues, tall = HUES[(s + 4) % 5], 90
    foot(k, rect(-48, 48, -48, 48), k.by(22, 22, 42), tall, PIERS, k.by(DECK, DECK, ROOF))
    west, east = ([-E, -23, 3, 27, E], [66, 75, 71, 62]), ([-E, -25, -3, 20, E], [61, 56, 66, 58])
    if k.far:
        f = random.Random(s + 31)
        for x0, x1, (cuts, tops), over in ((-E, -24, west, (PLATES, ROOF, MACHINE, DECK)), (23, E, east, (ROOF, MACHINE, PLATES, ROOF))):
            for i in range(4):
                mass(k, rect(x0, x1, cuts[i], cuts[i + 1]), 40, tops[i] + 5, (STONE, PIERS)[i % 2], over[i])
                with laid(k):
                    quilt(k, (x0, (x0 + x1) / 2, cuts[i], cuts[i + 1]), tops[i] + 5, 2, f)
                    quilt(k, ((x0 + x1) / 2, x1, cuts[i], cuts[i + 1]), tops[i] + 5, 2, f)
        mass(k, rect(-25, 24, -8, 14), 47, 63, PLATES, MACHINE)
        mass(k, rect(-25, 24, 32, 38.5), 48, 54.5, STONE, HULL)
        with laid(k):
            quilt(k, (-24, 23, -8, 4), 63, 4, f)
            quilt(k, (-24, 23, 3, 14), 63, 5, f)
            quilt(k, (-24, 23, -47, -28), 43, 3, f, (DECK, PLATES, MACHINE))
            quilt(k, (-24, 23, -29, -9), 45, 4, f, (MACHINE, PLATES, SHELL, HULL))
            quilt(k, (-24, 23, 14, 32), 44, 4, f, (PLATES, MACHINE, SHELL, HULL))
            quilt(k, (-24, 23, 39, 47), 44, 3, f, (HULL, PLATES, SHELL))
    else:
        mass(k, rect(-E, -24.5, -E, E), 20, 38)
        mass(k, rect(23.5, E, -E, E), 20, 36)
        mass(k, rect(-25.5, -9, -6, 12), 20, 48, PLATES)
        mass(k, rect(10, 24.5, -6, 12), 20, 48, PLATES)
    with laid(k):
        for (a, b), y0, y1, z0, z1, w in (((-21.6, 1), -38, -14, 42, 57, 4), ((20.6, -1), -14, -36, 40, 53, 1)):
            with k.wall((a, y0), (a, y1)):
                if k.far:
                    pane(k, (0, z0, .6), (abs(y1 - y0), 0, 0), (0, z1 - z0, 0), SCREEN, w, (7, 5))
                else:
                    screen(k, 0, abs(y1 - y0), z0, z1, .6, w)
        if k.far:
            return
        for (cuts, tops), x0, x1, look in ((west, -E, -24.5, 1), (east, 23.5, E, 3)):
            for i in range(4):
                on = [0] * 4
                on[look], on[4 - look] = 1, 2
                if i in (0, 3):
                    on[(0, 0, 0, 2)[i]] = 2
                o, z = pile(k, rect(x0, x1, cuts[i], cuts[i + 1]), (37.5, 35.5)[look > 1], tops[i], r, on, .40, hues[i % 2], 1.7, low={1: 24})
                kerb(k, o, z)
                kinds = ((glass, town), (tanks, town), (landing, coolers), (garden, slats)) if look == 1 else ((town, slats), (market, coolers), (glass, tanks), (town, garden))
                a, b = o[look], o[(look + 1) % 4]
                row(k, a, b, 10.8, z, r, kinds[i][:1], hues[0], 40)
                a, b = o[4 - look], o[(5 - look) % 4]
                row(k, a, b, 10.8, z, r, kinds[i][1:], hues[1], 40)
        # The gate, and what is over it.
        o, z = pile(k, rect(-24, 23, -7.5, 13.5), 47.5, 63, r, (1, 0, 2, 0), .8, hues[1], 1.4)
        kerb(k, o, z)
        row(k, (-22, -6), (22, -6), 17, z, r, (market, plant, town), hues[0], 14)
        for y, a, b in ((-9.4, -9, 10), (15.4, 10, -9)):
            tube(k, (a, y, 47.3), (b, y, 47.3), .2, hues[0])
            with k.wall((a, y), (b, y)):
                board(k, (2.5, 48.6, 1.6), (14, 0, 0), (0, 3.6, 0), LETTERS, hues[0], (4, 1), .5)
        for i in range(k.by(6, 3, 0)):
            y = lerp(-6, 12, i / k.by(5, 2, 1))
            tube(k, (-8.7, y, 23), (-8.7, y, 47), k.by(.12, .2, .3), hues[1])
            tube(k, (9.7, y, 23), (9.7, y, 47), k.by(.12, .2, .3), hues[1])
        # The steps.
        flight(k, (-.5, -46.5), (-.5, -12), 47, 22.4, 32, k.by(16, 6, 3))
        stand(k, -24, 23, -12.2, -6, 21, 32, STONE, DECK)
        if k.near:
            for i in range(4):
                y = -46.4 + 34.5 / 4 * i
                with k.wall((-24, y), (23, y)):
                    pane(k, (.2, 22.5 + 2.4 * i, .06), (46.6, 0, 0), (0, .22, 0), TUBE, hues[i % 2], (1, 1))
            for x, y in ((-14, -30), (13, -22), (-8, -18)):
                with k.at(x, y):
                    yard(k, 9, 6, 22.4 + 9.6 * (y + 46.5) / 34.5 + .4, r, hues[0])
            scatter(k, -7, 8, -16, -8, 32, r, 6)
        shops(k, (-23.4, 14), (-23.4, 46), 22, r, hues, 3.4)
        shops(k, (22.4, 46), (22.4, 14), 22, r, hues, 3.4)
        for x in (-19, 18):
            with k.at(x, -44.6, 0, -PI / 2), k.wall((0, -1), (0, 1)):
                blade(k, 1, 26, 46, -1.6, 3.2, hues[x > 0], .5)
            stand(k, x - .4, x + .4, -44.9, -44.2, 21, 47, TRIM)
        # The basin.
        for a, b, c, d in ((-19, 18, 17, 18), (-19, 18, 44, 45), (-19, -18, 18, 44), (17, 18, 18, 44)):
            stand(k, a, b, c, d, 21.9, 23.3, STONE, DECK)
        stand(k, -18, 17, 18, 44, 21.9, 22.7, STONE, WATER)
        for x, y, w, d, kind in ((-10, 25, 11, 8, market), (8, 30, 12, 9, yard), (-7, 38, 13, 7, town)):
            stand(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, 22.6, 23.4, TRIM, DECK)
            with k.at(x, y):
                kind(k, w - 1, d - 1, 23.4, r, hues[1])
        stand(k, -1.6, 1.6, 17, 44, 22.65, 23.5, TRIM, DECK)
        span(k, (-26, 34), (25, 37), 6, 50, 1, r, hues[0], .7, (slats, town))
        flanks(k, 14, 36, r, hues, k.by(7, 5, 0), 58, .2, ((0, -24, 23, 22), (2, -24, 23, 22)))


# ---- In the place of the terraces: homes ----

def bloc4(k, p, s):
    """The slanting street: a deep lane cuts the block from corner to corner, with a small square where it breaks its
    line; from both its banks the houses climb away in long steps, each roof the garden of the next."""
    r = random.Random(s * 23 + 4)
    hues, tall, c = HUES[(s + 2) % 5], 100, math.sqrt(.5)
    foot(k, rect(-48, 48, -48, 48), k.by(18, 18, 33), tall, PIERS, k.by(DECK, DECK, ROOF))

    def strip(u0, u1, v0, v1):
        """u along the lane, v across it to the north-west."""
        o = rect(-E, E, -E, E)
        for nx, ny, d in ((c, c, u0), (-c, -c, -u1), (-c, c, v0), (c, -c, -v1)):
            o = clip(o, nx, ny, d) if o else o
        return o
    #         along,    middle of the lane, the steps (from, to, height) to one side and to the other
    halves = (((-70, -2), -8, ((7.5, 18, 43), (18, 30, 55), (30, 43, 66), (43, 70, 75)), ((7.5, 18, 40), (18, 31, 52), (31, 70, 61))),
              ((-2, 70), 5, ((7.5, 18, 47), (18, 29, 60), (29, 42, 71), (42, 70, 81)), ((7.5, 19, 37), (19, 33, 47), (33, 70, 56))))
    for (u0, u1), m, up, down in halves:
        a = .4 if u0 < -10 else 0
        if k.far:
            f = random.Random(s + 41 + int(a > 0))
            low, high = up[0][2] + 6, up[3][2] - 1
            mass(k, strip(u0, u1 + a, m + up[0][0], m + up[1][1]), 28, low, PIERS, (ROOF, PLATES)[a > 0])
            mass(k, strip(u0, u1 + a, m + up[2][0], 70), 28, high, STONE, (MACHINE, ROOF)[a > 0])
            mass(k, strip(u0, u1 + a, -70, m - down[0][1]), 28, down[2][2] + 4, PIERS, (DECK, ROOF)[a > 0])
            mass(k, strip(u0, u1 + a, m - down[0][1] - .5, m - 7.5), 28, down[0][2] + 3, PLATES, PLATES)
            with laid(k), k.at(turn=PI / 4):
                for v0, v1, z, n in ((m + 7.5, m + 18, low, 4), (m + 18, m + 30, low, 3), (m + 31, m + 42, high, 2), (m + 43, m + 52, high, 1), (m - 18, m - 8, down[0][2] + 3, 4), (m - 31, m - 19, down[2][2] + 4, 3), (m - 44, m - 32, down[2][2] + 4, 2)):
                    e = 65 - max(abs(v0), abs(v1))
                    if e > 6:
                        quilt(k, (max(u0, -e) + .5, min(u1, e) - .5, v0, v1), z, n, f)
                quilt(k, (max(u0, -54), min(u1, 54), m - 7, m + 7), 35, 3, f, (PLATES, MACHINE, SHELL, HULL))
        else:
            mass(k, strip(u0, u1 + a, m + 7.5, 70), 16, 32)
            mass(k, strip(u0, u1 + a, -70, m - 7.5), 16, 30)
    kinds = [garden, town, glass, town, market, slats, town, plant, tanks, town, glass, coolers, landing, town]
    with laid(k):
        n = 0
        for (u0, u1), m, up, down in halves if not k.far else ():
            for side, steps in ((1, up), (-1, down)):
                before = 0
                for j, (v0, v1, top) in enumerate(steps):
                    o = strip(u0, u1, m + v0, m + v1) if side > 0 else strip(u0, u1, m - v1, m - v0)
                    on = []
                    for (ax, ay), (bx, by) in sides(o):
                        l = math.dist((ax, ay), (bx, by))
                        nx, ny = (by - ay) / l, (ax - bx) / l
                        rim = max(abs(ax + bx), abs(ay + by)) / 2 > E - .1
                        on.append(2 if rim else 1 if (c * ny - c * nx) * side < -.9 else 3 if abs(c * nx + c * ny) > .9 else 0)
                    o, z = pile(k, o, 29.5 if side < 0 else 31.5, top, r, on, .25, hues[(j + (side > 0)) % 2], 1.2, low={1: before - 1, 3: top - 13})
                    kerb(k, o, z)
                    i = on.index(1)
                    a, b = o[i], o[(i + 1) % len(o)]
                    l = math.dist(a, b)
                    x, y = (b[0] - a[0]) / l, (b[1] - a[1]) / l
                    # (Its ends are cut aslant by the rim: each row behind is shorter.)
                    f, g = [on[q % len(o)] == 2 for q in (i - 1, i + 1)]
                    d = 0.0
                    while d < min(v1 - v0, 24) - 5:
                        deep = v1 - v0 - 1.5 if v1 - v0 < 16 else 10.5
                        u, v = .6 + (d + deep) * f, l - .6 - (d + deep) * g
                        if v - u < 5:
                            break
                        row(k, (a[0] + x * u - y * d, a[1] + y * u + x * d), (a[0] + x * v - y * d, a[1] + y * v + x * d), deep, z, r, kinds[(n + int(d)) % 14:] + kinds, hues[j % 2], 14)
                        d += deep
                    before, n = top, n + 3
        with k.at(turn=PI / 4):
            # The lane: shops on both banks, bridges, names hung over it.
            if not k.far:
                shops(k, (-2, -.5), (-56, -.5), 18, r, hues, 3.4)
                shops(k, (-56, -15.5), (-2, -15.5), 18, r, hues, 3.4)
                shops(k, (56, 12.5), (-2, 12.5), 18, r, hues, 3.4)
                shops(k, (-2, -2.5), (54, -2.5), 18, r, hues, 3.4)
                for x, m, z, w in ((-44, -8, 33, 3), (-24, -8, 40, 4.5), (17, 5, 35, 5), (38, 5, 30, 3)):
                    span(k, (x, m - 8.5), (x + 1.5, m + 8.5), w, z, 1 if w > 4 else .1, r, hues[x > 0], .7, (), PLATES)
            for i, (x, y, side) in enumerate(((-34, -.7, 1), (-12, -15.3, -1), (8, 12.3, 1), (30, -2.3, -1))):
                if not k.far and (k.near or i % 2):
                    with k.at(x, y, 0, PI if side < 0 else 0), k.wall((-1, 0), (1, 0)):
                        blade(k, 1, 24, 40 + 3 * i, .6, 2.4, hues[i % 2], .4)
            if k.near:
                for i in range(9):
                    x = -52 + 13 * i
                    m = -8 if x < -2 else 5
                    lanterns(k, (x, m - 7.1, 27), (x + 3, m + 7.1, 28), 1.4, 6, .24)
        o = rect(-50, 50, -50, 50)
        if not k.far:
            post(k, -42, 42, 4.6, 78, 85, r, hues[0])
            post(k, 12, 50, 4.2, 0, 72, r, hues[1])
            post(k, -50, -6, 4.2, 0, 62, r)
        flanks(k, 12, 31, r, hues, k.by(8, 5, 1), 60, .12, ((0, -48, -26, 18), (0, -26, -8, 38), (1, 28, 48, 36), (2, 30, 48, 18), (3, -48, -25, 42)))


def bloc5(k, p, s):
    """The comb: a tall back to the north, four long arms of flats that go down in steps to the south, none as long
    as another; between them glass houses, a canal, an orchard under lamps."""
    r = random.Random(s * 29 + 5)
    hues, tall = HUES[(s + 3) % 5], 100
    foot(k, rect(-48, 48, -48, 48), k.by(26, 26, 41), tall, PIERS, k.by(DECK, DECK, ROOF))
    arms = [((-E, -32), (28, 5, -21, -E), (71, 61, 50)), ((-19, -5), (28, 4, -27), (66, 54)), ((7, 21), (28, 2, -24, -E), (76, 66, 55)), ((34, E), (28, 6, -15), (62, 51))]
    back = ((-E, -25, 72), (-25, 0, 82), (0, 24, 76), (24, E, 69))
    if k.far:
        f = random.Random(s + 51)
        for i, (x0, x1, top) in enumerate(((-E, -25, 81), (-25, 0, 86), (0, E, 80.5))):
            mass(k, rect(x0, x1, 27.8, E), 36, top, (STONE, PIERS)[i % 2], (PLATES, ROOF, MACHINE)[i])
            with laid(k):
                quilt(k, (x0, x1, 28, 38), top, 2 + (i == 2), f)
                quilt(k, (x0, x1, 38, E), top, 2 + (i == 2), f)
        for i, ((x0, x1), ys, tops) in enumerate(arms):
            low = tops[1] - (0 if i % 2 else 3)
            mass(k, rect(x0, x1, ys[1], 28), 36, tops[0], (PIERS, STONE)[i % 2], (ROOF, DECK, PLATES, MACHINE)[i])
            mass(k, rect(x0, x1, ys[-1], ys[1]), 36, low, (STONE, PIERS)[i % 2], (MACHINE, ROOF, DECK, PLATES)[i])
            with laid(k):
                quilt(k, (x0, x1, ys[1], 28), tops[0], 2, f)
                quilt(k, (x0, x1, ys[-1], ys[1]), low, len(tops), f)
        with laid(k):
            # Between the arms: glass, water and what bridges it, an orchard; a low town where two of them stop short.
            for y in (-36, -13, 10):
                pane(k, (-31, y - 10, 44), (11, 0, 0), (0, 20, 0), TUBE, GROW, (11, 20))
            quilt(k, (-4.5, 6.5, -47, 27), 47, 5, f, (PLATES, MACHINE, SHELL, HULL))
            quilt(k, (21.5, 33.5, -47, 27), 47, 5, f, (HULL, PLATES, MACHINE, SHELL))
            quilt(k, (-19, -5, -47, -29), 44, 2, f)
            quilt(k, (34, 47, -47, -16), 44, 3, f)
    else:
        mass(k, rect(-E, E, 28, E), 20, 42)
        for (x0, x1), ys, tops in arms:
            mass(k, rect(x0, x1, ys[-1], 29), 20, 38, PLATES)
    kinds = [town, garden, glass, slats, town, market, tanks, town, coolers, garden]
    with laid(k):
        n = 0
        for i, (x0, x1, top) in enumerate(back if not k.far else ()):
            o, z = pile(k, rect(x0, x1, 28, E), 41.5, top, r, (1, 2 if i == 3 else 0, 2, 2 if i == 0 else 0), .33, hues[i % 2], 1.5, low={1: (44, 60, 60, 56)[i]})
            kerb(k, o, z)
            row(k, o[2], o[3], 9, z, r, ((coolers, town), (dishes, plant), (tanks, town), (slats, town))[i], hues[0])
            row(k, o[0], o[1], 9, z, r, ((garden, town), (town, landing), (glass, glass), (market, garden))[i], hues[1])
        for i, ((x0, x1), ys, tops) in enumerate(arms if not k.far else ()):
            for j, top in enumerate(tops):
                last = j == len(tops) - 1
                o, z = pile(k, rect(x0, x1, ys[j + 1], ys[j]), 37.5, top, r, (3, 1 if i < 3 else 2, 0, 1 if i else 2), .15, hues[(i + j) % 2], 1.4, low={3: 0 if last else tops[j + 1] - 1})
                kerb(k, o, z)
                row(k, o[3], o[0], x1 - x0 - 1, z, r, kinds[n % 10:] + kinds, hues[j % 2], 12)
                n += 3
            if k.near:
                # Steps of iron from one roof to the next.
                for j in range(len(tops) - 1):
                    k.bar((x0 + 2, ys[j + 1] - 8, tops[j + 1]), (x0 + 2, ys[j + 1], tops[j]), 1.4, .35, TRIM)
        if not k.far:
            # Between the arms: violet, water, green.
            for y in (-36, -12, 12):
                with k.at(-25.5, y):
                    stand(k, -5.6, 5.6, -10.5, 10.5, 26, 30, PLATES, ROOF)
                    glass(k, 11, 21, 30, r, hues[0])
            stand(k, -4.3, 6.3, -46, 27, 25.9, 27, STONE, WATER)
            for y, z in ((-34, 31), (-8, 36), (15, 33)):
                k.box(-5.4, 7.4, y - 1.1, y + 1.1, z, z + .5, PLATES, DECK)
                tube(k, (-5, y - 1.2, z), (7, y - 1.2, z), k.by(.1, .16, .2), hues[1])
            for y in (-38, -20, 2, 20):
                stand(k, *((-1, 2.6) if y % 4 else (1, 4.5)), y - 4, y + 4, 26.9, 27.9, r.choice(PAINTS), TRIM)
                if k.near:
                    stand(k, .4, 2.4, y - 2.6, y + 2, 27.8, 30.2, r.choice((SHELL, HULL, STONE)), ROOF)
            with k.at(27.5, 9):
                garden(k, 11, 12, 26, r, hues[1])
            with k.at(27.5, -15):
                slats(k, 11, 12, 26, r, hues[1])
            with k.at(27.5, -2.5):
                yard(k, 11, 8, 26, r, hues[0])
            for q, z, kind, w, d in (((-20, -4.5, -E, -29), 35, landing, 14, 14), ((33, E, -E, -17), 33, town, 13, 27), ((22, 32, -E, -25), 30, market, 9, 18)):
                stand(k, *q, 25.9, z, PIERS, ROOF)
                with k.at((q[0] + q[1]) / 2, (q[2] + q[3]) / 2):
                    kind(k, w, d, z, r, hues[0])
            for x0, x1, y, z, up in ((-33, -18, 16, 46, 2), (6, -6, -10, 44, 1), (20, 35, 11, 43, 2)):
                span(k, (x0, y), (x1, y), 5.5, z, up, r, hues[x0 > 0], .7, (town,))
            shops(k, (-4.4, 27.9), (6.4, 27.9), 26.9, r, hues, 3.4)
            post(k, -25.5, 24, 5, 26, 78, r, hues[0])
            post(k, 27, 26, 4.4, 26, 66, r, hues[1])
            with k.wall((-24, 26.2), (-4, 26.2)):
                screen(k, 3, 17, 61, 77, 1.6, 2)
        flanks(k, 10, 37, r, hues, k.by(8, 5, 1), 62, .1, ((0, -32, -19, 29), (0, -19, -5, 35), (0, -5, 7, 26), (0, 21, 33, 30), (0, 33, 48, 33), (1, -48, -16, 33), (3, -48, -21, 49)))


def bloc6(k, p, s):
    """The moon: one long house bent round a lagoon in the air, thick in the middle and high there, thin and low at
    its two horns; on the water rafts, houses on them, an island for the ships."""
    r = random.Random(s * 31 + 6)
    hues, tall = HUES[(s + 1) % 5], 100
    foot(k, rect(-48, 48, -48, 48), 30, tall, PIERS, k.by(WATER, WATER, ROOF))
    n, tops = 10, (47, 53, 62, 71, 80, 87, 78, 69, 58, 48)

    def bank(a, d=0.0):
        """Where the house meets the water, seen from the middle of its outer side."""
        t = math.radians(a)
        x, y = math.cos(t), math.sin(t)
        f, g = 0 - 7, 2 + 9
        b = x * f + y * g
        q = -b + math.sqrt(b * b - f * f - g * g + 34 * 34)
        return (x * (q - d), 2 + y * (q - d))
    # The dyke: a broad quay that closes the lagoon on the side of the void.
    dyke = [(-33, -46), (46, -46), (46, 8), (39, 8), (35, -13), (25, -18), (23, -33), (4, -35), (-3, -40), (-33, -39)]
    rim = lambda a: (45.2 * math.cos(math.radians(a)), 2 + 45.2 * math.sin(math.radians(a)))
    at = [-6 + 25.6 * i for i in range(n + 1)]

    def piece(a0, a1, m):
        return [rim(lerp(a0, a1, i / m)) for i in range(m + 1)] + [bank(lerp(a0, a1, i / m)) for i in range(m, -1, -1)]
    if k.far:
        f = random.Random(s + 61)
        for i in range(5):
            z = (tops[2 * i] + tops[2 * i + 1]) / 2 + 3
            mass(k, piece(at[2 * i], at[2 * i + 2], 2), 28, z, (STONE, PIERS)[i % 2], (DECK, ROOF, PLATES, MACHINE, ROOF)[i])
            with laid(k):
                for j in range(4):
                    a = lerp(at[2 * i], at[2 * i + 2], (j + .5) / 4)
                    u, v = rim(a), bank(a)
                    d = math.dist(u, v)
                    with k.at((u[0] + v[0]) / 2, (u[1] + v[1]) / 2, 0, math.radians(a) + PI / 2):
                        quilt(k, (-4.6, 4.6, -d * .42, d * .42), z, 2 if d > 13 and j % 2 else 1, f)
        for q, z in ((rect(-E, -34, 34, E), 45), (rect(34, E, 33, E), 40), (rect(-E, -34, -E, -27), 37)):
            mass(k, q, 28, z, PIERS, PLATES)
        with laid(k):
            # The dyke, the rafts and what ties them: a town across the mouth of the lagoon.
            # (Of the water only what no quay, no raft and no shade of the house takes.)
            skin(k, [(-15, -22), (1, -24), (12, -14), (30, -12), (28, 6), (12, 15), (-6, 12), (-20, -2)], 31, WATER)
            for q, m in (((-17, 1, -38, -24), MACHINE), ((-20, -6, -18, -4), SHELL), ((-3, 9, -14, -3), PLATES), ((25, 39, -15, -2), HULL), ((2, 12, 5, 16), ROOF), ((28, 45, -44, -28), PLATES), ((-30, -19, -46, -33), HULL), ((31, 36, -28, -15), DECK), ((-14, -9, -25, -17), DECK), ((1, 9, -32, -27), DECK), ((23, 30, -36, -30), SHELL), ((13, 25, 1, 10), SHELL), ((8, 24, -36, -19), DECK), ((-9, 9, -47, -39), PLATES), ((38, 47, -26, -14), ROOF), ((14, 27, -47, -38), MACHINE), ((-20, -10, -3, 7), ROOF)):
                skin(k, rect(*q), 32 + f.uniform(0, .9), m)
    else:
        mass(k, piece(at[0], at[-1], k.by(20, 10, 5)), 24, 41)
        for q, z in ((rect(-E, -30, 30, E), 45), (rect(33, E, 32, E), 38), (rect(-E, -33, -E, -26), 35)):
            mass(k, q, 24, z)
    with laid(k):
        for i in range(n if not k.far else 0):
            on = [2, 2, 3 if i == n - 1 else 0, 1, 1, 3 if i == 0 else 0]
            o, z = pile(k, piece(at[i], at[i + 1], 2), 40.5, tops[i], r, on, .8, hues[i % 2], 1.5)
            kerb(k, o, z)
            # (From the bank, the only side that is never too short.)
            a, b = bank(at[i]), bank(at[i + 1])
            deep = math.dist(a, rim(at[i])) * .5 + math.dist(b, rim(at[i + 1])) * .5
            m, l = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.dist(a, b)
            t = math.radians((at[i] + at[i + 1]) / 2)
            kind = (yard, town, garden, glass, town, dishes, coolers, town, garden, yard)[i]
            with k.at(m[0], m[1], 0, t - PI / 2):
                # Along the water a walk, behind it what people keep there.
                with k.at(0, 2.4):
                    if deep > 13:
                        stand(k, -l / 2 + .8, l / 2 - .8, -1.5, 1.5, z, z + .15, PLATES, DECK)
                with k.at(0, (deep if deep < 13 else deep - 1) / 2 + .8):
                    kind(k, l, deep - (11 if deep > 13 else 3.5), z, r, hues[i % 2])
            if deep > 13:
                for a, b, some in ((o[0], o[1], (town, tanks)), (o[1], o[2], (slats, town))):
                    row(k, a, b, 6, z, r, some[i % 2:], hues[0], 14)
            # Where it steps down, its side looks out over the next roof.
            for e, j in ((2, i + 1), (5, i - 1)):
                if 0 <= j < n and tops[j] < tops[i] - 4:
                    front(k, o[e], o[(e + 1) % 6], tops[j] + 1, tops[i] - .4, r, .7)
        if k.far:
            k.box(6, 26, -34, -16, 29.5, 33, PLATES, DECK)
            return
        # The quay under it, its shops lit over the water.
        m = k.by(20, 10, 5)
        for i in range(m):
            a0, a1 = lerp(at[0], at[-1], i / m), lerp(at[0], at[-1], (i + 1) / m)
            q = [bank(a0, -.5), bank(a1, -.5), bank(a1, 4), bank(a0, 4)]
            k.loft([(q, 29.8), (q, 31.2)], TRIM, DECK, TRIM)
            less(k, -2)
            shops(k, bank(a1, .1), bank(a0, .1), 31.2, r, hues, 3.4)
            if k.near:
                line(k, q[2], q[3], 30.7, hues[i // 3 % 2])
        k.loft([(dyke, 29.8), (dyke, 30.7)], TRIM, DECK, TRIM)
        less(k, -2)
        # The weir: two sides of it are open to the void.
        for a, b, c, d in ((-33, E, -E, -45.8), (45.8, E, -45.8, 4)):
            stand(k, a, b, c, d, 29.9, 31.6, STONE, DECK)
        tube(k, (-32, -47.8, 31), (47, -47.8, 31), k.by(.12, .2, .3), hues[0])
        tube(k, (47.8, -47, 31), (47.8, 3, 31), k.by(.12, .2, .3), hues[0])
        for x, y, w, d, t, kind in ((-8, -31, 15, 11, .3, town), (-12, -10, 12, 9, -.4, town), (4, -8, 9, 7, .5, market), (32, -9, 11, 9, .15, town), (11, 10, 13, 8, .1, yard), (36, -36, 12, 12, 0, tanks), (-22, -39, 8, 9, 0, garden), (19, 5, 11, 8, .4, slats), (-1, -43, 15, 6.5, 0, market), (20, -42.4, 12, 6.5, 0, town), (42.4, -20, 7, 11, 0, town), (-15, 2, 9, 9, .5, town)):
            with k.at(x, y, 0, t):
                stand(k, -w / 2, w / 2, -d / 2, d / 2, 29.9, 31.0, PLATES, DECK)
                if k.near:
                    line(k, (-w / 2, -d / 2), (w / 2, -d / 2), 30.4, hues[x > 0])
                kind(k, w - 1.4, d - 1.4, 31.0, r, hues[y > 0])
        with k.at(16, -27):
            stand(k, -8, 8, -8, 8, 29.8, 33, STONE, DECK)
            landing(k, 14.5, 14.5, 33, r, hues[1])
        for a, b in (((-8, -26), (-12, -14)), ((-6, -9), (0, -8)), ((8, -8), (13, 6)), ((9, -8), (27, -9)), ((24, -27), (36, -30)), ((-1, -30), (8, -28)), ((36, -13), (38, -30)), ((11, 13), (9, 22)), ((-17, -10), (-24, -8)), ((-15, -33), (-19, -37))):
            l = math.dist(a, b)
            with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                stand(k, 0, l, -.9, .9, 30.4, 30.95, TRIM, DECK)
        post(k, 32, 14, 4.4, 28, 62, r, hues[0])
        with k.at(32, 14, 0, PI), k.wall((2.1, -1), (2.1, 1)):
            blade(k, 1, 38, 60, .1, 3.4, hues[1], .5)
        for q, z, kind in (((-40, 40.4, 13, 12), 45, tanks), ((41, 41, 12, 11), 38, town), ((-40.6, -37, 12, 19), 35, town)):
            with k.at(q[0], q[1]):
                kind(k, q[2], q[3], z, r, hues[0])
        flanks(k, 8, 36, r, hues, k.by(7, 5, 0), 60, .4, ((0, -48, -33, 35), (0, -33, 48, 30), (1, -48, -6, 30), (1, 14, 32, 30), (1, 32, 48, 38), (2, 32, 48, 38), (2, 14, 32, 30), (2, -30, -14, 30), (2, -48, -30, 45), (3, 30, 48, 45), (3, 16, 30, 30), (3, -26, -10, 30), (3, -48, -26, 35)))


# ---- In the place of the works: plant ----

def walk(k, a, b, z, w, hue):
    """A footbridge of iron, a rail and a line of light along it."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(0, l, -w / 2, w / 2, z - .5, z, TRIM, DECK)
        if k.near:
            for s in (-1, 1):
                k.box(0, l, s * w / 2 - .05, s * w / 2 + .05, z + 1, z + 1.12, TRIM)
        tube(k, (0, -w / 2 - .1, z - .25), (l, -w / 2 - .1, z - .25), k.by(.1, .16, .2), hue)


def bloc7(k, p, s):
    """The gasworks somebody moved into: six drums of unlike girth on a floor of pipes. One still breathes in its cage,
    one is a well of flats, one a tower of cabins, one an open basin with its arm; a stack with rings of light."""
    r = random.Random(s * 37 + 7)
    hues, tall, z0 = HUES[(s + 2) % 5], 85, 30
    foot(k, rect(-48, 48, -48, 48), z0, tall, PLATES, ROOF)
    A, B, C, D, F, G = (-23.5, -22, 22.5, 60), (23, -28, 18, 51), (28, 13, 16, 66), (-17, 27, 18.5, 55), (39.5, 39, 7.5, 60), (5.5, 1, 4.6, 80)
    if k.far:
        for i, (x, y, q, z) in enumerate((A, B, C, D, F)):
            mass(k, ring(x, y, q, 7 if q > 10 else 4, .3), 28, z + (1, 5)[i % 2 == 0], (SHELL, STONE, PIERS, HULL, SHELL)[i], (SHELL, ROOF, MACHINE, HULL, PLATES)[i])
        mass(k, ring(G[0], G[1], G[2], 4, .3), 28, G[3], MACHINE)
        f = random.Random(s + 71)
        for x, y, w, d, h in ((9, 38, 24, 16, 41), (-41.5, 38, 11, 17, 38), (-41, 7, 12, 10, 39), (2, -39, 7, 15, 37)):
            mass(k, square(x, y, w, d), 28, h, STONE, MACHINE)
        with laid(k):
            skin(k, ring(A[0], A[1], 14, 8), A[3] + 6, PLATES)
            skin(k, ring(B[0], B[1], 10.5, 7), B[3] + 2, DECK)
            skin(k, ring(D[0], D[1], 16.5, 9), D[3] + 2, WATER)
            for x, y in ((B[0] - 10, B[1] + 8), (B[0] + 11, B[1] + 6), (B[0] + 1, B[1] - 14), (B[0] - 1, B[1] + 14)):
                quilt(k, (x - 4, x + 4, y - 3, y + 3), B[3] + 2, 1, f)
            quilt(k, (C[0] - 10, C[0] + 10, C[1] + 1, C[1] + 11), C[3] + 6, 3, f)
            quilt(k, (C[0] - 10, C[0] + 10, C[1] - 10, C[1] - 1), C[3] + 6, 2, f)
            quilt(k, (-2, 21, 30, 46), 41, 3, f)
            for q, n in (((40, 47, -47, -14), 3), ((-47, 0, -47, -45), 1), ((-4, 14, -20, -6), 2), ((-36, 5, 3, 8), 2), ((8, 14, 6, 26), 2), ((34, 47, 26, 32), 1), ((-47, -34, 13, 27), 1), ((42, 47, -12, 24), 2)):
                quilt(k, q, z0, n, f)
        return
    n = k.by(36, 12, 7)
    with laid(k):
        x, y, q, z = A
        # The one that breathes: a bell of sheet, the cage it slides in.
        k.lathe([(q - 1.5, z0 - .1), (q - 1.5, z - 9), (q - 2.6, z - 8.6), (q - 2.6, z - 3), (q * .6, z), (0, z + .8)], n, [SHELL, TRIM, SHELL, SHELL, PLATES], (x, y))
        less(k, -1)
        for h in (z0 + 9, z0 + 19, z + 1.5):
            k.hoop([(q - .9, h), (q + .3, h), (q + .3, h + .9), (q - .9, h + .9)], n, TRIM, (x, y))
        m = k.by(12, 6, 4)
        for i in range(m):
            a = TAU * i / m
            c, d = x + (q - .3) * math.cos(a), y + (q - .3) * math.sin(a)
            with k.at(c, d, 0, a):
                stand(k, -.55, .55, -.55, .55, z0, z + 4, TRIM)
                if k.near:
                    stand(k, -.3, .3, -.3, .3, z + 4, z + 4.8, LAMP)
                    e = TAU / m
                    f = ((q - .3) * (math.cos(e) - 1), (q - .3) * math.sin(e))
                    k.bar((0, 0, z0 + 10), (f[0], f[1], z0 + 19), .3, .3, TRIM)
                    less(k, 0, 1)
        if k.near:
            for a, b in sides(ring(x, y, q + .34, n)):
                line(k, a, b, z0 + 19.2, hues[0], .02)
            for i in range(7):
                a = TAU * i / 7
                with k.at(x, y, 0, a):
                    k.bar((2, 0, z + .95), (q * .6, 0, z + .15), .5, .4, TRIM)
                    k.bar((q * .6, 0, z + .15), (q - 2.6, 0, z - 2.8), .5, .4, TRIM)
            with k.at(x, y):
                stand(k, -2.5, 2.5, -2.5, 2.5, z + .3, z + 3.4, MACHINE, TRIM)
        # The well of flats.
        x, y, q, z = B
        k.lathe([(q - 1.2, z0 - .1), (q - 1.2, z), (q - 7, z), (q - 7, z0 + 3), (0, z0 + 3)], n, [PIERS, ROOF, STONE, DECK], (x, y), flags=(0,))
        less(k, -1)
        o = ring(x, y, q - 1.2, 12)
        for j, h in enumerate((z0 + 1, z0 + 9, z0 + 15)):
            for i, (a, b) in enumerate(sides(o)):
                if (i + j) % 6 != 5:
                    front(k, a, b, h, h + (7, 5, 5.6)[j], r, .8)
        o = ring(x, y, q - 7, 9)
        for i, (a, b) in enumerate(sides(o)):
            front(k, b, a, z0 + 8, z - .5, r, .5)
            if k.near:
                line(k, b, a, z0 + 7.2, hues[1])
        for i in range(6):
            a = TAU * i / 6 + .2
            with k.at(x + (q - 4) * math.cos(a), y + (q - 4) * math.sin(a), 0, a + PI / 2):
                (town, tanks, garden, town, coolers, town)[i](k, 11, 4.6, z, r, hues[0])
        with k.at(x, y):
            market(k, 12, 10, z0 + 3, r, hues[1])
        # The tower of cabins.
        x, y, q, z = C
        o, z = pile(k, ring(x, y, q, 10, .2), z0 - .1, z, r, [1] * 10, .85, hues[0], 1.4, (2, 3, 3), light=.6)
        kerb(k, o, z)
        with k.at(x, y, 0, .5):
            with k.at(-1, 5.6):
                town(k, 19, 9, z, r, hues[1])
            with k.at(0, -5):
                glass(k, 18, 8, z, r, hues[1])
        # The basin, its arm that turns.
        x, y, q, z = D
        k.lathe([(q, z0 - .1), (q, z), (q - 1.6, z), (q - 1.6, z - 1.5), (0, z - 1.5)], n, [HULL, TRIM, PLATES, WATER], (x, y))
        s_ = k.heaps[k.into][-1]
        s_.f = [(c, m_, 0, None) if m_ == WATER else (c, m_, g, uv) for c, m_, g, uv in s_.f]
        less(k, -1)
        for h in (z0 + 7, z0 + 15):
            k.hoop([(q - .1, h), (q + .7, h), (q + .7, h + .7), (q - .1, h + .7)], n, TRIM, (x, y))
        with k.at(x, y, 0, .7):
            k.box(-q + .6, q - .6, -.9, .9, z + .4, z + 1.1, TRIM, DECK)
            stand(k, -2.4, 2.4, -2.4, 2.4, z - 1.5, z + 3.6, MACHINE, ROOF)
            tube(k, (-q + 1, -1.05, z + .7), (q - 1, -1.05, z + .7), k.by(.12, .2, .3), hues[1])
            if k.near:
                for i in range(9):
                    for t in (-1, 1):
                        stand(k, t * (3 + 1.5 * i), t * (3 + 1.5 * i) + .3, -.7, .7, z - 1.5, z + .4, TRIM)
                        less(k, 0)
        for i in range(k.by(11, 4, 0)):
            a = TAU * i / 11 + .1
            with k.at(x, y, 0, a), k.wall((q - .05, -2), (q - .05, 2)):
                k.box(.3, 3.7, r.uniform(z0 + 1, z0 + 9), r.uniform(z0 + 13, z - 1.5), -1.2, r.uniform(.7, 1.6), r.choice((MACHINE, STONE, PLATES, SHELL)), TRIM)
        # A stack of tanks, and the stack.
        x, y, q, z = F
        for j, h in enumerate((z0, z0 + 11, z0 + 21)):
            k.lathe([(q - .9 * j, h - .1), (q - .9 * j, h + 8.6), (q - 1.8 - .9 * j, h + 9.8), (2.5, h + 11)], k.by(22, 8, 5), [(SHELL, HULL, SHELL)[j], TRIM, TRIM], (x, y))
        x, y, q, z = G
        k.lathe([(q + 2, z0 - .1), (q + 1.6, z0 + 8), (q, z0 + 14), (q - 1.3, z), (q - 1.8, z), (q - 1.8, z - 2), (0, z - 2)], k.by(24, 8, 5), [PLATES, STONE, PLATES, TRIM, TRIM, UNDER], (x, y))
        less(k, -1)
        for i, h in enumerate((58, 66, 73, 78)):
            o = ring(x, y, lerp(q, q - 1.3, (h - z0 - 14) / (z - z0 - 14)) + .3, k.by(12, 5, 4))
            for a, b in sides(o) if k.near or i % 2 else ():
                tube(k, (*a, h), (*b, h), k.by(.14, .25, .4), hues[i % 2])
        # The floor between them: mains, halls, people who have found room.
        for a, b, h, q in (((-3, -14), (7, -23), 46, 1.2), ((-9, 9), (-22, 0), 44, 1.5), ((1, 24), (17, 19), 48, 1.3), ((26, -11), (27, -4), 45, 1.4), ((10, 3), (15, 8), 52, 1.0), ((34, 27), (37, 33), 50, 1.1), ((-1, 1), (-5, -10), 56, .9)):
            k.pipe([(*a, h), (*b, h)], q, k.by(12, 5, 3), r.choice((SHELL, HULL, TRIM)))
            less(k, -1, -2)
            if k.near:
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                stand(k, m[0] - .4, m[0] + .4, m[1] - .4, m[1] + .4, z0, h, TRIM)
        for x, y, w, d, h, kind in ((9, 38, 24, 16, 40, coolers), (-41.5, 38, 11, 17, 37, town), (-41, 7, 12, 10, 38, tanks), (2, -39, 7, 15, 36, town), (42, -8.5, 9, 7, 40, town), (6, 16, 12, 9, 35, market), (23, 42, 10, 9, 36, tanks)):
            stand(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z0, h, r.choice((PLATES, STONE, MACHINE)), ROOF)
            with k.at(x, y):
                kind(k, w - 1.4, d - 1.4, h, r, hues[0])
            if h > 34:
                shops(k, (x - w / 2, y - d / 2), (x + w / 2, y - d / 2), z0, r, hues)
        for x, y, n_ in ((-43, -44, 5), (43, -44, 6), (-2, -14, 4), (12, -9, 4), (20, 29, 4), (-3, 9, 3), (44, 24, 4), (-44, 23, 4)):
            # What is waiting to be used, under a lamp.
            for i in range(n_ if k.near else 0):
                a, w, d = r.uniform(0, TAU), r.uniform(1.2, 3), r.uniform(1.2, 2.2)
                u, v = x + r.uniform(-3, 3), y + r.uniform(-3, 3)
                stand(k, u - w / 2, u + w / 2, v - d / 2, v + d / 2, z0, z0 + r.uniform(1, 3.2), r.choice(PAINTS), r.choice(PAINTS))
            if k.near:
                stand(k, x - .1, x + .1, y - .1, y + .1, z0, z0 + 7, TRIM)
                stand(k, x - .7, x + .7, y - .3, y + .3, z0 + 7, z0 + 7.3, LAMP)
        walk(k, (-5, 32), (22, 24), 53, 2, hues[1])
        walk(k, (-3, -30), (7, -30), 50, 2, hues[0])
        walk(k, (28, -12), (28, -1), 50, 2, hues[1])
        for i in range(k.by(5, 3, 0)):
            x = -2 + 3.1 * i
            k.pipe([(x, -30 + 2 * i, 33 + i), (x, -50.4, 33 + i), (x, -50.4, -25)], 1.2, k.by(8, 5, 3), (SHELL, HULL, TRIM, SHELL, HULL)[i])
            less(k, -1, -2)
        with k.at(-46, 7, 0, PI), k.wall((1, -4), (1, 4)):
            blade(k, 4, 14, 44, .2, 4, hues[0], .5)
        flanks(k, 4, 29, r, hues, k.by(8, 5, 0), 30, .55)


def bloc8(k, p, s):
    """The depot: a sunk yard full of steel boxes in rows, half of them lived in, two cranes astride it; an elbow of
    racks round two of its sides, where those who work there sleep."""
    r = random.Random(s * 41 + 8)
    hues, tall, z0 = HUES[(s + 4) % 5], 85, 20
    foot(k, rect(-48, 48, -48, 48), z0 if not k.far else 32, tall, PLATES, k.by(DECK, DECK, ROOF))
    west, north = ([-E, -21, 5, 28], [55, 64, 60]), ([-E, -20, 6, 28, E], [73, 66, 71, 61])
    cranes = ((-13, 58), (13.5, 53))
    if k.far:
        f = random.Random(s + 81)
        for q, z, wall, top in (((-E, -28, -E, -8), 58, STONE, PLATES), ((-E, -28, -8, 28.5), 66, PIERS, ROOF), ((-E, -20, 28.5, E), 77, PIERS, MACHINE), ((-20, 6, 28.5, E), 69, STONE, DECK), ((6, 28, 28.5, E), 76, PIERS, PLATES), ((28, E, 28.5, E), 64, STONE, ROOF)):
            mass(k, rect(*q), 26, z, wall, top)
            with laid(k):
                w = q[1] - q[0] > q[3] - q[2]
                for a in (0, 1):
                    h = (q[0], q[1], lerp(q[2], q[3], a / 2), lerp(q[2], q[3], (a + 1) / 2)) if w else (lerp(q[0], q[1], a / 2), lerp(q[0], q[1], (a + 1) / 2), q[2], q[3])
                    quilt(k, h, z, 2 + 2 * (max(q[1] - q[0], q[3] - q[2]) > 40), f)
        with laid(k):
            for y0, y1, z, n in ((-46, -33, 36, 6), (-32, -18, 42, 6), (-9, 6, 38, 6), (17, 28, 41, 5)):
                quilt(k, (-25, 46, y0, y1), z, n, f, (SHELL, HULL, PLATES, STONE, SHELL, HULL, ROOF))
    else:
        mass(k, rect(-E, -27.5, -E, 29), 15, 36)
        mass(k, rect(-E, E, 28, E), 15, 38)
    with laid(k):
        for i in range(3 if not k.far else 0):
            y0, y1 = west[0][i: i + 2]
            o, z = pile(k, rect(-E, -27.5, y0, y1), 35.5, west[1][i], r, (2 if i == 0 else 0, 1, 0, 2), .56, hues[i % 2])
            kerb(k, o, z)
            row(k, o[1], o[2], 9, z, r, ((town, glass), (coolers, town), (market, slats))[i], hues[0])
            row(k, o[3], o[0], 9, z, r, ((tanks, town), (garden, town), (town, tanks))[i], hues[1])
        for i in range(4 if not k.far else 0):
            x0, x1 = north[0][i: i + 2]
            o, z = pile(k, rect(x0, x1, 28, E), 37.5, north[1][i], r, (1, 2 if i == 3 else 0, 2, 2 if i == 0 else 0), .56, hues[i % 2])
            kerb(k, o, z)
            row(k, o[0], o[1], 9, z, r, ((slats, town), (landing, town), (garden, glass), (town, tanks))[i], hues[1])
            row(k, o[2], o[3], 9, z, r, ((town, dishes), (coolers, tanks), (town, plant), (town, garden))[i], hues[0])
        # The cranes.
        for i, (y, z) in enumerate(cranes):
            if k.far:
                stand(k, -29, 47.6, y - 1.3, y + 1.3, z - 3.2, z, SHELL, TRIM)
                for x in (-24, 45.4):
                    stand(k, x - 1.5, x + 1.5, y - 2, y + 2, 28, z - 3.2, SHELL)
                continue
            for t in (-1.9, 1.9):
                k.box(-29, 47.6, y + t - .55, y + t + .55, z - 3.2, z, SHELL, TRIM)
            for x in (-24, 45.4):
                for t in (-4, 4):
                    k.bar((x, y + t, z0), (x, y + t * .5, z - 3), k.by(1.3, 1.5, 3), k.by(1.3, 1.5, 3), SHELL)
                k.box(x - .9, x + .9, y - 5.4, y + 5.4, z0, z0 + 1.6, MACHINE)
                k.box(x - .5, x + .5, y - 3.4, y + 3.4, z0 + 14, z0 + 15, SHELL)
            if k.near:
                for j in range(15):
                    x = -27 + 5 * j
                    k.bar((x, y - 1.9, z - .3), (x + 5, y + 1.9, z - .3), .3, .3, TRIM)
            x = (12, 30)[i]
            stand(k, x - 3, x + 3, y - 3, y + 3, z, z + 3.4, MACHINE, TRIM)
            k.box(x - 2, x + 1, y - 5.4, y - 2.8, z - 6.4, z - 3, BANDS, HULL)
            for t in (-3, 3):
                for t2 in (-.9, .9):
                    k.box(x + t - .07, x + t + .07, y + t2 - .07, y + t2 + .07, z - 13, z - 3, TRIM)
                    less(k, 0, 1)
            k.box(x - 4.2, x + 4.2, y - 1.7, y + 1.7, z - 16.4, z - 13, HULL, TRIM)
            tube(k, (-29, y - 2.6, z - 1.6), (47.4, y - 2.6, z - 1.6), k.by(.14, .2, .3), hues[i])
            with k.wall((-20, y - 2.6), (0, y - 2.6)):
                board(k, (2, z - 2.9, .1), (10, 0, 0), (0, 2.5, 0), LETTERS, hues[1 - i], (4, 1), .15)
        if k.far:
            return
        # The boxes: eight rows, some higher than others; doors and lamps where people live.
        own = random.Random(s * 5)
        for i, y in enumerate((-43, -36.5, -27.5, -21, -5, 1.5, 20, 25)):
            for j in range(k.by(8, 4, 0)):
                w = k.by(8.2, 16.4, 0)
                x = -21.6 + w * j + (.25 if j % 3 else 0)
                h = own.choice(((1, 2, 3, 4, 3, 5), (1, 1, 2, 3, 2))[i > 5]) if own.random() > .1 else 0
                for t in range(h if k.near else min(h, 1)):
                    z = z0 + 3.05 * t
                    e, u = r.random(), r.uniform(-.25, .25)
                    q = (x + u, x + u + w - .45, y - 2.4 + u, y + 2.4 + u)
                    k.box(*q, z, z + (2.95 if k.near else 2.95 * h), r.choice((SHELL, HULL, PLATES, SHELL, MACHINE, STONE, HULL)), ROOF if e < .3 else TRIM if e < .4 else r.choice((SHELL, HULL, PLATES)))
                    less(k, 0)
                    if k.near and e > .72:
                        side = -1 if i % 2 == 0 else 1
                        a, b = (q[0] + .8, q[2]) if side < 0 else (q[1] - .8, q[3]), (q[1] - 3, q[2]) if side < 0 else (q[0] + 3, q[3])
                        with k.wall(a, b):
                            pane(k, (0, z + .2, .07), (math.dist(a, b), 0, 0), (0, 2.2, 0), STALL, r.randrange(17), (4.4, 2.5))
                            awning(k, -.2, math.dist(a, b) + .2, z + 2.5, 0, 1.3, .4, r.choice(PAINTS))
        for y in (-32, -13, 10, 16):
            # Rails, or a lane with lamps.
            stand(k, -26, 46, y - .8, y - .6, z0, z0 + .25, TRIM)
            stand(k, -26, 46, y + .6, y + .8, z0, z0 + .25, TRIM)
            if k.near:
                for j in range(5):
                    x = -20 + 15 * j
                    stand(k, x - .09, x + .09, y + 2.2, y + 2.4, z0, z0 + 7, TRIM)
                    stand(k, x - .5, x + .5, y + 1.2, y + 2.5, z0 + 7, z0 + 7.25, LAMP)
        for a, b, c, d in ((-27, 47.8, -47.9, -47), (47, 47.9, -47, 28)):
            stand(k, a, b, c, d, z0, z0 + 3, PLATES, TRIM)
        tube(k, (-27, -48.1, z0 + 2.7), (47.8, -48.1, z0 + 2.7), k.by(.13, .2, .3), hues[0])
        tube(k, (48.1, -47, z0 + 2.7), (48.1, 28, z0 + 2.7), k.by(.13, .2, .3), hues[1])
        shops(k, (-27.4, -E + 1), (-27.4, 27), z0, r, hues, 3.6)
        shops(k, (-27, 27.9), (46, 27.9), z0, r, hues, 3.6)
        for y, z in ((-34, 41), (-2, 44)):
            # From the elbow, stairs out over the boxes.
            walk(k, (-27, y), (-8, y), z, 2.4, hues[0])
            k.bar((-8, y, z - .2), (6, y, z0 + 10), 2, .4, TRIM)
        post(k, -25, 26, 5, z0, 68, r, hues[1])
        with k.wall((8, 25.4), (26, 25.4)):
            screen(k, 0, 17, 49, 59, 1.6, 4)
        flanks(k, 2, 19, r, hues, k.by(7, 5, 0), 52, .5, ((0, -27, 48, 22), (1, -48, 28, 22)))
        for i in range(k.by(4, 2, 0)):
            y = -40 + 5 * i
            k.pipe([(44, y, z0 + 1.6), (50.3, y, z0 + 1.6), (50.3, y, -25)], 1.2, k.by(8, 5, 3), (HULL, SHELL, TRIM, SHELL)[i])
            less(k, -1, -2)


def bloc9(k, p, s):
    """The heart: what the racks breathe is made here. A tower of louvres in the middle, six halls that go out from it
    as from a hub, each at its own angle, lower and lower to the rim; a round duct lies on the back of each."""
    r = random.Random(s * 43 + 9)
    hues, tall, z0 = HUES[s % 5], 85, 20
    cx, cy = -5, 3
    foot(k, rect(-48, 48, -48, 48), z0 if not k.far else 38, tall, PLATES, k.by(DECK, DECK, ROOF))
    arms = ((8, 16), (62, 13), (128, 17), (186, 13), (239, 16), (305, 18))
    cuts, tops = (9, 26, 41, 75), (63, 55, 47)

    def limb(a, w, u0, u1):
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        o = rect(-E, E, -E, E)
        for nx, ny, e in ((c, d, u0), (-c, -d, -u1), (-d, c, -w / 2), (d, -c, -w / 2)):
            o = clip(o, nx, ny, nx * cx + ny * cy + e if (nx, ny) != (-c, -d) else nx * cx + ny * cy + e)
        return o
    for i, (a, w) in enumerate(arms):
        if k.far:
            mass(k, limb(a, w, 5, 75), 30, (54, 49, 58, 47, 55, 51)[i], (PLATES, STONE)[i % 2], (ROOF, DECK, MACHINE, PLATES, ROOF, MACHINE)[i])
            if i % 2 == 0:
                mass(k, limb(a, w - .6, 6, 30), 40, 69, PIERS, (PLATES, ROOF, DECK)[i // 2])
        else:
            mass(k, limb(a, w, 5, 75), 15, 34)
    if k.far:
        mass(k, ring(cx, cy, 11, 6, .2), 40, 79, MACHINE, MACHINE)
        f = random.Random(s + 91)
        with laid(k):
            for i, (a, w) in enumerate(arms):
                with k.at(cx, cy, 0, math.radians(a)):
                    # The duct on the back of each, in lengths.
                    q = w * .26
                    for j, (u0, u1) in enumerate(((11, 25), (27, 39))):
                        skin(k, rect(u0, u1, -q, q), (71, 60)[j] if i % 2 == 0 else (56, 57)[j], (SHELL, HULL)[(i + j) % 2])
            # The yards between them, half full.
            for a, w, d, z, u, m in ((35, 17, 15, 42, 33, PLATES), (94, 22, 16, 44, 31, MACHINE), (157, 13, 18, 42, 31, SHELL), (212, 18, 14, 41, 33, HULL), (272, 22, 16, 43, 33, SHELL), (336, 18, 15, 45, 38, PLATES)):
                a = math.radians(a)
                with k.at(cx + u * math.cos(a), cy + u * math.sin(a), 0, a - PI / 2):
                    skin(k, rect(-w / 2, w / 2, -d / 2, d / 2), z, m)
                    quilt(k, (-w / 2, w / 2, -d / 2, d / 2), z, 2, f)
        return
    with laid(k):
        for i, (a, w) in enumerate(arms):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            for j in range(3):
                o = limb(a, w, cuts[j], cuts[j + 1])
                if len(o) < 3:
                    continue
                on = []
                for (ax, ay), (bx, by) in sides(o):
                    l = math.dist((ax, ay), (bx, by))
                    nx, ny = (by - ay) / l, (ax - bx) / l
                    on.append(2 if max(abs(ax + bx), abs(ay + by)) / 2 > E - .1 else 1 if abs(nx * c + ny * d) < .3 else 3 if nx * c + ny * d > 0 else 0)
                top = tops[j] + (i * 7 % 5) - 2
                o, _ = pile(k, o, 33.5, top, r, on, .42, hues[i % 2], 1.2, (3, 4), (PLATES, MACHINE, STONE, PIERS), .5, {3: top - 7})
                for q, side in zip(on, sides(o)):
                    if q in (1, 2):
                        line(k, *side, top - .7, hues[i % 2])
                    if q == 2 and math.dist(*side) > 9 and (k.near or i % 2):
                        with k.wall(*side):
                            blade(k, math.dist(*side) * .4, 24, 45, .9, 2.8, hues[1 - i % 2], .4)
                # The duct, and plant on both sides of it.
                e = max((x - cx) * c + (y - cy) * d for x, y in o) - (7 if j == 2 else 0)
                with k.at(cx, cy, 0, math.radians(a)):
                    q = w * .24
                    if e - cuts[j] > 5:
                        k.barrel(cuts[j] + (0 if j else 2), e - .6, 2 * q, top - .1, top + 1.2, q, MACHINE, (SHELL, HULL)[i % 2], TRIM, k.by(8, 5, 4))
                        for m in range(k.by(3, 0, 0)):
                            x = lerp(cuts[j] + 2, e - 2, m / 2)
                            k.barrel(x - .35, x + .35, 2 * q + .7, top + .05 + .03 * m, top + 1.2, q + .35, TRIM, TRIM, TRIM, 6)
                        if k.near:
                            for t in (-1, 1):
                                x = cuts[j] + 1.5
                                while x < e - 3:
                                    g = r.uniform(1.6, 3.4)
                                    y = t * (w / 2 - 1.4)
                                    if r.random() < .8:
                                        stand(k, x, x + g, y - .95, y + .95, top, top + r.uniform(1.2, 3), r.choice((MACHINE, SHELL, PLATES, HULL, MACHINE)), r.choice((TRIM, ROOF)))
                                    x += g + r.uniform(.4, 1.6)
                    if j < 2:
                        # Down to the next.
                        x = cuts[j + 1]
                        k.pipe([(x - 2, 0, top + 2), (x + 2.6, 0, top + 2), (x + 2.6, 0, tops[j + 1])], q * .7, k.by(8, 5, 3), (HULL, SHELL)[i % 2])
                        less(k, -1, -2)
        # The tower.
        for j, (q, a, b) in enumerate(((12.5, 20, 62), (11, 61, 71), (9, 70, 78))):
            o = ring(cx, cy, q, 6, .2)
            k.loft([(o, a), (o, b)], MACHINE, ROOF, TRIM)
            less(k, -2)
            for h in (a + (b - a) * .45, b - 1.4) if j else (47, 54, 60.6):
                g = ring(cx, cy, q + .9, 6, .2)
                k.loft([(g, h), (g, h + 1.1)], TRIM, TRIM, TRIM)
            for u, v in sides(ring(cx, cy, q + .95, 6, .2)):
                if k.near or j == 2:
                    line(k, u, v, b - 1.0, hues[j % 2])
        for i in range(3):
            a = TAU * i / 3 + .5
            k.lathe([(2.9, 77.9), (2.6, 80.6), (2.2, 80.6), (0, 79.6)], k.by(12, 7, 4), [SHELL, TRIM, UNDER], (cx + 4.7 * math.cos(a), cy + 4.7 * math.sin(a)))
            less(k, -1)
        # Between the halls, deep yards.
        for a, kind, w, d, z, u in ((35, tanks, 15, 13, 34, 33), (94, coolers, 17, 14, 38, 30), (157, town, 13, 17, 33, 31), (212, glass, 17, 13, 31, 33), (272, town, 19, 15, 35, 33), (336, coolers, 17, 14, 37, 38), (94, garden, 11, 5, 27, 18), (272, market, 13, 6, 27, 20)):
            x, y = cx + u * math.cos(math.radians(a)), cy + u * math.sin(math.radians(a))
            with k.at(x, y, 0, math.radians(a) - PI / 2):
                stand(k, -w / 2, w / 2, -d / 2, d / 2, z0, z, r.choice((PLATES, PIERS, STONE)), ROOF)
                kind(k, w - 1.4, d - 1.4, z, r, hues[0])
                shops(k, (-w / 2, -d / 2), (w / 2, -d / 2), z0, r, hues)
        for a, u in ((35, 24), (157, 21), (212, 23), (336, 25)):
            a = math.radians(a)
            walk(k, (cx + u * math.cos(a - .42), cy + u * math.sin(a - .42)), (cx + u * math.cos(a + .42), cy + u * math.sin(a + .42)), 45, 2, hues[1])
        for i in range(k.by(4, 2, 0)):
            x = -9 + 4 * i
            k.pipe([(x, -42 + i, 30), (x, -50.3, 30), (x, -50.3, -25)], 1.4, k.by(8, 5, 3), (SHELL, HULL, TRIM, SHELL)[i])
            less(k, -1, -2)
        with k.at(cx, cy, 0, .7 + PI), k.wall((11.2, -2), (11.2, 2)):
            blade(k, 2, 50, 74, .1, 3.6, hues[1], .5)
        flanks(k, 2, 19.5, r, hues, k.by(5, 3, 0), 20, .5)


# ---- In the place of the vaults: halls ----

def bloc10(k, p, s):
    """The five naves: long vaults of sheet side by side, none as long, as wide or as high as its neighbour; under
    them the night market, in the gutters between them those who came too late for a stall."""
    r = random.Random(s * 47 + 10)
    hues, tall = HUES[(s + 1) % 5], 95
    #        middle, width, from, to, springing, sheet
    naves = ((-38.5, 17, -E, 31, 54, SHELL), (-17.5, 19, -35, E, 63, PLATES), (3, 14, -E, 40, 57, HULL), (21, 15, -26, E, 68, SHELL), (39.5, 15, -E, 22, 58, MACHINE))
    foot(k, rect(-48, 48, -48, 48), 40, tall, PIERS, ROOF)
    for i, (y, w, x0, x1, z, m) in enumerate(naves):
        if k.far:
            with laid(k), k.at(0, y):
                k.barrel(x0, x1, w - .6, 38, z, w * .56, PIERS, m, STONE, 3)
                f, h = random.Random(s + 101 + i), z + w * .5
                quilt(k, (x0 + 1, x1 - 1, -w * .22, w * .22), h, 4, f, (PLATES, DECK, HULL, MACHINE, SHELL))
    with laid(k):
        for i, (y, w, x0, x1, z, m) in enumerate(naves if not k.far else ()):
            hue = hues[i % 2]
            z0 = 39.9
            o, _ = pile(k, rect(x0, x1, y - w / 2, y + w / 2), z0, z, r, (1, 2, 1, 2), .36, hue, .9, (2, 3), (PIERS, STONE, PLATES), .3, {1: z0 + 2} if i in (0, 4) else {1: 47})
            n, rise = k.by(12, 6, 4), w * .38
            with k.at(0, y):
                k.barrel(x0 + .6, x1 - .6, w - 1.6, z - .1, z + .4, rise, PLATES, m, BANDS, n)
                # Ribs, a lantern of glass along the ridge, patches of other sheets.
                c = max(2, round((x1 - x0) / 9))
                for j in range(c + 1 if not k.far else 0):
                    if not k.near and j not in (0, c):
                        continue
                    x = lerp(x0 + 2.4, x1 - 2.4, j / c)
                    k.barrel(x - .4, x + .4, w - .9, z + .05 + .03 * j, z + .4, rise + .4, TRIM, TRIM, TRIM, k.by(8, 6, 4))
                a, b, h = x0 + 5, x1 - 5, z + .4 + rise
                k.loft([(rect(a, b, -1.7, 1.7), h - .7), (rect(a, b, -1.7, 1.7), h + .8), (rect(a + .3, b - .3, -.1, .1), h + 1.9)], [BANDS, TRIM], TRIM, TRIM)
                less(k, *((4, 6, 8, 9) if i % 2 else (8, 9)))
                if i == 2:
                    tube(k, (a, 0, h + 2.1), (b, 0, h + 2.1), k.by(.14, .2, .3), hue)
                for t in (-1, 1) if i % 2 else ():
                    pane(k, (a if t < 0 else b, t * 1.75, h + .82), (-t * (b - a), 0, 0), (0, -t * 1.7, 1.12), TUBE, GROW, (b - a, 1.7))
                if k.near:
                    for j in range(c):
                        for t in (-1, 1):
                            if r.random() < .55:
                                # Cut to the curve: one of its facets, a hand higher.
                                q = r.choice((1, 2, 3, 4))
                                f, g = [((w / 2 - .8) * math.cos(PI * e / 12), z + .4 + rise * math.sin(PI * e / 12)) for e in (q, q + 1)]
                                u0 = lerp(x0 + 1.1, x1 - 1.1, j / c) + r.uniform(.6, 2.4)
                                u1 = u0 + r.uniform(2.5, 6)
                                v = [(u0, t * f[0], f[1] + .05), (u1, t * f[0], f[1] + .05), (u1, t * g[0], g[1] + .05), (u0, t * g[0], g[1] + .05)]
                                v += [(a_, b_ + t * .12, c_ + .2) for a_, b_, c_ in v]
                                e = r.choice((SHELL, HULL, PLATES, MACHINE, SHELL, BANDS))
                                k.put(v, [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), e, 0, None)] + [((q_, (q_ + 1) % 4, 4 + (q_ + 1) % 4, 4 + q_), e, 0, None) for q_ in range(4)])
                                less(k, 0)
                # Its two faces: a great name, a light round the arch.
                for x, t in ((x0, -1), (x1, 1)):
                    with k.wall((x, -t * w / 2), (x, t * w / 2)):
                        u = w * .30
                        if (i + (t > 0)) % 2:
                            board(k, (w / 2 - u, z + .6, .9), (2 * u, 0, 0), (0, rise * .62, 0), SCREEN, (i + 2) % 5, (6, 6 * rise * .62 / (2 * u)), .4)
                        else:
                            board(k, (w / 2 - u * 1.2, z + .7, .9), (2.4 * u, 0, 0), (0, 2.6, 0), LETTERS, hue, (round(2.4 * u / 2.6), 1), .4)
                        arc = [(w / 2 - (w / 2 - .5) * math.cos(PI * e / 6), z + .5 + rise * math.sin(PI * e / 6)) for e in range(7)]
                        if k.near:
                            for (a_, b_), (c_, d_) in zip(arc, arc[1:]):
                                tube(k, (a_, b_, .35), (c_, d_, .35), .13, hues[1 - i % 2])
        if k.far:
            f = random.Random(s + 107)
            for q, z, n in (((31.5, E, -E, -29), 52, 2), ((-E, -36, -27, -8), 55, 2), ((41, E, -4, 10), 51, 1), ((-E, -27, 13.5, 28.5), 58, 2), ((23, E, 32, E), 49, 3), ((-34, 40, -8, -4), 48, 4), ((-34, 31, -30.5, -27), 48, 4)):
                skin(k, rect(*q), z, (PLATES, ROOF, MACHINE)[n % 3])
                quilt(k, q, z, n, f)
            return
        # The gutters: a lane on each, huts, lanterns.
        for y, x0, x1, w in ((-28.5, -34, 31, 2.8), (-6, -34, 40, 3.6), (11.8, -25, 40, 3.2), (30.2, -26, 22, 3)):
            z = 47
            k.box(x0, x1, y - w / 2, y + w / 2, z - .5, z, PLATES, DECK)
            if k.near:
                x = x0 + 2
                while x < x1 - 4:
                    if r.random() < .55:
                        lanterns(k, (x, y - w / 2, z + 5), (x + 5, y + w / 2, z + 5), .5, 4, .24)
                    else:
                        g = r.uniform(2.4, 4)
                        stand(k, x, x + g, y - w / 2, y + .1, z, z + 2.8, r.choice(PAINTS), ROOF)
                        pane(k, (x + g - .2, y + .16, z + .2), (.4 - g, 0, 0), (0, 0, 2.2), STALL, r.randrange(17), (g, 2.5))
                    x += r.uniform(5, 9)
        # Where a nave stops short, a yard before its door.
        for q, z, kind in (((31.5, E, -E, -29), 50, town), ((31.5, E, -29, -28.2), 41, None), ((-E, -36, -27, -8), 53, tanks), ((41, E, -4, 10), 49, coolers), ((-E, -27, 13.5, 28.5), 56, landing), ((23, E, 32, E), 47, market)):
            stand(k, *q, 39.9, z, r.choice((STONE, PLATES, PIERS)), ROOF)
            if kind:
                w, d = q[1] - q[0], q[3] - q[2]
                kerb(k, rect(*q), z)
                with k.at((q[0] + q[1]) / 2, (q[2] + q[3]) / 2):
                    kind(k, w - 1.6, d - 1.6, z, r, hues[0])
                for a, b in sides(rect(*q)):
                    if max(abs(a[0] + b[0]), abs(a[1] + b[1])) / 2 > E - .1:
                        front(k, a, b, 40, z - .3, r, .7)
        for x, y in ((35.5, -30.8), (-41, -10)):
            post(k, x, y, 4.4, 40, 72, r, hues[x > 0])
        for y0, z in ((-5.9, 62), (12, 70)):
            for i in range(k.by(3, 1, 0)):
                k.pipe([(-20 + 16 * i, y0 - 3, z), (-20 + 16 * i, y0 - 3, z - 5), (-20 + 16 * i, y0 + 3.5, z - 5)], .7, 6, (SHELL, HULL, TRIM)[i])
                less(k, -1, -2)
        flanks(k, 8, 39, r, hues, k.by(8, 5, 0), 52, .3)


def bloc11(k, p, s):
    """The cleft: a crooked ravine from side to side, water at the bottom of it, and seven bridges people live on, each
    at its own height and its own slant."""
    r = random.Random(s * 53 + 11)
    hues, tall, z0 = HUES[(s + 2) % 5], 95, 9
    foot(k, rect(-48, 48, -48, 48), z0 if not k.far else 42, tall, PIERS, k.by(UNDER, UNDER, ROOF))
    ys = (-E, -25, -3, 21, E)
    left, right = (-20, -6, -24, -10, -25), (6, 20, 0, 16, 0)
    west, east = (59, 71, 78, 66), (73, 62, 57, 69)
    if k.far:
        f = random.Random(s + 111)
        for i in range(4):
            a, b, c, d = left[i], left[i + 1], right[i], right[i + 1]
            for side, o, z in ((0, [(-E, ys[i]), (a, ys[i]), (b, ys[i + 1]), (-E, ys[i + 1])], west[i] + 4), (1, [(c, ys[i]), (E, ys[i]), (E, ys[i + 1]), (d, ys[i + 1])], east[i] + 4)):
                mass(k, o, 34, z, (STONE, PIERS)[(i + side) % 2], (ROOF, PLATES, MACHINE, DECK, ROOF, DECK, ROOF, PLATES)[i + 4 * side])
                x0, x1 = (max(c, d), E) if side else (-E, min(a, b))
                m = (ys[i] + ys[i + 1]) / 2
                with laid(k):
                    quilt(k, (x0, x1, ys[i], m), z, 2, f)
                    quilt(k, (x0, x1, m, ys[i + 1]), z, 2, f)
        for (a, b), w, z, m in ((((-15, -36), (14, -30)), 7, 47, SHELL), (((-19, -10), (10, -5)), 8.5, 54, STONE), (((-19, 9), (9, 6)), 5, 58, PLATES), (((-11, 22), (15, 19)), 9, 47, HULL), (((-19, 38), (6, 42)), 5, 52, MACHINE)):
            # Its bridges, and the light of the water between them.
            with laid(k), k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                skin(k, rect(0, math.dist(a, b), -w / 2, w / 2), z, m)
        with laid(k):
            for q, m in (((-14, 8, -46, -40), MACHINE), ((-6, 13, -28, -18), PLATES), ((-19, 1, -2, 5), SHELL), ((-9, 9, 11, 17), HULL), ((-15, 6, 26, 37), PLATES)):
                skin(k, rect(*q), 47, m)
        return
    mass(k, [(-E, -E)] + [(x, y) for x, y in zip(left, ys)] + [(-E, E)], 5, 32)
    mass(k, [(E, E)] + [(x, y) for x, y in reversed([*zip(right, ys)])] + [(E, -E)], 5, 32)
    with laid(k):
        stand(k, -26, 21, -E + .3, E - .3, z0, z0 + .8, UNDER, WATER)
        kinds = [town, garden, tanks, town, glass, slats, town, coolers, plant, landing, town, slats]
        for i in range(4):
            for side in (0, 1):
                if side:
                    o, top, on = [(right[i], ys[i]), (E, ys[i]), (E, ys[i + 1]), (right[i + 1], ys[i + 1])], east[i], [2 if i == 0 else 0, 2, 2 if i == 3 else 0, 1]
                else:
                    o, top, on = [(-E, ys[i]), (left[i], ys[i]), (left[i + 1], ys[i + 1]), (-E, ys[i + 1])], west[i], [2 if i == 0 else 0, 1, 2 if i == 3 else 0, 2]
                o, z = pile(k, o, 31.5, top, r, on, .29, hues[(i + side) % 2], 1.5, low={1: 40, 2: 36})
                kerb(k, o, z)
                # Along the edge of the ravine, then along the street.
                a, b = (o[3], o[0]) if side else (o[1], o[2])
                g = 1.5 / math.dist(a, b)
                row(k, (lerp(a[0], b[0], g), lerp(a[1], b[1], g)), (lerp(a[0], b[0], 1 - g), lerp(a[1], b[1], 1 - g)), 12, z, r, kinds[(5 * i + 3 * side) % 12:] + kinds, hues[side], 13)
                a, b = (o[1], o[2]) if side else (o[3], o[0])
                room = min(abs(o[1][0] - o[0][0]), abs(o[2][0] - o[3][0])) - 13.5
                for j in range(2 if room > 17 else 1):
                    t, w = (-1 if side else 1) * j * room / 2, room / (2 if room > 17 else 1)
                    row(k, (a[0] + t, a[1]), (b[0] + t, b[1]), w, z, r, kinds[(5 * i + 7 + 3 * side + 5 * j) % 12:] + kinds, hues[1 - side], 17)
        # The banks, low down.
        for i in range(4):
            a, b, c, d = (left[i], ys[i]), (left[i + 1], ys[i + 1]), (right[i], ys[i]), (right[i + 1], ys[i + 1])
            shops(k, a, b, 14, r, hues, 3.2)
            shops(k, d, c, 14, r, hues, 3.2)
            for (u, v), t in (((a, b), 1), ((c, d), -1)):
                q = [u, (u[0] + 3 * t, u[1]), (v[0] + 3 * t, v[1]), v]
                k.loft([(q if t > 0 else q[::-1], 13), (q if t > 0 else q[::-1], 14)], TRIM, DECK, TRIM)
            front(k, a, b, 20, 31, r, .12)
            front(k, d, c, 20, 31, r, .12)
        for (a, b), w, z, n, top, m in ((((-15, -36), (14, -30)), 7, 37, 2, (town, slats), STONE), (((-9, -19), (16, -22)), 4, 27, 1, (), PLATES), (((-19, -10), (10, -5)), 8.5, 45, 2, (town, garden), PIERS),
                                        (((-19, 9), (9, 6)), 5, 53, 1, (market, town), PLATES), (((-11, 22), (15, 19)), 9, 33, 3, (glass, town), STONE), (((-19, 38), (6, 42)), 5, 47, 1, (town,), PIERS)):
            span(k, a, b, w, z, n, r, hues[z % 2], .5, top, m)
            if k.near:
                for (x, y), t in ((a, 1), (b, -1)):
                    k.bar((x, y, z - 7), (x + 6 * t, y, z - .4), .7, .7, TRIM)
        if k.near:
            for i, (x, y) in enumerate(((-8, -43), (3, -25), (-10, 0), (-2, 14), (-8, 32))):
                lanterns(k, (x - 9, y, 24), (x + 9, y + 3, 25), 2, 7, .28)
        for x, y, z1, t in ((-19, -44, 57, -.3), (14, 17, 55, PI), (-23, -4, 70, 0)):
            with k.at(x, y, 0, t), k.wall((.4, -1), (.4, 1)):
                blade(k, 1, z1 - 24, z1, 1.6, 3.2, hues[y > 0], .5)
        for x, y, z in ((left[2] - 1, -4, 74), (right[1] + 1.5, -24, 66), (left[3] + 1, 20.5, 70)):
            post(k, x, y, 4.2, z0, z, r, hues[z > 70])
        flanks(k, 8, 31, r, hues, k.by(8, 5, 0), 56, .12, ((0, -20, 6, 9), (2, -25, 0, 9)))


def bloc12(k, p, s):
    """The great awning: forty roofs' worth of sheet, folded like paper and patched like a coat, on pylons over a town
    of stalls; it has come down in the middle, and the light of the market goes up through the hole."""
    r = random.Random(s * 59 + 12)
    hues, tall, z0 = HUES[(s + 3) % 5], 95, 40
    foot(k, rect(-48, 48, -48, 48), z0, tall, PIERS, DECK)
    n = 7
    at = [-49.5, -34, -17, 0, 17, 34, 49.5]

    def high(i, j):
        x, y = at[i], at[j]
        d = math.hypot(x + 14, y - 12)
        return 54.5 + 25.5 * max(0, 1 - d / 66) ** 1.15 + (1.9 if (i + j) % 2 else -1.9)
    hole = {(3, 1), (4, 1), (3, 2), (4, 2), (2, 1), (4, 3)}
    if k.far:
        f = random.Random(s + 121)
        for q, z, wall in (((-46, -18, -46, 20), 51.5, STONE), ((33, 46, -46, 46), 51.5, PIERS), ((-18, 33, 18, 46), 51.5, STONE), ((-18, 33, -46, -36), 51.5, PIERS), ((-45.5, -31, 20, 45.5), 77, PLATES), ((30, 45.5, -8, 12), 73, STONE)):
            mass(k, rect(*q), 38, z, wall)
        with laid(k):
            # The coat, a sheet to each fold.
            for i in range(n - 1):
                for j in range(n - 1):
                    if (i, j) not in hole:
                        skin(k, rect(at[i], at[i + 1], at[j], at[j + 1]), [high(i, j), high(i + 1, j), high(i + 1, j + 1), high(i, j + 1)], f.choice((SHELL, PLATES, HULL, PLATES, ROOF, MACHINE, PLATES, SHELL, ROOF, STONE)))
            quilt(k, (-45, -31.5, 20.5, 45), 77, 3, f)
            quilt(k, (30.5, 45, -7.5, 11.5), 73, 2, f)
            quilt(k, (0, 29, -31, -18), 42, 3, f)
            quilt(k, (0, 29, -17, -3), 42, 3, f)
        return
    with laid(k):
        # The sheets.
        a = k.by(2, 1, 1)
        for i in range(n - 1):
            for j in range(n - 1):
                if (i, j) in hole:
                    continue
                c = [[high(i, j), high(i, j + 1)], [high(i + 1, j), high(i + 1, j + 1)]]
                h = lambda u, v: lerp(lerp(c[0][0], c[0][1], v), lerp(c[1][0], c[1][1], v), u)
                near_hole = any((i + d, j + e) in hole for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                b = k.by(3, 1, 1)
                for u in range(a):
                    for v in range(b):
                        if k.near and r.random() < (.16 if near_hole else .035):
                            continue
                        u0, u1, v0, v1 = u / a, (u + 1) / a, v / b, (v + 1) / b
                        e, g = r.uniform(0, .30), r.uniform(.1, .5) if k.near else .1
                        q = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                        w = [(lerp(at[i], at[i + 1], x) + (g if x == u1 else -g) * .6, lerp(at[j], at[j + 1], y) + (g if y == v1 else -g) * .6, h(x, y) + e) for x, y in q]
                        w = [(max(-52, min(52, x)), max(-52, min(52, y)), z) for x, y, z in w]
                        m = r.choice((SHELL, PLATES, HULL, PLATES, ROOF, MACHINE, PLATES, SHELL, ROOF, STONE))
                        w += [(x, y, z + .22) for x, y, z in w]
                        f = [((0, 3, 2), TRIM, 0, None), ((0, 2, 1), TRIM, 0, None), ((4, 5, 6), m, 0, None), ((4, 6, 7), m, 0, None)] + [((o, (o + 1) % 4, 4 + (o + 1) % 4, 4 + o), m, 0, None) for o in range(4)]
                        k.put(w, f)
        # The frame: beams from pylon to pylon, whole over the hole too.
        for i in range(n):
            for j in range(n):
                p0 = (at[i], at[j], high(i, j) - .7)
                for d, e in ((1, 0), (0, 1)):
                    if i + d < n and j + e < n and (k.near or i % 3 == 0 and e or j % 3 == 0 and d):
                        k.bar(p0, (at[i + d], at[j + e], high(i + d, j + e) - .7), .6, .9, TRIM)
                        less(k, 0, 1)
                if i % 2 == 1 and j % 2 == 1 or (i in (0, 6) and j in (0, 6)):
                    w = 2.6 if i % 2 else 2.2
                    x, y = max(-47, min(47, at[i])), max(-47, min(47, at[j]))
                    stand(k, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, high(i, j) - .6, PLATES, TRIM)
                    if k.near:
                        for t in range(4):
                            # (Braces, but not out over the street.)
                            if (i in (0, 6) or j in (0, 6)) and t not in ((1 if x < 0 else 3), (2 if y < 0 else 0)):
                                continue
                            with k.at(x, y, 0, t * PI / 2):
                                k.bar((0, -w / 2, high(i, j) - 8), (0, -7, high(i, j) - 1.6), .4, .4, TRIM)
                                less(k, 0, 1)
                    tube(k, (x, y - w / 2 - .15, z0 + 1), (x, y - w / 2 - .15, high(i, j) - 2), k.by(.12, .2, .3), hues[(i + j) // 2 % 2])
        # Its rim, a line of light all along.
        for i in range(n - 1):
            for (a, b), (c, d) in (((i, 0), (i + 1, 0)), ((i, 6), (i + 1, 6)), ((0, i), (0, i + 1)), ((6, i), (6, i + 1))):
                tube(k, (at[a] * 1.01, at[b] * 1.01, high(a, b) - .9), (at[c] * 1.01, at[d] * 1.01, high(c, d) - .9), k.by(.14, .22, .3), hues[i % 2])
        # What has gone through it, and what lives on it.
        o, z = pile(k, rect(-46, -31, 20, 46), z0 - .1, 71, r, (1, 1, 1, 1), .38, hues[0], 1.2)
        kerb(k, o, z)
        row(k, o[3], o[0], 14.5, z, r, (town, tanks), hues[1], 13)
        o, z = pile(k, rect(30, 46, -8, 12), z0 - .1, 68, r, (1, 1, 1, 1), .45, hues[1], 1.2)
        kerb(k, o, z)
        row(k, o[3], o[0], 15.5, z, r, (glass, town), hues[0], 11)
        for i, j, kind in ((1, 3, town), (3, 4, coolers), (0, 1, tanks), (4, 5, town), (1, 1, slats), (2, 5, plant)):
            x, y = (at[i] + at[i + 1]) / 2, (at[j] + at[j + 1]) / 2
            z = max(high(i, j), high(i + 1, j), high(i, j + 1), high(i + 1, j + 1)) + .2
            stand(k, x - 5, x + 5, y - 4.5, y + 4.5, z - 5, z, STONE, ROOF)
            with k.at(x, y):
                kind(k, 9, 8, z, r, hues[0])
        # The town under it: lit fronts along the rim, lanes, the square under the hole.
        for q, z, on in (((-46, -16, -46, -34), 50, (1, 1, 1, 1)), ((-46, -34, -30, 14), 51, (1, 1, 1, 1)), ((34, 46, 17, 46), 52, (1, 1, 1, 1)), ((-24, 28, 36, 46), 53, (1, 1, 1, 1)), ((33, 46, -46, -14), 47, (1, 1, 1, 1)), ((-8, 26, -46, -39), 45, (1, 1, 1, 1))):
            if k.near:
                pile(k, rect(*q), z0 - .1, z, r, on, .2, hues[z % 2], .4, (2, 3), light=1)
            else:
                stand(k, *q, z0, z, r.choice((STONE, PIERS)), ROOF)
            c = rect(q[0] - .5, q[1] + .5, q[2] - .5, q[3] + .5)
            i = 2 if q[2] < -40 else 0 if q[3] > 40 else 1 if q[0] < 0 else 3
            shops(k, c[i], c[(i + 1) % 4], z0, r, hues, 3.2)
        for x, y, w, d, t, kind in ((6, -10, 16, 11, .2, market), (21, -9, 10, 12, -.3, market), (8, -26, 18, 10, -.1, market), (24, -27, 11, 9, .4, town), (-9, -18, 12, 12, .5, town), (22, 8, 11, 9, 0, market), (-12, 6, 17, 12, .1, town), (4, 24, 22, 10, -.1, market), (-22, -8, 9, 14, 0, town)):
            with k.at(x, y, 0, t):
                kind(k, w, d, z0, r, hues[1])
        k.lathe([(3.6, z0 - .1), (3.6, z0 + 1), (3.1, z0 + 1), (3.1, z0 + .6), (0, z0 + .6)], k.by(12, 7, 5), [STONE, STONE, STONE, WATER], (14.5, -18), flags=(0,))
        with k.at(14.5, -18, 0, .5):
            k.box(-.6, .6, -.6, .6, z0, z0 + 21, TRIM)
            for a in range(4):
                with k.at(turn=a * PI / 2), k.wall((.6, -1), (.6, 1)):
                    blade(k, 1, z0 + 6, z0 + 20, .1, 2.4, hues[a % 2], .4)
        scatter(k, 2, 26, -34, 2, z0, r, 9)
        flanks(k, 6, 39, r, hues, k.by(7, 5, 0), 43, .3)
