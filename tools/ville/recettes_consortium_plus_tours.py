"""More towers of the yards (style "consortium"): tour11 to tour18, and large5 to large8, as wide as several blocks. The
words are those of recettes_consortium.py and recettes_consortium_tours.py, and the few below. Each has a plan of its own,
seen from the sky: a star of blades, a cage, a square sheared from corner to corner, a drill, a rack of three trays, a
winding stair, a six-sided keep, a fan, a ream, a trivet, a bow, a hill of terraces in a half ring. All of them stand wide in the crust and end thin."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, ENGINE, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, facet, lerp, rect, ring, square, turned
from recettes_consortium import crane, freight, laid, lattice, less, mains, rooted, stand, tole
from recettes_consortium_gradins import kept
from recettes_consortium_tours import HULLS, OFFICES, PLANT, YARD, flat, plots, pylon, rim, sheds, skin


# ---- Words ----

@contextmanager
def great(k):
    """The masses and lights that make the figure: set on, not welded, and never the first to go."""
    with laid(k), kept(k):
        yield k


# What a pale mass and a dark one are clothed with: each keeps its colour from afar.
PALE = dict(blind=(STONE, STONE, STONE, STONE, PIERS), wall=STONE)
DARK = dict(blind=(PLATES, PLATES, PLATES, PIERS), wall=PLATES)
# Walls of plate with few windows: a great light tells more on them.
QUIET = (.16, .52, .16, .04, .02)
TONE = {STONE: PALE, PLATES: DARK}


def glow(k, a, b, w, mat=LAMP):
    """The one great line of a tower, there at every distance."""
    with great(k):
        w *= k.by(1, 1.3, 2.2)
        k.bar(a, b, w, w, mat)
        if k.far:
            less(k, 0, 1)


def tier(k, lo, z0, hi, z1, mat, r, top=DECK, lip=SHELL, skip=(), foot=74, high=2.0, **say):
    """One storey of a mass, from an outline to that over it: its body, its walls made to live, the lip of its deck."""
    with great(k):
        k.loft([(lo, z0), (hi, z1)], mat, top, TRIM)
        less(k, -2)
    if k.far:
        return
    n, z = len(lo), max(z0, foot)
    f = (z - z0) / (z1 - z0)
    at = [(lerp(a[0], b[0], f), lerp(a[1], b[1], f), z) for a, b in zip(lo, hi)]
    with laid(k):
        for i in range(n):
            j = (i + 1) % n
            if i not in skip and math.dist(at[i], at[j]) > 7 and z1 - z > 12:
                skin(k, at[i], at[j], (*hi[j], z1 - 2), (*hi[i], z1 - 2), r, **{**TONE.get(mat, DARK), **say})
        if lip:
            rim(k, hi, z1, high, lip)


# ---- Towers ----

def tour11(k, p, s):
    """The capstan: an eight-sided mast drawn in six times, and round every length of it eight blades set on edge, pale and
    dark by turns, each length shorter in the arm than that under it: a star from the sky, a stair from the street."""
    r = random.Random(s * 7 + 3)
    # Lengths: from, to, how far out the mast, how far out the blades, how thick these.
    parts = ((60, 226, 54, 84, 9.0), (226, 384, 42, 68, 8.0), (384, 530, 31.5, 53, 7.0), (530, 664, 22.5, 39.5, 6.0), (664, 782, 14.5, 27, 5.0), (782, 872, 8, 16, 3.6))
    rooted(k, ring(0, 0, 84.5, 8, PI / 8) if not k.far else ring(0, 0, 80, 4, PI / 4), 70, 940)
    if k.far:
        with great(k):
            k.loft([(ring(0, 0, 58, 4), 60), (ring(0, 0, 34, 4), 384), (ring(0, 0, 9, 4), 872)], [PLATES, STONE], DECK, TRIM)
            for i in range(4):
                half = [(84, 60), (76, 212), (57, 226), (48, 516), (28, 530), (12, 872)]
                with k.at(turn=i * PI / 4):
                    tole(k, half + [(-x, z) for x, z in half[::-1]], -4.5, 4.5, STONE if i % 2 else PLATES)
            k.mast(0, 0, 870, 3.4, 69)
        return
    for j, (z0, z1, c, e, t) in enumerate(parts):
        lo, hi = ring(0, 0, c, 8), ring(0, 0, c * .93, 8)
        tier(k, lo, z0, hi, z1, PLATES if j % 2 else STONE, r, DECK if j % 2 else ROOF, SHELL if j % 2 == 0 else TRIM, rows=(17, 25, 34), step=16, mix=(YARD, PLANT, OFFICES, YARD, PLANT, OFFICES)[j], ledge=1.2)
        for i in range(8):
            q = [(c * .8, z0 - .5), (e, z0 - .5), (e * .925, z1 - 15), (e * .86, z1 - 3), (c * .8, z1 - 3)]
            m = STONE if i % 2 else PLATES
            y = t / 2
            with k.at(turn=i * PI / 4):
                with great(k):
                    tole(k, q, -y, y, m, SHELL if i % 2 == 0 and j in (0, 2, 4) else None, STONE if i % 2 else ROOF)
                with laid(k):
                    for g in (-1, 1) if k.near else ():
                        flat(k, q, g * y, g, max(76, z0 + 2), z1 - 6, r, c + 1, rows=(25, 34, 42), step=22, mix=HULLS if j < 4 else (.1, .5, .1, 0, 0), ledge=.9, **TONE[m])
                    # A bar of light where a blade meets the mast, on four of them, in two lengths.
                    if i % 2 and j in (1, 3) and k.near:
                        k.box(c + 1, e * .84, -.35, .35, z1 - 3.1, z1 - 2.2, ENGINE)
        if k.near:
            with laid(k):
                for i in range(8):
                    a = (i + .5) * PI / 4
                    if j < 4 and i % 2:
                        n = parts[j + 1][2]
                        with k.at(0, 0, 0, a):
                            stand(k, n + 1, c * .84, -4, 4, z1, z1 + 5 + 2 * (i % 3), (MACHINE, STONE, PIERS)[(i + j) % 3], ROOF)
    # One great light: four seams up the second and third lengths of the mast.
    for i in range(4):
        a = (i + .5) * PI / 2
        c, q = math.cos(a), math.sin(a)
        glow(k, (39.9 * c, 39.9 * q, 240), (37.6 * c, 37.6 * q, 372), .9)
    with great(k):
        k.box(-6, 6, -6, 6, 871, 880, BANDS, ROOF)
        k.box(-7, 7, -7, 7, 879.8, 882, SHELL, DECK)
        pylon(k, 0, 0, 881.8, 939, 8, 1.2, 8, SHELL)


def tour12(k, p, s):
    """The headframe: a dark tower in six steps rises out of a cage of pale steel, four raking legs braced from belt to belt
    that lean in from the corners of two blocks and end, belt on belt, at two thirds of it; ochre at the joints."""
    r = random.Random(s * 5 + 8)
    out = lambda z: lerp(100, 40, (z - 66) / 330)
    belts = (70, 186, 300, 396)
    body = ((60, 186, 66, 62), (186, 300, 53, 49), (300, 396, 42, 39), (396, 484, 33, 30), (484, 552, 23, 20), (552, 594, 13, 11))
    rooted(k, facet(rect(-104.5, 104.5, -104.5, 104.5), 16)[0] if not k.far else rect(-102, 102, -102, 102), 68, 640)
    if k.far:
        with great(k):
            for a, b, z0, z1, m in ((66, 51, 60, 300, PLATES), (42, 31, 299, 484, STONE), (22, 11, 483, 594, PLATES)):
                k.loft([(rect(-a, a, -a, a), z0), (rect(-b, b, -b, b), z1)], m, DECK, TRIM)
                less(k, -2)
            k.mast(0, 0, 593, 3, 46)
    else:
        for j, (z0, z1, a, b) in enumerate(body):
            m = (PLATES, STONE)[j in (3, 5)]
            tier(k, rect(-a, a, -a, a), z0, rect(-b, b, -b, b), z1, m, r, (DECK, ROOF, DECK)[j % 3], SHELL if j > 2 else TRIM, rows=(17, 25), step=17, mix=(YARD, OFFICES, PLANT, OFFICES, YARD, OFFICES)[j])
    # The cage.
    with great(k):
        for gx, gy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            w0, w1 = 16, 9
            o0, o1 = out(66) - 5, out(396) + 1
            k.loft([(square(gx * o0, gy * o0, w0), 66), (square(gx * o1, gy * o1, w1), 402)], STONE, SHELL, TRIM)
            less(k, -2)
    for i in range(4):
        with k.at(turn=i * PI / 2), great(k):
            for j, (z0, z1) in enumerate(zip(belts, belts[1:])):
                a, b = out(z0), out(z1)
                w = 5.4 - j
                if k.far:
                    if j < 2:
                        k.bar((-a, -a, z0), (b, -b, z1), 6, 6, TRIM)
                        less(k, 0, 1)
                    k.box(-b, b, -b - 3, -b + 3, z1 - 4, z1 + 4, SHELL if j == 2 else STONE)
                    less(k, 0, 3, 5)
                    continue
                k.bar((-a, -a, z0), (b, -b, z1), w, w, TRIM)
                k.bar((a, -a, z0), (-b, -b, z1), w, w, TRIM)
                if k.near:
                    lattice(k, (-b, -b, z1), (b, -b, z1), 6, 9, max(6, int(b / 5)), STONE, .8, False)
                else:
                    k.box(-b, b, -b - 2.4, -b + 2.4, z1 - 4, z1 + 4, STONE)
                # Ochre where leg and belt meet; a walk from the belt to the tower.
                q = lerp(16, 9, (z1 - 66) / 336) / 2 + 1.6
                k.box(-b - q, -b + q, -b - q, -b + q, z1 - 7, z1 + 7, SHELL, DECK)
                c = body[j][3]
                if b - c > 3:
                    k.box(-6, 6, -b, -c + 1, z1 - 3, z1 + .2, STONE, DECK)
    if k.far:
        return
    with laid(k):
        for i in range(4):
            with k.at(turn=i * PI / 2):
                freight(k, (-68, 66, -101, -80), 68, r, 3, .8)
                for j in range(5):
                    z, a, b = body[j][1], body[j][3], body[j + 1][2]
                    sheds(k, (-a + 2, a - 12, -a + 1.5, -b - 1.5), z, r, 3, (4, 9), (MACHINE, STONE, PIERS))
    # Light: one seam up the middle of two faces of the tower, over the cage.
    for i in (0, 2):
        with k.at(turn=i * PI / 2):
            for j in (3, 4):
                z0, z1, a, b = body[j]
                glow(k, (0, -a - .4, z0 + 10), (0, -b - .8, z1 - 8), 1.0)
    with great(k):
        k.box(-9, 9, -9, 9, 594, 603, BANDS, ROOF)
        k.box(-10, 10, -10, 10, 602.8, 605, SHELL, DECK)
        pylon(k, 0, 0, 604.8, 639, 7, 1.2, 6, SHELL)


def tour13(k, p, s):
    """The shear: one square tower cut from corner to corner by a chasm the sky shows through; its two halves, one pale and
    one dark, have slipped, the first ends half as high again as the other, and each draws in by steps toward the cut."""
    r = random.Random(s * 3 + 9)
    c, g = 84.6, 12.0  # half the square; half the chasm, square to it
    d = g * math.sqrt(2)
    o = [(-c, -c + 30), (-c + 30, -c), (c - d, -c), (-c, c - d)]

    def half(f):
        """Its outline drawn in by f toward the middle of the cut, which stays where it is."""
        m = (-d / 2, -d / 2)
        return [(m[0] + (x - m[0]) * f, m[1] + (y - m[1]) * f) for x, y in o]
    halves = (((60, 262, 1.0, .93), (262, 470, .76, .69), (470, 656, .52, .44)), ((60, 226, 1.0, .94), (226, 412, .84, .77)))
    plots(k, [half(1.0), [(-x, -y) for x, y in half(1.0)]], 70, 700, 5)
    for n, steps in enumerate(halves):
        m = (STONE, PLATES)[n]
        with k.at(turn=n * PI):
            for j, (z0, z1, a, b) in enumerate(steps):
                lo, hi = half(a), half(b)
                tier(k, lo, z0, hi, z1, m, r, DECK if (j + n) % 2 else ROOF, SHELL, skip=(2,), rows=(21, 29, 38), step=22, mix=(QUIET, HULLS, YARD)[(j + n) % 3])
                if k.far:
                    continue
                with laid(k):
                    # The face on the chasm: blind plates, ribs from foot to head.
                    zz = max(z0, 74)
                    f = (zz - z0) / (z1 - z0)
                    u, v = [tuple(lerp(lo[i][w], hi[i][w], f) for w in (0, 1)) for i in (2, 3)]
                    skin(k, (*u, zz), (*v, zz), (*hi[3], z1 - 2), (*hi[2], z1 - 2), r, rows=(25, 33, 42), step=24, mix=(.05, .40, .0, .0, .0), ledge=.8, **TONE[m])
                    q = [(lerp(lo[2][i], lo[3][i], t), lerp(hi[2][i], hi[3][i], t)) for t in (.12, .31, .69, .88) for i in (0, 1)]
                    for (x0, x1), (y0, y1) in zip(q[::2], q[1::2]) if k.near else ():
                        k.bar((x0, y0, zz), (x1, y1, z1 + 2), 3, 3, TRIM)
                    # A blade up the cut corner, and the two sharp edges.
                    for t in (.15, .5, .85) if k.near else (.5,):
                        u, v = [[lerp(e[0][i], e[1][i], t) for i in (0, 1)] for e in (lo, hi)]
                        k.bar((*u, zz), (*v, z1 + 4), 3.0, 4.2, SHELL if t == .5 else TRIM)
                    if j + 1 < len(steps):
                        # On the ledges, in the angle of wall and lip.
                        for i in (1, 3):
                            u, v, e = hi[i], hi[(i + 1) % 4], half(steps[j + 1][2])
                            u2, v2 = e[i], e[(i + 1) % 4]
                            for t, h in ((.3, 7), (.5, 11), (.72, 6)):
                                x, y = [(lerp(u[w], v[w], t) + lerp(u2[w], v2[w], t)) / 2 for w in (0, 1)]
                                stand(k, x - 6, x + 6, y - 6, y + 6, z1, z1 + h, (MACHINE, STONE, PIERS)[(i + h) % 3], ROOF)
    with k.at(turn=-PI / 4):
        # (x along the cut, y across it.) Rungs from half to half; one great line of light on either lip.
        with great(k):
            for i, z in enumerate((142, 212, 282, 352)):
                if k.far and i % 2:
                    continue
                x = (-40, 34, -26, 20)[i]
                k.box(x - 8, x + 8, -g - 1, g + 1, z, z + 10, SHELL, DECK)
                if k.near:
                    k.box(x - 8.3, x + 8.3, -g + 1, g - 1, z + 3, z + 7, BANDS)
        glow(k, (0, -g + .3, 76), (0, -g + .3, 648), 1.5, LAMP)
        glow(k, (0, g - .3, 76), (0, g - .3, 404), 1.5, LAMP)
    if k.far:
        with great(k):
            k.mast(-24, -24, 654, 4, 45)
        return
    with laid(k):
        # The low half's roof is a yard: a crane, freight, sheds.
        crane(k, 26, 26, 412, 30, 30, .8, r, SHELL)
        sheds(k, (-14, 12, 42, 60), 412, r, 2, (6, 11), (STONE, MACHINE))
        sheds(k, (42, 60, -14, 12), 412, r, 2, (6, 11), (STONE, MACHINE))
    with great(k):
        x = -23
        k.box(x - 9, x + 7, x - 9, x + 7, 655, 664, BANDS, ROOF)
        pylon(k, x, x, 663.8, 699, 7, 1.2, 6, SHELL)


def tour14(k, p, s):
    """The drill: one square mast in fourteen lengths, each a little thinner than that under it and turned a little further,
    two sides pale and two dark, so that a stripe winds round it from the crust to the point."""
    r = random.Random(s * 11 + 2)
    n, z0, z1 = 14, 66.0, 890.0
    rooted(k, ring(0, 0, 64, 8, PI / 8) if not k.far else ring(0, 0, 63, 4, PI / 4), 68, 980)
    half = lambda i: lerp(44.5, 7.0, (i / n) ** .86)
    # (Lengths shorter and shorter.)
    marks = [lerp(z0, z1, 1 - (1 - i / n) ** 1.25) for i in range(n + 1)]
    for i in range(n):
        a, b, lo, hi = marks[i], marks[i + 1], half(i), half(i) * .965
        with k.at(turn=i * PI / 24):
            v = [(x, y, a - (0 if i == 0 else .3)) for x, y in square(0, 0, 2 * lo)] + [(x, y, b) for x, y in square(0, 0, 2 * hi)]
            with great(k):
                k.put(v, [((0, 1, 5, 4), STONE, 0, None), ((1, 2, 6, 5), PLATES, 0, None), ((2, 3, 7, 6), STONE, 0, None), ((3, 0, 4, 7), PLATES, 0, None), ((4, 5, 6, 7), DECK if i % 2 else ROOF, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])
                less(k, -1)
            if k.far:
                continue
            with laid(k):
                for m in range(4):
                    j = (m + 1) % 4
                    p0, p1, p2, p3 = v[m], v[j], v[4 + j], v[4 + m]
                    f = max(p0[2], 74)
                    skin(k, (*p0[:2], f), (*p1[:2], f), (*p2[:2], b - 1.5), (*p3[:2], b - 1.5), r, rows=(13, 17, 21), step=15, mix=((.30, .34, .12, .05, .0), HULLS)[m % 2], ledge=1.0, **(DARK if m % 2 else PALE))
            with great(k):
                # The strake that winds: the same corner of every length, ochre; the three others dark.
                for m in range(4 if k.near else 1):
                    q = 1.01
                    k.bar((v[m][0] * q, v[m][1] * q, max(a, 68)), (v[4 + m][0] * q, v[4 + m][1] * q, b + .8), 2.6 if m == 0 else 1.5, 2.6 if m == 0 else 1.5, SHELL if m == 0 else TRIM)
            if k.near:
                rim(k, [q[:2] for q in v[4:]], b, 1.4, TRIM if i % 3 else SHELL, .5)
    # Light: under the lip of every third length, one line on each side.
    if not k.far:
        for i in (2, 5, 8, 11):
            h, z = half(i) * .97 + .3, marks[i + 1] - 3.0
            with k.at(turn=i * PI / 24):
                for m in range(4):
                    with k.at(turn=m * PI / 2):
                        glow(k, (-h * .8, -h - .2, z), (h * .8, -h - .2, z), .8, LAMP)
    with great(k):
        if k.far:
            k.mast(0, 0, 889, 3, 90)
        else:
            with k.at(turn=n * PI / 24):
                k.box(-6, 6, -6, 6, 889, 899, BANDS, ROOF)
                k.box(-6.8, 6.8, -6.8, 6.8, 898.8, 901, SHELL, DECK)
            pylon(k, 0, 0, 900.8, 979, 8, 1.2, 10, SHELL)


def tour15(k, p, s):
    """The trestle: three long halls, each smaller than that under it, carried one over the other on straight piers of plate
    set on edge; under each of them a storey is left open from side to side, square and empty, and the sky shows through."""
    r = random.Random(s * 13 + 1)
    # Halls: from, to, half their length, half their depth, of what. Under each, its piers.
    halls = ((158, 236, 64, 46, PLATES), (270, 328, 49, 35, STONE), (354, 392, 35, 24, PLATES))
    rooted(k, facet(rect(-69.5, 69.5, -54, 54), 9)[0] if not k.far else rect(-69, 69, -53, 53), 68, 420)
    under = 68
    for j, (z0, z1, a, b, m) in enumerate(halls):
        t = (9, 7, 6)[j]
        other = STONE if m == PLATES else PLATES
        with great(k):
            # The piers: pairs of plates, the outer ones flush with the ends of the hall.
            for x in (-a + t / 2 + .6, -a * .36, a * .36, a - t / 2 - .6) if not k.far else (-a + 6, a - 6):
                w = t if not k.far else 12
                for g in (-1, 1):
                    y0, y1 = sorted((g * (b - .6), g * b * (.36 if not k.far else .1)))
                    k.box(x - w / 2, x + w / 2, y0, y1, under - .5, z0 - 5, other)
                    less(k, 0, 1)
            # The lifts, in the middle.
            k.box(-a * .13, a * .13, -b * .2, b * .2, under - .5, z0 - 5, PIERS)
            less(k, 0, 1)
            # The frame the hall is set on, and the hall.
            if not k.far:
                k.box(-a - 1, a + 1, -b - 1, b + 1, z0 - 5.6, z0 + .4, SHELL if j != 1 else TRIM, DECK)
            lo, hi = rect(-a, a, -b, b), rect(-a * .97, a * .97, -b * .96, b * .96)
            k.loft([(lo, z0 if not k.far else z0 - 5.6), (hi, z1)], m, (DECK, ROOF, DECK)[j], TRIM)
            less(k, -2)
        if not k.far:
            with laid(k):
                for i in range(4):
                    n = (i + 1) % 4
                    skin(k, (*lo[i], z0 + 1), (*lo[n], z0 + 1), (*hi[n], z1 - 2), (*hi[i], z1 - 2), r, rows=(13, 17, 21), step=15, mix=(OFFICES, YARD, OFFICES)[j], ledge=1.2, **TONE[m])
                rim(k, hi, z1, 2.2, SHELL if j == 1 else TRIM)
                for g in (-1, 1):
                    # Blades down the long sides, over every pier; a cross of bars in the two end bays.
                    for x in (-a * .36, a * .36):
                        k.box(x - 1.4, x + 1.4, *sorted((g * (b * .94), g * (b + 3.2))), z0 - 5.6, z1 + 3, other, SHELL)
                    if k.near:
                        for x0, x1 in ((-a + t, -a * .36 - t / 2), (a * .36 + t / 2, a - t)):
                            y = g * (b - 3)
                            k.bar((x0, y, under + 1), (x1, y, z0 - 6), 2.0 - .3 * j, 2.0 - .3 * j, TRIM)
                            k.bar((x1, y, under + 1), (x0, y, z0 - 6), 2.0 - .3 * j, 2.0 - .3 * j, TRIM)
                        for x in (-a + t / 2 + .6, -a * .36, a * .36, a - t / 2 - .6):
                            # Ochre shoes on the piers, joints up them.
                            y0, y1 = sorted((g * (b + .2), g * b * .34))
                            k.box(x - t / 2 - .8, x + t / 2 + .8, y0, y1, under - .3, under + (9, 4, 3)[j], SHELL, DECK)
                            for z in range(int(under) + 20, int(z0) - 10, 14):
                                k.box(x - t / 2 - .4, x + t / 2 + .4, y0, y1, z, z + 1.2, TRIM, TRIM)
                # On the ledge round the next hall.
                a2, b2 = (halls[j + 1][2], halls[j + 1][3]) if j < 2 else (12, 9)
                for g in (-1, 1):
                    sheds(k, (*sorted((g * (a2 + 3), g * (a * .97 - 2))), -b + 5, b - 5), z1, r, 3, (4, 9), (MACHINE, STONE, PIERS))
                if j < 2:
                    freight(k, (-a2, a2, b2 + 3, b * .96 - 1), z1, r, 2)
        # The light: one line under the frame, along either side.
        if j < 2:
            for g in (-1, 1):
                glow(k, (-a * .9, g * (b + .9), z0 - 6.2), (a * .9, g * (b + .9), z0 - 6.2), 1.1)
        under = z1
    if not k.far:
        with laid(k):
            freight(k, (-46, 46, -9, 9), 68, r, 3)
    with great(k):
        if k.far:
            k.mast(0, 0, 391, 1.8, 28)
        else:
            k.box(-11, 11, -8, 8, 391.8, 400, BANDS, ROOF)
            k.box(-12, 12, -9, 9, 399.8, 401.6, SHELL, DECK)
            pylon(k, 0, 0, 401.4, 419, 5, 1.1, 4, SHELL)


def tour16(k, p, s):
    """The windlass: sixteen square piles of plate shut close round a square mast, each a step higher than the one before; they
    turn twice round it, the second time further in, so that one stair with straight sides climbs from the crust to the lamp."""
    r = random.Random(s * 17 + 4)
    rooted(k, facet(rect(-74.5, 74.5, -74.5, 74.5), 8)[0] if not k.far else rect(-74, 74, -74, 74), 68, 480)
    c = (71.0, 41.0, 17.5)  # half the outer square, the inner one, the mast
    top = lambda i: lerp(118, 408, i / 15)
    n = 16 if not k.far else 8
    for q in range(n):
        i = q if not k.far else 2 * q + 1
        o, e = c[i // 8], c[i // 8 + 1]
        cut = lerp(-o, e, .5)
        y0, y1 = (-o, cut) if i % 2 == 0 else (cut, e)
        if k.far:
            y0 = -o
        t, m = top(i), (STONE, PLATES)[(q + q // 4) % 2]
        f = .955
        with k.at(turn=(i // 2 % 4) * PI / 2):
            # (Into the next pile and the mast by a metre: those are higher.)
            lo, hi = rect(e - 1, o, y0, y1 + 1), rect(e - 1, o * f, y0 * f if y0 == -o else y0, y1 + 1)
            top_ = (DECK, ROOF, STONE, ROOF)[i % 4]
            if k.far:
                with great(k):
                    k.loft([(lo, 60), (hi, t)], m, top_, TRIM)
                    less(k, -2)
                continue
            tier(k, lo, 60, hi, t, m, r, top_, SHELL if i % 4 == 0 else TRIM, skip=(0, 2, 3), foot=74 if i < 8 else top((i - 8) // 2 * 2) + 2, high=2.6, rows=(17, 25), step=15, mix=(OFFICES, YARD)[i % 2], ledge=1.1)
            with laid(k):
                say = dict(rows=(13, 17), step=14, mix=YARD, ledge=1.0, **TONE[m])
                g = lambda j, z: (lerp(lo[j][0], hi[j][0], (z - 60) / (t - 60)), lerp(lo[j][1], hi[j][1], (z - 60) / (t - 60)), z)
                # Its side toward the pile before it, over that one's head.
                z = (74 if i < 8 else top(i - 8) + 2) if i % 2 == 0 else top(i - 1) + 2
                if t - z > 12:
                    skin(k, g(0, z), g(1, z), g(1, t - 2), g(0, t - 2), r, **say)
                # The end of a turn: a cliff over the first pile of that turn.
                if i % 8 == 7:
                    z = top(i - 7) + 2
                    skin(k, g(2, z), g(3, z), g(3, t - 2), g(2, t - 2), r, **{**say, "mix": QUIET})
                w = (o * f - e) * .5
                stand(k, e + 1, e + w, y0 + 6, y1 - 6, t, t + 6 + i % 3, (BANDS, MACHINE, STONE)[i % 3], ROOF)
                if k.near:
                    sheds(k, (e + w + 1, o * f - 3, y0 + 7, y1 - 4), t, r, 3, (3, 7), (MACHINE, STONE, PIERS))
                    # Joints up its front.
                    for v in (.33, .67):
                        y = lerp(y0, y1, v)
                        k.bar((*g(1, 74)[:1], y, 74), (*g(1, t)[:1], y, t + 1), 1.6, 2.0, TRIM)
    # The great line: up the cliff where the outer turn ends, an ochre stem beside it.
    with k.at(turn=3 * PI / 2):
        for a, b, z0, z1 in ((c[0], c[1], top(0), top(7)), (c[1], c[2], top(8), top(15))):
            glow(k, (b + .55 * (a * .96 - b), b + 1.3, z0 + 4), (b + .55 * (a * .96 - b), b + 1.3, z1 - 5), 1.2)
            if not k.far:
                with great(k):
                    x0, x1 = a - 3, a * .955 - 1.5
                    k.bar((x0, b + 1, z0 - 1), (x1, b + 1, z1 + 4), 4, 3.4, SHELL)
    # The mast and its lamp room: light behind blades, under a lid no wider than it.
    six = lambda h: rect(-h, h, -h, h)
    if k.far:
        with great(k):
            k.box(-16, 16, -16, 16, 380, 450, PLATES, ROOF)
            less(k, 0)
            k.box(-1.8, 1.8, -1.8, 1.8, 449, 479, TRIM)
            less(k, 0, 1)
        return
    tier(k, six(17.5), 60, six(16.5), 430, PLATES, r, DECK, SHELL, foot=392, rows=(13, 17), step=12, mix=YARD)
    with great(k):
        k.box(-12.5, 12.5, -12.5, 12.5, 429.8, 446, BANDS, ROOF)
        k.box(-14.6, 14.6, -14.6, 14.6, 445.8, 449.6, STONE, ROOF)
        for i in range(4):
            with k.at(turn=i * PI / 2):
                for x in (-13.6, -4.6, 4.6):
                    k.box(x - .8, x + .8, -14.4, -12.8, 429.8, 446, STONE)
                k.box(-12.6, 12.6, -12.9, -12.4, 437, 438.4, LAMP)
        pylon(k, 0, 0, 449.4, 479, 6, 1, 5, SHELL)


def tour17(k, p, s):
    """The six flats: a low, broad keep with six sides, shut and solid, that ends in two steps; against each of its sides leans
    a wedge of plate in steps of its own, three high and three low by turns, a slot of light between them."""
    r = random.Random(s * 19 + 6)
    xi, g = 41.0, 4.6
    side = lambda x: x * math.tan(PI / 6) - g
    lay = lambda x: [(x, -side(x)), (x, side(x)), (xi, side(xi)), (xi, -side(xi))]
    rooted(k, ring(0, 0, 109, 6, PI / 6 + PI / 6), 72, 300)
    HIGH, LOW = ((60, 128, 94, 90), (128, 182, 79, 75.5), (182, 226, 65, 62)), ((60, 108, 94, 91), (108, 146, 77, 74.5))
    for i in range(6):
        steps, m = (HIGH, STONE) if i % 2 == 0 else (LOW, PLATES)
        with k.at(turn=(i + .5) * PI / 3):
            if k.far:
                with great(k):
                    for z0, z1, a, b in ((60, 128, 94, 90), (127, 226, 73, 62)) if i % 2 == 0 else ((60, 128, 93, 78),):
                        k.loft([(lay(a), z0), (lay(b), z1)], m, DECK if i % 4 else STONE, TRIM)
                        less(k, -2)
                continue
            for j, (z0, z1, a, b) in enumerate(steps):
                tier(k, lay(a), z0, lay(b), z1, m, r, (DECK, ROOF, STONE)[(i // 2 + j) % 3], SHELL if j < 2 else TRIM, skip=(1, 2, 3), high=2.4, rows=(13, 17, 21), step=15, mix=(YARD, HULLS)[i % 2], ledge=1.2)
                with laid(k):
                    if k.near:
                        # Its ends, on the slots; blades down its front.
                        for q in (lambda x, z: (x, side(x), z), lambda x, z: (x, -side(x), z)):
                            pts = (q(a - 1, max(z0, 76)), q(xi + 1, max(z0, 76)), q(xi + 1, z1 - 2), q(b - 1, z1 - 2))
                            pts = pts if pts[0][1] > 0 else (pts[1], pts[0], pts[3], pts[2])
                            skin(k, *pts, r, rows=(21, 29), step=16, mix=(.06, .34, .14, 0, 0), ledge=1.0, **TONE[m])
                    for c in ((-.72, -.24, .24, .72) if k.near else (0,)):
                        y = c * side(b)
                        tole(k, [(b - 3, max(z0, 72)), (min(a + 4.6, 94.2), max(z0, 72)), (b + 2.2, z1 + 4), (b - 3, z1 + 4)], y - 1.3, y + 1.3, STONE if m == PLATES else PLATES, SHELL if j == 0 and abs(c) > .5 else None)
                    w = steps[j + 1][2] if j + 1 < len(steps) else xi + 4
                    if b - w > 8:
                        sheds(k, (w + 2, b - 3, -side(w) + 3, side(w) - 3), z1, r, 4, (4, 9), (MACHINE, STONE, PIERS))
    # The keep that fills the middle: its corners look down the slots.
    six = lambda x: ring(0, 0, x / math.cos(PI / 6), 6, 0)
    keep = ((60, 256, 44, 42, STONE), (255.8, 282, 32, 30.5, PLATES)) if not k.far else ((60, 268, 44, 36, STONE),)
    for j, (z0, z1, a, b, m) in enumerate(keep):
        tier(k, six(a), z0, six(b), z1, m, r, (DECK, ROOF)[j], SHELL, foot=(148, 258)[j], high=2.4, rows=(13, 17), step=14, mix=(OFFICES, YARD)[j], ledge=1.1)
    # Light: a seam in three of the slots, and up the corner of the keep over each.
    for i in (0, 2, 4):
        a = i * PI / 3
        c, q = math.cos(a), math.sin(a)
        if not k.far:
            glow(k, (84 * c, 84 * q, 78), (78 * c, 78 * q, 122), 1.2)
        glow(k, (50.6 * c, 50.6 * q, 150), (49.2 * c, 49.2 * q, 250), 1.2)
    if k.far:
        with great(k):
            k.mast(0, 0, 267, 2.4, 32)
        return
    with laid(k):
        for i in range(6):
            with k.at(turn=(i + .5) * PI / 3):
                stand(k, 34, 39.5, -14, 10 - 4 * (i % 3), 256, 261 + 2 * (i % 2), (MACHINE, STONE, BANDS)[i % 3], ROOF)
        crane(k, 14, 12, 282, 7, 24, 2.2, r, SHELL)
    with great(k):
        k.box(-13, 7, -9, 9, 281.8, 288, BANDS, ROOF)
        k.box(-14, 8, -10, 10, 287.8, 289.4, PLATES, ROOF)
        k.mast(-4, 0, 289.3, .8, 10)


def tour18(k, p, s):
    """The fan: seven plates on edge spread like a hand of cards from one corner, where the mast they turn on stands; each is
    lower than the last, and each goes down by four steps to its point, with low halls in the angles between."""
    r = random.Random(s * 23 + 7)
    o = -91.0
    rooted(k, facet(rect(-118, 118, -118, 118), 20)[0] if not k.far else rect(-114, 114, -114, 114), 68, 360)
    tops = (336, 318, 292, 260, 224, 186, 150)
    n = len(tops)
    angle = lambda i: math.radians(lerp(2.5, 87.5, i / (n - 1)))
    reach = lambda a: min(200 / max(math.cos(a), math.sin(a)), 238)

    def leaf(i):
        """The profile of a plate, from its point back to the mast."""
        l, t = reach(angle(i)), tops[i]
        if k.far:
            return [(-6, 60), (l, 60), (l * .95, lerp(82, t, .16)), (l * .30, t), (-6, t)]
        q = [(-6, 60), (l, 60)]
        for x0, x1, h in ((1, .97, .16), (.80, .765, .42), (.58, .545, .71), (.36, .33, 1.0)):
            z = lerp(82, t, h)
            q += [(l * (x0 if x0 < 1 else 1), q[-1][1] if x0 < 1 else 74), (l * x1, z)]
        return q + [(-6, t)]
    with k.at(o, o):
        for i in range(n):
            m, a, l, t = (STONE, PLATES)[i % 2], angle(i), reach(angle(i)), tops[i]
            q = leaf(i)
            with k.at(turn=a):
                with great(k):
                    tole(k, q, -5.5, 5.5, m, SHELL if i % 2 == 0 and not k.far else None, (DECK, ROOF)[i % 2] if i % 3 else STONE)
                if k.far:
                    continue
                with laid(k):
                    for f in (-1, 1):
                        flat(k, q, 5.5 * f, f, 76, t - 2, r, 24, rows=(17, 25, 34), step=20, mix=(YARD, QUIET)[i % 2], ledge=1.0, **TONE[m])
                    # What stands on each step.
                    for (x0, _), (x1, z) in zip(q[5:-1:2], q[3:-1:2]):
                        if k.near:
                            stand(k, x0 + 4, x1 - 4, -3.4, 3.4, z, z + 5, (BANDS, MACHINE, STONE)[i % 3], ROOF)
                    k.box(20, l * .33 - 3, -4, 4, t - .1, t + 5, BANDS, ROOF)
            if i + 1 < n:
                # A hall in the angle after it, stepped too.
                b = (a + angle(i + 1)) / 2
                with k.at(turn=b):
                    for x0, x1, h, e in ((60, 176, .20, 6.2), (61, 134, .44, 6.6)):
                        w = lambda x: x * math.tan(math.radians(85 / 12)) - e
                        z = lerp(82, tops[i + 1], h)
                        u = [(x0, -w(x0)), (x1, -w(x1)), (x1, w(x1)), (x0, w(x0))]
                        if k.far and h > .3:
                            continue
                        with great(k):
                            k.prism(u, 60, z, PLATES if m == STONE else STONE, ROOF if i % 2 else DECK)
                            less(k, -2, *((3,) if k.near else (3, 0, 2)))
                        if k.near:
                            with laid(k):
                                skin(k, (x1, -w(x1), 74), (x1, w(x1), 74), (x1, w(x1), z - 1), (x1, -w(x1), z - 1), r, rows=(13, 17), step=12, mix=YARD, **(DARK if m == STONE else PALE))
                                if h < .3:
                                    sheds(k, (138, 172, -w(130) + 1, w(130) - 1), z, r, 3, (4, 8), (MACHINE, STONE))
        # The mast they turn on, a seam of light up it.
        with great(k):
            k.lathe([(24, 60), (19, 344)], k.by(12, 8, 4), PLATES, top=DECK, turn=PI / 12, flags=(0,))
            less(k, -2)
            for z in (150, 230, 310) if k.near else (310,):
                e = lerp(24, 19, (z - 60) / 284) + 1.4
                k.lathe([(e, z), (e, z + 4)], k.by(12, 8, 4), SHELL, top=DECK, turn=PI / 12, flags=(0,))
        c = math.sqrt(.5)
        glow(k, (-24.2 * c, -24.2 * c, 78), (-19.6 * c, -19.6 * c, 338), 1.3)
        if k.near:
            with laid(k):
                for j in range(12):
                    b = PI / 12 + TAU * (j + .5) / 12
                    if .6 * PI < b < 1.9 * PI and abs(b - 1.25 * PI) > .2:
                        with k.at(turn=b):
                            for z in range(84, 330, 31):
                                e = lerp(23.2, 18.4, (z - 60) / 284)
                                k.box(e - 1, e + 1.2, -3.4, 3.4, z, z + 22, STONE if (z // 31 + j) % 4 else BANDS, ROOF)
        with great(k):
            k.box(-9, 9, -9, 9, 343.8, 350, BANDS, ROOF)
            k.mast(0, 0, 350, 1.0, 9.6)
    if not k.far:
        with laid(k):
            freight(k, (40, 100, 96, 112), 68, r, 3)


# ---- As wide as several blocks ----

def large5(k, p, s):
    """The ream: nine great plates on edge, side by side across four blocks, pale and dark by turns; each ends in a stair on
    its two narrow sides, their heights make one hill, and a street goes through all of them by a gate."""
    r = random.Random(s * 29 + 3)
    tops = (196, 306, 432, 556, 656, 600, 486, 350, 232)
    n, pitch, thick = len(tops), 27.6, 21.0
    y = lambda i: (i - (n - 1) / 2) * pitch
    env = lambda z: lerp(127, 26, max(0.0, min(1.0, (z - 74) / 590)) ** .8)
    plots(k, [rect(12, 128, -124, 124), rect(-128, -12, -124, 124)], 68, 700, 10)

    def stair(i, g):
        """The narrow side of a plate, from the ground to its head: steps at heights of its own."""
        t = tops[i]
        m = max(2, round((t - 74) / 118))
        cuts = [lerp(74, t, ((j + (.0 if g > 0 else .32)) / m)) for j in range(1, m)]
        out, low = [(127, 60)], 74
        for c in cuts + [t]:
            out += [(env(low), low), (env(low) - .32 * (env(low) - env(c)), c)]
            low = c
        return out
    for i in range(n):
        t, m, a, b = tops[i], (STONE, PLATES)[i % 2], y(i) - thick / 2, y(i) + thick / 2
        if k.far:
            with great(k):
                if i in (0, 1, 7, 8):
                    w = (122, 98, 104, 118)[(0, 1, 7, 8).index(i)]
                    k.box(-w, w, a, b, 60, t, m, (DECK, ROOF, STONE)[i % 3])
                    less(k, 0)
                else:
                    z = lerp(74, t, .4)
                    tole(k, [(-126, 60), (126, 60), (env(z) + 6, z), (env(t), t), (-env(t), t), (-env(z) - 6, z)], a, b, m, None, (DECK, ROOF, STONE)[i % 3])
            continue
        ri, le = stair(i, 1), stair(i, -1)
        gate = [(-12, 60), (-12, 126), (12, 126), (12, 60)]
        q = gate + ri + [(-x, z) for x, z in le[::-1]]
        with great(k):
            tole(k, q, a, b, m, None, (DECK, ROOF, STONE)[i % 3])
        if k.far:
            continue
        with laid(k):
            wall = ri + [(-x, z) for x, z in le[::-1]]
            for f, lie, o in ((-1, a, tops[i - 1] if i else 0), (1, b, tops[i + 1] if i + 1 < n else 0)):
                if t - o > 14:
                    say = dict(rows=(21, 29, 38), step=22, mix=(YARD, QUIET, OFFICES)[i % 3], ledge=1.3, **TONE[m])
                    if o:
                        flat(k, wall, lie, f, o + 2, t - 3, r, **say)
                    else:
                        flat(k, wall, lie, f, 132, t - 3, r, **say)
                        flat(k, wall, lie, f, 74, 130, r, inner=15, **say)
                        flat(k, wall, lie, f, 74, 130, r, outer=lambda z: -15, **say)
            for g, side in ((1, ri), (-1, le)):
                for (x0, z0), (x1, z1) in zip(side[1::2], side[2::2]):
                    c = [(g * x0, a, z0), (g * x0, b, z0), (g * x1, b, z1 - 1), (g * x1, a, z1 - 1)]
                    c = c if g > 0 else [c[1], c[0], c[3], c[2]]
                    skin(k, *c, r, rows=(17, 25, 34), step=24, mix=(OFFICES, QUIET)[i % 2], ledge=1.1, **TONE[m])
                    # The lip of the step, what stands on it.
                    k.bar((g * (x1 + .3), a - .3, z1 - .8), (g * (x1 + .3), b + .3, z1 - .8), 1.0, 2.2, SHELL if i % 2 == 0 else TRIM)
                    if z1 < t and x1 - env(z1) > 9 and k.near:
                        lo, hi = sorted((g * (env(z1) + 2), g * (x1 - 2)))
                        sheds(k, (lo, hi, a + 2, b - 2), z1, r, 2, (4, 9), (MACHINE, STONE, PIERS))
            w = min(ri[-1][0], le[-1][0]) - 3
            k.box(-w, w * .6, a + 2, b - 2, t - .1, t + 6, BANDS, ROOF)
            k.box(-w - 1, w * .6 + 1, a + 1.2, b - 1.2, t + 5.9, t + 7.2, PLATES, ROOF)
            if t > 400:
                k.mast(w * .8, y(i), t, .8, 24)
    # The gate: its frame of ochre on both faces; light under its lintel, all the way through.
    with great(k):
        for g in (-1, 1) if not k.far else ():
            o = g * (y(8) + thick / 2)
            for x in (-14, 14):
                k.box(x - 2, x + 2, *sorted((o - g, o + g * 2)), 68, 128, SHELL)
            k.box(-16, 16, *sorted((o - g, o + g * 2)), 125, 130, SHELL)
    if not k.far:
        for x in (-9, 9):
            glow(k, (x, -120, 124.5), (x, 120, 124.5), 1.2)
    # The great light: a seam in the slot on either side of the highest plate.
    for g in (-1, 1):
        o = y(4) + g * pitch / 2
        z1 = 592 if g > 0 else 548
        for q in ((-1, 1) if not k.far else (g,)):
            glow(k, (q * (env(90) - 14), o, 90), (q * (env(z1) - 4), o, z1 - 6), 1.2)
    with great(k):
        if k.far:
            k.mast(0, 0, 655, 3.2, 44)
        else:
            pylon(k, 0, 0, 663, 699, 8, 1.3, 5, SHELL)


def large6(k, p, s):
    """The trivet: three long ridges of plate run in from the ends of three streets and climb by steps to one six-sided
    keep where they meet; in the three angles between them, low down, the tanks and yards."""
    r = random.Random(s * 31 + 5)
    ends = [(156 * math.cos(a) - g * 47 * math.sin(a), 156 * math.sin(a) + g * 47 * math.cos(a)) for a in (PI / 2, PI * 7 / 6, PI * 11 / 6) for g in (-1, 1)]
    rooted(k, facet(ends, 6)[0] if not k.far else ends, 68, 380)
    # Of a ridge: its plates, from y to y, how high to the crest, what of.
    ridge = ((-8, 8, 1.0, STONE), (-26, -10.5, .80, PLATES), (10.5, 26, .72, PLATES), (-44, -28.5, .50, STONE), (28.5, 44, .42, STONE))
    crest = ((156, 104), (128, 142), (101, 184), (75, 228), (50, 268))
    for i in range(3):
        with k.at(turn=PI / 2 + i * TAU / 3):
            for j, (y0, y1, f, m) in enumerate(ridge):
                back = 0 if j == 0 else 14
                q = [(back, 60)]
                h = lambda z: lerp(74, z, f)
                if k.far:
                    if j > 1:
                        continue
                    y0, y1 = (y0, y1) if j == 0 else (-40, 37)
                    q += [(156, 60), (156, h(crest[0][1])), (50, h(crest[-1][1])), (back, h(crest[-1][1]))]
                else:
                    q.append((156, 60))
                    for (x, z), nxt in zip(crest, crest[1:] + ((back, 0),)):
                        q += [(x, q[-1][1] if x < 156 else 74), (x - 5 - 3 * f, h(z))]
                    q.append((back, h(crest[-1][1])))
                with great(k):
                    tole(k, q, y0, y1, m, None, (DECK, ROOF, ROOF, DECK, DECK)[j])
                    if k.far:
                        less(k, 2, -1)
                if k.far:
                    continue
                with laid(k):
                    say = dict(rows=(17, 25), step=19, mix=(OFFICES, YARD, YARD, YARD, YARD)[j], ledge=1.2, **TONE[m])
                    top = h(crest[-1][1])
                    f_in = {0: 0, 1: .5, 2: .42, 3: 0, 4: 0}[j]
                    # Its outer flat, where it stands over the next.
                    faces = ((-1, y0),) if j in (1, 3) else ((1, y1),) if j in (2, 4) else ((-1, y0), (1, y1))
                    for g, lie in faces:
                        z0 = 76 if j > 2 else (lerp(74, crest[-1][1], f_in) + 2 if j else lerp(74, crest[-1][1], (.80, .72)[g > 0]) + 2)
                        if top - z0 > 10:
                            flat(k, q, lie, g, z0, top - 2, r, 44, **say)
                    steps = list(zip(q[2:-1:2], q[3:-1:2]))
                    for u, ((x0, z0), (x1, z1)) in enumerate(steps):
                        if z1 - z0 > 9:
                            skin(k, (x0, y0, z0), (x0, y1, z0), (x1, y1, z1 - 1), (x1, y0, z1 - 1), r, rows=(13, 17), step=16, mix=OFFICES if j == 0 else YARD, ledge=1.0, **TONE[m])
                        k.bar((x1 + .3, y0 - .3, z1 - .8), (x1 + .3, y1 + .3, z1 - .8), 1.0, 2.0, SHELL if j in (0, 3, 4) else TRIM)
                        if u + 1 < len(steps):
                            sheds(k, (steps[u + 1][0][0] + 2, x1 - 2, y0 + 2, y1 - 2), z1, r, 2, (4, 8), (MACHINE, STONE, BANDS, PIERS))
            # The slot on one side of the crest plate: one line of light from the street to the keep.
            glow(k, (148, 9.2, 86), (52, 9.2, 224), 1.2)
            with laid(k):
                if k.near:
                    k.box(156, 157.2, -4, 4, 74, 84, LAMP)
                    for y in (-6, 5):
                        k.box(155.6, 158.4, y, y + 1.4, 70, 88, SHELL)
                    k.box(155.6, 158.6, -6, 6.4, 86, 89, SHELL)
        # The angle after it: tanks on a deck, the pipes that join them.
        with k.at(turn=PI / 2 + (i + .5) * TAU / 3):
            for x, y, q, t in ((82, -20, 15, 30), (84, 17, 12, 42), (60, 2, 11, 58)):
                with great(k):
                    if k.far and q != 12:
                        continue
                    k.lathe([(q, 66), (q, 68 + t), (q * .7, 72 + t)][:k.by(3, 3, 2)], k.by(14, 8, 4), [STONE if i % 2 else PLATES, SHELL if q == 12 else TRIM], (x, y), top=DECK)
                    less(k, -2)
                if k.near:
                    with laid(k):
                        for z in (74, 68 + t * .7):
                            k.hoop([(q - .1, z), (q + .8, z), (q + .8, z + .8), (q - .1, z + .8)], 14, TRIM, (x, y))
            mains(k, [(82, -20, 100), (82, -20, 106), (60, 2, 106), (60, 2, 130)], 1.3, SHELL)
    # The keep.
    six = lambda q: ring(0, 0, q, 6, 0)
    for j, (z0, z1, a, b) in enumerate(((60, 272, 52, 48), (271, 318, 38, 35.5), (317, 350, 25, 23)) if not k.far else ((60, 318, 50, 40),)):
        tier(k, six(a), z0, six(b), z1, (PLATES, STONE, PLATES)[j], r, (ROOF, DECK, ROOF)[j], SHELL, foot=(200, 272, 318)[j], rows=(13, 17), step=14, mix=OFFICES if j else YARD)
    with great(k):
        if k.far:
            k.lathe([(25, 317), (22, 350)], 4, PLATES, top=DECK, flags=(0,))
            k.mast(0, 0, 349, 2.4, 30)
        else:
            k.box(-10, 10, -8, 8, 349.8, 357, BANDS, ROOF)
            pylon(k, 0, 0, 356.8, 379, 6, 1.2, 4, SHELL)
    with laid(k):
        crane(k, 30, 0, 317.8, 16, 26, .5, r, SHELL)


def large7(k, p, s):
    """The stem: a wedge like the bow of a hull nine hundred metres high, set across four blocks; its two flanks close on one
    ochre edge that leans back as it climbs, and behind it the city goes up in four broad steps between plates."""
    r = random.Random(s * 37 + 2)

    def bow(z):
        """Its outline at a height: the point, the shoulders, the back."""
        t = (z - 60) / 790
        tip, xs, xb, w = lerp(138.5, 40, t), lerp(24, 10, t), lerp(-34, -10, t), lerp(114, 13, t ** .86)
        return [(tip, 0), (xs, w), (xb, w), (xb, -w), (xs, -w)]
    foot = [(139, -8), (139, 8), (30, 118), (-138, 118), (-138, -118), (30, -118)]
    rooted(k, facet(foot, 6)[0] if not k.far else foot, 70, 900)
    zs = (60, 210, 356, 492, 612, 716, 798, 850) if not k.far else (60, 440, 850)
    for j, (z0, z1) in enumerate(zip(zs, zs[1:])):
        # (Pale from the crust to the third strake, dark, and pale at the head.)
        m = STONE if j % 3 != 2 else PLATES
        tier(k, bow(z0), z0, bow(z1), z1, m, r, DECK, SHELL if j % 3 == 1 else TRIM, skip=(2,), high=3.0, rows=(25, 33, 42) if j < 4 else (17, 25), step=26 if j < 4 else 16, mix=(QUIET, HULLS, QUIET, YARD, QUIET, YARD, OFFICES)[j], ledge=1.2)
        if k.near:
            with laid(k):
                # Frames on the flanks, as if the plates were stretched on them.
                lo, hi = bow(max(z0, 74)), bow(z1)
                for a, b in ((0, 1), (4, 0)):
                    for t in (.25, .5, .75):
                        u, v = [(lerp(o[a][0], o[b][0], t), lerp(o[a][1], o[b][1], t)) for o in (lo, hi)]
                        k.bar((*u, max(z0, 74)), (*v, z1), 2.6, 2.6, TRIM)
    # The edge itself, and beside it on each flank one long line of light.
    with great(k):
        e = lambda z: bow(z)[0][0]
        k.bar((e(66) - 2.5, 0, 66), (e(850) - 2.5, 0, 858), k.by(7, 7, 9), k.by(7, 7, 9), SHELL)
    for g in (-1, 1):
        a, b = [bow(z) for z in (90, 780)]
        q = lambda o, t: (lerp(o[0][0], o[1][0], t) + .3, g * (lerp(o[0][1], o[1][1], t) + .5))
        glow(k, (*q(a, .13), 90), (*q(b, .22), 780), 1.5)
    # The stern: steps, each narrower and further forward, and plates on edge that stand out of them.
    steps = ((-137, -92, 112, 206, PLATES), (-94, -58, 97, 344, STONE), (-60, -30, 78, 482, PLATES), (-32, 0, 55, 610, STONE))
    for j, (x0, x1, w, z1, m) in enumerate(steps):
        lo, hi = rect(x0, x1 + 14, -w, w), rect(x0 + 5, x1 + 14, -w * .95, w * .95)
        tier(k, lo, 60, hi, z1, m, r, (DECK, ROOF, DECK, ROOF)[j], SHELL if j % 2 == 0 else TRIM, skip=(1,), foot=max(74, steps[j - 1][3] + 2) if j else 74, high=2.6, rows=(21, 29), step=21, mix=(YARD, OFFICES, YARD, OFFICES)[j], ledge=1.3)
        if j < 3 and not k.far:
            with laid(k):
                w1 = steps[j + 1][2]
                for g in (-1, 1):
                    freight(k, (x0 + 8, x1 - 2, *sorted((g * w * .92, g * w * .62))), z1, r, 3)
                    sheds(k, (x0 + 8, x1 - 4, *sorted((g * w1 * .5, g * 14))), z1, r, 3, (6, 14), (MACHINE, STONE, PIERS))
                if j == 1:
                    crane(k, -78, 60, z1, 34, 34, 2.4, r, SHELL)
    if not k.far:
        # Two plates on edge that climb the whole stern, from the crust to the back of the stem.
        for y, m in ((-30, STONE), (30, PLATES)):
            q = [(-138.4, 60), (0, 60), (0, 700), (-6, 700), (-26, 632), (-31, 520), (-54, 500), (-61, 382), (-86, 362), (-94, 244), (-124, 226)]
            with great(k):
                tole(k, q, y - 4, y + 4, m, SHELL if y > 0 else None, DECK)
            if k.near:
                with laid(k):
                    for g in (-1, 1):
                        for z0, z1 in ((208, 244), (346, 384), (484, 522), (612, 690)):
                            flat(k, q, y + 4 * g, g, z0, z1, r, rows=(17, 21), step=16, mix=QUIET, ledge=.9, **TONE[m])
    with great(k):
        if k.far:
            k.mast(10, 0, 849, 4, 50)
        else:
            k.box(-6, 26, -9, 9, 849.8, 860, BANDS, ROOF)
            k.box(-7, 27, -10, 10, 859.8, 862, SHELL, DECK)
            pylon(k, 8, 0, 861.8, 899, 9, 1.4, 6, SHELL)


def large8(k, p, s):
    """The hillside: thirteen sheaves of plate stand round the half of a circle, low at its two horns and as high as a tower
    at its back, blades between them on the outside; what they enclose is built up solid, five straight terraces of halls."""
    r = random.Random(s * 41 + 9)
    tops = (142, 188, 250, 326, 408, 474, 520, 456, 378, 300, 230, 176, 134)
    n, cy, da = len(tops), 14.0, math.radians(15.6)
    rooted(k, facet(rect(-149, 149, -140, 122), 30)[0] if not k.far else rect(-146, 146, -138, 118), 68, 540)
    h = math.tan(da / 2)
    # The terraces: from the back to the front, y from and to, half how wide at either, how high.
    halls = ((-88, -54, 36, 78, 368), (-54, -20, 78, 92, 278), (-20, 14, 92, 92, 204), (14, 48, 86, 86, 146), (48, 82, 70, 70, 102))
    with k.at(0, cy):
        for i, t in enumerate(tops):
            m = (STONE, PLATES)[i % 2]
            a = -PI / 2 + (i - (n - 1) / 2) * da
            with k.at(turn=a):
                o = lambda x0, x1, e=1.0: [(x0, -x0 * h * e), (x1, -x1 * h * e), (x1, x1 * h * e), (x0, x0 * h * e)]
                # The wall and the back; as high as `fill`, the terraces hide the inside of the wall.
                y = 100 * math.sin(a)
                fill = next((z for _, y1, _, _, z in halls if y < y1), 74)
                parts = (None, (102, 129, t, .97), (126, 147.4, lerp(68, t, .62), .96))
                for j, (x0, x1, z, e) in list(enumerate(parts))[1:]:
                    if k.far and j == 2 and i in (0, 1, 11, 12):
                        continue
                    x1t = x1 - (5 if j else 0) - (6 if j == 1 and t > 300 else 0)
                    with great(k):
                        k.loft([(o(x0, x1), 60), (o(x0 + (3 if j == 1 else 0), x1t, e), z)], m, (ROOF, DECK, ROOF)[j] if i % 3 else (DECK, STONE, DECK)[j], TRIM)
                        less(k, *((-2, 0, 2, 3) if k.far and j == 2 else (-2,)))
                    if k.far:
                        continue
                    with laid(k):
                        lo, hi = o(x0, x1), o(x0 + (3 if j == 1 else 0), x1t, e)
                        f = lambda q, z_: (lerp(lo[q][0], hi[q][0], (z_ - 60) / (z - 60)), lerp(lo[q][1], hi[q][1], (z_ - 60) / (z - 60)), z_)
                        say = dict(rows=(17, 25), step=15, ledge=1.1, mix=(OFFICES, YARD, QUIET)[(i + j) % 3], **TONE[m])
                        low = 74 if j == 2 else parts[2][2] + 2
                        if z - low > 12:
                            skin(k, f(1, low), f(2, low), f(2, z - 2), f(1, z - 2), r, **say)
                        if j != 2:
                            low = fill + 2
                            if z - low > 12:
                                skin(k, f(3, low), f(0, low), f(0, z - 2), f(3, z - 2), r, **say)
                        rim(k, hi, z, 1.8, SHELL if j == 1 or i % 2 else TRIM, .5)
                        if j == 1:
                            # Its cheeks, where they rise over the next one's.
                            for q0, q1, g in ((0, 1, i - 1), (2, 3, i + 1)):
                                low = tops[g] + 2 if 0 <= g < n else 74
                                if t - low > 16:
                                    skin(k, f(q0, low), f(q1, low), f(q1, t - 2), f(q0, t - 2), r, **{**say, "mix": QUIET})
                            w = hi[1][0] * h * .7
                            k.box(110, hi[1][0] - 2, -w, w, z - .1, z + 6, BANDS if i % 2 == 0 else MACHINE, ROOF)
                        elif j == 2 and k.near:
                            stand(k, 131, 141, -10, 4, z, z + 7, (MACHINE, STONE)[i % 2], ROOF)
            if i + 1 < n:
                # Between two of them: a blade on the back, a seam of light in the hollow.
                low = min(t, tops[i + 1])
                with k.at(turn=a + da / 2):
                    z = lerp(68, low, .86)
                    if not k.far:
                        with great(k):
                            tole(k, [(118, 60), (149.5, 60), (149.5, 78), (143, lerp(68, z, .72)), (130, z), (118, z)], -1.7, 1.7, TRIM, SHELL if i % 2 else STONE)
                    if i in ((2, 4, 5, 6, 7, 9) if not k.far else (4, 7)):
                        glow(k, (103.6, 0, fill + 6), (105.4, 0, low - 8), 1.1)
    with k.at(0, cy):
        for j, (y0, y1, w0, w1, z1) in enumerate(halls):
            m = (PLATES, STONE)[j % 2]
            lo = [(-w0, y0), (w0, y0), (w1, y1), (-w1, y1)]
            hi = [(-w0, y0), (w0, y0), (w1 - 1, y1 - 2.5), (-w1 + 1, y1 - 2.5)]
            z0 = halls[j + 1][4] + 1.5 if j < 4 else 74
            if k.far:
                with great(k):
                    k.loft([(lo, 60), (hi, z1)], m, (DECK, ROOF, STONE, DECK, ROOF)[j], TRIM)
                    less(k, -2)
                continue
            tier(k, lo, 60, hi, z1, m, r, (DECK, ROOF, STONE, DECK, ROOF)[j], SHELL if j % 2 == 0 else TRIM, skip=(0,) if j > 2 else (0, 1, 3), foot=z0, high=2.2, rows=(13, 17), step=15, mix=(OFFICES, YARD)[j % 2], ledge=1.3)
            with laid(k):
                w = min(w0, w1) - 6
                for g in (-1, 1):
                    sheds(k, (*sorted((g * 16, g * w)), y0 + 3, y1 - 12), z1, r, 3, (5, 11), (MACHINE, STONE, PIERS))
                    # Two raking rails climb them all.
                    if j < 4:
                        k.bar((g * 10, y1 - 4, z1 + .5), (g * 10, y1 + 26, halls[j + 1][4] + .5), 2.4, 2.4, SHELL)
                k.box(-7, 7, y0 + 8, y1 - 10, z1 - .1, z1 + 6, BANDS, ROOF)
    if not k.far:
        with laid(k):
            for x in (-128, 74):
                freight(k, (x, x + 52, 80, 102), 68, r, 3)
    with great(k):
        y = cy - 114
        if k.far:
            k.box(-2, 2, y - 2, y + 2, 519, 539, TRIM)
            less(k, 0, 1)
        else:
            pylon(k, 0, y, 525.8, 539, 5, 1.2, 3, SHELL)
