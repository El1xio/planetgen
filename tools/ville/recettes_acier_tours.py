"""Style "acier": ten towers more, and four as wide as several blocks. See recettes_acier.py."""
import math
import random
from kit import ENGINE, MACHINE, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, grown, lerp, rect, ring, soft
from mathutils import Vector
from recettes_neon import SCREEN, SHEET, STALL, TUBE, board, coded, laid, less, stand, tube
from recettes_verre import hem, inset, line, sheet, strip
from recettes_acier import AMBER, FLOOD, HALL, ICE, TEAL, WARM, at_z, bay, beacon, chimney, crown, frame_, gear, glare, hull, machined, mass, mast_, neck, pips, portal, root, slot, spot, storey, well


def tour1(k, p, s):
    """Two blades back to back, one ahead of the other: each kinked, at another height and to the other side; their heads are
    cut one against the other."""
    r, t = random.Random(s * 13 + 1), 860.0
    A = [(0, rect(-50, 10, -30, 0)), (330, rect(-47, 8, -28, 0)), (430, rect(-38, 7, -26, 0)), (806, rect(-34, 4, -23, 0))]
    B = [(0, rect(-14, 56, -4, 34)), (250, rect(-12, 53, -4, 31)), (520, rect(-10, 46, -4, 28)), (590, rect(-9, 35, -4, 26)), (690, rect(-8, 33, -4, 24))]
    at, zs = mass(k, r, A, t, wide=(3.5, 10), step=.85, files=.07, mats=(None, None, STONE, PLATES), over=1.5, blind=(2,))
    with laid(k):
        bt, bz = mass(k, r, B, wide=(3.5, 10), step=.85, files=.09, mats=(None, STONE, PLATES), over=1.4)
        crown(k, at(806), 806, r, 34, 2.4, 8, FLOOD, .75, (-1, 0), n=9, masts=2, high=18)
        crown(k, bt(690), 690, r, 24, 2.4, 7, ICE, .5, (1, 0), n=8, masts=2, high=18)
        slot(k, at, zs, 0, .22, 700, 792, 1.2, FLOOD)
        slot(k, bt, bz, 1, .5, 600, 676, 1.0, ICE)
        root(k, soft(2, 2, 136, 98, 22, 1), r, 96)
        if k.far:
            return
        pips(k, at, 0, .3, .9, 110, 420, r, 34)
        pips(k, bt, 2, .1, .8, 300, 560, r, 30)
        storey(k, bt, 1, .1, .9, 430)
        storey(k, at, 0, .45, .95, 560)
        lo = [(0, rect(30, 66, -34, 0)), (178, rect(30, 60, -31, -2))]
        mass(k, r, lo, wide=(3, 8), step=.7, files=.2, wall=PLATES, mats=(None, STONE), over=1.2, blind=(3,))
        crown(k, rect(31, 60, -31, -3), 178, r, 6, 1.8, 4, AMBER, n=6, masts=1, high=14)


def tour2(k, p, s):
    """The wedge: a third of the way straight, then two long shoulders that lean in to a narrow neck; on it two horns, a light
    between them."""
    r, t = random.Random(s * 17 + 3), 720.0
    o = lambda w, d, c: soft(0, 0, 2 * w, 2 * d, c, 1)
    at, zs = mass(k, r, [(0, o(74, 37, 11)), (236, o(69, 33, 10)), (590, o(23, 18, 5))], t, wide=(4, 11), step=1.0, files=.08, mats=(None, STONE, PLATES), over=1.5, blind=(1, 3, 5, 7))
    with laid(k):
        neck(k, o(23, 18, 5), 589.6, 597, -2.4, MACHINE, ICE)
        nt, nz = mass(k, r, [(597, rect(-17, 17, -13, 13)), (652, rect(-15, 15, -12, 12))], wide=(3, 6), step=.6, files=.1, wall=PLATES, mats=(None, STONE), over=1.2)
        for m, h in ((-1, 716), (1, 700)):
            c = [(m * 8, -9), (m * 15, -9), (m * 15, 9), (m * 8, 9)][::m]
            i = [(m * 12.5, -4), (m * 14.6, -4), (m * 14.6, 4), (m * 12.5, 4)][::m]
            hull(k, [at_z(c, 651.8), at_z([(lerp(a[0], b[0], .3), lerp(a[1], b[1], .3)) for a, b in zip(c, i)], 676), at_z(i, h - 2)], [PLATES, STONE], TRIM, TRIM)
            beacon(k, m * 13.5, 0, h - .6, k.by(.5, .8, 1.2))
        k.box(-7.4, 7.4, -7, 7, 651.6, 664, TRIM)
        for y in (-7.2, 7.2):
            a, b = ((-7, y), (7, y)) if y < 0 else ((7, y), (-7, y))
            with k.wall(a, b):
                sheet(k, (0, 653, .1), (14, 0, 0), (0, 9, 0), TUBE, FLOOD, (1, 1))
        # On the shoulders, where the lean begins, a lip and what it shelters.
        root(k, soft(0, 0, 172, 98, 20, 1), r, 97)
        if k.far:
            return
        gear(k, rect(-14, 14, -11, 11), 652, r, 5, (1, 3), 2, 20)
        for j in (5, 1):
            pips(k, at, j, .1, .9, 100, 300, r, 40)
            strip(k, [(*spot(at(z), j, .985, 1.6), z) for z in (236, 420, 560)], (0, -1 if j == 5 else 1, 0), k.by(.5, .8, 1.4), (AMBER, ICE)[j == 1])
        for z in (236, 424):
            c = grown(at(z), 1.3)
            hull(k, [at_z(grown(at(z), .9), z - 4), at_z(c, z - 3), at_z(c, z), at_z(grown(at(z + 2), .4), z + 2)], TRIM)
        storey(k, at, 5, .08, .5, 330, 4)
        storey(k, at, 1, .4, .9, 480, 4)
        slot(k, at, zs, 5, .5, 470, 576, 1.2, FLOOD)


def tour3(k, p, s):
    """A broad slab whose one long side goes down in five steps, each step a roof with its lamps; the other falls straight."""
    r, t = random.Random(s * 19 + 5), 760.0
    at, zs = mass(k, r, [(0, rect(-60, -6, -24, 24)), (720, rect(-54, -10, -20, 20))], t, wide=(4, 10), step=.9, files=.08, mats=(None, STONE, PLATES), over=1.5)
    with laid(k):
        crown(k, at(720), 720, r, 14, 2.8, 8, FLOOD, .16, (-1, 0), n=9, masts=3, high=24)
        edge = [(8, 610), (22, 486), (36, 372), (49, 262), (61, 168)]
        for i, (x, h) in enumerate(edge):
            q = (-14 if i == 0 else edge[i - 1][0] - 4, x, -23 + .9 * i, 23 - .7 * i)
            bt, bz = mass(k, r, [(0, rect(q[0], q[1] + 3, q[2] - 1.5, q[3] + 1.5)), (h, rect(*q))], wide=(3, 8), step=.8, files=(.2, .08, .16, .1, .2)[i], wall=(PLATES, PIERS)[i % 2], mats=(None, STONE, PIERS), over=1.2, blind=(3,))
            crown(k, rect(max(q[0], (edge[i - 1][0] if i else -10) + .5), q[1], q[2], q[3]), h, r, 5.5, 1.5, 4, (ICE, None, AMBER, ICE, WARM)[i], n=6, masts=1, high=14)
            if i in (1, 3) and not k.far:
                storey(k, bt, 1, .1, .9, h - 30)
        root(k, soft(2, 0, 142, 84, 18, 1), r, 96)
        if k.far:
            return
        slot(k, at, zs, 0, .5, 640, 708, 1.2, FLOOD)
        pips(k, at, 0, .1, .9, 120, 420, r, 30)
        pips(k, at, 2, .1, .9, 200, 640, r, 40)
        with k.wall((-52, -21.6), (-30, -21.6)):
            board(k, (0, 560, .6), (15, 0, 0), (0, 6, 0), SHEET, 4, (5, 1), .8)


def tour4(k, p, s):
    """The thick one: ribbed like a cylinder head, a flat cap that hardly oversteps, a blade at each corner; it shows its light
    through two slits a storey high."""
    r, t = random.Random(s * 23 + 7), 600.0
    o = lambda w: soft(0, 0, 2 * w, 1.72 * w, w * .16, 1)
    at, zs = mass(k, r, [(0, o(50)), (524, o(40))], t, wide=(6, 14), step=.5, files=0, wall=SHELL, mats=(None, PIERS), over=.3, chan=.1)
    with laid(k):
        n = k.by(9, 5, 2)
        for j in (1, 3, 5, 7):
            for i in range(n + 1):
                # The ribs, thick at the foot.
                f = lerp(.06, .94, i / n)
                w = (.9 if k.near else 1.4) / math.dist(at(0)[j], at(0)[(j + 1) % 8])
                a = [(*spot(at(z), j, f + e * w, d), z) for z, d in ((60, 4.6), (524, 2.6)) for e in (-1, 1)]
                b = [(*spot(at(z), j, f + e * w, -.4), z) for z in (60, 524) for e in (1, -1)]
                hull(k, [[a[0], a[1], b[0], b[1]], [a[2], a[3], b[2], b[3]]], STONE if i % 3 else PIERS)
                less(k, 2, 4)
        for z in (170, 300, 430) if not k.far else ():
            c = grown(at(z), k.by(3.0, 3.6, 4))
            hull(k, [at_z(c, z), at_z(grown(at(z + 5), k.by(2.9, 3.5, 4)), z + 5)], TRIM)
            if z != 300:
                skin_ = grown(at(z + 7), 1.2)
                for j in (1, 3, 5, 7):
                    storey(k, at, j, .07, .93, z + 6, 3.6, HALL + j // 2, 1.1)
        # The blades, the cap.
        for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            g = lambda z: lerp(1.0, .8, z / 524)
            c = [(sx * 42, sy * 48), (sx * 54, sy * 35), (sx * 51, sy * 32.5), (sx * 39.5, sy * 45)]
            c = c if sx * sy < 0 else c[::-1]
            z1 = (580, 566, 588, 572)[i]
            hull(k, [at_z(c, 40), at_z([(x * g(480), y * g(480)) for x, y in c], 480), at_z([(x * .74, y * .74) for x, y in c], z1)], [PLATES, STONE], TRIM, TRIM)
            beacon(k, sx * 34.4, sy * 29.6, z1 + .6, k.by(.5, .8, 1.2))
        c = o(41)
        hull(k, [at_z(o(38.5), 523), at_z(o(38.5), 530)], MACHINE, TRIM, TRIM)
        crown(k, c, 529, r, 17, 6, 9, FLOOD, n=14, masts=3, high=34)
        if not k.far:
            hem(k, grown(o(38.5), .4), 526.5, k.by(.3, .5, .8), FLOOD)
        root(k, soft(0, 0, 130, 112, 22, 1), r, 96)


def tour5(k, p, s):
    """A spear split from head to foot: two halves that lean on nothing, a hand's breadth of white between them; one is
    taller and ends in a point, the other in a slant."""
    r, t = random.Random(s * 29 + 9), 900.0
    A = [(0, [(-40, -30), (-2.2, -38), (-2.2, 38), (-40, 30)]), (300, [(-29, -22), (-1.9, -29), (-1.9, 29), (-29, 22)]), (820, [(-13, -9), (-1.5, -12.5), (-1.5, 12.5), (-13, 9)])]
    B = [(0, [(2.2, -34), (42, -26), (42, 26), (2.2, 34)]), (240, [(1.9, -27), (31, -20), (31, 20), (1.9, 27)]), (664, [(1.6, -14), (17, -10), (17, 10), (1.6, 14)])]
    at, zs = mass(k, r, A, t, wide=(3, 8), step=.8, files=0, mats=(None, STONE, PLATES), over=1.6)
    with laid(k):
        bt, bz = mass(k, r, B, wide=(3, 8), step=.8, files=.12, mats=(None, STONE, PLATES), over=1.6, blind=(0, 2, 3))
        a = at(820)
        hull(k, [at_z(a, 819.8), at_z(a, 822), [(-10, -6, 858), (-1.5, -8, 862), (-1.5, 8, 862), (-10, 6, 858)], [(-4, -1.5, 886), (-1.6, -2, 888), (-1.6, 2, 888), (-4, 1.5, 886)]], [TRIM, STONE, STONE], TRIM, TRIM)
        mast_(k, -2.6, 0, 885, 14, r, 1)
        crown(k, bt(664), 664, r, 30, 1.8, 6, ICE, 1.5, (-1, 0), n=4, masts=1, high=10)
        for y in (-1, 1):
            tube(k, (0, y * 30, 84), (0, y * 13, 662), k.by(.5, .7, 1.5), FLOOD)
        if k.near:
            k.box(-2.4, 2.4, -11, 11, 60, 660, MACHINE)
            less(k, 0)
        root(k, soft(1, 0, 98, 90, 20, 1), r, 95, which=ICE)
        if k.far:
            return
        for z in range(140, 660, k.by(52, 104, 99)):
            for y in (-1, 1):
                Y = y * (lerp(33, 13, z / 664) - 2)
                k.box(-3.4, 3.4, Y - 1.4, Y + 1.4, z, z + 4, TRIM)
        pips(k, bt, 1, .1, .9, 130, 520, r, 60, (.6, 1.0))
        for z in (300, 560):
            for f, n_ in ((at, 1), (bt, 3)):
                c = grown([v for v in f(z)], 1.0)
                hull(k, [at_z(c, z), at_z(grown(f(z + 6), 1.0), z + 6)], MACHINE, TRIM, TRIM)


def tour6(k, p, s):
    """A slim slab with one corner planed off from the deck to the clouds, wider as it goes up; its head falls the way of
    the cut. Two thin sheets of steel stand off its sides."""
    r, t = random.Random(s * 31 + 2), 700.0
    f = lambda w, d, c: [(-w, -d), (w - c, -d), (w, -d + c * .8), (w, d), (-w, d)]
    at, zs = mass(k, r, [(0, f(34, 25, 5)), (640, f(26, 18, 22))], t, wide=(3, 8), step=.75, files=.09, mats=(None, STONE, PLATES), over=1.5, blind=(1, 3))
    with laid(k):
        crown(k, at(640), 640, r, 42, 2.2, 9, FLOOD, .72, (-.8, .6), n=7, masts=2, high=16)
        for x, h in ((-1, 560), (1, 430)):
            # The sheets, a metre and a half off, on their stays.
            w = (lambda z: lerp(34, 26, z / 640) + 2.4)
            c = lambda z: rect(*sorted((x * w(z), x * (w(z) + 1.3))), -12 + (6 if x > 0 else 0), 15)
            hull(k, [at_z(c(0), 60), at_z(c(h), h - 8), [(a, b, h - (6 if b < 5 else 0)) for a, b in c(h)]], [STONE], TRIM, TRIM)
            if not k.far:
                for z in range(110, h - 10, k.by(38, 90, 99)):
                    k.box(*sorted((x * (w(z) - 3.5), x * (w(z) + .6))), -7 + (6 if x > 0 else 0), 12, z, z + 1.4, TRIM)
                strip(k, [(x * (w(z) + .6), 15.2, z) for z in (90, h - 10)], (0, 1, 0), k.by(.5, .8, 1), (TEAL, ICE)[x > 0])
        root(k, soft(0, 0, 88, 74, 14, 1), r, 95)
        if k.far:
            return
        line(k, [(*spot(at(z), 1, .02, .5), z) for z in (120, 640)], k.by(.18, .3, .5), WARM)
        pips(k, at, 0, .1, .8, 100, 620, r, 60)
        slot(k, at, zs, 3, .4, 560, 634, 1.0, FLOOD)
        storey(k, at, 0, .1, .6, 484)


def tour7(k, p, s):
    """The coffin: straight to its shoulders, then leaning in on both sides to a flat narrow lid; one line of light follows
    its edge and bends as it bends."""
    r, t = random.Random(s * 37 + 4), 480.0
    o = lambda w, d, c: soft(0, 0, 2 * w, 2 * d, c, 1)
    at, zs = mass(k, r, [(0, o(42, 27, 8)), (330, o(38, 24, 7)), (438, o(21, 17, 5))], t, wide=(3, 8), step=.75, files=.09, mats=(None, STONE, PLATES), over=1.5)
    with laid(k):
        crown(k, at(438), 438, r, 9, 2.4, 6, FLOOD, n=8, masts=2, high=26)
        for e in (.03, .97):
            pts = [(*spot(at(z), 5, e, 1.9), z) for z in (190, 330, 438)]
            n = Vector(spot(at(0), 5, .5, 1)) - Vector(spot(at(0), 5, .5, 0))
            strip(k, pts, (n.x, n.y, 0), k.by(.7, 1.0, 1.8), AMBER)
        for z in (330,) if not k.far else ():
            c = grown(at(z), 1.2)
            hull(k, [at_z(c, z - 2), at_z(c, z + 1), at_z(grown(at(z + 4), .5), z + 4)], TRIM)
        root(k, soft(0, 0, 100, 80, 16, 1), r, 96)
        if k.far:
            return
        pips(k, at, 5, .1, .9, 100, 320, r, 44)
        pips(k, at, 1, .1, .5, 120, 300, r, 26)
        slot(k, at, zs, 5, .5, 350, 420, 1.1, FLOOD)
        q = [(0, rect(-50, -30, -12, 20)), (150, rect(-47, -30, -10, 18))]
        mass(k, r, q, wide=(3, 7), step=.6, files=.25, wall=PLATES, mats=(None, STONE), over=1.2, blind=(1,))
        crown(k, rect(-47, -39, -10, 18), 150, r, 5, 1.3, 3, ICE, n=4, masts=1, high=10)


def tour8(k, p, s):
    """Four drums grown into one another, each ending lower than the last, their heads planed like the ends of cartridges."""
    r, t = random.Random(s * 41 + 6), 520.0
    n = k.by(20, 12, 6)
    d = lambda x, y, R: ring(x, y, R, n, .12)
    parts = [((-6, 4), (30, 25), 470), ((18, -14), (27, 22), 366), ((-24, -16), (24, 19.5), 268), ((16, 24), (25, 20.5), 196)]
    (x, y), (R0, R1), h = parts[0]
    at, zs = mass(k, r, [(0, d(x, y, R0)), (h, d(x, y, R1))], t, wide=(2.5, 8), step=.7, files=.14, mats=(None, STONE, PLATES), over=1.6)
    with laid(k):
        for i, ((x, y), (R0, R1), h) in enumerate(parts):
            if i:
                bt, _ = mass(k, r, [(0, d(x, y, R0)), (h, d(x, y, R1))], wide=(2.5, 8), step=.7, files=.14, wall=(0, PLATES, PIERS, SHELL)[i], mats=(None, STONE, PIERS), over=1.4)
            crown(k, d(x, y, R1), h, r, (17, 13, 11, 9)[i], (5, 3.6, 3, 2.6)[i], 6, (FLOOD, ICE, TEAL, AMBER)[i], n=7, masts=1 + (i == 0), high=20)
            if not k.far:
                # Ribs, hoops.
                for q in range(k.by(10, 5, 0)):
                    a = TAU * (q + .3 * i) / k.by(10, 5, 1)
                    for m in range(2) if k.near else (0,):
                        R = (R0 + .3, R1 + .3)
                        k.bar((x + R[0] * math.cos(a + .05 * m), y + R[0] * math.sin(a + .05 * m), 60), (x + R[1] * math.cos(a + .05 * m), y + R[1] * math.sin(a + .05 * m), h), .5, 1.6, TRIM)
                        less(k, 0)
                for z in range(130 + 11 * i, int(h) - 20, k.by(90, 180, 999)):
                    R = lerp(R0, R1, z / h)
                    k.lathe([(R + 1.0, z), (R + 1.3, z + .8), (R + 1.3, z + 2.6), (R + 1.0, z + 3.4)], n, TRIM, (x, y), flags=(1,))
        root(k, soft(0, 2, 116, 106, 24, 1), r, 96, which=TEAL)
        if not k.far:
            pips(k, at, n * 3 // 4, 0, 1, 200, 440, r, 20)
            pips(k, at, n * 3 // 4 + 1, 0, 1, 300, 460, r, 16)


def tour9(k, p, s):
    """Two squat wedges face to face over a court; their inner sides hang plumb, their backs lean; between them a floor of light,
    three beams overhead."""
    r, t = random.Random(s * 43 + 8), 360.0
    A = [(0, rect(-86, -15, -70, 72)), (120, rect(-80, -15, -66, 66)), (326, rect(-42, -15, -50, 42))]
    B = [(0, rect(15, 88, -74, 62)), (96, rect(15, 82, -70, 58)), (252, rect(15, 46, -44, 44))]
    at, zs = mass(k, r, A, t, wide=(5, 14), step=1.0, files=.1, mats=(None, STONE, PLATES), over=1.4, low=70)
    with laid(k):
        bt, bz = mass(k, r, B, wide=(5, 14), step=1.0, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=1.4, low=70)
        k.box(-16, 16, -52, 50, 20, 101, PLATES, ROOF)
        well(k, (-12, 12, -46, 44), 101.4, FLOOD, 4.0)
        crown(k, at(326), 326, r, 11, 2.6, 7, FLOOD, .06, (0, -1), n=12, masts=3, high=20)
        crown(k, bt(252), 252, r, 9, 2.6, 6, ICE, .06, (0, 1), n=11, masts=2, high=20)
        for y, z in ((-34, 226), (4, 196), (30, 238)):
            k.box(-17, 17, y - 4, y + 4, z, z + 6, PLATES, ROOF)
            if not k.far:
                for e in (-4.3, 4.1):
                    k.box(-15, 15, y + e, y + e + .2, z + 2, z + 3.2, TRIM)
                    x = k.heaps[k.into][-1]
                    x.f = [(c, ENGINE, 1, coded(TUBE * 17 + WARM, [(0, 0), (1, 0), (1, 1), (0, 1)])) for c, *_ in x.f]
        if k.far:
            return
        slot(k, at, zs, 1, .3, 130, 300, 1.4, FLOOD)
        slot(k, bt, bz, 3, .6, 120, 230, 1.2, ICE)
        pips(k, at, 3, .1, .9, 100, 280, r, 40)
        pips(k, bt, 1, .1, .9, 100, 220, r, 40)
        for f, j, z in ((at, 3, 150), (bt, 1, 132), (at, 0, 210)):
            storey(k, f, j, .12, .7, z, 4)


def tour10(k, p, s):
    """Not a tower but a pile: three blind boxes as large as blocks, set crosswise; a gantry on the highest, open bays in the
    flank of the lowest."""
    r, t = random.Random(s * 47 + 1), 320.0
    boxes = [((-96, 96, -72, 70), 0, 128), ((-66, 68, -80, 82), 136, 196), ((-58, 74, -44, 40), 204, 262)]
    b0 = boxes[0]
    c = lambda q, e=8: soft((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2], e, 1)
    at, _ = mass(k, r, [(0, c(b0[0])), (128, c(inset(b0[0], 2)))], t, wide=(6, 18), step=1.1, files=.1, wall=PLATES, mats=(None, STONE, PIERS), over=1.1, low=60)
    with laid(k):
        for i, (q, z0, z1) in enumerate(boxes):
            if i:
                neck(k, c(inset(q, 5)), boxes[i - 1][2] - .4, z0 + .3, 0, MACHINE, (0, AMBER, ICE)[i])
                mass(k, r, [(z0, c(q)), (z1, c(inset(q, 1.5)))], wide=(5, 16), step=1.0, files=.14, wall=(0, PIERS, STONE)[i], mats=(None, STONE, PIERS), over=1.1)
            if k.far:
                continue
            e = inset(q, 1.8)
            hull(k, [at_z(grown(c(e), .9), z1 - 3), at_z(grown(c(e), .9), z1 - .8), at_z(grown(c(e), -1.5), z1 + 1)], [TRIM, STONE], ROOF, TRIM)
            if i < 2:
                n = boxes[i + 1][0]
                for l in ((e[0] + 3, n[0] - 2, e[2] + 8, e[3] - 8), (n[1] + 2, e[1] - 3, e[2] + 8, e[3] - 8), (n[0], n[1], e[2] + 3, n[2] - 2), (n[0], n[1], n[3] + 2, e[3] - 3)):
                    machined(k, l, z1 + 1, r, 1.4, .4, 2.0)
        machined(k, (-52, 6, -38, 34), 263, r, 1.3, .35, 2.4)
        crown(k, rect(12, 70, -36, 32), 262.5, r, 13, 3, 8, FLOOD, n=12, masts=2, high=11)
        portal(k, (-40, -32), (-40, 28), 14, 263, 20, r)
        for y in (-20, 0, 20):
            chimney(k, 0 if y else 4, y, 263, 3.4, 26, r)
        if k.far:
            return
        for i in range(4):
            x = -78 + 40 * i
            bay(k, (x, -70.4), (x + 24, -70.4), 94, 11, r, i, 1.2)
        bay(k, (60, 81), (30, 81), 142, 9, r, 1, 1.0)
        bay(k, (96.2, -30), (96.2, 10), 96, 10, r, 2, 0.2)
        pips(k, lambda z: rect(-66, 68, -80, 82), 0, .1, .9, 140, 190, r, 30)


# ---- As wide as several blocks ----

def large1(k, p, s):
    """A wall of blades: seven slabs side by side, no two of a height or a depth, dark clefts between, white burning in two of
    them; the outer ones step down to the decks."""
    r, t = random.Random(s * 53 + 2), 620.0
    # (from, to, front, back, height, slant)
    b = [(-124, -92, -36, 60, 178), (-90, -56, -52, 48, 322), (-53, -20, -40, 56, 474), (-17, 18, -58, 40, 588), (21, 52, -44, 58, 520), (55, 92, -54, 44, 372), (94, 122, -34, 52, 214)]
    x0, x1, y0, y1, h = b[3]
    at, zs = mass(k, r, [(0, rect(x0 - 1, x1 + 1, y0 - 10, y1 + 8)), (h * .55, rect(x0, x1, y0 - 2, y1 + 1)), (h, rect(x0, x1, y0 + 14, y1 - 6))], t, wide=(5, 14), step=.9, files=.1, mats=(None, STONE, PLATES), over=.45)
    with laid(k):
        for i, (x0, x1, y0, y1, h) in enumerate(b):
            if i != 3:
                at, zs = mass(k, r, [(0, rect(x0, x1, y0 - 8, y1 + 8)), (h * .6, rect(x0, x1, y0 - 2, y1 + 2)), (h, rect(x0 + (3 if i < 3 else 0), x1 - (3 if i > 3 else 0), y0 + 10, y1 - 8))], wide=(5, 14), step=.9, files=.12, wall=(PLATES, PIERS)[i % 2], mats=(None, STONE, PIERS), over=.35, blind=(1, 3))
            crown(k, at(h), h, r, 12, 2.2, 6, (AMBER, ICE, None, FLOOD, ICE, None, TEAL)[i], .28, ((1, 0), (-1, 0), (0, -1), (0, 1), (0, -1), (1, 0), (-1, 0))[i], n=5, masts=1, high=20)
            if k.far:
                continue
            pips(k, at, 0, .1, .9, 100, h - 40, r, 16)
            pips(k, at, 2, .1, .9, 100, h - 40, r, 10)
            if i in (1, 4, 5):
                storey(k, at, 0, .1, .9, h * .6 + 12, 4)
        for x, z in ((-18.5, 440), (19.5, 486)):
            tube(k, (x, -42, 90), (x, -34, z), k.by(.7, .9, 2.0), FLOOD)
        root(k, soft(0, 2, 250, 170, 30, 1), r, 97, gears=14)
        if k.far:
            return
        for x, z in ((-54.5, 280), (53.5, 300), (-91, 150), (93, 170)):
            for q in range(3):
                k.box(x - 4, x + 4, -34, -28, z - 60 * q - 4, z - 60 * q, TRIM)


def large2(k, p, s):
    """The dam: one mass a quarter of a kilometre wide that leans back on every side; in its front a cleft, a hall lit from end to
    end behind it; frames and stacks along its crest."""
    r, t = random.Random(s * 59 + 4), 460.0
    f = lambda a, b, c: [(-a, -b), (-14, -b), (14, -b), (a, -b), (a, c), (-a, c)]
    knots = [(0, f(142, 104, 100)), (130, f(132, 92, 90)), (392, f(74, 34, 40))]
    at, zs = mass(k, r, knots, t, wide=(6, 16), step=1.3, files=.09, mats=(None, STONE, PLATES), over=.45, low=70)
    with laid(k):
        o = at(392)
        crown(k, [o[0], o[3], o[4], o[5]], 392, r, 16, 4, 9, FLOOD, n=16, masts=4, high=46)
        # The cleft: two cheeks stand out of the front, plumb where it leans back.
        for m in (-1, 1):
            c = [(m * 12, -92), (m * 30, -92), (m * 30, -20), (m * 12, -20)][::m]
            e = [(m * 12, -52), (m * 24, -52), (m * 24, -20), (m * 12, -20)][::m]
            bt, bz = mass(k, r, [(60, c), (180, [(lerp(a[0], b[0], .3), lerp(a[1], b[1], .3)) for a, b in zip(c, e)]), (420, e)], wide=(3, 8), step=.8, files=.1, wall=STONE, mats=(None, PIERS), over=.45)
            crown(k, e, 420, r, 12, 1.8, 5, FLOOD, .4, (0, 1), n=3, masts=1, high=20)
        for z0, z1, y0, y1 in ((100, 250, -90, -64), (258, 380, -63, -40)):
            with k.wall((-11.5, 0), (11.5, 0)):
                sheet(k, (0, z0, -y0 - 8), (23, 0, 0), (0, z1 - z0, y1 * -1 + y0), STALL, HALL + 1, (23, z1 - z0))
                for z in range(z0, z1, k.by(12, 40, 999)):
                    y = lerp(-y0 - 8, -y1 - 8, (z - z0) / (z1 - z0))
                    k.box(0, 23, z, z + 1.4, y - 2, y + 2.4, TRIM)
        root(k, soft(0, 0, 292, 216, 34, 1), r, 96)
        if k.far:
            return
        for j, z in ((0, 170), (2, 236), (4, 150), (4, 290), (5, 214), (3, 200)):
            storey(k, at, j, .12, .8, z, 4)
        for j in (0, 2, 4):
            pips(k, at, j, .1, .9, 110, 370, r, 26)
        # Terraces like steps up its flanks, plant on them.
        for m in (-1, 1):
            for z, w in ((150, 128), (232, 108), (308, 92)):
                q = (*sorted((m * (w - 16), m * w)), -30, 46)
                stand(k, *q, z - 60, z, PLATES, ROOF)
                machined(k, inset(q, .8), z, r, 1.0, .3, 2.4)
        frame_(k, -58, -20, -18, 24, 400, 432, 4, 1.0)
        for i in range(4):
            chimney(k, 26 + 11 * i, 26, 399, 3.2, 42 + 6 * (i % 2), r)


def large3(k, p, s):
    """Three great slabs on two sides of a square, and in its angle one no higher than a block: the highest a blade with one
    white slot, the next a wedge, the third broad, with a lit sheet at its head."""
    r, t = random.Random(s * 61 + 6), 820.0
    A = [(0, [(-130, -128), (-52, -132), (-46, -58), (-130, -52)]), (420, [(-126, -122), (-60, -126), (-55, -66), (-126, -60)]), (520, [(-120, -120), (-70, -123), (-66, -70), (-120, -66)]), (786, [(-118, -116), (-73, -119), (-69, -73), (-118, -69)])]
    at, zs = mass(k, r, A, t, wide=(5, 14), step=1.0, files=.08, mats=(None, STONE, PLATES), over=.45)
    with laid(k):
        crown(k, at(786), 786, r, 16, 3.4, 9, FLOOD, .14, (-1, 0), n=11, masts=2, high=18)
        slot(k, at, zs, 1, .45, 690, 772, 1.8, FLOOD)
        B = [(0, rect(8, 128, -124, -58)), (230, rect(14, 122, -118, -62)), (560, rect(42, 88, -106, -72))]
        bt, bz = mass(k, r, B, wide=(5, 14), step=1.0, files=.09, wall=PLATES, mats=(None, STONE, PIERS), over=.45)
        crown(k, bt(560), 560, r, 12, 2.8, 7, ICE, n=9, masts=2, high=34)
        C = [(0, rect(-126, -58, 6, 126)), (300, rect(-122, -64, 12, 120)), (440, rect(-120, -68, 18, 114))]
        ct, cz = mass(k, r, C, wide=(5, 14), step=1.0, files=.12, mats=(None, STONE, PLATES), over=.45)
        crown(k, ct(440), 440, r, 10, 2.6, 6, FLOOD, n=12, masts=2, high=30)
        with k.wall((-66.0, 40), (-66.0, 70)):
            board(k, (0, 408, 1.4), (30, 0, 0), (0, 15, 0), SCREEN, 1, (14, 7), 1.0)
        # The low one, and what ties the three.
        k.box(10, 124, 10, 124, 20, 86, PLATES, ROOF)
        if not k.far:
            machined(k, (12, 122, 12, 122), 86, r, 2.0, .35, 2.6)
        k.box(-58, 12, -112, -66, 60, 142, PLATES, ROOF)
        k.box(-120, -62, -54, 10, 60, 176, PIERS, ROOF)
        if k.far:
            return
        machined(k, (-54, 8, -110, -68), 142, r, 1.2, .35, 2.2)
        machined(k, (-118, -64, -52, 6), 176, r, 1.2, .35, 2.2)
        for j, f, z in ((1, bt, 180), (0, bt, 300), (1, ct, 240), (2, ct, 360), (1, at, 470), (0, at, 610)):
            storey(k, f, j, .1, .8, z, 4)
        for f, j in ((at, 0), (at, 1), (bt, 0), (bt, 2), (ct, 1), (ct, 3)):
            pips(k, f, j, .1, .9, 150, 400, r, 22)
        for i in range(3):
            y = 30 + 30 * i
            k.bar((-60, y, 150), (12, y, 88), 5, 4, STONE, ROOF)
        glare(k, 20, 20, 88, -2.2, 8, 4, FLOOD, 14)


def large4(k, p, s):
    """The highest of all: a cross of four slabs about a core, each let down lower than the last, over them the core alone, three
    tiers of it, to a bevelled head full of light."""
    r, t = random.Random(s * 67 + 8), 1000.0
    o = lambda w, d, c: soft(0, 0, 2 * w, 2 * d, c, 1)
    at, zs = mass(k, r, [(0, o(56, 50, 14)), (380, o(46, 41, 12)), (640, o(38, 34, 10))], t, wide=(5, 14), step=1.1, files=.09, mats=(None, STONE, PLATES), over=.45)
    with laid(k):
        neck(k, o(38, 34, 10), 639.6, 648, -2.6, MACHINE, FLOOD)
        a2, z2 = mass(k, r, [(648, o(36, 32, 9)), (826, o(32, 28.5, 8))], wide=(4, 10), step=1.0, files=.08, mats=(None, STONE, PLATES), over=.45)
        neck(k, o(32, 28.5, 8), 825.6, 833, -2.4, MACHINE, ICE)
        a3, z3 = mass(k, r, [(833, o(29.5, 26, 7)), (934, o(27.5, 24, 6.5))], wide=(4, 9), step=.9, files=.05, wall=PLATES, mats=(None, STONE), over=.45)
        crown(k, a3(934), 934, r, 24, 6.5, 12, FLOOD, n=13, masts=4, high=38)
        if not k.far:
            slot(k, a3, z3, 5, .5, 848, 922, 2.0, FLOOD)
        wings = [((40, 112, -22, 20), 520, (1, 0)), ((-20, 24, 34, 108), 436, (0, 1)), ((-108, -40, -18, 24), 330, (-1, 0)), ((-24, 18, -106, -36), 236, (0, -1))]
        for i, (q, h, w) in enumerate(wings):
            e = [q[0] + (12 if w[0] < 0 else 2), q[1] - (12 if w[0] > 0 else 2), q[2] + (12 if w[1] < 0 else 2), q[3] - (12 if w[1] > 0 else 2)]
            m = [q[0] + (4 if w[0] < 0 else 1), q[1] - (4 if w[0] > 0 else 1), q[2] + (4 if w[1] < 0 else 1), q[3] - (4 if w[1] > 0 else 1)]
            bt, bz = mass(k, r, [(0, rect(*q)), (h * .62, rect(*m)), (h * .78, rect(*e)), (h, rect(*e))], wide=(5, 14), step=.9, files=.12, wall=(PIERS, PLATES)[i % 2], mats=(None, STONE, PIERS), over=.45)
            crown(k, rect(*e), h, r, 13, 2.8, 7, (ICE, None, TEAL, AMBER)[i], .22, (-w[0], -w[1]), n=8, masts=2, high=26)
            if k.far:
                continue
            j = {(1, 0): 1, (0, 1): 2, (-1, 0): 3, (0, -1): 0}[w]
            pips(k, bt, j, .1, .9, 100, h - 40, r, 26)
            storey(k, bt, j, .1, .9, h * .62 - 14, 4)
            slot(k, bt, bz, (j + 1) % 4, .7, h * .8, h - 12, 1.2, (FLOOD, ICE)[i % 2])
        root(k, soft(0, 0, 232, 228, 46, 1), r, 97)
        if k.far:
            return
        for z in (470, 560):
            storey(k, at, 5, .1, .9, z, 4)
        pips(k, a2, 5, .1, .9, 660, 810, r, 30)
        pips(k, a2, 1, .1, .9, 660, 810, r, 30)
        for x, y in o(24, 21, 5)[::2]:
            beacon(k, x, y, 958.6, k.by(.6, 1, 1))
