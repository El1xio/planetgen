"""Words for the art deco towers of the style "faille" whose masses sculta has cut (sculta/*.sculta): what goes in their strips of
glass, over their setbacks, round their doors. Everything is found on the shape itself, so that it holds when the shape changes."""
import math
import random
from contextlib import contextmanager
from kit import LAMP, MACHINE, PI, TRIM, WATER
from recettes_acier import kept
from recettes_neon import laid, less
from recettes_verre import raw
from sculta_pieces import bande, forme, lame, masse, pose


@contextmanager
def dabord(k):
    """What goes before even the rest of `kept`: the crown, when room is short."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    for x in h[m:]:
        x.hi = [a + 9000.0 for a in x.hi]


def allege(k, p, u0, u1, w0, w1, out, mat):
    """A spandrel: a panel off the glass that shows its face and its sill."""
    v = [p.at(u0, w0, out), p.at(u1, w0, out), p.at(u1, w1, out), p.at(u0, w1, out), p.at(u1, w1, -.1), p.at(u0, w1, -.1)]
    raw(k, v, [((0, 1, 2, 3), mat, 0, None), ((3, 2, 4, 5), mat, 0, None)])


def devant(k, piece, least=.7):
    """Of a piece made of thin slabs, only what looks out, away from the middle of the tower: strips laid on a wall."""
    v, f = [tuple(p) for p in piece.v], []
    for c, m in piece.f:
        a, b, d = (piece.v[i] for i in c)
        n, at = (b - a).cross(d - a).normalized(), (a + b + d) / 3
        if abs(n.z) < .5 and max(abs(n.x), abs(n.y)) > .99:
            i = 0 if abs(n.x) > .99 else 1
            if n[i] * at[i] > 0 and abs(at[i]) > least * abs(at[1 - i]):
                f.append((c, m, 0, None))
    raw(k, v, f)


def vitrer(k, piece, low=0, step=8.0, tall=2.8, mat=MACHINE, every=0, gilt=TRIM, wide=(3.0, 30.0), out=.7, mull=5.0, matters=(WATER,), bar=TRIM, skip=None, sill=False):
    """Every strip of glass of a piece, floor after floor: spandrels at even heights over the whole tower, one in `every` of
    bronze, and from `mull` metres on a thin upright in the middle."""
    if k.far:
        return
    for p in piece.flats(low, matters):
        w = p.u1 - p.u0
        if not wide[0] <= w <= wide[1] or skip and skip(p):
            continue
        n = max(1, round(w / mull)) if w >= mull else 1
        z0, z1 = max(p.z0, low), p.z1
        if k.near:
            for i in range(1, n):
                u = p.u0 + w * i / n
                for a, b in p.clear(u - .3, u + .3, .2):
                    if p.o.z + p.g.z * b > z0 + 4:
                        lame(k, p, u - .32, u + .32, max(a, p.up(z0)), b, out + .7, bar, .4, .0)
        f = k.by(1, 3, 1)
        i = math.ceil(z0 / step / f) * f
        while i * step + tall * f < z1:
            a = p.up(i * step)
            b = a + tall * k.by(1, 1.6, 1)
            if any(c < a and b < d for c, d in p.clear(p.u0 + .05, p.u1 - .05, .1)):
                (allege if sill and k.near else bande)(k, p, p.u0 + .02, p.u1 - .02, a, b, out, gilt if every and (i // f) % every == 0 else mat)
            i += f


def veilleuses(k, piece, r, n, low, high, step=8.0, tall=2.8, wide=(3.0, 30.0), matters=(WATER,)):
    """A few floors with the light on, each filling one opening between two spandrels of `vitrer`."""
    ps = [p for p in piece.flats(low, matters) if wide[0] <= p.u1 - p.u0 <= wide[1] and p.z0 < high]
    if not k.near or not ps:
        return
    done = set()
    for _ in range(n):
        j = r.choices(range(len(ps)), [p.area for p in ps])[0]
        p, i = ps[j], r.randrange(int(low / step), int(high / step))
        a = p.up(i * step + tall + .8)
        b = a + 2.2
        u0, u1 = p.u0 + .5, p.u1 - .5
        if (j, i) not in done and any(c < a and b < d for c, d in p.clear(u0, u1)):
            done.add((j, i))
            bande(k, p, u0, u1, a, b, .25, LAMP)


def jour(k, x, y, z0, z1, w, turn=0.0, mat=LAMP, d=.25):
    """A line of light at the bottom of a recess that looks to -y before it is turned."""
    with k.at(turn=turn):
        k.box(x - w / 2, x + w / 2, y - d, y + .2, z0, z1, mat)
        less(k, *((0, 4) if k.near else (0, 1, 3, 4, 5)))


def dents(k, a, b, z, h, n, out=1.2, mat=TRIM, down=False, sunk=.1):
    """A frieze along the wall from a to b: n teeth cut like stones, three flats to each, that catch the sun."""
    l = math.dist(a, b)
    with k.wall(a, b):
        v, f = [], []
        for i in range(n):
            x0, x1 = l * i / n, l * (i + 1) / n
            q = [(x0, z + h if down else z, sunk), (x1, z + h if down else z, sunk), ((x0 + x1) / 2, z if down else z + h, sunk), ((x0 + x1) / 2, z + h * (.62 if down else .38), out)]
            j = len(v)
            v += q
            f += [((j + a_, j + b_, j + 3), mat, 0, None) for a_, b_ in (((1, 0), (2, 1), (0, 2)) if down else ((0, 1), (1, 2), (2, 0)))]
        raw(k, v, f)


def ruban(k, a, b, z, h, out, mat=TRIM, ends=True):
    """A flat band along a wall, its top planed back."""
    l = math.dist(a, b)
    e = out if ends else 0
    with k.wall(a, b):
        v = [(-e, z, out), (l + e, z, out), (l + e, z + h * .7, out), (-e, z + h * .7, out), (l, z + h, -.1), (0, z + h, -.1), (0, z, -.1), (l, z, -.1)]
        raw(k, v, [((0, 1, 2, 3), mat, 0, None), ((3, 2, 4, 5), mat, 0, None), ((1, 7, 4, 2), mat, 0, None), ((6, 0, 3, 5), mat, 0, None)])


@contextmanager
def tours_de(k, n=4, first=0.0):
    yield [first + 2 * PI * i / n for i in range(n)]


def rayons(k, x, z, y, rays, mat=TRIM, wide=.085, r0=10.0, out=2.4, sunk=6.0):
    """A fan of straight rays on a wall that looks to -y: from one place, each a long cut stone with a ridge, narrow at the root and
    wide at its pointed end. rays: (angle, length), in degrees from the right."""
    for a, l in rays:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        at = lambda r, w, d: (x + r * c - w * s, y - d, z + r * s + w * c)
        w = l * wide
        # (Root, shoulders, point; the ridge over them; the sides go into the wall.)
        v = [at(r0, .3, .4), at(r0, -.3, .4), at(l - w, -w, .4), at(l + w * .4, 0, .4), at(l - w, w, .4), at(l - w, 0, out)]
        f = [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)]
        if k.near:
            b = [(p[0], p[1] + sunk, p[2]) for p in v[:5]]
            v += b
            f += [(i, 6 + i, 6 + (i + 1) % 5, (i + 1) % 5) for i in (1, 2, 3, 4)]
        raw(k, v, [(q, mat, 0, None) for q in f])


# ---- The towers ----

def tour12(k, p, s):
    """The black and gold: dark stone in crosses and squares gone through one another, every pier ending in a point of bronze, and a
    bush of pinnacles for a head; up the middle of each face one recess of bronze, lit from the door to the crown."""
    q = forme("deco_tour12", k.lod)
    m = q["masse"]
    masse(k, m, 640)
    sides = [i * PI / 2 for i in range(4)]
    axe = ((88, 84, 226), (67, 230, 446), (53, 450, 502), (40, 506, 546))
    with laid(k):
        with kept(k):
            pose(k, q["piles"])
            pose(k, q["pointes"])
            if not k.far:
                with dabord(k):
                    pose(k, q["cristal"])
                pose(k, q["axes"])
            if not k.near:
                devant(k, q["vitres"])
        for t in sides:
            with kept(k):
                for h, z0, z1 in axe if not k.far else ((66, 230, 420), (86, 84, 196)):
                    if not k.near:
                        with k.at(turn=t):
                            k.box(-5, 5, -h - .6, -h + 1, z0, z1, TRIM)
                            less(k, 0, 1, 3, 4, 5)
                    jour(k, 0, -h + (4.9 if k.near else -.8), z0 + 3, z1 - 5, k.by(.8, 1, 1.6), t)
                    if k.far and h == 86:
                        break
                if not k.far:
                    # The door: its glass between bronze bars.
                    for x in (-4, 0, 4) if k.near else ():
                        with k.at(turn=t):
                            k.box(x - .5, x + .5, -88, -85.8, 0, 70, TRIM)
                            less(k, 0, 4)
        vitrer(k, m, 12, 12, 3, TRIM)
        if k.near:
            for t in sides:
                with k.at(turn=t):
                    for h, a, z, n in ((88, 46, 218.5, 5), (67, 36, 437, 4), (53, 27, 494, 3)):
                        for g in (-1, 1):
                            x0, x1 = sorted((g * 10.2, g * (a - 7.8)))
                            dents(k, (x0, -h), (x1, -h), z, 7, n * 2)
                    # Round the foot: a band, and points hanging from it.
                    for g in (-1, 1):
                        x0, x1 = sorted((g * 23, g * 71))
                        dents(k, (x0, -100), (x1, -100), 66, 9, 8, 1.6)
                        ruban(k, (x0, -100), (x1, -100), 62.5, 2.4, .8)


def tour15(k, p, s):
    """The gate: a door of straight frames a hundred and thirty metres high in shoulders that climb like stairs, and over it, front and
    back, a fall of bronze blades with light between them, narrow at the roof and wider at every step down to the lintel."""
    q = forme("deco_tour15", k.lod)
    m = q["masse"]
    masse(k, m, 420)
    r = random.Random(s * 131 + 15)
    with laid(k):
        with kept(k):
            with dabord(k):
                pose(k, q["source"])
            for n in ("lames",) + (() if k.far else ("pointes", "rideau", "piles", "nervures", "filets")):
                pose(k, q[n], n == "rideau")
            if not k.near:
                devant(k, q["lits"])
                devant(k, q["vitres"])
            for t in (0, PI):
                if k.far:
                    with k.at(turn=t):
                        k.box(-26, 26, -57, -40, 0, 130, WATER)
                        less(k, 0)
                    jour(k, 0, -57.2, 20, 118, 1.6, t)
                    continue
                # One line of light, in the hall behind the door: the fall has none, its deep bronze is lit by the night.
                jour(k, 0, -37.1, 6, 104, k.by(1, 1.2, 1.6), t)
                with k.at(turn=t):
                    for x in (-10.6, -4.6, 4.6, 10.6):
                        k.box(x - .8, x + .8, -39.4, -36.8, 0, 111, TRIM)
                        less(k, 0, 4)
                    if k.near:
                        for z in (22, 44, 66, 88):
                            k.box(-16, 16, -38.4, -36.8, z, z + 2.6, TRIM)
                            less(k, 4)
        vitrer(k, m, 12, 8, 2.8, MACHINE, 0, wide=(3, 12), skip=lambda p: abs(p.o.y) > 36.5 and abs(p.o.y) < 38)
        if not k.near:
            return
        for t in (0, PI):
            with k.at(turn=t):
                for g in (-1, 1):
                    x0, x1 = sorted((g * 25, g * 41))
                    dents(k, (x0, -59), (x1, -59), 134.5, 7, 6, 1.6)
        for t in (PI / 2, -PI / 2):
            with k.at(turn=t):
                dents(k, (-28, -42), (28, -42), 306, 9, 12, 1.6)
                dents(k, (-46, -66), (-34, -66), 70, 9, 3, 1.6)
                dents(k, (34, -66), (46, -66), 70, 9, 3, 1.6)
                dents(k, (-20, -66), (20, -66), 70, 9, 10, 1.6)


def tour16(k, p, s):
    """The lantern: pale stone that steps in at its corners, and set in its top, between four stepped pylons, a tall head of bronze blades
    with eight sides, drawn in twice, its light coming out through straight slits."""
    q = forme("deco_tour16", k.lod)
    m = q["masse"]
    masse(k, m, 480)
    with laid(k):
        with kept(k):
            with dabord(k):
                pose(k, q["tete"])
                pose(k, q["coiffe"])
            for n in () + (() if k.far else (("lames",) if k.near else ()) + ("aretes", "panneaux", "pointes", "piles", "pylones", "coiffes")):
                pose(k, q[n])
            if not k.near:
                devant(k, q["vitres"])
            for t in (i * PI / 2 for i in range(4)):
                if not k.near:
                    with k.at(turn=t):
                        h = k.by(0, 44.9, 40.4)
                        k.box(-4.6, 4.6, -h, -h + 1, 178, 334, TRIM)
                        less(k, 0, 4)
                    if k.far:
                        jour(k, 0, -40.5, 184, 322, 1.6, t)
                        continue
                for h, z0, z1 in ((44.6, 180, 330), (59, 95, 177)):
                    jour(k, 0, -h + k.by(4.9, -.5, 0), z0, z1, k.by(.8, 1, 3), t)
        vitrer(k, m, 10, 8, 2.8, MACHINE, 5)
        if not k.near:
            return
        for t in (i * PI / 2 for i in range(4)):
            with k.at(turn=t):
                for g in (-1, 1):
                    for h, a, b, z, n in ((44.6, 11.8, 20, 318, 3), (59, 11, 23.4, 164, 4), (73, 14, 26, 78, 4), (69, 32, 50, 66, 6)):
                        x0, x1 = sorted((g * a, g * b))
                        dents(k, (x0, -h), (x1, -h), z, 8, n, 1.6)
                for x in (-3.2, 3.2):
                    k.box(x - .5, x + .5, -64.6, -62, 0, 60, TRIM)
                    less(k, 0, 4)


def large5(k, p, s):
    """The three: a master tower of slabs crossed and rising to a crest of bronze, two lower wings, each the mirror of the other, joined to it
    by shoulders like stairs, and in the middle a door under a fan of straight rays."""
    q = forme("deco_large5", k.lod)
    m = q["masse"]
    masse(k, m, 700)
    r = random.Random(s * 131 + 5)
    fan = [(0, 50), (12, 40), (24, 53), (36, 44), (48, 58), (60, 50), (72, 66), (81, 54), (90, 73)]
    fan += [(180 - a, l) for a, l in fan[:-1]]
    with laid(k):
        with kept(k):
            with dabord(k):
                pose(k, q["crete"])
            for n in () + (() if k.far else ("pointes", "piles")):
                pose(k, q[n])
            if not k.near:
                devant(k, q["vitres"], .3)
            for t in (0, PI):
                for x, h, z0, z1 in ((0, 47, 165, 488), (0, 40, 505, 556), (0, 32, 570, 609), (0, 23, 622, 648), (-95, 50, 96, 341), (95, 50, 96, 341))[: k.by(6, 6, 1)]:
                    e = 4.6 if x == 0 else 3.4
                    h -= 1 if k.far else 0
                    if not k.near:
                        with k.at(turn=t):
                            k.box(x - e, x + e, -h - .5, -h + 1, z0, z1, TRIM)
                            less(k, 0, 4)
                    # (The recesses of the wings have no lamp: only the axis has its line.)
                    if x == 0:
                        jour(k, 0, -h + (4.9 if k.near else -.7), z0, z1, k.by(.8, 1, 1.6), t)
                if k.far:
                    continue
                with k.at(turn=t):
                    rayons(k, 0, 86, -64, fan)
                    # Over the door, the stone the rays come from.
                    for a, z, o in ((11, 92, 3.4), (7, 97, 2.8), (3.4, 102, 2.2)):
                        k.box(-a, a, -64 - o, -62, 81, z, TRIM)
                        less(k, 0, 4)
                    for x in (-8.7, -4.3, 0, 4.3, 8.7) if k.near else ():
                        k.box(x - .6, x + .6, -55, -52.8, 0, 78, TRIM)
                        less(k, 0, 4)
        vitrer(k, m, 10, 12, 3.2, MACHINE, 4, skip=lambda p: abs(p.o.y) > 52.9 and abs(p.o.y) < 53.1)
        if not k.near:
            return
        for t in (0, PI):
            with k.at(turn=t):
                for g in (-1, 1):
                    for h, a, b, z, n in ((47, 9.9, 33.2, 482, 9), (40, 9.5, 26, 554, 6), (32, 9, 17.4, 607, 4), (56, 70, 118, 81, 14)):
                        x0, x1 = sorted((g * a, g * b))
                        dents(k, (x0, -h), (x1, -h), z, 8, n, 1.6)
                    for a, b in ((84.9, 87.4), (102.6, 105.1)):
                        x0, x1 = sorted((g * a, g * b))
                        dents(k, (x0, -50), (x1, -50), 337, 8, 1, 1.6)
        for t in (PI / 2, -PI / 2):
            with k.at(turn=t):
                dents(k, (-32, -47), (32, -47), 457, 9, 14, 1.6)
                dents(k, (-26, -39), (26, -39), 530, 8, 12, 1.6)
                dents(k, (-36, -118), (36, -118), 317, 9, 16, 1.6)
                dents(k, (-50, -124), (50, -124), 68, 8, 22, 1.6)
