"""Style "verre", twelve more quarters (sortes.py: bloc1 to bloc12), with the words of recettes_verre.py: on each podium
other houses, another reason to be there, and one thing one knows it by from the air."""
import math
import random
from kit import BANDS, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, WATER, lerp, rect, ring, soft
from mathutils import Matrix
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, SUNK, TUBE, board, cable, laid, less, panel, stand, tube
from recettes_verre import AMBER, BLUE, CAST, FIRE, FLOOD, GOLD, GREEN, HALL, HOUSE, ICE, NET, PALE, PINK, POOL, RED, ROSE, TEAL, VIOLET, WHITE
from recettes_verre import aerial, arc, ball, bed, belt, billboard, blinker, bridge_to, cap_light, carstack, cooler, deck, dish, drum, duct, fins, flats, grown_, hall, hem, houses, inset, kerb, ledge_round, line, lit, name_on, net, office, old, pad, park, paved, podium, pool, racks, rod, roof, sheet, shops, sides, skin, slab_, strip, transformers, tree

E = 49.4
ALL = (-E, E, -E, E)


def garden(k, q, z, r, n=4):
    """Beds in rows with ways between them, a seat here and there."""
    if k.far:
        return
    long = q[1] - q[0] > q[3] - q[2]
    for i in range(n):
        a, b = (i + .12) / n, (i + .72) / n
        d = (q[0], q[1] - r.uniform(0, 4), lerp(q[2], q[3], a), lerp(q[2], q[3], b)) if long else (lerp(q[0], q[1], a), lerp(q[0], q[1], b), q[2] + r.uniform(0, 4), q[3])
        bed(k, d, z, r, .55, k.by(4, 2, 0), (4.5, 8))


def bloc1(k, p, s):
    """An estate: five houses in a cross on one deck, close as trees in a wood; between them a pool, a ground to play on,
    a low school, laundries."""
    r, z = random.Random(s * 13 + 1), 42
    podium(k, ALL, z, 90, r, PIERS, WHITE)
    paved(k, ALL, z)
    with laid(k):
        houses(k, r, [("flats", (-48.5, -23, -48.5, -22), 84), ("flats", (-14, 11, -48.5, -23), 77), ("flats", (22, 48.5, -40, -13), 86), ("flats", (-48.5, -22, 21, 48.5), 72), ("flats", (20, 46, 20, 47), 80)], z)
        q = (-15, 13, 30, 48.5)
        stand(k, *q, z, 52, STONE, ROOF)
        if k.far:
            return sheet(k, (-8, -14, z + .6), (22, 0, 0), (0, 12, 0), TUBE, POOL, (22, 12))
        shops(k, (-15, 30), (13, 30), z, r, 4.0, 1.4)
        roof(k, q, 52, r, ("court", "garden"), 15)
        pool(k, (-10, 14, -15, -3), z, r)
        deck(k, (-46, -28, -12, 12), z, r, "court")
        garden(k, (-22, 16, 4, 24), z, r, 3)
        garden(k, (22, 46, -8, 14), z, r, 3)
        for a, b, zz in (((-23, -36), (-14, -36), 58), ((11, -30), (22, -30), 62)):
            bridge_to(k, a, b, zz)
        billboard(k, -36, 17, z, 0, 16, 7, SHEET, GOLD, r, 9)


def bloc2(k, p, s):
    """Money: three great houses of glass turned towards one another round a square with a ball of lights; the smallest
    is all screen."""
    r, z = random.Random(s * 13 + 2), 48
    podium(k, ALL, z, 90, r, WATER, ICE)
    paved(k, ALL, z)
    with laid(k):
        houses(k, r, [("office", (-48.5, -14, 10, 48.5), 86, "sheer", ("pad", "plant", "plant", "dishes"), 1), ("office", (8, 48.5, 22, 48.5), 78, "bands", ("garden", "plant", "panels")), ("office", (-48.5, -22, -48.5, -14), 74, "net", ("pool", "plant")), ("old", (-15, 2, -48.5, -34), 60)], z)
        q = (14, 48.5, -48.5, -18)
        stand(k, *q, z, 68, PLATES, ROOF)
        for i, (a, b) in enumerate(sides(q)):
            net(k, a, b, z + 5, 67.6, NET + i % 4)
        billboard(k, 20, 27, 78, 0, 18, 7, LETTERS, PALE, r)
        if k.far:
            return ball(k, -2, -6, 60, 6.5, 2)
        roof(k, q, 68, r, ("garden", "plant", "light", "hut"))
        shops(k, (48.5, -18), (14, -18), z, r, 4.4)
        ball(k, -2, -6, 60, 6.5, 2)
        k.lathe([(1.6, z), (.5, z + 1.5), (.4, 54)], 8, TRIM, (-2, -6))
        k.lathe([(9.5, z - .05), (9.5, z + .5), (9.2, z + .5)], k.by(24, 12, 6), CAST, (-2, -6))
        hem(k, ring(-2, -6, 9.6, k.by(24, 12, 6)), z + .3, k.by(.08, .15, .2), WHITE)
        garden(k, (30, 47, -13, 17), z, r, 4)
        garden(k, (-47, -20, -8, 5), z, r, 2)
        bridge_to(k, (-14, 36), (8, 36), 64, 4, 4.4)
        bridge_to(k, (32, 22), (32, -18), 56, 4, 4, ICE)


def bloc3(k, p, s):
    """The old quarter that was never bought up: fifteen houses of masonry, lanes a car wide, signs hung from every wall;
    out of the midst of it one thin hotel, all glass."""
    r, z = random.Random(s * 13 + 3), 38
    podium(k, ALL, z, 90, r, STONE, ROSE)
    paved(k, ALL, z)
    k.cap = 68.5  # (No mast of the old roofs goes over that.)
    xs, ys = (-48.8, -31, -13.5, 3, 19, 33, 48.8), (-48.8, -29, -8, 13, 31, 48.8)
    with laid(k):
        for i in range(6):
            for j in range(5):
                if i in (2, 3) and j == 2 or (i, j) in ((4, 4), (0, 0)):
                    continue
                r = random.Random(s * 1000 + 10 * i + j)
                q = (xs[i] + 1.4, xs[i + 1] - 1.4, ys[j] + 1.3 + r.uniform(0, 1.4), ys[j + 1] - 1.3 - r.uniform(0, 1.4))
                h = z + 4 * r.choice((3, 4, 4, 5, 6, 6))
                if k.far:
                    if (i + j) % 2 == 0:
                        stand(k, xs[i], xs[i + 1], q[2], ys[j + 1], z, h + 6, STONE, ROOF)
                    continue
                stand(k, *q, z, h, (STONE, PIERS, STONE, BANDS)[(i * 2 + j) % 4], ROOF)
                if not k.near:
                    if r.random() < .4:
                        with k.wall((q[0], q[2]), (q[1], q[2])):
                            sheet(k, (1, h - 5, .3), (8, 0, 0), (0, 3, 0), LETTERS, (PINK, BLUE, GOLD, FIRE)[(i + j) % 4], (3, 1))
                    stand(k, *inset(q, 1.5), h, h + 5.5, (STONE, MACHINE)[(i + j) % 2], ROOF)
                    continue
                k.box(q[0] - .5, q[1] + .5, q[2] - .5, q[3] + .5, h - .8, h - .2, STONE, ROOF)
                roof(k, q, h, r, (("hut", "tanks"), ("plant", "hut"), ("dishes", "hut"), ("garden", "tanks"))[(i + 3 * j) % 4], 8.5, False)
                for w in r.sample(range(4), 2):
                    a, b = sides(q)[w]
                    l = math.dist(a, b)
                    with k.wall(a, b):
                        # A blade of letters over the lane, a lit window under it.
                        w1, m = r.uniform(1.3, 1.9), r.choice((3, 4, 5))
                        y0 = r.uniform(z + 5, max(z + 5.1, h - w1 * m - 1))
                        c = r.choice((PINK, BLUE, GOLD, FIRE, BLUE))
                        board(k, (l * .5 + .15, y0, .3 + w1), (0, 0, -w1), (0, w1 * m, 0), r.choice((LETTERS, SHEET)), c + 8, (1, m), .3, True)
                        sheet(k, (1, z + .1, .12), (l - 2, 0, 0), (0, 3.6, 0), STALL, r.randrange(8), (l - 2, 3.6))
                        k.box(.8, l - .8, z + 3.8, z + 3.95, -SUNK, 1.3, HULL)
                        less(k, 0)
        o = soft(3, 2.5, 17, 15, 5, k.by(4, 2, 1))
        skin(k, [(o, z - .1), (o, 84)], WATER, ROOF)
        cap_light(k, o, 84, 4.5, ROSE, step=2.4)
        if k.far:
            return
        for zz in (z + 14, z + 30):
            belt(k, o, o, zz, zz + 4, .25)
        hem(k, o, 83.6, k.by(.12, .2, .3), ROSE)
        if k.near:
            for i in range(9):
                a, b = (r.uniform(-44, 44), r.uniform(-44, 30), r.uniform(50, 58)), (r.uniform(-44, 44), r.uniform(-30, 44), r.uniform(50, 60))
                if math.dist(a, b) < 34:
                    cable(k, a, b, 2, .06)


def bloc4(k, p, s):
    """A crescent: one long house bent round a garden, stepping up from end to end, balconies along all of it; at its
    open side a round tower and a low market."""
    r, z = random.Random(s * 13 + 4), 40
    podium(k, ALL, z, 100, r, BANDS, AMBER)
    paved(k, ALL, z)
    with laid(k):
        n = k.by(8, 8, 4)
        a0, a1 = -.25, PI + .55
        for i in range(n):
            u, v = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n)
            h = z + 4 * round(lerp(4, 13, i / (n - 1)))
            m = k.by(3, 2, 2)
            o = arc((2, -1), 30, 46.5, u, v - (.012 if not k.far else 0), m)
            skin(k, [(o, z - .1), (o, h)], PIERS, ROOF)
            if k.far:
                continue
            slab_(k, grown_(o, .35), h, h + .5, CAST)
            if k.near:
                for j in range(1, int((h - z) / 4)):
                    for R0, R1 in ((46.4, 48.1), (28.6, 30.1)):
                        slab_(k, arc((2, -1), R0, R1, u + .02, v - .03, m), z + 4 * j, z + 4 * j + .9, TRIM if j % 3 else HULL)
                c = (2 + 38 * math.cos((u + v) / 2), -1 + 38 * math.sin((u + v) / 2))
                if i % 2:
                    bed(k, (c[0] - 4, c[0] + 4, c[1] - 3, c[1] + 3), h + .5, r, .5, 2, (3.5, 5.5))
                else:
                    cooler(k, c[0] - 2.4, c[1], h + .5)
                    cooler(k, c[0] + 2.4, c[1] + 1, h + .5)
        drum(k, (-30, -34), 13.5, z, 86, r, WATER, True, 12)
        houses(k, r, [("office", (-8, 14, -48.5, -36), 62, "fins", ("garden", "panels")), ("old", (22, 46, -48.5, -33), 58)], z)
        if k.far:
            return sheet(k, (-10, -8, z + .6), (24, 0, 0), (0, 14, 0), TUBE, POOL, (24, 14))
        pool(k, (-12, 14, -10, 2), z, r)
        for i in range(k.by(9, 5, 0)):
            a = lerp(0, PI, i / k.by(8, 4, 1))
            x, y = 2 + 23 * math.cos(a), -1 + 23 * math.sin(a)
            bed(k, (x - 3, x + 3, y - 2, y + 2), z, r, .6, 2, (5, 8))
        for a0, w in ((30.0, AMBER), (46.6, AMBER)):
            line(k, [(2 + a0 * math.cos(lerp(-.25, PI + .55, i / 24)) * (.993 if a0 < 40 else 1.006), -1 + a0 * math.sin(lerp(-.25, PI + .55, i / 24)) * (.993 if a0 < 40 else 1.006), z + 4.2) for i in range(25)], k.by(.1, .18, .3), w)


def bloc5(k, p, s):
    """The great shop: one podium higher than the rest, a dome of lozenges over its well, a front that is one screen, a
    ramp of cars wound at its corner; on it a hotel as thin as a card."""
    r, z = random.Random(s * 13 + 5), 56
    podium(k, ALL, z, 100, r, PLATES, HOUSE)
    paved(k, ALL, z)
    with laid(k):
        n = k.by(28, 14, 8)
        R = 21
        k.lathe([(R + 1.2, z - .1), (R + 1.2, z + 2.2)], n, CAST, (-14, -14), top=TRIM)
        k.lathe([(R, z + 2), (R * .93, z + 7), (R * .72, z + 12), (R * .40, z + 15.2), (0, z + 16.2)], n, SHELL, (-14, -14))
        hem(k, ring(-14, -14, R + 1.35, n), z + 1.6, k.by(.14, .22, .4), HOUSE)
        houses(k, r, [("office", (-48.5, 20, 32, 46), 95, "sheer", ("pool", "plant", "pad", "plant"), 1), ("park", (24, 48.5, 14, 48.5), 76), ("office", (16, 48.5, -48.5, -28), 72, "split", None, 1)], z)
        for i, (a, b) in enumerate((((-E, -E), (10, -E)), ((-E, 14), (-E, -40)))):
            net(k, a, b, 16, z - 4, NET + 2 * i, .8)
        billboard(k, 34, -34, 72, 0, 20, 8, SCREEN, 4, r)
        billboard(k, 36, 44, 76, PI, 18, 8, SHEET, PINK, r)
        if k.far:
            return
        if k.near:
            for i in range(14):
                a = TAU * i / 14
                rod(k, [(-14 + math.cos(a) * q * R, -14 + math.sin(a) * q * R, z + h) for q, h in ((1.0, 2.1), (.94, 7.1), (.73, 12.2), (.41, 15.4), (.05, 16.4))], .16, TRIM, 3)
        garden(k, (-47, 8, 13, 28), z, r, 2)
        garden(k, (-48, -40, -46, 4), z, r, 1)
        deck(k, (26, 46, -20, 8), z, r, "court")
        for i in range(k.by(3, 2, 0)):
            stand(k, 13 + 1, 21, -24 + 12 * i, -17 + 12 * i, z, z + 5, (HULL, STONE, WATER)[i], ROOF)
        ball(k, 17, 2, z + 14, 4.6, 1)
        k.box(16.8, 17.2, 1.8, 2.2, z, z + 10, TRIM)


def bloc6(k, p, s):
    """A campus: three long houses side by side, tied by bridges at every height; a hall like a pebble of white shell, a
    lawn one can lie on."""
    r, z = random.Random(s * 13 + 6), 36
    podium(k, ALL, z, 100, r, BANDS, GREEN)
    paved(k, ALL, z)
    with laid(k):
        tops = (76, 90, 66)
        for i, (x, how) in enumerate(((-41.5, "fins"), (-17, "bands"), (7.5, "steps"))):
            office(k, (x - 7, x + 7, -30 + 6 * i, 48.5), z, tops[i], r, how, (("plant", "panels"), ("garden", "plant", "dishes"), ("garden",))[i])
        n = k.by(18, 10, 6)
        if k.far:
            k.lathe([(15, z), (16, z + 8), (9, z + 17)], n, HULL, (32, -30), top=ROOF)
        else:
            skin(k, [([(32 + 15.5 * f * math.cos(TAU * i / n), -31 + 12 * f * math.sin(TAU * i / n) + e) for i in range(n)], z + h) for f, h, e in ((.90, -.1, 0), (1.03, 4, 0), (1.05, 8, .5), (.92, 13, 1.2), (.66, 17, 2.0), (.3, 19, 2.6))], HULL, HULL, TRIM, True)
            hem(k, [(32 + 15.9 * math.cos(TAU * i / n), -31 + 12.3 * math.sin(TAU * i / n)) for i in range(n)], z + 3.4, k.by(.1, .2, .3), WHITE)
        houses(k, r, [("flats", (26, 48.5, 22, 48.5), 82), ("old", (-46, -20, -48.6, -37), 52)], z)
        if k.far:
            return
        for zz, y, i in ((48, 8, 0), (58, 24, 0), (68, 36, 0), (46, 14, 1), (56, 30, 1)):
            bridge_to(k, (-34.5 + 24.5 * i, y), (-24 + 24.5 * i, y), zz, 3.4, 3.8, (GREEN, WHITE)[i])
        # The lawn: long low waves of grass.
        for i in range(k.by(4, 2, 0)):
            bed(k, (19, 47, -12 + 8 * i, -6.5 + 8 * i), z, r, .35, k.by(4, 2, 0), (6, 9), .25)
        garden(k, (-10, 12, -46, -28), z, r, 3)
        billboard(k, -17, -22, 90, 0, 12, 5, LETTERS, BLUE, r)


def bloc7(k, p, s):
    """Where things and cars are kept: three towers of cars, a shed of boxes under a travelling crane, a ramp; on all the
    roofs that nobody needs, grounds to play on, in colours."""
    r, z = random.Random(s * 13 + 7), 38
    podium(k, ALL, z, 85, r, STONE, AMBER)
    paved(k, ALL, z)
    with laid(k):
        for i, (q, h) in enumerate((((-48, -30, 26, 48), 80), ((-22, -4, 30, 48), 70), ((32, 48.5, -48, -28), 76))):
            carstack(k, q, z, h, r)
            if not k.far:
                x, y = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
                hem(k, rect(*inset(q, -.2)), h + .4, k.by(.14, .2, .3), (AMBER, ICE, AMBER)[i])
                deck(k, inset(q, 3), h, r, "plant")
        houses(k, r, [("park", (10, 48.5, 14, 48.5), 60), ("office", (-48.5, -26, -48.5, -18), 56, "bands", ("court",)), ("old", (-20, 4, -48.5, -32), 54)], z)
        if k.far:
            k.box(-48, 24, -12, 18, z - .1, z + 9, HULL, ROOF)
            return less(k, 0)
        # Boxes in rows, the crane over them.
        for i in range(k.by(9, 5, 0)):
            for j in range(3):
                x, m = -44 + (6.6 if k.near else 12) * i, r.choice((1, 2, 3, 3))
                if x < 20:
                    k.box(x, x + (6.1 if k.near else 11), -10 + 8 * j, -4 + 8 * j, z, z + 2.7 * m, (HULL, HULL, TRIM, MACHINE)[(i * 2 + j) % 4])
                    less(k, 0)
        for x in (-20, 6):
            for y in (-14, 17):
                stand(k, x - .5, x + .5, y - .5, y + .5, z, z + 17, HULL)
            k.box(x - .7, x + .7, -20, 24, z + 16.5, z + 18.2, HULL)
        k.box(-20, 6, -1.2, 1.2, z + 18.0, z + 19.0, TRIM)
        k.box(-9, -5, -2, 2, z + 14.6, z + 17.6, HULL)
        for i in (0, 1):
            tube(k, (-20.8 + 27.6 * i, -20, z + 17.3), (-20.8 + 27.6 * i, 24, z + 17.3), k.by(.08, .14, .2), AMBER)
        deck(k, (8, 28, -28, -8), z, r, "court")
        deck(k, (30, 48, -22, -4), z, r, "court")
        billboard(k, 29, 46, 60, PI, 22, 8, SHEET, BLUE, r)


def bloc8(k, p, s):
    """The ears of the town: dishes as wide as houses, white balls that hide others, a mast of lattice with drums from top
    to bottom, long houses of machines."""
    r, z = random.Random(s * 13 + 8), 42
    podium(k, ALL, z, 85, r, PLATES, ICE)
    paved(k, ALL, z)
    with laid(k):
        for q, h in (((-48.5, -20, -48.5, -28), 58), ((-14, 10, -48.5, -30), 54), ((24, 48.5, -48.5, -14), 62)):
            racks(k, q, z, h, r)
        for x, y, R, a in ((-34, 8, 11.5, .5), (-8, -10, 8.5, -.4), (-34, 36, 9.0, .9)):
            if k.far:
                k.lathe([(1.5, z), (R, z + R * 1.6)], 5, HULL, (x, y))
            else:
                dish_big(k, x, y, z, R, a)
        for x, y, R in ((22, 6, 9), (40, 2, 7), (32, 20, 6)):
            n = k.by(16, 10, 5)
            m = k.by(8, 5, 2)
            k.lathe([(R * .72, z)] + [(R * math.cos(e), z + R * .72 + R * math.sin(e)) for e in [lerp(-.72, PI / 2, i / m) for i in range(m)]] + [(0, z + R * 1.72)], n, HULL, (x, y), flags=(1,))
            if not k.far:
                hem(k, ring(x, y, R * .76, n), z + .4, k.by(.1, .16, .2), WHITE)
        # The mast.
        q = 6.5
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if not k.far else ():
            k.bar((-4 + sx * q, 34 + sy * q, z), (-4 + sx * 1.1, 34 + sy * 1.1, 82), .6, .6, HULL)
        if k.far:
            k.loft([(rect(-4 - q * .7, -4 + q * .7, 34 - q * .7, 34 + q * .7), z), (rect(-5, -3, 33, 35), 82)], HULL, HULL)
        for i in range(1, k.by(8, 4, 1) + 1):
            f = i / (k.by(8, 4, 1) + .6)
            w = lerp(q, 1.1, f)
            zz = lerp(z, 82, f)
            k.box(-4 - w, -4 + w, 34 - w, 34 + w, zz - .15, zz + .15, TRIM)
            if k.near:
                u, y0 = lerp(q, 1.1, (i - 1) / 8.6), lerp(z, 82, (i - 1) / 8.6)
                for sx in (-1, 1):
                    k.bar((-4 + sx * u, 34 - u, y0), (-4 + sx * w, 34 + w, zz), .2, .2, TRIM)
                    k.bar((-4 - u, 34 + sx * u, y0), (-4 + w, 34 + sx * w, zz), .2, .2, TRIM)
                a = r.uniform(0, TAU)
                with k.at(-4 + (w + .3) * math.cos(a), 34 + (w + .3) * math.sin(a), zz + 1.2, a), k.wall((0, -1), (0, 1)):
                    k.lathe([(1.2, -.1), (1.2, .6), (0, 1.0)], 10, HULL, flags=(1,))
        blinker(k, -4, 34, 83, .8)
        houses(k, r, [("office", (18, 48.5, 32, 48.5), 70, "fins", ("plant", "panels", "plant"))], z)
        if not k.far:
            transformers(k, (-14, 12, 4, 22), z, r)


def dish_big(k, x, y, z, R, turn):
    """A dish one could play ball in, its mount, its three arms."""
    n = k.by(20, 10, 6)
    stand(k, x - R * .22, x + R * .22, y - R * .22, y + R * .22, z, z + R * .7, CAST)
    with k.at(x, y, z + R * .95, turn), k.wall((0, 0), (1, 0)), k.frame(Matrix.Rotation(-.95, 4, "X")):
        k.lathe([(R * .14, -.20 * R), (R * .55, -.06 * R), (R * .98, .30 * R), (R, .33 * R), (R * .55, .04 * R), (0, -.06 * R)], n, [TRIM, TRIM, HULL, HULL, HULL], flags=(1, 1, 0, 1, 1))
        for i in range(k.by(3, 0, 0)):
            a = TAU * i / 3
            k.bar((R * .9 * math.cos(a), R * .9 * math.sin(a), .28 * R), (0, 0, R * .92), .2, .2, TRIM)
        if k.near:
            k.box(-R * .07, R * .07, -R * .07, R * .07, R * .84, R * 1.02, HULL)


def bloc9(k, p, s):
    """A hospital: white wings set crosswise, tied by bridges, two pads for those who come by air, a garden for those who
    may get up; a green sign."""
    r, z = random.Random(s * 13 + 9), 36
    podium(k, ALL, z, 85, r, STONE, WHITE)
    paved(k, ALL, z)
    with laid(k):
        wings = [((-48.5, 12, 6, 22), 66), ((-26, -10, -30, 48.5), 78), ((20, 36, -20, 48.5), 72), ((-48.5, -34, -48.5, -4), 58), ((-2, 48.5, -48.5, -34), 62)]
        for i, (q, h) in enumerate(wings):
            stand(k, *q, z, h + (.1 * i), (STONE, BANDS, STONE, BANDS, STONE)[i], ROOF)
            if k.far:
                continue
            for j in range(1, k.by(int((h - z) / 8), 1, 0) + 1):
                ledge_round(k, rect(*q), z + 8 * j + .5 * i, .6, .4, HULL if j == 1 else TRIM)
            if i not in (1, 4):
                roof(k, q, h + .1 * i, r, ("plant", "panels", "garden", "hut"), 13)
        for (x, y, h) in ((-18, -20, 78.1), (40, -41, 62.4)):
            pad(k, x, y, h, 8.5, r)
        if k.far:
            return
        roof(k, (-26, -10, -8, 48.5), 78.1, r, ("hut", "plant", "plant", "dishes"), 13, k.near)
        roof(k, (-2, 28, -48.5, -34), 62.4, r, ("garden", "plant"), 13, k.near)
        for a, b, zz in (((12, 14), (20, 14), 48), ((12, 10), (20, 10), 58), ((-34, -20), (-26, -20), 46), ((28, -20), (28, -34), 50)):
            bridge_to(k, a, b, zz, 4, 4)
        garden(k, (-8, 18, -30, 3), z, r, 5)
        garden(k, (40, 48, -28, 46), z, r, 1)
        for x, y, t in ((-17.9, -30.4, 0), (36.4, 40, PI / 2)):
            # The sign: two bars, crossed.
            with k.at(x, y, 0, t):
                for w, h in ((1.3, 4.2), (4.2, 1.3)):
                    k.box(-w, w, -.35 - .05 * (w > 2), 0, 71 - h, 71 + h, TRIM)
                    lit(k, GREEN)
        shops(k, (-9.8, -30), (-9.8, 5.8), z, r, 4, 1.2, (7, 11), False)


def bloc10(k, p, s):
    """The fair: five halls side by side under roofs like the teeth of a saw, all glass to the north; at one end a house
    like a book set on edge, a wall of light at the other."""
    r, z = random.Random(s * 13 + 10), 44
    podium(k, ALL, z, 95, r, WATER, TEAL)
    paved(k, ALL, z)
    with laid(k):
        x0, x1, h = -48.5, 26, 14
        for i in range(k.by(6, 6, 3)):
            m = k.by(6, 6, 3)
            a, b = lerp(-48.5, 24, i / m), lerp(-48.5, 24, (i + 1) / m)
            v = [(x, y, zz) for x in (x0, x1) for y, zz in ((a, z - .05), (b, z - .05), (b, z + h), (b - 1.5, z + h + 1), (a, z + h - 5))]
            k.put(v, [((0, 5, 6, 1), TRIM, 0, None), ((1, 6, 7, 2), WATER, 0, None), ((2, 7, 8, 3), TRIM, 0, None), ((3, 8, 9, 4), ROOF, 0, None), ((4, 9, 5, 0), WATER, 0, None), ((0, 1, 2, 3, 4), STONE, 0, None), ((9, 8, 7, 6, 5), STONE, 0, None)])
            if k.far:
                continue
            tube(k, (x0, b - .1, z + h + 1.15), (x1, b - .1, z + h + 1.15), k.by(.10, .16, .3), TEAL)
            if k.near:
                for j in range(9):
                    x = lerp(x0 + .3, x1 - .3, j / 8)
                    k.bar((x, a + .2, z + h - 4.9), (x, b - 1.4, z + h + 1.1), .3, .35, TRIM)
                for j in range(3):
                    x = lerp(x0 + 8, x1 - 8, j / 2) + r.uniform(-3, 3)
                    with k.at(x, (a + b) / 2, z + h - 2):
                        stand(k, -1.6, 1.6, -1.6, 1.6, -.5, 2.2, MACHINE, TRIM)
        houses(k, r, [("office", (33, 48.5, -48.5, 20), 94, "cut"), ("office", (-48.5, -22, 30, 48.5), 72, "net", ("garden", "plant")), ("flats", (-14, 12, 31, 48.5), 80, "slab"), ("old", (20, 48, 30, 48.5), 64)], z)
        if k.far:
            return
        net(k, (33, 20), (33, -48.5), 60, 78, NET + 3, .5)
        shops(k, (26.05, -48), (26.05, 24), z, r, 5, 1.6, (9, 14))
        garden(k, (-46, 28, 25.4, 29), z, r, 1)
        billboard(k, -35, 34, 72, 0, 18, 7, SCREEN, 6, r)


def bloc11(k, p, s):
    """A ring for games and songs: a round house under a roof like a wheel, a band of light all round its brow; four
    houses hold the corners, each another."""
    r, z = random.Random(s * 13 + 11), 44
    podium(k, ALL, z, 95, r, PLATES, VIOLET)
    paved(k, ALL, z)
    with laid(k):
        n = k.by(40, 20, 9)
        R, c = 31, (0, 0)
        k.lathe([(R * .93, z - .1), (R * 1.02, z + 11), (R * 1.05, z + 15), (R * 1.0, z + 17), (R * .5, z + 22), (R * .22, z + 23)], n, [SHELL, HULL, HULL, WATER, WATER], c, top=TRIM)
        skin(k, [(ring(*c, R * 1.045, n), z + 11.3), (ring(*c, R * 1.062, n), z + 14.8)], TRIM, code=(SCREEN, 5), only=range(n), cell=2.0, wound=True)
        houses(k, r, [("office", (-48.5, -29, 28, 48.5), 90, "sheer", ("plant", "pad")), ("flats", (28, 48.5, 27, 48.5), 82), ("office", (28, 48.5, -48.5, -28), 72, "bands", ("garden", "plant")), ("old", (-48.5, -29, -48.5, -28), 66)], z)
        if k.far:
            return
        for i in range(k.by(20, 10, 0)):
            a = TAU * i / k.by(20, 10, 1)
            u, v = math.cos(a), math.sin(a)
            k.bar((R * 1.0 * u, R * 1.0 * v, z + 17.2), (R * .22 * u, R * .22 * v, z + 23.4), .5, .7, TRIM)
            if k.near:
                k.bar((R * 1.16 * u, R * 1.16 * v, z), (R * 1.04 * u, R * 1.04 * v, z + 15.4), .5, .5, HULL)
        hem(k, ring(*c, R * 1.075, n), z + 15.2, k.by(.14, .22, .3), HOUSE)
        hem(k, ring(*c, R * .225, n), z + 23.3, k.by(.14, .22, .3), FLOOD)
        for i in range(k.by(4, 0, 0)):
            with k.at(turn=i * PI / 2):
                bed(k, (-9, 9, -47, -42), z, r, .6, 4, (5, 8))
                bed(k, (-22, -14, -44, -40), z, r, .6, 2, (5, 8))
        ball(k, 0, 0, z + 27.5, 4.4, 1)
        billboard(k, 38, -38, 72, PI / 2, 15, 7, LETTERS, PINK, r)


def bloc12(k, p, s):
    """A heap of boxes: rooms made elsewhere and hung in two frames, askew, each with its window on the void; between them
    a hotel with a well of light; it is never quite finished, a crane says so."""
    r, z = random.Random(s * 13 + 12), 40
    podium(k, ALL, z, 95, r, BANDS, ROSE)
    paved(k, ALL, z)
    with laid(k):
        for cx, cy, h, n in ((-30, -26, 82, 3), (30, 26, 74, 3)):
            k.box(cx - 5, cx + 5, cy - 5, cy + 5, z, h + 3, STONE, ROOF)
            less(k, 0)
            if k.far:
                k.box(cx - 16, cx + 16, cy - 16, cy + 16, z, h, PLATES, ROOF)
                less(k, 0)
                continue
            t = k.by(4.2, 8.4, 4.2)
            for i in range(int((h - z) / t)):
                for q in range(4):
                    # Four to a storey, one on each side of the shaft, each drawn out as it liked.
                    if r.random() < .10 and k.near:
                        continue
                    with k.at(cx, cy, .07 * q, q * PI / 2):
                        for g in ((-7.6, .0), (.2, 7.8)):
                            o = r.uniform(12, 18.5)
                            k.box(g[0] + .15, g[1] - .15, -o, -4.8, z + t * i + .15, z + t * i + t - .25, r.choice((HULL, STONE, TRIM, HULL, PLATES)), ROOF)
                            if k.near:
                                with k.wall((g[0] + .15, -o), (g[1] - .15, -o)):
                                    sheet(k, (.5, z + t * i + .7, .06), (6.3, 0, 0), (0, 2.8, 0), STALL, HALL + r.randrange(8), (6.3, 2.8)) if r.random() < .35 else panel(k, .5, 6.8, z + t * i + .7, z + t * i + 3.5, .05, WATER)
        for a, b, h in ((-14, 5, 88), (30, 48.5, 78)):
            stand(k, a, b, -48.5, -26, z, h, PIERS, ROOF)
            if not k.far:
                roof(k, (a, b, -48.5, -26), h, r, ("plant", "garden"))
        stand(k, 4.9, 30.1, -46, -28, z, 70, WATER, ROOF)
        houses(k, r, [("office", (-48.5, -24, 18, 48.5), 66, "steps"), ("old", (-16, 6, 26, 48.5), 60)], z)
        # The crane.
        x, y, zz = 8, 22, 91
        k.box(x - .9, x + .9, y - .9, y + .9, z, zz - 2, HULL)
        k.box(x - 13, x + 30, y - .6, y + .6, zz - 2, zz - .8, HULL)
        if k.far:
            return
        for i in range(k.by(7, 3, 0)):
            tube(k, (7 + 3.5 * i * (7 / k.by(7, 3, 1)), -46.2, z + 1), (7 + 3.5 * i * (7 / k.by(7, 3, 1)), -46.2, 69), k.by(.10, .16, .2), ROSE)
        garden(k, (-10, 18, -20, 18), z, r, 4)
        pool(k, (22, 46, -20, -6), z, r)
        k.box(x - 13, x - 8, y - 1.3, y + 1.3, zz - 4.2, zz - 2, MACHINE)
        k.box(x + 1, x + 3.4, y - 1.2, y + 1.2, zz - 4.4, zz - 2, WATER, HULL)
        blinker(k, x, y, zz, .5)
        if k.near:
            k.bar((x, y, zz + 2.6), (x + 26, y, zz - .8), .12, .12, TRIM)
            k.bar((x, y, zz + 2.6), (x - 11, y, zz - .8), .12, .12, TRIM)
            k.box(x - .3, x + .3, y - .3, y + .3, zz - .9, zz + 2.7, HULL)
            k.box(x + 21.9, x + 22.1, y - .1, y + .1, 70, zz - 2, TRIM)
            k.box(x + 19, x + 25, y - 3, y + 3, 66, 70, HULL)
        billboard(k, 39, -32, 78, 0, 15, 7, SHEET, FIRE, r)
