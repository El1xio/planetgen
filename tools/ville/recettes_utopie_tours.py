"""Style "utopie": ten more monuments, and four as wide as several blocks. Each is one idea of form, cast in pale
composite: a helix, blades that lean on one another, a cone cut by gardens, a bud, a turned stone, a moon in a
crescent, shards, a comb of fins, a road that climbs, a valley; then the great ones. All widest at the foot, finest at
the top. The words are those of recettes_utopie.py."""
import math
import random
from kit import BANDS, ENGINE, HULL, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, grown, lerp, rect, ring
from recettes_neon import board, laid, less
from recettes_utopie import AMBER, COLD, CORE, CYAN, GREEN, LEAVES, VIOLET, WARM, aerials, arc_bed, bed, blade, blob, claw, coarse, crownlights, cut, drum, field, gorge, halo, heart, hoop_of, life, link, lit, lodge, mouth, pad, pool, slab, street, tree, tube, tufts, wing


def tour1(k, p, s):
    """The helix: five ribs that wind a quarter of a turn round a core of light and draw together, rings of rooms
    hung between them, each a garden."""
    r, t = random.Random(s * 7 + 201), 860.0
    drum(k, 79, 92, t, r, trees=26, inner=58, lines=CYAN)
    n = k.by(5, 5, 4)
    for i in range(n):
        h = 860 - (0, 60, 24, 90, 44)[i]
        way = [(30, 74, 44, 20), (110, 73, 43, 20), (230, 60, 35, 16), (390, 46, 26, 12.5), (570, 33, 18, 9.5), (730, 21, 10, 6.5), (h - 1, 10, 1.6, 2.2)]
        claw(k, i * TAU / n, way, 7, (-.18, .18) if i == 0 else None, BANDS, bow=.25, steps=(30, 11, 3), twist=.0036, slits=[(.55, (COLD, CYAN)[i % 2], 110, h * .84)] if not k.far or i == 1 else [], armour=(r, 3, 120, 520))
    heart(k, 17, 90, 560, 0, 12, wide=1.2)
    with laid(k):
        if k.far:
            return
        for i, z in enumerate((168, 256, 348, 444, 540, 630)):
            R = (56, 48, 41, 34, 28, 21)[i]
            m = k.by(24, 9, 4)
            f = 8 if i < 4 else 4
            k.lathe([(R * .45, z - 5), (R - 3, z), (R, z + 1.6), (R - 1.6, z + 1.6), (R - 1.6, z + 1.6 + f), (R, z + 2.4 + f), (R - .6, z + 3.4 + f)] if k.near else [(R * .45, z - 5), (R, z + 1.6), (R, z + 3.4 + f)], m, [STONE, STONE, STONE, BANDS, STONE, STONE] if k.near else [STONE, BANDS], top=ROOF)
            less(k, -2)
            halo(k, R - .1, z + 1.2, m, k.by(.35, .5, .6), (WARM, CYAN)[i % 2])
            tufts(k, 0, 0, R * .66, R * .86, z + 3.4 + f, r, 12 if i < 4 else 5, (2.2, 3.6))
        crownlights(k, 0, 0, 560, 120, .9)
        for a in (.6, 2.5, 4.4):
            pad(k, 66 * math.cos(a), 66 * math.sin(a), 99, 9, 0, 7)


def tour2(k, p, s):
    """Three blades that lean on one another like cards, unequal, tied by bridges on which trees grow; the void between
    them glows."""
    r, t = random.Random(s * 5 + 202), 720.0
    drum(k, 94, 90, t, r, trees=30, inner=74, lines=WARM)
    for i, h in enumerate((720, 612, 520)):
        a = i * TAU / 3 + .5
        u, v = math.cos(a), math.sin(a)
        top = (3, 13, 22)[i]
        way = [(20, 60 * u, 60 * v, 92, 24), (120, 57 * u, 57 * v, 91, 24), (h * .42, lerp(60, top, .42) * u, lerp(60, top, .42) * v, 74, 19), (h * .70, lerp(60, top, .74) * u, lerp(60, top, .74) * v, 50, 13), (h * .9, lerp(60, top, .93) * u, lerp(60, top, .93) * v, 21, 7.5), (h - 1, top * u, top * v, 2, 2.4)]
        blade(k, way, a, 8, ((-.70, -.52), (.10, .26), None)[i], SHELL, PIERS, slits=[(.35, COLD, 110, h * .86), (-.3, WARM, 110, h * .6)][: k.by(2, 2, 1)], armour=(r, 14, 110, h * .62))
    with laid(k):
        k.lathe([(15, 89), (11, 260), (2, 470)], k.by(12, 6, 4), ENGINE)
        less(k, -2)
        lit(k, CORE + 4)
        if k.far:
            return
        for j, z in enumerate((176, 238, 300, 362, 420)):
            q = lerp(50, 20, z / 480)
            for i in range(3):
                if (i + j) % 3 == 2:
                    continue
                a, b = i * TAU / 3 + .5, (i + 1) * TAU / 3 + .5
                link(k, (q * math.cos(a), q * math.sin(a)), (q * math.cos(b), q * math.sin(b)), z, z + 6, 13, 10, line=(CYAN, WARM)[j % 2])
                for e in (.3, .5, .7) if k.near else ():
                    tree(k, lerp(q * math.cos(a), q * math.cos(b), e), lerp(q * math.sin(a), q * math.sin(b), e), z + 6 * e + 9.8, r.uniform(2.2, 3.4), r)
        for i in range(3):
            a = i * TAU / 3 + .5 + PI / 3
            pad(k, 78 * math.cos(a), 78 * math.sin(a), 98, 11, i, 8)


def tour3(k, p, s):
    """A ribbed cone cut three times by gardens open to the wind: between the cuts the ribs are walls of rooms, in
    the cuts they are bare and trees stand behind them."""
    r, t = random.Random(s * 11 + 203), 760.0
    drum(k, 79, 84, t, r, gardens=False, lines=GREEN)
    R = lambda z: 77 * (1 - (max(z, 60) - 60) / 760) ** 1.12 + 1.0
    n, m = k.by(30, 12, 8), k.by(18, 9, 5)
    cuts = [(84, 214), (246, 382), (414, 528), (560, 640)]
    with laid(k):
        for i, (z0, z1) in enumerate(cuts):
            q = k.by(4, 2, 1)
            prof = [(R(z0) * .93, z0 - .2)] + [(R(lerp(z0 + 5, z1 - 6, j / q)) * .985, lerp(z0 + 5, z1 - 6, j / q)) for j in range(q + 1)] + [(R(z1) * 1.03, z1 - 3), (R(z1) * 1.03, z1)]
            k.lathe(prof if not k.far else [prof[0], prof[-1]], n, [STONE] + [PIERS] * q + [STONE, STONE] if not k.far else PIERS, top=ROOF)
            less(k, -2) if i == 0 else None
            if not k.far:
                halo(k, R(z1) * 1.03, z1 - 1.5, n, k.by(.5, .6, .7), (GREEN, WARM)[i % 2])
                for j in range(k.by(3, 1, 0)):
                    z = lerp(z0, z1, (j + 1) / 4)
                    z = 4 * round(z / 4)
                    k.lathe([(R(z) * .97, z - 1.4), (R(z) + 1.3, z - .8), (R(z) + 1.3, z + .8), (R(z) * .97, z + 1.2)], n, STONE)
                    less(k, -1, -2)
        # The gardens in the cuts, a shaft up through them.
        k.lathe([(19, 80), (12, 640)], k.by(12, 6, 4), BANDS)
        less(k, -1, -2)
        for i, z in enumerate((214, 382, 528)):
            q = R(z)
            tufts(k, 0, 0, q * .45, q * .86, z, r, (26, 18, 10)[i], (3.6, 6.2))
            if k.near:
                for j in range(4):
                    a = j * PI / 2 + i
                    arc_bed(k, 0, 0, q * .5, q * .84, a, a + 1.1, z, 1.0, 5, r)
        # The spire.
        k.lathe([(R(640) * .8, 639.8), (R(690) * .72, 690), (4, 730), (0, 748)], k.by(16, 8, 4), [SHELL, HULL, SHELL])
        less(k, -1)
        crownlights(k, 0, 0, 745, 12, .6)
    for i in range(m):
        # Ribs, from the drum to the spire.
        a = TAU * i / m
        way = [(70, R(70) + 2.6, 6.4, 6)] + [(z, R(z) + lerp(2.6, 1.6, z / 700), lerp(6.4, 2.6, z / 700), lerp(6, 3, z / 700)) for z in (180, 330, 480, 610)] + [(692 if i % 3 else 730, 6 if i % 3 else 3.4, .8, 1.2)]
        claw(k, a, way, 3, None, SHELL, HULL if i % 6 == 0 else SHELL, steps=(16, 6, 2), bow=.5, slits=[(0, GREEN, 90, 620)] if i % 6 == 3 and k.near else [])
        if k.far:
            less_ = k.laid[-1]
            less_.f = less_.f[: len(less_.f) - 1]


def tour4(k, p, s):
    """A bud: petals in three rounds, each round higher and closer than the last, their tips just turned; what is
    between them is light."""
    r, t = random.Random(s * 13 + 204), 600.0
    drum(k, 69, 86, t, r, trees=10, inner=60, lines=AMBER)
    rounds = [(5, 262, 66, 60, .0), (5, 422, 56, 46, TAU / 10), (3, 596, 41, 50, .35)] if not k.far else [(3, 262, 66, 106, .0), (3, 596, 46, 62, .35)]
    for j, (n, h, R, w, a0) in enumerate(rounds):
        for i in range(n):
            hi = h - 26 * i if h > 500 else h * (1 - .05 * (i % 3))
            way = [(30, R, w, 16), (70 + 40 * j, R + .5, w * 1.0, 16), (hi * .55, R * .90, w * .92, 13), (hi * .78, R * .70, w * .64, 9.5), (hi * .93, R * .50, w * .28, 6), (hi, R * .40, 1.2, 1.6)]
            claw(k, a0 + i * TAU / n, way, 9, (-.10, .10) if (i + j) % 3 == 0 else None, BANDS if j else PIERS, bow=.42, hollow=.1, steps=(16, 6, 2 + j), slits=[(.72, COLD, 100, hi * .86)] if j and not k.far else [], armour=(r, 3, 104, hi * .6))
    if k.far:
        return
    heart(k, 21, 85, 400, 2, 14, wide=1.3)
    with laid(k):
        for z, R in ((200, 45), (330, 34), (430, 22)):
            m = k.by(20, 9, 4)
            k.lathe([(R * .5, z - 5), (R, z), (R, z + 2)], m, [STONE, STONE], top=ROOF)
            less(k, -2)
            halo(k, R, z + 1, m, k.by(.4, .5, .6), AMBER)
            tufts(k, 0, 0, R * .74, R * .92, z + 2, r, 14, (2.0, 3.2))
        crownlights(k, 0, 0, 400, 120, .8)


def tour5(k, p, s):
    """A stone turned on itself: four faces that wind a quarter of a turn from the foot to a point, an edge of ochre, a
    long wound of light in one face, gardens where it was cut."""
    r, t = random.Random(s * 17 + 205), 900.0
    drum(k, 59, 88, t, r, trees=10, inner=53, lines=COLD)
    W = lambda z: 96 * (1 - z / 1005) ** 1.18 + .4
    turn = lambda z: 2.5 * (z / 900) ** .85 + .3
    m = k.by(4, 2, 1)

    def outline(z, e=0.0):
        w, a = W(z) / 2 - e, turn(z)
        o = []
        for q in range(4):
            c, d = [(math.cos(a + (q + f) * PI / 2 - PI / 4) * w * 1.3, math.sin(a + (q + f) * PI / 2 - PI / 4) * w * 1.3) for f in (0, 1)]
            # (Each face a little hollow, each edge planed.)
            for i in range(m + 1):
                f = lerp(.09, .91, i / m)
                b = 1 - .24 * math.sin(PI * f) * (0 if k.far else 1)
                o.append(((c[0] + (d[0] - c[0]) * f) * b, (c[1] + (d[1] - c[1]) * f) * b))
        return o
    zs = [20, 88, 140] + [lerp(140, 899, i / k.by(28, 10, 4)) for i in range(1, k.by(28, 10, 4) + 1)]
    n = 4 * (m + 1)
    with laid(k):
        edges = {m: HULL, 3 * m + 2: HULL}
        k.loft([(outline(z), z) for z in zs], SHELL, STONE, TRIM, (1,), None, edges)
        less(k, -2)
        if not k.far:
            # Belts of rooms cut round it, their floors standing out.
            for i, z in enumerate((140, 206, 292, 330, 436, 548, 640)):
                h = (40, 16, 12, 40, 28, 16, 20)[i]
                q = max(2, h // 8)
                k.loft([(outline(z + h * j / q, -1.4), z + h * j / q) for j in range(q + 1)], BANDS, TRIM, TRIM, (1,))
                less(k, -1, -2)
                for j in range(int(h / 4) + 1) if k.near else (0, int(h / 4)):
                    if j % 2 == 0 or j == int(h / 4):
                        o = outline(z + 4 * j, -2.9)
                        k.loft([(o, z + 4 * j - .6), (o, z + 4 * j + .6)], STONE, STONE, STONE)
        # The wound: a line of light that follows a face up, its lips.
        for q, colour in ((0, COLD), (2, WARM)):
            way = []
            for z in zs[1:]:
                o = outline(z, -1.7)
                i = q * (m + 1) + m // 2
                way.append((lerp(o[i][0], o[i + 1][0], .5), lerp(o[i][1], o[i + 1][1], .5), z))
            way = [w for w in way if w[2] < (760 if q == 0 else 520)]
            if k.far:
                way = way[::2]
            for a, b in zip(way, way[1:]):
                tube(k, a, b, k.by(.8, 1.0, 1.5), colour)
        if k.far:
            return
        for i in range(k.by(5, 2, 0)):
            # Gardens on ledges, up the ochre edge.
            z = 210 + 96 * i * k.by(1, 2, 1)
            o = outline(z, -1)
            x, y = o[m]
            a = math.atan2(y, x)
            q = math.hypot(x, y)
            c = [(math.cos(a) * (q - 7) - math.sin(a) * e, math.sin(a) * (q - 7) + math.cos(a) * e) for e in (-9, 9)]
            d = [(math.cos(a) * (q + 4.5) - math.sin(a) * e, math.sin(a) * (q + 4.5) + math.cos(a) * e) for e in (-6, 6)]
            slab(k, [c[0], d[0], d[1], c[1]], z - 3, z, STONE, ROOF, .4, 1.6, True)
            for e in (-3.4, .4, 3.8):
                tree(k, math.cos(a) * (q + 1.4) - math.sin(a) * e, math.sin(a) * (q + 1.4) + math.cos(a) * e, z, r.uniform(1.7, 2.6), r)
        for a in (.4, 2.5, 4.6):
            pad(k, 50 * math.cos(a), 50 * math.sin(a), 96, 8, 1, 7)


def tour6(k, p, s):
    """A crescent that holds a moon: two horns of shell, one high, one low, a globe of light held between them by
    hoops; the back of the crescent is a wall of rooms."""
    r, t = random.Random(s * 19 + 206), 700.0
    drum(k, 49, 86, t, r, trees=12, inner=36, lines=VIOLET)
    way = [(20, 41, 80, 40), (120, 41, 79, 38), (240, 37, 68, 29), (380, 33, 54, 21), (520, 27, 36, 14), (640, 17, 15, 8), (699, 9, 1.2, 1.6)]
    claw(k, PI / 2, way, 11, (.42, .62), BANDS, bow=.8, hollow=.3, slits=[(-.4, COLD, 110, 610), (0, WARM, 110, 420)] if not k.far else [(-.2, COLD, 110, 610)], armour=(r, 18, 106, 470))
    claw(k, -PI / 2 + .2, [(20, 38, 62, 24), (110, 38, 60, 24), (200, 34, 46, 18), (290, 28, 27, 12), (350, 22, 1.4, 2)], 9, (-.14, .14), PIERS, bow=.6, hollow=.2, slits=[(.55, COLD, 100, 310)] if not k.far else [], armour=(r, 8, 100, 230))
    with laid(k):
        z, R = 268, 15
        m, q = k.by(16, 8, 4), k.by(8, 4, 2)
        k.lathe([(R * math.sin(PI * j / q), z - R * math.cos(PI * j / q)) for j in range(q + 1)], m, ENGINE, (0, -3))
        lit(k, CORE + 5)
        if k.far:
            return
        hoop_of(k, 0, -3, z, 21, 1.5, 32, STONE, VIOLET)
        hoop_of(k, 0, -3, z, 24.5, 1.1, 36, HULL, COLD, True)
        for a in (.0, PI):
            k.bar((21 * math.cos(a), -3, z), (26 * math.cos(a), 16, z + 6), 1.6, 1.6, STONE)
        k.bar((0, -24, z), (0, -31, z - 10), 1.8, 1.8, STONE)
        for i, z in enumerate((150, 196, 330, 392, 452)):
            # Decks that lean out of the back wall into the hollow.
            w = (24, 21, 17, 14, 11)[i]
            y1 = (26, 26, 25, 23, 21)[i]
            o = [(-w, y1), (-w * .6, y1 - w * .7), (w * .6, y1 - w * .7), (w, y1)]
            slab(k, o, z - 3, z, STONE, ROOF, .4, 2, True)
            k.box(-w * .8, w * .8, y1 - 4, y1 + 2, z - .1, z + 6, BANDS, ROOF)
            for e in (-.5, 0, .5) if k.near else (0,):
                tree(k, e * w, y1 - w * .5, z, r.uniform(1.8, 2.8), r)
        pad(k, 38, 0, 94, 8, 0, 8)


def tour7(k, p, s):
    """Shards: five prisms of composite that stand close, each cut aslant, a deep joint of light between them, the
    highest edged with ochre."""
    r, t = random.Random(s * 23 + 207), 480.0
    base = cut(-52, 52, -52, 52, 16, 16, 16, 16)
    gorge(k, base, 82, t, 1, body=True)
    shards = [([(-24, -30), (6, -34), (16, -8), (4, 10), (-22, 4)], 440, .55, (1.0, -.2)), ([(8, 12), (19, -8), (44, -14), (46, 18), (22, 32)], 352, .60, (-.8, .5)), ([(-26, 7), (2, 13), (16, 34), (-8, 46), (-36, 32)], 276, .66, (.4, -.9)), ([(-47, -26), (-27, -34), (-25, 2), (-38, 24), (-48, 10)], 204, .72, (.9, .2)), ([(9, -36), (34, -46), (46, -34), (42, -17), (18, -11)], 160, .8, (-.5, .8))]
    with laid(k):
        for i, (o, h, f, (dx, dy)) in enumerate(shards):
            cx, cy = sum(x for x, _ in o) / 5, sum(y for _, y in o) / 5
            cxt, cyt = cx * .55, cy * .55
            at = lambda z, e=0.0: [(lerp(cx, cxt, z / h) + (x - cx) * lerp(1, f, z / h), lerp(cy, cyt, z / h) + (y - cy) * lerp(1, f, z / h)) for x, y in (grown(o, e) if e else o)]
            wall = (SHELL, PLATES, SHELL, PIERS, PLATES)[i]
            # (Straight up to where the cut begins, then the slope.)
            top, cutz = at(h), h * .80
            d = [(x - cx) * dx + (y - cy) * dy for x, y in top]
            lo, hi = min(d), max(d)
            zt = [lerp(h, cutz + 2, (e - lo) / (hi - lo)) for e in d]
            tops = [at(z)[j] for j, z in enumerate(zt)]
            v = [(x, y, 80) for x, y in at(80)] + [(*q, z) for q, z in zip(tops, zt)]
            fs = [((j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j), wall, 0, None) for j in range(5)] + [((5, 6, 7, 8, 9), (PLATES, SHELL)[i % 2], 0, None), ((4, 3, 2, 1, 0), TRIM, 0, None)]
            k.put(v, fs)
            less(k, -1)
            if k.far:
                continue
            for j in range(5):
                a, b = v[j], v[5 + j]
                n = (at(80, 1.0)[j][0] - a[0], at(80, 1.0)[j][1] - a[1])
                l = math.hypot(*n) or 1
                e = .5 / l
                if i == 0 and j == 1 or i == 1 and j == 2:
                    k.bar((a[0], a[1], a[2]), b, 3.2, 3.2, HULL)
                    less(k, 0, 1)
                elif (i + j) % 3 == 0:
                    tube(k, (a[0] + n[0] * e, a[1] + n[1] * e, 90), (b[0] + n[0] * e, b[1] + n[1] * e, b[2] - 6), k.by(.45, .6, .8), (COLD, WARM)[i % 2])
            # Belts of rooms under ledges, here and there; plates laid on the faces.
            for _ in range(k.by(11, 3, 0)):
                j = r.randrange(5)
                z = 4 * round(r.uniform(96, cutz - 40) / 4)
                a, b = at(z)[j], at(z)[(j + 1) % 5]
                l = math.dist(a, b)
                if l < 13:
                    continue
                with k.wall(a, b):
                    u = r.uniform(.06, .3) * l
                    lodge(k, u, u + l * r.uniform(.4, .6), z, z + 4 * r.choice((2, 3, 5)), r.uniform(1.8, 3.2), r.choice((BANDS, BANDS, PIERS)), r, r.choice((None, WARM)))
        if k.far:
            return
        for a, b in (((6, 11, 84), (4, 11, 300)), ((17, -9, 84), (12, -5, 280)), ((-25, 5, 84), (-15, 3, 230)), ((-26, -16, 84), (-19, -10, 180))):
            tube(k, a, b, k.by(1.4, 1.6, 2), AMBER)
        for q in (cut(-48, -40, -48, -38, 2), cut(30, 47, 30, 47, 4), cut(-50, -42, 20, 40, 2)):
            bed(k, q, 82, r, 1.0, 5, 3, (2.0, 3.2))
        life(k, base, 82, r, 14)


def tour8(k, p, s):
    """A comb of fins set in a round, each cut on a curve like the pipes of an organ, light down in every gap; what
    is inside is a shaft of rooms with a garden on its head."""
    r, t = random.Random(s * 29 + 208), 520.0
    drum(k, 64, 84, t, r, gardens=False, lines=CYAN)
    n = k.by(22, 14, 9)
    with laid(k):
        k.lathe([(38, 83.8), (31, 240), (23, 372), (18, 392)] if not k.far else [(38, 83.8), (18, 392)], k.by(22, 10, 5), [PIERS, BANDS, STONE], top=ROOF)
        less(k, -2)
    for i in range(n):
        a = TAU * i / n
        h = 300 + 218 * (.5 + .5 * math.cos(a - .6)) ** 1.5
        R = lambda z, h=h: 61 * (1 - .74 * max(0, (z - 90) / 430) ** 1.25)
        d = lambda z: lerp(24, 6, min(1, z / 480))
        w = 6.0
        q = k.by(9, 4, 1)
        zs = [lerp(80, h * .86, j / q) for j in range(q + 1)]
        with laid(k), k.at(0, 0, 0, a):
            rings = [(rect(R(z) - d(z), R(z), -w / 2 * lerp(1, .55, z / 500), w / 2 * lerp(1, .55, z / 500)), z) for z in zs]
            z = h
            rings.append((rect(R(z) - 3, R(z) - 1.2, -.6, .6), z))
            k.loft(rings, SHELL if i % 4 else STONE, STONE, TRIM, (0,), None, {1: HULL} if i % 11 == 0 else None)
            less(k, -2)
            if k.far:
                less(k, -1)
                continue
            b = PI / n
            z1 = h * .74
            g = lambda z: (((R(z) - d(z) * .55) * math.cos(b)), (R(z) - d(z) * .55) * math.sin(b), z)
            way = [g(lerp(86, z1, j / k.by(3, 1, 1))) for j in range(k.by(3, 1, 1) + 1)]
            for e, f in zip(way, way[1:]):
                tube(k, e, f, k.by(.6, .8, 1), (CYAN, COLD)[i % 2])
            if k.near:
                # A tie to the next, a ledge with something green on it.
                for j in range(3):
                    z = 124 + 62 * j + 14 * (i % 3)
                    if z < h * .7:
                        x = R(z) - d(z) * .4
                        e = x * math.tan(b)
                        k.box(x - 3.6, x + .6, 0, 2 * e, z, z + 1.2, STONE, ROOF)
                        if (i + j) % 2:
                            blob(k, x - 1.2, e, z + 1.1, z + 4.6, 1.9, 6, r)
    with laid(k):
        if k.far:
            return
        tufts(k, 0, 0, 7, 15, 392, r, 9, (2.4, 3.6))
        for z in (150, 226, 302):
            halo(k, lerp(35, 26.5, (z - 150) / 152) + .4, z, k.by(22, 10, 4), .6, WARM)


def tour9(k, p, s):
    """The road that climbs: a ramp planted all along that winds up a hollow tower, three times round, houses under
    it; in the hollow a thread of light and a pool."""
    r, t = random.Random(s * 31 + 209), 360.0
    n = k.by(28, 14, 8)
    with k.heap("body"):
        o = ring(0, 0, 88, n)
        if k.far:
            k.loft([(o, -.35 * t), (o, 0), (o, 74)], [UNDER, PIERS], ROOF, TRIM)
        else:
            k.loft([(o, -.35 * t), (o, 0), (grown(o, 0), 30), (grown(o, -3), 30), (grown(o, -3), 58), (o, 62), (o, 72), (grown(o, -1.4), 74)], [UNDER, PIERS, STONE, BANDS, TRIM, STONE, STONE], ROOF, TRIM, (1,))
    turns = 3.0
    m = k.by(66, 27, 12)
    w = lambda q: lerp(26, 9, q)
    R = lambda q: lerp(86, 24, q ** .92)
    H = lambda q: lerp(84, 330, q)
    with laid(k):
        # A wedge of houses and road, all in one: section by section.
        v, f = [], []
        for i in range(m + 1):
            q = i / m
            a = -TAU * turns * q
            x, y, z, d = math.cos(a), math.sin(a), H(q), lerp(80 / 1.18, 46, q)
            z0 = max(73.8, z - lerp(66, 40, q))
            for R_, zz in ((R(q) - 2.4, z0), (R(q) - 2.4, z - 6), (R(q), z - 4), (R(q), z), (R(q) - w(q), z), (R(q) - w(q), z0)):
                v.append((R_ * x, R_ * y, zz))
        up = 0.0
        for i in range(m):
            l = math.dist(v[6 * i + 3], v[6 * i + 9])
            for j, mat in enumerate((BANDS, TRIM, STONE, ROOF, PIERS)):
                c = (6 * i + j, 6 * i + j + 1, 6 * i + j + 7, 6 * i + j + 6)
                uv = [(up, v[c[0]][2]), (up, v[c[1]][2]), (up + l, v[c[2]][2]), (up + l, v[c[3]][2])] if j != 3 else [(v[e][0], v[e][1]) for e in c]
                f.append((c, mat, 1, uv))
            up += l
        f += [((5, 4, 3, 2, 1, 0), STONE, 0, None), (tuple(6 * m + j for j in range(6)), STONE, 0, None)]
        # (Its underside, for the count only.)
        f += [((6 * i + 5, 6 * i, 6 * i + 6, 6 * i + 11), TRIM, 0, None) for i in range(m)]
        k.put(v, f)
        if k.far:
            k.lathe([(5, 73), (3, 340)], 4, ENGINE)
            less(k, -1, -2)
            lit(k, CORE + 1)
            blade(k, [(300, 23, 0, 11, 6), (330, 18, 0, 8, 4.5), (359, 9, 0, .8, 1)], 0, 2, None, steps=(1, 1, 2))
            return
        q_ = 6
        for i in range(0, m, 1):
            q, q1 = i / m, (i + 1) / m
            a, b = v[q_ * i + 3], v[q_ * i + 9]
            # Its outer edge: a kerb, light under it, leaves that hang.
            tube(k, (a[0] * 1.004, a[1] * 1.004, a[2] - 4.4), (b[0] * 1.004, b[1] * 1.004, b[2] - 4.4), k.by(.3, .45, .6), WARM)
            if k.near:
                k.bar((a[0] * .992, a[1] * .992, a[2] + .5), (b[0] * .992, b[1] * .992, b[2] + .5), .5, 1.3, STONE)
                less(k, 0, 1)
            if i % 3 and k.near or i % 4 == 1:
                zz = (a[2] + b[2]) / 2
                g = lambda p, e: (p[0] * (1 - e / math.hypot(p[0], p[1])), p[1] * (1 - e / math.hypot(p[0], p[1])))
                o = [g(a, w(q) * .10 + 1), g(b, w(q) * .10 + 1), g(b, w(q) * .46), g(a, w(q) * .46)][::-1]
                if k.near:
                    k.loft([(o, min(a[2], b[2]) - .5), (o, zz + 1.3)], STONE, TRIM, TRIM)
                    less(k, -2)
                    lit(k, LEAVES, -1)
                c = ((o[0][0] + o[2][0]) / 2, (o[0][1] + o[2][1]) / 2)
                if i % 3 == 1 or not k.near:
                    tree(k, *c, zz + 1.2, lerp(4.2, 2.0, q) * r.uniform(.8, 1.1), r)
        heart(k, 5.5, 73.8, 352 - 12, 1, 10, cage=False)
        pool(k, ring(0, 0, 17, k.by(20, 10, 6)), 74, 1, .8)
        claw(k, 0.0, [(290, 24.5, 18, 6), (322, 20, 14, 5), (345, 14, 8, 3), (359, 8.6, .8, .8)], 7, (-.2, .2), SHELL, steps=(9, 4, 2))


def tour10(k, p, s):
    """A valley cut in a hill: two arms of terraces that rise round a lawn and a long water, their highest corner a
    prow; between their backs a bridge of rooms."""
    r, t = random.Random(s * 37 + 210), 320.0
    o = cut(-98, 98, -98, 98, 26, 26, 16, 16)
    gorge(k, o, 76, t, 2, body=True)
    m = k.by(9, 7, 4)
    with laid(k):
        for side, top in ((-1, 316), (1, 232)):
            for i in range(m):
                q, q1 = i / m, (i + 1) / m
                z0, z1 = lerp(76, top - 26, q ** 1.05), lerp(76, top - 26, q1 ** 1.05)
                # Each step shorter towards the open side and thinner towards the valley.
                x0, x1 = lerp(26, 50, q), lerp(96, 78, q)
                y0, y1 = lerp(-84, 46, q ** .85), lerp(94, 84, q)
                a = [(x0 + 4, y0), (x1 - 12, y0 - 6 * (1 - q)), (x1, y0 + 14), (x1, y1 - 12), (x1 - 10, y1), (x0 - 6 * (1 - q), y1), (x0 - 2, y0 + 16)]
                if side < 0:
                    a = [(-x, y) for x, y in reversed(a)]
                if k.far:
                    k.loft([(coarse(a, 24), z0 - .5), (coarse(a, 24), z1)], BANDS, ROOF, TRIM)
                    less(k, -2)
                    continue
                wing(k, a, z0 - .3, z1, (3, 1, 2, 3, 0, 1, 3, 2, 1)[i], r=r, trails=((0, 6) if side > 0 else (6, 0)) if k.near else (), rim=i == m - 1)
                if i < m - 1:
                    y2 = lerp(-84, 46, q1 ** .85)
                    e = y2 - y0
                    if e > 7:
                        b = [(x0 + 8, y0 + 3), (x1 - 13, y0 + 1), (x1 - 9, y0 + 8), (x1 - 9, y2 - 8), (x0 + 6, y2 - 2)]
                        if side < 0:
                            b = [(-x, y) for x, y in reversed(b)]
                        if (i + (side > 0)) % 4 == 2:
                            pool(k, b, z1, .9, .7)
                        else:
                            bed(k, b, z1, r, .9, 6, 3, (2.4, 4.0))
        if k.far:
            k.box(-46, 46, 58, 76, 150, 170, BANDS, ROOF)
            blade(k, [(200, -64, 60, 34, 12), (280, -63, 66, 20, 8), (319, -62, 70, 1.5, 1.5)], -PI / 2, 2, None, steps=(1, 1, 1))
            return
        # The floor of the valley.
        pool(k, cut(-9, 9, -84, 20, 3), 76, 1.0, .8)
        for x in (-19.5, 12.5):
            bed(k, rect(x, x + 7, -84, 40), 76, r, .9, 12, 6, (2.0, 3.2))
        field(k, 0, 53, 30, 20, 76.1, 0, k.near, 6)
        for z in (118, 164):
            link(k, (-34, 74 if z > 120 else 40), (34, 74 if z > 120 else 40), z, z, 17, 12, line=(CYAN, WARM)[z > 120])
            for e in (-20, -7, 7, 20) if k.near else ():
                tree(k, e, 74 if z > 120 else 40, z + 11.8, r.uniform(2.4, 3.6), r)
        blade(k, [(180, -64, 56, 44, 13), (240, -63.5, 61, 33, 10), (285, -63, 66, 18, 7), (319, -62, 71, 1.5, 1.2)], -PI / 2 - .2, 7, (-.18, .18), slits=[(.5, COLD, 200, 300)], steps=(12, 5, 2))
        pad(k, 64, 66, 214, 12, 0, 7)
        aerials(k, -66, 76, 290, 24, r)
        with k.wall((-20, -97.6), (20, -97.6)):
            mouth(k, 6, 34, 50, 62, r, 1.6, .4)


# ---- As wide as several blocks ----

def large1(k, p, s):
    """Five claws of unequal height, wide as houses, that close round a garden and a core of light: the one everybody
    draws when asked for the city."""
    r, t = random.Random(s * 41 + 301), 620.0
    drum(k, 128, 88, t, r, trees=40, inner=100, n=36, lines=WARM)
    hs = (620, 498, 566, 440, 530) if not k.far else (620, 566, 498)
    n = len(hs)
    for i, h in enumerate(hs):
        g = 1 if not k.far else 1.55
        a = i * TAU / n + .3
        f = h / 620
        way = [(20, 119, 104 * g, 40), (90, 120, 106 * g, 41), (190 * f, 109, 96 * g, 36), (310 * f, 89, 76 * g, 28), (430 * f, 69, 51 * g, 20), (540 * f, 54, 24 * g, 11), (h - 1, 45, 2, 2.4)]
        claw(k, a, way, 11, ((-.16, .06), None, (.30, .46), None, (-.14, .0))[i], BANDS, bow=.36, hollow=.3, slits=[(-.62, COLD, 110, h * .8), (.62, WARM, 110, h * .62)] if not k.far else [(.3, COLD, 120, h * .8)] if i == 1 else [], armour=(r, 13, 108, h * .66), steps=(24, 8, 3))
    heart(k, 32, 87, 330, 0, 18, wide=1.25)
    with laid(k):
        if k.far:
            return
        crownlights(k, 0, 0, 345, 60, 1.0)
        for j, (z, R) in enumerate(((168, 62), (238, 50), (300, 42))):
            m = k.by(28, 10, 5)
            k.lathe([(R * .55, z - 7), (R - 4, z - 1), (R, z + 1), (R - 2, z + 1), (R - 2, z + 9), (R, z + 10), (R, z + 12)] if k.near else [(R * .55, z - 7), (R, z + 1), (R, z + 12)], m, [STONE, STONE, STONE, BANDS, STONE, STONE] if k.near else [STONE, BANDS], top=ROOF)
            less(k, -2)
            halo(k, R - .2, z + .4, m, k.by(.45, .6, .7), (CYAN, WARM, CYAN)[j])
            tufts(k, 0, 0, R * .72, R * .9, z + 12, r, 16, (3.0, 4.8))
        for i, h in enumerate(hs):
            a = i * TAU / n + .3
            for j, z in enumerate((168, 238, 300)):
                if (i + j) % 2 == 0:
                    q = (88, 76, 64)[j]
                    link(k, (40 * math.cos(a), 40 * math.sin(a)), (q * math.cos(a), q * math.sin(a)), z, z, 13, 10, line=(WARM, CYAN)[j % 2])
            b = a + PI / n
            pad(k, 105 * math.cos(b), 105 * math.sin(b), 98, 14, i % 3, 10)


def large2(k, p, s):
    """A mountain of slabs: great bevelled masses heaped from four sides towards a peak that is split; in the split,
    from the ground to the sky, light; on every step a park."""
    r, t = random.Random(s * 43 + 302), 460.0
    o = cut(-146, 146, -146, 146, 44, 44, 44, 44)
    gorge(k, o, 78, t, 0, body=True)
    m = k.by(8, 7, 4)
    tops = []
    with laid(k):
        for side in (-1, 1):
            peak = (404, 318)[side > 0]
            for i in range(m):
                q, q1 = i / m, (i + 1) / m
                z0, z1 = lerp(78, peak, q ** 1.12), lerp(78, peak, q1 ** 1.12)
                x1 = lerp(142, 40, q ** .9)
                y = lerp(138, 40, q ** .86)
                sh = 16 * math.sin(i * 1.9 + side) * (1 - q)
                x0 = lerp(9, 7, q)
                a = [(x0, -y + sh), (x1 * .62, -y + sh), (x1, -y * .5 + sh), (x1, y * .55 + sh), (x1 * .6, y + sh), (x0, y + sh)]
                lim = lambda x, y: (x, max(-146, min(146, y)))
                a = [lim(*c) for c in a]
                if side < 0:
                    a = [(-x, y) for x, y in reversed(a)]
                if k.far:
                    k.loft([(coarse(a, 30), z0 - .5), (coarse(a, 30), z1)], (BANDS, PIERS)[i % 2], ROOF, TRIM)
                    less(k, -2)
                    continue
                wing(k, a, z0 - .3, z1, (1, 3, 0, 1, 3, 0, 1, 2)[i], r=r, trails=(i % 6, (i + 2) % 6), rim=False)
                tops.append((a, z1, side, i))
            # The horn of each peak.
            claw(k, 0 if side > 0 else PI, [(peak - 70, 44, 84, 24), (peak - 20, 37, 62, 18), (peak + 24, 27, 30, 11), (peak + 55, 18, 2, 2)], 9, (-.14, .14) if side < 0 else None, PIERS, bow=.3, hollow=0, steps=(12, 5, 2), slits=[(.5, COLD, peak - 60, peak + 30)] if not k.far else [])
        # The split.
        zz = [(80, 128), (160, 104), (240, 74), (318, 44)]
        for (z0, y0), (z1, y1) in zip(zz, zz[1:]):
            if k.far and z0 != 80:
                continue
            if k.far:
                z1, y1 = 318, 44
            for t_ in (-1, 1):
                with k.wall(*(((-9, -y0 + 6), (9, -y0 + 6)) if t_ < 0 else ((9, y0 - 6), (-9, y0 - 6)))):
                    d = (y0 - y1)
                    board(k, (0, z0, 0), (18, 0, 0), (0, z1 - z0, -d), 4, 8 + 6, (18, math.hypot(z1 - z0, d)), 1.0)
                    less(k, *range(1, 6))
        if k.far:
            return
        for a, z, side, i in tops:
            # Parks on what the next step leaves free.
            nxt = next((b for b, _, sd, j in tops if sd == side and j == i + 1), None)
            if nxt is None:
                continue
            n = len(a)
            for j in range(n):
                p0, p1 = a[j], a[(j + 1) % n]
                l = math.dist(p0, p1)
                nx, ny = (p1[1] - p0[1]) / l, (p0[0] - p1[0]) / l
                if l < 24 or abs(nx) > .99 and abs(p0[0]) < 12:
                    continue
                mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
                free = min(34, min((mid[0] - x) * nx + (mid[1] - y) * ny for x, y in nxt))
                if free < 8:
                    continue
                g = lambda u, d: (lerp(p0[0], p1[0], u) - nx * d, lerp(p0[1], p1[1], u) - ny * d)
                e = (i * 3 + j + (side > 0)) % 7
                if e == 2 and free > 17:
                    pad(k, *g(.5, free / 2), z + 4, min(14, free * .42), j % 3, 3.9)
                elif e == 4 and l > 40 and free > 15:
                    with k.at(*g(.5, free * .52), 0, math.atan2(p1[1] - p0[1], p1[0] - p0[0])):
                        field(k, 0, 0, min(l * .7, 52), free * .62, z + .1, 0, False, 0)
                elif k.near or (i + j) % 2:
                    q = [g(.10, 2.6), g(.90, 2.6), g(.84, free - 2.4), g(.16, free - 2.4)]
                    (pool if e == 5 else lambda k, o, z, w, h: bed(k, o, z, r, 1.0, int(l * free / 260) + 1, 0, (3.4, 5.6)))(k, q, z, 1.0, .9)
        for i in range(k.by(5, 2, 0)):
            z = 128 + 44 * i * k.by(1, 2, 1)
            k.box(-11, 11, -9 + 14 * (-1) ** i, 9 + 14 * (-1) ** i, z, z + 9, BANDS, ROOF)
            k.box(-11, 11, -10 + 14 * (-1) ** i, 10 + 14 * (-1) ** i, z - 1.4, z + .1, STONE, STONE)
        if k.near:
            street(k, o, 10, 62, r, 1.6, (WARM, CYAN))


def large3(k, p, s):
    """Three in an L, one low house in its angle: a sail of eight hundred metres, a second that looks at it, a round
    of terraces between them, gardens on the fourth."""
    r, t = random.Random(s * 47 + 303), 820.0
    o = cut(-136, 136, -136, 136, 20, 20, 60, 20)
    gorge(k, o, 72, t, 3, body=True)
    with laid(k):
        # Shoulders of the three.
        for i, (x, y, w, z) in enumerate(((-66, -66, 68, 118), (68, -70, 62, 104), (-70, 68, 62, 98))):
            q = cut(x - w, x + w, y - w, y + w, 18, 18, 18, 18)
            if k.far:
                k.loft([(coarse(q, 30), 71.5), (coarse(q, 30), z)], PIERS, ROOF, TRIM)
                less(k, -2)
            else:
                wing(k, q, 71.7, z, (0, 3, 1)[i], r=r, trails=(i, i + 3, 7), rim=False)
    # The sail: two halves of a lens, one slid past the other.
    for i, (h, dx) in enumerate(((820, 0), (690, 1))):
        f = h / 820
        c = (-66 + (4, -4)[i], -66 + (-4, 4)[i])
        way = [(60, 30, 112, 30), (150, 30, 110, 29), (300 * f, 27, 92, 25), (470 * f, 21, 66, 19), (640 * f, 14, 38, 13), (760 * f, 8.5, 15, 7), (h - 1, 4.5, 1.6, 2)]
        claw(k, -3 * PI / 4 + i * PI, way, 11, (-.86, -.68) if i == 0 else (.30, .42), PIERS, bow=.42, hollow=0, c=c, slits=[(-.35, COLD, 126, h * .84), (.2, WARM, 126, h * .55)] if not k.far else [(0, COLD, 126, h * .8)], armour=(r, 7, 124, h * .62), steps=(24, 8, 3))
    # The second: a blade that looks at it.
    for i, (h, e) in enumerate(((520, 0), (420, 24)) if not k.far else ((520, 0),)):
        blade(k, [(60, 74 + e * .4, -76 + e, 74, 26), (140, 74 + e * .4, -76 + e, 72, 25), (h * .55, 73 + e * .4, -75 + e * .9, 54, 19), (h * .82, 71 + e * .3, -73 + e * .7, 27, 11), (h - 1, 69 + e * .3, -71 + e * .6, 1.6, 2)], -PI / 2 + .35, 8, (.44, .62) if i == 0 else None, SHELL, SHELL, slits=[(-.2, COLD, 110, h * .86)] if not k.far else [], armour=(r, 4, 110, h * .6))
    with laid(k):
        # The third: rounds of terraces.
        m = k.by(7, 6, 2)
        n = k.by(26, 10, 6)
        for i in range(m):
            q = i / m
            z0, z1 = lerp(98, 292, q), lerp(98, 292, (i + 1) / m)
            R = lerp(54, 18, q ** .9)
            c = (-72 + 3 * math.sin(i * 2.1), 70 + 3 * math.cos(i * 1.7)) if not k.far else (-72, 70)
            ro = [(c[0] + x, c[1] + y) for x, y in ring(0, 0, R, n)]
            if k.far:
                k.loft([(ro, z0 - .5), (ro, z1)], BANDS, ROOF, TRIM)
                less(k, -2)
                continue
            k.lathe([(R - 2.4, z0 - .3), (R - 2.4, z1 - 7), (R, z1 - 4), (R, z1), (R - .7, z1), (R - .7, z1 - .8)] if k.near else [(R - 2.4, z0 - .3), (R - 2.4, z1 - 6), (R, z1 - 4), (R, z1)], n, [BANDS, TRIM, STONE, STONE, STONE] if k.near else [BANDS, TRIM, STONE], c, top=ROOF)
            less(k, -2)
            if i % 2 == 0:
                halo(k, R, z1 - 2, n, k.by(.35, .5, .6), WARM, c)
            tufts(k, *c, R - 5, R - 2.4, z1 - .8 if k.near else z1, r, 14 - i, (2.2, 3.4))
        if k.far:
            return
        crownlights(k, -72, 70, 290, 40, .8)
        # The fourth, low: a park with a pad and a long water.
        pool(k, cut(26, 60, 18, 44, 6, 6, 6, 6), 72, 1.2, .9)
        bed(k, cut(16, 68, 52, 118, 8, 8, 20, 8), 72, r, 1.2, 16, 4, (3.4, 5.4))
        bed(k, cut(74, 126, 14, 40, 8, 8, 8, 8), 72, r, 1.2, 9, 3, (3.4, 5.4))
        pad(k, 92, 66, 82, 18, 0, 9.8)
        for x, y, z, R in ((-118, -118, 126, 12), (116, -36, 111, 11), (-112, 112, 105, 11)):
            pad(k, x + (6 if x < 0 else -6), y + (6 if y < -100 else -6 if y > 100 else 0), z, R, 2, 8)
        link(k, (-40, -58), (46, -72), 196, 214, 16, 13, line=CYAN)
        link(k, (-70, -36), (-72, 34), 176, 164, 14, 12, line=WARM)
        for e in (.25, .4, .55, .7) if k.near else ():
            tree(k, lerp(-40, 46, e), lerp(-58, -72, e), 196 + 18 * e + 12.8, r.uniform(2.8, 4.2), r)
        for q, z in ((cut(-134, 2, -134, 2, 18), 118), (cut(6, 130, -132, -8, 18), 104)):
            life(k, q, z, r, 12)
        if k.near:
            for q in (cut(-24, -4, -128, -100, 4), cut(-128, -100, -24, -4, 4)):
                bed(k, q, 118, r, 1.0, 6, 2, (2.6, 4.2))
            for q in (cut(18, 38, -126, -100, 4), cut(104, 126, -118, -96, 4)):
                bed(k, q, 104, r, 1.0, 5, 2, (2.6, 4.2))
            street(k, o, 10, 56, r, 1.5)


def large4(k, p, s):
    """The highest: six ribs that rise a kilometre and close to a needle, hoops of rooms held between them like the
    beads of a thread, in the hollow a sun over a lake of gardens."""
    r, t = random.Random(s * 53 + 304), 1000.0
    drum(k, 118, 92, t, r, trees=40, inner=94, n=36, lines=COLD)
    n = k.by(6, 6, 4)
    for i in range(n):
        h = 1000 if i % 3 == 0 else 900 if i % 3 == 1 else 830
        g = 1 if not k.far else 1.35
        way = [(20, 112, 66 * g, 34), (100, 112.5, 66 * g, 34), (230, 95, 54 * g, 27), (400, 70, 40 * g, 20), (580, 46, 27 * g, 14.5), (760, 25, 16 * g, 9.5), (h * .93, 11 if i % 3 == 0 else 14, 6.5, 5), (h - 1, 4.5 if i % 3 == 0 else 11, 1.4, 1.6)]
        claw(k, i * TAU / n + .2, way, 9, (-.15, .15) if i % 3 == 0 else None, BANDS, bow=.3, hollow=.2, steps=(20, 8, 3), slits=[(.55, COLD, 116, h * .86), (-.55, WARM, 116, h * .5)] if not k.far else [(0, COLD, 120, h * .8)] if i == 1 else [], armour=(r, 5, 116, h * .55))
    with laid(k):
        R, z = 30, 236
        m, q = k.by(22, 10, 5), k.by(10, 5, 2)
        k.lathe([(R * math.sin(PI * j / q), z - R * math.cos(PI * j / q)) for j in range(q + 1)], m, ENGINE)
        lit(k, CORE + 6)
        if k.far:
            return
        hoop_of(k, 0, 0, z, 42, 2.6, 44, STONE, WARM)
        hoop_of(k, 0, 0, z, 37, 1.6, 40, HULL, COLD, True)
        for i in range(6):
            a = i * TAU / 6 + .2
            k.bar((42 * math.cos(a), 42 * math.sin(a), z), (74 * math.cos(a), 74 * math.sin(a), z + 26), 3.0, 3.0, STONE)
            less(k, 0, 1)
        for i, z in enumerate((368, 452, 534, 612, 688, 760)):
            R1 = (68, 56, 46, 37, 28, 20)[i]
            m = k.by(26, 10, 5)
            R0 = R1 * .62
            f = (12, 12, 8, 8, 8, 4)[i]
            k.hoop([(R0, z), (R1 - 3, z), (R1, z + 2.4), (R1, z + 3.4), (R1 - 1.6, z + 3.4), (R1 - 1.6, z + 3.4 + f), (R1, z + 4.4 + f), (R1 - .6, z + 6 + f), (R0, z + 6 + f)] if k.near else [(R0, z), (R1, z + 3), (R1, z + 6 + f), (R0, z + 6 + f)], m, [TRIM, STONE, STONE, STONE, BANDS, STONE, STONE, ROOF, STONE] if k.near else [TRIM, BANDS, ROOF, STONE])
            halo(k, R1, z + 2.9, m, k.by(.5, .7, .8), (COLD, WARM)[i % 2])
            tufts(k, 0, 0, R0 + 3, R1 - 3, z + 6 + f, r, (18, 16, 12, 10, 6, 0)[i], (3.0, 4.8))
        # The lake under the sun.
        pool(k, ring(0, 0, 54, k.by(32, 12, 6)), 92, 1.6, 1.0)
        k.lathe([(18, 92.4), (16, 95), (7, 97)], k.by(16, 8, 4), [STONE, ROOF], top=ROOF)
        less(k, -2)
        tufts(k, 0, 0, 5, 13, 95.4, r, 7, (3, 4.4))
        tufts(k, 0, 0, 60, 80, 92, r, 22, (3.4, 5.6))
        for i in range(6):
            a = i * TAU / 6 + .2 + PI / 6
            pad(k, 98 * math.cos(a), 98 * math.sin(a), 101, 12, i % 3, 9)
        crownlights(k, 0, 0, 770, 170, 1.0)
