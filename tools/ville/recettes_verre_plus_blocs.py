"""Style "verre", twelve blocks more (sortes.py: bloc13 to bloc24), with the words of recettes_verre.py. The carpet of the
town is small dark roofs, one like the other: each of these is one figure from edge to edge, drawn with a compass or a
long curve, pale or planted on top, and one knows it from the clouds by its outline alone."""
import math
import random
from kit import BANDS, ENGINE, HULL, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, WATER, grown, lerp, rect, ring
from mathutils import Vector
from recettes_neon import STALL, SUNK, TUBE, coded, laid, less, stand, tube
from recettes_verre import AMBER, CAST, FLOOD, GREEN, HALL, HOUSE, ICE, LEAVES, POOL, TEAL, WHITE
from recettes_verre import aerial, arc, bed, blinker, bridge_to, cooler, drum, grown_, hall, hem, kerb, leafy, line, lit, oval_, podium, pool, raw, rod, roof, sheet, skin, slab_, tree
from recettes_verre_quartiers import flat, flight, lawn, mound, water, wood

E = 49.4
ALL = (-E, E, -E, E)


# ---- Words: houses along a way ----

def beside(mid, d):
    """A way moved to its right by d metres (one, or one to each point)."""
    n, out = len(mid), []
    for i, q in enumerate(mid):
        t = Vector(mid[min(i + 1, n - 1)][:2]) - Vector(mid[max(i - 1, 0)][:2])
        t.normalize()
        e = d[i] if isinstance(d, (list, tuple)) else d
        out.append((q[0] + t.y * e, q[1] - t.x * e))
    return out


def longer(mid, d):
    """A way that goes on a little past both its ends."""
    p = [Vector(q) for q in mid]
    return [tuple(p[0] + (p[0] - p[1]).normalized() * d), *mid[1:-1], tuple(p[-1] + (p[-1] - p[-2]).normalized() * d)]


def band(mid, w):
    """The outline of what is w wide along a way."""
    a = [x / 2 for x in w] if isinstance(w, (list, tuple)) else w / 2
    return beside(mid, a) + beside(mid, [-x for x in a] if isinstance(a, list) else -a)[::-1]


def rampart(k, mid, w, z0, tops, wall, top=ROOF, inner=None):
    """A long house along a way, its roof rising and falling with `tops`; open below."""
    n, R, L = len(mid), beside(mid, w / 2), beside(mid, -w / 2)
    v = [(*q, z0) for q in R] + [(*q, t) for q, t in zip(R, tops)] + [(*q, t) for q, t in zip(L, tops)] + [(*q, z0) for q in L]
    f, a, b = [], 0.0, 0.0
    for i in range(n - 1):
        a1, b1 = a + math.dist(R[i], R[i + 1]), b + math.dist(L[i], L[i + 1])
        f.append(((i, i + 1, n + i + 1, n + i), wall, 1, [(a, z0), (a1, z0), (a1, tops[i + 1]), (a, tops[i])]))
        f.append(((n + i, n + i + 1, 2 * n + i + 1, 2 * n + i), top, 0, None))
        f.append(((2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i), inner or wall, 1, [(-b, tops[i]), (-b1, tops[i + 1]), (-b1, z0), (-b, z0)]))
        a, b = a1, b1
    raw(k, v, f + [((0, n, 2 * n, 3 * n), wall, 0, None), ((4 * n - 1, 3 * n - 1, 2 * n - 1, n - 1), wall, 0, None)])


def runner(k, mid, w, zs, mat=None):
    """A strip laid along a way: grass, or a matter."""
    n, R, L = len(mid), beside(mid, w / 2), beside(mid, -w / 2)
    v = [(*q, z) for q, z in zip(R, zs)] + [(*q, z) for q, z in zip(L, zs)]
    f = []
    for i in range(n - 1):
        c = (i, i + 1, n + i + 1, n + i)
        f.append((c, mat, 0, None) if mat else (c, ENGINE, 1, coded(TUBE * 17 + LEAVES, [v[j][:2] for j in c])))
    raw(k, v, f)


def round_lawn(k, c, R0, R1, z, n, a0=0.0, a1=TAU):
    """A ring of grass, or a piece of one."""
    v = [(c[0] + R * math.cos(lerp(a0, a1, i / n)), c[1] + R * math.sin(lerp(a0, a1, i / n)), z) for R in (R1, R0) for i in range(n + 1)]
    f = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
    raw(k, v, [(c_, ENGINE, 1, coded(TUBE * 17 + LEAVES, [v[j][:2] for j in c_])) for c_ in f])


def pane_rail(k, o, z, h=1.1):
    """A rail of glass, seen from both its sides, round any outline."""
    n = len(o)
    v = [(*q, z) for q in o] + [(*q, z + h) for q in o] + [(*q, z) for q in grown_(o, -.12)] + [(*q, z + h) for q in grown_(o, -.12)]
    raw(k, v, [((i, (i + 1) % n, n + (i + 1) % n, n + i), TRIM, 0, None) for i in range(n)] + [((2 * n + (i + 1) % n, 2 * n + i, 3 * n + i, 3 * n + (i + 1) % n), TRIM, 0, None) for i in range(n)])


def paving(k, z, mats=(CAST, ROOF), q=(-E + .5, E - .5, -E + .5, E - .5)):
    """The deck of a quarter laid in great squares of two stones. (Its corners lie in the open: a bare deck has only those
    under the rail, and the shade there would darken it all.)"""
    if k.far:
        return
    n = k.by(8, 4, 1)
    for i in range(n):
        for j in range(n):
            flat(k, rect(lerp(q[0], q[1], i / n), lerp(q[0], q[1], (i + 1) / n), lerp(q[2], q[3], j / n), lerp(q[2], q[3], (j + 1) / n)), z + .11, mats[(i + j) % 2])


def edging(k, z, r, free, step=7.0, tall=(4.5, 7)):
    """Along the rail of a deck, where `free` (x, y) says there is room: beds with a tree, seats, a lamp, a kiosk."""
    n = round(94 / step)
    for side in range(4):
        for i in range(0, n, k.by(1, 3, 99)):
            u = lerp(-47, 47, (i + .5) / n)
            x, y = ((u, -47.2), (47.2, u), (-u, 47.2), (-47.2, -u))[side]
            if not free(x, y):
                continue
            what = r.randrange(6)
            with k.at(x, y, 0, side * PI / 2):
                if not k.near:
                    tree(k, 0, 0, z, r.uniform(*tall), r)
                elif what < 4:
                    bed(k, (-step * .42, step * .42, -.95, .95), z, r, .55, 2 if what == 0 else 1, tall)
                    k.box(-step * .3, step * .3, 1.5, 2.0, z + .1, z + .5, HULL)
                    less(k, 0)
                elif what == 4:
                    stand(k, -2.2, 2.2, -1.2, 1.0, z, z + 2.7, HULL, TRIM)
                    k.box(-2.7, 2.7, -1.5, 2.2, z + 2.8, z + 3.0, HULL)
                    with k.wall((2.0, 1.02), (-2.0, 1.02)):
                        sheet(k, (.2, z + .3, .05), (3.6, 0, 0), (0, 2.2, 0), STALL, r.randrange(8), (3.6, 2.2))
                else:
                    pad_ = ring(0, .4, 1.6, 8)
                    kerb(k, pad_, z, .6, .35, CAST)
                    water(k, grown(pad_, -.3), z + .42)
                k.box(step * .46 - .07, step * .46 + .07, -.07, .07, z, z + 3.6, TRIM) if k.near else None
                if k.near:
                    less(k, 0, 1)
                    k.box(step * .46 - .5, step * .46 + .5, -.12, .12, z + 3.6, z + 3.75, TRIM)
                    lit(k, WHITE)


def painted(k, which):
    """The last solid, some of its faces of another matter: `which` (number of the face, its matter)."""
    x = k.heaps[k.into][-1]
    x.f = [(c, which(i, m), g, uv) for i, (c, m, g, uv) in enumerate(x.f)]


def wheel(k, shape, n, mats):
    """A ring of any section, (radius, height) counter-clockwise with the radius to the right, that may change on the way
    round."""
    m = len(shape(0))
    v, f, along = [], [], [0.0]
    for a, b in zip(shape(0), shape(0)[1:] + shape(0)[:1]):
        along.append(along[-1] + math.dist(a, b))
    for i in range(n):
        v += [(R * math.cos(TAU * i / n), R * math.sin(TAU * i / n), h) for R, h in shape(TAU * i / n)]
    for i in range(n):
        for j in range(m):
            a, b = shape(0)[j][0] * TAU / n, shape(0)[(j + 1) % m][0] * TAU / n
            c, w = (i + .5) * max(a, b), (along[j], along[j + 1])
            q = (i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + (j + 1) % m, i * m + (j + 1) % m)
            f.append((q, mats[j % len(mats)], 1, [(c - a / 2, w[0]), (c + a / 2, w[0]), (c + b / 2, w[1]), (c - b / 2, w[1])]))
    k.put(v, f)


def verdure(k, pts, z, r, tall=(4, 6.5)):
    """Trees where one says."""
    for x, y in pts:
        tree(k, x + r.uniform(-.5, .5), y + r.uniform(-.5, .5), z, r.uniform(*tall), r)


def pavilion(k, x, y, R, z, h, wall=WATER, hue=WHITE):
    """A small round house of glass, its lid white and wider than it is."""
    n = k.by(16, 9, 5)
    k.lathe([(R, z - .05), (R, z + h)], n, wall, (x, y), top=TRIM)
    less(k, -1, -2)
    k.lathe([(R + .9, z + h), (R + 1.1, z + h + .35), (R * .4, z + h + 1.1)], n, [HULL, HULL], (x, y), top=HULL)
    if not k.far:
        hem(k, ring(x, y, R + .95, n), z + h - .1, k.by(.08, .14, .2), hue)


# ---- Where a court may stand ----

def bloc13(k, p, s):
    """The library: one long white house wound like the shell of a snail about its reading room; its roof is a garden one
    climbs from the deck to the dome."""
    r, z, k.plain = random.Random(s * 17 + 13), 38, True
    podium(k, ALL, z, 90, r, STONE, WHITE, CAST)
    with laid(k):
        n, a0, turns = k.by(60, 24, 12), -2.5, 1.75
        way = lambda f: ((lerp(42.6, 18.4, f)) * math.cos(a0 + TAU * turns * f), (lerp(42.6, 18.4, f)) * math.sin(a0 + TAU * turns * f))
        up = lambda f: z + lerp(6, 41, f)
        fs = [i / n for i in range(n + 1)]
        mid, tops = [way(f) for f in fs], [up(f) for f in fs]
        paving(k, z)
        rampart(k, mid, 10.4, z - .1, tops, PLATES, HULL, BANDS)
        runner(k, beside(mid, -1.5), 5.6, [t + .3 for t in tops])
        R = 13.2
        m = k.by(28, 14, 6)
        k.lathe([(R, z), (R, z + 40)], m, PLATES, (0, 0), top=TRIM)
        less(k, -2)
        k.lathe([(R + .4, z + 40), (R + .4, z + 41.4), (R * .96, z + 41.6)], m, HULL, (0, 0), top=HULL, flags=(1,))
        k.lathe([(R * .94, z + 41.4), (R * .86, z + 44.6), (R * .62, z + 47.6), (R * .30, z + 49.3), (0, z + 49.8)], m, WATER, (0, 0))
        if k.far:
            return
        runner(k, beside(mid, 3.0), 2.0, [t + .34 for t in tops], CAST)
        hem(k, ring(0, 0, R + .55, m), z + 41.3, k.by(.12, .2, .3), HOUSE)
        for d in (5.15, -5.15):
            rod(k, [(*q, t + .9) for q, t in zip(beside(mid, d), tops)], k.by(.16, .3, 0), TRIM, 3)
        line(k, [(*q, t - .7) for q, t in zip(beside(mid, 5.4), tops)], k.by(.13, .22, .3), HOUSE)
        q = k.by(104, 26, 0)
        for i in range(q):
            # Blades up the outer wall, from the deck to the roof.
            f = (i + .5) / q
            (x, y), a = way(f), a0 + TAU * turns * f
            with k.at(x, y, 0, a):
                k.box(4.9, 6.0, -.16, .16, z, up(f) + .9, HULL)
                less(k, 0, 5)
        q = k.by(58, 14, 0)
        for i in range(q):
            f = (i + .6) / q
            c = beside([way(f - .004), way(f), way(f + .004)], -2.0 - 1.2 * (i % 2))[1]
            tree(k, *c, up(f) + .2, r.uniform(4, 6.2), r)
        if k.near:
            for i in range(m // 2):
                a = TAU * i / (m // 2)
                rod(k, [(R * e * math.cos(a), R * e * math.sin(a), z + h) for e, h in ((.96, 41.5), (.88, 44.7), (.63, 47.8), (.31, 49.5), (.02, 50.0))], .14, TRIM, 3)
            for i in range(22):
                # Skylights along the path.
                f = (i + .5) / 22
                (x, y), a = way(f), a0 + TAU * turns * f
                with k.at(x, y, up(f), a):
                    k.box(-4.6, -2.9 + 1.0, -1.1, 1.1, -.4, 1.1, WATER, WATER)
                    less(k, 0)
        for i in range(k.by(70, 0, 0)):
            # Seats along the path, sills on the inner wall.
            f = (i + .5) / 70
            (x, y), a = way(f), a0 + TAU * turns * f
            with k.at(x, y, 0, a):
                if i % 3 == 0:
                    k.box(4.2, 4.7, -.9, .9, up(f) + .2, up(f) + .75, CAST)
                    less(k, 0)
                k.box(-5.9, -5.1, -1.2, 1.2, up(f) - 4.2, up(f) - 3.9, HULL)
                less(k, 0)
        a = Vector(way(0))
        t = Vector((math.sin(-a0), math.cos(-a0))) * -1
        flight(k, (*(a + t * 10.5), z), (*a, z + 6), 5.0, k.by(10, 4, 1))
        if k.near:
            for i in range(24):
                # Windows of the stacks, lit, at the foot of the first turn; benches and beds before them.
                f = (i + .5) / 24 * .55
                (x, y), a = way(f), a0 + TAU * turns * f
                if up(f) - z > 7 and i % 4:
                    with k.at(x, y, 0, a), k.wall((5.42, -2.6), (5.42, 2.6)):
                        sheet(k, (0, z + .3, 0), (5.2, 0, 0), (0, 5.0, 0), STALL, HALL + i % 8, (5.2, 5.0))
        edging(k, z, r, lambda x, y: 51.5 < math.hypot(x, y) < 61 and (x > 0 or y > 0), 5.5)
        for i, (x, y) in enumerate(((43, 43), (-43, 43), (43, -43), (-42.5, -43))):
            if i == 0:
                pavilion(k, x, y, 4.0, z, 5)
            elif i == 1:
                wood(k, (x, y), 5.0, k.by(8, 3, 0), z + .3, r, (6, 9))
            elif i == 2:
                water(k, oval_((x, y), 5.4, 5.4, 14), z + .4)
                kerb(k, ring(x, y, 5.8, 14), z, .6, .5, CAST)
            else:
                verdure(k, [(x - 3, y), (x + 3, y - 2), (x, y + 3)], z, r, (6, 9))


def bloc14(k, p, s):
    """The exchange: a star of eight rays under one folded roof, half of its folds glass and half white shell, a crystal
    where they meet; between the rays gardens, water and low green houses."""
    r, z, k.plain = random.Random(s * 17 + 14), 40, True
    podium(k, ALL, z, 90, r, BANDS, HOUSE)
    with laid(k):
        R0, v, f = 16.5, [], []
        paving(k, z)
        apex = (0, 0, z + 45)
        for i in range(8):
            a, l, lift = i * PI / 4, 48.6 if i % 2 == 0 else 62.5, 0 if i % 2 == 0 else -3
            u, w = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
            V = Vector((math.cos(a - PI / 8), math.sin(a - PI / 8))) * R0
            T0, T1 = u * l - w * 2.7, u * l + w * 2.7
            v += [(*V, z - .1), (*V, z + 19), (*T0, z - .1), (*T0, z + 11 + lift), (*T1, z - .1), (*T1, z + 11 + lift), (*(u * (l - .4)), z + 16 + lift), ]
        v.append(apex)
        A = len(v) - 1
        for i in range(8):
            b, c = 7 * i, 7 * ((i + 1) % 8)
            f += [((b, b + 2, b + 3, b + 1), PLATES, 0, None), ((b + 2, b + 4, b + 5, b + 6, b + 3), WATER, 0, None), ((b + 4, c, c + 1, b + 5), PLATES, 0, None)]
            f += [((b + 1, b + 3, b + 6), HULL, 0, None), ((b + 1, b + 6, A), HULL, 0, None), ((b + 5, c + 1, b + 6), WATER, 0, None), ((c + 1, A, b + 6), WATER, 0, None)]
        raw(k, v, f)
        k.lathe([(4.2, z + 38), (3.4, z + 44), (0, z + 49.5)], k.by(8, 8, 4), WATER, (0, 0), flags=(0,))
        edging(k, z, r, lambda x, y: min(abs(math.degrees(math.atan2(y, x)) % 45), 45 - abs(math.degrees(math.atan2(y, x)) % 45)) > 7.5, 6.0)
        P = lambda i, j: Vector(v[7 * (i % 8) + j])
        if not k.far:
            for i in range(8):
                line(k, [tuple(P(i, 6) + Vector((0, 0, .25))), tuple(Vector(apex) + Vector((0, 0, .1)))], k.by(.16, .26, .3), HOUSE)
                rod(k, [tuple(P(i, 1) + Vector((0, 0, .1))), tuple(Vector(apex))], k.by(.22, .3, 0), TRIM, 3)
                rod(k, [tuple(P(i, 1)), tuple(P(i, 3)), tuple(P(i, 6)), tuple(P(i, 5)), tuple(P(i + 1, 1))], k.by(.28, .35, 0), HULL, 3)
                for a, b, c, d in ((1, 3, 0, 0), (5, 1, 0, 1)):
                    # Ribs over each fold, from its gutter to its ridge; blades down the wall under them.
                    g0, g1 = P(i + c, a), P(i + d, b)
                    m = k.by(14, 0, 0)
                    for j in range(1, m):
                        e = j / m
                        q = g0.lerp(g1, e)
                        o = P(i, 6).lerp(Vector(apex), 1 - e if a == 1 else e)
                        rod(k, [tuple(q + Vector((0, 0, .1))), tuple(o + Vector((0, 0, .1)))], .13, HULL if a == 5 else TRIM, 3)
                    wall = (g0, g1)
                    l = (Vector(wall[1][:2]) - Vector(wall[0][:2])).length
                    with k.wall(tuple(wall[0][:2]), tuple(wall[1][:2])):
                        for j in range(k.by(13, 3, 0)):
                            e = (j + .5) / k.by(13, 3, 1)
                            k.box(l * e - .15, l * e + .15, z, lerp(g0.z, g1.z, e) - .2, -SUNK, .7, HULL)
                            less(k, 0, 1)
                        if k.near:
                            sheet(k, (1.5, z + .2, .12), (l - 3, 0, 0), (0, 5.2, 0), STALL, HALL + (i + a) % 8, (l - 3, 5.2))
        for i in range(8):
            # What lies between two rays.
            with k.at(turn=(i + .5) * PI / 4):
                x1 = 42
                o = [(24, -2.2), (x1, -6.2), (x1, 6.2), (24, 2.2)]
                if i % 2:
                    h = z + 4 * (2 + (i * 3) % 4)
                    o = [(23.5, -2.4), (x1, -7.0), (x1, 7.0), (23.5, 2.4)]
                    skin(k, [(o, z - .1), (o, h)], (PIERS, BANDS)[(i // 2) % 2], ROOF)
                    less(k, -2)
                    if k.far:
                        continue
                    lawn(k, grown_(o, -.7), h + .3)
                    kerb(k, o, h, 1.0, .3, HULL)
                    verdure(k, [(x1 - 4, -3), (x1 - 4, 3), (30, 0)][:k.by(3, 1, 0)], h + .2, r, (4, 5.5))
                    if k.near:
                        for j in range(1, int((h - z) / 4)):
                            slab_(k, grown_(o, 1.0), z + 4 * j, z + 4 * j + .8, HULL)
                elif not k.far:
                    kerb(k, o, z, .7, .5, CAST)
                    (water if i % 4 == 0 else lawn)(k, grown_(o, -.4), z + .45)
                    verdure(k, [(x1 + 2.2, e) for e in (-4, 0, 4)][:k.by(3, 1, 0)], z, r, (5, 8))
                    if k.near:
                        if i % 4:
                            verdure(k, [(34, -2), (38, 2), (29, 0)], z + .4, r, (6, 9))
                        for e in (-1, 1):
                            # Along the walls of the rays: beds, seats.
                            with k.at(31, e * 7.0, 0, e * .115):
                                bed(k, (-6, 0, -.9, .9), z, r, .55, 2, (4, 6))
                                bed(k, (2, 9, -.9, .9), z, r, .55, 2, (4, 6))
                                k.box(-6, 9, -e * 1.9 - .3, -e * 1.9 + .3, z + .1, z + .55, HULL)
                                less(k, 0)


def bloc15(k, p, s):
    """The well: the market goes down, not up: ten storeys of galleries round a hole with water at its bottom, bridges
    across it, a shaft of glass for the lifts; a white ring hovers aslant over the brim."""
    r, z, k.plain = random.Random(s * 17 + 15), 62, True
    podium(k, ALL, z, 90, r, PLATES, AMBER, CAST)
    steps = [(17.5, 14), (21, 22), (24.5, 30), (28, 38), (31, 46), (34, 54), (37, z)]  # (how wide at which height)
    n = k.by(36, 16, 8)
    some = steps if k.near else steps[::2] if not k.far else [(20, 20), (33, 42), steps[6]]
    prof = [some[0]]
    for (R0, _), (R1, h) in zip(some, some[1:]):
        prof += [(R0, h), (R1, h)]
    with k.heap("cut"):
        k.lathe(prof[:-2] + [(prof[-2][0], z + 4)], n, [BANDS, CAST] * len(some), flags=(1, 0) * len(some))
    with laid(k):
        water(k, ring(0, 0, 14.5 if not k.far else 17, n), 14.4)
        # The ring over the brim.
        rise = lambda a: 70.5 + 5.2 * (1 + math.cos(a - .7))
        m = k.by(48, 18, 8)
        wheel(k, (lambda a: [(35.5, rise(a)), (41, rise(a) - 1.0), (48.4, rise(a) + .2), (48.4, rise(a) + .9), (41, rise(a) + 1.7), (35.5, rise(a) + .8)]) if not k.far else (lambda a: [(35.5, rise(a)), (48.4, rise(a)), (48.4, rise(a) + 1.5), (35.5, rise(a) + 1.5)]), m, [HULL])
        for i in range(k.by(0, 6, 4)):
            a = TAU * (i + .5) / k.by(1, 6, 4)
            k.bar((40 * math.cos(a), 40 * math.sin(a), z - .3), (43 * math.cos(a), 43 * math.sin(a), rise(a) + .3), 1.0, 1.0, TRIM)
            less(k, 0, 1)
        if k.far:
            k.lathe([(2.2, 18), (0, 89)], 3, HULL)
            return less(k, -1)
        for i in range(k.by(48, 0, 0)):
            # Panes in its back, one in three left white.
            if i % 3:
                a, b = TAU * (i + .06) / 48, TAU * (i + .94) / 48
                q = [(R * math.cos(t), R * math.sin(t), rise(t) + e) for R, e, t in ((37, 1.22, a), (40.7, 1.86, a), (40.7, 1.86, b), (37, 1.22, b))]
                raw(k, q, [((0, 1, 2, 3), WATER, 0, None)])
        for i in range(k.by(24, 0, 0)):
            a = TAU * (i + .5) / 24
            e = a + (.05 if i % 2 else -.05)
            rod(k, [(40.3 * math.cos(e), 40.3 * math.sin(e), z), (42.5 * math.cos(a), 42.5 * math.sin(a), rise(a) - .4)], .3, TRIM, 4)
        line(k, [(41 * math.cos(t), 41 * math.sin(t), rise(t) - 1.1) for t in [TAU * i / m for i in range(m + 1)]], k.by(.18, .3, .3), WHITE)
        line(k, [(48.5 * math.cos(t), 48.5 * math.sin(t), rise(t) + .55) for t in [TAU * i / m for i in range(m + 1)]], k.by(.14, .25, .3), AMBER)
        if not k.near:
            for i, (R0, z0) in enumerate(some[:-1]):
                # (Its shops shine from afar too.)
                for z1 in (z0 + .4, z0 + 8.4):
                    skin(k, [(ring(0, 0, R0 - .3, n)[::-1], z1), (ring(0, 0, R0 - .3, n)[::-1], z1 + 5.4)], TRIM, code=(STALL, HALL + i), only=range(n))
        for i, ((R0, z0), (R1, z1)) in enumerate(zip(steps, steps[1:])):
            # A storey of shops lit from end to end, over it a gallery with its rail; beds that hang from it.
            o = ring(0, 0, R0 - .22, n)[::-1]
            if k.near:
                skin(k, [(o, z0 + .3), (o, z0 + 6.6)], TRIM, code=(STALL, (HALL + i) if i % 2 else 2 + i), only=[j for j in range(n) if (j + 5 * i) % 9])
            pane_rail(k, ring(0, 0, R0 + .35, n), z1, 1.15) if k.near else None
            hem(k, ring(0, 0, R0 - .1, n)[::-1], z1 - .5, k.by(.11, .22, .3), (AMBER, WHITE)[i % 2]) if k.near or i % 2 else None
            for j in range(k.by(4, 0, 0)):
                a = 1.3 * i + j * TAU / 4
                k.hoop([(R0 - .5, z1 - .8), (R0 + 1.3, z1 - .8), (R0 + 1.3, z1 + .9), (R0 - .5, z1 + .9)], 6, TRIM, a=(a, a + .75))
                leafy(k)
            for j in range(k.by(11, 0, 0)):
                # Stalls on the gallery, each under its cloth.
                a = .4 * i + TAU * j / 11
                with k.at(turn=a):
                    k.box(R0 + 1.3, R0 + 2.7, -1.1, 1.1, z1, z1 + .95, (HULL, CAST)[j % 2])
                    less(k, 0)
                    k.box(R0 + .9, R0 + 3.0, -1.4, 1.4, z1 + 2.5, z1 + 2.65, HULL)
        # The bridges, one over the other and each its own way; the lifts; the spike.
        for a, (R, h), w in ((.35, steps[2], 4.0), (1.75, steps[4], 4.4), (2.9, steps[6], 5.0)):
            u = Vector((math.cos(a), math.sin(a))) * (R + .5)
            bridge_to(k, tuple(-u), tuple(u), h + .1, w, 3.4, (WHITE, AMBER, WHITE)[int(a)])
        k.lathe([(3.0, 14), (3.0, z + 4.6)], k.by(16, 8, 4), WATER, top=ROOF)
        less(k, -2)
        k.lathe([(3.4, z + 4.4), (3.2, z + 5.4), (1.0, z + 8), (.5, z + 18), (0, 89.6)], k.by(12, 6, 4), HULL)
        for h in range(22, 62, k.by(8, 16, 99)):
            k.lathe([(3.15, h), (3.35, h + .3), (3.15, h + .6)], k.by(16, 8, 4), TRIM)
            lit(k, WHITE)
        for i in range(4):
            with k.at(turn=i * PI / 2):
                o = [(49 - 13.5, 48.6), (48.6, 49 - 13.5), (48.6, 48.6)]
                lawn(k, o, z + .35)
                kerb(k, o, z, .7, .4, CAST)
                verdure(k, [(46, 45.6), (42, 47), (47, 41)][:k.by(3, 2, 0)], z + .3, r, (5, 7.5))
                if k.near:
                    for j in range(5):
                        a = PI / 4 + (j - 2) * .16
                        with k.at(45.6 * math.cos(a), 45.6 * math.sin(a), z, a):
                            k.box(-.4, .4, -1.6, 1.6, 0, .5, HULL)
                            less(k, 0)


# ---- Where a terrace may stand: homes ----

def bloc16(k, p, s):
    """The comb: seven houses of six sides, each round a garden of its own, wall to wall like cells; their roofs go up in
    steps round each court, a tree on every one."""
    r, z, k.plain = random.Random(s * 17 + 16), 36, True
    podium(k, ALL, z, 100, r, STONE, GREEN)
    cs = [(0, 0, 12), (-31.9, 0, 9), (31.9, 0, 11), (-15.9, 27.6, 11), (15.9, 27.6, 7), (-15.9, -27.6, 6), (15.9, -27.6, 9)]
    with laid(k):
        paving(k, z)
        for i, (x, y, m) in enumerate(cs):
            O, I = ring(x, y, 17.3, 6, PI / 6), ring(x, y, 9.6, 6, PI / 6)
            turn = random.Random(s * 100 + i).randrange(6)
            wall = (PIERS, BANDS, PIERS, STONE, PIERS, BANDS, PIERS)[i]
            if k.far:
                h = z + 4 * m + (6 if i == 0 else i % 3 - 2)
                k.loft([(O, z), (O, h)], wall, ROOF)
                less(k, -2)
                lawn(k, grown(O, -1.2), h + .3)
                flat(k, I, h + .6, MACHINE)
                continue
            for j in range(6):
                t = (j - turn) % 6
                h = z + 4 * (m + (0, 1, 2, 3, 1, -1)[t]) - 4 + .07 * j
                o = [O[j], O[(j + 1) % 6], I[(j + 1) % 6], I[j]]
                skin(k, [(o, z - .1), (o, h)], wall if j % 3 else PIERS, ROOF)
                less(k, -2)
                lawn(k, grown_(o, -.75), h + .32)
                if k.near:
                    kerb(k, o, h, 1.0, .35, HULL)
                c = (Vector(o[0]) + Vector(o[1]) + Vector(o[2]) + Vector(o[3])) / 4
                if k.near or j % 2:
                    if (i + j) % 4 == 3:
                        with k.at(c.x, c.y, h, PI / 6 + (j + .5) * PI / 3):
                            stand(k, -2.4, 1.6, -3, 3, 0, 3.6, STONE, ROOF)
                    else:
                        tree(k, c.x, c.y, h + .3, r.uniform(4, 6.5), r)
                for a, b, sill in ((o[0], o[1], 1.5), (o[2], o[3], 1.2)) if k.near or (i + j) % 2 else ():
                    # Balconies on both faces, each storey shifted against the one under it.
                    l, f = math.dist(a, b), .64
                    u = PI / 6 + (j + .5) * PI / 3
                    if a is o[0] and any(math.dist((x + 31.9 * math.cos(u), y + 31.9 * math.sin(u)), c_[:2]) < 3 for c_ in cs):
                        # (Across a gap no wider than a lane.)
                        sill = .8
                    with k.wall(a, b):
                        for q in range(1, int((h - z) / 4 + .1), k.by(1, 4, 9)):
                            e = l * ((.06 if q % 2 else .30) if a is o[0] else .18)
                            if a is o[2] and q % 2 or not k.near and a is o[2]:
                                continue
                            k.box(e, e + l * .64, z + 4 * q - .15, z + 4 * q + 1.0, -SUNK, sill, (HULL, TRIM)[i % 2], CAST)
                            less(k, 0)
            # The court: grass, water or a wood.
            if i % 3 == 0:
                water(k, ring(x, y, 5.4, k.by(16, 8, 5)), z + .5)
                kerb(k, ring(x, y, 5.8, k.by(16, 8, 5)), z, .7, .5, CAST)
            else:
                lawn(k, ring(x, y, 8.0, 6, PI / 6), z + .3)
                wood(k, (x, y), 5.4, k.by(5, 1, 0), z + .3, r, (8, 13))
            if k.near:
                hem(k, ring(x, y, 9.45, 6, PI / 6)[::-1], z + 5, .10, (GREEN, WHITE)[i % 2])
        # At the four ends of the rows: a slender house, a pool, a ground, a wood.
        o = ring(40, 33, 7.6, 6, PI / 6)
        skin(k, [(o, z - .1), (o, 92)], PIERS if k.far else BANDS, ROOF)
        less(k, -2)
        if k.far:
            return
        for q in range(1, 14, k.by(1, 4, 9)):
            slab_(k, grown(ring(40, 33, 7.6, 6, PI / 6), 1.1 if q % 2 else .7), z + 4 * q, z + 4 * q + .8, HULL)
        kerb(k, o, 92, 1.0, .3, HULL)
        aerial(k, 40, 33, 92, 7, r)
        o = ring(-40, 33, 7.8, 6, PI / 6)
        water(k, grown(o, -.6), z + .5)
        kerb(k, o, z, .7, .5, CAST)
        o = ring(40, -33, 7.8, 6, PI / 6)
        k.lathe([(7.8, z - .05), (7.8, z + 8), (5.4, z + 12.5), (0, z + 14)], 6, WATER, (40, -33), turn=PI / 6, flags=(0,))
        hem(k, grown(o, .1), z + 8, k.by(.12, .2, .3), GREEN)
        if k.near:
            for i in range(6):
                a = PI / 6 + i * PI / 3
                rod(k, [(40 + R * math.cos(a), -33 + R * math.sin(a), z + h) for R, h in ((7.9, 0), (7.9, 8.1), (5.5, 12.6), (.1, 14.1))], .18, HULL, 3)
        wood(k, (-40, -33), 7, k.by(10, 4, 0), z, r, (7, 11))


def bloc17(k, p, s):
    """Three long houses that wind side by side as rivers do, their storeys drawn like the lines of a map: hills and
    dips of white balconies, grass on every step; a blue water winds between two of them."""
    r, z, k.plain = random.Random(s * 17 + 17), 34, True
    podium(k, ALL, z, 100, r, BANDS, TEAL)
    n = k.by(26, 12, 6)
    with laid(k):
        paving(k, z)
        for q, (y0, ph, m0, m1) in enumerate(((-34.5, 0.0, 5, 9), (-3.5, .5, 7, 12), (34.5, 0.9, 4, 10))):
            at = lambda u: (lerp(-46.8, 46.8, u), y0 + 7.0 * math.sin(TAU * u * 1.05 + ph))
            tall = lambda u: lerp(m0, m1, .5 + .5 * math.sin(TAU * u * 1.35 + 1.1 + 2.1 * q))
            us = [i / n for i in range(n + 1)]
            mid = [at(u) for u in us]
            hs = [max(3, round(max(tall(u + e / n * .5) for e in k.by((0,), (-1, 0, 1), (0,))))) for u in us]
            # Of each storey the stretches it has; what the next leaves bare of it is a garden.
            step = 1 if k.near else 2
            runs = lambda j: [(a, b) for a, b in stretches([h > j for h in hs]) if b - a >= 2]
            if k.far:
                rampart(k, mid, 13.4, z - .1, [z + 4 * h for h in hs], PIERS, ROOF)
                runner(k, mid, 9, [z + 4 * h + .4 for h in hs])
                continue
            for j in range(0, max(hs), step):
                for a, b in runs(j):
                    w = 13.6 - .16 * j
                    o = band(mid[a:b + 1], w)
                    zt = z + 4 * min(j + step, max(hs[a:b + 1]))
                    skin(k, [(o, z + 4 * j + (k.by(0, .85, 0) if j else -.1)), (o, zt + k.by(0, .85, 0))], (PIERS, PIERS, BANDS)[(j // 2 + q) % 3], ROOF)
                    less(k, -2)
                    if k.near:
                        less(k, -1)
                        slab_(k, band(longer(mid[a:b + 1], .4), w + (3.0 if j % 2 else 2.4)), zt, zt + .85, HULL)
                    over = runs(j + step)
                    bare, x = [], a
                    for c, d in [q_ for q_ in over if q_[0] >= a and q_[1] <= b] + [(b, b)]:
                        if c - x >= 1:
                            bare.append((x, c))
                        x = d
                    for c, d in bare:
                        runner(k, mid[c:d + 1], w - .6, [zt + 1.1] * (d - c + 1))
                        for e in range(c, d, k.by(1, 2, 1)) if zt < z + 4 * max(hs) - 4 else ():
                            f = (mid[e][0] + mid[e + 1][0]) / 2, (mid[e][1] + mid[e + 1][1]) / 2
                            tree(k, f[0], f[1] + r.uniform(-3.4, 3.4), zt + .9, r.uniform(3.6, 5.6), r)
            line(k, [(*g, z + 4.0) for g in beside(mid, 7.6)], k.by(.12, .2, .3), (TEAL, WHITE, TEAL)[q]) if k.near else None
        us = [i / n for i in range(n + 1)]
        mid = [(lerp(-46, 46, u), -19 + 7.0 * math.sin(TAU * u * 1.05 + .25)) for u in us]
        o = band(mid, 6.0)
        water(k, o, z + .5)
        if k.far:
            return k.lathe([(2.6, z), (2.4, 95)], 4, WATER, (-19.5, 17.5))
        kerb(k, grown_(o, .5), z, .75, .5, CAST)
        mid = [(lerp(-46, 46, u), 15.5 + 7.0 * math.sin(TAU * u * 1.05 + .7)) for u in us]
        runner(k, mid, 8.5, [z + .3] * (n + 1))
        runner(k, beside(mid, 1.2), 1.8, [z + .45] * (n + 1), CAST) if k.near else None
        for i in range(k.by(15, 3, 0)):
            x, y = mid[1 + i * (n - 2) // k.by(15, 3, 1)]
            tree(k, x + 1, y + (3 if i % 2 else -2.6), z + .3, r.uniform(7, 10), r)
        # Two shafts of glass for the lifts, a bridge from each to its house.
        for x, y, h, y1 in ((-19.5, 17.5, 94, 7), (33, -19.5, 69, -9)):
            k.lathe([(2.6, z - .05), (2.6, h), (1.6, h + 2.6)], k.by(14, 7, 4), [WATER, HULL], (x, y), top=HULL)
            less(k, -2)
            for zz in range(z + 8, h, k.by(8, 24, 99)):
                k.lathe([(2.7, zz), (2.95, zz + .25), (2.7, zz + .5)], k.by(14, 7, 4), TRIM, (x, y))
                lit(k, TEAL)
            aerial(k, x, y, h + 2.5, 3, r, 1) if h > 90 else None


def stretches(some):
    """Where a row of yes and no says yes: (first, last)."""
    out, a = [], None
    for i, x in enumerate([*some, False]):
        if x and a is None:
            a = i
        elif not x and a is not None:
            out.append((a, i - 1))
            a = None
    return out


def bloc18(k, p, s):
    """The fan: homes in quarter rings about a round lake in one corner, each higher than the one before it, so that all
    of them see the water; four alleys like the sticks of a fan, grass and trees on every step."""
    r, z, k.plain = random.Random(s * 17 + 18), 30, True
    podium(k, ALL, z, 100, r, PIERS, ICE)
    c = (-47.5, -47.5)
    Rs, hs = (24, 36, 48, 60, 72, 84, 95.4), (6, 13, 21, 31, 41, 51)
    with laid(k):
        paving(k, z)
        cuts = 4 if not k.far else 2
        for i in range(cuts):
            u0, u1 = PI / 2 * i / cuts, PI / 2 * (i + 1) / cuts
            for j in range(0, 6, k.by(1, 1, 2)):
                R0, R1, h = Rs[j], Rs[j + k.by(1, 1, 2)], z + 4 * round((hs[j + k.by(0, 0, 1)] + (0, 3, -2, 2)[i] * (j > 1)) / 4)
                g = 1.5 / R1 if not k.far else 0
                m = k.by(3 + j // 2, 2, 2)
                o = arc(c, R0, R1, u0 + g, u1 - g, m)
                skin(k, [(o, z - .1), (o, h)], (PIERS, BANDS, PIERS)[(i + j) % 3], ROOF)
                less(k, -2)
                deep = 5.4 if j == 5 else 1.0
                R2 = R1 - deep if j < 5 else R1 - 1
                round_lawn(k, c, R0 + (1.0 if not k.far else 1), R2, h + .35, m, u0 + g * 1.7, u1 - g * 1.7)
                if k.far:
                    continue
                kerb(k, arc(c, R0 + .05, R1 - .05, u0 + g, u1 - g, m), h, 1.0, .35, HULL) if k.near else None
                q = k.by(3 + (j > 2), 1, 0)
                for e in range(q if j < 5 and (k.near or (i + j) % 2) else 0):
                    a, R = lerp(u0, u1, (e + .5) / q), (R0 + R1) / 2 + r.uniform(-2.5, 2.5)
                    tree(k, c[0] + R * math.cos(a), c[1] + R * math.sin(a), h + .3, r.uniform(4, 6.5), r)
                before = z if j == 0 else z + 4 * round((hs[j - 1] + (0, 3, -2, 2)[i] * (j > 2)) / 4)
                for zz in range(before + 4, h + 1, k.by(4, 16, 9)):
                    # Balconies towards the lake.
                    a0, a1 = u0 + g + .02, u1 - g - .02
                    slab_(k, arc(c, R0 - 1.7, R0 + .3, a0, a1, m), zz - .1 - .05 * i, zz + .75 - .05 * i, HULL)
                if j == 5:
                    # Arbours along the highest walk.
                    for e in range(3) if k.near else (1,):
                        a0 = lerp(u0, u1, (e + .3) / 3)
                        slab_(k, arc(c, R0 + 3, R0 + 7.5, a0, a0 + .07, 2), h + k.by(2.7, 0, 0), h + 2.95, HULL)
                        for R in (R0 + 3.3, R0 + 7.2) if k.near else ():
                            for a in (a0 + .004, a0 + .066):
                                x, y = c[0] + R * math.cos(a), c[1] + R * math.sin(a)
                                k.box(x - .1, x + .1, y - .1, y + .1, h, h + 2.75, HULL)
                                less(k, 0, 1)
                if j == 5:
                    # The back of the last: the city sees it from its foot to its roof.
                    for zz in range(z + 4, h, k.by(4, 16, 9)):
                        a0, a1 = (u0 + g + .02, lerp(u0, u1, .56)) if (zz // 4) % 2 else (lerp(u0, u1, .44), u1 - g - .02)
                        slab_(k, arc(c, R1 - .3, R1 + 1.35, a0, a1, m), zz, zz + .9, TRIM)
        # The lake, its isle, the way round it.
        R = 19.5
        m = k.by(12, 6, 4)
        o = [c] + [(c[0] + R * math.cos(PI / 2 * i / m), c[1] + R * math.sin(PI / 2 * i / m)) for i in range(m + 1)]
        water(k, o, z + .5)
        # The slender one, where the fan leaves the far corner free.
        drum(k, (39.4, 39.4), 7.2, z, 93, r, WATER, k.near, 8)
        if k.far:
            return
        kerb(k, grown_(o, .5), z, .75, .5, CAST)
        mound(k, (-39, -39), 3.6, 1.2, z + .4, k.by(10, 6, 4))
        verdure(k, [(-39, -39), (-41, -38)], z + 1, r, (6, 9))
        for i in range(cuts + 1):
            a = PI / 2 * i / cuts
            if 0 < i < cuts and k.near:
                u = (math.cos(a), math.sin(a))
                line(k, [(c[0] + 25 * u[0], c[1] + 25 * u[1], z + .4), (c[0] + 95 * u[0], c[1] + 95 * u[1], z + .4)], k.by(.16, .25, .3), ICE)
        line(k, [(c[0] + 22.6 * math.cos(PI / 2 * i / m), c[1] + 22.6 * math.sin(PI / 2 * i / m), z + .3) for i in range(m + 1)], .10, WHITE) if k.near else None
        verdure(k, [(47, 28), (28, 47), (46.5, 23), (23, 46.8)][:k.by(4, 2, 0)], z, r, (7, 10))


# ---- Where works may stand ----

def leaf(k, x, y, R, h, z, r, kind, hue):
    """A round field on a stem that opens under it: rings of green, or an orchard, or a house of glass."""
    n = k.by(26, 12, 6)
    if k.far:
        k.lathe([(R * .3, z), (R, h)], n, HULL, (x, y), top=CAST, flags=(0,))
        less(k, -2)
        if kind == 1:
            k.lathe([(R * .9, h), (0, h + 6)], n, TRIM, (x, y))
            leafy(k)
            return less(k, -1)
        return lawn(k, ring(x, y, R * .8, n), h + .4)
    if k.near:
        k.lathe([(R * .52, z - .05), (R * .34, lerp(z, h, .22)), (R * .24, lerp(z, h, .5)), (R * .30, lerp(z, h, .70)), (R * .46, h - 3.0), (R * .92, h - 1.2), (R, h - .9), (R, h)], n, [HULL] * 5 + [TRIM], (x, y), top=CAST)
    else:
        k.lathe([(R * .48, z - .05), (R * .27, lerp(z, h, .5)), (R * .46, h - 3.0), (R, h - .9), (R, h)], n, [HULL, HULL, HULL, TRIM], (x, y), top=CAST)
    less(k, -2)
    pane_rail(k, ring(x, y, R - .15, n), h, 1.1) if k.near else None
    hem(k, ring(x, y, R + .08, n), h - .45, .12, hue) if k.near else None
    if kind == 0:
        m = k.by(max(3, round(R / 3.4)), 2, 0)
        for j in range(m):
            round_lawn(k, (x, y), lerp(1.6, R - 1, (j + .16) / m), lerp(1.6, R - 1, (j + .84) / m), h + .35 + .05 * (j % 2), n)
        a = .7 * x
        k.bar((x, y, h + 2.6), (x + (R - 1) * math.cos(a), y + (R - 1) * math.sin(a), h + 1.7), k.by(.3, .8, 1), k.by(.4, .8, 1), HULL)
        less(k, 0, 1)
        if k.near:
            # The arm that waters it.
            k.lathe([(.5, h), (.4, h + 3)], 6, TRIM, (x, y))
            for j in range(1, m):
                e = lerp(1.6, R - 1, j / m)
                k.box(x + e * math.cos(a) - .15, x + e * math.cos(a) + .15, y + e * math.sin(a) - .15, y + e * math.sin(a) + .15, h, h + 2.2, TRIM)
    elif kind == 1:
        lawn(k, ring(x, y, R - 1.2, n), h + .35)
        q = k.by(int(R * .9), int(R * .4), 0)
        for j in range(q):
            a, e = 2.4 * j, (R - 2.6) * math.sqrt((j + .5) / q)
            tree(k, x + e * math.cos(a), y + e * math.sin(a), h + .3, r.uniform(4, 6), r)
    else:
        round_lawn(k, (x, y), R * .74, R - 1, h + .35, n)
        Q = R * .66
        k.lathe([(Q, h - .05), (Q, h + 1.5), (Q * .88, h + Q * .42), (Q * .55, h + Q * .74), (0, h + Q * .88)], n, [HULL, WATER, WATER, WATER], (x, y))
        less(k, -1)
        if k.near:
            for j in range(10):
                a = TAU * j / 10
                rod(k, [(x + Q * e * math.cos(a), y + Q * e * math.sin(a), h + g) for e, g in ((1.0, 1.4), (.89, Q * .42 + .1), (.56, Q * .74 + .1), (.02, Q * .88 + .1))], .12, HULL, 3)


def bloc19(k, p, s):
    """The farm: round fields on white stems, one over the edge of another like the leaves on a pond, and under them the
    pond; ways of glass go from a shaft in the midst to each."""
    r, z, k.plain = random.Random(s * 17 + 19), 32, True
    podium(k, ALL, z, 85, r, PLATES, GREEN)
    discs = [(-26, -25, 22.5, 47, 0), (25.5, 25, 23, 53, 0), (-28, 24, 18.5, 60, 0), (28.5, -24, 18.5, 42, 2), (4.5, -38, 10.8, 48, 1), (-4, 41, 8, 46, 2), (41.6, -0.5, 7.4, 47, 1), (-42.8, 0, 6, 50, 2)]
    with laid(k):
        for i, (x, y, R, h, kind) in enumerate(discs):
            if k.far and i in (5, 7):
                continue
            leaf(k, x, y, R, h, z, r, kind, (GREEN, WHITE)[i % 2])
        water(k, rect(-46, 46, -46, 46), z + .45)
        k.lathe([(2.8, z), (2.6, 76), (.5, 80), (0, 84.6)], k.by(14, 7, 4), [WATER, HULL, HULL], (0, 1))
        less(k, -1)
        if k.far:
            return
        kerb(k, rect(-46.4, 46.4, -46.4, 46.4), z, .8, .5, CAST)
        for zz in range(z + 8, 76, k.by(6, 18, 99)):
            k.lathe([(2.95, zz), (3.1, zz + .2), (2.95, zz + .4)], k.by(14, 7, 4), TRIM, (0, 1))
            lit(k, GREEN)
        for x, y, R, h, _ in discs[:k.by(5, 1, 0)]:
            d = Vector((x, y - 1))
            l = d.length
            bridge_to(k, (0, 1), (x * (l - R + .6) / l, 1 + (y - 1) * (l - R + .6) / l), h - .2, 2.6, 3.0, WHITE)
        # Causeways, the packing house, fish ponds with their rims.
        k.box(-46, 46, -1.0, 3.0, z, z + .9, CAST)
        less(k, 0)
        k.box(-2.4, 2.4, -46, 46, z, z + .95, CAST)
        less(k, 0)
        for i in range(k.by(15, 2, 0)):
            # Leaves that lie on the pond itself.
            x, y, R = ((-12, -9, 5), (12, 9, 5.4), (12, -13, 4.6), (-46, 45, 1), (43.5, -44, 4), (-43, 43.5, 4.6), (44, 43.6, 3.6), (-41.5, -44.4, 3), (13, 43, 4.4), (-15, -41, 3.4), (33, -4, 3), (-33, 1, 3.4), (-10, 31, 3.6), (8, -21, 3), (42, 12, 3.2))[i]
            if abs(x) + R > 45.6 or abs(y) + R > 48.4:
                continue
            k.lathe([(R * .8, z + .4), (R, z + 1.0), (R, z + 1.3)], k.by(14, 8, 5), HULL, (x, y), top=CAST)
            less(k, -2)
            round_lawn(k, (x, y), .7, R - .5, z + 1.6, k.by(14, 8, 5))
            tree(k, x, y, z + 1.3, r.uniform(4, 6), r) if i % 2 else None
        for q, h in (((-11, 13, 13, 25), 44), ((-46, -35, -11, 7), 41), ((31, 46, -6, 8), 40)):
            stand(k, *q, z, h, BANDS, ROOF)
            roof(k, q, h, r, ("panels", "plant"), 12) if k.near else None


def bloc20(k, p, s):
    """The sunflower: a round dish of mirrors, set as seeds are, all turned to the fire at the head of one thin tower;
    fat white tanks in the corners keep the heat for the night."""
    r, z, k.plain = random.Random(s * 17 + 20), 36, True
    podium(k, ALL, z, 85, r, STONE, AMBER)
    top = 82.5
    with laid(k):
        paving(k, z)
        n = k.by(48, 24, 8)
        h0, h1, R = z + 4, z + 13, 47.6
        k.lathe([(R - 1.6, z - .05), (R, h1 + .8), (R - 1.2, h1 + .8), (5, h0), (0, h0)], n, [BANDS, HULL, CAST, CAST], flags=(1, 0, 1, 0))
        head = Vector((0, 0, top - 4))
        if k.far:
            k.lathe([(5.2, h0), (2.2, top)], 4, HULL)
            for a, b in ((14, 23), (28, 43)):
                v = [(q * math.cos(TAU * i / 8), q * math.sin(TAU * i / 8), lerp(h0, h1, q / R) + (1.0 if q == a else 3.0)) for q in (b, a) for i in range(8)]
                raw(k, v, [((i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i), WATER, 0, None) for i in range(8)])
            for i, (x, y) in enumerate(((40.3, 40.3), (-40.3, 40.3))):
                k.lathe([(7.6, z), (7.6, z + 25 - 5 * i)], 5, HULL, (x, y))
            return
        m = k.by(20, 10, 5)
        k.lathe([(5.2, h0 - .1), (3.4, lerp(h0, top, .3)), (2.4, lerp(h0, top, .7)), (2.2, top - 7)], m, HULL, top=TRIM)
        k.lathe([(1.9, top - 7.1), (1.9, top - 1.5)], m, TRIM)
        less(k, -1, -2)
        lit(k, FLOOD)
        k.lathe([(2.5, top - 1.6), (2.3, top - .8), (0, top + .4)], m, HULL)
        sun = Vector((-.35, -.2, .91))
        for i in range(8, 141):
            a, q = 2.399963 * i, 3.72 * math.sqrt(i)
            c = Vector((q * math.cos(a), q * math.sin(a), lerp(h0, h1, (q - 5) / (R - 6.2)) + 2.5))
            if q > 44.4:
                continue
            u = ((head - c).normalized() + sun).normalized()
            x = u.cross(Vector((0, 0, 1))).normalized()
            y = u.cross(x) * -1
            w, t = 2.45, 2.0
            pts = [c + x * e * w + y * g * t for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(u) < 0:
                pts.reverse()
            v = [tuple(e) for e in pts]
            f = [((0, 1, 2, 3), WATER, 0, None)]
            if k.near:
                v += [tuple(e - u * .22) for e in pts]
                f += [((7, 6, 5, 4), HULL, 0, None)] + [((g, 4 + g, 4 + (g + 1) % 4, (g + 1) % 4), HULL, 0, None) for g in range(4)]
            raw(k, v, f)
            if k.near:
                k.box(c.x - .16, c.x + .16, c.y - .16, c.y + .16, c.z - 2.9, c.z - .1, TRIM)
                less(k, 0, 1)
        hem(k, ring(0, 0, R + .12, n), h1 + .3, k.by(.14, .22, .3), AMBER)
        edging(k, z, r, lambda x, y: 50.5 < math.hypot(x, y) < 57, 5.0)
        if k.near:
            # Ways between the mirrors: three spokes, a walk along the rim with its rail; sills round the wall.
            for i in range(3):
                a = i * TAU / 3 + 1.4
                k.bar((6 * math.cos(a), 6 * math.sin(a), h0 + .3), ((R - 1.4) * math.cos(a), (R - 1.4) * math.sin(a), h1 + .5), 1.6, .3, HULL)
            pane_rail(k, ring(0, 0, R - .3, n), h1 + .8, 1.1)
            for g in (4.2, 8.2):
                wheel(k, lambda a: [(R - 1.4, z + g), (R + .5, z + g), (R + .5, z + g + .9), (R - 1.4, z + g + .9)], n, [HULL])
            for i in range(24):
                a = TAU * i / 24
                with k.at(turn=a), k.wall((R - 1.3, -3.6), (R - 1.3, 3.6)):
                    sheet(k, (0, z + .3, .1), (7.2, 0, 0), (0, 3.4, 0), STALL, HALL + i % 8, (7.2, 3.4)) if i % 3 else None
        for i in range(k.by(48, 16, 0)):
            a = TAU * i / k.by(48, 16, 1)
            k.bar(((R - 1.4) * math.cos(a), (R - 1.4) * math.sin(a), z), ((R + .3) * math.cos(a), (R + .3) * math.sin(a), h1 + .5), .35, .8, HULL)
            less(k, 0, 1)
        for i in range(k.by(3, 3, 0)):
            # Stays of the tower, a walk round its neck.
            a = i * TAU / 3 + .4
            k.bar((13 * math.cos(a), 13 * math.sin(a), h0 + 1), (2.2 * math.cos(a), 2.2 * math.sin(a), 66), .5, .5, HULL)
        for zz in (52, 60, 68, top - 7.4):
            k.lathe([(3.5 if zz < 70 else 3.9, zz), (3.5 if zz < 70 else 3.9, zz + .35)], m, TRIM)
        blinker(k, 0, 0, top + 1.2, .5)
        for i, (x, y) in enumerate(((40.3, 40.3), (-40.3, 40.3), (40.3, -40.3), (-40.3, -40.3))):
            if i < 2:
                h = z + 24 - 5 * i
                k.lathe([(7.6, z - .05), (7.6, h), (5.0, h + 1.8), (0, h + 2.4)], k.by(24, 12, 5), [HULL, TRIM, TRIM], (x, y))
                less(k, -1)
                for g in (.25, .5, .75, 1.0) if k.near else (1.0,):
                    k.lathe([(7.75, lerp(z, h, g) - .5), (7.95, lerp(z, h, g) - .25), (7.75, lerp(z, h, g))], k.by(24, 12, 5), TRIM, (x, y))
                if k.near:
                    # The stair wound round it, the pipes to the tower.
                    for j in range(22):
                        a = .3 * j
                        with k.at(x, y, 0, a):
                            k.box(7.5, 8.8, -1.1, 1.1, lerp(z, h, j / 22), lerp(z, h, j / 22) + .3, TRIM)
                            less(k, 0, 5)
                    k.pipe([(x * .88, y * .88, h - 2), (x * .72, y * .72, h - 2), (x * .72, y * .72, z + 6)], .6, 6, HULL)
            elif i == 2:
                pavilion(k, x, y, 6.2, z, 13, BANDS, AMBER)
                cooler(k, x, y, z + 13.8, 1.2)
            else:
                k.lathe([(7.0, z - .05), (7.0, z + 9)], k.by(20, 10, 5), PLATES, (x, y), top=ROOF)
                less(k, -2)
                for j in range(k.by(5, 3, 0)):
                    a = TAU * j / k.by(5, 3, 1)
                    cooler(k, x + 4 * math.cos(a), y + 4 * math.sin(a), z + 9, 1.05)


def pill(x0, x1, y0, y1, n):
    """A long outline with round ends."""
    R, c = (y1 - y0) / 2, (y0 + y1) / 2
    return [(x1 - R + R * math.cos(a), c + R * math.sin(a)) for a in [lerp(-PI / 2, PI / 2, i / n) for i in range(n + 1)]] + [(x0 + R + R * math.cos(a), c + R * math.sin(a)) for a in [lerp(PI / 2, 1.5 * PI, i / n) for i in range(n + 1)]]


def bloc21(k, p, s):
    """Where the water is made clean: seven long basins with round ends, each a step under the last, blue, green with
    reeds or under glass; at their head a pump hall whose roof runs in waves, three thin standpipes."""
    r, z, k.plain = random.Random(s * 17 + 21), 34, True
    podium(k, ALL, z, 85, r, STONE, TEAL)
    with laid(k):
        paving(k, z)
        n = k.by(9, 5, 2)
        kinds = "wrwgwrw"
        for i in range(7):
            y0, h = -48.4 + 13.85 * i, z + 4 + 3.4 * i
            o = pill(-48.4, 28, y0, y0 + 13.4, n) if not k.far else rect(-46.5, 26, y0, y0 + 13.4)
            skin(k, [(o, z - .1), (o, h)], (CAST, STONE)[h - z > 12], CAST)
            less(k, -2)
            q = grown(o, -1.5)
            if kinds[i] == "w":
                water(k, q, h + .3)
            elif kinds[i] == "r":
                lawn(k, q, h + .3)
            else:
                with k.at(-10.2, y0 + 6.7, 0):
                    k.barrel(-31, 31, 10.6, h - .05, h + 1.2, 5.2, HULL, WATER, WATER, k.by(10, 6, 2))
                    if k.near:
                        for j in range(13):
                            x = lerp(-30.8, 30.8, j / 12)
                            rod(k, [(x, 5.4 * math.cos(PI * e / 6), h + 1.2 + 5.35 * math.sin(PI * e / 6)) for e in range(7)], .14, HULL, 3)
            if k.far:
                continue
            kerb(k, o, h, .9, .8, HULL) if k.near else None
            hem(k, grown(o, .08), h - .5, k.by(.10, .18, .3), TEAL) if k.near or i % 2 == 0 else None
            c = y0 + 6.7
            if kinds[i] == "w":
                # The wall the water goes round; wheels that stir it, a bridge over them.
                k.box(-41, 20.6, c - .35, c + .35, h - .1, h + 1.0, HULL)
                less(k, 0)
                if not k.near and i == 6:
                    for x in (-34, 10):
                        k.box(x - 1.4, x + 1.4, y0 + .3, y0 + 13.1, h + 1.7, h + 2.95, TRIM)
                for x in (-34, -20, -5, 10) if k.near else ():
                    k.box(x - 1.4, x + 1.4, y0 + .3, y0 + 13.1, h + 1.7, h + 1.95, TRIM)
                    for e in (-1.4, 1.4):
                        k.box(x + e - .04, x + e + .04, y0 + .3, y0 + 13.1, h + 2.85, h + 2.95, TRIM)
                    for e in (-3.2, 3.2):
                        k.box(x - 1.0, x + 1.0, c + e - 1.1, c + e + 1.1, h + 1.9, h + 3.4, MACHINE, HULL)
                        less(k, 0)
                if k.near:
                    for e in (-3.2, 3.2):
                        flat(k, rect(x + 6, x + 6.8, c + e - 2, c + e + 2), h + .5, HULL)
            elif kinds[i] == "r":
                for j in range(k.by(22, 5, 0)):
                    x = lerp(-42, 21, (j + .5) / k.by(22, 5, 1))
                    tree(k, x, c + r.uniform(-4, 4), h + .2, r.uniform(3.4, 5.4), r)
                if k.near:
                    flat(k, rect(-46, 26, c - .8, c + .8), h + .5, CAST)
            if k.near:
                # Its rail towards the drop, a lamp here and there, the pipe that feeds it.
                for e in range(12):
                    x = lerp(-38, 18, e / 11)
                    k.box(x - .06, x + .06, y0 + .1, y0 + .22, h + .8, h + 2.0, TRIM)
                    less(k, 0, 1)
                    if e % 4 == 1:
                        k.box(x - .5, x + .5, y0 + .3, y0 + .5, h + 1.0, h + 1.2, TRIM)
                        lit(k, WHITE)
                k.box(-38, 18, y0 + .12, y0 + .20, h + 1.95, h + 2.05, TRIM)
                k.pipe([(28.3, c, h - 1.6), (31.2, c, h - 1.6)], .8, 8, HULL)
                less(k, -1, -2)
            if i and k.near:
                # What falls from this one into the one below, at one end and at the other by turns.
                x = 18 if i % 2 else -40
                k.box(x - 3, x + 3, y0 - 1.6, y0 + 1.7, h - .5, h + .35, HULL)
                sheet(k, (x - 2.6, y0 - 1.7, h - 3.1), (5.2, 0, 0), (0, 0, 3.4), TUBE, POOL, (5.2, 3.4))
        if not k.far:
            # The high wall of the last, towards the street: piers, lit halls of pumps between them, pipes that come down.
            with k.wall((21.3, y0 + 13.4), (-41.7, y0 + 13.4)):
                q = k.by(12, 5, 0)
                for i in range(q + 1):
                    k.box(63 * i / q - .7, 63 * i / q + .7, z, h - 1.2, -SUNK, 1.0, HULL)
                    less(k, 0)
                for i in range(k.by(12, 0, 0)):
                    x = 63 * i / 12 + 1.2
                    if i % 3 != 2:
                        sheet(k, (x, z + .3, .12), (2.85, 0, 0), (0, 5.4, 0), STALL, HALL + i % 8, (2.85, 5.4))
                        k.box(x, x + 2.85, z + 8, h - 3, -SUNK, .5, BANDS)
                        less(k, 0)
                    else:
                        for e in (.5, 1.5, 2.5):
                            k.pipe([(x + e, z, .7), (x + e, h - 2.5 - e, .7), (x + e, h - 2.5 - e, -.2)], .36, 6, TRIM)
                            less(k, -1, -2)
                k.box(0, 63, z + 6.4, z + 6.9, -SUNK, 1.05, HULL)
                less(k, 0)
        # The pump hall.
        m = k.by(36, 12, 6)
        ys = [lerp(-48.4, 20, i / m) for i in range(m + 1)]
        wave = [z + k.by(23, 23.6, 23) + 4.2 * math.sin(TAU * i / m * 3.0) if not k.far else z + 23 + (4.4 if i % 2 else -4) for i in range(m + 1)]
        rampart(k, [(39.6, y) for y in ys], 17.4, z - .1, wave, WATER, HULL)
        painted(k, lambda i, q: WATER if i % 3 == 1 and (i // 3) % k.by(12, 4, 2) in k.by((4, 5, 6), (1,), (1,)) else q)
        for i, (x, y, h) in enumerate(((36, 30.5, 84), (44.6, 35, 75), (37, 42.5, 67))):
            j = k.by(16, 9, 3)
            k.lathe([(3.4, z - .05), (2.3, lerp(z, h, .5)), (1.7, h - 5), (2.0, h - 3), (1.5, h - .6), (0, h)] if not k.far else [(3.4, z), (1.6, h)], j, HULL, (x, y))
            if k.far:
                continue
            for g in k.by((.2, .4, .6, .8), (.6,), ()):
                e = lerp(3.4, 2.3, g * 2) if g < .5 else lerp(2.3, 1.7, g * 2 - 1)
                k.lathe([(e + .1, lerp(z, h, g)), (e + .35, lerp(z, h, g) + .3), (e + .1, lerp(z, h, g) + .6)], j, TRIM, (x, y))
                lit(k, TEAL)
        if k.far:
            return
        for x in (30.9, 48.3):
            rod(k, [(x, y, t + .1) for y, t in zip(ys, wave)], k.by(.35, .5, 0), HULL, 4)
        for i in range(k.by(17, 4, 0)):
            y = lerp(-48.2, 19.8, i / k.by(16, 3, 1))
            t = z + 23 + 4.2 * math.sin(TAU * (y + 48.4) / 68.4 * 3.0)
            for x in (30.85, 48.35):
                k.box(x - .5, x + .5, y - .3, y + .3, z - .1, t, HULL)
                less(k, 0, 1)
            if k.near and i < 16:
                k.box(31, 48.2, y - .12, y + .12, t - .2, t + .35, TRIM)
        for a, b in (((31, -48.4), (48.2, -48.4)), ((48.2, 20), (31, 20))):
            hall(k, a, b, z + .3, 9, 3, .15)
        pool(k, (40, 48, 23.5, 28), z, r) if k.near else None
        verdure(k, [(46, 46), (42, 47), (31, 46), (31, 25)][:k.by(4, 2, 0)], z, r, (6, 8))


# ---- Where halls may stand ----

def bloc22(k, p, s):
    """The house of music: seven white shells one in the other from corner to corner, the highest in the midst, glass and
    light in the mouth of each; on either side a mirror of water, grass that slopes, a low house."""
    r, z, k.plain = random.Random(s * 17 + 22), 42, True
    podium(k, ALL, z, 95, r, WATER, WHITE, CAST)
    with laid(k):
        paving(k, z)
        edging(k, z, r, lambda x, y: 51 < math.hypot(x, y) < 63 and x * y < 0 and abs(x + y) > 24, 6.0)
        edging(k, z, r, lambda x, y: x * y > 0 and 51 < math.hypot(x, y) < 55, 6.0)
    with laid(k), k.at(0, 0, 0, PI / 4):
        n = k.by(16, 10, 4)
        rows = ((-48, 11.5, 13, -1), (-33, 18, 24, -1), (-17, 24, 35, -1), (2, 27, 47, 0), (21, 24, 37, 1), (36.5, 18, 26, 1), (50, 11.5, 14.5, 1))
        for i, (c, w, h, d) in enumerate(rows):
            if k.far and i in (0, 6):
                continue
            d_ = d or 1
            sect = lambda x, e, lift=0: [(x, w * e * math.cos(PI * j / n), z + lift + (h * e) * math.sin(PI * j / n) ** .82) for j in range(n + 1)]
            L = 9.5
            lines = [sect(c + d_ * L, 1.0), sect(c + d_ * L * .3, .99), sect(c - d_ * L * .5, .90), sect(c - d_ * L * 1.15, .74)] if d else [sect(c + L, .96), sect(c + L * .4, 1.0), sect(c - L * .4, 1.0), sect(c - L, .96)]
            if k.far:
                lines = [lines[0], lines[-1]]
            v, f = [q for l in lines for q in l], []
            m = n + 1
            run = [0.0]
            for j in range(n):
                run.append(run[-1] + math.dist(lines[0][j], lines[0][j + 1]))
            for a in range(len(lines) - 1):
                x0, x1 = lines[a][0][0], lines[a + 1][0][0]
                for j in range(n):
                    q = (a * m + j, a * m + j + 1, a * m + m + j + 1, a * m + m + j)
                    uv = [(run[j], x0), (run[j + 1], x0), (run[j + 1], x1), (run[j], x1)]
                    if d_ > 0:
                        f.append((q, HULL if d else HULL, 1, uv))
                    else:
                        f.append((tuple(reversed(q)), HULL, 1, uv[::-1]))
            out(k, v, f, (c, 0, z))
            for e, l in ((d_, lines[0]),) + (((-1, lines[-1]),) if not d or k.far else ()):
                # The mouth: a lip, panes set back behind it, a lit hall at their foot.
                x = l[0][0]
                mid = Vector((x, 0, z))
                near_ = [tuple(mid + (Vector(q) - mid) * .945) for q in l]
                back = [(x - e * 2.2, q[1], q[2]) for q in near_]
                g = [((j, j + 1, m + j + 1, m + j), HULL, 0, None) for j in range(n)] + [((m + j, m + j + 1, 2 * m + j + 1, 2 * m + j), TRIM, 0, None) for j in range(n)]
                if k.far:
                    raw(k, [*l], [(tuple(range(m)) if e > 0 else tuple(reversed(range(m))), WATER, 0, None)])
                    continue
                raw(k, [*l, *near_, *back], g if e < 0 else [(tuple(reversed(q)), *t) for q, *t in g])
                raw(k, back, [(tuple(range(m)) if e > 0 else tuple(reversed(range(m))), WATER, 0, None)])
                line(k, [(q[0] + e * .1, q[1], q[2]) for q in l], k.by(.13, .22, .3), WHITE)
                if k.near:
                    for j in range(-3, 4):
                        y = j * w * .26
                        top = z + h * l[n // 2][2] / l[n // 2][2] * .92 * max(0, 1 - (y / (w * .94)) ** 2) ** .41
                        if abs(y) < w * .9:
                            k.box(x - e * 2.2 - .15, x - e * 2.2 + .45 * e + .15, y - .16, y + .16, z, top, HULL)
                            less(k, 0)
                    a, b = ((x - e * 1.9, -w * .8), (x - e * 1.9, w * .8))
                    hall(k, *((a, b) if e > 0 else (b, a)), z + .2, min(5.6, h * .3), i, .1, False)
            if k.near:
                for g in (.14, .28, .42, .57, .71, .86):
                    # Seams over the back, from the mouth to where the next shell covers it.
                    a, b = min(int(g * 3), 2), g * 3 - min(int(g * 3), 2)
                    l = [Vector(q).lerp(Vector(e), b) for q, e in zip(lines[a], lines[a + 1])]
                    rod(k, [(q.x, q.y * 1.004, z + (q.z - z) * 1.004 + .05) for q in l], .13, TRIM, 3)
                for j in range(2, n - 1, 2):
                    rod(k, [(l[j][0], l[j][1] * 1.004, z + (l[j][2] - z) * 1.004 + .05) for l in lines], .13, TRIM, 3)
        if k.near:
            for x in range(-27, 34, 6):
                for e in (-1, 1):
                    # Lamps, seats, beds along the foot of the shells.
                    bed(k, (x - 2.2, x + 2.2, e * 28.6 - .8, e * 28.6 + .8), z, r, .5, 1, (3.5, 5))
                    k.box(x + 2.9, x + 3.1, e * 28.6 - .1, e * 28.6 + .1, z, z + 4.2, TRIM)
                    less(k, 0, 1)
                    k.box(x + 2.4, x + 3.6, e * 28.6 - .15, e * 28.6 + .15, z + 4.2, z + 4.4, TRIM)
                    lit(k, WHITE)
        for e in (-1, 1):
            # The two corners left: water with a rim, grass, a low house that keeps to the edge.
            o = [(-17, e * 30.5), (19, e * 30.5), (11, e * 39), (-9, e * 39)][::e]
            if e > 0:
                water(k, o, z + .45)
                if not k.far:
                    kerb(k, grown_(o, .4), z, .7, .5, CAST)
            else:
                k.loft([(o, z), (grown_(o, -2.5), z + 4)], TRIM)
                leafy(k)
                less(k, -2)
            h = z + (16 if e > 0 else 24)
            q = [(-21, e * 42.5), (21, e * 42.5), (2, e * 61.5), (-2, e * 61.5)][::e]
            skin(k, [(q, z - .1), (q, h)], (BANDS, PIERS)[e > 0], ROOF)
            less(k, -2)
            lawn(k, grown_(q, -1), h + .35)
            if k.far:
                continue
            kerb(k, q, h, 1.0, .3, HULL)
            for j in range(1, int((h - z) / 4), k.by(1, 2, 9)):
                slab_(k, grown_(q, 1.0), z + 4 * j, z + 4 * j + .8, HULL)
            verdure(k, [(-12, e * 45.5), (-5, e * 47), (3, e * 45), (11, e * 46), (1, e * 53)][:k.by(5, 2, 0)], h + .3, r, (4, 6.5))
            verdure(k, [(x, e * 33.5) for x in (-32, -26, 27, 33)][:k.by(4, 2, 0)], z, r, (6, 9))


def out(k, v, f, c):
    """An open skin, turned so that it looks away from a place inside it."""
    c, n = Vector(c), 0.0
    for q, *_ in f:
        a, b, d = (Vector(v[i]) for i in q[:3])
        n += (b - a).cross(d - a).dot(a - c)
    raw(k, v, f if n > 0 else [(tuple(reversed(q)), m, g, uv and uv[::-1]) for q, m, g, uv in f])


def bloc23(k, p, s):
    """The winter gardens: three long vaults of glass meet under a dome, a letter no alphabet has; in the angles between
    them houses in steps, water in beds of stone, one thin hotel."""
    r, z, k.plain = random.Random(s * 17 + 23), 40, True
    podium(k, ALL, z, 95, r, PLATES, GREEN)
    c = (0, -3)
    with laid(k):
        paving(k, z)
        for i, (a, L, w, h) in enumerate(((PI / 2, 41.5, 20, 24), (PI * 7 / 6, 42, 20, 20), (-PI / 6, 42, 20, 21.6))):
            with k.at(*c, 0, a):
                n = k.by(12, 6, 4)
                k.barrel(6, L, w, z - .1, z + h - 10, 10, WATER, WATER if not k.far else HULL, WATER, n)
                if k.far:
                    continue
                for j in range(k.by(5, 2, 0)):
                    # Every other bay of the vault is white.
                    x = lerp(18, L - 1.5, j / k.by(4, 1, 1))
                    k.barrel(x - 1.7, x + 1.7, w + .7, z + h - 11, z + h - 10, 10.35, HULL, HULL, HULL, n)
                m = k.by(20, 10, 5)
                k.lathe([(w / 2, z - .05), (w / 2, z + h - 10), (w / 2 * .92, z + h - 6.2), (w / 2 * .70, z + h - 2.9), (w / 2 * .38, z + h - .8), (0, z + h - .05)], m, [WATER] * 5, (L, 0))
                less(k, -1)
                painted(k, lambda i, q: HULL if i >= m and i % m % 4 == 0 else q)
                for j in range(k.by(9, 0, 0)):
                    # Ribs that come down to the deck; one in three is lit.
                    x = lerp(15, L, j / k.by(8, 3, 1))
                    b = [(x, w / 2 + .5, z)] + [(x, (w / 2 + .25) * math.cos(PI * q / 8), z + h - 10 + 10.3 * math.sin(PI * q / 8)) for q in range(9)] + [(x, -w / 2 - .5, z)]
                    k.beam(b, .5, .6, HULL, (1, 0, 0))
                    if j % 3 == 1:
                        line(k, [(u, v * 1.03, t + .4) for u, v, t in b[1:-1]], .10, GREEN)
                for e in (-1, 1):
                    k.box(14, L, *sorted((e * (w / 2 - .2), e * (w / 2 + .9))), z + h - 10.3, z + h - 9.7, HULL)
                    if k.near:
                        tube(k, (15, e * (w / 2 + .95), z + h - 10), (L, e * (w / 2 + .95), z + h - 10), .09, WHITE)
        n = k.by(32, 16, 5)
        R = 17
        if k.far:
            k.lathe([(R, z), (R, z + 21), (R * .8, z + 33), (3, z + 41), (0, z + 54)], n, [WATER, HULL, HULL, HULL], c)
            less(k, -1)
            k.lathe([(6.4, z), (6.4, 92)], 5, WATER, (40.5, 9.5), top=ROOF)
            less(k, -2)
            for e in (-1, 1):
                for y0, y1, m in ((28, 48.5, 8 if e < 0 else 7), (17.4, 28, 3)):
                    q = tuple(sorted((e * (15 if m > 3 else 30.5), e * 48.5))) + (y0, y1)
                    stand(k, *q, z, z + 4 * m, PIERS, ROOF)
                    k.box(q[0] + 2, q[1] - 2, q[2] + 2, q[3] - 2, z + 4 * m - .1, z + 4 * m + 5.4, TRIM)
                    leafy(k)
                    less(k, 0)
            return water(k, rect(-9, 9, -47, -28), z + .5)
        k.lathe([(R, z - .05), (R, z + 21)], n, WATER, c, top=TRIM)
        less(k, -2)
        k.lathe([(R + 1.2, z + 20.4), (R + 1.2, z + 21.8)], n, HULL, c, top=HULL)
        k.lathe([(R, z + 21.7), (R * .95, z + 27), (R * .78, z + 33), (R * .5, z + 38), (R * .17, z + 40.6)], n, WATER, c, top=TRIM)
        less(k, -2)
        painted(k, lambda i, q: HULL if q == WATER and i % n % 4 < 2 else q)
        k.lathe([(R * .19, z + 40.4), (R * .17, z + 44), (.5, z + 46), (0, z + 54)], k.by(12, 8, 4), [WATER, HULL, HULL], c)
        if not k.far:
            hem(k, ring(*c, R + 1.3, n), z + 21.2, k.by(.14, .24, .3), GREEN)
            hem(k, ring(*c, R * .2, k.by(12, 8, 4)), z + 44, k.by(.12, .2, .3), WHITE)
            for i in range(k.by(16, 0, 0)):
                a = TAU * i / 16
                rod(k, [(c[0] + R * e * math.cos(a), c[1] + R * e * math.sin(a), z + h) for e, h in ((1.01, 21.8), (.96, 27.1), (.79, 33.1), (.51, 38.1), (.18, 40.7))], .2, HULL, 3)
        # In the angles: steps of houses on either side of the long arm, a parterre before the dome.
        for e in (-1, 1):
            for j, (g, m) in enumerate(((0, 8), (8.5, 6), (16, 3))):
                h = z + 4 * (m if e < 0 else m - 1) + .05
                x0, x1 = 14.5 + g, 48.5
                o = [(e * x0, 48.5 - 10.5 * j), (e * x0, 38.4 - 10.5 * j), (e * x1, 38.4 - 10.5 * j), (e * x1, 48.5 - 10.5 * j)][::1 if e > 0 else -1]
                skin(k, [(o, z - .1), (o, h)], (PIERS, BANDS)[j % 2], ROOF)
                less(k, -2)
                lawn(k, grown_(o, -.9), h + .32)
                if k.far:
                    continue
                kerb(k, o, h, 1.0, .3, HULL)
                if k.near:
                    verdure(k, [(e * lerp(x0 + 3, x1 - 3, q / 4), 43.4 - 10.5 * j) for q in range(5)], h + .3, r, (4, 6))
                else:
                    k.box(*sorted((e * (x0 + 2), e * (x1 - 2))), 41 - 10.5 * j, 46 - 10.5 * j, h, h + 5.2, TRIM)
                    leafy(k)
                    less(k, 0)
                a, b = o[1 if e > 0 else 2], o[2 if e > 0 else 1]
                a, b = ((e * x0, 38.4 - 10.5 * j), (e * x1, 38.4 - 10.5 * j))[::e]
                with k.wall(a, b):
                    l = math.dist(a, b)
                    for q in range(1, int((h - z) / 4 + .1), k.by(1, 4, 9)):
                        k.box(.4, l - .4, z + 4 * q - .1, z + 4 * q + .9, -SUNK, 1.6, HULL, CAST)
                        less(k, 0)
            if k.near:
                # Their backs, over the street: bays from the deck up, balconies between them, storey by storey.
                h, a, b = (72, (-14.5, 48.5), (-48.5, 48.5)) if e < 0 else (68, (48.5, 48.5), (14.5, 48.5))
                with k.wall(a, b):
                    for i in range(4):
                        k.box(1 + 9.6 * i, 4.2 + 9.6 * i, z + 4, h - 2, -SUNK, 1.0, BANDS, HULL)
                        less(k, 0)
                    for i in range(3):
                        for q in range(1, (h - z) // 4):
                            u = 4.9 + 9.6 * i + (q + i) % 2 * 1.6
                            k.box(u, u + 3.4, z + 4 * q - .1, z + 4 * q + .9, -SUNK, 1.4, HULL, CAST)
                            less(k, 0)
        drum(k, (40.5, 9.5), 6.4, z, 91, r, WATER, not k.far, 8)
        water(k, rect(-9, 9, -47, -28), z + .5)
        if k.far:
            return
        kerb(k, rect(-9.5, 9.5, -47.5, -27.5), z, .75, .5, CAST)
        for e in (-1, 1):
            o = [(e * 12, -47.5), (e * 30, -47.5), (e * 12, -36)][::e]
            lawn(k, o, z + .3)
            kerb(k, o, z, .6, .4, CAST)
            verdure(k, [(e * 14, -46), (e * 19, -45.8), (e * 24, -46), (e * 14, -41)][:k.by(4, 2, 0)], z + .3, r, (6, 9))
        verdure(k, [(-44, 10), (-40, 4), (-45, 1)][:k.by(3, 2, 0)], z, r, (7, 11))
        edging(k, z, r, lambda x, y: y < -36 and 12 < abs(x) < 46 or abs(x) > 40 and -16 < y < 0, 6.0) if k.near else None
        k.lathe([(1.6, z + .4), (1.2, z + 2), (2.6, z + 2.6), (.3, z + 3.4), (0, z + 9)], 10, HULL, (0, -37.5)) if k.near else None


def bloc24(k, p, s):
    """The baths: eight white tents drawn up to their masts over pools of warm water; in the midst one tent was left out,
    and there one swims under the sky."""
    r, z, k.plain = random.Random(s * 17 + 24), 40, True
    podium(k, ALL, z, 95, r, BANDS, TEAL, CAST)
    xs, ys = (-48.8, -17.5, 13, 48.8), (-48.8, -13, 17, 48.8)
    peak = ((31, 44, 27), (24, 0, 36), (39, 22, 30))
    n = k.by(24, 12, 4)
    prof = ((1, 0), (.84, .05), (.64, .16), (.45, .33), (.28, .56), (.15, .80), (.07, 1)) if k.near else ((1, 0), (.64, .16), (.28, .56), (.07, 1)) if not k.far else ((1, 0), (.36, .40), (.07, 1))
    with laid(k):
        paving(k, z)
        for i in range(3):
            for j in range(3):
                x0, x1, y0, y1 = xs[i] + .5, xs[i + 1] - .5, ys[j] + .5, ys[j + 1] - .5
                x, y, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, peak[i][j]
                zb = z + k.by(7, 7, 2)
                h += z + 7 - zb if h else 0
                if not h:
                    q = pill(x0 + 2, x1 - 2, y0 + 4, y1 - 4, k.by(8, 5, 2))
                    water(k, grown(q, -.8), z + .5)
                    if k.far:
                        continue
                    kerb(k, q, z, .8, .7, HULL)
                    hem(k, grown(q, .1), z + .5, k.by(.08, .16, .3), TEAL)
                    if k.near:
                        for e in range(12):
                            u = x0 + 3 + 2.2 * e
                            for t in (y0 + 1.8, y1 - 2.0):
                                k.box(u - .35, u + .35, t - .9, t + .9, z, z + .4, HULL)
                                less(k, 0)
                    continue

                def edge(f, t):
                    # From a square with round corners to a circle; its hem rides up between the corners.
                    e = 2 / lerp(8, 2, t)
                    a = TAU * (f + .5) / n
                    u, v = math.cos(a), math.sin(a)
                    c = lerp(w, min(w, d), t), lerp(d, min(w, d), t)
                    return math.copysign(abs(u) ** e, u) * c[0], math.copysign(abs(v) ** e, v) * c[1], abs(math.sin(2 * a))
                rings = []
                for f, g in prof:
                    t = min(1, (1 - f) * 1.5)
                    o = [edge(q, t) for q in range(n)]
                    rings.append([(x + u * f, y + v * f, zb + h * g + (0 if k.far else 2.2 * (1 - b) * max(0, 1 - 5 * g))) for u, v, b in o])
                m, v, f = len(rings), [q for o in rings for q in o], []
                per = 2 * (w + d) * 2 / n
                along, up = [0.0], 0.0
                for a in range(m - 1):
                    up = along[-1] + math.dist(rings[a][0], rings[a + 1][0])
                    along.append(up)
                    for q in range(n):
                        e, (s0, s1) = (q + .5) * per, (math.dist(rings[b][q], rings[b][(q + 1) % n]) for b in (a, a + 1))
                        f.append(((a * n + q, a * n + (q + 1) % n, a * n + n + (q + 1) % n, a * n + n + q), HULL, 1, [(e - s0 / 2, along[a]), (e + s0 / 2, along[a]), (e + s1 / 2, up), (e - s1 / 2, up)]))
                f.append((tuple(range((m - 1) * n, m * n)), TRIM, 0, None))
                raw(k, v, f)
                if k.lod == 1:
                    # (Under it, dark.)
                    stand(k, x0 + 2, x1 - 2, y0 + 2, y1 - 2, z, zb + .5, WATER)
                    less(k, 0)
                if k.far:
                    continue
                if k.near:
                    raw(k, rings[0], [(tuple(reversed(range(n))), TRIM, 0, None)])
                    o = rect(x0 + 2.2, x1 - 2.2, y0 + 2.2, y1 - 2.2)
                    for q in range(4):
                        a, b = o[q], o[(q + 1) % 4]
                        l = math.dist(a, b)
                        with k.wall(a, b):
                            k.box(0, l, z, zb + 2.4, -.2, 0, WATER)
                            less(k, 0, 1)
                            sheet(k, (.6, z + .2, .1), (l - 1.2, 0, 0), (0, 4.4, 0), STALL, HALL + (i + 3 * j + q) % 8, (l - 1.2, 4.4))
                        with k.at(*o[q]):
                            k.bar((0, 0, z), ((-1.6, 1.6, 1.6, -1.6)[q], (-1.6, -1.6, 1.6, 1.6)[q], zb + .4), .4, .4, HULL)
                line(k, [*rings[0], rings[0][0]], .11, WHITE) if k.near else None
                for q in range(0, n, k.by(3, 3, 9)):
                    # Seams from the hem to the head.
                    if k.near or q % 2 == 0:
                        rod(k, [(a, b, c + .1) for a, b, c in [o[q] for o in rings]], k.by(.12, .25, 0), TRIM, 3)
                tz = zb + h
                R = min(w, d) * .07
                k.lathe([(R + .2, tz - .2), (R + .2, tz + 1.0), (.25, tz + 1.6), (.12, min(94, tz + 6.5))], k.by(10, 6, 4), [TRIM, HULL, TRIM], (x, y))
                hem(k, ring(x, y, R + .3, 10), tz + .5, .12, TEAL) if k.near else None
                if k.near:
                    blinker(k, x, y, min(94, tz + 6.5), .22)
                    for u, v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                        # Stays from the mast to a post at each corner, over the cloth.
                        k.bar((u, v, z), (u, v, zb + 5.5), .4, .4, HULL)
                        k.bar((x, y, min(94, tz + 6.5) - .8), (u, v, zb + 5.4), .12, .12, TRIM)
        if k.near:
            for i in range(4):
                for j in range(4):
                    x, y = xs[i], ys[j]
                    if 0 < i < 3 and 0 < j < 3:
                        tree(k, x, y, z, r.uniform(6, 8), r)
