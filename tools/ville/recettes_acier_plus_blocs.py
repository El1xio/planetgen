"""Style "acier": twelve blocks more, each with an outline of its own over the flat decks: a split dome, a coil, crossed arches,
drums, a green valley, waves, a turbine, kilns, a fan, scales, a hung roof, a cross of glass. See recettes_acier.py."""
import math
import random
from kit import BANDS, DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, WATER, grown, lerp, rect, ring, soft
from mathutils import Matrix, Vector
from recettes_neon import ENGINE, STALL, TUBE, coded, laid, less, stand
from recettes_verre import LEAVES, dish, hem, inset, leafy, line, raw, rod, sheet, strip
from recettes_acier import AMBER, FLOOD, HALL, ICE, TEAL, WARM, at_z, bay, beacon, blind_, chimney, crown, deckmass, gear, glare, ground, hull, kept, mass, mast_, portal, spot, storey, well
from recettes_acier_quartiers import afar, area_, bush, drum_, flame, gangway, lamp, lift, lump, pie, rail_


# ---- Words: things that bend ----

def sweep(k, S, mats, ends=(STONE, STONE), skip=(), flags=0, loop=False):
    """A closed thing through sections of as many points, one after another along a way. mats: a matter to each side of the
    section, or a function of (length, side); skip: sides left out, for nobody sees them; flags: 1 where it is round."""
    n, m = len(S[0]), len(S)
    mat = mats if callable(mats) else (lambda i, j: mats[j % len(mats)]) if isinstance(mats, (list, tuple)) else lambda i, j: mats
    flag = flags if callable(flags) else lambda i, j: flags
    v, f, gone, along = [tuple(p) for s in S for p in s], [], [], 0.0
    for i in range(m if loop else m - 1):
        a, b, across = S[i], S[(i + 1) % m], 0.0
        l = max(math.dist(p, q) for p, q in zip(a, b))
        for j in range(n):
            e, g, i1 = (j + 1) % n, flag(i, j), (i + 1) % m
            w = max(math.dist(a[j], a[e]), math.dist(b[j], b[e]))
            if j in skip:
                gone.append(len(f))
            f.append(((i * n + j, i * n + e, i1 * n + e, i1 * n + j), mat(i, j), g, [(along, across), (along, across + w), (along + l, across + w), (along + l, across)] if g == 1 else None))
            across += w
        along += l
    if not loop:
        f.append((tuple(reversed(range(n))), ends[0], 0, None))
        f.append((tuple(range((m - 1) * n, m * n)), ends[1], 0, None))
        gone += [len(f) - 2 + i for i in (0, 1) if ends[i] is None]
    k.put(v, [(c, TRIM if a is None else a, g, uv) for c, a, g, uv in f])
    if gone:
        less(k, *gone)


def bow(c, R, a0, a1, n, squash=1.0):
    """Points on an arc."""
    return [(c[0] + R * math.cos(lerp(a0, a1, i / n)), c[1] + R * squash * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]


def off(P, d, loop=False):
    """A line of the plan moved d metres to its right (out of a house whose front it is, walked from left to right)."""
    out, m = [], len(P)
    for i in range(m):
        a = P[i - 1] if i or loop else None
        b = P[(i + 1) % m] if i < m - 1 or loop else None
        t = [((q[0] - p[0]) / (math.dist(p, q) or 1), (q[1] - p[1]) / (math.dist(p, q) or 1)) for p, q in ((a, P[i]), (P[i], b)) if p and q]
        x, y = sum(q[0] for q in t), sum(q[1] for q in t)
        s = d * len(t) / max(x * x + y * y, .5)
        out.append((P[i][0] + y * s, P[i][1] - x * s))
    return out


def band(k, A, B, z0, za, zb=None, mats=(PIERS, ROOF, STONE), ends=(STONE, STONE), loop=False, more=()):
    """A long mass between two lines of the plan (A its front, B its back), its top as high as za and zb say, at every point
    or everywhere. mats: front, top, back."""
    za = za if isinstance(za, (list, tuple)) else [za] * len(A)
    zb = za if zb is None else zb if isinstance(zb, (list, tuple)) else [zb] * len(A)
    z0 = z0 if isinstance(z0, (list, tuple)) else [z0] * len(A)
    sweep(k, [[(*a, z), (*a, p), (*b, q), (*b, z)] for a, b, z, p, q in zip(A, B, z0, za, zb)], (*mats, TRIM), ends, (3, *more), 0, loop)


def lip(k, P, z, out, h=.4, deep=.3, mat=STONE, loop=False, top=None, tall=None):
    """A ledge along a line of the plan: its under side, its face, its top. top: LEAVES, and it is planted."""
    a, b = off(P, -deep, loop), off(P, out, loop)
    z = z if isinstance(z, (list, tuple)) else [z] * len(P)
    sweep(k, [[(*p, u), (*q, u), (*q, u + h), (*p, u + (tall or h))] for p, q, u in zip(a, b, z)], (TRIM, mat, mat if top is None else TRIM, TRIM), (mat, mat), (3,), 0, loop)
    if top is not None:
        verdure(k)


def verdure(k):
    """What the last thing shows to the sky in TRIM, planted."""
    x, f = k.heaps[k.into][-1], []
    for c, m, g, uv in x.f:
        n = (x.v[c[1]] - x.v[c[0]]).cross(x.v[c[2]] - x.v[c[0]]).normalized()
        if m == TRIM and n.z > .5:
            m, g, uv = ENGINE, 1, coded(TUBE * 17 + LEAVES, [(x.v[q].x, x.v[q].y) for q in c])
        f.append((c, m, g, uv))
    x.f = f


def turf(k, o, z, h=.7):
    """A bed of green, an outline drawn up a little."""
    o = o if area_(o) > 0 else o[::-1]
    v, n = at_z(o, z - .1) + at_z(o, z + h), len(o)
    k.put(v, [((j, (j + 1) % n, n + (j + 1) % n, n + j), TRIM, 0, None) for j in range(n)] + [(tuple(reversed(range(n))), TRIM, 0, None), (tuple(range(n, 2 * n)), TRIM, 0, None)])
    less(k, -2)
    leafy(k)


def panes(k, P, zs, r, share=.3, w=(1.2, 2.6), h=1.7, d=.08, mat=LAMP, up=1.0, tops=None):
    """Lit windows along a front (a line of the plan, from left to right), storeys at zs: a share of them, here and there. tops:
    how high the front is at every point of it."""
    v, f = [], []
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = math.dist(a, b)
        if l < 2.2:
            continue
        ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        m = max(1, int(l / 3.4))
        for z in zs:
            if tops and z + up + h + .6 > min(tops[i], tops[i + 1]):
                continue
            for j in range(m):
                if r.random() < share:
                    t, e = l * (j + .5) / m, min(r.uniform(*w), l / m - .5) / 2
                    n = len(v)
                    v += [(a[0] + ux * (t + s * e) + uy * d, a[1] + uy * (t + s * e) - ux * d, z + up + u) for s, u in ((-1, 0), (1, 0), (1, h), (-1, h))]
                    f.append(((n, n + 1, n + 2, n + 3), mat, 0, None))
    if f:
        with kept(k):
            raw(k, v, f)


def pool_(k, o, z, rim=.5, wide=.6, mat=STONE):
    """Black water, level, in a kerb."""
    o = o if area_(o) > 0 else o[::-1]
    with kept(k):
        raw(k, at_z(o, z + .22), [(tuple(range(len(o))), WATER, 0, None)])
    if not k.far and rim:
        band(k, off(o, wide, True), o, z - .1, z + rim, mats=(mat, mat, mat), loop=True)


def glow(k, P, which):
    """A sheet of light through four corners, seen from where they turn left."""
    with kept(k):
        raw(k, [tuple(p) for p in P], [((0, 1, 2, 3), ENGINE, 1, coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)]))])


def doors(k, o, r, z, n=3, hue=0):
    """In the foot of a block whose sides are short: bays of work, a lit storey, a string of steel all round."""
    if k.far:
        return
    m = len(o)
    for i in range(n):
        j = (i * m // n + r.randrange(2)) % m
        w = min(.8, 12 / math.dist(o[j], o[(j + 1) % m]))
        f = r.uniform(.08, .92 - w)
        bay(k, spot(o, j, f, 1.2), spot(o, j, f + w, 1.2), max(5 + i, z - r.uniform(13, 24)), r.uniform(4.5, 7), r, (i + hue) % 4)
        q = (j + 2) % m
        storey(k, lambda _: o, q, .12, .88, max(4 + i, z - r.uniform(9, 30)), 3.0, HALL + i % 4, 1.4)
    if k.near:
        for y in (z - 7.5, z - 17):
            lip(k, o, y, 1.5, .7, .1, TRIM, True)


def small(k, x, y, z, R, turn, r, wall=PLATES):
    """A little dome with a slot in it, on its drum, a cold light within."""
    n = k.by(18, 9, 6)
    if k.far:
        return hull(k, [at_z(ring(x, y, R, 5), z - .1), at_z(ring(x, y, R * .9, 5), z + R * .8), at_z(ring(x, y, R * .3, 5), z + R * 1.45)], SHELL)
    drum_(k, x, y, [(R * 1.12, z - .1), (R * 1.12, z + R * .42), (R * 1.02, z + R * .56)], n, [wall, STONE], TRIM)
    with k.at(x, y, 0, turn):
        for m in (0, PI):
            with k.at(turn=m):
                half(k, R * .16, R, R, z + R * .55, k.by(4, 2, 1), k.by(9, 6, 4), .05, SHELL if m else STONE, MACHINE)
        glow(k, [(-R * .15, -R * .96, z + R * .62), (R * .15, -R * .96, z + R * .62), (R * .15, R * .96, z + R * .62), (-R * .15, R * .96, z + R * .62)], ICE)


def half(k, x0, R, H, z, n, m, step=.4, mat=SHELL, face=BANDS, flat=0, skip=()):
    """Half a dome, parted from its other half along y: gores side by side like scales, each a step under the last."""
    S = []
    for i in range(n):
        for e in (0, 1):
            x = lerp(x0, R * .985, ((i + e) / n) ** .8)
            q = math.sqrt(max(1 - (x / R) ** 2, 0)) - step * (i % 2) / R
            q = max(q, .03)
            S.append([(x, R * q * math.cos(PI * j / m), z + H * q * math.sin(PI * j / m)) for j in range(m + 1)])
    sweep(k, S, (lambda i, j: STONE if i % 2 else mat if not (i // 2) % 3 == 1 else PLATES) if n > 1 else mat, (face, STONE), (m, *skip), flat)


# ---- Where `court` may stand ----

def bloc13(k, p, s):
    """The eye: a dome of steel scales parted in two halves that no longer meet; in the cleft, lit from under, the long barrel of a
    glass that looks at the sky. Blades stand all round its drum, three lesser domes at the corners."""
    r, z, a = random.Random(s * 43 + 113), 46, -.5
    o = soft(0, 0, 102, 102, 8, 1)
    if k.far:
        with k.heap("body"):
            afar(k, 90, rect(-51, 51, -51, 51), z)
            lump(k, ring(0, 0, 47, 8, .39), z, ring(0, 0, 46.5, 8, .39), 56, STONE, ROOF)
            lump(k, ring(0, 0, 39, 8), 56, ring(0, 0, 39, 8), 64.6, MACHINE, TRIM)
        with laid(k):
            for m, x0, R, H in ((0, 6.5, 37, 23.4), (PI, 7.5, 35.4, 21.5)):
                with k.at(turn=a + m), kept(k):
                    half(k, x0, R, H, 64.5, 2, 5, 0, SHELL if m else STONE, BANDS)
            with k.at(turn=a):
                glow(k, [(-6, -34, 65), (6, -34, 65), (6, 34, 65), (-6, 34, 65)], FLOOD)
                k.bar((0, -14, 68), (0, 17, 83), 8, 8, STONE)
            for x, y, h, R in ((41, -41, 53, 8), (-41.5, 41.5, 60, 7)):
                stand(k, x - 9, x + 9, y - 9, y + 9, z, h, PLATES)
                small(k, x, y, h, R, 1, r)
            mast_(k, 45, 45, 58, 30, r)
        return
    ground(k, r, 90, z, o)
    with laid(k):
        n = k.by(24, 24, 8)
        q = ring(0, 0, 47, 12, PI / 12)
        deckmass(k, q, z, 56, r, 1.2, PLATES)
        # Its floor: plates in two rings, a sunk line of light, stairs to a door.
        for R0, R1, m in ((41.6, 44.6, 24),) if k.near else ():
            for i in range(m):
                pie(k, 0, 0, R0, R1 - .3, TAU * (i + .04) / m, TAU * (i + .96) / m, 55.9, 56 + r.choice((.3, .5, .9, 1.4)), r.choice((STONE, PLATES, TRIM)), 2, ROOF)
        drum_(k, 0, 0, [(38, 55.9), (38, 63)], n, MACHINE, TRIM)
        for i in range(n):
            b, c = ring(0, 0, 38, n)[i], ring(0, 0, 38, n)[(i + 1) % n]
            if i % 3 != 2:
                with k.wall(b, c), kept(k):
                    sheet(k, (.9, 56.8, .14), (math.dist(b, c) - 1.8, 0, 0), (0, 5.6, 0), STALL, HALL + i % 4, (8, 5.6))
            t = TAU * i / n
            with k.at(turn=t):
                hull(k, [at_z(rect(37.6, 41.2, -.55, .55), 55.9), at_z(rect(37.6, 40.6, -.4, .4), 63.2)], STONE)
                less(k, -1, -2)
        with kept(k):
            k.lathe([(37.5, 62.6), (41.4, 63.1), (41.4, 64.6), (40.4, 65.3), (36.0, 65.3)], n, [TRIM, STONE, STONE, ROOF], top=ROOF, flags=(0,))
        hem(k, ring(0, 0, 41.5, n), 63.8, k.by(.13, .3, .5), ICE)
        for m, x0, R, H, nn in ((0, 6.5, 37, 23.4, 9), (PI, 7.5, 35.4, 21.5, 8)):
            with k.at(turn=a + m):
                with kept(k):
                    half(k, x0, R, H, 65, k.by(nn, 4, 2), k.by(22, 10, 5), .55, SHELL, BANDS)
                g = k.by(18, 8, 4)
                Q = math.sqrt(1 - (x0 / R) ** 2)
                arch = [(x0 - .1, (R + .5) * Q * math.cos(PI * i / g), 65 + (H + .5) * Q * math.sin(PI * i / g)) for i in range(g + 1)]
                k.beam(arch, 2.2, 1.7, STONE, (1, 0, 0))
                line(k, [(x - 1.25, y * .985, u - .5) for x, y, u in arch], k.by(.14, .3, .5), FLOOD)
                if k.near:
                    # Bars over the scales, a walk and lamps on the ridge; storeys in the walls of the cleft.
                    for f in (.28, .5, .74):
                        X = R * f + 3
                        Q = math.sqrt(1 - (X / R) ** 2)
                        k.beam([(X, (R + .5) * Q * math.cos(PI * i / 16), 65 + (H + .5) * Q * math.sin(PI * i / 16)) for i in range(17)], .9, .9, TRIM, (1, 0, 0))
                    for e in (.25, .75):
                        ys = [(x, R * math.sqrt(max(1 - (x / R) ** 2, 0)) * math.cos(PI * e), 65.4 + H * math.sqrt(max(1 - (x / R) ** 2, 0)) * math.sin(PI * e)) for x in [lerp(x0, R * .97, i / 9) for i in range(10)]]
                        for u, v in zip(ys, ys[1:]):
                            k.bar(u, v, 1.0, .8, TRIM)
                            less(k, 0, 1)
                    for u, l in ((70.5, 29), (76, 24), (81, 16)):
                        if u < 65 + H - 6 + 2:
                            k.box(x0 - 1.1, x0 + .3, -l, l, u, u + .5, TRIM)
                            panes(k, [(x0 - .02, l), (x0 - .02, -l)], (u - .2,), r, .5)
        with k.at(turn=a):
            # The cleft: a floor of lamps; the barrel in its yoke.
            well(k, (-6, 6, -35, 35), 65.45, FLOOD, 4, .3)
            u = Vector((0, .905, .425)).normalized()
            c = Vector((0, 2, 76))
            at = lambda t: tuple(c + u * t)
            for t0, t1, R, m in ((-19, -9, 2.8, MACHINE), (-9, 4, 3.6, STONE), (4, 17, 4.3, SHELL), (17, 21, 4.9, STONE)):
                with kept(k):
                    k.pipe([at(t0), at(t1)], R, k.by(16, 9, 5), m)
                if k.near:
                    k.pipe([at(t1 - .7), at(t1 + .2)], R + .5, 16, TRIM)
            # (Its glass.)
            e = ring(0, 0, 4.2, 10)
            w = Vector((1, 0, 0))
            v = w.cross(u)
            with kept(k):
                raw(k, [tuple(c + u * 21.1 + w * x - v * y) for x, y in reversed(e)], [(tuple(range(10)), ENGINE, 1, coded(TUBE * 17 + ICE, [(0, 0), (1, 0), (1, 1), (0, 1), (.5, .5)] * 2))])
            for m in (-1, 1):
                hull(k, [at_z(rect(*sorted((m * 4.4, m * 5.8)), -5, 9), 65), at_z(rect(*sorted((m * 4.4, m * 5.4)), 0, 4), 79)], PLATES)
                less(k, -2)
            for i in range(k.by(6, 3, 0)):
                rod(k, [at(-14 + 5.4 * i), (0, -10 + 4 * i, 65.4)], .3, TRIM, 4)
        # The corners.
        for (x, y), h, R, t in (((41.5, -41.5), 53, 8.2, .6), ((-41.5, 41.5), 60, 7.4, 2.0), ((-42, -42), 50, 5.6, 1.2)):
            c = [(x + 9.8 * (1 if x > 0 else -1), y + 9.8 * (1 if y > 0 else -1)), (x + 9.8 * (1 if x > 0 else -1), y - 9 * (1 if y > 0 else -1)), (x - 9 * (1 if x > 0 else -1), y + 9.8 * (1 if y > 0 else -1))]
            deckmass(k, soft(x, y, 19.4, 19.4, 5, 1), z, h, r, 1, STONE, grain=0)
            small(k, x, y, h, R, t, r, (PLATES, PIERS, STONE)[int(R) % 3])
        deckmass(k, soft(42, 42, 18, 18, 5, 1), z, 57, r, 1, PIERS, grain=0)
        dish(k, 41, 40.6, 57, 6.4, 2.4, .7)
        mast_(k, 47, 47, 57, 32, r)
        mast_(k, -47, -34.4, 50, 24, r)
        # The way in: a stair, two blades, a door.
        for i in range(k.by(8, 3, 0)):
            f = i / k.by(8, 3, 1)
            stand(k, -6, 6, -51 + 5.5 * f, -51 + 5.5 * f + 5.5 / k.by(7, 2, 1), z, z + 10 * f + 1.2, DECK)
        for x in (-7, 7):
            hull(k, [at_z(rect(x - .7, x + .7, -51, -40), z - .1), [(x - .7, -51, z + 3), (x + .7, -51, z + 3), (x + .7, -40, 61), (x - .7, -40, 61)]], STONE)
            less(k, -2)
        glare(k, 30, -47.6, z, .5, 3.6, 1.9, FLOOD, 13)
        glare(k, -33, 47.6, z, 3.6, 3.6, 1.9, FLOOD, 13)
        if k.near:
            for i in range(20):
                t = TAU * (i + .5) / 20
                lamp(k, 45.4 * math.cos(t), 45.4 * math.sin(t), 56.5, .22, WARM)


def bloc14(k, p, s):
    """The coil: one street that climbs once round a black pool and ends in the air, forty metres over its own beginning; houses
    all the way under it, a needle of steel in the water."""
    r, z = random.Random(s * 47 + 127), 40
    N, A0, WAY = k.by(26, 26, 8), -2.0, TAU * .945
    f_ = lambda i: i / N
    top = lambda i: 47 + 40 * f_(i) ** 1.15
    a_ = lambda i: A0 + WAY * i / N
    RO, RI = (lambda i: 49.6 - 2.5 * f_(i)), (lambda i: 26 + 7 * f_(i))
    at = lambda R, t: (R * math.cos(t), R * math.sin(t))
    if k.far:
        with k.heap("body"):
            afar(k, 90, ring(0, 0, 51, 12), z, PLATES, DECK)
        with laid(k):
            for i in range(N):
                P, Q = [at(RO(i), a_(i + e)) for e in (0, 1)], [at(RI(i), a_(i + e)) for e in (0, 1)]
                band(k, P, Q, z, top(i + .5), mats=((PIERS, BANDS, PLATES)[i % 3], (ROOF, STONE, DECK)[i % 3], BANDS), ends=(STONE, STONE))
            pool_(k, ring(0, 0, 19, 8), z)
            hull(k, [at_z(ring(0, 0, 2.4, 3), z), at_z(ring(0, 0, .4, 3), 88)], STONE)
        return
    o = ring(0, 0, 51, 20)
    ground(k, r, 90, z, o, (4, 9), .2)
    with laid(k):
        doors(k, o, r, z, 6)
        for i in range(N):
            t0, t1, h, R, S = a_(i), a_(i + 1), top(i), RO(i), RI(i)
            P, Q = [at(R, t0), at(R, t1)], [at(S, t0), at(S, t1)]
            # One length of it: walls, a level roof a step over the last.
            with kept(k):
                band(k, P, Q, z - .1, h, mats=((PIERS, BANDS, PLATES, BANDS, STONE)[i % 5], (ROOF, DECK)[i % 2], BANDS), ends=(STONE, STONE))
            with k.at(turn=t0):
                # A blade between it and the next, outside and in, over the roof a little.
                hull(k, [at_z(rect(R - .8, R + 1.3, -.65, .65), z - .1), at_z(rect(R - .8, R + .9, -.5, .5), h + 2.4)], STONE)
                less(k, -2)
                hull(k, [at_z(rect(S - 1.0, S + .8, -.4, .4), z - .1), at_z(rect(S - .7, S + .8, -.35, .35), h + 1.2)], STONE)
                less(k, -2)
                if not k.near:
                    continue
                stand(k, S + 1, R - 1, -.3, .3, h - 2, h + .55, TRIM)
            lip(k, P, h - .4, .9, 1.5, .5, STONE)
            lip(k, Q[::-1], h - .3, 1.0, 1.4, .4, STONE)
            for j, u in enumerate(range(int(z) + 5, int(h) - 3, 4)):
                # Inside, a gallery to every storey; outside, a string to every third.
                lip(k, Q[::-1], u, 1.5 if j % 2 else 1.0, .8, .1, (STONE, PLATES)[j % 2], top=LEAVES if (i + j) % 3 == 0 else None)
                if j % 3 == i % 3:
                    lip(k, P, u, .9, .5, .1, TRIM)
            panes(k, Q[::-1], range(z + 1, int(h) - 3, 4), r, .5)
            panes(k, P, range(z + 1, int(h) - 3, 4), r, .22, (.9, 1.8), 1.5)
            # The street: plates, a line of light on its inner side, beds, huts, stairs.
            w = R - S
            e = (t1 - t0)
            pie(k, 0, 0, S + 1.8, S + w * .42, t0 + .04 * e, t1 - .04 * e, h - .1, h + .16, (DECK, STONE)[i % 2], 1)
            q = r.random()
            if q < .42:
                turf(k, [at(S + w * .56, t0 + .14 * e), at(R - 1.8, t0 + .1 * e), at(R - 1.8, t1 - .1 * e), at(S + w * .56, t1 - .14 * e)], h, .6)
                for j in range(2):
                    bush(k, *at(S + w * r.uniform(.62, .84), lerp(t0, t1, .3 + .4 * j)), h + .5, r.uniform(4, 6.5), r, j, True)
            elif q < .8:
                g = h + r.uniform(2.6, 4.4)
                pie(k, 0, 0, S + w * .55, R - 2, t0 + .12 * e, t1 - .12 * e, h - .1, g, r.choice((PLATES, SHELL, BANDS, MACHINE)), 1, ROOF)
                pie(k, 0, 0, S + w * .6, R - 4, t0 + .3 * e, t1 - .3 * e, g - .1, g + .8, TRIM, 1)
            else:
                x, y = at(S + w * .7, (t0 + t1) / 2)
                drum_(k, x, y, [(2.7, h - .1), (2.7, h + 3), (.4, h + 4)], 10, [SHELL, STONE], TRIM)
            for j in range(3):
                pie(k, 0, 0, S + 1.6, S + w * .4, t1 - e * .10 * (3 - j), t1 - .005 * (j + 1), h - .1, h + .4 * (j + 1), STONE, 1, DECK)
        pts = [(*at(RI(i) + 1.2, a_(i + .5)), top(i) + .7) for i in range(N)]
        line(k, pts, k.by(.16, .32, .5), WARM)
        pts = [(*at(RO(i) + 1.0, a_(i + .5)), top(i) - 1.6) for i in range(N)]
        line(k, pts, k.by(.14, .3, .5), ICE)
        # Where it ends: a cliff, all window, a deck that looks out.
        t, h, R, S = a_(N), top(N - 1), RO(N - 1), RI(N - 1)
        with k.wall(at(R, t), at(S, t)):
            l = R - S
            for i in range(5):
                u = 50 + 7.2 * i
                with kept(k):
                    sheet(k, (1.2, u, .16), (l - 2.4, 0, 0), (0, 5.2, 0), STALL, HALL + i % 4, (l - 2.4, 5.2))
                if not k.far:
                    k.box(.3, l - .3, u + 5.6, u + 6.3, -.5, 1.6 + .5 * (i % 2), STONE)
            for i in range(k.by(6, 3, 0)):
                x = lerp(.5, l - .5, i / k.by(5, 2, 1))
                k.box(x - .25, x + .25, z, h + 1.4, -.5, .9, TRIM)
        with k.at(turn=(a_(N - 1) + a_(N)) / 2):
            stand(k, S + 2, R - 2, -4.6, 5, h, h + 2.2, BANDS, ROOF)
        # The court: rings of stone, the pool, trees, the needle and the light at its foot.
        n = k.by(28, 16, 8)
        for i in range(n):
            if k.near and i % 2 == 0:
                pie(k, 0, 0, 21.6, 25.4, TAU * i / n, TAU * (i + .94) / n, z - .1, z + .18, (DECK, STONE)[i // 2 % 2], 2)
        pool_(k, ring(0, 0, 18, n), z, .7, 1.2)
        hem(k, ring(0, 0, 19.7, n), z + .5, k.by(.1, .25, .4), ICE)
        for i in range(k.by(14, 7, 0)):
            x, y = at(23.2, TAU * i / k.by(14, 7, 1))
            bush(k, x, y, z, r.uniform(5, 7.5), r, 0)
        drum_(k, 0, 0, [(5, z - .1), (5, z + 1.1), (4, z + 1.6)], 12, STONE, DECK)
        with kept(k):
            for i in range(3):
                t = TAU * i / 3 + .4
                b = [(2.6 * math.cos(t), 2.6 * math.sin(t)), (2.6 * math.cos(t + 1.6), 2.6 * math.sin(t + 1.6)), (.5 * math.cos(t + .8), .5 * math.sin(t + .8))]
                c = [(x * .16, y * .16) for x, y in b]
                hull(k, [at_z(b, z + 1.4), at_z([(x * .62, y * .62) for x, y in b], z + 24), at_z(c, 89 - 4 * i)], (STONE, PLATES, TRIM)[i])
                less(k, -2)
        for i in range(3):
            t = TAU * i / 3 + 2.4
            strip(k, [(2.4 * math.cos(t), 2.4 * math.sin(t), z + 2), (.6 * math.cos(t), .6 * math.sin(t), 80)], (math.cos(t), math.sin(t), 0), k.by(.35, .5, 1), FLOOD)
        gangway(k, (*at(26, 2.2), z + 1.0), (*at(5, 2.2), z + 1.3), 3, WARM)
        # At its foot, a mast; a lift where high meets low.
        mast_(k, *at(38, A0 + .1), top(0), 24, r)
        lift(k, *at(30, A0 - .12), z, 88, r, 4.6)


def bloc15(k, p, s):
    """The square under the arches: a round floor of stone sunk among four houses, two arches of steel flung over it from corner to
    corner; from where they cross hangs a ring of light."""
    r, z, fl = random.Random(s * 53 + 131), 42, 54
    H = (66, 74, 61, 70)
    n = k.by(9, 7, 3)
    R = 34.5
    house = []
    for i in range(4):
        # Between two corners: straight to the street, hollow to the square.
        t = PI / 2 * i - PI / 2
        A = bow((0, 0), R, t - .56, t + .56, n)
        c, q = math.cos(t), math.sin(t)
        B = [(c * 51 - q * u, q * 51 + c * u) for u in [lerp(-27, 27, j / n) for j in range(n + 1)]]
        house.append((B, A, H[i]))

    def arch(m, i, w0, w1, h0, h1, d=0.0, top=87.4):
        """One rib of an arch, from its corner to the other."""
        c = Vector((m, 1, 0)).normalized()
        q = Vector((-c.y, c.x, 0))
        P = []
        for j in range(i + 1):
            t = lerp(-1, 1, j / i)
            P.append(tuple(c * (63.5 * t) + q * (d * (.35 + .65 * t * t)) + Vector((0, 0, lerp(top - 1, 52, abs(t) ** 2.3)))))
        g = [lerp(h1, h0, abs(lerp(-1, 1, j / i)) ** 1.5) for j in range(i + 1)]
        k.beam(P, w1, g, STONE if m > 0 else PLATES, tuple(q))
        return P
    if k.far:
        with k.heap("body"):
            afar(k, 90, rect(-51, 51, -51, 51), fl - 2, PLATES, DECK)
        with laid(k):
            for i, (B, A, h) in enumerate(house):
                band(k, B, A, fl - 2, h, h - 3, mats=((PIERS, BANDS, PLATES, STONE)[i], (ROOF, STONE, SHELL, DECK)[i], BANDS))
            for m in (1, -1):
                with kept(k):
                    arch(m, 6, 5, 5, 8, 3, 0, 87 + m)
                for e in (-1, 1):
                    stand(k, *sorted((m * e * 39, m * e * 50.6)), *sorted((e * 39, e * 50.6)), fl - 2, 62, PLATES, STONE)
            hem(k, ring(0, 0, 14, 8), 72, .8, FLOOD)
        return
    ground(k, r, 90, z)
    with laid(k):
        # The floor: steps down to it, rings of two stones, a pattern of light.
        m = k.by(28, 16, 8)
        with kept(k):
            k.lathe([(50, z), (50, fl - 1)], 16, PLATES, top=ROOF)
            drum_(k, 0, 0, [(37, fl - 1.1), (37, fl + 1.2), (35.4, fl + 1.2), (35.4, fl + .8), (33.8, fl + .8), (33.8, fl + .4), (32.2, fl + .4), (32.2, fl)], m, DECK, DECK)
        for q, (R0, R1, c) in enumerate(((25, 30.6, 14), (18, 24.4, 14), (9, 17.4, 7))):
            for i in range(c * (2 if k.near else 1)):
                w = TAU / (c * (2 if k.near else 1))
                if (i + q) % 2 == 0:
                    pie(k, 0, 0, R0, R1, w * i, w * (i + 1), fl - .1, fl + .14, (STONE, ROOF, STONE)[q], 2)
        hem(k, ring(0, 0, 31.4, m), fl + .1, k.by(.12, .25, .4), ICE)
        pool_(k, ring(0, 0, 8, k.by(20, 12, 6)), fl, .5, .8)
        for i in range(k.by(12, 8, 0)):
            t = TAU * (i + .5) / k.by(12, 8, 1)
            x, y = 27.8 * math.cos(t), 27.8 * math.sin(t)
            if k.near:
                drum_(k, x, y, [(1.9, fl - .1), (1.9, fl + .7)], 8, STONE, TRIM)
            bush(k, x, y, fl + .6, r.uniform(6, 9), r, 0)
        for i, (B, A, h) in enumerate(house):
            # A house: blades to the street, galleries to the square, its roof leaning in; two steps on it.
            w = (PIERS, BANDS, PLATES, STONE)[i]
            with kept(k):
                band(k, B, A, z - .1, h, h - 3, mats=(w, ROOF, BANDS), ends=(PLATES, PLATES))
            lip(k, B, h - .6, 1.0, 1.9, .9, STONE)
            lip(k, A[::-1], h - 3.5, 1.7, 1.9, .9, STONE)
            hs = range(fl + 5, int(h) - 6, 4)
            for j, u in enumerate(hs):
                if k.near:
                    lip(k, A[::-1], u, 1.7, .9, .1, (PLATES, STONE)[j % 2], top=LEAVES if (i + j) % 2 else None)
            panes(k, A[::-1], [fl + 5, *hs][1:], r, .5) if k.near else None
            for j in range(n):
                a, b = A[j + 1], A[j]
                with k.wall(a, b), kept(k):
                    sheet(k, (.7, fl + 1.3, .12), (math.dist(a, b) - 1.4, 0, 0), (0, 3.4, 0), STALL, (HALL + i) if j % 3 else j % 4, (4, 3.4))
            for j in range(0, n + 1) if k.near else ():
                x, y = off(A[::-1], 1.6)[j]
                t = math.atan2(y, x)
                with k.at(x, y, 0, t):
                    k.box(-.3, .3, -.3, .3, fl + 1, h - 3.6, STONE)
                    less(k, 0, 1)
                    k.bar((-.1, 0, h - 2), (15 / max(.7, abs(math.cos((j / n - .5) * 1.1))), 0, h + 1.2), .7, .9, TRIM)
                x, y = B[j]
                with k.at(x, y, 0, PI / 2 * i - PI / 2):
                    hull(k, [at_z(rect(-1, 1.4, -.7, .7), z - 14), at_z(rect(-1, 1.0, -.6, .6), h + 2.4)], STONE)
                    less(k, -2)
            panes(k, B, range(z + 2, int(h) - 4, 4), r, .22, (.9, 2.0), 1.5) if k.near else None
            f0 = off(B, -2.4)
            C = [(lerp(a[0], b[0], .52), lerp(a[1], b[1], .52)) for a, b in zip(f0, A)]
            j0, j1 = ((1, 6), (2, 9), (0, 5), (3, 8))[i] if k.near else (1, 5)
            u = h + (5, 7, 4, 8)[i]
            band(k, f0[j0:j1 + 1], C[j0:j1 + 1], h - 2, u, u - 1, mats=(BANDS, (ROOF, SHELL)[i % 2], (PLATES, BANDS)[i % 2]))
            if k.near:
                gear(k, f0[j0:j1 + 1] + C[j0:j1 + 1][::-1] if area_(f0[j0:j1 + 1] + C[j0:j1 + 1][::-1]) > 0 else (f0[j0:j1 + 1] + C[j0:j1 + 1][::-1])[::-1], u - .5, r, 7, (1.2, 3.4), 1, 12, 1)
        # The arches: at each corner a pier like a foot, then two ribs that draw together, rungs between.
        for w in (1, -1):
            for e in (-1, 1):
                x, y = w * e * 44, e * 44
                c = soft(x, y, 14, 14, 4, 1)
                g = [(lerp(a, x + w * e * 1.2, .34), lerp(b, y + e * 1.2, .34)) for a, b in c]
                with kept(k):
                    hull(k, [at_z(c, z - .1), at_z(c, 52), at_z(g, 66 + 2 * w)], [PLATES, STONE], TRIM)
                    less(k, -2)
                if k.near:
                    hem(k, grown(c, .1), 51, .14, WARM)
                    a = Vector((w * e, e, 0)).normalized()
                    strip(k, [(*(Vector((x, y, 0)) - a * 8.0).xy, 45), (*(Vector((x, y, 0)) - a * 8.0).xy, 53)], tuple(-a), .7, FLOOD)
            i = k.by(22, 12, 4)
            with kept(k):
                P, Q = (arch(w, i, 1, k.by(1.5, 1.7, 2), 5.6, 1.9, d, 87.2 + 0.9 * w) for d in (-3.6, 3.6))
            for j in range(1, i) if not k.far else ():
                k.bar(P[j], Q[j], .8, .8, TRIM)
                less(k, 0, 1)
                if k.near and j < i - 1:
                    k.bar(P[j], Q[j + 1], .35, .35, TRIM)
                    less(k, 0, 1)
            line(k, [(a[0] * .5 + b[0] * .5, a[1] * .5 + b[1] * .5, a[2] + .1) for a, b in zip(P, Q)], k.by(.2, .4, .6), (ICE, FLOOD)[w > 0])
        # The ring, on its cords.
        with kept(k):
            k.hoop([(13.4, 71.4), (15.4, 71.8), (15.4, 72.8), (13.4, 73.6)], m, [TRIM, STONE, SHELL, STONE])
            hem(k, ring(0, 0, 14.3, m), 71.3, k.by(.4, .5, .8), FLOOD)
        for i in range(k.by(16, 8, 0)):
            t = TAU * i / k.by(16, 8, 1)
            rod(k, [(14.4 * math.cos(t), 14.4 * math.sin(t), 73), (.8 * math.cos(t), .8 * math.sin(t), 86)], .1, TRIM, 3)
        drum_(k, 0, 0, [(1.6, 84), (2.8, 85), (2.8, 89), (1.2, 89.9)], k.by(10, 6, 4), STONE, TRIM)
        # Between the houses, stairs to the street decks; a mast.
        mast_(k, 36, 49, 61, 24, r)
        glare(k, -29.6, 21, fl + 1.2, 2.0, 3, 1.6, FLOOD, 8)
        glare(k, 29.6, -21, fl + 1.2, -1.2, 3, 1.6, FLOOD, 8)


# ---- Where `terrace` may stand: homes ----

def drum_home(k, x, y, R, z0, h, r, which=0, steps=(.52, .8, 1.0), back=2.8):
    """A round house: three drums one in another, each less than the one it stands on; at every storey a balcony that goes part of
    the way round and turns as it climbs, green on the ledges, a garden on its head."""
    n = k.by(max(16, int(R * .95)), 12, 7)
    lo = z0
    for i, f in enumerate(steps):
        q, hi = R - back * i, lerp(z0, h, f)
        hi = z0 + 4 * round((hi - z0) / 4) + 1.0
        o = ring(x, y, q, n)
        walls = ((BANDS, PLATES, BANDS), (PIERS, BANDS, STONE), (BANDS, BANDS, PIERS), (STONE, BANDS, BANDS))[which % 4]
        with kept(k):
            if k.near:
                g = grown(o, -.45)
                hull(k, [at_z(o, lo - 2), at_z(o, hi + 1.0), at_z(g, hi + 1.0), at_z(g, hi)], [walls[i], STONE, STONE], DECK, TRIM)
            else:
                hull(k, [at_z(o, lo - 2), at_z(o, hi)], walls[i], TRIM if k.far and i == len(steps) - 1 else (DECK, ROOF, STONE)[(i + which) % 3], TRIM)
            less(k, -2)
            verdure(k)
        if k.far:
            lo = hi
            continue
        m = int((hi - lo) / 4)
        t = r.uniform(0, TAU)
        for j in range(1, m):
            if k.lod and j % 3 != 1:
                continue
            c = int(n * r.uniform(.45, .7))
            t += .5
            u = int(t / TAU * n)
            # (Every front goes the way the sun does: from left to right.)
            P = [o[(u + e) % n] for e in range(c + 1)]
            lip(k, P, lo + 4 * j - .2, 1.7 if j % 2 else 1.2, 1.0, .1, (STONE, PLATES, SHELL)[(which + j) % 3], top=LEAVES if (j + which) % 3 == 0 else None)
        if k.near:
            panes(k, [*o, o[0]], [lo + 4 * j for j in range(m)], r, .34)
            for e in range(0, n, 4):
                a = TAU * e / n + .02
                with k.at(x, y, 0, a):
                    k.box(q - .5, q + 1.9, -.22, .22, lo - .1, hi + 1.6, (STONE, TRIM)[i % 2])
                    less(k, 0)
        if i < len(steps) - 1:
            for e in range(k.by(6, 4, 0)):
                a = TAU * (e + r.uniform(.1, .5)) / k.by(6, 4, 1)
                d = q - back / 2 - .3
                if k.near:
                    pie(k, x, y, d - .75, d + .75, a - .2, a + .2, hi - .1, hi + .8, TRIM, 2)
                    leafy(k)
                bush(k, x + d * math.cos(a), y + d * math.sin(a), hi + .4, r.uniform(3, 5.2), r, e % 2, True)
        lo = hi
    q = R - back * (len(steps) - 1)
    return q, lo


def bloc16(k, p, s):
    """The drums: seven round houses that stand close, none of a height, like cans on a shelf; balconies wind up them, gardens lie on
    their ledges and heads, ways cross from one to another high over a green court."""
    r, z = random.Random(s * 59 + 137), 40
    D = [(-26.5, -25.5, 23.5, 78), (25, -29, 20, 66), (28.5, 17.5, 20.5, 88), (-13, 27, 20, 74), (-42, 6, 8.6, 58), (6.5, -5.5, 6.5, 84), (43.4, 43.4, 7.6, 60)]
    if k.far:
        with k.heap("body"):
            afar(k, 100, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i, (x, y, R, h) in enumerate(D):
                if i < 4:
                    q, hi = drum_home(k, x, y, R, z, h, r, i, (.55, 1.0) if i in (0, 2) else (1.0,), 5)
                    if i in (0, 2):
                        # (The trees on its head.)
                        hull(k, [at_z(ring(x, y, q * .6, 5), hi - .1), at_z(ring(x, y, q * .4, 5), hi + 6)], TRIM)
                        less(k, -2)
                        leafy(k)
                else:
                    stand(k, x - R * .8, x + R * .8, y - R * .8, y + R * .8, z, h, (PLATES, STONE, SHELL)[i - 4])
            mast_(k, 6.5, -5.5, 84, 11, r)
            turf(k, rect(3, 51, 38, 51), z, 3)
        return
    ground(k, r, 100, z, soft(0, 0, 102, 102, 12, 1))
    with laid(k):
        # The court: beds, a pool, light in the paving.
        for q in ((-4, 9, -50, -20), (-51, -32, 16, 50), (8, 34, 39, 50), (46, 51, -12, 34), (-14, 0, -4, 6), (-51, -46, -8, -4)):
            if k.near:
                stand(k, q[0] - .4, q[1] + .4, q[2] - .4, q[3] + .4, z, z + .6, STONE)
            turf(k, rect(*q), z, 1.0)
            m = max(1, int((q[1] - q[0]) * (q[3] - q[2]) / k.by(48, 120, 999)))
            for i in range(m):
                bush(k, r.uniform(q[0] + 1, q[1] - 1), r.uniform(q[2] + 1, q[3] - 1), z + .8, r.uniform(6, 11), r, int(r.random() < .4), False, True)
        pool_(k, soft(12.5, 4.5, 9, 7, 2, 2), z)
        homes = []
        for i, (x, y, R, h) in enumerate(D):
            if i == 5:
                continue
            q, hi = drum_home(k, x, y, R, z, h, r, i, (.52, .8, 1.0) if i < 4 else (.7, 1.0), 2.8 if i < 4 else 1.6)
            homes.append((x, y, q, hi))
            with k.at(x, y, 0, i * .7):
                # What is on its head: grass and trees round a house of glass, or a pool; a mast.
                if i < 4:
                    m = k.by(14, 8, 5)
                    if k.near:
                        for e in range(3):
                            a0 = TAU * e / 3 + .15
                            g = bow((0, 0), q - 1.4, a0, a0 + 1.75, 5) + bow((0, 0), q * .52, a0 + 1.75, a0, 4)
                            turf(k, g, hi, .8)
                            for w in range(3):
                                a, d = a0 + .3 + .55 * w, q * r.uniform(.62, .8)
                                bush(k, d * math.cos(a), d * math.sin(a), hi + .7, r.uniform(4, 6.8), r, int(e == 1), w != 1, True)
                    else:
                        turf(k, ring(0, 0, q * .82, m), hi, 1.0)
                    if i % 2 == 0:
                        drum_(k, 0, 0, [(q * .4, hi - .1), (q * .4, hi + 3.4), (q * .47, hi + 3.7), (q * .47, hi + 4.2), (q * .1, hi + 5.4)], m, [BANDS, TRIM, STONE, SHELL], TRIM)
                        hem(k, ring(0, 0, q * .48, m), hi + 3.9, k.by(.1, .25, .4), (ICE, WARM)[i // 2])
                    else:
                        pool_(k, ring(0, 0, q * .4, m), hi)
                        stand(k, q * .42, q * .74, -2.4, 2.4, hi, hi + 3.2, BANDS, ROOF)
                else:
                    drum_(k, 0, 0, [(q * .8, hi - .1), (q * .8, hi + 1.6), (q * .2, hi + 4.4)], k.by(12, 8, 5), [MACHINE, SHELL], TRIM)
        # The shaft in their midst, ways from it.
        x, y, R, h = D[5]
        with kept(k):
            hull(k, [at_z(ring(x, y, R, 8), z - .1), at_z(ring(x, y, R * .8, 8), h - 4), at_z(ring(x, y, R * .55, 8), h)], [PIERS, STONE], TRIM)
            less(k, -2)
        for e in range(0, 8, 2):
            a = TAU * (e + .5) / 8
            c, u = math.cos(a), math.sin(a)
            k_ = math.cos(PI / 8)
            strip(k, [(x + (R + .1) * k_ * c, y + (R + .1) * k_ * u, z + 2), (x + (R * .8 + .12) * k_ * c, y + (R * .8 + .12) * k_ * u, h - 5)], (c, u, 0), k.by(1.1, 1.3, 2), (WARM, ICE)[e // 2 % 2])
        for f in (.3, .55, .8) if k.near else ():
            w = R * lerp(1, .8, f) + .8
            drum_(k, x, y, [(w - 1, z + (h - z) * f), (w, z + (h - z) * f + .3), (w, z + (h - z) * f + 1.2)], 8, STONE, TRIM)
        mast_(k, x, y, h, 11, r)
        for (i, u, c) in ((0, 61.4, WARM), (1, 57.4, ICE), (2, 73.4, WARM), (3, 69.4, ICE), (0, 77.4, WARM)):
            a = Vector(D[i][:2]) - Vector((x, y))
            l, d = a.length, a.normalized()
            R_ = D[i][2] - (2.8 if u > lerp(z, D[i][3], .54) else 0) - (2.8 if u > lerp(z, D[i][3], .82) else 0)
            gangway(k, (*(Vector((x, y)) + d * 5).xy, u), (*(Vector((x, y)) + d * (l - R_ + .6)).xy, u), 3.2, c)
        gangway(k, (12, -26, 60.4), (-6, -26, 61.4), 3, ICE)
        gangway(k, (11.5, 21.5, 65.4), (6, 23, 65.4), 3, WARM)
        glare(k, 1.5, -49, z, .2, 3.4, 1.8, FLOOD, 9)


def bloc17(k, p, s):
    """The green valley: a cleft winds through the block from street to street, on both sides homes in steps down to a thread of black
    water, a garden on every step; outside only steel."""
    r, z = random.Random(s * 61 + 139), 38
    n = k.by(16, 9, 4)
    ys = [lerp(-51, 51, i / n) for i in range(n + 1)]
    cx = lambda y: 9.5 * math.sin(y / 51 * 3.5 + .5)
    D = (5.5, 11.5, 17.0, 22.4, 27.6)
    HS = {-1: (47, 55, 63, 71, 79), 1: (45, 51, 59, 65, 73)}
    TOP = {-1: ((-51, -14, 88), (-14, 22, 80), (22, 51, 95)), 1: ((-51, -24, 76), (-24, 16, 90), (16, 51, 81))}

    def line_(m, d):
        P = [(cx(y) + m * d, y) for y in ys]
        return P if m > 0 else P[::-1]
    if k.far:
        with k.heap("body"):
            afar(k, 100, rect(-51, 51, -51, 51), z, PLATES, DECK)
        with laid(k):
            for m in (-1, 1):
                for i in (1, 3):
                    P = line_(m, D[i] - 2)
                    band(k, P[::-1], [(m * 44, y) for _, y in P[::-1]], z, HS[m][i], mats=(BANDS, (DECK, STONE)[i // 2], STONE), ends=(BANDS, BANDS), more=(2,))
                for i, (y0, y1, h) in enumerate(TOP[m]):
                    stand(k, *sorted((m * 38, m * 50.8)), y0, y1, z, h, (PIERS, STONE, PLATES)[i], (ROOF, STONE, SHELL)[i])
            raw(k, [(cx(-50) - 3, -50, z + .4), (cx(-50) + 3, -50, z + .4), (cx(50) + 3, 50, z + .4), (cx(50) - 3, 50, z + .4)], [((0, 1, 2, 3), WATER, 0, None)])
        return
    ground(k, r, 100, z)
    with laid(k):
        # The bottom: water in its kerbs, walks, trees.
        for i in range(n):
            a, b = ys[i], ys[i + 1]
            with kept(k):
                raw(k, [(cx(a) - 2.2, a, z + .15), (cx(a) + 2.2, a, z + .15), (cx(b) + 2.2, b, z + .15), (cx(b) - 2.2, b, z + .15)], [((0, 1, 2, 3), WATER, 0, None)])
        for m in (-1, 1):
            P = line_(m, 2.2)
            band(k, off(P, -m * 0 - .5), P, z - .1, z + .6, mats=(STONE, STONE, STONE))
            line(k, [(x, y, z + .75) for x, y in off(P, -.2)], k.by(.08, .2, .35), (WARM, ICE)[m > 0])
            for i in range(5):
                # A step: its front all windows, its deck; along the edge a ledge with green on it, behind it a walk, trees.
                P = line_(m, D[i])[::-1]
                h, back = HS[m][i], D[i + 1] + 1 if i < 4 else None
                B = [(cx(y) + m * back, y) for _, y in P] if back else [(m * 39, y) for _, y in P]
                with kept(k):
                    band(k, P, B, z - .1, h, mats=((BANDS, BANDS, PIERS, BANDS, BANDS)[i], (DECK, STONE)[i % 2], STONE), ends=(BANDS, BANDS), more=(2,))
                lip(k, P, h - .5, 1.5, .8, .4, (STONE, PLATES)[i % 2], tall=1.5, top=LEAVES)
                lo = HS[m][i - 1] if i else z
                if k.near:
                    lip(k, P, lo + 4, 1.3, .9, .1, (PLATES, STONE)[i % 2]) if h - lo > 6 else None
                    panes(k, P, range(lo, h - 2, 4), r, .6, (1.4, 2.8), 2.0)
                    for j in range(0, n + 1, 2):
                        # A wall between two homes, that comes out like a blade.
                        x, y = P[j]
                        k.box(*sorted((x - m * 1.9, x + m * 1.5)), y - .2, y + .2, lo, h + 1.1, STONE)
                        less(k, 0)
                step = (D[i + 1] - D[i]) if i < 4 else 4
                for j in range(k.by(9, 5, 0)):
                    y = lerp(-48, 48, (j + r.uniform(.1, .9)) / k.by(9, 5, 1))
                    x = cx(y) + m * (D[i] + min(step, 6) * .45)
                    bush(k, x, y, h + .2, r.uniform(3.4, 6), r, j % 2, not k.near or j % 3 != 0, True)
            # The outer wall: high, plated, blind, in three lengths.
            for i, (y0, y1, h) in enumerate(TOP[m]):
                q = (*sorted((m * 38, m * 51.6)), y0 + .25 * (i > 0), y1 - .25 * (i < 2))
                if h > 85:
                    mass(k, r, [(z, rect(*q)), (h - 3, rect(*inset(q, .8)))], wide=(3, 8), step=.7, files=.16, wall=(PIERS, STONE, PLATES)[i], mats=(None, STONE, PLATES), over=1.3, low=z + 3)
                    crown(k, rect(*inset(q, .8)), h - 3, r, 3, 1.2, 2.4, (FLOOD, ICE)[m > 0], n=7, masts=1, high=12)
                else:
                    deckmass(k, q, z, h, r, 1.6, (PIERS, STONE, PLATES)[(i + 1) % 3], lip=0, grain=.9)
                if k.near:
                    x = m * 37.9
                    a, b = (x, y1 - 2), (x, y0 + 2)
                    panes(k, [a, b] if m < 0 else [b, a], range(HS[m][4], int(h) - 4, 4), r, .4)
        for y, h, c in ((-34, 60, WARM), (-4, 68, ICE), (27, 64, WARM)):
            # Ways across.
            x = cx(y)
            gangway(k, (x - 23, y, h), (x + 24, y + 3, h + .4), 3.0, c)
        for i in range(k.by(4, 2, 0)):
            y = -40 + 25 * i
            k.beam([(cx(y) - 5, y, z + .4), (cx(y) - 2, y, z + 1.7), (cx(y) + 2, y, z + 1.7), (cx(y) + 5, y, z + .4)], 2.4, .5, STONE, (0, 1, 0))
        for m, i, y in ((-1, 4, 2), (1, 4, -40), (1, 4, 34)):
            # Where a step is broad: a pool on it, a house of glass.
            x = m * 34.5
            if abs(cx(y) + m * D[4] - m * 38) > 7:
                pool_(k, soft(x, y, 4.4, 12, 1.2, 2), HS[m][4])
            for f in (0, 1) if k.near else ():
                # Beside it grass, a few trees.
                q = (x - 2.4, x + 2.4, *sorted((y + (f * 2 - 1) * 8, y + (f * 2 - 1) * 14)))
                if min(abs(cx(u) + m * D[4] - m * 38) for u in q[2:]) > 7 and max(map(abs, q[2:])) < 50:
                    turf(k, rect(*q), HS[m][4], .7)
                    bush(k, x, sum(q[2:]) / 2, HS[m][4] + .5, 6, r, 0)
        lift(k, 33, 0, z, 84, r, 4.6)
        lift(k, -34, -30, z, 91, r, 4.6)
        chimney(k, -45, 8, 80, 1.8, 11, r)
        mast_(k, 45, 46, 81, 18, r)


def bloc18(k, p, s):
    """The waves: five long rows of homes whose roofs rise and fall like a sea, the crest of each a little behind the last, grass on
    their backs; narrow green streets between."""
    r, z = random.Random(s * 67 + 149), 42
    n = k.by(18, 10, 5)
    ROWS = [(-51, -36, 66, 11, 0.0), (-29.5, -14.5, 72, 17, .9), (-8, 7, 70, 14, 1.9), (13.5, 28.5, 75, 18, 2.7), (35, 51, 64, 10, 3.9)]
    xs = [lerp(-51, 51, i / n) for i in range(n + 1)]
    sway = lambda x: 1.7 * math.sin(x / 51 * 2.4)
    if k.far:
        with k.heap("body"):
            afar(k, 100, rect(-51, 51, -51, 51), z, PLATES, DECK)
        with laid(k):
            for i, (y0, y1, mid, amp, ph) in enumerate(ROWS):
                h = [mid + amp * math.sin(x / 51 * 3.7 + ph * 1.3) for x in xs]
                with kept(k):
                    band(k, [(x, y0) for x in xs], [(x, y1) for x in xs], z, h, mats=((BANDS, PIERS)[i % 2], ROOF if i == 3 else TRIM, BANDS), ends=(STONE, PLATES))
                    verdure(k)
        return
    ground(k, r, 100, z)
    with laid(k):
        for i, (y0, y1, mid, amp, ph) in enumerate(ROWS):
            edge = i in (0, 4)
            w = (lambda x: 0) if edge else sway
            H = lambda x: mid + amp * math.sin(x / 51 * 3.7 + ph * 1.3)
            h = [H(x) for x in xs]
            A, B = [(x, y0 + w(x)) for x in xs], [(x, y1 + w(x)) for x in xs]
            f, b = ((BANDS, BANDS), (PIERS, BANDS), (BANDS, STONE), (BANDS, PIERS), (BANDS, BANDS))[i]
            back = B[::-1]
            with kept(k):
                band(k, A, B, z - .1, h, mats=(f, ROOF, b), ends=(PIERS, PIERS))
            # The rims of the roof, thick, a line of light under one of them.
            with kept(k):
                for P, u in ((A, h), (back, h[::-1])):
                    lip(k, P, [q - .9 for q in u], 1.1, 1.9, .9, (STONE, PLATES)[i % 2])
            line(k, [(x, y, u - 1.2) for (x, y), u in zip(off(A, .5), h)], k.by(.12, .28, .45), (ICE, WARM, TEAL, WARM, ICE)[i])
            # Its back: grass, strip by strip; between, ribs of steel, windows let into the slope.
            for j in range(n):
                a, c = (lerp(A[j][1], B[j][1], .12), lerp(A[j][1], B[j][1], .88)), (lerp(A[j + 1][1], B[j + 1][1], .12), lerp(A[j + 1][1], B[j + 1][1], .88))
                x0, x1, u0, u1 = xs[j], xs[j + 1], h[j], h[j + 1]
                g = lambda f, t, up=0.0: (lerp(x0, x1, f), lerp(lerp(A[j][1], A[j + 1][1], f), lerp(B[j][1], B[j + 1][1], f), t), lerp(u0, u1, f) + up)
                if (j + i) % 5 != 3:
                    # (A sheet of turf, a hand over the plates, its sides.)
                    v = [g(.03, .09, .6), g(.97, .09, .6), g(.97, .91, .6), g(.03, .91, .6), g(.03, .09, -.1), g(.97, .09, -.1), g(.97, .91, -.1), g(.03, .91, -.1)]
                    with kept(k):
                        raw(k, v, [((0, 1, 2, 3), TRIM, 0, None), ((0, 4, 5, 1), TRIM, 0, None), ((1, 5, 6, 2), TRIM, 0, None), ((2, 6, 7, 3), TRIM, 0, None), ((3, 7, 4, 0), TRIM, 0, None)])
                        leafy(k)
                    if k.near:
                        for _ in range(2):
                            q = g(r.uniform(.15, .85), r.uniform(.2, .8), .5)
                            bush(k, *q, r.uniform(3, 5.6), r, r.randrange(2), True)
                elif k.near:
                    for t in (.12, .4, .68):
                        k.bar(g(.1, t + .1, .3), g(.9, t + .1, .3), 3.0, .7, PLATES)
                        less(k, 0)
                if k.near and j % 3 == (i % 3):
                    q = g(.5, (.3, .7)[j % 2])
                    # A room that looks out over the grass.
                    t = max(u0, u1) + 2.2
                    stand(k, q[0] - 2.2, q[0] + 2.2, q[1] - 1.7, q[1] + 1.7, min(u0, u1) - .5, t, BANDS, STONE)
                    k.box(q[0] - 2.6, q[0] + 2.6, q[1] - 2.1, q[1] + 2.1, t, t + .35, TRIM)
                    less(k, 0)
            # Homes: a balcony to each storey as far as the roof is over it.
            for P, u in ((A, h), (back, h[::-1])):
                for e, q in enumerate(range(z + 4, 95, 4)):
                    if k.lod and e % 2:
                        continue
                    run = []
                    for j in range(n + 1):
                        if u[j] > q + 3.2 and j < n:
                            run.append(j)
                        elif len(run) > 1:
                            lip(k, [P[c] for c in run], q - .2, 1.5 if (e + i) % 2 else 1.0, .95, .1, (STONE, SHELL, PLATES)[(e + i) % 3], top=LEAVES if (e + i) % 3 == 0 else None)
                            run = []
                        else:
                            run = []
                if k.near:
                    panes(k, P, range(z, 92, 4), r, .3, tops=u)
                    for j in range(0, n + 1, 3):
                        x, y = P[j]
                        s_ = -1 if P is A else 1
                        k.box(x - .22, x + .22, *sorted((y - s_ * .3, y + s_ * 1.8)), z, u[j] + .8, TRIM)
                        less(k, 0)
        for i in range(4):
            # The streets: beds and trees, lamps; ways overhead.
            c = (ROWS[i][1] + ROWS[i + 1][0]) / 2
            for j in range(k.by(8, 4, 0)):
                x = lerp(-46, 46, (j + .5) / k.by(8, 4, 1))
                y = c + sway(x) * (.5 if i in (0, 3) else 1)
                if j % 2 == i % 2:
                    stand(k, x - 4, x + 4, y - 1.2, y + 1.2, z, z + .9, TRIM)
                    leafy(k)
                bush(k, x, y, z + .3, r.uniform(6, 9), r, 0, False, True)
                if k.near:
                    lamp(k, x + 5.6, y, z + 3.4, .28, WARM)
                    k.box(x + 5.5, x + 5.7, y - .1, y + .1, z, z + 3.2, TRIM)
            sheet(k, (-50, c - 2.6 if i in (1, 2) else c - .4, z + .1), (100, 0, 0), (0, .5, 0), TUBE, (WARM, ICE)[i % 2], (1, 1)) if i in (0, 3) else None
            for x in ((-20, 26), (-34, 10), (-8, 36), (-30, 18))[i]:
                u = 4 * int((min(ROWS[i + e][2] + ROWS[i + e][3] * math.sin(x / 51 * 3.7 + ROWS[i + e][4] * 1.3) for e in (0, 1)) - z - 7) / 4) + z
                gangway(k, (x, ROWS[i][1] - 1.5, u), (x, ROWS[i + 1][0] + 2, u), 2.8, (WARM, ICE)[i % 2])
        mast_(k, -47, 43, H(-47), 24, r)
        lift(k, 47.6, -11.3 - 21.5, z, 82, r, 4.4)
        lift(k, -47.6, 10.2, z, 86, r, 4.4)


# ---- Where `works` may stand ----

def bloc19(k, p, s):
    """The turbine: a drum as long as the block and as high as ten storeys lies on its saddles; part of its casing is off, the bladed
    wheels bare over a red glow, and the piece that was lifted lies on the deck beside it under a gantry."""
    r, z = random.Random(s * 71 + 151), 36
    Y, C = -9.0, 58.5
    axis = Matrix.Translation((0, Y, C)) @ Matrix.Rotation(PI / 2, 4, "Y")
    A = [(17.4, -45), (18.6, -50), (20.0, -51), (21.4, -49.6), (21.4, -39), (18.4, -25), (17.0, -25)]
    B = [(17.0, 9), (18.2, 9), (18.2, 19), (15.4, 27), (15.4, 32), (20.2, 41), (20.2, 50), (18.4, 51), (16.8, 48)]
    if k.far:
        with k.heap("body"):
            afar(k, 85, rect(-51, 51, -51, 51), z)
        with laid(k):
            for x0, x1, R0, R1, m in ((-50.5, -25, 21.4, 18.4, SHELL), (-26, 10, 13, 13, MACHINE), (9, 50.5, 17.6, 19.6, STONE)):
                with kept(k):
                    sweep(k, [[(x, Y + R * math.cos(TAU * j / 8), C + R * math.sin(TAU * j / 8)) for j in range(8)] for x, R in ((x0, R0), (x1, R1))], m, (MACHINE, MACHINE))
            stand(k, -42, 42, Y - 12, Y + 12, z, 46, STONE)
            stand(k, -50, 50, 28, 50.6, z, 51, PLATES)
            stand(k, 18, 46, 32, 47, 51, 68, PIERS, STONE)
            chimney(k, -44, 42, 51, 4, 33, r)
            mast_(k, 48.6, -48.6, z, 39, r)
            portal(k, (-8, -35), (-8, 21), 10, z, 44, r)
        return
    ground(k, r, 85, z)
    with laid(k):
        n = k.by(40, 15, 8)
        with k.frame(axis):
            for prof, mats in ((A, [MACHINE, STONE, STONE, SHELL, SHELL, TRIM]), (B, [TRIM, STONE, PLATES, SHELL, STONE, SHELL, STONE, MACHINE])):
                with kept(k):
                    k.lathe(prof, n, mats, top=MACHINE, flags=(1,))
            for R, x, m in ((22.4, -48, STONE), (22.6, -39.6, TRIM), (19.8, -26.4, STONE), (19.6, 9.4, STONE), (19.2, 18.4, TRIM), (16.6, 29, TRIM), (21.2, 41, TRIM), (21.2, 49, STONE)):
                if k.near or m == STONE:
                    k.lathe([(R - 1.6, x - .7), (R, x - .6), (R, x + .6), (R - 1.6, x + .7)] if k.near else [(R, x - .8), (R, x + .8)], n, m, top=m, flags=(1,))
            for x0, x1, R0, R1, m in ((-38.8, -27, 21.2, 18.7, 20), (19.4, 28, 17.8, 15.8, 20), (32, 40.2, 15.6, 19.8, 20)) if k.near else ():
                for i in range(m):
                    t = TAU * i / m
                    c, u = math.cos(t), math.sin(t)
                    k.bar((R0 * c, R0 * u, x0), (R1 * c, R1 * u, x1), .7, 1.5, TRIM)
                    less(k, 0, 1)
            # The mouth: its wheel, the nose, light behind; the far end: a grille that glows.
            hem(k, ring(0, 0, 16.6, n), -45.4, k.by(.35, .5, .8), ICE)
            m = k.by(22, 0, 0)
            for i in range(m):
                t = TAU * i / m
                with k.at(turn=t):
                    hull(k, [[(3, -.9, -47.4), (3, .9, -46.4), (3, 1.2, -46.6), (3, -.6, -47.6)], [(17, -2.0, -48.6), (17, 1.7, -46.6), (17, 1.8, -46.9), (17, -1.9, -48.9)]], STONE if i % 2 else HULL, TRIM, TRIM)
            with kept(k):
                k.lathe([(0, -52), (2.2, -51), (4.6, -48), (5.0, -45)], k.by(16, 10, 6), [STONE, STONE, TRIM], flags=(1,))
            for R0, R1, w in ((4, 6.4, WARM), (8.4, 10.4, AMBER), (12.4, 14.6, AMBER)):
                for i in range(k.by(12, 5, 0)):
                    a, b = TAU * (i + .08) / k.by(12, 5, 1), TAU * (i + .92) / k.by(12, 5, 1)
                    glow(k, [(q * math.cos(t), q * math.sin(t), 48.15) for q, t in ((R0, a), (R1, a), (R1, b), (R0, b))], w)
            for i in range(k.by(6, 3, 0)):
                t = TAU * i / 6
                k.bar((2 * math.cos(t), 2 * math.sin(t), 49.4), (18 * math.cos(t), 18 * math.sin(t), 49.4), 1.0, 2.4, TRIM)
            k.lathe([(3.4, 48), (3.4, 50.6), (1.4, 51.6)], k.by(14, 8, 5), STONE, top=TRIM, flags=(1,))
            # What turns.
            with kept(k):
                k.lathe([(5.2, -26), (5.2, 10)], k.by(16, 10, 6), MACHINE, top=TRIM, flags=(1,))
            for i in range(6):
                x, R = -21.5 + 5.6 * i, 15.6 - .55 * i
                with kept(k):
                    k.lathe([(R * k.by(.66, .84, 1), x - .9), (R * k.by(.66, .84, 1), x + .9)], k.by(24, 9, 6), (STONE, SHELL)[i % 2], top=STONE, flags=(1,))
                b = k.by(26, 0, 0)
                for j in range(b):
                    with k.at(turn=TAU * (j + .5 * (i % 2)) / b):
                        v = [(R * .64, -.35, x - 1.0), (R * .64, .35, x + 1.0), (R, 1.1, x + 1.2), (R, -.5, x - 1.2)]
                        raw(k, v + [(a, c + .12, e) for a, c, e in v], [((0, 1, 2, 3), HULL if i % 3 == 0 else STONE, 0, None), ((7, 6, 5, 4), TRIM, 0, None)])
        # The lower half of the casing that is off, a trough; its bolted lips; the glow in it.
        g = k.by(16, 7, 4)
        low = [[(x, Y + R * math.cos(PI + PI * j / g), C + R * math.sin(PI + PI * j / g)) for R, js in ((18.4, range(g + 1)), (16.8, range(g, -1, -1))) for j in js] for x in (-25, -14, -3, 9)]
        with kept(k):
            sweep(k, low, lambda i, j: SHELL if j < g else STONE if j in (g, 2 * g + 1) else MACHINE, (TRIM, TRIM))
        for e in (-1, 1):
            stand(k, -25, 9, Y + e * 18 - 1.7, Y + e * 18 + 1.7, C - 1.4, C + .4, STONE)
            for i in range(k.by(12, 0, 0)):
                x = -23.6 + 2.8 * i
                stand(k, x - .5, x + .5, Y + e * 18.5 - .5, Y + e * 18.5 + .5, C + .4, C + 1.3, TRIM)
        glow(k, [(-24, Y - 5, C - 15.4), (8, Y - 5, C - 15.4), (8, Y + 5, C - 15.4), (-24, Y + 5, C - 15.4)], AMBER)
        # Saddles, walks along both flanks, stairs, a rail.
        for x in (-44, -31, -8, 14, 28, 45):
            with kept(k):
                hull(k, [at_z(rect(x - 2.4, x + 2.4, Y - 22, Y + 22), z - .1), at_z(rect(x - 2, x + 2, Y - 21, Y + 21), 45), at_z(rect(x - 1.6, x + 1.6, Y - 17.5, Y + 17.5), 50)], (PLATES, STONE)[x % 2], STONE)
                less(k, -2)
        for e in (-1, 1):
            y = Y + e * 23.4
            k.box(-51, 50, y - 1.6, y + 1.6, 49, 49.6, TRIM, ROOF)
            rail_(k, [(-51, y + e * 1.5), (50, y + e * 1.5)], 49.6)
            for i in range(k.by(10, 0, 0)):
                x = -48 + 10.4 * i
                k.box(x - .3, x + .3, y + e * .9 - .3, y + e * .9 + .3, z, 49, TRIM)
                less(k, 0, 1)
                lamp(k, x + 2, y + e * 1.4, 50.9, k.by(.22, .5, 1), WARM) if k.near else None
        # The gantry astride it all; behind, the deck with what it has put down, condensers, mains, stacks.
        portal(k, (-8, -36.6), (-8, 21), 11, z, 43.6, r, False)
        deckmass(k, (-52, 52, -52, -36), z, 42, r, .9, grain=.8) if k.near else stand(k, -52, 52, -52, -36, z, 42, STONE, ROOF)
        deckmass(k, (-52, 52, 24, 52), z, 50, r, 1.1, PIERS, grain=.8)
        half_ = [[(x, 38 + R * 1.0 * math.cos(PI * j / g), 50.4 + R * .92 * math.sin(PI * j / g)) for R, js in ((12.4, range(g + 1)), (11, range(g, -1, -1))) for j in js] for x in (-26, -18, -9, 3)]
        with kept(k):
            sweep(k, half_, lambda i, j: (SHELL, PLATES, SHELL)[i] if j < g else STONE if j in (g, 2 * g + 1) else MACHINE, (STONE, STONE))
        for x in (-25.4, -11.6, 2.4):
            k.beam([(x, 38 + 12.9 * math.cos(PI * j / g), 50.4 + 11.9 * math.sin(PI * j / g)) for j in range(g + 1)], .9, .9, TRIM, (1, 0, 0))
        well(k, (-25, 2, 30, 46), 50.9, ICE, 5, .12)
        for i in range(3):
            # Condensers, a main from the casing to each.
            x, y = 13.6 + 13 * i, 38
            with kept(k):
                k.pipe([(x, 29, 57.4), (x, 48.6, 57.4)], 5.0, k.by(16, 7, 5), (SHELL, STONE, PLATES)[i])
            for u in (32, 38.8, 45.6) if k.near else ():
                k.pipe([(x, u - .4, 57.4), (x, u + .4, 57.4)], 5.5, k.by(16, 8, 5), TRIM)
                stand(k, x - 4, x + 4, u - .8, u + .8, 50, 55, TRIM)
            with kept(k):
                k.pipe([(x, Y + 12, C + (11 if i < 2 else 13)), (x, Y + 20, C + 15.6), (x, 27, C + 15.6), (x, 36, C + 11), (x, 38.6, C + 2)], 2.1, k.by(12, 5, 4), STONE)
        for i in range(2):
            chimney(k, -45 + 9.4 * i, 39, 50, 3.3, 33.4 - 4 * i, r)
        blind_(k, (-51, -30.4, 45.4, 51), 50, 60, r, bevel=1.0) if k.near else None
        mast_(k, 48.6, -48.6, 42, 33, r)
        for x, a in ((-49, -.5), (30, .3)):
            glare(k, x, -49.5, 42, a, 3.4, 1.8, FLOOD, 9)


def kiln(k, x, y, z, R, h, r, which=0, face=0.0):
    """A bottle of steel: a belly, shoulders, a neck, its mouth red; hoops and ribs hold it, doors of light round its foot."""
    n = k.by(max(14, int(R * 1.3)), 9 if R > 9 else 6, 6)
    P = [(1.05, 0), (1.05, .07), (1.0, .08), (1.0, .30), (.92, .43), (.72, .57), (.47, .71), (.33, .87), (.32, .95), (.39, .955), (.39, 1.0), (.29, 1.0), (.26, .93)]
    a, b = ((PLATES, SHELL), (STONE, PLATES), (SHELL, STONE), (PIERS, STONE))[which % 4]
    if k.far:
        n = 5 if R > 12.6 else 4
        hull(k, [at_z(ring(x, y, R * f, n, which), z + h * g) for f, g in ((1.08, 0), (1.0, .42), (.36, 1))], (a, b), MACHINE)
        return less(k, -2)
    if k.lod:
        with kept(k):
            k.lathe([(R * f, z + h * g) for f, g in ((1.04, 0), (.98, .34), (.72, .57), (.36, .82), (.36, 1.0), (.28, 1.0), (.26, .95))], n, [a, b, a, STONE, TRIM, MACHINE], (x, y), top=MACHINE, flags=(1,))
            less(k, -2)
        return glow(k, at_z(ring(x, y, R * .24, 4), z + h * .97), AMBER)
    with kept(k):
        k.lathe([(R * f, z + h * g) for f, g in P], n, [STONE, STONE, a, a, b, a, STONE, STONE, TRIM, TRIM, TRIM, MACHINE], (x, y), top=MACHINE, flags=(1,))
        less(k, -2)
    hem(k, ring(x, y, R * .26, 8), z + h * .985, k.by(.4, .6, 1), AMBER)
    with kept(k):
        raw(k, at_z(ring(x, y, R * .26, 6), z + h * .95), [(tuple(range(6)), ENGINE, 1, coded(TUBE * 17 + AMBER, [(0, 0), (1, 0), (1, 1), (0, 1), (.5, .5), (.5, .4)]))])
    for f, g in ((1.0, .19), (.74, .565), (.48, .71)):
        k.lathe([(R * f + .5, z + h * g - .5), (R * f + .5, z + h * g + .4)], n, TRIM, (x, y), top=TRIM, flags=(1,))
        less(k, -2)
    m = 6
    for i in range(m):
        t = face + TAU * (i + .5) / m
        c, u = math.cos(t), math.sin(t)
        with kept(k):
            k.beam([(x + (R * f + .3) * c, y + (R * f + .3) * u, z + h * g) for f, g in P[2:8]], .8 + R * .02, 1.0, STONE if which % 2 else TRIM, (-u, c, 0))
        if i % 2 == 0:
            # A door: light behind bars, a hood.
            t = face + TAU * i / m
            c, u, w = math.cos(t), math.sin(t), min(R * .34, 3.4)
            q = (x + (R * 1.05 + .25) * c, y + (R * 1.05 + .25) * u)
            with k.wall((q[0] + u * w, q[1] - c * w), (q[0] - u * w, q[1] + c * w)):
                sheet(k, (.2, z + .4, 0), (2 * w - .4, 0, 0), (0, h * .13 + 1, 0), STALL, i // 2 % 4, (2 * w, 6))
                k.box(-.4, 2 * w + .4, z + h * .13 + 1.4, z + h * .13 + 2.2, -1.5, 1.4, TRIM)
    if R > 9:
        # A walk on its shoulder, eyes of fire under it, a ladder.
        o = ring(x, y, R * .96, n)
        lip(k, o, z + h * .40, 1.8, .25, .2, TRIM, True)
        for i in range(n):
            t = TAU * i / n
            if i % 2:
                lamp(k, x + (R + .12) * math.cos(t), y + (R + .12) * math.sin(t), z + h * .26, .32, AMBER)


def bloc20(k, p, s):
    """The kilns: nine great bottles of steel crowd on the deck, fat below and thin above, no two of a size, fire at their mouths and
    behind their doors; belts climb to their shoulders from one long store."""
    r, z = random.Random(s * 73 + 157), 34
    K = [(-15, -15, 18.4, 34, 85), (19.5, -32, 15.4, 34, 74), (34, 2, 13.2, 38, 80), (9.5, 18, 13.4, 42, 84), (-25.5, 23.5, 14.6, 34, 70), (-40.4, -40.4, 9.6, 34, 63), (39.5, 32, 10.0, 34, 68), (-44, 3, 6.6, 34, 60), (45.6, -20.6, 5.6, 34, 57)]
    if k.far:
        with k.heap("body"):
            afar(k, 85, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i, (x, y, R, z0, h) in enumerate(K[:7]):
                kiln(k, x, y, z, R, h - z - .5, r, i)
            mast_(k, 48, 48, z, 40, r)
            mast_(k, -48.6, -27, z, 32, r)
            stand(k, -42, 28, 41, 50.8, z, 52, PIERS, SHELL)
        return
    ground(k, r, 85, z, soft(0, 0, 102, 102, 7, 1))
    with laid(k):
        deckmass(k, (-4, 51, -10, 33), z, 38, r, .8, PLATES, grain=0)
        drum_(k, 9.5, 18, [(15.4, 37.9), (15.4, 41.4), (14.8, 42)], k.by(24, 12, 6), [PIERS, STONE], ROOF)
        for i, (x, y, R, z0, h) in enumerate(K):
            kiln(k, x, y, z0, R, h - z0 - .4, r, i, i * .9)
        # The store: a long house, its roof a row of hoppers; belts from it.
        deckmass(k, (-46, 27, 40, 51.8), z, 50, r, 1.0, PIERS, grain=0)
        m = k.by(8, 8, 2)
        for i in range(m) if k.near else ():
            x0, x1 = -45 + 71 * i / m, -45 + 71 * (i + .9) / m
            c, y0, y1 = (x0 + x1) / 2, 41, 51
            with kept(k):
                hull(k, [at_z(rect(c - 1.4, c + 1.4, 44.6, 47.4), 49.8), at_z(rect(x0, x1, y0, y1), 53.4), at_z(rect(x0, x1, y0, y1), 55 + (i % 3)), at_z(rect(x0 + .7, x1 - .7, y0 + .7, y1 - .7), 55 + (i % 3)), at_z(rect(x0 + 2, x1 - 2, y0 + 2, y1 - 2), 53)], [SHELL, (PLATES, STONE, HULL)[i % 3], TRIM, MACHINE], TRIM, TRIM)
            if k.near:
                stand(k, c - 3, c + 3, 43.8, 48.2, 49.9, 51.6, MACHINE)
        for i, (a, b, c) in enumerate((((-25.5, 44, 53.5), (-25.5, 31, 58), WARM), ((9.5, 44, 53.5), (9.5, 25, 68), AMBER), ((-10, 44, 53.5), (-14, -5, 67), ICE), ((24, 44, 53.5), (36, 34, 57), WARM), ((13, 12, 66), (30, 4, 62), ICE), ((-8, -21, 60), (12, -31, 57), AMBER))):
            gangway(k, a, b, 3.0, c)
            if k.near:
                a, b = Vector(a), Vector(b)
                for f in (.3, .62):
                    q = a.lerp(b, f)
                    if all(math.dist(q.xy, (x, y)) > R + 1 for x, y, R, *_ in K):
                        for e in (-1.2, 1.2):
                            k.bar((q.x + e * 1.4, q.y, z), (q.x + e * .8, q.y, q.z - .4), .45, .45, TRIM)
        flame(k, -15, -15, 82.4, 2.6, 2.3) if k.near else None
        # Between them: heaps in bins, wagons, mains low on the deck, lamps.
        for a, b, y in ((-50, -33.6, -26.6), (-31, 3, -46.6), (29, 50, -44)):
            for e in (-.8, .8):
                rod(k, [(a, y + e, z + .9), (b, y + e, z + .9)], .6, STONE, k.by(6, 4, 3))
            deckmass(k, (a, b, y - 5, y - 2), z, z + 3.6, r, .6, STONE, grain=.6) if y > -46 else None
        if k.near:
            for i, (x, y) in enumerate(((-49, 16), (-49, 24), (-49, 32), (36, -48.6), (44, -48.6), (-27, -48.8), (-18, -48.8), (-9, -48.8), (46, 14), (46, 20), (-45, -14), (-45, -20))):
                # Bins, full.
                for q in ((x - 3, x + 3, y - 2.2, y - 1.8), (x - 3, x + 3, y + 1.8, y + 2.2), (x - 3, x - 2.6, y - 1.8, y + 1.8), (x + 2.6, x + 3, y - 1.8, y + 1.8)):
                    stand(k, *q, z, z + 6 if x > 40 and y > 0 else z + 2.6, HULL)
                hull(k, [at_z(rect(x - 2.6, x + 2.6, y - 1.8, y + 1.8), z), at_z(rect(x - .5, x + .4, y - .4, y + .5), z + (6.6 if x > 40 and y > 0 else 3.6))], MACHINE)
        mast_(k, 48, 48, z, 40, r)
        mast_(k, -48.6, -27, z, 32, r)
        for x, y, a, h in ((3, -48.6, .3, 15), (-48.6, 40, 4.2, 15), (49, -8, 1.4, 12)):
            glare(k, x, y, z, a, 3.6, 1.9, FLOOD, h)


def bloc21(k, p, s):
    """The fan: fifteen tall fins stand open like a hand of cards round a boiler in one corner and cool it; they fall in one curve from
    the drum to the street, heat glows between them; in the corner that is left, a gasholder in its cage."""
    r, z = random.Random(s * 79 + 163), 38
    X, N = -34.5, k.by(15, 15, 5)
    LONG = 85.0
    top = lambda q, i: lerp(80 - 3.0 * (i % 2), 50 + 2.6 * (i % 3), max(0, (q - 14) / (LONG - 14)) ** .62)
    th = lambda i: math.radians(lerp(-10.6, 100.6, i / (N - 1)))
    if k.far:
        with k.heap("body"):
            afar(k, 85, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i in range(N):
                with k.at(X, X, 0, th(i)), kept(k):
                    sweep(k, [[(q, -2.6, z), (q, 2.6, z), (q, 1.8, top(q, 0)), (q, -1.8, top(q, 0))] for q in (12, 32, LONG - 1)], (TRIM, PIERS, STONE, SHELL), (STONE, STONE), (0,))
            mast_(k, 49, 49, z, 39.4, r)
            hull(k, [at_z(ring(X, X, 14, 8), z), at_z(ring(X, X, 12.6, 8), 74), at_z(ring(X, X, 5, 8), 84)], STONE)
            hull(k, [at_z(ring(35.5, 35.5, 13, 8), z), at_z(ring(35.5, 35.5, 13, 8), 63)], SHELL, STONE)
        return
    ground(k, r, 85, z)
    with laid(k):
        for i in range(N):
            t, L = th(i), LONG - 1.2 * (i % 2)
            with k.at(X, X, 0, t):
                m = k.by(9, 4, 3)
                Q = [lerp(12, L, (j / m) ** 1.15) for j in range(m + 1)]
                wall = (PIERS, SHELL, PLATES)[i % 3]
                with kept(k):
                    sweep(k, [[(q, -1.5, z), (q, 1.5, z), (q, .9, top(q, i)), (q, -.9, top(q, i))] for q in Q], (TRIM, wall, STONE, wall), (STONE, STONE), (0,))
                # Its edge, thicker; the light that runs along it on every third; at the street a slot.
                k.beam([(q, 0, top(q, i) + .3) for q in Q], 2.6, .9, (STONE, TRIM)[i % 2], (0, 1, 0))
                if i % 3 == 1:
                    line(k, [(q, 0, top(q, i) + .95) for q in Q], k.by(.16, .3, .5), (ICE, FLOOD)[i % 2])
                strip(k, [(L + .1, 0, z - 12), (L + .1, 0, top(L, i) - 3)], (1, 0, 0), k.by(.5, .7, 1), (AMBER, WARM)[i % 2]) if abs(t - PI / 4) > .8 else strip(k, [(L + .1, 0, z + 1), (L + .1, 0, top(L, i) - 3)], (1, 0, 0), k.by(.5, .7, 1), (AMBER, WARM)[i % 2])
                for j in range(k.by(9, 0, 0)):
                    # Ribs on both its flanks.
                    q = lerp(24, L - 2, j / 8)
                    for e in (-1, 1):
                        k.box(q - .3, q + .3, *sorted((e * .8, e * 2.1)), z, top(q, i) - 2 - 3 * (j % 2), TRIM)
                        less(k, 0)
                if i < N - 1:
                    # Between two: a floor that glows, narrow near the drum.
                    d = th(i + 1) - t
                    for q0, q1, c in ((17, 36, AMBER), (38, 58, AMBER), (60, 80, WARM)):
                        a0, a1 = 3.2 / q0, 3.2 / q1
                        glow(k, [(q * math.cos(a), q * math.sin(a), z + .5) for q, a in ((q0, a0), (q1, a1), (q1, d - a1), (q0, d - a0))], c) if d > 2 * a0 + .02 else glow(k, [(q * math.cos(a), q * math.sin(a), z + .5) for q, a in ((30, d * .44), (q1, a1), (q1, d - a1), (30, d * .56))], c)
        # Mains that go round through all the fins.
        for q, u, R in ((24, 71, 1.5), (40, 62.4, 1.2), (57, 55, 1.0), (57, 44, 1.0), (74, 47, .9)):
            g = k.by(28, 14, 0)
            if g:
                with kept(k):
                    rod(k, [(X + q * math.cos(a), X + q * math.sin(a), u) for a in [lerp(th(0) - .02, th(N - 1) + .02, j / g) for j in range(g + 1)]], R, (STONE, HULL, SHELL)[int(q) % 3], k.by(8, 5, 3))
        # The boiler: drums one on another, blades, its collar of light, valves.
        n = k.by(28, 14, 8)
        with kept(k):
            k.lathe([(15.2, z - .1), (15.2, z + 7), (14, z + 8.4), (14, 62), (13, 63.4), (13, 74), (10.6, 77.4), (6, 79.8), (5.4, 82.6), (4.4, 83.4)], n, [PLATES, STONE, PIERS, STONE, SHELL, STONE, SHELL, TRIM, STONE], (X, X), top=TRIM, flags=(1,))
            less(k, -2)
        for u, R in ((62.8, 14.0), (47.6, 14.4)):
            hem(k, ring(X, X, R, n), u, k.by(.2, .4, .6), AMBER)
        for u, R in ((55, 14.0), (68, 13.0), (73, 13.0)) if k.near else ():
            lip(k, ring(X, X, R, n), u, 1.4, .5, .3, TRIM, True)
        for i in range(k.by(10, 5, 0)):
            a = th(N - 1) + .3 + (TAU - th(N - 1) + th(0) - .6) * i / k.by(9, 4, 1)
            c, u = math.cos(a), math.sin(a)
            k.beam([(X + 15.6 * c, X + 15.6 * u, z + 7), (X + 14.7 * c, X + 14.7 * u, 62), (X + 13.6 * c, X + 13.6 * u, 74), (X + 8 * c, X + 8 * u, 79.4)], .9, 1.2, TRIM, (-u, c, 0))
        for i in range(k.by(6, 3, 0)):
            a = TAU * i / 6
            drum_(k, X + 8.4 * math.cos(a), X + 8.4 * math.sin(a), [(.7, 77), (.7, 81.6), (1.1, 82), (1.1, 82.8)], 8, HULL, TRIM)
        # The gasholder: a drum half risen in a cage of posts.
        x = y = 35.6
        n = k.by(24, 14, 8)
        with kept(k):
            k.lathe([(13.4, z - .1), (13.4, 45), (12.6, 45.2), (12.6, 60), (11.6, 61.4), (0, 64.4)], n, [PLATES, TRIM, SHELL, STONE, ROOF], (x, y), flags=(1,))
            less(k, -1)
        g = k.by(12, 8, 0)
        P = ring(x, y, 14.4, g)
        for i in range(g):
            a, b = P[i], P[(i + 1) % g]
            k.box(a[0] - .45, a[0] + .45, a[1] - .45, a[1] + .45, z, 78, STONE)
            less(k, 0)
            for u in (52, 65, 77.6):
                k.bar((*a, u), (*b, u), .5, .7, TRIM)
                less(k, 0, 1)
            if k.near:
                for u0, u1 in ((52, 65), (65, 77.6)):
                    k.bar((*a, u0), (*b, u1), .2, .2, TRIM)
                    less(k, 0, 1)
                    k.bar((*a, u1), (*b, u0), .2, .2, TRIM)
                    less(k, 0, 1)
        hem(k, ring(x, y, 13.0, n), 45.6, k.by(.16, .3, .5), ICE)
        beacon(k, *P[2], 78.6, .4)
        beacon(k, *P[7], 78.6, .4)
        # Beside it, pumps; along the two short edges a wall of plant.
        for q in ((13, 21, 45, 51.4), (45, 51.4, 13, 21)):
            deckmass(k, q, z, 46, r, .8, PIERS, grain=.6)
        mast_(k, 49, 49, z, 39.4, r)
        if k.near:
            for a, b in (((20, 47, 44.4), (24, 41, 44.4)), ((47, 20, 44.4), (41, 24, 44.4))):
                rod(k, [a, b], .9, STONE, 6)
            for q in ((-51, -49.4, -46, -22), (-46, -22, -51, -49.4)):
                stand(k, *q, z, z + 9, STONE)
            bay(k, (-51.4, -24), (-51.4, -40), z + 1, 5, r, 1, .3)
            bay(k, (-40, -51.4), (-24, -51.4), z + 1, 5, r, 2, .3)
        glare(k, 26, 49, z, 2.8, 3.4, 1.8, FLOOD, 12)
        glare(k, -49, -48, z, -.6, 3.4, 1.8, FLOOD, 14)


# ---- Where `vaults` may stand ----

def bloc22(k, p, s):
    """The scales: five great shells one behind another, each wider and higher than the last and half over it, like the back of an
    armoured beast; light in the crescents between, rails run in under the least, the greatest ends in a wall of windows."""
    r, z = random.Random(s * 83 + 167), 42
    # (where its lip is, where it ends, half its width there, how high)
    V = [(-49, -28, 21, 57), (-33, -10, 28, 66), (-16, 9, 35, 76), (2, 28, 43, 85), (22, 50, 50.5, 93)]
    n = k.by(26, 14, 8)

    def arc_(x, W, h, d=0.0):
        """Its line over x: steep at the foot, a little pointed."""
        return [(x, (W + d) * math.copysign(abs(math.cos(PI * j / n)) ** .86, math.cos(PI * j / n)), z + (h - z + d) * max(math.sin(PI * j / n), 0) ** .92) for j in range(n + 1)]
    if k.far:
        with k.heap("body"):
            afar(k, 95, rect(-51, 51, -51, 51), z, PLATES, DECK)
        with laid(k):
            for i, (x0, x1, W, h) in enumerate(V):
                if i == 1:
                    continue
                f = .8
                q = [0, 1, 3, 4, 5, 7, 8]
                sweep(k, [[a[j] for j in q] for a in (arc_(x0, W, h), arc_(x1, W * f, z + (h - z) * f))], (STONE, SHELL, PLATES, SHELL, PLATES)[i], (BANDS, BANDS), (6,))
            mast_(k, -49, -49, 56, 34, r)
            for y0, y1, h in ((-51, -36, 55), (38, 51, 50)):
                stand(k, -51, -14, y0, y1, z, h, PIERS, (ROOF, STONE)[y0 > 0])
        return
    ground(k, r, 95, z)
    with laid(k):
        for i, (x0, x1, W, h) in enumerate(V):
            m = k.by(5, 2, 2)
            S = []
            for j in range(m + 1):
                f = 1 - .2 * (j / m) ** 1.4
                S.append(arc_(lerp(x0, x1, j / m), W * f, z + (h - z) * f))
            a, b = ((STONE, PLATES), (SHELL, STONE), (PLATES, SHELL), (STONE, SHELL), (SHELL, PLATES))[i]
            with kept(k):
                sweep(k, S, lambda i_, j: a if (j // 3) % 2 else b, (BANDS, BANDS), (n,), 1)
            # Its lip, a hoop as thick as a man is tall, light inside it; ribs that run back from it.
            L = arc_(x0 + .6, W, h, .5)
            with kept(k):
                k.beam(L, 2.4, 2.0, STONE, (1, 0, 0))
            line(k, [(x0 - .75, y * .985, u - .9) for _, y, u in L], k.by(.2, .35, .6), (FLOOD, ICE, WARM, ICE, FLOOD)[i])
            for j in range(3, n - 1, 3) if k.near else ():
                for u, v in zip(S, S[1:]):
                    k.bar((u[j][0], u[j][1] * 1.004, u[j][2] + .15), (v[j][0], v[j][1] * 1.004, v[j][2] + .15), .7, .9, TRIM)
                    less(k, 0, 1)
            # The crescent: bars that stand in it, storeys, a few lit.
            was = V[i - 1] if i else None
            inner = (lambda y: z) if not i else lambda y: z + (was[3] - z) * .84 * max(0, 1 - (abs(y) / (was[2] * .84)) ** 2.2) ** .5
            for j in range(1, n) if not k.lod or i == 0 else range(2, n, 3):
                _, y, u = arc_(x0, W, h, -.4)[j]
                lo = inner(y)
                if u - lo > 2 and (i or abs(y) > 11):
                    k.box(x0 - .7, x0 + .3, y - .28, y + .28, lo - .3, u, TRIM)
                    less(k, 0)
            for u in range(z + 5, h - 5, 5) if k.near else ():
                y = W * (1 - ((u + 1 - z) / (h - z)) ** 2.2) ** .5 - 1.2
                k.box(x0 - .55, x0 + .3, -y, y, u, u + .4, STONE)
                less(k, 0)
                for e in range(int(y * 2 / 3.6)):
                    w = -y + 3.6 * e + 1
                    if r.random() < .34 and u + .6 > inner(w):
                        raw(k, [(x0 - .12, w + 2.2, u + .7), (x0 - .12, w, u + .7), (x0 - .12, w, u + 3.6), (x0 - .12, w + 2.2, u + 3.6)], [((0, 1, 2, 3), LAMP, 0, None)])
        # The front: a mouth where the rails run in, a canopy on blades.
        with k.wall((-49.3, 11), (-49.3, -11)), kept(k):
            sheet(k, (0, z + .5, .2), (22, 0, 0), (0, 9, 0), STALL, 1, (22, 9))
        for y in (-7.4, -2.5, 2.5, 7.4):
            for e in (-.7, .7):
                stand(k, -51, -49, y + e - .12, y + e + .12, z, z + .4, TRIM)
        k.box(-51, -47, -12, 12, z + 9.8, z + 10.8, STONE)
        # The end: a wall of windows as high as the hall, a storey of doors, fins.
        x0, x1, W, h = V[-1]
        W, h = W * .8, z + (h - z) * .8
        E = arc_(x1, W, h)
        with kept(k):
            k.beam([(x1 + .1, y, u) for _, y, u in E], 1.8, 1.8, STONE, (1, 0, 0))
        for i, u in enumerate(range(z, int(h) - 6, 7)):
            y = W * (1 - ((u + 5.6 - z) / (h - z)) ** 2.2) ** .5 - 2
            with k.wall((x1 + .1, -y), (x1 + .1, y)):
                with kept(k):
                    sheet(k, (0, u + .8, .15), (2 * y, 0, 0), (0, 4.8, 0), STALL, HALL + i % 4 if i else 2, (2 * y, 4.8))
                if not k.far:
                    k.box(-1, 2 * y + 1, u + 5.8, u + 6.6, -.3, 1.5, (STONE, TRIM)[i % 2])
                    less(k, 0)
        for i in range(k.by(11, 5, 0)):
            y = lerp(-W * .86, W * .86, i / k.by(10, 4, 1))
            hull(k, [at_z(rect(x1 - .5, x1 + 2.4, y - .35, y + .35), z - 8), at_z(rect(x1 - .5, x1 + 1.0, y - .25, y + .25), z + (h - z) * max(.1, 1 - (abs(y) / W) ** 2.2) ** .5)], STONE)
            less(k, -2)
        # What the lesser shells leave free: a range of houses on one side, on the other a square with trees, a pool, a stair.
        for q, h, m in (((-51.4, -33, -51.4, -29), 56, PIERS), ((-31.5, -12, -51.4, -38), 62, BANDS), ((-10, 4, -51.4, -46.6), 52, PLATES)):
            deckmass(k, q, z, h, r, 1.0, m, grain=.7)
        mast_(k, -49, -49, 56, 34, r)
        pool_(k, soft(-40, 42, 15, 9, 2, 2), z)
        for x, y in ((-48, 33), (-40, 33), (-30, 38), (-24, 46), (-15, 46), (-30, 47), (-8, 49), (-48, 27)):
            if k.near:
                stand(k, x - 1.7, x + 1.7, y - 1.7, y + 1.7, z, z + .8, STONE)
            bush(k, x, y, z + .7, r.uniform(7, 10.4), r, 0) if not k.far else None
        for i in range(k.by(9, 0, 0)):
            stand(k, -50 + 5.2 * i, -47.6 + 5.2 * i, 28.4 + 1.5 * i, 29.2 + 1.5 * i, z, z + .5, STONE)
        glare(k, -50, 50, z, 3.6, 3.6, 1.9, FLOOD, 14)
        for x, y in ((14, -50), (14, 50), (38, -50), (38, 50)):
            chimney(k, x, y * .985, z, 1.4, 17, r) if x < 20 else None


def bloc23(k, p, s):
    """The hung roof: six strips of steel hang like hammocks between two rows of leaning masts, each with a sag of its own, daylight in
    the steps from one to the next; under them one market hall, open to the street."""
    r, z = random.Random(s * 89 + 173), 44
    T = [(74, 60, 86), (82, 66, 94), (71, 58, 83), (79, 64, 91), (86, 70, 94.4), (75, 61, 87)]
    n = k.by(16, 9, 4)
    X = lambda i: (-50 + 16.9 * i, -50 + 16.9 * i + 15.6)
    hang = lambda i, y: lerp(T[i][1], T[i][0], (abs(y) / 41) ** 2.0) + 1.2 * math.sin(i * 2.1) * y / 41
    ys = [lerp(-41, 41, j / n) for j in range(n + 1)]
    if k.far:
        with k.heap("body"):
            afar(k, 95, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i in range(6):
                x0, x1 = X(i)
                sweep(k, [[(x0, y, z), (x1 + 1, y, z), (x1 + 1, y, hang(i, y)), (x0, y, hang(i, y))] for y in ys], (TRIM, BANDS, (STONE, ROOF, SHELL)[i % 3], BANDS), (PIERS, PIERS), (0,))
                for e in (-1, 1):
                    c = (x0 + x1) / 2
                    raw(k, [(c - 1.4, e * 42, z), (c + 1.4, e * 42, z), (c + .7, e * 48, T[i][2]), (c - .7, e * 48, T[i][2])], [((0, 1, 2, 3) if e < 0 else (3, 2, 1, 0), STONE, 0, None)])
        return
    ground(k, r, 95, z)
    with laid(k):
        for i in range(6):
            x0, x1 = X(i)
            c = (x0 + x1) / 2
            hs = [hang(i, y) for y in ys]
            # What is under it: a hall closed by glass where it stands over its neighbour.
            with kept(k):
                sweep(k, [[(x0 + .6, y, z - .1), (x1 - .6, y, z - .1), (x1 - .6, y, h - .9), (x0 + .6, y, h - .9)] for y, h in zip(ys, hs)], (TRIM, BANDS, TRIM, BANDS), (PIERS, PIERS), (0,))
                # The sheet itself, its edges turned up.
                P = [[(x0 - .3, y, h - 1.0), (x1 + .3, y, h - 1.0), (x1 + .3, y, h + .9), (x1 - .5, y, h + .9), (x1 - 1.0, y, h), (x0 + 1.0, y, h), (x0 + .5, y, h + .9), (x0 - .3, y, h + .9)] for y, h in zip(ys, hs)]
                sweep(k, P, (TRIM, STONE, STONE, TRIM, (ROOF, SHELL, PLATES)[i % 3], TRIM, STONE, STONE), (STONE, STONE), (), 0)
            line(k, [(x0 - .45, y, h - .2) for y, h in zip(ys, hs)], k.by(.14, .3, .5), (ICE, WARM)[i % 2])
            # Along it: seams, a strip of glass alight, hatches.
            for f in (.25, .75) if k.near else ():
                x = lerp(x0, x1, f)
                k.beam([(x, y, h + .2) for y, h in zip(ys, hs)], .5, .7, TRIM, (1, 0, 0))
            for j in range(2, n - 2, 1):
                a, b = (ys[j], hs[j]), (ys[j + 1], hs[j + 1])
                if (j + i) % 3 and i % 2 == 0:
                    glow(k, [(c - 1.1, a[0] + .4, a[1] + .22), (c + 1.1, a[0] + .4, a[1] + .22), (c + 1.1, b[0] - .4, b[1] + .22), (c - 1.1, b[0] - .4, b[1] + .22)], (ICE, FLOOD)[i // 2 % 2])
                elif k.near and r.random() < .55:
                    x = c + r.choice((-5.6, -1.4, 1.4, 5.4))
                    k.bar((x, a[0] + .6, a[1] + .7), (x, b[0] - .8, b[1] + .7), r.uniform(1.4, 3), r.uniform(1, 2), r.choice((PLATES, MACHINE, STONE)), ROOF)
                    less(k, 0)
            for e in (-1, 1):
                # The mast: two legs that lean out and meet, cords to the sheet, cords down to a block at the street.
                top, y1 = T[i][2] - (3 if e > 0 and i % 2 else 0), e * 49.4
                for m in (-1, 1):
                    q = lambda x, y, w: [(x - w, y - w), (x + w, y - w), (x + w, y + w), (x - w, y + w)]
                    with kept(k):
                        hull(k, [at_z(q(c + m * 5.4, e * 43.4, 1.15), z - .1), at_z(q(c + m * .7, y1, .62), top)], (STONE, PLATES, STONE)[i % 3], STONE)
                        less(k, -2)
                if k.near:
                    for f in (.35, .62, .82):
                        a = lambda m: (c + m * lerp(5.4, .7, f), lerp(e * 43.4, y1, f), lerp(z, top, f))
                        k.bar(a(-1), a(1), .7, .9, TRIM)
                        less(k, 0, 1)
                k.box(c - 1.8, c + 1.8, *sorted((y1 - e * .9, y1 + e * .9)), top - .9, top + .5, TRIM)
                beacon(k, c, y1, top + .25, .3) if k.near and i % 2 else None
                for u in (40, 27, 13) if k.near else (40, 20):
                    for m in (-1, 1) if k.near else (0,):
                        rod(k, [(c, y1, top - .6), (c + m * 6.6, e * u, hang(i, e * u) + .6)], k.by(.16, .25, .4), TRIM, 3)
                # In the foot: doors to the market, a hood over them, stalls before.
                with k.wall(*(((x0 + 2.6, -41.1), (x1 - 2.6, -41.1)) if e < 0 else ((x1 - 2.6, 41.1), (x0 + 2.6, 41.1)))):
                    l = x1 - x0 - 5.2
                    with kept(k):
                        sheet(k, (0, z + .3, .1), (l, 0, 0), (0, 6.2, 0), STALL, (i + (e > 0) * 2) % 4, (l, 6.2))
                        if hang(i, 41) - z > 22:
                            sheet(k, (1, z + 12, .1), (l - 2, 0, 0), (0, hang(i, 41) - z - 18, 0), STALL, HALL + i % 4, (l - 2, 9))
                    if not k.far:
                        k.box(-1, l + 1, z + 6.7, z + 7.3, -.4, 3.2, STONE)
                        k.box(-1, l + 1, z + 10.6, z + 11.2, -.4, 1.2, TRIM)
                    for j in range(k.by(5, 0, 0)):
                        x = lerp(0, l, j / 4)
                        k.box(x - .2, x + .2, z, hang(i, 41) - 1.4, -.2, .7, TRIM)
                        less(k, 0)
        # The two gables: panes, bars, a wide door.
        for e, i in ((-1, 0), (1, 5)):
            x = X(i)[0] + .5 if e < 0 else X(i)[1] - .5
            P = [(x, y) for y in ys]
            P = P if e > 0 else P[::-1]
            for j in range(1, n) if k.near else range(2, n, 3):
                k.box(*sorted((x, x + e * 1.0)), ys[j] - .3, ys[j] + .3, z, hang(i, ys[j]) - .9, STONE)
                less(k, 0)
            for u in range(z + 8, 80, 5) if k.near else ():
                ok = [j for j in range(n + 1) if hang(i, ys[j]) > u + 4]
                for run in ([j for j in ok if j < n / 2], [j for j in ok if j > n / 2]) if len(ok) < n + 1 else (ok,):
                    if len(run) > 1:
                        k.box(*sorted((x, x + e * .7)), ys[run[0]], ys[run[-1]], u, u + .5, TRIM)
                        less(k, 0)
                        Q = [(x, ys[run[0]]), (x, ys[run[-1]])]
                        panes(k, Q if e > 0 else Q[::-1], (u,), r, .5, (1.6, 2.6), 2.6)
            a, b = ((x + e * .1, -12), (x + e * .1, 12)) if e > 0 else ((x + e * .1, 12), (x + e * .1, -12))
            bay(k, a, b, z + .3, 7, r, 2 + (e > 0), .4)
        # On the two long edges: blocks the cords are held by, trees, lamps.
        for e in (-1, 1):
            for i in range(k.by(7, 7, 0)):
                x = -50 + 16.9 * i - .65
                x = min(max(x, -49), 49)
                stand(k, x - 1.8, x + 1.8, *sorted((e * 47, e * 51)), z, z + 3.4 + (i % 2), PLATES, STONE)
                if 0 < i < 6:
                    bush(k, x, e * 45, z, r.uniform(5, 7), r, 0, False, True)
        mast_(k, 50.2, -50.2, z + 3, 34, r)


def bloc24(k, p, s):
    """The cross: two high pointed galleries of glass and steel cut through one another, where they meet a lantern as sharp as a
    spear; the four corners they leave are four places: a garden, a round hall, a hill of plates, three small vaults."""
    r, z = random.Random(s * 97 + 179), 44
    ARMS = [(0.0, 13.2, 62, 80.5), (PI / 2, 10.4, 58, 73)]
    n = k.by(6, 3, 2)

    def sect(x, w, a, b, d=0.0):
        """Upright, then two bows that meet in a ridge."""
        side_ = [((w + d) * (1 - (j / n) ** 2.1), a + (b - a + d) * j / n) for j in range(n + 1)]
        return [(x, -(w + d), z - .1)] + [(x, -y, u) for y, u in side_] + [(x, y, u) for y, u in side_[-2::-1]] + [(x, w + d, z - .1)]
    if k.far:
        with k.heap("body"):
            afar(k, 95, rect(-51, 51, -51, 51), z)
        with laid(k):
            for i, (t, w, a, b) in enumerate(ARMS):
                with k.at(turn=t):
                    S = [sect(x, w, a, b) for x in (-50, 50)]
                    sweep(k, S, (BANDS, SHELL, STONE, STONE, SHELL, BANDS, TRIM), (BANDS, BANDS), (6,))
            hull(k, [at_z(ring(0, 0, 15.6, 6), 60), at_z(ring(0, 0, 13, 6), 76), at_z(ring(0, 0, .6, 6), 94)], (STONE, SHELL), TRIM)
            hull(k, [at_z(ring(-33, 32, 17, 7), z), at_z(ring(-33, 32, 17, 7), 58), at_z(ring(-33, 32, 5, 7), 68)], (PLATES, STONE), TRIM)
            for j, h in ((0, 56), (1, 68)):
                stand(k, -50 + 2 * j, -16 - 8 * j, -50 + 2 * j, -14 - 9 * j, z, h, PIERS, (ROOF, STONE)[j])
            stand(k, 15, 50, -50, -14, z, 58, PLATES, SHELL)
            mast_(k, -33.6, -33, 68, 25.6, r)
            turf(k, rect(18, 48, 16, 48), z, 6)
        return
    ground(k, r, 95, z)
    with laid(k):
        for i, (t, w, a, b) in enumerate(ARMS):
            with k.at(turn=t):
                m = k.by(14, 6, 2)
                R = 15.0
                for e in (-1, 1):
                    xs = [e * lerp(R - 4, 50, j / (m // 2)) for j in range(m // 2 + 1)]
                    xs = xs if e > 0 else xs[::-1]
                    with kept(k):
                        # Glass and ribbed steel by turns.
                        sweep(k, [sect(x, w, a, b) for x in xs], lambda u, j: TRIM if j == 2 * n + 2 else BANDS if j in (0, 2 * n + 1) else (BANDS if (j + u) % 2 else SHELL) if k.near else (SHELL, STONE)[u % 2], (BANDS, BANDS), (2 * n + 2,))
                    for q, x in enumerate(xs):
                        x = x - e * .6 if abs(x) > 49 else x
                        if k.near or q % 2:
                            k.beam([(x, y, u) for _, y, u in sect(x, w, a, b, .45)], k.by(1.0, 1.3, 2), 1.3, (STONE, TRIM)[q % 2], (1, 0, 0))
                        if k.near and abs(x) > R:
                            for d in (-1, 1):
                                # A buttress at the foot of each.
                                hull(k, [[(x - .5, d * w, z), (x + .5, d * w, z), (x + .5, d * (w + 3.2), z), (x - .5, d * (w + 3.2), z)][::d], [(x - .4, d * w, a - 2), (x + .4, d * w, a - 2), (x + .4, d * (w + .9), a - 4), (x - .4, d * (w + .9), a - 4)][::d]], STONE)
                                less(k, -2)
                    glow(k, [(e * 16, -.8 * e, b + .25), (e * 49.4, -.8 * e, b + .25), (e * 49.4, .8 * e, b + .25), (e * 16, .8 * e, b + .25)], (FLOOD, ICE)[i])
                    for d in (-1, 1) if not k.far else ():
                        k.box(*sorted((e * 15, e * 49.6)), d * 1.1 - .2, d * 1.1 + .2, b - 1, b + 1.4, TRIM)
                    # The gable: tall lights between blades, a round one over them, doors.
                    f0, f1 = (50.1, -w + 1.6), (50.1, w - 1.6)
                    with k.wall(f0, f1) if e > 0 else k.wall((-50.1, w - 1.6), (-50.1, -w + 1.6)):
                        l = 2 * w - 3.2
                        with kept(k):
                            sheet(k, (0, z + .4, .1), (l, 0, 0), (0, 5.2, 0), STALL, (i * 2 + (e > 0)) % 4, (l, 5.2))
                            for q in range(5):
                                x = l * (q + .5) / 5
                                h = (a, a + (b - a) * .42, a + (b - a) * .62)[2 - abs(q - 2)]
                                sheet(k, (x - l * .07, z + 7.6, .1), (l * .14, 0, 0), (0, h - z - 8.6, 0), STALL, HALL + (i + e) % 4, (2, 12))
                        k.box(-1.4, l + 1.4, z + 5.9, z + 6.8, -.4, 2.0, STONE)
                        for q in range(k.by(6, 4, 0)):
                            x = l * q / k.by(5, 3, 1)
                            k.box(x - .3, x + .3, z, a + (b - a) * (.2, .55, .8)[min(q, 5 - q) if k.near else 0], -.3, 1.0, TRIM)
                            less(k, 0)
                    if k.near:
                        for q in range(4):
                            x = e * lerp(21, 45, q / 3)
                            for d in (-1, 1):
                                with k.wall((x + d * 2.4, d * (w + .1)), (x - d * 2.4, d * (w + .1))) if d > 0 else k.wall((x - 2.4, -w - .1), (x + 2.4, -w - .1)):
                                    sheet(k, (0, z + .4, .1), (4.8, 0, 0), (0, 4.4, 0), STALL, (q + i) % 4, (4.8, 4.4))
                                    k.box(-.3, 5.1, z + 5, z + 5.5, -.2, 1.6, TRIM)
        # Where they cross: eight sides, gables between blades, the spear, light at its edges.
        o = lambda R: ring(0, 0, R, 8, PI / 8)
        with kept(k):
            hull(k, [at_z(o(17.4), z), at_z(o(16.6), 66), at_z(o(16.6), 68), at_z(o(14.4), 70), at_z(o(13.4), 78)], [PIERS, STONE, STONE, BANDS], TRIM)
            less(k, -2)
            hull(k, [at_z(o(14.6), 77.6), at_z(o(14.6), 79), at_z(o(7.2), 85.6), at_z(o(.5), 94.4)], [STONE, SHELL, STONE], TRIM)
        hem(k, o(14.7), 78.2, k.by(.2, .35, .6), FLOOD)
        hem(k, o(16.8), 67, k.by(.14, .3, .5), ICE)
        for j in range(8):
            q = PI / 8 + TAU * j / 8
            c, u = math.cos(q), math.sin(q)
            k.beam([(17.8 * c, 17.8 * u, z), (17.2 * c, 17.2 * u, 68), (14.8 * c, 14.8 * u, 79.4), (7.4 * c, 7.4 * u, 86), (.6 * c, .6 * u, 94.4)] if not k.far else [(14 * c, 14 * u, 79), (0, 0, 94)], k.by(1.0, 1.2, 1), 1.3, TRIM, (-u, c, 0))
            if k.near:
                a, b = o(13.7)[j - 1], o(13.7)[j]
                with k.wall(a, b):
                    sheet(k, (1.4, 70.9, .5), (math.dist(a, b) - 2.8, 0, 0), (0, 5.8, 0), STALL, HALL + j % 4, (8, 5.8))
        # A garden sunk behind its wall.
        for q in ((16, 51, 49.6, 51.4), (49.6, 51.4, 16, 49.6)):
            stand(k, *q, z, z + 5, STONE)
        pool_(k, soft(33, 32, 11, 8, 2, 2), z)
        for q in ((18, 26, 17, 48), (40, 48.6, 17, 48), (27.4, 38.6, 39, 48), (27.4, 38.6, 17, 25)):
            turf(k, rect(*q), z, 1.0)
            for i in range(k.by(5, 2, 0)):
                bush(k, r.uniform(q[0] + 1.4, q[1] - 1.4), r.uniform(q[2] + 1.4, q[3] - 1.4), z + .8, r.uniform(7, 12), r, i % 2, False, True)
        # A round hall in three steps, a lid of ribs.
        m = k.by(28, 10, 8)
        x, y = -33.4, 32.6
        with kept(k):
            k.lathe([(17.6, z - .1), (17.6, 53), (16.6, 53.8), (14.2, 53.8), (14.2, 59), (13.2, 60), (10, 63.6), (5, 66), (4.6, 66), (4.6, 69), (1, 71)], m, [PLATES, STONE, DECK, BANDS, STONE, SHELL, SHELL, TRIM, BANDS, STONE], (x, y), top=TRIM, flags=(0,))
            less(k, -2)
        hem(k, ring(x, y, 17.7, m), 52, k.by(.12, .3, .4), WARM)
        for i in range(k.by(14, 7, 0)):
            q = TAU * i / k.by(14, 7, 1)
            c, u = math.cos(q), math.sin(q)
            k.beam([(x + 14.5 * c, y + 14.5 * u, 54), (x + 14.3 * c, y + 14.3 * u, 59.6), (x + 10 * c, y + 10 * u, 64), (x + 4.8 * c, y + 4.8 * u, 66.4)], .7, .9, TRIM, (-u, c, 0))
            if k.near:
                with k.at(x, y, 0, q + .2):
                    k.box(17.3, 18.4, -.3, .3, z, 53.4, STONE)
                    less(k, 0)
        # A hill of plates, each turned a little on the last.
        for i, h in enumerate((54, 60, 66, 71, 75.6)):
            w = 17.4 - 2.7 * i
            c = [(-33.6 + a, -33 + b) for a, b in (lambda t: [(x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t)) for x, y in rect(-w, w, -w, w)])(.0 + .11 * i)]
            z0 = z if not i else (54, 60, 66, 71)[i - 1]
            with kept(k):
                hull(k, [at_z(grown(c, -.9), z0 - .1), at_z(grown(c, -.9), h - 2.2), at_z(c, h - 2.2), at_z(c, h - .7), at_z(grown(c, -.7), h)], [(BANDS, PIERS)[i % 2], TRIM, STONE, STONE], ROOF, TRIM)
                less(k, -2)
            hem(k, grown(c, -.6), h - 2.5, k.by(.1, .25, .4), (WARM, ICE)[i % 2]) if i % 2 == 0 else None
            if k.near:
                g = grown(c, -1.2)
                for a, b in zip(g, g[1:] + g[:1]):
                    k.bar((lerp(a[0], b[0], .06), lerp(a[1], b[1], .06), h + .35), (lerp(a[0], b[0], .5), lerp(a[1], b[1], .5), h + .35), .7, .7, TRIM)
                    less(k, 0, 1)
        mast_(k, -33.6, -33, 75.6, 18, r)
        # Three vaults side by side, a slot of light on each.
        for i in range(3):
            y, h = -45.4 + 11.6 * i, (6, 9, 7)[i]
            with k.at(33.6, y, 0):
                with kept(k):
                    k.barrel(-16.8, 17, 10.4, z - .1, z + 7 + i, h, PLATES, (SHELL, STONE, SHELL)[i], BANDS, k.by(12, 6, 4))
                glow(k, [(-15, -.7, z + 7.25 + i + h), (15, -.7, z + 7.25 + i + h), (15, .7, z + 7.25 + i + h), (-15, .7, z + 7.25 + i + h)], (ICE, WARM, ICE)[i])
                for j in range(k.by(7, 3, 0)):
                    x = lerp(-15.6, 15.8, j / k.by(6, 2, 1))
                    g = k.by(8, 5, 3)
                    k.beam([(x, 5.5 * math.cos(PI * q / g), z + 7 + i + (h + .3) * math.sin(PI * q / g)) for q in range(g + 1)], .7, .8, TRIM, (1, 0, 0))
                bay(k, (17.1, -3.4), (17.1, 3.4), z + .4, 5.4, r, i, .2)
        glare(k, 17.6, -49.6, z, .6, 3.2, 1.7, FLOOD, 10)
