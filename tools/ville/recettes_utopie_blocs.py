"""Style "utopie": twelve more terraces of the low city, each made for one thing: a stadium, a harbour of pads, a park,
leaning slabs, a round of steps, a long water, hangars, rings, a field of sheets that drink the sun, glass domes, a
market under petals, a school. The words are those of recettes_utopie.py."""
import math
import random
from kit import BANDS, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, curve, grown, lerp, rect, ring
from recettes_neon import board, laid, less, stand, sunned
from recettes_utopie import AMBER, COLD, CORE, CYAN, FLAME, GREEN, INSIDE, LEAVES, VIOLET, WARM, aerials, arc_bed, bed, blade, carpet, claw, crane, cut, field, gorge, grove, halo, heart, holo, hoop_of, inside, leaf, life, lit, lodge, machine, mouth, only, pad, pavilion, pool, sheds, slab, someone, spike, street, taken, tilted, tree, tube, vault, walkway, wing

E, F = 51.2, 53.0  # half of a block at its street, at its shoulders


def bloc1(k, p, s):
    """The ground of the quarter: turf from edge to edge, seats that climb on two sides, one of them under a long leaf
    of shell; gardens and a pad on the houses behind."""
    r, t = random.Random(s * 7 + 101), 90.0
    o = cut(-E, E, -E, E, 14, 6, 6, 10)
    gorge(k, o, 56, t, 0, body=True)
    west, north = cut(-F, -34, -40, F, 4, 0, 0, 8), cut(-33, F, 31, F, 0, 5, 7, 0)
    wing(k, west, 55.8, 74, 0, r=r, trails=(1,))
    wing(k, north, 55.8, 68, 2, r=r, trails=(0,))
    with laid(k):
        street(k, o, 6, 48, r, 5)
        field(k, 9, -6, 66, 40, 56.1, 0, True, 12)
        # The seats, their steps cut in one slope; a leaf over those of the south.
        for i in range(k.by(6, 3, 2)):
            m = k.by(6, 3, 2)
            y0, y1, z = lerp(-29.5, -50, i / m), -50.5, 56 + 9.6 * (i + 1) / m
            k.box(-24, 43, y1, y0, 55.9 if i == 0 else 56 + 9.6 * i / m - .1, z, STONE, STONE)
            less(k, 0)
            if k.near:
                for j in range(5):
                    k.box(-23 + 13.2 * j, -11.4 + 13.2 * j, y0 - 2.2, y0 - 1.0, z - .05, z + .35, (HULL, MACHINE)[(i + j) % 3 > 0])
                    less(k, 0)
        up = lambda u: math.sin(PI * (.1 + .8 * u))
        leaf(k, lambda u, v: (lerp(-29, 48, u), lerp(-51.8, -30 + 5 * up(u), v), 68.5 + (6.5 + 3.5 * up(u)) * math.sin(PI * (.12 + .55 * v))), k.by(12, 5, 2), k.by(5, 2, 1), .7, SHELL, STONE, HULL)
        for i in range(k.by(7, 3, 0)):
            x = lerp(-24, 43, i / k.by(6, 2, 1))
            k.bar((x, -51.2, 56), (x, -48.5, 73.4), .9, .9, STONE)
        bed(k, cut(-51, -38, -34, 2, 3), 74, r, .9, 9, 5, (2.0, 3.2), afar=2)
        pad(k, -43.5, 15, 79, 8.8, 0, 4.8)
        pool(k, cut(-28, -6, 35, 48, 3, 3, 3, 3), 68, .8, .7)
        bed(k, cut(-2, 22, 36, 49, 4), 68, r, .9, 9, 5, (2.0, 3.2))
        if not k.far:
            pavilion(k, cut(-51, -37, 30, 48, 0, 3, 3, 6), 74, 6, r, garden=2)
            tilted(k, cut(28, 50, 34, 50, 0, 3, 5, 0), 68, lambda x, y: 72 + (x - 28) * .25, STONE, PLATES, .7)
            aerials(k, -36, 50, 74, 15, r)
            for q, z, n in ((west, 74, 14), (north, 68, 22), (o, 56, 14)):
                life(k, q, z, r, n)
            with k.wall((E + .3, -20), (E + .3, 10)):
                holo(k, (8, 32, 2.0), (14, 0, 0), (0, 14, 0), 2)
        else:
            k.box(-51, -37, 30, 48, 73.9, 80, BANDS, ROOF)
            less(k, 0)


def bloc2(k, p, s):
    """A small harbour of the air: pads on stems at three heights, over the street and over one another; a tower of
    glass that watches them, lit doors under each."""
    r, t = random.Random(s * 5 + 102), 90.0
    o = cut(-E, E, -E, E, 6, 18, 6, 18)
    gorge(k, o, 50, t, 2, body=True)
    a, b = cut(-F, -8, -F, 12, 6, 4, 12, 0), cut(-20, F, 18, F, 10, 6, 4, 8)
    wing(k, a, 49.8, 62, 1, r=r, trails=(2,))
    wing(k, b, 49.8, 71.5, 0, r=r, trails=(0,))
    with laid(k):
        street(k, o, 6, 44, r, 5, (AMBER, CYAN))
        pad(k, -30, -28, 66.5, 17.5, 0, 4.4)
        pad(k, 27, -22, 60, 21, 1, 9.9)
        pad(k, 33, 34, 78.6, 14.5, 2, 7.0)
        # The one who watches.
        n = k.by(14, 8, 5)
        k.lathe([(4.4, 61.9), (3.4, 76), (3.6, 79), (7.2, 82), (7.6, 86), (5.6, 87), (0, 88)] if not k.far else [(4, 61.9), (4, 74), (7.6, 78), (7.2, 87)], n, [STONE, STONE, STONE, BANDS, STONE, SHELL], (-15, 4), top=SHELL)
        less(k, -1 if not k.far else -2)
        bed(k, cut(-16, 12, 23, 50, 8, 0, 0, 5), 71.5, r, .9, 14, 6, (2.0, 3.4), afar=2)
        if not k.far:
            halo(k, 7.2, 82.2, n, .2, CYAN, (-15, 4))
            pavilion(k, cut(-51, -34, -8, 10, 0, 0, 5, 0), 62, 5.2, r)
            for x, y, u in ((-50, 22, 0), (-50, 34, 0)):
                machine(k, x + 6, y, 50, 3.0, r)
            pool(k, cut(-48, -26, 20, 47, 4, 4, 4, 4), 50, .9, .7)
            walkway(k, (-21, 40), (-52, 40), 60, 3.6)
            crane(k, 8, -46, 50, 17, 15, 1.0, r)
            for q, z, n_ in ((a, 62, 16), (b, 71.5, 16), (o, 50, 22)):
                life(k, q, z, r, n_)
            with k.wall((8, 17.4), (46, 17.4)):
                mouth(k, 2, 16, 52, 59.5, r, 1.4, 4)
                mouth(k, 21, 35, 52, 59.5, r, 1.4, 4)
            with k.wall((-46, -51.4), (-14, -51.4)):
                mouth(k, 4, 24, 36, 45, r, 1.6, 3.0)


def bloc3(k, p, s):
    """The wood: earth over the whole house, trees as thick as they will stand, a winding water, clearings; the edges
    hang down over the streets; a house of glass looks out of it."""
    r, t = random.Random(s * 3 + 103), 90.0
    o = cut(-F, F, -F, F, 12, 8, 14, 8)
    gorge(k, cut(-E, E, -E, E, 12, 8, 14, 8), 60, t, 3, body=True)
    wing(k, o, 59.8, 70, 1, r=r, trails=(0, 1, 2, 4, 5, 6), rim=False)
    hill = cut(-44, 8, 4, 46, 10, 10, 10, 10)
    with laid(k):
        street(k, cut(-E, E, -E, E, 12, 8, 14, 8), 6, 52, r, 5, (GREEN, WARM))
        water = [cut(-34, -8, -40, -26, 5), cut(-12, 14, -30, -14, 5), cut(10, 34, -20, -4, 5)]
        for i, q in enumerate(water):
            pool(k, q, 70, .8, .7 + .06 * i)
        bed(k, cut(-50, -38, -46, 0, 4), 70, r, 1.0, 9, 5, (2.3, 3.6), afar=2)
        bed(k, cut(-4, 48, -50, -34, 6), 70, r, 1.0, 13, 8, (2.3, 3.6))
        bed(k, cut(38, 50, -30, 26, 4), 70, r, 1.0, 11, 6, (2.3, 3.6), afar=2)
        # A hill in two steps, thick with trees.
        bed(k, hill, 70, r, 2.4, 22, 10, (2.4, 3.6))
        if not k.far:
            slab(k, cut(-34, -6, 16, 38, 7), 72, 76, STONE, STONE, .3, 0)
            g = cut(-33, -7, 17, 37, 7)
            k.loft([(g, 75.9), (grown(g, -3), 77.2)], TRIM, TRIM, TRIM)
            lit(k, LEAVES)
            less(k, -2)
            grove(k, g, 76.4, 12, r, (2.0, 3.0), 0)
        else:
            spike(k, -20, 27, 72, 9, 13)
        pavilion(k, [(14, 8), (32, 3), (35, 24), (30, 44), (14, 46)], 70, 8.5, r, PLATES, 2.4)
        if not k.far:
            for i in range(3):
                bed(k, rect(15 + 5.6 * i, 19 + 5.6 * i, 18, 38), 78.5, r, .5, 3, 0, (1.4, 2.2), 0)
            life(k, o, 70, r, 34)
            walkway(k, (-9, -46), (-9, -12), 71.6, 3.0, GREEN)
            with k.wall((-E - .3, 30), (-E - .3, -30)):
                holo(k, (20, 26, 2.0), (18, 0, 0), (0, 18, 0), 1)


def bloc4(k, p, s):
    """Leaning slabs: great bevelled masses that rise towards the middle like plates of ice, slits of ochre and light
    between them, the storeys dark under their shoulders."""
    r, t = random.Random(s * 11 + 104), 100.0
    o = cut(-E, E, -E, E, 10, 10, 10, 10)
    gorge(k, o, 48, t, 1, body=True)
    slabs = [([(-F, -F + 8), (-F + 8, -F), (-4, -F), (-9, -8), (-F, -14)], lambda x, y: 60 + .30 * (y + 53) + .10 * (x + 53)),
             ([(0, -F), (F - 8, -F), (F, -F + 8), (F, -20), (8, -9), (-4.5, -12)], lambda x, y: 57 + .34 * (y + 53) + .05 * (53 - x)),
             ([(F, -15), (F, 24), (16, 30), (10, -3)], lambda x, y: 59 + .44 * (53 - x)),
             ([(F, 29), (F, F - 8), (F - 8, F), (12, F), (15, 35)], lambda x, y: 58 + .36 * (53 - x) + .1 * (53 - y)),
             ([(7, F), (-F + 8, F), (-F, F - 8), (-F, 20), (-6, 14), (10, 33)], lambda x, y: 60 + .40 * (53 - y)),
             ([(-F, 15), (-F, -9), (-10, -3), (-9, 9)], lambda x, y: 58 + .46 * (x + 53))]
    with laid(k):
        street(k, o, 6, 40, r, 5, (AMBER, FLAME))
        for i, (q, at) in enumerate(slabs):
            low = min(at(x, y) for x, y in q)
            # Glass under the shoulder, then the plate, an edge of ochre between.
            if not k.far:
                k.loft([(grown(q, -2.6), 47.8), (grown(q, -2.6), low - 5.5)], [(BANDS, PIERS)[i % 2]], TRIM, TRIM)
                less(k, -1, -2)
                k.loft([(grown(q, -1.7), low - 6.4), (grown(q, -1.7), low - 4.2)], HULL if i % 3 == 0 else TRIM, TRIM, TRIM)
            tilted(k, q, low - 5 if not k.far else 47.8, at, STONE, PLATES if i % 2 else SHELL, 1.1, 0 if k.far else 1.6, True)
            if k.far:
                continue
            # Slots in the slope, a panel laid on it.
            cx, cy = sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q)
            for j in range(k.by(3, 1, 0)):
                f, e = .55 - .22 * j, .1 * j
                w = [(lerp(cx, x, f) + e * 3, lerp(cy, y, f) + e * 3) for x, y in q]
                n = len(w)
                h = .35 + .4 * j
                v = [(x, y, at(x, y) - .2) for x, y in w] + [(x, y, at(x, y) + h) for x, y in grown(w, -h * .6)]
                k.put(v, [((a, (a + 1) % n, n + (a + 1) % n, n + a), STONE, 0, None) for a in range(n)] + [(tuple(range(n, 2 * n)), (PLATES, STONE, HULL if i in (1, 4) else SHELL)[j], 0, None), (tuple(reversed(range(n))), TRIM, 0, None)])
                less(k, -1)
            b = q[(i + 1) % len(q)]
            if k.near:
                for j in range(4):
                    x, y = lerp(cx, b[0], .55), lerp(cy, b[1], .55) + 2.6 * (j - 1.5)
                    if inside(q, x, y, 3):
                        k.loft([(rect(x - 2.4, x + 2.4, y - .5, y + .5), at(x, y) - .8), (rect(x - 2.1, x + 2.1, y - .3, y + .3), at(x, y) + 1.0)], STONE, TRIM)
                        less(k, -2)
                        k.box(x - 1.9, x + 1.9, y - .2, y + .2, at(x, y) + .95, at(x, y) + 1.12, LAMP)
        # The clefts glow; in the middle a garden and what stands over it all.
        for a, b in (((-6.5, -51), (-9, -10)), ((9, 12), (13, 32)), ((-50, 17), (-10, 11)), ((14, -6.5), (51, -17.5))):
            tube(k, (*a, 50), (*b, 50), k.by(.5, .6, .9), AMBER)
        bed(k, [(-7, -6), (7, -6), (10, 12), (8, 26), (-7, 10)], 48, r, 14 if k.far else 10, 7, 3, (2.4, 3.6))
        blade(k, [(56, -2, 6, 15, 5), (76, -1, 6, 11, 4), (99, 1.5, 6, 1.2, .8)], .9, 6, (-.2, .2), steps=(8, 3, 2), slits=[(-.55, COLD, 58, 94)] if not k.far else [])


def bloc5(k, p, s):
    """A round of steps: circles of terraces that go down to a stage with water round it, a hoop of shell held over
    them; the corners are gardens."""
    r, t = random.Random(s * 13 + 105), 100.0
    o = cut(-E, E, -E, E, 8, 8, 8, 8)
    n = k.by(36, 16, 7)
    gorge(k, o, 42, t, 0, body=True)
    with laid(k):
        street(k, o, 6, 36, r, 5, (VIOLET, WARM))
        # Terraces, from the rim down.
        m = k.by(7, 4, 1)
        prof = [(50.5, 41.8), (50.5, 62), (53.6, 66), (53.6, 70), (52.6, 71), (47, 71)]
        if not k.near:
            prof = [(50.5, 41.8), (52.6, 66), (52.6, 71), (47, 71)]
        if k.far:
            prof = [(51.5, 41.8), (52.6, 71), (47, 71)]
        mats = k.by([BANDS, TRIM, STONE, STONE, ROOF], [BANDS, STONE, ROOF], [BANDS, ROOF])
        for i in range(m):
            R, z = lerp(47, 20, (i + 1) / m), lerp(71, 45, (i + 1) / m)
            R0 = prof[-1][0]
            prof += [(R0, z), (R, z)] if not k.far else [(R, z)]
            mats += [STONE if i % 2 else PLATES, ROOF] if not k.far else [ROOF]
        prof += [(R, 41.8)]
        mats += [STONE, TRIM]
        # (An arc of it is left out to the south: there one comes in.)
        k.hoop(prof, n, mats, a=(-PI / 2 + .42, TAU - PI / 2 - .42))
        pool(k, ring(0, 0, 19, n), 42, .8, .8)
        if not k.far:
            k.lathe([(11, 41.9), (11, 44), (10.6, 44.3)], n, STONE, top=ROOF)
            less(k, -2)
        carpet(k, cut(-15, 15, -50, -22, 4 if not k.far else 0), 42, LEAVES, thick=.4, side=STONE if not k.far else None)
        # The hoop over them, on three legs.
        hoop_of(k, 0, 0, 86, 27, 2.6, 36, SHELL, VIOLET)
        for i in range(k.by(3, 3, 2)):
            a = PI / 2 + TAU * i / 3
            u, v = math.cos(a), math.sin(a)
            k.beam(curve([(47.5 * u, 47.5 * v, 70), (44 * u, 44 * v, 80), (28 * u, 28 * v, 86.4)], k.by(6, 3, 2)), 3.4, 2.0, STONE, (-v, u, 0))
        if k.far:
            return
        for i in range(k.by(12, 8, 0)):
            # What the terraces bear: arcs of green, between them ways down.
            w = k.by(12, 8, 1)
            a = -PI / 2 + .55 + (TAU - 1.1) * (i + .5) / w
            for j in range(m):
                if (i + j) % 3 == 0:
                    R0, R1, z = lerp(47, 20, (j + 1) / m), lerp(47, 20, j / m), lerp(71, 45, (j + 1) / m)
                    if k.near:
                        arc_bed(k, 0, 0, R0 + .5, R1 - .4, a - .2, a + .2, z, .5, 3, r)
                    if k.near and j < 4:
                        tree(k, (R0 + R1) / 2 * math.cos(a), (R0 + R1) / 2 * math.sin(a), z + .6, r.uniform(1.2, 1.8), r, 0)
        if k.near:
            for i in range(26):
                a, j = -PI / 2 + .6 + (TAU - 1.2) * r.random(), r.randrange(m)
                R, z = lerp(47, 20, (j + .5) / m), lerp(71, 45, (j + 1) / m)
                someone(k, R * math.cos(a), R * math.sin(a), z, a, r)
        m_ = k.by(30, 16, 1)
        for i in range(m_):
            a, b = [-PI / 2 + .42 + (TAU - .84) * (i + e) / m_ for e in (0, 1)]
            tube(k, (53.7 * math.cos(a), 53.7 * math.sin(a), 68), (53.7 * math.cos(b), 53.7 * math.sin(b), 68), .16, VIOLET)
        for t in (-1, 1):
            # Where it is cut: rooms that look on the way in.
            with k.at(0, 0, 0, -PI / 2 + t * .42), k.wall(*(((22, -.05), (50, -.05)) if t > 0 else ((50, .05), (22, .05)))):
                for j in range(k.by(3, 2, 0)):
                    lodge(k, 12 - 4 * j if t > 0 else 1, 27 if t > 0 else 16 + 4 * j, 44.5 + 8 * j, 50.5 + 8 * j, 1.8, BANDS, r, (WARM, VIOLET)[j % 2])
        holo(k, (-7, 0, 48), (14, 0, 0), (0, 0, 12), 2)
        for x, y in ((-42, -44), (42, -44)):
            bed(k, cut(x - 7, x + 7, y - 5, y + 5, 3), 42, r, .9, 5, 3, (2, 3))


def bloc6(k, p, s):
    """A long water between two bars of houses, bridges over it, a sail at its head; steps go down to it all along."""
    r, t = random.Random(s * 17 + 106), 100.0
    o = cut(-E, E, -E, E, 10, 4, 10, 4)
    gorge(k, o, 46, t, 3, body=True)
    west = [(-F, -F + 10), (-F + 10, -F), (-26, -F), (-14, -30), (-19, 20), (-14, F), (-F, F)]
    east = [(27, -F), (F, -F), (F, F - 10), (F - 10, F), (15, F), (20, 18), (15, -30)]
    wing(k, west, 45.8, 72, 0, r=r, trails=(3, 4))
    wing(k, east, 45.8, 64, 3, r=r, trails=(4, 5))
    with laid(k):
        street(k, o, 6, 38, r, 5, (CYAN, WARM))
        pool(k, [(-14, -48), (16, -48), (9, 46), (-8, 46)], 46, 1.0, .8)
        blade(k, [(47, 0, 48, 20, 5), (66, 0, 47, 15, 4), (84, .5, 45.5, 8, 2.6), (99.4, 1, 43.5, .8, .8)], -PI / 2, 7, (-.16, .16), steps=(10, 4, 2), slits=[(.5, CYAN, 50, 94)] if not k.far else [])
        bed(k, [(-50, -40), (-42, -49), (-29, -49), (-19, -28), (-22, -4), (-50, -4)], 72, r, 1.0, 20, 8, (2.2, 3.6), afar=2)
        field(k, -36, 14, 27, 17, 72.1, PI / 2, True, 6)
        bed(k, rect(24, 49, -47, -36), 64, r, .9, 6, 4, (2.0, 3.0))
        pad(k, 37, -20, 69.5, 11, 0, 5.4)
        vault(k, 19, 50, 12, 15, 64, r, 2, 7) if not k.far else k.box(19, 50, 5, 19, 63.9, 71, SHELL, SHELL)
        if k.far:
            return
        for i, y in enumerate((-32, -4, 22)):
            walkway(k, (-17, y), (18, y + 4), (60, 56, 61)[i], (4, 6, 4)[i], (CYAN, WARM, CYAN)[i])
        for q in range(k.by(4, 2, 0)):
            tree(k, lerp(-10, 12, q / 3), -3.4 + .4 * q, 56.1, 1.7, r)
        pavilion(k, cut(-50, -26, 33, 50, 0, 4, 0, 4), 72, 6.5, r, garden=4)
        bed(k, cut(22, 44, 32, 48, 0, 4, 4, 0), 64, r, .9, 9, 5, (2.0, 3.2))
        aerials(k, -23, 47, 72, 14, r)
        for q, z, m in ((west, 72, 20), (east, 64, 20)):
            life(k, q, z, r, m)


def cargo(k, x, y, z, r, n, m, high=3):
    """Boxes stacked in rows."""
    n, m = k.by(n, max(1, n // 2), 1), k.by(m, max(1, m // 2), 1)
    w, d = 6.4, 2.7
    for i in range(n):
        for j in range(m):
            h = r.randrange(1, high + 1)
            for q in range(h if k.near else 1):
                g = 1 if k.near else 2
                stand(k, x + w * g * i, x + w * g * i + 6.0 * g, y + d * g * j, y + d * g * j + 2.45 * g, z + 2.6 * q, z + 2.6 * (q + 1 if k.near else h), r.choice((HULL, STONE, PLATES, SHELL, MACHINE)))


def bloc7(k, p, s):
    """The docks: three great hangars side by side, their mouths lit and open to the street, a beam that runs on rails
    over a yard of boxes, two pads for what comes and goes."""
    r, t = random.Random(s * 19 + 107), 85.0
    o = cut(-E, E, -E, E, 5, 5, 14, 14)
    gorge(k, o, 42, t, 1, body=True)
    with laid(k):
        street(k, o, 6, 34, r, 5, (AMBER, FLAME))
        for i in range(3):
            # Hangars: a barrel of shell over a frame, a sheet of light in its mouth.
            x0 = -51 + 35 * i
            x1 = x0 + 31
            with k.at((x0 + x1) / 2, 0, 0, PI / 2):
                k.barrel(-F, -10, 31, 41.9, 50, 13.5, PIERS, SHELL, STONE, k.by(12, 6, 4))
                for j in range(k.by(6, 3, 0)):
                    u, q = lerp(-F + 1.2, -11, j / k.by(5, 2, 1)), k.by(9, 5, 1)
                    k.beam([(u, 15.9 * math.cos(PI * e / q), 50 + 13.9 * math.sin(PI * e / q)) for e in range(q + 1)], 1.2, 1.0, HULL if j == 0 else STONE, (1, 0, 0))
            with k.wall((x0 + 2.5, -F - .05), (x1 - 2.5, -F - .05)):
                mouth(k, 1.6, 24.4, 43.4, 53, r, 1.3, .45, i * 2 + 1)
        # The yard, the beam over it.
        if not k.far:
            cargo(k, -44, 2, 42, r, 6, 5)
            cargo(k, 4, 4, 42, r, 4, 4)
        for x in (-49, 1) if not k.far else ():
            for y in (0, 21):
                k.loft([(rect(x - 1.2, x + 1.2, y - 1, y + 1), 41.9), (rect(x - .7, x + .7, y - .7, y + .7), 60)], STONE)
                less(k, -1, -2)
        k.box(-51, 3, 18, 21.6, 59.8, 63.2, HULL)
        if not k.far:
            k.box(-51, 3, -1.6, 1.6, 59.8, 62.4, STONE)
            k.box(-26, -20, -1.4, 21.4, 63, 65.4, PLATES)
        pad(k, 36, 8, 56, 14, 1, 13.9)
        pad(k, -30, 38, 50, 12.5, 2, 7.9)
        wing(k, cut(-12, F - 2, 27, F - 2, 0, 0, 12, 0), 41.8, 64, 0, r=r, trails=(0,))
        bed(k, cut(-8, 16, 31, 47, 2), 64, r, .9, 9, 5, (2.0, 3.2), afar=2)
        crane(k, 21, 46, 64, 15, 24, 3.6, r)
        if not k.far:
            for i in range(k.by(5, 2, 0)):
                machine(k, 29 + 4.4 * (i % 3), 32 + 6 * (i // 3), 64, 1.7, r)
            life(k, cut(-12, F - 2, 27, F - 2, 0, 0, 12, 0), 64, r, 14)
            life(k, o, 42, r, 10)
        aerials(k, 47, 30, 64, 14, r)


def bloc8(k, p, s):
    """The source: three shafts of light, each in its cage, hoops that float round them, mains as thick as a street
    from one to the next; gardens on the roof of the hall."""
    r, t = random.Random(s * 23 + 108), 85.0
    o = cut(-E, E, -E, E, 16, 6, 16, 6)
    gorge(k, o, 46, t, 2, body=True)
    hall = [(-F, -F + 14), (-F + 14, -F), (10, -F), (18, -40), (-22, 0), (-F, 6)]
    wing(k, hall, 45.8, 60, 0, r=r, trails=(2, 3))
    spots = [(26, -24, 12.5, 82), (-28, 27, 11, 76), (22, 26, 14, 84)]
    with laid(k):
        street(k, o, 6, 38, r, 5, (CYAN, COLD))
        for i, (x, y, R, h) in enumerate(spots):
            n = k.by(20, 10, 4)
            k.lathe([(R + 5, 45.9), (R + 5, 49), (R + 2, 52), (R * .62, 53)] if not k.far else [(R + 5, 45.9), (R, 53)], n, [STONE, PLATES, TRIM], (x, y), top=TRIM)
            less(k, -2)
            heart(k, R * .44, 52.8, h - 6, i * 2, 10, (x, y), wide=1.25, cage=k.near)
            for j in range(k.by(2, 1, i != 1)):
                hoop_of(k, x, y, lerp(60, h - 10, j) if not k.far else 66, R * (1 - .16 * j), 1.7 - .3 * j, 24, (SHELL, HULL)[j], (CYAN, COLD, CYAN)[i])
            for j in range(k.by(4, 4, 0)):
                a = PI / 4 + j * PI / 2
                u, v = math.cos(a), math.sin(a)
                k.beam(curve([(x + (R + 3.4) * u, y + (R + 3.4) * v, 48), (x + (R + 2.6) * u, y + (R + 2.6) * v, 62), (x + R * .62 * u, y + R * .62 * v, h - 5), (x + R * .3 * u, y + R * .3 * v, h - 1)], k.by(7, 3, 1)), 1.6, 1.2, STONE, (-v, u, 0))
        for (x0, y0, *_), (x1, y1, *_) in ((spots[0], spots[2]), (spots[1], spots[2])):
            for j in range(k.by(3, 1, 0)):
                e = 2.6 * (j - 1)
                a, b = (x0 + e, y0, 48.4), (x1 + e, y1, 48.4)
                if y0 > 0:
                    a, b = (x0, y0 + e, 48.4), (x1, y1 + e, 48.4)
                k.pipe([a, b], 1.05, k.by(8, 4, 3), (HULL, SHELL, TRIM)[j])
                less(k, -1, -2)
        bed(k, [(-49, -36), (-37, -49), (-8, -49), (-26, -14), (-49, -8)], 60, r, .9, 16, 6, (2.2, 3.6), afar=2)
        if not k.far:
            sheds(k, (-6, 9, -50, -42), 60, 2.6, 2, 3)
            pool(k, cut(-8, 6, -14, 10, 4, 4, 4, 4), 46, .9, .7)
            life(k, hall, 60, r, 16)
            life(k, o, 46, r, 18)
            aerials(k, -48, 48, 46, 24, r)


def bloc9(k, p, s):
    """Sheets that drink the sun, in ranks over a hall, turned one way; a mill with three thin sails that lie flat in
    the wind, tanks of clear water, a garden for those who keep it."""
    r, t = random.Random(s * 29 + 109), 85.0
    o = cut(-E, E, -E, E, 4, 12, 4, 12)
    gorge(k, o, 58, t, 0, body=True)
    low = cut(-F, -16, 10, F, 0, 10, 0, 4)
    wing(k, low, 57.8, 67, 1, r=r, trails=(0,))
    with laid(k):
        street(k, o, 6, 50, r, 5, (GREEN, AMBER))
        taken(k, -49, 34, -49, 6, 58)
        nx, ny = k.by(5, 3, 1), k.by(6, 4, 3)
        for j in range(ny):
            y0 = lerp(-49, 6, j / ny)
            d = 55 / ny * .74
            for i in range(nx):
                x0, x1 = lerp(-49, 34, i / nx), lerp(-49, 34, (i + .95) / nx)
                z0, z1 = 59.2, 59.2 + d * .42
                v = [(x0, y0, z0), (x1, y0, z0), (x1, y0 + d, z1), (x0, y0 + d, z1)]
                k.put(v + [(x, y, z - .35) for x, y, z in v], [((0, 1, 2, 3), ENGINE, 1, sunned(x1 - x0, d * 1.085, 2.6, 3.7)), ((7, 6, 5, 4), STONE, 0, None), ((0, 4, 5, 1), STONE, 0, None), ((1, 5, 6, 2), STONE, 0, None), ((2, 6, 7, 3), STONE, 0, None), ((3, 7, 4, 0), STONE, 0, None)])
                if k.near:
                    for e in (1 / 3, 2 / 3):
                        x = lerp(x0, x1, e)
                        k.put([(x - .12, y0, z0 + .06), (x + .12, y0, z0 + .06), (x + .12, y0 + d, z1 + .06), (x - .12, y0 + d, z1 + .06), (x - .12, y0, z0 - .1), (x + .12, y0, z0 - .1), (x + .12, y0 + d, z1 - .1), (x - .12, y0 + d, z1 - .1)], [((0, 1, 2, 3), STONE, 0, None), ((0, 4, 5, 1), STONE, 0, None), ((0, 3, 7, 4), STONE, 0, None), ((1, 5, 6, 2), STONE, 0, None), ((3, 2, 6, 7), STONE, 0, None), ((4, 7, 6, 5), TRIM, 0, None)])
                        less(k, -1)
                    for e in (.12, .88):
                        x = lerp(x0, x1, e)
                        k.box(x - .16, x + .16, y0 + d * .8, y0 + d * .8 + .3, 57.9, z0 + d * .33, TRIM)
                        less(k, 0, 1)
        # The mill: a mast, sails that lie in the wind.
        k.lathe([(3.4, 57.9), (1.5, 66), (1.0, 81.5), (1.6, 82), (1.6, 84), (0, 84.8)], k.by(12, 6, 4), [STONE, SHELL, HULL, HULL, SHELL], (24, 30))
        less(k, -1)
        for i in range(3):
            a = i * TAU / 3 + .4
            u, v = math.cos(a), math.sin(a)
            leaf(k, lambda e, f: (24 + (1 + 19.5 * f) * u - (e - .5) * (3.4 - 2.6 * f) * v, 30 + (1 + 19.5 * f) * v + (e - .5) * (3.4 - 2.6 * f) * u, 83.1 + .8 * (e - .5) + 1.0 * f), 2 if k.near else 1, k.by(6, 2, 1), .3, SHELL, STONE, HULL)
        for i in range(k.by(3, 3, 2)):
            # Tanks open to the sky.
            pool(k, ring(43.4, -38 + 17 * i, 6.6, k.by(18, 9, 6)), 58, .5, 5.2)
        bed(k, cut(-50, -20, 22, 49, 4, 6, 4, 4), 67, r, .9, 16, 6, (2.2, 3.4), afar=3)
        if not k.far:
            pavilion(k, cut(-49, -22, 12, 19.6, 1, 6, 1, 1), 67, 4.6, r)
            bed(k, cut(-12, 12, 14, 48, 5), 58, r, .9, 14, 6, (2.0, 3.2))
            machine(k, 44, 46, 58, 2.4, r)
            machine(k, 36, 47, 58, 1.8, r)
            life(k, o, 58, r, 22)
            life(k, low, 67, r, 6)


def bloc10(k, p, s):
    """Glass houses: domes of unequal size that touch like bubbles, lit from within, gardens and water round their feet;
    a way on stilts goes between them."""
    r, t = random.Random(s * 31 + 110), 95.0
    o = cut(-E, E, -E, E, 8, 14, 8, 14)
    gorge(k, o, 52, t, 3, body=True)
    base = cut(-F, F, -F, F, 10, 16, 10, 16)
    wing(k, base, 51.8, 63, 2, r=r, trails=(0, 3, 4))
    domes = [(-17, 12, 26, 1), (24, -24, 20, 3), (31, 21, 13.5, 5), (-31, -34, 12, 6)]
    with laid(k):
        street(k, o, 6, 46, r, 5, (GREEN, CYAN))
        for x, y, R, which in domes:
            n, m = k.by(20, 9, 5), k.by(6, 3, 2)
            q = [(R * math.cos(PI / 2 * j / m * .97), 64.4 + R * .98 * math.sin(PI / 2 * j / m * .97)) for j in range(m + 1)]
            k.lathe([(R + 1.2, 62.9), (R + 1.2, 64.2), (R, 64.4)] + q[1:] if not k.far else [(R + 1.2, 62.9)] + q[1:], n, [STONE, STONE] + [TRIM] * m if not k.far else TRIM, (x, y), top=STONE)
            less(k, -2)
            # (Panes from the sill to near the eye; there a cap of shell.)
            lit(k, INSIDE + which, *(range(2 * n, (m if k.near else m + 1) * n) if not k.far else range(n)))
            if k.far:
                continue
            k.lathe([(q[-2][0] * 1.02, q[-2][1] - .1), (q[-1][0] + .8, q[-1][1] + .3), (0, q[-1][1] + 1.0)], n, SHELL, (x, y))
            less(k, -1)
            halo(k, R + 1.1, 63.7, n, .18, (GREEN, WARM)[which % 2], (x, y))
            for i in range(k.by(10, 5, 0)):
                a = TAU * i / k.by(10, 5, 1)
                k.beam([(x + (e + .1) * math.cos(a), y + (e + .1) * math.sin(a), h) for e, h in [(R + .1, 64.2)] + q[1:]], .55, .5, STONE, (-math.sin(a), math.cos(a), 0))
            for j in (2, 4) if k.near else ():
                e, h = q[j]
                k.hoop([(e - .1, h - .25), (e + .3, h - .25), (e + .3, h + .25), (e - .1, h + .25)], n, STONE, (x, y))
        bed(k, cut(-50, -44, -20, 34, 2), 63, r, .9, 8, 4, (1.8, 2.6))
        bed(k, cut(-14, 6, -50, -30, 6), 63, r, .9, 8, 5, (2.0, 3.2))
        pool(k, cut(14, 44, 38, 50, 4, 4, 0, 0), 63, .8, .7)
        pool(k, cut(-46, -20, 40, 50, 0, 4, 4, 0), 63, .8, .7)
        if not k.far:
            life(k, base, 63, r, 34)
            pad(k, 45, -46 + 8, 66.5, 6.5, 1, 3.4)


def bloc11(k, p, s):
    """The market: petals of shell that overlap over a square, lit from under; a street of galleries cut deep through
    the house, storey over storey of light."""
    r, t = random.Random(s * 37 + 111), 95.0
    o = cut(-E, E, -E, E, 6, 6, 12, 12)
    gorge(k, o, 34, t, 0, body=True)
    west = [(-F, -F + 6), (-F + 6, -F), (-13, -F), (-6, -20), (-12, F), (-F + 12, F), (-F, F - 12)]
    east = [(1, -F), (F - 6, -F), (F, -F + 6), (F, F - 12), (F - 12, F), (2, F), (9, -18)]
    wing(k, west, 33.8, 70, 3, r=r, trails=(3,))
    wing(k, east, 33.8, 63, 0, r=r, trails=(5,))
    with laid(k):
        street(k, o, 6, 30, r, 5, (WARM, AMBER))
        # The deep street: floors of light on both sides.
        for i, (a, b) in enumerate((((-8.2, -20.3), (-14.2, 52)), ((-15.2, -52), (-8.4, -20.6)), ((4.2, 52), (11, -17.8)), ((11, -18.4), (3.4, -52)))):
            l = math.dist(a, b)
            for j in range(k.by(4, 2, 0)):
                with k.wall(a, b):
                    z = 36 + 7 * j * k.by(1, 2, 1)
                    board(k, (1, z, 2.6 if i > 1 else 3.6), (l - 2, 0, 0), (0, 4.2, 0), 4, (i + 2 * j) % 8, (l - 2, 4.2), .3)
                    if k.near:
                        k.box(.4, l - .4, z - .9, z - .2, 0, 4.6 if i > 1 else 5.4, STONE)
                        less(k, 0)
        if not k.far:
            for i, y in enumerate((-40, -8, 14, 38)):
                walkway(k, (-13, y), (9, y + 2), (55, 48, 58, 50)[i], 3.6, (WARM, AMBER)[i % 2])
        # Petals over the terrace of the east.
        for i, (x, y, R, h, a) in enumerate(((22, -34, 17, 13, .4), (37, -17, 18, 16, 2.0), (24, 2, 19, 14.5, 3.4), (40, 20, 15, 12, 1.2), (22, 34, 17, 15, 5.0))):
            u, v = math.cos(a), math.sin(a)

            def f(e, q):
                e, q = -1 + 2 * e, -1 + 2 * q
                w = R * .72 * (1 - .45 * abs(q) ** 2.2) * e
                d = R * q
                x_, y_ = x + d * u - w * v, y + d * v + w * u
                return max(4, min(52.8, x_)), max(-52.8, min(52.8, y_)), 63 + h * (1 - .42 * q * q - .30 * e * e) + 2.0 * q
            leaf(k, f, k.by(6, 3, 2), k.by(8, 4, 2), .6, SHELL, STONE, HULL if i % 2 == 0 else STONE, (3,) if i == 2 and k.near else None)
            if k.far:
                only(k, 0, 2, 4, 6)
            for j in range(k.by(3, 1, 0)):
                b = a + j * TAU / 3
                k.bar((x + 2.0 * math.cos(b), y + 2.0 * math.sin(b), 62.9), (x + R * .4 * math.cos(b), y + R * .4 * math.sin(b), 63 + h * .90), .5, .5, STONE)
            if k.near:
                # Stalls under each, their lamps.
                for j in range(5):
                    b = a + j * TAU / 5
                    q = (x + R * .5 * math.cos(b), y + R * .5 * math.sin(b))
                    if 12 < q[0] < 49 and abs(q[1]) < 48:
                        with k.at(*q, 0, b):
                            stand(k, -1.6, 1.6, -1.1, 1.1, 63, 64.1, r.choice((HULL, STONE, SHELL)))
                            k.box(-1.9, 1.9, -1.4, 1.4, 65.6, 65.8, r.choice((HULL, SHELL)))
                            k.box(-1.2, 1.2, -.12, .12, 65.4, 65.6, LAMP)
                            for e in (-1.6, 1.5):
                                k.box(e, e + .1, -1.1, -1.0, 63, 65.7, TRIM)
                                less(k, 0, 1)
        bed(k, [(-50, -44), (-44, -50), (-17, -50), (-12, -24), (-30, -20), (-50, -20)], 70, r, 1.0, 18, 7, (2.2, 3.6), afar=2)
        pool(k, cut(-49, -22, -14, 6, 4, 4, 4, 4), 70, .8, .7)
        pad(k, -34, 27, 76, 13, 2, 5.9)
        if not k.far:
            life(k, west, 70, r, 20)
            life(k, east, 63, r, 14)
            with k.wall((-E - .3, 20), (-E - .3, -20)):
                holo(k, (10, 34, 2.2), (17, 0, 0), (0, 22, 0), 0)


def bloc12(k, p, s):
    """The school: low houses under pale plates round lawns, small grounds, a garden of steps, a tower like a folded
    leaf with a bell of light."""
    r, t = random.Random(s * 41 + 112), 95.0
    o = cut(-E, E, -E, E, 12, 12, 6, 6)
    gorge(k, o, 50, t, 2, body=True)
    base, high = cut(-F, F, -F, F, 14, 14, 8, 8), cut(-F, 6, 14, F, 0, 10, 0, 8)
    wing(k, base, 49.8, 58, 1, r=r, trails=(0, 2), rim=False)
    wing(k, high, 57.8, 68, 3 if not k.far else 1, r=r, trails=(0,))
    with laid(k):
        street(k, o, 6, 42, r, 5, (WARM, GREEN))
        carpet(k, cut(-32, 16, -34, 6, 6, 10, 6, 10), 58, LEAVES, thick=.5, side=STONE)
        field(k, 36, -6, 32, 20, 58.1, PI / 2, True, 7)
        field(k, 32, 34, 26, 16, 58.1, 0, True, 7)
        houses = [([(-51, -32), (-36, -47), (-31, -42), (-38, -30), (-38, 8), (-51, 8)], 7), (cut(-26, 18, -51.5, -40, 2, 5, 0, 0), 6), (cut(24, 47, -49, -30, 0, 10, 3, 3), 8)]
        for i, (q, h) in enumerate(houses):
            if i == 0:
                # (Hollow: said as two.)
                pavilion(k, cut(-51, -38, -30, 9, 3, 0, 0, 0), 58, h, r, garden=3)
            else:
                pavilion(k, q, 58, h, r, (ROOF, ROOF, PLATES)[i], garden=4 if i == 1 else False)
        # The tower: a leaf folded round its stair.
        claw(k, .8, [(57.5, 5.5, 11, 5), (70, 5.0, 9.5, 4.4), (84, 3.6, 6, 3), (94.4, 1.6, .8, .8)], 7, (-.2, .2), BANDS, steps=(9, 4, 2), c=(-46, -44))
        if not k.far:
            k.lathe([(.9, 58), (.7, 84), (0, 86)], 8, ENGINE, (-46.5, -44.5))
            less(k, -1)
            lit(k, CORE + 3)
        pool(k, cut(-48, -30, 22, 44, 5, 0, 5, 0), 68, .8, .7)
        pavilion(k, cut(-24, 0, 26, 47, 5, 5, 5, 0), 68, 7, r, PLATES, 2.2)
        spots = [(-24, -26), (-10, -6), (6, -24), (-26, 0), (8, 0), (-6, -30)]
        for i in range(k.by(6, 4, 0)):
            tree(k, *spots[i], 58.4, r.uniform(2.6, 4.4), r, 0 if i % 2 else 1)
        if not k.far:
            for i in range(3):
                bed(k, rect(-22 + 9 * i, -16 + 9 * i, 28 + 2 * i, 44), 75, r, .5, 2, 0, (1.4, 2.0)) if k.near else None
            life(k, base, 58, r, 26)
            life(k, high, 68, r, 14)
        aerials(k, 1, 50, 68, 18, r)
