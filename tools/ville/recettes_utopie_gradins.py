"""Style "utopie", homes in steps made of cells (sortes.py: gradin1 to gradin6): nothing square here. The terraces bend round a stream, a
pond, a hill; on every one of them stand pods of pale composite, arched like an eyelid over their window, drawn out of storeys that run
behind balconies; the edges are planted, the bottom of each valley shines.

The columns are those of recettes_verre_gradins.py (`walls`, `runs`, `shell`), but of any outline: `net` makes them from a sheet of
points, bent as one likes, `clip` cuts them at the edge of the block."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, WATER, lerp, ring
from mathutils import Vector
from recettes_acier import kept
from recettes_neon import coded, laid, less, stand
from recettes_utopie import AMBER, CYAN, INSIDE, LEAVES, WARM, cut, gorge, halo, leaf, lit, pool, street, tree
from recettes_verre import one, raw, strip
from recettes_verre_gradins import runs, shell, walls

F = 4.0
Z = 24
E = 49.4
FULL = 90


# ---- Words: columns of any outline ----

def round_way(o):
    """An outline without its double points, turning left; None if nothing is left of it."""
    p = [q for i, q in enumerate(o) if math.dist(q, o[i - 1]) > .05]
    if len(p) < 3:
        return None
    a = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    return None if abs(a) < 2 else p if a > 0 else p[::-1]


def net(P, H, low=0):
    """Columns on a bent sheet of points P[i][j]: H(i, j) storeys each."""
    out = []
    for i in range(len(P) - 1):
        for j in range(len(P[0]) - 1):
            h = H(i, j)
            o = round_way([P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]) if h > low else None
            if o:
                out.append((o, low, h, (i, j)))
    return out


def clip(o, e=E):
    """What of a convex outline is on the block."""
    for k_, s in ((0, 1), (0, -1), (1, 1), (1, -1)):
        q = []
        for a, b in zip(o, o[1:] + o[:1]):
            u, v = e - s * a[k_], e - s * b[k_]
            if u >= 0:
                q.append(a)
            if (u < 0) != (v < 0):
                t = u / (u - v)
                q.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
        o = q
        if len(o) < 3:
            return None
    return round_way(o)


def polar(c, radii, n, a0=0.0, a1=TAU, squash=1.0):
    """A sheet of points round a centre."""
    return [[(c[0] + q * math.cos(lerp(a0, a1, j / n)), c[1] + q * squash * math.sin(lerp(a0, a1, j / n))) for j in range(n + 1)] for q in radii]


def tops_of(C, mat):
    return [(c[0], c[2], mat(c), c) for c in C]


def centre(o):
    return sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)


def dressed(W, mat):
    """The same walls, each of a matter of its own: mat(wall)."""
    return [(a, b, lo, hi, (*c[:4], mat((a, b, lo, hi, c, f))), f) for a, b, lo, hi, c, f in W]


def own(c):
    return c[4] if len(c) > 4 else BANDS


def strewn(k, r, z, taken, o=46, tries=200, size=(2.6, 4.4)):
    """On what is left of the ground: small domes, round ponds, trees, never one in another. taken: (x, y, radius)."""
    if k.far:
        return
    taken, n = list(taken), 0
    for i in range(tries):
        x, y, R = r.uniform(-o, o), r.uniform(-o, o), r.uniform(*size)
        if abs(x) + abs(y) > o * 1.83 or any(math.hypot(x - a, y - b) < R + c + .6 for a, b, c in taken):
            continue
        taken.append((x, y, R))
        n += 1
        if not k.near and n % 2:
            continue
        with kept(k):
            if n % 4 == 0:
                disc(k, x, y, z + .5, R * .85, None, 12)
                halo(k, R * .9, z + .4, k.by(12, 6, 6), k.by(.16, .35, 1), CYAN, (x, y))
            elif n % 4 == 2:
                disc(k, x, y, z + .3, R, LEAVES, 10)
                tree(k, x, y, z + .2, R * .62, r, 0)
            else:
                eye(k, x, y, z, R, r, (WARM, AMBER)[n % 2])


# ---- Words: pods, planted edges ----

def face(k, p, m):
    raw(k, p, [(tuple(range(len(p))), m, 0, None)])


def sheets(k, v, f):
    """Faces seen from both sides, or that share corners: each with points of its own."""
    raw(k, [v[i] for c, _ in f for i in c], [(tuple(range(n, n + len(c))), m, 0, None) for n, (c, m) in zip([sum(len(d) for d, _ in f[:i]) for i in range(len(f))], f)])


def shine(k, p, code, uv=None):
    face(k, p, TRIM)
    s = k.heaps[k.into][-1]
    s.f = [(s.f[0][0], ENGINE, 1, coded(code, uv or [((0, 0), (1, 0), (1, 1), (0, 1), (.5, .5), (.5, .2), (.2, .5), (.3, .3))[i % 8] for i in range(len(p))]))]


def window(k, x0, x1, y0, y1, d, r, on, arch=.8, strong=.05):
    """An arched window in the frame of a wall: dark, or someone's lamp on the ceiling."""
    a = min(arch, (x1 - x0) * .3)
    p = [(x0, y0, d), (x1, y0, d), (x1, y1 - a, d), (x1 - a, y1, d), (x0 + a, y1, d), (x0, y1 - a, d)] if k.near else [(x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d)]
    if not on:
        return face(k, p, WATER)
    if r.random() < strong:
        return shine(k, p, WARM)
    u, (l, h) = r.choice((0, 3.4)), r.choice(((5.4, 7.9), (4.6, 6.4), (4.4, 5.6)))
    shine(k, p, INSIDE + r.randrange(8), [(u + .1 + 2.3 * (q[0] - x0) / (x1 - x0), l + (h - l) * (q[1] - y0) / (y1 - y0)) for q in p])


def pod(k, x0, x1, y, out, r, on, mat=STONE):
    """One dwelling: a pod of cast shell, its shoulders cut round, its front a little smaller than its back, hooded over the window."""
    a, b, c, d = x0 + .25, x1 - .25, y + .05, y + F - .25
    t = min(1.15, (b - a) * .24)
    e = k.by(.40, .5, .5)
    if k.near:
        o = [(a, c), (b, c), (b, d - t), (b - t, d), (a + t, d), (a, d - t)]
        s = .28
        q = [(a + s, c + .35), (b - s, c + .35), (b - s, d - t - .05), (b - t - .1, d - .05), (a + t + .1, d - .05), (a + s, d - t - .05)]
        # (The hood goes further out than the sill.)
        z = [out * .72, out * .72, out, out, out, out]
        v = [(*p, 0) for p in o] + [(*p, h) for p, h in zip(q, z)]
        raw(k, v, [((i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i), mat, 0, None) for i in range(6)] + [((6, 7, 8, 9, 10, 11), mat, 0, None)])
        g = lambda u, w: (u, w, lerp(out * .72, out, min(1, (w - c - .35) / max(.1, d - t - c - .4))) + .05)
        l, m, n, p = a + s + e, b - s - e, c + .35 + e, d - .05 - e
        f = t * .8
        w = [g(l, n), g(m, n), g(m, p - f), g(m - f, p), g(l + f, p), g(l, p - f)]
        if on and r.random() > .05:
            u, (lo, hi) = r.choice((0, 3.4)), r.choice(((5.4, 7.9), (4.6, 6.4), (4.4, 5.6)))
            shine(k, w, INSIDE + r.randrange(8), [(u + .1 + 2.3 * (q_[0] - l) / (m - l), lo + (hi - lo) * (q_[1] - n) / (p - n)) for q_ in w])
        elif on:
            shine(k, w, WARM)
        else:
            face(k, w, WATER)
        return
    v = [(a, c, 0), (b, c, 0), (b - .3, c, out), (a + .3, c, out), (a, d, 0), (b, d, 0), (b - .3, d, out), (a + .3, d, out)]
    raw(k, v, [((3, 2, 6, 7), mat, 0, None), ((2, 1, 5, 6), mat, 0, None), ((0, 3, 7, 4), mat, 0, None), ((7, 6, 5, 4), mat, 0, None)])
    window(k, a + .3 + e, b - .3 - e, c + e, d - e, out + .15, r, on)


def pods(k, r, z, W, rule, out=(1.4, 1.4, 2.0), u=6.0, at_home=.34, few=(.1, .3), gap=.05, painted=.07, deep=9.0):
    """Pods in the walls: rule(place along it, storey, dice) says which stand out; now and then an arched loggia alight."""
    if k.far:
        return
    for a, b, lo, hi, c, foot in W:
        l = math.dist(a, b)
        if l < 2.4:
            continue
        m = max(1, round(l / u))
        w = l / m
        p0 = c[3][1] if c[3] else 0
        with k.wall(a, b):
            for s in range(lo, hi):
                for i in range(m):
                    q, on, y = rule(p0 + i, s, r), r.random() < at_home, z + F * s
                    d = min(r.choice(out), deep if foot and s == lo else 9, w * .6)
                    if r.random() < gap:
                        q = -1
                    x0, x1 = w * i, w * (i + 1)
                    if q > 0:
                        if k.near or r.random() < few[0]:
                            with one(k):
                                pod(k, x0, x1, y, d, r, on, STONE if r.random() > painted else HULL)
                        elif on and r.random() < few[1]:
                            window(k, x0 + 1, x1 - 1, y + .7, y + 3.2, .2, r, True)
                    elif (q < 0 or on and r.random() < .5) and w > 3:
                        if k.near or r.random() < few[1]:
                            window(k, x0 + .6, x1 - .6, y + .3, y + 3.4, k.by(.07, .2, 0), r, True)


def chess(p, l, r):
    return (p + l) % 2


def turning(p, l, r):
    return (p + 2 * l) % 5 < 2


def sown(p, l, r):
    return r.random() < .42


def edges(k, r, z, W, green=.45, light=.16, which=CYAN, high=.85, out=.30, least=5.0, mat=STONE):
    """The lip of every terrace: a rounded band of cast stone, a planted trough on some, a line of light under others."""
    if k.far:
        return
    for a, b, lo, hi, c, _ in W:
        if hi < c[2]:
            continue
        l, h, g = math.dist(a, b), z + F * hi, green(c) if callable(green) else green
        with k.wall(a, b):
            if k.near:
                e = .10
                raw(k, [(-e, h - .8, out * .5), (l + e, h - .8, out * .5), (l + e, h + high, out), (-e, h + high, out), (l + e, h + high, -.30), (-e, h + high, -.30), (l, h, -.30), (0, h, -.30)],
                    [((0, 1, 2, 3), mat, 0, None), ((3, 2, 4, 5), mat, 0, None), ((5, 4, 6, 7), mat, 0, None)])
            elif l > least:
                face(k, [(0, h - .7, .25), (l, h - .7, .25), (l, h + high, .25), (0, h + high, .25)], mat)
            q = r.random()
            if q < g and l > 2.5 and (k.near or l > least and q < g * .6):
                # A hedge: its inner side, its crest, what hangs out over the lip.
                t, d = r.uniform(.5, 1.1), r.uniform(.3, 1.5)
                raw(k, [(.2, h + high - .1, -1.3), (l - .2, h + high - .1, -1.3), (l - .2, h + high + t, out * .4), (.2, h + high + t, out * .4), (l * .8, h - d, out + .15), (l * .15, h - d * .6, out + .15)],
                    [((3, 2, 1, 0), TRIM, 0, None), ((4, 2, 3, 5), TRIM, 0, None)])
                lit(k, LEAVES)
            elif q > 1 - light and l > 2.5 and (k.near or l > least):
                shine(k, [(0, h - 1.05, .12), (l, h - 1.05, .12), (l, h - k.by(.80, .3, 0), k.by(.12, .4, 1)), (0, h - k.by(.80, .3, 0), k.by(.12, .4, 1))], which)


def shops(k, r, W, z, share=.8, which=AMBER, high=3.1):
    """At the bottom of a valley: arches alight, one beside the other."""
    for a, b, lo, *_ in W:
        l = math.dist(a, b)
        if l < 2:
            continue
        with k.wall(a, b):
            if not k.near:
                if r.random() < share:
                    with kept(k):
                        shine(k, [(.2, z + .3, .3), (l - .2, z + .3, .3), (l - .2, z + high, .3), (.2, z + high, .3)], INSIDE + r.randrange(8), [(0, 4.4), (4, 4.4), (4, 7.9), (0, 7.9)])
                continue
            n = max(1, round(l / 5))
            for i in range(n):
                if r.random() < share:
                    window(k, l * i / n + .4, l * (i + 1) / n - .4, z + .1, z + high, .08, r, True, 1.0, .1)


# ---- Words: on the terraces ----

def garden(k, r, z, C, share=.5, size=(1.4, 2.2), least=0, few=.12):
    """Trees on some of the terraces."""
    if k.far:
        return
    most = max(c[2] for c in C)
    for o, _, h, *_ in C:
        if h < least or h > max(most - 2, 3) or r.random() > share * k.by(1, few, 0):
            continue
        x, y = centre(o)
        with kept(k):
            tree(k, x + r.uniform(-.5, .5), y + r.uniform(-.5, .5), z + F * h, r.uniform(*size) * k.by(1, 1.4, 1), r, r.choice((0, 0, 1, 2)))


def eye(k, x, y, z, R, r, which=CYAN, mat=SHELL):
    """A small dome of shell with an eye of light on top, a ring of light at its foot."""
    if k.far:
        k.lathe([(R, z - .1), (R * .8, z + R * .55), (0, z + R * .8)], 6, mat, (x, y))
        return less(k, -1)
    n = k.by(14, 7, 5)
    k.lathe([(R * 1.05, z - .1), (R * 1.05, z + .5), (R * .96, z + R * .30), (R * .72, z + R * .58), (R * .34, z + R * .76)] if k.near else [(R, z - .1), (R * .86, z + R * .45), (R * .34, z + R * .76)], n, [STONE, mat], (x, y), top=TRIM, flags=(1,))
    less(k, -2)
    if k.near:
        shine(k, [(*p, z + R * .76 + .06) for p in ring(x, y, R * .27, 8)], which)
        halo(k, R * 1.06, z + .35, n, .12, which, (x, y))


def disc(k, x, y, z, R, code, n=16, uv=None):
    """A level sheet of light, water or lawn."""
    n = k.by(n, 10, 6)
    o = ring(x, y, R, n)
    if code is None:
        return face(k, [(*p, z) for p in o], WATER)
    face(k, [(*p, z) for p in o], TRIM)
    s = k.heaps[k.into][-1]
    s.f = [(s.f[0][0], ENGINE, 1, coded(code, [(p[0], p[1]) for p in o] if code == LEAVES else [(0, 0)] * n if uv is None else uv))]


def ribbon(k, pts, w, z, code, mat=None):
    """A band laid along a way: light, or a matter."""
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i][:2]), Vector(pts[i + 1][:2])
        d0 = (Vector(pts[min(i + 1, len(pts) - 1)][:2]) - Vector(pts[max(i - 1, 0)][:2])).normalized()
        d1 = (Vector(pts[min(i + 2, len(pts) - 1)][:2]) - Vector(pts[i][:2])).normalized()
        n0, n1 = Vector((d0.y, -d0.x)) * w / 2, Vector((d1.y, -d1.x)) * w / 2
        p = [(*(a + n0), z), (*(b + n1), z), (*(b - n1), z), (*(a - n0), z)]
        if mat is None:
            shine(k, p, code)
        else:
            face(k, p, mat)


def arch_way(k, a, b, z0, z1, rise, w=2.6, which=WARM):
    """A bridge thrown from terrace to terrace: one bow of shell, a line of light under each hand."""
    n = k.by(8, 4, 1)
    a, b = Vector(a), Vector(b)
    p = [(*a.lerp(b, i / n), lerp(z0, z1, i / n) + rise * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    side = (b - a).normalized()
    s = Vector((side.y, -side.x, 0))
    with kept(k):
        k.beam(p, w, .8, STONE, tuple(s))
        for m in (-1, 1) if not k.far else ():
            q = [tuple(Vector(e) + s * m * (w / 2 - .1) + Vector((0, 0, .75))) for e in p]
            if k.near:
                k.beam(q, .22, 1.1, STONE, tuple(s))
            strip(k, [tuple(Vector(e) + s * m * (w / 2 + .04) - Vector((0, 0, .45 if k.near else -.2))) for e in p], tuple(s * m), k.by(.22, .5, 1), 0)
            lit(k, which)


def base(k, r, o, which=0, lines=(CYAN, WARM)):
    """The megablock: storeys behind pale belts, a few rooms and letters on its walls."""
    gorge(k, o, Z, FULL, which, body=True)
    with laid(k):
        street(k, o, 3, 21, r, 2, lines)


def far_net(k, C, wall=BANDS, top=ROOF):
    """From afar: few columns, no more than their skin."""
    shell(k, Z, runs(walls(C), lambda c: wall), tops_of(C, lambda c: top), (), lambda c: wall)


# ---- The blocks ----

def gradin1(k, p, s):
    """The meander: a stream winds through the block between two hillsides of terraces that bend with it, twelve storeys up on the outside
    of each bend, half as many inside; bows of shell cross it from garden to garden."""
    r = random.Random(s * 11 + 911)
    base(k, r, cut(-E, E, -E, E, 9), 0)
    m = k.by(16, 8, 4)
    mid = lambda t: 15 * math.sin(TAU * (t + .06) * 1.05)
    Y = [lerp(-49, 49, j / m) for j in range(m + 1)]
    w0, n = 7.5, k.by(17, 9, 3)
    step = 58.0 / n
    crest = random.Random(s * 3 + 1)
    cap = [crest.choice((10, 11, 12, 12)) for _ in range(8)]

    def side(e):
        P = [[(max(-49, min(49, mid(j / m) + e * (w0 + step * i))), Y[j]) for j in range(m + 1)] for i in range(n + 1)]

        def H(i, j):
            h = int(i * step / 3.45) + k.by(1, 2, 3)
            t = cap[(j * 8 // m + (3 if e > 0 else 0)) % 8]
            return min(h, t) if k.near else min(h // 2 * 2 if k.lod == 1 else h, 12)
        return net(P, H)
    way = [(mid(j / (2 * m)), lerp(-49, 49, j / (2 * m))) for j in range(2 * m + 1)]
    with laid(k):
        for e in (-1, 1):
            C = side(e)
            if k.far:
                far_net(k, C)
                continue
            W = dressed(runs(walls(C), lambda c: BANDS), lambda w: PIERS if min(abs(w[0][0]), abs(w[1][0])) > 48.9 else STONE if min(abs(w[0][1]), abs(w[1][1])) > 48.9 else BANDS)
            shell(k, Z, W, tops_of(C, lambda c: ROOF), (), own)
            low = [w for w in W if w[2] == 0 and max(abs(w[0][0]), abs(w[0][1]), abs(w[1][0]), abs(w[1][1])) < 48.9 or w[2] == 0 and abs(w[0][0] - mid(w[0][1] / 98 + .5)) < 9 and abs(w[1][0] - mid(w[1][1] / 98 + .5)) < 9]
            edges(k, r, Z, W, .5, .14)
            shops(k, r, low, Z)
            rest = [w for w in W if w not in low]
            inner = [w for w in rest if abs(w[0][0] + w[1][0]) < 97.5 and abs(w[0][1] + w[1][1]) < 97.5]
            pods(k, r, Z, [(a, b, max(1, lo), hi, c, f) for a, b, lo, hi, c, f in inner + low if hi > 1], sown, deep=1.7, few=(.05, .3))
            pods(k, r, Z, [w for w in rest if w not in inner], chess, few=(.05, .25))
            garden(k, r, Z, [c for c in C if c[2] >= 6], .22)
        with kept(k):
            ribbon(k, way[::k.by(1, 1, 2)], 8.0 if k.near else 9, Z + .25, None, WATER)
            for e in (-1, 1):
                w = k.by(.45, 1.3, 3)
                ribbon(k, [(x + e * 4.4, y) for x, y in way[::k.by(1, 1, 2)]], w, Z + k.by(.35, .5, 4.6 if e > 0 else 4.8), CYAN)
        if k.far:
            return
        for j, h, l in ((.10, 4, 1), (.40, 7, 2), (.70, 5, 1), (.92, 7, 2)):
            x, y = mid(j), lerp(-49, 49, j)
            q = w0 + 3.45 * (h - .5)
            arch_way(k, (x - q, y), (x + q, y), Z + F * h + .3, Z + F * h + .3, 2.4)
        for i in range(k.by(9, 5, 0)):
            j = (i + .5) / k.by(9, 5, 1)
            tree(k, mid(j) + (5.9 if i % 2 else -5.9), lerp(-47, 47, j), Z, r.uniform(1.0, 1.4), r, 1)


def gradin2(k, p, s):
    """The flower: six petals of terraces open round a pond, each highest in its middle, behind each a leaf of shell that bends over the
    last roofs; between the petals six ways in, planted, that go down to the water."""
    r = random.Random(s * 11 + 922)
    base(k, r, cut(-E, E, -E, E, 18), 2, (WARM, CYAN))
    n, rings = k.by(42, 24, 12), k.by(10, 5, 2)
    R = [lerp(15.5, 48.6, i / rings) for i in range(rings + 1)]
    P = polar((0, 0), R, n)

    def H(i, j):
        a = (j + .5) / n * 6 % 1            # across a petal, from one way in to the next
        q = math.sin(PI * a)
        if q < .36 and k.lod < 2:
            return 0 if i < rings * .75 else 1
        # (A petal is round at its end, and lower on its sides.)
        h = lerp(1, 10.6, (i + k.by(0, .5, .6)) / (rings - 1 + k.by(0, .5, 0)))
        c = 1 + 10.5 * min(1, (q - .20) * 1.45)
        return max(1, int(min(h, c)))
    with laid(k):
        C = net(P, H)
        if k.far:
            for c in range(6):
                a = TAU * (c + .5) / 6
                q = lambda R, d: (R * math.cos(a + d), R * math.sin(a + d))
                o = [q(17, -.36), q(17, .36), q(48, .40), q(48, -.40)]
                with kept(k):
                    v = [(*p_, Z) for p_ in o] + [(*p_, h) for p_, h in zip(o, (Z + 5, Z + 5, 60, 60))]
                    raw(k, v, [((0, 4, 5, 1), BANDS, 0, None), ((1, 5, 6, 2), BANDS, 0, None), ((2, 6, 7, 3), BANDS, 0, None), ((3, 7, 4, 0), BANDS, 0, None), ((4, 7, 6, 5), BANDS, 0, None)])
                    v = [(*q(45, -.30), 60), (*q(45, .30), 60), (*q(38, 0), 73)]
                    sheets(k, v, [((0, 1, 2), SHELL), ((2, 1, 0), SHELL)])
            with kept(k):
                disc(k, 0, 0, Z + 1, 14, CYAN)
            return
        W = dressed(runs(walls(C), lambda c: BANDS), lambda w: PIERS if math.hypot(*w[0]) > 48 and math.hypot(*w[1]) > 48 else BANDS if abs(math.hypot(*w[0]) - math.hypot(*w[1])) < .5 else STONE)
        shell(k, Z, W, tops_of(C, lambda c: ROOF), (), own)
        foot = [w for w in W if w[2] == 0 and math.hypot(*w[0]) < 17 and math.hypot(*w[1]) < 17]
        edges(k, r, Z, W, .42, .2, WARM, least=5.5)
        shops(k, r, foot, Z)
        outer = [w for w in W if math.hypot(*w[0]) > 48 and math.hypot(*w[1]) > 48]
        slope = [w for w in W if w not in foot and w not in outer and abs(math.hypot(*w[0]) - math.hypot(*w[1])) < .5]
        flank = [w for w in W if w not in foot and w not in outer and w not in slope]
        pods(k, r, Z, slope, sown, (1.4, 1.9), u=5.8, few=(.08, .4), deep=1.6)
        pods(k, r, Z, outer, turning, (1.6,), u=6.3, few=(.05, .3))
        pods(k, r, Z, flank, lambda *_: 0, few=(0, .2))
        garden(k, r, Z, [c for c in C if c[2] > 1], .10)
        for c in range(6):
            # The shell behind each petal: a sheet that rises from the wall outside and curls in over the terraces.
            a = TAU * (c + .5) / 6

            def f(u, v, a=a):
                e = (u - .5) * 2
                w = .36 * math.cos(e * PI / 2 * .8) + .06
                t = e * w * (1 - .72 * v ** 2.2) * 1.02
                q = 49.6 + 1.0 * math.sin(PI * v * .9) - 13 * v ** 2.4
                h = Z + 26 + 24 * math.sin(v * PI / 2) * (1 - .24 * e * e)
                return (q * math.cos(a + t), q * math.sin(a + t), h)
            with kept(k):
                leaf(k, f, k.by(8, 4, 2), k.by(7, 3, 2), .5, SHELL, STONE, HULL if c % 2 else STONE)
            # A runnel of light down the way in beside it.
            b = TAU * c / 6
            q = lambda R, d: (R * math.cos(b) - d * math.sin(b), R * math.sin(b) + d * math.cos(b))
            with kept(k):
                ribbon(k, [q(14, 0), q(34, 0)], k.by(.6, 1.2, 1), Z + .3, CYAN)
            for u in (20, 27) if k.near else (24,):
                for m in (-1, 1):
                    x, y = q(u, m * (1.5 + u * .035))
                    tree(k, x, y, Z, r.uniform(1.2, 1.6), r, 0)
        with kept(k):
            pool(k, ring(0, 0, 12.6, k.by(30, 12, 8)), Z, .8, .7)
            for R0 in (13.0, 6.2):
                halo(k, R0, Z + .9, k.by(30, 12, 8), k.by(.13, .3, 1), CYAN)
            # An island, a lamp like a bud.
            k.lathe([(4.6, Z), (4.6, Z + 1.0), (1.2, Z + 1.4), (.5, Z + 9), (1.5, Z + 11.5), (1.1, Z + 14), (0, Z + 16)], k.by(14, 8, 5), [STONE, STONE, STONE, SHELL, SHELL, SHELL], (0, 0), flags=(1,))
            for h, q in ((9.6, .95), (10.6, 1.4), (13.0, 1.5)):
                halo(k, q, Z + h, 10, k.by(.14, .3, 1), WARM)


def gradin3(k, p, s):
    """The hives: three round hills of pods, grown into one another, the tallest sixteen storeys; steep below and rounded above, a tree
    or a door on every ledge, a well of light down the heart of each."""
    r = random.Random(s * 11 + 933)
    base(k, r, cut(-E, E, -E, E, 9), 1)
    hives = ((-14, 13, 36.0, 15.4), (25, -20, 25.5, 11), (-25, -29, 21.5, 7.4), (34, 32, 16.5, 5.4))
    with laid(k):
        for q, (x, y, R, top) in enumerate(hives):
            n = k.by((26, 20, 18, 14)[q], (14, 11, 9, 7)[q], (6, 5, 4, 4)[q])
            m = k.by((7, 5, 4, 3)[q], (5, 4, 3, 2)[q], (3, 2, 1, 1)[q])
            core = R * .17
            P = polar((x, y), [lerp(R, core, i / m) for i in range(m + 1)], n)
            inside_ = lambda c, u: math.hypot(c[0] - hives[u][0], c[1] - hives[u][1]) < hives[u][2] * .985

            def H(i, j):
                f = lerp(R, core, (i + k.by(.25, .35, .55)) / m) / R
                h = max(1, round(top * math.sqrt(max(0, 1 - f * f * .98))))
                # (A ledge here and there: every third file a storey lower, turning as it climbs.)
                return max(1, h - (k.near and (j + i) % 4 == 0 and i > 0))
            C = net(P, H)
            C = [(clip(o, 49.3), a, b, t) for o, a, b, t in C]
            C = [c for c in C if c[0]]
            # (What is wholly within a taller neighbour is not built.)
            C = [c for c in C if not any(u < q and inside_(centre(c[0]), u) for u in range(4))]
            open_ = lambda w: not any(u != q and inside_(centre(w[:2]), u) and w[3] < 1 + hives[u][3] * math.sqrt(max(0, 1 - (math.dist(centre(w[:2]), hives[u][:2]) / hives[u][2]) ** 2)) for u in range(4))
            z = Z + .06 * q
            if k.far:
                far_net(k, C)
                k.lathe([(core * 1.3, z + F * top * .9), (core * 1.1, z + F * top + 2.4), (0, z + F * top + 3.4)], 5, [BANDS, SHELL], (x, y))
                less(k, -1)
                continue
            W = runs(walls(C), lambda c: BANDS if q != 1 else PIERS)
            shell(k, z, W, tops_of(C, lambda c: ROOF), (), lambda c: BANDS if q != 1 else PIERS)
            W = [w for w in W if open_(w)]
            edges(k, r, z, W, .46, .14, (CYAN, WARM, CYAN, WARM)[q], least=6)
            inner = [w for w in W if max(abs(w[0][0]), abs(w[0][1]), abs(w[1][0]), abs(w[1][1])) < 48.5]
            ground = [w for w in inner if w[2] == 0 and w[4][3][0] == 0]
            shops(k, r, ground, z, .55)
            pods(k, r, z, [(a, b, max(1, lo) if (a, b, lo, hi, c, f) in ground else lo, hi, c, f) for a, b, lo, hi, c, f in W], turning, (1.4, 1.4, 2.2), u=6.6, few=(.05, .25))
            garden(k, r, z, C, .10)
            # The well at the heart: a lantern under petals.
            h = z + F * round(top)
            with kept(k):
                k.lathe([(core * 1.02, h - 14), (core * 1.02, h + 1.6)], k.by(18, 8, 5), BANDS, (x, y), top=TRIM, flags=(1,))
                halo(k, core * 1.05, h + 1.8, k.by(18, 8, 5), k.by(.16, .35, 1), CYAN, (x, y))
                if q > 1:
                    eye(k, x, y, h + 1.5, core * 1.15, r)
            for i in range(k.by(6, 5, 0)) if q < 2 else ():
                a = TAU * i / k.by(6, 5, 1)
                e = lambda d, w, zz: (x + d * math.cos(a) - w * math.sin(a), y + d * math.sin(a) + w * math.cos(a), zz)
                t = min(core * 1.1, 87.8 - h)
                v = [e(core * 1.05, -core * .5, h), e(core * 1.05, core * .5, h), e(core * 1.45, core * .42, h + t * .55), e(core * 1.45, -core * .42, h + t * .55), e(core * .95, 0, h + t)]
                with kept(k):
                    sheets(k, v, [((0, 1, 2, 3), SHELL), ((3, 2, 1, 0), STONE), ((3, 2, 4), SHELL), ((4, 2, 3), STONE)])
        # What is left of the ground: lit ways, small gardens.
        with kept(k):
            for a, b in (((6, -49), (0, -14)), ((49, 8), (22, 8)), ((14, 49), (12, 38))):
                ribbon(k, [a, b], k.by(.5, 1.2, 3), Z + .3, AMBER)
        strewn(k, r, Z, [(x, y, R + 1) for x, y, R, _ in hives])


def gradin4(k, p, s):
    """The rings: two great rings of dwellings, three and four storeys thick, hang one through the other's height over a market among trees;
    they rest on five round hills of terraces."""
    r = random.Random(s * 11 + 944)
    base(k, r, cut(-E, E, -E, E, 9), 3, (AMBER, CYAN))
    great = (((-10.5, -8.5), 28.5, 39.5, 5, 8), ((9.5, 9.0), 28.0, 40.0, 9, 13))
    with laid(k):
        for i, (c, R0, R1, lo, hi) in enumerate(great):
            n = k.by(36, 20, 8)
            P = polar(c, [R0, (R0 + R1) / 2, R1] if not k.far else [R0, R1], n)

            def H(a, j):
                # (Its back goes up and down by one storey, in long waves; an inner terrace on half of it.)
                w = 0 if math.sin(TAU * j / n * 3 + i) > -.2 else 1
                return hi - (w if not k.far else 0) - (1 if a == i and k.lod < 2 and j * 4 // n % 2 == 0 else 0)
            C = net(P, H, lo)
            W = runs(walls(C), lambda c: BANDS)
            if k.far:
                # (Its hedges are gone: a little more height instead.)
                W = [(a, b, lo_, hi_ + .7, c_, f) for a, b, lo_, hi_, c_, f in W]
                C = [(o, lo_, hi_ + .7, t) for o, lo_, hi_, t in C]
            shell(k, Z, W, tops_of(C, lambda c: ROOF), C if not k.far else (), lambda c: BANDS)
            if k.far:
                with kept(k):
                    ribbon(k, [(c[0] + (R0 + R1) / 2 * math.cos(TAU * j / 8), c[1] + (R0 + R1) / 2 * math.sin(TAU * j / 8)) for j in range(9)], 2.2, Z + F * hi + 3.4, (WARM, CYAN)[i])
                continue
            edges(k, r, Z, W, .30, .5, (WARM, CYAN)[i], least=4)
            round_ = [w for w in W if abs(math.dist(w[0], c) - math.dist(w[1], c)) < .5]
            pods(k, r, Z, round_, turning, (1.4, 1.4, 1.9), u=6.4, few=(.05, .3), at_home=.42)
            garden(k, r, Z, C, .18)
            with kept(k):
                # Its belly: a line of light all round.
                m = (R0 + R1) / 2
                pts = [(c[0] + m * math.cos(-TAU * j / n), c[1] + m * math.sin(-TAU * j / n)) for j in range(n + 1)]
                for a, b in zip(pts, pts[1:]) if k.near else ():
                    d = (Vector(b) - Vector(a)).normalized() * .3
                    e = Vector((d.y, -d.x))
                    y = Z + F * lo - .12
                    shine(k, [(*(Vector(a) - e), y), (*(Vector(b) - e), y), (*(Vector(b) + e), y), (*(Vector(a) + e), y)], CYAN)
        # The hills that bear them: (place, radius, storeys, the shaft's).
        for i, (x, y, R, h, up) in enumerate(((-35, -31, 13.5, 4, 9), (30, -31, 15, 4, 5), (-34, 28, 15, 4, 9), (36, 32, 13, 4, 9), (37, 2, 11, 3, 9))):
            n, m = k.by(12, 8, 4), k.by(3, 2, 1)
            C = net(polar((x, y), [lerp(R, 3.4, j / m) for j in range(m + 1)], n), lambda a, j: max(1, round(h * (a + 1) / m) - (k.near and (a + j) % 5 == 0)))
            C = [(clip(o, 49.2), a, b, t) for o, a, b, t in C]
            C = [c for c in C if c[0]]
            W = runs(walls(C), lambda c: PIERS)
            shell(k, Z, W, tops_of(C, lambda c: ROOF), (), lambda c: PIERS)
            with kept(k):
                if not k.far:
                    k.lathe([(3.6, Z), (3.6, Z + F * up)], k.by(10, 5, 4), PIERS, (x, y), flags=(1,))
                    less(k, -1, -2)
            if k.far:
                continue
            edges(k, r, Z, W, .5, .15, WARM)
            shops(k, r, [w for w in W if w[2] == 0], Z, .5)
            pods(k, r, Z, [(a, b, max(1, lo), hi, c, f) for a, b, lo, hi, c, f in W if hi > 1], turning, (1.3,), u=6, few=(.05, .3))
            garden(k, r, Z, C, .10)
        # The market: round roofs of shell on their stems, lit under, a round lawn, ways of light from one to the next.
        spots = ((0, 0, 7.0, 7.5), (-13, 7, 5.5, 5.5), (12, -9, 5.8, 6.0), (-10, -13, 5.0, 5.0), (8, 14, 5.2, 5.2), (1, -26, 4.6, 5.0), (-1, 31, 4.8, 5.2), (20, 5, 4.4, 5))
        for i, (x, y, R, h) in enumerate(spots):
            if k.far and i > 0:
                continue
            with kept(k):
                k.lathe([(.5, Z), (.45, Z + h * .6), (R * .92, Z + h - .5), (R, Z + h - .1), (R * .3, Z + h + .8), (0, Z + h + .9)] if not k.far else [(R, Z + h - .1), (0, Z + h + .8)], k.by(16, 8, 5), [STONE, STONE, STONE, SHELL, SHELL] if i % 3 else [STONE, STONE, STONE, HULL, SHELL], (x, y), flags=(1,))
                if not k.far:
                    halo(k, R * .94, Z + h - .45, k.by(16, 8, 5), k.by(.14, .3, 1), AMBER, (x, y))
                    shine(k, [(*q, Z + .3) for q in ring(x, y, R * .8, k.by(12, 6, 4))], AMBER if k.near else WARM) if i % 2 == 0 and k.near else disc(k, x, y, Z + .3, R * .8, LEAVES)
                if k.near:
                    for j in range(5):
                        a = TAU * j / 5 + i
                        stand(k, x + R * .6 * math.cos(a) - .9, x + R * .6 * math.cos(a) + .9, y + R * .6 * math.sin(a) - .9, y + R * .6 * math.sin(a) + .9, Z, Z + 1.4, (HULL, STONE)[j % 2])
        with kept(k):
            for a, b in ((0, 1), (0, 2), (1, 3), (2, 5), (0, 4), (4, 6), (2, 7)):
                ribbon(k, [spots[a][:2], spots[b][:2]], k.by(.5, 1.1, 3), Z + .2 + .02 * a, CYAN if not k.far else WARM)
        strewn(k, r, Z, [(-35, -31, 14), (30, -31, 15.5), (-34, 28, 15.5), (36, 32, 14), (37, 2, 11.5)] + [(x, y, R - .5) for x, y, R, _ in spots], 46, 160)


def gradin5(k, p, s):
    """The scallop: from a pool in one corner the terraces go up and out like the ribs of a shell, fifteen storeys to the far corner; its
    ribs carry lines of light, its two outer walls are bows of long balconies and rows of pods."""
    r = random.Random(s * 11 + 955)
    base(k, r, cut(-E, E, -E, E, 0, 6, 0, 6), 1, (WARM, CYAN))
    o = (-49, -49)
    n, m = k.by(16, 8, 4), k.by(15, 7, 3)
    r0 = 19.0

    def at(i, a):
        """A point of the shell: ring i of m, on the ray at angle a from the corner. Round at the pool, square at the back."""
        # (Each outer wall swells in one long bow, folded in at its ends.)
        d = 98 / max(math.cos(a), math.sin(a)) - 6.0 * (1 - abs(math.sin(4 * a))) ** 1.3
        f = i / m
        q = lerp(r0, d, f)
        # (The ring of a circle, drawn out little by little to the outline of the block.)
        return (o[0] + q * math.cos(a), o[1] + q * math.sin(a))
    P = [[at(i, PI / 2 * j / n) for j in range(n + 1)] for i in range(m + 1)]
    rim_ = {(round(x, 2), round(y, 2)) for x, y in P[m]}
    outer_ = lambda w: all((round(q[0], 2), round(q[1], 2)) in rim_ for q in w[:2])
    q_ = random.Random(s + 5)
    rib = [q_.choice((0, 0, -1)) for _ in range(9)]

    def H(i, j):
        t = (j + .5) / n
        top = 15 - 5.5 * abs(2 * t - 1) ** 1.6
        h = lerp(1, top, min(1, (i + k.by(0, .35, .7)) / (m - 1 + k.by(0, .35, 0))))
        if k.lod == 1:
            return max(1, round(h))
        return max(1, int(h + .5) + (rib[j // 2] if i > 3 and k.near else 0))
    with laid(k):
        C = net(P, H)
        if k.far:
            far_net(k, C)
            with kept(k):
                disc(k, -42, -42, Z + 1, 9, CYAN)
            for j in (1, 2, 3):
                a = PI / 2 * j / 4
                u = Vector((math.cos(a), math.sin(a), 0))
                p0, p1 = Vector((*at(0, a), Z + 7)), Vector((*at(2.6, a), Z + F * H(2, min(3, j)) + 2.5))
                strip(k, [tuple(p0), tuple(p1)], (-u.x, -u.y, 1.2), 2.2, WARM)
            return
        W = dressed(runs(walls(C), lambda c: BANDS), lambda w: BANDS if outer_(w) else PIERS if min(w[0]) < -48.9 and min(w[1]) < -48.9 else BANDS)
        shell(k, Z, W, tops_of(C, lambda c: ROOF), (), own)
        back = [w for w in W if outer_(w)]
        ends = [w for w in W if w not in back and (max(w[0][0], w[1][0]) < -48.9 or max(w[0][1], w[1][1]) < -48.9)]
        slope = [w for w in W if w not in back and w not in ends]
        edges(k, r, Z, W, .5, .12, CYAN, least=5.5)
        foot = [w for w in slope if w[2] == 0]
        shops(k, r, foot, Z)
        pods(k, r, Z, [w for w in slope if w not in foot], sown, (1.4, 2.0, 2.6), u=5.6, few=(.08, .35), deep=2.6)
        # The outer walls: a row of pods, a long balcony that bends with the bay, a row of pods, up to the ridge.
        pods(k, r, Z, back, lambda p_, l, q: 1 - l % 2, (1.5,), u=6.2, few=(.12, .45), at_home=.4, gap=.03)
        for a, b, lo, hi, c, _ in back:
            l = math.dist(a, b)
            with k.wall(a, b), kept(k):
                for s in range(lo + 1 - lo % 2, hi, 2):
                    y, q = Z + F * s, 1.9
                    raw(k, [(-.3, y - .35, q), (l + .3, y - .35, q), (l + .3, y + 1.05, q), (-.3, y + 1.05, q), (l, y + 1.05, 0 if not k.near else q - .35), (0, y + 1.05, 0 if not k.near else q - .35), (0, y - .35, 0), (l, y - .35, 0), (l, y + .05, 0), (0, y + .05, 0), (l, y + .05, q), (0, y + .05, q)],
                        [((0, 1, 2, 3), STONE, 0, None), ((3, 2, 4, 5), STONE, 0, None)] + ([((6, 7, 1, 0), STONE, 0, None), ((11, 10, 8, 9), DECK, 0, None)] if k.near else []))
        for j in (1, 2, 3):
            # A line of light from the street to the ridge: on each bow, and in the fold between them.
            a = PI / 2 * j / 4
            x, y = at(m, a)
            u = Vector((math.cos(a), math.sin(a), 0))
            h = Z + F * min(H(m - 1, j * n // 4), H(m - 1, j * n // 4 - 1))
            with kept(k):
                strip(k, [(x + u.x * 1.2, y + u.y * 1.2, Z + 1), (x + u.x * 1.2, y + u.y * 1.2, h - 1)], tuple(u), k.by(.45, .8, 1), 0)
                lit(k, WARM if j % 2 else CYAN)
        pods(k, r, Z, ends, chess, (1.3,), u=6.5, few=(.05, .25))
        garden(k, r, Z, C, .14)
        for j in range(1, 8):
            # A rib between two files of houses: a rail of pale stone from the pool to the ridge, light on it.
            a = PI / 2 * j / 8
            u = Vector((math.cos(a), math.sin(a), 0))
            v = Vector((-u.y, u.x, 0))
            h = lambda i: Z + F * max(H(min(i, m - 1), min(n - 1, 2 * j * n // 16)), H(min(i, m - 1), max(0, 2 * j * n // 16 - 1)))
            step = k.by(2, 2, 1)
            pts = [Vector((*at(i, a), h(i) + 1.1)) for i in range(0, m, step)]
            with kept(k):
                if k.near:
                    k.beam([tuple(q) for q in pts], 1.0, 2.0, STONE, tuple(v))
                strip(k, [tuple(q + Vector((0, 0, k.by(1.25, .1, 0))) - u * .2) for q in pts], (-u.x, -u.y, 1.3), k.by(.30, .6, 1), 0)
                lit(k, WARM if j % 2 else CYAN)
                if j % 2 == 0:
                    s_ = k.heaps[k.into][-1]
                    s_.f = [(c, STONE, 0, None) for c, *_ in s_.f]
        # The pool in the corner, the pearl in it.
        with kept(k):
            R1 = r0 - 3.2
            arc = [(o[0] + R1 * math.cos(PI / 2 * j / 8), o[1] + R1 * math.sin(PI / 2 * j / 8)) for j in range(9)]
            pool(k, [(o[0] + .4, o[1] + .4), *[(x + .4, y + .4) for x, y in arc]], Z, .7, .8)
            ribbon(k, [(x + .4, y + .4) for x, y in arc], k.by(.35, .9, 1), Z + 1.1, CYAN)
            eye(k, -42.5, -42.5, Z + 1.2, 3.6, r, WARM)


def gradin6(k, p, s):
    """The honeycomb: six-sided houses close together, their six wings climbing round a court like a winding stair, three storeys to eight;
    in every court a garden or a lit pond, on every third a dome of shell."""
    r = random.Random(s * 11 + 966)
    base(k, r, cut(-E, E, -E, E, 4), 2)
    R, gap = 16.4, 3.4
    a_ = R * math.sqrt(3) + gap
    q = random.Random(s * 5 + 7)
    sites = []
    for j in range(-2, 3):
        for i in range(-3, 4):
            x, y = (i + (.5 if j % 2 else 0)) * a_, j * a_ * math.sqrt(3) / 2
            if abs(x) < 63 and abs(y) < 63:
                sites.append((x, y, i, j))
    with laid(k):
        for x, y, i, j in sites:
            # (All of them wind the same way and look the same way: a pattern, not a heap; what changes is how high they begin.)
            t, low, turn = 4, (1, 3, 2)[(i - j) % 3] + (q.random() < .25), 1
            hex_ = lambda e: [(x + e * math.cos(PI / 6 + PI / 3 * c), y + e * math.sin(PI / 6 + PI / 3 * c)) for c in range(7)]
            if k.far:
                o = clip(hex_(R)[:6], 49.2)
                if o:
                    v = [(*p_, Z) for p_ in o] + [(*p_, Z + F * (low + 3.4) + (8 if (p_[0] - x) * math.cos(t) + (p_[1] - y) * math.sin(t) > 0 else -3)) for p_ in o]
                    m = len(o)
                    with kept(k):
                        raw(k, v, [((c, (c + 1) % m, m + (c + 1) % m, m + c), BANDS, 0, None) for c in range(m)] + [(tuple(range(m, 2 * m)), ROOF, 0, None)])
                continue
            if k.near:
                # (Close by, its corners are cut round: a narrow house to each.)
                def soft_(e):
                    o = hex_(e)
                    out = []
                    for c in range(6):
                        for d, f in ((o[c - 1 if c else 5], .20), (o[c + 1], .20)):
                            out.append((lerp(o[c][0], d[0], f), lerp(o[c][1], d[1], f)))
                    return out + out[:1]
                P = [soft_(e) for e in (6.4, R)]
            else:
                P = [hex_(e) for e in (6.4, R)]

            def H(a, c):
                # (A crown, low toward the sun, high behind.)
                g = lambda c: low + 1 + (0, 0, 1, 3, 3, 1)[(turn * (c - t)) % 6]
                if not k.near:
                    return g(c)
                return g(c // 2) if c % 2 else (g(c // 2 - 1) + g(c // 2)) // 2
            C = [(clip(o, 49.2), a, b, c) for o, a, b, c in net(P, H)]
            C = [c for c in C if c[0]]
            z = Z
            wall = (STONE, PIERS, BANDS)[(i - j) % 3]
            W = runs(walls(C), lambda c: wall)
            shell(k, z, W, tops_of(C, lambda c: ROOF), (), lambda c: wall)
            edges(k, r, z, W, .5, .16, (CYAN, WARM)[(i + j) % 2], least=7)
            low_ = [w for w in W if w[2] == 0 and max(abs(w[0][0]), abs(w[0][1]), abs(w[1][0]), abs(w[1][1])) < 48.5]
            shops(k, r, low_, z, .55)
            high_ = [w for w in W if w not in low_ and math.dist(w[0], w[1]) > 3]
            pods(k, r, z, [(a, b, 1, hi, c, f) for a, b, lo, hi, c, f in low_ if hi > 1], turning, (.8, 1.0), u=5.6, few=(.01, .13))
            pods(k, r, z, high_, turning, (1.3,), u=5.5, few=(.06, .25))
            garden(k, r, z, C, .13, (1.2, 1.8))
            if max(abs(x), abs(y)) > 43:
                continue
            with kept(k):
                e = (i - j) % 3
                if e == 0:
                    k.lathe([(6.5, z), (6.5, z + F * (low + 1))], k.by(14, 7, 5), PIERS, (x, y), flags=(1,))
                    less(k, -1, -2)
                    eye(k, x, y, z + F * (low + 1), 6.4, r, CYAN)
                elif e == 1:
                    disc(k, x, y, z + .4, 4.8, None)
                    halo(k, 4.9, z + .5, k.by(12, 6, 6), k.by(.14, .35, 1), CYAN, (x, y))
                else:
                    disc(k, x, y, z + .4, 5.2, LEAVES)
                    tree(k, x, y, z + .3, 2.4, r, 0)
        # The streets between the houses: a line of light down the middle of each.
        seen = set()
        for x, y, i, j in sites:
            for c in range(3) if not k.far else ():
                a = PI / 3 * c
                u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
                mx, my = x + u[0] * a_ / 2, y + u[1] * a_ / 2
                g = R * .5
                p_ = [(mx + e * v[0] * g, my + e * v[1] * g) for e in (-1, 1)]
                if all(max(abs(b[0]), abs(b[1])) < 49 for b in p_):
                    with kept(k):
                        ribbon(k, p_, k.by(.35, .9, 1), Z + .25, AMBER if c else CYAN)
        if k.far:
            for m in (-1, 1):
                with kept(k):
                    ribbon(k, [(-49, m * a_ * .866 * .5), (49, m * a_ * .866 * .5)], 2.4, Z + 15, WARM)
