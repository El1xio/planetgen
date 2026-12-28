"""Twelve more blocks of béton (see recettes_beton.py, whose words these are said with), each with a plan of its own:
spiral, cross, ring; crescent, stepped valley, comb; round basins, three bars, diagonal; great roof, vaults side by
side, field of pavilions. All sit down: what is above is set back from what is under it, or carried by it whole."""
import math
import random
from kit import BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, UNDER, WATER, lerp, rect, ring
from grammaire import SINK, basin
from recettes_beton import bed, blades, cannon, cannons, cells, corbel, front, hill, laid, plant, radial, rim, roofs, section, shaft, sides, street, thrown, tie


# ---- Words ----

def inside(o, x, y):
    odd = False
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd


def lengths(a, b, cuts, z):
    """A side from a to b in lengths of one height: up to z, or to the floor of the hollow that comes out there."""
    l = math.dist(a, b)
    n, out = round(l / 0.4), []
    for i in range(n):
        t = (i + 0.5) / n
        x, y = lerp(a[0], b[0], t), lerp(a[1], b[1], t)
        top = min([z] + [c[1] for c in cuts if inside(c[0], x, y)])
        if out and out[-1][2] == top:
            out[-1][1] = l * (i + 1) / n
        else:
            out.append([l * i / n, l * (i + 1) / n, top])
    return out


def stand(k, tall, z, s, cuts=(), floor=17.0, half=43.0):
    """A block up to its first roofs, z, as `base` does it, with any hollows in it: (outline, floor, matters of its
    walls and floor), no deeper than the great storey; where they come out through a side it is lower."""
    t0, t1, e = z - floor - 10.5, z - floor, 51.2
    if k.far:
        o, w = rect(-47, 47, -47, 47), rect(-53, 53, -53, 53)
        with k.heap("body"):
            k.loft([(o, -0.35 * tall), (o, 12), (o, t0), (w, t1), (w, z)], [UNDER, STONE, PLATES, BANDS], ROOF, TRIM)
    else:
        with k.heap("body"):
            k.mass(-half, half, -half, half, -0.35 * tall, t0 + 1, BANDS, foot=9)
            k.box(-e, e, -e, e, t1 - 0.6, z, BANDS, ROOF)
        blades(k, half, 51.5, t0 + 3, tall, seed=s)
        corbel(k, (-half, half, -half, half), t0, t1, (54.6 - half,) * 4, 10.0)
        street(k, half, s + 7, t0)
        r = random.Random(s)
        for n, (a, b) in enumerate(sides((-e, e, -e, e))):
            l, which = math.dist(a, b), r.randrange(3)
            at = lambda x: (lerp(a[0], b[0], x / l), lerp(a[1], b[1], x / l))
            for x0, x1, top in lengths(a, b, cuts, z):
                if top == z and x1 - x0 > 34:
                    front(k, at(x0), at(x1), t1 + 0.6, z - 0.8, s * 5 + n, which)
                elif x1 - x0 > k.by(5, 20, 5) and top - t1 > 6:
                    cells(k, at(x0 + 0.2), at(x1 - 0.2), t1 + 0.6, top - 0.8, 2.2, 7.4, 5.2, 3 if x1 - x0 > 20 else 1, s + n + int(x0), heads=0.3, most=3.6)
                # Its eaves, round the corners on two sides.
                if k.near or n % 2 == 0:
                    u = (-3.6, 3.6) if n % 2 == 0 else (0.7, -0.7)
                    with k.wall(a, b):
                        k.box(x0 + (u[0] if x0 < 0.1 else 0), x1 + (u[1] if x1 > l - 0.1 else 0), top - 1.0, top + 0.9, -0.8, 3.6, STONE, ROOF)
    with k.heap("cut"):
        for o, deep, wall, under in cuts:
            k.prism(o, deep, z + 60, wall, DECK, under)


def within(a, b, e):
    """What of a line lies in the square of half-side e (nothing: a point)."""
    t0, t1 = 0.0, 1.0
    for i in (0, 1):
        for g in (-1, 1):
            u, v = e - g * a[i], e - g * b[i]
            if u < 0 and v < 0:
                return a, a
            if u < 0:
                t0 = max(t0, u / (u - v))
            elif v < 0:
                t1 = min(t1, u / (u - v))
    return [(lerp(a[0], b[0], t), lerp(a[1], b[1], t)) for t in (t0, max(t0, t1))]


def lined(k, o, deep, top, every=9.0, seed=0, boxes=0, least=12.0):
    """The walls of a hollow (its outline as seen from above, counter-clockwise): uprights, a floor's edge, rooms."""
    if not k.near:
        return
    for n, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
        a, b = within(a, b, 50.8)
        l = math.dist(a, b)
        if l < least:
            continue
        m = max(2, round(l / every))
        with laid(k), k.wall(b, a):
            for i in range(m + 1):
                x = min(max(l * i / m, 0.6), l - 0.6)
                k.box(x - 0.45, x + 0.45, deep - 0.2, top + 0.4, -0.4, 1.1, STONE)
            y = lerp(deep, top, 0.52)
            k.box(0.3, l - 0.3, y - 0.4, y + 0.4, -0.5, 0.8, STONE)
            for i in range(boxes):
                x = l * ((seed + n + 2 * i) % m) / m + 0.9
                thrown(k, x, x + l / m - 1.8, y + 0.8, min(y + 5.4, top - 0.6), 2.0 + 0.7 * (i % 2))


def rooms(k, p, z0, z1, s, bare=(), deep=2.0, pitch=8.4, storey=5.2, boxes=3, lid=1.2, out=0.2, wall=True):
    """A mass of rooms that sits on what is under it: cells on its sides but the bare ones (0: -y, 1: +x, 2: +y,
    3: -x), which stand against something; a lid, a low wall round its roof."""
    if k.far:
        return k.box(*p, z0 - 0.4, z1, BANDS, ROOF)
    d = [0.0 if n in bare else k.by(deep, 0.35, 0) for n in range(4)]
    q = (p[0] + d[3], p[1] - d[1], p[2] + d[0], p[3] - d[2])
    k.box(*q, z0 - 0.4, z1 - lid + 0.3, BANDS, ROOF)
    for n, (a, b) in enumerate(sides(q)):
        if n not in bare and k.near:
            cells(k, a, b, z0 + 0.4, z1 - lid - 0.1, deep, pitch, storey, boxes, s + 3 * n, heads=0.2, most=deep + 1.5)
    g = [0.0 if n in bare else out for n in range(4)]
    t = (p[0] - g[3], p[1] + g[1], p[2] - g[0], p[3] + g[2])
    k.box(*t, z1 - lid, z1, STONE, ROOF)
    if wall:
        rim(k, (t[0] + 0.15, t[1] - 0.15, t[2] + 0.15, t[3] - 0.15), z1, 0.9, 0.5)


def flight(k, x, y, z0, z1, w, turn=0.0, slope=1.15, n=None):
    """An outside stair from (x, y), climbing toward +y of its frame, between two cheeks."""
    if k.far:
        return
    n, run = n or k.by(min(9, max(3, round((z1 - z0) / 0.8))), 1, 1), (z1 - z0) * slope
    o = [(0.0, z0 - SINK), (run + 0.3, z0 - SINK), (run + 0.3, z1)]
    for i in reversed(range(n)):
        o += [(run * i / n, lerp(z0, z1, (i + 1) / n))] + ([(run * i / n, lerp(z0, z1, i / n))] if i else [])
    if not k.near:
        o = [(0.0, z0 - SINK), (run + 0.3, z0 - SINK), (run + 0.3, z1)]
    with laid(k), k.at(x, y, 0, turn), section(k):
        k.plate(o, -w / 2, w / 2, STONE, STONE, None, DECK)
        if k.near:
            for g in (-1, 1):
                k.plate([(-0.9, z0 - SINK), (run + 0.2, z0 - SINK), (run + 0.2, z1 + 0.8), (run * 0.96, z1 + 0.8), (-0.9, z0 + 0.8)], *sorted((g * w / 2, g * (w / 2 + 0.7))), STONE, STONE)


def lift(k, x, y, w, d, z0, z1, turn=0.0):
    """Stairs and pipes apart, as `shaft` has them, but it ends in steps, the finest above."""
    t = z1 - w * k.by(0.8, 0.1, 0.62)
    shaft(k, x, y, w, d, z0, t, turn, head=False)
    if k.near:
        with k.at(x, y, 0, turn):
            k.box(-w * 0.34, w * 0.36, -d * 0.34, d * 0.34, t - w * 0.7, t + w * 0.4, STONE, ROOF)
            k.box(-w * 0.22, w * 0.12, -d * 0.2, d * 0.2, t + w * 0.3, z1, STONE, ROOF)


def lamps(k, a, b, z, every=9.0, h=1.0):
    """Low lights in a row."""
    if not k.near:
        return
    n = max(1, round(math.dist(a, b) / every))
    with laid(k):
        for i in range(n + 1):
            x, y = lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)
            k.box(x - 0.5, x + 0.5, y - 0.5, y + 0.5, z - SINK, z + h, STONE)
            k.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, z + h - 0.1, z + h + 0.3, LAMP)


def pool(k, p, z, stones=0, seed=0):
    """Still water, with a few blocks in it."""
    basin(k, rect(*p), z, 0.5, 0.7)
    r = random.Random(seed)
    if k.near:
        with laid(k):
            for _ in range(stones):
                x, y, a = r.uniform(p[0] + 2, p[1] - 2), r.uniform(p[2] + 2, p[3] - 2), r.uniform(0.7, 1.4)
                k.box(x - a, x + a, y - a, y + a, z - SINK, z + r.uniform(0.5, 1.9), STONE)


def arc(k, c, r0, r1, z0, z1, a, n, outer=BANDS, inner=BANDS, top=DECK):
    """A piece of a ring, its radii one number or a function of the angle."""
    f, g = (q if callable(q) else (lambda t, q=q: q) for q in (r0, r1))
    k.hoop(lambda t: [(f(t), z0), (g(t), z0), (g(t), z1), (f(t), z1)], n, [STONE, outer, top, inner], c, a)


# ---- Monuments (among the courts) ----

def bloc1(k, p, s):
    """A court of appeal: one long house wound round itself, a storey higher at each corner, up to the chamber at its
    heart; between its turns a canal that comes in from the street and ends at the chamber's foot."""
    z, low = 54.0, 43.0
    canal = [(-56, -37), (37, -37), (37, 37), (-37, 37), (-37, -13), (13, -13), (13, 13), (3, 13), (3, -3), (-27, -3), (-27, 27), (27, 27), (27, -27), (-56, -27)]
    if k.far:
        canal = [(-56, -37), (37, -37), (37, 37), (27, 37), (27, -27), (-56, -27)]
    stand(k, 90, z, s + 2, [(canal, low, BANDS, WATER)])
    lined(k, canal, low, z, 12, s)
    # The house: its lengths, how high, the side that stands against the one before.
    turns = (((-51, 51, -51, -37), 4.2, ()), ((37, 51, -37, 51), 8.4, (0,)), ((-51, 37, 37, 51), 12.6, (1,)), ((-51, -37, -27, 37), 16.8, (2,)),
             ((-37, 27, -27, -13), 21, (3,)), ((13, 27, -13, 27), 25.2, (0,)), ((-27, 13, 13, 27), 29, (1,)), ((-27, 3, -3, 13), 32.6, (2,)))
    if k.far:
        for o, h in ((rect(-51, 51, -51, -37), 4.2), (rect(37, 51, -37, 51), 8.4), ([(-51, -27), (-37, -27), (-37, 37), (37, 37), (37, 51), (-51, 51)], 14.7), (rect(-37, 27, -27, -13), 21), ([(13, -13), (27, -13), (27, 27), (-27, 27), (-27, 13), (13, 13)], 27.1), (rect(-27, 3, -3, 13), 32.6)):
            k.prism(o, z - 0.4, z + h, BANDS, ROOF)
        return lift(k, 8.2, 17.6, 6.0, 7.4, z + 27, 89.6)
    for i, (q, h, bare) in enumerate(turns):
        rooms(k, q, z, z + h, s + 5 * i, bare, 1.8, 9.4, 6.2, 2 if i < 5 else 1)
    # One walks up it: a stair at each corner.
    for (x, y, turn), a, b in zip(((44, -43.6, 0), (43.6, 44, PI / 2), (-44, 42, PI), (-41.8, -20, -PI / 2), (20, -17.2, 0), (16.7, 20, PI / 2), (-20, 16.6, PI)), turns, turns[1:]):
        flight(k, x, y, z + a[1], z + b[1], 6.0 if x * x + y * y > 1500 else 5.0, turn)
    for i, q in enumerate(((-50, 34, -50, -38), (38, 50, -34, 36), (-34, 35, 38, 50), (-50, -38, -25, 32), (-33, 14, -26, -14), (14, 26, -10, 14), (-14, 12, 14, 26))):
        roofs(k, q, z + turns[i][1], 6.2, s + 20 + i, 2.6)
    # The chamber's roof: cannons of light round a sunk square.
    t = z + 32.6
    cannons(k, [(-22 + 9.4 * (i % 3), 0.3 + 8.6 * (i // 3), 2.3) for i in range(6)], t, 2.5, PI * 0.75)
    if k.near:
        with laid(k):
            k.box(-24.5, 0.5, 3.6, 5.4, t - SINK, t + 0.6, STONE)
            for x, y, w, d in ((-10, -36.4, 34, 1.2), (27.6, 0, 1.2, 44), (-6, 36.4, 40, 1.2), (-36.4, 12, 1.2, 40), (-8, -12.4, 32, 1.2)):
                # Quays, a line of light under their edge.
                k.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, low - SINK, low + 1.4, STONE, DECK)
            for i in range(5):
                k.box(-52.4 + 0.6 * i, -51.2 + 0.6 * i, -36.7, -27.3, low - 1.0, low + 0.4 * (i % 2) + 0.4, STONE)
    for a, b, h in (((-12, -38.2), (-12, -25.8), z + 0.6), ((38.2, 8), (25.8, 8), z + 4), ((-4, 38.2), (-4, 25.8), z + 7.6), ((-38.2, 5), (-25.8, 5), z + 11), ((8, -14), (8, 14), z + 15)):
        tie(k, a, b, h, 3.4, 3.8)
    lift(k, 8.2, 17.6, 6.0, 7.4, z + 20, 89.6)


def bloc2(k, p, s):
    """The house of records: a stepped cross, four unequal arms that climb to the crossing and its split lantern;
    in its four corners a water, a sunken square, a garden, a field of lights."""
    z, (cx, cy) = 54.0, (-5.0, 5.0)
    pits = [(rect(-47, -20, -46, -12), z - 13, BANDS, WATER)] + [(rect(12 + d, 48 - d, -47 + d, -10 - d), z - h, STONE, DECK) for d, h in ((0, 3.6), (4.2, 7.2), (8.4, 10.8))[k.by(0, 0, 1): k.by(3, 3, 2)]]
    stand(k, 90, z, s + 3, pits)
    lined(k, pits[0][0], z - 13, z, 9.0, s, 2)
    # Its arms: layers, each drawn back from the one under it (the way it goes, half its width, its reach).
    for i, (turn, w, reach) in enumerate(((0, 12.0, 56), (PI / 2, 10.0, 56), (PI, 15.0, 46), (-PI / 2, 13.0, 46))):
        with k.at(cx, cy, 0, turn):
            n = k.by(3, 3, 2 if i == 0 else 1)
            for j in range(n):
                u = j * 3 / n
                q = (-w + 2.4 * u, w - 2.4 * u, -reach + 9.6 * u, -12)
                rooms(k, q, z + 6.6 * u, z + (6.6 * (j + 1) * 3 / n if n > 1 else 14.0), s + 7 * i + j, (2,), 1.7, 8.0, 6.4, 1 + (j == 0))
                if k.near and i in (0, 2):
                    # A stair up its middle, from step to step.
                    flight(k, 0, -reach + 9.6 * u - 1.6 + 4.0, z + 6.6 * (j + 1), z + 6.6 * (j + 2) if j < 2 else z + 23, w * 0.55, 0, 0.8)
                if k.near and i in (1, 3):
                    bed(k, (-w + 2.4 * u + 2, w - 2.4 * u - 2, -reach + 9.6 * u + 2, -reach + 9.6 * u + 6.6), z + 6.6 * (j + 1), 0.9)
    # The crossing: two more steps, then a blind lantern split both ways.
    a, b = (cx - 16, cx + 16, cy - 16, cy + 16), (cx - 11.5, cx + 11.5, cy - 11.5, cy + 11.5)
    rooms(k, a, z, z + 23.4, s + 60, (), 1.8, 8, 7.4, 2)
    if k.far:
        lift(k, 47.0, 47.0, 6.4, 7.4, z - 2, 80)
        return k.box(cx - 8.5, cx + 8.5, cy - 8.5, cy + 8.5, z + 23, 88, PIERS, ROOF)
    rooms(k, b, z + 23.4, z + 28.4, s + 61, (), 1.4, 7, 4.6, 1)
    with k.part():
        with k.heap("body"):
            o, i = rect(cx - 8.2, cx + 8.2, cy - 8.2, cy + 8.2), rect(cx - 6.6, cx + 6.6, cy - 6.6, cy + 6.6)
            k.loft([(o, z + 28), (i, 89.4)], PIERS, ROOF, STONE)
        if k.near:
            with k.heap("cut"):
                k.box(cx - 0.9, cx + 0.9, cy - 12, cy + 12, z + 29.6, 100, BANDS)
                k.box(cx - 12, cx + 12, cy - 0.9, cy + 0.9, z + 29.6, 100, BANDS)
    if k.near:
        with laid(k):
            k.box(cx - 0.5, cx + 0.5, cy - 0.5, cy + 0.5, z + 29, 88.4, LAMP)
            # The monoliths of the water; benches of the square; its stone.
            for i, (x, y, w, h) in enumerate(((-41, -40, 2.6, 6), (-35, -33, 2.0, 9), (-28, -39, 3.0, 4), (-41, -22, 1.8, 11), (-27, -20, 2.4, 7))):
                k.box(x - w, x + w, y - w * 0.4, y + w * 0.4, z - 14, z - 13 + h, STONE)
            k.box(27, 33, -31.4, -25.6, z - 11, z - 9.8, STONE)
            k.box(29.4, 30.6, -30, -27, z - 10, z - 1.5, STONE)
    for d, h in ((0, 0), (4.2, 3.6), (8.4, 7.2)):
        flight(k, 30, -47 + d + 3.9, z - h - 3.6, z - h, 7, PI, 1.02)
    # The garden, the lights.
    for i in range(3):
        for j in range(3):
            bed(k, (15 + 12 * i, 24.5 + 12 * i, 20 + 10 * j, 27.4 + 10 * j), z, 0.8 + 0.7 * ((i + j) % 2))
            cannon(k, -45 + 10 * i, 25 + 10 * j, 3.0 + 0.4 * ((i * 2 + j) % 3), z, 6.0 + 1.4 * ((i + j * 2) % 3), -PI / 2)
    lift(k, 47.0, 47.0, 6.4, 7.4, z - 10, 80, PI / 2)
    for q in ((-50.5, -21, -50.5, -47.5), (8, 50.5, -50.6, -48), (-50.6, -48, -46, -10)):
        roofs(k, q, z, 6.0, s + int(q[0]) % 7 + 11, 2.0)


def bloc3(k, p, s):
    """A place of assembly: a ring of rooms in three heights round seats that go down to a stone table; a street
    breaks it and brings the city in. Its ribs lean on it from outside."""
    z, n = 54.0, k.by(32, 12, 8)
    gap = -PI / 3
    way = [(q[0] * math.cos(gap) - q[1] * math.sin(gap), q[0] * math.sin(gap) + q[1] * math.cos(gap)) for q in rect(0, 90, -7, 7)]
    pits = [(ring(0, 0, r, n, PI / n), z - h, STONE, DECK) for r, h in ((29.5, 3.2), (25, 6.0), (20.5, 8.8), (16, 11.6))[k.by(0, 0, 2): k.by(4, 4, 3): k.by(1, 2, 1)]]
    stand(k, 90, z, s + 4, pits + [(way, z - 13.0, BANDS, DECK)])
    lined(k, way, z - 13, z, 8.0, s, 1)
    # The ring: from one side of the street round to the other, higher each time.
    for i, (a0, a1, m) in enumerate(((-45, 40, 2), (40, 145, 3), (145, 285, 5))):
        a, steps = (math.radians(a0), math.radians(a1)), k.by(round((a1 - a0) / 9), round((a1 - a0) / 18), math.ceil((a1 - a0) / 47))
        layers = [(j, j + 1) for j in range(m)] if k.near else [(0, m)] if m < 3 or k.far else [(0, m // 2), (m // 2, m)]
        for j0, j in layers:
            u = (j0 + j - 1) / 2
            r0, r1, h = 32.0 + 1.5 * u, 50.0 - 2.4 * u, z + 6.6 * j
            arc(k, (0, 0), r0, r1, z + 6.6 * j0 - (0.2 if j0 else 0.4), h, a, steps, top=DECK if j < m else ROOF)
            if k.near:
                with laid(k):
                    for q, out in ((r1, 1), (r0, -1)):
                        lo, hi = sorted((q - 0.7 * out, q + 1.1 * out))
                        k.hoop([(lo, h - 0.9), (hi, h - 0.9), (hi, h + 0.9), (lo, h + 0.9)], steps, STONE, (0, 0), a)
        if k.far:
            continue
        top, inner = z + 6.6 * m, 50.0 - 2.4 * (m - 1)
        ribs = k.by(round((a1 - a0) / 9), round((a1 - a0) / 35), 1)
        with laid(k):
            for q in range(ribs + 1):
                # (Out at the foot, in at the head.)
                t = lerp(a[0], a[1], min(max(q / ribs, 0.012), 0.988))
                radial(k, [(47, z - 0.4), (54.2, z - 0.4), (54.2, z + 3), (inner + 1.6, top + 1.6), (inner - 3, top + 1.6), (inner - 3, top - 2)], t, 1.1 if q % 2 else 1.9)
                if k.near and q % 2 == 0:
                    radial(k, [(29.9, z - 0.4), (36, z - 0.4), (38, top + 1.2), (32.0 + 1.5 * (m - 1) - 0.8, top + 1.2)], t, 0.9)
        # On its roof: lights, huts.
        for q in range(k.by(round((a1 - a0) / 18), 0, 0)):
            t = a[0] + math.radians(9 + 18 * q)
            r = (32.0 + 1.5 * (m - 1) + inner) / 2
            if q % 3 == 0:
                cannon(k, r * math.cos(t), r * math.sin(t), min(2.4, (inner - r) * 0.7), top, 3.4 if m < 5 else 2.4, t + PI)
            else:
                with laid(k), k.at(r * math.cos(t), r * math.sin(t), 0, t):
                    k.box(-1.7, 1.7, -4, 4, top - SINK, top + 2.0, BANDS, ROOF)
                    k.box(-2.2, 2.2, -4.6, 4.6, top + 1.9, top + 2.7, STONE, ROOF)
    if k.far:
        return lift(k, 45.4, 45.4, 8, 9, z - 2, 88)
    if k.near:
        with laid(k):
            # Ways down between the seats, benches; the table.
            for i in range(9):
                t = gap + math.radians(48 + 33 * i)
                radial(k, [(15.4, z - 11.9), (30.5, z - 3.4), (30.5, z + 0.9), (28.6, z + 0.6), (15.4, z - 9.6)], t, 1.0)
            for r, h in ((27.6, 3.2), (23.0, 6.0), (18.4, 8.8)):
                a = (gap + math.radians(20), gap + math.radians(340))
                k.hoop([(r - 0.6, z - h - SINK), (r + 0.6, z - h - SINK), (r + 0.6, z - h + 0.8), (r - 0.6, z - h + 0.8)], 30, STONE, (0, 0), a)
            k.lathe([(0, z - 12), (6, z - 12), (6, z - 10.4), (0, z - 10.4)], 20, STONE, flags=(0, 1, 0))
            for x, h in ((-1.8, 17), (0.7, 12)):
                k.box(x, x + 1.3, -2.6, 2.6, z - 10.6, z - 11 + h, STONE)
            k.box(-0.42, 0.62, -1.9, 1.9, z - 10.5, z - 0.9, LAMP)
    # The four corners.
    rooms(k, (-51, -38, 39, 51), z, z + 9, s + 70, (), 1.5, 6, 4, 2)
    cannons(k, [(-47.6, 47.6, 2.0), (-42, 42.4, 1.7)], z + 9, 3.6, PI * 0.75)
    lift(k, 45.4, 45.4, 8, 9, z - 12, 88, -PI / 4)
    bed(k, (-51, -40, -51, -44), z, 1.0)
    bed(k, (-51, -46.5, -43, -36), z, 1.6)
    for i in range(3):
        cannon(k, 48.6, -48.6 + 6.5 * i, 2.2 - 0.3 * i, z, 5.0 - i, PI * 0.75)


# ---- Homes (among the terraces) ----

def bloc4(k, p, s):
    """A crescent of flats, ten floors at its back and one at its horns, stepping down to a round water in its lap;
    the water runs out over the edge."""
    z, rise, n = 50.0, 4.3, k.by(10, 4, 2)
    rise = rise * 10 / n
    c, low = (0.0, -2.0), z - 9.0
    pits = [(ring(-2, -18, 27, k.by(32, 16, 8)), z - 4.6, BANDS, DECK), (ring(-2, -18, 19, k.by(28, 14, 8)), low, STONE, DECK), (rect(-9, 5, -56, -20), low, STONE, DECK)]
    stand(k, 100, z, s + 6, pits[k.by(0, 0, 1):])

    def inner(i):
        # Its lap is another circle, nearer the street: thin horns, a thick back.
        r = 34 + 2.35 * i * 10 / n if not k.far else 37 + 11.0 * i

        def f(t):
            d = -13 * math.sin(t) + 1.5 * math.cos(t)
            return d + math.sqrt(max(r * r - 171.25 + d * d, 0.0))
        return f
    outer = lambda i: 52.0 - 0.5 * i * 10 / n
    full, step = math.radians(236), math.radians(k.by(8, 20, 30))
    arcs = []
    for i in range(n):
        f, r = inner(i), outer(i)
        at = [math.radians(-24) + step * j for j in range(int(full / step) + 1)]
        there = [t for t in at if r - f(t) > k.by(5.2, 5.2, 2.0) and at[0] + 0.05 * i * 10 / n <= t <= at[-1] - 0.10 * i * 10 / n]
        a = (there[0], there[-1])
        m = round((a[1] - a[0]) / step)
        arcs.append(a)
        arc(k, c, f, r, z + i * rise - 0.4, z + (i + 1) * rise, a, m)
        if k.near:
            h = z + (i + 1) * rise
            with laid(k):
                # The floor goes on out over the windows; its edge is the parapet.
                k.hoop(lambda t: [(f(t) - 1.5, h - 0.7), (f(t) + 0.4, h - 0.7), (f(t) + 0.4, h + 0.9), (f(t) - 1.5, h + 0.9)], m, STONE, c, a)
                if i % 2:
                    k.hoop([(r - 0.5, h - 0.8), (r + 0.9, h - 0.8), (r + 0.9, h + 0.8), (r - 0.5, h + 0.8)], m, STONE, c, a)
    if k.far:
        return lift(k, 48, 48, 7.4, 8.4, z - 2, 98)
    with k.at(*c), laid(k):
        # Party walls: along rays, down the slope; at the back they are its ribs.
        t = arcs[0][0]
        while t <= arcs[0][1] + 1e-6:
            up = max(i for i, a in enumerate(arcs) if a[0] - 1e-6 <= t <= a[1] + 1e-6)
            f0, f1, top = inner(0)(t), inner(up)(t), z + (up + 1) * rise
            u = min(max(t, arcs[0][0] + 0.012), arcs[0][1] - 0.012)
            radial(k, [(f0 - 1.9, z - 0.3), (outer(0) + 1.5, z - 0.3), (outer(up) + 1.3, top + 1.3), (f1 - 0.6, top + 1.3), (f0 - 1.9, z + rise + 1.3)], u, 1.2)
            t += step * k.by(2, 3, 1)
    if k.near:
        # On the top floor, huts and lights; rooms thrown out of its back.
        a = arcs[-1]
        huts = int((a[1] - a[0]) * outer(9) / 7.5)
        for i in range(huts):
            t = lerp(a[0], a[1], (i + 0.5) / huts)
            r = (inner(9)(t) + outer(9)) / 2
            with laid(k), k.at(c[0] + r * math.cos(t), c[1] + r * math.sin(t), 0, t):
                h = z + 10 * rise
                k.box(-1.6, 1.4, -2.6, 2.6, h - SINK, h + (2.6 if i % 2 else 1.2), STONE if i % 2 else MACHINE, ROOF)
        for i in range(22):
            t, j = arcs[0][0] + math.radians(12 + 9.6 * i), (i * 3 + i // 4) % 8
            if arcs[j + 1][0] + 0.12 < t < arcs[j + 1][1] - 0.12:
                with laid(k), k.at(*c, 0, t - PI / 2 + PI):
                    # (Turned: straight out along the ray is its -y.)
                    with k.wall((-3.3, -outer(j) + 0.8), (3.3, -outer(j) + 0.8)):
                        thrown(k, 0, 6.6, z + j * rise + 0.6, z + (j + 1) * rise - 0.1, 3.0 + 0.8 * (i % 2))
    # The lap: beds on its ledge, the round water, the falls.
    for i in range(k.by(9, 0, 0)):
        t = math.radians(-32 + 30.5 * i)
        with k.at(-2, -18, 0, t):
            bed(k, (21, 25.4, -4.4, 4.4), z - 4.6, 0.9 + 0.5 * (i % 2))
    basin(k, ring(-2, -18, 12.5, k.by(28, 12, 6)), low, 0.7, 0.9)
    basin(k, rect(-5.4, 1.4, -51, -33), low, 0.6, 0.8)
    if k.near:
        with laid(k):
            k.lathe([(0, low), (3.2, low), (2.2, low + 3.4), (0, low + 3.4)], 14, STONE, (-5, -14), flags=(0, 1, 0))
            k.box(-7.5, 3.5, -52.6, -51.2, low - 1, low + 1.4, STONE)
            for x in (-8.4, 3.6):
                k.box(x, x + 0.8, -50, -36, low - SINK, low + 1.1, STONE)
        lamps(k, (-7.6, -49), (-7.6, -37), low, 4)
    flight(k, 14.4, -9.0, z - 9, z - 4.6, 5, -PI / 3)
    flight(k, -26.0, -6.0, z - 4.6, z, 6, PI / 3)
    # The front: two low houses either side of the falls.
    rooms(k, (-51, -31, -51, -37), z, z + 8.6, s + 31, (), 1.6, 6.6, 4.2, 3)
    rooms(k, (-46, -34, -48, -40), z + 8.6, z + 13, s + 33, (), 1.2, 6, 4, 1)
    rooms(k, (33, 51, -51, -33), z, z + 5.4, s + 32, (), 1.6, 6, 4.4, 2)
    roofs(k, (35, 49, -49, -35), z + 5.4, 6, s + 34, 2.6)
    lift(k, 48, 48, 7.4, 8.4, z - 12, 98, -PI / 4)
    lift(k, -48.4, 45, 6.4, 7.4, z - 12, 84, PI / 4)


def bloc5(k, p, s):
    """A stepped valley: two hillsides of flats of unequal height that meet in a corner, their steps going on down as
    gardens and waters to the opposite corner, where they fall into the street."""
    z = 50.0
    pits = [(rect(-56, -15, -56, -15), z - 4.4, STONE, DECK), (rect(-56, -26, -56, -26), z - 8.8, STONE, DECK), (rect(-56, -38, -56, -38), z - 13.2, STONE, WATER)]
    stand(k, 100, z, s + 8, pits[k.by(0, 0, 1):])
    # Each side in lengths that climb toward the corner: from, to, floors.
    north = ((-51, -27, 6), (-27, 1, 8), (1, 48.5, 10))
    east = ((28, 51, 3), (8, 28, 5), (-48.5, 8, 8))
    if k.far:
        north, east = ((-51, -10, 7), (-10, 48.5, 10)), ((20, 51, 4), (-48.5, 20, 8))
    for q, (side, y0, tread, back) in enumerate(((north, -10, 4.5, 50.0), (east, -7, 5.0, 50.0))):
        with k.at(turn=-PI / 2 * q):
            for i, (x0, x1, n) in enumerate(side):
                y, top = hill(k, x0, x1, y0, z, n, 4.2, tread, -1.0, 11.2, back - y0 - n * tread)
                if k.far:
                    continue
                e = y0 + n * tread
                if i:
                    roofs(k, (x0 + 1.5, x1 - 1.5, e + 1.5, y - 1), top - 0.1, 6.4, s + 5 + 7 * q + i, 4 if n == 10 else 2.8)
                else:
                    # The lowest roof is a garden, a water in it.
                    pool(k, (x0 + 4, x1 - 4, e + 9, y - 6), top, 4, s + q)
                    bed(k, (x0 + 4, x1 - 12, e + 2.4, e + 6), top, 0.9)
                    bed(k, (x1 - 9, x1 - 4, e + 2.4, e + 6), top, 1.5)
                    lamps(k, (x0 + 5, y - 3), (x1 - 5, y - 3), top, 5)
                if not k.near:
                    continue
                with laid(k):
                    # Rooms thrown out of the slope, in a slant.
                    for j in range(n):
                        for m in range(2):
                            x = x0 + 2.6 + 11.2 * ((j * 2 + m * 3 + i) % max(1, int((x1 - x0) / 11.2)))
                            if (j + m + i) % 2 == 0 and x + 5 < x1:
                                with k.wall((x0, y0 + j * tread), (x1, y0 + j * tread)):
                                    thrown(k, x - x0, x - x0 + 5.2, z + 4.2 * j + 0.5, z + 4.2 * j + 4.5, 2.6 + 0.8 * m)
                    # And out of its blind end, over the lower ones.
                    under = side[i - 1][2] if i else 0
                    a, b = ((x0, y), (x0, y0)) if q == 0 else ((x1, y0), (x1, y))
                    with k.wall(a, b):
                        l = y - y0
                        for j in range(under, n - 1):
                            # (Along the slope and back from it, every other place.)
                            x, m = (j + 1) * tread + 3.0, j
                            while x + 7 < l - 2 - 0.3 * j:
                                if m % 2 == 0:
                                    u = l - x - 6.6 if q == 0 else x
                                    thrown(k, u, u + 6.6, z + 4.2 * j + 0.7, z + 4.2 * j + 4.7, 1.6 + 0.6 * (m % 4), lip=0.6)
                                x, m = x + 8.4, m + 1
    if k.far:
        return lift(k, 45.6, 45.6, 8.0, 8.4, z - 2, 99.2)
    if k.near:
        lined(k, pits[0][0], z - 4.4, z, 9, s)
    # Down the valley: beds, waters from one to the next, a stair in the corner that climbs the seam.
    for i, (a, h) in enumerate(((-15, 4.4), (-26, 8.8))):
        w = 11
        pool(k, (-50, a - w + 1.2, a - w + 2.0, a - 2.6), z - h, 3, s + i) if i == 0 else pool(k, (a - w + 2.4, a - 2.6, -50, a - w - 2), z - h, 3, s + i)
        for j in range(3):
            bed(k, (a - w + 2.4, a - 2.4, -50 + 9 * j, -43 + 9 * j) if i == 0 else (-50 + 7.6 * j, -44.4 + 7.6 * j, a - w + 2, a - 2.6), z - h, 0.8 + 0.6 * (j % 2))
        flight(k, a - 8.2, a - 8.2, z - h, z - h + 4.4, 5, -PI / 4, 1.5)
    if k.near:
        with laid(k):
            for i in range(4):
                k.box(-51 + 3.2 * i, -49.6 + 3.2 * i, -51 + 3.2 * i, -49.6 + 3.2 * i, z - 14, z - 12.4 + 1.6 * i, STONE)
            for x0, x1, y0, y1 in ((-52.4, -51.2, -51.2, -38), (-52.4, -38, -52.4, -51.2)):
                k.box(x0, x1, y0, y1, z - 14.4, z - 12.2, STONE)
    lift(k, 45.6, 45.6, 8.0, 8.4, z - 14, 99.2, PI / 2)
    lift(k, -12.0, 50.2, 6.0, 6.4, z - 14, 92, 0)
    lift(k, 50.2, -18, 6.0, 6.4, z - 14, 80, PI / 2)


def bloc6(k, p, s):
    """A comb of flats: a long wall of rooms at the back, four hills that stand out of it, none as long as the next,
    their steps to the morning sun; between them a sunken street, a garden, a water."""
    z, low = 50.0, 37.5
    lanes = [(rect(-34.4, -25.4, -56, 33), low, BANDS, DECK), (rect(-8.8, 0.4, -56, 33), z - 6, BANDS, DECK), (rect(17.0, 26.4, -30, 33), low, BANDS, WATER)]
    if k.far:
        stand(k, 100, z, s + 11, lanes[2:])
        for q, h in (((-51, 51, 33, 51), 22), ((-51, 40, 35, 50), 36.6), ((-40, 14, 36.5, 49), 43), ((-51, -40, -14, 34), 30), ((-51, -38, -51, -13.7), 17), ((-25.2, -13, -34, 34), 20),
                     ((0.6, 13, -47, 34), 17), ((26.6, 43, -17, 34), 17)):
            k.box(*q, z - 0.4, z + h, BANDS, ROOF)
        return
    stand(k, 100, z, s + 11, lanes)
    for i, (o, deep, _, _) in enumerate(lanes):
        lined(k, o, deep, z, 11.0, s + i, 1 if i != 1 else 0)
    # The wall: three layers, drawn in.
    for i, (q, a, b) in enumerate((((-51, 51, 33, 51), 0, 22), ((-51, 40, 35, 50), 22, 33), ((-40, 14, 36.5, 49), 33, 43))):
        rooms(k, q, z + a, z + b, s + 3 * i, (), 2.0, 8.8, 5.4, 3 - i)
    for i, (q, h) in enumerate((((42, 50, 35, 50), 22), ((16, 38, 37, 48), 33), ((-49, -42, 37, 48), 33), ((-38, 12, 38, 47.5), 43))):
        roofs(k, q, z + h, 6, s + 41 + i, 3.2)
    # The teeth: x of the back and of the last step, how far out, floors near the wall and at the end.
    for i, (x0, x1, y0, y1, a, b) in enumerate(((-51, -34.6, -51, -14, 7, 4), (-25.2, -9, -34, -4, 6, 3), (0.6, 16.8, -47, -10, 5, 3), (26.6, 50, -17, 6, 5, 3))):
        with k.at(turn=PI / 2):
            for u0, u1, n in ((y1, 34, a), (y0, y1 + 0.3, b)):
                t = (x1 - x0 - 5.4) / n
                y, top = hill(k, u0, u1, -x1, z, n, 4.3, t, -0.8, 9.4, 5.4)
                if k.near:
                    with laid(k):
                        for j in range(i % 2, int((u1 - u0) / 9.4), 2):
                            # A room out of one step in three.
                            h = (j * 2 + i) % n
                            with k.wall((u0, -x1 + h * t), (u1, -x1 + h * t)):
                                thrown(k, 9.4 * j + 2.4, 9.4 * j + 7.2, z + h * 4.3 + 0.5, z + h * 4.3 + 4.5, 2.7)
                if u1 - u0 > 12:
                    roofs(k, (u0 + 1, u1 - 2, y - 6.0, y - 1.4), top - 0.1, 5, s + 50 + 3 * i, 2.4)
        lift(k, x0 + 3.0, y1, 5.4, 6.4, z - 2, z + 4.3 * a + 6.5, PI / 2)
        if k.near:
            # Its end wall.
            with laid(k), k.wall((x0, y0), (x1, y0)):
                for j in range(b - 1):
                    thrown(k, 1.0 + 1.6 * (j % 2), 6.8 + 1.6 * (j % 2), z + 1 + 4.3 * j, z + 4.9 + 4.3 * j, 1.8 + 0.9 * (j % 2))
    # What lies between: beds and lights in the street, a stair out of it, the garden, the water.
    for j in range(5):
        bed(k, (-32.6, -27.4, -48 + 15.5 * j, -39 + 15.5 * j), low, 0.9)
        bed(k, (-7.4, -1.2, -47 + 16 * j, -37 + 16 * j), z - 6, 0.8 + 0.5 * (j % 2))
    lamps(k, (-26.4, -50), (-26.4, 30), low, 10)
    lamps(k, (18, -28), (18, 30), low, 10)
    for y in (-20, 12):
        tie(k, (-36, y), (-24, y), z + 1, 3.4, 3.8)
        tie(k, (15, y + 8), (28, y + 8), z + 1, 3.4, 3.8)
    rooms(k, (-24.4, -10, -51, -37), z, z + 5.2, s + 71, (), 1.4, 6, 4, 2)
    roofs(k, (-23, -11.4, -49.6, -38.4), z + 5.2, 5.5, s + 72, 2.2)
    pool(k, (30, 49, -47, -22), z, 6, s + 5)
    cannons(k, [(21, -47 + 6.4 * i, 2.2) for i in range(3)], z, 4.6, PI * 0.75)


# ---- Works ----

def tank(k, x, y, r, z, h, ribs=16, bridge=0.0, deep=2.8):
    """A round basin: a wall that leans on its ribs, wider at the foot, water a few metres under its rim; an arm that turns."""
    if k.far:
        return k.loft([(ring(x, y, r + 1.4, 6), z - 0.4), (ring(x, y, r, 6), z + h)], PIERS, WATER, STONE)
    n = max(24, round(r * 1.5)) if k.near else 12
    k.lathe([(0, z - 0.4), (r + 1.6, z - 0.4), (r, z + h), (r - 1.6, z + h), (r - 1.6, z + h - deep), (0, z + h - deep)], n, [STONE, PIERS, STONE, STONE, WATER], (x, y), flags=(0, 1, 0, 1, 0))
    w = z + h - deep
    with laid(k), k.at(x, y):
        if k.near:
            for i in range(ribs):
                radial(k, [(r - 0.8, z - 0.3), (r + 3.0, z - 0.3), (r + 3.0, z + 1.2), (r + 0.9, z + h + 0.4), (r - 0.8, z + h + 0.4)], TAU * (i + 0.5) / ribs, 1.0)
            k.hoop([(r * 0.80 - 0.4, w - 0.4), (r * 0.80 + 0.4, w - 0.4), (r * 0.80 + 0.4, w + 0.6), (r * 0.80 - 0.4, w + 0.6)], n, STONE)
            k.lathe([(0, w - 0.4), (r * 0.17, w - 0.4), (r * 0.13, w + deep + 0.5), (0, w + deep + 0.5)], 12, STONE, flags=(0, 1, 0))
        with k.at(turn=bridge):
            k.box(0, r - 0.4, -0.9, 0.9, w + deep - 0.2, w + deep + 0.5, STONE, DECK)
            if k.near:
                for g in (-0.9, 0.75):
                    k.box(0.2, r - 0.6, g, g + 0.15, w + deep + 0.4, w + deep + 1.4, TRIM)
            k.box(r * 0.55, r * 0.68, -1.8, 1.8, w + deep + 0.3, w + deep + 1.6, MACHINE, STONE)


def flume(k, a, b, z, w=3.0, foot=None):
    """An open channel on legs from one basin to the next."""
    l = math.dist(a, b)
    if k.far:
        return
    with laid(k), k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(0, l, -w / 2, w / 2, z - 1.6, z - 0.5, STONE, WATER)
        if k.near:
            for g in (-1, 1):
                k.box(0.05, l - 0.05, *sorted((g * (w / 2 - 0.5), g * (w / 2 + 0.05))), z - 1.8, z + 0.5, STONE)
            for i in range(max(1, int(l / 8))) if foot is not None else ():
                x = l * (i + 0.5) / max(1, int(l / 8))
                k.box(x - 0.6, x + 0.6, -w * 0.4, w * 0.4, foot - SINK, z - 1.5, STONE)


def cone(k, x, y, r, z, h, bands=3):
    """A digester: a drum that narrows as it climbs to a small round house."""
    n = k.by(20, 7, 5)
    if k.far:
        return k.loft([(ring(x, y, r, n), z - 0.4), (ring(x, y, r * 0.5, n), z + h)], PIERS, ROOF, STONE)
    k.lathe([(0, z - 0.4), (r, z - 0.4), (r, z + h * 0.42), (r * 0.52, z + h * 0.84), (r * 0.34, z + h * 0.84), (r * 0.34, z + h), (0, z + h)], n, [STONE, PIERS, STONE, STONE, BANDS, ROOF], (x, y), flags=(0, 1, 1, 0, 1, 0))
    if k.near:
        with laid(k):
            for i in range(bands):
                q = z + h * 0.42 * (i + 1) / bands
                k.hoop([(r - 0.4, q - 0.7), (r + 0.7, q - 0.7), (r + 0.7, q + 0.5), (r - 0.4, q + 0.5)], n, STONE, (x, y))
            with k.at(x, y):
                for i in range(6):
                    radial(k, [(r - 0.6, z + h * 0.42), (r + 0.5, z + h * 0.42), (r * 0.52 + 0.7, z + h * 0.84 + 0.4), (r * 0.52 - 1, z + h * 0.84 + 0.4)], TAU * i / 6 + 0.3, 0.8)


def bloc7(k, p, s):
    """The water works of the quarter: round basins of unequal size and height, each spilling into the next by a
    channel on legs; digesters, filters in rows, the pumps."""
    z = 46.0
    stand(k, 85, z, s + 1, [(rect(-10, 9, 5, 16), z - 9, BANDS, WATER)] if not k.far else ())
    for i, (x, y, r, h, m, t) in enumerate(((-23, -22, 26, 9, 22, 0.6), (29, -30, 19, 15, 18, 2.4), (32, 13, 17, 7, 16, 3.6), (-34, 32, 14.4, 22, 14, 5.0))):
        tank(k, x, y, r, z, h, m, t)
    flume(k, (-26, 20.5), (-10, -6), z + 11.5, 2.8, z)
    flume(k, (11, -26.6), (0.5, -24.6), z + 12.4, 2.8)
    flume(k, (29, -12), (31, -3), z + 10.4, 2.8)
    for x, y, r, h in ((-7, 31, 8.4, 30), (9.6, 41, 7.4, 24), (-6, 47, 5.4, 19))[: k.by(3, 3, 2)]:
        cone(k, x, y, r, z, h)
    if k.far:
        lift(k, 48.4, 41, 6.4, 7.4, z - 2, 83)
        return k.box(20, 51, 34, 51, z - 0.4, z + 13, BANDS, ROOF)
    lined(k, rect(-10, 9, 5, 16), z - 9, z, 6, s)
    # The pumps: a house in two steps, its lights; pipes come out of it.
    rooms(k, (20.5, 51, 34.5, 51), z, z + 9.6, s + 21, (), 1.8, 7.4, 4.4, 4)
    rooms(k, (25, 44, 37, 49), z + 9.6, z + 17, s + 22, (), 1.4, 6.4, 3.6, 2)
    cannons(k, [(28.5 + 6.2 * i, 43, 2.0) for i in range(3)], z + 17, 4.0, PI / 2)
    lift(k, 48.4, 41, 6.4, 7.4, z - 10, 83, 0)
    if k.near:
        for i in range(4):
            k.pipe([(22.5 + 2.6 * i, 35.6, z + 3 + 1.1 * i), (22.5 + 2.6 * i, 30.6, z + 3 + 1.1 * i), (22.5 + 2.6 * i, 30.6, z - 0.4)], 0.7, 8, TRIM)
        with laid(k):
            # Round the drum, a stair that climbs its wall.
            for i in range(26):
                a = 0.4 + 0.19 * i
                with k.at(-34, 32, 0, a):
                    k.box(15.2, 17.4 - i * 0.04, -1.7, 1.7, z + 0.6 + i * 0.81, z + 1.5 + i * 0.81, STONE)
            for i in range(5):
                # Filters along the edge.
                a = 11.4 + 8.0 * i
                k.box(a, a + 0.9, -50.8 + 0.2, -47.6, z - SINK, z + 1.6, STONE)
        for q, n in (((-50.6, -45, -50.4, -44), 1), ((5.4, 10.4, 20, 34), 2), ((4, 14, -6, 3), 4), ((-50.6, -46, 2, 14), 5), ((46, 50.8, -9, -5), 6)):
            roofs(k, q, z, 5, s + 30 + n, 3)
        lamps(k, (-10, 4), (8, 4), z, 6)


def saw(k, x0, x1, y0, y1, z, h, n):
    """North lights: a row of slopes along y, the upright side glass."""
    w = (y1 - y0) / n
    with section(k):
        for i in range(n):
            a = y0 + w * i
            k.plate([(a + 0.05, z - SINK), (a + w - 0.7, z - SINK), (a + w - 0.7, z + h), (a + w - 1.9, z + h), (a + 0.05, z + 0.8)], x0, x1, STONE, STONE, None, ROOF)
            q = k.heaps[k.into][-1]
            q.f = [(c, BANDS if j == 1 else m, g, uv) for j, (c, m, g, uv) in enumerate(q.f)]


def bloc8(k, p, s):
    """A power house: three long halls side by side, none of one length or height: the boilers under north lights, the
    turbines between leaning buttresses, the switches; between them deep yards full of pipes; four stacks."""
    z, low = 46.0, 33.6
    yards = [(rect(-27.4, -17.6, -56, 34), low, BANDS, DECK), (rect(17.2, 26.4, -42, 56), low, BANDS, DECK)]
    stand(k, 85, z, s + 5, yards)
    for i, y in enumerate(yards):
        lined(k, y[0], low, z, 9, s + i, 2)
    # The boilers.
    rooms(k, (-51, -28, -51, 22), z, z + k.by(13, 13, 17), s + 3, (), 1.8, 8, 6.0, 5, wall=False)
    if not k.far:
        saw(k, -50, -29, -50, 21, z + 13, 6.4, k.by(8, 4, 0))
    # The turbines: a long house, its walls leaning in; a lantern along its ridge.
    with k.at(0, 0, 0, PI / 2):
        # (x runs along +y, y toward -x.)
        with section(k):
            k.plate([(-15.4, z - 0.4), (15.4, z - 0.4), (13.4, z + 21), (6.4, z + 25.5), (-6.4, z + 25.5), (-13.4, z + 21)], -44, 48, BANDS, STONE, None, ROOF)
            k.plate([(-5.4, z + 25), (5.4, z + 25), (4.4, z + 30.4), (-4.4, z + 30.4)], -38, 42, BANDS, STONE, None, ROOF)
        if not k.far:
            m = k.by(12, 4, 0)
            with laid(k):
                for i in range(m + 1):
                    x = lerp(-43.2, 47.2, i / m)
                    w = 1.6 if i % 3 == 0 else 1.0
                    for g in (-1, 1):
                        with section(k):
                            o = [(g * 14.0, z - 0.3), (g * 17.3, z - 0.3), (g * 17.3, z + 3), (g * 14.6, z + 22.6), (g * 5.2, z + 27.2), (g * 5.2, z + 25.0), (g * 12.4, z + 20)]
                            k.plate(o, x - w / 2, x + w / 2, STONE, STONE)
                if k.near:
                    for g in (-1, 1):
                        for h in (7.4, 14.6):
                            q = g * (15.4 - 2 * (h / 21.4))
                            k.box(-43.8, 47.8, *sorted((q - g * 0.4, q + g * 1.1)), z + h, z + h + 1.0, STONE)
                    k.box(-38.4, 42.4, -5.0, 5.0, z + 30.2, z + 31.2, STONE, ROOF)
                    for i in range(6):
                        # Its ridge breathes.
                        k.box(-35 + 13 * i, -29 + 13 * i, -2.6, 2.6, z + 31, z + 33.4, MACHINE, ROOF)
            for x, turn in ((-44, 0), (48, 1)) if k.near else ():
                # Its ends: a great window behind blades.
                a, b = ((x, 11.4), (x, -11.4)) if not turn else ((x, -11.4), (x, 11.4))
                with laid(k), k.wall(a, b):
                    for i in range(5):
                        u = 1.0 + 5.2 * i
                        k.box(u - 0.5, u + 0.5, z + 0.6, z + 20.4 + (2.6 if 0 < i < 4 else 0), -0.4, 2.2, STONE)
                    thrown(k, 6.4, 16.4, z + 6, z + 13, 3.6, lip=0.8)
    # The switches: low, blind, a row of cooling boxes; frames over them.
    rooms(k, (27, 51, -51, 38), z, z + 8.4, s + 9, (), 1.6, 8, 3.6, 3)
    if not k.far:
        for i in range(k.by(6, 3, 0)):
            y = -44 + 14.4 * i * k.by(1, 2, 1)
            plant(k, 39.6, y, z + 8.4, 6.0, 0)
            if k.near:
                with laid(k):
                    for x in (29.4, 49.0):
                        k.box(x - 0.6, x + 0.6, y + 6.4, y + 7.8, z + 8, z + 16.4, STONE)
                    k.box(28.6, 49.8, y + 6.6, y + 7.6, z + 15.4, z + 16.8, STONE)
    # The stacks, on a common foot; each narrows.
    k.box(-51, -29, 28, 50.5, z - 0.4, z + 9, PIERS, ROOF)
    for i, (x, y, h) in enumerate(((-45, 34, 38.4), (-35, 34, 34), (-45, 44.6, 30), (-35, 44.6, 38.0))[: k.by(4, 4, 2)]):
        a, b = (3.9, 2.5) if not k.far else (5.0, 3.6)
        o, q = rect(x - a, x + a, y - a, y + a), rect(x - b, x + b, y - b, y + b)
        k.loft([(o, z + 8.6), (q, z + h)], STONE, ROOF, STONE)
        if k.near:
            with laid(k):
                for t in (0.3, 0.62, 0.92):
                    e, u = lerp(a, b, t) + 0.35, lerp(z + 8.6, z + h, t)
                    k.box(x - e, x + e, y - e, y + e, u, u + 1.1, STONE)
                k.box(x - b * 0.6, x + b * 0.6, y - b * 0.6, y + b * 0.6, z + h - 0.3, z + h + 0.15, LAMP)
    if k.far:
        return
    # Pipes and galleries over the yards.
    for i, (y, h) in enumerate(((-36, 6), (-10, 9), (12, 5))):
        tie(k, (-30, y), (-14, y), z + h, 3.4, 3.8)
        tie(k, (13, y + 14), (29, y + 14), z + h * 0.4 + 0.6, 3.4, 3.8)
    if k.near:
        for i in range(7):
            y, h = -46 + 11.0 * i, low + 3.4 + 1.5 * (i % 3)
            k.pipe([(-28.4, y, h), (-22.5, y, h), (-22.5, y + 5, h), (-16.6, y + 5, h)], 0.9, 8, TRIM)
        for i in range(5):
            y = -34 + 17 * i
            k.pipe([(16.4, y, low + 5), (21.8, y, low + 5), (21.8, y, low - 0.3)], 1.0, 8, TRIM)
            bed(k, (19, 24.8, y + 5, y + 10), low, 1.4)
        lamps(k, (-26.4, -50), (-26.4, 30), low, 10)
        lamps(k, (25.4, -38), (25.4, 50), low, 11)


def clipped(o, n, d):
    """What of a convex outline lies beyond the line at distance d along n."""
    out = []
    for a, b in zip(o, o[1:] + o[:1]):
        u, v = a[0] * n[0] + a[1] * n[1] - d, b[0] * n[0] + b[1] * n[1] - d
        if u >= 0:
            out.append(a)
        if u * v < 0:
            t = u / (u - v)
            out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
    return out


def bloc9(k, p, s):
    """A freight yard: a cutting from corner to corner with its tracks, cranes astride it; on one side the
    sheds in steps, on the other a rank of silos and the gallery that fills them."""
    z, low, turn = 46.0, 32.2, PI / 4 + 0.08
    u, v = (math.cos(turn), math.sin(turn)), (-math.sin(turn), math.cos(turn))
    mid = (3.0, -3.0)  # a point of its axis
    off = mid[0] * v[0] + mid[1] * v[1]
    way = [(mid[0] + a * u[0] + b * v[0], mid[1] + a * u[1] + b * v[1]) for a, b in rect(-100, 100, -10.5, 10.5)]
    stand(k, 85, z, s + 7, [(way, low, BANDS, DECK)])
    plot = rect(-51, 51, -51, 51)
    # The sheds: steps parallel to the tracks.
    for i, (d, h) in enumerate(((11.6, 9), (21.5, 18), (31.5, 26), (42, 33))):
        o = clipped(plot, v, off + d)
        o0, h0 = o, (0, 9, 18, 26)[i]
        q = [(x * 0.985 + v[0] * 0.4, y * 0.985 + v[1] * 0.4) for x, y in o0]
        k.prism(q, z + h0 - 0.4, z + h, BANDS, ROOF)
        if k.far:
            continue
        # Its long side: cells or doors; its lid.
        j = max(range(len(q)), key=lambda j: math.dist(q[j], q[(j + 1) % len(q)]) if abs((q[(j + 1) % len(q)][0] - q[j][0]) * v[0] + (q[(j + 1) % len(q)][1] - q[j][1]) * v[1]) < 0.5 else -1)
        for n in range(len(q)):
            a, b = q[n], q[(n + 1) % len(q)]
            l = math.dist(a, b)
            if l < 9:
                continue
            cells(k, a, b, z + h0 + 0.5, z + h - 1.2, 1.8, 9.0 if n != j else 9.6, 7.4 if n == j else 4.2, 2 if n != j else 3, s + 5 * i + n, heads=0.2, most=3.2)
            with laid(k), k.wall(a, b):
                k.box(-0.2, l + 0.2, z + h - 1.0, z + h + 0.9, -0.7, 2.3, STONE)
        if k.near and i < 3:
            # Rows of roof lights along each step.
            a, b = q[j], q[(j + 1) % len(q)]
            l = math.dist(a, b)
            for m in range(int(l / 7.2)):
                t = (m + 0.8) * 7.2 / l
                if t < 0.94:
                    x, y = lerp(a[0], b[0], t) + v[0] * 5.0, lerp(a[1], b[1], t) + v[1] * 5.0
                    if (m + i) % 4 == 1:
                        cannon(k, x, y, 2.0, z + h, 3.4, turn - PI / 2)
                    else:
                        with laid(k), k.at(x, y, 0, turn):
                            if (m + i) % 4 == 3:
                                k.box(-3, 3, -1.8, 1.8, z + h - SINK, z + h + 2.2, MACHINE, ROOF)
                            else:
                                k.box(-2.6, 2.6, -1.5, 1.5, z + h - SINK, z + h + 0.9, STONE)
                                k.box(-2.1, 2.1, -1.0, 1.0, z + h + 0.6, z + h + 1.0, LAMP)
    lift(k, -45.4, 45.4, 8.0, 9.0, z - 8, 84.4, PI / 4)
    # The other side: a low quay, silos on it.
    low_ = clipped(plot, (-v[0], -v[1]), -off + 11.6)
    low_ = [(x * 0.985 - v[0] * 0.4, y * 0.985 - v[1] * 0.4) for x, y in low_]
    k.prism(low_, z - 0.4, z + 6.4, BANDS, ROOF)
    for n in range(len(low_) if not k.far else 0):
        a, b = low_[n], low_[(n + 1) % len(low_)]
        if math.dist(a, b) > 9:
            cells(k, a, b, z + 0.5, z + 5.4, 1.6, 8.4, 5, 2, s + 40 + n, heads=0.2, most=3)
            with laid(k), k.wall(a, b):
                k.box(-0.2, math.dist(a, b) + 0.2, z + 5.4, z + 7.2, -0.7, 2.1, STONE)
    with k.at(*mid, 0, turn):
        for i in range(k.by(5, 5, 1)):
            x, h = -28.8 + 14.4 * i, z + (24, 27, 27, 31, 21)[i]
            if k.far:
                k.box(-35, 35, -27, -17, z, z + 30, STONE, ROOF)
                break
            k.lathe([(0, z + 6), (6.6, z + 6), (6.2, h), (4.6, h + 2.4), (0, h + 2.8)], k.by(18, 7, 4), [STONE, PIERS, STONE, ROOF], (x, -22), flags=(0, 1, 0, 0))
            if k.near:
                with laid(k):
                    for q in (0.3, 0.68):
                        e = lerp(z + 6, h, q)
                        k.hoop([(5.8, e - 0.6), (7.2, e - 0.6), (7.2, e + 0.6), (5.8, e + 0.6)], 18, STONE, (x, -22))
        if not k.far:
            # The gallery over their heads, and the slope that feeds it from the far end.
            with laid(k):
                k.box(-31, 31, -24.2, -19.8, z + 27.6, z + 31.4, BANDS, ROOF)
                k.box(-31.5, 31.5, -24.8, -19.2, z + 31.2, z + 32.2, STONE, ROOF)
            k.bar((28, -22, z + 31.0), (49, -14.6, z + 5), 4.2, 4.0, STONE, ROOF)
            for x in range(k.by(2, 0, 0)):
                k.box(37.4 + 5 * x, 39.0 + 5 * x, -20.4 + 1.8 * x, -17.0 + 1.8 * x, z, z + 17.6 - 6.2 * x, STONE)
            # Cranes astride the cutting: their legs lean in.
            for i, x in enumerate((-34, 2, 33)[:: k.by(1, 2, 1)]):
                h = z + (17, 21, 15)[i]
                with laid(k):
                    for g in (-1, 1):
                        for d in (-4.4, 4.4):
                            k.bar((x + d * 1.3, g * 13.4, z - SINK + (6.4 if g < 0 else 9)), (x + d * 0.75, g * 11.0, h), 1.3, 1.6, STONE)
                    for d in (-3.3, 3.3):
                        k.box(x + d - 0.8, x + d + 0.8, -15.4, 14.6, h - 0.4, h + 2.2, STONE)
                    if k.near:
                        y = (-4.5, 4.6, 0.5)[i]
                        k.box(x - 3.8, x + 3.8, y - 2.6, y + 2.6, h + 2.0, h + 5.2, MACHINE, ROOF)
                        for d in (-1.6, 1.6):
                            k.box(x + d - 0.12, x + d + 0.12, y - 0.12, y + 0.12, low + 12, h + 2.1, TRIM)
                        k.box(x - 5.4, x + 5.4, y - 1.4, y + 1.4, low + 9.4, low + 12.2, PLATES, STONE)
        if k.near:
            with laid(k):
                for y in (-6.8, -4.9, 3.7, 5.6):
                    k.box(-60, 62, y - 0.18, y + 0.18, low - SINK, low + 0.5, TRIM)
                for y in (-5.85, 4.65):
                    for i in range(17):
                        k.box(-59 + 7.4 * i, -57.8 + 7.4 * i, y - 2.0, y + 2.0, low - SINK, low + 0.22, STONE)
                k.box(-57, 57, -1.8, 0.4, low - SINK, low + 1.3, STONE, DECK)
                for y, x0, m in ((-5.85, -48, 5), (4.65, -10, 4)):
                    for i in range(m):
                        x = x0 + 13.4 * i
                        k.box(x, x + 12.4, y - 1.5, y + 1.5, low + 0.9, low + 1.8, MACHINE)
                        k.box(x + 0.4, x + 12.0, y - 1.7, y + 1.7, low + 1.7, low + (4.6 if (i + m) % 3 else 3.2), PLATES if i % 2 else PIERS, STONE)
                for i in range(9):
                    k.box(-52 + 12.6 * i, -51.4 + 12.6 * i, -0.9, -0.4, low + 1.2, low + 5.4, STONE)
                    k.box(-53.2 + 12.6 * i, -50.2 + 12.6 * i, -1.0, -0.3, low + 5.3, low + 5.7, LAMP)
            with laid(k):
                # Crates in piles on the quay, behind the silos.
                for i in range(9):
                    for j in range(2 + (i * 5 + s) % 3 if abs(i - 4) < 4 else 1):
                        for g in range(1 + (i + j) % 2):
                            k.box(-24 + 5.6 * i, -21.3 + 5.6 * i, *sorted((-31.4 - 6.6 * g, -37.4 - 6.6 * g)), z + 6.2 + 2.8 * j + 0.06 * g, z + 8.9 + 2.8 * j + 0.06 * g, (PLATES, PIERS, STONE)[(i + j + g) % 3], STONE)
    # On the highest shed: a hut, machines, a trough.
    plant(k, -36, 35, z + 33, 3.3, 0)
    bed(k, (-48.4, -44.4, 16, 28), z + 33, 1.0)
    bed(k, (-28, -16, 45, 48.6), z + 33, 1.0)
    cannons(k, [(-41, 27, 2.6), (-29, 40, 2.6)], z + 33, 4.4, turn - PI / 2)


# ---- Halls (among the vaults) ----

def bloc10(k, p, s):
    """The great market: everything under one roof as heavy as a hill, that comes down almost to the ground; two
    slopes, a ring of glass between them, windows thrown out of its flanks; a corner of it bitten out for a garden."""
    z, low = 46.0, 34.0
    a, b, c, d, e = (-51, 50, -48, 51), (-34, 31, -29, 36), (-31, 28, -26, 33), (-17, 9, 0, 13), (12, 56, -56, -14)
    stand(k, 95, z, s + 9, [(rect(*e), low, BANDS, DECK)])
    with k.heap("body"):
        i = (a[0] + 4, a[1] - 4, a[2] + 4, a[3] - 4)
        k.box(*i, z - 0.4, z + 6.6, BANDS, ROOF)
        k.loft([(rect(*a), z + 5.4), (rect(*a), z + 7.4), (rect(*b), z + 24)], [STONE, ROOF], ROOF, STONE)
        k.box(*c, z + 23.6, z + 27.6, BANDS, ROOF)
        k.loft([(rect(c[0] - 1.2, c[1] + 1.2, c[2] - 1.2, c[3] + 1.2), z + 27), (rect(c[0] - 1.2, c[1] + 1.2, c[2] - 1.2, c[3] + 1.2), z + 28.4), (rect(*d), z + 43)], [STONE, ROOF], ROOF, STONE)
        k.box(d[0] + 1.5, d[1] - 1.5, d[2] + 1.5, d[3] - 1.5, z + 42, z + 46, BANDS, ROOF)
    if k.far:
        return lift(k, 47.0, 44.0, 6.8, 7.6, z - 2, 84)
    bitten = lambda x, y: x > e[0] - 0.6 and y < e[3] + 0.6
    # Ribs down both slopes; under the eaves their feet, blades in a row.
    for lo, hi, h0, h1, m in ((a, b, z + 7.4, z + 24, 9), ((c[0] - 1.2, c[1] + 1.2, c[2] - 1.2, c[3] + 1.2), d, z + 28.4, z + 43, 6)):
        for n, ((p0, p1), (q0, q1)) in enumerate(zip(sides(lo), sides(hi))):
            m_ = k.by(m, 2, 0)
            for i in range(m_ + 1):
                t = min(max(i / m_, 0.008), 0.992)
                u, v = [(lerp(f[0], g[0], t), lerp(f[1], g[1], t)) for f, g in ((p0, p1), (q0, q1))]
                if bitten(*u):
                    # (What is left of it, above the garden.)
                    x = max((j / 20 for j in range(21) if bitten(lerp(u[0], v[0], j / 20), lerp(u[1], v[1], j / 20))), default=0) + 0.05
                    if x > 0.8:
                        continue
                    u, h = (lerp(u[0], v[0], x), lerp(u[1], v[1], x)), lerp(h0, h1, x)
                else:
                    h = h0
                with laid(k):
                    k.bar((*u, h + 0.2), (*v, h1 + 0.2), 1.0 if i % 3 else 1.7, 1.8, STONE)
                    if k.near and lo is a and h == h0:
                        with k.wall(p0, p1):
                            x = math.dist(p0, u)
                            k.box(x - 0.5, x + 0.5, z - 0.3, z + 6, -3.6, -0.5, STONE)
            if not k.near:
                continue
            # Windows thrown out between them, in a slant.
            l = math.dist(p0, p1)
            run = abs((q0[1] - p0[1]) if n == 0 else (p0[0] - q0[0]) if n == 1 else (p0[1] - q0[1]) if n == 2 else (q0[0] - p0[0]))
            for i in range(m):
                for j in range(2 if lo is a else 1):
                    t, f = (i + 0.5) / m, 0.22 + 0.36 * j
                    if (i * 2 + j + n) % 3 == 0:
                        continue
                    x, y = lerp(lerp(p0[0], p1[0], t), lerp(q0[0], q1[0], t), f), lerp(lerp(p0[1], p1[1], t), lerp(q0[1], q1[1], t), f)
                    if x > e[0] - 5 and y < e[3] + 5:
                        continue
                    w = 2.9 if lo is a else 2.4
                    h = lerp(h0, h1, f)
                    with k.wall(p0, p1):
                        x = lerp(l * t, lerp(math.dist(p0, (q0[0], p0[1]) if n % 2 == 0 else (p0[0], q0[1])), l - math.dist(p1, (q1[0], p1[1]) if n % 2 == 0 else (p1[0], q1[1])), t), f)
                        with laid(k):
                            thrown(k, x - w, x + w, h - 0.6, h + 4.2, -run * f + 1.4, root=-run * f - 6.5, lip=0.45)
    # Where it is bitten: the hall seen from the garden, mullions as tall as it is, floors, a gallery thrown out.
    for (x0, y0), (x1, y1), hs in (((50, e[3]), (e[0], e[3]), (5, 7.4, 20, 27, 31, 27)), ((e[0], e[3]), (e[0], -48), (27, 24, 17, 9, 6))) if k.near else ():
        l = math.dist((x0, y0), (x1, y1))
        # (Seen from the garden, left to right.)
        with laid(k), k.wall((x1, y1), (x0, y0)):
            m = len(hs) * 2
            for i in range(m + 1):
                f = min(max(i / m, 0.02), 0.98)
                j = (1 - f) * (len(hs) - 1)
                h = lerp(hs[int(j)], hs[min(int(j) + 1, len(hs) - 1)], j - int(j))
                k.box(l * f - 0.45, l * f + 0.45, low - SINK, z + h - 1.0, -0.4, 1.5 if i % 3 else 2.3, STONE)
            for h, f0, f1 in ((z - 0.6, 0.0, 1.0), (z + 6.2, 0.1, 0.9)):
                k.box(l * f0 + 0.3, l * f1 - 0.3, h, h + 1.1, -0.5, 2.7, STONE, DECK)
            thrown(k, l * 0.42, l * 0.62, z + 8.4, z + 14.6, 5.0, lip=0.8)
    # The garden: down in steps, a water, stones.
    if k.near:
        with laid(k):
            for i in range(4):
                k.box(13.5, 22 - 2 * i, -47 + 3 * i, -16.5, low + 1.2 * i - 0.05, low + 1.2 * (i + 1), STONE, DECK)
        lamps(k, (26, -50), (49, -50), low, 6)
    pool(k, (26, 48, -46, -32), low, 5, s)
    for i in range(3):
        bed(k, (26 + 8 * i, 32 + 8 * i, -28, -18.5), low, 0.9 + 0.6 * (i % 2))
    # The ridge: lights in a row, and one lift.
    cannons(k, [(-13 + 6 * i, 6.5, 2.1) for i in range(4)], z + 46, 2.6, -PI / 2)
    lift(k, 47.0, 44.0, 6.8, 7.6, z - 10, 84, 0)
    rooms(k, (-50.4, -40, -51.4, -44.6), z, z + 5, s + 3, (2,), 1.2, 5, 4, 1)


def bloc11(k, p, s):
    """A library: eight long vaults side by side, each of its own length and height, the highest off the middle; their
    mouths deep in shade, a line of light along each crown; a reading garden where the middle ones hold back."""
    z, low, w = 46.0, 34.0, 12.6
    court = rect(-13.4, 12.6, -56, -24)
    stand(k, 95, z, s + 12, [(court, low, BANDS, WATER)])
    lined(k, court, low, z, 8, s, 2)
    spans = ((-51, 14, 8), (-46, 30, 14), (-38, 42, 21), (-23, 51, 31), (-20, 51, 38), (-44, 47, 27), (-51, 33, 17), (-34, 20, 9))
    n = k.by(12, 5, 2)
    for i, (y0, y1, h) in enumerate(spans):
        x, t, a = -51 + w * (i + 0.5) + 0.6, z + h, PI / 2
        with k.at(x, 0, 0, a), k.part():
            with k.heap("body"):
                # (Every other one a hand wider: no two walls in one plane.)
                k.barrel(y0, y1, w + 0.3 * (i % 2), z - 0.4, t, 5.6, BANDS, ROOF, STONE, n)
            if not k.far:
                with k.heap("cut"):
                    # Its mouths.
                    for q in ((y0 - 1, y0 + 4.4), (y1 - 4.4, y1 + 1))[: k.by(2, 1, 0)]:
                        k.barrel(*q, w - 2.6, z + 1.0, t - 0.4, 4.7, STONE, STONE, BANDS, k.by(8, 4, 3))
        if k.far:
            continue
        near = [spans[j][2] if 0 <= j < 8 else -1 for j in (i - 1, i + 1)]
        with laid(k), k.at(x, 0, 0, a):
            # (y toward -x.) The crown opens; ribs over it; uprights in its mouths.
            if k.near:
                k.box(y0 + 5, y1 - 5, -1.5, 1.5, t + 5.0, t + 6.5, STONE, BANDS)
                k.box(y0 + 5.4, y1 - 5.4, -0.35, 0.35, t + 6.3, t + 6.75, LAMP)
                m = max(3, round((y1 - y0) / 13))
                for j in range(m + 1):
                    q = lerp(y0 + 2.2, y1 - 2.2, j / m)
                    k.barrel(q - 0.45, q + 0.45, w + (0.9 if i % 2 else 0.6), t - 2.4, t + 0.1, 6.0 if i % 2 else 6.15, STONE, STONE, STONE, 10)
                for e, g in ((y0, 1), (y1, -1)):
                    for q in (-3.0, 0.0, 3.0):
                        o = sorted((e + g * 1.2, e + g * 4.6))
                        k.box(*o, q - 0.35, q + 0.35, z + 0.8, t + 4.1 - abs(q) * 0.45, STONE)
                    for q in range(1, max(2, round(h / 8))):
                        o = sorted((e + g * 0.8, e + g * 4.6))
                        k.box(*o, -w / 2 + 1.0, w / 2 - 1.0, z + 8 * q, z + 8 * q + 1.0, STONE, DECK)
        # Its flanks, where they stand over the neighbours: uprights, floors, rooms.
        for g, h1, j in ((-1, near[0], i - 1), (1, near[1], i + 1)):
            if h - max(h1, 0) < 6.5:
                continue
            b0, b1 = z + max(h1, 0) + (6.4 if h1 > 0 else 0.6), t - 1.6
            u = x + g * w / 2
            q = ((u, y0 + 1), (u, y1 - 1)) if g > 0 else ((u, y1 - 1), (u, y0 + 1))
            if b1 - b0 > 2:
                cells(k, *q, b0, b1, 1.1, 8.6, 5.4, 4, s + 3 * i, heads=0.2, w=1.1, most=2.4)
            # And past its neighbour's end, down to the ground.
            for v0, v1 in ((y0, spans[j][0]), (spans[j][1], y1)) if 0 <= j < 8 else ():
                if v1 - v0 > 7 and h1 > 0:
                    q = ((u, v0 + 0.6), (u, v1 - 0.6)) if g > 0 else ((u, v1 - 0.6), (u, v0 + 0.6))
                    cells(k, *q, z + 0.6, b0 - 1.0, 1.1, 7.4, 6, 2, s + i, heads=0.2, w=1.1, most=2.4)
    if k.far:
        lift(k, -46.0, 47.0, 6.2, 7.0, z - 2, 76)
        return lift(k, 44.6, 27.0, 7.0, 8.0, z - 2, 87.4)
    # The garden: stones to cross the water, a stair down, a bridge.
    if k.near:
        with laid(k):
            for i in range(8):
                k.box(-9 + 2.6 * i, -7.2 + 2.6 * i, -34 - 1.1 * i, -31.6 - 1.1 * i, low - SINK, low + 0.6, STONE)
            for i in range(6):
                k.box(8.4, 12.2, -51 + 2.2 * i, -26, low + 1.7 * i - 0.05, low + 1.7 * (i + 1), STONE, DECK)
            k.box(-12.6, 11.8, -52.6, -51.2, low - 1, low + 1.0, STONE)
        for i in range(2):
            bed(k, (-12.6, -9.6, -50 + 9 * i, -43 + 9 * i), low, 1.4)
        lamps(k, (-12, -28), (6, -28), low, 6)
    tie(k, (-14.6, -46), (13.8, -46), z + 1.0, 3.6, 4.0)
    # The low roofs round it.
    for q, m in (((-50.4, -39.4, 17, 50), 1), ((-37, -26.6, 33, 50), 2), ((38.4, 50.6, -50, -36.5), 3), ((38.4, 50.6, 23, 50), 4), ((26, 37, 36.4, 50), 5), ((-37, -26.6, -50.6, -48), 6)):
        roofs(k, q, z, 6.4, s + 20 + m, 3.4)
    lift(k, 44.6, 27.0, 7.0, 8.0, z - 10, 93.4 - 6, 0)
    lift(k, -46.0, 47.0, 6.2, 7.0, z - 10, 76, PI / 2)


def pavilion(k, x, y, a, z, h, s, kind=0):
    """A square house: blades at its corners, floors that go on out; over it a slope that rises to an upright window, or a
    terrace with cannons of light. A tall one steps back into one of its corners."""
    parts = [(x, y, a, z, h)]
    if h >= k.by(17, 17, 99):
        g = ((1, 1), (-1, 1), (-1, -1), (1, -1))[s % 4]
        parts = [(x, y, a, z, h * 0.52), (x + 1.5 * g[0], y + 1.5 * g[1], a - 1.9, z + h * 0.52, h * 0.48)]
    for i, (x, y, b, z0, t) in enumerate(parts):
        last, q, top = i == len(parts) - 1, b - 1.3, z0 + t
        if not k.near:
            if last and not k.far and kind % 4 != 2:
                with k.at(x, y, 0, (kind % 4) * PI / 2), section(k):
                    k.plate([(-b, z0 - 0.4), (b, z0 - 0.4), (b, top + 0.6), (-b * 0.42, top + 6.0), (-b, top + 6.0)], -b, b, BANDS, BANDS, None, ROOF)
            else:
                k.box(x - b, x + b, y - b, y + b, z0 - 0.4, top + k.by(0, 0.5, 5.0), BANDS, ROOF)
            continue
        k.box(x - q, x + q, y - q, y + q, z0 - 0.4, top, BANDS, ROOF)
        if last and kind % 4 != 2:
            with k.at(x, y, 0, (kind % 4) * PI / 2), section(k):
                k.plate([(-b, top - 0.9), (b, top - 0.9), (b, top + 0.6), (-b * 0.42, top + 6.0), (-b, top + 6.0)], -b, b, STONE, STONE, None, ROOF)
        else:
            k.box(x - b, x + b, y - b, y + b, top - 0.9, top + 0.5, STONE, ROOF)
        with laid(k):
            for gx in (-1, 1):
                for gy in (-1, 1):
                    u, v = x + gx * (b - 0.8), y + gy * (b - 0.8)
                    k.box(u - 0.95, u + 0.95, v - 0.95, v + 0.95, z0 - 0.3, top - 0.7, STONE)
            n = max(1, round(t / 5.4))
            for j in range(1, n):
                e = b - 0.25
                k.box(x - e, x + e, y - e, y + e, z0 + t * j / n - 0.45, z0 + t * j / n + 0.45, STONE, DECK)
            for m, (f, g) in enumerate(sides((x - q, x + q, y - q, y + q))):
                with k.wall(f, g):
                    v = q + 1.5 * ((m + s) % 3 - 1)
                    k.box(v - 0.4, v + 0.4, z0 - 0.3, top - 0.7, -0.4, 1.0, STONE)
                    if (m + s + i) % 3 == 0:
                        j = (s + m) % n
                        thrown(k, v + 0.7, 2 * q - 1.0, z0 + t * j / n + 0.8, z0 + t * (j + 1) / n - 0.8, 2.4 + 0.5 * (s % 3))
            if last and kind % 4 != 2:
                # Its window, tall, set in the upright side of the slope.
                with k.at(x, y, 0, (kind % 4) * PI / 2), k.wall((-b, -b), (b, -b)):
                    thrown(k, 1.0, 2 * b - 1.0, top + 0.9, top + 5.4, 0.55, lip=0.5, deep=0.9)
            elif last:
                rim(k, (x - b + 0.2, x + b - 0.2, y - b + 0.2, y + b - 0.2), top + 0.5, 1.0, 0.6)
                cannon(k, x - b * 0.4, y - b * 0.3, 2.0, top + 0.5, 3.6, -PI / 2)
                cannon(k, x + b * 0.4, y + b * 0.3, 2.0, top + 0.5, 3.0, -PI / 2)


def bloc12(k, p, s):
    """A school: twenty-odd square houses in a field, each with its own light from the roof, low at the edges and climbing
    to one of them; sunken lanes between, three places left open: a water, a garden, a square."""
    z, low, step, a = 46.0, 36.5, 20.8, 7.4
    at = lambda i: -41.6 + step * i
    lanes = [(rect(at(i) + a + 0.6, at(i + 1) - a - 0.6, -56, 56), low, BANDS, DECK) for i in range(4)] + [(rect(-56, 56, at(j) + a + 0.6, at(j + 1) - a - 0.6), low + 0.8, BANDS, DECK) for j in range(4)]
    if k.far:
        lanes = ()
    elif not k.near:
        lanes = lanes[::2]
    stand(k, 95, z, s + 14, lanes)
    high = ((7, 12, 6, 10, 15), (13, None, 9, 18, 8), (6, 17, 25, None, 13), (15, 23, 39, 21, 9), (8, 14, 22, 12, None))
    for j, row in enumerate(high):
        for i, h in enumerate(row):
            if h and (not k.far or h > 17):
                pavilion(k, at(i), at(j), a, z, h, s + 3 * i + 5 * j, i * 3 + j * 2 + (i * j) % 3)
    if k.far:
        for j in (0, 2, 4):
            k.box(at(0) - a, at(4) + a, at(j) - a, at(j) + a, z - 0.4, z + (11, 13, 14)[j // 2], BANDS, ROOF)
        return lift(k, at(4) + 3.4, at(4) + 3.4, 6.0, 7.0, z - 2, 76)
    b = a + 0.4
    # The three places.
    x, y = at(1), at(1)
    pool(k, (x - b, x + b, y - b, y + b), z, 5, s)
    x, y = at(3), at(2)
    for i in range(3):
        bed(k, (x - b, x + b - 3.4 * (i % 2), y - b + 5.4 * i, y - b + 5.4 * i + 3.6), z, 0.8 + 0.7 * i)
    x, y = at(4), at(4)
    if k.near:
        with laid(k):
            for i in range(4):
                k.box(x - b + 1.9 * i, x + b, y - b + 1.9 * i, y + b, z + 0.8 * i - 0.05, z + 0.8 * (i + 1), STONE, DECK)
    lift(k, x + 3.4, y + 3.4, 6.0, 7.0, z - 8, 76, PI / 4)
    # Bridges from house to house over the lanes; lights in them.
    r = random.Random(s)
    for j in range(k.by(5, 0, 0)):
        for i in range(5):
            if high[j][i] and i < 4 and high[j][i + 1] and (i * 2 + j) % 3 != 1:
                tie(k, (at(i) + a - 1.2, at(j) + r.uniform(-3, 3)), (at(i + 1) - a + 1.2, at(j) + r.uniform(-2, 2)), z + 0.7, 2.8, 3.6)
            if high[j][i] and j < 4 and high[j + 1][i] and (i + j * 2) % 3 == 0:
                tie(k, (at(i) + r.uniform(-3, 3), at(j) + a - 1.2), (at(i) + r.uniform(-2, 2), at(j + 1) - a + 1.2), z + 0.7, 2.8, 3.6)
    for i in range(4):
        q = at(i) + step / 2
        lamps(k, (q, -49), (q, 49), low, 24, 1.6)
        for j in range(k.by(4, 0, 0)):
            bed(k, (q - 1.3, q + 1.3, at(j) - 4, at(j) + 5), low, 0.9)
