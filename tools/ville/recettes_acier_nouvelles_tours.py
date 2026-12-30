"""Style "acier": four towers more, by the usual words of recettes_acier.py: a tripod, a ladder, a porch, a folded screen."""
import math
import random
from kit import PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, lerp, rect, ring, soft
from recettes_neon import laid, less
from recettes_acier import FLOOD, HALL, ICE, WARM, at_z, bay, crown, gear, hull, kept, mass, mast_, pips, root, slot, storey, through


def tour20(k, p, s):
    """The tripod: three great columns at the corners of a triangle, that lean together and end at three heights; between them hangs a
    blind body with three sides, held off their feet by chevrons of steel as tall as houses, one over the other on every side."""
    r, t = random.Random(s * 157 + 20), 700.0
    tops, foot, head = (650, 575, 500), 63.0, 31.0
    turns = [PI / 2 + TAU * i / 3 for i in range(3)]
    far = lambda z: lerp(foot, head, z / 650)       # of a column from the middle
    thick = lambda z: lerp(17.5, 9.5, z / 650)      # half of it
    post = lambda i, z: (far(z) * math.cos(turns[i]), far(z) * math.sin(turns[i]))

    def body(z):
        """The hung mass: a triangle, its corners cut where the columns stand, its sides a step behind them."""
        out = []
        for a in turns:
            c, d, w, e = math.cos(a), math.sin(a), thick(z) * .55, far(z) - 4
            out += [(c * e + d * w, d * e - c * w), (c * e - d * w, d * e + c * w)]
        return out
    at, zs = mass(k, r, [(z, body(z)) for z in (0, 300, 530)], t, wide=(3.5, 9), step=.8, files=.10, wall=PLATES, mats=(None, None, STONE, PIERS), over=1.3, blind=(0, 2, 4))
    with laid(k):
        crown(k, body(530), 530, r, 8, 2.4, 6, FLOOD, n=9, masts=0, high=10)
        for i in range(3):
            c = lambda z: ring(*post(i, z), thick(z), 8, turns[i] + PI / 8)
            z1 = tops[i]
            z2 = z1 if k.far else z1 - 34
            mass(k, r, [(z, c(z)) for z in (0, z2)], None, wide=(3, 6), step=.6, files=.05, chan=.14, mats=(None, None, STONE), over=1.0)
            if not k.far:
                # (Its head planed off in one slant that looks outward.)
                x0, y0 = post(i, z2)
                u = [(x, y, z1 - 13 - 1.35 * ((x - x0) * math.cos(turns[i]) + (y - y0) * math.sin(turns[i]))) for x, y in c(z2)]
                with kept(k):
                    hull(k, [at_z(c(z2), z2 - .2), u], PIERS, ROOF, TRIM)
                    less(k, -2)
        # The chevrons: from two columns up to the middle of the side between them.
        for i in range(3):
            j = (i + 1) % 3
            a = turns[i] + PI / 3
            n = (math.cos(a), math.sin(a))
            for z0, z1 in ((104, 196), (214, 296), (312, 384), (398, 462)) if not k.far else ((104, 196), (312, 384)):
                if z1 > min(tops[i], tops[j]) - 40:
                    continue
                w, out = lerp(12, 8, z0 / 460), 4.0
                (ax, ay), (bx, by) = post(i, z1), post(j, z1)
                m = ((ax + bx) / 2 + n[0] * out, (ay + by) / 2 + n[1] * out, z1)
                for q in (i, j):
                    x, y = post(q, z0)
                    with kept(k):
                        k.bar((x + n[0] * out, y + n[1] * out, z0), m, w * .8, w, STONE)
                        less(k, 0, 1)
                if k.near:
                    k.box(m[0] - w * .55, m[0] + w * .55, m[1] - w * .55, m[1] + w * .55, z1 - w * .8, z1 + w * .7, TRIM)
        # One slot of white up the outer side of the highest column.
        c = through([(0, ring(*post(0, 0), thick(0), 8, turns[0] + PI / 8)), (616, ring(*post(0, 616), thick(616), 8, turns[0] + PI / 8))])
        slot(k, c, (0, 616), 7, .5, 250, 590, 1.3, ICE)
        mast_(k, *post(0, 650), 632, 66, r, 3)
        root(k, ring(0, 0, 86, 6, 0), r, 95)
        if k.far:
            return
        for j in (1, 3, 5):
            pips(k, at, j, .1, .9, 110, 510, r, 34)
            storey(k, at, j, .1, .9, (304, 206, 470)[j // 2], 3.4, HALL + j)


def tour21(k, p, s):
    """The ladder: two slender uprights that lean together from the deck to one head, and between them, rung over rung, eight houses of
    plant with the sky between; the braces that hold it all cross in every gap."""
    r, t = random.Random(s * 163 + 21), 980.0
    L = lambda z: (lerp(-54, -13.5, z / 912), lerp(-27, -2, z / 912), lerp(25, 10, z / 912))
    R = lambda z: (lerp(27, 2, z / 912), lerp(54, 13.5, z / 912), lerp(21, 9, z / 912))
    left = [(z, rect(a, b, -d, d)) for z in (0, 912) for a, b, d in (L(z),)]
    right = [(z, rect(a, b, -d, d)) for z in (0, 800) for a, b, d in (R(z),)]
    at, zs = mass(k, r, left, t, wide=(3, 7), step=.7, files=.08, mats=(None, None, STONE, PLATES), over=1.5)
    # Rungs: from, to; ever thinner and closer.
    rungs = [(118, 160), (226, 262), (322, 354), (408, 436), (486, 510), (556, 578), (622, 642), (684, 706)]
    with laid(k):
        bt, bz = mass(k, r, right, wide=(3, 7), step=.7, files=.08, wall=PLATES, mats=(None, None, STONE, PIERS), over=1.4)
        crown(k, at(912), 912, r, 22, 1.5, 4, FLOOD, .7, (-1, 0), n=5, masts=1, high=8)
        crown(k, bt(800), 800, r, 16, 1.5, 4, None, -.6, (-1, 0), n=4, masts=1, high=8)
        mast_(k, -8, 0, 920, 58, r, 3)
        with kept(k):
            for i, (z0, z1) in enumerate(rungs):
                x0, x1, d = L(z0)[1] - 2.5, R(z0)[0] + 2.5, L(z1)[2] * .74
                k.box(x0, x1, -d, d, z0, z1, (PLATES, SHELL, STONE, PLATES)[i % 4], ROOF)
                less(k, 3, 5)
        # The light: inside, down the edge of the higher upright, seen through every gap.
        slot(k, at, zs, 0, .86, 130, 760, 1.0, ICE)
        root(k, soft(0, 0, 118, 92, 14, 1), r, 95)
        if k.far:
            return
        for i, (z0, z1) in enumerate(rungs):
            x0, x1, d = L(z0)[1] + 1, R(z0)[0] - 1, L(z1)[2] * .74
            for e in (-1, 1):
                a, b = ((x0, -d), (x1, -d)) if e < 0 else ((x1, d), (x0, d))
                if i % 3 == (0 if e < 0 else 1):
                    bay(k, a, b, z0 + 6, 5, r, HALL + i % 6, .4)
                if i + 1 < len(rungs) and k.near:
                    z2 = rungs[i + 1][0]
                    X0, X1, D = L(z2)[1], R(z2)[0], d * .9
                    for p0, p1 in (((x0 - 2, e * D, z1 - 1), (X1 + 2, e * D, z2 + 1)), ((x1 + 2, e * (D - 1.4), z1 - 1), (X0 - 2, e * (D - 1.4), z2 + 1))):
                        k.bar(p0, p1, 1.3, 1.3, TRIM)
                        less(k, 0, 1)
            if k.near:
                for e in (-1, 1):
                    k.box(x0 - 1, x1 + 1, e * d - .8, e * d + .8, z1 - 1.6, z1 + 1.0, TRIM)
                gear(k, rect(x0, x1, -d + 1.4, d - 1.4), z1, r, 5, (1.2, 4), 0, 8, 1 if i % 3 == 2 else 0)
        for j in (0, 2, 3):
            pips(k, at, j, .1, .75, 110, 800, r, 30)
        for j in (0, 1, 2):
            pips(k, bt, j, .1, .9, 110, 740, r, 24)


def tour22(k, p, s):
    """The porch: a tall blind slab, and against it a broad block that stands on six square pillars, as high over the decks as a
    house of thirty storeys, with open air and square corners all round; a lesser block on that one, so that all goes up by steps."""
    r, t = random.Random(s * 173 + 22), 420.0
    core = [(z, rect(-lerp(60, 54, z / 372), -lerp(20, 27, z / 372), -lerp(43, 31, z / 372), lerp(43, 31, z / 372))) for z in (0, 372)]
    at, zs = mass(k, r, core, t, wide=(3, 7.5), step=.8, files=.08, mats=(None, None, STONE, PLATES), over=1.5)
    low, mid, top = 194, 288, 334         # the ceiling of the porch, the two roofs
    A = [(z, rect(-24, e, -g, g)) for z, e, g in ((low, 58, 45), (mid, 55.5, 42.5))]
    B = [(z, rect(-24, e, -g, g)) for z, e, g in ((mid - 1, 22, 36), (top, 20.5, 34.5))]
    with laid(k):
        crown(k, at(372), 372, r, 13, 1.8, 5, FLOOD, .32, (0, 1), n=6, masts=1, high=8)
        a, az = mass(k, r, A, wide=(4, 9), step=.8, files=.08, wall=PLATES, mats=(None, None, STONE, PIERS), over=1.4)
        crown(k, a(mid), mid, r, 4.5, 1.4, 3, None, n=16, masts=1, high=12)
        b, bz = mass(k, r, B, wide=(3, 7), step=.7, files=.08, mats=(None, None, STONE, PLATES), over=1.3)
        crown(k, b(top), top, r, 5, 1.4, 3.4, None, n=8, masts=1, high=10)
        with kept(k):
            # What it stands on: a deck of beams, and six pillars.
            k.box(-24, 58.8, -45.8, 45.8, low - 7, low + .5, STONE)
            for x in (49, 11):
                for y in (-37, 0, 37):
                    if k.far and y == 0:
                        continue
                    k.box(x - 6.5, x + 6.5, y - 6.5, y + 6.5, k.by(88, 88, 0), low - 6.5, PIERS)
                    less(k, 0, 5)
        slot(k, at, zs, 0, .5, 120, 350, 1.2, FLOOD)
        mast_(k, -42, 20, 378, 36, r, 3)
        root(k, soft(0, 0, 130, 108, 14, 1), r, 95)
        if k.far:
            return
        # In the porch: a hall behind the pillars, lit low down, its ceiling ribbed, plant between their feet.
        bay(k, (-20.6, -26), (-20.6, 26), 96, 9, r, HALL + 2, 1.6)
        gear(k, rect(-14, 60, -46, 46), 95, r, k.by(9, 3, 0), (1.2, 4), 0, 8, 0)
        for x in (49, 11):
            for y in (-37, 0, 37):
                for e in (-1, 1) if k.near else ():
                    # Each pillar with a plate on two of its sides, and a shoe.
                    k.box(x - 4.2, x + 4.2, y + e * 6.5 - .5, y + e * 6.5 + .5, 99, low - 12, STONE)
                if k.near:
                    k.box(x - 7.6, x + 7.6, y - 7.6, y + 7.6, 94, 98.5, TRIM)
                    less(k, 0)
                    k.box(x - 7.3, x + 7.3, y - 7.3, y + 7.3, low - 11, low - 6.8, TRIM)
        for j in (0, 1, 2):
            pips(k, a, j, .06, .94, low + 6, mid - 8, r, 26)
            storey(k, a, j, .08, .92, low + 30, 3.2, HALL + j) if j == 1 else None
        for j in (0, 2, 3):
            pips(k, at, j, .1, .9, 110, 350, r, 24)


def tour23(k, p, s):
    """The folding screen: one sheet of steel as thick as a house, folded five times and stood on its edge, each leaf higher than the
    last and planed off in a slope that climbs to the next; the highest carries a sunk head with a low light in it, and a thread of white stands in the deepest fold."""
    r, t = random.Random(s * 167 + 23), 480.0
    P = [(-61, -26), (-42, 33), (-17, -30), (9, 34), (34, -26), (56, 26)]
    tops = [180, 246, 306, 360, 424]

    def leaf(i, z, over=3.0):
        """A leaf at a height: it draws in to the middle and grows thinner."""
        q = 1 - .20 * z / 424
        (ax, ay), (bx, by) = P[i], P[i + 1]
        l = math.dist(P[i], P[i + 1])
        ux, uy = (bx - ax) / l, (by - ay) / l
        w = lerp(9.5, 7.0, z / 424) + .13 * i
        a, b = (ax * q - ux * over, ay * q - uy * over), (bx * q + ux * over, by * q + uy * over)
        return [(a[0] + uy * w, a[1] - ux * w), (b[0] + uy * w, b[1] - ux * w), (b[0] - uy * w, b[1] + ux * w), (a[0] - uy * w, a[1] + ux * w)]
    made = []
    for i in (4, 0, 1, 2, 3):
        A = [(z, leaf(i, z, 3 + .37 * i)) for z in (0, tops[i])]
        args = dict(wide=(3, 7), step=.7, files=.08, wall=(PIERS, PLATES)[i % 2], mats=(None, None, STONE, PLATES), over=1.5)
        if i == 4:
            at, zs = mass(k, r, A, t, **args)
        with laid(k):
            if i < 4:
                at, zs = mass(k, r, A, **args)
            made.append((i, at, zs))
            if i == 4:
                crown(k, at(tops[i]), tops[i], r, 9, 1.6, 7.6, WARM, n=6, masts=1, high=10)
                continue
            # (The head of the others planed off in one slope, that climbs towards the next.)
            (ax, ay), (bx, by), o = P[i], P[i + 1], at(tops[i])
            l = math.dist(P[i], P[i + 1])
            u = [((bx - ax) * x + (by - ay) * y) / l for x, y in o]
            with kept(k):
                hull(k, [at_z(o, tops[i] - .2), [(*c, tops[i] + 2 + .42 * (d - min(u))) for c, d in zip(o, u)]], (PIERS, PLATES)[i % 2], ROOF, TRIM)
                less(k, -2)
    with laid(k):
        # The thread of light, where the third leaf meets the fourth.
        at, zs = next((a, z) for i, a, z in made if i == 3)
        slot(k, at, zs, 2, .80, 150, 330, 1.3, FLOOD)
        mast_(k, 38, 6, 428, 50, r, 3)
        root(k, soft(0, 0, 142, 104, 20, 1), r, 92)
        if k.far:
            return
        for i, at, zs in made:
            pips(k, at, 0, .15, .85, 104, tops[i] - 12, r, 26)
            pips(k, at, 2, .15, .85, 104, tops[i] - 12, r, 26)
            if i in (1, 4):
                storey(k, at, 0, .2, .8, tops[i] - 46, 3.4, HALL + i)
