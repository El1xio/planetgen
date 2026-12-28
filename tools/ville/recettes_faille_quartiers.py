"""What gives the quarters of a city each a face of its own, in the city's own style (recettes.py): the port, the
refinery, the old town, the gardens, the seat of power, the hill of homes. The same words: masses split by a lit cleft
lined with bronze, slabs slid over one another, ribs that leave the walls. What grows is SHELL everywhere, as in the
other files of the style; in parc nothing else is (the program draws it there as grass and leaves), lawns too. HULL is
paint: ships, crates, a ball of the refinery."""
import math
import random
from contextlib import contextmanager
from kit import (BANDS, DECK, EMPTY, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, Solid, curve, facet, grown, lerp, oval, rect, ring, soft, square)
from mathutils import Matrix
from grammaire import (SINK, basin, cleft, clutter, fans, flute, gangway, glass_house, louvres, pad, parapet, rib_hall, saw, skylight, span, stratum, tank)
from recettes import hull, pod, rooted
from recettes_faille_blocs import bow, flight, front, on, pavilion, slab, windows
from recettes_faille_tours import about, bay, fly, gallery, spire, sweep, turned


# ---- Words ----

@contextmanager
def loose(k):
    """Set on the masses as they stand, not made one with them: small closed things by the hundred, for few triangles.
    What there is no room for stays out, the least of them first."""
    was, into = k.heaps, k.into
    k.heaps, k.into = EMPTY(), "add"
    yield k
    k.laid = getattr(k, "laid", []) + [q for h in k.heaps.values() for q in h]
    k.heaps, k.into = was, into


@contextmanager
def whole(k):
    """What goes together stays or goes together: a tree with its trunk, a roof with its posts."""
    heap, since = k.heaps[k.into], len(k.heaps[k.into])
    yield k
    some = heap[since:]
    if len(some) > 1:
        v, f = [], []
        for q in some:
            b = len(v)
            v += q.v
            f += [(tuple(i + b for i in c), m, g, uv) for c, m, g, uv in q.f]
        heap[since:] = [Solid(v, f)]


def ground(k, h, foot, tall, wall, top, s, ribs=0, walls=True):
    """The block a quarter stands on: its foot buried, its four walls to the streets, a deck."""
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * tall, h, STONE, top, foot=foot, sides=[k.style["mur"] if k.near else wall] * 4)
    c = rect(-50, 50, -50, 50)
    for i in range(4) if walls and not k.far else ():
        if k.near:
            front(k, c[i], c[(i + 1) % 4], foot, h, s + i, ribs)
        else:
            # (From the middle distance what is on the roof matters more.)
            with loose(k), k.wall(c[i], c[(i + 1) % 4]):
                k.box(0.2, 99.8, h - 4, h - 1.6, -0.4, 3.2, STONE)


def clip(o, p, n):
    """What is left of a convex outline on the side of the line through p that n points away from."""
    out = []
    for a, b in zip(o, o[1:] + o[:1]):
        da, db = ((q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1] for q in (a, b))
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
    return [q for i, q in enumerate(out) if math.dist(q, out[i - 1]) > 0.25] if len(out) > 2 else []


def inset(o, d):
    """A convex outline drawn in on all sides by d metres: nothing if it is too narrow."""
    q = list(o)
    for a, b in zip(o, o[1:] + o[:1]):
        l = math.dist(a, b)
        n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
        q = clip(q, (a[0] - n[0] * d, a[1] - n[1] * d), n)
        if len(q) < 3:
            return []
    return q


def size(o):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))) / 2


def middle(o):
    return sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o)


def part(r, o, least, lean, out):
    """Cuts a convex outline in two, again and again, by lines never quite square: the lots of an old town."""
    if size(o) < least * r.uniform(1.0, 2.1):
        out.append(o)
        return out
    a, b = max(zip(o, o[1:] + o[:1]), key=lambda q: math.dist(*q))
    for i in range(9):
        w, t = math.atan2(b[1] - a[1], b[0] - a[0]) + r.uniform(-lean, lean) * (1 + 0.2 * i), r.uniform(0.36, 0.64)
        p, n = (lerp(a[0], b[0], t), lerp(a[1], b[1], t)), (math.cos(w), math.sin(w))
        halves = clip(o, p, n), clip(o, p, (-n[0], -n[1]))
        if min(len(q) for q in halves) > 3:
            break  # (No splinters, if it can be helped.)
    if min(len(q) for q in halves) < 3 or min(map(size, halves)) < least * 0.3:
        out.append(o)
        return out
    for q in halves:
        part(r, q, least, lean, out)
    return out


def holds(o, x, y):
    """Whether a point is inside an outline."""
    odd = False
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd


def ribbon(path, w, n=0):
    """The outline of a way of some width along points of the plan."""
    q = curve(path, n) if n else path
    left, right = [], []
    for i, (x, y) in enumerate(q):
        (ax, ay), (bx, by) = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
        l = math.hypot(bx - ax, by - ay)
        u, v = (ay - by) / l * w / 2, (bx - ax) / l * w / 2
        left.append((x + u, y + v))
        right.append((x - u, y - v))
    return right + left[::-1]


def tilt(k, o, z, slope, way, thick, mat, under=None, c=None):
    """A sheet on an outline, aslant: z at its middle (or at c), falling by `slope` toward `way`."""
    c, n = c or middle(o), len(o)
    u = (math.cos(way), math.sin(way))
    at = lambda q: z - slope * ((q[0] - c[0]) * u[0] + (q[1] - c[1]) * u[1])
    v = [(*q, at(q) - thick) for q in o] + [(*q, at(q)) for q in o]
    f = [(tuple(reversed(range(n))), under or mat, 0, None), (tuple(range(n, 2 * n)), mat, 0, None)]
    k.put(v, f + [((i, (i + 1) % n, n + (i + 1) % n, n + i), mat, 0, None) for i in range(n)])


def gable(k, o, z, rise, mat, end, over=0.45):
    """A roof of two slopes on a lot of four sides (on another, one that comes to a point)."""
    if len(o) != 4:
        c = middle(o)
        return k.loft([(grown(o, over), z - 0.25), (grown(o, over), z), ([c], z + rise * 1.2)], mat, None, None, (0,))
    if math.dist(o[0], o[1]) + math.dist(o[2], o[3]) < math.dist(o[1], o[2]) + math.dist(o[3], o[0]):
        o = o[1:] + o[:1]
    o = grown(o, over)
    m = [((o[1][0] + o[2][0]) / 2, (o[1][1] + o[2][1]) / 2), ((o[0][0] + o[3][0]) / 2, (o[0][1] + o[3][1]) / 2)]
    v = [(*q, z - 0.25) for q in o] + [(*q, z) for q in o] + [(*q, z + rise) for q in m]
    k.put(v, [((3, 2, 1, 0), end, 0, None), ((0, 1, 5, 4), mat, 0, None), ((2, 3, 7, 6), mat, 0, None), ((1, 2, 6, 8, 5), end, 0, None), ((3, 0, 4, 9, 7), end, 0, None),
              ((4, 5, 8, 9), mat, 0, None), ((6, 7, 9, 8), mat, 0, None)])


def flattened(k):
    """The last solid: its faces that look up or down are unwrapped by the plan."""
    q = k.heaps[k.into][-1]
    up = lambda c: abs((q.v[c[1]] - q.v[c[0]]).cross(q.v[c[2]] - q.v[c[0]]).normalized().z) > 0.45
    q.f = [(c, m, 0, None) if g == 1 and up(c) else (c, m, g, uv) for c, m, g, uv in q.f]


def globe(k, x, y, z, r, n, m, mat, squash=1.0):
    k.lathe([(r * math.sin(PI * i / m) if 0 < i < m else 0, z - r * squash * math.cos(PI * i / m)) for i in range(m + 1)], n, mat, (x, y))


def lump(k, x, y, z0, z1, r, rnd, n=6, plain=False):
    """What grows, in one piece: a crown, a bush."""
    a, j, h = rnd.uniform(0, TAU), [rnd.uniform(0.82, 1.16) for _ in range(n)], z1 - z0
    o = lambda f, e=0.0: [(x + e + r * f * j[i] * math.cos(a + TAU * i / n), y + r * f * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    if k.near and not plain:
        k.loft([([(x, y)], z0), (o(0.95), z0 + h * 0.34), (o(0.70, 0.1 * r), z0 + h * 0.74), ([(x + 0.1 * r, y)], z1)], SHELL, None, None, (1,))
    else:
        k.loft([([(x, y)], z0), (o(1.0), z0 + h * 0.45), ([(x, y)], z1)], SHELL, None, None, (1,))


def tree(k, x, y, z, r, rnd, tall=None):
    """A tree of r metres of crown: a trunk and lumps of leaves; one in five a dark column."""
    column = rnd.random() < 0.2 if tall is None else tall
    if column:
        return lump(k, x, y, z - 0.3, z + r * 4.2, r * 0.55, rnd, k.by(6, 4, 3))
    h = r * rnd.uniform(0.8, 1.2)
    if not k.near:
        return lump(k, x, y, z + h * 0.35, z + h + r * 1.2, r * 1.05, rnd, k.by(6, 5, 4))
    with whole(k):
        k.loft([(ring(x, y, r * 0.11, 3), z - 0.3), (ring(x, y, r * 0.07, 3), z + h + r * 0.3)], TRIM, TRIM, TRIM)
        lump(k, x, y, z + h * 0.75, z + h + r * 1.3, r * 0.92, rnd)
        a = rnd.uniform(0, TAU)
        lump(k, x + r * 0.66 * math.cos(a), y + r * 0.66 * math.sin(a), z + h * 0.7, z + h + r * 0.75, r * 0.6, rnd, 5)


def planted(k, p, z, r, trees=1, h=0.8):
    """A bed on a roof: a kerb, what grows in it."""
    k.box(*p, z - SINK, z + h, STONE, DECK)
    w, d = p[1] - p[0], p[3] - p[2]
    for i in range(trees):
        f = (i + r.uniform(0.3, 0.7)) / trees
        q = (lerp(p[0], p[1], f), lerp(p[2], p[3], r.uniform(0.35, 0.65))) if w > d else (lerp(p[0], p[1], r.uniform(0.35, 0.65)), lerp(p[2], p[3], f))
        t = min(max(min(w, d) * 0.5, 1.2), 3.2) * r.uniform(0.8, 1.15)
        tree(k, *q, z + h, t, r) if k.near and t > 1.5 else lump(k, *q, z + h * 0.7, z + h + t * 1.6, t, r, 5)


def bulb(k, x, y, z, a=0.35):
    k.box(x - a / 2, x + a / 2, y - a / 2, y + a / 2, z, z + a, LAMP)


def lamps(k, o, z, every, a=0.4, up=0.0):
    """Lights along an outline."""
    if not k.near:
        return
    for p, q in zip(o, o[1:] + o[:1]):
        n = max(1, round(math.dist(p, q) / every))
        for i in range(n):
            x, y = lerp(p[0], q[0], i / n), lerp(p[1], q[1], i / n)
            k.box(x - a / 2, x + a / 2, y - a / 2, y + a / 2, z - SINK, z + 0.45 + up, LAMP)


def dish(k, x, y, z, r, turn, up=0.7):
    """A dish on its foot, looking out and up."""
    k.box(x - r * 0.12, x + r * 0.12, y - r * 0.12, y + r * 0.12, z - SINK, z + r * 1.1, TRIM)
    with k.at(x, y, z + r * 1.1, turn), k.frame(Matrix.Rotation(PI / 2 - up, 4, "Y")):
        k.lathe([(0, 0), (r * 0.55, r * 0.09), (r, r * 0.36), (r * 0.95, r * 0.40), (0, r * 0.12)], k.by(12, 6, 4), [SHELL, SHELL, TRIM, STONE], flags=(1, 1, 0, 1))
        if k.near:
            k.box(-r * 0.04, r * 0.04, -r * 0.04, r * 0.04, r * 0.1, r * 0.7, TRIM)


# ---- The port ----

def deck(k, c, r, n, z0, z, seed=0, turn=0.0, neck=0.6, lit=True):
    """A landing deck: a broad table on a drum, its brackets, its rings and marks laid in its floor, lights at its edge."""
    o = ring(*c, r, n, turn)
    round_ = 1 if n > 12 else 0
    if k.far:
        with k.heap("body"):
            return k.loft([(about(o, neck, c), z0 - 1), (o, z - 3), (o, z)], [PLATES, STONE], DECK, TRIM)
    if not k.near:
        k.loft([(about(o, neck, c), z0 - 1), (about(o, neck, c), z - 6.5), (o, z - 1.6), (o, z)], [PLATES, TRIM, STONE], DECK, TRIM, (round_,))
        return k.inlay(z, DECK, [(about(o, 0.60, c), PLATES)])
    k.loft([(about(o, neck, c), z0 - 1), (about(o, neck, c), z - 6.5), (about(o, 0.965, c), z - 2.6), (about(o, 0.985, c), z - 2.4), (o, z - 1.4), (o, z)], [PLATES, TRIM, STONE, STONE, STONE], DECK, TRIM, (round_,))
    q = random.Random(seed)
    circle = lambda f, m: (about(o, f, c), m)
    marks = [circle(0.93, STONE), circle(0.89, DECK), circle(0.60, TRIM), circle(0.565, PLATES)]
    a0 = q.uniform(0, TAU)
    if k.near:
        marks += [circle(0.30, STONE), circle(0.262, PLATES)]
        for i in range(6):
            # Short strokes from ring to ring; a line of light by which ships come in.
            a = a0 + TAU * i / 6
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            w = r * (0.030 if i % 2 else 0.055)
            at = lambda f, g: (c[0] + u[0] * f * r + v[0] * g, c[1] + u[1] * f * r + v[1] * g)
            marks.append(([at(0.64, -w), at(0.84, -w), at(0.84, w), at(0.64, w)], STONE if i % 2 else TRIM))
        u, v = (math.cos(a0 + 0.2), math.sin(a0 + 0.2)), (-math.sin(a0 + 0.2), math.cos(a0 + 0.2))
        at = lambda f, g: (c[0] + u[0] * f * r + v[0] * g, c[1] + u[1] * f * r + v[1] * g)
        for g in (-0.36, 0.36):
            marks.append(([at(-0.50, g * r - 0.22), at(0.50, g * r - 0.22), at(0.50, g * r + 0.22), at(-0.50, g * r + 0.22)], LAMP if lit else STONE))
    k.inlay(z, DECK, marks)
    m = k.by(max(5, round(r * 0.42)), max(3, round(r * 0.16)), 0)
    for i in range(m):
        # Brackets of bronze that carry its edge.
        a = a0 + TAU * i / m
        u = (math.cos(a), math.sin(a))
        way = [(neck - 0.02, z0 - 0.5), (neck + 0.02, z - 10 if z - 10 > z0 + 1 else z0 + 1), (0.93, z - 2.9)]
        k.beam([(c[0] + u[0] * f * r, c[1] + u[1] * f * r, w) for f, w in way], k.by(0.9, 1.4, 1), [2.2, 2.0, 1.0], TRIM, (-u[1], u[0], 0))
    with loose(k):
        lamps(k, about(o, 0.965, c), z, 7.0 if n > 12 else 6.0)


def ship(k, x, y, z, turn, l, seed, broad=0.27):
    """A working craft on its legs, its nose to its +x: a plain box of a hull, plates over its back, engines on its flanks."""
    r = random.Random(seed)
    w, h = l * broad / 2, l * 0.17
    with loose(k), k.at(x, y, z, turn):
        if k.far:
            return hull(k, [(-l / 2, w, 1, 1 + h, 0), (l / 2, w * 0.4, 1.5, 1 + h * 0.7, 0)], HULL)
        f = [(-0.50, 0.80, 0.18, 0.88), (-0.44, 1.0, 0.0, 1.0), (0.12, 1.0, 0.0, 1.0), (0.32, 0.80, 0.05, 0.86), (0.45, 0.46, 0.22, 0.66), (0.50, 0.24, 0.32, 0.54)]
        hull(k, [(l * a, w * b, 1.4 + h * c, 1.4 + h * d, l * 0.012 * max(0, a) * 4) for a, b, c, d in (f if k.near else f[::2] + f[-1:])], HULL, 0.45, k.by(2, 1, 1))
        top = 1.4 + h
        k.box(l * 0.10, l * 0.27, -w * 0.30, w * 0.62, top - 0.5, top + l * 0.045, BANDS, HULL)
        for g in (-1, 1):
            pod(k, -l * (0.56 if g > 0 else 0.53), -l * 0.20, g * (w + l * 0.045), 1.4 + h * 0.55, l * 0.052, k.by(8, 5, 3))
        if not k.near:
            return
        for i in range(4):
            a = -0.42 + 0.125 * i
            k.box(l * a, l * (a + 0.10), -w * 0.74, w * r.uniform(0.3, 0.74), top - 0.4, top + l * r.uniform(0.010, 0.036), r.choice((PLATES, MACHINE, HULL)), r.choice((ROOF, TRIM)))
        for a in (-0.40, -0.13, 0.13):
            k.box(l * a - 0.35, l * a + 0.35, -w * 1.03, w * 1.03, 1.4 + h * 0.12, top + 0.22, TRIM)
        for a in (-0.36, 0.05, 0.30):
            for g in (-1, 1):
                k.bar((l * a, g * w * 0.55, 1.7), (l * a + 0.3, g * w * (0.95 if a < 0.2 else 0.6), 0.0), 0.35, 0.45, TRIM)
                k.box(l * a - 0.4, l * a + 1.0, g * w * (0.95 if a < 0.2 else 0.6) - 0.5, g * w * (0.95 if a < 0.2 else 0.6) + 0.5, -0.1, 0.22, TRIM)
        k.box(l * 0.22, l * 0.36, -w * 0.4, w * 0.4, 1.4 + h * 0.58, 1.4 + h * 0.72, LAMP)
        # Its ramp is down.
        k.bar((-l * 0.12, -w * 0.9, 1.8), (-l * 0.12, -w * 0.9 - 4.2, 0.05), 3.0, 0.25, PLATES)


def post(k, x, y, z, turn, reach=5.0):
    """A fuel post: a cabinet, its arm and the hose that hangs from it."""
    with loose(k), k.at(x, y, z, turn):
        k.box(-1.1, 1.1, -0.8, 0.8, -SINK, 2.6, MACHINE, TRIM)
        if k.near:
            k.box(-0.8, -0.5, -0.3, 0.3, 2.3, 5.2, TRIM)
            k.box(-0.9, reach, -0.18, 0.18, 4.8, 5.15, TRIM)
            k.pipe([(reach - 0.4, 0, 5.0), (reach + 0.2, 0, 2.6), (reach - 0.9, 0, 0.5), (0.9, 0, 0.35)], 0.16, 4, TRIM)
            k.box(-0.9, 0.9, -0.95, -0.75, 1.5, 1.9, LAMP)


def port1(k, p, s):
    """A field of landing decks at four heights over a service floor, a cleft full of mains between them; one lift
    serves them all by its gangways."""
    h = 33.0
    ground(k, h, 13, 70, PLATES, ROOF, s + 1)
    # (From afar the cleft is a dark line.)
    a, b, c, d = (-17, -16), (31, 29), (33.5, -32), (-34, 34.5)
    if k.far:
        k.inlay(h, ROOF, [(turned(rect(-49, 49, -3.4, 3.4), -0.17, (0, 12.6)), TRIM)])
    with k.at(0, 12.6, 0, -0.17):
        if not k.far:
            cleft(k, (-58, 58, -3.4, 3.4), 15, h, 16)
        for y, z, t in ((-1.6, 17, 1.3), (1.7, 16.6, 1.1), (0.3, 20.5, 0.8))[: k.by(3, 0, 0)]:
            k.pipe([(-51, y, z), (51, y, z)], t, 7, SHELL)
    deck(k, a, 29.5, k.by(28, 14, 6), h, 44, s + 11)
    deck(k, b, 18.4, k.by(8, 8, 5), h, 51, s + 12, 0.25)
    deck(k, c, 15.2, k.by(20, 9, 4), h, 40.6, s + 13)
    deck(k, d, 13.4, k.by(6, 6, 4), h, 53.6, s + 14, 0.1, 0.42)
    ship(k, -19, -19, 44, 0.62, 35, s + 21)
    ship(k, 30, 30, 51, 2.3, 17, s + 22, 0.34)
    # The lift, its cabin of glass, a gangway to each deck.
    x, y = 18.5, -7.5
    if k.far:
        with k.heap("body"):
            return k.box(x - 4, x + 4, y - 4, y + 4, h - 1, 63, BANDS, ROOF)
    glass_house(k, x, y, 4.2, h, 62, 6, 0.2, 0.3)
    k.mast(x + 2.6, y + 2.6, h - SINK, 0.4, 69.6 - h)
    gangway(k, (x - 3.4, y - 1), (11.4, -12), 44.4, 3.0)
    gangway(k, (x + 1.6, y + 3), (25.6, 13.4), 51.4, 3.0)
    span(k, (x + 1.4, y - 3), (26.6, -20.4), 40.5, 3.4, 1.2)
    # Stairs and a slab house by the high deck; the stores of the service floor.
    stratum(k, (-49, -40.5, 6.6, 15), h, h + 4)
    stratum(k, (-15, 11, 40, 49), h, h + 5)
    stratum(k, (-11, 5, 38.4, 47.4), h + 5, h + 9.4)
    for i, (x, y, t, up) in enumerate(((-13, 30, 4.4, 8), (-3, 32.4, 3.4, 11), (5.6, 30, 4.0, 6.5), (-6.4, 23.6, 2.8, 7), (3.4, 22.6, 2.4, 5))):
        if k.near or i < 3:
            with loose(k):
                tank(k, x, y, t, h, up)
    if not k.far:
        parapet(k, [(-18.6, 19.6), (10, 17.4), (10.6, 36.6), (-18.6, 36.6)], h, 1.3, 0.5)
        with loose(k):
            for i, q in enumerate(((-49, -41, -49, -36), (6, 18, -49, -42), (40.5, 49, -14, 4), (-49, -44, 25, 33), (18, 28, 45.6, 49.4))):
                clutter(k, q, h, 5, 3, s + 31 + i, False)
    for x, y, z, t in ((-38, -29, 44, 0.6), (-6, 4, 44, -2.2), (4.6, -31, 44, 2.6), (20, 21, 51, 0.8), (40, 22, 51, 2.4), (26, -39, 40.6, 0.7), (40, -24, 40.6, -2.2))[: k.by(7, 3, 0)]:
        post(k, x, y, z, t)
    r = random.Random(s)
    if k.near:
        with loose(k):
            # Crates and carts on the decks, near their edges; pits of light under the great one.
            for c0, q, z in ((a, 24, 44), (b, 14, 51), (c, 11.6, 40.6)):
                t0 = r.uniform(0, TAU)
                for i in range(9):
                    t = t0 + 0.11 * i + (2.6 if i > 4 else 0)
                    e = r.uniform(0.7, 1.4)
                    with k.at(c0[0] + (q - 1.5 * (i % 2)) * math.cos(t), c0[1] + (q - 1.5 * (i % 2)) * math.sin(t), z, t):
                        k.box(-e, e, -0.7, 0.7, -SINK, r.uniform(0.8, 2.0), r.choice((HULL, MACHINE, PLATES)), TRIM)
            for i in range(14):
                t = TAU * i / 14
                x, y = on(a, 26, math.degrees(t))
                if y < 8:
                    k.box(x - 0.8, x + 0.8, y - 0.8, y + 0.8, h - 0.1, h + 0.25, LAMP)
            for x, y in ((-46, -8), (-46, -2), (15.6, -36), (15.6, -31), (46, 8), (13, 45)):
                k.box(x - 1.6, x + 1.6, y - 1.1, y + 1.1, h - SINK, h + r.uniform(1.4, 2.8), r.choice((MACHINE, HULL)), TRIM)
    for x, y, t in ((-48, -48, 9), (48, 48, 8), (48.6, -48.4, 7))[: k.by(3, 0, 0)]:
        k.mast(x, y, h - SINK, 0.35, t)


def hall(k, p, z, eave, rise, seed, doors=(), wall=PLATES, every=7.0, roof="ribs"):
    """A long hall. doors: (side, where along it, width, height, how far open): great leaves that slide, light behind."""
    x0, x1, y0, y1 = p
    o = rect(*p)
    if k.far:
        with k.heap("body"):
            c = grown(o, -0.27 * min(x1 - x0, y1 - y0)) if rise > 6 else o
            return k.loft([(o, z - 1), (o, eave + rise * 0.3), (c, eave + rise)], [wall, SHELL], SHELL, TRIM) if rise > 6 else k.box(*p, z - 1, eave + rise * 0.6, wall, SHELL)
    with k.part():
        with k.heap("body"):
            k.prism(o, z - 1, eave, wall, ROOF, bevel=0.3)
        for n, at, w, high, open_ in doors:
            a, b = o[n], o[(n + 1) % 4]
            l = math.dist(a, b)
            with k.wall(a, b):
                x = l * at
                with k.heap("cut"):
                    k.plate(rect(x - w / 2, x + w / 2, z + 0.12, z + high), -5.0, 0.6, TRIM, BANDS)
                with k.heap("last"):
                    k.box(x - w / 2 - 1.2, x + w / 2 + 1.2, z + high - 0.1, z + high + 1.3, -0.4, 1.4, TRIM)
                    k.box(x - w * 0.4, x + w * 0.4, z + high - 1.4, z + high - 0.9, -5.3, -4.4, LAMP)
                    m = k.by(4, 2, 1)
                    for i in range(m):
                        # Its leaves, some drawn back over the wall.
                        f = x - w / 2 + w * i / m
                        if (i + 0.5) / m < open_:
                            f -= w * open_ * 0.94
                        k.box(max(f, 0.3), f + w / m + 0.3, z + 0.3, z + high + 0.4 - 0.05 * i, -0.4 if i % 2 else -0.2, 0.45 if i % 2 else 0.85, (PLATES, SHELL)[i % 2])
    if roof == "ribs":
        rib_hall(k, (x0 - 0.4, x1 + 0.4, y0 + 0.6, y1 - 0.6), eave, rise, every, 0.8, 1.2, eave - z - 1)
    elif roof == "saw":
        saw(k, (x0 + 1, x1 - 1, y0 + 1, y1 - 1), eave, rise, k.by(max(3, round((x1 - x0) / 6)), 3, 0))


def crates(k, x, y, z, nx, ny, most, r, along=True, l=6.1):
    """Stacks of freight, row by row, no two of a height."""
    a, b, c = (l, 2.45, 2.6) if along else (2.45, l, 2.6)
    if not k.near:
        for i in range(nx) if along else range(ny):
            m = r.randint(max(1, most - 2), most)
            q = (x + i * (a + 0.5), x + i * (a + 0.5) + a, y, y + ny * (b + 0.35)) if along else (x, x + nx * (a + 0.35), y + i * (b + 0.5), y + i * (b + 0.5) + b)
            k.box(*q, z - SINK, z + m * c * 0.85, r.choice((HULL, PLATES, MACHINE)), r.choice((HULL, ROOF, SHELL)))
        return
    for i in range(nx):
        for j in range(ny):
            m = r.randint(0 if r.random() < 0.25 else 1, most)
            u, v = x + i * (a + (0.5 if along else 0.35)), y + j * (b + (0.35 if along else 0.5))
            for q in range(m):
                e, g = r.uniform(-0.12, 0.12), r.uniform(-0.08, 0.08)
                mat = r.choice((HULL, HULL, PLATES, MACHINE, SHELL, TRIM))
                k.box(u + e, u + e + a, v + g, v + g + b, z + q * c + 0.03, z + (q + 1) * c - 0.05, mat, mat if mat != PLATES else ROOF)


def gantry(k, x0, x1, y, z, up, deep, at, load=True):
    """A crane on rails that spans a yard: two frames, twin girders with their lattice, a cab, what hangs from it."""
    with loose(k):
        for x in (x0, x1):
            for g in (-1, 1):
                k.bar((x, y + g * deep, z), (x, y + g * deep * 0.55, z + up), k.by(0.8, 1.2, 1), 0.9, TRIM)
            k.box(x - 0.5, x + 0.5, y - deep - 1.2, y + deep + 1.2, z + 0.3, z + 1.3, TRIM)
            if k.near:
                k.box(x - 0.35, x + 0.35, y - deep * 0.8, y + deep * 0.8, z + up * 0.42, z + up * 0.42 + 0.7, TRIM)
        for g in (-1, 1):
            u = y + g * deep * 0.5
            k.box(x0 - 5, x1 + 5, u - 0.35, u + 0.35, z + up - 0.2, z + up + 0.6, TRIM)
            if k.near:
                k.box(x0 - 4, x1 + 4, u - 0.25, u + 0.25, z + up + 2.2, z + up + 2.7, TRIM)
                n = 10
                for i in range(n):
                    a, b = lerp(x0 - 4, x1 + 4, i / n), lerp(x0 - 4, x1 + 4, (i + 1) / n)
                    k.bar((a, u, z + up + (0.4 if i % 2 else 2.4)), (b, u, z + up + (2.4 if i % 2 else 0.4)), 0.25, 0.25, TRIM)
        x = lerp(x0, x1, at)
        k.box(x - 1.8, x + 1.8, y - deep * 0.5 - 0.8, y + deep * 0.5 + 0.8, z + up + 0.7, z + up + 2.0, MACHINE, TRIM)
        k.box(x + 1.6, x + 3.6, y - 1.1, y + 1.1, z + up - 2.6, z + up + 0.1, BANDS, HULL)
        if load:
            for g in (-1, 1) if k.near else ():
                k.box(x - 0.08, x + 0.08, y + g * 1.4 - 0.08, y + g * 1.4 + 0.08, z + up * 0.62, z + up + 1, TRIM)
            k.box(x - 1.3, x + 1.3, y - 3.05, y + 3.05, z + up * 0.62 - 2.4, z + up * 0.62 + 0.2, HULL)


def port2(k, p, s):
    """The freight yards: long halls with great sliding doors, aprons, stacks of crates under a crane, a cleft that
    lets the trains through."""
    h, r = 38.0, random.Random(s)
    ground(k, h, 14, 80, PLATES, DECK, s + 1)
    cleft(k, (1.5, 11.5, -54, 54), 25, h, 40)
    doors = [(0, 0.52, 19, 9.5, 0.55), (3, 0.24, 13, 8, 0.3), (3, 0.62, 13, 8, 0.75)]
    hall(k, (-47, -20, -26, 47), h, 50, 11, s + 11, doors[: k.by(3, 2, 0)], every=6.4)
    hall(k, (-18.6, -1.5, 3, 47), h, 46.5, 4.2, s + 12, [(0, 0.5, 11, 6.6, 0.5)], roof="saw")
    hall(k, (15.5, 48, 25, 47.5), h, 51, 0, s + 13, [(0, 0.2, 8.4, 9.6, 0.0), (0, 0.5, 8.4, 9.6, 1.0), (0, 0.8, 8.4, 9.6, 0.4)][: k.by(3, 1, 0)], wall=BANDS if k.far else PLATES, roof="")
    if k.far:
        with k.heap("body"):
            k.box(23, 45, 31, 46, 50, 60.6, PLATES, ROOF)
            for x0, x1, y0, y1, t, m in ((15, 31, -46, -26, 47, HULL), (34, 48, -44, -14, 44.5, MACHINE), (16, 30, -18, 8, 43.6, PLATES)):
                k.box(x0, x1, y0, y1, h - 1, t, m, m if m == HULL else ROOF)
        with loose(k):
            for y in (-13,):
                k.box(11, 51, y - 2, y + 2, h + 16.4, h + 20.6, TRIM)
        return
    stratum(k, (17, 46.5, 28, 46.5), 51, 55.4)
    stratum(k, (21, 40, 31, 44), 55.4, 59)
    clutter(k, (23, 38, 33, 42), 59, 5, 2.2, s + 21, False)
    # The floor: lanes, bays, a line of light along the cleft; rails for the crane.
    lines = [(rect(-49, 0, -29.4, -28.8), STONE), (rect(-49, 0, -48, -47.4), STONE)] + [(rect(x, x + 0.5, -47, -29.4), STONE) for x in (-41, -33, -25, -17, -9)]
    lines += [(rect(12.6, 13.0, -49, 22), LAMP), (rect(14.6, 15.2, -48, 22), TRIM), (rect(48.2, 48.8, -48, 22), TRIM)] + [(rect(16, 47, y, y + 0.4), STONE) for y in (-24.2, 1.2, 21.4)]
    k.inlay(h, DECK, lines if k.near else lines[:1] + lines[7:8])
    with loose(k):
        crates(k, 16.6, -47, h, 4, 8, 4, r)
        crates(k, 16.6, -22.6, h, 4, 5, 3, r)
        crates(k, 43.6, -47, h, 1, 3, 3, r, False)
        crates(k, 36, -7.4, h, 4, 1, 2, r, False)
        crates(k, 16.6, 3.4, h, 3, 5, 3, r)
        crates(k, 37, 9, h, 1, 4, 2, r)
        crates(k, -48.4, -46, h, 2, 2, 2, r)
        crates(k, -17.6, -8.4, h, 2, 3, 2, r)
        if k.near:
            # Trains in the cleft.
            for x, y0, n in ((4.2, -46, 5), (8.6, -14, 5)):
                k.box(x - 1.0, x - 0.75, -50, 50, 24.8, 25.3, TRIM)
                k.box(x + 0.75, x + 1.0, -50, 50, 24.8, 25.3, TRIM)
                for i in range(n):
                    y = y0 + 11.4 * i
                    k.box(x - 1.5, x + 1.5, y, y + 10.6, 25.5, 26.4, TRIM)
                    k.box(x - 1.4, x + 1.4, y + 0.3, y + 10.3, 26.4, r.uniform(28, 29.4), r.choice((HULL, PLATES, MACHINE)), r.choice((ROOF, HULL)))
            for x, y in ((-12, -24), (-7, -20), (-30, -38), (-28.6, -44), (13.8, 12)):
                # Carts.
                k.box(x - 1.6, x + 1.6, y - 0.9, y + 0.9, h + 0.3, h + 1.1, MACHINE, TRIM)
                k.box(x - 1.6, x - 0.5, y - 0.8, y + 0.8, h + 1.0, h + 2.1, HULL)
            for x in (-37, -29, -21, -13, -5):
                k.box(x - 0.2, x + 0.2, -48.6, -48.2, h - SINK, h + 6, TRIM)
                k.box(x - 1.0, x + 1.0, -48.8, -48.0, h + 6, h + 6.4, LAMP)
    ship(k, -29, -38, h, 0.12, 19, s + 31, 0.36)
    gantry(k, 14.9, 48.5, -13, h, 18, 5.0, 0.36)
    if k.near:
        gantry(k, 14.9, 48.5, 13, h, 14.5, 4.2, 0.74, False)
    # A tall crane in the corner, its arm out over the street of rails.
    x, y = -8, -4.5
    k.box(x - 1.3, x + 1.3, y - 1.3, y + 1.3, h - SINK, 74, TRIM)
    with loose(k):
        with k.at(x, y, 0, -0.5):
            k.box(-13, 31, -0.7, 0.7, 73.4, 75, TRIM)
            k.box(-12.6, -7, -1.6, 1.6, 71.6, 74.2, MACHINE)
            k.box(1.2, 3.8, -2.6, 0, 70, 73.2, BANDS, HULL)
            if k.near:
                k.bar((0, 0, 79.4), (24, 0, 75), 0.3, 0.3, TRIM)
                k.bar((0, 0, 79.4), (-11, 0, 75), 0.3, 0.3, TRIM)
                k.bar((0, 0, 74), (0, 0, 79.6), 0.7, 0.7, TRIM)
                k.box(26, 26.2, -0.1, 0.1, 52, 73.6, TRIM)
                k.box(25, 27.2, -1.2, 1.2, 50, 52.2, HULL)
    for y in (-30, -4, 18) if k.near else (-4,):
        span(k, (0.4, y), (12.4, y + 1), h + 0.3, 4.4, 1.2)
    fans(k, (-15, -4, 47.6, 49.4), h)


# ---- The refinery ----

def sphere(k, x, y, r, z, seed, legs=7, mat=SHELL):
    """A great ball on its legs, a walk round its waist and a stair up to it."""
    q, c = random.Random(seed), z + r * 1.22
    if k.far:
        with loose(k):
            return k.lathe([(0, z - 1), (r * 0.9, c - r * 0.5), (r * 0.94, c + r * 0.45), (0, c + r * 1.05)], 5, mat, (x, y))
    with loose(k):
        globe(k, x, y, c, r, k.by(14 if r > 8 else 12, 7, 5), k.by(8, 4, 3), mat)
        if not k.near:
            return k.box(x - r * 0.4, x + r * 0.4, y - r * 0.4, y + r * 0.4, z - SINK, c - r * 0.6, TRIM)
        for i in range(legs):
            a, b = TAU * i / legs + 0.2, TAU * (i + 1) / legs + 0.2
            p = (x + math.cos(a) * r * 0.94, y + math.sin(a) * r * 0.94)
            k.bar((*p, z - SINK), (*p, c), 0.75, 0.75, TRIM)
            k.bar((*p, z + 0.6), (x + math.cos(b) * r * 0.94, y + math.sin(b) * r * 0.94, c - r * 0.25), 0.25, 0.25, TRIM)
        k.lathe([(0, z - SINK), (r * 0.16, z - SINK), (r * 0.12, c - r * 0.9), (0, c - r * 0.9)], 5, TRIM, (x, y))
        n = 14 if r > 8 else 12
        k.hoop([(r * 0.985, c - 0.3), (r + 1.3, c - 0.3), (r + 1.3, c), (r * 0.985, c)], n, [TRIM, TRIM, DECK, TRIM], (x, y))
        k.hoop([(r + 1.15, c - 0.1), (r + 1.3, c - 0.1), (r + 1.22, c + 1.0)], n, TRIM, (x, y))
        k.lathe([(0, c + r * 0.96), (r * 0.2, c + r * 0.96), (r * 0.2, c + r + 0.9), (0, c + r + 1.1)], 6, TRIM, (x, y))
        stair(k, x, y, r + 2.0, z, c, q.uniform(0, TAU), 1.1)


def stair(k, x, y, d, z0, z1, a, turn):
    """Treads that wind up round something."""
    n = max(5, round((z1 - z0) / 1.5))
    for i in range(n):
        w = a + turn * i / n
        with k.at(x + d * math.cos(w), y + d * math.sin(w), 0, w + PI / 2):
            e = d * turn / n * 0.52
            k.box(-e, e, -0.7, 0.7, lerp(z0, z1, (i + 1) / n) - 0.28, lerp(z0, z1, (i + 1) / n), TRIM, DECK)


def drum(k, x, y, r, z, up, seed, top="cone", mat=SHELL):
    """A storage tank: belts round its plates, a stair that winds up it, a roof in a cone, a dome, or one that floats."""
    n, t, q = k.by(max(9, min(22, round(6 + r))), 8 if r > 6 else 6, 5 if r < 12 else 7), z + up, random.Random(seed)
    cap = r * {"cone": 0.17, "dome": 0.42, "float": 0.0}[top]
    if k.far or not k.near and top != "float":
        with loose(k):
            return k.lathe([(0, z - 1), (r, z - 1), (r, t), (0, t + cap)], n, [TRIM, mat, ROOF if top == "float" else mat], (x, y), flags=(0, 0, 0) if k.far else (1,))
    with loose(k):
        belts = [(r, z - SINK)] + [(r, z + up * f + e) for f in ((0.32, 0.64) if up > 9 else (0.5,)) for e in (0, 0.55)] if k.near else [(r, z - SINK)]
        side = [TRIM] + [mat, TRIM] * ((len(belts) - 1) // 2) + [mat]
        if top == "float":
            k.lathe([(0, z - SINK)] + belts + [(r, t - 0.5), (r + 0.5, t - 0.5), (r + 0.5, t), (r - 0.5, t), (r - 0.5, t - up * 0.34), (0, t - up * 0.34)], n, side + [TRIM, TRIM, STONE, PLATES, ROOF], (x, y), ROOF)
        elif top == "dome":
            k.lathe([(0, z - SINK)] + belts + [(r, t), (r * 0.78, t + r * 0.24), (r * 0.42, t + r * 0.38), (0, t + cap)], n, side + [mat], (x, y))
        else:
            k.lathe([(0, z - SINK)] + belts + [(r, t), (r + 0.35, t), (r + 0.35, t + 0.4), (0, t + 0.4 + cap)], n, side + [TRIM, TRIM, STONE], (x, y))
        if not k.near:
            return
        if r > 4.5:
            stair(k, x, y, r + 0.75, z, t, q.uniform(0, TAU), min(up * 1.3 / r, 5.0))
        if top == "float":
            k.bar((x - r * 0.95, y, t + 0.2), (x + r * 0.1, y, t - up * 0.34 + 0.3), 1.0, 0.25, TRIM)
            for i in range(9):
                # What holds its roof up when it is empty.
                w = TAU * i / 9
                k.box(x + r * 0.62 * math.cos(w) - 0.3, x + r * 0.62 * math.cos(w) + 0.3, y + r * 0.62 * math.sin(w) - 0.3, y + r * 0.62 * math.sin(w) + 0.3, t - up * 0.36, t - up * 0.34 + 0.9, TRIM)
        else:
            w = q.uniform(0, TAU)
            u, v = x + r * 0.5 * math.cos(w), y + r * 0.5 * math.sin(w)
            k.box(u - 0.6, u + 0.6, v - 0.6, v + 0.6, t, t + cap + 1.2, MACHINE, TRIM)


def column(k, x, y, r, z, top, seed, mat=SHELL):
    """A still: a tall pipe of three widths, its walks, its ladder, the pipe that comes down from its head."""
    q, h = random.Random(seed), top - z
    with loose(k):
        if not k.near:
            return k.lathe([(0, z - 1), (r * 1.2, z - 1), (r * 1.05, top - r), (0, top)], k.by(6, 5, 3), [TRIM, mat], (x, y), flags=(0,))
        m = z + h * 0.42
        k.lathe([(0, z - SINK), (r * 1.6, z - SINK), (r * 1.25, z + h * 0.09), (r * 1.25, m), (r, m + h * 0.04), (r, top - r * 0.8), (r * 0.6, top - r * 0.2), (0, top)], 10 if r > 2 else 8, [TRIM, STONE, mat, TRIM, mat], (x, y))
        a = q.uniform(0, TAU)
        u, v = math.cos(a), math.sin(a)
        for i in range(4):
            c = z + h * (0.22 + 0.2 * i)
            e, b = r * (1.25 if c < m + 1 else 1.0), a + 1.2 + 2.1 * i
            k.hoop([(e - 0.15, c), (e + 1.5, c), (e + 1.5, c + 0.25), (e - 0.15, c + 0.25)], 6, [TRIM, TRIM, DECK, TRIM], (x, y), (b, b + 4.0))
            k.hoop([(e + 1.36, c + 0.1), (e + 1.5, c + 0.1), (e + 1.43, c + 1.25)], 6, TRIM, (x, y), (b, b + 4.0))
        e = r * 1.25 + 0.6
        k.pipe([(x, y, top - 0.6), (x, y, top + 0.9), (x + u * (e + 0.6), y + v * (e + 0.6), top + 0.9), (x + u * (e + 0.6), y + v * (e + 0.6), z + 1)], 0.42, 5, TRIM)
        k.bar((x - u * e, y - v * e, z), (x - u * e, y - v * e, top - r), 0.7, 0.16, TRIM)
        bulb(k, x + 0.5, y, top - 0.2, 0.6)


def rack(k, a, b, z, up, pipes, seed, every=9.0):
    """A bed of pipes on trestles from a to b."""
    if k.far:
        return
    q, l = random.Random(seed), math.dist(a, b)
    w = 1.7 * pipes / 2 + 0.6
    with loose(k), k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            return k.box(0, l, -w, w, z + up, z + up + 1.2, SHELL)
        for i in range(pipes):
            t, y = q.uniform(0.34, 0.68), -w + 1.4 + 1.7 * i
            k.pipe([(0, y, z + up + 0.7 + t), (l, y, z + up + 0.7 + t)], t, 6, (SHELL, TRIM, SHELL, STONE)[i % 4])
        n = max(1, round(l / every))
        for i in range(n + 1):
            x = lerp(0.8, l - 0.8, i / n)
            for g in (-1, 1):
                k.box(x - 0.3, x + 0.3, g * (w - 0.3) - 0.3, g * (w - 0.3) + 0.3, z - SINK, z + up + 2.2, TRIM)
            k.box(x - 0.35, x + 0.35, -w, w, z + up, z + up + 0.75, TRIM)


def bullet(k, x, y, l, r, z, turn=0.0, mat=SHELL):
    """A tank lying on two saddles."""
    with loose(k), k.at(x, y, z, turn):
        with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, r + 1.1), (0, 0, 0, 1)))):
            k.lathe([(0, -l / 2 - r * 0.5), (r * 0.75, -l / 2 - r * 0.3), (r, -l / 2), (r, l / 2), (r * 0.75, l / 2 + r * 0.3), (0, l / 2 + r * 0.5)] if k.near else [(0, -l / 2 - r * 0.4), (r, -l / 2), (r, l / 2), (0, l / 2 + r * 0.4)], k.by(9, 5, 4), mat)
        for g in (-0.3, 0.3) if k.near else ():
            k.box(l * g - 0.4, l * g + 0.4, -r * 0.8, r * 0.8, -SINK, 1.1 + r * 0.4, STONE)
        if k.near:
            k.box(-l * 0.42, l * 0.42, -0.5, 0.5, 2 * r + 0.9, 2 * r + 1.35, TRIM, DECK)
            k.pipe([(l * 0.2, 0, 2 * r + 1), (l * 0.2, 0, 2 * r + 2.4), (l * 0.2, r + 1.4, 2 * r + 2.4), (l * 0.2, r + 1.4, 0)], 0.25, 4, TRIM)


def cuves(k, p, s):
    """The refinery: balls, drums and stills of every size crowded in their pens, beds of pipes over them, the cleft
    full of mains under them, a flare in the corner."""
    h = 31.0
    ground(k, h, 13, 80, PLATES, ROOF, s + 1)
    with k.at(0, 9, 0, 0.09):
        if k.far:
            k.inlay(h, ROOF, [(turned(rect(-49.8, 49.8, 5.4, 12), 0.09), TRIM)])
        else:
            cleft(k, (-58, 58, -3.8, 3.2), 16, h, 14)
        for y, z, t in ((-2, 18, 1.5), (1.3, 17.6, 1.2), (-0.6, 21.6, 0.9), (2, 22.4, 0.6))[: k.by(4, 0, 0)]:
            k.pipe([(-51, y, z), (51, y, z)], t, 7, SHELL)
    if not k.far:
        for x0, x1, y0, y1, up, m in ((-48.6, -16.4, -48.6, -15.4, 1.6, DECK), (7, 48.6, -48.6, -9.6, 2.2, STONE), (12, 49, 16.4, 48.6, 1.2, DECK)):
            # The pens: a low wall round what might leak, their floors.
            k.inlay(h, ROOF, [(rect(x0 + 0.4, x1 - 0.4, y0 + 0.4, y1 - 0.4), m)])
            parapet(k, rect(x0, x1, y0, y1), h, up, 0.6)
    # South: two balls, a great drum with a floating roof, a small ball between.
    sphere(k, -32.5, -31, 12.4, h, s + 11)
    sphere(k, -6, -36, 8.8, h, s + 12, 6, HULL)
    drum(k, 26.5, -29.5, 17.0, h, 13, s + 13, "float", PLATES)
    drum(k, -11, -12, 8.4, h, 17, s + 14, "dome")
    if not k.far:
        sphere(k, -35.5, -6.6, 7.6, h, s + 15, 6)
        stratum(k, (-20, 6, 18, 38), h, h + 4.4, top=DECK)
    # North: stills close together on their plinth, drums of all sizes, bullets in a row, one more ball.
    for i, (x, y, r, top) in enumerate(((-14, 24, 2.9, 76), (-6.6, 30, 2.2, 69), (-13.6, 33, 1.8, 60), (0.2, 23.4, 2.4, 63), (1, 32.6, 1.6, 55))):
        if not k.far or i in (0, 3):
            column(k, x, y, r, h + 4.4, top, s + 20 + i, (SHELL, TRIM, SHELL, STONE, TRIM)[i])
    drum(k, 21, 27, 10.4, h, 18, s + 31, "cone", STONE)
    sphere(k, 40, 21.4, 8.2, h, s + 32, 6)
    if not k.far:
        drum(k, 38.4, 41.4, 7.6, h, 12, s + 33, "dome", HULL)
    drum(k, -42, 23, 6.4, h, 21, s + 34, "cone", PLATES)
    for i in range(k.by(4, 2, 0)):
        bullet(k, -45.4 + k.by(6.2, 10, 0) * i, 41.4, 11.5, 2.2, h, PI / 2, (SHELL, SHELL, HULL, SHELL)[i])
    # The flare: a pipe held by three legs.
    x, y = 47, 47
    with k.heap("add" if k.near else "body"):
        k.lathe([(0, h - SINK), (0.9, h - SINK), (0.55, 74), (1.0, 75), (0.7, 77.4), (0, 77.4)] if k.near else [(0, h - 1), (1, h - 1), (0.8, 77), (0, 77)], k.by(8, 3, 3), [TRIM, TRIM, TRIM, TRIM, LAMP] if k.near else TRIM, (x, y), LAMP, flags=(0,))
    if k.far:
        return
    drum(k, 12, 43.4, 5.2, h, 9.5, s + 35, "cone", STONE)
    drum(k, 23.6, 44.6, 3.9, h, 14, s + 36, "dome")
    drum(k, 7.4, -13, 5.0, h, 12, s + 37, "cone", MACHINE)
    drum(k, -28.6, 25.4, 4.2, h, 13, s + 38, "dome")
    drum(k, 44.6, -4.4, 4.2, h, 15, s + 39, "cone", STONE)
    # The beds of pipes: one all across, others that branch off over it.
    rack(k, (-50, 14.6), (50, 14.6), h, 7, 5, s + 51)
    rack(k, (15.4, -9), (15.4, 15), h, 10, 3, s + 52)
    rack(k, (-22, -49), (-22, 13), h, 10.4, 3, s + 53)
    rack(k, (31, 13), (31, 50), h, 10.2, 2, s + 54)
    if not k.near:
        return
    drum(k, -24.4, 33.2, 2.6, h, 9, s + 40, "cone")
    drum(k, 30.4, 36.6, 2.6, h, 16, s + 41, "dome", STONE)
    drum(k, 9.6, 34.6, 2.4, h, 8, s + 42, "cone", MACHINE)
    drum(k, 46.4, 32, 2.4, h, 10, s + 43, "dome")
    with loose(k):
        for i, ((x, y, z), (u, v, w)) in enumerate((((-32.5, -18, 42), (-22, -18, 42.6)), ((-6, -26.4, 40), (-14, -26.4, 42.6)), ((26, -12.5, 40), (16, -9.6, 42)), ((21, 16.6, 47), (21, 14.4, 39.4)), ((-20, 27, 37), (-20, 15, 39)), ((40, 13, 41), (40, 14.4, 39.6)), ((-42, 16.6, 48), (-42, 15, 39.6)))):
            # From one to the next.
            k.pipe([(x, y, z), (x, y, z + 2.4), (u, v, z + 2.4), (u, v, w)], (0.6, 0.45, 0.7)[i % 3], 6, (SHELL, TRIM)[i % 2])
        r = random.Random(s)
        for x, y in ((-44, 8), (-10, 3), (0, 3.4), (24, 5), (33, 2), (10, 20), (12, 26), (-30, 14), (45, 11), (2, 45), (-4, 43.6), (-14, 45), (3, -46), (3, -28)):
            w, d = r.uniform(1.2, 2.6), r.uniform(1.0, 2.0)
            k.box(x - w, x + w, y - d, y + d, h - SINK, h + r.uniform(1.4, 4), r.choice((MACHINE, PLATES, BANDS)), r.choice((ROOF, TRIM)))
        for x, y in ((-48.4, -13), (5, -48.4), (49, -8), (-48, 16), (6, 40), (28, 18), (-24, -47)):
            k.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, h - SINK, h + 9, TRIM)
            k.box(x - 0.7, x + 0.7, y - 0.35, y + 0.35, h + 9, h + 9.4, LAMP)
        for a in (2.6, 4.0, 5.2):
            k.bar((47 + 2.6 * math.cos(a), 47 + 2.6 * math.sin(a), h - SINK), (47, 47, 68), 0.35, 0.35, TRIM)


# ---- The old town ----

def spans(k, a, b, z, w, r, mat=STONE):
    """An old arch that props one house against another over an alley."""
    m = (lerp(a[0], b[0], 0.5), lerp(a[1], b[1], 0.5))
    k.beam([(*a, z - 1.4), (*m, z), (*b, z - 1.4)], w, [1.6, 0.9, 1.6], mat, (a[1] - b[1], b[0] - a[0], 0))


def pane(k, a, b, x, z, w, h, mat=LAMP):
    """A window a little out of the wall from a to b: its frame, its light."""
    with k.wall(a, b):
        k.box(x - w / 2, x + w / 2, z, z + h, -0.2, 0.07, mat)


def house(k, o, z0, z, h, r, up=True):
    """A small old house on its lot, from z0 (in the ground) and z (its floor) to h over it, and whatever roof it got."""
    wall = r.choice((STONE, STONE, STONE, UNDER, BANDS, PLATES))
    skin = r.choice((DECK, PLATES, ROOF, STONE, TRIM, MACHINE))
    t, kind = z + h, r.random()
    if not k.near:
        k.loft([(o, z0), (o, t + 2.3)], [wall], skin, wall)
        return
    k.loft([(o, z0), (o, t)], [wall], skin if kind > 0.70 else TRIM, TRIM)
    n = len(o)
    c, e = middle(o), max(range(n), key=lambda i: math.dist(o[i], o[(i + 1) % n]))
    a, b = o[e], o[(e + 1) % n]
    l, way = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0]) - PI / 2
    if kind < 0.48:
        gable(k, o, t + 0.2, r.uniform(1.6, 3.0), skin, wall)
        q = (lerp(c[0], a[0], 0.45), lerp(c[1], a[1], 0.45))
        if r.random() < 0.7:
            with k.at(*q, 0, way):
                k.box(-0.45, 0.45, -0.6, 0.6, t - 0.2, t + r.uniform(2.6, 4.0), STONE, TRIM)
    elif kind < 0.70:
        # One slope, and the patches on it.
        f, g = grown(o, 0.4), r.uniform(0.16, 0.36)
        drop = max(((q[0] - c[0]) * math.cos(way) + (q[1] - c[1]) * math.sin(way)) for q in f) * g
        tilt(k, f, t + drop, g, way, 0.3, skin, TRIM, c)
        k.loft([(about(o, 0.8, c), t - 0.2), (about(o, 0.8, c), t + drop * 0.7)], [wall], TRIM, TRIM)
        for _ in range(r.randint(1, 2)):
            m = [(lerp(q[0], a[0], 0.3), lerp(q[1], a[1], 0.3)) for q in about(o, r.uniform(0.25, 0.42), c, (r.uniform(-1, 1), r.uniform(-1, 1)))]
            tilt(k, m, t + drop + 0.12, g, way, 0.2, r.choice((SHELL, PLATES, TRIM, STONE)), TRIM, c)
    elif kind < 0.75 and size(o) > 30:
        w = math.sqrt(size(o)) * 0.42
        k.lathe([(0, t - SINK), (w, t - SINK), (w, t + 0.9), (w * 0.86, t + w * 0.62), (w * 0.45, t + w * 0.98), (0, t + w * 1.1)], 8, [STONE, STONE, r.choice((SHELL, TRIM, STONE))], c)
        k.box(c[0] - 0.2, c[0] + 0.2, c[1] - 0.2, c[1] + 0.2, t + w, t + w * 1.1 + 1.6, TRIM)
    else:
        # A terrace: its wall, a room of its own, an awning, a butt, washing.
        parapet(k, o, t, 0.9, 0.35, wall)
        q = inset(o, 0.7)
        if up and q and size(q) > 22:
            f, g = math.atan2(b[1] - a[1], b[0] - a[0]), r.random()
            m = clip(q, c, (math.sin(f), -math.cos(f)) if g < 0.5 else (math.cos(f), math.sin(f)))
            if len(m) > 2 and size(m) > 9:
                house(k, m, t - 0.3, t, r.uniform(2.8, 3.6), r, False)
            m = clip(q, c, (-math.sin(f), math.cos(f)) if g < 0.5 else (-math.cos(f), -math.sin(f)))
            m = about(m, 0.72, middle(m)) if len(m) > 2 else m
            if len(m) > 2 and size(m) > 5:
                if r.random() < 0.6:
                    tilt(k, m, t + 2.5, 0.12, way, 0.12, r.choice((SHELL, STONE, DECK, PLATES)))
                    for u in m[:4]:
                        k.box(u[0] - 0.09, u[0] + 0.09, u[1] - 0.09, u[1] + 0.09, t - 0.1, t + 2.6, TRIM)
                else:
                    u, v = m[0], m[len(m) // 2]
                    k.bar((*u, t + 2.0), (*v, t + 2.0), 0.08, 0.08, TRIM)
                    for i in range(3):
                        w = (lerp(u[0], v[0], 0.2 + 0.27 * i), lerp(u[1], v[1], 0.2 + 0.27 * i))
                        with k.at(*w, 0, math.atan2(v[1] - u[1], v[0] - u[0])):
                            k.box(-0.5, 0.5, -0.05, 0.05, t + r.uniform(0.6, 1.0), t + 1.95, (SHELL, STONE, DECK)[i])
        if r.random() < 0.6:
            u = middle([o[(e + 2) % n], c])
            k.lathe([(0, t - SINK), (0.85, t - SINK), (0.85, t + 1.9), (0, t + 2.2)], 6, r.choice((TRIM, STONE, SHELL)), u)
    for i in range(r.randint(1, 3)):
        # Windows, few of them lit; a door; a box hung out over the alley.
        j = r.randrange(n)
        u, v = o[j], o[(j + 1) % n]
        m = math.dist(u, v)
        if m > 2.4:
            pane(k, u, v, r.uniform(1.0, m - 1.0), z + r.uniform(0.9, max(1.0, h - 2.0)), 0.8, 1.2)
    if h > 5 and l > 4 and r.random() < 0.45:
        w, x, y = r.uniform(2, 3.4), r.uniform(1.8, l - 1.8), r.uniform(2.6, h - 2.8)
        with k.wall(a, b):
            k.box(max(0.1, x - w / 2), min(l - 0.1, x + w / 2), z + y, z + y + 2.7, -0.3, r.uniform(0.8, 1.4), r.choice((TRIM, PLATES, BANDS)), r.choice((SHELL, TRIM)))


def arcades(k, z0, z1, top):
    """The old walls to the streets: tall blind arches, a ledge over them."""
    c = rect(-50, 50, -50, 50)
    for i in range(4):
        windows(k, c[i], c[(i + 1) % 4], z0, z1, 12.4, 2.6, 0.56, (UNDER, BANDS)[i % 2], arched=True)
        if not k.far:
            with k.wall(c[i], c[(i + 1) % 4]):
                k.box(0.3, 99.7, top - 3.2, top - 1.6, -0.4, 1.4, STONE)
                if k.near:
                    for x in range(6, 100, 11):
                        k.box(x - 1, x + 1, z0 - 4, top - 3, -0.4, 1.0, STONE)


def vieux1(k, p, s):
    """The old town: a hill of small houses piled up for centuries over two summits, terrace upon terrace, a deep crooked
    crack of an alley between its halves, crossed by arches and by houses."""
    r, base = random.Random(s), 21.0
    rise = lambda x, y: 27 + 27 * math.exp(-((x - 15) / 23) ** 2 - ((y - 11) / 25) ** 2) + 20 * math.exp(-((x + 25) / 17) ** 2 - ((y + 21) / 19) ** 2) + 4 * math.sin(0.12 * x + 1) * math.sin(0.14 * y)
    with k.heap("body"):
        k.mass(-49.5, 49.5, -49.5, 49.5, -0.35 * 75, base, STONE, DECK, foot=5)
    c = rect(-49.5, 49.5, -49.5, 49.5)
    for i in range(4):
        windows(k, c[i], c[(i + 1) % 4], 6, 16.4, 12.4, 2.6, 0.56, (UNDER, BANDS)[i % 2], arched=True)
    # The crack: from street to street, bent in the middle.
    lots_, town = [], rect(-49.4, 49.4, -49.4, 49.4)
    for o in (clip(town, (1.2, -1.8), (0.55, -0.83)), clip(town, (2.8, -4.2), (-0.55, 0.83))):
        part(r, o, k.by(250, 250, 760), 0.16, lots_)
    cells = []
    for o in lots_:
        x, y = middle(o)
        cells.append((o, rise(x, y) + r.uniform(-1.8, 1.8)))
    if k.far:
        with loose(k):
            for i, (o, z) in enumerate(cells):
                k.loft([(o, base - 1), (about(o, 0.94, middle(o)), z + 7 + 3 * (i % 2))], [(STONE, UNDER, BANDS, STONE)[i % 4]], (DECK, ROOF, STONE, PLATES, TRIM)[i % 5], TRIM)
            for x, y, w, z in ((15, 11, 19, 66), (-25, -20, 15, 61)):
                k.loft([(turned(square(x, y, w * 1.3, w), 0.5, (x, y)), base), (turned(square(x, y, w, w * 0.8), 0.5, (x, y)), z)], [STONE], ROOF, TRIM)
        return
    with k.heap("body"):
        for i, (o, z) in enumerate(cells):
            k.loft([(grown(o, 0.3), base - 1), (grown(o, 0.3), z)], [(STONE, UNDER, STONE, STONE, PLATES)[i % 5]], DECK, TRIM)

    def floor(x, y):
        return next((z for o, z in cells if holds(o, x, y)), base)
    with loose(k):
        for o, z in cells:
            for q in part(r, inset(o, 0.8), 44, 0.13, []):
                q = inset(q, r.uniform(0.15, 0.6))
                if not q or size(q) < 12:
                    continue
                if r.random() < 0.08 and k.near:
                    # A court: its tree, its well.
                    u, v = middle(q)
                    tree(k, u, v, z, r.uniform(1.8, 2.5), r, False)
                    k.lathe([(0, z - 0.1), (0.8, z - 0.1), (0.8, z + 0.9), (0.5, z + 0.9), (0, z + 0.7)], 6, [STONE, STONE, STONE, WATER], (lerp(u, q[0][0], 0.6), lerp(v, q[0][1], 0.6)), flags=(0,))
                    continue
                house(k, q, z - 1.5, z, r.choice((3.2, 5.0, 6.4, 6.4, 8.4)) * r.uniform(0.92, 1.1), r)
        if not k.near:
            return
        # Between two terraces: stairs along the wall, or rooms that hang on it.
        done = 0
        for o, z in cells:
            for a, b in zip(o, o[1:] + o[:1]):
                l = math.dist(a, b)
                if l < 9:
                    continue
                n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
                m = middle([a, b])
                out = max(abs(m[0]), abs(m[1])) > 47
                low = base if out else floor(m[0] + 2 * n[0], m[1] + 2 * n[1])
                dz = z - low
                with k.wall(a, b):
                    if not out and 2 < dz < 11 and done < 11:
                        done += 1
                        c = max(3, round(dz / 1.15))
                        for i in range(c):
                            k.box(l * 0.12 + 1.0 * i, l * 0.12 + 1.0 * i + (1.08 if i < c - 1 else 1.6), low - SINK, low + dz * (i + 1) / c - 0.05, -0.1, 1.2 + 0.05 * i, STONE, DECK)
                    elif dz > 6:
                        x = r.uniform(1, 4)
                        while x < l - 4:
                            w, y, d = r.uniform(2.8, 5.0), low + r.uniform(1.5 if out else 3.6, max(2.0 if out else 3.8, dz - 4)), r.uniform(1.4, 3.0) if out else r.uniform(0.8, 1.3)
                            k.box(x, x + w, y, y + r.uniform(3, 4.4), -0.5, d, r.choice((STONE, PLATES, BANDS, TRIM)), r.choice((SHELL, TRIM, PLATES)))
                            k.box(x + w * 0.3, x + w * 0.3 + 0.8, y + 1.0, y + 2.1, d - 0.2, d + 0.07, LAMP)
                            for g in (0.15, 0.85):
                                k.bar((x + w * g, y - 1.5, 0.0), (x + w * g, y + 0.1, d - 0.2), 0.25, 0.25, TRIM)
                            x += w + r.uniform(1.5, 7) * (1.6 if out else 1)
        # Over the crack: arches, two houses astride of it, lamps on their wires.
        for i in range(11):
            x = lerp(-46, 46, (i + r.uniform(0.2, 0.8)) / 11)
            u, n = (x, (0.55 * (x - 2)) / 0.83 - 3), (0.55, -0.83)
            if abs(u[1]) > 47:
                continue
            z = max(floor(u[0] + 3 * n[0], u[1] + 3 * n[1]), floor(u[0] - 3 * n[0], u[1] - 3 * n[1]))
            a, b = (u[0] - 1.9 * n[0], u[1] - 1.9 * n[1]), (u[0] + 1.9 * n[0], u[1] + 1.9 * n[1])
            if i in (3, 7):
                q = [(u[0] + e * 3.4 * n[0] - f * 2.6 * n[1], u[1] + e * 3.4 * n[1] + f * 2.6 * n[0]) for e, f in ((-1, 1), (-1, -1), (1, -1), (1, 1))]
                k.loft([(q, z + 1), (q, z + 5)], [BANDS], TRIM, TRIM)
                gable(k, q, z + 5.1, 2.2, SHELL, STONE)
            else:
                spans(k, a, b, z - r.uniform(2, 7), 1.2, r)
                bulb(k, *u, base + 6 + r.uniform(0, 4), 0.5)
    # The bell tower of the upper summit, the drum of the lower.
    x, y = 17, 9
    z = floor(x, y)
    o = turned(square(x, y, 4.6, 4.6), 0.3, (x, y))
    with loose(k):
        k.loft([(o, z - 1), (o, 67)], [STONE], TRIM, TRIM)
        k.loft([(about(o, 0.74, (x, y)), 66.9), (about(o, 0.74, (x, y)), 69.4)], [BANDS], TRIM, TRIM)
        k.loft([(about(o, 1.16, (x, y)), 66.8), (about(o, 1.16, (x, y)), 67.3)], [STONE], STONE, TRIM)
        k.loft([(about(o, 1.2, (x, y)), 69.3), (about(o, 1.2, (x, y)), 69.6), ([(x, y)], 74)], [TRIM], TRIM, TRIM)


def clear(o, q):
    """An outline less another (both convex): the largest piece one straight cut leaves of it."""
    best = []
    for a, b in zip(q, q[1:] + q[:1]):
        l = math.dist(a, b)
        m = clip(o, a, ((a[1] - b[1]) / l, (b[0] - a[0]) / l))
        if len(m) > 2 and (not best or size(m) > size(best)):
            best = m
    return best


def crossing(o, q):
    """Whether two convex outlines meet."""
    for u in (o, q):
        for a, b in zip(u, u[1:] + u[:1]):
            v = q if u is o else o
            if all((w[0] - a[0]) * (b[1] - a[1]) - (w[1] - a[1]) * (b[0] - a[0]) >= -1e-6 for w in v):
                return False
    return True


def stall(k, o, z, up, r):
    """A lot of the market under its roof: posts, an awning in strips, a tent or a gable; counters and wares below."""
    c, n = middle(o), len(o)
    e = max(range(n), key=lambda i: math.dist(o[i], o[(i + 1) % n]))
    a, b = o[e], o[(e + 1) % n]
    f, kind, t = math.atan2(b[1] - a[1], b[0] - a[0]), r.random(), z + up
    cloth = r.sample((SHELL, STONE, DECK, PLATES, HULL, TRIM), 2)
    if not k.near:
        return k.loft([(o, t - 0.8), (o, t)], [TRIM], cloth[0], TRIM) if kind < 0.52 else k.loft([(o, t - 1), ([c], t + 3.4)], [cloth[0]], None, TRIM)
    if kind < 0.52:
        # Strips of two cloths, all in one slope.
        g, way = r.uniform(0.10, 0.24), f - PI / 2
        lo, hi = (func((q[0] - c[0]) * math.cos(f) + (q[1] - c[1]) * math.sin(f) for q in o) for func in (min, max))
        m = max(2, min(4, round((hi - lo) / 2.6)))
        u = (math.cos(f), math.sin(f))
        for i in range(m):
            x0, x1 = lerp(lo, hi, i / m), lerp(lo, hi, (i + 1) / m)
            q = clip(clip(o, (c[0] + u[0] * x0, c[1] + u[1] * x0), (-u[0], -u[1])), (c[0] + u[0] * x1, c[1] + u[1] * x1), u)
            if len(q) > 2:
                tilt(k, q, t + (0.10 if i % 2 else 0), g, way, 0.14, cloth[i % 2], None, c)
    elif kind < 0.72:
        k.loft([(grown(o, 0.2), t - 0.5), (grown(o, 0.2), t - 0.2), (about(o, 0.4, c), t + 1.5), ([c], t + 3.4)], [cloth[1], cloth[0]], None, TRIM)
        k.box(c[0] - 0.1, c[0] + 0.1, c[1] - 0.1, c[1] + 0.1, t + 3, t + 4.6, TRIM)
    else:
        gable(k, o, t, r.uniform(1.4, 2.6), r.choice((PLATES, ROOF, SHELL, STONE)), BANDS, 0.3)
        if r.random() < 0.6:
            with k.at(*c, 0, f):
                k.box(-1.3, 1.3, -0.7, 0.7, t + 0.6, t + 3.4, MACHINE, TRIM)
    for q in o:
        q = (lerp(q[0], c[0], 0.05), lerp(q[1], c[1], 0.05))
        k.loft([(ring(*q, 0.2, 3), z - SINK), (ring(*q, 0.2, 3), t + 0.3 - (0.9 if kind < 0.52 else 0))], TRIM, TRIM, TRIM)
    l = math.dist(a, b)
    with k.wall(a, b):
        # The counter along the alley, crates on it, a lamp over it.
        k.box(0.8, l - 0.8, z - SINK, z + 1.05, -1.4, -0.35, r.choice((STONE, PLATES, TRIM)), DECK)
        m = max(1, int(l / 4.5))
        for i in range(m):
            x = lerp(1.2, l - 1.2, (i + r.random()) / m)
            k.box(x - r.uniform(0.3, 0.7), x + r.uniform(0.3, 0.7), z + 1.0, z + r.uniform(1.4, 1.9), -1.2, -0.5, r.choice((HULL, SHELL, MACHINE, STONE)))
        k.box(l * 0.35, l * 0.35 + 1.2, z + 2.6, z + 2.85, -0.8, -0.55, LAMP)


def vieux2(k, p, s):
    """The covered market: awnings, tents and little roofs over a web of alleys; a long gallery of glass and bronze through
    them, a small square with its tree, and an old hall."""
    h, r = 32.0, random.Random(s)
    ground(k, h, 8, 65, STONE, DECK, s + 1, walls=False)
    arcades(k, 9, h - 5, h)
    turn, c0 = 0.33, (0.0, -7.0)
    way = (math.cos(turn), math.sin(turn))
    old, place = turned(rect(-31, -3, 8, 27), 0.18), ring(16, -1.5, 12.5, 7, 0.2)
    half = [clip(rect(-49.2, 49.2, -49.2, 49.2), (c0[0] + 3.6 * way[1] * g, c0[1] - 3.6 * way[0] * g), (-way[1] * g, way[0] * g)) for g in (1, -1)]
    if k.far:
        with k.heap("body"):
            k.loft([(old, h - 1), (old, 48), (about(old, 0.55, middle(old)), 53)], [STONE, SHELL], SHELL, TRIM)
            k.box(-19.5, -13.5, 13, 19, 46, 62, STONE, TRIM)
        with loose(k):
            m = [part(random.Random(s + 5), o, 760, 0.13, []) for o in half]
            for i, o in enumerate(q for x in m for q in x):
                o = clear(o, old) if crossing(o, old) else o
                if len(o) > 2:
                    k.loft([(o, h - 1), (about(o, 0.9, middle(o)), h + 8 + 2.4 * (i % 3))], [TRIM], (SHELL, ROOF, STONE, PLATES, DECK)[i % 5], TRIM)
        return
    # The hall: arches all round, a tall ribbed roof, its lantern on one side.
    with k.at(turn=0.18):
        with k.part():
            with k.heap("body"):
                k.box(-31, -3, 8, 27, h - 1, 43.6, STONE, ROOF)
            o = rect(-31, -3, 8, 27)
            for a, b in zip(o, o[1:] + o[:1]):
                windows(k, a, b, h + 0.3, 42, 4.7, 1.8, 0.62, arched=True)
        k.box(-32, -2, 7, 28, 43.3, 44.4, STONE, DECK)
        rib_hall(k, (-31, -3, 8, 27), 44.3, 8.4, 4.6)
        with loose(k):
            for i, (w, a, b, m) in enumerate(((6.4, 43, 54.6, STONE), (5.0, 54.5, 58, BANDS), (6.8, 57.9, 58.6, STONE), (3.4, 58.5, 60.4, BANDS))):
                k.box(-17 - w / 2, -17 + w / 2, 17 - w / 2, 17 + w / 2, a, b, m, TRIM)
            k.loft([(square(-17, 17, 4.4), 60.3), (square(-17, 17, 4.4), 60.6), ([(-17, 17)], 64.6)], [TRIM], TRIM, TRIM)
            for x, y in ((-20, 14), (-14, 14), (-14, 20), (-20, 20)) if k.near else ():
                k.loft([(square(x, y, 0.8), 54.5), ([(x, y)], 57)], [STONE], STONE, TRIM)
    # The gallery: a vault of glass on bronze ribs, broken by the square.
    with k.at(*c0, 0, turn), loose(k):
        for x0, x1, rise in ((-54.6, 4.4, 3.4), (28.6, 56, 2.6)):
            x0, x1 = max(x0, -50), min(x1, 49)
            k.barrel(x0, x1, 5.6, h + 7.0, h + 8.0, rise, STONE, SHELL, BANDS, k.by(6, 4, 3))
            if not k.near:
                continue
            m = round((x1 - x0) / 5.2)
            for i in range(m + 1):
                x = lerp(x0 + 0.4, x1 - 0.4, i / m)
                k.beam([(x, -3.1, h - SINK), (x, -3.2, h + 7.8), (x, -1.6, h + 8.3 + rise * 0.86), (x, 0, h + 8.4 + rise), (x, 1.6, h + 8.3 + rise * 0.86), (x, 3.2, h + 7.8), (x, 3.1, h - SINK)], 0.4, [0.8, 0.9, 0.6, 0.5, 0.6, 0.9, 0.8], TRIM, (1, 0, 0))
                bulb(k, x + 2.6, 0, h + 6.4, 0.5)
            k.box(x0, x1, -0.5, 0.5, h + 7.9 + rise, h + 8.7 + rise, TRIM, SHELL)
    with loose(k):
        for g, o in enumerate(half):
            for q in part(r, o, k.by(74, 120, 1), 0.14, []):
                for solid in (grown(old, 2.2), place):
                    q = clear(q, solid) if q and crossing(q, solid) else q
                q = inset(q, r.uniform(0.8, 1.2)) if q else q
                if not q or size(q) < 16:
                    continue
                edge = max(max(abs(x), abs(y)) for x, y in q) > 46
                if r.random() < (0.42 if edge else 0.14):
                    house(k, q, h - 1, h, r.uniform(4, 8) if edge else r.uniform(3.4, 6), r)
                else:
                    with whole(k):
                        stall(k, q, h, r.uniform(3.4, 6.4), r)
                if k.near:
                    # Lamps on wires over the alleys.
                    for a, b in list(zip(q, q[1:] + q[:1]))[:2]:
                        for f in (0.5,):
                            bulb(k, lerp(a[0], b[0], f) * 1.0 + 0.5, lerp(a[1], b[1], f) + 0.5, h + r.uniform(3.0, 3.6), 0.42)
        # The square: its tree on a round seat, a fountain, carts.
        tree(k, 19.5, -4.5, h + 0.4, 4.2, r, False)
        if k.near:
            k.lathe([(0, h - 0.1), (2.4, h - 0.1), (2.4, h + 0.6), (0, h + 0.6)], 9, [STONE, STONE, DECK], (19.5, -4.5))
            k.lathe([(0, h - 0.1), (2.8, h - 0.1), (2.8, h + 0.8), (2.4, h + 0.8), (2.4, h + 0.5), (0, h + 0.5)], 9, [STONE, STONE, STONE, STONE, WATER], (12.4, 2.4), flags=(0,))
            k.lathe([(0, h + 0.4), (0.4, h + 0.4), (0.25, h + 2.2), (0.9, h + 2.5), (0, h + 2.7)], 7, TRIM, (12.4, 2.4))
            for i in range(9):
                a = 0.4 + TAU * i / 9
                u, v = 16 + 9.6 * math.cos(a), -1.5 + 9.6 * math.sin(a)
                with k.at(u, v, h, a + 0.4):
                    k.box(-1.2, 1.2, -0.7, 0.7, -SINK, 1.0, r.choice((PLATES, TRIM, STONE)), DECK)
                    tilt(k, rect(-1.6, 1.6, -1.2, 1.2), 2.6, 0.2, -PI / 2, 0.12, r.choice((SHELL, HULL, STONE)))
                    for x in (-1.4, 1.4):
                        k.box(x - 0.07, x + 0.07, 0.9, 1.05, -0.1, 2.7, TRIM)


# ---- The gardens ----

@contextmanager
def built(k):
    """What is built in the gardens: none of it of the matter that is leaves there."""
    all_ = lambda: [q for h in [k.heaps, *k.parts] for v in h.values() if isinstance(v, list) for q in v]
    before = {id(q) for q in all_()}
    yield k
    for q in all_():
        if id(q) not in before:
            q.f = [(c, STONE if m == SHELL else m, g, uv) for c, m, g, uv in q.f]


def creeper(k, a, b, z, r, most=7.0):
    """What hangs over the edge of a wall, from a to b."""
    l, x = math.dist(a, b), 0.0
    with k.wall(a, b):
        while x < l - 2:
            w = r.uniform(1.6, 4.6)
            if r.random() < 0.6:
                k.box(x, min(x + w, l), z - r.uniform(1.4, most), z + r.uniform(0.2, 0.7), -0.7, r.uniform(0.3, 0.8), SHELL)
            x += w * 1.25


def parc(k, p, s):
    """The gardens: lawns on three levels, a ravine lined with bronze and full of water from street to street, a lake that
    falls into it, groves, winding ways, bridges, a house by the water and a lantern on the height."""
    h, r = 60.0, random.Random(s)
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * 95, h, STONE, SHELL, foot=18, sides=[k.style["mur"] if k.near else PIERS] * 4)
    c = rect(-50, 50, -50, 50)
    for i in range(4):
        front(k, c[i], c[(i + 1) % 4], 18, h, s + 1 + i, 0)
    stream = [(-56, -27), (-36, -21), (-16, -13), (4, -9), (19, 3), (32, 17), (56, 23)]
    run = lambda w, n: ribbon(stream, w, n)
    lake = [(-22 + (17 + 2.6 * math.sin(2 * a + 1)) * math.cos(a), 19 + (12.5 + 1.8 * math.sin(3 * a)) * math.sin(a)) for a in (TAU * i / k.by(18, 10, 6) for i in range(k.by(18, 10, 6)))]
    high = [[(8, 26), (22, 27.5), (33, 34), (49.4, 37), (49.4, 49.4), (2, 49.4), (2, 34)], [(17, 36), (30, 39), (41, 43.5), (41, 49.3), (11, 49.3), (11, 41)]]
    mound = (28, -26)
    ways = [([(-6, -51), (-3, -36), (-9, -24), (-8, -10), (0, 4), (3, 18), (-4, 33), (-18, 38), (-36, 35), (-44, 22), (-42, 6), (-51, 0)], 3.4),
            ([(51, -6), (38, -7), (24, -11), (13, -18), (12, -30), (22, -41), (38, -40), (46, -29), (43, -14), (38, -7)], 2.8),
            ([(-3, -36), (6, -34), (12, -30)], 2.6), ([(3, 18), (12, 20), (22, 22), (37, 28), (51, 30)], 2.8), ([(-51, -40), (-30, -38), (-14, -37), (-3, -36)], 2.8)]
    paths = [ribbon(q, w, k.by(4, 2, 1) * (len(q) - 1)) for q, w in ways]
    if k.far:
        k.inlay(h, SHELL, [(ribbon([(-49.6, -25.4), (-16, -13), (4, -9), (32, 17), (49.6, 21.4)], 7.4), WATER), (lake, WATER)])
        with k.heap("body"):
            k.prism(rect(5, 49.4, 32, 49.4), h - 1, h + 5, STONE, SHELL)
        with loose(k):
            k.box(29.4, 34.6, 40.4, 45.6, h, 90, BANDS, TRIM)
            for x, y, t in ((-38, -38, 10), (30, -26, 14), (-41, 40, 10), (4, 40, 9), (-30, -9, 7), (42, 2, 8), (14, -42, 8)):
                lump(k, x, y, h - 3, h + max(t * 1.12, 14.6), t, r, 5)
        return
    # The ravine and the lake.
    with k.heap("cut"):
        k.prism(run(7.4, k.by(16, 8, 0)), 51, h + 30, TRIM, ROOF, TRIM)
        k.prism(lake, h - 1.6, h + 30, STONE, ROOF, DECK)
    with k.heap("last"):
        k.prism(ribbon([(-49.4, -25.3)] + stream[1:-1] + [(49.4, 21.5)], 7.9, k.by(16, 8, 0)), 50, 55.6, WATER, WATER)
        k.prism(grown(lake, 0.3), h - 2, h - 0.6, WATER, WATER)
    parapet(k, grown(lake, 0.7), h, 0.35, 0.8)
    if k.near:
        with loose(k):
            for i in range(9):
                # Light at the foot of its walls.
                x, y = curve(stream, 40)[4 + 4 * i][:2]
                bulb(k, x, y, 55.4, 0.8)
    # The height: two terraces with their walls, stairs between them.
    for i, o in enumerate(high):
        with k.heap("body"):
            k.loft([(o, h - 1), (o, h + 4.4 * (i + 1))], [STONE], SHELL, TRIM)
    with k.heap("body"):
        k.loft([(oval(*mound, 14.6, 12.4, k.by(14, 9, 5)), h - 1), (oval(*mound, 14.6, 12.4, k.by(14, 9, 5)), h + 0.2), (oval(*mound, 10.4, 8.6, k.by(14, 9, 5)), h + 3.6), (oval(*mound, 5, 4.2, k.by(14, 9, 5)), h + 5.4)], SHELL, SHELL, SHELL, (1,))
    k.inlay(h, SHELL, [(o, DECK if i else STONE) for i, o in enumerate(paths)])
    for i, o in enumerate(high) if k.near else ():
        for a, b in list(zip(o, o[1:]))[:3] + [(o[6], o[0])] if i == 0 else list(zip(o, o[1:]))[:2]:
            windows(k, a, b, h + 4.4 * i + 0.6, h + 4.4 * i + 3.6, 4.6, 1.2, 0.5, arched=True)
    flight(k, (13.5, 23.2), (16.6, 30.0), 3.2, h, h + 4.4)
    flight(k, (22, 32.6), (20.4, 39.6), 3.0, h + 4.4, h + 8.8)
    # The house by the water: slabs slid over glass; the lantern on the height; a round temple of posts on the mound.
    with built(k):
        stratum(k, (-47.6, -36, 10, 24), h, h + 4.6, 3.2, wall=STONE)
        stratum(k, (-45, -34, 14, 21), h + 4.6, h + 8, 2.0, wall=STONE)
        glass_house(k, 32, 43, 3.6, h + 8.8, 91, 6, 0.3, 0.3)
        for a, b, w in (((-10.6, -18.4), (-7.0, -5.6), 3.4), ((29, 9), (22.6, 16.4), 2.8), ((-35.4, -27), (-37.6, -14.6), 2.4)):
            span(k, a, b, h + 0.7, w, 1.4)
        if k.near:
            for i in range(9):
                # Ribs of bronze over the way north.
                x, y = curve(ways[0][0], 44)[20 + i][:2]
                bow(k, (x - 2.6, y - 0.4, h - 0.2), (x + 2.8, y + 0.4, h - 0.2), 5.0 + 0.3 * i, 0.5, 0.7, 0.4, 7)
    x, y = mound
    with loose(k):
        n = k.by(9, 5, 0)
        for i in range(n):
            a = TAU * i / n
            k.box(x + 3.4 * math.cos(a) - 0.25, x + 3.4 * math.cos(a) + 0.25, y + 3.0 * math.sin(a) - 0.25, y + 3.0 * math.sin(a) + 0.25, h + 5, h + 9.2, STONE)
        k.lathe([(0, h + 9), (4.4, h + 9), (4.4, h + 9.7), (2.4, h + 11), (0, h + 11.6)], k.by(12, 6, 4), [STONE, STONE, TRIM], (x, y))
        # The parterre: beds between hedges.
        for i in range(k.by(4, 2, 0)):
            for j in range(2):
                u, v = -46.5 + k.by(8.6, 17, 0) * i, -48 + 4.7 * j * k.by(1, 1, 1)
                k.box(u, u + k.by(7.4, 15, 0), v, v + 3.6, h - SINK, h + (0.9 if (i + j) % 2 else 1.5), SHELL)
                if k.near:
                    k.box(u + 0.9, u + 6.5, v + 0.9, v + 2.7, h, h + (1.3 if (i + j) % 2 else 1.1), DECK)
                    lump(k, u + 3.7, v + 1.8, h + 0.8, h + 3.6, 1.2, r)
        # The trees: in groves, clear of the ways, the water and the houses.
        free = [ribbon(stream, 10.5, 12), grown(lake, 1.8), rect(-49, -34, 8.6, 25.6), square(32, 43, 9), oval(*mound, 5.4, 5.0, 8), rect(-48, -11, -50, -38.8), rect(12, 24, 22, 41)] + [ribbon(q, w + 2.2, 2 * (len(q) - 1)) for q, w in ways]
        got = []
        for _ in range(4000):
            if len(got) >= k.by(104, 40, 0):
                break
            t = r.uniform(1.7, 3.7) if k.near else r.uniform(3.0, 4.4)
            u, v = r.uniform(-48.5, 48.5), r.uniform(-48.5, 48.5)
            thick = math.sin(u * 0.13 + 2) + math.sin(v * 0.15 + 0.6) + math.sin((u + v) * 0.09)
            if thick < r.uniform(-1.5, 1.0) or any(holds(o, u, v) for o in free) or any(math.hypot(u - a, v - b) < (t + e) * 0.74 for a, b, e in got):
                continue
            edge = [min(abs((b[0] - a[0]) * (v - a[1]) - (b[1] - a[1]) * (u - a[0])) / math.dist(a, b) for a, b in zip(o, o[1:] + o[:1])) for o in high]
            if min(edge) < 1.0:
                continue
            up = 8.8 if holds(high[1], u, v) else 4.4 if holds(high[0], u, v) else 0.0
            d = math.hypot((u - x) / 14.6, (v - y) / 12.4)
            up = max(up, 5.4 if d < 0.34 else lerp(5.4, 0, (d - 0.34) / 0.66)) if d < 1 else up
            got.append((u, v, t))
            tree(k, u, v, h + up - 0.2, t, r)
        if not k.near:
            return
        for i, (a, b) in enumerate(zip(c, c[1:] + c[:1])):
            creeper(k, a, b, h, r, 6)
        q = curve(stream, 16)
        side = ribbon(stream, 7.4, 16)
        for i in range(1, 15):
            creeper(k, side[i + 1], side[i], h, r, 5)
            creeper(k, side[-i - 1], side[-i - 2], h, r, 5) if i < 14 else None
        for o, z in ((high[0], h + 4.4), (high[1], h + 8.8)):
            for a, b in list(zip(o, o[1:]))[:3]:
                creeper(k, a, b, z, r, 2.6)
        # Seats and lights along the ways.
        for (q, w), m in zip(ways, (7, 6, 1, 3, 3)):
            g = curve(q, m * 2 + 2)
            for i in range(m):
                (u, v), (a, b) = g[2 * i + 1], g[2 * i + 2]
                l = math.dist((u, v), (a, b))
                n = ((v - b) / l * (w / 2 + 0.7), (a - u) / l * (w / 2 + 0.7))
                if any(holds(o, u + n[0], v + n[1]) for o in free[:2]):
                    continue
                k.box(u + n[0] - 0.12, u + n[0] + 0.12, v + n[1] - 0.12, v + n[1] + 0.12, h - SINK, h + 3.4, TRIM)
                bulb(k, u + n[0], v + n[1], h + 3.35, 0.55)


# ---- Towers ----

def saucer(k, z, r, n, seed, up=10.0, core=6.0, top=None):
    """A round deck of the watch: a dish of bronze, a slab with its line of light, glass that leans, a flat roof with its rail."""
    if not k.near:
        return k.lathe([(0, z - 8.6), (core, z - 8.6), (core, z - 1), (r, z + 2.6), (r, z + up), (0, z + up + 0.6)], n, [TRIM, TRIM, TRIM, BANDS, ROOF], flags=(0, 0, 0, 1, 0))
    with k.part(late=True), k.heap("body"):
        k.lathe([(0, z - 8.6), (core, z - 8.6), (core, z - 1), (r * 0.72, z + 0.6), (r * 0.97, z + 2.4), (r, z + 2.9), (r, z + 3.5), (r, z + 4.6), (r * 0.915, z + 4.7), (r * 0.965, z + up - 1.6), (r, z + up - 1.2), (r, z + up), (0, z + up + 0.3)],
                n, [TRIM, BANDS, TRIM, TRIM, STONE, LAMP, STONE, DECK, BANDS, TRIM, STONE, ROOF], flags=(0, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1, 0))
    q = random.Random(seed)
    with loose(k):
        m = max(8, round(r * 0.6))
        for i in range(m):
            a = TAU * (i + 0.5) / m
            u, v = math.cos(a), math.sin(a)
            k.bar((r * 0.93 * u, r * 0.93 * v, z + 4.5), (r * 0.985 * u, r * 0.985 * v, z + up - 1.4), 0.45, 0.6, TRIM)
            if i % 2 == 0:
                k.bar((core * 0.95 * u, core * 0.95 * v, z - 6), (r * 0.8 * u, r * 0.8 * v, z + 1.2), 0.7, 1.1, TRIM)
        k.hoop([(r - 0.55, z + up - 0.2), (r - 0.35, z + up - 0.2), (r - 0.45, z + up + 1.2)], n, TRIM)
        for i in range(5):
            # Boxes, small dishes, a lamp or two on its roof.
            a, e = TAU * (i + q.random() * 0.6) / 5, r * q.uniform(0.62, 0.78)
            if e < core + 2.4:
                continue
            with k.at(e * math.cos(a), e * math.sin(a), 0, a):
                if i % 3 == 0 and r > 14:
                    dish(k, 0, 0, z + up, r * 0.11, 0, 0.4)
                else:
                    k.box(-1.2, 1.2, -q.uniform(1, 2.4), q.uniform(1, 2.4), z + up - SINK, z + up + q.uniform(1.0, 2.2), q.choice((MACHINE, PLATES)), TRIM)


def vigie(k, p, s):
    """The watch of the port: round decks of light on one stem, each narrower than the one below, the lowest a landing deck;
    four bronze legs lean in to carry them; at the head the room of the watch under a great dish."""
    rooted(k, facet(rect(-43, 43, -41, 41), 9)[0] if not k.far else rect(-41, 41, -39, 39), 42, 260)
    flute(k, rect(-38, 38, -36, 36), 38, 58, 12, BANDS, head=5, crest=0, round_=True)
    n = k.by(20, 9, 6)
    decks = ((146, 22.6), (164, 20.2), (181, 18.0), (197.5, 15.9), (213, 14.0))
    legs = [(sx * 35, sy * 33, sx * 15.4, sy * 14.6) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if k.far:
        with k.heap("body"):
            k.loft([(ring(0, 0, 14, 4), 56), (ring(0, 0, 10, 4), 222)], BANDS, ROOF, TRIM)
            k.loft([(ring(0, 0, 25, 5), 92), (ring(0, 0, 29, 5), 99)], [STONE], DECK, TRIM)
            k.loft([(ring(0, 0, 3, 3), 220), ([(0, 0)], 256)], TRIM, TRIM, TRIM)
        with loose(k):
            for i, (z, r) in enumerate(decks[::2]):
                k.loft([(ring(0, 0, r * 1.05, 5, 0.3), z), (ring(0, 0, r * 0.97, 5, 0.3), z + (27, 25, 17)[i])], (BANDS, STONE, BANDS)[i], ROOF, TRIM)
            for x, y, u, v in legs:
                k.bar((x, y, 56), (u, v, 146), 5, 5, STONE)
        return
    # The stem: two halves, the cleft between them all the way up, lifts and lights in it.
    for g in (-1, 1):
        o = [(g * 1.7, -9), (g * 6, -11), (g * 11, -7), (g * 11, 7), (g * 6, 11), (g * 1.7, 9)]
        flute(k, o if g > 0 else o[::-1], 54, 96 if g > 0 else 112, 6.2, (PIERS, BANDS)[g > 0], head=3, crest=2, seed=s + g, oriels=1)
        o = about(o, 0.86)
        flute(k, o if g > 0 else o[::-1], 92, 141, 5.4, (BANDS, PIERS)[g > 0], head=3, crest=0, seed=s + 5 + g, oriels=1)
    k.box(-3.6, 3.6, -5.5, 5.5, 54, 216, TRIM, TRIM)
    if k.near:
        for g in (-1, 1):
            k.box(-0.5, 0.5, *sorted((g * 5.2, g * 6.1)), 60, 139, LAMP)
        for z in (72, 84, 118, 130):
            k.box(-2.4, 2.4, -7.6, 7.6, z, z + 1.6, TRIM, DECK)
    # Its legs, and what ties them.
    for i, (x, y, u, v) in enumerate(legs):
        side = (-y, x, 0)
        k.beam([(x, y, 54), (lerp(x, u, 0.30), lerp(y, v, 0.30), 88), (lerp(x, u, 0.62), lerp(y, v, 0.62), 118), (u, v, 147)] if k.near else [(x, y, 54), (u, v, 147)], k.by(3.6, 4.6, 1), [6.4, 5.2, 4.4, 3.6] if k.near else [6, 4], STONE, side)
        if k.near:
            k.beam([(x * 1.06, y * 1.06, 57), (lerp(x, u, 0.30) * 1.11, lerp(y, v, 0.30) * 1.11, 88), (lerp(x, u, 0.62) * 1.14, lerp(y, v, 0.62) * 1.14, 118), (u * 1.13, v * 1.13, 144)], 1.3, [2.2, 1.8, 1.6, 1.2], TRIM, side)
            k.prism(square(x * 0.99, y * 0.99, 9, 9), 56, 62, STONE, STONE, bevel=0.6)
        w = legs[(i + 1) % 4]
        for f in (0.74,):
            a = (lerp(x, u, f), lerp(y, v, f), lerp(54, 147, f))
            b = (lerp(w[0], w[2], f), lerp(w[1], w[3], f), lerp(54, 147, f))
            k.bar(a, b, 1.6, 2.2, TRIM)
            if k.near:
                k.bar((a[0], a[1], a[2] - 0.5), (lerp(w[0], w[2], 0.46), lerp(w[1], w[3], 0.46), lerp(54, 147, 0.46)), 0.8, 1.0, TRIM)
    # The landing deck, hung between the legs; the decks of the watch.
    deck(k, (0, 0), 28.8, k.by(26, 12, 6), 88, 99, s + 3, 0.1, 0.5)
    if k.near:
        ship(k, 17.5, -10, 99, 2.1, 13, s + 4, 0.36)
        ship(k, -19, 6, 99, -1.3, 10, s + 6, 0.4)
    for i, (z, r) in enumerate(decks):
        saucer(k, z, r, n, s + 20 + i, (10.2, 9.6, 9.2, 8.6, 9.0)[i], 7.6 - 0.5 * i)
    # On its head: the great dish, a ball, a beam that turns on its own foot, one mast to the side.
    z = 222.2
    k.lathe([(0, z - 1), (8.6, z - 1), (8.6, z + 1.6), (7.0, z + 2), (7.0, z + 7.4), (7.8, z + 7.8), (7.8, z + 9), (0, z + 9.4)] if k.near else [(0, z - 1), (8, z - 1), (7.6, z + 9), (0, z + 9.4)], k.by(14, 7, 4), [TRIM, STONE, DECK, BANDS, TRIM, STONE, ROOF] if k.near else [TRIM, BANDS, ROOF], flags=(0, 1, 0, 1, 0, 1, 0))
    with k.part(late=True), k.heap("body"):
        k.lathe([(0, z + 6), (1.4, z + 6), (1.0, z + 24), (0, 259.4)], k.by(6, 4, 3), TRIM, (-3.4, -2.6), flags=(0,))
    with loose(k):
        dish(k, 2.4, 2.0, z + 8.8, 5.6, 0.7, 0.75)
        if k.near:
            dish(k, -10.6, 3.8, z - 0.4, 2.4, 2.9, 0.4)
            dish(k, 5.0, -10.4, z - 0.4, 2.0, 4.9, 0.4)
            globe(k, 10.6, 3.0, z + 1.4, 2.2, 10, 6, SHELL)
            with k.at(-1.0, 10.6, z - SINK, 0.4):
                k.box(-0.35, 0.35, -0.35, 0.35, 0, 3.4, TRIM)
                k.box(-3.6, 3.6, -0.3, 0.3, 3.2, 4.7, SHELL)
            for q in (z + 14, z + 20, z + 25):
                k.box(-3.4 - 0.75, -3.4 + 0.75, -2.6 - 0.75, -2.6 + 0.75, q, q + 0.8, LAMP)
    # The roofs of its foot: sheds, stores of fuel, dishes on the corners.
    if k.near:
        with loose(k):
            stratum(k, (-12, 14, -35, -24), 58, 62.6)
            stratum(k, (-34, -24, -12, 12), 58, 61.6)
            dish(k, 2, -29, 62.6, 3.6, -1.3)
            dish(k, 29, -2, 58, 5.2, 0.1)
            for i in range(4):
                tank(k, -10 + 6.4 * i, 30, 2.6, 58, 4 + i % 3)
            for q in ((24, 36, 8, 22), (24, 36, -22, -10), (-22, -14, 14, 24)):
                clutter(k, q, 58, 5, 3, s + 9, False)
            lamps(k, rect(-37, 37, -35, 35), 58, 9, 0.6, 0.4)


def tower(k, c, foot, neck, z0, zn, z1, seed, cut=0.4):
    """A cooling tower: a waist of thin shell on struts, ribbed, open to the sky; a lit cleft climbs part of its flank."""
    b = (zn - z0) / math.sqrt((foot / neck) ** 2 - 1)
    r = lambda z: neck * math.sqrt(1 + ((z - zn) / b) ** 2) if z < zn else neck * (1 + 0.075 * ((z - zn) / (z1 - zn)) ** 2)
    n, m = k.by(20, 12, 7), k.by(6, 3, 2)
    if k.far:
        n = 7 if foot > 50 else 6
        with loose(k):
            return k.loft([(ring(*c, r(z), n), z) for z in ((z0 - 2, lerp(z0, zn, 0.55), zn, z1) if foot > 50 else (z0 - 2, lerp(z0, zn, 0.8), z1))], STONE, TRIM, TRIM)
    low = z0 + (7 if k.near else 0)
    zs = [lerp(low, zn, (i / m) ** 0.9) for i in range(m + 1)] + [lerp(zn, z1, 0.5), z1]
    out = [(r(z), z) for z in zs]
    inner = [(r(z1) - 1.6, z1), (r(zn) - 1.8, zn), (r(z1 - 0.45 * (z1 - z0)) - 2, z1 - 0.45 * (z1 - z0))]
    prof = [(0, low)] + out + [(inner[0][0], z1)] + inner[1:] + [(0, inner[-1][1] - 1)]
    if k.near:
        prof.insert(len(out), (r(z1) + 1.0, z1 - 2.4))
        prof[len(out) + 1] = (r(z1) + 1.0, z1)
    with k.part():
        with k.heap("body"):
            k.lathe(prof, n, [TRIM] + [STONE] * (len(prof) - 6) + [STONE, TRIM, TRIM, UNDER], c, TRIM, flags=(1,))
        if k.near:
            # What the shell stands on: a dark drum full of falling water, struts round it.
            with k.heap("body"):
                k.lathe([(0, z0 - 6), (r(z0) - 4, z0 - 6), (r(low) - 3, low + 1), (0, low + 1)], 20, UNDER, c)
            with k.heap("cut"), k.at(*c, 0, cut):
                k.loft([(rect(r(z) - 3.0, r(z) + 14, -2.0, 2.0), z) for z in (low + 6, lerp(low, zn, 0.5), zn)], TRIM, TRIM, TRIM)
    if not k.near:
        return
    with loose(k):
        with k.at(*c, 0, cut):
            z = lerp(low, zn, 0.5)
            k.bar((r(low + 7) - 3.0, 0, low + 8), (r(z) - 3.0, 0, z), 0.7, 0.8, LAMP)
            k.bar((r(z) - 3.0, 0, z), (r(zn) - 3.0, 0, zn - 3), 0.7, 0.8, LAMP)
        g = 17
        for i in range(g):
            a, b_ = TAU * i / g, TAU * (i + 1) / g
            u, v = (r(low) - 1, low + 1.5), (r(z0) + 1.5, z0 - 1)
            for p, q in ((a, b_), (b_, a)):
                k.bar((c[0] + v[0] * math.cos(p), c[1] + v[0] * math.sin(p), v[1]), (c[0] + u[0] * math.cos(q), c[1] + u[0] * math.sin(q), u[1]), 0.9, 0.9, STONE)
        for i in range(10):
            # (On the corners of the shell, and bent where it is.)
            a = TAU * i / 10
            way = [(r(z) + 0.6, z) for z in zs[:-1] + [z1 + 1.4]]
            k.beam([(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for q, z in way], 1.2, [lerp(2.6, 1.5, j / (len(way) - 1)) for j in range(len(way))], TRIM)
        for z in (lerp(low, zn, 0.45), z1 - 2.6):
            for i in range(10):
                a = TAU * (i + 0.5) / 10
                k.box(c[0] + (r(z) + 1.2) * math.cos(a) - 0.5, c[0] + (r(z) + 1.2) * math.cos(a) + 0.5, c[1] + (r(z) + 1.2) * math.sin(a) - 0.5, c[1] + (r(z) + 1.2) * math.sin(a) + 0.5, z, z + 0.9, LAMP) if z > zn else None


def centrale(k, p, s):
    """The power plant: three cooling towers, no two of a size, round a reactor under a dome split by its cleft, the long hall
    of the turbines, a yard of transformers, mains as thick as houses between them."""
    base = 46
    o = facet(rect(-116, 116, -114, 114), 16)[0] if not k.far else rect(-114, 114, -112, 112)
    with k.heap("body"):
        k.loft([(o, -80), (o, 0), (o, base)], [UNDER, PLATES], ROOF, TRIM)
    if k.near:
        for i in range(0, len(o)):
            a, b = o[i], o[(i + 1) % len(o)]
            if math.dist(a, b) > 40:
                windows(k, a, b, 14, base - 6, 14, 3, 0.6, (BANDS, PIERS)[i // 2 % 2], ends=6)
    tower(k, (-55, -48), 55, 32, base, 172, 226, s + 1, 0.5)
    tower(k, (64, -62), 42, 24.5, base, 128, 164, s + 2, 2.4)
    tower(k, (-74, 70), 33, 19.5, base, 98, 126, s + 3, 5.3)
    # The reactor: a drum, its dome, both split; the hall of the turbines leans on it.
    c = (56, 48)
    n = k.by(28, 12, 6)
    if k.far:
        with loose(k):
            k.loft([(ring(*c, 40, n), base - 1), (ring(*c, 38, n), 92), (ring(*c, 22, n), 116)], [PLATES, SHELL], SHELL, TRIM)
            k.loft([(rect(-34, 18, 36, 84), base - 1), (rect(-34, 18, 36, 84), 66), (rect(-34, 18, 48, 72), 80)], [PIERS, SHELL], SHELL, TRIM)
        return
    with k.part():
        with k.heap("body"):
            k.lathe([(0, base - 1), (41, base - 1), (41, 60), (37.6, 61), (37.6, 90), (36, 97), (30.4, 107), (21, 114.6), (10, 118.6), (0, 119.8)] if k.near else [(0, base - 1), (40, base - 1), (37.6, 90), (28, 109), (0, 119.8)], n, [TRIM, PLATES, DECK, STONE, SHELL] if k.near else [TRIM, PLATES, SHELL], c)
        with k.heap("cut"), k.at(*c, 0, 0.6):
            k.box(-60, 60, -3.2, 3.2, 70, 140, TRIM)
    with loose(k), k.at(*c, 0, 0.6):
        k.box(-34, 34, -3.6, 3.6, 69, 74, BANDS, TRIM)
        if k.near:
            k.box(-30, 30, -0.4, 0.4, 73.8, 75, LAMP)
            for x, z in ((-26, 84), (-12, 96), (6, 90), (20, 100)):
                k.box(x - 1.4, x + 1.4, -4.5, 4.5, z, z + 1.6, TRIM, DECK)
    m = k.by(16, 4, 0)
    for i in range(m):
        a = 0.6 + TAU * (i + 0.5) / m
        way = [(42, 50), (41.6, 62), (39, 92), (32, 107.6), (20, 116.6), (9, 119.8)]
        way = way[:2] + curve(way[2:], 6) if k.near else way[1::2]
        k.beam([(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for q, z in way], k.by(1.6, 2.4, 1), [lerp(4, 1.6, j / (len(way) - 1)) for j in range(len(way))], TRIM)
    hall(k, (-36, 18, 38, 84), base, 63, 17, s + 11, [(3, 0.5, 18, 12, 0.5), (2, 0.3, 10, 9, 0.3)][: k.by(2, 0, 0)], wall=PIERS if not k.near else PLATES, every=8)
    # Mains from each to each.
    ways = [([(-4, -30, 51), (24, -30, 51), (24, 4, 51), (36, 16, 51), (40, 22, 60)], 4.2), ([(-20, 6, 50.5), (-20, 40, 50.5)], 4.2), ([(62, -22, 50.4), (62, 12, 50.4)], 3.6), ([(-44, 62, 50), (-32, 62, 50)], 3.4), ([(-4, -52, 50), (24, -52, 50)], 3.0),
            ([(-70, 8, 50), (-70, 38, 50)], 3.0), ([(8, -100, 49.6), (8, -34, 49.6)], 2.4), ([(100, -30, 49), (100, 26, 49)], 2.6)]
    with loose(k):
        for i, (way, q) in enumerate(ways[: k.by(8, 5, 0)]):
            k.pipe([(x, y, z + 1) for x, y, z in way], q, k.by(10, 5, 3), (SHELL, SHELL, STONE)[i % 3])
            if k.near:
                for (ax, ay, az), (bx, by, bz) in zip(way, way[1:]):
                    l = math.dist((ax, ay), (bx, by))
                    for j in range(int(l / 12) + 1):
                        f = (j + 0.5) / (int(l / 12) + 1)
                        with k.at(lerp(ax, bx, f), lerp(ay, by, f), 0, math.atan2(by - ay, bx - ax)):
                            k.box(-0.9, 0.9, -q - 0.5, q + 0.5, base - SINK, lerp(az, bz, f) + 1, TRIM)
        if not k.near:
            for q in ((20, 50, -108, -84, 58), (88, 112, -14, 10, 54), (-50, -24, 88, 110, 60)):
                k.box(*q[:4], base - 1, q[4], PLATES, ROOF)
            return
        # The yard of transformers, its frames, its lines.
        r = random.Random(s)
        for i in range(4):
            for j in range(3):
                x, y = -22 + 13 * i, 94 + 0 * j + 6.4 * j
                k.box(x, x + 7, y, y + 4, base - SINK, base + 5, MACHINE, TRIM)
                for g in (1.2, 3.5, 5.8):
                    k.box(x + g - 0.35, x + g + 0.35, y + 1.7, y + 2.4, base + 4.8, base + 8.2, STONE)
        for x in (-26, 0, 26):
            for g in (-1, 1):
                k.bar((x + 3 * g, 90, base - SINK), (x, 90, base + 19), 0.6, 0.6, TRIM)
            k.box(x - 7, x + 7, 89.6, 90.4, base + 16, base + 17, TRIM)
        for y in (89.8, 90.2):
            k.box(-30, 30, y - 0.08, y + 0.08, base + (16.9 if y > 90 else 15.6), base + (17.1 if y > 90 else 15.8), TRIM)
        for x, y, t, up in ((100, 96, 8, 12), (84, 102, 5.5, 9), (104, 78, 5, 14), (96, -8, 7, 10), (16, 100, 0, 0), (-104, 14, 6, 13), (-104, 30, 6, 10)):
            if t:
                drum(k, x, y, t, base, up, s + int(x), ("cone", "dome")[int(y) % 2], (SHELL, STONE)[int(up) % 2])
        for q in ((14, 40, -110, -88), (-106, -88, -8, 4), (-20, 8, -108, -90), (44, 60, 92, 110), (-112, -100, 84, 104), (100, 112, 30, 62)):
            clutter(k, q, base, 8, 6, s + int(q[0]), False)
        lamps(k, [(-112, -110), (110, -112), (112, 108), (-108, 111)], base, 24, 1.0, 4)


def cheminees(k, p, s):
    """The works of the great stacks: seven of them out of one roof, each of its own height, strapped to one another, one of
    them split from foot to head by its cleft; ducts as wide as streets climb into them."""
    rooted(k, facet(rect(-53, 53, -52, 52), 7)[0] if not k.far else rect(-52, 52, -51, 51), 44, 420)
    flute(k, rect(-48, 48, -47, 47), 40, 70, 17, BANDS, head=5, crest=0)
    stacks = ((-13, -6, 12.8, 8.2, 417), (11, 11, 11.6, 7.4, 356), (-13, 21, 10.0, 6.6, 301), (15, -16, 9.8, 6.4, 258), (-33, 9, 8.6, 6.0, 214), (32, 0, 8.0, 5.6, 178), (-4, -31, 7.8, 5.4, 146))
    if k.far:
        with k.heap("body"):
            k.box(-42, 40, -38, 40, 68, 92, PLATES, ROOF)
            for i, (x, y, r0, r1, top) in enumerate(stacks[:6]):
                k.loft([(ring(x, y, r0, 5, 0.4 * i), 66), (ring(x, y, r1 * 1.05, 5, 0.4 * i), top)], (STONE, SHELL)[i % 2], TRIM, TRIM)
        return
    flute(k, rect(-42, 42, -41, 39), 66, 92, 14, MACHINE, head=4, crest=2.4, seed=s, oriels=1)
    at = lambda i, z: lerp(stacks[i][2], stacks[i][3], min(1, max(0, (z - 90) / (stacks[i][4] - 90))) ** 0.8)
    for i, (x, y, r0, r1, top) in enumerate(stacks):
        n = k.by(14 if i < 4 else 11, 8, 5)
        m = max(3, round((top - 88) / 58))
        zs = [lerp(88, top, j / m) for j in range(m + 1)]
        prof, mats = [(0, 86), (r0 * 1.12, 86), (r0 * 1.12, 97), (r0, 99)], [TRIM, STONE, TRIM]
        for j, z in enumerate(zs[1:], 1):
            # Bands of stone and shell, a bronze hoop where they meet; the lip.
            q = at(i, z)
            if j < m:
                prof += [(q, z)] + ([(q + 0.7, z), (q + 0.7, z + 1.6), (q, z + 1.6)] if k.near else [])
                mats += [(STONE, SHELL)[(i + j) % 2]] + ([TRIM] * 3 if k.near else [])
            else:
                prof += [(q, z - 5), (q + 0.8, z - 4.6), (q + 0.8, z), (q - 0.9, z), (q - 1.2, z - 7), (0, z - 7)] if k.near else [(q, z), (0, z)]
                mats += [(STONE, SHELL)[(i + j) % 2], TRIM, TRIM, TRIM, UNDER, UNDER] if k.near else [STONE, TRIM]
        with k.part():
            with k.heap("body"):
                k.lathe(prof, n, mats, (x, y), flags=(1,))
            if i == 1:
                with k.heap("cut"), k.at(x, y, 0, 0.9):
                    k.box(at(1, 300) * 0.35, 30, -1.5, 1.5, 104, top - 16, TRIM)
        if not k.near:
            continue
        with loose(k):
            if i == 1:
                with k.at(x, y, 0, 0.9):
                    k.box(at(1, 300) * 0.3, at(1, 300) * 0.45, -0.5, 0.5, 106, top - 18, LAMP)
                    for z in range(120, int(top) - 30, 38):
                        k.box(2, at(1, z) + 0.5, -2.2, 2.2, z, z + 1.8, TRIM)
            # A ladder in its rail, landings, red lights under the lip.
            a = 2.2 + 1.7 * i
            for j in range(1, m):
                z = zs[j] - 14
                q = at(i, z)
                b = a + 0.5 * j
                k.hoop([(q - 0.1, z), (q + 1.9, z), (q + 1.9, z + 0.35), (q - 0.1, z + 0.35)], 5, [TRIM, TRIM, DECK, TRIM], (x, y), (b, b + 2.2))
                k.hoop([(q + 1.7, z + 0.2), (q + 1.9, z + 0.2), (q + 1.8, z + 1.7)], 5, TRIM, (x, y), (b, b + 2.2))
            u, v = math.cos(a + 1.0), math.sin(a + 1.0)
            for z0, z1 in zip(zs, zs[1:]):
                k.bar((x + u * (at(i, z0 + 9) + 0.9), y + v * (at(i, z0 + 9) + 0.9), z0 + 2), (x + u * (at(i, z1) + 0.9), y + v * (at(i, z1) + 0.9), z1 - 1), 1.0, 0.25, TRIM)
            for j in range(4):
                b = a + TAU * j / 4
                bulb(k, x + (r1 + 1.0) * math.cos(b), y + (r1 + 1.0) * math.sin(b), top - 8, 0.9)
    # Straps from one to the next, and the props that lean on the group.
    pairs = ((0, 1, 146), (0, 2, 176), (1, 2, 210), (0, 1, 244), (1, 3, 160), (0, 3, 206), (0, 2, 270), (0, 1, 318), (0, 4, 170), (1, 5, 140), (0, 6, 122), (2, 4, 128), (3, 5, 118))
    for a, b, z in pairs[:: k.by(1, 2, 1)]:
        (x0, y0), (x1, y1) = stacks[a][:2], stacks[b][:2]
        l = math.dist((x0, y0), (x1, y1))
        with k.at(x0, y0, 0, math.atan2(y1 - y0, x1 - x0)):
            k.box(0, l, -1.6, 1.6, z, z + 3.4, TRIM, DECK)
            if k.near:
                k.bar((at(a, z), 0, z - 9), (l - at(b, z), 0, z), 1.2, 1.2, TRIM)
    if k.near:
        for i, z in ((0, 146), (1, 146), (2, 176), (3, 160), (0, 244), (1, 244), (0, 318), (2, 270), (4, 128), (5, 118)):
            x, y = stacks[i][:2]
            q = at(i, z)
            k.hoop([(q - 0.4, z - 0.6), (q + 1.5, z - 0.6), (q + 1.5, z + 4), (q - 0.4, z + 4)], 12, TRIM, (x, y))
    for a, top, i in ((0.3, 168, 5), (2.8, 196, 4), (4.5, 138, 6), (1.7, 190, 2), (5.6, 150, 3)):
        x, y = stacks[i][:2]
        fly(k, (44 * math.cos(a), 43 * math.sin(a), 88), (x, y, top), 2.4, (6, 2.4), (9, 4))
    # The ducts: out of the roof, a bend, into the foot of a stack.
    for way, q in (([(-34, -26, 90), (-34, -26, 104), (-28, -20, 109), (-14, -8, 109)], 4.0), ([(30, -30, 90), (30, -30, 101), (25, -25, 105), (14, -15, 105)], 3.6), ([(32, 26, 90), (32, 26, 108), (26, 21, 113), (9, 10, 113)], 4.0), ([(-30, 30, 90), (-30, 30, 103), (-25, 27, 107), (-10, 19, 107)], 3.4)):
        k.pipe(way, q, k.by(12, 6, 3), SHELL)
        if k.near:
            x, y = way[0][:2]
            k.lathe([(0, 91), (q + 1.6, 91), (q + 1.6, 95), (q, 96), (0, 96)], 12, [MACHINE, MACHINE, TRIM], (x, y))
            fans(k, (x - 7, x + 7, y - 8.6, y - 5.2) if y < 0 else (x - 7, x + 7, y + 4.6, y + 6.6), 92)
    if k.near:
        with loose(k):
            for i, q in enumerate(((-47, -41.5, -44, 44), (41.5, 47, -44, 44), (-38, 38, 40.4, 46), (-38, 38, -46, -42))):
                clutter(k, q, 70, 5, 4, s + i, False)
            clutter(k, (0, 24, 24, 36), 92, 6, 4, s + 7, False)
            clutter(k, (-24, -8, -38, -32), 92, 5, 4, s + 8, False)
            lamps(k, rect(-47, 47, -46, 46), 70, 12, 0.7, 1)


def campanile(k, p, s):
    """The bell tower of the city: two blades that climb side by side, stage by stage, a blade of light between them; three
    bells hang in it under the last stage, and its two heads end at two heights."""
    rooted(k, facet(rect(-38, 38, -38, 38), 6)[0] if not k.far else rect(-37, 37, -37, 37), 50, 380)
    if k.far:
        with k.heap("body"):
            for w, d, z0, z1, m in ((60, 60, 48, 84, STONE), (44, 38, 82, 196, PIERS), (35.6, 31, 195, 262, BANDS), (29, 26, 261, 316, STONE)):
                k.box(-w / 2, w / 2, -d / 2, d / 2, z0, z1, m, ROOF)
            k.loft([(rect(-11.6, -1.6, -9, 9), 314), (rect(-11, -2, -8, 8), 340), ([(-4, 0)], 378)], [BANDS, TRIM], TRIM, TRIM)
            k.loft([(rect(1.6, 11.6, -9, 9), 314), (rect(2, 11, -8, 8), 336), ([(4, 0)], 356)], [BANDS, TRIM], TRIM, TRIM)
        return
    # Its foot: a hall of tall arches, a slab, statues of nobody on the corners.
    flute(k, rect(-31, 31, -31, 31), 46, 82, 12.4, BANDS, head=6, crest=0, round_=True)
    slab(k, rect(-33, 33, -33, 33), 81, 86, 1.2)
    stages = ((-22, 22, 19, 84, 152, 7.4), (-20, 20, 17.4, 149, 206, 6.8), (-17.4, 17.4, 15.4, 203, 262, 6.0))
    for i, (x0, x1, d, z0, z1, pitch) in enumerate(stages):
        for g in (-1, 1):
            o = rect(x0, -2.2, -d, d) if g < 0 else rect(2.2, x1, -d, d)
            o = [(x, y + 1.2 * g) for x, y in o]
            top = z1 + (5 if g < 0 else 0)
            flute(k, o, z0, top, pitch, (PIERS, BANDS)[(i + (g > 0)) % 2], head=5, crest=3, round_=i == 1, seed=s + i, beams=(lerp(z0, z1, 0.5),))
            if k.near:
                parapet(k, grown(o, -0.7), top, 1.2, 0.5)
        with k.heap("body"):
            # What joins them, set back; the light in it.
            k.box(-3.4, 3.4, -d + 5, d - 5, z0, z1 + 2, TRIM, DECK)
        if k.near:
            with k.heap("last"):
                for g in (-1, 1):
                    k.box(-0.45, 0.45, *sorted((g * (d - 5.3), g * (d - 4.6))), z0 + 4, z1 - 2, LAMP)
            for j in range(3):
                z = lerp(z0, z1, (j + 0.8) / 3.4)
                k.box(-4, 4, -d + 1.8, d - 1.8, z, z + 1.8, TRIM, DECK)
    # The room of the bells: open on four sides.
    o = rect(-15, 15, -13.4, 13.4)
    with k.part():
        with k.heap("body"):
            k.box(-15, 15, -13.4, 13.4, 260, 318, STONE, ROOF)
            k.box(-16, 16, -14.4, 14.4, 312, 318.6, STONE, DECK)
        with k.heap("cut"):
            with k.wall((-15, -40), (15, -40)):
                for x, w, h in ((8.2, 11.4, 305), (21.8, 11.4, 299)):
                    k.arch(x, w, 266, h, -100, 40, STONE, STONE, n=k.by(10, 4, 3))
            with k.wall((40, -13.4), (40, 13.4)):
                k.arch(13.4, 16, 266, 305, -100, 40, STONE, STONE, n=k.by(10, 4, 3))
    for i, (x, y, r, z) in enumerate(((-6.8, 0, 4.0, 296), (6.8, 3.4, 3.4, 291), (6.8, -5.2, 2.6, 292))):
        if not k.near and i:
            continue
        with k.part(late=True), k.heap("body"):
            # (Their rods run into the ceiling: nothing that hangs may be left out.)
            k.lathe([(0, z - r * 1.5), (r * 0.9, z - r * 1.9), (r * 1.04, z - r * 1.9), (r * 0.86, z - r * 1.3), (r * 0.64, z - r * 0.7), (r * 0.52, z - r * 0.2), (r * 0.25, z), (0, z + 0.5)] if k.near else [(0, z - r * 1.9), (r, z - r * 1.9), (r * 0.5, z), (0, z)], k.by(14, 5, 4), TRIM, (x, y))
            k.box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, z, 314, TRIM)
            k.box(x - 4.4, x + 4.4, y - 0.6, y + 0.6, z + 3, z + 4.6, TRIM)
            if k.near:
                k.lathe([(0, z - r * 2.35), (r * 0.17, z - r * 2.25), (r * 0.17, z - r * 1.9), (r * 0.06, z - r * 1.8), (r * 0.06, z - r * 1.2), (0, z - r * 1.2)], 5, TRIM, (x, y))
    if k.near:
        with loose(k):
            for x in (-13.4, 13.4):
                for y in (-11.8, 11.8):
                    bulb(k, x * 0.9, y * 0.9, 268.2, 0.9)
            for a, b in zip(o, o[1:] + o[:1]):
                n = 7
                for i in range(n):
                    x, y = lerp(a[0], b[0], (i + 0.5) / n), lerp(a[1], b[1], (i + 0.5) / n)
                    k.box(x * 1.05 - 0.6, x * 1.05 + 0.6, y * 1.05 - 0.6, y * 1.05 + 0.6, 318.3, 320.2, STONE)
    # The two heads.
    for g, z1, z2 in ((-1, 346, 379.4), (1, 338, 362)):
        x0, x1 = sorted((g * 1.8, g * 12.4))
        flute(k, rect(x0, x1, -9.6, 9.6), 316, z1 - 12, 5.0, BANDS, head=3, crest=1.6)
        a, b = sorted((g * 2.0, g * 10.0))
        flute(k, rect(a, b, -7.4, 7.4), z1 - 15, z1, 4.4, PIERS, head=2.4, crest=0)
        with k.part(late=True), k.heap("body"):
            q = square(g * 4.2, 0, 2.2, 3.0)
            k.loft([(rect(a, b, -7.4, 7.4), z1 - 0.3), (rect(a - 0.5, b + 0.5, -7.9, 7.9), z1 + 0.6), ([(lerp(u[0], v[0], 0.62), lerp(u[1], v[1], 0.62)) for u, v in zip(rect(a, b, -7.4, 7.4), q)], lerp(z1, z2, 0.32)), (q, lerp(z1, z2, 0.62)), ([(g * 3.4, 0)], z2)], [TRIM, SHELL, SHELL, TRIM], TRIM, TRIM, (0,))
        for y in (-1, 1):
            sweep(k, [(g * 23.6, y * 15, 90), (g * 23.8, y * 14.6, 150), (g * 21.4, y * 13.4, 206), (g * 18.6, y * 12, 262), (g * 16.6, y * 10.6, 312), (g * 12.6, y * 8.6, 336), (g * 6, y * 3, z1 + 9)], 1.6, (4.6, 1.3), (0, 1, 0), (13, 6))
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        # Piers of the foot, with a tall figure of two blades on each.
        q = square(x * 28.4, y * 28.4, 6.4)
        k.prism(q, 84, 93, STONE, STONE, bevel=0.5)
        if not k.near:
            with k.part(), k.heap("body"):
                k.loft([(square(x * 28.4, y * 28.4, 5), 80), (square(x * 28.4, y * 28.4, 1.6), 116)], TRIM, TRIM, TRIM)
        if k.near:
            with loose(k):
                for g, t in ((-1, 117), (1, 111)):
                    u = x * 28.4 + g * 1.0
                    k.loft([(square(u, y * 28.4, 1.4, 3.4), 92.6), (square(u + g * 0.4, y * 28.4, 1.6, 2.8), 103), (square(u - g * 0.3, y * 28.4, 0.3, 0.8), t)], TRIM, TRIM, TRIM)
                k.box(x * 28.4 - 0.3, x * 28.4 + 0.3, y * 28.4 - 0.9, y * 28.4 + 0.9, 93, 108, LAMP)
    if k.near:
        with loose(k):
            r = random.Random(s)
            for i in range(4):
                with k.at(turn=PI / 2 * i):
                    planted(k, (-17, -5, -30.6, -26), 86, r, 3)
                    planted(k, (5, 17, -30.6, -26), 86, r, 3)
                    for x in (-22, 22):
                        k.box(x - 0.5, x + 0.5, -31.6, -30.6, 85.8, 87.6, LAMP)
    # Its feet in the square: stairs of giants.
    for i in range(k.by(3, 1, 0)):
        k.box(-36 + 1.4 * i, 36 - 1.4 * i, -36 + 1.4 * i, 36 - 1.4 * i, 49, 51 + 1.6 * i, STONE, DECK)


def ruche(k, p, s):
    """The hill of homes: a mountain of thousands of dwellings stacked in steps on every side round three summits, a lit cleft
    and two streets through it, gardens on every roof."""
    r = random.Random(s)
    rooted(k, facet(rect(-117, 117, -117, 117), 12)[0] if not k.far else rect(-116, 116, -116, 116), 40, 290)
    peaks = ((-26, 22, 250, 74), (40, -22, 196, 66), (-34, -54, 142, 50))

    def rise(x, y):
        d = max(abs(x), abs(y))
        t = max(a * max(0.0, 1 - math.hypot(x - u, y - v) / (2.0 * w)) ** 0.92 for u, v, a, w in peaks)
        return 50 + t * min(1.0, (128 - d) / 46)
    pitch, half = k.by(16.2, 22.5, 45), k.by(7, 5, 2)
    boxes = []
    for i in range(-half + (0 if not k.far else 0), half + 1):
        for j in range(-half, half + 1):
            x, y = i * pitch, j * pitch
            h = rise(x, y)
            # The streets: one up between the summits, one across.
            way = min(abs(x - 9 - 0.35 * y), abs(y + 0.30 * x + 24) + (0 if x < 6 else 40))
            if way < pitch * 0.42 and not k.far:
                h = min(h, 54)
            h = min(272, 4 * round((h + r.uniform(-7, 7)) / 4))
            e = [r.uniform(-1.6, 2.2) if k.near else 0.4 for _ in range(4)]
            q = (max(-115, x - pitch / 2 - e[0]), min(115, x + pitch / 2 + e[1]), max(-115, y - pitch / 2 - e[2]), min(115, y + pitch / 2 + e[3]))
            if q[1] - q[0] > 5 and q[3] - q[2] > 5:
                boxes.append((q, max(h, 46) + 0.05 * ((i * 3 + j) % 5), i, j))
    mats = (PIERS, BANDS, PIERS, STONE, BANDS, PLATES)
    if not k.near:
        with loose(k):
            for q, h, i, j in boxes:
                if h > k.by(0, 48, 66):
                    k.box(*q, 39, h, mats[(i * 5 + j * 3) % (3 if k.far else 6)], (ROOF, DECK, STONE, ROOF, PLATES)[(i * 2 + j) % 5])
            if k.far:
                k.box(-34, -14, 12, 34, 200, 284, BANDS, ROOF)
            else:
                k.box(-32, -14, 14, 32, 200, 282, BANDS, ROOF)
        return
    with k.heap("body"):
        for q, h, i, j in boxes:
            k.box(*q, 38, h, mats[(i * 5 + j * 3) % 6], DECK)
    # The highest house, the cleft that parts the hill, passages under it.
    flute(k, rect(-33, -13, 12, 34), 230, 276, 6.6, BANDS, head=4, crest=3, seed=s, oriels=2)
    glass_house(k, -23, 23, 5, 275, 282, 6, 0.3, 0.3)
    with k.at(0, 0, 0, 1.23):
        cleft(k, (-160, 160, 1.6, 7.0), 62, 262, 30, top=120, deep=60)
    height = {(i, j): h for _, h, i, j in boxes}
    with loose(k):
        for q, h, i, j in boxes:
            x0, x1, y0, y1 = q
            for n, (di, dj) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                low = height.get((i + di, j + dj), 40)
                if h - low < 7:
                    continue
                a, b = rect(x0, x1, y0, y1)[n], rect(x0, x1, y0, y1)[(n + 1) % 4]
                l = math.dist(a, b)
                with k.wall(a, b):
                    z = max(low, 46) + r.uniform(2, 5)
                    while z < h - 5:
                        # Dwellings that stand out, each with its terrace on the roof of the one below.
                        w, x = r.uniform(4.2, 7.6), r.uniform(0.6, max(0.8, l - 7))
                        t, d = r.choice((3.6, 3.6, 7.6)), r.uniform(1.6, 3.8)
                        k.box(x, min(x + w, l - 0.3), z, min(z + t, h - 0.6), -0.5, d, r.choice((BANDS, BANDS, STONE, PLATES)), r.choice((DECK, STONE, TRIM)))
                        z += t + r.uniform(1.0, 6.5)
            w, d = x1 - x0, y1 - y0
            if h < 50:
                continue
            u = r.random()
            if u < 0.62:
                g = r.uniform(0.3, 0.5)
                b = (x0 + 1.6, x1 - 1.6, y0 + 1.6, lerp(y0, y1, g)) if r.random() < 0.5 else (x0 + 1.6, lerp(x0, x1, g), y0 + 1.6, y1 - 1.6)
                with whole(k):
                    k.box(*b, h - SINK, h + 0.8, STONE, DECK)
                    for _ in range(2):
                        v = (r.uniform(b[0] + 1, b[1] - 1), r.uniform(b[2] + 1, b[3] - 1))
                        t = r.uniform(1.7, 2.9)
                        lump(k, *v, h + 0.3, h + 0.8 + t * 1.8, t, r, 6, True)
            if u > 0.40:
                v = (r.uniform(x0 + 5, x1 - 4), r.uniform(y0 + 5, y1 - 4))
                k.box(v[0] - r.uniform(2, 3.4), v[0] + r.uniform(2, 3), v[1] - r.uniform(2, 3), v[1] + r.uniform(2, 3), h - SINK, h + r.choice((3.4, 3.8, 7)), r.choice((BANDS, STONE)), r.choice((DECK, SHELL, ROOF)))
        for _ in range(26):
            # Lamps down in the streets.
            y = r.uniform(-100, 100)
            bulb(k, 9 + 0.35 * y + r.uniform(-3, 3), y, r.uniform(58, 70), 1.2)
    for y, z in ((-78, 84), (-44, 112), (-12, 104), (30, 140), (62, 96), (84, 78)):
        x = 9 + 0.35 * y
        span(k, (x - 15, y + 2), (x + 15, y - 2), z, 5, 2.2)


# ---- The great ones ----

def colonnade(k, a, b, z0, z1, n, out=4.0, thick=3.0, deep=True):
    """A row of giant piers before a wall of glass, under a heavy ledge; from a to b, left to right from outside."""
    l = math.dist(a, b)
    if k.far:
        return
    with k.wall(a, b):
        k.box(0, l, z1 - 5, z1 + 0.8, -0.5, out + 1.4, STONE, DECK)
        k.box(0, l, z0 - SINK, z0 + 1.8, -0.5, out + 1.4, STONE, DECK)
        if deep:
            k.box(1.0, l - 1.0, z0 + 1, z1 - 4, -0.6, 0.35, BANDS)
        m = n
        for i in range(m + 1) if k.near else ():
            x = lerp(thick * 0.7, l - thick * 0.7, i / m)
            w = thick
            # Each pier is two blades and the dark between them.
            with loose(k):
                for g in (-1, 1):
                    k.box(*sorted((x + g * w * 0.14, x + g * w * 0.5)), z0 + 1.5, z1 - 4.6, -0.2, out + 0.35 * g, STONE)
                k.box(x - w * 0.3, x + w * 0.3, z0 + 1.4, z1 - 4.8, -0.35, out - 1.2, TRIM)


def palais(k, p, s):
    """The seat of power: terrace upon terrace, wings with colonnades, courts of water, a way of stairs in the axis; at its end
    the great hall under a ribbed dome that the cleft parts from front to back, two blades of stone rising out of it."""
    r = random.Random(s)
    b0, b1, b2, b3 = 50, 58, 70, 84
    with k.heap("body"):
        o = facet(rect(-174, 174, -174, 174), 22)[0] if not k.far else rect(-172, 172, -172, 172)
        k.loft([(o, -66), (o, b0)] if k.far else [(o, -66), (o, 0), (o, b0)], [PIERS] if k.far else [UNDER, STONE if k.near else PIERS], DECK, TRIM)
        for q, z in ((rect(-160, 160, -100, 164), b1), (rect(-142, 142, -46, 152), b2), (rect(-104, 104, -22, 136), b3)) if not k.far else ():
            k.prism(q, b0 - 3, z, STONE, DECK, TRIM, bevel=1.0)
    if k.near:
        o = rect(-174, 174, -174, 174)
        for i in range(4):
            windows(k, o[i], o[(i + 1) % 4], 12, 42, 25, 6, 0.55, (BANDS, PIERS)[i % 2], ends=26, arched=True)
    # The great hall: a drum between two ledges, its dome, the cleft through both.
    c, n = (0, 58), k.by(40, 16, 8)
    up = lambda f: (64 * math.cos(f), 118 + 50 * math.sin(f))
    if k.far:
        with loose(k):
            for q, z in ((rect(-150, 150, -60, 156), b2 - 2), (rect(-104, 104, -22, 136), b3)):
                k.prism(q, b0 - 1, z, STONE, DECK)
            k.loft([(ring(*c, 66, n), b3 - 1), (ring(*c, 64, n), 118), (ring(*c, 47, n), 152), (ring(*c, 14, n), 167)], [PIERS, SHELL], SHELL, TRIM)
            for g in (-1, 1):
                k.loft([(square(g * 9, 58, 9, 40), 150), ([(g * 6, 58)], 188)], STONE, TRIM, TRIM)
                k.box(*sorted((g * 80, g * 137)), 14, 128, b2 - 3, 112, PIERS, SHELL)
                k.box(*sorted((g * 112, g * 146)), -24, 22, b2 - 3, 134, BANDS, SHELL)
                k.box(*sorted((g * 112, g * 146)), 110, 147, b2 - 3, 126, PIERS, ROOF)
            k.box(-46, 46, -14, 10, b3 - 2, 124, PIERS, ROOF)
            k.loft([(rect(-24, 24, -122, -20), b0 - 1), (rect(-24, 24, -21, -20), b3 + 1)], STONE, DECK, TRIM)
        k.inlay(b0, DECK, [(rect(*sorted((g * 34, g * 104)), -150, -96), WATER) for g in (-1, 1)])
        return
    with k.part():
        with k.heap("body"):
            prof = [(0, b3 - 2), (70, b3 - 2), (70, b3 + 4), (62, b3 + 4.4), (62, 111), (67, 112.4), (67, 117.6), (64, 118)] + [up(PI / 2 * i / k.by(9, 4, 1)) for i in range(1, k.by(9, 4, 1))] + [(0, 168)]
            k.lathe(prof, n, [TRIM, STONE, DECK, k.by(STONE, PIERS, PIERS), STONE, STONE, DECK, SHELL], c)
        with k.heap("cut"):
            k.box(-6, 6, -60, 160, 106, 190, TRIM)
            if k.near:
                for i in range(n):
                    a = TAU * (i + 0.5) / n
                    if abs(math.cos(a)) > 0.22:
                        with k.at(*c, 0, a + PI / 2), k.wall((-6, -63.2), (6, -63.2)):
                            k.arch(6, 5.4, b3 + 5.4, 108, -3.4, 3, STONE, BANDS, n=5)
    with loose(k):
        k.box(-6.4, 6.4, 0, 116, 104, 108, BANDS, SHELL)
        if k.near:
            for g in (-1, 1):
                k.box(*sorted((g * 5.9, g * 6.6)), 6, 110, 108.5, 110.2, LAMP)
            for i in range(9):
                y = 6 + 13 * i
                z = 118 + 50 * math.sqrt(max(0.0, 1 - ((y - 58) / 64) ** 2)) - 5
                k.box(-8, 8, y - 1.2, y + 1.2, z, z + 2.4, TRIM, DECK)
                k.box(-7, 7, y - 0.8, y + 0.8, lerp(110, z, 0.5), lerp(110, z, 0.5) + 1.8, TRIM, DECK)
    m = k.by(26, 10, 0)
    for i in range(m):
        # Ribs: from the ledge of the drum over the dome, as far as the cleft.
        a = TAU * (i + 0.5) / m
        if abs(math.cos(a)) < 0.12:
            continue
        way = [(66.4, 112)] + [(q + 1.2, z + 1.4) for q, z in (up(PI / 2 * f) for f in ((0.02, 0.18, 0.36, 0.54, 0.72, 0.86) if k.near else (0.05, 0.45, 0.82)))]
        way = [(q, z) for q, z in way if abs(q * math.cos(a)) > 8]
        if len(way) > 2:
            k.beam([(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for q, z in way], k.by(2.0, 3.2, 1), [lerp(4.4, 1.8, j / (len(way) - 1)) for j in range(len(way))], TRIM, (-math.sin(a), math.cos(a), 0))
    for g in (-1, 1):
        # The two blades over it.
        with k.part(late=True), k.heap("body"):
            k.loft([(rect(*sorted((g * 6.4, g * 15)), 34, 82), 150), (rect(*sorted((g * 6.2, g * 12)), 42, 76), 168), (rect(*sorted((g * 5.6, g * 8)), 52, 64), 181), (rect(*sorted((g * 5.2, g * 5.9)), 56.6, 59), 189.4)], [STONE, STONE, TRIM], TRIM, TRIM, (0, 0, 0))
    if k.near:
        for z in (156, 165, 174):
            k.box(-7, 7, 55, 61, z, z + 1.8, TRIM, DECK)
        k.box(-0.6, 0.6, 57.4, 58.6, 152, 183, LAMP)
    # The porch: eight giant piers, a slab; ribs lean from it on the drum.
    k.box(-50, 50, -16, 8, b3 - 1, b3 + 2.4, STONE, DECK)
    for i in range(k.by(10, 6, 0)):
        x = lerp(-45, 45, i / k.by(9, 5, 1))
        for g in (-1, 1) if k.near else (0,):
            k.box(x + g * 1.9 - 1.3, x + g * 1.9 + 1.3, -13.6 + 0.6 * g, -8.4, b3 + 2, 123, STONE)
        if k.near:
            k.box(x - 1.0, x + 1.0, -12, -9, b3 + 2, 123, TRIM)
            sweep(k, [(x, -10, 122), (x, -9.6, 131), (x, -2, 137.6), (x, 6, 137), (x * 0.94, lerp(13, 20, abs(x) / 45), 128)], 1.7, (4, 2), (1, 0, 0), (8, 3))
    stratum(k, (-51, 51, -18, 4), 122, 131, 2.4)
    stratum(k, (-40, 40, -14, 2), 131, 136, 1.6)
    colonnade(k, (-46, 1), (46, 1), b3 + 2, 122, 10, 2, 2, True)
    for g in (-1, 1):
        # The wings: a long colonnade on each side, a pavilion at each end, a ribbed gallery along the ridge.
        x0, x1 = sorted((g * 80, g * 136))
        with k.heap("body"):
            k.prism(rect(x0, x1, 14, 128), b2 - 2, 108, k.by(STONE, PIERS, PIERS), ROOF, TRIM, bevel=1.0)
        side = ((g * 136, 24), (g * 136, 118)) if g > 0 else ((g * 136, 118), (g * 136, 24))
        colonnade(k, *side, b2, 104, 16, 5, 3)
        back = ((x1, 128), (x0, 128))
        colonnade(k, *back, b3, 104, 9, 4, 3)
        a, b = sorted((g * 96, g * 122))
        rib_hall(k, (a, b, 26, 118), 108, 13, k.by(11, 14, 9))
        if k.near:
            stratum(k, (*sorted((g * 124, g * 134)), 30, 112), 108, 112)
            with loose(k):
                for i in range(6):
                    planted(k, (*sorted((g * 83, g * 92)), 30 + 14 * i, 40 + 14 * i), 108, r, 2)
        for y0, y1, z, t in ((-26, 22, 121, 0), (112, 148, 116, 1)):
            q = (*sorted((g * 108, g * 148)), y0, y1)
            flute(k, rect(*q), b2 - 3, z, 9.6, BANDS, head=5, crest=2.6, round_=True)
            m = (q[0] + 4, q[1] - 4, q[2] + 4, q[3] - 4)
            stratum(k, m, z, z + 6, 2)
            m = (m[0] + 5, m[1] - 5, m[2] + 5, m[3] - 5)
            if t == 0:
                with k.at((m[0] + m[1]) / 2, (m[2] + m[3]) / 2):
                    w, d = m[1] - m[0], m[3] - m[2]
                    k.loft([(square(0, 0, w, d), z + 5.7), (square(0, 0, w, d), z + 8.4), (square(0, 0, w * 0.5, d * 0.5), z + 15), (square(0, 0, w * 0.16, d * 0.16), z + 22)], [BANDS, SHELL, SHELL], TRIM, TRIM)
                    k.mast(0, 0, z + 21, 0.9, 15)
            else:
                basin(k, rect(*m), z + 6, 0.9, 1.4)
        # Courts between the hall and the wings: water, trees in rows.
        for x0, x1, y0, y1, z in ((112, 134, -92, -52, b1), (34, 56, -166, -108, b0), (70, 98, -90, -56, b1)):
            if k.near:
                basin(k, rect(*sorted((g * x0, g * x1)), y0, y1), z, 1.0, 1.6)
            else:
                k.inlay(z, DECK, [(rect(*sorted((g * x0, g * x1)), y0, y1), WATER)])
        if k.near:
            flight(k, (g * 124, -52), (g * 124, -34), 16, b2 - 12, b2)
        with loose(k):
            for i in range(k.by(9, 4, 0)):
                y = -164 + k.by(6.6, 15, 1) * i
                for x in (30, 60) if k.near else (45 + 15,):
                    tree(k, g * x, y, b0, 3.4 if k.near else 5, r, True)
            for i in range(k.by(5, 2, 0)):
                for x in (66, 102):
                    tree(k, g * x, -90 + k.by(8, 26, 1) * i, b1, 3.4 if k.near else 5, r, False)
            if k.near:
                for q in ((66, 100, -163, -150), (106, 150, -163, -150), (66, 100, -140, -112), (106, 150, -140, -112)):
                    # The gardens of the forecourt: beds in frames, a figure of blades in the middle of each.
                    x0, x1 = sorted((g * q[0], g * q[1]))
                    k.box(x0, x1, q[2], q[3], b0 - SINK, b0 + 0.8, STONE, DECK)
                    k.box(x0 + 2, x1 - 2, q[2] + 2, q[3] - 2, b0, b0 + 1.5, SHELL)
                    for i in range(4):
                        tree(k, lerp(x0 + 5, x1 - 5, i / 3), q[2] + 4 + (q[3] - q[2] - 8) * (i % 2), b0 + 1.4, r.uniform(2.6, 3.6), r, False)
                for i in range(7):
                    x, y = g * 26, -165 + 16 * i
                    if y < -104 or y > -100:
                        # Lights along the way: two blades.
                        z = b0 if y < -100 else b1
                        k.box(x - 1.4, x + 1.4, y - 1.4, y + 1.4, z - SINK, z + 1.4, STONE)
                        for e, t in ((-1, 11), (1, 9)):
                            k.loft([(square(x + e * 0.8, y, 0.5, 1.6), z + 1.2), (square(x + e * 0.4, y, 0.2, 0.7), z + t)], TRIM, TRIM, TRIM)
                        k.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, z + 3, z + 7.6, LAMP)
        # Low houses of the guard along the forecourt.
        stratum(k, (*sorted((g * 156, g * 171)), -160, -106), b0, b0 + 8, 3)
        colonnade(k, *(((g * 156, -106), (g * 156, -160)) if g > 0 else ((g * 156, -160), (g * 156, -106))), b0, b0 + 7.4, 10, 1.2, 1.2, False)
    # The way: broad stairs in the axis, water down the middle of them, lit from its edges.
    if not k.near:
        with k.heap("body"):
            k.loft([(rect(-24, 24, -122, -20), b0 - 1), (rect(-24, 24, -21, -20), b3 + 1)], STONE, DECK, TRIM)
    for y0, y1, w, z0, z1 in ((-122, -99, 40, b0, b1), (-66, -45, 40, b1, b2), (-42, -21, 40, b2, b3)) if k.near else ():
        steps = k.by(9, 3, 1)
        for g in (-1, 1):
            with loose(k):
                for i in range(steps):
                    a, b = sorted((g * (4.3 - 0.07 * i), g * (w / 2 + 3.2 + 0.07 * i)))
                    k.box(a, b, lerp(y0, y1, i / steps), lerp(y0, y1, (i + 1) / steps) + (0.1 if i < steps - 1 else 0.6), z0 - SINK, lerp(z0, z1, (i + 1) / steps) - 0.05, STONE, DECK)
            k.box(*sorted((g * (w / 2 + 3.6), g * (w / 2 + 7))), y0 - 1, y1 + 0.6, z0 - SINK, z1 + 1.4, STONE, DECK)
        for i in range(3):
            k.box(-4.4, 4.4, lerp(y0, y1, i / 3), y1 + 0.5, z0 - SINK, lerp(z0, z1, (i + 1) / 3) - 0.8, STONE, WATER)
    if k.near:
        k.inlay(b0, DECK, [(rect(-24, 24, -172, -123), STONE), (rect(-21, 21, -170, -124), DECK), (rect(-4.6, 4.6, -170, -124), TRIM), (rect(-3.6, 3.6, -170, -124), WATER), (rect(-162, 162, -108.4, -106.4), STONE)] + [(rect(-162, 162, y, y + 1), STONE) for y in (-147, -144)])
        k.inlay(b1, DECK, [(rect(-24, 24, -98.4, -67), STONE), (rect(-21, 21, -97.6, -67.6), DECK), (rect(-3.6, 3.6, -97.6, -67.6), WATER)] + [(ring(0, -82, q, 30), m) for q, m in ((14, STONE), (12.6, DECK), (9, TRIM), (8.2, WATER))])
        with loose(k):
            lamps(k, [(-158, -98), (158, -98), (158, 162), (-158, 162)], b1, 20, 0.9, 1)
            for g in (-1, 1):
                for y in (-120, -64, -40):
                    z = {-120: b1, -64: b2, -40: b3}[y]
                    k.box(*sorted((g * 23.6, g * 26.4)), y, y + 3, z + 1, z + 5, STONE, LAMP)
            for i, q in enumerate(((-60, 60, 139, 150), (-138, -110, 153, 162), (110, 138, 153, 162))):
                clutter(k, q, b2 if i == 0 else b1, 8, 4, s + i, False)


def arene(k, p, s):
    """The arena: a bowl broken in two by the cleft, its halves slid past one another, one a third higher than the other and
    under a sail of ribs; a field with its rings and lines, four leaning masts of light, ramps that wind up its flanks."""
    r, z, flat = random.Random(s), 40.0, 0.74
    if k.far:
        with k.heap("body"):
            k.prism(rect(-154, 154, -154, 154), -33, 44, PIERS, ROOF, TRIM)
            for g, h, a in ((1, 82, 0.0), (-1, 70, PI)):
                k.hoop([(80, 42), (144, 42), (147, h), (134, h)], 5, [TRIM, (PIERS, BANDS)[g > 0], STONE, SHELL], (5 * g, 3 * g), (a + 0.12, a + PI - 0.12), flat + 0.1)
            k.prism(oval(0, 0, 78, 60, 8), 43, 45, STONE, DECK)
            k.inlay(45, DECK, [(oval(0, 0, 74, 56, 8), TRIM), (oval(0, 0, 62, 45, 8), DECK)])
        with loose(k):
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.bar((x * 124, y * 118, 43), (x * 100, y * 88, 92), 3, 4, TRIM)
        return
    c4 = facet(rect(-156, 156, -156, 156), 20)[0]
    with k.heap("body"):
        k.loft([(c4, -33), (c4, 0), (c4, z)], [UNDER, STONE if k.near else PIERS], DECK, TRIM)
    # Its field: a floor of rings, sunk a little, ways in from both ends.
    field = oval(0, 0, 80, 80 * flat, k.by(44, 18, 8))
    k.prism(field, z - 1, z + 2, STONE, DECK)
    e = lambda f, m: (oval(0, 0, 80 * f, 80 * f * flat, k.by(44, 18, 8)), m)
    marks = [e(0.955, STONE), e(0.93, TRIM), e(0.80, STONE), e(0.775, DECK)]
    if k.near:
        marks += [(rect(-56, 56, y - 0.45, y + 0.45), STONE) for y in (-27, 27)] + [(rect(x - 0.45, x + 0.45, -27, 27), STONE) for x in (-56, -28, 28, 56)] + [(ring(0, 0, q, 28), m) for q, m in ((15, STONE), (14.1, ROOF), (6, STONE), (5.2, LAMP), (4.6, DECK))] + [(rect(-0.45, 0.45, -27, -15), STONE), (rect(-0.45, 0.45, 15, 27), STONE)]
    k.inlay(z + 2, DECK, marks)
    tiers = k.by(9, 4, 1)
    halves = ((1, (5, 3), 75.6, 0.0, 0.09), (-1, (-5, -3), 66.0, PI, 0.11))
    for g, c, h, a, gap in halves:
        a0, a1 = a + gap, a + PI - gap
        # Highest over the middle of each side, in stretches.
        high = lambda t, h=h, a=a: h + 7 * math.sin(t - a) + (2.6 if math.sin(7.3 * t + g) > 0.2 else 0)

        def seats(t, high=high):
            y = high(t)
            q = [(84, z - 1), (143, z - 1), (143, z + 12), (145, z + 14), (147, y - 6), (150, y - 5), (150, y), (139, y)]
            for j in range(tiers):
                u, v = lerp(y - 4, z + 7, (j / tiers) ** 0.86), lerp(138, 84, (j + 1) / tiers)
                q += [(lerp(138, 84, j / tiers), u), (v, u)]
            return q
        mats = [TRIM, STONE, STONE, k.by(BANDS, PIERS, BANDS), STONE, STONE, DECK, STONE] + [DECK, STONE] * tiers
        with k.heap("body"):
            k.hoop(seats, k.by(40, 14, 5), mats, c, (a0, a1), flat)
            flattened(k)
        at = lambda q, t, y: (c[0] + q * math.cos(t), c[1] + q * flat * math.sin(t), y)
        m = k.by(24, 7, 0)
        for i in range(m):
            # Ribs: from the ground along the wall; on the high half they go on as the bones of a sail.
            t = lerp(a0 + 0.05, a1 - 0.05, i / (m - 1))
            y = high(t)
            side = (math.sin(t), -math.cos(t) * flat, 0)
            if g > 0:
                way = [(152, z - 0.4), (151, lerp(z, y, 0.6)), (151.4, y + 1), (147, y + 6.4), (135, y + 8.4), (118, y + 6.6), (104, y + 2.8)]
            else:
                way = [(152, z - 0.4), (150.6, lerp(z, y, 0.6)), (152, y + 2), (147, y + 5), (140, y + 2.6), (137, y - 1)]
            way = way[:1] + curve(way[1:], 8) if k.near else [way[0], way[2], way[-1]]
            k.beam([at(q, t, w) for q, w in way], k.by(1.5, 2.6, 1), [lerp(4.2, 1.2, j / (len(way) - 1)) for j in range(len(way))], TRIM, side)
        if g > 0:
            # The sail between them, in strips, light under its edge.
            for q0, q1, u0, u1, w in () if not k.near else ((146, 134, 6.0, 8.0, 0), (132, 119, 8.0, 6.4, 1), (117, 105, 6.2, 2.8, 0)):
                k.hoop(lambda t, q0=q0, q1=q1, u0=u0, u1=u1: [(q1, high(t) + u1), (q0, high(t) + u0), (q0, high(t) + u0 + 0.5), (q1, high(t) + u1 + 0.5)], k.by(30, 10, 0), [TRIM, TRIM, SHELL, TRIM], c, (a0 + 0.05, a1 - 0.05), flat)
                flattened(k)
        if not k.near:
            continue
        with loose(k):
            for i in range(11):
                # Aisles down the seats, mouths of the ways in.
                t = lerp(a0 + 0.10, a1 - 0.10, i / 10)
                y = high(t)
                way = [at(137, t, y - 3.4), at(lerp(138, 84, 0.45), t, lerp(y - 4, z + 7, 0.45 ** 0.86) + 0.4), at(86, t, z + 7.4)]
                k.beam(way, 2.6, 1.6, STONE, (math.sin(t), -math.cos(t) * flat, 0))
                u = at(113, t + 0.13, 0)
                if i < 10:
                    with k.at(u[0], u[1], 0, math.atan2(u[1] - c[1], u[0] - c[0])):
                        w = lerp(y - 4, z + 7, 0.46 ** 0.86)
                        k.box(-4, 5, -3, 3, w - 5, w + 3.0, STONE, DECK)
                        k.box(-4.3, -3.8, -2.2, 2.2, w - 1.6, w + 2.2, LAMP)
            for i in range(32):
                # Piers of the lower storey, boxes hung on the upper.
                t = lerp(a0 + 0.03, a1 - 0.03, (i + 0.5) / 32)
                u = at(143, t, 0)
                y = high(t)
                with k.at(u[0], u[1], 0, math.atan2(math.sin(t), math.cos(t) * flat)):
                    k.box(-1, 2.6, -1.4, 1.4, z - 0.4, z + 14, STONE)
                    if r.random() < 0.55:
                        w = r.uniform(z + 16, max(z + 17, y - 14))
                        k.box(-1, r.uniform(5, 8), -r.uniform(3, 6), r.uniform(3, 6), w, w + r.uniform(4, 8), r.choice((BANDS, PLATES, STONE)), r.choice((ROOF, DECK)))
            for i in range(26):
                # Lamps under the rim.
                t = lerp(a0 + 0.05, a1 - 0.05, i / 25)
                u = at(138.6, t, high(t) - 1.0)
                k.box(u[0] - 0.7, u[0] + 0.7, u[1] - 0.7, u[1] + 0.7, u[2] - 0.4, u[2] + 0.6, LAMP)
        # A ramp that winds up its flank.
        for t0, t1 in ((a0 + 0.35, a0 + 1.25), (a1 - 0.3, a1 - 1.1)):
            f = lambda t, t0=t0, t1=t1: lerp(z + 0.5, z + 17, (t - t0) / (t1 - t0))
            lo, hi = min(t0, t1), max(t0, t1)
            k.hoop(lambda t: [(146, f(t) - 1.6), (153.4, f(t) - 1.6), (153.4, f(t) + 1.2), (152.8, f(t) + 1.2), (152.8, f(t)), (146, f(t))], 10, [TRIM, STONE, STONE, STONE, DECK, STONE], c, (lo, hi), flat)
            flattened(k)
    # The two gates of the cleft: walls of bronze, a bridge over each, lights.
    for g in (-1, 1):
        x0, x1 = sorted((g * 90, g * 146))
        span(k, (g * 118, -22), (g * 118 + 3, 22), 62, 8, 3)
        span(k, (g * 100, -18), (g * 100 + 2, 18), 52, 5, 2.4)
        if k.near:
            with loose(k):
                for x in (92, 108, 124, 140):
                    k.box(g * x - 0.6, g * x + 0.6, g * 4 - 0.6, g * 4 + 0.6, z - SINK, z + 7, TRIM)
                    k.box(g * x - 1.1, g * x + 1.1, g * 4 - 1.1, g * 4 + 1.1, z + 7, z + 8, LAMP)
            for i in range(5):
                k.box(*sorted((g * (80 + 2 * i), g * 97)), -11, 11, z - SINK, z + 1.85 - 0.4 * i, STONE, DECK)
    # The masts: they lean in over the field, a bank of lights on each.
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        a, b = (x * 124, y * 118), (x * 100, y * 88)
        k.beam([(*a, z - 0.4), (lerp(a[0], b[0], 0.35), lerp(a[1], b[1], 0.35), 66), (*b, 88)], k.by(2.6, 3, 1), [6, 4, 2], TRIM, (a[1] - b[1], b[0] - a[0], 0))
        with k.at(b[0], b[1], 0, math.atan2(-y, -x)):
            k.box(-0.6, 1.4, -9, 9, 85, 93.4, TRIM)
            for i in range(k.by(3, 1, 0)):
                k.box(1.2, 1.9, -8.4, 8.4, 85.8 + 2.5 * i, 87.6 + 2.5 * i, LAMP)
    # The corners of its deck: groves, small houses, water; steps to the street.
    with loose(k):
        for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            with k.at(turn=PI / 2 * i):
                if k.near:
                    for j in range(24):
                        u, v = r.uniform(-150, -112), r.uniform(-150, -112)
                        if u + v < -276 or u + v > -232 or math.hypot(u + 124, v + 118) < 9:
                            continue
                        tree(k, u, v, z, r.uniform(3.4, 5.6), r, None)
                    stratum(k, (-104, -72, -153, -138), z, z + 7)
                    stratum(k, (-98, -76, -151, -141), z + 7, z + 12)
                    stratum(k, (112, 134, -151, -140), z, z + 6)
                    basin(k, rect(76, 104, -150, -139), z, 0.9, 1.4)
                    planted(k, (-60, -30, -151, -146), z, r, 5)
                    planted(k, (30, 60, -151, -146), z, r, 5)
                    k.box(-14, 14, -155, -150, z - SINK, z + 1.2, STONE, DECK)
                else:
                    k.box(-96, -72, -152, -140, z - 1, z + 10, BANDS, ROOF)
    if k.near:
        for i in range(4):
            a, b = [(turned([q], PI / 2 * i)[0]) for q in ((-132, -156), (132, -156))]
            windows(k, a, b, 8, 34, 21, 5, 0.55, (BANDS, PIERS)[i % 2], arched=True)
        with loose(k):
            lamps(k, rect(-153, 153, -153, 153), z, 34, 1.2, 3)


def parc2(k, p, s):
    """The wood: a long hill climbs aslant across the block in terraces and banks, thick with trees; at its crest the ribs of a
    great nave that nobody finished or that fell; a straight canal at its foot, a row of dark trees along it."""
    h, r = 58.0, random.Random(s)
    lean, up = 1.08, 3.7
    # The levels: each an oval that wavers, nearer the steep side than the one below.
    levels = []
    for i, (a, b, x, y) in enumerate(((49, 31.0, 11, 0), (43, 25.5, 13, 0), (35, 20, 15.4, 1), (27, 14.5, 17, 3), (18, 9.6, 18, 5))):
        n = k.by(18, 10, 7)
        q = [(a * (1 + 0.06 * math.sin(3 * w + i) + 0.05 * math.sin(5 * w + 2 * i)) * math.cos(w), b * (1 + 0.09 * math.sin(2 * w + 0.7 * i)) * math.sin(w)) for w in (TAU * j / n for j in range(n))]
        levels.append([(min(49.2, max(-27, u)), min(49.2, max(-49.2, v))) for u, v in turned(q, lean, (0, 0)) for u, v in ((u + x, v + y),)])
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * 95, h, STONE, SHELL, foot=18, sides=[k.style["mur"] if k.near else PIERS] * 4)
    crest = lambda f, g: (18 + f * math.cos(lean) - g * math.sin(lean), 5 + f * math.sin(lean) + g * math.cos(lean))
    top = h + 5 * up
    if k.far:
        k.inlay(h, SHELL, [(rect(-43, -36.4, -49.6, 49.6), WATER)])
        with loose(k):
            for i, m in ((1, STONE), (3, SHELL)):
                k.loft([(levels[i], h - 1), (about(levels[i], 0.93, middle(levels[i])), h + up * (i + 1.4))], [m], SHELL, TRIM)
            for x, y, z, t in ((16, -26, 65, 13), (34, 8, 66, 13), (26, 34, 66, 12), (8, 14, 66, 11), (-12, -34, 57, 11), (-14, 36, 57, 10), (30, -8, 66, 12), (4, -42, 57, 10), (42, 44, 57, 10)):
                lump(k, x, y, z - 4, z + t * (1.5 if z > 60 else 1.25), t, r, 5)
            for g in (-1, 1):
                k.loft([(square(*crest(0, 7 * g), 5, 5), top - 3), (square(*crest(2, 4 * g), 3, 3), 92)], TRIM, TRIM, TRIM)
        return
    c = rect(-50, 50, -50, 50)
    arcades(k, 24, h - 7, h)
    with k.heap("cut"):
        k.box(-43.2, -36.2, -60, 60, 51, h + 30, STONE, TRIM)
    with k.heap("last"):
        k.box(-43.6, -35.8, -49.4, 49.4, 50, 55.4, WATER, WATER)
        if k.near:
            # The lock: two pairs of gates, higher water between them.
            for y in (-14, 6):
                for g in (-1, 1):
                    k.bar((-39.7 + 3.9 * g, y, 55.8), (-39.7 + 0.1 * g, y + 1.8, 55.8), 0.7, 5.6, TRIM)
            k.box(-43.6, -35.8, -14, 6, 54, 56.7, WATER, WATER)
    for i, o in enumerate(levels):
        # By turns a wall of old stones and a bank of grass.
        with k.heap("body"):
            q = about(o, 0.93, middle(o))
            k.loft([(o, h - 1), (o, h + up * i + 0.3), (q if i % 2 else about(o, 0.985, middle(o)), h + up * (i + 1))], [SHELL if i % 2 else STONE], SHELL, TRIM)
    # The ways: along the canal, round the hill, straight up it by stairs.
    ways = [([(-31.6, -51), (-31.6, 0), (-31.6, 51)], 3.2), ([(-31.6, 41), (-14, 43), (0, 46.6), (14, 51)], 2.6), ([(-31.6, -30), (-22, -36), (-10, -42), (-4, -51)], 2.8)]
    k.inlay(h, SHELL, [(ribbon(q, w, k.by(5, 2, 1) * (len(q) - 1)), (STONE, DECK, DECK)[i]) for i, (q, w) in enumerate(ways)])
    for i, (f0, f1) in ((1, (0.97, 0.90)), (3, (0.95, 0.80))) if k.near else ():
        m = middle(levels[i])
        o = about(levels[i], 0.93, m) if i % 2 else levels[i]
        k.inlay(h + up * (i + 1), SHELL, [(about(o, f0, m), DECK), (about(o, f1, m), SHELL)])
    a, b = (-24.5, 8.0), (11.5, 6.0)
    l = math.dist(a, b)
    with loose(k), k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        m = k.by(26, 6, 0)
        for i in range(m):
            k.box(l * i / m, l * (i + 1) / m + 0.7, -1.9 + 0.02 * (i % 5), 1.9 - 0.02 * (i % 5), h - 1, h + (5 * up + 0.4) * (i + 1) / m, STONE, DECK)
        for g in (-1, 1) if k.near else ():
            for i in range(6):
                x = l * (i + 0.5) / 6
                z = h + 5 * up * (i + 0.5) / 6
                k.box(x - 0.6, x + 0.6, g * 2.5 - 0.6, g * 2.5 + 0.6, z - 3, z + 2.2, STONE)
                bulb(k, x, g * 2.5, z + 2.1, 0.7)
    # Bridges over the canal.
    for y, w in ((-32, 3.0), (24, 3.6), (43, 2.4))[: k.by(3, 2, 0)]:
        k.box(-45.4, -34, y - w / 2, y + w / 2, h - 0.5, h + 0.7, STONE, DECK)
        for g in (-1, 1) if k.near else ():
            k.beam([(-45, y + g * w / 2, h), (-42, y + g * w / 2, h + 1.7), (-39.7, y + g * w / 2, h + 2.2), (-37.4, y + g * w / 2, h + 1.7), (-34.4, y + g * w / 2, h)], 0.35, 0.5, TRIM, (0, 1, 0))
    # The nave without a roof: ribs whole, ribs broken off, one on the ground; a piece of its wall, its floor.
    with k.heap("body"):
        k.prism([crest(f, g) for f, g in ((-15, -6.4), (15, -6.4), (15, 6.4), (-15, 6.4))], top - 1, top + 0.5, STONE, DECK)
    ribs = ((-13.5, 0.55, 0.30), (-9, 1.0, 0.72), (-4.5, 1.0, 1.0), (0, 1.0, 1.0), (4.5, 1.0, 1.0), (9, 0.62, 1.0), (13.5, 0.30, 0.50))
    for i, (f, m0, m1) in enumerate(ribs):
        if not k.near and i % 2 == 0:
            continue
        tall = 17.4 - 0.22 * abs(f) ** 1.3
        half = [(6.6, 0), (7.4, 0.30), (6.9, 0.58), (4.6, 0.84), (-0.4, 1.0)]
        for g, m in ((-1, m0), (1, m1)):
            q = curve([(x, z * tall) for x, z in half], k.by(9, 4, 1))
            q = q[: max(3, round(m * (len(q) - 1)) + 1)]
            with k.part(late=True), k.heap("body"):
                k.beam([(*crest(f, g * x), top - 0.6 + z) for x, z in q], 1.0, [lerp(2.1, 1.0, j / (k.by(9, 4, 1))) for j in range(len(q))], TRIM, (math.cos(lean), math.sin(lean), 0))
    if k.near:
        with loose(k):
            for f, g, w, a in ((-11, -11.5, 9, 0.5), (10, 10.6, 7, 2.2), (14, -10.6, 6, 1.2)):
                x, y = crest(f, g)
                z = top - (up if abs(g) > 9.8 else 0)
                k.beam([(x + (u - w / 2) * math.cos(a), y + (u - w / 2) * math.sin(a), z + 1.0 + 1.6 * math.sin(PI * u / w)) for u in (0, w * 0.3, w * 0.65, w)], 1.0, [1.8, 1.6, 1.4, 1.1], TRIM)
            for i in range(9):
                x, y = crest(r.uniform(-14, 14), r.uniform(-5.4, 5.4))
                w = r.uniform(0.5, 1.2)
                with k.at(x, y, 0, r.uniform(0, 3)):
                    k.box(-w, w, -w * 0.7, w * 0.7, top + 0.2, top + 0.5 + r.uniform(0.4, 1.3), STONE)
        for f0, f1, z in ((-13, -8, 9), (-7.6, -4.9, 6.4), (5.4, 8.6, 4.4), (9.6, 13, 7.6)):
            # What stands of the wall of its steep side, holes for windows.
            a, b = crest(f0, -6.6), crest(f1, -6.6)
            with k.part():
                with k.wall(a, b):
                    l = math.dist(a, b)
                    with k.heap("body"):
                        k.plate([(0, top - 0.8), (l, top - 0.8), (l, top + z * 0.7), (l * 0.6, top + z), (l * 0.35, top + z * 0.82), (0, top + z * 0.9)], -0.9, 0, STONE, STONE)
                    with k.heap("cut"):
                        k.arch(l / 2, min(1.9, l * 0.5), top + 1.2, top + z * 0.66, -4, 4, STONE, STONE, n=5)
    # A clearing with a ring of standing stones, each a blade; a hut of slid slabs by the lock.
    ring_ = (-14, -20)
    with loose(k):
        for i in range(k.by(9, 0, 0)):
            a = TAU * i / 9
            x, y = ring_[0] + 5.4 * math.cos(a), ring_[1] + 5.4 * math.sin(a)
            if i != 4:
                with k.at(x, y, h, a):
                    t = 3.0 + 1.5 * math.sin(3 * i)
                    k.loft([(rect(-0.5, 0.5, -0.9, 0.9), -0.4), (rect(-0.35, 0.15, -0.7, 0.5), t)], STONE, STONE, STONE)
        if k.near:
            k.lathe([(0, h - 0.1), (2.2, h - 0.1), (2.2, h + 0.35), (0, h + 0.35)], 9, [STONE, STONE, DECK], ring_)
    with built(k):
        stratum(k, (-49, -45, -12, 3), h, h + 3.8, 1.8, wall=STONE)
        stratum(k, (-48.6, -44.6, -9, 1), h + 3.8, h + 6.4, 1.2, wall=STONE)
    # The row along the canal, then the wood: crown against crown, thinner on the flat.
    with loose(k):
        for i in range(k.by(15, 8, 0)):
            y = -46.5 + k.by(6.6, 13, 1) * i
            if abs(y - 24) > 2.6 and abs(y + 32) > 2.4 and abs(y - 4) > 3 and y < 48.6:
                lump(k, -28.4, y, h - 0.3, h + r.uniform(9.4, 12.2), r.uniform(1.4, 1.8), r, k.by(6, 4, 3))
        floor = [crest(f, g) for f, g in ((-17, -9), (17, -9), (17, 9), (-17, 9))]
        free = [ribbon(q, w + 2.4, 3 * (len(q) - 1)) for q, w in ways] + [rect(-60, -27, -60, 60), ring(*ring_, 8.4, 9), floor, ribbon([(-27, 8.1), (14, 5.9)], 6.4)]
        got = []
        for i in range(9000):
            if len(got) >= k.by(240, 95, 0):
                break
            u, v = r.uniform(-26, 48.4), r.uniform(-48.4, 48.4)
            on_ = sum(holds(o, u, v) for o in levels)
            t = r.uniform(2.3, 4.4) if k.near else r.uniform(4, 5.6)
            if (on_ == 0 and math.sin(0.17 * u) + math.sin(0.13 * v + 1) < r.uniform(-1.2, 0.6)) or any(holds(o, u, v) for o in free) or any(math.hypot(u - a, v - b) < (t + e) * 0.56 for a, b, e in got):
                continue
            got.append((u, v, t))
            z = h + up * on_ - (1.2 if on_ else 0.2)
            if k.near and (on_ in (0, 5) or r.random() < 0.2):
                tree(k, u, v, z, t * 0.85, r, None)
            else:
                lump(k, u, v, z, z + t * r.uniform(1.7, 2.3) * k.by(1, 1.15, 1), t, r, k.by(6, 5, 4))
        if k.near:
            for a, b in zip(c, c[1:] + c[:1]):
                creeper(k, a, b, h, r, 8)
