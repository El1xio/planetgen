"""Style "acier": twelve blocks more, each another way of working the same endless deck. See recettes_acier.py."""
import math
import random
from kit import BANDS, HULL, MACHINE, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, grown, lerp, rect, ring, soft
from mathutils import Matrix, Vector
from recettes_neon import TUBE, laid, less, stand, tube
from recettes_verre import dish, hem, line, lit, raw, rod, sheet, strip
from recettes_acier import AMBER, FLOOD, GREEN, ICE, TEAL, WARM, at_z, bay, beacon, blind_, chimney, crown, deckmass, gear, glare, ground, hull, machined, mass, mast_, portal, ramp, ribs, trench, well


def bloc1(k, p, s):
    """A trench goes across from corner to corner, seven metres wide, a white line burning in it; the decks on either side are
    cut along it, one a storey over the other."""
    r, z = random.Random(s * 3 + 11), 40
    ground(k, r, 90, z)
    with laid(k):
        a = [(-46, -52), (52, -52), (52, 10), (44, 10)]
        b = [(-52, -46), (-52, 52), (52, 52), (52, 20), (38, 20)][::-1]
        deckmass(k, a, z, 62, r, 1.4, lip=.8, grain=0)
        deckmass(k, b, z, 70, r, 1.4, lip=.8, grain=0)
        machined(k, (-44, 51, -51, 9), 62, r, 1.0, o=a)
        machined(k, (-51, 51, -44, 51), 70, r, 1.1, o=b)
        pts = [(-49, -49, z + 1.2), (41, 15, z + 1.2), (52, 15, z + 1.2)]
        line(k, pts, k.by(.45, .6, .9), FLOOD)
        blind_(k, (-32, -4, 14, 40), 71.5, 88, r, tilt=1.2, wall=STONE)
        chimney(k, 44, 46, 71, 2.2, 14, r)
        mast_(k, 46, -46, 62, 22, r)
        if k.far:
            return
        for f in (.12, .3, .52, .74, .9):
            # Beams from edge to edge.
            c = Vector((-49, -49)).lerp(Vector((41, 15)), f)
            n = Vector((-.58, .815)) * 6
            k.bar((*(c - n), 58 - 9 * (f % .3)), (*(c + n), 58 - 9 * (f % .3)), 1.4, 1.2, TRIM)
        k.bar((14, -14, 62.4), (2, 3, 70.4), 5, .8, TRIM, ROOF)
        glare(k, 3, -12, 62, .6, 3.4, 1.8, FLOOD, 7)
        chimney(k, 38, 46, 71, 2.2, 11, r)
        gear(k, rect(-30, 26, -50, -44), 62, r, 6, (1.5, 4), 1, 10, 1)


def bloc2(k, p, s):
    """The yard: a wide deck with nothing on it but rails and painted numbers, a gantry that rolls along them; on its long
    side a blind store as long as the block, doors open and light within."""
    r, z = random.Random(s * 5 + 21), 44
    ground(k, r, 90, z)
    with laid(k):
        deckmass(k, (-52, 52, -52, 18), z, 58, r, 1.0, grain=0)
        blind_(k, (-52, 34, 25, 52), z, 84, r, files=.06, bevel=3)
        deckmass(k, (38, 52, 25, 52), z, 66, r, grain=.7)
        trench(k, (-52, 21.5), (52, 21.5), 6, z, 58, r, ICE)
        for i, x in enumerate((-46, -26, -6, 14, 34)):
            bay(k, (x + 13, 24.4), (x, 24.4), 58, 8, r, i % 4, .3) if x < 30 else None
        portal(k, (-10, -46), (-10, 13), 11, 58.5, 17, r)
        portal(k, (30, -46), (30, 13), 9, 58.5, 13, r, False)
        mast_(k, 48, -48, 58, 26, r)
        if k.far:
            return
        for y in (-46, 13):
            for e in (-1.4, 1.4):
                stand(k, -50, 50, y + e - .2, y + e + .2, 58, 58.45, TRIM)
        for i in range(k.by(9, 4, 0)):
            # Flush plates, long seams between.
            y = -42 + 5.8 * i
            stand(k, -50, r.uniform(-30, -16), y, y + 5.2, 58, 58.2 + .05 * (i % 3), PLATES, ROOF)
            stand(k, r.uniform(-2, 18), 50, y, y + 5.2, 58, 58.22 + .05 * (i % 2), STONE, ROOF)
        for x, y, w, d, h in ((-40, -30, 12, 4, 5), (-40, -24.5, 12, 4, 2.6), (-24, -34, 4, 12, 5), (12, -28, 12, 4, 7.6), (12, -22, 9, 4, 2.6), (40, -36, 4, 12, 5), (45, -36, 4, 12, 2.6), (14, 2, 12, 4, 2.6), (-42, 4, 10, 4, 5)):
            stand(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, 58.2, 58.2 + h, r.choice((HULL, PLATES, MACHINE, SHELL)), TRIM)
        sheet(k, (-24, -14, 58.6), (18, 0, 0), (0, .5, 0), TUBE, WARM, (1, 1))
        for i in range(2):
            glare(k, -48 + 96 * i, 14, 58, (2.4, -2.4)[i], 4, 2, FLOOD, 13)


def bloc3(k, p, s):
    """The comb: nine long bars side by side, like what cools an engine, narrow slots between them a dozen storeys deep; across
    them two heavy straps."""
    r, z = random.Random(s * 7 + 31), 32
    ground(k, r, 90, z)
    with laid(k):
        n = k.by(9, 9, 5)
        for i in range(n):
            x0 = lerp(-52, 52, i / n)
            w = 104 / n * .66
            h = 66 + 5 * math.sin(i * 1.9) + (5 if i % 4 == 1 else 0)
            y0, y1 = -52 + (i * 7 % 5) * 1.6, 52 - (i * 5 % 4) * 2
            hull(k, [at_z(rect(x0, x0 + w, y0, y1), z), at_z(rect(x0, x0 + w, y0, y1), h - 2.2), at_z(rect(x0 + 1.6, x0 + w - 1.6, y0 + 3, y1 - 3), h)], [(PLATES, STONE, PIERS)[i % 3], STONE], ROOF, TRIM)
            less(k, -2)
            if k.near:
                machined(k, (x0 + 1.9, x0 + w - 1.9, y0 + 4, y1 - 4), h, r, .55, .3, 1.0, False)
                stand(k, x0 - .5, x0 + .6, y0 + 6, y1 - 6, h - 16, h - 14.6, TRIM)
            if i < n - 1 and (i % 3 != 2 or k.far):
                g = x0 + w + 104 / n * .17
                sheet(k, (g - .5, -51, z + .5), (1.0, 0, 0), (0, 102, 0), TUBE, (ICE, FLOOD, TEAL)[i % 3], (1, 1))
        for y, h, w in ((-24, 74, 8), (22, 79, 11)):
            deckmass(k, (-50, 50, y - w / 2, y + w / 2), h - 8, h, r, 1.6, grain=.7, wall=PIERS)
        blind_(k, (18, 44, 14, 32), 78, 87.6, r, tilt=1)
        mast_(k, -46, 22, 79, 9, r)
        if k.far:
            return
        for i in range(3):
            chimney(k, -40 + 8 * i, 22, 79, 1.7, 9, r)
        glare(k, 40, -24, 74, 2.8, 3, 1.4, FLOOD, 1.6)


def bloc4(k, p, s):
    """The well: four slopes go round a square shaft and down it, one after the other, each with its line of light; a house of
    plates leans over the hole."""
    r, z = random.Random(s * 11 + 41), 24
    ground(k, r, 100, z)
    with laid(k):
        deckmass(k, (-52, -26, -52, 52), z, 68, r, long=False)
        deckmass(k, (26, 52, -52, 52), z, 64, r, long=False, sunk=True)
        deckmass(k, (-26, 26, 27, 52), z, 66, r)
        deckmass(k, (-26, 26, -52, -27), z, 61, r)
        well(k, (-14, 14, -13, 13), z + .5)
        a = [(-22, -23.4), (22.4, -22), (22, 23.4), (-22.4, 22)]
        for i in range(k.by(5, 4, 2)):
            h0 = 61 - 7.2 * i
            p0, p1 = a[i % 4], a[(i + 1) % 4]
            ramp(k, (*p0, h0), (*p1, h0 - 7.2), 6.4, which=(AMBER, ICE)[i % 2])
        mass(k, r, [(66, rect(-24, 18, 31, 50)), (84, rect(-22, 14, 30, 48)), (97, rect(-20, 8, 34, 46))], wide=(3, 7), step=.6, files=.2, wall=PIERS, mats=(None, STONE), over=1.3, low=67)
        crown(k, rect(-20, 8, 34, 46), 97, r, 2.4, 1.0, 2, FLOOD, n=4, masts=0)
        mast_(k, 46, -46, 64, 22, r)
        chimney(k, -47, 47, 68.5, 2.2, 15, r)
        if k.far:
            return
        strip(k, [(18.4, 30.6, 67), (14.6, 29.8, 84), (8.6, 33.8, 97)], (.5, -.8, 0), .6, AMBER)
        chimney(k, -40, 47, 68.5, 2.2, 11, r)
        portal(k, (-31, -8), (31, -8), 6, 69, 7, r)
        glare(k, -24, -30, 61, 2.2, 3, 1.6, FLOOD, 6)


def bloc5(k, p, s):
    """A stair for giants: six thin plates, each smaller and further to one corner, a dark joint under every one; on the last a
    slab stands on edge with a slot of light through it."""
    r, z = random.Random(s * 13 + 51), 50
    ground(k, r, 100, z)
    with laid(k):
        for i in range(6):
            q = (-52 + 6.5 * i, 52 - 9.5 * i, -52 + 9.0 * i, 52 - 4.5 * i)
            h = z + 4.6 * (i + 1)
            c = [(q[0], q[2]), (q[1] - 8, q[2]), (q[1], q[2] + 8), (q[1], q[3]), (q[0], q[3])]
            if k.far:
                hull(k, [at_z(rect(*q), h - 4.6), at_z(rect(*q), h)], STONE, ROOF, TRIM)
                less(k, -2)
                continue
            hull(k, [at_z(grown(c, -1.6), h - 4.7), at_z(grown(c, -1.6), h - 2.8)], MACHINE)
            less(k, -1, -2)
            hull(k, [at_z(grown(c, .5), h - 2.9), at_z(grown(c, .5), h - .9), at_z(grown(c, -.8), h)], [PLATES, STONE], ROOF, TRIM)
            if i % 2 == 0:
                hem(k, grown(c, -1.3), h - 3.2, k.by(.10, .2, .3), (ICE, WARM, TEAL)[i // 2])
            if i < 5:
                machined(k, (q[0] + 9, q[1] - 10, q[2] + 1.2, q[2] + 8.2), h, r, .7, .3, 1.5)
                machined(k, (q[1] - 8.6, q[1] - 1.2, q[2] + 11, q[3] - 7), h, r, .7, .3, 1.5)
                machined(k, (q[0] + 1.0, q[0] + 5.8, q[2] + 2, q[3] - 8), h, r, .55, .4, 1.2)
            else:
                machined(k, (q[0] + 1, q[1] - 9, q[2] + 1, q[2] + 12), h, r, .7, .3, 1.5)
        for x0, x1 in ((-16, -9.4), (-6.6, 1)):
            mass(k, r, [(77, rect(x0, x1, 4, 28)), (97.4, rect(x0, x1, 7, 26))], wide=(3, 7), step=.5, files=.1, mats=(None, STONE), over=1.2, low=78, blind=(1, 3) if x0 < -10 else (3,))
            hull(k, [at_z(rect(x0 - .3, x1 + .3, 6.7, 26.3), 97.3), at_z(rect(x0 + .6, x1 - .6, 8, 25), 99.2)], STONE, TRIM, TRIM)
        k.box(-9.5, -6.5, 8, 25, 77, 95, TRIM)
        for a, b in (((-9.3, 7.9), (-6.7, 7.9)), ((-6.7, 25.1), (-9.3, 25.1))):
            with k.wall(a, b):
                sheet(k, (0, 79, 0), (2.6, 0, 0), (0, 14, 0), TUBE, FLOOD, (1, 1))
        mast_(k, -48, 46, 55, 28, r)
        if k.far:
            return
        glare(k, 40, -38, 55, .8, 3.4, 1.8, FLOOD, 7)
        for i in range(3):
            chimney(k, -47, -44 + 7 * i, 55, 1.8, 12, r)


def bloc6(k, p, s):
    """The lid: a round door forty metres across, twelve plates that close like the petals of an iris, a ring of light where
    they meet the deck; plant all round."""
    r, z = random.Random(s * 17 + 61), 46
    ground(k, r, 100, z)
    n = k.by(36, 24, 8)
    with laid(k):
        o = [(x, y) for x, y in soft(0, 0, 104, 104, 9, 1)]
        for i, (q, h) in enumerate((((-52, -34, -52, 52), 66), ((34, 52, -52, 52), 69), ((-34, 34, 34, 52), 72), ((-34, 34, -52, -34), 62))):
            deckmass(k, q, z, h, r, 1.0, grain=.8)
        k.box(-34, 34, -34, 34, z, 56, PLATES, ROOF)
        less(k, 0)
        # The door.
        k.lathe([(31, 55.9), (31, 60), (28.6, 61.4), (26.4, 61.4), (26.0, 58.2)], n, [PIERS, STONE, TRIM, TRIM], top=MACHINE, flags=(1,))
        hem(k, ring(0, 0, 25.2, n), 58.7, k.by(.3, .45, .8), ICE)
        m = k.by(12, 12, 6)
        for i in range(m):
            a0, a1 = TAU * i / m, TAU * (i + .94) / m
            c = [(24.4 * math.cos(a0), 24.4 * math.sin(a0)), (24.4 * math.cos(a1), 24.4 * math.sin(a1)), (3.2 * math.cos(a1 + .5), 3.2 * math.sin(a1 + .5)), (3.2 * math.cos(a0 + .5), 3.2 * math.sin(a0 + .5))]
            hull(k, [at_z(c, 58), [(x, y, 60.2 if j < 2 else 63.4) for j, (x, y) in enumerate(c)]], STONE if i % 3 else PLATES)
            less(k, -2)
            if k.near:
                b = [((c[0][e] * .5 + c[1][e] * .5) * .94, (c[2][e] + c[3][e]) * .7) for e in (0, 1)]
                k.bar((b[0][0], b[1][0], 60.6), (b[0][1], b[1][1], 63.2), 1.0, .9, TRIM)
                a = TAU * (i + .5) / m
                k.box(30 * math.cos(a) - 1.1, 30 * math.cos(a) + 1.1, 30 * math.sin(a) - 1.1, 30 * math.sin(a) + 1.1, 59.8, 63.2, MACHINE, TRIM)
        k.lathe([(4.4, 62.6), (4.0, 64.8), (2.2, 65.2)], k.by(12, 8, 5), TRIM, flags=(1,))
        if not k.far:
            sheet(k, (-1.4, -1.4, 65.35), (2.8, 0, 0), (0, 2.8, 0), TUBE, FLOOD, (1, 1))
        for x, y in ((-30, -30), (30, -30), (30, 30), (-30, 30)):
            stand(k, x - 3.4, x + 3.4, y - 3.4, y + 3.4, 56, 65, PLATES, ROOF)
        blind_(k, (36, 51, 14, 50), 70, 95, r, tilt=1.2)
        mast_(k, -46, -46, 66, 26, r)
        chimney(k, -44, 46, 66.5, 2.6, 17, r)
        if k.far:
            return
        chimney(k, -44, 38, 66.5, 2.6, 13, r)
        ramp(k, (0, -44, 62.4), (0, -29, 61.6), 7, which=WARM)
        glare(k, -36, 30, 66, -2.2, 3.4, 1.8, FLOOD, 5)


def bloc7(k, p, s):
    """Silos let into the deck: twelve round lids in rows, each on its ring, mains between them as thick as a man is tall; one
    lies open and lights the smoke."""
    r, z = random.Random(s * 19 + 71), 45
    ground(k, r, 85, z)
    with laid(k):
        deckmass(k, (-52, 52, -52, 30), z, 56, r, 1.2, grain=0)
        deckmass(k, (-52, 52, 36, 52), z, 66, r, .9, grain=.8)
        trench(k, (-52, 33), (52, 33), 6, z, 60, r, AMBER, pipes=3)
        n = k.by(18, 9, 5)
        for i in range(4):
            for j in range(3):
                x, y = -38 + 25.4 * i, -39 + 26 * j
                h = 59.6 + (i * 5 + j * 7) % 4 * 1.5
                if (i, j) == (2, 1):
                    k.lathe([(10.6, 55.9), (10.6, 59), (9.6, 60), (8.6, 60), (8.2, 56.4)], n, [PIERS, STONE, TRIM, MACHINE], (x, y), top=TRIM, flags=(1,))
                    well(k, (x - 5.4, x + 5.4, y - 5.4, y + 5.4), 56.9, FLOOD, 1.8)
                    if not k.far:
                        with k.at(x, y + 9.4, 60, 0):
                            k.bar((0, 0, .4), (0, 7, 13), 17, 1.6, STONE)
                    continue
                k.lathe([(10.6, 55.9), (10.6, h - 1.6), (9.4, h), (6.8, h), (6.2, h + 1.4), (1.6, h + 2.0)] if not k.far else [(10.6, 56), (10.4, h), (5, h + 1.6)], n, [(PIERS, PLATES, SHELL)[(i + j) % 3], STONE, ROOF, TRIM, STONE], (x, y), top=TRIM, flags=(1,))
                if k.near:
                    for q in range(6):
                        a = q * TAU / 6 + i
                        k.bar((x + 2 * math.cos(a), y + 2 * math.sin(a), h + 1.9), (x + 9 * math.cos(a), y + 9 * math.sin(a), h + .4), .5, .7, TRIM)
                    hem(k, ring(x, y, 10.8, 9), 57, .09, ICE) if (i + j) % 3 == 0 else None
        mast_(k, 46, 46, 66, 18, r)
        mast_(k, -48, 40, 66, 12, r)
        for i in range(k.by(3, 3, 1)):
            chimney(k, -28 + 9 * i, 44, 66, 2.4, 13 + 3 * (i % 2), r)
        blind_(k, (8, 38, 38, 51), 66, 78, r)
        if k.far:
            return
        for y in (-26, 0):
            for e in (-1.7, 1.7):
                rod(k, [(-50, y + e, 57.6), (50, y + e, 57.6)], 1.1, STONE, k.by(6, 4, 3))
            for i in range(k.by(9, 4, 0)):
                stand(k, -46 + 11.4 * i, -44.8 + 11.4 * i, y - 3.4, y + 3.4, 56, 59.1, TRIM)
        for x in (-25.3, .1, 25.5):
            stand(k, x - .7, x + .7, -50, 28, 56, 58.4, TRIM)
        glare(k, 47, 26, 56, 2.4, 3.4, 1.8, FLOOD, 9)


def bloc8(k, p, s):
    """Where the current comes from: rows of ribbed boxes behind blades of steel, bars overhead from mast to mast, blue-white
    light low between them."""
    r, z = random.Random(s * 23 + 81), 50
    ground(k, r, 85, z)
    with laid(k):
        deckmass(k, (-52, 26, -52, 52), z, 57, r, .8, grain=0)
        deckmass(k, (31, 52, -52, 52), z, 65, r, long=False)
        trench(k, (28.5, -52), (28.5, 52), 5, z - 1, 58, r, FLOOD)
        for i in range(5):
            y = -44 + 20.6 * i
            for j in range(k.by(4, 4, 2)):
                x, h = -43 + (18.6 if not k.far else 38) * j, 63 + (i + j) % 3 * 1.6
                stand(k, x - 5.4, x + 5.4, y - 4.4, y + 4.4, 57, h, MACHINE if k.near else STONE, TRIM)
                if k.near:
                    ribs(k, (x - 5, x + 5, y - 5.6, y + 5.6), 57.6, h - 58.6, 9, False, (STONE, TRIM)[i % 2], .3)
                    for e in (-2.6, 0, 2.6):
                        k.lathe([(.5, h - .1), (.34, h + 1.8), (.55, h + 2.0), (.2, h + 3.4)], 6, [HULL, TRIM, TRIM], (x + e, y))
            if i < 4:
                sheet(k, (-50, y + 9.9, 57.35), (73, 0, 0), (0, .8, 0), TUBE, (ICE, FLOOD)[i % 2], (1, 1))
                if not k.far:
                    for e in (9.0, 11.2):
                        stand(k, -50, 23, y + e, y + e + .35, 57, 58.1, TRIM)
        for x in (-50, -12, 24) if not k.far else (-50, 24):
            for y in (-50, 50):
                mast_(k, x, y, 57, 23, r, 3)
            if k.near:
                for e in (-1.2, 1.2):
                    k.bar((x + e, -50, 74), (x + e, 50, 74), .28, .28, TRIM)
                for y in (-33.5, -13, 7.6, 28):
                    k.bar((x, y, 57), (x, y, 74), .7, .7, TRIM)
        blind_(k, (33, 50, -30, 14), 65, 83, r, tilt=.8)
        if k.far:
            return
        glare(k, 40, 36, 65, 1.2, 3.4, 1.8, FLOOD, 7)
        chimney(k, 46, 46, 65, 2, 12, r)
        chimney(k, 46, 38, 65, 2, 9, r)


def bloc9(k, p, s):
    """The slope: a runway of plates climbs across the whole block between two walls, rails and a line of light up each side,
    and ends in the air; workshops lean against it."""
    r, z = random.Random(s * 29 + 91), 40
    ground(k, r, 85, z)
    with laid(k):
        for y0, y1, up, mat in ((-14, 14, 0, PLATES), (-18, -14.1, 2.6, STONE), (14.1, 18, 2.6, STONE)):
            v = [(-52, y0, z), (50, y0, z), (50, y1, z), (-52, y1, z), (-52, y0, 48 + up), (50, y0, 80 + up), (50, y1, 80 + up), (-52, y1, 48 + up)]
            k.put(v, [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), ROOF, 0, None), ((0, 1, 5, 4), mat, 0, None), ((1, 2, 6, 5), PIERS, 0, None), ((2, 3, 7, 6), mat, 0, None), ((3, 0, 4, 7), mat, 0, None)])
            less(k, 0)
        up = lambda x: lerp(48, 80, (x + 52) / 102)
        for y in (-10.6, 10.6):
            strip(k, [(-50, y, up(-50) + .5), (49, y, up(49) + .5)], (0, 0, 1), k.by(.7, .8, 1.4), ICE)
        deckmass(k, (-52, 6, -52, -20), z, 60, r)
        deckmass(k, (10, 52, -52, -20), z, 68, r, sunk=True)
        deckmass(k, (-52, 52, 23, 52), z, 57, r, 1.4)
        blind_(k, (14, 50, 26, 48), 57, 78, r)
        mast_(k, -46, -46, 60, 22, r)
        if k.far:
            return
        for y in (-5, 5):
            k.bar((-51, y, up(-51) + .4), (50, y, up(50) + .4), 1.0, .9, TRIM)
        for i in range(k.by(20, 8, 0)):
            x = lerp(-49, 48, i / k.by(19, 7, 1))
            k.bar((x, -9, up(x) + .15), (x, 9, up(x) + .15), .5, .5, TRIM)
        with k.at(-8, 0, 0):
            # What waits to go up it: a blunt sled under a sheet of steel.
            h = up(-8) + 1
            hull(k, [[(x, y, h + e + (x * .31)) for x, y in rect(-9, 9, -6.4, 6.4)] for e in (0, 2.6)] + [[(x, y, h + 4.6 + x * .31) for x, y in rect(-6, 6.6, -4, 4)]], [TRIM, STONE], STONE, TRIM)
        for x in (-30, 0, 24):
            for y in (-18.2, 18):
                k.box(x, x + 1.8, *sorted((y, y + (4 if y > 0 else -4))), z, up(x) - 1, TRIM)
        for i in range(3):
            chimney(k, -44 + 9 * i, 45, 57.5, 2.2, 13 + 2 * (i % 2), r)
        bay(k, (-10, 22.7), (-26, 22.7), 44, 8, r, 0, .3)
        glare(k, 8, -24, 60, 2.6, 3.6, 2, FLOOD, 9)


def bloc10(k, p, s):
    """Two wedges back to back with a gorge between: their inner walls hang plumb and are full of light low down, their backs run
    out in long plated slopes to the street."""
    r, z = random.Random(s * 31 + 13), 34
    ground(k, r, 95, z)
    with laid(k):
        for m, h, lo in ((-1, 88, 56), (1, 78, 50)):
            x = [m * 7, m * 16, m * 52]
            c = [(x[0], -51), (x[1], -51), (x[2], -51), (x[2], 51), (x[1], 51), (x[0], 51)]
            t = [h, h, lo, lo, h, h]
            c, t = (c, t) if m > 0 else (c[::-1], t[::-1])
            hull(k, [at_z(c, z), [(*q, e) for q, e in zip(c, t)]], [PIERS], ROOF, TRIM)
            less(k, -2)
            # Beams down the slope, plates between, a sunk line of light.
            n = k.by(17, 13, 0)
            for i in range(n):
                y, w = lerp(-49, 49, (i + .5) / n), r.uniform(1.6, 4.6)
                f0, f1 = r.choice((0, 0, .2, .4)), r.choice((1, 1, .8, .6))
                a, b = lerp(x[1], x[2], f0), lerp(x[1], x[2], f1)
                za, zb = lerp(h, lo, f0), lerp(h, lo, f1)
                e = r.uniform(.4, 1.8)
                if i % 5 == 2:
                    strip(k, [(a, y, za + .3), (b, y, zb + .3)], (0, 0, 1), .9, (ICE, FLOOD)[i % 2])
                    for g in (-.9, .9):
                        k.bar((a, y + g, za + .3), (b, y + g, zb + .3), .4, 1.2, TRIM)
                    continue
                k.bar((a, y, za + e / 3), (b, y, zb + e / 3), w, e, r.choice((STONE, PLATES, TRIM)), r.choice((ROOF, STONE)))
                if not k.far:
                    for _ in range(k.by(2, 1, 0)):
                        f = r.uniform(.1, .9)
                        u, v = lerp(a, b, f), lerp(za, zb, f)
                        k.box(u - 1.8, u + 1.8, y - w * .4, y + w * .4, v - 2, v + r.uniform(2, 4.4), r.choice((MACHINE, PLATES)), ROOF)
            machined(k, (*sorted((x[0] + m * .5, x[1] - m * .4)), -50, 50), h, r, .7, .35, 1.6)
        for i, (y0, y1, z0, h) in enumerate(((-44, -20, 42, 9), (-8, 10, 52, 5), (22, 46, 40, 11))):
            bay(k, (-6.9, y1), (-6.9, y0), z0, h, r, i, -.2)
            bay(k, (6.9, y0 + 4), (6.9, y1 - 6), z0 + 6, h - 1, r, i + 1, -.2)
        trench(k, (0, -51), (0, 51), 13, z, 74, r, FLOOD, light=1.4)
        for i in range(3):
            chimney(k, -11.5, -40 + 9 * i, 88.5, 1.5, 5.6, r)
        mast_(k, 11, 44, 78, 16, r)
        if k.far:
            return
        for y, h in ((-14, 66), (16, 70)):
            k.box(-7.2, 7.2, y - 2.5, y + 2.5, h, h + 4, PLATES, ROOF)
            for e in (-2.7, 2.5):
                k.box(-6.6, 6.6, y + e, y + e + .2, h + 1.4, h + 2, TRIM)
                lit(k, WARM)


def bloc11(k, p, s):
    """A place to set down: one great plate, level and bare, ringed with lamps, thrown out over a lit hall; a control house on a
    stalk watches it."""
    r, z = random.Random(s * 37 + 23), 36
    ground(k, r, 95, z)
    with laid(k):
        deckmass(k, (-52, 52, 14, 52), z, 64, r, 1.2)
        k.box(-46, 46, -40, 10, z, 57, PLATES, TRIM)
        less(k, 0)
        for (a, b), q in ((((-42, -40), (42, -40)), 0), (((46, -36), (46, 6)), 1), (((-46, 6), (-46, -36)), 2)):
            bay(k, a, b, 43, 11, r, q, .3)
        c = soft(0, -20, 104, 64, 12, 1)
        hull(k, [at_z(grown(c, -5), 57), at_z(grown(c, -.5), 60.4), at_z(c, 61.6), at_z(grown(c, -.8), 62.6)], [TRIM, STONE, STONE], ROOF, TRIM)
        n = k.by(32, 20, 8)
        # Rings and strokes, painted; lamps round them.
        for R0, R1 in ((22, 21), (12.4, 11.6)):
            v = [(R * math.cos(TAU * i / n), -22 + R * math.sin(TAU * i / n), 62.68) for R in (R0, R1) for i in range(n)]
            x = [((i, (i + 1) % n, n + (i + 1) % n, n + i), HULL, 0, None) for i in range(n)]
            if not k.far:
                raw(k, v, x)
        hem(k, grown(c, -.2), 61.2, k.by(.14, .3, .6), ICE)
        blind_(k, (-50, -16, 26, 50), 64, 86, r, files=.2, tilt=.8)
        mass(k, r, [(64, rect(30, 38, 30, 40)), (80, rect(31, 37, 31, 39))], wide=(3, 5), step=.4, over=1, low=65)
        hull(k, [at_z(rect(29, 40, 27, 42), 79.8), at_z(rect(26, 41, 24, 43), 83), at_z(rect(26.6, 40.6, 24.6, 42.6), 87), at_z(rect(28, 40, 26, 41.5), 88.4)], [TRIM, BANDS, STONE], ROOF, TRIM)
        mast_(k, 36, 38, 88, 6.4, r)
        mast_(k, 48, 48, 64, 22, r)
        if k.far:
            return
        for i in range(k.by(16, 8, 0)):
            a = TAU * i / k.by(16, 8, 1)
            beacon(k, 23 * math.cos(a), -22 + 23 * math.sin(a), 62.7, k.by(.22, .5, 1), (GREEN, FLOOD)[i % 2])
        for i, w in enumerate((7, 4.6, 2.2)):
            stand(k, -w, w, -27.6 + 4.6 * i, -26.4 + 4.6 * i, 62.6, 62.72, HULL)
        for x in (-46, 0, 46) if k.near else ():
            k.bar((x, -40, 44), (x, -50.6, 58.6), 1.2, 1.6, TRIM)
        for x, y in ((-44, 8), (44, 8)):
            stand(k, x - 4, x + 4, y - 2.6, y + 2.6, 62.6, 66, MACHINE, TRIM)
        glare(k, -30, 14, 64, 0, 4, 2, FLOOD, 6)
        glare(k, 14, 15, 64, 0, 4, 2, FLOOD, 6)
        dish(k, 14, 42, 64, 4.0, .6, .8)


def bloc12(k, p, s):
    """Four great plates that no longer lie level: each has sunk at one corner, like ice, and light comes up through the cracks."""
    r, z = random.Random(s * 41 + 33), 44
    ground(k, r, 95, z)
    with laid(k):
        plates = [((-52, -4, -52, 2), (60, 66, 58, 54)), ((1, 52, -52, -10), (66, 60, 64, 70)), ((-52, -10, 7, 52), (58, 62, 74, 68)), ((-5, 52, -5, 52), (66, 72, 62, 58))]
        for i, (q, hs) in enumerate(plates):
            c = rect(*q)
            e = grown(c, -1.2)
            # (Corners in one plane: the fourth follows from the three.)
            h = (hs[0], hs[1], hs[1] + hs[3] - hs[0], hs[3])
            m = lambda x, y: h[0] + (h[1] - h[0]) * (x - q[0]) / (q[1] - q[0]) + (h[3] - h[0]) * (y - q[2]) / (q[3] - q[2])
            hull(k, [at_z(c, z), [(*a, m(*a) - 1.4) for a in c], [(*a, m(*a)) for a in e]], [(PLATES, PIERS)[i % 2], STONE], ROOF, TRIM)
            less(k, -2)
            if k.far:
                continue
            # Its machining lies in its slope.
            gx, gy = (h[1] - h[0]) / (q[1] - q[0]), (h[3] - h[0]) / (q[3] - q[2])
            cx, cy = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
            X, Y = Vector((1, 0, gx)).normalized(), Vector((0, 1, gy))
            Z = X.cross(Y).normalized()
            Y = Z.cross(X)
            M = Matrix((X, Y, Z)).transposed().to_4x4()
            M.translation = (cx, cy, m(cx, cy))
            w, d = (q[1] - q[0]) / 2 - 2, (q[3] - q[2]) / 2 - 2
            with k.frame(M):
                machined(k, (-w, w, -d, d), 0, r, 1.1, .4, 1.6, (True, False, False, True)[i])
        for a, b, w_ in (((-1.5, -51, z + .6), (-1.5, -6, z + .6), FLOOD), ((-51, 4.5, z + .6), (-8, 4.5, z + .6), ICE), ((-7.5, 8, z + .6), (-7.5, 51, z + .6), FLOOD), ((2, -7.5, z + .6), (51, -7.5, z + .6), TEAL)):
            tube(k, a, b, k.by(.6, .7, 1.0), w_)
        mass(k, r, [(58, rect(12, 40, 12, 34)), (90, rect(16, 38, 15, 32))], wide=(3, 8), step=.6, files=.14, wall=STONE, mats=(None, PIERS), over=1.3, low=66)
        crown(k, rect(16, 38, 15, 32), 90, r, 4, 1.4, 3, ICE, n=6, masts=1, high=6)
        mast_(k, -46, -46, 58, 24, r)
        chimney(k, 44, 44, 60, 2.4, 15, r)
        if k.far:
            return
        chimney(k, 44, 36, 60, 2.4, 12, r)
        glare(k, -8, -46, 62, 1.2, 3.4, 1.8, FLOOD, 8)
