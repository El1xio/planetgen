"""Style "utopie": the starport, the garden deck. Pale hulls of building a quarter of a mile long, their rims thick and
planed like pebbles, slid over one another; between them two ravines planted from end to end, a stream in each, bridges
over it; doors flush in the white floors with a thin line of ochre round them, others in the rims; along the middle the
terminal, a run of low shells that overlap, glass between them, on its roof a garden for everybody; one tower of three
petals. x, y in [-480, 480]; what lands comes to 88. Everything runs along y, or turns by 45 degrees."""
import math
import random
from kit import BANDS, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, SHELL, STONE, TAU, TRIM, UNDER, WATER, grown, lerp, rect, ring
from mathutils import Matrix
from recettes_neon import SUNK, board, laid, less
from recettes_utopie import (AMBER, BLINK, COLD, CORE, INSIDE, LEAVES, WARM, carpet, claw, cut, inside, joined, leaf, lit, lodge, only, life, spike, steps_up, taken, trail, tree, tube)
from recettes_utopie_quartiers import dish, lights, road, sheet

# The great plates: outline of the rim, height of the floor, how deep the rim goes.
WEST = ([(-438, -472), (-236, -472), (-236, -262), (-296, -202), (-296, 70), (-226, 140), (-226, 360), (-468, 360), (-468, 196), (-432, 160), (-432, -40), (-468, -76), (-468, -442)], 88.0, 30)
MIDDLE = ([(-200, -472), (128, -472), (128, -345), (72, -289), (72, 30), (142, 100), (142, 440), (110, 472), (-190, 472), (-190, 125), (-260, 55), (-260, -187), (-200, -247)], 92.0, 34)
EAST = ([(200, -470), (430, -470), (468, -432), (468, -60), (434, -26), (434, 150), (468, 184), (468, 430), (426, 472), (184, 472), (184, 83), (114, 13), (114, -272), (170, -328), (170, -440)], 86.0, 28)
NORTH = ([(-476, 262), (-330, 262), (-276, 316), (-96, 316), (-60, 352), (-60, 440), (-96, 476), (-440, 476), (-476, 440)], 108.0, 21, 12)
SOUTH = ([(268, -476), (440, -476), (476, -440), (476, -150), (436, -110), (290, -110), (232, -168), (232, -440)], 106.0, 21, 12)
SIDE = ([(345, 212), (440, 212), (476, 248), (476, 403), (441, 438), (345, 438), (318, 411), (318, 239)], 99.0, 14, 9)
HALL = ([(-60, -328), (44, -328), (80, -292), (80, 24), (112, 56), (112, 236), (76, 272), (-40, 272), (-92, 220), (-92, -296)], 107.0, 17, 6)
ROOT = [(-420, -456), (420, -456), (456, -420), (456, 420), (420, 456), (-420, 456), (-456, 420), (-456, -420)]
FLOOR = 64.0  # of the ravines

# The ravines, along their middle, and half their breadth.
LEFT = ([(-218, -470), (-218, -254.5), (-278, -194.5), (-278, 62.5), (-208, 132.5), (-208, 470)], 18.0)
RIGHT = ([(149, -470), (149, -336.7), (93, -280.7), (93, 21.3), (163, 91.3), (163, 470)], 21.0)

# The doors in the floors: middle, size along x and y, of which plate, leaves.
DOORS = [(-400, -372, 75, 100, WEST, 4), (-297, -372, 75, 100, WEST, 4), (-374, -136, 45, 60, WEST, 2), (-374, -54, 45, 60, WEST, 2), (-374, 28, 45, 60, WEST, 2),
         (-174, -70, 120, 160, MIDDLE, 6), (-138, 206, 75, 100, MIDDLE, 4), (42, 378, 120, 160, MIDDLE, 6),
         (184, -34, 75, 100, EAST, 4), (286, -34, 75, 100, EAST, 4), (252, 186, 45, 60, EAST, 2), (252, 268, 45, 60, EAST, 2), (252, 350, 45, 60, EAST, 2),
         (-392, 384, 100, 75, NORTH, 4), (-256, 398, 100, 75, NORTH, 4),
         (376, -360, 120, 160, SOUTH, 6), (276, -398, 45, 60, SOUTH, 2), (276, -316, 45, 60, SOUTH, 2)]


# ---- Words ----

def oct_(cx, cy, w, d, c):
    return cut(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, c, c, c, c)


def hull(k, plate, top, s=1.0):
    """A plate of the port: storeys far back, a soffit, a rim planed all round, a strip of rooms let into it."""
    o, z, deep, *tuck = plate  # (tuck: how far it stands out over what bears it)
    deep /= s  # (s: the scale of its rim, for a small one)
    if k.far:
        p, m = [(-9, -deep), (0, -min(15, deep - 2)), (0, -6), (-6.5, 0)], [STONE, SHELL, SHELL]
        if tuck:
            p = [(-tuck[0], -deep), (-tuck[0], -9.5), (0, -8), (-6.5, 0)]
        if s < 1:
            p, m = [(-1, -deep), (0, -6), (-6.5, 0)], [STONE, SHELL]
    elif tuck:
        # A slab that hovers: under it a deep shadow, rooms far back in it.
        q = tuck[0]
        p, m = [(-q, -deep), (-q, -10.4), (-1.6, -9.0), (0, -7.2), (0, -4.8), (-2.8, -1.8), (-7.5, 0)], [BANDS, TRIM, STONE, SHELL, SHELL, SHELL]
        if not k.near:
            p, m = [(-q, -deep), (-q, -10.4), (0, -8.0), (0, -4.8), (-7.5, 0)], [BANDS, TRIM, SHELL, SHELL]
    elif k.near:
        p, m = [(-12, -deep), (-12, -22), (-2.5, -20), (0, -17), (0, -13.7), (-1.3, -13.1), (-1.3, -9.7), (0, -9.1), (0, -6.4), (-2.8, -2.2), (-7.5, 0)], [BANDS, TRIM, STONE, SHELL, SHELL, BANDS, SHELL, SHELL, SHELL, SHELL]
    else:
        p, m = [(-12, -deep), (-12, -22), (0, -17), (0, -6.4), (-7.5, 0)], [BANDS, TRIM, SHELL, SHELL]
    with k.heap("body"):
        k.loft([(grown(o, d * s) if d else o, z + h * s) for d, h in p], m, top, TRIM, (0,))


class Way:
    """A broken line one goes along: where one is after so many metres, so far to the right of it."""

    def __init__(self, pts):
        self.p, self.s = pts, [0.0]
        for a, b in zip(pts, pts[1:]):
            self.s.append(self.s[-1] + math.dist(a, b))
        self.long = self.s[-1]

    def at(self, s, off=0.0):
        j = next((i for i in range(1, len(self.s)) if self.s[i] >= s), len(self.s) - 1)
        a, b = self.p[j - 1], self.p[j]
        l = self.s[j] - self.s[j - 1]
        t, u = (s - self.s[j - 1]) / l, ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        return a[0] + (b[0] - a[0]) * t + u[1] * off, a[1] + (b[1] - a[1]) * t - u[0] * off

    def side(self, off):
        """The whole line, moved to its right: its corners stay corners."""
        out, n = [], len(self.p)
        for i in range(n):
            q = [((b[0] - a[0]), (b[1] - a[1])) for a, b in ((self.p[max(i - 1, 0)], self.p[max(i, 1)]), (self.p[min(i, n - 2)], self.p[min(i + 1, n - 1)]))]
            q = [(y / math.hypot(x, y), -x / math.hypot(x, y)) for x, y in q]
            m = (q[0][0] + q[1][0], q[0][1] + q[1][1])
            f = 2 * off / (m[0] ** 2 + m[1] ** 2)
            out.append((self.p[i][0] + m[0] * f, self.p[i][1] + m[1] * f))
        return out


def strip(k, a, b, za, zb, mat, code=None):
    """Between two lines of as many points: a slope, a path, a wall."""
    n = len(a)
    sheet(k, [(*p, za) for p in a] + [(*p, zb) for p in b], [((n + i, n + i + 1, i + 1, i), mat) for i in range(n - 1)])
    if code is not None:
        lit(k, code)


def glow(k, o, d0, z0, d1, z1, code, some=None):
    """A thin ribbon of light let into a floor or a shoulder, all along an outline, or some corners of it: between
    two distances from it."""
    if k.far:
        return
    if d0 > d1:
        d0, z0, d1, z1 = d1, z1, d0, z0
    a, b = ([q[i] for i in some or (*range(len(o)), 0)] for q in (grown(o, d0), grown(o, d1)))
    strip(k, a, b, z0, z1, TRIM, code)


def guide(k, way, off, z, code, long=4.0, gap=8.0, w=.9):
    """Lights one after the other, on both sides of a line on a floor."""
    q = Way(way)
    for i in range(int((q.long + gap) / (long + gap))):
        s = (long + gap) * i
        for e in (-off, off) if off else (0,):
            v = [(*q.at(s, e - w / 2), z), (*q.at(s, e + w / 2), z), (*q.at(min(s + long, q.long), e + w / 2), z), (*q.at(min(s + long, q.long), e - w / 2), z)]
            sheet(k, v, [((0, 1, 2, 3), TRIM)])
            lit(k, code)


def door(k, x, y, w, d, plate, n):
    """A door in the floor: a sill all round it, planed; two metres down its leaves, ribbed; paint and lights about it."""
    z, c = plate[1], min(w, d) * .13
    o = oct_(x, y, w, d, c)
    if k.far:
        return [(oct_(x, y, w + 9, d + 9, c + 2), HULL), (rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2), TRIM), (rect(x - w * .46, x + w * .46, y - d * .46, y + d * .46), PLATES)]
    with k.heap("cut"):
        k.prism(o, z - 2.4, z + 1, TRIM, TRIM, TRIM)
    with laid(k):
        g = grown(o, 4.6)
        m = len(o)
        v = [(*p, z - .1) for p in g] + [(*p, z + .75) for p in grown(o, 3.6)] + [(*p, z + .75) for p in grown(o, .5)] + [(*p, z - .6) for p in o]
        sheet(k, v, [((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i), (SHELL, SHELL, STONE)[j]) for j in range(3) for i in range(m)])
        # The leaves: along the longer way they part in the middle.
        long, cross = max(w, d), min(w, d)
        with k.at(x, y, 0, 0 if d >= w else PI / 2):
            gap = .7
            for i in range(n):
                a, b = -long / 2 + long * i / n + gap / 2, -long / 2 + long * (i + 1) / n - gap / 2
                e = 1.0
                q = cut(-cross / 2 + e, cross / 2 - e, a + (e if i == 0 else 0), b - (e if i == n - 1 else 0), *((c, c, 0, 0) if i == 0 else (0, 0, c, c) if i == n - 1 else (0, 0, 0, 0)))
                k.loft([(q, z - 2.5), (q, z - 1.1)], TRIM, TRIM, TRIM)
                less(k, -2)
                m_ = {2: 2, 4: 3, 6: 4}[n]
                for j in range(m_):
                    # Pale panels on it, planed, a rib between them.
                    u, v_ = lerp(-cross / 2 + 2.6, cross / 2 - 2.6, j / m_) + .7, lerp(-cross / 2 + 2.6, cross / 2 - 2.6, (j + 1) / m_) - .7
                    e0, e1 = (c - 1 if i == 0 and j == 0 else 0, c - 1 if i == 0 and j == m_ - 1 else 0)
                    e2, e3 = (c - 1 if i == n - 1 and j == m_ - 1 else 0, c - 1 if i == n - 1 and j == 0 else 0)
                    g_ = cut(u, v_, a + 2.2, b - 2.2, e0, e1, e2, e3)
                    k.loft([(g_, z - 1.2), (g_, z - .75), (grown(g_, -.6), z - .5)] if k.near else [(g_, z - 1.2), (g_, z - .5)], PLATES, PLATES, TRIM)
                    less(k, -2)
        # Light all round, let into the sill, and under it.
        glow(k, o, 1.4, z + .95, k.by(2.6, 2.9, 0), z + .95, COLD)
        for i in range(m):
            if math.dist(o[i], o[(i + 1) % m]) > 20:
                tube(k, (*o[i], z - 1.6), (*o[(i + 1) % m], z - 1.6), k.by(.25, .4, .6), WARM)
    return [(oct_(x, y, w + 16, d + 16, c + 3), HULL), (oct_(x, y, w + 13.6, d + 13.6, c + 2.6), PLATES)]


SECT = [(0, 0), (.035, .34), (.14, .70), (.36, .97), (.62, 1.0), (.84, .74), (.96, .36), (1, 0)]


def hood(k, x0, x1, y0, y1, z, h0, h1, lean, glow, thick=1.8, lip=SHELL):
    """A shell of the terminal: a mouth of glass to the south, drawn down and in towards the north, where the next begins."""
    n, m = len(SECT) - 1, k.by(6, 2, 1)

    def f(u, v, e=0.0):
        a, b = SECT[round(u * n)]
        w = lerp(1, .60, v ** 1.3)
        x = lerp(x0, x1, .5 + (a - .5) * w * (1 - e))
        return x, lerp(y0, y1, v) - lean * b * (1 - v) ** 2, z + b * (1 - e) * lerp(h0, h1, v ** .8)
    leaf(k, f, n, m, thick)
    s = k.heaps[k.into][-1]
    if not k.far:
        # Its flank to the garden is of glass, but for a brim at both ends.
        for j in range(1 if k.near else 0, m - (1 if k.near else 0)):
            for i, mat in ((4, BANDS), (1, PIERS)):
                q = 2 * (j * n + i)
                c, _, g, uv = s.f[q]
                s.f[q] = (c, mat, g, uv)
    if k.far:
        less(k, *range(len(k.heaps[k.into][-1].f) - 2 * (n + m), len(k.heaps[k.into][-1].f)))
    # Its glass, some metres in from the lip.
    v = [(f(i / n, 0, .03)[0], y0 + 5 - lean * .55 * SECT[i][1], f(i / n, 0, .03)[2] - .4) for i in range(n + 1)]
    sheet(k, v, [(tuple(range(n + 1)), BANDS)])
    s = k.heaps[k.into][-1]
    if (s.v[1] - s.v[0]).cross(s.v[3] - s.v[0]).y > 0:
        s.f = [(tuple(reversed(c)), a, b, d) for c, a, b, d in s.f]
    lit(k, INSIDE + glow)
    if not k.far:
        p = [f(i / n, 0) for i in range(n + 1)]
        for a, b in zip(p, p[1:]):
            k.bar((a[0], a[1] - .3, a[2] - thick * .5), (b[0], b[1] - .3, b[2] - thick * .5), 1.0, thick + .8, lip)
            less(k, 0, 1)
        for a, b in zip(p[1:-1], p[2:-1]):
            tube(k, (a[0], a[1] + 1.4, a[2] - thick - .5), (b[0], b[1] + 1.4, b[2] - thick - .5), k.by(.4, .6, .6), AMBER)
        for e in (0, 1):
            q = [f(e, j / m) for j in range(m + 1)]
            s_ = 1 if e else -1
            strip(k, *([(x_ + s_ * d_, y_) for x_, y_, _ in q] for d_ in ((.4, 1.7) if e else (1.7, .4))), z + .35, z + .35, TRIM, AMBER)
        for i in range(1, n) if k.near else ():
            # Posts of the glass.
            q = f(i / n, 0, .03)
            k.bar((q[0], y0 + 4.6, z), (q[0], v[i][1] - .4, v[i][2]), .5, .9, STONE)
            less(k, 0, 1)


def sprout(k, x, y, z, s, rnd, kind=None):
    """What grows here by the thousand, for few triangles: a bush, a round crown on its trunk, a column."""
    kind = kind if kind is not None else rnd.choice((0, 0, 0, 1, 1, 1, 2))
    a, n = rnd.uniform(0, TAU), k.by(6, 5, 3)
    if kind == 0 and k.near:
        n = 5
    j = [rnd.uniform(.80, 1.18) for _ in range(n)]
    o = lambda f, e=0.0: [(x + e + s * f * j[i] * math.cos(a + TAU * i / n), y + s * f * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    if not k.near:
        z1 = z + s * (1.7, 2.3, 4.4)[kind]
        q = (.95, 1.0, .42)[kind]
        k.loft([(o(q), z + s * (.2, .8, .4)[kind]), ([(x, y)], z1)] if kind != 1 else [([(x, y)], z + s * .4), (o(q), z + s * 1.1), ([(x, y)], z1)], TRIM, flags=(1,))
        if kind != 1:
            less(k, -1)
        return lit(k, LEAVES)
    if kind == 0:
        k.loft([(o(.92), z - .2), (o(.86, s * .1), z + s * .8), ([(x + s * .15, y)], z + s * 1.5)], TRIM, flags=(1,))
        less(k, -1)
        return lit(k, LEAVES)
    if kind == 2:
        k.loft([(o(.30), z - .1), (o(.40), z + s * 1.2), (o(.27), z + s * 3.0), ([(x, y)], z + s * 4.4)], TRIM, flags=(1,))
        less(k, -1)
        return lit(k, LEAVES)
    since, h = len(k.heaps[k.into]), s * rnd.uniform(.7, 1.3)
    k.loft([(ring(x, y, s * .11, 3, a), z - .1), (ring(x + s * .1, y, s * .07, 3, a), z + h + s * .3)], STONE)
    less(k, -1, -2)
    k.loft([(o(.55, s * .1), z + h), (o(1.0, s * .1), z + h + s * .40), (o(.66, s * .2), z + h + s * .98), ([(x + s * .2, y)], z + h + s * 1.28)], TRIM, flags=(1,))
    lit(k, LEAVES)
    joined(k, since)


def person(k, x, y, z, turn, r):
    """Someone, for the scale, for few triangles."""
    k.loft([(ring(x, y, .20, 4, turn), z - .05), (ring(x, y, .27, 4, turn), z + 1.35), ([(x, y)], z + 1.78)], r.choice((TRIM, HULL, SHELL, MACHINE)))
    less(k, -1)


def oaks(k, places, z, rnd, r=(3.0, 4.4)):
    """Trees one stands under."""
    k.close = True
    for x, y in places:
        tree(k, x, y, z, rnd.uniform(*r), rnd, rnd.choice((0, 0, 1)))
    k.close = False


def garden(k, way, half, z, rnd, r=(1.9, 3.7), every=9.0):
    """The bottom of a ravine: a stream between low walls, banks of turf up to the foot of the hulls, a path, trees."""
    w = Way(way)
    e, b = 4.0, half + 11
    strip(k, w.side(-e), w.side(e), z + .5, z + .5, WATER)
    for s in (-1, 1):
        q = [w.side(s * a) for a in (e, e + 1.2, e + 5.2, b)]
        if s < 0:
            for j, (z0, z1, m, code) in enumerate(((1.0, 1.0, STONE, None), (1.0, 1.0, PLATES, None), (1.2, 7.5, TRIM, LEAVES))):
                strip(k, q[j + 1], q[j], z + z1, z + z0, m, code)
            strip(k, q[0], q[0], z + .3, z + 1.0, STONE)
        else:
            for j, (z0, z1, m, code) in enumerate(((1.0, 1.0, STONE, None), (1.0, 1.6, TRIM, LEAVES), (1.6, 7.5, TRIM, LEAVES))):
                strip(k, q[j], q[j + 1], z + z0, z + z1, m, code)
            strip(k, q[0], q[0], z + 1.0, z + .3, STONE)
    if not k.far:
        for s in (-1, 1):
            p, q = w.side(s * (e + .15)), w.side(s * (e + .15 + k.by(.75, 1.1, 0)))
            strip(k, *((p, q) if s > 0 else (q, p)), z + 1.25, z + 1.25, TRIM, AMBER)
    n = int(w.long / every * 1.25)
    for i in range(k.by(n, n // 2, 0)):
        s = w.long * (i + rnd.uniform(.1, .9)) / k.by(n, n // 2, 1)
        for t in (-1, 1):
            if rnd.random() < .82:
                off = rnd.uniform(e + 7, half + 3)
                x, y = w.at(s + rnd.uniform(-3, 3) if 5 < s < w.long - 5 else s, t * off)
                q = rnd.uniform(*r)
                if k.near and rnd.random() < .10:
                    tree(k, x, y, z + 1.2 + 6 * max(0, off - e - 5) / (b - e - 5), q, rnd, rnd.choice((0, 1)))
                else:
                    sprout(k, x, y, z + 1.2 + 6 * max(0, off - e - 5) / (b - e - 5), q, rnd)
    if k.near:
        for i in range(int(w.long / 17)):
            # Lamps along the path.
            x, y = w.at(17 * i + 8, -(e + 4.8))
            k.box(x - .12, x + .12, y - .12, y + .12, z + .9, z + 4.4, TRIM)
            less(k, 0, 1)
            k.box(x - .3, x + .3, y - .3, y + .3, z + 4.4, z + 4.8, LAMP)


def thread(k, o, z, w, code, open_=False, least=9.0):
    """A line of light along an outline."""
    for a, b in zip(o, o[1:] + ([] if open_ else o[:1])):
        if math.dist(a, b) > least:
            tube(k, (*a, z), (*b, z), w, code)


def gate(k, x0, x1, y0, y1, out, n, sill=7.0, back=.1, stripe=True, up=0.0):
    """In the frame of a wall: the mouth of a hangar in a rim, shut: a heavy frame planed like the rim, leaves of ribs
    behind it, a sill that stands out, light under the lintel. back: how far the wall is behind."""
    t, c = 2.6, 3.0
    if k.far:
        k.box(x0, x1, y0, y1, -back, out * .5, TRIM)
        return less(k, 0)
    rings = [(grown(cut(x0, x1, y0, y1, 0, 0, c, c), t), -back), (grown(cut(x0, x1, y0, y1, 0, 0, c, c), t), out - 1.4), (grown(cut(x0, x1, y0, y1, 0, 0, c, c), t - 1.3), out), (cut(x0, x1, y0, y1, 0, 0, c, c), out - .3), (cut(x0, x1, y0, y1, 0, 0, c, c), .1)]
    m = 6
    v = [(x, y, z) for o, z in rings for x, y in o]
    sheet(k, v, [((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i), (SHELL, SHELL, STONE, TRIM)[j]) for j in range(4) for i in range(m)])
    k.box(x0, x1, y0, y1, 0, .3, TRIM)
    less(k, 0, 2, 3, 4, 5)
    if up:
        # (Its leaves drawn up by so much: the lit hall behind them.)
        yu = lerp(y0, y1, up)
        board(k, (x0, y0, .75), (x1 - x0, 0, 0), (0, yu - y0, 0), 4, int(x0) % 4, (x1 - x0, 8), .1)
        less(k, *range(1, 6))
        y0_, y0 = y0, yu
    if k.near:
        w = (x1 - x0) / n
        for i in range(n):
            a, b = x0 + w * i + .3, x0 + w * (i + 1) - .3
            k.box(a, b, y0, y1 - (c if i in (0, n - 1) else 0) * .4, .2, .9, PLATES)
            less(k, 0)
            for j in range(2):
                y = lerp(y0, y1, (j + .8) / 2.6)
                k.box(a + .7, b - .7, y - .35, y + .35, .8, 1.35, STONE)
                less(k, 0)
    # The sill, its edge of paint, its lamps.
    y0 = y0_ if up else y0
    tube(k, (x0 + 2, y0 - .7, sill + .1), (x1 - 2, y0 - .7, sill + .1), k.by(.2, .35, .5), COLD)
    v = [(x0 - t, y0 - 2.4, -back), (x1 + t, y0 - 2.4, -back), (x1 - 1, y0 - 1.0, sill), (x0 + 1, y0 - 1.0, sill), (x0 - t, y0 + .15, -back), (x1 + t, y0 + .15, -back), (x1 - 1, y0 + .15, sill), (x0 + 1, y0 + .15, sill)]
    k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 6, 7), HULL if stripe else SHELL, 0, None), ((7, 6, 5, 4), STONE, 0, None), ((1, 5, 6, 2), SHELL, 0, None), ((0, 3, 7, 4), SHELL, 0, None)])
    tube(k, (x0 + 1, y1 - .5, out - .4), (x1 - 1, y1 - .5, out - .4), k.by(.22, .35, .5), WARM)
    if k.near:
        for x in (x0 - t * .5, x1 + t * .5):
            k.box(x - .3, x + .3, y0 + 1, y0 + 4, out - .1, out + .2, LAMP)
            less(k, 0)


def viaduct(k, way, w, r, every=46.0, foot=None, rails=False, legs=()):
    """A way in the air: a slim hull, cheeks, a line of light under it; it stands on blades."""
    road(k, way, w, 2.6, SHELL, TRIM)
    q = Way([(x, y) for x, y, _ in way])
    z = lambda s: next(lerp(way[i - 1][2], way[i][2], (s - q.s[i - 1]) / (q.s[i] - q.s[i - 1])) for i in range(1, len(way)) if s <= q.s[i] + 1e-6)
    if k.far:
        return
    for (ax, ay, az), (bx, by, bz) in zip(way, way[1:]):
        l = math.hypot(bx - ax, by - ay)
        nx, ny = (ay - by) / l, (bx - ax) / l
        for e in (-1, 1):
            o = e * (w / 2 - .15)
            k.bar((ax + nx * o, ay + ny * o, az + .5), (bx + nx * o, by + ny * o, bz + .5), .3, 1.4, PLATES)
            less(k, 0, 1)
            tube(k, (ax + nx * o * 1.03, ay + ny * o * 1.03, az - .5), (bx + nx * o * 1.03, by + ny * o * 1.03, bz - .5), k.by(.16, .3, .4), WARM if e > 0 else COLD)
        if rails and k.near:
            for o in (-w * .30, -w * .14, w * .14, w * .30):
                k.bar((ax + nx * o, ay + ny * o, az + .15), (bx + nx * o, by + ny * o, bz + .15), .3, .4, TRIM)
                less(k, 0, 1)
    for s in legs:
        x, y = q.at(s)
        a, b = q.at(max(0, s - 1)), q.at(min(q.long, s + 1))
        with k.at(x, y, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
            h = z(s) - 2.4
            g = foot(x, y)
            k.loft([(rect(-2.4, 2.4, -w * .22, w * .22), g - .2), (rect(-1.3, 1.3, -w * .18, w * .18), lerp(g, h, .6)), (rect(-2.0, 2.0, -w * .40, w * .40), h)], SHELL, TRIM, TRIM)
            less(k, -1, -2)


def plot(k, o, z, rnd, trees=0, bushes=0, r=(2.4, 4.0), h=.9, kind=None, dome=.6, fine=.0):
    """A garden in a floor: a kerb, turf a little domed, trees."""
    if not k.near:
        carpet(k, o, z, LEAVES, thick=h)
    else:
        k.loft([(o, z - SUNK), (o, z + h)], STONE, STONE, TRIM)
        less(k, -2)
        g = grown(o, -.7)
        k.loft([(g, z + h - SUNK), (grown(g, -2.0), z + h + dome)], TRIM, TRIM, TRIM)
        lit(k, LEAVES)
        less(k, -2)
    if k.far:
        return
    x0, x1, y0, y1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
    taken(k, x0, x1, y0, y1, z)
    got, want = [], k.by(trees, round(trees * .4), 0)
    for _ in range(want * 14):
        if len(got) >= want:
            break
        s = rnd.uniform(*r)
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if inside(o, x, y, s * .45) and all(math.hypot(x - a, y - b) > (s + c) * .66 for a, b, c in got):
            got.append((x, y, s))
            if k.near and rnd.random() < fine:
                tree(k, x, y, z + h + dome * .6, s, rnd, rnd.choice((0, 0, 1)))
            else:
                sprout(k, x, y, z + h + dome * .6, s, rnd, kind)
    for _ in range(bushes // 3 if k.near else 0):
        s = rnd.uniform(1.1, 2.0)
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if inside(o, x, y, s + .8):
            sprout(k, x, y, z + h, s, rnd, 0)


def water(k, o, z, w=1.0, h=.6):
    taken(k, min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o), z)
    if k.far:
        k.loft([(o, z - .1), (o, z + h)], STONE, WATER)
        return only(k, -1)
    g, n = grown(o, -w), len(o)
    sheet(k, [(*p, z - .1) for p in o] + [(*p, z + h) for p in o] + [(*p, z + h) for p in g] + [(*p, z + .2) for p in g], [((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i), STONE) for j in range(3) for i in range(n)])
    sheet(k, [(*p, z + .35) for p in g], [(tuple(range(n)), WATER)])


def spot(k, x, y, z, w, d, mat=LAMP):
    """A flat lamp, or a mark, on a floor."""
    sheet(k, [(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)], [((0, 1, 2, 3), mat)])


def rail(k, a, b, z, h=1.1, mat=PLATES):
    k.bar((*a, z + h / 2 - .05), (*b, z + h / 2 - .05), .25, h, mat)
    less(k, 0, 1)


def kiosk(k, x, y, z, w, d, turn=0.0):
    """Where one comes up from the hangars: a house of glass, two storeys, on its plinth, a garden for a roof."""
    with k.at(x, y, z, turn):
        taken(k, -w / 2, w / 2, -d / 2, d / 2, 0)
        o = rect(-w / 2, w / 2, -d / 2, d / 2)
        k.loft([(grown(o, 1.6), -.1), (grown(o, 1.6), .45)], STONE, STONE, TRIM)
        less(k, -2)
        k.loft([(grown(o, -1.4), .4), (grown(o, -1.4), 8.3)], BANDS, TRIM, TRIM)
        less(k, -1, -2)
        k.loft([(o, 8.2), (o, 9.5)], SHELL, STONE, TRIM)
        carpet(k, grown(o, -1.0), 9.5, LEAVES, thick=.5)
        if k.near:
            for x_, y_ in ((-w * .28, -d * .30), (w * .25, d * .05), (-w * .10, d * .32)):
                sprout(k, x_, y_, 9.9, 1.5, k.rnd, 0)
            for x_ in (-w / 2 + .5, w / 2 - .5):
                for y_ in (-d / 2 + .5, d / 2 - .5):
                    k.box(x_ - .3, x_ + .3, y_ - .3, y_ + .3, .4, 8.3, SHELL)
                    less(k, 0, 1)


def screen(k, a, b, z, h=5.0):
    """What turns the breath of the engines up: slabs that lean, one beside the other, on their struts."""
    l = math.dist(a, b)
    n = max(1, round(l / 9))
    with k.wall(a, b):
        for i in range(n):
            x0, x1 = l * i / n + .25, l * (i + 1) / n - .25
            k.put([(x0, z - .1, .8), (x1, z - .1, .8), (x1, z + h, -1.6), (x0, z + h, -1.6), (x0, z - .1, .2), (x1, z - .1, .2), (x1, z + h, -2.2), (x0, z + h, -2.2)], [((0, 1, 2, 3), SHELL, 0, None), ((5, 4, 7, 6), TRIM, 0, None), ((3, 2, 6, 7), HULL, 0, None), ((1, 5, 6, 2), SHELL, 0, None), ((4, 0, 3, 7), SHELL, 0, None)])
            if k.near:
                x = (x0 + x1) / 2
                k.bar((x, z, -4.4), (x, z + h * .8, -1.8), .4, .5, TRIM)
                less(k, 0, 1)


# ---- The port ----

LEDGES = [([(-476, -40), (-452, -64), (-400, -64), (-400, 184), (-452, 184), (-476, 160)], 73.0, 14),
          ([(400, -50), (452, -50), (476, -26), (476, 150), (452, 174), (400, 174)], 71.0, 14),
          ([(-268, -462), (-252, -478), (-184, -478), (-168, -462), (-168, -430), (-268, -430)], 65.2, 12),
          ([(98, -462), (114, -478), (184, -478), (200, -462), (200, -430), (98, -430)], 65.2, 12),
          ([(106, 430), (222, 430), (222, 462), (206, 478), (122, 478), (106, 462)], 65.2, 12)]
# Basins of plant, sunk in the floors: outline, plate, how deep.
YARDS = [(cut(-420, -350, 88, 138, 8, 8, 8, 8), WEST, 7.0), (cut(350, 424, -92, 26, 10, 10, 10, 10), EAST, 6.0), (cut(-186, -168, 334, 462, 5, 5, 5, 5), NORTH, 8.0)]


def band(way, w):
    """The outline of a broken line of some breadth."""
    q = Way(way)
    return q.side(w / 2) + q.side(-w / 2)[::-1]


def arrows(x, y, dx, dy, w, n, step, thick, mat=HULL):
    """Chevrons one after the other, pointing along (dx, dy), which is one of the four ways."""
    out = []
    for i in range(n):
        cx, cy = x + dx * step * i, y + dy * step * i
        px, py = -dy, dx
        a = lambda s, f: (cx + px * s + dx * f, cy + py * s + dy * f)
        out.append(([a(-w / 2, -w / 2), a(0, 0), a(w / 2, -w / 2), a(w / 2, -w / 2 - thick), a(0, -thick), a(-w / 2, -w / 2 - thick)], mat))
    return out


def threshold(x, y, w, d, n=7, mat=HULL):
    """Bars aslant before a door."""
    t = w / n
    return [([(x - w / 2 + t * i, y - d / 2), (x - w / 2 + t * (i + .5), y - d / 2), (x - w / 2 + t * (i + .5) + d * .6, y + d / 2), (x - w / 2 + t * i + d * .6, y + d / 2)], mat) for i in range(n - 1)]


def lane(way, w, line=0):
    """A way one rolls along: another floor between two dark lines, on one side a line of ochre."""
    q = Way(way)
    out = [(band(way, w), STONE), (band(q.side(w / 2), 1.1), TRIM), (band(q.side(-w / 2), 1.1), TRIM)]
    return out + ([(band(q.side(line * (w / 2 + 3)), 1.9), HULL)] if line else [])


def dashes(a, b, w=2.2, long=11.0, gap=9.0, mat=HULL):
    """The line that leads to a door."""
    l = math.dist(a, b)
    u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    n = int((l + gap) / (long + gap))
    at = lambda s: (a[0] + u[0] * s, a[1] + u[1] * s)
    return [(band([at(i * (long + gap)), at(i * (long + gap) + long)], w), mat) for i in range(n)]


def funnel(x, y, w, dx, dy, l):
    """What leads to a door from afar: two fine lines that open towards it, a third in the middle, bars before it."""
    a = lambda s, f: (x - dy * s + dx * f, y + dx * s + dy * f)
    return [(band([a(e * w * .16, l), a(e * w * .5, 10), a(e * w * .5, 0)], 1.5), HULL) for e in (-1, 1)] + [(band([a(0, l), a(0, 14)], 1.1), HULL)]


def painted(k):
    """What is drawn on the floors, plate by plate: joints, the ways one rolls along, lines that lead to the doors,
    fields of ochre."""
    j = lambda pts, w=1.0: (band(pts, w), TRIM)
    near = not k.far
    west = lane([(-466, -262), (-372, -262), (-322, -212), (-322, 82), (-262, 142), (-262, 256)], 25, -1)
    west += funnel(-429, 254, 48, 0, -1, 74) + funnel(-367, 254, 48, 0, -1, 74)
    mid = lane([(-250, 40), (-216, 74), (-88, 74)], 22, -1)
    mid += funnel(-184, 308, 40, 0, -1, 34) + funnel(-132, 308, 40, 0, -1, 34) + [(cut(-248, -100, -330, -168, 26, 4, 4, 26), SHELL)]
    mid += [(cut(-192, 120, -464, -338, 18, 18, 18, 0), STONE)]
    east = lane([(338, -108), (338, 38), (301, 75), (301, 464)], 24, -1) + lane([(118, 48), (327, 48)], 16)
    east += [(cut(192, 312, 104, 462, 12, 12, 12, 12), SHELL)] + [(band([(205, 112), (205, 452)], 2.4), HULL), (band([(210, 118), (210, 446)], 1.0), HULL)]
    south = [(cut(242, 466, -258, -212, 10, 10, 10, 10), SHELL)] + funnel(376, -260, 104, 0, 1, 52)
    north = [(cut(-468, -332, 270, 328, 4, 26, 4, 4), SHELL)] + funnel(-392, 328, 84, 0, -1, 52) + funnel(-256, 344, 84, 0, -1, 22)
    # Great calm fields, of another white.
    west = [(cut(-462, -302, -186, 84, 10, 10, 10, 10), SHELL)] + west
    if near:
        grid = lambda xs, ys, x0, x1, y0, y1: [j([(x0, y), (x1, y)], .8) for y in ys] + [j([(x, y0), (x, y1)], .8) for x in xs]
        west += arrows(-322, -150, 0, 1, 13, 6, 34, 3.0) + arrows(-262, 172, 0, 1, 13, 4, 22, 3.0) + dashes((-400, -262), (-400, -300)) + dashes((-297, -300), (-297, -230))
        mid += arrows(-196, 74, 1, 0, 12, 4, 25, 3.0) + dashes((-174, -330), (-174, -172)) + dashes((-138, 96), (-138, 142)) + dashes((-174, 34), (-174, 60))
        mid += [([(-238, -186), (-110, -186), (-118, -194), (-230, -194)], TRIM), ([(-226, -198), (-122, -198), (-128, -204), (-220, -204)], TRIM)]
        east += arrows(301, 110, 0, 1, 13, 10, 34, 3.0) + dashes((184, -164), (184, -98)) + dashes((286, -100), (286, -92))
        south += dashes((376, -230), (376, -128), mat=TRIM)
        west = grid((-444, -348.5, -290), (-420, -310, -190, -95, 13, 80, 128, 170, 215), -466, -230, -466, 355) + west
        mid = grid((-250, -212, -90, -52, 129, 0, 84), (-280, -230, -172, -20, 34, 128, 180, 270, 334, 402), -256, 138, -334, 466) + mid
        east = grid((152, 236, 268, 384), (-290, -230, -170, -104, -34, 100, 142, 227, 309, 400, 440), 118, 464, -334, 466) + east
        south = grid((310, 350, 404), (-420, -357, -300, -272, -190), 238, 470, -470, -118) + south
        north = grid((-324, -196, -128, -400), (316, 336, 395, 440), -470, -66, 268, 470) + north
    if k.far:
        west, mid, east, south, north = [], [], [], [], []  # (The doors alone.)
    # A dark drain at the foot of what stands on a floor: the plates part from one another, seen from the air.
    foot = lambda o: [(grown(o, 5.4), TRIM), (grown(o, 3.0), PLATES)]
    west, mid, east = foot(NORTH[0]) + west, foot(NORTH[0]) + foot(HALL[0]) + mid, foot(SOUTH[0]) + foot(SIDE[0]) + east
    return {id(WEST): west, id(MIDDLE): mid, id(EAST): east, id(NORTH): north, id(SOUTH): south, id(SIDE): []}


def spatioport(k, p, s):
    """The garden deck."""
    r = random.Random(s * 13 + 640)
    # The root of it all, down into the deep.
    q = [(-14, -105), (-14, -62), (-14, -40), (0, -34), (0, -26), (-10, -26), (-10, 6), (4, 12), (4, 22), (-6, 22), (-6, 50), (2, 55), (2, FLOOR)]
    m = [UNDER, PIERS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE, PIERS, STONE, STONE]
    if not k.near:
        q, m = ([(-12, -105), (-12, -40), (0, -34), (-10, -26), (-10, 6), (4, 14), (-6, 22), (-6, 50), (2, FLOOR)], [UNDER, STONE, STONE, BANDS, STONE, STONE, PIERS, STONE]) if not k.far else ([(-8, -105), (-8, -40), (0, 52), (0, FLOOR)], [PIERS, PIERS, STONE])
    with k.heap("body"):
        k.loft([(grown(ROOT, d), z) for d, z in q], m, STONE, UNDER)
    plates = ((WEST, PLATES), (MIDDLE, PLATES), (EAST, PLATES), (NORTH, STONE), (SOUTH, STONE), (SIDE, STONE), (HALL, STONE))
    for plate, top in plates:
        hull(k, plate, top)
    for plate in LEDGES if not k.far else ():
        hull(k, plate, STONE)
    paint = painted(k)
    for x, y, w, d, plate, n in DOORS:
        more = door(k, x, y, w, d, plate, n)
        if k.near:
            more += threshold(x, y - d / 2 - 11.5, w * .7, 5) + threshold(x, y + d / 2 + 11.5, w * .7, 5)
        paint[id(plate)] += more
    for q in (WEST, MIDDLE, EAST, NORTH, SOUTH, SIDE):
        if paint[id(q)]:
            k.inlay(q[1], PLATES if q in (WEST, MIDDLE, EAST) else STONE, paint[id(q)])
    if not k.far:
        for o, plate, deep in YARDS:
            with k.heap("cut"):
                k.prism(o, plate[1] - deep, plate[1] + 1, BANDS, TRIM, TRIM)
    with laid(k):
        garden(k, LEFT[0], LEFT[1], FLOOR, r)
        garden(k, RIGHT[0], RIGHT[1], FLOOR, r)
        terminal(k, r)
        mouths(k, r)
        ways(k, r)
        parks(k, r)
        walls(k, r)
        if not k.far:
            plant(k, r)
            houses(k, r)
            for plate, _ in plates:
                o, z, _, *tuck = plate
                thread(k, grown(o, -2.4 if tuck else .2), z - (9.9 if tuck else 8.2), k.by(.22, .4, .5), WARM)
                # (On its shoulder too: one sees the plates by night from above.)
                y = 1.8 if tuck else 2.2
                on = lambda d: z - y * (-d - 2.8 - 4.7) / -4.7 + .14
                glow(k, o, -3.7, on(-3.7), k.by(-4.9, -5.3, 0), on(k.by(-4.9, -5.3, 0)), COLD if plate is not HALL else WARM)
            if k.near:
                small(k, r)
                floors(k, r)
    watch(k, 32, 172, HALL[1], 299.6, 47.0, r, PI)


def terminal(k, r):
    """Five shells one over the back of the other along the west of the roof, the garden along the east; under them the
    halls, glass from end to end under the brim."""
    z = HALL[1]
    for i, (y0, y1, h0, h1, w) in enumerate(((-306, -196, 26, 10, 70), (-216, -90, 31, 12, 78), (-112, 26, 35.5, 14, 85), (0, 124, 31, 11, 78), (100, 200, 25, 9, 66))):
        x = -89 + (0, 13, 0, 15, 2)[i]
        hood(k, x, x + w, y0, y1, z - .2, h0, h1, 22, i % 4, lip=HULL if i == 2 else SHELL)
    o = HALL[0]
    if k.far:
        return
    # Warm light at its foot, on the floor of the port.
    glow(k, HALL[0], .5, MIDDLE[1] + .3, 1.9, MIDDLE[1] + .3, AMBER, (6, 7, 8, 9, 0, 1))
    o = grown(o, -HALL[3])
    for i in (0, 1, 2, 4, 5, 6, 7, 8, 9):
        a, b = o[i], o[(i + 1) % len(o)]
        l = math.dist(a, b)
        with k.wall(a, b):
            n = max(1, round(l / 24))
            for j in range(n):
                x0, x1 = l * j / n + 1.2, l * (j + 1) / n - 1.2
                board(k, (x0, 92.2, .25), (x1 - x0, 0, 0), (0, 4.6, 0), 4, (i + j // 3) % 4, (x1 - x0, 7.4), .3)
                less(k, *range(1, 6))
            for j in range(n + 1):
                x = l * j / n
                k.box(x - .8, x + .8, 92, 97.2, -.5, 3.6, SHELL)
                less(k, 0)


def mouths(k, r):
    """The doors in the rims: those that give on a floor, those that give on the void."""
    on = [((-460, 262), (-336, 262), 88.4, 100.4, 2, 6), ((-262, 316), (-106, 316), 92.4, 100.4, 3, 6), ((232, -180), (232, -430), 86.4, 98.4, 4, 6), ((424, -110), (300, -110), 86.4, 98.4, 2, 6)]
    for a, b, z0, z1, n, sill in on:
        l = math.dist(a, b)
        with k.wall(a, b):
            for i in range(n):
                w = l / n
                gate(k, w * i + 7, w * (i + 1) - 7, z0, z1, 1.6, 5, sill, 13, up=(0, .45, .28, 0)[(i + int(z0)) % 4])
    out = [((-468, -92), (-468, -420), 63, 77, 4), ((-468, 340), (-468, 206), 63, 77, 2), ((-430, -472), (-268, -472), 63, 77, 2), ((-150, -472), (84, -472), 65, 80, 3), ((214, -470), (420, -470), 61, 75, 3),
           ((468, -416), (468, -76), 61, 75, 4), ((468, 196), (468, 420), 61, 75, 3), ((412, 472), (236, 472), 61, 75, 2), ((92, 472), (-170, 472), 65, 80, 3)]
    for a, b, z0, z1, n in out:
        l = math.dist(a, b)
        with k.wall(a, b):
            for i in range(n):
                w = l / n
                gate(k, w * i + 11, w * (i + 1) - 11, z0, z1, 3.2, 5, 7, 14, stripe=i % 2 == 0, up=(.5, .34, 0, .62)[(i + int(l)) % 4])
    # Lower, in the walls of the root: the great ones, for freight.
    for a, b, n in (((-456, 400), (-456, -400), 6), ((-400, -456), (400, -456), 6), ((456, -400), (456, 400), 6), ((400, 456), (-400, 456), 6)):
        l = math.dist(a, b)
        with k.wall(a, b):
            for i in range(n):
                w, z = l / n, (24, -22)[i % 2]
                if k.far and i % 2:
                    continue
                gate(k, w * i + 28, w * (i + 1) - 28, z, z + 22, 9, 6, 16, 12, stripe=i % 3 == 0, up=(.42, .30, .55)[i % 3])


def ways(k, r):
    """The train from the south, the cars from the east; bridges over the ravines."""
    viaduct(k, [(24, -479, 99), (24, -326, 99)], 15, r, foot=lambda x, y: 92, rails=True, legs=(16, 62, 108))
    viaduct(k, [(479, 88, 101), (420, 88, 101), (108, 88, 101)], 18, r, foot=lambda x, y: 71 if x > 434 else 86 if x > 184 else 64, legs=(22, 82, 152, 210, 262, 330))
    for x0, x1, y, z0, z1, w in ((-240, -196, -330, 88, 92, 20), (-300, -256, -6, 88, 92, 26), (-230, -186, 238, 88, 92, 20), (124, 174, -410, 92, 86, 16), (68, 118, -196, 92, 86, 20), (68, 118, -34, 92, 86, 26), (138, 188, 262, 92, 86, 22), (138, 188, 400, 92, 86, 16)):
        road(k, [(x0, y, z0 + .3), (x1, y, z1 + .3)], w, 3.4, SHELL, PLATES)
        if not k.far:
            for e in (-1, 1):
                o = e * (w / 2 - .2)
                k.bar((x0, y + o, z0 + .8), (x1, y + o, z1 + .8), .4, 1.4, PLATES)
                less(k, 0, 1)
                tube(k, (x0, y + e * (w / 2 + .1), z0 - .4), (x1, y + e * (w / 2 + .1), z1 - .4), k.by(.16, .3, .4), WARM)


def parks(k, r):
    """What grows on the floors: the garden on the roof of the terminal, the square before it, strips along the ravines."""
    z = HALL[1]
    # The roof: a walk that turns by 45 degrees between lawns, waters.
    plots = [(cut(2, 66, -314, -270, 6, 16, 4, 10), 9), (cut(8, 40, -258, -214, 4, 4, 14, 4), 7), (cut(48, 71, -258, -176, 8, 4, 4, 8), 7), (cut(8, 40, -170, -108, 14, 4, 4, 4), 8), (cut(20, 71, -98, -58, 4, 14, 4, 14), 9), (cut(14, 34, -48, 16, 4, 4, 10, 4), 6),
             (cut(44, 71, -20, 24, 10, 4, 10, 4), 6), (cut(66, 103, 66, 120, 4, 14, 4, 16), 8), (cut(72, 103, 130, 226, 14, 4, 10, 4), 12), (cut(-28, 18, 232, 263, 14, 4, 4, 10), 7), (cut(30, 70, 232, 263, 4, 4, 14, 4), 7), (cut(4, 40, 30, 96, 4, 14, 4, 12), 9)]
    for o, n in plots:
        plot(k, o, z, r, round(n * 1.2), n, (2.8, 4.8), fine=.15)
    for o in (cut(48, 71, -166, -108, 5, 5, 5, 5), cut(44, 71, -48, -28, 5, 5, 5, 5), cut(48, 62, 34, 92, 4, 4, 4, 4)):
        water(k, o, z)
    # The square: two long waters, trees in quarters, the canopies where one gets down.
    z = MIDDLE[1]
    for o, n in ((cut(-180, -128, -452, -412, 14, 4, 4, 4), 8), (cut(-180, -128, -402, -352, 4, 4, 4, 14), 9), (cut(-118, -74, -452, -412, 4, 4, 14, 4), 7), (cut(-118, -74, -402, -352, 4, 14, 4, 4), 8), (cut(46, 110, -452, -420, 4, 14, 4, 4), 8), (cut(46, 110, -410, -356, 4, 4, 14, 14), 10)):
        plot(k, o, z, r, round(n * 1.3), n, (3.0, 5.0), fine=.18)
    water(k, cut(-62, -46, -454, -352, 6, 6, 6, 6), z)
    water(k, cut(-12, 4, -454, -352, 6, 6, 6, 6), z)
    # Lawns along the edges, over the ravines.
    for plate, a, b, d in ((WEST, (-246, -458), (-246, -276), 9), (WEST, (-306, -196), (-306, -30), 7), (WEST, (-236, 150), (-236, 224), 8), (MIDDLE, (-190, -458), (-190, -346), 8), (EAST, (180, -452), (180, -336), 9), (EAST, (124, -262), (124, -212), 9), (EAST, (194, 100), (194, 250), 8), (EAST, (194, 274), (194, 388), 8), (MIDDLE, (132, 118), (132, 250), 9), (MIDDLE, (132, 276), (132, 388), 9), (EAST, (130, -178), (222, -178), 60)):
        o = cut(min(a[0], b[0]) - (d / 2 if a[0] == b[0] else 0), max(a[0], b[0]) + (d / 2 if a[0] == b[0] else 0), min(a[1], b[1]) - (d / 2 if a[1] == b[1] else 0), max(a[1], b[1]) + (d / 2 if a[1] == b[1] else 0), *((2.5,) * 4 if d < 20 else (4, 4, 14, 14)))
        plot(k, o, plate[1], r, round(math.dist(a, b) / (8 if d < 20 else 3.4)), 6, (2.6, 4.0) if d < 20 else (3.0, 5.4))
    plot(k, [(118, -262), (222, -262), (222, -222), (118, -222)], 86, r, 26, 16, (3.0, 5.2))
    # On the upper plates: corners of green, houses of glass.
    plot(k, [(300, -204), (424, -204), (430, -200), (464, -166), (464, -156), (430, -122), (300, -122)], SOUTH[1], r, 42, 16, (3.0, 5.6))
    plot(k, cut(-120, -74, 336, 462, 4, 14, 14, 4), NORTH[1], r, 26, 10, (2.8, 5.0))
    # The one apart, in the east: a hill of green, two shells over a hall one looks out from.
    z = SIDE[1]
    plot(k, [(352, 222), (436, 222), (466, 252), (466, 300), (352, 300)], z, r, 30, 10, (2.8, 5.0))
    plot(k, [(400, 392), (466, 392), (466, 396), (436, 426), (400, 426)], z, r, 8, 8)
    water(k, cut(410, 464, 312, 382, 6, 6, 6, 6), z)
    hood(k, 330, 398, 312, 376, z - .2, 17, 10, 8, 1)
    hood(k, 330, 392, 362, 424, z - .2, 15, 7, 7, 3)
    # The ledges, low over the streets.
    plot(k, [(-466, -34), (-444, -52), (-444, 172), (-466, 154)], LEDGES[0][1], r, 22, 16)
    plot(k, [(444, -38), (466, -18), (466, 60), (444, 60)], LEDGES[1][1], r, 9, 9)
    plot(k, [(444, 104), (466, 104), (466, 144), (444, 162)], LEDGES[1][1], r, 6, 6)


def plant(k, r):
    """The basins: tanks in rows, chests that breathe, mains."""
    for i, (o, plate, deep) in enumerate(YARDS):
        z = plate[1] - deep
        x0, x1, y0, y1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
        if i < 2:
            nx, ny = (4, 2) if i == 0 else (3, 5)
            for a in range(nx):
                for b in range(ny):
                    x, y = lerp(x0 + 11, x1 - 11, a / (nx - 1)), lerp(y0 + 12, y1 - 12, b / (ny - 1))
                    if (a + b) % 4 == 3:
                        k.box(x - 7, x + 7, y - 7, y + 7, z - .1, z + 7, MACHINE, STONE)
                        less(k, 0)
                        continue
                    R, h = 7.6, 9.5 + 2 * ((a + 2 * b) % 3)
                    k.lathe([(R, z - .1), (R, z + h * .62), (R, z + h * .78), (R * .78, z + h), (R * .2, z + h + 1)] if k.near else [(R, z - .1), (R, z + h * .78), (R * .3, z + h + 1)], k.by(14, 7, 4), [SHELL, HULL, SHELL, STONE] if k.near else SHELL, (x, y), STONE)
                    less(k, -2)
        else:
            for a in range(4):
                k.pipe([(x0 + 3 + 3 * a, y0 + 2, z + 1.6), (x0 + 3 + 3 * a, y1 - 2, z + 1.6)], .9, k.by(6, 4, 3), (SHELL, HULL, SHELL, TRIM)[a])
                less(k, -1, -2)
            for a in range(5):
                y = lerp(y0 + 14, y1 - 14, a / 4)
                k.box(x0 - .5, x1 + .5, y - 2, y + 2, plate[1] - 1.2, plate[1] + .25, STONE, STONE)
                less(k, 0)
        if k.near:
            for a, b in zip(o, o[1:] + o[:1]):
                rail(k, a, b, plate[1])


def small(k, r):
    """What gives the scale: lamps along the ways, masts, rails over the voids."""
    for plate in (WEST, MIDDLE, EAST, NORTH, SOUTH, SIDE, HALL):
        o = grown(plate[0], -8.4)
        for a, b in zip(o, o[1:] + o[:1]):
            rail(k, a, b, plate[1])
    for x, y, w, d, plate, n in DOORS:
        for sx in (-1, 1):
            for sy in (-1, 1):
                spot(k, x + sx * (w / 2 + 2.2), y + sy * (d / 2 - 14), plate[1] + 1.0, 1.2, 9)
                spot(k, x + sx * (w / 2 - 14), y + sy * (d / 2 + 2.2), plate[1] + 1.0, 9, 1.2)
    for way, z in (([(-440, -262), (-372, -262), (-322, -212), (-322, 82), (-262, 142), (-262, 250)], 88), ([(338, -100), (338, 38), (301, 75), (301, 455)], 86), ([(-236, 54), (-216, 74), (-100, 74)], 92)):
        guide(k, way, 11.0, z + .3, WARM, 2.4, 9.6, .6)
    # Lights that lead down to the doors.
    for way, z in (([(-400, -262), (-400, -312)], 88), ([(-297, -236), (-297, -312)], 88), ([(-174, -326), (-174, -168)], 92), ([(-138, 96), (-138, 144)], 92), ([(184, -160), (184, -96)], 86), ([(376, -210), (376, -262)], 106), ([(-392, 278), (-392, 330)], 108), ([(-256, 324), (-256, 344)], 108), ([(42, 282), (42, 288)], 92)):
        guide(k, way, 7.0, z + .3, WARM, 3.0, 7.0, .6)
    for x, y, z, h, a in ((-452, -300, 88, 34, .5), (-452, -170, 88, 34, 0), (-340, 326, 108, 30, -1.2), (-250, -96 - 100, 92, 34, .6), (-100, 130, 92, 34, 2.4), (-196, 118, 92, 30, -.4), (128, 262, 92, 32, 2.6), (346, 60, 86, 34, 2.4), (228, 100, 86, 34, .8), (228, 424, 86, 34, -.8), (456, -262, 106, 30, 3.1), (246, -206, 106, 30, .3), (232, -100, 86, 34, 1.2), (-216, 332, 108, 30, 1.2)):
        lights(k, x, y, z, h, a)


def houses(k, r):
    """Where people come up beside the doors; screens before the doors."""
    for x, y, z, w, d in ((-348.5, -326, 88, 12, 20), (-424, -300 + 6, 88, 18, 12), (-428, -95, 88, 11, 18), (-428, -13, 88, 11, 18), (-300, 232, 88, 14, 22), (-240, -172, 92, 14, 14), (-110, -176, 92, 20, 12), (-214, 200, 92, 12, 24), (-70, 292, 92, 16, 12), (120, 330, 92, 10, 22),
                          (235, -108, 86, 24, 10), (128, -96, 86, 12, 10), (232, 227, 86, 10, 22), (272, 309, 86, 10, 18), (-324, 430, 108, 14, 22), (-324, 346, 108, 14, 14), (311, -440, 106, 10, 20), (311, -290, 106, 10, 16), (456, -300, 106, 12, 26)):
        kiosk(k, x, y, z, w, d)
    for a, b, z in (((-450, -312), (-352, -312), 88), ((-246, -36), (-246, 24), 92), ((-103, 12), (-103, -152), 92), ((142, 29), (228, 29), 86), ((246, 29), (328, 29), 86), ((312, -267), (440, -267), 106), ((-310, 448), (-202, 448), 108), ((-338, 334), (-450, 334), 108)):
        screen(k, a, b, z)
    if k.near:
        oaks(k, [(-154, -432), (-150, -378), (-96, -430), (-94, -376), (-168, -440), (-140, -364), (62, -436), (84, -384), (58, -372), (100, -398)], MIDDLE[1] + 1.2, r)
        oaks(k, [(18, -300), (44, -292), (60, -288), (18, -246), (30, -226), (58, -244), (60, -196), (20, -150), (28, -122), (36, -84), (58, -70), (24, -34), (24, 0), (56, 6), (14, 50), (28, 74), (84, 84), (90, 104), (88, 150), (86, 200)], HALL[1] + 1.2, r)
        life(k, cut(-190, 118, -462, -338, 18, 18, 18, 18), MIDDLE[1], r, 34)
        life(k, cut(0, 72, -316, 20, 6, 6, 6, 6), HALL[1], r, 30)
        life(k, cut(0, 104, 30, 264, 6, 40, 30, 6), HALL[1], r, 22)
        life(k, cut(330, 466, 224, 426, 20, 20, 20, 20), SIDE[1], r, 16)


def walls(k, r):
    """The sides of the root, over the streets: fins from belt to belt, rooms pushed out with their gardens, lines of
    light from top to bottom; leaves that hang from the hulls into the ravines."""
    for a, b in (((-456, 420), (-456, -420)), ((-420, -456), (420, -456)), ((456, -420), (456, 420)), ((420, 456), (-420, 456))):
        l = math.dist(a, b)
        with k.wall(a, b):
            for i in range(k.by(42, 20, 0)):
                x = l * (i + .5) / k.by(42, 20, 1)
                for z0, z1, d in ((-27, 8, -10), (21, 53, -6)):
                    k.box(x - .7, x + .7, z0, z1, d - .1, d + 5.0, SHELL)
                    less(k, 0, 2, 4)
            for i in range(k.by(12, 12, 4)):
                # Two storeys of glass, lit, right under the rim, and lower down between the great doors.
                w = l / k.by(12, 12, 4)
                board(k, (w * i + 5, 56, 2.2), (w - 10, 0, 0), (0, 7.4, 0), 4, i % 4, (w - 10, 8), .2)
                less(k, *range(1, 6))
                if i % 4 in (1, 2) and not k.far:
                    board(k, (w * i + 6, (-22, 27)[i // 2 % 2], (-9.4, -5.4)[i // 2 % 2]), (w - 12, 0, 0), (0, 15.4, 0), 4, (i + 1) % 4, (w - 12, 16), .2)
                    less(k, *range(1, 6))
            for i in range(k.by(5, 5, 0)):
                # Gardens that stand out over the streets.
                x = l * (i + 1) / 6
                with k.upright():
                    e = r.uniform(17, 30)
                    q = [(x - e, 1), (x - e + 5, -14), (x + e - 5, -14), (x + e, 1)]
                    k.loft([([(lerp(x, u, .9), v * .55) for u, v in q], 45), (q, 50), (q, 53.4)] if k.near else [(q, 48), (q, 53.4)], [TRIM, SHELL], STONE, TRIM)
                    less(k, -2)
                    plot(k, [(x - e + 2, 0), (x - e + 6.2, -12.6), (x + e - 6.2, -12.6), (x + e - 2, 0)], 53.3, r, 13, 6, (1.5, 2.8), .6)
                if k.near:
                    with k.frame(Matrix.Translation((0, 0, 14.1))):
                        for s in range(3):
                            u = lerp(x - e + 7, x + e - 13, s / 2)
                            v = [(u, 53.9, -.7), (u + 9, 53.9, -.7), (u + 9, 53.7, .3), (u, 53.7, .3), (u, 53.4 - r.uniform(2, 7), .15), (u + 9, 53.4 - r.uniform(2, 7), .15)]
                            k.put(v, [((0, 3, 2, 1), TRIM, 0, None), ((3, 4, 5, 2), TRIM, 0, None), ((0, 1, 5, 4), TRIM, 0, None)])
                            only(k, 0, 1)
                            lit(k, LEAVES)
            n = k.by(12, 6, 0)
            for i in range(n):
                w = l / n
                for z0, d, e in ((26, -6, 0), (-22, -10, 1)):
                    # (Between the great doors, which stand every other place.)
                    if (int((i + .5) / n * 6) % 2 == 0) == (e == 0):
                        continue
                    x0 = w * i + r.uniform(3, 10)
                    x1, y = min(x0 + r.uniform(22, 44), l - 6), z0 + 4 * r.randrange(3)
                    with k.frame(Matrix.Translation((0, 0, d))):
                        lodge(k, x0, x1, y, y + 4 * r.choice((2, 3, 4)), r.uniform(3.5, 6.5), BANDS, r if r.random() < .12 else None, WARM if r.random() < .5 else None)
            for i in range(7):
                x = l * (round(42 * (i + .5) / 7) + .5) / 42
                tube(k, (x, -26, -4.85), (x, 7, -4.85), k.by(.3, .5, .6), (COLD, WARM)[i % 2])
    if not k.near:
        return
    for plate, sides in ((WEST, (1, 2, 3, 4, 5)), (MIDDLE, (1, 2, 3, 4, 9, 10, 11, 12)), (EAST, (10, 11, 12, 13)), (HALL, (3, 4, 5)), (NORTH, (2,)), (SOUTH, (4,))):
        o, z = plate[:2]
        for i in sides:
            a, b = o[i % len(o)], o[(i + 1) % len(o)]
            l, s = math.dist(a, b), r.uniform(4, 14)
            while s < l - 14:
                e = min(s + r.uniform(12, 40), l - 3)
                p = lambda q: (lerp(a[0], b[0], q / l), lerp(a[1], b[1], q / l))
                trail(k, p(s), p(e), z - (5.0 if len(plate) > 3 else 6.3), r.uniform(4, 9), r)
                s = e + r.uniform(10, 46)


def floors(k, r):
    """What is let into the floors beside the doors: gratings, hatches, posts with their lamps; people."""
    for x, y, w, d, plate, n in DOORS:
        z = plate[1]
        for sx in (-1, 1):
            for i in range(max(2, int(d / 22))):
                v = y - d / 2 + d * (i + .5) / max(2, int(d / 22))
                k.box(x + sx * (w / 2 + 11.4) - 1.1, x + sx * (w / 2 + 11.4) + 1.1, v - 4, v + 4, z - .1, z + .35, STONE, MACHINE)
                less(k, 0)
            for sy in (-1, 1):
                u, v = x + sx * (w / 2 + 6.4), y + sy * (d / 2 + 6.4)
                k.box(u - .35, u + .35, v - .35, v + .35, z - .1, z + 2.6, SHELL, LAMP)
                less(k, 0)
    for i in range(26):
        person(k, r.uniform(-70, 24), r.uniform(-344, -330) if i % 2 else r.uniform(-460, -345), MIDDLE[1], r.uniform(0, 6), r)
    for i in range(16):
        person(k, r.uniform(-4, 2) if i % 2 else r.uniform(41, 47), r.uniform(-250, 20), HALL[1], r.uniform(0, 6), r)


# ---- The watch ----

def stretched(a, b, c, x=0.0):
    """The outline of the head and of its decks: longer than broad, its corners cut."""
    return cut(x - a, x + a, -b, b, c, c, c, c)


def watch(k, x, y, z, top, foot, r, turn=0.0):
    """The tower of the port, here and wherever it stands: one petal goes up behind like a sail, to the top; two shorter
    ones come up from the sides and hold, as in a hand, one room of glass; between them a stem that leans to the front,
    a line of light in it; decks slid to one side and the other. It looks along `turn`."""
    T, q = top - z, foot / 47
    at = lambda f: z + T * f
    w = k.by(1.0, 1.0, 1.15)
    sail = [(z - 9, foot, 25 * q ** .4, 9 * q ** .4), (at(.05), 38 * q, 26 * q ** .4, 8.5 * q ** .4), (at(.20), 27 * q ** .8, 24 * q ** .3, 7.4), (at(.38), 20 * q ** .5, 20, 6), (at(.56), 16.5, 16.5, 4.8), (at(.72), 14.0, 11.5, 3.6), (at(.88), 11.4, 5.6, 2.2), (top - .5, 9.4, .8, 1.0)]
    claw(k, turn + PI, [(a, b, c * w, d) for a, b, c, d in sail], 7, (-.13, .13), BANDS, SHELL, steps=(20, 8, 3), bow=.42, hollow=.25, c=(x, y), slits=[(.58, COLD, z + 5, at(.80))] if not k.far else [], armour=(r, 7, at(.08), at(.62)) if k.near else None)
    for i, (a, h) in enumerate(((-1.12, .585), (1.12, .585))):
        c = [(z - 9, foot * .94, 21 * q ** .4, 8 * q ** .4), (at(.05), 36 * q, 22 * q ** .4, 7.6 * q ** .4), (at(.18), 26 * q ** .8, 20 * q ** .3, 6.4), (at(.34), 19.5 * q ** .5, 16.5, 5.2), (at(.48), 15.6, 13, 4.2), (at(h), 13.6, 8.5, 3.0)]
        claw(k, turn + a, c, 6, (.16, .42) if i == 0 else None, BANDS, SHELL, steps=(14, 6, 2), bow=.42, hollow=.25, c=(x, y), slits=[(0, WARM, z + 5, at(.50))] if not k.far else [], armour=(r, 6, at(.06), at(.42)) if k.near else None)
    lean = lambda f: 4.2 * max(0.0, f / .6) ** 1.5
    fl, up = at(.600), 8.6  # the floor of the room, how high its panes
    room = lambda d=0.0: stretched(15.2 + d, 12.4 + d, 5.4 + .4 * d, lean(.6))
    with laid(k), k.at(x, y, 0, turn):
        fs = k.by((0, .06, .14, .26, .40, .52, .585), (0, .10, .30, .585), (0, .585))
        k.loft([(stretched(lerp(14.5, 9.0, (f / .585) ** .6), lerp(9.5, 6.4, (f / .585) ** .6), lerp(4, 2.8, f / .585), lean(f)), at(f) - (.2 if f == 0 else 0)) for f in fs], PIERS if k.far else SHELL, SHELL, TRIM)
        less(k, -1, -2)
        # The line of light in its front, from the ground to the room.
        front = [(lean(f) + lerp(14.5, 9.0, (f / .585) ** .6), at(f)) for f in fs]
        for e in (-1, 1) if not k.far else ():
            for (a, za), (b, zb) in zip(front, front[1:]):
                tube(k, (a + .1, e * 1.9, za), (b + .1, e * 1.9, zb), k.by(.22, .35, .5), COLD)
        if k.near:
            for (a, za), (b, zb) in zip(front, front[1:]):
                sheet(k, [(a + .12, -1.5, za), (a + .12, 1.5, za), (b + .12, 1.5, zb), (b + .12, -1.5, zb)], [((0, 1, 2, 3), BANDS)])
            # Ledges round the stem, storey by storey further apart.
            for f in (.08, .13, .19, .26, .34, .45):
                g = (f / .585) ** .6
                o = stretched(lerp(14.5, 9.0, g) + .8, lerp(9.5, 6.4, g) + .8, 3.6, lean(f))
                k.loft([(o, at(f) - .5), (o, at(f) + .5)], STONE, STONE, TRIM)
        # The decks: plates slid to the front, to the back.
        for f, a, b, s in ((.29, 13.5, 10.2, 4.6), (.41, 12, 9.2, -1.5), (.50, 11.2, 8.6, 3.6)) if not k.far else ():
            o = stretched(a, b, 3.6, lean(f) + s)
            k.loft([(grown(o, -2.2), at(f) - 2.6), (o, at(f) - 1.4), (o, at(f) - .3), (grown(o, -.5), at(f))] if k.near else [(grown(o, -2), at(f) - 2.6), (o, at(f))], [STONE, SHELL, SHELL] if k.near else SHELL, STONE, TRIM)
            if k.near:
                for a_, b_ in zip(o, o[1:] + o[:1]):
                    rail(k, a_, b_, at(f) - .2, 1.2)
                thread(k, grown(o, .12), at(f) - .9, .12, WARM, least=4)
                k.loft([(stretched(a - 2.6, b - 2.4, 2.8, lean(f) + s), at(f) - .1), (stretched(a - 2.6, b - 2.4, 2.8, lean(f) + s), at(f) + 3.6), (stretched(a - 1.8, b - 1.6, 3, lean(f) + s), at(f) + 4.2), (stretched(a - 2.4, b - 2.2, 2.8, lean(f) + s), at(f) + 5.2)], [BANDS, SHELL, SHELL], SHELL, TRIM)
                less(k, -2)
        # The room: a keel, a belt of paint, panes that lean out, lit from within, a brim, a deck on it.
        if k.far:
            k.loft([(room(-4), fl - 5), (room(0), fl), (room(1), fl + up + 2)], [SHELL, ENGINE], SHELL, TRIM)
            less(k, -2)
            m = len(room())
            lit(k, CORE + 1, *range(m, 2 * m))
            return spike(k, lean(.6) + 7.6, 3.6, fl + up, .9, 24, None)
        k.loft([(room(-6.2), fl - 6.5), (room(-1.6), fl - 2.6), (room(-.2), fl - 1.8), (room(-.2), fl - .9), (room(0), fl - .7), (room(0), fl)] if k.near else [(room(-6), fl - 6.5), (room(0), fl - 1.6), (room(0), fl)], [SHELL, STONE, HULL, STONE, SHELL] if k.near else [SHELL, HULL], STONE, TRIM)
        a, b = room(-1.0), room(.9)
        m = len(a)
        for i in range(m):
            p, p1, u, u1 = a[i], a[(i + 1) % m], b[i], b[(i + 1) % m]
            l = math.dist(u, u1)
            k.put([(*p, fl), (*p1, fl), (*u1, fl + up), (*u, fl + up), (0, 0, fl), (0, 0, fl + up)], [((0, 1, 2, 3), TRIM, 0, None)])
            s = k.heaps[k.into][-1]
            c = s.f[0][0]
            s.f = [(c, ENGINE, 1, [(1000 * (INSIDE + 1) + (l if j in (1, 2) else 0), up + 1 if j > 1 else 0) for j in c])]
            if k.near:
                n = max(1, round(l / 3.2))
                for j in range(n):
                    g = j / n
                    k.bar((lerp(p[0], p1[0], g), lerp(p[1], p1[1], g), fl), (lerp(u[0], u1[0], g), lerp(u[1], u1[1], g), fl + up), .55 if j == 0 else .22, .55 if j == 0 else .3, SHELL)
                    less(k, 0, 1)
        k.loft([(room(.2), fl + up - .1), (room(1.0), fl + up + .4), (room(1.0), fl + up + 1.1), (room(-1.8), fl + up + 2.2)] if k.near else [(room(1.0), fl + up - .1), (room(1.0), fl + up + 1.0), (room(-1.8), fl + up + 2.2)], SHELL, STONE, TRIM)
        # (Light along its floor and along its ceiling: one knows it by that from very far.)
        for g, h in ((.15, fl + .35), (1.15, fl + up - .45)):
            thread(k, room(g), h, k.by(.24, .4, .5), COLD if h > fl + 1 else WARM, least=3)
        # On its roof: a second, smaller storey, what listens and what turns, a light.
        d, x0 = fl + up + 2.2, lean(.6)
        o = stretched(6.0, 5.4, 2.4, x0 + 3.0)
        k.loft([(grown(o, .8), d - .1), (o, d + 1.2), (o, d + 3.0), (grown(o, .5), d + 3.4), (grown(o, .1), d + 4.1)] if k.near else [(o, d - .1), (o, d + 4)], [SHELL, BANDS, SHELL, SHELL] if k.near else SHELL, SHELL, TRIM)
        less(k, -2)
        if k.near:
            for a_, b_ in zip(room(-1.8), room(-1.8)[1:] + room(-1.8)[:1]):
                rail(k, a_, b_, d - .1, 1.2)
            dish(k, x0 - 6.4, 7.0, d, 2.6, 2.2, .8, 1.4)
            dish(k, x0 + 11.2, -6.0, d, 1.8, -.6, .6, 1.2)
        k.box(x0 + 2.7, x0 + 3.3, -.3, .3, d + 4, d + 7.4, TRIM)
        with k.at(x0 + 3, 0, d + 7.3, .6):
            k.loft([(rect(-.6, .6, -5.4, 5.4), 0), (rect(-.35, .35, -5.4, 5.4), 1.9)], HULL, SHELL, TRIM)
        for u, v, h in ((x0 + 7.6, 3.6, 20), (x0 + 7.6, -3.4, 13), (x0 - 2, -5.5, 9)):
            k.loft([(ring(u, v, .30, 4), d - .1), (ring(u, v, .10, 4), d + h)], TRIM)
            less(k, -2)
        k.box(x0 + 7.2, x0 + 8.0, 3.2, 4.0, d + 20, d + 20.8, ENGINE)
        lit(k, BLINK)


def tour_port(k, p, s):
    """The watch by itself, the sister of the port: two of its plates slid one over the other on a block of its walls, the
    same doors in their rims; the tower on it; at its foot a hall under a shell, a garden, a way that leads to the port."""
    r = random.Random(s * 17 + 656)
    o = cut(-43.5, 43.5, -43.5, 43.5, 12, 16, 12, 16)
    low = (o, 47.0, 15)
    high = (cut(-37, 42, -40, 31, 8, 20, 8, 12), 56.0, 12)
    q = [(-5, -91), (-5, -34), (-5, 2), (0, 6), (0, 11), (-4, 11), (-4, 27), (0, 30), (0, 33)]
    m = [UNDER, PIERS, STONE, STONE, STONE, BANDS, STONE, STONE]
    if not k.near:
        q, m = [(-3, -91), (-3, 2), (0, 8), (-3, 12), (0, 33)], [UNDER, STONE, STONE, BANDS]
    if k.far:
        q, m = [(-2, -91), (0, 33)], [PIERS]
    with k.heap("body"):
        k.loft([(grown(o, d), z) for d, z in q], m, STONE, UNDER)
    hull(k, low, PLATES, .55)
    hull(k, high, PLATES, .55)
    z0, z1 = low[1], high[1]
    if not k.far:
        lift = lambda x, y, w, d: [(oct_(x, y, w + 4, d + 4, 3), HULL), (oct_(x, y, w + 2.6, d + 2.6, 2.6), PLATES), (oct_(x, y, w, d, 2), TRIM), (oct_(x, y, w - 1.6, d - 1.6, 1.6), PLATES), (rect(x - .5, x + .5, y - d / 2, y + d / 2), TRIM)]
        k.inlay(z1, PLATES, lift(22, 14, 15, 18) + [([(24, -14), (31, -14), (31, -28), (24, -21)], HULL), ([(21.5, -14), (23, -14), (23, -20), (21.5, -18.5)], HULL)] + [(band([(-26, -11), (34, -11)], .7), TRIM), (band([(9, -30), (9, 26)], .7), TRIM)])
    watch(k, -5, -1, z1, 259.4, 27.0, r, 0.0)
    with laid(k):
        for plate, code in ((low, COLD), (high, WARM)):
            if not k.far:
                thread(k, grown(plate[0], .15), plate[1] - 4.4, k.by(.13, .25, .4), code)
                glow(k, plate[0], -2.0, plate[1] - .72, -2.6, plate[1] - .45, code)
        # The way to the port, its ducts beside it.
        road(k, [(-44.8, 26, z0 + .2), (-30, 26, z0 + .2)], 7, 1.6, SHELL, PLATES) if k.far else viaduct(k, [(-44.6, 28, z0 + .5), (-34, 28, z0 + .4)], 7, r)
        if k.far:
            return
        for i in range(3):
            k.pipe([(-44.6, 17.6 + 2.0 * i, z0 - 11.5), (-38.6, 17.6 + 2.0 * i, z0 - 11.5)], .7, k.by(6, 4, 3), (SHELL, HULL, SHELL)[i])
        # The hall one comes in by.
        hood(k, 7, 28, -26, -11, z1 - .1, 8.6, 4.2, 2.6, 1, .7, HULL)
        plot(k, [(-28, -29), (-14, -31), (2, -31), (2, -22), (-10, -20), (-28, -20)], z1, r, 9, 6, (1.6, 2.8), .7, fine=.5)
        plot(k, cut(-26, -12, 17, 25, 2, 2, 2, 2), z1, r, 5, 4, (1.6, 2.6), .7, fine=.5)
        plot(k, cut(-2, 8, 18, 25.5, 2, 2, 2, 2), z1, r, 3, 2, (1.6, 2.4), .7, fine=.5)
        # The doors in the rims and in the walls below, fins, rooms pushed out.
        sides = ((-31.5, -43.5), (27.5, -43.5)), ((43.5, -27.5), (43.5, 31.5)), ((31.5, 43.5), (-27.5, 43.5)), ((-43.5, 27.5), (-43.5, -31.5))
        for i, (a, b) in enumerate(sides):
            l = math.dist(a, b)
            with k.wall(a, b):
                gate(k, 6 + 14 * (i % 2), 30 + 14 * (i % 2), 14.5, 25.5, .5, 4, .5, 4, stripe=i % 2 == 0, up=(.45, 0, .3, .5)[i])
                for j in range(k.by(14, 7, 0)):
                    x = l * (j + .5) / k.by(14, 7, 1)
                    if not 2 + 14 * (i % 2) < x < 34 + 14 * (i % 2):
                        k.box(x - .3, x + .3, 11, 28.5, -4.1, -1.0, SHELL)
                        less(k, 0, 2, 4)
                x0 = 38 if i % 2 == 0 else 2
                with k.frame(Matrix.Translation((0, 0, -5))):
                    lodge(k, x0, x0 + 13, -10, -2, 3.6, BANDS, r if k.near else None, WARM)
                    lodge(k, l - x0 - 13, l - x0, -26, -14, 4.2, BANDS, None, COLD)
                tube(k, (l * .5, -34, -4.6), (l * .5, 3, -4.6), k.by(.16, .25, .4), (COLD, WARM)[i % 2])
        if not k.near:
            return
        for plate in (low, high):
            g = grown(plate[0], -4.4)
            for a, b in zip(g, g[1:] + g[:1]):
                rail(k, a, b, plate[1])
        for i in (1, 3, 5, 7):
            a, b = o[i], o[(i + 1) % 8]
            trail(k, (lerp(a[0], b[0], .55), lerp(a[1], b[1], .55)), (lerp(a[0], b[0], .95), lerp(a[1], b[1], .95)), z0 - 3.6, 5, r)
        # On the lower plate, where the upper one leaves it free: a garden, a stair.
        plot(k, [(-22, 33.5), (22, 33.5), (29, 33.5), (29, 38), (-22, 38)], z0, r, 12, 6, (1.4, 2.4), .6, fine=.6)
        steps_up(k, (-33, 38), (-33, 30), 3.4, z0, z1)
        kiosk(k, 25, -5, z1, 7, 6)
        life(k, cut(8, 38, -14, 28, 4, 4, 4, 4), z1, r, 10, 1.5)
        for x, y in ((12, 3), (12, 25), (31, 25), (32, 3)):
            k.box(x - .3, x + .3, y - .3, y + .3, z1 - .1, z1 + 2.2, SHELL, LAMP)
            less(k, 0)
        for i in range(8):
            person(k, r.uniform(4, 32), r.uniform(-12, -8) if i % 2 else r.uniform(2, 24), z1, r.uniform(0, 6), r)
        lights(k, 30, 20, z1, 13, 2.4)
        screen(k, (13, 25.6), (30, 25.6), z1, 2.6)
