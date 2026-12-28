"""Style "consortium": the thirteen that give its quarters their faces. The yards are all work, so what is not work must
tell from far off: homes and stalls are small, crooked and many, gardens are wide and soft, what stands for power is pale,
regular and without a pipe. The words are those of the yard, and the few below.

In parc all that grows is SHELL, and nothing else is: the program draws it as grass and leaves there. In ruche and palais
what grows is HULL, in arene the turf."""
import math
import random
from mathutils import Matrix
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, facet, grown, lerp, rect, ring, soft, square
from recettes_consortium import SUNK, berth, crane, flood, freight, laid, lattice, less, mains, mouth, panel, rooted, ship, stack, stand, tole
from recettes_consortium_blocs import ball, column, cooler, drum, falls, far, ground, outside, plant, portal, rack, rim, round_about, tank, walk
from recettes_consortium_tours import OFFICES, PLANT, crown, flat, line, skin

GREEN = HULL


# ---- Words ----

def face(k, *each):
    """Single faces, each (points, matter), looking the way they are drawn."""
    v, f = [], []
    for o, mat in each:
        f.append((tuple(range(len(v), len(v) + len(o))), mat, 0, None))
        v += o
    k.put(v, f)
    k.heaps[k.into][-1].f = f


def pane(k, x0, x1, y0, y1, out, mat):
    """In the frame of a wall: a window or a patch, one face of it."""
    face(k, ([(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], mat))

def mark(k, o, z, mat, up=.12):
    """Paint on a level: one face, a hand's breadth over it."""
    k.put([(x, y, z + up) for x, y in o], [(tuple(range(len(o))), mat, 0, None)])


def circle(k, x, y, r0, r1, z, n, mat, up=.12, a=(0.0, TAU)):
    """A painted ring, or a part of one."""
    v = [(x + r * math.cos(lerp(*a, i / n)), y + r * math.sin(lerp(*a, i / n)), z + up) for i in range(n + 1) for r in (r0, r1)]
    k.put(v, [((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2), mat, 0, None) for i in range(n)])


def lifter(k, x, y, z, turn, s=1.0, load=3):
    """A lighter of the port: two booms side by side, a cab across their noses, boxes held between them."""
    with k.at(x, y, z, turn):
        for e in (-1, 1):
            a, b = sorted((e * 3.4 * s, e * 5.8 * s))
            tole(k, [(-14 * s, 2.2 * s), (9 * s, 2.0 * s), (13 * s, 3.4 * s), (12 * s, 5.2 * s), (-13 * s, 6.0 * s)], a, b, SHELL if k.near else STONE, STONE, STONE)
            if k.near:
                for u in (-10, 6):
                    k.box((u - .5) * s, (u + .5) * s, e * 4.6 * s - .4, e * 4.6 * s + .4, -SUNK, 2.6 * s, TRIM)
                k.box(-14.6 * s, -13.6 * s, a + .3, b - .3, 2.9 * s, 5.2 * s, LAMP)
        tole(k, [(6 * s, 3.4 * s), (12.4 * s, 3.2 * s), (14.4 * s, 4.6 * s), (11 * s, 7.6 * s), (5 * s, 7.6 * s)], -3.5 * s, 3.5 * s, PLATES, BANDS, STONE)
        if not k.far:
            k.box(-13 * s, 5 * s, -3.3 * s, 3.3 * s, 5.2 * s, 6.6 * s, TRIM, PLATES)
            for i in range(load if k.near else 1):
                u = -12.6 + 5.8 * i
                k.box(u * s, (u + (5.2 if k.near else 16)) * s, -2.8 * s, 2.8 * s, 1.0 * s, 5.0 * s, HULL)


def pad(k, x, y, q, n, z, z0, turn=0.0, top=DECK, line=SHELL, gap=None):
    """A place to land: a many-sided deck, thicker to its middle, on a drum and raking struts; rings and rays painted on
    it, a light at each corner. gap: the side left without lights, where one comes in."""
    o = ring(x, y, q, n, turn)
    if k.far:
        with laid(k):
            k.loft([(o, z0), (o, z)], PLATES, top)
            less(k, -2)
        return
    c = lambda f: ring(x, y, q * f, n, turn)
    k.loft([(c(.50), z0 - .4), (c(.50), z - 6.5), (c(.93), z - 2.6), (o, z - 1.9), (o, z)], [PIERS, TRIM, SHELL, PLATES], top, TRIM)
    with laid(k):
        m = k.by(36 if q > 20 else 26, 10, 4)
        circle(k, x, y, q * .60, q * .60 + (.9 if k.near else 1.6), z, m, line)
        if not k.near:
            return
        circle(k, x, y, q * .26, q * .26 + .5, z, 20, STONE)
        circle(k, x, y, q * .845, q * .845 + .35, z, m, STONE)
        for i in range(n):
            a = turn + TAU * (i + .5) / n
            u, v = math.cos(a), math.sin(a)
            w = .45 if i % 2 else .9
            f0, f1 = (.66, .80) if i % 2 else (.32, .54)
            mark(k, [(x + u * q * f + e * v * w, y + v * q * f - e * u * w) for f, e in ((f0, -1), (f0, 1), (f1, 1), (f1, -1))], z, line)
            c0, c1 = o[i], o[(i + 1) % n]
            l = math.dist(c0, c1)
            m2 = max(2, round(l / 5.2))
            for j in range(m2):
                p, r = lerp(c0[0], c1[0], j / m2), lerp(c0[1], c1[1], j / m2)
                p, r = x + (p - x) * .965, y + (r - y) * .965
                stand(k, p - .28, p + .28, r - .28, r + .28, z, z + .5, TRIM)
                stand(k, p - .2, p + .2, r - .2, r + .2, z + .5, z + .75, ENGINE if j else LAMP)
            if i != gap:
                # A low rail that keeps the blast in, a net under the edge.
                k.bar((lerp(c0[0], x, .012), lerp(c0[1], y, .012), z + .55), (lerp(c1[0], x, .012), lerp(c1[1], y, .012), z + .55), .3, .5, SHELL if i % 2 else TRIM)
            k.bar((x + math.cos(turn + TAU * i / n) * q * .5, y + math.sin(turn + TAU * i / n) * q * .5, max(z0, z - 15)), (x + math.cos(turn + TAU * i / n) * q * .92, y + math.sin(turn + TAU * i / n) * q * .92, z - 2.2), .8, .8, TRIM)


def lift(k, x, y, w, z0, z1, mat=BANDS):
    """A lift between two levels: a glazed shaft in its corner posts, the winch on top."""
    stand(k, x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, mat, ROOF)
    if k.near:
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            stand(k, x + a * w / 2 - .3, x + a * w / 2 + .3, y + b * w / 2 - .3, y + b * w / 2 + .3, z0, z1 + .4, SHELL)
        k.box(x - w * .7, x + w * .7, y - w * .7, y + w * .7, z1, z1 + .5, PLATES, ROOF)
        stand(k, x - w * .3, x + w * .3, y - w * .3, y + w * .3, z1 + .5, z1 + 1.9, MACHINE, TRIM)


def pump(k, x, y, z, turn=0.0):
    """A fuel post: its cabinet, its arm, the hose let down."""
    if not k.near:
        return
    with k.at(x, y, z, turn):
        stand(k, -.9, .9, -.6, .6, 0, 2.2, SHELL, TRIM)
        k.box(-.2, .2, -.2, .2, 2.1, 4.6, TRIM)
        k.bar((-.6, 0, 4.4), (5.2, 0, 5.0), .35, .35, SHELL)
        k.bar((5.0, 0, 4.9), (5.0, 0, 1.2), .2, .2, TRIM)
        stand(k, 1.4, 3.0, -.5, .5, 0, 1.2, MACHINE, TRIM)


# ---- The port ----

def port1(k, p, s):
    """The field: four decks to land on, no two of a size nor of a height, over a floor of pits, fuel and freight. From the
    air little else than the open decks and their rings."""
    r, z = random.Random(s * 7 + 1), 35.0
    pads = ((-16.4, -15.6, 36.0, 8, 46.5, PI / 8, DECK, SHELL, 1), (32.6, 31.4, 22.0, 6, 42.0, .0, ROOF, STONE, 3), (36.2, -35.2, 17.6, 8, 51.5, PI / 8, STONE, SHELL, 3), (-32.6, 37.4, 16.6, 6, 39.5, PI / 6, DECK, STONE, 4))
    ground(k, 70, z, 49.5, PLATES, ROOF if k.far else DECK, out=2.4)
    if not k.far:
        with k.heap("cut"):
            k.box(21, 51, -14, 9.5, 24, 60, PIERS, DECK)
            k.box(-9, 9, 24, 60, 26, 60, PIERS, DECK)
    for x, y, q, n, h, a, top, line, gap in pads:
        pad(k, x, y, q, n, h, z, a, top, line, gap)
    if k.far:
        far(k, (24, 48, -13, 8, 34, 37, TRIM), (-52, -46, 14, 22, 34, 53, BANDS, ROOF), (17, 21, -9, -4, 34, 57, PLATES, SHELL))
        with laid(k), k.at(-23, -20, 0, .5):
            k.box(-16, 15, -5, 5, 46.4, 55, STONE)
            less(k, 0)
        return
    with laid(k):
        ship(k, -23, -20, 46.5, .5, 1.0)
        lifter(k, 32, 30, 42, 2.3, .95)
        ship(k, 35, -2.4, 24, .03, .62)
        # The pits: lamps down their walls, stairs, tools round the hull, a crane rail over it.
        for x in range(23, 50, k.by(5, 14, 99)):
            k.box(x, x + 2.6, -13.96, -13.7, 28, 29, LAMP)
            k.box(x, x + 2.6, 9.2, 9.46, 28, 29, ENGINE)
        for y in (-14.6, 10.1):
            k.box(20.6, 51.4, y - .5, y + .5, z - .3, z + .7, SHELL)
        portal(k, 43, -14.6, 10.1, z + .6, 7.5, r, False)
        for y in range(27, 49, k.by(6, 11, 99)):
            for e in (-8.96, 8.7):
                k.box(e, e + .26, y, y + 3, 30, 31, LAMP)
        stand(k, -6.5, 1.5, 29, 47, 26, 31, MACHINE, ROOF)
        lifter(k, 3.8, 41, 26, PI / 2, .5, 0)
        for e in (-9.4, 9.4):
            k.box(e - .4, e + .4, 23.6, 51.9, z - .3, z + .7, SHELL)
        # Ways from deck to deck, and the lifts that serve them.
        for x, y, w, h in ((-49.2, 18, 4.6, 50.6), (19.2, -6.6, 4.2, 56), (12.4, 49.2, 4.0, 46), (-10.8, 50, 3.4, 43.5)):
            lift(k, x, y, w, z, h)
        walk(k, (-47, 16, 46.3), (-38, 9, 46.3), 2.4)
        walk(k, (-49, 20, 39.3), (-45.4, 30, 39.3), 2.2)
        walk(k, (19.5, -9, 46.3), (15, -12, 46.3), 2.4)
        walk(k, (20.4, -8.6, 51.3), (26, -24, 51.3), 2.2)
        walk(k, (13, 47, 41.8), (19, 42, 41.8), 2.2)
        walk(k, (19.4, -4.4, 41.8), (22.6, 14.5, 41.8), 2.2)
        # The port's office, low under the great deck's edge; a radar turning on it.
        tole(k, [(-52, z), (-38, z), (-39, z + 6), (-42, z + 9), (-52, z + 9)], 21, 24.6, STONE, BANDS, ROOF)
        k.mast(-50, 23, z + 9, .3, 8)
        k.box(-51.6, -48.2, 22.7, 23.1, z + 13, z + 14.4, STONE)
        # Fuel: tanks lying in their cradle, posts at the decks.
        for i in range(k.by(4, 2, 0)):
            with k.at(19.4 + 3.2 * i, 14.8, z + 1.8, PI / 2):
                k.pipe([(-3.2, 0, 0), (5.4, 0, 0)], 1.35, k.by(8, 5, 4), (STONE, SHELL, STONE, HULL)[i])
        tank(k, -48.6, -47.8, z, 3.0, 8, 0, STONE, 1)
        tank(k, 51.0 - 3.4, 13.4, z, 2.8, 6, 0, SHELL, 1)
        for x, y, h, a in ((13, 2, 46.5, 2.9), (-40, 8.6, 46.5, -.9), (15, 24, 42, .3), (24.5, -28, 51.5, -.5), (-21, 30, 39.5, 2.6), (-3, -47, 46.5, 1.8)):
            pump(k, x, y, h, a)
        if k.near:
            # On the decks: carts, a few boxes waiting, never in the ring.
            for x, y, h, a in ((8, -34, 46.5, .4), (-38, 7, 46.5, 1.1), (-45, -30, 46.5, .2), (45, 21, 42, 1.0), (28, -46, 51.5, .3), (-38, 49, 39.5, .1)):
                with k.at(x, y, h, a):
                    stand(k, -2.2, 2.2, -1.1, 1.1, .4, 1.3, SHELL, TRIM)
                    stand(k, 1.0, 2.2, -1.0, 1.0, 1.3, 2.6, BANDS, STONE)
                    stand(k, -5.4, -2.8, -1.1, 1.1, .4, 2.4, HULL)
            for x, y in ((-47, 9), (18, -50), (-50, 49), (13, 13)):
                rack(k, (x, y), (x + 5, y), z, 3.2, r, 3, 5)
            # Tie-downs on the great deck.
            for i in range(24):
                a, q = 2.39996 * i, 6 + 3.1 * math.sqrt(i) * 1.45
                x, y = -16.4 + q * math.cos(a), -15.6 + q * math.sin(a)
                mark(k, square(x, y, .8), 46.5, TRIM, .10)
        freight(k, (21, 34.4, -20.6, -15.4), z, r, 2, 1)
        freight(k, (-24, -10.6, 21.6, 25), z, r, 1, 1)
        plant(k, (12, 20, -51, -38), z, r, 7, 1, .7)
        plant(k, (44, 51.5, 11, 17), z, r, 7, 1, .7)
        plant(k, (-51.6, -44, -46, -38), z, r, 8, .6, .6)
        plant(k, (11, 19, 17, 24), z, r, 7, 1, .5)
        for x, y in ((-51, -51), (51, -10.6), (51, 51.5), (-51.4, 51.5), (15, -51)):
            flood(k, x, y, z, 14)
        falls(k, (-49.5, 30), (-49.5, 4), -20, 26, 6, r, 1.6)
        round_about(k, 49.5, 2, 26, r)


def vault(k, x0, x1, y0, y1, z, spring, rise, r, ribs=9, mat=ROOF, doors=(True, True), end=PLATES):
    """A round-backed hall along y between x0 and x1: hoops over it, glass between some of them, at its ends doors that
    slide, half open on the light."""
    c, w, l = (x0 + x1) / 2, x1 - x0, y1 - y0
    n = k.by(12, 6, 4)
    with k.at(c, (y0 + y1) / 2, 0, PI / 2):
        k.barrel(-l / 2, l / 2, w, z - 1, z + spring, rise, STONE, mat, end, n)
        if k.far:
            return
        with laid(k):
            at = lambda t, e=0.0: ((w / 2 + e) * math.cos(t), z + spring + (rise + e) * math.sin(t))
            for i in range(ribs if k.near else 3):
                x = lerp(-l / 2 + .7, l / 2 - .7, i / ((ribs if k.near else 3) - 1))
                way = [(x, *at(PI * j / n, .35)) for j in range(n + 1)]
                k.beam([(x, w / 2 + .35, z)] + way + [(x, -w / 2 - .35, z)], 1.0, 1.0, SHELL if i % 4 == 0 else TRIM, (1, 0, 0))
                less(k, -1, -2)
            for i in range(ribs - 1 if k.near else 0):
                a, b = [lerp(-l / 2 + .7, l / 2 - .7, (i + f) / (ribs - 1)) for f in (.14, .86)]
                for j in ((2, 3), (8, 9)) if i % 3 != 1 else ((5, 6),):
                    (ya, za), (yb, zb) = at(PI * j[0] / n, .22), at(PI * j[1] / n, .22)
                    k.put([(a, ya, za), (b, ya, za), (b, yb, zb), (a, yb, zb)], [((0, 1, 2, 3), BANDS if i % 3 != 1 else MACHINE, 0, None)])
            if k.near:
                for i in range(int(l / 17)):
                    drum(k, lerp(-l / 2 + 8, l / 2 - 8, (i + .5) / int(l / 17)), 0, z + spring + rise - .2, 1.7, 1.7, STONE)
            # Low aisles, with windows.
            for e in (-1, 1):
                a, b = sorted((e * w / 2, e * (w / 2 + .9)))
                if k.near:
                    for i in range(ribs - 1):
                        x = lerp(-l / 2 + 1.6, l / 2 - .2, i / (ribs - 1))
                        k.box(x, x + l / (ribs - 1) - 1.8, a, b, z + 1.2, z + spring - .8, (BANDS, PIERS, BANDS, STONE)[(i + (e > 0)) % 4], ROOF)
        for on, a, b in ((doors[0], (x1, y0), (x0, y0)), (doors[1], (x0, y1), (x1, y1))):
            pass
    with laid(k):
        for on, y, a, b in ((doors[0], y0, x0, x1), (doors[1], y1, x1, x0)):
            if not on:
                continue
            with k.wall((a, y), (b, y)):
                h = spring + rise * .42
                panel(k, 2.6, w - 2.6, z + .2, z + h, .15, LAMP)
                m = 6
                for i in range(m):
                    # Leaves pushed to both sides, one over another.
                    if i in ((2, 3) if y == y0 else (3,)):
                        continue
                    u, v = 2.6 + (w - 5.2) * i / m, 2.6 + (w - 5.2) * (i + 1) / m
                    panel(k, u + .06, v - .06, z + .2, z + h, .5 + .35 * (i % 2), (STONE, PLATES, PIERS)[i % 3])
                    if k.near:
                        for q in (.3, .62):
                            panel(k, u + .5, v - .5, z + h * q, z + h * q + .5, 1.15, TRIM)
                panel(k, 1.6, w - 1.6, z + h, z + h + 1.5, 2.2, SHELL)
                if k.near:
                    for u in (1.6, w - 2.6):
                        panel(k, u, u + 1.0, z, z + h + .1, 1.6, SHELL)
                    # Over the door the wall is glass, in its bars.
                    for i in range(7):
                        u = 4 + (w - 8) * i / 6
                        t = math.sqrt(max(0, 1 - ((u - w / 2) / (w / 2)) ** 2))
                        if spring + rise * t - 1.2 > h + 2.6:
                            panel(k, u - 1.1, u + 1.1, z + h + 2.4, z + spring + rise * t - 1.0, .3, BANDS)
                    for i in range(3):
                        panel(k, w * (.25 + .25 * i) - .5, w * (.25 + .25 * i) + .5, z + h - .1, z + h + .3, 2.8, ENGINE)


def boxes(k, x, y0, y1, z, r, most, share):
    """A street of freight along y: stack by stack, none quite over the one below, no two neighbours of a colour."""
    if not k.near:
        return freight(k, (x, x + 12.4, y0, y1), z, r, most, share)
    n, last = int((y1 - y0) / 2.95), None
    for i in range(n):
        if r.random() > share:
            continue
        t, y, a = r.randint(1, most), y0 + 2.95 * i, r.uniform(0, .5)
        for lo, hi in ((0, t - 1), (t - 1, t)):
            if hi > lo:
                last = r.choice([m for m in (HULL, HULL, SHELL, STONE, TRIM, DECK) if m != last])
                e = r.uniform(-.25, .25)
                stand(k, x + a + e, x + a + e + 11.9, y + .05, y + 2.6, z + 2.7 * lo, z + 2.7 * hi - .06, last)
                if hi - lo > 1:
                    k.box(x + a + e - .06, x + a + e + 11.96, y, y + 2.65, z + 2.7 * lo + 2.55, z + 2.7 * lo + 2.75, TRIM)


def port2(k, p, s):
    """The hangars: two round-backed halls, their doors open on an apron, and beside them the yard where freight is piled
    up in streets of its own, under a gantry that runs its whole length."""
    r, z = random.Random(s * 7 + 2), 32.0
    ground(k, 80, z, 49.5, PLATES, out=2.4)
    vault(k, -51, -21, -21, 51.4, z, 8, 14.5, r, 10, ROOF)
    vault(k, -17.4, 9.4, 2, 51.4, z, 7, 11.5, r, 8, STONE)
    if k.far:
        far(k, (15, 27, -50, 48, 31, 42, STONE, SHELL), (29, 38, -30, 50, 31, 47, PLATES, DECK), (41, 51, -50, 20, 31, 40, SHELL, STONE), (12, 53, -19, -14, 52, 57, SHELL, SHELL), (12, 53, 31, 36, 52, 57, SHELL, SHELL))
        with laid(k):
            ship(k, -34, -36, z, 1.5, .9)
        return
    with laid(k):
        # The apron: lines to each door, a ship on them, another just out.
        ship(k, -36, -37, z, 1.45, .92)
        lifter(k, -4, -16, z, PI / 2, .9)
        lifter(k, 4.6, -40, z, 2.8, .7)
        for x, y0, y1 in ((-36, -51, -21.4), (-4, -51, 1.8)):
            for e in (-7.5, 0, 7.5) if k.near else (0,):
                mark(k, rect(x + e - .25, x + e + .25, y0, y1), z, SHELL if e else STONE)
        if k.near:
            for i in range(9):
                mark(k, [(-20 + 3.2 * i, -51.4), (-18.6 + 3.2 * i, -51.4), (-17.2 + 3.2 * i, -48.6), (-18.6 + 3.2 * i, -48.6)], z, SHELL)
            circle(k, -36, -37, 11.6, 12.1, z, 28, STONE, .10)
            for x, y, a in ((-14, -30, .4), (-20, -9, 1.5), (8, -24, 2.2), (-49, -26, 1.2)):
                with k.at(x, y, z, a):
                    stand(k, -1.6, 1.6, -1, 1, .3, 1.4, SHELL, TRIM)
                    stand(k, .4, 1.6, -.9, .9, 1.4, 2.5, BANDS, STONE)
                    for i in range(3):
                        stand(k, -5 - 3.4 * i, -2.2 - 3.4 * i, -1, 1, .3, 2.0, HULL if i % 2 else MACHINE)
        # The yard: rails, streets of boxes, trucks between, the gantry.
        for x in (13.4, 50.2):
            k.box(x - .5, x + .5, -51.4, 51.4, z - SUNK, z + .5, TRIM)
        for x0, y0, y1, most, share in ((15, -50, -12, 4, .92), (15, -8, 22, 3, .85), (15, 26, 50, 4, .9), (28.6, -50, -24, 3, .85), (28.6, -20, 12, 5, .95), (28.6, 16, 50, 4, .9)):
            boxes(k, x0, y0, y1, z, r, most, share)
        # A train under the far side: wagons, their loads.
        for x in (43.4, 47.4):
            for e in (-1.0, 1.0):
                k.box(x + e - .15, x + e + .15, -51.6, 51.6, z - SUNK, z + .3, TRIM)
        for j, x in enumerate((43.4, 47.4)):
            for i in range(k.by(7, 3, 0)):
                l = k.by(12.2, 26, 0)
                y = -50 + (l + 1.4) * i + 3 * j
                if y + l > 51.5 or (i + 2 * j) % 5 == 4:
                    continue
                stand(k, x - 1.6, x + 1.6, y, y + l, z + .7, z + 1.5, TRIM)
                stand(k, x - 1.35, x + 1.35, y + .4, y + l - .4, z + 1.5, z + (4.2 if (i + j) % 3 else 6.9), r.choice((HULL, SHELL, STONE, HULL)))
                if k.near:
                    for e in (1.6, l - 3.6):
                        stand(k, x - 1.2, x + 1.2, y + e, y + e + 2, z, z + .8, MACHINE)
        for y, load in ((-16.4, True), (34, False)):
            with k.at(0, 0, 0, PI / 2):
                portal(k, y, -50.2, -13.4, z + .4, 20, r, load)
        crane(k, 11.4, -5.6, z, 21, 21, -2.0, r)
        # The gate house, lamps, plant by the halls.
        stand(k, -19.4, -11, -47, -40, z, z + 4.4, STONE, ROOF)
        k.box(-20, -10.4, -47.6, -39.4, z + 4.3, z + 7.8, BANDS, ROOF)
        k.box(-20.6, -9.8, -48.2, -38.8, z + 7.7, z + 8.5, SHELL, ROOF)
        for x, q, m in ((-20.0, .5, STONE), (-18.9, .4, SHELL), (11.4, .7, STONE)):
            mains(k, [(x, 4, z + 1.2), (x, 51, z + 1.2)], q, m)
        stand(k, -20.4, -18, 1, 4, z, z + 3, MACHINE, ROOF)
        stand(k, 10.4, 12.4, 14, 22, z, z + 2.6, MACHINE, ROOF)
        plant(k, (-51.4, -45, -51, -44), z, r, 7, 1, .7)
        for x, y in ((-51.2, -40), (-19, -23.4), (11.4, -50.6), (12, 50)):
            flood(k, x, y, z, 13)
        # The street: docks one beside another.
        c = rect(-49.5, 49.5, -49.5, 49.5)
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                for j in range(k.by(6, 2, 0)):
                    mouth(k, lerp(9, 90, j / k.by(5, 1, 1)), 10.5 if (i + j) % 3 else 13, 14.5, 7.5, 2.4)
        round_about(k, 49.5, 1, 12, r)
        round_about(k, 49.5, 24.5, 29.6, r)


def cuves(k, p, s):
    """The tanks: nothing but round things, from the ball as high as a house to the drum a man can roll, each in its ring
    of wall, and pipes from every one to every other."""
    r, z = random.Random(s * 7 + 3), 34.0
    ground(k, 80, z, 49.5, PIERS, out=2.4)
    # x, y, radius, height, what (3: a ball), its matter.
    great = ((-33, -32, 17.4, 15, 1, STONE), (3.6, -38, 11.4, 17, 2, STONE), (-40, 6.4, 10.6, 12, 0, SHELL), (-36.5, 36.6, 11.6, 0, 3, STONE), (-10.4, 38.8, 10.2, 0, 3, STONE), (37.4, 36.4, 13.6, 18, 0, STONE), (13.6, 34.6, 8.4, 0, 3, SHELL), (36.6, -38, 11.8, 10, 1, HULL))
    if k.far:
        with laid(k):
            for x, y, q, h, what, mat in great:
                if what == 3:
                    k.lathe([(q * .7, z), (q, z + q * 1.1), (q * .5, z + q * 2.24)], 5, mat, (x, y), top=mat)
                else:
                    k.lathe([(q, z - 1), (q, z + h)], 5, mat, (x, y), top=ROOF if what == 1 else mat)
                less(k, -2)
        return far(k, (12.6, 17, -13, -8.6, 34, 70, STONE), (23, 27.6, -5.6, -1, 34, 75, STONE), (48, 51, 0, 3, 34, 77, PLATES, LAMP), (-52, 52, 18.5, 22, 39, 41.6, STONE, STONE))
    with laid(k):
        for i, (x, y, q, h, what, mat) in enumerate(great):
            # The ring that holds what may leak.
            n = k.by(20, 10, 5)
            e = min(q + 2.6, 53.4 - max(abs(x), abs(y)))
            if e > q + .8:
                k.hoop([(e - .5, z - SUNK), (e, z - SUNK), (e, z + 1.5), (e - .5, z + 1.5)], n, STONE if i % 2 else TRIM, (x, y))
            if what == 3:
                ball(k, x, y, z, q, mat)
                if k.near and i % 2:
                    for f in (-.45, .5):
                        c = z + q * 1.2 + q * f
                        w = q * math.sqrt(1 - f * f)
                        k.hoop([(w - .1, c), (w + .22, c), (w + .1, c + .5), (w - .2, c + .5)], 12, TRIM, (x, y))
            else:
                tank(k, x, y, z, q, h, what, mat, r.uniform(0, 6))
                if k.near and what != 1:
                    for f in (.2, .68):
                        k.hoop([(q - .1, z + h * f), (q + .25, z + h * f), (q + .25, z + h * f + .5), (q - .1, z + h * f + .5)], 16, TRIM, (x, y))
        # The small ones, in families.
        for x, y, q, h, what, mat, nx, ny, d in ((-49, -9.4, 3.0, 8, 0, STONE, 4, 1, 7.4), (18.4, -49.4, 2.4, 9, 2, STONE, 1, 4, 5.8), (47.6, -20.4, 2.6, 7, 0, SHELL, 1, 3, 6.2), (-25.4, 20.4 - 6.6, 2.2, 6, 2, HULL, 3, 1, 5.4), (-24.6, 50.4, 1.8, 5, 0, STONE, 1, 1, 4), (23.4, 49.4, 2.8, 8, 2, STONE, 1, 1, 6), (-24, -4, 4.6, 9, 0, HULL, 2, 1, 10.8), (50.2, 17.0, 2.2, 5, 0, STONE, 1, 1, 5)):
            for i in range(min(nx * ny, k.by(3, 1, 0))):
                tank(k, x + d * (i % nx), y + d * (i // nx), z, q * (1 - .08 * (i % 3)), h * (1 - .14 * ((i * 2) % 3)), what, mat, 1.3 * i)
        # The stills, tall and thin, on a round table of their own.
        k.lathe([(11.4, z - SUNK), (11.4, z + 2.4), (10.6, z + 3)], k.by(18, 9, 5), [PIERS, SHELL], (19.4, -6), top=DECK, flags=(0,))
        for x, y, q, t, a in ((14.6, -11, 2.6, 33, 2.4), (22.4, -12, 2.0, 27, .6), (13.8, -2.6, 1.8, 24, 3.2), (25.6, -3.4, 2.4, 38, 5.4), (19.4, 1.2, 1.7, 20, 1.2)):
            column(k, x, y, z + 3, q, t, a)
        # Drums lying, side by side.
        for i in range(k.by(5, 2, 0)):
            with k.at(34 + 3.9 * i, -13.6, z + 2.4, PI / 2):
                k.pipe([(-5.4, 0, 0), (6.6, 0, 0)], 1.7, k.by(10, 6, 4), (STONE, HULL, STONE, SHELL, STONE)[i])
                if k.near:
                    for x in (-3.4, 4.4):
                        k.box(x - .4, x + .4, -1.8, 1.8, -2.46, -.6, TRIM)
                    k.lathe([(.7, 1.5), (.7, 2.6)], 6, TRIM, (.6, 0), top=SHELL, flags=(0,))
        # Racks from end to end, and what leaves them.
        rack(k, (-52, 20.4), (52, 20.4), z, 6.6, r, 6)
        rack(k, (-13.6, 18), (-13.6, -52), z, 5.0, r, 4)
        rack(k, (8, 6.6), (52, 6.6), z, 4.4, r, 3, 11)
        for way, q, m in (([(-33, -18, z + 8), (-33, -13.6, z + 8), (-15, -13.6, z + 8)], .7, STONE), ([(-40, 6.4, z + 12.6), (-40, 20, z + 12.6), (-40, 20, z + 8)], .5, SHELL), ([(-36.5, 36.6, z + 26.4), (-10.4, 36.6, z + 26.4), (-10.4, 38.8, z + 23)], .55, SHELL), ([(13.6, 34.6, z + 19), (13.6, 20.4, z + 19), (13.6, 20.4, z + 8)], .5, STONE), ([(37.4, 36.4, z + 19.6), (37.4, 21, z + 19.6), (37.4, 21, z + 8)], .7, STONE), ([(3.6, -26, z + 5), (3.6, -20, z + 5), (12, -14, z + 5)], .7, SHELL), ([(36.6, -26, z + 4), (36.6, -20, z + 4), (28, -9, z + 4)], .6, STONE), ([(25.6, -3.4, z + 41.6), (25.6, 6.6, z + 41), (25.6, 6.6, z + 6)], .5, SHELL), ([(-19, -4, z + 9.6), (-13.6, 4, z + 9.6), (-13.6, 4, z + 6)], .4, SHELL)):
            mains(k, way, q, m)
        # The flare, in three stays; valves, pumps, lights.
        stack(k, 49.4, 1.4, z, 1.1, 43, 2)
        for a in (0, 2.1, 4.2) if k.near else ():
            k.bar((49.4 + 3.2 * math.cos(a + 1), 1.4 + 3.2 * math.sin(a + 1), z), (49.4, 1.4, z + 34), .3, .3, TRIM)
        if k.near:
            for i in range(16):
                x, y = r.uniform(-51, 51), r.uniform(-51, 51)
                if all(math.hypot(x - a, y - b) > q + 3.4 for a, b, q, *_ in great) and math.hypot(x - 19.4, y + 6) > 13:
                    k.lathe([(.8, z - SUNK), (.8, z + 1.3), (.3, z + 1.8), (.3, z + 2.6)], 6, [r.choice((SHELL, MACHINE, STONE)), TRIM], (x, y), top=SHELL, flags=(0,))
                    less(k, -2)
        for x, y in ((-51.6, -51.6), (22.6, -24.6), (51.6, 50.6), (-51.6, 21.8), (-24, 25.6), (25, 25)):
            flood(k, x, y, z, 12)
        c = rect(-49.5, 49.5, -49.5, 49.5)
        for i in range(4):
            # Down the street the feet of great silos show in the wall.
            a, b = c[i], c[(i + 1) % 4]
            u, v = (b[0] - a[0]) / 99, (b[1] - a[1]) / 99
            for j in range(k.by(5, 3, 0)):
                f = 12 + 19 * j if k.near else 14 + 34 * j
                k.lathe([(5.0, 1), (5.0, 25), (3.4, 27.4)], k.by(10, 6, 4), [STONE if (i + j) % 3 else SHELL, TRIM], (a[0] + u * f + v * -.6, a[1] + v * f + u * .6), top=TRIM)
                less(k, -2)
        round_about(k, 49.5, -14, 25, r)


# ---- The old town ----

def lots_of(r, p, least, out):
    """A plot cut in lots, none narrower than `least`."""
    w, d = p[1] - p[0], p[3] - p[2]
    t, go, long, short = r.uniform(.34, .66), r.random(), max(w, d), min(w, d)
    if long < least * 2 or (long < least * 2.7 and go < .3 and long < short * 1.9):
        out.append(p)
        return out
    c = lerp(p[0], p[1], t) if w > d else lerp(p[2], p[3], t)
    a, b = ((p[0], c, p[2], p[3]), (c, p[1], p[2], p[3])) if w > d else ((p[0], p[1], p[2], c), (p[0], p[1], c, p[3]))
    return lots_of(r, b, least, lots_of(r, a, least, out))


def bent(x, y, half=51.0, f=1.0):
    """No street of the old quarters is straight: where a point of the plan really lies. Its border stays where it is."""
    ex, ey = 1 - min(1, abs(x) / half) ** 4, 1 - min(1, abs(y) / half) ** 4
    return (x + ex * f * (4.6 * math.sin(y * .083 + 1.3) + 1.6 * math.sin(x * .13 + y * .19)), y + ey * f * (4.4 * math.sin(x * .076 - .6) + 1.5 * math.sin(y * .15 - x * .17)))


def quad(p, gap=0.0, f=1.0):
    """A lot as it lies, drawn in by so much on each side."""
    o = [bent(*c, f=f) for c in rect(*p)]
    return grown(o, -gap) if gap else o


def middle(o):
    return sum(q[0] for q in o) / len(o), sum(q[1] for q in o) / len(o)


def body(k, o, z0, z1, mat, top=None):
    """A house up to its eaves; without a top if a roof covers it."""
    k.loft([(o, z0), (o, z1)], mat, top or TRIM)
    less(k, -2) if top else less(k, -1, -2)


def long_way(o):
    """A quadrilateral turned so that its first side is one of the two short ones."""
    a = math.dist(o[0], o[1]) + math.dist(o[2], o[3])
    b = math.dist(o[1], o[2]) + math.dist(o[3], o[0])
    return o if a <= b else o[1:] + o[:1]


def gable(k, o, z, rise, roof, wall, over=.5, under=True):
    """Two slopes over a crooked plan, the ridge along it."""
    q = long_way(grown(o, over))
    a, b = [((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2, z + rise) for i in (0, 2)]
    v = [(*c, z - .12) for c in q] + [a, b]
    f = [((1, 2, 5, 4), roof, 0, None), ((3, 0, 4, 5), roof, 0, None), ((0, 1, 4), wall, 0, None), ((2, 3, 5), wall, 0, None)]
    k.put(v, f + ([((3, 2, 1, 0), TRIM, 0, None)] if under else []))


def pent(k, o, z, rise, roof, wall, over=.4):
    """One slope: a sheet laid from a high wall to a low one."""
    q = long_way(grown(o, over))
    e = (0, 0, rise, rise)
    v = [(*c, z - .1) for c in q] + [(*c, z + .22 + e[i]) for i, c in enumerate(q)]
    k.put(v, [((0, 1, 5, 4), roof, 0, None), ((1, 2, 6, 5), wall, 0, None), ((2, 3, 7, 6), wall, 0, None), ((3, 0, 4, 7), wall, 0, None), ((4, 5, 6, 7), roof, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])


def bow(k, o, z, rise, roof, wall, over=.35, n=5):
    """A roof bent out of one plate of an old hull."""
    q = long_way(grown(o, over))
    v = []
    for a, b in ((q[0], q[1]), (q[3], q[2])):
        for i in range(n + 1):
            t = PI * i / n
            f = (1 - math.cos(t)) / 2
            v.append((lerp(a[0], b[0], f), lerp(a[1], b[1], f), z - .1 + rise * math.sin(t)))
    m, l = n + 1, math.dist(q[0], q[3])
    w = math.dist(q[0], q[1]) * 1.3 / n
    f = [((i, i + 1, m + i + 1, m + i), roof, 1, [(0, w * i), (0, w * i + w), (l, w * i + w), (l, w * i)]) for i in range(n)]
    k.put(v, f + [(tuple(reversed(range(m))), wall, 0, None), (tuple(range(m, 2 * m)), wall, 0, None), ((0, m, 2 * m - 1, n), TRIM, 0, None)])


def cloth(k, a, b, z, r, n=4, drop=1.5):
    """A line between two points, washing on it."""
    k.bar((*a, z), (*b, z - .1), .07, .07, TRIM)
    less(k, 0, 1)
    l = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    x = .5
    for _ in range(n):
        w = r.uniform(.6, 1.5)
        if x + w > l - .3:
            break
        h = z - r.uniform(.7, 1.0) * drop
        v = [(a[0] + ux * t, a[1] + uy * t, q) for t, q in ((x, h), (x + w, h), (x + w, z), (x, z))]
        m = r.choice((HULL, STONE, STONE, SHELL, DECK))
        face(k, (v, m), (v[::-1], m))
        x += w + r.uniform(.1, .5)


def butt(k, x, y, z, q, h, mat):
    """A water butt."""
    k.lathe([(q, z - SUNK), (q * 1.06, z + h * .5), (q, z + h)], 7, mat, (x, y), top=TRIM, flags=(0,))
    less(k, -2)


def front(k, a, b, z, h, r, mat, door=True, awn=.3):
    """A side of a small house: a door, windows where they happened to be wanted, a sheet over one of them, a patch."""
    l = math.dist(a, b)
    if l < 2.6:
        return
    with k.wall(a, b):
        n, y = max(1, round(l / 3.4)), z
        while y < z + h - 2.2:
            for i in range(n):
                q, c = r.random(), l * (i + .5) / n + r.uniform(-.3, .3)
                if y == z and door and i == n // 2:
                    pane(k, c - .6, c + .6, y + .05, y + 2.2, .08, LAMP if q < .45 else TRIM)
                    if q < awn + .3:
                        k.box(c - 1.0, c + 1.0, y + 2.5, y + 2.65, -.1, 1.1, r.choice((HULL, SHELL, DECK)))
                elif q < .62:
                    w, t = r.uniform(.5, .95), r.uniform(1.0, 1.7)
                    pane(k, c - w, c + w, y + 1.1, min(y + 1.1 + t, z + h - .4), .1, LAMP if q < .10 else BANDS if q < .4 else TRIM)
                    if q > .54:
                        k.box(c - w - .2, c + w + .2, y + .85, y + 1.05, -.1, .7, TRIM)
                        less(k, 0)
                    elif .2 < q < .27:
                        k.box(c - w - .3, c + w + .3, y + 1.3 + t, y + 1.45 + t, -.1, 1.2, r.choice((HULL, SHELL, DECK, STONE)))
                elif q < .74:
                    pane(k, c - 1.2, c + 1.0, y + r.uniform(0, 1), y + r.uniform(2, 3.2), .05, r.choice([m for m in (DECK, PLATES, STONE, SHELL, HULL) if m != mat]))
            y += 3.4


def hut(k, o, z, h, r, foot=1.0, busy=1.0):
    """A house of the first yards: of what was to hand. Its walls, a roof of one of four makes, what has grown on it since."""
    wall = r.choice((STONE, STONE, STONE, PLATES, UNDER, DECK, STONE, HULL))
    roof = r.choice([m for m in (DECK, DECK, DECK, ROOF, ROOF, SHELL, STONE) if m != wall])
    w = min(math.dist(o[0], o[1]), math.dist(o[1], o[2]))
    what, rise = r.random(), w * r.uniform(.24, .42)
    flat = what > .74
    body(k, o, z - foot, z + h, wall, r.choice((DECK, ROOF, STONE)) if flat else None)
    if what < .40:
        gable(k, o, z + h, rise, roof, wall, under=k.near)
    elif what < .60:
        pent(k, o, z + h, rise * .8, roof, wall)
    elif not flat:
        bow(k, o, z + h, rise * .9, roof, wall, n=k.by(5, 3, 2))
    if not k.near:
        if flat and h > 4:
            body(k, grown(o, -w * .2), z + h - .1, z + h + 2.8, STONE if wall != STONE else UNDER, roof)
        return
    m = r.randrange(4)
    for i in range(4):
        if r.random() < .30 + .5 * busy or i == m:
            front(k, o[i], o[(i + 1) % 4], z, h, r, wall, i == m)
    c = middle(o)
    if flat:
        # A terrace: its parapet, a room or a sheet on posts on half of it, a butt, washing.
        for a, b in zip(o, o[1:] + o[:1]):
            k.bar((*a, z + h + .35), (*b, z + h + .35), .22, .8, wall if r.random() < .7 else TRIM)
            less(k, 0, 1)
        q = long_way(o)
        mid = lambda f, i, j: (lerp(q[i][0], q[j][0], f), lerp(q[i][1], q[j][1], f))
        half = grown([q[0], q[1], mid(.45, 1, 2), mid(.45, 0, 3)], -.7)
        if r.random() < .5:
            body(k, half, z + h - .1, z + h + 2.7, r.choice((STONE, HULL, PLATES, DECK)))
            pent(k, half, z + h + 2.7, .8, r.choice((DECK, ROOF, SHELL)), STONE, .3)
            front(k, half[2], half[3], z + h, 2.6, r, STONE)
        else:
            for a in half:
                k.bar((*a, z + h - .1), (*a, z + h + 2.6), .14, .14, TRIM)
                less(k, 0, 1)
            pent(k, half, z + h + 2.5, .4, r.choice((HULL, SHELL, STONE)), TRIM, .3)
        a, b = grown(q, -.7)[2:]
        if r.random() < .75:
            for e in (a, b):
                k.bar((*e, z + h - .1), (*e, z + h + 2.2), .1, .1, TRIM)
                less(k, 0, 1)
            cloth(k, a, b, z + h + 2.1, r)
        else:
            butt(k, *a, z + h, .8, 1.7, r.choice((HULL, STONE, SHELL)))
    else:
        if r.random() < .6:
            # A stove pipe with its hat.
            x, y = lerp(c[0], o[1][0], .4), lerp(c[1], o[1][1], .4)
            t = z + h + rise + r.uniform(.6, 2.4)
            k.box(x - .22, x + .22, y - .22, y + .22, z + h - .2, t, TRIM)
            less(k, 0)
            k.box(x - .4, x + .4, y - .4, y + .4, t + .1, t + .3, TRIM)
        if r.random() < .3:
            # A sheet mended with another.
            q = grown(o, -w * .22)
            e = long_way(q)
            k.bar((*middle(e[:2]), z + h + rise * .62), (*middle(e[2:]), z + h + rise * .62), w * .5, .3, r.choice((SHELL, STONE, HULL)))
    if r.random() < .34 * busy and h > 4.5:
        # A room pushed out over the alley, on two struts.
        i = r.randrange(4)
        a, b = o[i], o[(i + 1) % 4]
        l = math.dist(a, b)
        if l > 4.6:
            with k.wall(a, b):
                x0, x1, y = l * .22, l * r.uniform(.6, .8), z + h - 2.9
                k.box(x0, x1, y, y + 2.6, -.2, 1.0, r.choice((DECK, HULL, STONE, PLATES)), ROOF)
                pane(k, x0 + .4, x1 - .4, y + .9, y + 2.0, 1.08, BANDS)
                for x in (x0 + .2, x1 - .2):
                    k.bar((x, y - 1.6, 0), (x, y + .1, .9), .14, .14, TRIM)
                    less(k, 0, 1)
    if r.random() < .16 * busy:
        i = r.randrange(4)
        a = o[i]
        butt(k, lerp(a[0], c[0], -.05), lerp(a[1], c[1], -.05), z, .55, 1.4, r.choice((HULL, TRIM, SHELL)))


def flight(k, a, b, z0, z1, x, r, wide=1.15):
    """Stairs up along a wall from a to b, from z0 to z1."""
    n = max(3, int((z1 - z0) / .5))
    run = n * .55
    l = math.dist(a, b)
    if run > l - .4:
        run = l - .4
    x = (l - run) * x
    with k.wall(a, b), k.upright():
        o = [(x, z0 - .3), (x + run, z0 - .3)]
        for i in reversed(range(n)):
            o += [(x + run * (i + 1) / n, lerp(z0, z1, (i + 1) / n)), (x + run * i / n, lerp(z0, z1, (i + 1) / n))]
        tole(k, o, -wide, .1, STONE, STONE, STONE)
        less(k, 1, 2)


def hill(x, y):
    """How high the ground of the old town lies: two humps that ran into each other."""
    return 26.5 + 21.0 * math.exp(-((x + 9) ** 2 + (y - 8) ** 2) / 1300) + 11.5 * math.exp(-((x - 30) ** 2 + (y + 27) ** 2) / 420)


def vieux1(k, p, s):
    """The old town: what the first crews built, of hull plates and boxes, one over another for centuries; a hill of small
    houses with its alleys, its stairs and its washing, on a foot of old walls."""
    r = random.Random(s * 11 + 5)
    if k.far:
        ground(k, 75, 28, 50.5, UNDER, STONE)
        plots, mats = lots_of(r, (-51, 51, -51, 51), 23, []), (DECK, STONE, ROOF, DECK, SHELL, ROOF, STONE, DECK, PLATES)
        with laid(k):
            for i, q in enumerate(plots[:15]):
                o = quad(q, 1.2, .9)
                h = hill(*middle(o))
                body(k, o, 27, h + 5 + 3 * (i % 3), (STONE, UNDER, STONE, PLATES)[i % 4])
                gable(k, o, h + 5 + 3 * (i % 3), 4.5, mats[i % 9], STONE, .2, False)
        return
    with k.heap("body"):
        o = rect(-50.4, 50.4, -50.4, 50.4)
        k.loft([(o, -26.2), (o, 0), (o, 24)], [UNDER, UNDER], STONE, TRIM)
        if not k.near:
            for c, q, h in (((-9, 8), 38, 36), ((-9, 8), 24, 43), ((30, -27), 17, 33)):
                k.loft([(ring(*c, q, 7), 23), (ring(*c, q * .8, 7), h)], UNDER, STONE)
    plots = lots_of(r, (-51, 51, -51, 51), 7.0, [])
    at = [hill(*middle(quad(q))) + r.uniform(-1.1, 1.1) for q in plots]
    with laid(k):
        for i, (q, z) in enumerate(zip(plots, at)):
            own = random.Random(r.random())
            o, w, d = quad(q), q[1] - q[0], q[3] - q[2]
            c = middle(o)
            rim_ = max(abs(c[0]), abs(c[1])) > 42
            h = own.choice((3.4, 5.4, 6.8, 6.8, 9.0)) + (own.uniform(0, 3) if w * d > 90 else 0)
            court = own.random() < .10 and not rim_
            if not k.near:
                if not court:
                    hut(k, grown(o, -.8), z, h, own, 7)
                continue
            # The ground of the lot, its wall down to its neighbours.
            k.loft([(grown(o, .15), 23.5), (grown(o, .15), z)], own.choice((UNDER, UNDER, STONE)), own.choice((STONE, STONE, ROOF, DECK)))
            less(k, -2)
            if court:
                g = grown(o, -1.6)
                butt(k, *g[0], z, .9, 1.6, STONE)
                cloth(k, g[1], g[3], z + 3.4, own, 6)
                for e in (g[1], g[3]):
                    k.bar((*e, z - .1), (*e, z + 3.5), .12, .12, TRIM)
                    less(k, 0, 1)
                stand(k, c[0] - .9, c[0] + .9, c[1] - .5, c[1] + .5, z, z + .8, own.choice((HULL, SHELL)), TRIM)
                continue
            gap = own.uniform(.55, 1.25)
            g = grown(o, -gap)
            if max(w, d) > 10.4:
                # Two houses back to back, one the higher.
                e, f = long_way(g), own.uniform(.4, .6)
                m, n = [(lerp(e[a][0], e[b][0], f), lerp(e[a][1], e[b][1], f)) for a, b in ((1, 2), (0, 3))]
                hut(k, [e[0], e[1], m, n], z, h, own, .6, .8)
                hut(k, grown([n, m, e[2], e[3]], -.12), z, max(3.2, h - own.choice((-2.6, 2.4, 3.2))), own, .6, .8)
            else:
                hut(k, g, z, h, own, .6)
                if own.random() < .3 and min(w, d) > 6 and h > 5:
                    # A smaller one that was set on it later, askew.
                    e = [(c[0] + (x - c[0]) * .55 + .5, c[1] + (y - c[1]) * .55 - .4) for x, y in g]
                    hut(k, e, z + h + .5, own.choice((3.0, 5.6)), own, 1.2, .7)
            # Stairs down to the lot next to it.
            for j, (dx, dy) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                x, y = (q[0] + q[1]) / 2 + dx * (w / 2 + .6), (q[2] + q[3]) / 2 + dy * (d / 2 + .6)
                low = next((b for a, b in zip(plots, at) if a[0] < x < a[1] and a[2] < y < a[3]), None)
                if low is not None and .9 < z - low < 5 and own.random() < .42:
                    flight(k, o[j], o[(j + 1) % 4], low, z, own.random(), own)
                elif low is None and own.random() < .5:
                    # Over the street: a shack hung out of the old wall.
                    l = math.dist(o[j], o[(j + 1) % 4])
                    with k.wall(o[j], o[(j + 1) % 4]):
                        y0 = z - own.uniform(6, 16)
                        a = own.uniform(.8, l * .3)
                        k.box(a, a + min(5, l * .6), y0, y0 + 3.2, -.2, 2.4, own.choice((STONE, DECK, HULL)), ROOF)
                        pane(k, a + .5, a + min(5, l * .6) - .5, y0 + 1, y0 + 2.4, 2.5, LAMP if own.random() < .3 else BANDS)
                        for e in (a + .3, a + min(5, l * .6) - .3):
                            k.bar((e, y0 - 2.6, 0), (e, y0, 2.2), .2, .2, TRIM)
                            less(k, 0, 1)
        # Stacks here and there, water on legs, lamps on the corners.
        for x, y, t in ((-17, 19, 8), (3, 4, 6), (28, -20, 9), (-31, -13, 11), (14, 33, 10), (40, 19, 10)):
            z = hill(x, y) + 4
            if k.near or t > 8:
                k.lathe([(.9, z - 6), (.7, z + t)], k.by(7, 4, 3), STONE if t % 2 else TRIM, (x, y), top=LAMP)
                less(k, -2)
        for x, y in ((-26, 27), (19, -37), (24, 8)):
            z = hill(x, y) + 9
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if k.near else ():
                k.bar((x + a * 1.5, y + b * 1.5, z - 7), (x + a * 1.2, y + b * 1.2, z + 3), .2, .2, TRIM)
                less(k, 0, 1)
            k.lathe([(1.9, z + 3), (1.9, z + 6), (0, z + 7.2)], k.by(9, 5, 4), [HULL, TRIM], (x, y))
        # The foot of the hill: arches walled up, buttresses, old mouths.
        c = rect(-50.4, 50.4, -50.4, 50.4)
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                for j in range(k.by(9, 3, 0)):
                    x = lerp(5, 91, j / k.by(8, 2, 1)) + r.uniform(-2, 2)
                    w, y = r.uniform(3, 5), r.choice((2, 9, 12))
                    if k.near:
                        if j % 3:
                            k.arch(x + 4, w, y, y + 8.5, -SUNK, .25, STONE, r.choice((BANDS, PIERS, LAMP, TRIM, BANDS)), n=5)
                            less(k, -1)
                        with k.upright():
                            k.loft([(rect(x - 1.1, x + 1.1, -3.0, .1), -4), (rect(x - .9, x + .9, -.4, .1), r.uniform(15, 23))], r.choice((STONE, UNDER)))
                    else:
                        panel(k, x, x + 9, y, y + 9, .4, STONE)


# ---- The market ----

def stall(k, o, z, r, tall=1.0):
    """A stall: four posts, a cloth or a sheet over them, in one or in stripes, the counter, a lamp."""
    mats = [HULL, SHELL, STONE, DECK, HULL, SHELL, STONE, ROOF]
    mat, h, q = r.choice(mats), r.uniform(2.7, 4.0) * tall, long_way(o)
    w = math.dist(q[0], q[1])
    what = r.random()
    if not k.near:
        return gable(k, o, z + h, w * .2, mat, mat, .3, False) if what < .5 else pent(k, o, z + h, w * .16, mat, mat, .3)
    for i, a in enumerate(grown(o, -.15)):
        k.bar((*a, z - .1), (*a, z + h), .13, .13, TRIM)
        less(k, 0, 1)
    if what < .45:
        # In stripes, one side low.
        other, n = r.choice([m for m in (STONE, STONE, SHELL, DECK, HULL) if m != mat]), max(2, min(5, round(math.dist(q[1], q[2]) / 1.5)))
        e, up = grown(q, .45), w * r.uniform(.14, .26)
        for i in range(n):
            a, b, c, d = [(lerp(e[u][0], e[v][0], f), lerp(e[u][1], e[v][1], f)) for u, v, f in ((0, 3, i / n), (1, 2, i / n), (1, 2, (i + 1) / n), (0, 3, (i + 1) / n))]
            z0, z1 = z + h - .15, z + h + up
            m = other if i % 2 else mat
            face(k, ([(*a, z0), (*b, z1), (*c, z1), (*d, z0)], m), ([(*d, z0), (*d, z0 - .45), (*a, z0 - .45), (*a, z0)], m))
        face(k, ([(*e[3], z + h - .22), (*e[2], z + h + up - .07), (*e[1], z + h + up - .07), (*e[0], z + h - .22)], TRIM))
    elif what < .72:
        gable(k, o, z + h, w * r.uniform(.2, .34), mat, mat, .4)
    elif what < .86:
        # A tent to one point.
        e, c = grown(o, .4), middle(o)
        k.put([(*a, z + h - .1) for a in e] + [(*c, z + h + w * .45)], [((i, (i + 1) % 4, 4), mat if i % 2 else r.choice((mat, STONE)), 0, None) for i in range(4)] + [((3, 2, 1, 0), TRIM, 0, None)])
    else:
        bow(k, o, z + h, w * .26, mat, mat, .3, 4)
    i = r.randrange(4)
    a, b = grown(o, -.5)[i], grown(o, -.5)[(i + 1) % 4]
    k.bar((*a, z + .5), (*b, z + .5), .9, 1.05, r.choice((TRIM, STONE, DECK)), r.choice((HULL, SHELL, STONE, BANDS)))
    less(k, 0)
    c = middle(o)
    if r.random() < .5:
        k.box(c[0] - .3, c[0] + .3, c[1] - .3, c[1] + .3, z + h - .9, z + h - .5, LAMP)
    if r.random() < .5:
        j = (i + 2) % 4
        a, b = grown(o, -.8)[j], grown(o, -.8)[(j + 1) % 4]
        for f in (.25, .6):
            x, y, t = lerp(a[0], b[0], f), lerp(a[1], b[1], f), r.uniform(.6, 1.5)
            stand(k, x - .5, x + .5, y - .45, y + .45, z, z + t, r.choice((HULL, SHELL, MACHINE, STONE)))


def string(k, a, b, z, n=5, sag=1.2):
    """Lamps on a wire over an alley."""
    way = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), z - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    for u, v in zip(way, way[1:]):
        k.bar(u, v, .06, .06, TRIM)
        less(k, 0, 1)
        k.box(v[0] - .16, v[0] + .16, v[1] - .16, v[1] + .16, v[2] - .38, v[2] - .02, LAMP)
        less(k, 1)


def vieux2(k, p, s):
    """The covered market: stalls under cloth and old sheet, hundreds of them, in a web of alleys that all end on a small
    square; beside it the hall, a hull laid keel up on its frames when there was still nothing else here."""
    r = random.Random(s * 13 + 4)
    z = 33.0
    if k.far:
        ground(k, 65, z, 50.5, UNDER, ROOF)
        mats = (HULL, SHELL, STONE, DECK)
        with laid(k):
            for i, q in enumerate(lots_of(r, (-50, 50, -50, 50), 15, [])[:28]):
                gable(k, quad(q, 1.2, .9), z + 3 + (7.4 if i % 4 == 0 else i % 3), 3, mats[(i * 3 + i // 4) % 4], STONE, .2, False)
                if i % 4 == 0:
                    body(k, quad(q, 1.5, .9), z - 1, z + 10.4, STONE)
        return
    square_, hall = (9, -5, 11.5), rect(-39, -9, -1, 17)
    ground(k, 65, z, 50.4, UNDER, ROOF)
    with laid(k):
        plots = lots_of(r, (-50.6, 50.6, -50.6, 50.6), k.by(5.0, 7.6, 20), [])
        for q in plots:
            own = random.Random(r.random())
            o = quad(q)
            c, w, d = middle(o), q[1] - q[0], q[3] - q[2]
            if math.hypot(c[0] - square_[0], c[1] - square_[1]) < square_[2] + 1 or (-41.6 < c[0] < -6.4 and -4 < c[1] < 20):
                continue
            edge = max(abs(c[0]), abs(c[1])) > 44.4
            up = own.choice((.12, .25, .4, 1.0, 1.3))
            if (edge and own.random() < .55) or own.random() < .07:
                # An old shop, its goods on the ground floor, its people over them.
                g = grown(o, -own.uniform(.3, .8))
                hut(k, g, z, own.choice((6.4, 7.0, 9.6)), own, .5, .8)
                continue
            if k.near:
                if own.random() < .07:
                    continue
                if up > .3:
                    k.loft([(grown(o, -.35), z - .1), (grown(o, -.35), z + up)], TRIM, own.choice((DECK, STONE, ROOF, PLATES)))
                    less(k, -2)
            stall(k, grown(o, -own.uniform(.75, 1.25)), z + (up if k.near and up > .3 else .0 if k.near else .3), own, 1.0 if own.random() < .8 else 1.5)
        # The hall: a keel, ribs that come through the plates, a door cut in its side.
        a, b, c, d = -39.0, -9.0, -1.0, 17.0
        m, n = (c + d) / 2, k.by(8, 5, 3)
        half = lambda x: 8.6 * (1 - max(0, abs(x + 24) - 8) ** 2 / 210)
        xs = [lerp(a, b, i / k.by(8, 4, 2)) for i in range(k.by(9, 5, 3))]
        sect = lambda x, e=0.0: [(x, m + (half(x) + e) * math.cos(PI * j / n), z + .9 + (half(x) * 1.36 + e) * math.sin(PI * j / n) ** .8) for j in range(n + 1)]
        v = [q for x in xs for q in sect(x)]
        f = [((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j), DECK if j in (3, 4) else STONE if (i + j) % 5 else DECK, 1, [(xs[i], 2.4 * j), (xs[i], 2.4 * j + 2.4), (xs[i + 1], 2.4 * j + 2.4), (xs[i + 1], 2.4 * j)]) for i in range(len(xs) - 1) for j in range(n)]
        f += [(tuple(reversed(range(n + 1))), BANDS, 0, None), (tuple(range(len(v) - n - 1, len(v))), BANDS, 0, None)]
        k.put(v, f)
        k.box(a - .4, b + .4, c - .2, d + .2, z - SUNK, z + 1.0, STONE, STONE)
        less(k, 0)
        for x in xs if k.near else xs[::2]:
            way = sect(x, .3)
            k.beam([(x, way[0][1], z)] + way[1:-1] + [(x, way[-1][1], z)], .5, .5, SHELL if abs(x + 24) > 14 else TRIM, (1, 0, 0))
            less(k, -1, -2)
        k.box(-33, -15, m - 1.1, m + 1.1, z + 12.2, z + 14.0, BANDS, ROOF)
        if k.near:
            for x in (-31, -24, -17):
                for y, e in ((c, -1), (d, 1)):
                    k.box(x - 2.2, x + 2.2, *sorted((y - e * 2, y + e * 1.3)), z, z + 4.2, STONE, DECK)
                    with k.wall((x - 2.2, y - 1.3), (x + 2.2, y - 1.3)) if e < 0 else k.wall((x + 2.2, y + 1.3), (x - 2.2, y + 1.3)):
                        panel(k, .5, 3.9, .1 + z, 3.4 + z, .1, LAMP)
            # The square: a round basin, benches, a post with four lamps, carts.
            x, y, q = square_
            circle(k, x, y, q - 1.4, q - .8, z, 26, STONE)
            circle(k, x, y, 4.2, 6.0, z, 20, DECK)
            k.lathe([(3.4, z - SUNK), (3.4, z + .8), (3.0, z + .8), (3.0, z + .5)], 14, [STONE, STONE, TRIM], (x, y), top=WATER, flags=(0,))
            less(k, -2)
            k.lathe([(.7, z), (.45, z + 3), (1.3, z + 3.5), (1.1, z + 3.9), (.3, z + 5.4)], 8, [STONE, TRIM, SHELL, STONE], (x, y), top=SHELL, flags=(0,))
            for i in range(9):
                t = TAU * i / 9 + .2
                u, w = x + 8.3 * math.cos(t), y + 8.3 * math.sin(t)
                if i % 3 == 2:
                    k.lathe([(1.7, z + 2.3), (0, z + 3.4)], 8, (HULL, SHELL, STONE)[i // 3], (u, w), flags=(0,))
                    k.box(u - .08, u + .08, w - .08, w + .08, z, z + 2.6, TRIM)
                    stand(k, u - .6, u + .6, w - .6, w + .6, z, z + .8, STONE)
                else:
                    with k.at(u, w, z, t):
                        stand(k, -.4, .4, -1.3, 1.3, 0, .5, TRIM)
            # Wires of lamps over all of it, from pole to pole.
            poles = [(x + 13 * math.cos(TAU * i / 6), y + 13 * math.sin(TAU * i / 6)) for i in range(6)] + [(-44, -28), (-24, -30), (-4, -38), (22, -40), (42, -28), (44, 4), (38, 28), (16, 34), (-8, 30), (-30, 36), (-46, 26), (-46, 2)]
            for a in poles:
                k.box(a[0] - .14, a[0] + .14, a[1] - .14, a[1] + .14, z - .1, z + 7.6, TRIM)
                less(k, 0)
            for i in range(6):
                string(k, poles[i], poles[(i + 2) % 6], z + 7.4, 6)
            for a, b in ((0, 11), (1, 13), (2, 14), (4, 8), (5, 9), (6, 7), (8, 9), (10, 11), (12, 13), (15, 16), (17, 6)):
                string(k, poles[a], poles[b], z + 7.2, 5, 1.6)
        # A few chimneys of the cooks, their smoke hoods.
        for x, y, t in ((-34, -18, 9), (30, 14, 11), (24, -22, 8), (-12, 40, 10), (38, 40, 12), (-20, -42, 12)):
            k.lathe([(.8, z - .1), (.55, z + t)], k.by(7, 3, 3), TRIM if t % 2 else STONE, (x, y), top=LAMP)
            less(k, -2)
        # Down the street: cellars, hoists, their beams, shops one over another.
        c = rect(-50.4, 50.4, -50.4, 50.4)
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                n = k.by(13, 5, 0)
                for j in range(n):
                    x, w = lerp(1, 100, j / n), 99 / n - 1.2
                    for y in (3, 11.5, 20) if k.near else (6, 18):
                        q = r.random()
                        if q < .3:
                            panel(k, x, x + w, y, y + 6, r.uniform(.4, 1.8), r.choice((STONE, DECK, PLATES, HULL)), ROOF)
                            continue
                        pane(k, x + .4, x + w - .4, y, y + 4.6, .12, LAMP if q < .5 else BANDS)
                        if k.near:
                            tole_ = r.choice((HULL, SHELL, STONE, DECK))
                            k.plate([(x, y + 4.6), (x + w, y + 4.6), (x + w, y + 5.0), (x, y + 5.0)], -SUNK, 2.4, tole_, tole_)
                panel(k, 0, 100.8, 28.6, 29.6, 1.4, STONE, DECK)


# ---- The garden ----

def blob(k, x, y, z0, z1, q, n, r, mat, lean=0.0):
    """A lump of leaves with a belly."""
    a, j = r.uniform(0, TAU), [r.uniform(.84, 1.16) for _ in range(n)]
    o = lambda f, e=0.0: [(x + e + q * f * j[i] * math.cos(a + TAU * i / n), y + q * f * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    h = z1 - z0
    if k.near:
        k.loft([(o(.55), z0), (o(1), z0 + h * .36), (o(.72, lean), z0 + h * .78), ([(x + lean, y)], z1)], mat, flags=(1,))
    else:
        k.loft([(o(.9), z0), (o(.95), z0 + h * .45), ([(x, y)], z1)], mat, flags=(1,))
    less(k, -1)


def tree(k, x, y, z, q, r, mat, kind=None):
    """A tree of `q` metres of crown radius: 0 round, 1 flat on a long trunk, 2 a tall one."""
    kind = r.choice((0, 0, 0, 1, 2)) if kind is None else kind
    q = min(q, 3.7) if kind == 2 else q
    if k.lod:
        return blob(k, x, y, z + q * .3, z + q * (2.5 if kind < 2 else 4.2), q * (1.05 if kind < 2 else .6), 5, r, mat)
    if kind == 2:
        k.loft([(ring(x, y, q * .16, 5), z - .1), (ring(x, y, q * .46, 5), z + q * .8), (ring(x, y, q * .40, 5, .5), z + q * 2.5), ([(x, y)], z + q * 4.4)], mat, flags=(1,))
        return less(k, -1)
    h, e = q * (.8 if kind == 0 else 1.6), r.uniform(-.2, .2) * q
    k.loft([(ring(x, y, q * .11, 4), z - .1), (ring(x + e, y, q * .06, 4), z + h + q * .4)], TRIM)
    less(k, -1, -2)
    x += e
    if kind == 1:
        blob(k, x, y, z + h, z + h + q * .85, q * 1.12, 7, r, mat)
        blob(k, x + q * .3, y - q * .3, z + h + q * .5, z + h + q * 1.25, q * .6, 5, r, mat)
        return
    blob(k, x, y, z + h * .7, z + h + q * 1.4, q * .88, 6, r, mat, q * .12)
    a = r.uniform(0, TAU)
    for f, s in ((0, .6), (2.4, .5)):
        blob(k, x + q * .62 * math.cos(a + f), y + q * .62 * math.sin(a + f), z + h * (.7 + f * .12), z + h + q * (.8 - f * .1), q * s, 5, r, mat)


def path(k, pts, w, z, mat):
    """A way on the ground, as wide as w (its height at each point if z is a function)."""
    n, up = len(pts), z if callable(z) else lambda x, y: z
    side = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        l = math.dist(a, b)
        side.append(((b[1] - a[1]) / l * w / 2, (a[0] - b[0]) / l * w / 2))
    at = lambda i, e: (pts[i][0] + e * side[i][0], pts[i][1] + e * side[i][1], up(*pts[i]))
    face(k, *(([at(i, -1), at(i, 1), at(i + 1, 1), at(i + 1, -1)], mat) for i in range(n - 1)))


def curl(x, y, q, a0, a1, n, squash=1.0):
    return [(x + q * math.cos(lerp(a0, a1, i / n)), y + q * squash * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]


def shore(k, x, y, qx, qy, n, r):
    return [(x + qx * w * math.cos(TAU * i / n), y + qy * w * math.sin(TAU * i / n)) for i, w in ((i, r.uniform(.84, 1.12)) for i in range(n))]


def parc(k, p, s):
    """The garden: a deck given back to grass. A lake with its island, a mound, woods and clearings, ways that go round;
    over the water the bare ribs of a hull, laid across for a bridge. All that is of SHELL here is alive."""
    r, z, G = random.Random(s * 17 + 6), 66.0, SHELL
    if k.far:
        ground(k, 95, z, 51.5, PLATES, G)
        with laid(k):
            mark(k, ring(10, -12, 19, 7, .3), z, WATER, .4)
            k.loft([(ring(-24, 24, 25, 6), z - .1), (ring(-24, 24, 11, 6), z + 7)], G)
            less(k, -2)
            for x, y, q, h in ((-26, 27, 10, 26), (-40, -8, 10, 19), (-31, -38, 13, 21), (36, 38, 12, 20), (12, 40, 9, 16), (43, 0, 8, 19), (38, -42, 11, 21)):
                k.loft([(ring(x, y, q * .72, 5, x), z - .1), (ring(x, y, q * 1.05, 5, x), z + h * .5), ([(x, y)], z + h)], G)
                less(k, -1)
        return
    n = k.by(18, 11, 6)
    lake = shore(k, 10, -13, 24, 18, n, random.Random(4))
    pool = shore(k, 35, 23, 9, 7, k.by(12, 8, 5), random.Random(9))
    o = rect(-49.6, 49.6, -49.6, 49.6)
    e = rect(-52, 52, -52, 52)
    with k.heap("body"):
        k.loft([(o, -.35 * 95), (o, 0), (o, z - 7), (e, z - 2.2), (e, z)], [UNDER, PLATES, STONE, STONE], G, TRIM)
    with k.heap("cut"):
        k.loft([(lake, z - .9), (lake, z + 9)], STONE, STONE, WATER)
        k.loft([(pool, z - .6), (pool, z + 9)], STONE, STONE, WATER)
    # The mound, and a lesser one.
    rise = lambda x, y: z + max(0, 8.4 * (1 - (math.hypot(x + 25, (y - 25) * 1.05) / 24) ** 2)) ** 1.0 if math.hypot(x + 25, (y - 25) * 1.05) < 24 else z
    m = k.by(16, 9, 5)
    with laid(k):
        rings = [([(-25 + q * math.cos(TAU * i / m), 25 + q / 1.05 * math.sin(TAU * i / m)) for i in range(m)], rise(-25 + q, 25) - (.3 if q > 23 else 0)) for q in ((23.9, 19, 13, 7) if k.near else (23.9, 13))]
        k.loft(rings, G, G, flags=(1,))
        less(k, -2)
        k.loft([(ring(39, -34, 12, m), z - .1), (ring(39, -34, 7, m), z + 2.0), (ring(39, -34, 3, m), z + 2.6)], G, G, flags=(1,))
        less(k, -2)
    low = lambda x, y: rise(x, y) + .14
    wet = lambda x, y, d: math.hypot((x - 10) / (24 * 1.1 + d), (y + 13) / (18 * 1.1 + d)) < 1 or math.hypot((x - 35) / (10 + d), (y - 23) / (8 + d)) < 1
    ways = [(curl(10, -13, 30.5, -.35, TAU - .35, k.by(34, 14, 0), .80), 2.6), ([(-20.4, -13), (-30, -10), (-38, -3), (-46, 0), (-51.6, 1)], 2.4), ([(40.4, -10), (46, -9), (51.6, -10)], 2.4), ([(12, 11.4), (10, 20), (6, 30), (7, 40), (5, 51.6)], 2.4), ([(4, -37.4), (0, -44), (1, -51.6)], 2.4)]
    climb = [(-25 + lerp(23, 4, i / 26) * math.cos(-.7 + 5.6 * i / 26), 25 + lerp(23, 4, i / 26) * math.sin(-.7 + 5.6 * i / 26)) for i in range(k.by(27, 1, 1))]
    with laid(k):
        for i, (w, wide) in enumerate(ways):
            path(k, w, wide, z + .13 + .1 * min(i, 1), STONE)
        if k.near:
            path(k, climb, 1.8, lambda x, y: rise(x, y) + .45, STONE)
            # Beds by the ways, benches, lamps.
            for i in range(20):
                a = TAU * i / 20 + .1
                x, y = 10 + 33.6 * math.cos(a), -13 + 27.0 * math.sin(a)
                if max(abs(x), abs(y)) > 49:
                    continue
                if i % 3 == 0:
                    with k.at(x, y, z, a):
                        stand(k, -.3, .3, -1.4, 1.4, .1, .55, STONE)
                    continue
                k.box(x - .1, x + .1, y - .1, y + .1, z, z + 3.6, TRIM)
                less(k, 0, 1)
                k.box(x - .28, x + .28, y - .28, y + .28, z + 3.5, z + 4.0, LAMP)
        # Its kerb of old steel; an island with three pines.
        for w, top in ((lake, .35), (pool, .35)):
            if k.near:
                rim(k, grown(w, -.72), z, top, .7, STONE, .9)
        k.loft([(ring(17, -8, 5.4, 8), z - .95), (ring(17, -8, 3.4, 8), z + .9)], G, G, flags=(1,))
        less(k, -2)
        for x, y, q in ((16, -8, 2.6), (18.4, -9, 2.0), (17.4, -5.8, 1.7)):
            tree(k, x, y, z + .7, q, r, G, 1)
        # The bridge: a keel for a deck, ribs that close over it.
        a, b = (-17.0, -19.0), (5.0, -31.6)
        l, t = math.dist(a, b) + 6, math.atan2(b[1] - a[1], b[0] - a[0])
        with k.at((a[0] + b[0]) / 2 + 1.4, (a[1] + b[1]) / 2 + 2.6, z, t):
            c = k.by(10, 3, 1)
            arc = [(lerp(-l / 2, l / 2, i / c), 0, .2 + 2.4 * math.sin(PI * i / c)) for i in range(c + 1)]
            k.beam(arc, 3.2, .5, TRIM if k.near else STONE, (0, 1, 0))
            for i in range(1, c) if k.near else ():
                x, _, h = arc[i]
                w = 5.6 * math.sin(PI * i / c) ** .5
                k.beam([(x, -1.8, h - .3), (x, -2.6, h + w * .45), (x, -1.9, h + w * .85), (x, 0, h + w), (x, 1.9, h + w * .85), (x, 2.6, h + w * .45), (x, 1.8, h - .3)], .45, .5, STONE, (1, 0, 0))
                less(k, -1, -2)
            for e in (-1.5, 1.5) if k.near else ():
                k.beam([(x, e, h + 1.1) for x, _, h in arc], .12, .12, TRIM, (0, 1, 0))
            if k.near:
                k.beam([(x, 0, h + 5.9 * math.sin(PI * i / c) ** .5) for i, (x, _, h) in enumerate(arc) if 0 < i < c], .5, .6, STONE, (0, 1, 0))
        # On the mound: a round house, open, under a lid of plates.
        x, y, h = -25, 25, rise(-25, 25)
        k.lathe([(4.6, h - 1.2), (4.6, h + .7)], k.by(10, 6, 4), STONE, (x, y), top=DECK, flags=(0,))
        less(k, -2)
        for i in range(k.by(10, 0, 0)):
            t = TAU * i / 10
            k.bar((x + 4 * math.cos(t), y + 4 * math.sin(t), h + .6), (x + 3.7 * math.cos(t), y + 3.7 * math.sin(t), h + 4.6), .3, .4, TRIM)
            less(k, 0, 1)
        k.lathe([(5.6, h + 4.3), (5.4, h + 4.8), (2.0, h + 6.6), (1.3, h + 6.8), (1.3, h + 7.6), (0, h + 9.4)], k.by(10, 6, 4), [STONE, PLATES, TRIM, BANDS, STONE], (x, y), flags=(0,))
        if k.near:
            k.box(x - .5, x + .5, y - .5, y + .5, h + 3.4, h + 4.2, LAMP)
        # Woods, thick at the edges, open by the water; single trees in the meadows.
        got, wood = [], random.Random(s * 5 + 77)
        for x, y, q in ((16, -8, 6), (-25, 25, 6.5), (0, -26, 6), (-14, -20, 5)):
            got.append((x, y, q))
        clear = lambda x, y, d: all(math.dist((x, y), c) > d for w, wide in ways for c in [u for a, b in zip(w, w[1:]) for u in (a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))])
        total = 0
        for _ in range(4000):
            x, y = wood.uniform(-50, 50), wood.uniform(-50, 50)
            dense = math.sin(x * .085 + 1.0) * math.cos(y * .078 - .6) + .35 * math.sin(x * .19 + y * .16) + .5 * (max(abs(x), abs(y)) > 40)
            q = wood.uniform(2.3, 4.5) * k.by(1, 1.25, 1)
            if dense < .28 and wood.random() > .035 or wet(x, y, q * .5) or not clear(x, y, q * .55 + 1):
                continue
            if any(math.hypot(x - a, y - b) < (q + c) * k.by(.72, .84, 1) for a, b, c in got):
                continue
            q = min(q, 53.2 - max(abs(x), abs(y))) if max(abs(x), abs(y)) > 48.6 else q
            if q < 1.6 or total >= k.by(84, 44, 0):
                continue
            got.append((x, y, q))
            tree(k, x, y, low(x, y) - .2, q, r, G)
            total += 1
        # Hedges along the edge, bushes, what hangs over the street.
        for i in range(4):
            with k.at(turn=i * PI / 2):
                for a, b in ((-51, -30), (-26, -8), (10, 28), (32, 51)) if k.near else ((-50, -8), (10, 50)):
                    stand(k, a, b, -51.5, -50.1, z, z + 1.5, G)
                k.box(-52.6, 52.6, -52.6, -52.02, z - .5, z + .4, STONE)
                for j in range(k.by(9, 3, 0)):
                    # A mat of leaves over the edge, its hem uneven.
                    a = lerp(-50, 40, j / k.by(8, 2, 1)) + r.uniform(-2, 2)
                    w = r.uniform(6, 11) * k.by(1, 1.8, 1)
                    m, fall = k.by(8, 2, 1), r.uniform(5, 11)
                    hem = [z - .6 - fall * math.sin(PI * (u + .35) / (m + .7)) ** .6 * r.uniform(.72, 1.1) for u in range(m + 1)]
                    xs = [min(51.8, a + w * u / m) for u in range(m + 1)]
                    y = -52.8
                    face(k, *(([(xs[u], y - .1, hem[u]), (xs[u + 1], y - .1, hem[u + 1]), (xs[u + 1], y, z + .3), (xs[u], y, z + .3)], G) for u in range(m)), *(([(xs[u], y, z + .32), (xs[u + 1], y, z + .32), (xs[u + 1], -50.6, z + .7), (xs[u], -50.6, z + .7)], G) for u in range(m)))
        for i in range(k.by(46, 0, 0)):
            x, y = r.uniform(-50, 50), r.uniform(-50, 50)
            if not wet(x, y, .5) and clear(x, y, 2):
                h, q = low(x, y), r.uniform(.6, 1.4)
                blob(k, x, y, h - .3, h + q * 1.3, q, 5, r, G)
        # Reeds at the water, stones across the pool.
        for i in range(k.by(10, 0, 0)):
            stand(k, 27.4 + 1.6 * i - .5, 28.4 + 1.6 * i - .5, 22.4 + .5 * math.sin(i), 23.5 + .5 * math.sin(i), z - .6, z - .3 + .05, STONE)
        # Under the deck it is still a yard: windows, ribs, planted balconies.
        c = rect(-49.6, 49.6, -49.6, 49.6)
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                for j in range(k.by(12, 6, 0)):
                    x = 99.2 * j / k.by(12, 6, 1)
                    w = 99.2 / k.by(12, 6, 1)
                    if k.near:
                        panel(k, x - .5 + (j == 0) * .6, x + .5 + (j == 0) * .6, 6, z - 8, 1.8, STONE if j % 3 == 0 else TRIM)
                    for u, y in enumerate((12, 24, 36, 47) if k.near else (14, 38)):
                        q = r.random()
                        t = r.choice((7, 8.6, 9.6)) * k.by(1, 2, 1)
                        if q < .62:
                            panel(k, x + 1, x + w - 1, y, y + t, r.uniform(.4, 1.2), BANDS, ROOF)
                        elif q < .8:
                            panel(k, x + 1, x + w - 1, y, y + t, .6, r.choice((PIERS, STONE)), ROOF)
                        if k.near and r.random() < .34:
                            k.box(x + 1, x + w - 1, y - 1.2, y - .1, -.1, 2.5, STONE, G)
                            less(k, 0)
                            a = r.uniform(1.4, 3.4)
                            for f in (0, 1):
                                k.box(x + 1.6 + a * f, x + 1.4 + a * f + a * .9, y - .2, y + r.uniform(.6, 1.6), .8, 2.4, G)
                                less(k, 0)


def grown_tree(k, x, y, z, q, r, mat):
    """One of a wood: seen in the mass of the others, a trunk and one or two lumps, or a fir."""
    f = r.random()
    if k.lod:
        return blob(k, x, y, z + q * .3, z + q * (2.3 if f < .8 else 3.4), q * (1.12 if f < .8 else .7), 5, r, mat)
    if f > .8:
        # A fir: two skirts, the upper one narrower.
        j = r.uniform(0, 1)
        k.loft([(ring(x, y, q * .62, 6, j), z + q * .5), (ring(x, y, q * .22, 6, j), z + q * 1.9), (ring(x, y, q * .46, 6, j), z + q * 1.9), ([(x, y)], z + q * 3.6)], mat, flags=(1,))
        return less(k, -1)
    h = q * r.uniform(.6, 1.0)
    k.loft([(ring(x, y, q * .10, 3), z - .1), (ring(x, y, q * .07, 3), z + h + q * .3)], TRIM)
    less(k, -1, -2)
    blob(k, x, y, z + h * .7, z + h + q * r.uniform(1.1, 1.5), q, 6, r, mat, q * r.uniform(-.2, .2))
    if f < .4:
        a = r.uniform(0, TAU)
        blob(k, x + q * .6 * math.cos(a), y + q * .6 * math.sin(a), z + h * .6, z + h + q * .7, q * .62, 5, r, mat)


def parc2(k, p, s):
    """The wood: a hill in four terraces between old walls of plate, thick with trees; one straight stair from the street to
    the top, a canal no wider than a street of the market that falls from step to step, and low down, in a clearing, the
    carcass of the hull it all grew on. All that is of SHELL here is alive."""
    r, z, G = random.Random(s * 19 + 8), 61.0, SHELL
    steps = (([(-51.6, -17), (-22, -25), (18, -11), (51.6, -19), (51.6, 51.6), (-51.6, 51.6)], 66.4),
             ([(-51.2, 9), (-24, 1), (8, 13), (30, 9), (51.2, 21), (51.2, 51.2), (-51.2, 51.2)], 72.0),
             ([(-33, 32), (-2, 26), (27, 35), (33, 50.8), (-38, 50.8)], 77.4))
    if k.far:
        ground(k, 95, z, 51.9, PLATES, G)
        with laid(k):
            for o, h in steps:
                k.loft([(o, z - .1), (o, h)], STONE, G)
                less(k, -2)
            for x0, y0, x1, y1, h in ((33, -50, 38, -18, z), (33, -13, 38, 11, 66.4), (33, 16, 38, 48, 72)):
                mark(k, rect(x0, x1, y0, y1), h, WATER, .4)
            for x, y, q, h, t in ((-39, -4, 12.5, 66.4, 14), (-38, 22, 13.5, 72, 15), (-20, 41, 13, 77.4, 14), (15, 42, 13.5, 77.4, 13), (15, -31, 16, z, 14), (10, 0, 14, 66.4, 13), (45, 33, 7.5, 72, 13), (-16, 13, 10.5, 72, 13)):
                k.loft([(ring(x, y, q * .9, 5, x), h - .1), (ring(x, y, q, 5, x), h + t * .55), ([(x, y)], h + t)], G)
                less(k, -1)
        return

    def on(x, y):
        """The ground there."""
        h = z
        for o, t in steps:
            if all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > 0 for a, b in zip(o, o[1:] + o[:1])) if t > 77 else y > next((lerp(a[1], b[1], (x - a[0]) / (b[0] - a[0])) for a, b in zip(o, o[1:]) if a[0] <= x < b[0]), 99):
                h = t
        return h
    o, e = rect(-49.6, 49.6, -49.6, 49.6), rect(-52, 52, -52, 52)
    with k.heap("body"):
        k.loft([(o, -.35 * 95), (o, 0), (o, z - 7), (e, z - 2.2), (e, z)], [UNDER, PLATES, STONE, STONE], G, TRIM)
        for w, h in steps:
            k.loft([(w, z - 3), (w, h)], STONE, G, TRIM)
    # The canal: three reaches, each ends at a wall over the next.
    reaches = ((-49.5, -18.6, z), (-13.4, 9.4, 66.4), (16.6, 48, 72.0))
    with k.heap("cut"):
        for y0, y1, h in reaches:
            c = rect(33, 38, y0, y1)
            k.loft([(c, h - .8), (c, h + 3)], STONE, STONE, WATER)
    with laid(k):
        for y0, y1, h in reaches:
            for x0, x1 in ((32.2, 33.02), (37.98, 38.8)):
                k.box(x0, x1, y0 - .4, y1 + .4, h - .1, h + .55, STONE)
                less(k, 0)
        for y0, y1, h0, h1 in ((-18.7, -13.3, z, 66.4), (9.3, 16.7, 66.4, 72.0)):
            # The fall: a chute of plate down steps, a sill over it.
            for i in range(k.by(5, 2, 0)):
                m = k.by(5, 2, 1)
                k.box(33.3, 37.7, lerp(y0, y0 + 3.4, i / m), y0 + 4.2, lerp(h0, h1, i / m) - .4, lerp(h0, h1, (i + 1) / m) - .5, TRIM, WATER)
                less(k, 0)
            k.box(32.4, 38.6, y0 + 3.6, y0 + 4.6, h1 - .3, h1 + .9, STONE)
        # Bridges over it, one flat plate each.
        for y, h in ((-34, z), (-2, 66.4), (31, 72.0)):
            k.box(31, 40, y - 1.3, y + 1.3, h + .5, h + .95, TRIM, STONE)
            for g in (-1.2, 1.2) if k.near else ():
                k.bar((31, y + g, h + 1.9), (40, y + g, h + 1.9), .12, .12, TRIM)
                less(k, 0, 1)
        # The straight stair, its landings, posts with a lamp by twos.
        fronts = (-21.6, 7.4, 27.4)
        up = [z, 66.4, 72.0, 77.4]
        for i, y in enumerate(fronts):
            stairs(k, -10.4, -5.6, y - 8, y + .8, up[i], up[i + 1], 11)
            for x0, x1 in ((-11.4, -10.4), (-5.6, -4.6)):
                k.box(x0, x1, y - 8.4, y + 1.6, up[i] - .1, up[i + 1] + 1.0, PLATES, STONE)
                less(k, 0)
        way = ((-51.8, fronts[0] - 8), (fronts[0] + 1, fronts[1] - 8), (fronts[1] + 1, fronts[2] - 8), (fronts[2] + 1, 50))
        for (y0, y1), h in zip(way, up):
            path(k, [(-8, y0), (-8, y1)], 4.4, h + .14, STONE)
            for y in (y0 + 2.4, y1 - 2.4) if k.near else ():
                for x in (-11.2, -4.8):
                    k.box(x - .12, x + .12, y - .12, y + .12, h, h + 3.4, TRIM)
                    less(k, 0, 1)
                    k.box(x - .28, x + .28, y - .28, y + .28, h + 3.3, h + 3.8, LAMP)
        # Paths that wind off it through the trees, one to a terrace.
        bends = (([(-51.6, -28), (-40, -26), (-26, -29.6), (-16, -31), (-8, -32)], z), ([(-8, -40), (4, -38), (14, -42), (24, -36), (31, -34)], z), ([(40, -34), (46, -30), (51.6, -31)], z),
                 ([(-51, -6), (-42, -9), (-30, -4), (-20, -8), (-8, -6)], 66.4), ([(-8, -8), (4, -4), (14, 1), (24, -4), (31, -2)], 66.4), ([(40, -2), (51, 2)], 66.4),
                 ([(-50.6, 28), (-42, 22), (-32, 24), (-20, 16), (-8, 15)], 72.0), ([(-8, 14), (6, 19), (18, 25), (31, 31)], 72.0), ([(40, 31), (50.6, 36)], 72.0))
        for w, h in bends:
            path(k, curve(w, k.by(4 * len(w), 2 * len(w), 1)), 2.0, h + .24, STONE)
        # The old walls: ribs, sheets come loose, a coping broken here and there, green over the edge.
        for w, h in steps:
            low = h - 5.5
            for a, b in zip(w, w[1:]):
                l = math.dist(a, b)
                if a[0] > b[0] or l < 6:
                    continue
                with k.wall(a, b):
                    n = max(1, round(l / k.by(3.6, 9, 9)))
                    for i in range(n):
                        x = l * (i + .5) / n
                        q = r.random()
                        if q < .5:
                            panel(k, x - .3, x + .3, low, h - .2, .8, TRIM)
                        elif q < .75:
                            pane(k, x - 1.5, x + 1.5, low + .3, h - 1, .14, r.choice((PLATES, DECK, ROOF)))
                        if k.near and q > .3:
                            d = [h - r.uniform(1.0, 4.4) for _ in range(4)]
                            for u in range(3):
                                g = [x - 1.8 + 1.2 * v for v in (u, u + 1)]
                                face(k, ([(g[0], d[u], .95), (g[1], d[u + 1], .95), (g[1], h + .2, .9), (g[0], h + .2, .9)], G))
        # The carcass: a keel, ribs of a hull, some whole, some broken; a skin of plates left on one flank.
        cx, cy, n = -29.5, -40.5, k.by(12, 7, 1)
        with k.at(cx, cy, z, .10):
            k.box(-19.6, 18, -.6, .6, -.2, .7, TRIM, DECK)
            sect = lambda w, h: [(-w * .35, 0), (-w * .86, h * .22), (-w, h * .52), (-w * .84, h * .82), (-w * .45, h)]
            ribs = []
            for i in range(n):
                f = i / (n - 1)
                x, w, h = lerp(-19, 17, f), 7.4 * math.sin(PI * (.16 + .74 * f)) ** .7, 11.5 * math.sin(PI * (.22 + .62 * f)) ** .8
                c = sect(w, h)
                ribs.append((x, c))
                for e in (-1, 1):
                    m = 5 if (i * 5 + (e > 0) * 2) % 7 > 2 else 4 if (i + (e > 0)) % 3 else 3
                    k.beam([(x, e * -y, v) for y, v in [(0, .1)] + c[:m]], .55, .6, STONE if (i + e) % 4 else DECK, (1, 0, 0))
                    less(k, -1, -2)
            for i in range(len(ribs) - 1):
                # (Outside and inside: one looks through it.)
                (xa, a), (xb, b) = ribs[i], ribs[i + 1]
                for j in range(4):
                    if (i * 3 + j * 5) % 7 < (4 if j < 2 else 2) and not (k.lod and j > 2):
                        q = [(xa, -a[j][0] + .35, a[j][1]), (xb, -b[j][0] + .35, b[j][1]), (xb, -b[j + 1][0] + .35, b[j + 1][1]), (xa, -a[j + 1][0] + .35, a[j + 1][1])]
                        m = (STONE, DECK, PLATES)[(i + j) % 3]
                        face(k, (q, m), ([(x, y - .12, v) for x, y, v in q[::-1]], m))
            k.beam([(x, 0, c[4][1] + .1) for x, c in ribs[2:-3 if k.near else None]], .5, .5, STONE, (0, 1, 0))
            for i in range(k.by(5, 0, 0)):
                # Plates fallen in the grass; ivy in the hold.
                with k.at(r.uniform(-17, 16), r.choice((-1, 1)) * r.uniform(8.6, 10.0), 0, r.uniform(0, 3)):
                    k.box(-1.6, 1.6, -1.0, 1.0, .02, .22 + .1 * i, r.choice((STONE, DECK, PLATES)))
                    less(k, 0)
                blob(k, -15 + 7 * i, r.uniform(-2, 2), .1, 2.2, 1.6, 5, r, G)
        # A ring of old plates stood on end, in the clearing of the second terrace.
        for i in range(k.by(9, 5, 0)):
            a = TAU * i / k.by(9, 5, 1)
            if k.near and i == 5:
                continue
            with k.at(14 + 6.4 * math.cos(a), -1 + 5.8 * math.sin(a), 66.3, a):
                k.loft([(rect(-.3, .3, -1.1, 1.1), 0), (rect(-.3, .3, -.8, .9), 3.4 + 1.6 * (i * 2 % 3))], STONE if i % 3 else DECK)
                less(k, -2)
        # At the top, where the stair ends: a wall of three blades and a bench, the whole port to look at.
        for x, h in ((-13, 7.5), (-8, 10.5), (-3, 8.5)):
            k.loft([(rect(x - 1.9, x + 1.9, 48.6, 49.6), 77.3), (rect(x - .9, x + .9, 48.9, 49.6), 77.4 + h)], STONE, STONE)
            less(k, -2)
        # The wood.
        spots = [c for w, h in bends for c in curve(w, 14)] + [(-8, -51 + 3 * i) for i in range(35)] + [(35.5, -50 + 3 * i) for i in range(34)]
        got, wood = [], random.Random(s * 7 + 31)
        for _ in range(9000):
            x, y = wood.uniform(-50, 50), wood.uniform(-50, 50)
            q = wood.uniform(2.7, 4.3) * k.by(1, 1.4, 1)
            if len(got) >= k.by(158, 58, 0):
                break
            if math.hypot((x - cx) / (23 + q * .4), (y - cy) / (11.4 + q * .4)) < 1 or math.hypot(x - 14, y + 1) < 8.4 + q * .4 or math.hypot(x - 20, y + 48) < 7:
                continue
            if any(math.hypot(x - a, y - b) < q * .62 + (3.0 if b_ else 1.5) for (a, b), b_ in ((c, i >= len(spots) - 69) for i, c in enumerate(spots))):
                continue
            h = on(x, y)
            # (Not astride a wall.)
            if any(on(x + a, y + b) != h for a, b in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))) or any(math.hypot(x - a, y - b) < (q + c) * k.by(.60, .60, 1) for a, b, c in got):
                continue
            q = min(q, 53.0 - max(abs(x), abs(y)))
            if q < 1.7:
                continue
            got.append((x, y, q))
            grown_tree(k, x, y, h - .15, q, r, G)
        for i in range(k.by(60, 0, 0)):
            x, y = r.uniform(-50, 50), r.uniform(-50, 50)
            if all(math.hypot(x - a, y - b) > 2.6 for a, b in spots) and on(x, y) == on(x, y + 1.4) == on(x, y - 1.4):
                q = r.uniform(.7, 1.5)
                blob(k, x, y, on(x, y) - .3, on(x, y) + q * 1.2, q, 5, r, G)
        # The rim over the street: a beam, creepers that fall from it; below, buttresses and windows by tiers.
        for i in range(4):
            with k.at(turn=i * PI / 2):
                k.box(-52.6, 52.6, -52.6, -52.02, z - .5, z + .3, STONE)
                for j in range(k.by(13, 4, 0)):
                    a, w = lerp(-51, 45, j / k.by(12, 3, 1)) + r.uniform(-1, 1), r.uniform(3, 7) * k.by(1, 2, 1)
                    m, fall = k.by(4, 2, 1), r.uniform(4, 17)
                    xs = [min(51.8, a + w * u / m) for u in range(m + 1)]
                    hem = [z - .6 - fall * math.sin(PI * (u + .5) / (m + 1)) * r.uniform(.7, 1.1) for u in range(m + 1)]
                    face(k, *(([(xs[u], -52.9, hem[u]), (xs[u + 1], -52.9, hem[u + 1]), (xs[u + 1], -52.8, z + .4), (xs[u], -52.8, z + .4)], G) for u in range(m)))
                # Where a terrace ends over the street, its wall: ribs, old sheets, creepers from its own edge.
                for j in range(k.by(25, 9, 0)):
                    a, w = lerp(-49.6, 46, j / k.by(24, 8, 1)), k.by(3.0, 7, 1)
                    u, v = [(x * math.cos(i * PI / 2) + 50.3 * math.sin(i * PI / 2), x * math.sin(i * PI / 2) - 50.3 * math.cos(i * PI / 2)) for x in (a, a + w)]
                    h, g = min(on(*u), on(*v)), r.random()
                    if h < z + 1:
                        continue
                    if g < .55 or not k.near:
                        hem = [h - r.uniform(1.5, h - z + 1) for _ in range(4)]
                        face(k, *(([(a + w * b / 3, -51.98, hem[b]), (a + w * (b + 1) / 3, -51.98, hem[b + 1]), (a + w * (b + 1) / 3, -51.9, h + .3), (a + w * b / 3, -51.9, h + .3)], G) for b in range(3)))
                    elif g < .8:
                        face(k, ([(a, -51.75, z + .6), (a + w, -51.75, z + .6), (a + w, -51.75, min(h - 1, z + 4.6)), (a, -51.75, min(h - 1, z + 4.6))], r.choice((PLATES, DECK, BANDS))))
                    if k.near and j % 2:
                        k.box(a - .35, a + .35, -52.0, -50.7, z, h + .5, TRIM)
                        less(k, 0, 4)
        c = o
        for i in range(4):
            with k.wall(c[i], c[(i + 1) % 4]):
                n = k.by(8, 4, 0)
                for j in range(n):
                    x, w = 99.2 * j / n, 99.2 / n
                    if k.near:
                        with k.upright():
                            k.loft([(rect(x + .4, x + 2.4, -2.9, .1), 2), (rect(x + .7, x + 2.1, -.6, .1), z - 8)], STONE if j % 2 else PLATES)
                            less(k, -1, -2)
                    for y in (10, 22, 34, 45) if k.near else (30,):
                        q = r.random()
                        t = 6.6 if k.near else 13
                        panel(k, x + 3, x + w - .4, y, y + t, r.uniform(.4, 1.3), BANDS if q < .66 else r.choice((PIERS, STONE)), ROOF)
                        if k.near and q < .3:
                            k.box(x + 3.4, x + w - .8, y + t - .1, y + t + 1.0, .1, 1.9, G)
                            less(k, 0)


# ---- Towers ----

def cab(k, z, q, h, n, turn=0.0, deck=1.16, glass=BANDS):
    """A cabin round a stem: its deck, glass that leans out under a lid, a rail, lamps under the edge."""
    if k.far:
        return k.loft([(ring(0, 0, q, n, turn), z), (ring(0, 0, q, n, turn), z + h)], glass, ROOF)
    o = lambda w: ring(0, 0, w, n, turn)
    k.loft([(o(q * .52), z - q * .34), (o(q * deck), z - .9), (o(q * deck), z + .2)], [PLATES, SHELL], DECK, TRIM)
    k.loft([(o(q * .88), z), (o(q * .90), z + 1.3), (o(q * 1.0), z + h - 1.6), (o(q * .98), z + h - 1.5)], [STONE, glass, STONE], ROOF, TRIM)
    k.loft([(o(q * 1.07), z + h - 1.7), (o(q * 1.09), z + h - .8), (o(q * .80), z + h + .4)], [SHELL, PLATES], ROOF, TRIM)
    if not k.near:
        return
    with laid(k):
        a, b, c, d = o(q * .905), o(q * 1.005), o(q * deck * .985), o(q * deck * .97)
        for i in range(n):
            j = (i + 1) % n
            # Its bars, three to a side; the rail; a lamp under every other edge.
            for f in (0, .33, .67):
                u, v = [(lerp(e[i][0], e[j][0], f), lerp(e[i][1], e[j][1], f)) for e in (a, b)]
                k.bar((*u, z + 1.2), (*v, z + h - 1.7), .28, .34, TRIM)
                less(k, 0, 1)
            k.bar((*c[i], z + 1.3), (*c[j], z + 1.3), .14, .14, SHELL)
            less(k, 0, 1)
            k.bar((*c[i], z + .1), (*c[i], z + 1.4), .16, .16, TRIM)
            less(k, 0, 1)
            if i % 2 == 0:
                m = middle([d[i], d[j]])
                k.box(m[0] - .5, m[0] + .5, m[1] - .5, m[1] + .5, z + .1, z + .5, ENGINE)


def dish(k, x, y, z, q, turn, up=.7, mat=STONE):
    """A dish on its fork."""
    if k.far:
        return
    k.loft([(square(x, y, q * .7), z - SUNK), (square(x, y, q * .4), z + q * .9)], TRIM)
    less(k, -2)
    n = k.by(12, 6, 4)
    with k.at(x, y, z + q * 1.1, turn), k.frame(Matrix.Rotation(PI / 2 - up, 4, "Y")):
        k.lathe([(q * .16, -q * .16), (q * .62, q * .04), (q, q * .34), (q * .97, q * .40), (q * .60, q * .13), (0, q * .02)], n, [mat, mat, SHELL, STONE, STONE], flags=(1,))
        if k.near:
            for i in range(3):
                t = TAU * i / 3
                k.bar((q * .8 * math.cos(t), q * .8 * math.sin(t), q * .3), (0, 0, q * .86), .14, .14, TRIM)
                less(k, 0, 1)
            k.box(-q * .09, q * .09, -q * .09, q * .09, q * .78, q * .98, SHELL)


def vigie(k, p, s):
    """The port's eye: a stout stem of pale plates, two cabins of glass set close about its middle, one higher, a last one at
    its head, each smaller than that under it; three raking plates hold it, what listens stands on the roofs."""
    r = random.Random(s * 5 + 21)
    rooted(k, facet(rect(-43, 43, -43, 43), 12)[0] if not k.far else rect(-41, 41, -41, 41), 44, 260)
    cabs = ((84, 25.6, 12.0, 12), (100, 22.6, 10.0, 12), (156, 19.0, 9.0, 10), (209, 14.6, 9.0, 10))
    stem = ((44, 23), (82, 21.5), (112, 18.4), (154, 13.6), (167, 12.6), (207, 8.8), (222, 5))
    with k.heap("body"):
        n = k.by(12, 7, 5)
        k.loft([(ring(0, 0, q, n), z) for z, q in (stem if not k.far else (stem[0], stem[3], stem[4], stem[6]))], [STONE, PLATES, STONE, STONE, STONE, TRIM], ROOF, TRIM)
    with laid(k) if k.far else k.heap("add"):
        for z, q, h, n in (cabs if not k.far else (cabs[0], cabs[2], cabs[3])):
            cab(k, z, q, h, k.by(n, 7, 5), .16, 1.13)
        for i in range(3):
            with k.at(turn=i * TAU / 3 + .5):
                t = (150, 124, 82)[i]
                q = [(8, 30), (41, 30), (40.4, 56), (33, 72), (lerp(33, 20, .5), lerp(72, t - 6, .5)), (20, t - 6), (14, t), (6, t)]
                q = [q[j] for j in (0, 1, 3, 5, 7)] if k.far else q
                tole(k, q, -2.6, 2.6, STONE if i % 2 else PLATES, SHELL if k.near else None, SHELL)
        if not k.far:
            k.lathe([(3.4, 216), (2.4, 236), (1.3, 244), (.8, 245), (0, 259.6)], k.by(8, 5, 4), [PLATES, STONE, TRIM, TRIM], flags=(0,))
    if k.far:
        with laid(k):
            k.mast(0, 0, 217, 2.2, 42)
            for x0, x1, y0, y1, h, m in ((-40, -14, -39, -12, 62, PLATES), (12, 40, 14, 38, 56, STONE)):
                k.box(x0, x1, y0, y1, 43, h, m, DECK)
                less(k, 0)
        return
    with laid(k):
        # The stem between two cabins: windows, mains, lifts in glass.
        for (z0, a), (z1, b) in zip(stem, stem[1:]):
            lo, hi = z0 + 2, z1 - 5
            if z0 in (82, 154, 207) or hi - lo < 6:
                continue
            for i in range(k.by(12, 7, 0)):
                t = TAU * (i + .5) / k.by(12, 7, 1)
                u, v = math.cos(t), math.sin(t)
                f0, f1 = [lerp(a, b, (z - z0) / (z1 - z0)) * math.cos(PI / k.by(12, 7, 5)) for z in (lo, hi)]
                w = a * .15
                if i % 3 != 1:
                    # Tall windows between blades, broken at their own heights.
                    for g, e in ((.0, .28 + .1 * (i % 2)), (.42 + .1 * (i % 2), .94)) if k.near else ((0, .9),):
                        k.bar((u * lerp(f0, f1, g), v * lerp(f0, f1, g), lerp(lo, hi, g)), (u * lerp(f0, f1, e), v * lerp(f0, f1, e), lerp(lo, hi, e)), w * 2, .9, BANDS if i % 4 else PIERS)
                else:
                    mains(k, [(u * (f0 + .8), v * (f0 + .8), lo - 2), (u * (f1 + .8), v * (f1 + .8), hi + 2)], .55, SHELL)
        # The keels: windows on their flats, a line of light down the edge.
        for i in range(3):
            with k.at(turn=i * TAU / 3 + .5):
                t = (150, 124, 82)[i]
                prof = [(8, 30), (41, 30), (40.4, 56), (33, 72), (lerp(33, 20, .5), lerp(72, t - 6, .5)), (20, t - 6), (14, t), (6, t)]
                for y, e in ((-2.6, -1), (2.6, 1)):
                    flat(k, prof, y, e, 47, 82, r, inner=21, rows=(9, 13), step=9, mix=OFFICES, ledge=.8)
                for a, b in zip(prof[2:5], prof[3:6]):
                    line(k, (a[0] + .4, 0, a[1] + 1), (b[0] + .4, 0, b[1] - 1), .7, LAMP if i else ENGINE)
        # Blades down its length, from cabin to cabin.
        for i in range(k.by(12, 0, 0)):
            with k.at(turn=TAU * i / 12):
                for (z0, a), (z1, b) in ((stem[0], stem[1]), (stem[2], stem[3]), (stem[4], stem[5])):
                    k.bar((a + .1, 0, z0), (b + .1, 0, z1), .8, 1.6, SHELL if i % 6 == 0 else TRIM)
                    less(k, 0, 1)
        # Radars: a dish on the lowest roof and the third, a bar that turns on the last but one.
        dish(k, 17.6, 11.0, 110.4, 4.4, .6, .6)
        dish(k, -20.6, -2, 110.4, 3.0, 3.2, .9)
        dish(k, 14.8, -5, 165.2, 3.0, -.5, .5)
        dish(k, -12.6, 9, 165.2, 2.4, 2.6, .8)
        dish(k, 6, -34, 43.9, 5.0, -1.4, .7)
        with k.at(turn=.7):
            for z, w in ((218.4, 11), (228, 7.0)):
                k.lathe([(1.0, z - .4), (1.0, z + 2.4)], k.by(8, 5, 4), TRIM, top=TRIM)
                for y in (-.8, 1.0) if k.near else (-.8,):
                    k.box(-w, w, y - .3, y + .3, z + 2.4, z + 4.4, STONE if y < 0 else TRIM)
        for a in range(k.by(5, 0, 0)):
            k.mast(10 * math.cos(a * 1.257), 10 * math.sin(a * 1.257), 218.2, .22, 7 + a % 3 * 2, 4)
        # The foot: a pad, offices, hangars, their roofs.
        for x0, x1, y0, y1, h, m in ((-40, -15, -39, -14, 62, PLATES), (14, 40, 15, 38, 56, STONE), (-40, -20, 20, 39, 52, STONE)):
            k.box(x0, x1, y0, y1, 43, h, m, DECK)
            less(k, 0)
            c = rect(x0, x1, y0, y1)
            for i in range(4):
                skin(k, (*c[i], 45), (*c[(i + 1) % 4], 45), (*c[(i + 1) % 4], h), (*c[i], h), r, rows=(6, 9), step=8, mix=OFFICES, ledge=.7)
            rim(k, c, h, .5, .5)
            plant(k, (x0 + 1, x1 - 1, y0 + 1, y1 - 1), h, r, 9, .8, .6)
        k.lathe([(9, 43), (9, 47.4), (13.4, 49.4), (13.4, 50.4)], k.by(16, 8, 5), [PIERS, TRIM, SHELL], (26.4, -26.4), top=DECK, flags=(0,))
        circle(k, 26.4, -26.4, 8, 8.8, 50.4, k.by(20, 8, 4), STONE)
        ship(k, 26.4, -26.4, 50.4, .8, .62)
        rim(k, facet(rect(-43, 43, -43, 43), 12)[0], 44, .7, .5)
        freight(k, (14, 40, -8, 6), 44, r, 2, .9)
        for x, y in ((41, -10), (-41, 0), (0, 41), (4, -41)):
            flood(k, x, y, 44, 12)


def centrale(k, p, s):
    """The power of the quarter: two cooling towers of unlike size, across from them the reactor in its ribbed drum, the
    turbine hall as long as the site, boilers in steps, two stacks over all."""
    r, z = random.Random(s * 5 + 22), 46.0
    o = rect(-114.6, 114.6, -114.6, 114.6)
    rooted(k, o if k.far else facet(o, 10)[0], z, 230, PLATES)
    towers = ((-62, -58, 47, 128), (-70, 48, 37, 98))
    spot = (22, -58)
    keep = [(-34, z - 1), (34, z - 1), (34, z + 46), (24, z + 58), (24, z + 84), (12, z + 96), (-14, z + 96), (-24, z + 74), (-34, z + 66)]
    if k.far:
        with laid(k):
            for x, y, q, h in towers:
                k.lathe([(q, z), (q * .66, z + h * .7), (q * .68, z + h)], 6, STONE, (x, y), top=MACHINE)
                less(k, -2)
            k.lathe([(40, z), (40, z + 60), (26, z + 84), (0, z + 94)], 6, [STONE, STONE, SHELL], spot)
            less(k, -1)
            k.box(74, 113, -112, 70, z - 1, z + 38, PLATES, ROOF)
            less(k, 0)
            with k.at(30, 72):
                tole(k, [keep[i] for i in (0, 1, 2, 4, 5, 6, 8)], -30, 30, PLATES, STONE)
            for x, y, h in ((18, 28, 183), (34, 28, 160)):
                k.lathe([(6.4, z), (4.6, z + h)], 4, SHELL if x < 20 else STONE, (x, y), top=LAMP)
                less(k, -2)
        return
    # The reactor: a drum in ribs under its dome, a skirt of plant.
    with k.heap("body"):
        k.lathe([(47, z - 1), (47, z + 13), (41, z + 17), (38, z + 17), (38, z + 58), (36, z + 66), (28, z + 78), (15, z + 87), (6, z + 90), (6, z + 95), (0, z + 96)], k.by(32, 14, 8), [PLATES, ROOF, ROOF, STONE, SHELL, STONE, STONE, STONE, TRIM, TRIM], spot)
        with k.at(30, 72):
            for y0, y1, f, m in ((-34, -13, .84, STONE), (-11, 11, 1.0, PLATES), (13, 34, .92, STONE)):
                tole(k, [(x, h if h < z else z + (h - z) * f) for x, h in keep], y0, y1, m, STONE if m == PLATES else PLATES, ROOF)
    vault(k, 76, 112, -112, 70, z, 16, 20, r, 16, ROOF)
    with laid(k):
        for x, y, q, h in towers:
            cooler(k, x, y, z, q, h)
        with k.at(*spot):
            for i in range(k.by(24, 8, 0)):
                with k.at(turn=TAU * (i + .5) / k.by(24, 8, 1)):
                    c = math.cos(PI / k.by(32, 14, 8))
                    tole(k, [(37 * c, z + 16), (46, z + 13), (43, z + 40), (40.4, z + 62), (30, z + 78.6), (28 * c, z + 77), (37 * c, z + 60)], -.8, .8, TRIM if i % 6 else SHELL)
            for f, q, m in ((26, 38.6, TRIM), (44, 38.6, SHELL)) if k.near else ():
                k.hoop([(q - 1, z + f), (q + .4, z + f), (q + .4, z + f + 1.6), (q - 1, z + f + 1.6)], 32, m)
            for i in range(k.by(12, 0, 0)):
                with k.at(turn=TAU * (i + .5) / 12):
                    if i % 4 != 1:
                        k.box(46, 47.9, -5, 5, z + 2, z + 10, (BANDS, PIERS, BANDS, STONE)[i % 4], ROOF)
                        less(k, 3)
                    else:
                        k.box(44, 52, -6, 6, z - SUNK, z + 15, STONE, DECK)
                        k.box(51.9, 52.3, -4, 4, z + 1, z + 9, LAMP)
        # The turbine hall, a vault along the east side; its ducts to the reactor.
        for i in range(k.by(7, 3, 0)):
            y = lerp(-98, 56, i / k.by(6, 2, 1))
            stand(k, 71.4, 75, y - 5, y + 5, z, z + 14, MACHINE, ROOF)
            if i in (1, 2, 3):
                mains(k, [(72, y, z + 11), (68, y, z + 11), (62, lerp(y, -58, .6), z + 11), (56, lerp(y, -58, .8), z + 11)], 2.2, STONE if i % 2 else SHELL)
        # The boilers in steps: storeys on their flats, belts, bunkers.
        with k.at(30, 72):
            for y, e, f in ((-34, -1, .84), (34, 1, .92)):
                flat(k, [(x, h if h < z else z + (h - z) * f) for x, h in keep], y, e, z + 2, z + 90 * f, r, rows=(9, 13, 17), step=12, mix=PLANT)
            for (y0, y1), f in (((-34, -13), .84), ((-11, 11), 1.0), ((13, 34), .92)):
                for j in range(k.by(5, 2, 0)):
                    h = z + 3 + j * k.by(8, 20, 1) * f
                    k.box(33.9, 35.6, y0 + 1, y1 - 1, h, h + 5.4, (BANDS, PIERS, BANDS)[j % 3], ROOF)
                    less(k, 3)
                    if j < 4:
                        k.box(-35.8, -33.9, y0 + 1, y1 - 1, h, h + 5.4, (PIERS, BANDS, MACHINE)[j % 3], ROOF)
                        less(k, 5)
                k.box(33.4, 34.6, y0 - .3, y1 + .3, z + 46 * f - 1.5, z + 46 * f + .5, SHELL)
                plant(k, (-12, 11, y0 + 1, y1 - 1), z + 96 * f, r, 21, 1, .9)
        for x, y, q, h in ((18, 27, 6.0, 183.6), (34, 25, 5.0, 160)):
            stack(k, x, y, z, q, h, 5)
        k.bar((18, 38, z + 30), (18, 27, z + 26), 8, 7, STONE)
        k.bar((34, 38, z + 30), (34, 25, z + 26), 7, 6, STONE)
        # The belt that climbs to the bunkers, from the heap where it lands.
        k.bar((-20, 112, z + 4), (12, 84, z + 98), 5, 5, PIERS, ROOF)
        lattice(k, (-20, 112, z - .5), (12, 84, z + 93.5), 5, 3.4, 11, SHELL, .5)
        for x, y, q, h in ((-26, 104, 9, 9), (-10, 108, 6, 6)):
            k.lathe([(q, z - SUNK), (0, z + h)], k.by(12, 7, 5), ROOF, (x, y), flags=(0,))
            less(k, -1)
        # The yard of wires.
        for i in range(k.by(6, 3, 0)):
            x = -52 + 11 * i * k.by(1, 2, 1)
            for y in (80, 100):
                for d in (-1.6, 1.6):
                    k.bar((x + d - 40, y, z - SUNK), (x + d * .3 - 40, y, z + 18), .6, .6, TRIM)
                    less(k, 0, 1)
            k.box(x - 41, x - 39, 78, 102, z + 17.4, z + 18.6, SHELL)
            if k.near:
                stand(k, x - 37, x - 31, 86, 94, z, z + 6, MACHINE if i % 2 else STONE, TRIM)
                for j in range(3):
                    k.lathe([(.8, z + 5.9), (.4, z + 7.4), (.8, z + 8.2), (.3, z + 10.4)], 6, SHELL, (x - 36 + 2 * j, 90), top=TRIM, flags=(0,))
                    less(k, -2)
                    k.bar((x - 40, 82 + 8 * j, z + 17.4), (x - 29, 82 + 8 * j, z + 17.4), .2, .2, TRIM)
                    less(k, 0, 1)
        # What stands between: tanks, plant, racks, the stairs of the deck.
        for x, y, q, h, m in ((-14, 6, 9, 15, STONE), (-14, -10 + 34, 6, 11, SHELL), (58, 12, 8, 13, STONE), (58, 32, 5.6, 17, STONE), (-104, 2, 7, 10, STONE), (-108, 22, 4.6, 8, HULL)):
            tank(k, x, y, z, q, h, (0, 2, 1, 0, 0, 2)[int(q) % 6], m, q)
        rack(k, (-30, -4), (56, -4), z, 9, r, 4, 18)
        rack(k, (66, -110), (66, 72), z, 7, r, 3, 20)
        plant(k, (-20, 60, -112, -106), z, r, 16, .95, 1.2)
        plant(k, (-114, -104, -20, -8), z, r, 9, .95)
        plant(k, (72, 112, 78, 112), z, r, 17, .95, 1.7)
        plant(k, (-32, -4, 36, 66), z, r, 15, .9, 1.4)
        freight(k, (-112, -84, 104, 114), z, r, 3, .8)
        rim(k, facet(o, 10)[0], z, .8, .7)
        c = facet(o, 10)[0]
        for i in range(8):
            a, b = c[i], c[(i + 1) % 8]
            if math.dist(a, b) > 40:
                outside(k, (lerp(a[0], b[0], .02), lerp(a[1], b[1], .02)), (lerp(a[0], b[0], .98), lerp(a[1], b[1], .98)), 24, z - 1, r, 30, False)
        for x, y in ((-112, -110), (112, 74), (111, -112), (-2, 112), (-112, 72)):
            flood(k, x, y, z, 18)


def cheminees(k, p, s):
    """The stacks: a bundle of them rising out of one house of fire, none as high as its neighbour, strapped together by
    decks as far up as there are two to hold."""
    r, z = random.Random(s * 5 + 23), 50.0
    o = rect(-53.5, 53.5, -53.5, 53.5)
    rooted(k, o if k.far else facet(o, 9)[0], z, 420, PLATES)
    # x, y, radius, head, its matters.
    pipes = ((2, 3, 10.6, 419.5, STONE, PLATES), (-20, 9, 8.8, 356, PLATES, STONE), (17, -16, 9.2, 312, PLATES, SHELL), (-10, -20, 8.2, 268, STONE, PLATES), (24, 12, 7.8, 232, STONE, SHELL), (5, 27, 7.0, 196, PLATES, STONE), (-32, -8, 6.4, 172, STONE, SHELL), (37, -5, 5.6, 146, PLATES, STONE))
    houses = ((-49, 49, -48, -29, 86, STONE), (-49, 49, -27, 27, 104, PLATES), (-49, 49, 29, 48, 78, STONE))
    if k.far:
        with laid(k):
            k.loft([(rect(-48, 48, -46, 46), z), (rect(-46, 46, -44, 44), 76), (rect(-36, 40, -30, 34), 102)], [PLATES, STONE], DECK)
            less(k, -2)
            for x, y, q, h, m, b in pipes[:7]:
                k.lathe([(q * 1.25, 74), (q * .84, h)], 5, m, (x, y), top=LAMP)
                less(k, -2)
        return
    with k.heap("body"):
        for x0, x1, y0, y1, h, m in houses:
            tole(k, [(x0, z - 6), (x1, z - 6), (x1, h - 18), (x1 - 8, h - 6), (x1 - 9, h), (x0 + 12, h), (x0 + 9, h - 14), (x0, h - 22)], y0, y1, m, PLATES if m == STONE else STONE, ROOF)
        k.box(-42, 42, -40, 40, z - 6, 74, TRIM, ROOF)
    n = k.by(16, 9, 5)
    with laid(k):
        for x, y, q, h, m, b in pipes:
            # A foot, a long draw, three painted bands, the rolled lip, a mouth of fire.
            l = h - 72
            prof = [(q * 1.35, 72), (q * 1.28, 72 + l * .12), (q * 1.04, 72 + l * .22), (q * .90, 72 + l * .62), (q * .885, 72 + l * .68), (q * .84, 72 + l * .84), (q * .83, 72 + l * .90), (q * .82, h - 3), (q * .96, h - 2.4), (q * .96, h), (q * .72, h), (q * .66, h - 4)]
            mats = [m, m, m, b, m, b, m, TRIM, SHELL, TRIM, TRIM]
            if not k.near:
                prof, mats = [prof[i] for i in (0, 2, 3, 4, 5, 6, 9)], [m, m, b, m, b, m]
            k.lathe(prof, n, mats, (x, y), top=LAMP)
            less(k, -2)
            if k.near:
                w = lambda t: lerp(q * 1.04, q * .82, max(0, (t - 72 - l * .22) / (l * .78)))
                for i in range(1, int(l / 62) + 1):
                    t = lerp(100, h - 9, i / int(l / 62))
                    k.hoop([(w(t) - .2, t), (w(t) + 1.6, t), (w(t) + 1.6, t + .6), (w(t) - .2, t + .6)], 12, TRIM if i % 2 else STONE, (x, y))
                # Its ladder in a cage, a pipe beside it.
                a = q + x
                u, v = math.cos(a), math.sin(a)
                k.bar((x + u * (w(100) + .5), y + v * (w(100) + .5), 100), (x + u * (w(h - 5) + .5), y + v * (w(h - 5) + .5), h - 4), 1.1, .5, TRIM)
                less(k, 0, 1)
                u, v = math.cos(a + 2), math.sin(a + 2)
                mains(k, [(x + u * (w(96) + .8), y + v * (w(96) + .8), 96), (x + u * (w(h * .8) + .8), y + v * (w(h * .8) + .8), h * .8)], .45, SHELL)
                for i in range(3):
                    t = TAU * i / 3 + a
                    k.box(x + w(h) * 1.18 * math.cos(t) - .4, x + w(h) * 1.18 * math.cos(t) + .4, y + w(h) * 1.18 * math.sin(t) - .4, y + w(h) * 1.18 * math.sin(t) + .4, h - 2, h - 1, ENGINE)
        # The straps: a deck round those that are still there, its lattice under it.
        for j, t in enumerate((132, 160, 188, 222, 256, 300, 344) if k.near else (160, 222, 300)):
            left = [(x, y, q) for x, y, q, h, *_ in pipes if h > t + 6]
            if len(left) < 2:
                x, y, q = left[0]
                left = [(x - 3, y, q), (x + 3, y, q)]
            for i, (a, b) in enumerate(zip(left, left[1:] + (left[:1] if len(left) > 2 else []))):
                l = math.dist(a[:2], b[:2])
                if l < 1:
                    continue
                e = 3.4 if i % 2 else 2.6
                k.bar((a[0], a[1], t + .3 * i), (b[0], b[1], t + .3 * i), e * 2, .8, SHELL if j % 3 == 1 else TRIM, DECK)
                less(k, 0, 1)
                if k.near:
                    k.bar((a[0], a[1], t - 9), (b[0], b[1], t - .4), .8, .8, TRIM)
                    less(k, 0, 1)
                    k.bar((b[0], b[1], t - 9), (a[0], a[1], t - .4), .8, .8, TRIM)
                    less(k, 0, 1)
            for x, y, q in left:
                w = q * 1.06
                k.hoop([(w * .8, t - .7), (w + 2, t - .7), (w + 2, t + .9), (w * .8, t + .9)], k.by(10, 6, 5), SHELL if j % 2 else TRIM, (x, y))
        # Ducts from the house into their feet, as big as streets.
        for (x, y, q, h, *_), (a, b, c) in zip(pipes, ((2, 24, 104), (-38, 9, 104), (38, -14, 104), (-9, -38, 86), (42, 12, 104), (5, 40, 78), (-42, -9, 104), (44, -5, 104))):
            mains(k, [(a, b, c - 3), (a, b, c + 9), (x, y, c + 9)], q * .42, STONE)
        # The house: storeys, doors on the fire, hoods.
        for x0, x1, y0, y1, h, m in houses:
            if abs(y0) > 28 or abs(y1) > 28:
                y, e = (y0, -1) if y0 < 0 else (y1, 1)
                flat(k, [(x0, z), (x1, z), (x1, h - 18), (x1 - 8, h - 6), (x0 + 9, h - 6), (x0, h - 22)], y, e, z + 1, h - 7, r, rows=(9, 13), step=9, mix=OFFICES if y0 < 0 else PLANT)
            for x, e in ((x0, -1), (x1, 1)):
                w = y1 - y0
                with k.wall((x, y1), (x, y0)) if e < 0 else k.wall((x, y0), (x, y1)):
                    for i in range(k.by(max(1, int(w / 17)), 1, 0)):
                        c = w * (i + .5) / max(1, int(w / 17)) if k.near else w / 2
                        mouth(k, c, 11, z + 1.6, 9, 2.0)
                        panel(k, c - 6, c + 6, z + 14, h - 23.5, 1.2, (BANDS, PIERS)[i % 2], ROOF) if h > 90 else None
            plant(k, (x0 + 14, x1 - 11, y0 + 2, y0 + 9), h, r, 9, .8, .9) if h < 90 else None
            plant(k, (x0 + 14, x1 - 11, y1 - 9, y1 - 2), h, r, 9, .8, .9) if h < 90 else None
        rim(k, facet(o, 9)[0], z, .7, .6)
        for x, y in ((-51, -51), (51, 51), (51, -51), (-51, 51)):
            flood(k, x * .96, y * .96, z, 14)


def bell(k, x, y, z, q, mat=SHELL):
    """A bell hung from z: its lip, its waist, its crown, the clapper; the beam it hangs from is not of it."""
    n = k.by(16, 7, 4)
    if not k.near:
        return k.lathe([(q, z - q * 1.9), (q * .55, z - q * .6), (q * .3, z)], n, mat, (x, y))
    k.lathe([(q * .86, z - q * 1.86), (q, z - q * 1.9), (q * .97, z - q * 1.72), (q * .70, z - q * 1.1), (q * .57, z - q * .5), (q * .46, z - q * .2), (q * .16, z - q * .08), (q * .16, z + .3)], n, [TRIM, mat, mat, mat, TRIM, mat, TRIM], (x, y), top=TRIM)
    less(k, -2)
    k.lathe([(q * .2, z - q * 2.1), (q * .22, z - q * 1.95), (q * .05, z - q * 1.2)], 6, TRIM, (x, y))


def campanile(k, p, s):
    """The bells of the yard: four plates of pale steel on edge round a cross of air, drawn in five times; in the cross a
    bell at every height, the greatest lowest; over them a needle. No pipe on it, no door but one."""
    r = random.Random(s * 5 + 24)
    o = rect(-38.6, 38.6, -38.6, 38.6)
    rooted(k, o if k.far else facet(o, 13)[0], 48, 380, PLATES)
    # From height to height: half its width, half the gap.
    steps = ((62, 134, 23.5, 6.2), (134, 196, 19.6, 5.4), (196, 250, 15.8, 4.5), (250, 296, 12.2, 3.6), (296, 330, 8.8, 2.6))
    with k.heap("body"):
        k.loft([(rect(-32, 32, -32, 32) if k.far else facet(square(0, 0, 64), 10)[0], 46), (rect(-28, 28, -28, 28) if k.far else facet(square(0, 0, 56), 9)[0], 63)], STONE, DECK, TRIM)
        if k.far:
            for z0, z1, w, g in (steps[0], steps[2], steps[4]):
                k.loft([(square(0, 0, w * 2), z0 - 1), (square(0, 0, w * 1.9), {134: 197, 250: 297, 330: 332}[z1])], STONE, DECK)
            return k.mast(0, 0, 331, 4.6, 48.6)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            # One plate for each corner, cut like the prow of a hull, a deck where it steps in.
            rings = []
            for z0, z1, w, g in steps:
                c = w * .30
                q = lambda w, g: [(a * x, b * y) for x, y in ((g, g), (w, g), (w, w - c), (w - c, w), (g, w))]
                rings += [(q(w, g), z0 - (1 if z0 < 70 else 0)), (q(w * .955, g), z1)]
            k.loft(rings, [STONE] * 9, DECK, TRIM)
        # What ties them, at the foot of each step: a floor right across.
        for z0, z1, w, g in steps:
            k.box(-w * .9, w * .9, -w * .9, w * .9, z0 - 3.4, z0 + .3, STONE, DECK)
        k.box(-8.2, 8.2, -8.2, 8.2, 326, 333, STONE, DECK)
    with laid(k):
        for j, (z0, z1, w, g) in enumerate(steps):
            u = w * .955
            # The beam, the bell, a light under it.
            z = z1 - 7
            for turn in (0, PI / 2):
                with k.at(turn=turn):
                    k.box(-g - .4, g + .4, -.7, .7, z, z + 1.8, TRIM)
            bell(k, 0, 0, z, g * .94, SHELL)
            stand(k, -1.2, 1.2, -1.2, 1.2, z0 + .3, z0 + 1.3, ENGINE)
            for turn in range(4):
                with k.at(turn=turn * PI / 2):
                    # The step: an ochre coping. (Seen from outside: two flats and the gap between.)
                    c = w * .30
                    for a0, a1 in ((-w + c, -g), (g, w - c)):
                        k.box(a0 - .3, a1 + .3, -u - .7, -u + .5, z1 - 1.8, z1 + .25, SHELL if j % 2 == 0 else TRIM)
                        less(k, 3)
                        # Ribs of the plate, as fine as strings, from step to step; slits between, few and tall.
                        m = k.by(4, 2, 1)
                        for i in range(m):
                            x = lerp(a0 + .8, a1 - .8, i / max(1, m - 1))
                            k.bar((x, -w - .35, z0 + .5), (x * .975, -u - .35, z1 - 1.8), .7 if k.near else 1.2, 1.1, STONE)
                            less(k, 0, 1)
                        for i in range(m - 1 if k.near else 0):
                            x = lerp(a0 + .8, a1 - .8, (i + .5) / (m - 1))
                            hs = (z1 - z0) / 3
                            for v in range(3):
                                if (i + v + turn + j) % 3:
                                    f0, f1 = (v * hs + 5) / (z1 - z0), (v * hs + hs - 4) / (z1 - z0)
                                    k.bar((x, -lerp(w, u, f0) - .05, lerp(z0, z1, f0)), (x, -lerp(w, u, f1) - .05, lerp(z0, z1, f1)), min(1.5, (a1 - a0) / m * .5), .5, BANDS)
                                    less(k, 0, 1)
                    # A line of light inside the gap.
                    if k.near:
                        k.box(g - .1, g + .14, -u + 2.0, -u + 2.6, z0 + 3, z1 - 11, LAMP)
                        k.box(-g - .14, -g + .1, -u + 2.0, -u + 2.6, z0 + 3, z1 - 11, LAMP)
                    # The planed corner carries a blade that goes on over the step.
                    x0, x1 = w - c * .5, (w - c * .5) * .955
                    with k.at(turn=PI / 4):
                        d0, d1 = (w - c * .5) * 1.4142, (w - c * .5) * .955 * 1.4142
                        tole(k, [(-d0 + .3, z0), (-d1 + .3, z1 + 4), (-d1 + 1.2, z1 + 6.5), (-d1 - .9, z1 + 6.5), (-d0 - 1.4, z0)][::-1], -.6, .6, SHELL if j % 2 else STONE)
        # The crown: the last bell under four ribs, the needle.
        for i in range(4):
            with k.at(turn=PI / 4 + i * PI / 2):
                k.beam([(8.6, 0, 332.6), (7.4, 0, 340), (4.4, 0, 347), (1.0, 0, 352)] if k.near else [(8.6, 0, 332.6), (5.4, 0, 344), (1.0, 0, 352)], 1.2, 1.4, STONE, (0, 1, 0))
        bell(k, 0, 0, 345, 2.8)
        k.box(-.6, .6, -.6, .6, 344.8, 351, TRIM)
        k.lathe([(1.9, 350), (2.4, 352), (1.2, 354), (.8, 366), (0, 379.6)], k.by(8, 5, 4), [SHELL, SHELL, STONE, STONE], flags=(0,))
        # The foot: stairs on four sides, plates like buttresses, lamps, low houses of the guard in the corners.
        for i in range(4):
            with k.at(turn=i * PI / 2):
                m = k.by(9, 3, 1)
                for j in range(m):
                    k.box(-7, 7, -38.4 + 6.5 * j / m, -27, 47.8 + 14.6 * j / m, 48 + 14.6 * (j + 1) / m, STONE, DECK)
                    less(k, 0, 4)
                for e in (-1, 1):
                    a, b = sorted((e * 7, e * 9))
                    k.box(a, b, -37.6, -27, 47.8, 65.4, STONE, SHELL)
                    if k.near:
                        k.lathe([(.9, 65.3), (.9, 67), (0, 68.6)], 6, [LAMP, TRIM], (e * 8, -36.2), flags=(0,))
                with k.wall((-23.5, -23.6), (23.5, -23.6)):
                    panel(k, 23.5 - 4.6, 23.5 + 4.6, 63.2, 78, .5, SHELL)
                    panel(k, 23.5 - 3.6, 23.5 + 3.6, 63.2, 76.6, .7, LAMP)
                    if k.near:
                        for x in (-2.4, 0, 2.4):
                            panel(k, 23.5 + x - .25, 23.5 + x + .25, 63.2, 76.7, 1.2, TRIM)
                c = facet(o, 13)[0]
                a, b = c[1], c[2]
                if k.near:
                    with k.wall(a, b):
                        l = math.dist(a, b)
                        for x in range(4, int(l) - 3, 7):
                            panel(k, x - .9, x + .9, 0, 46, 1.2, STONE)
                            panel(k, x + 1.6, x + 5.4, 26, 42, .5, BANDS) if x < l - 8 else None
        rim(k, facet(o, 13)[0], 48, .9, .8, STONE)


def ruche(k, p, s):
    """The mountain: thousands of homes set one behind another from the crust up to a summit, streets that climb into it like
    ravines, three hollows with gardens on their floor; the plates of the old hulls it grew on still stand out of it."""
    r = random.Random(s * 5 + 25)
    half = 116.0
    o = rect(-half, half, -half, half)
    rooted(k, o if k.far else facet(o, 12)[0], 50, 290, PLATES)
    holes = ((46, -44, 25), (-52, 24, 23), (16, 66, 20))

    def top(x, y):
        """How high it is there."""
        t = (abs(x / 114) ** 2.6 + abs(y / 114) ** 2.6) ** (1 / 2.6)
        a = math.atan2(y, x)
        h = 58 + 214 * max(0, 1 - t) ** 1.0
        # Ravines, winding, five of them.
        w = abs(math.sin(2.5 * (a + .4 * math.sin(t * 4)) + .7)) * t * 114
        if w < 13 and t > .22:
            h = lerp(h, 56, .42 * (1 - w / 13) + .20)
        for u, v, q in holes:
            d = math.hypot(x - u, y - v)
            if d < q:
                h = min(h, 62 + 30 * (d / q) ** 3)
        return h
    lots = lots_of(r, (-112, 112, -112, 112), k.by(12.5, 14.5, 34), [])
    tall = []
    for q in lots:
        c = ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2)
        h = top(*c) + r.uniform(-7, 7) * (1 if not k.far else .3)
        tall.append(50 + 4.0 * max(1, round((h - 50) / 4)) + r.uniform(.1, .7))
    tall[max(range(len(tall)), key=lambda i: tall[i])] = 276.5
    if k.far:
        with laid(k):
            for i, (x0, x1, y0, y1, h) in enumerate((
                    (-112, -66, -112, -50, 84), (-66, 0, -112, -74, 98), (0, 58, -112, -80, 80), (58, 112, -112, -56, 88), (72, 112, -56, 6, 102), (78, 112, 6, 60, 82), (44, 112, 60, 112, 90), (-24, 44, 78, 112, 78), (-112, -24, 72, 112, 94), (-112, -74, -50, 14, 106), (-112, -78, 14, 72, 80),
                    (-66, -10, -74, -40, 154), (-10, 72, -80, -38, 132), (34, 74, -38, 24, 160), (30, 78, 24, 60, 134), (-30, 30, 36, 78, 150), (-74, -30, 14, 72, 126), (-74, -34, -40, 14, 170),
                    (-34, 0, -40, 4, 214), (0, 34, -38, -4, 190), (-30, 6, 4, 36, 198), (6, 30, -4, 36, 226), (-14, 12, -14, 12, 268))):
                body(k, rect(x0, x1, y0, y1), 48 if h < 110 else 76, h + .1 * (i % 4), (STONE, PLATES, BANDS, STONE, DECK)[i % 5], (DECK, ROOF, STONE, DECK, HULL, ROOF, DECK)[i % 7])
        return
    def lot_at(x, y):
        return next((h for q, h in zip(lots, tall) if q[0] < x < q[1] and q[2] < y < q[3]), 50)
    with k.heap("body"):
        # (Its heart, never seen: what all of it holds to.)
        k.loft([(square(0, 0, 150), 49), (square(0, 0, 60), 120)], TRIM)
    with laid(k):
        for i, (q, h) in enumerate(zip(lots, tall)):
            own = random.Random(r.random())
            x0, x1, y0, y1 = q[0] + .15, q[1] - .15, q[2] + .15, q[3] - .15
            w, d, c = x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2)
            near = [lot_at(c[0], y0 - 2), lot_at(x1 + 2, c[1]), lot_at(c[0], y1 + 2), lot_at(x0 - 2, c[1])]
            low = max(49, min(near + [h]) - 14)
            wall = own.choice((STONE, STONE, STONE, PLATES, PLATES, BANDS, DECK))
            floor = own.choice((DECK, ROOF, DECK, STONE))
            hole = any(math.hypot(c[0] - u, c[1] - v) < g for u, v, g in holes)
            k.box(x0, x1, y0, y1, low, h, wall, floor)
            less(k, 0)
            c4 = rect(x0, x1, y0, y1)
            for j in range(4):
                drop = h - near[j]
                if drop < 5:
                    continue
                a, b = c4[j], c4[(j + 1) % 4]
                l = math.dist(a, b)
                with k.wall(a, b):
                    if not k.near:
                        if drop > 9 and own.random() < .7:
                            pane(k, 1, l - 1, near[j] + 2, h - 2, .3, BANDS if wall != BANDS else STONE)
                        continue
                    # Homes: storey over storey, each a glazed room pushed out more or less, its neighbour's roof its terrace.
                    y, out = near[j] + (.5 if near[j] > 51 else 1), own.uniform(1.2, 3.4)
                    n = max(1, round(l / own.choice((8, 11, 14))))
                    while y < h - 3.4:
                        t = own.choice((3.4, 7.4, 7.4, 11.4)) if drop < 34 else own.choice((7.4, 11.4, 15.4))
                        t = min(t, h - y - .4)
                        for m in range(n):
                            f = own.random()
                            e = out * own.choice((.4, .8, 1.0, 1.4))
                            a0, a1 = l * m / n + own.uniform(.2, .8), l * (m + 1) / n - own.uniform(.2, .8)
                            if f < .62:
                                k.box(a0, a1, y, y + t, -.1, e, BANDS, own.choice((DECK, DECK, HULL, ROOF)))
                                less(k, 0)
                            elif f < .74:
                                k.box(a0, a1, y, y + t, -.1, e * .7, own.choice((STONE, PLATES, PIERS)), DECK)
                                less(k, 0)
                            elif f < .84:
                                pane(k, a0, a1, y + .4, y + min(t, 7), .15, BANDS)
                                k.box(a0, a1, y - .2, y + .9, -.1, 1.5, own.choice((SHELL, HULL, STONE)), HULL)
                                less(k, 0)
                        y += t + .7
                        out *= .82
            if not k.near:
                continue
            # On top: gardens, a room, a sheet for shade, butts, washing. In the hollows, trees.
            if hole:
                k.box(x0 + 1, x1 - 1, y0 + 1, y1 - 1, h - SUNK, h + .5, STONE, HULL)
                less(k, 0)
                for _ in range(3):
                    u, v, t = own.uniform(x0 + 3, x1 - 3), own.uniform(y0 + 3, y1 - 3), own.uniform(2.4, 4.4)
                    blob(k, u, v, h + 1.5, h + 1.5 + t * 1.9, t, 6, own, HULL)
                continue
            f = own.random()
            if f < .42:
                u, v = lerp(x0, x1, own.uniform(.45, .6)), lerp(y0, y1, own.uniform(.55, .85))
                k.box(x0 + .8, u, y0 + .8, v, h - SUNK, h + 3.6, own.choice((BANDS, STONE, PLATES)), own.choice((ROOF, HULL, DECK)))
                less(k, 0)
            elif f < .62:
                pent(k, rect(x0 + 1, lerp(x0, x1, .6), y0 + 1, y1 - 1), h + 2.8, .6, own.choice((SHELL, STONE, HULL)), TRIM, 0)
            if .3 < f < .8:
                k.box(lerp(x0, x1, .66), x1 - .8, y0 + .8, y1 - .8, h - SUNK, h + .6, STONE, HULL)
                less(k, 0)
                for _ in range(own.choice((0, 0, 1, 2))):
                    t = own.uniform(1.1, 1.9)
                    v = own.uniform(y0 + 2, y1 - 2)
                    blob(k, lerp(x0, x1, .82), v, h + .7, h + .7 + t * 2, t, 5, own, HULL)
            elif f > .8:
                for u in (.3, .62):
                    butt(k, lerp(x0, x1, u), lerp(y0, y1, .6), h, min(w, d) * .11, 3.4, own.choice((STONE, SHELL, HULL)))
            if own.random() < .4:
                j = own.randrange(4)
                a, b = c4[j], c4[(j + 1) % 4]
                k.bar((*a, h + .3), (*b, h + .3), .5, 1.2, SHELL if own.random() < .6 else TRIM)
                less(k, 0, 1)
    # The old plates, on edge, from the foot nearly to the summit: homes have not covered them.
    with crown(k):
        for i, (turn, y, reach, t, m) in enumerate(((.35, 6, 104, 246, STONE), (1.75, -8, 106, 222, PLATES), (2.85, 10, 102, 258, STONE), (4.15, -4, 106, 236, PLATES), (5.35, 9, 104, 210, STONE))):
            with k.at(turn=turn):
                n = 5
                q = [(4, 52), (reach, 52)]
                for j in range(n):
                    a, b = [lerp(reach, 14, (f / n) ** .92) for f in (j, j + 1)]
                    za, zb = [lerp(66, t, (f / n) ** .95) for f in (j, j + 1)]
                    q += [(a, za if j else 66), (lerp(a, b, .42), zb)]
                q += [(4, t)]
                tole(k, q, y - 1.5, y + 1.5, m, SHELL, SHELL)
    with laid(k):
        # Its summit: water, plant, the masts of all these people.
        i = max(range(len(tall)), key=lambda i: tall[i])
        q, h = lots[i], tall[i]
        c = ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2)
        for a in range(k.by(3, 1, 0)):
            k.mast(c[0] + 3 * a - 3, c[1] + 2 * a - 2, h, .5, (13, 8, 10)[a], 5)
        c = facet(o, 12)[0]
        for i in range(0, 8):
            a, b = c[i], c[(i + 1) % 8]
            if math.dist(a, b) > 40:
                skin(k, (*a, 12), (*b, 12), (*b, 49.6), (*a, 49.6), r, rows=(9, 13), step=13, mix=(.70, .18, .10, 0, 0), ledge=2.2)


# ---- What stands alone ----

def order(k, a, b, z0, z1, n, out, mat=STONE, back=BANDS, crest=SHELL):
    """In place of columns: plates on edge along a wall, from a to b (left to right from outside), standing out at the foot,
    drawn in to the head; glass behind them, a beam over them."""
    l, h = math.dist(a, b), z1 - z0
    if k.far:
        return
    with k.wall(a, b):
        panel(k, 0, l, z0, z1 - 1, .25, back)
        with k.upright():
            m = n if k.near else max(3, n // 3)
            for i in range(m):
                x, w = lerp(1.1, l - 1.1, i / (m - 1)), 1.0 if k.near else 1.6
                k.loft([(rect(x - w, x + w, -out, .1), z0 - .1), (rect(x - w, x + w, -out * .52, .1), z0 + h * .42), (rect(x - w * .7, x + w * .7, -out * .46, .1), z1)] if k.near else [(rect(x - w, x + w, -out, .1), z0 - .1), (rect(x - w, x + w, -out * .46, .1), z1)], mat)
                less(k, -1, -2)
        panel(k, -.6, l + .6, z1 - 1.0, z1 + 1.8, out * .62, mat, DECK)
        panel(k, -.8, l + .8, z1 + 1.8, z1 + 2.7, out * .70, crest, DECK)
        if k.near:
            panel(k, 0, l, z0 - .1, z0 + 1.0, .6, mat)


def stairs(k, x0, x1, y0, y1, z0, z1, n, mat=STONE):
    """A great flight, up toward +y, between its cheeks."""
    m = k.by(n, 5, 1)
    if k.far:
        return tole(k, [(y0, z0), (y1, z0), (y1, z1)], x0, x1, mat)
    for i in range(m):
        k.box(x0, x1, lerp(y0, y1, i / m), y1, lerp(z0, z1, i / m) - .05, lerp(z0, z1, (i + 1) / m), mat, STONE if i % 2 else DECK)
        less(k, 0, 4)


def palais(k, p, s):
    """The seat of the yards: the one thing here that is the same on its two sides. A forecourt between two rows of plates,
    stairs, three terraces, a porch of blades as high as a tower, and behind it the hall under a dome of ribs."""
    r, G = random.Random(s * 5 + 26), GREEN
    o = rect(-177, 177, -177, 177)
    mid = (0, 72)
    dome = ((56, 79), (56, 92), (51, 96), (51, 120), (54, 123), (54, 127), (50, 129), (47.5, 140), (41, 150), (30, 159), (17, 165), (11, 167), (11, 174), (8, 177), (2, 181), (0, 189.6))
    if k.far:
        with k.heap("body"):
            k.loft([(o, -66), (o, 0), (o, 44)], [UNDER, STONE], STONE, TRIM)
            k.box(-128, 128, -40, 166, 43, 62, STONE, DECK)
            k.box(-92, 92, -2, 150, 61, 82, STONE, ROOF)
            k.lathe([(54, 81), (53, 126), (43, 148), (12, 167), (10, 176), (0, 189)], 8, [STONE, STONE, SHELL, STONE, SHELL], mid)
        with laid(k):
            for e in (-1, 1):
                k.box(*sorted((e * 140, e * 168)), -150, 60, 43, 74, STONE, ROOF)
                less(k, 0)
                for y, h in ((-22, 146), (150, 128)):
                    k.loft([(square(e * 112, y, 24), 61), (square(e * 112, y, 13), h)], STONE, SHELL)
                    less(k, -2)
                mark(k, rect(*sorted((e * 26, e * 122)), -150, -60), 44, G, .4)
            stairs(k, -26, 26, -92, -40, 44, 62, 1)
            k.box(-62, 62, -22, 0, 61, 118, STONE, SHELL)
            less(k, 0)
        return
    with k.heap("body"):
        f = facet(o, 14)[0]
        k.loft([(f, -66), (f, 0), (f, 38), (grown(f, 1.6), 41), (grown(f, 1.6), 44)], [UNDER, PLATES, STONE, STONE], STONE, TRIM)
        k.mass(-128, 128, -40, 166, 43, 62, STONE, DECK, .8)
        k.mass(-92, 92, -2, 150, 61, 82, STONE, DECK, .8)
        k.lathe([(q, z) for q, z in dome] if k.near else [dome[i] for i in (0, 1, 3, 5, 7, 9, 11, 12, 15)], k.by(40, 20, 8), [STONE, STONE, STONE, STONE, SHELL, STONE, PLATES, PLATES, PLATES, PLATES, STONE, BANDS, STONE, SHELL, SHELL] if k.near else [STONE, STONE, STONE, PLATES, PLATES, PLATES, BANDS, SHELL], mid)
    with laid(k):
        # The drum: blades all round, glass between them; the ribs of the dome go on from every other one.
        n = k.by(40, 10, 0)
        for i in range(n):
            with k.at(*mid, 0, TAU * i / n):
                k.loft([(rect(50.6, 55.6, -.8, .8), 91.9), (rect(50.6, 53.6, -.7, .7), 122.6)], STONE)
                less(k, -1, -2)
            if k.near:
                with k.at(*mid, 0, TAU * (i + .5) / n):
                    c = 51 * math.cos(PI / 40)
                    k.box(c - .1, c + .5, -2.3, 2.3, 97, 118, BANDS)
                    less(k, 3)
        n = k.by(20, 10, 0)
        for i in range(n):
            with k.at(*mid, 0, TAU * i / n):
                way = [(q + .5, 0, z) for q, z in dome[6:11]] if k.near else [(q + .5, 0, z) for q, z in (dome[6], dome[8], dome[10])]
                k.beam(way, 1.8, 2.2, SHELL if i % 5 == 0 else STONE, (0, 1, 0))
                less(k, -1, -2)
            if k.near:
                with k.at(*mid, 0, TAU * (i + .5) / n):
                    # Between two ribs a slit of light, low in the dome.
                    c = math.cos(PI / 40)
                    k.bar((48.6 * c, 0, 138), (42.6 * c, 0, 149), 3.4, .9, BANDS)
                    less(k, 0, 1)
                    k.box(10.7, 11.5, -.9, .9, 167.6, 173.6, TRIM)
        # The porch: ten blades, the slab they carry, the door behind them.
        m = 10
        for i in range(m):
            x = lerp(-57, 57, i / (m - 1))
            tole_ = [(-25, 61.9), (-14.5, 61.9), (-13, 112), (-19, 112), (-20.4, 90)]
            with k.at(turn=PI / 2):
                tole(k, tole_, -x - 1.5, -x + 1.5, STONE, STONE)
        with k.at(turn=PI / 2):
            tole(k, [(-27, 114), (-24, 111), (0, 111), (0, 121), (-23, 121), (-26, 118)], -62, 62, STONE, STONE, DECK)
            tole(k, [(-27.6, 114), (-27.0, 114), (-26, 118), (-26.6, 118.2)], -62.4, 62.4, SHELL, SHELL, SHELL)
            tole(k, [(-10, 120.9), (0, 120.9), (0, 131), (-6, 131)], -36, 36, STONE, STONE, DECK)
        k.box(-60, 60, -12, -1.9, 61.9, 111.5, PLATES)
        less(k, 0, 1)
        with k.wall((-60, -12), (60, -12)):
            for i in range(m - 1):
                x = lerp(3, 117, (i + .5) / (m - 1))
                panel(k, x - 4.2, x + 4.2, 62, 80 if i != 4 else 92, .4, LAMP if i in (3, 4, 5) else BANDS)
                panel(k, x - 4.2, x + 4.2, 95, 108, .4, BANDS)
                if k.near:
                    for e in (-1.4, 1.4):
                        panel(k, x + e - .2, x + e + .2, 62, 80 if i != 4 else 92, .8, TRIM)
        # Its terraces: blades along their walls; copings; stairs.
        order(k, (-92, -2.1), (-62, -2.1), 62, 78, 9, 4.0)
        order(k, (62, -2.1), (92, -2.1), 62, 78, 9, 4.0)
        order(k, (92.1, -2), (92.1, 150), 62, 78, 30, 4.0)
        order(k, (-92.1, 150), (-92.1, -2), 62, 78, 30, 4.0)
        order(k, (92, 150.1), (-92, 150.1), 62, 78, 36, 4.0)
        order(k, (-128, -40.1), (-30, -40.1), 44, 58, 24, 3.4, crest=TRIM)
        order(k, (30, -40.1), (128, -40.1), 44, 58, 24, 3.4, crest=TRIM)
        order(k, (128.1, 62), (128.1, 166), 44, 58, 22, 3.4, crest=TRIM)
        order(k, (-128.1, 166), (-128.1, 62), 44, 58, 22, 3.4, crest=TRIM)
        order(k, (128, 166.1), (-128, 166.1), 44, 58, 44, 3.4, crest=TRIM)
        stairs(k, -26, 26, -92, -40, 44, 62, 16)
        stairs(k, -44, 44, -38.5, -25.4, 62, 63.9, 4)
        for e in (-1, 1):
            a, b = sorted((e * 26, e * 30))
            with k.at(turn=PI / 2):
                tole(k, [(-96, 43.9), (-39.9, 43.9), (-39.9, 65), (-46, 65), (-92, 49), (-96, 49)], -b, -a, STONE, SHELL if k.near else STONE, STONE)
            # The wings: two long halls that hold the forecourt.
            x0, x1 = sorted((e * 140, e * 168))
            k.box(x0, x1, -150, 60, 43.9, 70, STONE, DECK)
            less(k, 0)
            k.box(x0 + 5, x1 - 5, -146, 56, 69.9, 77, BANDS, ROOF)
            less(k, 0)
            k.box(x0 + 4, x1 - 4, -147, 57, 77, 78.2, STONE, ROOF)
            for i in range(k.by(9, 3, 0)):
                y = lerp(-134, 44, i / k.by(8, 2, 1))
                k.box(x0 + 9, x1 - 9, y - 7, y + 7, 78.1, 82, STONE, ROOF)
                less(k, 0)
            if e < 0:
                order(k, (-139.9, -150), (-139.9, 60), 44, 66, 40, 5)
                order(k, (-168.1, 60), (-168.1, -150), 44, 66, 40, 4)
                order(k, (-168, -150.1), (-140, -150.1), 44, 66, 8, 4)
            else:
                order(k, (139.9, 60), (139.9, -150), 44, 66, 40, 5)
                order(k, (168.1, -150), (168.1, 60), 44, 66, 40, 4)
                order(k, (140, -150.1), (168, -150.1), 44, 66, 8, 4)
            # The pylons: two plates each, leaning on one another, a lamp caught between.
            for y, h in ((-22, 148), (150, 128)):
                x = e * 112
                k.box(x - 13, x + 13, y - 13, y + 13, 61.9, 70, STONE, DECK)
                less(k, 0)
                for g in (-1, 1):
                    with k.at(x, y, 0, 0 if g > 0 else PI):
                        tole(k, [(1.6, 69.9), (11, 69.9), (8.6, 100), (5.2, h - 8), (4.0, h if g > 0 else h - 9), (1.6, h if g > 0 else h - 9)], -8, 8, STONE, STONE, SHELL)
                        if k.near:
                            for v in (-8.05, 8.05):
                                k.bar((10.0, v, 72), (4.6, v, h - 9), .7, .9, SHELL)
                            for j in range(5):
                                z = lerp(76, h - 22, j / 5)
                                w = lerp(10.6, 5.6, (z - 70) / (h - 78))
                                k.box(w - .8, w + .5, -5.6, 5.6, z, z + (h - 98) / 8, BANDS)
                                less(k, 5)
                k.box(x - .7, x + .7, y - 6, y + 6, 74, h - 12, LAMP)
            # The forecourt: parterres with their hedges, a long basin, rows of clipped trees, lamps.
            x0, x1 = sorted((e * 36, e * 128))
            for y0, y1 in ((-150, -104), (-98, -52)):
                k.box(x0, x1, y0, y1, 43.95, 44.5, G)
                less(k, 0)
                if k.near:
                    for a, b, c, d in ((x0 + 3, x1 - 3, y0 + 3, y0 + 4.6), (x0 + 3, x1 - 3, y1 - 4.6, y1 - 3), (x0 + 3, x0 + 4.6, y0 + 4.6, y1 - 4.6), (x1 - 4.6, x1 - 3, y0 + 4.6, y1 - 4.6)):
                        k.box(a, b, c, d, 44.4, 46.2, G)
                        less(k, 0)
                    k.box(x0 + 14, x1 - 14, (y0 + y1) / 2 - 7, (y0 + y1) / 2 + 7, 44.4, 45.0, STONE, WATER)
                    less(k, 0)
                    for i in range(3):
                        x = lerp(x0 + 22, x1 - 22, i / 2)
                        k.lathe([(2.6, 44.9), (.6, 46), (.5, 48.4), (2.0, 49.4), (1.6, 49.7), (0, 51.4)], 8, [STONE, STONE, SHELL, STONE, STONE], (x, (y0 + y1) / 2), flags=(0,))
                        less(k, -1)
                for i in range(k.by(8, 3, 0)):
                    x = lerp(x0 + 8, x1 - 8, i / k.by(7, 2, 1))
                    for y in (y0 + 9, y1 - 9) if k.near else (y0 + 9,):
                        k.loft([(ring(x, y, 2.6, 6), 45.6), (ring(x, y, 2.9, 6), 48.6), (ring(x, y, 1.6, 6), 54), ([(x, y)], 56.4)], G, flags=(1,))
                        less(k, -1)
            for i in range(k.by(7, 3, 0)):
                # Along the way in, blades with a lamp at their head, two by two.
                y = lerp(-164, -62, i / k.by(6, 2, 1))
                with k.at(e * 31, y, 0, 0 if e > 0 else PI):
                    tole(k, [(-1.2, 43.9), (1.8, 43.9), (.9, 58), (-1.2, 64)], -.7, .7, STONE, SHELL, SHELL)
                    if k.near:
                        k.box(-1.6, -1.1, -.5, .5, 52, 62, LAMP)
            # Gardens on the first terrace, along the sides.
            x0, x1 = sorted((e * 100, e * 124))
            for i in range(k.by(5, 2, 0)):
                y = 4 + i * k.by(26, 60, 1)
                k.box(x0, x1, y, y + k.by(20, 52, 1), 61.95, 62.8, STONE, G)
                less(k, 0)
                for j in range(k.by(3, 1, 0)):
                    tree(k, lerp(x0 + 4, x1 - 4, j / 2), y + 10 + (j % 2) * 3, 62.7, 3.4, r, G, 0)
        # Paving: the way of state, lines across the court.
        face(k, *(([(x0, y0, 44.13), (x1, y0, 44.13), (x1, y1, 44.13), (x0, y1, 44.13)], m) for x0, x1, y0, y1, m in ((-12, 12, -177, -92.1, DECK), (-13.4, -12.2, -177, -92.1, SHELL), (12.2, 13.4, -177, -92.1, SHELL))))
        circle(k, 0, -128, 17, 23, 44.14, k.by(40, 16, 8), DECK)
        circle(k, 0, -128, 14.6, 15.6, 44.14, k.by(40, 16, 8), SHELL)
        if k.near:
            # On the roof of the second terrace, four small domes about the great one; copings.
            for e, g in ((-1, 14), (1, 14), (1, 132), (-1, 132)):
                k.lathe([(11, 81.9), (11, 90), (12.2, 91), (12.2, 92), (10.4, 93), (8, 97.4), (4, 100), (1.4, 101), (1.4, 103.6), (0, 106.4)], 20, [BANDS, STONE, SHELL, STONE, PLATES, PLATES, STONE, BANDS, SHELL], (e * 74, g))
                less(k, -1)
            for z, q in ((62, (-128, 128, -40, 166)), (82, (-92, 92, -2, 150))):
                x0, x1, y0, y1 = q
                for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
                    k.bar((*a, z + .5), (*b, z + .5), 1.2, 1.3, STONE)
                    less(k, 0, 1)
            # The wall on the street below the court.
            c = facet(o, 14)[0]
            for i in range(8):
                a, b = c[i], c[(i + 1) % 8]
                l = math.dist(a, b)
                with k.wall(a, b):
                    for j in range(int(l / 15)):
                        x = lerp(3, l - 3, (j + .5) / int(l / 15))
                        panel(k, x - 1.2, x + 1.2, -4, 38, 1.8, STONE)
                        panel(k, x + 3, x + 11, 22, 34, .5, BANDS if j % 3 else LAMP) if x + 11 < l else None
        else:
            for e, g in ((-1, 14), (1, 14), (1, 132), (-1, 132)):
                k.lathe([(11, 81.9), (11, 92), (0, 104)], 7, [STONE, PLATES], (e * 74, g))
                less(k, -1)


def awning(k, a, b, t0, t1, n, thick, squash, top, edge):
    """A plate over a stand, from (radius, height) a to b, between two angles."""
    v, f = [], []
    for i in range(n + 1):
        t = lerp(t0, t1, i / n)
        v += [(q * math.cos(t), q * squash * math.sin(t), z) for q, z in (a, b, (b[0], b[1] + thick), (a[0], a[1] + thick))]
    for i in range(n):
        for j, m in enumerate((PLATES, edge, top, edge)):
            f.append(((4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4), m, 0, None))
    f += [((0, 1, 2, 3), edge, 0, None), ((4 * n + 3, 4 * n + 2, 4 * n + 1, 4 * n), edge, 0, None)]
    k.put(v, f)


def arene(k, p, s):
    """The arena: a hull bent round on itself till its ends met; steps down to the field on the inside, blades all round
    without, a roof of plates over the two long sides, four masts of light."""
    r, q8 = random.Random(s * 5 + 27), .80
    z = 44.0
    at = lambda q, t: (q * math.cos(t), q * q8 * math.sin(t))
    ov = lambda q, n: [at(q, TAU * i / n) for i in range(n)]
    o = rect(-154, 154, -154, 154)
    n = k.by(56, 26, 10)
    tiers = k.by(11, 4, 1)
    seats = []
    for i in range(tiers):
        a, b = lerp(142, 84, i / tiers), lerp(142, 84, (i + 1) / tiers)
        h0, h1 = lerp(79, 50, i / tiers), lerp(79, 50, (i + 1) / tiers)
        seats += [(a, h1), (b, h1)]
    prof = [(80, z - 1), (150, z - 1), (150, 58), (157, 70), (158, 77), (155, 80), (142, 80)] + seats + [(82, 49), (80, 48)]
    if k.far:
        prof = [(98, z - 1), (150, z - 1), (158, 77), (142, 80), (142, 64), (102, 64)]
    with k.heap("body"):
        f = o if k.far else facet(o, 24)[0]
        k.loft([(f, -33), (f, 0), (f, z)], [UNDER, PLATES], DECK, TRIM)
        mats = [TRIM, PLATES, STONE, STONE, SHELL, STONE] + [m for i in range(tiers) for m in (PLATES, (STONE, STONE, DECK)[i % 3] if k.near else STONE)] + [TRIM, STONE, TRIM]
        k.hoop(prof, n, mats[:len(prof)] if not k.far else [TRIM, PLATES, STONE, STONE, STONE, PLATES], squash=q8)
    with laid(k):
        # The field: a track, turf, its lines.
        mark(k, ov(79.9, k.by(48, 20, 10)), z, DECK, .14) if not k.far else None
        mark(k, ov(62, k.by(48, 20, 10)), z, HULL, .30)
        if k.far:
            for e in (-1, 1):
                a = PI / 2 * e
                awning(k, (112, 91), (152, 85), a - .75, a + .75, 3, 1.6, q8, PLATES, SHELL)
            for i in range(4):
                x, y = at(150, PI / 4 + i * PI / 2)
                k.box(x - 2.5, x + 2.5, y - 2.5, y + 2.5, 43, 94, TRIM, STONE)
                less(k, 0)
            return
        m = k.by(48, 20, 1)
        for a, b, c, h in ((70, 70.7, STONE, .30), (75, 75.6, STONE, .30), (56, 56.9, STONE, .46), (13, 13.8, STONE, .46)):
            v = [(*at(c0, TAU * i / m), z + h) for i in range(m) for c0 in (a, b)]
            face(k, *(([v[2 * i], v[2 * i + 1], v[(2 * i + 3) % (2 * m)], v[(2 * i + 2) % (2 * m)]], c) for i in range(m)))
        for x0, x1, y0, y1 in ((-.5, .5, -45, -11), (-.5, .5, 11, 45), (-44, -43.2, -16, 16), (43.2, 44, -16, 16)) if k.near else ():
            mark(k, rect(x0, x1, y0, y1), z, STONE, .46)
        # On the steps: stairs down between the blocks, benches in the colours of the crews, mouths half way.
        m = k.by(28, 10, 0)
        for i in range(m):
            t = TAU * (i + .5) / m
            (x0, y0), (x1, y1) = at(84.5, t), at(143, t)
            k.bar((x0, y0, 51.2), (x1, y1, 80.6), k.by(1.7, 2.6, 1), .8, SHELL if i % 7 == 0 else STONE)
            less(k, 0, 1)
            if not k.near:
                continue
            for j in range(10):
                c0, h = lerp(142, 84, (j + .55) / 11), lerp(79, 50, (j + 1) / 11)
                if j == 5 and i % 2:
                    x, y = at(c0 + 3, t + PI / m)
                    with k.at(x, y, 0, math.atan2(y, x)):
                        k.box(-5, 3, -4.4, 4.4, h - 2, h + 4.4, STONE, DECK)
                        less(k, 0)
                        k.box(-5.3, -4.9, -3, 3, h, h + 3.4, LAMP)
                        less(k, 3)
                    continue
                if r.random() < .22:
                    continue
                a, b = t + .028, t + TAU / m - .028
                lo, hi = (at(c0, a), at(c0, b))
                k.bar((*lo, h + .6), (*hi, h + .6), 1.5, .9, (HULL, SHELL, DECK, HULL, STONE)[(i // 4 + (j > 5) * 2) % 5])
                less(k, 0, 1)
        # Without: blades from the ground to the brow, windows between them, doors at the foot.
        m = k.by(56, 26, 0)
        for i in range(m):
            t = TAU * i / m
            x, y = at(150, t)
            with k.at(x, y, 0, math.atan2(math.sin(t) / q8, math.cos(t))):
                j = i % 7 == 0
                lim = 1.0 if abs(math.cos(t)) > .97 else 1.7
                k.loft([(rect(-1, 5 * lim, -.9, .9), z - .1), (rect(-1, 3.2, -.8, .8), 58), (rect(4, 8.2, -.7, .7), 71), (rect(4, 8.9, -.7, .7), 82 if j else 78)] if k.near else [(rect(-1, 5, -1.2, 1.2), z - .1), (rect(4, 9, -1.2, 1.2), 79)], SHELL if j else STONE)
                less(k, -1, -2) if not j else less(k, -2)
            if k.near:
                t += PI / m
                x, y = at(150 * math.cos(PI / m), t)
                with k.at(x, y, 0, math.atan2(math.sin(t) / q8, math.cos(t))):
                    w = 5.2
                    k.box(-.3, .9, -w, w, z + .1, z + 5.4, LAMP if i % 4 == 0 else BANDS)
                    less(k, 0, 3)
                    k.box(-.3, 2.6, -w - 1, w + 1, z + 5.6, z + 6.5, STONE, DECK)
                    less(k, 3)
                    k.box(-.3, .7, -w, w, z + 7.4, 57.4, (BANDS, BANDS, PIERS)[i % 3])
                    less(k, 0, 3)
                    k.bar((.9, 0, 59.6), (6.6, 0, 69.4), w * 2, .9, BANDS if i % 3 else PLATES)
                    less(k, 0, 1)
        # The roof: plates over the long sides, each on its arm.
        m = k.by(9, 5, 0)
        for e in (-1, 1):
            for i in range(m):
                t0, t1 = [PI / 2 * e + lerp(-.86, .86, f) for f in ((i + .04) / m, (i + .96) / m)]
                lift_ = 1.2 * (i % 2)
                awning(k, (108 + 3 * (i % 2), 90.6 + lift_), (153, 84.6 + lift_), t0, t1, k.by(3, 1, 1), 1.1, q8, STONE if i % 2 else PLATES, SHELL)
                if k.near:
                    t = (t0 + t1) / 2
                    for g in (t0 + .02, t1 - .02):
                        (x0, y0), (x1, y1) = at(151, g), at(112, g)
                        k.bar((x0, y0, 79.6), (x0, y0, 85), 1.2, 1.2, TRIM)
                        less(k, 0, 1)
                        k.bar((x0, y0, 79.8), (x1, y1, 90.4 + lift_), .8, 1.1, TRIM)
                        less(k, 0, 1)
                    x, y = at(109.5, t)
                    with k.at(x, y, 0, math.atan2(y, x)):
                        k.box(-.6, .6, -7, 7, 89.2 + lift_, 90.4 + lift_, ENGINE)
        # The masts, a rack of lamps on each, tilted to the field.
        for i in range(4):
            t = PI / 4 + i * PI / 2
            x, y = at(161, t)
            a = math.atan2(y, x)
            with k.at(x, y, 0, a):
                lattice(k, (4, 0, z), (-4, 0, 86), 4.4, 4.4, 12, TRIM, .45)
                k.bar((13, 0, z), (-1, 0, 76), 1.6, 1.6, SHELL)
                with k.at(-5, 0, 0):
                    k.box(-.8, .8, -8, 8, 83.5, 94.7, TRIM)
                    for u in range(5) if k.near else ():
                        for v in range(3):
                            k.box(-1.3, -.7, -7.4 + 3 * u, -4.9 + 3 * u, 84.2 + 3.5 * v, 87.0 + 3.5 * v, ENGINE)
                            less(k, 3)
        # Two boards at the ends.
        for e in (-1, 1):
            x0, x1 = sorted((e * 146, e * 147.6))
            k.box(x0, x1, -17, 17, 81.5, 92, TRIM, STONE)
            x0, x1 = sorted((e * 145.6, e * 146.2))
            k.box(x0, x1, -15.6, 15.6, 82.6, 91, BANDS)
            for y in (-13, 13):
                k.box(e * 148 - 1, e * 148 + 1, y - 1, y + 1, 79, 90, TRIM)
        # The four corners: broad ramps, a pad, kiosks, trees in tubs, crowds' rails.
        for i in range(4):
            with k.at(turn=i * PI / 2 + PI / 4):
                k.bar((206, 0, z - 2.0), (150 if k.near else 152, 0, 60.4), 17, 2.2, STONE, DECK)
                for e in (-1, 1):
                    k.bar((206, e * 8.6, z - .6), (150, e * 8.6, 61.8), .6, 2.0, SHELL)
                    for j in range(k.by(3, 0, 0)):
                        x = lerp(160, 186, j / 2)
                        k.box(x - 1, x + 1, e * 6 - 1, e * 6 + 1, z, lerp(60, 44, (x - 150) / 56) - 1, TRIM)
                        less(k, 0, 1)
            if not k.near:
                continue
            c = rect(-1, 1, -1, 1)[i]
            for j in range(4):
                x, y = c[0] * lerp(100, 148, j / 3), c[1] * lerp(148, 134, (j % 2))
                if j == 2:
                    continue
                stand(k, x - 4, x + 4, y - 3, y + 3, z, z + 4.6, BANDS, (SHELL, DECK, STONE)[j % 3])
                k.box(x - 4.8, x + 4.8, y - 3.8, y + 3.8, z + 4.5, z + 5.1, STONE, (HULL, DECK, STONE)[(i + j) % 3])
            for j in range(3):
                flood(k, c[0] * (60 + 34 * j), c[1] * 152, z, 12)
        # The wall below, on the street.
        c = facet(o, 24)[0]
        for i in range(8):
            a, b = c[i], c[(i + 1) % 8]
            outside(k, (lerp(a[0], b[0], .02), lerp(a[1], b[1], .02)), (lerp(a[0], b[0], .98), lerp(a[1], b[1], .98)), 6, 42, r, 30)
        rim(k, c, z, .8, .8)
