"""Style "verre": its square as one sees it standing on it (recettes_place.py has the words). From further off it is square_afar in
recettes_verre.py: the same plan, the same heights, the same lights."""
import math
import random
from kit import DECK, ENGINE, HULL, LAMP, MACHINE, PI, PLATES, ROOF, TAU, TRIM, UNDER, WATER, grown, lerp, rect, ring, soft
from mathutils import Vector
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, TUBE, board, coded, laid, less
from recettes_neon import tube as glow
from recettes_place import bench, bollard, bolts, chip, disc, fine, frame, gusset, handle, hatch, hinge, lamp_rail, piece, shut, slab, table, tube, walkers
from recettes_verre import AMBER, BLUE, CAST, FIRE, GOLD, HALL, HOUSE, ICE, LEDS, NET, PALE, PINK, POOL, WHITE, flank, hem, line, raw, sheet, skin, square_afar


def turning(c, r, a0, a1, n):
    """Points on a stretch of a circle."""
    return [(c[0] + r * math.cos(lerp(a0, a1, i / n)), c[1] + r * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]


def rail(k, h, e, gates):
    """Round the square sheets of glass held in a shoe of metal, a round hand rail over them on posts with their feet, a line of light
    below; at each opening two posts of metal with a lamp in a channel and a door to their wiring, a sill, ribs one feels underfoot."""
    y = -e + .5
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            for a, b in ((-e + .3, at - 7.34), (at + 7.34, e - .3)):
                shut(k, a, b, CAST, .025, 2)([(y - .17, h - .02), (y + .17, h - .02), (y + .17, h + .13), (y - .17, h + .13)])
                shut(k, a, b, TRIM, .008)([(y - .045, h + .12), (y + .045, h + .12), (y + .045, h + .23), (y - .045, h + .23)])
                n = max(2, round((b - a) / 5.6))
                for i in range(n + 1):
                    x = lerp(a + .06, b - .06, i / n)
                    slab(k, x - .035, x + .035, y - .055, y + .055, h + .12, h + 1.15, TRIM, .012)
                    if i < n:
                        l = (b - a - .12) / n
                        for j in (0, 1):
                            # A sheet, its bright edge, a hand's breadth from the next.
                            u0, u1 = x + .055 + j * (l / 2 - .02), x + l / 2 - .015 + j * (l / 2 - .02)
                            k.box(u0, u1, y - .011, y + .011, h + .22, h + 1.10, WATER)
                            less(k, 0)
                tube(k, [(a + .03, y, h + 1.0), (a + .03, y, h + 1.18), (b - .03, y, h + 1.18), (b - .03, y, h + 1.0)], .030, TRIM, 8, .08)
                glow(k, (a, y + .185, h + .05), (b, y + .185, h + .05), .028, WHITE)
            for s in (-1, 1):
                x = at + s * 7
                slab(k, x - .46, x + .46, y - .46, y + .46, h - .02, h + .035, TRIM, .012, 1, .06)
                bolts(k, [(x + i * .39, y + j * .39) for i in (-1, 1) for j in (-1, 1)], h + .035, .026, .030)
                slab(k, x - .28, x + .28, y - .28, y + .28, h, h + 2.52, TRIM, .02, 1, .05)
                slab(k, x - .32, x + .32, y - .32, y + .32, h + 2.50, h + 2.60, HULL, .03, 1, .07, under=True)
                for f in (-1, 1):
                    # (On its two sides, as the opening is seen from without and within.)
                    lamp_rail(k, (x + f * .305, y, h + .42), (x + f * .305, y, h + 2.36), (0, 1, 0), WHITE, .030)
                with k.wall((x + .28, y + .28), (x - .28, y + .28)):
                    hatch(k, .10, .46, h + .38, h + .98, 0, TRIM, HULL)
                    chip(k, .13, .43, h + 1.42, h + 1.62, 0, .012, HULL)
            o = [(at - 5.9, -e + .08), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 5.9, -e + .08)]
            k.loft([([(lerp(at, x, .8), lerp(-e + .5, yy, .4)) for x, yy in o], h - 2.3), (grown(o, -.05), h - .56)], TRIM, TRIM, TRIM)
            piece(k, o, h - .58, h - .004, CAST, .05, 3, .16, under=True)
            slab(k, at - 5.96, at + 5.96, -e - .14, -e + .14, h - .02, h + .010, TRIM, .008)
            for i in range(5):
                chip(k, at - 4.1, at + 4.1, -54.52 + .075 * i, -54.48 + .075 * i, h - .01, h + .005, TRIM)


def shop(k, u, w, h, what, name, r):
    """In the frame of a wall: a shop: its window lit, a sill, posts, a door with its long handle, an awning on arms, its name."""
    sheet(k, (u, h + .28, .16), (w, 0, 0), (0, 3.7, 0), STALL, what, (w, 3.7))
    for x in (u - .15, u + w + .15):
        slab(k, x - .15, x + .15, h - .02, h + 4.1, 0, .36, TRIM, .02, 1)
    slab(k, u, u + w, h + .10, h + .32, 0, .40, CAST, .02, 1)
    slab(k, u, u + w, h + 2.62, h + 2.70, .1, .27, TRIM, .008)
    slab(k, u, u + w, h + 3.90, h + 4.12, 0, .40, TRIM, .02, 1)
    m = u + w * .72
    for x in (u + w * .24, u + w * .48, m - .55, m + .55):
        chip(k, x - .025, x + .025, h + .30, h + 3.92, .12, .25, TRIM)
    frame(k, rect(m - .50, m + .50, h + .30, h + 2.60), .08, .14, .29, HULL, .010)
    handle(k, m - .36, h + 1.0, h + 1.9, .28, TRIM, .016, .07)
    with k.upright():
        slab(k, u + .05, u + w - .05, -1.75, -.05, h + 4.13, h + 4.20, HULL, .02, 1, .05, under=True)
    for x in (u + .5, u + w - .5):
        tube(k, [(x, h + 4.18, 1.6), (x, h + 5.6, .1)], .018, TRIM, 5)
    board(k, (u + .5, h + 4.55, .62), (w - 1.0, 0, 0), (0, .95, 0), *name, (5, 1), .1)
    for x in (u + 1.0, u + w - 1.0):
        tube(k, [(x, h + 5.0, 0), (x, h + 5.0, .54)], .025, TRIM, 5)


def house(k, h, r):
    """The house of glass: its corners round to the eye, posts from floor to roof, a transom, shops on the two walks, a thin white roof
    with a rounded lip on slender columns; on it a lantern, a rail of glass, plant in rows."""
    c, w, d = (-34, 29), 28.0, 38.0
    o = soft(*c, w, d, 7.0, 7)
    skin(k, [(o, h - .1), (o, h + 8.4)], TRIM, code=(STALL, HALL + 2), only=range(len(o)), wound=True)
    lip = [(1.2, 8.30), (4.30, 8.86), (4.50, 8.93), (4.58, 9.04), (4.60, 9.15), (4.58, 9.26), (4.50, 9.36), (4.38, 9.40)]
    k.loft([(grown(o, a), h + z) for a, z in lip], HULL, ROOF, HULL, (1,))
    hem(k, grown(o, 4.63), h + 9.15, .04, WHITE)
    for z0, z1, out, mat in ((-.02, .20, .30, CAST), (4.12, 4.38, .24, TRIM), (8.0, 8.32, .20, TRIM)):
        k.loft([(grown(o, out), h + z0), (grown(o, out), h + z1 - .02), (grown(o, out - .02), h + z1)], mat, None, None, (0, 2))
    m = len(o)
    for i in range(m):
        a, b = Vector(o[i]), Vector(o[(i + 1) % m])
        l = (b - a).length
        n = max(1, round(l / 2.4))
        with k.wall(a, b):
            for j in range(n):
                if l > 2 or i % 2 == 0:
                    chip(k, l * j / n - .05, l * j / n + .05, h + .15, h + 8.1, -.02, .16, TRIM)
    g = soft(*c, w + 6, d + 6, 9, 3)
    for i, (x, y) in enumerate(g):
        if i % 2 == 0:
            tube(k, [(x, y, h), (x, y, h + 8.8)], .15, HULL, 12)
            disc(k, x, y, h, .27, .07, TRIM, 12)
            k.lathe([(.15, h + 8.2), (.30, h + 8.75)], 12, HULL, (x, y))
            less(k, -1, -2)
    with k.wall((c[0] + w / 2, c[1] - d / 2 + 7), (c[0] + w / 2, c[1] + d / 2 - 7)):
        for i in range(4):
            shop(k, 6 * i + .3, 5.4, h, (1, 4, 2, 6)[i], ((LETTERS, SHEET)[i % 2], (PALE, BLUE, GOLD, PINK)[i]), r)
    with k.wall((c[0] - w / 2 + 7, c[1] - d / 2), (c[0] + w / 2 - 7, c[1] - d / 2)):
        for i in range(2):
            shop(k, 7.2 * i + .3, 6.4, h, (5, 0)[i], (LETTERS, (PALE, FIRE)[i]), r)
    t, q = h + 9.4, (c[0], c[1] + 4)
    k.lathe([(6, t - .05), (6, t + 4.2), (8.2, t + 4.3), (8.26, t + 4.5), (8.2, t + 4.7)], 32, [WATER, HULL, HULL], q, top=ROOF)
    hem(k, ring(*q, 8.28, 32), t + 4.5, .05, AMBER)
    p = grown(o, 3.2)
    for i in range(m):
        a, b = p[i], p[(i + 1) % m]
        with k.wall(a, b):
            k.box(0, math.dist(a, b), t, t + 1.08, -.012, .012, WATER)
            less(k, 0, 1, 3, 5)
    tube(k, [(*q, t + 1.1) for q in (*p, p[0])], .035, TRIM, 6)
    for i in range(3):
        slab(k, c[0] - 8 + 5.6 * i, c[0] - 4 + 5.6 * i, c[1] - 17, c[1] - 14.4, t - .02, t + 1.5, MACHINE, .04, 1)


def ball(k, x, y, z, R):
    """The ball of lights, round to the eye."""
    n, m = 32, 16
    v = [(x + R * math.sin(PI * j / m) * math.cos(TAU * i / n), y + R * math.sin(PI * j / m) * math.sin(TAU * i / n), z - R * math.cos(PI * j / m)) for j in range(m + 1) for i in range(n)]
    f = []
    for j in range(m):
        for i in range(n):
            c = [j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i]
            uv = [(24 * a / n, 12 * b / m) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            keep = [q for q in range(4) if not (j == 0 and q == 1 or j == m - 1 and q == 3)]
            f.append((tuple(c[q] for q in keep), ENGINE, 1, coded(SCREEN * 17 + LEDS, [uv[q] for q in keep])))
    raw(k, v, f)


def globe(k, h):
    """A ball of lights over a round basin, in a ring held by three legs that stand on bolted plates; two rounds of steps with a rounded
    nose to sit on, slats on the upper one."""
    x, y = 26, 28
    n, a0, a1 = 48, -.35, TAU - 1.1
    nose = lambda r0, r1, z: [(r0, h - .02), (r1, h - .02), (r1, h + z - .035), (r1 - .010, h + z - .010), (r1 - .035, h + z), (r0, h + z)]
    for a, b, z in ((13.4, 11.9, .42), (11.95, 10.5, .84)):
        k.hoop(nose(b, a, z), n - 8, CAST, (x, y), a=(a0, a1))
        line(k, [(*p, h + z - .10) for p in turning((x, y), a + .012, a0, a1, 30)], .018, WHITE)
    for i in range(8):
        # Slats, bent as the step is.
        a = lerp(a0 + .3, a1 - .3, i / 7)
        for R in (11.0, 11.35):
            k.hoop([(R, h + .835), (R + .30, h + .835), (R + .30, h + .872), (R + .292, h + .880), (R + .008, h + .880), (R, h + .872)], 4, TRIM, (x, y), a=(a - .13, a + .13))
    k.hoop([(8.8, h - .02), (9.6, h - .02), (9.6, h + .37), (9.57, h + .40), (8.83, h + .40), (8.8, h + .37)], n, TRIM, (x, y))
    o = ring(x, y, 8.9, n)
    raw(k, [(*q, h + .24) for q in o], [(tuple(range(n)), ENGINE, 1, coded(TUBE * 17 + POOL, o))])
    ball(k, x, y, h + 10.5, 5.6)
    k.hoop([(5.72, h + 10.25), (5.98, h + 10.25), (6.05, h + 10.32), (6.05, h + 10.68), (5.98, h + 10.75), (5.72, h + 10.75)], n, TRIM, (x, y))
    for i in range(3):
        a = i * TAU / 3 + .5
        p, q = (x + 7.6 * math.cos(a), y + 7.6 * math.sin(a), h + .1), (x + 2.2 * math.cos(a + 1.1), y + 2.2 * math.sin(a + 1.1), h + 6.2)
        tube(k, [p, q], .16, HULL, 12)
        k.lathe([(.55, h + .2), (.55, h + .34), (.50, h + .38), (.26, h + .42), (.20, h + .75)], 16, TRIM, p[:2])
        less(k, -1, -2)
        bolts(k, [(p[0] + .43 * math.cos(b), p[1] + .43 * math.sin(b)) for b in (.4, 1.45, 2.5, 3.55, 4.6, 5.65)], h + .36, .035, .05)


def stage(k, h):
    """The great screen: a frame in lengths, posts of rolled steel on bolted plates with their stays, a gallery behind for those who mend
    it, its rail, its ladder; two cupboards; before it rows to sit on."""
    with k.wall((42, -45), (12, -45)):
        board(k, (0, h + 3.4, .5), (30, 0, 0), (0, 13.5, 0), SCREEN, 0, (7, 3.2), .6)
        for u0, u1, z0, z1 in [(5 * i + .008, 5 * i + 4.992, a, b) for i in range(6) for a, b in ((h + 2.9, h + 3.38), (h + 16.92, h + 17.4))] + [(a, b, h + 2.9 + 2.9 * i, h + 5.79 + 2.9 * i) for i in range(5) for a, b in ((-.48, -.02), (30.02, 30.48))]:
            slab(k, u0, u1, z0, z1, -.2, .74, TRIM, .03, 1, 0)
        for u in (2, 10.6, 19.4, 28):
            # Each post: two flanges and a web, a plate, its stay.
            for o in (-1.40, -.32):
                slab(k, u - .30, u + .30, h, h + 17, o, o + .07, TRIM, .008)
            chip(k, u - .03, u + .03, h, h + 17, -1.36, -.30, TRIM)
            with k.upright():
                slab(k, u - .52, u + .52, .05, 1.70, h - .02, h + .05, TRIM, .012, 1, .05)
                bolts(k, [(u + s * .42, y) for s in (-1, 1) for y in (.2, .87, 1.55)], h + .05, .035, .045)
                for s in (-1, 1):
                    gusset(k, (u + s * .28, 1.36, h + .04), (u + s * .28, 1.66, h + .04), (u + s * .28, 1.36, h + .5), .03, TRIM)
                disc(k, u, 3.4, h, .28, .06, TRIM, 12)
            tube(k, [(u, h + .02, -3.4), (u, h + 12, -1.35)], .10, TRIM, 10)
        with k.upright():
            # The gallery.
            slab(k, .2, 29.8, 1.45, 2.35, h + 3.05, h + 3.16, TRIM, .02, 1)
            for i in range(9):
                x = lerp(.3, 29.7, i / 8)
                tube(k, [(x, 2.30, h + 3.1), (x, 2.30, h + 4.2)], .020, TRIM, 5)
            for z, R in ((4.2, .026), (3.68, .014)):
                tube(k, [(.3, 2.30, h + z), (29.7, 2.30, h + z)], R, TRIM, 8)
            for x in (28.9, 29.35):
                tube(k, [(x, 2.46, h + .02), (x, 2.46, h + 4.3), (x, 2.2, h + 4.5)], .022, TRIM, 6, .1)
            for i in range(10):
                tube(k, [(28.9, 2.46, h + .35 + .3 * i), (29.35, 2.46, h + .35 + .3 * i)], .013, TRIM, 4)
        # Its plinth, in blocks; the cupboards.
        for i in range(6):
            with k.upright():
                slab(k, 5 * i + .01, 5 * i + 4.99, -4.2, -.4, h - .02, h + .9, CAST, .035, 1, .04)
        glow(k, (.05, h + .78, 4.215), (29.95, h + .78, 4.215), .03, HOUSE)
        for u in (5.2, 23.6):
            with k.upright():
                slab(k, u, u + 1.5, .5, 1.1, h - .02, h + 1.9, HULL, .02, 1, .03)
    with k.wall((12, -46.8), (42, -46.8)):
        board(k, (3, h + 5, 0), (24, 0, 0), (0, 10, 0), SCREEN, NET + 1, (8, 3.3), .2)
    for i in range(3):
        y, x0, x1 = -33.5 + 3.2 * i, 13 - 1.5 * i, 41 + 1.5 * i
        n = 6 + i // 2
        chip(k, x0 + .1, x1 - .1, y + .10, y + 1.0, h, h + .15, TRIM)
        for j in range(n):
            u0, u1 = lerp(x0, x1, j / n) + .008, lerp(x0, x1, (j + 1) / n) - .008
            slab(k, u0, u1, y, y + 1.1, h + .12, h + .42, CAST, .03, 1, .04, under=True)
            if j % 2 == i % 2:
                for s in range(4):
                    slab(k, u0 + .3, u1 - .3, y + .17 + .195 * s, y + .345 + .195 * s, h + .41, h + .455, TRIM, .010)
        glow(k, (x0 + .1, y + .08, h + .08), (x1 - .1, y + .08, h + .08), .02, WHITE)


def kiosk(k, x, y, h, turn, what, name):
    """A stall of its own: a plinth, a round body, glass between posts, a counter with its rounded edge, a door at the back, a lid with
    a lip, plant on it, its name on two legs."""
    with k.at(x, y, 0, turn):
        o = soft(0, 0, 5.2, 3.2, 1.0, 4)
        rings = lambda *p: [(grown(o, a), h + z) for a, z in p]
        k.loft(rings((-.06, -.02), (-.06, .12)), TRIM)
        less(k, -1, -2)
        k.loft(rings((0, .10), (0, .96), (-.012, .985), (-.04, 1.0)), HULL, TRIM, TRIM, (1,))
        skin(k, rings((-.12, .95), (-.12, 2.75)), TRIM, code=(STALL, what), only=range(len(o)), wound=True)
        lid = soft(0, 0, 5.2, 3.2, 1.0, 6)
        k.loft([(grown(lid, a), h + z) for a, z in ((.62, 2.70), (.78, 2.76), (.84, 2.84), (.84, 2.94), (.78, 3.04), (.62, 3.10))], HULL, TRIM, HULL, (1,))
        hem(k, grown(lid, .86), h + 2.90, .02, WHITE)
        for i in range(0, len(o), 1):
            a, b = Vector(grown(o, -.10)[i]), Vector(grown(o, -.10)[(i + 1) % len(o)])
            l = (b - a).length
            if l > 1 or i % 2 == 0:
                with k.wall(a, b):
                    for f in (0, .34, .67) if l > 2 else (0, .5) if l > 1 else (0,):
                        chip(k, l * f - .025, l * f + .025, h + .98, h + 2.74, -.03, .05, TRIM)
        slab(k, -1.7, 1.7, -2.02, -1.52, h + .99, h + 1.05, CAST, .02, 2, .08, under=True)
        for u in (-1.3, 1.3):
            gusset(k, (u, -1.58, h + .98), (u, -1.95, h + .98), (u, -1.58, h + .62), .03, TRIM)
        with k.wall((.9, 1.6), (-.9, 1.6)):
            # (The door of the one who keeps it.)
            frame(k, rect(.35, 1.45, h + .06, h + 2.55), .07, -.1, .05, TRIM, .010)
            slab(k, .43, 1.37, h + .10, h + 2.47, -.1, .025, HULL, .008)
            handle(k, 1.24, h + 1.0, h + 1.25, .025, TRIM, .011)
            for z in (.45, 2.1):
                hinge(k, .43, h + z, .03, TRIM)
        slab(k, -1.9, -.7, .2, 1.0, h + 3.08, h + 3.55, MACHINE, .03, 1)
        for u in (-1.5, 1.5):
            tube(k, [(u, -.66, h + 3.08), (u, -.66, h + 3.4)], .03, TRIM, 6)
        board(k, (-1.9, -.6, h + 3.3), (3.8, 0, 0), (0, 0, .9), *name, (5, 1), .12, True)


def way_down(k, h):
    """The way down: a vault of glass on round ribs, a kerb, doors in both ends under a sign; beside it two lifts in round shafts of
    glass, each with its rings, its door and its button."""
    with k.at(-35, -34, 0, PI / 2):
        k.barrel(-8, 8, 7.6, h - .02, h + 1.4, 3.4, CAST, WATER, WATER, 24)
        for y in (-3.86, 3.86):
            slab(k, -8.1, 8.1, y - .16, y + .16, h - .02, h + .46, CAST, .03, 1, .05)
        for i in range(9):
            x = -8 + 2 * i
            a = [(x, 3.86 * math.cos(PI * q / 16), h + 1.4 + 3.5 * math.sin(PI * q / 16)) for q in range(17)]
            tube(k, [(x, 3.86, h + .44)] + a + [(x, -3.86, h + .44)], .085 if i % 8 == 0 else .055, TRIM, 6)
            if i % 8 == 0:
                line(k, [(q[0] + (.12 if i else -.12), q[1], q[2]) for q in a], .04, BLUE)
        for f in (.25, .5, .75):
            y, z = 3.84 * math.cos(PI * f), 3.48 * math.sin(PI * f)
            tube(k, [(-8, y, h + 1.4 + z), (8, y, h + 1.4 + z)], .035, TRIM, 6)
        for e in ((-8, 3.4, -3.4), (8, -3.4, 3.4)):
            with k.wall((e[0], e[1]), (e[0], e[2])):
                sheet(k, (.2, h + .02, .1), (6.4, 0, 0), (0, 3.4, 0), STALL, HALL + 6, (6.4, 3.4))
                for u in (.1, 2.2, 4.6, 6.7):
                    slab(k, u - .09, u + .09, h - .02, h + 3.55, 0, .30, TRIM, .02, 1)
                slab(k, 0, 6.8, h + 3.42, h + 3.62, 0, .34, TRIM, .02, 1)
                for u in (1.15, 3.4, 5.65):
                    w = .98 if u != 3.4 else 1.12
                    for s in (-1, 1):
                        a, b = sorted((u + s * .02, u + s * w))
                        frame(k, rect(a, b, h + .04, h + 3.40), .06, .08, .17, TRIM, .008)
                        handle(k, u + s * .12, h + .8, h + 1.5, .17, TRIM, .014)
                with k.upright():
                    slab(k, -.2, 7.0, -1.0, 0, h - .02, h + .025, TRIM, .012, 1, .04)
                board(k, (.9, h + 5.2, .15), (5, 0, 0), (0, 1.0, 0), SHEET, BLUE, (5, 1), .15, True)
    for x, y in ((-25.6, -30), (-25.6, -38)):
        n = 24
        k.lathe([(1.88, h - .02), (1.88, h + .16), (1.84, h + .20), (1.7, h + .20)], n, CAST, (x, y))
        less(k, -1, -2)
        k.lathe([(1.7, h + .15), (1.7, h + 6.4), (1.95, h + 6.46), (2.02, h + 6.54), (2.02, h + 6.82), (1.95, h + 6.9)], n, [WATER, TRIM, HULL], (x, y), top=ROOF)
        less(k, -2)
        for z in (.3, 3.0):
            hem(k, ring(x, y, 1.76, n), h + z, .035, WHITE)
        for z in (2.62, 4.7):
            k.hoop([(1.68, h + z), (1.76, h + z), (1.77, h + z + .02), (1.77, h + z + .10), (1.76, h + z + .12), (1.68, h + z + .12)], n, TRIM, (x, y))
        for i in range(8):
            a = TAU * (i + .5) / 8
            tube(k, [(x + 1.73 * math.cos(a), y + 1.73 * math.sin(a), h + .2), (x + 1.73 * math.cos(a), y + 1.73 * math.sin(a), h + 6.42)], .035, TRIM, 5)
        with k.wall((x + 1.62, y - .75), (x + 1.62, y + .75)):
            frame(k, rect(0, 1.5, h + .02, h + 2.55), .12, 0, .30, TRIM, .015, 2)
            for a in (.13, .76):
                slab(k, a, a + .61, h + .06, h + 2.42, 0, .22, HULL, .008)
            slab(k, 1.60, 1.76, h + .95, h + 1.25, .0, .32, TRIM, .01)
            k.box(1.66, 1.70, h + 1.12, h + 1.16, .31, .33, LAMP)


def island(k, q, h):
    """A long seat of cast stone: blocks on a dark foot set back, a thick back down the middle, slats on every other block."""
    x0, x1, y0, y1 = q
    along = y1 - y0 > x1 - x0
    l, w = (y1 - y0, x1 - x0) if along else (x1 - x0, y1 - y0)
    with k.at((x0 + x1) / 2, (y0 + y1) / 2, 0, PI / 2 if along else 0):
        chip(k, -l / 2 + .12, l / 2 - .12, -w / 2 + .12, w / 2 - .12, h, h + .14, TRIM)
        n = max(1, round(l / 4.4))
        for i in range(n):
            a, b = -l / 2 + l * i / n + .008, -l / 2 + l * (i + 1) / n - .008
            slab(k, a, b, -w / 2, w / 2, h + .11, h + .45, CAST, .03, 1, .05, under=True)
            slab(k, a + (.35 if i == 0 else 0), b - (.35 if i == n - 1 else 0), -w * .14, w * .14, h + .44, h + .84, CAST, .035, 1, .05)
            if i % 2 == 0:
                for s in (-1, 1):
                    y, t = s * w * .5, (w * .36 - .16) / 2
                    for j in range(2):
                        c = sorted((y - s * (.09 + t * j), y - s * (.09 + t * (j + 1) - .02)))
                        slab(k, a + .3, b - .3, *c, h + .44, h + .485, TRIM, .010)
        for s in (-1, 1):
            glow(k, (-l / 2 + .15, s * (w / 2 - .10), h + .07), (l / 2 - .15, s * (w / 2 - .10), h + .07), .022, WHITE)


def totem(k, x, y, z, turn, which, h=2.7):
    """A board that tells the way: a rounded case on a plate, its picture behind a rebate on both faces."""
    with k.at(x, y, z, turn):
        slab(k, -.74, .74, -.26, .26, -.02, .03, TRIM, .010, 1, .05)
        slab(k, -.62, .62, -.11, .11, .02, h, TRIM, .03, 1, .05)
        for e in (0, PI):
            with k.at(turn=e):
                sheet(k, (-.52, -.119, .75), (1.04, 0, 0), (0, 0, h - .95), SCREEN, which % 8, (2.4, 4.2))
                with k.wall((-.62, -.11), (.62, -.11)):
                    frame(k, rect(.055, 1.185, .70, h - .15), .045, -.01, .022, HULL, .007)


def things(k, h, r):
    """What stands about: tables, benches, boards, low lamps, bins; people."""
    for i, (x, y) in enumerate(((-15.9, 12), (-16.1, 19.5), (-15.8, 25), (-16.0, 30.5), (-37, 5.2), (-29, 5.3), (5.2, -19.4), (-24.5, -18.2))):
        table(k, x, y, h, r, i < 6, HULL, HULL, TRIM)
    for x, y, t in ((4, 4.2, 0), (12, 4.2, 0), (32, 4.2, 0), (40, 4.2, 0), (1.0, 14, PI / 2), (1.0, 30, PI / 2), (1.0, 42, PI / 2), (-1.2, -26, -PI / 2), (-1.2, -40, -PI / 2), (-18.4, -26, PI / 2), (-18.4, -40, PI / 2), (24, -18, PI), (34, -18, PI)):
        bench(k, x, y, h, t, CAST, TRIM, TRIM, WHITE, 3.2)
    for i, (x, y, t) in enumerate(((-1.4, 4.5, .6), (-18.2, 3.6, -.5), (-1.6, -17.6, 2.4), (-18.2, -17.4, -2.5), (44, 3.4, .2), (-45, -17.2, 3.0))):
        totem(k, x, y, h, t, i * 3)
    for i in range(6):
        for x, y in ((-1.8, 5 + 7.4 * i), (-17.4, -20 - 5 * i)):
            if -50 < y < 50 and (x, y) != (-1.8, 5):
                bollard(k, x, y, h, WHITE, TRIM, HULL)
    for x, y in ((2.2, 5.2), (22, 4.4), (-19.2, 5.4), (-2.0, -21), (28.8, -17.8)):
        # A bin: a drum on a foot, its lid over a dark mouth.
        k.lathe([(.22, h - .004), (.22, h + .05), (.26, h + .07), (.275, h + .70), (.26, h + .72)], 12, HULL, (x, y))
        less(k, -2)
        k.lathe([(.20, h + .71), (.20, h + .84)], 8, UNDER, (x, y))
        less(k, -1, -2)
        k.lathe([(.27, h + .82), (.285, h + .84), (.27, h + .88), (.12, h + .93)], 12, TRIM, (x, y))
    crowd = [(-7.4, 12, 1.6), (-6.5, 41, 1.6), (31, -5, 3.1), (17, -10, .1), (-10.5, -30, -1.5), (26 + 14.6 * math.cos(3.3), 28 + 14.6 * math.sin(3.3), .2)]
    walkers(k, crowd, h, r, ((TRIM, HULL, UNDER, TRIM, CAST), (TRIM, UNDER, TRIM), CAST, (UNDER, UNDER, TRIM)))


def plaza(k, p, s):
    """The square: pale stone level with the deck, two broad walks free across it. In one corner a house of glass under a thin roof, in the
    next a ball of lights over water; across the walk a great screen, kiosks, the way down; long seats of stone; glass all round
    it, over the void."""
    if not k.near:
        return square_afar(k, p, s)
    h, r, e = 90.0, random.Random(s + 3), 52.0
    with k.heap("body"):
        o = rect(-50, 50, -50, 50)
        k.loft([(o, -31.5), (o, 0), (o, h - 4)], [UNDER, PLATES], ROOF, TRIM)
        E = lambda d: rect(-e + d, e - d, -e + d, e - d)
        k.loft([(rect(-49.9, 49.9, -49.9, 49.9), h - 4.4), (rect(-51.2, 51.2, -51.2, 51.2), h - 1.6), (E(.03), h - 1.2), (E(.03), h - .04), (E(.05), h - .012), (E(.07), h)], [TRIM, TRIM, CAST], DECK, TRIM, (0, 0, 0, 2, 2))
    gates = (-9.6, -4.0, 9.6, 12.0)
    walks = [(rect(-51, 51, -15.0, -14.4), TRIM), (rect(-51, 51, -.2, .4), TRIM), (rect(-17.0, -16.4, -51, 51), TRIM), (rect(-2.8, -2.2, -51, 51), TRIM)]
    rounds = [(ring(26, 28, 19.0, 96), HULL), (ring(26, 28, 18.2, 96), DECK), (ring(26, 28, 15.6, 96), HULL), (ring(26, 28, 15.2, 96), DECK)]
    grid = [(rect(-51, 51, y, y + .3), HULL) for y in (-44, -36, -22, 10, 46)] + [(rect(x, x + .3, -51, 51), HULL) for x in (-44, -20, 8, 44)]
    threads = [(rect(-51, 51, -7.47, -7.41), LAMP), (rect(-9.63, -9.57, -51, 51), LAMP)]
    k.inlay(h, DECK, grid + rounds + walks + threads)
    with laid(k), fine(k):
        flank(k, (-50, 50, -50, 50), h - 4, r, ICE)
        house(k, h, r)
        globe(k, h)
        stage(k, h)
        way_down(k, h)
        rail(k, h, e, gates)
        for i, (x, y, t) in enumerate(((4, -23, PI), (11.5, -21.5, PI), (47, -24, PI / 2), (-23, -21, PI))):
            kiosk(k, x, y, h, t, (1, 4, 6, 3)[i], ((LETTERS, PINK), (SHEET, BLUE), (LETTERS, GOLD), (LETTERS, PALE))[i])
        for q in ((3.5, 6.5, 8, 44), (45.6, 48.2, 8, 46), (12, 42, 47.4, 49.8), (-48.5, -45.5, -46, -24), (4.5, 8.5, -48, -30), (-21.5, -19.5, -48, -42)):
            island(k, q, h)
        things(k, h, r)
