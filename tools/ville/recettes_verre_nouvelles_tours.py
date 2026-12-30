"""Style "verre", eight towers more (sortes.py: tour19 to tour24, large9 and large10), with the words of
recettes_verre.py. A cut stone, a cracked block, a scroll, a wedge, a pleated skirt, a pyramid with a quarter gone, a
backbone, three slopes: each is one figure seen from the sky and another from the street. Nothing grows on them; what
light they have is one line, or one lamp."""
import math
import random
from kit import BANDS, DECK, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, WATER, grown, lerp, rect, ring, soft, turned
from mathutils import Vector
from recettes_acier import kept
from recettes_neon import SUNK, laid, less, stand
from recettes_verre import AMBER, HOUSE, ICE, TEAL, WHITE
from recettes_verre import aerial, cap_light, deck, fins, hall, hem, kerb, ledge_round, line, pool, raw, rise, rod, sides, skin, steps_of, strip
from recettes_verre_gradins import balcony


# ---- Words ----

def base(k, at, z, t, hue, piers=14):
    """What a tower stands on, among the roofs: a wider house, piers down its walls, a lit hall under its eaves, a rail
    of glass. (Its outline: convex.)"""
    rise(k, at, (0, z), [PLATES], ROOF, t)
    if k.far:
        return
    o = at(z)
    with laid(k):
        hem(k, grown(o, .4), z - .5, k.by(.2, .3, .4), hue)
        if not k.near:
            return
        kerb(k, o, z, 1.2, .3, WATER)
        for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
            l = math.dist(a, b)
            if l < 8:
                continue
            u = [tuple(Vector(a).lerp(Vector(b), f)) for f in (.34, .66)]
            if i % 2 == 0 or len(o) < 9:
                hall(k, *u, z - 6.4, 4.8, i, .2, False)
            with k.wall(a, b):
                k.box(0, l, z - 1.4, z - .9, -SUNK, 1.4, HULL)
                less(k, 0)
                for j in range(m := max(1, round(l / piers))):
                    k.box(l * (j + .5) / m - .8, l * (j + .5) / m + .8, 30, z - 1.4, -SUNK - .8, 1.1, DECK)
                    less(k, 0)


def dress(k, n, which, mat):
    """The sides `which` (of n) of the last skin, in another matter."""
    x = k.heaps[k.into][-1]
    m = len(x.f) - len(x.f) % n
    x.f = [(c, mat if i < m and i % n in which else a, g, uv) for i, (c, a, g, uv) in enumerate(x.f)]


def sill(k, pts, r=.4, mat=HULL):
    """A thin white line along a wall."""
    rod(k, pts, r, mat, 3)


def lots(k, qs, z, r, kinds):
    """Things on a roof, one to a place."""
    if k.near:
        for i, q in enumerate(qs):
            deck(k, q, z, r, kinds[i % len(kinds)])


# ---- Six towers ----

def tour19(k, p, s):
    """A cut stone as high as the clouds: five sides, over them a smaller five turned by half a corner, and so on five times;
    from each to the next great three-cornered panes that lean in; one thread of light climbs from corner to corner."""
    r, t = random.Random(s * 29 + 1), 940.0
    base(k, lambda z: turned(soft(0, 0, lerp(166, 160, z / 84), lerp(166, 160, z / 84), 34, 1), 0), 84, t, WHITE)
    zs = (84, 318, 512, 668, 790, 880)
    Rs = (79, 65, 52, 40, 29.5, 20)
    n = 5
    at = lambda i, d=0.0: ring(0, 0, Rs[i] + d, n, i * PI / n)
    with laid(k):
        for i in range(5):
            lo, hi, z0, z1 = at(i), at(i + 1), zs[i], zs[i + 1]
            with kept(k):
                raw(k, [(*q, z0) for q in lo] + [(*q, z1) for q in hi],
                    [((j, (j + 1) % n, n + j), WATER, 0, None) for j in range(n)] + [((n + j, (j + 1) % n, n + (j + 1) % n), PLATES, 0, None) for j in range(n)])
            for j in range(n):
                a, b, c, d = lo[j], hi[j], lo[(j + 1) % n], hi[(j + 1) % n]
                up, down = [(*a, z0), (*b, z1)], [(*c, z0), (*b, z1)]
                if not k.far:
                    # The edges of the stone.
                    rod(k, up, k.by(.9, 1.1, 1), HULL, k.by(4, 3, 3))
                    rod(k, down, k.by(.9, 1.1, 1), HULL, k.by(4, 3, 3))
                if j == 0 or j == 2 and not k.far:
                    with kept(k):
                        # (The same corner all the way: j of one square, j of the next.)
                        line(k, [(x * 1.015, y * 1.015, z) for x, y, z in up], k.by(.5, .9, 1.3), HOUSE)
                if k.near:
                    # Sills along the panes, storey over storey.
                    for z in range(int(z0) // 12 * 12 + 12, int(z1) - 2, 12):
                        f = (z - z0) / (z1 - z0)
                        u, v, w = (Vector(q).lerp(Vector(e), f) for q, e in ((a, b), (c, b), (c, d)))
                        if (u - v).length > 3:
                            sill(k, [(*u, z), (*v, z)], .32, TRIM)
                        if (v - w).length > 3:
                            sill(k, [(*v, z), (*w, z)], .5, HULL)
            if i and not k.far:
                # The girdle: a storey of plant, two white rims.
                skin(k, [(grown(lo, .5), z0 - 4), (grown(lo, .5), z0 + 4)], MACHINE, TRIM)
                for z in (z0 - 4, z0 + 4):
                    ledge_round(k, lo, z, 1.3, .8, HULL)
        # The point.
        o = at(5)
        with kept(k):
            k.loft([(o, 879.8), ([(0, 0)], 922)], WATER, WATER, flags=(0,))
        if k.far:
            return
        for q in o:
            rod(k, [(*q, 880), (0, 0, 922)], .6, HULL, 3)
        hem(k, grown(o, .4), 880, k.by(.4, .7, 1), HOUSE)
        k.box(-.5, .5, -.5, .5, 915, 936, TRIM)
        for i in range(4):
            with k.at(turn=PI / 4 + i * PI / 2):
                lots(k, [(-9, 9, 80, 89)], 84, r, (("pool", "light", "plant", "light")[i],))


def tour20(k, p, s):
    """A block cracked by lightning: one jagged cleft from the roofs to the sky parts it in two, a half of sheer glass and
    a white half full of windows that has slid back and stayed lower; a line of light runs down the crack, teeth and all."""
    r, t = random.Random(s * 29 + 2), 700.0
    z0 = 82
    base(k, lambda z: soft(0, 0, lerp(174, 168, z / z0), lerp(116, 112, z / z0), 20, k.by(3, 1, 1)), z0, t, WHITE)
    # The crack: how far from the middle at each height.
    zs = [z0, 186, 286, 380, 466, 542, 606]
    cs = [16, -17, 15, -13.5, 12, -9, 7]
    X, D = lambda z: lerp(81, 44, (z - z0) / 524), lambda z: lerp(37, 23, (z - z0) / 524)
    c = 9.0
    with laid(k):
        for e, m, tip in ((-1, 7, 692), (1, 6, 598)):
            slide = e * 13

            def at(z, x, d=0.0, w=None):
                """The half at this height, its crack at x."""
                a, b, q = x + e * (7.5 - d), e * ((X(z) if w is None else w) + d), D(z) + d
                o = [(b, slide - q), (a, slide - q), (a, slide + q), (b, slide + q)] if k.far else [
                    (b, slide - q + c), (b - e * c, slide - q), (a, slide - q), (a, slide + q), (b - e * c, slide + q), (b, slide + q - c)]
                return o if e < 0 else [(x, 2 * slide - y) for x, y in ((u, v) for u, v in o)]
            rings = [(at(z, x), z) for z, x in zip(zs[:m], cs)]
            last, z = cs[m - 1], zs[m - 1]
            # (Its head: a roof of glass that climbs to the crack.)
            rings[0] = (rings[0][0], z0 - .2)
            head = [(at(z, last, 0, abs(last + e * 7.5) + 11), tip)]
            n = len(rings[0][0])
            with kept(k):
                skin(k, rings + head, (WATER, PIERS)[e > 0], ROOF, TRIM)
                less(k, -2)
                # The crack is glass on the white side, white on the side of glass; so are the ends.
                dress(k, n, (1,) if k.far else (2,), (STONE, WATER)[e > 0])
                dress(k, n, (3,) if k.far else (5,), (PLATES, STONE)[e > 0])
            if k.far:
                continue
            for i in (2, 3):
                rod(k, [(*o[i], z) for o, z in rings + head], k.by(.9, 1.1, 1), HULL, k.by(4, 3, 3))
            for i in (1, 4) if k.near else ():
                rod(k, [(*o[i], z) for o, z in rings + head], .6, HULL, 3)
            for (o, a), (u, b) in zip(rings, rings[1:] + head):
                if k.near:
                    for z in range(int(a) // 12 * 12 + 12, int(b) - 3, 12):
                        f = (z - a) / (b - a)
                        w = [tuple(Vector(g).lerp(Vector(h), f)) for g, h in zip(o, u)]
                        broad = z % 48 == 0
                        for i in (1, 3, 5) if e < 0 else (2,):
                            sill(k, [(*w[i], z), (*w[(i + 1) % 6], z)], .5 if broad else .28, HULL if broad else TRIM)
                        if e > 0:
                            balcony(k, [w[i] for i in (3, 4, 5, 0, 1, 2)], z, 1.4, .9, HULL)
                elif e > 0:
                    balcony(k, [u[i] for i in (3, 4, 5, 0, 1, 2)], b, 1.5, 1.2, HULL)
                if b < tip and k.near:
                    # A white rim at every tooth.
                    ledge_round(k, u, b, .8, 1.0, HULL)
        with kept(k):
            # The line, on the glass half, down the crack: on the one side and on the other.
            for y in (-1, 1) if not k.far else (-1,):
                pts = [(x - 6.9, -13 + y * (D(z) + .6), z) for z, x in zip(zs, cs)]
                line(k, pts + [(cs[-1] - 6.9, pts[-1][1], 692)], k.by(.55, .9, 1.4), AMBER)
        if k.far:
            return
        for z, x in ((236, -1), (333, .8), (423, -.8)):
            # From half to half, where the crack crosses the middle.
            k.box(x - 9.5, x + 9.5, -7, 7, z, z + 7, WATER, TRIM)
            k.box(x - 9.5, x + 9.5, -7.4, 7.4, z - .8, z, HULL)
        aerial(k, -5, -13, 691.8, 8, r, 0)
        lots(k, [(-40, -14, 38, 50), (14, 40, -50, -38), (-64, -44, 34, 48), (44, 64, -48, -34)], z0, r, ("pool", "plant", "light", "panels"))


def tour21(k, p, s):
    """A sheet of glass wound three times about a shaft, no gap between: its outer end stands by the roofs, the shaft nine
    hundred metres higher; the upper edge of the sheet, all in one line of light, climbs from the one to the other."""
    r, t = random.Random(s * 29 + 3), 980.0
    base(k, lambda z: ring(0, 0, lerp(64, 62.5, z / 88), k.by(18, 12, 8), .1), 88, t, ICE)
    m, turns = k.by(18, 10, 6), 3
    n = m * turns
    H = lambda f: 128 + 816 * f ** .80
    R = lambda f: lerp(58, 7.5, f ** .92)

    def pt(i, d=0.0):
        f = i / n
        a = .6 + TAU * i / m
        q = R(min(f, 1)) + d if i <= n else 0
        return (q * math.cos(a), q * math.sin(a))
    top = lambda i: H(min(i / n, 1))
    with laid(k):
        for w in range(turns):
            v, f = [], []
            for i in range(w * m, w * m + m + 1):
                j = min(i + m, n)
                inn = pt(i + m) if i + m <= n else tuple(Vector(pt(i)) * .02)
                lo = 87.8 if w == 0 else top(i - m) - 3
                v += [(*pt(i), lo), (*pt(i), top(i)), (*inn, top(i) - .2)]
            for i in range(m):
                c = 3 * i
                f += [((c, c + 3, c + 4, c + 1), (PLATES, WATER, WATER)[w], 0, None), ((c + 1, c + 4, c + 5, c + 2), WATER, 0, None)]
            with kept(k):
                raw(k, v, f)
        with kept(k):
            # The outer end of the sheet, a lit door in it.
            a, b = pt(0), pt(m)
            raw(k, [(*b, 87.8), (*a, 87.8), (*a, top(0)), (*b, top(0))], [((0, 1, 2, 3), WATER, 0, None)])
            line(k, [(*pt(i, .3), top(i) + .4) for i in range(0, n + 1, k.by(1, 1, 2))], k.by(.5, .8, 1.2), ICE)
            line(k, [(*pt(0, .3), 88), (*pt(0, .3), top(0) + .4)], k.by(.5, .8, 1.2), ICE)
        if k.far:
            return
        for i in range(0, n + 1, k.by(1, 5, 9)):
            lo = 88 if i < m else top(i - m)
            rod(k, [(*pt(i, .15), lo), (*pt(i, .15), top(i) + k.by(1.6, 1, 1))], k.by(.45, .8, 1), HULL, 3)
        if k.near:
            for i in range(n):
                # White sills, a storey in three; each ends where the next turn hides it.
                lo = max(88 if i < m else top(i - m), 88 if i < m else top(i - m + 1))
                for z in range(int(lo) // 12 * 12 + 12, int(top(i)) - 2, 12):
                    sill(k, [(*pt(i, .1), z), (*pt(i + 1, .1), z)], .42, HULL if (z // 12) % 4 == 0 else TRIM)
                if i % 3 == 1 and i < n - 6:
                    # Ribs across the glass between turn and turn.
                    q = pt(i + m) if i + m <= n else (0, 0)
                    sill(k, [(*pt(i), top(i) + .2), (*q, top(i))], .3, TRIM)
            hall(k, tuple(Vector(pt(m)).lerp(Vector(pt(0)), .12)), tuple(Vector(pt(m)).lerp(Vector(pt(0)), .88)), 90, 30, 1, .3, False)
        # The heart goes on a little: a shaft, a mast.
        k.lathe([(6.6, 940), (5.4, 956), (1.2, 960)], k.by(10, 6, 4), [WATER, TRIM], flags=(1,))
        aerial(k, 0, 0, 959, 19, r, 0)


def tour22(k, p, s):
    """The hand of a sundial: a wedge of glass, sharp and low towards the prow, broad and high at its back, its roof one
    slope from the head to the deck; white ribs run down its flanks side by side with that slope, a line of light on it."""
    r, t = random.Random(s * 29 + 4), 420.0
    z0, z1 = 82, 402
    base(k, lambda z: soft(0, 0, lerp(138, 134, z / z0), lerp(68, 64, z / z0), 16, 1), z0, t, WHITE)
    x0, x1 = -60.0, 60.0
    nose = lambda z: lerp(x1, x0 + 9, (z - z0) / (z1 - z0))
    half = lambda x, z: lerp(23, 4.5, (x - x0) / (x1 - x0)) * lerp(1, .72, (z - z0) / (z1 - z0))
    at = lambda z: [(x0, -half(x0, z)), (nose(z), -half(nose(z), z)), (nose(z), half(nose(z), z)), (x0, half(x0, z))]
    with laid(k):
        zs = steps_of(z0 - .1, z1, k.by(6, 4, 2))
        with kept(k):
            skin(k, [(at(z), z) for z in zs], WATER, ROOF, TRIM)
            less(k, -2)
            dress(k, 4, (3,), STONE)
            pts = [(nose(z) + .7, 0, z) for z in (z0, z1 + 1)]
            line(k, pts, k.by(.6, .9, 1.4), HOUSE)
            k.box(x0 + .5, x0 + 8, -8, 8, z1 - .2, 414, STONE, ROOF)
        if k.far:
            return
        for e in (-1, 1):
            # The eaves of the slope, and the ribs that go with it.
            rod(k, [(nose(z), e * half(nose(z), z), z) for z in (z0, z1 + 1)], k.by(1.1, 1.3, 1), HULL, k.by(4, 3, 3))
            for i in range(1, k.by(8, 3, 0)):
                d = i * k.by(14, 32, 1)
                top = z0 + (z1 - z0) * (x1 - d - x0) / (x1 - x0 - 9)
                q = [(nose(z) - d, e * (half(nose(z) - d, z) + .15), z) for z in (z0, lerp(z0, top, .5), top)]
                rod(k, q, k.by(.7, 1.0, 1), HULL, k.by(4, 3, 3))
            if k.near:
                for z in range(94, z1 - 4, 8):
                    a, b = (x0, e * half(x0, z)), (nose(z), e * half(nose(z), z))
                    sill(k, [(*a, z), (*b, z)], .26, TRIM)
        rod(k, [(x0, -half(x0, z0), z0), (x0, -half(x0, z1), z1 + 1)], k.by(1.1, 1.3, 1), HULL, k.by(4, 3, 3))
        rod(k, [(x0, half(x0, z0), z0), (x0, half(x0, z1), z1 + 1)], k.by(1.1, 1.3, 1), HULL, k.by(4, 3, 3))
        for z in range(98, z1 - 4, k.by(8, 80, 999)):
            # Balconies down its back.
            w = half(x0, z)
            balcony(k, [(x0, w), (x0, -w)], z, 1.6, .9, HULL)
        if k.near:
            for z in range(z0 + 8, z1 - 4, 8):
                w = half(nose(z), z)
                sill(k, [(nose(z) + .1, -w, z), (nose(z) + .1, w, z)], .22, TRIM)
            kerb(k, at(z1), z1, 1.4, .4, HULL)
            lots(k, [(-50, -28, -30, -25), (10, 40, 16, 27), (10, 40, -27, -16)], z0, r, ("plant", "pool", "light"))
        aerial(k, x0 + 4, 0, 414, 5, r, 0)


def tour23(k, p, s):
    """A pleated skirt: twelve folds, deep and wide at the foot, that draw in and run on to the very top, where they meet in
    one faceted point; the one face of every fold is glass, the other white, so that it is one tower from here and another
    from there; in three of the folds a thread of light."""
    r, t = random.Random(s * 29 + 5), 480.0
    base(k, lambda z: ring(0, 0, lerp(74, 72.5, z / 74), k.by(24, 12, 8), 0), 74, t, WHITE)
    m = k.by(12, 12, 6)
    z1 = 474
    g = lambda z: max(0, 1 - (z - 74) / (z1 - 74))
    R = lambda z: 2 + 66 * g(z) ** 1.55
    deep = lambda z: 0.7 + 15.8 * g(z) ** 1.25

    def at(z, d=0.0):
        out = []
        for i in range(m):
            a = i * TAU / m
            out += [(math.cos(a) * (R(z) + d), math.sin(a) * (R(z) + d)), (math.cos(a + PI / m * 1.25) * (R(z) - deep(z) + d), math.sin(a + PI / m * 1.25) * (R(z) - deep(z) + d))]
        return out
    zs = [lerp(73.8, z1, (i / k.by(16, 8, 4)) ** 1.15) for i in range(k.by(16, 8, 4) + 1)]
    with laid(k):
        with kept(k):
            skin(k, [(at(z), z) for z in zs], WATER, ROOF, TRIM)
            dress(k, 2 * m, range(1, 2 * m, 2), STONE)
            less(k, -2)
        for i in range(m) if not k.far else ():
            # The crest of a fold: a white rib from the foot to the point.
            pts = [(*at(z, .3)[2 * i], z) for z in zs]
            rod(k, pts, k.by(.75, .9, 1), HULL, k.by(4, 3, 3))
        with kept(k):
            for i in range(0, m, m // 3):
                # The threads of light, deep in the fold.
                line(k, [(*at(z, .6)[2 * i + 1], z) for z in zs[:-1]], k.by(.4, .7, 1.1), HOUSE)
        if k.far:
            return
        aerial(k, 0, 0, 473.8, 5, r, 0)
        for z in range(86, z1 - 4, k.by(8, 80, 999)):
            # Storeys: thin white sills round the folds, one in six a broad one.
            o = at(z)
            for i in range(m):
                a, b, c = o[2 * i], o[2 * i + 1], o[(2 * i + 2) % (2 * m)]
                if k.near:
                    sill(k, [(*a, z), (*b, z)], .22, TRIM)
                    if (z - 86) % 16 == 0:
                        sill(k, [(*b, z), (*c, z)], .42, HULL)


def tour24(k, p, s):
    """A pyramid in eight steps with a quarter gone: on two sides terraces of homes climb to the head; where the quarter was
    taken out two sheer walls of glass stand from the roofs to the top, a lift of amber light in the corner."""
    r, t = random.Random(s * 29 + 6), 360.0
    base(k, lambda z: soft(0, 0, lerp(238, 232, z / 66), lerp(238, 232, z / 66), 12, k.by(3, 1, 1)), 66, t, AMBER)
    zs = [66, 106, 146, 182, 218, 250, 282, 310, 334]
    ws = [108, 95, 82, 70, 58, 46.5, 35, 24]
    c = 8  # how far past the middle the walls stand
    with laid(k):
        for i, w in enumerate(ws):
            z0, z1 = zs[i], zs[i + 1]
            wall = (PIERS, STONE)[i % 2]
            parts = ((-w, w, -w, c), (-w, c, c, w))
            for j, q in enumerate(parts):
                if w <= c + 1:
                    continue
                with kept(k):
                    o = rect(*q)
                    v = [(*e, z) for z in (z0 - .1, z1) for e in o]
                    # (Its sides: front, right, back, left; those on the notch are glass, the one between the two parts is not there.)
                    mats = (wall, wall, WATER, wall) if j == 0 else (None, WATER, wall, wall)
                    f = [((n, (n + 1) % 4, 4 + (n + 1) % 4, 4 + n), a, 0, None) for n, a in enumerate(mats) if a is not None]
                    raw(k, v, f + [((4, 5, 6, 7), ROOF, 0, None)])
            if k.far:
                continue
            front = [(-w, w), (-w, -w), (w, -w), (w, c)]
            tail = [(c, w), (-w, w)]
            for z in range(int(z0) + 8, int(z1) + 1, 8) if k.near else (z1,):
                last = z > z1 - 5
                balcony(k, front, z1 if last else z, 2.0 if last else 1.5, 1.2 if last else .9, HULL)
                balcony(k, tail, z1 if last else z, 2.0 if last else 1.5, 1.2 if last else .9, HULL)
            if not k.near:
                continue
            for a, b in ((front[1], front[2]), (front[0], front[1]), (front[2], front[3]), tail):
                # Walls between home and home.
                l = math.dist(a, b)
                with k.wall(a, b):
                    for n in range(1, int(l / 12)):
                        x = l * n / int(l / 12)
                        k.box(x - .3, x + .3, z0, z1, -SUNK, 1.5, STONE)
                        less(k, 0)
            if i < 7:
                e = ws[i + 1]
                kinds = ["panels", "pool", "plant", "light", "hut", "court"]
                r.shuffle(kinds)
                qs = [(lerp(-w + 6, w - 18, n / 3), lerp(-w + 6, w - 18, n / 3) + 16, -w + 2.5, -e - 2.5) for n in range(4)] + [(-w + 2.5, -e - 2.5, lerp(-w + 18, w - 18, n / 3), lerp(-w + 18, w - 18, n / 3) + 14) for n in range(3)]
                lots(k, qs if w > 40 else qs[::3], z1, r, kinds)
        # The two walls: ribs, halls behind the glass, the light in the corner.
        with kept(k):
            line(k, [(c + 1.2, c + 1.2, 66), (c + 1.2, c + 1.2, 336)], k.by(.8, 1.0, 1.4), AMBER)
            o = rect(-13, c - 1, -13, c - 1)
            k.loft([(o, 333.8), ([(-2.5, -2.5)], 357)], WATER, WATER, flags=(0,))
        if k.far:
            return
        hem(k, grown(o, .3), 334.4, k.by(.3, .5, 1), AMBER)
        for i, w in enumerate(ws):
            z0, z1 = zs[i], zs[i + 1]
            for a, b in (((w, c), (c, c)), ((c, c), (c, w))):
                l = math.dist(a, b)
                with k.wall(a, b):
                    if k.near:
                        for n in range(1, max(2, int(l / 9))):
                            x = l * n / max(2, int(l / 9))
                            k.box(x - .2, x + .2, z0, z1, -SUNK, .7, TRIM)
                            less(k, 0, 2)
                        for z in range(int(z0) + 12, int(z1) - 3, 12):
                            k.box(0, l, z - .25, z + .25, -SUNK, .5, TRIM)
                            less(k, 0)
                    k.box(0, l, z1 - .6, z1 + 1.0, -SUNK, 1.3, HULL)
                    less(k, 0)
        if k.near:
            deck(k, (30, 60, 30, 60), 66, r, "pool")
            deck(k, (68, 100, 24, 60), 66, r, "light")
            deck(k, (24, 60, 70, 100), 66, r, "light")
            deck(k, (72, 100, 72, 100), 66, r, "court")


# ---- As wide as four blocks ----

def large9(k, p, s):
    """A backbone: one long blade of glass, highest in the middle, and from either side of it five ribs that come down to
    the streets in three steps; halls under barrels of glass between them; one line of light falls over the middle ribs."""
    r, t = random.Random(s * 29 + 7), 700.0
    z0 = 72
    base(k, lambda z: soft(0, 0, lerp(256, 250, z / z0), lerp(256, 250, z / z0), 26, k.by(3, 1, 1)), z0, t, WHITE)
    tall = [((192, 312, 436), (238, 376, 520), (286, 452, 612), (222, 392, 540), (176, 290, 412)), ((178, 296, 420), (250, 398, 536), (270, 434, 596), (232, 360, 504), (200, 322, 448))]
    reach = (118, 82, 48)
    xs = (-92, -46, 0, 46, 92)
    with laid(k):
        # The blade.
        spine = ((106, 15, 470), (62, 13.5, 590), (22, 12, 676))
        low = z0
        for i, (a, w, h) in enumerate(spine):
            with kept(k):
                stand(k, -a, a, -w, w, low, h, WATER, ROOF)
            if not k.far:
                o = rect(-a, a, -w, w)
                ledge_round(k, o, h, 1.2, 1.0, HULL)
                if k.near:
                    for z in range(low + 24, h - 6, 24):
                        ledge_round(k, o, z, .7, .5, TRIM)
                    for u, v in sides((-a, a, -w, w)):
                        fins(k, u, v, low, h + 2, 8 if math.dist(u, v) > 40 else 6, .7, .3, HULL)
                    lots(k, [(lerp(-a + 4, a - 16, n), lerp(-a + 4, a - 16, n) + 12, -w + 3, w - 3) for n in (0, 1)], h, r, ("plant", "hut"))
            low = h
        # Its ribs.
        for g in (0, 1):
            with k.at(turn=g * PI):
                for i, x in enumerate(xs):
                    w = 8.5
                    low = z0
                    wall = (STONE, PIERS, BANDS, PIERS, STONE)[i]
                    steps = [(q, h, w - .7 * j) for j, (q, h) in enumerate(zip(reach, tall[g][i]))]
                    if k.far:
                        # (From afar two steps are one.)
                        h0, h1, h2 = tall[g][i]
                        steps = [(100, (h0 + h1) / 2, w), (56, h2, w - 1)] if i % 4 else [(84, (h1 + h2) / 2, w)]
                    for j, (y1, h, b) in enumerate(steps):
                        with kept(k):
                            stand(k, x - b, x + b, 10, y1, low, h, wall, ROOF)
                            less(k, 1)
                            f = k.heaps[k.into][-1].f
                            # (The end of a rib is glass.)
                            y = max(q.y if g == 0 else -q.y for q in k.heaps[k.into][-1].v)
                            k.heaps[k.into][-1].f = [(c, WATER if all(abs((k.heaps[k.into][-1].v[n].y if g == 0 else -k.heaps[k.into][-1].v[n].y) - y) < .1 for n in c) else m, u, v) for c, m, u, v in f]
                        if not k.far:
                            way = [(x + b, 12), (x + b, y1), (x - b, y1), (x - b, 12)]
                            balcony(k, way, h, 1.4, 1.4, HULL)
                            if k.near:
                                for z in range(low + 24, h - 6, 24):
                                    balcony(k, way, z, 1.1, .8, HULL)
                                y0 = reach[j + 1] if j < 2 else 14
                                lots(k, [(x - b + 1.5, x + b - 1.5, y0 + 3, lerp(y0, y1, .5) - 1), (x - b + 1.5, x + b - 1.5, lerp(y0, y1, .5) + 1, y1 - 2)], h, r, (("plant", "light", "pool", "hut", "panels")[(i + j + g) % 5], ("panels", "plant", "hut", "tanks")[(i + 2 * j) % 4]))
                        low = h
                    if i == 2:
                        # The line that falls: down the end of every step, along its roof.
                        h = tall[g][i]
                        pts = [(x, 12.4, 676), (x, 12.4, h[2] + .8), (x, reach[2] + .6, h[2] + .8), (x, reach[2] + .6, h[1] + .8), (x, reach[1] + .6, h[1] + .8), (x, reach[1] + .6, h[0] + .8), (x, reach[0] + .6, h[0] + .8), (x, reach[0] + .6, z0)]
                        with kept(k):
                            if k.far:
                                for q, h, _ in steps:
                                    strip(k, [(x, q + .5, h), (x, q + .5, z0 if q > 90 else steps[0][1])], (0, 1, 0), 2.6, HOUSE)
                            else:
                                line(k, pts, k.by(.6, .9, 1.4), HOUSE)
                for i in range(4):
                    # Halls between the ribs.
                    x = (xs[i] + xs[i + 1]) / 2
                    if k.far:
                        continue
                    with k.at(x, 0, 0, PI / 2):
                        k.barrel(14, 104, 25, z0 - .1, z0 + 8, 11, WATER, SHELL, WATER, k.by(8, 4, 3))
        with kept(k):
            k.box(-9, 9, -3.5, 3.5, 676, 690, WATER, TRIM)
        if k.far:
            return
        hem(k, rect(-9.2, 9.2, -3.7, 3.7), 690, k.by(.3, .6, 1), HOUSE)
        aerial(k, 0, 0, 690, 9, r, 0)


def large10(k, p, s):
    """Three long houses that lean their backs together: the back of each is one great slide of glass, from the shaft they
    share down to the streets; seen from the sky a star of three pointed rays on six sides, where two of them meet one line of light."""
    r, t = random.Random(s * 29 + 8), 540.0
    z0 = 60
    base(k, lambda z: ring(0, 0, lerp(149, 147, z / z0), 6, .3), z0, t, TEAL)
    c, w1, L0 = 40.0, 12.0, 140.0
    r0 = c / 2
    W = lambda q: w1 + (c * .866 - w1) * max(0, (L0 - q) / (L0 - r0))
    n = k.by(12, 12, 5)
    cuts = [lerp(r0, L0, i / n) for i in range(n + 1)]
    with laid(k):
        for g, share in enumerate((1.0, .84, .68)):
            rise_ = (500 - z0 - 30) * share
            top = lambda q: z0 + 30 + rise_ * max(0, (L0 - q) / (L0 - r0)) ** 1.7
            back = lambda z: L0 - (L0 - r0) * min(1, max(0, (z - z0 - 30) / rise_)) ** (1 / 1.7)
            with k.at(turn=g * TAU / 3 + .3):
                v = [w for q in cuts for w in ((q, -W(q), z0 - .1), (q, W(q), z0 - .1), (q, W(q), top(q)), (q, -W(q), top(q)))]
                f = []
                for i in range(0, 4 * n, 4):
                    f += [((i, i + 4, i + 7, i + 3), STONE, 0, None), ((i + 5, i + 1, i + 2, i + 6), STONE, 0, None), ((i + 3, i + 7, i + 6, i + 2), WATER, 0, None)]
                with kept(k):
                    raw(k, v, f + [((4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3), WATER, 0, None)])
                if not k.far:
                    # Its eaves and, on the glass, ribs that run down with it, sills across.
                    for e in (-1, 1):
                        rod(k, [(q, e * W(q), top(q) + .3) for q in cuts], k.by(1.0, 1.2, 1), HULL, k.by(4, 3, 3))
                        if k.near:
                            rod(k, [(q, e * W(q) * .36, top(q) + .1) for q in cuts], .5, HULL, 3)
                    if k.near:
                        for z in range(z0 + 36, z0 + 30 + int(rise_) - 4, 6):
                            q = back(z)
                            sill(k, [(q, -W(q), z + .1), (q, W(q), z + .1)], .3 if (z - z0) % 24 else .8, TRIM if (z - z0) % 24 else HULL)
                        for q in (0, 1):
                            # The door at its foot.
                            hall(k, (L0, -7 + 8 * q), (L0, -1 + 8 * q), z0 + 1, 6, q, .4, False)
                    # Storeys: white lines that follow the walls from end to end.
                    for z in range(z0 + 12, 500, k.by(12, 60, 999)):
                        end = back(z + 3)
                        if end < r0 + 8:
                            break
                        q = [x for x in cuts if x < end - 3] + [end]
                        balcony(k, [(x, -W(x)) for x in q], z, 1.2, .9, HULL)
                        balcony(k, [(x, W(x)) for x in reversed(q)], z, 1.2, .9, HULL)
            # The line in the hollow.
            a = g * TAU / 3 + .3 + PI / 3
            u = (c + 1.0) * math.cos(a), (c + 1.0) * math.sin(a)
            with kept(k):
                line(k, [(*u, z0), (*u, z0 + 440 * (.76, .60, .60)[g])], k.by(.7, 1.0, 1.5), TEAL)
        # The shaft they share.
        o = lambda z, d=0.0: ring(0, 0, lerp(26, 13, (z - z0) / 460) + d, k.by(12, 9, 6), .3)
        zs = [z0, 300, 508] if not k.far else [z0, 508]
        with kept(k):
            skin(k, [(o(z), z) for z in zs], WATER, ROOF, TRIM, True)
            less(k, -2)
        if k.far:
            return
        for z in range(400, 506, k.by(12, 48, 999)):
            ledge_round(k, o(z), z, .8, .6, HULL)
        cap_light(k, o(508, -1.5), 508, 5, HOUSE, HULL, 4)
        k.lathe([(11.5, 513.6), (2, 526)], k.by(12, 9, 6), HULL, top=TRIM)
        aerial(k, 0, 0, 525.6, 14, r, 0)
        if k.near:
            for g in range(3):
                with k.at(turn=g * TAU / 3 + .3 + PI / 3):
                    pool(k, (72, 100, -12, 12), z0, r)
                    deck(k, (108, 124, -10, 10), z0, r, "light")
