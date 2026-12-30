"""Words of the squares, seen by someone who stands on them (1.8 m): edges rounded by a centimetre or two, sheets with joints
between them, bolts, hinges, handles, hand rails, people. For recettes_<style>_place.py; the near level alone."""
import math
from contextlib import contextmanager
from kit import PI, TAU, TRIM, grown, lerp, rect, ring, square
from mathutils import Matrix, Vector
from recettes_neon import SUNK, less
from recettes_neon import tube as glow
from recettes_verre import lit, one

ACROSS = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # an outline (y, z) drawn out along x


@contextmanager
def fine(k):
    """What is laid here keeps its place to two millimetres (kit.put moves everything by a centimetre)."""
    was, k.scale = k.scale, .15
    yield k
    k.scale = was


def rounded(o, r, n=2):
    """A convex outline with its corners rounded, n sides to each."""
    out, m = [], len(o)
    for i in range(m):
        p, a, b = Vector(o[i]), Vector(o[i - 1]), Vector(o[(i + 1) % m])
        a, b = p + (a - p) * min(r / (a - p).length, .45), p + (b - p) * min(r / (b - p).length, .45)
        out += [tuple(a.lerp(p, t).lerp(p.lerp(b, t), t)) for t in (j / n for j in range(n + 1))]
    return out


def piece(k, o, z0, z1, mat, b=.02, n=1, corner=None, top=None, under=False):
    """Anything with a thickness: an outline from z0 to z1, its corners and its upper edge rounded (under: the lower one too, and
    closed below). In the frame of a wall it is a plate on it. (n: into how many sides; the light runs smoothly over them, and one
    is enough under two centimetres. The corners of a thin sheet stay square: corner 0.)"""
    corner = (1.6 * b if b > .012 else 0) if corner is None else corner
    m = len(o)
    o = rounded(o, corner, n) if corner else o
    arc = [(b * (1 - math.cos(PI / 2 * j / n)), b * math.sin(PI / 2 * j / n)) for j in range(n + 1)]
    low = [(grown(o, -d), z0 + b - e) for d, e in reversed(arc)] if under else [(o, z0)]
    rings = low + [(grown(o, -d) if d else o, z1 - b + e) for d, e in arc]
    k.loft(rings, mat, top, None, [2] * (len(low) - 1) + [0] + [2] * n, ([2] * n + [0]) * m if corner else None)
    if not under:
        less(k, -2)


def slab(k, x0, x1, y0, y1, z0, z1, mat, b=.02, n=1, corner=None, top=None, under=False):
    piece(k, rect(x0, x1, y0, y1), z0, z1, mat, b, n, corner, top, under)


def chip(k, x0, x1, y0, y1, z0, z1, mat):
    """A thing a finger thick laid on another: its edges are too small to be rounded."""
    k.box(x0, x1, y0, y1, z0, z1, mat)
    less(k, 0)


def frame(k, o, w, z0, z1, mat, b=.01, n=1, corner=None):
    """What goes round an outline, w wide inwards, both its edges rounded: a kerb, the frame of a door."""
    corner = (1.6 * b if b > .012 else 0) if corner is None else corner
    o = rounded(o, corner, n) if corner else o
    arc = [(b * (1 - math.cos(PI / 2 * j / n)), b * math.sin(PI / 2 * j / n)) for j in range(n + 1)]
    sect = [(0, z0)] + [(d, z1 - b + e) for d, e in arc] + [(w - d, z1 - b + e) for d, e in reversed(arc)] + [(w, z0)]
    m, s = len(o), len(sect)
    v = [(*q, z) for d, z in sect for q in (grown(o, -d) if d else o)]
    f = []
    for j in range(s - 1):
        flag = 0 if j in (0, n + 1, s - 2) else 2
        for i in range(m):
            f.append(((j * m + i, j * m + (i + 1) % m, j * m + m + (i + 1) % m, j * m + m + i), mat, max(flag, 2 if corner and i % (n + 1) < n else 0), None))
    low = [(((s - 1) * m + i, (s - 1) * m + (i + 1) % m, (i + 1) % m, i), mat, 0, None) for i in range(m)]
    k.put(v, f + low)
    x = k.heaps[k.into][-1]
    x.f = x.f[:len(f)]


def along(a, b):
    """The frame of a bar from a to b (kit.bar): x across and level, z along it."""
    a, d = Vector(a), Vector(b) - Vector(a)
    z = d.normalized()
    x = Vector((1, 0, 0)) if abs(z.z) > .99 else Vector((z.y, -z.x, 0)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = a
    return m, d.length


def bar(k, a, b, w, h, mat, r=.01, n=1, ends=False):
    """A flat bar from a to b with rounded edges, w across (level), h thick; ends: its ends closed."""
    m, l = along(a, b)
    with k.frame(m):
        o = rounded(rect(-w / 2, w / 2, -h / 2, h / 2), r, n)
        k.loft([(o, 0), (o, l)], mat, None, None, (0,), ([2] * n + [0]) * 4)
        if not ends:
            less(k, -1, -2)


def tube(k, pts, r, mat, n=8, bend=0.0, ends=False, steps=2):
    """A round tube through points, its elbows bent over `bend` metres."""
    p, out = [Vector(q) for q in pts], [Vector(pts[0])]
    for a, q, b in zip(p, p[1:], p[2:]):
        if bend:
            u, v = q + (a - q) * min(bend / (a - q).length, .48), q + (b - q) * min(bend / (b - q).length, .48)
            out += [u.lerp(q, t).lerp(q.lerp(v, t), t) for t in (j / steps for j in range(steps + 1))]
        else:
            out.append(q)
    k.pipe([tuple(q) for q in out + [p[-1]]], r, n, mat)
    if not ends:
        less(k, -1, -2)


def disc(k, x, y, z, r, h, mat, n=6):
    """A flange, a washer, a foot: a low round thing, its rim rounded."""
    b = min(h * .5, r * .3)
    k.lathe([(r, z - .004), (r - b * .3, z + h - b * .3), (r - b, z + h)], n, mat, (x, y))
    less(k, -2)


def bolts(k, pts, z, r=.018, h=.014, mat=TRIM):
    """Heads of bolts, all one thing."""
    with one(k):
        for i, (x, y) in enumerate(pts):
            k.loft([(ring(x, y, r, 4, i), z - .004), (ring(x, y, r * .82, 4, i), z + h)], mat)
            less(k, -2)


def gusset(k, p, q, s, t, mat):
    """A three-sided plate, t thick: corners p, q, s."""
    p, q, s = Vector(p), Vector(q), Vector(s)
    e = (q - p).cross(s - p).normalized() * (t / 2)
    k.put([tuple(c + e * u) for u in (-1, 1) for c in (p, q, s)], [((2, 1, 0), mat, 0, None), ((3, 4, 5), mat, 0, None)] + [((i, (i + 1) % 3, 3 + (i + 1) % 3, 3 + i), mat, 0, None) for i in range(3)])


def shut(k, a, b, mat, r=.03, n=1):
    """What an outline (y, z) gives drawn out from a to b along x, its corners rounded."""
    def of(o):
        with k.frame(ACROSS):
            c = rounded(o, r, n)
            k.loft([(c, a), (c, b)], mat, None, None, (0,), ([2] * n + [0]) * len(o))
    return of


def lamp_rail(k, a, b, side, which, r=.022, mat=TRIM):
    """A line of light between the two lips of a channel, a clip at each end. side: the way across it."""
    a, b, side = Vector(a), Vector(b), Vector(side).normalized()
    for s in (-1, 1):
        k.bar(a + side * (s * .042), b + side * (s * .042), .016, .05, mat)
    glow(k, a, b, r, which)


# ---- In the frame of a wall ----

def handle(k, x, y0, y1, out, mat, r=.011, far=.055):
    """A grip one can take hold of."""
    a, b = ((x, y0), (x, y1)) if y1 is not None else (x[0], x[1])
    tube(k, [(*a, out - .005), (*a, out + far), (*b, out + far), (*b, out - .005)], r, mat, 4 if r < .01 else 5, 0 if r < .01 else .03, steps=1)


def hinge(k, x, y, out, mat, l=.12, side=1):
    """A hinge: its pin and the leaf screwed to the door."""
    tube(k, [(x, y - l / 2, out + .008), (x, y + l / 2, out + .008)], .014, mat, 6, ends=True)
    k.box(*sorted((x + side * .01, x + side * .075)), y - l * .42, y + l * .42, out - .004, out + .008, mat)
    less(k, 0)


def louvres(k, x0, x1, y0, y1, out, mat, dark, step=.07, deep=.04, rim=None):
    """An opening for air: a frame, dark behind it, blades that let no rain in."""
    chip(k, x0, x1, y0, y1, out - SUNK, out + .004, dark)
    frame(k, rect(x0, x1, y0, y1), .03, out - .01, out + deep + .006, rim or mat, .006, 1)
    with one(k):
        for i in range(max(1, int((y1 - y0 - .06) / step))):
            y = y0 + .035 + step * i
            v = [(x, y + a, out + c) for x in (x0 + .028, x1 - .028) for a, c in ((step * .72, .004), (step * .72 + .008, .006), (.010, deep), (0, deep - .002))]
            k.put(v, [((4, 5, 1, 0), mat, 0, None), ((5, 6, 2, 1), mat, 0, None), ((6, 7, 3, 2), mat, 0, None), ((7, 4, 0, 3), mat, 0, None), ((0, 1, 2, 3), mat, 0, None), ((7, 6, 5, 4), mat, 0, None)])
            less(k, 0, 4, 5)


def hatch(k, x0, x1, y0, y1, out, mat, rim, vent=None, left=True):
    """A door for those who keep the place: a frame, a leaf a finger's breadth inside it, two hinges, a handle, a slot for air."""
    frame(k, rect(x0, x1, y0, y1), .045, out - .02, out + .028, rim, .008)
    slab(k, x0 + .053, x1 - .053, y0 + .053, y1 - .053, out - .02, out + .018, mat, .006)
    e, s = (x0 + .05, 1) if left else (x1 - .05, -1)
    for y in (lerp(y0, y1, .2), lerp(y0, y1, .8)):
        hinge(k, e, y, out + .022, rim, .11, s)
    x = x1 - .11 if left else x0 + .11
    chip(k, x - .024, x + .024, lerp(y0, y1, .5) - .09, lerp(y0, y1, .5) + .09, out, out + .024, rim)
    handle(k, x, lerp(y0, y1, .5) - .06, lerp(y0, y1, .5) + .06, out + .022, rim, .008, .035)
    if vent:
        louvres(k, x0 + .10, x1 - .10, *vent, out + .014, rim, rim, .04, .02)


# ---- Things that stand about ----

def bench(k, x, y, z, turn, seat, slats, feet, which, l=3.6):
    """A bench: a folded sheet on two feet, three slats on it, light under it."""
    with k.at(x, y, z, turn):
        slab(k, -l / 2, l / 2, -.29, .29, .355, .415, seat, .02, 1, .04, under=True)
        for j in range(3):
            slab(k, -l / 2 + .05, l / 2 - .05, -.262 + .179 * j, -.096 + .179 * j, .41, .452, slats, .010)
        for e in (-l / 2 + .55, l / 2 - .55):
            chip(k, e - .045, e + .045, -.21, .21, .01, .36, feet)
            chip(k, e - .12, e + .12, -.27, .27, -.01, .014, feet)
        glow(k, (-l / 2 + .15, .22, .338), (l / 2 - .15, .22, .338), .014, which)


def bollard(k, x, y, z, which, body, cap):
    """A low post, its light behind a rebate, its cap rounded, on a plate."""
    o = lambda w: rounded(square(x, y, w), .06)
    chip(k, x - .19, x + .19, y - .19, y + .19, z - .01, z + .014, body)
    k.loft([(o(.27), z), (o(.235), z + .63), (o(.22), z + .65)], body, None, None, (0, 2), [2, 2, 0] * 4)
    less(k, -2)
    k.box(x - .092, x + .092, y - .092, y + .092, z + .64, z + .73, TRIM)
    lit(k, which)
    slab(k, x - .125, x + .125, y - .125, y + .125, z + .715, z + .80, cap, .025, 2, .06)


def table(k, x, y, z, r, shade, top, chair, feet):
    """A table on its foot, three chairs, a parasol with its ribs."""
    k.lathe([(.26, z - .004), (.25, z + .02), (.04, z + .05), (.032, z + .72)], 8, feet, (x, y))
    less(k, -1, -2)
    k.lathe([(.44, z + .715), (.48, z + .727), (.47, z + .755)], 16, top, (x, y))
    a0 = r.uniform(0, TAU)
    for i in range(3):
        a = a0 + i * TAU / 3 + r.uniform(-.15, .15)
        with one(k), k.at(x + .86 * math.cos(a), y + .86 * math.sin(a), z, a):
            slab(k, -.21, .21, -.21, .21, .435, .460, chair, .010)
            bar(k, (.215, 0, .60), (.265, 0, .86), .40, .018, chair, .006, 1)
            for s in (-1, 1):
                tube(k, [(-.19, s * .18, 0), (-.16, s * .175, .44)], .012, feet, 3)
                tube(k, [(.24, s * .18, 0), (.18, s * .175, .44), (.262, s * .17, .84)], .012, feet, 3)
    if shade:
        tube(k, [(x, y, z + .74), (x, y, z + 2.76)], .022, feet, 6)
        k.lathe([(1.50, z + 2.20), (1.52, z + 2.31), (.75, z + 2.55), (0, z + 2.72)], 8, chair, (x, y), flags=(0,))
        less(k, -1)
        k.lathe([(0, z + 2.69), (.74, z + 2.53), (1.50, z + 2.29)][::-1], 8, chair, (x, y), flags=(0,))
        s = k.heaps[k.into][-1]
        s.f = [(tuple(reversed(c)), m, g, uv) for c, m, g, uv in s.f[:-1]]
        for i in range(8):
            a = TAU * i / 8
            tube(k, [(x + 1.46 * math.cos(a), y + 1.46 * math.sin(a), z + 2.275), (x + .1 * math.cos(a), y + .1 * math.sin(a), z + 2.62)], .008, feet, 3)
        disc(k, x, y, z + 2.70, .05, .07, feet, 8)


# ---- People ----

def person(k, x, y, z, turn, r, coats, legs, skin, hair):
    """Someone (a square is drawn a little larger or smaller than its mesh): shoes, trousers, a jacket or a coat with its shoulders,
    arms that swing, a head with its hair. They walk, or stand still."""
    q, walk = r.uniform(1.50, 1.72) / 1.765, r.random() < .6
    s, coat, long, slim = r.uniform(.13, .21) if walk else r.uniform(-.03, .03), r.choice(coats), r.random() < .35, r.uniform(.90, 1.06)
    trousers, w = r.choice(legs), lambda a: a * slim
    f = lambda cx, cy, a, b, n, z_: ([(q * (cx + a * math.cos(TAU * i / n + .3)), q * (cy + b * math.sin(TAU * i / n + .3))) for i in range(n)], q * z_)
    with one(k), k.at(x, y, z, turn):
        for e, g in ((-1, 1), (1, -1)):
            back = g * s < -.05
            u, lift = g * s, .045 if back else 0
            # (The heel behind has left the ground.)
            k.loft([f(u + .055, e * .085, .130, .043, 6, .004 + lift * .3), f(u + .050, e * .085, .132, .046, 6, .040 + lift * .6), f(u + .005, e * .085, .075, .040, 6, .105 + lift)], TRIM, flags=(1,))
            less(k, -2)
            k.loft([f(u - .01, e * .085, .058, .052, 6, .075 + lift), f(u * .80 - .005, e * .087, .062, .055, 6, .30 + lift), f(u * .42 + .025, e * .088, .063, .058, 6, .50), f(u * .16 + .01, e * .086, .082, .076, 6, .74), f(0, e * .070, .095, .088, 6, .93)], trousers, flags=(1,))
            less(k, -1, -2)
            a = -u * 1.15
            k.loft([f(a + .045, e * .232, .022, .013, 4, .735), f(a + .035, e * .235, .040, .020, 4, .785), f(a + .02, e * .238, .029, .023, 4, .850)], skin, flags=(1,))
            less(k, -1)
            k.loft([f(a + .015, e * .238, .036, .034, 5, .835), f(a * .42 - .015, e * w(.226), .042, .038, 5, 1.09), f(a * .1, e * w(.200), .049, .043, 5, 1.28), f(0, e * w(.172), .052, .046, 5, 1.375), f(0, e * w(.150), .030, .030, 5, 1.425)], coat, flags=(1,))
            less(k, -2)
        body = [(.0, w(.150), w(.205), .50), (.0, w(.142), w(.192), .72)] if long else [(.0, w(.128), w(.182), .80)]
        body += [(.0, w(.126), w(.180), .92), (.005, w(.108), w(.152), 1.08), (.012, w(.122), w(.172), 1.24), (.006, w(.112), w(.178), 1.35), (-.004, w(.082), w(.135), 1.425), (-.006, .062, .066, 1.475)]
        k.loft([f(c, 0, a, b, 9, z_) for c, a, b, z_ in body], coat, flags=(1,))
        k.loft([f(-.002, 0, .050, .050, 7, 1.45), f(.010, 0, .050, .047, 7, 1.53), f(.022, 0, .076, .056, 7, 1.560), f(.018, 0, .090, .070, 7, 1.62), f(.008, 0, .092, .074, 7, 1.68), f(.0, 0, .066, .056, 7, 1.735)], skin, flags=(1,))
        less(k, -2)
        k.loft([f(-.034, 0, .062, .068, 7, 1.56), f(-.022, 0, .084, .079, 7, 1.63), f(-.010, 0, .092, .082, 7, 1.69), f(-.006, 0, .080, .068, 7, 1.735), f(-.004, 0, .036, .032, 7, 1.765)], hair, flags=(1,))


def walkers(k, spots, h, r, tones, clear=()):
    """People at these places (x, y, which way), those too close to what is there left out."""
    for x, y, t in spots:
        if all(math.hypot(x - a, y - b) > c for a, b, c in clear):
            person(k, x, y, h, t, r, *tones)
