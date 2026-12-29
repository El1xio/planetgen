"""Style "verre", homes in steps (sortes.py: gradin1 to gradin6): six quarters on low podiums, built as the rest of this town: smooth
houses, long and few, their storeys drawn by white balconies that run from end to end and round the corners; sheer curtain wall
behind; barrels and domes of lozenges over the halls between them; plant, tanks and sheets that drink the sun on the roofs, one coloured line
or one screen to a quarter. What makes them homes: they climb in tiers of two or three storeys, and the roof of each is the terrace of the next.

A house (`house`) is a front, drawn as a way from left to right as one sees it, that steps back tier by tier, and a back that does not."""
import math
import random
from kit import BANDS, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, WATER, lerp, ring
from mathutils import Vector
from recettes_acier import kept
from recettes_neon import SCREEN, STALL, laid, less, stand
from recettes_verre import AMBER, CAST, HOUSE, ICE, ROSE, TEAL, WHITE
from recettes_verre import bridge_to, deck, drum, hem, line, paved, podium, raw, sheet

F = 4.0         # a storey: that of the panes of WATER (z: whole storeys)
Z = 24          # the roof of the megablock
E = 49.4
ALL = (-E, E, -E, E)
FULL = 90


# ---- Words: a house whose front steps back ----

def aside(p, d):
    """A way moved to its right by d metres, its corners kept sharp."""
    n, out = len(p), []
    for i in range(n):
        u = (Vector(p[i]) - Vector(p[i - 1])).normalized() if i else (Vector(p[1]) - Vector(p[0])).normalized()
        w = (Vector(p[i + 1]) - Vector(p[i])).normalized() if i < n - 1 else u
        m = Vector((u.y + w.y, -u.x - w.x))
        m = m * (2 / max(m.length_squared, .8))
        out.append((p[i][0] + m.x * d, p[i][1] + m.y * d))
    return out


def balcony(k, way, z, out=1.5, high=1.0, mat=HULL):
    """The white band of a storey, along a way: from further off its face and its top alone."""
    n = len(way)
    if k.near:
        sect = ((0, -.18), (out, -.18), (out, high), (out - .22, high), (out - .22, .06), (0, .06))
    else:
        sect = ((out, -.4), (out, high + .2), (0, high + .2))
    v = [(*q, z + h) for d, h in sect for q in aside(way, d)]
    f = [((m * n + i, m * n + i + 1, m * n + n + i + 1, m * n + n + i), mat, 0, None) for m in range(len(sect) - 1) for i in range(n - 1)]
    if k.near:
        f += [(tuple(m * n for m in (0, 1, 2, 3, 4, 5)), mat, 0, None), (tuple(m * n + n - 1 for m in (5, 4, 3, 2, 1, 0)), mat, 0, None)]
    raw(k, v, f)


def house(k, r, front, back, tiers, wall=PIERS, rear=PLATES, z=Z, out=1.5, ends=True, shop=0.0, top=ROOF, white=HULL, every=1):
    """front(d), back(d): ways of as many points, from left to right as one sees the front, d how far it has stepped back; tiers: (d, the
    storey it goes up to), the lowest first. ends: the balconies go round them too. shop: how much of the ground floor is lit windows."""
    if k.far and len(tiers) > 2:
        # (From afar two tiers are one.)
        odd = len(tiers) % 2
        tiers = tiers[:odd] + [((a[0] + b[0]) / 2, b[1]) for a, b in zip(tiers[odd::2], tiers[odd + 1::2])]
    lo = 0
    for t, (d, hi) in enumerate(tiers):
        P, Q = front(d), back(d)
        n = len(P)
        # (From afar what stands on the roof is part of the house.)
        z0, z1 = z + F * lo - (.1 if not lo else 0), z + F * hi + (3 if k.far and t == len(tiers) - 1 else 0)
        ring_ = [(P[i], P[i + 1], wall) for i in range(n - 1)] + [(P[-1], Q[-1], wall)] + [(Q[i + 1], Q[i], rear) for i in reversed(range(n - 1))] + [(Q[0], P[0], wall)]
        v, f, u = [], [], 0.0
        for a, b, m in ring_:
            l = math.dist(a, b)
            if l > .3:
                f.append((tuple(range(len(v), len(v) + 4)), m, 1, [(u, z0), (u + l, z0), (u + l, z1), (u, z1)]))
                v += [(*a, z0), (*b, z0), (*b, z1), (*a, z1)]
            u += l
        # Its roof: what the next tier leaves of it, or all of it.
        last = t == len(tiers) - 1
        A, B = P, Q if last else front(tiers[t + 1][0] + .3)
        for i in range(n - 1):
            f.append((tuple(range(len(v), len(v) + 4)), top if last else CAST, 0, None))
            v += [(*A[i], z1), (*A[i + 1], z1), (*B[i + 1], z1), (*B[i], z1)]
        with kept(k):
            raw(k, v, f)
        if not k.far:
            way = ([Q[0]] if ends and math.dist(P[0], Q[0]) > 2 else []) + P + ([Q[-1]] if ends and math.dist(P[-1], Q[-1]) > 2 else [])
            floors = range(lo + 1, hi + 1) if k.near else [h for h in range(hi, lo, -2) if h == hi or h - lo > 1]
            for h in floors:
                if h == hi or (h - lo) % every == 0:
                    with kept(k):
                        balcony(k, way, z + F * h, out, 1.0, white)
            if last:
                kerb_(k, Q, z1)
            elif k.near:
                # Between one terrace and the next a wall as high as a man.
                for i in range(1, n - 1):
                    a, b = Vector(P[i]), Vector(B[i])
                    if (i + t) % 2 and (b - a).length < 9:
                        k.bar((*a, z1 + 1.05), (*b, z1 + 1.05), .22, 2.1, white)
                        less(k, 0, 1)
        if not lo and shop and not k.far:
            for i in range(n - 1):
                a, b = P[i], P[i + 1]
                if r.random() < shop and math.dist(a, b) > 3:
                    with k.wall(a, b):
                        sheet(k, (.3, z + .2, .10), (math.dist(a, b) - .6, 0, 0), (0, 3.1, 0), STALL, r.randrange(8), (math.dist(a, b) - .6, 3.4))
        lo = hi


def kerb_(k, way, z):
    """The low wall along the back of a roof."""
    if k.near:
        q = aside(way, .35)
        n = len(way)
        raw(k, [(*p, z - .1) for p in way] + [(*p, z + 1) for p in way] + [(*p, z + 1) for p in q] + [(*p, z) for p in q], [((m * n + i + 1, m * n + i, m * n + n + i, m * n + n + i + 1), TRIM, 0, None) for m in range(3) for i in range(n - 1)])


def tiers_(deep, storeys):
    """Tiers of so many storeys each, every one `deep` behind the last."""
    out, h = [], 0
    for i, s in enumerate(storeys):
        h += s
        out.append((deep * i, h))
    return out


def lot(k, r, x, y, z, turn, w, d, what):
    """One thing on a roof, turned as the roof is; none higher than a storey: a wood of masts over every house would not be seen from afar."""
    if k.far:
        return
    with k.at(x, y, 0, turn):
        if what == "hut":
            with kept(k):
                stand(k, -w * .40, w * .40, -d * .36, d * .36, z, z + 3.8, STONE, ROOF)
            if k.near:
                stand(k, -w * .44, w * .44, -d * .40, d * .40, z + 3.8, z + 4.1, HULL)
        elif k.near or what in ("panels", "pool", "light", "court"):
            deck(k, (-w / 2, w / 2, -d / 2, d / 2), z + .02, r, what)
        else:
            stand(k, -w * .42, w * .42, -d * .42, d * .42, z, z + 2.8, MACHINE, ROOF)


def crest(k, r, q, z, kinds=("plant", "panels", "hut", "tanks"), step=11.0):
    """The roof of a straight house: one thing after another, a way between them."""
    nx, ny = max(1, round((q[1] - q[0]) / step)), max(1, round((q[3] - q[2]) / step))
    w, d = (q[1] - q[0]) / nx, (q[3] - q[2]) / ny
    for i in range(nx):
        for j in range(ny):
            lot(k, r, q[0] + w * (i + .5), q[2] + d * (j + .5), z, 0, w - 2, d - 2, kinds[(i * ny + j) % len(kinds)])


def along(front, back, d, f, e=.5):
    """The place a share f along a roof and e across it, and the way it lies."""
    P, Q = front(d), back(d)
    i = min(int(f * (len(P) - 1)), len(P) - 2)
    t = f * (len(P) - 1) - i
    a, b = Vector(P[i]).lerp(Vector(P[i + 1]), t), Vector(Q[i]).lerp(Vector(Q[i + 1]), t)
    w = Vector(P[i + 1]) - Vector(P[i])
    c = a.lerp(b, e)
    return c.x, c.y, math.atan2(w.y, w.x)


def vault(k, x, y, turn, long, w, h, z=Z, hue=WHITE, foot=3.0):
    """A hall under a barrel of lozenges, its ribs of white metal, glass at both ends."""
    with k.at(x, y, 0, turn):
        x0, x1 = -long / 2, long / 2
        with kept(k):
            k.barrel(x0, x1, w, z - .1, z + foot, h - foot, STONE, SHELL, WATER, k.by(12, 6, 4))
        if k.far:
            return
        m = k.by(max(3, round(long / 5)), max(2, round(long / 14)), 1)
        for j in range(m + 1):
            u, n = lerp(x0 + .3, x1 - .3, j / m), k.by(10, 6, 4)
            k.pipe([(u, (w / 2 + .15) * math.cos(PI * q / n), z + foot + (h - foot + .15) * math.sin(PI * q / n)) for q in range(n + 1)], .26, k.by(4, 3, 3), HULL)
            less(k, -1, -2)
        for e in (-1, 1):
            line(k, [(x0, e * (w / 2 + .2), z + foot), (x1, e * (w / 2 + .2), z + foot)], k.by(.09, .16, .3), hue)


def dome(k, x, y, R, h, z=Z, hue=ICE):
    """A dome of lozenges on a ring of pale stone."""
    n = k.by(24, 12, 7)
    with kept(k):
        k.lathe([(R + 1.1, z - .1), (R + 1.1, z + 1.6)], n, CAST, (x, y), top=TRIM)
        less(k, -2)
        k.lathe([(R, z + 1.5), (R * .92, z + 1.5 + h * .36), (R * .70, z + 1.5 + h * .72), (R * .38, z + 1.5 + h * .94), (0, z + 1.5 + h)], n, SHELL, (x, y))
        less(k, -1) if not k.near else None
    if not k.far:
        hem(k, ring(x, y, R + 1.25, n), z + 1.2, k.by(.10, .18, .3), hue)


# ---- The quarters ----

def gradin1(k, p, s):
    """The valley: four long houses along a street that bends like a river, two on each bank; from the street up each storey or two draws
    back, white band over white band; between them, where the street runs straight, a hall under a barrel of glass."""
    r = random.Random(s * 7 + 811)
    podium(k, ALL, Z, FULL, r, BANDS, TEAL)
    paved(k, ALL, Z)
    mid = lambda y: 7.5 * math.sin(PI * y / 52)
    n = k.by(9, 4, 2)
    with laid(k):
        for m, y0, y1, st, wall, rear, white in ((1, -48, 5, (2, 2, 2, 2, 2, 3), PIERS, WATER, HULL), (1, 13, 48, (3, 2, 2, 2), BANDS, PLATES, STONE),
                                          (-1, -48, -16, (3, 2, 2, 3), BANDS, PLATES, STONE), (-1, -8, 48, (2, 2, 2, 3, 2), PIERS, WATER, HULL)):
            ys = [lerp(y0, y1, i / n) for i in range(n + 1)]
            ys = ys if m < 0 else ys[::-1]
            front = lambda d, ys=ys, m=m: [(mid(y) + m * (9.5 + d), y) for y in ys]
            back = lambda d, ys=ys, m=m: [(m * 47.6, y) for y in ys]
            T = tiers_(4.6, st)
            house(k, r, front, back, T, wall, rear, shop=.45, white=white)
            for j, what in enumerate(("plant", "panels", "tanks", "hut", "panels")[:3 if y1 - y0 < 40 else 5]):
                g = (j + .5) / (3 if y1 - y0 < 40 else 5)
                x, y, a = along(front, back, T[-1][0], g, .55)
                lot(k, r, x, y, Z + F * T[-1][1], a, 8, 6.5, what)
        vault(k, 0, 0, math.atan(52 / (7.5 * PI)), 40, 11, 9, hue=TEAL)
        if k.far:
            return
        bridge_to(k, (mid(-34) - 11, -34), (mid(-34) + 11, -34), Z + F * 2)
        bridge_to(k, (mid(33) - 11, 33), (mid(33) + 11, 33), Z + F * 2)


def gradin2(k, p, s):
    """The bowl: three houses in a ring, their backs sheer glass along the streets, their fronts terraces that go down like the seats of a
    theatre to a round court; in the court, in a ring of water, a dome."""
    r = random.Random(s * 7 + 822)
    podium(k, ALL, Z, FULL, r, PLATES, ICE)
    paved(k, ALL, Z)

    def square_(a, h=47.4, c=22.0):
        """Where a ray meets a square with round corners."""
        u, v = abs(math.cos(a)), abs(math.sin(a))
        t = h / max(u, v)
        if min(u, v) * t > h - c:
            e = h - c
            b = e * (u + v)
            t = b + math.sqrt(b * b - 2 * e * e + c * c)
        return t * math.cos(a), t * math.sin(a)
    with laid(k):
        for a0, a1, st, wall, rear in ((-.36, 1.42, (2, 2, 2, 3), PIERS, WATER), (1.60, 3.80, (2, 2, 2, 2, 3, 2), PIERS, PLATES), (3.98, 5.74, (2, 2, 2), BANDS, WATER)):
            n = k.by(round((a1 - a0) / .17), round((a1 - a0) / .32), 3)
            A = [lerp(a1, a0, i / n) for i in range(n + 1)]
            front = lambda d, A=A: [((18 + d) * math.cos(a), (18 + d) * math.sin(a)) for a in A]
            back = lambda d, A=A: [square_(a) for a in A]
            T = tiers_(4.3, st)
            house(k, r, front, back, T, wall, rear, shop=.5, white=STONE if wall == BANDS else HULL)
            m = round((a1 - a0) / .42)
            for j in range(m):
                x, y, t = along(front, back, T[-1][0], (j + .5) / m, .55)
                lot(k, r, x, y, Z + F * T[-1][1], t, 8, 6.5, ("plant", "panels", "hut", "tanks", "panels")[j % 5])
        dome(k, 0, 0, 9.5, 7.5)


def gradin3(k, p, s):
    """The hill: a round hill of terraces that a lane has cut in two; one half climbs to the sky, the other stops half way and carries a
    house of glass."""
    r = random.Random(s * 7 + 833)
    podium(k, ALL, Z, FULL, r, STONE, HOUSE)
    paved(k, ALL, Z)
    n = k.by(16, 9, 5)
    with laid(k):
        for m, st, wall in ((-1, (2, 3, 3, 3, 2), PIERS), (1, (3, 2, 2), BANDS)):
            def front(d, m=m):
                # (Half of a square with corners as round as a pebble's.)
                b = 47.6 - d * .92
                q = []
                for i in range(n + 1):
                    t = -PI / 2 + PI * i / n
                    c, e = math.cos(t), math.sin(t)
                    q.append((m * (4 + (43.6 - d) * abs(c) ** .62), b * math.copysign(abs(e) ** .62, e)))
                return q if m > 0 else q[::-1]
            back = lambda d, m=m: [(m * 4, y) for x, y in front(d)]
            T = tiers_(6.2, st)
            house(k, r, front, back, T, wall, WATER, shop=.3, white=HULL if m < 0 else STONE)
            if m < 0:
                for y, what in ((-13, "plant"), (0, "hut"), (13, "tanks")):
                    lot(k, r, -13, y, Z + F * T[-1][1], PI / 2, 9, 9, what)
            else:
                drum(k, (20, 0), 10.5, Z + 28 - .1, Z + 48, r, WATER, False, 8)
                crest(k, r, (13, 27, -6, 6), Z + 48.2)
        if k.far:
            return
        for y, l in ((-22, 4), (4, 6), (24, 3)):
            bridge_to(k, (-4, y), (4, y), Z + F * l, 3.4, 3.8, WHITE)


def bar_(k, r, q, z0, z1, wall, end, white=HULL, shut=(0, 1)):
    """A long straight house, balconies along both its flanks, plain walls at its ends (`shut`: which, the one towards -x or -y first)."""
    x0, x1, y0, y1 = q
    with kept(k):
        k.box(*q, z0, z1 + (3 if k.far else 0), wall, ROOF)
    if k.far:
        return
    long = x1 - x0 > y1 - y0
    fl = [[(x0, y0), (x1, y0)], [(x1, y1), (x0, y1)]] if long else [[(x1, y0), (x1, y1)], [(x0, y1), (x0, y0)]]
    m = round((z1 - z0) / F)
    for w in fl:
        for i in range(1, m + 1) if k.near else range(m, 0, -2):
            with kept(k):
                balcony(k, w, z0 + F * i, 1.4, 1.0, white)
    for e, (a, b) in enumerate((((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))) if long else (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)))):
        if e not in shut:
            continue
        with k.wall(a, b):
            k.box(-1.5, math.dist(a, b) + 1.5, z0 - .3, z1 + 1.15, -.5, .5, end, TRIM)


def gradin4(k, p, s):
    """The frame: two long houses stand, two lie across them from roof to roof, one high, one low; the ends of all four go down in steps; in the
    court the town keeps its market under a barrel of glass."""
    r = random.Random(s * 7 + 844)
    podium(k, ALL, Z, FULL, r, BANDS, AMBER)
    paved(k, ALL, Z)
    with laid(k):
        for i, (x0, x1, y0, y1, hs, wall) in enumerate(((-47.6, -33, -47, 47, (6, 9, 13, 13), PIERS), (33, 47.6, 47, -47, (5, 8, 11, 11), BANDS))):
            # (Each in lengths, a stair up from one end.)
            for j, h in enumerate(hs[:3]):
                a, b = lerp(y0, y1, (0, .16, .32)[j]), lerp(y0, y1, (.16, .32, 1)[j])
                q = (x0 + .02 * j, x1 - .02 * j, min(a, b), max(a, b))
                bar_(k, r, q, Z, Z + F * h, wall, STONE, STONE, (i,) if j < 2 else (0, 1))
                if j == 2 and not k.far:
                    crest(k, r, (x0 + 1, x1 - 1, q[2] + 1, q[3] - 1), Z + F * h, ("plant", "panels", "tanks", "panels", "hut"), 13)
        bar_(k, r, (-33, 33, 20, 33), Z + 32, Z + 44, WATER, TRIM, white=STONE)
        bar_(k, r, (-33, 33, -33, -20), Z + 12, Z + 20, WATER, TRIM, white=STONE)
        vault(k, 0, -3, 0, 56, 24, 16, hue=AMBER)
        # On the open sides: a pool and a ground to play on, a low house.
        lot(k, r, -15, 41, Z, 0, 26, 11, "pool")
        lot(k, r, 15, 41, Z, 0, 24, 12, "court")
        n = k.by(6, 3, 1)
        front = lambda d: [(lerp(-28, 28, j / n), -47.5 + d) for j in range(n + 1)]
        house(k, r, front, lambda d: [(x, -37) for x, y in front(0)], [(0, 1), (4, 2)], PIERS, PIERS, white=STONE, shop=.4)
        for y in (20, -20):
            crest(k, r, (-31, 31, y + (1 if y > 0 else -12), y + (12 if y > 0 else -1)), Z + (44 if y > 0 else 20), ("panels", "plant", "pool"), 14)


def gradin5(k, p, s):
    """The cliff: three houses side by side, straight as rulers, that climb from the lane to the sky; behind them nothing but glass, and
    one great screen; before them two great barrels."""
    r = random.Random(s * 7 + 855)
    podium(k, ALL, Z, FULL, r, WATER, ROSE)
    paved(k, ALL, Z)
    with laid(k):
        for x0, x1, st, wall, rear in ((-47.4, -19, (2, 2, 2, 2, 2, 2), PIERS, PLATES), (-11.5, 16, (2, 2, 2, 2, 2, 2, 2), PIERS, WATER), (23.5, 47.4, (2, 2, 2, 2, 2), BANDS, PLATES)):
            n = k.by(4, 2, 1)
            front = lambda d, x0=x0, x1=x1: [(lerp(x0, x1, i / n), -14 + d) for i in range(n + 1)]
            back = lambda d, x0=x0, x1=x1: [(lerp(x0, x1, i / n), 46.5) for i in range(n + 1)]
            T = tiers_(7.0, st)
            house(k, r, front, back, T, wall, rear, shop=.5, white=HULL if rear == WATER else STONE)
            crest(k, r, (x0 + 1, x1 - 1, -14 + T[-1][0] + 1.5, 45), Z + F * T[-1][1])
        for x, l in ((-24.5, 43), (24.5, 43)):
            vault(k, x, -34, 0, l, 21, 15, hue=ROSE)
        with k.wall((16, 46.5), (-11.5, 46.5)):
            sheet(k, (4, Z + 20, .5), (19.5, 0, 0), (0, 28, 0), SCREEN, 4, (5, 7))


def gradin6(k, p, s):
    """The rows: three low long houses one behind the other, their fronts bent like a slow wave, lanes between them; each has its two terraces
    towards the sun and its plain back to the next; the middle one stops half way and leaves room for a hall under a barrel of glass."""
    r = random.Random(s * 7 + 866)
    podium(k, ALL, Z, FULL, r, PIERS, WHITE)
    paved(k, ALL, Z)
    with laid(k):
        for x0, x1, y0, y1, st, wall, white in ((-47.5, 47.5, -44.5, -25, (2, 2, 2), PIERS, HULL), (-47.5, -4, -11, 11, (3, 2, 3), BANDS, STONE), (-47.5, 16, 25, 47.5, (3, 3, 3), PIERS, HULL), (24, 47.5, 25, 47.5, (3, 2), BANDS, STONE)):
            n = max(1, round((x1 - x0) / k.by(8, 16, 40)))
            X = [lerp(x0, x1, j / n) for j in range(n + 1)]
            front = lambda d, X=X, y0=y0: [(x, y0 + d + 3.0 * math.sin(PI * x / 31 + y0 * .03)) for x in X]
            back = lambda d, X=X, y1=y1: [(x, y1) for x in X]
            T = tiers_(4.6, st)
            house(k, r, front, back, T, wall, PLATES if wall == BANDS else PIERS, white=white, shop=.35)
            crest(k, r, (x0 + 1, x1 - 1, y0 + T[-1][0] + 3.4, y1 - 1), Z + F * T[-1][1], ("plant", "panels", "hut", "panels", "tanks"), 12)
        vault(k, 25, 0, 0, 45, 20, 15, hue=WHITE)
