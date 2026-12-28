"""Style "utopie": what gives each quarter its face. The port, its fields of pads and its halls; the refinery, all in
rounds; the old town, from before the shells, houses of ochre and lime heaped on two hills; the market under its
cloths; the great garden; then the watch over the port, the power plant, the bundle of stacks, the bell tower, the
mountain of homes, the seat of power, the arena. The words are those of recettes_utopie.py."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, grown, lerp, oval, rect, ring
from mathutils import Matrix, Vector
from recettes_neon import board, cable, laid, less, stand
from recettes_utopie import (AMBER, COLD, CORE, CYAN, FLAME, GREEN, LEAVES, PAD, WARM, WHOLE, aerials, arc_bed, bed, blade, blob, carpet, claw, coarse, crane, cut, field, gorge, halo,
                             hoop_of, inside, kerb, leaf, life, lit, machine, mouth, oak, only, pad, pavilion, pool, sheds, slab, someone, spike, steps_up, street, taken, trail, tree, tube,
                             vault, walkway, wing)
from recettes_utopie_blocs import cargo

E, F = 51.2, 53.0  # half of a block at its street, at its shoulders


# ---- Words ----

def sheet(k, v, f):
    """Faces as they are said, open: nobody turns them round. f: (corners, matter)."""
    f = [(c, m, 0, None) for c, m in f]
    k.put(v, f)
    k.heaps[k.into][-1].f = list(f)


def ribbon(k, way, w, z, mat, code=None):
    """A strip on a level (or on what `z` says of a place), along a way: a path, a line of paint."""
    n, v, at = len(way), [], z if callable(z) else lambda x, y: z
    for i, (x, y) in enumerate(way):
        a, b = way[max(i - 1, 0)], way[min(i + 1, n - 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = (a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2
        v += [(x - nx, y - ny, at(x - nx, y - ny)), (x + nx, y + ny, at(x + nx, y + ny))]
    sheet(k, v, [((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1), mat) for i in range(n - 1)])
    if code is not None:
        lit(k, code)


def lens(l, w, h, n=8):
    """The sections of a hull along x: (outline across, how far along)."""
    out = []
    for t, a, lo, hi in ((0, .52, .22, .74), (.10, .80, .06, .92), (.34, 1, 0, 1), (.62, .94, .02, .98), (.84, .62, .12, .74), (1, .16, .30, .44)):
        b, z0, z1 = w / 2 * a, h * lo, h * hi
        m0, m1 = lerp(z0, z1, .38), lerp(z0, z1, .60)
        out.append(([(-b * .62, z0), (b * .62, z0), (b, m0), (b, m1), (b * .60, z1), (-b * .60, z1), (-b, m1), (-b, m0)], l * (t - .5)))
    return out


def craft(k, x, y, z, l, w, turn, kind=0):
    """A working craft on its legs: a broad flat hull, a strip of paint, its glass in front, its fires cold at the tail;
    kind 1: two drums along its flanks; 2: a small one."""
    h, up = w * (.40 if kind != 2 else .52), 1.5 if kind != 2 else .7
    with k.at(x, y, z + up, turn):
        way = lens(l, w * (.62 if kind == 1 else 1), h)
        if k.far:
            way = [way[0], way[2], way[5]]
            way = [([o[i] for i in (0, 1, 3, 4, 5, 6)], e) for o, e in way]
        elif not k.near:
            way = [way[0], way[2], way[4], way[5]]
        with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            k.loft(way, SHELL, TRIM, TRIM, (0,), None, {0: TRIM, 1: PLATES, 7: PLATES, 2: HULL, 6: HULL} if not k.far else None)
        if k.far:
            return
        if kind == 1:
            for s in (-1, 1):
                k.pipe([(-l * .46, s * w * .40, h * .46), (-l * .30, s * w * .40, h * .50), (l * .16, s * w * .40, h * .50), (l * .30, s * w * .40, h * .44)], h * .30, k.by(8, 4, 3), PLATES)
                k.box(-l * .24, -l * .02, s * w * .30 - w * .08, s * w * .30 + w * .08, h * .40, h * .60, STONE)
        if not k.near:
            return
        # Its glass, its hatches, its fires, its legs.
        k.put([(l * .20, -w * .16, h * .97), (l * .20, w * .16, h * .97), (l * .37, w * .12, h * .66), (l * .37, -w * .12, h * .66), (l * .20, -w * .14, h * 1.10), (l * .20, w * .14, h * 1.10), (l * .30, w * .10, h * 1.02), (l * .30, -w * .10, h * 1.02)],
              [((0, 1, 5, 4), SHELL, 0, None), ((1, 2, 6, 5), TRIM, 0, None), ((2, 3, 7, 6), TRIM, 0, None), ((3, 0, 4, 7), TRIM, 0, None), ((4, 5, 6, 7), SHELL, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])
        for i in range(3):
            k.box(-l * (.34 - .16 * i), -l * (.24 - .16 * i), -w * .13, w * .13, h * .9, h * (1.03 + .02 * (i % 2)), (PLATES, MACHINE, PLATES)[i])
            less(k, 0)
        for s in (-1, 0, 1) if kind != 2 else (0,):
            board(k, (-l * .5 - .05, s * w * .15 + w * .055, h * .34), (0, -w * .11, 0), (0, 0, h * .28), 4, 8 + 3, (2, 2), .3)
            less(k, 1)
        for a, b in ((-.30, -.3), (-.30, .3), (.24, -.18), (.24, .18)):
            k.bar((l * a, w * b * .8, h * .12), (l * a, w * b, -up + .1), .35, .35, TRIM)
            k.box(l * a - .6, l * a + .6, w * b - .5, w * b + .5, -up - .02, -up + .22, STONE)
            less(k, 0)


def deck(k, x, y, z, r, n, which, foot, turn=0.0, legs=6, glow=CYAN, paint=HULL, inner=PIERS):
    """A deck of the port, round or cut: its rings painted, its edge lit, a storey of workshops under it, stays."""
    n = n if n <= 8 else k.by(n, 12, 8)
    o = ring(x, y, r, n, turn)
    taken(k, x - r, x + r, y - r, y + r, z)
    if k.far:
        k.loft([(ring(x, y, r * .9, n, turn), foot - .3), (o, z)], inner, TRIM, TRIM)
        less(k, -2)
        return carpet(k, grown(o, -.3), z, PAD + which, True, .2)
    k.loft([(ring(x, y, r - 3.6, n, turn), z - 3.2), (ring(x, y, r + .5, n, turn), z - 1.5), (ring(x, y, r + .5, n, turn), z), (o, z + .02)], [TRIM, paint, STONE], ROOF, TRIM, (1 if n > 8 else 0,))
    x0, y0 = x - r, y - r
    s = k.heaps[k.into][-1]
    lit(k, PAD + which, -1)
    c, _, _, uv = s.f[-1]
    s.f[-1] = (c, ENGINE, 1, [(1000 * (51 + 12 + which) + WHOLE * (u - x0) / (2 * r), WHOLE * (w - y0) / (2 * r)) for u, w in o])
    if z - 3 > foot + 1.5:
        k.loft([(ring(x, y, r * .60, n, turn), foot - .1), (ring(x, y, r * .60, n, turn), z - 3.1)], inner, TRIM, TRIM)
        less(k, -1, -2)
        for i in range(k.by(legs, legs // 2, 0)):
            a = turn + TAU * i / k.by(legs, legs // 2, 1)
            u, v = math.cos(a), math.sin(a)
            k.bar((x + (r * .74) * u, y + (r * .74) * v, foot - .1), (x + (r - 1.4) * u, y + (r - 1.4) * v, z - 2.2), 1.1, 1.5, STONE)
            less(k, 0, 1)
    halo(k, r + .4, z - 1.7, n, k.by(.14, .2, .3), glow, (x, y)) if turn == 0 else None
    if k.near:
        m = max(12, int(TAU * r / 6))
        for i in range(m):
            # (On the sides of a cut deck, not on the round about it.)
            j = n * i / m
            a, b = o[int(j) % n], o[(int(j) + 1) % n]
            u, v = lerp(a[0], b[0], j % 1), lerp(a[1], b[1], j % 1)
            k.box(u - .2, u + .2, v - .2, v + .2, z - .02, z + .3, LAMP)
            less(k, 0)


def hoist(k, x, y, z0, z1, r=2.6, line=CYAN):
    """A lift between decks: a slim round tower, glass up its front, a cap."""
    taken(k, x - r, x + r, y - r, y + r, z0)
    n = k.by(10, 6, 4)
    k.lathe([(r * 1.1, z0 - .1), (r, z0 + 2), (r, z1), (r * 1.25, z1 + .8), (r * 1.25, z1 + 3.4), (r * .8, z1 + 4.2)] if k.near else [(r, z0 - .1), (r, z1 + 4)], n, [STONE, BANDS, STONE, BANDS, SHELL] if k.near else [BANDS], (x, y), top=SHELL)
    less(k, -2)
    if not k.far:
        tube(k, (x + r + .15, y, z0 + 1), (x + r + .15, y, z1), k.by(.12, .2, .3), line)


def fuel(k, x, y, z, r, n=2):
    """Where they drink: squat drums in a tray, a post with its arm and its hose."""
    taken(k, x - 3, x + 3, y - 2.5, y + 2.5, z)
    stand(k, x - 3.2, x + 3.2, y - 2.2, y + 2.2, z, z + .4, STONE)
    for i in range(k.by(n, 1, 0)):
        k.lathe([(1.2, z + .3), (1.2, z + 2.4), (.7, z + 2.9)], k.by(8, 5, 4), [HULL if i else SHELL, TRIM], (x - 1.8 + 2.6 * i, y))
        less(k, -2)
    if k.near:
        k.box(x + 2.4, x + 2.8, y - .2, y + .2, z + .3, z + 4.2, TRIM)
        k.bar((x + 2.6, y, z + 4), (x + 2.6 + 3.4, y + 1.2, z + 3.3), .25, .3, HULL)
        k.box(x + 2.3, x + 2.9, y - .3, y + .3, z + 4.2, z + 4.5, LAMP)
        less(k, 0)


def pit(k, x0, x1, y0, y1, z, deep, wall=BANDS):
    """A trench of the service, cut in the mass, its floor and what lies on it; ways over it."""
    with k.heap("cut"):
        k.box(x0, x1, y0, y1, z - deep, z + 1, wall, wall)
    taken(k, x0, x1, y0, y1, z)


def lights(k, x, y, z, h, turn, n=4):
    """A mast with a rack of lamps, turned on what is below."""
    if k.far:
        return spike(k, x, y, z, .6, h, None)
    with k.at(x, y, z, turn):
        k.loft([(rect(-.5, .5, -.5, .5), -.1), (rect(-.22, .22, -.22, .22), h)], TRIM)
        less(k, -2)
        if k.near:
            k.box(-.2, .3, -2.4, 2.4, h - .1, h + 1.7, TRIM)
            for i in range(n):
                k.box(.3, .5, -2.2 + 4.5 * i / n, -2.2 + 4.5 * i / n + .85, h + .2, h + 1.4, LAMP)
                only(k, 3)


def port1(k, p, s):
    """A field of the port: four decks, none of a size, of a shape or of a height, lit all round; between them trenches
    of the service, lifts, drums of fuel; two hulls that wait."""
    r, t, z = random.Random(s * 7 + 501), 70.0, 28
    o = cut(-E, E, -E, E, 8, 15, 6, 12)
    gorge(k, o, z, t, 1, body=True)
    if not k.far:
        pit(k, -10, 7, 9, 44, z, 9)
        pit(k, 6, 44, -8, 1.5, z, 7, PIERS)
    with laid(k):
        street(k, o, 2, 22, r, 4, (AMBER, CYAN))
        deck(k, -25, -23.5, 40, 27.0, 28, 0, z, 0, 8, CYAN)
        deck(k, 30, 29, 45.5, 21.4, 8, 1, z, PI / 8, 8, AMBER, STONE)
        deck(k, 32, -32, 35, 18.6, 6, 2, z, .2, 6, AMBER)
        deck(k, -32, 32, 31.4, 18.8, 8, 3, z, PI / 8 + .1, 4, CYAN, STONE)
        craft(k, -27, -22, 40, 34, 19, .7, 0)
        craft(k, -33, 33, 31.4, 19, 13, 2.2, 1) if not k.far else None
        for x, y, h, a in ((-50, 7, 19, -.6), (49.5, 3, 25, 2.6), (6, -49.5, 17, 2.4), (-9, 49.5, 24, -2.6)):
            lights(k, x, y, z, h, a)
        if k.far:
            k.box(-5, 3, -2, 5, z - .1, 52, BANDS, SHELL)
            return less(k, 0)
        craft(k, 35, -30, 35, 11, 6.6, -.5, 2)
        hoist(k, 1.5, 4.5, z, 47, 2.9, CYAN)
        hoist(k, 11, 7.5 + 1, z, 47, 2.3, AMBER) if k.near else None
        # From deck to deck.
        walkway(k, (3.8, 6), (12.6, 21), 45.4, 3.2, AMBER)
        walkway(k, (-.8, 2.5), (-6, -5), 40, 3.4, CYAN)
        walkway(k, (-14, 26), (11, 26), z + 1.6, 3.4, WARM)
        walkway(k, (22, -14), (22, 9), z + 1.2, 3.0, WARM)
        for i in range(k.by(3, 1, 0)):
            fuel(k, (48, -3.5, 47)[i], (4.6, -46, -12.5)[i], z, r)
        if not k.near:
            return
        # What lies in the trenches: mains, carts, lamps, a floor.
        sheet(k, [(-9.8, 9.2, z - 8.9), (6.8, 9.2, z - 8.9), (6.8, 43.8, z - 8.9), (-9.8, 43.8, z - 8.9)], [((0, 1, 2, 3), DECK)])
        sheet(k, [(6.2, -7.8, z - 6.9), (43.8, -7.8, z - 6.9), (43.8, 1.3, z - 6.9), (6.2, 1.3, z - 6.9)], [((0, 1, 2, 3), DECK)])
        for i in range(4):
            k.pipe([(-9 + 1.5 * i, 9.5, z - 7.6), (-9 + 1.5 * i, 43.5, z - 7.6)], .5, 6, (HULL, SHELL, TRIM, SHELL)[i])
            less(k, -1, -2)
            k.pipe([(6.5, -7 + 1.1 * i, z - 5.9), (43.5, -7 + 1.1 * i, z - 5.9)], .4, 5, (SHELL, HULL, SHELL, TRIM)[i])
            less(k, -1, -2)
        for i in range(5):
            stand(k, .6, 4.2, 12 + 6.2 * i, 14.6 + 6.2 * i, z - 8.8, z - 7 + .5 * (i % 2), (HULL, PLATES, STONE, MACHINE, SHELL)[i])
            k.box(-10, 7, 11 + 6.6 * i, 11.6 + 6.6 * i, z - .9, z - .3, STONE)
            stand(k, 10 + 7 * i, 13.6 + 7 * i, -2.4, .2, z - 6.8, z - 5.2, (PLATES, HULL, SHELL, STONE, HULL)[i])
        for x0, x1, y0, y1 in ((-10.4, 7.4, 8.6, 9), (-10.4, 7.4, 44, 44.4), (-10.4, -10, 9, 44), (7, 7.4, 9, 44), (5.6, 44.4, -8.4, -8), (5.6, 44.4, 1.5, 1.9)):
            stand(k, x0, x1, y0, y1, z, z + 1.0, PLATES)
        # Lines of paint on the apron, carts, boxes, people.
        for way in ([(-52, 5), (-10, 5), (-2, -4), (4, -14), (4, -52)], [(8, 6), (30, 5.5), (52, 6)], [(-11.8, 10), (-11.8, 52)]):
            ribbon(k, way, .5, z + .1, HULL)
        for i in range(9):
            x, y = ((-46, 9), (-38, 9.5), (9, -48), (14, -50), (-2, -38), (0, -44), (46, 9), (-4, 48), (3, 49))[i]
            stand(k, x - 1.6, x + 1.6, y - 1.1, y + 1.1, z, z + r.uniform(1.2, 2.6), r.choice((HULL, PLATES, SHELL, MACHINE)))
        life(k, o, z, r, 30)
        for i in range(14):
            a = r.uniform(0, TAU)
            someone(k, -25 + 23 * math.cos(a), -23.5 + 23 * math.sin(a), 40, a, r)
        machine(k, -46, 11, z, 1.6, r)
        for a, b in (((-51.4, -34), (-51.4, 30)), ((-30, -51.4), (20, -51.4)), ((51.4, -20), (51.4, 40))):
            with k.wall(*((a, b) if b[1] < a[1] or a[1] == b[1] or a[0] > 0 else (b, a))):
                l = math.dist(a, b)
                for i in range(3):
                    mouth(k, l * (i + .2) / 3, l * (i + .75) / 3, 12, 20, r, 1.3, .2, 2 * i + 1)


def portal(k, x0, x1, y, z, h, r, w=3.4):
    """A beam that runs on two rails over a yard: its legs, its carriage, what hangs from it."""
    m = HULL
    if k.far:
        return k.box(x0 - 2, x1 + 2, y - w / 2, y + w / 2, z + h, z + h + 3, m)
    for x in (x0, x1):
        for e in (-1, 1):
            k.bar((x, y + e * (w / 2 + 2.2), z), (x, y + e * w / 2, z + h), .9, .9, STONE)
            less(k, 0, 1)
        if k.near:
            k.box(x - .7, x + .7, y - w / 2 - 3.2, y + w / 2 + 3.2, z + .1, z + 1.1, HULL)
    for e in (-1, 1):
        k.box(x0 - 2, x1 + 2, y + e * w / 2 - .5, y + e * w / 2 + .5, z + h, z + h + 2.0, m)
    if k.near:
        for i in range(6):
            x = lerp(x0, x1, (i + .5) / 6)
            k.box(x - .2, x + .2, y - w / 2, y + w / 2, z + h + .5, z + h + 1.2, TRIM)
        c = lerp(x0, x1, r.uniform(.3, .7))
        k.box(c - 1.8, c + 1.8, y - w / 2 - .7, y + w / 2 + .7, z + h + 1.9, z + h + 3.8, PLATES)
        k.box(c - 1.2, c + 1.2, y - 1, y + 1, z + h - 2.0, z + h + .1, SHELL)
        for e in (-1, 1):
            k.box(c + e * 2 - .07, c + e * 2 + .07, y - .07, y + .07, z + h - 9, z + h + 2, TRIM)
            less(k, 0, 1)
        k.box(c - 3, c + 3, y - 1.25, y + 1.25, z + h - 11.6, z + h - 9, HULL)


def teeth(k, q, z, h, n, glow):
    """`sheds`, its sheets of light a hand before what bears them: broad ones would flicker."""
    since = len(k.heaps[k.into])
    sheds(k, q, z, h, n, glow)
    for o in k.heaps[k.into][since:]:
        if o.f[0][1] == ENGINE:
            o.v = [v - Vector((0, .12, 0)) for v in o.v]


def port2(k, p, s):
    """The halls: a long one in three bays, none as high as the next, its doors as big as houses; across the yard
    another under teeth of light; rails, boxes in heaps, beams that run over them."""
    r, t, z = random.Random(s * 11 + 502), 80.0, 24
    o = cut(-E, E, -E, E, 5, 10, 5, 5)
    gorge(k, o, z, t, 3, body=True)
    bays = [(-52, -19, 41, 13), (-18.4, 11, 35, 11.5), (11.6, 52, 45, 15)]
    west = (-52, -15)
    with laid(k):
        street(k, o, 2, 18, r, 4, (AMBER, WARM))
        cx, w = (west[0] + west[1]) / 2, west[1] - west[0]
        for i, (y0, y1, spring, up) in enumerate(bays):
            # A bay: walls of ribs, a shell on them, bows of composite over it, a strip of glass along its back.
            with k.at(cx, 0, 0, PI / 2):
                k.barrel(y0, y1, w, z - .1, spring, up, PIERS, SHELL, STONE, k.by(12, 6, 4))
                m = k.by(6, 2, 0)
                for j in range(m):
                    u, q = lerp(y0 + .8, y1 - .8, j / max(1, m - 1)), k.by(10, 4, 1)
                    k.beam([(u, (w / 2 + .3) * math.cos(PI * e / q), spring + (up + .3) * math.sin(PI * e / q)) for e in range(q + 1)], 1.3, 1.1, HULL if j == 0 else STONE, (1, 0, 0))
                if not k.far:
                    k.box(y0 + 3, y1 - 3, -2.2, 2.2, spring + up - 1, spring + up + 1.3, BANDS, SHELL)
                    less(k, 0)
                if k.near:
                    for j in range(4):
                        u = lerp(y0 + 5, y1 - 5, (j + .5) / 4)
                        for e in (.30, .70):
                            k.lathe([(1.3, spring + up * math.sin(PI * e) - .3), (1.3, spring + up * math.sin(PI * e) + 1.3), (1.7, spring + up * math.sin(PI * e) + 1.6), (.4, spring + up * math.sin(PI * e) + 2.2)], 7, [STONE, TRIM, TRIM], (u, w / 2 * math.cos(PI * e)))
                            less(k, -2)
        taken(k, -52, -15, -52, 52, z)
        # Its doors: at the ends, and on the yard.
        for (a, b), y0, y1 in (((-51, -51.9 - .2), (-16, -51.9 - .2)), z + .8, 43), (((-16, 52.2), (-51, 52.2)), z + .8, 48):
            with k.wall(a, b):
                mouth(k, 4, 31, y0, y1, r, 1.0, .75, 3)
        with k.wall((west[1] + .1, -52), (west[1] + .1, 52)):
            for i in range(k.by(5, 5, 2)):
                x = (3, 18.5, 39, 66, 84.5)[i] if not k.far else (6, 68)[i]
                mouth(k, x, x + (11, 11, 16, 13.5, 13.5)[i], z + .8, (37, 37, 32.5, 41, 41)[i], r, 1.1, 3.4, (1, 5, 2, 3, 1)[i])
        # Across the yard: the sorting hall, low, its roof in teeth; the house of those who count.
        east = rect(21, 52, -52, 6)
        k.loft([(grown(east, -.6), z - .1), (grown(east, -.6), 38), (east, 39), (east, 42)] if not k.far else [(east, z - .1), (east, 42)], [PIERS, STONE, PLATES], ROOF, TRIM)
        less(k, -2)
        teeth(k, (21.6, 51.4, -51.4, 5.4), 42, 5.4, 9, 2)
        with k.wall((20.9, 6), (20.9, -52)):
            for i in range(k.by(4, 4, 0)):
                mouth(k, 3 + 14.2 * i, 13 + 14.2 * i, z + .8, 35, r, 1.1, 3.4, (5, 1, 1, 3)[i])
        house = cut(24, 52, 14, 52, 7, 0, 5, 0)
        wing(k, house, z - .1, 56, 3, r=r, trails=(0, 3))
        bed(k, cut(27, 49, 18, 35, 5), 56, r, .9, 10, 5, (2.0, 3.0), afar=2)
        pad(k, 40, 43.5, 60, 7.4, 1, 3.9)
        # The yard: boxes, rails, beams.
        portal(k, -12, 18, -27, z, 21, r)
        portal(k, -12, 18, 27, z, 25, r, 4.2)
        if k.far:
            crane(k, 47, 10, z, 38, 24, 2.7, r)
            k.box(-8, 12, -46, -8, z - .1, z + 7, HULL, HULL)
            return k.box(-6, 14, 6, 44, z - .1, z + 6, PLATES, STONE)
        cargo(k, -7.8, -50, z, r, 3, 5, 4)
        cargo(k, -7.8, -21, z, r, 3, 6, 3)
        cargo(k, -7.8, 3, z, r, 3, 4, 2)
        cargo(k, -7.8, 32, z, r, 3, 7, 4)
        crane(k, 47, 10, z, 38, 24, 2.7, r)
        aerials(k, 26, 49, 56, 5.5, r)
        if not k.near:
            return
        for x in (-12, 18):
            for e in (-.6, .6):
                stand(k, x + e - .12, x + e + .12, -52, 52, z, z + .22, TRIM)
            ribbon(k, [(x - 1.8, -52), (x - 1.8, 52)], .4, z + .1, HULL)
        for i in range(8):
            # Sleds that carry a box each.
            y = -46 + 13 * i + r.uniform(-2, 2)
            stand(k, 13.2, 15.6, y, y + 7.4, z + .4, z + 1.1, TRIM)
            stand(k, 13.3, 15.5, y + .4, y + 5.4, z + 1.1, z + 3.6, r.choice((HULL, SHELL, PLATES, STONE)))
            stand(k, 13.3, 15.5, y + 5.8, y + 7.2, z + 1.1, z + 2.6, SHELL)
        for x, y, h in ((-13.6, -2, 23), (19.6, 11, 26)):
            lights(k, x, y, z, h, 0 if x < 0 else PI)
        life(k, house, 56, r, 10)
        for i in range(12):
            someone(k, r.uniform(-11, 17), (-5.6, .8, 12.5, 15, 17.5, 22)[i % 6], z, r.uniform(0, 6), r)
        for i in range(4):
            machine(k, 25 + 7 * i, 8.6, z, 1.5, r)


def globe(k, x, y, z, R, r, mat=SHELL, band=HULL, up=.42):
    """A sphere of gas on its legs, a belt round it, a stair, its valve on top."""
    zc, n, m = z + R * (1 + up), k.by(16, 8, 6), k.by(8, 4, 3)
    taken(k, x - R, x + R, y - R, y + R, z)
    k.lathe([(R * math.sin(PI * j / m), zc - R * math.cos(PI * j / m)) for j in range(m + 1)], n, mat, (x, y))
    if k.far:
        return k.lathe([(R * .5, z - .1), (R * .5, zc - R * .8)], 3, TRIM, (x, y))
    k.lathe([(R + .05, zc - R * .09), (R + .5, zc - R * .05), (R + .5, zc + R * .05), (R + .05, zc + R * .09)], n, band, (x, y))
    less(k, -1, -2)
    w = k.by(8, 4, 1)
    for i in range(w):
        a = TAU * (i + .5) / w
        k.bar((x + R * .96 * math.cos(a), y + R * .96 * math.sin(a), z - .1), (x + R * .93 * math.cos(a), y + R * .93 * math.sin(a), zc - R * .1), R * .07 + .2, R * .07 + .2, STONE)
        less(k, 0, 1)
    if k.near:
        q = 9
        for i in range(q):
            # The stair winds up its flank.
            a, b, e, f = [(.5 + 2.4 * j / q, PI * (.42 + .52 * j / q)) for j in (i, i + 1)][0] + [(.5 + 2.4 * j / q, PI * (.42 + .52 * j / q)) for j in (i, i + 1)][1]
            c = lambda t, u: (x + (R + .7) * math.sin(u) * math.cos(t), y + (R + .7) * math.sin(u) * math.sin(t), zc - (R + .7) * math.cos(u))
            k.bar(c(a, b), c(e, f), 1.1, .3, TRIM)
            less(k, 0, 1)
        k.lathe([(R * .16, zc + R - .3), (R * .16, zc + R + .9), (R * .08, zc + R + 1.4)], 7, STONE, (x, y))
        less(k, -2)


def vat(k, x, y, z, R, h, r, top=0, band=HULL):
    """A broad tank: a roof that floats in it (0), a round head (1), a cone (2); a belt of paint, a stair, a rail."""
    n = k.by(24 if R > 9 else 14, 12 if R > 9 else 8, 7 if R > 9 else 5)
    taken(k, x - R, x + R, y - R, y + R, z)
    head = {0: [(R, z + h), (R - .5, z + h), (R - .5, z + h * .82), (0, z + h * .82)], 1: [(R, z + h * .86), (R * .8, z + h * .95), (0, z + h)], 2: [(R, z + h * .84), (R * .2, z + h), (0, z + h)]}[top]
    prof = [(R, z - .1), (R, z + h * .52), (R, z + h * .66)] + head
    mats = [SHELL, band, SHELL] + ([STONE, TRIM, PLATES] if top == 0 else [PLATES, STONE])
    if not k.near:
        prof, mats = ([(R, z - .1), (R, z + h), (R - .8, z + h * .9), (0, z + h * .9)], [SHELL, STONE, PLATES]) if top == 0 and not k.far else ([(R, z - .1), (R, z + h * .88), (0, z + h)], [SHELL, (PLATES, STONE, HULL)[top]])
    k.lathe(prof, n, mats, (x, y))
    if k.near:
        q = max(5, int(h / 2))
        for i in range(q):
            a, b = 1.1 + 1.5 * i / q, 1.1 + 1.5 * (i + 1) / q
            g = lambda t, e: (x + (R + .7) * math.cos(t), y + (R + .7) * math.sin(t), z + h * .97 * e)
            k.bar(g(a, i / q), g(b, (i + 1) / q), 1.1, .3, TRIM)
            less(k, 0, 1)
        k.hoop([(R, z + h * .28), (R + .3, z + h * .28), (R + .3, z + h * .28 + .4), (R, z + h * .28 + .4)], n, STONE, (x, y))
        if top == 0:
            k.bar((x + R - 1, y, z + h - .2), (x + R * .2, y, z + h * .82 + .3), .9, .3, STONE)


def column(k, x, y, z, R, h, r, rings=4, line=None):
    """A still: a slim column, galleries round it, its overhead pipe."""
    n = k.by(10, 6, 4)
    taken(k, x - R, x + R, y - R, y + R, z)
    k.lathe([(R * 1.35, z - .1), (R * 1.35, z + h * .10), (R, z + h * .16), (R, z + h * .62), (R * .78, z + h * .68), (R * .78, z + h * .95), (0, z + h)] if k.near else [(R * 1.2, z - .1), (R, z + h * .62), (0, z + h)], n, [STONE, STONE, SHELL, HULL, SHELL, STONE] if k.near else SHELL, (x, y))
    less(k, -1)
    if k.near:
        for i in range(rings):
            f = .22 + .68 * i / rings
            q = R if f < .62 else R * .78
            k.lathe([(q + .1, z + h * f - .2), (q + 1.1, z + h * f), (q + 1.1, z + h * f + .9)], n, [TRIM, TRIM], (x, y), top=STONE)
            less(k, -2)
        k.pipe([(x, y, z + h - .6), (x, y, z + h + .7), (x + R * 1.7, y, z + h + .7), (x + R * 1.7, y, z + 1)], .32, 5, HULL)
        less(k, -1, -2)
    if line is not None and not k.far:
        tube(k, (x - R * 1.02, y, z + h * .18), (x - R * 1.02, y, z + h * .60), k.by(.14, .2, .3), line)


def rack(k, a, b, z, h, n, r, w=1.35):
    """Pipes side by side on trestles, in one or two storeys."""
    l = math.dist(a, b)
    with k.at(*a, z, math.atan2(b[1] - a[1], b[0] - a[0])):
        taken(k, 0, l, -n * w / 2, n * w / 2, 0)
        if k.far:
            return k.box(0, l, -n * w / 2, n * w / 2, h - 1, h + 1, HULL)
        for i in range(k.by(n, max(1, n // 2), 0)):
            e = (i + .5) / k.by(n, max(1, n // 2), 1) * n * w - n * w / 2
            q = r.uniform(.32, .55) if k.near else .8
            k.pipe([(0, e, h + q), (l, e, h + q)], q, k.by(6, 4, 3), (SHELL, HULL, SHELL, TRIM, PLATES)[i % 5])
            less(k, -1, -2)
            if k.near and i % 2:
                k.pipe([(l * .1, e, h - 2.6), (l * .9, e, h - 2.6)], q * .8, 5, (SHELL, HULL)[i % 4 > 1])
        m = max(2, int(l / k.by(8, 20, 40)))
        for i in range(m + 1):
            x = l * i / m
            for t in (-1, 1):
                k.box(x - .25, x + .25, t * n * w / 2 - .25, t * n * w / 2 + .25, -.1, h, STONE)
                less(k, 0, 1)
            if k.near:
                for q in (h - .3, h - 3.2):
                    k.box(x - .25, x + .25, -n * w / 2, n * w / 2, q, q + .35, STONE)


def basin(k, o, z, h=1.5, wet=False):
    """The wall round tanks, for the day one of them leaks; or their water."""
    if k.far:
        return
    if wet:
        pool(k, o, z, .7, h)
    else:
        kerb(k, o, z, .7, h)
        carpet(k, grown(o, -.7), z, LEAVES, thick=.12)
        k.heaps[k.into][-1].f = [(c, TRIM, 0, None) for c, *_ in k.heaps[k.into][-1].f]


def cuves(k, p, s):
    """The refinery: spheres on their legs, broad tanks in their basins, stills with their galleries, racks of pipes
    between them all, a flame that never goes out; a strip of green where nobody walks."""
    r, t, z = random.Random(s * 13 + 503), 80.0, 18
    o = cut(-E, E, -E, E, 14, 6, 14, 6)
    gorge(k, o, z, t, 2, body=True)
    with laid(k):
        street(k, o, 0, 14, r, 3, (AMBER, FLAME))
        basin(k, cut(-51, -14, -50, -13, 12, 3, 3, 3), z)
        basin(k, cut(-9, 50, -51, -24, 3, 5, 3, 3), z)
        basin(k, cut(-51, -26, -6, 36, 3, 3, 3, 3), z, 1.2, True)
        vat(k, -32.5, -31.5, z, 17, 23, r, 0)
        globe(k, 6.5, -37.5, z, 11.6, r)
        globe(k, 34, -37.5, z, 12.8, r, SHELL, STONE)
        globe(k, -38.5, 7, z, 9.4, r, PLATES)
        vat(k, -38.5, 26.5, z, 8.4, 30, r, 1)
        vat(k, 41, -9.5, z, 9.4, 17, r, 2, STONE)
        vat(k, -37, 46, z, 5.6, 14, r, 1) if not k.far else None
        vat(k, -12, 41, z, 10.4, 22, r, 0, STONE)
        column(k, 14, 17, z, 3.4, 56, r, 5, AMBER)
        column(k, 23.5, 14, z, 2.6, 44, r, 4)
        column(k, 19.5, 25.5, z, 4.2, 35, r, 3, CYAN)
        # The flame, on a stem of three.
        for i in range(k.by(3, 1, 1)):
            a = i * TAU / 3
            k.bar((44 + 3.4 * math.cos(a), 44 + 3.4 * math.sin(a), z - .1), (44 + .4 * math.cos(a), 44 + .4 * math.sin(a), 72), k.by(.8, 1.4, 2), k.by(.8, 1.4, 2), STONE)
            less(k, 0, 1)
        k.lathe([(.9, 71.6), (1.5, 73), (1.2, 75.4), (0, 79.4)], k.by(8, 4, 3), ENGINE, (44, 44))
        less(k, -1)
        lit(k, FLAME)
        rack(k, (-20, -18.5), (51, -18.5), z, 11, 6, r)
        rack(k, (-18, -12), (-18, 30), z, 8.5, 5, r)
        if k.far:
            return
        rack(k, (1, 6), (48, 6), z, 7, 4, r)
        # Drums that lie down, their saddles.
        for i in range(k.by(4, 2, 0)):
            y = 34.5 + 4.8 * i * k.by(1, 2, 1)
            k.pipe([(7, y, z + 3.4), (8.2, y, z + 3.4), (27, y, z + 3.4), (28.2, y, z + 3.4)], 2.1, k.by(10, 6, 4), (SHELL, PLATES)[i % 2])
            for x in (11, 24) if k.near else ():
                stand(k, x - .5, x + .5, y - 1.7, y + 1.7, z, z + 2.4, HULL if i % 2 else STONE)
        # The house of the pumps, its pipes up.
        for x0, x1, y0, y1, h in ((-10, 5, -6, 10, 9), (32, 50, 14, 33, 12)):
            q = cut(x0, x1, y0, y1, 2.5, 0, 2.5, 0)
            wing(k, q, z - .1, z + h, 2, r=r, rim=True)
            for i in range(k.by(3, 1, 0)):
                machine(k, lerp(x0 + 3, x1 - 3, i / 2), lerp(y0 + 3, y1 - 3, (i * 2 % 3) / 2), z + h, 1.6, r)
        bed(k, cut(32, 51, 35.5, 38.5, 1), z, r, .8, 5, 5, (1.5, 2.2))
        if not k.near:
            return
        for i in range(9):
            # Mains that leave the racks for a tank each.
            x, y, u, v = ((-22, -18.5, -22, -21), (0, -18.5, 3, -28), (14, -18.5, 10, -27), (30, -18.5, 33, -26), (44, -18.5, 42, -17), (-18, 2, -30, 6), (-18, 22, -31, 25), (-18, 30, -13, 32), (23, 6, 23, 12))[i]
            q = z + 11.5 if y == -18.5 else z + 9
            k.pipe([(x, y, q), (x, y, q - 5), (u, v, q - 5), (u, v, z + .4)] if math.dist((x, y), (u, v)) > 1 else [(x, y, q), (u, v, z)], .42, 6, (HULL, SHELL, TRIM)[i % 3])
            less(k, -1, -2)
        walkway(k, (6.5, -37.5), (34, -37.5), z + 28.6, 1.8, AMBER)
        walkway(k, (-38.5, 9), (-38.5, 20), z + 21, 1.8, AMBER)
        for x, y, h in ((-49, -10, 18), (1, -21, 20), (49, 1, 17), (-22, 48, 18)):
            lights(k, x, y, z, h, r.uniform(0, 6))
        life(k, o, z, r, 14)
        for i in range(5):
            tree(k, *((-49, 40), (-48, 46), (-26, 47), (2, 48), (3, 43))[i], z, r.uniform(1.6, 2.3), r)


# ---- The old town, the market, the garden ----

def quad(x, y, w, d, a, r, skew=.12):
    """A house plot: four corners, none quite square."""
    c, s = math.cos(a), math.sin(a)
    out = []
    for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        u, v = u * w / 2 * (1 - r.uniform(0, skew)), v * d / 2 * (1 - r.uniform(0, skew))
        out.append((x + u * c - v * s, y + u * s + v * c))
    return out


def apart(p, q, gap):
    """Whether two convex outlines stay `gap` metres from one another."""
    for a in (p, q):
        for i in range(len(a)):
            (x0, y0), (x1, y1) = a[i], a[(i + 1) % len(a)]
            l = math.hypot(x1 - x0, y1 - y0) or 1.0
            nx, ny = (y1 - y0) / l, (x0 - x1) / l
            e = lambda o: [(x - x0) * nx + (y - y0) * ny for x, y in o]
            if min(e(q if a is p else p)) > gap:
                return True
    return False


def off(way, x, y):
    """How far a place is from a way."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(way, way[1:]):
        l = (bx - ax) ** 2 + (by - ay) ** 2 or 1.0
        f = max(0, min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l))
        best = min(best, math.hypot(x - ax - f * (bx - ax), y - ay - f * (by - ay)))
    return best


def plots(r, sizes, tries, gap, ways, wide, turn, edge, keep=()):
    """Plots thrown down one after the other, the big ones first, each where it finds room: off the ways, turned as
    the ground tells (turn), not over the edge. keep: outlines nobody builds on."""
    got = []
    for (lo, hi), n in zip(sizes, tries):
        for _ in range(n):
            x, y = r.uniform(-E, E), r.uniform(-E, E)
            w, d = r.uniform(lo, hi), r.uniform(lo, hi) * .9
            if min(off(q, x, y) for q in ways) < wide + min(w, d) * .5:
                continue
            q = quad(x, y, w, d, turn(x, y) + r.gauss(0, .13), r)
            if any(abs(u) > edge or abs(v) > edge for u, v in q):
                continue
            if all(math.hypot(x - o[1], y - o[2]) > (w + d) * .75 + o[3] or apart(q, o[0], gap) for o in got) and all(apart(q, o, gap) for o in keep):
                got.append((q, x, y, (w + d) * .75 * .5))
    return got


def cloth(k, a, b, c, d, sag, mat, two=True):
    """A cloth held by its corners; it hangs a little."""
    n = k.by(2, 1, 1)
    at = lambda u, v: tuple(lerp(lerp(a[i], b[i], u), lerp(d[i], c[i], u), v) - (sag * 16 * u * (1 - u) * v * (1 - v) if i == 2 else 0) for i in range(3))
    v = [at(i / n, j / n) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    m = len(v)
    if two and k.near:
        v += [(x, y, z - .07) for x, y, z in v]
        f += [tuple(m + i for i in reversed(q)) for q in f]
    sheet(k, v, [(t, mat) for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])


def openings(k, a, b, z0, z1, r, full=.8):
    """In a house wall, from a to b: small windows, no two rows alike, some of them lit, a shutter here and there."""
    l = math.dist(a, b)
    n = int((l - .8) / 2.3)
    if n < 1:
        return
    with k.wall(a, b):
        y = z1 - 2.7
        while y > z0 + .6:
            for i in range(n):
                if r.random() < full:
                    x, w, h = l * (i + .5) / n + r.uniform(-.25, .25), r.uniform(.75, 1.15), r.uniform(1.2, 1.7)
                    k.box(x - w / 2, x + w / 2, y, y + h, 0, .11, LAMP if r.random() < .22 else TRIM)
                    only(k, 1)
            y -= 3.2


def house(k, q, z0, z1, r, how, wall=STONE, seen=9.0, extra=True):
    """A small old house, its walls going on down to the rock. how: 0 a terrace, 1 a roof with a ridge, 2 a roof with a
    point, 3 a low vault, 4 a dome of lime on a terrace, 5 a garden."""
    c = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
    l = [math.dist(q[i], q[(i + 1) % 4]) for i in range(4)]
    if l[0] + l[2] < l[1] + l[3]:
        q, l = q[1:] + q[:1], l[1:] + l[:1]
    ochre = r.choice((HULL, HULL, PLATES, HULL, SHELL))
    if k.far:
        k.loft([(q, z0), (q, z1)], wall, (ROOF, HULL, HULL, SHELL, SHELL, STONE)[how], TRIM)
        return less(k, -2)
    side = tuple((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4))
    flat = how in (0, 4, 5)
    top = z1 + (.8 if flat and k.near else 0)
    v = [(x, y, z0) for x, y in q] + [(x, y, top) for x, y in q]
    f = [(e, wall) for e in side]
    if flat:
        if k.near:
            # Its low wall, and the level behind it.
            i = grown(q, -.35)
            v += [(x, y, top) for x, y in i] + [(x, y, z1) for x, y in i]
            f += [((4 + a, 4 + (a + 1) % 4, 8 + (a + 1) % 4, 8 + a), wall) for a in range(4)] + [((8 + a, 8 + (a + 1) % 4, 12 + (a + 1) % 4, 12 + a), wall) for a in range(4)]
        n = len(v) - 4
        f.append(((n, n + 1, n + 2, n + 3), (ROOF, 0, 0, 0, r.choice((SHELL, STONE)), TRIM)[how]))
        sheet(k, v, f)
        if how == 5:
            lit(k, LEAVES, -1)
        if how == 4:
            R, n = min(l) * .36, k.by(9, 6, 3)
            k.lathe([(R, z1 - .1), (R, z1 + R * .35), (R * .80, z1 + R * .95), (R * .42, z1 + R * 1.28), (0, z1 + R * 1.4)] if k.near else [(R, z1 - .1), (R * .8, z1 + R * .9), (0, z1 + R * 1.4)], n, SHELL, c)
            less(k, -1)
    else:
        e, up = grown(q, .35 if k.near else .1), min(l) * r.uniform(.22, .36)
        m0, m1 = [((e[a][0] + e[b][0]) / 2, (e[a][1] + e[b][1]) / 2) for a, b in ((1, 2), (3, 0))]
        if how == 2:
            m0, m1 = [(lerp(c[0], m[0], .22), lerp(c[1], m[1], .22)) for m in (m0, m1)]
        n = len(v)
        v += [(x, y, z1 - .12) for x, y in e]
        if how == 3:
            # A vault in four folds.
            for h, t in ((.72, .72), (1.0, 0), (.72, -.72)):
                for m, a in ((m0, 1), (m1, 0)):
                    w = ((e[a][0] - m[0]) * t, (e[a][1] - m[1]) * t)
                    v.append((m[0] + w[0], m[1] + w[1], z1 + up * 1.1 * h))
            a, b, c_, d, g, h = (n + 4 + i for i in range(6))
            f += [((n, n + 1, a, b), SHELL), ((b, a, c_, d), SHELL), ((d, c_, g, h), SHELL), ((h, g, n + 2, n + 3), SHELL), ((n + 1, n + 2, g, c_, a), wall), ((n + 3, n, b, d, h), wall)]
        else:
            v += [(*m0, z1 + up), (*m1, z1 + up)]
            f += [((n, n + 1, n + 4, n + 5), ochre), ((n + 2, n + 3, n + 5, n + 4), ochre), ((n + 1, n + 2, n + 4), wall if how == 1 else ochre), ((n + 3, n, n + 5), wall if how == 1 else ochre)]
        sheet(k, v, f)
        if k.near and how < 3 and r.random() < .55:
            # A patch of other tiles.
            g = lambda u, w: tuple(lerp(lerp(v[n][i], v[n + 1][i], u), lerp(v[n + 5][i], v[n + 4][i], u), w) + (.12 if i == 2 else 0) for i in range(3))
            u, w = r.uniform(.1, .5), r.uniform(.1, .4)
            sheet(k, [g(u, w), g(u + .35, w), g(u + .35, w + .4), g(u, w + .4)], [((0, 1, 2, 3), r.choice([m for m in (HULL, PLATES, MACHINE, STONE) if m != ochre]))])
    if not k.near:
        return
    for i in range(4):
        openings(k, q[i], q[(i + 1) % 4], max(z0, z1 - seen), z1, r)
    if not extra:
        return
    e, w = r.random(), ((q[1][0] - q[0][0]) / l[0], (q[1][1] - q[0][1]) / l[0])
    if not flat:
        x, y = lerp(c[0], q[2][0], .5), lerp(c[1], q[2][1], .5)
        stand(k, x - .35, x + .35, y - .35, y + .35, z1 + .1, z1 + up + 1.0, STONE, TRIM)
    elif how == 5:
        for _ in range(3):
            f_, g = r.uniform(.25, .75), r.uniform(.25, .75)
            x, y = [lerp(lerp(q[0][i], q[1][i], f_), lerp(q[3][i], q[2][i], f_), g) for i in (0, 1)]
            blob(k, x, y, z1, z1 + r.uniform(1.4, 3.0), r.uniform(.7, 1.3), 5, r)
    elif how == 0:
        if e < .34:
            # Washing on a line, from corner to corner.
            a, b = [(lerp(c[0], q[i][0], .78), lerp(c[1], q[i][1], .78)) for i in (0, 2)]
            for x, y in (a, b):
                k.box(x - .06, x + .06, y - .06, y + .06, z1, z1 + 2.3, TRIM)
                less(k, 0, 1)
            m = max(2, int(math.dist(a, b) / 1.3))
            with k.wall(a, b):
                for i in range(m):
                    x = math.dist(a, b) * (i + .15) / m
                    k.box(x, x + r.uniform(.6, .95), z1 + 2.2 - r.uniform(.8, 1.5), z1 + 2.2, -.02, .02, r.choice((HULL, SHELL, STONE, MACHINE, SHELL)))
                    only(k, 0, 1)
        elif e < .62:
            # A cloth against the sun.
            g = [(lerp(c[0], x, .74), lerp(c[1], y, .74), z1 + r.uniform(2.1, 2.7)) for x, y in q]
            cloth(k, *g, .5, r.choice((HULL, SHELL, STONE, HULL)))
            for x, y, h in g:
                k.box(x - .05, x + .05, y - .05, y + .05, z1, h, TRIM)
                less(k, 0, 1)
        else:
            # A room more, a stair to it.
            g = [(lerp(q[1][0], x, .5), lerp(q[1][1], y, .5)) for x, y in q]
            k.loft([(grown(g, -.3), z1 - .1), (grown(g, -.3), z1 + 2.7)], r.choice((STONE, PLATES)), r.choice((ROOF, HULL, SHELL)), TRIM)
            less(k, -2)
    if e > .45:
        # What catches the rain.
        x, y = lerp(c[0], q[3][0], .66), lerp(c[1], q[3][1], .66)
        if flat:
            k.lathe([(.55, z1 - .1), (.62, z1 + .7), (.5, z1 + 1.4)], 6, r.choice((HULL, TRIM, MACHINE)), (x, y), top=TRIM)
            less(k, -2)


def flight(k, a, b, w, ground, r):
    """Steps up an alley, where it is steep."""
    z0, z1 = ground(*a), ground(*b)
    if z1 < z0:
        a, b, z0, z1 = b, a, z1, z0
    n = max(2, int((z1 - z0) / .55))
    with k.wall(a, b):
        l = math.dist(a, b)
        for i in range(n):
            k.put([(l * i / n, z0 - .8 + (z1 - z0) * i / n, -w / 2), (l, z0 - .8 + (z1 - z0) * i / n, -w / 2), (l, z0 + (z1 - z0) * (i + 1) / n, -w / 2), (l * i / n, z0 + (z1 - z0) * (i + 1) / n, -w / 2),
                   (l * i / n, z0 - .8 + (z1 - z0) * i / n, w / 2), (l, z0 - .8 + (z1 - z0) * i / n, w / 2), (l, z0 + (z1 - z0) * (i + 1) / n, w / 2), (l * i / n, z0 + (z1 - z0) * (i + 1) / n, w / 2)],
                  [((3, 7, 6, 2), STONE, 0, None), ((0, 4, 7, 3), STONE, 0, None), ((0, 3, 2, 1), STONE, 0, None), ((4, 5, 6, 7), STONE, 0, None), ((0, 1, 5, 4), STONE, 0, None), ((1, 2, 6, 5), STONE, 0, None)])
            less(k, 2, 3, 4, 5)


def mound(k, o, ground, tall, rings, mat=STONE):
    """The rock itself: a mass whose top follows `ground`, in rounds from its edge to its middle (0, 0)."""
    n, v, f = len(o), [], []
    v += [(x, y, -.35 * tall) for x, y in o] + [(x, y, 0) for x, y in o]
    for q in rings:
        v += [(x * q, y * q, ground(x * q, y * q)) for x, y in o]
    v.append((0, 0, ground(0, 0)))
    m = len(rings) + 2
    for j in range(m - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            if j < 2:
                f.append(((a, b, b + n, a + n), (UNDER, STONE)[j], 0, None))
            else:
                f += [((a, b, b + n), mat, 0, None), ((a, b + n, a + n), mat, 0, None)]
    f += [(((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n), mat, 0, None) for i in range(n)]
    f.append((tuple(reversed(range(n))), TRIM, 0, None))
    with k.heap("body"):
        k.put(v, f)


def vieux1(k, p, s):
    """The old town, from before the shells: two hills of rock under houses of lime and ochre, each built against the
    last, alleys and steps between them, courts as big as a room, washing on the roofs; a tower for the wind."""
    r, t = random.Random(s * 17 + 504), 75.0
    a_, b_ = (13, -12, 27, 21), (-25, 25, 15, 16)
    ground = lambda x, y: 19 + sum(h * math.exp(-((x - u) ** 2 + (y - v) ** 2) / (2 * w * w)) for u, v, h, w in (a_, b_)) + 1.6 * math.sin(x * .13 + 1) * math.cos(y * .11)
    o = cut(-E, E, -E, E, 11, 7, 9, 13)
    o = [(lerp(a[0], b[0], j / 3), lerp(a[1], b[1], j / 3)) for a, b in zip(o, o[1:] + o[:1]) for j in range(3 if math.dist(a, b) > 30 else 1)]
    if k.far:
        o = coarse(cut(-E, E, -E, E, 11, 7, 9, 13))
    mound(k, o, ground, t, k.by((1, .82, .62, .42, .21), (1, .68, .34), (1, .5)), DECK)

    def turn(x, y):
        g = (ground(x + .5, y) - ground(x - .5, y), ground(x, y + .5) - ground(x, y - .5))
        return math.atan2(g[1], g[0]) + PI / 2
    ways = [[(-52, -30), (-34, -24), (-22, -8), (-6, 3), (4, 16), (0, 32), (8, 52)], [(52, 20), (34, 17), (20, 8), (4, 16)], [(-8, -52), (-10, -36), (-22, -8)], [(20, 8), (26, -8), (18, -20), (10, -14)],
            [(-6, 3), (-24, 10), (-40, 12), (-52, 6)], [(52, -28), (38, -30), (30, -42), (-9, -40)], [(0, 32), (-14, 40), (-30, 42), (-34, 30)]]
    here = ring(-1, 9, 5.5, 7)
    got = plots(r, ((9, 12.5), (6.5, 9.5), (5, 7), (4, 5.5)), (900, 1800, 2600, 2600), -.35, ways, .95, turn, 52.6, [here, ring(13, -12, 3.6, 6)])
    with laid(k):
        if k.far:
            # A few heaps of roofs.
            for i, (x, y, w, d, z0, z1, a, how) in enumerate(((-36, -36, 27, 26, 18, 30, .1, 1), (-10, -37, 21, 24, 18, 36, .3, 0), (17, -40, 24, 20, 20, 47.5, -.1, 2), (39, -34, 22, 28, 18, 36, .2, 5), (13, -12, 22, 20, 30, 56, .5, 1), (38, 0, 20, 26, 18, 38, -.2, 0), (-10, -8, 20, 20, 20, 48, .2, 5), (36, 33, 26, 28, 18, 29, .1, 1), (10, 34, 18, 26, 18, 33, -.2, 0), (-26, 25, 24, 22, 24, 49, .4, 2), (-42, 0, 18, 26, 18, 31, .05, 4), (-34, 45, 26, 13, 18, 30, 0, 0))):
                house(k, quad(x, y, w, d, a, r, .05), z0, z1, r, how, (STONE, PIERS, PLATES)[i % 3])
            return k.lathe([(2.6, 50), (2.2, 70), (0, 74)], 4, STONE, (13, -12))
        for i, (q, x, y, e) in enumerate(got):
            h = r.choice((4, 5, 6.5, 6.5, 8, 9.5, 11 if e < 4 else 8))
            z = max(ground(*c) for c in q)
            how = r.choice((0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 3, 4, 5))
            if not k.near and e < 2.9:
                continue
            house(k, q, min(ground(*c) for c in q) - 1.6, z + h - (0 if k.near else .0), r, how, r.choice((STONE, STONE, STONE, PLATES, SHELL)), 9, True)
        # The tower for the wind, on the higher hill: slots at its head, a cap of lime.
        z = ground(13, -12)
        k.loft([(square_(13, -12, 5.6), z - 2), (square_(13, -12, 4.8), z + 17), (square_(13, -12, 5.4), z + 17.6), (square_(13, -12, 5.4), z + 24), (square_(13, -12, 4.0), z + 25.2)] if k.near else [(square_(13, -12, 5.6), z - 2), (square_(13, -12, 5.0), z + 25)], STONE, SHELL, TRIM)
        less(k, -2)
        if not k.near:
            return
        k.lathe([(1.7, z + 25), (1.5, z + 26.6), (0, z + 28)], 8, SHELL, (13, -12))
        less(k, -1)
        for i in range(4):
            with k.at(13, -12, 0, i * PI / 2), k.wall((-2.7, -2.7), (2.7, -2.7)):
                for j in range(3):
                    k.box(.7 + 1.5 * j, 1.6 + 1.5 * j, z + 18.4, z + 23, 0, .12, TRIM)
                    only(k, 1)
        for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
            # The town wall over the street: rows of small windows, rooms pushed out.
            l = math.dist(a, b)
            if l < 5:
                continue
            openings(k, a, b, 3, 18.5, r, .5)
            with k.wall(a, b):
                y = r.uniform(8, 14)
                x0, x1 = l * r.uniform(.05, .3), l * r.uniform(.55, .9)
                k.box(x0, x1, y, y + r.uniform(3, 5.5), -.1, r.uniform(1.1, 2.0), r.choice((PLATES, STONE, SHELL)), HULL)
                less(k, 0)
        # The court: a well, a tree that was there first.
        z = ground(-1, 9)
        k.lathe([(1.3, z - .5), (1.3, z + 1.0), (.95, z + 1.0), (.95, z + .3)], 9, STONE, (-3.4, 7.4), top=TRIM)
        oak(k, .8, 10.4, z - .2, 3.6, r)
        # Steps, lamps on strings over the alleys, arches from house to house.
        for w in ways:
            way = curve([(*c, 0) for c in w], max(3, int(sum(math.dist(a, b) for a, b in zip(w, w[1:])) / 5)))
            for i, (a, b) in enumerate(zip(way, way[1:])):
                if inside(o, a[0], a[1], 1) and inside(o, b[0], b[1], 1):
                    if abs(ground(*a[:2]) - ground(*b[:2])) > 1.1:
                        flight(k, a[:2], b[:2], 2.0, ground, r)
                    if i % 3 == 1:
                        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                        l = math.dist(a[:2], b[:2])
                        nx, ny, q = (a[1] - b[1]) / l * 2.4, (b[0] - a[0]) / l * 2.4, ground(x, y) + r.uniform(3.6, 4.8)
                        k.bar((x - nx, y - ny, q), (x + nx, y + ny, q + .3), .5 if i % 2 else .08, .9 if i % 2 else .08, STONE if i % 2 else TRIM)
                        k.box(x - .18, x + .18, y - .18, y + .18, q - .8, q - .3, LAMP)


def square_(x, y, w):
    return rect(x - w / 2, x + w / 2, y - w / 2, y + w / 2)


def tent(k, q, z, r, tones):
    """A stall: a cloth with a point or a ridge on its poles, in two tones, its hem; what is for sale under it, a lamp."""
    c = (sum(p[0] for p in q) / 4 + r.uniform(-.3, .3), sum(p[1] for p in q) / 4 + r.uniform(-.3, .3))
    a, b = r.choice(tones), r.choice(tones)
    low = z + r.uniform(2.5, 4.3)
    up = low + r.uniform(1.2, 2.4)
    v = [(x, y, low + r.uniform(-.2, .2)) for x, y in q] + [(*c, up)]
    if not k.near:
        v += [(x, y, z) for x, y in q]
        return sheet(k, v, [((i, (i + 1) % 4, 4), (a, b)[i % 2]) for i in range(4)] + [((5 + i, 5 + (i + 1) % 4, (i + 1) % 4, i), TRIM) for i in range(4)])
    h = r.uniform(.35, .7)
    v += [(x, y, w - h) for x, y, w in v[:4]] + [(x, y, w - .08) for x, y, w in v[:5]]
    f = [((i, (i + 1) % 4, 4), (a, b)[i % 2]) for i in range(4)] + [((5 + i, 5 + (i + 1) % 4, (i + 1) % 4, i), (b, a)[i % 2]) for i in range(4)] + [((9 + (i + 1) % 4, 9 + i, 13), (a, b)[i % 2]) for i in range(4)]
    sheet(k, v, f)
    for x, y in q[:: 2 if r.random() < .6 else 1]:
        x, y = lerp(x, c[0], .06), lerp(y, c[1], .06)
        k.box(x - .07, x + .07, y - .07, y + .07, z, low, TRIM)
        less(k, 0, 1)
    g = [(lerp(c[0], x, .62), lerp(c[1], y, .62)) for x, y in q]
    k.loft([(g, z - .05), (g, z + r.uniform(.8, 1.2))], r.choice((STONE, HULL, PLATES, SHELL)), r.choice((HULL, SHELL, STONE, PLATES, MACHINE)), TRIM)
    less(k, -2)
    k.box(c[0] - .22, c[0] + .22, c[1] - .22, c[1] + .22, low - .3, low + .05, LAMP)
    less(k, 1)


def vieux2(k, p, s):
    """The market: a small square before an old hall with a dome of lime; round it a web of alleys, huts by the hundred,
    cloths of every age stretched between them, long galleries of glass, lamps on strings."""
    r, t, z = random.Random(s * 19 + 505), 65.0, 27
    o = cut(-E, E, -E, E, 7, 12, 9, 6)
    gorge(k, o, z, t, 0, body=True)
    ground = lambda x, y: z
    ways = [[(-52, -14), (-30, -10), (-14, -14), (2, -12)], [(2, -12), (18, -20), (34, -18), (52, -26)], [(-4, -52), (2, -34), (2, -12)], [(6, 4), (24, 6), (38, 14), (52, 12)], [(-10, 14), (-14, 30), (-6, 52)],
            [(-14, -14), (-26, -30), (-30, -52)], [(24, 6), (22, 26), (30, 38), (28, 52)], [(-14, 30), (-32, 26), (-52, 32)], [(34, -18), (38, 14)], [(-32, 26), (-30, -10)]]
    turn = lambda x, y: .35 * math.sin(x * .045 + .8) + .3 * math.cos(y * .05) + (.12 if x > 0 else -.1)
    hall, yard = cut(-9, 13, 2, 19, 4, 4, 4, 4), cut(-9, 12, -15, 0, 3, 3, 3, 3)
    galleries = [((-49, -40), (-17, -43), 8.5, 9.5), ((29, 25), (48, 44), 8.0, 10.5), ((-46, 6), (-19, 9), 7.0, 8.6), ((14, -44), (46, -41), 9.0, 10.5)]
    under = []
    for a, b, w, h in galleries:
        l = math.dist(a, b)
        nx, ny = (a[1] - b[1]) / l * w * .56, (b[0] - a[0]) / l * w * .56
        under.append([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)])
    got = plots(r, ((6, 8.5), (4.4, 6.0), (3.2, 4.4)), (260, 1500, 1500), .30, ways, 1.1, turn, 52.4, [hall, yard] + under)
    with laid(k):
        street(k, o, 2, 21, r, 4, (WARM, AMBER))
        # The hall: arches all round, a drum, a dome, four small ones.
        n = k.by(18, 9, 6)
        k.loft([(hall, z - .1), (hall, z + 11), (grown(hall, .7), z + 11.6), (grown(hall, .7), z + 12.8), (hall, z + 13)] if k.near else [(hall if not k.far else coarse(hall), z - .1), (hall if not k.far else coarse(hall), z + 12.8)], [STONE], ROOF, TRIM)
        less(k, -2)
        k.lathe([(7.6, z + 12.7), (7.6, z + 16.6), (8.2, z + 17), (8.0, z + 17.8), (7.0, z + 21.6), (4.6, z + 24.6), (1.9, z + 26), (1.6, z + 27.6), (0, z + 29.4)] if k.near else [(7.6, z + 12.7), (7.8, z + 17.6), (5.0, z + 24.4), (0, z + 28)], n, [PIERS, STONE, STONE, SHELL, SHELL, SHELL, STONE, HULL] if k.near else [PIERS, SHELL, SHELL], (2, 10.5))
        less(k, -1)
        if k.far:
            # Cloths by the acre: a few broad ones, each its own height.
            for i, (x0, x1, y0, y1, h, m) in enumerate(((-50, -14, -50, -30, 12.4, SHELL), (-50, -16, -27, 0, 6.5, HULL), (-50, -18, 5, 26, 11.4, STONE), (-50, -14, 30, 50, 6, PLATES), (-10, 22, 23, 50, 7.5, HULL), (26, 50, 18, 50, 12.8, SHELL), (18, 50, -14, 14, 6, STONE), (8, 50, -50, -20, 12, PLATES), (-10, 5, -50, -18, 6.5, STONE))):
                d = 2.2 * (-1) ** i
                k.loft([(rect(x0, x1, y0, y1), z - .1), ([(x0 + 3, y0 + d + 3), (x1 - 3, y0 - d + 3), (x1 - 3, y1 - d - 3), (x0 + 3, y1 + d - 3)], z + h)], (BANDS, HULL, BANDS)[i % 3], m, TRIM)
                less(k, -2)
            return
        for (a, b, w, h) in galleries:
            # A gallery: glass between bows, a lit way under it.
            l = math.dist(a, b)
            with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
                k.barrel(0, l, w, z - .1, z + h * .55, h * .45, STONE, BANDS, STONE, k.by(6, 4, 3))
                for i in range(k.by(int(l / 4.4) + 1, 3, 0)):
                    x, q = lerp(.3, l - .3, i / k.by(int(l / 4.4), 2, 1)), k.by(6, 3, 1)
                    k.beam([(x, (w / 2 + .2) * math.cos(PI * e / q), z + h * .55 + (h * .45 + .2) * math.sin(PI * e / q)) for e in range(q + 1)], .45, .45, HULL if i % 4 == 0 else STONE, (1, 0, 0))
                for x, y0, y1 in ((-.05, w * .32, -w * .32), (l + .05, -w * .32, w * .32)):
                    board(k, (x, y0, z + .1), (0, y1 - y0, 0), (0, 0, h * .55), 4, 1, (abs(y1 - y0), h * .55), .1)
                    less(k, 1)
        tones = (HULL, SHELL, HULL, STONE, PLATES, SHELL, MACHINE, HULL)
        for i, (q, x, y, e) in enumerate(got):
            if not k.near and e < 1.7:
                continue
            if e > 2.9 and i % 3 == 0:
                # A few old houses among them.
                house(k, q, z - .1, z + r.choice((5.4, 6.8, 8.6)), r, r.choice((0, 0, 1, 3, 4)), r.choice((STONE, PLATES, SHELL)), 6, True)
            else:
                tent(k, q, z, r, tones)
        # Cloths over the ways, from roof to roof: old sails.
        for w in ways:
            l = sum(math.dist(a, b) for a, b in zip(w, w[1:]))
            way = curve([(*c, 0) for c in w], max(2, int(l / k.by(5.2, 10, 30))))
            for i, (a, b) in enumerate(zip(way, way[1:])):
                if r.random() < .22 or not inside(o, a[0], a[1], 2) or not inside(o, b[0], b[1], 2):
                    continue
                l = math.dist(a, b)
                nx, ny = (a[1] - b[1]) / l, (b[0] - a[0]) / l
                g = lambda c, e: (c[0] + nx * e, c[1] + ny * e, z + r.uniform(5.2, 7.6))
                e = r.uniform(2.3, 3.4)
                cloth(k, g(a, -e), g(b, -e), g(b, e), g(a, e), r.uniform(.5, 1.1), r.choice(tones))
                if k.near and i % 2:
                    x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                    k.box(x - .22, x + .22, y - .22, y + .22, z + 3.4, z + 4.0, LAMP)
        if not k.near:
            return blob(k, 6, -9, z + 1.5, z + 8, 4, 6, r)
        for a, b in zip(hall, hall[1:] + hall[:1]):
            l = math.dist(a, b)
            n = max(1, round(l / 3.6))
            with k.wall(a, b):
                for i in range(n):
                    # Arches, lit from within.
                    x, w = l * (i + .5) / n, l / n * .62
                    k.arch(x, w, z + .1, z + 8.4, -.05, .14, STONE, LAMP if (i + n) % 3 else TRIM, n=6)
                    less(k, *range(len(k.heaps[k.into][-1].f) - 2), -1)
        for x, y in ((-5.5, 5.5), (9.5, 5.5), (-5.5, 15.5), (9.5, 15.5)):
            k.lathe([(1.9, z + 12.7), (1.9, z + 14.2), (1.4, z + 15.8), (0, z + 16.8)], 8, [STONE, SHELL, SHELL], (x, y))
            less(k, -1)
        # The square: a basin, an old tree, carts, strings of lamps, those who buy.
        pool(k, ring(-3.5, -8, 2.6, 12), z, .5, .7)
        k.lathe([(.5, z + .3), (.35, z + 2.2), (1.1, z + 2.6), (0, z + 3.1)], 8, STONE, (-3.5, -8))
        less(k, -1)
        oak(k, 7, -8.6, z - .05, 3.8, r)
        for i in range(7):
            a = (i + .4) * TAU / 7
            x, y = 1.5 + 8.4 * math.cos(a), -7.5 + 5.8 * math.sin(a)
            q = quad(x, y, 2.4, 1.6, a, r)
            k.loft([(q, z - .05), (q, z + .95)], r.choice((HULL, STONE, SHELL)), r.choice((HULL, SHELL, PLATES)), TRIM)
            less(k, -2)
            g = grown(quad(x, y, 2.6, 2.0, a, r), .2)
            cloth(k, *[(*c, z + r.uniform(2.3, 2.7)) for c in g], -.3, r.choice(tones))
        for a, b in (((-9, -14), (2, 1.6)), ((11, -13), (-3, 1.6)), ((-9.5, -4), (12, -9))):
            c = cable(k, (*a, z + 6), (*b, z + 7), 1.2, .04, 7)
            for x, y, q in c[1:-1]:
                k.box(x - .17, x + .17, y - .17, y + .17, q - .45, q - .05, LAMP)
        for _ in range(26):
            someone(k, r.uniform(-8, 11), r.uniform(-14, -1), z, r.uniform(0, 6), r)


def garden(k, p, s):
    """The great garden: turf from edge to edge and over the edges, a water with two basins and a bridge over its neck,
    a hill with a round of columns on it, ways that wind, woods."""
    r, t, z = random.Random(s * 23 + 506), 95.0, 62
    o = cut(-F, F, -F, F, 7, 11, 6, 9)
    gorge(k, cut(-E, E, -E, E, 7, 11, 6, 9), 54, t, 2, body=True)
    wing(k, o, 53.8, z, 1, r=r, trails=range(len(o)), rim=False)
    hill = (24, 25)
    up = lambda x, y: z + .25 + 7.5 * max(0, 1 - ((x - hill[0]) / 25) ** 2 - ((y - hill[1]) / 22) ** 2) ** 1.3
    with laid(k):
        street(k, cut(-E, E, -E, E, 7, 11, 6, 9), 6, 46, r, 5, (GREEN, WARM))
        carpet(k, coarse(o, 9) if k.far else grown(o, -.9), z, LEAVES, thick=.25, side=STONE)
        # The hill.
        n = k.by(26, 12, 7)
        q_ = k.by((1, .86, .68, .48, .30), (1, .7, .34), (1, .5))
        rings = [([(hill[0] + 25 * q * math.cos(TAU * i / n), hill[1] + 22 * q * math.sin(TAU * i / n)) for i in range(n)], z + .2 + 7.5 * (1 - q * q) ** 1.3) for q in q_]
        k.loft(rings, TRIM, TRIM, TRIM, (1,))
        less(k, -2)
        lit(k, LEAVES)
        # The water: two basins, their banks.
        a, b = oval(-24, -20, 21, 15, k.by(30, 14, 8), .1), oval(13, -31, 18, 12.5, k.by(26, 12, 7), .3)
        water = lambda x, y, e=0.0: min(math.hypot((x + 24) / (21 + e), (y + 20) / (15 + e)), math.hypot((x - 13) / (18 + e), (y + 31) / (12.5 + e)))
        for i, c in enumerate((a, b)):
            if k.far:
                k.loft([(c, z), (c, z + .9 + .2 * i)], STONE, WATER, TRIM)
                only(k, -1)
                continue
            k.loft([(grown(c, 1.5), z + .1), (grown(c, .5), z + .75 + .05 * i), (c, z + .75 + .05 * i)], [TRIM, STONE], TRIM, TRIM)
            only(k, *range(2 * len(c)))
            lit(k, LEAVES, *range(len(c)))
            k.loft([(c, z), (c, z + .62 + .08 * i)], TRIM, WATER, TRIM)
            only(k, -1)
        ways = [[(-53, 6), (-34, 2), (-14, 4), (0, -4), (3, -14), (-2.5, -26), (-6, -40), (-2, -52)], [(0, -4), (20, -6), (36, -12), (52, -8)], [(-14, 4), (-10, 22), (-18, 38), (-14, 52)], [(-10, 22), (6, 14), (18, 9), (34, 4), (52, 8)],
                [(-34, 2), (-46, -10), (-47, -28), (-38, -42), (-20, -44), (-6, -40)], [(36, -12), (40, -32), (26, -48), (-3, -46)], [(-18, 38), (-34, 34), (-52, 40)]]
        lay = [[c[:2] for c in curve([(*c, 0) for c in w], k.by(int(len(w) * 4), len(w), 2))] for w in ways]
        if not k.far:
            for i, w in enumerate(lay):
                ribbon(k, w, (3.2, 2.6, 2.6, 2.2, 2.0, 2.0, 2.4)[i] * k.by(1, 1.2, 1), lambda x, y, e=.27 + .03 * i: max(up(x, y), z + .25) + e * k.by(1, 2, 1), ROOF)
        # Up the hill, the round of columns.
        x, y, h = *hill, z + 7.5
        m = k.by(12, 6, 0)
        k.lathe([(7.4, h - .8), (7.4, h + .5), (6.8, h + .5), (6.8, h + 1.0)] if k.near else [(7.2, h - .8), (7.2, h + .9)], k.by(24, 9, 6), STONE, (x, y), top=STONE)
        less(k, -2)
        for i in range(m):
            a = TAU * i / m
            u, v = math.cos(a), math.sin(a)
            k.beam([(x + 6.0 * u, y + 6.0 * v, h + .9), (x + 5.5 * u, y + 5.5 * v, h + 4), (x + 6.3 * u, y + 6.3 * v, h + 7.6)] if k.near else [(x + 6 * u, y + 6 * v, h + .8), (x + 6 * u, y + 6 * v, h + 7.6)], .7, .6, SHELL, (-v, u, 0))
            less(k, -1, -2)
        k.lathe([(6.2, h + 7.2), (8.2, h + 7.9), (8.2, h + 8.4), (6.2, h + 10.4), (3.2, h + 12.2), (1.2, h + 12.8), (0, h + 15)] if k.near else [(7, h + 7.2 if not k.far else h + .8), (8.0, h + 8.2), (3.6, h + 12), (0, h + 14)], k.by(24, 9, 6), [STONE, HULL, SHELL, SHELL, STONE, HULL] if k.near else [STONE, SHELL, SHELL], (x, y))
        less(k, -1)
        if k.far:
            # The woods, as lumps.
            for x, y, q, e in ((-39, 24, 12, 11), (-30, 43, 9, 14.5), (2, 41, 11, 10), (43, -28, 9, 14.5), (-44, -44, 8, 9)):
                blob(k, x, y, z - 1, z + e, q, 5, r)
            return
        if k.near:
            k.lathe([(1.1, h + 1), (1.3, h + 2.4), (0, h + 4)], 8, ENGINE, (x, y))
            less(k, -1)
            lit(k, CORE + 1)
            halo(k, 8.2, h + 8.15, 24, .12, WARM, (x, y))
            # Steps to it, in the fall of the hill.
            for i in range(9):
                q = lerp(.98, .32, i / 8)
                c = (hill[0] - 25 * q * .62, hill[1] - 22 * q * .78)
                with k.at(*c, up(*c), .9 - PI / 2 + PI / 2):
                    k.box(-1.5, 1.5, -.9, .9, -.5, .35, STONE)
                    less(k, 0)
        # The bridge over the neck: an arch, thin in the middle.
        c = [(-7.5, -33.5, z + .8), (-4.6, -30, z + 2.6), (-1.6, -25.6, z + 3.4), (1.4, -21, z + 2.6), (4.2, -16.5, z + .8)]
        c = curve(c, k.by(10, 4, 2))
        k.beam(c, 3.4, .5, SHELL, (.83, -.56, 0))
        if k.near:
            for e in (-1, 1):
                k.beam([(x + e * 1.55 * .83, y - e * 1.55 * .56, h + .75) for x, y, h in c], .2, 1.1, HULL, (.83, -.56, 0))
        # Trees: on the hill, in woods, alone at the water.
        spots, count = [], k.by(126, 22, 0)
        woods = [(-39, 22, 14, 12), (-30, 43, 15, 8), (2, 40, 13, 12), (43, -30, 9, 14), (-42, -44, 11, 8), (42, 44, 10, 8), (14, 0, 16, 6), (-48, -6, 5, 12), (24, 26, 22, 19)]
        for _ in range(count * 40):
            if len(spots) >= count:
                break
            u, v, a, b = r.choice(woods) if r.random() < .84 else (0, 0, 49, 49)
            x, y, q = u + a * r.gauss(0, .5), v + b * r.gauss(0, .5), r.uniform(1.7, 3.5) * k.by(1, 1.7, 1)
            if not inside(o, x, y, q * .6 + .8) or water(x, y, q * .5) < 1.08 or math.hypot(x - hill[0], y - hill[1]) < 9.5 + q or min(off(w, x, y) for w in lay) < 1.3 + q * .45 or any(math.hypot(x - a, y - b) < (q + c) * .62 for a, b, c in spots):
                continue
            spots.append((x, y, q))
            big = k.near and q > 3.2 and len(spots) % 4 == 0
            if big:
                oak(k, x, y, up(x, y) - .2, q * 1.15, r, 0)
            else:
                tree(k, x, y, up(x, y) - .2, q, r, r.choice((0, 0, 0, 0, 1, 1, 2)))
        if not k.near:
            return
        # Reeds at the bank, beds of flowers, seats, lamps, a jetty, a pavilion at the water, those who walk.
        for i in range(34):
            a, c = r.uniform(0, TAU), i % 2
            x, y = ((-24 + 21.6 * math.cos(a), -20 + 15.6 * math.sin(a)), (13 + 18.6 * math.cos(a), -31 + 13.1 * math.sin(a)))[c]
            if water(x, y) > 1.0 and inside(o, x, y, 2) and min(off(w, x, y) for w in lay) > 1.6:
                blob(k, x, y, z + .3, z + r.uniform(1.4, 2.4), r.uniform(.6, 1.0), 5, r)
        pavilion(k, cut(-46, -33, -37.5, -28.5, 2, 2, 2, 2), z + .9, 5, r, SHELL, 1.4)
        for i in range(5):
            k.box(-33 + 2.2 * i, -31 + 2.2 * i, -34, -32.2, z + .7, z + 1.05, STONE)
        for i, w in enumerate(lay):
            for j in range(1, len(w) - 1, 3):
                (x, y), (u, v) = w[j], w[j + 1]
                l = math.dist((x, y), (u, v)) or 1
                nx, ny, e = (y - v) / l, (u - x) / l, (-1) ** j * 2.0
                a = x + nx * e, y + ny * e
                if water(*a) < 1.06 or not inside(o, *a, 1.5):
                    continue
                q = up(*a)
                k.box(a[0] - .07, a[0] + .07, a[1] - .07, a[1] + .07, q, q + 2.6, TRIM)
                less(k, 0, 1)
                k.box(a[0] - .22, a[0] + .22, a[1] - .22, a[1] + .22, q + 2.6, q + 2.9, LAMP)
                with k.at(x - nx * e, y - ny * e, up(x, y), math.atan2(v - y, u - x)):
                    if water(x - nx * e, y - ny * e) > 1.06:
                        stand(k, -1.2, 1.2, -.3, .3, 0, .55, HULL if i % 2 else STONE)
                someone(k, x + r.uniform(-1, 1), y + r.uniform(-1, 1), q + .3, r.uniform(0, 6), r)
        for x, y, a0, a1 in ((-14, 14, .4, 2.6), (30, -20, 2.4, 4.6), (-26, 8, 3.4, 5.6)):
            for i in range(2):
                q = 4.2 + 2.4 * i
                arc_bed(k, x, y, q, q + 1.7, a0, a1, z + .2, .5, 6, r)


def parc(k, p, s):
    """The great garden. (In this kind the program draws all that is SHELL as grass and leaves, and nothing else may be.)"""
    garden(k, p, s)
    green(k)


def green(k):
    """All that grows in the matter the program draws as leaves, and what was of that matter in another."""
    for h in [k.heaps, {"laid": k.laid}, *(q for q in k.parts)]:
        for o in (o for heap in h.values() if isinstance(heap, list) for o in heap):
            o.f = [(c, SHELL, 1, None) if m == ENGINE and round(uv[0][0] / 1000) == LEAVES else (c, STONE if m == SHELL else m, g, uv) for c, m, g, uv in o.f]


def wood_(k, p, s):
    """The old wood: a hill in terraces between walls of stone, trees as thick as they will stand, a narrow canal that
    falls from step to step down its middle, stairs, two clearings; at the top a great ring from another age, broken,
    half sunk. (Leaves are SHELL here, as in the other garden.)"""
    r, t, z = random.Random(s * 59 + 514), 95.0, 60
    o = cut(-F, F, -F, F, 12, 6, 10, 7)
    gorge(k, cut(-E, E, -E, E, 12, 6, 10, 7), 52, t, 1, body=True)
    wing(k, o, 51.8, z, 1, r=r, trails=range(len(o)), rim=False)
    steps = [([(-51.4, -13), (-26, -27), (14, -20), (51.4, 8), (51.4, 42), (43, 51), (-45, 51), (-51.4, 45)], 64.5), ([(-49, 6), (-20, -10), (12, -4), (39, 17), (43, 36), (30, 49), (-37, 49), (-49, 37)], 69.0),
             ([(-39, 16), (-14, 4), (9, 10), (25, 24), (21, 40), (5, 46.5), (-28, 45), (-39, 33)], 73.5)]
    ground = lambda x, y: max([z] + [h for q, h in steps if inside(q, x, y)]) + .25
    c0, c1, top = 1.4, 6.0, (-9, 29)  # the canal, from x to x; the ring
    with laid(k):
        if k.near:
            street(k, cut(-E, E, -E, E, 12, 6, 10, 7), 6, 44, r, 5, (GREEN, WARM))
        carpet(k, coarse(o, 9) if k.far else grown(o, -.9), z, LEAVES, thick=.25, side=STONE)
        for i, (q, h) in enumerate(steps):
            low = z if i == 0 else steps[i - 1][1]
            g = q if not k.far else coarse(q, 22)
            k.loft([(g, low - .1), (g, h + .8), (grown(g, -.8), h + .8), (grown(g, -.8), h + .25)] if k.near else [(g, low - .1), (g, h + .25)], [STONE, STONE, STONE], TRIM, TRIM)
            less(k, -2)
            lit(k, LEAVES, -1)
            if not k.far:
                for a, b in list(zip(q, q[1:] + q[:1])):
                    if math.dist(a, b) > 14:
                        trail(k, a, b, h + .7, 2.6, r, .05)
        ends = [(-51.5, -22.6), (-21.0, -6.4), (-5.0, 8.0), (9.6, 19.0)]
        levels = [z] + [h for _, h in steps]
        for i, ((y0, y1), h) in enumerate(zip(ends, levels)):
            pool(k, rect(c0, c1, y0, y1), h + .25, .55, .6)
            if i and not k.far:
                # Where it falls: a sheet of light between two cheeks.
                board(k, (c0 + .6, y0 - .75, levels[i - 1] + .8), (c1 - c0 - 1.2, 0, 0), (0, 0, h - levels[i - 1] + .1), 4, 8 + 3, (3.4, 4.4), .2)
                less(k, 1)
                for x in (c0 - .3, c1 - .5):
                    stand(k, x, x + .8, y0 - 1.5, y0 + 1.2, levels[i - 1], h + 1.5, STONE)
        if k.far:
            for x, y, q, e in ((-36, -37, 15, 10), (28, -38, 14, 9), (-37, 30, 12, 11), (33, 27, 12, 11), (-20, -9, 12, 9)):
                h = ground(x, y)
                k.loft([(ring(x, y, q, 5, x), h - .2), (ring(x, y, q * .62, 5, x + .3), h + e)], TRIM, flags=(1,))
                less(k, -2)
                lit(k, LEAVES)
            return k.box(top[0] - 13, top[0] + 13, top[1] - 1.6, top[1] + 1.6, 73, 86, STONE, STONE)
        ways = [[(-53, -34), (-34, -37), (-16, -33), (0, -36)], [(7.4, -36), (22, -31), (36, -22), (53, -17)], [(-20, -53), (-19, -42), (-16, -33)], [(-49, -7), (-27, -19), (-12, -17), (0, -13)], [(7.4, -13), (22, -8), (40, 6), (47, 22), (46, 40)],
                [(-46, 12), (-34, 1), (-18, -4), (0, 2)], [(7.4, 2), (18, 8), (32, 20), (35, 34), (26, 44)], [(-34, 22), (-22, 13), (-8, 11), (0, 14)], [(-8, 11), (-9, 20)], [(7.4, 15), (17, 24), (14, 38), (2, 42)]]
        lay = [[c[:2] for c in curve([(*c, 0) for c in w], k.by(len(w) * 4, len(w), 2))] for w in ways]
        for i, w in enumerate(lay):
            w = [c for c in w if inside(o, *c)]
            h = ground(*w[len(w) // 2])
            ribbon(k, w, 2.3 if i % 3 else 2.8, h + .14 + .02 * (i % 3), ROOF)
        flights = []
        for i, e, f in ((0, 1, .30), (0, 2, .42), (1, 1, .30), (1, 2, .45), (2, 0, .55), (2, 2, .40), (0, 0, .5)):
            # Stairs up the walls.
            q, h = steps[i]
            a, b = q[e], q[e + 1]
            l, m = math.dist(a, b), (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
            n = ((b[1] - a[1]) / l, (a[0] - b[0]) / l)
            foot = (m[0] + n[0] * 6, m[1] + n[1] * 6)
            flights.append((foot, m))
            steps_up(k, foot, (m[0] - n[0] * .9, m[1] - n[1] * .9), 2.6, levels[i] + .2, h + .9)
        for i, y in enumerate((-36, -13, 2, 14.4)):
            # Slabs over the canal, one a little arch.
            h = levels[i] + .25
            k.beam([(-.8, y, h + .3), (1.4, y, h + 1.25), (6.0, y, h + 1.25), (8.2, y, h + .3)], 2.6, .45, STONE if i % 2 else HULL, (0, 1, 0))
        # The ring: a round of cast stone on its edge, a third of it under the ground, its crown gone; stumps of the round
        # hall it stood in.
        h = steps[2][1]
        with k.at(top[0], top[1], h + 4.6, .42), k.frame(Matrix.Rotation(PI / 2, 4, "X")):
            for a, b, m in ((-.55, 1.12, 11), (1.62, 3.72, 14)):
                k.hoop([(10.4, -1.5), (13.0, -1.9), (13.6, 0), (13.0, 1.9), (10.4, 1.5)], k.by(m, m // 3, 2), [STONE, PLATES, PLATES, STONE, HULL], a=(a, b))
        for i in range(k.by(11, 5, 0)):
            a = TAU * i / k.by(11, 5, 1) + .2
            x, y, e = top[0] + 11.5 * math.cos(a), top[1] + 11.5 * math.sin(a), (6.2, 1.4, 5.4, 6.6, 2.2, .8, 4.6, 7.0, 1.2, 3.4, 6.4)[i]
            k.loft([(ring(x, y, 1.0, 7, a), h), (ring(x, y, .75, 7, a), h + e), ([(x + .3, y)], h + e + .5)], STONE, flags=(1, 0))
            less(k, -1)
        if k.near:
            k.lathe([(9.2, h + .2), (9.2, h + .6), (8.6, h + .6)], 22, STONE, top, top=DECK)
            less(k, -2)
            for i in range(9):
                # What fell.
                a, q = r.uniform(0, TAU), r.uniform(3, 14)
                with k.at(top[0] + q * math.cos(a), top[1] + q * math.sin(a), h + .3, a), k.frame(Matrix.Rotation(r.uniform(-.4, .4), 4, "X")):
                    k.box(-r.uniform(.6, 1.5), r.uniform(.6, 1.5), -.8, .8, -.5, r.uniform(.4, 1.0), r.choice((STONE, PLATES)))
        # The wood.
        clear = [(29, -41, 12, 7.5), (-35, 37, 9, 7), (*top, 14, 13)]
        spots, count = [], k.by(178, 30, 0)
        for _ in range(count * 60):
            if len(spots) >= count:
                break
            x, y, q = r.uniform(-51, 51), r.uniform(-51, 51), r.uniform(2.3, 4.3) * k.by(1, 1.6, 1)
            if not inside(o, x, y, q * .5 + .8) or c0 - q * .7 < x < c1 + q * .7 and y < 21 or any(math.hypot((x - a) / (c + q * .5), (y - b) / (d + q * .5)) < 1 for a, b, c, d in clear):
                continue
            if min(off(w, x, y) for w in lay) < 1.2 + q * .35 or min(off(w, x, y) for w in flights) < 1.6 + q * .3 or any(math.hypot(x - a, y - b) < (q + c) * .52 for a, b, c in spots):
                continue
            spots.append((x, y, q))
            tree(k, x, y, ground(x, y) - .1, q, r, r.choice((0, 0, 0, 0, 1, 2)) if q < 2.9 else 0)
        if not k.near:
            return
        # In the clearings: a round of seats, a small house, a sheet on the grass; lamps and people on the ways.
        arc_bed(k, 29, -41, 5.2, 6.8, .4, 4.6, z + .2, .55, 9, r)
        pavilion(k, cut(-40, -31, 34, 41, 2, 0, 2, 0), 69.2, 4.4, r, PLATES, 1.2)
        for i, w in enumerate(lay):
            for j in range(1, len(w) - 1, 4):
                (x, y), (u, v) = w[j], w[j + 1]
                l = math.dist((x, y), (u, v)) or 1
                a = x + (y - v) / l * 1.8, y + (u - x) / l * 1.8
                h = ground(*a)
                k.box(a[0] - .07, a[0] + .07, a[1] - .07, a[1] + .07, h, h + 2.5, TRIM)
                less(k, 0, 1)
                k.box(a[0] - .22, a[0] + .22, a[1] - .22, a[1] + .22, h + 2.5, h + 2.8, LAMP)
                if j % 8 == 1:
                    someone(k, x, y, ground(x, y) + .1, r.uniform(0, 6), r)


def parc2(k, p, s):
    """The old wood on its hill."""
    wood_(k, p, s)
    green(k)


# ---- Towers ----

def dish(k, x, y, z, R, turn, tilt, h=2.0):
    """An ear turned to the sky, on its stand."""
    if k.far:
        return
    k.loft([(ring(x, y, R * .30, 6), z - .1), (ring(x, y, R * .16, 6), z + h)], STONE)
    less(k, -1, -2)
    with k.at(x, y, z + h, turn), k.frame(Matrix.Rotation(tilt, 4, "Y")):
        k.lathe([(0, -.1), (R * .55, R * .10), (R, R * .40), (R * .95, R * .45), (R * .5, R * .16), (0, R * .08)] if k.near else [(0, -.1), (R, R * .40), (0, R * .08)], k.by(14, 7, 4), [STONE, SHELL, HULL, SHELL, SHELL] if k.near else SHELL)
        if k.near:
            for i in range(3):
                a = i * TAU / 3
                k.bar((R * .8 * math.cos(a), R * .8 * math.sin(a), R * .3), (0, 0, R * .8), .16, .16, TRIM)
                less(k, 0, 1)
            k.lathe([(0, R * .72), (.45, R * .78), (0, R * .92)], 5, HULL)


def cabin(k, x, y, z, R, f, line=CYAN, wide=.55, rail=True):
    """A round deck of the watch: its keel, a belt, glass that leans out over what it looks at, a flat brim, a roof."""
    n = k.by(24, 9, 5)
    if k.far:
        k.lathe([(R * .96, z - 2), (R, z + f + 4)], n, BANDS, (x, y), top=ROOF, flags=(0,))
        return less(k, -2)
    if k.near:
        prof = [(R * wide, z - 5), (R - 3.4, z - .6), (R - .4, z), (R, z + .7), (R, z + 1.9), (R - .6, z + 2.0), (R - 3.0, z + 2.0), (R - 1.0, z + 2.0 + f), (R + .1, z + 2.4 + f), (R + .1, z + 3.1 + f), (R - 1.4, z + 3.8 + f), (R - 3.8, z + 3.8 + f), (R - 3.8, z + 3.3 + f)]
        k.lathe(prof, n, [SHELL, SHELL, STONE, HULL if line == AMBER else STONE, STONE, DECK, BANDS, SHELL, STONE, SHELL, SHELL, STONE], (x, y), top=ROOF)
    else:
        k.lathe([(R * wide, z - 5), (R - .4, z), (R, z + 2), (R - 2.4, z + 2.2), (R - 1, z + 2.2 + f), (R, z + 3.6 + f)], n, [SHELL, STONE, SHELL, BANDS, STONE], (x, y), top=ROOF)
    less(k, -2)
    halo(k, R, z + 1.2, n, k.by(.16, .3, .4), line, (x, y))


def vigie(k, p, s):
    """The watch over the port: rounds of glass one over the other, each narrower than the last and a little to one
    side of it, held between three petals; ears at every height, pads at the foot, a globe and a mast at the top."""
    r, t = random.Random(s * 29 + 507), 260.0
    o = cut(-41.4, 41.4, -41.4, 41.4, 10, 14, 10, 14)
    gorge(k, o, 48, t, 1, body=True)
    up = cut(-37, 37, -37, 37, 13, 18, 13, 18)
    tiers = [(68, 30.5, 8), (86, 29.5, 8), (104, 28, 8), (134, 24, 12), (156, 22, 8), (184, 17.5, 8), (200, 16, 8), (222, 11.5, 8)]
    if k.far:
        tiers = [(68, 30, 44), (134, 24, 30), (184, 17, 20), (222, 11.5, 8)]
    way = lambda z: (4.0 * ((z - 60) / 170) ** 1.4 if z > 60 else 0, 0)
    with laid(k):
        k.loft([(up, 47.8), (up, 57), (grown(up, .6), 58), (grown(up, .6), 60), (up, 60.4)] if k.near else [(coarse(up) if k.far else up, 47.8), (coarse(up) if k.far else up, 60)], [PIERS, STONE, STONE, STONE] if k.near else PIERS, ROOF, TRIM)
        less(k, -2)
        n = k.by(18, 8, 4)
        # The stem, seen between the rounds.
        zs = [59.8, 100, 150, 190, 236] if not k.far else [59.8, 236]
        k.loft([([(way(z)[0] + a, b) for a, b in ring(0, 0, lerp(17, 5.5, (z - 60) / 176), n)], z) for z in zs], PIERS, STONE, TRIM, (1,))
        less(k, -2)
        for i, (z, R, f) in enumerate(tiers):
            cabin(k, *way(z), z, R, f, (CYAN, WARM, CYAN, AMBER, CYAN, WARM, CYAN, AMBER)[i], .5)
        x, y = way(236)
        # On its head: a globe that listens, a bar that turns, the mast.
        k.lathe([(3.0, 234), (3.6, 238), (5.4, 241), (5.8, 244), (4.6, 247.6), (0, 249.6)] if k.near else [(4, 234), (5.6, 243), (0, 249.6)], k.by(14, 7, 4), SHELL, (x, y))
        less(k, -1)
        k.loft([(ring(x + 1, y, .7, 5), 248), (ring(x + 1, y, .2, 5), 259)], TRIM)
        less(k, -1, -2)
        if not k.far:
            k.box(x + .6, x + 1.4, y - .4, y + .4, 258.6, 259.4, ENGINE)
            lit(k, 5)
            with k.at(x - 6.5, y, 236, .7):
                k.box(-.3, .3, -.3, .3, -2, 3.4, TRIM)
                k.box(-.5, .5, -4.4, 4.4, 3.2, 4.6, HULL)
    for i, (a, h) in enumerate(((PI + .5, 247), (-.75, 206), (PI / 2 + .1, 158))[:k.by(3, 3, 2)]):
        f = h / 247
        c = [(46, 37.5, 26, 9), (72, 36.5, 25, 8.5), (110 * (.7 + .3 * f), 33.5, 21, 7), (h * .66, 27.5, 15.5, 5.6), (h * .86, 20, 8.5, 3.8), (h, 13.4 if i else 9.5, 1, 1.2)]
        claw(k, a, c, 7, (-.16, .16) if i == 0 else None, BANDS, SHELL, steps=(18, 7, 3), bow=.4, hollow=.25, slits=[(.6, COLD, 64, h * .86)] if not k.far else [], armour=(r, 3, 62, h * .5) if k.near else None)
    with laid(k):
        if k.far:
            return
        # Ears on the brims.
        for i, a, R, q in ((2, -2.2, 3.4, .7), (2, .9, 2.8, 1.0), (4, 2.9, 2.8, .6), (4, -1.6, 2.4, .9), (6, 1.4, 2.2, .8), (0, 2.6, 3.6, .8), (0, -.2, 3.0, .5)):
            z, S, f = tiers[i]
            x, y = way(z)
            dish(k, x + (S - 5.4) * math.cos(a), y + (S - 5.4) * math.sin(a), z + f + 3.4, R, a, q, 2.2)
        for x, y, z, q, w in ((28.5, 25, 66, 8.4, 0), (-27, -28.5, 64.5, 7.2, 1), (31, -30, 53.4, 8.2, 2)):
            pad(k, x, y, z, q, w, z - (60 if w < 2 else 48))
        craft(k, 28.5, 25, 66, 9.5, 5.6, .7, 2)
        bed(k, [(-34, 8), (-26, 6), (-20, 24), (-25, 32), (-34, 22)], 60, r, .9, 6, 4, (1.6, 2.6))
        bed(k, [(8, -34), (20, -34), (19, -26), (6, -27)], 60, r, .9, 4, 3, (1.6, 2.4))
        street(k, o, 8, 42, r, 5, (AMBER, CYAN))
        aerials(k, 20, -31, 60, 22, r)
        if not k.near:
            return
        life(k, up, 60, r, 16)
        for i, (z, R, f) in enumerate(tiers):
            # Blades that keep the sun off, fins between the rounds, those who look out.
            x, y = way(z)
            for j in range(12):
                a = TAU * (j + .5) / 12
                u, v = math.cos(a), math.sin(a)
                k.bar((x + (R - 2.9) * u, y + (R - 2.9) * v, z + 1.9), (x + (R - .9) * u, y + (R - .9) * v, z + 2.2 + f), .22, .5, STONE)
                less(k, 0, 1)
            for j in range(3):
                a = r.uniform(0, TAU)
                someone(k, x + (R - 1.8) * math.cos(a), y + (R - 1.8) * math.sin(a), z + 2, a, r)
        for i in range(3):
            a = i * TAU / 3 + 1.2
            k.pipe([(21 * math.cos(a), 21 * math.sin(a), 60), (17 * math.cos(a) + 1, 17 * math.sin(a), 132)], .5, 5, (HULL, SHELL, TRIM)[i])
            less(k, -1, -2)


def cooler(k, x, y, z, R, h, r, n=24, line=WARM):
    """A tower that breathes: a waist, a lip just turned out, ribs from the foot to the lip, air let in under it between
    leaning struts; inside, the light of what rises."""
    H = h - z
    q = lambda f: R * math.sqrt(.34 + .66 * ((.80 - f) / .80) ** 2)
    n = k.by(n, 12, 7)
    fs = k.by((.07, .16, .28, .42, .56, .68, .80, .92, 1), (.07, .3, .55, .8, 1), (0, .45, 1))  # shares of its height
    top = q(1)
    prof = [(q(f), z + H * f) for f in fs]
    if k.far:
        k.lathe([(prof[0][0], z - .2)] + prof[1:], n, [SHELL, STONE], (x, y), top=TRIM)
        return less(k, -2)
    k.lathe([(q(0) - 5, z - .1), (q(.06) - 5, z + H * .07)], n, BANDS, (x, y))
    less(k, -1, -2)
    prof += [(top + .7, h + .1), (top + .7, h + 1.3), (top - 1.4, h + 1.3), (top - 3.5, h - H * .10), (top - 3.8, h - H * .14)] if k.near else [(top - 2, h), (top - 3, h - H * .12)]
    mats = [SHELL] * (len(fs) - 1)
    if k.near:
        mats[4], mats[7] = HULL, PLATES
    k.lathe(prof, n, mats + ([STONE, STONE, STONE, STONE, TRIM] if k.near else [STONE, TRIM]), (x, y), top=ENGINE)
    s = k.heaps[k.into][-1]
    lit(k, CORE + (1 if line == WARM else 0), len(s.f) - 1)
    m = k.by(n, 8, 0)
    for i in range(m):
        a = TAU * i / m
        u, v = math.cos(a), math.sin(a)
        # (Every other one: between them the shell shows.)
        g = fs[::k.by(1, 2, 1)]
        if i % 2 == 0:
            k.beam([(x + (q(f) + .3) * u, y + (q(f) + .3) * v, z + H * f) for f in g], 1.6 if k.near else 1.8, 1.4, STONE, (-v, u, 0))
        for e in (-1, 1) if k.near else ():
            # Its struts, two by two.
            b = a + e * PI / m
            k.bar((x + (q(0) + 1) * u, y + (q(0) + 1) * v, z - .1), (x + q(.07) * math.cos(b), y + q(.07) * math.sin(b), z + H * .075), 1.3, 1.3, STONE)
            less(k, 0, 1)
    for f, c in ((.075, line), (.995, COLD)):
        halo(k, q(f) + .3, z + H * f, n, k.by(.4, .6, .8), c, (x, y))
    if k.near:
        a = r.uniform(0, 6)
        for i in range(8):
            f, g = [lerp(.08, .97, (i + e) / 8) for e in (0, 1)]
            k.bar((x + (q(f) + 1.4) * math.cos(a), y + (q(f) + 1.4) * math.sin(a), z + H * f), (x + (q(g) + 1.4) * math.cos(a), y + (q(g) + 1.4) * math.sin(a), z + H * g), 1.2, .5, TRIM)
            less(k, 0, 1)


def centrale(k, p, s):
    """The power plant: three towers that breathe, none of a height; the round hall of the fire under its shell, in a
    hoop; long halls where it turns; mains as thick as a house, yards of coils, pools, a belt of trees round it all."""
    r, t, z = random.Random(s * 31 + 508), 230.0, 40
    o = cut(-114, 114, -114, 114, 20, 30, 20, 30)
    gorge(k, o, z, t, 2, body=True)
    with laid(k):
        cooler(k, -56, -50, z, 49, 226, r, 28)
        cooler(k, 58, -62, z, 37, 172, r, 24, CYAN)
        cooler(k, -72, 60, z, 31, 138, r, 20)
        # The hall of the fire.
        x, y = 48, 46
        n = k.by(36, 16, 6)
        k.lathe([(48, z - .1), (48, z + 10), (50, z + 12), (50, z + 16), (47, z + 18), (45, z + 18), (45, z + 30), (47, z + 32), (47, z + 35), (43, z + 37)] if k.near else [(48, z - .1), (50, z + 16), (45, z + 18), (45, z + 36)] if not k.far else [(49, z - .1), (45, z + 36)], n, [PIERS, STONE, STONE, STONE, ROOF, BANDS, STONE, HULL, STONE] if k.near else [PIERS, STONE, BANDS] if not k.far else PIERS, (x, y), top=ROOF)
        less(k, -2)
        m = k.by(8, 4, 2)
        k.lathe([(40 * math.cos(PI / 2 * j / m * .9), z + 35.5 + 38 * math.sin(PI / 2 * j / m * .9)) for j in range(m + 1)], n, SHELL, (x, y), top=STONE)
        less(k, -2)
        if k.far:
            k.box(-24, -2, 20, 108, z - .1, z + 24, BANDS, SHELL)
            return less(k, 0)
        halo(k, 47, z + 33.4, n, k.by(.4, .5, .6), AMBER, (x, y))
        k.lathe([(6, z + 70), (7, z + 78), (5, z + 80), (4, z + 96), (0, z + 99)], k.by(16, 8, 4), [STONE, HULL, ENGINE, STONE], (x, y))
        less(k, -1)
        w = k.by(16, 8, 4)
        lit(k, CORE + 1, *range(2 * w, 3 * w))
        hoop_of(k, x, y, z + 62, 38, 2.4, 40, SHELL, AMBER)
        for i in range(k.by(10, 6, 0)):
            a = TAU * i / k.by(10, 6, 1)
            u, v = math.cos(a), math.sin(a)
            k.beam([(x + (q + .3) * u, y + (q + .3) * v, h) for q, h in [(40 * math.cos(PI / 2 * j / 6 * .9), z + 35.5 + 38 * math.sin(PI / 2 * j / 6 * .9)) for j in range(0, 7, k.by(1, 2, 3))]], 1.4, 1.4, STONE, (-v, u, 0))
            if i % 2 == 0:
                k.bar((x + 47 * u, y + 47 * v, z + 34), (x + 38 * u, y + 38 * v, z + 61), 1.8, 1.8, STONE)
        # The long halls where it turns.
        with k.at(-13, 66, 0, PI / 2):
            vault(k, -44, 42, 0, 26, z, r, 1, 8)
        with k.at(0, 0):
            vault(k, 10, 104, -11, 20, z, r, 3, 9)
        # Mains, from the fire to the halls and the towers.
        for i, w in enumerate(([(2, 45), (-4, 45)], [(30, 4), (30, -2)], [(8, 30), (-8, 10), (-28, -8)], [(66, 0), (70, -26)], [(8, 62), (-30, 88), (-44, 78)])):
            a, b = w[0], w[-1]
            for e in (-1.9, 1.9) if k.near else (0,):
                d = math.atan2(b[1] - a[1], b[0] - a[0]) + PI / 2
                g = [(q[0] + e * math.cos(d), q[1] + e * math.sin(d), z + 7 + 2 * (i == 2)) for q in w]
                k.pipe([(*g[0][:2], z + 7 + 2 * (i == 2))] + g[1:] if len(g) > 1 else g, 1.5 if k.near else 2.6, k.by(8, 5, 3), (SHELL, HULL)[e > 0])
                less(k, -1, -2)
            for q in w[1:-1] if k.near else ():
                stand(k, q[0] - 3, q[0] + 3, q[1] - 1, q[1] + 1, z, z + 6, STONE)
        # Water at the feet of the towers.
        pool(k, cut(-6, 14, -104, -30, 6, 6, 6, 6), z, 1.2, 1.0)
        pool(k, cut(-108, -98 + 8, 2, 22, 4, 4, 4, 4), z, 1.2, 1.0)
        for i, q in enumerate((cut(-34, -12, -110, -100, 3), cut(98, 110, -84, -30, 4), cut(100, 110, -24, 4, 3), cut(-110, -102, 40, 82, 3), cut(-60, -34, 98, 110, 4), cut(4, 40, 100, 110, 4), cut(-104, -88, 98, 106, 3), cut(98, 110, 62, 84, 4))):
            bed(k, q, z, r, 1.0, (3, 7, 4, 6, 4, 6, 3, 4)[i], 0, (3.2, 5.0))
        # The yard of coils, its bars and strings.
        for i in range(k.by(4, 2, 0)):
            for j in range(k.by(3, 1, 0)):
                u, v = -92 + 11 * i * k.by(1, 2, 1), 8 + 8 * j + (0 if i < 3 else 3)
                if math.hypot(u + 72, v - 60) < 34 or math.hypot(u + 56, v + 50) < 51:
                    continue
                stand(k, u - 3, u + 3, v - 2, v + 2, z, z + 3.6, (MACHINE, HULL, STONE)[(i + j) % 3], PLATES)
                for e in (-1.8, 0, 1.8) if k.near else ():
                    k.lathe([(.5, z + 3.5), (.8, z + 4.3), (.4, z + 4.8), (.7, z + 5.5), (.2, z + 6.8)], 6, STONE, (u + e, v))
                    less(k, -1, -2)
        for u, v, q in ((96, 96, 30), (-40, 24, 26), (92, -4 + 20, 22)):
            lights(k, u, v, z, q, r.uniform(0, 6))
        teeth(k, (76, 104, 92, 106), z, 3.4, 3, 2)
        crane(k, 4, 6, z, 40, 34, 1.2, r)
        street(k, o, 6, 34, r, 1.3, (AMBER, WARM))
        life(k, o, z, r, 14)


def hull_of(p):
    """The outline round a few points."""
    p = sorted(set(p))
    def half(q):
        out = []
        for c in q:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (c[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (c[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(c)
        return out[:-1]
    return half(p) + half(p[::-1])


def stack_(k, x, y, R, z, h, r, line=AMBER, bands=3):
    """A stack: its foot in a boot, pale to where the paint begins, bands at its head, a lip; a ladder, galleries."""
    q = lambda e: R * lerp(1, .74, (e - z) / (h - z))
    n = k.by(16, 7, 4)
    if k.far:
        k.lathe([(R * 1.1, z - .2), (q(h - 40), h - 40), (q(h), h)] if h > 260 else [(R * 1.1, z - .2), (q(h), h)], n, [SHELL, HULL] if h > 260 else SHELL, (x, y), top=TRIM)
        return less(k, -2)
    e, prof, mats = 7.0, [(R * 1.3, z - .1), (R * 1.3, z + 14), (R, z + 22)], [PLATES, STONE]
    for i in range(bands if k.near else 1):
        w = e if k.near else 5 * e
        a = h - (2 * bands - 1) * e + 2 * e * i
        prof += [(q(a), a), (q(a + w), a + w)]
        mats += [SHELL, HULL]
    if prof[-1][1] < h - .1:
        prof.append((q(h), h))
        mats.append(SHELL)
    prof += [(q(h) * 1.05, h - .1 + .2), (q(h) * 1.05, h + 1.4), (q(h) * .84, h + 1.4), (q(h) * .8, h - 3)] if k.near else [(q(h) * .8, h)]
    k.lathe(prof, n, mats + ([STONE, STONE, STONE, TRIM] if k.near else [TRIM]), (x, y), top=ENGINE)
    lit(k, CORE + 1, -1)
    less(k, -2)
    if not k.near:
        return
    a = math.atan2(y, x) + r.uniform(-.5, .5)
    u, v = math.cos(a), math.sin(a)
    k.bar((x + (R + .7) * u, y + (R + .7) * v, z + 20), (x + (q(h) + .7) * u, y + (q(h) + .7) * v, h - 4), .9, .5, TRIM)
    less(k, 0, 1)
    k.lathe([(R * 1.3 + .1, z + 9), (R * 1.3 + 1, z + 9.6), (R * 1.3 + .1, z + 10.4)], n, HULL, (x, y))
    less(k, -1, -2)
    for i in range(3):
        e = h - 5 - (h - z) * .17 * i
        k.lathe([(q(e), e - .8), (q(e) + 1.5, e), (q(e) + 1.5, e + 1.1), (q(e) + 1.3, e + 1.1), (q(e) + 1.3, e + .1)], n, [STONE, TRIM, TRIM, TRIM], (x, y), top=DECK)
        less(k, -2)
    b = a + 2.2
    tube(k, (x + (R + .1) * math.cos(b), y + (R + .1) * math.sin(b), z + 24), (x + (q(h) + .1) * math.cos(b), y + (q(h) + .1) * math.sin(b), h - bands * 14), .22, line)


def cheminees(k, p, s):
    """The works with its bundle of stacks: eight, the tallest in the middle, tied together floor by floor; ducts that
    come up to them out of the halls, petals that hold their feet."""
    r, t, z = random.Random(s * 37 + 509), 420.0, 46
    o = cut(-E, E, -E, E, 8, 14, 8, 14)
    gorge(k, o, z, t, 3, body=True)
    stacks = [(0, 2, 9.0, 418), (-17, -8, 8.0, 356), (16, -11, 7.6, 306), (-11, 20, 7.4, 268), (17, 14, 7.0, 226), (0, -25, 6.6, 188), (-30, 9, 6.0, 152), (32, 2, 6.0, 128)]
    if k.far:
        stacks = [(x * .95, y * .95, R * 1.2, h) for x, y, R, h in stacks[:5] + stacks[6:7]]
    for i in range(k.by(5, 5, 2)):
        # Petals at the foot, from which the bundle comes up.
        a, h = i * TAU / k.by(5, 5, 2) + .5, (142, 108, 128, 98, 118)[i]
        claw(k, a, [(z - 1, 43, 17, 5), (62, 42, 16, 5), (h * .72, 37, 11.5, 4), (h * .92, 32, 5, 2.4), (h, 29.5, .8, 1)], 6, (-.18, .18) if i == 0 else None, PIERS, SHELL, steps=(9, 4, 2), bow=.4, hollow=.2)
    with laid(k):
        for i, (x, y, R, h) in enumerate(stacks):
            stack_(k, x, y, R, z, h - 1.5, r, (AMBER, COLD, AMBER)[i % 3], 3 if i < 5 else 2)
        if k.far:
            k.box(-50, -20, -50, -22, z - .1, 68, BANDS, SHELL)
            less(k, 0)
            k.box(14, 50, 26, 50, z - .1, 62, PIERS, ROOF)
            return less(k, 0)
        # Floors that tie them.
        for i, e in enumerate((84, 118, 150, 184, 222, 262)):
            here = [(x, y, R) for x, y, R, h in stacks if h > e + 6]
            if len(here) < 3:
                here = here + [(0, 14, 5)]
            g = hull_of([(round(x + (R + 2.4) * math.cos(TAU * j / 8 + .2), 3), round(y + (R + 2.4) * math.sin(TAU * j / 8 + .2), 3)) for x, y, R in here for j in range(k.by(8, 5, 4))])
            slab(k, g, e - 2.2, e, STONE, DECK, .4, 1.2, True)
            if k.near:
                kerb(k, grown(g, -.2), e, .25, 1.1, HULL if i % 2 else STONE)
                for a, b in zip(g, g[1:] + g[:1]):
                    if math.dist(a, b) > 9:
                        tube(k, (*a, e - 1.0), (*b, e - 1.0), .2, WARM)
                for j in range(3):
                    x, y, R = here[j % len(here)]
                    a = r.uniform(0, 6)
                    u, v = x + (R + 1.6) * math.cos(a), y + (R + 1.6) * math.sin(a)
                    if inside(g, u, v, 1.4):
                        stand(k, u - 1, u + 1, v - 1, v + 1, e, e + 2.4, (PLATES, HULL, MACHINE)[j])
        # Halls round their feet, and the ducts.
        halls = [(cut(-50, -21, -50, -22, 6, 0, 4, 0), 66, 0), (cut(14, 50, 27, 50, 0, 3, 6, 0), 62, 2), (cut(18, 50, -50, -24, 0, 6, 0, 3), 58, 3)]
        for q, h, how in halls:
            wing(k, q, z - .2, h, how, r=r, trails=(0,))
        teeth(k, (17, 47, 29.5, 47), 62, 3.2, 4, 2)
        for i, w in enumerate(([(-30, -24, 58), (-24, -16, 58), (-19, -10, 62)], [(-40, -36, 65), (-40, -36, 78), (-31, 3, 78), (-31, 7, 74)], [(26, 36, 61), (26, 36, 80), (18, 17, 80)], [(34, -36, 57), (34, -36, 74), (18, -14, 74)], [(20, -46, 52), (6, -46, 52), (1, -28, 60)], [(38, 40, 61), (38, 40, 72), (32, 5, 72)])):
            k.pipe(w, k.by(2.4, 2.4, 2) * (1 if i < 4 else .8), k.by(9, 5, 3), (SHELL, HULL, PLATES)[i % 3])
            less(k, -1, -2)
            if k.near:
                for a, b in zip(w, w[1:]):
                    for f in (.3, .7):
                        c = [lerp(a[j], b[j], f) for j in range(3)]
                        d = (Vector(b) - Vector(a)).normalized() * .5
                        k.bar(tuple(Vector(c) - d), tuple(Vector(c) + d), 5.4 * (1 if i < 4 else .8), 5.4 * (1 if i < 4 else .8), STONE)
        for i in range(k.by(4, 2, 0)):
            vat(k, -44 + 9 * i * k.by(1, 2, 1), 45, z, 4.0, 13 + 3 * (i % 2), r, 1 + i % 2, HULL if i % 2 else STONE)
        bed(k, cut(-50, -40, 14, 37, 3), z, r, .9, 7, 4, (1.8, 2.8))
        bed(k, cut(-16, 12, -50, -39, 3), z, r, .9, 7, 4, (1.8, 2.8))
        crane(k, 46, -8, z, 32, 22, 2.6, r)
        street(k, o, 6, 40, r, 4, (AMBER, FLAME))
        life(k, o, z, r, 16)


def bell(k, x, y, z, R, mat=HULL):
    """A bell that hangs: z where its lip is."""
    k.lathe([(R, z), (R * .98, z + R * .16), (R * .70, z + R * .70), (R * .56, z + R * 1.35), (R * .30, z + R * 1.7), (0, z + R * 1.8)] if k.near else [(R, z), (R * .6, z + R), (0, z + R * 1.8)], k.by(14, 7, 4), mat, (x, y))
    less(k, -1)


def campanile(k, p, s):
    """The bells of the seat of power: a shaft in three stages, each drawn in from the one below, between four ribs that
    run in one line from the ground to the point; the bells hang in the open between them, over a light."""
    r, t = random.Random(s * 41 + 510), 380.0
    o = cut(-36, 36, -36, 36, 8, 8, 8, 8)
    gorge(k, o, 52, t, 0, body=True)
    stages = [(66, 150, 21.5, 19.8), (150, 216, 16.6, 15.2), (216, 266, 12.8, 11.6)]
    R = lambda z: next(lerp(a[1], b[1], (z - a[0]) / (b[0] - a[0])) for a, b in zip(WAY, WAY[1:]) if z <= b[0] + 1e-6)
    WAY = [(40, 45), (66, 39.5), (110, 33.5), (150, 29), (216, 22), (266, 17), (300, 14), (326, 8.6), (346, 3.6), (352, 2.2)]
    low = cut(-31, 31, -31, 31, 9, 9, 9, 9)
    with laid(k):
        k.loft([(low, 51.8), (low, 61), (grown(low, 1), 62.4), (grown(low, 1), 65), (low, 66)] if k.near else [(coarse(low) if k.far else low, 51.8), (coarse(low) if k.far else low, 66)], [PIERS, STONE, STONE, STONE] if k.near else PIERS, ROOF, TRIM)
        less(k, -2)
        for i, (z0, z1, w0, w1) in enumerate(stages):
            c = 4.5 - i
            q0, q1 = cut(-w0, w0, -w0, w0, c, c, c, c), cut(-w1, w1, -w1, w1, c, c, c, c)
            at = lambda f, e=0.0: [(lerp(a[0], b[0], f) * (1 + e / w0), lerp(a[1], b[1], f) * (1 + e / w0)) for a, b in zip(q0, q1)]
            if k.far:
                k.loft([(square_(0, 0, 2 * w0), z0 - .2), (square_(0, 0, 2 * w1), z1)], (PIERS, SHELL, PIERS)[i], ROOF, TRIM)
                less(k, -2)
                continue
            f = lambda z: (z - z0) / (z1 - z0)
            if k.near:
                k.loft([(at(0, .9), z0 - .2), (at(0, .9), z0 + 5), (at(f(z0 + 6)), z0 + 6), (at(f(z1 - 15)), z1 - 15), (at(f(z1 - 14), 1.1), z1 - 13.4), (at(f(z1 - 14), 1.1), z1 - 12), (at(f(z1 - 11)), z1 - 11), (at(f(z1 - 5)), z1 - 5), (at(1, 1.6), z1 - 2.6), (at(1, 1.6), z1 - .5), (at(1, 1.1), z1)], [STONE, STONE, PIERS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE], ROOF, TRIM)
            else:
                k.loft([(at(0), z0 - .2), (at(f(z1 - 6)), z1 - 6), (at(1, 1.5), z1 - 2.4), (at(1, 1.5), z1)], [PIERS, STONE, STONE], ROOF, TRIM)
            less(k, -2)
            for a in range(4):
                with k.at(0, 0, 0, a * PI / 2):
                    # On each face: slender piers, the middle one of ochre on the front and the back.
                    m = (5, 4, 3)[i] if k.near else 1
                    for j in range(-(m // 2), m // 2 + 1) if m % 2 else [e + .5 for e in range(-(m // 2), m // 2)]:
                        x = j * (2 * w0 - 2 * c) / (m + .3) if m > 1 else 0
                        k.bar((x, -w0 - .1, z0 + 5), (x * w1 / w0, -w1 - .1, z1 - 14), 1.5 if j else 2.2, 1.2, HULL if j == 0 and a % 2 == 0 else SHELL)
                        less(k, 0, 1)
                    if k.near:
                        for j in range(int((z1 - z0 - 26) / 12)):
                            e = z0 + 13 + 12 * j
                            w = lerp(w0, w1, f(e))
                            k.box(-w + c, w - c, -w - .55, -w + .2, e - .5, e + .5, STONE)
                            less(k, 0)
                        # A balcony, leaves over it.
                        with k.wall((-w1 * .5, -w1 - .2), (w1 * .5, -w1 - .2)):
                            k.box(0, w1, z1 - 15.4, z1 - 14.4, 0, 2.6, STONE, DECK)
                            k.box(0, w1, z1 - 14.4, z1 - 13.4, 2.3, 2.6, PLATES)
                        trail(k, (-w1 * .5, -w1 - 2.8), (w1 * .5, -w1 - 2.8), z1 - 13.8, 2.6, r)
                    if i < 2:
                        # What each step bears: a bed on every side.
                        w, d = w1, stages[i + 1][2] + 1.2
                        bed(k, [(-w * .55, -w), (w * .55, -w), (w * .5, -d), (-w * .5, -d)], z1, r, .6, 2, 2, (1.0, 1.6)) if k.near else None
        # The chamber of the bells: a floor, a light, posts, the bells, a crown of shell over them.
        if k.far:
            k.loft([(square_(0, 0, 17), 265.8), (square_(0, 0, 16), 302), (square_(0, 0, 7), 332), ([(0, 0)], 379)], [ENGINE, SHELL, SHELL], TRIM, TRIM)
            less(k, -1)
            lit(k, CORE + 1, 0, 1, 2, 3)
        else:
            n = k.by(12, 8, 4)
            k.lathe([(4.6, 265.8), (3.2, 270), (2.4, 300)], n, ENGINE)
            less(k, -1, -2)
            lit(k, CORE + 1)
            for i in range(k.by(8, 4, 0)):
                a = TAU * i / k.by(8, 4, 1) + PI / 8 * k.by(1, 0, 0)
                k.bar((10 * math.cos(a), 10 * math.sin(a), 265.8), (9 * math.cos(a), 9 * math.sin(a), 299), 1.3, 1.3, SHELL)
                less(k, 0, 1)
            for i in range(4):
                a = i * PI / 2
                bell(k, 6.6 * math.cos(a), 6.6 * math.sin(a), (281, 285, 283, 287)[i], (3.4, 2.6, 3.0, 2.2)[i])
                if k.near:
                    k.box(6.6 * math.cos(a) - .15, 6.6 * math.cos(a) + .15, 6.6 * math.sin(a) - .15, 6.6 * math.sin(a) + .15, 284, 299, TRIM)
                    less(k, 0, 1)
            n = k.by(16, 8, 4)
            k.lathe([(10.6, 298), (12.6, 300), (12.6, 302.4), (10.8, 304), (9.4, 313), (6.2, 323), (3.2, 332), (2.4, 340), (1.2, 352), (0, 379)] if k.near else [(10.6, 298), (12.4, 301), (9, 313), (3, 334), (0, 379)], n, [STONE, STONE, HULL, SHELL, SHELL, SHELL, STONE, HULL, TRIM] if k.near else [STONE, SHELL, SHELL, STONE], top=TRIM)
            less(k, -1)
            for e, q in ((301.2, 12.6), (66.5, 0)):
                halo(k, q, e, n, k.by(.25, .35, .5), WARM) if q else None
    # The four ribs.
    zs = k.by([40, 53, 66, 88, 110, 130, 150, 172, 194, 216, 241, 266, 284, 300, 314, 326, 337, 346, 352], [40, 66, 110, 150, 216, 266, 300, 326, 352], [40, 150, 300, 350])
    for i in range(4):
        a = PI / 4 + i * PI / 2
        u, v = math.cos(a), math.sin(a)
        with laid(k):
            g = [lerp(6.4, 1.2, (z - 40) / 312) for z in zs]
            k.beam([((R(z) - h / 2) * u, (R(z) - h / 2) * v, z) for z, h in zip(zs, g)], k.by(2.6, 2.8, 3.2), g, SHELL, (-v, u, 0))
            if k.far:
                less(k, -1, -2)
                continue
            e = zs[2:-3]
            for z0, z1 in zip(e, e[1:]):
                tube(k, ((R(z0) + .15) * u, (R(z0) + .15) * v, z0), ((R(z1) + .15) * u, (R(z1) + .15) * v, z1), k.by(.22, .35, .5), COLD) if i % 2 == 0 or k.near else None
            for z in (150, 216, 266) if k.near else ():
                # Where they touch the shaft.
                q = R(z) - lerp(6.4, 1.2, (z - 40) / 312)
                k.bar(((q + .5) * u, (q + .5) * v, z - 3), ((q - 7) * u, (q - 7) * v, z - 3), 1.6, 2.2, STONE)
                less(k, 0, 1)
    with laid(k):
        if k.far:
            return
        street(k, o, 6, 46, r, 5, (WARM, COLD))
        for a in range(4):
            with k.at(0, 0, 0, a * PI / 2):
                bed(k, [(-16, -29.5), (-6, -29.5), (-6, -24), (-16, -24)], 66, r, .7, 3, 3, (1.2, 2.0))
                bed(k, [(6, -29.5), (16, -29.5), (16, -24), (6, -24)], 66, r, .7, 3, 3, (1.2, 2.0))
        if k.near:
            life(k, low, 66, r, 10, 1.5)


# ---- The mountain of homes ----

PEAKS = ((-18, 12, 280, 112), (46, -40, 186, 78), (-56, -58, 156, 66), (46, 58, 172, 66), (-68, 64, 142, 58), (78, 10, 128, 52))  # place, height, how far its slopes go
LANES = ([(-116, -24), (-74, -14), (-38, -34), (-8, -52), (6, -84), (4, -116)], [(116, 26), (82, 34), (44, 14), (22, 26), (12, 60), (18, 116)], [(44, 14), (26, -8), (8, -26), (-8, -52)])


def ruche(k, p, s):
    """The mountain of homes: cells of six sides by the hundred, heaped up to one high top and five lower ones, every
    roof somebody's garden; lanes cut through it down to the ground, a hollow where it opens on the sky, ways across."""
    r, t, z = random.Random(s * 43 + 511), 290.0, 64
    o = cut(-112, 112, -112, 112, 34, 22, 34, 22)
    gorge(k, o, z, t, 3, body=True)
    if k.far:
        with laid(k):
            for x, y, R, h, m, top in ((-14, 10, 108, 112, BANDS, STONE), (-18, 14, 76, 168, PIERS, ROOF), (-18, 13, 47, 222, BANDS, STONE), (-18, 12, 24, 278, BANDS, ROOF), (46, -38, 58, 132, PIERS, ROOF), (44, -36, 30, 188, BANDS, STONE), (-54, -58, 46, 142, BANDS, ROOF), (44, 58, 48, 156, BANDS, STONE), (76, 12, 32, 120, PIERS, ROOF)):
                k.loft([([(max(-111, min(111, u)), max(-111, min(111, v))) for u, v in ring(x, y, R, 5 if R > 40 else 4, .4 + x)], z - .2), ([(max(-111, min(111, u)), max(-111, min(111, v))) for u, v in ring(x, y, R * (.76 if R > 44 else .9), 5 if R > 40 else 4, .4 + x)], h)], m, top, TRIM)
                less(k, -2)
        return
    R = k.by(8.8, 13.6, 0)
    dx, dy = 1.5 * R, math.sqrt(3) * R
    cells, m = {}, int(118 / dx)

    def tall(x, y):
        h = max(top - (top - 74) * (math.hypot(x - u, y - v) / f) ** 1.12 for u, v, top, f in PEAKS)
        lane = min(off(w, x, y) for w in LANES)
        if lane < 7.6 * k.by(1, .8, 1):
            return 0
        # (Down to the lanes and to the streets round it in steps.)
        h = min(h, 76 + 2.9 * (lane - 6)) if lane < 40 else h
        e = min(((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / math.dist((ax, ay), (bx, by)) for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]))
        h = min(h, 64 + 2.3 * e)
        q = math.hypot(x - 6, y - 14)
        return min(h, 118 + 3 * q) if q < 13 else h
    for i in range(-m, m + 1):
        for j in range(-int(118 / dy) - 1, int(118 / dy) + 2):
            x, y = dx * i, dy * (j + .5 * (i % 2))
            c = ring(x, y, R, 6)
            h = tall(x, y)
            if h and not k.near:
                # (A broad cell is as high as the highest of the small ones it stands for.)
                h = max(h, *(tall(*q) for q in ring(x, y, R * .55, 6)))
            if h > z + 3 and all(inside(o, *q, 1.5) for q in c):
                cells[i, j] = (x, y, 4 * round((h + r.uniform(-4, 6)) / 4) + .35 * ((i + 2 * j) % 3))
    top = max(h for *_, h in cells.values())
    side = lambda i, j: ((i + 1, j + i % 2), (i, j + 1), (i - 1, j + i % 2), (i - 1, j - 1 + i % 2), (i, j - 1), (i + 1, j - 1 + i % 2))
    with laid(k):
        for (i, j), (x, y, h) in cells.items():
            c, lip, inn = ring(x, y, R, 6), ring(x, y, R + .75, 6), ring(x, y, R - .5, 6)
            near = [cells.get(q, (0, 0, z))[2] for q in side(i, j)]
            v, f = [], []
            wall, edge = r.choice((BANDS, BANDS, PIERS, PIERS, PIERS, PLATES, PLATES)), r.choice((STONE, STONE, SHELL, SHELL, SHELL, SHELL, HULL))
            def face(m, *q):
                f.append((tuple(range(len(v), len(v) + len(q))), m))
                v.extend(q)
            for e in range(6):
                a, b = e, (e + 1) % 6
                if near[e] >= h - .5:
                    continue
                w = near[e] - .3
                g = lambda o, n, q: (*o[n], q)
                if k.near and h - w > 5:
                    face(wall, g(c, a, w), g(c, b, w), g(c, b, h - 1.5), g(c, a, h - 1.5))
                    face(STONE, g(c, a, h - 1.5), g(c, b, h - 1.5), g(lip, b, h - .8), g(lip, a, h - .8))
                    face(edge, g(lip, a, h - .8), g(lip, b, h - .8), g(lip, b, h + .95), g(lip, a, h + .95))
                    face(STONE, g(lip, a, h + .95), g(lip, b, h + .95), g(inn, b, h + .1), g(inn, a, h + .1))
                    # Balconies down the high walls.
                    q = h - 9.5
                    while q > w + 5:
                        a_, b_ = lerp(0, 1, r.choice((0, 0, .3))), r.choice((1, 1, .65))
                        p0, p1 = [tuple(lerp(c[a][n], c[b][n], u) for n in (0, 1)) for u in (a_, b_)]
                        l0, l1 = [tuple(lerp(lip[a][n], lip[b][n], u) + (lip[a][n] - c[a][n]) * .6 for n in (0, 1)) for u in (a_, b_)]
                        face(edge if edge != HULL else STONE, (*l0, q), (*l1, q), (*l1, q + 1.5), (*l0, q + 1.5))
                        face(STONE, (*l0, q + 1.5), (*l1, q + 1.5), (*p1, q + 1.1), (*p0, q + 1.1))
                        q -= r.choice((8, 8, 12))
                else:
                    face(wall, g(c, a, w), g(c, b, w), g(c, b, h - 1), g(c, a, h - 1))
                    face(STONE, g(c, a, h - 1), g(c, b, h - 1), g(c, b, h), g(c, a, h))
            what = r.random()
            ro = ring(x, y, R, 6)
            face(ROOF, *[(*q, h) for q in ro])
            sheet(k, v, f)
            if .34 < what < .95:
                # A garden on it.
                g = ring(x, y, R * .80, 6)
                k.loft([(g, h - .05), (g, h + .55), (grown(g, -2.4), h + 1.3)] if k.near else [(g, h), (g, h + .7)], [STONE, TRIM] if k.near else STONE, TRIM, TRIM)
                less(k, -2)
                lit(k, LEAVES, *([-1] + (list(range(6, 12)) if k.near else [])))
                if k.near:
                    for _ in range(r.choice((0, 1, 1, 2))):
                        a, q = r.uniform(0, TAU), R * r.uniform(.1, .5)
                        if r.random() < .62:
                            blob(k, x + q * math.cos(a), y + q * math.sin(a), h + .8, h + r.uniform(2.4, 4.4), r.uniform(1.6, 2.7), 5, r)
                        else:
                            tree(k, x + q * math.cos(a), y + q * math.sin(a), h + .7, r.uniform(1.7, 2.7), r)
            elif k.near and what < .34 and h < top - 1:
                if what < .10:
                    pool(k, ring(x, y, R * .62, 6), h, .6, .7)
                elif what < .26:
                    k.lathe([(R * .52, h - .1), (R * .52, h + 3.0), (R * .62, h + 3.3), (R * .3, h + 4.6)], 6, [BANDS, STONE, SHELL], (x, y), top=SHELL)
                    less(k, -2)
                else:
                    k.lathe([(1.8, h + 2.4), (0, h + 3.1)], 7, r.choice((HULL, SHELL)), (x + 2, y + 1))
                    k.box(x + 1.95, x + 2.05, y + .95, y + 1.05, h, h + 2.5, TRIM)
                    less(k, 0, 1)
                    stand(k, x - 3.4, x - 1.2, y - 2.6, y + .6, h, h + .7, STONE, UNDER)
        x, y, h = max(cells.values(), key=lambda q: q[2])
        k.loft([(ring(x, y, .9, 5), h), (ring(x, y, .2, 5), min(h + 14, 289.4))], TRIM)
        less(k, -1, -2)
        # The lanes: light down them, ways across from height to height.
        for i, w in enumerate(LANES):
            for a, b in zip(w, w[1:]):
                l = math.dist(a, b)
                n = max(1, int(l / k.by(12, 40, 40)))
                for j in range(n):
                    p0, p1 = [(lerp(a[0], b[0], (j + e) / n), lerp(a[1], b[1], (j + e) / n)) for e in (.12, .88)]
                    if inside(o, *p0, 1) and inside(o, *p1, 1):
                        tube(k, (*p0, z + .5), (*p1, z + .5), k.by(.3, .6, 1), (WARM, AMBER, WARM)[i])
                        if k.near and j % 2 == 0:
                            tree(k, *p1, z, r.uniform(2.2, 3.2), r)
                nx, ny = (a[1] - b[1]) / l, (b[0] - a[0]) / l
                c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for j in range(k.by(3, 1, 0)):
                    e, h, d = r.uniform(-.3, .3) * l, z + 14 + 14 * j + r.uniform(0, 6), 11.5
                    g = (c[0] + (b[0] - a[0]) / l * e, c[1] + (b[1] - a[1]) / l * e)
                    p0, p1 = [(g[0] + nx * q, g[1] + ny * q) for q in (-d, d)]
                    if tall(*[g[n] + (nx, ny)[n] * 15 for n in (0, 1)]) > h + 4 and tall(*[g[n] - (nx, ny)[n] * 15 for n in (0, 1)]) > h + 4 and inside(o, *p0, 2) and inside(o, *p1, 2):
                        walkway(k, p0, p1, h, 3.4, (CYAN, WARM, AMBER)[j])
        if k.near:
            street(k, o, 8, 54, r, 1.7, (WARM, CYAN))


# ---- Landmarks ----

def road(k, way, w, thick, mat=STONE, top=DECK):
    """A way in the air, level across: its deck, its cheeks, its underside."""
    v, f, m = [], [], len(way)
    for i, (x, y, z) in enumerate(way):
        a, b = way[max(i - 1, 0)], way[min(i + 1, m - 1)]
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = (a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2
        v += [(x - nx, y - ny, z), (x + nx, y + ny, z), (x + nx * .8, y + ny * .8, z - thick), (x - nx * .8, y - ny * .8, z - thick)]
    for i in range(m - 1):
        a, b = 4 * i, 4 * i + 4
        f += [((a, b, b + 1, a + 1), top), ((a + 1, b + 1, b + 2, a + 2), mat), ((a + 2, b + 2, b + 3, a + 3), TRIM), ((a + 3, b + 3, b, a), mat)]
    sheet(k, v, f + [((0, 1, 2, 3), mat), ((4 * m - 1, 4 * m - 2, 4 * m - 3, 4 * m - 4), mat)])


def palais(k, p, s):
    """The seat of power, the one thing here that is the same on both sides: a forecourt with its long water, ramps, three
    terraces, two wings behind tall leaves, in the middle the round hall under a dome that petals hold."""
    r, t = random.Random(s * 47 + 512), 190.0
    o = cut(-172, 172, -172, 172, 34, 34, 34, 34)
    gorge(k, o, 44, t, 0, body=True)
    second, third = cut(-150, 150, -42, 164, 14, 14, 26, 26), cut(-124, 124, -14, 142, 10, 10, 20, 20)
    cy = 62
    with laid(k):
        for q, z0, z1 in ((second, 43.8, 58), (third, 57.8, 70)):
            if k.far:
                q = coarse(q, 40)
                k.loft([(q, z0), (q, z1)], PIERS if z1 < 60 else BANDS, ROOF, TRIM)
            else:
                k.loft([(grown(q, -2), z0), (grown(q, -2), z1 - 4.4), (q, z1 - 3.4), (q, z1 - .4), (grown(q, -.5), z1)] if k.near else [(grown(q, -1), z0), (q, z1 - 3.4), (q, z1)], [PIERS if z1 < 60 else BANDS, TRIM, STONE, STONE] if k.near else [PIERS, STONE], ROOF, TRIM)
            less(k, -2)
        # The wings: a house of glass behind tall leaves, a brim over them; at each end a house with its own dome.
        for e in (-1, 1):
            q = rect(*sorted((e * 40, e * 106)), 34, 92)
            k.loft([(q, 69.8), (q, 100)], BANDS, TRIM, TRIM)
            less(k, -1, -2) if not k.far else less(k, -2)
            q = rect(*sorted((e * 38, e * 108)), 27, 99)
            if k.far:
                k.loft([(q, 99.8), (q, 106)], STONE, SHELL, TRIM)
                less(k, -2)
            else:
                slab(k, q, 100, 105, STONE, ROOF, .8, 2.4, True)
            n = k.by(10, 5, 0)
            for i in range(n):
                x = e * lerp(42, 104, i / max(1, n - 1))
                for y, f in ((29, -1), (97, 1)):
                    # A leaf: broad in the middle, on its point.
                    c = [(x, y, 69.8), (x, y + f * .9, 78), (x, y + f * 1.6, 90), (x, y - f * .4, 100.2)]
                    c = curve(c, 5) if k.near else [c[0], c[2], c[3]]
                    w = [1.0, 2.0, 2.8, 2.8, 2.2, 1.4] if k.near else [1.4, 2.8, 1.8]
                    v = [(u + a * w[j] / 2, b + g, h) for j, (u, b, h) in enumerate(c) for a, g in ((-1, 0), (0, -.75), (1, 0), (0, .75))]
                    m = len(c)
                    k.put(v, [((4 * j + a, 4 * j + (a + 1) % 4, 4 * j + 4 + (a + 1) % 4, 4 * j + 4 + a), SHELL, 1, None) for j in range(m - 1) for a in range(4)] + [((3, 2, 1, 0), TRIM, 0, None), (tuple(4 * m - 4 + a for a in range(4)), TRIM, 0, None)])  # (its two ends: nobody sees them)
                    less(k, -1, -2)
            # The end houses.
            x = e * 118
            q = cut(x - 21, x + 21, 40, 86, 6, 6, 6, 6)
            if k.far:
                k.loft([(coarse(q), 57.8), (coarse(q), 118)], PIERS, ROOF, TRIM)
                less(k, -2)
                k.lathe([(17, 117.8), (13, 128), (0, 142)], 6, SHELL, (x, 63))
                less(k, -1)
            else:
                k.loft([(q, 57.8), (q, 74), (grown(q, 1.2), 75), (grown(q, 1.2), 77.4), (q, 78), (q, 108), (grown(q, 1.6), 110), (grown(q, 1.6), 113.4), (grown(q, .4), 114)] if k.near else [(q, 57.8), (q, 108), (grown(q, 1.6), 110), (grown(q, 1.6), 114)], [STONE, STONE, HULL, STONE, PIERS, STONE, STONE, STONE] if k.near else [PIERS, STONE, STONE], ROOF, TRIM)
                less(k, -2)
                k.lathe([(17.5, 113.8), (17.5, 119), (18.6, 119.6), (18.6, 121), (16.8, 121.4), (15.4, 128), (11.4, 134), (5.4, 138), (2, 139), (1.6, 143), (0, 150)] if k.near else [(17.5, 113.8), (18.2, 121), (15, 129), (5, 138), (0, 149)], k.by(24, 10, 6), [PIERS, STONE, STONE, STONE, SHELL, SHELL, SHELL, STONE, HULL, TRIM] if k.near else [PIERS, SHELL, SHELL, STONE], (x, 63))
                less(k, -1)
                halo(k, 18.6, 120.3, k.by(24, 10, 6), k.by(.2, .4, .5), WARM, (x, 63))
            # Before each wing a lesser house, low; behind, a garden.
            if not k.far:
                q = rect(*sorted((e * 44, e * 98)), 100, 136)
                bed(k, q, 70, r, 1.0, 11, 0, (3.4, 5.0))
        # The round hall.
        n = k.by(40, 20, 8)
        if k.far:
            k.lathe([(44, 69.8), (42, 122), (34, 143), (16, 158), (4, 164), (0, 189)], n, [PIERS, SHELL, SHELL, STONE, TRIM], (0, cy))
            less(k, -1)
        else:
            k.lathe([(45, 69.8), (45, 92), (47, 94), (47, 97), (43, 98), (41, 98), (41, 116), (43.4, 118), (43.4, 122), (40, 123.4)] if k.near else [(45, 69.8), (46.6, 96), (41, 98), (41, 116), (43, 122)], n, [PIERS, STONE, HULL, STONE, ROOF, BANDS, STONE, STONE, STONE] if k.near else [PIERS, ROOF, BANDS, STONE], (0, cy), top=ROOF)
            less(k, -2)
            m = k.by(9, 4, 2)
            dome_ = [(39 * math.cos(PI / 2 * j / m * .92), 123 + 38 * math.sin(PI / 2 * j / m * .92)) for j in range(m + 1)]
            k.lathe(dome_, n, SHELL, (0, cy), top=STONE)
            less(k, -2)
            halo(k, 43.6, 120, n, k.by(.35, .5, .6), WARM, (0, cy))
            w = k.by(18, 10, 0)
            for i in range(w):
                a = TAU * (i + .5) / w
                u, v = math.cos(a), math.sin(a)
                g = dome_[::k.by(1, 2, 1)]
                k.beam([((q + .3) * u, cy + (q + .3) * v, h) for q, h in g], 1.2, 1.0, HULL if i % (w // 2) in (0, w // 2 - 1) else STONE, (-v, u, 0))
                # Posts before the glass of the drum.
                if i % 2 == 0:
                    continue
                k.bar((42.6 * u, cy + 42.6 * v, 98), (42.6 * u, cy + 42.6 * v, 117), 1.2, 1.2, STONE)
                less(k, 0, 1)
            # The lantern over it.
            w = k.by(12, 8, 4)
            k.lathe([(6.4, 159.6), (6.4, 162), (4.4, 162.4), (4.0, 171), (6, 172), (6, 173.2), (3, 176.4), (.8, 179), (0, 189.6)] if k.near else [(6.4, 159.6), (4.2, 163), (5.4, 173), (0, 189.6)], w, [STONE, STONE, ENGINE, STONE, HULL, SHELL, SHELL, TRIM] if k.near else [STONE, ENGINE, SHELL], (0, cy))
            less(k, -1)
            lit(k, CORE + 1, *(range(2 * w, 3 * w) if k.near else range(w, 2 * w)))
    # Petals round the hall, the same on both sides.
    for a in (PI / 2 - .52, PI / 2 + .52, .30, PI - .30, -.42, PI + .42) if not k.far else ():
        claw(k, a, [(69, 54, 26, 8), (92, 54, 25, 8), (122, 50, 18, 6), (146, 43.5, 9, 3.6), (160, 38.5, 1, 1.2)], 7, None, BANDS, SHELL, steps=(9, 4, 2), bow=.35, hollow=.2, c=(0, cy), slits=[(0, COLD, 74, 150)] if k.near else [])
    with laid(k):
        # The porch: six tall leaves and the brim they bear, steps before it.
        y0 = -4
        if k.far:
            k.box(-30, 30, y0, 24, 69.8, 104, PIERS, SHELL)
            less(k, 0)
            k.put([(-34, -90, 44), (34, -90, 44), (34, -4, 44), (-34, -4, 44), (34, -4, 70), (-34, -4, 70)], [((0, 1, 4, 5), DECK, 0, None), ((0, 5, 3), STONE, 0, None), ((1, 2, 4), STONE, 0, None), ((2, 3, 5, 4), STONE, 0, None), ((3, 2, 1, 0), TRIM, 0, None)])
            less(k, -1, -2)
            carpet(k, rect(-120, -46, -160, -60), 44, LEAVES, thick=.6)
            carpet(k, rect(46, 120, -160, -60), 44, LEAVES, thick=.6)
            k.loft([(rect(-10, 10, -164, -98), 44), (rect(-10, 10, -164, -98), 44.8)], STONE, WATER, TRIM)
            return only(k, -1)
        k.box(-29, 29, 8, 24, 69.8, 101, BANDS, TRIM)
        less(k, 0, 1)
        leaf(k, lambda u, v: (lerp(-35, 35, u), lerp(y0 - 6, 26, v), 101.5 + 7 * math.sin(PI * u) ** .8 + 3.5 * (1 - v)), k.by(16, 6, 2), k.by(4, 2, 1), 2.2, SHELL, STONE, HULL)
        for i in range(6):
            x = -27.5 + 11 * i
            k.loft([(ring(x, y0, 1.1, 6), 69.8), (ring(x, y0 - .5, 2.1, 6), 80), (ring(x, y0 - .8, 2.3, 6), 90), (ring(x, y0 - .2, 1.2, 6), 104.5 + 4 * math.sin(PI * (x + 35) / 70))], SHELL, flags=(1,))
            less(k, -1, -2)
        with k.wall((-24, 7.9), (24, 7.9)):
            board(k, (15, 70.4, .1), (18, 0, 0), (0, 24, 0), 4, 1, (18, 24), .2)
            less(k, 1)
        # The great steps, in three flights; the ramps on both sides, broad enough for a guard on parade.
        for a, b, z0, z1, w in ((-74, -42, 44, 58, 60), (-32, -14, 58, 70, 48)):
            n = k.by(14, 4, 1)
            for i in range(n):
                y, h = lerp(a, b, i / n), lerp(z0, z1, (i + 1) / n)
                k.box(-w / 2, w / 2, y, b + .5, h - (z1 - z0) / n - .1, h, STONE, STONE)
                less(k, 0, 4)
            for e in (-1, 1):
                q = [(e * w / 2 - 2, a - 2), (e * w / 2 + 2, a - 2), (e * w / 2 + 2, b + .4), (e * w / 2 - 2, b + .4)]
                k.loft([(q, z0 - .1), (q, z1 + 1.2)], STONE, PLATES, TRIM)
                less(k, -2)
                k.lathe([(1.5, z1 + 1.1), (2.3, z1 + 2.4), (1.6, z1 + 3.4), (0, z1 + 7.4)], k.by(10, 5, 4), [HULL, HULL, ENGINE], (e * w / 2, a + .4))
                less(k, -1)
        for e in (-1, 1):
            c = curve([(e * 42, -96, 44.6), (e * 74, -92, 46), (e * 96, -74, 51), (e * 98, -50, 56.4), (e * 92, -34, 58.2)], k.by(14, 6, 2))
            road(k, c, 11, 1.8)
            if k.near:
                for (ax, ay, az), (bx, by, bz) in zip(c, c[1:]):
                    l = math.hypot(bx - ax, by - ay)
                    nx, ny = (ay - by) / l * 5.6, (bx - ax) / l * 5.6
                    for q in (-1, 1):
                        k.bar((ax + q * nx, ay + q * ny, az + 1.0), (bx + q * nx, by + q * ny, bz + 1.0), .5, 1.6, PLATES)
                        less(k, 0, 1)
                    tube(k, (ax + nx * 1.05, ay + ny * 1.05, az), (bx + nx * 1.05, by + ny * 1.05, bz), .15, WARM)
        # The forecourt: the long water, lawns, rows of columns of leaves, two blades at its gate.
        pool(k, cut(-11, 11, -164, -88, 4, 4, 4, 4), 44, 1.4, 1.1)
        for i in range(k.by(5, 3, 0)):
            y = -156 + 14 * i * k.by(1, 2, 1)
            k.lathe([(1.5, 44.5), (.3, 47), (.5, 55 + 1.2 * i), (0, 57 + 1.2 * i)], k.by(7, 4, 3), ENGINE, (0, y))
            less(k, -1)
            lit(k, CORE)
        for e in (-1, 1):
            for x0, x1, y0_, y1_ in ((18, 40, -164, -126), (18, 40, -120, -100), (52, 88, -164, -108), (100, 138, -156, -108), (108, 162, -98, -52), (52, 84, -84, -52)):
                q = cut(*sorted((e * x0, e * x1)), y0_, y1_, 3, 3, 3, 3)
                bed(k, q, 44, random.Random(x0), .8, 0, 0)
                if k.near and x0 > 90:
                    arc_bed(k, e * (x0 + x1) / 2, (y0_ + y1_) / 2, 6, 9, 0, TAU, 45, .8, 9, r)
            for i in range(k.by(10, 5, 0)):
                y = lerp(-162, -90, i / k.by(9, 4, 1))
                tree(k, e * 46, y, 44, 2.9, r, 2)
                tree(k, e * 94, y, 44, 2.9, r, 2)
            for i in range(k.by(9, 4, 0)):
                # On the second terrace, before the wings.
                x = e * lerp(44, 136, i / k.by(8, 3, 1))
                tree(k, x, -27, 58, 3.0, r, 0) if i % 3 != 1 else None
            bed(k, rect(*sorted((e * 128, e * 146)), -20, 24), 58, r, .9, 9, 3, (2.6, 4.0))
            pool(k, rect(*sorted((e * 40, e * 100)), 0, 16), 70, 1.0, .9)
            pad(k, e * 158, 118, 52, 11, 0, 7.8)
            # The roofs of the wings: gardens.
            for i in range(k.by(3, 2, 0)):
                x = e * (50 + 22 * i)
                (pool if i == 1 else lambda k, q, z, w, h: bed(k, q, z, r, .9, 7, 2, (2.0, 3.2)))(k, rect(x - 8.5, x + 8.5, 42, 84), 105, .9, .8)
        for e in (-1, 1):
            blade(k, [(44, e * 30, -167, 7, 3.4), (70, e * 30, -167, 7.4, 3), (96, e * 30, -167, 5, 2.2), (112, e * 30, -167, .8, .8)], -PI / 2, 5, (-.3, .3), steps=(7, 3, 1))
        if not k.near:
            return
        for e in (-1, 1):
            for i in range(9):
                # Lamps along the way in, sentries of light.
                stand(k, e * 14.6 - .4, e * 14.6 + .4, -160 + 9 * i - .4, -160 + 9 * i + .4, 44, 45.2, STONE)
                k.lathe([(.35, 45.1), (.5, 46.6), (0, 47.6)], 6, LAMP, (e * 14.6, -160 + 9 * i))
                less(k, -1)
        for i in range(14):
            someone(k, r.uniform(-42, 42), r.uniform(-164, -78) if i % 4 else r.uniform(-40, -33), 44 if i % 4 else 58, r.uniform(0, 6), r)
        street(k, o, 6, 38, r, .8, (WARM, COLD))
        for q, z in ((second, 58),):
            for a, b in list(zip(q, q[1:] + q[:1]))[2:]:
                if math.dist(a, b) > 40:
                    trail(k, a, b, z, 3.0, r)


def fitted(k, nu, nv):
    """The uv of the last leaf by its own width at each height: for one that comes to a point."""
    o, W = k.heaps[k.into][-1], nu + 1
    row = lambda j: [o.v[j * W + i] for i in range(W)]
    along = [0.0]
    for j in range(nv):
        along.append(along[-1] + (row(j + 1)[nu // 2] - row(j)[nu // 2]).length)
    uv = {}
    for j in range(nv + 1):
        q, x = row(j), 0.0
        w = sum((b - a).length for a, b in zip(q, q[1:]))
        for i in range(W):
            x += (q[i] - q[i - 1]).length if i else 0
            uv[j * W + i] = (x - w / 2, along[j])
    n = W * (nv + 1)
    o.f = [(c, m, g, [uv[i % n] for i in c] if g == 1 else None) for c, m, g, _ in o.f]


def arene(k, p, s):
    """The arena: a bowl of seats in three rounds, high in the west, low in the east where it opens on the city; its field,
    a leaf of shell over the high side hung from masts, racks of light, ramps that wind up outside."""
    r, t = random.Random(s * 53 + 513), 95.0
    W, D = 152.0, 138.0
    q = D / W
    n = k.by(72, 30, 14)
    up = lambda a: .5 - .5 * math.cos(a)  # 0 in the east, 1 in the west
    base = cut(-157, 157, -157, 157, 36, 36, 36, 36)
    with k.heap("body"):
        k.loft([(base, -.35 * t), (base, 0), (base, 16)] if not k.near else [(base, -.35 * t), (base, 0), (grown(base, -2), 5), (grown(base, -2), 11), (base, 13), (base, 16)], [UNDER, PIERS] if not k.near else [UNDER, STONE, BANDS, TRIM, STONE], DECK, TRIM)
    # The rounds: (from, to: distances from the middle), heights of their feet and heads in the east and the west.
    rounds = [(84, 106, (18, 28), (18, 29)), (108, 128, (30, 42), (33, 48)), (129.5, 146, (43, 48), (52, 68))]
    at = lambda R, a, z: (R * math.cos(a), R * q * math.sin(a), z)
    rim = lambda a: lerp(50, 71, up(a))
    with laid(k):
        if k.far:
            k.hoop(lambda a: [(84, 15.9), (150, 15.9), (150, rim(a)), (146, rim(a)), (84, 19)], n, [TRIM, PIERS, STONE, PLATES, STONE], squash=q)
            carpet(k, [(83 * math.cos(TAU * i / 8), 83 * q * math.sin(TAU * i / 8)) for i in range(8)], 16, LEAVES, thick=.6)
            leaf(k, lambda u, v: at(lerp(150, 106, v), lerp(PI - 1.15, PI + 1.15, u), 77 + 8 * math.sin(PI * (.15 + .6 * v))), 4, 1, 1.5, SHELL, STONE, HULL)
            for a in (.55, -.55, 1.5, -1.5):
                x, y, _ = at(152, a, 0)
                spike(k, x, y, 15, 1.6, 78, None)
            return
        # The outside: storeys of glass between belts, a rim.
        f = lambda a: [(146, 16), (150, 16), (150, 24), (152.4, 25), (152.4, 27.4), (149, 28), (149, lerp(38, 46, up(a))), (152, lerp(39, 47.4, up(a))), (152, lerp(41.4, 50, up(a))), (149, lerp(42, 51, up(a))), (149, rim(a) - 3), (151, rim(a) - 2), (151, rim(a) + 1), (146, rim(a) + 1)]
        g = lambda a: [(146, 16), (150, 16), (149, rim(a) - 3), (151, rim(a) + 1), (146, rim(a) + 1)]
        k.hoop(f if k.near else g, n, [TRIM, PIERS, SHELL, STONE, SHELL, BANDS, SHELL, STONE, SHELL, PIERS, SHELL, STONE, ROOF, STONE] if k.near else [TRIM, BANDS, STONE, ROOF, STONE], squash=q)
        # Seats, step by step; ways down between them, colours by blocks.
        m = k.by(24, 12, 1)
        for j, (R0, R1, (a0, a1), (b0, b1)) in enumerate(rounds):
            steps = k.by((7, 7, 6)[j], 2, 1)
            for b in range(m):
                c0, c1 = TAU * b / m, TAU * (b + 1) / m
                tone = (HULL, SHELL, PLATES, MACHINE, SHELL, STONE)[(b * 5 + j * 2 + (b // 4)) % 6]
                for w in range(k.by(2, 1, 1)):
                    e0, e1 = lerp(c0, c1, .07 + .86 * w / k.by(2, 1, 1)), lerp(c0, c1, .07 + .86 * (w + 1) / k.by(2, 1, 1))
                    v, fs = [], []
                    for i in range(steps):
                        u0, u1 = i / steps, (i + 1) / steps
                        z = lambda a, u: lerp(lerp(a0, b0, up(a)), lerp(a1, b1, up(a)), u)
                        r0, r1 = lerp(R0, R1, u0), lerp(R0, R1, u1)
                        l = len(v)
                        v += [at(r0, e0, z(e0, u0)), at(r0, e1, z(e1, u0)), at(r0, e1, z(e1, u1)), at(r0, e0, z(e0, u1)), at(r1, e0, z(e0, u1)), at(r1, e1, z(e1, u1))]
                        fs += [((l + 1, l, l + 3, l + 2), STONE if i % 2 else tone), ((l + 3, l + 4, l + 5, l + 2), tone if i % 7 != 6 else STONE)]
                    sheet(k, v, fs)
                # The way down on its left.
                e0, e1 = lerp(c0, c1, -.07), lerp(c0, c1, .07)
                z = lambda a, u: lerp(lerp(a0, b0, up(a)), lerp(a1, b1, up(a)), u) + .1
                sheet(k, [at(R0, e0, z(e0, 0)), at(R1, e0, z(e0, 1)), at(R1, e1, z(e1, 1)), at(R0, e1, z(e1, 0))], [((0, 1, 2, 3), DECK)])
            # The walk behind it, a gallery of light under the next.
            zi, zo = (lambda a, a1=a1, b1=b1: lerp(a1, b1, up(a))), (lambda a, nx=rounds[j + 1] if j < 2 else None: lerp(nx[2][0], nx[3][0], up(a)) if nx else rim(a) + 1)
            Rn = rounds[j + 1][0] if j < 2 else 146
            v, fs, uv = [], [], []
            for i in range(n):
                a, b = TAU * i / n, TAU * (i + 1) / n
                l = len(v)
                v += [at(R1, a, zi(a)), at(R1, b, zi(b)), at(Rn + .6, b, zi(b)), at(Rn + .6, a, zi(a)), at(Rn + .6, b, zo(b)), at(Rn + .6, a, zo(a))]
                fs += [((l, l + 3, l + 2, l + 1), DECK), ((l + 2, l + 3, l + 5, l + 4), BANDS)]
            sheet(k, v, fs)
        k.hoop([(82.6, 16), (84.4, 16), (84.4, 19), (82.6, 19)], n, [TRIM, STONE, STONE, HULL], squash=q)
        # The field: a track of ochre round turf.
        o_ = lambda R, e=0: [(R * math.cos(TAU * i / n), R * q * math.sin(TAU * i / n)) for i in range(n)]
        k.loft([(o_(82), 16), (o_(82), 16.15)], HULL, HULL, TRIM)
        only(k, -1)
        carpet(k, o_(70), 16.05, LEAVES, thick=.25)
        field(k, 0, 0, 92, 58, 16.25, PI / 2, False, 0)
        for i in range(3):
            c = o_(73 + 3 * i)
            for a, b in zip(c, c[1:] + c[:1]):
                k.bar((*a, 16.2), (*b, 16.2), .3, .12, SHELL) if k.near else None
                less(k, 0, 1) if k.near else None
        # The leaf over the high side: folds between its ribs; masts behind it, stays to its edge.
        lo, hi = PI - 1.25, PI + 1.25
        brim = lambda u, v: at(lerp(152, 104 + 14 * abs(2 * u - 1) ** 2, v), lerp(lo, hi, u), rim(lerp(lo, hi, u)) + 7 + 9 * math.sin(PI * (.12 + .60 * v)) - 5 * abs(2 * u - 1) ** 2)
        leaf(k, brim, k.by(30, 12, 4), k.by(6, 3, 1), 1.1, SHELL, STONE, HULL, (7, 8, 21, 22) if k.near else None)
        fitted(k, k.by(30, 12, 4), k.by(6, 3, 1))
        w = k.by(11, 5, 0)
        for i in range(w):
            u = (i + .5) / w
            a = lerp(lo, hi, u)
            foot, head = at(153.5, a, 16), at(150, a, 93 - 6 * abs(2 * u - 1))
            k.bar(foot, head, k.by(1.8, 2.2, 2), 2.6, STONE)
            less(k, 0, 1)
            if k.near:
                k.bar(at(150, a, rim(a)), brim(u, .12), 1.0, 1.0, STONE)
            for v in (.5, .96) if k.near else (.9,):
                x, y, z = brim(u, v)
                k.bar(head, (x, y, z + .1), k.by(.22, .5, 1), k.by(.22, .5, 1), TRIM)
                less(k, 0, 1)
            x, y, z = brim(u, .97)
            if k.near:
                for e in (-1.4, 0, 1.4):
                    k.box(x + e - .5, x + e + .5, y - .5, y + .5, z - 1.9, z - 1.2, LAMP)
        for i in range(k.by(44, 14, 0)):
            c = k.by(44, 14, 1)
            u0, u1 = i / c, (i + 1) / c
            a, b = brim(u0, .995), brim(u1, .995)
            tube(k, (a[0], a[1], a[2] - 1.4), (b[0], b[1], b[2] - 1.4), k.by(.25, .5, .7), COLD)
        # Racks of light in the east; screens under them.
        for i, a in enumerate((.50, -.50, 1.42, -1.42)):
            x, y, _ = at(153, a, 0)
            k.loft([(ring(x, y, 2.4, 6), 15.9), (ring(x * .985, y * .985, 1.3, 6), 84)], STONE, flags=(1,))
            less(k, -1, -2)
            with k.at(x * .985, y * .985, 0, math.atan2(-y, -x)):
                k.put([(1, -7, 80), (1, 7, 80), (-1.2, 7, 93), (-1.2, -7, 93), (0, -7, 80), (0, 7, 80), (-2.2, 7, 93), (-2.2, -7, 93)], [((0, 1, 2, 3), TRIM, 0, None), ((5, 4, 7, 6), STONE, 0, None), ((1, 5, 6, 2), HULL, 0, None), ((4, 0, 3, 7), HULL, 0, None), ((3, 2, 6, 7), HULL, 0, None), ((4, 5, 1, 0), HULL, 0, None)])
                for u in range(k.by(6, 2, 0)):
                    for v in range(k.by(5, 1, 0)):
                        c, d = k.by(6, 2, 1), k.by(5, 1, 1)
                        y0, y1 = [-6.6 + 13.2 * (u + e) / c for e in (.12, .88)]
                        z0, z1 = [80.4 + 12.2 * (v + e) / d for e in (.14, .86)]
                        xx = lambda z: 1.12 - 2.2 * (z - 80) / 13
                        sheet(k, [(xx(z0), y0, z0), (xx(z0), y1, z0), (xx(z1), y1, z1), (xx(z1), y0, z1)], [((0, 1, 2, 3), LAMP)])
        for a, w_ in ((0, 2), (PI / 2 - .1, 5), (-PI / 2 + .1, 4)):
            x, y, z = at(147, a, rim(a) + 3)
            with k.at(x, y, 0, a + PI / 2 + PI), k.wall((-17, 0), (17, 0)):
                board(k, (0, z, 0), (34, 0, 0), (0, 12, 0), 3, w_, (8, 2.9), 1.0, True)
                for e in (6, 28):
                    k.box(e - .6, e + .6, z - 5, z + .1, -1.0, -.2, STONE)
        # Leaves round the outside, each over the edge of the next, their points at the rim; every other one shorter.
        c = k.by(36, 18, 1)
        for i in range(k.by(36, 18, 0)):
            a = TAU * (i + .5) / c
            h, w = (rim(a) + 5 if i % 2 == 0 else lerp(16, rim(a), .80)), TAU / c * (.66 if i % 2 == 0 else .80)

            def f(u, v, a=a, h=h, w=w, e=i % 2):
                b = a + (2 * u - 1) * w * (1 - .97 * v ** 1.9)
                return at(lerp(157.0 - 1.6 * e, 152.8 - .6 * e, v) + 1.5 * (1 - (2 * u - 1) ** 2) * (1 - v), b, lerp(15.9, h, v))
            leaf(k, f, k.by(4, 2, 1), k.by(6, 2, 1), .7, SHELL, STONE, HULL if i % 6 == 0 else STONE)
            fitted(k, k.by(4, 2, 1), k.by(6, 2, 1))
        # Gardens in the corners, water, ways in.
        for i in range(4):
            a = PI / 4 + i * PI / 2
            with k.at(0, 0, 0, a):
                if i % 2 == 0:
                    bed(k, [(178, -25), (195, -8), (195, 8), (178, 25)], 16, r, 1.2, 14, 0, (3.4, 5.2), 0)
                else:
                    pool(k, [(178, -20), (192, -6), (192, 6), (178, 20)], 16, 1.2, 1.0)
            if not k.far:
                # A broad way that winds up to the first walk.
                road(k, curve([at(168, a - .36, 16.4), at(172, a - .10, 19.5), at(165, a + .14, 24.5), at(151, a + .30, 28.4)], k.by(9, 4, 2)), 8, 1.4)
        if k.near:
            for i in range(50):
                a, R = r.uniform(0, TAU), r.choice((107, 107, 128.8, 128.8, 82.8))
                j = 0 if R < 108 else 1
                z = lerp(rounds[j][2][1], rounds[j][3][1], up(a)) if R > 90 else 16.1
                someone(k, *at(R, a, z), a + PI, r)
