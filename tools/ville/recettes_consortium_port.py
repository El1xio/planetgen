"""Style "consortium", the starport: THE FREIGHT YARD. A hull a kilometre long laid open on its back: strakes of armour
side by side, no two at one height, between them trenches where mains and rails run, all of them bent at the same angle
as if one blow had shifted the plates; blast doors sunk in the strakes; and out of the middle one, in a single ramp of
five hundred metres, the terminal, a prow on edge whose crest ends in the control tower.

Everything long is one sweep along the trenches (`sweep`): that is what a kilometre costs least."""
import math
import random
from mathutils import Matrix
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, grown, lerp, rect, ring, soft, square, turned
from recettes_consortium import SUNK, freight, gantry, laid, lattice, less, panel, stand, tole
from recettes_consortium_blocs import drum, tank
from recettes_consortium_quartiers import dish
from recettes_consortium_tours import OFFICES, flat, plank, pylon

# The plan. The three trenches, from west to east, and half their width.
SOUTH = [(-480, -238), (-140, -238), (-60, -318), (480, -318)]
MIDDLE = [(-480, 62), (30, 62), (110, 142), (480, 142)]
NORTH = [(-480, 286), (-230, 286), (-160, 356), (480, 356)]
WS, WM, WN = 20.0, 23.0, 17.0
PIT = 47.0  # their floor


# ---- Words ----

def offs(path, d, closed=False):
    """A broken line moved to its left by d, its corners mitred."""
    n, out = len(path), []

    def left(i):
        (ax, ay), (bx, by) = path[i % n][:2], path[(i + 1) % n][:2]
        l = math.hypot(bx - ax, by - ay) or 1.0
        return (ay - by) / l, (bx - ax) / l
    for i in range(n):
        a = left(i - 1) if closed or i else left(0)
        b = left(i) if closed or i < n - 1 else left(n - 2)
        mx, my = a[0] + b[0], a[1] + b[1]
        s = 2 * d / max(mx * mx + my * my, .5)
        out.append((path[i][0] + mx * s, path[i][1] + my * s))
    return out


def ribbon(path, a, b):
    """What lies between two such lines: an outline."""
    lo, hi = sorted((a, b))
    return offs(path, lo) + offs(path, hi)[::-1]


def cut(path, x0, x1):
    """The part of a broken line between two x."""
    out = []
    for a, b in zip(path, path[1:]):
        for x in (x0, x1):
            if a[0] < x <= b[0] and (x == x1 or not out) or (x == x0 and a[0] == x and not out):
                t = (x - a[0]) / (b[0] - a[0])
                q = (x, lerp(a[1], b[1], t))
                if x == x0:
                    out.append(q)
                    if b[0] < x1:
                        out.append(b)
                elif out:
                    out.append(q)
        if out and x0 < a[0] and b[0] < x1 and b not in out:
            out.append(b)
    return out


def sweep(k, path, sect, mats, closed=False, ends=None):
    """A section, (to the left, up), drawn along a broken line of the plan (its points may have a height). mats: one to each
    side of the section, None where nobody will see it. ends: the matter of its two ends, none if None."""
    s, n = len(sect), len(path)
    lines = {d: offs(path, d, closed) for d in {q[0] for q in sect}}
    v = [(*lines[d][i], z + (path[i][2] if len(path[i]) > 2 else 0.0)) for i in range(n) for d, z in sect]
    mats = list(mats) if isinstance(mats, (list, tuple)) else [mats] * s
    f, gone = [], []
    for i in range(n if closed else n - 1):
        for j in range(s):
            a, b = i * s, (i + 1) % n * s
            if mats[j] is None:
                gone.append(len(f))
            f.append(((a + j, a + (j + 1) % s, b + (j + 1) % s, b + j), mats[j] or TRIM, 0, None))
    if not closed:
        for c in (tuple(range(s)), tuple(reversed(range((n - 1) * s, n * s)))):
            if ends is None:
                gone.append(len(f))
            f.append((c, ends or TRIM, 0, None))
    k.put(v, f)
    if gone:
        less(k, *gone)


def glow(k, path, w, z, mat=ENGINE, closed=False):
    """A line of light on a floor, a ridge: what looks straight up would burn like a stack."""
    sweep(k, path, [(-w / 2, z - SUNK), (w / 2, z - SUNK), (0, z + w * .75)], [None, mat, mat], closed)


def hedge(k, path, w, z0, z1, mat, top=None, closed=False, ends=None):
    """A wall or a kerb, square."""
    sweep(k, path, [(-w / 2, z0), (w / 2, z0), (w / 2, z1), (-w / 2, z1)], [None, mat, top or mat, mat], closed, ends)


def rail(k, path, z, closed=False):
    """What keeps people from falling, 1.1 m."""
    if k.near:
        hedge(k, path, .12, z + 1.0, z + 1.14, SHELL, closed=closed)
        hedge(k, path, .06, z + .15, z + .75, TRIM, closed=closed)


def along(path, step, start=0.0):
    """Every `step` metres of a broken line: (x, y, its way)."""
    out, d = [], start
    for a, b in zip(path, path[1:]):
        l = math.dist(a[:2], b[:2])
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        while d <= l:
            out.append((lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l), t))
            d += step
        d -= l
    return out


def inside(o, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd


def chamfered(x0, x1, y0, y1, c):
    return soft((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, c, 1)


def drawn_in(o, inner, outer):
    """A strake's outline drawn in, less along the trenches than where it looks on the streets."""
    n, sides = len(o), []
    for i in range(n):
        (ax, ay), (bx, by) = o[i], o[(i + 1) % n]
        l = math.hypot(bx - ax, by - ay)
        u, v = (ay - by) / l, (bx - ax) / l
        d = outer if min(max(abs(ax), abs(ay)), max(abs(bx), abs(by))) > 428 and (abs(ax) > 412 and abs(bx) > 412 or abs(ay) > 428) else inner
        sides.append((u, v, u * ax + v * ay + d))
    out = []
    for i in range(n):
        (a, b, c), (d, e, f) = sides[i - 1], sides[i]
        w = a * e - b * d
        out.append(((c * e - b * f) / w, (a * f - c * d) / w) if abs(w) > .01 else (o[i][0] + d * (f - d * o[i][0] - e * o[i][1]), o[i][1] + e * (f - d * o[i][0] - e * o[i][1])))
    return out


class Floor:
    """A strake: its outline, its height, what is painted and let into it (the later over the earlier), and what keeps
    the rest off some of it."""

    def __init__(self, k, o, z, lip=SHELL, low=45.0, top=DECK, wall=PIERS):
        self.k, self.o, self.z, self.shapes, self.taken, self.top = k, o, z, [], [], top
        with k.heap("body"):
            if k.far:
                k.loft([(o, low), (o, z)], PLATES, top, TRIM)
            else:
                deep = min(6.0, (z - low) * .5)
                foot = drawn_in(o, 4, 13.5) if z - low > 20 else grown(o, -4)
                k.loft([(foot, low), (foot, z - deep - 3), (o, z - deep), (o, z - 1.4), (grown(o, -1.4), z)], [wall, TRIM, PLATES, lip], top, TRIM)

    def lay(self, o, mat, lod=0):
        """lod: from how far it still shows."""
        if self.k.lod <= lod and len(o) > 2:
            self.shapes.append((o, mat))

    def keep(self, x0, x1, y0, y1):
        self.taken.append((x0, x1, y0, y1))

    def free(self, x0, x1, y0, y1, gap=0.0):
        c = ((x0, y0), (x1, y0), (x1, y1), (x0, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))
        return all(inside(self.o, *q) for q in c) and not any(x0 < b + gap and x1 > a - gap and y0 < d + gap and y1 > c_ - gap for a, b, c_, d in self.taken)

    def done(self):
        if self.shapes:
            self.k.inlay(self.z, self.top, self.shapes)


def strakes(f, path, d0, d1, r, rows=(18, 34), run=(70, 170), mats=(DECK, MACHINE, DECK, TRIM, MACHINE)):
    """The armour of a floor: plates in rows that keep the bend of a trench, no joint in line with the next one's, cut aslant
    like it; some rows sealed by a gutter."""
    k = f.k
    if k.far:
        return
    d, e, last = d0, (1 if d1 > d0 else -1), None
    while (d1 - d) * e > 2:
        h = r.uniform(*rows)
        h = abs(d1 - d) if abs(d1 - d) - h < rows[0] * .7 else h
        x = -500 - r.uniform(0, run[0])
        while x < 470:
            l = r.uniform(*run)
            m = r.choice([q for q in mats if q != last])
            last = m
            if m != f.top:
                p = cut(path, max(x, -479), min(x + l, 479))
                if len(p) > 1:
                    q = ribbon(p, d, d + h * e)
                    f.lay(q, m, 1)
            x += l
        d += h * e


def door(k, f, cx, cy, w, d, r, leaves=4, way=0, sill=(True, True)):
    """A hangar shut by a blast door, flush with the strake: a pit two metres deep, a heavy frame round it, leaves of armour in
    it, hinges as thick as a man is high, stripes on its sills. way: 0 its leaves part along x, 1 along y."""
    z, c = f.z, min(w, d) * .11
    big = w * d > 12000
    b = 6.4 if big else 4.6
    F, I = soft(cx, cy, w + 2 * b, d + 2 * b, c + b * .6, 1), soft(cx, cy, w, d, c, 1)
    m = 13 if big else 9
    f.keep(cx - w / 2 - b - m, cx + w / 2 + b + m, cy - d / 2 - b - m, cy + d / 2 + b + m)
    # Paint: a field, a line round it, its sills.
    f.lay(soft(cx, cy, w + 2 * b + 2 * m - 2, d + 2 * b + 2 * m - 2, c + b * .6 + m * .6, 1), TRIM, 1)
    f.lay(soft(cx, cy, w + 2 * b + 9, d + 2 * b + 9, c + b * .6 + 2.7, 1), SHELL, 1)
    f.lay(soft(cx, cy, w + 2 * b + 6.4, d + 2 * b + 6.4, c + b * .6 + 2, 1), MACHINE, 1 if big else 0)
    if k.far:
        f.lay(soft(cx, cy, w + 2 * b + 3, d + 2 * b + 3, c + b * .6, 1), SHELL, 2)
        f.lay(I, PLATES, 2)
        return
    with k.heap("cut"):
        k.loft([(F, z - 3.8), (F, z + 60)], TRIM, TRIM, ROOF)
    with laid(k):
        n = len(F)
        rings = [(0.0, z - 3.8), (0.0, z + .9), (1.3, z + 2.1), (b * .62, z + 2.1), (b, z - .4), (b, z - 3.8)]
        # (Inward, to the left of an outline that goes round from right to left.)
        sweep(k, offs(F, .04, True), rings, [PLATES, SHELL, STONE, PLATES, TRIM, None], True)
        # The leaves.
        t = z - 3.4
        g = 2.4 if big else 1.8
        L, W = (w, d) if way == 0 else (d, w)
        for i in range(leaves):
            a, e = -L / 2 + L * i / leaves + g / 2, -L / 2 + L * (i + 1) / leaves - g / 2
            a, e = a + (.2 if i == 0 else 0), e - (.2 if i == leaves - 1 else 0)
            p = [(a, -W / 2 + .3), (e, -W / 2 + .3), (e, W / 2 - .3), (a, W / 2 - .3)]
            if i == 0:
                p = [(a + c, p[0][1]), p[1], p[2], (a + c, p[3][1]), (a, W / 2 - .3 - c), (a, -W / 2 + .3 + c)]
            elif i == leaves - 1:
                p = [p[0], (e - c, p[1][1]), (e, -W / 2 + .3 + c), (e, W / 2 - .3 - c), (e - c, p[2][1]), p[3]]
            if way:
                p = [(-y, x) for x, y in p]
            p = [(cx + x, cy + y) for x, y in p]
            mat = (MACHINE, TRIM)[(i + leaves // 2) % 2 if leaves > 2 else 0]
            k.loft([(p, t - .05), (p, t + 1.0), (grown(p, -1.3), t + 2.2)], [TRIM, SHELL if i in (0, leaves - 1) else STONE], mat, TRIM)
            if not k.near:
                less(k, -2)
                continue
            less(k, -2, -1)
            # (Its top in rows, cut beside the ribs that lie on it: a corner under one would darken it all.)
            q = grown(p, -1.3)
            m = 5 if big else 3
            cuts = [lerp(-W / 2 + 7, W / 2 - 7, (j + .5) / m) + e * 1.3 for j in range(m) for e in (-1, 1)]
            rows_(k, q, cuts, 0 if way else 1, (cx, cy), t + 2.2, mat)
    if k.near:
        fittings(k, f, cx, cy, w, d, b, c, r, leaves, way, big, sill)


def rows_(k, o, cuts, axis, c, z, mat):
    """A level convex outline cut in strips across one axis."""
    rest = [(q[axis] - c[axis], q[1 - axis]) for q in o]
    v, f = [], []

    def half(p, h, keep):
        out = []
        for a, b in zip(p, p[1:] + p[:1]):
            if (a[0] - h) * keep >= 0:
                out.append(a)
            if (a[0] - h) * (b[0] - h) < 0:
                out.append((h, lerp(a[1], b[1], (h - a[0]) / (b[0] - a[0]))))
        return out
    for h in [*cuts, None]:
        p = rest if h is None else half(rest, h, -1)
        rest = rest if h is None else half(rest, h, 1)
        if len(p) > 2:
            q = [(u + c[axis], w) if axis == 0 else (w, u + c[axis]) for u, w in p]
            f.append((tuple(range(len(v), len(v) + len(q))), mat, 0, None))
            v += [(*w, z) for w in ccw(q)]
    k.put(v, f)
    k.heaps[k.into][-1].f = f


def fittings(k, f, cx, cy, w, d, b, c, r, leaves, way, big, sill):
    """What makes a door of it: hinges, bolts across the joints, ribs, lamps, stripes."""
    z = f.z
    with laid(k), k.at(cx, cy, 0, PI / 2 if way else 0):
        L, W = (w, d) if way == 0 else (d, w)
        t = z - 1.2
        # Hinges along the two sides the leaves go back to... and the ribs that run from them.
        n = max(3, round((W - 2 * c) / (17 if big else 13)))
        for e in (-1, 1):
            for i in range(n):
                y = lerp(-W / 2 + c + 3, W / 2 - c - 3, i / (n - 1))
                k.pipe([(e * (L / 2 + .6), y - 3.0, z + 1.2), (e * (L / 2 + .6), y + 3.0, z + 1.2)], 1.9, 7, STONE)
                k.box(*sorted((e * (L / 2 + 1), e * (L / 2 - (12 if big else 8)))), y - 1.8, y + 1.8, t - .1, z + .8, SHELL, SHELL)
                less(k, 0)
        # Bolts over each joint.
        for j in range(1, leaves):
            x = -L / 2 + L * j / leaves
            m = 5 if big else 3
            u = .8 if W < 60 else 1.0
            for i in range(m - 1):
                # (Between two ribs and not midway: a corner of the leaf under one would darken it all.)
                y = lerp(-W / 2 + 7, W / 2 - 7, (i + .5 + (.30 if i % 2 else .70)) / m)
                k.box(x - 4.2, x + 4.2, y - 1.4 * u, y + 1.4 * u, t - 1, t + 1.1, STONE, STONE)
                less(k, 0)
                k.box(x - 1.3, x + 1.3, y - 1.9 * u, y + 1.9 * u, t - 1, t + 1.6, SHELL, SHELL)
                less(k, 0)
        # Ribs of the leaves.
        for j in range(leaves):
            x0, x1 = -L / 2 + L * j / leaves + 3.4, -L / 2 + L * (j + 1) / leaves - 3.4
            if j in (0, leaves - 1):
                x0, x1 = x0 + (c + 5 if j == 0 else 0), x1 - (c + 5 if j else 0)
            m = 5 if big else 3
            for i in range(m):
                y = lerp(-W / 2 + 7, W / 2 - 7, (i + .5) / m)
                k.box(x0, x1, y - .55, y + .55, t, t + .6, STONE)
                less(k, 0)
    with laid(k):
        # Lamps at the corners, on the frame.
        F = soft(cx, cy, w + b, d + b, c + b * .3, 1)
        for x, y in F:
            stand(k, x - .7, x + .7, y - .7, y + .7, z + 2.0, z + 3.4, ENGINE, TRIM)
        glow(k, offs(soft(cx, cy, w + 2 * b, d + 2 * b, c + b * .6, 1), -.9, True), .6, z, LAMP, True)
    # Stripes on its sills, bars instead of a number.
    for e, on in zip((-1, 1), sill):
        if not on:
            continue
        y0 = cy + e * (d / 2 + b + 5.2)
        y1 = y0 + e * (7 if big else 4.4)
        n = max(4, round(w * .8 / (5.0 if big else 4.0)))
        q = w * .8 / n
        for i in range(n):
            x = cx - w * .4 + q * i
            f.lay(ccw([(x, y0), (x + q * .5, y0), (x + q * .5 + abs(y1 - y0) * .5, y1), (x + abs(y1 - y0) * .5, y1)]), SHELL)


def ccw(o):
    a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(o, o[1:] + o[:1]))
    return o if a > 0 else o[::-1]


def chevrons(f, x, y, turn, n, w, pitch, mat=SHELL, t=2.6, lod=0):
    """Paint: arrow heads one behind another, that point along `turn`."""
    c, s = math.cos(turn), math.sin(turn)
    for i in range(n):
        o = [(i * pitch, 0), (i * pitch - w / 2, w / 2), (i * pitch - w / 2 - t, w / 2), (i * pitch - t * 0 - t, 0), (i * pitch - w / 2 - t, -w / 2), (i * pitch - w / 2, -w / 2)]
        f.lay(ccw([(x + a * c - b * s, y + a * s + b * c) for a, b in o]), mat, lod)


def deflector(k, a, b, z, h=7.0, face=MACHINE):
    """A wall that leans back and throws the blast up; it looks to the right of a to b. Ribs on its face, stripes at its foot;
    behind, the struts that hold it, a walk along its head, lamps."""
    path = [a, b]
    with laid(k):
        sweep(k, path, [(-h * .10, z - SUNK), (h * .42, z - SUNK), (h * .92, z + h - .6), (h * .92, z + h), (h * .72, z + h), (h * .56, z + h * .8), (-h * .10, z + .7)], [None, TRIM, SHELL, SHELL, SHELL, face, STONE], ends=TRIM)
        if not k.near:
            return
        l = math.dist(a, b)
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        n = max(2, round(l / 8))
        with k.at(a[0], a[1], z, t):
            for i in range(n + 1):
                x = lerp(.8, l - .8, i / n)
                # A strut: a long foot, a post, a brace; between two of them, now and then a plate or a lamp.
                k.bar((x, h * 1.75, .3), (x, h * .72, h * .74), .5, .7, SHELL if i % 3 == 0 else STONE)
                less(k, 0, 1)
                k.box(x - .5, x + .5, h * .4, h * 1.95, -SUNK, .55, STONE)
                less(k, 0)
                k.bar((x, -h * .06, h * .12), (x, h * .55, h * .80), .7, .8, STONE)
                less(k, 0, 1)
                if i < n:
                    m = x + l / n / 2
                    if i % 3 == 1:
                        k.box(m - 1.2, m + 1.2, h * .86, h * .99, h * .62, h * .70, ENGINE)
                    elif i % 3 == 0:
                        k.box(m - 2.4, m + 2.4, h * .62, h * .84, h * .20, h * .55, STONE)
                    k.box(m - 1.8, m + 1.8, -h * .10 - .12, -h * .02, .02, .84, SHELL)
                    less(k, 0)
            k.box(.6, l - .6, h * .94, h * 1.14, h * .80, h * .83, TRIM, DECK)
            k.box(.6, l - .6, h * 1.13, h * 1.145, h * .97, h * .99, SHELL)


def around(k, o, r):
    """The walls one sees from the streets: blades on edge from the abyss to the strakes, storeys behind them, pipes, lines of
    light, and in the belt the mouths of the side hangars."""
    if k.far:
        return
    belt = grown(o, 9)
    n = len(o)
    with laid(k):
        # All the way round: light under the belt's brow, mains, a walk with its rail on its back.
        sweep(k, belt[::-1], [(-.05, 41.6), (.5, 41.6), (.5, 42.3), (-.05, 42.3)], [None, LAMP, None, None], True)
        for h, q in ((-3, 1.3), (-7.5, .9)):
            sweep(k, o[::-1], [(-.2, h), (q * 2, h), (q * 2, h + q * 2), (-.2, h + q * 2)], [TRIM, STONE, STONE, None], True)
        rail(k, grown(o, 8.4)[::-1], 46.0, True)
        for i in range(n):
            a, b = o[i], o[(i + 1) % n]
            l = math.dist(a, b)
            turn = math.atan2(b[1] - a[1], b[0] - a[0])
            if l < 24:
                continue
            c, e = belt[i], belt[(i + 1) % n]
            wide = math.dist(c, e)
            # The mouths, and what is between them.
            m = max(1, round(wide / 150)) if wide > 70 else 0
            busy = []
            for j in range(m):
                x = wide * (j + .5 + r.uniform(-.12, .12)) / m
                w = r.choice((44, 58, 72)) if wide > 110 else 40
                busy.append((x - w / 2 - 6, x + w / 2 + 6))
                with k.wall(c, e):
                    gate(k, x, w, 13.5, 24, r)
            with k.wall(c, e):
                x = 3.0
                while x < wide - 6:
                    w = r.uniform(9, 22) * k.by(1, 1.8, 1)
                    hit = next((q for q in busy if x < q[1] and x + w > q[0]), None)
                    if hit:
                        if hit[0] - x > 5:
                            w = hit[0] - x
                        else:
                            x = hit[1]
                            continue
                    w = min(w, wide - 3 - x)
                    what = r.random()
                    if what < .40:
                        for q in range(3 if k.near else 1):
                            panel(k, x + .5, x + w - .5, 13 + 9 * q, 19.6 + 9 * q if k.near else 38, 1.0 + .5 * ((q + int(x)) % 2), BANDS if (q + int(x)) % 3 else PIERS, ROOF)
                    elif what < .75:
                        panel(k, x + .5, x + w - .5, 13, 39, r.uniform(.8, 2.2), r.choice((PLATES, STONE, PLATES, MACHINE)), ROOF)
                        if k.near:
                            panel(k, x + 1.5, x + w - 1.5, 24, 25, 3.0, SHELL)
                    elif k.near:
                        for q in range(int(w / 3.2)):
                            panel(k, x + 1 + 3.2 * q, x + 2.1 + 3.2 * q, 12.4, 40, 1.8, TRIM)
                    x += w
            # The blades, by twos and threes, unlike in thickness.
            where, u = [], 6.0
            while u < l - 5:
                where.append(u)
                u += k.by(r.choice((9, 26, 26, 38)), r.choice((40, 60)), 0)
            for j, t in enumerate(where):
                x, y = a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l
                h, edge = r.choice((.8, 1.0, 1.7)) * k.by(1, 1.5, 1), SHELL if r.random() < .16 else r.choice((STONE, STONE, PLATES, TRIM))
                with k.at(x, y, 0, turn - PI / 2):
                    if any(q0 - 1 < t + (wide - l) / 2 < q1 + 1 for q0, q1 in busy):
                        # (Under a mouth it stops, and bears its sill.)
                        tole(k, [(-9, -100), (-3, -100), (12, 2), (12, 9), (-3, 9), (-3, -14), (-9, -20)], -h, h, PLATES, edge)
                    else:
                        top = r.choice((62, 70, 77))
                        tole(k, [(-9, -100), (-2, -100), (11.6, -6), (11.6, top - 14), (5, top), (-3, top), (-3, -14), (-9, -20)], -h, h, r.choice((PLATES, STONE, PLATES)), edge)
            # Storeys: over the belt, windows behind their galleries, up to the lip; under it, down into the dark.
            with k.wall(a, b):
                for z0, z1, out in ((48.5, 54.5, 1.0), (57, 63, 1.4), (66, 73, .6), (-34, -27, -8)) if k.near else ((49.5, 62, 1.2),):
                    if k.near and z0 > 0:
                        panel(k, 1, l - 1, z1 + .7, z1 + 1.5, 3.0, TRIM, DECK, 2)
                    x = 3.0
                    while x < l - 8:
                        w = min(r.uniform(10, 34) * k.by(1, 2, 1), l - 3 - x)
                        what = r.random()
                        if what < .80:
                            panel(k, x, x + w - 1.6, z0, z1, out, r.choice((BANDS, BANDS, BANDS, PIERS, STONE)) if z0 > 0 else r.choice((BANDS, PIERS)), ROOF, 2.6 if z0 > 0 else 10.6)
                        x += w


def gate(k, x, w, y, h, r):
    """On a wall: a hangar's mouth, shut by a ribbed door; its hood, its cheeks, its sill out over the street."""
    a, b, c = x - w / 2, x + w / 2, h * .2
    panel(k, a, b, y, y + h, .3, PLATES)
    if not k.near:
        panel(k, a - 3, b + 3, y + h, y + h + 2.6, 5, SHELL)
        panel(k, a - 3, b + 3, y - 3, y, 6.6, STONE, DECK)
        return
    # The door: leaves with ribs, a band of stripes at its foot, two lines of light.
    n = max(3, round(w / 11))
    for i in range(n):
        u, v = lerp(a, b, i / n) + .3, lerp(a, b, (i + 1) / n) - .3
        panel(k, u, v, y + .3, y + h - .4, .9 + .4 * (i % 2), (MACHINE, PLATES)[i % 2])
        for q in (.24, .5, .76):
            panel(k, u + .4, v - .4, y + h * q, y + h * q + 1.0, 2.0, STONE)
    m = max(4, round(w / 4))
    for i in range(m):
        u = lerp(a + 1, b - 4, i / (m - 1))
        k.plate([(u, y + .5), (u + 1.6, y + .5), (u + 3.2, y + 3.4), (u + 1.6, y + 3.4)], 1.2, 1.55, SHELL, SHELL)
        less(k, -1)
    # Cheeks cut at 45 degrees, hood, sill.
    for e in (-1, 1):
        q = a if e < 0 else b
        k.plate(ccw([(q, y - .5), (q + e * 3.6, y - .5), (q + e * 3.6, y + h - 2), (q + e * .6, y + h + 2.6), (q - e * c, y + h + 2.6), (q - e * c, y + h), (q, y + h - c)]), -.05, 4.0, PLATES, STONE)
        less(k, -1)
        panel(k, *sorted((q + e * .9, q + e * 1.7)), y + 2, y + h - 4, 4.4, ENGINE)
    panel(k, a + c, b - c, y + h, y + h + 2.6, 4.8, SHELL)
    panel(k, a + c + 1, b - c - 1, y + h - .5, y + h, 4.4, ENGINE)
    panel(k, a - 3.6, b + 3.6, y - 3.4, y - .5, 8.6, STONE, DECK)
    panel(k, a - 3.6, b + 3.6, y - 2.4, y - 1.4, 9.0, SHELL)


def mains(k, path, z, q, mat, drop=0.0):
    """A main along a trench, ending over the edge and down into the dark."""
    if k.far:
        return
    p = [(x, y, z) for x, y in path]
    n = k.by(7, 4, 3)
    if drop and k.near:
        # (The fall is a pipe of its own: a smooth elbow would shine the wrong way.)
        for i, e in ((0, -1), (-1, 1)):
            x, y = e * (461 if abs(p[i][1]) > 80 else 463), p[i][1]
            p[i] = (x, y, z)
            k.pipe([(x, y, z + q * 1.3), (x, y, z - drop)], q * 1.15, n, mat)
    k.pipe(p, q, n, mat)


def cover(k, path, x0, x1, w, z, r, mat=ROOF):
    """Armour slid over a trench: a piece of it shut, thick, chamfered, louvres down its middle."""
    p = cut(path, x0, x1)
    if len(p) < 2:
        return
    if k.far:
        return sweep(k, p, [(-w - 3, z), (w + 3, z), (w * .8, z + 3.2), (-w * .8, z + 3.2)], [None, STONE, mat, STONE])
    sweep(k, p, [(-w - 3, z + .4), (-w - 3, z - 3), (w + 3, z - 3), (w + 3, z + .4), (w * .8, z + 3.2), (-w * .8, z + 3.2)], [SHELL, TRIM, SHELL, STONE, mat, STONE], ends=PLATES)
    if k.near:
        for x, y, t in along(p, 5.0, 4.0)[:-1]:
            with k.at(x, y, z + 3.2, t):
                k.box(-1.5, 1.5, -w * .5, w * .5, -SUNK, .9, MACHINE, TRIM)
                less(k, 0)


def trenches(k, r):
    """What runs in the three of them: rails, mains, walks, lamps; pieces of armour slid over them, gantries astride."""
    lanes = ((SOUTH, WS, (88.0, 91.0)), (MIDDLE, WM, (88.0, 95.0)), (NORTH, WN, (95.0, 85.0)))
    for i, (whole, w, (hl, hr)) in enumerate(lanes if not k.far else ()):
        path = cut(whole, -449, 449)
        wall = w + 4  # (the strakes stand back under their lips)
        if i != 1:
            tracks = (-5.6, 5.6) if i == 0 else (0,)
            with laid(k):
                for c in tracks:
                    for e in (-1.8, 1.8):
                        hedge(k, offs(path, c + e), .7, PIT + .3, PIT + 1.0, STONE)
                    if k.near and c == tracks[0]:
                        # The fires under the gratings.
                        for x, y, t in along(path, 58.0, 20.0):
                            with k.at(x, y, PIT, t):
                                stand(k, -3.4, 3.4, -1.6, 1.6, 0, .5, TRIM, LAMP) if len(tracks) > 1 else stand(k, -3, 3, 5, 8, 0, .5, TRIM, LAMP)
                    if k.near:
                        for x, y, t in along(path, 7.0, 3.0):
                            with k.at(x, y, PIT, t):
                                k.box(-.9, .9, c - 3, c + 3, -SUNK, .3, TRIM, MACHINE)
                                less(k, 0)
        with laid(k):
            for e in (-1, 1):
                # Mains up the walls, on brackets.
                rows = ((19.0, 1.6, STONE), (24.0, 2.1, (SHELL, HULL, STONE)[i] if e > 0 else STONE), (14.6, .9, SHELL), (29.0, 1.3, STONE), (9.5, 1.7, STONE))
                for h, q, m in rows if k.near else rows[:2]:
                    mains(k, offs(path, e * (wall - q - .8)), PIT + h, q, m, 60 if h > 8 else 0)
                if k.near:
                    for x, y, t in along(offs(path, e * wall), 18.0, 6.0):
                        with k.at(x, y, PIT, t - PI / 2 if e > 0 else t + PI / 2):
                            tole(k, [(-.3, 6), (5.0, 11), (5.0, 12), (1.2, 32), (-.3, 33)], -.35, .35, TRIM)
                            # (Down there the light is warm: slots of it between the brackets.)
                            k.box(-.1, .35, 5.6, 12.4, 1.6, 6.4, LAMP)
                            less(k, 2)
                # A line of light at their foot, a walk under the lip of the strake.
                glow(k, offs(path, e * (wall - .9)), 1.3, PIT + .3, LAMP)
                if k.near:
                    hedge(k, offs(path, e * (wall - 1.4)), 2.8, PIT + 34.8, PIT + 35.2, TRIM, DECK)
                    hedge(k, offs(path, e * (wall - 2.7)), .12, PIT + 36.2, PIT + 36.35, SHELL)
    # The middle one carries the trains: a road on legs, a hood of glass over the station.
    path = cut(MIDDLE, -479, 479)
    if k.far:
        with laid(k):
            sweep(k, path, [(-9, 75), (9, 75), (9, 79.6), (-9, 79.6)], [None, SHELL, DECK, SHELL])
            for whole, w in ((SOUTH, WS), (NORTH, WN)):
                for e in (-1, 1):
                    hedge(k, offs(cut(whole, -449, 449), e * (w - 4)), 5, PIT + 10, PIT + 14, STONE)
    with laid(k):
        if not k.far:
            sweep(k, path, [(-9, 77.4), (-6, 74), (6, 74), (9, 77.4), (9, 79.6), (8, 79.6), (8, 78), (-8, 78), (-8, 79.6), (-9, 79.6)], [PLATES, TRIM, PLATES, SHELL, SHELL, None, DECK, None, SHELL, SHELL], ends=STONE)
        for c in (-4, 4) if not k.far else ():
            hedge(k, offs(path, c), 1.5, 78, 79.1, STONE)
        for x, y, t in along(path, k.by(32, 64, 1), 14) if not k.far else ():
            with k.at(x, y, 0, t):
                k.loft([(square(0, 0, 9, 13), PIT - SUNK), (square(0, 0, 3.4, 9), 74.4)], STONE, STONE)
                less(k, -1, -2)
                if k.near:
                    for e in (-1, 1):
                        k.box(-.15, .15, e * 8.5 - .15, e * 8.5 + .15, 79.5, 84, TRIM)
                        k.box(-.9, .9, e * 7.4 - 1.0, e * 7.4 + 1.0, 84, 84.4, ENGINE)
        # Armour over them, here and there.
        cover(k, SOUTH, -330, -262, WS, 91.4, r)
        cover(k, SOUTH, -112, 30, WS, 91.4, r, PLATES)
        cover(k, SOUTH, 218, 250, WS, 92.4, r)
        cover(k, NORTH, -300, -140, WN, 95.4, r, PLATES)
        cover(k, NORTH, 20, 66, WN, 95.4, r)
        cover(k, MIDDLE, -262, -226, WM, 95.4, r)


def ports_edges(k, floors):
    """Rails, lamps along the lips."""
    if not k.near:
        return
    with laid(k):
        for f in floors:
            rail(k, offs(f.o, 2.2, True), f.z, True)
            glow(k, offs(f.o, 3.4, True), .5, f.z, LAMP, True)


def battery(k, f, x0, x1, y0, y1, r, flares=0, rows=2):
    """Low, at the edge: a plinth, drums that breathe out what the hangars below cannot keep, banks of louvres, flares."""
    z = f.z
    if not f.free(x0, x1, y0, y1):
        return
    f.keep(x0, x1, y0, y1)
    f.lay(rect(x0 - 1, x1 + 1, y0 - 1, y1 + 1), TRIM, 1)
    if k.far:
        with laid(k):
            k.box(x0, x1, y0, y1, z - SUNK, z + 6, PLATES, ROOF)
            less(k, 0)
        return
    c = min(x1 - x0, y1 - y0) * .16
    with laid(k):
        o = chamfered(x0, x1, y0, y1, c)
        k.loft([(o, z - SUNK), (o, z + 1.8), (grown(o, -1.6), z + 3.2)], [PLATES, SHELL], ROOF)
        less(k, -2)
        t = z + 3.2
        q = (y1 - y0 - 5) / rows / 2
        n = max(1, int((x1 - x0 - 2 * c) / (q * 2.15)))
        for j in range(rows):
            y = y0 + 2.5 + q * (2 * j + 1)
            for i in range(n):
                x = lerp(x0 + c + q, x1 - c - q, i / max(1, n - 1)) if n > 1 else (x0 + x1) / 2
                if (i + j * 2) % 5 == 3 and k.near:
                    for m in range(5):
                        with k.at(x - q * .8 + q * 1.6 * m / 4, y, t):
                            tole(k, [(-.3, -SUNK), (.5, -SUNK), (2.2, 3.0), (1.6, 3.0)], -q * .85, q * .85, STONE, STONE, STONE)
                            less(k, 2)
                else:
                    k.lathe([(q * .94, t - SUNK), (q * .94, t + q * .3), (q * .80, t + q * .62), (q * .66, t + q * .62), (q * .60, t + .2)], k.by(10, 6, 4), [TRIM, STONE, SHELL, TRIM], (x, y), top=MACHINE, flags=(0,))
                    less(k, -2)
                    if k.near:
                        k.box(x - q * .62, x + q * .62, y - .35, y + .35, t + q * .4, t + q * .5, TRIM)
        for i in range(flares):
            x = lerp(x0 + 4, x1 - 4, (i + .5) / flares)
            flare(k, x, y1 + 5 if y1 < 0 else y0 - 5, z, r.uniform(26, 38), r)


def beacon(k, x, y, z, q=1.0):
    """A red point: a flat cap of fire (what looks up burns red)."""
    k.loft([(ring(x, y, q, 5), z), ([(x, y)], z + q * .75)], LAMP)


def flare(k, x, y, z, h, r):
    """Where the gas of the holds is burnt: a thin stack in its three stays."""
    if k.far:
        return
    k.lathe([(2.4, z - SUNK), (1.5, z + 5), (.95, z + h * .8), (1.5, z + h * .86), (1.5, z + h), (1.1, z + h), (.8, z + h - 1.5)], k.by(8, 5, 4), [STONE, STONE, SHELL, TRIM, TRIM, TRIM], (x, y), top=LAMP, flags=(0,))
    less(k, -2)
    beacon(k, x, y, z + h, 1.3)
    if k.near:
        for i in range(3):
            a = TAU * i / 3 + .5
            k.bar((x + 7 * math.cos(a), y + 7 * math.sin(a), z), (x + math.cos(a), y + math.sin(a), z + h * .7), .35, .35, TRIM)
            less(k, 0, 1)


YC = -4.0  # the line the terminal stands on
# The plates it is made of, on edge: (x, z). The keel climbs out of the floor and never stops: its crest is the tower's front.
KEEL = [(-352, 84), (440, 84), (440, 100), (424, 112), (350, 112), (334, 128), (262, 128), (250, 140), (190, 140), (150, 133), (-344, 90)]
WING = [(-236, 84), (420, 84), (420, 96), (404, 106), (346, 106), (332, 118), (160, 118), (140, 114.5), (-228, 90)]
HALL = [(-96, 84), (300, 84), (300, 100), (288, 107), (110, 107), (90, 104.5), (-88, 90)]
CORE = [(150, 120), (278, 120), (274, 160), (264, 214), (252, 268), (225.5, 268), (221, 250), (212, 214), (202, 182), (190, 157), (176, 142), (158, 134)]
FLANK = [(176, 120), (288, 120), (284, 158), (272, 206), (262, 240), (226, 240), (218, 212), (208, 182), (196, 158), (184, 144)]
CHEEK = [(196, 110), (300, 110), (294, 150), (282, 192), (228, 192), (218, 168), (206, 146)]


def crest(prof, x):
    """How high a profile is at x."""
    best = -1e9
    for a, b in zip(prof, prof[1:] + prof[:1]):
        if min(a[0], b[0]) <= x <= max(a[0], b[0]) and a[0] != b[0]:
            best = max(best, lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])))
    return best


def slab(k, prof, y0, y1, side, top, special=()):
    """A plate on edge; special: other matters for some of its narrow sides, by their number."""
    tole(k, prof, y0, y1, side, STONE, top, TRIM)
    s = k.heaps[k.into][-1]
    if special and s.f[0][0][0] == 0:
        s.f = [(c, special.get(i - 2, m), g, uv) for i, (c, m, g, uv) in enumerate(s.f)]


def bank(k, prof, y, face, x0, x1, low, r, glass=6.0, step=9.0, out=2.6):
    """The side of a plate over the roof beside it (low: how high that is at x): a ribbon of glass that climbs with its crest,
    blades across it, an ochre brow with a line of light under it."""
    if k.far:
        return
    pts = sorted({x0, x1} | {x for x, z in prof if x0 < x < x1 and z > low(x) + 1})
    line_ = [(x, y, crest(prof, x)) for x in pts]
    out_ = 1 if face > 0 else -1
    order = lambda q: q if face > 0 else [(-d, z) for d, z in q]
    sweep(k, line_, order([(-.1, -2.4 - glass), (1.0, -2.4 - glass), (1.0, -2.4), (-.1, -2.4)]), [TRIM, BANDS, None, None])
    sweep(k, line_, order([(-.8, -2.2), (1.9, -2.2), (2.6, -.6), (1.6, 1.0), (-.8, 1.0)]), [TRIM, SHELL, SHELL, SHELL, STONE], ends=SHELL)
    if not k.near:
        return
    sweep(k, line_, order([(1.0, -2.7), (1.7, -2.7), (1.7, -2.2), (1.0, -2.2)]), [ENGINE, ENGINE, None, None])
    n = int((x1 - x0) / step)
    for i in range(n + 1):
        x = lerp(x0 + 1, x1 - 1, i / max(1, n))
        h, z = crest(prof, x) - 2.3, low(x)
        if h - z > 3:
            with k.at(x, y, 0, PI / 2 if face > 0 else -PI / 2):
                tole(k, [(-.1, z - SUNK), (out + 1.4, z - SUNK), (1.6, h), (-.1, h)], -.4, .4, STONE if i % 4 else SHELL, STONE)
                less(k, 2)


def terminal(k, f, r):
    """The prow on edge: a keel, two wings lower than it, two halls lower than those, all climbing the one way."""
    y = YC
    if k.far:
        with k.heap("body"):
            tole(k, [KEEL[i] for i in (0, 1, 3, 5, 9, 10)], y - 17, y + 17, STONE, STONE, HULL, TRIM)
            tole(k, [WING[i] for i in (0, 1, 3, 6, 8)], y - 34, y + 34, PLATES, STONE, ROOF, TRIM)
            tole(k, [HALL[i] for i in (0, 1, 3, 4, 6)], y - 52, y + 50, BANDS, STONE, ROOF, TRIM)
        f.keep(-352, 440, y - 56, y + 54)
        return
    with k.heap("body"):
        slab(k, KEEL, y - 17, y + 17, PLATES, HULL)
        slab(k, WING, y - 34, y + 34, PLATES, ROOF)
        slab(k, HALL, y - 52, y + 50, PLATES, ROOF)
    f.keep(-372, 446, y - 40, y + 40)
    f.keep(-110, 306, y - 66, y + 64)
    floor_, wing, hall = (lambda x: 88.0), (lambda x: max(88.0, crest(WING, x))), (lambda x: max(88.0, crest(HALL, x)))
    with laid(k):
        for e in (-1, 1):
            bank(k, KEEL, y + e * 17, e, -300, 158, wing, r, 5.0)
            bank(k, KEEL, y + e * 17, e, 288, 432, wing, r, 4.0)
            bank(k, WING, y + e * 34, e, -190, 418, hall, r, 5.0, 10.0)
            # The halls: glass from the floor up, a canopy, posts, doors.
            w = 52 if e < 0 else 50
            bank(k, HALL, y + e * w, e, -60, 298, lambda x: 93.4, r, 4.0, 12.0, 1.6)
            q = [(-70, y + e * w), (300, y + e * w)]
            order = lambda s: s if e > 0 else [(-d, z) for d, z in s]
            sweep(k, q, order([(-.1, 88.2), (.5, 88.2), (.5, 92.4), (-.1, 92.4)]), [None, BANDS, None, None])
            sweep(k, q, order([(-.1, 92.4), (9, 93.6), (9, 94.6), (-.1, 93.6)]), [TRIM, SHELL, STONE, None], ends=SHELL)
            if k.near:
                sweep(k, q, order([(7.6, 92.9), (8.4, 92.9), (8.4, 93.5), (7.6, 93.5)]), [LAMP, LAMP, None, LAMP])
                for i in range(32):
                    x = lerp(-64, 296, i / 31)
                    k.bar((x, y + e * (w + 8), 88 - SUNK), (x, y + e * (w + 3.6), 93.2), .6, .6, STONE)
                    less(k, 0, 1)
                for x in (-40, 20, 84, 150, 214, 270):
                    with k.wall((x, y + e * w), (x + (1 if e < 0 else -1), y + e * w)):
                        panel(k, -5, 5, 88.2, 92.2, .9, LAMP)
                        panel(k, -6, -5, 88, 93, 2.2, SHELL)
                        panel(k, 5, 6, 88, 93, 2.2, SHELL)
        on_the_crest(k, r)
        roofs(k, r)


def on_the_crest(k, r):
    """The keel's back: the road of light that says where the port is, from the floor to the head of the tower."""
    y = YC
    way = [(-338, y, 90.4), (150, y, 133.1)]
    for e in (-1, 1):
        sweep(k, way, [(e * 11 - .9, 0), (e * 11 + .9, 0), (e * 11 + .9, .5), (e * 11 - .9, .5)], [None, STONE, STONE, STONE], ends=STONE)
        sweep(k, way, [(e * 14.2 - 1.9, 0), (e * 14.2 + 1.9, 0), (e * 14.2 + 1.9, .25), (e * 14.2 - 1.9, .25)], [None, SHELL, SHELL, SHELL])
        if k.near:
            sweep(k, way, [(e * 9.4 - .35, 0), (e * 9.4 + .35, 0), (e * 9.4, .6)], [None, ENGINE, ENGINE])
    if not k.near:
        return
    a = math.atan2(133 - 90, 494)
    with k.frame(Matrix.Translation((-344, y, 90)) @ Matrix.Rotation(-a, 4, "Y")):
        for i in range(15):
            x = 26 + 31 * i
            o = ccw([(x + 7, 0), (x, 7), (x - 3.4, 7), (x + 3.6, 0), (x - 3.4, -7), (x, -7)])
            k.plate(o, -.05, .22, SHELL, SHELL)
            less(k, -1)


def roofs(k, r):
    """What stands on the terminal's lower roofs: lanterns of glass, plant, in rows that climb."""
    y = YC
    for e in (-1, 1):
        c = y + e * 25.5
        for i in range(k.by(16, 6, 0)):
            x = lerp(-160, 128, i / k.by(15, 5, 1))
            z = crest(WING, x)
            with k.at(x, c, z, 0):
                if i % 4 == 3:
                    k.box(-5, 5, -4, 4, -1.2, 3.4, MACHINE, ROOF)
                    drum(k, 0, 0, 3.4, 2.6, 1.4)
                else:
                    tole(k, [(-7, -1.2), (7, -.1), (7, 2.6), (-3, 2.6)], -4.4, 4.4, STONE, BANDS, BANDS)
        for i in range(k.by(9, 4, 0)):
            x = lerp(176, 392, i / k.by(8, 3, 1))
            if 318 < x < 352:
                continue
            z = crest(WING, x)
            stand(k, x - 7, x + 5, c - 5, c + 5, z, z + (3.2, 5.4, 4.0)[i % 3], (MACHINE, STONE, PIERS)[i % 3], ROOF)
            if k.near:
                drum(k, x - 1, c, z + (3.2, 5.4, 4.0)[i % 3], 3.0, 1.6)
        for i in range(k.by(11, 5, 0)):
            c2 = y + e * 43
            x = lerp(118, 282, i / k.by(10, 4, 1)) if i < 99 else 0
            stand(k, x - 5, x + 5, c2 - 5, c2 + 5, 107, 109.4, BANDS if i % 3 else MACHINE, ROOF if i % 3 else TRIM)


def pair(e, y, a, b):
    """From a to b on the side e of a line."""
    return sorted((y + e * a, y + e * b))


# A control tower is five such plates round a dark heart. half: where each ends across; up: the sides of the core that are its
# crest; low: from what height their flats are clothed; hearts: (x, x, half, z, z).
TOWER = dict(core=CORE, flank=FLANK, cheek=CHEEK, half=(7, 8.2, 16, 17.2, 25), up=range(5, 11), low=(241, 194, 120),
             hearts=((224, 262, 15.6, 112, 232), (214, 280, 24.6, 112, 184)), slot=(223, 190, 238), step=11, calm=(None, (212, 224), (148, 166)))


def plates(k, y, t):
    """The tower, in the rough: the middle plate stands up out of its road, two more lean on it on each side, each shorter."""
    a, b, c, d, e_ = t["half"]
    if k.far:
        with k.heap("body"):
            tole(k, t["core"], y - a, y + a, STONE, HULL, HULL, TRIM)
            tole(k, t["cheek"], y - e_ + 1, y + e_ - 1, PLATES, PLATES, ROOF, TRIM)
        return
    with k.heap("body"):
        slab(k, t["core"], y - a, y + a, STONE, HULL, {i: HULL for i in t["up"]})
        for e in (-1, 1):
            slab(k, t["flank"], *pair(e, y, b, c), PLATES, ROOF, {i: SHELL for i in range(5, 10)})
            slab(k, t["cheek"], *pair(e, y, d, e_), STONE, ROOF)
        for x0, x1, h, z0, z1 in t["hearts"]:
            k.box(x0, x1, y - h, y + h, z0, z1, TRIM, ROOF)


def head_of(prof):
    """The level crest of a plate: from x to x, and its height."""
    z = max(q[1] for q in prof)
    return min(q[0] for q in prof if q[1] == z), max(q[0] for q in prof if q[1] == z), z


def dress(k, y, t, r):
    """Its flats lived in, light up its crest and down its slots, the galleries at the heads of its plates, the watch room."""
    a, b, c, d, e_ = t["half"]
    with laid(k):
        for e in (-1, 1):
            for prof, w, low, rows, mix, still in ((t["core"], a, t["low"][0], (9, 13), (.6, .3, .05, 0, .02), t["calm"][0]), (t["flank"], c, t["low"][1], (9, 13), OFFICES, t["calm"][1]), (t["cheek"], e_, t["low"][2], (9, 13, 17), OFFICES, t["calm"][2])):
                top = head_of(prof)[2] - 1
                for z0, z1 in ((low, still[0]), (still[1], top)) if still else ((low, top),):
                    flat(k, prof, y + e * w, e, z0, z1, r, rows=rows, step=t["step"] * (.75 if w == a else 1), mix=mix, ledge=1.0)
                if still:
                    belt(k, prof, y + e * w, e, *still)
            up = [t["core"][i] for i in (*[t["up"][0] + len(t["up"]) - q for q in range(len(t["up"]))], t["up"][0])]
            if k.near:
                for (xa, za), (xb, zb) in zip(up, up[1:]):
                    k.bar((xa - .3, y + e * (a - 1.4), za), (xb - .3, y + e * (a - 1.4), zb), .7, .9, ENGINE)
                    less(k, 0, 1)
            x, z0, z1 = t["slot"]
            k.box(x, x + 1, *pair(e, y, a + .3, b - .3), z0, z1, LAMP)
        # At the head of each pair of plates a gallery: glass, an ochre brow, a rail.
        for prof, half in ((t["flank"], c), (t["cheek"], e_)):
            x0, x1, top = head_of(prof)
            o = rect(x0 + .3, x1 - .3, y - half + .3, y + half - .3)
            sweep(k, o[::-1], [(-.2, top - 6.2), (.8, top - 6.2), (.8, top - 1.4), (-.2, top - 1.4)], [TRIM, BANDS, None, None], True)
            sweep(k, o[::-1], [(-.6, top - 1.4), (1.3, top - 1.4), (1.3, top + .5), (-.6, top + .5)], [TRIM, SHELL, STONE, STONE], True)
            if k.near:
                rail(k, grown(o, .8)[::-1], top + .5, True)
                for e in (-1, 1):
                    for i in range(3):
                        x = lerp(x0 + 5, x1 - 5, i / 2)
                        stand(k, x - 2, x + 2, *pair(e, y, half - 5.5, half - 1.8), top, top + (3.2, 2.2, 4.0)[i], (MACHINE, STONE, PIERS)[i], ROOF)
        watch(k, *head_of(t["core"]), y, a, r)


def belt(k, prof, y, e, z0, z1):
    """Where the flat of a plate is left calm between two crowded storeys: one pale plate from edge to edge, three strokes of
    ochre aslant on it, a line of lamps under it."""
    (a, b), (d, c) = [(min(q), max(q)) for q in ([p[0] for p in cross_(prof, z)] for z in (z0 + .4, z1 - .4))]
    q = [(a + .4, z0 + .4), (b - .4, z0 + .4), (c - .4, z1 - .4), (d + .4, z1 - .4)]
    turn = (lambda o: o) if e < 0 else (lambda o: [(-u, v) for u, v in o[::-1]])
    with k.wall((0, y), (1, y)) if e < 0 else k.wall((0, y), (-1, y)):
        plank(k, turn(q), 1.3, STONE, ROOF)
        if k.near:
            h, w = z1 - z0, b - a
            for i in range(3):
                x = a + w * .14 + h * .42 * i
                plank(k, turn([(x, z0 + 1.6), (x + h * .2, z0 + 1.6), (x + h * .2 + h * .35, z1 - 1.6), (x + h * .35, z1 - 1.6)]), 1.55, SHELL)
            for i in range(int(w / 5)):
                x = a + 3 + 5 * i
                plank(k, turn([(x, z0 - .5), (x + 1.4, z0 - .5), (x + 1.4, z0 + .1), (x, z0 + .1)]), 1.6, ENGINE)


def watch(k, x0, x1, z, y, half, r):
    """The room it is all for: panes that lean out from sill to brow, all the way round, lit from within; on its roof what turns
    and listens, and the beacon."""
    cx, w, h = (x0 + x1) / 2, x1 - x0, 2 * half + 3.0
    o = soft(cx, y, w, h, 3.2, 1)
    low, high = grown(o, -.9), grown(o, .5)
    if not k.near:
        k.loft([(o, z - 1), (low, z + .8), (grown(o, -.1), z + 5), (high, z + 7.7), (grown(o, 1.0), z + 8.2), (grown(o, .2), z + 9.6)], [STONE, BANDS, LAMP, ENGINE, SHELL], ROOF)
        less(k, -2)
        return k.mast(cx, y, z + 9.6, .8, t_mast(k, z))
    k.loft([(soft(cx, y, w - .6, 2 * half - .2, 2.4, 1), z - 4.2), (o, z - 1.2), (o, z + .4), (grown(o, -.5), z + .8)], [PLATES, SHELL, STONE], ROOF)
    less(k, -2)
    k.loft([(low, z + .7), (grown(o, -.1), z + 5.0), (high, z + 7.7)], [BANDS, LAMP], TRIM)
    less(k, -1, -2)
    n = len(o)
    for i in range(n):
        (ax, ay), (bx, by), (cx_, cy_), (dx, dy) = low[i], low[(i + 1) % n], high[i], high[(i + 1) % n]
        m = max(1, round(math.dist(low[i], low[(i + 1) % n]) / 2.4))
        for j in range(m):
            k.bar((lerp(ax, bx, j / m), lerp(ay, by, j / m), z + .6), (lerp(cx_, dx, j / m), lerp(cy_, dy, j / m), z + 7.8), .34 if j else .7, .5, STONE)
            less(k, 0, 1)
    k.loft([(grown(o, .3), z + 7.6), (grown(o, 1.3), z + 8.1), (grown(o, 1.3), z + 8.9), (grown(o, -.6), z + 9.9)], [TRIM, SHELL, PLATES], ROOF)
    less(k, -2)
    glow(k, [(p[0], p[1]) for p in grown(o, .7)], .5, z + 7.15, ENGINE, True)
    t = z + 9.9
    rail(k, grown(o, -1.4)[::-1], t, True)
    top = 299 if z > 250 else 259.4
    # The great radar on its drum, a dish, masts of three heights, the beacon.
    k.lathe([(2.6, t - SUNK), (2.2, t + 1.6), (1.0, t + 2.0), (1.0, t + 3.2)], 8, [PLATES, STONE, TRIM], (cx - w * .22, y), top=TRIM, flags=(0,))
    with k.at(cx - w * .22, y, t + 3.0, .6):
        tole(k, [(-.9, 0), (.4, 0), (1.3, 2.7), (.7, 2.7)], -4.4, 4.4, SHELL, STONE, STONE, TRIM)
        for q in (-3, -1, 1, 3):
            k.box(-1.3, 0, q - .12, q + .12, .3, 2.4, TRIM)
    dish(k, cx + w * .33, y - h * .22, t, 1.9, 2.4)
    dish(k, cx + w * .10, y + h * .27, t, 1.3, .7, .5)
    stand(k, cx + w * .02, cx + w * .2, y - 2.4, y + 1.2, t, t + 2.4, MACHINE, ROOF)
    for dx, dy, q, g in ((.24, .1, 1, .55), (.36, .2, .68, .35), (.14, -.05, .55, .3)):
        x, v = cx + w * dx, y + h * dy
        k.mast(x, v, t, g, (top - t) * q)
        for i in range(3):
            c = t + (top - t) * q * (.3 + .17 * i)
            k.box(x - 1.2 + .25 * i, x + 1.2 - .25 * i, v - .1, v + .1, c, c + .2, STONE)
    stand(k, cx - w * .42, cx - w * .34, y - .8, y + .8, t, t + 1.4, TRIM)
    stand(k, cx - w * .41, cx - w * .35, y - .6, y + .6, t + 1.4, t + 2.6, ENGINE, SHELL)


def t_mast(k, z):
    return (299 if z > 250 else 259.4) - z - 9.6


def tower(k, r):
    """Where the keel ends its middle plate stands up."""
    plates(k, YC, TOWER)
    if k.far:
        return
    dress(k, YC, TOWER, r)
    with laid(k):
        beacon(k, 245.1, -2.3, 297.4, .9)
        # What holds it, a long way off.
        for e in (-1, 1):
            lattice(k, (352, YC + e * 11, 108), (268, YC + e * 11, 206), 4.4, 4.4, 22, SHELL if e > 0 else TRIM, .5)


def ways(k, floors, r):
    """The hood the trains stop under, the road that leaves over the northern strakes, the gallery to the southern ones."""
    if k.far:
        with laid(k):
            sweep(k, [(322, 10), (322, 479)], [(-9, 108), (9, 108), (9, 111), (-9, 111)], [None, SHELL, DECK, SHELL])
        return
    with laid(k):
        hood = [(-15, 86), (-15, 98), (-8, 106), (8, 106), (15, 98), (15, 86), (12.4, 86), (12.4, 96.5), (6.8, 103), (-6.8, 103), (-12.4, 96.5), (-12.4, 86)]
        p = cut(MIDDLE, 132, 292)
        sweep(k, p, hood[::-1], [LAMP, BANDS, TRIM, BANDS, LAMP, STONE, PLATES, SHELL, ROOF, SHELL, PLATES, STONE][::-1] if False else [BANDS, TRIM, TRIM, TRIM, BANDS, STONE, PLATES, SHELL, ROOF, SHELL, PLATES, STONE], ends=STONE)
        for x, y, t in along(p, k.by(16, 40, 0), 2):
            with k.at(x, y, 0, t):
                k.box(-1, 1, -9, 9, 105.9, 107.6, SHELL, SHELL)
                for e in (-1, 1):
                    k.bar((0, e * 19.4, 84), (0, e * 14.2, 100), 1.4, 1.8, STONE)
        # A glazed bridge to it.
        sweep(k, [(212, 44), (212, 130)], [(-6, 93), (6, 93), (6, 99), (3.6, 101), (-3.6, 101), (-6, 99)], [TRIM, BANDS, STONE, ROOF, STONE, BANDS])
        # The road.
        road = [(322, 12), (322, 479)]
        sweep(k, road, [(-9, 108.4), (-5, 105.6), (5, 105.6), (9, 108.4), (9, 111.2), (8.2, 111.2), (8.2, 110), (-8.2, 110), (-8.2, 111.2), (-9, 111.2)], [PLATES, TRIM, PLATES, SHELL, SHELL, STONE, DECK, STONE, SHELL, SHELL], ends=STONE)
        for y, z in ((60, 88), (116, 84), (168, 97), (222, 99.5), (276, 99.5), (330, 99.5), (380, 85), (428, 85)):
            for e in (-1, 1):
                k.bar((322 + e * 9, y, z - .5), (322 + e * 4.4, y, 106.6), 2.2, 3.0, STONE)
            if k.near:
                stand(k, 311, 333, y - 3, y + 3, z, z + 1.0, SHELL, ROOF)
        if k.near:
            for i in range(16):
                y = 40 + 28 * i
                for e in (-1, 1):
                    k.box(322 + e * 8.6 - .15, 322 + e * 8.6 + .15, y - .15, y + .15, 111, 117, TRIM)
                    k.box(*sorted((322 + e * 8.8, 322 + e * 6)), y - .3, y + .3, 117, 117.35, ENGINE)
            hedge(k, road, .5, 110, 110.5, SHELL)
        # The gallery.
        sweep(k, [(197, -54), (197, -342)], [(-5.5, 96), (5.5, 96), (6.4, 99.6), (3.6, 102.4), (-3.6, 102.4), (-6.4, 99.6)], [TRIM, PLATES, BANDS, ROOF, BANDS, PLATES], ends=STONE)
        for y, z in ((-88, 91.8), (-132, 91.8), (-178, 91.8), (-224, 91.8), (-270, 91.8), (-338, 91)):
            for e in (-1, 1):
                k.bar((197 + e * 6.4, y, z - SUNK), (197 + e * 3, y, 96.4), 1.4, 2.0, STONE)
        if k.near:
            for i in range(24):
                y = -60 - 11.9 * i
                sweep(k, [(197, y), (197, y - 1.0)], [(-6.2, 95.6), (6.2, 95.6), (7.0, 99.7), (4.0, 103), (-4.0, 103), (-7.0, 99.7)], [TRIM, SHELL, STONE, STONE, STONE, SHELL], ends=STONE)


def light(k, x, y, z, h, r):
    """A mast of working lights."""
    if k.far:
        return
    k.loft([(ring(x, y, .7, 4), z - SUNK), (ring(x, y, .3, 4), z + h)], TRIM, TRIM)
    less(k, -1, -2)
    if k.near:
        stand(k, x - 1, x + 1, y - 1, y + 1, z, z + 1.2, SHELL, TRIM)
        k.loft([(square(x, y, 2.0), z + h), (square(x, y, 5.0), z + h + 1.5), (square(x, y, 4.6), z + h + 1.9)], [ENGINE, TRIM], TRIM, TRIM)


def steps(k, x, y, turn, z0, z1):
    """A tower of stairs, from the bottom of a trench to a strake: posts, flights that turn, landings."""
    if not k.near:
        return
    n = max(2, round((z1 - z0) / 4))
    with k.at(x, y, 0, turn):
        for a, b in ((-4, -1.6), (4, -1.6), (4, 1.6), (-4, 1.6)):
            stand(k, a - .15, a + .15, b - .15, b + .15, z0, z1 + 1.2, SHELL)
        for i in range(n):
            u, v = lerp(z0, z1, i / n), lerp(z0, z1, (i + 1) / n)
            s, w = (1 if i % 2 else -1), (.8 if i % 2 else -.8)
            k.bar((-s * 3, w, u), (s * 3, w, v), 1.3, .3, TRIM, MACHINE)
            less(k, 0, 1)
            k.bar((-s * 3, w * 1.8, u + 1.1), (s * 3, w * 1.8, v + 1.1), .12, .12, SHELL)
            less(k, 0, 1)
            k.box(*sorted((s * 3, s * 4.2)), -1.6, 1.6, v - .15, v, TRIM, MACHINE)


def booth(k, x, y, z, turn, r):
    """Where a man sits and watches a door."""
    if not k.near:
        return
    with k.at(x, y, z, turn):
        stand(k, -3, 3, -2, 2, 0, 1.1, PLATES)
        k.box(-2.8, 2.8, -1.8, 1.8, 1.1, 2.7, BANDS)
        less(k, 0, 1)
        k.box(-3.4, 3.4, -2.4, 2.4, 2.7, 3.2, SHELL, ROOF)
        k.box(-.1, .1, -.1, .1, 3.2, 7.5, TRIM)


def bund(k, f, x0, x1, y0, y1, tanks, r):
    """Tanks behind a low wall: (x, y, radius, height, kind, matter)."""
    f.keep(x0, x1, y0, y1)
    f.lay(rect(x0 - 1, x1 + 1, y0 - 1, y1 + 1), MACHINE, 1)
    if k.far:
        with laid(k):
            for x, y, q, t, kind, m in tanks:
                k.lathe([(q, f.z - SUNK), (q, f.z + t)], 5, m, (x, y), top=TRIM, flags=(0,))
                less(k, -2)
        return
    with laid(k):
        hedge(k, chamfered(x0, x1, y0, y1, 6), 1.0, f.z - SUNK, f.z + 2.2, STONE, SHELL, True)
        for x, y, q, t, kind, m in tanks:
            tank(k, x, y, f.z, q, t, kind, m, r.uniform(0, 6))
        for a, b in zip(tanks, tanks[1:]):
            if k.near:
                for d in (-1.2, 1.2):
                    k.pipe([(a[0] + d, a[1], f.z + 1.4), (b[0] + d, a[1], f.z + 1.4), (b[0] + d, b[1], f.z + 1.4)], .45, 5, STONE)


# ---- The port ----

def spatioport(k, p, s):
    """The freight yard."""
    r = random.Random(s * 11 + 5)
    # The hull under it all, down to the abyss, its belt where the side hangars open.
    whole = [(-464, -424), (-424, -464), (-214, -464), (-190, -440), (64, -440), (88, -464), (330, -464), (352, -442), (420, -442), (442, -420), (442, -340), (464, -318),
             (464, 352), (440, 376), (440, 434), (418, 456), (258, 456), (236, 434), (44, 434), (12, 464), (-306, 464), (-336, 436), (-424, 436), (-444, 416), (-444, 306), (-464, 286),
             (-464, 62), (-440, 38), (-440, -214), (-464, -238)]
    foot = offs(whole, 12, True)
    with k.heap("body"):
        k.loft([(grown(foot, -9), -105), (grown(foot, -9), -20), (foot, -8), (foot, PIT)], [UNDER, UNDER, PLATES], UNDER, UNDER)
        if not k.far:
            k.loft([(foot, 2), (grown(foot, 9), 11), (grown(foot, 9), 43), (grown(foot, 5), 46)], [TRIM, PLATES, SHELL], ROOF, TRIM)
    # The strakes, and those that slid over them.
    E = 464
    a = Floor(k, [(-E, -424), (-424, -E), (-214, -E), (-190, -440), (64, -440), (88, -E), (330, -E), (352, -442), (420, -442), (442, -420), (442, -338)] + offs(SOUTH, -WS)[1:3][::-1] + [(-E, -258)], 91.0)
    b = Floor(k, [(-440, -192), (-414, -218)] + offs(SOUTH, WS)[1:3] + [(434, -298), (E, -268), (E, 86), (431, 119)] + offs(MIDDLE, -WM)[1:3][::-1] + [(-414, 39), (-440, 13)], 88.0)
    c = Floor(k, [(-E, 85)] + offs(MIDDLE, WM)[1:3] + [(E, 165), (E, 310), (435, 339)] + offs(NORTH, -WN)[1:3][::-1] + [(-438, 269), (-E, 243)], 95.0)
    d = Floor(k, [(-444, 303)] + offs(NORTH, WN)[1:3] + [(440, 373), (440, 434), (418, 456), (258, 456), (236, 434), (44, 434), (12, E), (-306, E), (-336, 436), (-424, 436), (-444, 416)], 85.0)
    a2 = Floor(k, [(-448, -418), (-418, -448), (-250, -448), (-224, -422), (-224, -276), (-250, -249), (-430, -249), (-448, -267)], 95.5, HULL, 88)
    b2 = Floor(k, [(-26, -262), (8, -294), (398, -294), (424, -310), (440, -310), (452, -298), (452, -84), (428, -60), (30, -60), (-26, -116)], 91.8, HULL, 85)
    c2 = Floor(k, [(196, 196), (222, 170), (452, 170), (452, 330), (412, 370), (222, 370), (196, 344)], 99.5, HULL, 92)
    floors = [a, b, c, d, a2, b2, c2]
    # (Each its own worth of grey, that the plan may read through the haze: oiled steel, bare deck, worn plate.)
    oil, bare_, worn = (UNDER, PLATES, UNDER, TRIM), (DECK, MACHINE, DECK), (STONE, DECK, STONE, STONE)
    strakes(a, SOUTH, -WS, -236, r, mats=oil)
    strakes(b, MIDDLE, -WM, -130, r, mats=bare_)
    strakes(b, SOUTH, WS, 200, r, mats=bare_)
    strakes(c, MIDDLE, WM, 160, r, mats=worn)
    strakes(c, NORTH, -WN, -80, r, mats=worn)
    strakes(d, NORTH, WN, 182, r, mats=oil)
    strakes(a2, SOUTH, 0, -216, r, (26, 48), (80, 160), worn)
    c2.lay(grown(c2.o, -8), SHELL, 2)
    ochre(c2, [(-480, 356), (480, 356)], -194, 20, r)
    # One field of ochre as large as a quarter, its joints open, some of its plates changed for bare ones.
    b2.lay(grown(b2.o, -8), SHELL, 2)
    ochre(b2, SOUTH, 10, 262, r)
    # The great fields of paint, hundreds of metres of them, that keep the bend.
    for f, path, u, v in ((a, SOUTH, -WS - 7, -WS - 45), (c, MIDDLE, WM + 7, WM + 47), (b, SOUTH, WS + 6, WS + 22), (d, NORTH, WN + 7, WN + 29)):
        f.lay(ribbon(path, u, v), HULL, 2)
        # (On the side of the trench a line, on the other a lane of ochre; dark between them and the paint.)
        g = 1 if v > u else -1
        for q0, q1, m in ((u - g * 1.8, u - g * .3, SHELL), (v, v + g * 2.4, TRIM), (v + g * 2.4, v + g * 7.4, SHELL)):
            f.lay(ribbon(path, q0, q1), m, 1)
        if k.near:
            for q in (.33, .67):
                f.lay(ribbon(path, lerp(u, v, q) - .25, lerp(u, v, q) + .25), TRIM)
    # Pale: the road hulls are towed on, along the northern trench; the forecourt.
    c.lay(ribbon(cut(NORTH, -300, 196), -WN - 8, -WN - 34), STONE, 1)
    b.lay([(126, 48), (440, 48), (440, 84), (424, 106), (150, 106), (126, 82)], STONE, 1)
    if k.near:
        for i in range(12):
            x = 140 + 24 * i
            b.lay(rect(x, x + 12, 56, 98), DECK if i % 2 else ROOF)
        for i in range(30):
            q = along(offs(cut(NORTH, -290, 190), -WN - 21), 16.0)
            if i < len(q):
                c.lay(turned(rect(q[i][0] - 5, q[i][0] + 5, q[i][1] - .7, q[i][1] + .7), q[i][2], q[i][:2]), SHELL)
    # The doors.
    door(k, b, -330, -118, 160, 120, r, 4)
    door(k, b2, 90, -178, 160, 120, r, 4)
    door(k, b2, 304, -178, 160, 120, r, 4)
    door(k, b, -140, -120, 100, 75, r, 4)
    door(k, a2, -388, -350, 75, 100, r, 4, 1)
    door(k, a2, -284, -350, 75, 100, r, 4, 1)
    for x in (-40, 52, 144):
        door(k, a, x, -402, 60, 45, r, 2)
    door(k, a, 290, -404, 100, 60, r, 4)
    door(k, c, -368, 186, 100, 75, r, 4)
    for x, y in ((-200, 162), (-200, 232), (-112, 162), (-112, 232)):
        door(k, c, x, y, 60, 45, r, 2)
    door(k, c2, 268, 268, 75, 100, r, 4, 1)
    door(k, c2, 384, 268, 75, 100, r, 4, 1)
    terminal(k, b, r)
    tower(k, r)
    trenches(k, r)
    ways(k, floors, r)
    around(k, foot, r)
    furnish(k, floors, r)
    for f in floors:
        f.done()


def ochre(f, path, d0, d1, r):
    """A painted field: joints across and along, gutters, plates that were changed and never painted."""
    d = d0
    while d < d1:
        h = r.uniform(24, 40)
        x = -40 - r.uniform(0, 40)
        while x < 452:
            l = r.uniform(50, 110)
            if r.random() < .16:
                f.lay(ribbon(cut(path, max(x, -479), min(x + l, 479)), d, d + h), r.choice((DECK, MACHINE)), 1)
            elif f.k.near:
                y0 = path[-1][1] + d
                f.lay(rect(x - .4, x + .4, y0, y0 + h), TRIM)
            x += l
        f.lay(ribbon(path, d - .5, d + .5), TRIM, 1)
        d += h


def furnish(k, floors, r):
    """What stands on the strakes, in bands and at the edges: the great fields stay bare."""
    a, b, c, d, a2, b2, c2 = floors
    # Batteries at the edges, tanks, freight.
    battery(k, d, -296, -120, 438, 459, r, 0, 1)
    battery(k, d, 262, 414, 432, 452, r, 0, 1)
    battery(k, a, -178, -96, -434, -340, r, 0, 4)
    battery(k, a, 104, 326, -461, -446, r, 0, 1)
    battery(k, a, 358, 432, -432, -352, r, 0, 3)
    battery(k, c, -286, -244, 140, 254, r, 0, 6)
    bund(k, d, -432, -324, 342, 426, [(-410, 402, 15, 17, 0, STONE), (-376, 400, 17, 13, 1, STONE), (-410, 364, 14, 15, 2, STONE), (-376, 362, 13, 19, 0, SHELL), (-346, 372, 8, 22, 0, STONE), (-346, 400, 8, 12, 0, STONE)], r)
    if k.far:
        with laid(k):
            for x0, x1, y0, y1, z, m in ((-300, -172, 388, 428, 91, SHELL), (-108, -6, 408, 454, 91, STONE), (40, 224, 406, 428, 89, SHELL), (-46, 18, 204, 250, 101, STONE)):
                k.box(x0, x1, y0, y1, z - 7, z, m)
                less(k, 0)
        return
    with laid(k):
        for f, box, most in ((d, (-300, -172, 388, 428), 3), (d, (-108, -6, 408, 454), 3), (d, (40, 224, 406, 428), 2), (c, (-46, 18, 204, 250), 3), (b, (-60, -34, -200, -160), 2), (c, (-452, -430, 150, 230), 2), (b, (446, 458, -40, 60), 2)):
            f.keep(*box)
            f.lay(rect(box[0] - 2, box[1] + 2, box[2] - 2, box[3] + 2), ROOF, 1)
            freight(k, box, f.z, r, most, .8)
        for x, z, path, w, h in ((-190, 88, SOUTH, WS, 20), (120, 88, SOUTH, WS, 24), (352, 88, SOUTH, WS, 20), (-90, 85, NORTH, WN, 26), (120, 85, NORTH, WN, 26), (-330, 85, NORTH, WN, 26)):
            y = cut(path, x, x + 1)[0][1]
            if k.near:
                gantry(k, x, y - w - 6, y + w + 6, z, h, r)
            else:
                k.box(x - 3.2, x + 3.2, y - w - 10, y + w + 10, z + h, z + h + 3, SHELL)
        # Walls against the blast.
        for f, p, q in ((b2, (0, -80), (186, -80)), (b2, (214, -80), (404, -80)), (b, (-216, -66), (-216, -176)), (b, (-72, -76), (-72, -160)),
                        (a2, (-336, -262), (-336, -434)), (c, (-60, 146), (-60, 250)), (a, (100, -432), (100, -376)), (a, (188, -376), (188, -432)), (a, (356, -440), (356, -372)), (c, (40, 214), (150, 214))):
            deflector(k, p, q, f.z, 7.5)
        # Flares and thin masts at the rim.
        for x, y, z, h in ((366, -340, 91, 34), (386, -342, 91, 40), (406, -344, 91, 31), (424, 400, 85, 38), (430, 384, 85, 30), (-434, 330, 85, 33), (-90, -330, 91, 30)):
            flare(k, x, y, z, h, r)
        for x, y, z, h in ((-318, 428, 85, 84), (-448, 60, 60, 80), (450, 142, 60, 96)):
            pylon(k, x, y, z, z + h, 7, 1.6, 9, TRIM, .5)
            k.mast(x, y, z + h, .5, 12)
            beacon(k, x, y, z + h + 11.4, 1.5)
        for x, y, z in ((-238, -200, 88), (-422, -192, 88), (-210, 20, 88), (-20, -100, 88), (194, -262, 91.8), (194, -92, 91.8), (412, -92, 91.8), (412, -270, 91.8), (-2, -270, 91.8), (-236, 262, 95), (-300, 132, 95), (-156, 197, 95),
                        (10, 200, 95), (180, 204, 95), (180, 330, 95), (326, -372, 91), (98, -360, 91), (-10, -360, 91), (428, 380, 85), (240, 420, 85), (-40, 390, 85), (-200, -452, 91), (326, 186, 99.5), (208, 358, 99.5), (440, 186, 99.5), (-300, -10, 88), (-130, -40, 88)):
            light(k, x, y, z, 24, r)
        for path, w, e, x, z in ((SOUTH, WS, 1, -300, 88), (SOUTH, WS, -1, 60, 91), (SOUTH, WS, 1, 300, 88), (MIDDLE, WM, -1, -380, 88), (MIDDLE, WM, 1, -60, 95), (MIDDLE, WM, 1, 180, 95), (NORTH, WN, 1, -260, 85), (NORTH, WN, -1, 90, 95)):
            y = cut(path, x, x + 1)[0][1] + e * (w - 1.8)
            steps(k, x, y, 0, PIT, z)
        for x, y, z in ((-232, -196, 88), (-60, -84, 88), (196, -200, 91.8), (-336, -240, 95.5), (-250, 186, 95), (-156, 128, 95), (322, 350, 99.5), (98, -366, 91), (222, -376, 91), (134, 238, 95), (30, 262, 95)):
            booth(k, x, y, z, 0, r)
    if k.near:
        # Arrows on the fields, lines that lead to the doors, drains, hatches.
        for f, x, y, t, n in ((a, -100, -312, PI * .75 + PI / 2, 0), (a, 20, -357, 0, 7), (a, 380, -357, PI, 6), (c, -300, 113, PI, 6), (c, 170, 189, 0, 0), (c, -20, 112, 0, 0), (d, 40, 391, 0, 6)):
            if n:
                chevrons(f, x, y, t, n, 18 if f is not d else 12, 12, SHELL, 3.2)
        # Hatches, drains, rings to tie a hull down to, where one walks.
        for f, x0, x1, y0, y1 in ((c, 30, 180, 226, 300), (b, -230, -40, -70, -40), (b, -20, 130, 58, 100), (a, -180, -100, -330, -300), (d, 60, 220, 384, 400), (c, -230, -60, 280, 322)):
            for i in range(9):
                x, y = r.uniform(x0, x1), r.uniform(y0, y1)
                w, h, m = r.choice(((3, 3, MACHINE), (6, 1.6, TRIM), (1.8, 5, MACHINE), (12, .7, TRIM), (.7, 14, TRIM), (4.4, 4.4, SHELL)))
                f.lay(square(x, y, w, h), m)
                if m == SHELL:
                    f.lay(square(x, y, w - .8, h - .8), MACHINE)
        for f, o in ((b, [(-330, -44), (-330, 30)]), (b, [(-140, -72), (-140, 32)]), (b2, [(90, -108), (90, -92)]), (c, [(-368, 134), (-368, 126)]), (c, [(-156, 330), (-156, 128)]), (c, [(20, 205), (190, 205)])):
            f.lay(ribbon(o, -.8, .8), SHELL)
            for e in (-3, 3):
                f.lay(ribbon(o, e - .3, e + .3), STONE)
    ports_edges(k, floors)


# ---- Its tower, alone ----

# The same five plates, their feet in the crust.
ALONE = dict(core=[(-42, -91), (38, -91), (37, 40), (30, 130), (21, 232), (-3, 232), (-8, 192), (-14, 150), (-21, 112), (-29, 82), (-38, 60), (-42, 52)],
             flank=[(-34, -91), (40, -91), (40, 48), (35, 108), (26, 188), (-3, 188), (-9, 150), (-16, 112), (-24, 82), (-33, 60)],
             cheek=[(-26, -91), (42, -91), (42, 48), (38, 90), (33, 136), (-4, 136), (-11, 108), (-19, 82), (-28, 60)],
             half=(5.6, 6.6, 12.6, 13.6, 20), up=range(5, 11), low=(191, 138, 56), hearts=((0, 27, 12.2, 40, 180), (-8, 34, 19.6, 40, 129)), slot=(-1.5, 138, 184), step=6, calm=(None, (160, 172), (94, 110)))


def tour_port(k, p, s):
    """The pilots' keel: the prow of the freight yard without the yard. Out of a strake sunk in the crust the same road of paint
    climbs, bends and stands up; five plates on edge, each shorter than the one within; at the head the watch room."""
    r = random.Random(s * 17 + 3)
    z = 52.0
    foot = chamfered(-43.5, 43.5, -43.5, 43.5, 14)
    deck = [(-43.6, -20), (-30, -33.6), (14, -33.6), (24, -43.6), (32, -43.6), (43.6, -32), (43.6, 26), (30, 39.6), (-18, 39.6), (-43.6, 14)]
    with k.heap("body"):
        if k.far:
            k.loft([(foot, -91), (foot, 0), (foot, 36)], [UNDER, PLATES], ROOF, UNDER)
        else:
            k.loft([(foot, -91), (foot, 0), (foot, 30), (grown(foot, -2.5), 34)], [UNDER, PLATES, SHELL], ROOF, UNDER)
    f = Floor(k, deck, z, low=30)
    plates(k, 0, ALONE)
    f.lay(rect(-60, 60, -20, 20), ROOF, 1)
    f.lay([(-50, -30.6), (12, -30.6), (22, -40.6), (22, -24), (-50, -24)], HULL, 1)
    f.lay([(-50, 24), (50, 24), (50, 33), (-50, 33)], HULL, 1)
    dress(k, 0, ALONE, r) if not k.far else None
    if not k.far:
        around_tower(k, f, foot, deck, z, r)
    f.done()


def around_tower(k, f, foot, deck, z, r):
    """Its foot: the entrance, stairs, mains that come from the port, a gangway, a hatch, lamps, the walls in the crust."""
    t = ALONE
    if k.near:
        outside_walks(k, t, z, r)
    with laid(k):
        # Up the back the mains, the lift in its cage; ribs of the road at the front.
        back = [(q, h) for q, h in t["core"][2:5]]
        for e, q, m in ((-1, 1.0, STONE), (1, 1.0, SHELL)):
            k.pipe([(43.4, e * 3, z)] + [(x + 2.0, e * 3, h) for x, h in back[:-1]] + [(back[-1][0] + 2.2, e * 3, 222), (back[-1][0] - 1, e * 3, 225)], q, k.by(7, 4, 3), m)
        if k.near:
            for i in range(13):
                h = lerp(z + 8, 216, i / 12)
                x = max(q[0] for q in cross_(t["core"], h))
                k.box(x - .3, x + 3.4, -4.6, 4.6, h, h + .7, STONE if i % 3 else SHELL)
        # The road: kerbs, arrows, as on the great one.
        way = [t["core"][i] for i in (11, 10, 9, 8, 7, 6, 5)]
        if k.near:
            for (xa, za), (xb, zb) in zip(way[1:], way[2:]):
                l, a = math.hypot(xb - xa, zb - za), math.atan2(zb - za, xb - xa)
                with k.frame(Matrix.Translation((xa, 0, za)) @ Matrix.Rotation(-a, 4, "Y")):
                    for i in range(int(l / 9)):
                        x = 4 + 9 * i
                        k.plate(ccw([(x + 2, 0), (x, 2.4), (x - 1.3, 2.4), (x + .7, 0), (x - 1.3, -2.4), (x, -2.4)]), -.05, .22, SHELL, SHELL)
                        less(k, -1)
        # The entrance on the south side: a canopy that juts, doors of light; on the north one a freight door.
        with k.wall((-20, -20), (36, -20)):
            panel(k, 14, 40, z + .1, z + 6.4, .5, LAMP)
            for i in range(k.by(8, 0, 0)):
                panel(k, 14 + 3.6 * i, 14.7 + 3.6 * i, z, z + 6.6, 1.1, STONE)
            panel(k, 12, 42, z + 6.4, z + 8, 9.5, SHELL, ROOF)
            if k.near:
                panel(k, 13, 41, z + 6.0, z + 6.4, 8.8, ENGINE)
                for i in (0, 1, 2, 3):
                    k.bar((14 + 8.6 * i, z, 10.4), (14 + 8.6 * i, z + 6.6, 7.4), .6, .6, STONE)
                    less(k, 0, 1)
        with k.wall((34, 20), (-22, 20)):
            if k.near:
                gate(k, 28, 24, z + 3.4, 11, r)
        # Rails, lamps at the lip, light masts; the gangway out to the port, its mains under it.
        if k.near:
            rail(k, offs(deck, 1.0, True), z, True)
            glow(k, offs(deck, 1.9, True), .4, z, LAMP, True)
            for x, y in ((-34, -23), (26, -36), (36, 24), (-20, 33)):
                light(k, x, y, z, 11, r)
            steps(k, 39.5, -14, PI / 2, 34, z)
            booth(k, -36, 20, z, .4, r)
            for x, y, q in ((-27, 27.5, 2.4), (-20, 29, 2.4), (34, 30, 1.8)):
                drum(k, x, y, z, q, 2.0, STONE)
            for i in range(9):
                f.lay(ccw([(-14 + 5 * i, -23.4), (-11.5 + 5 * i, -23.4), (-10 + 5 * i, -21), (-12.5 + 5 * i, -21)]), SHELL)
        sweep(k, [(26, -20), (26, -44.8)], [(-3, z + 9), (3, z + 9), (3.6, z + 12), (2, z + 13.6), (-2, z + 13.6), (-3.6, z + 12)], [TRIM, PLATES, BANDS, ROOF, BANDS, PLATES], ends=STONE)
        for e in (-1.6, 1.6):
            k.pipe([(-44.9, 30 + e, z - 6), (-34, 30 + e, z - 6)], 1.1, k.by(7, 4, 3), STONE)
        # The walls in the crust: blades, storeys.
        for i in range(8):
            a, b = foot[i], foot[(i + 1) % 8]
            l = math.dist(a, b)
            with k.wall(a, b):
                for z0 in (12, 21) if k.near else (14,):
                    x = 1.5
                    while x < l - 4:
                        w = min(r.uniform(5, 14) * k.by(1, 2, 1), l - 1.5 - x)
                        panel(k, x, x + w - 1, z0, z0 + 6.4, .9, r.choice((BANDS, BANDS, PIERS, STONE, PLATES)), ROOF)
                        x += w


def outside_walks(k, t, z, r):
    """What men climb by: walks across the flats from ledge to ledge, ladders between them, stairs up the back, lamps, boxes
    of the trade hung where they were needed."""
    a, _, c, _, e_ = t["half"]
    with laid(k):
        for prof, w, low, still in ((t["core"], a, t["low"][0], None), (t["flank"], c, t["low"][1], t["calm"][1]), (t["cheek"], e_, t["low"][2], t["calm"][2])):
            top = max(q[1] for q in prof)
            for e in (-1, 1):
                h, side = low + 8.0, r.random() < .5
                while h < top - 9:
                    if still and still[0] - 3 < h < still[1]:
                        h = still[1] + 2.0
                        continue
                    xs = sorted(q[0] for q in cross_(prof, h))
                    x0, x1 = xs[0] + 1.5, xs[-1] - 1.0
                    m = lerp(x0, x1, r.uniform(.4, .75))
                    x0, x1 = (x0, m) if side else (lerp(x0, x1, 1 - (m - x0) / (x1 - x0)), x1)
                    y0 = e * (w + 1.0)
                    k.box(x0, x1, *sorted((y0, e * (w + 3.2))), h, h + .25, TRIM, MACHINE)
                    k.box(x0, x1, *sorted((e * (w + 3.1), e * (w + 3.2))), h + 1.2, h + 1.32, SHELL)
                    for i in range(int((x1 - x0) / 2.4) + 1):
                        x = x0 + .1 + 2.4 * i
                        k.box(x - .05, x + .05, *sorted((e * (w + 3.1), e * (w + 3.2))), h + .2, h + 1.2, TRIM)
                    for i in range(max(2, int((x1 - x0) / 5))):
                        x = lerp(x0 + .6, x1 - .6, i / max(1, int((x1 - x0) / 5) - 1 or 1))
                        tole(k, [(x - .12, h - 2.2), (x + .12, h - 2.2), (x + .12, h), (x - .12, h)], *sorted((y0, e * (w + 2.6))), TRIM, TRIM, TRIM)
                    x = lerp(x0, x1, .5)
                    k.box(x - .5, x + .5, *sorted((e * (w + 2.2), e * (w + 2.7))), h - .7, h - .1, ENGINE)
                    for i in range(2):
                        x = r.uniform(x0 + 1, x1 - 3)
                        k.box(x, x + r.uniform(1, 2.2), *sorted((y0, e * (w + 2.2))), h + .25, h + r.uniform(1.4, 2.6), r.choice((MACHINE, STONE, SHELL)))
                    # A ladder to the next.
                    x = x1 - 1.2 if side else x0 + 1.2
                    for d in (-.3, .3):
                        k.box(x + d - .05, x + d + .05, *sorted((e * (w + 2.5), e * (w + 2.6))), h, min(h + 9, top), STONE)
                    h += r.choice((8, 8, 12))
                    side = not side
        # The stairs up the back, in the hollow between the outer plates.
        for x, z0, z1 in ((40.2, z, 84), (37.2, 84, 108), (34.4, 108, 128)):
            for e in (-1, 1):
                steps(k, x, e * 9.0, PI / 2, z0, z1)
        # Whips and lamps on the galleries.
        for prof, w in ((t["flank"], t["half"][2]), (t["cheek"], e_)):
            x0, x1, h = head_of(prof)
            for e in (-1, 1):
                for i, x in enumerate((x0 + 1.5, x1 - 1.5)):
                    k.mast(x, e * (w - 1), h, .22, 7 + 5 * i)
                for i in range(6):
                    x = lerp(x0 + 2, x1 - 2, i / 5)
                    stand(k, x - .2, x + .2, *pair(e, 0, w - .2, w + .2), h + .5, h + 1.0, ENGINE)
                dish(k, lerp(x0, x1, .72), e * (w - 2.4), h + 3.6, 1.5, e * PI / 2)


def cross_(prof, z):
    """Where a level cuts a profile."""
    return [(lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])), z) for a, b in zip(prof, prof[1:] + prof[:1]) if min(a[1], b[1]) <= z < max(a[1], b[1])]
