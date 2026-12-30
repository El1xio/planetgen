"""Twelve more megablocks of the city's own style (recettes.py): each has a plan figure of its own, that one
tells from its outline: a street from corner to corner, a crescent, an H, a snail, a valley, a comb, a wheel, a
chasm, a field of drums, one great roof, a fan, a field of pavilions. The masses are split by a lit cleft lined
with bronze, slabs slide over one another, ribs leave the walls, water and lanterns lie in the hollows."""
import math
import random
from kit import (curve, BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, UNDER, WATER, grown, lerp, rect, ring, square)
from mathutils import Matrix
from grammaire import (SINK, basin, cleft, clutter, conduits, cornice, fans, flute, fluted, gangway, glass_house, louvres, niche, pad, panel, parapet, pier, rib_hall, rib_over,
                       saw, skylight, span, stratum, tank, tray)


# ---- The words they share ----

def block(k, h, foot=18.0, tall=90.0, far=PIERS):
    """The body of a megablock, its foot buried."""
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * tall, h, STONE, foot=foot, sides=[k.style["mur"] if k.near else far] * 4)


def bulk(k, o, z1, tall, near=None, far=PIERS, foot=18.0, top=ROOF, bevel=0.6):
    """A mass on any outline, its foot buried, its eaves planed."""
    with k.heap("body"):
        if k.near:
            k.loft([(o, -0.35 * tall), (o, foot), (o, z1 - bevel), (grown(o, -bevel), z1)], [UNDER, near or k.style["mur"], STONE], top, TRIM, (0, 0, 2))
        else:
            k.loft([(o, -0.35 * tall), (o, foot), (o, z1)], [UNDER, far], top, TRIM)


def front(k, a, b, foot, h, seed, ribs=1, thin=False, low=True):
    """A side of a block, or any stretch of one: panels of unequal width between piers, some of which go on
    over the roof. thin: nothing deep is cut in it; low: its base has its belt and its pipes."""
    if k.far:
        return
    r, (wide, out), l = random.Random(seed), k.style["pilier"], math.dist(a, b)
    marks, x = [0.0], 0.0
    while x < l:
        x += r.uniform(13, 25)
        marks.append(x)
    marks = [m * l / marks[-1] for m in marks]
    free = range(1, len(marks) - 1)
    over, last = r.sample(free, min(ribs, len(free))), None
    with k.wall(a, b):
        for x0, x1 in zip(marks, marks[1:]):
            w = x1 - x0
            last = r.choice([q for q in k.style["panneaux"] if q != last and (q != "cleft" or (w < 21 and not thin)) and (q not in ("loft", "screen") or w > 9)])
            panel(k, last, x0 + wide * 0.68, x1 - wide * 0.68, foot + 0.2, foot + (h - foot) * r.uniform(0.38, 0.66), h - 5.5, random.Random(r.random()))
        for i, x in enumerate(marks):
            if i in over and 6 < x < l - 6:
                rib_over(k, x, foot * 0.4 if k.near else foot, h, r.uniform(4, 8), r.uniform(8, 13))
            elif k.near or i % 3 == 0:
                pier(k, min(max(x, wide * 0.7), l - wide * 0.7), wide, out, -1 if k.near and low else foot, h - 3.2, k.style["mur"])
        cornice(k, 0.4, l - 0.4, h - 4, 2.4, out + 0.9)
        if k.near and low:
            cornice(k, 0.4, l - 0.4, foot - 0.8, 2, out + 0.4)
            conduits(k, l, foot - 1.4, seed)


def windows(k, a, b, z0, z1, pitch=4.4, deep=1.4, share=0.6, back=BANDS, ends=0.0, arched=False):
    """A row of tall windows in the wall from a to b (left to right from outside)."""
    l = math.dist(a, b) - 2 * ends
    if not k.near or l < pitch * 0.8:
        return
    n = max(1, int(l / pitch))
    with k.heap("cut"), k.wall(a, b):
        for j in range(n):
            x = ends + l * (j + 0.5) / n
            if arched:
                k.arch(x, l / n * share, z0, z1, -deep, 0.6, STONE, back, n=5)
            else:
                niche(k, x, l / n * share, z0, z1, deep, back)


def slab(k, o, z0, z1, gap=1.4, wall=None, top=ROOF, lip=True):
    """A slab on any convex outline that seems to float over a dark band of windows."""
    wall = wall or k.style["mur"]
    if k.far:
        return k.prism(o, z0 - SINK, z1, wall, top)
    k.prism(grown(o, -1.5), z0 - SINK, z0 + gap + 0.2, BANDS)
    k.prism(o, z0 + gap, z1, wall, top, bevel=0.35)
    if lip and k.near:
        parapet(k, grown(o, -0.5), z1, 0.9, 0.5)


def bow(k, a, b, rise, w=1.2, t=1.6, lean=0.45, n=9):
    """A rib that flies from a to b, highest nearer to a (lean)."""
    if k.far:
        return
    q = [tuple(lerp(a[i], b[i], f) for i in range(2)) + (lerp(a[2], b[2], f) + rise * u,) for f, u in ((0, 0), (lean * 0.35, 0.72), (lean, 1.0), (lerp(lean, 1, 0.6), 0.78), (1, 0))]
    q = curve(q, n) if k.near else [q[0], q[2], q[4]]
    m = len(q) - 1
    k.beam(q, w, [lerp(t, t * 0.62, i / m) for i in range(m + 1)], k.style["metal"])


def flight(k, a, b, wide, z0, z1):
    """Stairs from a (low) to b (high), `wide` across."""
    l = math.dist(a, b)
    if not k.near:
        return
    n = max(3, round((z1 - z0) / 0.8))
    with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            k.box(l * i / n, l + 0.4, -wide / 2, wide / 2, z0 - SINK, lerp(z0, z1, (i + 1) / n) - 0.06, STONE, DECK)


def arc(k, c, prof, a0, a1, n, mats):
    """A piece of a ring, its angles in degrees."""
    k.hoop(prof, n, mats, c, (math.radians(a0), math.radians(a1)))


def on(c, r, a):
    """The point at a radius and an angle (degrees) of a centre."""
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def shrubs(k, spots, z):
    """Round low trees."""
    if k.near:
        for i, (x, y) in enumerate(spots):
            t = 1 + 0.35 * math.sin(i * 2.6)
            k.lathe([(0, z - 0.1), (0.9 * t, z + 0.4), (1.15 * t, z + 1.5 * t), (0.6 * t, z + 2.4 * t), (0, z + 2.6 * t)], 6, SHELL, (x, y))


# ---- Monumental: in the place of court ----

def bloc1(k, p, s):
    """The processional way: a street of stairs from corner to corner between the two halves of a ministry,
    under a nave of bronze ribs that thins out toward the light."""
    h = 75.0
    block(k, h)
    lo, hi = lambda x: lerp(-7.0, -14.0, (x + 71) / 142), lambda x: lerp(6.0, 11.0, (x + 71) / 142)
    front(k, (-39, -50), (50, -50), 18, h, s + 1)
    front(k, (50, -50), (50, 30), 18, h, s + 2, 2)
    front(k, (34, 50), (-50, 50), 18, h, s + 3)
    front(k, (-50, 50), (-50, 25), 18, h, s + 4, 0)
    front(k, (-50, 15.6), (-50, -40.6), 18, h, s + 5, 2)
    with k.at(turn=PI / 4):
        # Three landings, each piece of the hole a little into the lower one.
        steps = ((-80, -26, 47.0), (-26, 18, 52.4), (18, 80, 57.8))
        with k.heap("cut"):
            for x0, x1, z in steps:
                a = x0 - 1.5
                k.prism([(a, lo(a)), (x1, lo(x1)), (x1, hi(x1)), (a, hi(a))], z, h + 6, k.by(STONE, PIERS, PIERS), ROOF, DECK)
        for x0, x1, z in steps:
            a, b = max(x0, -62) + 1.5, min(x1, 58) - 1.5
            windows(k, (a, hi(a)), (b, hi(b)), z + 0.6, h - 5, 8.4, 3.2, 0.62, arched=True)
            windows(k, (b, lo(b)), (a, lo(a)), z + 1.2, h - 4, 5.2, 1.6, 0.5)
        for x, z0, z1 in ((-26, 47, 52.4), (18, 52.4, 57.8)):
            flight(k, (x - 8.5, (lo(x) + hi(x)) / 2), (x - 0.9, (lo(x) + hi(x)) / 2), hi(x) - lo(x) + 0.5, z0, z1)
        # Its water, its lantern, and the light at the foot of its walls.
        basin(k, [(-20, -6.0), (4, -6.8), (4, 1.8), (-20, 1.2)], 52.4)
        glass_house(k, 34, -2.5, 4.4, 57.8, h + 9, 6, 0.2, 0.3)
        if k.near:
            for x in (-56, -46, -10, 0, 46):
                k.box(x - 2, x + 2, lo(x) - 0.2, lo(x) + 0.25, 49.4 if x < -26 else 54.8 if x < 18 else 60.2, 49.8 if x < -26 else 55.2 if x < 18 else 60.6, LAMP)
        # The nave: ribs that climb one wall and come down on the roof across.
        n = k.by(13, 5, 0)
        for i in range(n):
            x = lerp(-55, 57, (i / (n - 1)) ** 1.15)
            z, up = 47.0 if x < -26 else 52.4 if x < 18 else 57.8, lerp(10.5, 6.0, i / (n - 1))
            way = [(x, hi(x) - 0.7, z - 0.2), (x, hi(x) - 1.0, h - 7), (x, hi(x) - 2.4, h + up * 0.6), (x, hi(x) - 7, h + up), (x, lo(x) + 1.5, h + up * 0.66), (x, lo(x) - 3.4, h - 0.4)]
            way = way[:1] + curve(way[1:], 9) if k.near else [way[0], way[2], way[3], way[5]]
            k.beam(way, 1.15, [1.9] + [lerp(1.9, 1.0, j / (len(way) - 2)) for j in range(len(way) - 1)], TRIM, (1, 0, 0))
        # North-west: the higher half, split again by the cleft.
        cleft(k, (-24, -18.4, 7.2, 53), 30, h, 12)
        slab(k, [(-59, 9.5), (-27, 9.5), (-27, 40), (-29, 40)], h, h + 4.2)
        slab(k, [(-15.5, 12.5), (53, 12.5), (25, 41), (-15.5, 41)], h, h + 5)
        slab(k, [(-11, 9.6), (36, 11), (16, 31), (-11, 34)], h + 5, h + 9.3)
        if not k.far:
            slab(k, [(-8, 14), (15, 14), (10, 26), (-8, 29)], h + 9.3, h + 12)
            if k.near:
                louvres(k, (-6, 6, 16, 24), h + 12, 1.8)
            rib_hall(k, (-50, -31, 12, 20), h + 4.2, 4.6, 4.6)
            clutter(k, (-39, -29, 22, 29), h + 4.2, 5, 2.4, s + 11, False)
            clutter(k, (-9, 22, 33.5, 39.5), h + 5, 5.5, 2.6, s + 12, False)
            clutter(k, (32, 41, 14, 24), h + 5, 5, 2.4, s + 13, False)
            clutter(k, (-14, 16, 43, 53), h, 7, 3, s + 14, False)
            span(k, (-28.5, 17), (-13.8, 18), h + 5.2, 3.2)
            span(k, (-28.5, 32), (-13.8, 30.5), h - 8, 3.0)
        # South-east: a ribbed hall along the way, the lower roofs behind it.
        rib_hall(k, (-36.5, 30, -33, -17.6), h, 11.5, 6.8)
        slab(k, [(-16, -52), (15, -52), (30, -36), (-31.5, -36)], h, h + 3.6)
        if not k.far:
            clutter(k, (-14, 13, -50, -38), h + 3.6, 7.5, 3, s + 15, False)
            pad(k, 39, -22.4, 6.0, h, 3.2)
            clutter(k, (-8, 8, -60, -53.6), h, 6, 3, s + 16, False)
            clutter(k, (-50, -39, -18.6, -13.4), h, 5, 2.6, s + 17, False)
            basin(k, [(17, -46), (25, -38), (17, -38)], h + 3.6)
            for x, y, r, t in ((-62, 7.6, 0.4, 13), (-60.6, 8.6, 0.3, 8), (50, -17, 0.4, 14)):
                k.mast(x, y, h - SINK, r, t)


def bloc2(k, p, s):
    """The forum: a crescent of offices that rises by steps round a sunken round square, its ribs leaving the
    colonnade for the roofs; the square opens on the street by one broad stair."""
    h, low, c, R = 70.0, 53.0, (3.0, -10.0), 29.0
    block(k, h)
    front(k, (-50, -50), (-15, -50), 18, h, s + 1)
    front(k, (21, -50), (50, -50), 18, h, s + 2)
    front(k, (50, -50), (50, 50), 18, h, s + 3)
    front(k, (50, 50), (-12.6, 50), 18, h, s + 4, 2)
    front(k, (-18, 50), (-50, 50), 18, h, s + 6, 0)
    front(k, (-50, 50), (-50, -50), 18, h, s + 5)
    n = k.by(48, 14, 8)
    with k.heap("cut"):
        k.prism(ring(*c, R, n), low, h + 5, k.by(STONE, PIERS, PIERS), ROOF, DECK, edges=[1] * n)
        k.prism([(-14, -60), (20, -60), (24, -18), (-18, -18)], low, h + 5, k.by(STONE, PIERS, PIERS), ROOF, DECK)
        if not k.far:
            k.prism(ring(*c, 21, n), low - 1.6, low + 1, STONE, ROOF, DECK, edges=[1] * n)
            k.prism(rect(-13, 19, -60, -41), low - 4.8, low + 1, STONE, ROOF, DECK)
    # Steps down to the round, and to the street.
    if k.near:
        for j in range(2):
            arc(k, c, [(20.2 - j * 0.9, low - 1.9), (21.4, low - 1.9), (21.4, low - 0.55 - j * 0.55), (20.2 - j * 0.9, low - 0.55 - j * 0.55)], -20, 250, 20, [DECK, STONE, DECK, STONE])
        flight(k, (3, -46.5), (3, -40.6), 31.6, low - 4.8, low)
        k.box(-12.6, 18.6, -49.9, -49.0, low - 5.1, low - 3.7, STONE)
        for x in (-12.4, 18.4):
            k.box(x - 0.5, x + 0.5, -49.9, -48.9, low - 5.1, low - 2.4, TRIM)
            k.box(x - 0.3, x + 0.3, -49.7, -49.1, low - 2.45, low - 1.9, LAMP)
    # The water, not in the middle, and the lantern in it.
    if k.far:
        with k.heap("body"):
            for q in ((-48, -23, -47.5, -31), (34, 48, 36, 48)):
                k.box(*q, h - 1, h + 4, PLATES, ROOF)
    else:
        basin(k, [on((8, -4), 10.5, a) for a in range(12, 372, 45)], low - 1.6)
    if k.far:
        k.box(8, 15, -5, 2, low - 1, h + 13, BANDS, ROOF)
    else:
        glass_house(k, 11.5, -1.5, 3.8, low - 1.6, h + 12, 6, 0.5, 0.3)
    if k.near:
        for i in range(5):
            k.box(-6 + 2.7 * i, -4 + 2.7 * i, -11.2 + 1.5 * i, -9 + 1.5 * i, low - 1.9, low - 1.1, STONE)
    # The crescent: four lengths, each higher than the last until the cleft, then falling away.
    lengths = ((152, 199, 5.0, 45.0), (111, 151, 10.0, 47.0), (45, 103, 14.0, 47.5), (-18, 44, 9.0, 45.5))
    for j, (a0, a1, up, r1) in enumerate(lengths):
        m = k.by(round((a1 - a0) / 6.4), 5, 2)
        if k.far:
            arc(k, c, [(R + 1, h - SINK), (r1, h - SINK), (r1, h + up + (3 if j == 2 else 0)), (R + 1, h + up + (3 if j == 2 else 0))], a0, a1, m, [TRIM, PIERS, SHELL, PIERS])
            continue
        z = h + up - 4.4
        if up > 6:
            arc(k, c, [(R + 2, h - SINK), (r1 - 1, h - SINK), (r1 - 1, z + 0.2), (R + 2, z + 0.2)], a0 + 0.8, a1 - 0.8, m, [TRIM, PIERS, ROOF, PIERS])
        arc(k, c, [(R + 2.6, z - SINK), (r1 - 1.8, z - SINK), (r1 - 1.8, z + 1.7), (R + 2.6, z + 1.7)], a0 + 1.4, a1 - 1.4, m, [TRIM, BANDS, ROOF, BANDS])
        arc(k, c, [(R + 0.7, z + 1.5), (r1, z + 1.5), (r1, z + 4.4), (R + 0.7, z + 4.4)], a0, a1, m, [TRIM, STONE, ROOF, STONE])
        if k.near:
            z += 4.4
            arc(k, c, [(r1 - 1.0, z - SINK), (r1 - 0.5, z - SINK), (r1 - 0.5, z + 1), (r1 - 1.0, z + 1)], a0 + 0.8, a1 - 0.8, m, [STONE, STONE, STONE, STONE])
            if j == 2:
                # The council hall: a ribbed glass back along the highest length.
                arc(k, c, [(35, z - SINK), (44.5, z - SINK), (44.5, z + 1.2), (42.6, z + 3.2), (39.8, z + 4.1), (37, z + 3.2), (35, z + 1.2)], a0 + 7, a1 - 9, m, [TRIM, STONE, SHELL, SHELL, SHELL, SHELL, STONE])
                for i in range(8):
                    a = lerp(a0 + 7, a1 - 9, i / 7)
                    k.beam([(*on(c, r, a), z + q) for r, q in ((34.6, 0), (34.7, 1.5), (36.9, 3.6), (39.8, 4.5), (42.7, 3.6), (44.8, 1.5), (44.9, 0))], 0.7, 0.8, TRIM)
            else:
                for i in range(3):
                    a = lerp(a0, a1, (i + 0.5) / 3)
                    with k.at(*on(c, 39.5, a), 0, math.radians(a)):
                        w = 0.22 * (a1 - a0)
                        [lambda: louvres(k, (-3.6, 3.6, -w / 2, w / 2), z, 1.9), lambda: skylight(k, (-3.2, 3.2, -w / 2, w / 2), z, 3.0), lambda: fans(k, (-3.4, 3.4, -w / 2, w / 2), z)][(i + j) % 3]()
    # The colonnade: a rib at each side of the round, up the wall, over the slabs and down behind them.
    step = 360 / 28
    for i in range(28):
        a = i * step
        if not (-20 < a < 200 or a > 341) or (not k.near and i % 3) or k.far or abs(a - 107) < 5:
            continue
        a = a - 360 if a > 341 else a
        up = next((u for a0, a1, u, _ in lengths if a0 - 1 <= a <= a1 + 1), 5.0)
        way = [(R - 0.7, low - 0.2), (R - 1.1, h - 5), (R - 0.9, h + up - 3), (R + 1.6, h + up + 2.4), (R + 7, h + up + 1.4), (R + 9.4, h + up - 0.4)]
        way = way[:1] + curve(way[1:], 7) if k.near else way[::2] + way[-1:]
        k.beam([(*on(c, r, a), z) for r, z in way], 1.1, [1.8] + [lerp(1.8, 0.9, j / (len(way) - 2)) for j in range(len(way) - 1)], TRIM)
    if k.near:
        for i in range(28):
            a0, a1 = i * step, (i + 1) * step
            if a1 < 206 or a0 > 334:
                windows(k, on(c, R, a1), on(c, R, a0), low + 0.7, h - 3.4, 6.5, 2.6, 0.56, arched=True)
        windows(k, (-15, -48), (-17.4, -30), low + 2, h - 4, 4.4)
        windows(k, (22.4, -30), (20.4, -48), low + 2, h - 4, 4.4)
    # The cleft: the crescent parts, and one sees through to the street behind.
    with k.at(*c, 0, math.radians(107)):
        cleft(k, (R - 0.5, 66, -2.1, 2.1), 36, h, 14)
    # Low roofs in the four corners.
    if not k.far:
        stratum(k, (-48, -23, -47.5, -31), h, h + 4)
        skylight(k, (-45.5, -34, -45, -34), h + 4, 4.6)
        louvres(k, (-31.5, -25, -45, -38), h + 4, 1.9)
        clutter(k, (-32.5, -24.5, -37, -32.5), h + 4, 4, 2, s + 11, False)
    clutter(k, (26, 48.5, -48.5, -28.5), h, 8, 3.6, s + 12, not k.far)
    clutter(k, (-48.5, -34, 24, 48.5), h, 7.5, 3.4, s + 13)
    clutter(k, (36, 48.5, 28, 48.5), h, 7, 3.4, s + 14)
    if not k.far:
        clutter(k, (-30, -14, 38.5, 48.5), h, 6, 3, s + 15, False)
        clutter(k, (4, 30, 40, 48.5), h, 6, 3, s + 16, False)
        for x, y, t in ((-47.5, -27.5, 17), (47.8, 26.6, 14), (30, 48, 11)):
            k.mast(x, y, h - SINK, 0.4, t)


def bloc3(k, p, s):
    """The archives, an H: two long houses and the reading room that bridges them, between a forecourt of
    stairs and, on the other side, a deep court of black water."""
    h, up, low = 75.0, 50.0, 36.0
    block(k, h)
    a, b = [(-15, -60), (24, -60), (20, -6), (-20, -6)], [(-20, 16), (18, 16), (14, 60), (-23, 60)]
    front(k, (-50, -50), (-16.6, -50), 18, h, s + 1)
    front(k, (24, -50), (50, -50), 18, h, s + 2)
    front(k, (50, -50), (50, -26), 18, h, s + 3)
    front(k, (50, -20), (50, 50), 18, h, s + 7, 2)
    front(k, (50, 50), (15.6, 50), 18, h, s + 4)
    front(k, (-23, 50), (-50, 50), 18, h, s + 5)
    front(k, (-50, 50), (-50, -50), 18, h, s + 6, 0)
    wall = k.by(STONE, PIERS, PIERS)
    with k.heap("cut"):
        k.prism(a, up, h + 8, wall, ROOF, DECK)
        k.prism(b, low, h + 8, wall, ROOF, DECK)
        if not k.far:
            k.prism([(-14.4, -60), (23.4, -60), (22.6, -40), (-16.2, -40)], up - 5.6, up + 1, STONE, ROOF, DECK)
            # Three arches under the reading room, no two of a width, from court to court.
            with k.wall((-20, -6), (20, -6)):
                for x, w, t in ((8.2, 8.4, 66), (19.6, 11, 69), (31.4, 8, 64)):
                    k.arch(x, w, up, t, -24, 1.5, STONE, TRIM)
    windows(k, a[3], a[0], up + 1.2, h - 4, 5.6, 2.4, 0.6, ends=1, arched=True)
    windows(k, (23.4, -49), a[2], up + 1.2, h - 4, 4.6, 1.6, 0.55, ends=1)
    windows(k, b[1], b[0], low + 2, up - 2.2, 4.4, 1.6)
    windows(k, b[0], (-22.4, 49), low + 3, 54, 4.6, 1.6, 0.55, ends=1)
    windows(k, b[0], (-22.4, 49), 56.4, h - 4, 4.6, 1.6, 0.55, ends=1)
    windows(k, (15, 49), b[1], low + 3, h - 4, 6.4, 2.4, 0.5, PIERS, ends=1)
    # The forecourt: a stair as wide as it, two waters unlike one another, and the walk between them.
    if k.near:
        flight(k, (3.5, -45), (3.5, -39.6), 38, up - 5.6, up)
        k.box(-14.6, 23.4, -49.9, -49, up - 5.9, up - 4.4, STONE)
        for x in (-12, 6.4, 21):
            k.box(x - 0.5, x + 0.5, -49.95, -48.9, up - 5.9, up - 3.2, TRIM)
            k.box(x - 0.3, x + 0.3, -49.7, -49.1, up - 3.25, up - 2.7, LAMP)
    basin(k, rect(-14, 1.6, -35, -12), up)
    basin(k, rect(8.6, 17, -35.5, -21), up)
    if k.near:
        for i in range(4):
            k.box(-12.4, -11, -33 + 5.4 * i, -30 + 5.4 * i, up - SINK, up + 2.6 + 1.3 * (i % 2), TRIM, bevel=0.1)
        # A gallery along the great arches, and stairs down from it to the water.
        k.box(-20.4, 18.4, 15.4, 20.4, up - 1.2, up - 0.06, STONE, DECK)
        k.box(-19.9, 17.9, 20.0, 20.35, up - SINK, up + 1.1, STONE)
        for x in (-13.5, -2, 9):
            k.beam([(x, 15.6, up - 9), (x, 16.6, up - 4), (x, 20, up - 1)], 1.0, [2.2, 1.7, 0.9], TRIM, (1, 0, 0))
    basin(k, [(-17.4, 26), (12.6, 26), (11, 48), (-19.2, 48)], low)
    glass_house(k, 5.4, 31, 4.6, low, h + 10, 6, 0.2, 0.3)
    # The reading room: slabs slid across, one out over each court, under a roof of glass.
    stratum(k, (-33, 39, -9.5, 13.5), h, h + 5)
    stratum(k, (-27, 31, -3, 20), h + 5, h + 9.2)
    rib_hall(k, (-19, 24, 0.5, 15), h + 9.2, 4.3, 5.2)
    if not k.far:
        clutter(k, (-31, 36, -8, -4), h + 5, 3.8, 1.8, s + 21, False)
        k.box(26, 29.6, 2, 17, h + 9, h + 11, MACHINE, ROOF, bevel=0.2)
    # The west house: a ribbed hall along it, its ribs down the wall of the street.
    rib_hall(k, (-46.8, -31, -47.5, -11.5), h, 9.5, 6.2, over=3.6, low=32)
    rib_hall(k, (-46.8, -29, 22.5, 47.5), h, 7.4, 6.2, over=3.6, low=26)
    if not k.far:
        clutter(k, (-48.5, -34, -10, 20.5), h, 7, 3.2, s + 22)
        clutter(k, (-30, -18.2, -48.5, -11), h, 5.5, 2.4, s + 23, False)
    # The east house, split in two by the cleft.
    cleft(k, (20.4, 54, -25.6, -20.4), 32, h, 12)
    stratum(k, (26, 49.5, -47.5, -28), h, h + 4.6)
    if not k.far:
        clutter(k, (28, 47, -45, -30.5), h + 4.6, 7.5, 3, s + 24, False)
        clutter(k, (24, 48.5, -18.5, -11), h, 6, 3, s + 25, False)
        clutter(k, (20, 48.5, 22, 48.5), h, 9, 4, s + 26)
        clutter(k, (40.5, 48.5, -8, 19), h, 6, 3, s + 27, False)
        span(k, (32, -29), (31, -17), h - 7, 3.4)
        # Ribs lean from the houses over the black water.
        for i in range(k.by(5, 2, 0)):
            y = 24.5 + 5.6 * i * k.by(1, 3, 1)
            x0 = -20 - 3 * (y - 16) / 44
            way = [(x0 + 0.6, y, low + 14), (x0 + 1.2, y, h - 6), (x0 + 0.6, y, h + 5), (x0 - 3.4, y, h + 6.4), (x0 - 7.4, y, h - 0.4)]
            k.beam(curve(way, 8) if k.near else way, 1.1, 1.5, TRIM, (0, 1, 0))
        for x, y, t in ((48.4, 21, 14), (-28.4, 48.4, 15), (47.6, -26.8, 12)):
            k.mast(x, y, h - SINK, 0.4, t)


# ---- Homes: in the place of terrace ----

def bloc4(k, p, s):
    """The snail: garden terraces that wind up round a deep well of light, a flight at a time; where the last
    meets the first, a cliff of windows over the cleft. Gardens lie in the corners, far below."""
    base, c, r0, a0 = 50.0, (2.0, 1.0), 12.5, -76.0
    r = random.Random(s)
    block(k, base, 18, 100)
    for i, (a, b) in enumerate((((-50, -50), (3.6, -50)), ((10.4, -50), (50, -50)), ((50, -50), (50, 50)), ((50, 50), (-50, 50)), ((-50, 50), (-50, -50)))):
        front(k, a, b, 18, base, s + 1 + i, 0)
    m, turn = 12, 28.6
    high, wide = lambda i: 61.0 + 2.7 * i, lambda i: 50.6 - 1.0 * i
    q = k.by(3, 2, 1)
    for i in range(m) if not k.far else range(0, m, 2):
        a, z, r1 = a0 + turn * i, high(i + (0.8 if k.far else 0)), wide(i)
        b = a + turn * (2 if k.far else 1)
        with k.heap("body"):
            arc(k, c, [(r0 - 3, 30), (r1, 30), (r1, z), (r0 - 3, z)], a - (0.4 if i else 0), b, q if not k.far else 2, [TRIM, k.by(STONE, PIERS, PIERS), DECK, STONE])
        if k.far:
            continue
        # Its edge slid out over the wall; near, its garden along it, its windows below.
        arc(k, c, [(r1 - 1.6, z - 1.3), (r1 + 1.5, z - 1.3), (r1 + 1.5, z + 0.25), (r1 - 1.6, z + 0.25)], a - 0.2, b - 0.3, q, STONE)
        u, v, d = a + 5, b - 2.5, z + 3.1
        if not k.near:
            if i % 2 or i > 7:
                arc(k, c, [(r0 + 4, z - SINK), (r1 - 11, z - SINK), (r1 - 11, d + 1.4), (r0 + 4, d + 1.4)], u, v, 1, [TRIM, BANDS, ROOF, BANDS])
            continue
        arc(k, c, [(r1 + 0.8, z), (r1 + 1.4, z), (r1 + 1.4, z + 1.2), (r1 + 0.8, z + 1.2)], a, b - 0.5, q, STONE)
        arc(k, c, [(r1 - 5.4, z - SINK), (r1 - 1.6, z - SINK), (r1 - 1.6, z + 0.8), (r1 - 5.4, z + 0.8)], a + 3, b - 6, 2, [STONE, STONE, DECK, STONE])
        shrubs(k, [on(c, r1 - 3.5 + r.uniform(-0.7, 0.7), lerp(a + 5, b - 8, (j + r.random() * 0.6) / 2)) for j in range(2)], z + 0.8)
        for j in range(q):
            w0, w1 = a + turn * j / q, a + turn * (j + 1) / q
            if z > base + 24:
                windows(k, on(c, r1, w0), on(c, r1, w1), base + 1.4, z - 14, 4.4, 1.5, 0.58)
                windows(k, on(c, r1, w0), on(c, r1, w1), z - 12, z - 2.4, 4.4, 1.5, 0.58)
            else:
                windows(k, on(c, r1, w0), on(c, r1, w1), base + 1.4, z - 2.4, 4.4, 1.5, 0.58)
        # The house on each: a glazed front set back, a roof of its own.
        arc(k, c, [(r0 + 4.4, z - SINK), (r1 - 12.5, z - SINK), (r1 - 12.5, d), (r0 + 4.4, d)], u, v, 2, [TRIM, BANDS, ROOF, BANDS])
        arc(k, c, [(r0 + 3.6, d - 0.1), (r1 - 11, d - 0.1), (r1 - 11, d + 0.9), (r0 + 3.6, d + 0.9)], u - 1.5, v + 0.6, 2, STONE)
        with k.at(*on(c, (r0 + r1) / 2 - 4, (u + v) / 2), 0, math.radians((u + v) / 2)):
            [lambda: skylight(k, (-4, 4, -2.2, 2.2), d + 0.9, 2.4), lambda: louvres(k, (-4, 3, -2.6, 2.6), d + 0.9, 1.5), lambda: basin(k, rect(-4.5, 4, -2.4, 2.4), d + 0.9)][i % 3]()
        # Steps up to the next, and the water beside the well.
        if i < m - 1:
            for j in range(3):
                arc(k, c, [(r1 - 10.2, z - SINK), (r1 - 6.4, z - SINK), (r1 - 6.4, z + 0.67 * (j + 1)), (r1 - 10.2, z + 0.67 * (j + 1))], b - 1.2 * (3 - j), b + 0.4, 1, [STONE, STONE, DECK, STONE])
        w0, w1 = r0 + 0.9, r0 + 3.0
        k.prism([on(c, w0, a + 6), on(c, w1, a + 6), on(c, w1, b - 2), on(c, w0, b - 2)], z - SINK, z + 0.4, STONE, WATER)
    # The well, its water, its lantern.
    with k.heap("cut"):
        n = k.by(48, 12, 6)
        k.prism(ring(*c, r0, n), 30, 130, k.by(STONE, PIERS, PIERS), ROOF, DECK, edges=[1] * n)
    if not k.far:
        basin(k, [on((3, 0), 8.6, a) for a in range(0, 360, 45)], 30)
    glass_house(k, 5.5, -1, 3.4, 30, 93, 5, 0.3, 0.3)
    if k.near:
        for i in range(12):
            a, b = 30 * i, 30 * i + 30
            z = high(max(0, min(m - 1, int(((a + 15 - a0) % 360) / turn) - 1)))
            windows(k, on(c, r0 * 0.99, b), on(c, r0 * 0.99, a), max(44, z - 22), z - 3, 6, 1.2, 0.55)
    # The cliff, and the cleft at its foot, from the well to the street.
    end = a0 + turn * m
    with k.at(*c, 0, math.radians(end + 8.4)):
        cleft(k, (r0 - 1, 58, -2.8, 2.8), 28, base + 11, 14)
    u, v, top = on(c, wide(m - 1), end), on(c, r0, end), high(m - 1)
    windows(k, v, u, base + 1.4, top - 25, 4.6, 1.8, 0.55, ends=1.6)
    windows(k, v, u, top - 23, top - 13, 4.6, 1.8, 0.55, ends=1.6)
    windows(k, v, u, top - 11, top - 2.6, 4.6, 1.8, 0.55, ends=1.6)
    # Ribs over the houses, like those of a shell.
    if not k.far:
        for i in range(0, m, k.by(1, 3, 1)):
            a, z, r1 = a0 + turn * i + 1.6, high(i), wide(i)
            way = [(r1 + 0.6, base + 0.4), (r1 + 1.6, z - 3), (r1 + 1.0, z + 3), (r1 - 6, z + 5.6), (r0 + 7, z + 5.4), (r0 + 1.4, z - 0.2)]
            way = way[:1] + curve(way[1:], 8) if k.near else way[::2] + way[-1:]
            k.beam([(*on(c, x, a), z) for x, z in way], 1.25, [2.0] + [lerp(2.0, 1.1, j / (len(way) - 2)) for j in range(len(way) - 1)], TRIM)
    # The corners: a pool under the cliff, a covered walk with a house of glass by it, a grove, a stage of slid slabs among trees, a yard.
    basin(k, [(-48, -48), (-20, -48), (-26, -41.5), (-41.5, -26), (-48, -20)], base)
    if not k.far:
        arc(k, c, [(43.6, base - SINK), (47.4, base - SINK), (47.4, base + 3.2), (43.6, base + 3.2)], 203, 256, k.by(8, 4, 1), [TRIM, BANDS, ROOF, BANDS])
        arc(k, c, [(43.0, base + 3.1), (48.4, base + 3.1), (48.4, base + 4.0), (43.0, base + 4.0)], 201.5, 257.5, k.by(8, 4, 1), STONE)
    if k.near:
        for i in range(7):
            a = lerp(205, 254, i / 6)
            k.beam([(*on(c, r, a), z) for r, z in ((48.7, base - 0.2), (48.9, base + 3.4), (46.6, base + 5.2), (43.4, base + 3.8))], 0.7, [1.1, 1.1, 0.9, 0.6], TRIM)
        for x, y in ((-31, -46), (-27, -45.6), (-46, -30)):
            k.box(x - 1, x + 1, y - 1, y + 1, base - SINK, base + 0.42, STONE)
        for o in (rect(40.5, 48.6, -48.6, -45), rect(45, 48.6, -44.4, -37)):
            k.prism(o, base - SINK, base + 0.7, STONE, DECK)
        shrubs(k, [(42, -46.8), (45.6, -46.6), (46.8, -42.6), (46.8, -39)], base + 0.7)
        clutter(k, (38.6, 48.6, 38.6, 48.6), base, 5, 3, s + 41, False)
        for o in (rect(-48.4, -32, 44, 48.6), rect(-48.4, -44, 30, 43)):
            k.prism(o, base - SINK, base + 0.7, STONE, DECK)
        shrubs(k, [(-46, 46.4), (-40.6, 46), (-34.6, 46.6), (-46.2, 39.4), (-46, 33.4)], base + 0.7)
        for j in range(3):
            k.box(-42.6 + 1.2 * j, -33 - 0.6 * j, 34.6 + 0.6 * j, 42.8 - 1.2 * j, base - SINK, base + 0.8 * (j + 1), STONE, DECK)
    if not k.far:
        glass_house(k, -40.5, -40.5, 3.0, base, base + 13, 6, 0.2, 0.3)
        k.mast(*on(c, 36, end - 9), top + 0.2, 0.3, 99.5 - top)


def bloc5(k, p, s):
    """The valley: two banks of garden terraces face each other over a stream that winds through the block; the
    west bank climbs a third higher than the east, a gangway and a bridge go from one to the other."""
    h, r = 70.0, random.Random(s)
    ys, mids = (-60, -30, -6, 20, 60), (11, 14, -2, -8, 5)
    west, east, levels = (5, 11.5, 18, 24.5, 31), (5, 12, 19.5, 27), (42.0, 49.0, 56.0, 63.0, 70.0, 77.0)

    def mid(y):
        j = next(i for i in range(4) if y <= ys[i + 1])
        return lerp(mids[j], mids[j + 1], (y - ys[j]) / (ys[j + 1] - ys[j]))
    way = [-49.6, -30, -6, 20, 49.6]
    block(k, h, 18, 100)
    wall = k.by(STONE, PIERS, PIERS)
    with k.heap("body"):
        # The west bank goes on over the roofs.
        o = [(-50, 50), (-50, -50), (mid(-50) - west[4], -50), *((m - west[4], y) for m, y in zip(mids[1:4], ys[1:4])), (mid(50) - west[4], 50)]
        k.prism(o, h - 6, levels[5] + (2.4 if k.far else 0), wall, ROOF, TRIM)
    with k.heap("cut"):
        for j in range(4) if not k.far else (0, 2, 3):
            k.prism([(m + east[j], y) for m, y in zip(mids, ys)] + [(m - west[j], y) for m, y in reversed(list(zip(mids, ys)))], levels[j], 99, wall, ROOF, DECK)
    front(k, (-50, 50), (-50, 7.6), 18, levels[5], s + 1, 1)
    front(k, (-50, 1), (-50, -50), 18, levels[5], s + 7, 2)
    front(k, (50, -50), (50, 50), 18, h, s + 2, 2)
    front(k, (-50, -50), (mid(-50) - 31.4, -50), 18, levels[5], s + 3)
    front(k, (mid(-50) + 27.4, -50), (50, -50), 18, h, s + 4, 0, True)
    front(k, (50, 50), (mid(50) + 27.4, 50), 18, h, s + 5, 0)
    front(k, (mid(50) - 31.4, 50), (-50, 50), 18, levels[5], s + 6, 0)
    for y, t in ((-50, 1), (50, -1)):
        # The steps of the valley, seen from the street.
        marks = [mid(y) - w for w in reversed(west)] + [mid(y) + e for e in east]
        for j, (x0, x1) in enumerate(zip(marks, marks[1:])):
            z = levels[(4, 3, 2, 1, 0, 1, 2, 3)[j]]
            a, b = ((x0, y), (x1, y)) if t > 0 else ((x1, y), (x0, y))
            windows(k, a, b, 21, z - 3, 3.6, 1.6, 0.52, ends=0.6)
            if not k.far:
                with k.wall(a, b):
                    cornice(k, 0.2, x1 - x0 - 0.2, z - 1.9, 1.9, 1.7)
    # Each step: windows, a garden along its edge, a house or a pergola now and then.
    for side, wide in ((1, west), (-1, east)) if k.near else ():
        for j in range(len(wide)):
            z0, z1 = levels[j], levels[j + 1]
            if side < 0 and j == 3:
                z1 = h
            for i in range(4):
                a, b = [(mid(y) - side * wide[j], y) for y in (way[i], way[i + 1])][::side]
                l = math.dist(a, b)
                windows(k, a, b, z0 + 0.9, z1 - 1.9, 6.4 if j % 2 else 7.6, 1.6, 0.6, BANDS, 0.8, arched=(j == 0))
                with k.wall(a, b):
                    k.box(0.1, l - 0.1, z1 - 1.0, z1 + 0.9, -0.55, 0.75, STONE)
                with k.wall(a, b), k.upright():
                    q = (i * 2 + j) % 3
                    u = l * r.uniform(0.06, 0.2)
                    if (j, side) not in ((4, 1), (3, -1)) or q:
                        tray(k, (u, u + l * 0.4, 0.4, 2.7), z1, r)
                    if q == 0 and j < 3:
                        # A pergola of bronze.
                        for m in range(4):
                            x = lerp(l * 0.62, l * 0.92, m / 3)
                            k.beam([(x, 0.9, z1 - 0.2), (x, 0.8, z1 + 2.4), (x, 2.2, z1 + 3.4), (x, 6.9, z1 + 3.6)], 0.4, 0.5, TRIM, (1, 0, 0))
                    elif q == 1:
                        k.box(l * 0.62, l * 0.9, 2.6, 7.4, z1 - SINK, z1 + 3.0, BANDS, ROOF)
                        k.box(l * 0.60, l * 0.92, 1.6, 7.2, z1 + 2.9, z1 + 3.6, STONE, ROOF)
    # The stream, in four waters each a little under the last.
    for i in range(4) if not k.far else ():
        y0, y1, z = way[i] + 0.8, way[i + 1] - 0.8, levels[0] + 0.9 * (3 - i)
        o = [(mid(y0) - 3.6, y0), (mid(y0) + 2.8, y0), (mid(y1) + 2.8, y1), (mid(y1) - 3.6, y1)]
        if i < 3 and k.near:
            k.prism(grown(o, 0.7), levels[0] - SINK, z, STONE, DECK)
        basin(k, o, z if k.near else levels[0])
    # The cleft that lets the street behind see the stream, and the ways across.
    cleft(k, (-54, -21, 1.6, 7.0), 45, levels[5], 13)
    if not k.far:
        gangway(k, (mid(-19) - west[2] - 1, -19), (mid(-19) + east[2] + 1, -16), 57.2, 5.0)
    if not k.far:
        span(k, (mid(33) - west[3] - 1.5, 34), (mid(33) + east[3] + 1.5, 32), 70.6, 4.2, 1.6)
    if not k.far:
        for t in (-1.4, 1.4):
            bow(k, (mid(33) - west[1] - 0.4, 33 + t, 57), (mid(33) + east[2], 32 + t, 62), 9.0, 0.8, 1.3)
    # On the west bank: slabs slid toward the valley, a ribbed hall; on the east low roofs.
    z = levels[5]
    if k.far:
        with k.heap("body"):
            k.box(-47, -18, -45, -14, z - 1, z + 11, PIERS, ROOF)
    else:
        stratum(k, (-48, -22, -47, -12), z, z + 5.2)
        stratum(k, (-46.5, -15.5, -40, -16), z + 5.2, z + 9.4)
        rib_hall(k, (-44, -27, -38, -18), z + 9.4, 7.6, 4.8)
        k.box(-25, -18.5, -34, -26, z + 9.3, z + 11.6, MACHINE, ROOF, bevel=0.2)
        clutter(k, (-48, -39, 10, 24), z, 5, 3, s + 21, False)
        clutter(k, (-48, -34, 26, 48), z, 7, 4, s + 22)
        saw(k, (-47.5, -38.5, -10, 0.4), z, 3.6, k.by(4, 2, 0))
        clutter(k, (28, 48.5, -4, 14), h, 7.5, 3.4, s + 23)
        clutter(k, (43, 48.5, -48, -8), h, 5, 2.6, s + 24, False)
        clutter(k, (36, 48.5, 36, 48.5), h, 6, 3, s + 25, False)
        for x, y, t, q in ((-47.6, 25, 15, z), (47.4, 34.4, 14, h), (-24, -45, 13, z + 5))[: k.by(0, 3, 3)]:  # (Near they never had room, and the middle mesh does not follow.)
            k.mast(x, y, q - SINK, 0.35, t)
    stratum(k, (26, 48.5, 16, 33), h, h + 4.6)
    if not k.far:
        rib_hall(k, (29, 46, 18.5, 30.5), h + 4.6, 5.0, 4.6)


def bloc6(k, p, s):
    """The comb: a long house on the street behind, five fingers of dwellings that step down from it toward the
    morning, and between them gardens and waters far below."""
    low, r = 46.0, random.Random(s)
    block(k, low, 18, 100)
    fingers = ((-50, -37.5, 48.5, (75, 69, 62)), (-28.5, -17, 37, (79, 72, 66)), (-8, 4.5, 48.5, (72, 66, 59)), (14, 25.5, 30, (77, 71, 65)), (36.5, 50, 44, (81, 74, 67)))
    top = 82.0
    bulk(k, rect(-50, -25, -50, 50), top, 100)
    for i, (y0, y1, x1, tops) in enumerate(fingers):
        for j, z in enumerate(tops):
            if k.far and j == 1:
                continue
            o = rect(-26, (x1 - (28 if k.far else 37), x1 - 17.5, x1)[j], y0, y1)
            with k.heap("body"):
                if k.near:
                    k.loft([(o, low - 2 if i % 4 else 14), (o, low - 1), (o, z - 0.5), (grown(o, -0.5), z)], [UNDER, STONE, STONE], ROOF, TRIM, (0, 0, 2), sides={0: PIERS, 2: PIERS} if i % 4 else {2 if i == 0 else 0: PIERS})
                else:
                    k.prism(o, low - 2, z, PIERS)
    front(k, (-50, 50), (-50, 12), 18, top, s + 1, 1)
    front(k, (-50, 5.8), (-50, -50), 18, top, s + 5, 2)
    front(k, (50, -50), (50, 50), 18, low, s + 2, 0)
    front(k, (-50, -50), (-25, -50), 18, top, s + 3, 0)
    front(k, (-25, 50), (-50, 50), 18, top, s + 4, 0)
    for y, (_, _, x1, tops), t in ((-50, fingers[0], 1), (50, fingers[4], -1)):
        marks = (-25, x1 - 37, x1 - 17.5, x1)
        for j in range(3):
            a, b = ((marks[j], y), (marks[j + 1], y))[::t]
            front(k, a, b, 18, tops[j], s + 10 * j + 5 + t, 1, True)
    # The fingers: piers down their sides, a lit end, gardens on their steps, no two roofs alike.
    for i, (y0, y1, x1, tops) in enumerate(fingers):
        if i % 2 == 0:
            front(k, (x1, y0), (x1, y1), low + 1, tops[2], s + 40 + i, 0, True, False)
        else:
            windows(k, (x1, y0), (x1, y1), low + 2, tops[2] - 2.6, 5.4, 2.2, 0.62, ends=1.2, arched=True)
        marks = (-25, x1 - 37, x1 - 17.5, x1)
        for t, (y, d) in enumerate(((y0, 1), (y1, -1))):
            if (i, t) in ((0, 0), (4, 1)) or k.far:
                continue
            for j in range(3):
                l = marks[j + 1] - marks[j]
                a, b = ((marks[j], y), (marks[j + 1], y))[::d]
                with k.wall(a, b):
                    for x in ((l - 1.2,) if j else (l * 0.5, l - 1.2)) if k.near else ():
                        x = x if d > 0 else l - x
                        k.box(x - 0.7, x + 0.7, low - 0.5, tops[j] - 1.0, -0.4, 1.3, STONE)
                    if k.near or j == 0:
                        k.box(0.1, l - 0.1, tops[j] - 1.7, tops[j] - 0.3, -0.4, 1.5, STONE)
        for j in (1, 2):
            x0, x2, z = marks[j], marks[j + 1], tops[j]
            if not k.near:
                continue
            parapet(k, rect(x0 + 0.1, x2 - 0.5, y0 + 0.5, y1 - 0.5), z, 1.0, 0.4)
            k.box(x2 - 5.0, x2 - 1.4, y0 + 1.4, y1 - 1.4, z - SINK, z + 0.7, STONE, DECK)
            shrubs(k, [(x2 - 3.4, y0 + 3) if (i + j) % 2 else (x2 - 3.2, y1 - 3.4)], z + 0.7)
            # Under each step a glazed front, a slab over it.
            k.box(x0 - 0.4, x0 + 1.0, y0 + 1.6, y1 - 1.6, z - SINK, z + 3.6, BANDS, STONE)
            k.box(x0 - 0.4, x0 + 2.6, y0 + 0.9, y1 - 0.9, z + 3.5, z + 4.2, STONE, ROOF)
            if j == 2 and i % 2 == 0:
                basin(k, rect(x0 + 4, x2 - 7, y0 + 3, y1 - 3), z)
            elif j == 2:
                for m in range(3):
                    x = lerp(x0 + 4.6, x2 - 7, m / 2)
                    k.beam([(x, y0 + 1.6, z - 0.2), (x, y0 + 1.8, z + 2.4), (x, y0 + 4.4, z + 3.8), (x, y1 - 1.6, z + 3.0), (x, y1 - 1.4, z - 0.2)], 0.5, 0.7, TRIM, (1, 0, 0))
            else:
                clutter(k, (x0 + 3.4, x2 - 6.2, y0 + 1.8, y1 - 1.8), z, 5, 2.2, s + 50 + i, False)
        x2, z = marks[1], tops[0]
        q = (-24, x2 - 1.2, y0 + 1.2, y1 - 1.2)
        if k.far:
            pass
        elif i == 0:
            rib_hall(k, q, z, 6.0, 7.4)
        elif i == 1:
            stratum(k, q, z, z + 4.0) if x2 > -8 else None
        elif i == 2:
            saw(k, q, z, 4.4, k.by(7, 3, 0))
        else:
            clutter(k, q, z, 7.5, 3, s + 60 + i, False)
    # Between them: a water, a grove, a stair of waters, a lantern.
    for i, (x1, what) in enumerate(((37, "water"), (30, "grove"), (30, "water"), (30, "grove"))):
        y0, y1 = fingers[i][1] + 1.0, fingers[i + 1][0] - 1.0
        if what == "water" and not k.far:
            basin(k, rect(-20 + 6 * i, x1, y0 + 0.4, y1 - 0.4), low)
        elif k.near:
            k.box(-20, x1 - 2, y0 + 1.6, y1 - 1.6, low - SINK, low + 0.6, STONE, DECK)
            shrubs(k, [(-17 + 9.4 * m, lerp(y0 + 3, y1 - 3, m * 0.62 % 1)) for m in range(4)], low + 0.5)
    if not k.far:
        glass_house(k, 33.5, 9.6, 3.2, low, 82, 6, 0.3, 0.3)
        glass_house(k, 42.5, -23, 3.0, low, 69, 5, 0.3, 0.3)
    if not k.far:
        # The yard they open on: more water, more trees, steps up to the street.
        basin(k, [(36, 17), (47, 20), (47, 33), (35, 33)], low)
        gangway(k, (6, -18.5), (4, -6.5), 66.4, 4.2)
        span(k, (-4, 3.5), (-6, 15), 72.6, 3.2)
        span(k, (20, 24), (22, 38), 65.6, 3.2)
        span(k, (24, -39), (23, -27), 66.6, 3.0)
    if k.near:
        for q in (rect(41.5, 48, -36, -28), rect(46, 48.4, 6, 15)):
            k.prism(q, low - SINK, low + 0.6, STONE, DECK)
        shrubs(k, [(43.4, -33.8), (46.4, -31), (47.2, 8), (47.2, 12.6)], low + 0.5)
    # The long house: split by the cleft where the third water ends, slabs slid along it.
    cleft(k, (-54, -24.6, 6.4, 11.4), 34, top, 13)
    stratum(k, (-48.5, -28, -47, 1), top, top + (9 if k.far else 5))
    if not k.far:
        stratum(k, (-45, -22.5, -36, -8), top + 5, top + 9.4)
    stratum(k, (-47.5, -27, 15, 47), top, top + 4.4)
    if not k.far:
        rib_hall(k, (-42, -27, -33, -11), top + 9.4, 6.0, 5.0)
        clutter(k, (-46.5, -30, -45, -37.5), top + 5, 5, 2.4, s + 71, False)
        clutter(k, (-46.5, -30, -6.5, -0.5), top + 5, 5, 2.4, s + 72, False)
        rib_hall(k, (-44.5, -30, 17.5, 38), top + 4.4, 5.6, 6.4)
        clutter(k, (-45.5, -29, 39, 45.5), top + 4.4, 5, 2.4, s + 73, False)
        span(k, (-38, -0.5), (-37, 17), top + 1.0, 3.6)
        k.mast(-46.5, 46, top + 4, 0.35, 12)
        k.mast(-29.5, 45.6, top + 4, 0.3, 8)


# ---- Plant: in the place of works ----

def bloc7(k, p, s):
    """The wheel: a turbine house under a ribbed cone, round it a canal of cooling water crossed by its feeding
    pipes; a third of the roof stands open on the machines, a long arm turns over all."""
    h, c, low = 64.0, (-4.0, 3.0), 53.0
    ra, rb = 28.0, 39.0
    block(k, h, 18, 85, PLATES)
    front(k, (-50, -50), (50, -50), 18, h, s + 1, 2)
    front(k, (50, -50), (50, -2), 18, h, s + 2, 1)
    front(k, (50, 7), (50, 50), 18, h, s + 3, 0)
    front(k, (50, 50), (-50, 50), 18, h, s + 4, 2)
    front(k, (-50, 50), (-50, -50), 18, h, s + 5, 1)
    n = k.by(48, 16, 8)
    with k.heap("cut"):
        k.hoop([(ra, low), (rb, low), (rb, h + 5), (ra, h + 5)], n, [DECK, k.by(STONE, PLATES, PLATES), STONE, k.by(STONE, PIERS, PIERS)], c)
    if not k.far:
        k.hoop([(ra - 0.4, low - 0.5), (rb + 0.4, low - 0.5), (rb + 0.4, low + 1.6), (ra - 0.4, low + 1.6)], n, WATER, c)
        k.hoop([(rb + 0.2, h - 1), (rb + 1.9, h - 1), (rb + 1.9, h + 1.1), (rb + 0.2, h + 1.1)], n, STONE, c)
    # The canal leaves by the cleft, through its sluices.
    cleft(k, (c[0] + 34, 54, -1.6, 6.6), low + 0.9, h, 14, spans=False)
    if k.near:
        k.box(40, 49.6, -1.8, 6.8, low, low + 1.3, WATER)
        for x in (41.5, 47):
            for y in (-1.4, 6.0):
                k.box(x - 0.8, x + 0.8, y - 0.5, y + 0.9, low, h + 4, TRIM)
            k.box(x - 1.0, x + 1.0, -2, 7, h + 3.4, h + 4.8, TRIM)
            k.box(x - 0.35, x + 0.35, -1, 6, low + 3, low + 8, PLATES, TRIM)
    # The house: a storey of windows, its rim slid out, the cone, its crown.
    dome = [(0, h - SINK), (ra - 1.2, h - SINK), (ra - 1.2, h + 4.6), (ra + 1.0, h + 4.6), (ra + 1.0, h + 6.4), (ra - 3, h + 7.4), (17, h + 10.8), (12, h + 12.9), (9, h + 14.2), (9, h + 16.6), (0, h + 16.6)]
    if k.far:
        k.lathe([(0, h - SINK), (ra, h - SINK), (ra, h + 6), (8, h + 15), (0, h + 15)], 8, [PIERS, PIERS, SHELL, SHELL], c, flags=(0,))
    else:
        k.lathe(dome, k.by(36, 16, 8), [TRIM, BANDS, TRIM, STONE, ROOF, SHELL, SHELL, SHELL, BANDS, ROOF], c)
        k.lathe([(0, h + 16.4), (10.2, h + 16.4), (10.2, h + 17.4), (4, h + 18.6), (0, h + 18.6)], k.by(18, 9, 5), [TRIM, STONE, SHELL, SHELL], c)
    open_ = (math.radians(-118), math.radians(-66))
    if not k.far:
        with k.heap("carve"):
            # The slice that stands open.
            k.prism([on(c, 11.4, -92), on(c, 25.4, -118), on(c, 27.6, -105), on(c, 28.0, -92), on(c, 27.6, -79), on(c, 25.4, -66)], h - 7, h + 30, TRIM, TRIM, DECK)
        with k.heap("last"):
            for i, (a, l) in enumerate(((-110, 11), (-92, 13), (-74, 11))) if k.near else ((1, (-92, 13)),):
                with k.at(*on(c, 14 + 0.4 * i, a), 0, math.radians(a)):
                    k.barrel(0, l - 2, 4.6, h - 7 - SINK, h - 5.6, 2.3, MACHINE, SHELL, TRIM)
                    if k.near:
                        for x in (1.2, 5.6, l - 3.4):
                            k.barrel(x - 0.3, x + 0.3, 5.2, h - 7 - SINK, h - 5.6, 2.6, TRIM, TRIM, TRIM)
            if k.near:
                for a in (-101, -83):
                    q = on(c, 27, a)
                    k.box(q[0] - 0.3, q[0] + 0.3, q[1] - 0.3, q[1] + 0.3, h - 7.2, h + 3, LAMP)
    for i in range(k.by(22, 7, 0)):
        a = 360 * i / k.by(22, 7, 1) + 6
        if -120 < a - 360 < -64 or -120 < a < -64:
            continue
        way = [(ra - 0.5, low + 3), (ra + 0.4, h + 1), (ra + 1.6, h + 6.6), (ra - 3, h + 8.4), (18, h + 11.4), (8.6, h + 15.2)]
        k.beam([(*on(c, x, a), z) for x, z in ([way[0], way[2], way[3], way[5]] if k.near else way[1:3] + way[-1:])], 0.9, k.by([1.6, 1.8, 1.6, 1.0], 1.5, 1), TRIM)
    # What feeds it: pipes over the water, bridges, the arm on its mast.
    m = k.by(8, 5, 0)
    for i, a in enumerate((14, 34, 128, 146, 164, 214, 326, 344)[: k.by(8, 2, 0)]):
        z = h + (2.6 if i % 2 else 1.5)
        k.pipe([(*on(c, 44.0 - i % 3, a), z), (*on(c, 32.4, a), z), (*on(c, 32.4, a), low + 1)], 1.25 if i % 2 else 0.95, m, SHELL)
        if k.near:
            q = on(c, 41, a)
            k.box(q[0] - 0.9, q[0] + 0.9, q[1] - 0.9, q[1] + 0.9, h - SINK, z + 0.2, TRIM)
    for a, w in ((88, 5.4), (196, 4), (300, 4.4)):
        if not k.far:
            span(k, on(c, ra - 0.6, a), on(c, rb + 1.2, a), h + 0.7, w)
    a, z = 52, h + 17.6
    if not k.far:
        q = on(c, 44, a)
        with k.at(*c, 0, math.radians(a)):
            for y in (-1.5, 1.5) if k.near else (0,):
                k.beam([(-15, y, z + 0.8), (0, y, z + 2), (26, y, z + 1.4), (51, y, z - 1.2)], k.by(0.7, 2.2, 1), [1.4, 1.9, 1.5, 0.8], TRIM, (0, 1, 0))
            for x in range(-12, 40, 7) if k.near else ():
                k.box(x - 0.25, x + 0.25, -1.7, 1.7, z + 0.2, z + 0.9, TRIM)
            if not k.near:
                with k.heap("body"):
                    k.box(43.4, 45.4, -2.4, 2.4, h - 1, z - 0.4, TRIM)
            k.box(-17, -11.5, -2.4, 2.4, z - 1.4, z + 2.4, MACHINE, TRIM, bevel=0.2)
            k.beam([(44, -3.2, h - 0.2), (45, -1.4, z - 0.4)], 1.0, 1.4, TRIM, (1, 0, 0))
            k.beam([(44, 3.2, h - 0.2), (45, 1.4, z - 0.4)], 1.0, 1.4, TRIM, (1, 0, 0))
            k.box(29, 32.5, -2.1, 2.1, z - 1.2, z + 1.2, MACHINE, TRIM, bevel=0.2)
    # The corners: tanks, tall stacks cut aslant, a saw of north lights, louvres.
    for x, y, r, t in ((39, -39, 8.0, 9.5), (24, -43.5, 4.6, 6.5), (44, -24, 4.4, 8))[: k.by(3, 3, 1)]:
        tank(k, x, y, r, h, t)
    for x, y, w, up in ((-48.5, 39, 7.5, 20.5), (-39, 42, 6.5, 15), (-48.5, 29, 7, 11.5)):
        o = rect(x, x + w, y, y + (9 if x < -45 else 7))
        if not k.near:
            with k.heap("body"):
                k.prism(o, h - 1, h + up, PLATES, TRIM)
            continue
        flute(k, o, h - 1, h + up - 1.5, 4.6, MACHINE, head=2, crest=0, shear=(PI / 2, 0.14))
    if not k.far:
        fans(k, (2, 16, -48.6, -42.4), h)
        saw(k, (-48, -30, -48, -36), h, 4.2, k.by(5, 3, 0))
        clutter(k, (-28, -6, -48.5, -39.5), h, 6, 3, s + 11, False)
        clutter(k, (24, 48.5, 41, 48.5), h, 6.5, 3.2, s + 12, False)
        clutter(k, (38, 48.5, 24, 39), h, 6, 3, s + 13, False)
        clutter(k, (-30, -8, 44.4, 49), h, 4.4, 2.4, s + 14, False)
        clutter(k, (28, 37, 30, 40), h, 5, 2.6, s + 15, False)
        with k.heap("last" if k.near else "body"):
            for x, y, t in ((47.8, -47.5, 15), (-34.6, -34, 12)):
                k.mast(x, y, h - (SINK if k.near else 1), 0.35, t)


def bloc8(k, p, s):
    """The power house over the falls: a chasm from street to street, down to the water; three houses are
    thrown across it, each at its own height, and the pipes fall past them to the turbines."""
    h, low = 64.0, 26.0
    block(k, h, 9, 85, PLATES)
    south, north = [(-60, -16), (-22, -23), (16, -12), (60, -17)], [(-60, 17), (-14, 13), (22, 27), (60, 16)]

    def edge(way, x):
        j = next(i for i in range(3) if x <= way[i + 1][0])
        return lerp(way[j][1], way[j + 1][1], (x - way[j][0]) / (way[j + 1][0] - way[j][0]))
    with k.heap("cut"):
        k.prism(south + north[::-1], low, h + 9, k.by(STONE, PIERS, PIERS), ROOF, DECK)
    front(k, (-50, -50), (50, -50), 18, h, s + 1, 2)
    front(k, (50, -50), (50, -16.8), 18, h, s + 2)
    front(k, (50, 19.6), (50, 50), 18, h, s + 3)
    front(k, (50, 50), (-50, 50), 18, h, s + 4, 2)
    front(k, (-50, 50), (-50, 16.8), 18, h, s + 5)
    front(k, (-50, -18.6), (-50, -50), 18, h, s + 6)
    # The walls of the chasm: ledges, windows, lights that show how deep it is.
    for way, t in ((south, -1), (north, 1)):
        q = [(max(-49.4, min(49.4, x)), y) for x, y in way]
        q = [(x, edge(way, x)) for x, _ in q]
        for i in range(3):
            a, b = ((q[i], q[i + 1]) if t > 0 else (q[i + 1], q[i]))
            l = math.dist(a, b)
            windows(k, a, b, 47, h - 5, 5.6, 2.0, 0.56, ends=1)
            windows(k, a, b, 32, 44, 9.0, 2.6, 0.5, PIERS, ends=1)
            if not k.far:
                with k.wall(a, b):
                    cornice(k, 0.2, l - 0.2, h - 2.6, 2.4, 1.8)
                    if k.near:
                        k.box(0.2, l - 0.2, 45, 46.2, -0.4, 1.7, TRIM, DECK)
                        k.box(l * 0.5 - 0.3, l * 0.5 + 0.3, 29, 43, -0.4, 0.35, LAMP)
    # Water at the bottom, and the turbine hall in it.
    basin(k, rect(-49, 49, -11, 12), low, 0.8)
    if not k.far:
        k.barrel(-24, 21, 10, low - SINK, low + 4, 4.4, STONE, SHELL, BANDS)

    def house(x0, x1, z0, z1, wall):
        """One thrown across: on bent ribs, its floor slid out on both sides."""
        x = (x0 + x1) / 2
        y0, y1 = min(edge(south, x0), edge(south, x1)) - 3, max(edge(north, x0), edge(north, x1)) + 3
        if k.far:
            return k.box(x0, x1, y0, y1, z0, z1 + (5 if z1 > 60 else 0), PIERS, ROOF)
        with k.part():
            with k.heap("body"):
                k.box(x0, x1, y0, y1, z0, z1, k.by(wall, PIERS, PIERS), ROOF)
            for a, b in (((x0, y1), (x0, y0)), ((x1, y0), (x1, y1))):
                windows(k, a, b, z0 + 2.2, z1 - 1.8, 4.6, 1.5, 0.62, ends=4)
        for z, o in ((z0 - 0.2, 1.7), (z1 - 1.1, 1.1)):
            k.box(x0 - o, x1 + o, y0 + 0.2, y1 - 0.2, z, z + 1.3, STONE, DECK)
        for u in (x0 + 1.4, x1 - 1.4):
            way = [(u, y0 + 2.4, z0 - 12), (u, y0 + 4.6, z0 - 6), (u, lerp(y0, y1, 0.32), z0 - 1.4), (u, lerp(y0, y1, 0.68), z0 - 1.4), (u, y1 - 4.6, z0 - 6), (u, y1 - 2.4, z0 - 12)]
            k.beam(curve(way, 10) if k.near else way, 1.5, 1.9, TRIM, (1, 0, 0))
        return y0, y1
    a = house(-42, -28, 56, 71, STONE)
    b = house(-9, 1, 42, 52, BANDS)
    e = house(27, 41, 60, 73, STONE)
    if not k.far:
        rib_hall(k, (-41, -29, a[0] + 1, a[1] - 1), 71, 7.0, 6.4)
        saw(k, (28, 40, e[0] + 2, e[1] - 9), 73, 3.8, k.by(4, 2, 0))
        k.box(29, 38, e[1] - 8, e[1] - 1.4, 73 - SINK, 76.4, PLATES, ROOF, bevel=0.2)
        clutter(k, (-8.4, 0.4, b[0] + 3.4, b[1] - 3.4), 52, 5, 2.2, s + 11, False)
    # The pipes: over the roof of the north bank, down the wall, into the hall.
    for i, x in enumerate((7, 11.4, 15.8, -14.6, -19)[: k.by(5, 3, 0)]):
        y = edge(north, x)
        d, z = y + 4 + 2.5 * (i % 2), h + 2.4
        k.pipe([(x, d + 5, h - 0.6), (x, d + 5, z), (x, y - 2.0, z), (x, y - 2.0, low + 8 + i), (x, 3.5, low + 5.4 + 0.5 * i), (x, 2.5, low + 2)], 1.55 if i < 3 else 1.25, k.by(10, 6, 3), SHELL)
        if k.near:
            for q in (42, 54):
                k.box(x - 1.9, x + 1.9, y - 3.8, y + 0.8, q, q + 1.0, TRIM)
            k.box(x - 1.8, x + 1.8, y + 5, y + 6.2, h - SINK, z + 0.4, TRIM)
    # North: the switch house with its louvred stacks. South: tanks, a hall along the edge.
    if k.near:
        fluted(k, -8, 42, 44, 11.6, h - 1, h + 7, 6.2, BANDS, head=1.3, crest=0)
    else:
        k.box(-30, 14, 36.2, 47.8, h - SINK, h + 7, BANDS, ROOF)
    stratum(k, (-28, 5, 33.8, 46), h + 7, h + 11)
    for i, (x, w, up) in enumerate(((23, 5, 19), (30, 5, 14.5), (37, 6, 17), (45, 4, 10))):
        o = rect(x, x + w, 33 + i % 2, 46)
        flute(k, o, h - 1, h + up - 1.4, 5.0, MACHINE, head=2, crest=0, shear=(PI / 2 if i % 2 else -PI / 2, 0.14)) if k.near else k.prism(o, h - SINK, h + up - 1, PLATES, TRIM)
    rib_hall(k, (-5, 45, -36, -22.6), h, 9.0, 7.2)
    for x, y, q, t in ((-39, -39, 7.6, 11), (-24, -41, 5.6, 8.5), (-26.5, -30, 4.4, 7))[: k.by(3, 3, 1)]:
        tank(k, x, y, q, h, t)
    if not k.far:
        clutter(k, (-26, 3, 35.4, 44.4), h + 11, 7.5, 2.8, s + 12, False)
        clutter(k, (-48.5, -31.5, 24, 48.5), h, 9, 3.8, s + 13)
        clutter(k, (-14, 48.5, -48.5, -38.2), h, 9, 3.4, s + 14, False)
        clutter(k, (-48.5, -40, -31, -23), h, 5, 2.8, s + 16, False)
        for x, y, t in ((-48, 21, 17), (47.8, 31, 13), (-15.6, -47.4, 12)):
            k.mast(x, y, h - SINK, 0.4, t)


def drum(k, x, y, r, z0, z1, top, seed):
    """A tall drum of stone in bronze ribs and hoops; top: what it carries."""
    n = k.by(32, 9, 5 if r > 11 else 4)
    o, q = ring(x, y, r, n, 0.2), random.Random(seed)
    if k.far and top in ("dome", "glass"):
        z1 += r * 0.6
    with k.heap("body"):
        k.loft([(o, z0 - 2), (o, z1)], STONE, ROOF, TRIM, (1,) if not k.far else (0,))
    if k.far:
        return
    k.lathe([(0, z1 - 1.2), (r + 0.9, z1 - 1.2), (r + 0.9, z1 + 0.5), (0, z1 + 0.5)], n, [STONE, STONE, ROOF], (x, y), turn=0.2)
    z = z1 + 0.5
    if not k.near:
        return k.lathe([(0, z - SINK), (r * 0.8, z - SINK), (0, z + r * 0.4)], 8, SHELL, (x, y)) if top in ("dome", "glass") else None
    m = max(4, round(r * 0.5))
    for i in range(m):
        a = 360 * i / m + 20 * q.random()
        over = top in ("dome", "glass")
        way = [(r + 0.3, z0 - 0.5), (r + 1.0, z1 + 0.6), (r - 0.4, z1 + 2.8), (r * 0.66, z1 + (2.8 if over else 0.2))]
        k.beam([(*on((x, y), d, a), w) for d, w in way], 1.0, [1.7, 1.7, 1.4, 0.9], TRIM)
    for i in range(0, 16, 4):
        a, b = (ring(x, y, r, 16, 0.2)[j] for j in (i, i + 1))
        windows(k, a, b, lerp(z0, z1, q.choice((0.3, 0.45, 0.55))), z1 - 3, 9, 1.3, 0.5)
    if top == "water":
        k.lathe([(0, z - SINK), (r - 0.4, z - SINK), (r - 0.4, z + 1.2), (r - 1.4, z + 1.2), (r - 1.4, z + 0.3), (0, z + 0.3)], n, [STONE, STONE, STONE, STONE, WATER], (x, y), flags=(0,))
    elif top == "dome":
        k.lathe([(0, z - SINK), (r * 0.86, z - SINK), (r * 0.86, z + 1.2), (r * 0.72, z + r * 0.3), (r * 0.4, z + r * 0.48), (0, z + r * 0.54)], 16, [STONE, STONE, SHELL, SHELL, SHELL], (x, y))
        k.lathe([(0, z + r * 0.4), (r * 0.16, z + r * 0.4), (r * 0.16, z + r * 0.72), (0, z + r * 0.8)], 8, [TRIM, BANDS, TRIM], (x, y), flags=(0,))
    elif top == "glass":
        k.lathe([(0, z - SINK), (r * 0.7, z - SINK), (r * 0.7, z + r * 0.42), (0, z + r * 0.42)], 12, [BANDS, BANDS, ROOF], (x, y), flags=(0,))
        k.lathe([(0, z + r * 0.4), (r * 0.82, z + r * 0.4), (r * 0.82, z + r * 0.52), (r * 0.2, z + r * 0.86), (0, z + r * 0.86)], 12, [STONE, STONE, SHELL, ROOF], (x, y))
    elif top == "fans":
        # One great fan in its ring, the blades of its guard across it.
        k.lathe([(0, z - SINK), (r * 0.8, z - SINK), (r * 0.8, z + 1.8), (r * 0.66, z + 1.8), (r * 0.64, z + 0.9), (0, z + 0.9)], n, [MACHINE, MACHINE, TRIM, TRIM, MACHINE], (x, y))
        k.lathe([(0, z + 0.7), (r * 0.18, z + 0.7), (r * 0.18, z + 2.4), (0, z + 2.7)], 8, MACHINE, (x, y))
        for i in range(3):
            with k.at(x, y, 0, 0.3 + PI * i / 3):
                k.box(-r * 0.74, r * 0.74, -0.25, 0.25, z + 1.5, z + 2.0 + 0.05 * i, TRIM)
    else:
        w = r * 0.55
        k.lathe([(0, z - SINK), (w * 1.3, z - SINK), (w * 1.3, z + 1.3), (0, z + 1.3)], 14, [STONE, STONE, ROOF], (x + 0.12 * r, y - 0.08 * r))
        louvres(k, (x - w * 0.6, x + w * 0.9, y - w * 0.6, y + w * 0.5), z + 1.3, 1.9)


def bloc9(k, p, s):
    """The cisterns: a field of great drums that store the water of the district, no two of a width nor of a
    height; gangways lead from lid to lid, and the pump house stands at the edge, split by its cleft."""
    low = 41.0
    block(k, low, 18, 85, PLATES)
    for i, (a, b) in enumerate((((-50, -50), (50, -50)), ((50, -50), (50, 50)), ((50, 50), (-50, 50)), ((-50, 50), (-50, -50)))):
        front(k, a, b, 18, low, s + 1 + i, 0, low=i in (0, 3))
    drums = ((-36.5, -36, 13.0, 62, "water"), (-9.5, -39, 10.6, 69, "dome"), (15.5, -35, 12.6, 58, "water"), (40, -38.5, 9.4, 66, "fans"),
             (-23, -10.5, 11.8, 74, "glass"), (4.5, -10, 13.0, 64, "water"), (34, -10.5, 14.2, 70.5, "dome"), (-43, -10, 6.4, 56, "slab"),
             (-8.5, 16.5, 10.8, 59, "slab"), (17, 15.5, 11.4, 73.4, "glass"), (42, 13.5, 7.6, 60, "water"),
             (4.5, 39.5, 10.2, 67, "dome"), (28, 39.5, 10.8, 61, "water"), (45, 34, 5.0, 73, "slab"))
    for i, (x, y, r, z, top) in enumerate(drums):
        if k.far and r < 11.2 and i != 12:
            continue
        drum(k, x, y, r, low, z, top, s + 20 + i)
    # The pump house: two slabs of a building and the light between them.
    for x0, x1, z, up in ((-49, -36.5, 73, 5.0), (-32, -14.5, 66, 4.2)):
        if k.far:
            with k.heap("body"):
                k.box(x0, x1, 11 if x0 < -40 else 32, 49.4, low - 1, z + up, PLATES, ROOF)
            continue
        bulk(k, rect(x0, x1, 11 if x0 < -40 else 32, 49.4), z, 85)
        stratum(k, (x0 + 1, x1 + (3 if x0 < -40 else 1.6), 13 if x0 < -40 else 30.4, 44), z, z + up)
    front(k, (-49, 49.4), (-49, 11), low + 1, 73, s + 41, 1, True, False)
    front(k, (-49, 11), (-36.5, 11), low + 1, 73, s + 42, 0, True, False)
    front(k, (-14.5, 49.4), (-32, 49.4), low + 1, 66, s + 43, 0, True, False)
    front(k, (-36.5, 49.4), (-49, 49.4), low + 1, 73, s + 44, 0, True, False)
    windows(k, (-36.5, 13), (-36.5, 31), low + 4, 69, 4.4, 1.6)
    windows(k, (-32, 32), (-14.5, 32), low + 4, 62, 4.4, 1.6)
    if not k.far:
        for y in (36, 45) if k.near else (40,):
            k.box(-36.8, -36.0, y - 0.3, y + 0.3, low + 3, 64, LAMP)
        for i, (y, z) in enumerate(((34, 50), (46, 56), (38, 62))[: k.by(3, 1, 0)]):
            k.box(-37.4, -31, y - 1, y + 1, z, z + 1.4, TRIM)
        rib_hall(k, (-47, -36, 15, 34), 78, 4.6, 4.8)
        clutter(k, (-30, -16, 32.5, 42), 70.2, 5, 2.4, s + 51, False)
        clutter(k, (-47, -35.5, 35.5, 42.5), 78, 5, 2.4, s + 52, False)
        # From lid to lid.
        span(k, (-34, -10.4), (-38.4, -10.2), 56.8, 2.6)
        span(k, (-13.6, -30.4), (-20, -20), 69.9, 3.4)
        span(k, (13.6, 5), (9.4, 0.4), 64.9, 3.0)
        span(k, (-24.5, -36), (-18.6, -37), 62.6, 3.0)
        span(k, (24.6, -27), (30, -22), 59.6, 3.0)
        span(k, (-17.5, 22.5), (-22, 33.4), 60.4, 3.0)
        span(k, (2.2, 17), (6, 16.6), 60.6, 2.6)
        span(k, (24.6, 29.6), (22.6, 25.6), 62.4, 2.6)
    # At their feet the mains, and the overflow.
    for i, way in enumerate((((-49, -23), (49, -23.4)), ((-33, 2.8), (20, 2.4)), ((49, 26), (-12, 28)), ((-22.6, -48), (-22.6, 30)), ((21, -48), (20.4, -22)))[: k.by(5, 2, 0)]):
        (x0, y0), (x1, y1) = way
        k.pipe([(x0, y0, low + 1.8), (x1, y1, low + 1.8)], 1.5, k.by(8, 5, 3), SHELL)
    if k.near:
        for i, (x, y) in enumerate(((-24, -25), (29, -26), (-20, 3), (30, 26), (8, 27))):
            k.box(x - 2, x + 2, y - 1.6, y + 1.6, low - SINK, low + 4 + i % 2, MACHINE, TRIM, bevel=0.15)
        for x, y, t in ((49, 27, 18), (-49, -21, 15), (49, -27, 16)):
            k.mast(x - math.copysign(0.4, x), y, low - SINK, 0.4, t + 12)


# ---- Halls: in the place of vaults ----

def bloc10(k, p, s):
    """The great roof: one market under a single vast roof, its two leaves passing one another at the ridge in a
    blade of light; the ribs of the long leaf go on down the wall of the street."""
    h, turn = 61.0, Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    block(k, h, 18, 95)
    front(k, (-50, -50), (5.6, -50), 18, h, s + 1, 0)
    front(k, (13, -50), (50, -50), 18, h, s + 5, 0)
    front(k, (50, -50), (50, 50), 18, h, s + 2, 0)
    front(k, (50, 50), (13, 50), 18, h, s + 3, 0)
    front(k, (5.6, 50), (-50, 50), 18, h, s + 6, 0)
    front(k, (-50, 50), (-50, -50), 18, h, s + 4, 0)
    # The two leaves, cut across: (y, z), from the eaves to the ridge and back; each bay at its own height, so
    # that the leaves show their edges of glass to one another.
    long_ = [(-48.6, 63.5), (-45.5, 70.5), (-38, 77.8), (-27, 83.6), (-14, 88.2), (-2, 91.0), (9.5, 92.0)]
    short = [(5, 85.2), (15, 84.2), (24, 81.0), (32, 76.2), (37, 70.2)]
    if k.far:
        long_, short = [long_[i] for i in (0, 2, 4, 6)], [short[i] for i in (0, 2, 4)]
    elif not k.near:
        long_ = [long_[i] for i in (0, 1, 2, 4, 6)]

    def low(way, f):
        return [(y, h + (z - h) * f) for y, z in way]

    def leaf(way, x0, x1):
        """A mass under a curve, its ends and its upright sides of glass."""
        o, n = [(way[0][0], h - 1), (way[-1][0], h - 1), *reversed(way)], len(way) - 1
        k.plate(o, x0, x1, BANDS, BANDS, [0, 0] + [1] * n + [0])
        q = k.heaps["body"][-1]
        q.f = [(c, SHELL if g == 1 else m, g, uv) for c, m, g, uv in q.f]
    # (from, to, how high the long leaf, and the short one)
    bays = ((-47.5, -31, 0.80, 0.74), (-32, -13, 0.93, 0.90), (-14, 6, 1.0, 1.0), (12.6, 31, 0.90, 0.94), (30, 46.5, 0.68, 0.70))
    if k.far:
        bays = ((-47.5, -13, 0.88, 0.84), (-14, 6, 1.0, 1.0), (12.6, 46.5, 0.82, 0.84))
    with k.heap("body"), k.frame(turn):
        for x0, x1, f, g in bays:
            leaf(low(long_, f), x0, x1)
            leaf(low(short, g), x0 + 0.7, x1 - 0.5)
    # The cleft across it, down into the hall.
    cleft(k, (6, 12.6, -54, 54), 40, 82, 14)
    # The ribs: far apart where the hall is quiet, close where the leaves pass; those of the edges oversail.
    ribs = ((-46.8, 0), (-39.4, 0), (-31.4, 1), (-24.6, 1), (-18.6, 1), (-13.4, 2), (-7, 2), (0, 2), (5.2, 2), (13.4, 3), (19.4, 3), (25, 3), (30.4, 3), (38, 4), (45.8, 4))
    for i, (x, b) in enumerate(ribs if k.near else ribs[2::4] if not k.far else ()):
        o, q = low(long_, bays[b][2]), low(short, bays[b][3])
        way = [(x, -51.2, 34 - 4 * (i % 3)), (x, -51.4, 57), (x, -49.6, o[0][1] + 2)] + [(x, y - 0.3, z + 1.0) for y, z in o[1:]] + [(x, 13.0 + i % 2, o[-1][1] + 0.6)]
        k.beam(way, 1.05, k.by([1.7] * (len(way) - 1) + [0.7], 1.6, 1), TRIM, (1, 0, 0))
        if k.near and i % 2 == 0:
            way = [(x + 0.8, 9.0, q[0][1] + 0.2)] + [(x + 0.8, y + 0.3, z + 0.8) for y, z in q[1:]] + [(x + 0.8, 38.6, 60.8)]
            k.beam(way, 0.95, 1.4, TRIM, (1, 0, 0))
    if k.near:
        # Strips of glass between them, from eaves to ridge; rails along the leaves; light under the ridge.
        with k.frame(turn):
            for x, b, a, e in ((-35.4, 0, 1, 5), (-21.6, 1, 2, 6), (-3.4, 2, 1, 4), (-10.2, 2, 3, 6), (16.4, 3, 2, 6), (34.4, 4, 1, 5), (42, 4, 2, 4)):
                o = low(long_, bays[b][2])[a: e + 1]
                k.plate([(y, z - 0.6) for y, z in o] + [(y - 0.15, z + 0.95) for y, z in reversed(o)], x - 1.6, x + 1.6, BANDS, TRIM)
            for x, b in ((-35, 0), (-22, 1), (-6, 2), (22, 3), (39, 4)):
                o = low(short, bays[b][3])[1:4]
                k.plate([(y, z - 0.6) for y, z in o] + [(y + 0.15, z + 0.7) for y, z in reversed(o)], x - 2, x + 2, BANDS, TRIM)
        for x0, x1, f, _ in bays:
            for y, z in ((-38.6, 78.4), (-14.4, 89.0)):
                z = h + (z - h) * f
                k.box(x0 + 0.4, x1 - 0.4, y - 0.35, y + 0.35, z - 1, z + 0.5, TRIM)
        for x, b in ((-41, 0), (-27, 1), (-16, 1), (-4, 2), (2.6, 2), (23, 3), (36, 4)):
            z = h + (long_[-1][1] - h) * bays[b][2]
            k.box(x - 0.3, x + 0.3, 9.0, 9.9, z - 5.6, z - 1.2, LAMP)
    # North of it: a row of small vaults set across, each a shop hall; an open yard with its water at one end.
    vaults_ = ((-47, -34, 7.5), (-32.6, -21, 6), (-19.6, -7, 8.5), (-5.4, 5, 6.5), (13.6, 26, 7.5))
    for i, (x0, x1, up) in enumerate(vaults_):
        if k.far:
            k.box(x0, x1, 37, 48, h - SINK, h + up * 0.8, BANDS, SHELL)
        else:
            rib_hall(k, (x0, x1, 36.6 if x1 - x0 > 12 else 36.2, 49.0 if x1 - x0 < 12.2 else 36.6 + (x1 - x0) + 0.4), h, up, 4.4)
    if not k.far:
        basin(k, rect(30, 46.5, 40, 47.5), h)
        glass_house(k, 41.5, 43.8, 3.0, h, 80, 5, 0.2, 0.3)
    if k.near:
        shrubs(k, [(28.4, 47), (28.6, 41.6), (48.2, 38.8)], h)


def horn(k, a, half, t0, t1, z, steep, gap):
    """In the frame of its apex: a ribbed vault that widens as it goes, between two rays."""
    w = lambda t: t * math.tan(half) - gap
    n = k.by(16, 5, 3)
    sect = lambda t, more=0.0: [(t, (w(t) + more) * math.cos(PI * j / n), z + (w(t) * steep + more) * math.sin(PI * j / n) ** 0.85 if 0 < j < n else z - (8 if k.far else SINK)) for j in range(n + 1)]
    p0, p1 = sect(t0), sect(t1)
    f = []
    v0 = v1 = 0.0
    for j in range(n):
        d0, d1 = math.dist(p0[j], p0[j + 1]), math.dist(p1[j], p1[j + 1])
        f.append(((j, n + 1 + j, n + 2 + j, j + 1), SHELL, 1, [(t0, v0), (t1, v1), (t1, v1 + d1), (t0, v0 + d0)]))
        v0, v1 = v0 + d0, v1 + d1
    f += [(tuple(range(n + 1)), BANDS, 0, None), (tuple(reversed(range(n + 1, 2 * n + 2))), BANDS, 0, None), ((n, 2 * n + 1, n + 1, 0), TRIM, 0, None)]
    k.put(p0 + p1, f)
    if k.far:
        return
    m = k.by(max(4, round((t1 - t0) / 9.5)), 2, 0)
    for i in range(m + 1):
        t = lerp(t0 + 0.5, t1 - 0.5, i / m)
        way = sect(t, 0.5)
        k.beam([way[0], *way[2:-2:2], way[-1]] if not k.near else way, lerp(0.7, 1.2, i / m), lerp(1.0, 1.6, i / m), TRIM, (1, 0, 0))
    if k.near:
        # The crown opens in a wedge of glass.
        q = z + w(t0) * steep, z + w(t1) * steep
        k.beam([(t0 + 2, 0, q[0] + 0.1), (t1 - 1.4, 0, q[1] + 0.1)], 2.4, 1.5, BANDS, (0, 1, 0))


def bloc11(k, p, s):
    """The fan: the halls of a terminus spread from the round concourse in one corner to the two far streets,
    each wider as it goes; narrow clefts part them down to the platforms."""
    h, c = 66.0, (-50.0, -50.0)
    block(k, h, 18, 95)
    front(k, (-50, -50), (50, -50), 18, h, s + 1, 1)
    front(k, (50, -50), (50, 50), 18, h, s + 2, 0)
    front(k, (50, 50), (-50, 50), 18, h, s + 3, 0)
    front(k, (-50, 50), (-50, -50), 18, h, s + 4, 1)
    rays = (1.5, 17.5, 32.5, 51.0, 69.0, 88.5)
    lift = (2.2, 5.0, 3.0, 7.0, 4.0)

    def reach(a, half):
        t = 30.0
        while all(max(c[0] + (t + 0.5) * math.cos(q) / math.cos(half), c[1] + (t + 0.5) * math.sin(q) / math.cos(half)) < 50.5 for q in (a - half, a + half)):
            t += 0.5
        return t
    for i, (r0, r1) in enumerate(zip(rays, rays[1:])):
        a, half = math.radians((r0 + r1) / 2), math.radians((r1 - r0) / 2)
        t0, t1, z = 41.0 + 2.5 * (i % 2), reach(a, half), h + lift[i]
        with k.at(*c, 0, a):
            w = lambda t, d: t * math.tan(half) - d
            o = [(t0 - 1, -w(t0 - 1, 1.3)), (t1, -w(t1, 1.3)), (t1, w(t1, 1.3)), (t0 - 1, w(t0 - 1, 1.3))]
            if k.far:
                with k.heap("body"):
                    horn(k, a, half, t0, t1, h + lift[i], 0.80, 1.6)
            else:
                k.prism(grown(o, -1.0), h - SINK, z - 0.6, BANDS, ROOF)
                k.prism(o, z - 1.0, z, STONE, ROOF, bevel=0.2)
                horn(k, a, half, t0 + 0.6, t1 - 1.2, z, (0.72, 0.62, 0.66, 0.6, 0.7)[i], 2.0)
        if i in k.by((1, 2, 4), (1, 2, 4), (2,)):
            # The clefts, from the concourse out to the street.
            with k.at(*c, 0, math.radians(r0)):
                q = 101 / max(math.cos(math.radians(r0)), math.sin(math.radians(r0)))
                cleft(k, (37.5, q + 5, -1.15, 1.15), 42, h, 16, top=h + 1, deep=(q - 40) / 2)
    # The concourse: a quarter of a round, three slabs slid back from one another, water at its foot.
    def quarter(r, z0, z1, mats, a0=3, a1=87, at=c):
        n = k.by(28, 8, 3)
        k.loft([([at] + [on(at, r, lerp(a0, a1, i / n)) for i in range(n + 1)], z) for z in (z0, z1)], mats, ROOF, TRIM, edges=[0] + [1] * n + [0])
    e = (-48.5, -48.5)
    with k.heap("cut"):
        if not k.far:
            k.hoop([(31.4, h - 1.4), (38, h - 1.4), (38, h + 3), (31.4, h + 3)], k.by(18, 9, 4), [DECK, STONE, STONE, STONE], c, (math.radians(4), math.radians(86)))
    if k.near:
        k.hoop([(31.2, h - 2), (38.2, h - 2), (38.2, h - 0.7), (31.2, h - 0.7)], 18, WATER, c, (math.radians(5), math.radians(85)))
        for i, a in enumerate((11, 26, 41, 60, 78)):
            with k.at(*c, 0, math.radians(a)):
                k.box(30.6, 42.6, -1.6 - 0.3 * (i % 2), 1.6 + 0.3 * (i % 2), h - 1.0, h + 0.35, STONE, DECK, bevel=0.1)
    if k.far:
        with k.heap("body"):
            quarter(29.5, h - 1, h + 9.6, PIERS, at=e)
            quarter(20.5, h + 9, h + 18, PIERS, at=e)
    else:
        quarter(27.8, h - SINK, h + 7.6, BANDS, at=e)
        quarter(30.2, h + 7.4, h + 9.6, STONE, 1, 89, e)
        quarter(20, h + 9.4, h + 13.4, BANDS, 8, 86, e)
        quarter(22.6, h + 13.2, h + 15.0, STONE, 5, 84, (-47.8, -48.5))
        if k.near:
            quarter(12, h + 14.8, h + 17.4, BANDS, 12, 80, (-47, -47.5))
            quarter(13.8, h + 17.2, h + 18.6, STONE, 9, 82, (-47, -47.5))
            for i in range(11):
                # Ribs that lean on its front and end on its first roof.
                a = 6 + 7.7 * i
                way = [(30.0, h - 0.4), (31.4, h + 6), (30.8, h + 10.4), (27.4, h + 12.4), (22.8, h + 11.4), (21.4, h + 9.4)]
                k.beam([(*on(e, r, a), z) for r, z in way], 0.9, [1.5, 1.6, 1.6, 1.3, 1.0, 0.8], TRIM)
            for i in range(5):
                a = lerp(16, 76, i / 4)
                with k.at(*on(e, 25.4, a), 0, math.radians(a)):
                    [lambda: skylight(k, (-1.8, 1.8, -3, 3), h + 9.6, 2.2), lambda: louvres(k, (-1.6, 1.6, -2.8, 2.8), h + 9.6, 1.5)][i % 2]()
    # The clock lantern, off the axis of everything.
    if not k.far:
        glass_house(k, -26, -36.5, 3.4, h + 9, h + 24.6, 6, 0.3, 0.3)
        clutter(k, (34, 48.8, 43.5, 49), h, 4.4, 2.2, s + 11, False)
        for x, y, t in ((48, -47.6, 14), (-47.8, 48, 12)):
            k.mast(x, y, h - SINK, 0.4, t)


def pavilion(k, w, d, z, eave, tip, off, seed, kind=0):
    """A hall of its own round (0, 0): arches of glass, eaves slid out, and over them a tall roof whose lantern is
    not in its middle (0), a ribbed vault (1) or slabs slid over one another (2). off: how far, in the plan."""
    r = random.Random(seed)
    q = min(w, d) * 0.15
    small = square(off[0], off[1], 2 * q)
    if k.far:
        return k.loft([(square(0, 0, w, d), z - SINK), (square(0, 0, w + 2, d + 2), eave), (small, tip)], [PIERS, SHELL], ROOF, TRIM) if kind == 0 else k.box(-w / 2, w / 2, -d / 2, d / 2, z - SINK, lerp(eave, tip, 0.6), PIERS, SHELL)
    if k.near:
        with k.part():
            o = square(0, 0, w, d)
            with k.heap("body"):
                k.prism(o, z - SINK, eave, STONE, ROOF)
            for a, b in zip(o, o[1:] + o[:1]):
                windows(k, a, b, z + 0.6, eave - 1.3, r.uniform(7.2, 9.4), 2.1, 0.66, ends=0.9, arched=True)
    else:
        k.box(-w / 2, w / 2, -d / 2, d / 2, z - SINK, eave, BANDS, ROOF)
    e = square(0, 0, w + 2.6, d + 2.6)
    k.prism(e, eave - 0.3, eave + 0.7, STONE, ROOF, TRIM, bevel=0.2)
    if kind == 1:
        rib_hall(k, (-w / 2, w / 2, -d / 2, d / 2), eave + 0.7, tip - eave - 1.6, k.by(5.8, 5.0, 9))
    elif kind == 2:
        a, b, up = w / 2, d / 2, (tip - eave - 2.6) / 2
        x, y = off[0] * 0.9, off[1] * 0.9
        stratum(k, (-a + 1 + x, a - 1 + x, -b + 1 + y, b - 1 + y), eave + 0.7, eave + 0.7 + up, gap=up * 0.55, lip=False)
        if not k.near:
            return
        stratum(k, (-a + 3 - x, a - 3 - x, -b + 3 - y, b - 3 - y), eave + 0.7 + up, eave + 0.7 + 2 * up, gap=up * 0.5, lip=False)
        skylight(k, (-a + 5 - x, a - 5 - x, -b + 5 - y, b - 5 - y), eave + 0.7 + 2 * up, 2.0)
    elif not k.near:
        k.loft([(square(0, 0, w + 1.6, d + 1.6), eave + 0.6), (small, tip - 2), (small, tip)], [SHELL, BANDS], ROOF, TRIM)
    else:
        g = square(0, 0, w + 1.2, d + 1.2)
        k.loft([(g, eave + 0.5), ([(lerp(a[0], b[0], 0.55), lerp(a[1], b[1], 0.55)) for a, b in zip(g, small)], lerp(eave, tip, 0.42)), (small, tip - 2.4)], SHELL, SHELL, TRIM)
        k.prism(small, tip - 2.8, tip - 0.4, BANDS, TRIM, TRIM)
        k.loft([(grown(small, 0.7), tip - 0.6), (grown(small, 0.7), tip - 0.2), ([off], tip + q * 0.9)], TRIM, TRIM, TRIM)
        for a, b in zip(g, small):
            m = (lerp(a[0], b[0], 0.55), lerp(a[1], b[1], 0.55), lerp(eave, tip, 0.42) + 0.25)
            k.beam([(a[0] * 1.09, a[1] * 1.09, eave - 1.2), (a[0], a[1], eave + 0.8), m, (*b, tip - 2.1)], 0.7, [1.4, 1.2, 0.9, 0.7], TRIM)


def bloc12(k, p, s):
    """The bazaar on the water: a dozen halls under tall roofs, set aslant on their islands; canals between them,
    bridges, one court left open, and the lantern of the exchange over them all."""
    h, low, turn = 60.0, 49.0, 0.24
    r = random.Random(s)
    block(k, h, 18, 95)
    for i, (a, b) in enumerate((((-50, -50), (50, -50)), ((50, -50), (50, 50)), ((50, 50), (-50, 50)), ((-50, 50), (-50, -50)))):
        front(k, a, b, 18, h, s + 1 + i, 0)
    kinds = (0, 1, 0, 2, 2, 1, 0, 1, 0, 2, 1, 2, 1)
    canals = ((-23.0, 5.4, 1), (5.0, 7.6, 1), (29.5, 5.0, 1), (-19.5, 6.6, 0), (8.0, 5.0, 0), (31.5, 5.0, 0))
    with k.at(turn=turn):
        with k.heap("cut"):
            for i, (x, w, up) in enumerate(canals) if not k.far else ((1, canals[1]), (3, canals[3])):
                z = low - 0.35 * (i % 2)
                k.prism(rect(x - w / 2, x + w / 2, -75, 75) if up else rect(-75, 75, x - w / 2, x + w / 2), z, h + 5, k.by(STONE, PIERS, PIERS), ROOF, TRIM)
    with k.heap("last"):
        # Their water stops at the walls of the streets.
        if not k.far:
            k.box(-49.3, 49.3, -49.3, 49.3, low - 2, low + 1.4, WATER)
    with k.at(turn=turn):
        if k.near:
            # Quays: windows over the water, moorings, lights.
            for x, w, up in canals[:2] + canals[3:4]:
                for t in (-1, 1):
                    for a, b in ((-44, -23), (-15, 3), (12, 28)):
                        u = x + t * w / 2
                        q = ((u, b), (u, a)) if up else ((a, u), (b, u))
                        windows(k, *(q if t < 0 else q[::-1]) if up else (q if t > 0 else q[::-1]), low + 2.4, h - 2, 6.6, 1.2, 0.5)
    halls = ((-36, -33, 16, 18, 69, 82, (2, -2)), (-9, -36, 19, 22, 68, 80, (-3, 2)), (17.5, -33.5, 15, 17, 71, 87, (1, 2)), (39.5, -30, 11, 15, 67, 76, (0, -1)),
             (-37.5, -5.5, 18, 17, 71, 85, (-2, 1)), (17.5, -5.8, 14.5, 16.5, 68, 79, (-1, -2)), (40.5, -5, 14, 17, 70, 84, (2, 1)),
             (-35.5, 20, 17, 14, 67, 77, (2, 0)), (-10, 20, 18, 15.5, 72, 90, (-2.5, 1)), (17.5, 20, 15, 15, 67, 77, (1, -1.5)), (40, 20, 12, 15, 69, 80, (-1, 1)),
             (-9, 41, 17, 10, 67, 77, (2, 0)), (18, 41, 15, 11, 69, 80, (-2, 0)))
    with k.at(turn=turn):
        for i, (x, y, w, d, eave, tip, off) in enumerate(halls):
            if k.far and i in (3, 5, 9, 11, 12):
                continue
            with k.at(x, y):
                pavilion(k, w, d, h, eave, tip, off, s + 40 + i, kinds[i])
        # The court left open: slabs slid round a still water, the lantern of the exchange.
        glass_house(k, -4.6, -6.5, 3.3, h, 91, 6, 0.3, 0.3)
        if not k.far:
            basin(k, rect(-17.5, -4, -11, 1.5), h)
            for x in (-23, 5, 29.5) if k.near else (5,):
                for y in (-37, -5, 21) if x != 5 else (-29, 16):
                    span(k, (x - 4.6, y), (x + 4.6, y + 0.6), h + 0.5, 3.2, 1.0)
            for y in (-19.5, 8):
                for x in (-36, 18) if y > 0 else (-9, 41):
                    span(k, (x, y - 4), (x + 0.8, y + 4), h + 0.5, 3.0, 1.0)
        if k.near:
            shrubs(k, [(-18.6, 3.4), (-14, 3.6), (-19, -12)], h)
    if not k.far:
        # What is left of the crust at its corners.
        clutter(k, (38, 48.8, 40.4, 48.8), h, 5, 2.6, s + 61, False)
        clutter(k, (-48.8, -43.4, 6, 22), h, 5, 2.6, s + 62, False)
        clutter(k, (12, 25, -48.8, -45.4), h, 4, 2, s + 63, False)
        stratum(k, (-48.6, -33, 38.5, 48.6), h, h + 4.4)
        basin(k, rect(-46.5, -40, 41, 46.4), h + 4.4)
        clutter(k, (-39, -34.5, 40, 47), h + 4.4, 4, 2.2, s + 64, False)
