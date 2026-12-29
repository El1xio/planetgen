"""The city's own style: the homes in steps, six megablocks that stand for one another in the quarters where people live (sortes.py: gradin1
to gradin6). They are built as all the rest of this city (recettes_faille_blocs.py): calm masses of pale carved stone, clefts lined with
bronze and lit from below, ribs that leave a wall and come down on the next, vaults and domes of blue glass. What makes them homes: they go up
in few, tall tiers, each two or three storeys behind an arcade, a floor of loggias across its arches; along its terrace a gallery of glass
leans on the tier above, or water lies there. Six figures: a valley with a vault of glass at its bottom, a round of terraces that climbs as it
turns, a hill of rings under a dome, a long house on great arches with wings on both sides, a slope with a cascade of vaults down its middle,
five vaulted houses side by side that step down in turn to one street and to the other."""
import math
from kit import (BANDS, DECK, LAMP, PI, PIERS, ROOF, SHELL, STONE, TRIM, curve, lerp, rect, ring)
from mathutils import Matrix
from grammaire import (SINK, basin, cleft, clutter, gangway, glass_house, rib_hall, skylight, span, stratum)
from recettes_faille_blocs import arc, block, bow, front, on, windows
from recettes_faille_quartiers import loose
from recettes_acier import kept

Z = 26.0  # the floor the homes stand on, over the streets
OUT = 1.3  # how far an eave sticks out


# ---- Words ----

def mass(k, o, z0, z1, top=ROOF):
    """A tier: calm stone on any outline, sunk in what bears it."""
    with k.heap("body"):
        k.prism(o, z0 - 2, z1, k.by(STONE, PIERS, PIERS), top, TRIM)


def section(k, x0=0.0):
    """In the frame of a wall: (how far behind it, height), drawn out along the wall."""
    return k.frame(Matrix(((0, 0, 1, x0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1))))


def eave(k, a, b, z, out=OUT, up=0.9, ends=(0.0, 0.0)):
    """The edge of a terrace: a ledge with its drip, and the low wall one leans on."""
    if k.far:
        return
    l = math.dist(a, b)
    p = [(0.5, z - 1.9), (0.5, z + up), (-out, z + up), (-out, z - 0.9), (-out * 0.45, z - 1.9)]
    with loose(k), kept(k), k.wall(a, b), section(k, -ends[0]):
        k.plate(p if k.near else [p[0], p[1], p[2], (-out, z - 1.4)], 0, l + ends[0] + ends[1], STONE, STONE)


def homes(k, a, b, z0, z1, kind, ends=1.2, lip=True, reach=(0.0, 0.0), out=OUT):
    """The front of a tier, from a to b (left to right from outside): an arcade with a floor of loggias across it (arches), tall windows
    between blades (tall), two rows of deep loggias (loggias); its eave over it."""
    l = math.dist(a, b)
    if k.near and l > 5:
        top, mid = z1 - 2.6, lerp(z0, z1 - 2.6, 0.52)
        if kind == "arches":
            windows(k, a, b, z0 + 0.4, top, 7.6, 2.5, 0.66, ends=ends, arched=True)
        elif kind == "tall":
            if z1 - z0 > 24:
                windows(k, a, b, z0 + 1.4, mid - 1.6, 5.6, 1.9, 0.5, ends=ends)
                windows(k, a, b, mid + 1.6, top, 5.6, 1.9, 0.5, ends=ends)
            else:
                windows(k, a, b, z0 + 1.4, top, 5.6, 1.9, 0.5, ends=ends)
        else:
            windows(k, a, b, z0 + 0.4, mid - 0.9, 8.4, 2.5, 0.74, ends=ends)
            windows(k, a, b, mid + 0.5, top, 8.4, 2.5, 0.74, ends=ends)
        if kind != "tall":
            # The upper floor of the homes, a balcony all along.
            with loose(k), k.wall(a, b):
                k.box(ends, l - ends, mid - 0.7, mid + 0.35, -2.6, 0.55, STONE, DECK)
    if lip:
        eave(k, a, b, z1, out, ends=reach)


def lean(wide, h, z, n):
    """The section of a gallery that leans on a wall."""
    return [(0.4, z - SINK), (0.4, z + h)] + [(-wide * math.sin(PI / 2 * i / n), z + h * math.cos(PI / 2 * i / n) - (SINK if i == n else 0)) for i in range(n + 1)]


def gallery(k, a, b, z, wide, h, every=7.0):
    """A gallery of glass along the foot of a wall: a quarter of a vault, its hoops of bronze."""
    if k.far:
        return
    l, n = math.dist(a, b), k.by(6, 3, 2)
    o = lean(wide, h, z, n)
    with loose(k), kept(k), k.wall(a, b):
        with section(k):
            k.plate(o[:1] + o[2:], 0, l, SHELL, BANDS, [0] + [1] * n + [0])
        m = max(2, round(l / k.by(every, every * 2.4, 99)))
        for i in range(m + 1):
            x = lerp(0.5, l - 0.5, i / m)
            way = [(x, y + 0.25 * y / h if y > z + 1 else y, -q * 1.0 + 0.35) for q, y in o[2:]]
            k.beam(way if k.near else way[::3] if n == 3 else way, k.by(0.8, 1.1, 1), 1.0, TRIM, (1, 0, 0))


def leap(k, a, b, x, z0, z1, back, land, w=1.15, t=1.9):
    """A rib that climbs the wall from a to b at x, leaves it at the eave (z1) and comes down on the next one, `back` behind and at `land`."""
    if k.far:
        return
    p = [(x, z0 - 0.4, 0.9), (x, z1 - 4.5, 1.7), (x, z1 + 1.8, 1.5), (x, lerp(z1, land, 0.7) + 2.6, -back * 0.3), (x, land + 1.2, -back * 0.72), (x, land, -back - 0.3)]
    q = p[:1] + curve(p[1:], 7) if k.near else [p[0], p[2], p[3], p[5]]
    with loose(k), kept(k), k.wall(a, b):
        k.beam(q, w, [lerp(t, t * 0.6, i / (len(q) - 1)) for i in range(len(q))], TRIM, (1, 0, 0))


def vault(k, p, z, spring, rise, every=7.0, along=None, hoops=True, body=False):
    """A barrel of blue glass on low walls of stone, its ends glazed, hoops of bronze round it. along: "x" or "y"."""
    w, d = p[1] - p[0], p[3] - p[2]
    x = along == "x" or along is None and w >= d
    l, s = (w, d) if x else (d, w)
    n = k.by(10, 6, 3)
    rise += k.by(0, 0.4, 1.0)
    with k.at((p[0] + p[1]) / 2, (p[2] + p[3]) / 2, 0, 0 if x else PI / 2):
        if body:
            with k.heap("body"):
                k.barrel(-l / 2, l / 2, s, z - SINK, z + spring, rise, STONE, SHELL, BANDS, n)
        else:
            with loose(k), kept(k):
                k.barrel(-l / 2, l / 2, s, z - SINK, z + spring, rise, STONE, SHELL, BANDS, n)
        if k.far or not hoops:
            return
        m = max(1, round(l / k.by(every, every * 2.6, 99)))
        with loose(k), kept(k):
            for i in range(m + 1):
                u = lerp(-l / 2 + 0.4, l / 2 - 0.4, i / m)
                c = [(u, (s / 2 + 0.35) * math.cos(PI * j / n), z + spring + (rise + 0.35) * math.sin(PI * j / n)) for j in range(0, n + 1, k.by(1, 2, 1))]
                k.beam([(u, s / 2 + 0.35, z - 0.2), *c, (u, -s / 2 - 0.35, z - 0.2)], k.by(1.0, 1.4, 1), 1.3, TRIM, (1, 0, 0))


def dome(k, x, y, r, z, wall, rise, ribs=8, seat=True):
    """A dome of glass on a drum with its ring of bronze, ribs that meet under a small lantern."""
    n = k.by(16, 8, 5)
    m = k.by(5, 3, 2)
    prof = [(r * math.cos(PI / 2 * i / m), z + wall + rise * math.sin(PI / 2 * i / m)) for i in range(m)] + [(0, z + wall + rise)]
    if k.lod == 1 and r <= 6:
        with k.heap("body"):
            return k.lathe([(0, z - SINK), (r, z - SINK), *prof], n, [TRIM, BANDS, SHELL], (x, y), turn=PI / n)
    with loose(k), kept(k):
        if k.far:
            return k.lathe([(0, z - 1), (r, z - 1), *prof], n, [TRIM, PIERS, SHELL], (x, y), turn=PI / n)
        k.lathe([(0, z - SINK), (r, z - SINK), *prof], n, [TRIM, BANDS, SHELL], (x, y), turn=PI / n)
        if seat and (k.near or r > 6):
            k.hoop([(r - 0.4, z - SINK), (r + 1.0, z - SINK), (r + 1.0, z + 0.9), (r - 0.4, z + 0.9)], n, STONE, (x, y))
        k.hoop([(r - 0.3, z + wall - 0.9), (r + 0.8, z + wall - 0.9), (r + 0.8, z + wall + 0.5), (r - 0.3, z + wall + 0.5)], n, TRIM, (x, y))
        if not k.near:
            ribs = ribs // 2 if r > 6 else 0
        for i in range(ribs):
            a = 360 * i / ribs + 10
            k.beam([(*on((x, y), q * 1.02 + 0.1, a), h + 0.25) for q, h in prof], min(1.2, r * 0.09), min(1.3, r * 0.1), TRIM)
        if k.near or r > 6:
            k.lathe([(0, z + wall + rise - 0.6), (r * 0.2, z + wall + rise - 0.6), (r * 0.2, z + wall + rise + r * 0.14), (0, z + wall + rise + r * 0.24)], 6, [TRIM, BANDS, TRIM], (x, y))


def bank(k, runs, fronts, tops, back, z0=Z, kinds=("arches", "loggias", "arches"), glass=(), ribs=(), flanks=None, wide=6.5, out=OUT):
    """One slope of homes, in its frame: it climbs along +y and looks at -y. runs: its stretches along x; fronts, tops: where each tier begins
    and how high it goes; glass: terraces with a gallery; ribs: where, along x, ribs leap from tier to tier; flanks: what its two ends are (left,
    right): None (something stands there) or "court"."""
    if k.far:
        # (Two steps of it.)
        m = (len(fronts) + 1) // 2
        runs, fronts, tops = [(runs[0][0], runs[-1][1])], (fronts[0], fronts[m]), (tops[m - 1], tops[-1])
    n = len(fronts)
    for x0, x1 in runs:
        for i in range(n):
            y, z, t = fronts[i], z0 if i == 0 else tops[i - 1], tops[i]
            mass(k, rect(x0, x1, y, back), z, t)
            a, b = (x0, y), (x1, y)
            homes(k, a, b, z, t, kinds[i % len(kinds)], out=out)
            if i + 1 < n:
                deep = fronts[i + 1] - y
                if i in glass and x1 - x0 > 8:
                    gallery(k, (x0 + 1.2, fronts[i + 1]), (x1 - 1.2, fronts[i + 1]), t, min(wide, deep * 0.55), min(6.8, (tops[i + 1] - t) * 0.56))
                for x in ribs[::k.by(1, 2, 1)]:
                    if x0 + 1 < x < x1 - 1:
                        leap(k, a, b, x - x0, z, t, deep, t + (tops[i + 1] - t) * 0.62)
            for f, side in zip(flanks or (), (0, 1)):
                if f == "court" and (x0, x1)[side] == (runs[0][0], runs[-1][1])[side]:
                    e = fronts[i + 1] if i + 1 < n else back
                    q = ((x0, e), (x0, y)) if side == 0 else ((x1, y), (x1, e))
                    if e - y > 3:
                        homes(k, *q, z0 if i else z, t, "tall", 1.4)


def street(k, a, b, top, seed, ribs=0, plain=False):
    """What a side of the block shows the street, up to its roof."""
    l = math.dist(a, b)
    if k.near and not plain and (ribs or l > 45):
        return front(k, a, b, 18, top, seed, ribs, True)
    homes(k, a, b, 18, top, "tall", 2.8)
    if k.near and l > 8:
        with loose(k), kept(k), k.wall(a, b):
            for x in (1.3, l - 1.3):
                k.box(x - 1.2, x + 1.2, 2, top - 1.6, -0.3, 2.0, STONE)


# ---- The blocks ----

def gradin1(k, p, s):
    """The valley: two banks of homes, three tiers each, face each other over a long vault of glass and its water; great ribs fly over it from
    one bank to the other, a cleft goes through each."""
    block(k, Z)
    west, wt = (9.0, 20.0, 31.0), (40.0, 54.0, 68.0)
    east, et = (10.0, 21.5, 33.0), (37.0, 48.0, 59.0)
    with k.at(turn=PI / 2):
        bank(k, [(-50, 8), (13, 50)], west, wt, 50, glass=(0,), ribs=(-40, -20, 0, 24, 40))
    with k.at(turn=-PI / 2):
        bank(k, [(-50, 15), (20, 50)], east, et, 50, kinds=("loggias", "arches", "tall"), glass=(1,), ribs=(-38, -18, 2, 30))
    cleft(k, (-54, -8, 8, 13), Z, wt[2], 16)
    cleft(k, (9, 54, -20, -15), Z, et[2], 16)
    street(k, (-50, 50), (-50, 13.4), wt[2], s + 1, 1)
    street(k, (-50, 7.6), (-50, -50), wt[2], s + 2, 2)
    street(k, (50, -50), (50, -20.4), et[2], s + 3, 1)
    street(k, (50, -14.6), (50, 50), et[2], s + 4, 1)
    for y, d in ((-50, 1), (50, -1)):
        for e, tops, q in ((west, wt, -1), (east, et, 1)):
            for i in range(3):
                u, v = q * e[i], q * (e[i + 1] if i < 2 else 50)
                u, v = min(u, v), max(u, v)
                a, b = ((u, y), (v, y))[::d]
                if i == 2:
                    street(k, a, b, tops[i], s + 10 + int(d) + q, 0)
                else:
                    homes(k, a, b, 18, tops[i], "tall", 1.0)
    # The bottom: a vault of glass between two waters.
    vault(k, (-5.5, 5.5, -27, 27), Z, 1.6, 6.0, 6.0)
    basin(k, rect(-5.5, 6.5, -47, -31), Z)
    basin(k, rect(-5.5, 6.5, 31, 47), Z)
    # Over it.
    for y in (-36, -5, 33) if not k.far else ():
        with loose(k), kept(k):
            for t in (-1.6, 1.6) if k.near else (0,):
                bow(k, (-19.6, y + t, 50), (21.0, y + t, 44), 13, 1.2, 2.0)
    if not k.far:
        gangway(k, (-20, -5), (21.6, -5), 42.4, 5.0)
        span(k, (-20.5, 34), (22, 34), 40.6, 3.6)
    # The roofs.
    rib_hall(k, (-48, -33, -47, 4), wt[2], 10.5, 7.0)
    rib_hall(k, (-48, -33, 17, 47), wt[2], 8.5, 7.0)
    stratum(k, (35, 49, -12, 18), et[2], et[2] + 5)
    if not k.far:
        skylight(k, (37, 47, -9, 15), et[2] + 5, 5)
        clutter(k, (36, 49, 22, 48), et[2], 7, 3.2, s + 21)
    dome(k, 42, -35, 7.5, et[2], 3.0, 6.5)


def sector(a0, a1, r, n, c, half=50.0):
    """What is left of the square outside a round, between two angles (degrees): its outline, and its sides on the streets."""
    def ray(a):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        t = min(((half if x > 0 else -half) - c[0]) / x if abs(x) > 1e-6 else 1e9, ((half if y > 0 else -half) - c[1]) / y if abs(y) > 1e-6 else 1e9)
        return c[0] + t * x, c[1] + t * y
    corners = sorted((math.degrees(math.atan2(y - c[1], x - c[0])) + 360 * j, (x, y)) for x in (-half, half) for y in (-half, half) for j in (-1, 0, 1))
    outer = [ray(a0)] + [q for a, q in corners if a0 + 0.5 < a < a1 - 0.5] + [ray(a1)]
    return [on(c, r, lerp(a1, a0, i / n)) for i in range(n + 1)] + outer, list(zip(outer, outer[1:]))


def gradin2(k, p, s):
    """The round: terraces go down on three sides to a round court with a dome of glass in its water; from cleft to cleft the homes go higher as
    they turn, and the last ends in a cliff over the gate."""
    block(k, Z)
    c, R = (1.0, -3.0), (19.0, 28.5, 38.0)
    parts = ((-56, 27, (35.0, 44.0, 53.0)), (27, 119, (38.0, 49.0, 60.0)), (119, 236, (41.0, 55.0, 69.0)))
    for j, (a0, a1, tops) in enumerate(parts):
        for i in range(3) if not k.far else (0, 2):
            n = k.by(max(5, round((a1 - a0) * math.radians(R[i]) / 6.6)), 5, 2)
            o, sides = sector(a0, a1, R[i], n, c)
            z = Z if i == 0 else tops[i - 1] - (tops[1] - tops[0]) * k.far
            mass(k, o, z, tops[i])
            if k.far:
                continue
            u0, u1 = a0 + 150 / R[i], a1 - 150 / R[i]
            if k.near:
                for m in range(n):
                    v0, v1 = lerp(a0, a1, m / n), lerp(a0, a1, (m + 1) / n)
                    if v0 > u0 - 1 and v1 < u1 + 1:
                        q = on(c, R[i], v1), on(c, R[i], v0)
                        l = math.dist(*q)
                        windows(k, *q, z + 0.4, tops[i] - 2.6, l, 2.5, 0.64, arched=i != 1)
                with loose(k):
                    mid = lerp(z, tops[i] - 2.6, 0.52)
                    arc(k, c, [(R[i] - 0.5, mid - 0.7), (R[i] + 2.6, mid - 0.7), (R[i] + 2.6, mid + 0.3), (R[i] - 0.5, mid + 0.3)], u0, u1, n, [STONE, STONE, DECK, STONE])
            e = tops[i]
            with loose(k), kept(k):
                arc(k, c, [(R[i] - OUT, e - 1.2), (R[i] + 0.6, e - 1.9), (R[i] + 0.6, e + 0.9), (R[i] - OUT, e + 0.9)], u0 - 1, u1 + 1, n, STONE)
                if i < 2 and (i + j) % 2 == 0:
                    # A gallery of glass that leans on the tier above.
                    w, h, m = 5.2, 5.6, k.by(6, 3, 1)
                    q = [(R[i + 1] + 0.4 - (w + 0.4) * math.sin(PI / 2 * t / m), e + h * math.cos(PI / 2 * t / m) - (SINK if t == m else 0)) for t in range(m + 1)]
                    arc(k, c, [(R[i + 1] + 0.4, e - SINK), *q], u0 + 2, u1 - 2, n, [BANDS] + [SHELL] * m + [TRIM])
                    f = max(k.by(3, 2, 1), round((u1 - u0) / k.by(15, 40, 1)))
                    for t in range(f + 1):
                        k.beam([(*on(c, r - 0.3, lerp(u0 + 2.6, u1 - 2.6, t / f)), z_ + 0.2) for r, z_ in q], k.by(0.8, 1.1, 1), 1.0, TRIM)
            for t in range(k.by(5, 2, 0)):
                # Ribs, from tier to tier.
                a = lerp(u0 + 3, u1 - 3, t / k.by(4, 1, 1))
                if i < 2 and (i + j) % 2:
                    r0, r1, land = R[i], R[i + 1], lerp(e, tops[i + 1], 0.62)
                    way = [(r0 - 0.9, z), (r0 - 1.7, e - 4), (r0 - 1.5, e + 1.8), (lerp(r0, r1, 0.35), land + 1.4), (lerp(r0, r1, 0.75), land + 1.0), (r1 + 0.3, land)]
                    way = way[:1] + curve(way[1:], 7) if k.near else way[::2] + way[-1:]
                    with loose(k), kept(k):
                        k.beam([(*on(c, r, a), z_) for r, z_ in way], 1.15, [lerp(1.9, 1.2, m / (len(way) - 1)) for m in range(len(way))], TRIM)
        # Its outer walls.
        for i, (a, b) in enumerate(sides if not k.far else ()):
            if math.dist(a, b) > 5:
                street(k, a, b, tops[2], s + 5 * j + i, 1 if i else 0, math.dist(a, b) < 60)
        # On its roof, along the round: a vault of glass and its hoops.
        if j and not k.far:
            z, m = tops[2], k.by(round((a1 - a0) / 7), 5, 2)
            q = [(41.0, z - SINK), (47.6, z - SINK)] + [(44.3 + 3.3 * math.cos(PI * t / 6), z + 1.0 + 4.0 * math.sin(PI * t / 6)) for t in range(0, 7, k.by(1, 3, 3))]
            b0, b1 = a0 + 8, a1 - 8
            if not k.near:
                with k.heap("body"):
                    arc(k, c, q, b0, b1, m, [TRIM, STONE] + [SHELL] * (len(q) - 3) + [STONE])
            with loose(k), kept(k):
                if k.near:
                    arc(k, c, q, b0, b1, m, [TRIM, STONE] + [SHELL] * (len(q) - 3) + [STONE])
                f = k.by(round((b1 - b0) / 11), 3, 1)
                for t in range(f + 1):
                    k.beam([(*on(c, 44.3 + (r - 44.3) * 1.12, lerp(b0 + 0.6, b1 - 0.6, t / f)), z_ + (0.35 if z_ > z + 1 else 0)) for r, z_ in q[1:] + q[:1]], 0.9, 1.0, TRIM)
    for a, t0, t1 in ((27, 53.0, 60.0), (119, 60.0, 69.0)):
        with k.at(*c, 0, math.radians(a)):
            cleft(k, (R[0] - 2, 75, -2.4, 2.4), Z, t1, 14, top=t0, deep=24)
    # The gate: two cliffs, and the ribs that join them over the stairs.
    for a, tops, d in ((-56, parts[0][2], 1), (236, parts[2][2], -1)):
        for i in range(3):
            q = [on(c, r, a) for r in (R[i], R[i + 1] if i < 2 else 55)]
            if i == 2:
                f = (-50 - c[1]) / math.sin(math.radians(a))
                q[1] = on(c, f, a)
            if math.dist(*q) > 6:
                homes(k, *q[::-d], Z, tops[i], "tall", 1.2)
    if not k.far:
        with loose(k), kept(k):
            for r in (30, 34, 38) if k.near else (34,):
                bow(k, (*on(c, r, 235), 50), (*on(c, r, -55), 40), 12, 1.3, 2.0, 0.42)
    # The court.
    basin(k, ring(*c, 14.5, k.by(16, 10, 6)), Z)
    dome(k, *c, 8.6, Z, 6.0, 8.6, 10)
    if k.far:
        with k.heap("body"):
            k.box(-46, -38, -40, 44, 67, 73.5, PIERS, SHELL)
            k.box(-38.5, 40, 38, 46, 58, 65, PIERS, SHELL)
    for x, y, r, z in ((43.6, 43.6, 4.4, 60.0), (-43.4, 43.4, 4.6, 69.0), (43.6, -43.6, 5.0, 53.0), (-43.4, -43.4, 5.0, 69.0)) if not k.far else ():
        dome(k, x, y, r, z, 2.4, 4.0, 6)
    if not k.far:
        clutter(k, (41, 49, -34, 14), 53.0, 6, 3, s + 31, False)


def gradin3(k, p, s):
    """The hill: rings of homes one on the other under a dome of glass, split in three by clefts; ribs climb it from the deck to the dome."""
    block(k, Z)
    for i in range(4) if k.near else ():
        c = rect(-50, 50, -50, 50)
        front(k, c[i], c[(i + 1) % 4], 12, Z, s + i, 0, True)
    R, T = (48.6, 36.0, 24.0), (40.0, 54.5, 67.5)
    cuts = (38, 157, 282)
    N = [k.by(round(2 * PI * r / 7.6), (16, 14, 12)[i], 8) for i, r in enumerate(R)]
    for i in range(3):
        n, z = N[i], Z if i == 0 else T[i - 1]
        with k.heap("body"):
            k.prism(ring(0, 0, R[i] + (2.0 if i == 2 and k.far else 0), n, PI / n if n < 10 else 0), z - 2, T[i], k.by(STONE, PIERS, PIERS), ROOF, TRIM)
        if k.far:
            continue
        clear = lambda a, more: all(abs((a - q + 180) % 360 - 180) > math.degrees((2.6 + more) / R[i]) for q in cuts)
        if k.near:
            for m in range(n):
                a0, a1 = 360 * m / n, 360 * (m + 1) / n
                if clear((a0 + a1) / 2, 3.4):
                    windows(k, on((0, 0), R[i], a0), on((0, 0), R[i], a1), z + 0.4, T[i] - 2.6, 7.6, 2.4, 0.64, arched=i != 1)
        for j, q in enumerate(cuts):
            gap = math.degrees(3.0 / R[i])
            a0, a1 = q + gap, (cuts + (cuts[0] + 360,))[j + 1] - gap
            m = max(2, round((a1 - a0) / k.by(max(7.5, 360 / n), 30, 90)))
            with loose(k), kept(k):
                e = T[i]
                arc(k, (0, 0), [(R[i] - 0.7, e - 1.9), (R[i] + OUT, e - 1.2), (R[i] + OUT, e + 0.9), (R[i] - 0.7, e + 0.9)], a0, a1, m, STONE)
                if k.near:
                    h = lerp(z, e - 2.6, 0.52)
                    arc(k, (0, 0), [(R[i] - 2.6, h - 0.7), (R[i] + 0.5, h - 0.7), (R[i] + 0.5, h + 0.3), (R[i] - 2.6, h + 0.3)], a0, a1, m, [STONE, STONE, DECK, STONE])
                if i < 2 and (i + j) % 3 == 0:
                    r, w, h, u = R[i + 1], 6.0, 6.2, k.by(6, 3, 1)
                    o = [(r - 0.5, e - SINK)] + [(r - 0.5 + (w + 0.5) * math.sin(PI / 2 * t / u), e + h * math.cos(PI / 2 * t / u) - (SINK if t == u else 0)) for t in range(u, -1, -1)]
                    arc(k, (0, 0), o, a0 + 3, a1 - 3, m, [TRIM] + [SHELL] * u + [BANDS])
                    f = max(3, round((a1 - a0) / k.by(12, 30, 1)))
                    for t in range(f + 1):
                        k.beam([(*on((0, 0), q_ + 0.3, lerp(a0 + 3.6, a1 - 3.6, t / f)), y + 0.2) for q_, y in o[1:]], k.by(0.8, 1.1, 1), 1.0, TRIM)
    for q in cuts if not k.far else cuts[:1]:
        with k.at(0, 0, 0, math.radians(q)):
            cleft(k, (20.5, 56, -2.6, 2.6), Z, T[2], 18, top=T[1], deep=14)
    # Its ribs: each climbs from ring to ring.
    for q, r in zip(cuts, (119, 125, 116)) if not k.far else ():
        for f in (0.16, 0.5, 0.84) if k.near else (0.16, 0.84):
            a = q + r * f
            for i in range(2):
                z, e, land = Z if i == 0 else T[i - 1], T[i], lerp(T[i], T[i + 1], 0.62)
                r0, r1 = R[i], R[i + 1]
                way = [(r0 + 0.9, z - 0.3), (r0 + 1.7, e - 4), (r0 + 1.5, e + 1.8), (lerp(r0, r1, 0.35), land + 1.4), (lerp(r0, r1, 0.75), land + 1.0), (r1 - 0.3, land)]
                way = way[:1] + curve(way[1:], 7) if k.near else way[::2] + way[-1:]
                with loose(k), kept(k):
                    k.beam([(*on((0, 0), u, a), y) for u, y in way], 1.4, [lerp(2.4, 1.4, m / (len(way) - 1)) for m in range(len(way))], TRIM)
    dome(k, 0, 0, 18.6, T[2], 2.6, 13.0, 12)
    # The corners of the deck: waters, small vaults, a lantern.
    if not k.far:
        basin(k, [(-48, -48), (-30, -48), (-48, -30)], Z)
        basin(k, [(48, 48), (30, 48), (48, 30)], Z)
        dome(k, 42.5, -42.5, 5.0, Z, 4.0, 4.6, 6)
        glass_house(k, -42.5, 42.5, 4.2, Z, 47, 6, 0.3, 0.3)


def gradin4(k, p, s):
    """The house on arches: a long vault from street to street, borne by arches as high as twelve storeys; wings of homes step down from it on both
    sides, and between them one sees through, from court to court."""
    block(k, Z)
    H, w = 62.0, 11.0
    wings = ((-50, -28), (-9.0, 9.0), (30, 50))
    mass(k, rect(-50, 50, -w, w), Z, H)
    holes = ((-28, -9.0), (9.0, 30))
    if not k.far:
        with k.heap("cut"), k.wall((-50, -w), (50, -w)):
            for x0, x1 in holes:
                k.arch((x0 + x1) / 2 + 50, x1 - x0 - 2.4, Z, 54, -2 * w - 1, 1.0, STONE, TRIM, n=k.by(12, 6, 3))
    else:
        with k.heap("cut"):
            for x0, x1 in holes:
                k.box(x0 + 1.2, x1 - 1.2, -w - 1, w + 1, Z, 50, PIERS, TRIM)
    # Archivolts of bronze, and the light in the arches.
    for x0, x1 in holes if not k.far else ():
        c, r = (x0 + x1) / 2, (x1 - x0) / 2 - 1.2
        n = k.by(12, 6, 3)
        with loose(k), kept(k):
            for y in (-w - 0.5, w + 0.5):
                k.beam([(c - r - 0.2, y, Z - 0.2)] + [(c - (r + 0.2) * math.cos(PI * i / n), y, 54 - r + (r + 0.2) * math.sin(PI * i / n)) for i in range(n + 1)] + [(c + r + 0.2, y, Z - 0.2)], 1.6, 1.9, TRIM, (0, 1, 0))
            if k.near:
                for y in (-3.5, 3.5):
                    k.box(c - 0.4, c + 0.4, y - 1.6, y + 1.6, 53.4, 54.3, LAMP)
    # The wings. (north, south): where their tiers begin, from the street.
    shapes = (((-49.6, -31), (39.0, 53.0), (0,)), ((-43, -26), (41.0, 54.0), ()), ((-49.6, -29), (42.0, 56.0), (0,)))
    for turn, order in ((0.0, (0, 1, 2)), (PI, (1, 2, 0))):
        for j, i in enumerate(order):
            fronts, tops, glass = shapes[i]
            x0, x1 = wings[j] if not turn else (-wings[j][1], -wings[j][0])
            left, right = "court", "court"
            if k.far:
                with k.heap("body"), k.at(turn=turn):
                    k.loft([(rect(x0, x1, fronts[0], 1), Z - 1), (rect(x0, x1, fronts[0], 1), tops[0]), (rect(x0, x1, fronts[1], 1), tops[1])], [PIERS, ROOF], ROOF, TRIM)
                continue
            with k.at(turn=turn):
                m = (x0 + x1) / 2
                bank(k, [(x0, x1)], fronts, tops, -w + 0.5, kinds=(("arches", "loggias", "arches"), ("loggias", "arches", "tall"))[(i + j) % 2], glass=glass, wide=9.0, ribs=(m - (x1 - x0) * 0.3, m + (x1 - x0) * 0.3), flanks=(left, right))
    # The long house over them: its two walls, its roof.
    for a, b in (((-50, -w), (50, -w)), ((50, w), (-50, w))):
        homes(k, a, b, 54.6, H, "tall", 1.6, out=1.8)
    street(k, (50, -w), (50, w), H, s + 3, 0)
    street(k, (-50, w), (-50, -w), H, s + 4, 0)
    if k.far:
        vault(k, (-49.5, 49.5, -8.6, 8.6), H, 2.0, 9.6, body=True)
    else:
        vault(k, (-49.5, -3, -8.6, 8.6), H, 2.0, 9.6, 7.0)
        vault(k, (4.5, 49.5, -8.6, 8.6), H, 2.0, 9.6, 7.0)
        glass_house(k, 0.8, 0, 3.2, H, 80, 6, 0.3, 0.3)
    # The courts.
    if not k.far:
        for x0, x1 in holes:
            basin(k, rect(x0 + 3, x1 - 3, -40, -16), Z)
            vault(k, (x0 + 4.5, x1 - 4.5, 16, 42), Z, 1.6, 5.4, 6.0)
        gangway(k, (-28.6, 30), (-8.6, 30), 38, 4.4)
        span(k, (8.6, -28), (30.4, -28), 39, 3.4)


def gradin5(k, p, s):
    """The slope: three tall tiers from one street up to the other, cut in three by clefts; down its middle comes a cascade of glass vaults."""
    block(k, Z)
    sides_ = (((-50, -17.4), (-49.8, -26, -2), (41.0, 57.5, 74.0)), ((17.4, 50), (-44, -19, 5), (38.0, 53.0, 68.0)))
    for j, (run, fronts, tops) in enumerate(sides_):
        x0, x1 = run
        m = (x0 + x1) / 2
        bank(k, [run], fronts, tops, 50, kinds=("arches", "loggias", "arches") if j == 0 else ("loggias", "arches", "tall"), glass=(j,), ribs=(m - 10, m + 10), wide=9.0)
        # Its other end, on the street.
        x, d = (x0, -1) if j == 0 else (x1, 1)
        for i in range(3):
            u, v = fronts[i], (fronts + (50,))[i + 1]
            a, b = ((x, u), (x, v))[::d]
            if i == 2:
                street(k, a, b, tops[i], s + 7 + j, 1)
            else:
                homes(k, a, b, 18, tops[i], "tall", 1.4)
        street(k, *((x1, 50), (x0, 50)), tops[2], s + 3 + j, 2)
        if not k.far:
            # Water on the other terraces.
            i = 1 - j
            basin(k, rect(x0 + 7, x1 - 7, fronts[i] + 7, fronts[i + 1] - 5), tops[i])
        z, y = tops[2], fronts[2]
        rib_hall(k, (x0 + 2.5, x1 - 2.5, y + 5, y + 22), z, 10.5, 7.0)
        if not k.far and j == 0:
            clutter(k, (x0 + 2, x1 - 2, y + 25, 48), z, 7, 3.4, s + 21)
        elif not k.far:
            clutter(k, (x0 + 2, x1 - 2, y + 25, 48), z, 6, 3, s + 22, False)
    # The cascade.
    w, steps = 12.4, ((-47, 36.0), (-20, 52.5), (7, 69.0))
    for i, (y, t) in enumerate(steps):
        e = steps[i + 1][0] if i < 2 else 50
        mass(k, rect(-w, w, y, 50), Z if i == 0 else steps[i - 1][1], t)
        vault(k, (-w + 0.6, w - 0.6, y + 0.4, e + (0.5 if i < 2 else -0.6)), t, 0.8, 10.6, 6.6, "y")
        if k.near and i == 0:
            homes(k, (-w, y), (w, y), Z, t, "arches", lip=False)
    if k.far:
        with k.heap("cut"):
            k.box(-17.4, -12.4, -54, 54, 34, 90, TRIM)
    else:
        for x, t in ((-14.9, 69.0), (14.9, 68.0)):
            cleft(k, (x - 2.5, x + 2.5, -54, 54), Z, t, 14, deep=36)
        street(k, (w, 50), (-w, 50), 69.0, s + 9, 0)


def gradin6(k, p, s):
    """The five houses: long, narrow, side by side, a lit cleft between each and the next; each steps down from its high vault to a low terrace,
    one to the south, the next to the north."""
    block(k, Z)
    w, gap = 15.6, 5.5
    tops = ((70.0, 56.0, 42.0), (63.0, 50.0, 38.0), (75.0, 60.0, 45.0), (66.0, 53.0, 40.0), (72.0, 57.0, 43.0))
    cutsy = ((6, -24), (0, -28), (10, -20), (3, -26), (-2, -30))
    for i in range(5):
        x0 = -50 + i * (w + gap)
        x1, d = x0 + w, 1 if i % 2 == 0 else -1
        (hi, mi, lo), (y1, y2) = tops[i], cutsy[i]
        with k.at((x0 + x1) / 2, 0, 0, 0 if d > 0 else PI):
            q = w / 2
            if k.far:
                with loose(k), kept(k):
                    with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                        k.plate([(-50, Z), (50, Z), (50, hi), (y1 - 6, hi), (y1 - 6, lo + 4), (-50, lo + 4)], -q, q, PIERS, PIERS, None, ROOF)
                vault(k, (-q + 0.7, q - 0.7, y1 - 4, 49.4), hi, 1.6, 7.6, 6.6, "y")
                continue
            for u, v, z, t in ((-50, 50, Z, lo), (y2, 50, lo, mi), (y1, 50, mi, hi)):
                mass(k, rect(-q, q, u, v), z, t)
            # Its three fronts: a great arch of windows in each.
            for j, (y, z, t) in enumerate(((-50, 18, lo), (y2, lo, mi), (y1, mi, hi))):
                if k.near:
                    c, r = q, q - 1.9
                    with k.heap("cut"), k.wall((-q, y), (q, y)):
                        k.arch(c, 2 * r, z + 0.5, t - 1.9, -2.8, 0.6, STONE, BANDS, n=10)
                    with loose(k), k.wall((-q, y), (q, y)):
                        for f in (0.36, 0.68):
                            h = lerp(z, t - 1.9, f)
                            if h < t - 1.9 - r * 0.8:
                                k.box(1.6, w - 1.6, h - 0.5, h + 0.5, -2.9, 0.5, STONE, DECK)
                        for f in (-0.36, 0.36):
                            k.box(c + f * r - 0.35, c + f * r + 0.35, z + 0.3, t - 1.9 - r + math.sqrt(1 - f * f) * r, -2.9, -1.4, TRIM)
                eave(k, (-q, y), (q, y), t)
            # The back, and the two long walls.
            street(k, (q, 50), (-q, 50), hi, s + i, 0)
            for x, e in ((-q, 0), (q, 1)):
                outer = abs((x if d > 0 else -x) + (x0 + x1) / 2) > 49
                for u, v, z, t in ((-50, y2, Z, lo), (y2, y1, Z, mi), (y1, 50, Z, hi)):
                    a, b = ((x, v), (x, u)) if e == 0 else ((x, u), (x, v))
                    if outer:
                        street(k, a, b, t, s + 20 + i + int(t), 0)
                    else:
                        homes(k, a, b, max(z, t - 13), t, "tall", 1.0)
            # Its vaults.
            vault(k, (-q + 0.7, q - 0.7, y1 + 1.5, 49.4), hi, 1.6, 7.6, 6.6, "y")
            if i % 2 == 0:
                vault(k, (-q + 0.7, q - 0.7, y2 + 1.5, y1 + 0.4), mi, 1.4, 6.6, 6.6, "y")
            else:
                # A terrace instead: a gallery under the high house, water before it.
                gallery(k, (-q + 0.8, y1), (q - 0.8, y1), mi, 8.0, 7.6, 6.5)
                basin(k, rect(-q + 2.5, q - 2.5, y2 + 4, y1 - 11), mi)
            if not k.far:
                if i % 2:
                    basin(k, rect(-q + 2.5, q - 2.5, -46, y2 - 3), lo)
                else:
                    gallery(k, (-q + 1, y2), (q - 1, y2), lo, 7.0, 7.0, 6.5)
                    basin(k, rect(-q + 2.5, q - 2.5, -46.5, y2 - 11), lo)
    for i in range(4):
        x = -50 + w + gap / 2 + i * (w + gap)
        t = min(tops[i][0], tops[i + 1][0])
        if not k.far:
            # The foot of the clefts is bronze, and the light is there.
            with k.heap("cut"):
                k.box(x - gap / 2 - 0.35, x + gap / 2 + 0.35, -54, 54, Z - 4, 41 - 0.5 * i, TRIM)
            with loose(k), kept(k):
                for y, e in ((-30, 1), (-8, -1), (14, 1), (34, -1)) if k.near else ((-20, 1), (20, -1)):
                    u = x + e * (gap / 2 + 0.2)
                    k.box(u - 0.25, u + 0.25, y - 0.35, y + 0.35, Z, 40, LAMP)
    if not k.far:
        for i, y in ((0, -8), (1, 12), (2, -12), (3, 8)):
            x = -50 + w + i * (w + gap)
            span(k, (x - 0.6, y), (x + gap + 0.6, y), (44, 42, 44, 45)[i], 3.6)
