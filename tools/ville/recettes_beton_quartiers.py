"""What gives the quarters of béton each a face of its own: the port, the refinery, the old town, gardens; the watch,
the power house, stacks, bells, the hill of homes; the seat of power, the games. All sit down: battered walls, the
widest at the foot. The words are those of the other files of the style, and these. SHELL, that no other recipe of
béton uses, is what grows: lawns, crowns of trees."""
import math
import random
from mathutils import Matrix
from kit import (BANDS, curve as curve_, DECK, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, grown, lerp, oval, rect, ring, soft, square)
from grammaire import SINK, parapet
from recettes_beton import bed, cannon, cannons, cells, laid, plant, radial, rim, roofs, section, sides, thrown, tie, wedge
from recettes_beton_blocs import cone, flight, lamps, lift, tank
from recettes_beton_tours import blade, foot, lattice, ledges, lit, on, pipes, scaled, scaled_to, skirt, tier
from recettes_beton_tours import rooms as few_rooms


# ---- Words ----

def sit(k, tall, z, s, floor=DECK, top=50.8, count=5, storey=12.0, edge=1.2, wall=BANDS):
    """How a low block sits down: walls that come up battered out of the abyss, buttresses against them, a storey of
    deep cells under its deck, z."""
    low, a, b = -0.35 * tall, square(0, 0, 106.4), square(0, 0, 2 * top)
    with k.heap("body"):
        k.loft([(a, low), (a, 0), (b, z)], [UNDER, wall], floor, TRIM)
    if k.far:
        return
    f = lambda h: scaled_to(a, b, h / z)
    for n in range(4):
        if k.near:
            lattice(k, on(f(z - storey), f(z - 0.8), z - storey, z - 0.8, n), 9, 5.4, 1.9, 1.6, 4, s + n, 0, 3.0)
            few_rooms(k, on(f(5), f(z - storey - 2), 5, z - storey - 2, n), 3, s + 5 * n, (8.0, 5.0), 1.0)
        m = k.by(count, 3, 0)
        for i in range(m):
            x = lerp(-41, 41, i / (m - 1)) + (2.6 if (i + n) % 2 else -1.8)
            with k.at(turn=(n - 1) * PI / 2):
                blade(k, [(47, low + 0.3), (54.8, low + 0.3), (54.8, 4), (53.4, z - storey), (top + 1.2, z - 3), (47, z - 3)], 2.2 if (i + n) % 2 else 3.6, 0, (0, x))
        if k.near:
            # A gallery between them, lit under its edge.
            with laid(k), k.at(turn=n * PI / 2):
                h, x = (8, 13, 6, 11)[(n + s) % 4], -38 + 9 * ((n * 3 + s) % 4)
                k.box(x, x + 40, -54.2, -51, h, h + 0.8, STONE, DECK)
                k.box(x, x + 40, -54.2, -53.9, h + 0.7, h + 1.8, STONE)
                k.box(x + 1, x + 39, -53.6, -53.2, h - 0.25, h + 0.1, LAMP)
    if edge:
        rim(k, (-top, top, -top, top), z, edge, 0.8)


def enough(k, most):
    """Leaves out the least of what was laid on, but never a lamp nor what holds it, past so many triangles: what is left of the budget goes to the
    shade on the walls, or they are black."""
    if not k.near:
        return
    size = lambda q: sorted(q.hi[i] - q.lo[i] for i in range(3))
    kept, held = [], {id(q) for q in k.laid if q.f[0][1] == LAMP}
    now = [q for q in k.laid if id(q) in held]
    for best in (lambda o: size(o)[2] * size(o)[1], lambda o: o.lo[2]):
        # (First the least thing it touches, then what goes down the furthest from that.)
        now = [min(on_, key=best) for q in now for on_ in [[o for o in k.laid if id(o) not in held and q.meets(o, 0.12)]] if on_]
        held |= {id(q) for q in now}
    for q in sorted(k.laid, key=lambda q: (id(q) not in held, -size(q)[2] * size(q)[1])):
        most -= sum(len(c) - 2 for c, *_ in q.f)
        if most >= 0:
            kept.append(q)
    k.laid = kept


def drum(k, x, y, a, b, z0, z1, n=6, wall=PIERS, top=ROOF):
    """From afar: something round, wider at its foot."""
    with laid(k):
        k.loft([(ring(x, y, a, n, 0.3), z0 - 1), (ring(x, y, b, n, 0.3), z1)], wall, top, STONE)


def lump(k, x, y, z0, z1, r, n, rnd, mat=SHELL):
    """A lump of leaves."""
    j = [[rnd.uniform(0.82, 1.16) for _ in range(n)] for _ in range(2)]
    a, h = rnd.uniform(0, TAU), z1 - z0
    o = lambda f, e, t: [(x + r * f * j[e][i] * math.cos(a + t + TAU * i / n), y + r * f * j[e][i] * math.sin(a + t + TAU * i / n)) for i in range(n)]
    k.loft([([(x, y)], z0), (o(0.92, 0, 0), z0 + h * 0.34), (o(0.74, 1, 0.35), z0 + h * 0.74), ([(x, y)], z1)], mat, flags=(1,))


def tree(k, x, y, z, r, rnd, tall=1.0):
    """A tree, its crown r wide: a trunk that leans a little, two or three lumps."""
    if k.far:
        return
    h = r * rnd.uniform(1.0, 1.4) * tall
    if not k.near:
        return lump(k, x, y, z + h * 0.45, z + h + r * 1.35, r * 1.08, 4, rnd)
    u, v, t = rnd.uniform(-0.2, 0.2) * r, rnd.uniform(-0.2, 0.2) * r, 0.09 * r + 0.08
    k.loft([(ring(x, y, t * 1.4, 3), z - 0.6), (ring(x + u, y + v, t * 0.75, 3), z + h + r * 0.3)], TRIM)
    lump(k, x + u, y + v, z + h * 0.72, z + h + r * 1.3, r * 0.88, 6, rnd)
    a = rnd.uniform(0, TAU)
    for i in range(rnd.choice((1, 2, 2))):
        q = r * rnd.uniform(0.5, 0.66)
        b = a + i * rnd.uniform(1.8, 2.6)
        lump(k, x + u + 0.62 * r * math.cos(b), y + v + 0.62 * r * math.sin(b), z + h * rnd.uniform(0.6, 0.85), z + h + r * rnd.uniform(0.5, 0.9), q, 5, rnd)


def wood(k, spots, z, rnd):
    """Trees at (x, y, r); z: a height, or a function of the place."""
    with laid(k):
        for x, y, r in spots:
            tree(k, x, y, z(x, y) if callable(z) else z, r, rnd)


def land(k, f, half, n, low, mat, edge=UNDER):
    """Ground that rises and falls: its height a function of the place, over a square of half-side `half`."""
    m = n + 1
    at = [lerp(-half, half, i / n) for i in range(m)]
    v = [(x, y, f(x, y)) for y in at for x in at] + [(x, y, low) for x, y in rect(-half, half, -half, half)]
    b = m * m
    q = []
    for j in range(n):
        for i in range(n):
            c = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
            for t in ((c[0], c[1], c[2]), (c[0], c[2], c[3])) if (i + j) % 2 else ((c[0], c[1], c[3]), (c[1], c[2], c[3])):
                q.append((t, mat, 1, [(v[p][0], v[p][1]) for p in t]))
    q.append(((b, b + 3, b + 2, b + 1), TRIM, 0, None))
    q.append((tuple([b, b + 1] + [i for i in reversed(range(m))]), edge, 0, None))
    q.append((tuple([b + 1, b + 2] + [j * m + n for j in reversed(range(m))]), edge, 0, None))
    q.append((tuple([b + 2, b + 3] + [n * m + i for i in range(m)]), edge, 0, None))
    q.append((tuple([b + 3, b] + [j * m for j in range(m)]), edge, 0, None))
    k.put(v, q)


def way(k, p, w, f, mat=DECK, up=0.22, deep=0.9):
    """A path w wide along points of the ground f."""
    n, v, q = len(p), [], []
    for i, (x, y) in enumerate(p):
        a, b = p[max(i - 1, 0)], p[min(i + 1, n - 1)]
        l = math.dist(a, b)
        d = ((a[1] - b[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2)
        h = max(f(x + g * d[0], y + g * d[1]) for g in (-1, 0, 1)) + up
        v += [(x - d[0], y - d[1], h), (x + d[0], y + d[1], h), (x + d[0], y + d[1], h - deep), (x - d[0], y - d[1], h - deep)]
    for i in range(n - 1):
        a, b = 4 * i, 4 * i + 4
        q += [((a, b, b + 1, a + 1), mat, 0, None), ((a + 1, b + 1, b + 2, a + 2), STONE, 0, None), ((a + 3, b + 3, b, a), STONE, 0, None), ((a + 2, b + 2, b + 3, a + 3), STONE, 0, None)]
    q += [((0, 1, 2, 3), STONE, 0, None), ((4 * n - 1, 4 * n - 2, 4 * n - 3, 4 * n - 4), STONE, 0, None)]
    k.put(v, q)


def light_mast(k, x, y, z, h, turn=0.0, heads=2):
    """A mast with floods: a blade that thins, its lamps on a bar."""
    if k.far:
        return
    with laid(k), k.at(x, y, 0, turn):
        k.loft([(square(0, 0, 0.10 * h ** 0.75, 0.16 * h ** 0.75), z - SINK), (square(0, 0, 0.45, 0.6), z + h)], STONE)
        if k.near:
            for i in range(heads):
                e = z + h - 0.9 - 1.5 * i
                k.box(-2.0 + 0.3 * i, 2.0 - 0.3 * i, -0.5, -0.2, e, e + 0.9, TRIM)
                k.box(-1.8 + 0.3 * i, 1.8 - 0.3 * i, -0.65, -0.48, e + 0.15, e + 0.75, LAMP)


def ball(k, x, y, r, z, mat=STONE, belt=TRIM):
    """A round vessel on legs that lean out, z under it; a belt, a stair of a kind over its back."""
    c, n = z + r * 1.32, k.by(18, 8, 4)
    if k.far:
        with laid(k):
            return k.loft([(ring(x, y, r * 0.8, n), z - 1), (ring(x, y, r, n), c), (ring(x, y, r * 0.5, n), c + r * 0.9)], mat, flags=(0,))
    m = k.by(7, 4, 3)
    prof = [(r * math.sin(PI * i / m), c - r * math.cos(PI * i / m)) for i in range(m + 1)]
    prof[0], prof[-1] = (0, prof[0][1]), (0, prof[-1][1])
    with laid(k):
        k.lathe(prof, n, mat, (x, y))
        if not k.near:
            return k.lathe([(0, z - 0.4), (r * 1.0, z - 0.4), (r * 0.8, c - r * 0.3), (0, c - r * 0.3)], 5, PIERS, (x, y), flags=(0,))
        k.hoop([(r - 0.4, c - 0.5), (r + 0.55, c - 0.5), (r + 0.55, c + 0.4), (r - 0.4, c + 0.4)], n, belt, (x, y))
        k.lathe([(0, z - 0.4), (r * 1.25, z - 0.4), (r * 1.2, z + 0.5), (0, z + 0.5)], 12, STONE, (x, y), flags=(0,))
        with k.at(x, y):
            for i in range(8):
                a = TAU * (i + 0.5) / 8
                k.bar((r * 1.12 * math.cos(a), r * 1.12 * math.sin(a), z), (r * 0.96 * math.cos(a), r * 0.96 * math.sin(a), c), 0.8, 0.8, STONE)
            for i in range(9):
                # Steps over it.
                a, b = PI * (0.42 + 0.06 * i), PI * (0.42 + 0.06 * (i + 1))
                k.bar((0.4, -(r + 0.5) * math.sin(a), c - (r + 0.5) * math.cos(a)), (0.4, -(r + 0.5) * math.sin(b), c - (r + 0.5) * math.cos(b)), 1.0, 0.25, TRIM)
            k.box(-1.6, 1.6, -1.6, 1.6, c + r - 0.3, c + r + 0.5, TRIM)
            k.box(-0.6, 0.6, -0.6, 0.6, c + r + 0.4, c + r + 1.7, MACHINE)


def vat(k, x, y, r, z, h, wall=PIERS, ribs=0, steps=True, head=ROOF, seed=0):
    """A closed tank, a little wider at its foot, hooped, a flat cone on it; a stair winds up its side."""
    n = k.by(22 if r > 8 else 12, 9 if r > 8 else 6, 6)
    a, b = r * 1.05 + 0.3, r
    if k.far:
        return drum(k, x, y, a, b, z, z + h, 7 if r > 12 else 5, wall, head) if r > 9 else None
    with laid(k):
        if not k.near:
            return k.lathe([(0, z - 0.4), (a, z - 0.4), (b, z + h), (0, z + h + r * 0.16)], n, [STONE, wall, head], (x, y), flags=(0, 1, 0))
        k.lathe([(0, z - 0.4), (a, z - 0.4), (b, z + h - 0.6), (b + 0.5, z + h - 0.5), (b + 0.5, z + h + 0.3), (r * 0.2, z + h + r * 0.16), (0, z + h + r * 0.16)], n, [STONE, wall, STONE, STONE, head, TRIM], (x, y), flags=(0, 1, 0, 1, 0, 0))
        for i in range(1, max(2, round(h / 6))):
            t = i / max(2, round(h / 6))
            q, e = lerp(a, b, t), z + h * t
            k.hoop([(q - 0.4, e - 0.4), (q + 0.4, e - 0.4), (q + 0.4, e + 0.3), (q - 0.4, e + 0.3)], n, TRIM if i % 2 else STONE, (x, y))
        with k.at(x, y):
            for i in range(ribs):
                radial(k, [(b - 0.6, z - 0.3), (a + 2.0, z - 0.3), (a + 2.0, z + 1.0), (b + 0.6, z + h + 0.2), (b - 0.6, z + h + 0.2)], TAU * (i + 0.5) / ribs, 0.9)
            m = max(5, int(h / 1.15)) if steps else 0
            for i in range(m):
                t = seed * 1.7 + i * 2.1 / r
                q = lerp(a, b, i / m) + (2.0 if ribs else 0)
                with k.at(turn=t):
                    k.box(q - 0.4, q + 1.3, -0.95, 0.95, z + (i + 0.4) * h / m, z + (i + 0.4) * h / m + 0.35, TRIM)
            for i in range(3 if r > 5 else 1):
                with k.at(turn=seed + 2.1 * i):
                    q = r * 0.62
                    k.box(q - 0.5, q + 0.5, -0.5, 0.5, z + h + 0.1, z + h + 1.5 + 0.5 * i, MACHINE)


def rack(k, a, b, z, w, levels, s, every=9.0, r=0.42, n=5):
    """A road of pipes: portals of concrete, on each of their beams pipes side by side."""
    if k.far:
        return
    l = math.dist(a, b)
    rnd = random.Random(s)
    with laid(k), k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        if not k.near:
            for h in levels:
                k.box(0, l, -w / 2, w / 2, z + h - 0.6, z + h + 0.6, TRIM)
            return
        m = max(1, round(l / every))
        for i in range(m + 1):
            x = lerp(0.8, l - 0.8, i / m)
            for g in (-1, 1):
                k.loft([(square(x, g * (w / 2 + 0.7), 1.0, 1.3), z - SINK), (square(x, g * (w / 2 + 0.3), 0.7, 0.8), z + levels[-1] + 0.5)], STONE)
            for h in levels:
                k.box(x - 0.45, x + 0.45, -w / 2 - 0.6, w / 2 + 0.6, z + h - 0.9, z + h - 0.05, STONE)
        for j, h in enumerate(levels):
            for i in range(n):
                y, q = w * ((i + 0.5) / n - 0.5) * 0.94, r * rnd.choice((0.7, 1.0, 1.3))
                x0, x1 = (0, l) if rnd.random() < 0.7 else (l * rnd.uniform(0, 0.3), l * rnd.uniform(0.7, 1))
                k.pipe([(x0, y, z + h + q), (x1, y, z + h + q)], q, 5, (TRIM, MACHINE, TRIM, STONE)[(i + j) % 4])


def crates(k, p, z, size, high, s, gap=(0.9, 0.5), along=True, holes=0.12):
    """Freight in stacks over a plot: boxes of one size (long, wide, high), in lanes, no two stacks alike."""
    if k.far:
        return
    r = random.Random(s)
    l, w, h = size
    dx, dy = (l + gap[0], w + gap[1]) if along else (w + gap[1], l + gap[0])
    nx, ny = max(1, int((p[1] - p[0] + 0.3) / dx)), max(1, int((p[3] - p[2] + 0.3) / dy))
    mats = (HULL, PLATES, TRIM, PIERS, HULL, MACHINE, STONE, TRIM)
    t = r.uniform(0, 6)
    with laid(k):
        for i in range(nx):
            for j in range(ny):
                x, y = p[0] + dx * i, p[2] + dy * j
                m = round(high * (0.62 + 0.42 * math.sin(i * 1.7 + j * 0.8 + t)) + r.uniform(-0.6, 0.4))
                if m < 1 or r.random() < holes:
                    continue
                a, b = (l, w) if along else (w, l)
                if not k.near:
                    if (i * ny + j) % 2 == 0 or ny < 3:
                        k.box(x, x + a, y, y + b + (dy if ny > 2 and along else 0), z - 0.2, z + h * m, r.choice(mats))
                    continue
                for q in range(m):
                    u, v = r.uniform(-0.16, 0.16), r.uniform(-0.1, 0.1)
                    k.box(x + u, x + a + u, y + v, y + b + v, z + (h + 0.05) * q - (0.1 if q == 0 else 0), z + (h + 0.05) * q + h, r.choice(mats))


def tug(k, x, y, z, turn, load=0):
    """A small tractor, what it pulls."""
    if not k.near:
        return
    with laid(k), k.at(x, y, z, turn):
        k.box(-1.6, 1.6, -0.9, 0.9, 0.1, 1.1, HULL)
        k.box(-0.4, 0.9, -0.8, 0.8, 1.0, 2.1, BANDS, HULL)
        for i in range(load):
            a = -5.6 - 4.0 * i
            k.box(a, a + 3.5, -1.1, 1.1, 0.2, 0.7, MACHINE)
            k.box(a + 0.2, a + 3.3, -0.95, 0.95, 0.65, 1.6 + 0.5 * (i % 2), (TRIM, PLATES, STONE)[i % 3])


def craft(k, x, y, z, turn, l, w, h, s=0):
    """A working ship at rest on its legs: a flat deep hull with a planed nose, holds along its back, two square engines."""
    if k.far:
        with laid(k), k.at(x, y, z, turn):
            return k.box(-l * 0.5, l * 0.46, -w * 0.42, w * 0.42, 0, h * 1.12, HULL)
    with laid(k), k.at(x, y, z, turn):
        b = h * 0.24
        o = [(-0.5 * l, b + 0.16 * h), (-0.44 * l, b), (0.30 * l, b), (0.5 * l, b + 0.30 * h), (0.5 * l, b + 0.42 * h), (0.36 * l, b + 0.62 * h), (-0.46 * l, b + 0.62 * h), (-0.5 * l, b + 0.5 * h)]
        wedge(k, o, w * 0.66, HULL, 0.80)
        for g in (-1, 1):
            # Its engines, along its sides.
            k.box(-0.47 * l, -0.04 * l, *sorted((g * w * 0.28, g * w * 0.5)), b + 0.08 * h, b + 0.5 * h, TRIM if s % 2 else HULL, HULL)
            if k.near:
                k.box(-0.50 * l, -0.465 * l, *sorted((g * w * 0.305, g * w * 0.475)), b + 0.14 * h, b + 0.44 * h, MACHINE)
                k.box(-0.07 * l, 0.0, *sorted((g * w * 0.30, g * w * 0.48)), b + 0.12 * h, b + 0.46 * h, MACHINE)
                k.box(-0.40 * l, -0.14 * l, *sorted((g * w * 0.49, g * w * 0.52)), b + 0.2 * h, b + 0.36 * h, TRIM)
        if not k.near:
            return k.box(-0.42 * l, 0.40 * l, -w * 0.18, w * 0.18, b + 0.5 * h, b + 0.84 * h, HULL)
        for i in range(4):
            a = -0.42 * l + 0.17 * l * i
            k.box(a, a + 0.145 * l, -w * 0.21, w * 0.21, b + 0.6 * h, b + (0.72, 0.8, 0.72, 0.76)[i] * h, (PLATES, HULL, MACHINE, HULL)[i], HULL)
        k.loft([(rect(0.27 * l, 0.44 * l, -w * 0.2, w * 0.2), b + 0.45 * h), (rect(0.28 * l, 0.37 * l, -w * 0.16, w * 0.16), b + 0.86 * h)], BANDS, HULL)
        for a in (-0.36, 0.24):
            for g in (-1, 1):
                k.box(a * l - 0.4, a * l + 0.4, g * w * 0.24 - 0.35, g * w * 0.24 + 0.35, 0.1, b + 0.2 * h, TRIM)
                k.box(a * l - 0.9, a * l + 0.9, g * w * 0.24 - 0.8, g * w * 0.24 + 0.8, -0.1, 0.25, MACHINE)
        k.bar((-0.40 * l, 0, b + 0.3), (-0.60 * l, 0, 0.1), w * 0.24, 0.3, MACHINE)
        for g in (-1, 1):
            k.box(0.46 * l, 0.51 * l, g * w * 0.16 - 0.4, g * w * 0.16 + 0.4, b + 0.33 * h, b + 0.39 * h, LAMP)


# ---- The port ----

def landing(k, x, y, r, z0, z, n, turn=0.0, ribs=12, doors=(), arms=6):
    """A deck to land on: a drum that leans in from its foot, ribs against it; rings on its floor, lights round it."""
    n_ = k.by(n, max(8, n // 2) if n > 8 else n, 8 if r > 22 else 6)
    a, b = r + 3.4, r + 0.7
    if k.far:
        with laid(k):
            o = lambda q: ring(x, y, q, n_, turn)
            k.loft([(o(a), z0 - 1), (o(b), z)] + ([(o(r * 0.80), z), (o(r * 0.66), z)] if r > 16 else []), PIERS, DECK, STONE)
            q = k.heaps[k.into][-1]
            q.f = [(c, TRIM if 2 * n_ <= i < 3 * n_ else m, g, uv) for i, (c, m, g, uv) in enumerate(q.f)]
            return
    with k.heap("add"):
        floor = [(b, z), (r * 0.90, z), (r * 0.84, z), (r * 0.79, z), (r * 0.48, z), (r * 0.42, z), (r * 0.10, z), (0, z)] if k.near else [(b, z), (r * 0.88, z), (r * 0.78, z), (0, z)]
        k.lathe([(0, z0 - 0.5), (a, z0 - 0.5), (r - 0.3, z - 2.2), (b, z - 1.5)] + floor, n_, [STONE, PIERS, STONE, STONE] + ([STONE, DECK, TRIM, DECK, TRIM, DECK, TRIM] if k.near else [STONE, TRIM, DECK]), (x, y), turn=turn, flags=(0, 1 if n > 8 else 0, 0, 1 if n > 8 else 0, 0))
    if not k.near:
        return
    with laid(k), k.at(x, y, 0, turn):
        for i in range(ribs):
            radial(k, [(r - 1.6, z0 - 0.3), (r + 4.4, z0 - 0.3), (r + 4.4, z0 + 1.6), (r + 0.5, z - 1.4), (r - 1.6, z - 1.4)], TAU * (i + 0.5) / ribs, 1.0 if i % 3 else 1.9)
        for i in range(max(10, round(r * 0.85))):
            t = TAU * i / max(10, round(r * 0.85))
            with k.at(turn=t):
                k.box(r - 0.1, r + 0.5, -0.3, 0.3, z - 0.1, z + 0.32, LAMP)
        for i in range(arms):
            # Marks: strokes between the rings.
            with k.at(turn=TAU * (i + 0.5) / arms):
                k.box(r * 0.52, r * 0.74, -0.45, 0.45, z - 0.2, z + 0.07, TRIM if i % 2 else STONE)
        for t, w in doors:
            # What opens under it: a gate, its light.
            with k.at(turn=t):
                h = min(z - z0 - 3.4, 7.0)
                k.box(r - 3, r + 3.9, -w / 2 - 0.9, w / 2 + 0.9, z0 - SINK, z0 + h + 1.4, STONE, DECK)
                k.box(r + 3.8, r + 4.05, -w / 2, w / 2, z0 + 0.1, z0 + h, MACHINE)
                k.box(r + 4.0, r + 4.5, -w / 2, w / 2, z0 + h + 0.15, z0 + h + 0.5, LAMP)


def port1(k, p, s):
    """Four landing decks of unequal size and height on battered drums, rings on their floors; two ships at rest;
    between them pits where they are served, a lift, fuel, freight."""
    z = 31.0
    sit(k, 70, z, s)
    decks = ((-19.5, -19.5, 26.6, 42.0, 28, 0.0, 16, ((0.9, 9), (2.2, 7)), 8), (27.0, 21.5, 19.6, 47.0, 8, PI / 8, 8, ((PI, 9), (-PI / 2, 9)), 4), (-31.0, 31.0, 14.4, 37.5, 20, 0.0, 10, ((-0.5, 6),), 6), (33.5, -31.5, 12.8, 40.0, 6, 0.3, 6, ((2.6, 5),), 3))
    if not k.far:
        with k.heap("cut"):
            k.box(-11.4, 2.2, 13.5, 47.5, z - 8.5, z + 9, BANDS, DECK)
            k.box(19, 48, -13.6, -5.0, z - 5.5, z + 9, BANDS, DECK)
    for x, y, r, h, n, turn, ribs, doors, arms in decks:
        landing(k, x, y, r, z, h, n, turn, ribs, doors, arms)
    craft(k, -20.5, -18, 42.0, 0.62, 33, 17, 8.6, s)
    craft(k, -31, 31, 37.5, -1.9, 17, 9.4, 5.0, s + 1)
    if k.far:
        with laid(k):
            return k.box(5.4, 13.2, -15, -7, z - 1, 60, PIERS, ROOF)
    lift(k, 9.5, -11, 7.4, 8.4, z - 4, 61, 0.35)
    if not k.near:
        k.box(2, 50, -50, -46, z - SINK, z + 4, PLATES, ROOF)
        return k.box(-50, -46, 6, 14, z - SINK, z + 4, PLATES, ROOF)
    # Gangways from the lift to the decks.
    tie(k, (6.8, -11.8), (4.0, -13.0), 42.4, 3.4, 3.4)
    tie(k, (12, -8), (19.5, 5.6), 42.6, 3.4, 3.4)
    tie(k, (13, -13), (23.5, -25), 39.8, 3.0, 3.4)
    tie(k, (-16.8, 28), (9.0, 26.5), 36.6, 3.2, 3.4)
    # The pits: pipes along them, tanks, a stair, light.
    for q, low in (((-11.4, 2.2, 13.5, 47.5), z - 8.5), ((19, 48, -13.6, -5.0), z - 5.5)):
        with laid(k):
            for a, b in sides(q):
                l = math.dist(a, b)
                with k.wall(b, a):
                    m = max(1, round(l / 6))
                    for i in range(m + 1):
                        x = min(max(l * i / m, 0.5), l - 0.5)
                        k.box(x - 0.4, x + 0.4, low - 0.2, z + 0.5, -0.4, 0.8, STONE)
                    k.box(0.9, l - 0.9, z - 1.6, z - 1.25, 0.0, 0.35, LAMP)
        rim(k, (q[0] - 0.5, q[1] + 0.5, q[2] - 0.5, q[3] + 0.5), z, 1.0, 0.45)
    flight(k, -8.6, 15, z - 8.5, z, 3.2, 0, 1.2)
    for i in range(3):
        vat(k, -4.6, 29 + 6.6 * i, 2.7, z - 8.5, 6.4 + 1.6 * (i % 2), MACHINE, 0, False, TRIM, i)
        vat(k, 27.5 + 7 * i, -9.4, 2.1, z - 5.5, 6.2, TRIM, 0, False, TRIM, i)
    with laid(k):
        for i in range(3):
            k.pipe([(0.8 - 1.1 * i, 15, z - 7.6), (0.8 - 1.1 * i, 45.5, z - 7.6), (0.8 - 1.1 * i, 45.5, z + 1.2), (0.8 - 1.1 * i, 49, z + 1.2)], 0.38, 6, TRIM)
    crates(k, (-10.6, -7.4, 38, 47), z - 8.5, (2.4, 2.4, 2.2), 2, s + 4)
    # Out of each pit, what is served to the decks: hoses in troughs, along the ground and up the drums.
    with laid(k):
        for a, b, h in (((-11.6, 20.5), (-22, 20.5), 5.0), ((2.4, 30), (6.4, 30), 9.0), ((36, -13.8), (36, -16.4), 5.0), ((19, -9.6), (12.6, -9.6), 3.0), ((-4, 13.3), (-4, 7.4), 8.0)):
            for i in range(3):
                d = 0.9 * i
                u, v = (0, d) if abs(a[0] - b[0]) > abs(a[1] - b[1]) else (d, 0)
                k.pipe([(a[0] + u, a[1] + v, z + 0.35), (b[0] + u, b[1] + v, z + 0.35), (b[0] + u, b[1] + v, z + h)], 0.3, 5, (TRIM, MACHINE, TRIM)[i])
        # Lanes on the ground, bollards along them.
        for x0, x1, y0, y1 in ((6, 18, -39.6, -39.2), (12.4, 12.8, -33, -20), (4.2, 4.6, 6, 48), (-44, -14, 48.4, 48.8), (17, 49, -17.4, -17.0)):
            k.box(x0, x1, y0, y1, z - SINK, z + 0.07, STONE)
            m = max(2, int(max(x1 - x0, y1 - y0) / 4))
            for i in range(m + 1):
                x, y = lerp(x0, x1, i / m), lerp(y0, y1, i / m)
                k.box(x - 0.25, x + 0.25, y - 0.25, y + 0.25, z - 0.1, z + 0.9, TRIM)
        for x, y, r, h in ((-19.5, -19.5, 26.6, 42.0), (27, 21.5, 19.6, 47.0)):
            # A stair winds up the drum.
            for i in range(14):
                with k.at(x, y, 0, 3.35 + 2.2 * i / r + (r < 20) * 1.6):
                    e = lerp(r + 3.2, r + 0.8, i / 14)
                    k.box(e - 1.5, e + 1.3, -1.15, 1.15, lerp(z, h, (i + 0.5) / 14), lerp(z, h, (i + 0.5) / 14) + 0.5, STONE)
    # Fuel posts on the decks: a drum, a box, a hose laid out.
    with laid(k):
        for x, y, r, h, t in ((-19.5, -19.5, 26.6, 42.0, 2.45), (-19.5, -19.5, 26.6, 42.0, -2.0), (-19.5, -19.5, 26.6, 42.0, -0.9), (-31, 31, 14.4, 37.5, 1.9), (33.5, -31.5, 11.6, 40.0, -0.8)):
            with k.at(x, y, h, t):
                k.box(r - 2.6, r - 0.7, -1.7, 1.7, -0.2, 0.5, STONE)
                k.lathe([(0, 0.3), (0.7, 0.3), (0.7, 2.3), (0, 2.7)], 8, TRIM, (r - 1.6, 0.8), flags=(0, 1, 0))
                k.box(r - 2.1, r - 1.1, -1.2, -0.2, 0.3, 2.0, MACHINE)
                k.pipe([(r - 2.1, -0.7, 0.35), (r * 0.80, -2.2, 0.2), (r * 0.66, -1.0, 0.2), (r * 0.58, 1.6, 0.2)], 0.16, 4, TRIM)
    # On the ground: houses for the crews, freight, lights, screens against the blast.
    for q, h, n in (((3, 21, -50.2, -41.5), 8.0, 1), ((-50.2, -41, 8.4, 14.6), 6.4, 2), ((4.6, 12.0, 43.5, 50.2), 10.4, 3), ((40.5, 50.2, 44.2, 50.2), 6.0, 4)):
        house(k, q, z, h, s + n)
    crates(k, (22.0, 34, -50, -46.4), z, (6.0, 2.4, 2.5), 2.4, s + 5, along=True)
    crates(k, (-50, -46.6, 46.5, 50.2), z, (3.0, 2.4, 2.4), 2, s + 6)
    crates(k, (11, 18.4, -36.5, -22), z, (6.0, 2.4, 2.5), 2.6, s + 7)
    for x, y, t, n in ((6, -31, 1.9, 2), (-46.8, 17.6, 0.2, 0), (12, 45, 0.4, 0), (46, -20, 1.5, 1), (-14.5, 47, 0.1, 2), (45, 5.0, 1.2, 0)):
        tug(k, x, y, z, t, n)
    with laid(k):
        for a, b, h in (((-50, 10.6), (-38, 15.6), 0), ((13.2, -40), (20.4, -39), 0), ((46, -18), (50, -8), 0)):
            with k.wall(a, b):
                k.plate([(0, z - 0.3), (math.dist(a, b), z - 0.3), (math.dist(a, b), z + 2.6), (0, z + 3.4)], -0.5, 0.4, STONE, STONE)
    for x, y, h, t in ((-49.4, -49.4, 10, 2.4), (49.4, -49.4, 9, -2.4), (49.4, 49.4, 11, -0.8), (-49.4, 49.4, 10, 0.8), (3.5, 8, 16, 0.0), (18.5, -17, 15, 2.6)):
        light_mast(k, x, y, z, h, t, 3)
    lamps(k, (-13.4, 14), (-13.4, 47), z, 8)
    plant(k, 47, -44.5, z, 2.4, 1)


def house(k, q, z, h, s, wall=BANDS, two=True):
    """A small house of concrete: a battered box, its lid, uprights, sometimes a floor more set back on it."""
    if k.far:
        return
    a, b = rect(*q), grown(rect(*q), -0.35)
    with laid(k):
        k.loft([(a, z - SINK), (scaled_to(a, b, 0.55), z + h * 0.5), (b, z + h - 0.7)], wall, ROOF)
        k.box(q[0] - 0.05, q[1] + 0.05, q[2] - 0.05, q[3] + 0.05, z + h - 0.9, z + h, STONE, ROOF)
        if not k.near:
            return
        w, d = q[1] - q[0], q[3] - q[2]
        for u, v in sides(q):
            l = math.dist(u, v)
            with k.wall(u, v):
                m = max(1, round(l / 4.6))
                for i in range(m + 1):
                    x = min(max(l * i / m, 0.35), l - 0.35)
                    k.box(x - 0.3, x + 0.3, z - 0.2, z + h - 0.5, -0.7, 0.18, STONE)
        if two and min(w, d) > 5:
            e = (q[0] + w * 0.12, q[0] + w * 0.6, q[2] + d * 0.16, q[3] - d * 0.16)
            k.box(*e, z + h - 0.3, z + h + 3.0, wall, ROOF)
            k.box(e[0] - 0.4, e[1] + 0.4, e[2] - 0.4, e[3] + 0.4, z + h + 2.7, z + h + 3.3, STONE, ROOF)
        k.box(q[0] + w * 0.7, q[0] + w * 0.9, q[2] + d * 0.3, q[2] + d * 0.62, z + h - 0.2, z + h + 1.5, MACHINE)


def crane(k, x, y0, y1, z, h, s=0, trolley=0.4, wide=9.0):
    """A crane astride a yard along y: four legs that lean in, two beams, its cab and hook."""
    if k.far:
        return
    with laid(k):
        for g, y in ((-1, y0), (1, y1)):
            for d in (-1, 1):
                k.bar((x + d * wide / 2, y, z - SINK), (x + d * wide * 0.24, y - g * 1.0, z + h), k.by(1.2, 1.8, 1), k.by(1.4, 1.8, 1), STONE)
            if k.near:
                k.box(x - wide / 2 - 1, x + wide / 2 + 1, y - 0.8, y + 0.8, z + 0.05, z + 1.2, MACHINE)
                k.box(x - wide * 0.4, x + wide * 0.4, y - 0.45 - g * 0.4, y + 0.45 - g * 0.4, z + h * 0.42, z + h * 0.42 + 0.9, STONE)
        for d in (-1, 1) if k.near else (0,):
            w = 0.6 if k.near else wide * 0.24
            k.box(x + d * wide * 0.22 - w, x + d * wide * 0.22 + w, y0 - 5.5, y1 + 3.5, z + h - 0.2, z + h + 1.9, STONE)
        if not k.near:
            return
        for i in range(5):
            y = lerp(y0 - 4.8, y1 + 2.8, i / 4)
            k.box(x - wide * 0.22, x + wide * 0.22, y - 0.3, y + 0.3, z + h + 0.3, z + h + 1.2, STONE)
        y = lerp(y0, y1, trolley)
        k.box(x - wide * 0.3, x + wide * 0.3, y - 1.8, y + 1.8, z + h + 1.8, z + h + 4.0, MACHINE, ROOF)
        k.box(x + wide * 0.3, x + wide * 0.3 + 1.9, y - 1.2, y + 1.2, z + h - 2.6, z + h - 0.1, BANDS, STONE)
        for d in (-1.1, 1.1):
            k.box(x + d - 0.08, x + d + 0.08, y - 0.08, y + 0.08, z + h * 0.45, z + h + 0.1, TRIM)
        k.box(x - 1.4, x + 1.4, y - 3.2, y + 3.2, z + h * 0.45 - 2.7, z + h * 0.45, HULL)


def gate(k, x0, x1, y0, y1, leaf=0.0, deep=2.6):
    """On a wall: a great door between two jambs that lean, its lintel, its light; leaf: how much of it stands open."""
    w = x1 - x0
    if not k.near:
        return k.box(x0, x1, y0, y1, -1.0, 0.45, MACHINE)
    for x, g in ((x0, -1), (x1, 1)):
        with k.upright():
            k.loft([(rect(*sorted((x, x + g * 2.0)), -deep - 0.8, 0.6), y0 - SINK), (rect(*sorted((x, x + g * 1.4)), -1.2, 0.6), y1 + 1.0)], STONE)
    k.box(x0 - 1.4, x1 + 1.4, y1, y1 + 2.0, -1.0, 1.8, STONE)
    m, e = max(2, round(w / 3.2)), x0 + w * leaf
    if leaf:
        k.box(x0 + 0.2, e, y0, y1, -1.0, 0.22, LAMP if leaf < 0.3 else UNDER)
    for i in range(m):
        a, b = lerp(e, x1, i / m), lerp(e, x1, (i + 1) / m)
        k.box(a + 0.08, b - 0.08, y0 + 0.05, y1 + 0.2, -1.0, 0.45 + 0.14 * (i % 2), MACHINE)
    k.box(x0 + 0.6, x1 - 0.6, y1 - 0.55, y1 - 0.2, 0.5, 1.0, LAMP)


def port2(k, p, s):
    """Freight: a long hall under heavy frames, another under north lights, great doors on an apron; stacks of boxes,
    rails, cranes astride them."""
    z = 32.0
    sit(k, 80, z, s + 2)
    # The long hall, along x: its walls lean in, its roof in three folds.
    a0, a1 = -50.0, 22.0
    o = [(14.0, z - 0.4), (49.8, z - 0.4), (47.6, z + 16.4), (39.4, z + 23.0), (24.6, z + 23.0), (16.4, z + 16.4)]
    with k.heap("body" if k.far else "add"), section(k):
        k.plate(o, a0, a1, PIERS, STONE, None, ROOF)
        k.plate([(27.0, z + 22.6), (37.0, z + 22.6), (35.8, z + 26.6), (28.2, z + 26.6)], a0 + 6, a1 - 6, BANDS, STONE, None, ROOF)
    # The other, along y, lower.
    q = (26.5, 50.2, -13.0, 49.8)
    with k.heap("body" if k.far else "add"):
        k.loft([(rect(*q), z - 0.4), (rect(q[0] + 0.7, q[1] - 0.7, q[2] + 0.7, q[3] - 0.7), z + 12.4)], PLATES, ROOF, TRIM)
    if k.far:
        k.box(-48, -36, -20, 2, z - 1, z + 12, TRIM)
        k.box(-34, -21, -20, 2, z - 1, z + 9, HULL)
        k.box(-15, 12, -20, -5, z - 1, z + 7.6, PLATES, STONE)
        k.box(28, 49, -9, 47, z + 12, z + 16.5, STONE, ROOF)
        return k.box(-44, 40, -47, -40, z - 1, z + 5, TRIM)
    with laid(k):
        n = k.by(9, 4, 0)
        for i in range(n):
            y0, y1 = lerp(q[2] + 1.6, q[3] - 1.6, i / n), lerp(q[2] + 1.6, q[3] - 1.6, (i + 1) / n)
            with section(k):
                # North lights.
                k.plate([(y0 + 0.05, z + 12.2), (y1 - 0.5, z + 12.2), (y1 - 0.5, z + 17.0), (y1 - 1.5, z + 17.0), (y0 + 0.05, z + 12.8)], q[0] + 1.6, q[1] - 1.6, STONE, STONE, None, ROOF)
                c = k.heaps[k.into][-1]
                c.f = [(f, BANDS if j == 1 else m, g, uv) for j, (f, m, g, uv) in enumerate(c.f)]
        for i in range(k.by(10, 4, 0)):
            # Frames of the long hall, over its back.
            x, w = lerp(a0 + 1, a1 - 1, i / k.by(9, 3, 1)), 1.7 if i % 3 == 0 else 1.0
            for g in (-1, 1):
                m = lambda y: 31.9 + g * (y - 31.9)
                with section(k):
                    k.plate([(m(48.6), z - 0.3), (m(50.7), z - 0.3), (m(50.7), z + 2.6), (m(49.0), z + 17.4), (m(40.2), z + 24.6), (m(37.4), z + 24.6), (m(37.4), z + 22.4), (m(39.0), z + 22.4), (m(47.0), z + 16.0)], x - w / 2, x + w / 2, STONE, STONE)
        # Doors on the apron, and at the ends.
        with k.wall((a0, 14.6), (a1, 14.6)):
            for i, (x, w) in enumerate(((3.0, 15), (27.4, 15), (51.4, 15))[: k.by(3, 3, 0)]):
                gate(k, x, x + w, z, z + 11.4, (0.24, 0.0, 0.42)[i])
        with k.wall((q[0], q[2] + 0.3), (q[1], q[2] + 0.3)):
            gate(k, 4.0, 19.6, z, z + 9.2, 0.0)
        if k.near:
            with k.wall((a1 - 0.2, 14), (a1 - 0.2, 50)):
                k.box(8, 28, z + 5, z + 15.5, -0.6, 0.3, BANDS)
                for i in range(6):
                    k.box(8 + 4 * i - 0.35, 8 + 4 * i + 0.35, z, z + 17.4, -0.6, 1.3, STONE)
                thrown(k, 12.6, 23.4, z + 6.0, z + 11.4, 2.9)
            for i in range(5):
                # Along the ridge it breathes; roof lights down both folds.
                k.box(-41 + 13 * i, -35 + 13 * i, 29.8, 34.2, z + 26.4, z + 28.2, MACHINE, ROOF)
            for i in range(9):
                x = lerp(a0 + 1, a1 - 1, (i + 0.5) / 9)
                for g in (-1, 1):
                    m = lambda y: 31.9 + g * (y - 31.9)
                    with section(k):
                        k.plate([(m(45.6), z + 17.6), (m(45.9), z + 18.4), (m(41.6), z + 21.9), (m(41.3), z + 21.1)], x - 2.2, x + 2.2, BANDS, STONE)
            for i in range(6):
                x = 28.6 if i % 2 else 48.2
                k.box(x - 0.9, x + 0.9, -9 + 10 * i, -6.4 + 10 * i, z + 12.2, z + 14.6, MACHINE)
    # The apron.
    crates(k, (-49.4, -21.6, -21.5, 1.6), z, (12.2, 2.45, 2.6), 4.4, s + 1, (1.4, 0.35), holes=0.06)
    crates(k, (-15.4, 12.6, -21.5, -4.6), z, (12.2, 2.45, 2.6), 3.2, s + 2, (1.4, 0.35))
    crates(k, (28, 50, -30.5, -17.6), z, (6.0, 2.45, 2.6), 3.4, s + 8, (1.4, 0.4))
    if k.near:
        crates(k, (-48.6, -24, -35.4, -27.0), z, (6.0, 2.45, 2.6), 2.6, s + 9, (1.0, 0.35))
        crates(k, (14.6, 24, -34.6, -17.0), z, (2.45, 6.0, 2.6), 2.4, s + 11, (1.0, 0.5))
        crates(k, (-13.5, 12, 1.0, 3.2), z, (3.0, 2.0, 2.0), 1.6, s + 12, (0.8, 0.5))
    crane(k, -35.5, -25.2, 4.4, z, 19.5, s, 0.3)
    crane(k, 5.5, -48.8, -23.6, z, 15.6, s + 1, 0.6, 8.0)
    if not k.near:
        with laid(k):
            k.box(-47, 38, -45.4, -42.6, z, z + 3.8, TRIM)
            k.box(-20, 49, -38.6, -35.8, z, z + 3.4, PLATES)
        return
    with laid(k):
        for y in (-44.75, -43.25, -37.95, -36.45, -31.0, -29.5):
            k.box(-50.2, 50.2, y - 0.11, y + 0.11, z - SINK, z + 0.24, TRIM)
        for y in (-44.0, -37.2, -30.25):
            for i in range(26):
                k.box(-49.4 + 3.9 * i, -48.7 + 3.9 * i, y - 1.35, y + 1.35, z - SINK, z + 0.1, STONE)
        for y, x0, m in ((-44.0, -47, 6), (-37.2, -21, 5)):
            for i in range(m):
                # Wagons.
                x = x0 + 13.6 * i
                k.box(x, x + 12.8, y - 1.35, y + 1.35, z + 0.6, z + 1.4, MACHINE)
                for e in (1.8, 10.4):
                    k.box(x + e, x + e + 1.4, y - 1.1, y + 1.1, z + 0.1, z + 0.7, TRIM)
                if (i + int(x0)) % 4 == 1:
                    k.pipe([(x + 0.7, y, z + 2.7), (x + 12.1, y, z + 2.7)], 1.3, 8, MACHINE)
                else:
                    k.box(x + 0.25, x + 12.5, y - 1.3, y + 1.3, z + 1.35, z + (4.0 if i % 3 else 2.6), (HULL, PLATES, TRIM)[(i + 1) % 3])
        # A platform between the rails, its roof on one row of posts.
        k.box(-49, 26, -41.7, -39.5, z - SINK, z + 1.1, STONE, DECK)
        for i in range(8):
            x = -45 + 9.6 * i
            k.box(x - 0.35, x + 0.35, -41.0, -40.2, z + 1, z + 5.4, STONE)
        k.loft([(rect(-48, 25, -41.2, -40.0), z + 4.8), (rect(-48.4, 25.4, -43.0, -38.2), z + 5.8), (rect(-48.4, 25.4, -43.0, -38.2), z + 6.2)], STONE, ROOF)
        k.box(-47, 24, -40.8, -40.4, z + 4.4, z + 4.85, LAMP)
        for i in range(5):
            # Lanes painted on the apron.
            k.box(-49 + 24.6 * i, -48.6 + 24.6 * i, 3.4, 12.6, z - SINK, z + 0.07, STONE)
    house(k, (15.4, 24.4, -14.5, -2.0), z, 9.4, s + 3)
    house(k, (30.5, 49.8, -49.8, -42.6), z, 6.2, s + 5)
    lift(k, 24.4, 17.4, 5.6, 6.4, z - 2, z + 31)
    for x, y, t, n in ((-12, 8, 0.1, 3), (17, 4, 2.8, 2), (-40, 9.5, 3.0, 2), (30, -34, 0.2, 0), (6, 11, 1.4, 0)):
        tug(k, x, y, z, t, n)
    for x, y, h, t in ((-49.2, -49.2, 18, 2.4), (49.2, -36.4, 16, -1.6), (-18.6, 4.6, 21, 0.0), (24.2, -20.6, 18, -1.2)):
        light_mast(k, x, y, z, h, t, 3)


def cuves(k, p, s):
    """A refinery: tanks in their basins, round vessels on legs, tall columns, a drum that cools, roads of pipes from
    one to another, a flare."""
    z = 31.0
    sit(k, 80, z, s + 3, top=50.6)
    if k.far:
        drum(k, -30, -29.6, 19, 17.6, z, z + 14.5, 7)
        drum(k, -37.6, 13.6, 12, 10.4, z, z + 9.4, 6, PIERS, WATER)
        drum(k, 47.4, -11, 2.0, 0.9, z, 76, 3, STONE, LAMP)
        drum(k, -22, 39.4, 10, 5.5, z, z + 22, 5)
        ball(k, 16.4, -38.4, 8.6, z)
        ball(k, 38.0, -39.0, 9.4, z)
        for x, y, q, h in ((14, 12, 4.2, 77), (24, 8, 3.4, 66), (6, 19, 3.8, 58)):
            drum(k, x, y, q * 1.2, q * 0.7, z, h, 4, STONE, TRIM)
        with laid(k):
            k.box(-49, 49, -7.4, -1, z - 1, z + 9.6, TRIM)
            return k.loft([(ring(34.4, 34.6, q, 5), h) for q, h in ((15.2, z - 1), (10.2, z + 18), (10.6, z + 27.5))], PIERS, UNDER, STONE)
    # Basins: low walls round what might spill.
    if k.near:
        for q in ((-50, -4.5, -50, -9.5), (-50, -18.5, 3, 24.5), (4.5, 50, -50, -19), (-34.5, 3.0, 28, 50)):
            rim(k, q, z, 1.7, 0.7)
    vat(k, -30.0, -29.6, 17.6, z, 14.0, PIERS, 16, True, ROOF, 1)
    vat(k, -9.6, -41, 5.0, z, 18.5, STONE, 0, True, TRIM, 2)
    vat(k, -8.8, -17.4, 6.2, z, 11.0, PLATES, 0, True, ROOF, 3)
    tank(k, -37.6, 13.6, 10.4, z, 9.4, k.by(12, 0, 0), 0.7)
    vat(k, -23.6, 17.2, 4.2, z, 15.5, MACHINE, 0, True, TRIM, 4)
    vat(k, -23.8, 8.2, 3.6, z, 11.5, STONE, 0, False, TRIM, 5)
    ball(k, 16.4, -38.4, 8.6, z)
    ball(k, 38.0, -39.0, 9.4, z)
    ball(k, 27.4, -25.8, 5.6, z)
    ball(k, 44.0, -23.4, 4.6, z)
    cone(k, -23.4, 39.4, 9.4, z, 25)
    cone(k, -6.0, 40.4, 7.4, z, 20)
    vat(k, -43.0, 42.6, 6.6, z, 21.5, PIERS, 0, True, ROOF, 6)
    # The drum that cools: wide at the foot, a waist, open.
    c, n = (34.4, 34.6), k.by(24, 10, 0)
    out = [(15.2, z - 0.4), (11.2, z + 13), (10.0, z + 22), (10.6, z + 27.5)]
    with k.heap("add"):
        k.lathe([(0, z - 0.4)] + out + [(9.3, z + 27.5), (8.7, z + 20), (0, z + 20)], n, [STONE, PIERS, PIERS, PIERS, STONE, STONE, UNDER], c, flags=(0, 1, 1, 1, 0, 1, 0))
    with laid(k), k.at(*c):
        for i in range(k.by(16, 0, 0)):
            radial(k, [(13, z - 0.3), (16.6, z - 0.3), (16.2, z + 2), (12.0, z + 13), (10.8, z + 21.6), (11.2, z + 27), (10, z + 27), (9.6, z + 22)], TAU * (i + 0.5) / 16, 0.7)
    # The columns: fine, unequal, a ledge every few floors.
    for i, (x, y, q, h, m) in enumerate(((14.0, 12.6, 3.3, 78.5, 7), (24.4, 7.0, 2.8, 68.0, 6), (6.2, 20.0, 3.7, 60.0, 4), (17.8, 23.4, 2.4, 71.0, 6), (5.0, 7.0, 2.3, 53.0, 3), (31.4, 13.4, 2.2, 58.0, 4))):
        with laid(k):
            n = k.by(10, 5, 4)
            k.lathe([(0, z - 0.4), (q * 1.45, z - 0.4), (q * 1.05, z + 5), (q, z + 5.2), (q * 0.86, h - q * 2.4), (q * 0.6, h - q * 1.6), (q * 0.55, h - 0.8), (0, h)] if k.near else [(0, z - 0.4), (q * 1.3, z - 0.4), (q * 0.7, h - 1), (0, h)], n, [STONE, STONE, TRIM, (STONE, PIERS, STONE, MACHINE)[i % 4], STONE, (TRIM, STONE)[i % 2]] if k.near else [STONE, STONE, TRIM], (x, y), flags=(0, 1, 0, 1, 1, 1, 0) if k.near else (0, 1, 0))
            if k.near:
                for j in range(m):
                    e = lerp(z + 8, h - q * 2.8, j / (m - 1))
                    u = lerp(q, q * 0.86, j / (m - 1))
                    a = 1.1 * j + i
                    k.hoop([(u - 0.3, e), (u + 1.3, e), (u + 1.3, e + 0.35), (u - 0.3, e + 0.35)], 7, TRIM, (x, y), (a, a + 4.4))
                    k.hoop([(u + 1.15, e + 0.3), (u + 1.3, e + 0.3), (u + 1.3, e + 1.4), (u + 1.15, e + 1.4)], 5, TRIM, (x, y), (a + 0.05, a + 4.35))
                k.pipe([(x + q + 0.8, y - 0.6, z + 6 + i), (x + q + 0.8, y - 0.6, h - 2.4), (x, y - 0.6, h - 1.4)], 0.45, 5, MACHINE)
                k.box(x - q * 0.5, x + q * 0.5, y - q - 1.4, y - q + 0.4, z - 0.2, z + 3.4, MACHINE)
    # The roads of pipes.
    rack(k, (-49.6, -4.2), (49.6, -4.2), z, 6.4, (5.2, 8.4), s + 1)
    rack(k, (-14.6, -1.0), (-14.6, 49.6), z, 5.0, (6.8, 9.8), s + 2)
    rack(k, (0.2, -49.4), (0.2, -7.6), z, 5.0, (6.8,), s + 3)
    rack(k, (5, 0.4), (49.6, 0.4), z, 3.0, (3.4,), s + 4, n=3)
    if k.near:
        with laid(k):
            for i, (a, b, h) in enumerate((((-12.6, -30), (-2.2, -30), 7.6), ((2.4, -38.4), (8.6, -38.4), 7.4), ((24, -38.8), (30, -38.8), 11.0), ((-24, 25), (-16.8, 25), 7.4), ((-32, 42), (-37, 42), 13.0), ((-19.0, -12), (-19, -7.0), 6.0), ((26.8, -20), (26.8, -7), 5.6), ((38, -29.4), (38, -7), 9.2), ((22, 34), (3, 34), 8.6), ((-12.2, 26), (2.6, 22), 10.4), ((12, 3), (12, 9), 6.2), ((40.8, 2), (40.8, 22), 5.0))):
                # From each vessel to the road.
                for j in range(2):
                    d = 0.9 * j
                    dx, dy = (0, d) if abs(a[0] - b[0]) > abs(a[1] - b[1]) else (d, 0)
                    k.pipe([(a[0] + dx, a[1] + dy, z + 0.6), (a[0] + dx, a[1] + dy, z + h + d * 0.6), (b[0] + dx, b[1] + dy, z + h + d * 0.6), (b[0] + dx, b[1] + dy, z + 6.0 if h > 6.5 else z + 4)], 0.34 + 0.1 * (i % 2), 5, (TRIM, MACHINE)[(i + j) % 2])
            for i in range(5):
                # Pumps in a row.
                x = 9 + 8.4 * i
                k.box(x, x + 3.6, -16.6, -13.8, z - 0.2, z + 0.7, STONE)
                k.pipe([(x + 0.3, -15.2, z + 1.5), (x + 3.4, -15.2, z + 1.5)], 0.85, 7, MACHINE)
                k.pipe([(x + 1.8, -14.8, z + 1.9), (x + 1.8, -14.8, z + 4.6), (x + 1.8, -8, z + 4.6)], 0.3, 5, TRIM)
            for x, y, l in ((9.6, 31.5, 9), (9.6, 36.5, 9), (9.6, 41.5, 9)):
                # Drums that lie on saddles.
                k.pipe([(x, y, z + 2.9), (x + l, y, z + 2.9)], 1.7, 9, STONE if y != 36.5 else MACHINE)
                for e in (1.6, l - 2.4):
                    k.box(x + e, x + e + 0.9, y - 1.4, y + 1.4, z - 0.2, z + 2.0, STONE)
    house(k, (6, 18, 45.4, 50), z, 5.6, s + 7)
    house(k, (41, 50, 5.4, 15.6), z, 8.4, s + 8)
    lift(k, 47.6, 19.8, 4.6, 5.4, z - 2, z + 22)
    # The flare: apart, stayed, its flame.
    with laid(k):
        x, y = 47.4, -11.0
        k.lathe([(0, z - 0.4), (2.0, z - 0.4), (0.75, z + 14), (0.55, 73.5), (1.0, 74.2), (1.0, 76.4), (0, 76.4)] if k.near else [(0, z - 0.4), (1.9, z - 0.4), (0.7, 76), (0, 76)], k.by(8, 4, 3), [STONE, STONE, TRIM, TRIM, TRIM, LAMP] if k.near else [STONE, STONE, LAMP], (x, y), flags=(0, 1, 1, 0, 1, 0) if k.near else (0,))
        if k.near:
            k.loft([(ring(x, y, 0.8, 6), 76.2), (ring(x + 0.3, y, 1.0, 6), 77.4), ([(x + 0.9, y + 0.2)], 79.6)], LAMP)
            for a in (0.4, 2.4, 4.5):
                k.bar((x + 3.0 * math.cos(a), y + 3.0 * math.sin(a), z - 0.2), (x, y, 62), 0.2, 0.2, TRIM)
    for x, y, h, t in ((-49.2, 1.0, 15, 1.2), (3.4, -48.4, 16, 2.0), (-1.4, 26.4, 20, 0.4), (49.2, 49.2, 14, -0.8)):
        light_mast(k, x, y, z, h, t, 2)
    if k.near:
        crates(k, (22, 30, 45.8, 50), z, (2.6, 1.6, 1.6), 2, s + 9)
        roofs(k, (-3, 8, 27.6, 32), z, 5, s + 10, 2.6)
    enough(k, 12300)


# ---- The old town ----

def bumps(tops, low):
    """Ground made of a few hills: (x, y, how high, how wide)."""
    return lambda x, y: low + sum(h * math.exp(-((x - a) ** 2 + (y - b) ** 2) / (2 * w * w)) for a, b, h, w in tops)


def apart(p, q, gap=0.0):
    """Whether two rectangles laid askew (x, y, angle, half-sides) are clear of each other."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    for a in (p[2], q[2]):
        for t in (a, a + PI / 2):
            c, s = math.cos(t), math.sin(t)
            reach = sum(abs(math.cos(o[2] - t)) * o[3] + abs(math.sin(o[2] - t)) * o[4] for o in (p, q))
            if abs(dx * c + dy * s) > reach + gap:
                return True
    return False


def near_line(p, x, y):
    """How far a place is from a broken line."""
    best = 1e9
    for (ax, ay), (bx, by) in zip(p, p[1:]):
        l = (bx - ax) ** 2 + (by - ay) ** 2
        t = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l))
        best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
    return best


def settle(r, sizes, free, turn, tries, half=50.4, taken=()):
    """Houses thrown on a plot, the large first: none on another, none where it is not free. sizes: (how many, least and most
    half-side). Gives (x, y, angle, half-sides)."""
    got = list(taken)
    first = len(got)
    for n, a, b in sizes:
        done = 0
        for _ in range(tries):
            if done >= n:
                break
            w, d = r.uniform(a, b), r.uniform(a, b)
            x, y = r.uniform(-half + d, half - d), r.uniform(-half + d, half - d)
            q = (x, y, turn(x, y) + r.uniform(-0.16, 0.16), w, d)
            c, s = abs(math.cos(q[2])), abs(math.sin(q[2]))
            if max(abs(x) + w * c + d * s, abs(y) + w * s + d * c) > half or not free(x, y, min(w, d) * 0.9):
                continue
            if all(math.hypot(x - o[0], y - o[1]) > w + d + o[3] + o[4] or apart(q, o, 0.12) for o in got):
                got.append(q)
                done += 1
    return got[first:]


OLD = (BANDS, PIERS, STONE, BANDS, UNDER, PIERS, PLATES, BANDS, UNDER)
PATCHED = (TRIM, ROOF, MACHINE, STONE, TRIM, ROOF, PLATES)


def hut(k, q, low, z, h, r, more=True, high=True):
    """An old house: walls that lean in from its foot, a roof of its own kind, a room put on it later, what hangs and stands on it."""
    x, y, t, w, d = q
    wall, top, kind = r.choice(OLD), r.choice(PATCHED), r.choice((0, 0, 0, 1, 2, 2, 3))
    with k.at(x, y, 0, t):
        a, b = rect(-w - 0.25, w + 0.25, -d - 0.25, d + 0.25), rect(-w, w, -d, d)
        z1 = z + h
        if not k.near:
            return k.loft([(a, low), (b, z1 + (0.4 * d + 0.6 if kind else 2.5))], wall, top if kind else ROOF, STONE)
        if kind == 0:
            # A terrace behind its low wall.
            i = rect(-w + 0.35, w - 0.35, -d + 0.35, d - 0.35)
            k.loft([(a, low), (b, z1 + 0.9), (i, z1 + 0.9), (i, z1)], [wall, STONE, STONE], r.choice((ROOF, DECK, DECK)), STONE)
        elif kind == 1:
            # One slope.
            v = [(p[0], p[1], low) for p in a] + [(-w, -d, z1), (w, -d, z1), (w, d, z1 + 0.5 * d), (-w, d, z1 + 0.5 * d)]
            k.put(v, [((3, 2, 1, 0), STONE, 0, None), ((4, 5, 6, 7), top, 0, None)] + [((j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j), wall, 0, None) for j in range(4)])
        elif kind == 2:
            # Two slopes, their eaves out.
            e = 0.45 * d
            k.loft([(a, low), (b, z1)], wall, top, STONE)
            with section(k):
                k.plate([(-d - 0.5, z1 - 0.25), (d + 0.5, z1 - 0.25), (d + 0.5, z1), (0, z1 + e + 0.5), (-d - 0.5, z1)], -w - 0.35, w + 0.35, wall, wall, None, top)
        else:
            k.loft([(a, low), (b, z1)], wall, top, STONE)
            k.barrel(-w + 0.1, w - 0.1, 2 * d - 0.2, z1 - 0.1, z1 + 0.2, d * 0.62, STONE, top, wall, 5)
        # Its door, one or two windows with a light behind.
        g = r.choice((-1, 1))
        k.box(r.uniform(-0.6, 0) * w - 0.5, r.uniform(0.0, 0.3) * w + 0.5, *sorted((g * d, g * (d + 0.34))), z - 0.2, z + 2.2, TRIM)
        for _ in range(r.choice((0, 1, 1, 2))):
            u, e = r.uniform(-0.6, 0.6) * d, z + r.uniform(0.35, 0.75) * h
            k.box(*sorted((g * (w - 0.1), g * (w + 0.12))), u - 0.45, u + 0.45, e, e + 1.1, LAMP)
        if not more:
            return
        if kind == 0 and min(w, d) > 2.3:
            v = r.random()
            if v < 0.62:
                # The room put on later, to one corner.
                gx, gy = r.choice((-1, 1)), r.choice((-1, 1))
                ax, ay, hh = w * r.uniform(0.45, 0.62), d * r.uniform(0.5, 0.7), r.uniform(2.6, 3.4)
                cx, cy = gx * (w - ax + 0.14), gy * (d - ay + 0.16)
                m = r.choice(OLD)
                k.loft([(rect(cx - ax, cx + ax, cy - ay, cy + ay), z1 - 0.1), (rect(cx - ax, cx + ax, cy - ay, cy + ay), z1 + hh)], m, r.choice(PATCHED), STONE)
                k.box(cx - ax - 0.3, cx + ax + 0.3, cy - ay - 0.3, cy + ay + 0.3, z1 + hh - 0.15, z1 + hh + 0.12, r.choice((TRIM, STONE, MACHINE)))
                if high and min(w, d) > 3.2 and r.random() < 0.4:
                    k.box(cx - ax * 0.5, cx + ax * 0.6, cy - ay * 0.6, cy + ay * 0.5, z1 + hh, z1 + hh + 2.5, r.choice(OLD), r.choice(PATCHED))
            else:
                # Washing on its lines; a pergola of rods.
                for g_ in (-0.62, 0.62):
                    k.box(g_ * w - 0.08, g_ * w + 0.08, -d * 0.6, d * 0.6, z1 + 2.2, z1 + 2.32, TRIM)
                    k.box(g_ * w - 0.09, g_ * w + 0.09, -0.09, 0.09, z1 - 0.1, z1 + 2.25, TRIM)
                for i in range(3):
                    c = lerp(-d * 0.5, d * 0.5, i / 2)
                    k.box(-w * 0.55, w * r.uniform(0.0, 0.5), c - 0.04, c + 0.04, z1 + 0.95, z1 + 2.25, r.choice((HULL, STONE, STONE, DECK)))
        if r.random() < 0.40:
            # A water butt on its legs.
            u, v = r.uniform(-0.5, 0.5) * w, r.uniform(-0.5, 0.5) * d
            e = z1 + (0.45 * d if kind in (1, 2, 3) else 0.0)
            k.box(u - 0.6, u + 0.6, v - 0.6, v + 0.6, e - 0.3, e + 1.3, TRIM)
            k.lathe([(0, e + 1.2), (0.85, e + 1.2), (0.85, e + 2.6), (0, e + 3.0)], 7, r.choice((MACHINE, STONE, TRIM)), (u, v), flags=(0, 1, 0))
        elif r.random() < 0.5:
            u, v = r.uniform(-0.8, 0.8) * w, r.uniform(-0.7, 0.7) * d
            k.box(u - 0.32, u + 0.32, v - 0.32, v + 0.32, z1 - 0.2, z1 + r.uniform(1.8, 3.4), r.choice((STONE, PIERS, TRIM)))
        if r.random() < 0.36:
            # An awning before the door.
            k.bar((0, g * (d - 0.1), z + 2.9), (0, g * (d + 1.5), z + 2.35), w * 1.2, 0.1, r.choice((HULL, TRIM, STONE)))


def stairs(k, p, w, f, r):
    """An alley that climbs along points of the ground: a flight wherever it is steep, landings."""
    at = [p[0]]
    for a, b in zip(p, p[1:]):
        n = max(1, round(math.dist(a, b) / 1.5))
        at += [(lerp(a[0], b[0], (i + 1) / n), lerp(a[1], b[1], (i + 1) / n)) for i in range(n)]
    for a, b in zip(at, at[1:]):
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        z = max(f(*a), f(*b), f(*c))
        with k.at(*c, 0, t):
            k.box(-0.95, 0.95, -w / 2, w / 2, z - 1.6, z + 0.16 + r.uniform(0, 0.04), STONE, DECK)


def vieux1(k, p, s):
    """The old town: small houses of rough concrete heaped on a hill over centuries, none square to the next; alleys that go round
    it, stairs that climb it, courts a few steps wide, patched roofs, washing, water butts; an old watch at the top."""
    z, r = 27.0, random.Random(s + 11)
    f = bumps(((-9, 9, 25, 19), (22, -20, 13, 15), (-33, -31, 7, 13), (32, 30, 8, 14)), z)
    sit(k, 75, z, s + 5, STONE, top=51.0, count=5, storey=10, edge=0, wall=PIERS)
    with laid(k):
        land(k, f, 50.6, k.by(16, 7, 4), z - 1, STONE, PIERS)
    slope = lambda x, y: math.atan2(f(x, y + 0.5) - f(x, y - 0.5), f(x + 0.5, y) - f(x - 0.5, y))
    ways = ([(-50, -14), (-36, -13), (-27, -3), (-20, 4), (-13, 5)], [(8, -50), (5, -38), (9, -27), (2, -16), (-3, -6), (-6, 4)], [(50, 6), (37, 4), (27, 9), (14, 8), (4, 12)], [(-18, 50), (-20, 38), (-14, 28), (-10, 18)], [(33, -50), (31, -38), (24, -27)], [(50, 41), (38, 38), (31, 27), (18, 20)])
    rounds = [[(c[0] + a * math.cos(TAU * i / 24) * (1 + 0.12 * math.sin(3 * TAU * i / 24 + a)), c[1] + b * math.sin(TAU * i / 24) * (1 + 0.10 * math.sin(2 * TAU * i / 24 + a))) for i in range(25)] for c, a, b in (((-9, 9), 14, 13), ((-6, 6), 27, 26), ((0, 0), 41, 40))]
    if k.far:
        # The heap in its large steps: roofs of many heights and matters.
        with laid(k):
            for i, (x, y, w, d, h, t) in enumerate(((-9, 9, 9, 8, 13, 0.3), (-26, 14, 9, 12, 11, 0.1), (8, 22, 12, 8, 11, 0.4), (12, 2, 8, 9, 9, -0.2), (-14, -12, 11, 8, 11, 0.2), (24, -21, 10, 9, 12.5, 0.5), (-34, -32, 12, 11, 7, 0.1), (36, 30, 10, 13, 7, -0.1), (-34, 40, 13, 8, 5, 0.0), (2, -38, 10, 9, 6, -0.3), (42, -2, 7, 10, 5, 0.1))):
                with k.at(x, y, 0, t):
                    k.loft([(rect(-w, w, -d, d), z - 1), (rect(-w * 0.9, w * 0.9, -d * 0.9, d * 0.9), f(x, y) + h)], OLD[i % 9], (ROOF, TRIM, STONE, DECK, MACHINE)[i % 5], STONE)
        return
    free = lambda x, y, m: all(near_line(p, x, y) > m + 1.0 for p in ways) and all(near_line(p, x, y) > m + 0.75 for p in rounds)
    homes = settle(r, ((26, 4.0, 5.2), (70, 2.9, 4.0), (110, 2.1, 2.9), (60, 1.5, 2.0)), free, slope, 1500, taken=((-9, 9, 0.3, 3.4, 3.4),))
    with laid(k):
        for i, q in enumerate(homes if k.near else homes[:110]):
            x, y, t, w, d = q
            at = [f(x + a * w * math.cos(t) - b * d * math.sin(t), y + a * w * math.sin(t) + b * d * math.cos(t)) for a in (-1, 1) for b in (-1, 1)]
            h = r.uniform(2.6, 3.4) if min(w, d) < 2.1 else r.choice((3.0, 5.8, 6.2, 8.4) if min(w, d) > 2.9 else (2.9, 5.4, 6.0))
            hut(k, q, min(at) - 0.6, sum(at) / 4, h, r, min(w, d) > 2.0)
        # The watch, older than all.
        e = f(-9, 9)
        with k.at(-9, 9, 0, 0.3):
            k.loft([(square(0, 0, 7.4), e - 3), (square(0, 0, 5.4), e + 15.6), (square(0, 0, 4.6), e + 15.6), (square(0, 0, 4.6), e + 14.6)] if k.near else [(square(0, 0, 7.4), e - 3), (square(0, 0, 5.4), e + 15.6)], [PIERS, STONE, STONE] if k.near else PIERS, ROOF, STONE)
            if k.near:
                k.loft([(square(0, 0, 3.0), e + 14.5), (square(0, 0, 2.6), e + 18.6)], UNDER, TRIM)
                k.box(-1.7, 1.7, -1.7, 1.7, e + 18.4, e + 18.8, STONE)
                for a in range(4):
                    with k.at(turn=a * PI / 2):
                        for h in (4.0, 8.6, 12.4):
                            k.box(-0.3, 0.3, -3.6, -2.0, e + h, e + h + 1.5, LAMP if h > 9 else TRIM)
                k.mast(0.6, 0.5, e + 18.6, 0.12, min(3.0, 74.5 - e - 18.6), 4)
        if not k.near:
            return
        for p in ways:
            stairs(k, p, 1.9, f, r)
        # Lamps in the alleys, lines from wall to wall, sheets on them.
        for p in rounds:
            for i in range(0, 24, 3):
                x, y = p[i]
                if max(abs(x), abs(y)) < 49:
                    e = f(x, y)
                    k.box(x - 0.1, x + 0.1, y - 0.1, y + 0.1, e - 0.4, e + 3.4, TRIM)
                    k.box(x - 0.28, x + 0.28, y - 0.28, y + 0.28, e + 3.3, e + 3.8, LAMP)
                (x0, y0), (x1, y1) = p[i + 1], p[i + 2]
                t = math.atan2(y1 - y0, x1 - x0) + PI / 2
                if max(abs(x0), abs(y0)) < 46:
                    with k.at(x0, y0, f(x0, y0) + r.uniform(4.6, 6.4), t):
                        k.box(-3.0, 3.0, -0.04, 0.04, 0, 0.09, TRIM)
                        for j in range(3):
                            k.box(-2.2 + 1.5 * j, -1.2 + 1.5 * j, -0.03, 0.05, -1.1, 0.04, (STONE, HULL, DECK)[(i + j) % 3])
    enough(k, 12900)


# ---- The market ----

def awning(k, q, z, h, r, mat):
    """A stall under its cloth: a sheet that sags between two rails, its posts, a counter, what is on it, a lamp."""
    x, y, t, w, d = q
    with k.at(x, y, z, t):
        g = r.choice((-0.5, 0.35, 0.6))
        o = [(-d - 0.2, h + g), (-d * 0.35, h + g * 0.35 + 0.18), (d * 0.35, h - g * 0.35 + 0.18), (d + 0.2, h - g)] if r.random() < 0.6 else [(-d - 0.2, h - 0.5), (0, h + 0.9), (d + 0.2, h - 0.5)]
        if not k.near:
            return k.box(-w, w, -d, d, h - 0.6, h + 0.2, mat)
        with section(k):
            k.plate([(a, b - 0.09) for a, b in o] + [(a, b) for a, b in reversed(o)], -w - 0.2, w + 0.2, mat, mat)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.loft([(ring(a * w, b * d, 0.1, 3), -0.2), (ring(a * w, b * d, 0.1, 3), h + (g * -b if len(o) == 4 else -0.5) - 0.05)], TRIM)
        k.box(-w * 0.8, w * 0.8, -d * 0.75, -d * 0.75 + 0.9, -0.1, 0.95, r.choice((STONE, PLATES, MACHINE)))
        for i in range(2 if w > 2.4 else 1):
            a = r.uniform(-0.7, 0.4) * w
            k.box(a, a + 0.9, -d * 0.7, -d * 0.7 + 0.7, 0.9, 1.35, r.choice((HULL, TRIM, HULL)))
        if r.random() < 0.7:
            k.box(-0.35, 0.35, -0.12, 0.12, h - 0.75, h - 0.45, LAMP)
        if r.random() < 0.5:
            k.box(w * 0.1, w * 0.75, d * 0.2, d * 0.75, -0.1, r.uniform(0.8, 1.7), r.choice((TRIM, MACHINE, PLATES)))


def vieux2(k, p, s):
    """The covered market: an old hall under a steep roof, a small square with its water before it; round them a web of alleys under
    cloths and little roofs, one over another, lamps strung between; old houses at the rim."""
    z, r = 33.0, random.Random(s + 23)
    sit(k, 65, z, s + 6, DECK, top=51.0, count=5, storey=10, edge=0.9, wall=PIERS)
    c, a = (-9.0, 12.0), 0.14
    if not k.far:
        with laid(k):
            # (Paved in many pieces: the shade of all that stands on it is told corner by corner.)
            land(k, lambda x, y: z + 0.12, 50.4, k.by(19, 8, 1), z - 1, DECK)
    square_, alleys = (3.0, -15.0, 0.14, 13.5, 9.0), ([(-50, -20), (-30, -17), (-11, -15)], [(17, -13), (32, -8), (50, -10)], [(6, -50), (3, -37), (4, -24)], [(20, -10), (24, 10), (20, 30), (23, 50)], [(-33, -17), (-36, 8), (-32, 30), (-37, 50)], [(-34, 34), (-10, 33), (21, 32)], [(-31, -50), (-27, -34), (-30, -18)], [(30, -50), (33, -30), (30, -8)], [(23, 12), (38, 14), (50, 11)])
    # The hall: two aisles, a nave, a lantern along its ridge.
    with k.at(*c, 0, a):
        with laid(k):
            for y0, w0, h0, h1 in ((13.0, 21.0, 5.4, 9.4), (7.6, 18.4, 10.0, 17.6)):
                k.loft([(rect(-w0 - 0.5, w0 + 0.5, -y0 - 0.5, y0 + 0.5), z - 0.3), (rect(-w0, w0, -y0, y0), z + h0)], [PIERS if y0 > 9 else BANDS], ROOF, STONE)
                k.loft([(rect(-w0 - 1.0, w0 + 1.0, -y0 - 1.0, y0 + 1.0), z + h0 - 0.3), (rect(-w0 - 1.0, w0 + 1.0, -y0 - 1.0, y0 + 1.0), z + h0 + 0.3), (rect(-w0 + 5, w0 - 5, -1.2, 1.2), z + h1)], [STONE, TRIM], TRIM, STONE)
            k.box(-9.5, 9.5, -1.7, 1.7, z + 17.0, z + 19.0, BANDS, STONE)
            if not k.far:
                k.loft([(rect(-10.2, 10.2, -2.3, 2.3), z + 18.8), (rect(-9.6, 9.6, -0.3, 0.3), z + 20.4)], TRIM)
            if k.near:
                for u, v in sides((-21.4, 21.4, -13.4, 13.4)):
                    l = math.dist(u, v)
                    m = round(l / 4.8)
                    with k.wall(u, v):
                        for i in range(m + 1):
                            x = min(max(l * i / m, 0.5), l - 0.5)
                            k.box(x - 0.45, x + 0.45, z - 0.2, z + 5.2, -0.6, 1.2, STONE)
                        for i in range(m):
                            if (i * 3 + m) % 4 != 1:
                                k.box(l * i / m + 0.8, l * (i + 1) / m - 0.8, z, z + 3.8, -0.6, 0.34, LAMP if i % 3 == 1 else UNDER)
                for i in range(11):
                    for g in (-1, 1):
                        # Ribs of its roof.
                        x = lerp(-17.6, 17.6, i / 10)
                        e = min(1.0, (19.4 - abs(x)) / 5.0)
                        k.bar((x, g * 8.6, z + 10.4), (x, g * lerp(8.6, 1.2, e), lerp(z + 10.4, z + 17.6, e)), 0.35, 0.4, STONE)
    if k.far:
        with laid(k):
            for i, (x, y, w, d, h, t) in enumerate(((-43, -38, 7, 11, 11.0, 0.05), (-18, -36, 9, 12, 4.6, -0.1), (17, -37, 11, 11, 5.6, 0.1), (42, -30, 8, 17, 9.4, 0.0), (37, 2, 11, 8, 4.8, 0.2), (40, 34, 9, 14, 11.0, -0.05), (-5, 42, 24, 7, 6.2, 0.03), (-43, 28, 6, 20, 9.4, 0.0))):
                with k.at(x, y, 0, t):
                    k.box(-w, w, -d, d, z - 1, z + h, (PIERS, BANDS)[i % 2], (HULL, TRIM, ROOF, STONE, TRIM, HULL, DECK, MACHINE)[i])
        return
    free = lambda x, y, m: all(near_line(q, x, y) > m + 1.0 for q in alleys)
    held = ((c[0], c[1], a, 23.0, 15.0), square_)
    lean = lambda x, y: 0.14 + 0.30 * math.sin(x * 0.045 + 1) - 0.34 * math.sin(y * 0.05)
    edge_ = lambda x, y, m: free(x, y, m) and max(abs(x), abs(y)) > 39
    homes = settle(r, ((20, 3.0, 4.6), (16, 2.2, 3.0)), edge_, lean, 1500, taken=held)
    inner = settle(r, ((9, 2.4, 3.4),), free, lean, 800, taken=held + tuple(homes))
    stalls = settle(r, ((50, 2.3, 3.4), (46, 1.7, 2.3), (16, 1.2, 1.7)), free, lean, 1500, taken=held + tuple(homes) + tuple(inner))
    with laid(k):
        for q in homes + inner:
            hut(k, q, z - 0.3, z, r.choice((3.0, 3.4, 5.6)) + k.by(0, 0.8, 0), r, True, False)
        cloth = (HULL, STONE, TRIM, HULL, DECK, MACHINE, HULL, ROOF, STONE, TRIM)
        for i, q in enumerate(stalls if k.near else stalls[:80]):
            awning(k, q, z, r.uniform(2.7, 4.6), r, r.choice(cloth))
        if not k.near:
            return
        for p in alleys:
            # Over the alleys, cloths from side to side, and lamps on a line.
            for u, v in zip(p, p[1:]):
                l, t = math.dist(u, v), math.atan2(v[1] - u[1], v[0] - u[0])
                for i in range(int(l / 5.4)):
                    e = (i + r.uniform(0.3, 0.7)) * 5.4 / l
                    x, y = lerp(u[0], v[0], e), lerp(u[1], v[1], e)
                    if max(abs(x), abs(y)) > 48:
                        continue
                    with k.at(x, y, z + r.uniform(4.6, 6.6), t):
                        if r.random() < 0.55:
                            g = r.uniform(-0.5, 0.5)
                            with section(k):
                                k.plate([(-2.3, g - 0.08), (0, -0.35), (2.3, -g - 0.08), (2.3, -g), (0, -0.27), (-2.3, g)], -r.uniform(1.0, 2.1), r.uniform(1.0, 2.1), r.choice(cloth), STONE)
                        k.box(2.5, 2.58, -2.4, 2.4, -1.0, -0.92, TRIM)
                        k.box(2.34, 2.74, -0.2, 0.2, -1.45, -0.98, LAMP)
        # The square: its water on three steps, seats, a few carts.
        x, y, t, w, d = square_
        with k.at(x, y, 0, t):
            for i in range(3):
                k.lathe([(0, z - 0.2), (4.6 - 0.9 * i, z - 0.2), (4.6 - 0.9 * i, z + 0.28 * (i + 1)), (0, z + 0.28 * (i + 1))], 8, STONE, flags=(0,))
            k.lathe([(0, z + 0.7), (2.4, z + 0.7), (2.4, z + 1.5), (2.0, z + 1.5), (2.0, z + 1.3), (0, z + 1.3)], 8, [STONE, STONE, STONE, STONE, WATER], flags=(0,))
            k.loft([(square(0, 0, 1.0), z + 1.2), (square(0, 0, 0.6), z + 4.6)], PIERS)
            k.box(-0.8, 0.8, -0.8, 0.8, z + 4.5, z + 4.9, STONE)
            for i in range(9):
                e = TAU * (i + 0.3) / 9
                tx, ty = 9.6 * math.cos(e), 6.4 * math.sin(e)
                with k.at(tx, ty, 0, e):
                    k.box(-0.5, 0.5, -1.4, 1.4, z - 0.1, z + 0.9 + 0.3 * (i % 3), (TRIM, PLATES, HULL)[i % 3])
            for i in range(4):
                gx, gy = (-11.6, 11.6, 11.6, -11.6)[i], (-7.6, -7.6, 7.6, 7.6)[i]
                k.box(gx - 0.15, gx + 0.15, gy - 0.15, gy + 0.15, z - 0.2, z + 4.6, STONE)
                k.box(gx - 0.35, gx + 0.35, gy - 0.35, gy + 0.35, z + 4.5, z + 5.1, LAMP)
    enough(k, 12900)


# ---- The garden ----

def parc(k, p, s):
    """A great garden on the deck: lawns that rise and fall, a water with two arms, paths, groves; a heavy roof on four blades
    over a house of glass, seats that go down to the water, stones."""
    z, r = 63.0, random.Random(s + 31)
    sit(k, 95, z, s + 8, DECK, top=51.0, count=5, storey=12, edge=0)
    hills = ((-33, 29, 7.5, 13), (31, -33, 6.0, 12), (-36, -33, 4.5, 11), (12, 38, 4.0, 11), (43, 12, 3.4, 9))
    lakes = ((4, -2, 4.6, 12), (-13, -12, 4.2, 10), (18, 12, 4.0, 9), (-20, -24, 3.4, 7))
    ground = bumps(hills + tuple((x, y, -h, w) for x, y, h, w in lakes), z + 2.6)
    f = lambda x, y: max(ground(x, y) + 0.35 * math.sin(x * 0.21) * math.cos(y * 0.17), z - 0.9)
    level = z + 0.9
    with laid(k):
        land(k, f, 50.7, k.by(24, 11, 5), z - 1.6, SHELL, STONE)
        k.box(-38, 34, -34, 28, z - 1.2, level, WATER) if not k.far else k.prism([(-24, -28), (-6, -18), (14, -4), (28, 14), (20, 22), (6, 10), (-14, -3), (-26, -14)], z, level + 2.0, WATER, WATER, STONE)
    dry = lambda x, y, m=0.5: f(x, y) > level + m
    # The house of glass, on the shore.
    with laid(k), k.at(-30.0, 4.0, 0, -0.32):
        e = z + 3.4
        k.loft([(rect(-12, 12, -8.5, 8.5), z - 1), (rect(-11.4, 11.4, -7.9, 7.9), e)], STONE, DECK)
        if k.far:
            k.box(-11, 11, -7.4, 7.4, e, e + 8, BANDS, SHELL)
        else:
            k.box(-7.6, 7.6, -4.4, 4.4, e - 0.2, e + 5.6, BANDS, ROOF)
            k.loft([(rect(-9, 9, -5.4, 5.4), e + 5.0), (rect(-11.6, 11.6, -8.0, 8.0), e + 6.8), (rect(-11.6, 11.6, -8.0, 8.0), e + 8.4)], [PLATES, STONE], STONE, PLATES)
            k.loft([(rect(-10.8, 10.8, -7.2, 7.2), e + 8.2), (rect(-9.6, 9.6, -6.0, 6.0), e + 9.2)], SHELL)
            for x in (-8.8, 8.8):
                for y in (-6.0, 6.0) if k.near else (0,):
                    k.loft([(square(x, y, 1.6, 3.6 if k.near else 12), e - 0.3), (square(x, y, 1.2, 2.2 if k.near else 10), e + 5.6)], STONE)
            if k.near:
                for i in range(4):
                    k.box(-7 + 0.8 * i, 7 - 0.8 * i, -11.4 + 0.75 * i, -7.4, e - 3.2 + 0.7 * i, e - 2.5 + 0.7 * i, STONE, DECK)
                k.box(-7.0, 7.0, -4.75, -4.5, e + 4.6, e + 4.9, LAMP)
                k.box(-7.0, 7.0, 4.5, 4.75, e + 4.6, e + 4.9, LAMP)
                k.box(5.6, 7.2, -2, 2, e + 8.9, e + 11.4, STONE, ROOF)
    # Paths; where they cross the water they are bridges.
    ways = ([(-50.4, -20), (-41, -17), (-30, -19), (-21, -14), (-10, -20), (3, -25), (16, -22), (29, -20), (40, -14), (50.4, -13)], [(8, -50.4), (6, -40), (3, -25), (0, -12), (4, 2), (9, 14), (2, 24), (-6, 34), (-9, 50.4)], [(-50.4, 17), (-41, 19), (-26, 17), (-14, 15), (-3, 20), (2, 24), (15, 27), (30, 22), (39, 25), (50.4, 27)], [(40, -14), (35, -2), (31, 10), (30, 22), (27, 36), (31, 50.4)], [(-41, 19), (-46, 33), (-36, 43), (-22, 41), (-6, 34)], [(29, -20), (42, -28), (40, -41), (26, -44), (6, -40)])
    keep = (((-30.0, 4.0), 15.5), ((13.0, -13.0), 9.5))
    if not k.far:
        g = lambda x, y: max(f(x, y), level + 0.75)
        with laid(k):
            for q in ways:
                m = max(4, round(sum(math.dist(a, b) for a, b in zip(q, q[1:])) / k.by(3.6, 9, 9)))
                pts = curve_(q, m)
                way(k, pts, 2.6 if q is not ways[0] else 3.4, g, DECK, 0.24, 1.1)
                for i, (x, y) in enumerate(pts) if k.near else ():
                    if i % 4 == 2:
                        # Lamps along them.
                        a, b = pts[i - 1], pts[min(i + 1, m)]
                        t = math.atan2(b[1] - a[1], b[0] - a[0])
                        with k.at(x, y, g(x, y), t):
                            k.box(-0.2, 0.2, 1.75, 2.15, -0.5, 1.5, STONE)
                            k.box(-0.13, 0.13, 1.7, 1.78, 0.9, 1.4, LAMP)
    clear = lambda x, y, m: dry(x, y, 0.35) and all(near_line(q, x, y) > 1.5 + m * 0.55 for q in ways) and all(math.hypot(x - a[0], y - a[1]) > b + m * 0.4 for a, b in keep)
    # Seats in steps, down to the water; stones, reeds in it.
    if k.near:
        with laid(k), k.at(13.0, -13.0, 0, PI * 0.76):
            for i in range(5):
                k.hoop([(4.0 + 1.6 * i, z - 0.5), (5.75 + 1.6 * i, z - 0.5), (5.75 + 1.6 * i, level + 0.4 + 0.5 * i), (4.0 + 1.6 * i, level + 0.4 + 0.5 * i)], 10, STONE, a=(-1.9 + 0.1 * i, 1.2 - 0.05 * i))
        with laid(k):
            done = 0
            for _ in range(400):
                x, y = r.uniform(-28, 26), r.uniform(-30, 22)
                if level - 1.6 < f(x, y) < level + 0.2 and done < 26 and all(near_line(q, x, y) > 2.4 for q in ways):
                    done += 1
                    w = r.uniform(0.5, 1.5)
                    with k.at(x, y, 0, r.uniform(0, 3)):
                        if done % 3:
                            k.loft([(square(0, 0, 2 * w, 1.5 * w), z - 0.9), (square(0.1, 0, 1.6 * w, 1.1 * w), level + r.uniform(0.3, 1.0))], STONE)
                        else:
                            lump(k, 0, 0, level - 0.3, level + 1.3, w * 1.1, 5, r)
            for i, (x, y, h) in enumerate(((-39, 37, 7.0), (-36.4, 38.6, 4.6), (-34.6, 35.6, 9.4))):
                # Three slabs on the highest lawn.
                with k.at(x, y, 0, 0.5 + 0.2 * i):
                    k.loft([(rect(-1.5, 1.5, -0.5, 0.5), f(x, y) - 1), (rect(-1.0, 1.0, -0.35, 0.35), f(x, y) + h)], STONE)
    # Groves: large trees on the hills and at the rim, small ones apart; hedges.
    spots = []
    for n, a, b, where in ((k.by(34, 24, 3), 3.1, 4.3, lambda x, y: ground(x, y) > z + 4.4), (k.by(38, 26, 4), 2.6, 3.8, lambda x, y: max(abs(x), abs(y)) > 38), (k.by(42, 12, 0), 1.7, 2.7, lambda x, y: True)):
        got = 0
        for _ in range(5000):
            if got >= n:
                break
            x, y, q = r.uniform(-48.6, 48.6), r.uniform(-48.6, 48.6), r.uniform(a, b)
            if where(x, y) and max(abs(x), abs(y)) + 1.3 * q < 54 and clear(x, y, q) and all(math.hypot(x - u, y - v) > 0.86 * (q + w) for u, v, w in spots):
                spots.append((x, y, q))
                got += 1
    if k.far:
        with laid(k):
            for x, y, q in spots:
                k.loft([(ring(x, y, 7.4, 3, x), f(x, y) - 1), (ring(x, y, 4.6, 3, x), max(f(x, y) + 9, z + 16.6 if q > 3.05 else 0))], SHELL)
        return
    wood(k, spots, f, r)
    if k.near:
        with laid(k):
            got = 0
            for _ in range(3000):
                x, y = r.uniform(-49, 49), r.uniform(-49, 49)
                if got < 46 and clear(x, y, 1.2) and all(math.hypot(x - u, y - v) > 0.5 * w + 1 for u, v, w in spots):
                    got += 1
                    q = r.uniform(0.7, 1.5)
                    lump(k, x, y, f(x, y) - 0.5, f(x, y) + q * 1.3, q, 5, r)
        for x, y, t in ((-8, 27, 0.4), (21, -25.5, 0.1), (-37, -10, 1.3), (36.5, 6, 1.5), (-24, 21, 0.0), (10, 31, 0.3), (36, -24, 2.4)):
            with laid(k), k.at(x, y, f(x, y), t):
                k.box(-1.6, 1.6, -0.4, 0.4, 0.35, 0.55, STONE)
                for g in (-1.2, 1.2):
                    k.box(g - 0.2, g + 0.2, -0.32, 0.32, -0.6, 0.4, STONE)


def spruce(k, x, y, z, r, h, rnd):
    """A dark tall tree: skirts of branches one over another."""
    if not k.near:
        return k.loft([(ring(x, y, r, 4, x), z + h * 0.10), (ring(x, y, r * 0.5, 4, x), z + h * 0.6), ([(x, y)], z + h)], SHELL, flags=(1,))
    n, a = 6, rnd.uniform(0, 1)
    o = lambda q, t: [(x + r * q * rnd.uniform(0.86, 1.12) * math.cos(a + t + TAU * i / n), y + r * q * rnd.uniform(0.86, 1.12) * math.sin(a + t + TAU * i / n)) for i in range(n)]
    k.loft([(ring(x, y, 0.4, 3), z - 0.6), (ring(x, y, 0.3, 3), z + h * 0.3)], TRIM)
    k.loft([(o(1.0, 0), z + h * 0.14), (o(0.44, 0), z + h * 0.46), (o(0.76, 0.5), z + h * 0.44), (o(0.30, 0.5), z + h * 0.72), (o(0.48, 1.0), z + h * 0.70), ([(x, y)], z + h)], SHELL, flags=(1,))


def ragged(k, a, b, z, tops, w=1.7, holes=(), low=2.5):
    """What stands of an old wall from a to b: broken along its head; holes: where one looked out of it, now dark."""
    l = math.dist(a, b)
    with k.wall(a, b):
        m = len(tops) - 1
        k.plate([(0, z - low), (l, z - low)] + [(l * i / m, z + tops[i]) for i in reversed(range(m + 1))], -w, 0, STONE, PIERS)
        for x, y, u, v in holes if k.near else ():
            k.box(x, x + u, z + y, z + y + v, -w - 0.12, 0.12, UNDER)
            k.box(x - 0.4, x + u + 0.4, z + y - 0.5, z + y, -w - 0.3, 0.45, STONE)


def parc2(k, p, s):
    """A wood on a hill of terraces, held by walls of rough concrete that run aslant from side to side: a straight canal, narrow as a
    street, along one of them, a stair that climbs them all, a few clearings; in the highest the broken walls of a fort the trees
    have come back into."""
    z, r = 60.5, random.Random(s + 77)
    sit(k, 95, z, s + 9, DECK, top=51.0, count=5, storey=12, edge=0)
    a = 0.62
    u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
    wide, rise = 15.5, 3.3
    along = lambda x, y: x * u[0] + y * u[1]
    across = lambda x, y: x * v[0] + y * v[1]
    bend = lambda t, w: 4.6 * math.sin(w * 0.052 + 0.9 * math.floor(t)) - 0.0016 * w * w
    canal = -17.0  # where it runs, up the hill; its level
    water = z + 5.0

    def steps(x, y):
        # On which terrace a place is, and how far up it.
        q = (along(x, y) + 62) / wide
        return q + bend(q, across(x, y)) / wide

    flat = k.by(2.6, 6.5, 9.0)  # (Cut coarsely, its bed must be wider to be seen.)

    def f(x, y):
        t = max(steps(x, y), 0.0)
        n, e = math.floor(t), t - math.floor(t)
        h = z + 0.9 + rise * (n + max(0.0, (e - 0.80) / 0.20)) * 0.86 + 0.5 * math.sin(x * 0.19 + y * 0.13)
        d = abs(along(x, y) - canal)
        return lerp(min(h, water - 1.6), h, min(1.0, max(0.0, (d - flat) / 2.4))) if d < flat + 2.4 else h
    dig = lambda x, y: abs(along(x, y) - canal) < 4.4
    at = lambda p_, q_: (p_ * u[0] + q_ * v[0], p_ * u[1] + q_ * v[1])
    lies = lambda x, y, m=0.0: max(abs(x), abs(y)) < 50.4 - m

    def run(p_, lo, hi):
        # The part of a line across the hill that is on the block.
        q = [w for w in [lo + (hi - lo) * i / 240 for i in range(241)] if lies(*at(p_, w), 0.3)]
        return q[0], q[-1]
    with laid(k):
        land(k, f, 50.7, k.by(26, 11, 5), z - 1.2, SHELL, STONE)
        w0, w1 = run(canal, -80, 80)
        w0, w1 = w0 + 2.6, w1 - 2.6
        with k.at(*at(canal, 0), 0, a + PI / 2):
            # (Clear of its kerbs: corners hidden in them would make it black.)
            k.box(w0 + 0.63, w1 - 0.63, -2.27, 2.27, z - 0.8, water + k.by(0, 0.3, 2.2), WATER)
            if not k.far:
                for g in (-1, 1):
                    k.box(w0 - 0.7, w1 + 0.7, *sorted((g * 2.3, g * 3.5)), z - 0.6, water + 0.7, STONE, DECK)
                    k.box(*sorted(((w0 if g < 0 else w1) - 0.6, (w0 if g < 0 else w1) + 0.6)), -2.35, 2.35, z - 0.6, water + 0.5, STONE)
            if k.near:
                for i in range(7):
                    # Blocks that stand in it, blades along its upper side.
                    x = lerp(w0 + 6, w1 - 6, i / 6)
                    k.box(x - 0.8, x + 0.8, -1.2 + 0.5 * (i % 3), 0.2 + 0.5 * (i % 3), z - 0.5, water + 0.9 + 0.5 * (i % 2), STONE)
                    k.box(x + 4.0, x + 4.7, -4.6, -3.3, z, water + 3.4, STONE)
                    k.box(x + 4.2, x + 4.5, -3.36, -3.2, water + 1.6, water + 2.9, LAMP)
        for n in range(4) if not k.far else ():
            with k.at(turn=n * PI / 2):
                for i in range(k.by(12, 4, 0)):
                    # Against the cut sides of the hill, blades as high as it is there.
                    x = lerp(-48, 48, i / k.by(11, 3, 1))
                    c, d = [(x, -50.7), (50.7, x), (-x, 50.7), (-50.7, -x)][n]
                    k.box(x - 0.7, x + 0.7, -52.0, -50.3, z - 0.6, f(c, d) + 0.5, STONE)
    # The walls that hold the terraces: along each edge, broken off here and there.
    if not k.far:
        with laid(k):
            for n in range(1, 8):
                pts = []
                for i in range(61):
                    w = lerp(-72, 72, i / 60)
                    q = (n - 0.10) * wide - 62
                    for _ in range(4):
                        q = (n - 0.10) * wide - 62 - bend(n - 0.10, w)
                    c = at(q, w)
                    ok = lies(*c, 0.8) and not dig(*c) and abs(w - 7) > 3.2 and math.sin(n * 2.1 + i * 0.31) > -0.86
                    if ok:
                        pts.append(c)
                    if (not ok or i == 60) and len(pts) > 3:
                        top = z + 0.9 + rise * n * 0.86
                        way(k, pts[:: k.by(3, 8, 1)] + ([pts[-1]] if (len(pts) - 1) % k.by(3, 8, 1) else []), 1.1, lambda x, y: top, STONE, 0.9 + 0.3 * (n % 2), 4.6)
                        pts = []
                    elif not ok:
                        pts = []
    # The stair that climbs them all; paths along three terraces.
    ruin = (25.0, 24.0)
    q0, q1 = [q for q in range(-70, 71) if lies(*at(q, 7), 0.6)][0], [q for q in range(-70, 71) if lies(*at(q, 7), 0.6)][-1]
    paths = [[at(q, 7) for q in (q0, lerp(q0, q1, 0.5), q1)]]
    for n, off in ((0.45, 0), (2.4, 2), (3.45, -1), (5.4, 1)):
        q = [at(n * wide - 62 - bend(n, w) + off * math.sin(w * 0.08), w) for w in range(-72, 73, 9)]
        q = [c for c in q if lies(*c, 1.4)]
        if len(q) > 2:
            paths.append(q)
    g = lambda x, y: max(f(x, y), water + 0.8) if dig(x, y) else f(x, y)
    if not k.far:
        with laid(k):
            for i, q in enumerate(paths):
                pts = curve_(q, max(4, round(sum(math.dist(c, d) for c, d in zip(q, q[1:])) / k.by(2.6 if i == 0 else 4.2, 9, 9))))
                way(k, pts, 4.0 if i == 0 else 2.4, g, DECK, 0.26, 1.4)
                for j, (x, y) in enumerate(pts) if k.near else ():
                    if j % 5 == 2:
                        k.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, g(x, y), g(x, y) + 1.5, STONE)
                        k.box(x - 0.28, x + 0.28, y - 0.28, y + 0.28, g(x, y) + 1.4, g(x, y) + 1.75, LAMP)
    # The fort: a square of broken walls, the stub of its tower, slabs that have come down, a floor of old paving.
    e = f(*ruin)
    with laid(k), k.at(*ruin, 0, a - 0.22):
        if k.far:
            k.loft([(rect(-11, 11, -10, 10), e - 4), (rect(-10, 9, -9, 9), e + 8)], PIERS, DECK, STONE)
        else:
            k.box(-10.4, 10.4, -9.4, 9.4, e - 5, e + 0.5, STONE, DECK)
            ragged(k, (-11, -10), (11, -10), e, (9.0, 7.6, 8.2, 4.0, 1.2, 1.0, 3.6, 5.2), holes=((2.4, 3.4, 2.6, 1.3), (7.6, 2.0, 1.2, 1.2), (18.4, 1.4, 1.8, 1.1)), low=5)
            ragged(k, (11, -10), (11, 10), e, (5.2, 6.6, 6.0, 7.4, 3.0, 3.4), holes=((3.4, 2.6, 2.8, 1.3), (9.4, 3.2, 2.8, 1.3)), low=5)
            ragged(k, (11, 10), (-11, 10), e, (3.4, 1.6, 0.9, 2.4, 6.4, 9.4, 10.2), holes=((14.6, 3.6, 2.8, 1.3),), low=5)
            ragged(k, (-11, 10), (-11, -10), e, (10.2, 8.8, 9.6, 5.4, 6.2, 9.0), holes=((3.2, 3.4, 2.8, 1.3), (14.6, 3.0, 2.4, 1.3)), low=5)
            k.loft([(rect(-13.0, -4.6, 2.6, 12.0), e - 5), (rect(-12.2, -5.2, 3.2, 11.2), e + 10.6)], PIERS, UNDER, STONE)
            k.loft([(rect(-12.2, -10.4, 3.2, 11.2), e + 10.2), (rect(-12.0, -10.6, 3.4, 8.0), e + 13.6)], STONE)
        if k.near:
            for x, y, t, l, h in ((2.0, -5.0, 0.5, 6.4, 2.6), (6.0, 4.4, 2.2, 5.2, 2.0), (-1.5, 13.6, 1.2, 6.0, 2.4), (14.0, -3.0, 0.2, 5.0, 1.6)):
                # Slabs fallen askew.
                c, d = math.cos(t) * l / 2, math.sin(t) * l / 2
                k.bar((x - c, y - d, e - 0.6), (x + c, y + d, e + h), 3.0, 0.8, STONE, DECK)
            for x, y in ((-4, -4), (2, -1), (4, 4), (-2, 5)):
                k.loft([(square(x, y, 1.5), e), (square(x + 0.2, y, 1.2), e + r.uniform(1.6, 6.4))], PIERS)
            for i in range(12):
                # Green on its heads.
                t = r.uniform(0, 1)
                x, y = ((lerp(-11, 11, t), -9.2), (10.2, lerp(-10, 10, t)), (lerp(-11, 11, t), 9.2))[i % 3]
                lump(k, x, y, e - 0.4, e + r.uniform(1.6, 4.4), r.uniform(1.0, 1.9), 5, r)
    # The wood: thick, but for the clearings.
    clear = ((ruin, 14.0), ((-28.0, -31.0), 8.5), ((-20.0, 35.0), 7.5), ((36.0, -22.0), 7.0))
    free = lambda x, y, m: abs(along(x, y) - canal) > 4.2 + 0.4 * m and all(near_line(q, x, y) > (2.3 if i == 0 else 1.4) + 0.45 * m for i, q in enumerate(paths)) and all(math.hypot(x - c[0], y - c[1]) > d + 0.4 * m for c, d in clear)
    if k.far:
        with laid(k):
            for x, y, q in ((-38, 4, 11), (-14, 14, 11), (6, 38, 11), (-38, 38, 9), (12, -10, 11), (40, 2, 9), (12, -39, 11), (-8, -38, 9), (40, -41, 9)):
                k.loft([(ring(x, y, q, 3, x), f(x, y) - 1), (ring(x, y, q * 0.7, 3, x), f(x, y) + 9.5)], SHELL)
        return
    spots = [(ruin[0] + 1.5, ruin[1] - 1.0, 2.6)]
    for n, lo, hi in ((k.by(76, 48, 0), 3.2, 4.4), (k.by(60, 30, 0), 2.2, 3.1), (k.by(40, 0, 0), 1.5, 2.1)):
        got = 0
        for _ in range(6000):
            if got >= n:
                break
            x, y, q = r.uniform(-49.4, 49.4), r.uniform(-49.4, 49.4), r.uniform(lo, hi)
            if max(abs(x), abs(y)) + 1.25 * q < 54.2 and free(x, y, q) and all(math.hypot(x - c, y - d) > 0.76 * (q + w) for c, d, w in spots):
                spots.append((x, y, q))
                got += 1
    with laid(k):
        for i, (x, y, q) in enumerate(spots):
            # (Spruces keep together, on the upper terraces and along the walls.)
            if math.sin(x * 0.09 + 1.2) + math.sin(y * 0.11 - 0.6) > 0.35 and i:
                spruce(k, x, y, f(x, y), q * 0.86, min(q * 3.6, 93.5 - f(x, y)), r)
            else:
                tree(k, x, y, f(x, y), q, r)
        if k.near:
            for (cx, cy), d in clear[1:]:
                for i in range(5):
                    # In each clearing seats round nothing much: blocks.
                    t = TAU * i / 5 + cx
                    x, y = cx + 0.55 * d * math.cos(t), cy + 0.55 * d * math.sin(t)
                    with k.at(x, y, f(x, y), t):
                        k.box(-0.6, 0.6, -1.3, 1.3, -0.6, 0.55, STONE)
    enough(k, 13400)


# ---- Towers ----

def seat(k, tall, s, half, top, z, count=4, open_=(), cells=True):
    """The foot of a tower, as all of béton have it; its roof kept free."""
    foot(k, tall, s, half, top, z, near=top, count=count, open_=open_, cells=cells)


def deckhouse(k, r0, r1, z0, z1, n, turn, s, lit_=True):
    """A lit deck of a watch: glass that leans out under a thick lid, blades before it. r0: at its foot; r1: its lid."""
    a, b, c = ring(0, 0, r0, n, turn), ring(0, 0, r1 - 1.2, n, turn), ring(0, 0, r1, n, turn)
    if k.far:
        return
    with k.heap("add"):
        k.loft([(a, z0 - 0.5), (b, z1 - 1.4)], BANDS, ROOF, STONE)
    with laid(k):
        k.loft([(ring(0, 0, r0 + 1.3, n, turn), z0 - 1.0), (ring(0, 0, r0 + 1.3, n, turn), z0 + 1.1)], STONE, DECK)
        k.loft([(c, z1 - 1.8), (ring(0, 0, r1 + 0.4, n, turn), z1 - 0.9), (ring(0, 0, r1 - 0.6, n, turn), z1 + 0.6)], STONE, ROOF, PLATES)
        if not k.near:
            return
        for i in range(n):
            (x0, y0), (x1, y1), (u0, v0), (u1, v1) = a[i], a[(i + 1) % n], b[i], b[(i + 1) % n]
            m = max(2, round(math.dist(a[i], a[(i + 1) % n]) / 3.6))
            for j in range(m):
                t = j / m
                k.bar((lerp(x0, x1, t), lerp(y0, y1, t), z0), (lerp(u0, u1, t), lerp(v0, v1, t), z1 - 1.2), 0.55 if j else 1.1, 0.8 if j else 1.3, STONE)
            if lit_:
                with k.wall(a[i], a[(i + 1) % n]):
                    l = math.dist(a[i], a[(i + 1) % n])
                    k.box(0.6, l - 0.6, z0 + 1.1, z0 + 1.45, 0.2, 0.75, LAMP)


def dish(k, x, y, z, r, turn, up=0.7, mat=STONE):
    """An ear turned to the sky: a shallow bowl on a yoke."""
    if k.far:
        return
    n = k.by(14, 6, 4)
    with laid(k), k.at(x, y, z, turn):
        k.loft([(square(0, 0, r * 0.7), -SINK), (square(0, 0, r * 0.34), r * 0.8)], STONE)
        with k.frame(Matrix.Translation((0, 0, r * 0.95)) @ Matrix.Rotation(up, 4, "Y")):
            prof = [(0, 0.0), (r * 0.5, r * 0.10), (r, r * 0.42), (r * 0.94, r * 0.44), (r * 0.46, r * 0.16), (0, r * 0.08)] if k.near else [(0, 0.0), (r, r * 0.42), (0, r * 0.14)]
            k.lathe(prof, n, mat, flags=(1,))
            if k.near:
                for i in range(3):
                    a = TAU * i / 3
                    k.bar((r * 0.8 * math.cos(a), r * 0.8 * math.sin(a), r * 0.34), (0, 0, r * 0.86), 0.12, 0.12, TRIM)
                k.box(-0.35, 0.35, -0.35, 0.35, r * 0.74, r * 0.98, MACHINE)


def vigie(k, p, s):
    """The watch of the port: a battered stem between four raking blades, lit decks one over another, each drawn in from the one
    below; ears and a round eye on their roofs, a turning bar at the top."""
    z = 46.0
    seat(k, 260, s, 44.6, 39, z, 3)
    # (Foot, lid, its floor, its lid; between two decks the stem.)
    decks = ((22.0, 24.6, 88, 97), (19.4, 21.8, 114, 122.5), (16.8, 19.0, 140, 148.5), (14.4, 16.4, 165, 173), (11.8, 13.6, 188, 195.5), (9.0, 10.6, 209, 216.5))
    stem = ((26.0, z - 1), (17.4, 88), (13.6, 138), (9.6, 188), (7.6, 212), (6.2, 230))
    n, turn = 8, PI / 8
    if k.far:
        with k.heap("body"):
            k.loft([(ring(0, 0, r, 6, turn), h) for r, h in ((27, z - 1), (21, 97), (16, 160), (10, 217))], BANDS, ROOF)
            k.loft([(ring(0, 0, 7, 4), 215), (ring(0, 0, 5, 4), 234)], PIERS, ROOF)
            k.box(20, 34, -34, -18, z - 1, 76, PIERS, ROOF)
        with laid(k):
            for q, h in ((25, 88), (19.4, 140)):
                k.loft([(ring(0, 0, q - 1.6, 6, turn), h), (ring(0, 0, q, 6, turn), h + 9)], STONE, ROOF, STONE)
        return k.mast(0, 0, 233, 1.0, 26)
    with k.heap("add"):
        k.loft([(ring(0, 0, r, n, turn), h) for r, h in stem], PIERS, ROOF)
    for i, (r0, r1, z0, z1) in enumerate(decks):
        deckhouse(k, r0, r1, z0, z1, n, turn, s + i)
    if k.near:
        with laid(k):
            for i, ((_, r1, _, z1), (r2, _, z2, _)) in enumerate(zip(decks, decks[1:])):
                # Between two decks: brackets under the upper one, a rail on the roof of the lower, a line of light.
                for j in range(8):
                    a = turn + TAU * j / 8
                    e = next(lerp(a[0], b[0], (z2 - a[1]) / (b[1] - a[1])) for a, b in zip(stem, stem[1:]) if z2 <= b[1])
                    radial(k, [(e - 3, z2 - 3.6), (e + 0.6, z2 - 3.6), (r2 + 0.9, z2 - 0.9), (e - 3, z2 - 0.9)], a, 1.3)
                k.hoop([(r1 - 1.5, z1 + 0.5), (r1 - 1.1, z1 + 0.5), (r1 - 1.1, z1 + 1.6), (r1 - 1.5, z1 + 1.6)], 8, STONE, (0, 0), (turn, turn + TAU - 0.001))
                for j in range(4):
                    a = turn + TAU * (j + 0.5 + 0.25 * (i % 2)) / 4
                    q = r1 - 3.4
                    if i < 3 and (j + i) % 2 == 0:
                        dish(k, q * math.cos(a), q * math.sin(a), z1 + 0.6, 3.3 - 0.5 * i, a, 0.9)
                        continue
                    with k.at(q * math.cos(a), q * math.sin(a), z1, a):
                        if (i + j) % 3 == 0:
                            k.box(-1.1, 1.1, -1.7, 1.7, 0.4, 2.6, MACHINE, ROOF)
                        elif (i + j) % 3 == 1:
                            k.lathe([(0, 0.4), (1.0, 0.4), (1.0, 2.4), (0, 3.0)], 7, STONE, flags=(0, 1, 0))
                        else:
                            k.box(-0.12, 0.12, -0.12, 0.12, 0.4, 5.4, TRIM)
            for g in range(8):
                a = turn + TAU * (g + 0.5) / 8
                for z0, z1, r0, r1 in ((52, 84, 23.6, 17.2),):
                    # Up the lowest length: slots of light.
                    k.bar((r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), 0.7, 0.5, LAMP if g % 2 else UNDER)
    # Four blades that lean on it, let go one after the other.
    for i, h in enumerate((160, 122, 184, 98)):
        e = lambda y: next((lerp(a[0], b[0], (y - a[1]) / (b[1] - a[1])) for a, b in zip(stem, stem[1:]) if y <= b[1]), 6)
        o = [(8, z - 0.4), (45.5, z - 0.4), (43.5, z + 9), (max(27.0, e(h * 0.6 + 40) + 7), 100 if h > 110 else 88), (e(h) + 4.6, h - 3), (e(h) + 4.6, h), (6, h)]
        blade(k, o, 3.2, i * PI / 2 + PI / 4)
        if k.near:
            blade(k, [(24, z - 0.3), (49, z - 0.3), (48, z + 4), (24, z + 5)], 6.0, i * PI / 2 + PI / 4)
    pipes(k, 0, 24.8, 9, 8, z - 6, 134, 0, 0.8)
    # The foot: halls for the crews, their steps; ears, the round eye.
    tier(k, rect(13, 36, -36, -17), z, rect(14.4, 34.6, -34.6, -18.4), z + 21, 7.6, 7.6, 1.9, 3, s + 21, cap=2)
    tier(k, rect(17, 32, -32, -21), z + 21, rect(18, 31, -31, -22), z + 29, 7, 7, 1.5, 1, s + 24, cap=1.6, middle=0)
    tier(k, rect(-36, -15, 17, 36), z, rect(-34.8, -16.2, 18.2, 34.8), z + 13, 7.6, 7.6, 1.9, 3, s + 27, cap=1.8)
    dish(k, -26, 26.4, z + 13.4, 6.0, 2.2, 0.75)
    dish(k, -28, -28, z, 8.0, 3.8, 0.6)
    dish(k, 24.5, -26.5, z + 29.4, 3.8, -0.9, 0.8)
    if k.near:
        roofs(k, (14, 36, 14, 36), z, 7, s + 31, 5)
        roofs(k, (-37, -14, -18, -8), z, 6, s + 32, 4)
    with k.heap("add"):
        k.loft([(ring(0, 0, 6.9, 8, turn), 229), (ring(0, 0, 5.4, 8, turn), 234)], STONE, ROOF)
    with laid(k):
        k.lathe([(3.4 * math.sin(PI * i / 6) if 0 < i < 6 else 0, 235.4 - 3.4 * math.cos(PI * i / 6)) for i in range(7)] if k.near else [(0, 232), (3.4, 235.4), (0, 238.8)], k.by(14, 6, 4), STONE, flags=(1,))
        if k.near:
            # The bar that turns.
            k.loft([(square(0, 0, 1.4), 238.4), (square(0, 0, 0.8), 242.6)], TRIM)
            with k.at(0, 0, 0, 0.7):
                k.box(-5.2, 5.2, -0.4, 0.4, 242.4, 244.4, STONE)
                k.box(-5.0, 5.0, 0.35, 0.6, 242.7, 244.1, MACHINE)
                k.box(-1.2, 1.2, -1.4, -0.3, 242.6, 243.8, MACHINE)
            for x, y, h in ((4.2, 1.2, 246), (-3.8, 2.4, 243), (-1.0, -4.4, 240)):
                k.mast(x, y, 233.6, 0.18, h - 233.6, 4)
    with laid(k):
        k.mast(0, 0, 242, 0.42, 17.4, 5)


def cooler(k, x, y, a, w, b, z, h, waist=0.72, ribs=24):
    """A tower that cools: widest on its leaning legs, a waist high up, hardly wider at its mouth; open."""
    n = k.by(36, 12, 7)
    q = lambda t: w * math.sqrt(1 + ((t - waist) / waist) ** 2 * ((a / w) ** 2 - 1)) if t < waist else lerp(w, b, ((t - waist) / (1 - waist)) ** 1.6)
    steps = k.by(8, 4, 2)
    low = 0.0 if k.far else 0.055
    ts = [low + (1 - low) * i / steps for i in range(steps + 1)]
    if k.far:
        ts = [0.0, waist, 1.0]
    out = [(q(t), z + h * t - (1 if k.far else 0)) for t in ts]
    with k.heap("body" if k.far else "add"):
        if k.far:
            return k.lathe([(0, z - 1)] + out + [(0, z + h - 5)], n, [STONE, STONE, STONE, UNDER], (x, y), flags=(0, 1, 1, 0))
        k.lathe([(0, z - 0.5), (a * 0.86, z - 0.5), (a * 0.84, z + h * low)] + out[:1] + out[1:] + [(b - 1.6, z + h), (w - 2.0, z + h * waist), (w - 1.2, z + h * 0.45), (0, z + h * 0.45)], n, [STONE, BANDS, STONE] + [STONE] * steps + [STONE, STONE, STONE, UNDER], (x, y), flags=(0, 1, 0) + (1,) * steps + (0, 1, 1, 0))
    with laid(k), k.at(x, y):
        m = k.by(ribs, 0, 0)
        for i in range(m):
            for g in (-1, 1):
                # Its legs, crossed.
                u, v = TAU * (i + 0.5) / m, TAU * (i + 0.5 + 0.5 * g) / m
                k.bar(((a + 2.4) * math.cos(u), (a + 2.4) * math.sin(u), z - 0.4), (out[0][0] * math.cos(v), out[0][0] * math.sin(v), out[0][1] + 0.8), 1.1, 1.4, STONE)
            u = TAU * (i + 0.5) / m
            # Ribs up its skin.
            radial(k, [(e + 0.9, h_) for e, h_ in out[::2]] + [(e - 0.8, h_) for e, h_ in reversed(out[::2])], u, 0.8)
        e = out[0]
        k.hoop([(e[0] - 1.0, e[1] - 0.6), (e[0] + 1.6, e[1] - 0.6), (e[0] + 1.2, e[1] + 2.2), (e[0] - 1.0, e[1] + 2.2)], n, STONE)
        k.hoop([(b - 1.7, z + h - 1.6), (b + 1.0, z + h - 1.6), (b + 1.0, z + h + 0.6), (b - 1.7, z + h + 0.6)], n, STONE)
        if k.near:
            k.hoop([(a + 3.2, z - 0.3), (a + 4.4, z - 0.3), (a + 4.4, z + 2.0), (a + 3.2, z + 2.0)], n, STONE)
            t = 0.34
            k.hoop([(q(t) - 0.6, z + h * t), (q(t) + 1.1, z + h * t), (q(t) + 1.1, z + h * t + 0.9), (q(t) - 0.6, z + h * t + 0.9)], n, STONE)
            for i in range(12):
                u = TAU * i / 12
                with k.at(turn=u):
                    k.box(b + 0.7, b + 1.3, -0.4, 0.4, z + h - 0.3, z + h + 0.9, LAMP)


def centrale(k, p, s):
    """A power house: two cooling towers of unequal height; the reactor under its dome in a battered keep; a long hall for the
    turbines between leaning buttresses, a stack, a yard of frames, pipes as thick as houses."""
    z = 42.0
    seat(k, 230, s, 119.6, 111, z, 6)
    cooler(k, 58, 54, 45, 26.5, 28.4, z, 172)
    cooler(k, -58, 62, 38, 22.5, 24.2, z, 128, ribs=18)
    # The keep of the reactor: two steps, buttresses, the drum and its dome.
    c, dome = (-46.0, -34.0), 118.0
    if k.far:
        with laid(k):
            k.loft([(square(*c, 84), z - 1), (square(*c, 68), z + 34)], PIERS, ROOF)
            k.loft([(ring(*c, 28, 8), z + 33), (ring(*c, 27, 8), dome), (ring(*c, 15, 8), dome + 18)], STONE, STONE)
            k.loft([(rect(22, 104, -94, -44), z - 1), (rect(25, 101, -88, -50), z + 44)], BANDS, ROOF)
            return k.loft([(ring(92, -20, 7, 4), z - 1), (ring(92, -20, 4, 4), 204)], PIERS, ROOF)
    tier(k, square(*c, 84), z, square(*c, 72), z + 22, 12, 10, 3.2, 4, s + 5, blind=(1, 3), cap=3)
    tier(k, square(*c, 68), z + 22, square(*c, 61), z + 40, 11, 9, 2.6, 2, s + 8, cap=2.6, middle=0)
    n = k.by(32, 14, 0)
    m = k.by(6, 3, 0)
    with k.heap("add"):
        k.lathe([(0, z + 39), (28, z + 39), (26.8, dome)] + [(26.8 * math.cos(PI / 2 * i / m), dome + 23 * math.sin(PI / 2 * i / m)) for i in range(1, m)] + [(0, dome + 23)], n, [STONE, PIERS] + [STONE] * m, c, flags=(0, 1) + (1,) * m)
    with laid(k), k.at(*c):
        for i in range(k.by(16, 8, 0)):
            t = TAU * (i + 0.5) / k.by(16, 8, 1)
            radial(k, [(25, z + 39.6), (32.4, z + 39.6), (31.6, z + 46), (28.6, dome - 3), (28.6, dome + 2.4), (25.4, dome + 2.4)], t, 1.8)
            if k.near and i % 2 == 0:
                for j in range(4):
                    a, b = PI / 2 * j / 4.6, PI / 2 * (j + 1) / 4.6
                    k.bar((27.0 * math.cos(a) * math.cos(t), 27.0 * math.cos(a) * math.sin(t), dome + 23.1 * math.sin(a)), (27.0 * math.cos(b) * math.cos(t), 27.0 * math.cos(b) * math.sin(t), dome + 23.1 * math.sin(b)), 1.1, 1.0, STONE)
        if k.near:
            for h in (z + 56, dome - 1):
                k.hoop([(26.4, h), (29.6, h), (29.6, h + 1.8), (26.4, h + 1.8)], n, STONE)
            k.hoop([(27.2, z + 44), (27.9, z + 44), (27.7, z + 45), (27.2, z + 45)], n, LAMP)
        k.lathe([(0, dome + 21), (5.4, dome + 21), (4.8, dome + 27), (0, dome + 27)], k.by(12, 6, 4), [STONE, BANDS, STONE], flags=(0, 1, 0))
    for g in (-1, 1):
        for t in range(4):
            with k.at(*c, 0, t * PI / 2):
                blade(k, [(24, z - 0.4), (47.5, z - 0.4), (45, z + 8), (34.6, z + 38), (24, z + 38)], 4.0, 0, (0, g * 19))
    pipes(k, c[0] + 34, c[1] - 30, 13, 11, z - 2, z + 62, 0.0, 0.86)
    # The turbines.
    x0, x1, y = 20.0, 105.0, -69.0
    with k.heap("add"), section(k):
        k.plate([(y - 24, z - 0.5), (y + 24, z - 0.5), (y + 20, z + 34), (y + 9, z + 43), (y - 9, z + 43), (y - 20, z + 34)], x0, x1, BANDS, STONE, None, ROOF)
        k.plate([(y - 8, z + 42), (y + 8, z + 42), (y + 6.4, z + 50), (y - 6.4, z + 50)], x0 + 9, x1 - 9, BANDS, STONE, None, ROOF)
    with laid(k):
        for i in range(k.by(13, 5, 0)):
            x, w = lerp(x0 + 1.2, x1 - 1.2, i / k.by(12, 4, 1)), 2.6 if i % 3 == 0 else 1.6
            for g in (-1, 1):
                with section(k):
                    k.plate([(y + g * 22, z - 0.3), (y + g * 28.4, z - 0.3), (y + g * 28.4, z + 5), (y + g * 21.8, z + 36), (y + g * 9, z + 46), (y + g * 9, z + 42), (y + g * 18.6, z + 33)], x - w / 2, x + w / 2, STONE, STONE)
        if k.near:
            for i in range(12):
                x = lerp(x0 + 1.2, x1 - 1.2, (i + 0.5) / 12)
                for g in (-1, 1):
                    with section(k):
                        for h in (11.0, 22.0):
                            q = 24 - 4 * h / 34
                            k.plate([(y + g * (q - 1), z + h), (y + g * (q + 1.6), z + h), (y + g * (q + 1.6), z + h + 1.2), (y + g * (q - 1), z + h + 1.2)], x - 2.8, x + 2.8, STONE, STONE)
                if i % 2 == 0:
                    k.box(x - 2.4, x + 2.4, y - 4, y + 4, z + 49.8, z + 53, MACHINE, ROOF)
            with k.wall((x0, y + 24), (x0, y - 24)):
                gate(k, 14, 34, z, z + 15, 0.3)
                for i in range(5):
                    k.box(12 + 6 * i - 0.6, 12 + 6 * i + 0.6, z + 18, z + 40 - 2.4 * abs(i - 2), -0.6, 2.0, STONE)
            with k.wall((x1, y - 24), (x1, y + 24)):
                thrown(k, 15, 33, z + 17, z + 28, 5.0, lip=1.2, deep=2.4)
                for i in range(7):
                    k.box(6 + 6 * i - 0.6, 6 + 6 * i + 0.6, z, z + 32, -1.6, 1.8, STONE)
    # The stack.
    with laid(k):
        k.lathe([(0, z - 0.4), (8.4, z - 0.4), (7.0, z + 14), (5.6, z + 15), (3.9, 206), (3.0, 206), (3.0, 203), (0, 203)] if k.near else [(0, z - 0.4), (7.6, z - 0.4), (3.8, 206), (0, 206)], k.by(16, 7, 4), [STONE, PIERS, STONE, PIERS, STONE, STONE, UNDER] if k.near else [STONE, PIERS, UNDER], (94, -18), flags=(0, 1, 0, 1, 0, 1, 0) if k.near else (0, 1, 0))
    ledges(k, 5.4, 4.0, 74, 196, 30, k.by(14, 7, 4), 1.6, (94, -18), 1.2)
    if k.near:
        for i in range(4):
            with laid(k), k.at(94, -18, 0, TAU * i / 4):
                k.box(4.0, 4.8, -0.5, 0.5, 199, 200.6, LAMP)
        # The great pipes: from the keep to the turbines, from them to the towers.
        for i in range(3):
            k_ = 6.4 * i
            with laid(k):
                k.pipe([(-8, -52 - k_, z + 14), (8, -52 - k_, z + 14), (8, -52 - k_, z + 9), (22, -52 - k_, z + 9)], 2.0, 9, (STONE, TRIM, MACHINE)[i])
        with laid(k):
            for i in range(2):
                k.pipe([(38 + 9 * i, -44, z + 3.6), (38 + 9 * i, -26, z + 3.6), (45 + 9 * i, -8, z + 3.6), (45 + 9 * i, 14, z + 3.6)], 3.0, 10, STONE)
                k.pipe([(28 - 7 * i, -46, z + 3.4), (28 - 7 * i, 14 + 7 * i, z + 3.4), (-10, 30 + 7 * i, z + 3.4), (-22, 36 + 7 * i, z + 3.4)], 2.6, 10, STONE if i else TRIM)
            for x, y_ in ((38, -32), (47, -32), (45, 4), (54, 4), (28, -20), (21, -20), (28, 4), (21, 4), (8, 25)):
                k.box(x - 3.6, x + 3.6, y_ - 0.9, y_ + 0.9, z - 0.3, z + 3.0, STONE)
        # The yard of frames.
        with laid(k):
            for i in range(5):
                x = 62 + 9.6 * i
                if i == 3:
                    continue
                for y_ in (-34, -14):
                    k.loft([(square(x, y_, 1.6), z - 0.3), (square(x, y_, 0.8), z + 15)], STONE)
                k.box(x - 0.5, x + 0.5, -34.6, -13.4, z + 13, z + 14.4, TRIM)
                for j in range(3):
                    k.box(x - 1.6, x + 1.6, -31 + 6 * j, -27.6 + 6 * j, z - 0.2, z + 4.2, MACHINE)
                    k.lathe([(0, z + 4), (0.5, z + 4), (0.5, z + 7.6), (0, z + 7.6)], 5, TRIM, (x, -29.3 + 6 * j), flags=(0, 1, 0))
            for q, h in (((-104, -88, 0, 14), 9), ((-104, -78, -104, -88), 14), ((-68, -30, -106, -90), 10), ((-20, 6, -106, -88), 16), ((-8, 8, 84, 104), 12), ((96, 107, 6, 20), 11), ((-106, -98, 20, 40), 7)):
                house(k, q, z, h, s + int(q[0]), BANDS if h > 9 else PIERS)
        tank(k, -2, 60, 13, z, 8, 14, 1.0)
        for i in range(4):
            vat(k, -98 + 0.5 * i, -66 + 13.6 * i, 5.0, z, 15 - 2 * (i % 2), PIERS if i % 2 else MACHINE, 0, True, TRIM, i)
        lamps(k, (-86, -80), (-20, -80), z, 13, 2.4)
        lamps(k, (12, 40), (12, 100), z, 12, 2.4)
    enough(k, 9500)


def chimney(k, x, y, r, z, h, s, wall=PIERS, belts=5, turn=0.0):
    """A stack that thins from its foot: belts, a ladder in its cage, lights under its lip."""
    a, b = r, r * 0.6
    n = k.by(16, 7, 5)
    q = lambda e: lerp(a, b, ((e - z) / (h - z)) ** 0.85)
    if k.far:
        with laid(k):
            return k.loft([(ring(x, y, a, 4), z - 1), (ring(x, y, b * 1.1, 4), h)], wall, UNDER, STONE)
    with laid(k):
        if not k.near:
            k.lathe([(0, z - 1), (a, z - 1), (q((z + h) / 2), (z + h) / 2), (b, h), (0, h)], n, [STONE, wall, wall, UNDER], (x, y), flags=(0, 1, 1, 0))
            return
        m = 5
        k.lathe([(0, z - 1), (a * 1.25, z - 1), (a * 1.2, z + 7), (q(z + 8), z + 9)] + [(q(lerp(z + 9, h - 4, i / m)), lerp(z + 9, h - 4, i / m)) for i in range(1, m + 1)] + [(b + 0.7, h - 3), (b + 0.7, h), (b - 0.8, h), (b - 1.0, h - 5), (0, h - 5)], n, [STONE, STONE, STONE] + [wall if i in (0, 3) else STONE for i in range(m)] + [STONE, STONE, STONE, UNDER, UNDER], (x, y), flags=(0, 1, 0) + (1,) * m + (1, 1, 0, 1, 0))
        for i in range(belts):
            e = lerp(z + 24, h - 14, i / max(1, belts - 1))
            w = q(e)
            if i % 2:
                k.hoop([(w - 0.6, e), (w + 0.6, e), (w + 0.6, e + 1.4), (w - 0.6, e + 1.4)], n, TRIM, (x, y))
            else:
                k.hoop([(w - 0.6, e - 1.6), (w + 1.9, e), (w + 1.9, e + 0.8), (w - 0.6, e + 0.8)], n, STONE, (x, y))
                k.hoop([(w + 1.7, e + 0.7), (w + 1.9, e + 0.7), (w + 1.9, e + 2.0), (w + 1.7, e + 2.0)], 10, TRIM, (x, y))
        with k.at(x, y, 0, turn):
            for g in (-0.45, 0.45):
                k.bar((q(z + 9) + 0.5, g, z + 9), (q(h - 6) + 0.5, g, h - 6), 0.2, 0.2, TRIM)
            j = z + 12.0
            while j < h - 8:
                k.box(q(j) - 0.1, q(j) + 1.3, -0.75, 0.75, j, j + 0.5, TRIM)
                j += 15.0
        for i in range(5):
            with k.at(x, y, 0, TAU * i / 5 + turn):
                k.box(b + 0.6, b + 1.0, -0.4, 0.4, h - 2.4, h - 1.2, LAMP)


def cheminees(k, p, s):
    """The works: seven stacks in a bundle over a battered furnace house, none as high as another, belted together; ducts that
    climb into them, hoppers, conveyors, a crown of ledges."""
    z = 50.0
    seat(k, 420, s, 54.6, 48, z, 4)
    stacks = ((-9, 6, 11.4, 408), (13, 13, 9.8, 338), (8, -11, 10.0, 286), (-14, -13, 8.6, 232), (-27, 9, 7.8, 184), (28, 0, 7.4, 156), (-3, 27, 7.4, 206))
    if k.far:
        with k.heap("body"):
            k.loft([(rect(-40, 41, -30, 38), z - 1), (rect(-33, 34, -22, 32), 100)], PIERS, ROOF)
        for i, (x, y, r, h) in enumerate(stacks):
            chimney(k, x, y, r * 1.1, 98, h, s, PIERS if i in (2, 4) else STONE)
        return
    # The furnace house: two steps, cells on two sides, ribs on two.
    tier(k, rect(-41, 42, -31, 39), z, rect(-37.4, 38.4, -27.4, 35.4), 80, 9.4, 9, 2.6, 4, s + 3, blind=(1, 3), cap=3)
    tier(k, rect(-34, 35, -24, 32), 80, rect(-31.4, 32.4, -21.4, 29.4), 102, 8.6, 6.6, 2.2, 3, s + 6, cap=2.6, middle=0)
    for t, (e, f, xs) in enumerate(((31, 24, (-30, -10, 12, 32)), (42, 34, (-22, 0, 22)), (39, 31, (-32, -12, 10, 30)), (41, 33, (-26, -4, 18)))):
        for x in xs if k.near else xs[::2]:
            with k.at(turn=(t - 1) * PI / 2):
                blade(k, [(f - 6, z - 0.4), (e + 7.4, z - 0.4), (e + 6.4, z + 5), (f + 2.0, 98), (f + 1.4, 104), (f - 6, 104)], 2.6 if x % 4 else 1.8, 0, (0, x))
    for i, (x, y, r, h) in enumerate(stacks):
        chimney(k, x, y, r, 101, h, s + i, PIERS if i in (2, 4) else STONE, (9, 7, 7, 5, 4, 3, 5)[i], 0.8 * i)
    q = lambda i, e: lerp(stacks[i][2], stacks[i][2] * 0.6, max(0.0, (e - 101) / (stacks[i][3] - 101)) ** 0.85)
    with laid(k):
        for i, j, hs in ((0, 1, (134, 178, 222, 266, 310)), (0, 2, (156, 200, 244, 276)), (1, 2, (145, 189, 233)), (0, 3, (128, 172, 216)), (0, 4, (140, 172)), (1, 5, (124, 146)), (0, 6, (150, 192)), (1, 6, (128, 170)), (2, 3, (138, 186))):
            (x0, y0, _, _), (x1, y1, _, _) = stacks[i], stacks[j]
            for n, e in enumerate(hs if k.near else hs[1::3]):
                # What straps them together: a bridge of rods, or a slab.
                if n % 2 == 0 or not k.near:
                    k.bar((x0, y0, e), (x1, y1, e), 3.0, 1.6, STONE, DECK)
                else:
                    for g in (0.0, 5.0):
                        k.bar((x0, y0, e + g), (x1, y1, e + g), 1.0, 0.8, TRIM)
                    k.bar((x0, y0, e), (x1, y1, e + 5), 0.6, 0.6, TRIM)
                    k.bar((x0, y0, e + 5), (x1, y1, e), 0.6, 0.6, TRIM)
        if k.near:
            for i, (x, y, tx, ty, h, r) in enumerate(((-22, -8, -13, -13, 128, 2.6), (22, 24, 12, 13, 136, 3.0), (20, -16, 7, -11, 142, 2.8), (-20, 25, -9, 7, 150, 3.2), (30, 14, 28, 0, 122, 2.2), (-28, 22, -27, 9, 126, 2.4))):
                # Ducts out of the roof into the stacks.
                k.pipe([(x, y, 100), (x, y, h - 8), (lerp(x, tx, 0.35), lerp(y, ty, 0.35), h), (tx, ty, h + 3)], r, 9, (TRIM, STONE, MACHINE)[i % 3])
                k.hoop([(r - 0.3, 108), (r + 0.5, 108), (r + 0.5, 109), (r - 0.3, 109)], 9, STONE, (x, y))
            for i in range(9):
                a = -28 + 7 * i
                k.box(a, a + 4.4, -20.6, -17.6, 101.6, 105.6, MACHINE, ROOF)
                k.box(a + 0.6, a + 3.8, -21.2, -20.5, 102.2, 105.0, LAMP if i % 3 == 0 else TRIM)
    # At its foot: hoppers on legs, a conveyor, tanks.
    if k.near:
        for i in range(3):
            x = -35 + 13.4 * i
            a, b = square(x, -40.4, 3.4), square(x, -40.4, 10.6)
            with laid(k):
                k.loft([(a, z + 4), (b, z + 11), (b, z + 21 + 2 * (i % 2))], [PLATES, PIERS], ROOF, STONE)
                for gx in (-4.4, 4.4):
                    for gy in (-4.4, 4.4):
                        k.box(x + gx - 0.6, x + gx + 0.6, -40.4 + gy - 0.6, -40.4 + gy + 0.6, z - 0.3, z + 12, STONE)
        with laid(k):
            k.bar((6, -40.4, z + 25), (40, -40.4, z + 4), 3.6, 3.4, BANDS, ROOF)
            k.box(-42, 7, -42.4, -38.4, z + 23.4, z + 27.0, BANDS, ROOF)
            for x in (16, 27):
                e = z + 25 - 21 * (x - 6) / 34
                k.loft([(square(x, -40.4, 2.0, 4.0), z - 0.3), (square(x, -40.4, 1.2, 3.0), e - 1)], STONE)
        for x, y, r, h in ((-45.6 + 3, 42.6, 3.6, 15), (-32, 43.6, 3.4, 12), (44, 43.0, 3.6, 18), (44.0, -30, 3.0, 11)):
            vat(k, x, y, r, z, h, MACHINE if h > 13 else STONE, 0, True, TRIM, int(h))
        house(k, (-18, 6, 41.4, 47.4), z, 7.6, s + 9)
        house(k, (14, 36, 41.4, 47.4), z, 5.6, s + 10)
    enough(k, 11200)


def bell(k, x, y, z, r):
    """A bell under its beam."""
    n = k.by(14, 6, 4)
    with laid(k):
        k.lathe([(0, z), (r, z), (r * 0.80, z + r * 0.34), (r * 0.58, z + r * 1.1), (r * 0.42, z + r * 1.6), (0, z + r * 1.75)], n, TRIM, (x, y), flags=(0, 1, 1, 1, 1))
        k.box(x - r * 0.16, x + r * 0.16, y - r * 0.16, y + r * 0.16, z + r * 1.6, z + r * 2.3, TRIM)


def campanile(k, p, s):
    """The bells of the seat of power: a square shaft between four corner piers, drawn in five times as it climbs, a slot of light up
    each side; an open room where the bells hang; over it two steps and a spire."""
    z = 56.0
    seat(k, 380, s, 39.6, 34, z, 3)
    goes = ((23.0, 21.0, z, 122), (19.0, 17.4, 122, 194), (15.6, 14.2, 194, 262))
    if k.far:
        with k.heap("body"):
            for a, b, z0, z1 in ((24.5, 21.0, z - 1, 160), (17.6, 14.8, 159, 268), (13.0, 11.8, 267, 316)):
                k.loft([(square(0, 0, 2 * a), z0), (square(0, 0, 2 * b), z1)], PIERS if z0 < 200 else BANDS, ROOF)
            return k.loft([(square(0, 0, 16), 315), (square(0, 0, 8), 346), ([(0, 0)], 379)], STONE)
    for j in range(k.by(3, 1, 0)):
        # It stands on steps.
        e = 32 - 2.0 * j
        k.box(-e, e, -e, e, z - 0.4, z + 1.3 * (j + 1) * k.by(1, 3, 1), STONE, DECK)
    for i, (a, b, z0, z1) in enumerate(goes):
        o, q = square(0, 0, 2 * a), square(0, 0, 2 * b)
        with k.heap("add"):
            k.loft([(scaled(o, 0.94), z0 - 1), (scaled(q, 0.94), z1 - 2)], BANDS, ROOF, STONE)
            for gx in (-1, 1):
                for gy in (-1, 1):
                    # The piers at its corners: they lean in with it.
                    u, v = 0.30 * a, 0.30 * b
                    k.loft([(square(gx * (a - u / 2), gy * (a - u / 2), u), z0 - 1), (square(gx * (b - v / 2), gy * (b - v / 2), v), z1 + 5 - i)], PIERS, ROOF, STONE)
        for n in range(4):
            w = on(scaled(o, 0.94), scaled(q, 0.94), z0, z1 - 2, n)
            f = lambda t: [tuple(lerp(c, d, t) for c, d in zip(w[0], w[1])), tuple(lerp(c, d, t) for c, d in zip(w[3], w[2]))]
            # On either side of the slot, uprights; the slot is lit.
            (l0, h0), (l1, h1) = f(0.20), f(0.43)
            (r0, k0), (r1, k1) = f(0.57), f(0.80)
            lattice(k, (l0, l1, h1, h0), 2, 11.0 - i, 2.0, 1.5, 3, s + 7 * i + n, 0, 3.0)
            lattice(k, (r0, r1, k1, k0), 2, 11.0 - i, 2.0, 1.5, 3, s + 7 * i + n + 3, 0, 3.0)
            m0, m1 = f(0.5)
            lit(k, (m0[0], m0[1], z0 + 3), (m1[0], m1[1], z1 - 8), 0.55 - 0.08 * i)
        with laid(k):
            for h, d in ((z1 - 3.0, 0.5), (z1 - 9.0, 0.2)):
                c = scaled_to(o, q, (h - z0) / (z1 - z0))
                k.loft([(scaled(c, 0.955), h - 1.2), (grown(c, d), h), (grown(c, d), h + 1.4 + d)], [PLATES, STONE], STONE, PLATES)
        if k.near:
            rim(k, (-b + 0.4, b - 0.4, -b + 0.4, b - 0.4), z1 - 1.0, 1.4, 0.7)
    # Buttresses at the corners, in steps, each let go at a ledge.
    for n in range(4):
        blade(k, [(18, z - 0.3), (44.5, z - 0.3), (43.5, z + 8), (31.8, 104), (31.0, 118), (28.0, 118), (25.4, 178), (25.0, 190), (18, 190)], 4.4, n * PI / 2 + PI / 4)
        if k.near:
            with laid(k), k.at(turn=n * PI / 2):
                # The door on each side, tall and narrow, its flight.
                for g in (-1, 1):
                    k.loft([(rect(*sorted((g * 3.0, g * 5.4)), -27.4, -19), z + 3), (rect(*sorted((g * 3.0, g * 4.4)), -24.0, -19), z + 25)], STONE)
                k.box(-4.8, 4.8, -24.8, -19.6, z + 23.4, z + 26.4, STONE)
                k.box(-3.0, 3.0, -22.6, -21.4, z + 3, z + 19, UNDER)
                k.box(-2.6, 2.6, -22.9, -22.5, z + 18.6, z + 19.2, LAMP)
                for i in range(5):
                    k.box(-7 + 0.5 * i, 7 - 0.5 * i, -33.4 + 1.0 * i, -26 + 0.1 * i, z - 0.2 - 0.12 * i, z + 0.75 * (i + 1) + 0.05, STONE, DECK)
                for x in (-26, -17, 17, 26):
                    k.loft([(square(x, -29.6, 2.4), z), (square(x, -29.6, 1.3), z + 9.5)], STONE)
                    k.box(x - 0.5, x + 0.5, -30.4, -30.1, z + 4.6, z + 6.6, LAMP)
                # High on the third length, a round window, blank, lit from behind.
                q = 14.75
                with k.wall((-q, -q), (q, -q)):
                    k.plate(ring(q, 236, 4.8, 18), -1.4, 0.9, STONE, STONE, [1] * 18)
                    k.plate(ring(q, 236, 3.7, 16), 0.5, 1.15, BANDS, BANDS)
                    for t in range(4):
                        with k.frame(Matrix.Translation((q, 236, 0)) @ Matrix.Rotation(t * PI / 4, 4, "Z")):
                            k.box(-4.0, 4.0, -0.22, 0.22, 0.8, 1.5 + 0.06 * t, STONE)
    # The room of the bells: twelve blades round a dark core, open to the four winds.
    k.box(-3.4, 3.4, -3.4, 3.4, 259, 313, BANDS)
    with laid(k):
        k.box(-13.6, 13.6, -13.6, 13.6, 261, 266.4, STONE, DECK)
        for n in range(4):
            with k.at(turn=n * PI / 2):
                for x in (-10.8, -3.9, 3.9) if k.near else (-10.8,):
                    w = 2.0 if x < -5 else 1.0
                    k.loft([(rect(x - w, x + w, -12.9, -7.4), 265), (rect(x - w * 0.8, x + w * 0.8, -11.9, -7.4), 306)], STONE)
                if k.near:
                    k.box(-9, 9, -11.8, -10.8, 302, 303.2, LAMP)
                    k.box(-9.6, 9.6, -12.7, -12.2, 266, 268.6, STONE)
                    k.box(-9.4, 9.4, -7.9, -6.9, 294.4, 296, TRIM)
        k.loft([(square(0, 0, 23), 304.6), (square(0, 0, 25.2), 307), (square(0, 0, 25.2), 309.4)], [PLATES, STONE], ROOF, PLATES)
    if k.near:
        for n in range(4):
            with k.at(turn=n * PI / 2):
                bell(k, 0, -7.4, 283 - 3 * (n % 2), 3.2 - 0.3 * n)
                bell(k, 7.2, -7.2, 288, 1.9)
    # Two steps, and the spire.
    tier(k, square(0, 0, 20), 309, square(0, 0, 17), 327, 5, 9, 1.4, 1, s + 41, cap=1.8, w=1.2, most=2.2)
    tier(k, square(0, 0, 13.4), 327, square(0, 0, 11), 341, 4.4, 7, 1.0, 0, s + 45, cap=1.4, w=1.0, middle=0)
    with laid(k):
        for n in range(4):
            blade(k, [(3, 308.6), (12.6, 308.6), (11.6, 322), (8.6, 343), (5.6, 352), (3, 352)], 1.3, n * PI / 2 + PI / 4)
        k.loft([(square(0, 0, 8.0), 340), (square(0, 0, 3.4), 361), (square(0, 0, 1.2), 372), ([(0, 0)], 379.4)], [PIERS, STONE, TRIM])
        for n in range(k.by(4, 0, 0)):
            with k.at(turn=n * PI / 2):
                k.bar((0, -4.05, 342), (0, -1.75, 360), 0.5, 0.4, LAMP)


# ---- The hill of homes ----

def ruche(k, p, s):
    """A hill of homes as wide as four blocks: four quarters of unequal height leaning together, each drawing in from all sides floor by
    floor, on every terrace a row of rooms set down like boxes, none flush with the next; two streets go under it and cross."""
    z, r, step = 46.0, random.Random(s + 41), 11.6
    seat(k, 290, s, 119.6, 112, z, 6)
    lane, under = 7.0, 5  # half as wide as its streets are; how many floors they are open
    tall = {(1, 1): 20, (-1, 1): 15, (-1, -1): 11, (1, -1): 17}
    reach = lambda t: 91 * (1 - t) ** 0.88 + 17 + 10 * t

    def plan(g, j):
        # Where a quarter stands at a floor: how far out it goes, how far in; in, once its neighbour has ended, it steps back too.
        n, wob = tall[g], random.Random(s * 7 + g[0] + 3 * g[1] + 11 * j)
        out = [min(reach(j / 20 if n == 20 else j / n * 0.93) + (0 if k.far else wob.uniform(-3.0, 3.0)), 109) for _ in range(2)]
        near = [tall[(-g[0], g[1])], tall[(g[0], -g[1])]]
        ins = [lane if j < under else -2.0 + 0.6 * g[0] * g[1] if j < m else 2.0 + 3.0 * (j - m) for m in near]
        return ins[0], out[0], ins[1], out[1]
    way = k.by(1, 2, 1)
    if k.far:
        with laid(k):
            for g, n in tall.items():
                for i, (a, b) in enumerate(((0, n // 3), (n // 3, 2 * n // 3), (2 * n // 3, n))):
                    (x0, x1, y0, y1), (u0, u1, v0, v1) = plan(g, a), plan(g, b - 1)
                    o, q = [rect(*sorted((g[0] * e[0], g[0] * e[1])), *sorted((g[1] * e[2], g[1] * e[3]))) for e in ((min(x0, 0), x1, min(y0, 0), y1), (min(u0, x0, 0) if i < 2 else u0, u1, min(v0, y0, 0) if i < 2 else v0, v1))]
                    k.loft([(o, z + step * a - 1), (q, z + step * b)], BANDS, (DECK, ROOF, DECK)[i], STONE)
        return k.mast(23, 21, 276, 1.4, 12)
    for g, n in tall.items():
        for j in range(0, n, way):
            (x0, x1, y0, y1), z0, z1 = plan(g, j), z + step * j, z + step * min(j + way, n)
            q = (*sorted((g[0] * x0, g[0] * x1)), *sorted((g[1] * y0, g[1] * y1)))
            if j:
                b = plan(g, max(0, j - way))
                low = (*sorted((g[0] * b[0], g[0] * b[1])), *sorted((g[1] * b[2], g[1] * b[3])))
            else:
                low = (q[0] - 3, q[1] + 3, q[2] - 3, q[3] + 3)
            free = (q[2] - low[2], low[1] - q[1], low[3] - q[3], q[0] - low[0])
            with laid(k):
                k.box(*q, z0 - 0.4, z1, BANDS, DECK)
                for m, (a, b) in enumerate(sides(q)):
                    inner = (g[1] > 0, g[0] < 0, g[1] < 0, g[0] > 0)[m]
                    if inner and j < (tall[(g[0], -g[1])] if m % 2 == 0 else tall[(-g[0], g[1])]):
                        continue  # (Against its neighbour, or on the street.)
                    if not k.near and (j // 2 + m) % 2:
                        continue
                    l, room = math.dist(a, b), max(free[m], 1.6)
                    edge = 118.6 - (abs(a[1]) if a[1] == b[1] else abs(a[0]))
                    with k.wall(a, b):
                        x = r.uniform(0.4, 3.0)
                        while x < l - 5:
                            e = min(x + r.choice((6.0, 7.4, 8.8, 10.4)) * k.by(1, 2.2, 1), l - 0.4)
                            # A home: it stands on the terrace, comes out as far as it likes, ends at one floor, two or three.
                            out = min(room * r.choice((0.45, 0.62, 0.62, 0.8, 1.0)) + r.choice((0.0, 0.0, 1.4)), edge)
                            h = step * r.choice((0.46, 0.46, 0.72, 0.72, 0.94)) * way
                            mat = r.choice((BANDS, BANDS, BANDS, STONE, PLATES, BANDS, PIERS))
                            foot_ = z0 - 0.3 if out <= room else z0 + 0.8
                            if mat in (STONE, PIERS) and k.near and e - x > 5:
                                thrown(k, x, e, foot_, z0 + h, out, lip=0.55, deep=1.3, root=-0.7)
                            else:
                                k.box(x, e, foot_, z0 + h, -0.7, out, mat, DECK if h < step * 0.6 else ROOF)
                            x = e + (r.uniform(0.4, 1.6) if r.random() < 0.72 else r.uniform(3.5, 8.0))
            if k.near and j % 3 == 1:
                rim(k, (q[0] + 0.1, q[1] - 0.1, q[2] + 0.1, q[3] - 0.1), z1, 1.1, 0.5)
            if k.near and j < n - 1 and (j + g[0] + 2 * g[1]) % 3 == 0:
                # A garden at its outer corner.
                u = plan(g, j + 1)
                if y1 - u[3] > 2.4:
                    bed(k, (*sorted((g[0] * (u[1] - 26), g[0] * (x1 - 1))), *sorted((g[1] * (u[3] + 0.7), g[1] * (y1 - 0.9)))), z1, 1.3)
        # Its head: a hall, the lifts, a mast on the highest.
        x0, x1, y0, y1 = plan(g, n - 1)
        q, top = (*sorted((g[0] * x0, g[0] * x1)), *sorted((g[1] * y0, g[1] * y1))), z + step * n
        with laid(k):
            cx, cy = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
            k.box(q[0] + 4, cx + 3, q[2] + 4, q[3] - 4, top - 0.3, top + 4.6, BANDS, ROOF)
            k.box(q[0] + 3.4, cx + 3.6, q[2] + 3.4, q[3] - 3.4, top + 4.3, top + 5.3, STONE, ROOF)
            if k.near:
                cannons(k, [(q[1] - 4.5, cy - 5 + 5 * i, 1.8) for i in range(3)], top, 4.4, 0.7)
            if n == 20:
                k.mast(cx - 3, cy, top + 5, 0.45, 5.6, 5)
        # Great ribs that come down its outer slopes: water, lifts.
        for t, (e, i) in enumerate(((1, 3), (3, 1))) if k.near else ():
            turn = (0 if g[1] < 0 else PI) if i == 3 else (PI / 2 if g[0] > 0 else -PI / 2)
            along = (34 + 9 * t + 4 * g[0]) * (g[0] if i == 3 else g[1]) * (1 if turn in (0, PI / 2) else -1)
            end = max(j for j in range(n) if plan(g, j)[e] > abs(along) + 3)
            o = [(-plan(g, end)[i] + 6, z - 0.3), (-min(plan(g, 0)[i] + 4, 118.6), z - 0.3)]
            o += [(-min(plan(g, j)[i] + 2.8, 118.6), z + step * (j + 1) + 1.6) for j in range(0, end, 3)] + [(-plan(g, end)[i] - 1.6, z + step * (end + 1) + 4), (-plan(g, end)[i] + 6, z + step * (end + 1) + 4)]
            with laid(k), k.at(turn=turn), section(k):
                k.plate(o, along - 1.7, along + 1.7, STONE, STONE)
    # Streets: their two sides in deep shade and light, bridges across.
    if k.near:
        with laid(k):
            for t in range(4):
                with k.at(turn=t * PI / 2):
                    for i, y in enumerate((-96, -78, -60, -42, -24)):
                        h = z + (12, 26, 17, 36, 28)[i] + t
                        k.box(-lane - 1, lane + 1, y, y + 5.4, h, h + 6.0, BANDS, DECK)
                        k.box(-lane - 1, lane + 1, y - 0.5, y + 5.9, h - 1.0, h + 0.3, STONE)
                        k.box(-lane, lane, y + 2.5, y + 2.9, h - 1.4, h - 0.9, LAMP)
                    for g in (-1, 1):
                        for i in range(6):
                            y = -100 + 16 * i
                            k.box(*sorted((g * lane, g * (lane - 1.1))), y, y + 1.4, z - 0.2, z + (12, 24, 34, 44, 54, 57)[i], STONE)
                        k.box(*sorted((g * lane, g * (lane - 0.4))), -96, -12, z + 3.6, z + 4.0, LAMP)
                    for i in range(4):
                        bed(k, (-3.4, 3.4, -108 + 9.5 * i, -102 + 9.5 * i), z, 0.9)
    enough(k, 14600)


# ---- The great ones ----

def colonnade(k, a, b, z0, z1, m, deep, w=2.2, lamp=True):
    """A row of tall blades before a dark wall, their lintel over them; they lean back a little."""
    l = math.dist(a, b)
    if k.far:
        return
    m = m if k.near else max(2, m // 3)
    with laid(k), k.wall(a, b):
        for i in range(m + 1):
            x = lerp(w, l - w, i / m)
            with k.upright():
                # (Cut where the shade changes: its ends are hidden, all of it would be black.)
                at = lambda t: (rect(x - w * lerp(0.62, 0.42, t), x + w * lerp(0.62, 0.42, t), -deep - 1.6 * (1 - t), 0.5), lerp(z0, z1 - 1.0, t))
                k.loft([(at(0)[0], z0 - 0.3)] + [at(t) for t in k.by((0.1, 0.45, 0.8), (0.5,), ())] + [at(1)], STONE)
        k.box(0, l, z1 - 3.4, z1 + 1.2, -0.6, deep + 0.7, STONE, ROOF)
        if k.near and lamp:
            k.box(w, l - w, z1 - 4.4, z1 - 3.9, 0.3, 0.9, LAMP)


def palais(k, p, s):
    """The seat of power, the one regular thing in the town: three terraces, a forecourt between two long ranges of blades, a stair as
    wide as a street, a portico, a great ribbed dome on its drum between four pylons."""
    k.scale = 3.0
    z = 46.0
    foot(k, 190, s, 179.0, 170, z, near=170, count=9, least=30, cells=False)
    z1, z2, z3 = 58.0, 72.0, 110.0
    c = (0.0, 72.0)
    if k.far:
        with laid(k):
            k.loft([(rect(-150, 150, -30, 160), z - 1), (rect(-146, 146, -26, 156), z1)], PIERS, DECK, STONE)
            k.loft([(rect(-112, 112, -2, 146), z1 - 1), (rect(-109, 109, 1, 143), z2)], PIERS, DECK, STONE)
            k.loft([(rect(-86, 86, 16, 128), z2 - 1), (rect(-82, 82, 20, 124), z3)], BANDS, ROOF, STONE)
            k.loft([(ring(*c, 46, 8), z3 - 1), (ring(*c, 42, 8), 140), (ring(*c, 30, 8), 161), (ring(*c, 7, 8), 172)], STONE, TRIM, STONE)
            for g in (-1, 1):
                for y in (24, 118):
                    k.loft([(square(g * 78, y, 25), z2 - 1), (square(g * 78, y, 18), 146)], PIERS, ROOF, STONE)
                k.loft([(rect(*sorted((g * 112, g * 147)), 42, 150), z1 - 1), (rect(*sorted((g * 114, g * 142)), 46, 146), z1 + 26)], BANDS, ROOF, STONE)
                k.loft([(rect(*sorted((g * 116, g * 152)), -152, -24), z - 1), (rect(*sorted((g * 119, g * 149)), -149, -24), z + 30)], BANDS, ROOF, STONE)
            return k.box(-14, 14, -140, -50, z - 0.5, z + 1.6, WATER, WATER)
    # Terraces.
    for a, b, h0, h1, m in ((rect(-150, 150, -30, 160), rect(-147, 147, -27, 157), z, z1, 26), (rect(-112, 112, -4, 146), rect(-110, 110, -2, 144), z1, z2, 20)):
        with k.heap("add"):
            k.loft([(a, h0 - 0.6), (b, h1)], PIERS, DECK, STONE)
        with laid(k):
            for u, v in zip(b, b[1:] + b[:1]):
                l = math.dist(u, v)
                with k.wall(u, v):
                    if k.near:
                        k.box(0.2, l - 0.2, h1 - 2.0, h1 + 1.3, -0.9, 0.7, STONE)
                        for i in range(m):
                            x = l * (i + 0.5) / m
                            k.box(x - 0.8, x + 0.8, h0, h1 - 1.6, -0.6, 2.4, STONE)
    # The stairs: from the forecourt to the first terrace, to the second, to the portico; cheeks between.
    for y0, y1, h0, h1, w in ((-62, -29, z, z1, 38), (-28, -3, z1, z2, 32)):
        n = k.by(12, 3, 1)
        with laid(k):
            o = [(y0, h0 - 0.4), (y1, h0 - 0.4), (y1, h1 + 0.05)]
            for i in reversed(range(n)):
                o += [(lerp(y0, y1, i / n), lerp(h0, h1, (i + 1) / n) + 0.05)] + ([(lerp(y0, y1, i / n), lerp(h0, h1, i / n) + 0.05)] if i else [])
            with section(k):
                k.plate(o, -w, w, STONE, STONE, None, DECK)
                for x in (-w - 3.0, w + 0.0, -w * 0.36, w * 0.36 - 2.0):
                    e = 3.0 if abs(x) > w * 0.9 else 2.0
                    k.plate([(y0 - 3, h0 - 0.3), (y1 + 1, h0 - 0.3), (y1 + 1, h1 + 2.2), (y1 - 5, h1 + 2.2), (y0 - 3, h0 + 2.2)], x, x + e, STONE, STONE)
        if k.near:
            for g in (-1, 1):
                for x in (w + 1.5, w * 0.36 - 1.0):
                    with laid(k):
                        k.loft([(square(g * x, y0 - 5, 4.6), h0 - 0.3), (square(g * x, y0 - 5, 3.2), h0 + 9)], STONE)
                        k.box(g * x - 0.8, g * x + 0.8, y0 - 7.6, y0 - 7.2, h0 + 3.0, h0 + 7.0, LAMP)
    # Ramps for what comes on wheels, on either side.
    for g in (-1, 1):
        with laid(k), section(k):
            x = sorted((g * 58, g * 74))
            k.plate([(-96, z - 0.3), (-28, z - 0.3), (-28, z1 + 0.06), (-34, z1 + 0.06), (-96, z + 0.2)], *x, STONE, STONE, None, DECK)
            for e in x:
                k.plate([(-96, z - 0.3), (-28, z - 0.3), (-28, z1 + 1.8), (-34, z1 + 1.8), (-96, z + 1.6)], e - 0.8, e + 0.8, STONE, STONE)
    # The body: cells behind, the portico before; an attic set back.
    body, attic = (-86, 86, 26, 128), (-66, 66, 34, 116)
    tier(k, rect(*body), z2, rect(-84, 84, 28, 126), z3 - 2, 9.6, 12.4, 3.6, 5, s + 3, bare=(0,), cap=4, w=2.0, most=5.0)
    colonnade(k, (-62, 28), (62, 28), z2, z3 - 3.6, 14, 15.5, 3.4)
    with laid(k):
        for g in (-1, 1):
            # Solid ends of the front, a niche of light in each.
            q = rect(*sorted((g * 62.5, g * 88)), 13, 30)
            k.loft([(q, z2 - 0.4), (scaled(q, 0.94, (g * 75, 24)), z3 + 0.6)], PIERS, ROOF, STONE)
            if k.near:
                k.box(*sorted((g * 73.4, g * 76.6)), 12.4, 14, z2 + 7, z3 - 9, LAMP)
                for x in (69.6, 80.4):
                    k.loft([(square(g * x, 12.4, 2.6, 3.6), z2 - 0.3), (square(g * x, 13.8, 1.8, 2.0), z3 - 5)], STONE)
        k.box(-60, 60, 27.6, 28.4, z2, z3 - 6, BANDS)
        if k.near:
            for i in range(14):
                x = lerp(3.4, 120.6, (i + 0.5) / 14) - 62
                k.box(x - 2.2, x + 2.2, 26.6, 28, z2, z2 + (15 if 5 < i < 8 else 9), UNDER if i % 2 else LAMP)
    tier(k, rect(*attic), z3 - 2.4, rect(-64, 64, 36, 114), z3 + 14, 7.6, 7, 2.4, 4, s + 5, cap=2.6, w=1.6)
    # Pylons: four, in three goes.
    for gx in (-1, 1):
        for y in (24.0, 118.0):
            for i, (e0, e1, h0, h1) in enumerate(((12.5, 11.4, z2, 126), (9.4, 8.4, 126, 142), (6.0, 5.0, 142, 152))[: k.by(3, 2, 0)]):
                tier(k, square(gx * 78, y, 2 * e0), h0 - 0.5, square(gx * 78, y, 2 * e1), h1, 6.4, 9, 1.8, 0, s + i, blind=(1, 3) if i == 0 else (), cap=2.4, middle=0, w=1.6)
            if k.near:
                with laid(k):
                    k.box(gx * 78 - 1.2, gx * 78 + 1.2, y - 1.2, y + 1.2, 151, 153, LAMP)
                    for g in (-1, 1):
                        k.loft([(square(gx * 78 + g * 3.2, y, 1.6, 7), 150), (square(gx * 78 + g * 3.0, y, 1.2, 4), 158)], STONE)
    # The dome: a drum of blades, two shells with a ring of light between, ribs, a lantern.
    n, m = k.by(48, 20, 0), k.by(7, 3, 0)
    drum0, r0 = z3 + 13, 43.0
    prof = [(0, drum0 - 1), (47, drum0 - 1), (46, drum0 + 4), (r0, drum0 + 4), (r0 - 1.2, 142)]
    cup = [(r0 - 2.0 - (r0 - 9.0) * (1 - math.cos(PI / 2 * i / m)), 142 + 28 * math.sin(PI / 2 * i / m)) for i in range(m + 1)]
    with k.heap("add"):
        k.lathe(prof + cup + [(0, 170)], n, [STONE, STONE, DECK, BANDS, STONE] + [STONE] * m + [ROOF], c, flags=(0, 1, 0, 1, 0) + (1,) * m + (0,))
    with laid(k), k.at(*c):
        ribs = k.by(24, 8, 0)
        for i in range(ribs):
            t = TAU * (i + 0.5) / ribs
            radial(k, [(r0 - 3, drum0 + 3.6), (r0 + 4.6, drum0 + 3.6), (r0 + 4.2, drum0 + 7), (r0 + 1.6, 142), (r0 + 0.6, 146), (r0 - 3, 146)], t, 2.0)
            radial(k, [(e + 1.0, h + 0.5) for e, h in cup] + [(e - 0.9, h - 0.8) for e, h in reversed(cup)], t, 1.7)
        k.hoop([(r0 - 2.6, 140.4), (r0 + 2.4, 140.4), (r0 + 2.4, 143), (r0 - 2.6, 143)], n, STONE)
        if k.near:
            k.hoop([(r0 - 1.0, drum0 + 5.4), (r0 + 0.6, drum0 + 5.4), (r0 + 0.6, drum0 + 6.2), (r0 - 1.0, drum0 + 6.2)], n, LAMP)
            e = cup[3]
            k.hoop([(e[0] - 1.0, e[1] - 0.5), (e[0] + 1.5, e[1] - 0.5), (e[0] + 0.6, e[1] + 1.3), (e[0] - 1.0, e[1] + 1.3)], n, STONE)
        k.lathe([(0, 169), (8.6, 169), (7.8, 178), (0, 178)], k.by(16, 8, 4), [STONE, BANDS, STONE], flags=(0, 1, 0))
        for i in range(k.by(8, 0, 0)):
            radial(k, [(6.6, 169), (10.2, 169), (8.8, 179), (6.6, 179)], TAU * i / 8, 1.1)
        k.lathe([(0, 177.6), (9.4, 177.6), (9.4, 179.2), (2.0, 183.4), (0, 183.4)], k.by(16, 8, 4), [STONE, STONE, STONE, STONE], flags=(0, 1, 1, 0))
        k.lathe([(0, 183), (0.9, 183), (0.2, 189.4), (0, 189.4)], 5, TRIM, flags=(0,))
    # The ranges on either side of the forecourt: blades toward it, cells toward the town.
    for g in (-1, 1):
        q = (118, 150, -150, -34) if g > 0 else (-150, -118, -150, -34)
        i = (q[0] + 2, q[1] - 2, q[2] + 2, q[3])
        tier(k, rect(*q), z, rect(*i), z + 26, 9.0, 8.2, 2.8, 4, s + 11 + g, bare=(2, 3) if g > 0 else (2, 1), cap=3, w=1.8)
        a, b = ((119, -35), (119, -149)) if g > 0 else ((-119, -149), (-119, -35))
        colonnade(k, a, b, z, z + 23.4, 13, 9.0, 2.6)
        e = (q[0] + 7, q[1] - 7, q[2] + 8, q[3] - 8)
        tier(k, rect(*e), z + 26, rect(e[0] + 1, e[1] - 1, e[2] + 1, e[3] - 1), z + 34, 8, 7, 1.6, 2, s + 15 + g, cap=1.8, middle=0)
        tier(k, square(g * 134, -150 + 13, 34), z, square(g * 134, -150 + 13, 29), z + 42, 7, 9, 2.4, 1, s + 17, blind=(1, 3), cap=3, middle=0)
        # Behind, houses of the clerks, in steps.
        for j, (x, w, h) in enumerate(((128, 18, 20), (128, 13, 29))):
            tier(k, rect(*sorted((g * (x - w), g * (x + w))), 44 + 5 * j, 148 - 5 * j), (z1, z1 + 20)[j] - 0.5, rect(*sorted((g * (x - w + 1), g * (x + w - 1))), 45 + 5 * j, 147 - 5 * j), z1 + h, 9, 8, 2.2, 3, s + 21 + j, cap=2.4, middle=0)
        if k.near:
            cannons(k, [(g * 134, -118 + 13 * j, 3.4) for j in range(6)], z + 34.4, 7, PI / 2 + g * 0.6)
            roofs(k, tuple(sorted((g * 118, g * 138))) + (58, 134), z1 + 29.4, 14, s + 31, 5)
    # The forecourt: a long water on the axis, monoliths in two files, beds; the gate of the town side.
    basin_ = rect(-13, 13, -150, -72)
    with laid(k):
        k.prism(grown(basin_, -1.0), z - 0.3, z + 0.7, WATER, WATER, STONE)
        for u, v in sides((-13, 13, -150, -72)):
            with k.wall(u, v):
                k.box(-0.1, math.dist(u, v) + 0.1, z - 0.3, z + 1.5, -1.8, 0.05, STONE)
        for g in (-1, 1):
            for i in range(k.by(7, 3, 0)):
                y = -148 + (74 / (k.by(7, 3, 1) - 1)) * i
                k.loft([(square(g * 26, y, 4.4), z - 0.3), (square(g * 26, y, 2.6), z + 15)], STONE)
                if k.near:
                    k.box(*sorted((g * 23.6, g * 24.4)), y - 0.4, y + 0.4, z + 3, z + 10, LAMP)
                    k.box(*sorted((g * 34, g * 52)), y - 3.6, y + 3.0, z - 0.3, z + 1.3, STONE, DECK)
                    k.box(*sorted((g * 80, g * 104)), y - 3.6, y + 3.0, z - 0.3, z + 1.3, STONE, DECK)
            k.loft([(rect(*sorted((g * 20, g * 58)), -168, -158), z - 0.3), (rect(*sorted((g * 21, g * 57)), -167, -159), z + 13)], PIERS, ROOF, STONE)
        if k.near:
            for i in range(5):
                k.box(-6 + 0.6 * i, 6 - 0.6 * i, -118 + 0.6 * i, -106 - 0.6 * i, z, z + 1.2 + 1.7 * i, STONE)
    if k.near:
        for g in (-1, 1):
            roofs(k, tuple(sorted((g * 62, g * 110))) + (-168, -156), z, 14, s + 41, 5)
            # On the terraces: beds along their edges, huts, lamps.
            for j in range(6):
                bed(k, tuple(sorted((g * 116, g * 126))) + (-22 + 11 * j, -14 + 11 * j), z1, 1.3)
                bed(k, tuple(sorted((g * 94, g * 105))) + (4 + 22 * j, 18 + 22 * j), z2, 1.4)
            lamps(k, (g * 142, -20), (g * 142, 150), z1, 17, 3)
            lamps(k, (g * 60, -146), (g * 60, -100), z, 15, 3)
        roofs(k, (-104, 104, 131, 141), z2, 15, s + 45, 5)
        roofs(k, (-140, 140, 149, 155), z1, 15, s + 47, 4)
    enough(k, 19000)


def arene(k, p, s):
    """The games: an oval bowl of seats cut into a battered ring, higher on its two long sides, roofs of concrete thrown out over
    them; blades all round it, broad stairs, four gates, masts that lean over the field."""
    k.scale = 3.0
    z, flat = 40.0, 0.84
    foot(k, 95, s, 159.4, 153, z, near=153, count=8, least=30, cells=False)
    n, m = k.by(72, 28, 14), k.by(13, 3, 1)
    high = lambda t: 72 + 13.5 * math.sin(t) ** 2 + 2.5 * math.sin(t)
    field = 74.0

    def bowl(t):
        # Its section that way: the outer wall, its rim, then seats down to the field.
        h = high(t)
        q = [(field, z - 0.6), (146, z - 0.6), (137, h), (131, h)]
        for j in range(m):
            f = (j / m) ** 0.86, ((j + 1) / m) ** 0.86
            y = lerp(h - 4, z + 5, f[0])
            x0, x1 = lerp(129, field + 3, j / m), lerp(129, field + 3, (j + 1) / m)
            q += [(x0, y), (x1, y)]
        return q + [(field, z + 3.6)]
    if k.far:
        with laid(k):
            k.hoop(lambda t: [(field, z - 1), (146, z - 1), (136, high(t)), (128, high(t)), (field + 2, z + 4)], n, [STONE, BANDS, STONE, PLATES, STONE], squash=flat)
            for g in (-1, 1):
                k.hoop([(104, 87.0), (135, 85.6), (135, 88.6), (104, 88.8)], 4, [PLATES, STONE, ROOF, STONE], squash=flat, a=(g * PI / 2 - 0.8, g * PI / 2 + 0.8))
            return k.prism(oval(0, 0, field, field * flat, 10), z - 1, z + 0.6, STONE, DECK)
    with k.heap("add"):
        k.hoop(bowl, n, [STONE, BANDS, STONE, STONE] + [DECK, PLATES] * (m - 1) + [DECK, STONE, STONE], squash=flat)
    b = k.by(48, 16, 0)
    for i in range(b):
        t = TAU * (i + 0.5) / b
        h = high(t)
        if min(abs(t - a) for a in (0, PI / 2, PI, 3 * PI / 2, TAU)) < 0.075:
            continue
        with laid(k):
            radial(k, [(136, z - 0.3), (152.5, z - 0.3), (152.0, z + 3), (141.5, h - 6), (140.5, h + 2.0), (133, h + 2.0)], t, 3.4 if i % 3 == 0 else 2.0, flat)
    if k.near:
        with laid(k):
            # The rim, floors between the blades, rooms thrown out, their light.
            k.hoop(lambda t: [(130.4, high(t) - 1), (138.6, high(t) - 1), (138.6, high(t) + 1.6), (130.4, high(t) + 1.6)], n, STONE, squash=flat)
            for f in (0.36, 0.68):
                k.hoop(lambda t: [(lerp(146, 137, f) - 1.0, lerp(z, high(t), f)), (lerp(146, 137, f) + 2.4, lerp(z, high(t), f)), (lerp(146, 137, f) + 2.4, lerp(z, high(t), f) + 1.4), (lerp(146, 137, f) - 1.0, lerp(z, high(t), f) + 1.4)], n, STONE, squash=flat)
            # A walk half way down the seats; its wall, doors in it.
            r0, y = 101.0, lambda t: lerp(high(t) - 4, z + 5, 0.55)
            k.hoop(lambda t: [(r0, y(t) - 6), (r0 + 2.6, y(t) - 6), (r0 + 2.6, y(t) + 3.2), (r0, y(t) + 3.2)], n, [STONE, STONE, DECK, STONE], squash=flat)
            for i in range(20):
                t = TAU * (i + 0.5) / 20
                h = y(t)
                with k.at(r0 * math.cos(t), r0 * flat * math.sin(t), 0, math.atan2(math.sin(t), math.cos(t) * flat)):
                    k.box(-1.6, 1.4, -2.6, 2.6, h - 4, h + 4.0, STONE, DECK)
                    k.box(-1.9, -1.5, -1.7, 1.7, h - 0.6, h + 2.8, LAMP if i % 2 else UNDER)
            # Stairs that part the seats.
            for i in range(20):
                t = TAU * i / 20
                h = high(t)
                radial(k, [(field + 3, z + 3), (129, h - 7), (129, h - 2.6), (116, lerp(h - 4, z + 5, 0.27) + 2.0), (field + 3, z + 7.2)], t, 1.5, flat)
    # The field: its lines and rings.
    f = oval(0, 0, field + 0.6, (field + 0.6) * flat, k.by(48, 20, 8))
    with laid(k):
        k.prism(f, z - 0.4, z + 0.45, STONE, DECK, STONE)
        line = lambda x0, x1, y0, y1: k.box(x0, x1, y0, y1, z + 0.2, z + 0.62, STONE)
        for y in (-34, 34):
            line(-52, 52, y - 0.6, y + 0.6)
        for x in (-52, 52) if not k.near else (-52, -26, 0, 26, 52):
            line(x - 0.6, x + 0.6, -33.4, 33.4)
        if k.near:
            for r_ in (8.0, 17.0):
                k.hoop([(r_ - 0.5, z + 0.2), (r_ + 0.5, z + 0.2), (r_ + 0.5, z + 0.75), (r_ - 0.5, z + 0.75)], 28, TRIM)
            k.hoop([(field - 6.6, z + 0.2), (field - 5.4, z + 0.2), (field - 5.4, z + 0.66), (field - 6.6, z + 0.66)], 48, TRIM, squash=flat)
            for g in (-1, 1):
                k.box(*sorted((g * 56, g * 58.4)), -7, 7, z + 0.3, z + 6.4, STONE)
                k.box(*sorted((g * 55.6, g * 56.1)), -5.6, 5.6, z + 1.2, z + 5.4, UNDER)
                for i in range(6):
                    k.box(-27 + 10 * i, -20 + 10 * i, *sorted((g * 46, g * 48.4)), z + 0.3, z + 2.4, STONE, DECK)
    # The roofs over its two long sides: trays thrown out from the rim, ribs over them.
    for g in (1, -1):
        a = (g * PI / 2 - 0.80, g * PI / 2 + 0.80)
        q = k.by(20, 8, 0)
        with laid(k):
            lid = lambda t: high(t) + 3.2 + 1.6 * math.cos((t - g * PI / 2) * 1.6)
            k.hoop(lambda t: [(102, lid(t) + 0.6), (139, lid(t) - 1.1), (139, lid(t) + 0.7), (102, lid(t) + 2.0)], q, [PLATES, STONE, ROOF, STONE], squash=flat, a=a)
            for i in range(k.by(13, 5, 0)):
                t = lerp(a[0] + 0.02, a[1] - 0.02, i / k.by(12, 4, 1))
                e = lid(t)
                radial(k, [(133, high(t) - 6), (146, high(t) - 6), (145.5, e + 0.5), (139, min(e + 3.8, 94.6)), (104, min(e + 3.4, 94.4)), (104, e + 2.0), (132, e - 2.6)], t, 1.3, flat)
            if k.near:
                k.hoop(lambda t: [(103, lid(t) - 0.1), (104.2, lid(t) - 0.1), (104.2, lid(t) + 0.8), (103, lid(t) + 0.8)], q, LAMP, squash=flat, a=(a[0] + 0.03, a[1] - 0.03))
    # Gates on the axes: a cut through the ring, its frame; broad stairs down to the crust's edge.
    for i in range(4):
        t = i * PI / 2
        reach = 146 if i % 2 == 0 else 146 * flat
        inner = field if i % 2 == 0 else field * flat
        with k.at(turn=t):
            h = high(t)
            with laid(k):
                for g in (-1, 1):
                    k.loft([(rect(reach - 24, reach + 7.4, *sorted((g * 8, g * 13))), z - 0.3), (rect(reach - 22, reach - 3.0, *sorted((g * 8, g * 11.6))), h + 3.6)], PIERS, ROOF, STONE)
                k.box(reach - 20, reach + 1.6, -8.4, 8.4, z + 17, z + 24, STONE, ROOF)
                k.box(reach - 9, reach + 0.6, -8.2, 8.2, z - 0.2, z + 17.2, UNDER)
                if k.near:
                    k.box(reach + 0.4, reach + 1.0, -6.6, 6.6, z + 15.6, z + 16.4, LAMP)
                    k.box(reach + 1.2, reach + 1.9, -6, 6, z + 18.6, z + 22.4, BANDS)
                    k.box(inner - 1.0, inner + 2.4, -7, 7, z + 0.2, z + 8.4, STONE, DECK)
                    k.box(inner - 1.5, inner - 0.9, -4.6, 4.6, z + 0.6, z + 6.6, UNDER)
    # Masts at the four corners, leaning over; ramps that climb round, halls, water.
    for i in range(4):
        with k.at(turn=PI / 4 + i * PI / 2):
            with laid(k):
                r_ = 160
                k.bar((r_, 0, z - 0.3), (r_ - 16, 0, 88.6), k.by(3.4, 4, 3), k.by(3.0, 4, 3), STONE)
                k.bar((r_ + 13, 0, z - 0.3), (r_ - 8, 0, 74), 2.0, 2.0, STONE)
                if k.near:
                    with k.at(r_ - 17, 0, 0, 0):
                        for j in range(3):
                            k.box(-0.9, 0.7, -6.4 + 0.5 * j, 6.4 - 0.5 * j, 83.6 + 3.2 * j, 86.0 + 3.2 * j, TRIM)
                            for e in range(5):
                                k.box(-1.3, -0.85, -5.2 + 2.6 * e - 0.8, -5.2 + 2.6 * e + 0.8, 84.0 + 3.2 * j, 85.6 + 3.2 * j, LAMP)
            if k.near:
                # Round the foot of the mast a stepped hall.
                tier(k, rect(168, 196, -26, 26), z, rect(169.5, 194.5, -24, 24), z + 9 + 2 * (i % 2), 8, 7.6, 1.6, 2, s + 9 + i, cap=1.8, middle=0)
                bed(k, (170, 176, -17, 17), z + 9.4 + 2 * (i % 2), 1.2)
                cannons(k, [(185, -14 + 14 * j, 2.8) for j in range(3)], z + 9.4 + 2 * (i % 2), 5.5, PI)
    if k.near:
        for i in range(4):
            with k.at(turn=i * PI / 2):
                lamps(k, (-60, -149), (60, -149), z, 17, 2.6)
                for g in (-1, 1):
                    bed(k, tuple(sorted((g * 40, g * 62))) + (-147, -142) if i % 2 == 0 else (tuple(sorted((g * 62, g * 84))) + (-150, -147)), z, 1.2)
