"""Style "acier": its square as one sees it standing on it (recettes_place.py has the words). From further off it is square_afar in
recettes_acier.py: the same plan, the same heights, the same lights."""
import math
import random
from kit import DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TRIM, WATER, grown, lerp, rect
from mathutils import Matrix, Vector
from recettes_acier import AMBER, FLOOD, GREEN, HALL, ICE, WARM, at_z, bay, folded, hull, mast_, matters, plating, shaft, square_afar, through
from recettes_neon import LETTERS, SHEET, STALL, TUBE, board, laid, less, stand
from recettes_neon import tube as glow
from recettes_place import bar, bench, bollard, bolts, chip, disc, fine, frame, gusset, handle, hatch, hinge, lamp_rail, louvres, piece, rounded, shut, slab, tube, walkers
from recettes_verre import dish, line, lit, raw, sheet, sides

def blade(k, x, w, foot, head, h, cuts, mat, bolted=.22, look=1):
    """A blade of steel standing in the plane x: a core, sheets with open joints over it, a flat along each edge, a cap, a plate
    under it with its bolts and stiffeners; look: the side (-1, 1) whose bolts one sees. foot: (y, y) where it begins and ends below; head: ((y, z), (y, z)) above."""
    (ya, yb), ((yA, zA), (yB, zB)) = foot, head
    e0, e1 = lambda z: lerp(ya, yA, z / zA), lambda z: lerp(yb, yB, z / zB)
    c, up = rect(x - w + .03, x + w - .03, ya + .03, yb - .03), rect(x - w + .03, x + w - .03, yA + .03, yB - .03)
    hull(k, [at_z(c, h - .02), [(*p, h + (zA if i < 2 else zB) - .03) for i, p in enumerate(up)]], TRIM)
    less(k, -2)
    zs = [.05, *cuts]
    for s in (-1, 1):
        y0 = ya - 1 if s > 0 else yb + 1
        with k.wall((x + s * (w - .03), y0), (x + s * (w - .03), y0 + s)):
            to = lambda o: [(s * (y - y0), h + z) for y, z in (o if s > 0 else reversed(o))]
            for i, z0 in enumerate(zs):
                if i + 1 < len(zs):
                    z1 = zs[i + 1] - .02
                    o = [(e0(z0) + .07, z0), (e1(z0) - .07, z0), (e1(z1) - .07, z1), (e0(z1) + .07, z1)]
                else:
                    t = .07
                    o = [(e0(z0) + .07, z0), (e1(z0) - .07, z0), (e1(zB) - .07, zB - t), (e0(zA) + .07, zA - t)]
                piece(k, to(o), -.02, .03, mat if i % 2 == 0 or len(zs) < 3 else PLATES, .010)
                a, b, c_, d = [Vector(p) for p in o]
                m = (a + b + c_ + d) / 4
                if z0 < 2 and s == look:
                    bolts(k, to([tuple(p + (m - p).normalized() * bolted * .6) for p in (a, b, c_, d)]), .03, .020, .012)
    # Its edges, its cap.
    bar(k, (x, ya + .02, h), (x, yA + .02, h + zA - .02), 2 * w + .03, .06, STONE, .018, 2)
    bar(k, (x, yb - .02, h), (x, yB - .02, h + zB - .02), 2 * w + .03, .06, STONE, .018, 2)
    d = (Vector((yB, zB)) - Vector((yA, zA))).normalized() * .05
    bar(k, (x, yA - d.x, h + zA - d.y + .01), (x, yB + d.x, h + zB + d.y + .01), 2 * w + .10, .07, STONE, .022, 2, True)
    # What holds it to the ground.
    g = .24
    slab(k, x - w - g, x + w + g, ya - g * .8, yb + g * .8, h - .02, h + .025, TRIM, .008)
    n = max(2, round((yb - ya) / .75))
    ys = [lerp(ya + .10, yb - .10, i / (n - 1)) for i in range(n)]
    bolts(k, [(x + s * (w + g * .55), y + .11) for s in (-1, 1) for y in ys], h + .025, .026, .03)
    for y in ys:
        for s in (-1, 1):
            gusset(k, (x + s * (w - .01), y - .02, h + .02), (x + s * (w + g * .85), y - .02, h + .02), (x + s * (w - .01), y - .02, h + .30), .016, TRIM)


def rim(k, h, e, gates):
    """Round the square a wall one leans on: a dark core, sheets on its inner face, a coping of steel, a round hand rail on posts;
    at each opening two blades, a door to their wiring in one, a tall lamp in both, and the plate one stands on over the canyon."""
    y = -e + .6
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            for a, b in ((-e + .4, at - 7.66), (at + 7.66, e - .4)):
                stand(k, a, b, y - .28, y + .20, h, h + .99, TRIM)
                shut(k, a, b, STONE, .02)([(y - .33, h - .02), (y + .29, h - .02), (y + .29, h + .13), (y - .33, h + .13)])
                less(k, -1, -2)
                n = max(1, round((b - a) / 6.6))
                with k.wall((b, y + .20), (a, y + .20)):
                    for i in range(n):
                        u0, u1 = (b - a) * i / n + .008, (b - a) * (i + 1) / n - .008
                        slab(k, u0, u1, h + .165, h + .965, -.02, .03, PLATES, .010)
                        if i % 3 == 1:
                            louvres(k, (u0 + u1) / 2 - .45, (u0 + u1) / 2 + .45, h + .36, h + .70, .03, TRIM, TRIM, .05, .022, STONE)
                # The outer face, for who comes by air; the coping in lengths.
                k.box(a, b, y - .32, y - .26, h + .16, h + .96, PLATES)
                less(k, 0, 4)
                for i in range(n):
                    u0, u1 = lerp(a, b, i / n) + .005, lerp(a, b, (i + 1) / n) - .005
                    shut(k, u0, u1, STONE, .025, 2)([(y - .40, h + .985), (y + .31, h + .985), (y + .31, h + 1.055), (y - .40, h + 1.085)])
                    less(k, -1, -2)
                glow(k, (a, y + .325, h + .05), (b, y + .325, h + .05), .020, (ICE, WARM)[q % 2])
                m = max(2, round((b - a) / 4.0))
                for i in range(m + 1):
                    x = lerp(a + .25, b - .25, i / m)
                    chip(k, x - .05, x + .05, y - .09, y - .01, h + 1.05, h + 1.082, TRIM)
                    tube(k, [(x, y - .05, h + 1.07), (x, y - .05, h + 1.27)], .014, TRIM, 5)
                tube(k, [(a + .10, y - .05, h + 1.06), (a + .10, y - .05, h + 1.29), (b - .10, y - .05, h + 1.29), (b - .10, y - .05, h + 1.06)], .026, TRIM, 8, .09)
            for s in (-1, 1):
                x, w = at + s * 7.35, .32
                blade(k, x, w, (y - .78, y + .98), ((y - .55, 3.95), (y + .52, 3.35)), h, (1.22, 2.42), STONE, look=-s)
                # (The face that looks at the opening.)
                with k.wall((x - s * w, y + s), (x - s * w, y)):
                    u = lambda yy: s * (y + s - yy)
                    a, b = sorted((u(y - .42), u(y + .10)))
                    hatch(k, a, b, h + .30, h + 1.06, .031, STONE, TRIM, (h + .38, h + .56), s > 0)
                    chip(k, (a + b) / 2 - .10, (a + b) / 2 + .10, h + 1.42, h + 1.56, .02, .038, HULL)
                    lamp_rail(k, (u(y + .44), h + .45, .052), (u(y + .30), h + 3.0, .052), (1, 0, 0), FLOOD)
            # The step out: a plate of its own, a sill over the joint, ribs one feels underfoot before the edge.
            o = [(at - 5.9, -e + .08), (at - 4.6, -54.8), (at + 4.6, -54.8), (at + 5.9, -e + .08)]
            hull(k, [at_z([(lerp(at, x, .8), lerp(-e + .5, yy, .4)) for x, yy in o], h - 2.6), at_z(grown(o, -.05), h - .62)], TRIM, TRIM, TRIM)
            piece(k, o, h - .64, h - .004, STONE, .05, 3, .16, under=True)
            slab(k, at - 5.96, at + 5.96, -e - .14, -e + .14, h - .02, h + .010, TRIM, .008, 1)
            for i in range(3):
                chip(k, at - 5.8, at + 5.8, -e - .085 + .07 * i, -e - .055 + .07 * i, h, h + .015, STONE)
            for i in range(5):
                chip(k, at - 4.55, at + 4.55, -54.52 + .075 * i, -54.48 + .075 * i, h - .01, h + .004, TRIM)
            glow(k, (at - 4.4, -54.83, h - .35), (at + 4.4, -54.83, h - .35), .05, FLOOD)


def leaf(k, lo, hi, z0, z1, mat, b=.05):
    """A thick plate that leans, all its edges rounded."""
    p, q = rounded(lo, .10), rounded(hi, .10)
    k.loft([(p, z0), (q, z1 - b), (grown(q, -.3 * b), z1 - .3 * b), (grown(q, -b), z1)], mat, None, None, (0, 2, 2), [2, 2, 0] * 4)
    less(k, -2)


def monument(k, h):
    """Two slabs of steel that lean towards one another over black water: each three plates, the inner one clad in sheets, held at the
    foot by clamps; between them a way of thick slabs and two lines of light."""
    x, y = 27.0, 28.0
    q = (x - 17, x + 17, y - 16, y + 16)
    frame(k, rect(q[0] - .5, q[1] + .5, q[2] - .5, q[3] + .5), .62, h - .02, h + .27, STONE, .035, 2, .14)
    raw(k, [(q[0], q[2], h + .15), (q[1], q[2], h + .15), (q[1], q[3], h + .15), (q[0], q[3], h + .15)], [((0, 1, 2, 3), WATER, 0, None)])
    for i in range(12):
        a, b = lerp(q[2] - 1.9, q[3] + 1.9, i / 12) + .012, lerp(q[2] - 1.9, q[3] + 1.9, (i + 1) / 12) - .012
        slab(k, x - 2.3, x + 2.3, a, b, h - .02 if i in (0, 11) else h + .19, h + (.15 if i in (0, 11) else .31), STONE, .02, 1, .03, under=0 < i < 11)
    for e in (-2.36, 2.36):
        lamp_rail(k, (x + e, q[2] + .3, h + .25), (x + e, q[3] - .3, h + .25), (0, 0, 1), FLOOD, .03)
    for m, tall in ((-1, 17.6), (1, 15.4)):
        lean = lambda z, d: x + m * lerp(6.4 + d, 1.0 + d * .5, z / 17.6)
        for d0, d1, y0, y1, z1, mat in ((0, 1.6, -7.6, 7.6, tall, TRIM), (1.65, 3.0, -8.6, 6.2, tall - 2.4, PLATES), (3.05, 4.6, -6.4, 8.4, tall - 5.6, PIERS)):
            lo = rect(*sorted((lean(0, d0), lean(0, d1))), y + y0, y + y1)
            hi = rect(*sorted((lean(z1, d0), lean(z1, d1))), y + y0 * .82, y + y1 * .82)
            leaf(k, lo, hi, h - .1, h + z1, mat)
        # The sheets of the inner face, laid in its own plane, narrower as it goes up.
        up = Vector((lean(tall, 0) - lean(0, 0), 0, tall))
        l, up = up.length, up.normalized()
        side = Vector((0, m, 0))
        f = Matrix((side, up, side.cross(up))).transposed().to_4x4()
        f.translation = (lean(0, 0), y, h)
        # (side x up looks towards the way between them.)
        if f.to_3x3().determinant() < 0 or side.cross(up).x * m > 0:
            side = -side
            f = Matrix((side, up, side.cross(up))).transposed().to_4x4()
            f.translation = (lean(0, 0), y, h)
        with k.frame(f):
            rows, half = 7, lambda v: lerp(7.6, 7.6 * .82, v / l) - .06
            for j in range(rows):
                v0, v1 = lerp(.35, l - .1, j / rows) + .012, lerp(.35, l - .1, (j + 1) / rows) - .012
                for i in range(5):
                    t0, t1 = -1 + 2 * i / 5, -1 + 2 * (i + 1) / 5
                    o = [(t0 * half(v0) + .012, v0), (t1 * half(v0) - .012, v0), (t1 * half(v1) - .012, v1), (t0 * half(v1) + .012, v1)]
                    piece(k, o, -.03, .03, STONE, .012)
        for y_ in (-6, -2, 2, 6):
            # Clamps: two cheeks, a foot, four bolts.
            u, c = lean(0, 4.6), y + y_ * .95
            slab(k, *sorted((u - m * .3, u + m * 1.5)), c - .55, c + .55, h - .02, h + .19, TRIM, .02, 1, .05)
            bolts(k, [(u + m * a, c + b) for a in (.95, 1.30) for b in (-.38, .38)], h + .19, .05, .05)
            for b in (-.22, .22):
                gusset(k, (u - m * .35, c + b, h + .15), (u + m * 1.15, c + b, h + .15), (u - m * .75, c + b, h + 2.2), .07, TRIM)
            tube(k, [(u + m * .18, c - .34, h + .62), (u + m * .18, c + .34, h + .62)], .07, STONE, 10, ends=True)
        for y_ in (-7.7, 7.7):
            line(k, [(lean(.6, .1), y + y_, h + .6), (lean(tall - .6, .1), y + y_ * .82, h + tall - .6)], .05, FLOOD)


def house(k, h):
    """The house on the square: plated and blind, a hall behind glass under a canopy on one side, on the other a roller door half up,
    the door of those who work there, their ladder in its cage, mains with their collars, cupboards."""
    x0, x1, y0, y1 = -50.0, -20.0, 7.0, 50.0
    base, up = rect(x0, x1, y0, y1), rect(x0, x1 - 1.4, y0 + 1.4, y1)
    at = through([(h - .1, base), (h + 8.6, up)])
    P = [plating(random.Random(5 + j), l, (2.2, 6.0), .22, .10, 0, (None, STONE, PIERS), .9) for j, l in enumerate((30, 43, 30, 43))]
    hull(k, [folded(at(z), P, z) for z in (h - .1, h + 8.6)], PLATES, ROOF, TRIM, matters(P))
    less(k, -2)
    lid = grown(up, 1.5)
    hull(k, [at_z(grown(up, -.6), h + 8.5), at_z(grown(up, -.6), h + 9.2)], MACHINE, TRIM, TRIM)
    hull(k, [at_z(lid, h + 9.1), at_z(lid, h + 9.9), [(*p, h + (10.6 if p[0] > -30 else 13.4)) for p in grown(lid, -1.0)]], [TRIM, STONE], ROOF, TRIM)
    for a, b in ((lid[0], lid[1]), (lid[1], lid[2])):
        # Its lip: a gutter below, a rounded nose above, the joints of the sheets.
        tube(k, [(*a, h + 9.12), (*b, h + 9.12)], .09, STONE, 8)
        tube(k, [(*a, h + 9.90), (*b, h + 9.90)], .045, STONE, 8)
        with k.wall(a, b):
            l = math.dist(a, b)
            for i in range(int(l / 3.4)):
                slab(k, 3.4 * i + .02, 3.4 * i + 3.38, h + 9.24, h + 9.82, -.02, .025, STONE, .010)
    # The hall, open on the walk: two treads, posts with their feet, glass in frames, two pairs of doors, a canopy on rods.
    a, b = y0 + 4, y1 - 14
    for i, o in enumerate((2.4, 1.5)):
        slab(k, x1 - .6, x1 + o, a - .8 + .2 * i, b + .8 - .2 * i, h + .16 * i - .02, h + .16 * (i + 1), STONE, .025, 2, .08)
        chip(k, x1 + o - .10, x1 + o - .05, a - .5, b + .5, h + .16 * i + .15, h + .16 * (i + 1) + .003, TRIM)
    with k.wall((x1, a), (x1, b)):
        l, n, f = b - a, 10, h + .32
        sheet(k, (0, f, .42), (l, 0, 0), (0, 5.2, 0), STALL, HALL + 3, (l, 5.2))
        for i in range(n + 1):
            x = l * i / n
            slab(k, x - .11, x + .11, f - .02, h + 5.5, .30, .88, TRIM, .022, 2)
            slab(k, x - .17, x + .17, f - .02, f + .05, .30, .96, STONE, .012, 1)
            if i == n:
                break
            u0, u1, door = x + .11, x + l / n - .11, i in (2, 7)
            for y, t in ((f, .09), (f + 2.35, .08), (h + 5.38, .10)) + (() if door else ((f + 1.02, .045),)):
                chip(k, u0, u1, y, y + t, .30, .52, TRIM)
            m = (u0 + u1) / 2
            chip(k, m - .03, m + .03, f, f + (2.35 if door else 5.1), .30, .53, TRIM)
            if door:
                for s in (-1, 1):
                    # A leaf: its stiles, its bar to pull.
                    for q in (m + s * .07, m + s * ((u1 - u0) / 2 - .045)):
                        slab(k, q - .035, q + .035, f + .10, f + 2.34, .50, .57, STONE, .008, 1)
                    slab(k, *sorted((m + s * .035, m + s * ((u1 - u0) / 2 - .01))), f + .10, f + .32, .50, .575, STONE, .008, 1)
                    handle(k, m + s * .16, f + .75, f + 1.55, .57, TRIM, .016, .06)
        with k.upright():
            # (Its canopy: x along, y into the wall, z up.)
            slab(k, -.9, l + .9, -2.9, .3, h + 5.52, h + 5.86, STONE, .05, 3, .12, under=True)
            for i in range(6):
                x = l * (i + .5) / 6
                slab(k, x - .05, x + .05, -2.6, 0, h + 5.40, h + 5.53, TRIM, .01, 1)
                tube(k, [(x, -2.5, h + 5.85), (x, .1, h + 7.5)], .028, TRIM, 6)
                disc(k, x, -2.5, h + 5.85, .07, .04, TRIM, 8)
        glow(k, (-.6, h + 5.49, 2.6), (l + .6, h + 5.49, 2.6), .03, WARM)
        for i in range(5):
            x = l * (i + 1) / 6
            chip(k, x - .55, x + .55, h + 5.42, h + 5.53, .95, 1.45, TRIM)
            k.box(x - .5, x + .5, h + 5.405, h + 5.425, 1.0, 1.4, LAMP)
        board(k, (l + 2.2, h + 6.2, .9), (5.2, 0, 0), (0, 1.2, 0), LETTERS, 4, (4, 1), .12)
        for x in (l + 2.6, l + 7.0):
            tube(k, [(x, h + 6.8, .8), (x, h + 6.8, -.3)], .035, TRIM, 6)
    with k.wall((x0, y0), (x1, y0)):
        # The great door: jambs, a drum over it, slats that have come half down, rails.
        sheet(k, (6.1, h + .1, .30), (7.8, 0, 0), (0, 2.7, 0), STALL, 2, (7.8, 2.7))
        for x in (5.75, 14.25):
            slab(k, x - .28, x + .28, h - .02, h + 5.3, -.3, .80, TRIM, .03, 2)
            slab(k, x - .34, x + .34, h - .02, h + .42, -.3, .90, HULL, .02, 1)
        slab(k, 5.3, 14.7, h + 4.75, h + 5.7, -.3, 1.0, STONE, .08, 3)
        for i in range(11):
            slab(k, 6.0, 14.0, h + 2.62 + .20 * i, h + 2.805 + .20 * i, .3, .56, PLATES, .035, 1, 0)
        slab(k, 6.0, 14.0, h + 2.44, h + 2.61, .28, .60, TRIM, .02, 1)
        handle(k, ((9.6, h + 2.52), (10.4, h + 2.52)), 0, None, .60, STONE, .014, .06)
        slab(k, 5.0, 15.0, h + 5.72, h + 5.84, -.3, 2.2, STONE, .02, 1, .05, under=True)
        glow(k, (6, h + 5.69, 1.9), (14, h + 5.69, 1.9), .04, FLOOD)
        for x, w, y, t in ((16.2, 1.1, .2, 1.9), (17.6, .8, .2, 1.4), (18.8, 1.6, .1, 2.2), (2.2, 1.2, .2, 2.0)):
            slab(k, x, x + w, h + y, h + y + t, -.4, .62, PLATES, .02, 1, .04)
            hatch(k, x + .05, x + w - .05, h + y + .05, h + y + t - .05, .62, STONE, TRIM, (h + y + .16, h + y + .40), x < 18)
            slab(k, x - .04, x + w + .04, h + y + t, h + y + t + .035, -.4, .70, TRIM, .01, 1)
            for q in (x + .15, x + w - .15):
                chip(k, q - .05, q + .05, h - .02, h + y + .02, .1, .55, TRIM)
        for x, R in ((21.6, .16), (22.1, .10), (22.5, .10), (4.2, .13)):
            tube(k, [(x, h - .02, .62), (x, h + 7.6, .30), (x, h + 7.9, -1.4)], R, STONE if R > .12 else TRIM, 12, .4)
            for z in (.0, 2.4, 4.8, 7.0):
                c = lerp(.62, .30, z / 7.6)
                with k.upright():
                    disc(k, x, -c, h + z, R + .05, .045, TRIM, 8)
                if z:
                    chip(k, x - .03, x + .03, h + z, h + z + .045, -.9, c, TRIM)
        # The ladder.
        for x in (25.0, 25.5):
            tube(k, [(x, h + .15, .72), (x, h + 10.3, .62), (x, h + 10.5, .1), (x, h + 10.0, -.8)], .024, TRIM, 8, .25)
        for i in range(30):
            y = h + .45 + .32 * i
            tube(k, [(25.0, y, lerp(.72, .62, i / 30)), (25.5, y, lerp(.72, .62, i / 30))], .014, TRIM, 5)
        for i in range(8):
            y, o = h + 2.5 + .95 * i, lerp(.70, .62, i / 7)
            tube(k, [(25.0, y, o)] + [(25.25 - .37 * math.cos(PI * j / 6), y, o + .10 + .62 * math.sin(PI * j / 6)) for j in range(7)] + [(25.5, y, o)], .013, TRIM, 4)
        for j in range(1, 6, 2):
            u, d = 25.25 - .37 * math.cos(PI * j / 6), .62 * math.sin(PI * j / 6)
            tube(k, [(u, h + 2.5, .80 + d), (u, h + 9.15, .72 + d)], .011, TRIM, 4)
        # The door of those who work there.
        slab(k, 27.05, 28.75, h - .02, h + .10, -.3, 1.0, STONE, .02, 1, .04)
        frame(k, rect(27.15, 28.65, h + .08, h + 2.5), .10, -.2, .50, TRIM, .015, 1, .02)
        slab(k, 27.26, 28.54, h + .12, h + 2.39, -.2, .44, STONE, .010)
        slab(k, 27.42, 28.38, h + 1.45, h + 2.15, .3, .455, PLATES, .008)
        louvres(k, 27.55, 28.25, h + .25, h + .65, .44, TRIM, TRIM, .05, .02)
        for z in (.4, 1.25, 2.1):
            hinge(k, 27.27, h + z, .45, TRIM, .14)
        handle(k, 28.40, h + 1.02, h + 1.24, .44, TRIM, .011, .06)
        with k.upright():
            slab(k, 27.2, 28.6, -1.15, .2, h + 2.72, h + 2.78, STONE, .015, 1, .04, under=True)
        slab(k, 27.5, 28.3, h + 2.52, h + 2.64, 0, .70, TRIM, .01, 1)
        k.box(27.55, 28.25, h + 2.50, h + 2.53, .45, .66, LAMP)
    # What the roof carries.
    for x, y, w, d, t in ((-45, 14, 5, 6, 3.4), (-44, 24, 7, 7, 2.6), (-46, 36, 4, 9, 4.2), (-37, 44, 6, 4, 2.4)):
        slab(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, h + 11, h + 13 + t, MACHINE, .06, 1, top=ROOF)
    dish(k, -44, 24, h + 15.4, .85, .9, .7)
    for x, y, t in ((-48, 48, 10), (-46.5, 47, 7), (-48, 12, 8)):
        mast_(k, x, y, h + 13, t, None)
    tube(k, [(-40, 9, h + 12.6), (-40, 46, h + 12.6)], .35, TRIM, 8)


PIT = (-46.0, -24.0, -37.6, -30.4)  # of the way down: cut out of the ground
DEEP, RISERS = 4.42, 26


def way_down(k, h):
    """The way down: two flights between leaning walls under a canopy, treads with a nose and a rough strip, rails on both sides and
    down the middle, a lit hall at the bottom; by it gratings over the plant below, and where it breathes."""
    x0, x1, y0, y1 = PIT
    n, run, rise = RISERS // 2, .31, DEEP / RISERS
    place = [x1 - .15 - run * i - (1.8 if i >= n else 0) for i in range(RISERS)]  # where each tread begins, going west
    with k.wall((0, 0), (1, 0)):
        for i, x in enumerate(place):
            z, l = h - rise * (i + 1), run + (1.8 if i == n - 1 else 0)
            if i == RISERS - 1:
                break
            o = [(x + .03, z - .30), (x + .03, z), (x - l - .012, z), (x - l - .025, z - .013), (x - l - .025, z - .035), (x - l, z - .045), (x - l, z - .30)]
            k.plate(o, -y1 + .001, -y0 - .001, STONE, STONE, [0, 0, 1, 1, 1, 0, 0])
            less(k, -1, -2, 6, 0)
    for i, x in enumerate(place[:-1]):
        z, l = h - rise * (i + 1), run + (1.8 if i == n - 1 else 0)
        chip(k, x - l + .015, x - l + .065, y0 + .12, y1 - .12, z - .01, z + .004, TRIM)
        if i % 2 == 0:
            glow(k, (x - l + .004, y0 + .5, z - .055), (x - l + .004, y1 - .5, z - .055), .008, FLOOD if i > 12 else WARM)
    # The first step is the edge of the ground itself: a sill.
    slab(k, x1 - .14, x1 + .10, y0, y1, h - .02, h + .008, TRIM, .006, 1)
    # Rails: at the walls, and down the middle on posts.
    f = [(x1 + .5, h), (place[0], h), (place[n - 1] - run, h - rise * n), (place[n], h - rise * n), (place[-1], h - DEEP), (place[-1] - .7, h - DEEP)]
    for y, s in ((y0 + .075, 1), (y1 - .075, -1)):
        tube(k, [(x, y, z + .93) for x, z in f], .024, TRIM, 8, .12)
        for a, b in zip(f[1:], f[2:]):
            glow(k, (a[0], y - s * .02, a[1] + .895), (b[0], y - s * .02, b[1] + .895), .010, FLOOD)
        for (xa, za), (xb, zb) in zip(f[1:], f[2:]):
            for t in (.15, .85):
                x, z = lerp(xa, xb, t), lerp(za, zb, t)
                tube(k, [(x, y, z + .91), (x, y, z + .85), (x, y - s * .09, z + .85)], .010, TRIM, 4)
    y = (y0 + y1) / 2
    tube(k, [(f[0][0], y, h)] + [(x, y, z + .95) for x, z in f] + [(f[-1][0], y, h - DEEP)], .026, STONE, 10, .14)
    tube(k, [(x, y, z + .52) for x, z in f], .014, TRIM, 6, .10)
    for (xa, za), (xb, zb) in zip(f[1:], f[2:]):
        for t in (.02, .5, .98) if abs(za - zb) > 1 else (.5,):
            x, z = lerp(xa, xb, t), lerp(za, zb, t)
            tube(k, [(x, y, z - .10), (x, y, z + .95)], .020, TRIM, 8)
    # The hall below: its lit end, a frame round it, ribs up the walls.
    sheet(k, (x0 + .10, y1 - .3, h - DEEP + .05), (0, -(y1 - y0 - .6), 0), (0, 0, 3.2), STALL, HALL + 1, (y1 - y0 - .6, 3.2))
    for y in (y0 + .16, lerp(y0, y1, .33), lerp(y0, y1, .67), y1 - .16):
        slab(k, x0, x0 + .28, y - .09, y + .09, h - DEEP - .02, h - .9, TRIM, .02, 1)
    slab(k, x0, x0 + .36, y0, y1, h - 1.12, h - .75, STONE, .03, 2, under=True)
    for x in (-43, -40, -37, -34.6, -29.3):
        for a, b in ((y0 - .02, y0 + .05), (y1 - .05, y1 + .02)):
            slab(k, x - .09, x + .09, a, b, h - DEEP if x < -31 else h - 2.5, h - .02, TRIM, .012, 1)
    # Its walls above the ground: thick, falling towards the mouth, clad outside, a rounded coping on them.
    top = lambda x: lerp(3.75, 1.02, (x + 47) / 24)
    for y, s in ((y0 - .22, -1), (y1 + .22, 1)):
        with k.wall((0, y), (1, y)):
            o = [(-47, h - .02), (-23, h - .02), (-23, h + top(-23)), (-47, h + top(-47))]
            piece(k, o, -.19, .19, STONE, .02, 1, .03, under=True)
        bar(k, (-47.1, y, h + top(-47.1) + .03), (-22.92, y, h + top(-22.92) + .03), .50, .08, STONE, .03, 3, True)
        a, b = ((-47, -23), (-23, -47))[s > 0]
        with k.wall((a, y + s * .19), (b, y + s * .19)):
            to = lambda x: abs(x - a)
            for i in range(6):
                u, v = lerp(-46.9, -23.1, i / 6) + .012, lerp(-46.9, -23.1, (i + 1) / 6) - .012
                o = [(to(u), h + .14), (to(v), h + .14), (to(v), h + top(v) - .10), (to(u), h + top(u) - .10)]
                o = o if s < 0 else [o[1], o[0], o[3], o[2]]
                piece(k, o, -.02, .03, PLATES, .010)
        glow(k, (-46.6, y - s * .21, h + top(-46.6) - .10), (-23.5, y - s * .21, h + top(-23.5) - .10), .02, FLOOD)
    slab(k, -47.7, -47.05, y0 - .75, y1 + .75, h - .02, h + 3.75, STONE, .04, 2)
    # The canopy, on six posts.
    slab(k, -48.1, -37.4, y0 - .95, y1 + .95, h + 3.86, h + 4.16, STONE, .06, 3, .15, under=True)
    slab(k, -47.7, -37.8, y0 - .6, y1 + .6, h + 4.15, h + 4.30, PLATES, .03, 1, .10, top=ROOF)
    for i in range(6):
        x = lerp(-47.2, -38.3, i / 5)
        slab(k, x - .06, x + .06, y0 - .6, y1 + .6, h + 3.70, h + 3.87, TRIM, .012, 1)
    for x in (-44.6, -41.6, -38.6):
        for y in (y0 - .22, y1 + .22):
            z = top(x) + .05
            tube(k, [(x, y, h + z), (x, y, h + 3.8)], .05, TRIM, 10)
            disc(k, x, y, h + z + .02, .11, .03, TRIM, 10)
    for i in range(3):
        grid(k, (-47 + 8.6 * i, -41 + 8.6 * i, -47.5, -44.5), h, (WARM, ICE, WARM)[i])
    grid(k, (-21.5, -19.7, -47, -22), h, ICE)
    for i in range(4):
        # Where the plant breathes: a chest, blades on two sides, a lid that sheds the rain.
        x = -45 + 6.6 * i
        slab(k, x - 1.16, x + 1.16, -25.5, -22.9, h - .02, h + .14, STONE, .02, 1, .05)
        slab(k, x - 1.05, x + 1.05, -25.35, -23.05, h + .1, h + 1.25, PLATES, .02, 1, .06)
        for a, b in (((x - .95, -25.35), (x + .95, -25.35)), ((x + .95, -23.05), (x - .95, -23.05))):
            with k.wall(a, b):
                louvres(k, 0, 1.9, h + .24, h + 1.14, 0, STONE, TRIM, .14, .055, TRIM)
        slab(k, x - 1.22, x + 1.22, -25.55, -22.85, h + 1.25, h + 1.36, STONE, .035, 2, .08, under=True)


def grid(k, q, z, which):
    """Gratings in their frames, one lift-out piece after the other, light under them."""
    x0, x1, y0, y1 = q
    v = x1 - x0 > y1 - y0
    sheet(k, (x0 + .1, y0 + .1, z + .010), (x1 - x0 - .2, 0, 0), (0, y1 - y0 - .2, 0), TUBE, which, (1, 1))
    frame(k, rect(*q), .10, z - .02, z + .042, STONE, .012)
    (a0, a1), (b0, b1) = ((x0 + .1, x1 - .1), (y0 + .1, y1 - .1)) if v else ((y0 + .1, y1 - .1), (x0 + .1, x1 - .1))
    n = round((a1 - a0) / 1.45)
    for i in range(n):
        u0, u1 = lerp(a0, a1, i / n) + .006, lerp(a0, a1, (i + 1) / n) - .006
        with one_bar(k, v):
            for a, b in ((u0, u0 + .035), (u1 - .035, u1)):
                chip(k, a, b, b0, b1, z, z + .036, TRIM)
            m = 8
            for j in range(m):
                t = lerp(u0 + .035, u1 - .035, (j + .5) / m)
                k.box(t - .042, t + .042, b0, b1, z, z + .034, TRIM)
                less(k, 0, 2, 4)


def one_bar(k, along_x):
    """The frame in which what is said along x lies along y, if it is to."""
    return k.frame(Matrix.Identity(4) if along_x else Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ Matrix.Scale(-1, 4, (0, 1, 0)))


def rows(k, h):
    """Four thick plates laid one on the other like a stair to sit on: slats where one sits, half steps to climb by, lights under
    their noses; three blades stand at the back, a light down each."""
    q = (6.0, 47.0, -48.5, -21.0)
    for i in range(4):
        a = (q[0] + 2.6 * i, q[1] - .9 * i, q[2], q[3] - 4.3 * i)
        z0, z1 = h + .46 * i, h + .46 * (i + 1)
        c = [(a[0], a[2]), (a[1], a[2]), (a[1], a[3]), (a[0] + 3.0, a[3]), (a[0], a[3] - 3.0)]
        hull(k, [at_z(grown(c, -.14), z0 - .02), at_z(grown(c, -.14), z0 + .17)], TRIM)
        less(k, -1, -2)
        piece(k, c, z0 + .15, z1, STONE, .03, 3, .10, under=True)
        p = [(*v, z0 + .13) for v in grown(c, -.09)]
        line(k, [p[2], p[3], p[4], p[0]], .018, (WARM, ICE)[i % 2])
        # (The joints of its front.)
        for x in range(12, 47, 6):
            if a[0] + 3.4 < x < a[1] - .5:
                chip(k, x - .006, x + .006, a[3] - .02, a[3] + .004, z0 + .19, z1 - .035, TRIM)
        for x in (11.4, 20.4, 29.6, 40.6):
            if a[0] + 3 < x - 1.7 and x + 1.7 < a[1]:
                for e in (-1.25, 1.25):
                    chip(k, x + e - .03, x + e + .03, a[3] - 1.12, a[3] - .48, z1 - .01, z1 + .03, TRIM)
                for j in range(4):
                    slab(k, x - 1.6, x + 1.6, a[3] - 1.12 + .165 * j, a[3] - .97 + .165 * j, z1 + .028, z1 + .066, HULL if x == 20.4 and i == 1 else TRIM, .010)
        for x in (15.9, 25.0, 35.1):
            if a[0] + 3 < x - .8:
                slab(k, x - .8, x + .8, a[3] - .02, a[3] + .34, z0 - .01, z0 + .23, STONE, .02, 1, .03)
                chip(k, x - .7, x + .7, a[3] + .25, a[3] + .30, z0 + .2, z0 + .234, TRIM)
    top = h + 1.84
    for i, (x, t) in enumerate(((20, 12.5), (28.5, 15.6), (37, 10))):
        cuts = [z for z in (2.6, 5.2, 7.8, 10.4) if z < t - 3.2]
        blade(k, x, .55, (-46.6, -40.4), ((-46.0, t), (-42.6, t - 2.2)), top, cuts, (STONE, PIERS, STONE)[i], .5)
        glow(k, (x, -40.36, top + .6), (x, -42.52, top + t - 2.4), .06, FLOOD)
    for x in (8.4, 45.4):
        slab(k, x - 1.2, x + 1.2, -19.6, -18.6, h - .02, h + 1.0, STONE, .03, 3, .08)
        slab(k, x - 1.26, x + 1.26, -19.66, -18.54, h - .02, h + .05, TRIM, .01, 1, .08)
        glow(k, (x - 1.1, -18.58, h + .10), (x + 1.1, -18.58, h + .10), .02, WARM)


def things(k, h, r):
    """What stands about, along the walks: benches, posts with a light in them, low walls, cupboards, two work lights, boards; people."""
    for x, y, t in ((8, 4.6, 0), (15, 4.6, 0), (30, 4.6, 0), (45, 4.6, 0), (1.4, 12, PI / 2), (1.4, 22, PI / 2), (1.4, 38, PI / 2), (-1.4, -27, -PI / 2), (-1.4, -36, -PI / 2), (-19, -20, 0), (-30, -19.2, PI), (-40, -19.2, PI), (14, -18.2, PI), (30, -18.2, PI)):
        bench(k, x, y, h, t, STONE, TRIM, TRIM, WARM)
    for i in range(7):
        for x, y in ((-1.7, 6.5 + 6.4 * i), (-18.2, -23 - 4 * i)):
            if -50 < y < 50:
                bollard(k, x, y, h, (ICE, WARM)[i % 2], TRIM, STONE)
        x = 6.5 + 6.9 * i
        bollard(k, x, 1.6 if abs(x - 19.25) > 1.2 and abs(x - 38.5) > 1.2 else 2.6, h, ICE, TRIM, STONE)
    for x0, x1, y in ((3.6, 7.6, 46.2), (47.4, 50.2, 20.0), (47.4, 50.2, 34.0)):
        # Low walls that rise towards one end.
        with k.wall((0, y + .4), (1, y + .4)):
            piece(k, [(x0, h - .02), (x1, h - .02), (x1, h + 1.46), (x0, h + .70)], -.38, .38, STONE, .03, 2, .05, under=True)
            sheet(k, (x0 + .3, h + .20, .385), (x1 - x0 - .6, 0, 0), (0, .10, 0), TUBE, WARM, (1, 1))
            frame(k, rect(x0 + .26, x1 - .26, h + .17, h + .33), .025, .36, .40, TRIM, .005, 1)
    for x, y, t in ((-19.2, -47.8, .3), (47.6, -18.4, 2.4)):
        # A work light: a round mast, its door, its flange; four heads on a yoke.
        slab(k, x - .45, x + .45, y - .45, y + .45, h - .02, h + .35, STONE, .03, 2, .08)
        disc(k, x, y, h + .35, .31, .03, TRIM, 14)
        bolts(k, [(x + .25 * math.cos(PI * i / 2), y + .25 * math.sin(PI * i / 2)) for i in range(4)], h + .38, .024, .05)
        k.lathe([(.17, h + .36), (.10, h + 10.3), (.06, h + 10.4)], 12, TRIM, (x, y))
        less(k, -2)
        with k.at(x, y, h, t):
            tube(k, [(-1.7, 0, 10.35), (1.7, 0, 10.35)], .06, STONE, 8, ends=True)
            with k.wall((-.09, -.165), (.09, -.165)):
                hatch(k, -.02, .20, .85, 1.35, -.01, STONE, TRIM)
            for i in range(4):
                u = -1.55 + .8 * i
                slab(k, u - .05, u + .71, -.20, .16, 10.24, 11.06, TRIM, .03, 1)
                for j in range(4):
                    chip(k, u + .08 + .15 * j, u + .10 + .15 * j, .1, .26, 10.32, 10.98, TRIM)
                sheet(k, (u, -.21, 10.28), (.66, 0, 0), (0, -.05, .7), TUBE, FLOOD, (1, 1))
    for x, y in ((-18.9, 3.4), (2.6, -17.2), (4.4, 48.6), (-22, -21.2)):
        slab(k, x - .60, x + .60, y - .40, y + .40, h - .02, h + .10, STONE, .015, 1, .03)
        slab(k, x - .55, x + .55, y - .34, y + .34, h + .08, h + 1.46, PLATES, .02, 1, .04)
        slab(k, x - .60, x + .60, y - .41, y + .38, h + 1.45, h + 1.52, STONE, .02, 1, .04, under=True)
        with k.wall((x - .55, y - .34), (x + .55, y - .34)):
            hatch(k, .05, .54, h + .16, h + 1.40, 0, STONE, TRIM)
            hatch(k, .56, 1.05, h + .16, h + 1.40, 0, STONE, TRIM, None, False)
            k.box(.86, .90, h + 1.20, h + 1.24, .01, .03, TRIM)
            lit(k, GREEN if x < 0 else AMBER)
    for x, y, t, w in ((-1.9, -18.2, .3, 4), (-18.3, 5.0, -.4, 4)):
        # A board that tells the way, in nobody's writing.
        with k.at(x, y, h, t):
            slab(k, -.62, .62, -.24, .24, -.02, .03, TRIM, .010)
            bolts(k, [(a, b) for a in (-.52, .52) for b in (-.17, .17)], .03, .020, .018)
            slab(k, -.5, .5, -.08, .08, .02, 2.7, TRIM, .025, 3, .04)
            with k.wall((-.5, -.08), (.5, -.08)):
                frame(k, rect(.06, .94, .84, 2.56), .035, -.01, .022, STONE, .006, 1, .03)
            sheet(k, (-.4, -.092, .9), (.8, 0, 0), (0, 0, 1.6), SHEET, w + 8, (1, 3))
    # Who walks here: along the two ways, by twos sometimes, a few who sit down or wait.
    crowd = [(-7.5, 9, 1.6), (-9.8, -24, 1.5), (-13.0, -37, -1.6), (34, -5.0, 3.1), (21, -9.0, .1), (20.6, -9.8, .05), (-19.9, -34.9, 3.1)]
    walkers(k, crowd, h, r, ((TRIM, HULL, STONE, TRIM, HULL), (TRIM, TRIM, STONE), STONE, (TRIM, TRIM, MACHINE)))


def plaza(k, p, s):
    """The square: dark stone and great plates of steel, level with the deck; two broad walks free across it. In one corner two
    slabs that lean together over black water, in the next a low plated house with a lit hall, a stair that leads down, a
    tribune of thick plates with three blades; round it all a wall one can lean on."""
    if not k.near:
        return square_afar(k, p, s)
    h, r, e = 90.0, random.Random(s + 3), 52.0
    o = rect(-49, 49, -49, 49)
    shaft(k, lambda _: o, (0, h - 7), random.Random(s + 5), 90, (6, 16), 1.0, .2, .14, PIERS, (None, STONE, PLATES), over=.6, low=10)
    with k.heap("body"):
        k.loft([(rect(-49.4, 49.4, -49.4, 49.4), h - 7.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 3.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 1.5), (rect(-51.97, 51.97, -51.97, 51.97), h - 1.4), (rect(-51.97, 51.97, -51.97, 51.97), h - .04), (rect(-51.95, 51.95, -51.95, 51.95), h - .012), (rect(-51.93, 51.93, -51.93, 51.93), h)], [TRIM, PLATES, TRIM, STONE, STONE, STONE], DECK, TRIM, (0, 0, 0, 0, 2, 2))
    with k.heap("cut"):
        k.box(*PIT, h - DEEP, h + 1, PLATES, STONE)
    k.cap = 107
    gates = (-9.6, -4.0, 9.6, 12.0)
    ways = [(rect(-51.5, 51.5, -11.6, -3.4), STONE), (rect(-14.0, -5.4, -51.5, 51.5), STONE)]
    bands_ = [(rect(-51.5, 51.5, y, y + .5), TRIM) for y in (-15.4, -12.1, -3.4, .2)] + [(rect(x, x + .5, -51.5, 51.5), TRIM) for x in (-17.6, -14.5, -5.4, -2.4)]
    threads = [(rect(-51.5, 51.5, y, y + .09), LAMP) for y in (-11.9, -3.2)] + [(rect(x, x + .09, -51.5, 51.5), LAMP) for x in (-14.3, -5.2)]
    plates_ = [(rect(-1.6, 7.0, 5, 50), PLATES), (rect(-51, -18.4, -20.6, -16.2), PLATES), (rect(0, 50, -20.2, -16.2), PLATES), (rect(4, 50, 2, 9.4), STONE), (rect(-50, -19, 2.2, 6.0), STONE)]
    seams = [(rect(x, x + .18, -51, -16), TRIM) for x in (4.6, 48.2)] + [(rect(-51, 51, y, y + .18), TRIM) for y in (-28, 47)]
    k.inlay(h, DECK, plates_ + seams + ways + bands_ + threads)
    with laid(k), fine(k):
        for j, (a, b) in enumerate(sides((-49, 49, -49, 49))):
            # Its flanks: bays, a storey alight, the lip lit from under.
            l = math.dist(a, b)
            for f, w, z, t in ((.1 + .06 * j, 16, h - 24, 7), (.56 - .05 * j, 22, h - 33, 5)):
                bay(k, tuple(Vector(a).lerp(Vector(b), f)), tuple(Vector(a).lerp(Vector(b), f + w / l)), z, t, r, j, 1.3)
            line(k, [(*Vector(a).lerp(Vector(b), f) * 1.012, h - 7.5) for f in (.02, .98)], .10, (ICE, WARM)[j % 2])
        monument(k, h)
        house(k, h)
        way_down(k, h)
        rows(k, h)
        rim(k, h, e, gates)
        things(k, h, r)
