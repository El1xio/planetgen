"""Style "acier", the towns of steel, for the program: the 24 first kinds of sortes.py. A cold, grey, nearly blind world. Towers
are closed masses of long upright plates, each a hair before or behind the next, with joints and shallow channels that run
from top to bottom; a few files of tiny windows, one slot of white light, a roof sunk behind its bevel and full of lit gear.
Between them no houses but a ground of machined decks, cut by straight trenches where the cold light is.
(recettes_acier_blocs.py, recettes_acier_tours.py: the others.)

Matters: PIERS long plates, PLATES bolted ones, STONE great smooth sheets, BANDS narrow ribbons of windows (for files: a strip
two metres wide), ROOF machined deck, SHELL ribbed armour, DECK stone underfoot, TRIM dark steel, MACHINE plant, HULL paint, for
small things only, WATER still and black. ENGINE is all other light (what * 17 + which, as in recettes_verre.py)."""
import math
import random
from contextlib import contextmanager
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, ring, soft, square
from mathutils import Matrix, Vector
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, SUNK, TUBE, board, coded, laid, less, stand, tube
from recettes_verre import dish, hem, inset, line, lit, raw, rod, sheet, sides, strip
from finish import holds

# Lines of light (what 0).
ICE, TEAL, WARM, AMBER, RED, ROSE, GREEN, VIOLET, FLOOD, BLINK = range(10)
HALL = 8  # behind glass (what 4): under it bays with their doors open, from it on halls


# ---- Words: plated masses ----

def hull(k, loops, mats, top=None, under=None, sides=None):
    """A closed thing through loops of points (x, y, z) of as many corners, turning left, the lowest first (it may come
    down again: a sunk roof). mats: one to a band; sides: some sides of a matter of their own."""
    n, bands = len(loops[0]), len(loops) - 1
    mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
    mats += [mats[-1]] * (bands - len(mats))
    v, f = [tuple(p) for l in loops for p in l], []
    for b in range(bands):
        for j in range(n):
            i, m = (j + 1) % n, mats[b]
            c = (b * n + j, b * n + i, b * n + n + i, b * n + n + j)
            if sides and m != UNDER:
                m = sides.get(j, m)
            f.append((c, m if top is None else k.matter(c, v, m, top, under or m), 0, None))
    f.append((tuple(reversed(range(n))), mats[0] if under is None else under, 0, None))
    f.append((tuple(range(bands * n, bands * n + n)), mats[-1] if top is None else top, 0, None))
    k.put(v, f)


@contextmanager
def kept(k):
    """What is laid here goes before the rest when room is short: great masses and lights, not the plates on them."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    for x in h[m:]:
        x.hi = [a + 900.0 for a in x.hi]


def four(k, o):
    """From afar an outline with planed corners has four."""
    return [((o[i][0] + o[i + 1][0]) / 2, (o[i][1] + o[i + 1][1]) / 2) for i in (0, 2, 4, 6)] if k.far and len(o) == 8 else o


def at_z(o, z):
    return [(x, y, z) for x, y in o]


def spot(o, j, f, d=0.0):
    """On side j of an outline, a share f along it, d metres out of it."""
    a, b = o[j], o[(j + 1) % len(o)]
    l = math.dist(a, b) or 1.0
    return (lerp(a[0], b[0], f) + (b[1] - a[1]) / l * d, lerp(a[1], b[1], f) - (b[0] - a[0]) / l * d)


def plating(r, l, wide=(3.5, 9.0), step=.7, chan=.2, files=.1, mats=(None,), edge=1.8):
    """How a side of l metres is plated: (from, to, how far out, matter), shares of the side, one after the other. At
    its corners always the same."""
    if l < 2 * edge + wide[0]:
        return [(0.0, 1.0, 0.0, None)]
    out, x, was = [(0.0, edge / l, 0.0, None)], edge, 0.0
    while x < l - edge - .4:
        q, m = r.random(), None
        if q < chan and was > -step and x > edge:
            w, d, m = r.uniform(.9, 1.8), -step * r.uniform(1.8, 2.6), MACHINE
        elif q < chan + files and was > -step:
            w, d, m = r.choice((1.1, 2.1, 2.1, 3.1)), -step * .7, BANDS
        else:
            w, m = r.uniform(*wide), r.choice(mats)
            d = step * r.choice([e for e in (-.45, .3, .65, 1.0) if abs(e * step - was) > .1 * step])
        w = min(w, l - edge - x)
        if l - edge - x - w < 1.2:
            w = l - edge - x
        out.append((x / l, (x + w) / l, d, m))
        x, was = x + w, d
    if x < l - edge - .01:
        a, _, d, m = out.pop()
        out.append((a, 1 - edge / l, d, m))
    return out + [(1 - edge / l, 1.0, 0.0, None)]


def coarse(ps, step):
    """The same from further off: its channels and files alone."""
    out = []
    some = sorted((p for p in ps if p[2] < -step or p[3] == BANDS), key=lambda p: (p[3] != BANDS, p[0] - p[1]))[:3]
    for a, b, d, m in ps:
        d, m = (d, m) if (a, b, d, m) in some else (0.0, None)
        if out and out[-1][2:] == (d, m):
            out[-1] = (out[-1][0], b, d, m)
        else:
            out.append((a, b, d, m))
    return out


def folded(o, P, z):
    """An outline with its plates, steps between them, at a height."""
    out = []
    for j, ps in enumerate(P):
        for f0, f1, d, _ in ps:
            out.append((*spot(o, j, f0, d), z))
            if f1 < 1.0:
                out.append((*spot(o, j, f1, d), z))
    return out


def matters(P):
    """The sides of a folded outline that have a matter of their own."""
    out, i = {}, 0
    for ps in P:
        for _, f1, _, m in ps:
            if m is not None:
                out[i] = m
            i += 2 if f1 < 1.0 else 1
    return out


def slab(k, at, zs, j, f0, f1, z0, z1, out, mat=STONE, deep=.5, tip=.8):
    """A long plate on side j of a mass, from one share to another and from one height to another, bent as the mass is
    bent, its two ends planed."""
    hs = [z0] + [z for z in zs if z0 + 1 < z < z1 - 1] + [z1]
    loops = []
    for i, z in enumerate(hs):
        o, e = at(z), out * tip * ((i == 0) - (i == len(hs) - 1))
        g = at(z + e)  # (its face keeps the slope of the wall)
        loops.append([(*spot(g, j, f0, out), z + e), (*spot(g, j, f1, out), z + e), (*spot(o, j, f1, -deep), z), (*spot(o, j, f0, -deep), z)])
    hull(k, loops, mat)
    # (Neither its back nor its under side.)
    less(k, -2, *(4 * b + 2 for b in range(len(hs) - 1)))


def dress(k, at, zs, P, r, step, over, low, high, pale):
    """What is set on a plated mass: more plates, that begin and end anywhere; pipes and clamps in its channels, blades
    beside its files of windows, boxes."""
    for j, ps in enumerate(P):
        l, tall = math.dist(*[at(low)[(j + i) % len(P)] for i in (0, 1)]), high - low
        shut, laid_ = [(a, b) for a, b, _, m in ps if m == BANDS], []
        for i in range(int(over * l * tall / 2600 + r.random())):
            w = min(r.uniform(1.6, 7.0), l * .5) / l
            f0 = r.uniform(.02, .98 - w)
            long = r.choice((24, 56, 96, 150, 220, 300)) * r.uniform(.8, 1.2)
            z0 = low + 4 * round(r.uniform(-.05, 1) * max(tall - long * .6, 1) / 4) + r.uniform(0, 1)
            z1, out, m = min(z0 + long, high - 1.2), step * r.uniform(1.15, 2.2), r.choice(pale)
            if any(f0 < b and a < f0 + w for a, b in shut) or z1 - max(z0, low) < 8 or l < 5:
                continue
            # (Two that cross never lie in one plane.)
            while any(abs(out - o) < .08 and f0 < b and a < f0 + w and z0 < d and c < z1 for a, b, c, d, o in laid_):
                out += .085
            laid_.append((f0, f0 + w, z0, z1, out))
            if k.near or long * w * l > 500 and i < 3:
                slab(k, at, zs, j, f0, f0 + w, max(z0, low), z1, out, m, step + .3)
        if not k.near or over < .4:
            continue
        done = -1.0
        for a, b, d, m in ps:
            w = (b - a) * l
            if m == MACHINE:
                for f, q in ((.3, .24), (.68, .15)):
                    hs = [low] + [z for z in zs if low < z < high] + [high - 1]
                    rod(k, [(*spot(at(z), j, lerp(a, b, f), d + q + .1), z) for z in hs], q, TRIM, 3)
                z = low + r.uniform(6, 30)
                while z < high - 6:
                    slab(k, at, zs, j, a - .1 / l, b + .1 / l, z, z + r.uniform(.8, 3.0), -.12, TRIM, .4, 0)
                    z += r.uniform(34, 100)
            elif m == BANDS and w < 4:
                # (Two files side by side share the blade between them.)
                for f in (a, b) if a > done + .5 / l else (b,):
                    slab(k, at, zs, j, f - .16 / l, f + .16 / l, low, high - r.uniform(.4, 2), step * r.uniform(.8, .98), TRIM, step, .3)
                done = b
        for i in range(int(over * l * tall / 5200 + r.random())):
            # Boxes of plant that cling to it.
            f, z, w, h = r.uniform(.08, .85), r.uniform(low, high - 14), r.uniform(1.2, 3.4), r.uniform(1.6, 6)
            if not any(f - .03 < b and a < f + w / l + .03 for a, b in shut):
                slab(k, at, zs, j, f, f + w / l, z, z + h, step + r.uniform(.9, 1.8), MACHINE, step, .25)


def shaft(k, at, zs, r, tall=None, wide=(3.5, 9.0), step=.7, chan=.2, files=.1, wall=PIERS, mats=(None, None, STONE, PLATES), top=ROOF, over=1.0, low=86, blind=(), pale=(STONE, STONE, PLATES, PIERS), P=None):
    """A plated mass: at(z) its outline (always as many corners, turning left), zs where it bends. tall: it is the first of its
    tower, and its foot is buried. blind: sides without a window. Returns its plating."""
    q = random.Random(int(r.random() * 1e9))
    if k.far:
        near_ = at
        at = lambda z: four(k, near_(z))
        P = None
    o = at(zs[0])
    P = P or [plating(q, math.dist(o[j], o[(j + 1) % len(o)]), wide, step, chan, 0 if j in blind else files, mats) for j in range(len(o))]
    S = [[(0.0, 1.0, 0.0, None)]] * len(o) if k.far else P if k.near else [coarse(ps, step) for ps in P]
    loops = [folded(at(z), S, z) for z in zs]
    if tall:
        k.cap = tall
        with k.heap("body"):
            hull(k, [folded(at(zs[0]), S, -.35 * tall)] + loops, [UNDER, wall], top, TRIM, matters(S))
    else:
        with kept(k):
            hull(k, loops, wall, top, TRIM, matters(S))
            less(k, -2)
    if not k.far and over:
        with laid(k):
            dress(k, at, zs, P, q, step, over, max(low, zs[0]), zs[-1], pale)
    return P


def straight(o0, o1, z0, z1):
    """From one outline to another."""
    return lambda z: [tuple(lerp(a, b, min(max((z - z0) / (z1 - z0), 0), 1)) for a, b in zip(p, q)) for p, q in zip(o0, o1)]


def through(knots):
    """The outline at any height of a mass given by outlines at some."""
    def at(z):
        for (z0, a), (z1, b) in zip(knots, knots[1:]):
            if z <= z1:
                break
        t = min(max((z - z0) / (z1 - z0), 0), 1)
        return [(lerp(p[0], q[0], t), lerp(p[1], q[1], t)) for p, q in zip(a, b)]
    return at


# ---- Words: light ----

def slot(k, at, zs, j, f, z0, z1, w=1.0, which=FLOOD, out=1.9, deep=1.1):
    """A slot of light up a wall, between two blades."""
    o = at((z0 + z1) / 2)
    n = Vector(spot(o, j, f, 1)) - Vector(spot(o, j, f, 0))
    hs = [z0] + [z for z in zs if z0 < z < z1] + [z1]
    with kept(k):
        strip(k, [(*spot(at(z), j, f, out), z) for z in hs], (n.x, n.y, 0), k.by(w, w * 1.15, w * 1.7), which)
    if k.near:
        l = math.dist(o[j], o[(j + 1) % len(o)])
        for s in (-1, 1):
            a, b = sorted((f + s * (w / 2 + .05) / l, f + s * (w / 2 + .55) / l))
            slab(k, at, zs, j, a, b, z0 - 1.5, z1 + 1.5, out + deep, TRIM, 1.0, .6)


def pips(k, at, j, f0, f1, z0, z1, r, n=14, s=(.7, 1.1)):
    """A handful of tiny lit windows, never in line, one or two to a storey."""
    l = math.dist(*[at(z0)[(j + i) % len(at(z0))] for i in (0, 1)])
    for i in range(k.by(n, n // 3, 0)):
        z, f = z0 + 4 * r.randrange(max(1, int((z1 - z0) / 4))) + r.choice((1.0, 1.4)), r.uniform(f0, f1)
        o, w = at(z), s[0] * r.choice((1, 1, 2.4)) * k.by(1, 1.8, 1) / 2 / l
        p = [(*spot(o, j, f + e * w, 1.1), z + u) for u in (0, s[1] * k.by(1, 1.8, 1)) for e in (-1, 1)]
        with kept(k):
            raw(k, p, [((0, 1, 3, 2), LAMP, 0, None)])


def storey(k, at, j, f0, f1, z, h=3.2, which=HALL, out=1.9):
    """One storey lit from end to end, metal over and under it."""
    o = at(z)
    a, b = spot(o, j, f0, 0), spot(o, j, f1, 0)
    l = math.dist(a, b)
    with k.wall(a, b):
        with kept(k):
            sheet(k, (0, z, out), (l, 0, 0), (0, h, 0), STALL, which, (l, h))
        if k.near:
            for y in (z - .5, z + h):
                k.box(-.4, l + .4, y, y + .5, -1.0, out + .6, TRIM)
                less(k, 0)
            for i in range(3):
                x = lerp(.2, l - .2, i / 2)
                k.box(x - .2, x + .2, z, z + h, -1.0, out + .3, TRIM)
                less(k, 0, 2, 4)


def glare(k, x, y, z, turn, w=2.4, h=1.2, which=FLOOD, up=0.0):
    """A work light on its post: one hard white sheet that looks a little down."""
    if not k.near:
        with k.at(x, y, z + up, turn), k.wall((-w / 2, -.3), (w / 2, -.3)):
            return sheet(k, (0, 0, 0), (w, 0, 0), (0, h, 0), TUBE, which, (1, 1))
    with k.at(x, y, z, turn):
        stand(k, -.14, .14, -.14, .14, 0, up + h * .5, TRIM)
        c, s = math.cos(.5), math.sin(.5)
        board(k, (-w / 2, -.25, up), (w, 0, 0), (0, -h * s, h * c), TUBE, which, (1, 1), .25)


def well(k, q, z, which=FLOOD, step=2.6, share=.2):
    """The bottom of a pit alight: long lamps side by side, beams of steel across them."""
    x0, x1, y0, y1 = q
    v = x1 - x0 > y1 - y0
    (a0, a1), (u0, u1) = ((x0, x1), (y0, y1)) if v else ((y0, y1), (x0, x1))
    n = max(1, round((u1 - u0) / (step * k.by(1, 1.6, 4))))
    w = (u1 - u0) / n
    for i in range(n):
        u = u0 + w * (i + .5)
        a, b, c, d = along(q, v, a0, a1, u - w * share / 2, u + w * share / 2)
        with kept(k):
            sheet(k, (a, c, z), (b - a, 0, 0), (0, d - c, 0), TUBE, which, (1, 1))
        if k.near:
            for e in (-1, 1):
                m = u + e * w * (share / 2 + .10)
                stand(k, *along(q, v, a0, a1, m - w * .05, m + w * .05), z - .1, z + w * .16, TRIM)
    m = max(2, int((a1 - a0) / (3.2 * step)))
    for i in range(m if not k.far else 0):
        a = lerp(a0, a1, (i + .5) / m)
        stand(k, *along(q, v, a - step * .16, a + step * .16, u0, u1), z - .1, z + step * .36, TRIM)


def beacon(k, x, y, z, s=.35, which=BLINK):
    k.box(x - s, x + s, y - s, y + s, z - s, z + s, TRIM)
    lit(k, which)


# ---- Words: what stands on roofs ----

def mast_(k, x, y, z, h, r=None, arms=2, red=True):
    """A thin mast, one length out of the other, short arms, a red light."""
    h = min(h, getattr(k, "cap", 1e9) - z - .6)
    if h < 2:
        return
    w = .10 + h * .012
    if k.far:
        # (A hair, but the outline of the whole keeps its height.)
        with kept(k):
            return raw(k, [(x - w, y, z - .1), (x + w, y, z - .1), (x + w, y, z + h), (x - w, y, z + h)], [((0, 1, 2, 3), TRIM, 0, None)])
    if not k.near:
        with kept(k):
            k.box(x - w, x + w, y - w, y + w, z - .1, z + h, TRIM)
            return less(k, 0)
    k.loft([(square(x, y, 2 * w), z - .1), (square(x, y, 1.7 * w), z + h * .46), (square(x, y, w), z + h * .47), (square(x, y, .7 * w), z + h)], TRIM)
    less(k, -1, -2)
    for i in range(arms):
        a, u, l = (r or random).uniform(0, PI), z + h * (.30 + .3 * i / max(arms, 1)), .4 + h * .035
        c, s = math.cos(a) * l, math.sin(a) * l
        k.bar((x - c, y - s, u), (x + c, y + s, u), .12, .12, TRIM)
        k.box(x + c - .14, x + c + .14, y + s - .14, y + s + .14, u - .5, u + .9, TRIM)
    if red:
        beacon(k, x, y, z + h + .2, .22 + h * .004)


def within(o, x, y, d=0.0):
    """Whether a place is inside a convex outline, d metres from its sides."""
    n = len(o)
    for j in range(n):
        a, b = o[j], o[(j + 1) % n]
        l = math.dist(a, b)
        if l > .01 and ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / l < d:
            return False
    return True


def gear(k, o, z, r, n=8, tall=(1.2, 5.0), masts=1, high=16, glow=2, turn=0.0):
    """What a roof carries, crowded: boxes of plant, tanks, fans, ducts between them, sheets of light flat on the plates."""
    xs, ys = [q[0] for q in o], [q[1] for q in o]
    span = min(max(xs) - min(xs), max(ys) - min(ys))
    put, tries = [], 0
    while len(put) < n and tries < 60 * n:
        tries += 1
        w, d = r.uniform(.09, .30) * span + .8, r.uniform(.08, .24) * span + .8
        if r.random() < .5:
            w, d = d, w
        x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
        if all(within(o, x + a * w / 2, y + b * d / 2, .3) for a in (-1, 1) for b in (-1, 1)) and all(abs(x - q[0]) > (w + q[2]) / 2 + .5 or abs(y - q[1]) > (d + q[3]) / 2 + .5 for q in put):
            put.append((x, y, w, d, r.uniform(*tall) * min(1.0, .4 + min(w, d) / 5), r.random()))
    for i, (x, y, w, d, h, q) in enumerate(put):
        if k.far or not k.near and i > n / 2:
            continue
        b = (x - w / 2, x + w / 2, y - d / 2, y + d / 2)
        if i < glow:
            sheet(k, (b[0], b[2], z + .35), (w, 0, 0), (0, d, 0), TUBE, FLOOD if q < .7 else ICE, (1, 1))
            if k.near:
                for a in range(3):
                    u = lerp(b[0], b[1], (a + .5) / 3)
                    k.box(u - .12, u + .12, b[2] - .3, b[3] + .3, z, z + .7, TRIM)
        elif q < .42:
            stand(k, *b, z, z + h, r.choice((MACHINE, PLATES, STONE, SHELL)), ROOF)
            if k.near:
                stand(k, x - w * .3, x + w * .2, y - d * .3, y + d * .25, z + h, z + h + .7, TRIM)
        elif q < .58:
            stand(k, *b, z, z + h, MACHINE, TRIM)
            if k.near:
                R = min(w, d) * .4
                k.lathe([(R, z + h - .1), (R * .9, z + h + .5), (0, z + h + .15)], 8, [TRIM, MACHINE], (x, y))
                less(k, -1)
        elif q < .72 and k.near:
            R = min(w, d) * .5
            k.lathe([(R, z - .05), (R, z + h * .85), (R * .6, z + h)], 8, [STONE if q < .66 else HULL, TRIM], (x, y), top=TRIM, flags=(1, 0))
        elif q < .82 and k.near and min(w, d) > 1.6:
            dish(k, x, y, z, min(w, d) * .55, q * 40, .8)
        else:
            k.box(b[0], b[1], y - d * .22, y + d * .22, z + .5, z + .5 + d * .4, TRIM)
            if k.near:
                for a in (.1, .5, .9):
                    u = lerp(b[0], b[1], a)
                    stand(k, u - .15, u + .15, y - d * .3, y + d * .3, z, z + .6, MACHINE)
    for i in range(masts):
        for _ in range(40):
            x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if within(o, x, y, .6):
                break
        mast_(k, x, y, z, high * r.uniform(.6, 1.0), r)


def crown(k, o, z, r, h=8.0, lean=2.6, deep=5.0, which=FLOOD, slant=0.0, way=(1, 0), wall=STONE, n=9, masts=2, high=20, notch=True):
    """The head of a tower: its edges planed back, and behind them a roof sunk out of the wind, lit along its rim and full
    of gear. o: a convex outline; slant, way: the rim climbs that way."""
    o = four(k, o)
    i, e = grown(o, -lean), grown(o, -lean - 1.2)
    g = grown(o, -lean - 1.7)
    if k.far:
        i, e = grown(o, -lean), grown(o, -lean * 1.8)
    # (Its rim climbs along `way`; its bevel keeps the same slope, so that it stays flat.)
    m, b = max(q[0] * way[0] + q[1] * way[1] for q in o), min(h * .7, lean * 1.5)
    up = lambda q: z + h + slant * (q[0] * way[0] + q[1] * way[1] - m)
    floor = min(up(q) for q in i) - deep
    if h - b < .6 and not slant:
        eave = []
    else:
        eave = [[(*q, max(up(q) - b, z + .02)) for q in o]]
    if k.far:
        with kept(k):
            hull(k, [at_z(o, z - .2), *eave, [(*q, up(q)) for q in i]], [wall], TRIM, TRIM)
            less(k, -2)
            if which is not None and len(e) < 7:
                raw(k, [(*q, up(q) + .3) for q in e], [(tuple(range(len(e))), ENGINE, 1, coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1), (.5, .5), (.5, .4)][:len(e)]))])
        return
    with kept(k):
        hull(k, [at_z(o, z - .2), *eave, [(*q, up(q)) for q in i], [(*q, up(q)) for q in e], at_z(g, floor)], [wall] * (1 + len(eave)) + [TRIM, PLATES], ROOF, TRIM)
        less(k, -2)
    c = grown(o, -lean - 1.65)
    if which is not None:
        pts = [(*q, up(q) - 1.0) for q in c]
        with kept(k):
            line(k, pts + pts[:1], k.by(.22, .32, .5), which)
        for j in range(0, len(g), 2):
            # Sheets of light on the walls inside.
            a, b = spot(g, j, .82, -.5), spot(g, j, .18, -.5)
            l = math.dist(a, b)
            if l > 4:
                with k.wall(a, b):
                    sheet(k, (0, floor + .8, 0), (l, 0, 0), (0, min(2.2, deep * .45), 0), TUBE, which, (1, 1))
    gear(k, grown(g, -1.2), floor, r, n, (1.5, deep * 1.25), masts, high)


# ---- Words: joints, braces, frames, feet ----

def neck(k, o, z0, z1, out=-1.6, mat=MACHINE, which=None):
    """A dark storey between two tiers."""
    if k.far:
        return
    hull(k, [at_z(grown(o, out), z0 - .1), at_z(grown(o, out), z1 + .1)], mat, TRIM, TRIM)
    if which is not None and not k.far:
        hem(k, grown(o, out + .3), (z0 + z1) / 2, k.by(.14, .25, .3), which)


def braces(k, a, b, z0, z1, n, out=.6, w=.7, cross=True, mat=TRIM):
    """Between two heights of the wall from a to b: bars that cross, posts between them."""
    l = math.dist(a, b)
    with k.wall(a, b):
        for i in range(n):
            u, v = l * i / n, l * (i + 1) / n
            for p, q in (((u, z0), (v, z1)), ((u, z1), (v, z0)))[:2 if cross else 1]:
                k.bar((*p, out), (*q, out + (.12 if q[1] < p[1] else 0)), w, w, mat)
                less(k, 0, 1)
            if i:
                k.box(u - w / 2, u + w / 2, z0, z1, -SUNK, out + w, mat)
                less(k, 0)


def frame_(k, x0, x1, y0, y1, z0, z1, n=3, w=.6, mat=TRIM):
    """An open frame on a roof: posts, two rings of beams, a brace in some bays."""
    c = rect(x0, x1, y0, y1)
    if k.far:
        return
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        m = max(1, round(n * math.dist(a, b) / max(x1 - x0, y1 - y0)))
        for q in range(m):
            x, y = lerp(a[0], b[0], q / m), lerp(a[1], b[1], q / m)
            k.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0 - .1, z1, mat)
            less(k, 0)
            if k.near and q % 2 == 0:
                k.bar((x, y, z0), (lerp(a[0], b[0], (q + 1) / m), lerp(a[1], b[1], (q + 1) / m), z1), w * .5, w * .5, mat)
        for z in (z1, lerp(z0, z1, .5)) if k.near else (z1,):
            k.bar((*a, z), (*b, z), w, w, mat)


def bay(k, a, b, z, h, r, which=0, out=.5, lip=True):
    """In the wall from a to b a work bay, its doors open: light, a frame, a lip over it, a lamp or two."""
    l = math.dist(a, b)
    with k.wall(a, b):
        with kept(k):
            sheet(k, (0, z, out), (l, 0, 0), (0, h, 0), STALL, which, (l, h))
        if k.far:
            return
        if lip:
            k.box(-.6, l + .6, z + h, z + h + .8, -1.0, out + 1.6, TRIM)
            less(k, 0)
        if k.near:
            for x in (-.5, l):
                k.box(x, x + .5, z, z + h, -1.0, out + .9, TRIM)
                less(k, 0)
            k.box(-.6, l + .6, z - .5, z, -1.0, out + 1.0, TRIM)
            less(k, 0)


def root(k, o, r, z=98, h=0.0, which=AMBER, gears=10, wall=PLATES, body=False):
    """The foot of a tower where it comes up among the decks: a wider plated stump, its edge planed, bays of light low
    down, plant on it."""
    q = random.Random(int(r.random() * 1e9))
    i = grown(o, -2.2)
    at = lambda _: o
    if k.far:
        (x0, x1), (y0, y1) = [(min(p[e] for p in o) + 5, max(p[e] for p in o) - 5) for e in (0, 1)]
        with kept(k):
            k.box(x0, x1, y0, y1, 40, z, wall, ROOF)
            return less(k, 0)
    P = shaft(k, at, (0, z - 3), q, None, (5, 14), .8, .2, .04, wall, (None, STONE, PIERS), over=1.4 if k.near else 1.0, low=52)
    hull(k, [at_z(o, z - 3.1), at_z(i, z), at_z(grown(i, -.8), z), at_z(grown(i, -.8), z - 1.0)], [STONE, TRIM, TRIM], ROOF, TRIM)
    n = len(o)
    for j in range(n):
        l = math.dist(o[j], o[(j + 1) % n])
        if l > 16 and which is not None:
            f, w = q.uniform(.12, .5), min(q.uniform(8, 16), l * .4) / l
            bay(k, spot(o, j, f, .9), spot(o, j, f + w, .9), z - 13, 5.5, q, j % 4)
    if k.near:
        hem(k, grown(o, .15), z - 3.2, .12, which if which is not None else ICE)


# ---- The three great towers ----

def deco(k, p, s):
    """The blade: a very tall slab, straight at its head; two thirds of the way up one long side swells by a few metres and
    falls straight from there. A lower slab is fused to one flank, a drum to the foot of the other; the head is planed, its
    roof full of light, one white slot under it."""
    r, t = random.Random(s * 11 + 1), 900.0
    # (Its front has a fold in it, a third of the way along.)
    def o(L, R, D, B, f=1.4):
        return [(-L, -D), (lerp(-L, R, .36), -D - f), (R, -D + 1.0), (R, B), (-L, B)]
    at = through([(0, o(38, 50, 24, 22, 3.4)), (430, o(36, 47.5, 22.5, 21, 3.0)), (552, o(35, 46.5, 22, 20.5, 2.8)), (644, o(34, 36, 19.5, 19.5, 1.9)), (866, o(33.5, 34.5, 18.5, 18.5, 1.6))])
    zs = (0, 430, 552, 644, 866)
    shaft(k, at, zs, r, t, (3.5, 10), .85, .20, .07, PIERS, (None, None, STONE, PLATES), over=1.5, blind=(3,))
    with laid(k):
        head = at(866)
        crown(k, head, 866, r, 15, 3.0, 9, FLOOD, .10, (-1, 0), n=12, masts=3, high=20)
        slot(k, at, zs, 1, .30, 786, 852, 1.5, FLOOD)
        # The shoulder: a slab let into the flank, half as high.
        sh = straight(rect(-59, -30, -10, 18), rect(-55, -30, -7.5, 16), 0, 470)
        shaft(k, sh, (0, 470), r, None, (3, 7), .7, .15, .30, PLATES, (None, STONE), over=1.2, blind=(1,))
        crown(k, rect(-55, -36, -7.5, 16), 470, r, 7, 2.0, 4, ICE, .15, (1, 0), n=5, masts=1, high=14)
        # The drum at the other foot, and behind it a third thing, lower.
        n = k.by(20, 12, 7)
        dr = straight(ring(46, -13, 26, n), ring(44, -12, 22.5, n), 0, 292)
        shaft(k, dr, (0, 292), r, None, (2.5, 9), .6, .10, .22, PIERS, (None, PLATES, STONE), over=1.0)
        crown(k, dr(292), 292, r, 6, 1.6, 4, AMBER, n=7, masts=1, high=10)
        bk = straight(rect(-24, 38, 12, 43), rect(-22, 36, 12, 38), 0, 236)
        shaft(k, bk, (0, 236), r, None, (4, 10), .8, .2, .12, PLATES, (None, STONE, PIERS), over=1.0, blind=(0,))
        crown(k, rect(-22, 36, 21.5, 38), 236, r, 5, 1.8, 3.5, None, n=8, masts=1, high=14)
        root(k, [(-74, -38), (30, -54), (78, -36), (78, 40), (20, 56), (-68, 46)], r, 97)
        if k.far:
            return
        pips(k, at, 1, .55, .92, 200, 420, r, 26)
        pips(k, at, 0, .1, .8, 96, 200, r, 16)
        pips(k, at, 4, .1, .8, 480, 700, r, 14)
        # Two storeys lit, a line down the edge of the shoulder, a red light at each corner of the head.
        storey(k, at, 1, .06, .55, 540, 3.4)
        strip(k, [(*spot(sh(z), 0, .04, .75), z) for z in (330, 462)], (0, -1, 0), k.by(.4, .6, 1), TEAL)
        for x, y in head[:1] + head[2:]:
            beacon(k, x * .985, y * .97, 867.5, k.by(.5, .8, 1))


def fin(k, p, s):
    """The obelisk: four sides that lean together all the way to a small faceted point, its corners planed, tiny windows
    on one face alone; against its foot half a tower, hollow and open to the sky."""
    r, t = random.Random(s * 4 + 9), 800.0
    base = lambda w, c: facet(square(0, 0, 2 * w), c)[0]
    at = through([(0, base(35, 9)), (250, base(28, 8)), (752, base(13.5, 4.8))])
    zs = (0, 250, 752)
    # (Facets first: sides 1, 3, 5, 7 are the great faces.)
    big = [j for j in range(8) if math.dist(at(0)[j], at(0)[(j + 1) % 8]) > 20]
    q = random.Random(s + 77)
    P = [plating(q, math.dist(at(0)[j], at(0)[(j + 1) % 8]), (3, 8), .8, .18, 0, (None, STONE, PLATES), 1.4) for j in range(8)]
    l = math.dist(at(0)[big[0]], at(0)[(big[0] + 1) % 8])
    P[big[0]] = [(0.0, .09, 0.0, None), (.09, .30, .5, STONE), (.30, .37, -.6, BANDS), (.37, .41, .7, TRIM), (.41, .50, -.6, BANDS), (.50, .56, -1.8, MACHINE), (.56, .80, .45, PLATES), (.80, .91, .9, None), (.91, 1.0, 0.0, None)]
    shaft(k, at, zs, r, t, step=.8, wall=PIERS, over=1.7, blind=range(8), P=P)
    with laid(k):
        # The point: planed twice, and a light in it.
        a, b, c = at(752), base(9.4, 3.8), base(3.0, 1.2)
        hull(k, [at_z(a, 751.8), at_z(grown(a, -.6), 756), at_z(b, 772), at_z(c, 787)], [TRIM, STONE, STONE], TRIM, TRIM)
        if not k.far:
            for j in range(0, 8, 1 if k.near else 2):
                line(k, [(*b[j], 772.2), (*b[(j + 1) % 8], 772.2)], k.by(.16, .3, .4), FLOOD)
        mast_(k, 0, 0, 786, 13, r, 1)
        for z, h in ((640, 6), (418, 8), (250, 5)) if not k.far else ():
            # Dark storeys, a hand's breadth in.
            o = grown(at(z), .95)
            hull(k, [at_z(o, z), at_z(grown(at(z + h), .95), z + h)], MACHINE, TRIM, TRIM)
            for e in (z, z + h):
                k.prism(grown(at(e), 1.4), e - .4, e + .4, TRIM, TRIM, TRIM)
        j = big[0]
        pips(k, at, j, .28, .52, 470, 740, r, 40, (.6, 1.0))
        pips(k, at, j, .1, .85, 100, 330, r, 22)
        slot(k, at, zs, big[1], .5, 560, 640, .8, ICE) if not k.far else None
        # Half a tower: three walls and nothing between them, light down its throat.
        w = 24
        ho = through([(0, [(20, -32), (53, -28), (53, 26), (20, 30)]), (356, [(13, -21), (36, -19), (36, 18), (13, 20)])])
        P2 = shaft(k, ho, (0, 356), r, None, (3, 8), .8, .2, .14, PLATES, (None, STONE), over=1.4, top=TRIM, blind=(3,))
        o = ho(356)
        if k.far:
            strip(k, [(38.6, -20.2, 230), (36.7, -19.6, 350)], (.7, -.7, 0), 2.2, TEAL)
        else:
            # (Its inside, seen from above; its three walls end at three heights.)
            i, deep = [(15, -19.4), (34.4, -17.4), (34.4, 16.4), (15, 18.4)], 356 - 74
            v = [(x, y, z) for z in (357.2, deep) for x, y in i]
            raw(k, v, [((j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j), PIERS, 0, None) for j in range(4)] + [((4, 5, 6, 7), ROOF, 0, None)])
            for x0, x1, y0, y1, z1 in ((34.2, 36.2, -19.2, 18.2, 374), (14, 34.6, -21.0, -17.8, 367), (14, 34.6, 16.8, 19.8, 361)):
                stand(k, x0, x1, y0, y1, 355, z1, STONE, TRIM)
            for y in (-10, 0, 10):
                k.bar((14, y, 359), (35, y, 359), 1.0, 1.2, TRIM)
            strip(k, [(*spot(ho(z), 1, .05, .8), z) for z in (232, 350)], (1, 0, 0), k.by(.7, 1, 2), TEAL)
            glare(k, 17.5, -14, 358, 2.4, 4, 2, FLOOD, 1)
            storey(k, ho, 1, .15, .9, 300)
        root(k, soft(1, 0, 99, 94, 22, 1), r, 95, which=WARM)


def twin(k, p, s):
    """The wide slab: three tiers, each set back a metre or two over a dark joint where the braces show; in a notch of its
    head a sheet of pale light, open frames on its roof."""
    r, t = random.Random(s * 3 + 7), 700.0
    o = lambda w, d, c=5.0: soft(0, 0, 2 * w, 2 * d, c, 1)
    # (Its sides: 5 the front, 7 the right, 1 the back, 3 the left; between them the planed corners.)
    tiers = [((0, 262), (58, 27), (55, 25)), ((270, 452), (52.6, 23), (51.4, 22.2)), ((459, 640), (49.6, 20.6), (48.4, 20))]
    shaft(k, straight(o(58, 27), o(55, 25), 0, 262), (0, 262), r, t, (4, 11), .9, .22, .14, PIERS, (None, PLATES, STONE), over=1.4)
    with laid(k):
        for i, ((z0, z1), a, b) in enumerate(tiers):
            at = straight(o(*a), o(*b), z0, z1)
            if i:
                n0 = o(*tiers[i - 1][2])
                neck(k, o(a[0] + .6, a[1] + .6), tiers[i - 1][0][1] - .2, z0 + .2, -2.2, MACHINE, (None, VIOLET, None)[i])
                shaft(k, at, (z0, z1), r, None, (4, 11), .9, .22, .09, PIERS, (None, PLATES, STONE, STONE), over=1.5)
            if not k.far:
                c = o(*b)
                hem_ = [at_z(grown(c, .5), z1 - 1.4), at_z(grown(c, .5), z1 - .2), at_z(grown(c, -1.2), z1 + .6)]
                hull(k, hem_, [TRIM, STONE], ROOF, TRIM)
                if i < 2 and k.near:
                    w, d = tiers[i + 1][1]
                    for q, u, v in ((1, (-w + 4, -d - .4), (w - 4, -d - .4)), (2, (w - 4, d + .4), (-w + 4, d + .4))):
                        braces(k, u, v, z1 + .4, tiers[i + 1][0][0] + .6, 9, .1, .55)
                for q in range(3):
                    pips(k, at, 5 if q % 2 == 0 else 1, .05 + .3 * q, .30 + .3 * q, z0 + 90 * (i == 0), z1 - 12, r, 18)
        # Low down on the broad side: great braces over the plates.
        lo = straight(o(58, 27), o(55, 25), 0, 262)
        for j in (5, 1) if not k.far else ():
            for f0, f1 in ((.06, .24), (.62, .94)):
                a, b = spot(lo(150), j, f0, 1.6), spot(lo(150), j, f1, 1.6)
                braces(k, a, b, 104, 150, 2 if f1 - f0 > .25 else 1, .8, 1.3)
        # The head: two walls, a notch between them with the sheet in it.
        w, d = 47.6, 19.4
        for x0, x1, y0, y1, z1 in ((-w, -30, -d, d, 672), (-2, w, -d, d, 668), (-30.5, -1.5, -d + 6, d, 676)):
            c = rect(x0, x1, y0, y1)
            shaft(k, straight(c, c, 0, 1), (639, z1 - 4), r, None, (3, 8), .7, .2, .08, STONE, (None, PLATES), over=.8 if k.near else 0, low=640)
            crown(k, c, z1 - 4, r, 4.5, 1.2, 4, FLOOD if x0 != -2 else ICE, n=7, masts=2, high=20)
        with k.wall((-29.5, -d + 1.2), (-2.5, -d + 1.2)):
            board(k, (0, 645, 0), (27, 0, 0), (0, 13, 0), SCREEN, 2, (14, 6.5), 1.0)
            if k.near:
                for y in (643.6, 658.4):
                    k.box(-.5, 27.5, y, y + 1.0, -3, 1.2, TRIM)
                tube(k, (0, 660.4, .6), (27, 660.4, .6), .2, VIOLET)
        frame_(k, 6, 40, -12, 12, 667, 682, 4, .8)
        frame_(k, -44, -34, -10, 10, 671, 690, 2, .7)
        if k.near:
            glare(k, 40, 12, 668, .6, 3, 1.6, FLOOD, 5)
        root(k, soft(0, 0, 142, 92, 20, 1), r, 99, which=ICE)
        if not k.far:
            # A stair of lower slabs at one end.
            for x, h, w_ in ((62, 190, 9), (-63, 150, 7)):
                c = rect(x - w_, x + w_, -17, 15)
                shaft(k, straight(c, grown(c, -1.2), 0, h), (0, h), r, None, (3, 7), .7, .15, .2, PLATES, (None, STONE), over=1.2)
                crown(k, grown(c, -1.2), h, r, 4, 1.4, 3, AMBER, n=4, masts=1, high=10)


# ---- Words: the machined ground ----

def along(q, v, a, b, u0, u1):
    """A box of the plan, said along the long way of its lot (v) and across it."""
    return (a, b, u0, u1) if v else (u0, u1, a, b)


def ribs(k, q, z, h, n, v, mat=TRIM, share=.45):
    """Thin bars side by side; v: they lie along x."""
    u0, u1 = (q[2], q[3]) if v else (q[0], q[1])
    for i in range(n):
        a, b = lerp(u0, u1, (i + .5 - share / 2) / n), lerp(u0, u1, (i + .5 + share / 2) / n)
        stand(k, *along(q, v, *((q[0], q[1]) if v else (q[2], q[3])), a, b), z, z + h, mat)
        less(k, *((2, 4) if v else (1, 3)))


def leaf(k, q, z, r, calm, high):
    """One plate of a deck and what is on it: nothing, bars, a hatch, vents, rails, pipes, a lesser plate, a line of light."""
    x0, x1, y0, y1 = q
    w, d = x1 - x0, y1 - y0
    v, long, thin_ = w > d, max(w, d), min(w, d)
    c = r.random()
    if not k.near:
        if w * d > 22 and c < .9:
            stand(k, *q, z, z + r.uniform(.4, 1.0) * high, ROOF)
        return
    if c < .13 and long > 8 and thin_ < 4:
        # Nothing laid there: a trough, pipes and rails in it.
        a, b = (x0, x1) if v else (y0, y1)
        m = 2 if thin_ < 2.4 else 3
        for i in range(m):
            u = lerp(*((y0, y1) if v else (x0, x1)), (i + .5) / m)
            R = r.uniform(.12, .32)
            rod(k, [(a, u, z + R + .1), (b, u, z + R + .1)] if v else [(u, a, z + R + .1), (u, b, z + R + .1)], R, r.choice((TRIM, TRIM, STONE)), 4)
        n = max(2, int(long / 7))
        for i in range(n):
            t = lerp(a, b, (i + .5) / n)
            stand(k, *along(q, v, t - .3, t + .3, *((y0, y1) if v else (x0, x1))), z, z + .22, TRIM)
        return
    h = r.choice((.25, .4, .4, .8, 1.3, 2.0)) * high * .62 + r.uniform(0, .12)
    stand(k, *q, z, z + h, r.choice((STONE, PLATES, TRIM, STONE)), ROOF)
    z, i = z + h, inset(q, min(.35, thin_ * .14))
    if r.random() < calm or thin_ < 1.3:
        return
    c = r.random()
    if c < .17:
        ribs(k, i, z, r.uniform(.2, .7), max(2, int(thin_ / .9)), v, r.choice((TRIM, STONE, MACHINE)))
    elif c < .30 and long > 5:
        n = int(long / r.uniform(.9, 1.5))
        m = r.uniform(.45, .9) * n
        part = (i[0], lerp(i[0], i[1], m / n), i[2], i[3]) if v else (i[0], i[1], i[2], lerp(i[2], i[3], m / n))
        ribs(k, part, z, r.uniform(.25, .8), min(26, int(m)), not v, r.choice((TRIM, MACHINE)))
    elif c < .46 and thin_ > 2.4:
        s = min(thin_ * .36, 3.2)
        n = min(3, max(1, int(long / (3 * s))))
        for a in range(n):
            t = (a + .5) / n
            x, y = (lerp(i[0], i[1], t), (y0 + y1) / 2) if v else ((x0 + x1) / 2, lerp(i[2], i[3], t))
            stand(k, x - s, x + s, y - s, y + s, z, z + .35, TRIM)
            stand(k, x - s * .8, x + s * .8, y - s * .8, y + s * .8, z + .3, z + .62, r.choice((STONE, PLATES, HULL)) if r.random() < .25 else STONE, ROOF)
    elif c < .60:
        for f in (.16, .84):
            u = lerp(*((i[2], i[3]) if v else (i[0], i[1])), f)
            stand(k, *along(q, v, *((i[0], i[1]) if v else (i[2], i[3])), u - .14, u + .14), z, z + .35, TRIM)
        if long > 9 and r.random() < .5:
            t = r.uniform(.2, .7)
            a, b = (lerp(x0, x1, t), lerp(x0, x1, t) + 3.4) if v else (lerp(y0, y1, t), lerp(y0, y1, t) + 3.4)
            stand(k, *along(q, v, a, b, *((i[2], i[3]) if v else (i[0], i[1]))), z + .3, z + r.uniform(1.4, 2.6), r.choice((HULL, MACHINE, MACHINE)), TRIM)
    elif c < .72 and long > 6:
        a, b = (i[0], i[1]) if v else (i[2], i[3])
        for m in range(2):
            u, R = lerp(*((i[2], i[3]) if v else (i[0], i[1])), .3 + .4 * m), r.uniform(.14, .34)
            u_ = lambda t, e: (t, u, e) if v else (u, t, e)
            rod(k, [u_(a, z), u_(a, z + .9), u_(b, z + .9), u_(b, z)], R, r.choice((TRIM, STONE)), 4)
    elif c < .86 and thin_ > 2.2:
        j = inset(q, thin_ * r.uniform(.16, .28))
        g = r.uniform(.3, .75)
        j = (j[0], lerp(j[0], j[1], g), j[2], j[3]) if v else (j[0], j[1], j[2], lerp(j[2], j[3], g))
        stand(k, *j, z, z + r.uniform(.5, 1.7), r.choice((STONE, MACHINE, PLATES)), ROOF)
    elif c < .93 and long > 6:
        # A line of light let in between two blades.
        a, b = (i[0], i[1]) if v else (i[2], i[3])
        u = lerp(*((i[2], i[3]) if v else (i[0], i[1])), .5)
        s = along(q, v, a, b, u - .22, u + .22)
        sheet(k, (s[0], s[2], z + .12), (s[1] - s[0], 0, 0), (0, s[3] - s[2], 0), TUBE, r.choice((FLOOD, ICE, ICE, WARM)), (1, 1))
        for e in (-.42, .26):
            stand(k, *along(q, v, a, b, u + e, u + e + .16), z, z + .4, TRIM)
    else:
        for f in (.12, .88):
            u = lerp(*((i[2], i[3]) if v else (i[0], i[1])), f)
            stand(k, *along(q, v, *((i[0], i[1]) if v else (i[2], i[3])), u - .1, u + .1), z, z + .04, HULL)


def machined(k, q, z, r, grain=1.0, calm=.34, high=1.6, long=None, gap=.55, o=None):
    """A deck worked all over: strips of unequal width in long straight lines, each cut here and there, channels between.
    o: an outline nothing leaves."""
    if k.far or min(q[1] - q[0], q[3] - q[2]) < 1.5:
        return
    x0, x1, y0, y1 = q
    v = (x1 - x0 > y1 - y0) if long is None else long
    (u0, u1), (a0, a1) = ((y0, y1), (x0, x1)) if v else ((x0, x1), (y0, y1))
    u = u0
    while u < u1 - .7:
        b = min(grain * r.choice((1.5, 2.3, 3.4, 5.2, 7.6)), u1 - u)
        b = u1 - u if u1 - u - b < 1.4 else b
        a = a0
        while a < a1 - .7:
            l = max(4.0, (a1 - a0) * r.choice((.16, .28, .45, .7, 1.0)))
            l = a1 - a if a1 - a - l < 3 else l
            if o:
                inside = lambda l: all(holds(o, x, y) for e, f, g, h in (along(q, v, a - .8, a + l + .8, u - .8, u + b + .8),) for x in (e, f) for y in (g, h))
                while l > 3 and not inside(l):
                    l -= 2.0
                if l <= 3:
                    a += 2.0
                    continue
            c = along(q, v, a, a + l - (gap if a + l < a1 - .1 else 0), u, u + b - (gap if u + b < u1 - .1 else 0))
            leaf(k, c, z, random.Random(int(r.random() * 1e9)), calm, high)
            a += l
        u += b


def deckmass(k, q, z0, z1, r, bevel=.9, wall=STONE, lip=.35, plates_=True, grain=1.0, calm=.34, high=1.6, long=None, sunk=False):
    """A flat mass of the ground, from its trench up: plated sides, a lid that sticks out a hand's breadth over a dark joint,
    its edge planed; on it a machined deck. sunk: its deck lies a step under its rim."""
    o = rect(*q) if isinstance(q[0], (int, float)) else q
    q = (min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o))
    if k.far:
        with kept(k):
            hull(k, [at_z(o, z0), at_z(o, z1)], wall, ROOF, TRIM)
            less(k, -2)
        w, d = q[1] - q[0], q[3] - q[2]
        if grain and w * d > 900:
            # (Two long plates on it: enough to break the flat.)
            c = (lerp(q[0], q[1], .06), lerp(q[0], q[1], .7), lerp(q[2], q[3], .1), lerp(q[2], q[3], .38)) if w > d else (lerp(q[0], q[1], .1), lerp(q[0], q[1], .38), lerp(q[2], q[3], .06), lerp(q[2], q[3], .7))
            stand(k, *c, z1, z1 + high * 1.1, STONE, ROOF)
        return
    if k.near and plates_:
        shaft(k, lambda _: o, (z0, z1 - bevel - 1.3), r, None, (4, 13), .5, .16, .05, wall, (None, PLATES, PIERS), over=.5, low=z0 + 2)
        neck(k, o, z1 - bevel - 1.4, z1 - bevel - .6, -.7, TRIM)
    else:
        hull(k, [at_z(o, z0), at_z(o, z1 - bevel - .6)], wall, ROOF, TRIM)
        less(k, -2)
    e, i = grown(o, lip), grown(o, lip - bevel * 1.3)
    if sunk:
        g = grown(i, -1.4)
        hull(k, [at_z(e, z1 - bevel - .7), at_z(e, z1 - bevel), at_z(i, z1), at_z(g, z1), at_z(grown(g, -.3), z1 - bevel - .36)], [TRIM, STONE, STONE, TRIM], ROOF, TRIM)
        z1 -= bevel + .36
    else:
        hull(k, [at_z(e, z1 - bevel - .7), at_z(e, z1 - bevel), at_z(i, z1)], [TRIM, STONE], ROOF, TRIM)
    if len(o) == 4 and grain:
        d = bevel * 1.3 + (2.2 if sunk else .5)
        machined(k, inset(q, d), z1, r, grain, calm, high, long)


def ground(k, r, tall, z, o=None, wide=(6, 18), files=.16, wall=PLATES, streets=True):
    """What a block stands on: a plated mass, blind down to the streets but for files of light and a few bays, its roof the
    bottom of the trenches."""
    o = o or soft(0, 0, 102, 102, 5, 1)
    n = len(o)
    at = lambda _: o
    shaft(k, at, (0, z), r, tall, wide, 1.0, .18, files, wall, (None, STONE, PIERS), over=1.0, low=4)
    if k.far or not streets:
        return
    q = random.Random(int(r.random() * 1e9))
    with laid(k):
        for j in range(n):
            a, b = o[j], o[(j + 1) % n]
            l = math.dist(a, b)
            if l < 30:
                continue
            f, w = q.uniform(.1, .7), q.uniform(9, 18) / l
            # (Never a light under the street: what is under it is drawn out for kilometres.)
            bay(k, spot(o, j, f, 1.0), spot(o, j, f + w, 1.0), max(z - q.uniform(12, 24), 4 + 2 * j), q.uniform(4, 7), q, j % 4)
            f = q.uniform(.05, .8)
            storey(k, at, j, f, f + q.uniform(.08, .16), max(z - q.uniform(26, 34), 3 + j), 3.0, HALL + j % 4, 1.3)
            for i in range(k.by(3, 1, 0)):
                # Long pipes, a tube of light, up the wall and along it.
                u = q.uniform(.05, .95)
                strip(k, [(*spot(o, j, u, 1.5), y) for y in (max(z - q.uniform(20, 34), 3), z - q.uniform(2, 12))], (*(Vector(spot(o, j, u, 1)) - Vector(spot(o, j, u, 0))), 0), .5, (ICE, AMBER, WARM)[i])
            if k.near:
                for i in range(3):
                    y, R = z - 4 - 7 * i - q.uniform(0, 4), q.uniform(.4, .9)
                    f0 = q.uniform(.03, .5)
                    f1 = f0 + q.uniform(.2, .45)
                    rod(k, [(*spot(o, j, f0, 0), y), (*spot(o, j, f0, 1.4 + R), y), (*spot(o, j, f1, 1.4 + R), y), (*spot(o, j, f1, 0), y)], R, r.choice((TRIM, STONE)), 5)


def trench(k, a, b, w, z, top, r, which=ICE, cross=True, light=.8, pipes=2):
    """What lies in a trench along x or along y, from a to b, w wide: a line of light between two kerbs, pipes, beams from edge
    to edge, now and then a plate over it."""
    v = abs(b[0] - a[0]) > abs(b[1] - a[1])
    l, (x, y) = (b[0] - a[0] if v else b[1] - a[1]), a
    with k.frame(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(0 if v else PI / 2, 4, "Z")):
        if which is not None:
            g = w * r.choice((-.2, 0, .2))
            sheet(k, (0, g - light / 2, z + .5), (l, 0, 0), (0, light, 0), TUBE, which, (1, 1))
            for e in (g - light / 2 - .5, g + light / 2 + .1) if not k.far else ():
                stand(k, 0, l, e, e + .4, z, z + .9, TRIM)
        if k.far:
            return
        for i in range(k.by(pipes, 0, 0)):
            u, R = w * (.36 - .15 * i) * (1 if i % 2 else -1), r.uniform(.3, .7)
            rod(k, [(0, u, z + R + .3), (l, u, z + R + .3)], R, r.choice((STONE, TRIM)), 5)
        if cross:
            t = r.uniform(3, 9)
            while t < l - 4:
                h = r.uniform(lerp(z, top, .35), top - 1.5)
                q = r.random()
                if q < .55 or not k.near:
                    k.box(t, t + r.uniform(.6, 1.2), -w / 2 - .2, w / 2 + .2, h, h + 1.0, TRIM)
                elif q < .8:
                    k.box(t, t + r.uniform(4, 9), -w / 2 - .2, w / 2 + .2, h, h + .7, PLATES, ROOF)
                else:
                    stand(k, t, t + r.uniform(2, 5), -w * .4, w * .1, z, z + r.uniform(1.5, 4), MACHINE, TRIM)
                t += r.uniform(6, 17) * k.by(1, 2, 1)


def blind_(k, q, z0, z1, r, lid="gear", files=.12, wall=PLATES, tilt=0.0, bevel=2.0):
    """A big blind box: plated sides, few lights, its head planed and its roof sunk."""
    o0, o1 = rect(*q), rect(*inset(q, tilt))
    at = straight(o0, o1, z0, z1)
    shaft(k, at, (z0, z1 - bevel), r, None, (3, 9), .6, .18, files, wall, (None, STONE, PIERS), over=1.4, low=z0 + 1)
    o = at(z1 - bevel)
    if lid == "gear":
        crown(k, o, z1 - bevel, r, bevel + .8, 1.2, 3.2, r.choice((FLOOD, ICE, None)), n=8, masts=1, high=14)
    else:
        hull(k, [at_z(o, z1 - bevel - .1), at_z(grown(o, -bevel * .8), z1)], STONE, ROOF, TRIM)
        machined(k, inset(q, tilt + bevel + .4), z1, r, .8, .3, 1.2)


def chimney(k, x, y, z, R, h, r):
    """A short stack: a foot, hoops, a mouth."""
    if k.far:
        with kept(k):
            return stand(k, x - R, x + R, y - R, y + R, z, z + h, STONE)
    n = k.by(10, 5, 4)
    if k.lod == 1:
        with kept(k):
            return k.lathe([(R * 1.3, z - .1), (R, z + h * .2), (R, z + h), (R * .7, z + h - 1.2)], n, [STONE, STONE, MACHINE], (x, y), top=MACHINE, flags=(1,))
    k.lathe([(R * 1.35, z - .1), (R * 1.3, z + h * .12), (R, z + h * .2), (R * .86, z + h * .92), (R, z + h * .94), (R, z + h), (R * .7, z + h), (R * .7, z + h - 1.2)], n, [TRIM, TRIM, STONE, TRIM, TRIM, TRIM, MACHINE], (x, y), top=MACHINE, flags=(1,))
    if k.near:
        for f in (.42, .68):
            k.lathe([(R * 1.02, z + h * f), (R * 1.02, z + h * f + .5)], n, TRIM, (x, y), top=TRIM, flags=(1,))
        beacon(k, x + R * .9, y, z + h + .3, .2)


def portal(k, a, b, w, z, h, r, load=True):
    """A gantry astride something: two pairs of legs, a girder, its trolley, a white lamp under it."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    s = Vector((-d.y, d.x, 0)) * w / 2
    if k.far:
        with kept(k):
            k.bar((*(a - d * 3).xy, z + h + 1), (*(b + d * 3).xy, z + h + 1), w * .7, 2.2, TRIM)
            return less(k, 0, 1)
    for e in (a, b):
        for m in (-1, 1):
            k.bar((*(e + s * m * 1.5).xy, z - .1), (*(e + s * m * .5).xy, z + h), .9, .9, TRIM)
        if k.near:
            k.bar((*(e - s * 1.1).xy, z + h * .4), (*(e + s * 1.1).xy, z + h * .4), .6, .6, TRIM)
            k.bar((*(e - s * 1.7).xy, z + .5), (*(e + s * 1.7).xy, z + .5), 1.4, 1.0, STONE)
    for m in (-.5, .5):
        k.bar((*(a - d * 3 + s * m).xy, z + h + .8), (*(b + d * 3 + s * m).xy, z + h + .8), .8, 1.8, SHELL if k.near else TRIM)
    c = a.lerp(b, r.uniform(.3, .7))
    k.bar((*(c - d * 2.4).xy, z + h + 2.4), (*(c + d * 2.4).xy, z + h + 2.4), w * .9, 1.6, HULL)
    if k.near:
        k.bar((*(c - d * 1.6).xy, z + h - .5), (*(c + d * 1.6).xy, z + h - .5), 1.4, .3, TRIM)
        lit(k, FLOOD)
        if load:
            k.bar((c.x, c.y, z + h), (c.x, c.y, z + h * .5), .14, .14, TRIM)
            k.bar((*(c - d * 2.2).xy, z + h * .45), (*(c + d * 2.2).xy, z + h * .45), 2.4, 2.2, MACHINE)


def ramp(k, a, b, w, thick=1.2, kerb_=True, which=None):
    """A slope from one deck to another."""
    a, b = Vector(a), Vector(b)
    k.bar(a - Vector((0, 0, thick / 2)), b - Vector((0, 0, thick / 2)), w, thick, TRIM, ROOF)
    d = (b - a).cross(Vector((0, 0, 1))).normalized() * w / 2
    if kerb_ and not k.far:
        for m in (-1, 1):
            k.bar(a + d * m + Vector((0, 0, .4)), b + d * m + Vector((0, 0, .4)), .4, 1.0, STONE)
        if which is not None:
            line(k, [a + d * .92 + Vector((0, 0, .35)), b + d * .92 + Vector((0, 0, .35))], k.by(.12, .2, .3), which)


# ---- Blocks: the four first ----

def court(k, p, s):
    """The pit: a flat ring of decks round a square hole thirty metres deep, its floor alight, a gantry astride it, a slope
    that goes down along one side."""
    r, z = random.Random(s * 7 + 1), 38
    ground(k, r, 90, z)
    with laid(k):
        d = lambda q, h, **a: deckmass(k, q, z, h, r, **a)
        d((-52, -22, -52, 21), 66, long=False)
        d((-17.5, 24, -52, -21), 63)
        d((28, 52, -52, -4), 70, sunk=True)
        d((28, 52, 0, 26), 60, grain=.8)
        d((-52, 8, 27, 52), 68)
        blind_(k, (13, 52, 31, 52), z, 86, r, tilt=.8)
        # The pit: lamps on its floor, stairs of plates down its sides.
        for i, (q, h) in enumerate((((-21, -16, -20, 20), 52), ((22.5, 27, -20, 26), 48), ((-16, 22, 21, 26), 55))):
            stand(k, *q, z, h, PLATES, ROOF)
            machined(k, q, h, r, .7, .3, .8)
        well(k, (-10, 13, -14, -1), z + .6)
        for x in (-12, 0, 13) if not k.far else ():
            stand(k, x - 1.4, x + 1.4, -18, 18, z, z + 2.4, MACHINE, ROOF)
        if k.near:
            machined(k, (-15, 21, 0, 19), z, r, .8, .2, 1.2)
        trench(k, (-19.8, -52), (-19.8, -21), 4, z, 62, r, ICE)
        trench(k, (26, -52), (26, -4), 4, z, 60, r, TEAL)
        trench(k, (-52, 24), (28, 24), 5.4, z, 60, r, ICE)
        ramp(k, (20, -19, z + .5), (-14, -19, 62.4), 4, which=AMBER)
        portal(k, (-24, 4), (29.5, 4), 8, 68.5, 11, r)
        glare(k, 27, 27, 69, 2.2, 3.4, 1.8, FLOOD, 6)
        for i in range(3):
            chimney(k, -47 + 8 * i, 46.5, 69, 1.9, r.uniform(9, 13), r)
        mast_(k, 40, -46, 68, 19, r)
        mast_(k, -49, -49, 67, 14, r)


def terrace(k, p, s):
    """Three great plates slid over one another like scales, each with a planed lip and light under it; the highest carries a
    sharp-edged house that leans."""
    r, z = random.Random(s * 5 + 2), 42
    ground(k, r, 100, z)
    with laid(k):
        a = [(-52, -52), (52, -52), (52, -8), (30, 6), (-52, 6)]
        # (Their ends a hand's breadth out of line.)
        b = [(-52.3, -12), (18, -12), (34, 0), (51.7, 0), (51.7, 30), (-52.3, 30)]
        c = [(-52.6, 14), (8, 14), (22, 28), (52.3, 28), (52.3, 52), (-52.6, 52)]
        # (What shows of each beside the next.)
        va = [(-52, -52), (52, -52), (52, -9), (36, -3), (17, -15), (-52, -15)]
        vb = [(-52, -12), (18, -12), (34, 0), (52, 0), (52, 25), (23, 25), (7, 11), (-52, 11)]
        for i, (o, h, o_) in enumerate(((a, 57, va), (b, 66, vb), (c, 76, c))):
            deckmass(k, o, z, h, r, 1.6, lip=1.8, grain=0)
            machined(k, (-51.5, 51.5, o_[0][1] + .5, max(y for _, y in o_)), h, r, (1.2, .8, 1.0)[i], .4, 1.5, True, o=o_)
            if i:
                # Light under the lip, along the plate below.
                k_ = [(-51.5, o[0][1] - .5), (o[1][0], o[1][1] - .5), (o[2][0] + .3, o[2][1] - .4), (52, o[2][1] - .4)]
                line(k, [(x, y, h - 2.6) for x, y in k_], k.by(.22, .4, .8), (ICE, TEAL)[i - 1])
        # The house: a wedge, blind, one bent line of light on its edge.
        w = through([(75, [(-30, 24), (-4, 24), (-4, 46), (-30, 46)]), (88, [(-29, 26), (-8, 26), (-8, 45), (-29, 45)]), (96, [(-28, 32), (-14, 32), (-14, 44), (-28, 44)])])
        shaft(k, w, (75, 88, 96), r, None, (3, 6), .5, .2, .12, PIERS, (None, STONE), over=1.2, low=76)
        crown(k, w(96), 96, r, 2.6, 1, 2, FLOOD, n=4, masts=1, high=6)
        strip(k, [(*spot(w(z_), 0, .985, .4), z_) for z_ in (76, 88, 96)], (.7, -.7, 0), k.by(.35, .5, 1), AMBER)
        for x in (-46, -40):
            chimney(k, x, 47, 76, 1.7, 12, r)
        mast_(k, 47, 47, 76, 20, r)
        if k.far:
            return
        ramp(k, (44, -20, 57.6), (44, 1.5, 66.4), 6, which=ICE)
        glare(k, 48, 22, 67, 1.2, 3, 1.6, FLOOD, 7)
        bay(k, (-44, -12.6), (-30, -12.6), 58.2, 5, r, 1)


def works(k, p, s):
    """The heat of it all: two ribbed halls side by side, their ends open and lit, a trench of pipes between; along the back a
    row of short stacks."""
    r, z = random.Random(s * 9 + 4), 36
    ground(k, r, 85, z, files=.08)
    with laid(k):
        for i, (y0, y1) in enumerate(((-51, -23), (-14, 14))):
            c, w = (y0 + y1) / 2, (y1 - y0) / 2
            # A hall: upright sides, shoulders cut aslant, a flat back with a slot of light in it.
            sec = [(-w, z), (w, z), (w, 52), (w - 7, 61 - 2 * i), (-w + 7, 61 - 2 * i), (-w, 52)]
            x0, x1 = -50 + 5 * i, 34 + 8 * i
            v = [(x, c + a, b) for x in (x0, x1) for a, b in sec]
            m = 6
            k.put(v, [((j, (j + 1) % m, m + (j + 1) % m, m + j)[::-1], SHELL if j in (2, 4) else ROOF if j == 3 else PLATES, 0, None) for j in range(m)] + [(tuple(range(m)), STONE, 0, None), (tuple(reversed(range(m, 2 * m))), STONE, 0, None)])
            top = 61 - 2 * i
            sheet(k, (x0 + 4, c - .8, top + .25), (x1 - x0 - 8, 0, 0), (0, 1.6, 0), TUBE, (FLOOD, ICE)[i], (1, 1))
            for j in range(k.by(12, 5, 0)):
                x = lerp(x0 + 1.5, x1 - 1.5, j / k.by(11, 4, 1))
                k.beam([(x, c - w - .4, 50), (x, c - w - .4, 52.4), (x, c - w + 6.7, top + .8), (x, c + w - 6.7, top + .8), (x, c + w + .4, 52.4), (x, c + w + .4, 50)], 1.1, 1.0, TRIM)
            for e in (-1, 1) if k.near else ():
                stand(k, x0 + 3, x1 - 3, c + e * 2.2 - .5, c + e * 2.2 + .5, top, top + 1.5, STONE, TRIM)
                for j in range(9):
                    x = lerp(x0 + 6, x1 - 6, j / 8)
                    stand(k, x - 1.6, x + 1.6, c + e * 4.6 - 1, c + e * 4.6 + 1, top, top + r.uniform(.8, 2.2), MACHINE, TRIM)
            bay(k, (x1 + .1, c - w + 4), (x1 + .1, c + w - 4), z + 1, 14, r, i)
        deckmass(k, (-52, 52, 21, 52), z, 57, r, sunk=False)
        for i in range(6):
            if not k.far or i in (0, 3, 5):
                chimney(k, -44 + 11 * i, 44, 57.5, 3.4, 20 + 5 * (i % 2), r)
        trench(k, (-52, -18.5), (52, -18.5), 8, z, 52, r, AMBER, pipes=4)
        trench(k, (-52, 17.5), (52, 17.5), 6, z, 52, r, ICE, pipes=3)
        deckmass(k, (40, 52, -52, -24), z, 50, r, grain=.7)
        mast_(k, 48, 48, 57, 18, r)
        if k.far:
            return
        blind_(k, (22, 48, 26, 40), 57, 74, r)
        for i in range(3):
            # Mains from the halls up to the stacks.
            x = -39 + 22 * i
            k.pipe([(x, 10, 56), (x, 19, 62), (x, 37, 62), (x, 40, 60)], 1.3, k.by(8, 5, 3), STONE)
        glare(k, 47, -48, 51, .8, 3.6, 2, FLOOD, 8)


def vaults(k, p, s):
    """Four long blind bars, unlike in height, with planed backs; deep between them the cold lines run from edge to edge; two
    bridges, a box that has slid half off."""
    r, z = random.Random(s * 3 + 8), 34
    ground(k, r, 95, z)
    with laid(k):
        for i, (y0, y1, h, x0, x1) in enumerate(((-52, -31, 64, -52, 46), (-25.5, -9, 72, -45, 52), (-3, 19, 60, -52, 52), (25, 52, 68, -52, 38))):
            deckmass(k, (x0, x1, y0, y1), z, h, r, 2.2, lip=.5, long=True, grain=(1, .8, 1.1, 1)[i], wall=(STONE, PIERS, STONE, PLATES)[i])
        trench(k, (-52, -28.2), (52, -28.2), 5, z, 62, r, ICE, light=1.2)
        trench(k, (-52, -6), (52, -6), 5.4, z, 58, r, FLOOD, light=.9)
        trench(k, (-52, 22), (52, 22), 5.4, z, 58, r, TEAL, light=1.1)
        blind_(k, (-6, 26, -22, 14), 60.5, 88, r, tilt=1.0, wall=STONE)
        deckmass(k, (42, 52, 25, 52), z, 56, r, grain=.7)
        portal(k, (-40, -26.5), (-40, 20.5), 7, 73, 8, r)
        mast_(k, 48, -20, 72.5, 20, r)
        chimney(k, -46, 47, 69, 1.8, 11, r)
        if k.far:
            return
        for x, y0, y1, h in ((-38, 17, 27, 61.5), (36, -34, -23, 65.5)):
            stand(k, x - 3, x + 3, y0, y1, h, h + 3.6, PLATES, ROOF)
            for e in (-3.2, 3.0):
                k.box(x + e, x + e + .2, y0, y1, h + 1.2, h + 1.6, TRIM)
                lit(k, WARM)
        for i in range(1, 4):
            chimney(k, -46 + 7 * i, 47, 69, 1.8, 11 + 2 * (i % 2), r)
        glare(k, -48, -11, 73, 2.6, 3.4, 1.8, FLOOD, 6)


# ---- The other first towers ----

def mass(k, r, knots, tall=None, **a):
    """A plated mass through outlines at their heights; its outline at any height, the heights where it bends."""
    at, zs = through(knots), tuple(z for z, _ in knots)
    shaft(k, at, zs, r, tall, **a)
    return at, zs


def arch(k, p, s):
    """Two slabs shoulder to shoulder that never touch: between them a cleft as deep as they are, ties across it, one thread of
    white light from the deck up; the lower one's head is cut aslant."""
    r, t = random.Random(s * 6 + 5), 450.0
    A = [(0, [(-39, -21), (-4.0, -23), (-4.0, 21), (-39, 19)]), (250, [(-34, -18), (-3.5, -20), (-3.5, 18), (-34, 16)]), (424, [(-26, -15), (-3.2, -16.5), (-3.2, 15), (-26, 13)])]
    B = [(0, [(4.0, -19), (40, -17), (40, 20), (4.0, 23)]), (190, [(3.6, -16), (34, -14), (34, 17), (3.6, 20)]), (318, [(3.4, -14), (25, -12.5), (25, 14), (3.4, 16)])]
    at, zs = mass(k, r, A, t, wide=(3, 7), step=.7, files=.08, mats=(None, STONE, PLATES), over=1.4)
    with laid(k):
        bt, bz = mass(k, r, B, wide=(3, 7), step=.7, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=1.4)
        crown(k, at(424), 424, r, 11, 2.0, 6, FLOOD, .22, (-1, 0), n=7, masts=2, high=14)
        crown(k, bt(318), 318, r, 26, 2.0, 5, ICE, .9, (-1, 0), n=6, masts=1, high=12)
        for y in (-13.5, 13.5):
            tube(k, (0, y, 88), (0, y * .9, 312), k.by(.45, .6, 1.4), FLOOD)
        if k.near:
            k.box(-4.5, 4.5, -11, 11, 60, 330, MACHINE)
            less(k, 0)
        if not k.far:
            for z in range(120, 330, k.by(34, 68, 99)):
                for y in (-15, 15):
                    k.box(-5, 5, y - 1.0, y + 1.0, z, z + 3.2, TRIM)
                    if k.near:
                        k.bar((-4, y, z + 14), (4, y, z + 3), .8, .8, TRIM)
            pips(k, at, 0, .1, .8, 110, 400, r, 34)
            pips(k, bt, 0, .2, .9, 110, 300, r, 26)
            storey(k, at, 0, .1, .85, 372)
            for q in range(2):
                strip(k, [(*spot(bt(z), 1, .96, .9), z) for z in (150 + 60 * q, 200 + 60 * q)], (1, .3, 0), k.by(.4, .6, 1), AMBER)
        root(k, soft(0, 0, 82, 62, 12, 1), r, 95)


def needle(k, p, s):
    """A pylon a man could not find a window in: a thin core that three blades hold up, collars, dishes low down, and red
    lights one over the other up to nine hundred metres."""
    r, t = random.Random(s * 8 + 3), 900.0
    c = lambda w: facet(square(0, 0, 2 * w), w * .5)[0] if not k.far else square(0, 0, 2 * w)
    knots = [(0, c(9.4)), (300, c(7.0)), (640, c(4.8)), (800, c(3.4))]
    mass(k, r, knots, t, wide=(1.6, 3.6), step=.35, files=.12, chan=.2, mats=(None, STONE), over=2.0, blind=(1, 5), pale=(STONE, TRIM))
    with laid(k):
        for i in range(3):
            a = .5 + i * TAU / 3
            h = (742, 566, 430)[i]
            k.fin(a, k.by(1.7, 1.9, 2.4), [(2, 18.6, 0), (2, 14.0, 180), (2, 9.6, h * .72), (2, 5.2 if h > 700 else 6.5, h)], PIERS)
            if k.near:
                for z in range(110, h - 40, 44):
                    # What stiffens them.
                    with k.at(turn=a):
                        R = lerp(16.4, 6, z / h)
                        k.bar((5, 0, z), (R, 0, z + 9), 2.5, .6, TRIM)
                line_ = [(lerp(18.6, 14, min(z / 180, 1)) if z < 180 else lerp(14.0, 9.6, (z - 180) / (h * .72 - 180)), z) for z in (92, 180, h * .72)]
                line(k, [((d + .2) * math.cos(a), (d + .2) * math.sin(a), z) for d, z in line_], .16, (ICE, TEAL, ICE)[i])
        for z, w in ((186, 11.0), (344, 8.6), (520, 7.4), (672, 6.2), (800, 4.6)):
            o = ring(0, 0, w, k.by(12, 8, 5))
            k.prism(o, z, z + k.by(2.2, 3, 4), TRIM, TRIM, TRIM)
            if not k.far:
                k.prism(grown(o, -1), z + 2.0, z + 6, MACHINE, ROOF, TRIM)
                for i in range(3):
                    a = i * TAU / 3 + .5
                    beacon(k, (w + .1) * math.cos(a), (w + .1) * math.sin(a), z + 1.1, k.by(.45, .7, 1))
        if not k.far:
            for i in range(5):
                a, z = r.uniform(0, TAU), 196 + 9 * i
                dish(k, 8.4 * math.cos(a), 8.4 * math.sin(a), z, r.uniform(1.8, 3.0), a + PI / 2, .3)
        k.lathe([(3.3, 806), (2.4, 838), (.9, 842), (.5, 893)], k.by(8, 6, 3), [STONE, TRIM, TRIM], flags=(0,))
        beacon(k, 0, 0, 894.5, k.by(.8, 1.2, 1.6))
        root(k, soft(0, 0, 32, 32, 7, 1), r, 96, which=ICE)


def lantern_tower(k, p, s):
    """A closed shaft whose last hundred metres are open: four blades go on up, and between them hangs a block of cold light."""
    r, t = random.Random(s * 6 + 1), 550.0
    f = lambda w, c: soft(0, 0, 2 * w, 1.8 * w, c, 1)
    at, zs = mass(k, r, [(0, f(38, 9)), (210, f(31, 8)), (404, f(26, 7))], t, wide=(3, 8), step=.8, files=.10, mats=(None, STONE, PLATES), over=1.5)
    with laid(k):
        o = f(24.4, 6.6)
        neck(k, f(26, 7), 403.8, 410, -2.4, MACHINE, ICE)
        # The light: a box of halls, dark floors through it.
        i = rect(-13.5, 13.5, -11.5, 11.5)
        for a, b in sides((-13.5, 13.5, -11.5, 11.5)):
            with k.wall(a, b):
                l = math.dist(a, b)
                sheet(k, (0, 412, 0), (l, 0, 0), (0, 84, 0), STALL, HALL + 2, (l, 84))
        k.box(-14.2, 14.2, -12.2, 12.2, 496, 503, STONE, TRIM)
        k.box(-14.2, 14.2, -12.2, 12.2, 409, 412, TRIM)
        for z in range(424, 496, k.by(12, 24, 99)) if not k.far else ():
            k.box(-14.4, 14.4, -12.4, 12.4, z, z + k.by(1.0, 1.6, 1), TRIM)
        # The blades: one to a corner, unequal, bent in at the head.
        for j, (sx, sy, h) in enumerate(((-1, -1, 540), (1, -1, 512), (1, 1, 528), (-1, 1, 500))):
            g = lambda z: lerp(1, .86, (z - 404) / 136)
            c = [(sx * 24, sy * 9), (sx * 24, sy * 21), (sx * 10, sy * 21), (sx * 10, sy * 18.5), (sx * 20.5, sy * 18.5), (sx * 20.5, sy * 9)]
            c = c if sx * sy > 0 else c[::-1]
            hull(k, [at_z(c, 403), at_z([(x * g(h - 26), y * g(h - 26)) for x, y in c], h - 26), [(x * g(h) * .94, y * g(h) * .94, h - (4 if abs(x) < 15 else 0)) for x, y in c]], [PLATES, STONE], TRIM, TRIM)
            beacon(k, sx * 23.4 * g(h) * .94, sy * 20.4 * g(h) * .94, h + .5, k.by(.5, .8, 1))
            if k.near:
                for z in (440, 470):
                    k.bar((sx * 20, sy * 16, z), (sx * 13, sy * 11, z + 6), .8, .8, TRIM)
        if k.far:
            return
        gear(k, rect(-13, 13, -11, 11), 503, r, 6, (1.5, 5), 1, 34)
        pips(k, at, 3, .05, .9, 100, 380, r, 40)
        slot(k, at, zs, 1, .5, 330, 396, 1.0, FLOOD)
        lo = straight(rect(26, 48, -20, 14), rect(26, 44, -18, 12), 0, 186)
        shaft(k, lo, (0, 186), r, None, (3, 7), .7, .2, .2, PLATES, (None, STONE), over=1.2, blind=(3,))
        crown(k, rect(27, 44, -18, 12), 186, r, 6, 1.6, 4, AMBER, n=5, masts=1, high=12)
        root(k, soft(4, 0, 104, 84, 16, 1), r, 97)


def strata(k, p, s):
    """A mountain of blind plates: five masses slid over one another, each less than the last, a dark lit joint between them,
    a court cut in the highest."""
    r, t = random.Random(s * 5 + 9), 320.0
    lay = [((-94, 92, -88, 90), 0, 104), ((-88, 60, -72, 82), 108, 186), ((-50, 76, -78, 52), 190, 208), ((-62, 34, -40, 62), 213, 270), ((-26, 44, -52, 24), 274, 292)]
    prev = None
    cut = lambda q, c=9: soft((q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2], c, 1)
    q, z0, z1 = lay[0]
    mass(k, r, [(0, cut(q)), (z1, cut(inset(q, 3)))], t, wide=(6, 18), step=1.1, files=.12, wall=PLATES, mats=(None, STONE, PIERS), over=1.0, low=60)
    with laid(k):
        for i, (q, z0, z1) in enumerate(lay):
            if i:
                neck(k, cut(inset(q, 4)), lay[i - 1][2] - .3, z0 + .3, 0, MACHINE, (None, ICE, AMBER, TEAL, ICE)[i])
                a = [(z0, cut(q)), (z1, cut(inset(q, 2)))]
                mass(k, r, a, wide=(5, 16), step=1.0, files=.12, wall=(PIERS, PLATES, PIERS, STONE)[i - 1], mats=(None, STONE, PIERS), over=1.0)
            e = inset(q, 3 if not i else 2)
            if k.far:
                continue
            o = cut(e)
            hull(k, [at_z(grown(o, .8), z1 - 2.4), at_z(grown(o, .8), z1 - .6), at_z(grown(o, -1.4), z1 + 1)], [TRIM, STONE], ROOF, TRIM)
            if i < 4:
                # What shows of each roof beside the next mass.
                n = lay[i + 1][0]
                for q_ in ((e[0] + 3, n[0] - 1, e[2] + 9, e[3] - 9), (n[1] + 1, e[1] - 3, e[2] + 9, e[3] - 9), (e[0] + 9, e[1] - 9, e[2] + 3, n[2] - 1), (e[0] + 9, e[1] - 9, n[3] + 1, e[3] - 3)):
                    machined(k, q_, z1 + 1, r, 1.5, .4, 2.2)
        crown(k, cut(inset(lay[4][0], 2)), 292, r, 9, 3, 8, FLOOD, .05, (1, 0), n=14, masts=3, high=18)
        if k.far:
            return
        for i, (x0, x1, y, z) in enumerate(((-40, -14, -88.2, 90), (20, 48, -88.2, 90), (-20, 12, -78.6, 194), (-70, -44, 90.4, 90))):
            bay(k, *(((x0, y), (x1, y)) if y < 0 else ((x1, y), (x0, y))), z, 7, r, i, 1.2)
        at = straight(cut(lay[0][0]), cut(inset(lay[0][0], 3)), 0, 112)
        for x, y in ((72, 60), (80, -40)):
            chimney(k, x, y, 105, 3.6, 38 if y > 0 else 30, r)


def cascade(k, p, s):
    """Three long blades side by side that go down like stairs, their backs cut aslant from end to end; the light runs in the
    two clefts between them."""
    r, t = random.Random(s * 9 + 2), 300.0
    parts = [((-104, 74, -88, -34), 126, 218), ((-96, 92, -26, 26), 160, 292), ((-86, 104, 34, 88), 108, 176)]

    def blade(q, lo, hi):
        """Its back climbs from its +x end to its -x end, in two slopes."""
        x0, x1, y0, y1 = q
        o = [(x0, y0), (lerp(x0, x1, .34), y0), (x1, y0), (x1, y1), (lerp(x0, x1, .34), y1), (x0, y1)]
        i = [(x0 + 5, y0 + 5), (lerp(x0, x1, .34), y0 + 5), (x1 - 4, y0 + 5), (x1 - 4, y1 - 5), (lerp(x0, x1, .34), y1 - 5), (x0 + 5, y1 - 5)]
        return o, i, [hi, hi - 6, lo, lo, hi - 6, hi]
    o, i, h = blade(*parts[1])
    q = parts[1][0]
    mass(k, r, [(0, rect(*q)), (150, rect(*inset(q, 2.4)))], t, wide=(6, 16), step=1.0, files=.12, wall=PIERS, mats=(None, STONE, PLATES), over=1.0, low=60)
    with laid(k):
        for n, (q, lo, hi) in enumerate(parts):
            if n != 1:
                mass(k, r, [(0, rect(*q)), (lo - 10, rect(*inset(q, 2.4)))], wide=(6, 16), step=1.0, files=.12, wall=(PLATES, 0, PIERS)[n], mats=(None, STONE, PIERS), over=1.0, low=60)
            o, i, h = blade(inset(q, 2.4), lo, hi)
            m = lerp(lo, hi, .52)
            top = [m if e in (1, 4) else z for e, z in enumerate(h)]
            # (Two slopes: steep to the head, then long and shallow.)
            hull(k, [at_z(o, lo - 10.2), [(*c, z - 7) for c, z in zip(o, top)], [(*c, z) for c, z in zip(i, top)]], [(PLATES, PIERS, PIERS)[n], STONE], ROOF, TRIM)
            if k.far:
                continue
            # Its high end, plumb: long plates, a slot of light.
            e0, w_ = q[0] + 2.4, q[3] - q[2] - 4.8
            u = q[2] + 3.4
            while u < q[3] - 5:
                g = min(r.uniform(3, 9), q[3] - 3.4 - u)
                a, b = lerp(lo, hi, r.uniform(0, .3)) - 10, hi - 9 - r.uniform(0, .3) * (hi - lo)
                if b - a > 12 and (k.near or g > 5):
                    k.box(e0 - r.uniform(.5, 1.9), e0 + .5, u, u + g - .5, a, b, r.choice((STONE, PLATES, PIERS)))
                    less(k, 0)
                u += g
            strip(k, [(e0 - 2.0, q[2] + w_ * .42, z) for z in (lerp(lo, hi, .3), hi - 14)], (-1, 0, 0), k.by(1.0, 1.4, 2), (ICE, FLOOD, TEAL)[n])
            x0, x1, y0, y1 = inset(q, 7.4)
            xm = lerp(inset(q, 2.4)[0], inset(q, 2.4)[1], .34)
            for a, b, z0, z1, w in ((x0 + 1, xm - 1, top[0], m, 5), (xm + 1, x1 - 1, m, lo, 8)):
                # Beams laid down the slopes, a sunk line of light among them.
                for e in range(k.by(w, 3, 0)):
                    y = lerp(y0 + 1, y1 - 1, (e + .5) / k.by(w, 3, 1))
                    if e == k.by(w, 3, 1) // 2:
                        strip(k, [(a, y, z0 + .4), (b, y, z1 + .4)], (0, 0, 1), 1.4, (ICE, FLOOD, TEAL)[n])
                        continue
                    k.bar((a, y, z0 + .2), (b, y, z1 + .2), r.uniform(1.4, 3.8), r.uniform(1.4, 3.2), r.choice((STONE, TRIM, PLATES)))
                for e in range(k.by(9, 0, 0)):
                    f, y = r.uniform(.05, .9), r.uniform(y0 + 2, y1 - 2)
                    x, z = lerp(a, b, f), lerp(z0, z1, f)
                    k.box(x - 2.2, x + 2.2, y - 1.6, y + 1.6, z - 4, z + r.uniform(1.5, 4), r.choice((MACHINE, STONE)), ROOF)
        for y, z in ((-30, 116), (30, 100)):
            sheet(k, (-88, y - 1, z - 14), (170, 0, 0), (0, 2, 0), TUBE, (FLOOD, ICE)[y > 0], (1, 1))
            for x in range(-80, 90, k.by(20, 40, 999)):
                k.box(x, x + 2.4, y - 5, y + 5, z, z + 4, TRIM)
        if k.far:
            return
        for n, (q, lo, hi) in enumerate(parts):
            for j in range(k.by(2, 1, 0)):
                mast_(k, q[0] + 9, lerp(q[2] + 8, q[3] - 8, j), hi - 1, 9 if n == 1 else 24, r)
            a = straight(rect(*q), rect(*inset(q, 2.4)), 0, lo - 10)
            storey(k, a, 1, .15, .8, lo - 24, 4)
            pips(k, a, 0, .05, .5, 95, lo - 12, r, 16)
            pips(k, lambda z, q=q: rect(*inset(q, 2.4)), 3, .1, .9, lo, hi - 14, r, 24)
        bay(k, (-60, -88.4), (-36, -88.4), 92, 9, r, 2, 1.4)


# ---- The square ----

def slope(k, q, z0, zs, wall, top=None, foot=None):
    """A block whose four upper corners are each at a height of their own; foot: its outline below, if another."""
    c, g = rect(*q), foot or rect(*q)
    hull(k, [at_z(g, z0), [(*p, z) for p, z in zip(c, zs)]], wall, top or wall, TRIM)
    less(k, -2)


def grating(k, q, z, which=WARM, step=.42):
    """Bars over a pit with light in it, in a frame one steps over."""
    x0, x1, y0, y1 = q
    v = x1 - x0 > y1 - y0
    sheet(k, (x0 + .1, y0 + .1, z + .012), (x1 - x0 - .2, 0, 0), (0, y1 - y0 - .2, 0), TUBE, which, (1, 1))
    for a in ((x0, x1, y0, y0 + .14), (x0, x1, y1 - .14, y1), (x0, x0 + .14, y0 + .14, y1 - .14), (x1 - .14, x1, y0 + .14, y1 - .14)):
        stand(k, *a, z, z + .05, TRIM)
    if k.near:
        l = (x1 - x0) if v else (y1 - y0)
        n = max(2, int(l / step))
        for i in range(n):
            t = lerp(x0 if v else y0, x1 if v else y1, (i + .5) / n)
            stand(k, *((t - .12, t + .12, y0 + .1, y1 - .1) if v else (x0 + .1, x1 - .1, t - .12, t + .12)), z, z + .042, TRIM)
            less(k, *((1, 3) if v else (2, 4)))


def seat(k, x, y, z, turn, l=3.6):
    """A bench: one thick plate on two feet set back, light under it."""
    with k.at(x, y, z, turn):
        hull(k, [at_z(rect(-l / 2, l / 2, -.30, .30), .26), at_z(rect(-l / 2, l / 2, -.32, .32), .40), at_z(rect(-l / 2 + .04, l / 2 - .04, -.28, .28), .46)], STONE)
        for e in (-l / 2 + .5, l / 2 - .5):
            stand(k, e - .16, e + .16, -.2, .2, 0, .27, TRIM)
        if k.near:
            tube(k, (-l / 2 + .15, .24, .24), (l / 2 - .15, .24, .24), .018, WARM)


def bollard(k, x, y, z, which=ICE):
    hull(k, [at_z(square(x, y, .30), z), at_z(square(x, y, .24), z + .70)], TRIM)
    less(k, -2)
    k.box(x - .11, x + .11, y - .11, y + .11, z + .70, z + .76, TRIM)
    lit(k, which)
    k.box(x - .13, x + .13, y - .13, y + .13, z + .76, z + .88, TRIM)


def parapet(k, h, e, gates):
    """Round the square a low wall of steel, its top planed, a dark joint and a thread of light at its foot; one opening to
    a side, never in the middle, two slabs to each."""
    for q, at in enumerate(gates):
        with k.at(turn=q * PI / 2):
            y, up = -e + .6, h + .012 * q
            for a, b in ((-e + .4, at - 7), (at + 7, e - .4)):
                stand(k, a, b, y - .22, y + .16, h, up + .16, TRIM)
                tube(k, (a, y + .19, up + .10), (b, y + .19, up + .10), .022, (ICE, WARM)[q % 2])
                v = [(-.34, .15), (.30, .15), (.24, .92), (.06, 1.08), (-.34, 1.08)]
                m = len(v)
                n = max(1, round((b - a) / 5.2)) if k.near else 1
                for i in range(n):
                    # In lengths, a finger's breadth between them.
                    u0, u1 = lerp(a, b, i / n) + .02, lerp(a, b, (i + 1) / n) - .02
                    p = [(x, y + c, up + d) for x in (u0, u1) for c, d in v]
                    k.put(p, [((j, m + j, m + (j + 1) % m, (j + 1) % m), PLATES if j == 1 else STONE, 0, None) for j in range(m)] + [(tuple(range(m)), TRIM, 0, None), (tuple(reversed(range(m, 2 * m))), TRIM, 0, None)])
                    if k.near:
                        x = (u0 + u1) / 2
                        k.box(x - .5, x + .5, y + .22, y + .31, up + .42, up + .70, TRIM)
                        less(k, 0)
                k.box(a, b, y - .10, y - .04, up + 1.22, up + 1.28, TRIM)
                for i in range(n + 1 if k.near else 0):
                    x = lerp(a + .1, b - .1, i / n)
                    k.box(x - .03, x + .03, y - .10, y - .04, up + 1.05, up + 1.24, TRIM)
            for x, l in ((at - 7.35, .6), (at + 7.35, -.6)):
                hull(k, [at_z(rect(x - .32, x + .32, y - .75, y + .95), h - .02), [(x - .32, y - .55, h + 3.9), (x + .32, y - .55, h + 3.9), (x + .32, y + .5, h + 3.3), (x - .32, y + .5, h + 3.3)]], STONE, STONE, TRIM)
                less(k, -2)
                u = x + (.36 if l > 0 else -.36)
                tube(k, (u, y + .3, h + .4), (u, y + .1, h + 3.0), .025, FLOOD)


def gate(k, h, r):
    """The monument: two slabs of steel thirty metres high that lean towards one another over black water, and stop before they
    touch; one walks between them on a line of light."""
    x, y = 27.0, 28.0
    if k.far:
        for m in (-1, 1):
            hull(k, [at_z(rect(*sorted((x + m * 6, x + m * 11)), y - 9, y + 9), h - .3), at_z(rect(*sorted((x + m * .8, x + m * 2.4)), y - 6, y + 6), h + 16.6)], STONE)
        return
    # The basin: a kerb, water as still as glass, the way across it.
    q = (x - 17, x + 17, y - 16, y + 16)
    for a in ((q[0] - .5, q[1] + .5, q[2] - .5, q[2] + .1), (q[0] - .5, q[1] + .5, q[3] - .1, q[3] + .5), (q[0] - .5, q[0] + .1, q[2] + .1, q[3] - .1), (q[1] - .1, q[1] + .5, q[2] + .1, q[3] - .1)):
        stand(k, *a, h, h + .34, STONE)
    raw(k, [(q[0], q[2], h + .16), (q[1], q[2], h + .16), (q[1], q[3], h + .16), (q[0], q[3], h + .16)], [((0, 1, 2, 3), WATER, 0, None)])
    for i in range(k.by(9, 1, 0)):
        n = k.by(9, 1, 1)
        a, b = lerp(q[2] - 1.6, q[3] + 1.6, i / n) + .03, lerp(q[2] - 1.6, q[3] + 1.6, (i + 1) / n) - .03
        stand(k, x - 2.3, x + 2.3, a, b, h, h + .30, STONE)
    for e in (-2.5, 2.42):
        k.box(x + e, x + e + .08, q[2] - 1.5, q[3] + 1.5, h + .18, h + .27, TRIM)
        lit(k, FLOOD)
    for m, tall in ((-1, 17.6), (1, 15.4)):
        # Each slab: three thick plates one before the other, seams, a bright inner edge.
        lean = lambda z, d: x + m * lerp(6.4 + d, 1.0 + d * .5, z / 17.6)
        for d0, d1, y0, y1, z1, mat in ((0, 1.6, -7.6, 7.6, tall, STONE), (1.65, 3.0, -8.6, 6.2, tall - 2.4, PLATES), (3.05, 4.6, -6.4, 8.4, tall - 5.6, PIERS)):
            lo = rect(*sorted((lean(0, d0), lean(0, d1))), y + y0, y + y1)
            hi = rect(*sorted((lean(z1, d0), lean(z1, d1))), y + y0 * .82, y + y1 * .82)
            hull(k, [at_z(lo, h - .1), at_z(hi, h + z1 - .5), at_z(grown(hi, -.18), h + z1)], [mat, STONE], TRIM, TRIM)
            less(k, -2)
        if k.near:
            # (Joints across the inner face; clamps at the foot.)
            for z in (3.2, 7.4, 11.6, 15.2):
                u = lean(z, -.05)
                k.box(*sorted((u, u + m * .3)), y - 7.8 * lerp(1, .82, z / 19), y + 7.8 * lerp(1, .82, z / 19), h + z, h + z + .10, TRIM)
            for y_ in (-6, -2, 2, 6):
                u = lean(0, 4.6)
                slope(k, (*sorted((u - m * .4, u + m * 1.3)), y + y_ * .95 - .5, y + y_ * .95 + .5), h + .1, [h + (2.4 if (c == 0) == (m > 0) else .7) for c in (0, 1, 1, 0)], TRIM)
            for y_ in (-7.7, 7.7):
                line(k, [(lean(.6, .1), y + y_, h + .6), (lean(tall - .6, .1), y + y_ * .82, h + tall - .6)], .05, FLOOD)
        else:
            tube(k, (lean(.6, 0), y - 7.8, h + .6), (lean(tall - .6, 0), y - 6.4, h + tall - .6), .12, FLOOD)


def guard(k, h, r):
    """The house on the square: low, plated, blind but for one long opening where the hall is, its roof a slope of plates; plant
    and masts behind, a lamp over the door."""
    x0, x1, y0, y1 = -50.0, -20.0, 7.0, 50.0
    if k.far:
        return stand(k, x0, x1, y0, y1, h - .2, h + 11, PLATES, ROOF)
    # The mass: a plinth, a wall that leans back, a lid with a deep lip.
    base, up = rect(x0, x1, y0, y1), rect(x0, x1 - 1.4, y0 + 1.4, y1)
    at = through([(h - .1, base), (h + 8.6, up)])
    P = [plating(random.Random(5 + j), l, (2.2, 6.0), .22, .10, 0, (None, STONE, PIERS), .9) for j, l in enumerate((30, 43, 30, 43))]
    hull(k, [folded(at(z), P if k.near else [coarse(p, .22) for p in P], z) for z in (h - .1, h + 8.6)], PLATES, ROOF, TRIM, matters(P) if k.near else None)
    less(k, -2)
    lid = grown(up, 1.5)
    hull(k, [at_z(grown(up, -.6), h + 8.5), at_z(grown(up, -.6), h + 9.2)], MACHINE, TRIM, TRIM)
    hull(k, [at_z(lid, h + 9.1), at_z(lid, h + 9.9), [(*p, h + (10.6 if p[0] > -30 else 13.4)) for p in grown(lid, -1.0)]], [TRIM, STONE], ROOF, TRIM)
    # The hall, open on the walk (+x): posts, a floor of light behind glass, a canopy, two steps.
    with k.wall((x1, y0 + 4), (x1, y1 - 14)):
        l = y1 - y0 - 18
        sheet(k, (0, h + .34, .42), (l, 0, 0), (0, 5.2, 0), STALL, HALL + 3, (l, 5.2))
        for y, t, o in ((h + 5.5, .5, 2.8), (h + .04, .30, 1.5), (h + .02, .16, 2.4)):
            k.box(-.8, l + .8, y, y + t, -.6, o, STONE if y < h + 1 else TRIM, STONE)
            less(k, 0)
        if k.near:
            n = 9
            for i in range(n + 1):
                x = l * i / n
                k.box(x - .16, x + .16, h + .2, h + 5.5, -.4, .95, TRIM)
                less(k, 0, 2, 4)
                k.box(x - .05 + l / n / 2, x + .05 + l / n / 2, h + .3, h + 5.5, -.4, .55, TRIM) if i < n else None
            for y in (h + 1.1, h + 3.4):
                k.box(0, l, y, y + .06, -.4, .52, TRIM)
            tube(k, (-.6, h + 5.44, 2.5), (l + .6, h + 5.44, 2.5), .035, WARM)
            for i in range(5):
                x = l * (i + .5) / 5
                k.box(x - .5, x + .5, h + 5.40, h + 5.50, 1.0, 1.4, LAMP)
        board(k, (l + 2.2, h + 6.2, .9), (5.2, 0, 0), (0, 1.2, 0), LETTERS, 4, (4, 1), .12)
    # The short side, on the walk (-y): a great door half up, pipes, a ladder, cabinets.
    with k.wall((x0, y0), (x1, y0)):
        k.box(5.5, 14.5, h, h + 5.6, -.5, .75, TRIM)
        less(k, 0)
        sheet(k, (6.1, h + .1, .80), (7.8, 0, 0), (0, 2.5, 0), STALL, 2, (7.8, 2.5))
        k.box(6.0, 14.0, h + 2.6, h + 5.0, .3, .95, PLATES)
        less(k, 0)
        if k.near:
            ribs_ = 7
            for i in range(ribs_):
                k.box(6.2 + 1.13 * i, 6.5 + 1.13 * i, h + 2.7, h + 4.9, .9, 1.05, TRIM)
                less(k, 0)
            k.box(5.2, 14.8, h + 5.6, h + 5.9, -.5, 2.2, TRIM)
            less(k, 0)
            tube(k, (6, h + 5.54, 1.9), (14, h + 5.54, 1.9), .04, FLOOD)
            for x, w, y, t in ((16.2, 1.1, .2, 1.9), (17.6, .8, .2, 1.4), (18.8, 1.6, .1, 2.2), (2.2, 1.2, .2, 2.0)):
                k.box(x, x + w, h + y, h + y + t, -.4, .8, MACHINE)
                less(k, 0)
                k.box(x + .12, x + w - .12, h + y + .15, h + y + t - .15, .7, .84, STONE)
                less(k, 0)
            for x, R in ((21.6, .16), (22.1, .10), (22.5, .10), (4.2, .13)):
                k.pipe([(x, h, .55), (x, h + 8.4, .35)], R, 6, TRIM)
            for x in (25.0, 25.5):
                rod(k, [(x, h + .2, .7), (x, h + 9.6, .6)], .035, TRIM, 4)
            for i in range(26):
                k.box(25.0, 25.5, h + .5 + .34 * i, h + .54 + .34 * i, .60, .66, TRIM)
            k.box(27.2, 28.6, h, h + 2.4, -.4, .48, TRIM)
            less(k, 0)
            k.box(27.3, 28.5, h, h + 2.3, -.3, .54, STONE)
            less(k, 0)
            k.box(27.5, 28.3, h + 2.6, h + 2.72, -.2, .8, LAMP)
    if k.near:
        # What the roof carries.
        for x, y, w, d, t in ((-45, 14, 5, 6, 3.4), (-44, 24, 7, 7, 2.6), (-46, 36, 4, 9, 4.2), (-37, 44, 6, 4, 2.4)):
            stand(k, x - w / 2, x + w / 2, y - d / 2, y + d / 2, h + 11, h + 13 + t, MACHINE, ROOF)
        dish(k, -44, 24, h + 15.4, .85, .9, .7)
        for x, y, t in ((-48, 48, 10), (-46.5, 47, 7), (-48, 12, 8)):
            mast_(k, x, y, h + 13, t, r)
        k.pipe([(-40, 9, h + 12.6), (-40, 46, h + 12.6)], .35, 6, TRIM)


def sunk_way(k, h, r):
    """The way down: a long mouth in the ground between two leaning walls, light coming up out of it; by it the gratings."""
    x0, x1, y0, y1 = -47.0, -23.0, -38.0, -30.0
    if k.far:
        return stand(k, x0, x1, y0, y1, h, h + 3, TRIM)
    for y, m in ((y0, -1), (y1, 1)):
        slope(k, (x0, x1, *sorted((y, y + m * .7))), h, (h + 3.8, h + 1.0, h + 1.0, h + 3.8), STONE)
        slope(k, (x0 + 2, x1 + 1.5, *sorted((y + m * .7, y + m * 1.2))), h, (h + 2.9, h + .5, h + .5, h + 2.9), PLATES)
        tube(k, (x0 + .3, y - m * .06, h + 2.6), (x1 - .5, y - m * .06, h + .5), .03, FLOOD)
    stand(k, x0 - .6, x0, y0 - .7, y1 + .7, h, h + 3.8, TRIM)
    slope(k, (x0 - .6, x0 + 9, y0 - .9, y1 + .9), h + 3.7, (h + 4.5, h + 4.1, h + 4.1, h + 4.5), STONE)
    # (The ground is whole: what looks like the pit is dark plates and lit treads.)
    n = k.by(22, 6, 0)
    for i in range(n):
        x = lerp(x1 - .4, x0 + 1, i / max(1, n))
        w = (x1 - x0 - 1.4) / n
        stand(k, x - w * .86, x, y0 + .1, y1 - .1, h, h + .05 + .001 * i, TRIM)
        if k.near and i % 2 == 0:
            k.box(x - w * .98, x - w * .88, y0 + .4, y1 - .4, h + .01, h + .035, TRIM)
            lit(k, FLOOD if i > 12 else WARM)
    sheet(k, (x0 + .08, y1 - .4, h + .2), (0, -(y1 - y0 - .8), 0), (0, 0, 3.2), STALL, HALL + 1, (7.2, 3.2))
    for i in range(3):
        grating(k, (-47 + 8.6 * i, -41 + 8.6 * i, -47.5, -44.5), h, (WARM, ICE, WARM)[i])
    grating(k, (-21.5, -19.7, -47, -22), h, ICE)
    if k.near:
        for i in range(4):
            # Vents: leaning hoods in a row.
            x = -45 + 6.6 * i
            slope(k, (x - 1.1, x + 1.1, -25.4, -23.0), h, (h + 1.2, h + 1.2, h + 2.6, h + 2.6), PLATES, STONE)
            for q in range(4):
                k.box(x - .9, x + .9, -25.5, -25.38, h + .22 + .24 * q, h + .34 + .24 * q, TRIM)


def tribune(k, h, r):
    """Across the walk: four thick plates laid one on the other like a stair to sit on, their backs to the void; three blades
    stand in them, a light down each."""
    q = (6.0, 47.0, -48.5, -21.0)
    if k.far:
        return stand(k, *q, h, h + 1.6, STONE)
    for i in range(4):
        a = (q[0] + 2.6 * i, q[1] - .9 * i, q[2], q[3] - 4.3 * i)
        z0, z1 = h + .46 * i, h + .46 * (i + 1)
        c = [(a[0], a[2]), (a[1], a[2]), (a[1], a[3]), (a[0] + 3.0, a[3]), (a[0], a[3] - 3.0)]
        hull(k, [at_z(grown(c, -.16), z0 - .02), at_z(grown(c, -.16), z0 + .16)], TRIM)
        less(k, -1, -2)
        hull(k, [at_z(c, z0 + .15), at_z(c, z1 - .05), at_z(grown(c, -.05), z1)], STONE, STONE, TRIM)
        if k.near:
            pts = [(*p, z0 + .11) for p in grown(c, -.10)]
            line(k, [pts[2], pts[3], pts[4], pts[0]], .018, (WARM, ICE)[i % 2])
            for j in range(4 - i):
                x = lerp(a[0] + 6, a[1] - 5, (j + .5) / (4 - i))
                stand(k, x - 1.4, x + 1.4, a[3] - 1.5, a[3] - .9, z1, z1 + .06, HULL if (i + j) % 5 == 0 else TRIM)
    top = h + 1.84
    for i, (x, t) in enumerate(((20, 12.5), (28.5, 15.6), (37, 10))):
        c = rect(x - .55, x + .55, -46.6, -40.4)
        hull(k, [at_z(c, top - .1), [(x - .55, -46.0, top + t), (x + .55, -46.0, top + t), (x + .55, -42.6, top + t - 2.2), (x - .55, -42.6, top + t - 2.2)]], (STONE, PIERS, STONE)[i], STONE, TRIM)
        less(k, -2)
        k.box(x - .9, x + .9, -47.0, -40.0, top - .02, top + .5, TRIM)
        tube(k, (x, -40.36, top + .6), (x, -42.5, top + t - 2.4), k.by(.06, .1, .2), FLOOD)
        if k.near:
            for z in (3.4, 7.2):
                k.box(x - .62, x + .62, -46.4, -41.0 - z * .1, top + z, top + z + .08, TRIM)
    if k.near:
        for x in (8.4, 45.4):
            stand(k, x - 1.2, x + 1.2, -19.6, -18.6, h, h + 1.0, STONE)
            tube(k, (x - 1.1, -18.56, h + .08), (x + 1.1, -18.56, h + .08), .02, WARM)


def square_afar(k, p, s):
    """The square: dark stone and great plates of steel, level with the deck; two broad walks free across it. In one corner two
    slabs that lean together over black water, in the next a low plated house with a lit hall, a mouth that leads down, a
    tribune of thick plates with three blades; round it all a wall one can lean on."""
    h, r, e = 90.0, random.Random(s + 3), 52.0
    o = rect(-49, 49, -49, 49)
    shaft(k, lambda _: o, (0, h - 7), random.Random(s + 5), 90, (6, 16), 1.0, .2, .14, PIERS, (None, STONE, PLATES), over=.6, low=10)
    with k.heap("body"):
        c = rect(-e, e, -e, e)
        k.loft([(rect(-49.4, 49.4, -49.4, 49.4), h - 7.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 3.4), (rect(-51.4, 51.4, -51.4, 51.4), h - 1.5), (c, h - 1.4), (c, h)], [TRIM, PLATES, TRIM, STONE], DECK, TRIM)
    k.cap = 107
    gates = (-9.6, -4.0, 9.6, 12.0)
    # The ground: a way of steel sheets down each walk, dark bands beside it, threads of light let in flush; the rest dark stone
    # with long plates of machined deck.
    ways = [(rect(-51.5, 51.5, -11.6, -3.4), STONE), (rect(-14.0, -5.4, -51.5, 51.5), STONE)]
    bands_ = [(rect(-51.5, 51.5, y, y + .5), TRIM) for y in (-15.4, -12.1, -3.4, .2)] + [(rect(x, x + .5, -51.5, 51.5), TRIM) for x in (-17.6, -14.5, -5.4, -2.4)]
    threads = [(rect(-51.5, 51.5, y, y + .09), LAMP) for y in (-11.9, -3.2)] + [(rect(x, x + .09, -51.5, 51.5), LAMP) for x in (-14.3, -5.2)]
    plates_ = [(rect(-1.6, 7.0, 5, 50), PLATES), (rect(-51, -18.4, -20.6, -16.2), PLATES), (rect(0, 50, -20.2, -16.2), PLATES), (rect(4, 50, 2, 9.4), STONE), (rect(-50, -19, 2.2, 6.0), STONE)]
    seams = [(rect(x, x + .18, -51, -16), TRIM) for x in (4.6, 48.2)] + [(rect(-51, 51, y, y + .18), TRIM) for y in (-28, 47)]
    k.inlay(h, DECK, k.by(plates_ + seams + ways + bands_ + threads, ways + bands_[:4] + threads[:2], []))
    with laid(k):
        for q, at in enumerate(gates if not k.far else ()):
            # A step out over the canyon at each opening of the wall.
            with k.at(turn=q * PI / 2):
                o_ = [(at - 6, -e + .5), (at - 4.6, -54.8), (at + 4.6, -54.8), (at + 6, -e + .5)]
                hull(k, [at_z([(lerp(at, x, .8), lerp(-e + .5, y, .4)) for x, y in o_], h - 2.6), at_z(o_, h - .7), at_z(o_, h)], TRIM, STONE, TRIM)
                if k.near:
                    tube(k, (at - 4.4, -54.86, h - .35), (at + 4.4, -54.86, h - .35), .05, FLOOD)
        if not k.far:
            for j, (a, b) in enumerate(sides((-49, 49, -49, 49))):
                # Its flanks: bays, a storey alight, the lip lit from under.
                l = math.dist(a, b)
                for f, w, z, t in ((.1 + .06 * j, 16, h - 24, 7), (.56 - .05 * j, 22, h - 33, 5)):
                    u, v = Vector(a).lerp(Vector(b), f), Vector(a).lerp(Vector(b), f + w / l)
                    bay(k, tuple(u), tuple(v), z, t, r, j, 1.3)
                line(k, [(*Vector(a).lerp(Vector(b), f) * 1.012, h - 7.5) for f in (.02, .98)], k.by(.10, .2, .3), (ICE, WARM)[j % 2])
        gate(k, h, r)
        guard(k, h, r)
        sunk_way(k, h, r)
        tribune(k, h, r)
        if k.far:
            return
        parapet(k, h, e, gates)
        if k.near:
            fittings(k, h, r)


def fittings(k, h, r):
    """What stands about: benches, posts with a light in them, low walls, boxes of cable, two work lights; people."""
    from recettes_verre import someone
    for x, y, t in ((8, 4.6, 0), (15, 4.6, 0), (30, 4.6, 0), (45, 4.6, 0), (1.4, 12, PI / 2), (1.4, 22, PI / 2), (1.4, 38, PI / 2), (-1.4, -27, -PI / 2), (-1.4, -36, -PI / 2), (-19, -20, 0), (-30, -19.2, PI), (-40, -19.2, PI), (14, -18.4, PI), (30, -18.4, PI)):
        seat(k, x, y, h, t)
    for i in range(7):
        for x, y in ((-1.7, 6.5 + 6.4 * i), (-18.2, -23 - 4 * i)):
            if -50 < y < 50:
                bollard(k, x, y, h, (ICE, WARM)[i % 2])
        x = 6.5 + 6.9 * i
        bollard(k, x, 1.6 if abs(x - 19.25) > 1.2 and abs(x - 38.5) > 1.2 else 2.6, h, ICE)
    # Low walls on the bare side, a slot of light in each.
    for x0, x1, y in ((3.6, 7.6, 46.2), (47.4, 50.2, 20.0), (47.4, 50.2, 34.0)):
        slope(k, (x0, x1, y, y + .8), h, (h + .7, h + 1.5, h + 1.5, h + .7), STONE)
        sheet(k, (x0 + .3, y - .02, h + .22), (x1 - x0 - .6, 0, 0), (0, 0, .10), TUBE, WARM, (1, 1))
    for x, y, t in ((-19.2, -47.8, .3), (47.6, -18.4, 2.4)):
        # A work light on a mast of its own.
        hull(k, [at_z(square(x, y, .9), h), at_z(square(x, y, .5), h + 1.2), at_z(square(x, y, .3), h + 10.6)], [STONE, TRIM])
        less(k, -2)
        with k.at(x, y, h + 10.2, t):
            k.box(-1.7, 1.7, -.2, .2, 0, .9, TRIM)
            for i in range(4):
                sheet(k, (-1.55 + .8 * i, -.23, .08), (.66, 0, 0), (0, -.05, .7), TUBE, FLOOD, (1, 1))
    for x, y in ((-18.9, 3.4), (2.6, -17.6), (4.4, 48.6), (-22, -21.2)):
        stand(k, x - .55, x + .55, y - .35, y + .35, h, h + 1.5, MACHINE, TRIM)
        k.box(x - .5, x + .5, y - .40, y - .34, h + .12, h + 1.4, STONE)
        k.box(x + .28, x + .36, y - .43, y - .39, h + .9, h + 1.1, TRIM)
        lit(k, GREEN if x < 0 else AMBER)
    for x, y, t, w in ((-1.9, -18.2, .3, 4), (-18.3, 1.0 + 4, -.4, 4)):
        # A board that tells the way, in nobody's writing.
        with k.at(x, y, h, t):
            stand(k, -.5, .5, -.09, .09, 0, 2.7, TRIM)
            sheet(k, (-.4, -.10, .9), (.8, 0, 0), (0, 0, 1.6), SHEET, w + 8, (1, 3))
    crowd = [(r.uniform(-15, -4), r.uniform(4, 48)) for _ in range(5)] + [(r.uniform(-42, 42), r.uniform(-13, -1)) for _ in range(9)] + [(r.uniform(-15.5, -3.5), r.uniform(-44, -17)) for _ in range(4)]
    crowd += [(27.4, 22), (26.2, 25), (28, 41), (8, 8), (9.2, 7.4), (-18.6, 20), (-18.4, 31), (-19, 31.8), (14, -20), (24, -19.4), (40, -17.6), (-21.6, -33), (-44, -20), (5, 30), (5.8, 30.6)]
    for x, y in crowd:
        if math.hypot(x, y) > 3.5 and not (abs(abs(x) - 9.9) < 2.5 and abs(y + 7.15) < 2.5):
            a = r.uniform(0, TAU)
            someone(k, x, y, h, a, r)
            if r.random() < .3:
                someone(k, x + .75 * math.cos(a + 1.57), y + .75 * math.sin(a + 1.57), h, a + r.uniform(-.2, .2), r)


# ---- Small things ----

def speeder(k, p, s):
    """A flying car: a wedge of plates, a slot for a window, a line of light ahead and one behind."""
    if k.far:
        with k.heap("body"):
            hull(k, [at_z(rect(-3.3, 3.3, -1.1, 1.1), .3), at_z(rect(-2.6, 1.4, -.8, .8), 1.5)], TRIM)
        return
    lo = [(-3.3, -1.0), (2.2, -1.15), (3.3, -.55), (3.3, .55), (2.2, 1.15), (-3.3, 1.0)]
    with k.heap("body"):
        hull(k, [at_z([(x * .92, y * .7) for x, y in lo], .22), at_z(lo, .62), at_z([(x * .97, y * .97) for x, y in lo], .90), [(-2.9, -.8, 1.24), (.5, -.82, 1.40), (1.9, -.44, .98), (1.9, .44, .98), (.5, .82, 1.40), (-2.9, .8, 1.24)], [(-2.2, -.5, 1.62), (-.2, -.52, 1.66), (.2, -.3, 1.62), (.2, .3, 1.62), (-.2, .52, 1.66), (-2.2, .5, 1.62)]], [TRIM, HULL, STONE, TRIM], STONE, TRIM)
    with laid(k):
        k.box(3.1, 3.36, -.5, .5, .60, .68, TRIM)
        lit(k, FLOOD)
        k.box(-3.38, -3.1, -.85, .85, .64, .74, TRIM)
        lit(k, RED)
        if k.near:
            for y in (-1, 1):
                for x in (-2.0, 1.4):
                    k.box(x - .7, x + .7, *sorted((y * .9, y * 1.36)), .44, .72, TRIM)
                    k.box(x - .5, x + .5, *sorted((y * 1.0, y * 1.26)), .38, .45, TRIM)
                    lit(k, ICE)
            k.box(-2.7, -1.5, -.5, .5, 1.2, 1.5, MACHINE)
            # Seams of its doors, louvres behind, a bumper, an aerial.
            for y in (-1, 1):
                for x in (-1.1, .55):
                    k.box(x, x + .04, *sorted((y * .9, y * 1.13)), .5, .92, TRIM)
                k.box(-.95, -.75, *sorted((y * .95, y * 1.14)), .80, .84, TRIM)
                k.box(-3.0, .2, *sorted((y * .70, y * .84)), 1.18, 1.31, PLATES)
                k.box(2.2, 2.7, *sorted((y * .38, y * .50)), .84, .92, MACHINE)
            for i in range(4):
                k.box(-2.6 + .25 * i, -2.46 + .25 * i, -.42, .42, 1.48, 1.56, TRIM)
            k.box(3.2, 3.42, -.42, .42, .40, .50, TRIM)
            k.box(-2.4, 2.0, -.35, .35, .12, .26, MACHINE)
            k.mast(-1.9, .36, 1.5, .012, .45, 3)


def barge(k, p, s):
    """What carries the plates: a flat steel sled, its load strapped down, a cab like a visor, thrusters on stubs."""
    if k.far:
        with k.heap("body"):
            k.box(-21, 21, -4, 4, 1.5, 7, PLATES)
        return
    with k.heap("body"):
        hull(k, [at_z(rect(-20, 18, -3.2, 3.2), 1.0), at_z(rect(-21, 21, -4.1, 4.1), 2.0), at_z(rect(-21, 21, -4.1, 4.1), 2.6)], [TRIM, PLATES], TRIM, TRIM)
        c = [(13, -3.4), (21.4, -2.6), (21.4, 2.6), (13, 3.4)]
        hull(k, [at_z(c, 2.5), at_z(c, 4.0), [(13, -3.4, 5.2), (20.4, -2.6, 5.0), (20.4, 2.6, 5.0), (13, 3.4, 5.2)], [(13.4, -2.8, 6.4), (18.4, -2, 6.0), (18.4, 2, 6.0), (13.4, 2.8, 6.4)]], [HULL, TRIM, STONE], STONE, TRIM)
    with laid(k):
        r = random.Random(5)
        for i in range(4):
            stand(k, -20.4 + 8.2 * i, -12.8 + 8.2 * i, -3.6, 3.6, 2.6, (6.4, 4.6, 7.6, 5.4)[i], (STONE, SHELL, PLATES, HULL)[i], TRIM)
            if k.near:
                for e in (2, 5.4):
                    x = -20.4 + 8.2 * i + e
                    k.box(x, x + .3, -3.75, 3.75, 2.5, (6.55, 4.75, 7.75, 5.55)[i], TRIM)
        k.box(-21.6, -20.9, -3.0, 3.0, 1.7, 2.2, TRIM)
        lit(k, RED)
        k.box(21.3, 21.56, -2.0, 2.0, 3.1, 3.3, TRIM)
        lit(k, FLOOD)
        for x in (-16, 8):
            for y in (-1, 1):
                k.box(x - 2.4, x + 2.4, *sorted((y * 4.4, y * 6.4)), .9, 2.9, PLATES)
                k.box(x - .7, x + .7, *sorted((y * 3.8, y * 4.5)), 1.5, 2.3, TRIM)
                if k.near:
                    k.box(x - 2.0, x + 2.0, *sorted((y * 4.7, y * 6.1)), .72, .92, TRIM)
                    lit(k, ICE)


def mast(k, p, s):
    """A street lamp: a blade of steel, its head bent over the walk, one hard sheet of light under it."""
    if k.far:
        with k.heap("body"):
            hull(k, [at_z(rect(-.22, .22, -.12, .12), 0), at_z(rect(-.22, .22, -.10, .10), 13.4)], [TRIM], TRIM, TRIM)
        with laid(k):
            return raw(k, [(-.5, -.15, 12.7), (.5, -.15, 12.7), (.5, .15, 12.7), (-.5, .15, 12.7)], [((3, 2, 1, 0), LAMP, 0, None)])
    with k.heap("body"):
        hull(k, [at_z(rect(-.30, .30, -.13, .13), 0), at_z(rect(-.20, .20, -.09, .09), 12.6), at_z(rect(-.12, .12, -.07, .07), 13.6)], [TRIM], TRIM, TRIM)
    with laid(k):
        hull(k, [at_z(rect(-.56, .56, -.20, .20), 12.7), at_z(rect(-.58, .58, -.22, .22), 12.9), at_z(rect(-.5, .5, -.12, .12), 13.2)], STONE)
        k.box(-.50, .50, -.16, .16, 12.62, 12.71, LAMP)
        tube(k, (0, -.14, 1.4), (0, -.11, 9.6), .02, ICE)
        if k.near:
            hull(k, [at_z(rect(-.46, .46, -.30, .30), 0), at_z(rect(-.42, .42, -.26, .26), .5), at_z(rect(-.32, .32, -.16, .16), .8)], STONE)
            k.box(-.2, .2, -.24, -.10, 1.5, 2.3, MACHINE)
            for z in (4.6, 8.2):
                k.box(-.30, .30, -.15, .15, z, z + .12, TRIM)
            k.box(.18, .34, -.05, .05, 9.4, 12.6, TRIM)


def bridge(k, p, s):
    """From wall to wall: a closed box of plates in a cage of braces, a slot of windows down its length, light under its keel."""
    if k.far:
        with k.heap("body"):
            k.box(-19.97, 19.97, -2.4, 2.4, 1.5, 6.6, PLATES, ROOF)
        return
    with k.heap("body"):
        v = [(x, y, z) for x in (-19.97, 19.97) for y, z in ((-1.5, 1.2), (1.5, 1.2), (2.5, 2.2), (2.5, 5.8), (1.7, 6.8), (-1.7, 6.8), (-2.5, 5.8), (-2.5, 2.2))]
        m = 8
        k.put(v, [((j, (j + 1) % m, m + (j + 1) % m, m + j)[::-1], (TRIM, TRIM, PLATES, STONE, ROOF, STONE, PLATES, TRIM)[j], 0, None) for j in range(m)] + [(tuple(range(m)), TRIM, 0, None), (tuple(reversed(range(m, 2 * m))), TRIM, 0, None)])
    with laid(k):
        for y in (-1, 1):
            a, b = ((-16, 2.5 * y), (16, 2.5 * y)) if y < 0 else ((16, 2.5 * y), (-16, 2.5 * y))
            with k.wall(a, b):
                sheet(k, (3, 4.2, .05), (26, 0, 0), (0, .9, 0), STALL, HALL + 1, (26, .9))
                for z in (4.0, 5.1):
                    k.box(2.6, 29.4, z, z + .2, -.1, .35, TRIM)
                    less(k, 0)
                n = k.by(8, 4, 0)
                for i in range(n + 1 if n else 0):
                    x = -3.6 + 39.2 * i / n
                    k.box(x - .22, x + .22, 1.6, 6.3, -.2, .55, TRIM)
                    less(k, 0)
        tube(k, (-19.97, 0, 1.12), (19.97, 0, 1.12), k.by(.09, .14, .2), FLOOD)
        if k.near:
            for y in (-1.1, 1.1):
                k.pipe([(-19.97, y, 7.15), (19.97, y, 7.15)], .28, 6, TRIM)
                less(k, -1, -2)
            for i in range(4):
                stand(k, -15 + 9 * i, -12.4 + 9 * i, -.7, .7, 6.8, 8.0, MACHINE, TRIM)


def rail(k, p, s):
    """Four metres and four of a low steel wall, its top planed, a thread of light at its foot."""
    if k.far:
        with k.heap("body"):
            k.box(-4, 4, -.2, .2, 0, 1.1, STONE)
        return
    with k.heap("body"):
        v = [(x, y, z) for x in (-4, 4) for y, z in ((-.26, 0), (.26, 0), (.26, .84), (.10, 1.0), (-.26, 1.0))]
        k.put(v, [((j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j)[::-1], (TRIM, PLATES, STONE, STONE, PLATES)[j], 0, None) for j in range(5)] + [(tuple(range(5)), TRIM, 0, None), (tuple(reversed(range(5, 10))), TRIM, 0, None)])
    with laid(k):
        tube(k, (-4, .29, .12), (4, .29, .12), .022, ICE)
        k.box(-4, 4, -.09, -.03, 1.18, 1.25, TRIM)
        for i in range(k.by(5, 3, 0)):
            x = lerp(-3.8, 3.8, i / k.by(4, 2, 1))
            k.box(x - .03, x + .03, -.09, -.03, .98, 1.2, TRIM)
            if k.near:
                k.box(x - .02, x + .02, .20, .285, .02, .84, TRIM)


def statue(k, p, s):
    """A slab as high as a house, split from head to foot and one half slid a hand up along the other; light in the split."""
    if k.far:
        with k.heap("body"):
            hull(k, [at_z(rect(-1.6, 1.6, -.8, .8), 0), at_z(rect(-1, 1, -.4, .4), 15.4)], STONE)
        return
    with k.heap("body"):
        hull(k, [at_z(rect(-2.4, 2.4, -1.7, 1.7), 0), at_z(rect(-2.4, 2.4, -1.7, 1.7), .34), at_z(rect(-2.3, 2.3, -1.6, 1.6), .42)], [TRIM, STONE], STONE, TRIM)
    with laid(k):
        for m, z0, t, y in ((-1, .4, 13.4, -.12), (1, 1.5, 15.6, .16)):
            lo = rect(*sorted((m * .09, m * 1.55)), y - .74, y + .74)
            hi = rect(*sorted((m * .07, m * .92)), y - .40, y + .40)
            hull(k, [at_z(lo, z0), at_z(hi, t - .5), [(*q, t + (.3 if abs(q[0]) < .1 else -.5)) for q in hi]], [STONE], TRIM, TRIM)
        k.box(.12, 1.2, -.4, .7, .4, 1.55, MACHINE)
        strip(k, [(0, -.30, .5), (0, -.16, 13.4)], (0, -1, 0), .16, FLOOD)
        strip(k, [(0, .30, .5), (0, .16, 13.4)], (0, 1, 0), .16, FLOOD)
        if k.near:
            hem(k, rect(-2.42, 2.42, -1.72, 1.72), .10, .02, WARM)
            for z in (3.8, 7.4, 10.6):
                w = lerp(1.55, .92, z / 15)
                k.box(-w - .02, -.1, -.95 + z * .03, .72 - z * .03, z, z + .05, TRIM)
                k.box(.1, w + .02, -.68 + z * .03, .96 - z * .03, z + .9, z + .95, TRIM)
            for x in (-1.9, 1.9):
                for y in (-1.2, 1.2):
                    k.lathe([(.12, .4), (.12, .5), (.06, .54)], 6, TRIM, (x, y))


def ledge(k, p, s):
    """Hung on a wall over the deep: a deck for those who keep it, two bays let into the wall, mains and lockers, its rail, a
    crane's arm. Its back at y = 23, its floor at z = 6."""
    from recettes_verre import someone
    r = random.Random(s + 6)
    if k.far:
        with k.heap("body"):
            k.box(-22, 22, 13, 23, 4.4, 6, TRIM, ROOF)
            k.box(-22, 22, 20, 22.98, 6, 11.6, PLATES, ROOF)
        return
    with k.heap("body"):
        v = [(x, y, z) for x in (-22.6, 22.6) for y, z in ((22.98, 1.6), (22.98, 6.0), (11.8, 6.0), (11.8, 5.2), (13.4, 4.6))]
        k.put(v, [((j, (j + 1) % 5, 5 + (j + 1) % 5, 5 + j)[::1], (PLATES, ROOF, TRIM, TRIM, PLATES)[j], 0, None) for j in range(5)] + [(tuple(reversed(range(5))), TRIM, 0, None), (tuple(range(5, 10)), TRIM, 0, None)])
    with laid(k):
        stand(k, -22, 22, 19.4, 22.98, 6, 11.2, PLATES, ROOF)
        slope(k, (-22.6, 22.6, 15.4, 22.98), 11.1, (11.4, 11.4, 11.95, 11.95), TRIM, STONE)
        for i, (a, b) in enumerate(((-18, -6), (4, 18))):
            bay(k, (a, 19.4), (b, 19.4), 6.1, 4.0, r, i, .1, False)
            for x in (a - .36, b + .06):
                k.box(x, x + .3, 18.8, 19.5, 6, 10.62, TRIM)
            k.box(a - .3, b + .3, 18.6, 19.5, 10.1, 10.6, TRIM)
        tube(k, (-22.4, 15.5, 11.3), (22.4, 15.5, 11.3), k.by(.05, .08, .1), FLOOD)
        tube(k, (-22.5, 11.74, 5.5), (22.5, 11.74, 5.5), k.by(.05, .08, .1), ICE)
        k.box(-22.6, 22.6, 11.84, 11.96, 6, 6.9, STONE)
        k.box(-22.6, 22.6, 11.86, 11.94, 7.05, 7.13, TRIM)
        if k.near:
            for i in range(9):
                x = lerp(-22.3, 22.3, i / 8)
                k.box(x - .14, x + .14, 11.7, 12.05, 5.9, 7.1, TRIM)
                k.bar((x, 22.3, .9), (x, 12.9, 4.9), .35, .8, TRIM)
            for z, R in ((1.6, .42), (2.7, .28), (3.4, .2)):
                k.pipe([(-22.6, 22.2 - R * 3 - (z - 1.6) * 2.4, z), (22.6, 22.2 - R * 3 - (z - 1.6) * 2.4, z)], R, 6, TRIM)
                less(k, -1, -2)
            for x, w, t in ((-21.4, 1.4, 2.2), (-3.6, 1.8, 2.4), (-1.4, 1.2, 1.7), (.4, 1.6, 2.4), (19.8, 1.6, 2.0)):
                stand(k, x, x + w, 18.5, 19.45, 6, 6 + t, MACHINE, TRIM)
                k.box(x + .1, x + w - .1, 18.44, 18.52, 6.15, 5.85 + t, STONE)
            for x, y, w, d, t in ((-20, 13.6, 2.4, 1.6, 1.4), (12, 13.4, 3.2, 1.8, 1.8), (15.6, 13.4, 1.6, 1.6, 1.0)):
                stand(k, x, x + w, y, y + d, 6, 6 + t, HULL if x > 14 else PLATES, TRIM)
            k.bar((20.5, 19, 10.4), (20.5, 6.0, 11.4), .5, .7, TRIM)
            k.bar((20.5, 6.6, 11.2), (20.5, 6.6, 8.0), .08, .08, TRIM)
            for i in range(7):
                someone(k, r.uniform(-20, 18), r.uniform(13, 17.4), 6, r.uniform(0, TAU), r)


def steps(k, p, s):
    """The way up to a square, from the front (y = -8, at the foot) to the back (y = 8, 4 m up): treads of steel, a thread of light
    under every third, cheeks as thick as walls."""
    k.scale = .1
    across_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    n, l, top = k.by(25, 6, 1), 19.8, 4.0
    o = [(-8.0, 0.0), (8.0, 0.0), (8.0, top)]
    if k.far:
        o += [(4.0, top)]
    else:
        o += [q for i in reversed(range(n)) for q in ((lerp(-8, 4, i / n), top * (i + 1) / n), (lerp(-8, 4, i / n), top * i / n))][:-1]
    with k.heap("body"), k.frame(across_):
        k.plate(o, -l + .5, l - .5, STONE, TRIM, None, STONE)
    if k.far:
        return
    for x0, x1, e in ((-l, -l + 1.0, .5), (-1.1, 1.1, .4), (l - 1.0, l, .5)):
        with k.frame(across_):
            k.plate([(-8.0, 0.01), (7.98, 0.01), (7.98, top + e), (4.2, top + e), (-7.4, e + .1), (-8.0, e - .2)], x0, x1, PLATES, STONE, None, STONE)
    with laid(k):
        for x in (-l + 1.05, -1.15, 1.15, l - 1.05):
            tube(k, (x, -7.6, .22), (x, 4.1, top + .10), .022, ICE)
        strip(k, [(0, -7.2, .58), (0, 4.1, top + .43)], (0, -.3, 1), .5, FLOOD)
        if k.near:
            for i in range(2, n, 3):
                y, z = lerp(-8, 4, i / n), top * i / n
                for a, b in ((-l + 1.05, -1.2), (1.2, l - 1.05)):
                    k.box(a, b, y - .025, y + .01, z + .09, z + .12, TRIM)
                    less(k, 0, 1)
                    lit(k, WARM)
            for x in (-l + .5, l - .5):
                k.bar((x, -7.5, 1.12), (x, 1.9, 4.66), .08, .08, TRIM)
                for i in range(5):
                    f = i / 4
                    k.box(x - .04, x + .04, lerp(-7.4, 1.8, f) - .04, lerp(-7.4, 1.8, f) + .04, lerp(.6, 4.2, f) - .3, lerp(1.12, 4.62, f), TRIM)


# ---- Landmarks ----

def shell(k, p, s):
    """The door in the ground: an oval lid of two plates, each as large as a field, slid apart; what is under them is all
    light. Clamps round it, trenches, houses of plant on the deck."""
    r, t = random.Random(s + 21), 75.0
    W, D, k.cap = 204.0, 122.0, t
    o = soft(0, 0, 2 * W - 6, 2 * D - 6, 36, k.by(2, 1, 1))
    shaft(k, lambda _: o, (0, 24), r, t, (10, 28), 1.4, .2, .14, PLATES, (None, STONE, PIERS), over=.35, low=2)
    n = k.by(64, 32, 12)
    A, B = 116.0, 82.0
    oval_ = lambda a, b, m=n: [(a * math.cos(TAU * i / m), b * math.sin(TAU * i / m)) for i in range(m)]
    with laid(k):
        # The rim: a wall of ribbed plates, its inside alight.
        k.hoop([(97, 25.2), (100, 23.9), (118, 23.9), (115, 40), (111, 43), (103, 43), (101, 40)], n, [TRIM, TRIM, SHELL, STONE, TRIM, TRIM, PLATES], squash=B / A)
        well(k, (-74, 74, -60, 60), 26, FLOOD, 7.5, .18)
        for x in range(-60, 61, k.by(10, 20, 60)):
            k.box(x - 1.3, x + 1.3, -74, 74, 27, 30.5, TRIM)
        # The two plates of the lid: half an oval each, one a storey over the other.
        for m, z, gap in ((-1, 44, 17), (1, 50, 21)):
            half = [(m * (gap + max(0.0, A * .97 * math.sin(PI * i / (n // 2)))), -m * B * .97 * math.cos(PI * i / (n // 2))) for i in range(n // 2 + 1)]
            hull(k, [at_z(half, z), at_z(half, z + 5), at_z([(x - m * 3.5 * (abs(x) > gap + 1), y * .955) for x, y in half], z + 8)], [PIERS, STONE], ROOF, TRIM)
            if k.far:
                continue
            for i in range(k.by(9, 5, 0)):
                # Beams across it, plates between: longest in the middle.
                y = lerp(-B * .82, B * .82, (i + .5) / k.by(9, 5, 1))
                l = A * .92 * math.sqrt(max(0, 1 - (y / (B * .96)) ** 2)) - 6
                q = sorted((m * (gap + 2), m * (gap + l)))
                k.box(*q, y - 1.4, y + 1.4, z + 7.8, z + 10.6 + (i % 3) * .7, TRIM, STONE)
                if l > 24 and k.near:
                    machined(k, (*q, y + 2, y + 2 * B * .82 / 9 - 2), z + 8, r, 2.2, .3, 1.8, True)
            e = m * (gap - .6)
            tube(k, (e, -B * .9, z + 1.2), (e, B * .9, z + 1.2), k.by(.35, .5, .9), (ICE, FLOOD)[m > 0])
        for i in range(k.by(16, 10, 0)):
            # Clamps that ride the rim.
            a = TAU * (i + .5) / k.by(16, 10, 1)
            with k.at(A * math.cos(a), B * math.sin(a), 0, math.atan2(math.sin(a) / B, math.cos(a) / A)):
                v = [(-9, 40), (9, 24), (15, 24), (13, 38), (2, 49), (-9, 49)]
                k.put([(x, y, z) for y in (-3.4, 3.4) for x, z in v], [((j, 6 + j, 6 + (j + 1) % 6, (j + 1) % 6), (TRIM, TRIM, STONE, STONE, STONE, TRIM)[j], 0, None) for j in range(6)] + [(tuple(range(6)), PLATES, 0, None), (tuple(reversed(range(6, 12))), PLATES, 0, None)])
                if k.near:
                    k.box(12.8, 15.2, -1.6, 1.6, 26, 34, MACHINE)
                    beacon(k, -2, 0, 49.6, .4)
        # The deck round it: trenches, plates, houses.
        for q, h in (((-198, -124, -113, -62), 36), ((-198, -136, 58, 113), 41), ((128, 198, -113, -66), 33), ((132, 198, 60, 113), 44), ((-198, -132, -52, 46), 30), ((132, 198, -54, 48), 31)):
            deckmass(k, q, 23.9, h, r, 1.4, grain=3.6, high=2.8, plates_=False)
        for x in (-128.6, 128.6):
            trench(k, (x, -100), (x, 100), 5, 24, 32, r, ICE)
        for q, h in (((-186, -150, -104, -76), 66), ((150, 186, 72, 104), 70), ((-190, -166, 68, 104), 60), ((156, 190, -30, 10), 54)):
            blind_(k, q, 30, h, r, tilt=1.6, bevel=2.6)
        for i in range(4):
            chimney(k, 146 + 13 * i, -100, 33, 3.4, 27 + 4 * (i % 2), r)
        for y in (-104, 100):
            deckmass(k, (-96, 96, y - 9, y + 9), 23.9, 29, r, 1.2, grain=1.4, high=2.2, plates_=False)
        if k.far:
            return
        for x, y in ((-140, -70), (138, -60), (-140, 106), (120, 108)):
            mast_(k, x, y, 30, 38, r, 3)
        for x, y, a in ((-122, -96, 2.4), (122, 98, -.6), (124, -96, .8)):
            glare(k, x, y, 24, a, 7, 3.6, FLOOD, 16)


def assembly(k, p, s):
    """The hub: a ring a kilometre round of plated masses that lean in towards a hole; the hole is lit from below, deck under
    deck; over it, held by eight girders, a drum without a window."""
    r, t = random.Random(s + 31), 260.0
    k.cap = t
    n = k.by(72, 36, 12)
    with k.heap("body"):
        k.hoop([(214, -.35 * t), (440, -.35 * t), (440, 0), (437, 70), (424, 82), (214, 88), (206, 0)], n, [UNDER, UNDER, PLATES, STONE, ROOF, BANDS, UNDER])
    with laid(k):
        m = k.by(24, 24, 12)
        for i in range(m):
            # Its masses: sectors, each at a height of its own, higher on two sides; between them dark clefts, light in some.
            j = i * 24 // m
            a0, a1 = TAU * (i + .05) / m, TAU * (i + .95) / m
            f = .5 + .5 * math.sin(2 * TAU * i / m + .7)
            h = 112 + 128 * f * r.uniform(.72, 1.0) + r.uniform(-8, 8)
            R0, R1 = 232 + r.uniform(0, 14), 420 - r.uniform(0, 34)
            c = lambda A, B: [(A * math.cos(a0), A * math.sin(a0)), (B * math.cos(a0), B * math.sin(a0)), (B * math.cos(a1), B * math.sin(a1)), (A * math.cos(a1), A * math.sin(a1))]
            lo, hi = c(R0, R1), c(R0 + 8, R0 + (R1 - R0) * .48)
            if k.far:
                hull(k, [at_z(lo, 84), at_z(hi, h)], (PIERS, PLATES)[i % 2], ROOF, TRIM)
                less(k, -2)
                continue
            b = 84 + (h - 84) * .45
            md = c(R0 + 3, R1 - 12)
            at = through([(80, lo), (b, md), (h, hi)])
            shaft(k, at, (80, b, h), r, None, (18, 50), 1.8, .10, .06, (PIERS, PLATES)[i % 2], (None, STONE, PLATES), over=.06, low=88)
            crown(k, hi, h, r, 6, 2.4, 4, (FLOOD, None, ICE, None, None, AMBER)[j % 6], n=k.by(3, 0, 0), masts=1 if i % 3 == 0 else 0, high=18)
            if i % 2 == 0:
                a = TAU * i / m
                x, y = math.cos(a), math.sin(a)
                sheet(k, (R0 * x - .8 * y, R0 * y + .8 * x, 88.6), (1.6 * y, -1.6 * x, 0), (170 * x, 170 * y, 0), TUBE, (ICE, FLOOD, TEAL)[j % 3], (1, 1))
            if k.near and i % 3 == 1:
                storey(k, at, 3, .1, .9, 104, 6, HALL + j % 4, 1.8)
        # Down the hole.
        for d, z in enumerate((70, 48, 27, 6)[:k.by(4, 3, 1)]):
            w = 10 + 9 * d
            k.hoop([(214 - w, z - 3), (214, z - 3), (214, z), (214 - w, z)], n, [TRIM, TRIM, ROOF, STONE])
            hem(k, ring(0, 0, 213.4 - w, n), z - 1.4, k.by(.45, .7, 1.3), (ICE, FLOOD, WARM, AMBER)[d])
            for i in range(k.by(12, 0, 0)):
                a = TAU * (i + .5 * d) / 12
                with k.at(turn=a):
                    stand(k, 215 - w, 212, -9, 9, z, z + 8 + 4 * (i % 3), (MACHINE, PLATES, STONE)[i % 3], ROOF)
        for i in range(k.by(60, 0, 0)):
            # Plates down its outer wall.
            with k.at(turn=TAU * (i + r.uniform(0, .6)) / 60):
                w = r.uniform(5, 15)
                k.box(432, 440.6 + r.uniform(0, 2), -w, w, r.uniform(4, 30), r.uniform(56, 72), r.choice((STONE, PIERS)), TRIM)
                less(k, 0, 5)
        for i in range(k.by(24, 12, 0)):
            with k.at(turn=TAU * i / k.by(24, 12, 1)):
                k.bar((213, 0, -30), (221, 0, 92), 3, 4, TRIM)
        # The drum on its girders.
        g = k.by(28, 16, 8)
        at = straight(ring(0, 0, 62, g, .1), ring(0, 0, 50, g, .1), 40, 176)
        shaft(k, at, (40, 176), r, None, (3, 12), 1.2, .16, .12, SHELL, (None, STONE, PIERS), over=1.0, low=44)
        k.lathe([(30, 14), (62, 40.2)], g, TRIM, turn=.1, flags=(0,))
        crown(k, at(176), 176, r, 14, 5, 9, FLOOD, n=12, masts=3, high=52)
        q = k.by(8, 8, 4)
        for i in range(q):
            a = TAU * i / q
            u = Vector((math.cos(a), math.sin(a), 0))
            k.bar(u * 52 + Vector((0, 0, 112)), u * 236 + Vector((0, 0, 98)), 9, 11, PLATES, ROOF)
            if k.far:
                continue
            for e in (-4.8, 4.8):
                w = Vector((-u.y, u.x, 0)) * e
                line(k, [u * 58 + w + Vector((0, 0, 109)), u * 214 + w + Vector((0, 0, 97))], k.by(.35, .6, 1), (ICE, FLOOD)[i % 2])
            if k.near:
                for j in range(6):
                    c = u * (78 + 24 * j)
                    k.bar(c + Vector((0, 0, lerp(116, 104, j / 6))), c + u * 12 + Vector((0, 0, lerp(116, 104, j / 6) - 1)), 5, 6 + 3 * (j % 2), (MACHINE, STONE)[j % 2], ROOF)


def nave(k, p, s):
    """The heart of the works: three colossal slabs that lean on their own backs, one before the other, over a mount of plated
    steps; a white cleft through the highest, stacks along the ridge of the lowest."""
    r, t = random.Random(s + 41), 420.0
    k.cap = t
    o = [(-334, -160), (-300, -192), (290, -198), (338, -150), (338, 120), (270, 196), (-270, 196), (-334, 150)]
    f = lambda e, d: [(x * e, y * d) for x, y in o]
    mass(k, r, [(0, o), (58, f(.985, .975))], t, wide=(16, 46), step=1.6, chan=.12, files=.08, wall=PLATES, mats=(None, STONE, PIERS), over=.5, low=8)
    with laid(k):
        mass(k, r, [(57, f(.82, .80)), (92, f(.80, .77))], wide=(16, 46), step=1.4, chan=.12, files=.10, wall=PIERS, mats=(None, STONE, PLATES), over=.3, low=60)
        neck(k, f(.83, .81), 57.8, 61, 0, MACHINE, ICE)
        # The slabs: a plumb face to the -y side, a long back that falls the other way.
        big = [(-236, 60, -96, -10, 398, .22), (-40, 232, -6, 74, 300, .3), (-220, 96, 78, 140, 186, .3)]
        for i, (x0, x1, y0, y1, h, lean) in enumerate(big):
            w = x1 - x0
            c = rect(x0, x1, y0, y1)
            m = rect(x0 + w * .05, x1 - w * .06, y0 + 4, y1 - (y1 - y0) * .16)
            e = rect(x0 + w * .15, x1 - w * lean, y0 + 10, y1 - (y1 - y0) * .42)
            at, zs = mass(k, r, [(88, c), (lerp(90, h, .45), m), (h, e)], wide=(7, 18), step=1.6, files=.09, mats=(None, STONE, PLATES), over=.3, low=94)
            crown(k, e, h, r, 14, 4.5, 9, (FLOOD, ICE, None)[i], .05, (-1, 0), n=k.by(13, 6, 0), masts=2, high=18)
            slot(k, at, zs, 0, (.62, .3, .5)[i], lerp(90, h, .5), h - 14, (3.2, 2.2, 1.6)[i], FLOOD)
            if k.far:
                continue
            pips(k, at, 0, .1, .9, 100, h - 40, r, 46, (1.0, 1.4))
            for z, f0, f1 in ((lerp(90, h, .3), .1, .5), (lerp(90, h, .62), .66 if i == 0 else .4, .9)):
                storey(k, at, 0, f0, f1, z, 5, HALL + i, 2.6)
            for j in (1, 3):
                storey(k, at, j, .1, .8, lerp(90, h, .4), 5, HALL + j, 2.4)
            # Buttresses at the back.
            for j in range(k.by(6, 3, 0)):
                x = lerp(m[0][0] + 8, m[1][0] - 8, j / k.by(5, 2, 1))
                with kept(k):
                    k.bar((x, y1 + 6, 90), (x, e[2][1] - 1, h * .82), 5, 8, PLATES)
        for i in range(k.by(6, 6, 2)):
            chimney(k, -170 + 34 * i * k.by(1, 1, 4), 112, 196, 6, 40 + 6 * (i % 2), r)
        # Steps of the mount: boxes, bays, trenches.
        for i in range(k.by(22, 14, 6)):
            m = k.by(22, 14, 6)
            a = TAU * (i + .5) / m
            x, y = 298 * math.cos(a), 172 * math.sin(a)
            w, d = r.uniform(14, 26), r.uniform(9, 14)
            h = 58 + r.uniform(8, 40)
            x, y = max(-305, min(305, x)), max(-168, min(168, y))
            if k.far:
                stand(k, x - w, x + w, y - d, y + d, 57.8, h, PLATES, ROOF)
                continue
            q = (x - w, x + w, y - d, y + d)
            if i % 3 == 0:
                blind_(k, q, 57.8, h + 12, r, tilt=1.2)
            else:
                deckmass(k, q, 57.8, h, r, 1.4, grain=4.2, high=3.0, plates_=False)
        if k.far:
            return
        hem(k, grown(f(.985, .975), .8), 56.4, k.by(.35, .5, .8), ICE)
        for i, (x0, x1) in enumerate(((-210, -160), (-70, -10), (90, 150))):
            bay(k, (x0, -149.5), (x1, -149.5), 64, 18, r, i, 1.6)
        for x, y, a in ((-250, -140, .4), (180, -140, -.4), (240, 130, 2.6)):
            glare(k, x, y, 92, a, 10, 5, FLOOD, 18)
