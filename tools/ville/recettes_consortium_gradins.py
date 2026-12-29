"""Homes in steps for the yards (ECI): six megablock roofs where the crews live, in cabins made in the shops: folded steel painted by whoever had
paint, plugged into dark racks, each roof the terrace of the cabin above. What bears them is what the yard builds with: hull plates on edge
that end in a prow, ochre gantries, lattices; hard white light to walk by, warm light behind the windows.
A block is a field of columns on a grid (straight, or bent to a hull), each so many storeys of four metres."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, lerp, rect
from mathutils import Matrix, Vector
from recettes_consortium import across, flood, lattice, laid, less, stack, stand, tole
from recettes_consortium_blocs import ground, rim, stripes

F = 4.0  # a storey: that of the slits in BANDS (z must be a multiple of it)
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


def mass(k, A, wall=BANDS, top=DECK, high=ROOF, under=TRIM):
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
        if m == BANDS and (i // 3 + j // 3 + n) % 2:
            # (Every other stretch of wall is blind plate, as on the hulls around.)
            m = PLATES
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


def lines(a, b, step):
    n = round((b - a) / step)
    return [a + step * i for i in range(n + 1)]


def pane(k, x0, x1, y0, y1, out, mat=LAMP):
    """In the frame of a wall: one face of it."""
    raw(k, [(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], [((0, 1, 2, 3), mat)])


def strip(k, a, b, h, w=.3, mat=ENGINE):
    """A line of white light on a floor, from a to b: a low ridge, for in the yards a light that looks straight up is a fire."""
    d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
    n = Vector((-d.y, d.x, 0)) * w / 2
    a, b, up = Vector((*a, h - .1)), Vector((*b, h - .1)), Vector((0, 0, w * .55))
    raw(k, [tuple(q) for q in (a - n, b - n, b + up, a + up, b + n, a + n)], [((0, 1, 2, 3), mat), ((3, 2, 4, 5), mat)])


def seat(k, z, s):
    """The megablock under the homes: dark plates down into the street, a deck with its ochre lip, ribs, a gallery lit white, mains."""
    h = 50.2
    ground(k, 90, z, h, BANDS, DECK, .8)
    if k.far:
        return
    r = random.Random(s * 3 + 2)
    with laid(k):
        with kept(k):
            rim(k, rect(-h - .8, h + .8, -h - .8, h + .8), z, .6, .5)
        for n in range(4):
            with k.side(n, h):
                w = 2 * h
                # A blind belt of plates under the deck, ribs that carry it.
                m = k.by(9, 3, 0)
                for i in range(m):
                    a, b = w * i / m + .8, w * (i + 1) / m - .8
                    if (i + n) % 3 or not k.near:
                        k.box(a, b, z - 11, z - 3.2, -.1, .9, (PLATES, PIERS, STONE)[(i + 2 * n) % 3], ROOF)
                        less(k, 0)
                if not k.near:
                    continue
                for i in range(m + 1):
                    x = min(max(w * i / m, .7), w - .7)
                    k.box(x - .5, x + .5, 2, z - 2.4, -.1, 2.2, TRIM)
                    less(k, 0, 4)
                u = r.uniform(4, 40)
                k.box(u, u + 44, z - 13.4, z - 12.6, -.1, 3.2, TRIM, DECK)
                less(k, 0)
                pane(k, u + 1, u + 43, z - 13.3, z - 12.8, 3.26, ENGINE)
                k.box(u, u + 44, z - 12.6, z - 11.6, 2.9, 3.2, SHELL)
                for i in range(4):
                    e = u + 3 + 10.5 * i
                    k.box(e, e + 7, z - 12.6, z - 9.2, -.1, 2.4, PAINTS[(i + n) % 5], ROOF)
                    less(k, 0, 2)
                    pane(k, e + 1, e + 4.4, z - 11.8, z - 10.2, 2.46, LAMP if i % 2 else BANDS)
                stripes(k, u + 46 if u < 25 else u - 12, u + 55 if u < 25 else u - 3, z - 2.6, z - 1.2, 1.0, 7)


PAINTS = (STONE, HULL, DECK, STONE, PLATES, SHELL, HULL, STONE, DECK, PIERS)


def cabin(k, x0, x1, y0, y1, out, mat, on=0, sits=False, root=-.1):
    """On a wall: a cabin plugged in, its window in a dark frame, alight or not: 0 dark, 1 warm, 2 half of it, 3 white."""
    k.box(x0, x1, y0, y1, root, out, mat, ROOF if mat != HULL else HULL)
    less(k, 0, *((2,) if sits else ()))
    w = x1 - x0
    if not k.near:
        if on:
            pane(k, x0 + w * .15, x0 + w * (.85 if on != 2 else .5), y0 + 1.0, y1 - .7, out + .15, ENGINE if on == 3 else LAMP)
        return
    pane(k, x0 + .35, x1 - .35, y0 + .5, y1 - .4, out + .05, TRIM if on and w < 5 else BANDS)
    if on:
        # (Never wider than a room is.)
        l = min(w - 1.2, 2.7 if on == 1 else 1.7)
        a = x0 + .6 if int(y0 + x0) // 4 % 2 else x1 - .6 - l
        if w > 5:
            pane(k, a - .25, a + l + .25, y0 + .5, y1 - .4, out + .1, TRIM)
        pane(k, a, a + l, y0 + 1.2, y1 - .85, out + .15, ENGINE if on == 3 else LAMP)


def rails(k, A, r, glow=.3, mat=(SHELL, TRIM, STONE, TRIM, SHELL)):
    """The rails of the terraces, plate and tube, ochre here and there; under some a line of light for whoever walks there."""
    if not k.near:
        return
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
            y, e = A.z + F * h, math.dist(u, w)
            with k.wall(u, w):
                m = mat[(h + line) % len(mat)]
                raw(k, [(x, a_, b_) for a_, b_ in ((y - .7, .14), (y + 1.0, .14), (y + 1.0, -.06), (y, -.06)) for x in (0, e)],
                    [((0, 1, 3, 2), m), ((2, 3, 5, 4), SHELL), ((4, 5, 7, 6), TRIM)])
                if r.random() < glow and e > 3:
                    c = r.uniform(.08, .3) * e
                    t = r.random() < .3
                    raw(k, [(c, y + .3, -.1), (c, y + .58, -.1), (e - c, y + .58, -.1), (e - c, y + .3, -.1)], [((0, 1, 2, 3), ENGINE if t else LAMP)])


def bays(k, A, rule, r, most=999, wide=9.0, paint=PAINTS):
    """What each storey of each wall does: rule(i, j, side, storey, from, to) gives None, or (what, how far out, light), what: 'cab',
    'pair' (two narrow cabins side by side, each of its own paint), 'lit' (a gallery alight)."""
    todo = []
    for i, j, n, lo, hi in A.walls():
        a, b = A.side(i, j, n)
        for s in range(lo, hi):
            c = rule(i, j, n, s, lo, hi)
            if c is not None:
                todo.append((a, b, s, *c, s == lo, i * 5 + j * 3 + s * 7 + n))
    if len(todo) > most:
        big = [q for q in todo if q[3] != "lit"]
        rest = [q for q in todo if q[3] == "lit"]
        r.shuffle(big), r.shuffle(rest)
        todo = (big[:int(most * .76)] + rest)[:most]
    for a, b, s, what, out, on, sits, e in todo:
        y, l = A.z + F * s, math.dist(a, b)
        with k.wall(a, b):
            m = max(1, round(l / wide))
            for c in range(m):
                x0, x1 = l * c / m + .3, l * (c + 1) / m - .3
                if what == "lit":
                    h = (x1 - x0) / 2
                    for q in range((2 if on > 2 else 1) if k.near else 1):
                        l = min(h - .8, 2.6) if k.near else h * (1.4 if on > 2 else .8)
                        pane(k, x0 + .5 + q * h, x0 + .5 + q * h + l, y + 1.0, y + 2.9, .1 if k.near else .2, LAMP if on != 4 else ENGINE)
                    continue
                if what == "pair" and k.near and x1 - x0 > 5:
                    h = (x0 + x1) / 2
                    cabin(k, x0, h - .15, y + (.02 if sits else .3), y + F - .3, out, paint[(e + c) % len(paint)], on, sits)
                    cabin(k, h + .15, x1, y + (.02 if sits else .3), y + F - .3, max(.8, out - 1.1 * (e % 3 - 1)), paint[(e * 3 + c + 4) % len(paint)], 0 if on else 1 + e % 2, sits)
                else:
                    cabin(k, x0, x1, y + (.02 if sits else .3), y + F - .3, out, paint[(e + c) % len(paint)], on, sits)


def light(r, share=.45):
    # (No more of them than in the older yards, and hardly any white.)
    return r.choice((1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 3)) if r.random() < .40 * share else 0


def crowns(k, A, r, share=.5, least=3, only=None):
    """What stands on the last roofs, one thing to a roof: plant, a tank on legs, a stair head, a few boxes, a small stack."""
    if k.far:
        return
    e, r = 0, random.Random(int(share * 100) + least + len(A.s))
    for (i, j), q in sorted(A.s.items()):
        h = max(q) + 1
        if h < least or not roof(A, i, j, h) or only and not only(i, j) or r.random() > share:
            continue
        c = A.corners(i, j)
        x, y, z = sum(p[0] for p in c) / 4, sum(p[1] for p in c) / 4, A.z + F * h
        what, e, t = e % 5, e + 1, r.randrange(4)
        z_ = min(z, 84.5)
        with kept(k), k.at(x, y, 0, t * PI / 2):
            if what == 0:
                stand(k, -2.4, 2.4, -1.4, 1.4, z, z + 1.8, MACHINE, ROOF)
                if k.near:
                    stand(k, -1.9, -.3, -1, 1, z + 1.8, z + 2.5, STONE, MACHINE)
                    stand(k, .5, 2.0, -1, 1, z + 1.8, z + 2.3, TRIM, MACHINE)
            elif what == 1:
                if k.near:
                    for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        stand(k, u - .12, u + .12, w - .12, w + .12, z_, z_ + 1.3, TRIM)
                k.lathe([(1.7, z_ + 1.2 * k.near), (1.7, z_ + 3.6), (.5, z_ + 4.2)], k.by(9, 5, 4), [SHELL if t == 1 else STONE, TRIM], (0, 0), top=TRIM, flags=(1, 0))
                less(k, -2)
            elif what == 2:
                stand(k, -1.9, 1.9, -1.5, 1.5, z, z + 2.9, HULL, ROOF)
                with k.wall((-1.9, -1.5), (1.9, -1.5)):
                    pane(k, 1.1, 2.7, z + .2, z + 2.3, .08, LAMP)
            elif what == 3:
                stand(k, -2.9, 2.9, -1.3, 1.3, z, z + 2.6, SHELL if t % 2 else DECK, ROOF)
                if k.near:
                    stand(k, -2.7, 1.2, 1.5, 3.4, z, z + 2.6, STONE, ROOF)
            else:
                k.lathe([(.8, z_), (.6, z_ + 4.3)], k.by(7, 4, 4), STONE, (0, 0), top=TRIM, flags=(1,))
                less(k, -2)


def flight(k, a, b, w, z0, z1):
    """A steel stair from a (low) to b (high): open steps, ochre strings, a line of light along one."""
    l, h = math.dist(a, b), z1 - z0
    with k.at(*a, z0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            return raw(k, [(0, w / 2, .5), (0, -w / 2, .5), (l, -w / 2, h + .5), (l, w / 2, h + .5)], [((0, 1, 2, 3), SHELL)])
        m = max(3, int(h / .8))
        v = []
        for i in range(m):
            v += [(l * (i + e) / m, y, h * (i + 1) / m) for e in (0, 1) for y in (w / 2, -w / 2)]
        raw(k, v, [((4 * i, 4 * i + 1, 4 * i + 3, 4 * i + 2), DECK) for i in range(m)] + [((4 * i - 2, 4 * i - 1, 4 * i + 1, 4 * i), TRIM) for i in range(1, m)])
        for g in (-1, 1):
            y = g * w / 2
            tole(k, [(-.3, -.3), (l + .2, h - .4), (l + .2, h + 1.0), (-.3, 1.0)], y - .12, y + .12, SHELL, SHELL, SHELL)
            less(k, 2, 4)


def gable(k, prof, y, face, z, n, r, out=1.3):
    """The flat of an outer plate, on the canyon: cabins plugged through it, storey by storey, windows between them. face: -1 looks to -y."""
    with k.wall((0, y), (1, y)) if face < 0 else k.wall((0, y), (-1, y)):
        for t in range(n):
            lo, hi = across(prof, z + F * t + .4), across(prof, z + F * t + F - .1)
            if not lo or not hi:
                continue
            a, b = max(lo[0], hi[0]) + 1.2, min(lo[1], hi[1]) - 1.2
            for c in range(math.ceil(a / 7), math.floor(b / 7)):
                e, x = (c + 2 * t) % 5, sorted((-face * 7 * c, -face * 7 * (c + 1)))
                if e in (0, 2) and (k.near or (c + t) % 3 == 0):
                    with kept(k):
                        cabin(k, x[0] + .4, x[1] - .4, z + F * t + .3, z + F * t + F - .3, out if e else out * .6, PAINTS[(c * 3 + t * 7) % 10], light(r, .6))
                elif e == 3 and k.near and r.random() < .6:
                    pane(k, x[0] + 1.2, x[0] + 3.4, z + F * t + 1.1, z + F * t + 2.9, .1)


def way(k, a, b, w=2.4):
    """A footbridge of lattice from a to b (points of space): two trusses for parapets, a white line underfoot."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n = Vector((-d.y, d.x, 0)).normalized() * w / 2
    with kept(k):
        k.bar(a, b, w, .5, TRIM, DECK)
    if not k.near:
        q = [[tuple(p + Vector((0, 0, h)) + n * g * 1.05) for p, h in ((a, -.4), (b, -.4), (b, 1.0), (a, 1.0))] for g in (-1, 1)]
        return raw(k, q[0] + q[1], [((3, 2, 1, 0), SHELL), ((4, 5, 6, 7), SHELL)])
    m = max(2, round((b - a).length / 4))
    up = Vector((0, 0, 1.15))
    for g in (-1, 1):
        k.bar(a + n * g + up, b + n * g + up, .2, .24, SHELL)
        less(k, 0, 1)
        for i in range(m):
            p, q = a.lerp(b, i / m) + n * g, a.lerp(b, (i + 1) / m) + n * g
            k.bar(p + (up if i % 2 else up * 0), q + (up * 0 if i % 2 else up), .14, .14, SHELL)
            less(k, 0, 1)
    strip(k, (a + n * .8)[:2], (b + n * .8)[:2], a.z + .32, .25) if abs(a.z - b.z) < .1 else None


def girder(k, x0, x1, y, z0, z1, n, mat=SHELL, w=.9):
    """The side of a truss bridge, along x: two chords, uprights, slants."""
    y0, y1 = y - w / 2, y + w / 2
    with kept(k):
        for z in (z0, z1):
            k.box(x0, x1, y0, y1, z - w / 2, z + w / 2, mat)
    m = k.by(n, n // 2, 0)
    for i in range(m):
        a, b = lerp(x0, x1, i / m), lerp(x0, x1, (i + 1) / m)
        p, q = ((a, y, z0), (b, y, z1)) if i % 2 else ((a, y, z1), (b, y, z0))
        k.bar(p, q, w * .7, w * .7, mat)
        less(k, 0, 1)
        if k.near:
            k.box(b - .3, b + .3, y0 + .1, y1 - .1, z0, z1, mat)
            less(k, 0, 1)


def leg(k, x, y0, y1, z0, z1, d=5.0, w=1.3, mat=SHELL):
    """An ochre portal under a bridge, across y: two pairs of raking legs and a beam."""
    for y in (y0, y1):
        for g in (-1, 1):
            k.bar((x + g * d, y, z0 - .1), (x + g * d * .25, y, z1), w, w, mat)
            less(k, 0, 1)
        if k.near:
            k.box(x - d * .7, x + d * .7, y - .35, y + .35, lerp(z0, z1, .38), lerp(z0, z1, .38) + .9, mat)
            stand(k, x - d - 1.2, x + d + 1.2, y - 1, y + 1, z0, z0 + 1.1, TRIM)
    k.box(x - d * .35, x + d * .35, y0 - .8, y1 + .8, z1 - 1.2, z1, mat)


def stall(k, x, y, z, turn, i, l=5.6):
    """A shop in a freight box: its long side open and alight under a flap."""
    with k.at(x, y, z, turn):
        stand(k, -l / 2, l / 2, -1.3, 1.3, 0, 2.7, PAINTS[i % 10], ROOF)
        if k.near:
            with k.wall((-l / 2, -1.3), (l / 2, -1.3)):
                pane(k, .4, l - .4, .9, 2.2, .06, ENGINE if i % 4 == 0 else LAMP)
            k.bar((0, -1.2, 2.6), (0, -2.7, 2.2), l - .6, .12, SHELL if i % 3 else HULL)


# ---- The six blocks ----

def gradin1(k, p, s):
    """The street of the gantries: two banks of cabins between hull plates set on edge, each plate a slope that ends in a prow over the canyon; from
    head to head runs the ochre girder that sets the cabins in their places."""
    z, x0, step = 24, 7.0, 3.6
    seat(k, z, s)
    N = (11, 11, 9, 9, 12, 12, 10, 10, 8, 8, 11, 11)
    top = z + F * 12
    if k.far:
        with laid(k), kept(k):
            for turn in (0, PI):
                with k.at(0, 0, 0, turn):
                    for y0, y1, n in ((-48, -16, 10), (-16, 16, 12), (16, 48, 10)):
                        q = [(x0, z), (42, z), (50, z + 30), (50, z + F * n)]
                        a = x0 + step * n * .72
                        q += [(a, z + F * n), (a, z + F * n * .5), (x0 + step * n * .26, z + F * n * .5)]
                        tole(k, q, y0, y1, PLATES, BANDS, DECK)
                        less(k, 2)
                        if n == 12:
                            with k.wall((a - .1, y1), (a - .1, y0)):
                                pane(k, 5, 25, z + F * n * .5 + 1, z + F * n * .5 + 2.6, .1)
            strip(k, (0, -50), (0, 50), z + .5, 2)
            for y in (8,):
                k.box(-49, 49, y - 1.4, y + 1.4, top + 2, top + 7.2, SHELL)
                less(k, 0)
        return
    with laid(k):
        for g, turn in enumerate((0, PI)):
            r = random.Random(s * 7 + 13 + g)

            def has(i, j):
                n = N[j]
                hi = min(i + 1 + (j % 2) * (j // 2 % 2), n)
                lo = 0 if i < 10 else (i - 9) * 3
                return [(lo, hi)] if hi > lo else []
            A = Field([x0 + step * i for i in range(12)] + [49.6], lines(-48, 48, 8), z, has)

            def rule(i, j, n, t, lo, hi):
                if n == 3:
                    if t == 0:
                        return ("lit", 0, 4 if j % 3 == 0 else 3)
                    e = (j + 2 * t) % 4
                    if e == 0:
                        return ("pair", step + .8, light(r, .55))
                    if e == 1:
                        return ("cab", step - 1.0, light(r))
                    return ("lit", 0, r.choice((1, 3))) if r.random() < .34 else None
                if n == 1:
                    return ("pair" if (j + t) % 3 else "cab", 1.4 if i < 11 else 1.1, light(r)) if i > 8 and (j + t) % 2 else None
                return ("cab", 1.5, light(r)) if (i + t) % 3 == 0 and hi - lo > 1 and i < 11 else None
            with k.at(0, 0, 0, turn):
                mass(k, A, lambda i, j, n, lo: BANDS if n != 1 or j % 2 else PIERS)
                rails(k, A, r, .4)
                bays(k, A, rule, r, k.by(999, 56, 0))
                crowns(k, A, r, .6, 5)
                # The plates on edge, their prows, ochre at the nose.
                for i in range(k.by(7, 4, 0)):
                    m = i * 2 if k.near else i * 4
                    y = -48 + 8 * m
                    n = max(N[max(m - 1, 0)], N[min(m, 11)])
                    h = z + F * n + 1.9
                    a = x0 + step * n - 1
                    prof = [(x0 - 1.4, z), (42, z), (50.4, z + 27), (51.8, h - 5), (49.6, h), (a, h), (x0 - 1.4, z + 5.6)]
                    with kept(k):
                        tole(k, prof, y - .45, y + .45, STONE if i % 2 else PLATES, STONE, STONE)
                    if abs(y) > 47:
                        gable(k, prof, y + math.copysign(.45, y), 1 if y > 0 else -1, z, n, r, 1.7)
                    if k.near:
                        k.bar((49.5, y, h + .1), (51.9, y, h - 5), 1.5, .5, SHELL)
                        k.bar((51.9, y, h - 5), (51.2, y, h - 13), 1.5, .5, SHELL)
                        with k.wall((x0 - 1.4, y + .45), (x0 - 1.4, y - .45)):
                            pane(k, .1, .8, z + .6, z + 5.0, .06, ENGINE)
        # The girder over the valley, its trolley, a cabin on its ropes.
        for y, x, d in ((8, 9, 17),):
            for e in (-1.7, 1.7):
                girder(k, -49, 49, y + e, top + 2.2, top + 5.0, 20, SHELL, .7)
            for e in (-45, 45):
                k.box(e - 1.4, e + 1.4, y - 2.6, y + 2.6, top - 4, top + 2.4, TRIM)
            with kept(k):
                k.box(x - 3.2, x + 3.2, y - 2.6, y + 2.6, top + 5.2, top + 7.4, MACHINE, SHELL)
                q = (x - 3.8, x + 3.8, y - 1.9, y + 1.9)
                k.box(*q, top - d, top - d + 3.4, HULL, ROOF)
            if k.near:
                for u in (-3, 3):
                    for v in (-1.5, 1.5):
                        k.box(x + u - .08, x + u + .08, y + v - .08, y + v + .08, top - d + 3.4, top + 5.3, TRIM)
                        less(k, 0, 1)
                with k.wall((x - 3.8, y - 1.9), (x + 3.8, y - 1.9)):
                    pane(k, 1, 4, top - d + 1, top - d + 2.6, .1)
                k.box(x - 2.4, x + 2.4, y - .3, y + .3, top + 1.6, top + 2.0, ENGINE)
        # The street: rails for the trolleys, white lines, shops in boxes.
        with kept(k):
            for g in (-1, 1):
                strip(k, (g * 5.2, -50), (g * 5.2, 50), z + .12, k.by(.35, .8, 1))
        for i in range(k.by(9, 5, 0)):
            stall(k, (-1) ** i * 1.7, -44 + 88 * i / k.by(8, 4, 1), z, PI / 2 * (1 if i % 2 else -1), i)
        for y, i in ((-4, 5), (40, 3), (-40, 3)):
            e = x0 + step * (i - 1) + .4
            way(k, (-e, y, z + F * i), (e, y, z + F * i))


def dock(x):
    """Half the width of the dry dock, along it: straight, then closing to its bow."""
    return 9.5 if x < 8 else max(.4, 9.5 * (1 - ((x - 8) / 31) ** 1.7)) if x < 39 else .4


def gradin2(k, p, s):
    """The dry dock: the hollow of a hull that has sailed, its berth still lit; the crews' cabins go down its two flanks in steps and
    close round the bow. An ochre gantry stands astride."""
    z, m, wide = 20, 11, 50.0
    seat(k, z, s + 1)
    high = lambda x: 6 if x < -34 else 7 if x < -18 else 8 if x < 6 else 9 if x < 22 else 11
    if k.far:
        with laid(k), kept(k):
            for g in (-1, 1):
                for x0, x1, w, h in ((-50, -18, 10, 6), (-18, 20, 9, 8), (20, 50, 0, 12)):
                    y = sorted((g * w, g * 50))
                    e = sorted((g * (w + 14), g * 50))
                    o, q = rect(x0, x1, *y), rect(x0, x1, *e)
                    k.loft([(o, z), (q, z + F * h * .62), (q, z + F * h)], BANDS, ROOF)
                    less(k, -2)
            strip(k, (-50, 0), (24, 0), z + .4, 12)
            for y in (-40, 40):
                stand(k, -16, -12, y - 2, y + 2, z + 30, z + 42, SHELL)
            k.box(-17, -11, -46, 46, z + 42, z + 47.4, SHELL)
        return
    xs = lines(-48, 48, 8)
    with laid(k):
        for g in (-1, 1):
            r = random.Random(s * 5 + 3 + g)

            def to(x, v):
                w = dock(x)
                return (x, g * lerp(w, wide - .4, v / m)) if g > 0 else (x, -lerp(w, wide - .4, -v / m))

            def has(i, j):
                e = j if g > 0 else m - 1 - j
                n = high(xs[i] + 4)
                hi = min(e + 1 + (i // 2 % 2 if e else 0), n)
                return max(hi, 1)
            A = Field(xs, [q if g > 0 else q - m for q in range(m + 1)], z, has, to)

            def rule(i, j, n, t, lo, hi):
                down = n == (0 if g > 0 else 2)
                if down:
                    if t == 0:
                        return ("lit", 0, 4 if i % 2 else 3)
                    e = (i + 2 * t) % 4
                    if e < 2:
                        return ("pair" if e else "cab", 3.6 + e, light(r, .6))
                    return ("lit", 0, r.choice((1, 3))) if r.random() < .35 else None
                if n % 2 == 0:
                    e = (i * 2 + t) % 4
                    return ("pair" if t % 2 else "cab", .5, light(r)) if e == 0 else ("cab", .5, light(r, .7)) if e == 2 else None
                return ("cab", 1.8, light(r)) if (j + t) % 3 == 0 else None
            mass(k, A, lambda i, j, n, lo: BANDS if n % 2 or i % 3 else PIERS)
            rails(k, A, r, .45)
            bays(k, A, rule, r, k.by(999, 52, 0))
            crowns(k, A, r, .16, 6)
            # Stairs down the flanks, dead straight from the rim to the berth.
            for x in (-28, 4):
                w, n = dock(x), high(x) - 1
                a, b = w + .5, lerp(w, wide, n / m)
                flight(k, (x, g * a), (x, g * b), 2.4, z + .1, z + F * n + F + .1)
        # The berth: keel blocks in a row, white lines that draw the hull, shops where the shores stood.
        with kept(k):
            n = k.by(12, 8, 1)
            for g in (-1, 1):
                e = [(lerp(-50, 38, i / n), g * max(.6, dock(lerp(-50, 38, i / n)) - 1.6)) for i in range(n + 1)]
                for a, b in zip(e, e[1:]):
                    strip(k, a, b, z + .12, k.by(.4, .9, 1))
        for i in range(k.by(11, 5, 0)):
            x = -46 + 70 * i / k.by(10, 4, 1)
            stand(k, x - 1.6, x + 1.6, -1.1, 1.1, z, z + 1.7, SHELL if i % 3 == 0 else TRIM, TRIM)
            if x < 6 and i % 2 == 0:
                stall(k, x + 2, 5.2, z, 0, i), stall(k, x + 5, -5.2, z, PI, i + 3)
        # The bow: a stem of ochre plate over the last steps.
        with kept(k):
            tole(k, [(35, z), (39, z), (50.6, z + F * 11 + 3), (47, z + F * 11 + 3)], -.6, .6, SHELL, SHELL, SHELL)
        # The gantry astride, on the rims.
        h = z + F * 8
        with k.at(-6, 0, 0, PI / 2):
            for e in (-2.6, 2.6):
                girder(k, -47, 47, e, h + 9, h + 12.4, 18, SHELL, .8)
            with kept(k):
                k.box(-9, -2, -3.4, 3.4, h + 12.8, h + 15, MACHINE, SHELL)
                k.box(-8, -3, -2, 2, h - 6, h - 2.4, HULL, ROOF)
            if k.near:
                for u in (-7.6, -3.4):
                    k.box(u - .1, u + .1, -.1, .1, h - 2.4, h + 13, TRIM)
                k.box(-20, 20, -.25, .25, h + 8.2, h + 8.6, ENGINE)
        for y in (-41, 41):
            for d in (-1, 1):
                k.bar((-6 + d * 7, y, h - .1), (-6 + d * 2.6, y, h + 9), 1.4, 1.4, SHELL)
                less(k, 0, 1)


def gradin3(k, p, s):
    """The derrick: four stacks of cabins climb from the four corners of the block to one lattice mast, a cross laid aslant to the streets; the
    crane on its head reaches over all of them, and between the arms lie the yards where the next cabins wait."""
    z = 24
    seat(k, z, s + 2)
    H = ((13, 11, 10, 8, 6, 4), (12, 11, 9, 7, 5, 3), (13, 10, 8, 7, 4, 3), (11, 9, 8, 6, 5, 2))
    if k.far:
        with laid(k), kept(k):
            for a in range(4):
                with k.at(turn=PI / 4 + a * PI / 2):
                    for x0, x1, h in ((3, 20, 0), (20, 36, 2), (36, 56, 4)):
                        stand(k, x0, x1, -12, 12, z, z + F * H[a][h], BANDS if h else PLATES, ROOF)
                    with k.wall((36.2, -10), (36.2, 10)):
                        pane(k, 3, 13, z + F * H[a][3] - 2, z + F * H[a][3] - .4, .2)
            stand(k, -3, 3, -3, 3, z, 85, TRIM, SHELL)
            with k.at(0, 0, 0, .55):
                k.box(-14, 40, -1.4, 1.4, 78.4, 83.6, SHELL)
        return
    ys = [-12, -4, 4, 12]
    with laid(k):
        for a in range(4):
            r, turn = random.Random(s * 9 + 4 + a), PI / 4 + a * PI / 2
            inside = lambda c: all(max(abs(x * math.cos(turn) - y * math.sin(turn)), abs(x * math.sin(turn) + y * math.cos(turn))) < 50.4 for x, y in c)

            def has(i, j):
                if not inside(rect(12 + 8 * i, 20 + 8 * i, ys[j], ys[j + 1])):
                    return 0
                return max(1, H[a][i] - (0 if j == 1 else (i + j // 2) % 2 + 1 if i else 0))
            A = Field([12 + 8 * i for i in range(7)], ys, z, has)

            def rule(i, j, n, t, lo, hi):
                e = (i if n % 2 == 0 else j) + t
                if t == 0:
                    return ("lit", 0, 4 if e % 4 == 0 else 3) if e % 2 == 0 else None
                if e % 2 == 0:
                    return ("pair" if (e + i) % 4 < 2 else "cab", (3.8 if n == 1 and hi - lo < 4 else 2.4) - .8 * (t % 3 == 0), light(r, .55))
                v = r.random()
                return ("lit", 0, r.choice((1, 3))) if v < .26 else ("cab", .7, light(r)) if v < .7 else None
            # (A hand higher from arm to arm: where they meet, no two roofs share a plane.)
            with k.at(0, 0, .12 * a, turn):
                mass(k, A, lambda i, j, n, lo: PIERS if (i + j) % 3 == 0 else BANDS)
                rails(k, A, r, .4)
                bays(k, A, rule, r, k.by(999, 34, 0))
                crowns(k, A, r, .7, 3, lambda i, j: j != 1)
                for i in range(5):
                    lo, hi = A.top(i + 1, 1), A.top(i, 1)
                    if lo and hi > lo:
                        with kept(k):
                            flight(k, (20 + 8 * i + 6.4, 0), (20 + 8 * i + .2, 0), 2.4, z + F * lo, z + F * hi + .05)
                # From the innermost roof to the mast.
                way(k, (12.2, 0, z + F * A.top(0, 1)), (2.6, 0, z + F * A.top(0, 1)), 2.4)
        # The yards between the arms: cabins on the ground in rows and piles, rails of light, one flood.
        for a in range(4):
            r = random.Random(s + 40 + a)
            with k.at(turn=a * PI / 2):
                # (This arm of the street runs along x; the rows go down in length toward the mast.)
                for row, x in enumerate((46.6, 40.4, 34.2, 28.0, 21.8)):
                    w = x - 19.5
                    n = max(1, int(2 * w / 7.4))
                    for i in range(n):
                        y = (i - (n - 1) / 2) * 7.4
                        if row % 2 and abs(y) < 2:
                            continue
                        t = 1 + (i * 2 + row + a) % 3 if row < 3 else 1
                        for q in range(t if k.near else 1):
                            mat = PAINTS[(i * 3 + row * 5 + q * 7 + a) % 10]
                            stand(k, x - 1.6 + .3 * (q % 2), x + 1.6 + .3 * (q % 2), y - 3.3, y + 3.3, z + 3.1 * q, z + 3.1 * (q + 1 if k.near else t) - .1, mat, ROOF if mat != HULL else HULL)
                            if (i + row + q) % 2 and k.near:
                                with k.wall((x + 1.6 + .3 * (q % 2), y - 3.3), (x + 1.6 + .3 * (q % 2), y + 3.3)):
                                    pane(k, 1, 4.2, z + 3.1 * q + .8, z + 3.1 * q + 2.2, .08, LAMP)
                    with kept(k):
                        if row < 4:
                            strip(k, (x - 3.1, -w + 3), (x - 3.1, w - 3), z + .12, k.by(.3, .7, 1))
        # The mast, the crane.
        with kept(k):
            if k.near:
                lattice(k, (0, 0, z), (0, 0, 79), 5.0, 5.0, 14, SHELL, .4)
                k.box(-1.3, 1.3, -1.3, 1.3, z, 78, BANDS, TRIM)
            else:
                stand(k, -2.4, 2.4, -2.4, 2.4, z, 79, SHELL)
            with k.at(0, 0, 0, .55):
                k.box(-3.4, 3.4, -3.4, 3.4, 78.6, 80.4, TRIM, SHELL)
                if k.near:
                    lattice(k, (-15, 0, 82.4), (40, 0, 82.4), 2.6, 2.8, 17, SHELL, .28)
                else:
                    k.box(-15, 40, -1.1, 1.1, 81.2, 83.6, SHELL)
                k.box(-15.6, -10, -2.4, 2.4, 80, 84.6, MACHINE, TRIM)
                stand(k, 2.4, 6.4, -4.4, -1.6, 80.4, 83.8, HULL, ROOF)
                k.box(-.5, .5, -.5, .5, 80, 88.4, SHELL)
                k.box(27, 33, -1.8, 1.8, 63, 66.4, HULL, ROOF)
                if k.near:
                    for q in (26, 39):
                        k.bar((0, 0, 88), (q, 0, 83.6), .22, .22, TRIM)
                    k.bar((0, 0, 88), (-13, 0, 84.4), .22, .22, TRIM)
                    for u in (28, 32):
                        k.box(u - .1, u + .1, -.1, .1, 66.4, 81.4, TRIM)
                    k.box(-9, 26, -.2, .2, 80.4, 80.8, ENGINE)


def gradin4(k, p, s):
    """The three bridges: lengths of ochre truss filled with cabins, each a stair higher than the last, so that the roof of one is the street
    of the next; at one end they lie on stacked cabins that climb in steps, at the other on raking legs. Under them, the market of boxes."""
    z = 24
    seat(k, z, s + 3)
    B = ((-41, 3, 1), (-7, 6, -1), (27, 9, 1))  # (y of its side, its first storey, the end that is built up)
    if k.far:
        with laid(k), kept(k):
            for y, lo, g in B:
                k.box(-50, 50, y, y + 14, z + F * lo, z + F * (lo + 3) + 2.4, BANDS, ROOF)
                stand(k, *sorted((g * 32, g * 49)), y, y + 14, z, z + F * lo, PLATES, DECK)
                stand(k, *sorted((g * -32, g * -36)), y + 1, y + 13, z, z + F * lo, SHELL)
                with k.wall((-46, y), (46, y)):
                    pane(k, 8, 60, z + F * lo + 5, z + F * lo + 6.6, .2)
            for y in (-17, 17):
                strip(k, (-46, y), (46, y), z + .4, 3)
        return
    xs = lines(-48, 48, 8)
    with laid(k):
        for b, (y0, lo_, g) in enumerate(B):
            r = random.Random(s * 11 + 6 + b)

            def has(i, j):
                e = i if g < 0 else 11 - i  # (from the end that is built up)
                out = [(lo_, lo_ + 3 - ((i * 2 + j) % 5 < 2))]
                if j in (0, 3):
                    out = []
                    # The steps that lean on it, outside.
                    h = lo_ - 1 - e if j == 0 else lo_ - 2 - e
                    return max(0, h) if b else 0
                if e < 2:
                    return [(0, lo_), out[0]]
                h = lo_ - (e - 1) * (2 if b else 1)
                return [(0, h), out[0]] if h > 0 else out
            A = Field(xs, [y0 - 6, y0, y0 + 7, y0 + 14, y0 + 20], z, has)

            def rule(i, j, n, t, lo, hi):
                e = (i if n % 2 == 0 else j) + t
                if t >= lo_:
                    if n % 2:
                        return ("cab", 1.6, light(r, .6))
                    return ("pair" if e % 2 else "cab", (.6, 2.3, 1.4)[(i + 2 * t) % 3], light(r, .55)) if (i + 2 * t) % 6 != 5 else ("lit", 0, 3)
                if t == 0 and e % 2:
                    return ("lit", 0, 3)
                return ("pair" if e % 4 < 2 else "cab", 2.0 if t == lo else 1.3, light(r, .5)) if e % 2 == 0 else ("lit", 0, 1) if r.random() < .4 else None
            mass(k, A, lambda i, j, n, lo: BANDS if (i + n) % 3 else PIERS, under=TRIM)
            rails(k, A, r, .4)
            bays(k, A, rule, r, k.by(999, 46, 0))
            crowns(k, A, r, .5, lo_ + 2)
            # The truss outside the cabins, the legs under its free end, lamps along its belly.
            for y in (y0 - 2.6, y0 + 16.6):
                girder(k, -50, 50, y, z + F * lo_ - .4, z + F * (lo_ + 3) + .6, 12)
            for x in (-34, -8) if g > 0 else (34, 8):
                leg(k, x, y0 - 2.6, y0 + 16.6, z, z + F * lo_ - .7, 3.4 + lo_ * .3)
            with kept(k):
                for y in (y0 + 2.5, y0 + 11.5):
                    raw(k, [(-30, y - .2, z + F * lo_ - .12), (30, y - .2, z + F * lo_ - .12), (30, y + .2, z + F * lo_ - .12), (-30, y + .2, z + F * lo_ - .12)], [((3, 2, 1, 0), ENGINE)])
        # From the roof of one to the floor of the next: gangways.
        for y, h, X in ((-27, 6, (-28, 4, 36)), (7, 9, (-36, -4, 28))):
            for x in X:
                way(k, (x, y, z + F * h), (x, y + 20, z + F * h), 2.6)
        # The market: rows of boxes, white lanes.
        i = 0
        for y in (-22, -14, 12, 21, -34, 34, 0):
            for x in range(-42, 43, k.by(7, 14, 99)):
                i += 1
                under = y in (-34, 34, 0)
                if (i * 7) % 5 == 0 or under and (abs(x) > 24 or i % 2):
                    continue
                stall(k, x, y, z, 0 if i % 2 else PI, i * 3)
        with kept(k):
            for y in (-18, 16.5):
                strip(k, (-50, y), (50, y), z + .12, k.by(.4, .9, 1))
            for x in (-20, 20):
                strip(k, (x, -50), (x, 50), z + .13, k.by(.3, .8, 1))
        for x, y, t in ((46.5, -20, 60), (-46.5, 17, 72)):
            stack(k, x, y, z, 1.7, t - z)


def gradin5(k, p, s):
    """The launch: five slips side by side, a slope of cabins from the street up to a row of prows that lean twenty metres out over the ground
    behind; the plates between them are hulls set on edge, and under the overhang, in the light of the floods, hang more cabins."""
    z = 24
    seat(k, z, s + 4)
    I0, T, D = (2, 4, 1, 3, 2), (13, 11, 12, 10, 13), 7
    if k.far:
        with laid(k), kept(k):
            for g in range(5):
                y0, n, x = -50 + 20 * g, T[g] + 1, -50 + 4 * I0[g]
                e = x + 4 * n
                q = [(x, z), (x + 30, z), (50, z + F * (n - 4)), (50, z + F * n), (e - 6, z + F * n), (e - 6, z + F * n * .68), (x + 2.4 * n, z + F * n * .68), (x + 2.4 * n, z + F * n * .34), (x + 1.2 * n, z + F * n * .34), (x + 1.2 * n, z + F * .5), (x, z + F * .5)]
                tole(k, q, y0, y0 + 20, PLATES if g % 2 else STONE, BANDS, DECK)
                with k.wall((x + 2.4 * n - .1, y0 + 20), (x + 2.4 * n - .1, y0)):
                    pane(k, 3, 13, z + F * n * .34 + 1, z + F * n * .34 + 2.8, .1)
        return
    xs, ys = lines(-50, 50, 4), lines(-50, 50, 10)
    with laid(k):
        r = random.Random(s * 13 + 8)

        def has(i, j):
            g = j // 2
            e, n = i - I0[g], T[g]
            if e < 0:
                return 0
            hi = min(e + 1 + (j % 2 if e % 4 == 1 else 0), n)
            if e >= n and i < 23:
                # On the flat of the head, rows of homes again, one and two storeys, lanes between.
                hi += (2 if (j + e // 3) % 2 else 1, 1, 0)[(e - n) % 3]
            if i > 22:
                hi = min(hi, n - (i - 22))
            lo = max(0, e - D)
            return [(lo, hi)] if hi > lo else []
        A = Field(xs, ys, z, has)

        def rule(i, j, n, t, lo, hi):
            if n == 3:
                if t == 0:
                    return ("lit", 0, 4 if j % 3 == 0 else 3)
                e = (j + 2 * t) % 5
                if e in (0, 1):
                    return ("pair" if e else "cab", 4.8 if e else 3.2, light(r, .55))
                return ("lit", 0, r.choice((1, 3))) if r.random() < .36 else None
            if n == 1 and lo >= T[j // 2]:
                return ("lit", 0, 3) if (j + t) % 2 else ("cab", 1.2, light(r, .6))
            if n == 1:
                e = (j + t) % 3
                return ("pair" if e else "cab", 2.6 if i < 24 else .5, light(r, .6)) if e < 2 else ("lit", 0, 3)
            return ("cab", .8, light(r)) if (i + t) % 4 == 0 else None
        mass(k, A, lambda i, j, n, lo: BANDS if n in (1, 3) else PLATES, under=TRIM)
        rails(k, A, r, .45)
        bays(k, A, rule, r, k.by(999, 96, 0), 10.5)
        crowns(k, A, r, .22, 11)
        # The plates on edge, from the street to the prow.
        for g in range(6):
            q = [e for e in (g - 1, g) if 0 <= e < 5]
            i0, n = min(I0[e] for e in q), max(T[e] for e in q)
            y = -50 + 20 * g + (.5 if g == 0 else -.5 if g == 5 else 0)
            a, top = -50 + 4 * i0, z + F * n + 1.8
            prof = [(a - .6, z), (a + 26, z), (47, z + F * n - 22), (51.6, top - 7), (50, top), (a + 4 * n - 4, top), (a - .6, z + 5)]
            with kept(k):
                tole(k, prof, y - .45, y + .45, STONE if g % 2 else PLATES, STONE, STONE)
            if g in (0, 5):
                gable(k, prof, y + (.45 if g else -.45), 1 if g else -1, z, n, r, .9)
            if k.near:
                for u, v in (((50, top), (51.6, top - 7)), ((51.6, top - 7), (47.6, z + F * n - 20))):
                    k.bar((u[0], y, u[1]), (v[0], y, v[1]), 1.5, .5, SHELL)
                with k.wall((a - .6, y + .45), (a - .6, y - .45)):
                    pane(k, .1, .8, z + .5, z + 4.6, .06, ENGINE)
        # What holds the prows: raking lattices, floods on the ground, piles of boxes in the shade.
        for g in range(5):
            y, n, a = -40 + 20 * g, T[g], -50 + 4 * I0[g]
            x = a + 4 * (D + 1) + 3
            for e in (-5, 5) if k.near else (0,):
                p0, p1 = (x + 9, y + e, z), (x + 21, y + e, min(z + 19, z + F * (n - 3)))
                if k.near:
                    k.bar(p0, p1, 1.2, 1.2, SHELL)
                    less(k, 0, 1)
                else:
                    k.bar(p0, p1, 1.6, 1.6, SHELL)
                    less(k, 0, 1)
            with kept(k):
                for i in range(k.by(4, 1, 0)):
                    stall(k, 46.7 - 4.2 * (i % 2), y - 3 + 6 * (i // 2), z, PI / 2, i * 3 + g)
            with kept(k):
                strip(k, (38, y - 9), (38, y + 9), z + .12, k.by(.4, .9, 1))


def gradin6(k, p, s):
    """The weave: long boxes three by three, laid now one way, now the other, like the straw of a mat; in each square they climb by a storey, on
    every roof a door, a ladder, a tank; lanes of white light between every four squares."""
    z, w, lane = 24, 11.0, 4.0
    seat(k, z, s + 5)
    X = [-49.0 + (2 * w + lane) * a + w * b for a in range(4) for b in range(2)]
    r = random.Random(s * 17 + 9)
    base = [[2 + (i * 3 + j * 5 + (i * j) % 3 + (i // 2 + j // 2) % 2 * 2) % 4 for j in range(8)] for i in range(8)]
    if k.far:
        with laid(k), kept(k):
            for a in range(4):
                for b in range(4):
                    x, y, h = X[2 * a], X[2 * b], max(base[2 * a + i][2 * b + j] for i in (0, 1) for j in (0, 1)) + 2
                    stand(k, x, x + 2 * w, y, y + 2 * w, z, z + F * h, BANDS, (DECK, ROOF)[(a + b) % 2])
            for a in range(3):
                e = X[2 * a + 1] + w + lane / 2
                strip(k, (e, -49), (e, 49), z + .5, 2), strip(k, (-49, e), (49, e), z + .6, 2)
            stand(k, X[3], X[3] + w, X[4], X[4] + w, z + 12, z + 30.5, BANDS, ROOF)
            stand(k, X[6], X[6] + w, X[1], X[1] + w, z + 12, z + 30, BANDS, ROOF)
        return
    with laid(k):
        for i in range(8):
            for j in range(8):
                x, y, b = X[i], X[j], base[i][j]
                turn = (i + j) % 2
                up = (i // 2 + j) % 2  # (which way it climbs)
                if (i, j) in ((3, 2), (4, 5)):
                    # Two squares left open: a court with its flood.
                    with kept(k):
                        c = (x + w / 2, y + w / 2)
                        for q in range(4):
                            with k.at(*c, 0, q * PI / 2):
                                strip(k, (-4.4, -4.4), (4.4, -4.4), z + .12, k.by(.3, .8, 1))
                    flood(k, *c, z, 9)
                    if k.near:
                        for q in range(3):
                            stall(k, c[0] - 2.4 + 5 * (q == 1), c[1] - 3 + 3.2 * q, z, 0, q + i)
                    continue
                with k.at(x + w / 2, y + w / 2, 0, PI / 2 * turn):
                    for c in range(3):
                        h = b + (c if up else 2 - c)
                        y0 = -w / 2 + w / 3 * c
                        y1 = y0 + w / 3
                        for t in range(h) if k.near else (0,):
                            # (Each box slid a little on the one under it; the lowest storeys hidden by their neighbours are one.)
                            d = .5 * ((c * 2 + t * 3 + i) % 3 - 1) if t else 0
                            mat = PAINTS[(i * 7 + j * 3 + c * 5 + t * 3) % 10]
                            a0, a1 = (-w / 2 + .15 + d, w / 2 - .15 + d)
                            last = t == h - 1
                            top = z + F * (t + 1) - (.12 if not last else 0) if k.near else z + F * h
                            k.box(a0, a1, y0 + .1, y1 - .1, z + F * t - .05, top, mat if k.near else (BANDS, mat)[(i + j + c) % 2], (ROOF, DECK, ROOF, HULL)[(i + j + c) % 4] if last or not k.near else TRIM)
                            f = k.heaps[k.into][-1].f
                            if k.near:
                                # Its long sides are seen only over its lower neighbour.
                                if c == 1 and t < h - 1:
                                    less(k, 0, 1, 2 if up else 4)
                                else:
                                    less(k, 0, *((1,) if not last else ()))
                            else:
                                less(k, 0)
                            for g in (-1, 1):
                                on = r.random()
                                if on < k.by(.5, .5, 0):
                                    with k.wall((a1, y0 + .1), (a1, y1 - .1)) if g > 0 else k.wall((a0, y1 - .1), (a0, y0 + .1)):
                                        l = w / 3 - .2
                                        q = t if k.near else r.randrange(h)
                                        if k.near:
                                            pane(k, .35, l - .35, z + F * q + .5, z + F * q + 3.4, .05, TRIM)
                                        pane(k, .6, l - .6, z + F * q + 1.1, z + F * q + 2.9, .1 if k.near else .2, ENGINE if on < .05 else LAMP if on < .20 or not k.near and on < .5 else BANDS)
                            if k.near and (last or c == (2 if up else 0)) and r.random() < .75:
                                # The long side over the terrace: a door, windows, alight or not.
                                s_ = (y0 + .1, y1 - .1)[1 if not up else 0]
                                g = 1 if not up else -1
                                with k.wall((a0, s_), (a1, s_)) if g < 0 else k.wall((a1, s_), (a0, s_)):
                                    u = r.choice((.8, 3.6, 6.2))
                                    pane(k, u, u + 3.6, z + F * t + .9, z + F * t + 2.9, .06, LAMP if r.random() < .35 else BANDS)
                        if k.near:
                            # On its roof: a rail along the open side, what a house needs.
                            t = z + F * h
                            s_ = y1 - .2 if not up else y0 + .2
                            k.box(a0, a1, s_ - .08, s_ + .08, t - .05, t + 1.0, SHELL if (i + j + c) % 3 == 0 else TRIM)
                            less(k, 0)
                            q = (i * 5 + j * 2 + c) % 6
                            m = (y0 + y1) / 2
                            if q < 2:
                                stand(k, -3.6 + 4 * q, -1.4 + 4 * q, m - .8, m + .8, t, t + 1.4 + .6 * q, MACHINE, TRIM)
                            elif q == 2:
                                k.lathe([(1.1, t), (1.1, t + 2.6)], 8, STONE, (2.6, m), top=TRIM, flags=(1,))
                                less(k, -2)
                            elif q == 3:
                                k.lathe([(.4, t), (.32, t + 3.8)], 6, TRIM, (-3.4, m), top=LAMP, flags=(1,))
                                less(k, -2)
        with kept(k):
            for a in range(3):
                e = X[2 * a + 1] + w + lane / 2
                strip(k, (e, -50), (e, 50), z + .12, k.by(.35, .8, 1))
                strip(k, (-50, e), (50, e), z + .13, k.by(.35, .8, 1))
        # Gangways over the lanes, from roof to roof.
        for i, j, turn in ((1, 1, 0), (3, 4, 0), (5, 6, 0), (1, 5, 0), (5, 2, 0), (2, 1, 1), (6, 3, 1), (0, 5, 1), (5, 1, 1), (3, 5, 1)):
            h = z + F * 3
            if turn:
                x = X[i] + w / 2
                way(k, (x, X[j] + w - 1, h), (x, X[j + 1] + 1, h), 2.0)
            else:
                y = X[j] + w / 2
                way(k, (X[i] + w - 1, y, h), (X[i + 1] + 1, y, h), 2.0)
