"""Style "utopie", the terraces, for the program: a low city whose roofs are gardens, sports grounds, pads and pools,
cut by streets like gorges, sheer, lit from bottom to top; over it few but colossal monuments of pale composite,
petals and claws round a core that glows, with one ochre stripe from the foot to the tip.

Matters: PIERS tall ribs with lit slits, PLATES pale panels, STONE cast composite, BANDS storeys set back behind their
balconies, SHELL the hull of the colossi, ROOF paved terraces, DECK the floor of squares, HULL ochre paint, WATER
still pools; ENGINE all that shines, and all that grows: `coded` says which."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, curve, grown, lerp, rect, ring, soft, square
from recettes_neon import SUNK, board, coded, laid, less, stand, sunned
from recettes_neon import tube as rod
from mathutils import Matrix, Vector

# What an ENGINE face may be (the number of its kind x 17 + which): lines of light, then the rest.
CYAN, WARM, AMBER, FLAME, COLD, BLINK, GREEN, VIOLET = range(8)
FIELD, LEAVES = 15, 16
LETTERS, SHEET, SCREEN, INSIDE = 17, 34, 51, 68
HOLO, PAD, CORE = SCREEN + 8, SCREEN + 12, INSIDE + 8
# What is painted whole (a ground, a pad, a panel of light) goes from 0 to this: less, and finish.mend takes its uv for lost.
WHOLE = 16.0


def tube(k, a, b, r, which):
    """A line of light; three sides are enough further off."""
    if k.near:
        return rod(k, a, b, r, which)
    a, b = Vector(a), Vector(b)
    z = (b - a).normalized()
    x = Vector((1, 0, 0)) if abs(z.z) > .99 else Vector((z.y, -z.x, 0)).normalized()
    y = z.cross(x)
    v = [tuple(q + x * (1.3 * r * math.cos(TAU * i / 3 + .5)) + y * (1.3 * r * math.sin(TAU * i / 3 + .5))) for q in (a, b) for i in range(3)]
    k.put(v, [((i, (i + 1) % 3, 3 + (i + 1) % 3, 3 + i), ENGINE, 1, coded(which, [(0, 0), (1, 0), (1, 1), (0, 1)])) for i in range(3)] + [((2, 1, 0), TRIM, 0, None), ((3, 4, 5), TRIM, 0, None)])
    less(k, -1, -2)


def halo(k, R, z, n, w, which, c=(0, 0), squash=1.0):
    """A line of light all round something."""
    f = lambda q, h: ([(c[0] + q * math.cos(TAU * i / n), c[1] + q * squash * math.sin(TAU * i / n)) for i in range(n)], h)
    k.loft([f(R, z - w), f(R + w, z), f(R, z + w)] if not k.far else [f(R + w, z - w), f(R + w, z + w)], TRIM, flags=(1,))
    less(k, -1, -2)
    lit(k, which)


# ---- Words: outlines ----

def cut(x0, x1, y0, y1, *c):
    """A rectangle with its corners cut by so much each: -x-y, +x-y, +x+y, -x+y; 0: left square."""
    a, b, d, e = (c + c * 4)[:4] if len(c) < 4 else c
    out = [(x0, y0 + a), (x0 + a, y0)] if a else [(x0, y0)]
    out += [(x1 - b, y0), (x1, y0 + b)] if b else [(x1, y0)]
    out += [(x1, y1 - d), (x1 - d, y1)] if d else [(x1, y1)]
    return out + ([(x0 + e, y1), (x0, y1 - e)] if e else [(x0, y1)])


def inside(o, x, y, d=0.0):
    """Whether a point is in a convex outline, `d` metres from its sides."""
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        l = math.hypot(bx - ax, by - ay)
        if l > 1e-6 and ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / l < d:
            return False
    return True


def box_of(o):
    return min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)


def joined(k, since):
    """The solids laid since then, as one: when there is no room for all, they stay or go together."""
    h = k.heaps[k.into]
    s, more = h[since], h[since + 1:]
    for o in more:
        b = len(s.v)
        s.v, s.f = s.v + o.v, s.f + [(tuple(b + i for i in c), m, g, uv) for c, m, g, uv in o.f]
    s.lo, s.hi = [min(p[i] for p in s.v) for i in range(3)], [max(p[i] for p in s.v) for i in range(3)]
    del h[since + 1:]


def coarse(o, least=13.0):
    """An outline as it is seen from afar: its short sides gone, each drawn in to a corner."""
    n, out, (x0, x1, y0, y1) = len(o), [], box_of(o)
    for i in range(n):
        a, b, c, d = o[i - 1], o[i], o[(i + 1) % n], o[(i + 2) % n]
        if math.dist(b, c) < least and len(o) > 4:
            # (Where the two sides on either side of it would meet.)
            x = (a[0] - b[0]) * (c[1] - d[1]) - (a[1] - b[1]) * (c[0] - d[0])
            if abs(x) > 1e-3:
                e, f = a[0] * b[1] - a[1] * b[0], c[0] * d[1] - c[1] * d[0]
                q = ((e * (c[0] - d[0]) - (a[0] - b[0]) * f) / x, (e * (c[1] - d[1]) - (a[1] - b[1]) * f) / x)
                out.append((max(x0, min(x1, q[0])), max(y0, min(y1, q[1]))) if math.dist(q, b) < 2 * least else b)
            else:
                out.append(b)
        elif math.dist(a, b) >= least:
            out.append(b)
    return out if len(out) > 2 else o


def taken(k, x0, x1, y0, y1, z):
    """This stretch of a terrace has something on it (`life` keeps off it)."""
    q = [k.m @ Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1)]
    k.busy = getattr(k, "busy", []) + [(min(v.x for v in q), max(v.x for v in q), min(v.y for v in q), max(v.y for v in q), q[0].z)]


# ---- Words: faces and masses ----

def only(k, *which):
    """The last solid, but these faces of it alone."""
    s = k.heaps[k.into][-1]
    s.f = [s.f[w % len(s.f)] for w in which]


def lit(k, code, *which):
    """Faces of the last solid (none said: all) made of one light, or of leaves: their uv in metres."""
    s = k.heaps[k.into][-1]
    for i in which or range(len(s.f)):
        c, _, _, uv = s.f[i]
        if uv is None:
            p = [s.v[j] for j in c]
            n = sum(((p[j] - p[0]).cross(p[j + 1] - p[0]) for j in range(1, len(p) - 1)), Vector((0, 0, 0)))
            a = max(range(3), key=lambda j: abs(n[j]))
            uv = [((q.y, q.z), (q.x, q.z), (q.x, q.y))[a] for q in p]
        # (Near its own place in the numbers: `signs` in atelier.py takes them apart by thousands.)
        far = 240 * round(uv[0][0] / 240)
        s.f[i] = (c, ENGINE, 1, coded(code, [(u - far, v) for u, v in uv]))


def carpet(k, o, z, code, unit=False, thick=0.25, side=None):
    """A sheet laid on a level: grass, a sports ground, a pad (unit: its uv go from 0 to WHOLE over it). side: the
    matter of its edge, if it has one."""
    k.loft([(o, z - SUNK), (o, z + thick)], side or TRIM, TRIM, TRIM)
    x0, x1, y0, y1 = box_of(o)
    taken(k, x0, x1, y0, y1, z)
    s = k.heaps[k.into][-1]
    uv = [(WHOLE * (x - x0) / (x1 - x0), WHOLE * (y - y0) / (y1 - y0)) for x, y in o] if unit else [(x, y) for x, y in o]
    s.f[-1] = (s.f[-1][0], ENGINE, 1, coded(code, uv))
    only(k, *(range(len(o)) if side else ()), -1)


def rise(k, o, prof, mats, top=ROOF, under=TRIM, flags=(0,), edges=None, sides=None):
    """A mass by its profile: (how far out of the outline, height) from below to above, a matter to each band; two
    points at one height make a ledge."""
    k.loft([(grown(o, d) if d else o, z) for d, z in prof], mats, top, under, flags, edges, sides)


def slab(k, o, z0, z1, wall=STONE, top=ROOF, b=0.6, low=None, bottom=False):
    """A plate of cast composite: its upper edge planed, its lower one cut back under it (low: how far)."""
    low = b if low is None else low
    if k.far:
        k.loft([(o, z0), (o, z1)], wall, top, TRIM)
    elif low:
        h = min(low * 0.8, (z1 - z0) * 0.5)
        k.loft([(grown(o, -low), z0), (o, z0 + h), (o, z1 - b), (grown(o, -b), z1)] if k.near else [(grown(o, -low), z0), (o, z0 + h), (o, z1)], wall, top, TRIM, (0, 0, 2))
    else:
        k.loft([(o, z0), (o, z1 - b), (grown(o, -b), z1)] if k.near else [(o, z0), (o, z1)], wall, top, TRIM, (0, 2))
    if not bottom:
        less(k, -2)


def tilted(k, o, z0, at, wall=STONE, top=PLATES, b=0.8, back=0.0, bottom=False):
    """A mass whose roof slopes: at(x, y) says how high it is there; its upper edge planed, its foot set back."""
    n, near = len(o), k.near
    taken(k, *box_of(o), z0)
    rings = [[(x, y, z0) for x, y in (grown(o, -back) if back else o)]]
    if back:
        rings.append([(x, y, z0 + back) for x, y in o])
    if near:
        rings.append([(x, y, at(x, y) - b) for x, y in o])
        rings.append([(x, y, at(x, y)) for x, y in grown(o, -b)])
    else:
        rings.append([(x, y, at(x, y)) for x, y in o])
    v, f, m = [p for r in rings for p in r], [], len(rings) - 1
    for j in range(m):
        for i in range(n):
            a, c = j * n + i, j * n + (i + 1) % n
            f.append(((a, c, c + n, a + n), wall, 2 if near and j == m - 1 else 0, None))
    f.append((tuple(range(m * n, m * n + n)), top, 0, None))
    f.append((tuple(reversed(range(n))), TRIM, 0, None))
    k.put(v, f if bottom else f[:-1])


def kerb(k, o, z, w=0.5, h=0.9, mat=STONE):
    """A low wall all round a level."""
    i, n = grown(o, -w), len(o)
    v = [(x, y, z - SUNK) for x, y in o] + [(x, y, z + h) for x, y in o] + [(x, y, z + h) for x, y in i] + [(x, y, z - SUNK) for x, y in i]
    f = [(tuple(((j * n + a) % (4 * n), (j * n + (a + 1) % n) % (4 * n), ((j + 1) * n + (a + 1) % n) % (4 * n), ((j + 1) * n + a) % (4 * n))), mat, 0, None) for j in range(3) for a in range(n)]
    k.put(v, f + [((3 * n + a, 3 * n + (a + 1) % n, (a + 1) % n, a), mat, 0, None) for a in range(n)])
    less(k, *range(3 * n, 4 * n))


def pool(k, o, z, w=0.7, h=0.55, mat=STONE):
    """Still water between low walls."""
    taken(k, *box_of(o), z)
    if k.far:
        o = coarse(o, 9)
        k.loft([(o, z - SUNK), (o, z + h)], mat, WATER)
        return only(k, -1)
    kerb(k, o, z, w, h, mat)
    k.loft([(grown(o, -w), z - SUNK), (grown(o, -w), z + h * 0.55)], TRIM, WATER, TRIM)
    only(k, -1)


# ---- Words: what grows ----

def blob(k, x, y, z0, z1, r, n, rnd, lean=0.0):
    """A crown: a lump with a belly, no two alike."""
    a, j = rnd.uniform(0, TAU), [rnd.uniform(.82, 1.16) for _ in range(n)]
    o = lambda f, e=0.0: [(x + e + r * f * j[i] * math.cos(a + TAU * i / n), y + r * f * j[i] * math.sin(a + TAU * i / n)) for i in range(n)]
    h = z1 - z0
    if k.near:
        k.loft([([(x, y)], z0), (o(.94), z0 + h * .34), (o(.70, lean), z0 + h * .74), ([(x + lean, y)], z1)], TRIM, flags=(1,)) if r > .75 else k.loft([(o(.9), z0), (o(.8, lean), z0 + h * .55), ([(x + lean, y)], z1)], TRIM, flags=(1,))
        if r <= .75:
            less(k, -1)
    else:
        k.loft([(o(.6), z0), (o(1), z0 + h * .38), (o(.62), z0 + h * .8), ([(x, y)], z1)], TRIM, flags=(1,))
        less(k, -1)
    lit(k, LEAVES)


def tree(k, x, y, z, r, rnd, kind=None):
    """A tree of `r` metres of crown radius: a round one, a flat one on a long trunk, a column."""
    kind = kind if kind is not None else rnd.choice((0, 0, 0, 1, 2))
    if not k.near:
        return blob(k, x, y, z + r * .3, z + r * (2.0 if kind < 2 else 3.7), r * (1.0 if kind < 2 else .44), 5, rnd)
    if kind == 2 and getattr(k, "close", False):
        j = [[rnd.uniform(.86, 1.14) for _ in range(9)] for _ in range(5)]
        o = lambda q, e: [(x + r * q * j[e][i] * math.cos(TAU * i / 9), y + r * q * j[e][i] * math.sin(TAU * i / 9)) for i in range(9)]
        k.loft([(o(.24, 0), z - .1), (o(.40, 1), z + r * .7), (o(.46, 2), z + r * 1.7), (o(.36, 3), z + r * 2.9), (o(.17, 4), z + r * 3.9), ([(x, y)], z + r * 4.5)], TRIM, flags=(1,))
        less(k, -1)
        return lit(k, LEAVES)
    if kind == 2:
        k.loft([([(x, y)], z - .1), (ring(x, y, r * .42, 6), z + r * .9), (ring(x, y, r * .34, 6, .4), z + r * 2.6), ([(x, y)], z + r * 4.4)], TRIM, flags=(1,))
        return lit(k, LEAVES)
    if getattr(k, "close", False):
        return oak(k, x, y, z, r, rnd, kind)
    h, since = r * (.85 if kind == 0 else 1.7), len(k.heaps[k.into])
    k.loft([(ring(x, y, r * .10, 4), z - SUNK), (ring(x, y, r * .06, 4), z + h + r * .3)], STONE)
    less(k, -1, -2)
    if kind == 1:
        blob(k, x, y, z + h, z + h + r * .8, r * 1.15, 7, rnd)
        return joined(k, since)
    blob(k, x, y, z + h * .75, z + h + r * 1.35, r * .92, 6, rnd, r * .15)
    a = rnd.uniform(0, TAU)
    blob(k, x + r * .62 * math.cos(a), y + r * .62 * math.sin(a), z + h * .8, z + h + r * .8, r * .58, 5, rnd)
    joined(k, since)


def oak(k, x, y, z, r, rnd, kind=0):
    """A tree one walks under: a trunk that leans and forks, a crown of many lumps with air between them."""
    h, a0 = r * (1.0 if kind == 0 else 1.75), rnd.uniform(0, TAU)
    since = len(k.heaps[k.into])
    lean = (x + r * .14 * math.cos(a0), y + r * .14 * math.sin(a0))
    k.loft([(ring(x, y, r * .13, 5, a0), z - SUNK), (ring(x, y, r * .085, 5, a0), z + h * .2), (ring(*lean, r * .06, 5, a0), z + h)], STONE, flags=(1,))
    less(k, -1, -2)
    n = 5
    for i in range(n + 1):
        a = a0 + TAU * i / n + rnd.uniform(-.3, .3)
        q = r * rnd.uniform(.52, .70) if i < n else 0
        u, v, s = lean[0] + q * math.cos(a), lean[1] + q * math.sin(a), r * (rnd.uniform(.40, .54) if i < n else .62)
        low = z + h + r * (rnd.uniform(-.05, .30) if i < n else .30)
        high = low + s * (rnd.uniform(1.25, 1.6) if kind == 0 else rnd.uniform(.75, .95))
        if i < n and i % 2 == 0:
            k.bar((*lean, z + h * .82), (u, v, low + s * .4), r * .06, r * .06, STONE)
            less(k, 0, 1)
        blob(k, u, v, low, high, s, 7 if i == n else 6, rnd, s * .1)
    joined(k, since)


def grove(k, o, z, n, rnd, r=(1.8, 3.2), kind=None, edge=.5, keep=()):
    """Trees in an outline, apart from one another. keep: (x, y, radius) to leave free."""
    n, (x0, x1, y0, y1), got = k.by(n, max(1, round(n * .45)), 0), box_of(o), []
    if not k.near:
        r = (r[1] * 1.0, r[1] * 1.35)
    for _ in range(n * 14):
        if len(got) >= n:
            break
        s = rnd.uniform(*r)
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if inside(o, x, y, s * edge) and all(math.hypot(x - a, y - b) > (s + c) * .72 for a, b, c in got) and all(math.hypot(x - a, y - b) > c + s for a, b, c in keep):
            got.append((x, y, s))
            tree(k, x, y, z, s, rnd, kind)


def spike(k, x, y, z, w, h, code=LEAVES):
    """From afar: what is left of a tall tree, or of a post."""
    k.loft([(ring(x, y, w, 3), z - .1), ([(x, y)], z + h)], TRIM)
    less(k, -1)
    if code is not None:
        lit(k, code)


def bed(k, o, z, rnd, h=.8, trees=0, bushes=0, r=(1.6, 2.8), kind=None, mat=STONE, afar=0):
    """A planted bed between kerbs: grass a little domed, bushes, trees."""
    if not k.near:
        x0, x1, y0, y1 = box_of(o)
        for i in range(afar):
            f = .1 + .8 * i / max(1, afar - 1)
            spike(k, lerp(x0, x1, f), lerp(y0, y1, .3 + .4 * (i % 2)), z + h, r[1] * .8, r[1] * 4.3)
    if k.far:
        return carpet(k, coarse(o, 9), z, LEAVES, thick=h)
    taken(k, *box_of(o), z)
    k.loft([(o, z - SUNK), (o, z + h)], mat, mat, TRIM)
    less(k, -2)
    g = grown(o, -.45)
    k.loft([(g, z + h - SUNK), (grown(g, -.9), z + h + .45)], TRIM, TRIM, TRIM)
    lit(k, LEAVES)
    less(k, -2)
    if k.near:
        x0, x1, y0, y1 = box_of(o)
        for _ in range(bushes):
            s = rnd.uniform(.5, 1.3)
            x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
            if inside(o, x, y, s + .5):
                blob(k, x, y, z + h, z + h + s * 1.5, s, 5, rnd)
    grove(k, o, z + h + .3, trees, rnd, r, kind)


def trail(k, a, b, z, drop, rnd, out=.0):
    """What hangs over an edge from a to b: a mat of leaves, its hem uneven."""
    l = math.dist(a, b)
    n = max(2, round(l / k.by(3.2, 16, 40)))
    with k.wall(a, b):
        w = [rnd.uniform(.35, 1.0) for _ in range(n + 1)]
        for i in range(n):
            x0, x1 = l * i / n, l * (i + 1) / n
            v = [(x0, z + .5, out - .7), (x1, z + .5, out - .7), (x1, z + .35, out + .35), (x0, z + .35, out + .35), (x0, z - drop * w[i], out + .12), (x1, z - drop * w[i + 1], out + .12)]
            k.put(v, [((0, 3, 2, 1), TRIM, 0, None), ((3, 4, 5, 2), TRIM, 0, None), ((0, 1, 5, 4), TRIM, 0, None)])
            only(k, 0, 1)
            lit(k, LEAVES)


# ---- Words: what stands on the terraces ----

def field(k, x, y, w, d, z, turn=0.0, fence=True, lamps=6.0):
    """A sports ground: the turf and its lines, a net round it, lamps on tall posts."""
    with k.at(x, y, 0, turn):
        carpet(k, rect(-w / 2, w / 2, -d / 2, d / 2), z, FIELD, True, .14 if not k.far else .5, None if k.far else STONE)
        if k.far and lamps:
            for t in (-1, 1):
                spike(k, t * w / 2, t * d / 2, z, .5, lamps + .4, None)
        if not k.near:
            return
        for sx in (-1, 1):
            # Goals, or hoops, or whatever they call them.
            k.box(sx * w * .465 - .1, sx * w * .465 + .1, -1.8, 1.8, z + 2.3, z + 2.5, TRIM)
            for t in (-1.7, 1.7):
                stand(k, sx * w * .465 - .1, sx * w * .465 + .1, t - .1, t + .1, z, z + 2.4, TRIM)
            if lamps:
                for sy in (-1, 1):
                    stand(k, sx * (w * .5 + 1) - .18, sx * (w * .5 + 1) + .18, sy * (d * .5 + 1) - .18, sy * (d * .5 + 1) + .18, z, z + lamps, TRIM)
                    k.box(sx * (w * .5 + .5) - .9, sx * (w * .5 + .5) + .9, sy * (d * .5 + .7) - .3, sy * (d * .5 + .7) + .3, z + lamps - .1, z + lamps + .35, LAMP)
        if fence:
            for a, b, c, e in ((-w / 2 - .6, w / 2 + .6, -d / 2 - .6, -d / 2 - .5), (-w / 2 - .6, w / 2 + .6, d / 2 + .5, d / 2 + .6), (-w / 2 - .6, -w / 2 - .5, -d / 2, d / 2), (w / 2 + .5, w / 2 + .6, -d / 2, d / 2)):
                for t in (.6, 1.5, 2.6):
                    k.box(a, b, c, e, z + t, z + t + .1, TRIM)
                    less(k, 0)


def pad(k, x, y, z, r, which=0, legs=0.0, turn=0.0):
    """A landing pad: a disc with a cut edge, its rings painted, small lights round it; legs: how far it is above
    what bears it."""
    n = k.by(20, 8, 6)
    o = ring(x, y, r, n, turn)
    taken(k, x - r, x + r, y - r, y + r, z - legs)
    if k.far:
        return carpet(k, o, z - .1, PAD + which, True, .5)
    k.loft([(ring(x, y, r * .72, n, turn), z - 2.0), (ring(x, y, r + .7, n, turn), z - .5), (ring(x, y, r + .7, n, turn), z), (o, z + .02)], [TRIM, HULL if which % 2 == 0 else STONE, STONE], ROOF, TRIM, (1,))
    x0, y0 = x - r, y - r
    s = k.heaps[k.into][-1]
    s.f[-1] = (s.f[-1][0], ENGINE, 1, coded(PAD + which, [(WHOLE * (u - x0) / (2 * r), WHOLE * (v - y0) / (2 * r)) for u, v in o]))
    if legs:
        k.lathe([(r * .30, z - legs - .1), (r * .22, z - 1.9)], k.by(8, 4, 3), STONE, (x, y))
        less(k, -1, -2)
    if k.near:
        for i in range(0, n, 2):
            u, v = x + (r + .35) * math.cos(turn + TAU * i / n), y + (r + .35) * math.sin(turn + TAU * i / n)
            k.box(u - .16, u + .16, v - .16, v + .16, z - .05, z + .22, LAMP)
            less(k, 0)


def sheds(k, q, z, h, n, glow=0, along=False):
    """A roof in teeth: each a sheet of light standing, a slope behind it."""
    x0, x1, y0, y1 = q
    if along:
        with k.at((x0 + x1) / 2, (y0 + y1) / 2, 0, PI / 2):
            return sheds(k, (-(y1 - y0) / 2, (y1 - y0) / 2, -(x1 - x0) / 2, (x1 - x0) / 2), z, h, n, glow)
    n = k.by(n, max(2, n // 2), 1)
    taken(k, x0, x1, y0, y1, z)
    for i in range(n):
        a, b = lerp(y0, y1, i / n), lerp(y0, y1, (i + .92) / n)
        v = [(x0, a, z - SUNK), (x1, a, z - SUNK), (x1, a, z + h), (x0, a, z + h), (x1, b, z - SUNK), (x0, b, z - SUNK), (x1, a + .8, z + h + .15), (x0, a + .8, z + h + .15)]
        k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 6, 7), STONE, 0, None), ((7, 6, 4, 5), PLATES, 0, None), ((1, 4, 6, 2), STONE, 0, None), ((0, 3, 7, 5), STONE, 0, None), ((0, 5, 4, 1), TRIM, 0, None)])
        less(k, 5)
        board(k, (x0 + .4, a - .02, z + .5), (x1 - x0 - .8, 0, 0), (0, 0, h - .9), 4, glow, (x1 - x0 - .8, h - .9), .2)
        less(k, *range(1, 6))


def pavilion(k, o, z, h, r, roof=ROOF, over=1.6, wall=BANDS, garden=False):
    """A house on a terrace: glass set back under a plate that leans out."""
    taken(k, *box_of(o), z)
    if k.far:
        o = coarse(o, 9)
        k.loft([(o, z - .1), (o, z + h)], wall, roof, TRIM)
        return less(k, -2)
    k.loft([(grown(o, -over), z - SUNK), (grown(o, -over), z + h - .8)], wall, TRIM, TRIM)
    less(k, -1, -2)
    slab(k, o, z + h - 1.1, z + h, STONE, roof, .35, .9, True)
    if garden and k.near:
        bed(k, grown(o, -1.0), z + h, r, .5, garden, 3, (1.2, 2.0))


def aerials(k, x, y, z, h, r, n=3):
    """Poles close together, discs and rods on them, a red light at the top."""
    taken(k, x - 2, x + 2, y - 2, y + 2, z)
    if k.far:
        return spike(k, x, y, z, .7, h, None)
    for i in range(k.by(n, 1, 0)):
        u, v, t = x + r.uniform(-1.6, 1.6) * (i > 0), y + r.uniform(-1.6, 1.6) * (i > 0), h * (1 - .25 * i)
        k.loft([(ring(u, v, .28, 4), z - .1), (ring(u, v, .10, 4), z + t)], TRIM)
        less(k, -2)
        if k.near:
            for j in range(3):
                f = z + t * r.uniform(.35, .9)
                k.lathe([(.9 - .2 * j, f), (.9 - .2 * j, f + .25)], 6, TRIM if j else HULL, (u, v))
    if k.near and h > 7:
        k.box(x - .2, x + .2, y - .2, y + .2, z + h - .1, z + h + .35, ENGINE)
        lit(k, BLINK)


def machine(k, x, y, z, s, r):
    """Plant on a roof: a chest with cut corners, its louvres, a drum beside it."""
    taken(k, x - s * 1.5, x + s * 1.5, y - s, y + s, z)
    w, d = s * r.uniform(1.0, 1.4), s
    k.loft([(cut(x - w, x + w, y - d, y + d, s * .3, 0, s * .3, 0), z - SUNK), (cut(x - w, x + w, y - d, y + d, s * .3, 0, s * .3, 0), z + s * .9), (cut(x - w * .8, x + w * .8, y - d * .8, y + d * .8, s * .3, 0, s * .3, 0), z + s * 1.15)], [MACHINE, PLATES], TRIM, TRIM)
    less(k, -2)
    if k.near:
        k.lathe([(s * .5, z + s * 1.1), (s * .5, z + s * 1.5), (s * .38, z + s * 1.4)], 8, TRIM, (x, y))
        less(k, -2)


def crane(k, x, y, z, h, l, turn, r):
    """A service crane: a slim post, a jib that tapers, a cabin the colour of the stripe."""
    taken(k, x - 2, x + 2, y - 2, y + 2, z)
    if k.far:
        with k.at(x, y, z, turn):
            k.box(-l * .3, l, -.6, .6, h, h + 1.4, HULL)
            less(k, 2, 4)
            return spike(k, 0, 0, 0, 1.0, h + 5, None)
    with k.at(x, y, z, turn):
        k.loft([(square(0, 0, 1.5), -.1), (square(0, 0, 1.0), h)], PLATES, TRIM)
        less(k, -2)
        k.put([(-l * .3, -.7, h), (-l * .3, .7, h), (-l * .3, .7, h + 1.6), (-l * .3, -.7, h + 1.6), (l, -.25, h + .8), (l, .25, h + .8), (l, .25, h + 1.2), (l, -.25, h + 1.2)], [((0, 3, 2, 1), HULL, 0, None), ((4, 5, 6, 7), HULL, 0, None), ((0, 4, 7, 3), HULL, 0, None), ((5, 1, 2, 6), HULL, 0, None), ((3, 7, 6, 2), HULL, 0, None), ((0, 1, 5, 4), TRIM, 0, None)])
        if k.near:
            k.box(-l * .30, -l * .16, -1.1, 1.1, h - 1.0, h + 2.2, STONE)
            k.box(.5, 2.4, -1.0, 1.0, h - 1.9, h - .1, HULL)
            k.box(l * .8 - .05, l * .8 + .05, -.05, .05, h - 7, h + .9, TRIM)
            k.bar((0, 0, h + 5), (l * .75, 0, h + 1.2), .12, .12, TRIM)
            k.bar((0, 0, h + 5), (-l * .28, 0, h + 1.6), .12, .12, TRIM)
        k.box(-.35, .35, -.35, .35, h, h + 5.1, TRIM)


def life(k, o, z, r, n=24, edge=2.6):
    """All that people have put on a terrace, where nothing else is: parasols and their seats, tubs, plant, lamps,
    sheets that take the sun; and people."""
    if not k.near:
        return
    x0, x1, y0, y1 = box_of(o)
    here = [q for q in getattr(k, "busy", []) if abs(q[4] - z) < 3.5]
    kinds, got = ("parasol", "parasol", "tub", "tub", "chest", "sun", "lamp", "seat", "seat", "people", "people", "vent"), []
    for _ in range(n * 12):
        if len(got) >= n:
            break
        x, y, what = r.uniform(x0, x1), r.uniform(y0, y1), r.choice(kinds)
        s = {"parasol": 1.9, "tub": 1.5, "chest": 1.8, "sun": 2.6, "lamp": .5, "seat": 1.6, "people": .9, "vent": 1.2}[what]
        if not inside(o, x, y, edge + s * .5) or any(a - s < x < b + s and c - s < y < d + s for a, b, c, d, _ in here) or any(math.hypot(x - a, y - b) < s + c for a, b, c in got):
            continue
        got.append((x, y, s))
        if what == "parasol":
            k.lathe([(1.8, z + 2.3), (0, z + 2.95)], 7, r.choice((HULL, SHELL, SHELL, STONE)), (x, y))
            k.box(x - .05, x + .05, y - .05, y + .05, z - .05, z + 2.4, TRIM)
            less(k, 0, 1)
            k.lathe([(.6, z + .7), (.6, z + .78)], 6, STONE, (x, y))
            for a in (.4, 2.5, 4.6):
                stand(k, x + 1.1 * math.cos(a) - .22, x + 1.1 * math.cos(a) + .22, y + 1.1 * math.sin(a) - .22, y + 1.1 * math.sin(a) + .22, z, z + .45, HULL)
        elif what == "tub":
            w = r.uniform(.8, 1.3)
            stand(k, x - w, x + w, y - w, y + w, z, z + .7, STONE, UNDER)
            if r.random() < .6:
                tree(k, x, y, z + .65, r.uniform(1.2, 1.8), r)
            else:
                blob(k, x, y, z + .65, z + 2.6, 1.1, 6, r)
        elif what == "chest":
            machine(k, x, y, z, r.uniform(.9, 1.5), r)
        elif what == "sun":
            # Three sheets, tilted.
            with k.at(x, y, z, r.choice((0, PI / 2))):
                for i in (-1, 0, 1):
                    u, w = i * 1.5 - .6, i * 1.5 + .6
                    k.put([(-2.2, u, .35), (2.2, u, .35), (2.2, w, 1.15), (-2.2, w, 1.15), (-2.2, w, -.05), (2.2, w, -.05), (-2.2, u, -.05), (2.2, u, -.05)], [((0, 1, 2, 3), ENGINE, 1, sunned(4.4, 1.44)), ((3, 2, 5, 4), STONE, 0, None), ((6, 7, 1, 0), STONE, 0, None), ((7, 5, 2, 1), STONE, 0, None), ((4, 6, 0, 3), STONE, 0, None)])
        elif what == "lamp":
            k.loft([(square(x, y, .22), z - .05), (square(x, y, .10), z + 3.6)], TRIM)
            less(k, -1, -2)
            k.box(x - .3, x + .3, y - .3, y + .3, z + 3.55, z + 3.75, LAMP)
        elif what == "seat":
            with k.at(x, y, z, r.uniform(0, PI)):
                stand(k, -1.4, 1.4, -.28, .28, 0, .45, STONE)
        elif what == "people":
            for _ in range(r.choice((1, 2, 3))):
                k.lathe([(.16, z - .02), (.24, z + 1.35), (0, z + 1.75)], 4, r.choice((TRIM, HULL, SHELL, MACHINE)), (x + r.uniform(-.8, .8), y + r.uniform(-.8, .8)))
                less(k, -1)
        else:
            k.lathe([(.8, z - .05), (.8, z + .7), (1.1, z + .9), (1.0, z + 1.15), (.5, z + 1.0)], 8, [STONE, TRIM, STONE, TRIM], (x, y))
            less(k, -2)


def steps_up(k, a, b, w, z0, z1):
    """A flight between two terraces, from a (low) to b (high), between its cheeks."""
    l = math.dist(a, b)
    with k.wall(a, b):
        for t, e, m in ((0, 0, STONE), (-w / 2 - .25, .9, PLATES), (w / 2 + .25, .9, PLATES)) if k.near else ((0, 0, STONE),):
            u = w / 2 if t == 0 else .25
            v = [(0, z0 - .1, t - u), (l, z0 - .1, t - u), (l, z1 + e, t - u), (0, z0 + e + .05, t - u), (0, z0 - .1, t + u), (l, z0 - .1, t + u), (l, z1 + e, t + u), (0, z0 + e + .05, t + u)]
            k.put(v, [((4, 5, 6, 7), m, 0, None), ((1, 0, 3, 2), m, 0, None), ((3, 7, 6, 2), m, 0, None), ((0, 4, 7, 3), m, 0, None), ((1, 2, 6, 5), m, 0, None)])


# ---- Words: the walls of the gorges ----

# How a wall goes up from the floor of a street: how far out, how high (a share of its height), what it is.
GORGES = (
    ([(-3.5, 0), (-3.5, .16), (0, .18), (0, .22), (-2.6, .22), (-2.6, .47), (0, .47), (0, .52), (-1.6, .52), (-1.6, .78), (0, .84), (0, .97), (-1.2, 1)], [PIERS, STONE, STONE, STONE, BANDS, TRIM, STONE, STONE, PIERS, TRIM, PLATES, STONE]),
    ([(-1.0, 0), (-1.0, .30), (-3.6, .33), (-3.6, .58), (-.4, .62), (-.4, .70), (-2.4, .70), (-2.4, .88), (0, .90), (0, .98), (-.9, 1)], [PIERS, STONE, BANDS, TRIM, PLATES, STONE, BANDS, TRIM, STONE, STONE]),
    ([(-2.2, 0), (-2.2, .12), (0, .14), (0, .40), (-3.2, .42), (-3.2, .62), (-1.2, .62), (-1.2, .66), (-3.2, .66), (-3.2, .86), (0, .90), (0, .97), (-1.4, 1)], [BANDS, STONE, PIERS, STONE, BANDS, TRIM, STONE, STONE, BANDS, TRIM, STONE, STONE]),
    ([(-1.6, 0), (-1.6, .50), (0, .53), (0, .60), (-2.8, .60), (-2.8, .80), (0, .86), (0, .96), (-1.0, 1)], [PIERS, STONE, STONE, STONE, BANDS, TRIM, PLATES, STONE]),
)


def gorge(k, o, z, tall, which=0, top=ROOF, body=False, foot=0.0):
    """A mass from the floor of the streets to a terrace: base set back, storeys behind balconies between pale belts,
    a shoulder that leans out; its foot goes on under the ground."""
    prof, mats = GORGES[which % 4]
    if k.far:
        o = coarse(o)
        prof, mats = [(-.6, 0), (-.6, .85), (0, 1)], [BANDS, STONE]
    elif not k.near:
        prof, mats = [(-1.5, 0), (-1.5, .20), (-2.4, .21), (-2.4, .5), (0, .52), (-1.8, .56), (-1.8, .8), (0, .88), (0, 1)], [PIERS, STONE, BANDS, STONE, STONE, PIERS, TRIM, STONE]
    p = [(d, foot + (z - foot) * f) for d, f in prof]
    # (Whole storeys: what is of glass begins and ends at a floor.)
    p = [(d, h if i in (0, len(p) - 1) or not k.near else 4 * round(h / 4) + (h - 4 * round(h / 4)) * .5) for i, (d, h) in enumerate(p)]
    for i in range(1, len(p)):
        p[i] = (p[i][0], max(p[i][1], p[i - 1][1]))
    with k.heap("body") if body else laid(k):
        rise(k, o, [(p[0][0], -0.35 * tall)] + p, [UNDER] + mats, top)
        if not body:
            less(k, -2)


def wing(k, o, z0, z1, how=0, top=ROOF, r=None, trails=(), rim=True):
    """A mass that stands on another: storeys set back under a shoulder; a low wall round its roof, leaves over some of
    its sides."""
    if k.far:
        with laid(k):
            o = coarse(o)
            k.loft([(o, z0 - .5), (o, z1)], (PIERS, STONE, PIERS, BANDS)[how], top, TRIM)
            return less(k, -2)
    if how == 0:
        p, m = [(-1.6, -18), (0, -17.2), (0, -15.4), (-2.6, -15.4), (-2.6, -7.4), (0, -5), (0, -1), (-1, 0)], [STONE, STONE, STONE, BANDS, TRIM, PLATES, STONE]
    elif how == 1:
        p, m = [(-2.8, -12.4), (0, -9.4), (0, -1.2), (-1.2, 0)], [TRIM, STONE, STONE]
    elif how == 2:
        p, m = [(-1.8, -9.2), (.0, -8.8), (.0, -7.6), (-1.8, -7.6), (-1.8, -3.6), (0, -2.6), (0, -.7), (-.7, 0)], [STONE, STONE, STONE, BANDS, TRIM, STONE, STONE]
    else:
        p, m = [], []
        for i in range(3):
            y = -5.6 * (3 - i)
            p += [(-2.4, y), (-2.4, y + 4.0), (0, y + 4.4), (0, y + 5.6 - (.5 if i == 2 else 0))]
            m += [BANDS, TRIM, STONE, STONE]
        p, m = p + [(-.5, 0)], m[:-1] + [STONE]
    wall = {0: PIERS, 1: PIERS, 2: PIERS, 3: BANDS}[how]
    first = next((i for i, (d, y) in enumerate(p) if z1 + y > z0 + 1), 0)
    p, m = p[first:], m[first:]
    p, m = [(p[0][0], z0 - .5 - z1)] + p, [wall if how != 1 or p[0][0] < 0 else STONE] + m
    if not k.near:
        # (The ledges, without their edges.)
        keep = [0] + [i for i in range(1, len(p)) if p[i][0] != p[i - 1][0] or i == len(p) - 1]
        p, m = [p[i] for i in keep], [m[i - 1] for i in keep[1:]]
    with laid(k):
        rise(k, o, [(d, z1 + y) for d, y in p], m, top, TRIM)
        if rim and k.near:
            kerb(k, grown(o, -1.3), z1, .35, 1.0, PLATES)
        for i in trails if r else ():
            trail(k, o[i], o[(i + 1) % len(o)], z1, r.uniform(2.5, 5), r)


def walkway(k, a, b, z, w=4.0, line=WARM, green=None):
    """From terrace to terrace: a deck between two cheeks, a line of light under it."""
    l = math.dist(a, b)
    with k.wall(a, b):
        k.put([(0, z - 1.0, -w * .3), (l, z - 1.0, -w * .3), (l, z - 1.0, w * .3), (0, z - 1.0, w * .3), (0, z, -w / 2), (l, z, -w / 2), (l, z, w / 2), (0, z, w / 2)], [((4, 7, 6, 5), ROOF, 0, None), ((3, 2, 6, 7), STONE, 0, None), ((1, 0, 4, 5), STONE, 0, None), ((0, 1, 2, 3), TRIM, 0, None)])
        if k.near:
            for t in (-w / 2, w / 2 - .25):
                k.box(0, l, z - .3, z + 1.05, t, t + .25, PLATES)
        if not k.far:
            tube(k, (0, z - .9, w * .5), (l, z - .9, w * .5), k.by(.08, .16, .2), line)


def lodge(k, x0, x1, y0, y1, out, wall=BANDS, garden=None, line=None):
    """In the frame of a wall: a body of rooms pushed out of it, cut aslant below and above; perhaps a garden on it."""
    b = min(out * .8, (y1 - y0) * .3)
    v = [(x0, y0, -SUNK), (x1, y0, -SUNK), (x1, y0 + b, out), (x0, y0 + b, out), (x1, y1, out), (x0, y1, out), (x1, y1, -SUNK), (x0, y1, -SUNK)]
    k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((3, 2, 4, 5), wall, 0, None), ((5, 4, 6, 7), ROOF, 0, None), ((1, 6, 4, 2), STONE, 0, None), ((0, 3, 5, 7), STONE, 0, None), ((0, 7, 6, 1), TRIM, 0, None)])
    less(k, 5)
    if k.near:
        for a, c in ((x0 - .35, x0 + .02), (x1 - .02, x1 + .35)):
            k.box(a, c, y0 + b * .6, y1 + .7, -SUNK, out + .35, STONE)
            less(k, 0)
        k.box(x0, x1, y1 - .1, y1 + .65, out - .1, out + .3, STONE)
        if garden:
            blobs = max(2, int((x1 - x0) / 3))
            for i in range(blobs):
                with k.upright():
                    blob(k, lerp(x0 + 1, x1 - 1, i / max(1, blobs - 1)), -out * .5, y1, y1 + garden.uniform(1.2, 2.6), garden.uniform(1.0, 1.5), 5, garden)
    if line is not None and not k.far:
        tube(k, (x0, y0 + b + .1, out + .1), (x1, y0 + b + .1, out + .1), k.by(.10, .16, .3), line)


def mouth(k, x0, x1, y0, y1, r, deep=1.2, lip=4.0, which=None):
    """In the frame of a wall: a hangar open to the street: a heavy frame with cut corners, its lit inside, a lip to
    land on."""
    w, h = x1 - x0, y1 - y0
    board(k, (x0, y0, .15), (w, 0, 0), (0, h, 0), 4, r.randrange(8) if which is None else which, (w, h), .1)
    less(k, *range(1, 6))
    if k.far:
        return
    t = 1.3
    for a, b, c, d in ((x0 - t, x0, y0 - t, y1 + t), (x1, x1 + t, y0 - t, y1 + t), (x0, x1, y1, y1 + t)):
        k.box(a, b, c, d, -SUNK, deep, STONE)
        less(k, 0)
    v = [(x0 - t, y0 - .9, -SUNK), (x1 + t, y0 - .9, -SUNK), (x1 - 1, y0 - .5, lip), (x0 + 1, y0 - .5, lip), (x0 - t, y0 + .02, -SUNK), (x1 + t, y0 + .02, -SUNK), (x1 - 1, y0 + .02, lip), (x0 + 1, y0 + .02, lip)]
    k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 6, 7), HULL, 0, None), ((7, 6, 5, 4), ROOF, 0, None), ((1, 5, 6, 2), HULL, 0, None), ((0, 3, 7, 4), HULL, 0, None), ((0, 4, 5, 1), TRIM, 0, None)])
    less(k, 5)
    if k.near:
        tube(k, (x0, y1 + .1, deep + .06), (x1, y1 + .1, deep + .06), .10, WARM)
        for i in range(3):
            u = lerp(x0 + 1, x1 - 1, i / 2)
            k.box(u - .2, u + .2, y0, y0 + .35, lip - .8, lip - .4, LAMP)


def holo(k, p, across, up, which=0):
    """A panel of light standing free, seen from both sides."""
    board(k, p, across, up, 3, 8 + which, (WHOLE, WHOLE), .12, True)
    less(k, *range(2, 6))


def banner(k, x, y0, y1, w, out, which, sheet=False):
    """In the frame of a wall: letters one over the other on a blade hung out from it."""
    n = max(2, round((y1 - y0) / w))
    board(k, (x + .2, y0, out + w), (0, 0, -w), (0, y1 - y0, 0), 2 if sheet else 1, which + 8, (1, n), .4, True)
    if k.near:
        k.box(x - .3, x + .3, y0 - .6, y0 - .05, -SUNK, out + w + .3, STONE)
        k.box(x - .3, x + .3, y1 + .05, y1 + .6, -SUNK, out + w + .3, STONE)


def street(k, o, z0, z1, r, n=3, lines=(CYAN, WARM), skip=()):
    """What makes a street of the sides of an outline: rooms pushed out, gardens hung over edges, a hangar, panels of
    light, letters. n: how many to a side."""
    if k.far:
        return
    m = len(o)
    long = [i for i in range(m) if math.dist(o[i], o[(i + 1) % m]) > 16 and i not in skip]
    for q, i in enumerate(long):
        a, b = o[i], o[(i + 1) % m]
        l = math.dist(a, b)
        c = max(1, round(l / 30 * n * .75))
        with k.wall(a, b):
            for j in range(k.by(c, min(c, 2), 0)):
                w = l / k.by(c, min(c, 2), 1)
                x0, x1 = w * j + r.uniform(.8, w * .3), w * (j + 1) - r.uniform(.8, w * .3)
                y = z0 + 4 * r.randrange(0, max(1, int((z1 - z0 - 14) / 4)))
                e = r.random()
                if (j + q) % 5 == 3 and x1 - x0 > 9:
                    mouth(k, x0 + 1.4, x1 - 1.4, y + 1.2, y + 7.2, r, 1.3, r.uniform(2.5, 3.6))
                elif e < .70:
                    lodge(k, x0, x1, y, y + 4 * r.choice((2, 2, 3)), r.uniform(1.6, 3.2), r.choice((BANDS, BANDS, PIERS)), r if e < .45 else None, r.choice(lines) if e < .30 else None)
                else:
                    banner(k, x0 + 2, y, y + r.uniform(10, 16), 1.8, 1.0, r.choice(lines), e > .85)
            if q % 2 == 0:
                x, y = l * r.uniform(.25, .7), lerp(z0, z1, .55)
                tube(k, (x, z0 - 6, .5), (x, y + 8, .5), k.by(.16, .22, .3), lines[q // 2 % 2])


# ---- Words: the colossi ----

def marked(m, stripe):
    """Places across a petal, from -1 to 1, two of them where its stripe begins and ends; which side that is."""
    if not stripe:
        return [-1 + 2 * i / m for i in range(m + 1)], None
    a = max(1, min(m - 2, round((stripe[0] + 1) / 2 * m)))
    return [lerp(-1, stripe[0], i / a) for i in range(a + 1)] + [lerp(stripe[1], 1, i / (m - a - 1)) for i in range(m - a)], a


def skin(k, way, sect, m, q, stripe, wall, back, tip, foot, body, slits, armour=None, clear=(), mark=HULL):
    """The hull between the outlines `sect` gives at each point of the way: the first m sides are its back, then an
    edge, q sides of front, an edge. Lines of light on it: (place across, colour, from, to)."""
    rings, mats = [(sect(*p)[0], p[0]) for p in way], [wall] * (len(way) - 1)
    if foot is not None:
        rings, mats = [(rings[0][0], foot)] + rings, [UNDER] + mats
    n = len(rings[0][0])
    inner = {j: back for j in range(m if n == m + q else m + 1, n if n == m + q else n - 1)}
    if stripe is not None:
        inner[stripe] = mark
    with k.heap("body") if body else laid(k):
        k.loft(rings, mats, tip, TRIM, (1,), None, inner)
        if not body:
            less(k, -2)
    with laid(k):
        for y, colour, f0, f1 in slits:
            p = [(*sect(*q_)[1](y), q_[0]) for q_ in way if f0 <= q_[0] <= f1]
            if len(p) > k.by(12, 5, 9):
                p = p[:-1:2] + p[-1:]
            for a, b in zip(p, p[1:]):
                tube(k, a, b, k.by(.5, .8, 1.3), colour)
        if armour and not k.far:
            armoured(k, way, sect, *armour, [(y - .05, y + .05) for y, *_ in slits] + [c for c in (clear,) if c])


def patch(k, way, sect, y0, y1, z0, z1, d, mat, edge=STONE, n=(3, 3), slant=.0):
    """A plate that follows the back of a petal, standing out of it by d metres, its edges cut back."""
    nu, nv = k.by(n[0], 1, 1), k.by(n[1], 1, 1)
    v, uv, w = [], [], None
    for out in (d, -.3):
        e = 0 if out < 0 else 1
        for j in range(nv + 1):
            z = lerp(z0 + e * d * .5, z1 - e * d * .5, j / nv)
            f = sect(z, *at_height(way, z))[1]
            q = [f(lerp(y0, y1, i / nu), out) for i in range(nu + 1)]
            if e:
                m = math.dist(q[0], q[-1])
                for i in range(nu + 1):
                    # (Its two sides drawn in a little.)
                    t = min(.2, d * .5 / max(m, .1)) * (1 if i == 0 else -1 if i == nu else 0)
                    x = q[1] if i == 0 else q[-2]
                    v.append((*(lerp(q[i][c], x[c], abs(t)) for c in (0, 1)), z + slant * (i / nu - .5) * m))
                    uv.append((m * i / nu, z))
            else:
                v += [(*c, z + slant * (i / nu - .5) * math.dist(q[0], q[-1])) for i, c in enumerate(q)]
    W, S = nu + 1, (nu + 1) * (nv + 1)
    f = [((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i), mat, 1) for j in range(nv) for i in range(nu)]
    f = [(c, m, g, [uv[i] for i in c]) for c, m, g in f]
    rim = [i for i in range(W)] + [j * W + nu for j in range(1, nv + 1)] + [nv * W + i for i in reversed(range(nu))] + [j * W for j in reversed(range(1, nv))]
    f += [((rim[(i + 1) % len(rim)], rim[i], S + rim[i], S + rim[(i + 1) % len(rim)]), edge, 0, None) for i in range(len(rim))]
    f.append((tuple(S + i for i in reversed(rim)), TRIM, 0, None))
    k.put(v, f)
    less(k, -1)


def armoured(k, way, sect, r, n, z0, z1, clear):
    """What gives a petal its scale: long plates laid on its back, belts of rooms under ledges, plant behind louvres,
    a plate of paint now and then."""
    for i in range(k.by(n, n // 5, 0)):
        for _ in range(12):
            a = r.uniform(-.92, .5)
            b = a + r.uniform(.22, .5)
            if b < .94 and not any(a - .03 < d and c < b + .03 for c, d in clear):
                break
        else:
            continue
        z = lerp(z0, z1, (i + r.random()) / k.by(n, max(1, n // 5), 1))
        what, w = r.random(), (b - a) * at_height(way, z)[-2] / 2
        if w < 4:
            continue
        if what < .40:
            patch(k, way, sect, a, b, z, min(z + r.uniform(24, 80), z1 + 30), r.uniform(1.8, 4.0), r.choice((SHELL, STONE, SHELL, PLATES)), slant=r.choice((0, 0, .25, -.25)))
        elif what < .86:
            # Rooms behind long balconies.
            m = r.choice((3, 4, 6, 8))
            patch(k, way, sect, a, b, z, z + 8 * m, .5, BANDS, n=(2, 2))
            for j in range(m + 1) if k.near else (0, m):
                patch(k, way, sect, a - .02, b + .02, z + 8 * j - .7, z + 8 * j + .8, 2.6 if j % m else 3.4, STONE, STONE, (2, 1))
        elif what < .94:
            patch(k, way, sect, a, b, z, z + r.uniform(10, 18), 1.5, MACHINE, STONE)
        else:
            patch(k, way, sect, a, a + (b - a) * .5, z, z + r.uniform(20, 50), 1.0, HULL, HULL)


def claw(k, turn, spine, m=9, stripe=None, back=BANDS, wall=SHELL, foot=None, steps=(24, 9, 3), bow=.34, hollow=.35, body=False, slits=(), c=(0, 0), twist=0.0, tip=STONE, armour=None):
    """A petal: at each height of its spine (height, how far its back is from the axis, width, thickness) a lens with
    two sharp edges, its back round, its inner side hollow. stripe: from where to where across its back (-1 to 1)."""
    way = curve(spine, k.by(*steps))
    m = k.by(m, min(m, 4), 3)
    ys, a = marked(m, stripe)
    q = k.by(4, 2, 2)
    zs = [-1 + 2 * i / q for i in range(q + 1)]

    def sect(z, R, w, d):
        w, d = max(w, .5), max(d, .4)
        back_ = lambda y: R - bow * w / 2 * y * y
        thin = min(d * .12 + .3, d * .5)
        t = turn + twist * z
        at = lambda x, y: (c[0] + x * math.cos(t) - y * math.sin(t), c[1] + x * math.sin(t) + y * math.cos(t))
        o = [at(back_(y), y * w / 2) for y in ys]
        o += [at(back_(y) - (thin + (d - thin) * (1 - abs(y) ** 1.7) * (1 - hollow * (1 - abs(y)))), y * w / 2) for y in (reversed(zs) if not k.far else (0,))]
        return o, lambda y, e=.12: at(back_(y) + e, y * w / 2)
    skin(k, way, sect, m, q, a, wall, back, tip, foot, body, slits, armour, stripe)
    return lambda z: at_height(way, z)


def at_height(way, z):
    """What a way is at a height: the numbers after it."""
    for a, b in zip(way, way[1:]):
        if a[0] <= z <= b[0]:
            f = (z - a[0]) / max(b[0] - a[0], 1e-6)
            return tuple(lerp(x, y, f) for x, y in zip(a[1:], b[1:]))
    return tuple(way[-1][1:])


def blade(k, spine, turn=0.0, m=6, stripe=None, wall=SHELL, back=None, foot=None, steps=(24, 9, 3), body=False, slits=(), twist=0.0, tip=STONE, full=2.2, edge=.10, armour=None):
    """A blade: at each height (height, x, y, width, thickness) a lens, both its faces round; turn: which way its
    face looks (0: +x). full: how full the lens is."""
    way = curve(spine, k.by(*steps))
    m = k.by(m, 4, 3 if stripe else 2)
    ys, a = marked(m, stripe)
    zs = [-1 + 2 * i / m for i in range(m + 1)]

    def sect(z, x, y, w, d):
        w, d = max(w, .5), max(d, .4)
        t = turn + twist * z
        at = lambda u, v: (x + u * math.cos(t) - v * math.sin(t), y + u * math.sin(t) + v * math.cos(t))
        f = lambda e: d / 2 * (edge + (1 - edge) * (1 - abs(e) ** full))
        return [at(f(e), e * w / 2) for e in ys] + [at(-f(e), e * w / 2) for e in reversed(zs)], lambda e, g=.1: at(f(e) + g, e * w / 2)
    skin(k, way, sect, m, m, a, wall, back or wall, tip, foot, body, slits, armour, stripe)
    return lambda z: at_height(way, z)


def heart(k, r, z0, z1, which=0, n=12, c=(0, 0), top=None, cage=True, wide=1.0, body=False):
    """The core of a colossus: a shaft that glows between pale ribs, belts round it, a cap."""
    n = k.by(n, 8, 4)
    with k.heap("body") if body else laid(k):
        k.lathe([(r * wide, z0), (r, lerp(z0, z1, .12)), (r * .94, z1)] if not k.far else [(r * wide, z0), (r * .94, z1)], n, ENGINE, c, STONE)
        less(k, -2)
        lit(k, CORE + which, *range((2 if not k.far else 1) * n))
        if k.far:
            return
        if cage:
            for i in range(0, n, k.by(1, 2, 1)):
                a = TAU * i / n
                u, v = math.cos(a), math.sin(a)
                k.bar((c[0] + u * r * wide, c[1] + v * r * wide, z0), (c[0] + u * r * 1.02, c[1] + v * r * 1.02, z1), r * .16, r * .16, SHELL)
                less(k, 0, 1)
            m = k.by(max(3, int((z1 - z0) / 38)), 2, 0)
            for i in range(m):
                z = lerp(z0, z1, (i + .7) / m)
                k.lathe([(r * 1.02, z - 3), (r * 1.16, z), (r * 1.16, z + 5), (r * 1.02, z + 7)], n, [STONE, BANDS, STONE], c)
                less(k, -1, -2)
        h = r * 1.1
        k.lathe([(r * 1.10, z1 - .2), (r * 1.10, z1 + h * .22), (r * .7, z1 + h * .62), (0, z1 + h * .8)], n, [STONE, SHELL, SHELL], c)
        less(k, -1)


def drum(k, r, z, tall, rnd, gardens=True, n=28, trees=26, which=0, inner=None, lines=CYAN, wide=1.0):
    """The foot of a colossus, among the roofs: a great wheel of storeys set back between belts, its top a park round
    what stands there."""
    n, base = k.by(n, 14, 7), .35 * tall
    with k.heap("body"):
        if k.far:
            k.lathe([(r, -base), (r, 0), (r, z)], n, [UNDER, PIERS], top=ROOF, flags=(0,))
        elif not k.near:
            k.lathe([(r * .96, -base), (r * .96, 0), (r * .96, z * .46), (r, z * .52), (r * .95, z * .56), (r * .95, z * .78), (r, z * .85), (r * .90, z * .93), (r * .84, z)], n, [UNDER, PIERS, STONE, STONE, BANDS, STONE, STONE, BANDS], top=ROOF)
        else:
            k.lathe([(r * .96, -base), (r * .96, 0), (r * .96, z * .45), (r, z * .49), (r, z * .56), (r * .95, z * .56), (r * .95, z * .78), (r, z * .83), (r, z * .90), (r * .97, z * .92), (r * .90, z * .92), (r * .88, z), (r * .86, z + .8), (r * .84, z + .8), (r * .84, z)], n, [UNDER, PIERS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE, ROOF, BANDS, STONE, STONE, STONE], top=ROOF, flags=(1,))
    if k.far:
        return
    with laid(k):
        halo(k, r, z * .865, n, k.by(.4, .5, .6), lines)
        if gardens:
            # Beds in arcs, with ways between them, trees.
            i0, w = inner or r * .55, k.by(9, 5, 0)
            for i in range(w):
                a0, a1 = TAU * (i + .12) / w, TAU * (i + .86) / w
                o = [(i0 * math.cos(a0), i0 * math.sin(a0)), (r * .80 * math.cos(a0), r * .80 * math.sin(a0)), (r * .80 * math.cos((a0 + a1) / 2) * 1.05, r * .80 * math.sin((a0 + a1) / 2) * 1.05), (r * .80 * math.cos(a1), r * .80 * math.sin(a1)), (i0 * math.cos(a1), i0 * math.sin(a1))]
                if i % 4 == 2:
                    pool(k, o, z, 1.0, .8)
                else:
                    bed(k, o, z, rnd, 1.0, round(trees / w), 0, (2.6, 4.6))


def crownlights(k, x, y, z, h, r=.5):
    """A spire with its red light."""
    k.loft([(ring(x, y, r, 5), z - .5), (ring(x, y, r * .3, 5), z + h)], TRIM)
    less(k, -2)
    if not k.far:
        k.box(x - r, x + r, y - r, y + r, z + h - r, z + h + r, ENGINE)
        lit(k, BLINK)


def someone(k, x, y, z, turn, r):
    """Someone, for the scale: legs, a coat with its shoulders, a head."""
    h, coat = r.uniform(1.56, 1.86), r.choice((HULL, SHELL, TRIM, MACHINE, STONE, MACHINE, TRIM))
    with k.at(x, y, z, turn):
        if not k.near:
            return k.box(-.18, .18, -.22, .22, -.02, h, coat)
        o = lambda a, b, d=0: [(d + a * math.cos(i * PI / 3 + .52), b * math.sin(i * PI / 3 + .52)) for i in range(6)]
        step, since = r.uniform(-.10, .10), len(k.heaps[k.into])
        for t in (-1, 1):
            k.loft([(rect(-.09 + t * step, .10 + t * step, t * .10 - .06, t * .10 + .06), -.02), (rect(-.09, .09, t * .09 - .08, t * .09 + .08), h * .50)], TRIM if coat != TRIM else UNDER)
            less(k, -1, -2)
        k.loft([(o(.13, .19), h * .40), (o(.115, .165), h * .60), (o(.12, .235), h * .79), (o(.05, .06), h * .855)], coat, coat, coat, (1,))
        less(k, -1, -2)
        k.lathe([(0, h * .835), (.092, h * .92), (0, h)], 5, r.choice((TRIM, MACHINE, PLATES)))
        joined(k, since)


# ---- The square ----

def square_afar(k, p, s):
    """The square: pale stone level with the deck, two broad walks free across it; water in steps round a flower of
    composite with a heart of light, a gallery under three petals, a wood in raised beds, a sports ground and its
    seats; a rail of glass over the void."""
    h, r, e = 90.0, random.Random(s + 3), 52.0
    with k.heap("body"):
        o = cut(-50, 50, -50, 50, 6)
        prof = [(0, -31.5), (0, 0), (0, 14), (-2.5, 14), (-2.5, 34), (0, 36), (0, 39), (-3, 39), (-3, 59), (0, 61), (0, 63), (-2.5, 63), (-2.5, 79), (0, 81.5)]
        mats = [UNDER, PIERS, STONE, BANDS, STONE, STONE, STONE, BANDS, STONE, STONE, STONE, PIERS, TRIM]
        if not k.near:
            prof, mats = [(0, -31.5), (0, 0), (0, 36), (0, 81.5)], [UNDER, PIERS, BANDS]
        rise(k, o, prof, mats, ROOF, TRIM)
        k.loft([(rect(-49.5, 49.5, -49.5, 49.5), h - 9.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 3.6), (rect(-e, e, -e, e), h - 3), (rect(-e, e, -e, e), h)], [PLATES, STONE, STONE], DECK, TRIM)
    # Bands in the paving along the walks, a thin line of ochre, lamps flush with it.
    walks = [(rect(-51.5, 51.5, y, y + w), m) for y, w, m in ((-17.2, .7, STONE), (3.4, .7, STONE), (-16.2, .16, HULL))] + [(rect(x, x + w, -51.5, 51.5), m) for x, w, m in ((-16.4, .7, STONE), (-3.6, .7, STONE), (-15.4, .16, HULL))]
    dots = [(square(x, y, .34), LAMP) for x in range(-48, 50, 8) for y in (-15.2, 2.9)] + [(square(x, y, .34), LAMP) for y in (-46, -38, -30, -22, 8, 16, 24, 32, 40, 48) for x in (-14.4, -4.4)]
    k.inlay(h, DECK, k.by(walks + dots, walks[:2], []))
    gates = (-9.6, -4.0, 9.6, 12.0)
    k.close = True
    with laid(k):
        for q in range(4):
            c = [(x * 1.0, y * 1.0) for x, y in rect(-50, 50, -50, 50)]
            with k.wall(c[q], c[(q + 1) % 4]):
                if k.near:
                    for j in range(4):
                        x = 9 + 23 * j + r.uniform(-3, 3)
                        y = 4 * r.randrange(4, 17)
                        if j == (q * 2 + 1) % 4:
                            mouth(k, x, x + 11, y + 1, y + 7, r, 1.2, 3.0)
                        else:
                            lodge(k, x, x + r.uniform(7, 12), y, y + 8, r.uniform(1.6, 2.6), BANDS if j % 2 else PIERS, None, WARM if j % 2 else None)
                if not k.far:
                    tube(k, (6, 81.0, .4), (94, 81.0, .4), k.by(.14, .2, .3), (CYAN, WARM)[q % 2])
        for q, at in enumerate(gates if not k.far else ()):
            # A step out over the canyon at each opening of the rail.
            with k.at(turn=q * PI / 2):
                o = [(at - 6, -e + .5), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 6, -e + .5)]
                k.loft([([(lerp(at, x, .8), lerp(-e + .5, y, .4)) for x, y in o], h - 2.3), (o, h - .6), (o, h)], [TRIM, STONE], DECK, TRIM)
                less(k, -2)
        flower(k, 24, 27, h, r)
        gallery(k, h, r)
        wood(k, h, r)
        ground(k, h, r)
        if not k.far:
            guard(k, h, e, gates)
        if k.near:
            about(k, h, r)


def round_(cx, cy, r0, r1, a0, a1, n):
    """A stretch of a ring, as an outline (not convex)."""
    out = [(cx + r1 * math.cos(lerp(a0, a1, i / n)), cy + r1 * math.sin(lerp(a0, a1, i / n))) for i in range(n + 1)]
    return out + [(cx + r0 * math.cos(lerp(a0, a1, i / n)), cy + r0 * math.sin(lerp(a0, a1, i / n))) for i in reversed(range(n + 1))]


def arc_bed(k, cx, cy, r0, r1, a0, a1, z, h, n, rnd, mat=STONE, top=None, dome=.35):
    """A raised bed bent round a centre: its kerb, broad enough to sit on, and what grows in it."""
    n = k.by(n, max(2, n // 3), 2)
    for j in range(n):
        a, b = lerp(a0, a1, j / n), lerp(a0, a1, (j + 1) / n)
        at = lambda q, t, z: (cx + q * math.cos(t), cy + q * math.sin(t), z)
        v = [at(q, t, zz) for t in (a, b) for q, zz in ((r0, z - SUNK), (r0, z + h), (r0 + .55, z + h), (r0 + .6, z + h - .15), ((r0 + r1) / 2, z + h + dome), (r1 - .6, z + h - .15), (r1 - .55, z + h), (r1, z + h), (r1, z - SUNK))]
        f = [((i, i + 1, i + 10, i + 9), mat, 0, None) for i in (0, 1, 2, 5, 6, 7)] + [((i, i + 1, i + 10, i + 9), top or TRIM, 0, None) for i in (3, 4)]
        ends = ([(tuple(reversed(range(9))), mat, 0, None)] if j == 0 else []) + ([(tuple(range(9, 18)), mat, 0, None)] if j == n - 1 else [])
        # (Closed for the count of its sides, open once laid.)
        k.put(v, [(c[::-1], m, g, uv) for c, m, g, uv in f] + [(c[::-1], m, g, uv) for c, m, g, uv in ends])
        if top is None:
            lit(k, LEAVES, 6, 7)


def flower(k, x, y, h, r):
    """The water garden: a pool in two rounds, slabs across it, in the middle five petals leaning in round a core of
    light, as high as a house; beds and benches in arcs round it."""
    n = k.by(28, 10, 8)
    if k.far:
        k.loft([(ring(x, y, 17, n), h - .1), (ring(x, y, 17, n), h + .5)], STONE, WATER, TRIM)
        only(k, -1)
        k.lathe([(5, h), (4.4, h + 9), (0, h + 17)], 5, SHELL, (x, y))
        return
    pool(k, ring(x, y, 17.5, n), h, .8, .45)
    kerb(k, ring(x, y, 9.4, n), h, .6, .80)
    k.loft([(ring(x, y, 8.8, n), h), (ring(x, y, 8.8, n), h + .62)], TRIM, WATER, TRIM)
    only(k, -1)
    k.lathe([(4.4, h), (4.4, h + .95), (4.0, h + 1.1)], n, [STONE, STONE], (x, y), top=STONE)
    less(k, -2)
    for i in range(5):
        a = i * TAU / 5 + .5
        t = (17.6, 14.2, 16.4, 12.6, 15.2)[i]
        claw(k, a, [(h + .9, 3.4, 3.0, 1.1), (h + 3.5, 4.3, 3.9, 1.2), (h + 7.0, 3.9, 3.4, .95), (h + t * .75, 2.7, 2.0, .6), (h + t, 1.5, .25, .15)], 5, (-.14, .14) if i % 2 == 0 else None, SHELL, steps=(9, 3, 2), c=(x, y))
    k.lathe([(1.1, h + 1), (1.3, h + 4), (.7, h + 9.5), (0, h + 11)], k.by(10, 5, 3), ENGINE, (x, y))
    less(k, -1)
    lit(k, CORE)
    if k.near:
        for i in range(10):
            # Slabs one crosses the water by.
            a = -2.75 + (0 if i < 5 else PI * .62)
            q = 10.3 + 1.75 * (i % 5)
            with k.at(x + q * math.cos(a), y + q * math.sin(a), h, a):
                k.box(-.72, .72, -1.5, 1.5, -SUNK, .47, STONE)
                less(k, 0)
        for i in range(12):
            a = TAU * i / 12
            k.box(x + 17.1 * math.cos(a) - .14, x + 17.1 * math.cos(a) + .14, y + 17.1 * math.sin(a) - .14, y + 17.1 * math.sin(a) + .14, h + .4, h + .5, LAMP)
    for i, (a0, a1) in enumerate(((.15, .85), (1.05, 1.85), (2.2, 2.95), (4.25, 4.9), (5.15, 5.95))):
        arc_bed(k, x, y, 20.8, 24.0, a0, a1, h, .62 + .12 * (i % 2), 9, r)
        for j in range(k.by(2, 1, 0)):
            a = lerp(a0, a1, (j + .5) / 2)
            tree(k, x + 22.4 * math.cos(a), y + 22.4 * math.sin(a), h + .8, r.uniform(1.9, 2.6), r, (0, 1, 0, 1)[(i + j) % 4])
        if k.near:
            for j in range(3):
                a, q = lerp(a0 + .06, a1 - .06, r.random()), r.uniform(21.8, 23.0)
                blob(k, x + q * math.cos(a), y + q * math.sin(a), h + .75, h + r.uniform(1.3, 1.9), r.uniform(.4, .7), 6, r)


def gallery(k, h, r):
    """Along the west: a house of glass in two storeys, open to the square, under three petals that overlap; seats and
    tables before it, a garden on its roof."""
    if k.far:
        k.loft([(rect(-50, -24, 10, 50), h - .3), (rect(-50, -24, 10, 50), h + 9), (rect(-50, -32, 14, 46), h + 14)], [BANDS, SHELL], SHELL, TRIM)
        return
    o = [(-49.6, 9), (-30, 9), (-25, 15), (-25, 43), (-30, 49.6), (-49.6, 49.6)]
    k.loft([(grown(o, -.2), h - SUNK), (grown(o, -.2), h + .32), (grown(o, -.6), h + .32), (grown(o, -.6), h + 5)], [STONE, STONE, STONE], ROOF, TRIM)
    less(k, -1, -2)
    slab(k, grown(o, 1.5), h + 4.7, h + 5.6, STONE, ROOF, .2, .7, True)
    up = [(-49.6, 14), (-36, 14), (-31, 19), (-31, 40), (-36, 45), (-49.6, 45)]
    k.loft([(up, h + 5.5), (up, h + 10)], BANDS, ROOF, TRIM)
    less(k, -1, -2)
    n = len(o)
    for i in range(4):
        # The front: rooms lit from end to end, posts before them.
        a, b = grown(o, -.55)[i], grown(o, -.55)[i + 1]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.3, h + .5, .1), (l - .6, 0, 0), (0, 4.0, 0), 4, i, (l - .6, 4.0), .1)
            less(k, *range(1, 6))
            m = max(1, round(l / 5.0))
            for j in range(m + 1 if k.near else 0):
                k.box(l * j / m - .09, l * j / m + .09, h + .3, h + 4.75, 0, .34, STONE)
                less(k, 0)
            for z, t in ((3.35, .10), (.95, .06)) if k.near else ():
                k.box(0, l, h + z, h + z + t, .1, .22, TRIM)
        a, b = up[i], up[i + 1]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.2, h + 6.3, .1), (l - .4, 0, 0), (0, 3.0, 0), 4, i + 3, (l - .4, 3.0), .1)
            less(k, *range(1, 6))
    q = grown(o, 1.0)
    for i in range(4):
        kerb_ = (q[i], q[i + 1])
        trail(k, *kerb_, h + 5.5, 1.5, r, .1) if i in (0, 2) else None
    if k.near:
        for i in range(9):
            blob(k, -28.2 + r.uniform(-.8, .8), 14 + 3.2 * i, h + 5.55, h + r.uniform(6.6, 7.8), r.uniform(.7, 1.2), 6, r)
    # Three petals, one over the other, that come out over the walk.
    for i, (y0, wide, up_, out) in enumerate(((17.5, 19, 10.6, -19.5), (30, 21, 12.4, -18.2), (42, 17, 10.0, -20.2))):
        m, w = k.by(12, 5, 2), k.by(7, 4, 2)
        v, f = [], []
        for side in (0, .22):
            for a in range(m + 1):
                t = a / m
                x, z = lerp(-50.4, out, t), h + up_ * (.80 + .42 * math.sin(PI * min(1, t * .78 + .12))) - 3.6 * t ** 4
                half = wide / 2 * (1 - .55 * t ** 2.2 - .18 * (1 - t) ** 2)
                for b in range(w + 1):
                    e = -1 + 2 * b / w
                    v.append((x + 1.4 * abs(e) ** 2 * -t, y0 + e * half + 1.5 * t * (i - 1), z - 2.4 * e * e * (1 - .3 * t) - side))
        W, S = w + 1, (m + 1) * (w + 1)
        mid = w // 2
        for a in range(m):
            for b in range(w):
                c = (a * W + b, (a + 1) * W + b, (a + 1) * W + b + 1, a * W + b + 1)
                uv = [(v[j][1], v[j][0]) for j in c]
                f.append((c, HULL if b == mid and k.near and i == 1 else SHELL, 1, uv))
                c = tuple(S + j for j in reversed(c))
                f.append((c, STONE, 1, [(v[j][1], v[j][0]) for j in c]))
        edge = [a * W for a in range(m + 1)] + [m * W + b for b in range(1, W)] + [a * W + w for a in reversed(range(m))] + [b for b in reversed(range(1, w))]
        f += [((edge[(j + 1) % len(edge)], edge[j], S + edge[j], S + edge[(j + 1) % len(edge)]), HULL if i == 1 else STONE, 0, None) for j in range(len(edge))]
        k.put(v, f)
        if k.near:
            for t in (-1, 1):
                x = -24.6
                k.bar((x, y0 + t * wide * .22, h + 5.4), (x + 1.0, y0 + t * wide * .26, h + up_ * 1.08), .3, .3, STONE)
            for j in range(4):
                x = -27 + 1.8 * j
                k.box(x - .5, x + .5, y0 - .08, y0 + .08, h + up_ * (1.10 - .03 * j) - .2 - .25 * j, h + up_ * (1.10 - .03 * j) - .08 - .25 * j, LAMP)
    if k.near:
        for y in (13, 19.5, 26, 39.5, 46):
            # Tables, their chairs, a lamp on each.
            x = -21.6 + r.uniform(-.4, .4)
            k.lathe([(.62, h + .72), (.62, h + .77)], 8, STONE, (x, y))
            k.box(x - .05, x + .05, y - .05, y + .05, h - .02, h + .73, TRIM)
            less(k, 0, 1)
            k.box(x - .06, x + .06, y - .06, y + .06, h + .77, h + .98, LAMP)
            for a in (.3, 2.4, 4.4):
                with k.at(x + 1.05 * math.cos(a), y + 1.05 * math.sin(a), h, a):
                    k.box(-.21, .21, -.21, .21, .41, .46, HULL)
                    k.box(.17, .21, -.21, .21, .46, .88, HULL)
                    less(k, 0)
                    k.box(-.03, .03, -.03, .03, -.02, .42, TRIM)
                    less(k, 0, 1)


def bench(k, a, b, h, w=.55):
    """A seat from a to b: a block of composite that hovers, slats on it, light under it."""
    l = math.dist(a, b)
    with k.wall(a, b):
        k.box(.25, l - .25, h - .02, h + .30, -w * .3, w * .3, TRIM)
        less(k, 2)
        k.box(0, l, h + .28, h + .40, -w / 2, w / 2, STONE)
        for i in range(3):
            k.box(.05, l - .05, h + .39, h + .45, -w / 2 + .03 + w * i / 3, -w / 2 + w * (i + 1) / 3 - .02, MACHINE)
            less(k, 2)
        k.box(.3, l - .3, h + .20, h + .25, w * .3, w * .3 + .03, LAMP)


def wood(k, h, r):
    """The south-west: a wood in raised beds with cut corners, narrow ways between them, seats along their kerbs, a
    figure of light in a clearing."""
    beds = [([(-49.4, -49.4), (-37, -49.4), (-34, -45), (-34, -36), (-39, -32), (-49.4, -32)], .75, 5), ([(-31, -49.4), (-19.4, -49.4), (-19.4, -39), (-24, -35), (-31, -38)], .55, 3), ([(-49.4, -29), (-40, -29), (-36.5, -25), (-36.5, -20), (-49.4, -20)], .55, 3), ([(-33, -27), (-27, -31.5), (-19.4, -31.5), (-19.4, -20), (-33, -20)], .75, 4)]
    for i, (o, up, n) in enumerate(beds):
        if k.far:
            carpet(k, o, h, LEAVES, thick=2.6 if i % 2 == 0 else 5.0)
            continue
        slab(k, o, h - .1, h + up, STONE, STONE, .08, .0)
        g = grown(o, -.62)
        k.loft([(g, h + up - .1), (grown(g, -.8), h + up + .3), (grown(g, -2.6), h + up + .55)], TRIM, TRIM, TRIM)
        lit(k, LEAVES)
        less(k, -2)
        grove(k, g, h + up + .1, n, r, (2.4, 3.6), None, .45)
        if k.near:
            x0, x1, y0, y1 = box_of(g)
            for _ in range(4):
                x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.45, .95)
                if inside(g, x, y, s * .6):
                    blob(k, x, y, h + up + .05, h + up + s * 1.7, s, 5, r)
            for j in range(len(o)):
                a, b = o[j], o[(j + 1) % len(o)]
                if math.dist(a, b) > 6 and abs(a[0]) < 49 or math.dist(a, b) > 6 and abs(b[0]) < 49 and abs(b[1]) < 49:
                    with k.wall(a, b):
                        tube(k, (.4, h + .10, .05), (math.dist(a, b) - .4, h + .10, .05), .035, WARM)
    if not k.near:
        return
    bench(k, (-33.2, -36.2), (-31.6, -39.8), h)
    bench(k, (-38.2, -30.8), (-34.4, -34.2), h)
    bench(k, (-26.0, -34.0), (-22.0, -34.0), h)
    # The figure: a ring that stands on its edge, a panel of light in it.
    with k.at(-35.0, -29.5, 0, .8):
        k.lathe([(1.5, h - .05), (1.5, h + .30), (1.1, h + .45)], 10, STONE)
        less(k, -2)
        m = 18
        for i in range(m):
            a, b = TAU * i / m, TAU * (i + 1) / m
            k.bar((0, 1.7 * math.cos(a), h + 2.35 + 1.7 * math.sin(a)), (0, 1.7 * math.cos(b), h + 2.35 + 1.7 * math.sin(b)), .34, .22, SHELL)
            less(k, 0, 1)
        holo(k, (.06, -1.15, h + 1.2), (0, 2.3, 0), (0, 0, 2.3), 1)


def ground(k, h, r):
    """The south-east: a sports ground a hand's breadth lower than its kerb, seats in steps along it under a slanting
    leaf, a panel of light over them; a kiosk, beds towards the rail."""
    x0, x1, y0, y1 = 6.0, 38.0, -39.5, -21.5
    carpet(k, rect(x0, x1, y0, y1), h, FIELD + 0, True, .05, STONE if not k.far else None)
    if k.far:
        k.box(4, 40, -50, -42, h - .3, h + 5, STONE, STONE)
        return
    # The seats: four steps, their fronts open, a wall behind.
    for i in range(4):
        k.box(4, 40, -50 + 0, -42.2 - 1.55 * i, h + .45 * i - (SUNK if i == 0 else 0), h + .45 * (i + 1), STONE, STONE)
        less(k, 0, 4)
        if k.near:
            for j in range(4):
                a = 5 + 8.8 * j
                k.box(a, a + 7.6, -43.0 - 1.55 * i, -42.5 - 1.55 * i, h + .45 * (i + 1) - .02, h + .45 * (i + 1) + .06, MACHINE)
                less(k, 0)
            k.box(4.4, 39.6, -42.21 - 1.55 * i, -42.17 - 1.55 * i, h + .45 * i + .05, h + .45 * i + .12, LAMP)
    k.box(4, 40, -50.6, -49.4, h - SUNK, h + 3.2, PLATES, STONE)
    less(k, 0)
    # The leaf over them.
    v = []
    m = k.by(12, 5, 2)
    for side in (0, .3):
        for i in range(m + 1):
            t = i / m
            x, a = lerp(2.5, 41.5, t), math.sin(PI * (t * .8 + .1))
            v += [(x, -51.0, h + 4.4 + 1.6 * a - side), (x, -46.5, h + 5.3 + 2.2 * a - side * .9), (x, -44.0 + 2.6 * a, h + 5.2 + 1.7 * a - side * .4)]
    S, f = 3 * (m + 1), []
    for i in range(m):
        for j in range(2):
            c = (3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j)
            f.append((c, SHELL, 1, [(v[q][0], v[q][1]) for q in c]))
            c = tuple(S + q for q in reversed(c))
            f.append((c, STONE, 1, [(v[q][0], v[q][1]) for q in c]))
        for j, t in ((0, 1), (2, -1)):
            c = (3 * i + j, S + 3 * i + j, S + 3 * i + 3 + j, 3 * i + 3 + j)
            f.append((c[::t], HULL, 0, None))
    for i, t in ((0, 1), (m, -1)):
        c = (3 * i, 3 * i + 1, 3 * i + 2, S + 3 * i + 2, S + 3 * i + 1, S + 3 * i)
        f.append((c[::t], HULL, 0, None))
    k.put(v, f)
    for i in range(k.by(5, 3, 0)):
        x = lerp(6, 38, i / k.by(4, 2, 1))
        a = math.sin(PI * ((x - 2.5) / 39 * .8 + .1))
        k.bar((x, -49.9, h + 3.1), (x, -47.6, h + 5.0 + 2.0 * a), .35, .35, STONE)
    if k.near:
        # The net round the ground, its posts; goals.
        for a, b in (((x0 - .8, y0 - .6), (x0 - .8, y1 + .8)), ((x0 - .8, y1 + .8), (x1 + .8, y1 + .8)), ((x1 + .8, y1 + .8), (x1 + .8, y0 - .6))):
            l = math.dist(a, b)
            with k.wall(a, b):
                gap = (l * .42, l * .58) if a[1] == b[1] else (l, l)
                for u, w in ((0, gap[0]), (gap[1], l)):
                    if w - u < 1:
                        continue
                    for z in (.5, 1.1, 2.4):
                        k.box(u, w, h + z, h + z + .05, -.03, .03, TRIM)
                        less(k, 0)
                    n = max(1, round((w - u) / 3))
                    for i in range(n + 1):
                        q = lerp(u, w, i / n)
                        k.box(q - .04, q + .04, h - .02, h + 2.5, -.05, .05, TRIM)
                        less(k, 2)
        for x, t in ((x0 + 1.2, 1), (x1 - 1.2, -1)):
            for y in (-32.2, -28.8):
                k.box(x - .06, x + .06, y - .06, y + .06, h, h + 2.4, HULL)
            k.box(x - .06, x + .06, -32.2, -28.8, h + 2.38, h + 2.5, HULL)
        for x in (x0 - .8, x1 + .8):
            for y in (y0 + 1, y1 - 1):
                k.loft([(square(x, y, .30), h - .05), (square(x, y, .16), h + 8.6)], TRIM)
                k.box(x - .8, x + .8, y - .25, y + .25, h + 8.5, h + 8.75, LAMP)
        board(k, (15, -46.9, h + 9.6), (14, 0, 0), (0, 0, 5.2), 3, 2, (7, 2.6), .12, True)
        for x in (15.2, 28.8):
            k.box(x - .12, x + .12, -47.2, -46.95, h + 6.4, h + 14.8, TRIM)
    else:
        board(k, (15, -46.9, h + 9.6), (14, 0, 0), (0, 0, 5.2), 3, 2, (7, 2.6), .12, True)
    # The kiosk, near the crossing.
    o = [(42.6, -24), (47.6, -26.5), (50.2, -22), (49, -18.6), (43.6, -18.6)]
    k.loft([(grown(o, -.5), h - SUNK), (grown(o, -.5), h + 3.0)], PLATES, TRIM, TRIM)
    less(k, -1, -2)
    slab(k, grown(o, .9), h + 2.9, h + 3.5, STONE, ROOF, .15, .5, True)
    for i in (0, 3, 4):
        g = grown(o, -.5)
        a, b = g[i], g[(i + 1) % 5]
        l = math.dist(a, b)
        with k.wall(a, b):
            board(k, (.25, h + 1.0, .06), (l - .5, 0, 0), (0, 1.75, 0), 4, 2 + i, (l - .5, 1.75), .06)
            less(k, *range(1, 6))
            if k.near:
                k.box(.15, l - .15, h + .92, h + 1.0, 0, .55, STONE)
                if i == 3:
                    board(k, (.4, h + 3.55, .9), (l - .8, 0, 0), (0, .8, 0), 1, AMBER, (round(l), 1), .12, True)
    for o in ([(43.4, -49.4), (49.4, -49.4), (49.4, -30), (46.4, -30), (43.4, -34)], [(-1.6, -49.4), (1.8, -49.4), (1.8, -27), (-1.6, -23.5)]):
        bed(k, o, h, r, .6, 2, 7, (1.9, 2.6), None)


def guard(k, h, e, gates):
    """The rail over the void: sheets of glass between posts of composite, light under its hand rail; an opening on
    each side, never in the middle."""
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            y, up = -e + .5, h + .01 * q
            for a, b in ((-e + .3, at - 7), (at + 7, e - .3)):
                k.box(a, b, y - .32, y + .32, h - SUNK, up + .24, STONE)
                less(k, 0)
                k.box(a, b, y - .07, y + .07, up + 1.08, up + 1.16, TRIM)
                if k.near:
                    k.box(a, b, y + .03, y + .06, up + 1.03, up + 1.08, LAMP)
                    n = max(2, round((b - a) / 5.6))
                    for i in range(n + 1):
                        x = lerp(a + .1, b - .1, i / n)
                        k.loft([(rect(x - .06, x + .06, y - .24, y + .10), up + .20), (rect(x - .05, x + .05, y - .08, y + .06), up + 1.09)], STONE)
                        less(k, -1, -2)
                        if i < n:
                            k.box(x + .12, x + (b - a) / n - .12, y - .012, y + .012, up + .34, up + .98, MACHINE)
                            less(k, 0, 3, 5)
            for x in (at - 7, at + 7):
                # Two leaves of composite mark each opening.
                k.loft([(rect(x - .5, x + .5, y - .55, y + .55), h - SUNK), (rect(x - .42, x + .42, y - .5, y + .3), h + 2.2), (rect(x - .2, x + .2, y - .5, y - .2), h + 3.4)], [STONE, HULL], HULL, TRIM)
                less(k, -2)
                tube(k, (x, y + .56, h + .3), (x, y + .36, h + 2.0), .05, CYAN)


def about(k, h, r):
    """What stands and who walks about: seats along the walks, panels that tell the way, low lamps, lamps in arches
    over the way north; people."""
    for y in (9, 18, 27, 36, 45):
        way = curve([(-16.0, y, h - .05), (-15.6, y, h + 3.4), (-13.2, y, h + 6.2), (-9.4, y, h + 7.0), (-6.6, y, h + 6.5)], 9)
        k.beam(way, .22, [lerp(.62, .14, j / 9) for j in range(10)], SHELL, (0, 1, 0))
        k.box(-10.6, -7.0, y - .06, y + .06, h + 6.60, h + 6.66, LAMP)
        k.box(-16.5, -15.5, y - .35, y + .35, h - SUNK, h + .42, STONE)
        less(k, 0)
    for a, b in (((-1.6, 6.2), (-1.6, 10.6)), ((-1.6, 42), (-1.6, 46.4)), ((4, 5.0), (9, 5.0)), ((40, 5.0), (45, 5.0)), ((-24, 4.9), (-20, 4.9)), ((-30, -18.4), (-25, -18.4)), ((10, -19.4), (15, -19.4)), ((28, -19.4), (33, -19.4))):
        bench(k, a, b, h)
    for i, (x, y, t) in enumerate(((-17.8, 5.6, .6), (-1.9, -18.9, -2.4), (40.8, 3.9, 0), (-40, 5.8, 0))):
        with k.at(x, y, h, t):
            k.loft([(rect(-.55, .55, -.16, .16), -SUNK), (rect(-.45, .45, -.07, .07), 2.5)], STONE, HULL)
            less(k, -2)
            for turn in (0, PI):
                with k.at(turn=turn):
                    board(k, (-.36, -.20, .95), (.72, 0, 0), (0, .07, 1.25), 3 if i % 2 else 2, (2, CYAN, 5, WARM)[i], ((1, 1.7), (3, 5))[i % 2 == 0], .04)
                    less(k, *range(1, 6))
    for x, y in ((8, 47), (47.6, 40), (46, 8.6), (3, 12)):
        # A tree in a tub that leans.
        k.lathe([(.7, h - .05), (1.15, h + .75), (1.0, h + .75), (.95, h + .62)], 9, [STONE, STONE, STONE], (x, y))
        less(k, -2)
        lit(k, LEAVES, -1)
        tree(k, x, y, h + .6, r.uniform(1.2, 1.7), r, 0)
    crowd = [(r.uniform(-14, -5), r.uniform(-48, 50)) for _ in range(5)] + [(r.uniform(-48, 48), r.uniform(-14.5, 1.5)) for _ in range(5)] + [(r.uniform(-23.5, -18.6), r.uniform(9, 48)) for _ in range(4)] + [(r.uniform(4, 40), r.uniform(-20.4, -18)) for _ in range(3)]
    crowd += [(24 + 18.9 * math.cos(a), 27 + 18.9 * math.sin(a)) for a in (1.9, 2.1, 4.6)] + [(r.uniform(8, 36), r.uniform(-38, -23)) for _ in range(3)]
    for x, y in crowd:
        someone(k, x, y, h, r.uniform(0, TAU), r)
    for _ in range(3):
        i = r.randrange(4)
        someone(k, r.uniform(6, 38), -43.0 - 1.55 * i, h + .45 * (i + 1) - .55, PI / 2, r)


# ---- The crust: terraces over streets like gorges ----

def court(k, p, s):
    """Four wings, no two of a height, round a garden deep between them: a sports ground on the highest, a pad and a
    pool, a wood, a roof in teeth; ways from one to the next over the garden."""
    r, t = random.Random(s * 7 + 1), 90.0
    o = cut(-51.2, 51.2, -51.2, 51.2, 10, 14, 6, 12)
    gorge(k, o, 34, t, 0, body=True)
    west, north, east, south = [(-53, -43), (-44, -53), (-23, -53), (-19, -48), (-19, 24), (-24, 29), (-53, 29)], cut(-53, 20, 32, 53, 0, 4, 0, 9), cut(23, 53, -14, 53, 5, 0, 5, 0), [(-16, -53), (40, -53), (53, -40), (53, -17), (-10, -17), (-16, -23)]
    wing(k, west, 34, 66, 0, r=r, trails=(3, 4))
    wing(k, north, 34, 74, 3, r=r, trails=(0,))
    wing(k, east, 34, 61, 1, r=r, trails=(1,))
    wing(k, south, 34, 70, 0, r=r, trails=(4,))
    with laid(k):
        street(k, o, 6, 32, r, 4)
        # The garden, thirty metres down.
        bed(k, cut(-15, 19, -13, 26, 6), 34, r, 1.0, 9, 6, (3.2, 4.8))
        # West: beds on both sides of a path.
        bed(k, [(-51, -40), (-44, -49), (-38, -49), (-38, -8), (-51, 0)], 66, r, 1.0, 13, 5, (2.2, 3.6))
        bed(k, [(-33, -30), (-22.5, -38), (-22.5, 20), (-33, 12)], 66, r, 1.0, 10, 4, (2.0, 3.2))
        if not k.far:
            pavilion(k, cut(-51, -36, 8, 25, 0, 4, 0, 0), 66, 5.5, r)
            aerials(k, -48, 22, 71.5, 15, r)
        # North: the ground.
        field(k, -20, 42.6, 42, 17, 74.1)
        if not k.far:
            tilted(k, cut(6, 18.5, 34, 51, 2.5), 74, lambda x, y: 78 + (y - 34) * .30, STONE, PLATES, .5)
            machine(k, -47.5, 47, 74, 2.2, r)
        # East: a pad over the street, a pool.
        pad(k, 39, 2, 68, 11.5, 0, 7.0)
        pool(k, cut(28, 49, 22, 48, 5, 0, 5, 0), 61, .9, .8)
        if k.near:
            for i in range(3):
                bed(k, [(28 + 7.4 * i, 15.6), (33.5 + 7.4 * i, 15.6), (33.5 + 7.4 * i, 19.4), (28 + 7.4 * i, 19.4)], 61, r, .7, 1, 2, (1.6, 2.2))
            crane(k, 27, -9, 61, 14, 15, .6, r)
        # South: teeth of light, a slab that rises.
        sheds(k, (-12, 14, -50, -22), 70, 3.4, 6, 1)
        tilted(k, [(20, -51), (38, -51), (51, -38), (51, -28), (20, -28)], 69.9, lambda x, y: 73 + (x - 20) * .26, STONE, PLATES, .9)
        if not k.far:
            bed(k, rect(20, 50.5, -25.6, -20), 70, r, .8, 6, 4, (1.6, 2.4))
            tube(k, (20, -28.0, 71.2), (50.5, -28.0, 71.2), k.by(.12, .2, .3), AMBER)
            walkway(k, (-20, 14), (24, 18), 60, 4.5, CYAN)
            walkway(k, (4, 33), (6, -18), 68, 4.0, WARM)
            for q, z in ((west, 66), (north, 74), (east, 61), (south, 70)):
                life(k, q, z, r, 26)
            with k.wall((14, -51.5), (40, -51.5)):
                holo(k, (4, 40, 2.5), (15, 0, 0), (0, 20, 0), 0)


def terrace(k, p, s):
    """Five plates in steps from the south to the north, their edges askew, storeys of glass under each: turf at the
    foot, a long pool, gardens that hang over, at the top a house under a leaf."""
    r, t = random.Random(s * 5 + 2), 100.0
    o = cut(-51.2, 51.2, -51.2, 51.2, 12, 6, 10, 6)
    gorge(k, o, 44, t, 1, body=True)
    lines = [(-22, -29), (-6, -15), (10, 3), (27, 20)]
    tops = (52, 60, 69, 78)
    # (The step in its front makes it hollow: two plates, one behind the other.)
    for i, z in enumerate(tops):
        a, b = lines[i]
        base = 43.8 if i == 0 else tops[i - 1] - .3
        back = 53 - .25 * i
        left, right = [(-back, a), (-14, a), (-8, a + 6), (-8, back), (-back + 6, back), (-back, back - 6)], [(-7.4, b + 5), (-1.4, b), (back, b), (back, back - 10), (back - 10, back), (-7.4, back)]
        wing(k, left, base, z + .25, (2, 2, 1, 2)[i], r=r, trails=(0,), rim=i == 3)
        wing(k, right, base, z, (2, 1, 2, 2)[i], r=r, trails=(1,), rim=i == 3)
    with laid(k):
        street(k, o, 6, 40, r, 4)
        field(k, 15, -41.5, 46, 21, 44.1)
        bed(k, [(-51, -40), (-41, -51), (-16, -51), (-16, -26), (-51, -26)], 44, r, .9, 14, 6, (2.2, 3.6))
        pool(k, rect(2, 50, -24, -19), 52, .7, .7)
        bed(k, rect(-51, -18, -18.5, -11), 52.25, r, .8, 8, 4, (1.8, 2.8))
        bed(k, rect(2, 30, -10, -2.5), 60, r, .8, 7, 4, (1.8, 2.8))
        if not k.far:
            bed(k, rect(-50, -24, -2, 6), 60.25, r, .8, 6, 4, (1.8, 2.8))
        pad(k, 40, 11.5, 70.6, 7.4, 1)
        if not k.far:
            bed(k, rect(2, 30, 8, 16), 69, r, .8, 6, 4, (1.8, 2.8))
        bed(k, rect(-50, -14, 14.5, 23), 69.25, r, .8, 8, 4, (1.8, 2.8))
        # The house at the top, a leaf over it.
        pavilion(k, cut(-4, 30, 28, 48, 5, 5, 0, 0), 78, 7.5, r, PLATES, 2.2, BANDS)
        pool(k, cut(34, 49, 24, 40, 0, 3, 0, 0), 78, .7, .7)
        blade(k, [(78, 12, 50.5, 34, 3.4), (86, 13, 50.2, 24, 2.6), (93, 15, 49.6, 11, 1.6), (98.6, 17.5, 49.2, 1.5, .8)], -PI / 2, 6, (-.12, .12), steps=(8, 4, 1))
        bed(k, rect(-48, -14, 31, 48), 78.25, r, .8, 12, 6, (2.0, 3.0), afar=3)
        if not k.far:
            machine(k, 45, 46, 78, 2.0, r)
            for i in range(3):
                steps_up(k, ((-4.6, 1.0, -4.6)[i], lines[i][0] + (-6, -8, -5)[i] - 1), ((-4.6, 1.0, -4.6)[i], lines[i][0] + (5, 0, 5)[i]), 3.0, (44, 52, 60)[i], tops[i])
            life(k, o, 44, r, 14)
            for i, z in enumerate(tops):
                life(k, rect(-51, -10, lines[i][0] + 1, lines[i + 1][0] if i < 3 else 50), z + .25, r, 12)
                life(k, rect(-1, 51, lines[i][1] + 1, lines[i + 1][1] if i < 3 else 51), z, r, 16)
            with k.wall((51.4, -10), (51.4, 20)):
                holo(k, (6, 34, 2.0), (13, 0, 0), (0, 16, 0), 1)


def dome(k, x, y, z, R, r, open_=.0, which=0):
    """A dome of shell between ribs, a belt of light at its foot, an eye at the top."""
    n = k.by(20, 10, 6)
    m = k.by(5, 3, 2)
    prof = [(R * 1.05, z - SUNK), (R * 1.05, z + R * .16)] + [(R * math.cos(PI / 2 * j / m * .86), z + R * .16 + R * .78 * math.sin(PI / 2 * j / m * .86)) for j in range(m + 1)]
    k.lathe(prof, n, [STONE, STONE] + [SHELL] * m, (x, y), top=WATER if not k.far else SHELL, flags=(0, 0, 1))
    less(k, -2)
    if k.far:
        return
    halo(k, R * 1.05, z + R * .10, n, k.by(.2, .3, .4), (WARM, CYAN, AMBER)[which], (x, y))
    if k.near:
        for i in range(10):
            a = TAU * i / 10
            k.beam([(x + (q_ + .15) * math.cos(a), y + (q_ + .15) * math.sin(a), h + .1) for q_, h in prof[2:]], .5, .6, STONE, (-math.sin(a), math.cos(a), 0))


def hoop_of(k, x, y, z, R, q, n, mat=SHELL, colour=CYAN, up=False):
    """A great ring laid level (or standing: up), a line of light round its inner side."""
    n = k.by(n, max(8, n // 2), 5)
    m = k.by(6, 4, 3)
    f = lambda e, d=0: (R + (q + d) * math.cos(e), (q + d) * math.sin(e))
    base = k.at(x, y, z) if not up else k.frame(Matrix.Translation((x, y, z)) @ Matrix.Rotation(PI / 2, 4, "X"))
    with base:
        k.hoop([f(TAU * j / m) for j in range(m)], n, mat)
        if not k.far:
            for i in range(n):
                a, b = TAU * i / n, TAU * (i + 1) / n
                c = R - q * 1.02
                tube(k, (c * math.cos(a), c * math.sin(a), 0), (c * math.cos(b), c * math.sin(b), 0), q * .16, colour)


def tank(k, x, y, z, R, h, r, mat=SHELL, band=HULL):
    """A tank with a round head, a belt of paint, its ladder."""
    n = k.by(14, 7, 5)
    k.lathe([(R, z - SUNK), (R, z + h * .62), (R, z + h * .74), (R, z + h * .84), (R * .72, z + h * .96), (0, z + h)] if k.near else [(R, z - SUNK), (R, z + h * .85), (0, z + h)], n, [mat, band, mat, mat, mat] if k.near else mat, (x, y))
    less(k, -1)
    if k.near:
        k.box(x + R - .1, x + R + .5, y - .4, y + .4, z, z + h * .9, TRIM)
        less(k, 0)


def works(k, p, s):
    """Clean industry: a dome over a hall, a ring of light on three legs, tanks in a row with their belts of paint, a
    hangar whose mouths look on the street, a crane."""
    r, t = random.Random(s * 3 + 4), 85.0
    o = cut(-51.2, 51.2, -51.2, 51.2, 6, 16, 6, 16)
    gorge(k, o, 48, t, 2, body=True)
    hall = cut(-53, 4, -53, 0, 6, 8, 8, 0)
    wing(k, hall, 47.8, 60, 1, r=r)
    wing(k, cut(10, 53, 8, 53, 6, 0, 6, 0), 47.8, 64, 2, r=r, trails=(0,))
    with laid(k):
        street(k, o, 6, 40, r, 4, (AMBER, CYAN))
        dome(k, -25, -27, 60, 19, r)
        # The ring, over a pit of light.
        hoop_of(k, 29, -24, 66, 15.5, 3.0, 28, SHELL, CYAN)
        heart(k, 5.5, 48, 74, 1, 10, (29, -24), cage=True)
        for i in range(k.by(3, 3, 0)):
            a = i * TAU / 3 + .5
            k.bar((29 + 20 * math.cos(a), -24 + 20 * math.sin(a), 47.9), (29 + 16.5 * math.cos(a), -24 + 16.5 * math.sin(a), 65), 2.4, 2.4, STONE)
        if k.near:
            hoop_of(k, 29, -24, 57, 11, .7, 18, TRIM, AMBER)
            for i in range(6):
                a = i * TAU / 6 + .2
                k.pipe([(29 + 6 * math.cos(a), -24 + 6 * math.sin(a), 49), (29 + 13 * math.cos(a), -24 + 13 * math.sin(a), 49), (29 + 13 * math.cos(a), -24 + 13 * math.sin(a), 63.5)], .5, 6, (HULL, SHELL)[i % 2])
                less(k, -1, -2)
        for i in range(4):
            tank(k, -46 + 12.4 * i, 44, 48, 5.2, 17 + 3 * (i % 2), r)
        if not k.far:
            for i in range(k.by(3, 1, 0)):
                k.pipe([(-50, 34 + 1.7 * i, 50.5), (6, 34 + 1.7 * i, 50.5), (6, 34 + 1.7 * i, 47)], .55, k.by(7, 4, 3), (HULL, SHELL, TRIM)[i])
                less(k, -1, -2)
            bed(k, cut(-51, -2, 6, 28, 3), 48, r, .8, 12, 6, (2.0, 3.2))
        crane(k, 6, 28, 48, 28, 26, 2.4, r)
        pad(k, 32, 25, 68.5, 12, 2, 4.4)
        if not k.far:
            sheds(k, (18, 50, 41, 51), 64, 2.8, 3, 2)
            for q, z in ((o, 48), (hall, 60), (cut(10, 53, 8, 53, 6, 0, 6, 0), 64)):
                life(k, q, z, r, 22)
            with k.wall((-46, -51.4), (-4, -51.4)):
                mouth(k, 5, 19, 50.5, 57, r, 1.2, 4 - 3.1)
                mouth(k, 23, 37, 50.5, 57, r, 1.2, 4 - 3.1)


def vault(k, x0, x1, y, w, z, r, which=0, ribs=9):
    """A long vault along x: its flanks of glass, lit by its gardens, its back of shell, ribs of composite over it."""
    n = k.by(10, 6, 4)
    taken(k, x0, x1, y - w / 2, y + w / 2, z)
    with k.at(0, y):
        k.barrel(x0, x1, w, z - SUNK, z + 1.0, w * .44, STONE, SHELL, STONE, n)
        s = k.heaps[k.into][-1]
        low = [i for i, q in enumerate(s.f) if q[2] == 1]
        if not k.far:
            lit(k, INSIDE + which, *(low[:k.by(3, 2, 0)] + low[len(low) - k.by(3, 2, 0):]))
            for x, a, b in ((x0 - .02, .36 * w, -.36 * w), (x1 + .02, -.36 * w, .36 * w)):
                board(k, (x, a, z + .8), (0, b - a, 0), (0, 0, w * .26), 4, which, (.72 * w, w * .26), .2)
                less(k, *range(1, 6))
        m = k.by(ribs, 4, 0)
        for i in range(m):
            x = lerp(x0 + .3, x1 - .3, i / max(1, m - 1))
            q = k.by(10, 5, 1)
            k.beam([(x, (w / 2 + .15) * math.cos(PI * j / q), z + 1.0 + (w * .44 + .15) * math.sin(PI * j / q)) for j in range(q + 1)], .7, .7, STONE, (1, 0, 0))
        if k.near:
            for t in (-1, 1):
                a = PI * .3
                k.box(x0, x1, t * (w / 2) * math.cos(a) - .2, t * (w / 2) * math.cos(a) + .2, z + 1 + w * .44 * math.sin(a) - .05, z + 1.4 + w * .44 * math.sin(a), STONE)


def vaults(k, p, s):
    """Three long vaults full of gardens side by side, unlike in length; between them a canal, planted on both banks;
    storeys of glass that step down to it."""
    r, t = random.Random(s * 9 + 5), 95.0
    o = cut(-51.2, 51.2, -51.2, 51.2, 6, 6, 16, 8)
    gorge(k, o, 46, t, 3, body=True)
    south, north, mid = cut(-53, 53, -53, -14, 8, 4, 6, 3), cut(-53, 40, 14, 53, 3, 8, 14, 4), cut(-53, -30, -13, 13, 0, 3, 3, 0)
    wing(k, south, 45.8, 62, 2, r=r, trails=(4,))
    wing(k, north, 45.8, 68, 0, r=r, trails=(1,))
    wing(k, mid, 45.8, 55, 1, r=r)
    with laid(k):
        street(k, o, 6, 40, r, 4, (WARM, GREEN))
        vault(k, -47, 34, -27, 21, 62, r, 1, 11)
        vault(k, -49, 22, 28, 24, 68, r, 3, 11)
        vault(k, -12, 47, -45, 11, 62, r, 5, 8)
        pool(k, cut(-27, 49, -5, 5, 4, 4, 4, 4), 46, 1.0, .8)
        for y0, y1 in ((-11, -6.5), (6.5, 11)):
            bed(k, rect(-26, 22, y0, y1), 46, r, .8, 9, 8, (1.8, 2.6))
        bed(k, [(26, 17), (37, 17), (37, 40), (28, 48), (26, 48)], 68, r, .9, 9, 6, (2.0, 3.0))
        pad(k, 44, -24, 65.5, 7.5, 1, 3.4)
        if not k.far:
            for i, x in enumerate((-18, 6, 30)):
                walkway(k, (x, 14), (x, -14), 57, 3.6, (GREEN, WARM, CYAN)[i])
            pavilion(k, cut(-51, -34, -10, 10, 0, 3, 3, 0), 55, 5, r, garden=3)
            aerials(k, 24.4, 20, 68, 20, r)
            machine(k, 37, -34, 62, 1.8, r)
            for q, z, n in ((south, 62, 18), (north, 68, 14), (o, 46, 22)):
                life(k, q, z, r, n)
            with k.wall((-20, -51.4), (20, -51.4)):
                holo(k, (12, 24, 2.2), (17, 0, 0), (0, 17, 0), 3)


# ---- Towers: monuments; the crust hides them to about 90 m ----

def link(k, a, b, z0, z1, w, h, mat=BANDS, line=WARM):
    """A bridge of rooms between two bodies, high up: from a at z0 to b at z1."""
    l = math.dist(a, b)
    with k.wall(a, b):
        v = [(0, z0, -w * .35), (l, z1, -w * .35), (l, z1, w * .35), (0, z0, w * .35), (0, z0 + h * .3, -w / 2), (l, z1 + h * .3, -w / 2), (l, z1 + h * .3, w / 2), (0, z0 + h * .3, w / 2), (0, z0 + h, -w * .4), (l, z1 + h, -w * .4), (l, z1 + h, w * .4), (0, z0 + h, w * .4)]
        k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 6, 7), STONE, 0, None), ((1, 0, 4, 5), STONE, 0, None), ((7, 6, 10, 11), mat, 0, None), ((5, 4, 8, 9), mat, 0, None), ((11, 10, 9, 8), STONE, 0, None)])
        if not k.far:
            tube(k, (0, z0 + .3, w * .37), (l, z1 + .3, w * .37), k.by(.3, .45, .6), line)


def tufts(k, cx, cy, r0, r1, z, r, n, size=(2.4, 4.2)):
    """Trees in a ring, on a terrace of a tower."""
    m = k.by(n, max(2, n // 5), 0)
    for i in range(m):
        a, q = TAU * (i + r.uniform(-.3, .3)) / m, r.uniform(r0, r1)
        tree(k, cx + q * math.cos(a), cy + q * math.sin(a), z, r.uniform(*size), r)


def deco(k, p, s):
    """Four claws that lean in round a core of light, no two of a height, an ochre stripe from the foot to the tip of
    two of them; at their foot a drum with its park."""
    r, t = random.Random(s * 11 + 3), 900.0
    drum(k, 84, 96, t, r, trees=34, inner=62)
    talls, ways = (900, 806, 866, 748), []
    for i, h in enumerate(talls):
        a = i * PI / 2 + .42
        f = h / 900
        way = [(20, 79, 84, 30), (110 * f, 79, 84, 31), (210 * f, 70, 73, 27), (340 * f, 58, 58, 22), (500 * f, 49, 43, 17), (680 * f, 42, 28, 12), (820 * f, 36.5, 14, 7), (h - 1, 32, 1.5, 2.0)]
        slits = [(-.62, COLD, 170, h * .62), (.45, WARM, 120, h * .5)] if i % 2 == 0 else [(.3, COLD, 200, h * .7), (-.2, WARM, 130, h * .45)]
        ways.append(claw(k, a, way, 9, (-.16, .10) if i in (0, 2) else None, BANDS, slits=slits if not k.far else slits[: i % 2], armour=(r, 16, 125, h * .72)))
    heart(k, 23, 90, 430, 0, 14)
    with laid(k):
        k.mast(0, 0, 438, 1.4, 60, 5)
        if k.far:
            return
        for i, z in enumerate((190, 262, 338, 402)):
            for j in range(4):
                if (i + j) % 2 == 0 or k.near and i in (0, 2):
                    a = j * PI / 2 + .42
                    q = lerp(60, 36, i / 3)
                    link(k, (20 * math.cos(a), 20 * math.sin(a)), (q * math.cos(a), q * math.sin(a)), z, z, 9, 8, line=(WARM, CYAN)[i % 2])
        # Decks round the core, with trees.
        for z in (228, 372):
            k.lathe([(24, z - 4), (34, z), (34, z + 1.6)], k.by(20, 10, 4), [STONE, STONE], top=ROOF)
            tufts(k, 0, 0, 29, 34, z + 1.6, r, 12)
        for i in range(4):
            a = i * PI / 2 + .42 + PI / 4
            pad(k, 70 * math.cos(a), 70 * math.sin(a), 103, 9.5, i % 2 * 2, 7.5)
        for i, h in enumerate(talls if k.near else ()):
            a = i * PI / 2 + .42
            for j in range(3):
                # Doors of hangars in the backs of the claws, a ledge under each.
                z = lerp(150, h * .55, j / 2) + 14 * i
                R, w, _ = ways[i](z)
                e = .42 * (1 if j % 2 else -1)
                q, y = R - .34 * w / 2 * e * e, e * w / 2
                n = a + math.atan(.34 * 2 * e)
                x, y = q * math.cos(a) - y * math.sin(a), q * math.sin(a) + y * math.cos(a)
                with k.wall((x + 7 * math.sin(n), y - 7 * math.cos(n)), (x - 7 * math.sin(n), y + 7 * math.cos(n))):
                    mouth(k, 1, 13, z, z + 7, r, 1.6, 5.0)


def twin(k, p, s):
    """An almond split from top to bottom: two halves that lean on nothing, one higher than the other, a sheet of
    light in the cleft and bridges across it, each with its trees."""
    r, t = random.Random(s), 700.0
    drum(k, 73, 92, t, r, trees=20, inner=52, lines=WARM)
    hs = (700, 604)
    for i, h in enumerate(hs):
        f = h / 700
        way = [(20, 50, 124, 44), (170 * f, 50, 124, 44), (330 * f, 46, 106, 40), (480 * f, 39, 78, 33), (600 * f, 30, 46, 24), (h - 1, 19, 6, 11)]
        claw(k, i * PI, way, 11, (.50, .70) if i == 0 else (-.86, -.70), PIERS, bow=.52, hollow=.0, slits=[(-.3, COLD, 180, h * .8), (.1, WARM, 140, h * .5)][: k.by(2, 2, 1)], armour=(r, 22, 110, h * .7))
    with laid(k):
        k.lathe([(6.5, 88), (6.5, 430), (3, 560)], k.by(10, 6, 4), ENGINE)
        less(k, -2)
        lit(k, CORE + 1)
        if k.far:
            return
        for i in range(k.by(9, 5, 0)):
            z = 128 + 52 * i * k.by(1, 9 / 5, 1)
            y = (-1) ** i * r.uniform(8, 24)
            k.box(-9, 9, y - 6, y + 6, z, z + 1.6, STONE, ROOF)
            k.box(-9, 9, y - 4.6, y + 4.6, z - 7, z + .1, BANDS, STONE)
            for q in range(k.by(3, 1, 0)):
                tree(k, -5 + 5 * q, y + r.uniform(-3, 3), z + 1.5, r.uniform(2.2, 3.2), r)
        for x, h in ((16, 700), (-16, 604)):
            crownlights(k, x, 0, h - 14, 12, .7)
        for a in (.95, 2.2, PI + .95, PI + 2.2):
            pad(k, 61 * math.cos(a), 61 * math.sin(a), 98, 8, 0, 6)


def fin(k, p, s):
    """A sail as thin as a blade: two limbs that part round a long eye and close again over it; bridges and a line of
    light in the eye."""
    r, t = random.Random(s * 4 + 1), 800.0
    drum(k, 52, 88, t, r, trees=14, inner=38, lines=CYAN)
    for i, sy in enumerate((-1, 1)):
        h = (800, 742)[i]
        way = [(20, 0, sy * 23, 50, 24), (170, 0, sy * 23, 48, 23), (290, 0, sy * 24.5, 36, 20), (430, 0, sy * 25.5, 22, 17), (560, 0, sy * 21, 19, 14), (660, 0, sy * 12, 19, 11), (h - 1, 0, sy * 3.0, 5, 5)]
        blade(k, way, 0, 6, (-.62, -.30) if i == 0 else None, SHELL, SHELL, slits=[(0, COLD, 130, 640)] if not k.far else [], armour=(r, 14, 110, h * .6))
        if not k.far:
            # A keel in its middle, back and front.
            blade(k, [(z, x, y, w * .12, d * 1.05) for z, x, y, w, d in way[1:-1]], PI, 4, None, HULL if i else TRIM, steps=(16, 6, 2))
    with laid(k):
        if k.far:
            return tube(k, (0, 0, 250), (0, 0, 640), 2.0, COLD)
        for i in range(k.by(8, 4, 0)):
            z = lerp(300, 610, i / k.by(7, 3, 1))
            w = 14 - 5 * abs(z - 440) / 200
            k.box(-4.5, 4.5, -w - 3, w + 3, z, z + 8, BANDS, ROOF)
            k.box(-5.4, 5.4, -w - 3, w + 3, z - 1.4, z + .1, STONE, STONE)
            k.box(-5.4, 5.4, -w - 3, w + 3, z + 7.9, z + 9, STONE, ROOF)
            for j in (-1, 0, 1) if k.near else ():
                tree(k, r.uniform(-2, 2), j * w * .5, z + 8.9, r.uniform(1.8, 2.6), r)
        crownlights(k, 0, -3, 788, 11, .5)
        for a in (0, PI):
            pad(k, 40 * math.cos(a), 40 * math.sin(a), 95, 9, 2, 7)


def leaf(k, f, nu, nv, thick, top=SHELL, under=STONE, edge=STONE, mark=None):
    """A bent sheet: f(u, v), both from 0 to 1, says where its upper face is; mark: strips of it (by u) in paint."""
    v = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    W, S = nu + 1, (nu + 1) * (nv + 1)
    at = [(math.dist(v[nv // 2 * W], v[nv // 2 * W + nu]) * i / nu, sum(math.dist(v[q * W + nu // 2], v[(q + 1) * W + nu // 2]) for q in range(j))) for j in range(nv + 1) for i in range(nu + 1)]
    n = (Vector(v[1]) - Vector(v[0])).cross(Vector(v[W]) - Vector(v[0]))
    t = 1 if n.z >= 0 else -1
    v = v + [(x, y, z - thick) for x, y, z in v]
    fs = []
    for j in range(nv):
        for i in range(nu):
            c = (j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i)[::t]
            fs.append((c, HULL if mark and i in mark else top, 1, [at[q] for q in c]))
            c = tuple(S + q for q in reversed(c))
            fs.append((c, under, 1, [at[q - S] for q in c]))
    rim = [i for i in range(W)] + [j * W + nu for j in range(1, nv + 1)] + [nv * W + i for i in reversed(range(nu))] + [j * W for j in reversed(range(1, nv))]
    m = len(rim)
    fs += [((rim[(i + 1) % m], rim[i], S + rim[i], S + rim[(i + 1) % m])[::t], edge, 0, None) for i in range(m)]
    k.put(v, fs)


def arch(k, p, s):
    """A gate: two claws set face to face that touch at the tip, rooms slung between them storey under storey, a disc
    of light in the opening."""
    r, t = random.Random(s * 6 + 5), 450.0
    drum(k, 44, 84, t, r, trees=8, inner=33, n=24)
    for i, h in enumerate((450, 412)):
        f = h / 450
        way = [(20, 41, 44, 17), (130 * f, 40.5, 44, 17), (230 * f, 36, 38, 14), (320 * f, 27, 29, 11), (390 * f, 16, 18, 8), (h - 1, 4 + 2 * i, 2.5, 4)]
        claw(k, i * PI, way, 9, (-.16, .16) if i == 0 else None, BANDS, bow=.3, slits=[(.5, COLD, 100, 330 * f), (-.5, COLD, 100, 330 * f)][: k.by(2, 2, 1)], armour=(r, 12, 96, 300))
    with laid(k):
        if k.far:
            k.box(-20, 20, -7, 7, 296, 316, BANDS, ROOF)
            return
        for i, (z, x, w) in enumerate(((196, 25, 9), (262, 21, 8), (300, 17, 7), (338, 13, 6))):
            link(k, (-x - 4, 0), (x + 4, 0), z, z, w * 2, 11, line=(WARM, CYAN)[i % 2])
            for j in range(k.by(4, 1, 0)):
                tree(k, lerp(-x * .7, x * .7, j / 3), r.uniform(-2, 2), z + 10.8, r.uniform(1.8, 2.8), r)
        # The disc: rings that hang in the opening.
        with k.at(0, 0, 0, PI / 2):
            hoop_of(k, 0, 0, 140, 15, 1.6, 30, STONE, AMBER, True)
            hoop_of(k, 0, 0, 140, 9.6, .8, 22, HULL, WARM, True)
        k.lathe([(0, 136), (3.4, 138.2), (3.4, 141.8), (0, 144)], k.by(10, 6, 3), ENGINE)
        lit(k, CORE + 2)
        for y in (-1, 1):
            k.bar((0, y * 9, 152), (0, y * 5, 198), .5, .5, TRIM)
        crownlights(k, 4, 0, 440, 9, .5)


def needle(k, p, s):
    """A needle that is hollow: three ribs wound round nothing but a thread of light, rings of cabins that hold them,
    each smaller than the last."""
    r, t = random.Random(s + 8), 900.0
    with k.heap("body"):
        k.lathe([(18, -.35 * t), (18, 0), (18.6, 66), (18.6, 74), (16.5, 80), (14, 84)] if not k.far else [(18, -.35 * t), (18, 0), (18, 80)], k.by(20, 10, 5), [UNDER, PIERS, STONE, STONE, BANDS], top=ROOF)
    m = 3 if not k.far else 2
    for i in range(3):
        way = [(60, 17.6, 17, 6.5), (160, 14.6, 13.5, 5.4), (320, 11.4, 10, 4.4), (520, 8.4, 7, 3.3), (720, 5.6, 4.2, 2.2), (880 - 26 * i, 2.6, .8, .8)]
        claw(k, i * TAU / 3, way, 5, (-.2, .2) if i == 0 else None, SHELL, steps=(34, 14, 4), twist=.0052, slits=[(.55, (COLD, CYAN, COLD)[i], 100, 700)] if not k.far else [])
    with laid(k):
        tube(k, (0, 0, 80), (0, 0, 800), k.by(.9, 1.1, 1.3), COLD)
        if k.far:
            return
        for i, z in enumerate((118, 196, 292, 402, 520, 640)):
            R = (17.4, 15.2, 13.2, 10.8, 8.6, 6.8)[i]
            n = k.by(20, 9, 4)
            k.hoop([(R - 4.5 + .3 * i, z), (R - 1, z), (R, z + 2), (R, z + 3), (R - .9, z + 3), (R - .9, z + 9), (R, z + 9), (R - .5, z + 11), (R - 4.5 + .3 * i, z + 11)] if k.near else [(R - 4, z), (R, z + 2), (R - .5, z + 11), (R - 4, z + 11)], n, [TRIM, STONE, STONE, STONE, BANDS, TRIM, STONE, ROOF, STONE] if k.near else [STONE, BANDS, ROOF, STONE])
            halo(k, R, z + 2.5, n, k.by(.25, .35, .5), (WARM, CYAN)[i % 2])
            tufts(k, 0, 0, R - 2.6, R - 1.8, z + 10.9, r, 6 if i < 3 else 0, (1.2, 1.8))
        crownlights(k, 0, 0, 800, 97, .8)


def lantern_tower(k, p, s):
    """Rings threaded on a core of light, each with its garden and smaller than the one below, a little askew; three
    ribs climb past them all and meet over the last."""
    r, t = random.Random(s * 5 + 2), 550.0
    drum(k, 58, 86, t, r, trees=10, inner=52, lines=AMBER)
    heart(k, 13, 84, 470, 2, 12, wide=1.3)
    m = k.by(9, 9, 4)
    with laid(k):
        for i in range(m):
            q = i / (m - 1)
            z, R = lerp(108, 442, q ** .94), lerp(56, 20, q ** .85)
            c = (r.uniform(-1.5, 1.5), r.uniform(-1.5, 1.5)) if not k.far else (0, 0)
            n, h = k.by(22, 9, 5), lerp(20, 11, q) if not k.far else lerp(26, 14, q)
            if k.far:
                k.lathe([(R * .7, z), (R, z + h * .4), (R, z + h)], n, [STONE, BANDS], c, top=ROOF, flags=(0,))
                less(k, -2)
                continue
            f = 4 * round((h - 7) / 4)
            k.lathe([(R * .52, z - 3), (R - 5, z), (R - .6, z + 2.4), (R, z + 3.6), (R - 2.2, z + 3.6), (R - 2.2, z + 3.6 + f), (R, z + 3.6 + f), (R, z + 5.2 + f), (R - .6, z + 5.6 + f), (R - 1.2, z + 5.6 + f), (R - 1.2, z + 4.6 + f)] if k.near else [(R * .52, z - 3), (R - .6, z + 2.4), (R, z + 3.6), (R - 1.5, z + 3.6 + f), (R, z + 4.6 + f)], n, [STONE, STONE, STONE, STONE, BANDS, STONE, STONE, STONE] if k.near else [STONE, STONE, BANDS, STONE], c, top=ROOF)
            less(k, -2)
            zt = z + 4.6 + f
            halo(k, R - .2, z + 3.0, n, k.by(.4, .5, .6), (WARM, WARM, CYAN)[i % 3], c)
            # The garden: beds in arcs, a pool, a pad on one of them.
            w = 5
            for j in range(w if k.near and i < 6 else 2 if i < 2 else 0):
                a0 = TAU * j / w + i * .8
                arc_bed(k, c[0], c[1], R * .62, R - 2.6, a0, a0 + .92, zt, .7, 3, r)
                for e in range(k.by(2, 1, 0)):
                    a = a0 + .25 + .42 * e
                    tree(k, c[0] + R * .78 * math.cos(a), c[1] + R * .78 * math.sin(a), zt + .9, r.uniform(1.7, 2.8), r)
            if k.near:
                for j in range(4):
                    a = TAU * j / 4 + i
                    k.bar((11 * math.cos(a), 11 * math.sin(a), z - 13), (c[0] + R * .7 * math.cos(a), c[1] + R * .7 * math.sin(a), z), 1.0, 1.4, STONE)
                    less(k, 0, 1)
    for i in range(3):
        blade_way = [(70, 57.5, 11, 5), (180, 49, 9.5, 4.6), (320, 35, 7.5, 4), (430, 22, 5.6, 3.2), (500, 11, 3.6, 2.4), (549 - 3 * i, 1.6, .7, .8)]
        claw(k, i * TAU / 3 + .3, blade_way, 5, (-.25, .25) if i == 0 else None, SHELL, bow=.2, steps=(16, 7, 3), slits=[(0, COLD, 120, 480)] if i and not k.far else [])


def hexa(R, a, q=.78, c=(0, 0)):
    """Six sides, unlike: a stone cut for a terrace."""
    return [(c[0] + R * f * math.cos(a + t), c[1] + R * f * q * math.sin(a + t) + 0) for t, f in ((.18, 1), (.95, .96), (2.05, 1), (3.30, 1), (4.10, .95), (5.25, 1))]


def strata(k, p, s):
    """Great plates of composite slid and turned over one another, storeys of glass between them, a garden on
    whatever sticks out; a blade of light where they are pinned together."""
    r, t = random.Random(s * 3 + 5), 320.0
    base = [(x * .97, y) for x, y in hexa(96, 0, .92)]
    with k.heap("body"):
        k.loft([(coarse(base) if k.far else base, -.35 * t), (coarse(base) if k.far else base, 0), (coarse(base) if k.far else base, 72)], [UNDER, PIERS], ROOF, TRIM)
    m = k.by(8, 8, 4)
    busy = []
    for i in range(m):
        q = i / (m - 1)
        z0, z1 = 72 + 206 * i / m, 72 + 206 * (i + 1) / m
        R = lerp(92, 36, q ** .95)
        a = i * .13 * (1 if not k.far else 2)
        c = ((-1) ** i * 9 * (1 - q) * (i > 0), ((-1) ** (i // 2) * 7 + 4) * (1 - q) * (i > 0))
        o = [(x - 0, y) for x, y in hexa(R, a, .86, c)]
        busy.append((o, z1, c, R))
        if k.far:
            with laid(k):
                k.loft([(grown(o, -4), z0 - .5), (o, z1)], [BANDS], ROOF, TRIM)
                less(k, -2)
        else:
            wing(k, o, z0 - .3, z1, (1, 3, 1, 0, 1, 3, 1, 2)[i], r=r, trails=(i % 6, (i + 3) % 6) if k.near else (i % 6,), rim=True)
    with laid(k):
        if k.far:
            blade(k, [(80, -52, -47, 40, 9), (200, -38, -34, 28, 7), (319, -14, -13, 2, 2)], -2.4, 4, (-.2, .2), steps=(1, 1, 2))
            c = busy[-1][2]
            k.box(c[0] - 21, c[0] + 21, c[1] - 14, c[1] + 14, 277, 290, BANDS, PLATES)
            return less(k, 0)
        for i, (o, z, c, R) in enumerate(busy[:-1]):
            # Beds along the edge of what sticks out: as wide as the next leaves room for.
            above = busy[i + 1][0]
            for j in range(6):
                a, b = o[j], o[(j + 1) % 6]
                mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                l = math.dist(a, b)
                nx, ny = (b[1] - a[1]) / l, (a[0] - b[0]) / l
                free = min(24, min((mid[0] - x) * nx + (mid[1] - y) * ny for x, y in above))
                if free < 5.5 or l < 20:
                    continue
                g = lambda u, d: (lerp(a[0], b[0], u) - nx * d, lerp(a[1], b[1], u) - ny * d)
                q = [g(.12, 2.2), g(.88, 2.2), g(.84, free - 1.8), g(.16, free - 1.8)]
                if (i + j) % 5 == 2 and free > 9:
                    pool(k, q, z, .8, .7)
                elif (i + j) % 7 == 3 and free > 12:
                    pad(k, *g(.5, free / 2), z + 3.2, min(9, free * .42), j % 3, 3.1)
                elif k.near or j % 2 == 0:
                    bed(k, q, z, r, .8, int(l * free / 60), 3, (2.0, 3.4))
        o, z, c, R = busy[-1]
        pavilion(k, hexa(24, .9, .8, c), z, 9, r, PLATES, 2.4)
        for i in (0, 2, 4) if k.near else ():
            o = busy[i][0]
            street(k, o, busy[i][1] - 22, busy[i][1] - 9, r, 1.6)
        field(k, c[0], c[1] - 1, 26, 14, z + 9.1, .3, False, 0)
        blade(k, [(60, -58, -52, 46, 10), (150, -47, -42, 36, 9), (250, -30, -27, 21, 6), (319, -14, -13, 2, 2)], -2.4, 7, (-.18, .18), slits=[(-.5, COLD, 80, 290), (.5, COLD, 80, 290)], steps=(12, 5, 2))
        for i, (o, z, c, R) in enumerate(busy):
            life(k, o, z, r, 6)


def crescent(R, y, n, deep=.95, wide=1.0):
    """Half a round, open side at +y."""
    return [(R * wide * math.cos(PI + PI * i / n), y + R * deep * math.sin(PI + PI * i / n)) for i in range(n + 1)]


def cascade(k, p, s):
    """A hill of terraces round a fall of light: storeys in half rounds, each with its garden hanging over the next;
    behind, the sheer cliff they were cut from."""
    r, t = random.Random(s * 2 + 9), 300.0
    n, m = k.by(16, 8, 5), k.by(10, 8, 4)
    y0 = 40
    with k.heap("body"):
        o = crescent(106, y0, n) + [(104, 62), (-104, 62)]
        k.loft([(o, -.35 * t), (o, 0), (o, 70)], [UNDER, PIERS], ROOF, TRIM)
    with laid(k):
        rings = []
        for i in range(m):
            q, q1 = i / m, (i + 1) / m
            z0, z1, R = 70 + 150 * q, 70 + 150 * q1, 104 * (1 - .70 * q1) + 6
            o = crescent(R, y0 - q1 * 4, n, .96 - .1 * q1) + [(R * .98, 58 - 2 * i * .1), (-R * .98, 58 - 2 * i * .1)]
            rings.append((R, y0 - q1 * 4, .96 - .1 * q1, z1))
            if k.far:
                k.loft([(o, z0 - .5), (o, z1)], [BANDS], ROOF, TRIM)
            elif k.near:
                k.loft([(grown(o, -2.6), z0 - .5), (grown(o, -2.6), z1 - 7), (o, z1 - 5), (o, z1 + .9), (grown(o, -.7), z1 + .9), (grown(o, -.7), z1)], [BANDS, TRIM, STONE, STONE, STONE], ROOF, TRIM)
            else:
                k.loft([(grown(o, -2.6), z0 - .5), (grown(o, -2.6), z1 - 6), (o, z1 - 4), (o, z1)], [BANDS, TRIM, STONE], ROOF, TRIM)
            less(k, -2)
        # The fall, from pool to pool down the middle.
        for i, (R, y, d, z) in enumerate(rings):
            w = lerp(13, 6, i / m)
            yy = y - R * d
            low = rings[i - 1][3] if i else 70
            with k.wall((-w / 2, yy), (w / 2, yy)):
                board(k, (0, low + .4, .5), (w, 0, 0), (0, z - low + .4, 0), 4, 8 + 3, (w, z - low), .3)
                less(k, *range(1, 6))
                if k.near:
                    for x in (-1.2, w):
                        k.box(x, x + 1.2, low, z + 2.2, -2.8, 1.6, STONE)
                        less(k, 0)
        if k.far:
            blade(k, [(60, 0, 61, 174, 9), (180, 0, 60, 120, 8), (299, 0, 56, 8, 3)], -PI / 2, 4, None, steps=(1, 1, 2), back=STONE)
            return
        R0 = 106
        for i, (R, y, d, z) in enumerate(rings):
            nxt = rings[i + 1] if i + 1 < m else None
            R1 = nxt[0] if nxt else R * .3
            if R - R1 < 4.5:
                continue
            for j in range(k.by(6, 4, 0)):
                w = k.by(6, 4, 1)
                a0, a1 = PI + PI * (j + .12) / w, PI + PI * (j + .88) / w
                if abs((a0 + a1) / 2 - 1.5 * PI) < .12:
                    continue
                g = lambda q, a: (q * math.cos(a), y - (-q * d * math.sin(a)))
                o = [g(R - 1.8, a0), g(R - 1.8, (a0 + a1) / 2), g(R - 1.8, a1), g(R1 + 1.4, a1), g(R1 + 1.4, a0)]
                if (i * 5 + j) % 11 == 4:
                    pool(k, o, z, .7, .6)
                else:
                    bed(k, o, z, r, .8, k.by(3, 1, 0), 0, (2.0, 3.4)) if k.near or (i + j) % 2 else None
                if k.near and j % 2 == i % 2:
                    b = [(R * math.cos(a), y + R * d * math.sin(a)) for a in (a0, (a0 + a1) / 2, a1)]
                    trail(k, b[0], b[1], z + .5, 4.5, r, .1), trail(k, b[1], b[2], z + .5, 4.0, r, .1)
        # The cliff: a leaf that stands behind it all, its top drawn to a point.
        claw(k, PI / 2, [(20, 66, 176, 9), (90, 66, 172, 9), (170, 65, 128, 8), (240, 62, 74, 6), (299, 57, 6, 3)], 11, (.30, .42), STONE, bow=.10, hollow=0, slits=[(-.3, COLD, 90, 260), (.1, WARM, 90, 220)], armour=(r, 10, 80, 200))
        for i in range(k.by(7, 3, 0)):
            # Its inner side, over the terraces: balconies that follow it.
            z = 176 + 14 * i * k.by(1, 2, 1)
            w = lerp(126, 34, (z - 170) / 100)
            k.box(-w * .40, w * .40, 52.5, 57.5, z, z + 3.8, BANDS, ROOF)
            k.box(-w * .41, w * .41, 51.4, 57.4, z - .9, z + .1, STONE, STONE)
            if i % 2 == 0:
                trail(k, (-w * .4, 51.4), (w * .1, 51.4), z + .2, 3, r)
        R, y, d, z = rings[-1]
        pavilion(k, cut(-15, 15, y - R * d * .55, 46, 6, 6), z, 8, r, ROOF, 2.0, garden=4)
        for a in (-1, 1):
            pad(k, a * 78, 8, 100, 9, 0, 9)
            aerials(k, a * 12, 50, z, 18, r)


# ---- Landmarks ----

def shell(k, p, s):
    """The great ground: a field under the sky, seats round it for a city, a crown of petals that lean over them; a
    gallery of light under the petals, gardens outside."""
    r, t = random.Random(s + 21), 75.0
    W, D = 203.0, 122.0
    q = D / W
    n = k.by(64, 32, 16)
    o = [(W * math.cos(TAU * i / n), D * math.sin(TAU * i / n)) for i in range(n)]
    with k.heap("body"):
        k.loft([(o, -.35 * t), (o, 0), (o, 20)] if k.far else [(o, -.35 * t), (o, 0), (grown(o, -3), 6), (grown(o, -3), 14), (o, 17), (o, 20)], [UNDER, PIERS] if k.far else [UNDER, STONE, BANDS, TRIM, STONE], DECK, TRIM)
    with laid(k):
        # The bowl.
        prof = [(170, 19.9), (170, 27), (166, 30), (166, 40), (163, 42), (150, 42), (96, 21), (96, 19.9)]
        if k.far:
            prof = [(168, 19.9), (164, 42), (96, 20.3)]
        k.hoop(prof, n, [BANDS, STONE, BANDS, STONE, ROOF, PLATES, STONE, TRIM] if not k.far else [BANDS, PLATES, TRIM], squash=q)
        carpet(k, [(94 * math.cos(TAU * i / n), 94 * q * math.sin(TAU * i / n)) for i in range(n)], 20, LEAVES, thick=.15)
        field(k, 0, 0, 104, 62, 20.3, 0, False, 0)
        # Petals: every other one higher, each over the edge of its neighbours.
        m = k.by(22, 22, 10)
        for i in range(m):
            a, up, w = TAU * (i + .5) / m, (58, 72)[i % 2], TAU / m * (.66 if not k.far else .5)

            def f(u, v, a=a, up=up, w=w):
                e, R = -1 + 2 * u, lerp(192, 104 if up > 60 else 118, v)
                b = a + e * w * (1 - .62 * v ** 2.4)
                z = lerp(20, up, math.sin(min(1, v * 1.25) * PI / 2)) - 9 * max(0, v - .55) - 3.6 * e * e * (1 - .4 * v)
                return R * math.cos(b), R * q * math.sin(b), max(z, 19.6)
            leaf(k, f, k.by(5, 2, 1), k.by(9, 4, 2), 1.3 if not k.far else 1.0, SHELL, STONE, HULL if i % 4 == 1 else STONE, (2,) if i % 4 == 0 and k.near else None)
            if k.far:
                only(k, 0, 2)
            if k.near:
                for v0, v1 in ((.30, .46), (.46, .62), (.62, .78)):
                    x0, x1 = f(.5, v0), f(.5, v1)
                    tube(k, (x0[0], x0[1], x0[2] - 1.5), (x1[0], x1[1], x1[2] - 1.5), .3, COLD)
        if k.far:
            return
        halo(k, 169.8, 28.4, n, .5, CYAN, squash=q)
        for i in range(k.by(16, 8, 0)):
            a = TAU * (i + .5) / k.by(16, 8, 1)
            g = lambda R, e: (R * math.cos(a + e), R * q * math.sin(a + e))
            bed(k, [g(176, -.12), g(199, -.12), g(200, 0), g(199, .12), g(176, .12)], 20, r, 1.0, 6, 2, (2.6, 4.4)) if i % 4 else pool(k, [g(177, -.12), g(198, -.12), g(199, 0), g(198, .12), g(177, .12)], 20, 1, .8)
        for x in (-1, 1):
            with k.at(x * 88, 0, 0, x * PI / 2), k.wall((-14, 0), (14, 0)):
                screen_ = 2 if x > 0 else 5
                board(k, (0, 44, 0), (28, 0, 0), (0, 12, 0), 3, screen_, (8, 3.4), 1.0, True)


def assembly(k, p, s):
    """A world of its own: a ring of terraces a kilometre round, a lake in it, eight petals that rise from the ring and
    bend towards the sun they made, held in the middle by hoops."""
    r, t = random.Random(s + 31), 260.0
    n = k.by(48, 18, 12)
    with k.heap("body"):
        if k.far:
            k.hoop([(214, -.35 * t), (440, -.35 * t), (440, 40), (300, 92), (214, 46)], n, [UNDER, PIERS, ROOF, ROOF, BANDS])
        else:
            prof, mats = [(214, -.35 * t), (440, -.35 * t), (440, 0), (440, 46)], [UNDER, UNDER, PIERS]
            for i in range(4):
                # Terraces: storeys of glass, a belt, a level.
                R, z = 440 - 32 * i, 46 + 14 * i
                prof += [(R - 6, z), (R - 6, z + 8), (R - 2, z + 10), (R - 2, z + 14)] if i else []
                mats += [ROOF, BANDS, TRIM, STONE] if i else []
            prof += [(300, 88), (300, 96), (268, 96), (268, 80), (240, 80), (240, 62), (216, 62), (214, 46)]
            mats += [ROOF, BANDS, ROOF, BANDS, ROOF, BANDS, ROOF, STONE, STONE][: len(prof) - len(mats)]
            k.hoop(prof, n, mats)
    with laid(k):
        k.loft([(ring(0, 0, 216, n), 40), (ring(0, 0, 216, n), 46)], TRIM, WATER, TRIM)
        only(k, -1)
        # The sun of the place, on an island.
        k.lathe([(66, 45.9), (62, 52), (40, 58), (22, 62)], k.by(28, 12, 6), [STONE, ROOF, STONE], top=STONE)
        less(k, -2)
        heart(k, 12, 61, 150, 4, 12)
        hoop_of(k, 0, 0, 150, 34, 3.4, 40, SHELL, WARM)
        if k.near:
            hoop_of(k, 0, 0, 178, 26, 2.2, 34, HULL, COLD)
            hoop_of(k, 0, 0, 124, 26, 2.2, 34, STONE, CYAN)
            tufts(k, 0, 0, 44, 58, 54, r, 16, (4, 7))
            for i in range(8):
                a = TAU * i / 8
                k.bar((14 * math.cos(a), 14 * math.sin(a), 118), (33 * math.cos(a), 33 * math.sin(a), 150), 1.6, 2.2, STONE)
    for i in range(k.by(8, 8, 5)):
        m = k.by(8, 8, 5)
        a, h = TAU * (i + .5) / m, (258, 214, 240, 196)[i % 4]
        f = h / 258
        claw(k, a, [(40, 372, 150, 34), (90, 366, 146, 33), (150 * f + 6, 338, 112, 26), (205 * f, 296, 66, 17), (h, 232, 5, 4)], 9, (-.14, .10) if i % 2 == 0 else None, BANDS, bow=.22, hollow=.1, steps=(14, 6, 2), slits=[(.5, COLD, 100, h * .92), (-.5, WARM, 100, h * .8)] if not k.far else [], armour=(r, 5, 100, h * .7))
    if k.far:
        return
    with laid(k):
        for i in range(k.by(24, 10, 0)):
            m = k.by(24, 10, 1)
            a = TAU * i / m
            for R0, R1, z in ((410, 432, 46), (379, 400, 60), (347, 368, 74), (314, 336, 88), (272, 296, 96), (243, 264, 80))[k.by(0, 3, 0):]:
                if (i + int(z) // 2) % k.by(3, 3, 1):
                    e = .105 * k.by(1, 1.8, 1)
                    w = (i * 7 + int(z)) % 13
                    if w == 0:
                        pad(k, (R0 + R1) / 2 * math.cos(a), (R0 + R1) / 2 * math.sin(a), z + 5, 10.5, i % 3, 4.8)
                    elif w == 1:
                        with k.at(0, 0, 0, a):
                            field(k, (R0 + R1) / 2, 0, 38, 19, z + .1, PI / 2, False, 0)
                    else:
                        g = lambda R, b: (R * math.cos(b), R * math.sin(b))
                        o = [g(R0, a - e), g(R1, a - e), g(R1 + 1, a), g(R1, a + e), g(R0, a + e)]
                        (pool if w == 2 else lambda k, o, z, w, h: bed(k, o, z, r, 1.2, 3, 0, (4, 7)))(k, o, z, 1.2, 1.0)
        halo(k, 439.8, 43, n, .9, CYAN)


def nave(k, p, s):
    """The long house: ribs in pairs that meet in points, low at both ends and as high as a mountain in the middle,
    between them walls of rooms and slits of light; a hill of gardens carries it."""
    r, t = random.Random(s + 41), 420.0
    hill = [(-340, -70), (-250, -176), (240, -180), (338, -80), (338, 70), (250, 176), (-240, 180), (-340, 80)]
    with k.heap("body"):
        k.loft([(hill, -.35 * t), (hill, 0), (hill, 60)] if k.far else [(hill, -.35 * t), (hill, 0), (hill, 34), (grown(hill, -5), 34), (grown(hill, -5), 46), (hill, 50), (hill, 58), (grown(hill, -1.5), 60)], [UNDER, PIERS] if k.far else [UNDER, PIERS, STONE, BANDS, TRIM, STONE, STONE], ROOF, TRIM)
    m = k.by(13, 13, 5)
    xs = [lerp(-296, 296, i / (m - 1)) for i in range(m)]
    high = lambda x: 60 + 358 * (1 - (abs(x + 30) / 345) ** 1.5) ** 1.15 if abs(x + 30) < 344 else 60
    half = lambda x: 26 + 104 * (1 - (abs(x) / 345) ** 2) ** .6

    def side(x, y, e=0.0):
        """A rib at x: y from 0 at its foot to 1 at its point; how far from the middle, how high."""
        h, w = high(x) - e * 2.2, half(x) - e
        return w * (1 - y ** 1.7) ** .82, lerp(60, h, y)
    with laid(k):
        q = k.by(12, 4, 2)
        for i, x in enumerate(xs):
            for t_ in (-1, 1):
                way = [(x, t_ * side(x, j / q)[0], side(x, j / q)[1] - (.2 if j == 0 else 0)) for j in range(q + 1)]
                way[-1] = (x, -t_ * .8, way[-1][2] - (1.2 if t_ > 0 else 0))
                k.beam(way, 9 if i % 3 else 13, [lerp(15, 4, j / q) for j in range(q + 1)], HULL if i % 6 == 3 else SHELL, (1, 0, 0))
                if k.far:
                    less(k, -1, -2)
        for i in range(m - 1):
            for t_ in (-1, 1):
                x0, x1 = xs[i] + 3, xs[i + 1] - 3
                e = 5.0

                def f(u, v, t_=t_, top=.86):
                    x = lerp(x0, x1, u)
                    d, z = side(x, v * top, e)
                    return x, t_ * d, z - .1 * (v == 0)
                nv = k.by(8, 3, 2)
                leaf(k, f, 1, nv, 1.2, PIERS if (i + (t_ > 0)) % 3 else BANDS, STONE, STONE)
                a, b = f(0, 1), f(1, 1)
                if k.far:
                    only(k, 0, 2)
                else:
                    tube(k, (a[0], a[1], a[2] + .8), (b[0], b[1], b[2] + .8), k.by(1.0, 1.2, 1.6), COLD)
                    a, b = f(0, .42), f(1, .42)
                    k.bar((a[0], a[1] * 1.02, a[2]), (b[0], b[1] * 1.02, b[2]), 5, 3, STONE)
        # Its ridge: a line of light from end to end, between the points.
        for i in range(m - 1):
            a, b = xs[i], xs[i + 1]
            tube(k, (a, 0, high(a) - 9), (b, 0, high(b) - 9), 2.6, COLD)
        if k.far:
            return
        for i in range(k.by(9, 5, 0)):
            m_ = k.by(9, 5, 1)
            x = lerp(-250, 250, (i + .5) / m_)
            for t_ in (-1, 1):
                y0, y1 = t_ * (half(x) + 14), t_ * 166
                y0, y1 = min(y0, y1), max(y0, y1)
                w = 500 / m_ * .42
                if y1 - y0 < 16:
                    continue
                if (i * 2 + (t_ > 0)) % 5 == 1:
                    field(k, x, (y0 + y1) / 2, min(2 * w, 60), min(y1 - y0, 32), 60.1, 0, k.near, 8)
                elif (i * 2 + (t_ > 0)) % 5 == 3:
                    pool(k, rect(x - w, x + w, y0, y1), 60, 1.5, 1.0)
                else:
                    bed(k, cut(x - w, x + w, y0, y1, 6), 60, r, 1.2, 10, 3, (3.5, 6))
        for x in (-1, 1):
            # A mouth of light at each end.
            hx = x * 300
            with k.at(hx, 0, 0, x * PI / 2), k.wall((-24, -1), (24, -1)):
                board(k, (0, 60.2, 0), (48, 0, 0), (0, 26, 0), 4, 2, (48, 26), 1.0)
            pad(k, x * 322, 0, 72, 14, 2, 11.5)
            pad(k, x * 180, -x * 160, 68, 11, 0, 7.5)
        street(k, hill, 8, 32, r, 1.2)


# ---- Small things ----

def speeder(k, p, s):
    """A flying car: a drop of shell, its glass, a stripe, light under its flanks."""
    if k.far:
        with k.heap("body"):
            k.loft([(rect(-3.3, 3.3, -1.1, 1.1), .3), (rect(-2.2, 1.2, -.7, .7), 1.6)], SHELL, SHELL, SHELL)
        return
    n = k.by(3, 1, 1)
    with k.heap("body"):
        k.loft([(soft(.1, 0, 5.4, 1.7, .5, n), .22), (soft(0, 0, 6.8, 2.5, .95, n), .62), (soft(-.1, 0, 6.5, 2.4, .95, n), .86), (soft(-.4, 0, 4.4, 1.9, .8, n), 1.22), (soft(-.9, 0, 2.2, 1.15, .5, n), 1.70)], [TRIM, SHELL, SHELL, WATER], SHELL, TRIM, (1,) if k.near else (0,))
    with laid(k):
        k.box(3.05, 3.36, -.8, .8, .56, .68, LAMP)
        k.box(-3.40, -3.10, -.95, .95, .60, .76, ENGINE)
        lit(k, FLAME)
        for y in (-1.30, 1.18):
            k.box(-2.0, 1.8, y, y + .12, .40, .48, ENGINE)
            lit(k, CYAN)
        if k.near:
            k.box(-2.9, 2.6, -.16, .16, .80, .92, HULL)
            for y in (-1.45, .95):
                k.loft([(rect(-2.9, -1.0, y, y + .5), .16), (rect(-3.1, -1.4, y + .08, y + .42), .95)], TRIM, HULL)
                k.loft([(rect(1.0, 2.2, y + .1, y + .4), .12), (rect(1.0, 2.0, y + .1, y + .4), .5)], TRIM)
            k.loft([(rect(-3.2, -2.5, -1.15, 1.15), 1.30), (rect(-3.35, -2.7, -1.2, 1.2), 1.38)], SHELL)
            for y in (-.9, .85):
                k.box(-3.0, -2.8, y, y + .05, .8, 1.34, TRIM)
            # Frames of its glass, handles, vents behind, a keel.
            k.box(-.95, -.87, -.62, .62, 1.18, 1.74, SHELL)
            for y in (-1.27, 1.22):
                for x in (-.9, .55):
                    k.box(x, x + .035, y, y + .05, .62, .84, TRIM)
                k.box(-.7, -.5, y - .02, y + .07, .76, .80, STONE)
            for i in range(4):
                k.box(-2.75 + .2 * i, -2.64 + .2 * i, -.55, .55, .92, 1.02, TRIM)
            k.box(-1.8, 1.6, -.25, .25, .10, .26, TRIM)
            for y in (-.62, .5):
                k.box(2.5, 2.95, y, y + .12, .84, .93, STONE)


def barge(k, p, s):
    """What brings the goods: a long flat hull with a prow of glass, boxes in a row under a spine, light at its tail."""
    if k.far:
        with k.heap("body"):
            k.loft([(rect(-21, 20, -4.4, 4.4), 1.5), (rect(-19, 15, -3.4, 3.4), 7.5)], SHELL, SHELL, TRIM)
        return
    with k.heap("body"):
        k.loft([(cut(-21, 19, -3.4, 3.4, 1, 2.4, 2.4, 1), .8), (cut(-22, 21.6, -5.2, 5.2, 1, 4, 4, 1), 2.2), (cut(-22, 21, -5.2, 5.2, 1, 4, 4, 1), 3.2), (cut(-21.4, 18, -4.6, 4.6, 1, 3.4, 3.4, 1), 3.8)], [TRIM, SHELL, STONE], PLATES, TRIM)
    with laid(k):
        k.loft([(cut(9, 18, -3.8, 3.8, .5, 2.8, 2.8, .5), 3.7), (cut(9.4, 16.4, -3.3, 3.3, .5, 2.4, 2.4, .5), 6.0), (cut(10, 14.6, -2.7, 2.7, .5, 1.6, 1.6, .5), 7.2)], [WATER, SHELL], SHELL, TRIM)
        less(k, -2)
        r = random.Random(5)
        for i in range(k.by(4, 3, 0)):
            w = 28 / k.by(4, 3, 1)
            for y in (-4.1, .25):
                k.box(-20.4 + w * i, -20.8 + w * (i + 1), y, y + 3.85, 3.7, 7.2, r.choice((HULL, STONE, PLATES, SHELL)))
                less(k, 0)
        k.loft([(rect(-21.5, 10, -.8, .8), 7.0), (rect(-21, 9.5, -.5, .5), 8.6)], SHELL, HULL, TRIM)
        k.box(-22.45, -21.9, -3.8, 3.8, 1.6, 2.9, ENGINE)
        lit(k, FLAME)
        for y in (-5.32, 5.20):
            k.box(-19, 16, y, y + .12, 2.5, 2.72, ENGINE)
            lit(k, CYAN)
        if k.near:
            for i in range(5):
                x = -21 + 7 * i
                k.loft([(rect(x, x + .5, -4.9, 4.9), 3.6), (rect(x, x + .5, -4.5, 4.5), 7.4), (rect(x, x + .5, -1.6, 1.6), 8.2)], STONE)
                less(k, -2)
            for x in (-16, 0, 12):
                for y in (-4.2, 2.6):
                    k.lathe([(.9, .15), (1.15, .5), (.9, 1.3)], 8, TRIM, (x, y + .8))
            k.mast(12, 0, 7.1, .1, 2.7, 4)


def mast(k, p, s):
    """A street lamp: a stem that opens like a leaf, light along its inner side."""
    with k.heap("body"):
        k.loft([(rect(-.16, .16, -.22, .22), 0), (rect(-.11, .11, -.16, .16), 7.0), (rect(-.05, .05, -.10, .10), 13.9)] if not k.far else [(square(0, 0, .30), 0), (square(0, 0, .16), 14)], SHELL, SHELL, SHELL)
    with laid(k):
        if k.far:
            return k.box(-.4, .4, -.09, .09, 12.6, 12.9, LAMP)
        for t in (-1, 1):
            q = k.by(6, 2, 1)
            way = [(t * lerp(.08, .56, (i / q) ** 1.6), 0, lerp(9.0, 13.0, i / q)) for i in range(q + 1)]
            k.beam(way, .20, [lerp(.16, .05, i / q) for i in range(q + 1)], SHELL, (0, 1, 0))
            k.box(min(t * .16, t * .54), max(t * .16, t * .54), -.07, .07, 12.45, 12.53, LAMP)
        if k.near:
            tube(k, (0, -.235, 1.4), (0, -.17, 6.6), .025, WARM)
            k.loft([(rect(-.34, .34, -.38, .38), 0), (rect(-.24, .24, -.30, .30), .55)], STONE, HULL)
            less(k, -2)
            k.box(-.14, .14, -.27, -.2, 1.0, 1.35, MACHINE)
            for z in (4.2, 8.6):
                k.box(-.15, .15, -.21, .21, z, z + .06, HULL)


def bridge(k, p, s):
    """From wall to wall: a deck between two cheeks that swell in the middle, planted down its length."""
    if k.far:
        with k.heap("body"):
            k.box(-19.97, 19.97, -2.8, 2.8, 2.2, 4.4, STONE, ROOF)
        return
    q = k.by(8, 2, 1)
    side_ = lambda x: 1.4 * (1 - (x / 20) ** 2)
    with k.heap("body"):
        k.box(-19.97, 19.97, -3.0, 3.0, 3.0, 4.2, STONE, ROOF)
    with laid(k):
        r = random.Random(3)
        for t in (-1, 1):
            up = [(lerp(-19.97, 19.97, i / q), 5.3 + .3 * side_(lerp(-19.97, 19.97, i / q))) for i in range(q + 1)]
            low = [(x, 3.2 - side_(x)) for x, _ in up]
            v = [(x, t * 3.05, z) for x, z in low] + [(x, t * 3.05, z) for x, z in up] + [(x, t * 3.45, z) for x, z in low] + [(x, t * 3.45, z) for x, z in up]
            m = q + 1
            f = []
            for i in range(q):
                f += [((2 * m + i, 2 * m + i + 1, 3 * m + i + 1, 3 * m + i), SHELL, 0, None), ((i + 1, i, m + i, m + i + 1), STONE, 0, None), ((m + i, 3 * m + i, 3 * m + i + 1, m + i + 1), STONE, 0, None), ((i, i + 1, 2 * m + i + 1, 2 * m + i), TRIM, 0, None)]
            f += [((0, 2 * m, 3 * m, m), STONE, 0, None), ((q, m + q, 3 * m + q, 2 * m + q), STONE, 0, None)]
            k.put(v, [(c[::-1] if t > 0 else c, a, g, u) for c, a, g, u in f])
            tube(k, (-19.97, t * 3.5, 3.5), (19.97, t * 3.5, 3.5), k.by(.06, .1, .2), WARM)
        k.loft([(rect(-19.9, 19.9, -.8, .8), 1.7), (rect(-19.9, 19.9, -1.6, 1.6), 3.05)], TRIM)
        less(k, -1, -2)
        for i in range(k.by(4, 4, 0)):
            x = -14.5 + 9.7 * i
            if not k.near:
                carpet(k, rect(x - 2.8, x + 2.8, -.8, .8), 4.2, LEAVES, thick=.9)
                continue
            k.loft([(cut(x - 3, x + 3, -.8, .8, .5), 4.15), (cut(x - 3, x + 3, -.8, .8, .5), 4.7)], STONE, STONE)
            less(k, -2)
            k.loft([(rect(x - 2.6, x + 2.6, -.55, .55), 4.65), (rect(x - 2.4, x + 2.4, -.35, .35), 4.95)], TRIM)
            lit(k, LEAVES)
            if k.near:
                tree(k, x, 0, 4.7, 1.25, r, 0)
                blob(k, x + 1.8, 0, 4.8, 5.6, .55, 5, r)
        if k.near:
            for x, y in ((-18, 1.9), (-9, -2), (-2, 2.1), (6, -1.8), (12.5, 2)):
                someone(k, x, y, 4.2, r.uniform(0, TAU), r)
            for i in range(7):
                k.box(-18 + 6 * i - .15, -18 + 6 * i + .15, 2.9, 3.06, 4.6, 4.75, LAMP)


def rail(k, p, s):
    """Four metres and four of rail: a kerb of composite, sheets of glass, light under the hand rail."""
    if k.far:
        with k.heap("body"):
            k.box(-4, 4, -.05, .05, 0, 1.1, STONE)
        return
    with k.heap("body"):
        k.box(-4, 4, -.18, .18, 0, .22, STONE)
    with laid(k):
        k.box(-4, 4, -.07, .07, 1.06, 1.14, TRIM)
        k.box(-4, 4, .02, .05, 1.02, 1.06, LAMP)
        m = k.by(4, 2, 1)
        for i in range(m + 1):
            x = lerp(-3.92, 3.92, i / m)
            k.loft([(rect(x - .06, x + .06, -.15, .10), .2), (rect(x - .05, x + .05, -.07, .05), 1.07)], STONE)
            less(k, -1, -2)
            if i < m and k.near:
                k.box(x + .14, x + 7.84 / m - .14, -.012, .012, .32, .98, MACHINE)


def statue(k, p, s):
    """What stands in the middle of a square: three leaves of composite round a drop of light."""
    if k.far:
        with k.heap("body"):
            k.lathe([(1.5, 0), (1.6, 6), (0, 15.8)], 4, SHELL)
        return
    n = k.by(16, 8, 4)
    with k.heap("body"):
        k.lathe([(2.4, 0), (2.4, .42), (2.1, .5)], n, [STONE, STONE], top=STONE)
    for i in range(k.by(3, 2, 0)):
        h = (15.9, 13.4, 11.2)[i]
        claw(k, i * TAU / 3 + .3, [(.45, 1.25, 1.5, .5), (h * .25, 1.75, 1.9, .5), (h * .55, 1.5, 1.4, .4), (h * .8, .95, .75, .28), (h, .35, .1, .1)], 7, (-.2, .2) if i == 0 else None, SHELL, steps=(13, 4, 2), twist=.05)
    with laid(k):
        k.lathe([(.35, .45), (.62, 2.2), (.44, 4.8), (.18, 7.2)], k.by(9, 5, 3), ENGINE)
        less(k, -2)
        lit(k, CORE)
        if k.near:
            for i in range(8):
                a = TAU * i / 8
                k.box(2.26 * math.cos(a) - .06, 2.26 * math.cos(a) + .06, 2.26 * math.sin(a) - .06, 2.26 * math.sin(a) + .06, .4, .5, LAMP)


def ledge(k, p, s):
    """Hung on a wall over the deep: a garden walk before a gallery of light, a plate over it. Its back at y = 23, its
    floor at z = 6."""
    r = random.Random(s + 6)
    if k.far:
        with k.heap("body"):
            k.box(-22, 22, 12, 23, 4.4, 6, STONE, ROOF)
            k.box(-22, 22, 18, 22.98, 6, 11, BANDS, ROOF)
        return
    with k.heap("body"):
        k.loft([([(-20, 17), (20, 17), (22.6, 22.98), (-22.6, 22.98)], 2.6), ([(-22.7, 13.6), (22.7, 13.6), (22.7, 22.98), (-22.7, 22.98)], 5.0), ([(-22.7, 13.6), (22.7, 13.6), (22.7, 22.98), (-22.7, 22.98)], 6)], STONE, ROOF, TRIM)
    with laid(k):
        k.box(-21, 21, 18.6, 22.98, 5.95, 10.2, PLATES, ROOF)
        less(k, 0)
        slab(k, cut(-22.4, 22.4, 15.4, 22.98, 2, 2, 0, 0), 10.0, 11.0, STONE, ROOF, .2, .8, True)
        with k.wall((-20.4, 18.6), (20.4, 18.6)):
            for i in range(3):
                board(k, (.2 + 13.7 * i, 6.3, .12), (12.9, 0, 0), (0, 3.3, 0), 4, i, (12.9, 3.3), .1)
                less(k, *range(1, 6))
                if k.near:
                    for j in range(5):
                        k.box(.2 + 13.7 * i + 3.2 * j, .3 + 13.7 * i + 3.2 * j, 6, 10, 0, .3, STONE)
                        less(k, 0)
            if k.near:
                board(k, (15, 11.0, 2.4), (9, 0, 0), (0, .9, 0), 1, CYAN, (10, 1), .15, True)
        tube(k, (-22.4, 13.5, 5.3), (22.4, 13.5, 5.3), .08, CYAN)
        for i in range(k.by(4, 3, 0)):
            x = lerp(-17, 17, i / k.by(3, 2, 1))
            k.loft([(cut(x - 3.4, x + 3.4, 14.0, 15.6, .5), 5.95), (cut(x - 3.4, x + 3.4, 14.0, 15.6, .5), 6.6)], STONE, STONE)
            less(k, -2)
            k.loft([(rect(x - 3, x + 3, 14.3, 15.3), 6.55), (rect(x - 2.8, x + 2.8, 14.5, 15.1), 6.85)], TRIM)
            lit(k, LEAVES)
            trail(k, (x - 3.2, 13.62), (x + 3.2, 13.62), 6.1, 2.6, r)
            if k.near:
                tree(k, x + r.uniform(-1.5, 1.5), 14.8, 6.6, 1.35, r, 0)
        k.box(-22.6, 22.6, 13.66, 13.76, 7.04, 7.12, TRIM)
        if k.near:
            for i in range(12):
                x = lerp(-22.4, 22.4, i / 11)
                k.box(x - .05, x + .05, 13.64, 13.78, 5.95, 7.06, STONE)
                less(k, 0, 1)
            for i in range(9):
                someone(k, r.uniform(-20, 20), r.uniform(16.0, 18.0), 6, r.uniform(0, TAU), r)


def steps(k, p, s):
    """The way up to a square, from the front (y = -8, at the foot) to the back (y = 8, 4 m up): treads of pale stone
    between cheeks, a planted slope down the middle, light along each side."""
    k.scale = .1
    across_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    n, l, top = k.by(25, 6, 1), 19.8, 4.0
    o = [(-8.0, 0.0), (8.0, 0.0), (8.0, top)]
    if k.far:
        o += [(4.0, top)]
    else:
        o += [q for i in reversed(range(n)) for q in ((lerp(-8, 4, i / n), top * (i + 1) / n), (lerp(-8, 4, i / n), top * i / n))][:-1]
    with k.heap("body"), k.frame(across_):
        k.plate(o, -l + .7, l - .7, STONE, STONE, None, DECK)
    if k.far:
        return
    for x0, x1, e in ((-l, -l + .8, .6), (-2.6, -1.9, .45), (1.9, 2.6, .45), (l - .8, l, .6)):
        with k.frame(across_):
            k.plate([(-8.0, 0.01), (7.98, 0.01), (7.98, top + e), (4.2, top + e), (-7.6, e + .1), (-8.0, e + .1)], x0, x1, STONE, STONE)
    with laid(k):
        r = random.Random(s)
        v = [(-1.95, -7.6, .3), (1.95, -7.6, .3), (1.95, 4.1, 4.2), (-1.95, 4.1, 4.2), (-1.95, 7.9, 4.2), (1.95, 7.9, 4.2), (0, -7.6, .55), (0, 4.1, 4.5), (0, 7.9, 4.5)]
        k.put(v + [(x, y, z - .5) for x, y, z in v], [((0, 6, 7, 3), TRIM, 0, None), ((6, 1, 2, 7), TRIM, 0, None), ((3, 7, 8, 4), TRIM, 0, None), ((7, 2, 5, 8), TRIM, 0, None), ((0, 9, 10, 1, 6), TRIM, 0, None), ((4, 8, 5, 14, 13), TRIM, 0, None)])
        lit(k, LEAVES)
        for x in (-l + .86, -2.66, 2.66, l - .86):
            tube(k, (x, -7.6, .42), (x, 4.1, top + .30), .035, WARM)
        if k.near:
            for i in range(7):
                y = lerp(-6.4, 6.6, i / 6)
                z = min(4.2, .3 + (y + 7.6) / 3) + .1
                blob(k, r.uniform(-.8, .8), y, z, min(z + r.uniform(.6, 1.0), 4.78), r.uniform(.6, .95), 6, r)
            for x in (-l + .4, l - .4):
                for f in (0, .25, .5, .75, 1):
                    y, z = lerp(-7.7, 1.8, f), lerp(.6, top - .1, f)
                    k.box(x - .04, x + .04, y - .04, y + .04, z - .3, min(z + .62, 4.78), TRIM)
                k.bar((x, -7.7, 1.2), (x, 1.9, 4.62), .08, .07, TRIM)
