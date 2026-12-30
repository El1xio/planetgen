"""Style "verre", the towns of glass, for the program: the 24 first kinds of sortes.py as a metropolis of the day after
tomorrow builds them. Blocks are not masses but quarters: a podium with its shops, gardens and plant, and on it four to
twelve houses that stand close together and owe one another nothing: offices, dwellings, a car park, one old thing.
Over them the towers, each with an idea of its own, a crown one knows it by and one way to be lit.
(recettes_verre_blocs.py, recettes_verre_tours.py: the others.)

Matters: PIERS fronts of dwellings, PLATES curtain wall, STONE pale cladding, BANDS ribbon windows, SHELL a net of
lozenges, WATER sheer glass; ROOF pavers and membranes, DECK stone underfoot; TRIM pale metal, HULL paint, MACHINE plant.
ENGINE is all coloured light: which, `board`, `sheet`, `line` and `lit` say (what * 17 + which, see the names below)."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, STOREYS, TAU, TRIM, UNDER, WATER, Solid, facet, grown, lerp, rect, ring, soft, square, turned
from mathutils import Matrix, Vector
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, SUNK, TUBE, board, cable, coded, laid, less, panel, stand, sunned, tube

CAST = DECK  # stone without a window: small things, kerbs, benches (STONE is a wall, with its windows)

# Lines of light (what 0).
ICE, TEAL, WHITE, AMBER, RED, ROSE, GREEN, VIOLET, FLOOD, BLINK, HOUSE = range(11)
LEAVES, POOL = 15, 16  # not lights: planting; a lit pool or a glass roof seen from above
# Letters and lit sheets (what 1, 2): 8 more, upright.
PINK, BLUE, PALE, GOLD, FIRE = 0, 1, 2, 3, 5
NET, LEDS = 8, 12  # screens (what 3): a front that is one net of lights, a ball of them
HALL = 8  # behind glass (what 4): under it shops, from it on lobbies and gardens two storeys high


# ---- Words: skins and lines ----

def raw(k, v, f):
    """Faces as they are given, open or not (put would turn them over)."""
    k.put(v, f)
    k.heaps[k.into][-1].f = f


@contextmanager
def one(k):
    """What is put up here is one thing: kept or left out whole when room is short."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    v, f = [], []
    for x in h[m:]:
        f += [(tuple(i + len(v) for i in c), *rest) for c, *rest in x.f]
        v += x.v
    if v:
        x = Solid(v, f)
        x.f = f
        h[m:] = [x]


def skin(k, rings, mats, top=TRIM, under=None, wound=False, code=None, only=None, cell=1.0):
    """Outlines of as many corners at their heights, a wall between them whose panes stand upright from bottom to top,
    however the outline shrinks or turns. wound: panes shrink with it (round things). code: a sign (what, which),
    only: these sides of it, no ends; cell: metres to a unit of it."""
    n, bands = len(rings[0][0]), len(rings) - 1
    mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
    mats += [mats[-1]] * (bands - len(mats))
    wide = [[math.dist(o[j], o[(j + 1) % n]) for j in range(n)] for o, _ in rings]
    most, at = [max(w[j] for w in wide) for j in range(n)], [0.0]
    for j in range(n):
        at.append(at[-1] + most[j])
    base = (k.m @ Vector((0, 0, 0))).z
    v = [(x, y, z) for o, z in rings for x, y in o]
    f = []
    for b in range(bands):
        for j in range(n) if only is None else only:
            i, q = (j + 1) % n, []
            for r, side in ((b, 0), (b, 1), (b + 1, 1), (b + 1, 0)):
                h = (at[j] + at[j + 1]) / 2 + (side - .5) * (most[j] if wound else wide[r][j])
                q.append((h / cell, (rings[r][1] + base) / cell))
            c = (b * n + j, b * n + i, b * n + n + i, b * n + n + j)
            f.append((c, ENGINE if code else mats[b], 1, coded(code[0] * 17 + code[1], q) if code else q))
    if only is not None or code:
        return raw(k, v, f)
    f.append((tuple(reversed(range(n))), mats[0] if under is None else under, 0, None))
    f.append((tuple(range(bands * n, bands * n + n)), top, 0, None))
    k.put(v, f)


def lit(k, which, what=TUBE):
    """The last solid all of one light."""
    x = k.heaps[k.into][-1]
    uv = coded(what * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1), (.5, .5), (.5, .4)])
    x.f = [(c, ENGINE, 1, (uv * 8)[:len(c)]) for c, *_ in x.f]


def leafy(k):
    """The last solid, planted: uv in metres, whichever way a face looks."""
    x, f = k.heaps[k.into][-1], []
    for c, *_ in k.heaps[k.into][-1].f:
        p = [x.v[i] for i in c]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        a = max(range(3), key=lambda i: abs(n[i]))
        i, j = ((1, 2), (0, 2), (0, 1))[a]
        f.append((c, ENGINE, 1, coded(TUBE * 17 + LEAVES, [(q[i], q[j]) for q in p])))
    x.f = f


def rod(k, pts, r, mat=TRIM, n=4):
    k.pipe(pts, r, n, mat)
    less(k, -1, -2)


def line(k, pts, r, which):
    """A line of light through points."""
    k.pipe(pts, r, 3, TRIM)
    less(k, -1, -2)
    lit(k, which)


def strip(k, pts, out, w, which):
    """A line of light from afar: flat, seen from one side."""
    out, v, f = Vector(out), [], []
    for i, q in enumerate(pts):
        d = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized().cross(out) * (w / 2)
        v += [tuple(Vector(q) + d), tuple(Vector(q) - d)]
    for i in range(len(pts) - 1):
        f.append(((2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3), ENGINE, 1, coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)])))
    a, b, c = (Vector(v[i]) for i in f[0][0][:3])
    if (b - a).cross(c - a).dot(out) < 0:
        f = [(tuple(reversed(c)), m, g, uv) for c, m, g, uv in f]
    raw(k, v, f)


def hem(k, o, z, r, which):
    """A line of light all round an outline."""
    line(k, [(*q, z) for q in [*o, o[0]]], r, which)


def sheet(k, p, across, up, what, which, cells):
    """A sign that lies flat on something: its face alone."""
    board(k, p, across, up, what, which, cells, .1)
    less(k, 1, 2, 3, 4, 5)


def net(k, a, b, z0, z1, which=NET, out=.35):
    """A front that is one net of lights, a hand's breadth before the wall from a to b."""
    l = math.dist(a, b)
    with k.wall(a, b):
        sheet(k, (0, z0, out), (l, 0, 0), (0, z1 - z0, 0), SCREEN, which, (l / 3, (z1 - z0) / 3))


def hall(k, a, b, z0, h, which, out=.12, frame=True):
    """In the wall from a to b: a lobby or a garden behind glass, metal round it."""
    l = math.dist(a, b)
    with k.wall(a, b):
        sheet(k, (0, z0, out), (l, 0, 0), (0, h, 0), STALL, HALL + which % 8, (l, h))
        if frame and k.near:
            for y in (z0 - .3, z0 + h):
                k.box(-.3, l + .3, y, y + .3, -SUNK, out + .35, TRIM)
                less(k, 0)
            n = max(1, round(l / 6))
            for i in range(n + 1):
                k.box(l * i / n - .12, l * i / n + .12, z0, z0 + h, -SUNK, out + .3, TRIM)
                less(k, 0, 2, 4)


def fins(k, a, b, z0, z1, step, out=.5, w=.14, mat=TRIM):
    """Blades of metal up a wall."""
    l = math.dist(a, b)
    n = max(1, round(l / step))
    with k.wall(a, b):
        for i in range(n + 1):
            x = l * i / n
            k.box(x - w / 2, x + w / 2, z0, z1, -SUNK, out, mat)
            less(k, 0, 2)


def mullions(k, at, zs, per, r=.22, only=None):
    """Thin ribs of metal up the sides of a tower, `per` to a side, bent as it bends."""
    if not k.near:
        return
    n = len(at(zs[0]))
    for j in range(n) if only is None else only:
        for i in range(per):
            f = (i + 1) / (per + 1)
            pts = []
            for z in zs:
                o = grown(at(z), r * .5)
                pts.append((lerp(o[j][0], o[(j + 1) % n][0], f), lerp(o[j][1], o[(j + 1) % n][1], f), z))
            rod(k, pts, r, TRIM, 3)


def belt(k, o0, o1, z0, z1, out=.35, mat=MACHINE):
    """A storey of plant: louvres between two sills of metal."""
    skin(k, [(grown(o0, out), z0), (grown(o1, out), z1)], mat, TRIM)
    if k.near:
        for o, z in ((o0, z0), (o1, z1)):
            k.prism(grown(o, out + .45), z - .35, z + .35, TRIM, TRIM, TRIM)


def ledge_round(k, o, z, out, h=.35, mat=TRIM):
    k.prism(grown(o, out), z - h / 2, z + h / 2, mat, mat, mat)


def kerb(k, o, z, h=1.1, w=.4, mat=TRIM):
    """What goes round a roof: its outer face, its top, its inner face."""
    a, b, n = grown(o, .05), grown(o, -w), len(o)
    v = [(*q, z - .1) for q in a] + [(*q, z + h) for q in a] + [(*q, z + h) for q in b] + [(*q, z - .1) for q in b]
    f = []
    for j in range(n):
        i = (j + 1) % n
        f += [((m * n + j, m * n + i, m * n + n + i, m * n + n + j), mat, 0, None) for m in range(3)]
    raw(k, v, f)


# ---- Words: what stands on roofs ----

def box_(q):
    return rect(*q)


def inset(q, d):
    return (q[0] + d, q[1] - d, q[2] + d, q[3] - d)


def blinker(k, x, y, z, s=.35):
    k.box(x - s, x + s, y - s, y + s, z - s, z + s, TRIM)
    lit(k, BLINK)


def dish(k, x, y, z, R, turn, up=.6):
    """A dish on its post."""
    n = k.by(9, 5, 4)
    stand(k, x - R * .08, x + R * .08, y - R * .08, y + R * .08, z, z + R * 1.0, TRIM)
    with k.at(x, y, z + R * 1.1, turn), k.wall((0, 0), (1, 0)):
        with k.frame(Matrix.Rotation(-up, 4, "X")):
            k.lathe([(R * .16, -.12 * R), (R, .26 * R), (R * .97, .30 * R), (0, .02 * R)], n, [HULL], flags=(1, 0, 1))


def aerial(k, x, y, z, h, r, dishes=2):
    """A mast: its stays, arms, drums, a red light at its head. (Never out of the box of the whole: k.cap.)"""
    h = min(h, getattr(k, "cap", 1e9) - z - .8)
    if h < 2:
        return
    if not k.near:
        k.box(x - .5, x + .5, y - .5, y + .5, z - .1, z + h, TRIM)
        return less(k, 0)
    k.loft([(square(x, y, .70), z - .1), (square(x, y, .42), z + h * .62), (square(x, y, .14), z + h * .63), (square(x, y, .10), z + h)], TRIM)
    less(k, -1, -2)
    for i in range(3):
        a = r.uniform(0, PI)
        u, zz, l = Vector((math.cos(a), math.sin(a), 0)), z + h * (.24 + .14 * i + r.uniform(0, .06)), r.uniform(.7, 1.5)
        k.bar((x - u.x * l, y - u.y * l, zz), (x + u.x * l, y + u.y * l, zz), .10, .10, TRIM)
        for s in (-1, 1):
            k.box(x + s * u.x * l - .09, x + s * u.x * l + .09, y + s * u.y * l - .09, y + s * u.y * l + .09, zz - .7, zz + .9, HULL)
    for i in range(dishes):
        a, zz, R = r.uniform(0, TAU), z + h * r.uniform(.2, .55), r.uniform(.5, .9)
        with k.at(x + math.cos(a) * .6, y + math.sin(a) * .6, zz, a), k.wall((0, -1), (0, 1)):
            k.lathe([(R, -.05), (R, .30), (0, .48)], 8, HULL, flags=(1,))
    blinker(k, x, y, z + h + .2, .25)


def cooler(k, x, y, z, s=1.0, tall=2.2):
    """A cooler, its fan turned to the sky."""
    stand(k, x - 1.6 * s, x + 1.6 * s, y - 1.6 * s, y + 1.6 * s, z, z + tall * s, MACHINE, TRIM)
    if k.near:
        k.lathe([(1.3 * s, z + tall * s - .1), (1.15 * s, z + tall * s + .55 * s), (0, z + tall * s + .25 * s)], 8, [TRIM, MACHINE], (x, y))
        less(k, -1)


def tree(k, x, y, z, h, r):
    """A trunk, a crown of a few squashed blobs."""
    if k.far:
        return
    w = h * r.uniform(.30, .40)
    with one(k):
        if k.near:
            rod(k, [(x, y, z - .1), (x + r.uniform(-.2, .2), y + r.uniform(-.2, .2), z + h * .6)], .05 + h * .012, MACHINE, 3)
        blobs = ((0, 0, .66, 1.0), (.55, .2, .56, .66), (-.42, .45, .60, .7)) if k.near and h > 6.4 else ((0, 0, .64, 1.0), (.5, .3, .54, .7)) if k.near and h > 4.5 else ((0, 0, .60, 1.0),)
        a = r.uniform(0, TAU)
        # (On a tower one blob does.)
        for u, v, c, s in blobs[:1] if getattr(k, "cap", 0) > 150 or getattr(k, "plain", False) else blobs:
            cx, cy = x + w * (u * math.cos(a) - v * math.sin(a)), y + w * (u * math.sin(a) + v * math.cos(a))
            R, m = w * s * r.uniform(.9, 1.1), h * c
            k.lathe([(0, z + m - R * .62), (R * .82, z + m - R * .25), (R, z + m + R * .12), (R * .6, z + m + R * .62), (0, z + m + R * .82)] if k.near else [(0, z + m - R * .6), (R * 1.05, z + m), (0, z + m + R * .85)], k.by(6, 5, 4), TRIM, (cx, cy), turn=r.uniform(0, 1))
            leafy(k)


def bed(k, q, z, r, h=.55, trees=2, tall=(4, 7), hedge=.7):
    """A planter: its kerb, what grows in it, trees."""
    stand(k, *q, z, z + h, CAST if k.near else ROOF, TRIM)
    i = inset(q, .25)
    if hedge:
        stand(k, *i, z + h - .06, z + h + hedge, TRIM)
        leafy(k)
    for j in range(trees if k.near else (trees + 1) // 2):
        f = (j + .5) / max(1, trees if k.near else (trees + 1) // 2)
        long = q[1] - q[0] > q[3] - q[2]
        x, y = (lerp(q[0], q[1], f), (q[2] + q[3]) / 2) if long else ((q[0] + q[1]) / 2, lerp(q[2], q[3], f))
        tree(k, x + r.uniform(-.4, .4), y + r.uniform(-.3, .3), z + h, r.uniform(*tall), r)


def pool(k, q, z, r):
    """Water lit from under, a rim of pale stone, chairs along it."""
    w, d = q[1] - q[0], q[3] - q[2]
    stand(k, *q, z, z + .5, CAST, TRIM)
    i = inset(q, .9)
    sheet(k, (i[0], i[2], z + .56), (i[1] - i[0], 0, 0), (0, i[3] - i[2], 0), TUBE, POOL, (i[1] - i[0], i[3] - i[2]))
    if k.near:
        n = int(max(w, d) / 2.6)
        for j in range(n):
            f = (j + .5) / n
            x, y = (lerp(q[0], q[1], f), q[3] + 1.4) if w > d else (q[1] + 1.4, lerp(q[2], q[3], f))
            stand(k, x - (.35 if w > d else .95), x + (.35 if w > d else .95), y - (.95 if w > d else .35), y + (.95 if w > d else .35), z, z + .38, HULL)


def pad(k, x, y, z, R, r):
    """A helipad: a disc on struts, its ring and mark painted, lamps round it."""
    n = k.by(20, 12, 8)
    k.lathe([(R * .4, z), (R * .5, z + 1.6), (R, z + 2.3), (R, z + 2.8)], n, [TRIM, TRIM, TRIM], (x, y), top=ROOF, flags=(0,))
    if k.far:
        return
    for a, b in ((.80, .72), (.40, .34)):
        o, i, m = ring(x, y, R * a, n), ring(x, y, R * b, n), n
        raw(k, [(*q, z + 2.86) for q in o + i], [((j, (j + 1) % m, m + (j + 1) % m, m + j), HULL, 0, None) for j in range(m)])
    if k.near:
        for s, l in ((-.16, .22), (.16, .22)):
            k.box(x + R * s - R * .04, x + R * s + R * .04, y - R * l, y + R * l, z + 2.7, z + 2.88, HULL)
        k.box(x - R * .13, x + R * .13, y - R * .04, y + R * .04, z + 2.7, z + 2.89, HULL)
        for j in range(10):
            a = TAU * j / 10
            u, v = x + R * .95 * math.cos(a), y + R * .95 * math.sin(a)
            k.box(u - .16, u + .16, v - .16, v + .16, z + 2.7, z + 3.05, TRIM)
            lit(k, GREEN if j % 2 else WHITE)


def billboard(k, x, y, z, turn, w, h, what, which, r, up=2.5, both=False):
    """A sign on a frame of its own, on a roof: posts, stays, a foot-way, lamps."""
    with k.at(x, y, 0, turn), k.wall((-w / 2, 0), (w / 2, 0)):
        cells = (7 * w / max(w, h), 7 * h / max(w, h)) if what == SCREEN and which < NET else (w / 3, h / 3) if what == SCREEN else (max(2, round(w / h * 1.1)), 1)
        board(k, (-w / 2, z + up, 0), (w, 0, 0), (0, h, 0), what, which, cells, .5, both)
        if k.far:
            return less(k, 1, 2, 3, 4, 5)
        for i in range(k.by(max(2, round(w / 5)), 2, 0)):
            u = lerp(-w / 2 + .8, w / 2 - .8, i / max(1, k.by(max(2, round(w / 5)), 2, 1) - 1))
            k.box(u - .16, u + .16, z - .1, z + up + h * .9, -.85, -.55, TRIM)
            less(k, 2)
            if k.near:
                k.bar((u, z, -.7 - h * .55), (u, z + up + h * .72, -.7), .2, .2, TRIM)
        if k.near:
            k.box(-w / 2, w / 2, z + up - .5, z + up - .35, -.5, 1.0, TRIM)
            for y in (z + up - .25, z + up + h + .02):
                k.box(-w / 2 - .25, w / 2 + .25, y, y + .23, -.6, .12, TRIM)


def ball(k, x, y, z, R, which=0):
    """A ball of lights."""
    n, m = k.by((16, 9), (10, 6), (6, 4))
    v = [(x + R * math.sin(PI * j / m) * math.cos(TAU * i / n), y + R * math.sin(PI * j / m) * math.sin(TAU * i / n), z - R * math.cos(PI * j / m)) for j in range(m + 1) for i in range(n)]
    f = []
    for j in range(m):
        for i in range(n):
            c = [j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i]
            uv = [(24 * i / n, 12 * j / m), (24 * (i + 1) / n, 12 * j / m), (24 * (i + 1) / n, 12 * (j + 1) / m), (24 * i / n, 12 * (j + 1) / m)]
            keep = [q for q in range(4) if not (j == 0 and q == 1 or j == m - 1 and q == 3)]
            f.append((tuple(c[q] for q in keep), ENGINE, 1, coded(SCREEN * 17 + LEDS + which, [uv[q] for q in keep])))
    raw(k, v, f)


def duct(k, a, b, z, w=.9):
    """A duct from one place of a roof to another, along x then y, on its feet."""
    z += .5 + w / 2
    for p, q in ((a, (b[0], a[1])), ((b[0], a[1]), b)):
        if math.dist(p, q) > w:
            x0, x1, y0, y1 = min(p[0], q[0]) - w / 2, max(p[0], q[0]) + w / 2, min(p[1], q[1]) - w / 2, max(p[1], q[1]) + w / 2
            k.box(x0, x1, y0, y1, z - w / 2, z + w / 2, TRIM)
    if k.near:
        k.box(b[0] - w * .8, b[0] + w * .8, b[1] - w * .8, b[1] + w * .8, z - w, z + w * 1.2, MACHINE, TRIM)


def panels(k, q, z, r):
    """Sheets that drink the sun, in rows."""
    n = max(1, int((q[3] - q[2]) / 2.8))
    for i in range(n):
        y = lerp(q[2], q[3], (i + .5) / n)
        v = [(q[0], y - .9, z + .5), (q[1], y - .9, z + .5), (q[1], y + .8, z + 1.5), (q[0], y + .8, z + 1.5)]
        v += [(a, b, c - .12) for a, b, c in v]
        k.put(v, [((0, 1, 2, 3), ENGINE, 1, sunned(q[1] - q[0], 1.97)), ((7, 6, 5, 4), TRIM, 0, None), ((0, 4, 5, 1), TRIM, 0, None), ((1, 5, 6, 2), TRIM, 0, None), ((2, 6, 7, 3), TRIM, 0, None), ((3, 7, 4, 0), TRIM, 0, None)])
        if k.near:
            for f in (.15, .85):
                x = lerp(q[0], q[1], f)
                stand(k, x - .1, x + .1, y + .3, y + .5, z, z + 1.15, TRIM)


def hoist(k, x, y, z, turn, reach=7.0):
    """What the window cleaners hang from: a carriage, an arm over the edge, a cradle on two ropes."""
    if not k.near:
        return
    with k.at(x, y, z, turn):
        stand(k, -1.2, 1.2, -1.0, 1.0, 0, 1.8, HULL, TRIM)
        k.bar((-1.5, 0, 2.6), (reach, 0, 3.9), .5, .6, TRIM)
        k.box(-.35, .35, -.35, .35, 1.7, 3.0, TRIM)
        k.bar((reach - .2, -1.6, 3.7), (reach - .2, 1.6, 3.7), .22, .22, TRIM)


def deck(k, q, z, r, what):
    """One lot of a roof. what: plant, garden, pool, panels, dishes, hut, light, tanks, court, pad."""
    x0, x1, y0, y1 = q
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    if min(w, d) < 2.5:
        return
    if what == "plant":
        nx, ny = max(1, min(4, int(w / 4.2))), max(1, min(3, int(d / 4.2)))
        s = min(1.25, w / nx / 3.9, d / ny / 3.9)
        for i in range(nx):
            for j in range(ny):
                if k.near or (i + j) % 2 == 0:
                    cooler(k, lerp(x0, x1, (i + .5) / nx), lerp(y0, y1, (j + .5) / ny), z, s, r.choice((1.7, 2.2, 2.2)))
        if k.near:
            duct(k, (x0 + .8, y0 + .3), (x1 - 1, y1 - .6), z, .7)
    elif what == "garden":
        a = r.uniform(.42, .58)
        bed(k, (x0, x0 + w * a - .8, y0, y1), z, r, .5, max(1, int(d / 5)))
        bed(k, (x0 + w * a + .8, x1, y0, y0 + d * .4), z, r, .5, max(1, int(w / 9)))
        if k.near:
            u, v = x0 + w * a + 1.2, y0 + d * .48
            for c, e in ((u, v), (x1 - .3, v), (u, y1 - .3), (x1 - .3, y1 - .3)):
                stand(k, c - .08, c + .08, e - .08, e + .08, z, z + 2.8, TRIM)
            k.box(u - .3, x1, v - .3, y1, z + 2.8, z + 2.95, TRIM)
            stand(k, u + .5, x1 - .8, y1 - 1.2, y1 - .7, z, z + .45, HULL)
    elif what == "pool":
        pool(k, (x0 + w * .08, x1 - w * .08 - (2 if d >= w else 0), y0 + d * .14, y1 - d * .14 - (2 if w > d else 0)), z, r)
    elif what == "panels":
        panels(k, q, z, r)
    elif what == "dishes":
        for i in range(k.by(3, 2, 0)):
            dish(k, lerp(x0, x1, (i + .5) / k.by(3, 2, 1)), cy + r.uniform(-.2, .2) * d, z, min(w / 6.5, d / 2.6, 2.6) * r.uniform(.7, 1), r.uniform(-.5, .5), r.uniform(.5, .9))
        aerial(k, x0 + .8, y1 - .8, z, r.uniform(5, 7), r, 2)
    elif what == "hut":
        t = r.uniform(3.4, 5.2)
        stand(k, x0 + w * .1, x1 - w * .12, y0 + d * .12, y1 - d * .1, z, z + t, r.choice((STONE, MACHINE, PLATES)), ROOF)
        if k.near:
            cooler(k, x0 + w * .35, cy, z + t, min(1, w / 5, d / 5))
            aerial(k, x1 - w * .25, cy, z + t, r.uniform(2.5, 4), r, 1)
            with k.wall((x0 + w * .1, y0 + d * .12), (x1 - w * .12, y0 + d * .12)):
                panel(k, .5, 1.5, z, z + 2.2, .08, HULL)
                k.box(1.8, 2.2, z + 2.3, z + 2.45, -SUNK, .2, LAMP)
    elif what == "light":
        # A roof of glass over what is under it.
        stand(k, x0, x1, y0, y1, z, z + .9, TRIM)
        sheet(k, (x0 + .4, y0 + .4, z + .96), (w - .8, 0, 0), (0, d - .8, 0), TUBE, POOL, (w - .8, d - .8))
        for i in range(k.by(6, 0, 0)):
            u = lerp(x0 + .2, x1 - .2, i / 5) if w > d else lerp(y0 + .2, y1 - .2, i / 5)
            k.box(*((u - .1, u + .1, y0, y1) if w > d else (x0, x1, u - .1, u + .1)), z + .85, z + 1.15, TRIM)
    elif what == "tanks":
        n = max(1, min(3, int(max(w, d) / 4)))
        R = min(w, d) * .5 if n == 1 else min(min(w, d) * .45, max(w, d) / n * .42)
        for i in range(n):
            f = (i + .5) / n
            x, y = (lerp(x0, x1, f), cy) if w > d else (cx, lerp(y0, y1, f))
            k.lathe([(R, z - .05), (R, z + R * 1.3 + 1), (0, z + R * 1.5 + 1.1)], k.by(10, 6, 4), [HULL, TRIM], (x, y))
            less(k, -1)
    elif what == "court":
        # A ground to play on, a fence of thin posts.
        stand(k, *q, z, z + .12, HULL)
        if k.near:
            for a, b, c, e in ((x0, x1, y0, y0 + .08), (x0, x1, y1 - .08, y1), (x0, x0 + .08, y0, y1), (x1 - .08, x1, y0, y1)):
                k.box(a, b, c, e, z + 3.4, z + 3.5, TRIM)
            for i in range(5):
                for y in (y0, y1):
                    x = lerp(x0 + .05, x1 - .05, i / 4)
                    k.box(x - .05, x + .05, y - .05, y + .05, z, z + 3.5, TRIM)
                    less(k, 0, 1)
            k.box(cx - .08, cx + .08, y0 + .5, y1 - .5, z + .1, z + .18, TRIM)
    elif what == "pad":
        pad(k, cx, cy, z, min(w, d) * .5, r)


KINDS = ("plant", "hut", "panels", "plant", "dishes", "garden", "tanks", "light", "plant", "hut")


def roof(k, q, z, r, kinds=None, lot=11.0, rim=True, mat=TRIM):
    """The roof of a house: a kerb, lots with a way between them."""
    if k.far:
        return
    if rim and (k.near or min(q[1] - q[0], q[3] - q[2]) > 18):
        kerb(k, rect(*q), z, 1.2, .35, mat)
    q = inset(q, 1.3)
    w, d = q[1] - q[0], q[3] - q[2]
    nx, ny = max(1, round(w / lot)), max(1, round(d / lot))
    kinds = list(kinds or KINDS)
    if kinds == list(KINDS):
        r.shuffle(kinds)
    for i in range(nx):
        for j in range(ny):
            a = (lerp(q[0], q[1], i / nx) + .6, lerp(q[0], q[1], (i + 1) / nx) - .6, lerp(q[2], q[3], j / ny) + .6, lerp(q[2], q[3], (j + 1) / ny) - .6)
            deck(k, a, z, r, kinds[(i * ny + j) % len(kinds)])


# ---- Words: houses ----

def sides(q):
    c = rect(*q)
    return [(c[i], c[(i + 1) % 4]) for i in range(4)]


def signs_on(k, q, z0, z1, r, which=None, n=1, on=(0, 1, 2, 3)):
    """Letters hung on the walls of a house: along the top of one, or upright on a blade."""
    s = sides(q)
    for i in range(n):
        a, b = s[on[(i + r.randrange(4)) % len(on)]]
        l, c = math.dist(a, b), r.choice((PINK, BLUE, GOLD, FIRE, BLUE)) if which is None else which
        with k.wall(a, b):
            if i % 2 == 0 and l > 12:
                h = min(3.6, l / 7)
                m = r.choice((4, 5, 6))
                u = r.uniform(1, max(1.1, l - h * m * .9 - 1))
                board(k, (u, z1 - h - 1.6, .45), (h * m * .9, 0, 0), (0, h, 0), LETTERS, c, (m, 1), .2)
                if k.far:
                    less(k, 1, 2, 3, 4, 5)
            elif not k.far:
                w, y0 = r.uniform(1.8, 2.8), r.uniform(lerp(z0, z1, .3), lerp(z0, z1, .55))
                m = r.choice((4, 5, 6))
                u = l * r.uniform(.1, .9)
                board(k, (u + .2, y0, .5 + w), (0, 0, -w), (0, w * m * 1.05, 0), r.choice((LETTERS, SHEET)), c + 8, (1, m), .4, True)
                if k.near:
                    for y in (y0 + .6, y0 + w * m - .4):
                        k.box(u - .1, u + .1, y, y + .2, -SUNK, .6, TRIM)
                        less(k, 0, 1)


def office(k, q, z0, z1, r, how="sheer", roofs=None, sign=.5):
    """An office house of glass. how: sheer, fins, bands, net, split, steps, cut."""
    x0, x1, y0, y1 = q
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    wall = {"sheer": WATER, "fins": PLATES, "bands": BANDS, "net": SHELL, "split": WATER, "steps": PLATES, "cut": WATER}[how]
    top, tq = z1, q
    if k.far and how != "cut":
        # (Its roof is never bare: from afar that is two metres more.)
        z1 = min(z1 + 2, getattr(k, "cap", 1e9))
    if how == "split" and not k.far:
        # Two boxes slid over one another, a lit storey between.
        m = z0 + 4 * round((z1 - z0) * r.uniform(.4, .6) / 4)
        g, e = r.uniform(-1.8, 1.8), r.uniform(1.0, 2.2)
        stand(k, x0, x1, y0, y1, z0, m, wall, ROOF)
        k.box(x0 + 1.6, x1 - 1.6, y0 + 1.6, y1 - 1.6, m - .05, m + 4.05, TRIM)
        less(k, 0, 1)
        for a, b in sides(inset(q, 1.6)):
            hall(k, a, b, m + .1, 3.8, r.randrange(8), .06, False)
        tq = (x0 + g, x1 + g, y0 - e + 1, y1 - e + 1)
        k.box(*tq, m + 4, z1, PLATES if r.random() < .5 else wall, ROOF)
        if k.near:
            hem(k, rect(*inset(tq, .4)), m + 3.92, .10, WHITE)
    elif how == "steps" and not k.far:
        s, m0, m1 = min(w, d) * .16, lerp(z0, z1, .55), lerp(z0, z1, .8)
        m0, m1 = z0 + 4 * round((m0 - z0) / 4), z0 + 4 * round((m1 - z0) / 4)
        stand(k, *q, z0, m0, wall, ROOF)
        a = (x0 + s, x1 - s * .3, y0 + s * .3, y1 - s)
        stand(k, *a, m0, m1, wall, ROOF)
        tq = (x0 + 1.7 * s, x1 - s * .6, y0 + s * .6, y1 - 1.7 * s)
        stand(k, *tq, m1, z1, wall, ROOF)
        if k.near:
            bed(k, (x0 + .5, x0 + s - .5, y0 + 1, y1 - s), m0, r, .5, 2, (3, 4.5))
            bed(k, (x0 + s, x1 - 1, y1 - s + .5, y1 - .6), m0, r, .5, 2, (3, 4.5))
            fins(k, *sides(a)[0], m0, m1 + 1.2, 2.67, .35, .12)
            fins(k, *sides(q)[0], z0, m0 + 1.2, 2.67, .35, .12)
            fins(k, *sides(q)[1], z0, m0 + 1.2, 2.67, .35, .12)
    elif how == "cut":
        # Its head cut aslant, glass to the last pane.
        lo, turn = z1 - min(w, d) * .55, r.randrange(2)
        o = rect(*q)
        zs = [lo if (x < cx) != bool(turn) else z1 for x, y in o]
        v = [(x, y, z0 - SUNK) for x, y in o] + [(x, y, z) for (x, y), z in zip(o, zs)]
        k.put(v, [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), WATER, 0, None) for i in range(4)] + [((4, 5, 6, 7), WATER, 0, None)])
        if not k.far:
            for i in range(4):
                rod(k, [(*o[i], z0), (*o[i], zs[i] + .1)], k.by(.16, .25, 0), TRIM, 3)
            line(k, [(*o[i], zs[i] + .1) for i in (0, 1, 2, 3, 0)], k.by(.13, .2, .3), r.choice((ICE, WHITE, TEAL, HOUSE)))
        roofs = ()
    else:
        o = facet(rect(*q), min(w, d) * .13)[0] if how == "net" and not k.far else rect(*q)
        if how == "net" and not k.far:
            skin(k, [(o, z0 - SUNK), (o, z1)], wall, ROOF)
        else:
            stand(k, *q, z0, z1 + (2 if how == "fins" and not k.near else 0), wall, ROOF)
        if how == "net" and not k.far:
            tq = inset(q, min(w, d) * .08)
            for z in k.by((z1 + .3, lerp(z0, z1, .5)), (z1 + .3,), ()):
                k.prism(grown(o, .25), z - .4, z + .4, TRIM, ROOF, TRIM)
        elif how == "fins":
            if k.near:
                for i in (0, 1, 2, 3):
                    fins(k, *sides(q)[i], z0, z1 + 2.4, 2.67 if (w if i % 2 == 0 else d) < 24 else 4.0, .55, .16)
                hem(k, grown(rect(*q), .45), z1 + 2.4, .10, WHITE)
        elif how == "bands":
            for i in range(1, k.by(int((z1 - z0) / 8), min(3, int((z1 - z0) / 16)), 0) + 1):
                z = z0 + (z1 - z0) * i / (k.by(int((z1 - z0) / 8), min(3, int((z1 - z0) / 16)), 1) + 0.0)
                k.box(x0 - .8, x1 + .8, y0 - .8, y1 + .8, z - .35, z + .05, HULL if r.random() < .2 else TRIM)
        elif how == "sheer":
            m = z0 + 4 * round((z1 - z0) * r.uniform(.45, .7) / 4)
            if not k.far:
                k.box(x0 - .12, x1 + .12, y0 - .12, y1 + .12, m, m + 4, MACHINE)
                less(k, 0, 1)
            if k.near:
                for a, b in rect(*q):
                    k.box(a - .16, a + .16, b - .16, b + .16, z0, z1 + 1.8, TRIM)
                    less(k, 0)
    if k.near and z1 - z0 > 14 and how != "split":
        for i in r.sample(range(4), 2):
            a, b = sides(q)[i]
            u = [Vector(a).lerp(Vector(b), f) for f in (.12, .88)]
            hall(k, tuple(u[0]), tuple(u[1]), z0 + .3, 5.4, r.randrange(8), .14)
            with k.wall(tuple(u[0]), tuple(u[1])):
                k.box(1.5, math.dist(*u) - 1.5, z0 + 5.9, z0 + 6.2, -SUNK, 2.4, TRIM)
                less(k, 0)
    if roofs != ():
        roof(k, tq, top, r, roofs)
    if r.random() < sign:
        signs_on(k, tq, z0, top, r)
    return tq


def flats(k, q, z0, z1, r, how="cross", roofs=("hut", "tanks", "plant", "dishes")):
    """A house of dwellings, a hundred to a stair: PIERS all round, deep clefts between its wings, bays and balconies
    up its fronts; on the roof tanks, huts, washing."""
    x0, x1, y0, y1 = q
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    if k.far:
        return stand(k, *q, z0, z1 + 2, PIERS, ROOF)
    if how == "cross":
        # Four wings round a stair; between them clefts where the pipes run.
        a, b = w * .19, d * .19
        parts = [(x0, x1, cy - b, cy + b, z1), (cx - a, cx + a, y0, y1, z1 - .12)]
        c = min(w, d) * .30
        parts.append((cx - c, cx + c, cy - c, cy + c, z1 + 3.4))
    else:
        # A slab in lengths, a cleft between every two.
        n = max(2, round(max(w, d) / 13))
        parts = []
        for i in range(n):
            f, g = i / n, (i + 1) / n
            e = 1.0 if i % 2 else 0.0
            parts.append((lerp(x0, x1, f) + .9, lerp(x0, x1, g) - .9, y0 + e, y1 - e, z1 - .12 * i) if w > d else (x0 + e, x1 - e, lerp(y0, y1, f) + .9, lerp(y0, y1, g) - .9, z1 - .12 * i))
        parts.append((x0 + .5, x1 - .5, cy - d * .28, cy + d * .28, z1 + 2.2) if w > d else (cx - w * .28, cx + w * .28, y0 + .5, y1 - .5, z1 + 2.2))
    for i, (*p, t) in enumerate(parts):
        stand(k, *p, z0, t, PIERS if i < 2 or how != "cross" else STONE, ROOF)
        if not k.near or i == len(parts) - 1:
            continue
        kerb(k, rect(*p), t, 1.1, .3, CAST)
        for j, (a, b) in enumerate(sides(p)):
            l = math.dist(a, b)
            if how == "cross" and l > min(w, d) * .5 or how != "cross" and j % 2 == (0 if w < d else 1) and 0 < i < len(parts) - 2:
                continue
            with k.wall(a, b):
                # Bays from top to bottom; balconies storey by storey on one front in three.
                m = max(1, int(l / 5.5))
                for n in range(m):
                    u = l * (n + .5) / m
                    if (n + j + i) % 3 == 0 and z1 - z0 < 60:
                        for s in range(1, int((t - z0) / 4)):
                            k.box(u - 1.6, u + 1.6, z0 + 4 * s - .15, z0 + 4 * s + 1.0, -SUNK, 1.25, TRIM if (i + j) % 2 else HULL)
                            less(k, 0)
                    else:
                        k.box(u - 1.15, u + 1.15, z0 + 2, t - 1.2, -SUNK, .8, BANDS, TRIM)
                        less(k, 0)
    if k.near:
        for s in range(1, int((z1 - z0) / 28) + 1):
            # The storey left open to the wind.
            k.box(cx - w * .31, cx + w * .31, cy - d * .31, cy + d * .31, z0 + 28 * s, z0 + 28 * s + 1.2, TRIM)
    p = parts[-1]
    aerial(k, (p[0] + p[1]) / 2, (p[2] + p[3]) / 2, p[4], r.uniform(6, 11), r)
    if how != "cross" and not k.near:
        stand(k, *inset(p[:4], 3), p[4], p[4] + 4.4, MACHINE, ROOF)
    if how != "cross" and k.near:
        roof(k, inset(p[:4], .8), p[4], r, roofs, 9, False)
    elif k.near:
        for i, (u, v) in enumerate(((x0 + 3, cy), (x1 - 3, cy), (cx, y0 + 3), (cx, y1 - 3))):
            if i % 2:
                k.lathe([(1.5, z1 - .1), (1.5, z1 + 2.6), (0, z1 + 3.0)], 8, [HULL, TRIM], (u, v))
                less(k, -1)
            else:
                cooler(k, u, v, z1, .9)


def old(k, q, z0, z1, r, sign=True):
    """A house from before: masonry, a cornice, huts and a tank on the roof, stairs of iron down its back, what one
    could sell written all over it."""
    stand(k, *q, z0, z1 + (3 if k.far else 0), STONE, ROOF)
    if k.far:
        return
    k.box(q[0] - .7, q[1] + .7, q[2] - .7, q[3] + .7, z1 - 1.0, z1 - .2, CAST, ROOF)
    if k.near:
        kerb(k, rect(*q), z1, 1.0, .4, CAST)
        for i, (a, b) in enumerate(sides(q)):
            l = math.dist(a, b)
            with k.wall(a, b):
                if i == 2:
                    for s in range(1, int((z1 - z0) / 4)):
                        k.box(l * .3, l * .3 + 6, z0 + 4 * s, z0 + 4 * s + .12, .05, 1.5, TRIM)
                        k.box(l * .3, l * .3 + 6, z0 + 4 * s + .95, z0 + 4 * s + 1.05, 1.4, 1.5, TRIM)
                        k.bar((l * .3 + (.6 if s % 2 else 5.4), z0 + 4 * s, .8), (l * .3 + (5.4 if s % 2 else .6), z0 + 4 * s + 4, .8), .7, .12, TRIM)
                else:
                    for n in range(max(1, int(l / 9))):
                        u = lerp(3, l - 3, (n + .5) / max(1, int(l / 9)))
                        k.box(u - 1.6, u + 1.6, z0 + 1, z1 - 2, -SUNK, .55, BANDS if n % 2 else STONE, TRIM)
                        less(k, 0)
    roof(k, q, z1, r, ("hut", "tanks", "hut", "plant"), 8.5, False)
    if sign:
        signs_on(k, q, z0, z1, r, None, k.by(3, 1, 0))


def park(k, q, z0, z1, r):
    """Cars, storey over storey: slabs open to the air, lamps under each, a ramp wound in a drum."""
    x0, x1, y0, y1 = q
    if k.far:
        return stand(k, *q, z0, z1 + 3, MACHINE, ROOF)
    i = inset(q, 1.8)
    stand(k, *i, z0, z1 - .4, MACHINE, ROOF)
    n = int((z1 - z0) / 4)
    for s in range(1, n + 1):
        z = z0 + (z1 - z0) * s / n
        k.box(*q, z - .5, z, CAST if s % 2 else TRIM, ROOF)
        if k.near:
            kerb(k, rect(*q), z, .95, .15, TRIM)
            if s < n:
                hem(k, rect(*inset(q, 1.5)), z + 3.3, .07, WHITE if s % 3 else AMBER)
    R = min(6.5, (y1 - y0) * .3)
    k.lathe([(R, z0 - .05), (R, z1 + 3.5), (R * .8, z1 + 4.2)], k.by(14, 8, 4), [BANDS, TRIM], (x1 - R * .3, y0 + R * .3), top=ROOF)
    if k.near:
        for s in range(1, n + 1):
            k.lathe([(R + .5, z0 + (z1 - z0) * s / n - .4), (R + .5, z0 + (z1 - z0) * s / n + .7)], 14, TRIM, (x1 - R * .3, y0 + R * .3))
        m = max(1, int((x1 - R - x0 - 5) / 2.8))
        for j in range(2 * m):
            # Those left on the roof.
            x, y = lerp(x0 + 2, x1 - R - 3, (j % m + .5) / m), y1 - 4 - 9 * (j // m)
            if r.random() < .7 and y > y0 + 4:
                k.box(x - .95, x + .95, y - 2.2, y + 2.2, z1 + .35, z1 + .95, HULL)
                k.box(x - .8, x + .8, y - 1.2, y + 1.3, z1 + .9, z1 + 1.5, WATER, HULL)


def drum(k, c, R, z0, z1, r, wall=BANDS, roofs=True, gap=8):
    """A round house, a sill at every other storey."""
    n = k.by(24, 12, 7)
    o = ring(*c, R, n)
    skin(k, [(o, z0 - SUNK), (o, z1)], wall, ROOF, wound=True)
    less(k, -2)
    if k.far:
        return
    m = int((z1 - z0) / gap)
    for i in range(1, m + 1):
        if k.near or i == m:
            z = z0 + (z1 - z0) * i / m
            k.lathe([(R + .7, z - .4), (R + .9, z - .1), (R + .7, z + .2)], n, TRIM, c, top=ROOF if i == m else TRIM)
    if roofs:
        if k.near:
            kerb(k, ring(*c, R + .6, n), z1 + .2, 1.1, .3)
        q = (c[0] - R * .62, c[0] + R * .62, c[1] - R * .62, c[1] + R * .62)
        roof(k, q, z1 + .2, r, None, 9, False)


def bridge_to(k, a, b, z, w=3.2, h=3.6, which=WHITE):
    """A way behind glass from one house to the next."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        k.box(0, l, -w / 2, w / 2, z, z + h, BANDS if k.far else WATER, TRIM)
        if not k.far:
            k.box(-.1, l + .1, -w / 2 - .25, w / 2 + .25, z - .5, z + .02, TRIM)
            tube(k, (0, -w / 2 - .3, z - .25), (l, -w / 2 - .3, z - .25), k.by(.09, .16, .2), which)
            if k.near:
                k.box(-.1, l + .1, -w / 2 - .25, w / 2 + .25, z + h - .02, z + h + .3, TRIM)
                for i in range(int(l / 3) + 1):
                    x = min(3 * i + .1, l - .1)
                    k.box(x - .1, x + .1, -w / 2 - .2, w / 2 + .2, z, z + h, TRIM)


def shops(k, a, b, z, r, h=4.2, deep=1.6, step=(7, 12), signs=True):
    """Along the wall from a to b, on the level z: one window after another, a name over each, a canopy."""
    l, x = math.dist(a, b), 0.0
    with k.wall(a, b):
        while x < l - 3:
            w = min(r.uniform(*step), l - x)
            if l - x - w < 4:
                w = l - x
            sheet(k, (x + .25, z + .05, .10), (w - .5, 0, 0), (0, h - .1, 0), STALL, r.randrange(8), (w - .5, h - .1))
            if signs:
                m = max(3, min(8, round((w - 1.5) / 1.3)))
                board(k, (x + .7, z + h + .30, deep * .55), (min(w - 1.4, m * 1.35), 0, 0), (0, 1.15, 0), r.choice((LETTERS, LETTERS, SHEET)), r.choice((PINK, BLUE, GOLD, FIRE, BLUE)), (m, 1), .14)
            if k.near:
                k.box(x - .16, x + .16, z - .05, z + h + 1.8, -SUNK, .45, r.choice((TRIM, CAST, MACHINE)))
                less(k, 0, 2)
                k.box(x + .25, x + w - .25, z + h, z + h + .16, -SUNK, deep, r.choice((TRIM, TRIM, HULL)))
                less(k, 0)
            x += w


def paved(k, q, z):
    """The bare deck of a quarter in great squares. (Alone it has corners only under its rail, and the shade there would
    darken all of it.)"""
    if k.far:
        return
    n = k.by(8, 4, 1)
    with laid(k):
        for i in range(n):
            for j in range(n):
                o = rect(lerp(q[0] + .5, q[1] - .5, i / n), lerp(q[0] + .5, q[1] - .5, (i + 1) / n), lerp(q[2] + .5, q[3] - .5, j / n), lerp(q[2] + .5, q[3] - .5, (j + 1) / n))
                raw(k, [(*p, z + .035) for p in o], [((0, 1, 2, 3), CAST if (i * 3 + j) % 5 == 0 else ROOF, 0, None)])


def podium(k, q, z, tall, r, wall=PLATES, hue=None, top=ROOF, skirts=True):
    """What a quarter stands on. Its foot goes down in the streets; its walls: piers, ribbon windows, slots of plant,
    lit storeys, screens; a rail and a line of light round its roof."""
    o, k.cap = rect(*q), tall
    with k.heap("body"):
        k.loft([(o, -.35 * tall), (o, 0), (o, z)], [UNDER, wall], top, TRIM)
    if k.far:
        return
    hue = r.choice((ICE, TEAL, WHITE, AMBER, HOUSE, ROSE)) if hue is None else hue
    with laid(k):
        hem(k, grown(o, .30), z - .5, k.by(.14, .22, .3), hue)
        if k.near:
            kerb(k, o, z, 1.15, .22, WATER)
        if not skirts:
            return
        for i, (a, b) in enumerate(sides(q)):
            l = math.dist(a, b)
            with k.wall(a, b):
                n = k.by(max(3, round(l / 11)), 3, 1)
                for j in range(n + 1):
                    u = min(max(l * j / n, .5), l - .5)
                    k.box(u - .7, u + .7, 2, z - 1.2, -SUNK, 1.0, (CAST, TRIM)[i % 2])
                    less(k, 0)
                for j in range(n):
                    u0, u1, e = l * j / n + .9, l * (j + 1) / n - .9, r.random()
                    h0 = 4 * r.randrange(1, max(2, int(z / 4) - 5))
                    if e < .30:
                        sheet(k, (u0, z - 7.6, .12), (u1 - u0, 0, 0), (0, 6.2, 0), STALL, r.randrange(16), (u1 - u0, 6.2))
                    elif e < .50:
                        panel(k, u0, u1, h0, h0 + 12, .5, MACHINE)
                    elif e < .72:
                        panel(k, u0, u1, h0 + 4, z - 3, r.uniform(.8, 2.2), r.choice((BANDS, PLATES, STONE, WATER)), ROOF)
                    elif e < .84:
                        sheet(k, (u0, h0, .16), (u1 - u0, 0, 0), (0, 14, 0), SCREEN, r.randrange(12), ((u1 - u0) / 3, 14 / 3))
                    if k.near and r.random() < .5:
                        k.box(u0 - .2, u1 + .2, z - 8.4, z - 8.1, -SUNK, 2.6, TRIM)
                        less(k, 0)
                    if k.near and r.random() < .35:
                        w = r.uniform(1.8, 2.8)
                        board(k, ((u0 + u1) / 2, z - 24, 1.0 + w), (0, 0, -w), (0, w * 6, 0), r.choice((LETTERS, SHEET)), r.choice((PINK, BLUE, GOLD, FIRE)) + 8, (1, 6), .4, True)
                        for y in (z - 23, z - 24 + w * 6 - 1):
                            k.box((u0 + u1) / 2 - .3, (u0 + u1) / 2 - .1, y, y + .3, -SUNK, 1.1, TRIM)
                            less(k, 0, 1)


# ---- The blocks: quarters on their podiums ----

def houses(k, r, plan, z):
    """The houses of a quarter: (word, its place, how high, how) one after the other. (Each has a luck of its own: the
    same from afar as from near.)"""
    luck = r.random()
    for i, (word, q, top, *how) in enumerate(plan):
        r = random.Random(f"{luck} {i}")
        if word == "drum":
            drum(k, ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2), min(q[1] - q[0], q[3] - q[2]) / 2, z, top, r, *how)
        else:
            dict(office=office, flats=flats, old=old, park=park)[word](k, q, z, top, r, *how)


def court(k, p, s):
    """Nine houses round a garden: dwellings in a cross, offices, a car park, a drum, an old corner house nobody would
    sell; in the garden a pool, trees, the glass roof of what is under it."""
    r, z = random.Random(s * 7 + 1), 44
    podium(k, (-49.4, 49.4, -49.4, 49.4), z, 90, r, PLATES, ICE)
    paved(k, (-49.4, 49.4, -49.4, 49.4), z)
    with laid(k):
        houses(k, r, [
            ("flats", (-48.5, -22.5, 21, 48.5), 86), ("office", (-15.5, 5, 25, 48.5), 76, "fins", ("plant", "light")),
            ("office", (12, 31, 22, 48.5), 82, "cut"), ("old", (37, 48.6, 19, 43), 60), ("office", (29, 48.5, -11, 12), 72, "net", ("pad",)),
            ("office", (21, 48.5, -48.5, -18), 80, "split"), ("flats", (-13, 14, -48.5, -35), 68, "slab"), ("drum", (-48, -21, -48, -21), 64),
            ("park", (-48.5, -29, -13, 13), 60)], z)
        if k.far:
            line(k, [(12, 22, 71), (31, 22, 82)], .5, ICE)
            return sheet(k, (-20, -20, z + .8), (18, 0, 0), (0, 30, 0), TUBE, POOL, (18, 30))
        # The garden.
        pool(k, (-18, -4, -26, 12), z, r)
        deck(k, (2, 13, -8, 14), z, r, "light")
        for q in ((-22, -20.4, -14, 16), (0, 14, -28, -25.5), (0, 2, -20, 10), (16, 26, 15, 18)):
            bed(k, q, z, r, .55, 4, (4.5, 7.5))
        billboard(k, 39, 6, 72, 0, 14, 6, SCREEN, 2, r) if k.near else None
        bridge_to(k, (5, 34), (12, 34), 58)
        bridge_to(k, (31, 30), (37, 30), 54)
        bridge_to(k, (38, -18), (38, -11), 62)
        ball(k, -8, -31.5, 73.5, 3.6)
        billboard(k, 43, 40, 60, PI / 2, 11, 7, SHEET, GOLD, r)


def fin(k, p, s):
    """A sail: a lens in plan, its forward edge one curve from the ground to a horn over the clouds; lines of one colour
    wander up it, cross, and part again."""
    r, t = random.Random(s * 4 + 1), 800.0

    def at(z, d=0.0):
        f = z / t
        b, a = 47 * (1 - .80 * f ** 1.7) * (1 - .06 * math.sin(PI * f)), 47 * (1 - .32 * f)
        w = 23 * (1 - .52 * f)
        n = 14 if not k.far else 8
        out = []
        for i in range(n):
            u = TAU * i / n
            c = math.cos(u)
            out.append(((a if c < 0 else b) * c, w * math.copysign(abs(math.sin(u)) ** 1.15, math.sin(u))))
        return grown(out, d) if d else out
    zs = [0, 90] + [90 + 660 * i / k.by(16, 8, 4) for i in range(1, k.by(16, 8, 4) + 1)]
    with k.heap("body"):
        skin(k, [(at(0), -.35 * t)] + [(at(z), z) for z in zs], [UNDER, PLATES, WATER], ROOF, TRIM, True)
    with laid(k):
        # The horn: the last storeys go up along the straight edge alone.
        top = at(750)
        n = len(top)
        x0, x1 = min(q[0] for q in top), max(q[0] for q in top)
        up = lambda x: 750 + 48 * ((x1 - x) / (x1 - x0)) ** 1.6
        v = [(x, y, 749.5) for x, y in top] + [(x, y, up(x)) for x, y in top]
        k.put(v, [((i, (i + 1) % n, n + (i + 1) % n, n + i), WATER, 0, None) for i in range(n)] + [((n, n + i, n + i + 1), TRIM, 0, None) for i in range(1, n - 1)] + [(tuple(reversed(range(n))), TRIM, 0, None)])
        line(k, [(x * 1.01, y * 1.02, up(x) + .4) for x, y in [*top, top[0]]], k.by(.5, .6, .9), HOUSE)
        # The lines that wander.
        m, steps = k.by(9, 6, 3), k.by(26, 10, 5)
        for j in range(m):
            f0, bend, z0, z1 = (j + r.uniform(.1, .9)) / m, r.uniform(-.16, .16), r.uniform(60, 130), r.uniform(560, 749)
            ph, amp = r.uniform(0, TAU), r.uniform(.015, .045)
            pts = []
            for i in range(steps + 1):
                e = i / steps
                pts.append((*round_(at(lerp(z0, z1, e), .7), f0 + bend * e + amp * math.sin(ph + 5 * e)), lerp(z0, z1, e)))
            line(k, pts, k.by(.36, .5, .9), HOUSE)
        if k.far:
            return
        for z in (180, 330, 480, 620):
            belt(k, at(z), at(z + 8), z, z + 8)
        for z, js in ((250, range(5, 9)), (404, range(11, 14)), (556, range(5, 9)), (690, range(0, 3))):
            # A garden four storeys high, let into the skin.
            skin(k, [(at(z, .3), z), (at(z + 15, .3), z + 15)], TRIM, code=(STALL, HALL + 5), only=js)
            for e in (0, 15):
                ledge_round(k, at(z + e), z + e, .7, .6)
        for i in range(n if k.near else 0):
            rod(k, [(*at(z, .1)[i], z) for z in zs if z >= 90], .24, TRIM, 3)
        for i in range(k.by(4, 2, 0)):
            hoist(k, lerp(x0 + 4, x1 - 4, i / 3), 0, 752, 0)
        aerial(k, x0 + 3, 0, 780, 19, r, 3)


def round_(o, f):
    """The place a share f of the way round an outline, corner by corner."""
    n = len(o)
    f = (f % 1.0) * n
    i = int(f) % n
    a, b, t = o[i], o[(i + 1) % n], f - int(f)
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def terrace(k, p, s):
    """A quarter on a slope that somebody built: three decks one over the other, each planted; dwellings step back up
    them, offices stand along the high side."""
    r, z, k.cap = random.Random(s * 5 + 2), (34, 46, 58), 100
    q = [(-49.4, 49.4, -49.4, 49.4), (-49.0, 49.0, -21, 49.0), (-48.6, 48.6, 12, 48.6)]
    with k.heap("body"):
        k.box(*q[1], z[0] - 9, z[1], BANDS, ROOF)
        k.box(*q[2], z[1] - 9, z[2], PLATES, ROOF)
    podium(k, q[0], z[0], 100, r, BANDS, TEAL)
    paved(k, q[0], z[0])
    with laid(k):
        houses(k, r, [("office", (-48, -27, -48.5, -26), 58, "steps"), ("flats", (-20, 4, -48.5, -35), 56, "slab"), ("office", (13, 30, -48.5, -28), 50, "bands", ("garden",)), ("old", (36, 48.8, -48.8, -28), 54)], z[0])
        houses(k, r, [("flats", (-48.5, -26, -16, 7), 84, "cross"), ("park", (-17, 6, -14, 8), 60), ("office", (13, 47, -16, 6), 70, "split")], z[1])
        houses(k, r, [("office", (-48, -26, 18, 48), 96, "fins", ("plant", "dishes")), ("flats", (-19, 6, 24, 48), 92, "cross"), ("office", (12, 28, 20, 48), 78, "sheer", ("pool",)), ("office", (34, 48.4, 18, 48), 99.5, "cut")], z[2])
        for i in (1, 2):
            x0, x1, y0, _ = q[i]
            if not k.far:
                hem(k, grown(rect(*q[i]), .3), z[i] - .4, k.by(.12, .18, .3), (TEAL, WHITE)[i - 1])
                shops(k, (x0, y0), (x1, y0), z[i - 1], r, 4.4, 1.6, (8, 14), k.near)
            if k.near:
                kerb(k, rect(*q[i]), z[i], 1.1, .2, WATER)
                for j in range(6):
                    u = lerp(x0 + 3, x1 - 12, j / 5)
                    bed(k, (u, u + 8, y0 + .8, y0 + 2.6), z[i], r, .5, 2, (3.5, 5.5))
        if k.far:
            return
        bridge_to(k, (6, 37), (12, 37), 70)
        bridge_to(k, (28, 34), (34, 34), 74)
        if k.near:
            for i, (x, y) in enumerate(((8, -21), (-22, 12))):
                # Moving stairs under glass, from deck to deck.
                a, b = (x, y - 11, z[i] + .3), (x, y + 1.5, z[i + 1] + .3)
                k.bar(a, b, 3.0, .5, TRIM)
                k.bar((a[0], a[1], a[2] + 2.6), (b[0], b[1], b[2] + 2.6), 3.2, .14, WATER)
                for e in (-1.55, 1.55):
                    line(k, [(x + e, a[1], a[2] + .5), (x + e, b[1], b[2] + .5)], .06, WHITE)
        billboard(k, 27, -25, z[0], 0, 20, 9, SCREEN, 5, r)
        ball(k, -5, 16, 65.5, 4.2, 1)


def cooling(k, x, y, z, R, h):
    """A cooling tower: a waist, a lip, legs crossed at its foot."""
    n = k.by(24, 12, 5)
    if k.far:
        return k.lathe([(R, z), (R * .70, z + h * .70), (R * .76, z + h)], n, HULL, (x, y), top=MACHINE)
    k.lathe([(R, z + h * .10), (R * .80, z + h * .42), (R * .70, z + h * .70), (R * .76, z + h), (R * .70, z + h), (R * .64, z + h * .75), (0, z + h * .72)], n, [HULL, HULL, HULL, TRIM, MACHINE, MACHINE], (x, y))
    less(k, -1)
    if k.near:
        for i in range(n):
            a, b = TAU * i / n, TAU * (i + 1) / n
            k.bar((x + R * math.cos(a), y + R * math.sin(a), z - .1), (x + R * .97 * math.cos(b), y + R * .97 * math.sin(b), z + h * .11), .35, .35, HULL)
        hem(k, ring(x, y, R * .78, n), z + h * .985, .12, RED)
    k.lathe([(R * .82, z - .05), (R * .82, z + h * .1)], n, MACHINE, (x, y))
    less(k, -1, -2)


def racks(k, q, z0, z1, r):
    """Where the machines think: a windowless house, louvres, chillers from end to end of its roof, ducts down its walls,
    one line of light."""
    stand(k, *q, z0, z1, r.choice((STONE, PLATES)), ROOF)
    if k.far:
        return stand(k, *inset(q, 1), z1, z1 + 2, MACHINE, TRIM)
    k.box(q[0] - .25, q[1] + .25, q[2] - .25, q[3] + .25, z1 - 7, z1 - 3, MACHINE)
    less(k, 0, 1)
    hem(k, grown(rect(*q), .3), z1 - 2.6, k.by(.10, .16, .2), r.choice((TEAL, ICE)))
    w, d = q[1] - q[0], q[3] - q[2]
    nx, ny = max(1, round(w / k.by(4.6, 9, 1))), max(1, round(d / k.by(5.6, 11, 1)))
    for i in range(nx):
        for j in range(ny):
            cooler(k, lerp(q[0] + .8, q[1] - .8, (i + .5) / nx), lerp(q[2] + .8, q[3] - .8, (j + .5) / ny), z1, k.by(1.15, 2.1, 1), 2.0)
    if k.near:
        kerb(k, rect(*q), z1, 1.6, .3)
        for a, b in sides(q):
            l = math.dist(a, b)
            with k.wall(a, b):
                for i in range(max(2, int(l / 6))):
                    u = lerp(1.5, l - 1.5, (i + .5) / max(2, int(l / 6)))
                    if r.random() < .6:
                        k.box(u - .7, u + .7, z0, z1 + 1.8, -SUNK, r.uniform(.7, 1.3), TRIM)
                        less(k, 0, 2)
                    else:
                        panel(k, u - 1.6, u + 1.6, z0 + 2, z0 + 6, .4, MACHINE)


def transformers(k, q, z, r):
    """A yard of transformers under a gantry of wires."""
    x0, x1, y0, y1 = q
    n = k.by(4, 2, 0)
    for i in range(n):
        x = lerp(x0, x1, (i + .5) / n)
        stand(k, x - 2.0, x + 2.0, y0 + 3, y0 + 7.4, z, z + 3.6, MACHINE, HULL)
        stand(k, x - 3.1, x - 2.1, y0 + 3.4, y0 + 7, z, z + 3.0, TRIM)
        if k.near:
            for j in (-1.1, 0, 1.1):
                k.lathe([(.32, z + 3.5), (.16, z + 5.6)], 6, HULL, (x + j, y0 + 5.2))
                k.bar((x + j, y0 + 5.2, z + 5.6), (x + j, y1 - 2, z + 10.6), .06, .06, TRIM)
    for y in ((y1 - 2, y0 + 1) if k.near else ()):
        for x in (x0 + .5, (x0 + x1) / 2, x1 - .5):
            stand(k, x - .3, x + .3, y - .3, y + .3, z, z + 11, TRIM)
        k.box(x0, x1, y - .25, y + .25, z + 10.4, z + 11.1, TRIM)
    for x in ((x0 - .2, x1 + .2) if k.near else ()):
        k.box(x - .08, x + .08, y0, y1, z, z + 2.6, TRIM)


def carstack(k, q, z0, z1, r):
    """A tower of cars: a frame, a car or a gap in each of its holes, a lift between."""
    x0, x1, y0, y1 = q
    stand(k, x0 + .6, x1 - .6, y0 + .6, y1 - .6, z0, z1, MACHINE, ROOF)
    if k.far:
        return
    n, m = max(2, round((z1 - z0) / 2.6)), max(2, round((x1 - x0) / 3.2))
    for i in range(k.by(n, n // 2, 0) + 1):
        z = lerp(z0, z1, i / k.by(n, n // 2, 1))
        k.box(x0, x1, y0, y1, z - .16, z + .16, TRIM)
        for j in range(m if k.near and i < n else 0):
            x = lerp(x0, x1, (j + .5) / m)
            for y in (y0 + .15, y1 - .95):
                if r.random() < .72:
                    k.box(x - .95, x + .95, y, y + .8, z + .3, z + 1.5, HULL)
    for j in range(m + 1 if k.near else 0):
        x = lerp(x0 + .1, x1 - .1, j / m)
        for y in (y0 + .1, y1 - .1):
            k.box(x - .13, x + .13, y - .13, y + .13, z0, z1, TRIM)
            less(k, 0, 1)


def works(k, p, s):
    """What keeps the lights on: houses of machines under their chillers, two cooling towers, a yard of transformers,
    stacks with red lights, a tower of cars; on the one free roof somebody plays ball."""
    r, z = random.Random(s * 3 + 4), 40
    podium(k, (-49.4, 49.4, -49.4, 49.4), z, 85, r, PLATES, TEAL)
    paved(k, (-49.4, 49.4, -49.4, 49.4), z)
    with laid(k):
        for q, top in (((-48.5, -12, -48.5, -24), 60), ((-48.5, -26, -17, 14), 66), ((22, 48.5, 22, 48.5), 63)):
            racks(k, q, z, top, r)
        for x, y, R in ((-33, 33.5, 14.5), (-3.5, 35, 12.8)):
            cooling(k, x, y, z, R, 40 if R > 14 else 34)
        carstack(k, (37, 48.5, -48.5, -30), z, 72, r)
        houses(k, r, [("office", (18, 32, -48.5, -28), 58, "bands", ("court",)), ("old", (32, 48.4, -20, 12), 56)], z)
        transformers(k, (-6, 14, -47, -26), z, r)
        for i, x in enumerate((-16, -9.5)):
            k.lathe([(2.3, z - .1), (1.8, 83)], k.by(12, 8, 4), [HULL, TRIM], (x, -5), top=MACHINE)
            less(k, -2)
            if not k.far:
                for zz in (64, 81):
                    hem(k, ring(x, -5, 2.35, k.by(12, 6, 4)), zz, .16, RED if zz > 80 else WHITE)
        if k.far:
            return
        for i in range(k.by(5, 3, 0)):
            # The mains, from house to house on their racks.
            y = -14 + 2.0 * i
            k.pipe([(-26, y, 47 + .1 * i), (22, y, 47 + .1 * i), (22, y, z)] if i % 2 else [(-26, y, 47), (26 + 1.1 * i, y, 47), (26 + 1.1 * i, 24, 47)], .7, k.by(8, 5, 3), (HULL, TRIM)[i % 2])
            less(k, -1, -2)
        if k.near:
            for i in range(5):
                x = -20 + 10 * i
                for y in (-15.2, -4.8):
                    stand(k, x - .25, x + .25, y - .25, y + .25, z, 48.6, TRIM)
                k.box(x - .25, x + .25, -15.4, -4.6, 45.8, 46.3, TRIM)
            deck(k, (-2, 18, 2, 18), z, r, "court")
        billboard(k, 40, -8, 56, PI / 2, 15, 7, SHEET, FIRE, r)


def vaults(k, p, s):
    """A station: trains come in under three vaults of glass, side by side and unlike in length; along them a wall of
    offices, dwellings, a clock house; its forecourt hangs over the street."""
    r, z = random.Random(s * 9 + 5), 46
    podium(k, (-49.4, 49.4, -49.4, 49.4), z, 95, r, BANDS, WHITE)
    paved(k, (-49.4, 49.4, -49.4, 49.4), z)
    with laid(k):
        for i, (y, w, x0, x1, h) in enumerate(((-14, 20, -36, 48.5, 15), (6.5, 19, -44, 48.5, 18), (26, 18, -30, 48.5, 14))):
            n = k.by(12, 6, 4)
            with k.at(0, y, 0):
                k.barrel(x0, x1, w - 1.2, z - .1, z + 4, h - 4, STONE, SHELL, WATER, n)
                if k.far:
                    continue
                for j in range(k.by(12, 5, 0) + 1):
                    # The ribs, and the lit line of one in three.
                    x = lerp(x0 + .3, x1 - .3, j / k.by(12, 5, 1))
                    a = [(x, (w / 2 - .4) * math.cos(PI * q / 8), z + 4 + (h - 3.7) * math.sin(PI * q / 8)) for q in range(9)]
                    k.pipe(a, .28, k.by(4, 3, 3), TRIM)
                    less(k, -1, -2)
                    if k.near and j % 3 == 0:
                        line(k, [(u, v * 1.02, t + .32) for u, v, t in a], .08, WHITE)
                if k.near:
                    # What comes out at the end: tracks, a train.
                    with k.wall((x0, w / 2 - 1), (x0, -w / 2 + 1)):
                        sheet(k, (1, z + .1, .2), (w - 4, 0, 0), (0, 5, 0), STALL, HALL + i, (w - 4, 5))
        houses(k, r, [("office", (-20, 48, 38, 48.5), 84, "fins", ("plant", "garden", "panels")), ("flats", (-6, 48, -48.5, -30), 78, "slab"), ("old", (-48, -32, -48, -30), 70, False), ("office", (-48.4, -26, 38, 48.4), 94, "cut"), ("drum", (-28, -10, -48, -30), 60)], z)
        if k.far:
            return
        # The clock house's four faces; the forecourt.
        for i in range(4):
            e = 8.3 if i % 2 else 9.3
            with k.at(-40, -39, 0, i * PI / 2), k.wall((-3, -e), (3, -e)):
                k.plate([(3 + 2.6 * math.cos(TAU * q / 16), 64 + 2.6 * math.sin(TAU * q / 16)) for q in range(16)], 0, .3, TRIM, TRIM)
                lit(k, WHITE)
                k.box(2.85, 3.15, 63.8, 66, .28, .42, MACHINE)
                k.box(3, 4.5, 63.85, 64.15, .28, .42, MACHINE)
        if k.near:
            for i in range(5):
                bed(k, (-48, -46, -26 + 11 * i, -18 + 11 * i), z, r, .5, 2, (5, 7))
            for i in range(9):
                y = -24 + 2.6 * i
                k.box(-44, -40, y, y + 1.9, z + .3, z + 1.0, HULL)
                k.box(-43.1, -40.9, y + .15, y + 1.75, z + .95, z + 1.5, WATER, HULL)
        with k.wall((-20, 37.9), (48, 37.9)):
            sheet(k, (30, 66, .6), (22, 0, 0), (0, 12, 0), SCREEN, 1, (7, 3.8))


# ---- Towers ----

def steps_of(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def rise(k, at, zs, mats, top=ROOF, tall=None, wound=False, apart=False):
    """A tower: its outline at each height, its foot buried; apart: away from the first."""
    rings = [(at(z), z) for z in zs]
    if apart:
        return skin(k, rings, mats, top, TRIM, wound)
    k.cap = tall
    with k.heap("body"):
        skin(k, [(at(zs[0]), -.35 * tall)] + rings, [UNDER, *mats], top, TRIM, wound)


def porch(k, o, r, z=88, hue=WHITE):
    """The foot of a tower among the roofs: a wider house, lit halls behind glass, a garden on it. (Its outline: convex.)"""
    # (Its foot goes down with that of the tower.)
    skin(k, [(o, -.35 * k.cap), (o, 0), (o, z)], [UNDER, PLATES], ROOF)
    if k.far:
        return less(k, -2)
    n = len(o)
    hem(k, grown(o, .35), z - .4, k.by(.16, .25, .4), hue)
    if not k.near:
        return
    kerb(k, o, z, 1.1, .25, WATER)
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]
        l = math.dist(a, b)
        if l > 9:
            hall(k, tuple(Vector(a).lerp(Vector(b), .06)), tuple(Vector(a).lerp(Vector(b), .94)), z - 9.4, 8, i, .15)
        for j in range(int(l / 9)):
            c = Vector(a).lerp(Vector(b), (j + .5) / int(l / 9)) * .955
            tree(k, c.x, c.y, z, r.uniform(5, 8), r)


def cap_light(k, o, z, h, which=FLOOD, wall=TRIM, step=3.0):
    """A lit box behind blades of metal, a lid on it: a crown one sees from another town."""
    i = grown(o, -1.2)
    skin(k, [(i, z - .1), (i, z + h)], TRIM, TRIM, code=(TUBE, which))
    ledge_round(k, o, z + h, .4, .7, wall)
    n = len(o)
    if k.far:
        return
    for j in range(n):
        a, b = o[j], o[(j + 1) % n]
        m = max(1, round(math.dist(a, b) / (step if k.near else step * 2.5)))
        for q in range(m):
            x, y = lerp(a[0], b[0], q / m), lerp(a[1], b[1], q / m)
            k.box(x - .22, x + .22, y - .22, y + .22, z - .1, z + h, wall)
            less(k, 0, 1)


def name_on(k, a, b, z, h, which, r, what=LETTERS, m=5):
    """The name of its owners, in letters as high as a house."""
    l = math.dist(a, b)
    w = min(l * .86, h * m)
    with k.wall(a, b):
        board(k, ((l - w) / 2, z, .7), (w, 0, 0), (0, h, 0), what, which, (m, 1), .5)
        if k.far:
            less(k, 1, 2, 3, 4, 5)


def hexagon(x, y, R, a=0.0):
    return ring(x, y, R, 6, a)


def deco(k, p, s):
    """Seven shafts of six sides, like a comb of basalt, each ending lower than the last as one goes round the first; a
    white line burns in every cleft between them; each head is cut aslant."""
    r, t = random.Random(s * 11 + 3), 900.0
    R = 21.5
    d = R * math.sqrt(3) + 1.6
    foot = ring(0, 0, 68, 12, .26)
    rise(k, lambda z: grown(foot, -.10 * z), (0, 40, 74), [PLATES], ROOF, t)
    heads = [838, 706, 592, 470, 372, 282, 206]
    cs = [(0, 0)] + [(d * math.cos(PI / 6 + i * PI / 3), d * math.sin(PI / 6 + i * PI / 3)) for i in range(6)]
    with laid(k):
        k.lathe([(R * 1.25, 70), (R * 1.2, 330)], 6, MACHINE, top=TRIM)
        for i, ((x, y), h) in enumerate(zip(cs, heads)):
            at = lambda z: hexagon(x, y, R * lerp(1.0, .90 if i else .80, z / h))
            mats = [WATER] if i % 3 != 1 else [PLATES]
            o, m = at(h), 6
            skin(k, [(at(z), z) for z in ((60, h * .5, h) if not k.far else (60, h))], mats, TRIM, TRIM)
            # The head: cut aslant, towards the first shaft.
            c = Vector((x, y)).normalized() if i else Vector((1, 0))
            up = lambda q: h + (26 if i else 34) * (.5 - (Vector(q) - Vector((x, y))).dot(c) / (2 * R))
            v = [(*q, h - .5) for q in o] + [(*q, up(q)) for q in o]
            k.put(v, [((j, (j + 1) % m, m + (j + 1) % m, m + j), WATER, 0, None) for j in range(m)] + [(tuple(range(m, 2 * m)), WATER, 0, None), (tuple(reversed(range(m))), TRIM, 0, None)])
            if not k.far:
                line(k, [(*q, up(q) + .3) for q in [*o, o[0]]], k.by(.35, .5, 1), WHITE)
                for z in range(150, int(h) - 40, k.by(116, 116, 999)):
                    belt(k, at(z), at(z + 8), z, z + 8, .3)
            if k.near:
                for q in range(6):
                    rod(k, [(*grown(at(60), .1)[q], 60), (*grown(at(h), .1)[q], h)], .42, TRIM, 3)
        for i in range(6):
            # In the clefts, where three of them meet.
            a = i * PI / 3
            x, y = (R + 1.0) * math.cos(a), (R + 1.0) * math.sin(a)
            z1 = sorted((heads[1 + i], heads[1 + (i - 1) % 6]))[1]
            if not k.far or i % 2 == 0:
                tube(k, (x * 1.0, y * 1.0, 80), (x * .97, y * .97, min(z1 + 14, 820)), k.by(.7, .9, 1.6), WHITE)
        if not k.far:
            porch(k, ring(0, 0, 66, 12, .26), r, 86)
        aerial(k, -8, 5, 842, 50, r, 4)
        if k.far:
            k.box(-1, 1, -1, 1, 838, 890, TRIM)


def twin(k, p, s):
    """Two blades of sheer glass lean towards one another and never touch: between them bridges, a garden behind glass
    half way up, a thread of blue light all the way."""
    r, t = random.Random(s), 700.0

    def blade_at(sy, h):
        def at(z):
            f = z / t
            a, w, c = lerp(35, 24, f), lerp(12.5, 7.5, f), sy * lerp(20, 11.5, f)
            o = [(-a, c - w * .30 * sy), (-a * .55, c - w * sy), (a * .62, c - w * sy), (a, c + w * .10 * sy), (a * .8, c + w * sy), (-a * .8, c + w * sy)]
            return o if sy > 0 else o[::-1]
        return at
    zs = k.by((0, 50, 200, 350, 500), (0, 50, 350), (0, 50))
    A, B = blade_at(-1, 640), blade_at(1, 540)
    rise(k, A, [*zs, 640], [PLATES, WATER], TRIM, t)
    with k.heap("body"):
        k.box(-30, 30, -24, 24, -20, 60, PLATES, ROOF)
    with laid(k):
        porch(k, soft(0, 0, 96, 74, 12, k.by(3, 2, 1)), r, 88, ICE)
        skin(k, [(B(z), z) for z in [*zs, 540]], [PLATES, WATER], TRIM, TRIM)
        for at, h, rise_, way in ((A, 640, 52, 1), (B, 540, 40, -1)):
            # Each head a slant of glass, the one the other way from the other.
            o = at(h)
            n, x0, x1 = len(o), min(q[0] for q in o), max(q[0] for q in o)
            up = lambda q: h + rise_ * ((q[0] - x0) / (x1 - x0) if way > 0 else (x1 - q[0]) / (x1 - x0)) + .5
            v = [(*q, h - .5) for q in o] + [(*q, up(q)) for q in o]
            k.put(v, [((j, (j + 1) % n, n + (j + 1) % n, n + j), WATER, 0, None) for j in range(n)] + [(tuple(range(n, 2 * n)), WATER, 0, None), (tuple(reversed(range(n))), TRIM, 0, None)])
            line(k, [(*q, up(q) + .3) for q in [*o, o[0]]], k.by(.35, .5, .9), ICE)
        gap = lambda z: lerp(20, 11.5, z / t) - lerp(12.5, 7.5, z / t)
        tube(k, (0, 0, 84), (0, 0, 536), k.by(.6, .8, 1.3), ICE)
        for z, h in ((292, 24), (420, 12), (180, 8)) if not k.far else ((292, 24),):
            g, w = gap(z) + 1.5, 24 if h > 20 else 7
            k.box(-w, w, -g, g, z, z + h, WATER, ROOF)
            if k.far:
                continue
            for a, b in (((-w, g), (-w, -g)), ((w, -g), (w, g))):
                hall(k, a, b, z + .5, h - 1, 3, .15)
            k.box(-w - .6, w + .6, -g, g, z - 1.0, z + .05, TRIM)
            k.box(-w - .6, w + .6, -g, g, z + h - .05, z + h + 1.0, TRIM)
            for e in (-w - .7, w + .7):
                tube(k, (e, -g, z - .5), (e, g, z - .5), k.by(.2, .3, .4), WHITE)
            if h > 20 and k.near:
                for i in range(5):
                    tree(k, -20 + 10 * i, 0, z + h + 1, 8, r)
        if k.far:
            return
        for at, h, zz in ((A, 640, (150, 262, 374, 500)), (B, 540, (206, 340, 460))):
            for z in zz:
                belt(k, at(z), at(z + 8), z, z + 8, .4)
            mullions(k, at, (90, h), 6, .2, (1, 4) if h > 600 else (4, 1))
            mullions(k, at, (90, h), 2, .2, (0, 2, 3, 5))
            if k.near:
                for i in (0, 1, 2, 3):
                    rod(k, [(*grown(at(z), .15)[i], z) for z in (50, h)], .35, TRIM, 3)
                    if i in (1, 2):
                        rod(k, [(*grown(at(z), .15)[(i + 3) % 6], z) for z in (50, h)], .35, TRIM, 3)
        name_on(k, *(lambda o: (o[4], o[3]))(A(600)), 604, 11, BLUE, r)


def arch(k, p, s):
    """A needle's eye: a thin tower parts in two at a third of its height and closes again under its head; round the eye
    a hem of amber light, across it three bridges and a garden."""
    r, t = random.Random(s * 6 + 5), 450.0
    a_ = lambda z: 27 * (1 - .60 * (z / t) ** 1.5)
    eye = lambda z: 0.0 if not .30 < z / t < .84 else 8.5 * math.sin(PI * (z / t - .30) / .54) ** .75
    deep = lambda z: 15 * (1 - .42 * z / t)
    zs = k.by([0, 60, 100, 135] + steps_of(142, 372, 14) + [378, 400, 420], [0, 60, 135] + steps_of(150, 364, 6) + [378, 420], [0, 135, 190, 318, 378, 420])
    zs = sorted(set(round(z, 2) for z in zs))

    def leg(m):
        def at(z):
            i, o, d = eye(z) - .4, a_(z), deep(z)
            c = min(4.5, d * .4, (o - i) * .4)
            if k.far:
                q = [(i, -d), (o, -d), (o, d), (i, d)]
                return q if m > 0 else [(-x, y) for x, y in q][::-1]
            q = [(i, -d), (o - c, -d), (o, -d + c), (o, d - c), (o - c, d), (i, d)]
            return q if m > 0 else [(-x, y) for x, y in q][::-1]
        return at
    k.cap = t
    with k.heap("body"):
        for m in (1, -1):
            at = leg(m)
            skin(k, [(at(0), -.35 * t)] + [(at(z), z) for z in zs], [UNDER, PLATES, WATER], TRIM, TRIM)
    with laid(k):
        porch(k, soft(0, 0, 74, 56, 9, k.by(3, 2, 1)), r, 88, AMBER)
        for y in (-1, 1):
            for m in (-1, 1):
                pts = [(m * (eye(z) - .1), y * (deep(z) + .25), z) for z in zs if 130 <= z <= 380]
                if k.far:
                    strip(k, pts, (0, y, 0), 1.6, AMBER)
                else:
                    line(k, pts, k.by(.32, .45, .9), AMBER)
        o = lambda z: [(-a_(z), -deep(z)), (a_(z), -deep(z)), (a_(z), deep(z)), (-a_(z), deep(z))]
        cap_light(k, facet(grown(o(420), -1.5), 3)[0] if not k.far else grown(o(420), -1.5), 420, 12, AMBER)
        if k.far:
            return
        for z, h in ((200, 4), (258, 12), (326, 4)):
            w, d = eye(z + h / 2) + .5, deep(z) * (.9 if h > 5 else .35)
            k.box(-w, w, -d, d, z, z + h, WATER, ROOF)
            k.box(-w, w, -d - .4, d + .4, z - .7, z + .05, TRIM)
            for y in (-1, 1):
                tube(k, (-w, y * (d + .5), z - .3), (w, y * (d + .5), z - .3), k.by(.15, .22, .3), WHITE)
            if h > 5 and k.near:
                hall(k, (-w, -d), (w, -d), z + .3, 11, 5, .12)
                hall(k, (w, d), (-w, d), z + .3, 11, 6, .12)
                for x in (-4, 3):
                    tree(k, x, 0, z + h, 7, r)
        for z in (116, 392):
            belt(k, facet(o(z), 4.6)[0], facet(o(z + 8), 4.4)[0], z, z + 8, .4)
        if k.near:
            for m in (1, -1):
                for i in (1, 2, 3, 4):
                    at = leg(m)
                    rod(k, [(*[(x + math.copysign(.1, x), y * 1.01) for x, y in at(z)][i], z) for z in zs if z >= 60], .24, TRIM, 3)
            # The lifts that climb the inside of the eye, alight.
            for m in (-1, 1):
                for z in (172, 236, 300):
                    e = eye(z)
                    k.box(m * e - 1.1, m * e + 1.1, -1.6, 1.6, z, z + 5, TRIM)
                    lit(k, WHITE)
        aerial(k, 0, 0, 432, 17, r, 3)


def needle(k, p, s):
    """A needle one goes up to look: a shaft of glass between three fins, a basket of lozenges round its foot, two decks
    threaded on it, rings of light that run to its point."""
    r, t = random.Random(s + 8), 900.0
    n = k.by(18, 9, 6)
    shaft = [(13.0, 0), (11.0, 90), (6.4, 330), (5.0, 560), (4.2, 700), (2.4, 790)]
    k.cap = t
    with k.heap("body"):
        k.lathe([(13, -.35 * t)] + shaft, n, [UNDER, PLATES, WATER], top=TRIM)
    with laid(k):
        for i in range(3):
            prof = [(3, 18.8, 0), (3, 17.8, 60), (3, 12.4, 330), (2, 8.4, 560), (1.5, 6.6, 700), (.5, 3.4, 812)]
            k.fin(i * TAU / 3 + .3, 1.7 if not k.far else 2.4, prof if not k.far else prof[::2] + prof[-1:], HULL)
            with k.at(turn=i * TAU / 3 + .3):
                if not k.far:
                    line(k, [(b + .25, 0, z) for _, b, z in prof[1:]], k.by(.16, .25, .4), HOUSE)
        if not k.far:
            # The basket.
            skin(k, [(ring(0, 0, R, n, .1), z) for R, z in ((16.5, 40), (14.6, 130), (11.4, 232), (8.4, 316))], SHELL, TRIM, TRIM, True)
        for z, R, h in ((372, 11.6, 20), (690, 9.6, 26)):
            m = k.by(24, 12, 6)
            k.lathe([(R * .45, z - 11), (R * .94, z - 1), (R, z), (R, z + h * .55), (R * .86, z + h * .62), (R * .82, z + h), (R * .3, z + h + 5)], m, [HULL, TRIM, WATER, TRIM, PLATES, HULL], flags=(1,))
            if k.far:
                continue
            for zz, q, w in ((z - .3, R + .15, TEAL), (z + h * .56, R + .2, WHITE)):
                hem(k, ring(0, 0, q, m), zz, k.by(.16, .25, .4), w)
            if k.near:
                k.hoop([(R * .9, z + h * .62), (R + 1.0, z + h * .62), (R + 1.0, z + h * .62 + .3), (R * .9, z + h * .62 + .3)], m, TRIM)
                hem(k, ring(0, 0, R + .9, m), z + h * .62 + 1.4, .06, WHITE)
        for i in range(k.by(16, 8, 3)):
            z = lerp(420, 800, i / k.by(15, 7, 2))
            if abs(z - 700) > 26:
                R = lerp(8.6, 3.0, (z - 420) / 380)
                k.lathe([(R, z), (R + .35, z + .5), (R, z + 1.0)], n, TRIM)
                lit(k, HOUSE)
        if not k.far:
            for i in range(k.by(6, 3, 0)):
                z = 440 + 38 * i
                k.lathe([(5.2, z), (5.2, z + 5)], 8, TRIM)
                lit(k, WHITE)
        k.box(-.9, .9, -.9, .9, 789, 846, TRIM)
        less(k, 0)
        aerial(k, 0, 0, 845, 53, r, 0)
        if k.far:
            k.box(-.5, .5, -.5, .5, 845, 893, TRIM)


def lantern_tower(k, p, s):
    """Five round houses one on the other, each smaller and turned a little, a garden open to the wind between every
    two; one of them is a screen from top to bottom; the last holds the lantern."""
    r, t = random.Random(s * 5 + 2), 550.0
    n = k.by(28, 14, 6)
    k.cap = t
    o = lambda R, c=(0, 0), a=0.0: turned(oval_(c, R, R * .82, n), a)
    with k.heap("body"):
        skin(k, [(o(38), -.35 * t), (o(38), 0), (o(36), 70)], [UNDER, PLATES], ROOF, TRIM, True)
        k.lathe([(15, 60), (14, 470)], n, MACHINE, top=TRIM)
    z = 78.0
    with laid(k):
        porch(k, soft(0, 0, 98, 88, 20, k.by(4, 3, 1)), r, 74, WHITE)
        for i, (h, R, wall) in enumerate(((92, 34, WATER), (88, 31, BANDS), (92, 28, WATER), (76, 25, PLATES), (52, 21.5, WATER))):
            c = (3.2 * math.cos(i * 2.2), 3.2 * math.sin(i * 2.2))
            a, b = o(R, c, i * .5), o(R * .95, c, i * .5)
            skin(k, [(a, z), (b, z + h)], wall, ROOF, TRIM, True)
            if i == 2:
                e, f = grown(a, .45), grown(b, .45)
                skin(k, [(e, z + 6), (f, z + h - 5)], TRIM, code=(SCREEN, NET), only=range(n), cell=3.0, wound=True)
            if not k.far:
                ledge_round(k, a, z, 1.2, 1.0)
                ledge_round(k, b, z + h, 1.0, .8)
                hem(k, grown(a, 1.35), z - .1, k.by(.2, .3, .5), (WHITE, AMBER, WHITE, AMBER, WHITE)[i])
                m = lerp(z, z + h, .5) // 4 * 4
                if i != 2:
                    belt(k, o(R * .975, c, i * .5), o(R * .97, c, i * .5), m, m + 4, .3)
                if k.near and wall == BANDS:
                    for j in range(1, int(h / 8)):
                        ledge_round(k, o(R * lerp(1, .95, 8 * j / h), c, i * .5), z + 8 * j, .8, .3)
                # The garden over it: columns, trees, lit from the core.
                if i < 4:
                    skin(k, [(ring(*c, 15.6, 12), z + h), (ring(*c, 15.6, 12), z + h + 9.6)], TRIM, code=(STALL, HALL + i), only=range(12))
                if k.near and i < 4:
                    for j in range(10):
                        x, y = Vector(c) + (Vector(b[int(j * n / 10)]) - Vector(c)) * .86
                        if j % 2:
                            tree(k, x, y, z + h + .3, r.uniform(5, 7.5), r)
                        else:
                            k.box(x - .3, x + .3, y - .3, y + .3, z + h, z + h + 10, TRIM)
                            less(k, 0, 1)
                    kerb(k, grown(b, .9), z + h + .3, 1.1, .2, WATER)
            z += h + 10
        z -= 10
        i = o(14, c, 2)
        cap_light(k, i, z, 13, FLOOD, step=4)
        k.lathe([(12, z + 13), (4, z + 19)], k.by(28, 14, 4), TRIM, c, top=ROOF)
        aerial(k, *c, z + 19, 48, r, 3)
        if k.far:
            return


def oval_(c, a, b, n):
    return [(c[0] + a * math.cos(TAU * i / n), c[1] + b * math.sin(TAU * i / n)) for i in range(n)]


def strata(k, p, s):
    """Long houses of glass laid across one another, each a little shorter than the one it lies on; the ends stand out
    over nothing, lit from below, gardens on what is left bare."""
    r, t = random.Random(s * 3 + 5), 320.0
    rise(k, lambda z: soft(0, 0, 106, 106, 16, k.by(3, 2, 1)), (0, 60), [PLATES], ROOF, t)
    with laid(k):
        z, i, long = 58.0, 0, 60.0
        walls = (WATER, PLATES, BANDS, WATER, SHELL, PLATES, WATER, PLATES)
        while z < 276:
            h = (36, 32, 28, 32, 28, 28, 24, 24)[i]
            w, l, off = lerp(20, 12, i / 7), long * lerp(1, .46, i / 7), (0, 6, -7, 5, -5, 4, -3, 2)[i]
            q = (-l + off, l + off, -w - off * .4, w - off * .4) if i % 2 == 0 else (-w + off * .4, w + off * .4, -l - off, l - off)
            k.box(*q, z, z + h, walls[i], ROOF)
            if k.far:
                z, i = z + h, i + 1
                continue
            o = rect(*q)
            # Under it a sheet of light; round it two sills; its ends framed.
            for e in (-1, 1):
                a = off + e * (l + w + 3) / 2 if i % 2 == 0 else -off + e * (l + w + 3) / 2
                hl = (l - w - 6) / 2
                if hl > 3 and i:
                    b = (a - hl, a + hl, q[2] + 2, q[3] - 2) if i % 2 == 0 else (q[0] + 2, q[1] - 2, a - hl, a + hl)
                    k.box(*b, z - .5, z + .05, TRIM)
                    lit(k, (WHITE, AMBER)[i % 2])
            for zz in (z + .2, z + h):
                ledge_round(k, o, zz, .7, .7)
            hem(k, grown(o, .8), z + h - .1, k.by(.12, .2, .3), WHITE)
            if k.near:
                m = z + 8 * r.randrange(1, max(2, int(h / 8) - 1))
                belt(k, o, o, m, m + 4, .25)
                for j in (0, 1, 2, 3):
                    a, b = sides(q)[j]
                    if walls[i] in (PLATES, BANDS):
                        fins(k, a, b, z, z + h, 6, .6, .2)
                    elif math.dist(a, b) < 70:
                        hall(k, tuple(Vector(a).lerp(Vector(b), .1)), tuple(Vector(a).lerp(Vector(b), .9)), z + h - 12.4, 11.6, r.randrange(8), .2)
                for e in (-1, 1):
                    u = e * (l - 11)
                    b = (off + u - 9, off + u + 9, q[2] + 2, q[3] - 2) if i % 2 == 0 else (q[0] + 2, q[1] - 2, -off + u - 9, -off + u + 9)
                    if i < 7:
                        roof(k, b, z + h + .35, r, ("garden",) if (i + e) % 3 else ("pool",), 26, False)
            z, i = z + h, i + 1
        q = (-10, 10, -15, 15)
        cap_light(k, rect(*q), z, 12, AMBER)
        roof(k, inset(q, 1), z + 12.4, r, ("plant", "pad"), 16, False)
        name_on(k, (-10, -15), (10, -15), z + 1, 9, FIRE, r, SHEET, 3) if not k.far else None
        aerial(k, 8, 13, z + 12, 30, r, 4)
        aerial(k, -8, 12, z + 12, 18, r, 2)


def arc(c, R0, R1, a0, a1, n):
    """A piece of a ring, as an outline."""
    p = [(c[0] + R1 * math.cos(lerp(a0, a1, i / n)), c[1] + R1 * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]
    return p + [(c[0] + R0 * math.cos(lerp(a1, a0, i / n)), c[1] + R0 * math.sin(lerp(a1, a0, i / n))) for i in range(n + 1)]


def cascade(k, p, s):
    """A hillside of dwellings: three crescents back to back round one stair, storeys that draw in as they go up, on
    each step a garden, trees on the balconies; the wings end at unequal heights."""
    r, t = random.Random(s * 2 + 9), 300.0
    n = k.by(6, 4, 2)
    wings = [(.2, 292, 76), (.2 + TAU / 3, 236, 72), (.2 + 2 * TAU / 3, 190, 66)]
    # (A wing: a bent bar from the stair outwards.)
    def wing(a, long, z, h):
        f = z / h
        l, w, bend = long * (1 - .52 * f ** 1.25), 12.5 - 4.0 * f, .30
        mid = [(u * l, bend * (u * l) ** 2 / long) for u in [lerp(.13, 1, j / n) for j in range(n + 1)]]
        left = [(x - w * .35 * (x / long), y + w) for x, y in mid]
        right = [(x + w * .35 * (x / long), y - w) for x, y in mid]
        return turned(right + left[::-1], a)
    rise(k, lambda z: ring(0, 0, lerp(66, 58, z / 60), 9, .3), (0, 57), [PLATES], ROOF, t)
    with laid(k):
        for q, (a, h, long) in enumerate(wings):
            m = k.by(round((h - 60) / 16), round((h - 60) / 32), 3)
            dz = (h - 60) / m
            for i in range(m):
                z = 60 + dz * i
                o = wing(a, long, z + dz * .5, h)
                skin(k, [(o, z - .05), (o, z + dz)], (PIERS, BANDS, BANDS)[(i + q) % 3], ROOF, TRIM)
                if k.far:
                    continue
                for j in range(0 if not k.near else round(dz / 8)):
                    # Balconies all round, storey by storey: a slab, its edge pale.
                    e = grown_(o, 1.5 if j % 2 else 1.9)
                    zz = z + 8 * j + (.1 if j else .25) + .16 * q
                    slab_(k, e, zz, zz + .9, CAST)
                if k.near:
                    x = wing(a, long, z + dz * 1.5, h)
                    for j in (0, 1, 2) if i < m - 1 else ():
                        # What is planted on the step this storey leaves at its end.
                        u = Vector(o[n]).lerp(Vector(o[n + 1]), (j + .5) / 3) * .97
                        tree(k, u.x, u.y, z + dz + .2, r.uniform(4, 6.5), r)
                    for j in range(2, 2 * n, 3):
                        # Beds hung over the rail.
                        if r.random() < .55:
                            u0, u1 = Vector(grown_(o, 1.7)[j]), Vector(grown_(o, 1.7)[j + 1])
                            k.bar((*u0, z + 1.0), (*u1, z + 1.0), .7, 1.1, TRIM)
                            leafy(k)
            o = wing(a, long, h, h)
            if not k.far:
                slab_(k, grown_(o, 1.4), h, h + .6, CAST)
                line(k, [(*u, h + .8) for u in [*grown_(o, 1.5), grown_(o, 1.5)[0]]], k.by(.16, .25, .3), WHITE)
        porch(k, ring(0, 0, 100, k.by(12, 9, 6), .3), r, 60)
        k.lathe([(13, 59), (12, 296)], k.by(12, 8, 5), [WATER], top=ROOF)
        if not k.far:
            for z in range(80, 290, k.by(24, 48, 999)):
                k.lathe([(12.9, z), (12.9, z + .7)], k.by(12, 8, 6), TRIM)
                lit(k, WHITE)
        if k.near:
            for i in range(10):
                a = i * TAU / 10
                pool(k, (84 * math.cos(a) - 7, 84 * math.cos(a) + 7, 84 * math.sin(a) - 4, 84 * math.sin(a) + 4), 60, r) if i % 3 == 0 else bed(k, (84 * math.cos(a) - 6, 84 * math.cos(a) + 6, 84 * math.sin(a) - 3, 84 * math.sin(a) + 3), 60, r, .6, 3, (3.4, 4.6))


def grown_(o, d):
    """Any outline moved outward, corner by corner (it may be hollow)."""
    n, out = len(o), []
    for i in range(n):
        a, b, c = Vector(o[i - 1]), Vector(o[i]), Vector(o[(i + 1) % n])
        u, v = (b - a).normalized(), (c - b).normalized()
        m = Vector((u.y + v.y, -u.x - v.x))
        m = m / max(m.length_squared / 2, .5)
        out.append((b.x + m.x * d, b.y + m.y * d))
    return out


def slab_(k, o, z0, z1, mat):
    """A thin slab of any outline."""
    n = len(o)
    v = [(*q, z0) for q in o] + [(*q, z1) for q in o]
    k.put(v, [((i, (i + 1) % n, n + (i + 1) % n, n + i), mat, 0, None) for i in range(n)] + [(tuple(range(n, 2 * n)), mat, 0, None), (tuple(reversed(range(n))), mat, 0, None)])


# ---- The square ----

def someone(k, x, y, z, turn, r):
    """Someone, for the scale: legs, a coat, arms, a head; a bag or not."""
    h = r.uniform(1.56, 1.86)
    if not k.near:
        with k.at(x, y, z, turn):
            return stand(k, -.16, .16, -.22, .22, 0, h, HULL)
    a, b = r.choice((HULL, CAST, TRIM, HULL, CAST)), r.choice((TRIM, CAST, TRIM))
    with one(k), k.at(x, y, z, turn):
        s = r.uniform(.05, .20)
        for e, f in ((-1, 1), (1, -1)):
            k.loft([(square(f * s, e * .09, .11, .09), 0), (square(0, e * .085, .17, .15), h * .48)], b)
            less(k, -1, -2)
        o = lambda c, d: oval_((0, 0), c, d, 6)
        k.loft([(o(.13, .19), h * .43), (o(.115, .165), h * .62), (o(.12, .205), h * .79), (o(.10, .15), h * .835), (o(.045, .05), h * .87)], a, flags=(1,))
        less(k, -1, -2)
        for e in (-1, 1):
            rod(k, [(0, e * .185, h * .815), (e * s * .4, e * .245, h * .64), (e * s * .9, e * .235, h * .47)], .055, a, 3)
        k.lathe([(0, h * .845), (.062, h * .865), (.088, h * .915), (.070, h * .965), (0, h * .995)], 6, [HULL, HULL, b if r.random() < .8 else HULL], flags=(1,))
        if r.random() < .3:
            k.box(-.10, .16, .27, .39, h * .34, h * .50, b)


def shade_tree(k, x, y, z, h, r):
    """A tree one walks under: its crown round to the eye, limbs that part under it."""
    if not k.near:
        return tree(k, x, y, z, h, r)
    w = h * r.uniform(.30, .36)
    a = r.uniform(0, TAU)
    with one(k):
        blobs = ((0, 0, .70, 1.0), (.62, .15, .60, .70), (-.45, .52, .62, .66))[:3 if h > 6.6 else 2]
        for i, (u, v, c, s) in enumerate(blobs):
            cx, cy = x + w * (u * math.cos(a) - v * math.sin(a)), y + w * (u * math.sin(a) + v * math.cos(a))
            R, m = w * s * r.uniform(.92, 1.08), z + h * c
            rod(k, [(x, y, z - .1), (x, y, z + h * .30), (cx, cy, m)] if i == 0 else [(x, y, z + h * .28), (cx, cy, m)], .11 if i == 0 else .06, TRIM, 4 if i == 0 else 3)
            k.lathe([(0, m - R * .52), (R * .68, m - R * .40), (R * .98, m - R * .05), (R * .92, m + R * .30), (R * .55, m + R * .64), (0, m + R * .80)], 9, TRIM, (cx, cy), turn=r.uniform(0, 1))
            leafy(k)


def grove(k, q, z, r, trees, tall=(5.5, 8.5)):
    """A long bed in the square: a kerb of stone low enough to sit on, a hedge, trees in a row."""
    stand(k, *q, z, z + .46, CAST, TRIM)
    i = inset(q, .42)
    stand(k, *i, z + .40, z + .86, TRIM)
    leafy(k)
    long = q[1] - q[0] > q[3] - q[2]
    for j in range(trees):
        f = (j + .5) / trees
        x, y = (lerp(q[0], q[1], f), (q[2] + q[3]) / 2) if long else ((q[0] + q[1]) / 2, lerp(q[2], q[3], f))
        shade_tree(k, x + r.uniform(-.4, .4), y + r.uniform(-.4, .4), z + .4, r.uniform(*tall), r)


def bench(k, x, y, z, turn, l=3.2, light=True):
    with one(k), k.at(x, y, z, turn):
        k.box(-l / 2, l / 2, -.26, .26, .34, .46, CAST)
        for e in (-l / 2 + .4, l / 2 - .4):
            k.box(e - .09, e + .09, -.18, .18, 0, .35, TRIM)
            less(k, 0, 1)
        if light:
            tube(k, (-l / 2 + .1, .20, .31), (l / 2 - .1, .20, .31), .02, WHITE)


def table(k, x, y, z, r, shade=True):
    """A table, its chairs, a parasol over it."""
    with one(k):
        k.lathe([(.05, z), (.05, z + .71), (.48, z + .72), (.48, z + .76)], 6, [TRIM, TRIM, HULL], (x, y))
        less(k, -2)
        a0 = r.uniform(0, TAU)
        for i in range(3):
            a = a0 + i * TAU / 3
            with k.at(x + .85 * math.cos(a), y + .85 * math.sin(a), z, a):
                k.box(-.2, .2, -.2, .2, .42, .46, HULL)
                k.box(.17, .21, -.2, .2, .45, .85, HULL)
                less(k, 0)
                rod(k, [(-.16, 0, 0), (.0, 0, .43), (.18, 0, 0)], .03, TRIM, 3)
        if shade:
            rod(k, [(x, y, z + .75), (x, y, z + 2.7)], .03, TRIM, 3)
            k.lathe([(1.5, z + 2.25), (1.5, z + 2.30), (0, z + 2.75)], 8, HULL, (x, y), flags=(0,))


def totem(k, x, y, z, turn, which=0, h=2.7):
    """A board that tells the way: a picture on both faces, metal round it."""
    with k.at(x, y, z, turn):
        stand(k, -.62, .62, -.12, .12, 0, h, TRIM)
        for e in (0, PI):
            with k.at(turn=e):
                sheet(k, (-.52, -.135, .75), (1.04, 0, 0), (0, 0, h - .95), SCREEN, which % 8, (2.4, 4.2))


def rails(k, h, e, gates):
    """Glass between posts and under a rail, an opening on each side and never in the middle; a line of light at its
    foot, two lit posts at each opening."""
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            y, up = -e + .5, h + .015 * q
            for a, b in ((-e + .3, at - 7), (at + 7, e - .3)):
                stand(k, a, b, y - .16, y + .16, h, up + .14, CAST)
                k.box(a, b, y - .02, y + .02, up + .13, up + 1.12, WATER)
                k.box(a, b, y - .05, y + .05, up + 1.12, up + 1.19, TRIM)
                tube(k, (a, y + .19, up + .06), (b, y + .19, up + .06), .035, WHITE)
                n = max(2, round((b - a) / 5.0))
                for i in range(n + 1 if k.near else 0):
                    x = lerp(a + .05, b - .05, i / n)
                    k.box(x - .035, x + .035, y - .055, y + .055, up + .12, up + 1.13, TRIM)
                    less(k, 0, 1)
            for x in (at - 7, at + 7):
                stand(k, x - .3, x + .3, y - .3, y + .3, h, h + 2.6, TRIM)
                for f in (-.32, .32):
                    tube(k, (x + f, y, h + .3), (x + f, y, h + 2.4), .04, WHITE)


def pavilion(k, h, r):
    """A house of glass in a corner of the square: shops at its foot, a hall behind panes two storeys high, a thin white
    roof that hovers on posts; a bar on it among trees."""
    c, w, d = (-34, 29), 28.0, 38.0
    n = k.by(5, 2, 1)
    o = soft(*c, w, d, 7.0, n)
    skin(k, [(o, h - .1), (o, h + 8.4)], TRIM, code=(STALL, HALL + 2), only=range(len(o)), wound=True)
    # Its sills, its posts, the roof that goes far out.
    if k.far:
        return skin(k, [(grown(o, 3), h + 8.4), (grown(o, 3), h + 9.4)], HULL, ROOF)
    skin(k, [(grown(o, 1.2), h + 8.3), (grown(o, 4.4), h + 8.9), (grown(o, 4.6), h + 9.15), (grown(o, 4.4), h + 9.4)], HULL, ROOF, HULL)
    hem(k, grown(o, 4.66), h + 9.15, k.by(.05, .10, .2), WHITE)
    ledge_round(k, o, h + 4.25, .22, .28)
    ledge_round(k, o, h + .12, .15, .26, CAST)
    if k.near:
        m = len(o)
        for i in range(m):
            a, b = o[i], o[(i + 1) % m]
            l = math.dist(a, b)
            for j in range(max(1, round(l / 3.2))):
                f = j / max(1, round(l / 3.2))
                x, y = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
                k.box(x - .07, x + .07, y - .07, y + .07, h, h + 8.4, TRIM)
                less(k, 0, 1)
        g = soft(*c, w + 6, d + 6, 9, 3)
        for i, (x, y) in enumerate(g):
            if i % 2 == 0:
                k.lathe([(.16, h), (.16, h + 8.8)], 8, HULL, (x, y))
                less(k, -1, -2)
        # What is sold on the side of the walk: names over the doors, awnings of cloth.
        with k.wall((c[0] + w / 2, c[1] - d / 2 + 7), (c[0] + w / 2, c[1] + d / 2 - 7)):
            for i in range(4):
                u = 6 * i + .3
                sheet(k, (u, h + .28, .16), (5.4, 0, 0), (0, 3.7, 0), STALL, (1, 4, 2, 6)[i], (5.4, 3.7))
                k.box(u - .3, u, h, h + 4.1, 0, .35, TRIM)
                less(k, 0)
                board(k, (u + .5, h + 4.55, .62), (4.4, 0, 0), (0, .95, 0), (LETTERS, SHEET)[i % 2], (PALE, BLUE, GOLD, PINK)[i], (5, 1), .1)
                k.box(u + .1, u + 5.2, h + 3.98, h + 4.08, .1, 1.7, HULL)
        with k.wall((c[0] - w / 2 + 7, c[1] - d / 2), (c[0] + w / 2 - 7, c[1] - d / 2)):
            for i in range(2):
                u = 7.2 * i + .3
                sheet(k, (u, h + .28, .16), (6.4, 0, 0), (0, 3.7, 0), STALL, (5, 0)[i], (6.4, 3.7))
                board(k, (u + .8, h + 4.55, .62), (4.8, 0, 0), (0, 1.0, 0), LETTERS, (PALE, FIRE)[i], (5, 1), .1)
                k.box(u + .1, u + 6.2, h + 3.98, h + 4.08, .1, 1.7, HULL)
    # On its roof.
    t = h + 9.4
    k.lathe([(6, t - .05), (6, t + 4.2), (8.2, t + 4.3), (8.2, t + 4.7)], k.by(20, 10, 6), [WATER, HULL, HULL], (c[0], c[1] + 4), top=ROOF)
    hem(k, ring(c[0], c[1] + 4, 8.25, k.by(20, 10, 6)), t + 4.5, k.by(.05, .1, .2), AMBER)
    kerb(k, grown(o, 3.2), t, 1.1, .12, WATER)
    if k.near:
        for i in range(4):
            a = i * TAU / 4 + .5
            x, y = c[0] + 13 * math.cos(a), c[1] + 17 * math.sin(a)
            bed(k, (x - 1.6, x + 1.6, y - 1.0, y + 1.0), t, r, .5, 1, (3.5, 5))


def globe(k, h, r):
    """A ball of lights over a round basin, held by three thin legs; steps to sit on round it."""
    x, y = 26, 28
    n = k.by(24, 14, 7)
    if not k.far:
        for i, (a, b, z) in enumerate(((13.4, 11.9, .42), (11.95, 10.5, .84))):
            k.hoop([(b, h - .02), (a, h - .02), (a, h + z), (b, h + z)], n, [TRIM, CAST, CAST, CAST], (x, y), a=(-.35, TAU - 1.1))
        if k.near:
            for i, (R, z) in enumerate(((13.42, .30), (11.97, .72))):
                line(k, [(x + R * math.cos(-.35 + (TAU - .75) * j / 26), y + R * math.sin(-.35 + (TAU - .75) * j / 26), h + z) for j in range(27)], .025, WHITE)
        k.hoop([(8.8, h - .02), (9.6, h - .02), (9.6, h + .40), (8.8, h + .40)], n, TRIM, (x, y))
    # The water, lit from under.
    o = ring(x, y, 8.9, n)
    raw(k, [(*q, h + .24) for q in o], [(tuple(range(n)), ENGINE, 1, coded(TUBE * 17 + POOL, o))])
    ball(k, x, y, h + 10.5, 5.6, 0)
    if not k.near:
        return
    for i in range(3):
        a = i * TAU / 3 + .5
        k.bar((x + 7.6 * math.cos(a), y + 7.6 * math.sin(a), h), (x + 2.2 * math.cos(a + 1.1), y + 2.2 * math.sin(a + 1.1), h + 6.2), .22, .30, HULL)
    k.hoop([(5.75, h + 10.3), (6.05, h + 10.3), (6.05, h + 10.7), (5.75, h + 10.7)], n, TRIM, (x, y))


def stage(k, h, r):
    """A screen as wide as a house at the back of the square, on its legs; rows of steps before it."""
    with k.wall((42, -45), (12, -45)):
        board(k, (0, h + 3.4, .5), (30, 0, 0), (0, 13.5, 0), SCREEN, 0, (7, 3.2), .6)
        if k.far:
            return
        for a, b, c, d in ((-.5, 30.5, h + 2.85, h + 3.35), (-.5, 30.5, h + 16.95, h + 17.45), (-.5, -.05, h + 3.35, h + 16.95), (30.05, 30.5, h + 3.35, h + 16.95)):
            k.box(a, b, c, d, -.2, .75, TRIM)
        for u in (2, 10.6, 19.4, 28):
            k.box(u - .35, u + .35, h, h + 17, -1.4, -.2, TRIM)
            if k.near:
                k.bar((u, h, -3.4), (u, h + 12, -1.0), .3, .3, TRIM)
        k.box(0, 30, h, h + .9, .4, 4.2, CAST)
        tube(k, (0, h + .8, 4.25), (30, h + .8, 4.25), k.by(.04, .1, .2), HOUSE)
        # (A second picture for those who walk behind it.)
    with k.wall((12, -46.8), (42, -46.8)):
        board(k, (3, h + 5, 0), (24, 0, 0), (0, 10, 0), SCREEN, NET + 1, (8, 3.3), .2)
    for i in range(3):
        y = -33.5 + 3.2 * i
        k.box(13 - 1.5 * i, 41 + 1.5 * i, y, y + 1.1, h - .02, h + .45, CAST)
        if k.near:
            tube(k, (13 - 1.5 * i, y - .03, h + .34), (41 + 1.5 * i, y - .03, h + .34), .025, WHITE)


def kiosk(k, x, y, h, turn, r, what, which, name):
    """A stall of its own: rounded, lit on three sides, a lid, a name on top."""
    with k.at(x, y, 0, turn):
        o = soft(0, 0, 5.2, 3.2, 1.0, k.by(3, 1, 1))
        skin(k, [(o, h - .02), (o, h + 1.0)], HULL, TRIM)
        less(k, -2)
        skin(k, [(grown(o, -.12), h + .95), (grown(o, -.12), h + 2.75)], TRIM, code=(STALL, what), only=range(len(o)), wound=True)
        skin(k, [(grown(o, .75), h + 2.72), (grown(o, .85), h + 2.95), (grown(o, .5), h + 3.12)], HULL, TRIM, HULL)
        if k.near:
            k.box(-2.6, 2.6, -1.98, -1.55, h + 1.0, h + 1.06, CAST)
            hem(k, grown(o, .88), h + 2.93, .025, WHITE)
        board(k, (-1.9, -.6, h + 3.3), (3.8, 0, 0), (0, 0, .9), name[0], name[1], (5, 1), .12, True)


def lift_house(k, h, r):
    """The way down: moving stairs under a barrel of glass, two lifts in round shafts beside it."""
    with k.at(-35, -34, 0, PI / 2):
        n = k.by(12, 6, 3)
        k.barrel(-8, 8, 7.6, h - .02, h + 1.4, 3.4, CAST, WATER, WATER, n)
        if not k.far:
            for i in range(k.by(7, 3, 0)):
                x = -8 + 16 * i / k.by(6, 2, 1)
                a = [(x, 3.86 * math.cos(PI * q / 8), h + 1.4 + 3.5 * math.sin(PI * q / 8)) for q in range(9)]
                k.pipe([(x, 3.86, h)] + a + [(x, -3.86, h)], .09, 3, TRIM)
                less(k, -1, -2)
                if k.near and i in (0, 6):
                    line(k, [(q[0] + (.12 if i else -.12), q[1], q[2]) for q in a], .04, BLUE)
            for e in ((-8, 3.4, -3.4), (8, -3.4, 3.4)):
                with k.wall((e[0], e[1]), (e[0], e[2])):
                    sheet(k, (.2, h + .02, .1), (6.4, 0, 0), (0, 3.4, 0), STALL, HALL + 6, (6.4, 3.4))
                    board(k, (.9, h + 5.2, .15), (5, 0, 0), (0, 1.0, 0), SHEET, BLUE, (5, 1), .15, True)
    for x, y in ((-25.6, -30), (-25.6, -38)):
        k.lathe([(1.7, h - .02), (1.7, h + 6.4), (2.0, h + 6.5), (2.0, h + 6.9)], k.by(16, 8, 4), [WATER, TRIM, HULL], (x, y))
        if not k.far:
            hem(k, ring(x, y, 1.78, k.by(16, 8, 4)), h + 3.0, .05, WHITE)
            hem(k, ring(x, y, 1.78, k.by(16, 8, 4)), h + .3, .05, WHITE)


def flank(k, q, z, r, hue):
    """The walls of a great plinth, over the streets."""
    hem(k, grown(rect(*q), .3), z - .5, k.by(.14, .22, .3), hue)
    for i, (a, b) in enumerate(sides(q)):
        l = math.dist(a, b)
        with k.wall(a, b):
            n = k.by(8, 4, 1)
            for j in range(n + 1):
                u = min(max(l * j / n, .6), l - .6)
                k.box(u - .8, u + .8, 2, z - 1.2, -SUNK, 1.1, CAST)
                less(k, 0)
            for j in range(n):
                u0, u1, e = l * j / n + 1, l * (j + 1) / n - 1, (i * 3 + j) % 5
                if e in (0, 3):
                    sheet(k, (u0, z - 11, .14), (u1 - u0, 0, 0), (0, 8, 0), STALL, HALL + j, (u1 - u0, 8))
                    k.box(u0 - .1, u1 + .1, z - 11.5, z - 11.1, -SUNK, 1.8, TRIM)
                    less(k, 0)
                elif e == 1:
                    panel(k, u0, u1, z - 40, z - 20, 1.6, WATER, ROOF)
                elif e == 2:
                    sheet(k, (u0, z - 34, .2), (u1 - u0, 0, 0), (0, 24, 0), SCREEN, j % 12, ((u1 - u0) / 3, 8))
                else:
                    panel(k, u0, u1, z - 24, z - 8, .6, MACHINE)


def square_afar(k, p, s):
    """The square: pale stone level with the deck, two broad walks free across it. In one corner a house of glass under a
    thin roof, in the next a ball of lights over water, a grove; across the walk a great screen, kiosks, the way down;
    glass all round it, over the void."""
    h, r, e = 90.0, random.Random(s + 3), 52.0
    with k.heap("body"):
        o = rect(-50, 50, -50, 50)
        k.loft([(o, -31.5), (o, 0), (o, h - 4)], [UNDER, PLATES], ROOF, TRIM)
        k.loft([(rect(-49.9, 49.9, -49.9, 49.9), h - 4.4), (rect(-51.2, 51.2, -51.2, 51.2), h - 1.6), (rect(-e, e, -e, e), h - 1.2), (rect(-e, e, -e, e), h)], [TRIM, TRIM, CAST], DECK, TRIM)
    gates = (-9.6, -4.0, 9.6, 12.0)
    # The paving: bands along the walks, a net of pale lines, rounds about the basin, long threads of light let in flush.
    walks = [(rect(-51, 51, -15.0, -14.4), TRIM), (rect(-51, 51, -.2, .4), TRIM), (rect(-17.0, -16.4, -51, 51), TRIM), (rect(-2.8, -2.2, -51, 51), TRIM)]
    rounds = [(ring(26, 28, 19.0, 48), HULL), (ring(26, 28, 18.2, 48), DECK), (ring(26, 28, 15.6, 48), HULL), (ring(26, 28, 15.2, 48), DECK)]
    grid = [(rect(-51, 51, y, y + .3), HULL) for y in (-44, -36, -22, 10, 46)] + [(rect(x, x + .3, -51, 51), HULL) for x in (-44, -20, 8, 44)]
    threads = [(rect(-51, 51, -7.47, -7.41), LAMP), (rect(-9.63, -9.57, -51, 51), LAMP)]
    k.inlay(h, DECK, k.by(grid + rounds + walks + threads, rounds[:2] + walks + threads[:1], []))
    with laid(k):
        if not k.far:
            flank(k, (-50, 50, -50, 50), h - 4, r, ICE)
        for q, at in enumerate(gates if not k.far else ()):
            # A step out over the canyon at each opening of the rail.
            with k.at(turn=q * PI / 2):
                o = [(at - 6, -e + .5), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 6, -e + .5)]
                k.loft([([(lerp(at, x, .8), lerp(-e + .5, y, .4)) for x, y in o], h - 2.3), (o, h - .6), (o, h)], TRIM, DECK, TRIM)
        pavilion(k, h, r)
        globe(k, h, r)
        stage(k, h, r)
        lift_house(k, h, r)
        if k.far:
            return
        rails(k, h, e, gates)
        for i, (x, y, t) in enumerate(((4, -23, PI), (11.5, -21.5, PI), (47, -24, PI / 2), (-23, -21, PI))):
            kiosk(k, x, y, h, t, r, (1, 4, 6, 3)[i], 0, ((LETTERS, PINK), (SHEET, BLUE), (LETTERS, GOLD), (LETTERS, PALE))[i])
        # The grove: long beds with a seat along them, trees in rows.
        for q, n in (((3.5, 6.5, 8, 44), 5), ((45.6, 48.2, 8, 46), 4), ((12, 42, 47.4, 49.8), 4), ((-48.5, -45.5, -46, -24), 3), ((4.5, 8.5, -48, -30), 3), ((-21.5, -19.5, -48, -42), 1)):
            grove(k, q, h, r, n)
            if k.near:
                w, long = q[1] - q[0], q[3] - q[2] > q[1] - q[0]
                for t in (0, 1):
                    a, b = ((q[t] + (.02 if t else -.02), q[2]), (q[t] + (.02 if t else -.02), q[3])) if long else ((q[0], q[2 + t]), (q[1], q[2 + t]))
                    tube(k, (*a, h + .12), (*b, h + .12), .025, WHITE)
        for i in range(k.by(8, 0, 0)):
            a = i * TAU / 8 + .2
            if abs(a - TAU) > .7 and a > .5:
                x, y = 26 + 16.9 * math.cos(a), 28 + 16.9 * math.sin(a)
                if y < 45 and x < 44 and x > 8:
                    shade_tree(k, x, y, h, r.uniform(5.5, 6.5), r)
                    k.hoop([(.45, h - .02), (.75, h - .02), (.75, h + .03), (.45, h + .03)], 6, TRIM, (x, y))
        if k.near:
            fittings(k, h, r)


def fittings(k, h, r):
    """What stands about: tables under parasols, benches, boards, bollards with a light in them, bins; people."""
    for i, (x, y) in enumerate(((-15.9, 14), (-16.1, 19.5), (-15.8, 25), (-16.0, 30.5), (-37, 5.2), (-29, 5.3), (5.2, -19.4), (12, -18.4), (-24.5, -18.2))):
        table(k, x, y, h, r, i < 6)
    for x, y, t in ((4, 4.2, 0), (12, 4.2, 0), (32, 4.2, 0), (40, 4.2, 0), (1.0, 14, PI / 2), (1.0, 30, PI / 2), (1.0, 42, PI / 2), (-1.2, -26, -PI / 2), (-1.2, -40, -PI / 2), (-18.4, -26, PI / 2), (-18.4, -40, PI / 2), (24, -18, PI), (34, -18, PI)):
        bench(k, x, y, h, t)
    for i, (x, y, t) in enumerate(((-1.4, 4.5, .6), (-18.2, 3.6, -.5), (-1.6, -17.6, 2.4), (-18.2, -17.4, -2.5), (44, 3.4, .2), (-45, -17.2, 3.0))):
        totem(k, x, y, h, t, i * 3)
    for i in range(6):
        for x, y in ((-1.8, 5 + 7.4 * i), (-17.4, -20 - 5 * i)):
            if -50 < y < 50:
                stand(k, x - .07, x + .07, y - .07, y + .07, h, h + .78, TRIM)
                k.box(x - .075, x + .075, y - .075, y + .075, h + .78, h + .86, TRIM)
                lit(k, WHITE)
    for x, y in ((2.2, 5.2), (22, 4.4), (-19.2, 5.4), (-2.0, -21), (28.8, -17.8)):
        k.lathe([(.24, h), (.27, h + .85), (.18, h + .95)], 8, [HULL, TRIM], (x, y))
    crowd = [(r.uniform(-15, -4), r.uniform(4, 48)) for _ in range(4)] + [(r.uniform(-40, 40), r.uniform(-13.5, -1)) for _ in range(6)] + [(r.uniform(-15.5, -3.5), r.uniform(-44, -17)) for _ in range(2)]
    crowd += [(26 + 14.6 * math.cos(a), 28 + 14.6 * math.sin(a)) for a in (.3, 1.4, 2.0, 2.15, 3.3, 4.25)] + [(r.uniform(12, 40), r.uniform(-24.5, -20)) for _ in range(3)] + [(4.3, -20.6), (11, -19.2), (12.2, -19.3), (-23.5, -18.9), (-34, -22.8), (-24, -33.5)]
    crowd = [q for q in crowd if math.hypot(*q) > 3.5]
    for x, y in crowd:
        a = r.uniform(0, TAU)
        someone(k, x, y, h, a, r)
        if r.random() < .3:
            someone(k, x + .75 * math.cos(a + 1.57), y + .75 * math.sin(a + 1.57), h, a + r.uniform(-.2, .2), r)


# ---- Small things ----

def speeder(k, p, s):
    """A flying car: a smooth drop of paint and glass, four fans in rings, a line of light ahead and one behind."""
    if k.far:
        with k.heap("body"):
            k.loft([(rect(-3.3, 3.3, -1.1, 1.1), .2), (rect(-2.4, 1.6, -.8, .8), 1.7)], HULL, HULL, HULL)
        return
    n = k.by(3, 1, 1)
    with k.heap("body"):
        k.loft([(soft(.1, 0, 5.6, 1.7, .7, n), .22), (soft(0, 0, 6.5, 2.0, .9, n), .62), (soft(-.1, 0, 5.8, 1.9, .85, n), 1.0), (soft(-.3, 0, 3.2, 1.45, .65, n), 1.62), (soft(-.4, 0, 2.0, 1.0, .45, n), 1.76)], [TRIM, HULL, WATER, WATER], HULL, TRIM, (1,) if k.near else (0,))
    with laid(k):
        k.box(3.0, 3.24, -.62, .62, .56, .66, LAMP)
        k.box(-3.27, -3.05, -.7, .7, .64, .74, TRIM)
        lit(k, RED)
        for x in (-2.1, 1.95):
            for y in (-1.28, 1.28):
                if k.near:
                    k.hoop([(.34, .48), (.52, .48), (.52, .72), (.34, .72)], 9, [TRIM, HULL, TRIM, MACHINE], (x, y))
                    k.box(x - .36, x + .36, y - .05, y + .05, .56, .62, MACHINE)
                    k.box(x - .05, x + .05, y - .36, y + .36, .57, .63, MACHINE)
                else:
                    k.box(x - .5, x + .5, y - .5, y + .5, .5, .7, HULL)
        if k.near:
            for y in (-1.04, 1.0):
                tube(k, (-2.4, y, .42), (2.4, y, .42), .025, ICE)
            k.box(-3.1, -2.5, -.85, .85, 1.0, 1.07, HULL)
            # Its frames, handles, the struts of its fans, a keel, a fin.
            k.box(-.42, -.36, -.68, .68, 1.10, 1.72, HULL)
            for y in (-1.02, .98):
                for x in (-.85, .5):
                    k.box(x, x + .03, y, y + .04, .6, .9, TRIM)
                k.box(-.65, -.45, y - .03, y + .07, .82, .86, TRIM)
            for x in (-2.1, 1.95):
                k.box(x - .06, x + .06, -1.0, 1.0, .50, .56, TRIM)
            k.box(-1.6, 1.6, -.3, .3, .10, .26, TRIM)
            k.box(-3.05, -2.55, -.03, .03, 1.05, 1.45, HULL)
            k.box(3.1, 3.27, -.34, .34, .72, .80, MACHINE)


def barge(k, p, s):
    """What brings the goods: a deck of boxes in rows, a glass cabin ahead, thrusters on stub wings."""
    if k.far:
        with k.heap("body"):
            k.box(-21, 21, -4, 4, 1.5, 8, HULL)
        return
    with k.heap("body"):
        k.box(-21, 16, -3.9, 3.9, 1.6, 2.4, TRIM)
        k.loft([(soft(18, 0, 6.4, 6.6, 1.6, 2), 1.2), (soft(18.2, 0, 7.4, 7.4, 2.0, 2), 3.0), (soft(17.6, 0, 6, 6.4, 1.8, 2), 5.6), (soft(17.0, 0, 4, 5, 1.4, 2), 6.6)], [HULL, HULL, WATER, HULL], HULL, TRIM, (1,) if k.near else (0,))
    with laid(k):
        r = random.Random(5)
        for i in range(5):
            for y in (-3.8, .1):
                k.box(-20.6 + 7.0 * i, -14.0 + 7.0 * i, y, y + 3.7, 2.4, r.choice((5.0, 7.6)), r.choice((HULL, HULL, TRIM, MACHINE)))
        k.box(-22, -20.8, -3.0, 3.0, 1.8, 2.6, TRIM)
        lit(k, RED)
        for x in (-17, 8):
            for y in (-6.4, 4.4):
                k.box(x - 2.4, x + 2.4, y, y + 2.0, 1.2, 3.2, HULL)
                k.box(x - .6, x + .6, *((y + 1.9, -3.8) if y < 0 else (3.8, y + .1)), 1.8, 2.4, TRIM)
                if k.near:
                    k.box(x - 2.1, x + 2.1, y + .2, y + 1.8, 1.0, 1.25, TRIM)
                    lit(k, ICE)
        if k.near:
            for y in (-4.05, 3.85):
                tube(k, (-20, y + .1, 1.5), (14, y + .1, 1.5), .06, WHITE)
            for i in range(6):
                for y in (-4.05, 3.85):
                    k.box(-21.05 + 7 * i, -20.7 + 7 * i, y, y + .2, 2.3, 7.9, TRIM)
                k.box(-21.05 + 7 * i, -20.7 + 7 * i, -4.05, 4.05, 7.8, 8.0, TRIM)


def mast(k, p, s):
    """A street lamp: a thin blade of metal, bent over the walk at its head, light along the bend."""
    with k.heap("body"):
        k.loft([(square(0, 0, .34, .16), 0), (square(0, 0, .22, .12), 13.2)], TRIM, TRIM, TRIM)
    with laid(k):
        if k.far:
            return k.box(-.5, .5, -.08, .08, 13.1, 13.4, LAMP)
        k.box(-.58, .58, -.12, .12, 13.15, 13.38, TRIM)
        k.box(-.56, .56, -.10, .10, 13.06, 13.16, LAMP)
        tube(k, (0, -.10, 1.2), (0, -.10, 11.6), .025, WHITE)
        if k.near:
            k.loft([(square(0, 0, .56, .40), 0), (square(0, 0, .44, .28), .55)], CAST)
            k.box(-.50, .50, -.09, .09, 9.4, 9.55, HULL)
            for e in (-1, 1):
                k.box(e * .34 - .16, e * .34 + .16, -.05, .05, 6.4, 9.3, HULL)
                sheet(k, (e * .34 - .14, -.06, 6.5), (.28, 0, 0), (0, 0, 2.7), SHEET, (BLUE if e < 0 else PINK) + 8, (1, 7))
            k.box(-.18, .18, -.16, .16, 11.9, 12.3, MACHINE)
            k.box(-.2, .2, -.12, .12, 3.1, 3.6, HULL)


def bridge(k, p, s):
    """From wall to wall: a way behind glass in a frame of crosses, lit from end to end."""
    if k.far:
        with k.heap("body"):
            k.box(-19.97, 19.97, -2.4, 2.4, 1.5, 6.4, BANDS, ROOF)
        return
    with k.heap("body"):
        k.box(-19.97, 19.97, -2.4, 2.4, 1.4, 2.2, TRIM, TRIM)
        k.box(-19.97, 19.97, -2.3, 2.3, 2.1, 6.3, WATER, ROOF)
    with laid(k):
        k.box(-19.97, 19.97, -2.75, 2.75, 6.2, 6.6, TRIM, ROOF)
        for y in (-2.85, 2.85):
            tube(k, (-19.97, y, 6.3), (19.97, y, 6.3), k.by(.06, .1, .1), WHITE)
            tube(k, (-19.97, y * .9, 1.35), (19.97, y * .9, 1.35), k.by(.08, .12, .1), HOUSE)
            m = k.by(10, 4, 0)
            for i in range(m):
                a, b = lerp(-19.8, 19.8, i / m), lerp(-19.8, 19.8, (i + 1) / m)
                k.bar((a, y * .93, 1.8 if i % 2 else 6.3), (b, y * .93, 6.3 if i % 2 else 1.8), .22, .22, TRIM)
        if k.near:
            for y in (-2.38, 2.38):
                with k.wall((-19.9 if y < 0 else 19.9, y), (19.9 if y < 0 else -19.9, y)):
                    sheet(k, (.2, 2.3, .06), (39.4, 0, 0), (0, 3.8, 0), STALL, HALL + 4, (39.4, 3.8))
            for i in range(3):
                x = -13 + 13 * i
                stand(k, x - 1.5, x + 1.5, -1.2, 1.2, 6.6, 7.9, MACHINE, TRIM)
            k.pipe([(-19.97, 0, 1.0), (19.97, 0, 1.0)], .3, 6, TRIM)
            less(k, -1, -2)


def rail(k, p, s):
    """Four metres and four of glass under a rail, a line of light at its foot."""
    if k.far:
        with k.heap("body"):
            k.box(-4, 4, -.05, .05, 0, 1.1, TRIM)
        return
    with k.heap("body"):
        k.box(-4, 4, -.14, .14, 0, .14, CAST)
    with laid(k):
        k.box(-4, 4, -.018, .018, .13, 1.12, WATER)
        k.box(-4, 4, -.05, .05, 1.12, 1.19, TRIM)
        tube(k, (-4, .165, .07), (4, .165, .07), .025, WHITE)
        for i in range(k.by(5, 3, 0)):
            x = lerp(-3.95, 3.95, i / k.by(4, 2, 1))
            k.box(x - .035, x + .035, -.055, .055, .1, 1.13, TRIM)
            if k.near:
                k.box(x - .07, x + .07, -.10, .10, .13, .20, TRIM)


def statue(k, p, s):
    """A ribbon of polished steel that climbs round nothing, on a round seat with a light under it."""
    m = k.by(44, 14, 4)
    if k.far:
        with k.heap("body"):
            k.box(-.7, .7, -.7, .7, 0, 15, TRIM)
        return
    with k.heap("body"):
        k.lathe([(2.3, 0), (2.4, .42), (2.3, .5)], k.by(24, 10, 6), CAST, top=CAST)
    with laid(k):
        hem(k, ring(0, 0, 2.38, k.by(24, 10, 6)), .16, .03, WHITE)
        for q in range(2):
            v, f = [], []
            for i in range(m + 1):
                e = i / m
                a, R, z = q * PI + e * TAU * 1.25, 1.35 * math.sin(PI * (.12 + .86 * e)) ** .8, .45 + 15.0 * e
                w, u = .75 * (1 - .75 * e), a + PI / 2 + .6 * math.sin(e * 5)
                c, d = math.cos(a) * R, math.sin(a) * R
                n = (math.cos(u) * w / 2, math.sin(u) * w / 2)
                b = (math.cos(a) * .05, math.sin(a) * .05)
                v += [(c - n[0] - b[0], d - n[1] - b[1], z), (c + n[0] - b[0], d + n[1] - b[1], z), (c + n[0] + b[0], d + n[1] + b[1], z), (c - n[0] + b[0], d - n[1] + b[1], z)]
            for i in range(m):
                for j in range(4):
                    c = (4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j)
                    y = [v[t][2] for t in c]
                    f.append((c, TRIM, 1, [(.75 * (t in (1, 2)), y[t]) for t in range(4)]))
            f += [((3, 2, 1, 0), TRIM, 0, None), ((4 * m, 4 * m + 1, 4 * m + 2, 4 * m + 3), TRIM, 0, None)]
            k.put(v, f)
        for i in range(k.by(6, 0, 0)):
            a = i * TAU / 6
            k.box(1.75 * math.cos(a) - .1, 1.75 * math.cos(a) + .1, 1.75 * math.sin(a) - .1, 1.75 * math.sin(a) + .1, .48, .56, LAMP)


def ledge(k, p, s):
    """Hung on a wall over the deep: a gallery of shops under a roof of glass, its rail, people at it. Its back at y = 23,
    its floor at z = 6."""
    r = random.Random(s + 6)
    if k.far:
        with k.heap("body"):
            k.box(-22, 22, 12, 23, 4.4, 6, PLATES, DECK)
            k.box(-22, 22, 19, 22.98, 6, 11.6, STONE, ROOF)
        return
    with k.heap("body"):
        k.box(-22.6, 22.6, 11.6, 22.98, 4.8, 6, TRIM, DECK)
    with laid(k):
        stand(k, -22, 22, 19, 22.98, 6, 11.6, STONE, ROOF)
        shops(k, (-22, 19), (22, 19), 6, r, 3.5, .9, (5, 8), True)
        for i in range(k.by(7, 4, 0)):
            x = lerp(-21.5, 21.5, i / k.by(6, 3, 1))
            k.bar((x, 22.9, .6), (x, 12.6, 4.9), .3, .6, TRIM)
            k.bar((x, 19, 11.5), (x, 12.2, 10.9), .14, .25, TRIM)
        k.bar((-22.4, 15.6, 11.42), (22.4, 15.6, 11.42), 7.0, .10, WATER)
        tube(k, (-22.6, 11.5, 5.4), (22.6, 11.5, 5.4), .07, HOUSE)
        tube(k, (-22.4, 12.05, 11.0), (22.4, 12.05, 11.0), .05, WHITE)
        k.box(-22.6, 22.6, 11.75, 11.79, 6.1, 7.1, WATER)
        k.box(-22.6, 22.6, 11.71, 11.83, 7.1, 7.18, TRIM)
        if k.near:
            for i in range(10):
                x = lerp(-22.4, 22.4, i / 9)
                k.box(x - .04, x + .04, 11.71, 11.83, 5.9, 7.1, TRIM)
                less(k, 0, 1)
            for i in range(9):
                someone(k, r.uniform(-20, 20), r.uniform(12.8, 16.8), 6, r.uniform(0, TAU), r)
            for i in range(3):
                bed(k, (-16 + 13 * i, -12 + 13 * i, 15.0, 15.9), 6, r, .5, 1, (3, 4))


def steps(k, p, s):
    """The way up to a square, from the front (y = -8, at the foot) to the back (y = 8, 4 m up): pale treads, a thread of
    light under every third, rails of glass, a bed of grass down the middle."""
    k.scale = .1
    across_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    n, l, top = k.by(25, 6, 1), 19.8, 4.0
    o = [(-8.0, 0.0), (8.0, 0.0), (8.0, top)]
    if k.far:
        o += [(4.0, top)]
    else:
        o += [q for i in reversed(range(n)) for q in ((lerp(-8, 4, i / n), top * (i + 1) / n), (lerp(-8, 4, i / n), top * i / n))][:-1]
    with k.heap("body"), k.frame(across_):
        k.plate(o, -l + .5, l - .5, CAST, TRIM, None, DECK)
    if k.far:
        return
    for x0, x1, e in ((-l, -l + .6, .35), (-.9, .9, .45), (l - .6, l, .35)):
        with k.frame(across_):
            k.plate([(-8.0, 0.01), (7.98, 0.01), (7.98, top + e), (4.2, top + e), (-7.6, e + .1), (-8.0, e + .1)], x0, x1, CAST, CAST)
    with laid(k):
        for x in (-l + .66, -.96, .96, l - .66):
            tube(k, (x, -7.6, .22), (x, 4.1, top + .10), .025, WHITE)
        k.bar((0, -7.4, .62), (0, 4.0, top + .55), 1.3, .5, TRIM)
        leafy(k)
        if k.near:
            for i in range(2, n, 3):
                y, z = lerp(-8, 4, i / n), top * i / n
                for a, b in ((-l + .7, -1.0), (1.0, l - .7)):
                    k.box(a, b, y - .025, y + .01, z + .09, z + .12, TRIM)
                    less(k, 0, 1)
                    lit(k, WHITE)
            for x in (-l + .3, l - .3):
                k.bar((x, -7.7, .35 + .55), (x, 1.9, 3.9), .03, .66, WATER)
                k.bar((x, -7.7, .35 + .92), (x, 1.9, 4.28), .07, .06, TRIM)


# ---- Landmarks ----

def shell(k, p, s):
    """The great ground: a bowl under a ring of lozenges that rises and falls, a roof of spokes with the sky in its middle,
    grass below; round it a deck with trees, fountains of light, houses that sell what goes with it."""
    r, t = random.Random(s + 21), 75.0
    W, D, k.cap, k.plain = 204.0, 122.0, t, True
    with k.heap("body"):
        o = soft(0, 0, 2 * W, 2 * D, 50, k.by(5, 3, 1))
        k.loft([(o, -.35 * t), (o, 0), (o, 24)], [UNDER, PLATES], ROOF, TRIM)
    n = k.by(60, 26, 12)
    A, B = 112.0, 84.0
    up = lambda a: 52 + 9 * math.cos(2 * a) + 3 * math.cos(3 * a + 1)
    e = lambda a, f, z: (A * f * math.cos(a), B * f * math.sin(a), z)
    with laid(k):
        # The skin, the roof, the stands under it, the grass.
        rows = [(.92, lambda a: 23.9), (1.06, lambda a: 23.9 + (up(a) - 24) * .55), (1.0, up), (.80, lambda a: up(a) + 4), (.60, lambda a: up(a) + 2.5), (.58, lambda a: up(a) + 1.0), (.90, lambda a: up(a) - 4), (.88, lambda a: 44), (.52, lambda a: 26.5), (.50, lambda a: 24.3)]
        mats = [SHELL, SHELL, HULL, WATER, TRIM, TRIM, MACHINE, BANDS, TRIM]
        if k.far:
            rows, mats = [rows[0], rows[2], rows[4], (.52, lambda a: 25)], [SHELL, WATER, BANDS]
        v = [e(TAU * i / n, f, z(TAU * i / n)) for f, z in rows for i in range(n)]
        f, at = [], 0.0
        for j in range(len(rows) - 1):
            high = math.dist(v[j * n], v[j * n + n])
            for i in range(n):
                c = (j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i)
                u = 640.0 / n
                f.append((c, mats[j], 1, [(u * i, at), (u * i + u, at), (u * i + u, at + high), (u * i, at + high)]))
            at += high
        raw(k, v, f)
        g = [e(TAU * i / n, .505, 24.4) for i in range(n)]
        raw(k, g, [(tuple(range(n)), ENGINE, 1, coded(TUBE * 17 + LEAVES, [q[:2] for q in g]))])
        for q, z, R, w in ((1.012, 0, .5, HOUSE), (.595, 2.6, .5, FLOOD))[:k.by(2, 2, 1)]:
            line(k, [e(TAU * i / n, q, up(TAU * i / n) + z) for i in range(n + 1)], k.by(R, R * 1.4, R * 2), w)
        if k.far:
            for x, y, h in ((-168, -84, 62), (168, -88, 66), (170, 84, 52), (-170, 86, 64)):
                stand(k, x - 16, x + 16, y - 14, y + 14, 24, h, PLATES, ROOF)
            return
        m = k.by(30, 14, 0)
        for i in range(m):
            # Spokes over the glass; masts that lean out; what they throw down on the grass.
            a = TAU * i / m
            k.bar(e(a, 1.0, up(a) + .2), e(a, .6, up(a) + 3.2), .8, 1.1, TRIM)
            if i % 2 == 0:
                x, y, _ = e(a, 1.10, 0)
                k.bar((x * .985, y * .985, 24), e(a, .985, up(a) + 9), 1.3, 1.3, HULL)
                k.bar(e(a, .985, up(a) + 8.6), e(a, .62, up(a) + 3.4), .22, .22, TRIM)
                k.box(*(lambda q: (q[0] - 1.6, q[0] + 1.6, q[1] - 1.6, q[1] + 1.6, q[2] - 1, q[2]))(e(a, .60, up(a) + 1.0)), TRIM)
                lit(k, FLOOD)
        for x in (-34, 0, 34):
            # Lines on the grass.
            k.box(x - .25, x + .25, -26, 26, 24.3, 24.48, HULL)
        for y in (-26, 26):
            k.box(-34, 34, y - .25, y + .25, 24.3, 24.48, HULL)
        # Two screens over the ends.
        for sx in (-1, 1):
            with k.wall((sx * 66, 14 * sx), (sx * 66, -14 * sx)):
                board(k, (2, 46, 0), (24, 0, 0), (0, 9, 0), SCREEN, 3, (7, 2.6), 1.2)
        # The deck round it.
        hem(k, grown(o, .4), 23.2, k.by(.18, .3, .4), HOUSE)
        if k.near:
            kerb(k, o, 24, 1.1, .25, WATER)
        for i in range(k.by(26, 12, 0)):
            a = TAU * (i + .5) / k.by(26, 12, 1)
            x, y = 162 * math.cos(a), 104 * math.sin(a)
            if abs(x) > 128 and abs(y) > 60 or i % 5 == 0:
                continue
            bed(k, (x - 7, x + 7, y - 3, y + 3), 24, r, .8, k.by(4, 2, 0), (8, 12))
        for i, (x, y, w, d, h) in enumerate(((-168, -84, 34, 28, 62), (168, -88, 30, 26, 66), (170, 84, 36, 28, 52), (-170, 86, 28, 28, 64), (-186, 0, 20, 34, 44), (186, 4, 22, 40, 48))):
            q = (x - w / 2, x + w / 2, y - d / 2, y + d / 2)
            office(k, q, 24, h, r, ("fins", "split", "net", "sheer", "bands", "steps")[i], None, .8)
        for i in range(k.by(10, 4, 0)):
            x = -110 + 24.4 * i if k.near else -100 + 66 * i
            pool(k, (x - 6, x + 6, -116, -110), 24, r)


def assembly(k, p, s):
    """The hub: a ring a kilometre round, glass within and without, where all lines cross; on its rim a crown of towers no
    two alike; over the hole at its heart a ball of lights hung on spokes."""
    r, t = random.Random(s + 31), 260.0
    k.cap = t
    n = k.by(72, 30, 12)
    with k.heap("body"):
        k.hoop([(214, -.35 * t), (440, -.35 * t), (440, 0), (438, 74), (400, 92), (214, 92), (206, 0)] if not k.far else [(214, -.35 * t), (440, -.35 * t), (440, 0), (438, 90), (214, 92)], n, [UNDER, UNDER, PLATES, ROOF, ROOF, BANDS, UNDER] if not k.far else [UNDER, UNDER, PLATES, ROOF, BANDS])
    if k.far:
        with laid(k):
            k.hoop([(222, 91), (306, 91), (296, 134), (228, 136)], n, [TRIM, WATER, SHELL, WATER])
            ball(k, 0, 0, 176, 42, 3)
            for i in range(6):
                with k.at(turn=TAU * i / 6):
                    k.box(344, 400, -26, 26, 88, (240, 180, 214)[i % 3], (PLATES, WATER)[i % 2], ROOF)
                    less(k, 0)
        return
    with laid(k):
        # The inner ring: a roof of lozenges between two walls of glass, lit along both its hems.
        k.hoop([(222, 91.8), (300, 91.8), (306, 112), (296, 134), (262, 146), (228, 136), (216, 114)], n, [TRIM, WATER, HULL, SHELL, SHELL, HULL, WATER])
        for R, z, w in ((306.8, 112, WHITE), (296.8, 134.4, HOUSE), (227, 136.6, HOUSE), (215.4, 114, WHITE), (213.4, 91, AMBER)):
            if k.near or w == HOUSE:
                hem(k, ring(0, 0, R, k.by(60, 30, 0)), z, k.by(.5, .8, 0), w)
        m = k.by(36, 18, 0)
        for i in range(m):
            with k.at(turn=TAU * i / m):
                k.bar((302, 0, 92), (299, 0, 134.5), 1.6, 2.2, TRIM)
                k.bar((297, 0, 134.4), (262, 0, 146.6), 1.4, 1.2, TRIM)
                k.bar((262, 0, 146.6), (227, 0, 136.8), 1.4, 1.2, TRIM)
                if k.near:
                    k.bar((219, 0, 92), (227, 0, 137), 1.4, 1.6, TRIM)
        # Decks down the hole, one under the other.
        for d, z in enumerate((78, 46, 10)[:k.by(3, 1, 0)]):
            k.hoop([(196 + 3 * d, z - 2), (214, z - 2), (214, z), (196 + 3 * d, z)], n, [TRIM, TRIM, ROOF, TRIM])
            hem(k, ring(0, 0, 195.6 + 3 * d, n), z - .8, k.by(.35, .6, 1), (ICE, WHITE, AMBER)[d])
        # The heart: a ball, a ring of screens, twelve spokes.
        ball(k, 0, 0, 176, 42, 3)
        q = k.by(36, 18, 8)
        for i in range(q):
            a, b = [(74 * math.cos(TAU * (i + u) / q), 74 * math.sin(TAU * (i + u) / q)) for u in (0, 1)]
            with k.wall(a, b):
                l = math.dist(a, b)
                sheet(k, (.3, 118, 0), (l - .6, 0, 0), (0, 16, 0), SCREEN, NET + i // 9 % 4, (l / 3, 5.3))
        k.hoop([(72, 116), (73.6, 116), (73.6, 136), (72, 136)], q, TRIM)
        for i in range(k.by(12, 8, 4)):
            a = TAU * i / k.by(12, 8, 4)
            k.bar((73 * math.cos(a), 73 * math.sin(a), 126), (218 * math.cos(a), 218 * math.sin(a), 118), 3.0, 3.6, TRIM)
            if not k.far:
                tube(k, (73 * math.cos(a), 73 * math.sin(a), 128.2), (218 * math.cos(a), 218 * math.sin(a), 120.2), k.by(.3, .5, .8), WHITE)
                k.bar((72 * math.cos(a), 72 * math.sin(a), 134), (30 * math.cos(a), 30 * math.sin(a), 150), 1.0, 1.0, TRIM)
        # The crown of towers on its rim.
        m = 24
        for i in range(m):
            a = TAU * (i + .2 * math.sin(i * 3.1)) / m
            h = 92 + 70 + 78 * (.5 + .5 * math.sin(2 * a + .8)) * r.uniform(.8, 1.05) + r.uniform(-24, 0)
            h = min(h, 250)
            w, d = r.uniform(17, 26), r.uniform(20, 28)
            with k.at(turn=a):
                q = (372 - d, 372 + d, -w, w)
                how = ("fins", "sheer", "split", "bands", "steps", "cut", "net", "sheer")[i % 8]
                if i % 6 == 5:
                    drum(k, (372, 0), 22, 91, h - 20, r, WATER, True, 16)
                    continue
                office_tall(k, q, 91, h, r, how, i)
        if k.near:
            for i in range(24):
                a = TAU * (i + .5) / 24
                with k.at(turn=a):
                    bed(k, (316, 328, -7, 7), 92, r, 1.0, 3, (9, 13))


def office_tall(k, q, z0, z1, r, how, i):
    """A house of glass a hundred metres high, said with few triangles: belts, a lit hem, a crown."""
    o = rect(*q)
    wall = {"fins": PLATES, "bands": BANDS, "net": SHELL, "steps": PLATES}.get(how, WATER)
    if how == "steps":
        g, m = 0, (z0 + (z1 - z0) * .5, z0 + (z1 - z0) * .78, z1)
        z = z0
        for u in m:
            e = inset(q, g)
            stand(k, *e, z, u, wall, ROOF)
            hem(k, grown(rect(*e), .3), u - .4, k.by(.25, .4, .5), WHITE)
            z, g = u, g + min(q[1] - q[0], q[3] - q[2]) * .13
    elif how == "cut":
        zs = [z1 - 24, z1, z1, z1 - 24]
        v = [(x, y, z0 - .1) for x, y in o] + [(x, y, z) for (x, y), z in zip(o, zs)]
        k.put(v, [((j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j), WATER, 0, None) for j in range(4)] + [((4, 5, 6, 7), WATER, 0, None)])
        line(k, [(*o[j], zs[j] + .3) for j in (0, 1, 2, 3, 0)], k.by(.3, .5, .8), (ICE, TEAL, ROSE)[i % 3])
    else:
        stand(k, *q, z0, z1 - 8, wall, ROOF)
        cap_light(k, rect(*inset(q, 1)), z1 - 8, 7, (FLOOD, AMBER, ICE)[i % 3], step=8)
        m = min(k.by(4, 1, 1), 1 + int((z1 - z0) / 24))
        for j in range(1, m):
            z = lerp(z0, z1, j / m)
            belt(k, o, o, z, z + 6, .4)
        if how == "fins" and k.near:
            for a, b in sides(q):
                fins(k, a, b, z0, z1 - 8, 6, 1.0, .4)
    if k.near:
        if how not in ("cut", "steps"):
            # Plant on the lid: a long house of louvres, two boxes, now and then a pad.
            e = inset(q, 5)
            stand(k, e[0], e[1], e[2], lerp(e[2], e[3], .45), z1 - .5, z1 + 3.5, MACHINE, TRIM)
            for f in (.2, .55):
                cooler(k, lerp(e[0], e[1], f), lerp(e[2], e[3], .75), z1 - .5, 1.7)
            if i % 4 == 0:
                pad(k, e[1] - 6, e[3] - 6, z1 + 2, 9, r)
        if how != "cut" and i % 2:
            name_on(k, o[1], o[2], z1 - 24, 7, (PINK, BLUE, PALE, FIRE)[i % 4], r)


def nave(k, p, s):
    """The heart of the town: three sails of glass, unlike in height, set round a hall whose roof is one wave of
    lozenges; at their feet a mount of terraces, gardens, lesser houses."""
    r, t = random.Random(s + 41), 420.0
    k.cap = t
    with k.heap("body"):
        o = [(-330, -190), (300, -200), (340, 60), (180, 200), (-240, 205), (-344, 60)]
        k.loft([(o, -.35 * t), (o, 0), (o, 62)], [UNDER, PLATES], ROOF, TRIM)
        o1 = [(x * .74, y * .80) for x, y in o]
        k.loft([(o1, 50), (o1, 84)], [BANDS], ROOF, TRIM)
    sails = [((-118, 18), 104, 408, .35), ((96, 52), 88, 330, 2.5), ((40, -92), 80, 262, 4.4)]
    n = k.by(16, 10, 5)
    with laid(k):
        for q, ((x, y), a, h, turn) in enumerate(sails):
            # A sail: a lens bent in plan, its back upright, its breast falling back to the point.
            def at(z, d=0.0):
                f = (z - 60) / (h - 60)
                g = 1 - .80 * f ** 1.6
                out = []
                for i in range(n):
                    u = TAU * i / n
                    c, w = math.cos(u), math.sin(u)
                    X = a * (.10 + (g - .10) * (c * .5 + .5)) if c > -.2 else a * .10 + a * .30 * (c + .2) * g
                    out.append((X - a * .30, w * a * .30 * (1 - .55 * f) + a * .16 * c * c * g))
                return [tuple(Vector((x, y)) + Vector(v)) for v in turned(grown(out, d) if d else out, turn)]
            zs = steps_of(62, h, k.by(14, 7, 3))
            skin(k, [(at(z), z) for z in zs], [WATER], TRIM, TRIM, True)
            m = k.by(6, 4, 1)
            for j in range(m):
                i = round(j * n / m)
                pts = [(*at(z, .8)[i % n], z) for z in zs]
                if k.far:
                    out = Vector(at(100)[i % n]) - Vector((x, y))
                    strip(k, pts, (*out.normalized(), 0), 2.6, (ICE, WHITE, TEAL)[q])
                else:
                    line(k, pts, k.by(.7, 1.0, 1), (ICE, WHITE, TEAL)[q])
            if k.far:
                continue
            for j in range(1, k.by(6, 3, 1)):
                z = lerp(62, h, j / k.by(6, 3, 1))
                belt(k, at(z), at(z + 8), z, z + 8, .6)
            c = [sum(v[e] for v in at(h)) / n for e in (0, 1)]
            k.box(c[0] - .8, c[0] + .8, c[1] - .8, c[1] + .8, h - .1, h + (9 if q == 0 else 3), TRIM)
            blinker(k, *c, h + (9 if q == 0 else 3), .8)
        # The hall between them: a wave of glass on ribs.
        m = k.by(18, 9, 3)
        v, f = [], []
        for i in range(m + 1):
            for j in range(9):
                u, w = i / m, j / 8
                X, Y = lerp(-70, 60, u), lerp(-70, 46, w)
                v.append((X, Y, 84 + 34 * math.sin(PI * w) ** .7 * (.75 + .25 * math.sin(u * 9))))
        for i in range(m):
            for j in range(8):
                c = (i * 9 + j, i * 9 + 9 + j, i * 9 + 10 + j, i * 9 + 1 + j)
                f.append((c, SHELL, 1, [(130 * i / m, 16 * j), (130 * (i + 1) / m, 16 * j), (130 * (i + 1) / m, 16 * j + 16), (130 * i / m, 16 * j + 16)]))
        raw(k, v, f)
        for u, way in ((0, -1), (m, 1)) if not k.far else ():
            e = v[u * 9:u * 9 + 9]
            raw(k, [*e, (e[0][0], -70, 83.8), (e[0][0], 46, 83.8)], [((*range(8, -1, -1), 9, 10) if way > 0 else (*range(9), 10, 9), WATER, 0, None)])
            line(k, [(X + way * .5, Y, Z + .5) for X, Y, Z in e], k.by(.5, .8, 1.4), AMBER)
        if k.far:
            for i, a in enumerate((0, 1.1, PI, 3.9, 5.1)):
                x, y = 284 * math.cos(a), 168 * math.sin(a)
                k.box(x - 24, x + 24, y - 20, y + 20, 61, 104 + 14 * (i % 3), PLATES, ROOF)
                less(k, 0)
            return
        hem(k, grown(o, .5), 61.2, k.by(.4, .6, .8), HOUSE)
        hem(k, grown(o1, .5), 83.2, k.by(.3, .5, .8), WHITE)
        # Lesser houses round the mount; gardens on its steps.
        for i in range(k.by(26, 18, 0)):
            a = TAU * i / k.by(26, 18, 1)
            R = (.86, .80, .90)[i % 3]
            c = Vector((math.cos(a) * 326 * R, math.sin(a) * 196 * R))
            w, d = r.uniform(11, 19), r.uniform(10, 16)
            h = 62 + r.uniform(18, 74)
            q = (c.x - w, c.x + w, c.y - d, c.y + d)
            office_tall(k, q, 61.9, h, r, ("fins", "sheer", "bands", "cut", "steps", "net", "split")[i % 7], i)
        for i in range(k.by(34, 10, 0)):
            a = TAU * (i + .5) / k.by(34, 10, 1)
            x, y = 226 * math.cos(a), 138 * math.sin(a)
            bed(k, (x - 9, x + 9, y - 4, y + 4), 84 if abs(x) < 215 and abs(y) < 140 else 62, r, 1.0, 3, (9, 14))
        for i in range(k.by(6, 2, 0)):
            x = -190 + 62 * i
            pool(k, (x - 16, x + 16, -136, -120), 84, r)
