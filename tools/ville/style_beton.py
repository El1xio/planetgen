"""Béton: a city that is carried. Everything heavy is held up in the air by thin blades that come up from the
abyss: masses widen upward in corbels, hollow with deep cells; stairs and pipes stand apart in blind round shafts,
tied by bridges; the hills of flats turn their planted steps to the light. Raw board-marked concrete, stained
where the rain runs, no ornament. At night few windows, warm, and light only in the hollows."""
import math
import random
from mathutils import Matrix
from kit import BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, grown, lerp, rect, ring, soft
import etalage as V
from etalage import DEEP, GLOW, SOIL, windows

TABLE = dict(numero=1, mur=STONE, fonds=(BANDS, BANDS), caissons=(SHELL, STONE, STONE), metal=TRIM, panneaux=("grid", "slots"), pilier=(3.2, 5.0),
             nervures=0, cannelure=(0.6, 0.4), crete=0.0, biseau=0.0, toits=(0.4, 0.5, 0.6, 0.65, 0.8, 0.9, 1.0), lampes=0.4)
PITCH = 138.0


# ---- Words ----

def fin(k, x, back, front, out, y0, y1, mat=SHELL):
    """An upright on a wall, thinner outside: the light slides round it."""
    with k.upright():
        k.prism([(x - back / 2, 0.4), (x - front / 2, -out), (x + front / 2, -out), (x + back / 2, 0.4)], y0, y1, mat, mat, mat)


def sill(k, x0, x1, y, back, front, out, mat=SHELL):
    """A floor's edge on a wall, thinner outside, its under side rising."""
    with k.frame(Matrix(((0, 0, 1, x0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))):
        k.plate([(0.4, y - back / 2), (0.4, y + front / 2), (-out, y + front / 2), (-out, y - front / 2)], 0, x1 - x0, mat, mat)


def tube(k, x0, x1, y0, y1, z0, z1, lip=0.55, deep=1.3, mat=SHELL, back=BANDS):
    """On a wall: a box thrown out, open at its end, a window set back in it."""
    a, b = rect(x0, x1, y0, y1), rect(x0 + lip, x1 - lip, y0 + lip * 1.3, y1 - lip)
    k.loft([(a, z0), (a, z1), (b, z1 + 0.001), (b, z1 - deep)], mat)
    s = k.heaps[k.into][-1]
    s.f[-1] = (s.f[-1][0], back, 0, None)


def crate(k, a, b, z0, z1, pitch, storey, deep, filled=None, strong=4, wide=1.5):
    """A wall of deep cells from a to b: uprights, every few of them stronger and running over; floors; some
    cells filled, thrown out as boxes or blind, along a figure (i, j) -> 0 cell, 1 box, 2 blind, 3 planted."""
    with k.wall(a, b):
        l = math.dist(a, b)
        nx, ny = max(1, round(l / pitch)), max(1, round((z1 - z0) / storey))
        for i in range(nx + 1):
            s = i % strong == 0 or i == nx
            x = min(max(l * i / nx, 0.7), l - 0.7)
            fin(k, x, wide * (1.5 if s else 1.0), wide * (0.8 if s else 0.34), deep * (1.3 if s else 1.0), z0 - (1.2 if s else 0), z1 + (1.4 if s else 0))
        for j in range(ny + 1):
            sill(k, 0.2, l - 0.2, lerp(z0, z1, j / ny), 1.15, 0.5, deep * 0.94)
        if filled:
            for i in range(nx):
                for j in range(ny):
                    w = filled(i, j, nx, ny)
                    x0, x1, y0, y1 = l * i / nx, l * (i + 1) / nx, lerp(z0, z1, j / ny), lerp(z0, z1, (j + 1) / ny)
                    if w == 1:
                        tube(k, x0 + 0.35, x1 - 0.35, y0 + 0.2, y1 - 0.2, -0.3, deep + 2.1)
                    elif w == 2:
                        k.box(x0 + 0.3, x1 - 0.3, y0, y1, -0.3, deep * 0.62, STONE)
                    elif w == 3:
                        k.box(x0 + 0.3, x1 - 0.3, y0 + 0.2, y0 + 1.5, deep * 0.55, deep + 0.7, SHELL, SOIL)
                        for q in range(3):
                            k.bush(lerp(x0, x1, 0.2 + 0.3 * q), y0 + 1.4, deep * 0.9, 1.5)


def wave(p, s, box=0.18, blind=0.3, plant=0.42):
    """A figure over a wall of cells: slanting drifts, not dice."""
    def f(i, j, nx, ny):
        q = (i + j * p + math.sin(j * 0.9 + s) * 1.5 + s * 3) % 9 / 9
        q2 = (i * 0.7 - j * 1.1 + s * 2) % 7 / 7
        if q < box:
            return 1
        if q < blind and q2 < 0.6:
            return 2
        return 3 if q < plant and q2 > 0.55 else 0
    return f


def sides(p):
    c = rect(*p)
    return [(c[n], c[(n + 1) % 4]) for n in range(4)]


def corbel(k, p, z, steps, rise, out, every=6.5):
    """The under side of a mass, widening upward: p its foot (x0, x1, y0, y1), out how far each step goes on each
    side (-x, +x, -y, +y). Brackets between the coffers. Gives the outline reached."""
    q = list(p)
    for i in range(steps):
        t = [q[0] - out[0], q[1] + out[1], q[2] - out[2], q[3] + out[3]]
        k.box(*t, z + i * rise, z + (i + 1) * rise + (0.05 if i < steps - 1 else 0), STONE if i % 2 else SHELL)
        q = t
    for n, (a, b) in enumerate(sides(p)):
        o = out[(2, 1, 3, 0)[n]] * steps
        if o < 1:
            continue
        with k.wall(a, b):
            l = math.dist(a, b)
            m = max(2, round(l / every))
            for i in range(m + 1):
                x = min(max(l * i / m, 0.6), l - 0.6)
                with k.frame(Matrix(((0, 0, 1, x - 0.55), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))):
                    k.plate([(0.4, z - rise * 1.6), (0.4, z + rise * steps - 0.2), (-o - 0.25, z + rise * steps - 0.2), (-o - 0.25, z + rise * (steps - 1))], 0, 1.1, STONE, STONE)
    return tuple(q)


def dee(cx, cy, w, d, gap, side, n=7):
    """Half of a round-ended shaft, split along y by a gap."""
    r = min(d / 2, (w - gap) / 2)
    o = [(gap / 2, -d / 2)] + [((w / 2 - r) + r * math.sin(PI / 2 * i / n), -d / 2 + r - r * math.cos(PI / 2 * i / n)) for i in range(n + 1)]
    o += [((w / 2 - r) + r * math.cos(PI / 2 * i / n), d / 2 - r + r * math.sin(PI / 2 * i / n)) for i in range(n + 1)] + [(gap / 2, d / 2)]
    if side < 0:
        o = [(-x, y) for x, y in reversed(o)]
    return [(cx + x, cy + y) for x, y in o]


def shaft(k, x, y, w, d, z0, z1, turn=0.0, head=True, mat=PIERS):
    """A tower of stairs and pipes: blind, round-ended, split by a slit of light; its plant overhead."""
    with k.at(x, y, 0, turn):
        for s, up in ((1, 0.0), (-1, -w * 0.5)):
            o = dee(0, 0, w, d, w * 0.13, s)
            k.loft([(o, z0), (o, z1 + up)], mat, STONE, STONE, (1,), [0] + [1] * 7 + [0] + [1] * 7 + [0, 0] if len(o) == 18 else None)
        k.box(-w * 0.1, w * 0.1, -d * 0.36, d * 0.36, z0, z1 - w * 0.7, GLOW)
        z = max(z0, -60) + 9
        while z < z1 - w:
            for s in (-1, 1):
                k.box(-w * 0.12, w * 0.12, s * d * 0.36 - 0.5, s * d * 0.36 + 0.5, z, z + 1.1, STONE)
            z += 9
        if head:
            h = w * 0.62
            k.box(-w * 0.5, w * 0.62, -d * 0.62, d * 0.62, z1 - h * 0.1, z1 + h * 0.25, SHELL)
            k.box(-w * 0.62, w * 0.75, -d * 0.76, d * 0.76, z1 + h * 0.25, z1 + h, STONE, ROOF)
            with k.wall((-w * 0.62, -d * 0.76), (w * 0.75, -d * 0.76)):
                for i in range(4):
                    k.box(w * (0.12 + 0.3 * i), w * (0.3 + 0.3 * i), z1 + h * 0.42, z1 + h * 0.82, -0.2, 0.7, MACHINE)
            k.lathe([(0, z1 + h - 0.2), (w * 0.2, z1 + h - 0.2), (w * 0.2, z1 + h * 1.5), (0, z1 + h * 1.5)], 12, [SHELL], (w * 0.2, 0), flags=(0, 1, 0))
            k.mast(-w * 0.35, d * 0.3, z1 + h, 0.25, w * 1.3)


def cannon(k, x, y, r, z, h, turn):
    """A cannon of light: a round tube cut aslant, its mouth to the sky."""
    n = 18
    with k.at(x, y, z, turn):
        v, f = [], []
        for rr, up in ((r, 0), (r, 1), (r * 0.8, 1), (r * 0.8, 0)):
            for i in range(n):
                a = TAU * i / n
                v.append((rr * math.cos(a), rr * math.sin(a), h * (0.72 + 0.42 * math.cos(a)) if up else (-0.4 if rr == r else h * 0.18)))
        for j in range(3):
            for i in range(n):
                q = (i + 1) % n
                f.append(((j * n + i, j * n + q, (j + 1) * n + q, (j + 1) * n + i), SHELL, 1 if j != 1 else 0, [(i * r * 0.35, 0), (i * r * 0.35 + r * 0.35, 0), (i * r * 0.35 + r * 0.35, h), (i * r * 0.35, h)] if j != 1 else None))
        f.append((tuple(range(3 * n, 4 * n)), GLOW, 0, None))
        f.append((tuple(reversed(range(n))), STONE, 0, None))
        k.put(v, f)


def cannons(k, spots, z, turn):
    for x, y, r, h in spots:
        cannon(k, x, y, r, z, h, turn)


def rim(k, p, z, h=1.3, w=0.6, mat=SHELL):
    """A low wall round a roof."""
    x0, x1, y0, y1 = p
    for q in ((x0, x1, y0, y0 + w), (x0, x1, y1 - w, y1), (x0, x0 + w, y0 + w, y1 - w), (x1 - w, x1, y0 + w, y1 - w)):
        k.box(*q, z - 0.3, z + h, mat)


def trough(k, x0, x1, y0, y1, z, h=1.2, tall=1.6, trees=0):
    """A concrete trough of earth, planted."""
    k.box(x0, x1, y0, y1, z - 0.3, z + h, SHELL, SOIL)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if x1 - x0 > y1 - y0:
        for e in (y0 + 0.6, cy, y1 - 0.6)[: 3 if y1 - y0 > 3 else 1]:
            k.hedge((x0 + 0.6, e), (x1 - 0.6, e), z + h, tall)
    else:
        for e in (x0 + 0.6, cx, x1 - 0.6)[: 3 if x1 - x0 > 3 else 1]:
            k.hedge((e, y0 + 0.6), (e, y1 - 0.6), z + h, tall)
    for i in range(trees):
        k.tree(k.rnd.uniform(x0 + 1, x1 - 1), k.rnd.uniform(y0 + 1, y1 - 1), z + h - 0.2, k.rnd.uniform(6, 10))


def stairs(k, x, y, w, z0, z1, turn, n=None):
    """An open flight, up along y."""
    with k.at(x, y, 0, turn):
        n = n or max(4, int((z1 - z0) / 0.7))
        run = (z1 - z0) * 1.5
        for i in range(n):
            k.box(-w / 2, w / 2, run * i / n, run * (i + 1) / n + 0.1, z0 + (z1 - z0) * max(0, i - 2) / n, z0 + (z1 - z0) * (i + 1) / n, STONE)
        for s in (-1, 1):
            v = [(s * w / 2 - 0.25, 0, z0 - 0.4), (s * w / 2 + 0.25, 0, z0 - 0.4), (s * w / 2 + 0.25, 0, z0 + 1.6), (s * w / 2 - 0.25, 0, z0 + 1.6)]
            v += [(a, run, c + z1 - z0) for a, _, c in v]
            k.put(v, [((0, 1, 2, 3), SHELL, 0, None), ((7, 6, 5, 4), SHELL, 0, None)] + [((i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4), SHELL, 0, None) for i in range(4)])


def terraces(k, x0, x1, y0, z, n, rise, tread, party=11.0, over=5.0, bridge=None):
    """A hill of flats across x, its planted steps toward -y, its back leaning out over what is behind."""
    m = max(2, round((x1 - x0) / party))
    y1 = y0 + n * tread + 5
    for i in range(n):
        a, h = y0 + i * tread, z + i * rise
        k.box(x0, x1, a + 1.8, y1 + over * i / n, h - 0.3, h + rise, BANDS, DECK)
        # (The edge of the floor over it, then its trough.)
        k.box(x0 - 0.2, x1 + 0.2, a + 0.4, a + 2.6, h + rise - 0.9, h + rise, SHELL, DECK)
        for j in range(m):
            u0, u1 = lerp(x0, x1, j / m) + 0.7, lerp(x0, x1, (j + 1) / m) - 0.7
            if (i * 2 + j * 3) % 7 != 0:
                k.box(u0, u1, a - 0.5, a + 0.9, h - 0.5, h + 0.95, STONE, SOIL)
                k.hedge((u0 + 0.3, a - 0.1), (u1 - 0.3, a - 0.1), h + 0.7, 1.7, 1.1)
            else:
                k.box(u0, u1, a - 0.4, a - 0.1, h - 0.5, h + 1.0, STONE)
    # Party walls, sloping with the hill.
    top = z + n * rise
    for j in range(m + 1):
        x = lerp(x0, x1, j / m)
        w = 0.9 if j in (0, m) else 0.55
        with k.frame(Matrix(((0, 0, 1, x - w / 2), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            e = 1.5
            k.plate([(y0 - 1.0, z - 0.5), (y1 + 0.4, z - 0.5), (y1 + over + 0.4, top + e), (y0 + n * tread + 1, top + e), (y0 - 1.0, z + e + 0.4)], 0, w, SHELL, SHELL)
    # The back: cells, leaning out floor by floor.
    for i in range(n):
        h, y = z + i * rise, y1 + over * i / n
        k.box(x0, x1, y - 0.2, y + 1.4, h + rise - 0.7, h + rise, SHELL)
    y = y0 + n * tread
    k.box(x0, x1, y + 1, y1 + over + 0.6, top - 0.2, top + 0.7, SHELL, ROOF)
    return y1 + over, top + 0.7


def bridge(k, a, b, z, w=3.4, h=3.6, glass=BANDS):
    """A closed bridge: a glazed tube between two trays."""
    with k.wall(a, b):
        l = math.dist(a, b)
        k.box(0, l, z - 0.8, z + 0.3, -w / 2, w / 2, SHELL)
        k.box(0, l, z + 0.2, z + h - 0.5, -w / 2 + 0.35, w / 2 - 0.35, glass)
        k.box(0, l, z + h - 0.7, z + h + 0.2, -w / 2 - 0.2, w / 2 + 0.2, SHELL, ROOF)
        for i in range(1, max(2, int(l / 5))):
            x = l * i / max(2, int(l / 5))
            k.box(x - 0.25, x + 0.25, z, z + h, -w / 2, w / 2, SHELL)


def plant_(k, x, y, z, a, s):
    """What stands on roofs: a louvred box, a pair of stacks, a tank."""
    r = random.Random(s)
    with k.at(x, y, z, r.choice((0, PI / 2))):
        k.box(-a, a, -a * 0.6, a * 0.6, -0.3, a * 0.75, STONE, ROOF)
        for i in range(5):
            k.box(-a * 0.85, a * 0.85, -a * 0.6 - 0.25, a * 0.6 + 0.25, a * (0.12 + 0.12 * i), a * (0.17 + 0.12 * i), MACHINE)
        k.box(-a * 0.9, -a * 0.2, -a * 0.4, a * 0.4, a * 0.7, a * 1.1, SHELL, ROOF)
        for q in (0.25, 0.65):
            k.lathe([(0, a * 0.7), (a * 0.14, a * 0.7), (a * 0.14, a * 1.5), (0, a * 1.5)], 10, SHELL, (a * q, 0), flags=(0, 1, 0))


def pan(k, p, z, s, gardens=1):
    """A roof put in order: a rim, a bed or two of green, plant in a corner, pavers between."""
    r = random.Random(s)
    rim(k, p, z)
    w, d = p[1] - p[0], p[3] - p[2]
    if min(w, d) < 7:
        return
    q = r.random()
    if gardens:
        if w > d:
            trough(k, p[0] + 1.5, p[0] + w * 0.45, p[2] + 1.4, p[2] + min(d * 0.4, 7), z, 0.9, 1.5, trees=2)
        else:
            trough(k, p[0] + 1.4, p[0] + min(w * 0.4, 7), p[2] + 1.5, p[2] + d * 0.45, z, 0.9, 1.5, trees=2)
    plant_(k, p[1] - min(w * 0.22, 6), p[3] - min(d * 0.28, 6), z, min(w, d) * 0.17, s)


def court_things(k, p, z, s):
    """An open roof one walks on: a line of light slots, low walls to sit by, a stair hut, beds, a pavilion of
    fins."""
    r = random.Random(s)
    x0, x1, y0, y1 = p
    w, d = x1 - x0, y1 - y0
    long = w >= d
    m = int((w if long else d) / 5)
    for i in range(m):
        t = (i + 0.5) / m
        c = (lerp(x0, x1, t), y0 + d * 0.14) if long else (x0 + w * 0.14, lerp(y0, y1, t))
        if i % 3 != 2:
            a = (1.6, 0.7) if long else (0.7, 1.6)
            k.box(c[0] - a[0], c[0] + a[0], c[1] - a[1], c[1] + a[1], z - 0.3, z + 0.7, SHELL)
            k.box(c[0] - a[0] + 0.3, c[0] + a[0] - 0.3, c[1] - a[1] + 0.3, c[1] + a[1] - 0.3, z, z + 0.75, GLOW)
        else:
            k.tree(*c, z, r.uniform(5, 7.5))
    c = (x0 + w * 0.7, y0 + d * 0.62)
    a, b = min(w * 0.18, 8), min(d * 0.2, 7)
    k.box(c[0] - a, c[0] + a, c[1] - b, c[1] + b, z, z + 4.2, BANDS, ROOF)
    for q in sides((c[0] - a, c[0] + a, c[1] - b, c[1] + b)):
        crate(k, *q, z + 0.2, z + 4.0, 2.6, 4, 1.4, None, 99, 0.8)
    k.box(c[0] - a - 2, c[0] + a + 2, c[1] - b - 2, c[1] + b + 2, z + 4, z + 5, SHELL, ROOF)
    for q in range(4):
        with k.at(x0 + w * 0.3, y0 + d * 0.55, 0, 0.4):
            k.box(-6 + q * 1.4, 6 - q * 1.4, -4.4 + q * 1.2, 4.4 - q * 1.2, z - 0.4, z + 0.45 * (q + 1), SHELL if q % 2 else STONE, SOIL if q == 3 else DECK)
    k.tree(x0 + w * 0.3, y0 + d * 0.55, z + 1.6, 9)


def feet(k, s, half=42.0, top=33.0, reach=52.0, gap=15.5, skip=()):
    """What carries it all: a dark core, blades in pairs before it, from the abyss up; galleries hung between them,
    rarer and rarer downward."""
    r = random.Random(s)
    k.mass(-half, half, -half, half, DEEP, top + 1, BANDS, foot=8)
    n = round(2 * half / gap)
    for side in range(4):
        with k.side(side, half):
            for i in range(n + 1):
                x = lerp(2.5, 2 * half - 2.5, i / n)
                if (side, i) in skip:
                    continue
                o = reach - half
                for dx in (-1.7, 1.7) if i % 2 == 0 else (0,):
                    k.box(x + dx - 0.8, x + dx + 0.8, DEEP, top, -0.5, o - (0 if i % 2 == 0 else 3), STONE)
                if i % 2 == 0:
                    for z in (-24, -96, -210, -380, -620):
                        k.box(x - 3.0, x + 3.0, z, z + 5, 0, o + 0.6, STONE)
            z = 6.0
            while z > -1500:
                i = r.randrange(n)
                j = min(n, i + r.randint(1, 4))
                a, b = lerp(2.5, 2 * half - 2.5, i / n), lerp(2.5, 2 * half - 2.5, j / n)
                d = r.uniform(3.5, 8.5)
                k.box(a, b, z, z + 1.0, -0.3, d, SHELL, DECK)
                k.box(a, b, z + 1.0, z + 2.2, d - 0.3, d, STONE)
                k.box(a + 0.5, b - 0.5, z - 0.35, z - 0.1, d - 1.2, d - 0.8, LAMP)
                if r.random() < 0.5:
                    c = r.uniform(a, b - 6)
                    tube(k, c, c + r.uniform(5, 9), z + 1, z + 6, -0.3, d + r.uniform(0.5, 4))
                z -= r.uniform(9, 20) * (1 + abs(z) / 160)
            for i in range(5):
                x, t = r.uniform(4, 2 * half - 4), r.uniform(0.35, 0.9)
                k.box(x - t, x + t, DEEP, r.uniform(-40, 26), 0.2, 0.2 + 2 * t, TRIM)


def table(k, half=43.0, z=30.0, reach=54.5):
    """The great corbelled table on the blades."""
    o = (reach - half) / 3
    corbel(k, (-half, half, -half, half), z, 3, 3.4, (o,) * 4, every=7.2)
    return z + 10.2


def street_front(k, a, b, z0, z1, s):
    """A side of the storey under the roofs: cells, then a blind length with thrown-out boxes, then a great loggia
    with trees; never the same length twice."""
    r = random.Random(s)
    l = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    at = lambda t: (a[0] + ux * t, a[1] + uy * t)
    kinds = ["cells", "blind", "cells", "loggia"]
    r.shuffle(kinds)
    cut = [0.0]
    for w in (r.uniform(0.2, 0.3), r.uniform(0.2, 0.3), r.uniform(0.2, 0.28)):
        cut.append(cut[-1] + w)
    cut = [c * l for c in cut] + [l]
    for q, t0, t1 in zip(kinds, cut, cut[1:]):
        if q == "cells":
            crate(k, at(t0), at(t1), z0, z1, 5.2, 4.7, 3.0, wave(r.choice((1, -1)), r.randrange(9)))
        elif q == "blind":
            with k.wall(at(t0), at(t1)):
                w = t1 - t0
                k.box(0.5, w - 0.5, z0 - 1, z1 + 2.4, -0.4, 2.2, PIERS, DECK)
                for i in range(3):
                    x, y = w * (0.14 + 0.26 * i), lerp(z0, z1 - 5.4, ((i * 2) % 3) / 2.0)
                    tube(k, x, x + w * 0.2, y + 0.4, y + 5.2, 2.0, 5.4 - i * 0.6)
        else:
            with k.wall(at(t0), at(t1)):
                w = t1 - t0
                for x in (0.9, w - 0.9):
                    fin(k, x, 2.4, 1.6, 4.0, z0 - 1.5, z1 + 0.6)
                k.box(0, w, z0 - 1.2, z0 + 0.4, -0.3, 5.0, SHELL, DECK)
                k.box(0, w, z1 - 1.2, z1 + 0.4, -0.3, 3.4, SHELL, DECK)
                k.box(0.6, w - 0.6, z0 + 0.4, z0 + 1.7, 3.6, 5.0, STONE, SOIL)
                k.box(1.5, w - 1.5, z1 - 1.7, z1 - 1.35, 0.4, 0.9, LAMP)
                for i in range(int(w / 6)):
                    k.tree(4 + 6 * i, z0 + 0.4, 2.4, r.uniform(6, 8.5))
                for i in range(int(w / 1.7)):
                    k.bush(1.4 + 1.7 * i, z0 + 1.4, 4.6, r.uniform(0.9, 2.0))


def ring_floor(k, hole, z0, z1, s, half=51.0):
    """The storey between the table and the roofs, round a court: its four wings, their fronts."""
    x0, x1, y0, y1 = hole
    for p in ((-half, half, -half, y0), (-half, half, y1, half), (-half, x0, y0 - 0.1, y1 + 0.1), (x1, half, y0 - 0.1, y1 + 0.1)):
        k.box(*p, z0 - 0.5, z1, BANDS, ROOF)
    for n, (a, b) in enumerate(sides((-half, half, -half, half))):
        street_front(k, a, b, z0 + 0.8, z1 - 0.6, s + n)
    for n, (b, a) in enumerate(sides(hole)):
        crate(k, a, b, z0 + 0.6, z1 - 0.5, 6.5, 5.2, 1.6, None, strong=99, wide=1.1)
    for q in sides((-half, half, -half, half)):
        with k.wall(*q):
            sill(k, -0.6, 2 * half + 0.6, z1 + 0.5, 1.6, 1.2, 1.4, STONE)


# ---- Blocks ----

def bloc_tete(k, s=1):
    """A council on four piers, wider at each floor, hung out over the street; a court of water; a hill of flats."""
    feet(k, s)
    z0 = table(k)
    z = 57.0
    hole = (-36, -4, -26, 10)
    ring_floor(k, hole, z0, z, s + 10)
    # The court.
    k.box(-33, -8, -23, -6, z0 - 0.2, z0 + 0.5, SHELL, WATER)
    rim(k, (-33.6, -7.4, -23.6, -5.4), z0, 0.9, 0.7)
    for i in range(4):
        k.box(-31 + 6 * i, -27.6 + 6 * i, -9.6 + 1.5 * (i % 2), -6.4 + 1.5 * (i % 2), z0, z0 + 0.95, SHELL)
    trough(k, -34, -14, 1, 8, z0, 1.0, 1.6, trees=6)
    stairs(k, -9, -5, 5, z0, z0 + 8, 0)
    # The hill of flats.
    y, top = terraces(k, -50, 34, 14, z, 7, 4.2, 3.7)
    pan(k, (-46, -6, 42, 49), top - 0.2, s + 3, 0)
    cannons(k, [(4, 45, 2.0, 5.5), (10, 45.5, 2.0, 5.5), (16, 45, 2.0, 5.5)], top - 0.2, -PI / 2)
    # The council.
    cx, cy = 27.0, -22.0
    for dx in (-9, 9):
        for dy in (-8, 8):
            k.box(cx + dx - 1.4, cx + dx + 1.4, cy + dy - 3.2, cy + dy + 3.2, z - 0.5, z + 15, STONE)
    k.box(cx - 6, cx + 6, cy - 5, cy + 5, z - 0.5, z + 14, GLOW)
    p = corbel(k, (cx - 12, cx + 12, cy - 12, cy + 12), z + 13, 4, 3.3, (2.4, 4.4, 4.4, 2.0), every=5.5)
    t = z + 13 + 13.2
    q = (p[0] + 2.4, p[1] - 2.4, p[2] + 2.4, p[3] - 2.4)
    k.box(*q, t - 0.5, t + 12.4, BANDS, ROOF)
    for n, (a, b) in enumerate(sides(q)):
        crate(k, a, b, t + 0.3, t + 12, 5.0, 5.9, 3.0, wave(1, n, 0.22, 0.34, 0.4), strong=3)
    k.box(p[0] - 0.6, p[1] + 0.6, p[2] - 0.6, p[3] + 0.6, t + 12, t + 14.2, SHELL, ROOF)
    rim(k, (p[0], p[1], p[2], p[3]), t + 14.2, 1.2)
    roof = t + 14.2
    trough(k, p[0] + 2, p[0] + 9, p[2] + 3, p[3] - 3, roof, 1.0, 1.7, trees=5)
    cannons(k, [(cx + 2 + 6.4 * i, cy - 9 + 6.2 * j, 2.3 - 0.3 * j, 7.5 - 1.3 * j) for i in range(3) for j in range(3) if (i, j) != (0, 0)], roof, PI * 0.75)
    plant_(k, cx + 5, p[3] - 6, roof, 4.0, s + 5)
    # Stairs apart, their bridges.
    shaft(k, 47, 26, 7, 10, z0 - 30, 138, 0)
    shaft(k, -3, -50, 6, 9, DEEP, 94, PI / 2)
    bridge(k, (47, 20), (45, p[3] - 1), t + 3.2)
    bridge(k, (43, 28), (34, 30), 79)
    bridge(k, (2, -46), (p[0] + 1, cy - 3), t + 4)
    # The low roofs.
    pan(k, (-50, -9, -50.4, -28), z, s + 7)
    cannons(k, [(-14 - 6.2 * i, -33.5, 1.9, 5.0) for i in range(3)], z, PI / 2)
    pan(k, (-50, -38, -26, -4), z, s + 8, 0)
    pan(k, (-2, 50, -2, 12), z, s + 9)
    court_things(k, (0, 49, -50, -36), z, s + 11)
    court_things(k, (-3, 14, -34, -4), z, s + 12)
    court_things(k, (-33, -12, -50, -36), z, s + 13)
    pan(k, (36.5, 50, 34, 50), z, s + 2, 0)


def bloc_vallee(k, s=2):
    """Two hills of flats face to face over a valley of gardens, open to the void at both ends."""
    feet(k, s)
    z0 = table(k)
    z = 54.0
    ring_floor(k, (-30, 30, -9, 9), z0, z, s + 10)
    trough(k, -28, 28, -7, -2, z0, 1.0, 1.7, trees=9)
    k.box(-28, 28, 0.5, 6.5, z0 - 0.2, z0 + 0.7, SHELL, WATER)
    y, top = terraces(k, -50, 50, 12, z, 8, 4.2, 3.4, 12.5)
    cannons(k, [(-40 + 6 * i, 45.5, 2.0, 5.5) for i in range(5)], top - 0.2, PI)
    plant_(k, 20, 45, top, 4, s)
    with k.at(0, 0, 0, PI):
        y, top2 = terraces(k, -50, 22, 12, z, 5, 4.2, 4.6, 12)
        pan(k, (-46, 18, 36, 46), top2 - 0.2, s + 4)
        k.box(26, 50, 14, 50, z, z + 9, BANDS, ROOF)
        for a, b in sides((26, 50, 14, 50)):
            crate(k, a, b, z + 0.5, z + 8.8, 6, 4.2, 2.2, wave(1, s))
        pan(k, (26, 50, 14, 50), z + 9, s + 5)
    shaft(k, 50, 0, 6.5, 10, DEEP, 116, PI / 2)
    for x, h in ((44, 74), (-44, 70)):
        bridge(k, (x, -24), (x, 27), h)


def bloc_ruche(k, s=3):
    """A heap of rooms, each a box of its own thrown out over the one under it, round a hollow."""
    r = random.Random(s)
    feet(k, s)
    z0 = table(k)
    z = 54.0
    ring_floor(k, (-12, 14, -14, 12), z0, z, s + 10)
    n = 9
    for j in range(n):
        h, half = z + j * 5.6, 46 - 3.9 * j + (3.2 if j % 3 == 1 else 0)
        if j > 5:
            half -= 2
        for side in range(4):
            if j > 6 and side in (0, 3):
                continue
            with k.side(side, half):
                w = 9.0
                m = int(2 * half / (w + 2.2))
                for i in range(m):
                    if r.random() < 0.13 + 0.03 * j:
                        continue
                    x = (2 * half) * (i + 0.5) / m + (2.2 if j % 2 else -2.2)
                    if not w / 2 < x < 2 * half - w / 2:
                        continue
                    o = r.choice((0.0, 1.5, 3.4, 5.4))
                    tube(k, x - w / 2, x + w / 2, h, h + 5.3, -13, o, 0.6, 1.6, r.choice((SHELL, SHELL, STONE)))
                    if r.random() < 0.5:
                        k.box(x - w / 2 + 0.4, x + w / 2 - 0.4, h + 5.2, h + 6.1, o - 3.4, o - 0.3, STONE, SOIL)
                        for q in range(4):
                            k.bush(x - 3.2 + 2.1 * q, h + 6.0, o - 1.4, r.uniform(0.9, 1.9))
    shaft(k, 2, 0, 7.5, 10, z0, 122, PI / 4)


def bloc_rotonde(k, s=4):
    """A round hall widening upward on a ring of blades, open in its middle; steps down to a square of water."""
    feet(k, s)
    z0 = table(k)
    z = 54.0
    ring_floor(k, (-44, -14, -44, -16), z0, z, s + 10)
    k.box(-42, -17, -42, -28, z0 - 0.2, z0 + 0.6, SHELL, WATER)
    trough(k, -42, -20, -25, -19, z0, 1.0, 1.6, trees=6)
    cx, cy = 14.0, 13.0
    m = 28
    for i in range(m):
        with k.at(cx, cy, 0, TAU * i / m):
            with k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0.55), (0, 1, 0, 0), (0, 0, 0, 1)))):
                k.plate([(17, z - 0.5), (22, z - 0.5), (25.5, z + 14), (37, z + 27), (37, z + 40), (33, z + 40), (24, z + 26), (17, z + 12)], 0, 1.1, SHELL, SHELL)
    k.hoop([(15, z - 0.5), (19, z - 0.5), (19, z + 14), (15, z + 14)], 56, [BANDS, BANDS, BANDS, BANDS], (cx, cy))
    for j in range(5):
        r0 = 21 + 2.9 * j
        k.hoop([(16, z + 13 + 3.0 * j), (r0 + 3, z + 13 + 3.0 * j), (r0 + 3, z + 14.2 + 3.0 * j), (16, z + 14.2 + 3 * j)], 84, [STONE, SHELL, STONE, STONE], (cx, cy))
        k.hoop([(16, z + 14 + 3.0 * j), (r0 + 1.0, z + 14 + 3.0 * j), (r0 + 1.0, z + 16.2 + 3.0 * j), (16, z + 16.2 + 3 * j)], 84, [BANDS] * 4, (cx, cy))
    for j in range(3):
        h = z + 28.4 + 4 * j
        k.hoop([(20, h), (34.4, h), (34.4, h + 3.2), (20, h + 3.2)], 84, [BANDS, BANDS, ROOF, BANDS], (cx, cy))
        k.hoop([(19, h + 3.0), (36, h + 3.0), (36, h + 4.1), (19, h + 4.1)], 84, [STONE, SHELL, ROOF, SHELL], (cx, cy))
    k.hoop([(34.4, z + 39), (37.6, z + 39), (37.6, z + 42), (34.4, z + 42)], 84, SHELL, (cx, cy))
    for i in range(16):
        a = TAU * i / 16
        if i % 4:
            cannon(k, cx + 27.5 * math.cos(a), cy + 27.5 * math.sin(a), 1.8, z + 40.4, 5.4, a)
        else:
            k.tree(cx + 27 * math.cos(a), cy + 27 * math.sin(a), z + 40.4, 7)
    k.lathe([(0, z), (15.2, z), (15.2, z + 1), (0, z + 1)], 40, [SHELL, SHELL, SOIL], (cx, cy), flags=(0, 1, 0))
    for i in range(12):
        k.tree(cx + 9 * math.cos(i * 2.4) * (i % 3 + 1) / 3, cy + 9 * math.sin(i * 2.4) * (i % 3 + 1) / 3, z + 1, k.rnd.uniform(7, 12))
    shaft(k, -14, 41, 7, 10, z0 - 30, 126, 0)
    bridge(k, (-10, 38), (-6, 34), z + 31)
    k.box(-6, 38, -50, -30, z, z + 8.6, BANDS, ROOF)
    for a, b in sides((-6, 38, -50, -30)):
        crate(k, a, b, z + 0.5, z + 8.4, 5.6, 4.2, 2.4, wave(-1, s))
    pan(k, (-6, 38, -50, -30), z + 8.6, s)
    pan(k, (-50, -30, -10, 48), z, s + 1)
    court_things(k, (-12, 50, -28, -16), z, s + 11)
    court_things(k, (-28, -8, 22, 50), z, s + 12)
    cannons(k, [(-40, 10 + 6.4 * i, 2.2, 6.0) for i in range(4)], z, 0.0)


def bloc_place(k, s=5):
    """An open square: steps going down to still water, a wood in rows, a roof as heavy as a hill on seven blades."""
    feet(k, s)
    z0 = table(k)
    z = 50.0
    ring_floor(k, (-30, 14, -34, 10), z0 - 3, z, s + 10)
    for i in range(6):
        a = 1.9 * i
        if i == 5:
            k.box(-30 + a, 14 - a, -34 + a, 10 - a, z0 - 4, z - 9.2, STONE, WATER)
            continue
        for q in ((-30 + a, 14 - a, -34 + a, -32.1 + a), (-30 + a, 14 - a, 8.1 - a, 10 - a), (-30 + a, -28.1 + a, -34 + a, 10 - a), (12.1 - a, 14 - a, -34 + a, 10 - a)):
            k.box(*q, z0 - 4, z - 1.4 * (i + 1), SHELL, DECK)
    for i in range(5):
        k.box(-17 + 5 * i, -13.6 + 5 * i, -13 + 1.2 * (i % 2), -9.6 + 1.2 * (i % 2), z0 - 4, z - 8.6, SHELL)
    # The roof on its blades: hollow below, a garden above.
    for i in range(7):
        x = -44 + 14.6 * i
        with k.frame(Matrix(((0, 0, 1, x - 0.9), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            k.plate([(20, z - 1), (27, z - 1), (29, z + 14), (46, z + 24), (46, z + 27), (14, z + 27), (14, z + 24), (20, z + 14)], 0, 1.8, SHELL, SHELL)
    k.box(-49, 49, 12, 48, z + 26, z + 28, SHELL, ROOF)
    k.box(-49, 49, 12, 14, z + 23.4, z + 31, STONE)
    k.box(-49, 49, 46, 48, z + 23.4, z + 31, STONE)
    k.box(-49, -47, 14, 46, z + 23.4, z + 31, STONE)
    k.box(47, 49, 14, 46, z + 23.4, z + 31, STONE)
    for j in range(5):
        k.box(-47, 47, 18.6 + 5.6 * j, 19.6 + 5.6 * j, z + 23.8, z + 26.2, SHELL)
    trough(k, -45, 20, 16, 30, z + 28, 1.0, 1.8, trees=16)
    cannons(k, [(27 + 6.2 * i, 22 + 6.4 * j, 2.2, 6.4) for i in range(3) for j in range(3)], z + 28, PI * 1.25)
    plant_(k, -20, 39, z + 28, 4.4, s)
    k.box(-40, 40, 24, 26, z - 0.5, z + 13, GLOW)
    for i in range(4):
        for j in range(8):
            k.tree(23 + 7 * i, -44 + 7 * j, z + 0.4, k.rnd.uniform(6, 8.5))
            k.box(21.6 + 7 * i, 24.4 + 7 * i, -45.4 + 7 * j, -42.6 + 7 * j, z - 0.3, z + 0.5, SHELL, SOIL)
    court_things(k, (-50, -33, -46, 8), z, s + 3)
    rim(k, (-51, 51, -51, 51), z, 1.2)


# ---- Towers ----

def body(k, p, z0, z1, pitch, storey, deep, s, strong=4, w=(1, 0.18, 0.3, 0.38)):
    """A length of tower: a glazed core in a wall of cells, its corners blind."""
    q = (p[0] + deep, p[1] - deep, p[2] + deep, p[3] - deep)
    k.box(*q, z0 - 0.5, z1, BANDS, ROOF)
    for n, (a, b) in enumerate(sides(q)):
        crate(k, a, b, z0 + 0.4, z1 - 0.4, pitch, storey, deep, wave(w[0] * (1 if n % 2 else -1), s + n, *w[1:]), strong, wide=pitch * 0.24)
    for x, sx in ((p[0], 1), (p[1], -1)):
        for y, sy in ((p[2], 1), (p[3], -1)):
            k.box(min(x, x + sx * deep * 1.7), max(x, x + sx * deep * 1.7), min(y, y + sy * deep * 1.7), max(y, y + sy * deep * 1.7), z0 - 1, z1 + 1, PIERS, ROOF)


def tour_marteau(k, s=1):
    """It widens as it rises: three great bodies, each hung out further than the one that carries it, a free storey
    of gardens under each; the shafts of its lifts apart, all the way up."""
    feet(k, s, 38, 33, 48, 15)
    z0 = table(k, 39, 30, 50)
    pan(k, (-50, 50, -50, -31), z0, s, 1)
    pan(k, (-50, 50, 31, 50), z0, s + 1, 1)
    pan(k, (32, 50, -28, 28), z0, s + 2, 1)
    cannons(k, [(38 + 5 * (i % 2), -20 + 6.2 * i, 2.0, 6) for i in range(4)], z0, 0)
    p = (-24, 16, -18, 18)
    z = z0 + 14
    parts = ((168, (0.2, 4.4, 1.4, 2.0)), (160, (0.8, 4.0, 4.0, 0.6)), (150, (0.6, 4.4, 1.6, 2.4)), (62, None))
    for x in (-21, -9, 2, 13):
        for y in (-13, 13):
            k.box(x - 1.6, x + 1.6, y - 4, y + 4, z0 - 1, z + 2, STONE)
    k.box(-15, 8, -9, 9, z0, z + 1, GLOW)
    for i, (h, out) in enumerate(parts):
        if i == 3:
            break
        body(k, p, z, z + h, 5.8 + i * 0.4, 6.1, 3.0 + 0.4 * i, s + 5 * i, w=(1, 0.16, 0.28, 0.36))
        # Machines: a blind belt.
        k.box(p[0] - 0.5, p[1] + 0.5, p[2] - 0.5, p[3] + 0.5, z + h - 1, z + h + 6, STONE, DECK)
        z += h + 6
        # The free storey: blades, trees, light; then the corbel of the next.
        inner = (p[0] + 7, p[1] - 7, p[2] + 6, p[3] - 6)
        k.box(*inner, z - 0.5, z + 15, GLOW)
        for a, b in sides((p[0] + 2, p[1] - 2, p[2] + 2, p[3] - 2)):
            with k.wall(a, b):
                l = math.dist(a, b)
                m = round(l / 11)
                for q in range(m + 1):
                    x = lerp(1.2, l - 1.2, q / m)
                    k.box(x - 0.8, x + 0.8, z - 0.5, z + 15, -5, 0.8, STONE)
                for q in range(m):
                    k.tree(l * (q + 0.5) / m, z, -0.6, 7.5)
        for a, b in sides((p[0] + 0.6, p[1] - 0.6, p[2] + 0.6, p[3] - 0.6)):
            k.hedge(a, b, z + 0.2, 1.8, 1.8)
        z += 14
        if i < 2:
            grow = parts[i][1]
            p = corbel(k, p, z, 5, 4.4, grow, every=7.5)
            z += 22
        else:
            # The head: the widest, short, deep-celled, quite blind on one side.
            p = corbel(k, p, z, 5, 4.0, (1.4, 4.0, 3.6, 3.0), every=7.5)
            z += 20
            body(k, p, z, z + 44, 9.0, 11, 5.0, s + 40, 3, (1, 0.25, 0.4, 0.5))
            k.box(p[0] - 1, p[1] + 1, p[2] - 1, p[3] + 1, z + 43, z + 48, SHELL, ROOF)
            z += 48
            pan(k, (p[0], p[1], p[2], p[3]), z, s + 9, 0)
            court_things(k, (p[0] + 20, p[1] - 34, p[2] + 4, p[2] + 26), z, s + 3)
            court_things(k, (p[0] + 16, p[1] - 22, p[3] - 24, p[3] - 3), z, s + 4)
            cannons(k, [(p[1] - 10 - 9 * a, p[2] + 9 + 9 * b, 3.3, 11 - 2 * b) for a in range(3) for b in range(3)], z, 0.8)
            trough(k, p[0] + 3, p[0] + 14, p[2] + 6, p[3] - 8, z, 1.2, 2.2, trees=8)
    # The shafts.
    shaft(k, -45, -8, 10, 14, DEEP, z + 30, 0)
    shaft(k, -39, 13, 7.5, 10, DEEP, z - 330, 0)
    for h in range(96, int(z) - 20, 42):
        bridge(k, (-42, -8), (-21, -8), h, 4.2, 4.4)
        if h < z - 370:
            bridge(k, (-36, 13), (-21, 12), h + 18, 3.6, 4.0)
    for i in range(int((z - 100) / 70)):
        k.box(-52, -49.5, -10, -6, 110 + 70 * i, 124 + 70 * i, MACHINE)


def tour_voiles(k, s=2):
    """Three slabs of flats, unequal, turned round a bundle of shafts that goes higher than them all."""
    feet(k, s, 38, 33, 48, 15)
    z0 = table(k, 39, 30, 50)
    pan(k, (-50, -4, -50, -30), z0, s, 1)
    pan(k, (10, 50, 30, 50), z0, s + 1, 1)
    for turn, h, l in ((0.35, 420, 46), (0.35 + TAU / 3, 330, 42), (0.35 + 2 * TAU / 3, 500, 40)):
        with k.at(0, 0, 0, turn):
            z, step = z0, 0
            while z < h:
                t = min(104, h - z + 20)
                c = 1.6 * step
                p = (9, 9 + l + c, -9.5 - c * 0.3, 9.5 + c * 0.3)
                for x in range(14, int(p[1]) - 2, 9):
                    k.box(x - 0.9, x + 0.9, -8, 8, z - 1, z + 11, STONE)
                k.box(9, p[1] - 9, -4, 4, z - 0.5, z + 10.5, GLOW)
                z += 10
                q = (p[0], p[1] - 2.4, p[2] + 2.4, p[3] - 2.4)
                k.box(*q, z - 0.8, z + t, BANDS, ROOF)
                k.box(p[0], p[1], p[2], p[3], z - 1.6, z, SHELL)
                sd = sides(q)
                crate(k, *sd[0], z + 0.4, z + t, 6.0, 5.4, 2.6, wave(1, s + step, 0.14, 0.2, 0.34))
                crate(k, *sd[2], z + 0.4, z + t, 6.0, 5.4, 2.6, wave(-1, s + step, 0.14, 0.2, 0.34))
                k.box(p[1] - 2.6, p[1] + 1.4, p[2] - 0.4, p[3] + 0.4, z - 6, z + t + 3, PIERS, ROOF)
                z += t
                step += 1
            pan(k, (p[0], p[1] - 3, p[2] + 1, p[3] - 1), z, s, 1)
            cannons(k, [(18 + 7 * i, 0, 2.6, 8) for i in range(3)], z, 0)
    shaft(k, 0, 0, 17, 17, DEEP, 575, 0.35 + PI / 2)
    for a, h in ((1.4, 548), (3.5, 470), (5.6, 523)):
        shaft(k, 10.5 * math.cos(a), 10.5 * math.sin(a), 8, 9, z0, h, a, head=False)


def tour_fagot(k, s=3):
    """A bundle of round shafts of unequal height, ribbed, their drums of rooms pushed out at different levels
    like the knots of a cane."""
    feet(k, s, 38, 33, 48, 15)
    z0 = table(k, 39, 30, 50)
    pan(k, (-50, 50, -50, -32), z0, s, 1)
    pan(k, (-50, -30, -28, 50), z0, s + 1, 1)
    r = random.Random(s)
    for i, (x, y, w, h) in enumerate(((-13, -11, 15, 430), (15, -8, 13, 560), (-2, 15, 16, 640), (22, 18, 10, 350), (-22, 13, 9, 300))):
        n = 40
        o = [(x + (w + (0.55 if q % 2 else -0.55)) * math.cos(TAU * q / n), y + (w + (0.55 if q % 2 else -0.55)) * math.sin(TAU * q / n)) for q in range(n)]
        k.loft([(o, z0 - 1), (o, h)], PIERS, ROOF, STONE)
        z = z0 + 26 + 17 * i
        knot = 0
        while z < h - 30:
            m = r.choice((4, 6, 8)) if knot else 9
            big = w + (7.5 if h - z < 110 else 4.6)
            for j in range(m):
                a = z + 4.6 * j
                up = min(1.0, (j + 1.2) / 3.0)
                rr = w + (big - w) * up
                k.hoop([(w - 1, a), (rr - 1.8, a), (rr - 1.8, a + 4.2), (w - 1, a + 4.2)], 36, [BANDS] * 4, (x, y))
                k.hoop([(w - 1, a - 0.6), (rr - 0.6, a - 0.6), (rr + 0.3, a + 1.0), (rr - 0.1, a + 1.0), (rr - 0.5, a + 0.2), (w - 1, a + 0.2)], 36, [STONE, SHELL, SHELL, SHELL, DECK, SHELL], (x, y))
            top = z + 4.6 * m
            k.lathe([(0, top - 1), (big - 0.8, top - 0.6), (big + 0.4, top + 1.6), (big - 0.2, top + 1.6), (big - 0.8, top + 0.4), (0, top + 0.4)], 36, [STONE, SHELL, SHELL, SHELL, SOIL], (x, y))
            for q in range(18):
                k.bush(x + (big - 1.6) * math.cos(TAU * q / 18), y + (big - 1.6) * math.sin(TAU * q / 18), top + 0.4, r.uniform(1.2, 2.6))
            z = top + r.uniform(36, 84)
            knot += 1
        k.lathe([(0, h - 2), (w * 0.72, h - 2), (w * 0.72, h + 9), (w * 1.12, h + 14), (w * 1.12, h + 22), (0, h + 22)], 36, [STONE, BANDS, STONE, SHELL, ROOF], (x, y), flags=(0, 1, 1, 1, 0))
        k.mast(x, y, h + 21, 0.5, 26)
    for z in range(130, 420, 58):
        bridge(k, (-8, -8), (10, -6), z)
        bridge(k, (10, 0), (2, 8), z + 27)


# ---- Matters ----

def concrete(g, sky, light, dark, ribs=False, panel=(3.6, 2.4), smooth=False):
    """Raw concrete: the boards of its forms, its lifts, patches, long stains under each edge, green where it stays
    wet."""
    u, v = g.uv
    drop, rise = g.drop
    own = g.own
    n = g.noise(g.at, 0.045, 4.0)
    c = g.mix(g.smooth(n, 0.3, 0.7), dark, light)
    pu, pv = u / panel[0], v / panel[1]
    pour = g.white(g.xyz(g.floor(pu), g.floor(pv), own * 31.0))
    tone = 0.90 + 0.17 * pour[0] + 0.14 * (own - 0.5)
    fj = g.max(g.abs(g.fract(pu) - 0.5), g.abs(g.fract(pv) - 0.5) + 0.004)
    joint = g.smooth(fj, 0.476, 0.494)
    board = g.white(g.xyz(g.floor(u / 0.24), g.floor(pv), 3.0))
    if not smooth:
        tone = tone * (0.95 + 0.10 * board[0])
    fine = g.noise(g.at, 1.6, 4.0, 0.65)
    tone = tone * (0.82 + 0.36 * fine)
    # Rain: long dark runs from the top of each face, white ones of lime from the joints.
    run = g.noise(g.xyz(u * 0.8, v * 0.035, own * 9.0), 1.0, 5.0, 0.6)
    thick = g.noise(g.xyz(u * 0.13, v * 0.01, own * 5.0), 1.0, 2.0)
    wall = 1.0 - g.smooth(g.abs(g.up), 0.5, 0.8)
    stain = g.smooth(run, 0.43, 0.68) * (0.25 + 0.75 * g.exp(0.0 - drop / 11.0)) * g.smooth(thick, 0.25, 0.6) * wall
    lime = g.smooth(g.noise(g.xyz(u * 1.7 + 40.0, v * 0.05, own * 3.0), 1.0, 3.0), 0.64, 0.74) * g.exp(0.0 - drop / 20.0) * wall
    ao = g.ao(3.5)
    grime = g.smooth(ao, 0.85, 0.25)
    level = g.smooth(g.up, 0.6, 0.9)
    c = g.shade(c, tone)
    c = g.mix(stain * 0.62, c, (0.055, 0.052, 0.046))
    c = g.mix(lime * 0.28, c, (0.50, 0.49, 0.46))
    c = g.mix(grime * 0.55, c, (0.05, 0.048, 0.042))
    c = g.mix(level * g.smooth(g.noise(g.at, 0.25, 4.0), 0.42, 0.66) * 0.55, c, (0.085, 0.095, 0.055))
    c = g.mix(joint * 0.5 * (1.0 - level), c, (0.07, 0.065, 0.06))
    # Down in the streets it has never been washed.
    c = g.shade(c, 0.13 + 0.87 * g.smooth(g.world[2], -230.0, 45.0))
    h = fine * 0.25 - joint * 0.8
    if not smooth:
        h = h + board[1] * 0.16
    if ribs:
        w = g.abs(g.fract(u / 1.1) - 0.5) * 2.0
        h = h + g.smooth(w, 0.35, 0.6) * 3.5
        c = g.mix(g.smooth(w, 0.62, 0.35) * 0.45, c, (0.06, 0.057, 0.05))
    return g.surface(c, 0.78 + 0.12 * fine, normal=g.bump(h, 0.09, 1.0, 0.18), spec=0.3)


def matter(g, m, sky):
    if m == STONE:
        return concrete(g, sky, (0.335, 0.315, 0.285), (0.215, 0.205, 0.19))
    if m == SHELL:
        return concrete(g, sky, (0.455, 0.435, 0.395), (0.335, 0.32, 0.295), smooth=True, panel=(4.8, 9.0))
    if m == PIERS:
        return concrete(g, sky, (0.37, 0.335, 0.29), (0.24, 0.22, 0.195), ribs=True, panel=(8.8, 4.0))
    if m == BANDS:
        u, v = g.uv
        c, r, hue, p, _ = windows(g, u, v, 1.9, 4.2, sky, 0.05, warm=(1.0, 0.55, 0.22), blinds=0.3, metal=(0.05, 0.045, 0.04))
        c = g.mix(g.smooth(g.up, 0.6, 0.8), c, (0.16, 0.155, 0.145))
        return g.surface(c, r, glow=hue, power=p * (g.up < 0.5))
    if m == GLOW:
        # Lit from inside, softly, day and night: stairs, halls, the bottoms of the cannons.
        u, v = g.uv
        bar = (g.abs(g.fract(v / 3.0) - 0.5) > 0.44) + (g.abs(g.fract(u / 1.5) - 0.5) > 0.44)
        pane = g.white(g.xyz(g.floor(u / 4.5), g.floor(v / 3.0), g.own * 9.0))
        w = (0.15 + 0.85 * (pane[0] > 0.35)) * (0.4 + 0.6 * pane[1]) * (0.35 + 0.65 * g.fract(v / 3.0)) * (0.5 + 0.9 * g.noise(g.at, 0.08, 1.0))
        return g.surface(g.mix(g.clamp(bar), (0.05, 0.045, 0.04), (0.03, 0.03, 0.03)), 0.25, glow=(1.0, 0.52, 0.2), power=(1.0 - g.clamp(bar)) * w * sky["halls"])
    if m == UNDER:
        return V.under(g, sky, (0.20, 0.19, 0.175))
    if m == ROOF:
        n = g.noise(g.at, 0.12, 5.0)
        u, v = g.uv
        slab = g.white(g.xyz(g.floor(u / 6.0), g.floor(v / 6.0), g.own))
        seam = g.smooth(g.max(g.abs(g.fract(u / 6.0) - 0.5), g.abs(g.fract(v / 6.0) - 0.5)), 0.48, 0.495)
        c = g.shade(g.mix(g.smooth(n, 0.35, 0.65), (0.13, 0.125, 0.115), (0.225, 0.215, 0.195)), 0.85 + 0.25 * slab[0])
        c = g.mix(seam * 0.5, c, (0.05, 0.05, 0.045))
        c = g.mix(g.smooth(g.noise(g.at, 0.3, 3.0), 0.56, 0.7) * 0.5, c, (0.075, 0.085, 0.045))
        return g.surface(c, 0.9 - 0.45 * g.smooth(n, 0.6, 0.75))
    if m == DECK:
        u, v = g.uv
        slab = g.white(g.xyz(g.floor(u / 1.8), g.floor(v / 1.8), 1.0))
        seam = g.smooth(g.max(g.abs(g.fract(u / 1.8) - 0.5), g.abs(g.fract(v / 1.8) - 0.5)), 0.465, 0.49)
        c = g.shade(g.mix(g.noise(g.at, 0.15, 4.0), (0.20, 0.19, 0.17), (0.34, 0.32, 0.29)), 0.85 + 0.25 * slab[0])
        return g.surface(g.mix(seam * 0.6, c, (0.08, 0.075, 0.065)), 0.75)
    if m == MACHINE:
        u, v = g.uv
        slat = g.fract(v / 0.5)
        return g.surface(g.mix(slat < 0.45, (0.17, 0.14, 0.11), (0.03, 0.028, 0.025)), 0.6, 0.4, normal=g.bump(slat, 0.2))
    if m in (TRIM, PLATES):
        # Steel left to rust.
        n = g.noise(g.at, 0.7, 5.0)
        return g.surface(g.mix(n, (0.055, 0.04, 0.032), (0.17, 0.08, 0.04)), 0.7, 0.3)


# ---- Light ----

JOUR = dict(sun=(0.70, -0.52, 0.43), sun_power=7.4, sun_color=(1.0, 0.84, 0.64), sun_wide=0.7,
            zenith=(0.085, 0.165, 0.33), haze_color=(0.56, 0.60, 0.64), haze_sun=(1.0, 0.84, 0.64), glow=0.45, sky_light=0.95,
            clouds=0.56, cloud_scale=0.8, cloud_long=0.7, cloud_lit=(0.92, 0.90, 0.87), cloud_dark=(0.40, 0.43, 0.48), cloud_max=0.92,
            haze=1 / 5000.0, haze_high=360.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.022, 0.028, 0.033), mist_low=(0.13, 0.055, 0.022),
            lit=0.10, rooms=1.2, halls=1.5, deep=1.0, lamp=(1.0, 0.62, 0.3), lamps=3.0, cars=4.0, exposure=0.0, bloom=0.12, bloom_from=2.0, look="AgX - High Contrast")
SOIR = dict(sun=(0.42, 0.90, 0.075), sun_power=1.5, sun_color=(1.0, 0.45, 0.2), sun_wide=1.5, night=True,
            zenith=(0.012, 0.022, 0.055), haze_color=(0.082, 0.078, 0.108), haze_sun=(0.58, 0.25, 0.105), glow=0.95, glow_tight=13.0, sky_light=1.25, sky_curve=0.42,
            clouds=0.55, cloud_scale=0.8, cloud_long=0.6, cloud_lit=(0.10, 0.065, 0.065), cloud_dark=(0.022, 0.026, 0.045), cloud_max=0.85, stars=False,
            haze=1 / 2500.0, haze_high=420.0, mist_from=-140.0, mist=1 / 1300.0, mist_top=(0.014, 0.009, 0.008), mist_low=(0.42, 0.15, 0.045),
            lit=0.34, rooms=2.6, halls=3.6, deep=1.6, lamp=(1.0, 0.55, 0.22), lamps=14.0, cars=14.0, exposure=0.75, bloom=0.35, bloom_from=1.4)

def pont(k, s=1):
    """Over a street: a street of its own, two floors in a deep beam."""
    k.box(-22, 22, -4.5, 4.5, -1.2, 0.2, SHELL)
    k.box(-22, 22, -3.6, 3.6, 0, 8.4, BANDS)
    for a, b in (((-20, -3.6), (20, -3.6)), ((20, 3.6), (-20, 3.6))):
        crate(k, a, b, 0.4, 8.2, 5.0, 4.0, 1.6, None, 4, 1.0)
    k.box(-22, 22, -5.2, 5.2, 8.2, 9.4, STONE, ROOF)
    k.hedge((-19, -4.6), (19, -4.6), 9.3, 1.6)
    k.box(-19, 19, -0.3, 0.3, -1.5, -1.15, LAMP)


BLOCS = (bloc_tete, bloc_vallee, bloc_ruche, bloc_rotonde, bloc_place)
TOURS = (tour_marteau, tour_voiles, tour_fagot)


# ---- Pictures ----

def traffic(st, pitch, reach, seed, levels=((25, 22), (-35, 30), (-120, 34))):
    n = 0
    for i in range(-3, 4):
        for z, gap in levels:
            n += 1
            for d in (-5, 5):
                y = (i + 0.5) * pitch + d
                a, b = (-reach, y, z + d), (reach, y, z + d)
                V.lane(st, *((a, b) if d > 0 else (b, a)), gap, seed + n * 7 + d)
                if i % 2:
                    a, b = (y, -reach, z + 9 + d), (y, reach, z + 9 + d)
                    V.lane(st, *((a, b) if d > 0 else (b, a)), gap, seed + n * 11 + d)


def bloc(st):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    st.add(b[0], own=0.5)
    p = 186.0
    for i in range(-3, 9):
        for j in range(-3, 9):
            if (i, j) != (0, 0) and not (i < 0 and j < 0) and not (i <= 0 and j <= 0):
                st.add(b[(i * 2 + j * 3) % 4], i * p, j * p, -14 - 5 * ((i + j) % 3), (i + 2 * j) % 4 * PI / 2)
    V.lane(st, (-900, -92, 34), (900, -92, 30), 34, 5)
    V.lane(st, (93, 900, 10), (93, -900, 16), 40, 6)
    V.lane(st, (-900, 88, -60), (900, 88, -60), 34, 7)
    return dict(JOUR, haze=1 / 9000.0, mist=1 / 650.0, mist_low=(0.26, 0.11, 0.045), exposure=0.4), dict(eye=(-168, -224, 205), aim=(6, 4, 40), angle=42), (1600, 1000)


def tour(st):
    t = st.mesh(tour_marteau, 1)
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    st.add(t)
    V.city(st, PITCH, [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)], [t], {}, 9, 40, keep={(0, 0)}, front=-1)
    return JOUR, dict(eye=(-640, -1060, 300), aim=(0, 0, 370), angle=36), (800, 1000)


def cime(st):
    t = st.mesh(tour_marteau, 1)
    st.add(t)
    V.city(st, PITCH, [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)], [t], {}, 9, 40, keep={(0, 0)}, front=-1)
    return JOUR, dict(eye=(-215, -330, 760), aim=(6, 0, 655), angle=34), (800, 1000)


def quartier(st, sky):
    b = [st.mesh(f, i + 1) for i, f in enumerate(BLOCS)]
    t = [st.mesh(f, i + 1) for i, f in enumerate(TOURS)]
    lay = {}
    order = ((1, 0, 2, 1, 0), (2, 4, 1, 2, 4), (1, 0, 2, 3, 1), (4, 2, 1, 0, 2), (0, 1, 4, 2, 1))
    for j in range(5):
        for i in range(5):
            lay[i - 2, j - 2] = (b[order[j][i]], ((i * 3 + j) % 4) * PI / 2, (i * 7 + j * 5) % 5 * 3 - 6)
    lay[0, -2] = (b[0], 0, 0)
    lay[1, 4] = (t[0], 0, 0)
    lay[-2, 2] = (t[2], 0.0, 0)
    lay[4, 3] = (t[1], 1.0, 0)
    V.city(st, PITCH, [b[q] for q in (0, 0, 1, 1, 1, 2, 2, 2, 3, 4, 4)], t, lay, 4, 46, wells=[(0, -1), (4, 1), (-4, 3)], links=st.mesh(pont, 1))
    traffic(st, PITCH, 1500, 3)
    return sky, dict(eye=(-270, -760, 325), aim=(0, 0, 283), angle=68), (1600, 1000)


VUES = dict(bloc=bloc, tour=tour, cime=cime, jour=lambda st: quartier(st, JOUR), nuit=lambda st: quartier(st, SOIR))
