"""Style "consortium", twelve more megablocks: other parts of the yard, each with a plan of its own that one knows
from the air. The words are those of recettes_consortium.py; those of plant, tanks and pipes are here."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, square
from recettes_consortium import SUNK, berth, crane, flank, flood, freight, gantry, laid, lattice, less, mains, mouth, panel, ship, stack, stand, tole


# ---- Words ----

def one_with(k):
    """For ribs and glass on wide slopes: close by made one with the roof, since what is only laid there takes the
    light of the corners it covers; from further off laid on, which costs less."""
    return k.heap("add") if k.near else laid(k)


def ground(k, tall, h, half=49.5, wall=PLATES, top=DECK, out=0.0):
    """The body of a block: the foot down in the dark, walls up to a deck, its ochre lip."""
    o = rect(-half, half, -half, half)
    with k.heap("body"):
        if k.far or not out:
            return k.loft([(o, -0.35 * tall), (o, 0), (o, h)], [UNDER, wall], top, TRIM)
        e = rect(-half - out, half + out, -half - out, half + out)
        k.loft([(o, -0.35 * tall), (o, 0), (o, h - 8), (e, h - 2.4), (e, h)], [UNDER, wall, wall, SHELL], top, TRIM)


def outside(k, a, b, z0, z1, r, step=17.0, halls=True, light=1.0):
    """The wall from a to b (left to right from outside), made to live."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        flank(k, [(0, z0 - 1), (l, z0 - 1), (l, z1 + 1), (0, z1 + 1)], 0, -1, z0, z1, r, step * k.by(1, 1.7, 1), halls, light)


def round_about(k, half, z0, z1, r, step=17.0, but=()):
    """The four walls of a block."""
    c = rect(-half, half, -half, half)
    for i in range(4):
        if i not in but:
            outside(k, c[i], c[(i + 1) % 4], z0, z1, r, step)


def rim(k, o, z, up=0.5, w=0.8, mat=SHELL, down=0.03):
    """A kerb round a deck (convex): one ring, mitred, outside its edge (on it, it would take the light of its corners)."""
    a, b, n = grown(o, w), grown(o, -.02), len(o)
    v = [(*q, z - down) for q in a] + [(*q, z + up) for q in a] + [(*q, z + up) for q in b] + [(*q, z - down) for q in b]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [((s * n + i, s * n + j, (s + 1) % 4 * n + j, (s + 1) % 4 * n + i), mat, 0, None) for s in range(4)]
    k.put(v, f)


def drum(k, x, y, z, q, h, mat=TRIM, mouth_=MACHINE):
    """A fan in its drum."""
    k.lathe([(q, z - SUNK), (q, z + h), (q * .82, z + h), (q * .7, z + h * .55)], k.by(10, 5, 4), mat, (x, y), top=mouth_, flags=(0,))
    less(k, -2)


def plant(k, p, z, r, cell=10.0, share=0.85, tall=1.0):
    """What stands on a roof, lot by lot: sheds, fans, ducts, small tanks, hatches, freight."""
    x0, x1, y0, y1 = p
    nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
    for i in range(nx * ny):
        q = random.Random(r.random())
        there, what, h = q.random() < share, q.random(), q.uniform(2.6, 6.2) * tall
        if not there or k.far:
            continue
        a, b = lerp(x0, x1, (i % nx) / nx) + q.uniform(.5, 1.6), lerp(x0, x1, (i % nx + 1) / nx) - q.uniform(.5, 1.6)
        c, d = lerp(y0, y1, (i // nx) / ny) + q.uniform(.5, 1.6), lerp(y0, y1, (i // nx + 1) / ny) - q.uniform(.5, 1.6)
        m, n = (a + b) / 2, (c + d) / 2
        if not k.near:
            if what < .75:
                stand(k, a, b, c, d, z, z + h * .8, q.choice((MACHINE, STONE, PIERS)), ROOF)
            continue
        if what < .34:
            stand(k, a, b, c, d, z, z + h, q.choice((MACHINE, PIERS, STONE, PLATES, BANDS)), ROOF)
            k.box(a - .3, b + .3, c - .3, d + .3, z + h - .04, z + h + .25, TRIM, ROOF)
            drum(k, lerp(a, b, .3), n, z + h + .25, min(b - a, d - c) * .2, .9)
            stand(k, lerp(a, b, .6), lerp(a, b, .85), lerp(c, d, .25), lerp(c, d, .7), z + h + .25, z + h + 1.7, STONE, ROOF)
        elif what < .52:
            stand(k, a, b, c, d, z, z + .5, TRIM, ROOF)
            e = min(b - a, d - c) * .24
            for u, v in ((.27, .28), (.73, .28), (.27, .74), (.73, .74)):
                drum(k, lerp(a, b, u), lerp(c, d, v), z + .5, e, 1.5)
        elif what < .68:
            for v in (.25, .7):
                y = lerp(c, d, v)
                stand(k, a, b, y - .7, y + .7, z + .9, z + 2.4, STONE)
                for u in (.1, .9):
                    x = lerp(a, b, u)
                    stand(k, x - .9, x + .9, y - .9, y + .9, z, z + 3.1, MACHINE, TRIM)
            stand(k, m - 1, m + 1, c, d, z, z + 1.9, TRIM)
        elif what < .84:
            e = min(b - a, d - c) * .24
            for u in (.25, .75):
                k.lathe([(e, z - SUNK), (e, z + h * .8), (e * .6, z + h), (0, z + h * 1.05)], 8, [q.choice((STONE, HULL, SHELL)), TRIM], (lerp(a, b, u), n))
                less(k, -1)
            k.box(lerp(a, b, .25), lerp(a, b, .75), n - .25, n + .25, z + h * 1.02, z + h * 1.02 + .5, SHELL)
        elif what < .92 or b - a < 10:
            stand(k, a, b, c, d, z, z + .6, SHELL, TRIM)
            stand(k, a + .8, b - .8, c + .8, d - .8, z + .6, z + .95, MACHINE)
        else:
            freight(k, (m - 6.3, m + 6.3, c, d), z, q, 2, 1.0)


def tank(k, x, y, z, q, t, kind=0, mat=STONE, turn=0.0):
    """A tank: 0 domed, 1 open on its floating lid, 2 under a cone; a hoop, a stair that winds up it."""
    n = k.by(20 if q > 7 else 12, 8, 5)
    prof, mats, top = {
        0: ([(q, z - SUNK), (q, z + t * .8), (q * .78, z + t * .95), (0, z + t * 1.03)], [mat, TRIM, TRIM], None),
        1: ([(q, z - SUNK), (q, z + t * .9), (q, z + t), (q - .7, z + t), (q - .7, z + t * .74)], [mat, SHELL, TRIM, TRIM], ROOF),
        2: ([(q, z - SUNK), (q, z + t * .84), (0, z + t)], [mat, ROOF], None)}[kind]
    k.lathe(prof, n, mats, (x, y), top=top)
    less(k, -2 if kind == 1 else -1)
    if not k.near:
        return
    c = z + t * .46
    k.hoop([(q - .1, c), (q + .5, c), (q + .5, c + .35), (q - .1, c + .35)], n, TRIM, (x, y))
    m, up = max(4, int(q * .65)), t * (.8 if kind != 1 else .96)
    way = [(x + (q + .75) * math.cos(turn + i * 2.4 / m), y + (q + .75) * math.sin(turn + i * 2.4 / m), z + .3 + up * i / m) for i in range(m + 1)]
    for a, b in zip(way, way[1:]):
        k.bar(a, b, 1.3, .3, SHELL)
        less(k, 0, 1)
        k.bar((a[0], a[1], a[2] + 1.1), (b[0], b[1], b[2] + 1.1), .14, .14, TRIM)
        less(k, 0, 1)
    if kind == 1:
        k.bar((x - q + .7, y, z + t * .98), (x + q * .3, y, z + t * .76), 1.0, .25, SHELL)
    else:
        drum(k, x, y, z + t * .99, .9, 1.2)


def ball(k, x, y, z, q, mat=STONE):
    """A sphere on its legs, a walk round its waist."""
    n, m = k.by(14, 7, 5), k.by(6, 4, 3)
    c = z + q * 1.2
    k.lathe([(0 if i in (0, m) else q * math.sin(PI * i / m), c - q * math.cos(PI * i / m)) for i in range(m + 1)], n, mat, (x, y))
    if not k.near:
        return k.box(x - q * .6, x + q * .6, y - q * .6, y + q * .6, z - SUNK, c, TRIM)
    for i in range(8):
        u, v = math.cos(TAU * (i + .5) / 8), math.sin(TAU * (i + .5) / 8)
        k.bar((x + u * q * 1.02, y + v * q * 1.02, z - SUNK), (x + u * q * .97, y + v * q * .97, c), .55, .55, TRIM)
        less(k, 0, 1)
    k.hoop([(q - .1, c - .2), (q + 1.0, c - .2), (q + 1.0, c + .15), (q - .1, c + .15)], n, SHELL, (x, y))
    stand(k, x - 1, x + 1, y - 1, y + 1, c + q * .97, c + q + .9, TRIM)
    k.bar((x + q + .8, y, z), (x + 1, y, c + q + .4), .9, .25, SHELL)


def column(k, x, y, z, q, h, turn=0.0, mat=STONE):
    """A still: a tall drum, a platform every few storeys, the pipe that comes down from its head."""
    k.lathe([(q * 1.25, z - SUNK), (q * 1.25, z + h * .07), (q, z + h * .11), (q, z + h * .62), (q * .8, z + h * .66), (q * .8, z + h * .95), (q * .3, z + h)] if k.near else [(q * 1.2, z - SUNK), (q * .85, z + h)],
            k.by(10, 6, 4), [TRIM, TRIM, mat, SHELL, mat, TRIM] if k.near else mat, (x, y), top=TRIM)
    less(k, -2)
    if not k.near:
        return
    m = max(2, int(h / 9.5))
    for i in range(m):
        c, e = z + h * lerp(.2, .9, i / max(1, m - 1)), q if i < m * .62 else q * .8
        a = turn + (i % 2) * 2.2
        k.hoop([(e - .1, c), (e + 1.6, c), (e + 1.6, c + .25), (e - .1, c + .25)], 5, TRIM, (x, y), a=(a, a + 3.3))
        k.hoop([(e + 1.45, c + 1.1), (e + 1.6, c + 1.1), (e + 1.6, c + 1.25), (e + 1.45, c + 1.25)], 5, SHELL, (x, y), a=(a, a + 3.3))
    u, v = math.cos(turn - .5), math.sin(turn - .5)
    k.pipe([(x + u * (q + .8), y + v * (q + .8), z), (x + u * (q + .8), y + v * (q + .8), z + h * 1.0), (x, y, z + h + .9)], .42, 6, SHELL)


def rack(k, a, b, z, h, r, lines=5, every=9.0):
    """Pipes on portals, from a to b."""
    l, w = math.dist(a, b), lines * 1.25 + .6
    with k.at(a[0], a[1], z, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            return k.box(0, l, -w / 2, w / 2, h - .6, h + .6, STONE)
        m = max(1, round(l / every))
        for i in range(m + 1):
            x = lerp(.5, l - .5, i / m)
            for e in (-1, 1):
                stand(k, x - .3, x + .3, e * w / 2 - .3, e * w / 2 + .3, 0, h - .2, TRIM)
            k.box(x - .35, x + .35, -w / 2 - .5, w / 2 + .5, h - .55, h, SHELL if i % 3 == 0 else TRIM)
        for j in range(lines):
            y, q = (j - (lines - 1) / 2) * 1.25, r.choice((.32, .42, .55))
            k.pipe([(-.4, y, h + q), (l + .4, y, h + q)], q, 6, r.choice((STONE, STONE, TRIM, SHELL)))


def walk(k, a, b, w=1.8, every=0):
    """A footway in the air from a to b, its two rails."""
    k.bar(a, b, w, .35, TRIM, DECK)
    if k.near:
        l = math.dist(a[:2], b[:2])
        u, v = (b[1] - a[1]) / l * w * .48, -(b[0] - a[0]) / l * w * .48
        for e in (-1, 1):
            k.bar((a[0] + e * u, a[1] + e * v, a[2] + 1.2), (b[0] + e * u, b[1] + e * v, b[2] + 1.2), .14, .14, SHELL)
            less(k, 0, 1)
            k.bar((a[0] + e * u, a[1] + e * v, a[2] + .55), (b[0] + e * u, b[1] + e * v, b[2] + .55), .1, .5, TRIM)
            less(k, 0, 1)


def falls(k, a, b, z0, z1, n, r, out=1.1):
    """Pipes that go down a wall into the street (from a to b, left to right from outside), by twos and threes."""
    l = math.dist(a, b)
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            return k.box(.5, l - .5, -out - .3, .1, z0, z1, STONE)
        for i in range(n):
            x, q = lerp(0, l, (i + .5) / n), r.uniform(.4, .8)
            mains(k, [(x, -out, z0), (x, -out, z1 - 1), (x, out * 1.5, z1 + .6)], q, r.choice((STONE, STONE, SHELL, TRIM)))
        if k.near:
            for z in range(int(z0) + 8, int(z1) - 3, 11):
                k.box(-.6, l + .6, -out - .3, .1, z, z + .5, TRIM)


def derrick(k, x, y, z, h, reach, turn, r, mat=TRIM):
    """A crane whose mast still shows from the middle distance, up to the head of its stays."""
    crane(k, x, y, z, h, reach, turn, r, mat)
    if not k.near:
        k.box(x - 1.1, x + 1.1, y - 1.1, y + 1.1, z - SUNK, z + h + 10, mat)
        less(k, 0)


def portal(k, x, y0, y1, z, h, r, load=True):
    """A gantry; from the middle distance one beam on four legs, or its girders would be the first to go."""
    if k.near:
        return gantry(k, x, y0, y1, z, h, r, load)
    k.box(x - 3.2, x + 3.2, y0 - 4, y1 + 4, z + h, z + h + 2.6, SHELL)
    for y in (y0, y1):
        for d in (-1, 1):
            k.bar((x + d * 7.4, y, z - SUNK), (x + d * 2.6, y, z + h + .4), 1.5, 1.5, SHELL)
            less(k, 0, 1)


def stripes(k, x0, x1, y0, y1, out, n):
    """On a wall: a band of warning, dark strokes on ochre."""
    panel(k, x0, x1, y0, y1, out, SHELL)
    if k.near:
        w, h = (x1 - x0) / n, y1 - y0
        for i in range(n):
            a = x0 + w * i
            k.plate([(a, y0 + .06), (a + w * .45, y0 + .06), (a + w * .95, y1 - .06), (a + w * .5, y1 - .06)], out - .1, out + .12, TRIM, TRIM)
            less(k, -1)


def lip(k, a, b, y0, y1, out=0.4, mat=SHELL):
    """A plate laid on an edge of a profile, from a to b (x, z), as wide as from y0 to y1."""
    l = math.dist(a, b)
    nx, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
    if nx * a[0] + nz * 40 < 0:
        nx, nz = -nx, -nz
    tole(k, [(a[0] - nx * .1, a[1] - nz * .1), (a[0] + nx * out, a[1] + nz * out), (b[0] + nx * out, b[1] + nz * out), (b[0] - nx * .1, b[1] - nz * .1)], y0, y1, mat, mat, mat, mat)
    less(k, 5)


def prow_lip(k, x, y0, y1, h):
    """The ochre edge of a plate whose head is at x, h: a coping that runs back over its deck."""
    lip(k, (x, h - 3.6), (x - 4.2, h), y0 - .3, y1 + .3)
    lip(k, (x + .8, h - 10), (x, h - 3.6), y0 - .3, y1 + .3)


def far(k, *solids):
    """From far off: boxes (x0, x1, y0, y1, z0, z1, matter[, roof]) set on the ground, without their undersides."""
    with laid(k):
        for x0, x1, y0, y1, z0, z1, m, *top in solids:
            k.box(x0, x1, y0, y1, z0, z1, m, top[0] if top else DECK)
            less(k, 0)


# ---- In the place of court: the monuments of the yard ----

def bloc1(k, p, s):
    """The roundhouse: sheds like the leaves of a fan round a well, broken on one side, a turntable in the well; ships
    come in by the channel, are turned, and go each to its door."""
    r, gap, n = random.Random(s * 19 + 1), -PI / 3, 16
    high = lambda a: 71 - 11 * math.cos(a - gap)
    if k.far:
        ground(k, 90, 48)
        with laid(k):
            k.hoop(lambda t: [(27, 47), (52, 47), (53.4, high(t)), (35, high(t))], 9, [TRIM, STONE, ROOF, BANDS], a=(gap + .5, gap + TAU - .5))
            less(k, *range(0, 36, 4))
            with k.at(turn=PI / 6):
                k.box(-44, 44, -3, 3, 76, 79, SHELL)
        return far(k, (43, 49, 45, 50, 47, 84, PLATES), (-46, -44, -46, -44, 47, 78, TRIM))
    ground(k, 90, 48, 49.5, PLATES, out=2.5)
    with k.heap("cut"):
        k.loft([([(27 * math.cos(TAU * i / k.by(26, 16, 8)), 27 * math.sin(TAU * i / k.by(26, 16, 8))) for i in range(k.by(26, 16, 8))], z) for z in (36, 60)], PIERS, DECK, DECK)
        with k.at(turn=gap):
            k.box(15, 90, -8, 8, 36.02, 60, PIERS, DECK)
            k.box(38, 90, -8.02, 8.02, 28, 40, PIERS, DECK)
    for i in range(n - 3):
        a, d = gap + TAU * (i + 2) / n, TAU / n * .5 * (.9 if i % 2 else .86)
        h, c = high(a) + (1.6 if i % 2 else -1.2), math.cos(d)
        prof = [(25.8, 35.6), (49.4, 35.6), (50.6, min(52, h - 18)), (53.6, h - 11), (53, h - 4), (49, h), (39, h), (35.5, h - 4.5), (34.5, h - 12), (27.4, h - 13), (25.8, h - 16)]
        if not k.near:
            prof = [(25.8, 40), (49.4, 40), (53.6, h - 11), (53, h - 4), (49, h), (37, h), (34.5, h - 12), (25.8, h - 14)]
        m, side = len(prof), STONE if i % 3 == 0 else PLATES
        v = [(x * math.cos(a + e * d), x * math.sin(a + e * d), z) for e in (-1, 1) for x, z in prof]
        f = [(tuple(range(m)), side, 0, None), (tuple(reversed(range(m, 2 * m))), side, 0, None)]
        for j in range(m):
            t = ((j + 1) % m, j, m + j, m + (j + 1) % m)
            f.append((t, k.matter(t, v, BANDS if j == (6 if k.near else 5) else side, DECK if j != (5 if k.near else 4) else ROOF, TRIM), 0, None))
        k.put(v, f)
        w, wi = 2 * 51 * math.sin(d), 2 * 25.8 * math.sin(d)
        with laid(k), k.at(turn=a):
            if i % 3 == 0:
                lip(k, (53.6 * c, h - 11), (53 * c, h - 4), -w * .5, w * .5)
            elif k.near:
                lip(k, (53.5 * c, h - 9.6), (53.1 * c, h - 5.4), -w * .38, w * .38, .5, BANDS)
            lip(k, (53 * c, h - 4), (49 * c, h), -w * .5, w * .5)
            if k.near:
                lip(k, (39 * c, h), (35.5 * c, h - 4.5), -w * .36, w * .36, -.35)
            # Outside: leaves of windows between fins.
            m = 2 if h > 72 else 1 if h > 67 else 0
            for j in range(m):
                za, zb = lerp(52.5, h - 12, j / m) + .5, lerp(52.5, h - 12, (j + 1) / m) - .8
                xa, xb = [lerp(50.6, 53.6, (z - 52) / (h - 63)) * c for z in (za, zb)]
                tole(k, [(xa - .2, za), (xa + .7, za), (xb + .7, zb), (xb - .2, zb)], -w * .40, w * .40, TRIM, (BANDS, BANDS, PIERS)[(i + j) % 3], ROOF)
                less(k, 5)
            for e in (-1, 1) if k.near else ():
                k.bar((51.4 * c, e * w * .45, 48), (54.4 * c, e * w * .47, h - 11.6), .7, 1.4, TRIM)
                less(k, 0)
            # Inside: its door on the well, slits over it, the lamp of its lip.
            with k.wall((25.8 * c, wi / 2), (25.8 * c, -wi / 2)):
                if k.near:
                    mouth(k, wi / 2, wi - 4.0, 37.2, 8.6, 1.3)
                else:
                    panel(k, 2, wi - 2, 37.2, 45.8, .5, LAMP)
                panel(k, .8, wi - .8, min(50, h - 20), h - 17.5, .5, BANDS)
            if k.near:
                stand(k, 29, 33, -wi * .38, wi * .30, h - 12.6, h - 8.4, r.choice((MACHINE, HULL, BANDS)), ROOF)
                k.box(27.6 * c, 28.0 * c, -wi * .5, wi * .5, h - 12.9, h - 11.6, SHELL)
                stand(k, 41, 48, -w * .36, -w * .02, h, h + r.uniform(2.4, 4.6), r.choice((MACHINE, STONE, PIERS)), ROOF)
                for y in (.12, .30):
                    drum(k, 44.4, w * y, h, 1.5, 1.4)
                # (The slot between two, lit.)
                if i < n - 4:
                    with k.at(turn=TAU / n / 2):
                        k.box(29, 48, -.25, .25, 47.94, 48.6, LAMP)
    # The table, the rails, the ship on it.
    n = k.by(28, 12, 8)
    k.lathe([(21.5, 35.8), (21.5, 38), (20.6, 38.5)], n, [SHELL, TRIM], top=DECK, flags=(0,))
    with laid(k):
        k.hoop([(23.4, 35.9), (24.4, 35.9), (24.4, 36.5), (23.4, 36.5)], n, TRIM)
        k.hoop([(15, 38.4), (15.6, 38.4), (15.6, 38.7), (15, 38.7)], n, SHELL)
        with k.at(turn=gap):
            for y in (-3.6, 3.6):
                stand(k, -20, 20, y - .4, y + .4, 38.5, 39, SHELL)
                stand(k, 24.6, 50, y - .4, y + .4, 36.02, 36.6, SHELL)
            ship(k, 1, 0, 38.9, PI, 1.08)
            # The channel: lights along it, a gate over its mouth, its two quays.
            for x in range(28, 52, k.by(5, 12, 40)):
                for e in (-1, 1):
                    k.box(x, x + .5, *sorted((e * 8.1, e * 7.6)), 39, 47, LAMP)
            for e in (-1, 1):
                k.bar((42, e * 14, 47.9), (42, e * 10, 70), 2.4, 2.4, SHELL)
                k.bar((50, e * 14, 47.9), (46, e * 10, 70), 2.0, 2.0, SHELL)
            for x in (42, 46):
                lattice(k, (x, -13.5, 71), (x, 13.5, 71), 1.6, 3.0, 8, SHELL, .3)
            k.box(40.5, 47.5, -3, 3, 72, 75, MACHINE, ROOF)
            if k.near:
                k.bar((44, 0, 72), (44, 0, 58), .3, .3, TRIM)
                k.box(39, 49, -1.6, 1.6, 55, 58, HULL)
                for y in (-6, 6):
                    k.box(43, 45, y - 1, y + 1, 69.2, 69.7, ENGINE)
        # The crane that spans the well, from roof to roof.
        with k.at(turn=PI / 6):
            for x in (-2.4, 2.4):
                lattice(k, (-44, x, 77.4), (44, x, 77.4), 1.5, 2.8, 22, SHELL, .28)
            for x in (-42, 42):
                for y in (-2.4, 2.4):
                    k.bar((x, y * 1.9, 69), (x, y, 77), 1.2, 1.2, SHELL)
            k.box(8, 16, -3.6, 3.6, 78.6, 81.4, MACHINE, ROOF)
            if k.near:
                k.box(9, 15, -.5, .5, 75.4, 75.8, ENGINE)
                k.bar((12, 0, 76), (12, 0, 60), .3, .3, TRIM)
                k.box(8, 16, -1.6, 1.6, 57, 60, HULL)
        # The four corners.
        for q, y, t in ((46, 47, 38), (40.5, 49.5, 30)):
            stack(k, q, y, 48, 2.1, t, 3)
        tank(k, -44, 44, 48, 6.6, 9, 0, STONE, 1)
        tank(k, -49, 33.6, 48, 2.6, 7, 0, HULL, 0)
        derrick(k, -45, -45, 48, 28, 25, .9, r)
        freight(k, (39, 51.6, -51.4, -41), 48, r, 2, .8)
        plant(k, (39, 51.6, -39.6, -27), 48, r, 6, .9, .7)
        plant(k, (-3, 9, -51, -44.6), 48, r, 6, 1, .6)
        freight(k, (-51, -37.6, -51, -45), 48, r, 2)
        stand(k, -51, -46, -44, -34, 48, 55, BANDS, ROOF)
        stand(k, 46.5, 51.5, 33, 41, 48, 54, MACHINE, ROOF)
        stand(k, 44, 51, -20, -13, 48, 57, BANDS, ROOF)
        stand(k, 12, 18, -51.4, -46, 48, 54, PIERS, ROOF)
        for x, y in ((51, -26), (10.4, -51)):
            flood(k, x, y, 48, 12)
        round_about(k, 49.5, 14, 39, r, but=(0,))
        # (The channel comes out of this side.)
        for a, b, z in ((-49.5, 18, 39), (18, 39, 27.4), (39, 49.5, 39)):
            outside(k, (a, -49.5), (b, -49.5), 14, z, r)


def strip(v0, v1, l=71.2):
    """Between two lines along the diagonal of a block, at v0 and v1 from it (in a frame turned with it)."""
    a, b = l - abs(v0), l - abs(v1)
    return [(-a, v0), (a, v0), (b, v1), (-b, v1)]


def bloc2(k, p, s):
    """The pass: the block split from corner to corner by a chasm where ships go through at half height; plates along it
    on both sides, high quays, bridges aslant from one to the other."""
    r = random.Random(s * 23 + 5)
    ground(k, 90, 26)
    leaves = ((8.5, 22, 57, STONE), (24.6, 39, 67, PLATES), (41.4, 62, 79, STONE), (-28, -7, 72, PLATES), (-46, -30.4, 60, STONE), (-64, -48.4, 69, PLATES))
    with k.at(turn=PI / 4):
        for i, (v0, v1, h, m) in enumerate(leaves):
            o = strip(v0, v1)
            if k.far:
                with laid(k):
                    k.loft([(o, 25), (o, h)], m, DECK, TRIM)
                    less(k, -2)
                continue
            k.loft([(o, 25), (o, h - 9), (grown(o, .6), h - 3.2), (grown(o, .6), h - .8), (grown(o, -.4), h)], [m, m, SHELL, SHELL], DECK, TRIM)
        if k.far:
            with laid(k):
                k.bar((-6, -57, 81), (19, -43.6, 81), 2.4, 3, SHELL)
            return far(k, (-22, -2, -8, 9, 44, 55, BANDS), (-18, -12, 9, 34, 76, 80, SHELL), (-1, 1, -55, -53, 68, 88, SHELL), (-18, -8, 53, 57, 78, 89, PLATES))
        # The house that spans it, and the ways.
        k.loft([(rect(-20, -4, -12, 12), 43), (rect(-22, -2, -12, 12), 46), (rect(-22, -2, -12, 12), 55)], [PLATES, BANDS], ROOF, TRIM)
        with laid(k):
            k.box(-22.6, -1.4, -7.6, 9.2, 54.8, 56, PLATES, ROOF)
            for z in (45.6, 50.4):
                for x, e in ((-22, -1), (-2, 1)):
                    k.box(*sorted((x, x + e * .7)), -7.4, 9.0, z, z + 1.0, SHELL)
            lattice(k, (30, -8, 57), (22, 10, 55.5), 3.4, 3.4, 6, SHELL, .3)
            walk(k, (30, -8, 59), (22, 10, 57.4), 2.6)
            lattice(k, (-46, -8, 50), (-38, 10, 50), 3, 3, 6, TRIM, .3)
            walk(k, (46, -8, 47), (49, 10, 47), 2.2)
            # The bottom: rails, a line of light, what waits there.
            for v in (-1.4, 3):
                stand(k, -58, 58, v - .3, v + .3, 26, 26.6, SHELL)
            for x in range(-56, 60, k.by(8, 28, 60)):
                k.box(x, x + 3.4, -5.6, -5.0, 26.0, 26.8, ENGINE)
                k.box(x, x + .5, 6.9, 7.5, 28, 44, LAMP)
            for x, q, e in ((12, .8, -.08), (-36, .62, .12), (41, .55, PI))[:k.by(3, 1, 0)]:
                ship(k, x, .8, 36 if q > .7 else 30, e, q)
            # Its walls: halls that open on it, quays under them.
            for y, e, h, long in ((-7, 1, 72, 64), (8.5, -1, 57, 62)):
                with k.wall((e * long, y), (-e * long, y)):
                    for i in range(k.by(9, 5, 3)):
                        c = lerp(9, 2 * long - 9, i / k.by(8, 4, 2))
                        if k.near and i % 3 == 1:
                            mouth(k, c, 9, 36, 7, 1.5)
                        else:
                            panel(k, c - 5.4, c + 5.4, 35, 43, 1.7, BANDS if i % 3 else PIERS, ROOF)
                        panel(k, c - 5.8, c + 5.8, 45.2, h - 10.5, 2.1, (BANDS, PLATES, BANDS, PIERS)[(i + (e > 0)) % 4], ROOF)
            # On the plates.
            freight(k, (-40, 40, 11, 20), 57, r, 2, .7)
            stand(k, -51, -42, 10.6, 18, 57, 63, BANDS, ROOF)
            plant(k, (42, 50, 10, 19), 57, r, 5, .9, .6)
            plant(k, (-14, 16, -56, -50), 69, r, 6, .8, .6)
            plant(k, (-19, -11, -27, -8), 72, r, 6, .9, .6)
            plant(k, (15, 23, -27, -8), 72, r, 6, .9, .6)
            portal(k, -15, 11, 36, 67, 9, r)
            stand(k, -20, -10, 9.4, 12.4, 57, 67, TRIM)
            plant(k, (-32, -20, 26, 38), 67, r, 6.4)
            plant(k, (2, 24, 26, 38), 67, r, 9)
            tank(k, 34, 31.4, 67, 5.4, 8, 0, STONE, 2)
            for x, q, t in ((-16, 2.2, 10.6), (-10, 1.7, 9.4)):
                stack(k, x, 55, 79, q, t, 2)
            stand(k, -4, 18, 45, 52, 79, 83, BANDS, ROOF)
            stand(k, -4.6, 18.6, 44.4, 52.6, 83, 83.8, PLATES, ROOF)
            plant(k, (-26, -8, 43, 51), 79, r, 9)
            berth(k, (-44, -20, -27, -8.6), 72, True, .1)
            berth(k, (24, 48, -27, -8.6), 72, True, PI + .1)
            stand(k, -10, 14, -26, -14, 72, 77, MACHINE, ROOF)
            stand(k, -8, 6, -24, -16, 77, 81, BANDS, ROOF)
            stand(k, -8.6, 6.6, -24.6, -15.4, 81, 81.8, PLATES, ROOF)
            for x in (-32, -20, -8, 4):
                tank(k, x, -38, 60, 4.7, 9 + (x % 3), 0 if x % 8 else 2, (STONE, HULL, SHELL, STONE)[(x + 32) // 12], x)
            mains(k, [(-25, -43.6, 61.6), (10, -43.6, 61.6), (10, -43.6, 60)], .7, SHELL)
            plant(k, (12, 34, -44, -32), 60, r, 9)
            derrick(k, 0, -54, 69, 9, 22, .5, r, SHELL)
            for x, y, z in ((62, 10, 57), (-62, 10, 57), (62, -9, 72), (-61, -9, 72)):
                flood(k, x, y, z, 8)
    # The walls on the streets: each leaf ends on two of them.
    with laid(k):
        q = math.sqrt(2)
        e = 71.2 / q
        for v0, v1, h, m in leaves:
            a, b = e - min(abs(v0), abs(v1)) * q, max(-e + 6, e - max(abs(v0), abs(v1)) * q)
            g = 1 if v0 > 0 else -1
            outside(k, (a * g, e * g), (b * g, e * g), 27, h - 10, r, 13)
            outside(k, (-e * g, -b * g), (-e * g, -a * g), 27, h - 10, r, 13)
        round_about(k, 49.5, 8, 25, r)


def bloc3(k, p, s):
    """The admiralty of the yard: a keep where four pairs of plates cross, each with its prow out over a street, none
    as long or as high as another; in the angles, four yards at four levels."""
    r = random.Random(s * 29 + 3)
    ground(k, 90, 30)
    e = 50.4
    yards = ((15.2, e, 15.2, e, 58), (-e, -15.2, 15.2, e, 47), (-e, -15.2, -e, -15.2, 38), (15.2, e, -e, -15.2, 53))
    arms = ((64, 53.9), (75, 53.0), (60, 54.2), (70, 54.2))
    for x0, x1, y0, y1, h in yards:
        o = rect(x0, x1, y0, y1)
        if k.far:
            far(k, (x0, x1, y0, y1, 29, h, STONE))
            continue
        k.loft([(o, 29), (o, h - 5), (grown(o, .7), h - 2.6), (grown(o, .7), h)], [STONE if h in (58, 38) else PLATES, SHELL, SHELL], DECK, TRIM)
    for i, (h, l) in enumerate(arms):
        with k.at(turn=i * PI / 2):
            if k.far:
                with laid(k):
                    tole(k, [(0, 29.2 + .1 * i), (48, 29.2 + .1 * i), (l, h - 9), (l - 5, h), (0, h)], -12, 11, PLATES if i % 2 else STONE)
                    less(k, 6, 2)
                continue
            for y0, y1, d, m in ((-12.6, -1.3, 0, PLATES if i % 2 else STONE), (1.3, 11.8, 4 if i % 2 else 3, STONE if i % 2 else PLATES)):
                a, t = l - d * .8, h - d
                q = [(0, 29.2 + .1 * i), (47, 29.2 + .1 * i), (49, 44), (a, t - 10), (a - .8, t - 3.6), (a - 5, t), (27, t), (22, t + 5 + d * .3), (0, t + 5 + d * .3)]
                tole(k, q, y0, y1, m)
                with laid(k):
                    prow_lip(k, a - .8, y0, y1, t)
                    if k.near:
                        for j in range(3):
                            y = lerp(y0 + 1.4, y1 - 1.4, j / 2)
                            k.bar((49, y, 40), (a - .5, y, t - 11), .7, 1.6, TRIM)
                    for e, y in ((-1, y0), (1, y1)):
                        if abs(y) > 5:
                            yard = yards[(i + (0 if e > 0 else 3)) % 4][4]
                            flank(k, [(17, 25)] + q[1:6] + [(27, t), (17, t)], y, e, yard + 1, t - 3.6, r, 13)
                    # What it carries on its deck.
                    if k.near:
                        k.box(26.8, 27.6, y0 + .8, y1 - .8, t + .9, t + 3.8, BANDS)
                        less(k, 0)
                    m = (y0 + y1) / 2
                    if (i + (y0 > 0)) % 3 == 0:
                        for x in (32, 39.5):
                            tank(k, x, m, t, 3.4, 5, 0, r.choice((STONE, HULL)), 1)
                    elif (i + (y0 > 0)) % 3 == 1:
                        stand(k, 30, 38, y0 + 1.4, y1 - 1.6, t, t + 4, MACHINE, ROOF)
                        stand(k, 39, 44, y0 + 2.4, y1 - 1.6, t, t + 2.6, BANDS, ROOF)
                    else:
                        freight(k, (30, 43, y0 + .8, y1 - .8), t, r, 2, .9)
            if not k.far:
                with laid(k):
                    k.box(48.4, 49.0, -.3, .3, 32, h - 12, LAMP)
                    if k.near:
                        flood(k, l - 7, 0, h - 5, 8)
                        walk(k, (40, -1.6, h - .8), (40, 1.6, h - .8), 3)
    # The keep.
    o = facet(square(0, 0, 33), 8)[0]
    if k.far:
        with laid(k):
            k.loft([(square(0, 0, 32), 60), (square(0, 0, 25), 87)], PLATES, ROOF, TRIM)
            less(k, -2)
            k.bar((-51, 14.8, 76), (-27, 35, 76), 2.2, 3, SHELL)
        return far(k, (19, 23, -48, -44, 52, 84, PLATES), (-46, -44, 19, 21, 46, 82, SHELL))
    k.loft([(o, 50), (o, 74.4), (grown(o, -3.4), 82)], [STONE, PLATES], ROOF, TRIM)
    k.loft([(grown(o, -4.2), 81), (grown(o, -4.2), 85.2)], BANDS, ROOF, TRIM)
    k.loft([(grown(o, -3.2), 85), (grown(o, -3.8), 86.2)], PLATES, ROOF, TRIM)
    with laid(k):
        for a, b in zip(o, o[1:] + o[:1]):
            l = math.dist(a, b)
            with k.wall(a, b):
                for x in (.6, l - 1.4) if k.near else ():
                    panel(k, x, x + .8, 64, 74.2, .7, TRIM)
                if l > 14:
                    panel(k, 2, l - 2, 70.6, 73.6, .5, BANDS)
        plant(k, (-9, 9, -9, 1), 86.2, r, 9, 1, .45)
        if k.near:
            for x, y, t in ((-7, 6, 3.6), (4, 7, 2.6), (8, -3, 3.2)):
                k.mast(x, y, 86.1, .3, t)
        # NE: where the ships of the masters lie.
        berth(k, (18.4, 48.8, 18.4, 48.8), 58, True, .8)
        stand(k, 17, 22, 40, 50, 58, 62, BANDS, ROOF)
        flood(k, 50.4, 50.4, 58, 11)
        flood(k, 50.4, 17, 58, 11)
        # NW: a hull on the stocks, ribs at one end, plates at the other.
        with k.at(-33, 33, 47, .5):
            tole(k, [(-16, 3), (3, 3), (3, 12), (-13, 12), (-17, 8)], -5, 5, STONE, STONE, PLATES, TRIM)
            for i in range(k.by(6, 0, 0)):
                x = 4.6 + 2.7 * i
                f = 1 - i * .06
                k.beam([(x, -5 * f, 12), (x, -5.4 * f, 8), (x, -3.6 * f, 3.4), (x, 0, 2.6), (x, 3.6 * f, 3.4), (x, 5.4 * f, 8), (x, 5 * f, 12)], .7, .8, SHELL)
            k.box(3, 20, -.5, .5, 2.2, 3.4, TRIM)
            for x in (-12, -4, 6, 16) if k.near else ():
                for e in (-1, 1):
                    k.bar((x, e * 8, -.06), (x, e * 3, 4), .7, .7, TRIM)
        derrick(k, -45, 20, 47, 25, 24, .7, r, SHELL)
        plant(k, (-49.5, -39, 39, 50), 47, r, 5.4, .9, .6)
        plant(k, (-28, -17, 40, 50), 47, r, 5.4, .8, .6)
        # SW: the deep yard, freight by the hundred under its gantry.
        freight(k, (-50, -36.6, -50.5, -18), 38, r, 3, .9)
        freight(k, (-31, -17.6, -50.5, -18), 38, r, 4, .85)
        portal(k, -34, -48, -19, 38, 18, r)
        # SE: tanks.
        tank(k, 36, -35, 53, 11.5, 12, 1, STONE, 2.4)
        ball(k, 22.5, -21.5, 53, 4.4)
        ball(k, 22.5, -34, 53, 4.4, HULL)
        stack(k, 21, -46.5, 53, 2.2, 31, 3)
        stand(k, 40, 50, -22, -17, 53, 58, MACHINE, ROOF)
        mains(k, [(22.5, -27.5, 54.6), (30, -27.5, 54.6), (30, -30, 54.6)], .5, SHELL)
        for (x0, x1, y0, y1, h), but in zip(yards, ((0, 3), (0, 1), (1, 2), (2, 3))):
            c = rect(x0, x1, y0, y1)
            for i in range(4):
                if i not in but:
                    outside(k, c[i], c[(i + 1) % 4], 31, h - 5.4, r, 13)
        round_about(k, 49.5, 8, 28, r)


# ---- In the place of terrace: where the yard lives ----

def leaf(k, y0, y1, prof, side):
    """A plate cut in steps, its dwellings: prof from the foot of the first step to the crest, (x, z) by steps."""
    x0, z0 = prof[0]
    back, top = 49.6, prof[-1][1]
    o = [(x0, 24), (back, 24), (back, top - 4), (back - 2, top)]
    for (xa, za), (xb, zb) in zip(prof[::-1], prof[-2::-1]):
        o += [(xa, za), (xa - .5, zb)]
    tole(k, o + [(x0, z0)], y0, y1, side)
    return o


def homes(k, y0, y1, prof, r):
    """Dwellings on the steps of a leaf: glazed fronts between party walls, some further out than others, awnings."""
    n = max(1, round((y1 - y0) / k.by(6.0, 15, 99)))
    for j, ((xa, za), (xb, zb)) in enumerate(zip(prof, prof[1:])):
        k.box(xa - .45, xa + .15, y0 + .2, y1 - .2, za - .7, za + .9, SHELL)
        for i in range(n):
            q = random.Random(r.random())
            a, b, out = lerp(y0, y1, i / n) + .5, lerp(y0, y1, (i + 1) / n) - .5, q.choice((1.0, 1.6, 2.8, 3.6))
            tall = zb - za - q.choice((.9, .9, 3.6))
            if tall < 3:
                tall = zb - za - .9
            k.box(xb - out, xb + .4, a, b, za - SUNK, za + tall, q.choice((BANDS, BANDS, BANDS, STONE)), DECK if out > 2 else ROOF)
            less(k, 0, 3)
            if not k.near:
                continue
            if i:
                k.box(xb - out - .5, xb + .4, a - .75, a - .25, za - SUNK, zb + .5, TRIM)
                less(k, 0, 3)
            what = q.random()
            if what < .34:
                # An awning of the colour of the house.
                tole(k, [(xb - out - 2.3, za + 2.7), (xb - out - 2.3, za + 2.9), (xb - out + .1, za + 3.7), (xb - out + .1, za + 3.4)], a + .3, b - .3, HULL, HULL, HULL, HULL)
                less(k, 4)
            elif what < .5:
                drum(k, xb - out - 1.4, (a + b) / 2, za, .8, 1.8, STONE, WATER)
            elif what < .62:
                stand(k, xb - out - 2.2, xb - out - .9, a + .6, b - .8, za, za + 1.1, HULL)


def bloc4(k, p, s):
    """The crews' valley: dwellings by steps on both banks of a canal that bends in the middle, footbridges between the
    banks, a crest of plates against the wind on one side."""
    r = random.Random(s * 31 + 7)
    ground(k, 100, 27)
    if k.far:
        far(k, (-49.4, 49.4, -14, 15, 26, 29.4, TRIM, WATER), (-28, -25, 40, 51, 80, 93, STONE, SHELL), (21, 24, 40, 51, 70, 88, STONE, SHELL))
    else:
        k.box(-49.5, 49.5, -14, 15, 26, 29.4, TRIM, WATER)
    # (where along the canal, the foot of the bank, crest), the north bank then the south one.
    north = ((-51.4, -27.4, -1, 79), (-25.6, -3.2, -1, 87), (-1.4, 22, 13, 74), (23.8, 51.4, 13, 82))
    south = ((-51.4, -21, 13.4, 66), (-19.2, 6, 13.4, 58), (7.8, 51.4, -.8, 70))
    for turn, banks in ((PI / 2, north), (-PI / 2, south)):
        with k.at(turn=turn):
            for i, (a, b, x0, top) in enumerate(banks):
                m = 5 if turn > 0 or i == 2 else 4
                y0, y1 = (-b, -a) if turn > 0 else (a, b)
                steps = [(lerp(x0, 45, j / m), lerp(32, top, (j / m) ** (.9 if i % 2 else 1.05))) for j in range(m + 1)]
                if k.far:
                    with laid(k):
                        tole(k, [(x0, 26), (49.6, 26), (49.6, top), (40, top), (x0, 36)], y0, y1, STONE if i % 2 else PLATES, BANDS)
                        less(k, 2)
                    continue
                o = leaf(k, y0, y1, steps, STONE if (i + (turn > 0)) % 2 else PLATES)
                with laid(k):
                    homes(k, y0, y1, steps, r)
                    # The crest: a coping, sheds, water on legs.
                    k.box(44.6, 45.3, y0 + .1, y1 - .1, top - .6, top + 1.1, SHELL)
                    y = lerp(y0, y1, r.uniform(.25, .6))
                    if k.near and (turn > 0 or i == 1):
                        for e in (-1.4, 1.4):
                            stand(k, 46.2, 46.6, y + e - .2, y + e + .2, top, top + 3.2, TRIM)
                        k.lathe([(1.7, top + 3), (1.7, top + 6), (0, top + 7)], 8, [HULL, TRIM], (46.4, y))
                    for q in (.1, .85) if k.near else ():
                        stand(k, 45.8, 47.6, lerp(y0, y1, q) - 1.6, lerp(y0, y1, q) + 1.6, top, top + (2.6 if turn > 0 else 1.8), MACHINE, ROOF)
                    # Its back, on the street, and its ends where they show.
                    outside(k, (49.6, y0), (49.6, y1), 28, top - 5, r, 12)
                    if i == 0:
                        flank(k, o, y1 if turn > 0 else y0, 1 if turn > 0 else -1, 30, top - 8, r, 12, False)
                    if i == len(banks) - 1:
                        flank(k, o, y0 if turn > 0 else y1, -1 if turn > 0 else 1, 30, top - 8, r, 12, False)
    if k.far:
        return
    # Fire walls of two leaves, higher than the rest: the plates against the wind.
    for x, h in ((-26.5, 93), (22.9, 88)):
        with k.at(turn=PI / 2):
            tole(k, [(26, 26), (50.6, 26), (52.4, h - 8), (50, h), (46, h), (34, h - 22)], -x - .8, -x + .8, STONE, SHELL, SHELL)
    with laid(k):
        # Stairs that climb each slot.
        for x, y0, y1, z0, z1 in ((-2.3, 14, 44, 32, 72), (-20.1, -14.5, -42, 32, 54), (6.9, -14.5, -42, 32, 55)):
            k.bar((x, y0, z0), (x, y1, z1), 1.7, .7, SHELL, SHELL)
            for e in (-.75, .75):
                k.bar((x + e, y0, z0 + 1.3), (x + e, y1, z1 + 1.3), .12, .12, TRIM)
        # The footbridges, low and high.
        walk(k, (-38, -13.8, 32.5), (-38, -.6, 32.5), 3)
        walk(k, (34, .6, 32.5), (34, 13.4, 32.5), 3)
        walk(k, (-12, -22, 41), (-12, 9, 45), 2.4)
        lattice(k, (-12, -21, 39.4), (-12, 8, 43.4), 2.4, 2.4, 9, TRIM, .2)
        walk(k, (15, -21, 51), (15, 28, 51), 3.4)
        lattice(k, (15, -20, 48.9), (15, 27, 48.9), 3.4, 3.2, 13, SHELL, .28)
        # On the water: boats, quay lamps, the weirs at both ends.
        for x, y, a, q in ((-30, -8, .05, .36), (26, 5, PI - .1, .42), (3, 6, 1.0, .3)):
            ship(k, x, y, 28.6, a, q)
        for x in range(-46, 50, k.by(8, 24, 99)):
            c = -7 if x < -2 else 6
            k.box(x, x + .5, c - 6.6, c - 6.1, 31.6, 32.6, LAMP)
            k.box(x, x + .5, c + 6.1, c + 6.6, 31.6, 32.6, LAMP)
        for x, c in ((-49.6, -7), (48.4, 6)):
            k.box(x, x + 1.2, c - 6.8, c + 6.8, 27, 31.2, SHELL)
        round_about(k, 49.5, 8, 26, r)


def bloc5(k, p, s):
    """The crescent: dwellings by steps in the hollow of a great bent hull, thin at its horns and high at its back,
    round a pool; a lookout on its crest."""
    r, mid, half = random.Random(s * 37 + 1), PI / 4 + .1, 2.03
    n, m = k.by(24, 12, 7), k.by(5, 3, 1)
    cx, cy = -.5, -.5
    ground(k, 100, 40, 49.5, PLATES, out=2.4)

    def shape(t):
        f = abs((t - mid) / half) ** 1.6
        w, h, w0 = lerp(27, 11, f), lerp(88, 50, f), 2.0
        o = [(51.0 - w, 39), (48.5, 39), (52.4, h - 9), (51.8, h - 3), (49.4, h), (49.4 - w0, h)]
        if k.far:
            return [(51.0 - w, 39), (49, 39), (51.5, h), (45, h)]
        for j in range(m):
            z = lerp(h, 41.5, ((j + 1) / m) ** .92)
            x = 49.4 - w0 - (w - 5.5) * (j + 1) / m
            o += [(49.4 - w0 - (w - 5.5) * j / m - .3, z), (x, z)]
        return o
    mats = [TRIM, STONE, PLATES, SHELL, DECK] + [BANDS, DECK] * m + [PLATES]
    k.hoop(shape, n, mats if not k.far else [TRIM, STONE, DECK, BANDS], (cx, cy), a=(mid - half, mid + half))
    if k.far:
        with laid(k):
            k.lathe([(18, 39), (18, 40.6)], 7, SHELL, (cx - 5, cy - 5), top=WATER, flags=(0,))
            less(k, -2)
        return far(k, (-51, -14, -51, -40, 39, 48, STONE, ROOF), (-51, -40, -34, 8, 39, 47, PLATES, ROOF), (45, 49.4, 45, 49.4, 39, 73, PLATES))
    with k.heap("cut"):
        k.lathe([(17.4, 36), (17.4, 60)], k.by(28, 14, 6), PIERS, (cx - 5, cy - 5), top=DECK, flags=(0,))
    k.lathe([(17.8, 35), (17.8, 38.2)], k.by(28, 14, 6), TRIM, (cx - 5, cy - 5), top=WATER, flags=(0,))
    with laid(k):
        k.hoop([(17.5, 39.9), (18.6, 39.9), (18.6, 40.9), (17.5, 40.9)], k.by(28, 12, 6), SHELL, (cx - 5, cy - 5))
        with k.at(cx, cy):
            # Party walls that run down all the steps, coloured awnings, stairs.
            q = k.by(23, 7, 0)
            for i in range(q):
                a = mid - half + 2 * half * (i + .5) / q
                o = shape(a)
                with k.at(turn=a):
                    steps = o[6:]
                    for j in range(m if k.near else 0):
                        (xa, za), (xb, zb) = steps[2 * j], steps[2 * j + 1]
                        top = o[5][1] if j == 0 else steps[2 * j - 1][1]
                        tole(k, [(xa - 3.4, za - SUNK), (xa + .4, za - SUNK), (xa + .4, top + .6), (xa - 1.2, top + .6), (xa - 3.4, za + 3.4)], -.3, .3, TRIM, SHELL if j == 0 else TRIM, TRIM)
                        less(k, 2, 3)
                        w = xa * math.pi * 2 * half / (2 * PI) / q * .8
                        if r.random() < .55 and w > 1.2:
                            y = w * 1.05
                            x = xa - r.choice((1.4, 2.2))
                            k.box(x, xa + .3, y - w * .55, y + w * .55, za + 2.9, za + 3.2, HULL)
                            if r.random() < .5:
                                k.box(x - .2, xa + .3, y - w * .4, y + w * .4, za - SUNK, za + 2.6, r.choice((STONE, BANDS, HULL)), ROOF)
                    # The outside: ribs, leaves of windows between.
                    h = o[3][1]
                    if k.near:
                        k.bar((48.9, 0, 40), (53.0, 0, h - 5.6), .8, 1.5, TRIM)
                        less(k, 0)
                    with k.at(turn=half / q):
                        l = 50 * 2 * half / q
                        for j in range(int((h - 45) / 12) if h > 57 else 0):
                            zb = 42 + 12 * j + 9.6
                            xa, xb = [lerp(48.5, 52.4, (z - 39) / (h - 48)) - .55 for z in (zb - 9.6, zb)]
                            tole(k, [(xa, zb - 9.6), (xa + 1.0, zb - 9.6), (xb + 1.0, zb), (xb, zb)], -l * .36, l * .36, TRIM, r.choice((BANDS, BANDS, PIERS, PLATES)), ROOF)
                            less(k, 5)
                    if k.near and i % 2:
                        stand(k, 47.6, 49.2, -1.6, 1.6, o[5][1], o[5][1] + r.uniform(1.6, 3), r.choice((MACHINE, STONE)), ROOF)
            # The lookout: a mast of lattice at the back, its cabin, its stays.
            with k.at(turn=mid):
                lattice(k, (47, 0, 86), (47, 0, 94), 3, 3, 3, SHELL, .25)
                k.box(44.4, 49.4, -2.8, 2.8, 93.4, 96, BANDS, ROOF)
                k.box(43.8, 50.0, -3.4, 3.4, 95.8, 96.5, PLATES, ROOF)
                k.mast(47, 0, 96.4, .2, 3.4)
                for e in (-1, 1) if k.near else ():
                    for a in (.38, .75):
                        h = shape(mid + e * a)[5][1]
                        k.bar((47, 0, 93), (48 * math.cos(a), e * 48 * math.sin(a), h), .3, .3, TRIM)
        # The pool: a jetty, a pavilion on it, boats, lamps round it.
        with k.at(cx - 5, cy - 5, 0, mid):
            k.box(-19, -3, -1.6, 1.6, 40.0, 40.6, TRIM, DECK)
            k.lathe([(4.6, 37.5), (4.6, 40.8)], 10 if k.near else 6, SHELL, (0, 0), top=DECK, flags=(0,))
            k.lathe([(2.8, 40.7), (2.8, 44)], 10 if k.near else 6, BANDS, (0, 0), flags=(0,))
            k.lathe([(5.0, 44), (5.0, 44.5), (0, 46.4)], 10 if k.near else 6, [SHELL, ROOF], (0, 0), flags=(0,))
            ship(k, 7, -10, 37.9, 1.0, .33)
            ship(k, 6, 11, 37.9, 2.3, .26)
            for i in range(k.by(12, 0, 0)):
                a = TAU * i / 12
                k.box(18 * math.cos(a) - .25, 18 * math.cos(a) + .25, 18 * math.sin(a) - .25, 18 * math.sin(a) + .25, 40.8, 42.2, LAMP)
        # Between its horns: low halls by the street, steps down to the pool; behind it, the plant of the quarter.
        for x0, x1, y0, y1, h in ((-51, -39, -34, -15, 6), (-51, -39, -51, -38.6, 9), (-35, -14, -51, -40, 7), (-9.6, 10, -51, -42.4, 5), (-51, -43, -11, 8, 5)):
            stand(k, x0, x1, y0, y1, 40, 40 + h, r.choice((STONE, PLATES)), DECK)
            stand(k, x0 + 1.5, x1 - 3.4, y0 + 1.5, y1 - 2.4, 40 + h, 43 + h, BANDS, ROOF)
            stand(k, x0 + 2.2, x0 + 4.4, y0 + 2.2, y0 + 4.4, 43 + h, 45 + h, MACHINE, ROOF)
            rim(k, rect(x0, x1, y0, y1), 40 + h, .4, .5)
            for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1))):
                with k.wall(a, b):
                    panel(k, 1.2, math.dist(a, b) - 1.2, 40.8, 38.6 + h, .5, BANDS)
        berth(k, (-37.4, -21.6, -37.4, -21.6), 40, True, mid)
        # The market round the pool, and the paths that lead to it.
        with k.at(cx - 5, cy - 5):
            k.hoop([(20.4, 39.9), (20.9, 39.9), (20.9, 40.14), (20.4, 40.14)], k.by(26, 12, 6), SHELL)
            for i in range(k.by(21, 0, 0)):
                a, b = TAU * i / 21, r.uniform(1.8, 2.6)
                if abs((a - mid - PI + PI) % TAU - PI) < .3:
                    continue
                with k.at(turn=a):
                    stand(k, 22.4, 24.6, -b, b, 40, 41.2, r.choice((STONE, HULL, TRIM)))
                    for e in (-1, 1):
                        stand(k, 24.4, 24.6, e * b - .1, e * b + .1, 40, 43.6, TRIM)
                    tole(k, [(21.4, 42.7), (24.9, 43.6), (24.9, 43.8), (21.4, 42.9)], -b - .2, b + .2, HULL, HULL, HULL, HULL)
        for i in range(k.by(9, 0, 0)):
            a = mid - half + .25 + (2 * half - .5) * i / 8
            u, v = math.cos(a), math.sin(a)
            x, y = 20.6 * u, 20.6 * v
            k.box(x - .3, x + .3, y - .3, y + .3, 40, 44.6, TRIM)
            k.box(x - .5, x + .5, y - .5, y + .5, 44.6, 45, ENGINE)
        stack(k, 47, 47, 40, 2.4, 33, 3)
        tank(k, 41.6, 49.2, 40, 2.4, 8, 0, HULL)
        tank(k, -44, 46, 40, 6.4, 11, 2, STONE, 1)
        plant(k, (36, 52, -52, -40), 40, r, 6, 1, .8)
        plant(k, (14, 27, -51.6, -45.6), 40, r, 6, 1, .7)
        plant(k, (-51.6, -45, 12, 27), 40, r, 6, 1, .7)
        plant(k, (44, 51.6, 30, 42), 40, r, 6, 1, .8)
        flood(k, 50.6, -36, 40, 14)
        flood(k, -36, 50.6, 40, 14)
        round_about(k, 49.5, 14, 31, r)


def bloc6(k, p, s):
    """The winding street: a road of decks that climbs round the block once and a half, a step at each corner and more,
    dwellings along its edge, shops under its inner wall, and at the end of it the common chimney."""
    r = random.Random(s * 41 + 9)
    e, i_, w = 50.4, 31.0, 17.0
    corners = [(-e, -18, -e, -i_), (-18, 17, -e, -i_), (17, e, -e, -i_), (i_, e, -i_, 4), (i_, e, 4, e), (-6, i_, i_, e), (-e, -6, i_, e), (-e, -i_, -4, i_), (-e, -i_, -i_, -4),
               (-i_, 14, -i_, -w), (14, i_, -i_, 6), (-w, i_, w, i_), (-i_, -w, -w, i_)]
    coil = [(*c, 40 + 3.5 * i) for i, c in enumerate(corners)]
    if k.far:
        ground(k, 100, 34)
        far(k, *[(x0, x1, y0, y1, 33, h + (4.2 if h > 81 else 0), STONE if i % 2 else PLATES, ROOF if h > 81 else DECK) for i, (x0, x1, y0, y1, h) in enumerate(coil)])
        with laid(k):
            k.lathe([(5.4, 60), (4.6, 99)], 4, PLATES, (-1.4, 0), top=LAMP)
        return
    ground(k, 100, 34)
    for i, (x0, x1, y0, y1, h) in enumerate(coil):
        o = rect(x0, x1, y0, y1)
        k.loft([(o, 32 + .1 * i), (o, h)], STONE if i % 2 else PLATES, DECK, TRIM)
    k.box(-w - .1, 14.1, -w - .1, w + .1, 31.8, 56, PIERS, DECK)
    k.box(13, i_ - .1, 5, w + 1, 31.7, 74, STONE, DECK)
    with laid(k):
        # The road: along its outer edge a coping, dwellings and gaps; along its inner side shops; stairs at each step.
        ways = (((-e, -e), (-18, -e)), ((-18, -e), (17, -e)), ((17, -e), (e, -e)), ((e, -i_), (e, 4)), ((e, 4), (e, e)), ((i_, e), (-6, e)), ((-6, e), (-e, e)), ((-e, i_), (-e, -4)), ((-e, -4), (-e, -i_)))
        for i, (a, b) in enumerate(ways):
            z, l = coil[i][4], math.dist(a, b)
            with k.at(a[0], a[1], z, math.atan2(b[1] - a[1], b[0] - a[0])):
                k.box(0.1, l - .1, -.35, .5, -1.5, .9, SHELL)
                # (The road itself, dark, its middle line: from the air, a ribbon that winds.)
                x0, x1 = (0 if i in (1, 2, 4, 6, 8) else 10.4 if i else 4), (l - 10.4 if i in (2, 4, 6) else l)
                stand(k, x0, x1, 10.4, 16.4, 0, .14, TRIM, ROOF)
                stand(k, x0, x1, 13.2, 13.6, .14, .26, SHELL)
                if i in (2, 4, 6):
                    stand(k, l - 16.4, l - 10.4, 16.4, 20, 0, .14, TRIM, ROOF)
                    stand(k, l - 13.6, l - 13.2, 13.6, 20, .14, .26, SHELL)
                m = max(1, round(l / k.by(6.4, 14, 99)))
                for j in range(m):
                    q = random.Random(r.random())
                    x0, x1, h, d = l * j / m + .35, l * (j + 1) / m - .35, q.choice((4.4, 7.6, 7.6, 10.8)), q.uniform(6.5, 8)
                    if q.random() < .13:
                        if k.near:
                            stand(k, x0 + 1, x0 + 1.4, 1, 1.4, 0, 3.4, TRIM)
                            stand(k, x0 + .8, x0 + 1.6, .8, 1.6, 3.4, 3.8, ENGINE)
                        continue
                    stand(k, x0, x1, 1.1, d, 0, h, q.choice((BANDS, BANDS, PLATES, STONE)), ROOF)
                    if not k.near:
                        continue
                    k.box(x0 + .5, x1 - .5, d - .06, d + .9, .4, h - 1.2, BANDS)
                    less(k, 2)
                    k.box(x0 - .2, x1 + .2, 1.04, d + .3, h - .04, h + .3, q.choice((TRIM, PLATES)), ROOF)
                    what = q.random()
                    if what < .4:
                        drum(k, (x0 + x1) / 2, 3.4, h + .3, 1.1, 2.6, HULL, WATER)
                    elif what < .75:
                        stand(k, x0 + .8, x0 + 3, 1.6, 5, h + .3, h + 2.6, q.choice((MACHINE, STONE)), ROOF)
                    if q.random() < .5:
                        tole(k, [(x0 + .6, 2.8), (x1 - .6, 2.8), (x1 - .6, 3.1), (x0 + .6, 3.1)], d, d + 2.6, HULL, HULL, HULL, HULL)
                # The inner side: shops, their awnings, a line of light.
                near_in = 20.4
                lo, up = 20.6 if i == 0 else .8, l - (20.8 if i in (2, 4, 6) else .8)
                m = max(1, round((up - lo) / k.by(5.2, 17, 99)))
                for j in range(m if up - lo > 3 else 0):
                    x0, x1 = lerp(lo, up, j / m) + .3, lerp(lo, up, (j + 1) / m) - .3
                    k.box(x0, x1, near_in - 1.6, near_in + .3, -SUNK, 4.2, BANDS if (i + j) % 4 else LAMP, ROOF)
                    less(k, 0, 4)
                    if k.near and r.random() < .6:
                        tole(k, [(x0, 3.0), (x1, 3.0), (x1, 3.3), (x0, 3.3)], near_in - 3.6, near_in - 1.55, HULL, HULL, HULL, HULL)
                # The stairs up to the next.
                if i < 8 and i not in (2, 4, 6):
                    k.bar((l - 7.5, 13.4, -.2), (l + .2, 13.4, 3.3), 6.6, .9, SHELL, STONE)
                elif i < 8:
                    k.bar((l - 13.4, 12.6, -.2), (l - 13.4, 20.3, 3.3), 6.6, .9, SHELL, STONE)
        # Its inner walls, above the shops.
        for a, b, z0, z1 in (((-i_, -i_), (14, -i_), 48.4, 70.6), ((14, -i_), (i_, -i_), 52, 74), ((i_, -i_), (i_, 6), 55.4, 74), ((i_, 6), (i_, i_), 59, 73), ((i_, i_), (-w, i_), 62.4, 77.6), ((-w, i_), (-i_, i_), 66, 81), ((-i_, i_), (-i_, -w), 69.4, 81)):
            outside(k, a, b, z0, z1, r, 9, False, 1.4)
        outside(k, (-e, -i_), (-i_, -i_), 40.6, 65.4, r, 9, False)
        # The end of the road: gardens of plant, the well, the chimney.
        plant(k, (-29, 13, -30, -18), 71.5, r, 8, .95, .8)
        plant(k, (15.5, 30, -30, 4), 75, r, 8, .95, .8)
        plant(k, (-15, 29, 18.4, 30), 78.5, r, 8, .95, .8)
        # (The common hall, over all the rest.)
        stand(k, -29.4, -18.6, -14.4, 28.4, 82, 85.6, BANDS, ROOF)
        stand(k, -30, -18, -15, 29, 85.6, 86.2, PLATES, ROOF)
        for i in range(k.by(5, 0, 0)):
            drum(k, -24, -11 + 9 * i, 86.2, 1.6, 1.1)
        for (x0, x1, y0, y1, h) in coil[9:]:
            rim(k, rect(x0 + .2, x1 - .2, y0 + .2, y1 - .2), h, .7, .5)
        for x in (-16.6, 13.2):
            for y in range(-13, 16, k.by(5, 15, 60)):
                k.box(x, x + .4, y, y + 1, 57, 69, LAMP)
        c = (-1.4, 0)
        stack(k, *c, 56, 5.2, 43.4, 5)
        for a in range(k.by(4, 0, 0)):
            t = TAU * a / 4 + .4
            k.bar((c[0] + 4.4 * math.cos(t), 4.4 * math.sin(t), 84), (c[0] + 13 * math.cos(t), 13 * math.sin(t), 56), .5, .5, TRIM)
        # The walls on the streets.
        for i, (a, b) in enumerate(ways):
            outside(k, a, b, 36, coil[i][4] - 1.6, r, 12)
        round_about(k, 49.5, 8, 33, r)


# ---- In the place of works: what most of an industrial world is made of ----

def cage(k, p, z, h, n, r):
    """An open frame of steel: posts, floors of grating, braces, a machine on some of them."""
    x0, x1, y0, y1 = p
    if not k.near:
        return stand(k, x0 + 1, x1 - 1, y0 + 1, y1 - 1, z, z + h * .9, TRIM, DECK)
    for x in (x0, (x0 + x1) / 2, x1):
        for y in (y0, y1):
            stand(k, x - .35, x + .35, y - .35, y + .35, z, z + h, TRIM)
    for i in range(1, n + 1):
        c = z + h * i / n
        k.box(x0 - 1, x1 + 1, y0 - 1, y1 + 1, c - 1.0, c - .55, SHELL if i == n else TRIM, DECK)
        k.box(x0 - 1, x1 + 1, y0 - 1.05, y0 - .9, c + .3, c + .45, SHELL)
        k.box(x1 + .9, x1 + 1.05, y0 - 1, y1 + 1, c + .3, c + .45, SHELL)
        a, b = z + h * (i - 1) / n, c - 1
        for u, v in (((x0, y0), ((x0 + x1) / 2, y0)), ((x1, y0), (x1, y1)), ((x1, y1), ((x0 + x1) / 2, y1)), ((x0, y1), (x0, y0))):
            k.bar((*u, a if i % 2 else b), (*v, b if i % 2 else a), .35, .35, TRIM)
            less(k, 0, 1)
        if i < n:
            q = r.uniform(.1, .45)
            stand(k, lerp(x0, x1, q), lerp(x0, x1, q + .45), lerp(y0, y1, .2), lerp(y0, y1, .8), c - .55, c + h / n * .55, r.choice((MACHINE, STONE, HULL, BANDS)), ROOF)


def bloc7(k, p, s):
    """The refinery: a field of round things, open tanks in their bunds, spheres on legs, stills in a row; a wall of
    silos that goes down into the street on one side, racks of pipes that cross between all of them."""
    r = random.Random(s * 43 + 11)
    silos = (-41.5, -23.5, -5.5, 12.5)
    if k.far:
        ground(k, 85, 50)
        far(k, (-50, 30, 36, 53, 20, 67, STONE, ROOF), (-50, 21, 42, 47, 67, 74, BANDS, ROOF), (20, 30, 37, 50, 49, 77, PIERS, ROOF), (28, 50, -8, 22, 49, 73, TRIM), (43, 48, -48, -43, 49, 84, PLATES), (34, 40, 8, 14, 73, 82, STONE), (-51, 20, 29, 34, 56, 58.4, STONE, STONE), (12, 17, -51, 28.9, 55, 57, STONE, STONE))
        with laid(k):
            for x, y, q, t in ((-35, -34, 14.5, 14), (-38, -4, 10.5, 15), (-8, 0, 8, 15)):
                k.lathe([(q, 49), (q, 50 + t)], 5, STONE, (x, y), top=ROOF)
                less(k, -2)
        return
    ground(k, 85, 50, 49.5, PLATES, out=2.4)
    n = k.by(18, 10, 5)
    for i, x in enumerate(silos):
        k.lathe([(3.5, 6), (8.5, 14), (8.5, 58), (8.5, 61), (8.5, 65), (5, 68.2)], n, [TRIM, STONE, SHELL, STONE, ROOF] if i % 2 else [TRIM, PLATES, SHELL, PLATES, ROOF], (x, 44.6), top=ROOF)
    k.box(20.6, 30, 37, 50.6, 40, 74, PIERS, ROOF)
    k.loft([(rect(27.6, 51.4, -9, 23), 49), (rect(27.6, 51.4, -9, 23), 53)], PLATES, DECK, TRIM)
    with laid(k):
        # The silos: hoops, legs of pipe between them, the gallery that feeds them, its tower.
        if k.near:
            for x in silos:
                for z in (22, 32, 42, 55):
                    k.hoop([(8.4, z), (9.0, z), (9.0, z + .6), (8.4, z + .6)], 9, TRIM, (x, 44.6), a=(.1, PI - .1))
                    less(k, -1, -2)
                k.box(x - 1.4, x + 1.4, 43.2, 46, 68, 69.9, MACHINE)
                k.box(x + 8.2, x + 9.8, 47, 50.5, 12, 62, TRIM)
        k.box(-49, 21, 42.2, 47.0, 69.8, 73.6, BANDS, ROOF)
        k.box(-49.6, 21.2, 41.8, 47.4, 73.4, 74.2, PLATES, ROOF)
        k.box(-49.6, 21.2, 41.8, 47.4, 69.1, 69.75, SHELL)
        for x in range(-46, 20, 6) if k.near else ():
            k.box(x - .3, x + .3, 41.7, 47.5, 69.6, 73.5, TRIM)
        k.box(20, 30.6, 36.4, 51.2, 74, 75, SHELL, ROOF)
        plant(k, (21, 30, 37, 50), 75, r, 7, 1, .8)
        for z in range(44, 72, 7) if k.near else ():
            k.box(20.2, 30.4, 36.6, 51, z, z + .8, TRIM)
        with k.wall((20.6, 37), (30, 37)):
            stripes(k, 1, 8.4, 51.6, 53.6, .3, 4)
        # The belt that climbs to it.
        k.bar((25.2, -30, 52), (25.2, 37.2, 71.5), 3.2, 2.6, BANDS, ROOF)
        lattice(k, (25.2, -30, 50.0), (25.2, 37.2, 69.4), 3.0, 1.8, 18, SHELL, .22)
        for y, z in ((-12, 55), (4, 59.8), (20, 64.4)):
            for e in (-1.6, 1.6):
                k.bar((25.2 + e * 1.8, y, 50), (25.2 + e, y, z), .5, .5, TRIM)
        stand(k, 20.5, 30, -36, -28, 50, 56, STONE, ROOF)
        # The great tanks, in their bunds.
        rim(k, rect(-51.4, -18.6, -51.4, -17.6), 50, 1.3, .7, STONE)
        rim(k, rect(-51.4, -25.6, -15.6, 31.6), 50, 1.3, .7, STONE)
        tank(k, -36, -35, 50, 14.2, 14, 1, STONE, 3.4)
        tank(k, -39, -4, 50, 10.4, 15, 0, STONE, -.9)
        tank(k, -42.5, 20.5, 50, 7.2, 11, 1, HULL, -1.4)
        tank(k, -30, 13, 50, 4.0, 9, 2, STONE, 0)
        tank(k, -30, 25.6, 50, 4.4, 8, 2, SHELL, 0)
        tank(k, -22.8, -47, 50, 3.3, 11, 0, HULL, 2)
        for y in (-12.4, 5.4):
            ball(k, -11.4, y, 50, 7.0, STONE if y > 0 else HULL)
        ball(k, 3.4, -3.6, 50, 5.0)
        # Racks of pipes between them all.
        rack(k, (-51, 31.6), (20, 31.6), 50, 7.4, r, 6)
        rack(k, (14.4, 29), (14.4, -51), 50, 6.0, r, 6)
        rack(k, (11, -20.6), (-18, -20.6), 50, 4.2, r, 3)
        mains(k, [(-36, -21.4, 58), (-36, -16.4, 58), (-39, -14.6, 58)], .8, SHELL)
        mains(k, [(-11.4, 5.4, 66), (-11.4, 31, 66), (-11.4, 31, 58.6)], .5, SHELL)
        mains(k, [(-11.4, -12.4, 66), (3.4, -3.6, 62), (12, -3.6, 62), (12, -3.6, 57)], .5, STONE)
        # The stills on their table.
        rim(k, rect(27.6, 51.4, -9, 23), 53, .3, .6)
        for x, y, q, t, a in ((33.4, 17, 2.9, 30, 2.4), (41, 18, 2.3, 25, .6), (47.4, 17, 2.6, 20, .2), (34.4, 7.6, 2.0, 27.5, 3.4), (47.6, -4, 2.6, 15, 5.6)):
            column(k, x, y, 53, q, t, a)
        cage(k, (39, 48, 2, 10), 53, 17, 4, r)
        for i in range(k.by(3, 0, 0)):
            y = -6.2 + 3.4 * i
            with k.at(31, y, 54.6, 0):
                k.pipe([(-2.4, 0, 0), (10.4, 0, 0)], 1.2, 8, (STONE, HULL, STONE)[i])
                for x in (0, 8):
                    k.box(x - .4, x + .4, -1.3, 1.3, -1.66, 0, TRIM)
        mains(k, [(33.4, 17, 83), (33.4, 11, 83), (34.4, 7.6, 80.6)], .6, SHELL)
        # The heaters, the flare, the control house, what waits to be loaded.
        for i in range(2):
            x = -9 + 11 * i
            with k.at(x, -31, 50, 0):
                tole(k, [(-4.2, -SUNK), (4.2, -SUNK), (4.2, 7), (1.6, 11), (-1.6, 11), (-4.2, 7)], -6, 5, PLATES if i else STONE, MACHINE, ROOF)
                k.box(-3.4, 3.4, -6.7, -5.9, .8, 5.6, LAMP if i else BANDS)
            stack(k, x, -31, 60.4, 1.5, 17 - 3 * i, 1)
        stack(k, 46.4, -46.4, 50, 1.3, 34.6, 2)
        if k.near:
            for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.bar((46.4 + e * 4.4, -46.4 + g * 4.4, 50), (46.4 + e * 1.2, -46.4 + g * 1.2, 79), .5, .5, TRIM)
            for z in (57, 64, 71):
                w = lerp(4.4, 1.2, (z - 50) / 29)
                k.box(46.4 - w, 46.4 + w, -46.4 - w, -46.4 + w, z, z + .5, TRIM, DECK)
        k.box(20, 36, -50.6, -41, 49.9, 55, STONE, ROOF)
        k.box(19.4, 36.6, -51.2, -40.4, 54.9, 58.4, BANDS, ROOF)
        k.box(18.8, 37.2, -51.6, -39.8, 58.3, 59.2, SHELL, ROOF)
        plant(k, (20, 36, -50, -41), 59.2, r, 8, 1, .6)
        freight(k, (34, 51, -34, -13), 50, r, 2, .75)
        plant(k, (-16, 10.6, -51, -38.6), 50, r, 6.6, .9, .6)
        plant(k, (-8, 10, 8, 26), 50, r, 6.5, .85, .6)
        plant(k, (34, 50, 25.4, 50), 50, r, 8.4, .95)
        freight(k, (38, 51, -40, -36), 50, r, 1, 1)
        for x, y in ((-51, -16.6), (51, -51), (12, -51), (50.8, 51)) if k.near else ():
            flood(k, x, y, 50, 13)
        # Down the walls.
        falls(k, (-46, -49.5), (-28, -49.5), -20, 41, 5, r)
        falls(k, (49.5, -4), (49.5, 20), -20, 41, 7, r)
        outside(k, (-28, -49.5), (49.5, -49.5), 14, 41, r)
        outside(k, (49.5, -49.5), (49.5, -5), 14, 41, r)
        outside(k, (49.5, 21), (49.5, 49.5), 14, 41, r)
        outside(k, (49.5, 49.5), (31, 49.5), 14, 41, r, 10)
        outside(k, (-49.5, 49.5), (-49.5, -49.5), 14, 41, r)


def furnace(k, x, y, z, top, q, r):
    """A blast furnace: hearth, belly, the long throat; the ring that blows it, floors round it, its head gear."""
    h, n = top - z, k.by(20, 9, 5)
    prof = [(q, z - SUNK), (q, z + 5), (q * .74, z + 7.4), (q * .94, z + 12.6), (q * .94, z + 15), (q * .55, z + h * .72), (q * .55, z + h * .78), (q * .34, z + h * .86), (q * .34, z + h * .93)]
    k.lathe(prof if k.near else [prof[i] for i in (0, 1, 3, 5, 8)], n, [TRIM, LAMP, STONE, SHELL, PLATES, SHELL, PLATES, TRIM] if k.near else [TRIM, STONE, PLATES, PLATES], (x, y), top=TRIM)
    if not k.near:
        return
    c = z + 9.2
    k.hoop([(q * 1.08, c), (q * 1.08 + 1.7, c), (q * 1.08 + 1.7, c + 1.7), (q * 1.08, c + 1.7)], n, SHELL, (x, y))
    for i in range(8):
        a = TAU * (i + .5) / 8
        u, v = math.cos(a), math.sin(a)
        k.bar((x + u * (q + .9), y + v * (q + .9), c + .4), (x + u * q * .74, y + v * q * .74, z + 7), .6, .6, TRIM)
        k.bar((x + u * (q + 2.6), y + v * (q + 2.6), z), (x + u * (q * .8 + 1), y + v * (q * .8 + 1), z + h * .5), .6, .6, TRIM)
        less(k, 0)
    for f, e in ((.5, .80), (.68, .65), (.87, .4)):
        c = z + h * f
        k.hoop([(q * e - .8, c), (q * e + 2.4, c), (q * e + 2.4, c + .35), (q * e - .8, c + .35)], 14, TRIM, (x, y))
        k.hoop([(q * e + 2.2, c + 1.2), (q * e + 2.4, c + 1.2), (q * e + 2.4, c + 1.4), (q * e + 2.2, c + 1.4)], 14, SHELL, (x, y))
    # The head: two uptakes, a frame, the wheels of the skip.
    c = z + h * .88
    for e in (-1, 1):
        k.pipe([(x, y + e * q * .3, c), (x, y + e * (q * .3 + 1.6), c + 1.4), (x, y + e * (q * .3 + 1.6), top - 1.4), (x + 2.6, y, top - .9)], .8, 6, STONE)
        for g in (-1, 1):
            k.bar((x + g * 2.6, y + e * 2.6, c), (x + g * 1.6, y + e * 1.6, top), .5, .5, SHELL)
    k.box(x - 2.4, x + 2.4, y - 2.4, y + 2.4, top - 2.6, top - 2.1, TRIM, DECK)


def bloc8(k, p, s):
    """The furnaces: three of them in a row, each lower than the last, each with its ramp aslant from the ore bins, its
    three stoves and its catcher of dust; iron that runs in the open to the ladles; the mill behind, all its length."""
    r, z = random.Random(s * 47 + 3), 45.0
    fires = ((-31, 2, 84.4, 9.4), (1, 3, 77.5, 8.6), (31, 2, 71.5, 7.8))
    mill = [(31, 43), (49.4, 43), (51.8, 56), (47, 62.4), (42, 62.4), (31, 56.4)]
    ground(k, 85, z, 49.5, STONE if not k.far else PLATES, out=2.4 if not k.far else 0)
    if k.far:
        far(k, (-50, 50, -50, -31, 44, 52, PIERS, DECK), (-48, 42, 17, 26, 44, 69, STONE, ROOF), (44, 50, 20, 28, 44, 84, PLATES))
        with laid(k), k.at(turn=PI / 2):
            tole(k, [mill[i] for i in (0, 2, 3, 5)], -51, 51, STONE, STONE, ROOF)
        with laid(k):
            for x, y, t, q in fires:
                k.lathe([(q, z - 1), (q * .9, z + 15), (q * .36, t)], 5, [STONE, PLATES], (x, y), top=TRIM)
                less(k, -2)
                k.bar((x - 13.5, -34, 51), (x - 1.8, y - 1.6, t - 3), 3.4, 2.6, SHELL)
        return
    with k.at(turn=PI / 2):
        tole(k, mill, -51, 51, PLATES, PLATES, ROOF)
    k.box(-51, 51, -51, -32, 44, 50.5, PLATES, TRIM)
    # (Its glass, made one with the roof: what is only laid on so wide a slope blackens it all round.)
    for i in range(k.by(6, 3, 0)):
        x = lerp(-42, 42, i / k.by(5, 2, 1))
        k.bar((x, 33.4, 57.8), (x, 40.6, 61.7), 8.6, 1.2, BANDS)
    with laid(k):
        # The bins and their heaps: ore, coke, lime; the bridge that fills them.
        n = k.by(7, 7, 4)
        for i in range(n):
            a, b = lerp(-50.4, 50.4, i / n), lerp(-50.4, 50.4, (i + 1) / n)
            m, q = (DECK, TRIM, STONE, DECK, TRIM, SHELL, DECK)[i], r.uniform(4.4, 6.0)
            k.loft([([(lerp((a + b) / 2, x, f), lerp(-42, y, f)) for x, y in rect(a + .6, b - .6, -50, -33.6)], c) for c, f in ((50.4, 1), (50.4 + q * .55, .62), (50.4 + q, .16))], m, m, m)
            less(k, -2)
        for i in range(n + 1):
            x = lerp(-50.6, 50.6, i / n)
            stand(k, x - .5, x + .5, -51, -32, 50.5, 55, STONE, SHELL)
        for y in (-51, -32):
            stand(k, -51.1, 51.1, y - .55, y + .55, 50.5, 54.2, PLATES, SHELL)
        portal(k, -22, -50.4, -32.4, 54.2, 9, r)
        with k.wall((-51.55, -51.55), (51.55, -51.55)):
            for x in (6, 44, 82):
                stripes(k, x, x + 15, 51.2, 53.2, .3, 7)
        portal(k, 26, -50.4, -32.4, 54.2, 9, r, False)
        # The furnaces.
        for i, (x, y, t, q) in enumerate(fires):
            furnace(k, x, y, z, t, q, r)
            # The cast house: a floor, the runner of iron, its hood.
            k.box(x - 9, x + 9, y - 19, y - q * .7, z - SUNK, z + 3.2, PLATES, DECK)
            less(k, 0)
            stand(k, x - .8, x + .8, y - 19.05, y - q * .9, z + 3.2, z + 3.6, LAMP)
            for e in (-1, 1) if k.near else ():
                stand(k, x + e * 1.3 - .35, x + e * 1.3 + .35, y - 19.1, y - q * .95, z + 3.2, z + 4.2, TRIM)
                stand(k, x + e * 8.4 - .5, x + e * 8.4 + .5, y - 18.4, y - 17.4, z + 3.2, z + 9.6, TRIM)
                stand(k, x + e * 8.4 - .5, x + e * 8.4 + .5, y - 11.4, y - 10.4, z + 3.2, z + 9.6, TRIM)
            tole(k, [(x - 9.6, z + 9.4), (x + 9.6, z + 9.4), (x + 9.6, z + 10), (x + 3, z + 12.6), (x - 3, z + 12.6), (x - 9.6, z + 10)], y - 19.4, y - 9.6, SHELL, TRIM, ROOF)
            k.box(x - 2.4, x + 2.4, y - 18.8, y - 10, z + 12.5, z + 13.6, BANDS, ROOF)
            # The ramp, aslant; the skip on it, its trestle.
            a, b = (x - 13.5, -34, 51), (x - 1.8, y - 1.6, t - 3.0)
            lattice(k, a, b, 3.6, 2.6, 10, SHELL, .32)
            k.bar((a[0], a[1], a[2] + 1.5), (b[0], b[1], b[2] + 1.5), 2.2, .3, TRIM)
            f = r.uniform(.45, .7)
            g = [lerp(a[j], b[j], f) for j in range(3)]
            k.box(g[0] - 1.5, g[0] + 1.5, g[1] - 1.7, g[1] + 1.7, g[2] + 1.2, g[2] + 4.2, HULL, TRIM)
            for e in (-1, 1):
                k.bar((lerp(a[0], b[0], .42) + e * 3.6, lerp(a[1], b[1], .46), z), (lerp(a[0], b[0], .46) + e * 1.4, lerp(a[1], b[1], .46), lerp(a[2], b[2], .46) - 1.2), .8, .8, SHELL)
            # The stoves and the main that joins them; the catcher of dust.
            u = t - 14 - 2 * i
            for j in range(3):
                c = x - 7.4 + 7.4 * j
                k.lathe([(3.2, z - SUNK), (3.2, u - 3.4), (2.5, u - 1.1), (0, u)], k.by(10, 5, 4), [STONE if j != i else HULL, TRIM, TRIM], (c, 21.6))
                less(k, -1)
                if k.near:
                    k.hoop([(3.1, u - 9), (3.8, u - 9), (3.8, u - 8.4), (3.1, u - 8.4)], 10, SHELL, (c, 21.6))
                    k.box(c - .8, c + .8, 17.0, 18.8, z + 6, z + 8, MACHINE)
                    k.box(c - .3, c + .3, 24.7, 25.6, z, u - 4, TRIM)
            if k.near:
                walk(k, (x - 10, 18.2, u - 3), (x + 10, 18.2, u - 3), 1.6)
            c = (x + q + 5.6, y + 3)
            k.lathe([(1.0, z + 3), (3.6, z + 8.5), (3.6, z + 17), (1.3, z + 21)], k.by(10, 6, 4), [TRIM, STONE, STONE], c, top=TRIM)
            if k.near:
                for e, g in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    k.bar((c[0] + e * 3, c[1] + g * 3, z), (c[0] + e * 2.6, c[1] + g * 2.6, z + 12), .5, .5, TRIM)
            mains(k, [(x + 2.4, y, t - 1.1), (x + 5, y + .4, t - .9), (c[0], c[1], z + 24), (c[0], c[1], z + 20)], 1.1, STONE)
        mains(k, [(-48, 16.2, z + 7), (43, 16.2, z + 7)], 1.15, SHELL)
        # Where the iron goes: two rails, the ladles that wait under the runners.
        for y in (-21.6, -18.8):
            stand(k, -51, 51, y - .25, y + .25, z, z + .5, SHELL)
        for i, x in enumerate((-46, -31, -16, 1, 12, 31, 42) if k.near else ()):
            stand(k, x - 3.4, x + 3.4, -22.2, -18.2, z + .4, z + 1.5, TRIM)
            k.lathe([(1.5, z + 1.4), (2.0, z + 4.0), (1.6, z + 4.0), (1.5, z + 3.4)], 9, [HULL if i % 2 else PLATES, TRIM, TRIM], (x, -20.2), top=LAMP if x in (-31, 1, 31, 12) else MACHINE, flags=(0,))
        stand(k, -51, -44, -29, -24, z, z + 7, BANDS, ROOF)
        plant(k, (-42, 51, -31, -23.4), z, r, 9, .8, .5)
        freight(k, (43, 51.4, -13, 12), z, r, 2, .6)
        plant(k, (44, 51.6, -16, 10), z, r, 7, .9, .8)
        plant(k, (-51.6, -43, 5, 15), z, r, 7, 1, .7)
        # The mill: ribs, a lantern that glows from end to end, hoods, doors on the street.
        for i in range(k.by(13, 4, 0)):
            x = lerp(-50, 50, i / k.by(12, 3, 1))
            for a, b in (((31, 56.4), (42, 62.4)), ((47, 62.4), (51.8, 56))):
                k.bar((x, a[0], a[1] + .1), (x, b[0], b[1] + .1), .9, 1.1, SHELL if i % 6 == 0 else TRIM)
        k.box(-49, 49, 42.8, 46.2, 62.3, 64.6, LAMP)
        k.box(-49.6, 49.6, 42.0, 47.0, 64.5, 65.4, PLATES, ROOF)
        for i in range(k.by(17, 0, 0)):
            x = lerp(-48, 48, i / 16)
            k.box(x - .35, x + .35, 42.5, 46.5, 62.3, 64.6, TRIM)
        with k.wall((-51, 31), (51, 31)):
            for i in range(k.by(9, 0, 0)):
                c = lerp(6, 96, i / 8)
                panel(k, c - 4.6, c + 4.6, z + 1.4, z + 9.6, .7, BANDS if i % 3 else PIERS)
        stack(k, 47.6, 21, z, 2.6, 39.4, 3)
        stack(k, 47.8, 28, z, 2.0, 31, 2)
        for x, y in ((-51, -30.4), (51, -22.6), (-50.6, 28)):
            flood(k, x, y, z, 14)
        falls(k, (20, -49.5), (44, -49.5), -20, 36, 7, r)
        outside(k, (-49.5, -49.5), (19, -49.5), 14, 36, r)
        outside(k, (49.5, -49.5), (49.5, 49.5), 14, 36, r)
        outside(k, (49.5, 49.5), (-49.5, 49.5), 14, 36, r)
        outside(k, (-49.5, 49.5), (-49.5, -49.5), 14, 36, r)


def cooler(k, x, y, z, q, h):
    """A cooling tower: a skirt of struts over its basin, the shell drawn in at the waist, dark inside."""
    n = k.by(30, 12, 6)
    form = lambda f: q * (.64 + .36 * (1 - f / .82) ** 1.9 if f < .82 else .64 + .03 * (f - .82) / .18)
    fs = k.by((0, .16, .34, .56, .82, 1), (0, .3, .82, 1), (0, .5, 1))
    prof = [(form(f), z + 4.6 + (h - 4.6) * f) for f in fs]
    top, m = z + h, len(fs) - 1
    prof += [(prof[-1][0] - 1.0, top), (form(.7) - 1.2, z + h * .7), (form(.45) - 1.4, z + h * .5)]
    k.lathe(prof, n, [STONE] * (m - 1) + [SHELL, TRIM, MACHINE, MACHINE], (x, y), top=PIERS)
    k.lathe([(q + 2.6, z - SUNK), (q + 2.6, z + 1.3)], n, STONE, (x, y), top=WATER, flags=(0,))
    less(k, -2)
    if not k.near:
        return k.lathe([(q * .86, z), (q * .86, z + 5)], n, PIERS, (x, y))
    k.lathe([(q * .84, z + 1), (q * .84, z + 5)], n, PIERS, (x, y), flags=(0,))
    less(k, -1, -2)
    for i in range(40):
        a, b = PI * (i + (0 if i % 2 else 1)) / 20, PI * (i + (1 if i % 2 else 0)) / 20
        k.bar((x + (q + .4) * math.cos(a), y + (q + .4) * math.sin(a), z + 1), (x + (q - .3) * math.cos(b), y + (q - .3) * math.sin(b), z + 5), .5, .5, TRIM)
        less(k, 0, 1)
    k.hoop([(q - .4, z + 4.3), (q + .5, z + 4.3), (q + .5, z + 5.3), (q - .4, z + 5.3)], n, SHELL, (x, y))
    for i in range(10):
        # (Down the middle of a facet, away from its corners.)
        a, c = TAU * (i / 10 + .5 / n), math.cos(PI / n)
        way = [(x + (form(f) * c + .14) * math.cos(a), y + (form(f) * c + .14) * math.sin(a), z + 4.6 + (h - 4.6) * f) for f in fs]
        for u, v in zip(way, way[1:]):
            k.bar(u, v, .55, .55, TRIM)
            less(k, 0, 1)
    c = z + h * .5
    w = form((h * .5 - 4.6) / (h - 4.6))
    k.hoop([(w - .3, c), (w + 1.4, c), (w + 1.4, c + .3), (w - .3, c + .3)], n, SHELL, (x, y))


def bloc9(k, p, s):
    """The power house: two cooling towers, one half the other, the long turbine hall and the tall boilers across from
    them, a belt that climbs with the coal, and between all of it the yard of wires."""
    r, z = random.Random(s * 53 + 7), 46.0
    hall = [(-50.6, 44), (-29, 44), (-27.4, 48), (-27.4, 58), (-34, 65.4), (-42, 65.4), (-51.8, 57)]
    if k.far:
        ground(k, 85, z)
        far(k, (20, 51, -51, -15, 45, 70, PLATES, ROOF), (22, 48, -12, -7, 45, 84, PLATES))
        with laid(k):
            for x, y, q, h in ((-26, 25, 22, 38.6), (30.5, 30.6, 17, 31)):
                k.lathe([(q, z - 1), (q * .68, z + h * .6), (q * .67, z + h)], 6, STONE, (x, y), top=MACHINE)
                less(k, -2)
            k.bar((-46, -3.4, 48), (22.4, -31.6, 77), 3.2, 4, PIERS, ROOF)
            with k.at(turn=PI / 2):
                tole(k, [hall[i] for i in (0, 1, 3, 4, 5, 6)], -14, 51, STONE, STONE, ROOF)
        return
    ground(k, 85, z, 49.5, PLATES, out=2.4)
    with k.at(turn=PI / 2):
        tole(k, hall, -14, 51.4, STONE, STONE, ROOF)
    # The boilers: three plates side by side, each with its bunker, raked to the street.
    for i, (a, b, h) in enumerate(((20, 29.4, 68), (30.6, 40, 73), (41.2, 50.6, 66))):
        with k.at(turn=PI / 2):
            tole(k, [(-50.4, 44), (-15, 44), (-15, h - 9), (-20, h - 6), (-24, h), (-40, h), (-44, h - 6), (-51.6, h - 12)], -b, -a, PLATES if i % 2 else STONE, PLATES, ROOF)
    # The ribs of the hall, glass between.
    with one_with(k):
        for i in range(k.by(10, 4, 0)):
            x = lerp(-50.6, 13.2, i / k.by(9, 3, 1))
            for a, b in (((-51.8, 57), (-42, 65.4)), ((-34, 65.4), (-27.4, 58))):
                k.bar((x, a[0], a[1] + .1), (x, b[0], b[1] + .1), .9, 1.2, SHELL if i % 3 == 0 else TRIM)
            if i < 9 and i % 3 != 2:
                k.bar((x + 3.5, -33.2, 64.6), (x + 3.5, -28.4, 59.2), 4.8, .9, BANDS)
                k.bar((x + 3.5, -50.4, 58.3), (x + 3.5, -43.2, 64.45), 4.8, .9, BANDS)
    with laid(k):
        cooler(k, -26, 25.4, z, 22.4, 38.8)
        cooler(k, 30.8, 31, z, 16.6, 30.5)
        # The turbine hall: hoods, great doors.
        for i in range(k.by(4, 4, 0)):
            x = -43 + 15.4 * i
            stand(k, x - 4.4, x + 4.4, -41.4, -34.6, 65.4, 68.6, MACHINE, ROOF)
            for y in (-39.6, -36.4) if k.near else ():
                drum(k, x - 2, y, 68.6, 1.3, 1.2)
                drum(k, x + 2, y, 68.6, 1.3, 1.2)
        with k.wall((13.2, -27.4), (-51, -27.4)):
            for i in range(k.by(9, 4, 0)):
                c = lerp(4.5, 59.7, i / k.by(8, 3, 1))
                if i % 4 == 2 and k.near:
                    mouth(k, c, 4.6, z + 1.4, 6, 1.2)
                else:
                    panel(k, c - 2.9, c + 2.9, z + 1.2, z + 10.4, .7, BANDS if i % 2 else PIERS)
        with k.wall((-51.4, -28.4), (-51.4, -51)):
            mouth(k, 11, 12, z + 1.4, 8.4, 1.4)
            stripes(k, 4, 18, 59.4, 61.4, .3, 7)
        # The boilers: ribs, louvres, ducts from each to its stack, the house of the belt on top.
        for i, (a, b, h) in enumerate(((20, 29.4, 68), (30.6, 40, 73), (41.2, 50.6, 66))):
            m = (a + b) / 2
            stand(k, a + 1.4, b - 1.4, -38, -26, h, h + 3.6, BANDS if i != 1 else MACHINE, ROOF)
            with k.wall((b, -15), (a, -15)):
                for j in range(k.by(3, 1, 0)):
                    panel(k, 1, 8.4, z + 1.5 + j * 5.6, z + 5.6 + j * 5.6, .8, (BANDS, PIERS, BANDS)[(i + j) % 3], ROOF)
            k.bar((m, -20.6, h - 9), (m, -9.4, z + 9), 4.4, 4.0, STONE)
            stand(k, m - 3.4, m + 3.4, -13, -6, z, z + 7.4, MACHINE, ROOF)
            stack(k, m, -9.4, z + 7, 2.3, (31.4, 27, 23)[i], 3)
            if k.near:
                for y in (-42.2, -48):
                    k.bar((a + .4, y, h - 3 - (-42.2 - y) * .8 + .4), (b - .4, y, h - 3 - (-42.2 - y) * .8 + .4), 1.2, 1.2, TRIM)
                k.bar((m, -44.8, h - 6.1), (m, -50.8, h - 11), 6, .8, BANDS)
        k.box(21.2, 49.6, -33.6, -30.4, 76.4, 79.6, BANDS, ROOF)
        k.box(20.8, 50.0, -34.2, -29.8, 79.5, 80.3, SHELL, ROOF)
        for x in (24.6, 35.2, 46):
            stand(k, x - 1.2, x + 1.2, -33, -31, 66, 76.5, TRIM)
        # The belt, from the coal to the top of the boilers.
        k.bar((-46, -3.4, 49), (22.4, -31.6, 78), 3.0, 2.8, PIERS, ROOF)
        lattice(k, (-46, -3.4, 46.8), (22.4, -31.6, 75.8), 3.0, 2.0, 18, SHELL, .24)
        for f in (.3, .55, .8):
            x, y, c = lerp(-46, 22.4, f), lerp(-3.4, -31.6, f), lerp(46.8, 75.8, f)
            for e in (-1, 1):
                k.bar((x + e * 2.6, y, z if f < .7 else 65), (x + e * 1.0, y, c), .6, .6, SHELL)
        stand(k, -51, -43, -7.6, .6, z, z + 6.4, STONE, ROOF)
        # The yard of wires: portals, transformers with their fins and their three horns.
        for i in range(k.by(5, 3, 0)):
            x = -38 + 12 * i
            for y in (-23.4, -14.6):
                for d in (-1.1, 1.1):
                    k.bar((x + d, y, z - SUNK), (x + d * .3, y, z + 11.2), .4, .4, TRIM)
            lattice(k, (x, -24.4, z + 11.4), (x, -13.6, z + 11.4), 1.2, 1.2, 4, SHELL, .16)
            if k.near and i < 4:
                for y in (-22, -19, -16):
                    k.bar((x, y, z + 10.8), (x + 6, y, z + 9.6), .14, .14, TRIM)
                    k.bar((x + 6, y, z + 9.6), (x + 12, y, z + 10.8), .14, .14, TRIM)
            stand(k, x + 2.6, x + 8.6, -21.4, -16.6, z, z + 4.4, MACHINE if i % 2 else STONE, TRIM)
            for j in range(k.by(3, 0, 0)):
                k.lathe([(.55, z + 4.3), (.3, z + 5), (.55, z + 5.6), (.3, z + 6.3), (.4, z + 7.2)], 6, SHELL, (x + 4 + 1.7 * j, -19), top=TRIM, flags=(0,))
                k.box(x + 3 + 2 * j, x + 3.4 + 2 * j, -22.6, -15.4, z + .6, z + 3.8, TRIM)
        rim(k, rect(-41, 17, -25.4, -12.4), z, .9, .3, TRIM)
        # The rest of the deck.
        rack(k, (3.4, 50), (3.4, -10), z, 6.4, r, 5)
        plant(k, (-51, -44, -26, -9), z, r, 7, .9, .6)
        plant(k, (6.6, 13.6, -9, 14), z, r, 7, .95, .8)
        plant(k, (14, 19, -13, 10), z, r, 6.5, .9, .7)
        plant(k, (5.6, 13, 38, 51), z, r, 6.5, .9, .7)
        plant(k, (20, 51, -4.6, 9.4), z, r, 7.2, .9, .7)
        plant(k, (-51, -43, 44, 51.4), z, r, 7, 1, .7)
        plant(k, (-51, -46, -8, 3), z, r, 5, .0)
        mains(k, [(-4, 16, z + 2), (12, 16, z + 2), (12, 26, z + 2)], 1.3, STONE)
        mains(k, [(-26, 1, z + 2), (-26, -10, z + 2)], 1.4, STONE)
        for x, y in ((51, 11), (-51, 1.8), (17, 51)):
            flood(k, x, y, z, 13)
        falls(k, (49.5, 12), (49.5, 40), -20, 37, 6, r, 1.3)
        outside(k, (-49.5, -49.5), (49.5, -49.5), 14, 37, r)
        outside(k, (49.5, -49.5), (49.5, 11), 14, 37, r)
        outside(k, (49.5, 49.5), (-49.5, 49.5), 14, 37, r)
        outside(k, (-49.5, 49.5), (-49.5, -49.5), 14, 37, r)


# ---- In the place of vaults: halls ----

def bloc10(k, p, s):
    """The great roof: one hall under three hoods of plates that slide back over one another toward a corner, like
    scales, with light between; another corner is torn away, and shows the ship that is made there; masts at the corners stay it all."""
    r = random.Random(s * 59 + 13)
    e = 53.4
    one, two, three = (rect(-19, 47, -25, 47), rect(3, 43.5, -5, 43.5), rect(20, 41, 14, 41))
    if k.far:
        ground(k, 95, 40)
        with laid(k):
            k.loft([(rect(-46, 46, -46, 46), 39), (rect(-46, 46, -46, 46), 57)], BANDS, TRIM, TRIM)
            less(k, -1, -2)
            for a, b, z0, z1, z2 in ((rect(-e, e, -e, e), one, 56, 59, 69), (grown(one, 1), two, 71, 73, 81), (grown(two, 1), three, 83, 85, 89)):
                k.loft([(a, z0), (a, z1), (b, z2)], [SHELL, STONE], ROOF, TRIM)
                less(k, -2)
        return far(k, *[(x - 1.4, x + 1.4, y - 1.4, y + 1.4, 39, 90, TRIM) for x, y in ((-50.6, -50.6), (50.6, 50.6), (-50.6, 50.6))])
    ground(k, 95, 40)

    def hood(a, b, c, d, z0, z1, z2, m, cut=7.0):
        """From its eaves (a, cut at the corners) up to its neck (b)."""
        a, b = facet(a, cut)[0], facet(b, cut * .6)[0]
        k.loft([(grown(a, -c), z0), (a, z0 + 1), (a, z1), (b, z2)], [TRIM, SHELL, m], d, TRIM)
        return a, b
    with k.heap("body"):
        k.box(-45.5, 45.5, -45.5, 45.5, 39, 60, TRIM, ROOF)
        a1, b1 = hood(rect(-e, e, -e, e), one, 3, ROOF, 56, 58.6, 69, STONE)
    with k.heap("cut"):
        k.box(12, 90, -90, -11, 41, 69.7, PIERS, DECK)
    k.loft([(facet(grown(one, -2.4), 5)[0], 67), (facet(grown(one, -2.4), 5)[0], 73)], BANDS, ROOF, TRIM)
    a2, b2 = hood(grown(one, 1.4), two, 2, ROOF, 72, 74, 82, PLATES, 6)
    k.loft([(facet(grown(two, -2), 3.6)[0], 80), (facet(grown(two, -2), 3.6)[0], 85)], BANDS, ROOF, TRIM)
    a3, b3 = hood(grown(two, 1.2), three, 1.4, ROOF, 84, 85.6, 89.4, STONE, 5)
    # Ribs down the slopes, glass between some of them.
    with one_with(k):
        for (a, b, z1, z2, n) in ((a1, b1, 58.6, 69, k.by(9, 2, 0)), (a2, b2, 74, 82, k.by(6, 1, 0)), (a3, b3, 85.6, 89.4, k.by(4, 0, 0))):
            for i in range(8):
                u0, u1, v0, v1 = a[i], a[(i + 1) % 8], b[i], b[(i + 1) % 8]
                torn = lambda q: a is a1 and q[0] > 11 and q[1] < -10
                if not torn(u0) and not torn(v0):
                    k.bar((*u0, z1 + .2), (*v0, z2 + .2), 1.1, 1.3, SHELL)
                m = n if math.dist(u0, u1) > 20 else 1 if k.near else 0
                for j in range(m):
                    f, g = (j + 1) / (m + 1), (j + .5) / (m + 1)
                    p0, p1 = [[lerp(c[t], d[t], f) for t in (0, 1)] for c, d in ((u0, u1), (v0, v1))]
                    if not torn(p0) and not torn(p1):
                        k.bar((*p0, z1 + .15), (*p1, z2 + .15), .8, 1.0, TRIM)
                    if (j + i) % 3 != 1 and k.near and m > 2:
                        p0, p1 = [[lerp(c[t], d[t], g) for t in (0, 1)] for c, d in ((u0, u1), (v0, v1))]
                        q0, q1 = [(*[lerp(p0[t], p1[t], w) for t in (0, 1)], lerp(z1, z2, w)) for w in (.14, .86)]
                        if not torn(q0) and not torn(q1):
                            k.bar(q0, q1, math.dist(u0, u1) / (m + 1) * .46, .9, BANDS if (j + i) % 3 else MACHINE)
    with laid(k):
        # What walks on the roof: hatches, hoods, the crawler on its rail.
        for x, y, z, w in ((-38, 22, 63.2, 5), (-36, -14, 63.8, 4.4), (-22, -38, 63.8, 5), (-4, 14, 78.6, 4), (-8.6, -10, 77.0, 3.6), (30, -13.6, 78.4, 3.4)):
            stand(k, x - w, x + w, y - w * .7, y + w * .7, z - 3, z + 2.6, r.choice((MACHINE, STONE, PLATES)), ROOF)
            drum(k, x - w * .4, y, z + 2.6, w * .3, 1.3)
            drum(k, x + w * .4, y, z + 2.6, w * .3, 1.3)
        stack(k, 36, 34, 89, 1.5, 5.9, 0)
        stack(k, 31, 35, 89, 1.1, 4.6, 0)
        stand(k, 24, 28, 18, 37, 89.4, 92, BANDS, ROOF)
        drum(k, 35, 22, 89.4, 2.4, 1.8)
        # Under the eaves: raking posts, the hall lit behind them.
        c = rect(-45.5, 45.5, -45.5, 45.5)
        for i in range(4):
            u, v = c[i], c[(i + 1) % 4]
            l = 91.0
            x0, x1 = {0: (0, 56), 1: (36, 91)}.get(i, (0, 91))
            with k.wall(u, v):
                n = max(1, round((x1 - x0) / k.by(13, 30, 99)))
                for j in range(n):
                    m, w = x0 + (x1 - x0) * (j + .5) / n, (x1 - x0) / n
                    if (i + j) % 3 == 1:
                        mouth(k, m, w - 5, 41.6, 8.6, 1.6)
                    else:
                        panel(k, m - w * .43, m + w * .43, 41, 49, .8, BANDS if (i + j) % 3 else PIERS, ROOF)
                    panel(k, m - w * .45, m + w * .45, 51.4, 55.8, .8, BANDS)
                for j in range(k.by(n + 1, 2, 0)):
                    m = lerp(x0 + 1.6, x1 - 1.6, j / max(1, n))
                    with k.upright():
                        k.bar((m, -2.2, 39.9), (m, -6.2, 57.4), 1.1, 1.6, SHELL if j % 2 else TRIM)
        # The torn corner: the frames that carry its lips, the hull, its gantry, its cradle.
        for x, y in ((13.6, -46), (13.6, -28), (46, -12.6), (30, -12.6)):
            k.bar((x, y, 40.9), (x, y, 62), 1.6, 1.6, SHELL)
        k.bar((13, -12, 41), (26, -26, 72.2), 2.2, 2.2, SHELL)
        k.bar((44, -13, 41), (33, -27, 72.2), 2.0, 2.0, SHELL)
        k.bar((14, -44, 41), (25, -30, 72.2), 2.0, 2.0, SHELL)
        with k.wall((12, -45.4), (12, -11)):
            for j in range(k.by(3, 2, 0)):
                panel(k, 1.5 + 11 * j, 10.6 + 11 * j, 43, 55, .9, LAMP if j == 1 else BANDS)
        with k.wall((12, -11), (45.4, -11)):
            for j in range(k.by(3, 2, 0)):
                panel(k, 1.5 + 11 * j, 10.6 + 11 * j, 43, 55, .9, LAMP if j == 1 else BANDS)
        with k.at(33, -31, 43.4, -PI / 4):
            ship(k, 0, 0, .4, 0, .95)
            for x in (-12, -4, 4, 12):
                for g in (-1, 1):
                    k.bar((x, g * 9.6, -2.5), (x, g * 5, 4.4), .7, .7, TRIM)
        portal(k, 40, -50, -18, 41, 17, r)
        plant(k, (13.5, 24, -46, -38), 41, r, 5.2, .9, .6)
        plant(k, (42, 49, -18, -13), 41, r, 5.2, .9, .6)
        for x, y in ((47, -48), (16, -48)):
            flood(k, x, y, 40, 13)
        # The masts at the corners, their stays.
        for x, y in ((-50.6, -50.6), (50.6, 50.6), (-50.6, 50.6)):
            lattice(k, (x, y, 39.9), (x, y, 88), 2.6, 2.6, 14, TRIM, .26, False)
            k.box(x - 1.8, x + 1.8, y - 1.8, y + 1.8, 88, 90.4, SHELL)
            k.mast(x, y, 90.3, .2, 4)
            for b, z in ((a2, 74.2), (a3, 85.8))[:k.by(2, 1, 0)]:
                q = min(b, key=lambda q: math.dist(q, (x, y)))
                k.bar((x, y, 88.6), (q[0] * .97, q[1] * .97, z), .35, .35, TRIM)
        round_about(k, 49.5, 10, 38, r)


def bloc11(k, p, s):
    """The comb: a high spine of plates, and from it four round-backed hangars, none as long as the next; ships in the
    slips between them, nose to the spine."""
    r = random.Random(s * 61 + 5)
    spine = [(25, 40), (49.4, 40), (51, 52), (52.6, 64), (48.6, 72), (37, 72), (33, 68), (27, 66), (25, 62)]
    teeth = ((-50.6, -33, 51.4, 52, 8.6), (-19, -3.6, 43, 49, 7.4), (9, 27.4, 51.8, 54, 9.2), (40, 50.8, 36, 48, 5.6))
    if k.far:
        ground(k, 95, 42)
        with laid(k):
            with k.at(turn=PI / 2):
                tole(k, [spine[i] for i in (0, 1, 3, 4, 5)], -51, 51, STONE, STONE, DECK)
            for x0, x1, l, a, b in teeth:
                with k.at((x0 + x1) / 2, 0, 0, -PI / 2):
                    w = (x1 - x0) / 2
                    k.loft([(rect(-26, l, -w, w), 41), (rect(-26, l, -w, w), a + 1), (rect(-26, l, -w * .45, w * .45), a + b)], [STONE, ROOF], ROOF, TRIM)
                    less(k, -2)
        return far(k, (40, 46, 32, 36, 65, 92, PLATES), (-44, -8, 38, 47, 71, 86, BANDS))
    ground(k, 95, 42, 49.5, PLATES, out=2.4)
    with k.at(turn=PI / 2):
        tole(k, spine, -51.4, 51.4, PLATES, PLATES, DECK)
    for i, (x0, x1, l, a, b) in enumerate(teeth):
        w, c = x1 - x0, (x0 + x1) / 2
        with k.at(c, 0, 0, -PI / 2):
            k.barrel(-25.6, l, w, 41, a, b, STONE if i % 2 else PLATES, ROOF if i % 2 else STONE, PLATES, k.by(12, 8, 4))
            # Ribs over its back, a line of light along the crown.
            with one_with(k):
                n = k.by(max(4, round((l + 25) / 9)), 2, 0)
                for j in range(n + 1 if n else 0):
                    x = lerp(-24.6, l - .5, j / n)
                    way = [(x, (w / 2 + .1) * math.cos(PI * q / 8), a + (b + .1) * math.sin(PI * q / 8)) for q in range(9)] if k.near else [(x, (w / 2 + .1) * math.cos(PI * q / 4), a + (b + .1) * math.sin(PI * q / 4)) for q in range(5)]
                    k.beam(way, 1.0 if j < n else 1.6, 1.2, TRIM if j < n else SHELL, (1, 0, 0))
                k.box(-24, l - 3, -1.5, 1.5, a + b - .5, a + b + 1.0, BANDS, ROOF)
            with laid(k):
                for j in range(n + 1 if k.near else 0):
                    x = lerp(-24.6, l - .5, j / n)
                    for e in (-1, 1):
                        k.box(x - .5, x + .5, *sorted((e * (w / 2 - .06), e * (w / 2 + .9))), 42, a - .3, TRIM if j < n else SHELL)
                for j in range(k.by(3, 0, 0)):
                    drum(k, lerp(-14, l - 8, j / 2) + 2, 0, a + b + 1.0, 1.1, 1.0)
                # Its flanks on the slips; its mouth, a fan of glass over it.
                for u, v in (((-24, -w / 2), (l, -w / 2)), ((l, w / 2), (-24, w / 2))):
                    with k.wall(u, v):
                        m = k.by(round((l + 24) / 9), 3, 0)
                        for j in range(m):
                            q, t = (l + 24) * (j + .5) / m, (l + 24) / m * .36
                            panel(k, q - t, q + t, 43.4, a - .8, .6, BANDS if (i + j) % 3 else PIERS)
                with k.wall((l, -w / 2), (l, w / 2)):
                    k.arch(w / 2, w - 2.4, a - 2.4, a + b * .8, -.06, .5, SHELL, BANDS, n=k.by(8, 5, 3))
                    less(k, -1)
                    mouth(k, w / 2, w - 5.4, 43.4, a - 47.4, 1.2)
    # The spine: its ribs, glass at their feet.
    with one_with(k):
        for j in range(k.by(12, 4, 0)):
            x = lerp(-50, 50, j / k.by(11, 3, 1))
            k.bar((x, 33, 68.2), (x, 37, 72.2), 1.0, 1.0, TRIM)
            k.bar((x, 52.7, 63.8), (x, 48.7, 72.1), 1.0, 1.0, SHELL if j % 3 == 0 else TRIM)
            if j < k.by(11, 3, 0):
                k.bar((x + 4.5, 28, 66.5), (x + 4.5, 32, 67.8), 6.4, .9, BANDS)
    with laid(k):
        # The slips: a ship in two of them, freight in the third; rails, lights, a bridge crane over each.
        for i, (a, b, q, y) in enumerate(((-33, -19, .8, -14), (-3.6, 9, .66, 2), (27.4, 40, .7, -22))):
            m = (a + b) / 2
            for e in (-2.4, 2.4):
                stand(k, m + e - .3, m + e + .3, -51.6, 24.6, 42, 42.5, SHELL)
            ship(k, m, y, 42.6, PI / 2, q)
            for j in range(k.by(7, 0, 0)):
                c = lerp(-48, 22, j / 6)
                for x, d in ((a + 1.4, 0), (b - 1.4, 0)):
                    stand(k, x - .3, x + .3, c - .3, c + .3, 42, 43.8, LAMP)
            y = (6, -26, 8)[i]
            for d in (-1.8, 1.8):
                lattice(k, (a - 1, y + d, 51.6 + i), (b + 1, y + d, 51.6 + i), 1.1, 2.0, 5, SHELL, .2)
            k.box(m - 2.4, m + 2.4, y - 2.6, y + 2.6, 52.4 + i, 54.6 + i, MACHINE, ROOF)
            with k.wall((a, 25), (b, 25)):
                mouth(k, (b - a) / 2, b - a - 5, 43.6, 9, 1.2)
        freight(k, (-32, -20, -50, -36), 42, r, 2, .7)
        freight(k, (-2.8, 9, -50, -34), 42, r, 2, .8)
        plant(k, (40, 51, -50, -38), 42, r, 6, .9, .7)
        plant(k, (-19, -3.6, -51, -44.6), 42, r, 6, .9, .5)
        # The spine: its long window, its castles, plant, stacks, the crane that runs on it.
        with k.wall((-51, 25), (51, 25)):
            for j in range(k.by(11, 4, 0)):
                c = lerp(5, 97, j / k.by(10, 3, 1))
                panel(k, c - 4, c + 4, 57, 61.4, .7, BANDS, ROOF)
        k.box(-46, -10, 38.4, 47, 71.8, 78, BANDS, ROOF)
        k.box(-46.8, -9.2, 37.6, 47.8, 77.8, 78.8, PLATES, ROOF)
        k.box(-40, -18, 40, 46, 78.7, 84, BANDS, ROOF)
        k.box(-40.8, -17.2, 39.2, 46.8, 83.8, 84.8, PLATES, ROOF)
        k.box(-46.9, -46, 38, 47.4, 71.9, 78, SHELL)
        plant(k, (-39, -19, 40, 46), 84.8, r, 6, 1, .5)
        plant(k, (-4, 24, 38, 48), 72, r, 8.5, 1, .9)
        freight(k, (27, 40, 38, 47), 72, r, 3, .9)
        stack(k, 45, 43, 72, 2.2, 20, 3)
        stack(k, 45.4, 36.6, 68, 1.7, 17, 2)
        k.mast(-29, 43, 84.6, .3, 9.4)
        for x, y in ((-26, -51), (3, -51), (34, -51)):
            flood(k, x, y, 42, 12)
        outside(k, (51, 51.0), (-51, 51.0), 52, 63, r, 12, False)
        round_about(k, 49.5, 14, 33, r)


def bloc12(k, p, s):
    """The exchange: two long quays and the chasm between them, halls thrown across it like the rungs of a ladder, one
    missing and a bare crane in its place; freight goes up and down in the voids."""
    r = random.Random(s * 67 + 17)
    w0, w1, e0, e1 = -50.4, -26, 25, 50.4
    rungs = ((-50, -37, 62, 0), (-30, -14.6, 71, 1), (8, 22.6, 65, 0), (30, 50, 77, 1))
    if k.far:
        ground(k, 95, 18)
        far(k, (w0, w1, w0, e1, 17, 66, STONE), (e0, e1, w0, e1, 17, 58, PLATES), (30, 48, 0, 26, 57, 75, BANDS, ROOF), (-32, 32, -8, 2, 69, 73, SHELL), (w0, -39, 32, 49, 65, 79, BANDS, ROOF), (w0, -39, -39.4, -36.6, 65, 81, SHELL), (41, 46, 32, 44, 62, 91, PLATES), (29.6, 32, -4, -1, 57, 86, SHELL), *[(w1 - 1, e0 + 1, y0, y1, 40, h - 2, PLATES if i % 2 else STONE, ROOF) for i, (y0, y1, h, _) in enumerate(rungs)])
        return
    ground(k, 95, 18)
    for x0, x1, h, m in ((w0, -38.6, 66, STONE), (-37.4, w1, 62, PLATES), (e0, 36.4, 58, STONE), (37.6, e1, 63, PLATES)):
        o = rect(x0, x1, w0, e1)
        k.loft([(o, 17), (o, h - 5), (grown(o, .5), h - 2.6), (grown(o, .5), h)], [m, SHELL, SHELL], DECK, TRIM)
    k.box(-40, -36, w0 + 2, e1 - 2, 17.1, 55, TRIM)
    k.box(35, 39, w0 + 2, e1 - 2, 17.1, 52, TRIM)
    with k.at(turn=PI / 2):
        for i, (y0, y1, h, way) in enumerate(rungs):
            q = [(y0 + 2.4, 39), (y1 - 2.4, 39), (y1, 43), (y1, h - 8), (y1 - 4, h), (y0, h - 5), (y0, 43)]
            if way:
                q = [(y0 + 2.4, 39), (y1 - 2.4, 39), (y1, 43), (y1, h - 5), (y0 + 4, h), (y0, h - 8), (y0, 43)]
            tole(k, q, -26.4, 27.4, PLATES if i % 2 else STONE, PLATES if i % 2 else STONE, ROOF)
    with one_with(k):
        for i, (y0, y1, h, way) in enumerate(rungs):
            # Glass on its long slope, ribs.
            a, b = ((y0, h - 5), (y1 - 4, h)) if not way else ((y1, h - 5), (y0 + 4, h))
            n = k.by(7, 3, 0)
            for j in range(n):
                x = lerp(-24, 23, j / max(1, n - 1))
                k.bar((x, a[0], a[1] + .1), (x, b[0], b[1] + .1), .9, 1.1, SHELL if j in (0, n - 1) else TRIM)
                if j < n - 1:
                    d = 47 / (n - 1)
                    k.bar((x + d / 2, lerp(a[0], b[0], .14), lerp(a[1], b[1], .14)), (x + d / 2, lerp(a[0], b[0], .82), lerp(a[1], b[1], .82)), d * .62, .9, BANDS if (i + j) % 4 else MACHINE)
    with laid(k):
        for i, (y0, y1, h, way) in enumerate(rungs):
            # A rung: walls of slits on the voids, hard lights under it.
            for y, e in ((y0, -1), (y1, 1)):
                with k.wall((-26, y), (25, y)) if e < 0 else k.wall((25, y), (-26, y)):
                    m = k.by(6, 2, 0)
                    for j in range(m):
                        c, t = 51 * (j + .5) / m, 51 / m
                        panel(k, c - t * .42, c + t * .42, 44.4, h - 9.4, .8, (BANDS, BANDS, PIERS)[(i + j) % 3], ROOF)
                        if k.near:
                            panel(k, c + t * .5 - .4, c + t * .5 + .4, 43.4, h - 8.6, 1.4, TRIM)
            for x in (-14, 0, 14) if k.near else ():
                k.box(x - 3, x + 3, (y0 + y1) / 2 - .6, (y0 + y1) / 2 + .6, 38.4, 38.9, ENGINE)
            lattice(k, (-26, (y0 + y1) / 2, 37.4), (25, (y0 + y1) / 2, 37.4), (y1 - y0) * .5, 2.6, 7, TRIM, .3)
        # The missing rung: rails from quay to quay, the trolley, its load half way down.
        for y in (-6.5, .5):
            lattice(k, (-32, y, 69.4), (32, y, 69.4), 2.0, 3.0, 14, SHELL, .3)
            for x in (-32, 31):
                k.bar((x, y * 1.4 - (0 if y > 0 else -.6), 58 if x > 0 else 62), (x, y, 69), 1.4, 1.4, SHELL)
        k.box(-1, 8, -8, 2, 71, 74, MACHINE, ROOF)
        for x in (0, 7):
            k.bar((x, -3, 71), (x, -3, 35), .25, .25, TRIM)
        k.box(-2.6, 9.6, -4.3, -1.7, 32, 34.8, HULL)
        # The bottom of the chasm: tracks, trains of freight, ships low in the voids, ladders of light.
        for x in (-16, -10, 8, 14):
            stand(k, x - .3, x + .3, w0 + 1, e1 - 1, 18, 18.6, SHELL)
        for j in range(k.by(7, 3, 0)):
            y = -48 + 13.6 * j
            stand(k, -14.6, -11.4, y, y + 12, 18.6, 21.8, (HULL, STONE, SHELL, HULL, TRIM, HULL, STONE)[j])
            if j % 3 != 1:
                stand(k, 9.4, 12.6, y - 3, y + 9, 18.6, 21.8, (STONE, HULL, TRIM)[j % 3])
        ship(k, 1, 14, 27, PI / 2, .55)
        ship(k, -2, -22, 26, -PI / 2, .6)
        for y in range(-48, 50, 12) if k.near else ():
            k.box(w1 - .06, w1 + .5, y, y + .5, 22, 39, LAMP)
            k.box(e0 - .5, e0 + .06, y, y + .5, 22, 39, LAMP)
        for a, b, h in (((w1, w0), (w1, e1), 60), ((e0, e1), (e0, w0), 56)):
            with k.wall(a, b):
                for j in range(k.by(8, 0, 0)):
                    c = 6.3 + 12.6 * j
                    if j % 3 == 1:
                        mouth(k, c, 7, 26, 7, 2.2)
                    else:
                        panel(k, c - 4.6, c + 4.6, 25, 36, 1.2, BANDS if j % 2 else PIERS, ROOF)
        # The west quay: freight in rows, a gantry that runs over them; the east: tanks, offices, plant.
        freight(k, (w0 + .4, -39, -49.6, 28), 66, r, 3, .8)
        with k.at(turn=PI / 2):
            portal(k, -38, 38.6, 50.0, 66, 12, r, False)
            portal(k, 12, 38.6, 50.0, 66, 12, r)
        plant(k, (-36.8, -27, 24, 50), 62, r, 8, .9)
        stand(k, w0 + 1, -39.6, 32, 49, 66, 74, BANDS, ROOF)
        stand(k, w0 + .4, -39, 31.4, 49.6, 74, 75, PLATES, ROOF)
        plant(k, (w0 + 2, -40, 33, 48), 75, r, 8, 1, .6)
        plant(k, (-36.8, -27, -50, -12), 62, r, 7, .7, .5)
        stand(k, 38.6, 49.6, 0, 26, 63, 71, BANDS, ROOF)
        stand(k, 38, 50.2, -.6, 26.6, 71, 72, PLATES, ROOF)
        stand(k, 40, 48, 6, 20, 72, 77, BANDS, ROOF)
        stand(k, 39.4, 48.6, 5.4, 20.6, 77, 77.8, SHELL, ROOF)
        for j in range(4):
            tank(k, 43.8, -44 + 11.2 * j, 63, 4.6, 9 + j % 2 * 2, 0 if j % 2 else 2, (STONE, HULL, STONE, SHELL)[j], j)
        mains(k, [(38.6, -46, 64), (38.6, -4, 64)], .6, SHELL)
        plant(k, (26, 36, -50, -10), 58, r, 7.4, .9, .8)
        plant(k, (26, 36, 6, 50), 58, r, 7.4, .9, .8)
        stack(k, 43, 34, 63, 2.2, 31, 3)
        stack(k, 43.4, 42, 63, 1.7, 23, 2)
        derrick(k, 30.8, -2.6, 58, 26, 23, 2.6, r, SHELL)
        for x, y, z in () if not k.near else ((w0 + 1, w0 + 1, 66), (e1 - 1, w0 + 1, 63), (e1 - 1, e1 - 1, 63)):
            flood(k, x, y, z, 10)
        # The walls on the streets.
        for x0, x1, h in ((w0, -38.6, 66), (-37.4, w1, 62), (e0, 36.4, 58), (37.6, e1, 63)):
            outside(k, (x0, w0), (x1, w0), 19, h - 5.4, r, 11)
            outside(k, (x1, e1), (x0, e1), 19, h - 5.4, r, 11)
        outside(k, (e1, w0), (e1, e1), 19, 57, r)
        outside(k, (w0, e1), (w0, w0), 19, 60, r)
