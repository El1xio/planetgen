"""Style "verre", its starport: the glass terminal. Four broad floors, dark and polished or pale, slide past one another
along two slanting trenches; over them runs one very long roof of folded glass on white steel, every other fold alight
from inside; on both sides of it glazed galleries, halls below seen through white ribs. White lines, drawn as on a
printed circuit, leave the galleries side by side and part one by one for the doors of the hangars: dark metal, shut,
in a hair of light. The tower is of the same folds stood on end: a three-sided blade of glass whose three points at the
foot have become its three sides at the head. No plant grows here: water, stone, glass, light."""
import math
import random
from kit import DECK, ENGINE, HULL, LAMP, MACHINE, PI, PLATES, SHELL, TAU, TRIM, UNDER, WATER, lerp, rect, ring, soft, turned
from mathutils import Vector
from recettes_neon import TUBE, coded, laid, less, stand, tube
from recettes_neon_blocs import clip, shift
from recettes_neon_blocs import sides as edges
from recettes_neon_port import frame, holds, legs, poly
from recettes_neon_quartiers import band, strip
from recettes_verre import FLOOD, ICE, POOL, WHITE, aerial, blinker, dish, line, lit, raw, sheet, someone
from recettes_verre_quartiers import flat, flight, radar

LOW, DEEP = 64.0, -105.0  # the floor of the trenches; the foot of it all
AX, TOP = 60.0, 102.0  # the axis of the terminal, the floor of its terrace
HUB = 150.0  # where on it the tower stands
W, E = -44.0, 162.0  # where the floors begin, west and east of its galleries
# The doors: middle, width, depth, floor, quarter turns, leaves, the side one comes from (-y, +x, +y, -x).
DOORS = (
    (-388, -54, 120, 160, 88, 0, 6, 0), (-240, -54, 120, 160, 88, 0, 6, 0),
    (-90, -130, 45, 60, 88, 0, 2, 0), (-90, -46, 45, 60, 88, 0, 2, 2),
    (-392, -366, 75, 100, 88, 0, 4, 2), (-288, -366, 75, 100, 88, 0, 4, 2), (-184, -366, 75, 100, 88, 0, 4, 2),
    (-394, 184, 75, 100, 100, 1, 4, 1), (-394, 284, 75, 100, 100, 1, 4, 1), (-190, 338, 120, 160, 100, 1, 6, 0),
    (366, -196, 120, 160, 100, 1, 6, 3), (398, -356, 75, 100, 100, 0, 4, 3), (298, -396, 45, 60, 100, 0, 2, 2),
    (388, 64, 120, 160, 84, 0, 6, 3), (396, 256, 75, 100, 84, 1, 4, 3), (396, 356, 75, 100, 84, 1, 4, 3),
    (246, 24, 45, 60, 84, 0, 2, 2), (246, 420, 60, 45, 84, 0, 2, 0))
# The lines that lead from the terminal to each: they run side by side and part one by one.
WAYS = (
    (88, (W - 6, -219), (-368, -219), (-388, -199), (-388, -150)), (88, (W - 6, -212), (-222, -212), (-240, -194), (-240, -150)),
    (88, (W - 6, -205), (-75, -205), (-90, -190), (-90, -170)), (88, (W - 6, 32), (-74, 32), (-90, 16), (-90, -6)),
    (88, (W - 6, -226), (-370, -226), (-392, -248), (-392, -304)), (88, (W - 6, -233), (-266, -233), (-288, -255), (-288, -304)), (88, (W - 6, -240), (-162, -240), (-184, -262), (-184, -304)),
    (100, (W - 6, 206), (-298, 206), (-320, 184), (-332, 184)), (100, (W - 6, 213), (-249, 213), (-320, 284), (-332, 284)), (100, (W - 6, 220), (-168, 220), (-190, 242), (-190, 264)),
    (100, (E + 12, -212), (252, -212), (268, -196), (272, -196)), (100, (E + 12, -219), (206, -219), (343, -356), (349, -356)), (100, (E + 12, -226), (197, -226), (298, -327), (298, -357)),
    (84, (184, 99), (281, 99), (314, 66), (316, 64)), (84, (184, 106), (302, 106), (318, 122), (318, 242), (332, 256), (335, 256)), (84, (184, 113), (224, 113), (238, 127), (238, 342), (252, 356), (335, 356)),
    (84, (184, 92), (230, 92), (246, 76), (246, 64)), (84, (184, 120), (217, 120), (231, 134), (231, 372), (246, 387), (246, 389)))


def floors():
    """The four floors: outline, height, matter of its top: black glass or white plates."""
    a = poly((-472, -472, 58), (-152, -472, 12), (-140, -460), (W, -460), (W, 160), (-124, 80), (-338, 80), (-350, 68), (-472, 68, 22))
    b = poly((-472, 94, 22), (-360, 94), (-350, 104), (-136, 104), (W, 196), (W, 472, 34), (-196, 472), (-210, 458), (-318, 458), (-332, 472), (-472, 472, 84))
    c = poly((E, -472, 16), (246, -472), (260, -458), (352, -458), (366, -472), (472, -472, 62), (472, -84, 12), (274, -84), (E, -196))
    d = poly((E, -162), (264, -60), (472, -60, 12), (472, 176), (458, 190), (458, 300), (472, 314), (472, 472, 66), (E, 472, 30))
    return ((a, 88, WATER), (b, 100, HULL), (c, 100, HULL), (d, 84, WATER))


TERRACE = ((-14, -470, 24), (134, -470, 24), (134, 470, 44), (-14, 470, 44))
# Long skylights in the floors: x0, x1, y0, y1, floor.
SLITS = ((-140, -128, -440, -268, 88), (-140, -128, -186, 44, 88), (-306, -294, 120, 190, 100), (-72, -60, 240, 452, 100), (214, 226, -446, -262, 100), (200, 212, 134, 320, 84))
# Floors laid over the floors, on a storey of glass: outline, height, floor under it.
SHELVES = (
    (((-86, -450, 14), (W + 12, -450), (W + 12, -262), (W, -250), (-86, -250, 20)), 98, 88),
    (((E - 12, 44), (178, 44, 12), (178, 330), (212, 364), (212, 450, 16), (E - 12, 450)), 94, 84),
    (((E - 12, -454), (196, -454, 12), (196, -250, 20), (E - 12, -250)), 109, 100),
    (((-338, 404, 12), (-306, 404), (-290, 420), (-92, 420, 8), (-92, 452, 14), (-338, 452, 14)), 109, 100),
    (((300, 412, 10), (474, 412), (474, 440), (440, 474), (300, 474, 12)), 95, 84),
    (((-474, -300), (-452, -278), (-452, -170), (-474, -148)), 97, 88))
# Painted fields.
FIELDS = (
    (((-286, 116), (-142, 116), (-72, 186), (-72, 196), (-286, 196)), WATER), (((182, -200), (182, -180), (264, -98), (270, -98), (270, -182), (252, -200)), WATER),
    (((-460, -298), (-446, -312), (-446, -404), (-460, -390)), HULL), (((-340, 300), (-316, 300), (-316, 392), (-340, 392)), WATER),
    (((-116, 10), (-116, 74), (-100, 74), (W - 10, 140), (W - 10, 60), (-70, 60), (-96, 10)), HULL))
# Bands of technique: where, on what floor.
WORKS = (
    ((-82, -56, -440, -262), 98), ((E + 2, 176, 62, 322), 94), ((180, 208, 376, 444), 94), ((E + 2, 192, -446, -262), 109), ((-326, -108, 426, 448), 109),
    ((312, 432, 418, 440), 95), ((-456, -152, 58, 74), 88), ((-466, -352, 356, 374), 100), ((276, 460, -106, -92), 100), ((-120, -112, -446, -290), 88), ((-468, -340, 104, 122), 100), ((440, 462, -290, -266), 100),
    ((284, 312, -52, -14), 84), ((262, 300, 150, 230), 84), ((262, 300, 280, 330), 84), ((-160, -146, -150, 40), 88), ((228, 244, -446, -300), 100))


# ---- Words ----

def face(k, pts, mat, out, uv=None):
    """One face, turned to look the way `out` goes."""
    p = [Vector(q) for q in pts]
    if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(out)) < 0:
        pts, uv = pts[::-1], uv and uv[::-1]
    raw(k, [tuple(q) for q in pts], [(tuple(range(len(pts))), mat, 1 if uv else 0, uv)])


def lobby(k, a, b, z0, h, which, out=.12):
    """In the wall from a to b: one storey of halls behind glass, a line of light along its ceiling, here and there a
    room all lit. (Not the lit halls of the other houses: on something as wide as this they are drawn too fine.)"""
    l = math.dist(a, b)
    r = random.Random(round(a[0] * 7 + b[1] * 13 + z0 * 3 + which))
    with k.wall(a, b):
        face(k, [(0, z0, out), (l, z0, out), (l, z0 + h, out), (0, z0 + h, out)], WATER, (0, 0, 1))
        if k.far:
            return
        ray_(k, .1, l - .1, z0 + h - k.by(.95, 1.2, 1), z0 + h - .3, out + .08, WHITE)
        u, step = r.uniform(1, 9), k.by(1, 3, 1)
        while u < l - 4 * step:
            w = min(r.choice((3, 4.5, 6, 9)) * step, l - .6 - u)
            ray_(k, u, u + w, z0 + .35, z0 + h - 1.5, out + .08, WHITE if r.random() < .72 else FLOOD)
            u += w + r.choice((1.5, 4.5, 9, 15, 24)) * step


def ray(k, a, b, y, h, which, out=.14):
    """A line of light laid on a wall."""
    l = math.dist(a, b)
    with k.wall(a, b):
        face(k, [(.1, y, out), (l - .1, y, out), (l - .1, y + h, out), (.1, y + h, out)], ENGINE, (0, 0, 1), coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]))


def ray_(k, x0, x1, y0, y1, out, which):
    """The same, in the frame of a wall."""
    face(k, [(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], ENGINE, (0, 0, 1), coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]))


def trace(k, pts, z, w, mat, which=None):
    """A line on a level through points, its bends mitred."""
    p = [Vector(q[:2]) for q in pts]
    way = [(b - a).normalized() for a, b in zip(p, p[1:])]
    v = []
    for i, q in enumerate(p):
        a, b = way[max(i - 1, 0)], way[min(i, len(way) - 1)]
        m = (a + b).normalized()
        n = Vector((-m.y, m.x)) * (w / 2 / max(m.dot(a), .4))
        v += [(q.x + n.x, q.y + n.y, z), (q.x - n.x, q.y - n.y, z)]
    uv = coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]) if which is not None else None
    raw(k, v, [((2 * i + 1, 2 * i + 3, 2 * i + 2, 2 * i), ENGINE if uv else mat, 1 if uv else 0, uv and list(uv)) for i in range(len(p) - 1)])


def shine(k, q, z, turn=False):
    """Water lit from under, or the glass over a hall."""
    n = max(1, round((q[3] - q[2]) / 60))
    for i in range(n):
        y0, y1 = lerp(q[2], q[3], i / n), lerp(q[2], q[3], (i + 1) / n)
        w, l = q[1] - q[0], y1 - y0
        raw(k, [(q[0], y0, z), (q[1], y0, z), (q[1], y1, z), (q[0], y1, z)], [((0, 1, 2, 3), ENGINE, 1, coded(TUBE * 17 + POOL, [(0, 0), (w, 0), (w, l), (0, l)]))])


def at_door(d):
    """The middle of the side one comes from, the way out, how wide it is."""
    x, y, w, l, z, q, n, way = d
    ex, ey = (w / 2, l / 2) if q % 2 == 0 else (l / 2, w / 2)
    ux, uy = ((0, -1), (1, 0), (0, 1), (-1, 0))[way]
    return (x + ux * ex, y + uy * ey), (ux, uy), 2 * (ex if uy else ey)


def balustrade(k, a, b, z, out=-.7):
    """Glass to the elbow, a rail of white steel on it."""
    l = math.dist(a, b)
    if k.near and l > 5:
        with k.wall(a, b):
            k.box(.3, l - .3, z - .05, z + 1.0, out - .06, out + .06, WATER)
            less(k, 0, 1, 3, 5)
            k.box(.2, l - .2, z + 1.0, z + 1.16, out - .12, out + .12, HULL)
            less(k, 0, 3, 5)


# ---- The doors ----

def door_cut(k, d):
    x, y, w, l, z, q, *_ = d
    with k.at(x, y, 0, q * PI / 2):
        o = soft(0, 0, w, l, min(w, l) * .12, 1)
        k.loft([(o, z - 2.4), (o, z + 5)], TRIM, TRIM, TRIM)


def door_paint(k, d):
    """What is painted about a door: an apron, white lines round it, slanted bars at the threshold."""
    x, y, w, l, z, q, n, way = d
    at = lambda o: [(x + u, y + v) for u, v in turned(o, q * PI / 2)]
    s, pale = min(w, l), z == 100
    m, c = 5 + s * .055, s * .12
    ring_ = lambda g: at(soft(0, 0, w + 2 * g, l + 2 * g, c + g * .59, 1))
    if k.far:
        return [(ring_(m), DECK if not pale else MACHINE), (ring_(1), UNDER)]
    out = [(ring_(m + 1.6), UNDER if pale else HULL), (ring_(m), MACHINE if pale else DECK), (ring_(3.6), HULL)]
    if k.near:
        (px, py), (ux, uy), wide = at_door(d)
        f = lambda t, o: (px + ux * o - uy * t, py + uy * o + ux * t)
        e = max(4, round(wide * .6 / 4.4))
        for i in range(e):
            t = lerp(-wide * .3, wide * .3, (i + .5) / e)
            out.append(([f(t - 1.6, 4.2), f(t - .2, 4.2), f(t + 1.6, m - .6), f(t + .2, m - .6)], HULL if pale else UNDER))
    return out


def gate(k, d, r):
    """A door, shut: leaves of dark metal two by two, long sunk panels in them, a hair of light where they meet and all
    round; a white kerb, lamps at its corners."""
    x, y, w, l, z, q, n, way = d
    if k.far:
        return
    with k.at(x, y, 0, q * PI / 2):
        c = min(w, l) * .12
        o = soft(0, 0, w, l, c, 1)
        inner = shift(o, [-.9] * len(o))
        t, big = z - 1.5, w > 60
        for i in range(n):
            a, b = lerp(-l / 2, l / 2, i / n) + .45, lerp(-l / 2, l / 2, (i + 1) / n) - .45
            e = clip(clip(inner, 0, 1, a), 0, -1, -b)
            up = t + (.45 if i % 2 else 0)
            k.loft([(e, z - 2.5), (e, up)], TRIM, UNDER, TRIM)
            less(k, -2)
            if not k.near:
                continue
            g, h, u = (a + b) / 2, (b - a) / 2, w / 2 - 1 - c
            m = 4 if big else 3 if w > 45 else 2
            for j in range(m):
                x0, x1 = lerp(-u, u, j / m) + .6, lerp(-u, u, (j + 1) / m) - .6
                stand(k, x0, x1, g - h * .72, g + h * .72, up, up + .28, TRIM, MACHINE)
                if (i + j) % 2:
                    stand(k, x0 + 1, x1 - 1, g - h * .16, g + h * .16, up + .28, up + .5, TRIM, UNDER)
            for s in (-1, 1):
                stand(k, *sorted((s * (u + .4), s * (u + 2.0))), g - h * .6, g + h * .6, up, up + .7, HULL, HULL)
        # Light: the seam in the middle, and all round.
        strip(k, (-w / 2 + 1.4, 0), (w / 2 - 1.4, 0), k.by(.34, .7, 1), t + .75, None, WHITE)
        band(k, shift(o, [k.by(.75, 1.1, 2)] * 8), shift(o, [.05] * 8), z + .82, None, ICE)
        frame(k, shift(o, [2.6] * 8), shift(o, [-.12] * 8), z - .1, z + .6, HULL, HULL)
        if not k.near:
            return
        for i, (a, b) in enumerate(edges(shift(o, [1.8] * 8))):
            s = math.dist(a, b)
            if s < 16:
                g = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                stand(k, g[0] - .9, g[0] + .9, g[1] - .9, g[1] + .9, z + .6, z + 1.5, TRIM)
                stand(k, g[0] - .6, g[0] + .6, g[1] - .6, g[1] + .6, z + 1.5, z + 2.0, LAMP)
                continue
            m = max(2, round(s / 14))
            for j in range(m):
                g = lerp(a[0], b[0], (j + .5) / m), lerp(a[1], b[1], (j + .5) / m)
                h = (.5, 2.2) if abs(a[0] - b[0]) < abs(a[1] - b[1]) else (2.2, .5)
                stand(k, g[0] - h[0], g[0] + h[0], g[1] - h[1], g[1] + h[1], z + .6, z + .8, HULL, HULL)


# ---- The floors and what lies between them ----

def underlined(k, o, z, r, inner=()):
    """The edge of a floor: its white lip, a line of light under it, a storey of glass drawn back in the shade."""
    n = len(o)
    back = shift(o, [-6.4] * n)
    if k.far:
        return band(k, shift(o, [-3] * n), shift(o, [-6] * n), z + .5, None, ICE)
    band(k, shift(o, [-1.5] * n), shift(o, [-k.by(2.3, 2.9, 4)] * n), z + .3, None, ICE)
    for i, (a, b) in enumerate(edges(o)):
        l = math.dist(a, b)
        ray(k, a, b, z - 2.3, k.by(.35, .6, 1), ICE)
        balustrade(k, a, b, z)
        p, q = back[i], back[(i + 1) % n]
        if math.dist(p, q) > 8:
            lobby(k, p, q, z - 8.6, 4.8, i, .1)
            if k.near:
                m = max(1, round(math.dist(p, q) / 9))
                with k.wall(p, q):
                    for j in range(m + 1):
                        u = math.dist(p, q) * j / m
                        k.box(u - .22, u + .22, z - 9, z - 3.6, 3.0, 3.5, HULL)
                        less(k, 0, 1, 2, 4)


def slit(k, q, r):
    """A long skylight: white ribs over a lit hall, one pane in three still in its frame."""
    x0, x1, y0, y1, z = q
    if k.far:
        return shine(k, (x0, x1, y0, y1), z + .4)
    b = z - 13
    for a, c in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
        # (Seen from inside: its walls look at each other.)
        for j in range(2):
            lobby(k, a, c, b + .4 + 5.2 * j, 4.4, j + int(x0) % 5, .1)
    shine(k, ((x0 + x1) / 2 - 1.6, (x0 + x1) / 2 + 1.6, y0 + 8, y1 - 8), b + .3)
    frame(k, rect(x0 - 1.4, x1 + 1.4, y0 - 1.4, y1 + 1.4), rect(x0, x1, y0, y1), z - .1, z + .9, HULL, HULL)
    n = round((y1 - y0) / k.by(6, 12, 12))
    for i in range(1, n):
        y = lerp(y0, y1, i / n)
        k.box(x0 - .1, x1 + .1, y - .22, y + .22, z - .5, z + .8, HULL)
        less(k, 0, 3, 5)
    for i in range(n):
        if k.near and i % 3 == 0:
            u, v = lerp(y0, y1, i / n) + .25, lerp(y0, y1, (i + 1) / n) - .25
            flat(k, rect(x0, x1, u, v), z + .55, WATER)


def shelf(k, o, z, low, r):
    """A floor laid over another, a storey of lit glass between."""
    n = len(o)
    k.loft([(o, z - 2.4), (o, z)], HULL, HULL if low < 100 else WATER, TRIM)
    if k.far:
        return
    back = shift(o, [-4.0] * n)
    k.loft([(back, low - .2), (back, z - 2.3)], PLATES, TRIM, TRIM)
    less(k, -1, -2)
    for i, (a, b) in enumerate(edges(o)):
        p, q = back[i], back[(i + 1) % n]
        if math.dist(p, q) > 5:
            lobby(k, p, q, low + .2, min(5.0, z - low - 2.8), i, .1)
        ray(k, a, b, z - 1.5, k.by(.3, .5, 1), ICE)
        balustrade(k, a, b, z)
    band(k, shift(o, [-1.4] * n), shift(o, [-k.by(2.1, 2.6, 4)] * n), z + .3, None, ICE)
    band(k, shift(o, [-3.4] * n), shift(o, [-4.6] * n), z + .25, UNDER if low < 100 else HULL)


def gallery(k, x0, x1, y0, y1, r):
    """A glazed gallery beside the terminal: storeys of lit halls that look at each other, a long water between them,
    white ribs across the top, footbridges."""
    z = LOW
    if k.far:
        return shine(k, (x0 + 6, x1 - 6, y0, y1), 80)
    w, m = x1 - x0, (x0 + x1) / 2
    shine(k, (m - w * .16, m + w * .16, y0 + 10, y1 - 10), z + .5)
    frame(k, rect(m - w * .16 - 1, m + w * .16 + 1, y0 + 9, y1 - 9), rect(m - w * .16, m + w * .16, y0 + 10, y1 - 10), z - .1, z + .8, HULL, HULL)
    n = round((y1 - y0) / k.by(11, 22, 22))
    for i in range(n + 1):
        y = lerp(y0, y1, i / n)
        k.bar((x0 + 3, y, 78.5), (m, y, 81.5), .6, 1.0, HULL)
        less(k, 0, 1)
        k.bar((m, y, 81.5), (x1 - 3, y, 78.5), .6, 1.0, HULL)
        less(k, 0, 1)
        if i < n and i % 4 in (0, 1) and k.near:
            v = lerp(y0, y1, (i + 1) / n)
            for a, b in ((x0 + 3, m), (m, x1 - 3)):
                za, zb = (78.7, 81.7) if b == m else (81.7, 78.7)
                face(k, [(a, y + .3, za), (b, y + .3, zb), (b, v - .3, zb), (a, v - .3, za)], WATER, (0, 0, 1))


# ---- The rim ----

def mouth(k, x0, x1, y0, y1):
    """In the frame of a wall: a hangar that opens on the void, shut; white steel round it, a sill that sticks out."""
    w, c = x1 - x0, 4.5
    o = [(x0 - 2.4, y0 - 1), (x1 + 2.4, y0 - 1), (x1 + 2.4, y1 - c + 1), (x1 + 1.4 - c + 1, y1 + 2.4), (x0 - 1.4 + c - 1, y1 + 2.4), (x0 - 2.4, y1 - c + 1)]
    i = [(x0, y0), (x1, y0), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c)]
    v = [(a, b, z) for z in (-6, 1.4) for p in (o, i) for a, b in p]
    f = []
    for a in range(6):
        b = (a + 1) % 6
        f += [((a, b, 12 + b, 12 + a), HULL, 0, None), ((6 + b, 6 + a, 18 + a, 18 + b), TRIM, 0, None), ((12 + a, 12 + b, 18 + b, 18 + a), HULL, 0, None)]
    k.put(v, f + [((b, a, 6 + a, 6 + b), TRIM, 0, None) for a, b in ((a, (a + 1) % 6) for a in range(6))])
    k.box(x0 - 3, x1 + 3, y0 - 2.6, y0 - .6, -6, 6.0, HULL, DECK)
    k.box(x0, x1, y0 - .4, y1 + .1, -6, -3.4, UNDER, TRIM)
    less(k, 0)
    if k.far:
        return
    m = max(3, round(w / k.by(4.2, 12, 40)))
    for j in range(1, m):
        u = lerp(x0, x1, j / m)
        k.box(u - .3, u + .3, y0, y1 - (c if j in (1, m - 1) else .2), -3.5, -2.7, TRIM)
        less(k, 0, 2, 4)
    for a, b in (((x0 + .2, y0), (x0 + .2, y1 - c)), ((x0 + .2, y1 - c), (x0 + c, y1 - .2)), ((x0 + c, y1 - .2), (x1 - c, y1 - .2)), ((x1 - c, y1 - .2), (x1 - .2, y1 - c)), ((x1 - .2, y1 - c), (x1 - .2, y0))):
        tube(k, (*a, .9), (*b, .9), k.by(.26, .5, .8), ICE)
    face(k, [(x0 + c, y1 - 2.6, -3.3), (x1 - c, y1 - 2.6, -3.3), (x1 - c, y1 - 1.0, -3.3), (x0 + c, y1 - 1.0, -3.3)], ENGINE, (0, 0, 1), coded(TUBE * 17 + WHITE, [(0, 0), (1, 0), (1, 1), (0, 1)]))


def rim(k, a, b, z, seq, r, deep=DEEP):
    """One side of the port over the void, bay after bay between white folded buttresses: "m" a hangar's mouth, "h" halls
    one over the other, "n" a net of lights, "p" plant and mains, "." sheer glass."""
    l, n = math.dist(a, b), len(seq)
    if k.far:
        return
    w = l / n
    with k.wall(a, b):
        for y, d in ((z - 13, 1.6), (44, 1.4), (20, .8), (-6, 1.6), (-46, .8)):
            if y < deep + 5:
                continue
            k.box(.2, l - .2, y, y + 1.1, -7, d, HULL, DECK)
            less(k, 0)
            if y in (44, -6):
                face(k, [(1, y - .5, d - .3), (l - 1, y - .5, d - .3), (l - 1, y - .05, d - .3), (1, y - .05, d - .3)], ENGINE, (0, 0, 1), coded(TUBE * 17 + (WHITE if y == 44 else ICE), [(0, 0), (1, 0), (1, 1), (0, 1)]))
        for i, c in enumerate(seq):
            x0, x1 = i * w + 4, (i + 1) * w - 4
            if c == "m":
                mouth(k, x0 + 3, x1 - 3, 48, z - 17)
            elif c == "h":
                x0, x1 = x0 - 1, x1 + 1
                # Storeys of halls, each a slanted sheet of glass under a lit strip.
                for j in range(8):
                    y = 21.5 + 5.6 * j if j < 4 else 45.6 + 5.6 * (j - 4)
                    if y + 6 < z - 12:
                        face(k, [(x0, y, -1.0), (x1, y, -1.0), (x1, y + 2.6, -.2), (x0, y + 2.6, -.2)], WATER, (0, 0, 1))
                        face(k, [(x0, y + 2.6, -1.6), (x1, y + 2.6, -1.6), (x1, y + 5.4, -1.6), (x0, y + 5.4, -1.6)], WATER, (0, 0, 1))
                        ray_(k, x0, x1, y + 4.9, y + 5.4, -1.5, WHITE)
                        k.box(x0, x1, y - .3, y + .1, -7, .3, HULL)
                        less(k, 0, 3, 5)
            elif c == "s":
                # Dark glass, thin lines of light down it at unequal steps.
                g = random.Random(i + l)
                u = x0 + 1.5
                while u < x1 - 1:
                    y0, y1 = g.choice((max(-44, deep + 4), 21.5, 21.5, 46)), z - 14
                    tube(k, (u, y0, -5.9), (u, y1, -5.9), k.by(.16, .3, .5), g.choice((ICE, WHITE, ICE)))
                    u += g.choice((1.6, 1.6, 3.2, 6.4)) * k.by(1, 3, 4)
            elif c == "p":
                for y0, y1 in ((47, z - 15), (24, 41)):
                    k.box(x0 + 1, x0 + (x1 - x0) * .5, y0, y1, -7, .3, MACHINE, TRIM)
                    less(k, 0)
                for j in range(k.by(4, 1, 0)):
                    u, t = lerp(x0 + (x1 - x0) * .58, x1 - 1.4, j / k.by(3, 1, 1)), k.by((1.2, .8, 1.2, .7), (1.5, 1.5), (1,))[j]
                    k.pipe([(u, y, t - 1.4) for y in ((z - 13, 44, 6, -32, deep + 3) if k.near and deep < -80 else (z - 13, deep + 3))], t, k.by(6, 4, 3), (HULL, TRIM, HULL, MACHINE)[j])
                    less(k, -1, -2)
            if k.near and c in ".h":
                for j in range(1, 7):
                    u = lerp(x0, x1, j / 7)
                    k.box(u - .16, u + .16, 19.5 if c == "." else 45.5, z - 13, -7, -4.4, HULL) if c == "." else None
                    k.box(u - .16, u + .16, max(-46 if c == "." else -44, deep + 2), 19, -7, -4.6, HULL)
                    less(k, 0, 2, 4)
        # The buttresses: folded, a sharp edge outward, less and less of them further down.
        for i in range(n + 1):
            u = min(max(i * w, 3.4), l - 3.4)
            with k.upright():
                p = lambda h, d: [(u - h, 7), (u, -d), (u + h, 7)]
                k.loft([(p(1.4, .6), deep + 1), (p(2.6, 2.0), 10), (p(3.4, 4.2), z - 22), (p(3.4, .8), z - 9.4)], HULL, HULL, HULL)
                less(k, -1, -2, 2, 5, 8)
            if k.near:
                tube(k, (u, 12, 2.2), (u, z - 23, 4.4), .16, ICE if i % 2 else WHITE)


# ---- The terminal ----

def crystal(k, y0, y1, n, wide, ridge, r, ends=(True, True)):
    """A hall under a roof of folded glass: triangles that stand on the eaves, lit from inside, triangles that hang from
    the ridge, mirrors; white steel along every fold."""
    P = []
    for i in range(n + 1):
        f = i / n
        y, w, odd = lerp(y0, y1, f), wide(f), i % 2
        P.append(((AX - w - 2.6 * odd, y, TOP + 11 + 1.5 * odd), (AX + (5.5 if odd else -5.5), y, ridge(f) + (3.0 if odd else -5.0)), (AX + w + 2.6 * odd, y, TOP + 11 + 1.5 * odd)))
    b = k.by(1.1, 1.3, 0)
    for i in range(n):
        A, B = P[i], P[i + 1]
        for s, o in ((0, -1), (2, 1)):
            apex, base = (B, A) if i % 2 == 0 else (A, B)
            h = math.dist(apex[s], apex[1])
            if k.far:
                face(k, [A[s], B[s], B[1], A[1]], WATER, (o, 0, 1))
                continue
            zone = lambda f, g, up=0: [(x + o * up, y, z + up) for x, y, z in ([lerp(p, q, e) for p, q in zip(c, apex[1])] for c, e in ((A[s], f), (B[s], f), (B[s], g), (A[s], g)))]
            l_ = math.dist(A[s], B[s])
            face(k, zone(0, 1)[:3], WATER, (o, 0, 1))
            m = k.by(9, 5, 1)
            for e in range(m):
                f0 = lerp(.04, .93, e / m)
                face(k, zone(f0, f0 + 1.15 / h * k.by(1, 1.6, 4), .25), ENGINE, (o, 0, 1), coded(TUBE * 17 + WHITE, [(0, 0), (1, 0), (1, 1), (0, 1)]))
            face(k, [A[1], B[1], base[s]], WATER, (o, 0, 1))
            k.bar(base[s], apex[1], b, b * 1.3, HULL)
            less(k, 0, 1)
            k.bar(A[s], B[s], b, b * 1.5, HULL)
            less(k, 0, 1)
            if k.near:
                # Finer steel in the lit folds: ribs that rise to the apex, purlins.
                for g in (.33, .67):
                    e = [lerp(p, q, g) for p, q in zip(A[s], B[s])]
                    k.bar(e, apex[1], .26, .34, HULL)
                    less(k, 0, 1)
                for g in (.2,):
                    k.bar([lerp(p, q, g) for p, q in zip(A[s], apex[1])], [lerp(p, q, g) for p, q in zip(B[s], apex[1])], .22, .3, HULL)
                    less(k, 0, 1)
                for g in (.25, .5, .75):
                    e = [lerp(p, q, g) for p, q in zip(A[1], B[1])]
                    k.bar(e, [lerp(p, q, .93) for p, q in zip(e, base[s])], .2, .28, HULL)
                    less(k, 0, 1)
            # The wall under the eaves: two storeys of halls.
            p, q = (A[s][:2], B[s][:2]) if o > 0 else (B[s][:2], A[s][:2])
            lobby(k, p, q, TOP + .3, 5.0, i, 0)
            with k.wall(p, q):
                face(k, [(0, TOP + 5.6, 0), (l_, TOP + 5.6, 0), (l_, TOP + 12.4, 0), (0, TOP + 12.4, 0)], WATER, (0, 0, 1))
                for y in (TOP + 6.2, TOP + 9.6):
                    ray_(k, 0, l_, y, y + k.by(.7, 1, 2), .15, WHITE)
            if k.near:
                with k.wall(p, q):
                    g = math.dist(p, q)
                    for y in (TOP - .1, TOP + 5.3):
                        k.box(0, g, y, y + .5, -.5, .35, HULL)
                        less(k, 0, 3, 5)
                    for j in range(4):
                        k.box(g * j / 4 - .14, g * j / 4 + .14, TOP, TOP + 11, -.5, .3, HULL)
                        less(k, 0, 2, 4)
        if not k.far:
            k.bar(A[1], B[1], b * 1.2, b * 1.4, HULL)
            less(k, 0, 1)
            tube(k, (A[1][0], A[1][1], A[1][2] + b), (B[1][0], B[1][1], B[1][2] + b), k.by(.22, .45, .8), ICE)
    for e, (Q, s) in enumerate(((P[0], -1), (P[-1], 1))):
        if not ends[e] and not k.far:
            continue
        L, G, R = Q
        face(k, [(L[0], L[1], TOP), (R[0], R[1], TOP), R, G, L], WATER, (0, s, 0))
        if k.far:
            continue
        p, q = ((L[0], L[1]), (R[0], R[1])) if s < 0 else ((R[0], R[1]), (L[0], L[1]))
        for j in range(2):
            lobby(k, p, q, TOP + .3 + 5.6 * j, 5.0, j, .12)
        for u, v in ((L, G), (G, R), (L, R)):
            k.bar(u, v, b * 1.3, b * 1.6, HULL)
        g = R[0] - L[0]
        for j in range(1, k.by(12, 5, 1)):
            x = L[0] + g * j / k.by(12, 5, 1)
            h = lerp(L[2], G[2], (x - L[0]) / (G[0] - L[0])) if x < G[0] else lerp(G[2], R[2], (x - G[0]) / (R[0] - G[0]))
            k.box(x - .2, x + .2, L[1] - .5, L[1] + .5, TOP, h, HULL)
            less(k, 0, 1)
    return P


def porch(k, r):
    """Before the terminal: a folded canopy of white steel and glass, wide as the hall, on slanted legs."""
    w0, w1, y0, y1, z = 46, 36, -374, -420, 118
    n = k.by(6, 4, 2)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        za, zb = z + (5 if i % 2 else 0), z + (0 if i % 2 else 5)
        p = [(lerp(-w0, w0, a) + AX, y0, za), (lerp(-w0, w0, b) + AX, y0, zb), (lerp(-w1, w1, b) + AX, y1, zb + 4), (lerp(-w1, w1, a) + AX, y1, za + 4)]
        face(k, p, WATER if i % 2 else HULL, (0, 0, 1))
        if k.far:
            continue
        face(k, [(x, y, c - .5) for x, y, c in p], HULL, (0, 0, -1))
        for u, v in ((p[0], p[3]), (p[3], p[2])):
            k.bar(u, v, .8, 1.0, HULL)
        if i == n - 1:
            k.bar(p[1], p[2], .8, 1.0, HULL)
        tube(k, (*p[3][:2], p[3][2] - .7), (*p[2][:2], p[2][2] - .7), k.by(.18, .4, .6), WHITE)
    for s in (-1, 1) if not k.far else ():
        for g in (.4, .95):
            x = AX + s * w1 * g
            k.bar((x, y1 + 16, TOP), (AX + s * w1 * (g * .8), y1 + 3, z + 3), .9, .9, HULL)


# ---- The tower ----

def fold(R0, R1, lean):
    """The blade: three points at the foot, a prow ahead of two, three at the head half-way between them; its section at
    any height (0 to 1). Thin across, long ahead, its back nearly upright."""
    foot = [(R0 * .60 * math.cos(a), R0 * 1.36 * math.sin(a)) for a in (-PI / 2 + TAU * j / 3 for j in range(3))]
    head = [(R1 * .84 * math.cos(a), lean + R1 * 1.16 * math.sin(a)) for a in (-PI / 2 + TAU * (j + .5) / 3 for j in range(3))]

    def cut(t):
        out = []
        for j in range(3):
            for h in (head[j - 1], head[j]):
                out.append((lerp(foot[j][0], h[0], t), lerp(foot[j][1], h[1], t)))
        return out
    return foot, head, cut


def blade(k, z0, zw, h, z1, R0, R1, lean, r, decks):
    """The tower of the port: from z0 to the watch room at zw, h high, and the fin over it up to z1. decks: where on its
    way up it has a walk all round."""
    foot, head, cut = fold(R0, R1, lean)
    B, T = [(*p, z0) for p in foot], [(*p, zw) for p in head]
    b = lambda t: lerp(1.0, .5, t) * k.by(1.7, 2.2, 0) * R0 / 30
    glow = lambda wide, hue: coded(TUBE * 17 + hue, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for j in range(3):
        i = (j + 1) % 3
        m = [(p + q) / 2 for p, q in zip(foot[j], foot[i])]
        out = (m[0], m[1], .2)
        face(k, [B[j], B[i], T[j]], WATER, out)
        face(k, [T[j], T[i], B[i]], WATER, (foot[i][0], foot[i][1], .2))
        if k.far:
            continue
        for p, q in ((B[j], T[j]), (B[i], T[j])):
            # (White steel along each fold, finer as it climbs; a hair of light outside it.)
            n = k.by(4, 2, 1)
            for g in range(n):
                u, v = [[lerp(c, d, e / n) for c, d in zip(p, q)] for e in (g, g + 1)]
                k.bar(u, v, b((g + .5) / n), b((g + .5) / n), HULL)
                less(k, 0, 1)
            away = Vector((p[0], p[1] - lean * .3, 0)).normalized()
            u, v = Vector(p) + away * b(0) * .72, Vector(q) + Vector((q[0], q[1] - lean, 0)).normalized() * b(1) * .72
            line(k, [tuple(u), tuple(v)], k.by(.2, .4, .6), ICE)
        nrm = (Vector(B[i]) - Vector(B[j])).cross(Vector(T[j]) - Vector(B[j])).normalized()
        if nrm.dot(Vector(out)) < 0:
            nrm = -nrm
        side = (Vector(B[i]) - Vector(B[j])).normalized()
        M, A = Vector((*m, z0)), Vector(T[j])
        # Up the middle of the face that stands on its base: the lifts, a seam of light between two rails.
        wide = R0 * .034
        p, q = M.lerp(A, .02) + nrm * .5, M.lerp(A, .95) + nrm * .5
        face(k, [p - side * wide, p + side * wide, q + side * wide * .45, q - side * wide * .45], ENGINE, nrm, glow(wide, FLOOD))
        for s in (-1, 1):
            k.bar(p + side * s * wide * 1.5, q + side * s * wide * .8, .5, .9, HULL)
            less(k, 0, 1)
        for e in range(1, k.by(34, 0, 0)):
            c, ww = p.lerp(q, e / 34), lerp(wide, wide * .45, e / 34)
            k.bar(c - side * ww, c + side * ww, .5, .28, HULL)
            less(k, 0, 1, 2)
        # Storeys said by thin sills of light on that face, unequal, fewer and fewer.
        for e in k.by((.05, .08, .11, .17, .20, .29, .32, .43, .55, .58), (.08, .2, .32, .55), ()):
            c, half = M.lerp(A, e) + nrm * .22, math.dist(foot[j], foot[i]) / 2 * (1 - e) - 1.6
            up = (A - M).normalized() * k.by(.42, .8, 1)
            for s in (-1, 1):
                face(k, [c + side * s * wide * 2, c + side * s * half, c + side * s * half + up, c + side * s * wide * 2 + up], ENGINE, nrm, glow(1, WHITE))
        # Thin ribs in the faces that hang from the head.
        if k.near:
            for e in (.14, .29, .43, .57, .71, .86):
                p = [lerp(c, d, e) for c, d in zip(T[j], T[i])]
                k.bar(p, [lerp(c, d, .92) for c, d in zip(p, B[i])], .26, .4, HULL)
                less(k, 0, 1)
    if k.far:
        o = cut(1)
        k.loft([(cut(.97), zw - .5), (cut(.97), zw + h + 2)], HULL, HULL, HULL)
        return k.loft([(rect(-1.2, 1.2, lean - R1 * .2, lean + R1 * .9), zw + h), (rect(-.4, .4, lean + R1 * .6, lean + R1 * .8), z1)], HULL)
    for i, t in enumerate(decks):
        z, o = lerp(z0, zw, t), cut(t)
        g = .5 + R0 * .03 * (1 - .5 * t)
        k.loft([(shift(o, [g] * 6), z), (shift(o, [g] * 6), z + .8)], HULL, DECK, HULL)
        tuck = shift(o, [.3] * 6)
        k.loft([(tuck, z - 3.2), (tuck, z + .1)], MACHINE, TRIM, TRIM)
        less(k, -1, -2)
        for p, q in edges(shift(o, [g] * 6)):
            if math.dist(p, q) > 2:
                ray(k, p, q, z + .22, k.by(.3, .5, 1), ICE)
                if k.near:
                    with k.wall(p, q):
                        l = math.dist(p, q)
                        k.box(0, l, z + 1.7, z + 1.84, -.2, -.06, HULL)
                        for e in range(round(l / 5) + 1):
                            k.box(l * e / max(1, round(l / 5)) - .05, l * e / max(1, round(l / 5)) + .05, z + .8, z + 1.8, -.18, -.08, HULL)
                            less(k, 0, 1, 3)
    watch(k, cut, zw, h, z1, R1, lean, r)


def watch(k, cut, zw, h, z1, R1, lean, r):
    """The watch room: panes that lean out all round, bright; a white brow; on the roof ears, a fin of white steel."""
    full = cut(.90)
    o = lambda f: [(x * f, lean + (y - lean) * f) for x, y in full]
    k.loft([(o(.84), zw - 3), (o(.99), zw - .6), (o(.99), zw + .5)], [TRIM, HULL], TRIM, TRIM)
    lo, hi, top = o(.90), o(1.03), zw + h
    k.loft([(o(.8), zw - .1), (o(.92), top + .1)], TRIM, TRIM, TRIM)
    for i, ((a, b), (d, e)) in enumerate(zip(edges(lo), edges(hi))):
        l = math.dist(a, b)
        mid = (a[0] + b[0], a[1] + b[1] - 2 * lean, -.3)
        at = lambda f, z: ([(lerp(p[0], q[0], f), lerp(p[1], q[1], f), z) for p, q in ((a, d), (b, e))])
        # Glass to the elbow; then the light of the room; a dark ceiling line.
        for f0, f1, hue in ((0, .34, None), (.34, .84, FLOOD), (.84, 1, None)):
            (p, q), (v, u) = at(f0, lerp(zw, top, f0)), at(f1, lerp(zw, top, f1))
            face(k, [p, q, u, v], WATER if hue is None else ENGINE, mid, None if hue is None else coded(TUBE * 17 + hue, [(0, 0), (1, 0), (1, 1), (0, 1)]))
        n = max(1, round(l / k.by(2.0, 4, 9)))
        for j in range(n):
            p, q = [lerp(a[g], b[g], j / n) for g in (0, 1)], [lerp(d[g], e[g], j / n) for g in (0, 1)]
            k.bar((*p, zw), (*q, top), .55 if j == 0 else .2, .55 if j == 0 else .34, HULL)
            less(k, 0, 1)
        ray(k, *edges(o(1.06))[i], top + .5, .35, ICE)
    k.loft([(o(1.0), top - .1), (o(1.06), top + .3), (o(1.06), top + 1.3), (o(.96), top + 1.9)], HULL, DECK, TRIM)
    y, s = top + 1.9, R1
    # The fin: the back of the blade goes on in white steel alone.
    back = max(q[1] for q in o(.96)) - .22 * s
    k.loft([(rect(-.11 * s, .11 * s, lean - .1 * s, back + .12 * s), y - .2), (rect(-.06 * s, .06 * s, back - .42 * s, back + .10 * s), lerp(y, z1, .5)), (rect(-.02 * s, .02 * s, back, back + .05 * s), z1 - 1.5)], HULL)
    tube(k, (0, back + .15 * s, y), (0, back + .12 * s, lerp(y, z1, .5)), k.by(.16, .35, .5), ICE)
    blinker(k, 0, back + .02 * s, z1 - .8, k.by(.35, .6, 1))
    if k.near:
        radar(k, 0, lean - .30 * s, y, s * .7, .5)
        for x, v, q in ((-.34, .22, .12), (.36, .12, .10)):
            dish(k, x * s, lean + v * s, y, s * q, 3 * x, .7)
        aerial(k, -.26 * s, lean - .06 * s, y, (z1 - y) * .5, r, 1)
        for p, q in edges(o(.94)):
            with k.wall(p, q):
                k.box(0, math.dist(p, q), y + 1.0, y + 1.1, -.06, .06, HULL)


# ---- What stands on the floors ----

def tiles(o, step, gap):
    """The joints of a floor: thin strips along x and y, cut by its outline."""
    x0, x1, y0, y1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
    out = []
    for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
        for i in range(1, round((hi - lo) / step)):
            u = lo + step * i
            # (The outline is not convex: walked along, what is inside is kept.)
            a, b = (y0, y1) if across else (x0, x1)
            n = round((b - a) / 4)
            on = [holds(o, *((u, lerp(a, b, (j + .5) / n)) if across else (lerp(a, b, (j + .5) / n), u))) for j in range(n)]
            j = 0
            while j < n:
                if on[j]:
                    m = j
                    while m < n and on[m]:
                        m += 1
                    v0, v1 = lerp(a, b, j / n) + 8, lerp(a, b, m / n) - 8
                    if v1 - v0 > 12:
                        out.append(rect(u - gap / 2, u + gap / 2, v0, v1) if across else rect(v0, v1, u - gap / 2, u + gap / 2))
                    j = m
                j += 1
    return out


def hatch(q, mat, step):
    """Slanted bars across a field."""
    out, c = [], [x + y for x, y in q]
    d = min(c) + step
    while d < max(c) - 4:
        e = clip(clip(shift(q, [-1.8] * len(q)), 1, 1, d), -1, -1, -d - step * .34)
        if len(e) > 2:
            out.append((e, mat))
        d += step
    return out


def arrows(k, d, z):
    """Two arrows on the ground before a door, a line between their wings."""
    (px, py), (ux, uy), wide = at_door(d)
    f = lambda s, o: (px + ux * o - uy * s, py + uy * o + ux * s)
    for j in range(3):
        o, w = 19 + 11 * j + d[2] * .05, wide * .20
        for s in (-1, 1):
            q = [f(s * 3, o), f(s * w, o + w - 3), f(s * w, o + w + 1), f(s * 3, o + 4)]
            face(k, [(*p, z + .27) for p in q], HULL if z != 100 else UNDER, (0, 0, 1))


def fan(k, x, y, z, R):
    k.loft([(ring(x, y, R, 8), z - .1), (ring(x, y, R * .92, 8), z + .5)], TRIM, UNDER)
    less(k, -2)


def works(k, q, z, r):
    """A band of technique: along its length housings, coolers in rows, mains, white tanks, wedges of glass."""
    x0, x1, y0, y1 = q
    if x1 - x0 < y1 - y0:
        # (Laid along x, then turned.)
        with k.at(x1, y0, 0, PI / 2):
            return works(k, (0, y1 - y0, 0, x1 - x0), z, r)
    d = y1 - y0
    if k.far:
        return flat(k, rect(*q), z + .7, MACHINE)
    if k.near:
        frame(k, rect(x0 - .9, x1 + .9, y0 - .9, y1 + .9), rect(x0 - .3, x1 + .3, y0 - .3, y1 + .3), z - .1, z + .5, HULL, HULL)
    if d > 12 and k.near:
        # Mains along the whole of it, on their feet.
        for i, R in enumerate((.7, .45, .45)):
            y = y1 - 1.2 - 1.7 * i
            k.pipe([(x0, y, z + 1.6), (x1, y, z + 1.6)], R, 6, (HULL, TRIM, HULL)[i])
            less(k, -1, -2)
        for i in range(round((x1 - x0) / 12) + 1):
            x = lerp(x0 + .5, x1 - .5, i / round((x1 - x0) / 12))
            k.box(x - .3, x + .3, y1 - 6, y1 - .3, z - .1, z + .9, TRIM)
            less(k, 0)
        y1 -= 7
        d = y1 - y0
    x = x0
    while x < x1 - 5:
        w = min(r.choice((10, 14, 18, 24)), x1 - x)
        if x1 - x - w < 6:
            w = x1 - x
        a, b, c = x + .8, x + w - .8, r.random()
        if not k.near:
            if c < .8:
                stand(k, a, b, y0 + .5, y1 - .5, z, z + r.choice((2.2, 3.4, 4.6)), r.choice((HULL, MACHINE, PLATES)), r.choice((TRIM, HULL, MACHINE)))
        elif c < .30:
            n, m = max(1, round((b - a) / 4.4)), max(1, round(d / 6.5))
            for i in range(n):
                for j in range(m):
                    u, v, e, g = lerp(a, b, (i + .5) / n), lerp(y0, y1, (j + .5) / m), (b - a) / n / 2 - .35, d / m / 2 - .4
                    stand(k, u - e, u + e, v - g, v + g, z, z + 2.5, MACHINE, TRIM)
                    fan(k, u, v, z + 2.5, min(e, g) * .75)
        elif c < .52:
            h = r.choice((3.4, 4.4, 5.6))
            stand(k, a, b, y0 + .6, y1 - .8, z, z + h, HULL, TRIM)
            k.box(a + .8, b - .8, y0 + .35, y0 + .8, z + .9, z + h - .8, MACHINE)
            less(k, 4)
            for i in range(max(1, round((b - a) / 5))):
                u = lerp(a, b, (i + .5) / max(1, round((b - a) / 5)))
                stand(k, u - 1.4, u + 1.4, y0 + 1.6, y1 - 2.0, z + h, z + h + r.choice((.5, 1.1, 1.6)), MACHINE, UNDER)
            k.box(a, b, y0 + .25, y0 + .7, z + h - .5, z + h - .2, HULL)
            less(k, 0)
        elif c < .70:
            # Tanks lying side by side.
            R = min(1.9, d / 5)
            n = max(1, int((b - a) / (2 * R + .7)))
            for i in range(n):
                u = lerp(a, b, (i + .5) / n)
                k.pipe([(u, y0 + .7, z + R + .6), (u, y1 - 1.0, z + R + .6)], R, 8, HULL)
                for v in (y0 + 2, y1 - 2.4):
                    k.box(u - R * .8, u + R * .8, v - .3, v + .3, z - .1, z + R * .8, TRIM)
                    less(k, 0, 1)
            k.box(a, b, (y0 + y1) / 2 - .4, (y0 + y1) / 2 + .4, z + 2 * R + .55, z + 2 * R + .8, TRIM)
        elif c < .9:
            # Wedges of glass over a hall, a lit cheek to each.
            n = max(1, round((b - a) / 4))
            for i in range(n):
                u, v = lerp(a, b, i / n), lerp(a, b, (i + 1) / n) - .3
                p = [(u, y0 + 1, z), (v, y0 + 1, z), (v, y1 - 1, z), (u, y1 - 1, z)]
                face(k, [(u, y0 + 1, z + .3), (v, y0 + 1, z + 2.6), (v, y1 - 1, z + 2.6), (u, y1 - 1, z + .3)], WATER, (0, 0, 1))
                face(k, [(v, y0 + 1, z), (v, y1 - 1, z), (v, y1 - 1, z + 1.7), (v, y0 + 1, z + 1.7)], WATER, (1, 0, 0))
                face(k, [(v, y0 + 1, z + 1.7), (v, y1 - 1, z + 1.7), (v, y1 - 1, z + 2.6), (v, y0 + 1, z + 2.6)], ENGINE, (1, 0, 0), coded(TUBE * 17 + WHITE, [(0, 0), (1, 0), (1, 1), (0, 1)]))
                for e, s in ((y0 + 1, -1), (y1 - 1, 1)):
                    face(k, [(u, e, z), (v, e, z), (v, e, z + 2.6), (u, e, z + .3)], HULL, (0, s, 0))
        x += w


def marker(k, x, y, z, h, turn=0.0):
    """A blade of white steel one steers by, light down its edge."""
    with k.at(x, y, 0, turn):
        if k.far:
            return
        k.loft([(rect(-.5, .5, -2.2, 2.2), z), (rect(-.35, .35, -.2, 2.2), z + h * .7), (rect(-.15, .15, 1.5, 2.2), z + h)], HULL)
        less(k, -2)
        tube(k, (0, 2.35, z + 2), (0, 2.35, z + h * .98), k.by(.15, .35, .6), ICE)
        if k.near:
            blinker(k, 0, 1.85, z + h + .3, .3)
            stand(k, -1.6, 1.6, -3.4, 3.4, z, z + .7, TRIM, HULL)


def screen_of_glass(k, a, b, z):
    """Leaning panes that take the breath of what lifts off."""
    l = math.dist(a, b)
    if k.far:
        return
    n = max(1, round(l / k.by(6, 16, 40)))
    with k.wall(a, b):
        for i in range(n):
            u, v = lerp(0, l, i / n) + .15, lerp(0, l, (i + 1) / n) - .15
            face(k, [(u, z + .5, 0), (v, z + .5, 0), (v, z + 5.6, -2.4), (u, z + 5.6, -2.4)], WATER, (0, 0, 1))
            face(k, [(u, z + .5, -.1), (v, z + .5, -.1), (v, z + 5.6, -2.5), (u, z + 5.6, -2.5)], WATER, (0, 0, -1))
            if k.near:
                k.bar((u - .15, z, .1), (u - .15, z + 5.8, -2.5), .3, .5, HULL)
                less(k, 0)
                k.bar((u - .15, z, -4.2), (u - .15, z + 4.6, -2.1), .22, .22, HULL)
                less(k, 0, 1)
        k.box(0, l, z - .1, z + .6, -.6, .5, HULL)
        less(k, 0)


def lookout(k, d, r):
    """At the corner of a door, the glass cabin of whoever works it, on a drum of white steel, a mast by it."""
    x, y, w, l, z, q, n, way = d
    if k.far:
        return
    ex, ey = (w / 2, l / 2) if q % 2 == 0 else (l / 2, w / 2)
    sx, sy = (1 if x < AX else -1), (1 if way == 0 else -1 if way == 2 else (1 if y < 0 else -1))
    x, y = x + sx * (ex + 11 + w * .03), y + sy * (ey - 12)
    n = k.by(8, 6, 4)
    o = lambda R: ring(x, y, R, n, PI / n)
    k.loft([(o(3.6), z - .1), (o(3.6), z + 1.0), (o(3.2), z + 1.1)], HULL, TRIM, TRIM)
    less(k, -2)
    k.loft([(o(3.0), z + 1.0), (o(3.3), z + 3.8)], WATER, TRIM)
    less(k, -1, -2)
    k.loft([(o(3.8), z + 3.7), (o(4.0), z + 4.0), (o(3.6), z + 4.5)], HULL, HULL, TRIM)
    if k.near:
        for a, b in edges(o(3.24)):
            ray(k, a, b, z + 3.0, .5, WHITE, .12)
        k.box(x + 1.6, x + 1.84, y - .12, y + .12, z + 4.4, z + 13, HULL)
        less(k, 0)
        tube(k, (x + 1.72, y - .9, z + 13), (x + 1.72, y + .9, z + 13), .16, FLOOD)


def tie(k, a, b, z, R):
    """A gangway of glass from one wall to the next."""
    n = k.by(10, 6, 4)
    o = [(R * math.cos(TAU * (i + .5) / n), R * math.sin(TAU * (i + .5) / n)) for i in range(n)]
    for (y0, z0), (y1, z1) in zip(o, o[1:] + o[:1]):
        m = ((y0 + y1) / 2, (z0 + z1) / 2)
        lit_ = abs(m[1]) < R * .35
        face(k, [(a[0], a[1] + y0, z + z0), (b[0], b[1] + y0, z + z0), (b[0], b[1] + y1, z + z1), (a[0], a[1] + y1, z + z1)], HULL if m[1] < -R * .5 else ENGINE if lit_ else WATER, (0, *m), coded(TUBE * 17 + WHITE, [(0, 0), (1, 0), (1, 1), (0, 1)]) if lit_ else None)
    for i in range(k.by(4, 2, 0)):
        x = lerp(a[0], b[0], i / k.by(3, 1, 1)) - .3
        k.beam([(x, a[1] + y * 1.06, z + e * 1.06) for y, e in [*o, o[0]]], .6, .5, HULL)


def ravine(k, path, w, r, seed):
    """A slanting trench between two floors, all technique: mains side by side, housings, lamps down its walls."""
    for l, a, turn in legs(path):
        if k.far:
            continue
        with k.at(*a, 0, turn):
            for i, (v, R) in enumerate(((.30, 1.3), (.18, .8), (.09, .8), (.42, .6))[:k.by(4, 2, 0)]):
                y, z = v * w, LOW + 2.4
                m = l * (.3 + .13 * i)
                k.pipe([(1, y, z), (m, y, z), (m + 3, y, z + 4), (m + 16, y, z + 4), (m + 19, y, z), (l - 1, y, z)] if k.near and l > 70 else [(1, y, z), (l - 1, y, z)], R, k.by(6, 4, 3), (HULL, TRIM, HULL, MACHINE)[i])
                less(k, -1, -2)
            for j in range(round(l / 14) if k.near else 0):
                x = 14 * j + 5
                k.box(x - .4, x + .4, w * .03, w * .47, LOW - .1, LOW + 1.4, TRIM)
                less(k, 0)
                k.bar((x, w * .5, LOW + 13), (x, -w * .5, LOW + 13), .5, .9, HULL)
                less(k, 0, 1)
            works(k, (4, l - 4, -w * .42, -w * .04), LOW, random.Random(seed))
            for s in (-1, 1):
                line(k, [(3, s * w * .46, LOW + 6), (l - 3, s * w * .46, LOW + 6)], k.by(.16, .4, .6), WHITE if s < 0 else ICE)


def footbridge(k, a, b, w, hue=WHITE):
    """A way over a gallery: white deck, glass sides, a line of light under each hand."""
    if k.far:
        return
    k.bar(a, b, w, 1.1, HULL, DECK)
    d = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized()
    for s in (-1, 1):
        p, q = [Vector(e) + d * (s * w / 2) for e in (a, b)]
        up = Vector((0, 0, 1.6))
        if k.near:
            for t in (-1, 1):
                face(k, [p, q, q + up, p + up], WATER, d * t)
            k.bar(p + up, q + up, .22, .16, HULL)
        line(k, [tuple(p + d * s * .1), tuple(q + d * s * .1)], k.by(.14, .3, .5), hue)


def tubeway(k, pts, R, z, r):
    """The trains: a tube of glass on white rings and legs, out to the edge."""
    n = k.by(10, 6, 4)
    o = [(R * math.cos(TAU * (i + .5) / n), R * .86 * math.sin(TAU * (i + .5) / n)) for i in range(n)]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        l = math.dist((ax, ay), (bx, by))
        with k.at(ax, ay, 0, math.atan2(by - ay, bx - ax)):
            for i in range(n):
                (y0, z0), (y1, z1) = o[i], o[(i + 1) % n]
                m = ((y0 + y1) / 2, (z0 + z1) / 2)
                low = m[1] < -R * .3
                up = abs(m[1]) < R * .3
                face(k, [(-.4 * R, y0, z + z0), (l + .4 * R, y0, z + z0), (l + .4 * R, y1, z + z1), (-.4 * R, y1, z + z1)], HULL if low else ENGINE if up else WATER, (0, *m),
                     coded(TUBE * 17 + WHITE, [(0, 0), (1, 0), (1, 1), (0, 1)]) if up else None)
            if k.far:
                continue
            m = max(2, round(l / k.by(9, 27, 60)))
            for i in range(m + 1):
                x = lerp(0, l, i / m)
                if k.near:
                    k.beam([(x, y * 1.04, z + e * 1.04) for y, e in [*o, o[0]]], .7, .5, HULL)
                if i % 4 == 2 or not k.near:
                    k.loft([(rect(x - 1.6, x + 1.6, -2.4, 2.4), LOW - .1), (rect(x - .9, x + .9, -1.2, 1.2), z - R - 3), (rect(x - 1.2, x + 1.2, -R * .8, R * .8), z - R * .7)], HULL)
                    less(k, -1, -2)


# ---- The whole ----

def spatioport(k, p, s):
    r = random.Random(s * 313 + 64)
    F = floors()
    with k.heap("body"):
        o = rect(-450, 450, -450, 450)
        k.loft([(o, DEEP), (o, 0), (o, LOW)], [PLATES, WATER], DECK, TRIM)
        for q in ((W - 12, E + 12, -460.5, -430), (W - 24, E + 20, 430, 460.5), (-460.5, -430, 50, 112), (430, 460.5, -102, -42)):
            # (Where the galleries and the slanting trenches come out.)
            k.box(*q, DEEP + 1, LOW + .01 if q[1] > 0 else LOW - .01, WATER, DECK)
        for o, z, top in F:
            w = shift(o, [-6.4] * len(o))
            k.loft([(w, DEEP + .5), (w, 0), (w, z - 3.6), (o, z - 3.5), (o, z)] if not k.far else [(o, DEEP + .5), (o, 0), (o, z)], [PLATES, WATER, TRIM, HULL] if not k.far else [PLATES, WATER], top, TRIM)
        t = poly(*TERRACE)
        k.loft([(shift(t, [-6.4] * len(t)), DEEP + .25), (shift(t, [-6.4] * len(t)), TOP - 3), (t, TOP - 2.9), (t, TOP)] if not k.far else [(t, DEEP + .25), (t, TOP)], [WATER, TRIM, HULL] if not k.far else HULL, DECK, TRIM)
    if not k.far:
        with k.heap("cut"):
            for d in DOORS:
                door_cut(k, d)
            for x0, x1, y0, y1, z in SLITS:
                k.box(x0, x1, y0, y1, z - 13, z + 5, PLATES, DECK)
    for (o, z, top) in F:
        n, pale = len(o), top == HULL
        shapes = []
        if not k.far:
            shapes = [(shift(o, [-1.0] * n), HULL if not pale else DECK), (shift(o, [-6.0] * n), HULL if pale else DECK), (shift(o, [-7.2] * n), top)]
            shapes += [(q, DECK) for q in tiles(shift(o, [-8] * n), 52, k.by(1.6, 2.4, 3))]
        for q, m in FIELDS:
            if holds(o, sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)):
                shapes += [(q, m)] + (hatch(q, HULL if m != HULL else WATER, k.by(16, 32, 60)) if not k.far else [])
        for d in DOORS:
            if holds(o, d[0], d[1]):
                shapes += door_paint(k, d)
        k.inlay(z, top, shapes)
    if not k.far:
        n = len(t)
        k.inlay(TOP, DECK, [(shift(t, [-1.2] * n), HULL), (shift(t, [-3.4] * n), DECK), (shift(t, [-9] * n), SHELL)])
    with laid(k):
        for d in DOORS:
            gate(k, d, r)
        for z, *pts in WAYS:
            if k.far:
                trace(k, pts, z + .6, 3, None, ICE)
                continue
            trace(k, pts, z + .27, k.by(2.6, 3.2, 4), HULL if z < 100 else UNDER)
            trace(k, pts, z + .45, k.by(.7, 1.2, 2), None, ICE)
            x, y = pts[0]
            stand(k, x - 2.4, x + 2.4, y - 2.4, y + 2.4, z, z + .4, HULL, HULL)
        for d in (DOORS[:2] + DOORS[4:7]) if not k.far else ():
            arrows(k, d, d[4])
        for q in SLITS:
            slit(k, q, r)
        for o, z, _ in F:
            underlined(k, o, z, r)
        underlined(k, t, TOP, r)
        for o, z, low in SHELVES:
            shelf(k, poly(*o), z, low, r)
        gallery(k, W, -14, -440, 440, r)
        gallery(k, 134, E, -440, 440, r)
        crystal(k, -372, 92, 18, lambda f: lerp(38, 48, f), lambda f: lerp(126, 137, f ** 1.3), r)
        crystal(k, 206, 414, 8, lambda f: lerp(45, 27, f), lambda f: lerp(135, 119, f), r)
        porch(k, r)
        with k.at(AX, HUB):
            hub(k, r)
            with k.at(0, 10):
                blade(k, TOP + 14, 262, 6.5, 299, 31, 10, 7, r, (.26, .48, .66, .79, .88))
        for q, z in WORKS:
            works(k, q, z, random.Random(q[0] * 7 + q[2]))
        for d in DOORS:
            lookout(k, d, r)
        ravine(k, ((-458, 81), (-356, 87), (-346, 92), (-130, 92), (W - 2, 178)), 22, r, 5)
        ravine(k, ((268, -72), (464, -72)), 21, r, 9)
        tubeway(k, ((118, -222), (268, -72), (475, -72)), 5.2, 97, r)
        for a, b in (((-14, -222, TOP - .4), (W + 1, -222, 88)), ((-14, 24, TOP - .4), (W + 1, 24, 88)), ((-14, 212, TOP - .4), (W + 1, 212, 100)), ((134, -222, TOP - .4), (E - 1, -222, 100)), ((134, 106, TOP - .4), (E - 11, 106, 94)), ((-14, -330, TOP - .4), (W + 13, -330, 98)), ((134, -350, TOP - .4), (E - 13, -350, 109)), ((134, 300, TOP - .4), (E - 11, 300, 94)), ((-14, 340, TOP - .4), (W + 1, 340, 100))):
            footbridge(k, a, b, 7)
        for a, b, z in (((-146, -160), (-338, -160), 88), ((-344, -160), (-452, -160), 88), ((-310, 130), (-310, 330), 100), ((-104, 270), (-104, 400), 100), ((340, -118), (264, -118), 100), ((320, -300), (320, -420), 100), ((306, 128), (306, 24), 84), ((322, 306), (440, 306), 84)):
            screen_of_glass(k, a, b, z)
        for x, y, z, h, a in ((-314, -150, 88, 46, 0), (-314, 40, 88, 40, 0), (-338, -300, 88, 34, 0), (-338, -430, 88, 34, 0), (-300, 330, 100, 40, 0), (-90, 440, 100, 48, 0), (280, -130, 100, 44, 0), (346, -444, 100, 34, 0), (322, 150, 84, 46, 0), (322, 400, 84, 38, 0), (176, -140, 84, 30, 0), (460, 180, 84, 36, 0)):
            marker(k, x, y, z, h, a)
        forecourt(k, r)
        rims(k, r)


def hub(k, r):
    """What the tower stands on: a hall with cut corners between the two halves of the terminal."""
    o = poly((-52, -46, 16), (52, -46, 16), (52, 46, 16), (-52, 46, 16))
    n = len(o)
    k.loft([(o, TOP - .1), (o, TOP + 9)], WATER, DECK, TRIM)
    p = shift(o, [2.4] * n)
    k.loft([(p, TOP + 8), (p, TOP + 9.6)], HULL, HULL, HULL)
    if k.far:
        return
    for i, (a, b) in enumerate(edges(o)):
        lobby(k, a, b, TOP + .3, 5.0, i, .1)
        ray(k, *edges(p)[i], TOP + 8.6, k.by(.35, .6, 1), ICE)
        if k.near:
            with k.wall(a, b):
                m = max(1, round(math.dist(a, b) / 6))
                for j in range(m + 1):
                    u = math.dist(a, b) * j / m
                    k.box(u - .25, u + .25, TOP, TOP + 8, -.5, .5, HULL)
                    less(k, 0, 2, 4)
    q = shift(o, [-9] * n)
    k.loft([(q, TOP + 9), (q, TOP + 14), (shift(q, [-2] * n), TOP + 15)], [PLATES, HULL], HULL, TRIM)
    for i, (a, b) in enumerate(edges(q)):
        lobby(k, a, b, TOP + 9.8, 3.8, i + 3, .1)


def forecourt(k, r):
    """Before the doors of the terminal: two long waters, lamps, those who come and go."""
    for s in (-1, 1):
        # Black water, a line of light round it, white slabs one crosses on.
        q = (AX + s * 48 - 10, AX + s * 48 + 10, -450, -386)
        flat(k, rect(*q), TOP + .5, WATER)
        if k.far:
            continue
        frame(k, rect(q[0] - 1.2, q[1] + 1.2, q[2] - 1.2, q[3] + 1.2), rect(*q), TOP - .1, TOP + .8, HULL, HULL)
        band(k, rect(q[0] - .1, q[1] + .1, q[2] - .1, q[3] + .1), rect(q[0] + .5, q[1] - .5, q[2] + .5, q[3] - .5), TOP + .85, None, ICE)
        for y in (-436, -418, -400):
            stand(k, q[0] - 1.2, q[1] + 1.2, y - 1.6, y + 1.6, TOP, TOP + 1.1, HULL, HULL)
            line(k, [(q[0], y - 1.75, TOP + .9), (q[1], y - 1.75, TOP + .9)], k.by(.1, .2, .4), WHITE)
        # Three blades of white steel and light, higher and higher towards the doors.
        for g in range(3):
            marker(k, AX + s * 30, -448 + 14 * g, TOP, 12 + 5 * g)
    # The road that comes in from the town.
    k.box(AX - 11, AX + 11, -479, -466, TOP - 2.6, TOP + .3, HULL, DECK)
    less(k, 4)
    for s in (-1, 1) if not k.far else ():
        k.box(*sorted((AX + s * 10.4, AX + s * 11)), -479, -468, TOP + .2, TOP + 1.4, HULL)
        line(k, [(AX + s * 11.1, -479, TOP - .6), (AX + s * 11.1, -468, TOP - .6)], k.by(.16, .3, .5), WHITE)
        strip(k, (AX + s * 9, -478), (AX + s * 9, -424), k.by(.5, .9, 2), TOP + .6, None, WHITE)
    if not k.near:
        return
    for i in range(7):
        for s in (-1, 1):
            x, y = AX + s * 22, -452 + 9 * i
            stand(k, x - .12, x + .12, y - .12, y + .12, TOP, TOP + 5, HULL)
            tube(k, (x, y - 1.2, TOP + 5), (x, y + 1.2, TOP + 5), .14, WHITE)
    for i in range(26):
        someone(k, AX + r.uniform(-20, 20), r.uniform(-458, -380), TOP + .02, r.uniform(0, TAU), r)
    for i in range(24):
        s = r.choice((-1, 1))
        someone(k, AX + s * r.uniform(58, 70), r.uniform(-360, 400), TOP + .3, r.uniform(0, TAU), r)


def rims(k, r):
    for o, z, _ in (*floors(), (poly(*TERRACE), TOP, 0)):
        for i, (a, b) in enumerate(edges(o)):
            l = math.dist(a, b)
            out = max(abs(a[0] + b[0]), abs(a[1] + b[1])) > 880 or abs(a[0] + b[0]) + abs(a[1] + b[1]) > 1660
            if out and l > 26:
                n = max(1, round(l / 44))
                g = r.randrange(8)
                rim(k, a, b, z, "".join("mhpm.shp"[(j + g) % 8] for j in range(n)), r)
    # The ends of the galleries and of the two slanting trenches: a gate of glass, lower.
    for a, b in (((W + 1, -467), (-1, -467)), ((121, -467), (E + 2, -467)), ((18, 467), (W - 20, 467)), ((E + 16, 467), (102, 467)), ((-467, 93), (-467, 69)), ((467, -83), (467, -61))):
        a, b = (b, a) if a[0] > b[0] and a[1] < 0 or a[0] < b[0] and a[1] > 400 else (a, b)
        rim(k, a, b, 77, "shs" if math.dist(a, b) > 60 else "s", r)


def tour_port(k, p, s):
    """The control tower by itself: the blade of the port on a foot of the same floors, one of black glass, one white; a
    hangar in the lower, a hall of glass under the upper, a way out to the port."""
    r = random.Random(s * 317 + 56)
    a = poly((-43, -43, 12), (43, -43, 18), (43, 43, 10), (-43, 43, 22))
    b = poly((-38, -12), (-22, -28), (22, -28, 8), (38, -12, 8), (38, 38, 10), (-22, 38), (-38, 22))
    door = (4, -36.5, 10, 10, 48, 0, 2, 0)
    with k.heap("body"):
        n = len(a)
        w, back = shift(a, [-10.6] * n), shift(a, [-7] * n)
        k.loft([(w, -91), (w, 0), (w, 38.8), (back, 38.9), (back, 44.5), (a, 44.6), (a, 48)] if not k.far else [(a, -91), (a, 0), (a, 48)], [PLATES, WATER, TRIM, PLATES, TRIM, HULL] if not k.far else [PLATES, WATER], WATER, TRIM)
        n = len(b)
        k.loft([(shift(b, [-3.5] * n), 40), (shift(b, [-3.5] * n), 57), (b, 57.1), (b, 60)] if not k.far else [(b, 40), (b, 60)], [WATER, TRIM, HULL] if not k.far else HULL, HULL, TRIM)
    if not k.far:
        n = len(a)
        k.inlay(48, WATER, [(shift(a, [-.6] * n), HULL), (shift(a, [-2.6] * n), WATER)] + [(q, HULL) for q in ([(-40, -32), (-32, -40), (-28, -40), (-40, -28)], [(-40, -24), (-24, -40), (-20, -40), (-40, -20)])])
        n = len(b)
        k.inlay(60, HULL, [(shift(b, [-3] * n), DECK), (shift(b, [-3.8] * n), HULL)] + [(o, WATER) for o in (rect(26, 33, -8, 28), [(-34, -10), (-27, -17), (-27, 20), (-34, 20)])])
    with laid(k):
        with k.at(0, 6):
            o = poly((-22, -26, 7), (22, -26, 7), (22, 27, 7), (-22, 27, 7))
            foot = shift(o, [0] * len(o))
            k.loft([(foot, 59.9), (foot, 67), (shift(foot, [1.4] * len(o)), 67.1), (shift(foot, [1.4] * len(o)), 68.4)], [WATER, TRIM, HULL], HULL, TRIM)
            if not k.far:
                for i, (u, v) in enumerate(edges(foot)):
                    lobby(k, u, v, 60.3, 5, i, .1)
                    ray(k, *edges(shift(foot, [1.4] * len(o)))[i], 67.5, k.by(.3, .5, 1), ICE)
            with k.at(0, 6):
                blade(k, 68, 216, 6.5, 259, 24, 9.4, 5.5, r, (.26, .48, .66, .79, .88))
        for o, z in ((a, 48), (b, 60)):
            if not k.far:
                band(k, shift(o, [-1.0] * len(o)), shift(o, [-k.by(1.5, 2, 3)] * len(o)), z + .3, None, ICE)
                for i, (u, v) in enumerate(edges(o)):
                    ray(k, u, v, z - 2, k.by(.3, .5, 1), ICE)
                    balustrade(k, u, v, z, -.3)
        if k.far:
            return
        for i, (u, v) in enumerate(edges(shift(a, [-7] * len(a)))):
            if math.dist(u, v) > 5:
                lobby(k, u, v, 39.2, 4.8, i, .1)
        for i, (u, v) in enumerate(edges(shift(b, [-3.5] * len(b)))):
            for j in range(2):
                lobby(k, u, v, 48.3 + 4.4 * j, 3.9, i + j, .1)
        with k.at(0, 0, -40):
            for i, (u, v) in enumerate(edges(shift(a, [-4.4] * len(a)))):
                l = math.dist(u, v)
                if l > 20:
                    rim(k, u, v, 88, ("m", "sh", "m", "ps")[i // 2 % 4] if l > 34 else "s", r, -50)
        for x, y, h in ((35, 33, 16), (-35, -9, 13)):
            marker(k, x, y, 60, h)
        if k.near:
            flight(k, (0, -40, 48), (0, -27, 60), 9, 20)
            for t_ in (-1, 1):
                k.bar((t_ * 4.9, -40.5, 48.6), (t_ * 4.9, -26.5, 61.2), .4, 1.4, HULL)
                line(k, [(t_ * 4.65, -40.5, 49.0), (t_ * 4.65, -26.5, 61.6)], .1, WHITE)
            works(k, (26.5, 32.5, -7, 27), 60, r)
            works(k, (-33, -28, -8, 19), 60, r)
            for _ in range(9):
                someone(k, r.uniform(-20, 20), r.uniform(-41, -38), 48.05, r.uniform(0, TAU), r)
        flat(k, rect(12, 34, -39, -33), 48.4, WATER)
        band(k, rect(11.9, 34.1, -39.1, -32.9), rect(12.5, 33.5, -38.5, -33.5), 48.85, None, ICE)
        # What ties it to the port: a gangway of glass on its white rings.
        tie(k, (37, 22), (44.6, 22), 53, 3.0)
        frame(k, rect(11.2, 34.8, -39.8, -32.2), rect(12, 34, -39, -33), 47.9, 48.8, HULL, HULL)
        for s_ in (-1, 1):
            k.pipe([(-37, s_ * 1.6 + 4, 44), (-42, s_ * 1.6 + 4, 44), (-42, s_ * 1.6 + 4, -88)], .9, k.by(6, 4, 3), HULL)
            less(k, -1, -2)
