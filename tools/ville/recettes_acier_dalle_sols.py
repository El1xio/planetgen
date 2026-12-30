"""Style "acier": the slab of the quarters of affairs, what one walks on (recettes_acier_dalle_lieux.py: what stands on it). Tiles laid
side by side for kilometres and turned by quarters: all their edges are the same, a broad way of steel every forty metres, twenty from
the corners, and between them dark stone up to a joint. The joints are real, two hands deep, the gutters and the threads of light lie in
them; what one walks on is level, at 90 m sharp.
The hollowed, planed and cut masses are sculta's (sculta/dalle_*.sculta, sculta_pieces.py)."""
import random
from kit import DECK, MACHINE, PI, PLATES, ROOF, STONE, TAU, TRIM, UNDER, WATER, grown, lerp, rect, square
from recettes_neon import STALL, TUBE, laid, less, tube
from recettes_verre import raw, sheet, someone
from recettes_acier import FLOOD, HALL, ICE, WARM, kept
from sculta_pieces import forme, masse, pose

H = 90.0   # what one walks on
BED = .2   # how deep the joints are


# ---- Words: the ground ----

def block(k, x0, x1, y0, y1, z0, z1, mat, top=None):
    """A box whose under side nobody sees, to the millimetre where it is said."""
    k.box(x0, x1, y0, y1, z0, z1, mat, top)
    less(k, 0)


def level(k, x0, x1, y0, y1, z, mat):
    """A face that looks up, no more."""
    raw(k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [((0, 1, 2, 3), mat, 0, None)])


def flag(k, x0, x1, y0, y1, mat, z=H, gap=.05):
    """One stone or plate of the ground, in its joint."""
    if not k.near:
        return level(k, x0, x1, y0, y1, z, mat)
    block(k, x0 + gap, x1 - gap, y0 + gap, y1 - gap, z - BED - .05, z, TRIM, mat)


def bed(k, x0, x1, y0, y1, z=H):
    """The dark bottom of a joint. (There and not under the stones: what is hidden would weigh on the light of the simpler meshes.)"""
    level(k, x0, x1, y0, y1, z - BED, TRIM)


def rows(k, q, long, lines, z=H):
    """A field of stones: lines, (from, to, the cuts of the row, its matters)."""
    x0, x1, y0, y1 = q
    turn = (lambda a, b, c, d: (a, b, c, d)) if long else (lambda a, b, c, d: (c, d, a, b))
    for i, (c, e, cuts, mats) in enumerate(lines):
        for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
            flag(k, *turn(a, b, c, e), mats[j], z)
            if j and k.near:
                bed(k, *turn(a - .06, a + .06, c + .06, e - .06), z)
        if k.near:
            bed(k, *turn(cuts[0], cuts[-1], c if not i else c - .06, c + .06), z)
    if k.near:
        bed(k, *turn(cuts[0], cuts[-1], e - .06, e), z)
        for a, b in ((cuts[0], cuts[0] + .06), (cuts[-1] - .06, cuts[-1])):
            bed(k, *turn(a, b, lines[0][0] + .06, e - .06), z)


def pave(k, q, r, l, d, long=True, mats=(DECK,) * 9 + (STONE, ROOF), z=H):
    """A field of great stones about l by d, each row shifted from the last; from further off, one."""
    x0, x1, y0, y1 = q
    (a0, a1), (b0, b1) = ((x0, x1), (y0, y1)) if long else ((y0, y1), (x0, x1))
    m, n = (max(1, round((b1 - b0) / d)), max(1, round((a1 - a0) / l))) if k.near else (1, 1)
    lines = []
    for i in range(m):
        cuts = [lerp(a0, a1, j / n) for j in range(n + 1)] if i % 2 == 0 else [a0] + [lerp(a0, a1, (j + .5) / n) for j in range(n)] + [a1]
        lines.append((lerp(b0, b1, i / m), lerp(b0, b1, (i + 1) / m), cuts, [r.choice(mats) if k.near else DECK for _ in cuts]))
    rows(k, q, long, lines, z)


def planks(k, q, r, widths, long=True, z=H):
    """Long plates of steel side by side, of the widths given, (width, matter, how many lengths)."""
    x0, x1, y0, y1 = q
    (a0, a1), (b0, b1) = ((x0, x1), (y0, y1)) if long else ((y0, y1), (x0, x1))
    f, b, lines = (b1 - b0) / sum(w for w, *_ in widths), b0, []
    for w, m, n in widths:
        cuts = [lerp(a0, a1, t) for t in [0.0] + [(i + r.choice((-.25, 0, .25))) / n for i in range(1, n if k.near else 1)] + [1.0]]
        lines.append((b, b + w * f, cuts, [m] * n))
        b += w * f
    rows(k, q, long, lines, z)


def turnable(k, v, c, f):
    """Lets f lay along x what runs along a way centred on c (along y if v)."""
    return (lambda a, b, d, e: f(c + d, c + e, a, b)) if v else (lambda a, b, d, e: f(a, b, c + d, c + e))


def way(k, a, b, c, v=False, n=4, light=None):
    """A stretch of a way from a to b: plates of steel five metres wide, a gutter on each side with a bar down its slot."""
    here = turnable(k, v, c, lambda *q: q)
    n = n if k.near else 1
    for i in range(n):
        x = lerp(a, b, i / n)
        flag(k, *here(x, lerp(a, b, (i + 1) / n), -2.55, 2.55), STONE)
        if k.near:
            bed(k, *here(x, x + .06, -2.5, 2.5))
    for e in (-1, 1):
        bed(k, *here(a, b, *sorted((e * 2.5, e * 3.0))))
        if k.near:
            block(k, *here(a + .05, b - .05, *sorted((e * 2.72, e * 2.86))), H - BED - .05, H - .02, TRIM)
        if light is not None and e == light[0]:
            x0, x1, y0, y1 = here(a + .3, b - .3, *sorted((e * 2.60, e * 2.70)))
            sheet(k, (x0, y0, H - BED + .1), (x1 - x0, 0, 0), (0, y1 - y0, 0), TUBE, light[1], (1, 1))


def crossing(k, x, y):
    """Where two ways meet: four plates round a hatch."""
    if not k.near:
        return flag(k, x - 3, x + 3, y - 3, y + 3, STONE)
    bed(k, x - 3, x + 3, y - 3, y + 3)
    for i in range(4):
        with k.at(x, y, 0, i * PI / 2):
            flag(k, -3, 1.2, -3, -1.2, STONE)
    hatch(k, x, y, 2.4)


def hatch(k, x, y, w=2.4, turn=0.0):
    """A lid in the ground, let into a frame, its two leaves ribbed, a ring to lift each."""
    with k.at(x, y, 0, turn):
        h = w / 2
        for a, b in ((-h, 0), (0, h)):
            flag(k, a, b, -h, h, ROOF, H - .1, .07)
            for i in range(3):
                y0 = lerp(-h, h, (i + 1) / 4)
                block(k, a + .3, b - .3, y0 - .05, y0 + .05, H - .15, H - .002, TRIM)


def bench(k, x, y, z, turn, l=7.2, back=True, glow=True):
    """A long bench of the slab: a thick plate on a foot set back, light on some at its front, half of it with a blade to lean on."""
    with k.at(x, y, z, turn):
        block(k, -l / 2 + .25, l / 2 - .25, -.32, .32, 0, .3, TRIM)
        o = rect(-l / 2, l / 2, -.5, .5)
        k.loft([(o, .3), (o, .42), (grown(o, -.06), .48)], STONE, STONE, TRIM, (0, 2))
        if k.near and glow:
            sheet(k, (-l / 2 + .3, -.43, .16), (l - .6, 0, 0), (0, 0, .07), TUBE, WARM, (1, 1))
        if back:
            a = rect(-l / 2 + .1, l * .1, .2, .42)
            k.loft([(a, .4), (grown(a, -.03), 1.0)], PLATES, STONE, TRIM)
            less(k, -2)


def under(k, w):
    """What a tile is under its stones: a full block down into the dark, its lip over a joint. (WATER: a matter that has no part in the
    light of the simpler meshes; nobody sees it.)"""
    e = w / 2 - .01
    o = rect(-e, e, -e, e)
    rings = [(o, -.35 * H), (o, 0), (o, 86.2), (grown(o, -.5), 86.5), (grown(o, -.5), 87.3), (o, 87.6), (o, H - .4)] if k.near else [(o, -.35 * H), (o, 0), (o, H if k.far else H - .4)]
    with k.heap("body"):
        k.loft(rings, [UNDER, PLATES, TRIM, TRIM, TRIM, STONE], DECK if k.far else WATER, UNDER)


# ---- The tiles ----

STEEL = ((3.4, STONE, 3), (1.2, TRIM, 2), (5.2, STONE, 2), (2.2, DECK, 3), (1.2, TRIM, 1), (6.4, STONE, 3), (2.4, DECK, 2), (1.2, TRIM, 2), (4.6, STONE, 2), (3.2, ROOF, 3), (1.2, TRIM, 1), (4.0, STONE, 2))


def dalle1(k, p, s):
    """The great pavement: in the square between four ways of steel, long worked plates of unequal width side by side; round them fields of
    dark stone, benches at their edge, hatches where the ways cross."""
    r = random.Random(s * 7 + 115)
    k.scale = .1
    under(k, 80)
    if k.far:
        return
    with laid(k):
        planks(k, (-17, 17, -17, 17), r, STEEL)
        for q in range(4):
            with k.at(turn=q * PI / 2):
                # A side field, a corner, the ways that part them.
                pave(k, (-17, 17, 23, 39.99), r, 8.5, 4.25, q % 2 == 0)
                pave(k, (23, 39.99, 23, 39.99), r, 8.5, 5.67, q % 2 == 0)
                way(k, -17, 17, 20, light=(-1, ICE) if q % 2 else None)
                for a, b in ((-39.99, -23), (23, 39.99)):
                    way(k, a, b, 20, n=2)
                crossing(k, 20, 20)
                with kept(k):
                    bench(k, -8.5, 24.6, H, PI, glow=False)
                    bench(k, 8.5, 24.6, H, PI)


def dalle3(k, p, s):
    """The small tile, for the edges: two ways of steel that cross, dark stone in the corners."""
    r = random.Random(s * 7 + 117)
    k.scale = .1
    under(k, 40)
    if k.far:
        return
    with laid(k):
        for q in range(4):
            with k.at(turn=q * PI / 2):
                pave(k, (3, 19.99, 3, 19.99), r, 8.5, 4.25, q % 2 == 0)
                way(k, 3, 19.99, 0, n=2)
        crossing(k, 0, 0)


def dalle2(k, p, s):
    """The sunk basin: the same ways, and in their square black water in a long pool, two footbridges over it, a row of square stones from
    one to the other, a blade of steel with light at its foot; before it three broad steps go down to a floor beside the water."""
    r = random.Random(s * 7 + 116)
    k.scale = .1
    if k.far:
        under(k, 80)
        return k.inlay(H, DECK, [(rect(-15, 15, -4, 9), WATER)])
    q = forme("dalle_bassin", k.lod)
    masse(k, q["masse"], H)
    with laid(k):
        with kept(k):
            n = k.by(3, 1, 1)
            for i in range(n):
                level(k, lerp(-15, 15, i / n), lerp(-15, 15, (i + 1) / n), -4, 9, H - .6, WATER)
            pose(k, q["lame"])
        for q_, l, d in (((-17, 17, 9, 17), 8.5, 4), ((-17, -15, -4, 9), 2, 4.4), ((15, 17, -4, 9), 2, 4.4), ((-17, -8, -17, -4), 4.5, 4.4), ((8, 17, -17, -4), 4.5, 4.4), ((-8, 8, -17, -15), 5.4, 2)):
            pave(k, q_, r, l, d, True, (STONE,))
        flag(k, -8, 8, -5, -4, STONE, H + .02)
        for x in (-11.5, 11.5):
            # A footbridge: four plates on two beams, a thread of light down each side.
            n = k.by(4, 1, 1)
            for i in range(n):
                flag(k, x - 1.3, x + 1.3, lerp(-4, 9, i / n), lerp(-4, 9, (i + 1) / n), STONE)
            for e in (-1, 1) if k.near else ():
                block(k, *sorted((x + e * .9, x + e * 1.1)), -4, 9, H - .7, H - .25, TRIM)
                tube(k, (x + e * 1.24, -3.9, H - .32), (x + e * 1.24, 8.9, H - .32), .03, FLOOD)
        if k.near:
            for i in range(9):
                x = -8.8 + 2.2 * i
                block(k, x - .72, x + .72, 1.6, 3.4, H - .7, H, TRIM, STONE)
            sheet(k, (-6.0, 5.64, H - .48), (12.0, 0, 0), (0, 0, .16), TUBE, FLOOD, (1, 1))
            # The floor by the water, and a line under the lowest step.
            for i in range(3):
                flag(k, lerp(-6.4, 6.4, i / 3), lerp(-6.4, 6.4, (i + 1) / 3), -13.4, -5, DECK, H - .96)
            sheet(k, (-6.2, -13.36, H - .86), (12.4, 0, 0), (0, 0, .06), TUBE, WARM, (1, 1))
        for q in range(4):
            with k.at(turn=q * PI / 2):
                pave(k, (-17, 17, 23, 39.99), r, 11.3, 5.67, q % 2 == 0)
                pave(k, (23, 39.99, 23, 39.99), r, 8.5, 5.67, q % 2 == 0)
                way(k, -17, 17, 20)
                for a, b in ((-39.99, -23), (23, 39.99)):
                    way(k, a, b, 20, n=2)
                crossing(k, 20, 20)
        with kept(k):
            for x in (-11.5, 11.5):
                bench(k, x, -10.5, H, PI / 2 if x < 0 else -PI / 2)
            for x in (-9, 0, 9):
                bench(k, x, 13.4, H, 0, back=x == 0)


def quai(k, p, s):
    """The walk along the void: a planed parapet of thick folded steel with a handrail and a thread of light at its foot, benches turned to
    the view, low blades of light; under its lip a flank of ribs that come out of the wall as they climb, a few lit bays among them."""
    r = random.Random(s * 7 + 118)
    k.scale = .1
    q = forme("dalle_quai", k.lod)
    masse(k, q["masse"], H)
    w = -18.9
    with laid(k):
        if k.far:
            with kept(k):
                level(k, -19.99, 19.99, -18.6, 19.99, H, DECK)
                block(k, -19.99, 19.99, -19.96, -19.0, 86, H + 1.1, STONE)
            return
        with kept(k):
            pose(k, q["nerfs"])
            for i in range(k.by(8, 1, 1)):
                with k.at(-20 + 5 * i):
                    pose(k, q["pan"])
        for a, b in ((-19.99, -3), (3, 19.99)):
            way(k, a, b, 0, n=2)
            pave(k, (a, b, 3, 19.99), r, 8.5, 4.25, a < 0)
        way(k, 3, 19.99, 0, True, n=2)
        crossing(k, 0, 0)
        pave(k, (-19.99, 19.99, -15.8, -3), r, 10, 4.27)
        pave(k, (-19.99, 19.99, w, -16.3), r, 5, 2.6, True, (STONE,))
        bed(k, -19.99, 19.99, -16.3, -15.8)
        tube(k, (-19.9, w + .08, H + .12), (19.9, w + .08, H + .12), k.by(.03, .06, .1), WARM)
        for x in (-13.5, 1.5, 13.0):
            bench(k, x, -14.6, H, 0, 6.4)
        for x in (-6, 7.2):
            # A low blade of light.
            with k.at(x, -16.05):
                k.loft([(rect(-.14, .14, -.34, .34), H - .2), (rect(-.14, .14, -.34, .1), H + 4.2)], STONE, STONE, TRIM)
                less(k, -2)
                if k.near:
                    for e in (-1, 1):
                        tube(k, (e * .21, -.2, H + .5), (e * .21, -.2, H + 3.9), .03, FLOOD)
                    block(k, -.3, .3, -.5, .5, H - .1, H + .12, TRIM)
        if not k.near:
            return
        block(k, -19.99, 19.99, -16.12, -15.98, H - .25, H - .02, TRIM)
        # The handrail on its brackets, in two lengths.
        for a, b in ((-19.95, -.05), (.05, 19.95)):
            k.box(a, b, -19.10, -19.02, H + .98, H + 1.05, TRIM)
        for i in range(16):
            k.box(-18.8 + 2.5 * i, -18.74 + 2.5 * i, -19.3, -19.03, H + .92, H + .99, TRIM)
            less(k, 0, 1)
        # The flank: light behind three bays, plates between the ribs.
        for x in (-12.5, -7.5, 7.5):
            sheet(k, (x - 1.7, -16.7, 78.3), (3.4, 0, 0), (0, 0, 5.0), STALL, HALL + 1, (3.4, 5.0))
            for z in (79.6, 81.8):
                k.box(x - 1.75, x + 1.75, -17.6, -16.9, z, z + .2, TRIM)
            k.box(x - .1, x + .1, -17.5, -16.9, 78.2, 83.4, TRIM)
        for x, z0, z1, m in ((-17.5, 60, 84, PLATES), (-12.5, 56, 75, STONE), (-7.5, 61, 75.5, PLATES), (-2.5, 52, 71, STONE), (-2.5, 71.4, 84.6, PLATES), (2.5, 58, 80, PLATES), (7.5, 55, 75, STONE), (12.5, 63, 84, STONE), (17.5, 54, 78, PLATES)):
            k.box(x - 1.9, x + 1.9, -18.3, -17.9, z0, z1, m)
            less(k, 4)
        for x, y in ((-3.2, -18.2), (-2.4, -18.1), (10.6, -17.9)):
            someone(k, x, y, H, r.uniform(-2.2, -1.0), r)


# ---- What bridges the avenues ----

def corps(k, piece):
    """A closed piece as the body of a thing that stands on the slab: nothing of it under z = 0."""
    with k.heap("body"):
        pose(k, piece, True)


def passerelle(k, p, s):
    """The footbridge: the way of the slab goes on over the canyon between two fields of stone, on a deck with planed edges and two girders
    that swell toward the banks; at its sides folded parapets, two low straight-sided arches with their hangers, and four posts with a
    slot of light. Its last two metres are plates that lie on the slab."""
    r, h = random.Random(s * 7 + 119), 6.0
    k.scale = .1
    q = forme("dalle_passerelle", k.lod)
    corps(k, q["tablier"])
    arch = [(-38.3, 5.6), (-18.8, 11.4), (18.8, 11.4), (38.3, 5.6)]
    with laid(k):
        if k.far:
            for y in (-12.4, 12.4):
                for (a, b), (c, d) in zip(arch, arch[1:]):
                    k.bar((a, y, b), (c, y, d), 1.0, 1.0, STONE)
                    less(k, 0, 1)
            level(k, -49.9, 49.9, -12.8, 12.8, h, DECK)
            return
        with kept(k):
            pose(k, q["poutres"], True)
            pose(k, q["nervures"], True)
            for e in (0, PI):
                with k.at(turn=e):
                    pose(k, q["arcs"], True)
                    for i in range(k.by(14, 2, 1)):
                        with k.at(-48.3 + 6.9 * i):
                            pose(k, q["pan"])
                    for m in (-1, 1) if k.near else ():
                        k.loft([([(a * m, b) for a, b in o][::m], z) for o, z in (([(46.1, -12.5), (47.9, -12.5), (47.9, -11.1), (46.1, -11.1)], 5.7), ([(46.6, -12.4), (47.9, -12.4), (47.9, -11.3), (46.6, -11.3)], 8.7))], STONE, STONE, TRIM)
                        less(k, -2)
        # The ground of it: that of the slab.
        with k.at(z=h - H):
            for a, b in ((-47.9, 0), (0, 47.9)):
                way(k, a, b, 0, n=5, light=(1, ICE) if a < 0 else (-1, ICE))
            for y0, y1 in ((-11.0, -3), (3, 11.0)):
                pave(k, (-47.9, 47.9, y0, y1), r, 12, 4)
        for m in (-1, 1):
            # The plates of the ends, a hand's breadth over the slab.
            with k.at(turn=0 if m > 0 else PI):
                o = [(47.85, -11.0), (49.99, -11.0), (49.99, 11.0), (47.85, 11.0)]
                k.loft([(o, h - .2), (o, h + .03), (grown(o, -.16), h + .1)], TRIM, STONE, TRIM)
                less(k, -2)
        for y in (-1, 1):
            tube(k, (-47.9, y * 12.95, 5.18), (47.9, y * 12.95, 5.18), k.by(.04, .07, .1), FLOOD)
            tube(k, (-47.8, y * 10.91, h + .10), (47.8, y * 10.91, h + .10), k.by(.03, .06, .1), WARM)
        for x, y, t in ((-27, 8.7, 0), (0, 8.7, 0), (27, 8.7, 0), (-14, -8.7, PI), (14, -8.7, PI)):
            bench(k, x, y, h, t, 6.4)
        if not k.near:
            return
        for y in (-12.4, 12.4):
            # Hangers, in pairs; the light in the posts; the handrail.
            for i in range(13):
                x = -30 + 5 * i
                z = 11.0 if abs(x) < 19 else 11.0 - (abs(x) - 18.8) * .297
                for e in (-.16, .16):
                    k.box(x + e - .05, x + e + .05, y - .05, y + .05, 5.6, z, TRIM)
                    less(k, 0, 1)
            m = 1 if y > 0 else -1
            for a in (-47.2, 47.2):
                tube(k, (a, m * 11.12, 6.5), (a, m * 11.28, 8.3), .05, FLOOD)
            for a, b in ((-46, -.05), (.05, 46)):
                k.box(a, b, m * 11.12 - .04, m * 11.12 + .04, h + .98, h + 1.05, TRIM)
            for i in range(24):
                k.box(-44.9 + 3.9 * i, -44.84 + 3.9 * i, *sorted((m * 11.15, m * 11.4)), h + .92, h + .99, TRIM)
                less(k, 0, 1)
        # Under it, between the girders: two pipes, a walk for those who mend it.
        for y in (-3.6, -2.4):
            k.pipe([(-47.9, y, 3.1), (47.9, y, 3.1)], .3, 6, MACHINE)
            less(k, -1, -2)
        k.box(-47.9, 47.9, 2.0, 3.4, 2.9, 3.05, TRIM)
        for x, y in ((-31, 4.2), (-30.2, 4.5), (-8, -5), (9, 1.2), (22, -9.6), (36, 6)):
            someone(k, x, y, h, r.uniform(0, TAU), r)


# ---- The doors of the towers ----

def rod_(k, a, b, w=.12):
    k.bar(a, b, w, w, TRIM)
    less(k, 0, 1)


def porch(k, x0, x1, top, F, deep, out, which):
    """In the frame of a side (its wall at y = -F): the high way into a hall: piers with a planed foot, behind them glass from side to side,
    door frames that stand out of it, a canopy as thin as a blade over three steps."""
    b, base, w = -F + deep if not k.far else -F - .56, .45, x1 - x0
    low = 3.7 if top > 5 else 3.0
    with kept(k):
        # Lit below; above it a dark glass.
        sheet(k, (x0 + .15, b - .14, base + .05), (w - .3, 0, 0), (0, 0, low - base - .1), STALL, HALL + which, (w - .3, low - base))
        if not k.far:
            raw(k, [(x0, b - .12, low), (x1, b - .12, low), (x1, b - .12, top), (x0, b - .12, top)], [((0, 1, 2, 3), WATER, 0, None)])
        n = max(3, round(w / (4.4 if F < 60 else 5.6)))
        wide = .5 if F < 60 else .75
        for i in range(1, n) if not k.far else ():
            x = lerp(x0, x1, i / n)
            k.loft([(square(x, -F + 1.0, 2 * wide, 1.5), base), (square(x, -F + 1.0, 1.3 * wide, 1.3), base + 1.4), (square(x, -F + 1.0, 1.3 * wide, 1.3), top + .05)] if k.near else [(square(x, -F + 1.0, 1.4 * wide, 1.3), base), (square(x, -F + 1.0, 1.4 * wide, 1.3), top + .05)], STONE, STONE, TRIM)
            less(k, -1, -2)
        # The canopy.
        c, t = low + .5, min(out - .25, .85 * out + .1)
        v = [(x, y, z) for x in (x0 - .9, x1 + .9) for y, z in ((-F + .3, c), (-F - t, c + .22), (-F - t, c + .34), (-F + .3, c + .62))]
        k.put(v, [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None), ((0, 1, 5, 4), TRIM, 0, None), ((1, 2, 6, 5), STONE, 0, None), ((2, 3, 7, 6), STONE, 0, None)])
    if k.far:
        return
    steps = 3 if out > 4 else 2
    for i in range(steps):
        # (That which goes out furthest is the lowest.)
        d = min(.95, (out - .6) / steps) * (i + 1)
        block(k, x0 - 1 - .3 * i, x1 + 1 + .3 * i, -F - .5 - d, -F - .3 + .03 * i, 0, base * (steps - i) / (steps + 1), STONE)
    if not k.near:
        return
    tube(k, (x0 - .6, -F - t + .5, c + .04), (x1 + .6, -F - t + .5, c + .04), .035, FLOOD)
    tube(k, (x0 + .2, b - 1.0, top - .13), (x1 - .2, b - 1.0, top - .13), .05, WARM)
    for i in range(n + 1):
        x = lerp(x0 + .3, x1 - .3, i / n)
        rod_(k, (x, -F - t + .5, c + .4), (x, -F + .02, min(top + .9, c + 2.6)), .1)
    # The glass: a beam across, posts, the doors.
    k.box(x0, x1, b - .55, b - .1, low - .12, low + .16, TRIM)
    m = max(4, round(w / 1.9))
    for i in range(1, m):
        x = lerp(x0, x1, i / m)
        k.box(x - .05, x + .05, b - .42, b - .13, base, top, TRIM)
        less(k, 0, 1)
    doors = 1 if w < 17 else 3
    for i in range(doors):
        x = (x0 + x1) / 2 + (i - (doors - 1) / 2) * w / (doors + 1)
        for e in (-1.5, 1.3):
            block(k, x + e, x + e + .2, b - 1.5, b - .16, base, 3.2, STONE)
        k.box(x - 1.54, x + 1.54, b - 1.54, b - .07, 3.0, 3.3, STONE)
        tube(k, (x - 1.2, b - 1.42, 2.88), (x + 1.2, b - 1.42, 2.88), .025, FLOOD)
        for e in (-.06, .06):
            k.box(x + e - .03, x + e + .03, b - 1.0, b - .94, base + .7, base + 1.7, TRIM)


def show(k, x0, x1, top, F, which):
    """A shop window let into the wall: a deep sill, glass in tall panes, a dark strip over it, a blade above."""
    b, w, m = -F + .9, x1 - x0, 1.0
    with kept(k):
        sheet(k, (x0 + .1, b - .12, .9), (w - .2, 0, 0), (0, 0, top - m - .9), STALL, which, (w - .2, top - m - .9))
    raw(k, [(x0, b - .1, top - m), (x1, b - .1, top - m), (x1, b - .1, top), (x0, b - .1, top)], [((0, 1, 2, 3), WATER, 0, None)])
    if not k.near:
        return
    k.box(x0, x1, b - .5, b - .05, top - m - .1, top - m + .12, TRIM)
    k.box(x0 - .3, x1 + .3, -F - .75, -F + .4, top + .16, top + .30, TRIM, STONE)
    k.box(x0 - .1, x1 + .1, -F - .22, -F + .7, .72, .92, STONE)
    n = max(2, round(w / 2.7))
    for i in range(n + 1):
        x = lerp(x0 + .06, x1 - .06, i / n)
        k.box(x - .06, x + .06, b - .47, b - .08, .8, top, TRIM)
        less(k, 0, 1)
    tube(k, (x0 + .1, -F - .1, top + .04), (x1 - .1, -F - .1, top + .04), .025, WARM)


def cladding(k, r, F, holes, roof):
    """(roof: how high the wall is at a place.) The blind parts of a side: tall plates, each a hair before or behind the next, and over the openings long ones laid flat."""
    at = -F + 2.4
    for x0, x1, h in sorted(holes) + [(F - 2.4, F, 0)]:
        while at < x0 - 1.4:
            w = min(r.uniform(1.6, 4.4) * (1 if F < 60 else 1.5), x0 - .6 - at)
            if w > .8:
                d, top = r.choice((.10, .18, .28)), min(roof(at), roof(at + w))
                k.box(at + .05, at + w - .05, -F - d, -F + .1, .55, top - r.choice((0, 0, .9)), r.choice((STONE, STONE, PLATES)))
                less(k, 4)
            at += w + .02
        top = min(roof(x0), roof(x1))
        if h and top - h > 1.4:
            n = max(1, round((x1 - x0) / 9))
            for i in range(n):
                d = r.choice((.10, .18))
                k.box(lerp(x0, x1, i / n) + .06, lerp(x0, x1, (i + 1) / n) - .06, -F - d, -F + .1, h + .5, top, r.choice((STONE, PLATES)))
                less(k, 4)
        at = x1 + .6


def lantern(k, x, y, z, l, d):
    """A long skylight on a terrace: a kerb, a slope of dark glass, ribs over it, a little light at its foot."""
    x0, x1, y0, y1 = x - l / 2, x + l / 2, y - d / 2, y + d / 2
    block(k, x0, x1, y0, y1, z - .05, z + .35, STONE)
    v = [(x0 + .2, y0 + .2, z + .34), (x1 - .2, y0 + .2, z + .34), (x1 - .2, y1 - .2, z + .34), (x0 + .2, y1 - .2, z + .34), (x1 - .2, y1 - .2, z + 1.15), (x0 + .2, y1 - .2, z + 1.15)]
    raw(k, v, [((0, 1, 4, 5), WATER, 0, None), ((1, 2, 4), TRIM, 0, None), ((3, 0, 5), TRIM, 0, None), ((2, 3, 5, 4), PLATES, 0, None)])
    if k.near:
        n = max(2, round(l / 2))
        for i in range(n + 1):
            a = lerp(x0 + .25, x1 - .25, i / n)
            k.bar((a, y0 + .15, z + .38), (a, y1 - .2, z + 1.2), .12, .12, TRIM)
            less(k, 0)
        tube(k, (x0 + .2, y0 - .03, z + .12), (x1 - .2, y0 - .03, z + .12), .025, WARM)


def podium(k, r, q, F, T, C, B, R, inner, deep, porches, shows):
    """What both podiums are. F: the wall; T: the roof; C, B: the terraces at two corners; R: how far steps and canopies may go; inner: half
    the tower that goes through; porches, shows: to each side (-y, +x, +y, -x), (from, to, top)."""
    corps(k, q["socle"])
    with laid(k):
        for j in range(4):
            with k.at(turn=j * PI / 2):
                for i, (a, b, z) in enumerate(porches[j]):
                    porch(k, a, b, z, F, deep, R - F, (0, 1, 3, 2)[j])
                if k.far:
                    continue
                for x in (porches[0][0][0] - 2.6, porches[0][0][1] + 2.6) if j == 0 else ():
                    # (A blade of light on each side of the great door.)
                    k.box(x - .3, x + .3, -F - .55, -F + .1, .6, T - 1.7, TRIM)
                    less(k, 4)
                    with kept(k):
                        tube(k, (x, -F - .62, 1.0), (x, -F - .62, T - 2.3), .06, FLOOD)
                for i, (a, b, z) in enumerate(shows[j]):
                    show(k, a, b, z, F, (i + j) % 4)
                if k.near:
                    # (The corners with a terrace are lower.)
                    cladding(k, r, F, porches[j] + shows[j], lambda x: B - .15 if (-x if j % 2 else x) > F - C - .1 else T - 1.85)
        if k.far:
            return level(k, -F + 9 * F / 42, F - 9 * F / 42, -F, F, T + .32, STONE)
        with kept(k):
            pose(k, q["murets"], True)
        # The roof: a ring of stone and steel, whole under the tower; what stands on it.
        e, n = F - .7, F - C - .1
        for u0, u1, v0, v1 in ((-n, n, -inner, inner), (n, inner, -n, inner), (-inner, -n, -inner, n)):
            flag(k, u0, u1, v0, v1, STONE, T)
        for j in range(4):
            with k.at(turn=j * PI / 2):
                pave(k, (*((-n, inner) if j % 2 else (-e, n)), -e, -inner), r, 8.5, (e - inner) / 2, True, (DECK, DECK, DECK, STONE), T)
                y, l = -(e + inner) / 2, inner / 4
                for x in (-inner * .55, inner * .5):
                    lantern(k, x, y + (e - inner) * .14, T, l, min(2.8, (e - inner) * .45))
                for x in (-inner * .12, inner * .16):
                    bench(k, x, -e + 1.3, T, 0, 5.4)
                if k.near:
                    tube(k, (-inner * .8, -F + .27, T + .16), (inner * .8, -F + .27, T + .14), .03, (ICE, WARM)[j % 2])
                    for x, w, d, h in ((inner * .82, 3.0, 2.0, 1.3), (inner * .9, 1.4, 1.4, .8), (-inner * .85, 2.2, 2.2, 1.0)):
                        block(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, T - .05, T + h, MACHINE, ROOF)
                    for x in (-inner * .3, inner * .3):
                        someone(k, x, -e + 1.0, T, r.uniform(0, TAU), r)
        # The two terraces at the corners: a bench, a lit door in the wall behind.
        for a in (-PI / 2, PI / 2):
            with k.at(turn=a):
                c = F - C
                bench(k, F - C / 2 - .3, F - 1.4, B, PI, min(5.4, C - 3))
                if k.near:
                    k.box(c + 1.2, c + 3.4, c - .1, c + .35, B, B + 2.7, STONE)
                    less(k, 2)
                    sheet(k, (c + 3.2, c + .46, B + .06), (-1.8, 0, 0), (0, 0, 2.4), STALL, HALL, (1.8, 2.4))
                    someone(k, F - C / 2 + .6, F - 2.4, B, 1.4, r)


def crowd(k, r, spots):
    """People at the foot of it."""
    for x, y in spots if k.near else ():
        a = r.uniform(0, TAU)
        someone(k, x, y, .02, a, r)
        if r.random() < .3:
            someone(k, x + .8, y + .3, .02, a + .3, r)


def socle1(k, p, s):
    """The narrow podium: a low planed mass of stone and steel at the foot of a tower; on each side a high porch, or two, with a lit hall behind
    its piers under a canopy like a blade, long shop windows; two corners cut down to terraces, and a walk with skylights all round its roof."""
    r = random.Random(s * 7 + 120)
    k.scale = .1
    podium(k, r, forme("dalle_socle1", k.lod), 42, 8.4, 9, 4.8, 44.95, 36, 3.6,
           [[(-12, 12, 6.4)], [(-27, -11, 5.8), (11, 27, 5.8)], [(-25, 3, 6.4)], [(-8, 8, 5.8)]],
           [[(-34, -18, 4.6), (18, 34, 4.6)], [(-6, 6, 4.6)], [(10, 34, 4.6)], [(-34, -14, 4.6), (14, 34, 4.6)]])
    with laid(k):
        crowd(k, r, [(-17, -43.7), (24, -43.8), (43.6, 2), (-14, 43.8), (-43.8, -25)])


def socle2(k, p, s):
    """The wide podium: the same house for the great towers, its porches higher and its halls longer, shop windows in rows between them, the
    corner terraces as large as squares, a broad walk on its roof."""
    r = random.Random(s * 7 + 121)
    k.scale = .1
    podium(k, r, forme("dalle_socle2", k.lod), 94, 10.4, 20, 6.0, 99.95, 80, 5.4,
           [[(-26, 26, 8.0)], [(-62, -34, 7.0), (34, 62, 7.0)], [(-52, -8, 8.0)], [(-15, 15, 7.0)]],
           [[(-78, -58, 5.2), (-52, -34, 5.2), (34, 52, 5.2), (58, 78, 5.2)], [(-24, -3, 5.2), (3, 24, 5.2)], [(4, 26, 5.2), (34, 56, 5.2), (-78, -60, 5.2)], [(-74, -50, 5.2), (-44, -24, 5.2), (24, 44, 5.2), (50, 74, 5.2)]])
    with laid(k):
        crowd(k, r, [(-32, -97), (41, -96.6), (66, -96.4), (96.5, 12), (97, -28), (-14, 96.5), (57, 97), (-97, 21), (-96.5, -60)])
