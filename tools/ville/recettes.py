"""The recipes: one function to a kind of sortes.py, given the mason, its parameters and its own numbers.
They must say the same near and far (k.by, k.near, k.far): only the detail goes. What makes the city: every
great mass is split by a cleft, slabs are slid over one another, ribs leave the walls, water and lanterns lie
in the roofs; nothing stands in the middle of anything."""
import math
import random
from kit import (curve, BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, oval, rect, ring, soft, square, turned)
from mathutils import Matrix, Vector
from grammaire import (SINK, aerials, basin, basin_rim, bollard, bolts, by_hand, cabinet, cleft, clutter, conduits, cornice, coursed, door, eased, filleted, flute, fluted, gangway, glass_house,
                       grate, lantern, litter, lots, louvres, niche, nosed, pad, parapet, pier, rib_hall, rib_over, run, saw, seat, side_arcade, side_rhythm, skylight, span, spun, stratum, tank, tray, upright_, upright_section, without)
from recettes_neon import laid
from recettes_verre import raw
from sculta_pieces import forme


# ---- Megablocks ----

def block(k, h, foot=18.0, tall=90.0, sides=(PIERS, PIERS, PIERS, PIERS)):
    """The body of a megablock, its foot buried."""
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * tall, h, STONE, foot=foot, sides=[k.style["mur"]] * 4 if k.near else list(sides))


def inner_walls(k, o, z0, z1, pitch, skip=()):
    """Windows in the walls of a court (the outline of its hole)."""
    if not k.near:
        return
    with k.heap("cut"):
        for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
            l = math.dist(a, b)
            if i in skip or l < pitch:
                continue
            n = int(l / pitch)
            with k.wall(b, a):
                for j in range(n):
                    niche(k, l * (j + 0.5) / n, l / n * 0.6, z0 + 1.0, z1 - 1.6, 1.4, BANDS)


def court(k, p, s):
    """A long court like a crack in the roof, open on the street at one end: water, a lantern, slabs slid
    out over it; ribbed halls on one side only."""
    h, low, deep = 75.0, 66.0, 58.0
    block(k, h)
    o = [(-4, -54), (9, -54), (11, -8), (23, 2), (23, 30), (3, 35), (-7, 22)]
    side_rhythm(k, 0, h, 18, s + 1, gaps=[(45, 60)])
    side_rhythm(k, 1, h, 18, s + 2, ribs=0)
    side_rhythm(k, 2, h, 18, s + 3)
    side_rhythm(k, 3, h, 18, s + 4)
    with k.heap("cut"):
        k.prism(o, low, h + 9, k.style["mur"], ROOF, DECK)
        k.prism([(-3.4, -54), (8.4, -54), (9.8, -16), (-4.8, -16)], deep, low + 1, TRIM, ROOF, DECK)
    inner_walls(k, o, low, h, 4.4, skip=(0,))
    if k.near:
        # Down to the street end: stairs, and a sill of light.
        for j in range(6):
            k.box(-4.9, 9.9, -16 - 1.6 * (6 - j), -15.6, deep - SINK, deep + (j + 1) * 1.33 - 0.06, STONE, DECK)
        k.box(-4.4, 9.4, -49.8, -48.9, deep - SINK, deep + 1.1, STONE)
        for y in (-44, -33, -22):
            k.box(-4.6, -4.1, y - 2.5, y + 2.5, deep + 3.4, deep + 3.8, LAMP)
        parapet(k, rect(-49.3, -4.9, -49.3, 49.3), h, 1.2, 0.9)
    # The water, the lantern that stands in it, its walks.
    basin(k, [(2, 4), (12, -1), (21, 6), (21, 27), (4, 31), (-2, 20)], low)
    glass_house(k, 12, 12, 5.2, low, h + 10, 6, 0.4, 0.3)
    if not k.far:
        span(k, (-5, 14), (8, 13), low + 1.1, 2.4, 0.6, False)
    # Slabs slid over one another, the upper out over the court.
    stratum(k, (-47, -10, -13, 34), h, h + 4.5)
    stratum(k, (-42, 1, -7, 25), h + 4.5, h + 8.4)
    if not k.far:
        stratum(k, (-45, -19, 2, 31), h + 8.4, h + 11)
        rib_hall(k, (-41, -25, 5, 28), h + 11, 2.4, 5.0)
        clutter(k, (-17, -1, -5, 23), h + 8.4, 7, 2.6, s + 21, False)
        clutter(k, (-46, -20, -12, 1), h + 4.5, 6, 2.4, s + 22, False)
    # The ribbed halls, their ribs down the wall of the street.
    for y0, y1, t in ((-48, -10, 11.5), (-8, 47, 13.4)):
        rib_hall(k, (27, 47, y0, y1), h, t, 6.5)
    if not k.far:
        for i in range(k.by(9, 4, 0)):
            x = lerp(8, 93, i / k.by(8, 3, 1))
            with k.side(1):
                k.beam([(x, 16, 1.4), (x, h - 8, 2.4), (x, h + 5, 1.8), (x, h + 9, -3.4)], 1.5, [2.4, 2.4, 1.8, k.by(0.5, 1.2, 1.2)], TRIM, (1, 0, 0), edge=0.12 if k.near else 0.0)
        span(k, (-6, -27), (28, -24), h + 0.6, 4.5)
        span(k, (-3, 4), (29, 1), h + 8.5, 3.4)
        gangway(k, (-6, 40), (28, 37), h + 2.4, 4.4)
    clutter(k, (-48, -7, -48, -15), h, 9.5, 4.2, s + 11)
    clutter(k, (-48, 1, 36, 48.5), h, 9, 3.6, s + 12)
    clutter(k, (12.5, 25.5, -48, -11), h, 8, 3.2, s + 13)
    for x, y, r, t in () if k.far else ((-46, -46, 0.45, 15), (-44.6, -44, 0.3, 9.5), (25, 46, 0.4, 13)):
        k.mast(x, y, h - SINK, r, t)


def terrace(k, p, s):
    """Four wings turning round a deep well of light, each higher than the last and slid along it."""
    h, low = 70.0, 44.0
    r = random.Random(s)
    block(k, h, 18, 100)
    x0, x1, y0, y1 = -9, 17, -17, 9
    for n in range(4):
        side_rhythm(k, n, h, 18, s + 5 + n, gaps=[(39, 48)] if n == 3 else ())
    # The well, and the crack by which one comes to it from the street.
    with k.heap("cut"):
        k.box(x0, x1, y0, y1, low, h + 40, STONE, DECK)
    if k.near:
        with k.heap("cut"):
            for q in range(4):
                a, b = rect(x0, x1, y0, y1)[q], rect(x0, x1, y0, y1)[(q + 1) % 4]
                with k.wall(b, a):
                    for j in range(5):
                        for z in (low + 2, low + 11):
                            if q != 3:
                                k.plate(rect(26 * (j + 0.5) / 5 - 1.7, 26 * (j + 0.5) / 5 + 1.7, z, z + 7.4), -1.8, 0.6, STONE, BANDS)
    cleft(k, (-53, x0 + 1, 2.2, 7.0), low, h, 14)
    basin(k, rect(x0 + 6, x1 - 1.5, y0 + 1.5, y1 - 9), low)
    glass_house(k, 11, -9, 3.4, low, h + 8, 5, 0.2, 0.3)
    wings = (((-48, 15, -48, -18.5), 5.5), ((18.5, 48, -48, 14), 11), ((-14, 48, 15.5, 48), 16.5), ((-48, -10.5, -13, 48), 22))
    if k.far:
        wings = wings[1:]
    for i, (q, up) in enumerate(wings):
        # Each wing: a pilastered foot, then slabs slid on, on the side of the next.
        t = h + up - 5
        if k.near:
            fluted(k, (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2], h - 1, t, 6.5, BANDS, head=1.2, crest=0.0)
        else:
            k.box(*q, h - SINK, t, BANDS, ROOF)
        shift = [(3.5, 0), (0, 3.5), (-3.5, 0), (0, -3.5)][i % 4]
        m = (q[0] + 2 + shift[0], q[1] - 2 + shift[0], q[2] + 2 + shift[1], q[3] - 2 + shift[1])
        m = (max(m[0], -51), min(m[1], 51), max(m[2], -51), min(m[3], 51))
        stratum(k, m, t, t + 4.6)
        z = t + 4.6
        if k.far:
            continue
        w, d = m[1] - m[0], m[3] - m[2]
        if k.near:
            for j in range(3):
                # Gardens along the edge.
                f = 0.1 + 0.3 * j
                tray(k, (m[0] + w * f, m[0] + w * (f + 0.2), m[2] + 1.6, m[2] + 5.4) if w > d else (m[0] + 1.6, m[0] + 5.4, m[2] + d * f, m[2] + d * (f + 0.2)), z, r)
        inner = (m[0] + 2, m[1] - 2, m[2] + 7, m[3] - 2) if w > d else (m[0] + 7, m[1] - 2, m[2] + 2, m[3] - 2)
        if i == 0:
            saw(k, inner, z, 3.6, k.by(9, 4, 0))
        elif i == 1:
            clutter(k, inner, z, 9, 3.2, s + 31)
        elif i == 2:
            rib_hall(k, (inner[0], inner[0] + 34, inner[2], inner[2] + 17), z, 8, 5.4)
            clutter(k, (inner[0] + 36, inner[1], inner[2], inner[3]), z, 7, 3, s + 32, False)
        else:
            stratum(k, (inner[0], inner[1] - 6, inner[2] + 4, inner[2] + 30), z, z + 4.2)
            louvres(k, (inner[0] + 3, inner[1] - 9, inner[2] + 8, inner[2] + 14), z + 4.2, 1.8)
            clutter(k, (inner[0], inner[1], inner[2] + 33, inner[3]), z, 7, 3, s + 33, False)
            k.mast(inner[0] + 2, inner[2] + 27, z + 4, 0.3, 100 - z - 4.6)
    if not k.far:
        span(k, (-9.5, -21), (-9.5, -10), h + 5.2, 3.5)
        span(k, (22, 12), (22, 18), h + 11, 5)
        span(k, (x0 - 1, y1 + 8), (x0 - 1, y1 - 24), h + 13, 2.6)


def works(k, p, s):
    """The plant of the district: a trench of great pipes across it, halls on one side, blades of louvred
    stacks and tanks on the other."""
    h, low = 64.0, 42.0
    block(k, h, 18, 85, (PLATES, PLATES, PLATES, PLATES))
    side_rhythm(k, 0, h, 18, s + 41, gaps=[(43, 58)])
    side_rhythm(k, 1, h, 18, s + 42)
    side_rhythm(k, 2, h, 18, s + 43, gaps=[(42, 57)])
    side_rhythm(k, 3, h, 18, s + 44)
    cleft(k, (-6, 7, -54, 54), low, h, 11)
    n = k.by(10, 6, 0)
    if not k.far:
        for x, z, r in ((-3.4, low + 1.5, 1.9), (0.8, low + 1.25, 1.6), (4.6, low + 1.4, 1.8), (-3.0, low + 8, 1.3))[: k.by(4, 3, 0)]:
            k.pipe([(x, -51.5, z), (x, 51.5, z)], r, n, SHELL)
        for y in (-40, -22, -4, 14, 32) if k.near else (-38, 34):
            k.box(-6.4, 7.4, y - 0.7, y + 0.7, low + 1.6, low + 2.8, TRIM)
    # The great hall, its saw of glass, slid slabs at its end.
    if k.near:
        fluted(k, -28, 6, 36, 60, h - 1, h + 7, 7.0, BANDS, head=1.4, crest=0)
    else:
        k.box(-46, -10, -24, 36, h - SINK, h + 7, BANDS, ROOF)
    if not k.far:
        saw(k, (-44, -12, -10, 34), h + 7, 4.8, k.by(7, 4, 0))
    stratum(k, (-49, -14, -28, -11), h + 7, h + 11.5, wall=PLATES)
    # The stacks: tall blades side by side, no two of a height, cut aslant.
    for i, (x, w, up) in enumerate(((14, 5, 14.5), (21, 5, 19.5), (28.5, 6, 16), (37, 5, 10.5))):
        o = rect(x, x + w, 24, 44)
        flute(k, o, h - 1, h + up - 1.4, 5.0, MACHINE, head=2.0, crest=0, shear=(PI / 2 if i % 2 else -PI / 2, 0.14)) if k.near else k.prism(o, h - SINK, h + up - 1, PLATES, TRIM)
        if k.near:
            k.box(x - 0.5, x + w + 0.5, 23.5, 44.5, h + up * 0.45, h + up * 0.45 + 0.8, TRIM)
    # Tanks in a pen, the pipes that feed them over the trench.
    tanks = ((20, -34, 7.5, 10), (37, -36, 6, 8), (35, -20, 7, 12), (18, -17, 5, 7))
    for x, y, r, t in tanks:
        tank(k, x, y, r, h, t)
        if k.near:
            k.hoop([(r * 1.0, h + t * 0.5), (r * 1.03 + 1.1, h + t * 0.5), (r * 1.03 + 1.1, h + t * 0.5 + 0.25), (r * 1.0, h + t * 0.5 + 0.25)], 10, TRIM, (x, y), (0.4 + x, 3.4 + x))
    if not k.far:
        parapet(k, rect(10, 47, -46, -9), h, 1.7, 0.6)
        z = h + 3.6
        for i in range(3):
            y = -3.0 + 3.6 * i
            k.pipe([(-11, y, z), (13 + 3 * i, y, z), (13 + 3 * i, -10.5 + i, z), (13 + 3 * i, -10.5 + i, h - 1)], 1.35, n, SHELL)
        k.pipe([(-11, 24, z), (11.5, 24, z), (11.5, 30, z), (15, 30, z)], 1.6, n, SHELL)
        k.pipe([(44, 21, h - 1), (44, 21, z + 1), (44, -14, z + 1), (39, -14, z + 1)], 1.5, n, SHELL)
        for x, y in ((9.6, 0.6), (44, 8), (44, -4), (9.6, 24)) if k.near else ():
            k.box(x - 1.1, x + 1.1, y - 0.6, y + 0.6, h - SINK, z - 0.9, TRIM)
        # A crane that spans the trench.
        for y in (44, 50) if k.near else ():
            for x in (-12, 12):
                k.box(x - 0.6, x + 0.6, y - 0.6, y + 0.6, h - SINK, h + 9, TRIM)
            k.beam([(-17, y, h + 9.2), (-10, y, h + 10.4), (10, y, h + 10.4), (17, y, h + 9.2)], 1.0, 1.5, TRIM, (0, 1, 0))
        if k.near:
            k.box(-3, 2.5, 43, 51, h + 9.6, h + 12.2, MACHINE, TRIM, bevel=0.2)
    clutter(k, (-48.5, -14, 38.5, 48.5), h, 8.5, 4.6, s + 51)
    clutter(k, (-48.5, -8, -48.5, -29.5), h, 8.5, 5, s + 52)
    clutter(k, (13, 48.5, 3, 21), h, 8.5, 3.4, s + 53)
    for x, y, t in () if k.far else ((-47.5, 37, 17), (-9, -47, 14), (46.5, 46.5, 19), (45, 47.6, 12)):
        k.mast(x, y, h - SINK, 0.4, t)


def vaults(k, p, s):
    """Halls of unequal width side by side, their ends slid out over the street, parted by the cleft; ribs
    fly over it from one to the next."""
    h, low = 68.0, 40.0
    block(k, h, 18, 95)
    side_rhythm(k, 0, h, 18, s + 61, gaps=[(41, 50)])
    side_rhythm(k, 1, h, 18, s + 62, ribs=3)
    side_rhythm(k, 2, h, 18, s + 63, gaps=[(50, 59)])
    side_rhythm(k, 3, h, 18, s + 64, ribs=0)
    cleft(k, (-8.2, -1, -54, 54), low, h, 14)
    halls = ((-48.5, -30, -46, 40, 5, 9.5), (-28.5, -9.4, -53.5, 49, 8, 10.5), (0.4, 24, -49, 54, 6, 14), (26, 47, -40, 49.5, 3, 9))
    for i, (x0, x1, y0, y1, up, t) in enumerate(halls):
        # A storey of windows, its slab slid out, the hall on it.
        if k.near:
            fluted(k, (x0 + x1) / 2, (max(y0, -49.5) + min(y1, 49.5)) / 2, x1 - x0, min(y1, 49.5) - max(y0, -49.5), h - 1, h + up, 7.0, BANDS, head=0.9, crest=0)
            k.box(x0 - 0.3, x1 + 0.3, y0, y1, h + up - 0.9, h + up + 0.3, STONE, ROOF, bevel=0.2)
        else:
            k.box(x0, x1, y0, y1, h - SINK if up < 7 else h, h + up, BANDS, ROOF)
        q = (x0 + 0.8, x1 - 0.8, y0 + 1, y1 - 1)
        if i == 2:
            rib_hall(k, (q[0], q[1], q[2], -4), h + up, t, 7.5)
            rib_hall(k, (q[0], q[1], 9, q[3]), h + up, t * 0.82, 7.5)
        else:
            rib_hall(k, q, h + up, t, 8.0)
    if not k.far:
        # Between the two halves of the great hall: a lantern over water.
        basin(k, rect(3, 21.5, -2.4, 7.6), h + 6.3)
        glass_house(k, 12, 2.6, 3.6, h + 6.3, h + 23, 6, 0.1, 0.3)
        for i in range(k.by(7, 3, 0)):
            y = lerp(-44, 44, i / k.by(6, 2, 1)) + 3
            if abs(y - 2) < 8:
                continue
            t = 9 + 3 * math.sin(i * 1.7)
            k.beam([(-19, y, h + 17.6), (-13, y, h + 16.6 + t * 0.4), (-4.6, y, h + 13 + t), (4, y, h + 13 + t * 0.7), (9.5, y, h + 17)], 1.1, [1.2, 1.6, 2.0, 1.6, 1.2], TRIM, (0, 1, 0))
        span(k, (-9.6, -26), (1, -28), h + 2, 5)
        span(k, (-9.6, 22), (1, 24), h - 9, 4)
    clutter(k, (-48.5, -30, 41.5, 48.8), h, 6, 4, s + 71, False)
    clutter(k, (26, 48.5, -49, -41.5), h, 6, 4, s + 72, False)
    if not k.far:
        for x, y, t in ((-47.5, 47.5, 16), (47.5, -47.5, 20), (25, -46, 13)):
            k.mast(x, y, h - SINK, 0.4, t)


def plaza(k, p, s):
    """A square to stay in, level with the deck: water with a sculpture in it, a portico, a raised corner
    with its lantern, benches and lights; two broad walks across it are free. The deck is at the top."""
    h, e, foot = 90.0, 52.0, 20.0
    t = h - 3
    was, k.round = k.round, False  # (Of its sides nothing is seen from close by: the room is for what stands on it.)
    with k.heap("body"):
        k.mass(-50, 50, -50, 50, -0.35 * 90, h - 1, STONE, foot=foot, bevel=0.3, sides=[STONE] * 4 if k.near else [PIERS, BANDS, PIERS, BANDS])
        o, i = square(0, 0, 2 * e), square(0, 0, 2 * e - 1.6)
        if k.far:
            k.prism(o, h - 2, h, STONE, DECK)
        else:
            k.loft([(square(0, 0, 99), h - 3.2), (i, h - 2.6), (i, h - 1.9), (o, h - 1.6), (o, h)], STONE, DECK, TRIM)
    side_arcade(k, 0, t, foot, 6, s + 81, head=7)
    side_rhythm(k, 1, t, foot, s + 82, ribs=0)
    side_rhythm(k, 2, t, foot, s + 83, ribs=0)
    side_arcade(k, 3, t, foot, 6, s + 85, head=5)
    k.round = was
    if k.near:
        # (Little light: not the line that burns at the back of a cleft from the street to the deck.)
        k.heaps["last"][:] = [q for q in k.heaps["last"] if any(m != LAMP for _, m, _, _ in q.f)]
        return plaza_near(k, h, e)

    # The paving: arcs round the water, bands along the walks, one line of light from edge to edge.
    c = (22, 20)
    arcs = [(ring(*c, q, 48), m) for q, m in ((44, STONE), (43.2, DECK), (33, STONE), (31.6, DECK), (31.0, TRIM), (30.75, DECK))]
    walks = [(rect(-51, 51, -9.6, -8.8), STONE), (rect(-51, 51, 1.4, 2.2), STONE), (rect(-15.4, -14.6, -51, 51), STONE), (rect(-4.6, -3.8, -51, 51), STONE)]
    k.inlay(h, DECK, k.by((), arcs[:2] + walks[:1] + walks[2:3], []))
    if k.far:
        k.box(-46, -18, 40, 48, h - SINK, h + 7.5, STONE, SHELL)
        return basin(k, [(4, 10), (36, 6), (44, 14), (40, 38), (10, 34)], h)

    # (From here on, the middle mesh: the near one is plaza_near.)
    basin(k, [(5, 9), (36, 6), (45, 14), (41, 38), (10, 35)], h, 0.45, 0.9)
    with k.at(28, 27, h):
        k.box(-4.6, 4.6, -3, 3, -SINK, 0.5, STONE, bevel=0.06)
        for x, lean, w, up in BLADES:
            a, b = rect(x - w / 2, x + w / 2, -0.55, 0.55), rect(x - w * 0.12 + lean * up, x + w * 0.2 + lean * up, -0.16, 0.16)
            k.loft([(a, 0.3), ([(lerp(q[0], z[0], 0.45) + 0.35, lerp(q[1], z[1], 0.3)) for q, z in zip(a, b)], up * 0.5), (b, up)], TRIM, TRIM, TRIM, (2,))
        k.pipe([(1.0 + 3.6 * math.cos(TAU * i / 8), 0.9 * math.sin(TAU * i / 8) - 0.4, 7.2 + 3.6 * math.sin(TAU * i / 8)) for i in range(9)], 0.2, 4, STONE)
    x0, x1, y0, y1 = -47, -17, 38.5, 48
    k.box(x0 - 0.6, x1 + 0.6, y0 - 1.2, y1 + 0.6, h - SINK, h + 0.16, STONE)
    for i in range(4):
        x, up = lerp(x0, x1, i / 3), 7.4 + 1.4 * i / 3
        k.beam([(x, y1 - 0.5, h), (x, y1 - 0.2, h + up * 0.55), (x, y1 - 1.6, h + up * 0.94), (x, y0 + 3.5, h + up), (x, y0 - 2.2, h + up * 0.93)], 0.42, 0.8, TRIM, (1, 0, 0))
    portico_roof(k, x0, x1, y0, y1, h)
    k.box(x0 + 1, x1 - 1, y1 - 0.9, y1 - 0.5, h, h + 5.6, BANDS, STONE)
    for i in range(4):
        way, thick, _ = walk_rib(h, i / 3, 5)
        k.beam(way, 0.42, thick, TRIM, (0, 1, 0))
    for j in range(3):
        k.prism(corner(j), h - SINK, h + 0.15 * (j + 1), STONE, DECK)
    glass_house(k, -37, -36, 4.6, h + 0.45, h + 9.5, 6, 0.3, 0.25)
    basin(k, rect(36.4, 45, -28, -22.4), h, 0.45, 0.5)
    for x, y in LIGHTS[::3]:
        light_blade(k, x, y, h, 7.5, 0.0 if abs(x) < 25 else PI / 2)
    for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
        with k.at(turn=q * PI / 2):
            stage(k, h, e, at, 5)
            y, up = -e + 0.7, h + 0.03 * q  # (never quite level where they meet at the corners)
            for a, b in ((-e + 0.5, at - 7), (at + 7, e - 0.5)):
                k.box(a, b, y - 0.55, y + 0.55, h - SINK, up + 0.12, STONE)
                k.box(a, b, y - 0.33, y + 0.33, up + 1.0, up + 1.2, STONE, bevel=0.05)
                k.box(a, b, y - 0.1, y + 0.1, h, h + 1.1, STONE)
            for x in (at - 7, at + 7):
                k.box(x - 0.7, x + 0.7, y - 0.68, y + 0.68, h - SINK, h + 2.2, STONE, TRIM)


# What the near and the middle mesh of the square have in common.
BLADES = ((-2.6, 0.10, 1.7, 11.5), (0.2, -0.05, 2.1, 15.2), (2.7, -0.16, 1.5, 8.6))
LIGHTS = ((-17.6, -14), (-1.6, -14), (1.2, 30), (-23, 38), (10, -12.4), (34, -12.4), (-34, 5.2), (46, 4))


def portico_roof(k, x0, x1, y0, y1, h):
    v = [(x, y, z) for x, up in ((x0 - 0.5, 7.4), (x1 + 0.5, 8.8)) for y, z in ((y1 - 1.6, h + up * 0.94 + 0.3), (y0 + 3.5, h + up + 0.3), (y0 - 2.4, h + up * 0.93 + 0.12), (y0 - 2.4, h + up * 0.93 + 0.32), (y0 + 3.5, h + up + 0.56), (y1 - 1.6, h + up * 0.94 + 0.56))]
    k.put(v, [((0, 1, 2, 3, 4, 5), TRIM, 0, None), ((11, 10, 9, 8, 7, 6), TRIM, 0, None)] + [((6 + j, 6 + (j + 1) % 6, (j + 1) % 6, j), TRIM if j in (2, 5) else SHELL, 0, None) for j in range(6)])


def walk_rib(h, t, n):
    """One of the ribs over the walk that goes north, each grown from the last: its way, its thicknesses, where it stands."""
    y, up = lerp(-3, 34, t), lerp(4.6, 10.5, t ** 1.3)
    way = curve([(-19.4, y, h - 0.1), (-19.8, y, h + up * 0.5), (-17.4, y, h + up * 0.93), (-11.5, y, h + up), (-5.4, y, h + up * 0.80), (-2.2, y, h + up * 0.46), (-0.6 - t, y, h + 1.9 + 0.8 * t)], n)
    return way, [lerp(0.95, 0.30, j / n) for j in range(n + 1)], y


def corner(j):
    """The outline of a step of the raised corner."""
    return [(-49.6, -49.6), (-22 - 0.8 * j, -49.6), (-18.5 - 0.8 * j, -31 - 0.5 * j), (-28 - 0.6 * j, -21 - 0.8 * j), (-49.6, -19 - 0.8 * j)]


def stage(k, h, e, at, n):
    """What oversails the street before an opening of the balustrade."""
    half = [(at + 6 * math.cos(PI + PI * i / n), -e + 0.5 + 3.4 * math.sin(PI + PI * i / n)) for i in range(n + 1)]
    with k.heap("body"):
        k.loft([([(lerp(at, x, 0.7), -e + 0.5 + (y + e - 0.5) * 0.3) for x, y in half], h - 2.2), (half, h - 0.5), (half, h)], STONE, DECK, TRIM, *([(0,), [2] * n + [0]] if k.near else []))
    return half


def plaza_near(k, h, e):
    """The same square for who stands on it: everything within reach is built, with joints, feet, hinges and worn edges."""
    c, x0, x1, y0, y1 = (22, 20), -47, -17, 38.5, 48
    # The paving. Lines of bronze let into it; the borders of the walks and the arcs are of stones a finger proud.
    lines = [(ring(*c, 31.0, 90), TRIM), (ring(*c, 30.75, 90), DECK)]
    lines += [(rect(-51, 51, y, y + 0.06), TRIM) for y in (-42, -27, 33, 44, -9.6, -8.86, 1.4, 2.14)] + [(rect(x, x + 0.06, -51, 51), TRIM) for x in (-44, -30, 8, 36, -15.4, -14.66, -4.6, -3.86)]
    k.inlay(h, DECK, lines + [([(-50.5, -31.2), (50.5, -13.2), (50.5, -13.0), (-50.5, -31.0)], LAMP)])
    clear = lambda q: abs(q.y - (-31.1 + (q.x + 50.5) * 18 / 101)) > 1.2
    halves = []
    for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
        with k.at(turn=q * PI / 2):
            halves.append(stage(k, h, e, at, 16))
    # (From the deck up: its foot is one with it.)
    glass_house(k, -37, -36, 4.6, h, h + 9.5, 6, 0.3, 0.25)
    with by_hand(k, h):
        for q, n in ((43.6, 110), (32.3, 96)):
            coursed(k, ring(*c, q, n), (rect(-0.38, 0.38, h - 0.02, h + 0.014), [0] * 4), DECK, 9.0, 0.014, True, free=lambda q: max(abs(q.x), abs(q.y)) < 49.4 and clear(q))
        for w in (-9.2, 1.8):
            coursed(k, [(-50.4, w), (50.4, w)], (rect(-0.31, 0.31, h - 0.02, h + 0.026), [0] * 4), DECK, 4.6, 0.014, free=clear)
        for w in (-15.0, -4.2):
            coursed(k, [(w, -50.4), (w, -9.62)], (rect(-0.31, 0.31, h - 0.02, h + 0.026), [0] * 4), DECK, 4.6, 0.014, free=clear)
            coursed(k, [(w, -8.78), (w, 1.38)], (rect(-0.31, 0.31, h - 0.02, h + 0.026), [0] * 4), DECK, 4.6, 0.014)
            coursed(k, [(w, 2.22), (w, 50.4)], (rect(-0.31, 0.31, h - 0.02, h + 0.026), [0] * 4), DECK, 4.6, 0.014)
        balustrades(k, h, e, halves)

        # The water: its rim of jointed stones, the slabs one crosses it by on their piers.
        pool = [(5, 9), (36, 6), (45, 14), (41, 38), (10, 35)]
        k.prism(grown(pool, -0.45), h - 0.1, h + 0.18, WATER, WATER)
        basin_rim(k, pool, h, 0.45, 0.9)
        for i in range(7):
            x, y = 8 + 4.6 * i, 15.2 + 1.1 * i
            eased(k, rect(x + 0.5, x + 2.9, y + 0.4, y + 1.8), h, h + 0.32, TRIM, 0.01)
            eased(k, rect(x, x + 3.4, y, y + 2.2), h + 0.27, h + 0.42, DECK, 0.03)
        sculpture(k, h)
        portico(k, x0, x1, y0, y1, h)

        # Over the walk that goes north, ribs that grow from one to the next: one walks under them.
        for i in range(8):
            way, thick, y = walk_rib(h, i / 7, 11)
            k.beam(way, 0.42, thick, TRIM, (0, 1, 0), edge=0.035)
            eased(k, rect(-20.3, -18.6, y - 0.55, y + 0.55), h - 0.02, h + 0.36, DECK, 0.04)
            eased(k, square(-19.45, y, 1.35, 0.8), h + 0.34, h + 0.39, TRIM, 0.01)
            for g in (-1, 1):
                k.loft([(rect(-19.95, -18.95, y + g * 0.235 - 0.02, y + g * 0.235 + 0.02), h + 0.38), (rect(-19.85, -19.15, y + g * 0.235 - 0.02, y + g * 0.235 + 0.02), h + 1.05)], TRIM)
                without(k, -2)

        # The raised corner: three low steps with worn treads, a lantern house and its door, water beside it.
        z = h + 0.45
        for j in range(3):
            o, up = corner(j), h + 0.15 * (j + 1)
            k.prism([(max(x, 0.02 * j - 49.57), max(y, 0.02 * j - 49.57)) for x, y in grown(o, -0.03)], h - 0.05, up - 0.012, DECK, DECK)
            coursed(k, o[1:], nosed(-0.40, 0.0, up - 0.055, up + 0.004, 0.022, 1), DECK, 2.3, 0.012, blind=(0, 5))
            run(k, [Vector(q) for q in grown(o, -0.30)[1:]], nosed(-0.02, 0.02, up - 0.01, up + 0.009, 0.003, 1), TRIM)
        lantern_house(k, z)
        long = rect(-47.6, -44.4, -45, -27)
        k.prism(grown(long, -0.25), z - 0.1, z + 0.18, WATER, WATER)
        basin_rim(k, long, z, 0.4, 0.5)
        for i in range(4):
            # Fountains: blocks of bronze with a lip the water runs over.
            up = z + 0.55 + 0.5 * (i % 2)
            eased(k, square(-46, -42.4 + 4.6 * i, 1.0, 1.0), z, up - 0.10, TRIM, 0.02)
            eased(k, square(-46, -42.4 + 4.6 * i, 1.2, 1.2), up - 0.14, up, TRIM, 0.03)
            k.box(-46.3, -45.2, -42.6 + 4.6 * i, -42.2 + 4.6 * i, up - 0.03, up + 0.03, TRIM, bevel=0.012)
        nook(k, -30, -48.2, z, 8, 4.2, PI)
        nook(k, -40, -28.6, z, 9, 4.0)
        seat(k, -43.4, -42.8, -42, -34, z)

        # The fourth quarter, for sitting: nooks turned to a chain of small waters, a low stage of slid slabs.
        for x, y, w, d, a in ((4, -44.4, 9, 4.6, PI), (30, -46.4, 10, 4.6, PI), (47.4, -44, 9, 4.6, PI / 2), (3.4, -31, 8, 4.4, 0.0)):
            nook(k, x, y, h, w, d, a) if a < 3 else nook(k, x + w, y, h, w, d, a)
        for i, (x, y, w, d) in enumerate(((16, -27, 12, 8), (19, -25.4, 11, 7.4), (21.4, -26.4, 8, 6))):
            up = h + 0.15 * (i + 1)
            k.box(x + 0.03, x + w - 0.03, y - d + 0.03, y - 0.03, h - 0.05, up - 0.012, DECK)
            coursed(k, rect(x, x + w, y - d, y), nosed(-0.40, 0.0, up - 0.055, up + 0.004, 0.022, 1), DECK, 2.3, 0.012, True, (0, 5))
        for q in ((18, 25, -43.6, -39.4), (34, 38.4, -39.6, -30.6), (36.4, 45, -28, -22.4)):
            o = rect(*q)
            k.prism(grown(o, -0.22), h - 0.1, h + 0.18, WATER, WATER)
            basin_rim(k, o, h, 0.45, 0.45)
            # (A spout at the head of each.)
            x, y = (q[0] + q[1]) / 2, q[3] - 0.22
            eased(k, square(x, y, 0.62, 0.30), h + 0.44, h + 0.80, TRIM, 0.03)
            k.box(x - 0.16, x + 0.16, y - 0.42, y, h + 0.62, h + 0.66, TRIM, bevel=0.01)
        for x, y in LIGHTS:
            light_blade(k, x, y, h, 7.5, 0.0 if abs(x) < 25 else PI / 2)
        for x, y, up in ((-37, 12, 5.2), (-28, 21, 6.1), (-39, 27, 4.7)):
            parasol(k, x, y, h, up)
        for i in range(8):
            # Seats without backs near the water, with backs along the walk.
            a = (i % 4) * 7.5
            if i < 4:
                seat(k, 6 + a, 9 + a, 3.4, 4.1, h)
            else:
                seat(k, -21.9, -21.3, 8 + a * 0.8, 11 + a * 0.8, h, 1)
        # Along the walk that goes across: posts between the masts, bins by the seats.
        for x in (-32.1, -25.7, 6.4, 12.8, 25.7, 32.1):
            bollard(k, x, 1.8, h + 0.012)
        for x, y in ((4.4, 3.75), (34.4, 3.75), (-21.6, 7.0)):
            litter(k, x, y, h)


def balustrades(k, h, e, halves):
    """The edge: a balustrade with an opening on each side, never in the middle, and the stage before it."""
    for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
        with k.at(turn=q * PI / 2):
            y, up = -e + 0.7, h + 0.03 * q  # (never quite level where they meet at the corners)
            run(k, halves[q], nosed(-0.42, 0.05, h - 0.10, h + 0.055, 0.03, 2), DECK)
            for a, b in ((-e + (0.5 if q % 2 else 1.1), at - 7.8), (at + 7.8, e - (0.5 if q % 2 else 1.1))):
                coursed(k, [(a, y), (b, y)], nosed(-0.40, 0.40, h - 0.02, up + 0.14, 0.03, 1), DECK, 3.0)
                coursed(k, [(a, y), (b, y)], nosed(-0.27, 0.27, up + 1.01, up + 1.18, 0.055, 2), DECK, 3.8)
                n = max(2, round((b - a) / 6.4))
                for i in range(n + 1):
                    x = lerp(a + 0.25, b - 0.25, i / n)
                    upright_(k, square(x, y, 0.34), h + 0.1, up + 1.02, DECK)
                    k.box(x - 0.23, x + 0.23, y - 0.23, y + 0.23, h + 0.12, up + 0.27, DECK, bevel=0.025)
                    if i == n:
                        continue
                    x_, w = x + 0.17, (b - a - 0.5) / n - 0.34
                    for z, t in ((up + 0.26, 0.03), (up + 0.86, 0.022)):
                        k.box(x_, x_ + w, y - 0.03, y + 0.03, z - t, z + t, TRIM)
                        without(k, 3, 5)
                    m = round(w / 0.85)
                    for j in range(1, m):
                        g = x_ + w * j / m
                        k.box(g - 0.06 * (1 + j % 2), g + 0.06 * (1 + j % 2), y - 0.012, y + 0.012, up + 0.28, up + 0.85, TRIM)
                        without(k, 0, 1)
            for x in (at - 7, at + 7):
                # A block in two halves, the light between them; a plinth, a moulding, a cap that oversails.
                eased(k, square(x, y, 1.62, 1.5), h - 0.02, h + 0.20, DECK, 0.03)
                for g in (-1, 1):
                    top = h + (1.82 if g < 0 else 1.58)
                    upright_(k, square(x + g * 0.41, y, 0.58, 1.24), h + 0.18, top + 0.02, DECK, 0.05)
                    eased(k, square(x + g * 0.41, y, 0.64, 1.30), h + 0.18, h + 0.30, DECK, 0.02)
                    eased(k, square(x + g * 0.41, y, 0.70, 1.36), top, top + 0.15, TRIM, 0.03)
                    for d in (-1, 1):
                        with k.wall(*(((x + g * 0.41 - 0.2, y - 0.62), (x + g * 0.41 + 0.2, y - 0.62)) if d < 0 else ((x + g * 0.41 + 0.2, y + 0.62), (x + g * 0.41 - 0.2, y + 0.62)))):
                            k.box(0.03, 0.37, h + 0.46, h + 1.28, -0.02, 0.03, TRIM)
                            without(k, 0)
                k.box(x - 0.13, x + 0.13, y - 0.46, y + 0.46, h + 0.2, h + 1.44, LAMP)
                for z in (0.52, 0.94, 1.36):
                    k.box(x - 0.14, x + 0.14, y - 0.58, y + 0.58, h + z, h + z + 0.05, TRIM)
            for a, b in ((-e + 1.4, at - 8), (at + 8, e - 1.4)):
                grate(k, (a, y + 0.60), (b, y + 0.60), h, 0.2)


def sculpture(k, h):
    """Three blades that lean on nothing, a ring, on a moulded base in the water."""
    with k.at(28, 27, h):
        eased(k, rect(-4.6, 4.6, -3, 3), -0.1, 0.36, DECK, 0.05)
        eased(k, rect(-4.3, 4.3, -2.7, 2.7), 0.34, 0.5, DECK, 0.05)
        for x, lean, w, up in BLADES:
            a, b = rect(x - w / 2, x + w / 2, -0.55, 0.55), rect(x - w * 0.12 + lean * up, x + w * 0.2 + lean * up, -0.16, 0.16)
            m = [(lerp(q[0], z[0], 0.45) + 0.35, lerp(q[1], z[1], 0.3)) for q, z in zip(a, b)]
            eased(k, grown(a, 0.16), 0.48, 0.56, TRIM, 0.015)
            rings = []
            for j in range(11):
                u = j / 10
                o = [tuple((1 - u) * (1 - 2 * u) * q[i] + 4 * u * (1 - u) * r[i] + u * (2 * u - 1) * z[i] for i in (0, 1)) for q, r, z in zip(a, m, b)]
                rings.append((filleted(o, 0.05, 1)[0], lerp(0.5, up, u)))
            k.loft(rings, TRIM, TRIM, TRIM, (2,))
            without(k, -2)
        k.pipe([(1.0 + 3.6 * math.cos(TAU * i / 32), 0.9 * math.sin(TAU * i / 32) - 0.4, 7.2 + 3.6 * math.sin(TAU * i / 32)) for i in range(33)], 0.2, 9, TRIM)


def portico(k, x0, x1, y0, y1, h):
    """Along the north side: leaning ribs that carry a roof, posts in stone shoes, a wall with its doors, seats in its lee."""
    k.box(x0 - 0.57, x1 + 0.57, y0 - 1.17, y1 + 0.57, h - 0.05, h + 0.156, DECK)
    coursed(k, [(x0 - 0.6, y1 + 0.6), (x0 - 0.6, y0 - 1.2), (x1 + 0.6, y0 - 1.2), (x1 + 0.6, y1 + 0.6)], nosed(-0.42, 0.0, h + 0.10, h + 0.165, 0.022, 1), DECK, 2.4, 0.012, blind=(0, 5))
    for i in range(9):
        x, up = lerp(x0, x1, i / 8), 7.4 + 1.4 * i / 8
        k.beam([(x, y1 - 0.5, h), (x, y1 - 0.2, h + up * 0.55), (x, y1 - 1.6, h + up * 0.94), (x, y0 + 3.5, h + up), (x, y0 - 2.2, h + up * 0.93)], 0.42, [0.9, 0.8, 0.8, 0.6, 0.25], TRIM, (1, 0, 0))
        k.beam([(x, y0 + 1.8, h + 0.3), (x, y0 + 1.2, h + up * 0.97)], 0.26, 0.40, TRIM, (1, 0, 0), edge=0.02)
        eased(k, square(x, y0 + 1.78, 0.74, 0.86), h + 0.1, h + 0.44, DECK, 0.03)
        eased(k, square(x, y0 + 1.76, 0.56, 0.70), h + 0.42, h + 0.47, TRIM, 0.01)
        for s in (-1, 1):
            k.beam([(x + s * 0.17, y0 + 1.70, h + 0.46), (x + s * 0.17, y0 + 1.5, h + up * 0.5), (x + s * 0.17, y0 + 0.75, h + up * 0.96)], 0.07, [0.62, 0.30, 0.74], TRIM, (1, 0, 0))
        eased(k, rect(x - 0.32, x + 0.32, y1 - 1.04, y1 + 0.06), h + 0.1, h + 0.42, DECK, 0.03)
    portico_roof(k, x0, x1, y0, y1, h)
    # (Its purlins, and a gutter along its front.)
    for y, t in ((y0 - 0.6, 0.955), (y0 + 1.4, 0.972), (y0 + 5.6, 0.975)):
        k.bar((x0 - 0.3, y, h + 7.4 * t + 0.24), (x1 + 0.3, y, h + 8.8 * t + 0.24), 0.12, 0.2, TRIM)
    k.pipe([(x0 - 0.5, y0 - 2.46, h + 7.4 * 0.93 + 0.16), (x1 + 0.5, y0 - 2.46, h + 8.8 * 0.93 + 0.16)], 0.09, 10, TRIM)
    w = y1 - 0.9
    k.box(x0 + 1, x1 - 1, w, w + 0.4, h, h + 5.6, BANDS, STONE)
    run(k, [(x0 + 0.95, w), (x1 - 0.95, w)], nosed(-0.1, 0.07, h + 0.1, h + 0.62, 0.02, 2), DECK)
    run(k, [(x0 + 0.95, w), (x1 - 0.95, w)], nosed(-0.1, 0.09, h + 5.45, h + 5.65, 0.02, 1), TRIM, blind=())
    with k.wall((x0 + 1, w), (x1 - 1, w)):
        for x in (14.0,):
            # (Doors, each with a blind frame that keeps the windows off it.)
            k.box(x - 1.5, x + 1.5, h, h + 3.3, -0.1, 0.11, DECK)
            with k.frame(Matrix.Translation((0, 0, 0.11))):
                door(k, x, h + 0.17, 1.9, 2.5)
        for x in (3.5, 7.0, 10.5, 17.5, 21.0, 24.5):
            k.box(x - 0.09, x + 0.09, h + 0.6, h + 5.5, -0.05, 0.12, TRIM)
    for x in (-44.6, -36.0, -29.8, -22.2):
        seat(k, x, x + 3.4, w - 1.0, w - 0.35, h + 0.16, 1)
    cabinet(k, -18.9, w - 0.45, h + 0.16)
    for i in range(8):
        x = lerp(x0, x1, (i + 0.5) / 8)
        k.box(x - 0.95, x + 0.95, w - 0.20, w + 0.02, h + 5.71, h + 5.79, TRIM)
        k.box(x - 0.9, x + 0.9, w - 0.15, w + 0.05, h + 5.5, h + 5.72, LAMP)


def lantern_house(k, z):
    """The house of glass between its ribs, on a base of two courses; its door looks over the square."""
    x, y, r = -37, -36, 4.6
    o = ring(x, y, r, 6, 0.3)
    base = ring(x, y, 5.6, 6, 0.3)
    k.prism(grown(base, -0.03), z - 0.05, z + 0.296, DECK, DECK)
    coursed(k, base, nosed(-0.5, 0.0, z + 0.2, z + 0.304, 0.03, 1), DECK, 1.45, 0.012, True, (0, 5))
    run(k, grown(o, 0.02), nosed(-0.2, 0.12, z + 0.25, z + 0.62, 0.025, 2), DECK, True)
    with k.wall(o[0], o[1]):
        k.box(1.05, 3.55, z + 0.28, z + 3.25, -0.2, 0.2, TRIM)
        with k.frame(Matrix.Translation((0, 0, 0.2))):
            door(k, 2.3, z + 0.32, 1.7, 2.5)


def nook(k, x, y, z, w, d, turn=0.0):
    """A place out of the way: a screen of bronze blades on two sides, a seat in its lee, light at its foot."""
    with k.at(x, y, z, turn):
        run(k, [(w, d), (0, d), (0, d * 0.35)], nosed(-0.18, 0.18, -0.02, 0.12, 0.02, 2), DECK)
        n = int(w / 0.9)
        for i in range(n + 1):
            u, up = w * i / n, 2.5 - 0.9 * (i / n) ** 2
            upright_(k, rect(u - 0.035, u + 0.035, d - 0.14, d + 0.14), 0.10, up, TRIM, 0.012, (-2,))
        for i in range(1, int(d * 0.65 / 0.9) + 1):
            upright_(k, rect(-0.13, 0.13, d - 0.9 * i - 0.035, d - 0.9 * i + 0.035), 0.10, 2.5, TRIM, 0.012, (-2,))
        for t in (0.42, 1.45):
            run(k, [(w, d), (0, d), (0, d * 0.35)], (rect(-0.02, 0.02, t, t + 0.05), [0] * 4), TRIM, blind=())
        k.box(0.5, w - 0.6, d - 0.26, d - 0.19, 0.02, 0.09, LAMP)
        seat(k, 0.7, w * 0.62, d - 1.45, d - 0.8, 0, 1)
        # A drum of stone to put things on.
        spun(k, w * 0.8, d - 1.6, [(0.50, -0.02), (0.50, 0.06), (0.46, 0.09), (0.46, 0.55), (0.62, 0.62), (0.62, 0.70), (0.59, 0.74), (0.0, 0.74)], 18, [TRIM, TRIM, TRIM, DECK])


def light_blade(k, x, y, z, h, turn=0.0):
    """A light of the squares: two blades of bronze and the light between them."""
    with k.at(x, y, z, turn):
        if not k.near:
            k.box(-0.62, 0.62, -0.42, 0.42, -SINK, 0.32, STONE, bevel=0.04)
        else:
            eased(k, rect(-0.62, 0.62, -0.42, 0.42), -0.02, 0.30, DECK, 0.03)
            eased(k, rect(-0.54, 0.54, -0.33, 0.33), 0.29, 0.335, TRIM, 0.01)
            bolts(k, 0, 0, 0.94, 0.52, 0.335)
            for t in (0.40, 0.86):
                k.box(-0.27, 0.27, -0.20, 0.20, h * t, h * t + 0.07, TRIM, bevel=0.012)
            for s in (-1, 1):
                k.box(s * 0.36 - 0.035, s * 0.36 + 0.035, -0.17, 0.17, 0.3, 0.62, TRIM, bevel=0.012)
        for s, t in ((-1, h), (1, h * 0.86)):
            k.beam([(s * 0.42, 0, 0.2), (s * 0.24, 0, h * 0.35), (s * 0.17, 0, t)], 0.34, [0.22, 0.16, 0.07], TRIM, (0, 1, 0), edge=0.015 if k.near else 0.0)
        k.box(-0.2, 0.2, -0.07, 0.07, h * 0.42, h * 0.84, LAMP)


def parasol(k, x, y, h, up):
    """A canopy on its pole, ribbed below, a round seat about its foot."""
    spun(k, x, y, [(1.30, -0.02), (1.30, 0.32), (1.50, 0.35), (1.50, 0.42), (1.46, 0.46), (0.42, 0.46), (0.38, 0.51), (0.16, 0.55), (0.13, up - 1.1), (0.0, up - 1.1)], 32, [DECK] * 6 + [TRIM], h)
    n = 24
    k.lathe([(0, h + up - 1.12), (0.13, h + up - 1.12), (2.0, h + up - 0.62), (3.82, h + up), (3.9, h + up + 0.04), (3.9, h + up + 0.12), (3.8, h + up + 0.16), (0.25, h + up - 0.62), (0, h + up - 0.5)], n, [TRIM, SHELL, SHELL, TRIM, TRIM, TRIM], (x, y))
    for i in range(8):
        with k.at(x, y, h, TAU * i / 8):
            for a, b, t in (((0.12, 0, up - 1.18), (2.0, 0, up - 0.68), [0.14, 0.09]), ((1.98, 0, up - 0.685), (3.8, 0, up - 0.05), [0.09, 0.05])):
                k.beam([a, b], 0.06, t, TRIM, (0, 1, 0))


# ---- Towers: from the floor of the streets up; the crust hides them to about 90 m ----

def rooted(k, o, z1, tall, wall=PIERS):
    """What a tower stands on, its foot buried."""
    if k.far and len(o) > 9:
        o = o[::2]
    with k.heap("body"):
        k.loft([(o, -0.35 * tall), (o, 0), (o, z1)], [UNDER, wall], ROOF, TRIM)


def terraces(k, p, z, s, least=9.0, rise=4.0):
    """The low roofs round a tower's foot."""
    if k.near:
        clutter(k, p, z, least, rise, s, False)


def deco(k, p, s):
    """Two slabs of unequal height with the cleft between them, setbacks on two sides only, ribs that fly
    from the higher over the lower."""
    t = p["pas"]
    rooted(k, facet(rect(-80, 82, -74, 78), 14)[0], 62, 900)
    flute(k, rect(-72, 80, -64, 72), 58, 104, t * 2.3, head=8, round_=True, crest=0)
    flute(k, rect(-62, 76, -60, 58), 100, 142, t * 2.0, head=5, crest=3)
    # The higher slab and what leans on it, west and south.
    flute(k, rect(-40, 5.5, -32, 30), 138, 742, t * 1.55, beams=(300, 470, 610), oriels=2, seed=s, crest=5)
    flute(k, rect(-66, -36, -24, 20), 138, 418, t * 1.7, oriels=2, seed=s + 1, crest=4)
    flute(k, rect(-32, 1, -58, -28), 138, 356, t * 1.7, oriels=1, seed=s + 2, crest=4)
    if not k.far:
        flute(k, rect(-55, -36, -30, 6), 400, 522, t * 1.8, BANDS, oriels=1, seed=s + 3, crest=3)
        flute(k, rect(-25, -3, -47, -28), 340, 474, t * 1.8, BANDS, oriels=1, seed=s + 4, crest=3)
        flute(k, rect(18, 46, 32, 62), 138, 292, t * 1.8, oriels=1, seed=s + 5, crest=3)
        flute(k, rect(44, 69, -20, 18), 138, 226, t * 1.8, BANDS, crest=3)
    # The lower one, its roof cut aslant.
    flute(k, rect(14.5, 48, -25, 37), 138, 612, t * 1.55, beams=(250, 390, 520), oriels=2, seed=s + 6, shear=(PI / 2, 0.42))
    # The crown: three steps, each slid from the last, and a lantern.
    flute(k, rect(-36, 0, -27, 21), 736, 792, t * 1.5, BANDS, round_=True, crest=3)
    flute(k, rect(-33, -9, -20, 14), 788, 832, t * 1.4, crest=3)
    if not k.far:
        glass_house(k, -22, -4, 8, 830, 862, 6, 0.2, 0.4)
        for i in range(k.by(4, 2, 0)):
            y = -18 + 13.5 * i if k.near else -14 + 30 * i
            q = [(2, y, 640, 3), (5.6, y, 718 + 4 * i, 4), (14, y, 744 - 5 * i, 5), (28, y, 738 - 8 * i, 5), (42, y, 706 - 12 * i, 4), (49.6, y, 652 - 16 * i, 3.4), (50, y, 560 - 24 * i, 3), (50, y, 470 - 30 * i, 2.4)]
            q = curve(q, 14) if k.near else q
            k.beam([v[:3] for v in q], 2.4, [v[3] for v in q], TRIM, (0, 1, 0))
        for x, y in ((-40.4, -32), (-40.4, 30)):
            k.beam([(x, y, 420), (x - 0.6, y, 700), (x - 0.6, y, 778), (x + 5, y * 0.92, 800)], 3, [2, 4, 4, 1.5], TRIM)
    cleft(k, (6.2, 13.8, -90, 90), 84, 760, 52, top=600, deep=24)
    k.mast(-22, -4, 828, 1.6, 71.5, 6)
    if not k.far:
        k.mast(-30, 10, 830, 0.8, 44, 5)
        k.mast(24, 2, 600, 0.7, 40, 5)
    terraces(k, (-60, -42, 24, 56), 142, s + 11)
    terraces(k, (48, 74, 22, 56), 142, s + 12)
    terraces(k, (6, 74, -58, -28), 142, s + 13, 11)


def twin(k, p, s):
    """Two unequal blades parted by the cleft, tied by spans and by a hall hung between them."""
    a = [(-60, -12), (-34, -35), (-7.5, -40), (-7.5, 36), (-30, 33), (-60, 12)]
    b = [(7.5, -32), (32, -28), (55, -8), (55, 9), (32, 36), (7.5, 40)]
    rooted(k, facet([(-70, -30), (-30, -50), (34, -48), (70, -20), (70, 28), (36, 50), (-34, 50), (-70, 26)], 6)[0], 70, 700, BANDS)
    if not k.far:
        flute(k, [(-64, -24), (-28, -45), (30, -43), (64, -16), (64, 22), (32, 45), (-30, 45), (-64, 22)], 66, 112, 13, head=6, crest=3)
    # Each blade in slabs slid a little toward the cleft, the upper narrower.
    flute(k, a, k.by(108, 108, 60), 330, 8.0, beams=(190, 268), oriels=2, seed=s, crest=3.5)
    flute(k, [(x * 0.93 - 0.5, y * 0.92) for x, y in a], 324, 540, 8.0, beams=(400, 470), oriels=2, seed=s + 1, crest=3.5)
    flute(k, [(x * 0.84 - 1.2, y * 0.82 + 1) for x, y in a], 534, 640, 9.0, BANDS, shear=(PI, 0.55), seed=s + 2)
    flute(k, b, k.by(108, 108, 60), 296, 8.0, beams=(200,), oriels=2, seed=s + 3, crest=3.5)
    flute(k, [(x * 0.92 + 0.6, y * 0.9 - 1) for x, y in b], 290, 470, 8.0, BANDS, shear=(0.0, 0.5), oriels=1, seed=s + 4)
    with k.heap("add"):
        # A fin of bronze up the outer edge of each, over its roof.
        if not k.far:
            k.beam([(-60.6, 0, 100), (-60.6, 0, 320), (-56.8, 0, 334), (-56.8, 0, 540), (-52.2, 0, 552), (-52.2, 0, 640), (-51.0, 0, 676)], 3.0, 4.0, TRIM, (0, 1, 0))
            k.beam([(55.6, 0, 100), (55.6, 0, 290), (52.0, 0, 302), (52.0, 0, 470), (50.6, 0, 506)], 3.0, 4.0, TRIM, (0, 1, 0))
    cleft(k, (-7.6, 7.6, -60, 60), 78, 720, 400, spans=False, top=450, deep=30)
    if not k.far:
        for i, z in enumerate((150, 212, 262, 428, 452)):
            y = (-20, 14, -6, 20, -24)[i]
            span(k, (-9, y), (9, y + (i % 2) * 6 - 3), z, (7, 5, 9, 5, 7)[i], 3.0)
    # The hung hall: longer than the blades are deep, carried by hangers from two arms.
    hall = [(-9.4, -50), (9.4, -46), (9.4, 40), (-9.4, 54)]
    with k.heap("add"):
        k.loft([([(x * 0.7, y * 0.94) for x, y in hall], 330), (hall, 336), (hall, 356), ([(x * 0.8, y * 0.95) for x, y in hall], 362)], [TRIM, BANDS, SHELL], SHELL, TRIM, edges=None)
    if not k.far:
        for y in (-44, -22, 0, 22, 44)[:: k.by(1, 2, 1)]:
            k.beam([(-7.4, y * 0.8, 408), (0, y, 414), (7.4, y * 0.8, 408)], 2.2, 3.4, TRIM)
            k.box(-0.7, 0.7, y - 0.7, y + 0.7, 360, 413, TRIM)
            if k.near:
                k.loft([([(x * 1.03, y + d) for x, d in ((-9.4, -0.8), (9.4, -0.8), (9.4, 0.8), (-9.4, 0.8))], 334), ([(x * 1.03, y + d) for x, d in ((-9.4, -0.8), (9.4, -0.8), (9.4, 0.8), (-9.4, 0.8))], 358)], TRIM)
    k.mast(-40, 2, 620, 1.6, 79, 6)
    if not k.far:
        k.mast(-34, 9, 620, 1.0, 58, 5)
        k.mast(40, -2, 450, 1.2, 76, 5)
    terraces(k, (-62, -36, 28, 40), 112, s + 9)


def fin(k, p, s):
    """A spire of three blades of unequal height round a core in five pieces; it opens at the top in a
    fork, and arches tie the blades."""
    blades = ((PI / 2 + 0.2, 53, 792, 8.0), (PI / 2 + 2.35, 50, 640, 7.0), (PI / 2 - 2.0, 47, 470, 7.0))
    rooted(k, ring(0, 0, 40, 6, 0.3), 70, 800)
    if k.far:
        with k.heap("body"):
            k.loft([(ring(0, 0, 34, 6, 0.3), 60), (ring(0, 0, 15, 6, 0.6), 570)], PIERS, ROOF, TRIM)
    z0, r = 60, 34
    for i, z1 in enumerate((190, 310, 415, 500, 565)):
        o = ring(1.5 * math.sin(i * 2.1), 1.5 * math.cos(i * 2.1), r, 6, 0.3 + 0.16 * i)
        if k.far:
            break
        flute(k, o, z0 - 4, z1, 7.4 - 0.6 * i, (PIERS, BANDS)[i % 2], head=6, crest=4, oriels=2, seed=s + i, beams=((z0 + z1) / 2,))
        z0, r = z1, r * 0.80
    if not k.far:
        glass_house(k, 0, 0, 9, 562, 600, 6, 0.4, 0.3)
    for a, out, top, w in blades:
        c, q = math.cos(a), math.sin(a)
        m = k.by(8, 4, 2)
        prof = []
        for j in range(m + 1):
            t = j / m
            # Broad for long, then drawn in fast: a blade, not a cone.
            prof.append((lerp(4, 9, t), 13.5 + (out - 13.5) * (1 - t ** 1.5) * (1 - 0.3 * t), top * t))
        rings = [(rect(x0, x1, -w / 2 * (1 - 0.6 * j / m), w / 2 * (1 - 0.6 * j / m)), z) for j, (x0, x1, z) in enumerate(prof)]
        with k.at(turn=a):
            if k.far:
                # (In one piece from below the ground.)
                with k.heap("body"):
                    k.loft([(rings[0][0], -280), rings[1], rings[2]], STONE, TRIM, TRIM)
                continue
            with k.heap("body"):
                k.box(20, out, -w / 2, w / 2, -280, 1, UNDER)
            k.loft(rings, STONE, TRIM, TRIM)
            if not k.far:
                # Its edge in bronze, a slit of windows down each flank.
                k.beam([(x1 + 0.3, 0, max(z, 1)) for x0, x1, z in prof], w * 0.34, 2.6, TRIM, (0, 1, 0))
            if k.near:
                for j in range(1, m - 1):
                    (_, x0, z0_), (_, x1, z1_) = prof[j], prof[j + 1]
                    d = w / 2 * (1 - 0.6 * j / m)
                    for g in (-1, 1):
                        a_, b_ = sorted((g * (d - 1.2), g * (d + 0.5)))
                        k.box(x1 * 0.62, x1 * 0.80, a_, b_, z0_ + 6, z1_ - 8, BANDS, TRIM)
                    k.box(3, x1 + 1.4, -d - 0.7, d + 0.7, z0_ - 1.2, z0_ + 1.6, TRIM if j % 2 else STONE)
    if not k.far:
        # Arches from blade to blade, higher and shorter each time.
        for i, (u, v, z, out) in enumerate(((0, 1, 150, 41), (1, 2, 120, 38), (2, 0, 205, 35), (0, 1, 330, 31), (2, 0, 372, 25), (0, 1, 500, 21))[:: k.by(1, 2, 1)]):
            a, b = blades[u][0], blades[v][0]
            b = b + TAU if b < a and u == 2 else b
            m = k.by(8, 4, 2)
            pts = [(out * math.cos(lerp(a, b, j / m)), out * math.sin(lerp(a, b, j / m)), z + 16 * math.sin(PI * j / m)) for j in range(m + 1)]
            k.pipe(pts, 1.5, k.by(5, 4, 3), TRIM)
    # They part at the top: a fork of three prongs.
    c, q = math.cos(blades[0][0]), math.sin(blades[0][0])
    k.mast(11 * c, 11 * q, 755, 1.2, 45, 6)


def arch(k, p, s):
    """A slab carried by ribs that rise from one side, pass over it and come down hanging on the other."""
    rooted(k, facet(rect(-40, 42, -26, 24), 6)[0] if not k.far else rect(-40, 42, -26, 24), 56, 450)
    if not k.far:
        flute(k, rect(-38, 36, -22, 21), 52, 88, 11, head=5, crest=0, round_=True)
    flute(k, rect(-30, 1, -14, 12), 50, 372, 6.2, beams=(150, 220, 300), oriels=3, seed=s, crest=3)
    flute(k, rect(8, 25, -11, 14), 50, 292, 6.2, BANDS, beams=(140, 210), oriels=3, seed=s + 1, shear=(0.0, 0.5))
    if not k.far:
        flute(k, rect(-24, -4, -21, -13), 80, 238, 7.6, oriels=1, seed=s + 2, crest=2.5)
        flute(k, rect(-20, -2, 11, 20), 80, 310, 7.6, BANDS, oriels=1, seed=s + 3, crest=2.5)
        flute(k, rect(-27, -7, -10, 8), 368, 390, 7, BANDS, head=3, crest=2)
    cleft(k, (1.6, 7.4, -40, 40), 60, 400, 46, top=270, deep=10)
    # The ribs, each lower and shorter than the one before it.
    ribs = ((-17, 1.0, 236), (-6, 0.955, 168), (5, 0.90, 262), (16, 0.835, 300)) if not k.far else ((-12, 1.0, 230), (9, 0.9, 260))
    for i, (y, f, end) in enumerate(ribs):
        pts = [(40.2, 0), (40.0, 120), (38.2, 232), (33.5, 322), (24, 388), (10, 430), (-7, 444), (-23, 432), (-35, 398), (-41.5, 346)]
        pts = [(x, z if z < 60 else 60 + (z - 60) * f) for x, z in pts] + [(-43, max(end, 40))]
        pts = curve(pts, 20) if k.near else pts if not k.far else [pts[j] for j in (0, 2, 4, 6, 8, 10)]
        n = len(pts)
        k.beam([(x, y, z) for x, z in pts], k.by(3.6, 3.6, 6), [lerp(8.5, k.by(2.6, 2.6, 4), (j / (n - 1)) ** 1.3) for j in range(n)], TRIM if i != 1 else STONE, (0, 1, 0))
        with k.heap("body"):
            k.box(35, 44.6, y - 2.6, y + 2.6, -157, 6, STONE)
        if k.near:
            # Tied to the slab: struts, higher and higher.
            for z in (110, 186, 262):
                k.bar((26 if z < 270 else 10, y, z - 10), (41 - (z - 110) * 0.03, y, z), 1.0, 1.2, TRIM)
            k.bar((-30, y, end + 24), (-42.4, y, end + 30), 1.0, 1.4, TRIM)
            k.bar((-14, y, 384), (-14, y, 60 + 376 * f), 0.8, 0.8, TRIM)
    if not k.far:
        for x, z in ((41.5, 150), (37, 276), (17, 408), (-7, 436), (-29, 408), (-42, 330)):
            f = 0.90 if z > 60 else 1
            k.bar((x, -17, 60 + (z - 60) * 1.0), (x, 16, 60 + (z - 60) * 0.835), 1.0, 1.2, TRIM)
        # A lantern hangs under the crown, before the slab.
        glass_house(k, -36.6, -0.5, 5.6, 300, 336, 6, 0.0, 0.0)
        k.bar((-36.6, -0.5, 335), (-36.6, -0.5, 372), 0.5, 0.5, TRIM)
        for y in (-6, 5):
            k.bar((-36.6, -0.5, 368), (-39.4, y, 366), 0.8, 0.8, TRIM)
        # Balconies on the face of the slab, no two alike.
        if k.near:
            r = random.Random(s)
            for i in range(12):
                z, y = 104 + 21 * i, r.uniform(-9, 3)
                d = r.uniform(2.5, 5.5)
                k.box(-30 - d, -29, y, y + r.uniform(5, 9), z, z + 1.2, STONE, DECK)
                k.box(-30 - d, -30 - d + 0.3, y, y + 5, z + 1, z + 2.2, TRIM)
    k.mast(-17, -1, 386 if not k.far else 370, 0.9, 40, 5)


def needle(k, p, s):
    """Three slender blades of unequal height bound by bronze collars, light between them."""
    parts = (((-3.2, 0.6), 7.6, 856, 0.2), ((5.4, 4.6), 5.6, 612, 1.1), ((2.4, -7.6), 5.0, 404, 0.6))
    rooted(k, ring(0.5, 0, 18.5, 7, 0.4), 40, 900)
    for i, ((x, y), r, top, a) in enumerate(parts):
        z0, q = 30, r
        cuts = (0.34, 0.64, 1.0) if not k.far else (1.0,)
        for j, f in enumerate(cuts):
            z1 = lerp(30, top, f)
            o = [(x * (1 - 0.2 * j) + q * math.cos(a + g), y * (1 - 0.2 * j) + q * 0.74 * math.sin(a + g)) for g in (0.3, 1.5, 2.6, 3.7, 5.2)]
            if k.near:
                flute(k, o, z0 - 3, z1, 5.0 - 0.4 * j, (BANDS, PIERS)[(i + j) % 2], head=5, crest=1.6, beams=tuple(range(int(z0) + 50, int(z1) - 30, 70)))
            else:
                with k.part(), k.heap("body"):
                    k.prism(o, z0 - 3, z1, PIERS)
            z0, q = z1, q * 0.80
    # Legs that leave the crust, collars, pods hung on them.
    for i, a in enumerate((0.5, 2.4, 4.4)):
        c, q = math.cos(a), math.sin(a)
        top = (250, 150, 200)[i]
        k.beam([(17 * c, 17 * q, 0), (16.4 * c, 16.4 * q, 40), (13.5 * c, 13.5 * q, top * 0.55), (7.6 * c, 7.6 * q, top)], 2.4, [4.5, 4, 3, 2], TRIM if not k.far else STONE, (-q, c, 0))
        with k.heap("body"):
            k.box(17 * c - 2, 17 * c + 2, 17 * q - 2, 17 * q + 2, -310, 4, UNDER)
    collars = ((128, 17.0, 7), (222, 13.0, 4), (300, 14.0, 5), (366, 17.0, 13), (412, 12.0, 4), (520, 12.0, 5), (596, 14.5, 15), (690, 9.4, 4), (776, 9.4, 9))
    for i, (z, r, t) in enumerate(collars[:: k.by(1, 1, 3)]):
        c = (1.2 - 0.006 * z + 1.4 * math.sin(i * 2.3), 1.0 * math.cos(i * 1.7))
        o = [(c[0] + r * f * math.cos(a), c[1] + r * f * math.sin(a)) for a, f in ((0.2 + i, 1.0), (1.4 + i, 0.86), (2.5 + i, 1.0), (3.8 + i, 0.8), (5.1 + i, 0.95))]
        if not k.near:
            # (All of them, or it would be thinner from afar.)
            k.loft([(o, z), (o, z + t * 1.6)] if k.far else [(grown(o, -r * 0.28), z - t * 0.7), (o, z), (o, z + t)], [SHELL, BANDS] if not k.far else SHELL, ROOF, TRIM)
            continue
        k.loft([(grown(o, -r * 0.28), z - t * 0.7), (o, z), (o, z + t * 0.3), (grown(o, -0.5), z + t * 0.3 + 0.01 * t), (grown(o, -0.5), z + t * 0.8), (o, z + t * 0.8 + 0.01 * t), (o, z + t)], [SHELL, TRIM, TRIM, BANDS, TRIM, TRIM], DECK, TRIM)
        if k.near and t > 5:
            parapet(k, grown(o, -0.3), z + t, 1.1, 0.2, TRIM)
            for j in range(5):
                a = j * 1.26 + i
                k.bar((c[0] + r * 0.72 * math.cos(a), c[1] + r * 0.72 * math.sin(a), z - 0.2), (c[0] + r * 0.4 * math.cos(a), c[1] + r * 0.4 * math.sin(a), z - r * 0.8), 0.5, 0.7, TRIM)
    if not k.far:
        # The light between the blades.
        k.box(1.0, 1.5, -0.3, 0.2, 40, 600, LAMP)
    k.mast(-1.6, 0.4, 850, 1.2, 49.8, 6)
    if not k.far:
        k.mast(4.4, 3.6, 608, 0.7, 62, 5)
        k.mast(2.0, -6.0, 400, 0.6, 46, 5)
        if k.near:
            for z in (868, 876, 883):
                k.bar((-4.4, 0.4, z), (1.2, 0.4, z), 0.3, 0.3, TRIM)


def lantern_tower(k, p, s):
    """A faceted shaft whose ribs leave it, hold a tall lantern off its axis and close over it."""
    o = [(-34, -30), (8, -42), (40, -22), (42, 14), (14, 40), (-28, 36), (-42, 6)]
    rooted(k, facet([(x * 1.36, y * 1.3) for x, y in o], 5)[0], 64, 550)
    if not k.far:
        flute(k, [(x * 1.24, y * 1.2) for x, y in o], 60, 104, 13, head=6, round_=True, crest=3)
    flute(k, o, 58, 216, 7.6, beams=(110, 164), oriels=2, seed=s, crest=3)
    flute(k, [(x * 0.9 + 1.5, y * 0.9) for x, y in o], 210, 292, 7.4, BANDS, oriels=1, beams=(252,), seed=s + 1, crest=3)
    if not k.far:
        flute(k, [(x * 0.62 + 2, y * 0.62) for x, y in o], 288, 312, 8, head=4, crest=0)
    cleft(k, (3, 10, -64, -10), 70, 330, 40, top=288, deep=3)
    # The glass, wider then drawn in, its floors, its roof aslant.
    g = [(x * 0.70 + 4, y * 0.70 + 1) for x, y in o]
    f = lambda q, dx: [(4 + dx + (x - 4) * q, 1 + (y - 1) * q) for x, y in g]
    levels = ((0.82, 0, k.by(306, 306, 280)), (1.0, 0, 338), (1.08, 0.5, 384), (0.96, 1.5, 430), (0.70, 3.5, 474), (0.34, 6.5, 508))
    k.loft([(f(q, d), z) for q, d, z in (levels if not k.far else levels[::2] + levels[-1:])], BANDS, SHELL, TRIM)
    if not k.far:
        for i, z in enumerate(range(322, 500, k.by(17, 40, 1))):
            j = next(j for j in range(5) if levels[j + 1][2] >= z)
            a, b = levels[j], levels[j + 1]
            t = (z - a[2]) / (b[2] - a[2])
            q, d = lerp(a[0], b[0], t), lerp(a[1], b[1], t)
            k.loft([(f(q * 1.035, d), z), (f(q * 1.035, d), z + 1.6)], TRIM, TRIM, TRIM)
    # The ribs: out of the corners of the shaft, round the glass, unequal, over the top.
    tops = (536, 498, 548, 512, 528, 486, 520)
    for i, (x, y) in enumerate(o):
        l = math.hypot(x - 4, y - 1)
        c, q = (x - 4) / l, (y - 1) / l
        if k.far and i % 2:
            continue
        way = [(l + 1.0, 120), (l + 1.4, 286), (l * 0.98 + 5, 336), (l * 0.93 + 6, 384), (l * 0.80 + 6, 432), (l * 0.52 + 5, 478), (l * 0.18 + 4, 508), (1.6, tops[i])]
        way = curve(way, 14) if k.near else [way[j] for j in ((0, 2, 4, 6, 7) if not k.far else (0, 3, 5, 7))]
        n = len(way)
        k.beam([(4 + c * d, 1 + q * d, z) for d, z in way], k.by(2.4, 2.8, 4), [lerp(6, 1.6, j / (n - 1)) for j in range(n)], TRIM, (-q, c, 0))
        if k.near:
            for d, z, e in ((l * 0.93 + 5, 384, l * 0.72), (l * 0.6 + 5, 468, l * 0.44)):
                k.bar((4 + c * e, 1 + q * e, z), (4 + c * d, 1 + q * d, z + 3), 0.9, 1.1, TRIM)
    k.mast(10, 1, 500, 1.4, 50, 6)


def strata(k, p, s):
    """Broad polygons of terraces heaped on one another, each smaller than the one under it and slid off it, round
    two slabs that come out at the top; the cleft splits the heap from the front."""
    r = random.Random(s)
    rooted(k, facet([(-72, -84), (62, -92), (94, -8), (52, 86), (-60, 82), (-94, 6)], 8)[0] if not k.far else [(-70, -84), (62, -88), (92, 0), (50, 84), (-88, 60)], 40, 320, BANDS)
    # Its height, its thickness, its radius, where its middle is, its turn.
    plates = ((42, 24, 95, (0, 0), 0.2), (75, 20, 86, (6, -8), 1.0), (103, 26, 76, (-9, 5), 0.5), (137, 16, 66, (9, 7), 1.5), (161, 26, 56, (-6, -7), 0.9), (195, 15, 46, (5, 5), 0.1), (217, 22, 37, (-4, 0), 1.9))
    outlines = []
    for i, (z, t, rad, c, a) in enumerate(plates):
        n = 6 - i % 2
        o = []
        for j in range(n):
            f = rad * (0.95 + 0.13 * r.random())
            g = a + TAU * (j + 0.3 * r.random()) / n
            o.append((min(max(c[0] + f * math.cos(g), -98.5), 98.5), min(max(c[1] + f * math.sin(g), -98.5), 98.5)))
        outlines.append(o)

    def reach(o, g):
        """How far an outline goes from the axis, that way."""
        x, y, best = math.cos(g), math.sin(g), 0.0
        for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
            d = x * (by - ay) - y * (bx - ax)
            if abs(d) > 1e-6 and (ay * x - ax * y) * (by * x - bx * y) <= 0:
                best = max(best, (ax * (by - ay) - ay * (bx - ax)) / d)
        return best
    for i, ((z, t, rad, c, a), o) in enumerate(zip(plates, outlines)):
        below = plates[i - 1][0] + plates[i - 1][1] if i else 36
        inner = lambda f: [(c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f) for x, y in o]
        if k.far:
            # (One in two of them, down to the last.)
            if i % 2 == 0:
                with k.heap("body"):
                    k.prism([(reach(o, a + TAU * j / 5) * math.cos(a + TAU * j / 5), reach(o, a + TAU * j / 5) * math.sin(a + TAU * j / 5)) for j in range(5)], (below if i < 2 else plates[i - 2][0] + plates[i - 2][1]) - 2, z + t, BANDS, DECK, TRIM)
            continue
        # A dark storey set back, a keel, a storey or three of glass between two lips, the terrace.
        lip = 2.2
        if not k.near:
            k.loft([(inner(0.80), below - 0.6), (inner(0.80), z - 4), (inner(0.92), z), (o, z + lip * 0.6), (o, z + t)], [BANDS, SHELL, TRIM, BANDS], DECK, TRIM)
            continue
        k.loft([(inner(0.80), below - 0.6), (inner(0.80), z - 1)], BANDS)
        k.loft([(inner(0.78), z - 5), (inner(0.90), z), (inner(0.98), z + lip * 0.6), (o, z + lip * 0.6 + 0.1), (o, z + lip)], [SHELL, SHELL, TRIM, STONE], STONE, TRIM)
        k.loft([(inner(0.955), z + lip - 0.4), (inner(0.955), z + t - lip + 0.4)], BANDS)
        q, e = facet(o, 1.6)
        k.prism(q, z + t - lip, z + t, STONE, DECK, TRIM, bevel=0.4, edges=e)
        parapet(k, grown(o, -0.8), z + t, 1.2, 0.5)
        for (x0, y0), (x1, y1) in zip(o, o[1:] + o[:1]):
            # Blades before the glass, a frame now and then, a belt where it is high.
            l = math.dist((x0, y0), (x1, y1))
            with k.wall((x0, y0), (x1, y1)):
                m = max(2, int(l / 11.5))
                for j in range(m):
                    x = l * (j + 0.5) / m
                    k.box(x - 0.45, x + 0.45, z + lip - 0.3, z + t - lip + 0.3, -3.6, 0.5 if j % 3 == 1 else -0.6, TRIM if j % 3 == 1 else STONE)
                if t > 18:
                    k.box(3, l - 3, z + t * 0.52, z + t * 0.52 + 1.2, -6, -0.2, STONE, DECK)
                if t > 18 and i % 2 == 0:
                    x = l * r.uniform(0.25, 0.6)
                    k.box(x, x + 10, z + lip + 1, z + t * 0.52 - 1, -6, 2.6, PLATES, ROOF)
        # Gardens, water and halls on what the next leaves free, set along its edge.
        if i + 1 < len(plates):
            for j in range(8):
                g = a + TAU * (j + 0.35 * r.random()) / 8
                u, v = reach(outlines[i + 1], g) + 2.5, reach(o, g) - 3.4
                if v - u < 4.4 or abs(math.cos(g) * (u + v) / 2) < 14 and math.sin(g) < 0:
                    continue
                v = min(v, u + 13)
                w = min(r.uniform(9, 17), 0.42 * u)
                with k.at(turn=g):
                    q = (u + 0.6, v, -w / 2, w / 2)
                    [lambda: k.box(*q, z + t - SINK, z + t + 0.8, STONE, DECK, bevel=0.1), lambda: basin(k, rect(*q), z + t), lambda: rib_hall(k, q, z + t, min(6.0, (v - u) * 0.6), 4.5)][(0, 1, 0, 2)[(i + j) % 4]]()
                    if (i + j) % 2 == 0:
                        k.box(q[0] + 0.7, q[1] - 0.7, -w * 0.4, w * r.uniform(0.05, 0.4), z + t + 0.5, z + t + 2.4, SHELL)
    # The two slabs it is heaped round.
    flute(k, rect(-21, -4, -18, 19), k.by(228, 228, 238), 304, 6.4, crest=3, beams=(270,), oriels=1, seed=s + 1)
    flute(k, rect(4, 19, -13, 22), k.by(228, 228, 238), 276, 6.4, BANDS, crest=3, oriels=1, seed=s + 2)
    with k.heap("carve"):
        # (After the terraces are there.)
        k.box(-3.9, 3.9, -112, -14 if not k.far else -20, 48, 236, TRIM)
    if not k.far:
        with k.heap("last"):
            k.box(-0.4, 0.4, -14.5, -13.5, 50, 236, LAMP)
            for i, (y, z) in enumerate(((-66, 82), (-52, 118), (-40, 150), (-34, 184), (-25, 214))):
                k.box(-6, 6, y, y + (9, 6)[i % 2], z, z + 2.2, TRIM, DECK)
    if k.far:
        return
    # Ribs that leave the ground, touch the lip of every terrace and close on the slabs.
    for i, g in enumerate((0.45, 1.75, 2.75, 3.7, 5.6)[:: k.by(1, 2, 1)]):
        c, q, end = math.cos(g), math.sin(g), (262, 292, 300, 288, 258)[i * k.by(1, 2, 1)]
        path = [(min(reach(outlines[0], g) + 2.0, 97.5 / max(abs(c), abs(q))), 30)]
        for (z, t, *_), o in zip(plates, outlines):
            path.append((min(min(reach(o, g) + 2.2, path[0][0]), path[-1][0] - 0.5), z + t - 1))
        path.append((16.0, end))
        path = curve(path, 16) if k.near else path
        k.beam([(x * c, x * q, z) for x, z in path], 2.0, [lerp(4.6, 1.8, j / (len(path) - 1)) for j in range(len(path))], TRIM, (-q, c, 0))
    glass_house(k, 11, 6, 5.6, 275, 296, 6, 0.2, 0.3)
    rib_hall(k, (-20, -5, -17, 12), 304, 6.0, 6)
    k.mast(-12, 16, 302, 0.8, 17.6, 5)


def cascade(k, p, s):
    """A sheer slab, the cleft, and on its other side homes and gardens that come down storey by storey,
    in three masses that never step together."""
    rooted(k, rect(-107, 104, -104, 104), 22, 300)
    # The slab: three pieces slid along the cleft.
    flute(k, rect(24, 52, -98, 40), 18, 262, 9.6, beams=(120, 190), oriels=3, seed=s, crest=4)
    flute(k, rect(28, 58, 10, 100), 18, 226, 9.6, BANDS, oriels=2, seed=s + 1, crest=4)
    flute(k, rect(26, 47, -66, 22), 256, 292, 9, BANDS, crest=3)
    if not k.far:
        flute(k, rect(54, 82, -86, -12), 18, 128, 10.5, oriels=2, seed=s + 2, crest=3)
        flute(k, rect(54, 96, -2, 64), 18, 82, 10.5, BANDS, oriels=1, seed=s + 3, crest=3)
        flute(k, rect(78, 100, -70, -30), 18, 66, 10.5, crest=3)
    # The homes. Each mass: its stretch along the cleft, its height, how far out it begins.
    rise = k.by(6.0, 18.0, 66.0)
    masses = ((-101, -38, 206, -104, 5), (-36, 26, 250, -78, 9), (28, 101, 162, -104, 14))
    for n, (y0, y1, top, out, salt) in enumerate(masses):
        r = random.Random(s + salt)
        steps = [r.uniform(0.0, 1.0) for _ in range(12)]
        m = int((top - 20) / rise)
        for i in range(m):
            z = 20 + rise * i
            u = z / top
            # Down in runs: terraces of three storeys, then a long one.
            j = int(u * 9)
            t = min(1.0, (j + 0.75 * steps[j] * (u * 9 - j > 0.35)) / 9)
            x0 = lerp(out, 1.0, t ** 0.92)
            slip = 3.2 * math.sin(j * 1.9 + salt)
            a, b = y0 + max(slip, 0), y1 + min(slip, 0)
            if not k.near:
                k.box(x0, 15, a, b, z - 0.1, z + rise, BANDS, DECK)
                continue
            k.box(x0 + 3.4, 15, a + 1.4, b - 1.4, z - 0.2, z + rise - 0.9, BANDS, ROOF)
            k.box(x0, 15, a, b, z + rise - 1.0, z + rise, STONE, DECK)
            k.box(x0, x0 + 0.5, a, b, z + rise - 0.2, z + rise + 1.0, STONE)
            if i % 2 == 0:
                for q in range(int((b - a) / 20)):
                    y = a + (b - a) * (q + 0.3 + 0.4 * steps[(i + q) % 12]) / int((b - a) / 20)
                    k.box(x0 + 0.6, x0 + 4, y - 0.4, y + 0.4, z - 0.1, z + rise - 0.9, STONE)
            if i % 3 == 1:
                y = lerp(a + 6, b - 14, steps[i % 12])
                k.box(x0 + 1.2, x0 + 3.0, y, y + r.uniform(6, 13), z + rise - SINK, z + rise + 0.9, STONE, DECK)
            if i % 7 == 4:
                y = lerp(a + 4, b - 12, steps[(i + 5) % 12])
                k.box(x0 - 3.2, x0 + 4, y, y + 8, z + 0.2, z + rise - 0.6, PLATES, ROOF)
        if k.near:
            glass_house(k, 5, lerp(y0, y1, 0.5), 5, 20 + rise * m - 0.4, 20 + rise * m + 15, 6, 0.3, 0.3)
    cleft(k, (15.4, 23.6, -112, 112), 24, 330, 60, top=196, deep=80)
    if not k.far:
        for i, (y, z) in enumerate(((-70, 196), (-52, 130), (-6, 240), (12, 176), (6, 104), (60, 150), (76, 92))):
            span(k, (13, y), (27, y + 4), z, 6, 2.4)
        for i, y in enumerate((-90, -58, -26, 6)[:: k.by(1, 2, 1)]):
            # Ribs up the slab, over the cleft, onto the homes.
            z = (206, 212, 252, 250)[(0, 1, 2, 3)[i * k.by(1, 2, 1)]]
            q = [(53.6, y, 220), (52.5, y, 262), (46, y, 284), (34, y, 292), (20, y, 280), (8, y, z - 2)]
            q = [(53, y, 60)] + (curve(q, 10) if k.near else q[::2] + q[-1:])
            k.beam(q, 2.0, 3.0, TRIM, (0, 1, 0))
        basin(k, rect(-100, -84, -28, 18), 22)
        terraces(k, (56, 100, 68, 100), 22, s + 21, 12, 6)
        terraces(k, (-104, -82, -34 + 56, 26), 22, s + 22)
    k.mast(36, -20, 288, 0.8, 12, 5)


# ---- Landmarks: rare, as wide as a district ----

def shell(k, p, s):
    """Ribbed shells that overlap like plates, each under the mouth of the one before, split along by a
    well of light."""
    n = k.by(22, 10, 4)
    foot = oval(0, 0, 208, 188, k.by(36, 18, 8))
    with k.heap("body"):
        k.loft([(foot, -26), (foot, 0), (foot, 8.5)], [UNDER, BANDS], DECK, TRIM)
    plates = ((-198, -92, 100, 34, -26), (-134, -6, 146, 47, -10), (-52, 88, 178, 61, 4), (44, 152, 158, 52, 16), (108, 203, 112, 37, 30))

    def at(q, t):
        x0, x1, w, h, c = q
        f = lerp(0.60, 1.0, math.sin(t * PI / 2) ** 0.8)
        return lerp(x0, x1, t), w * f, h * lerp(0.46, 1.0, math.sin(t * PI / 2)), c

    def outline(w, h, c, more=0.0):
        return [(c + (w + more) * math.cos(PI * i / n), 6 + (h + more) * math.sin(PI * i / n) ** 0.75 if 0 < i < n else 4.0) for i in range(n + 1)]
    lay = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for i, q in enumerate(plates):
        cuts = [0, 0.22, 0.5, 0.78, 1] if not k.far else [0, 1]
        with k.heap("body"), k.frame(lay):
            k.loft([(outline(w, h, c), x) for x, w, h, c in (at(q, t) for t in cuts)], SHELL, BANDS, SHELL, (0,), [1] * n + [0])
        if k.far:
            continue
        for j, t in enumerate((0.24, 0.42, 0.6, 0.78, 0.985) if k.near else (0.5, 0.985)):
            # Ribs; the last is the lip of its mouth.
            x, w, h, c = at(q, t)
            lip = t > 0.9
            o = outline(w, h, c, 1.4 if lip else 0.5)
            k.beam([(x, y, z) for y, z in o], 5.0 if lip else 2.2, 5.0 if lip else 2.6, TRIM, (1, 0, 0))
        if k.near:
            x, w, h, c = at(q, 1.0)
            for j in range(1, 15):
                # Mullions in the mouth.
                y = lerp(-w, w, j / 15) * 0.98
                k.box(x - 0.5, x + 1.2, c + y - 0.7, c + y + 0.7, 5, 6 + h * max(0.0, 1 - (y / w) ** 2) ** 0.375 - 0.5, TRIM)
            for j in range(6):
                # Scuttles, in no order, on the back of each.
                r = random.Random(s * 31 + i * 7 + j)
                x, w, h, c = at(q, r.uniform(0.3, 0.9))
                a = PI * r.uniform(0.24, 0.76)
                y, z = c + w * math.cos(a), 6 + h * math.sin(a) ** 0.75
                k.box(x - 5, x + 5, y - r.uniform(3, 6), y + r.uniform(3, 6), z - 5, z + 1.6, PLATES, TRIM)
    # The well: water, lanterns, light, beams over it.
    with k.heap("cut"), k.at(turn=0.05):
        k.prism(rect(-175.3, 183.4, 20.3, 36.2), 3.4, 90, TRIM, ROOF, DECK)
    if k.far:
        return
    with k.at(turn=0.05):
        for x0, x1 in ((-150, -96), (-62, 8), (52, 118)):
            basin(k, rect(x0, x1, 23, 30), 3.4, 0.6, 0.8)
        for x, r, z in ((-79, 6.5, 52), (28, 8, 74), (136, 6, 50)):
            glass_house(k, x, 28, r, 3.4, z - r, 6, 0.2, 0.3)
        with k.heap("last"):
            for x in (-120, -30, 80, 160):
                k.box(x - 0.8, x + 0.8, 35.4, 36.6, 6, 24, LAMP)
            for i in range(k.by(11, 4, 0)):
                x = lerp(-160, 170, i / k.by(10, 3, 1))
                z = 14 + 26 * math.exp(-((x - 20) / 90) ** 2)
                k.beam([(x, 18.5, z - 5), (x, 23, z + 1), (x, 33, z + 1), (x, 37.5, z - 5)], 1.8, 2.0, TRIM, (1, 0, 0))
    # Low roofs and plant on the deck round the shells.
    r = random.Random(s)
    for i in range(k.by(34, 10, 0)):
        a = TAU * (i + 0.6 * r.random()) / k.by(34, 10, 1)
        x, y = 186 * math.cos(a), 167 * math.sin(a)
        w, d = r.uniform(9, 20), r.uniform(8, 13)
        with k.at(x, y, 0, a + PI / 2):
            [lambda: stratum(k, (-w / 2, w / 2, -d / 2, d / 2), 8.4, 8.4 + r.uniform(4, 8)), lambda: louvres(k, (-w / 2, w / 2, -d / 2, d / 2), 8.4, 3.4), lambda: rib_hall(k, (-w / 2, w / 2, -d / 2, d / 2), 8.4, 5.5, 5)][i % 3]()
    # The gallery at its foot, three porches.
    m = k.by(60, 0, 0)
    for i in range(m):
        a = TAU * i / m
        x, y = 208 * math.cos(a), 188 * math.sin(a)
        with k.at(x, y, 0, math.atan2(y / 188, x / 208)):
            k.box(-3, 0.9, -1.1, 1.1, -0.5, 9.4, STONE)
    for a, l in ((-1.9, 26), (0.35, 22), (2.5, 24)):
        with k.at(186 * math.cos(a), 168 * math.sin(a), 0, a):
            k.barrel(-30, 21.5, l, 0, 7, 9, STONE, SHELL, BANDS)
            if k.near:
                for x in (-18, -8, 2, 12, 20):
                    k.barrel(x - 0.6, x + 0.6, l + 1.6, 0, 7, 9.8, TRIM, TRIM, TRIM)


def assembly(k, p, s):
    """An open ring of terraces that leans, high on one side and low on the other, broken by the cleft,
    round a lake with a stage and its lantern."""
    n, m = k.by(96, 32, 12), k.by(7, 3, 1)
    flat, gap, a0 = 0.80, 0.15, 0.62
    with k.heap("body"):
        o = oval(0, 0, 442, 442 * flat, k.by(48, 24, 10))
        k.loft([(o, -91), (o, 0), (o, 5)], [UNDER, PIERS], DECK, TRIM)

    def high(t):
        # (In stretches, some of them pushed up.)
        return 60 + 164 * (0.5 + 0.5 * math.cos(t - 2.5)) ** 1.25 + (16 if math.sin(4.3 * t + 0.6) > 0.25 else 0)

    def wall(z, h):
        return lerp(408, 440, z / h)

    def section(t):
        h = high(t)
        q = [(192, 3), (408, 3), (wall(h * 0.36, h), h * 0.36), (wall(h * 0.70, h), h * 0.70), (440, h), (414, h)]
        for j in range(m):
            z = lerp(h - 8, 16, (j / m) ** 0.72)
            r0, r1 = lerp(410, 192, j / m), lerp(410, 192, (j + 1) / m)
            q += [(r0, z), (r1, z)]
        return q
    mats = [TRIM, PIERS, BANDS, PIERS, DECK, STONE] + [DECK, BANDS] * m
    round_ = (a0 + gap / 2, a0 + TAU - gap / 2)
    with k.heap("body"):
        k.hoop(section, n, mats, (0, 0), round_, flat)

    def polar(r, t, z):
        return (r * math.cos(t), r * flat * math.sin(t), z)
    if k.far:
        return k.prism(oval(-30, 20, 24, 24, 5), 4, 150, BANDS, SHELL)
    for f in (0.36, 0.70):
        # Belts where its storeys change.
        k.hoop(lambda t: [(wall(high(t) * f, high(t)) - 3, high(t) * f - 2), (wall(high(t) * f, high(t)) + 4, high(t) * f - 2), (wall(high(t) * f, high(t)) + 4, high(t) * f + 3), (wall(high(t) * f, high(t)) - 3, high(t) * f + 3)], k.by(n, 20, 0), STONE, (0, 0), (round_[0] + 0.004, round_[1] - 0.004), flat)
    for i in range(k.by(46, 14, 0)):
        # Ribs: up the wall, off it, over the highest seats.
        t = lerp(round_[0] + 0.03, round_[1] - 0.03, i / k.by(45, 13, 1))
        h = high(t)
        side = Vector((math.sin(t), -math.cos(t) * flat, 0))
        way = [(436, 3), (442, h * 0.5), (446, h * 0.92), (441, h + 9), (424, h + 17), (398, h + 13), (380, h + 2)]
        way = curve(way, 9) if k.near else way[::2]
        k.beam([polar(r, t, z) for r, z in way], k.by(3.4, 5, 0), [lerp(7, 3, j / (len(way) - 1)) for j in range(len(way))], TRIM)
    if k.near:
        for i in range(17):
            # Aisles down the terraces.
            t = lerp(round_[0] + 0.12, round_[1] - 0.12, i / 16)
            h = high(t)
            k.beam([polar(408, t, h - 4), polar(330, t, lerp(h - 8, 16, 0.37 ** 0.72) + 5), polar(262, t, lerp(h - 8, 16, 0.68 ** 0.72) + 4), polar(194, t, 14)], 5.0, 7.0, STONE)
        for i in range(84):
            # Piers of the lower storey, and of the upper between the ribs.
            t = lerp(round_[0] + 0.03, round_[1] - 0.03, (i + 0.5) / 84)
            h = high(t)
            for f0, f1, d in ((0.0, 0.36, 3.4), (0.72, 0.97, 2.2)):
                if (f0 > 0) == (i % 2 == 0):
                    a, b = polar(wall(h * f0, h) - 2 + d, t, max(h * f0, 2)), polar(wall(h * f1, h) - 2 + d, t, h * f1)
                    k.beam([a, b], 4.4, 6.0, STONE, (math.sin(t), -math.cos(t) * flat, 0))
        r = random.Random(s)
        for i in range(26):
            # Boxes and galleries hung on the outer wall.
            t = r.uniform(round_[0] + 0.1, round_[1] - 0.1)
            h = high(t)
            z = h * r.uniform(0.42, 0.62)
            x, y, _ = polar(wall(z, h) + 1, t, 0)
            with k.at(x, y, 0, math.atan2(math.sin(t), math.cos(t) * flat)):
                l, d, e = r.uniform(12, 30), r.uniform(5, 10), r.uniform(9, 18)
                k.box(-6, d, -l / 2, l / 2, z, z + e, [BANDS, PLATES][i % 2], ROOF)
                k.box(-6, d + 1.4, -l / 2 - 1.4, l / 2 + 1.4, z - 1.8, z + 0.3, TRIM)
    # Over the cleft: bridges at three heights, and its light.
    e0, e1 = round_[0] + 0.012, round_[1] - 0.012 - TAU
    h = high(a0)
    for r0, z, w in ((424, h * 0.92, 12), (400, h * 0.55, 9), (330, h * 0.30, 9)):
        a, b = polar(r0, e0, 0), polar(r0, e1, 0)
        span(k, b[:2], a[:2], z, w, 4.0)
    for e in (e0, e1):
        a = polar(418, e, 0)
        with k.at(*a[:2], 0, math.atan2(a[1], a[0])):
            k.box(-1, 1, -3.2, 3.2, 8, h * 0.8, LAMP)
    # The lake, the way to its stage, the stage under two leaning blades, a lantern.
    basin(k, oval(-20, 14, 158, 112, k.by(30, 16, 8)), 5, 1.4, 2.4, 0.5)
    with k.heap("body"):
        k.prism(oval(-46, 26, 44, 36, k.by(14, 9, 6), 0.2), 3, 8.4, STONE, DECK, bevel=0.6)
        k.prism(oval(-46, 26, 34, 27, k.by(14, 9, 6), 0.2), 8, 10, STONE, DECK, bevel=0.5)
    span(k, (176, -30), (-10, 14), 8.6, 11, 3.0)
    span(k, (-196, 60), (-82, 36), 8.6, 9, 3.0)
    glass_house(k, -58, 34, 11, 9.5, 92, 7, 0.2, 0.3)
    for x, y, lean, top, w in ((-30, 12, 22, 168, 15), (-22, 34, -10, 128, 12)):
        a = rect(x - w / 2, x + w / 2, y - 3.4, y + 3.4)
        b = rect(x - w * 0.2 + lean, x + w * 0.2 + lean, y - 1.0, y + 1.0)
        k.loft([(a, 8), ([(lerp(u[0], v[0], 0.45) - lean * 0.18, lerp(u[1], v[1], 0.4)) for u, v in zip(a, b)], top * 0.5), (b, top)], STONE, TRIM, TRIM, (2,))
    if k.near:
        for i in range(9):
            # Floating seats on the water.
            a = -0.9 + 0.62 * i
            q = oval(-20 + 112 * math.cos(a), 14 + 78 * math.sin(a), 15, 9, 7, a)
            if abs(a - 0.05) > 0.25:
                k.prism(q, 4, 7.4, STONE, DECK, bevel=0.4)
    k.mast(-58, 34, 97, 0.8, 26, 5)


def nave(k, p, s):
    """A long stepped hall, its tiers slid to one side, under a crest of arches that grow toward one tall
    split blade at its end."""
    o = [(-346, -170), (250, -196), (346, -120), (346, 118), (262, 176), (-346, 150)]
    if k.far:
        # (Said again in a few solids: its tiers, four of the arches, which stand on them, the two halves of the blade.)
        with k.heap("body"):
            k.box(-330, 300, -330, 320, -147, 10, UNDER, DECK)
            k.box(-346, 346, -184, 160, -147, 34, PIERS, ROOF)
            k.box(-338, 262, -150, 132, 30, 70, PIERS, ROOF)
            k.box(-322, 246, -114, 102, 68, 112, BANDS, ROOF)
            k.box(-292, 224, -58, 34, 110, 178, PIERS, ROOF)
            for t in (0, 0.58, 1):
                x, top = lerp(-268, 206, t ** 0.92), lerp(202, 338, t ** 1.6)
                q = lerp(182, top, 0.9)
                k.beam([(x, -96, 106), (x, -62, q), (x, 10, q), (x, 58, 106)], 10, 9, TRIM, (1, 0, 0))
            for q, high in ((rect(264, 328, -68, -10), 370), (rect(264, 326, 6, 60), 284)):
                k.prism(q, 30, high, PIERS, ROOF)
        return k.mast(296, -40, 358, 6, 60, 4)
    rooted(k, facet(o, 14)[0], 36, 420)
    tiers = ((rect(-338, 262, -150, 132), 32, 72, 26), (rect(-322, 246, -116, 104), 68, 112, 22), (rect(-300, 232, -88, 64), 108, 150, 20), (rect(-282, 214, -52, 34), 146, 182, 18))
    for i, (q, z0, z1, pitch) in enumerate(tiers):
        flute(k, q, z0, z1, pitch, (PIERS, BANDS)[i % 2], head=6, crest=(0, 5, 0, 4)[i], round_=i in (0, 2), seed=s + i)
    # The cleft across it.
    cleft(k, (-96, -78, -230, 210), 40, 260, 40, top=150, deep=80)
    # The crest: arches off centre, one after the other, higher and further apart.
    m = k.by(17, 7, 3)
    for i in range(m):
        t = i / (m - 1)
        x = lerp(-268, 206, t ** 0.92)
        top = lerp(202, 338, t ** 1.6)
        if -100 < x < -74:
            continue
        way = [(-119, 66), (-118, 116), (-104, lerp(150, top, 0.55)), (-70, lerp(182, top, 0.9)), (-24, top), (14, lerp(182, top, 0.88)), (46, lerp(150, top, 0.45)), (67, 112)]
        way = curve(way, 14) if k.near else way[:: k.by(1, 1, 2)] + ([way[-1]] if k.far else [])
        k.beam([(x, y, z) for y, z in way], k.by(4.2, 5, 9), [lerp(5, 9, t) * lerp(1.15, 0.75, abs(j / (len(way) - 1) * 2 - 1)) for j in range(len(way))], TRIM, (1, 0, 0))
    if not k.far:
        # Ties along the crest, a spine of glass under it.
        for y, f in ((-70, 0.9), (-24, 1.0), (14, 0.88)):
            q = []
            for t in (0.0, 0.25, 0.45, 0.65, 0.82, 1.0):
                top = lerp(202, 338, t ** 1.6)
                q.append((lerp(-268, 206, t ** 0.92), y, lerp(182, top, f)))
            for a, b in ((q[:2], None), (q[2:], None)):
                k.beam(a, 1.8, 2.2, TRIM, (0, 1, 0))
        rib_hall(k, (-60, 205, -36, 18), 182, 24, 16)
        rib_hall(k, (-272, -112, -32, 14), 182, 15, 16)
    # The blade at its end: two halves, the cleft between them, slid apart.
    flute(k, [(262, -62), (318, -70), (330, -40), (330, -9), (262, -9)], 32, 404 - 24, 13.5, beams=(150, 250), oriels=2, seed=s + 9, shear=(PI, 0.5))
    flute(k, [(250, 5), (326, 5), (326, 34), (306, 62), (250, 52)], 32, 292, 13.5, BANDS, beams=(170,), oriels=2, seed=s + 10, shear=(PI / 2, 0.35))
    cleft(k, (232, 346, -12.7, 5.4), 60, 420, 50, top=290, deep=34)
    if not k.far:
        flute(k, rect(238, 262, -48, 40), 32, 216, 14, crest=4, seed=s + 11)
        for y, z in ((-2, 236), (-2, 190)):
            span(k, (300, -12), (300, 8), z, 12, 4)
    # Halls along its low side, their ribs over the wall; a long water before the other.
    for i in range(k.by(7, 7, 0)):
        x = -300 + 76 * i
        y1 = 300 - 22 * abs(i - 2.4)
        if k.near:
            fluted(k, x, (130 + y1) / 2, 52, y1 - 130, -20, 34, 13, BANDS, head=4, crest=0)
        else:
            k.box(x - 26, x + 26, 130, y1, -20, 34, BANDS, ROOF)
        rib_hall(k, (x - 25, x + 25, 134, y1 - 1), 34, 17, 14)
    with k.heap("body"):
        k.loft([(rect(-330, 300, -330, 320), -147), (rect(-330, 300, -330, 320), 10)], [UNDER], DECK, TRIM)
    if not k.far:
        basin(k, rect(-300, 190, -312, -236), 10, 1.4, 2.4, 0.5)
        for i, x in enumerate((-236, -120, 30, 128)):
            span(k, (x, -320), (x + 8, -190), 13.5, (9, 14, 9, 7)[i], 2.6)
        glass_house(k, -40, -276, 12, 9.6, 60, 6, 0.2, 0.3)
        for j in range(k.by(9, 3, 0)):
            q = 9.0 / k.by(9, 3, 1)
            k.box(-70 + 4 * j * q, 90 - 4 * j * q, -236 + 7.5 * j * q, -168, 9, 10 + 3 * (j + 1) * q, STONE, DECK)
        clutter(k, (-326, -290, 160, 316), 10, 18, 9, s + 20, False)
        clutter(k, (200, 296, 190, 312), 10, 20, 12, s + 21, False)
        clutter(k, (206, 296, -324, -210), 10, 20, 12, s + 22, False)
    if not k.far:
        k.mast(296, -40, 350, 2.4, 69, 6)


# ---- What flies, and what stands on the squares ----

def hull(k, frames, mat, round_=0.5, c=2):
    """A skin over frames along x: (x, half width, bottom, top, off centre)."""
    with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
        rings = []
        for x, w, a, b, y in frames:
            r = round_ * min(b - a, 2 * w) * 0.5
            o = square(y, (a + b) / 2, 2 * w, b - a) if k.far or r < 1e-3 else soft(y, (a + b) / 2, 2 * w, b - a, r, c)
            rings.append((o, x))
        k.loft(rings, mat, None, None, (0,) if k.far else (1,))


def pod(k, x0, x1, y, z, r, n, glow=ENGINE):
    """An engine along x: its light behind."""
    with k.frame(Matrix(((0, 0, 1, x0), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))):
        l = x1 - x0
        if k.near:
            k.lathe([(0, 0.05 * l), (r * 0.66, 0.05 * l), (r * 0.82, 0), (r, 0.04 * l), (r, 0.60 * l), (r * 0.86, 0.68 * l), (r * 0.70, 0.70 * l), (0, l)], n, [glow, TRIM, TRIM, HULL, TRIM, TRIM, TRIM])
        else:
            k.lathe([(0, 0), (r, 0), (r, 0.6 * l), (0, l)], n, [glow, HULL, TRIM])


def speeder(k, p, s):
    """An open flying car with two prows, the cleft between them; its nose to +x."""
    if k.far:
        return hull(k, [(-3.3, 1.05, 0.45, 1.25, 0), (3.4, 0.85, 0.45, 0.8, 0)], HULL)
    c = k.by(2, 1, 1)
    for g in (-1, 1):
        f = [(-3.0, 0.50, 0.52, 1.14, g * 0.62), (-1.8, 0.62, 0.36, 1.18, g * 0.64), (0.2, 0.60, 0.32, 1.06, g * 0.66), (1.8, 0.46, 0.38, 0.94, g * 0.68), (3.0 + 0.3 * (g > 0), 0.20, 0.50, 0.78, g * 0.60), (3.2 + 0.28 * (g > 0), 0.07, 0.58, 0.70, g * 0.55)]
        hull(k, f if k.near else f[::2] + f[-1:], HULL, 0.6, c)
    k.box(-2.9, 1.7, -0.34, 0.34, 0.42, 0.98, TRIM)
    if k.near:
        with k.heap("carve"):
            k.box(-1.5, 0.75, -0.82, 0.82, 0.80, 2.0, TRIM)
        with k.heap("last"):
            for x in (0.0, -1.05):
                k.box(x - 0.30, x + 0.28, -0.76, 0.76, 0.72, 0.96, STONE)
                k.box(x - 0.46, x - 0.28, -0.76, 0.76, 0.72, 1.42, STONE)
            for x, y in ((-0.06, 0.38), (-1.12, -0.36)):
                k.lathe([(0, 0.9), (0.20, 0.95), (0.23, 1.32), (0.09, 1.48), (0.13, 1.56), (0.13, 1.70), (0, 1.78)], 6, TRIM, (x, y))
            k.box(0.55, 0.75, -0.7, 0.7, 0.8, 1.12, MACHINE)
            for y in (-0.80, 0.0):
                with k.at(0.86, y + 0.40, 0.92), k.frame(Matrix.Rotation(-0.62, 4, "Y")):
                    k.box(-0.025, 0.025, -0.36, 0.36, 0, 0.50, SHELL)
            k.box(2.3, 2.5, -0.5, 0.5, 0.60, 0.70, TRIM)
            for g in (-1, 1):
                k.box(2.86, 3.1, g * 0.62 - 0.08, g * 0.62 + 0.08, 0.72, 0.80, LAMP)
                k.box(-3.12, -2.95, g * 0.62 - 0.2, g * 0.62 + 0.2, 0.94, 1.04, LAMP)
    pod(k, -3.42, -1.5, 1.42, 0.86, 0.36, k.by(10, 5, 3))
    pod(k, -3.30, -1.7, -1.40, 0.86, 0.32, k.by(10, 5, 3))
    for g in (-1, 1):
        k.box(-2.7, -2.0, min(g * 1.0, g * 1.3), max(g * 1.0, g * 1.3), 0.76, 0.92, TRIM)
    if k.near:
        # One blade of a rudder, on the larger engine.
        k.loft([(rect(-3.2, -2.2, 1.37, 1.47), 1.1), (rect(-3.4, -2.85, 1.39, 1.45), 1.92)], HULL)
        with k.heap("last"):
            # Rails of bronze on the prows, vents over the engines, the bar one holds on to, wheel, belly.
            for g in (-1, 1):
                k.bar((0.9, g * 0.98, 1.14), (2.6, g * 0.78, 0.90), 0.04, 0.05, TRIM)
                k.box(-1.5, 0.7, *sorted((g * 1.18, g * 1.27)), 0.62, 0.67, TRIM)
                for x in (-2.6, -2.3, -2.0):
                    k.box(x, x + 0.16, g * 0.62 - 0.3, g * 0.62 + 0.3, 1.1, 1.18, MACHINE)
                k.box(-1.9, 1.6, g * 0.62 - 0.12, g * 0.62 + 0.12, 0.22, 0.40, TRIM)
                k.box(-0.4, -0.2, *sorted((g * 1.2, g * 1.31)), 0.86, 0.90, TRIM)
            k.box(-1.62, -1.54, -0.7, 0.7, 1.44, 1.50, TRIM)
            k.box(0.34, 0.40, 0.2, 0.56, 1.12, 1.17, TRIM)


# (The other models: bodies cut by sculta, sculta/v_*.sculta, for all styles; what is on them is told by the style.)

def carrosse(k, net, rond, service=False):
    """The pieces of a body as the style wants it, sharp or round, in its own matters; set up as they are."""
    n = k.style["numero"]
    q = rond if n in (2, 7, 8) else net
    # (White cars with a stripe, painted in the shader, whatever the city: police, ambulance.)
    robe = {} if service else {0: {}, 1: {SHELL: STONE}, 2: {}, 3: {}, 7: {SHELL: HULL}, 8: {HULL: SHELL, SHELL: HULL}, 9: {SHELL: STONE}}[n]
    for x in q.values():
        x.f = [(c, robe.get(m, m)) for c, m in x.f]
        raw(k, [tuple(v) for v in x.v], [(c, m, 2 if k.near and q is rond else 0, None) for c, m in x.f])
    return q


def joint(k, piece, ways, w=0.03, mat=TRIM, both=True):
    """A line along the skin of a piece, through the places seen from some points: a seam, a bead, a frame. both: on either side."""
    for g in (1, -1) if both else (1,):
        hs = [h[0] for h in (piece.hit((x, g * y, z), (a, g * b, c)) for (x, y, z), (a, b, c) in ways) if h]
        for a, b in zip(hs, hs[1:]):
            k.bar(a, b, w, w, mat)


def tuyere(k, x, y, z, r, long=0.7):
    """An engine whose light is behind, at x: round, or square where the style is."""
    if k.style["numero"] in (1, 3, 9) or not k.near:
        k.box(x, x + long, y - r, y + r, z - r, z + r, TRIM)
        if k.near:
            k.box(x - 0.03, x + 0.1, y - 0.7 * r, y + 0.7 * r, z - 0.7 * r, z + 0.7 * r, ENGINE)
        return
    with k.frame(Matrix(((0, 0, 1, x), (1, 0, 0, y), (0, 1, 0, z), (0, 0, 0, 1)))):
        k.lathe([(0, 0.08), (0.7 * r, 0.08), (0.8 * r, 0), (r, 0.05), (r, 0.7 * long), (0.7 * r, long), (0, long)], 10, [ENGINE, TRIM, TRIM, TRIM, TRIM, TRIM])


def feux(k, nez, queue, z0, z1, y, w):
    """White ahead, red behind, one on each side."""
    for g in (-1, 1):
        k.box(nez - 0.12, nez + 0.03, g * y - w, g * y + w, z0, z0 + 0.08, LAMP)
        k.box(queue - 0.03, queue + 0.12, g * y - w, g * y + w, z1, z1 + 0.08, LAMP)


def pilote(k, x, y, z):
    k.lathe([(0, z), (0.20, z + 0.05), (0.23, z + 0.38), (0.09, z + 0.52), (0.13, z + 0.60), (0.13, z + 0.72), (0, z + 0.80)], 6, TRIM, (x, y))


def parure(k, x0, x1, y, z, dos):
    """What tells the city it comes from: x0 to x1 its flanks, y how far out they are, at the height z; dos: where its back is, at x0."""
    n = k.style["numero"]
    for g in (-1, 1):
        side = lambda a, b: sorted((g * a, g * b))
        if n == 0:  # two ribs of bronze that leave the flank
            k.box(x0, x1, *side(y - 0.10, y + 0.05), z + 0.10, z + 0.15, TRIM)
            k.box(x0 + 0.3, x1 - 0.5, *side(y - 0.10, y + 0.05), z - 0.04, z + 0.01, TRIM)
        elif n == 1:  # thick skirts, as if cast
            for x in (x0, (x0 + x1) / 2 + 0.1):
                k.box(x, x + (x1 - x0) / 2 - 0.15, *side(y - 0.12, y + 0.09), z - 0.16, z + 0.10, STONE)
        elif n == 2:  # a line of light under each side
            k.box(x0, x1, *side(y - 0.10, y + 0.03), z - 0.12, z - 0.05, ENGINE)
        elif n == 3:  # plates on edge at the stern
            k.box(x0 - 0.1, x0 + 0.75, *side(y - 0.10, y - 0.02), z, min(dos + 0.25, 1.96), HULL)
            k.box(x0 + 0.75, x1, *side(y - 0.08, y + 0.04), z - 0.05, z + 0.05, TRIM)
        elif n == 7:  # fans in rings
            for x in (x0 + 0.3, x1 - 0.3):
                k.hoop([(0.24, z - 0.06), (0.34, z - 0.06), (0.34, z + 0.08), (0.24, z + 0.08)], 8, [TRIM, HULL, TRIM, MACHINE], (x, g * (y + 0.18)))
                k.box(x - 0.26, x + 0.26, g * (y + 0.18) - 0.03, g * (y + 0.18) + 0.03, z - 0.01, z + 0.03, MACHINE)
        elif n == 8:  # a stripe, and light beneath it
            k.box(x0, x1, *side(y - 0.10, y + 0.02), z + 0.04, z + 0.12, STONE)
            k.box(x0 + 0.2, x1 - 0.2, *side(y - 0.10, y + 0.02), z - 0.08, z - 0.03, ENGINE)
        else:  # plates bolted on, one a hair over the next
            m = 3
            for i in range(m):
                a = lerp(x0, x1, i / m)
                k.box(a, a + (x1 - x0) / m - 0.06, *side(y - 0.10, y + 0.03 + 0.03 * (i % 2)), z - 0.12, z + 0.14, (STONE, TRIM, PLATES)[i])


def speeder2(k, p, s):
    """The van: a tall box with a planed brow, its cab all glass ahead, what does not fit inside strapped to its roof."""
    if k.far:
        return k.box(-2.8, 2.7, -1.0, 1.0, 0.35, 1.9, HULL)
    k.box(-2.4, 2.2, -0.5, 0.5, 0.28, 0.6, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_fourgon_net", k.lod), forme("v_fourgon_rond", k.lod))
        for g in (-1, 1):
            tuyere(k, -3.1, g * 0.62, 0.66, 0.2, 0.5)
        if not k.near:
            return
        b = q["caisse"]
        for x in (-2.0, -0.75, 0.55):
            joint(k, b, [((x, 5, z), (0, -1, 0)) for z in (0.5, 1.0, 1.7)])
        joint(k, b, [((x, 5, 1.72), (0, -1, 0)) for x in (-2.0, 0.55)])
        joint(k, b, [((-9, 0, z), (1, 0, 0)) for z in (0.9, 1.75)], both=False)
        joint(k, b, [((9, 0, z), (-1, 0, 0)) for z in (1.16, 1.68)], 0.04, both=False)
        for g in (-1, 1):
            k.box(0.35, 0.5, *sorted((g * 1.0, g * 1.13)), 1.02, 1.07, TRIM)
            k.box(1.3, 1.42, *sorted((g * 0.95, g * 1.3)), 1.12, 1.3, TRIM)
            for x in (-1.9, 1.5):
                k.box(x - 0.45, x + 0.45, *sorted((g * 0.45, g * 1.0)), 0.2, 0.42, TRIM)
                k.box(x - 0.3, x + 0.3, *sorted((g * 0.55, g * 0.9)), 0.16, 0.22, ENGINE)
        k.box(2.6, 2.9, -0.7, 0.7, 0.42, 0.55, TRIM)
        k.box(2.55, 2.84, -0.42, 0.42, 0.66, 0.78, MACHINE)
        k.box(-1.9, -0.9, -0.55, 0.1, 1.9, 1.99, MACHINE)
        k.box(-0.6, 0.2, -0.2, 0.5, 1.9, 1.98, TRIM)
        feux(k, 2.78, -2.8, 0.80, 1.55, 0.62, 0.16)
        parure(k, -2.5, 1.7, 1.04, 0.78, 1.7)


def speeder3(k, p, s):
    """The bike: a spine with a hollow for who rides it, a long nose, two outriders on arms."""
    if k.far:
        return k.box(-2.2, 2.1, -0.6, 0.6, 0.4, 1.1, HULL)
    k.box(-1.4, 0.6, -0.12, 0.12, 0.3, 0.6, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_moto_net", k.lod), forme("v_moto_rond", k.lod))
        tuyere(k, -2.45, 0, 0.78, 0.17, 0.5)
        pilote(k, -0.32, 0, 0.78)
        if not k.near:
            return
        k.box(-0.8, 0.05, -0.2, 0.2, 0.7, 0.85, STONE)
        k.box(-1.0, -0.78, -0.18, 0.18, 0.8, 1.12, STONE)
        with k.at(0.92, 0, 0.98), k.frame(Matrix.Rotation(-0.75, 4, "Y")):
            k.box(-0.02, 0.02, -0.24, 0.24, 0, 0.42, WATER)
        k.box(0.52, 0.58, -0.42, 0.42, 1.08, 1.13, TRIM)
        for g in (-1, 1):
            # Arms on the bars, legs on the rests.
            k.bar((-0.30, g * 0.2, 1.18), (0.54, g * 0.34, 1.12), 0.09, 0.09, TRIM)
            k.bar((-0.30, g * 0.18, 0.86), (0.12, g * 0.38, 0.72), 0.13, 0.13, TRIM)
            k.bar((0.12, g * 0.38, 0.72), (-0.15, g * 0.42, 0.46), 0.11, 0.11, TRIM)
            k.box(-0.35, 0.0, *sorted((g * 0.3, g * 0.6)), 0.40, 0.45, TRIM)
            k.box(-1.3, 0.6, g * 0.74 - 0.08, g * 0.74 + 0.08, 0.26, 0.34, ENGINE)
            k.box(-1.56, -1.4, g * 0.74 - 0.1, g * 0.74 + 0.1, 0.4, 0.58, ENGINE)
            k.box(-1.1, -0.2, g * 0.74 - 0.1, g * 0.74 + 0.1, 0.6, 0.68, MACHINE)
            k.box(-1.9, -1.25, *sorted((g * 0.2, g * 0.32)), 0.62, 0.86, MACHINE)
        joint(k, q["caisse"], [((x, 5, 0.66), (0, -1, 0)) for x in (0.7, 1.3, 1.9)], 0.025)
        feux(k, 2.1, -2.2, 0.56, 0.9, 0.05, 0.05)
        parure(k, -1.2, 0.8, 0.88, 0.48, 0.6)


def speeder4(k, p, s):
    """The limousine: long and low, a cabin of glass drawn out over its back, a boot between two fins."""
    if k.far:
        return k.box(-3.4, 3.4, -0.95, 0.95, 0.3, 1.35, HULL)
    k.box(-2.5, 2.3, -0.35, 0.35, 0.2, 0.6, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_limousine_net", k.lod), forme("v_limousine_rond", k.lod))
        for g in (-1, 1):
            k.loft([(rect(-3.44, -2.1, *sorted((g * 0.70, g * 0.80))), 0.9), (rect(-3.48, -2.9, *sorted((g * 0.73, g * 0.78))), 1.42)], HULL if k.style["numero"] != 8 else STONE)
        if not k.near:
            return
        b = q["caisse"]
        for x in (-1.7, -0.35, 0.95):
            joint(k, b, [((x, 5, z), (0, -1, 0)) for z in (0.42, 0.70, 0.95, 1.33)])
        joint(k, b, [((x, 5, 0.97), (0, -1, 0)) for x in (-2.3, -0.8, 1.6)], 0.035)
        joint(k, b, [((x, 0.45, 5), (0, 0, -1)) for x in (3.0, 2.0)], 0.02)
        joint(k, b, [((x, 0.3, 5), (0, 0, -1)) for x in (-1.2, 0.9)], 0.03)
        for x in (-1.5, -0.15):
            for g in (-1, 1):
                k.box(x, x + 0.18, *sorted((g * 0.93, g * 1.02)), 0.80, 0.84, TRIM)
        for i in range(4):
            k.box(3.36, 3.46, -0.36 + 0.2 * i, -0.24 + 0.2 * i, 0.52, 0.66, MACHINE)
        k.box(-3.46, -3.3, -0.6, 0.6, 0.56, 0.72, ENGINE)
        k.box(-3.47, -3.3, -0.66, 0.66, 0.72, 0.78, TRIM)
        k.box(-3.0, -2.6, -0.4, 0.4, 0.98, 1.08, MACHINE)
        for x in (-2.2, 1.7):
            k.box(x - 0.6, x + 0.6, -0.7, 0.7, 0.16, 0.34, TRIM)
            k.box(x - 0.4, x + 0.4, -0.5, 0.5, 0.12, 0.18, ENGINE)
        k.mast(-2.2, 0.3, 1.1, 0.012, 0.6, 3)
        feux(k, 3.38, -3.44, 0.56, 0.86, 0.5, 0.09)
        parure(k, -2.4, 1.9, 0.94, 0.60, 1.0)


def speeder5(k, p, s):
    """The racer: a needle, its cockpit far back, swept wings, an engine at the end of each."""
    if k.far:
        return k.box(-2.9, 3.2, -1.3, 1.3, 0.55, 1.05, HULL)
    k.box(-2.0, 0.9, -0.16, 0.16, 0.36, 0.7, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_ailee_net", k.lod), forme("v_ailee_rond", k.lod))
        if not k.near:
            return
        b = q["caisse"]
        for g in (-1, 1):
            tuyere(k, -3.12, g * 1.5, 0.73, 0.19, 0.35)
            k.box(-0.14, -0.04, g * 1.5 - 0.1, g * 1.5 + 0.1, 0.64, 0.76, MACHINE)
            for x in (-2.3, -1.9, -1.5):
                k.box(x, x + 0.22, g * 1.5 - 0.15, g * 1.5 + 0.15, 0.93, 1.0, MACHINE)
            k.loft([(rect(-3.0, -1.9, *sorted((g * 1.66, g * 1.72))), 0.55), (rect(-3.2, -2.6, *sorted((g * 1.74, g * 1.78))), 1.35)], HULL if k.style["numero"] != 8 else STONE)
            k.bar((-1.05, g * 1.3, 0.78), (0.45, g * 0.55, 0.78), 0.05, 0.05, TRIM)
            k.box(0.3, 0.9, *sorted((g * 0.45, g * 0.62)), 0.62, 0.84, MACHINE)
        k.loft([(rect(-2.4, -1.2, -0.04, 0.04), 1.1), (rect(-2.6, -2.1, -0.025, 0.025), 1.85)], HULL)
        tuyere(k, -2.55, 0, 0.76, 0.2, 0.4)
        joint(k, b, [((x, 0, 5), (0, 0, -1)) for x in (-0.6, 0.2, 1.0)], 0.04, both=False)
        joint(k, b, [((0.22, y, 5), (0, 0, -1)) for y in (0.0, 0.3, 0.5)], 0.03)
        joint(k, b, [((x, 0.12, 5), (0, 0, -1)) for x in (1.4, 2.3, 3.0)], 0.02)
        k.box(-1.0, 0.8, -0.3, 0.3, 0.3, 0.5, TRIM)
        k.box(-0.8, 0.6, -0.2, 0.2, 0.26, 0.32, ENGINE)
        feux(k, 3.3, -2.42, 0.61, 1.0, 0.04, 0.03)
        parure(k, -2.1, -0.6, 0.62, 0.62, 1.0)


def speeder6(k, p, s):
    """The catamaran: two long hulls, a bubble of a cabin slung between them on a deck, baggage behind it."""
    if k.far:
        return k.box(-2.9, 2.6, -1.25, 1.25, 0.4, 1.3, HULL)
    k.box(-1.4, 0.9, -0.4, 0.4, 0.4, 0.7, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_catamaran_net", k.lod), forme("v_catamaran_rond", k.lod))
        if not k.near:
            return
        for g in (-1, 1):
            tuyere(k, -3.2, g * 1.12, 0.70, 0.22, 0.45)
            joint(k, q["gauche" if g > 0 else "droite"], [((x, g * 5, 0.80), (0, -g, 0)) for x in (-2.6, 0.9, 2.2)], 0.03, both=False)
            for x in (-2.2, 0.6):
                k.box(x, x + 0.9, g * 1.12 - 0.2, g * 1.12 + 0.2, 0.2, 0.4, TRIM)
                k.box(x + 0.15, x + 0.75, g * 1.12 - 0.13, g * 1.12 + 0.13, 0.16, 0.24, ENGINE)
            for i in range(3):
                k.box(-1.9 + 0.35 * i, -1.7 + 0.35 * i, g * 1.12 - 0.2, g * 1.12 + 0.2, 0.95, 1.03, MACHINE)
            k.box(1.25, 1.4, *sorted((g * 0.4, g * 1.0)), 0.6, 0.68, TRIM)
            k.box(0.0, 0.7, *sorted((g * 0.7, g * 0.95)), 0.70, 0.75, STONE)
        c = q["cabine"]
        for x in (-0.95, 0.15):
            joint(k, c, [((x, 5, z), (0, -1, 0)) for z in (0.75, 1.0, 1.5)])
        joint(k, c, [((9, 0, z), (-1, 0, 0)) for z in (0.95, 1.2, 1.48)], 0.04, both=False)
        k.box(-1.98, -1.68, -0.5, 0.45, 0.74, 1.25, MACHINE)
        k.box(-1.95, -1.7, -0.3, 0.4, 1.25, 1.5, STONE)
        k.mast(-1.2, 0.3, 1.5, 0.012, 0.45, 3)
        for g in (-1, 1):
            k.box(2.85, 2.97, g * 1.12 - 0.06, g * 1.12 + 0.06, 0.57, 0.65, LAMP)
            k.box(-3.04, -2.9, g * 1.12 - 0.12, g * 1.12 + 0.12, 0.93, 1.0, LAMP)
        parure(k, -2.4, 1.0, 1.42, 0.62, 1.0)


def gyrophare(k, x, z, w):
    """The bar of lights on a roof: the highest light there is on a speeder, the shader makes it flash (speeder_flash)."""
    k.box(x - 0.13, x + 0.13, -w, w, z - 0.06, z + 0.04, TRIM)
    for g in (-1, 1):
        k.box(x - 0.11, x + 0.11, *sorted((g * 0.10, g * (w - 0.03))), z + 0.04, z + 0.15, ENGINE)


def speeder7(k, p, s):
    """The patrol car: low, broad in its shoulders, drawn in at the doors, a ram ahead, its cabin all dark glass, a bar of lights."""
    if k.far:
        return k.box(-3.1, 3.0, -1.0, 1.0, 0.3, 1.4, HULL)
    k.box(-2.5, 2.3, -0.4, 0.4, 0.2, 0.6, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_police_net", k.lod), forme("v_police_rond", k.lod), True)
        gyrophare(k, -0.25, 1.46, 0.62)
        if not k.near:
            return
        b = q["caisse"]
        for x in (-0.95, 0.75):
            joint(k, b, [((x, 5, z), (0, -1, 0)) for z in (0.42, 0.62, 0.95, 1.36)])
        joint(k, b, [((x, 5, 1.01), (0, -1, 0)) for x in (-1.7, -0.9, 0.9, 1.7)], 0.035)
        joint(k, b, [((x, 0.4, 5), (0, 0, -1)) for x in (1.1, 0.75)], 0.03)
        joint(k, b, [((x, 0.5, 5), (0, 0, -1)) for x in (1.7, 2.9)], 0.025)
        # The ram, its uprights; searchlights on the brow; louvres, aerials.
        k.box(3.12, 3.24, -0.7, 0.7, 0.40, 0.50, TRIM)
        k.box(3.12, 3.24, -0.55, 0.55, 0.78, 0.86, TRIM)
        for g in (-1, 1):
            k.box(2.95, 3.22, g * 0.36 - 0.04, g * 0.36 + 0.04, 0.36, 0.90, TRIM)
            k.box(0.62, 0.78, *sorted((g * 0.62, g * 0.76)), 1.2, 1.36, TRIM)
            k.box(0.76, 0.80, *sorted((g * 0.63, g * 0.75)), 1.22, 1.34, LAMP)
            tuyere(k, -3.3, g * 0.68, 0.80, 0.21, 0.5)
            k.box(-0.2, 0.0, *sorted((g * 0.92, g * 1.0)), 0.80, 0.84, TRIM)
            for x in (-2.1, 1.9):
                k.box(x - 0.42, x + 0.42, *sorted((g * 0.45, g * 1.0)), 0.18, 0.36, TRIM)
                k.box(x - 0.28, x + 0.28, *sorted((g * 0.55, g * 0.9)), 0.14, 0.2, ENGINE)
            k.mast(-1.9, g * 0.55, 1.1, 0.012, 0.75, 3)
        for i in range(4):
            k.box(-2.9 + 0.2 * i, -2.78 + 0.2 * i, -0.38, 0.38, 1.05, 1.16, MACHINE)
        feux(k, 3.06, -3.1, 0.62, 0.98, 0.42, 0.12)


def speeder8(k, p, s):
    """The ambulance: a high box for the stretcher behind a lower cab, doors at its back, a bar of lights on its brow."""
    if k.far:
        return k.box(-3.2, 3.1, -1.05, 1.05, 0.35, 1.8, HULL)
    k.box(-2.7, 2.4, -0.5, 0.5, 0.24, 0.6, TRIM)
    with laid(k):
        q = carrosse(k, forme("v_ambulance_net", k.lod), forme("v_ambulance_rond", k.lod), True)
        gyrophare(k, 0.95, 1.83, 0.78)
        if not k.near:
            return
        b = q["caisse"]
        for x in (-1.0, 0.1, 1.5, 2.35):
            joint(k, b, [((x, 5, z), (0, -1, 0)) for z in (0.45, 0.62, 0.96 if x > 1.2 else 1.6)])
        joint(k, b, [((x, 5, 1.6), (0, -1, 0)) for x in (-2.0, 0.1)], 0.045)
        joint(k, b, [((-9, 0, z), (1, 0, 0)) for z in (0.5, 1.62)], both=False)
        joint(k, b, [((9, 0, z), (-1, 0, 0)) for z in (1.0, 1.4)], 0.04, both=False)
        for g in (-1, 1):
            # Panes in the back doors, a window high in the flank, a handle, the step, blue lights at the back.
            k.box(-3.24, -3.1, *sorted((g * 0.16, g * 0.72)), 1.08, 1.46, WATER)
            k.box(-3.27, -3.1, *sorted((g * 0.05, g * 0.10)), 0.85, 1.05, TRIM)
            k.box(-3.23, -3.0, *sorted((g * 0.62, g * 0.86)), 1.66, 1.77, ENGINE)
            k.box(-0.85, -0.05, *sorted((g * 0.95, g * 1.095)), 1.16, 1.42, WATER)
            k.box(-0.2, 0.0, *sorted((g * 1.0, g * 1.14)), 0.98, 1.02, TRIM)
            k.box(-1.0, 0.1, *sorted((g * 0.9, g * 1.22)), 0.30, 0.36, TRIM)
            k.box(1.9, 2.02, *sorted((g * 0.95, g * 1.25)), 1.02, 1.2, TRIM)
            for x in (-2.2, 1.9):
                k.box(x - 0.45, x + 0.45, *sorted((g * 0.45, g * 1.0)), 0.18, 0.40, TRIM)
                k.box(x - 0.3, x + 0.3, *sorted((g * 0.55, g * 0.9)), 0.14, 0.2, ENGINE)
        for y in (-0.62, 0.62):
            tuyere(k, -3.4, y, 0.62, 0.17, 0.4)
        k.box(-2.6, -1.6, -0.45, 0.45, 1.76, 1.90, MACHINE)
        k.box(-1.2, -0.7, -0.6, -0.1, 1.76, 1.87, STONE)
        k.box(3.1, 3.26, -0.6, 0.6, 0.42, 0.52, TRIM)
        feux(k, 3.18, -3.2, 0.72, 0.78, 0.55, 0.14)


def barge(k, p, s):
    """A freighter: a long keel with ribs, boxes slung in them, the bridge on one side."""
    if k.far:
        return hull(k, [(-21.5, 5.2, 0.8, 8.2, 0), (22, 3.4, 1.4, 5.6, 0)], HULL)
    c = k.by(2, 1, 1)
    f = [(-20.4, 3.6, 2.2, 5.0, 0), (-18.5, 4.7, 1.2, 5.4, 0), (10, 4.7, 1.0, 5.2, 0), (17, 3.8, 1.5, 5.0, 0.3), (21.5, 1.8, 2.6, 4.2, 0.8), (22.3, 0.9, 3.0, 3.8, 1.0)]
    hull(k, f if k.near else f[1::2] + f[-1:], HULL, 0.4, c)
    r = random.Random(s)
    m = k.by(6, 3, 0)
    for i in range(m):
        x0 = lerp(-17.5, 6, i / m)
        x1 = lerp(-17.5, 6, (i + 1) / m) - 0.8
        h = r.uniform(2.0, 3.6)
        k.box(x0, x1, -3.7 + r.uniform(-0.3, 0.3), 3.5, 5.0, 5.0 + h, [PLATES, HULL, MACHINE][i % 3], ROOF)
        if k.near:
            k.beam([(x1 + 0.4, -5.0, 2.4), (x1 + 0.4, -4.8, 7.2), (x1 + 0.4, -3.2, 9.0), (x1 + 0.4, 2.6, 9.3), (x1 + 0.4, 4.7, 7.6), (x1 + 0.4, 5.0, 2.4)], 0.4, 0.5, TRIM, (1, 0, 0))
    k.box(8.4, 14.6, 0.2, 5.0, 4.6, 8.4, BANDS, HULL)
    if k.near:
        k.box(7.6, 14.0, 0.6, 4.4, 8.3, 9.2, MACHINE, TRIM)
        k.box(9.4, 13.2, -4.2, -0.6, 5.0, 6.0, MACHINE, TRIM)
        k.mast(8.6, 2.0, 9.1, 0.08, 0.85, 4)
        for g in (-1, 1):
            k.box(-17, 9, g * 4.9 - 0.25, g * 4.9 + 0.25, 2.2, 2.9, TRIM)
            for x in (-14, -5.5, 3):
                k.box(x, x + 2.6, g * 4.75 - 0.4, g * 4.75 + 0.4, 3.3, 4.6, MACHINE, TRIM)
        k.box(18.6, 19.4, -2.6, -2.0, 3.2, 3.6, LAMP)
        k.box(18.6, 19.4, 3.2, 3.7, 3.2, 3.6, LAMP)
        k.box(-12, 4, -2, 2, 0.4, 1.4, MACHINE, TRIM)
    for y, z, q in ((-2.9, 3.9, 1.25), (0.2, 3.4, 1.0), (3.0, 4.2, 1.45)):
        pod(k, -22.3, -17.4, y, z, q, k.by(10, 4, 3))


def mast(k, p, s):
    """A light of the squares: two unequal blades of bronze and the light between them."""
    if k.far:
        return k.lathe([(0.2, 0.0), (0.26, 8.0), (0, 13.6)], 3, [TRIM, LAMP], flags=(0,))
    k.box(-0.56, 0.56, -0.42, 0.42, 0, 0.34, STONE, bevel=0.04)
    if k.near:
        k.box(-0.42, 0.42, -0.30, 0.30, 0.3, 0.62, TRIM, bevel=0.03)
    for g, top in ((-1, 13.95), (1, 11.6)):
        way = [(g * 0.36, 0, 0.3), (g * 0.24, 0, 3.0), (g * 0.17, 0, 7.0), (g * 0.20, 0, top - 1.6), (g * 0.10, 0, top)]
        k.beam(curve(way, 10) if k.near else way[::2], 0.30, k.by([lerp(0.20, 0.05, i / 10) for i in range(11)], 0.12, 0), TRIM, (0, 1, 0))
    k.box(-0.16, 0.16, -0.05, 0.05, 5.2, 10.8, LAMP)
    if k.near:
        for i, z in enumerate((2.2, 4.8, 7.1, 9.2, 11.1)):
            k.box(-0.27, 0.27, -0.11, 0.11, z, z + 0.09, TRIM)
            if i in (1, 3):
                k.lathe([(0, z - 0.05), (0.34, z + 0.02), (0.34, z + 0.10), (0, z + 0.14)], 10, STONE)
        k.box(-0.55, -0.20, -0.02, 0.02, 3.2, 4.4, TRIM)


def bridge(k, p, s):
    """A covered bridge along x: glass and ribs on one side, an open gallery on the other, hung from a
    beam that bends over it."""
    l = 19.96
    if k.far:
        return k.box(-l, l, -2.8, 2.8, 2.2, 7.4, BANDS, SHELL)
    k.box(-l, l, -3.3, 3.3, 2.2, 3.1, STONE, DECK)
    o = [(3.0, 3.0), (3.2, 5.4), (2.2, 7.3), (0.4, 7.9), (-1.6, 7.3), (-1.6, 6.9), (0.2, 7.3), (1.6, 6.9), (2.4, 5.3), (2.3, 3.0)]
    with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
        # (Counter-clockwise: up its outer side, back under the roof.)
        k.plate(o, -l + 0.2, l - 0.2, SHELL, TRIM, [0, 1, 1, 1, 0, 0, 0, 0, 0, 0])
    k.box(-l, l, 3.02, 3.34, 3.4, 5.2, BANDS)
    m = k.by(9, 3, 0)
    for i in range(m):
        x = lerp(-l + 0.6, l - 0.6, i / (m - 1))
        k.beam([(x, 3.5, 1.9), (x, 3.65, 5.4), (x, 2.5, 7.7), (x, 0.4, 8.4), (x, -2.1, 7.6), (x, -2.9, 3.0)] if k.near else [(x, 3.5, 2.2), (x, 2.4, 7.8), (x, -2.6, 7.4)], 0.34, 0.42, TRIM, (1, 0, 0))
    k.box(-l, l, -3.2, -3.0, 3.0, 4.1, TRIM)
    way = [(-l, 0, 1.5), (-l * 0.5, 0, 0.75), (l * 0.1, 0, 0.35), (l * 0.6, 0, 0.8), (l, 0, 1.5)]
    k.beam(curve(way, 10) if k.near else way[::2], 1.4, 0.6, TRIM, (0, 1, 0))
    if k.near:
        for i in range(7):
            x = lerp(-15, 15, i / 6)
            k.box(x - 0.25, x + 0.25, -0.5, 0.5, 0.6, 2.4, TRIM)
        for i in range(4):
            x = -13.5 + 9 * i
            k.box(x - 1.3, x + 1.3, 0.2, 0.6, 7.0, 7.35, LAMP)


def rail(k, p, s):
    """A length of balustrade along x: stone posts of two widths, blades of bronze between them."""
    l = 3.96
    if k.far:
        return k.box(-l, l, -0.16, 0.16, 0, 1.24, STONE)
    k.box(-l, l, -0.30, 0.30, 0, 0.2, STONE, bevel=0.03)
    k.box(-l, l, -0.24, 0.24, 1.04, 1.24, STONE, bevel=0.04)
    if not k.near:
        return k.box(-l, l, -0.06, 0.06, 0.1, 1.1, TRIM)
    for i, x in enumerate((-3.75, -1.7, 0.9, 3.75)):
        w = 0.20 if i % 2 else 0.14
        k.box(x - w, x + w, -0.17, 0.17, 0.1, 1.1, STONE)
    with upright_section(k):
        for i in range(19):
            x = -3.42 + 0.375 * i
            if min(abs(x - q) for q in (-1.7, 0.9)) > 0.27:
                k.plate([(x - 0.03, 0.15), (x + 0.03, 0.15), (x + 0.17, 1.08), (x + 0.11, 1.08)], -0.10, 0.10, TRIM, TRIM)


def statue(k, p, s):
    """Two figures that are one split block, leaning on each other, a ring held between them, over water."""
    if k.far:
        k.box(-2.1, 2.1, -2.1, 2.1, 0, 3.4, STONE)
        return k.loft([(ring(0, 0, 1.5, 3), 3.3), ([(0.3, 0)], 15.6)], TRIM, flags=(0,))
    k.box(-2.45, 2.45, -2.45, 2.45, 0, 0.45, STONE, bevel=0.05)
    k.box(-2.0, 2.2, -2.05, 1.9, 0.4, 2.7, STONE, bevel=0.07)
    k.box(-1.75, 1.85, -1.7, 1.65, 2.6, 3.3, STONE, bevel=0.06)
    if k.near:
        k.box(-2.12, -1.9, -0.5, 0.5, 0.4, 2.0, TRIM)

    def body(points, n):
        # (Folded sheets: an outline of five, turned a little as it rises.)
        rings = []
        for z, x, y, a, w, d in points:
            o = [(-w, -d * 0.4), (-w * 0.2, -d), (w, -d * 0.25), (w * 0.55, d), (-w * 0.6, d * 0.7)]
            rings.append((turned([(x + u, y + v) for u, v in o], a, (x, y)), z))
        k.loft(rings if k.near else rings[::2] + rings[-1:], n, n, n, (2,))
    body([(3.2, -0.55, 0.0, 0.0, 0.95, 0.95), (5.2, -0.72, 0.05, 0.12, 0.72, 0.80), (7.6, -0.80, 0.1, 0.28, 0.66, 0.62), (9.6, -0.62, 0.1, 0.42, 0.80, 0.55), (11.2, -0.35, 0.05, 0.5, 0.92, 0.48), (12.4, -0.12, 0.0, 0.55, 0.50, 0.40), (13.6, 0.05, 0.0, 0.5, 0.40, 0.42), (14.6, 0.16, 0.0, 0.4, 0.16, 0.22)], STONE)
    body([(3.2, 0.75, -0.1, 0.5, 0.80, 0.85), (5.0, 0.86, -0.1, 0.35, 0.62, 0.70), (7.0, 0.90, -0.1, 0.15, 0.55, 0.55), (8.8, 0.78, -0.05, 0.0, 0.68, 0.50), (10.0, 0.62, 0.0, -0.1, 0.70, 0.42), (10.9, 0.50, 0.0, -0.15, 0.36, 0.36), (11.9, 0.46, 0.0, -0.1, 0.30, 0.34), (12.5, 0.45, 0.0, 0.0, 0.10, 0.16)], TRIM)
    n = k.by(18, 7, 0)
    c, q = (0.2, -0.55, 9.6), 1.6
    pts = [(c[0] + q * math.cos(TAU * i / n), c[1] - 0.5 * math.cos(TAU * i / n), c[2] + q * math.sin(TAU * i / n)) for i in range(n + 1)]
    k.pipe(pts, 0.11, k.by(6, 3, 3), TRIM)
    if k.near:
        for i in range(9):
            a = TAU * (i + 0.5) / 9
            k.bar((c[0] + q * math.cos(a), c[1] - 0.5 * math.cos(a), c[2] + q * math.sin(a)), (c[0] + (q + 0.25 + 0.2 * (i % 3)) * math.cos(a), c[1] - 0.6 * math.cos(a), c[2] + (q + 0.25 + 0.2 * (i % 3)) * math.sin(a)), 0.07, 0.07, TRIM)
        k.loft([(square(0.16, 0, 0.22), 14.3), ([(0.24, 0)], 15.9)], TRIM)


# ---- On the walls of the wells, and between the squares ----

def ledge(k, p, s):
    """A landing ledge: slabs slid out of a wall (the plane y = 23, behind it) on ribs that bend out of
    it, the hangar and a gallery at its back. Its deck is 6 m up."""
    z = 6.0
    o = [(-22.6, 22.95), (-22.6, 5), (-14, -9), (8, -13.5), (22.6, -3), (22.6, 22.95)]
    low = [(-16, 22.9), (-16, 9), (-9, -4), (12, -8.6), (19, -2), (19, 22.9)]
    if k.far:
        k.prism([o[0], o[1], (-3, -12), o[4], o[5]], z - 2, z, STONE, DECK)
        return k.box(-22.6, 22.6, 18.4, 22.95, z - 0.2, 11.6, BANDS, ROOF)
    with k.heap("body"):
        q, e = facet(o, 0.5) if k.near else (o, None)
        k.prism(q, z - 1.0, z, STONE, DECK, TRIM, 0.12, e)
        k.loft([(grown(low, -1.4), z - 2.5), (low, z - 1.9), (low, z - 1.35), (grown(low, -0.8), z - 0.9)], [SHELL, TRIM, STONE], STONE, SHELL)
        k.box(-22.8, 22.8, 18.6, 22.97, z - 1.6, 11.5, STONE, ROOF)
    # The cleft in the deck, light at its bottom.
    with k.heap("cut"):
        k.box(-6.3, -5.2, -20, 12, z - 0.62, z + 1, TRIM)
        k.box(3.2, 18.4, 14, 22.4, z, z + 4.5, TRIM, MACHINE)
        if k.near:
            for i in range(7):
                x = -20.7 + 2.9 * i
                k.box(x - 1.05, x + 1.05, 16, 19.6, z + 1.0, z + 4.3, STONE, STONE)
                q = k.heaps["cut"][-1]
                q.f = [(c, BANDS if j == 4 else m, g, uv) for j, (c, m, g, uv) in enumerate(q.f)]
    k.box(-6.4, -5.1, -8.2, 11.4, z - 0.66, z - 0.54, LAMP)
    # Its marks: a ring for ships, the way to the hangar, the edge.
    if k.near:
        c = (6.5, 1.5)
        k.inlay(z, DECK, [(grown(o, -1.0)[1:5] + [(21.5, 17.9), (-21.5, 17.9)], TRIM), (grown(o, -1.25)[1:5] + [(21.3, 17.6), (-21.3, 17.6)], DECK), (ring(*c, 7.4, 32), STONE), (ring(*c, 6.7, 32), DECK), (ring(*c, 2.1, 20), STONE),
                          (rect(4.0, 4.5, 8.8, 18.5), STONE), (rect(8.5, 9.0, 8.8, 18.5), STONE)])
    # Ribs: out of the wall, under the slabs, up past the edge as horns.
    for i, x in enumerate((-19.5, -11.5, -1.5, 9.5, 18.5)[:: k.by(1, 2, 1)]):
        front = {-19.5: 1.2, -11.5: -10.6, -1.5: -12.4, 9.5: -13.4, 18.5: -6.8}[x]
        k.box(x - 1.0, x + 1.0, 21.4, 22.94, 0.05, 5.0, STONE)
        way = [(x, 22.4, 1.0), (x, 17, 1.2), (x, lerp(17, front, 0.55), 2.3), (x, front - 0.1, 4.5), (x, front - 0.75, 5.9), (x, front - 0.45, 7.3 if x > -15 else 6.6)]
        k.beam(curve(way, 10) if k.near else way[::2] + way[-1:], 0.7, [lerp(1.7, 0.35, j / k.by(10, 3, 1)) for j in range(k.by(11, 4, 2))], TRIM, (1, 0, 0))
    # Over the hangar: a hood; over the windows: fins, a walk behind a rail.
    k.box(2.2, 19.4, 15.6, 18.8, z + 4.6, z + 5.2, TRIM, STONE)
    if not k.near:
        return
    for x in (2.6, 18.9):
        k.beam([(x, 18.4, z), (x, 17.8, z + 3.6), (x, 15.7, z + 4.7)], 0.5, [1.0, 0.8, 0.5], TRIM, (1, 0, 0))
    for i in range(4):
        k.box(4.6 + 3.6 * i, 7.0 + 3.6 * i, 17.0, 17.5, z + 4.45, z + 4.65, LAMP)
    for i in range(8):
        x = -22.15 + 2.9 * i
        k.beam([(x, 18.7, z), (x, 18.0, z + 3.4), (x, 18.3, z + 5.45)], 0.34, [0.8, 0.9, 0.5], TRIM if i % 3 == 0 else STONE, (1, 0, 0))
    k.box(-22.8, 22.8, 18.3, 18.8, 10.9, 11.7, STONE, STONE)
    parapet(k, rect(-22.6, 22.6, 19.0, 22.8), 11.5, 0.42, 0.3, TRIM)
    with k.heap("last"):
        # In the hangar: a cradle, boxes, a lamp along its back.
        k.box(3.0, 18.6, 22.0, 22.6, z + 3.5, z + 3.8, LAMP)
        k.box(12.6, 17.0, 20.4, 22.6, z - 0.1, z + 1.7, PLATES, TRIM)
        k.box(5.0, 9.4, 20.8, 22.6, z - 0.1, z + 0.8, MACHINE, TRIM)
    # On the deck: a control room to one side, tanks, a crane arm, crates.
    k.box(-21.4, -15.4, 9.6, 15.0, z - SINK, z + 3.1, BANDS, ROOF)
    k.box(-21.8, -14.9, 9.1, 15.4, z + 3.0, z + 3.4, TRIM, ROOF)
    louvres(k, (-20.6, -16.4, 11, 13.8), z + 3.4, 0.9)
    for x, y in ((-13.0, 15.6), (-10.6, 15.9)):
        tank(k, x, y, 0.95, z, 2.5)
    k.pipe([(-10.6, 15.9, z + 2.2), (-10.6, 15.9, z + 3.0), (-8.2, 15.9, z + 3.0), (-8.2, 19.2, z + 3.0)], 0.2, 6, TRIM)
    for x, y, w, t in ((-19, 4.6, 2.2, 1.3), (-16.4, 3.0, 1.6, 0.9), (19.6, 10.4, 1.8, 1.5)):
        k.box(x - w / 2, x + w / 2, y - 0.8, y + 0.8, z - SINK, z + t, HULL if w > 2 else MACHINE, TRIM, bevel=0.06)
    # A rail where no ship comes in, lamps along the edge.
    for (a, b), n in ((((-22.2, 17.6), (-22.2, 5.4)), 6), (((-21.7, 4.6), (-14.9, -6.6)), 6), (((22.2, -1.6), (22.2, 17.6)), 9)):
        for i in range(n + 1):
            x, y = lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n)
            k.box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, z - SINK, z + 1.1, TRIM)
        k.bar((*a, z + 1.08), (*b, z + 1.08), 0.16, 0.10, TRIM)
        k.bar((*a, z + 0.58), (*b, z + 0.58), 0.06, 0.06, TRIM)
    for x, y in ((-11.8, -8.6), (-7.8, -9.4), (-3.4, -10.2), (1.0, -11.2), (5.4, -12.1), (12.0, -9.7), (16.4, -6.6), (20.4, -3.7)):
        k.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, z - 0.1, z + 0.22, LAMP)
    k.mast(-18.4, 12.4, z + 3.3, 0.06, 2.2, 4)


def steps(k, p, s):
    """A broad flight between two squares, from the front (y = -8, at the foot) up to the back (y = 8, 4 m
    up): three runs slid sideways from one another, water coming down the cleft between them."""
    l, top = 19.8, 4.0
    runs = ((-8.0, 0.0, 9), (-3.6, 1.44, 8), (1.0, 2.72, 8))  # where each begins, how high, how many
    if k.far:
        with k.heap("body"), k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            return k.plate([(-8, 0), (8, 0), (8, top), (4, top)], -l, l, STONE, STONE, None, DECK)

    def flight(x0, x1, slide, lift=0.0):
        """The outline of the whole flight, seen from its end, drawn out from x0 to x1."""
        o = [(-8.0 + slide, 0.0), (8.0, 0.0), (8.0, top)]
        back = []
        for y, z, n in runs:
            n_ = n if k.near else 2
            for i in range(n_):
                q = y + 0.36 * n * i / n_ + slide * (1 - z / top)
                back += [(q, z + 0.16 * n * i / n_), (q, z + 0.16 * n * (i + 1) / n_)]
        o += [(a, b + lift * (b < top - 0.01)) for a, b in reversed(back)][:-1]
        with k.frame(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            k.plate(o, x0, x1, STONE, STONE, None, DECK)
    with k.heap("body"):
        flight(-l + 0.9, -5.6, 0.0)
        flight(-3.8, l - 0.9, 0.0)
        k.box(-5.6, -3.8, -7.4, 8, 0, 0.3, TRIM, WATER)
    # The cleft: small falls from basin to basin.
    for i, (y0, y1, z) in enumerate(((-7.4, -3.4, 0.45), (-3.6, 1.1, 1.75), (0.9, 5.2, 3.0))):
        k.box(-5.7, -3.7, y0, 7.9, 0.1, z, TRIM, WATER)
        k.box(-5.7, -3.7, y0 - 0.12, y0 + 0.10, 0.1, z + 0.12, STONE, STONE)
    k.box(-5.7, -3.7, 5.2, 8.0, 0.1, top - 0.02, STONE, DECK)
    # Cheeks, higher than the steps and stepped with them; lights in their sides; kerbs that part the flight.
    for x0, x1, high in ((-l, -l + 1.0, 0.55), (l - 1.0, l, 0.55), (-6.1, -5.55, 0.28), (-3.85, -3.3, 0.28)):
        for (y, z, n), end in zip(runs, (-3.5, 1.1, 7.9)):
            a, b = z + 0.10, z + 0.16 * n + high
            k.box(x0, x1, y - (0.5 if y > -8 else 0), end, 0.02, min(b, top + 0.55 if high > 0.3 else top - 0.02), STONE, STONE, bevel=0.04)
    if not k.near:
        return
    for x in (-l + 1.0, l - 1.0):
        for y, z, n in runs:
            for i in range(2):
                q = y + 0.36 * n * (0.3 + 0.45 * i)
                k.box(x - 0.05, x + 0.05, q, q + 0.55, z + 0.16 * n * (0.3 + 0.45 * i) + 0.34, z + 0.16 * n * (0.3 + 0.45 * i) + 0.46, LAMP)
    # Rails of bronze up the middle of the wide side.
    for x in (6.2,):
        for (y, z, n), i in zip(runs, range(3)):
            a, b = (x, y + 0.2, z + 1.02), (x, y + 0.36 * n - 0.2, min(z + 0.16 * n + 0.86, 4.72))
            for t in (0.0, 0.5, 1.0):
                g = [lerp(u, v, t) for u, v in zip(a, b)]
                k.box(x - 0.04, x + 0.04, g[1] - 0.04, g[1] + 0.04, max(g[2] - 1.15, 0.05), g[2], TRIM)
            k.bar(a, b, 0.10, 0.07, TRIM)


# ---- The plates that hover beside the towers ----

def thruster(k, x, y, r, top):
    """What bears a plate up: a drum under it, light in its mouth."""
    if k.far:
        return
    k.lathe([(r * 0.72, 0.5), (r, 1.5), (r, top - 2.0), (r * 0.74, top)] if k.near else [(r * 0.8, 0.5), (r * 0.8, top)], k.by(16, 7, 3), [TRIM, MACHINE, TRIM], (x, y))
    k.lathe([(r * 0.56, 0.12), (r * 0.56, 0.7)], k.by(14, 5, 3), LAMP, (x, y), flags=(0,))
    if k.near:
        for i in range(4):
            a = TAU * (i + 0.5) / 4
            with k.at(x, y, 0, a):
                k.box(r * 0.9, r * 1.22, -0.3, 0.3, 1.8, top - 1.2, TRIM)


def plate_edge(k, o, z, open_=(), every=5.0):
    """Round a plate: a rail but where ships and shuttles go by, lamps in its edge."""
    for i, (a, b) in enumerate(zip(o, o[1:] + o[:1])):
        l = math.dist(a, b)
        with k.wall(a, b):
            m = max(1, round(l / 11))
            for j in range(m):
                x = l * (j + 0.5) / m
                k.box(x - 0.7, x + 0.7, z - 1.05, z - 0.65, -0.2, 0.10, LAMP)
            if i in open_ or not k.near:
                continue
            n = max(1, round((l - 1.6) / every))
            for j in range(n + 1):
                x = lerp(0.8, l - 0.8, j / n)
                k.box(x - 0.09, x + 0.09, z - SINK, z + 1.12, -0.85, -0.67, TRIM)
            k.box(0.7, l - 0.7, z + 1.05, z + 1.2, -0.88, -0.64, TRIM)


def quay(k, x, y0, y1, z, w=6.4):
    """Where the shuttle of the tower comes alongside: a short tongue, two posts of light."""
    k.box(x - w / 2, x + w / 2, y0, y1, z - 1.1, z - 0.12, TRIM, DECK)
    if k.near:
        for g in (-1, 1):
            k.box(x + g * (w / 2 - 0.35) - 0.16, x + g * (w / 2 - 0.35) + 0.16, y1 - 0.6, y1 - 0.28, z - 0.3, z + 1.5, TRIM)
            k.box(x + g * (w / 2 - 0.35) - 0.12, x + g * (w / 2 - 0.35) + 0.12, y1 - 0.56, y1 - 0.32, z + 1.45, z + 2.1, LAMP)


def shelter(k, x0, x1, y0, y1, z, h):
    """Where one waits: a low room with windows under a slab that juts out."""
    k.box(x0, x1, y0, y1, z - SINK, z + h, BANDS, ROOF)
    k.box(x0 - 0.9, x1 + 0.5, y0 - 1.5, y1 + 0.4, z + h - 0.1, z + h + 0.45, TRIM, ROOF, 0.1)
    if k.near:
        k.box(x0 + 0.4, x1 - 0.4, y0 - 0.12, y0 + 0.1, z + h - 0.75, z + h - 0.45, LAMP)
        k.box(x0 + 1.0, x0 + 3.2, y0 + 0.8, y1 - 0.8, z + h + 0.3, z + h + 1.4, MACHINE, TRIM)
        k.mast(x1 - 0.9, y1 - 0.9, z + h + 0.3, 0.16, 5.2)


def pad_marks(c, r, n=28):
    """Where to set down: a ring, a smaller one, four strokes that point at them."""
    x, y = c
    out = [(ring(x, y, r, n), TRIM), (ring(x, y, r - 0.9, n), DECK), (ring(x, y, r * 0.30, 16), TRIM), (ring(x, y, r * 0.30 - 0.6, 16), DECK)]
    for i in range(4):
        out.append((turned(rect(x + r * 0.52, x + r * 0.86, y - 0.4, y + 0.4), PI / 4 + i * PI / 2, c), TRIM))
    return out


def plaque1(k, p, s):
    """A plate of concrete with cut corners on four thrusters, a shelter and a quay on the side of the tower."""
    z, o = 9.0, soft(0, -1.5, 49, 49, 12, 1)
    if k.far:
        k.loft([(grown(o, -15), 2.6), (grown(o, -4), z - 1.8), (o, z - 1.6), (o, z)], [MACHINE, TRIM, STONE], DECK, TRIM)
        return
    with k.heap("body"):
        c = 0.35 if k.near else 0.0
        k.loft([(grown(o, -14), 4.2), (grown(o, -5), z - 2.3), (grown(o, -0.9), z - 2.0), (o, z - 1.5), (o, z - c)] + ([(grown(o, -c), z)] if c else []), [MACHINE, TRIM, TRIM, STONE, STONE], DECK, TRIM, (0, 0, 0, 0, 2))
    for x, y in ((-14, -15.5), (14, -15.5), (-14, 12.5), (14, 12.5)):
        thruster(k, x, y, 4.0, 7.4)
    quay(k, 0, 22, 26.7, z)
    shelter(k, 5.5, 15.5, 15.5, 21.5, z, 3.6)
    plate_edge(k, o, z, (1, 5, 6))
    if k.near:
        k.inlay(z, DECK, [(grown(o, -1.4), TRIM), (grown(o, -1.8), DECK)] + pad_marks((0, -4.5), 14.5))
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            k.box(15.9 * math.cos(a) - 0.2, 15.9 * math.cos(a) + 0.2, 15.9 * math.sin(a) - 4.7, 15.9 * math.sin(a) - 4.3, z - SINK, z + 0.35, LAMP, TRIM)
        k.box(-17, -13.5, 16.5, 20.5, z - SINK, z + 1.9, MACHINE, TRIM)
        k.box(-12.6, -10.4, 18.2, 20.4, z - SINK, z + 1.2, PLATES, TRIM)


def plaque2(k, p, s):
    """Two plates of metal slid one under the other, a place to land on each, six thrusters."""
    a, b = soft(-17, -1, 46, 44, 7, 1), soft(20, -5, 42, 38, 7, 1)
    za, zb = 9.6, 7.6
    if k.far:
        k.prism(a, za - 1.8, za, PLATES, DECK)
        k.prism(b, zb - 1.8, zb, PLATES, DECK)
        k.prism(rect(-28, 30, -10, 6), 3.0, zb - 1.7, MACHINE, ROOF)
        return
    c = 0.3 if k.near else 0.0
    with k.heap("body"):
        k.loft([(grown(b, -10), 3.8), (grown(b, -3), zb - 1.9), (b, zb - 1.4), (b, zb - c)] + ([(grown(b, -c), zb)] if c else []), [MACHINE, TRIM, PLATES, PLATES], DECK, TRIM, (0, 0, 0, 2))
        k.loft([(grown(a, -11), 4.4), (grown(a, -3), za - 1.9), (a, za - 1.4), (a, za - c)] + ([(grown(a, -c), za)] if c else []), [MACHINE, TRIM, PLATES, PLATES], DECK, TRIM, (0, 0, 0, 2))
    for x, y, t in ((-31, -14, 8.0), (-31, 12, 8.0), (-5, 14, 8.0), (-5, -15, 8.0), (32, -16, 6.0), (32, 6, 6.0)):
        thruster(k, x, y, 3.6, t)
    quay(k, -17, 19, 25.5, za, 8.0)
    shelter(k, -8.5, 3.0, 12.0, 18.5, za, 3.6)
    plate_edge(k, a, za, (5, 6, 7, 0, 1))
    plate_edge(k, b, zb, (3, 4, 5, 6))
    if k.near:
        # Steps from one to the other.
        for j in range(5):
            k.box(5.6, 6.2 + 0.7 * (5 - j), 4.0, 8.5, zb - SINK, zb + 0.38 * (j + 1), TRIM, DECK)
        k.inlay(za, DECK, [(grown(a, -1.4), TRIM), (grown(a, -1.8), DECK)] + pad_marks((-18, -4), 14.0))
        k.inlay(zb, DECK, pad_marks((24, -5), 11.5))
        k.box(-37.5, -34.5, 9, 14, za - SINK, za + 2.2, MACHINE, TRIM)
        k.box(-33.8, -31.5, 11.5, 14.0, za - SINK, za + 1.4, PLATES, TRIM)


def plaque3(k, p, s):
    """The smallest: a hexagon of steel for one ship on one great thruster, three arms under it."""
    z, o = 7.6, ring(0, -0.8, 16.6, 6, PI / 6)
    if k.far:
        k.loft([(ring(0, -0.8, 5, 6, PI / 6), 0.4), (ring(0, -0.8, 14, 6, PI / 6), z - 1.4), (o, z - 1.2), (o, z)], [MACHINE, TRIM, HULL], DECK, TRIM)
        return
    with k.heap("body"):
        c = 0.25 if k.near else 0.0
        k.loft([(grown(o, -8), 4.0), (grown(o, -2.2), z - 1.5), (o, z - 1.1), (o, z - c)] + ([(grown(o, -c), z)] if c else []), [MACHINE, TRIM, HULL, HULL], DECK, TRIM, (0, 0, 0, 2))
    thruster(k, 0, -0.8, 5.4, 5.4)
    for i in range(3):
        with k.at(0, -0.8, 0, PI / 6 + TAU * i / 3):
            k.beam([(4.0, 0, 2.6), (9.5, 0, 3.6), (14.4, 0, z - 1.0)], 1.3, k.by([1.8, 1.4, 0.9], 1.2, 0), TRIM, (0, 1, 0))
    quay(k, 0, 13.0, 17.6, z, 5.0)
    plate_edge(k, o, z, (1, 4))
    if k.near:
        k.inlay(z, DECK, [(grown(o, -1.3), TRIM), (grown(o, -1.7), DECK)] + pad_marks((0, -1.6), 11.0))
        k.box(6.2, 8.8, 9.2, 11.0, z - SINK, z + 2.3, MACHINE, TRIM)
        k.mast(7.5, 10.2, z + 2.2, 0.12, 3.6)


def disc(k, c, r, z, thick, matter, n):
    """A round plate: its hull drawn in underneath, its edge planed."""
    rings = [(ring(*c, r * 0.42, n), z - thick * 2.6), (ring(*c, r * 0.86, n), z - thick * 1.5), (ring(*c, r, n), z - thick)]
    c0 = 0.35 if k.near else 0.0
    rings += [(ring(*c, r, n), z - c0)] + ([(ring(*c, r - c0, n), z)] if c0 else [])
    with k.heap("body"):
        k.loft(rings, [MACHINE, TRIM, matter, matter], DECK, TRIM, (0, 0, 0, 2))


def plaque4(k, p, s):
    """A great disc of concrete round one pad, on three thrusters; a lower ring of steel runs about it."""
    z, c, r, n = 9.4, (0, -1.8), 25.0, k.by(40, 20, 12)
    disc(k, c, r, z, 1.6, STONE, n)
    if k.far:
        return
    for i in range(3):
        a = PI / 6 + TAU * i / 3
        thruster(k, c[0] + 15.5 * math.cos(a), c[1] + 15.5 * math.sin(a), 4.2, 7.4)
    # The girdle under its edge, held by brackets.
    k.hoop([(r - 0.9, z - 2.7), (r + 1.3, z - 2.7), (r + 1.3, z - 2.0), (r - 0.9, z - 2.0)], n, TRIM, c)
    quay(k, 0, 21.5, 28.7, z)
    with k.at(0, 0, 0, 0):
        shelter(k, 7.0, 15.0, 13.4, 18.2, z, 3.6)
    m = k.by(20, 6, 0)
    for i in range(m):
        a = TAU * (i + 0.5) / m
        with k.at(*c, 0, a):
            k.box(r - 0.16, r + 0.14, -0.7, 0.7, z - 1.1, z - 0.7, LAMP)
    if not k.near:
        return
    # A rail over two arcs, the way in left open.
    for a0, a1 in ((0.9 * PI, 1.35 * PI), (1.65 * PI, 2.1 * PI)):
        k.hoop([(r - 0.9, z + 1.05), (r - 0.7, z + 1.05), (r - 0.7, z + 1.2), (r - 0.9, z + 1.2)], 10, TRIM, c, (a0, a1))
        for i in range(8):
            with k.at(*c, 0, lerp(a0, a1, i / 7)):
                k.box(r - 0.9, r - 0.72, -0.09, 0.09, z - SINK, z + 1.12, TRIM)
    k.inlay(z, DECK, [(ring(*c, r - 1.4, 40), TRIM), (ring(*c, r - 1.8, 40), DECK)] + pad_marks((0, -5.0), 14.5))
    k.box(-14.5, -11.0, 13.0, 16.6, z - SINK, z + 1.9, MACHINE, TRIM)


def plaque5(k, p, s):
    """A long rectangle of metal: a pad at one end, a strip where craft wait in line at the other. (Set back in its square,
    against the side of the tower.)"""
    z, o = 9.0, rect(-38.5, 38.5, 1.0, 34.0)
    if k.far:
        k.loft([(grown(o, -9), 3.2), (grown(o, -2), z - 1.8), (o, z - 1.6), (o, z)], [MACHINE, TRIM, PLATES], DECK, TRIM)
        return
    c = 0.3 if k.near else 0.0
    with k.heap("body"):
        k.loft([(grown(o, -9), 4.4), (grown(o, -2.4), z - 2.0), (o, z - 1.5), (o, z - c)] + ([(grown(o, -c), z)] if c else []), [MACHINE, TRIM, PLATES, PLATES], DECK, TRIM, (0, 0, 0, 2))
    for x, y in ((-28, 9.5), (28, 9.5), (-28, 25.5), (28, 25.5)):
        thruster(k, x, y, 3.8, 7.2)
    quay(k, 12, 33, 39.4, z, 8.0)
    shelter(k, 20, 33, 26.5, 32.5, z, 3.8)
    plate_edge(k, o, z, (0, 2))
    if k.near:
        marks = [(grown(o, -1.4), TRIM), (grown(o, -1.8), DECK)] + pad_marks((-20, 16.5), 12.5)
        for x in (3.0, 14.5, 26.0):
            # Places in a row, open towards the edge.
            marks += [(rect(x - 0.25, x + 0.25, 4.5, 17.0), TRIM), (rect(x + 9.6, x + 10.1, 4.5, 17.0), TRIM), (rect(x + 0.25, x + 9.6, 16.5, 17.0), TRIM)]
        k.inlay(z, DECK, marks)
        k.box(-36.5, -33.0, 28.5, 32.5, z - SINK, z + 2.0, MACHINE, TRIM)
        k.box(-32.0, -29.6, 30.2, 32.5, z - SINK, z + 1.2, PLATES, TRIM)


def plaque6(k, p, s):
    """A small round one of steel for a single craft, on one great thruster; four ribs bend up to its edge."""
    z, c, r, n = 7.6, (0, -0.9), 14.8, k.by(32, 16, 10)
    disc(k, c, r, z, 1.15, HULL, n)
    if k.far:
        return
    thruster(k, *c, 5.0, 5.6)
    for i in range(4):
        with k.at(*c, 0, PI / 4 + PI / 2 * i):
            k.beam([(3.6, 0, 2.4), (9.0, 0, 3.4), (13.4, 0, z - 1.0)], 1.1, k.by([1.7, 1.3, 0.8], 1.1, 0), TRIM, (0, 1, 0))
    quay(k, 0, 12.0, 16.6, z, 5.0)
    m = k.by(12, 4, 0)
    for i in range(m):
        with k.at(*c, 0, TAU * (i + 0.5) / m):
            k.box(r - 0.16, r + 0.12, -0.6, 0.6, z - 0.95, z - 0.6, LAMP)
    if not k.near:
        return
    k.hoop([(r - 0.8, z + 1.05), (r - 0.62, z + 1.05), (r - 0.62, z + 1.2), (r - 0.8, z + 1.2)], 14, TRIM, c, (0.95 * PI, 2.05 * PI))
    for i in range(11):
        with k.at(*c, 0, lerp(0.95 * PI, 2.05 * PI, i / 10)):
            k.box(r - 0.8, r - 0.64, -0.08, 0.08, z - SINK, z + 1.12, TRIM)
    k.inlay(z, DECK, [(ring(*c, r - 1.2, 32), TRIM), (ring(*c, r - 1.6, 32), DECK)] + pad_marks((0, -1.6), 9.6))
    k.box(5.4, 7.8, 8.6, 10.4, z - SINK, z + 2.2, MACHINE, TRIM)
    k.mast(6.6, 9.5, z + 2.1, 0.12, 3.8)
