"""Style "neon": homes in steps made of cells, on the roofs of the megablocks (sortes.py: gradin1 to gradin6). Painted capsules
plugged side by side and one over the other, drawn in and out by one rule to a wall; where one is missing a loggia is alight; the roof
of each is the terrace of the next, with a lip of neon. Between them pylons with signs nobody reads, wet streets, stalls, pipes.

A block is a chart of heights in storeys (`Chart`): each side of it that shows is a wall of cells (`relief`), one mesh for few
triangles; the same chart, coarser, serves the middle and far meshes."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, WATER, lerp, rect, ring, square
from recettes_neon import ACID, CYAN, LETTERS, MAG, RED, SCREEN, SHEET, STALL, TUBE, blade, board, coded, laid, lanterns, less, stand
from recettes_neon_blocs import coolers, foot, plant, shops, slats, tanks
from recettes_acier import kept

F = 4.0   # a storey (that of the windows in the matters: a floor stands at a multiple of it)
WAY = ((0, -1), (1, 0), (0, 1), (-1, 0))
PAINT = (SHELL, HULL, PLATES, MACHINE)


# ---- Words ----

# (generer.py knows that a block has to be made again by the functions it calls, by name; not by the classes: who changes one of
# these two should use --force.)

class Mesh:
    """Faces by the hundred as one thing, in the frame one is in; open where nobody looks."""

    def __init__(self):
        self.v, self.f = [], []

    def q(self, p, mat, flag=0, uv=None):
        n = len(self.v)
        self.v += p
        self.f.append((tuple(range(n, n + len(p))), mat, flag, uv))

    def sign(self, p, what, which, cells):
        self.q(p, ENGINE, 1, coded(what * 17 + which, [(0, 0), (cells[0], 0), cells, (0, cells[1])]))

    # In the frame of a wall (x along it, y up, z out): a face to the front, one across, one level.
    def front(self, x0, x1, y0, y1, d, mat):
        self.q([(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)], mat)

    def glow(self, x0, x1, y0, y1, d, what, which):
        self.sign([(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)], what, which, (1, 1) if what == TUBE else (x1 - x0, y1 - y0))

    def across(self, x, y0, y1, d0, d1, mat):
        """At x, from the depth d0 on its left to d1 on its right: it looks to the lower of them."""
        a, b = min(d0, d1), max(d0, d1)
        p = [(x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b)]
        self.q(p if d0 > d1 else p[::-1], mat)

    def level(self, x0, x1, y, d0, d1, up, mat):
        a, b = min(d0, d1), max(d0, d1)
        p = [(x0, y, a), (x0, y, b), (x1, y, b), (x1, y, a)]
        self.q(p if up else p[::-1], mat)

    def flat(self, x0, x1, y0, y1, z, mat):
        """On a plan: a face that looks up."""
        self.q([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], mat)

    def lay(self, k, rank=3):
        """rank: what stays when room is short, the highest first; none (0): by its size, as all the rest."""
        if self.f:
            k.put(self.v, self.f)
            x = k.heaps[k.into][-1]
            x.f = self.f
            x.hi = [a + 900.0 * rank for a in x.hi]


def window(m, r, x0, x1, y0, y1, d, lit=.36):
    """A great pane: a room one sees into, a lamp behind a blind, or dark glass."""
    e = r.random() / lit
    if e < .62:
        m.glow(x0, x1, y0, y1, d, STALL, r.randrange(17))
    elif e < .92:
        m.front(x0, x1, y0, y1, d, LAMP)
    elif e < 1:
        m.glow(x0, x1, y0, y1, d, TUBE, r.choice((CYAN, MAG)))
    else:
        m.front(x0, x1, y0, y1, d, WATER)


def rule(kind, r):
    """How the cells of a wall are drawn out: one order from its foot to its head."""
    gone = {(r.randrange(9), r.randrange(14)) for _ in range(12)}

    def out(i, l, n, within):
        if (i % 9, l) in gone and within:
            return -1.5
        a = {0: (i + l) % 2, 1: l // 2 % 2, 2: i % 2, 3: (i + 2 * l) % 3 == 0, 4: (i // 2 + l) % 2}[kind]
        return (1.5 if r.random() < .8 else 2.2) if a else 0.0
    return out


def relief(k, r, a, b, lo, hi, n, z, kind, tone, shop=False, hue=None, lit=.36, rail=True, things=True, off=0):
    """A wall of cells from a to b (left to right from outside), n of them wide, from the storey lo to hi. tone: the matter of
    what is in line, two paints. hue: the neon along its lip; off: where its order begins, when it is one of several in a line."""
    l = math.dist(a, b)
    if hi <= lo or l < .5:
        return
    w, Z = l / n, lambda s: z + F * s
    wall, p0, p1 = tone
    m = Mesh()
    with k.wall(a, b):
        if not k.near:
            m.front(0, l, Z(lo), Z(hi), 0, wall)
            m.lay(k, 5)
            if hue is not None:
                m = Mesh()
                # (One strip on the slant: seen from the street and from the air.)
                y, e = Z(hi) + .15, k.by(0, .42, 1.2)
                m.sign([(0, y - e, .1 + e), (l, y - e, .1 + e), (l, y, -.1), (0, y, -.1)], TUBE, hue, (1, 1))
                m.lay(k, 3)
            if k.far:
                return
            if shop:
                m = Mesh()
                m.glow(.4, l - .4, z + .2, z + 3.4, .15, STALL, r.randrange(17))
                m.lay(k, 2)
            for s in range(lo + shop, hi):
                for i in range(0, n, 2):
                    m, e, x = Mesh(), r.random(), i * w
                    x1 = min(x + w * (2 if r.random() < .5 else 1), l)
                    if e < .15:
                        d = 1.6
                        m.front(x, x1, Z(s), Z(s + 1), d, r.choice((BANDS, p0)))
                        m.across(x, Z(s), Z(s + 1), 0, d, p0)
                        m.across(x1, Z(s), Z(s + 1), d, 0, p0)
                        m.level(x, x1, Z(s + 1), 0, d, True, p1)
                    if .09 < e < .27:
                        window(m, r, x + .9, x + .9 + min(3.4, x1 - x - 1.4), Z(s) + .9, Z(s) + 2.9, 1.75 if e < .15 else .2, 1)
                    m.lay(k, 1)
            return
        out, d = rule(kind, r), {}
        for i in range(n):
            for s in range(lo, hi):
                d[i, s] = 0.0 if shop and s == 0 else out(i + off, s, n, 0 < i < n - 1)
        for (i, s), e in d.items():
            x0, x1, y0, y1 = i * w, i * w + w, Z(s), Z(s + 1)
            p = p0 if (i * 7 + s * 5 + n) % 3 else p1
            if e < 0:
                # One is missing: its place is a loggia, somebody's lamp on the wall behind, a rail.
                m.front(x0, x1, y0, y1, e, TRIM)
                m.glow(x0 + .3, x1 - .3, y0 + .3, y1 - .6, e + .08, STALL, r.randrange(17))
                m.front(x0, x1, y0, y0 + 1.0, -.1, p0)
            elif shop and s == 0:
                # The street: a stall open to it, its sheet, its name.
                m.front(x0, x1, y0, y1, e, TRIM)
                m.glow(x0 + .25, x1 - .25, y0 + .1, y0 + 3.0, e + .08, STALL, r.randrange(17))
                g, o, u = r.uniform(.3, .6), r.uniform(1.1, 1.8), Mesh()
                v = [(x0 + .15, y0 + 3.2 - g, o), (x1 - .15, y0 + 3.2 - g, o), (x1 - .15, y0 + 3.2, .05), (x0 + .15, y0 + 3.2, .05)]
                u.q(v, r.choice((SHELL, HULL, PLATES)))
                u.q(v[::-1], TRIM)
                u.lay(k, 1)
                if r.random() < .6:
                    m.sign([(x0 + .7, y0 + 3.15, .5), (x1 - .7, y0 + 3.15, .5), (x1 - .7, y0 + 3.95, .5), (x0 + .7, y0 + 3.95, .5)], LETTERS, r.choice((MAG, CYAN, ACID, RED)), (5, 1))
            else:
                c = r.random()
                if e > .5 and c < .62:
                    # A capsule of painted sheet, one great window.
                    m.front(x0, x1, y0, y1, e, p)
                    u = r.choice((.7, 1.1, 1.6))
                    window(m, r, x0 + u, x1 - r.choice((.7, 1.1)), y0 + 1.0, y1 - .8, e + .07, lit)
                else:
                    m.front(x0, x1, y0, y1, e, BANDS if c < .8 and e > .5 else wall)
                    if e < .5 and r.random() < lit * .5:
                        window(m, r, x0 + 1.2, x0 + 1.2 + r.choice((1.6, 2.4)), y0 + .9, y1 - 1.1, .1, 1)
            for side, j in ((0, i - 1), (1, i + 1)):
                g = d.get((j, s))
                if side and g is not None:
                    if g != e:
                        m.across(x1, y0, y1, e, g, p)
                elif g is None and e:
                    m.across(x1 if side else x0, y0, y1, *((e, 0) if side else (0, e)), p)
            g = d.get((i, s + 1), 0.0)
            if g != e:
                m.level(x0, x1, y1, e, g, e > g, (p1 if p == p0 else ROOF) if e > g else TRIM)
            if s == lo and e and (e < 0 or lo == 0):
                m.level(x0, x1, y0, 0, e, e < 0, DECK if e < 0 else TRIM)
        if rail:
            y = Z(hi)
            m.front(0, l, y - .25, y + 1.0, .07, p1)
            if hue is None:
                m.level(0, l, y + 1.0, -.22, .07, True, TRIM)
            else:
                m.sign([(0, y + 1.0, .07), (l, y + 1.0, .07), (l, y + 1.0, -.22), (0, y + 1.0, -.22)], TUBE, hue, (1, 1))
            m.q([(l, y, -.22), (0, y, -.22), (0, y + 1.0, -.22), (l, y + 1.0, -.22)], p1)
            if hue is not None:
                m.glow(0, l, y - .22, y + .08, .16, TUBE, hue)
            if r.random() < .55:
                # What one sees of it from up the slope.
                v = r.uniform(0, .4) * l
                x = v + r.uniform(.35, .6) * l
                m.sign([(x, y + .55, -.3), (v, y + .55, -.3), (v, y + .8, -.3), (x, y + .8, -.3)], TUBE, hue if hue is not None else r.choice((CYAN, MAG)), (1, 1))
        m.lay(k)
        if lo and things:
            for i in range(n):
                e, c = d[i, lo], r.random()
                y = Z(lo)
                if e < 1 and c < .34:
                    # A sheet stretched over the terrace.
                    o, h = Mesh(), r.uniform(.3, .7)
                    x0, x1, t = i * w + .2, i * w + w - .2, r.uniform(2.6, 3.6)
                    p = [(x0, y + 3.1 - h, t), (x1, y + 3.1 - h, t), (x1, y + 3.1, .05), (x0, y + 3.1, .05)]
                    o.q(p, r.choice((SHELL, HULL, SHELL, PLATES)))
                    o.q(p[::-1], TRIM)
                    o.lay(k)
                elif c < .5:
                    x = i * w + r.uniform(.5, w - 2.2)
                    k.box(x, x + r.uniform(1.1, 1.8), y - .05, y + r.uniform(.8, 1.5), max(e, 0) + .1, max(e, 0) + 1.2, r.choice((MACHINE, SHELL, HULL)))
                    less(k, 0)


class Chart:
    """Heights in storeys over a grid of lines xs, ys; who lives where (house), for the paint."""

    def __init__(self, xs, ys):
        self.x, self.y, self.n, self.m = xs, ys, len(xs) - 1, len(ys) - 1
        self.h = {(i, j): 0 for i in range(self.n) for j in range(self.m)}
        self.house = {q: 0 for q in self.h}

    def at(self, i, j):
        return self.h.get((i, j), 0)

    def mid(self, i, j):
        return (self.x[i] + self.x[i + 1]) / 2, (self.y[j] + self.y[j + 1]) / 2

    def tops(self):
        """Rectangles of one height and one house: (i0, i1, j0, j1, h, house)."""
        done = set()
        for j in range(self.m):
            for i in range(self.n):
                if (i, j) in done or not self.h[i, j]:
                    continue
                e = (self.h[i, j], self.house[i, j])
                ok = lambda a, b: (a, b) in self.h and (a, b) not in done and (self.h[a, b], self.house[a, b]) == e
                i1 = i + 1
                while ok(i1, j):
                    i1 += 1
                j1 = j + 1
                while all(ok(a, j1) for a in range(i, i1)):
                    j1 += 1
                done |= {(a, b) for a in range(i, i1) for b in range(j, j1)}
                yield i, i1, j, j1, *e

    def walls(self):
        """The sides that show, in lengths: (side, a, b, lo, hi, cells, house, first cell)."""
        for s, (dx, dy) in enumerate(WAY):
            along = range(self.n) if s % 2 == 0 else range(self.m)
            for line in range(self.m if s % 2 == 0 else self.n):
                run = None
                for t in (*(along if s < 2 else reversed(along)), None):
                    q = None if t is None else (t, line) if s % 2 == 0 else (line, t)
                    e = q and (self.at(q[0] + dx, q[1] + dy), self.h[q], self.house[q])
                    if run and (e != run[0]):
                        yield self.wall(s, *run)
                        run = None
                    if e and e[1] > e[0]:
                        run = (run or (e, []))
                        run[1].append(q)

    def wall(self, s, e, cells):
        (i, j), (u, v) = cells[0], cells[-1]
        X, Y = self.x, self.y
        a, b = {0: ((X[i], Y[j]), (X[u + 1], Y[j])), 1: ((X[i + 1], Y[j]), (X[i + 1], Y[v + 1])), 2: ((X[i + 1], Y[j + 1]), (X[u], Y[j + 1])), 3: ((X[i], Y[j + 1]), (X[i], Y[v]))}[s]
        return s, a, b, e[0], e[1], len(cells), e[2], cells[0]

    def coarse(self, a, b):
        """The same in greater squares."""
        c = Chart(self.x[::a] + ([] if self.n % a == 0 else [self.x[-1]]), self.y[::b] + ([] if self.m % b == 0 else [self.y[-1]]))
        for i, j in c.h:
            g = [self.h[u, v] for u in range(i * a, min(i * a + a, self.n)) for v in range(j * b, min(j * b + b, self.m))]
            c.h[i, j] = round(sum(g) / len(g) + .35) if 2 * sum(q > 0 for q in g) >= len(g) else 0
        return c


def homes(k, plan, r, z, tones, hues, share=.6, kinds=(0, 1, 2, 3, 4), shop=(), lit=.36, roof=ROOF, squares=((3, 3),), least=0, lip=None, court=None):
    """All the homes of a chart. hues: the neon of its lips, one to a level and a side, for `share` of them; shop: the sides whose ground
    floor is shops; squares: how coarse from afar (the first that is cheap enough); lip(side, storey, house, cells): the neon of
    a lip, or None, where the block has an order of its own for it; court(side, cell): the same by the place of its first cell."""
    if k.far:
        for q in squares:
            c = plan.coarse(*q)
            w, t = list(c.walls()), list(c.tops())
            if 2 * (len(w) + len(t)) <= 130:
                break
    else:
        c = plan
        w, t = list(c.walls()), list(c.tops())
    line, m = {}, Mesh()
    for i0, i1, j0, j1, h, own in t:
        m.flat(c.x[i0], c.x[i1], c.y[j0], c.y[j1], z + F * h, (roof, roof, PLATES)[own % 3] if not k.far else roof)
    m.lay(k, 6)
    longest = sorted((q for q in w if q[4] >= least), key=lambda q: -math.dist(q[1], q[2]))[:18] if k.far else ()
    for q in w:
        s, a, b, lo, hi, n, own, first = q
        if (s, hi) not in line:
            line[s, hi] = hues[(hi // 2 + s) % len(hues)] if r.random() < share else None
        if k.far and (lip or court):
            hue = hues[(hi // 3) % 2]
        else:
            hue = court(s, first) if court else lip(s, hi, own, n) if lip else line[s, hi] if hi >= least else None
        relief(k, r, a, b, lo, hi, n, z, kinds[(own + s) % len(kinds)], tones[own % len(tones)], lo == 0 and s in shop, (hue if q in longest else None) if k.far else hue, lit, off=first[s % 2])


def raised(k, n, rank):
    """The last n solids go before others when room is short."""
    for q in k.heaps[k.into][-n:] if n else ():
        q.hi = [a + 900.0 * rank for a in q.hi]


def thing(k, kind, x, y, w, d, z, n, hue):
    """What stands on a roof, the same (and as high) from near and from further off."""
    was = len(k.heaps[k.into])
    with k.at(x, y):
        kind(k, w, d, z, random.Random(n * 31 + 7), hue)
    if not k.near:
        raised(k, len(k.heaps[k.into]) - was, 5)


def marquee(k, w, d, z, r, hue):
    """A name in letters of light on a frame, for whoever comes from the air."""
    turn = PI / 2 if d > w else 0.0
    l = max(w, d) - 1
    with k.at(turn=turn), k.wall((-l / 2, 0), (l / 2, 0)):
        board(k, (0, z + 1.2, 0), (l, 0, 0), (0, 3.0, 0), LETTERS, hue, (max(3, round(l / 3)), 1), .3, True)
        if k.near:
            for u in (.15, .5, .85):
                k.box(l * u - .15, l * u + .15, z, z + 4.3, -.6, -.32, TRIM)
                less(k, 0)


def crowned(k, c, r, z, hues, kinds, share=.6, least=3):
    """What stands on the highest roofs: one thing to a roof, each in its order."""
    if k.far:
        # (The things on the highest, as a box at each end.)
        T = [(z + F * h, c.x[i0] + 3, c.y[j0] + 3) for i0, i1, j0, j1, h, _ in c.tops()]
        T = [q for q in T if q[0] > max(T)[0] - 4.2]
        for a in {max(T, key=lambda q: e * q[1] + f * q[2]) for e, f in ((1, 1), (-1, 1), (1, -1), (-1, -1))}:
            stand(k, a[1] - 2, a[1] + 2, a[2] - 2, a[2] + 2, a[0] - 12, max(T)[0] + 6.4, MACHINE, TRIM)
            raised(k, 1, 4)
        return
    n = 0
    for i0, i1, j0, j1, h, own in c.tops():
        if any(c.at(i, j) > h for i in range(i0 - 1, i1 + 1) for j in range(j0 - 1, j1 + 1)) or h < least or random.Random(i0 * 17 + j0).random() > share:
            continue
        x0, x1, y0, y1 = c.x[i0], c.x[i1], c.y[j0], c.y[j1]
        w, d = min(x1 - x0, 14) - 1.6, min(y1 - y0, 14) - 1.6
        thing(k, kinds[n % len(kinds)], (x0 + x1) / 2, (y0 + y1) / 2, w, d, z + F * h, n, hues[n % 2])
        n += 1


def pylon(k, x, y, w, z0, z1, hue, r, signs=()):
    """What all is hung on: a shaft, its ribs and collars, a line of light on each side, a head with a lamp. signs: (side, from, to, how
    wide, which) hung out from it."""
    stand(k, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0 - 16 * k.far, z1 + 2.4 * k.far, PLATES, ROOF)
    raised(k, 1, 6)
    if k.far:
        return
    stand(k, x - w * .28, x + w * .28, y - w * .28, y + w * .28, z1, z1 + 1.9, MACHINE, TRIM)
    raised(k, 1, 5)
    with kept(k):
        c, t = rect(x - w / 2, x + w / 2, y - w / 2, y + w / 2), k.by(.16, .3, .7)
        m = Mesh()
        for a in range(4):
            with k.wall(c[a], c[(a + 1) % 4]):
                m = Mesh()
                m.glow(w / 2 - t, w / 2 + t, z0 + 2, z1 - 1.5, .3, TUBE, hue)
                m.lay(k)
                if k.near:
                    for u in (w * .24, w * .76):
                        k.box(u - .22, u + .22, z0, z1 - .6, -.05, .55, TRIM)
                        less(k, 0, 2)
        for a, lo, hi, wide, which in signs if not k.far else ():
            with k.wall(c[a], c[(a + 1) % 4]):
                blade(k, w / 2, lo, hi, .5, wide, which, .4)
        if k.near:
            s = z0 + 8
            while s < z1 - 4:
                k.box(x - w / 2 - .7, x + w / 2 + .7, y - w / 2 - .7, y + w / 2 + .7, s, s + .8, TRIM)
                s += 12
        if not k.far:
            k.box(x - w / 2 - .5, x + w / 2 + .5, y - w / 2 - .5, y + w / 2 + .5, z1 - .1, z1 + .5, TRIM)
            stand(k, x - .3, x + .3, y - .3, y + .3, z1 + 1.9, z1 + 2.5, LAMP)


def bar(k, r, q, lo, hi, z, nx, ny, tones, hue, kinds=(0, 0), under=None, sides=(0, 1, 2, 3)):
    """A bridge of cells: q its plan, from the storey lo to hi; a ribbed belly with lines of light."""
    c = rect(*q)
    m = Mesh()
    m.flat(*q, z + F * hi, ROOF)
    m.q([(q[0], q[3], z + F * lo), (q[1], q[3], z + F * lo), (q[1], q[2], z + F * lo), (q[0], q[2], z + F * lo)], TRIM)
    if under is not None and not k.far:
        v = q[1] - q[0] > q[3] - q[2]
        for f in (.22, .78):
            t, y = k.by(.2, .4, .8), z + F * lo - .1
            p = (q[0] + 1, q[1] - 1, lerp(q[2], q[3], f) - t, lerp(q[2], q[3], f) + t) if v else (lerp(q[0], q[1], f) - t, lerp(q[0], q[1], f) + t, q[2] + 1, q[3] - 1)
            m.sign([(p[0], p[3], y), (p[1], p[3], y), (p[1], p[2], y), (p[0], p[2], y)], TUBE, under, (1, 1))
    m.lay(k)
    for s in sides:
        relief(k, r, c[s], c[(s + 1) % 4], lo, hi, nx if s % 2 == 0 else ny, z, kinds[s % 2], tones[s % len(tones)], False, hue, things=False)


def way(k, a, b, z, w, hue):
    """A footbridge, level, along x or y: a deck, two rails, neon under them."""
    v = abs(b[0] - a[0]) > abs(b[1] - a[1])
    q = (min(a[0], b[0]), max(a[0], b[0]), a[1] - w / 2, a[1] + w / 2) if v else (a[0] - w / 2, a[0] + w / 2, min(a[1], b[1]), max(a[1], b[1]))
    with kept(k):
        k.box(*q, z - .5, z, TRIM, DECK)
        if k.far:
            return
        c = rect(*q)
        for s in (0, 2) if v else (1, 3):
            with k.wall(c[s], c[(s + 1) % 4]):
                l, m = math.dist(c[s], c[(s + 1) % 4]), Mesh()
                m.front(0, l, z - .5, z + 1.1, .08, PLATES)
                m.q([(l, z, -.1), (0, z, -.1), (0, z + 1.1, -.1), (l, z + 1.1, -.1)], PLATES)
                m.level(0, l, z + 1.1, -.1, .08, True, TRIM)
                m.glow(0, l, z - .5, z - k.by(.15, -.2, 0), .16, TUBE, hue)
                m.lay(k)


def climb(k, a, b, w, za, zb):
    """A straight stair, all the way up, a line of light on each side."""
    l = math.dist(a, b)
    n = k.by(max(4, round((zb - za) / .8)), 1, 1)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])), kept(k):
        m = Mesh()
        for i in range(n):
            x0, x1, y0, y1 = l * i / n, l * (i + 1) / n, lerp(za, zb, i / n), lerp(za, zb, (i + 1) / n)
            if n == 1:
                m.q([(0, -w / 2, za), (l, -w / 2, zb), (l, w / 2, zb), (0, w / 2, za)], DECK)
            else:
                m.q([(x0, w / 2, y0), (x0, -w / 2, y0), (x0, -w / 2, y1), (x0, w / 2, y1)], PLATES)
                m.flat(x0, x1, -w / 2, w / 2, y1, DECK)
        for s in (-1, 1):
            p = [(0, s * w / 2, za - .1), (l, s * w / 2, za - .1), (l, s * w / 2, zb + 1), (0, s * w / 2, za + 1.4)]
            m.q(p if s < 0 else p[::-1], PLATES)
            m.q(p[::-1] if s < 0 else p, PLATES)
        m.lay(k)


def pool(k, x0, x1, y0, y1, z, hue):
    """A line of light let into a street."""
    m = Mesh()
    m.sign([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], TUBE, hue, (1, 1))
    m.lay(k)


def under(k, r, z, hues, e=48):
    """The mass below: a line of light round its head, pipes, signs hung over the canyon."""
    o = rect(-e, e, -e, e)
    for s in range(4):
        with k.wall(o[s], o[(s + 1) % 4]):
            if not k.far:
                m = Mesh()
                m.glow(0, 2 * e, z - 1.3, z - k.by(1.0, .8, 0), .2, TUBE, hues[s % 2])
                m.lay(k)
                for j in range(k.by(2, 1, 0)):
                    lo = r.uniform(3, 8)
                    with kept(k):
                        blade(k, 14 + 42 * j + r.uniform(0, 24), lo, lo + r.uniform(9, 13), .3, r.uniform(2, 2.6), hues[(s + j) % 2], .4)
            if k.near:
                for j in range(3):
                    x, t = r.uniform(4, 2 * e - 4), r.uniform(.5, .9)
                    k.pipe([(x, z - 2, -.5), (x, z - 2, t + .8), (x, -12, t + .8)], t, 6, r.choice((SHELL, HULL, TRIM)))
                    less(k, -1, -2)


def lines(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def split(r, n, least, most):
    """n cells in houses of a few."""
    out, i = [], 0
    while i < n:
        w = min(r.randint(least, most), n - i)
        if 0 < n - i - w < least:
            w = n - i
        out.append((i, i + w))
        i += w
    return out


TONES = ((STONE, SHELL, HULL), (PIERS, HULL, PLATES), (BANDS, PLATES, SHELL), (STONE, MACHINE, HULL), (PIERS, SHELL, MACHINE))


# ---- The six ----

def gradin1(k, p, s):
    """The street of signs: two slopes of trays, two storeys to a step, face each other over a wet street of stalls; the pylons they
    hang on stand in the street's own line, signs down their sides; rooms on bridges cross from slope to slope."""
    r, z = random.Random(s * 7 + 101), 24
    hues = (MAG, CYAN)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    c = Chart(lines(-48, -6, 6) + lines(6, 48, 6), lines(-48, 48, 15))
    for side in (0, 1):
        for n, (a, b) in enumerate(split(r, 15, 2, 4)):
            # The trays run the whole length of the street; the houses on the crest are what goes up and down.
            up = (0, 1, -2, 1, 0, -1, 1)[(n + 3 * side) % 7]
            for j in range(a, b):
                for i in range(6):
                    q = (5 - i) if side == 0 else (7 + i), j
                    c.h[q] = 2 + 2 * i - side * (i > 2) + (up if i == 5 else 0)
                    # (Here and there a flat has gone from a tray: a court on the roof below.)
                    if 0 < i < 5 and (3 * j + 5 * i + 4 * side) % 17 == 0 and j not in (0, 14):
                        c.h[q] -= 2
                    c.house[q] = (i // 2 if i < 5 else 2 + n) + 9 * side
    with laid(k):
        lip = lambda s_, hi, own, n: hues[s_ == 3] if s_ in (1, 3) and n > 2 and (hi // 2) % 2 == (s_ == 1) else None
        homes(k, c, r, z, TONES, hues, shop=(1, 3), squares=((1, 5), (2, 5), (3, 5)), lip=lip)
        crowned(k, c, r, z, hues, (coolers, tanks, plant, slats, marquee), 1)
        for y in (-32, 0, 32) if not k.far else (0,):
            for side in (-1, 1):
                h = z + 50 - 4 * (side > 0) - abs(y) * .1
                pylon(k, side * 27, y + side * 4, 4.2, z + 10, h, hues[side > 0], r, ((1 if side < 0 else 3, h - 22, h - 4, 3.0, hues[(y > 0) ^ (side > 0)]),))
        pool(k, -.9 * k.by(.5, 1, 2), .9 * k.by(.5, 1, 2), -47.5, 47.5, z + .15, CYAN)
        for e in (-1, 1) if not k.far else ():
            pool(k, *sorted((e * 3.9, e * (3.9 + k.by(.3, .6, 1)))), -47.5, 47.5, z + .15, MAG)
        bar(k, r, (-20.5, 20.5, 14, 22.6), 6, 8, z, 6, 1, TONES, CYAN, (0, 0), CYAN)
        for y, l, x in ((-38, 2, 7), (-19, 6, 20.5), (0, 4, 14), (38, 4, 14)) if not k.far else ():
            way(k, (-x, y), (x, y), z + F * l + .1, 2.6, hues[l == 4])
        if k.near:
            for y in (-44, -31, -9, 7, 28, 43):
                lanterns(k, (-6, y, z + 6.5), (6, y + 1.5, z + 6.5), .9, 5, .24)
        under(k, r, z, hues)


def gradin2(k, p, s):
    """The well: six sides of terraces go down to a hexagon alight, a ring of neon to each step; one side is left out, a way in between
    low stalls. In the middle a drum of screens; four pylons of cells stand in the corners."""
    r, z = random.Random(s * 9 + 202), 20
    hues = (CYAN, MAG)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    t, R0, step, B = math.tan(PI / 6), 11.0, 6.7, 44.0
    # (Storeys of each step, side by side from the one that looks along x.)
    up = {0: (2, 4, 6, 8, 10), 1: (2, 4, 6, 9, 11), 2: (2, 4, 6, 8, 10), 3: (1, 3, 5, 7, 8), 5: (1, 3, 5, 7, 8)}
    with laid(k):
        for q in range(6):
            with k.at(0, 0, 0, PI / 6 + q * PI / 3):
                if q == 4:
                    if not k.far:
                        for i, (u, h) in enumerate(((14, 1), (22, 1), (30, 2), (38, 2))):
                            for e in (-1, 1):
                                v = sorted((e * 4.2, e * min(u * t - .6, 16)))
                                if v[1] - v[0] > 3:
                                    stand(k, u, u + 6, *v, z, z + F * h, (SHELL, PLATES, STONE, HULL)[i], ROOF)
                                    shops(k, *(((u, 4.2), (u + 6, 4.2)) if e > 0 else ((u + 6, -4.2), (u, -4.2))), z, r, hues)
                        for e in (-1, 1):
                            pool(k, R0, 47, *sorted((e * 3.4, e * (3.4 + k.by(.35, .7, 1)))), z + .15, hues[e > 0])
                    else:
                        pool(k, R0, 46, -1, 1, z + .3, MAG)
                    continue
                H = up[q]
                S = list(range(5)) if not k.far else [0, 2, 4]
                m = Mesh()
                for n, i in enumerate(S):
                    x0, x1 = R0 + step * i, R0 + step * (S[n + 1]) if n < len(S) - 1 else B
                    h, lo = H[i], H[S[n - 1]] if n else 0
                    m.q([(x0, -x0 * t, z + F * h), (x1, -x1 * t, z + F * h), (x1, x1 * t, z + F * h), (x0, x0 * t, z + F * h)], ROOF if i == 4 else (DECK, PLATES, ROOF)[(i + q) % 3])
                    for e in (-1, 1):
                        g = [(x0, e * x0 * t, z), (x1, e * x1 * t, z), (x1, e * x1 * t, z + F * h), (x0, e * x0 * t, z + F * h)]
                        if q in ((3, 5) if k.far else up):
                            m.q(g if e < 0 else g[::-1], BANDS)
                    relief(k, r, (x0, x0 * t), (x0, -x0 * t), lo, h, max(2, round(2 * x0 * t / 6.2)), z, (q + i) % 5, TONES[(q + i // 2) % 5], i == 0, hues[i % 2])
                m.lay(k)
                relief(k, r, (B, -B * t), (B, B * t), 0, H[4], 8, z, (1, 4, 2, 0, 3, 3)[q], TONES[(q + 2) % 5], False, hues[q % 2], rail=True)
                for n, y in enumerate((-15, 0, 15) if not k.far else (0,)):
                    if k.far:
                        stand(k, R0 + step * 4 + 1, R0 + step * 4 + 4, -3, 3, z + F * H[4] - 3, z + F * H[4] + 4.5, MACHINE, TRIM)
                        raised(k, 1, 5)
                        break
                    thing(k, (coolers, tanks, slats, plant, marquee)[(q + 2 * n) % 5], (R0 + step * 4 + B) / 2 + .6, y, 7.5, 11, z + F * H[4], q + n, hues[n % 2])
                if k.near:
                    # A stair to each slope, from terrace to terrace.
                    y = (-3, 2, -2, 3, 0, 0)[q]
                    for i in range(4):
                        x = R0 + step * i
                        climb(k, (x + 1.0, y), (x + step + .2, y), 1.8, z + F * H[i], z + F * H[i + 1])
        # The court.
        for R, h in ((9.6, CYAN), (6.6, MAG)) if not k.far else ((9.5, CYAN),):
            m, g = Mesh(), k.by(.35, .7, 9.4)
            a, b = ring(0, 0, R, 6), ring(0, 0, max(R - g, .1), 6)
            for i in range(6):
                m.sign([(*b[i], z + .2), (*a[i], z + .2), (*a[(i + 1) % 6], z + .2), (*b[(i + 1) % 6], z + .2)], TUBE, h, (1, 1))
            m.lay(k)
        o = ring(0, 0, 3.4, 6)
        with kept(k):
            if not k.far:
                k.prism(ring(0, 0, 4.4, 6), z, z + 1.0, PLATES, DECK)
                k.prism(ring(0, 0, 3.7, 6), z + 17, z + 18, TRIM, TRIM)
            for i in range(6):
                with k.wall(o[i], o[(i + 1) % 6]):
                    m = Mesh()
                    m.glow(.1, 3.3, z + 3, z + 17, 0, SCREEN, i % 3, )
                    m.f[-1] = (*m.f[-1][:3], coded(SCREEN * 17 + 2, [(1.6 * i, 0), (1.6 * i + 1.6, 0), (1.6 * i + 1.6, 7), (1.6 * i, 7)]))
                    m.lay(k)
        for x, y, h in ((-1, -1, 10), (1, -1, 7), (1, 1, 12), (-1, 1, 9)):
            # The corners.
            g = Chart(lines(x * 41.6 - 6.4, x * 41.6 + 6.4, 2), lines(y * 41.6 - 6.4, y * 41.6 + 6.4, 2))
            for (i, j) in g.h:
                g.h[i, j] = h - 2 * ((i == (x < 0)) + (j == (y < 0))) if not k.far else h - 1
            homes(k, g, r, z, TONES[(x > 0) + 1:], hues, 1, shop=(), squares=((1, 1),), least=99 * k.far)
            pylon(k, x * 45, y * 45, 3.6, z + F * h - 2, z + F * h + 5 - (h > 11) * 3, hues[x > 0], r)
        under(k, r, z, hues)


def gradin3(k, p, s):
    """The peaks: cells heaped on four pylons, two storeys down for each step away from them, whichever way: four diamonds of
    unequal height, lanes in the hollows between."""
    r, z = random.Random(s * 11 + 303), 24
    hues = (CYAN, MAG)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    c = Chart(lines(-48, 48, 15), lines(-48, 48, 15))
    P = ((5, 9, 15), (11, 4, 12), (3, 2, 9), (12, 12, 10))
    for i, j in c.h:
        g = [(h - 2 * (abs(i - a) + abs(j - b)), n) for n, (a, b, h) in enumerate(P)]
        h, n = max(g)
        c.h[i, j] = h if h > 2 else 0 if h > 0 else 2  # (a lane round each, low houses beyond)
        c.house[i, j] = 2 * n + (h // 4) % 2 if h > 0 else 8
    with laid(k):
        # (Every other step of a peak has its neon, all round: one sees the diamonds from the air.)
        lip = lambda s_, hi, own, n: hues[(own // 2) % 2] if own < 8 and hi > 3 and (P[own // 2][2] - hi) % 4 == 0 else None
        homes(k, c, r, z, TONES, hues, kinds=(0, 4, 2, 3), shop=(0, 1, 2, 3), squares=((2, 2), (3, 3), (4, 4)), lip=lip)
        for n, (a, b, h) in enumerate(P):
            x, y = c.mid(a, b)
            t = min(z + F * h + (5 if n else 1.4), 86)
            pylon(k, x, y, 4.4, z + F * h - 1, t, hues[n % 2], r)
            if not k.far:
                # Signs hung down the four edges of the diamond.
                for a_, (dx, dy) in enumerate(WAY):
                    if (a_ + n) % 2 == 0:
                        with k.wall(*((x + dx * 3.2 - dy * -1, y + dy * 3.2 - dx), (x + dx * 3.2 + dy * -1, y + dy * 3.2 + dx))):
                            with kept(k):
                                blade(k, 1, z + F * h - 7, z + F * h + 3 - 2 * (n == 0), .4, 2.4, hues[(n + a_ // 2) % 2], .4)
        under(k, r, z, hues)


def gradin4(k, p, s):
    """The stair of bridges: three long bars of cells, each four storeys higher than the one before, on terraced feet and pylons;
    under them the night market, its painted sheets in rows."""
    r, z = random.Random(s * 13 + 404), 24
    hues = (MAG, CYAN)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    B = ((-46, -32, 2, 5), (-9, 5, 5, 8), (30, 44, 8, 12))
    with laid(k):
        for n, (y0, y1, lo, hi) in enumerate(B):
            tone = (TONES[n], TONES[(n + 3) % 5])
            bar(k, r, (-48, 48, y0, y1), lo, hi, z, 15, 2, tone, hues[n % 2], ((0, 4, 3)[n], 1), hues[(n + 1) % 2])
            for e in (-1, 1):
                # Its feet: steps that come down to the market.
                w = [3, 2, 1] if lo > 2 else [2, 1]
                g = Chart(sorted(e * (48 - 6.4 * i) for i in range(4)), [y0 + .3, (y0 + y1) / 2, y1 - .3] if lo < 5 else [y0 - 6, y0 + .3, (y0 + y1) / 2, y1 - .3, y1 + 6][:5 if n == 1 else 4])
                for i, j in g.h:
                    d = i if e < 0 else 2 - i
                    out = g.m > 2 and (j == 0 or (j == g.m - 1 and n == 1))
                    g.h[i, j] = max(0, (lo - d * (lo // 3 + 1)) - out * 2) if not (out and d == 2) else 0
                if k.far:
                    for q in g.h:
                        g.h[q] = lo if 0 < q[1] < g.m - 1 or g.m == 2 else 0
                homes(k, g, r, z, TONES[n:], hues, .5, shop=(0, 2, 1, 3), squares=((3, g.m),))
            # A last flight of homes along its roof, up and down by steps.
            g = Chart(lines(-48, 48, 15), [(y0 + y1) / 2, y1])
            for i in range(15):
                g.h[i, 0] = min(((2, 2, 1, 1, 0, 0, 1, 2, 2, 1, 0, 0, 1, 1, 2), (1, 1, 0, 0, 1, 2, 2, 1, 1, 0, 0, 1, 2, 2, 1), (1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 1))[n][i], 2)
            if not k.far:
                homes(k, g, r, z + F * hi, TONES[n + 1:], hues, kinds=(0, 2), lip=lambda s_, up, own, m: hues[n % 2] if s_ == 0 else None)
            elif n == 2:
                stand(k, -47.6, 47.6, y1 - 6, y1 - .3, z + F * hi, z + F * hi + 4, STONE, ROOF)
                raised(k, 1, 6)
            if not k.far:
                # On its back a walk of light, plant along it.
                h, y = z + F * hi, (y0 + y1) / 2
                pool(k, -47, 47, y - 1.0, y - 1.0 + k.by(.4, .8, 1), h + .12, hues[n % 2])
                for i in range(6):
                    thing(k, (coolers, slats, tanks, plant, coolers, marquee)[(i + 2 * n) % 6], -40 + 16 * i, y - 4.2, 9, 4.4, h, i + n, hues[i % 2])
            for e in (-1, 1):
                x = e * 17
                if not k.far:
                    pylon(k, x, (y0 + y1) / 2, 4.6, z, z + F * lo + .5, hues[n % 2], r)
                if n != 1 or not k.far:
                    pylon(k, e * 36, y1 + 1.6 if n < 2 else y0 - 1.6, 3.4, z, z + F * hi + 5 - 3 * (n == 2), hues[(n + 1) % 2], r, ((1 if e < 0 else 3, z + F * hi - 13, z + F * hi + 2, 2.8, hues[n % 2]),))
        # The market: rows of stalls back to back, a sheet over each, ways of light between.
        for a, b in ((-30, -11), (7, 28)):
            m = 2
            for j in range(m):
                y = lerp(a, b, (j + .5) / m)
                if k.far:
                    if j:
                        pool(k, -26, 26, (a + b) / 2 - 1.5, (a + b) / 2 + 1.5, z + .3, hues[a > 0])
                    continue
                for i in range(6):
                    x = -24 + 9.6 * i
                    q = (x - 4.2, x + 4.2, y - 2.6, y + 2.6)
                    stand(k, *q, z, z + 3.0, (SHELL, PLATES, HULL, STONE)[(i + j) % 4], TRIM)
                    g = Mesh()
                    f, up = r.choice((-1, 1)) * .5, z + 3.9 + r.choice((0, .5))
                    v = [(q[0] - .4, q[2] - 1.9, up - f), (q[1] + .4, q[2] - 1.9, up - f), (q[1] + .4, q[3] + 1.9, up + f), (q[0] - .4, q[3] + 1.9, up + f)]
                    g.q(v, (SHELL, HULL, PLATES, SHELL, HULL, STONE)[(i * 2 + j + (a > 0)) % 6])
                    g.q(v[::-1], TRIM)
                    g.sign([(q[0] + .2, q[2] - .08, z + .2), (q[1] - .2, q[2] - .08, z + .2), (q[1] - .2, q[2] - .08, z + 2.7), (q[0] + .2, q[2] - .08, z + 2.7)], STALL, r.randrange(17), (8, 2.6))
                    g.sign([(q[1] - .2, q[3] + .08, z + .2), (q[0] + .2, q[3] + .08, z + .2), (q[0] + .2, q[3] + .08, z + 2.7), (q[1] - .2, q[3] + .08, z + 2.7)], STALL, r.randrange(17), (8, 2.6))
                    g.lay(k)
                pool(k, -29, 29, y - 5.1, y - 5.1 + k.by(.35, .7, 1), z + .15, hues[(j + (a > 0)) % 2])
            if k.near:
                for x in (-19, 0, 19):
                    lanterns(k, (x, a, z + 7), (x + 1, b, z + 7), 1.2, 7, .24)
        if not k.far:
            for x, a, b, l in ((-26, -32, -9, 4), (26, 5, 30, 8)):
                way(k, (x, a), (x, b), z + F * l + .1, 2.8, hues[x > 0])
            # Screens hung under the highest, over the market.
            with k.wall((-12, 30), (12, 30)):
                m = Mesh()
                m.glow(2, 22, z + 21, z + 31, .4, SCREEN, 0)
                m.f[-1] = (*m.f[-1][:3], coded(SCREEN * 17, [(0, 0), (7, 0), (7, 3.5), (0, 3.5)]))
                m.lay(k)
        under(k, r, z, hues)


def gradin5(k, p, s):
    """The two cliffs: two slopes of fifteen storeys side by side, each climbing against the other, a deep lane between; from
    everywhere one sees a front of terraces and a back of capsules at once; great signs stand on their crests."""
    r, z = random.Random(s * 17 + 505), 24
    hues = (ACID, MAG)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    c = Chart(lines(-48, -3.2, 7) + lines(3.2, 48, 7), lines(-48, 48, 15))
    for side in (0, 1):
        off = [0, 0, 0, -1, 1, 1, 1] if not side else [1, 1, 1, -1, 0, 0, 0]
        for i in range(7):
            for j in range(15):
                g = j if side == 0 else 14 - j
                h = 1 + g + (off[i] if 0 < g < 13 else 0)
                # (Stairs climb in one lane of each.)
                c.h[i + 8 * side, j] = min(14, max(1, h))
                c.house[i + 8 * side, j] = (i > 3) + 2 * (g > 6) + 5 * side
    with laid(k):
        lip = lambda s_, hi, own, n: hues[own > 4] if n > 2 and (s_ == (2 if own > 4 else 0) and hi % 3 == 2 or s_ == (0 if own > 4 else 2)) else None
        homes(k, c, r, z, TONES, hues, kinds=(0, 2, 4, 1), shop=(0, 1, 2, 3), squares=((8, 3), (8, 5)), lip=lip)
        crowned(k, c, r, z, hues, (coolers, tanks, slats, plant), 1)
        for side in (-1, 1):
            # What stands on the crest, and up the back: three shafts with lifts.
            y = -side * 48
            for x in (12.6, 25.4, 38.2):
                if not k.far or x == 25.4:
                    pylon(k, side * x, y - (1.2 if y > 0 else -1.2), 3.6, z, z + 58, hues[side > 0], r)
            b = -side * 40.5
            if not k.far:
                a, e = ((9, b), (42, b)) if side > 0 else ((-9, b), (-42, b))
                for turn in (0, 1):
                    with k.wall(*sorted((a, e), reverse=bool(turn))):
                        with kept(k):
                            board(k, (4, z + 56.9, .5), (25, 0, 0), (0, 3.8, 0), LETTERS if side > 0 else SHEET, hues[side > 0], (7, 1), .4)
        pool(k, -.5 * k.by(1, 2, 3), .5 * k.by(1, 2, 3), -47.5, 47.5, z + .15, ACID)
        for y, l in ((-32, 4), (-6.4, 7), (6.4, 9), (32, 4)) if not k.far else ():
            way(k, (-3.4, y), (3.4, y), z + F * l + .1, 2.6, hues[l % 2])
        if k.near:
            for side in (-1, 1):
                # The stair up the slope.
                x = side * (3.2 + 6.4 * 4.5)
                i = 2 if side < 0 else 12
                for g in range(1, 13):
                    j = g if side < 0 else 14 - g
                    a, b = c.h[i, j], c.h[i, j + (1 if side < 0 else -1)]
                    if b == a + 1:
                        y = c.mid(i, j)[1]
                        climb(k, (x, y - 1.0 * -side * -1), (x, y + 3.3 * -side), 2.0, z + F * a, z + F * b)
        under(k, r, z, hues)


def around(n):
    """The cells of the rim of a square n by n, one after the other."""
    m = n - 1
    return [(i, 0) for i in range(m)] + [(m, i) for i in range(m)] + [(m - i, m) for i in range(m)] + [(0, m - i) for i in range(m)]


def gradin6(k, p, s):
    """The four snails: low houses in a ring round four courts, the roofs of each go round and up like one stair, from three storeys to
    eight, and end in a cliff over the first with a sign down it; inside a second ring, three storeys lower, follows them; the courts
    are alight, two lanes under painted sheets part the four."""
    r, z = random.Random(s * 19 + 606), 24
    hues = (MAG, CYAN)
    foot(k, rect(-48, 48, -48, 48), z, 90, PIERS, DECK)
    c = Chart(lines(-48, 48, 15), lines(-48, 48, 15))
    signs = []
    with laid(k):
        for q in range(4):
            a, b = 8 * (q % 2), 8 * (q // 2)
            begin, back = (3, 9, 21, 15)[q], q in (1, 2)
            for wide, at, low in ((7, 0, 0), (5, 1, 3)):
                rim = around(wide)
                m = len(rim)
                for n, (u, v) in enumerate(rim):
                    if back:
                        u, v = v, u
                    f = ((n - begin * m / 24) % m) / m
                    c.h[a + at + u, b + at + v] = 3 + int(f * 6) - low + (low > 0 and f < 1 / 6)
                    c.house[a + at + u, b + at + v] = (q + int(f * 3) + at) % 5
                    if low == 0 and n == (begin - 1) % m:
                        signs.append((*c.mid(a + u, b + v), q))
            x, y = c.mid(a + 3, b + 3)
            # The court: a floor of light under a stand, stalls round it.
            for e, g, h in ((9.0, k.by(.35, .8, 9), hues[q % 2]), (6.2, k.by(.25, .5, 0), hues[1 - q % 2])):
                if g:
                    for i in range(4) if g < 9 else (0,):
                        w = [(x - e, x + e, y - e, y - e + g), (x + e - g, x + e, y - e + g, y + e - g), (x - e, x + e, y + e - g, y + e), (x - e, x - e + g, y - e + g, y + e - g)][i] if g < 9 else (x - e, x + e, y - e, y + e)
                        pool(k, *w, z + .15, h)
            if not k.far:
                for i in (-1, 1):
                    # Two rows of stalls back to back, their sheets.
                    g, w = Mesh(), (x - 4.6, x + 4.6, y + i * 2.6 - 1.4, y + i * 2.6 + 1.4)
                    stand(k, *w, z, z + 2.7, (SHELL, PLATES)[i > 0], TRIM)
                    for y0, y1, o in ((w[2] - .08, -1.5, 1), (w[3] + .08, 1.5, -1)):
                        g.sign([((w[0], w[1])[::o][n] + (.2 if (n == 0) == (o > 0) else -.2), y0, z + h) for n, h in ((0, .2), (1, .2), (1, 2.6), (0, 2.6))], STALL, r.randrange(17), (8.8, 2.4))
                    v = [(w[0] - .4, w[2] - 1.0, z + 3.0), (w[1] + .4, w[2] - 1.0, z + 3.0), (w[1] + .4, w[3] + 1.0, z + 3.8), (w[0] - .4, w[3] + 1.0, z + 3.8)]
                    g.q(v, (HULL, SHELL)[(q + (i > 0)) % 2])
                    g.q(v[::-1], TRIM)
                    g.lay(k)
        inner = lambda s_, i, j: (s_ == 1 and i % 8 < 3) or (s_ == 3 and i % 8 > 3) or (s_ == 2 and j % 8 < 3) or (s_ == 0 and j % 8 > 3)
        homes(k, c, r, z, TONES, hues, kinds=(0, 4, 2, 3), shop=(0, 1, 2, 3), squares=((4, 4), (5, 5)), court=lambda s_, q: hues[(q[0] > 7) ^ (q[1] > 7)] if inner(s_, *q) else None)
        crowned(k, c, r, z, hues, (coolers, tanks, slats, plant, marquee), 1, 8)
        for x, y, q in signs if not k.far else ():
            for w, (dx, dy) in enumerate(WAY):
                # Down the cliff, over the lowest roof.
                i, j = int((x + 48) / 6.4), int((y + 48) / 6.4)
                if c.at(i + dx, j + dy) == 3:
                    with k.wall((x + dx * 3.2 + dy, y + dy * 3.2 - dx), (x + dx * 3.2 - dy, y + dy * 3.2 + dx)), kept(k):
                        blade(k, 1, z + 16, z + 33, .6, 2.6, hues[1 - q % 2], .4)
        for v in (0, 1):
            w = k.by(.3, .7, 1.6)
            pool(k, *((-w, w, -47.5, 47.5) if v else (-47.5, 47.5, -w, w)), z + .15 + .07 * v, hues[v])
            for i in range(8) if not k.far else ():
                u, g = -42 + 12 * i, Mesh()
                if i % 3 == 1:
                    way(k, *(((-3.2, u), (3.2, u)) if v else ((u, -3.2), (u, 3.2))), z + 3 * F + .1, 2.4, hues[1 - v])
                else:
                    f, o = (.5, -.5)[i % 2], z + 2 * F + .6
                    p = [(-3.1, u - 4.4, o - f), (3.1, u - 4.4, o + f), (3.1, u + 4.4, o + f), (-3.1, u + 4.4, o - f)] if v else [(u - 4.4, -3.1, o - f), (u + 4.4, -3.1, o - f), (u + 4.4, 3.1, o + f), (u - 4.4, 3.1, o + f)]
                    g.q(p, (SHELL, HULL, PLATES)[(i + v) % 3])
                    g.q(p[::-1], TRIM)
                    g.lay(k, 1)
                if k.near:
                    lanterns(k, *(((-3, u + 6, z + 6.6), (3, u + 6, z + 6.6)) if v else ((u + 6, -3, z + 6.6), (u + 6, 3, z + 6.6))), .7, 4, .24)
        under(k, r, z, hues)
