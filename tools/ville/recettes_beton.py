"""The recipes of béton, for the program (the pictures it was chosen on: style_beton.py). Same names, sizes and
levels as recettes.py. A city that is carried: thin blades come up from the abyss, masses widen upward on coffered
corbels, rooms are boxes thrown out, stairs and pipes stand apart in ribbed round shafts split by a line of light;
cannons of light on the roofs. PIERS: hammered ribs; PLATES: coffers; BANDS: cells of windows; STONE: boards."""
import math
import random
from contextlib import contextmanager
from kit import (EMPTY, curve, BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, oval, rect, ring, soft, square)
from mathutils import Matrix, Vector
from grammaire import SINK, basin, lots, parapet

ACROSS = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # an outline (y, z), drawn out along x


# ---- Words ----

def section(k):
    return k.frame(ACROSS)


@contextmanager
def laid(k):
    """What is set on the mass as it stands, not made one with it: details by the hundred, for few triangles."""
    was, k.heaps, into, k.into = k.heaps, EMPTY(), k.into, "add"
    yield k
    k.laid = getattr(k, "laid", []) + [s for h in k.heaps.values() for s in h]
    k.heaps, k.into = was, into


def sides(p):
    c = rect(*p)
    return [(c[n], c[(n + 1) % 4]) for n in range(4)]


def upright(k, x, w, out, y0, y1, mat=STONE):
    """On a wall: an upright, thinner outside."""
    with k.upright():
        k.prism([(x - w / 2, 0.4), (x - w * 0.3, -out), (x + w * 0.3, -out), (x + w / 2, 0.4)], y0, y1, mat, mat, mat)


def thrown(k, x0, x1, y0, y1, out, back=BANDS, mat=STONE, lip=0.5, deep=1.2, root=-0.85):
    """On a wall: a room thrown out, open at its end, its window set back in it."""
    a = rect(x0, x1, y0, y1)
    if k.near and min(x1 - x0, y1 - y0) > 3 * lip:
        b = rect(x0 + lip, x1 - lip, y0 + lip * 1.2, y1 - lip)
        k.loft([(a, root), (a, out), (b, out + 0.001), (b, out - deep)], mat)
    else:
        k.loft([(a, root), (a, out)], mat)
    s = k.heaps[k.into][-1]
    s.f[-1] = (s.f[-1][0], back, 0, None)


def cells(k, a, b, z0, z1, deep=2.4, pitch=9.0, storey=8.6, boxes=3, seed=0, heads=1.2, w=1.5, most=9.0):
    """A wall in deep cells from a to b: uprights, some over the roof line, floors, rooms thrown out along a
    slant. Smaller cells are in the matter behind."""
    l, r = math.dist(a, b), random.Random(seed)
    if k.far or l < 5:
        return
    nx, ny = max(1, round(l / pitch)), max(1, round((z1 - z0) / storey))
    with laid(k):
        with k.wall(a, b):
            for i in range(nx + 1) if k.near else sorted({0, nx // 2, nx} if l > 24 and z1 - z0 < 60 else {0, nx}):
                s = i % 3 == 0 or i == nx
                x = min(max(l * i / nx, w * 0.7), l - w * 0.7)
                upright(k, x, w * (1.25 if s else 0.8), deep * (1.0 if s else 0.86), z0 - 0.3, z1 + (heads if s else -0.2))
            if not k.near:
                return
            for j in range(ny + 1):
                y = lerp(z0, z1, j / ny)
                k.box(0.3, l - 0.3, y - 0.45, y + 0.45, -0.6, deep * 0.78, STONE)  # (no two backs in one plane)
            for q in range(min(boxes, math.lcm(nx, ny))):
                # (Along a slant, not at random: the eye finds the figure.)
                i, j = (seed + q) % nx, (seed // 2 + q) % ny
                x0, x1, y0, y1 = l * i / nx, l * (i + 1) / nx, lerp(z0, z1, j / ny), lerp(z0, z1, (j + 1) / ny)
                wide, tall = r.choice((1.0, 0.6)), r.choice((1.0, 0.62))
                thrown(k, x0 + 0.7, x0 + 0.7 + (x1 - x0 - 1.4) * wide, y0 + 0.6, y0 + 0.6 + (y1 - y0 - 1.2) * tall, min(deep + r.uniform(0.8, 2.2), most))


def corbel(k, p, z0, z1, out, every=9.0, heap="body", lip=1.2):
    """The under side of a mass that widens upward: coffers between brackets. p: its foot (x0, x1, y0, y1); out:
    how far it goes on each side (-x, +x, -y, +y). Gives the outline reached."""
    q = (p[0] - out[0], p[1] + out[1], p[2] - out[2], p[3] + out[3])
    a, b = rect(*p), rect(*q)
    with k.heap(heap):
        k.loft([(a, z0 - 0.5), (a, z0), (b, z1 - lip), (b, z1)], [STONE, PLATES, STONE], STONE, PLATES)
    if not k.near:
        return q
    for n, (u, v) in enumerate(sides(p)):
        o = out[(2, 1, 3, 0)[n]]
        if o < 1.5:
            continue
        l = math.dist(u, v)
        m = max(2, round(l / every))
        with laid(k), k.wall(u, v):
            for i in range(m + 1):
                x = min(max(l * i / m, 0.9), l - 0.9)
                with k.frame(Matrix(((0, 0, 1, x - 0.5), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))):
                    k.plate([(0.5, z0 - 2.2), (0.5, z1 - 0.3), (-o + 0.3, z1 - 0.3), (-o + 0.3, z1 - lip - 0.9), (-0.7, z0 - 2.2)], 0, 1.0, STONE, STONE)
    return q


def halves(w, d, gap, n):
    """The two halves of a round-ended shaft, parted along y."""
    r = min(d / 2, (w - gap) / 2) * 0.98
    c, e = w / 2 - r, d / 2 - r
    o = [(gap / 2, -d / 2)] + [(c + r * math.sin(PI / 2 * i / n), -e - r * math.cos(PI / 2 * i / n)) for i in range(n + 1)]
    o += [(c + r * math.cos(PI / 2 * i / n), e + r * math.sin(PI / 2 * i / n)) for i in range(n + 1)] + [(gap / 2, d / 2)]
    out = []
    for p in o:
        if not out or math.dist(p, out[-1]) > 0.05:
            out.append(p)
    return out, [(-x, y) for x, y in reversed(out)]


def shaft(k, x, y, w, d, z0, z1, turn=0.0, head=True, heap="add"):
    """Stairs and pipes: blind, ribbed, round-ended, split by a line of light, the plant overhead."""
    h = w * 0.62
    with k.at(x, y, 0, turn):
        if not k.near:
            with k.heap(heap):
                k.prism(rect(-w / 2, w / 2, -d / 2, d / 2) if k.far else soft(0, 0, w, d, min(w, d) * 0.3, 1), z0, z1 + h * k.far, PIERS, ROOF)
            if head and not k.far:
                k.box(-w * 0.62, w * 0.75, -d * 0.72, d * 0.72, z1 - 0.1, z1 + h, STONE, ROOF)
            return
        with k.heap(heap):
            for o, up in zip(halves(w, d, w * 0.14, 4), (0.0, -w * 0.45)):
                k.loft([(o, z0), (o, z1 + up)], PIERS, ROOF, STONE, (0,), [1 if 0 < i < len(o) - 2 else 0 for i in range(len(o))])
            k.box(-w * 0.09, w * 0.09, -d * 0.34, d * 0.34, z0, z1 - w * 0.5, BANDS, ROOF)
        for g in (-1, 1):
            k.box(-w * 0.03, w * 0.03, *sorted((g * d * 0.33, g * d * 0.36)), max(z0 + 10, z1 - 70), z1 - w * 0.8, LAMP)
        if head:
            top = rect(-w * 0.62, w * 0.75, -d * 0.72, d * 0.72)
            k.loft([(rect(-w * 0.42, w * 0.5, -d * 0.45, d * 0.45), z1 - h * 0.35), (top, z1 + h * 0.15), (top, z1 + h)], [PLATES, STONE], ROOF, PLATES)
            for g in (-1, 1):
                k.box(-w * 0.4, w * 0.55, *sorted((g * d * 0.66, g * (d * 0.72 + 0.3))), z1 + h * 0.36, z1 + h * 0.78, MACHINE)
            k.box(-w * 0.1, w * 0.45, -d * 0.24, d * 0.24, z1 + h - 0.2, z1 + h * 1.4, STONE, ROOF)


def cannon(k, x, y, r, z, h, turn, n=None):
    """A cannon of light: a round tube cut aslant, its mouth to the sky."""
    if k.far:
        return
    n = n or k.by(12, 6, 3)
    rings = ((r, 0), (r, 1), (r * 0.8, 1), (r * 0.8, 0)) if k.near else ((r, 0), (r, 1))
    w, m = TAU * r / n, len(rings)
    with laid(k):
        with k.at(x, y, z, turn):
            v, f = [], []
            for i, (q, up) in enumerate(rings):
                for j in range(n):
                    c, s = math.cos(TAU * j / n), math.sin(TAU * j / n)
                    v.append((q * c, q * s, h * (0.72 + 0.42 * c) if up else (-SINK if i == 0 else h * 0.12)))
            for i in range(m - 1):
                for j in range(n):
                    q = (j + 1) % n
                    f.append(((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j), STONE, 1 if i != 1 else 0, [(j * w, 0), (j * w + w, 0), (j * w + w, h), (j * w, h)] if i != 1 else None))
            f.append((tuple(range((m - 1) * n, m * n)), LAMP if k.near else BANDS, 0, None))
            f.append((tuple(reversed(range(n))), STONE, 0, None))
            k.put(v, f)


def cannons(k, spots, z, h, turn):
    for x, y, r in spots:
        cannon(k, x, y, r, z, h, turn)


def rim(k, p, z, h=1.2, w=0.7):
    """A low wall round a roof."""
    with laid(k):
        if k.near:
            parapet(k, rect(*p), z, h, w)


def bed(k, p, z, h=1.0):
    """A trough of earth; the green worlds plant it."""
    with laid(k):
        if not k.far:
            k.box(*p, z - SINK, z + h, STONE, DECK)


def plant(k, x, y, z, a, turned_=0):
    """Machines on a roof: a louvred box, another on it, two stacks."""
    if k.far:
        return
    with laid(k):
        with k.at(x, y, z, turned_ * PI / 2):
            k.box(-a, a, -a * 0.6, a * 0.6, -SINK, a * 0.8, MACHINE if k.near else STONE, ROOF)
            if not k.near:
                return
            k.box(-a - 0.3, a + 0.3, -a * 0.6 - 0.3, a * 0.6 + 0.3, a * 0.72, a * 0.86, STONE, ROOF)
            k.box(-a * 0.9, -a * 0.1, -a * 0.42, a * 0.42, a * 0.8, a * 1.2, STONE, ROOF)
            for q in (0.3, 0.68):
                k.lathe([(0, a * 0.8), (a * 0.14, a * 0.8), (a * 0.14, a * 1.6), (0, a * 1.6)], 8, STONE, (a * q, 0), flags=(0, 1, 0))


def roofs(k, p, z, least, seed, rise=4.0):
    """A plot of roof in order: beds, huts, slots of light, machines; lots of at least `least` metres."""
    if k.far:
        return
    r = random.Random(seed)
    with laid(k):
        for q in lots(r, p, least * k.by(1, 1.8, 1), []):
            g = r.uniform(0.8, 1.6)
            q = (q[0] + g, q[1] - g, q[2] + g, q[3] - g)
            w, d, u = q[1] - q[0], q[3] - q[2], r.random()
            cx, cy = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
            if min(w, d) < 2.2:
                continue
            if not k.near:
                k.box(*q, z - SINK, z + rise * r.uniform(0.25, 0.8), STONE, ROOF)
            elif u < 0.26:
                bed(k, (q[0], q[1], q[2], lerp(q[2], q[3], 0.45)), z, 0.9)
                k.box(q[0], q[1], q[3] - 0.7, q[3], z - SINK, z + 0.55, STONE)
            elif u < 0.52:
                # A hut: a deep slab on two walls.
                h = r.uniform(3.0, max(3.2, rise))
                k.box(q[0] + 1, q[1] - 1, q[2] + 1, q[3] - 1, z - SINK, z + h - 0.7, BANDS, ROOF)
                k.box(*q, z + h - 0.9, z + h, STONE, ROOF)
                for x in (q[0], q[1] - 0.8):
                    k.box(x, x + 0.8, q[2] + 0.02, q[3] - 0.02, z - SINK, z + h - 0.5, STONE)
            elif u < 0.72:
                m = max(1, min(4, int(max(w, d) / 3.2)))
                for i in range(m):
                    t = (i + 0.5) / m
                    x, y = (lerp(q[0], q[1], t), cy) if w > d else (cx, lerp(q[2], q[3], t))
                    k.box(x - 0.9, x + 0.9, y - 0.9, y + 0.9, z - SINK, z + 0.8, STONE)
                    k.box(x - 0.55, x + 0.55, y - 0.55, y + 0.55, z + 0.5, z + 0.85, LAMP)
            elif u < 0.88 and min(w, d) > 3.5:
                plant(k, cx, cy, z, min(max(w, d) * 0.42, min(w, d) * 0.75, rise), 0 if w > d else 1)
            elif min(w, d) > 3.4:
                m = max(1, min(3, int(max(w, d) / 5)))
                for i in range(m):
                    t = (i + 0.5) / m
                    cannon(k, *((lerp(q[0], q[1], t), cy) if w > d else (cx, lerp(q[2], q[3], t))), min(min(w, d) * 0.4, rise * 0.5), z, rise * 1.2, -PI / 2)


def hill(k, x0, x1, y0, z, n, rise, tread, lean=4.0, party=11.0, base_=6.0):
    """A hill of flats across x: its steps toward -y, each with its parapet, between sloping party walls; its
    back leans out. Gives where its back is, and its top."""
    y1, top = y0 + n * tread + base_, z + n * rise
    m = n if k.near else max(2, n // 2) if not k.far else 2
    rise, tread, n = rise * n / m, tread * n / m, m
    o = [(y0, z - 0.5), (y1, z - 0.5), (y1 + lean, top)]
    for i in reversed(range(n)):
        a = y0 + i * tread
        o += [(a, z + (i + 1) * rise)] + ([(a, z + i * rise)] if i else [])
    with section(k):
        k.plate(o, x0, x1, BANDS, STONE, None, DECK)
    if k.far:
        return y1 + lean, top
    m, e = max(1, round((x1 - x0) / party)) if k.near else 1, 0.35 * rise
    with laid(k):
        for j in range(m + 1):
            w = max(1.0, 0.24 * rise) * (1.0 if j in (0, m) else 0.6)
            x = lerp(x0 + 0.2 * w, x1 - 0.2 * w, j / m)
            with section(k):
                k.plate([(y0 - 1.9, z - 0.4), (y1 + 0.3, z - 0.4), (y1 + lean + 0.3, top + e), (y0 + n * tread, top + e), (y0 - 1.9, z + rise + e)], x - w / 2, x + w / 2, STONE, STONE)
        if k.near:
            for i in range(n):
                # The floor over each window goes on out: shade; its front is the parapet of the next.
                a, h = y0 + i * tread, z + i * rise
                k.box(x0 + 0.2, x1 - 0.2, a - 1.5, a + 0.4, h + rise * 0.8, h + rise * 1.2, STONE, DECK)
            for i in range(0, n, 2 if n < 12 else 3):
                y = lerp(y1, y1 + lean, (i + 1) / n)
                k.box(x0 + 0.3, x1 - 0.3, y - 0.6, y + 1.0, z + (i + 0.8) * rise, z + (i + 1) * rise, STONE)
    return y1 + lean, top


def tie(k, a, b, z, w=3.6, h=4.0):
    """A closed bridge: cells between two trays."""
    if k.far:
        return
    l = math.dist(a, b)
    with laid(k):
        with k.at(*a, 0, math.atan2(b[1] - a[1], b[0] - a[0])):
            if not k.near:
                return k.box(0, l, -w / 2, w / 2, z - 0.6, z + h, BANDS, ROOF)
            k.box(0, l, -w / 2, w / 2, z - h * 0.2, z + h * 0.1, STONE)
            k.box(0.05, l - 0.05, -w * 0.4, w * 0.4, z + h * 0.05, z + h * 0.9, BANDS)
            k.box(0, l, -w * 0.55, w * 0.55, z + h * 0.85, z + h * 1.07, STONE, ROOF)


def blades(k, half, reach, z1, tall, gap=15.0, seed=0):
    """What carries it all, from the abyss up: thin blades standing out of a dark core, every other one double."""
    n = round(2 * half / gap)
    r = random.Random(seed)
    with k.heap("body"):
        for side in range(4):
            with k.at(turn=side * PI / 2):
                for i in range(n + 1):
                    x = lerp(-half + 2.6, half - 2.6, i / n)
                    pair = i % 2 == 0 and k.near
                    o = reach if i % 2 == 0 else reach - 3.0
                    for dx in (-1.6, 1.6) if pair else (0,):
                        w = 0.75 if pair else 1.4
                        k.box(x + dx - w, x + dx + w, -o, -half + 1.0, -0.35 * tall, z1, STONE)
                    if pair:
                        for z in (r.uniform(4, 9), r.uniform(20, 26)):
                            k.box(x - 2.9, x + 2.9, -o - 0.5, -half + 0.3, z, z + 3.2, STONE)


def street(k, half, seed, z1):
    """Between the blades: galleries, rooms thrown out over the street, pipes."""
    if not k.near:
        return
    r, l = random.Random(seed), 2 * half
    with laid(k):
        for side in range(4):
            with k.side(side, half):
                for z in (r.uniform(2, 5), r.uniform(12, 16), r.uniform(24, 29)):
                    a = r.uniform(3, l * 0.45)
                    b, d = a + r.uniform(18, l * 0.5), r.uniform(3.5, 6.5)
                    if z + 7 > z1:
                        continue
                    k.box(a, b, z, z + 0.9, -0.4, d, STONE, DECK)
                    k.box(a, b, z + 0.8, z + 1.9, d - 0.35, d, STONE)
                    k.box(a + 1, b - 1, z - 0.25, z + 0.1, d - 1.3, d - 0.9, LAMP)
                    c = r.uniform(a, b - 9)
                    thrown(k, c, c + r.uniform(5, 8), z + 0.5, z + 5.5, d + r.uniform(0.5, 2.0))
                for i in range(3):
                    x, t = r.uniform(5, l - 5), r.uniform(0.4, 0.8)
                    k.box(x - t, x + t, 0.3, r.uniform(0.5, 0.95) * z1, -0.3, 2 * t, MACHINE if i else TRIM)


def front(k, a, b, z0, z1, seed, which):
    """One side of the great storey: cells, a blind ribbed length with rooms thrown out, a deep loggia."""
    l = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    at = lambda t: (a[0] + ux * l * t, a[1] + uy * l * t)
    r = random.Random(seed)
    cut = [0.0, r.uniform(0.24, 0.34), r.uniform(0.46, 0.54), r.uniform(0.74, 0.80), 1.0]
    kinds = (("cells", "blind", "cells", "loggia"), ("loggia", "cells", "blind", "cells"), ("cells", "loggia", "cells", "blind"))[which]
    for q, t0, t1 in zip(kinds, cut, cut[1:]):
        w = l * (t1 - t0)
        if q == "cells":
            cells(k, at(t0), at(t1), z0, z1, 2.2, 7.4, 5.2, 4, seed + int(9 * t0), heads=2.2, most=3.6)
        elif q == "blind":
            with k.wall(at(t0), at(t1)):
                k.box(0.4, w - 0.4, z0 - 1.0, z1 + 1.9, -0.4, 1.9, PIERS, ROOF)
                with laid(k):
                    for i in range(3 if k.near else 0):
                        x, y = w * (0.10 + 0.29 * i), lerp(z0 + 0.8, z1 - 5.6, ((i * 2 + seed) % 3) / 2)
                        thrown(k, x, x + w * 0.22, y, y + 4.8, 3.4 - 0.4 * i, root=1.4)
        else:
            with k.wall(at(t0), at(t1)):
                with k.heap("cut"):
                    k.box(1.2, w - 1.2, z0 + 1.2, z1 - 1.4, -5.0, 1.0, STONE, DECK)
                    c = k.heaps["cut"][-1]
                    c.f = [(f, BANDS if i == 0 else m, g, uv) for i, (f, m, g, uv) in enumerate(c.f)]
                if k.near:
                    with laid(k):
                        k.box(0.6, w - 0.6, z0 - 0.4, z0 + 2.1, -0.6, 2.3, STONE, DECK)
                        n = max(2, round(w / 8))
                        for i in range(1, n):
                            k.box(w * i / n - 0.5, w * i / n + 0.5, z0 + 1.6, z1 - 0.6, -2.2, 0.6, STONE)
                        k.box(2, w - 2, z1 - 1.9, z1 - 1.3, -4.4, -4.0, LAMP)


def base(k, tall, z, s, hole=None, deep=None, half=43.0, floor=17.0):
    """A block up to its first roofs, z: the core, its blades, the corbelled table, one great storey round a
    court (hole: x0, x1, y0, y1, its floor `deep`)."""
    t0, t1, e = z - floor - 10.5, z - floor, 51.2
    if k.far:
        o, w = rect(-47, 47, -47, 47), rect(-53, 53, -53, 53)
        with k.heap("body"):
            k.loft([(o, -0.35 * tall), (o, 12), (o, t0), (w, t1), (w, z)], [UNDER, STONE, PLATES, BANDS], ROOF, TRIM)
    else:
        with k.heap("body"):
            k.mass(-half, half, -half, half, -0.35 * tall, t0 + 1, BANDS, foot=9)
            k.box(-e, e, -e, e, t1 - 0.6, z, BANDS, ROOF)
        blades(k, half, 51.5, t0 + 3, tall, seed=s)
        corbel(k, (-half, half, -half, half), t0, t1, (54.6 - half,) * 4, 10.0)
        street(k, half, s + 7, t0)
        r = random.Random(s)
        for n, (a, b) in enumerate(sides((-e, e, -e, e))):
            front(k, a, b, t1 + 0.6, z - 0.8, s * 5 + n, r.randrange(3))
        # The eaves.
        for i, q in enumerate(((-54.8, 54.8, -54.8, -50.4), (-54.8, 54.8, 50.4, 54.8), (-54.8, -50.4, -50.5, 50.5), (50.4, 54.8, -50.5, 50.5))):
            if k.near or i < 2:
                k.box(*q, z - 1.0, z + 0.9, STONE, ROOF)
    if not hole:
        return
    with k.heap("cut"):
        k.box(*hole, deep, z + 60, BANDS, DECK)
    if k.near:
        with laid(k):
            for a, b in sides(hole):
                # (Seen from inside: the walls the other way.)
                l = math.dist(a, b)
                n = max(2, round(l / 9))
                if l < 20 or max(abs(q) for q in (*a, *b)) > 52 and abs(a[0] - b[0]) < 1:
                    continue
                with k.wall(b, a):
                    for i in range(1, n):
                        k.box(l * i / n - 0.45, l * i / n + 0.45, deep - 0.2, z + 0.5, -0.4, 1.1, STONE)


# ---- Megablocks ----

def court(k, p, s):
    """A council on four blades, wider at each floor, hung out over the street; a court of water beside it;
    behind, a hill of flats."""
    z, low = 54.0, 40.5
    base(k, 90, z, s + 2, (-37, -4, -28, 8), low)
    basin(k, rect(-33, -10, -23, -5), low, 0.5, 0.8)
    if k.near:
        with k.heap("last"):
            for i in range(4):
                k.box(-30 + 5 * i, -27 + 5 * i, -11 + 1.4 * (i % 2), -8.4 + 1.4 * (i % 2), low - SINK, low + 0.6, STONE)
            for j in range(7):
                k.box(-8.6, -3.6, -27 + 2.4 * j, -10.5, low - SINK, low + (j + 1) * 1.85, STONE, DECK)
        bed(k, (-36, -14, 0, 7), low, 1.0)
    y, top = hill(k, -50.5, 32, 13, z, 7, 4.2, 3.7, 4.0, 10.4)
    roofs(k, (-48, 30, 41.5, 47.5), top - 0.1, 6.5, s + 3, 3)
    # The council.
    cx, cy = 27.0, -23.0
    if k.far:
        a, b = rect(16, 36, -36, -13), rect(4.6, 53.4, -51.4, -4)
        return k.loft([(a, z - 1), (a, z + 10), (b, z + 19), (b, z + 33)], [STONE, PLATES, BANDS], ROOF, STONE)
    for dx in (-9.5, 7.5):
        for dy in (-7.5, 8.5):
            k.box(cx + dx - 1.3, cx + dx + 1.3, cy + dy - 3.2, cy + dy + 3.2, z - 0.5, z + 11, STONE)
    k.box(cx - 6, cx + 4, cy - 4, cy + 5, z - 0.4, z + 11, BANDS)
    o = corbel(k, (cx - 13, cx + 11, cy - 11, cy + 12), z + 10, z + 19, (9.4, 15.4, 17.4, 7.0), 7.0, "add")
    i = (o[0] + 2.0, o[1] - 2.0, o[2] + 2.0, o[3] - 2.0)
    k.box(*i, z + 18.5, z + 31, BANDS, ROOF)
    for n, (a, b) in enumerate(sides(i)):
        cells(k, a, b, z + 19.4, z + 30.4, 2.0, 7.2, 5.5, 4, s + n * 2, heads=0.4, most=2.7)
    t = z + 32.0
    k.box(o[0] - 0.2, o[1] + 0.2, o[2] - 0.2, o[3] + 0.2, z + 30.2, t, STONE, ROOF)
    rim(k, (o[0] + 0.4, o[1] - 0.4, o[2] + 0.4, o[3] - 0.4), t, 1.0)
    bed(k, (o[0] + 3, o[0] + 9, o[2] + 5, o[3] - 6), t, 0.8)
    plant(k, cx + 9, o[3] - 6, t, 2.0)
    cannons(k, [(cx + 4 + 7.2 * a, cy - 18 + 7.4 * b, 2.3) for a in range(3) for b in range(2)], t, 3.3, PI * 0.75)
    # Stairs apart, bridges.
    shaft(k, 45.5, 22, 7.5, 11, z - 14, 83.0)
    shaft(k, -5, -49.1, 6.5, 7.4, 6, 76)
    tie(k, (45, 18), (45, o[3] - 1.2), z + 22)
    tie(k, (-3, -48), (o[0] + 1.5, cy - 8), z + 20, 3.2, 3.6)
    # The low roofs.
    for q, n in (((-50, -8, -50.5, -30), 1), ((-50.5, -39, -28, 9), 2), ((-1, 50, -1, 11), 3), ((36, 50.5, 30, 50), 4), ((-2, 5, -34, -4), 5)):
        roofs(k, q, z, 8.5, s + 20 + n)
        rim(k, q, z, 0.9, 0.5)


def terrace(k, p, s):
    """Two hills of flats face to face over a sunk street of gardens, open to the void at both ends; bridges
    between them."""
    z, low = 50.0, 37.0
    base(k, 100, z, s + 4, None if k.far else (-56, 56, -8, 8), low)
    for x0, x1 in () if k.far else ((-40, -12), (6, 42)):
        basin(k, rect(x0, x1, 1.6, 6), low, 0.5, 0.7)
        bed(k, (x0, x1, -6, -2.4), low, 0.9)
    y, top = hill(k, -51, 51, 11.5, z, 9, 4.2, 3.0, 4.5, 12.6)
    roofs(k, (-49, 40, 39.5, 45.5), top - 0.1, 7, s + 5, 3.5)
    with k.at(turn=PI):
        y, top = hill(k, -51, 18, 11.5, z, 6, 4.2, 4.2, 4.0, 12)
        roofs(k, (-49, 16, 37.5, 45), top - 0.1, 7, s + 6, 3.5)
        # Its end: a blind mass with rooms thrown out.
        q = (20.5, 51.5, 13, 51.5)
        k.box(*q, z - 0.4, z + 19, PIERS if not k.far else BANDS, ROOF)
        for n, (a, b) in enumerate(sides(q) if k.near else ()):
            l = math.dist(a, b)
            with k.wall(a, b):
                for i in range(3):
                    x, h = l * (0.08 + 0.3 * i), z + 1.4 + 5.8 * ((i + n) % 3)
                    thrown(k, x, x + l * 0.24, h, h + 5.0, 1.0 + 0.9 * ((i * 2 + n) % 3))
        roofs(k, (22, 50.5, 14, 50.5), z + 19, 9, s + 7)
    shaft(k, 47.0, 48.0, 7, 9, 6, 93.4, PI / 2)
    for x, h in () if k.far else ((-34, 66), (4, 60), (30, 71)):
        tie(k, (x, -20 - (h - 60)), (x, 18 + (h - 60) * 0.7), h)
    if not k.far:
        shaft(k, -47.0, -0.5, 8.5, 6.4, 4, 92, PI / 2)


def works(k, p, s):
    """The machines of the quarter: hoppers on legs in a row, a flaring cooling drum, silos; galleries from one to
    another; under them the storey of cells."""
    z = 46.0
    base(k, 85, z, s + 1)
    # The drum: a waist, then wider; open.
    c, n = (24.0, 20.0), k.by(28, 12, 6)
    out = [(22.5, z - 0.5), (17.5, z + 14), (17.0, z + 21), (20.5, z + 36.5)]
    if k.near:
        k.lathe([(0, z - 0.5)] + out + [(19.3, z + 36.5), (15.8, z + 21), (16.0, z + 12), (0, z + 12)], n, [STONE, PIERS, PIERS, PIERS, STONE, STONE, STONE, BANDS], c, flags=(0, 1, 1, 1, 0, 1, 1, 0))
        for i in range(14):
            with k.at(*c, 0, TAU * (i + 0.5) / 14), section(k):
                # (Turned: the outline is (y, z), out along y.)
                k.plate([(18, z - 0.3), (25.4, z - 0.3), (19.4, z + 14), (19.0, z + 21), (22.4, z + 36), (19.8, z + 36), (16.6, z + 21), (16.8, z + 14)], -0.5, 0.5, STONE, STONE)
        k.hoop([(19.0, z + 34.8), (22.9, z + 34.8), (22.9, z + 37.2), (19.0, z + 37.2)], n, STONE, c)
    else:
        # (From afar too one sees that it is hollow.)
        k.lathe([(0, z - 0.5)] + out + k.by(0, [(18.6, z + 36.5), (15.8, z + 20), (0, z + 20)], [(0, z + 20)]), n, [STONE, PIERS, PIERS, PIERS] + k.by(0, [STONE, STONE, UNDER], [UNDER]), c, flags=(0, 1, 1, 1, 0))
    # The hoppers: square bins narrowing downward, on frames.
    for i in range(3):
        x, h = -36 + 24.5 * i, z + 27 + 3 * (i % 2)
        if k.far:
            k.box(x - 10, x + 10, -45, -21, z - 0.3, h, STONE, ROOF)
            continue
        a, b = rect(x - 3.4, x + 3.4, -36.4, -29.6), rect(x - 10.6, x + 10.6, -45, -21)
        k.loft([(a, z - 0.4), (a, z + 5), (b, z + 14), (b, h)], [STONE, PLATES, PIERS], ROOF, STONE)
        for dx in (-9.6, 9.6):
            for y in (-44, -22):
                k.box(x + dx - 0.9, x + dx + 0.9, y - 1.4, y + 1.4, z - 0.5, z + 16, STONE)
        if k.near:
            for y in (-44.2, -21.8):
                k.box(x - 9.6, x + 9.6, y - 0.7, y + 0.7, z + 7.6, z + 9.0, STONE)
            k.box(x - 11, x + 11, -45.4, -20.6, z + 13.2, z + 14.8, STONE)
            for dx in (-3.6, 3.6):
                k.box(x + dx - 0.6, x + dx + 0.6, -45.7, -20.3, z + 14.4, z + 26.5, STONE)
    for q, m in (((-50, -8, -15, 14), 1), ((37, 50, -50, -5), 2), ((-6, 50, 45.5, 50.5), 3), ((-6, 2, -14, 30), 4)):
        roofs(k, q, z, 9, s + 30 + m)
    if k.far:
        return k.box(-48, -22, 28, 48, z - 0.3, z + 21, STONE, ROOF)
    # A gallery along their heads, coming down to the drum.
    k.box(-46.5, 27, -35.6, -30.4, z + 26.5, z + 33.6, BANDS, ROOF)
    k.box(-47, 27.5, -36.2, -29.8, z + 33.2, z + 34.4, STONE, ROOF)
    tie(k, (24, -31), (24, 1), z + 29.4, 4.4, 4.2)
    for i in range(k.by(6, 3, 0)):
        # Silos in two rows, a gallery over them.
        x, y = (-44 + 11.4 * (i % 3), 43 - 12.0 * (i // 3)) if k.near else (-43 + 11 * i, 38)
        h = z + (24, 24, 24, 17, 20, 17)[i]
        k.lathe([(0, z - SINK), (5.2, z - SINK), (5.2, h), (4.2, h + 1.6), (0, h + 2.0)], k.by(14, 6, 3), [STONE, PIERS, STONE, ROOF], (x, y), flags=(0, 1, 0, 0))
    if k.near:
        k.box(-46, -19, 41.4, 45.4, z + 24.6, z + 28.2, BANDS, ROOF)
        k.box(-46.4, -18.6, 41.0, 45.8, z + 27.8, z + 28.6, STONE, ROOF)
        for i in range(4):
            k.pipe([(-15, 26 - 2.6 * i, z - 0.2), (-15, 26 - 2.6 * i, z + 4 + i), (5, 26 - 2.6 * i, z + 4 + i)], 0.8, 8, TRIM)
    shaft(k, -13, 43, 7.5, 11, z - 10, 78.0, PI / 2)


def vaults(k, p, s):
    """A heap of rooms, each a box of its own thrown out over the one under it."""
    z = 46.0
    base(k, 95, z, s + 3)
    if k.far:
        for i in range(3):
            h = 46 - 12 * i
            k.box(-h + 5 * i, h - 2 * i, -h, h - 4 * i, z + 13.3 * i - 0.4, z + 13.3 * (i + 1), BANDS, DECK)
        return k.box(0, 8, 0, 11, z, 92, PIERS, ROOF)
    for j in range(7):
        h = z + j * 5.7
        d = 5.1 * j - (3.0 if j % 3 == 1 else 0)
        o = (-45 + d, 46 - d * 0.62, -46 + d, 45 - d * 0.80)
        k.box(*o, h - 0.4, h + 5.7, BANDS, DECK)
        if not k.near:
            if j % 2 == 0:
                k.box(o[0] - 3, o[1] - 8, o[2] - 2.6, o[3] - 10, h + 0.4, h + 5.2, BANDS, DECK)
            continue
        for n, (a, b) in enumerate(sides(o)):
            l, w = math.dist(a, b), 8.6
            m = int(l / (w + 2.4))
            with k.wall(a, b):
                for i in range(m):
                    x = l * (i + 0.5) / m + (1.8 if j % 2 else -1.8)
                    # (Which are there: a wave round the heap, floor by floor.)
                    if math.sin(i * 1.3 + j * 0.9 + n * 1.7 + s) > -0.72 and w * 0.55 < x < l - w * 0.55:
                        thrown(k, x - w / 2, x + w / 2, h + 0.25, h + 5.35, (1.4, 3.6, 5.4, 2.4)[(i * 2 + j + n) % 4], deep=1.5, lip=0.55)
    t = z + 39.9
    roofs(k, (-13, 26, -14, 20), t, 7, s + 4, 3.5)
    shaft(k, 4, 6, 8, 11, z, 87.8, PI / 4)
    shaft(k, 49.5, -30, 7, 7.4, 5, 74)
    shaft(k, -30, 49.5, 7.4, 7, 5, 80)


# ---- Towers ----

def crust(k, tall, s, half=78.0, z=56.0, near=34.0):
    """The foot of a tower: a block's table on its blades, its roofs."""
    t0, t1 = z - 24, z - 14
    a, b = square(0, 0, 2 * half - 20), square(0, 0, 2 * half)
    with k.heap("body"):
        k.loft([(a, -0.35 * tall), (a, 0), (a, t0), (b, t1), (b, z)], [UNDER, BANDS, PLATES, BANDS], ROOF, TRIM)
    if k.far:
        return
    for n, (u, v) in enumerate(sides((-half, half, -half, half))):
        if k.near:
            cells(k, u, v, t1 + 0.5, z - 0.5, 1.4, 14 if half > 60 else 10, 6.6, 2, s + n, heads=1.6, most=2.6)
        with k.heap("body"), k.at(turn=n * PI / 2):
            m = 4 if half > 60 else 3
            for i in range(m if k.near else 2):
                x = lerp(-half + 18, half - 18, i / ((m if k.near else 2) - 1))
                k.box(x - 1.8, x + 1.8, -half + 1.6, -half + 12, -0.35 * tall, t0 + 6, STONE)
    e = near + 4
    for i, q in enumerate(((-half + 3, half - 3, -half + 3, -e), (-half + 3, half - 3, e, half - 3), (-half + 3, -e, -e + 2, e - 2), (e, half - 3, -e + 2, e - 2))):
        if min(q[1] - q[0], q[3] - q[2]) > 8:
            roofs(k, q, z, k.by(14, 20, 0), s + 40 + i, 7)


def body(k, p, z0, z1, pitch, storey, deep, seed, boxes=4):
    """A length of tower: windows in a wall of cells between blind corners."""
    if k.far:
        return k.box(*p, z0 - 1, z1, BANDS, ROOF)
    q = (p[0] + deep, p[1] - deep, p[2] + deep, p[3] - deep)
    k.box(*q, z0 - 0.5, z1, BANDS, ROOF)
    for n, (a, b) in enumerate(sides(q)):
        cells(k, a, b, z0 + 1, z1 - 0.8, deep, pitch, storey, boxes, seed + n, heads=0.2, w=pitch * 0.16, most=deep + 1.2)
    c = deep * 1.6
    with laid(k):
        for x in (p[0], p[1] - c) if k.near else ():
            for y in (p[2], p[3] - c):
                # (A hand's breadth out of the cells.)
                k.box(x - 0.25, x + c + 0.25, y - 0.25, y + c + 0.25, z0 - 0.7, z1 + 0.7, PIERS, ROOF)


def pilotis(k, p, z0, z1, every=13.0):
    """A free storey: blades, a lit core, the floor a garden."""
    if k.far:
        return k.box(p[0] + 5, p[1] - 5, p[2] + 5, p[3] - 5, z0 - 1, z1 + 1, BANDS)
    k.box(p[0] + 7, p[1] - 7, p[2] + 6, p[3] - 6, z0 - 0.6, z1 + 0.6, BANDS)
    for a, b in () if not k.near else sides((p[0] + 2.4, p[1] - 2.4, p[2] + 2.4, p[3] - 2.4)):
        l = math.dist(a, b)
        m = max(1, round(l / every)) if k.near else 1
        with laid(k), k.wall(a, b):
            for i in range(m + 1):
                x = lerp(1.4, l - 1.4, i / m)
                k.box(x - 1.0, x + 1.0, z0 - 0.5, z1 + 0.5, -4.6, 1.0, STONE)
            k.box(2.6, l - 2.6, z1 - 0.8, z1 + 0.3, -3.4, -2.9, LAMP)
    k.box(*p, z0 - 1.2, z0 + 0.6, STONE, DECK)


def deco(k, p, s):
    """The hammer: four bodies, each hung out further than the one that carries it, a free storey of gardens under
    each; the lifts climb apart."""
    crust(k, 900, s, 80, 60, 46)
    q, z = (-34, 22, -26, 26), 74.0
    pilotis(k, q, 60, z)
    parts = ((192, (1.0, 6.0, 2.0, 3.0)), (192, (1.0, 6.6, 6.0, 1.4)), (174, (2.0, 7.0, 3.0, 6.0)), (88, None))
    for i, (h, out) in enumerate(parts):
        body(k, q, z, z + h, (11, 12, 13, 15)[i], (16, 16, 17, 21)[i], (3.6, 4.2, 4.8, 6.0)[i], s * 3 + 7 * i, 7)
        top = z + h + (6 if out else 5)
        k.box(q[0] - 0.6, q[1] + 0.6, q[2] - 0.6, q[3] + 0.6, z + h - 1, top, STONE, DECK if out else ROOF)
        z = top
        if out:
            pilotis(k, q, z, z + 15)
            q = corbel(k, q, z + 15, z + 35, out, 10.0, "add", 2.0)
            z += 35
    # The head's roof.
    if not k.far:
        rim(k, q, z, 2.0, 1.2)
        plant(k, q[0] + 18, q[3] - 14, z, 9.0)
        roofs(k, (q[0] + 4, q[0] + 34, q[2] + 4, q[2] + 40), z, 12, s + 3, 6)
        cannons(k, [(q[1] - 12 - 11 * a, q[2] + 12 + 11 * b, 4.0) for a in range(3) for b in range(2)], z, 12.0, 0.8)
    shaft(k, -56, -8, 14, 19, 40, z + 14)
    k.mast(-60, -10, z + 20, 1.0 if not k.far else 1.6, 899 - z - 20, 5)
    if k.far:
        return
    shaft(k, -52, 19, 11, 14, 40, 470)
    for h in range(118, int(z) - 40, k.by(56, 170, 1)):
        tie(k, (-51, -8), (-31, -8), h, 5.0, 5.6)
        if h < 420 and k.near:
            tie(k, (-48, 19), (-31, 18), h + 24, 4.2, 5.0)


def slab(k, p, z, h, s, deep=3.0):
    """A slab of flats: lengths of cells between free storeys."""
    n = max(1, round((h - z) / 112))
    t = (h - z) / n
    for i in range(n):
        a = z + i * t
        pilotis(k, p, a - 1, a + 10, 14)
        body(k, p, a + 10, a + t - 5, 9.6, 12.5, deep, s + 5 * i, 5)
        k.box(p[0] - 0.5, p[1] + 0.5, p[2] - 0.5, p[3] + 0.5, a + t - 6, a + t, STONE, ROOF)


def twin(k, p, s):
    """Two slabs of unequal height slid past each other, a bundle of shafts between them that goes over both;
    bridges at each free storey."""
    crust(k, 700, s, 68, 58, 40)
    a, b = (-54, 10, -31.6, -10.1), (-14, 55, 10.1, 31.6)
    if k.far:
        k.box(*a, 57, 520, BANDS, ROOF)
        k.box(*b, 57, 408, BANDS, ROOF)
        return shaft(k, -3, 0, 16, 18, 50, 640)
    slab(k, a, 58, 520, s)
    slab(k, b, 58, 408, s + 40)
    shaft(k, -3, 0, 16, 18.4, 40, 645)
    shaft(k, 17, -1, 9, 15, 40, 560)
    shaft(k, -20, 1, 8, 15, 40, 470)
    for i, z in enumerate((174, 290, 404)[:: k.by(1, 2, 1)]):
        tie(k, (-34, -10), (-34, 3), z, 8, 6)
        tie(k, (-34, 1), (-18, 1), z, 5, 5.4)
        if z < 400:
            tie(k, (32, 10), (32, -4), z + 2, 8, 6)
            tie(k, (32, -2), (18, -2), z + 2, 5, 5.4)
    roofs(k, (-51, 7, -28, -12), 520, k.by(11, 20, 0), s + 1, 7)
    roofs(k, (-11, 52, 12, 28), 408, k.by(11, 20, 0), s + 2, 7)
    k.mast(-3, 0, 654, 0.9, 45, 5)


def cane(k, x, y, r, z0, z1, knots, n=None, crown=True, heap="add"):
    """A ribbed round shaft, drums of rooms pushed out of it at some heights like the knots of a cane."""
    n = n or k.by(20, 8, 5)
    with k.heap(heap):
        k.lathe([(0, z0), (r, z0), (r, z1), (0, z1)], n, [STONE, PIERS, ROOF], (x, y), flags=(0, 1, 0))
    if k.far:
        return
    for z, m, out in knots:
        t = 5.6 * m
        k.lathe([(0, z), (r - 0.4, z), (r + out, z + 5), (r + out, z + t), (0, z + t)], n, [STONE, PLATES, BANDS, DECK], (x, y), flags=(0, 1, 1, 0))
        for i in range(1, m + 1) if k.near else ():
            h, e = z + 5.6 * i, r + out
            with laid(k):
                k.hoop([(e - 0.5, h - 0.7), (e + 1.0, h - 0.7), (e + 1.7, h + 0.9), (e + 1.1, h + 0.9), (e + 0.7, h + 0.1), (e - 0.5, h + 0.1)], n, STONE, (x, y))
    if crown:
        k.lathe([(0, z1 - 1), (r * 0.72, z1 - 1), (r * 0.72, z1 + r * 0.5), (r * 1.14, z1 + r * 0.8), (r * 1.14, z1 + r * 1.4), (0, z1 + r * 1.4)], n, [STONE, BANDS, PLATES, STONE, ROOF], (x, y), flags=(0, 1, 1, 1, 0))


def fin(k, p, s):
    """A bundle of canes of unequal height, drawn in as it climbs to one, and a needle on it."""
    crust(k, 800, s, 50, 56, 60)
    r = random.Random(s)
    canes = ((-3, 4, 12.5, 690), (15, -9, 11, 545), (-19, -10, 11.5, 430), (12, 20, 10, 330), (-22, 17, 9, 250), (30, 8, 7.5, 200), (0, -26, 9, 285))
    for i, (x, y, q, h) in enumerate(canes[: k.by(7, 7, 4)]):
        z, knots = 82 + 9 * i, []
        while z < h - 30:
            m = r.choice((3, 4, 6))
            knots.append((z, m, 3.0 if h - z > 110 else 4.6))
            z += 5.6 * m + r.uniform(44, 92)
        cane(k, x, y, q, 50, h, knots if k.near else knots[::2], n=k.by(16, 7, 4))
    k.mast(-3, 4, 706 if not k.far else 688, 2.2, 93 if not k.far else 111, 6)
    if not k.far:
        k.mast(15, -9, 559, 0.9, 40, 5)
        for z in range(120, 420, k.by(66, 150, 1)):
            tie(k, (-19, -10), (15, -9), z, 5, 6)
            if k.near and z < 300:
                tie(k, (-3, 4), (12, 20), z + 30, 5, 6)
    for i in range(k.by(4, 0, 0)):
        roofs(k, ((-47, -34, -40, 40), (38, 47, -40, 40), (-32, 34, -47, -38), (-32, 34, 33, 47))[i], 56, 10, s + i, 6)


def arch(k, p, s):
    """A gate: two towers of unequal width that carry a whole street of rooms across their heads; the sky between
    them."""
    crust(k, 450, s, 42, 54, 60)
    if k.far:
        k.box(-41, -17, -15, 15, 53, 300, BANDS, ROOF)
        k.box(18, 38, -13, 13, 53, 300, BANDS, ROOF)
        a, b = rect(-41, 38, -14, 14), rect(-44, 44, -26, 24)
        k.loft([(a, 296), (b, 322), (b, 420)], [PLATES, BANDS], ROOF, PLATES)
        return k.mast(-28, 0, 419, 1.0, 30, 3)
    left, right = (-41, -17, -15.3, 14.7), (18, 38, -13, 13)
    for i, (q, n) in enumerate(((left, 3), (right, 5))):
        pilotis(k, q, 55, 66, 12)
        z = 66
        for j in range(2):
            h = (118, 112)[j] if i == 0 else (112, 118)[j]
            body(k, q, z, z + h - 5, 8.6, 11, 2.6, s + n * 7 + j * 3, 4)
            k.box(q[0] - 0.5, q[1] + 0.5, q[2] - 0.5, q[3] + 0.5, z + h - 6, z + h, STONE, ROOF)
            z += h
    # The lintel: corbels from both towers, the street on them.
    z = 296
    for q, out in ((left, (2.0, 13, 8.5, 7.5)), (right, (13, 5.0, 10.5, 9.5))):
        corbel(k, (q[0] - 0.4, q[1] + 0.4, q[2] - 0.4, q[3] + 0.4), z, z + 24, out, 8, "add", 2.0)
    o = (-43.6, 43.6, -24.4, 23)
    k.box(*o, z + 23, z + 28, STONE, DECK)
    pilotis(k, o, z + 28.6, z + 38, 12)
    body(k, o, z + 38, z + 92, 9.8, 10.8, 3.4, s + 9, 6)
    k.box(o[0] - 0.8, o[1] + 0.8, o[2] - 0.8, o[3] + 0.8, z + 91, z + 97, STONE, ROOF)
    t = z + 97
    hill(k, -40, 6, -18, t, 4, 7.5, 5.0, 3.0, 11, 8)
    roofs(k, (10, 41, -21, 20), t, k.by(9, 16, 0), s + 12, 6)
    shaft(k, -43.0 + 6, 18.5, 8, 7, 40, 432, 0)
    for z in (118, 232):
        tie(k, (-22, 2), (23, -2), z, 7, 7)
    k.mast(-37, 18.5, 435, 0.5, 14, 4)


def needle(k, p, s):
    """The mast of the quarter: one shaft that thins in three goes, drums thrown out of it, the largest high up."""
    n = k.by(18, 8, 5)
    o = ring(0, 0, 19, k.by(12, 8, 6))
    with k.heap("body"):
        k.loft([(o, -315), (o, 0), (o, 46)], [UNDER, STONE], ROOF, TRIM)
        if k.far:
            k.lathe([(0, 30), (10.5, 30), (6.4, 420), (6.4, 650), (0, 651)], n, [STONE, PIERS, PIERS, STONE], flags=(0,))
        else:
            k.lathe([(0, 30), (10.5, 30), (8.2, 200), (6.4, 420), (6.4, 650), (3.0, 652), (2.4, 780), (0, 781)], n, [STONE, PIERS, PIERS, PIERS, STONE, STONE, STONE], flags=(0, 1, 1, 1, 0, 1, 0))
    k.mast(0, 0, 780 if not k.far else 645, 1.4 if not k.far else 2.6, 119 if not k.far else 254, 5)
    # Four blades that hold its foot.
    for i in range(k.by(6, 3, 0)):
        with k.at(turn=TAU * i / k.by(6, 3, 1)), section(k):
            k.plate([(4, 44), (18.4, 44), (17.6, 60), (9.4, 190), (4, 190)], -1.1, 1.1, STONE, STONE)
    drums = ((226, 14.0, 12), (316, 11.0, 6), (404, 12.5, 6), (560, 19.4, 30), (612, 15.0, 11), (700, 7.5, 6))
    for z, r, t in drums if not k.far else drums[3:4]:
        i = 7.5 if z < 640 else 2.6
        k.lathe([(0, z - r * 0.7), (i - 1.2, z - r * 0.7), (r, z), (r, z + t), (r - 1.4, z + t), (0, z + t + 0.4)], n, [STONE, PLATES, BANDS, STONE, ROOF], flags=(0, 1, 1, 0, 0))
        if k.near:
            for h in [z + 0.2] + [z + 5.6 * j for j in range(1, round(t / 5.6) + 1)]:
                k.hoop([(r - 1.5, h - 0.8), (r + 0.3, h - 0.8), (r + 0.58, h + 0.7), (r - 1.5, h + 0.7)], n, STONE)
            for j in range(9):
                with k.at(turn=TAU * j / 9), section(k):
                    k.plate([(i - 1.4, z - r * 0.7 - 1.5), (i + 0.2, z - r * 0.7 - 1.5), (r + 0.4, z - 0.6), (r + 0.4, z + 0.6), (i - 1.4, z + 0.6)], -0.45, 0.45, STONE, STONE)
    for i in range(k.by(3, 0, 0)):
        with k.at(turn=TAU * i / 3 + 0.4):
            k.box(6.0, 9.8, -0.8, 0.8, 214, 552, STONE)


def tray(k, r0, r1, z0, z1, h, turn, seed):
    """A storey of great cells on eight sides: its under side widens from r0 to r1 between z0 and z1, its walls go
    up to h."""
    a, b = ring(0, 0, r0, 8, turn), ring(0, 0, r1 - 2.6, 8, turn)
    k.loft([(a, z0 - 1), (a, z0), (b, z1), (b, h)], [STONE, PLATES, BANDS], ROOF, PLATES)
    k.loft([(ring(0, 0, r1, 8, turn), h - 1), (ring(0, 0, r1, 8, turn), h + 3)], STONE, ROOF, STONE)
    if k.far:
        return
    k.loft([(ring(0, 0, r1 - 0.6, 8, turn), z1 - 2.4), (ring(0, 0, r1, 8, turn), z1 + 1.4)], STONE, DECK, PLATES)
    for n, (u, v) in enumerate(zip(b, b[1:] + b[:1]) if k.near else ()):
        cells(k, u, v, z1 + 1, h - 1, 2.3, max(8.5, r1 * 0.26), 13.5, 1 + n % 2, seed + 3 * n, heads=0.2, w=2.0, most=3.4)


def lantern_tower(k, p, s):
    """Four blades hold up a stack of eight-sided trays, each wider than the one under it and turned on it; light
    between them: the lamp of the quarter."""
    crust(k, 550, s, 56, 54, 42)
    k.box(-8.5, 8.5, -8.5, 8.5, 50, 420, BANDS)
    for i in range(4):
        with k.at(turn=i * PI / 2 + 0.2), section(k):
            k.plate([(6, 53), (34, 53), (31, 72), (19.5, 190), (16, 300), (19, 318), (6, 318)], -2.0, 2.0, STONE, STONE)
    for i, z in enumerate((128, 206) if not k.far else ()):
        tray(k, 14, (30, 25)[i], z, z + 10, z + 24, 0.2 + 0.39 * i, s + i)
    r0 = 15.0
    for i, (r1, z, h) in enumerate(((31, 306, 356), (43, 366, 422), (54.5, 432, 497))):
        turn = 0.2 + PI / 8 * i
        tray(k, r0, r1, z, z + (12, 13, 14)[i], h, turn, s + 5 * i + 9)
        if i < 2:
            # The gap: a lit drum, short blades.
            r0 = r1 * 0.70
            k.loft([(ring(0, 0, r0 - 2, 8, turn), h - 1), (ring(0, 0, r0 - 2, 8, turn), h + 12)], BANDS)
            for j in range(k.by(8, 4, 0)):
                with k.at(turn=turn + TAU * j / k.by(8, 4, 1)), section(k):
                    k.plate([(r0 - 6, h + 2), (r0 + 2.4, h + 2), (r0 + 2.4, h + 12), (r0 - 6, h + 12)], -1.0, 1.0, STONE, STONE)
    # Its roof: a well of light, cannons round it.
    n = k.by(16, 8, 6)
    k.lathe([(0, 499), (21, 499), (21, 511), (17, 511), (17, 503), (0, 503)] if k.near else [(0, 499), (21, 499), (21, 511), (0, 511)], n, [STONE, STONE, STONE, STONE, BANDS], flags=(0, 1, 0, 1, 0))
    for i in range(k.by(8, 0, 0)):
        a = TAU * i / 8 + 0.2
        cannon(k, 36 * math.cos(a), 36 * math.sin(a), 4.2, 500, 12, a, 10)
    shaft(k, -43, 9, 9, 12, 50, 222)
    tie(k, (-41, 9), (-16, 4), 212, 5, 6)
    k.mast(0, 0, 502, 1.2, 47, 5)


def strata(k, p, s):
    """A round hall as wide as a quarter, flaring storey over storey from a ring of blades, open in its middle to
    a wood."""
    n = k.by(48, 20, 10)
    foot = ring(0, 0, 62, k.by(24, 12, 8))
    with k.heap("body"):
        k.loft([(foot, -112), (foot, 0), (foot, 42)], [UNDER, BANDS], DECK, TRIM)
    prof = ((34, 40), (38, 110), (52, 150), (70, 190), (84, 226), (88, 262), (88, 300))
    k.lathe([(0, 40)] + [(r, z) for r, z in prof] + [(50, 300), (46, 286), (0, 286)], n, [STONE, PIERS, BANDS, BANDS, BANDS, BANDS, BANDS, ROOF, STONE, DECK], flags=(0, 1, 1, 1, 1, 1, 1, 0, 1, 0))
    if k.far:
        return
    at = lambda z: next(lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(prof, prof[1:]) if z <= b[1] + 1e-6)
    for i, z in enumerate((118, 134, 150, 166, 182, 198, 214, 230, 246, 262, 278) if k.near else (150, 214, 262)):
        r = at(z)
        k.hoop([(r - 8, z - 1.6), (r + 4.2, z - 1.6), (r + 5.0, z + 1.8), (r + 4.2, z + 1.8), (r + 3.6, z + 0.5), (r - 8, z + 0.5)], n, [STONE] * 4 + [DECK, STONE], (0, 0))
    m = k.by(24, 8, 0)
    for i in range(m):
        # Blades: out of the foot, up under every floor, over the rim.
        with k.at(turn=TAU * (i + 0.5) / m), section(k):
            k.plate([(30, 41), (56, 41), (50, 70), (43, 108), (57, 150), (75, 190), (90, 226), (95.5, 262), (95.5, 304), (86, 304), (80, 226), (48, 150), (30, 104)], -1.3, 1.3, STONE, STONE)
    k.hoop([(84, 298), (97.5, 298), (98.6, 309), (84, 309)], n, STONE)
    k.hoop([(47, 298), (52, 298), (52, 304), (47, 304)], n, STONE)
    for i in range(k.by(18, 6, 0)):
        a = TAU * i / k.by(18, 6, 1)
        x, y = 69 * math.cos(a), 69 * math.sin(a)
        if i % 3:
            cannon(k, x, y, 4.2, 300, 13, a)
        elif k.near:
            with k.at(x, y, 0, a):
                k.box(-7, 7, -5, 5, 299.6, 306, BANDS, ROOF)
                k.box(-8, 8, -6, 6, 305.6, 307, STONE, ROOF)
    # In the middle: beds, a tall blade.
    for i in range(k.by(9, 0, 0)):
        a = TAU * i / 9 + 0.3
        with k.at(27 * math.cos(a), 27 * math.sin(a), 0, a):
            k.box(-7, 7, -3.4, 3.4, 285.6, 287.4, STONE, DECK)
    shaft(k, 0, 0, 13, 17, 280, 306, 0.6, False)
    shaft(k, -51, -30, 11, 15, 30, 248, 0.5)
    for z in (118, 182, 236)[:: k.by(1, 2, 1)]:
        tie(k, (-49, -28), (-0.62 * at(z), -0.42 * at(z)), z, 5, 7)


def cascade(k, p, s):
    """A mountain of flats: three hills side by side that never step together, their backs hung out over a void,
    tied to a wall of shafts."""
    o = rect(-107, 104, -104, 104)
    with k.heap("body"):
        k.loft([(o, -105), (o, 0), (o, 22)], [UNDER, BANDS], DECK, TRIM)
    if not k.far:
        for n in range(4):
            with k.heap("body"), k.at(turn=n * PI / 2):
                for i in range(k.by(6, 3, 0)):
                    x = lerp(-90, 90, i / k.by(5, 2, 1))
                    k.box(x - 2, x + 2, -109, -100, -105, 26, STONE)
    for i, (x0, x1, n, tread, y0) in enumerate(((-103, -37, 27, 4.2, -88), (-35, 29, 34, 3.4, -102), (31, 101, 20, 5.6, -94))):
        # (They step toward -x of the kind, where the city expects its terraces.)
        with k.at(turn=-PI / 2):
            y, top = hill(k, x0, x1, y0, 22, n, 7.4, tread, 16.0, 23.0, 18.0)
            roofs(k, (x0 + 3, x1 - 3, y - 28, y - 4), top - 0.2, k.by(14, 24, 0), s + i, 8)
            for u, v in (((x0, y), (x0, y0)), ((x1, y0), (x1, y))) if k.near else ():
                # In its blind ends rooms, along the slope.
                with laid(k), k.wall(u, v):
                    for j in range(4):
                        h = lerp(34, top - 62, j / 3)
                        x = lerp(5, (y - y0) * (1 - (h + 6) / (top - 22)), 0.15 + 0.45 * (j % 2))
                        x = x if u[1] == y else y - y0 - x - 18
                        thrown(k, x, x + 18, h, h + 15, 2.0, lip=1.5, deep=3.2)
    if k.far:
        return k.box(60, 92, -90, 60, 20, 240, BANDS, ROOF)
    # The wall behind: shafts and slabs, bridges into the hills.
    slab(k, (62, 88, -98, -30), 22, 246, s + 5, 3.4)
    slab(k, (66, 92, -10, 60), 22, 190, s + 9, 3.4)
    for y, h in ((-22, 281), (72, 262), (96, 214)):
        shaft(k, 74, y, 12, 14, 20, h)


# ---- Landmarks: rare, as wide as a district ----

def radial(k, pts, t, w, flat=1.0, mat=STONE):
    """A blade standing along a ray: its outline (distance, height), at an angle of an oval, w thick."""
    c, s = math.cos(t), math.sin(t) * flat
    l = math.hypot(math.sin(t), math.cos(t) * flat)
    e = (-math.sin(t) / l * w / 2, math.cos(t) * flat / l * w / 2)
    n = len(pts)
    v = [(r * c + g * e[0], r * s + g * e[1], z) for g in (-1, 1) for r, z in pts]
    k.put(v, [(tuple(range(n)), mat, 0, None), (tuple(reversed(range(n, 2 * n))), mat, 0, None)] + [((i, n + i, n + (i + 1) % n, (i + 1) % n), mat, 0, None) for i in range(n)])


def shell(k, p, s):
    """One great hall under folds of concrete that radiate from a well of light, off its middle; they climb to
    one side, and their feet run out over a ring of glass."""
    foot = oval(0, 0, 208, 208, k.by(36, 18, 8))
    with k.heap("body"):
        k.loft([(foot, -26), (foot, 0), (foot, 8.5)], [UNDER, BANDS], DECK, TRIM)
    m = k.by(26, 12, 6)
    c = (-34.0, 22.0)
    thick = 4.0
    ridge = lambda a: 0.5 + 0.5 * math.cos(a - 0.9)

    def out(a, r):
        # How far from the well the rim of the hall is, that way.
        b = c[0] * math.cos(a) + c[1] * math.sin(a)
        return -b + math.sqrt(b * b + r * r - c[0] ** 2 - c[1] ** 2)
    v, f, n = [], [], 2 * m
    for down in (0.0, thick):
        for ring_ in (0, 1):
            for i in range(n):
                a = TAU * i / n
                up = i % 2 == 0
                r = 48.0 if ring_ == 0 else out(a, 206 if up else 199)
                z = (lerp(56, 74.5, ridge(a)) if up else lerp(36, 46, ridge(a))) if ring_ == 0 else (lerp(27, 38, ridge(a)) if up else 15.0)
                v.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), z - down))
    for i in range(n):
        j = (i + 1) % n
        f += [((i, n + i, n + j), STONE, 0, None), ((i, n + j, j), STONE, 0, None),
              ((2 * n + i, 3 * n + j, 3 * n + i), PLATES, 0, None), ((2 * n + i, 2 * n + j, 3 * n + j), PLATES, 0, None),
              ((n + i, 3 * n + i, 3 * n + j, n + j), STONE, 0, None), ((i, j, 2 * n + j, 2 * n + i), STONE, 0, None)]
    k.put(v, f)
    # The glass under them, the drum of the well.
    q = k.by(48, 24, 10)
    k.lathe([(0, 8), (184, 8), (184, 13.5), (0, 13.5)], q, [STONE, BANDS, DECK], flags=(0, 1, 0))
    k.hoop([(46.5, 12), (52, 12), (52, 40), (46.5, 37)], q, [STONE, BANDS, STONE, BANDS], c)
    if k.far:
        return
    for i in range(m):
        # Under each valley a blade that takes it down to the ground.
        a = TAU * (2 * i + 1) / n
        r = out(a, 199)
        x, y = c[0] + r * math.cos(a), c[1] + r * math.sin(a)
        with k.at(x, y, 0, a), k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
            k.plate([(-19, 8.2), (-1, 8.2), (3.5, 15.5), (3.5, 17.5), (-19, 19)], -1.4, 1.4, STONE, STONE)
    for i in range(0, n, k.by(1, 2, 1)):
        # The lips of the folds, at the well: a crown of blades.
        a = TAU * i / n
        if i % 2 == 0:
            z = lerp(56, 74.5, ridge(a))
            with k.at(*c, 0, a), k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                k.plate([(44, z - 26), (52, z - 26), (56, z - 3), (56, z + 0.4), (44, z - 2)], -1.2, 1.2, STONE, STONE)
    basin(k, [(c[0] + 34 * math.cos(TAU * i / 24), c[1] + 34 * math.sin(TAU * i / 24)) for i in range(24)], 13.5, 1.0, 1.6, 0.4)
    r = random.Random(s)
    for i in range(k.by(16, 6, 0)):
        # Doors, cannons, plant on the ring outside.
        a = TAU * (i + 0.4 * r.random()) / k.by(16, 6, 1)
        x, y = 193 * math.cos(a), 193 * math.sin(a)
        with k.at(x, y, 0, a):
            if i % 4 == 0 and k.near:
                k.box(-6, 10, -8, 8, 8.2, 17, STONE, ROOF)
                k.box(9.5, 12, -6, 6, 8.4, 15, BANDS, ROOF)
            elif i % 4 == 2 and k.near:
                for g in (-7, 0, 7):
                    cannon(k, 5, g, 2.6, 8.5, 8, 0)
            else:
                k.box(-3, 8, -5, 5, 8.2, 12, MACHINE if k.near else STONE, ROOF)
    shaft(k, 150, -92, 15, 20, 4, 60, -0.5)


def assembly(k, p, s):
    """An arena held up in the air: a ring of seats, high on one side, on blades that lean out; broken where two
    walls of unequal height let the city in; an island on the lake inside."""
    k.scale = 6.0  # (so wide a thing: its hairs' breadths are fingers')
    n, m = k.by(80, 28, 12), k.by(6, 3, 1)
    flat, a0, gap = 0.80, 0.62, 0.19
    with k.heap("body"):
        o = oval(0, 0, 442, 442 * flat, k.by(48, 24, 10))
        k.loft([(o, -91), (o, 0), (o, 5)], [UNDER, BANDS], DECK, TRIM)
    high = lambda t: 74 + 150 * (0.5 + 0.5 * math.cos(t - 2.6)) ** 1.2
    round_ = (a0 + gap / 2, a0 + TAU - gap / 2)

    def seats(t):
        h = high(t)
        q = [(196, 3), (330, 3), (346, h * 0.30), (428, h * 0.82), (434, h), (408, h)]
        for j in range(m):
            z = lerp(h - 7, 14, (j / m) ** 0.72)
            q += [(lerp(404, 196, j / m), z), (lerp(404, 196, (j + 1) / m), z)]
        return q
    with k.heap("body"):
        k.hoop(seats, n, [TRIM, BANDS, PLATES, BANDS, STONE, STONE] + [DECK, BANDS] * m, (0, 0), round_, flat)
    if k.far:
        return k.box(-70, -10, 0, 50, 4, 60, STONE, DECK)
    b = k.by(44, 14, 0)
    for i in range(b):
        # The blades: out of the ground, along the under side of the seats, over the rim.
        t = lerp(round_[0] + 0.02, round_[1] - 0.02, i / (b - 1))
        h = high(t)
        radial(k, [(326, 2), (372, 2), (380, h * 0.22), (437, h * 0.72), (441.5, h + 7), (428, h + 7), (400, h * 0.60), (340, h * 0.32)], t, 6.5, flat)
    k.hoop(lambda t: [(402, high(t) - 1), (440, high(t) - 1), (440, high(t) + 5), (402, high(t) + 5)], n, STONE, (0, 0), round_, flat)
    for i in range(k.by(15, 0, 0)):
        t = lerp(round_[0] + 0.14, round_[1] - 0.14, i / 14)
        h = high(t)
        radial(k, [(196, 4), (408, 4), (408, h + 0.5), (404, h - 3), (300, lerp(h - 7, 14, 0.5 ** 0.72) + 7), (196, 15)], t, 5, flat)
    r = random.Random(s)
    for i in range(k.by(22, 0, 0)):
        # Rooms thrown out under the rim, between the blades.
        t = lerp(round_[0], round_[1], 0.02 + (int(r.random() * 43) + 0.5) / 43 * 0.96)
        h, f = high(t), r.choice((0.62, 0.78))
        x, y, d = 408 * math.cos(t), 408 * flat * math.sin(t), r.uniform(12, 24)
        with k.at(x, y, 0, math.atan2(math.sin(t), math.cos(t) * flat)):
            k.box(-30, 24, -d / 2, d / 2, h * f, h * f + 13, STONE, ROOF)
            k.box(23, 25, -d / 2 + 2, d / 2 - 2, h * f + 2, h * f + 11, BANDS, STONE)
    # The two walls at the breach, a bridge between their heads.
    for g, h in ((1, 176), (-1, 132)):
        t = a0 + g * (gap / 2 + 0.012)
        radial(k, [(180, 3), (438, 3), (441, h * 0.6), (441, h), (380, h), (250, h * 0.42), (180, h * 0.30)], t, 13, flat, PIERS)
    e = [(420 * math.cos(a0 + g * (gap / 2 + 0.012)), 420 * flat * math.sin(a0 + g * (gap / 2 + 0.012))) for g in (-1, 1)]
    tie(k, *e, 108, 16, 16)
    tie(k, *[(x * 0.8, y * 0.8) for x, y in e], 52, 12, 12)
    # The lake, its island of steps, a roof on four blades.
    basin(k, oval(-10, 8, 176, 128, k.by(32, 16, 8)), 5, 1.4, 2.4, 0.5)
    for j in range(k.by(5, 2, 0)):
        q = 5 / k.by(5, 2, 1)
        with k.heap("body"):
            k.box(-96 + 9 * j * q, 30 - 9 * j * q, -36 + 9 * j * q, 66 - 9 * j * q, 3, 7.5 + 3.2 * (j + 1) * q, STONE, DECK)
    k.box(20, 190, -8, 12, 3, 9.5, STONE, DECK)
    for x in (-62, -4):
        for y in (-6, 36):
            k.box(x - 3, x + 3, y - 7, y + 7, 18, 62, STONE)
    q = corbel(k, (-66, 0, -14, 44), 56, 74, (22, 22, 18, 18), 12, "add", 3)
    k.box(q[0] - 0.6, q[1] + 0.6, q[2] - 0.6, q[3] + 0.6, 73.4, 82, STONE, ROOF)
    cannons(k, [(-58 + 17 * i, 2 + 26 * j, 5.6) for i in range(4) for j in range(2)], 82, 17, 0.7)
    for i in range(k.by(10, 0, 0)):
        # Blocks to sit on, in the water.
        a = 0.4 + 0.6 * i
        x, y = -10 + 146 * math.cos(a), 8 + 102 * math.sin(a)
        if not (x > 0 and abs(y) < 24):
            with k.at(x, y, 0, a):
                k.box(-9, 9, -6, 6, 4, 7.6 + 2 * (i % 2), STONE, DECK)
    shaft(k, -92, 84, 17, 22, 3, 150, 0.4)


def nave(k, p, s):
    """A mountain range of flats: two rows of hills back to back, cut by gorges, shafts in the seam between them
    that grow toward one great head at the end; a long water before it."""
    with k.heap("body"):
        k.box(-330, 300, -330, 320, -147, 10, UNDER, DECK)
        k.loft([(rect(-346, 346, -192, 176), -146), (rect(-346, 346, -192, 176), 0), (rect(-346, 346, -192, 176), 34)], [UNDER, BANDS], DECK, TRIM)
    # Toward the water, high; away from it, lower.
    south = ((-332, -168, 13), (-146, 32, 17), (54, 222, 21))
    north = ((-326, -196, 9), (-174, 4, 12), (26, 222, 14))
    for i, (x0, x1, n) in enumerate(south):
        y, top = hill(k, x0, x1, -176, 34, n, 9.6, 104.0 / n, 20.0, 28.0, 30.0)
        roofs(k, (x0 + 5, x1 - 5, y - 34, y - 6), top - 0.2, k.by(24, 40, 0), s + i, 12)
    for i, (x0, x1, n) in enumerate(north):
        with k.at(turn=PI):
            y, top = hill(k, -x1, -x0, -168, 34, n, 9.6, 92.0 / n, 14.0, 28.0, 26.0)
            roofs(k, (-x1 + 5, -x0 - 5, y - 28, y - 5), top - 0.2, k.by(24, 40, 0), s + 5 + i, 12)
    for i, (x, h) in enumerate(((-157, 226), (-90, 206), (43, 312), (-24, 252), (130, 286))[: k.by(5, 5, 2)]):
        shaft(k, x, 2, 20, 26, 30, h)
    for x, z, y in ((-157, 74, -112), (43, 88, -118), (43, 140, -84), (-157, 118, -84)) if not k.far else ():
        tie(k, (x - 15, y), (x + 15, y), z, 12, 12)
    # The head: it stands apart on its blades, wider and wider.
    q = (248, 300, -62, 44)
    if k.far:
        k.loft([(rect(*q), 30), (rect(*q), 250), (rect(228, 340, -90, 66), 290), (rect(228, 340, -90, 66), 396)], [BANDS, PLATES, BANDS], ROOF)
        return
    pilotis(k, q, 34, 56, 26)
    body(k, q, 56, 216, 17, 19, 6, s + 3, 6)
    k.box(q[0] - 1, q[1] + 1, q[2] - 1, q[3] + 1, 215, 224, STONE, DECK)
    pilotis(k, q, 224, 246, 26)
    q = corbel(k, q, 246, 284, (20, 38, 28, 22), 18, "add", 4)
    body(k, q, 284, 372, 20, 21, 8, s + 4, 6)
    k.box(q[0] - 1.5, q[1] + 1.5, q[2] - 1.5, q[3] + 1.5, 370, 380, STONE, ROOF)
    roofs(k, (q[0] + 5, q[1] - 5, q[2] + 5, q[3] - 60), 380, k.by(24, 40, 0), s + 6, 14)
    cannons(k, [(q[0] + 20 + 21 * i, q[3] - 18 - 21 * j, 7.6) for i in range(4) for j in range(2)], 380, 24, 2.2)
    shaft(k, 231, -20, 22, 28, 30, 394, 0, True)
    k.mast(231, -28, 406, 1.4, 13, 4)
    for z in (128, 238) if k.near else (238,):
        tie(k, (222, -20), (252, -20), z, 14, 14)
    # The water, its walks; machines and low roofs behind.
    basin(k, rect(-300, 190, -312, -236), 10, 1.4, 2.4, 0.5)
    for i, x in enumerate((-250, -130, -10, 110)):
        k.box(x, x + 16, -326, -190, 9.6, 12.6, STONE, DECK)
        if k.near:
            for j in range(5):
                k.box(x + 22 + 17 * j, x + 33 + 17 * j, -290 + 8 * ((i + j) % 4), -279 + 8 * ((i + j) % 4), 9.6, 12.4 + 1.4 * (j % 2), STONE, DECK)
    roofs(k, (-320, 290, 186, 312), 10, k.by(34, 60, 0), s + 9, 18)
    roofs(k, (204, 292, -322, -206), 10, k.by(30, 50, 0), s + 10, 18)


# ---- What flies, and what stands on the squares ----

def wedge(k, pts, w, mat=HULL, taper=0.82, top=None):
    """An outline (x, z) seen from the side, w wide below, narrower above."""
    lo, hi = min(z for _, z in pts), max(z for _, z in pts)
    n = len(pts)
    half = lambda z: w / 2 * lerp(1.0, taper, (z - lo) / (hi - lo))
    v = [(x, g * half(z), z) for g in (-1, 1) for x, z in pts]
    k.put(v, [(tuple(range(n)), mat, 0, None), (tuple(reversed(range(n, 2 * n))), mat, 0, None)] + [((i, n + i, n + (i + 1) % n, (i + 1) % n), mat, 0, None) for i in range(n)])


def pod(k, x0, x1, y, z, r):
    """A square engine, its light behind."""
    k.box(x0, x1, y - r, y + r, z - r, z + r, HULL if k.near else TRIM)
    if k.near:
        k.box(x0 - 0.12 * r, x0 + 0.1, y - r * 0.72, y + r * 0.72, z - r * 0.72, z + r * 0.72, ENGINE)
        for g in (-1, 1):
            k.box(x0 + 0.2 * (x1 - x0), x0 + 0.8 * (x1 - x0), y - r * 0.8, y + r * 0.8, *sorted((z + g * r * 0.9, z + g * r * 1.12)), TRIM)


def speeder(k, p, s):
    """A block with a planed nose: a cab set back in it, four square engines. Its nose to +x."""
    o = [(-3.1, 0.34), (2.2, 0.30), (3.35, 0.62), (3.35, 0.80), (1.9, 1.16), (-2.7, 1.24), (-3.1, 1.0)]
    if k.far:
        return k.box(-3.1, 3.2, -1.0, 1.0, 0.35, 1.2, HULL)
    wedge(k, o, 2.3, HULL, 0.80)
    if not k.near:
        return [pod(k, -3.35, -1.9, g * 1.18, 0.72, 0.30) for g in (-1, 1)] and None
    with k.heap("carve"):
        k.box(-1.7, 0.9, -0.74, 0.74, 0.78, 2.2, TRIM)
    with k.heap("last"):
        for x in (0.1, -1.0):
            k.box(x - 0.34, x + 0.26, -0.68, 0.68, 0.70, 0.94, STONE)
            k.box(x - 0.52, x - 0.32, -0.68, 0.68, 0.70, 1.40, STONE)
        for x, y in ((0.02, 0.36), (-1.08, -0.34)):
            k.lathe([(0, 0.9), (0.20, 0.95), (0.23, 1.32), (0.09, 1.48), (0.13, 1.56), (0.13, 1.70), (0, 1.78)], 6, TRIM, (x, y))
        k.box(0.62, 0.86, -0.7, 0.7, 0.75, 1.14, MACHINE)
        k.box(0.86, 0.92, -0.66, 0.66, 1.0, 1.52, BANDS)
    for g in (-1, 1):
        pod(k, -3.36, -1.8, g * 1.22, 0.74, 0.31)
        pod(k, 1.0, 2.1, g * 1.16, 0.56, 0.22)
        k.box(-1.8, 1.0, *sorted((g * 1.06, g * 1.20)), 0.50, 0.74, TRIM)
        k.box(3.2, 3.42, g * 0.55 - 0.18, g * 0.55 + 0.18, 0.64, 0.76, LAMP)
        k.box(-3.18, -3.0, g * 0.5 - 0.2, g * 0.5 + 0.2, 1.0, 1.1, LAMP)
    k.box(-2.9, -1.95, -0.62, 0.62, 1.18, 1.34, MACHINE, TRIM)
    k.box(2.0, 2.7, -0.4, 0.4, 0.9, 1.06, TRIM)


def barge(k, p, s):
    """A freighter: a keel like a beam, crates in its open ribs, a cab thrown out over its nose."""
    if k.far:
        return k.box(-21.5, 21.5, -4.6, 4.6, 1.0, 7.4, HULL)
    wedge(k, [(-21, 1.6), (17, 1.2), (21.8, 2.9), (21.8, 4.0), (18, 5.0), (-21, 5.0)], 9.4, HULL, 1.0)
    r = random.Random(s)
    m = k.by(6, 3, 0)
    for i in range(m):
        x0, x1 = lerp(-18.6, 8, i / m), lerp(-18.6, 8, (i + 1) / m) - 0.9
        h = r.uniform(2.0, 3.4)
        k.box(x0, x1, -3.6, 3.6, 4.8, 5.0 + h, (HULL, MACHINE, STONE)[i % 3], ROOF)
        if k.near:
            for g in (-1, 1):
                k.box(x1 + 0.12, x1 + 0.78, *sorted((g * 4.0, g * 5.1)), 2.2, 8.8, TRIM)
            k.box(x1 + 0.12, x1 + 0.78, -5.1, 5.1, 8.4, 9.2, TRIM)
    k.box(9.6, 17.4, -4.0, 4.0, 4.8, 7.4, HULL, ROOF)
    k.loft([(rect(11, 17.0, -3.4, 3.4), 7.2), (rect(11, 18.8, -3.4, 3.4), 9.4), (rect(11.4, 18.2, -3.0, 3.0), 9.8)], [BANDS, HULL], HULL, HULL)
    if k.near:
        k.box(-20, 9, -1.4, 1.4, 0.4, 1.8, MACHINE, TRIM)
        for g in (-1, 1):
            k.box(-19, 15, *sorted((g * 4.6, g * 4.95)), 2.6, 3.4, TRIM)
            k.box(21.6, 21.95, g * 2.6 - 0.6, g * 2.6 + 0.6, 3.1, 3.7, LAMP)
    for g in (-1, 1):
        pod(k, -22.3, -16.5, g * 5.0, 3.3, 1.5)
        if k.near:
            pod(k, 6.0, 11.0, g * 5.3, 2.2, 1.0)


def mast(k, p, s):
    """A light of the squares: a pillar of concrete split down its head, the light in the split."""
    if k.far:
        return k.lathe([(0.3, 0.0), (0.24, 8.0), (0, 13.9)], 3, [STONE, LAMP], flags=(0,))
    k.box(-0.58, 0.58, -0.45, 0.45, 0, 0.42, STONE, bevel=0.05)
    for g, top in ((-1, 13.95), (1, 12.4)):
        a, b = sorted((g * 0.06, g * 0.44)), sorted((g * 0.09, g * 0.24))
        k.loft([(rect(*a, -0.32, 0.32), 0.3), (rect(*b, -0.20, 0.20), top)], STONE, STONE, STONE)
    k.box(-0.40, 0.40, -0.28, 0.28, 0.3, 4.6, STONE, bevel=0.05)
    k.box(-0.10, 0.10, -0.11, 0.11, 4.4, 11.6, LAMP)
    if k.near:
        for z in (6.6, 9.0, 11.4):
            k.box(-0.30, 0.30, -0.24, 0.24, z, z + 0.22, STONE)
        k.box(-0.44, -0.38, -0.1, 0.1, 1.2, 2.0, TRIM)
        k.box(-0.2, 0.2, -0.34, -0.2, 2.6, 3.9, MACHINE)


def bridge(k, p, s):
    """A covered bridge along x: a deep beam of cells, a walk inside, a line of light under it."""
    l = 19.96
    if k.far:
        return k.box(-l, l, -2.9, 2.9, 1.6, 8.0, BANDS, ROOF)
    k.box(-l, l, -3.3, 3.3, 2.2, 3.1, STONE, DECK)
    k.box(-l, l, -2.6, 2.6, 3.0, 7.4, BANDS, ROOF)
    k.box(-l, l, -3.5, 3.5, 7.2, 8.5, STONE, ROOF)
    with k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
        for y in (-1.9, 1.9):
            k.plate([(-l, 0.5), (-13, 0.5), (-5, 1.5), (5, 1.5), (13, 0.5), (l, 0.5), (l, 2.5), (-l, 2.5)], y - 0.5, y + 0.5, STONE, STONE)
    n = k.by(9, 3, 0)
    for g in (0, PI):
        with k.at(turn=g), k.wall((-l, -2.6), (l, -2.6)):
            for i in range(n + 1):
                x = lerp(0.7, 2 * l - 0.7, i / n)
                upright(k, x, 1.0, 0.95, 2.6, 7.6)
            if k.near:
                for i in (1, 4, 5) if g == 0 else (2, 6):
                    x0, x1 = lerp(0.7, 2 * l - 0.7, i / n) + 0.6, lerp(0.7, 2 * l - 0.7, (i + 1) / n) - 0.6
                    thrown(k, x0, x1, 3.6, 6.9, 1.7, lip=0.3, deep=0.7)
    k.box(-l + 1, l - 1, -0.25, 0.25, 1.95, 2.35, LAMP)
    if k.near:
        for i in range(4):
            bed(k, (-17 + 9 * i, -11 + 9 * i, -1.6, 1.6), 8.45, 0.45)


def rail(k, p, s):
    """A length of parapet along x: one slab of concrete, a row of slots through it, a coping."""
    l = 3.96
    if k.far:
        return k.box(-l, l, -0.16, 0.16, 0, 1.24, STONE)
    k.box(-l, l, -0.26, 0.26, 0, 0.30, STONE, bevel=0.04)
    k.box(-l, l, -0.24, 0.24, 0.98, 1.24, STONE, bevel=0.05)
    if not k.near:
        return k.box(-l, l, -0.10, 0.10, 0.2, 1.1, STONE)
    for i in range(9):
        x = -3.7 + 0.925 * i
        w = 0.30 if i % 4 else 0.24
        k.box(x - w, x + w, -0.15, 0.15, 0.2, 1.05, STONE)


def statue(k, p, s):
    """Three slabs that hold one another up, a round hole struck through the tallest."""
    if k.far:
        k.box(-2.1, 2.1, -2.1, 2.1, 0, 2.6, STONE)
        return k.loft([(rect(-1.2, 1.2, -0.8, 0.8), 2.5), (rect(-0.6, 1.4, -0.5, 0.5), 15.8)], STONE, STONE)
    k.box(-2.45, 2.45, -2.45, 2.45, 0, 0.5, STONE, bevel=0.06)
    k.box(-1.9, 2.1, -1.9, 1.7, 0.4, 2.0, STONE, bevel=0.08)

    def leaf(o, y0, y1, holes=()):
        with k.part():
            with k.heap("body"), k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                k.plate(o, -y1, -y0, STONE, STONE)
            for x, z, r in holes:
                with k.heap("cut"), k.frame(Matrix(((1, 0, 0, x), (0, 0, -1, 0), (0, 1, 0, z), (0, 0, 0, 1)))):
                    n = k.by(18, 8, 4)
                    k.plate(ring(0, 0, r, n), -y1 - 1, -y0 + 1, STONE, STONE, [1] * n)
    leaf([(-1.5, 1.8), (0.1, 1.8), (0.9, 7.5), (1.9, 14.6), (0.4, 15.95), (-1.6, 12.4), (-1.9, 8.0)], -0.55, 0.45, ((-0.35, 11.0, 0.95),))
    leaf([(0.3, 1.8), (1.9, 1.8), (2.3, 6.4), (0.8, 9.8), (-0.2, 9.2), (0.9, 6.2)], 0.35, 1.25)
    leaf([(-2.3, 1.8), (-0.8, 1.8), (-0.6, 4.6), (1.4, 7.4), (1.0, 8.4), (-2.0, 6.0)], -1.45, -0.45)
    if k.near:
        k.box(-1.0, -0.2, -2.0, -1.8, 0.8, 1.5, TRIM)
        k.lathe([(0, 1.7), (0.5, 1.9), (0.5, 2.3), (0, 2.5)], 10, LAMP, (1.6, -1.2))


# ---- On the walls of the wells, and between the squares ----

def ledge(k, p, s):
    """A landing tray thrown out of a wall (the plane y = 23, behind it) on deep brackets; hangars like the
    mouths of great pipes at its back. Its deck is 6 m up."""
    z = 6.0
    o = [(-22.6, 22.95), (-22.6, -7), (-17, -13.5), (17, -13.5), (22.6, -7), (22.6, 22.95)]
    if k.far:
        k.prism([o[0], o[1], (0, -13.5), o[4], o[5]], z - 2, z, STONE, DECK)
        return k.box(-22.6, 22.6, 17, 22.95, z - 0.2, 11.7, BANDS, ROOF)
    with k.heap("body"):
        k.loft([([(x * 0.93, lerp(22.95, y, 0.93)) for x, y in o], z - 1.6), (o, z - 0.7), (o, z)], STONE, DECK, PLATES)
        k.box(-22.8, 22.8, 16.4, 22.97, z - 1.4, 11.8, STONE, ROOF)
    with k.heap("cut"):
        for x, r in ((-13.0, 4.4), (0.0, 4.4), (13.0, 4.4)):
            k.box(x - r, x + r, 15, 22.3, z, z + 4.7, STONE, DECK)
            c = k.heaps["cut"][-1]
            c.f = [(f, MACHINE if i == 4 else m, g, uv) for i, (f, m, g, uv) in enumerate(c.f)]
    for i, x in enumerate((-20.4, -12, -4, 4, 12, 20.4)[:: k.by(1, 2, 1)]):
        # Brackets under the tray.
        with section(k):
            f = -12.4 if abs(x) < 18 else -7.0
            k.plate([(22.94, 0.05), (20.4, 0.05), (f, z - 1.9), (f, z - 1.0), (22.94, z - 1.0)], x - 0.7, x + 0.7, STONE, STONE)
    for x in (-13.0, 0.0, 13.0):
        # The frames of the hangars, thicker below; a hood.
        for g in (-1, 1):
            k.box(*sorted((x + g * 4.4, x + g * 5.9)), 13.6, 17, z - 0.1, z + 5.2, STONE)
        k.box(x - 6.0, x + 6.0, 13.2, 17, z + 4.6, z + 5.9, STONE, ROOF)
        if k.near:
            k.box(x - 3.6, x + 3.6, 14.0, 14.5, z + 4.35, z + 4.62, LAMP)
    if not k.near:
        return
    k.inlay(z, DECK, [(rect(-21.4, 21.4, -5.4, -5.0), STONE), (square(0, 1.5, 17), STONE), (square(0, 1.5, 15.4), DECK), (square(0, 1.5, 4.4), STONE), (square(0, 1.5, 3.2), DECK)])
    rim(k, (-22.6, 22.6, 17.2, 22.8), 11.7, 0.28, 0.4)
    for g in (-1, 1):
        # Upstands where no ship comes in.
        k.box(*sorted((g * 22.5, g * 21.8)), -6.6, 12.8, z - SINK, z + 1.1, STONE)
        k.box(*sorted((g * 21.4, g * 17.6)), 6.4, 11.6, z - SINK, z + 3.0, STONE, ROOF)
        k.box(*sorted((g * 17.7, g * 17.4)), 7.4, 10.6, z + 1.2, z + 2.5, BANDS)
        k.box(*sorted((g * 20.6, g * 18.2)), 2.4, 4.6, z - SINK, z + 1.3, MACHINE, TRIM)
        for i in range(4):
            k.box(g * (4 + 4 * i) - 0.18, g * (4 + 4 * i) + 0.18, -13.1, -12.7, z - 0.1, z + 0.24, LAMP)
    with k.heap("last"):
        k.box(-16, -11.6, 19.4, 22.4, z - 0.1, z + 1.8, HULL, TRIM)
        k.box(10.4, 16, 20.0, 22.4, z - 0.1, z + 1.0, MACHINE, TRIM)
        for x in (-13.0, 0.0, 13.0):
            k.box(x - 3.4, x + 3.4, 21.8, 22.4, z + 3.6, z + 3.9, LAMP)
    for x in (-9.0, 6.6):
        k.lathe([(0, 11.6), (1.0, 11.6), (1.0, 11.98), (0, 11.98)], 10, STONE, (x, 20))


def steps(k, p, s):
    """A broad flight between two squares, from the front (y = -8, at the foot) up to the back (y = 8, 4 m up):
    three runs, blocks to sit on at one side twice as high as the steps, water down a chute at the other."""
    l, top = 19.8, 4.0
    runs = ((-8.0, 0.0, 9), (-3.6, 1.44, 8), (1.0, 2.72, 8))  # where each begins, how high, how many
    if k.far:
        with k.heap("body"), section(k):
            return k.plate([(-8, 0), (8, 0), (8, top), (4, top)], -l, l, STONE, STONE, None, DECK)

    def flight(x0, x1, each):
        """The whole flight seen from its end, drawn out from x0 to x1; each: how many steps in one."""
        back = []
        for y, z, n in runs:
            m = max(1, round(n / each)) if k.near else 2
            for i in range(m):
                back += [(y + 0.36 * n * i / m, z + 0.16 * n * i / m), (y + 0.36 * n * i / m, z + 0.16 * n * (i + 1) / m)]
        with section(k):
            k.plate([(-8.0, 0.0), (8.0, 0.0), (8.0, top)] + [q for q in reversed(back)][:-1], x0, x1, STONE, STONE, None, DECK)
    with k.heap("body"):
        flight(-l + 0.9, 9.6, 1)
        if k.near:
            flight(9.5, 16.6, 4)
        else:
            flight(9.5, 16.6, 2)
        k.box(16.5, l - 0.9, -7.6, 8, 0, 0.35, STONE, WATER)
    for i, (y0, z) in enumerate(((-6.8, 0.75), (-5.0, 1.35), (-3.2, 1.95), (-1.4, 2.55), (0.6, 3.15), (2.8, 3.6))[:: k.by(1, 2, 1)]):
        k.box(16.55, l - 0.95, y0, 7.9, 0.1, z, STONE, WATER)
        k.box(16.55, l - 0.95, y0 - 0.14, y0 + 0.12, 0.1, z + 0.12, STONE, STONE)
    k.box(16.55, l - 0.95, 5.0, 8.0, 0.1, top - 0.02, STONE, DECK)
    # Cheeks in blocks; lights in the shade of them.
    for x0, x1, high in ((-l, -l + 1.0, 0.55), (l - 1.0, l, 0.55), (16.3, 16.9, 0.22)):
        for (y, z, n), end in zip(runs, (-3.5, 1.1, 7.9)):
            b = min(z + 0.16 * n + high, top + 0.55 if high > 0.3 else top - 0.02)
            k.box(x0, x1, y - (0.5 if y > -8 else 0), end, 0.02, b, STONE, STONE, bevel=0.04)
    for y, z, n in runs if k.near else ():
        for i in range(2):
            q, h = y + 0.36 * n * (0.3 + 0.45 * i), z + 0.16 * n * (0.3 + 0.45 * i)
            k.box(-l + 0.95, -l + 1.05, q, q + 0.55, h + 0.34, h + 0.46, LAMP)
        # Beds of earth on the blocks, a rail of concrete up the middle.
        k.box(11, 14.5, y + 0.36 * n - 0.9, y + 0.36 * n + 0.6, z, min(z + 0.16 * n + 0.4, top + 0.4), STONE, DECK)
        a, b = (-2.0, y + 0.2, z + 0.95), (-2.0, y + 0.36 * n - 0.2, min(z + 0.16 * n + 0.80, 4.72))
        k.bar(a, b, 0.22, 0.20, STONE)
        for t in (0.0, 1.0):
            g = [lerp(u, v, t) for u, v in zip(a, b)]
            k.box(-2.12, -1.88, g[1] - 0.14, g[1] + 0.14, max(g[2] - 1.3, 0.05), g[2] + 0.05, STONE)


def plaza(k, p, s):
    """A square to stay in, level with the deck: still water with blocks in it under a roof as heavy as a hill,
    mushrooms of concrete, beds in rows, cannons of light; two broad walks across it are free. The deck is at
    the top."""
    h, e = 90.0, 52.0
    base(k, 90, h - 4.0, s + 3)
    o, i = square(0, 0, 2 * e), square(0, 0, 2 * e - 3)
    with k.heap("body"):
        if k.far:
            k.prism(o, h - 5, h, STONE, DECK)
        else:
            k.loft([(i, h - 5), (i, h - 2.2), (o, h - 1.5), (o, h)], STONE, DECK, STONE)
    walks = [(rect(-51, 51, -9.6, -8.9), STONE), (rect(-51, 51, 1.5, 2.2), STONE), (rect(-15.4, -14.7, -51, 51), STONE), (rect(-4.5, -3.8, -51, 51), STONE)]
    grid = [(rect(-51, 51, y, y + 0.3), STONE) for y in (-44, -36, -28, -20, 12, 22, 32, 42)] + [(rect(x, x + 0.3, -51, 51), STONE) for x in (-46, -36, -26, 6, 16, 26, 36, 46)]
    k.inlay(h, DECK, k.by(grid + walks, walks, []))
    if k.far:
        k.box(8, 46, 34, 48, h - SINK, h + 9, STONE, ROOF)
        return basin(k, rect(6, 44, 6, 30), h)
    # The water; the slabs one crosses it by; blocks that stand in it.
    basin(k, rect(4, 47, 5.6, 32), h, 0.45, 1.0)
    for j in range(k.by(9, 4, 0)):
        q = 9 / k.by(9, 4, 1)
        k.box(6.4 + 4.4 * j * q, 9.6 + 4.4 * j * q, 12.4 + 1.6 * (j % 2), 15.8 + 1.6 * (j % 2), h - SINK, h + 0.40, STONE)
    for x, y, w, up in ((12, 24.5, 2.6, 6.4), (16.6, 26.6, 2.2, 9.6), (20.2, 23.8, 3.0, 3.4), (37, 9.6, 3.6, 2.2)):
        k.box(x - w / 2, x + w / 2, y - w / 2, y + w / 2, h - SINK, h + up, STONE, bevel=0.06)
    # The roof: a slab of deep coffers on four blades, over the end of the water.
    x0, x1, y0, y1 = 5, 48, 28, 49.4
    for x in (11, 24, 37, 45.6)[:: k.by(1, 1, 1)]:
        k.box(x - 0.6, x + 0.6, 40, 47.6, h - SINK, h + 6.4, STONE)
        if k.near:
            k.box(x - 1.0, x + 1.0, 39.6, 48.0, h - SINK, h + 0.5, STONE)
    k.loft([(rect(x0 + 2, x1 - 2, y0 + 9, y1 - 1), h + 6.0), (rect(x0, x1, y0, y1), h + 8.4), (rect(x0, x1, y0, y1), h + 10.2)], [PLATES, STONE], ROOF, PLATES)
    k.box(12, 44, 47.2, 48.4, h - SINK, h + 6.4, BANDS)
    if k.near:
        for x in (15, 21, 29, 35, 41):
            bench(k, x, x + 3.6, 43.6, 44.5, h)
        for x in (17.4, 30.4, 41.2):
            k.box(x - 2.4, x + 2.4, 44.8, 45.2, h + 5.7, h + 6.2, LAMP)
        cannons(k, [(10 + 6.4 * j, 45, 1.3) for j in range(6)], h + 10.2, 3.4, -PI / 2)
    # Mushrooms: pillars that open into square cups.
    for x, y, up, r in ((-38, 13, 6.2, 4.8), (-28.4, 19, 7.4, 5.2), (-39, 25.6, 5.2, 4.2), (-27, 31, 6.0, 4.4), (-38, 38, 7.0, 5.0)):
        a = square(x, y, 1.3)
        k.loft([(a, h - SINK), (square(x, y, 1.0), h + up * 0.55), (square(x, y, 2 * r), h + up), (square(x, y, 2 * r), h + up + 0.5)], [STONE, PLATES, STONE], ROOF, STONE)
        if k.near:
            k.box(x - 1.7, x + 1.7, y - 1.7, y + 1.7, h - SINK, h + 0.46, STONE)
            k.box(x - 0.8, x + 0.8, y - 0.8, y + 0.8, h + up * 0.40, h + up * 0.44, LAMP)
    # A raised corner: three steps, a hall for the stairs that go down, cannons.
    for j in range(k.by(3, 1, 0)):
        k.box(-49.8, -20 - 0.9 * j, -49.8, -20 - 0.9 * j, h - SINK, h + 0.15 * (j + 1) * k.by(1, 3, 1), STONE, DECK)
    z = h + 0.45
    k.box(-47.6, -36, -47.6, -34, z - SINK, z + 4.4, BANDS, ROOF)
    k.box(-48.6, -34.4, -48.6, -32.4, z + 4.0, z + 5.6, STONE, ROOF)
    if k.near:
        for x in (-48.2, -35.4):
            k.box(x, x + 0.8, -48, -33, z - SINK, z + 4.4, STONE)
        cannons(k, [(-29 + 5.0 * a, -45 + 5.0 * b, 1.7) for a in range(2) for b in range(3)], z, 4.6, PI / 4)
        bed(k, (-47, -38, -29, -24), z, 0.6)
        bench(k, -34, -25, -28.6, -27.7, z)
    # The fourth quarter: beds in rows, seats along them, a low wall that turns round a sunk-looking court.
    for a in range(k.by(4, 2, 0)):
        for b in range(k.by(3, 2, 0)):
            x, y = 4 + 11.6 * a * 4 / k.by(4, 2, 1), -46.4 + 11.4 * b * 3 / k.by(3, 2, 1)
            if (a, b) == (2, 1):
                continue
            bed(k, (x, x + 6.4, y, y + 5.4), h, 0.62)
            if k.near:
                bench(k, x + 0.6, x + 5.4, y + 6.4, y + 7.2, h)
    k.box(27.4, 33.2, -34.6, -33.8, h - SINK, h + 2.4, STONE)
    k.box(33.0, 33.8, -34.6, -29, h - SINK, h + 2.4, STONE)
    for x, y in ((-17.6, -14), (-1.6, -14), (1.6, 34), (-20, 38), (14, -12.2), (38, -12.2), (-34, 5.0), (49, 3.6))[:: k.by(1, 3, 1)]:
        # Lights: a pillar split by its lamp.
        k.box(x - 0.5, x + 0.5, y - 0.4, y + 0.4, h - SINK, h + 0.4, STONE)
        for g in (-1, 1):
            k.box(*sorted((x + g * 0.08, x + g * 0.34)), y - 0.24, y + 0.24, h + 0.2, h + 7.4 - 0.5 * (g > 0), STONE)
        if k.near:
            k.box(x - 0.10, x + 0.10, y - 0.12, y + 0.12, h + 3.2, h + 6.4, LAMP)
    # The edge: a parapet with an opening on each side, never in the middle, and a stage before it.
    for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
        with k.at(turn=q * PI / 2):
            with k.heap("body"):
                out = [(at - 6, -e + 0.5), (at - 4.4, -e - 2.86), (at + 4.4, -e - 2.86), (at + 6, -e + 0.5)]
                k.loft([([(lerp(at, x, 0.75), -e + 0.5 + (y + e - 0.5) * 0.3) for x, y in out], h - 2.2), (out, h - 0.6), (out, h)], STONE, DECK, STONE)
            y, up = -e + 0.7, h + 0.03 * q  # (never quite level where they meet at the corners)
            c = 0.5 if q % 2 else 1.3  # (they do not cross at the corners)
            for a, b in ((-e + c, at - 7), (at + 7, e - c)):
                k.box(a, b, y - 0.46, y + 0.46, h - SINK, up + 0.32, STONE)
                k.box(a, b, y - 0.40, y + 0.40, up + 0.92, up + 1.2, STONE)
                if not k.near:
                    k.box(a, b, y - 0.2, y + 0.2, h, h + 1.0, STONE)
                    continue
                n = max(2, round((b - a) / 2.6))
                for i in range(n + 1):
                    x = lerp(a + 0.6, b - 0.6, i / n)
                    k.box(x - 0.6, x + 0.6, y - 0.26, y + 0.26, h, h + 1.0, STONE)
            for x in (at - 7, at + 7):
                # A block at each side of the opening, split by its light.
                for g in (-1, 1) if k.near else (0,):
                    w = 0.40 if k.near else 0.8
                    k.box(x + g * 0.52 - w, x + g * 0.52 + w, y - 0.72, y + 0.72, h - SINK, h + 2.3 - 0.4 * (g > 0), STONE)
                if k.near:
                    k.box(x - 0.15, x + 0.15, y - 0.5, y + 0.5, h + 0.2, h + 1.6, LAMP)


def bench(k, x0, x1, y0, y1, z):
    """A seat: a slab on two blocks."""
    k.box(x0, x1, y0, y1, z + 0.30, z + 0.46, STONE)
    for x in (x0 + 0.4, x1 - 0.9):
        k.box(x, x + 0.5, y0 + 0.1, y1 - 0.1, z - SINK, z + 0.36, STONE)
