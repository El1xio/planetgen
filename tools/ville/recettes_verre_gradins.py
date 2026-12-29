"""Style "verre", homes in steps made of cells (sortes.py: gradin1 to gradin6): slopes, pits and hills of one storey a step, on the
roofs of the megablocks. What carries them is sheer glass, every terrace edged with a white band; out of it stand the dwellings, white
frames made in a works, one or two bays wide, each closed by a pane; where one is missing, a loggia with its lamp on. Thin lines of light,
pools, sheets that drink the sun; nothing grows here.

A block is a list of columns (`town`): an outline, the storeys it goes from and to. `walls` finds what of them is seen, `shell` makes
it with few triangles, `rims` edges the terraces, `plugs` puts the cells in the walls. The other style with cells of its own shape
(recettes_utopie_gradins.py) takes over the first two."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TRIM, WATER, lerp, rect
from mathutils import Vector
from recettes_acier import kept
from recettes_neon import STALL, TUBE, coded, laid, less, stand
from recettes_verre import AMBER, HALL, HOUSE, ICE, POOL, WHITE, bridge_to, cooler, hem, one, paved, podium, raw, sheet, strip

F = 4.0         # a storey: that of the panes of WATER (z: whole storeys)
Z = 24          # the roof of the megablock
E = 49.4
ALL = (-E, E, -E, E)
FULL = 90


# ---- Words: columns, and what is seen of them ----

def spaced(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def town(X, Y, H, low=0):
    """Columns on a grid: H(i, j) storeys each, none where 0. (outline, from, to, place)"""
    out = []
    for i in range(len(X) - 1):
        for j in range(len(Y) - 1):
            h = H(i, j)
            if h > low:
                out.append((rect(X[i], X[i + 1], Y[j], Y[j + 1]), low, h, (i, j)))
    return out


def at_(p):
    return (round(p[0], 2), round(p[1], 2))


def walls(C):
    """What is seen of the sides of the columns: (a, b, from, to, column, whether a terrace lies at its foot)."""
    own = {}
    for c in C:
        for a, b in zip(c[0], c[0][1:] + c[0][:1]):
            own.setdefault((at_(a), at_(b)), []).append(c)
    out = []
    for c in C:
        for a, b in zip(c[0], c[0][1:] + c[0][:1]):
            left, foot = [(c[1], c[2])], set()
            for d in own.get((at_(b), at_(a)), ()):
                foot.add(d[2])
                left = [q for p in left for q in ((p[0], min(p[1], d[1])), (max(p[0], d[2]), p[1])) if q[1] > q[0]]
            out += [(a, b, p, q, c, p in foot) for p, q in left]
    return out


def runs(W, mat=lambda c: WATER):
    """Walls in one line, of one height and matter, as one: (a, b, from, to, column of its first, terrace at its foot)."""
    start = {(at_(w[0]), at_(w[1])): None for w in W}
    start, out, done = {}, [], set()
    for i, w in enumerate(W):
        start.setdefault((at_(w[0]), w[2], w[3], mat(w[4]), w[5]), []).append(i)

    def way(w):
        l = math.dist(w[0], w[1])
        return (w[1][0] - w[0][0]) / l, (w[1][1] - w[0][1]) / l

    def after(i):
        w = W[i]
        u = way(w)
        for j in start.get((at_(w[1]), w[2], w[3], mat(w[4]), w[5]), ()):
            v = way(W[j])
            if j != i and u[0] * v[0] + u[1] * v[1] > .9999:
                return j
    has = {after(i) for i in range(len(W))}
    for i in [i for i in range(len(W)) if i not in has] + list(range(len(W))):
        if i in done:
            continue
        e = i
        done.add(i)
        while True:
            n = after(e)
            if n is None or n in done:
                break
            done.add(n)
            e = n
        out.append((W[i][0], W[e][1], *W[i][2:]))
    return out


def roofs(C, X=None, Y=None, mat=lambda c: ROOF):
    """The roofs, those of one height together where the columns are on a grid: (outline, storey, matter, column)."""
    if X is None:
        return [(c[0], c[2], mat(c), c) for c in C]
    at, out = {c[3]: c for c in C}, []
    while at:
        i, j = min(at)
        c = at[i, j]
        same = lambda p: p in at and at[p][2] == c[2] and mat(at[p]) == mat(c)
        best = None
        n = 1
        while same((i, j + n)):
            n += 1
        m, deep = 1, n
        best = (1, n)
        while same((i + m, j)):
            d = 1
            while d < deep and same((i + m, j + d)):
                d += 1
            deep, m = d, m + 1
            if m * deep > best[0] * best[1]:
                best = (m, deep)
        for a in range(best[0]):
            for b in range(best[1]):
                del at[i + a, j + b]
        out.append((rect(X[i], X[i + best[0]], Y[j], Y[j + best[1]]), c[2], mat(c), c))
    return out


def shell(k, z, W, R, C=(), mat=lambda c: WATER, F=F):
    """All of a town as one skin: its walls (runs), its roofs, the under sides of what hangs."""
    v, f = [], []

    def face(p, m):
        f.append((tuple(range(len(v), len(v) + len(p))), m, 0, None))
        v.extend(p)
    for a, b, lo, hi, c, _ in W:
        face([(*a, z + F * lo), (*b, z + F * lo), (*b, z + F * hi), (*a, z + F * hi)], mat(c))
    for o, h, m, _ in R:
        face([(*q, z + F * h) for q in o], m)
    for o, lo, _, *_ in C:
        if lo > 0:
            face([(*q, z + F * lo) for q in reversed(o)], TRIM)
    with kept(k):
        raw(k, v, f)


def rims(k, r, z, W, white=HULL, share=.3, which=HOUSE, high=.95, out=.22, tall=5.0):
    """The white band along every edge of a terrace, a line of light at the foot of some, on the side of those who live there."""
    for a, b, lo, hi, c, _ in W:
        if hi < c[2]:
            continue
        l, h = math.dist(a, b), z + F * hi
        with k.wall(a, b):
            if k.near:
                raw(k, [(-out, h - .55, out), (l + out, h - .55, out), (l + out, h + high, out), (-out, h + high, out), (l + out, h + high, -.12), (-out, h + high, -.12), (l, h, -.12), (0, h, -.12), (-out, h - .55, 0), (l + out, h - .55, 0)],
                    [((0, 1, 2, 3), white, 0, None), ((3, 2, 4, 5), white, 0, None), ((5, 4, 6, 7), white, 0, None), ((8, 9, 1, 0), white, 0, None)])
            elif l > tall:
                raw(k, [(0, h - .6, .25), (l, h - .6, .25), (l, h + high, .25), (0, h + high, .25)], [((0, 1, 2, 3), white, 0, None)])
            if r.random() < (share(c) if callable(share) else share):
                if k.near:
                    raw(k, [(l - .4, h + .12, -.18), (.4, h + .12, -.18), (.4, h + .30, -.18), (l - .4, h + .30, -.18)], [((0, 1, 2, 3), HULL, 0, None)])
                    lit_(k, which)
                elif l > tall:
                    raw(k, [(0, h + high + .06, .3), (l, h + high + .06, .3), (l, h + high + .06, -.25), (0, h + high + .06, -.25)], [((0, 1, 2, 3), HULL, 0, None)])
                    lit_(k, which)


def lit_(k, which, what=TUBE):
    s = k.heaps[k.into][-1]
    s.f = [(c, ENGINE, 1, coded(what * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)])) for c, *_ in s.f]


# ---- Words: the cells ----

def room(k, x0, x1, y0, y1, d, r, strong=.07):
    """In the frame of a wall: a pane with someone at home. Most are the upper half of a room, its ceiling lit; a few one sheet."""
    q = [(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)]
    raw(k, q, [((0, 1, 2, 3), HULL, 0, None)])
    if r.random() < strong:
        return lit_(k, r.choice((WHITE, WHITE, WHITE, AMBER)))
    s, u, (l, h) = k.heaps[k.into][-1], r.choice((0, 3.4)), r.choice(((5.4, 7.9), (4.6, 6.4), (4.4, 5.4)))
    s.f = [(s.f[0][0], ENGINE, 1, coded(STALL * 17 + HALL + r.randrange(4), [(u + .1, l), (u + 2.4, l), (u + 2.4, h), (u + .1, h)]))]


def pane(k, x0, x1, y0, y1, d, mat=WATER):
    raw(k, [(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)], [((0, 1, 2, 3), mat, 0, None)])


def cell(k, x0, x1, y, out, r, on, mat=HULL, high=F):
    """One dwelling pushed out of the wall: a white frame, its front of glass."""
    a, b, c, d = x0 + .22, x1 - .22, y + .12, y + high - .30
    v = [(a, c, 0), (b, c, 0), (b, c, out), (a, c, out), (a, d, 0), (b, d, 0), (b, d, out), (a, d, out)]
    raw(k, v, [((3, 2, 6, 7), mat, 0, None), ((2, 1, 5, 6), mat, 0, None), ((0, 3, 7, 4), mat, 0, None), ((7, 6, 5, 4), mat, 0, None), ((0, 1, 2, 3), mat, 0, None)])
    e = k.by(.34, .5, .5)
    if on:
        room(k, a + e, b - e, c + e, d - e, out + k.by(.05, .15, .2), r)
    else:
        pane(k, a + e, b - e, c + e, d - e, out + k.by(.05, .15, .2))
    if k.near and b - a > 8:
        m = lerp(a, b, r.choice((.33, .5, .67)))
        pane(k, m - .16, m + .16, c, d, out + .1, mat)


def chess(p, l, r):
    return (p + l) % 2


def files(p, l, r):
    return p % 2


def stairs_(p, l, r):
    return (p + 2 * l) % 5 < 2


def pairs(p, l, r):
    return (p // 2 + l) % 2


def sparse(p, l, r):
    return (p + 3 * l) % 7 < 2


def plugs(k, r, z, W, rule=chess, out=(1.5, 1.5, 2.3), u=7.0, at_home=.5, wide=.3, few=(.2, .35), gap=.05, painted=.06, thin=1.0, deep=9.0):
    """The cells, in every wall: rule(place along it, storey, dice) says which stand out. Between them the glass wall itself, now and then
    a loggia alight. deep(outside): how far they may stand out on a terrace. few: from further off, how many cells, how many lights."""
    if k.far:
        return
    for a, b, lo, hi, c, foot in W:
        l = math.dist(a, b)
        m = max(1, round(l / u))
        w, d = l / m, ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        p0 = round((a[0] * d[0] + a[1] * d[1]) / u + 100)
        with k.wall(a, b):
            for s in range(lo, hi):
                # (A hand higher along x than along y: two that meet in a corner do not share a plane.)
                i, y = 0, z + F * s + (.06 if abs(d[0]) > .5 else 0)
                while i < m:
                    e = 2 if i + 1 < m and r.random() < wide else 1
                    x0, x1, q = w * i, w * (i + e), rule(p0 + i, s, r)
                    i += e
                    if r.random() < gap:
                        q = -1
                    on = r.random() < at_home * .42
                    far_ = min(r.choice(out), deep if foot and s == lo else 9)
                    if q > 0:
                        if k.near:
                            with one(k):
                                cell(k, x0, x1, y, far_, r, on, HULL if r.random() > painted else r.choice((PLATES, MACHINE)))
                        elif r.random() < few[0]:
                            cell(k, x0, x1, y, far_, r, on)
                        elif on and r.random() < few[1]:
                            room(k, x0 + 1, x1 - 1, y + .8, y + 3.2, .2, r)
                    elif q < 0 or on and r.random() < .22 * thin:
                        # (A loggia: the wall behind it alight, a rail before it.)
                        if k.near or r.random() < few[1]:
                            room(k, x0 + .3, x1 - .3, y + .1, y + 3.4, k.by(.07, .2, 0), r, .3)
                        if k.near:
                            pane(k, x0 + .3, x1 - .3, y - .05, y + 1.0, .6, HULL if q < 0 else WATER)


# ---- Words: on the roofs, across the streets ----

def tops(k, r, z, R, least=5.5, high=None, kinds=("sun", "pool", "hut", "cool", "sun", "glass")):
    """What stands on the roofs that have room for it: each its own thing."""
    if k.far:
        return
    r = random.Random(len(kinds) + int(z + kinds.index("sun")))
    n = r.randrange(9)
    for o, h, _, c in R:
        x0, x1, y0, y1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
        if min(x1 - x0, y1 - y0) < least or high is not None and h < high:
            continue
        y = z + F * h
        # (A long roof in lots.)
        a, b = max(1, round((x1 - x0) / 10)), max(1, round((y1 - y0) / 10))
        for i in range(a):
            for j in range(b):
                n += 1
                q = (lerp(x0, x1, i / a) + 1.2, lerp(x0, x1, (i + 1) / a) - 1.2, lerp(y0, y1, j / b) + 1.2, lerp(y0, y1, (j + 1) / b) - 1.2)
                if not k.near and n % 3 and kinds[n % len(kinds)] != "hut":
                    continue
                on_roof(k, r, q, y, kinds[n % len(kinds)])


def on_roof(k, r, q, z, what):
    x0, x1, y0, y1 = q
    w, d = x1 - x0, y1 - y0
    if what == "pool":
        if k.near:
            stand(k, *q, z, z + .45, HULL)
        sheet(k, (x0 + .6, y0 + .6, z + .5), (w - 1.2, 0, 0), (0, d - 1.2, 0), TUBE, POOL, (w - 1.2, d - 1.2))
    elif what == "glass":
        # A roof of glass over the hall below, lit from under.
        stand(k, *q, z, z + .8, TRIM)
        sheet(k, (x0 + .3, y0 + .3, z + .86), (w - .6, 0, 0), (0, d - .6, 0), STALL, HALL + r.randrange(4), (w - .6, 7.9))
        for i in range(k.by(4, 0, 0)):
            u = lerp(x0, x1, (i + .5) / 4)
            pane_up(k, u - .12, u + .12, y0, y1, z + 1.0, HULL)
    elif what == "sun":
        n = max(1, int(d / 2.4))
        for i in range(n if k.near else min(1, n)):
            a, b = (y0 + 2.4 * i, y0 + 2.4 * i + 1.9) if k.near else (y0, y1)
            raw(k, [(x0, a, z + .35), (x1, a, z + .35), (x1, b, z + 1.15), (x0, b, z + 1.15), (x0, b, z), (x1, b, z)], [((0, 1, 2, 3), WATER, 0, None), ((3, 2, 5, 4), TRIM, 0, None)])
    elif what == "hut":
        t = min(z + 3.2, 88.4)
        e = (lerp(x0, x1, .18), lerp(x0, x1, .82), lerp(y0, y1, .2), lerp(y0, y1, .8))
        with kept(k):
            stand(k, *e, z, t, WATER, HULL)
        if k.near:
            stand(k, e[0] - .5, e[1] + .5, e[2] - .5, e[3] + .5, t, t + .3, HULL)
            with k.wall((e[0], e[2]), (e[1], e[2])):
                room(k, .3, 2.2, z + .1, z + 2.6, .08, r, 1)
    else:
        for i in range(k.by(2, 1, 0)):
            cooler(k, lerp(x0, x1, .3 + .4 * i), lerp(y0, y1, .35 + .3 * i), z, .8, 1.8)


def pane_up(k, x0, x1, y0, y1, z, mat):
    raw(k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [((0, 1, 2, 3), mat, 0, None)])


def glow(k, x0, x1, y0, y1, z, which=WHITE):
    """A line, or a sheet, of light on a level."""
    sheet(k, (x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), TUBE, which, (1, 1))


def lift(k, a, b, w=2.6, h=3.0, which=HOUSE):
    """The lift that climbs a slope: a tube of glass on two white rails, a line of light each side of it."""
    a, b = Vector(a), Vector(b)
    if k.far:
        return
    u = (b - a).normalized()
    s = u.cross(Vector((0, 0, 1))).normalized()
    n = s.cross(u)
    with kept(k):
        k.bar(a + n * h * .5, b + n * h * .5, w, h, WATER, WATER)
        for m in (-1, 1):
            p, q = a + s * m * (w / 2 + .22), b + s * m * (w / 2 + .22)
            if k.near:
                k.bar(p + n * .3, q + n * .3, .4, 1.0, HULL)
                k.bar(p + n * h, q + n * h, .3, .3, HULL)
            strip(k, [tuple(p + n * (.9 if k.near else h + .3)), tuple(q + n * (.9 if k.near else h + .3))], tuple(n), k.by(.28, .7, 1), which)
        if k.near:
            m = int((b - a).length / 5)
            for i in range(m + 1):
                c = a.lerp(b, i / m)
                k.bar(c - s * (w / 2 + .1) + n * (h + .1), c + s * (w / 2 + .1) + n * (h + .1), .25, .2, HULL)


def shops_(k, r, W, z, which=AMBER, share=.75):
    """The ground floor on the street: one lit window after another, a white canopy over them."""
    for a, b, lo, *_ in W:
        l = math.dist(a, b)
        with k.wall(a, b):
            if not k.near:
                if l > 6 and r.random() < share:
                    with kept(k):
                        sheet(k, (0, z + .3, .3), (l, 0, 0), (0, 2.8, 0), STALL if k.lod == 1 else TUBE, r.randrange(8) if k.lod == 1 else which, (l, 3.4))
                continue
            n = max(1, round(l / 7))
            for i in range(n):
                x0, x1 = l * i / n + .25, l * (i + 1) / n - .25
                if r.random() < share:
                    sheet(k, (x0, z + .15, .1), (x1 - x0, 0, 0), (0, 3.2, 0), STALL, r.randrange(8), (x1 - x0, 3.6))
            raw(k, [(0, z + 3.5, 0), (l, z + 3.5, 0), (l, z + 3.6, 1.5), (0, z + 3.6, 1.5), (0, z + 3.85, 1.5), (l, z + 3.85, 1.5), (l, z + 3.85, 0), (0, z + 3.85, 0)], [((0, 1, 2, 3), HULL, 0, None), ((3, 2, 5, 4), HULL, 0, None), ((4, 5, 6, 7), HULL, 0, None)])


def hunk(k, o, z0, z1, wall=WATER, top=ROOF):
    """From afar: an outline drawn up, no bottom; z1 may be a list, a height to each corner."""
    n = len(o)
    t = z1 if isinstance(z1, (list, tuple)) else [z1] * n
    with kept(k):
        raw(k, [(*p, z0) for p in o] + [(*p, h) for p, h in zip(o, t)], [((i, (i + 1) % n, n + (i + 1) % n, n + i), wall, 0, None) for i in range(n)] + [(tuple(range(n, 2 * n)), top, 0, None)])


# ---- The blocks ----

def gradin1(k, p, s):
    """The canyon: two slopes of glass face each other over a street that turns in chevrons; the terraces follow it, storey after
    storey, from the shops to the sky; ways of glass and two houses of cells cross over it."""
    r = random.Random(s * 7 + 811)
    podium(k, ALL, Z, FULL, r, WATER, HOUSE)
    X, Y = spaced(-49, 49, 28), spaced(-49, 49, 14)
    bend = (5, 3, 1, -1, -3, -5, -5, -3, -1, 1, 3, 5, 5, 3)
    top = ((12, 12, 10, 10, 10, 12, 12, 9, 9, 11, 11, 12, 12, 10), (9, 11, 11, 12, 12, 10, 10, 12, 12, 12, 9, 9, 11, 11))

    def H(i, j):
        d = i - 13.5 - bend[j]
        e = abs(d) - 1.6
        g = 0 if e < .9 else min(int(e), top[d > 0][j])
        # (From further off two storeys a step.)
        return g if k.near or g < 2 else g // 2 * 2
    with laid(k):
        if k.far:
            for m in (-1, 1):
                for y0, y1, b0, b1 in ((-49, -7, 18, -18), (-7, 32, -18, 18), (32, 49, 18, 10)):
                    o = [(b0 + m * 7, y0), (m * 49, y0), (m * 49, y1), (b1 + m * 7, y1)]
                    hunk(k, o if m > 0 else o[::-1], Z, [Z + 5, 60 if b0 * m > 0 else 76, 60 if b1 * m > 0 else 76, Z + 5], WATER, BANDS)
            for y0, y1, b0, b1 in ((-49, -7, 18, -18), (-7, 32, -18, 18), (32, 49, 18, 10)):
                with kept(k):
                    raw(k, [(b0 - 3, y0, Z + .6), (b0 + 3, y0, Z + .6), (b1 + 3, y1, Z + .6), (b1 - 3, y1, Z + .6)], [((0, 1, 2, 3), HULL, 0, None)])
                    lit_(k, WHITE)
            return
        C = town(X, Y, H)
        V = walls(C)
        W, R = runs(V), roofs(C, X, Y, lambda c: ROOF if c[2] >= 9 else DECK)
        shell(k, Z, W, R)
        rims(k, r, Z, W, share=.34)
        low = [w for w in W if w[2] == 0 and max(abs(w[0][0]), abs(w[1][0])) < 30 and abs(w[0][1] + w[1][1]) < 97]
        plugs(k, r, Z, [w for w in W if w not in low], lambda p_, l, q: chess(p_, l, q), (1.4, 1.4, 2.0), deep=2.0, few=(.06, .3), at_home=.48)
        shops_(k, r, low, Z)
        plugs(k, r, Z, [(a, b, 1, hi, c, f) for a, b, lo, hi, c, f in low if hi > 1], chess, deep=2.0)
        tops(k, r, Z, R, 6.5, 9)
        # The street: a line of light that bends with it.
        for i in range(14):
            x = lerp(-49, 49, (bend[i] + 14) / 28)
            with kept(k):
                y = (bend[max(i - 1, 0)] + bend[min(i + 1, 13)] - 2 * bend[i]) * 0 + 1.75 * (bend[min(i + 1, 13)] - bend[max(i - 1, 0)])
                for m in k.by((-1, 1), (0,), ()):
                    w = k.by(.28, .8, 1)
                    q = [(x - y / 2 + m * 2.6 - w, Y[i], Z + .2), (x - y / 2 + m * 2.6 + w, Y[i], Z + .2), (x + y / 2 + m * 2.6 + w, Y[i + 1], Z + .2), (x + y / 2 + m * 2.6 - w, Y[i + 1], Z + .2)]
                    raw(k, q, [((0, 1, 2, 3), HULL, 0, None)])
                    lit_(k, HOUSE)
        for j, l in ((2, 6), (12, 5)):
            c = lerp(-49, 49, (bend[j] + 14) / 28)
            e = 3.5 * (l + 1.4)
            y = (Y[j] + Y[j + 1]) / 2
            bridge_to(k, (c - e, y), (c + e, y), Z + F * l, 3.0, 3.4, HOUSE)
        # Two houses of cells thrown across.
        for j, l, h in ((7, 5, 2),):
            c = lerp(-49, 49, (bend[j] + 14) / 28)
            e = 3.5 * (l + 1.2)
            Q = [(rect(c - e, c + e, Y[j] + .3, Y[j + 1] - .3), l, l + h, None)]
            q = walls(Q)
            shell(k, Z, q, roofs(Q), Q)
            rims(k, r, Z, q, share=1)
            plugs(k, r, Z, q, chess, (1.1,), few=(.5, .5), at_home=.7)
        for m, j in ((-1, 11), (1, 6)):
            c = lerp(-49, 49, (bend[j] + 14) / 28)
            y = Y[j] if m > 0 else Y[j + 1]
            lift(k, (c + m * 7.5, y, Z + 5), (c + m * 3.5 * 12.6, y, Z + F * 11 + 1.6))


def gradin2(k, p, s):
    """The square on edge: terraces of cells go down like a flight of cubes from the four corners of the block to a lozenge of lit
    water; each step is a square drawn cornerwise, so that no terrace is longer than one dwelling."""
    r = random.Random(s * 7 + 822)
    podium(k, ALL, Z, FULL, r, PLATES, HOUSE)
    n = 14
    X = spaced(-49, 49, n)
    q = random.Random(s * 5 + 2)
    more = {(i, j): q.choice((0, 0, 0, 0, 0, 0, 0, 1)) for i in range(n) for j in range(n)}

    def H(i, j):
        d = abs(i - 6.5) + abs(j - 6.5)
        if d < 4.5:
            return 0
        if i in (6, 7) or j in (6, 7):
            # Four ways in, one storey up every other step.
            return max(0, int((d - 5) / 2))
        g = int(d - 3)
        # (Lower toward -y: the sun comes in.)
        g = min(g, 7 + (j > 6) * 3 + (i > 6))
        return max(1, g + (more[i, j] if g > 4 else 0))
    with laid(k):
        if k.far:
            for sx, sy, h in ((-1, -1, 60), (1, -1, 64), (1, 1, 78), (-1, 1, 76)):
                o = [(sx * 49, sy * 49), (sx * 49, sy * 7), (sx * 7, sy * 7), (sx * 7, sy * 49)]
                t = [h, h - 4, Z + 3, h - 4]
                hunk(k, o if sx * sy < 0 else o[::-1], Z, t if sx * sy < 0 else t[::-1], WATER, BANDS)
            for o in ([(-7, -49), (7, -49), (7, -7), (-7, -7)], [(-7, 7), (7, 7), (7, 49), (-7, 49)], [(-49, -7), (-7, -7), (-7, 7), (-49, 7)], [(7, -7), (49, -7), (49, 7), (7, 7)]):
                hunk(k, o, Z, [Z + (1 if max(abs(x), abs(y)) < 9 else 16) for x, y in o])
            with kept(k):
                raw(k, [(-20, 0, Z + 5.2), (0, -20, Z + 5.2), (20, 0, Z + 5.2), (0, 20, Z + 5.2)], [((0, 1, 2, 3), HULL, 0, None)])
                lit_(k, ICE)
            return
        C = town(X, X, H)
        W = runs(walls(C), lambda c: BANDS if (c[3][0] > 6) == (c[3][1] > 6) and max(c[3]) in (13,) else WATER)
        R = roofs(C, X, X, lambda c: DECK if c[2] < 6 else ROOF)
        shell(k, Z, W, R)
        # (Every third step of it runs lit all round: lozenge in lozenge.)
        rims(k, r, Z, W, share=lambda c: abs(abs(c[3][0] - 6.5) + abs(c[3][1] - 6.5) - 8) % 3 < .5, tall=6)
        court = [w for w in W if w[2] == 0 and max(abs(w[0][0]), abs(w[0][1]), abs(w[1][0]), abs(w[1][1])) < 30]
        shops_(k, r, court, Z)
        inner = [w for w in W if w not in court and max(abs(w[0][0] + w[1][0]), abs(w[0][1] + w[1][1])) < 97]
        plugs(k, r, Z, [(a, b, 1, hi, c, f) for a, b, lo, hi, c, f in court if hi > 1] + inner, lambda p_, l, q: r.random() < .8, (1.6, 1.6, 3.0), wide=0, at_home=.55, few=(.10, .5))
        plugs(k, r, Z, [w for w in W if w not in court and w not in inner], stairs_, (1.5,), wide=.3, few=(.05, .3))
        tops(k, r, Z, R, 5.5, 5, ("sun", "pool", "sun", "hut", "glass", "cool"))
        # The lozenge of water, lit from its bottom, three rings of light on its edge.
        for R0, h in ((26.0, .5), (20.0, .9)):
            o = [(-R0, 0), (0, -R0), (R0, 0), (0, R0)]
            with kept(k):
                hunk(k, o, Z, Z + h, HULL, DECK)
                hem(k, o, Z + h, k.by(.14, .35, 1), HOUSE)
        with kept(k):
            raw(k, [(-18.4, 0, Z + 1.0), (0, -18.4, Z + 1.0), (18.4, 0, Z + 1.0), (0, 18.4, Z + 1.0)], [((0, 1, 2, 3), HULL, 0, None)])
            s_ = k.heaps[k.into][-1]
            s_.f = [((0, 1, 2, 3), ENGINE, 1, coded(TUBE * 17 + POOL, [(0, 0), (20, 0), (20, 20), (0, 20)]))]
            if k.near:
                # A small island, a lamp on it, a way to it.
                hunk(k, rect(-2.4, 2.4, -2.4, 2.4), Z, Z + 1.5, HULL, DECK)
                hunk(k, rect(-1.0, 1.0, -17.5, -2.4), Z, Z + 1.4, HULL, DECK)
                k.box(-.35, .35, -.35, .35, Z + 1.4, Z + 13, TRIM)
                for u in (4, 7, 10):
                    hem(k, rect(-1.2, 1.2, -1.2, 1.2), Z + u, .12, HOUSE)


def gradin3(k, p, s):
    """The winding hill: a street of terraces that climbs in a square spiral, a storey a house, from the edge of the block to a shaft of
    glass; every roof is the next one's doorstep."""
    r = random.Random(s * 7 + 833)
    podium(k, ALL, Z, FULL, r, STONE, HOUSE)
    n = 14
    X = spaced(-49, 49, n)

    def climb(i, j):
        """How far along the spiral a column is: rings two columns wide, from the corner -x -y round by +x."""
        a, b = i // 2, j // 2
        q = min(a, b, 6 - a, 6 - b)
        m = 6 - 2 * q
        if m == 0:
            return 99
        x, y = a - q, b - q
        t = x if y == 0 and x < m else m + y if x == m and y < m else 2 * m + m - x if y == m and x > 0 else 3 * m + m - y
        return sum(4 * (6 - 2 * e) for e in range(q)) + t

    def H(i, j):
        c = climb(i, j)
        if c == 99:
            return 15
        # (Inside a house one column in four a storey lower: a terrace of its own.)
        return max(1, 2 + int(c * .262) - ((i + 2 * j + c) % 4 == 0 and c % 2))
    with laid(k):
        if k.far:
            ring_ = [(-49, -49), (49, -49), (49, 49), (-49, 49)]
            for R0, z0, t in ((49, Z, (30, 38, 45, 52)), (35, Z + 6, (54, 60, 64, 68)), (21, Z + 20, (76, 78, 82, 84))):
                hunk(k, [(x / 49 * R0, y / 49 * R0) for x, y in ring_], z0, list(t), WATER, BANDS)
            hunk(k, rect(-7, 7, -7, 7), 60, 86, WATER)
            for m in (0, 1):
                strip(k, [((7.4, -7.4)[m], 0, 70), ((7.4, -7.4)[m], 0, 85)], ((1, -1)[m], 0, 0), 3, WHITE)
            return
        C = [c for c in town(X, X, H) if c[2] < 15]
        core = [(rect(-7, 7, -7, 7), 0, 15, None)]
        W = runs(walls(C), lambda c: BANDS if climb(*c[3]) % 7 == 3 else WATER)
        R = roofs(C, X, X, lambda c: ROOF)
        shell(k, Z, W, R, (), lambda c: BANDS if climb(*c[3]) % 7 == 3 else WATER)
        # (The outer edge of the way is lit from the foot to the head: that is what winds.)
        rims(k, r, Z, W, share=lambda c: min(*c[3], 13 - c[3][0], 13 - c[3][1]) % 2 == 0, tall=6)
        plugs(k, r, Z, W, pairs, (1.5, 2.4), wide=.25, few=(.07, .3), at_home=.5)
        tops(k, r, Z, R, 6.5, None, ("sun", "glass", "sun", "hut", "cool", "sun", "pool"))
        # The shaft: glass from its foot to its head, a line of light up each corner, a lamp for a hat.
        shell(k, Z, walls(core), roofs(core))
        V = [(a, b, 11 + i % 2, 15, c, f) for i, (a, b, _, _, c, f) in enumerate(walls(core))]
        plugs(k, r, Z, V, chess, (1.6,), wide=0, few=(.6, .6), at_home=.7)
        with kept(k):
            for x, y in ((-7, -7), (7, -7), (7, 7), (-7, 7)):
                k.box(x - .5, x + .5, y - .5, y + .5, Z + 36, 85.4, HULL)
                strip(k, [(x * 1.09, y * 1.09, Z + 38), (x * 1.09, y * 1.09, 85)], (x, y, 0), k.by(.4, .55, 1), HOUSE)
            stand(k, -7.6, 7.6, -7.6, 7.6, 84, 84.7, HULL)
            stand(k, -4.6, 4.6, -4.6, 4.6, 84.7, 87.6, WATER, HULL)
            hem(k, rect(-7.6, 7.6, -7.6, 7.6), 84.9, k.by(.14, .3, 1), HOUSE)



def gradin4(k, p, s):
    """The crossed bars: four long houses of cells laid two over two like timber, their ends out over the canyons, on feet of terraces;
    between them, under a roof of glass, the market."""
    r = random.Random(s * 7 + 844)
    podium(k, ALL, Z, FULL, r, BANDS, HOUSE)
    # (x0, x1, y0, y1, from, to)
    bars = [(-50.4, 42, -35, -21, 4, 7), (-42, 50.4, 21, 35, 3, 6), (-35, -21, -42, 50.4, 8, 12), (21, 35, -50.4, 42, 7, 10)]
    with laid(k):
        if k.far:
            for a, b, c, d, lo, hi in bars:
                with kept(k):
                    k.box(a, b, c, d, Z + F * lo, Z + F * hi + (2.8 if lo > 5 else 0), WATER, ROOF)
            for x in (-1, 1):
                for y in (-1, 1):
                    hunk(k, rect(x * 28 - 14, x * 28 + 14, y * 28 - 14, y * 28 + 14), Z, Z + 9, BANDS)
            with kept(k):
                glow(k, -12, 12, -12, 12, Z + 6, AMBER)
            for a, b, c, d, lo, hi in bars[2:]:
                glow(k, (a + b) / 2 - 1.5, (a + b) / 2 + 1.5, c, d, Z + F * hi + .5, WHITE)
            return
        paved(k, ALL, Z)
        for i, (a, b, c, d, lo, hi) in enumerate(bars):
            v = b - a > 20
            # A bar steps at its ends: its last cells a storey or two short, above or below.
            m = 13
            X, Y = (spaced(a, b, m), [c, (c + d) / 2, d]) if v else ([a, (a + b) / 2, b], spaced(c, d, m))
            q = random.Random(s * 3 + i)
            cut = [q.choice((0, 0, 0, 1)) for _ in range(2 * m)]

            def H(x, y):
                e, f = (x, y) if v else (y, x)
                g = min(e, m - 1 - e)
                return hi - max((2, 1, 0)[min(g, 2)] if (e < 3) == (i % 2 == 0) else 0, cut[e + m * f] if e % 13 not in (2, 10) else 0)
            Q = town(X, Y, H, lo)
            U_ = walls(Q)
            W, R = runs(U_), roofs(Q, X, Y)
            shell(k, Z, W, R, [(rect(a, b, c, d), lo, hi)])
            rims(k, r, Z, W, share=.5 if i > 1 else .3)
            plugs(k, r, Z, W, (chess, pairs, chess, pairs)[i], (1.5,), at_home=.6, few=(.22, .42), wide=.35, u=7.1)
            tops(k, r, Z, R, 5.5, None, ("sun", "cool", "glass", "pool", "sun", "hut"))
            if i > 1:
                # The walk on its back, from end to end.
                with kept(k):
                    glow(k, (a + b) / 2 - k.by(.3, .8, 1), (a + b) / 2 + k.by(.3, .8, 1), c + 22, d - 22, Z + F * hi + 1.4, HOUSE)
            # Its belly: a line of light from end to end.
            h = Z + F * lo - .1
            if not k.near:
                continue
            e = ((a + .6, b - .6, (c + d) / 2 - .3, (c + d) / 2 + .3) if v else ((a + b) / 2 - .3, (a + b) / 2 + .3, c + .6, d - .6))
            raw(k, [(e[0], e[3], h), (e[1], e[3], h), (e[1], e[2], h), (e[0], e[2], h)], [((0, 1, 2, 3), HULL, 0, None)])
            lit_(k, WHITE)
        # The feet: under each crossing a small hill of terraces.
        for i, (x, y, h) in enumerate(((-28, -28, 4), (28, -28, 4), (28, 28, 3), (-28, 28, 3))):
            X, Y = spaced(x - 21, x + 21, 6), spaced(y - 21, y + 21, 6)
            sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)

            def H(a, b):
                u, v = (a - 2.5) * sx, (b - 2.5) * sy
                if max(abs(u), abs(v)) < 1:
                    return h
                # (Open toward the market, two storeys of steps outside.)
                if min(u, v) < -1:
                    return 0
                return 2 if max(u, v) < 2 else 1 + ((a + b) % 2 if min(u, v) < 2 else 0)
            Q = town(X, Y, H)
            W, R = runs(walls(Q)), roofs(Q, X, Y)
            shell(k, Z, W, R)
            rims(k, r, Z, W, share=.25)
            inner = [w for w in W if w[2] == 0 and max(abs(w[0][0] + w[1][0]), abs(w[0][1] + w[1][1])) < 90]
            shops_(k, r, inner, Z, AMBER, .8)
            plugs(k, r, Z, [w for w in W if w not in inner] + [(a, b, 1, hi, c, f) for a, b, lo, hi, c, f in inner if hi > 1], stairs_, (1.4,), few=(.12, .25))
            tops(k, r, Z, R, 5.5, None, ("sun", "glass", "cool", "sun", "pool")[i % 2:])
        # In the four bays between the feet, on the canyon: two rows of small houses, a lane between, one to three storeys.
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                X, Y = [-14, -9.3, -4.6, 0, 4.6, 9.3, 14], [-49, -42.5, -40, -33.5, -27]
                Q = town(X, Y, lambda a, b: 0 if b == 1 else (1, 2, 1, 3, 2, 1)[(a + 2 * b + i) % 6] if b < 3 else (1, 0, 1, 1, 0, 1)[a])
                W, R = runs(walls(Q)), roofs(Q, X, Y)
                shell(k, Z, W, R)
                rims(k, r, Z, W, share=.4)
                plugs(k, r, Z, W, chess, (1.0,), u=4.7, wide=.3, few=(.06, .3), at_home=.9)
                tops(k, r, Z, R, 4.5, None, ("sun", "cool", "glass", "sun"))
                with kept(k):
                    glow(k, -14, 14, -41.25 - k.by(.3, .7, 1), -41.25 + k.by(.3, .7, 1), Z + .25, AMBER)
        # The shafts at the crossings, out over the upper bars.
        for x, y, h in ((-28, -28, 13), (28, -28, 11), (28, 28, 11), (-28, 28, 13)):
            with kept(k):
                stand(k, x - 3, x + 3, y - 3, y + 3, Z + 24, Z + F * h, WATER, HULL)
                hem(k, rect(x - 3.1, x + 3.1, y - 3.1, y + 3.1), Z + F * h - .4, k.by(.14, .35, 1), HOUSE)
        # The market: roofs of glass over it, seven metres up, on white posts.
        for i in range(3):
            for j in range(3):
                x, y = -14 + 14 * i, -14 + 14 * j
                q = (x - 6.2, x + 6.2, y - 6.2, y + 6.2)
                if (i, j) == (1, 1):
                    with kept(k):
                        on_roof(k, r, q, Z, "pool")
                    continue
                h = Z + (5.2, 7.0)[(i + j) % 2]
                with kept(k):
                    stand(k, *q, h - .5, h, HULL)
                    sheet(k, (q[0] + .6, q[2] + .6, h + .08), (11.2, 0, 0), (0, 11.2, 0), STALL, r.randrange(8), (11.2, 11.2)) if (i + j) % 2 else glow(k, q[0] + .6, q[1] - .6, y - .4, y + .4, h + .08, AMBER)
                if k.near:
                    for e in (-1, 1):
                        for f in (-1, 1):
                            k.box(x + e * 5.6 - .2, x + e * 5.6 + .2, y + f * 5.6 - .2, y + f * 5.6 + .2, Z, h - .5, HULL)
                            less(k, 0, 1)
                    for e in (-1, 1):
                        c = (x - 5.4, x + 5.4, y + e * 3.2 - 1.3, y + e * 3.2 + 1.3)
                        stand(k, *c, Z, Z + 3.2, HULL)
                        for a, b in (((c[0], c[2]), (c[1], c[2])), ((c[1], c[3]), (c[0], c[3]))):
                            with k.wall(a, b):
                                sheet(k, (.3, Z + .2, .08), (10.2, 0, 0), (0, 2.7, 0), STALL, r.randrange(8), (10.2, 3.2))


def gradin5(k, p, s):
    """The scissors: the block is cut in two along a lit lane; one half climbs from the west to the east, the other from the east to the
    west, fifteen storeys; where one ends the other's flank stands over it, all cells."""
    r = random.Random(s * 7 + 855)
    podium(k, ALL, Z, FULL, r, WATER, HOUSE)
    X = spaced(-49, 49, 28)
    Y = [-49, -42, -35, -28, -21, -14, -7, -2.6, 2.6, 7, 14, 21, 28, 35, 42, 49]
    q = random.Random(s * 5 + 5)
    step = [q.choice((0, 0, 1, 2)) for _ in range(16)]

    def H(i, j):
        if j == 7:
            return 0
        e = i if j < 7 else 27 - i
        # (Houses two rows wide, each a little before or behind the next.)
        g = 1 + int(max(0, e - step[j // 2 if j < 7 else 8 + j // 2]) * .54)
        return min(g, 14 + (j // 2) % 2)
    with laid(k):
        if k.far:
            for y0, y1, m in ((-49, -3, 1), (3, 49, -1)):
                o = rect(-49, 49, y0, y1)
                hunk(k, o, Z, [Z + 4 if x * m < 0 else 83 for x, y in o], WATER, BANDS)
            with kept(k):
                glow(k, -49, 49, -2.4, 2.4, Z + 1, WHITE)
            for y, m in ((-26, 1), (26, -1)):
                strip(k, [(-44 * m, y, Z + 8), (45 * m, y, 83)], (-.5 * m, 0, 1), 2.4, HOUSE)
            return
        C = town(X, Y, H)
        W = runs(walls(C), lambda c: WATER)
        R = roofs(C, X, Y, lambda c: DECK if c[2] < 13 else ROOF)
        shell(k, Z, W, R)
        rims(k, r, Z, W, share=.32)
        lane = [w for w in W if max(abs(w[0][1]), abs(w[1][1])) < 3]
        side = [w for w in W if abs(w[0][1] - w[1][1]) < .1 and w not in lane]
        rest = [w for w in W if w not in lane and w not in side]
        plugs(k, r, Z, [w for w in rest if abs(w[0][0]) < 48.9], lambda *_: r.random() < .5, (1.4, 2.2, 3.4), at_home=.5, few=(.2, .36), deep=4)
        plugs(k, r, Z, [w for w in rest if abs(w[0][0]) >= 48.9], pairs, (1.6,), wide=.5, few=(.14, .35))
        plugs(k, r, Z, side, chess, (1.3,), few=(.08, .2), at_home=.4, u=7)
        # (The lane is five metres wide: flush there, but for what stands over the lower half.)
        shops_(k, r, [w for w in lane if w[2] == 0], Z)
        plugs(k, r, Z, [(a, b, max(1, lo), hi, c, f) for a, b, lo, hi, c, f in lane if hi > 1], chess, (.9, 1.2), few=(.16, .3), at_home=.6)
        tops(k, r, Z, R, 6.5, None, ("sun", "glass", "sun", "cool", "pool", "hut"))
        with kept(k):
            glow(k, -48.6, 48.6, -k.by(.3, .8, 1), k.by(.3, .8, 1), Z + .25, HOUSE)
        for y, m in ((-28, 1), (21, -1)):
            lift(k, (-41 * m, y, Z + 6.0), (45 * m, y, Z + 56.5))
        for x, l in ((-24.5, 4), (3.5, 7), (24.5, 4)):
            bridge_to(k, (x, -3.6), (x, 3.6), Z + F * l, 2.6, 3.2, HOUSE)


def gradin6(k, p, s):
    """The weave: a low town as dense as a cloth, houses of three to seven storeys that turn round small lit courts like the arms of a
    mill; every roof a step lower or higher than its neighbour, the pools and glass of the roofs its pattern."""
    r = random.Random(s * 7 + 866)
    podium(k, ALL, Z, FULL, r, PIERS, HOUSE)
    # Sixteen mills, four by four, three columns and a lane each: in each four arms of two columns round a court of one.
    X = []
    for i in range(4):
        a = -49 + 25.2 * i
        X += [a, a + 7.4, a + 14.8, a + 22.4]
    q = random.Random(s * 5 + 6)
    high = {}
    for a in range(4):
        for b in range(4):
            h = [3, 4, 5, 6]
            t = (a + b) % 4
            h = h[t:] + h[:t]
            high[a, b] = [e + (q.random() < .3) for e in h]

    def arm(i, j):
        a, b, u, v = i // 4, j // 4, i % 4, j % 4
        if u == 3 or v == 3:
            return None
        if (u, v) == (1, 1):
            return (a, b, 4)
        m = {(0, 0): 0, (1, 0): 0, (2, 0): 1, (2, 1): 1, (2, 2): 2, (1, 2): 2, (0, 2): 3, (0, 1): 3}[u, v]
        return (a, b, m)

    def H(i, j):
        e = arm(i, j)
        if e is None or e[2] == 4:
            return 0
        # (The arm's far end is a storey lower: a terrace to those above.)
        end = (i % 4, j % 4) in ((0, 0), (2, 0), (2, 2), (0, 2))
        return high[e[:2]][e[2]] - (1 if end and (i // 4 + e[2]) % 2 else 0) + (1 if (e[0], e[1], e[2]) in ((1, 2, 0), (2, 1, 2)) else 0)
    with laid(k):
        if k.far:
            for a in range(4):
                for b in range(4):
                    x, y = X[4 * a], X[4 * b]
                    h = high[a, b]
                    o = rect(x, x + 22.4, y, y + 22.4)
                    hunk(k, o, Z, [Z + F * e + 3 for e in h], WATER, ROOF)
            for i in range(3):
                x = X[4 * i + 3] + 1.4
                glow(k, x - 1, x + 1, -49, 49, Z + 14, WHITE)
                glow(k, -49, 49, x - 1, x + 1, Z + 14.4, WHITE)
            return
        C = town(X, X, H)
        kind = lambda c: (WATER, WATER, BANDS, WATER, PLATES)[(3 * arm(*c[3])[0] + arm(*c[3])[1] + 2 * arm(*c[3])[2]) % 5]
        W = runs(walls(C), kind)
        R = roofs(C, X, X)
        shell(k, Z, W, R, (), kind)
        rims(k, r, Z, W, share=.3, tall=9)
        ground = [w for w in W if w[2] == 0 and max(abs(w[0][0] + w[1][0]), abs(w[0][1] + w[1][1])) < 95]
        shops_(k, r, ground, Z, AMBER, .5 if k.near else .25)
        outer = [w for w in W if w not in ground]
        plugs(k, r, Z, outer, pairs, (1.5,), u=7.4, few=(.12, .25))
        plugs(k, r, Z, [(a, b, 1, hi, c, f) for a, b, lo, hi, c, f in ground if hi > 1], chess, (.7, 1.0), u=7.4, few=(.05, .16), at_home=.5)
        tops(k, r, Z, R, 5.5, None, ("sun", "glass", "sun", "cool", "hut", "sun", "pool"))
        for i in range(3):
            # The lanes: a line of light in each.
            x = X[4 * i + 3] + 1.4
            w = k.by(.3, .7, 1)
            with kept(k):
                glow(k, x - w, x + w, -49, 49, Z + .2, HOUSE)
                glow(k, -49, 49, x - w, x + w, Z + .3, HOUSE)
        for a in range(4):
            for b in range(4):
                # A court to each mill: lit water or a lit floor.
                o = (X[4 * a + 1] + .6, X[4 * a + 2] - .6, X[4 * b + 1] + .6, X[4 * b + 2] - .6)
                with kept(k):
                    if (a + b) % 2:
                        on_roof(k, r, o, Z, "pool")
                    else:
                        glow(k, o[0] + .8, o[1] - .8, o[2] + .8, o[3] - .8, Z + .4, WHITE)
        for (x, y), v, l in (((X[3], X[5] + 3.7), 1, 3), ((X[7], X[9] + 3.7), 1, 3), ((X[11], X[1] + 3.7), 1, 3), ((X[1] + 3.7, X[7]), 0, 3), ((X[9] + 3.7, X[11]), 0, 3), ((X[13] + 3.7, X[3]), 0, 3)):
            e = (x + 2.8, y) if v else (x, y + 2.8)
            bridge_to(k, (x, y), e, Z + F * (l - 1), 2.4, 3.0, HOUSE)
