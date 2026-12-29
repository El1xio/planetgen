"""Style "neon", the racks: its starport, the night port. Five broad floors, dark and wet, slide past one another round a
covered street of glass that comes in from the south, bends, and goes out to the east; in the floors the doors of the
hangars, shut, framed in light, and the lines that lead to them; under the rim, between pylons, the racks of those who
live off it. The tower stands where the street bends: a rack of lit cabins against a black blade, finer and finer."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, lerp, rect, ring, soft, square, turned
from recettes_neon import ACID, CYAN, HUES, LETTERS, MAG, PAINTS, RED, SCREEN, SHEET, STALL, SUNK, TUBE, awning, blade, board, coded, huts, laid, lanterns, less, panel, screen, someone, stand, tank, tube
from recettes_neon_blocs import clip, coolers, dishes, flight, front, line, market, pane, plant, post, shift, shops, sides, town, yard
from recettes_neon_quartiers import about, band, dome, radar, sheet, strip

LOW, DEEP = 60.0, -105.0  # the floor of the trenches; the foot of it all
# Where the street runs: its corners.
WAY = ((-90, -418), (-90, -60), (150, 180), (300, 180))
# The doors: middle, width and depth, floor, quarter turns, leaves, how the light runs to them (a side: -y, +x, +y, -x).
DOORS = (
    (-388, -172, 75, 100, 96, 0, 4, 3), (-284, -172, 75, 100, 96, 0, 4, 1),
    (-420, -286, 45, 60, 96, 0, 2, 0), (-352, -286, 45, 60, 96, 0, 2, 0), (-284, -286, 45, 60, 96, 0, 2, 0),
    (-372, 150, 120, 160, 88, 0, 6, 2), (-212, 150, 120, 160, 88, 0, 6, 2),
    (-22, 268, 75, 100, 88, 1, 4, 3), (-22, 382, 75, 100, 88, 1, 4, 3),
    (392, 352, 75, 100, 80, 0, 4, 0), (168, 304, 45, 60, 80, 0, 2, 2), (240, 304, 45, 60, 80, 0, 2, 2),
    (366, 24, 120, 160, 88, 1, 6, 0), (206, -40, 75, 100, 88, 0, 4, 0),
    (330, -176, 45, 60, 88, 1, 2, 1), (330, -252, 45, 60, 88, 1, 2, 1),
    (110, -384, 75, 100, 96, 1, 4, 3), (300, -414, 45, 60, 96, 1, 2, 3))
# How far the paint and the light of each run out.
LONG = (0, 0, 134, 134, 134, 172, 218, 74, 74, 72, 116, 116, 96, 118, 98, 98, 98, 96)
# The great fields of colour: floor, matter, outline.
FIELDS = (
    (96, SHELL, ((-462, -392), (-396, -458), (-312, -458), (-256, -402), (-256, -336), (-462, -336))),
    (96, HULL, ((-462, -246), (-452, -256), (-262, -256), (-250, -244), (-262, -232), (-452, -232))),
    (88, HULL, ((-462, -36), (-446, -50), (-196, -50), (-120, 26), (-120, 46), (-446, 46), (-462, 30))),
    (88, SHELL, ((-128, 330), (-86, 330), (-86, 462), (-122, 462), (-134, 450), (-134, 336))),
    (88, HULL, ((-298, 252), (-286, 252), (-286, 450), (-298, 450))),
    (96, HULL, ((-40, -258), (136, -258), (220, -342), (190, -342), (170, -330), (-40, -330))),
    (88, HULL, ((44, -212), (150, -212), (150, -100), (128, -78), (66, -78), (44, -100))),
    (88, HULL, ((250, -318), (440, -318), (462, -298), (462, -292), (270, -292), (240, -262), (240, -308))),
    (80, HULL, ((104, 208), (130, 232), (340, 232), (340, 256), (120, 256), (104, 240))),
    (88, SHELL, ((262, 98), (274, 110), (440, 110), (452, 98), (452, 128), (234, 128))))
# Floors laid over the floors: outline, height, matter, their sides that have a rail (none said: all).
SHELVES = (
    (((-238, -446, 16), (-124, -446), (-124, -130, 32), (-212, -130, 20), (-212, -228), (-238, -254)), 103, HULL),
    (((-134, -66), (-134, -44), (50, 140), (50, 200, 16), (10, 200), (-110, 80), (-134, 80, 14), (-134, -60)), 95, HULL),
    (((-42, -214), (30, -214, 10), (30, -76), (226, 120), (200, 146), (170, 146), (-42, -66)), 95, SHELL),
    (((278, 214), (344, 214, 14), (344, 448, 20), (300, 448, 16), (300, 288), (278, 266)), 88, HULL),
    (((358, -452, 20), (420, -452), (462, -410), (462, -286, 16), (404, -286), (358, -332)), 103, SHELL))


def poly(*pts):
    """An outline of right angles or not, its corners cut at 45 degrees by their third number."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        c = p[2] if len(p) > 2 else 0
        if not c:
            out.append((p[0], p[1]))
            continue
        for q in (pts[i - 1], pts[(i + 1) % n]):
            l = math.dist(p[:2], q[:2])
            out.append((p[0] + (q[0] - p[0]) * c / l, p[1] + (q[1] - p[1]) * c / l))
    return out


def along_way(off):
    """The street moved to its left by `off`: its corners."""
    out, w = [], WAY
    for i in range(len(w)):
        a, b = w[max(i - 1, 0)], w[min(i, len(w) - 2) + (0 if i else 0)]
        d = [math.atan2(q[1] - p[1], q[0] - p[0]) for p, q in ((w[max(i - 1, 0)], w[max(i, 1)]), (w[min(i, len(w) - 2)], w[min(i, len(w) - 2) + 1]))]
        m, h = (d[0] + d[1]) / 2, (d[1] - d[0]) / 2
        l = off / math.cos(h)
        out.append((w[i][0] - math.sin(m) * l, w[i][1] + math.cos(m) * l))
    return out


# The floors: outline, height, matter of its top.
def floors():
    l, e = along_way(41), along_way(-41)
    a = poly((-470, -470, 74), (-300, -470, 12), (-288, -458), (-150, -458), (l[0][0], -440), (l[1][0], -102, 34), (-330, -102), (-344, -88), (-470, -88, 24))
    b = poly((-470, -58, 16), (-330, -58), (-316, -72), (l[1][0] - 8, -72), l[1], (58, 58 + l[1][1] - l[1][0]), (58, 470, 26), (-128, 470), (-140, 458), (-250, 458), (-262, 470), (-470, 470, 116), (-470, 262), (-446, 238), (-446, 150), (-470, 126))
    c = poly((90, 90 + l[1][1] - l[1][0]), l[2], (470, l[2][1], 10), (470, 470, 84), (330, 470), (316, 456), (190, 456), (176, 470), (90, 470, 22))
    d = poly((e[1][0], -222, 0), (152, -222), (258, -328), (446, -328), (470, -304), (470, -120), (450, -100), (450, -40), (470, -20), (470, e[2][1], 12), e[2], e[1])
    f = poly((e[0][0], -470, 16), (150, -470), (162, -458), (250, -458), (262, -470), (470, -470, 98), (470, -356, 10), (246, -356), (140, -250), (e[0][0], -250))
    return ((a, 96, DECK), (b, 88, DECK), (c, 80, DECK), (d, 88, DECK), (f, 96, DECK))


def door_cut(k, d):
    x, y, w, l, z, q, n, _ = d
    with k.at(x, y, 0, q * PI / 2):
        k.loft([(soft(0, 0, w, l, w * .12, 1), z - 2.4), (soft(0, 0, w, l, w * .12, 1), z + 5)], TRIM, TRIM, TRIM)


def way_of(d):
    """From a door out to where one comes from: the middle of its side, the way out, the width of that side, the room there is."""
    x, y, w, l, z, q, n, way = d
    ex, ey = (w / 2, l / 2) if q % 2 == 0 else (l / 2, w / 2)
    ux, uy = ((0, -1), (1, 0), (0, 1), (-1, 0))[way]
    return (x + ux * ex, y + uy * ey), (ux, uy), 2 * (ex if uy else ey)


def swath(a, b):
    """A band along the street, from `a` to `b` metres to its left."""
    return along_way(a) + along_way(b)[::-1]


def round_door(k, d):
    """What is painted about a door: outlines in the world, matters."""
    x, y, w, l, z, q, n, way = d
    at = lambda o: [(x + u, y + v) for u, v in turned(o, q * PI / 2)]
    m, c = 5 + w * .06, w * .12
    out = [(at(soft(0, 0, w + 2 * m + 6, l + 2 * m + 6, c + m * .6 + 1.8, 1)), HULL), (at(soft(0, 0, w + 2 * m, l + 2 * m, c + m * .6, 1)), STONE), (at(soft(0, 0, w + 6.4, l + 6.4, c + 1.9, 1)), TRIM)]
    if k.far:
        out.append((at(soft(0, 0, w, l, c, 1)), MACHINE))
        return out[:1] + out[3:]
    if k.near:
        # The threshold: slanted stripes on the pale border, on the side one comes from.
        (px, py), (ux, uy), wide = way_of(d)
        n_ = max(4, round(wide * .62 / 5))
        for i in range(n_):
            t = lerp(-wide * .31, wide * .31, (i + .5) / n_)
            f = lambda s, o: (px + ux * o - uy * s, py + uy * o + ux * s)
            out.append(([f(t - 1.2, 3.9), f(t + 1.2, 3.9), f(t + 3.0, 3.6 + m - 4.4), f(t + .6, 3.6 + m - 4.4)], HULL))
    return out


def lanes(k, d, long):
    """The paint of the way to a door: a pale lane, arrows in it."""
    (px, py), (ux, uy), wide = way_of(d)
    f = lambda s, o: (px + ux * o - uy * s, py + uy * o + ux * s)
    w, a, m = wide * .36, 6 + d[2] * .06, max(1, round(long / k.by(22, 40, 60)))
    out = [([f(-w, a), f(w, a), f(w, long - w * .5), f(w * .5, long), f(-w * .5, long), f(-w, long - w * .5)], WATER)]
    if not k.far:
        for i in range(m):
            o = lerp(a + 10, long - w * .5, (i + .5) / m)
            for s in (-1, 1):
                out.append(([f(0, o - 5), f(s * w * .62, o + w * .32 - 5), f(s * w * .62, o + w * .32 + 1), f(0, o + 1)], HULL))
    return out


def frame(k, o, i, z0, z1, mat, top=None):
    """A raised frame between two outlines."""
    n = len(o)
    v = [(x, y, z) for z in (z0, z1) for p in (o, i) for x, y in p]
    f = []
    for a in range(n):
        b = (a + 1) % n
        f += [((a, b, 2 * n + b, 2 * n + a), mat, 0, None), ((n + b, n + a, 3 * n + a, 3 * n + b), mat, 0, None), ((2 * n + a, 2 * n + b, 3 * n + b, 3 * n + a), top or mat, 0, None)]
    k.put(v, f + [((b_, a_, n + a_, n + b_), mat, 0, None) for a_, b_ in ((a, (a + 1) % n) for a in range(n))])
    if k.near:
        less(k, *range(3 * n, 4 * n))


def lone(k, p, across, up, mat, uv=None):
    """One face alone, that looks the way `across` x `up` says."""
    a, b = [tuple(q + e for q, e in zip(p, v)) for v in (across, up)]
    k.put([tuple(p), a, tuple(q + e for q, e in zip(a, up)), b], [((0, 1, 2, 3), mat, 1 if uv else 0, uv)])
    # (By itself it is turned away from the middle of the world: turned back.)
    q = k.heaps[k.into][-1]
    if q.f[0][0] != (0, 1, 2, 3):
        q.f[0] = ((0, 1, 2, 3), *q.f[0][1:3], uv)


def warm(k, p, across, up, bright=30.0, which=3):
    """A pane lit from behind, plain, a shade warmer or cooler every few metres."""
    # (A thin slice of a stall's back wall, over its shelves; as large as the generator wants an unwrap to be.)
    y = round(bright * .4 / .55) * .55 + .47
    x = .75 * math.sqrt(sum(q * q for q in across)) * math.sqrt(sum(q * q for q in up))
    lone(k, p, across, up, ENGINE, coded(STALL * 17 + which, [(0, y), (x, y), (x, y + .07), (0, y + .07)]))


def door(k, d, hue, r):
    """A door of a hangar, shut: its leaves, their ribs, the frame, a line of light round it, lamps at its corners."""
    x, y, w, l, z, q, n, way = d
    if k.far:
        return
    with k.at(x, y, 0, q * PI / 2):
        o = soft(0, 0, w, l, w * .12, 1)
        t, big = z - 1.6, w > 60
        inner = shift(o, [-1.0] * len(o))
        for i in range(n):
            a, b = lerp(-l / 2, l / 2, i / n) + .4, lerp(-l / 2, l / 2, (i + 1) / n) - .4
            e = clip(clip(inner, 0, 1, a), 0, -1, -b)
            up = t + (.5 if i % 2 else 0)
            k.loft([(e, z - 2.5), (e, up)], MACHINE, PLATES if i % 2 else MACHINE, TRIM)
            less(k, -2)
            if not k.near:
                continue
            m = (b - a) / 2
            c, u = (a + b) / 2, w / 2 - 1 - w * .12
            # Its ribs, a hatch, the wheels it runs on; a painted edge where it meets the next.
            # (Never on the middle of a leaf, nor a quarter from its edges: the shade is measured there.)
            for j, e_ in enumerate((-.70, -.32, .32, .70) if big else (-.62, .62)):
                g = c + e_ * m
                stand(k, -u, u, g - .55, g + .55, up, up + .55, TRIM, MACHINE if j % 2 else TRIM)
            for s in (-1, 1):
                stand(k, *sorted((s * (u + .5), s * (u + 2.6))), c - m * .5, c + m * .5, up, up + 1.0, HULL if i % 2 else SHELL, STONE)
            for j in range(3 if big else 2):
                g = u * (-.72 + 1.44 * (j + r.uniform(.2, .8)) / (3 if big else 2))
                stand(k, g - 2.2, g + 2.2, c + m * .40, c + m * .62, up, up + .3, r.choice((TRIM, STONE, SHELL)), r.choice((TRIM, STONE, ROOF)))
            if 0 < i:
                for j in range(round(w / 7)):
                    g = lerp(-u, u, (j + .5) / round(w / 7))
                    sheet(k, [(g - 1.6, a + .2), (g + .4, a + .2), (g + 1.6, a + 1.8), (g - .4, a + 1.8)], up + .12, HULL)
        frame(k, shift(o, [3.2] * len(o)), shift(o, [-.12] * len(o)), z - .1, z + .85, TRIM, STONE)
        band(k, shift(o, [k.by(1.15, 1.7, 2)] * len(o)), shift(o, [.1] * len(o)), z + 1.1, None, hue)
        if not k.near:
            return
        # Clamps on the frame, lamps at the corners, the box of whoever works it.
        for i, (a, b) in enumerate(sides(shift(o, [2.7] * len(o)))):
            s = math.dist(a, b)
            if s < 16:
                g = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                stand(k, g[0] - 1.3, g[0] + 1.3, g[1] - 1.3, g[1] + 1.3, z + .85, z + 2.2, TRIM)
                stand(k, g[0] - .8, g[0] + .8, g[1] - .8, g[1] + .8, z + 2.2, z + 3.1, LAMP)
                continue
            m = max(2, round(s / 15))
            for j in range(m):
                g = lerp(a[0], b[0], (j + .5) / m), lerp(a[1], b[1], (j + .5) / m)
                h = (1.5, 2.4) if abs(a[0] - b[0]) < abs(a[1] - b[1]) else (2.4, 1.5)
                stand(k, g[0] - h[0], g[0] + h[0], g[1] - h[1], g[1] + h[1], z + .85, z + 1.7, MACHINE if j % 2 else HULL, TRIM)


def run(k, d, long, hue):
    """The lines of light that lead to a door, dashes of lamps between them."""
    (px, py), (ux, uy), wide = way_of(d)
    z, w = d[4], wide * .36 + 1.6
    f = lambda s, o: (px + ux * o - uy * s, py + uy * o + ux * s)
    a = 7 + d[2] * .06
    if k.far:
        return strip(k, f(0, a), f(0, long - 8), 2.2, z + .4, None, hue)
    for s in (-1, 1):
        strip(k, f(s * w, a), f(s * w, long - wide * .2), k.by(.8, 1.4, 2.4), z + .3, None, hue)
        strip(k, f(s * w, long - wide * .2), f(s * w * .5, long + 1), k.by(.8, 1.4, 2.4), z + .3, None, hue)
    if k.near:
        n = round((long - a) / 11)
        for i in range(n):
            o = lerp(a + 3, long - 4, i / max(n - 1, 1))
            strip(k, f(0, o), f(0, o + 2.6), .7, z + .3, LAMP)
        for i in range(max(2, n // 3)):
            for s in (-1, 1):
                x, y = f(s * (w + 2.2), lerp(a + 6, long - 6, i / max(1, n // 3 - 1)))
                stand(k, x - .35, x + .35, y - .35, y + .35, z, z + 1.1, HULL, LAMP)


# ---- What lies between the floors ----

def legs(o):
    """The lengths of a path, each with its own frame: length, where it begins, its turn."""
    return [(math.dist(a, b), a, math.atan2(b[1] - a[1], b[0] - a[0])) for a, b in zip(o, o[1:])]


def gully(k, path, w, high, r, hue, much=1.0):
    """A trench: mains side by side, huts and plant in a row, lamps along the foot of its walls."""
    for l, a, turn in legs(path):
        if k.far or l < 30:
            continue
        with k.at(*a, 0, turn):
            for i, (v, q) in enumerate(((-.36, 1.25), (-.21, .8), (-.10, .8))[:k.by(3, 2, 0)]):
                y = v * w
                z = LOW + 2.2 + (i == 0) * 1.0
                k.pipe([(2, y, z), (l * (.36 + .1 * i), y, z), (l * (.36 + .1 * i) + 3, y, z + 4.5), (l * (.52 + .1 * i), y, z + 4.5), (l * (.52 + .1 * i) + 3, y, z), (l - 2, y, z)] if k.near else [(2, y, z), (l - 2, y, z)], q, k.by(6, 4, 3), (SHELL, HULL, TRIM)[i])
                less(k, -1, -2)
            for j in range(round(l / 36) if k.near else 0):
                x = 36 * j + 9
                k.box(x - .5, x + .5, -w * .46, -w * .04, LOW + .3, LOW + 1.4, TRIM)
            for s in (-1, 1):
                p, q = ((4, -w / 2), (l - 4, -w / 2)) if s < 0 else ((l - 4, w / 2), (4, w / 2))
                line(k, q, p, LOW + 5, hue, .3)
            n = round(l / 24)
            for j in range(n):
                if r.random() < much * k.by(1, .5, 0):
                    h = r.choice((0, 0, 4, 8, 12)) if w > 20 else r.choice((0, 4, 8))
                    h = min(h, high - LOW - 9)
                    with k.at(l * (j + .5) / n, w * .24):
                        if h:
                            stand(k, -l / n * .44, l / n * .44, -w * .19, w * .22, LOW, LOW + h, r.choice((STONE, PLATES, PIERS)), ROOF)
                        r.choice((plant, vats, vats))(k, l / n * .84, w * .38, LOW + h, random.Random(r.random()), hue)


def cross(k, a, b, w, z, hue, r, roofed=False):
    """A bridge over a trench, its rails alight."""
    l = math.dist(a, b)
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if k.far:
            return sheet(k, rect(-1, l + 1, -w / 2, w / 2), z + .45, PLATES)
        k.box(-2, l + 2, -w / 2, w / 2, z - 1.6, z + .45, TRIM, PLATES)
        for s in (-1, 1):
            k.box(-2, l + 2, *sorted((s * (w / 2 - .25), s * w / 2)), z + .4, z + 1.5, TRIM, HULL)
            strip(k, (-2, s * (w / 2 - .8)), (l + 2, s * (w / 2 - .8)), k.by(.35, .7, 1), z + .75, None, hue)
        if roofed and k.near:
            for i in range(round(l / 6) + 1):
                x = lerp(0, l, i / round(l / 6))
                for s in (-1, 1):
                    k.box(x - .15, x + .15, s * (w / 2 - .2) - .15, s * (w / 2 - .2) + .15, z + .4, z + 4.4, TRIM)
                    less(k, 0, 1)
            for i in range(round(l / 6)):
                k.box(lerp(0, l, i / round(l / 6)) + .1, lerp(0, l, (i + 1) / round(l / 6)) - .1, -w / 2 - .7, w / 2 + .7, z + 4.4 + .1 * (i % 2), z + 4.6 + .1 * (i % 2), r.choice(PAINTS))


def ramp(k, a, b, w, hue):
    """A sloping way from the street down to a floor, its rails alight."""
    k.bar(a, b, w, 1.2, TRIM, PLATES)
    if k.far:
        return
    for s in (-1, 1):
        tube(k, (a[0] + s * w / 2, a[1], a[2] + 1.2), (b[0] + s * w / 2, b[1], b[2] + 1.2), k.by(.14, .4, .6), hue)
        if k.near:
            k.bar((a[0] + s * w / 2, a[1], a[2] + .5), (b[0] + s * w / 2, b[1], b[2] + .5), .2, 1.2, TRIM, HULL)


def marks(k, o, z, other):
    """Paint on a floor laid over another: a line inside its edge, slanted bars across its narrow end."""
    n = len(o)
    band(k, shift(o, [-3.2] * n), shift(o, [-4.4] * n), z + .25, TRIM)
    if k.far:
        return
    c = shift(o, [-6.5] * n)
    x0, x1, y0, y1 = min(x for x, _ in c), max(x for x, _ in c), min(y for _, y in c), max(y for _, y in c)
    for i in range(5):
        # (Bars at 45 degrees near the lower end, each cut by the outline when it can be.)
        d = x0 + y0 + (x1 - x0) * .45 + 13 * i
        e = clip(clip(rect(x0, x1, y0, y1), 1, 1, d), -1, -1, -d - 5.5)
        if len(e) > 2 and all(holds(c, lerp(x, sum(p[0] for p in e) / len(e), .02), lerp(y, sum(p[1] for p in e) / len(e), .02)) for x, y in e):
            # (In lengths: a triangle too long and thin does not know which way it looks.)
            q = [x - y for x, y in e]
            for j in range(3):
                sheet(k, clip(clip(e, 1, -1, lerp(min(q), max(q), j / 3)), -1, 1, -lerp(min(q), max(q), (j + 1) / 3)), z + .25, other)


def shelf(k, o, z, hue, r, top=HULL, wall=PLATES, thick=3.2, on=None):
    """A floor laid over another, a shadow between them, its edge underlined with light."""
    k.loft([(shift(o, [-1.6] * len(o)), z - thick), (o, z - thick + 1.4), (o, z)], [TRIM, wall], top, TRIM)
    if k.far:
        return
    for i, (a, b) in enumerate(sides(o)):
        if on is None or i in on:
            line(k, a, b, z - .9, hue, .14)
            if k.near:
                rail(k, a, b, z)


def rail(k, a, b, z):
    """A rail as high as a hand, set in from the edge."""
    if k.near and math.dist(a, b) > 5:
        with k.wall(a, b):
            k.box(.2, math.dist(a, b) - .2, z - .05, z + 1.1, -.75, -.60, TRIM, HULL)
            less(k, 2, 3, 5)


# ---- The rim ----

def mouth(k, x, w, y0, y1, hue, r, floor):
    """In the frame of a wall: a hangar opens on the void; its door shut, ribbed, a sill that sticks out, a hood."""
    k.box(x - 4, x + w + 4, y0 - 3.4, y0 - .6, -10, 7.5, TRIM, DECK)
    c = 5.0
    o = [(x - 3, y0 - .7), (x + w + 3, y0 - .7), (x + w + 3, y1 - c), (x + w + 3 - c, y1 + 3), (x - 3 + c, y1 + 3), (x - 3, y1 - c)]
    i = [(x, y0 - .4), (x + w, y0 - .4), (x + w, y1 - c - 1), (x + w - c, y1), (x + c, y1), (x, y1 - c - 1)]
    n = len(o)
    v = [(a, b, z) for z in (-7, 1.6) for p in (o, i) for a, b in p]
    f = []
    for a in range(n):
        b = (a + 1) % n
        f += [((a, b, 2 * n + b, 2 * n + a), PLATES, 0, None), ((n + b, n + a, 3 * n + a, 3 * n + b), TRIM, 0, None), ((2 * n + a, 2 * n + b, 3 * n + b, 3 * n + a), HULL, 0, None)]
    k.put(v, f + [((b, a, n + a, n + b), TRIM, 0, None) for a, b in ((a, (a + 1) % n) for a in range(n))])
    k.box(x, x + w, y0 - .5, y1 + .2, -7, -4.4, PLATES, TRIM)
    less(k, 0)
    m = max(2, round(w / k.by(6, 14, 40)))
    if not k.far:
        for j in range(m + 1):
            u = lerp(x + .8, x + w - .8, j / m)
            k.box(u - .5, u + .5, y0 - .4, y1 - (c if j in (0, m) else 0), -4.5, -3.4, TRIM if j % 4 else HULL)
            less(k, 0)
        # The slit of light over it, the lines round it.
        warm(k, (x + 6, y1 - 4.4, -3.3), (w - 12, 0, 0), (0, 3.0, 0), 60)
        for a, b in (((x + .3, y0), (x + .3, y1 - c - 1)), ((x + w - .3, y0), (x + w - .3, y1 - c - 1)), ((x + c, y1 - .3), (x + w - c, y1 - .3))):
            tube(k, (*a, 1.0), (*b, 1.0), k.by(.35, .6, 1), hue)
        tube(k, (x - 4, y0 - 1.8, 7.6), (x + w + 4, y0 - 1.8, 7.6), k.by(.25, .5, 1), hue)
    if k.near:
        for j in range(9):
            u = lerp(x + 3, x + w - 3, j / 8)
            with k.upright():
                strip(k, (u - 1.4, -6.6), (u + 1.4, -2.2), 1.3, y0 - .45, HULL)
        for u in (x - 2, x + w + 2):
            k.box(u - .7, u + .7, y0 + 1, y0 + 2.6, 5.6, 7.2, LAMP)


def pylon(k, x, y, w, z0, z1, r, which=None, head=True):
    """What bears the racks: a square shaft in lengths, a rib on each face, collars, a head of frames, a line of light."""
    n = max(1, round((z1 - z0) / k.by(40, 90, 200)))
    o = square(x, y, w)
    k.loft([(o, lerp(z0, z1, i / n)) for i in range(n + 1)], PLATES, ROOF, TRIM)
    less(k, -1, -2) if head else less(k, -2)
    if k.far:
        return
    for a in range(4):
        with k.at(x, y, 0, a * PI / 2):
            if k.near:
                for i in range(n):
                    k.box(-w * .15, w * .15, -w / 2 - .5, -w / 2 + .1, lerp(z0, z1 - 1.5, i / n), lerp(z0, z1 - 1.5, (i + 1) / n), TRIM)
                    less(k, 0, 1, 4)
            if which is not None and a in (0, 2):
                for i in range(n):
                    tube(k, (0, -w / 2 - .62, lerp(z0 + 10, z1 - 3, i / n)), (0, -w / 2 - .62, lerp(z0 + 10, z1 - 3, (i + 1) / n)), k.by(.15, .3, .5), which)
    if not k.near:
        return
    for i in range(1, n):
        k.prism(square(x, y, w + 1.7), lerp(z0, z1, i / n) - .6, lerp(z0, z1, i / n) + .6, TRIM, TRIM, TRIM)
    if head:
        q = w * .5
        k.prism(square(x, y, w + 1.8), z1 - .2, z1 + .6, HULL, ROOF, TRIM)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            stand(k, x + sx * q - .3, x + sx * q + .3, y + sy * q - .3, y + sy * q + .3, z1 + .5, z1 + 4.6, TRIM)
        k.prism(square(x, y, w + 1.4), z1 + 4.5, z1 + 5.2, TRIM, TRIM, TRIM)
        stand(k, x - w * .28, x + w * .28, y - w * .28, y + w * .28, z1 + .5, z1 + 3.4, LAMP, TRIM)


def porches(k, a, b, z0, z1, r, full=.38):
    """The front of a tray seen from across the street: balconies, rooms closed in, sheets, in long runs."""
    l = math.dist(a, b)
    if not k.near or l < 4:
        return
    n = max(1, round((z1 - z0) / 4))
    with k.wall(a, b):
        for j in range(n):
            y, x = lerp(z0, z1, j / n), .3
            while x < l - 2:
                w = min(r.uniform(5, 15), l - .3 - x)
                if r.random() < full and k.near:
                    shut = r.random() < .4
                    k.box(x, x + w - .3, y + .2, y + (3.5 if shut else 1.3), -SUNK, r.uniform(.8, 2.3), r.choice((BANDS, STONE, SHELL, PLATES, HULL) if shut else PAINTS), r.choice(PAINTS))
                    less(k, 0)
                    if k.near and not shut and r.random() < .2:
                        awning(k, x, x + w - .3, y + 3.5, -SUNK, r.uniform(1.4, 2.6), .6, r.choice((SHELL, HULL, PLATES)))
                x += w


def racks(k, o, z0, top, r, on, hue, light=.8, rich=0.0):
    """Trays one over the other, the highest the least wide, a dark storey between; on: the sides that are seen."""
    z, n = z0, 0
    while z < top - 3:
        z1 = min(z + 4 * r.choice((2, 3, 3, 4)) * k.by(1, 2, 4), top)
        if top - z1 < 7:
            z1 = top
        t = (z - z0) / max(top - z0, 1)
        q = shift(o, [lerp(1.6, -.9, t) + r.uniform(-.7, .7) if i else -.2 for i in on])
        k.loft([(q, z), (q, z1 - 1.3 if z1 < top else z1)], r.choice((STONE, STONE, BANDS, PLATES)), ROOF, TRIM)
        if n == 0:
            less(k, -2)
        lit = r.random() < light
        for i, (a, b) in enumerate(sides(q)):
            if on[i]:
                (front if r.random() < rich else porches)(k, a, b, z + .1, z1 - 1.4, r)
                if lit and not k.far:
                    line(k, a, b, z + .02, hue)
        if z1 < top:
            g = shift(q, [-1.5 if i else -.4 for i in on])
            k.loft([(g, z1 - 1.35), (g, z1 + .05)], TRIM, TRIM, TRIM)
            less(k, -1, -2)
        z, n = z1, n + 1
    return q, top


def hive(k, x0, x1, y0, y1, r, hues, most=7.0, back=-14.5, rough=False):
    """In the frame of a wall: homes and stores hung side by side, no two of a size, each painted by who lives there: lit
    windows, shutters, awnings, coolers, names; an outer stair down one of the gaps."""
    if k.far:
        return
    x, last, n = x0, None, 0
    while x < x1 - 3:
        w = min(r.uniform(8, 16), x1 - x)
        if x1 - x - w < 5:
            w = x1 - x
        base, y, top = r.uniform(.12, .70) * most, y0 + r.choice((0, 4, 8)), y1 - r.choice((0, 0, 4, 8))
        while y < top - 3:
            low = rough or y < y0 + 26 and y1 - y0 > 50  # (Hardly anybody sees so far down.)
            h = min(4.0 * ((3 + n % 3) if low else r.choice((1, 1, 2, 2, 3))) * k.by(1, 3, 1), top - y)
            if top - y - h < 3:
                h = top - y
            o = max(.3, min(most, base + r.uniform(-.2, .25) * most))
            a, b = x + r.uniform(.1, 1.0), x + w - r.uniform(.1, 1.0)
            last = r.choice([m for m in (SHELL, HULL, STONE, PLATES, SHELL, HULL, PLATES, MACHINE) if m != last])
            k.box(a, b, y + .15, y + h - .15, back, o, last, r.choice((ROOF, TRIM, HULL)))
            less(k, 0, *((2,) if low else ()))
            for j in range((1 if low else max(1, round(h / 4))) if k.near else 1):
                v, e, u = y + 4 * j, r.random(), b - a - 1.2
                if e < .30:
                    # A store, open to the gallery, its name, its awning.
                    lone(k, (a + .6, v + .4, o + .06), (u, 0, 0), (0, 2.7, 0), ENGINE, coded(STALL * 17 + r.randrange(17), [(0, 0), (u, 0), (u, 3), (0, 3)]))
                    if k.near:
                        if r.random() < .5:
                            c = r.choice((SHELL, HULL, STONE))
                            lone(k, (a + .2, v + 3.0, o + 1.7), (b - a - .4, 0, 0), (0, .8, -1.7), c)
                            lone(k, (b - .2, v + 2.95, o + 1.7), (a - b + .4, 0, 0), (0, .8, -1.7), c)
                        if r.random() < .45:
                            board(k, (a + .8, v + 3.1, o + .5), (u - .4, 0, 0), (0, .9, 0), r.choice((LETTERS, SHEET)), r.choice((MAG, CYAN, ACID, RED)), (max(3, round(u)), 1), .2)
                            less(k, 1, 2, 3, 4, 5)
                elif e < .52:
                    warm(k, (a + .6, v + .9, o + .06), (u, 0, 0), (0, 2.0, 0), r.choice((14, 26, 40, 60)), r.randrange(7))
                    if k.near:
                        for g in range(1, max(2, round(u / 3.0))):
                            q = a + .6 + u * g / max(2, round(u / 3.0))
                            lone(k, (q - .12, v + .9, o + .12), (.24, 0, 0), (0, 2.0, 0), TRIM)
                elif e < .82:
                    lone(k, (a + .5, v + .3, o + .06), (u + .2, 0, 0), (0, 3.4, 0), r.choice((BANDS, STONE, PIERS)))
                elif k.near:
                    # Shutters down, a cooler beside them.
                    for g in range(3):
                        lone(k, (a + .6, v + .6 + .9 * g, o + .08), (u * .6, 0, 0), (0, .6, .12), TRIM)
                    panel(k, b - 2.2, b - .5, v + .8, v + 2.2, o + .9, MACHINE, TRIM, .05 - o) if not low else None
                if k.near and e > .6 and not low and r.random() < .16:
                    # A balcony.
                    k.box(a + .2, b - .2, v - .1, v + 1.15, o - .1, o + 1.2, r.choice(PAINTS), TRIM)
                    less(k, 0)
            y += h + (0 if r.random() < .7 else 1.2)
        if n % 3 == 1 and k.near and not rough:
            # The stair, flight over flight.
            for j in range(int((y1 - y0 - 8) / 4)):
                t = 1 if j % 2 else -1
                k.bar((x + t * 2.6, y0 + 4 * j + 4, most * .8 + .9), (x - t * 2.6, y0 + 4 * j + 8, most * .8 + .9), 1.4, .55, HULL if j % 3 else STONE, DECK)
                less(k, 0, 1)
        if n % 4 == 2:
            blade(k, x, lerp(y0, y1, r.uniform(.3, .6)), lerp(y0, y1, r.uniform(.75, .98)), most * .4, most * .42, r.choice(hues + (ACID, RED)), .4)
        x, n = x + w, n + 1
    for t in (.36, .72):
        tube(k, (x0, lerp(y0, y1, t), most * .55), (x1, lerp(y0, y1, t), most * .55), k.by(.16, .4, .6), hues[t > .5])


def arcade(k, x0, x1, y, out, r, hues, storey=6):
    """In the frame of a wall: a lit gallery of stores along it, its floor, its rail, sheets over the doors."""
    if k.far:
        return
    k.box(x0, x1, y - .8, y, out - .2, out + 4.4, TRIM, DECK)
    less(k, 0)
    tube(k, (x0, y - .4, out + 4.5), (x1, y - .4, out + 4.5), k.by(.16, .4, .6), hues[1])
    n = max(1, round((x1 - x0) / k.by(10, 20, 20)))
    for i in range(n):
        a, b = lerp(x0, x1, i / n) + .3, lerp(x0, x1, (i + 1) / n) - .3
        lone(k, (a, y + .05, out + .15), (b - a, 0, 0), (0, 3.4, 0), ENGINE, coded(STALL * 17 + r.randrange(17), [(0, 0), (b - a, 0), (b - a, 3.4), (0, 3.4)]))
        lone(k, (a, y + 3.9, out + .15), (b - a, 0, 0), (0, storey - 4.4, 0), r.choice((SHELL, HULL, BANDS, SHELL)))
        if k.near:
            k.box(a - .5, a - .1, y, y + storey, out - .1, out + 1.4, r.choice(PAINTS))
            less(k, 0)
            if r.random() < .7:
                awning(k, a, b, y + 3.8, out + .1, out + r.uniform(1.8, 3.4), .8, r.choice((SHELL, HULL, STONE)))
            if r.random() < .5:
                lone(k, (a + .8, y + 4.0, out + .5), (b - a - 1.6, 0, 0), (0, 1.3, 0), ENGINE, coded((LETTERS if i % 2 else SHEET) * 17 + r.choice((MAG, CYAN, ACID, RED)), [(0, 0), (round(b - a - 1), 0), (round(b - a - 1), 1), (0, 1)]))
    if k.near:
        k.box(x0, x1, y + .95, y + 1.1, out + 4.2, out + 4.32, HULL)
        less(k, 0)


def rim(k, a, b, z, r, hues, seq):
    """One side of a floor, over the void: pylons from the deep, and between them, in turn, what is asked for: "r" racks
    of dwellings, "m" the mouth of a hangar, "p" plant and mains, "." nothing but the wall."""
    l = math.dist(a, b)
    n = len(seq)
    w = l / n
    if k.far:
        return
    with k.wall(a, b):
        for i, c in enumerate(seq):
            x = i * w
            if c == "r":
                hive(k, x + 4.6, x + w - 4.6, 2, z - 9.5, r, hues)
            elif c != "m":
                arcade(k, x + 4.6, x + w - 4.6, z - 21, -5.0, r, hues)
                arcade(k, x + 4.6, x + w - 4.6, 30, -14.0, r, hues, 9)
            if c == "m":
                hive(k, x + 6, x + w - 6, 2, 44, r, hues, 5.0, rough=True)
                mouth(k, x + 8, w - 16, 50, z - 16, hues[0], r, z)
            if c in "pr" and k.near:
                # Mains that go down, louvres.
                for j in range(3):
                    u, t = x + w * r.uniform(.12, .88), r.uniform(.8, 1.5)
                    if c == "p":
                        k.pipe([(u, z - 16, -5.6), (u, z - 17.5, -3 + t), (u, 48, -3 + t), (u, 42, -12 + t), (u, 2, -12 + t), (u, -36, -12 + t), (u, -70, -12 + t), (u, -100, -12 + t)], t, 6, r.choice((SHELL, HULL, TRIM)))
                        less(k, -1, -2)
                if c == "p":
                    for j in range(3):
                        u = x + w * (.2 + .3 * j)
                        panel(k, u - 5, u + 5, 52, 62, -3.4, MACHINE, TRIM, 5.1)
                        panel(k, u - 6, u + 6, 6, 26, -10.5, MACHINE, TRIM, 14.1)
            if c == "p" or c == ".":
                # Great sheets of paint on the wall, each on its frame; the screens of the port.
                n_ = 2 if w > 44 else 1
                for j in range(n_):
                    u, g = x + w * (j + .5) / n_, w / n_ - 9
                    y0, y1, out = 4, 26, -11.5
                    if (i + j) % 3 == 1:
                        screen(k, u - g * .42, u + g * .42, y0 + 2, min(y1 - 2, y0 + 2 + g * .55), out, r.randrange(5), False)
                    else:
                        k.box(u - g * .45, u + g * .45, y0, y1, out - 3.2, out, (HULL, SHELL)[(i + j) % 2], TRIM)
                        less(k, 0)
                        if k.near:
                            for q in (.2, .5, .8):
                                k.box(u - g * .45, u + g * .45, lerp(y0, y1, q) - .3, lerp(y0, y1, q) + .3, out - .1, out + .5, TRIM)
                                less(k, 0)
                            warm(k, (u - g * .4, lerp(y0, y1, .56), out + .1), (g * .8, 0, 0), (0, (y1 - y0) * .16, 0), 40, i % 5)
            if c != "m" and not k.far:
                # A sign hung out, here and there; a screen on the racks.
                if r.random() < .6:
                    blade(k, x + w * r.uniform(.2, .8), 50, z - 14 + r.uniform(-6, 0), -4, r.uniform(3, 4.4), hues[r.random() < .6], .5)
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for y, d in ((42, 3.2), (12, 1.6), (-24, 1.2)):
            # Galleries all along, a line of light under the lip of each.
            k.box(2, l - 2, 13.9 - d, 15, y, y + 1.4, TRIM, DECK)
            line(k, (2, 13.9 - d), (l - 2, 13.9 - d), y + .4, hues[y < 40], .1)
        for i, c in enumerate(seq):
            x = i * w
            if i:
                px = x
                y = 1.0
                pylon(k, px, y, 6.2, DEEP + 1, z + r.choice((6, 9, 12)), r, hues[1] if i % 2 else None, i % 2 == 0)


# ---- The street ----

def hall(k, u0, u1, v0, v1, z, top, r, hues, street, full=.05):
    """A house of the street, in its frame: stalls on the street's side, floors pushed out over them, a roof in use."""
    if k.far:
        stand(k, u0, u1, v0, v1, z, top, STONE, r.choice((ROOF, HULL, PLATES)))
        return
    top, on = max(top, z + 13), [2, 1, 1, 1] if v0 > 0 else [1, 1, 2, 1]
    o, _ = racks(k, rect(u0, u1, v0, v1), z + 5, top, r, on, hues[1], rich=full)
    stand(k, u0 + .5, u1 - .5, v0 + 1.4, v1 - 1.0, z, z + 5.1, PLATES, ROOF)
    if v0 > 0:
        shops(k, (u0 + .5, v0 + 1.4), (u1 - .5, v0 + 1.4), z, r, hues, 3.2)
    else:
        shops(k, (u1 - .5, v1 - 1.0), (u0 + .5, v1 - 1.0), z, r, hues, 3.2)
    kerb_ = shift(o, [.2] * len(o))
    if k.near:
        frame(k, kerb_, shift(o, [-.15] * len(o)), top - .3, top + 1.0, PLATES, TRIM)
    # On the side of the floors: a screen or a long name along the edge of the roof; a blade higher than the roof.
    p, q = ((u0, v0), (u1, v0)) if v0 < 0 else ((u1, v1), (u0, v1))
    l = u1 - u0
    with k.wall(p, q):
        e = r.randrange(3)
        if e == 0:
            screen(k, l * .3, l * .3 + 17, max(z + 4, top - 13), top - 2.5, 3.2, r.randrange(5), True)
        elif e == 1:
            board(k, (l * .16, top + .8, .6), (l * .66, 0, 0), (0, 4.2, 0), (LETTERS, SHEET)[r.randrange(2)], r.choice((MAG, CYAN, ACID, RED)), (round(l * .66 / 3.4), 1), .5, True)
        blade(k, l * r.choice((.08, .9)), top - 12, top + 9, .8, 3.4, r.choice(hues), .5)
    kinds = [coolers, town, slats_, vats, slats_, plant]
    n = max(1, round((u1 - u0) / 20))
    for i in range(n):
        with k.at(lerp(u0, u1, (i + .5) / n), (v0 + v1) / 2):
            r.choice(kinds)(k, (u1 - u0) / n - 1.6, v1 - v0 - 2, top, random.Random(r.random()), hues[1])


def vats(k, w, d, z, r, hue):
    """Tanks shoulder to shoulder, a gangway on them, what feeds them."""
    q = min(d * .42, 5.5)
    n = max(1, round(w / (2 * q + 1)))
    for i in range(n):
        x, h = w * ((i + .5) / n - .5), r.uniform(4, 8)
        k.lathe([(q, z - .1), (q, z + h), (q * .7, z + h + 1), (0, z + h + 1.3)], k.by(8, 6, 4), [(SHELL, PLATES, HULL)[(i + n) % 3], TRIM, TRIM], (x, 0))
        less(k, -1)
        if k.near:
            stand(k, x - q * .5, x + q * .5, -q - .7, -q + .5, z, z + h * .5, MACHINE, TRIM)
    if k.near:
        stand(k, -w / 2, w / 2, d / 2 - .8, d / 2, z, z + 1.2, HULL, TRIM)


def slats_(k, w, d, z, r, hue):
    """A roof of glass, the light of the hall under it."""
    stand(k, -w / 2, w / 2, -d / 2, d / 2, z, z + 1.0, PLATES, TRIM)
    n = max(2, round(w / k.by(2.6, 6, 6)))
    for i in range(n):
        a, b = w * (i / n - .5) + .2, w * ((i + 1) / n - .5) - .2
        if i % 2:
            warm(k, (a, -d / 2 + .4, z + 1.3), (b - a, 0, 0), (0, d - .8, 0), 26, 5)
        else:
            stand(k, a, b, -d / 2 + .4, d / 2 - .4, z + 1, z + 1.5, WATER, WATER)


def vault(k, u0, u1, w, z, rise, r, hue):
    """The glass over the street: panes that mirror the sky, one in three alight; its ribs, a ridge."""
    if k.far:
        v = [(u0, -w / 2, z), (u1, -w / 2, z), (u1, 0, z + rise), (u0, 0, z + rise), (u0, w / 2, z), (u1, w / 2, z)]
        return k.put(v, [((0, 1, 2, 3), BANDS, 0, None), ((3, 2, 5, 4), BANDS, 0, None)])
    n = max(2, round((u1 - u0) / k.by(5, 9, 9)))
    q = w * .28
    for i in range(n):
        a, b = lerp(u0, u1, i / n), lerp(u0, u1, (i + 1) / n)
        for s in (-1, 1):
            for (y0, z0), (y1, z1), lit in (((w / 2, z), (q, z + rise * .72), i % 3 == 0), ((q, z + rise * .72), (0, z + rise), i % 3 == 1)):
                p = ((a, -y0, z0), (b, -y0, z0), (b, -y1, z1), (a, -y1, z1)) if s < 0 else ((b, y0, z0), (a, y0, z0), (a, y1, z1), (b, y1, z1))
                if lit:
                    warm(k, p[0], tuple(g - h for g, h in zip(p[1], p[0])), tuple(g - h for g, h in zip(p[3], p[0])), 34, 3)
                else:
                    k.put(list(p), [((0, 1, 2, 3), WATER, 0, None)])
                    fix(k)
            if k.near:
                k.bar((a, s * w / 2, z + .15), (a, s * q, z + rise * .72 + .2), .4, .4, TRIM)
                less(k, 0, 1)
                k.bar((a, s * q, z + rise * .72 + .2), (a, 0, z + rise + .2), .4, .4, TRIM)
                less(k, 0, 1)
    k.box(u0, u1, -.5, .5, z + rise, z + rise + .7, TRIM)
    for s in (-1, 1):
        k.box(u0, u1, s * w / 2 - .5, s * w / 2 + .5, z - .8, z + .5, TRIM, HULL)
        tube(k, (u0, s * w / 2, z + .9), (u1, s * w / 2, z + .9), k.by(.22, .5, .8), hue)


def fix(k):
    """A lone face, turned to look up."""
    s = k.heaps[k.into][-1]
    c, m, g, uv = s.f[0]
    a, b, d = [s.v[i] for i in c[:3]]
    if (b - a).cross(d - a).z < 0:
        s.f[0] = (tuple(reversed(c)), m, g, uv)


def street(k, r, hues):
    """The covered street, bend after bend: two rows of houses, the glass between them, the signs over it."""
    z = 99
    for l, a, turn in legs(WAY) if not k.far else ():
        with k.at(*a, 0, turn):
            for t in (-1, 1):
                p, q = ((14, -26), (l - 14, -26)) if t < 0 else ((l - 14, 26), (14, 26))
                line(k, p, q, 95.5, hues[1], .5)
                k.box(12, l - 12, *sorted((t * 25.9, t * 27.6)), 96.4, 98.4, TRIM, HULL)
                n = round(l / k.by(12, 40, 40))
                for i in range(n):
                    u = lerp(16, l - 16, (i + .5) / n)
                    k.loft([(rect(u - 1.1, u + 1.1, *sorted((t * 25.9, t * 29.5))), LOW), (rect(u - .8, u + .8, *sorted((t * 25.9, t * 27.4))), 96.5)], (PLATES, TRIM, STONE)[i % 3], TRIM, TRIM)
                    less(k, -1, -2)
    tops = (((4, 60, 117), (62, 118, 125), (120, 186, 117), (188, 246, 129), (248, 304, 121)), ((52, 112, 131), (114, 176, 121), (178, 232, 135), (234, 292, 125)), ((44, 92, 121), (94, 146, 113)))
    for (l, a, turn), row_ in zip(legs(WAY), tops):
        with k.at(*a, 0, turn):
            for i, (u0, u1, top) in enumerate(row_):
                hall(k, u0, u1, 10, 25, z, top, r, hues, 1)
                hall(k, u0 + (i % 2) * 8, u1 - (i + 1) % 2 * 6, -25, -10, z, top - (8 if i % 2 else 4) + (12 if i % 3 == 2 else 0), r, hues, -1)
                vault(k, u0 + 1, u1 - 1, 20, 113, 7.5, r, hues[1])
                if not k.far:
                    # Signs hung over the street, that one reads from both ends; the great names over the roofs.
                    if k.near:
                        for g in (.3, .75):
                            u = lerp(u0, u1, g)
                            board(k, (u, -4.4, 106.5), (0, 8.8, 0), (0, 0, 2.6), (LETTERS, SHEET)[i % 2], (MAG, CYAN, ACID, RED)[(i + int(g * 4)) % 4], (7, 2), .3, True)
                        for _ in range(2):
                            someone(k, r.uniform(u0, u1), r.uniform(-7, 7), z, r.uniform(0, TAU), r, True)


def great_hall(k, x, y, r, hues):
    """Where one arrives: a hall of black glass between ribs, its roof in steps, a crown of light."""
    z, n = 99, 8
    o = lambda w, d, c: soft(0, 0, w, d, c, 1)
    with k.at(x, y, 0, PI / 8):
        k.loft([(o(92, 78, 24), z - 9), (o(92, 78, 24), z + 5)], PLATES, DECK, TRIM)
        k.loft([(o(80, 66, 21), z + 4.9), (o(76, 62, 20), z + 24), (o(80, 66, 21), z + 25.5), (o(80, 66, 21), z + 27.5)], [WATER, TRIM, HULL], ROOF, TRIM)
        k.loft([(o(56, 44, 15), z + 27.4), (o(52, 40, 14), z + 36), (o(55, 43, 15), z + 37), (o(55, 43, 15), z + 38)], [BANDS, TRIM, STONE], ROOF, TRIM)
        if k.far:
            return
        for q, h in ((o(80, 66, 21), z + 26.2), (o(55, 43, 15), z + 37.3)):
            for a, b in sides(q):
                line(k, a, b, h, hues[1], .15)
        for (a, b), (c, d) in zip(sides(o(80.6, 66.6, 21)), sides(o(76.6, 62.6, 20))):
            m = max(1, round(math.dist(a, b) / k.by(6, 14, 14)))
            for i in range(m):
                p, q = [lerp(a[j], b[j], i / m) for j in (0, 1)], [lerp(c[j], d[j], i / m) for j in (0, 1)]
                k.bar((*p, z + 4.8), (*q, z + 24.4), k.by(.8, 1.1, 1), k.by(1.4, 1.4, 1), STONE if i % 2 else TRIM)
                less(k, 0, 1)
                if i % 2 and k.near:
                    e = [lerp(a[j], b[j], (i + .5) / m) for j in (0, 1)]
            # The light of the hall behind the lowest panes.
            with k.wall(a, b):
                g = math.dist(a, b)
                pane(k, (1, z + 5.2, .1), (g - 2, 0, 0), (0, 4.4, 0), STALL, 4, (g - 2, 3.6))
        for i in range(k.by(5, 3, 0)):
            u = lerp(-20, 20, i / k.by(4, 2, 1))
            stand(k, u - 3.4, u + 3.4, -15, 15, z + 38, z + 40.4, PLATES, TRIM)
            warm(k, (u - 2.8, -14, z + 40.6), (5.6, 0, 0), (0, 28, 0), 30, 5)
        for t in (0, PI):
            with k.at(turn=t):
                with k.wall((-17, -33.4), (17, -33.4)):
                    screen(k, 4, 30, z + 11, z + 22, 1.2, 1 if t else 4, False, .6)


def station(k, x, y, turn, r, hues):
    """Where the trains come in: a round roof on ribs, open at both ends, the way they come."""
    with k.at(x, y, 0, turn):
        k.barrel(-34, 34, 40, 99, 105, 15, PLATES, SHELL if k.far else BANDS, TRIM, k.by(10, 6, 3))
        if k.far:
            return
        for i in range(k.by(9, 5, 0)):
            u = lerp(-34, 34, i / k.by(8, 4, 1))
            p = [(u, 20.6 * math.cos(PI * j / k.by(8, 5, 3)), 105 + 15.6 * math.sin(PI * j / k.by(8, 5, 3))) for j in range(k.by(9, 6, 4))]
            k.beam([(u, 20.6, 99)] + p + [(u, -20.6, 99)], 1.4, 1.2, TRIM if i % 2 else HULL)
        for u, t in ((-34.6, -1), (34.6, 1)):
            for j in range(k.by(8, 4, 0)):
                a, b = [PI * (j + e) / k.by(8, 4, 1) for e in (0, 1)]
                tube(k, (u + t * .5, 20 * math.cos(a), 105 + 15 * math.sin(a)), (u + t * .5, 20 * math.cos(b), 105 + 15 * math.sin(b)), k.by(.3, .6, 1), hues[0])


def viaduct(k, a, b, z, w, r, hue):
    """The way of the trains, on its legs, out to the edge."""
    l = math.dist(a, b)
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(0, l, -w / 2, w / 2, z - 3, z, PLATES, DECK)
        if k.far:
            return
        for s in (-1, 1):
            k.box(0, l, *sorted((s * (w / 2 - .6), s * (w / 2 + .5))), z - 1, z + 1.6, STONE, HULL)
            tube(k, (0, s * (w / 2 + .7), z - .2), (l, s * (w / 2 + .7), z - .2), k.by(.25, .5, 1), hue)
            for e in (-1.4, 1.4) if k.near else ():
                k.box(0, l, s * w * .24 + e - .18, s * w * .24 + e + .18, z - .05, z + .28, TRIM)
        n = max(1, round(l / 30))
        for i in range(n):
            u = l * (i + .5) / n
            k.loft([(rect(u - 2, u + 2, -3.4, 3.4), LOW - .1), (rect(u - 1.6, u + 1.6, -2.6, 2.6), z - 7), (rect(u - 2, u + 2, -w / 2, w / 2), z - 2.9)], [PLATES, TRIM], TRIM)
            less(k, -1, -2)
            if k.near:
                for s in (-1, 1):
                    lampost(k, u + 8, s * (w / 2 + .2), z + 1.5, 7, -s)


def lampost(k, x, y, z, h, s=1):
    stand(k, x - .14, x + .14, y - .14, y + .14, z, z + h, TRIM)
    less(k, 0)
    stand(k, x - .3, x + .3, *sorted((y - s * .2, y + s * 2.6)), z + h, z + h + .3, LAMP)


# ---- The tower ----

def blade_at(f):
    """The black blade the cabins hang on, cut across: its face is at y = 5, its edges are planed behind."""
    return [(-20 * f, 5), (20 * f, 5), (20 * f, 12 * f + 5 * (1 - f)), (14 * f, 17 * f + 5 * (1 - f) + .5), (-14 * f, 17 * f + 5 * (1 - f) + .5), (-20 * f, 12 * f + 5 * (1 - f))]


def stem(k, prof, trays, r, hues):
    """A rack of lit cabins hung on a black blade, each storey a little less wide than the one that bears it, one end
    drawn in at a time. prof: the blade, (size, height); trays: left end, right end, how far out, foot, head."""
    k.loft([(blade_at(f), z) for f, z in prof], WATER, TRIM, TRIM)
    if k.far:
        prof = (prof[0], prof[2], prof[-1])
    for s in (-1, 1):
        for (p, a), (q, b) in zip(prof, prof[1:]):
            tube(k, (s * (20 * p + .3), 4.6, a), (s * (20 * q + .3), 4.6, b), k.by(.36, .7, 1.2), hues[0])
    if not k.far:
        # Behind: the shaft of the lifts, its slits alight; collars that hold the blade to the rack.
        at = lambda z: next(lerp(p, q, (z - a) / (b - a)) for (p, a), (q, b) in zip(prof, prof[1:]) if a - .01 <= z <= b + .01)
        z0, z1 = prof[0][1], prof[-2][1]
        n = k.by(9, 4, 1)
        for i in range(n):
            a, b = lerp(z0, z1, i / n), lerp(z0, z1, (i + 1) / n)
            f, g = at(a), at(b)
            o = lambda f: rect(-4.4 * f, 4.4 * f, 5 + 9 * f, 5.5 + 12 * f + .6 + 1.4 * f)
            k.loft([(o(f), a), (o(g), b - .8)], PLATES if i % 2 else TRIM, TRIM, TRIM)
            for s in (-1, 1):
                tube(k, (s * 4.5 * f, 6.2 + 13.4 * f, a), (s * 4.5 * g, 6.2 + 13.4 * g, b - 1), k.by(.16, .4, .6), hues[1])
            y0, y1 = 6.2 + 13.4 * f, 6.2 + 13.4 * g
            for j in range(k.by(5, 1, 0)):
                t = (j + .5) / 5
                h, y = lerp(a, b, t), lerp(y0, y1, t) + .12
                warm(k, (3.0 * f, y, h), (-6.0 * f, 0, 0), (0, (y1 - y0) / (b - a) * 1.5, 1.5), 60, (i + j) % 5)
            if i:
                k.loft([(shift(blade_at(f), [.5] * 6), a - 1.2), (shift(blade_at(f), [.5] * 6), a)], TRIM, TRIM, TRIM)
                if i % 2 == 0:
                    for p, q in sides(shift(blade_at(f), [.55] * 6))[2:5]:
                        line(k, p, q, a - .8, hues[0], .05)
    m = len(trays) - 1
    for i, (a, b, d, lo, hi) in enumerate(trays):
        if k.far:
            if i % 3 == 0:
                k.box(a, b, -d, 6, lo - 2, trays[min(i + 2, m)][4], BANDS if i % 2 else STONE, ROOF)
                less(k, 0)
            continue
        o = rect(a, b, -d, 5.2)
        k.loft([(o, lo), (o, hi)], (STONE, BANDS, PLATES, STONE, BANDS)[i % 5], ROOF, TRIM)
        for j, (p, q) in enumerate(sides(o)):
            if j != 2:
                front(k, p, q, lo + .1, hi - .6, r, .8)
                line(k, p, q, lo - .3, hues[1 if i % 3 else 0], .2)
        q = shift(o, [-1.6, -1.6, 0, -1.6])
        k.loft([(q, lo - 2.1), (q, lo + .1)], TRIM, TRIM, TRIM)
        less(k, -1, -2)
        if k.near:
            # The ledge it leaves under the next: a rail, a tank, coolers.
            rail(k, (a, -d), (b, -d), hi)
            c, e = trays[min(i + 1, m)][:2]
            for u0, u1 in ((a, c), (e, b)):
                if u1 - u0 > 2.5:
                    with k.at((u0 + u1) / 2, -d / 2):
                        (coolers, vats, dishes)[i % 3](k, u1 - u0 - .6, d - 4, hi, r, hues[1])


def crown(k, w, d, z, h, r, hues, mast):
    """The head of a tower of the port: the watch room, lit from inside, its panes leaning out all the way round; a lid
    with cut corners, a line of light on its brow; on its deck the ears, the masts, the red lamp."""
    full = soft(0, 0, w, d, w * .27, 1)
    o = lambda f: about(full, (0, 0), f)
    k.loft([(o(.80), z - 3.2), (o(.90), z - 1), (o(.90), z)], [TRIM, PLATES], TRIM, TRIM)
    top = z + h
    if k.far:
        for (a, b), (c, e) in zip(sides(o(.9)), sides(o(1))):
            lone(k, (*a, z), (b[0] - a[0], b[1] - a[1], 0), (c[0] - a[0], c[1] - a[1], h), LAMP)
        k.loft([(o(1), top), (o(1), top + 2)], HULL, TRIM, TRIM)
        return
    k.loft([(o(.80), z), (o(.90), top + .1)], TRIM, TRIM, TRIM)
    for (a, b), (c, e) in zip(sides(o(.89)), sides(o(.985))):
        at = lambda p, q, t: (lerp(p[0], q[0], t), lerp(p[1], q[1], t), lerp(z, top, t))
        n = max(1, round(math.dist(a, b) / k.by(1.9, 5, 5)))
        for t0, t1, y in ((.02, .20, 12), (.22, .99, 95)):
            p0, p1, p2 = at(a, c, t0), at(b, e, t0), at(a, c, t1)
            lone(k, p0, tuple(g - f for g, f in zip(p1, p0)), tuple(g - f for g, f in zip(p2, p0)), LAMP if y > 50 else BANDS)
        for i in range(n):
            p, q = [lerp(a[j], b[j], i / n) for j in (0, 1)], [lerp(c[j], e[j], i / n) for j in (0, 1)]
            k.bar((*p, z), (*q, top), k.by(.22 if i else .5, .5, 1), k.by(.3 if i else .6, .5, 1), TRIM)
            less(k, 0, 1)
    k.loft([(o(.97), top), (o(1), top + .4), (o(1), top + 1.5), (o(.9), top + 2.1)], [TRIM, HULL, PLATES], DECK, TRIM)
    for a, b in sides(o(1)):
        line(k, a, b, top + .75, hues[0], .06)
    y = top + 2.1
    if k.near:
        for a, b in sides(o(.88)):
            rail(k, a, b, y)
        dome(k, w * .22, -d * .26, y, w * .10)
        dome(k, -w * .30, d * .02, y, w * .06, SHELL)
        for u, v in ((.3, .1), (-.26, .27), (.28, .28)):
            stand(k, w * u - .8, w * u + .8, d * v - 1.1, d * v + 1.1, y, y + 1.7, MACHINE, TRIM)
    stand(k, -w * .2, w * .12, -d * .36, -d * .10, y, y + 2.6, PLATES, TRIM)
    radar(k, -w * .04, -d * .23, y + 2.6, w * .52, .5, w * .20)
    # The masts: the tallest beside the blade, red lamps on it; two whips.
    x, v = w * .02, -d * .02
    k.box(x - .5, x + .5, v - .5, v + .5, y, y + (mast - y) * .55, TRIM)
    k.mast(x, v, y + (mast - y) * .55 - .1, .34, (mast - y) * .45)
    for g in (.25, .5):
        for a, b in sides(square(x, v, 2.0)):
            tube(k, (*a, lerp(y, mast, g)), (*b, lerp(y, mast, g)), k.by(.2, .4, .6), RED)
    k.mast(w * .33, -d * .06, y, .22, (mast - y) * .5)
    k.mast(-w * .33, d * .16, y, .22, (mast - y) * .62)


def tower(k, x, y, turn, r, hues):
    """The one tall thing of the port, where its street bends."""
    z0 = 99
    with k.at(x, y, 0, turn):
        base = soft(0, 0, 66, 58, 14, 1)
        k.loft([(base, z0 - 9), (base, z0 + 9), (shift(base, [-3] * 8), z0 + 11)], [PLATES, TRIM], DECK, TRIM)
        if not k.far:
            for a, b in sides(base):
                line(k, a, b, z0 + 8, hues[0], .15)
                shops(k, a, b, z0, r, hues, 3.4)
        stem(k, ((1.16, z0), (.90, 165), (.56, 222), (.37, 246), (.27, 268), (.10, 291)),
             ((-27, 28, 25, 111, 123), (-26, 24, 23.5, 125, 137), (-20, 24, 21.5, 139, 147), (-19.5, 20, 20, 149, 161), (-19, 15, 18, 163, 171), (-14, 15, 16, 173, 185), (-13.5, 11, 14, 187, 195),
              (-9.5, 11, 12.5, 197, 209), (-9, 9, 11.5, 211, 219), (-8.5, 8.5, 10.5, 221, 229), (-8, 8, 9.5, 231, 241)), r, hues)
        with k.at(0, .6):
            crown(k, 16, 19.5, 245, 6.5, r, hues, 298)
        if k.far:
            return
        with k.wall((-24, -25.2), (24, -25.2)):
            blade(k, 9, 128, 160, .2, 5, hues[1], .6)
            blade(k, 36, 112, 136, 1.6, 4.4, hues[0], .6)
        with k.wall((24, -14), (24, 0)):
            blade(k, 8, 126, 158, .2, 4.6, RED, .6)
        # Two pylons that hold the rack, shorter than the blade.
        pylon(k, -31, -12, 5.2, z0, 158, r, hues[1])
        pylon(k, 31, -8, 5.2, z0, 142, r, hues[0])


def tour_port(k, p, s):
    """The control tower by itself, the sister of the one on the port: a foot of the same floors with cut corners, a door
    in the lowest, the rack of cabins on its black blade, the watch room at its head."""
    r = random.Random(s * 223 + 56)
    hues = (CYAN, MAG)
    a = poly((-43, -43, 10), (43, -43, 16), (43, 43, 8), (-43, 43, 18))
    b = poly((-36, -17, 6), (26, -17), (40, -3), (40, 39, 6), (-30, 39, 12), (-36, 30))
    hatch = (-16, -30, 15, 34, 47, 1, 2, 0)
    with k.heap("body"):
        k.loft([(shift(a, [-2.5] * len(a)), -91), (shift(a, [-2.5] * len(a)), 0), (shift(a, [-2.5] * len(a)), 37), (a, 41), (a, 47)] if not k.far else [(a, -91), (a, 0), (a, 47)], [UNDER, PIERS, TRIM, PLATES] if not k.far else [UNDER, PIERS], DECK, TRIM)
        k.loft([(b, 40), (b, 55.5)] if k.far else [(b, 40), (b, 51), (shift(b, [1.2] * len(b)), 52.4), (shift(b, [1.2] * len(b)), 55.5)], [STONE, TRIM, PLATES], DECK, TRIM)
    if not k.far:
        with k.heap("cut"):
            door_cut(k, hatch)
    k.inlay(47, DECK, [(((12, -40), (28, -40), (40, -28), (40, -21), (30, -21), (12, -32)), HULL)] + (round_door(k, hatch) if not k.far else []))
    k.inlay(55.5, DECK, [(((-34, -15), (-10, -15), (-22, -3), (-34, -3)), HULL), (((29, -8), (38, 1), (38, 34), (29, 34)), SHELL)])
    with laid(k):
        door(k, hatch, hues[0], r)
        with k.at(-1, 5):
            f = soft(0, 0, 60, 52, 9, 1)
            k.loft([(f, 55), (f, 63), (shift(f, [-2] * 8), 64.5)], [PLATES, TRIM], DECK, TRIM)
            if not k.far:
                for u, v in sides(f):
                    line(k, u, v, 62, hues[0], .15)
                    shops(k, u, v, 55.6, r, hues, 3.4)
            stem(k, ((1.22, 63), (.92, 122), (.60, 172), (.42, 198), (.30, 218), (.12, 241)),
                 ((-25, 26, 23, 67, 79), (-24, 22, 21.5, 81, 89), (-19, 22, 20, 91, 103), (-18.5, 18.5, 18.5, 105, 113), (-18, 14.5, 17, 115, 127), (-14, 14.5, 15.5, 129, 137), (-13.5, 11.5, 14, 139, 151),
                  (-10.5, 11.5, 13, 153, 161), (-10, 10, 12, 163, 175), (-9.5, 9.5, 11, 177, 185), (-9, 9, 10.5, 187, 194)), r, hues)
            with k.at(0, .4):
                crown(k, 18, 21, 198, 7.5, r, hues, 258)
            if not k.far:
                with k.wall((-24, -23.4), (24, -23.4)):
                    blade(k, 8, 82, 112, .2, 4.4, hues[1], .6)
                    blade(k, 35, 68, 90, 1.4, 4, hues[0], .6)
                with k.wall((22, -14), (22, 0)):
                    blade(k, 7, 80, 110, .3, 4.2, RED, .6)
                pylon(k, -26.6, -10, 4.4, 64, 118, r, hues[1])
                pylon(k, 26.6, -6, 4.4, 64, 104, r, hues[0])
        if k.far:
            return
        # The two floors: their edges alight, rails, the stairs up to the gate, technique on what is left of them.
        for o, z in ((a, 47), (shift(b, [1.2] * len(b)), 55.5)):
            for u, v in sides(o):
                line(k, u, v, z - 1.4, hues[1], .12)
                rail(k, u, v, z)
        if k.near:
            flight(k, (16, -29), (16, -17.4), 8, 47, 55.6, 16)
            for t in (-1, 1):
                k.box(16 + t * 4.4 - .3, 16 + t * 4.4 + .3, -29, -18, 47, 56.4, PLATES, LAMP)
            with k.at(35, 14, 0, PI / 2):
                coolers(k, 34, 8, 55.5, r, hues[1])
            with k.at(-33.5, 12, 0, PI / 2):
                vats(k, 26, 5, 55.5, r, hues[1])
            for x, y, h in ((-40, -38, 9), (34, -34, 9), (-6, -20, 7)):
                lampost(k, x, y, 47, h)
            for _ in range(9):
                someone(k, r.uniform(8, 38), r.uniform(-40, -31), 47, r.uniform(0, TAU), r, True)
        fins(k, 39, -14, 47, PI / 2, r, hues[1], 2, 26)
        # What ties it to the port: a gangway, mains.
        cross(k, (40, 20), (42.9, 20), 7, 47, hues[0], r)
        for i in range(k.by(3, 2, 0)):
            q = 1.1 - .2 * i
            k.pipe([(-16 + 3.2 * i, 39.6, 52), (-16 + 3.2 * i, 43.4, 49), (-16 + 3.2 * i, 43.4, 37), (-16 + 3.2 * i, 41.8, 33), (-16 + 3.2 * i, 41.8, 4), (-16 + 3.2 * i, 41.8, -26), (-16 + 3.2 * i, 41.8, -57), (-16 + 3.2 * i, 41.8, -88)], q, k.by(6, 4, 3), (SHELL, HULL, TRIM)[i])
            less(k, -1, -2)
        e = shift(a, [-2.5] * len(a))
        for i, (u, v) in enumerate(sides(e)):
            l = math.dist(u, v)
            if l > 30:
                with k.wall(u, v):
                    hive(k, 1, l - 1, -6, 36.5, r, hues, 2.4, -.1)
                with k.wall(u, v):
                    blade(k, l * r.uniform(.2, .8), 14, 35, .5, 3, hues[(i // 2 + 1) % 2], .4)


# ---- What stands on the floors ----

def fins(k, x, y, z, turn, r, hue, n=3, h=44):
    """Thin masts in a row, black, a line of light down one edge: one steers by them."""
    with k.at(x, y, 0, turn):
        if not k.far:
            stand(k, -4 * n, 4 * n, -5, 5, z, z + 1.4, PLATES, TRIM)
        for i in range(n):
            u, g = (i - (n - 1) / 2) * 7.4, h * (1, .82, .66, .5)[i]
            if k.far:
                k.loft([(rect(u - 1.2, u + 1.2, -3.4, 3.4), z), (rect(u - .8, u + .8, .6, 3.4), z + g)], PLATES, TRIM, TRIM)
                less(k, 0, 2, -1, -2)
                continue
            k.loft([(rect(u - .9, u + .9, -3.4, 3.4), z), (rect(u - .7, u + .7, -2.2, 3.4), z + g * .8), (rect(u - .4, u + .4, .6, 3.4), z + g)], PLATES, TRIM, TRIM)
            less(k, -2)
            if not k.far:
                tube(k, (u, 3.6, z + 3), (u, 3.6, z + g - .5), k.by(.22, .5, .8), hue)
                if k.near:
                    stand(k, u - .5, u + .5, 1.8, 3, z + g, z + g + 1.2, LAMP)


def blast(k, a, b, z, r):
    """Leaning walls that take the breath of what lifts off."""
    l = math.dist(a, b)
    n = max(1, round(l / k.by(9, 20, 40)))
    if k.far:
        return
    with k.wall(a, b):
        for i in range(n):
            u, w = lerp(0, l, i / n) + .3, l / n - .6
            v = [(u, z - .05, 0), (u + w, z - .05, 0), (u + w, z + 6.4, -3), (u, z + 6.4, -3), (u, z - .05, -4.2), (u + w, z - .05, -4.2)]
            k.put(v, [((0, 1, 2, 3), HULL if i % 3 == 0 else PLATES, 0, None), ((3, 2, 5, 4), TRIM, 0, None), ((0, 3, 4), TRIM, 0, None), ((1, 5, 2), TRIM, 0, None)])
            if k.near:
                for y in (2.2, 4.6):
                    k.box(u, u + w, z + y, z + y + .35, -.75 - y * .47, .35 - y * .47, TRIM)
                    less(k, 0)


def vents(k, x, y, z, nx, ny, step, r):
    """Shafts that breathe for the halls below, in rows."""
    w, d = nx * step, ny * step
    if k.far:
        return sheet(k, rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2), z + .5, TRIM)
    stand(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + .9, PLATES, TRIM)
    for i in range(nx if k.near else 0):
        for j in range(ny):
            u, v = x + (i - (nx - 1) / 2) * step, y + (j - (ny - 1) / 2) * step
            k.loft([(ring(u, v, step * .40, 6), z + .8), (ring(u, v, step * .36, 6), z + 2.6)], MACHINE, TRIM)
            less(k, -2)
            sheet(k, ring(u, v, step * .27, 6), z + 2.75, HULL if (i + j) % 3 == 0 else UNDER)



def about_door(d, x, y, gap):
    w, l = (d[2], d[3]) if d[5] % 2 == 0 else (d[3], d[2])
    return abs(x - d[0]) < w / 2 + gap and abs(y - d[1]) < l / 2 + gap


def canopy(k, x, y, w, d, z, h, r, hue):
    """A roof on posts for those who wait: sheets, light under its edge."""
    if k.far:
        return
    k.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z + h, z + h + .5, TRIM, r.choice((SHELL, HULL, PLATES)))
    for a, b in sides(rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2)):
        line(k, a, b, z + h + .1, hue, .05)
    n = max(2, round(w / 9))
    for i in range(n if k.near else 0):
        u = lerp(x - w / 2 + 1, x + w / 2 - 1, i / (n - 1))
        k.bar((u, y, z), (u, y, z + h), .5, .5, TRIM)
        less(k, 0, 1)
        stand(k, u - 1.6, u + 1.6, y - .3, y + .3, z + h - .3, z + h - .06, LAMP)


def plots(k, a, b, deep, z, r, kinds, hue, wide=14.0, much=.85):
    """A band of technique along a line, `deep` metres to its left, some lots left empty."""
    if k.far:
        return
    l = math.dist(a, b)
    n = max(1, round(l / wide * .8))
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            if r.random() < much:
                with k.at(l * (i + .5) / n, deep / 2):
                    r.choice(kinds)(k, l / n - 2, deep - 1.4, z, random.Random(r.random()), hue)


def spatioport(k, p, s):
    r = random.Random(s * 211 + 64)
    hues = (CYAN, MAG)
    F = floors()
    with k.heap("body"):
        # (Drawn in where the floors are: under each side as deep a shadow.)
        o = poly((-456, -456, 76), (-290, -456), (-290, -444), (-148, -444), (-148, -456), (160, -456), (160, -444), (252, -444), (252, -456), (456, -456, 104), (456, -112), (436, -112), (436, -28), (456, -28),
                 (456, 456, 84), (318, 456), (318, 444), (188, 444), (188, 456), (-138, 456), (-138, 444), (-252, 444), (-252, 456), (-456, 456, 114), (-456, 250), (-432, 250), (-432, 138), (-456, 138)) if not k.far else poly((-456, -456, 76), (456, -456, 104), (456, 456, 84), (-456, 456, 114))
        k.loft([(o, DEEP), (o, 0), (o, LOW)], [UNDER, BANDS], MACHINE, TRIM)
        for o, z, top in F:
            q = shift(o, [-5.0] * len(o))
            k.loft([(q, 46), (q, z - 13), (o, z - 8), (o, z - 3), (o, z)] if not k.far else [(o, 50), (o, z)], [PLATES, TRIM, PLATES, HULL] if not k.far else STONE, top, TRIM)
        w = swath(26, -26)[::-1]
        k.loft([(w, 50), (w, 99)], [PLATES], DECK, TRIM)
    if not k.far:
        with k.heap("cut"):
            for d in DOORS:
                door_cut(k, d)
    for z in (80, 88, 96):
        shapes = []
        for h, m, o in FIELDS:
            if h == z:
                n = len(o)
                shapes += [(o, m)] + ([(shift(list(o), [-2.4] * n), TRIM), (shift(list(o), [-3.4] * n), m)] if not k.far and o[0] != (250, -318) else [])
        for d, long in zip(DOORS, LONG):
            if d[4] == z and long:
                shapes += lanes(k, d, long)
        for d in DOORS:
            if d[4] == z:
                shapes += round_door(k, d)
        k.inlay(z, DECK, shapes)
    with laid(k):
        for d, long in zip(DOORS, LONG):
            door(k, d, hues[0], random.Random(r.random()))
            if long:
                run(k, d, long, hues[0])
        for pts, z, top in SHELVES:
            shelf(k, poly(*pts), z, hues[1], r, top)
            marks(k, poly(*pts), z, {HULL: SHELL, SHELL: HULL}.get(top, HULL))
        rims(k, r, hues)
        between(k, r, hues)
        street(k, r, hues)
        great_hall(k, -90, -62, r, hues)
        station(k, -90, -424, PI / 2, r, hues)
        station(k, 318, 180, 0, r, hues)
        viaduct(k, (-90, -458), (-90, -479), 102, 15, r, hues[1])
        viaduct(k, (352, 180), (479, 180), 102, 15, r, hues[1])
        tower(k, 150, 180, PI / 8, r, hues)
        upon(k, r, hues)


def rims(k, r, hues):
    """What each side of each floor shows to the void."""
    said = ({12: "rmrpr", 4: "rmr", 1: "rp", 0: "m"}, {18: "rmpr", 16: "m", 14: "rr", 13: "rpr", 12: "pr", 10: "m", 8: "rmr"}, {9: "r", 7: "prr", 5: "p", 4: "rpr", 3: "rpr"},
            {4: "rmr", 6: "p", 8: "rmr"}, {1: "rmpr", 3: "m", 5: "rr", 6: "rpr"})
    for (o, z, _), seqs in zip(floors(), said):
        for i, (a, b) in enumerate(sides(o)):
            if k.far:
                continue
            out = max(abs(a[0] + b[0]), abs(a[1] + b[1])) > 880 or abs(a[0] + b[0]) + abs(a[1] + b[1]) > 1600
            if math.dist(a, b) > 10:
                line(k, a, b, z - 1.3, hues[1] if out else hues[0], .15)
                rail(k, a, b, z)
            if i in seqs:
                rim(k, a, b, z, random.Random(r.random()), hues, seqs[i])
            elif out and math.dist(a, b) > 15:
                with k.wall(a, b):
                    hive(k, 2, math.dist(a, b) - 2, 2, z - 9.5, random.Random(r.random()), hues, 2.5, rough=True)


def between(k, r, hues):
    """The trenches and what crosses them."""
    # Where they open on the void: stores and homes on the wall under their floor.
    for a, b in (((-456, -60), (-456, -86)), ((88, 456), (62, 456)), ((456, 141), (456, 219)), ((456, -355), (456, -330)), ((-129, -456), (-51, -456))):
        with k.wall(a, b):
            hive(k, 1, math.dist(a, b) - 1, 2, 56, random.Random(r.random()), hues, 6.0, -.3)
    gully(k, along_way(33.5), 14, 88, r, hues[1], .4)
    gully(k, along_way(-33.5)[::-1], 14, 88, r, hues[1], .4)
    gully(k, ((-452, -73), (-337, -73)), 28, 88, r, hues[0], .6)
    gully(k, ((-323, -87), (-134, -87)), 28, 88, r, hues[0], .6)
    gully(k, ((74, 452), (74, 196)), 30, 80, r, hues[0], .6)
    gully(k, ((-46, -236), (146, -236), (252, -342), (454, -342)), 27, 88, r, hues[0], .6)
    # The basin at the end of the street, wider than the others: plant for the whole port.
    gully(k, ((352, 156), (454, 156)), 30, 80, r, hues[1], 1)
    gully(k, ((454, 204), (352, 204)), 30, 80, r, hues[1], 1)
    for j, ((l, a, turn), us) in enumerate(zip(legs(WAY), ((60, 124, 192, 250), (70, 118, 176, 232), (52, 92)))):
        with k.at(*a, 0, turn):
            for i, u in enumerate(us):
                for t in (-1, 1):
                    if j < 2:
                        cross(k, (u, t * 26), (u, t * 41.5), 7 if i % 2 else 5, 98.6, hues[1], r, True)
                    else:
                        ramp(k, (u, t * 25.5, 98.8), (u, 68, 80.2) if t > 0 else (u, -62, 88.2), 7, hues[1])
    for a, b, z in (((-240, -103), (-240, -71), 95.8), ((-400, -89), (-400, -57), 95.8), ((20, -251), (20, -221), 95.8), ((57, 330), (91, 330), 88), ((196, -308), (218, -286), 95.8), ((57, 224), (91, 224), 88)):
        cross(k, a, b, 8, z, hues[0], r)


def upon(k, r, hues):
    """What stands on the floors: technique in bands along the trenches and the street, great calm between."""
    busy = (coolers, vats, plant, town, dishes, coolers, slats_)
    folk = (town, yard, market, town, vats)
    # On the shelves: their inner side is dense, their outer half is left bare.
    plots(k, (-126, -430), (-126, -170), 20, 103, r, busy, hues[1])
    plots(k, (-128, -36), (42, 134), 18, 95, r, busy + folk, hues[1])
    plots(k, (162, 134), (-38, -66), 19, 95, r, folk, hues[1])
    plots(k, (-40, -80), (-40, -206), 18, 95, r, folk, hues[1])
    plots(k, (340, 236), (340, 420), 16, 88, r, busy, hues[0])
    plots(k, (378, -340), (378, -446), 16, 103, r, busy, hues[0])
    # Vents of the halls below.
    for q in ((-184, -390, 103, 3, 7, 7), (-188, -160, 103, 4, 4, 8), (-60, 98, 95, 4, 3, 8), (318, 240, 88, 3, 5, 7), (428, -330, 103, 4, 7, 8), (-222, -20, 88, 6, 3, 9), (-456, 84, 88, 2, 6, 8), (270, -130, 88, 3, 5, 8), (12, -302, 96, 6, 3, 9)):
        vents(k, *q, r)
    for a, b, z in (((-425, -222), (-250, -222), 96), ((-292, 78), (-292, 222), 88), ((442, -118), (298, -118), 88), ((272, 268), (272, 340), 80), ((38, 330), (-82, 330), 88), ((178, -352), (178, -430), 96)):
        blast(k, a, b, z, r)
    for i, (x, y, z, t, n, h) in enumerate(((-240, -236, 96, .0, 3, 52), (-150, 238, 88, PI / 2, 4, 58), (44, 440, 88, 0, 2, 40), (286, 206, 80, PI / 2, 3, 48), (264, -64, 88, PI / 2, 4, 60), (232, -446, 96, 0, 3, 44), (-456, 250, 88, PI / 2, 2, 38), (150, -232, 88, PI / 4, 2, 40), (440, 456, 80, 0, 1, 1))[:8]):
        fins(k, x, y, z, t, r, hues[i % 2], n, h)
    # Bays painted on the great fields, for what is brought up from below.
    if k.near:
        for x, y, z, n, turn in ((52, -180, 88, 8, 0), (52, -132, 88, 8, 0), (-430, -20, 88, 11, 0), (-270, -20, 88, 5, 0), (-24, -318, 96, 9, 0), (118, 238, 80, 9, 0), (274, 106, 88, 11, 0)):
            with k.at(x, y, 0, turn):
                for i in range(n + 1):
                    strip(k, (11 * i, 0), (11 * i, 14), .7, z + .25, TRIM)
                strip(k, (0, 0), (11 * n, 0), .7, z + .27, TRIM)
    for x, y, w, d in ((-6, -190, 46, 12), (-6, -160, 46, 12), (-6, -130, 46, 12)):
        canopy(k, x, y, w, d, 95, 6, r, hues[1])
    # Lamps on their posts, people.
    if k.near:
        for x, y, z in ((-438, -330, 96), (-386, -330, 96), (-318, -330, 96), (-250, -330, 96), (-440, 240, 88), (-292, 240, 88), (-140, 240, 88), (-150, 60, 88), (-440, 60, 88), (-292, 60, 88), (130, 262, 80), (204, 262, 80), (276, 350, 80), (340, 290, 80), (276, -50, 88), (276, 100, 88), (456, 100, 88), (280, -140, 88), (280, -214, 88), (280, -290, 88), (40, -334, 96), (180, -334, 96), (250, -376, 96)):
            stand(k, x - .3, x + .3, y - .3, y + .3, z, z + 15, TRIM)
            less(k, 0)
            for t in (-1, 1):
                stand(k, *sorted((x + t * .4, x + t * 3.4)), y - .5, y + .5, z + 14.6, z + 15.1, TRIM)
                stand(k, *sorted((x + t * .8, x + t * 3.1)), y - .35, y + .35, z + 14.4, z + 14.62, LAMP)
        for _ in range(34):
            x, y = r.uniform(-460, 460), r.uniform(-460, 460)
            z = next((z for o, z, _ in floors() if holds(o, x, y)), None)
            if z and not any(about_door(d, x, y, 8) for d in DOORS) and not any(holds(poly(*o), x, y) for o, _, _ in SHELVES):
                someone(k, x, y, z, r.uniform(0, TAU), r)


def holds(o, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd
