"""Homes in steps for béton (ECM): six megablock roofs built of one thing, the poured room. A block is a field of columns on a grid
(straight, turned or round), each column so many storeys of four metres; every roof is the terrace of the flat above, rooms are thrown
out of the walls over the terraces, trays hang at the back, loggias glow; what overhangs is coffered and stands on blades.
Shafts are ribbed and round, split by a line of light; on the roofs, cannons of light."""
import math
import random
from kit import BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, UNDER, lerp, rect, ring
from contextlib import contextmanager
from mathutils import Matrix, Vector
from recettes_beton import laid, section, shaft

F = 4.0  # a storey: that of the rooms drawn in BANDS (z must be a multiple of it)
WAY = ((0, -1), (1, 0), (0, 1), (-1, 0))


# ---- Words ----

@contextmanager
def kept(k):
    """What is laid here goes before the rest when room is short."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    for x in h[m:]:
        x.hi = [a + 900.0 for a in x.hi]


def raw(k, v, f):
    """Faces as they are given, open or not: (corners, matter)."""
    f = [(tuple(c), m, 0, None) for c, m in f]
    k.put(v, f)
    k.heaps[k.into][-1].f = f


def less(k, *which):
    f = k.heaps[k.into][-1].f
    for i in sorted((w % len(f) for w in which), reverse=True):
        f.pop(i)


def stand(k, x0, x1, y0, y1, z0, z1, mat, top=None):
    """A box without a bottom."""
    k.box(x0, x1, y0, y1, z0 - .06, z1, mat, top)
    less(k, 0)


def pane(k, x0, x1, y0, y1, out, mat=LAMP):
    """In the frame of a wall: one face of it, alight."""
    raw(k, [(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], [((0, 1, 2, 3), mat)])


def strip(k, a, b, h, w=.3, mat=LAMP):
    """A line of light on a floor, from a to b."""
    d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
    n = Vector((-d.y, d.x, 0)) * w / 2
    p = [Vector((*a, h)) - n, Vector((*b, h)) - n, Vector((*b, h)) + n, Vector((*a, h)) + n]
    raw(k, [tuple(q) for q in p], [((0, 1, 2, 3), mat)])


def seat(k, z, s, top=51.2, count=4):
    """The megablock under the homes: walls that come up battered, ribbed, blades against them, a tray lit from below, files of rooms."""
    low = -.35 * 90
    a, b = rect(-53, 53, -53, 53), rect(-top, top, -top, top)
    m = 51.2 + 1.8 * 8 / z
    with k.heap("body"):
        k.loft([(a, low), (a, 0), (rect(-m, m, -m, m), z - 8), (b, z)], [UNDER, BANDS, PIERS], DECK, TRIM)
    if k.far:
        return
    r = random.Random(s * 3 + 1)
    with laid(k):
        for n in range(4):
            with k.at(turn=n * PI / 2):
                m = k.by(count, 2, 0)
                for i in range(m):
                    x = lerp(-40, 40, i / (m - 1)) + (3 if (i + n) % 2 else -2)
                    w = 1.0 if (i + n) % 2 else 1.7
                    with section(k):
                        k.plate([(-54.8, low + .3), (-54.8, 3), (-53.4, z - 7), (-top - 1.4, z - .8), (-top + 1, z - .8), (-50, low + .3)], x - w, x + w, STONE, STONE)
                        less(k, 4, 5)
                if k.near:
                    # The tray under the first roofs, its lamps; rooms behind it.
                    k.box(-top, top, -top - 1.5, -top + .3, z - 1.1, z - .1, STONE, DECK)
                    less(k, 4)
                    u = r.uniform(-46, 4)
                    k.box(u, u + 36, -54.0, -51, z - 13.2, z - 12.1, STONE, DECK)
                    less(k, 4)
                    k.box(u + 1, u + 35, -53.5, -53.1, z - 13.5, z - 13.15, LAMP)
                    for i in range(3):
                        v = u + 3 + 11 * i
                        k.box(v, v + 7, -53.6, -51, z - 12.1, z - 8, BANDS, STONE)
                        less(k, 0, 4)
                    k.box(-top, top, -top - 1.45, -top - 1.05, z - .15, z + .95, STONE)
                    less(k, 0, 3, 5)


class Field:
    """Columns on the lines xs, ys, each with the storeys it has: has(i, j) gives a number (that many from the ground), or pairs
    (from, to). to: where a point of the plan goes (a round plan)."""

    def __init__(self, xs, ys, z, has, to=None):
        self.xs, self.ys, self.z, self.to = xs, ys, z, to
        self.n, self.m = len(xs) - 1, len(ys) - 1
        self.s = {}
        for i in range(self.n):
            for j in range(self.m):
                h = has(i, j)
                h = [(0, h)] if isinstance(h, int) else h
                q = frozenset(l for a, b in h for l in range(a, b))
                if q:
                    self.s[i, j] = q
        self.round = False

    def at(self, i, j):
        return self.s.get((i % self.n, j % self.m) if self.round else (i, j), frozenset())

    def corners(self, i, j):
        c = rect(self.xs[i], self.xs[i + 1], self.ys[j], self.ys[j + 1])
        return [self.to(*p) for p in c] if self.to else c

    def top(self, i, j):
        return max(self.at(i, j), default=-1) + 1

    def walls(self):
        """Each bay of wall, storeys together: i, j, side, from, to."""
        for (i, j), q in self.s.items():
            for n, (a, b) in enumerate(WAY):
                bare = sorted(q - self.next(i, j, n))
                while bare:
                    lo = hi = bare.pop(0)
                    while bare and bare[0] == hi + 1:
                        hi = bare.pop(0)
                    yield i, j, n, lo, hi + 1

    def next(self, i, j, n):
        i, j = i + WAY[n][0], j + WAY[n][1]
        if self.wrap and 0 <= i < self.n:
            j %= self.m
        return self.s.get((i, j), frozenset())
    wrap = False

    def side(self, i, j, n):
        c = self.corners(i, j)
        return c[n], c[(n + 1) % 4]


def mass(k, A, wall=BANDS, top=DECK, high=ROOF, under=PLATES):
    """All its walls, terraces, roofs and undersides, in one sheet. wall: a matter, or a function of (i, j, side, from)."""
    at, v, f = {}, [], []

    def p(q, h):
        c = (round(q[0], 2), round(q[1], 2), h)
        if c not in at:
            at[c] = len(v)
            v.append((q[0], q[1], A.z + F * h - (.06 if h == 0 else 0)))
        return at[c]
    runs = {}
    for i, j, n, lo, hi in A.walls():
        m = wall(i, j, n, lo) if callable(wall) else wall
        runs.setdefault((n, (j if n % 2 == 0 else i), lo, hi, m), []).append(i if n % 2 == 0 else j)
    for (n, line, lo, hi, m), l in runs.items():
        l.sort()
        while l:
            a = b = l.pop(0)
            while l and l[0] == b + 1 and not A.to and not k.near:
                b = l.pop(0)
            q = [A.side(e, line, n) if n % 2 == 0 else A.side(line, e, n) for e in (a, b)]
            u, w = (q[0][0], q[1][1]) if n in (0, 1) else (q[1][0], q[0][1])
            f.append(((p(u, lo), p(w, lo), p(w, hi), p(u, hi)), m))
    flats = {}
    for (i, j), q in A.s.items():
        for l in q:
            if l + 1 not in q:
                flats.setdefault((i, l + 1, 1, high if l + 1 == max(q) + 1 and roof(A, i, j, l + 1) else top), []).append(j)
            if l and l - 1 not in q:
                flats.setdefault((i, l, 0, under), []).append(j)
    for (i, h, up, m), l in flats.items():
        l.sort()
        while l:
            a = b = l.pop(0)
            while l and l[0] == b + 1 and not A.to and not k.near:
                b = l.pop(0)
            c, d = A.corners(i, a), A.corners(i, b)
            o = [c[0], c[1], d[2], d[3]]
            f.append((tuple(p(e, h) for e in (o if up else o[::-1])), m))
    with kept(k):
        raw(k, v, f)


def roof(A, i, j, h):
    """Whether this level is the last, or a terrace with rooms over it."""
    return all(h not in A.next(i, j, n) for n in range(4))


def room(k, l, x0, x1, y0, y1, out, on=0, lip=.45, deep=1.1, root=-.1, sits=False, back=BANDS):
    """On a wall: a room thrown out, a tube of concrete open at its end; its window set back in it, alight on the left, the right or both."""
    if not k.near:
        k.box(x0, x1, y0, y1, root, out, STONE, DECK)
        f = k.heaps[k.into][-1].f
        f[1] = (f[1][0], back, 0, None)
        less(k, 0, *((2,) if sits else ()))
    else:
        a, b = rect(x0, x1, y0, y1), rect(x0 + lip, x1 - lip, y0 + lip * .9, y1 - lip * .8)
        k.loft([(a, root), (a, out), (b, out + .001), (b, out - deep)], STONE, STONE)
        f = k.heaps[k.into][-1].f
        f[-1] = (f[-1][0], back, 0, None)
        less(k, -2, *((0,) if sits else ()))
    if on:
        m = (x0 + x1) / 2
        u, w = (x0 + lip + .3, x1 - lip - .3) if on == 3 else (x0 + lip + .3, m - .3) if on == 1 else (m + .3, x1 - lip - .3)
        pane(k, u, w, y0 + 1.15, min(y1 - .75, y0 + 3.2), out - (deep - .12 if k.near else -.12))


def tray(k, x0, x1, y, out, on):
    """A balcony: a tray of concrete, a glazed bay alight behind it."""
    k.box(x0, x1, y - .25, y + 1.0, -.1, out, STONE)
    less(k, 0)
    if on:
        pane(k, x0 + .5, lerp(x0, x1, .55), y + 1.0, y + 3.2, .1)


def rails(k, A, r, glow=.3, share=1.0):
    """The parapets: a thick band of concrete along each edge, splayed outward; under some, on the side of the terrace, a line of light."""
    runs = {}
    for (i, j), q in A.s.items():
        for l in q:
            if l + 1 in q:
                continue
            for n in range(4):
                d = A.next(i, j, n)
                if l not in d and l + 1 not in d:
                    runs.setdefault((n, (j if n % 2 == 0 else i), l + 1), []).append(i if n % 2 == 0 else j)
    for (n, line, h), l in runs.items():
        l.sort()
        while l:
            a = b = l.pop(0)
            while l and l[0] == b + 1 and not A.to and b - a < 3:
                b = l.pop(0)
            q = [A.side(e, line, n) if n % 2 == 0 else A.side(line, e, n) for e in (a, b)]
            u, w = (q[0][0], q[1][1]) if n in (0, 1) else (q[1][0], q[0][1])
            if r.random() > share:
                continue
            y, e = A.z + F * h, math.dist(u, w)
            with k.wall(u, w):
                if not k.near:
                    raw(k, [(0, y - .9, .12), (e, y - .9, .12), (e, y + 1.0, .5), (0, y + 1.0, .5)], [((0, 1, 2, 3), STONE)])
                    continue
                x0, x1 = -.02, e + .02
                raw(k, [(x, a_, b_) for a_, b_ in ((y - .75, .1), (y + 1.05, .5), (y + 1.05, -.05), (y, .05)) for x in (x0, x1)],
                    [((0, 1, 3, 2), STONE), ((2, 3, 5, 4), STONE), ((4, 5, 7, 6), STONE)])
                if r.random() < glow and e > 3:
                    c = r.uniform(.1, .3) * e
                    raw(k, [(c, y + .3, -.09), (c, y + .62, -.09), (e - c, y + .62, -.09), (e - c, y + .3, -.09)], [((0, 1, 2, 3), LAMP)])


def bays(k, A, rule, r, most=999, wide=9.0):
    """What each storey of each wall does: rule(i, j, side, storey, from, to) gives None, or (what, how far out, light), what:
    'room', 'two' (two storeys high), 'tray', 'lit' (a loggia alight)."""
    todo = []
    for i, j, n, lo, hi in A.walls():
        a, b = A.side(i, j, n)
        l = math.dist(a, b)
        skip = -1
        for s in range(lo, hi):
            if s <= skip:
                continue
            c = rule(i, j, n, s, lo, hi)
            if c is None:
                continue
            what, out, on = c
            if what == "two":
                if s + 2 > hi:
                    what = "room"
                else:
                    skip = s + 1
            todo.append((a, b, l, s, what, out, on, s == lo))
    if len(todo) > most:
        big = [q for q in todo if q[4] in ("room", "two")]
        rest = [q for q in todo if q[4] not in ("room", "two")]
        r.shuffle(big), r.shuffle(rest)
        todo = (big[:int(most * .72)] + rest)[:most]
    for a, b, l, s, what, out, on, sits in todo:
        y = A.z + F * s
        with k.wall(a, b):
            m = max(1, round(l / wide))
            for e in range(m):
                x0, x1 = l * e / m + .35, l * (e + 1) / m - .35
                if what in ("room", "two"):
                    room(k, l, x0, x1, y + (.1 if sits else .18), y + F * (2 if what == "two" else 1) - .18, out, on, sits=sits)
                elif what == "tray":
                    tray(k, x0, x1, y, out, on)
                elif k.near:
                    h = (x1 - x0) / 2
                    for q in range(2 if on == 3 else 1):
                        pane(k, x0 + .5 + q * h, x0 + min(h - .3, 3.0) + q * h, y + 1.0, y + 3.1, .1)
                else:
                    pane(k, x0 + .4, x1 - .4 if on == 3 else (x0 + x1) / 2 - .2, y + 1.0, y + 3.0, .2)


def light(r, share=.45):
    return r.choice((1, 2, 1, 2, 3)) if r.random() < share else 0


def cannon(k, x, y, z, R=1.7, h=4.6, turn=0.0):
    """A cannon of light: a round tube cut aslant, its mouth alight."""
    n = k.by(10, 5, 4)
    with k.at(x, y, z, turn):
        v, f = [], []
        for q, up in ((R, 0), (R, 1), (R * .78, 1), (R * .78, .55)) if k.near else ((R, 0), (R, 1)):
            for i in range(n):
                c, s = math.cos(TAU * i / n), math.sin(TAU * i / n)
                v.append((q * c, q * s, h * up * (.75 + .35 * c) - .06 * (not up)))
        m = len(v) // n
        for e in range(m - 1):
            f += [((e * n + i, e * n + (i + 1) % n, (e + 1) * n + (i + 1) % n, (e + 1) * n + i), STONE) for i in range(n)]
        raw(k, v, f + [(range((m - 1) * n, m * n), LAMP)])


def hut(k, x, y, z, turn=0.0, w=2.6, d=2.0, h=3.2):
    """The head of a stair: a slab on two cheeks, its door alight."""
    with k.at(x, y, z, turn):
        stand(k, -w, w, -d, d, 0, h - .5, PIERS, STONE)
        if k.near:
            k.box(-w - .3, w + .3, -d - .9, d + .3, h - .5, h, STONE, ROOF)
            with k.wall((-w, -d), (w, -d)):
                pane(k, w - .9, w + .9, .1, 2.3, .08)


def drum(k, x, y, z, R=1.6, h=3.4):
    """A water tank on its foot."""
    k.lathe([(R * .6, z - .06), (R * .6, z + .7), (R, z + 1.1), (R, z + h)], k.by(10, 5, 4), [STONE, STONE, PIERS], (x, y), top=STONE, flags=(0, 0, 1))
    less(k, -2)


def fans(k, x, y, z, turn=0.0):
    with k.at(x, y, z, turn):
        stand(k, -2.2, 2.2, -1.3, 1.3, 0, 1.7, MACHINE, ROOF)
        if k.near:
            stand(k, -1.8, -.4, -.9, .9, 1.7, 2.5, STONE, MACHINE)


def crowns(k, A, r, share=.5, least=3, only=None):
    """What stands on the last roofs, in their middle, one thing to a roof: a cannon of light, a stair head, a tank, plant."""
    if k.far:
        return
    kinds, e, r = [0, 1, 2, 0, 3], 0, random.Random(int(share * 100) + least + len(A.s))
    for (i, j), q in sorted(A.s.items()):
        h = max(q) + 1
        if h < least or not roof(A, i, j, h) or only and not only(i, j) or r.random() > share:
            continue
        c = A.corners(i, j)
        x, y, z = sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4, A.z + F * h
        what, e, t = kinds[e % 5], e + 1, r.randrange(4)
        z_ = min(z, 84)
        with kept(k):
            if what == 0:
                for m in range(k.by(2, 1, 0)):
                    cannon(k, x + (m * 3.6 - 1.8) * k.by(1, 0, 0), y, z_, 1.5, 4.0, PI * .75)
            elif what == 1:
                hut(k, x, y, z, PI / 2 * t)
            elif what == 2:
                drum(k, x, y, z_)
            else:
                fans(k, x, y, z)


def flight(k, a, b, w, z0, z1, n=None):
    """A stair from a (low) to b (high) between two cheeks, a line of light in it."""
    l, h = math.dist(a, b), z1 - z0
    with k.at(*a, z0, math.atan2(b[1] - a[1], b[0] - a[0]) - PI / 2):
        m = n or max(3, int(h / 1.0))
        if k.near:
            v = []
            for i in range(m):
                v += [(x, l * (i + e) / m, h * (i + 1) / m) for e in (0, 1) for x in (-w / 2, w / 2)]
            f = [((4 * i, 4 * i + 1, 4 * i + 3, 4 * i + 2), DECK) for i in range(m)]
            f += [((4 * i - 2, 4 * i - 1, 4 * i + 1, 4 * i), STONE) for i in range(1, m)]
            raw(k, v, f)
        with section(k):
            for g in (-1, 1) if k.near else (0,):
                x = sorted((g * w / 2, g * (w / 2 + .5))) if g else (-w / 2, w / 2)
                k.plate([(-.6, -.1), (l + .3, h - 2.2), (l + .3, h + 1.0), (-.6, 1.2)] if k.near else [(0, -.1), (l, h - 2), (l, h + .2), (0, .4)], *x, STONE, STONE)
        if not k.near:
            return
        raw(k, [(-w / 2 + .03, 0, .5), (-w / 2 + .03, l, h + .3), (-w / 2 + .03, l, h + .6), (-w / 2 + .03, 0, .8)], [((0, 3, 2, 1), LAMP)])
        less(k)


def walk(k, a, b, z, w=2.6, h=1.1, posts=None):
    """A footbridge: a deep tray of concrete, light along the foot of its parapets and under it."""
    l = math.dist(a, b)
    with k.at(*a, z, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(0, l, -w / 2, w / 2, -1.0, 0, STONE, DECK)
        for g in (-1, 1):
            if k.near:
                k.box(0, l, *sorted((g * w / 2, g * (w / 2 + .35))), -1.3, h, STONE)
                less(k, 3, 5)
            with k.wall((0, g * (w / 2 + .35 * k.near)), (l, g * (w / 2 + .35 * k.near))) if g < 0 else k.wall((l, w / 2 + .35 * k.near), (0, w / 2 + .35 * k.near)):
                pane(k, .5, l - .5, -.75, -.35 if k.near else .1, .06)


def span(k, a, b, z, n, w, r, on=.5):
    """A bridge of homes from slope to slope: n storeys of rooms on a coffered beam, w wide, rooms thrown out of its sides."""
    l = math.dist(a, b)
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        with kept(k):
            k.box(0, l, -w / 2, w / 2, z, z + F * n, BANDS, ROOF)
            if k.far:
                return
            k.box(-.2, l + .2, -w / 2 - .5, w / 2 + .5, z - 1.4, z, STONE, STONE)
        for g in (0, 1):
            with k.wall((0, -w / 2), (l, -w / 2)) if not g else k.wall((l, w / 2), (0, w / 2)):
                m = max(1, round(l / 8))
                for s in range(n):
                    for i in range(m):
                        x0, x1 = l * i / m + .35, l * (i + 1) / m - .35
                        if (i + s + g) % 2 == 0:
                            room(k, l, x0, x1, z + F * s + .18, z + F * s + F - .18, 1.7, light(r, on))
                        elif r.random() < on * .7:
                            pane(k, x0 + .4, x0 + 3.2, z + F * s + .9, z + F * s + 3.3, .12)
                if k.near:
                    k.box(-.1, l + .1, z + F * n - .5, z + F * n + 1.0, -.3, .4, STONE)
                    less(k, 0)
                pane(k, .6, l - .6, z - .9, z - .55, .56)


def clipped(o, e):
    """What of a convex outline lies in the square of half-side e."""
    for n in range(4):
        d = lambda q: e - (q[0], q[1], -q[0], -q[1])[n]
        out = []
        for a, b in zip(o, o[1:] + o[:1]):
            u, w = d(a), d(b)
            if u >= 0:
                out.append(a)
            if (u < 0) != (w < 0):
                out.append((lerp(a[0], b[0], u / (u - w)), lerp(a[1], b[1], u / (u - w))))
        o = out
    return o


def lines(a, b, step):
    n = round((b - a) / step)
    return [a + step * i for i in range(n + 1)]


def tower(k, x, y, w, d, z0, z1, turn=0.0):
    """Stairs, lifts and pipes: ribbed, round, split by a line of light from its foot to its head."""
    if not k.near:
        with k.at(x, y, 0, turn), kept(k):
            stand(k, -w / 2, w / 2, -d / 2, d / 2, z0, z1 - w * .5 * (not k.far), PIERS, ROOF)
            if not k.far:
                stand(k, -w * .35, w * .35, -d * .35, d * .35, z1 - w * .5, z1, STONE, ROOF)
    else:
        shaft(k, x, y, w, d, z0, z1 - w * .95, turn)
    if not k.far:
        with k.at(x, y, 0, turn), kept(k):
            for g in (-1, 1):
                a, b = (-w * .06, w * .06) if k.near else (-.5, .5)
                q = g * (d * .5 + .05 if not k.near else d * .365)
                raw(k, [(a, q, z0 + 2), (b, q, z0 + 2), (b, q, z1 - w * 1.5), (a, q, z1 - w * 1.5)], [((0, 1, 2, 3) if g < 0 else (3, 2, 1, 0), LAMP)])


# ---- The six blocks ----

def gradin1(k, p, s):
    """The valley: two banks of homes over a lit street, high at one end and low at the other, each the reverse of its fellow. Rooms are
    thrown out over the terraces like drawers left open; behind, each storey goes out over the one below, on blades."""
    z = 24
    seat(k, z, s)
    x0, step = 6.0, 3.5
    N = (12, 12, 11, 12, 10, 10, 9, 10, 8, 8, 7, 6)
    shift = (0, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0)
    if k.far:
        with laid(k):
            for turn in (0, PI):
                with k.at(0, 0, 0, turn), kept(k):
                    for y0, y1, n in ((-48, -16, 12), (-16, 16, 10), (16, 48, 8)):
                        q = [(x0, z), (40, z), (50.4, z + 20), (50.4, z + F * n)]
                        for i in range(3, 0, -1):
                            a = x0 + step * n * (i - .4) / 3
                            q += [(a, z + F * n * i / 3), (a, z + F * n * (i - 1) / 3)][:2 if i > 1 else 1]
                        with k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                            k.plate(q, -y1, -y0, BANDS, BANDS, None, DECK)
                        for i in range(1, 3):
                            a = x0 + step * n * (i + .6) / 3 - .1
                            with k.wall((a, y1), (a, y0)):
                                pane(k, 5, 25, z + F * n * i / 3 + 1, z + F * n * i / 3 + 2.6, .1)
                    tower(k, 34, -49, 6.5, 5, z, 82)
            strip(k, (0, -50), (0, 50), z + .5, 3)
        return
    with laid(k):
        for g, turn in enumerate((0, PI)):
            r = random.Random(s * 7 + 13 + g)

            def has(i, j):
                n = N[j]
                hi = min(i + 1 + shift[j], n)
                lo = 0 if i < 10 else (i - 9) * 2
                return [(lo, hi)] if hi > lo else []
            A = Field([x0 + step * i for i in range(13)] + [50.0], lines(-48, 48, 8), z, has)

            def rule(i, j, n, t, lo, hi):
                if n == 3:
                    # On the slope: one room in three comes out over its terrace, along a slant; every sixth is a loggia.
                    e = (j + t) % 3 if j < 8 else (j - t) % 3
                    if t == 0:
                        return ("lit", 0, 3)
                    if e == 0:
                        return ("room", step + .9, light(r, .55))
                    return ("lit", 0, r.choice((1, 3))) if r.random() < .3 else None
                if n == 1:
                    if i < 9:
                        return None
                    e = (j * 2 + t) % 4
                    return ("room", 1.5 if i < 12 else 1.2, light(r)) if e == 0 else ("tray", 1.1, r.random() < .5) if e == 2 else None
                return ("room", 1.8, light(r)) if (i + 2 * t) % 5 == 0 and hi - lo > 1 and i < 12 else None
            with k.at(0, 0, 0, turn):
                mass(k, A)
                if k.near:
                    rails(k, A, r, .4)
                bays(k, A, rule, r, k.by(999, 62, 0))
                crowns(k, A, r, .7, 5)
                # Blades under what overhangs, every other bay; the lit walk between them.
                for i in range(k.by(7, 4, 0)):
                    y = -48 + 96 * i / k.by(6, 3, 1)
                    with k.frame(Matrix.Translation((0, y, 0)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                        k.plate([(40, z), (45, z), (50.6, z + 16), (50.6, z + 26), (49, z + 26), (40, z + 6)], -.7, .7, STONE, STONE)
                with k.wall((41.02, -47), (41.02, 47)):
                    for i in range(k.by(6, 3, 0)):
                        pane(k, 3 + i * 94 / k.by(6, 3, 1), 11 + i * 94 / k.by(6, 3, 1), z + .4, z + 3.2, .1)
                tower(k, 34, -49, 6.5, 5.0, z - 8, 82)
        # The street and what crosses it: two footbridges, one bridge of homes.
        r = random.Random(s + 5)
        with kept(k):
            strip(k, (-2.6, -50), (-2.6, 50), z + .12, k.by(.4, .9, 1))
            strip(k, (2.6, -50), (2.6, 50), z + .12, k.by(.4, .9, 1))
        i = 5
        e = x0 + step * (i - 1) + 1
        span(k, (-e, 0), (e, 0), z + F * i, 2, 8, r)
        for y, i in ((-32, 4), (32, 4)):
            e = x0 + step * (i - 1) + .4
            walk(k, (-e, y), (e, y), z + F * i + .1)


def gradin2(k, p, s):
    """The crater: a round theatre of homes, its rim high behind and low before; its terraces go down in broken rings to one lit court, its
    outside goes outward storey by storey on a ring of blades."""
    z, r0, step, m = 20, 10.5, 3.65, 24
    seat(k, z, s + 1)
    rim = [max(4, round(7.4 + 3.7 * math.sin(TAU * (j + .5) / m))) for j in range(m)]
    gate = (17, 18)
    if k.far:
        with laid(k), kept(k):
            for j in range(8):
                n = max(4, round(7.4 + 3.7 * math.sin(TAU * (j + .5) / 8)))
                if j == 6:
                    n = 3
                a0, a1 = TAU * j / 8, TAU * (j + 1) / 8
                c = lambda q, a: (q * math.cos(a), q * math.sin(a))
                e = r0 + step * (n - 2)
                v = [(*c(r0, a0), z), (*c(r0, a1), z), (*c(e, a1), z + F * n), (*c(e, a0), z + F * n), (*c(49, a0), z + F * n), (*c(49, a1), z + F * n), (*c(47, a0), z), (*c(47, a1), z)]
                raw(k, v, [((1, 0, 3, 2), BANDS), ((3, 4, 5, 2), ROOF), ((4, 6, 7, 5), BANDS)])
                for t in (.3, .62):
                    q, h = lerp(r0, e, t) - .5, z + F * n * t + .8
                    raw(k, [(*c(q, a0 + .1), h), (*c(q, a1 - .1), h), (*c(q, a1 - .1), h + 1.6), (*c(q, a0 + .1), h + 1.6)], [((1, 0, 3, 2), LAMP)])
            raw(k, [(*q, z + .6) for q in ring(0, 0, 8, 8)], [(range(8), LAMP)])
            for x, y, h in ((44.5, 44.5, 74), (-44.5, 44.5, 71), (-44.5, -44.5, 56), (44.5, -44.5, 52)):
                stand(k, x - 4, x + 4, y - 4, y + 4, z, h, PIERS, ROOF)
        return
    with laid(k):
        r = random.Random(s * 5 + 3)
        shift = [(j // 2 * 7 + j % 2) % 3 % 2 for j in range(m)]

        def has(i, j):
            n = rim[j]
            if j in gate:
                return []
            hi = min(i + 1 + shift[j], n)
            lo = 0 if i < 9 else 3 if i == 9 else 5
            return [(lo, hi)] if hi > lo else []
        A = Field([r0 + step * i for i in range(11)] + [48.6], [TAU * j / m for j in range(m + 1)], z, has, lambda q, a: (q * math.cos(a), q * math.sin(a)))
        A.wrap = True

        def rule(i, j, n, t, lo, hi):
            if n == 3:
                if t == 0:
                    return ("lit", 0, 3)
                if (j + t * 2) % 4 == 0 and i > 1:
                    return ("room", step + .8, light(r, .6))
                return ("lit", 0, r.choice((1, 3))) if r.random() < .34 else None
            if n == 1:
                e = (j + t) % 3
                return ("room", 1.6, light(r)) if e == 0 else ("tray", 1.2, r.random() < .6) if e == 1 and t % 2 else None
            return ("room", 1.6, light(r)) if (i + t) % 3 == 0 and hi - lo > 1 else None
        mass(k, A)
        if k.near:
            rails(k, A, r, .45)
        bays(k, A, rule, r, k.by(999, 84, 0), 7.0)
        crowns(k, A, r, .55, 4, lambda i, j: i == 9)
        # Blades all round, from the deck to under the rim.
        for j in range(0, m, k.by(1, 2, 1)):
            if j in (gate[0] + 1,):
                continue
            h = z + F * min(rim[j - 1], rim[j]) + 1.2
            with k.at(turn=TAU * j / m), k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                k.plate([(43, z), (46.4, z), (50.8, z + 13), (50.8, min(h, z + 30)), (48.4, h), (43, h)], -.45, .45, STONE, STONE)
                less(k, 0, 4)
        # The gate: a paved way between lights, a bridge of homes over it.
        with kept(k):
            for g in (-1, 1):
                strip(k, (g * 3.2, -50), (g * 3.2, -r0), z + .12, k.by(.4, .9, 1))
        span(k, (-9.5, -44), (9.5, -44), z + 8, 2, 8, r)
        # The court: rings of light, steps down to a round stage, a cannon in the midst.
        with kept(k):
            for q, w in ((9.4, .45), (5.6, .35)):
                a, b = ring(0, 0, q, 24), ring(0, 0, q - w * k.by(1, 2, 1), 24)
                raw(k, [(*c, z + .14) for c in a + b], [((i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i), LAMP) for i in range(24)])
            k.lathe([(4.6, z - .06), (4.6, z + .5), (3.4, z + .5), (3.4, z + 1.0)], k.by(24, 12, 6), STONE, top=DECK, flags=(1, 0, 1))
            less(k, -2)
            cannon(k, 0, 0, z + 1, 1.5, 8, PI / 2)
        # In the corners the ribbed shafts, a walk from each to the rim, low heaps of rooms at their feet.
        for g, (x, y, h) in enumerate(((44.5, 44.5, 74), (-44.5, 44.5, 71), (-44.5, -44.5, 56), (44.5, -44.5, 52))):
            a = math.atan2(y, x)
            tower(k, x, y, 7.0, 9.0, z - 6, h, a + PI / 2)
            c = lambda q: (q * math.cos(a), q * math.sin(a))
            walk(k, c(48.5), c(59), z + F * (rim[int((a % TAU) / TAU * m) % m] - 1) + .1, 2.4)
        e = [-50.4, -42.4, -34.4, -26.4, 26.4, 34.4, 42.4, 50.4]
        low = {(0, 5): 3, (0, 4): 2, (1, 6): 4, (2, 6): 2, (6, 5): 4, (6, 4): 2, (5, 6): 3, (4, 6): 2, (0, 1): 2, (0, 2): 1, (1, 0): 3, (2, 0): 1, (6, 1): 2, (6, 2): 1, (5, 0): 3, (4, 0): 1}
        A = Field(e, e, z, lambda i, j: low.get((i, j), 0))
        mass(k, A)
        if k.near:
            rails(k, A, r, .4)
        bays(k, A, lambda i, j, n, t, lo, hi: ("room", .5, light(r, .6)) if (i + j + t) % 2 else ("lit", 0, 1), r, k.by(999, 10, 0))


def gradin3(k, p, s):
    """The three crests: a hill of rooms in the shape of a star with three arms; along each crest a lit stair climbs from roof to roof to the
    twin shafts in the midst; lower homes lean on the flanks, and where two flanks meet runs a lane."""
    z = 24
    seat(k, z, s + 2)
    H = ((15, 13, 12, 10, 9, 7, 5), (14, 12, 10, 9, 7, 5, 4), (13, 11, 9, 7, 6, 4, 3))
    if k.far:
        with laid(k), kept(k):
            for a in range(3):
                with k.at(turn=PI / 2 + a * TAU / 3):
                    for x0, x1, h in ((0, 20, H[a][0]), (20, 36, H[a][2]), (36, 51, H[a][4])):
                        stand(k, x0, x1, -12, 12, z, z + F * h, BANDS, ROOF)
                    stand(k, 8, 40, -21, 21, z, z + F * H[a][3] * .55, BANDS, DECK)
                    for x, h in ((20.2, H[a][1]), (36.2, H[a][3])):
                        with k.wall((x, -10), (x, 10)):
                            pane(k, 2, 12, z + F * h - 3, z + F * h - 1.2, .2)
            stand(k, -7, 7, -5, 5, z, 87, PIERS, ROOF)
        return
    ys = [8 * j - 36 for j in range(10)]
    with laid(k):
        for a in range(3):
            r, turn = random.Random(s * 9 + 4 + a), PI / 2 + a * TAU / 3

            def has(i, j):
                c = rect(5 + 8 * i, 13 + 8 * i, ys[j], ys[j + 1])
                w = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x, y in c]
                e, x, y = abs(j - 4), 9 + 8 * i, 8 * (j - 4)
                if max(max(map(abs, q)) for q in w) > 50.7 or abs(math.atan2(y, x)) > PI / 3 - .02:
                    return 0
                h = H[a][i]
                if e < 2:
                    return h - (e == 1 and (i + (j > 4)) % 2)
                return max(1, (h * (5 if (i + j) % 2 else 4) // 10) if e == 2 else 3 - (i + j) % 2 if e == 3 else 1)
            A = Field([5 + 8 * i for i in range(8)], ys, z, has)

            def rule(i, j, n, t, lo, hi):
                e = (i if n % 2 == 0 else j) + t
                if t == 0:
                    return ("lit", 0, 3) if e % 2 else None
                if e % 2 == 0:
                    return ("room", 3.4 if t == lo and n % 2 == 0 else 2.0, light(r, .5))
                v = r.random()
                return ("lit", 0, r.choice((1, 3))) if v < .24 else ("tray", 1.3, True) if v < .42 else None
            # (A hand higher from arm to arm: where they meet, no two roofs share a plane.)
            with k.at(0, 0, .12 * a, turn):
                mass(k, A)
                if k.near:
                    rails(k, A, r, .4)
                bays(k, A, rule, r, k.by(999, 38, 0))
                crowns(k, A, r, .6, 4, lambda i, j: abs(j - 4) == 1)
                # The stair along the crest.
                for i in range(6):
                    lo, hi = A.top(i + 1, 4), A.top(i, 4)
                    if lo and hi > lo:
                        with kept(k):
                            x = 13 + 8 * i
                            flight(k, (x + 5.6, 0), (x + .2, 0), 2.6, z + F * lo + .05, z + F * hi + .1)
        # In the four corners of the deck, an angle of low homes.
        e = [-50.6, -42.6, -34.6, -26.6, 26.6, 34.6, 42.6, 50.6]
        low = {(0, 6): 3, (0, 5): 2, (0, 4): 1, (1, 6): 2, (2, 6): 1, (6, 6): 3, (6, 5): 2, (6, 4): 1, (5, 6): 2, (4, 6): 1, (0, 0): 2, (1, 0): 3, (2, 0): 1, (6, 0): 2, (5, 0): 3, (4, 0): 1}
        A = Field(e, e, z, lambda i, j: low.get((i, j), 0))
        mass(k, A)
        if k.near:
            rails(k, A, r, .4)
        bays(k, A, lambda i, j, n, t, lo, hi: ("room", 1.6 if n in (1 if i < 3 else 3, 2 if j < 3 else 0) else .5, light(r)) if (i + j + t) % 2 else ("lit", 0, 1), r, k.by(999, 10, 0))
        with kept(k):
            stand(k, -7.5, 7.5, -7.5, 7.5, z, z + F * 14 + .4, BANDS, DECK)
        tower(k, -3.9, 0, 7, 10, z, 87.5)
        tower(k, 4.1, 0, 7, 10, z, 83.5)


def gradin4(k, p, s):
    """The trellis: two long bars of homes laid over two others, crosswise, over a market; they stand on four stepped feet and fly out
    sixteen metres beyond them. From above, a noughts-and-crosses board."""
    z = 24
    seat(k, z, s + 3)
    if k.far:
        with laid(k), kept(k):
            for g in (-1, 1):
                k.box(-49.5, 49.5, *sorted((g * 16, g * 32)), z + 12, z + 28, BANDS, ROOF)
                k.box(*sorted((g * 16, g * 32)), -49.5, 49.5, z + 27.9, z + 47, BANDS, ROOF)
                for e in (-1, 1):
                    stand(k, *sorted((g * 13, g * 36)), *sorted((e * 13, e * 36)), z, z + 12, BANDS, DECK)
                    stand(k, *sorted((g * 20, g * 28)), *sorted((e * 18, e * 28)), z + 47, z + 52.2, STONE, ROOF)
                for y in (z + 17, z + 24):
                    with k.wall((-48, -32) if g < 0 else (48, 32), (48, -32) if g < 0 else (-48, 32)):
                        pane(k, 10, 40, y, y + 1.6, .2)
            strip(k, (-12, 0), (12, 0), z + .4, 14)
        return
    with laid(k):
        r = random.Random(s * 11 + 6)
        xs = lines(-48, 48, 8)
        bar = lambda i: i in (2, 3, 8, 9)

        def has(i, j):
            out = []
            if bar(i) and bar(j):
                return 12 if (i + j) % 2 else 11
            if bar(j):
                # The lower bars, along x: one storey less at their ends.
                e = min(i, 11 - i)
                out.append((3 if e else 4, 7 if (i * 3 + j) % 4 else 6))
            if bar(i):
                e = min(j, 11 - j)
                out.append((7 if e else 8, 12 if (j * 3 + i) % 4 else 11))
            # In the corners, heaps of homes that step down to the street; low rows beside the ways in.
            u, v = min(i, 11 - i), min(j, 11 - j)
            if u < 2 and v < 2:
                return (2, 3, 5)[u + v] - (i > j)
            if min(u, v) < 2 and max(u, v) == 4:
                return 1 + (u + v + (i > 5)) % 2
            # The feet: steps on all sides of the four piers.
            d = min(max(abs(i - a) - .5, abs(j - b) - .5) for a in (2.5, 8.5) for b in (2.5, 8.5))
            if 0 < d <= 1 and (i + j) % 2 == 0:
                out.append((0, 2))
            elif 0 < d <= 1:
                out.append((0, 1))
            return out
        A = Field(xs, xs, z, has)

        def rule(i, j, n, t, lo, hi):
            a = i if n % 2 == 0 else j
            if t < 3 and (bar(i) and bar(j) or t == 0):
                return ("lit", 0, 3) if t == 0 else ("room", 2.4, light(r)) if (a + t) % 2 else None
            edge = min(i, j) == 0 or max(i, j) == 11
            if (a + t) % 2 == 0:
                return ("room", 2.3 if not edge else 1.9, light(r, .5))
            v = r.random()
            return ("lit", 0, r.choice((1, 3))) if v < .3 else ("tray", 1.4, True) if v < .4 else None
        mass(k, A)
        if k.near:
            rails(k, A, r, .4)
        bays(k, A, rule, r, k.by(999, 120, 0))
        crowns(k, A, r, .4, 6)
        # Light in the coffers under the bars; great ribs under what flies out.
        with kept(k):
            for g in (-24, 24):
                for a, b in ((-47, -34), (-14, 14), (34, 47)):
                    raw(k, [(a, g - .5, z + 11.9), (b, g - .5, z + 11.9), (b, g + .5, z + 11.9), (a, g + .5, z + 11.9)], [((3, 2, 1, 0), LAMP)])
                    raw(k, [(g - .5, a, z + 27.9), (g - .5, b, z + 27.9), (g + .5, b, z + 27.9), (g + .5, a, z + 27.9)], [((0, 1, 2, 3), LAMP)])
        # The market: stalls in rows under slabs, lanes of light between, one round pavilion.
        for a in (-1, 1):
            for i in range(-2, 3):
                x = i * 5.6
                for y in (a * 4.4, a * 10.2):
                    if (i + int(y)) % 3 == 0 and not k.near:
                        continue
                    stand(k, x - 2.1, x + 2.1, y - 1.5, y + 1.5, z, z + 2.8, BANDS if i % 2 else PIERS, STONE)
                    if k.near:
                        k.box(x - 2.5, x + 2.5, y - 2.3, y + 2.3, z + 2.8, z + 3.2, STONE, ROOF)
                        for g in (-1, 1):
                            with k.wall((x - 2.1, y - 1.5), (x + 2.1, y - 1.5)) if g < 0 else k.wall((x + 2.1, y + 1.5), (x - 2.1, y + 1.5)):
                                pane(k, .3, 3.9, z + .9, z + 2.5, .06)
        with kept(k):
            for y in (-7.3, 0, 7.3):
                strip(k, (-14, y), (14, y), z + .12, k.by(.35, .9, 1))
            for g in (-1, 1):
                for y in (-44, 0, 44):
                    strip(k, *(((g * 34, y), (g * 50, y)) if y == 0 else ((g * 14, y), (-g * 14 + g * 14, y))), z + .12, k.by(.35, .9, 1))
        for x, y in ((-36.4, -36.4), (36.4, 36.4)):
            tower(k, x, y, 6.5, 8, z + 8, 75, PI / 4 + PI / 2)
        # A line of light along the ridge of each bar.
        with kept(k):
            for (i, j), q in A.s.items():
                x, y, h = (xs[i] + xs[i + 1]) / 2, (xs[j] + xs[j + 1]) / 2, z + F * A.top(i, j) + .14
                if i in (2, 8) or j in (2, 8) and not bar(i):
                    a, b = ((x + 4, y - 3.2), (x + 4, y + 3.2)) if bar(i) else ((x - 3.2, y + 4), (x + 3.2, y + 4))
                    if A.top(*((i + 1, j) if bar(i) else (i, j + 1))) == A.top(i, j) and (bar(i) or bar(j)):
                        strip(k, a, b, h, k.by(.35, .8, 1))


def gradin5(k, p, s):
    """The scissors: four slopes side by side, one up to the north, the next to the south; from the side their lines cross. Each has at its
    back a cliff of rooms sixty metres high, and between two slopes the flank of the higher one is full of windows."""
    z = 24
    seat(k, z, s + 4)
    step, N = 6.4, 15
    if k.far:
        with laid(k), kept(k):
            for g in range(4):
                x0 = -48 + 24 * g
                with k.at(x0 + 12, 0, 0, 0 if g % 2 else PI):
                    n = N - (g in (1, 2))
                    q = [(-48, z), (48, z), (48, z + F * n)]
                    for i in range(4, 0, -1):
                        a = -48 + 96 * (i - .6) / 4
                        q += [(a, z + F * n * i / 4), (a, z + F * n * (i - 1) / 4)][:2 if i > 1 else 1]
                    with section(k):
                        k.plate(q, -12, 12, BANDS, BANDS, None, DECK)
                    for i in range(1, 4):
                        with k.wall((-12, -48 + 24 * (i + .4)), (12, -48 + 24 * (i + .4))):
                            pane(k, 4, 14, z + F * n * i / 4 + 1, z + F * n * i / 4 + 2.8, .1)
        return
    with laid(k):
        r = random.Random(s * 13 + 8)
        ys = lines(-48, 48, step)
        lay = (1, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1)

        def has(i, j):
            g = i // 3
            n = N - (g in (1, 2))
            e = j if g % 2 else 14 - j
            return max(1, min(n, e + 1 - lay[i] * (e % 5 != 4)))
        A = Field(lines(-48, 48, 8), ys, z, has)

        def rule(i, j, n, t, lo, hi):
            g = i // 3
            front = 0 if g % 2 else 2
            if n == front:
                if i % 3 == 1:
                    return ("lit", 0, 3) if t % 3 == 0 else None  # (Where the stair is.)
                if (i // 3 + i + t) % 2 == 0:
                    return ("room", (4.4, 6.9)[t % 4 // 2] if hi - lo < 3 else 3, light(r, .55))
                return ("lit", 0, r.choice((1, 3))) if r.random() < .4 else None
            if n == (front + 2) % 4:
                if t == 0:
                    return ("lit", 0, 3)
                e = (i + t * 2) % 5
                return ("two", 2.0, light(r, .6)) if e == 0 else ("room", 1.6, light(r)) if e == 2 else ("tray", 1.2, r.random() < .6) if e == 4 else None
            e = (j + 2 * t) % 5
            return ("room", 1.9, light(r)) if e == 0 else ("lit", 0, 1) if r.random() < .16 else None
        mass(k, A)
        if k.near:
            rails(k, A, r, .45)
        bays(k, A, rule, r, k.by(999, 120, 0))
        crowns(k, A, r, .8, 9)
        crowns(k, A, r, .1, 1)
        # Blades up the cliffs; a stair down each slope, in the joint; bridges from slope to slope where the lines cross.
        for g in range(4):
            x0, n = -48 + 24 * g, N - (g in (1, 2))
            with k.at(x0 + 12, 0, 0, 0 if g % 2 else PI):
                # The great stair, from the street to the last terrace.
                y = lambda q: -48 + step * q
                if k.near:
                    for q in range(1, n):
                        flight(k, (0, y(q) - step + .4), (0, y(q) + .2), 2.8, z + F * q, z + F * (q + 1) + .1, 4)
                with kept(k):
                    e = Vector((0, 4, -step)).normalized()
                    w = k.by(.16, .7, .7)
                    v = [(g * w, y(q) - .1, z + F * q + 1.2 + F) for q in (.2, n - 1.2) for g in (-1, 1)]
                    if not k.near:
                        raw(k, v, [((0, 1, 3, 2), LAMP)])
                for x in (-12, 12) if k.near else (0,):
                    with section(k):
                        k.plate([(47, z), (51, z), (50.4, z + F * n * .6), (49, z + F * n + 1.4), (47, z + F * n + 1.4)], x * .97 - .6, x * .97 + .6, STONE, STONE)


def gradin6(k, p, s):
    """The carpet: houses like snails, laid aslant to the city: round each court eight cells climb one storey at a time, from three to nine;
    lanes of light between them, terraces cut like teeth along the edges."""
    z = 24
    seat(k, z, s + 5)
    # (One period of the pattern: a lane, a house, its court, its house.)
    P = (0, 4.4, 12.4, 18.4, 26.4)
    wind = {(1, 1): 0, (2, 1): 1, (3, 1): 2, (3, 2): 3, (3, 3): 4, (2, 3): 5, (1, 3): 6, (1, 2): -1}
    L = [26.4 * a + b for a in range(-3, 3) for b in P[:-1]] + [79.2]
    L = [x - 2.2 for x in L]
    inside = lambda c, e: all(abs(x - y) * .7071 < e and abs(x + y) * .7071 < e for x, y in c)
    H = (2, 3, 3, 4, 5, 6, 7)

    def has(i, j):
        a, b = i % 4, j % 4
        c = rect(L[i], L[i + 1], L[j], L[j + 1])
        if a == 0 or b == 0 or (a, b) == (2, 2) or not inside(c, 50.6):
            return 0
        u, v = i // 4, j // 4
        # (Each turned its own way.)
        t = (u * 3 + v * 5 + s) % 4
        x, y = a - 2, b - 2
        for _ in range(t):
            x, y = -y, x
        if (u + v) % 2:
            x = -x
        w = wind[x + 2, y + 2]
        return 1 if w < 0 else H[w] + (u * 2 + v) % 2
    A = Field(L, L, z, has)
    if k.far:
        with laid(k), kept(k), k.at(turn=PI / 4):
            done = []
            for u in range(6):
                for v in range(6):
                    q = [(i, j) for i in range(4 * u + 1, 4 * u + 4) for j in range(4 * v + 1, 4 * v + 4) if A.at(i, j)]
                    if q:
                        done.append((len(q), u, v, q))
            done.sort(key=lambda d: -d[0])
            for m, u, v, q in done[:19]:
                h = sum(A.top(*e) for e in q) / m
                x0, x1 = min(L[e[0]] for e in q), max(L[e[0] + 1] for e in q)
                y0, y1 = min(L[e[1]] for e in q), max(L[e[1] + 1] for e in q)
                g = max(q, key=lambda e: A.top(*e))
                # (One box, its roof aslant: high at the head of the snail, low at its tail.)
                c, w = A.corners(*g), rect(x0, x1, y0, y1)
                gx, gy = (c[0][0] + c[2][0]) / 2, (c[0][1] + c[2][1]) / 2
                e, top, low = max(x1 - x0, y1 - y0), A.top(*g), min(A.top(*e) for e in q)
                hs = [z + F * max(low, min(top + 1.2, top + 1.8 - (top - low) * (abs(x - gx) + abs(y - gy)) / e / 1.7)) for x, y in w]
                raw(k, [(*o, z) for o in w] + [(*o, h_) for o, h_ in zip(w, hs)], [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), BANDS) for i in range(4)] + [((4, 5, 6, 7), DECK)])
        return
    with laid(k):
        # The teeth along the edges: what is left of the houses there, cut by the street, low, their fronts alight.
        for i in range(24):
            for j in range(24):
                if i % 4 == 0 or j % 4 == 0 or (i % 4, j % 4) == (2, 2) or A.at(i, j):
                    continue
                o = [((x - y) * .70711, (x + y) * .70711) for x, y in rect(L[i], L[i + 1], L[j], L[j + 1])]
                o = clipped(o, 50.6)
                o = [q for n, q in enumerate(o) if math.dist(q, o[n - 1]) > .3]
                n = len(o)
                if n < 3 or abs(sum(o[a][0] * o[a - 1][1] - o[a - 1][0] * o[a][1] for a in range(n))) / 2 < 14:
                    continue
                h = z + F * (1 + (i + j) % 2)
                with kept(k):
                    raw(k, [(*q, z - .05) for q in o] + [(*q, h) for q in o], [((a, (a + 1) % n, n + (a + 1) % n, n + a), BANDS) for a in range(n)] + [(range(n, 2 * n), DECK)])
                    for a, b in zip(o, o[1:] + o[:1]) if k.near else ():
                        with k.wall(a, b):
                            k.box(0, math.dist(a, b), h - .6, h + 1.0, -.3, .3, STONE)
                            less(k, 0, 5, 3)
    with laid(k), k.at(turn=PI / 4):
        r = random.Random(s * 17 + 9)

        def rule(i, j, n, t, lo, hi):
            a = (i + j + t + n) % 3
            court = A.next(i, j, n) == frozenset() and (i + WAY[n][0]) % 4 == 2 and (j + WAY[n][1]) % 4 == 2
            low = not A.next(i, j, n)
            if t == 0 and low:
                return ("lit", 0, 3) if a == 0 else None
            if a == 0:
                return ("room", 1.3 if low else 2.4, light(r, .5))
            return ("lit", 0, r.choice((1, 3))) if r.random() < .22 else None
        mass(k, A)
        if k.near:
            rails(k, A, r, .4)
        bays(k, A, rule, r, k.by(999, 90, 0))
        crowns(k, A, r, .5, 5)
        # The lanes: a line of light down the middle of each; in each court a square of it round a low stone.
        with kept(k):
            for a in range(-2, 3):
                x = 26.4 * a
                e = 68 - abs(x)
                strip(k, (x, -e), (x, e), z + .12, k.by(.35, .9, 1))
                strip(k, (-e, x), (e, x), z + .13, k.by(.35, .9, 1))
        for u in range(-3, 3):
            for v in range(-3, 3):
                x, y = 26.4 * u + 13.2, 26.4 * v + 13.2
                if inside([(x, y)], 44) and A.at(4 * (u + 3) + 1, 4 * (v + 3) + 1):
                    if k.near:
                        stand(k, x - 1.4, x + 1.4, y - 1.4, y + 1.4, z, z + .8, STONE, DECK)
                        for g in range(4):
                            with k.at(x, y, 0, g * PI / 2):
                                strip(k, (-2.2, -2.2), (2.2, -2.2), z + .12, .3)
