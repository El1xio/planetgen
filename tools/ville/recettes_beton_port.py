"""The starport of béton: the fortress. A dam of raw concrete, folded twice, crosses the whole port and holds the still water of
a moat against its back; ribs lean on it, hangars are sunk between them, and in its middle fold it opens in terraces of cells: the
terminal. From there one line goes out square to it, over the water on one side, down a solid ramp to the city on the other.
The greatest of the ribs goes on up: the control tower, a battered blade split by a slot, the watch a band of light in it. Before
and behind, slabs metres thick go down by steps to the edge, with the doors of the hangars flush in them. All of it sits down:
nothing here is wider above than below. Nothing grows here: DECK and ROOF, that
green worlds plant with moss, are never used."""
import math
import random
from kit import (BANDS, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, STONE, TRIM, UNDER, WATER, grown, lerp, rect, ring, soft, square)
from recettes_faille_port import band, bx, ccw, chevron, corners, dashes, octo, rim, slant, spark, strip, way_of
from recettes_faille_quartiers import clip, loose, middle


# ---- Words ----

def floor(k, z, base, shapes):
    k.inlay(z, base, [(ccw(o), m) for o, m in shapes])


def sweep(k, path, prof, mats, ends=STONE, open_=()):
    """A closed outline (so far to the right of the way, height) drawn along a broken line, mitred at its folds. mats: one to each
    side of it; open_: the sides nobody sees."""
    n, m, v = len(path), len(prof), []
    way = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(path, path[1:])]
    for i, p in enumerate(path):
        a, b = way[max(i - 1, 0)], way[min(i, n - 2)]
        x, y = a[1] + b[1], -a[0] - b[0]
        s = 2 / (x * x + y * y)
        v += [(p[0] + x * s * o, p[1] + y * s * o, z) for o, z in prof]
    mats = mats if isinstance(mats, (list, tuple)) else [mats] * m
    f = [((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j), mats[j], 0, None) for i in range(n - 1) for j in range(m)]
    f += [(tuple(reversed(range(m))), ends, 0, None), (tuple(range((n - 1) * m, n * m)), ends, 0, None)]
    k.put(v, f)
    if open_:
        q = k.heaps[k.into][-1]
        q.f = [c for i, c in enumerate(q.f) if i >= (n - 1) * m or i % m not in open_]


def fin(k, x, w, pts, mat=STONE, top=None, bare=True):
    """In the frame of a wall: a blade standing out of it at x. pts: (out, height), from the foot of its back, round by the front, to
    the top of its back; top: how thick it is at the head (its width at the foot is w)."""
    h0, h1, n = min(p[1] for p in pts), max(p[1] for p in pts), len(pts)
    t = w if top is None else top
    v = [(x + g * lerp(w, t, (h - h0) / (h1 - h0)) / 2, h, o) for g in (-1, 1) for o, h in pts]
    f = [((j, (j + 1) % n, n + (j + 1) % n, n + j), mat, 0, None) for j in range(n)] + [(tuple(reversed(range(n))), mat, 0, None), (tuple(range(n, 2 * n)), mat, 0, None)]
    k.put(v, f)
    if bare:
        # (Neither its back nor its foot.)
        k.heaps[k.into][-1].f = [c for i, c in enumerate(k.heaps[k.into][-1].f) if i not in (0, n - 1)]


def kerb(k, a, b, z0, za, zb, mat=STONE):
    """A kerb between two outlines, the second inside the first, its back sloping up from the outer one to the inner one."""
    n = len(a)
    v = [(*p, z) for o, z in ((a, z0), (a, za), (b, zb), (b, z0)) for p in o]
    f = [((r * n + i, r * n + (i + 1) % n, ((r + 1) % 4) * n + (i + 1) % n, ((r + 1) % 4) * n + i), mat, 0, None) for r in range(4) for i in range(n)]
    k.put(v, f)
    del k.heaps[k.into][-1].f[3 * n:]


def battered(k, x0, x1, y0, y1, z0, z1, e, wall=STONE, top=MACHINE):
    """A block whose walls lean in by e metres."""
    e = min(e, 0.3 * (x1 - x0), 0.3 * (y1 - y0))
    k.loft([(rect(x0, x1, y0, y1), z0), (rect(x0 + e, x1 - e, y0 + e, y1 - e), z1)], wall, top, wall)
    k.heaps[k.into][-1].f.pop(-2)


def bordered(o, mat, line, wide=3.0):
    o = ccw(o)
    return [(o, line), (grown(o, -wide), mat)]


# ---- The slabs ----

def slab(k, o, z, top, base=61.0, thick=7.0, back=3.4):
    """One floor of the port: metres of concrete, their lower edge planed; under it a storey of cells set back."""
    o = ccw(o)
    with k.heap("body"):
        if k.far:
            return k.prism(o, base, z, STONE, top, TRIM)
        q, c = grown(o, -back), 0.8 if k.near else 0.0
        rings = [(q, base), (q, z - thick - 1.6), (o, z - thick + 1.2), (o, z - c)] + ([(grown(o, -c), z)] if c else [])
        k.loft(rings, [BANDS, STONE, STONE, STONE], top, TRIM, (0, 0, 0, 2))


def edged(k, o, z, rows, seed=0, pitch=10.5, reach=1.0, dip=8.6):
    """What goes round a slab: a parapet as thick as a wall, a rail on it, and, along the sides named in rows, sloping blades that
    carry it. rows: side of the outline -> how low they go, or None."""
    o = ccw(o)
    r = random.Random(seed)
    if k.far:
        return
    n = len(o)
    for i in range(n):
        a, b = o[i], o[(i + 1) % n]
        l = math.dist(a, b)
        low = rows.get(i, 0)
        if low is None or l < 4:
            continue
        with loose(k), k.wall(a, b):
            if k.near:
                # The parapet, broken where a stair or a drain goes through it.
                x = 0.4
                while x < l - 3:
                    q = min(x + r.uniform(30, 66), l - 0.4)
                    if l - q < 9:
                        q = l - 0.4
                    k.box(x, q, z - 0.3, z + 1.25, -2.0, -0.75, STONE)
                    k.heaps[k.into][-1].f = [c for c in k.heaps[k.into][-1].f if c[0] != (0, 1, 5, 4)]
                    bx(k, x + 0.5, q - 0.5, z + 1.2, z + 1.75, -1.5, -1.3, TRIM)
                    x = q + 1.6
                # A line of light under the edge, broken by the blades.
                bx(k, 1, l - 1, z - dip, z - dip + 0.5, -2.4, -1.8, LAMP)
            if low:
                m = max(1, round(l / (pitch * k.by(1, 2.2, 1))))
                for j in range(m):
                    x = l * (j + 0.5) / m
                    e = (5.0 if j % 5 else 7.0) * reach
                    fin(k, x, 1.9 if j % 5 else 3.2, [(-4, low), (e, low), (e, low + 1.5), (0.9, z + (0.5 if j % 5 else 1.9)), (-1.0, z + (0.5 if j % 5 else 1.9))], STONE, 1.3 if j % 5 else 2.6)


def hatch(k, u, v, w, d, z, leaves=4, along=True, seed=0, big=False, e_=1.0):
    """The door of a hangar, closed: a frame of concrete that slopes up to it, a pit, leaves like coffers of steel and concrete."""
    c = 0.15 * min(w, d)
    o = octo(u, v, w, d, c)
    if k.far:
        return
    with k.heap("cut"):
        k.prism(o, z - 4.0, z + 1, STONE, TRIM, TRIM)
    out = (8.0 if big else 5.5) * e_
    with loose(k):
        kerb(k, grown(o, out), grown(o, 0.05), z - 0.3, z + 0.4, z + (2.4 if big else 1.9))
        if k.near:
            for a, b in zip(o, o[1:] + o[:1]):
                l = math.dist(a, b)
                with k.wall(a, b):
                    # Blocks astride the frame; a line of light along its inner side.
                    m = max(1, round(l / 22))
                    for i in range(m + 1 if l > 34 else 1):
                        x = lerp(3, l - 3, i / m) if l > 34 else l / 2
                        t = 2.6 if big else 1.9 * e_
                        fin(k, x, 2 * t, [(-0.7, z - 1.5), (out + 1.6, z - 0.3), (out + 1.6, z + 0.9), (0.6, z + 3.0), (-0.7, z + 3.0)], STONE, 1.5 * t)
                        # (A shoe of steel over it, at its foot a lamp.)
                        bx(k, x - 0.42 * t, x + 0.42 * t, z + 2.6, z + 3.25, -0.95, 1.1, TRIM)
                        if big:
                            bx(k, x - 0.5 * t, x + 0.5 * t, z + 0.15, z + 0.55, out + 1.5, out + 1.85, LAMP)
                    if 12 < l <= 34:
                        for g in (-1, 1):
                            q = (l / 2 - t - 1.6) / 2
                            fin(k, l / 2 + g * (t + 0.6 + q), 2 * q, [(1.6, z), (out - 1.2, z), (out - 1.2, z + 0.95), (1.6, z + (2.45 if big else 2.0))], TRIM)
                        bx(k, 1, l - 1, z + 1.7, z + (2.7 if big else 2.2), -0.5, 0.5, TRIM)
                    if l > 26:
                        bx(k, 5, l - 5, z - 0.9, z - 0.3, -0.5, 0.2, LAMP)
                        # A shoe of steel along its edge, plates let into its back between the blocks.
                        bx(k, 1, l - 1, z + 1.7, z + (2.7 if big else 2.2), -0.5, 0.5, TRIM)
                        for i in range(m):
                            x = lerp(3, l - 3, (i + 0.5) / m)
                            q = (l - 6) / m / 2 - t * 1.5
                            fin(k, x, 2 * q, [(1.6, z), (out - 1.2, z), (out - 1.2, z + 0.95), (1.6, z + (2.45 if big else 2.0))], TRIM if (i + seed) % 3 else HULL)
        for i in range(leaves):
            a, b = lerp(-0.5, 0.5, i / leaves), lerp(-0.5, 0.5, (i + 1) / leaves)
            q = rect(u + w * a + 0.4, u + w * b - 0.4, v - d / 2, v + d / 2) if along else rect(u - w / 2, u + w / 2, v + d * a + 0.4, v + d * b - 0.4)
            for j in range(8):
                p, e = o[j], o[(j + 1) % 8]
                q = clip(q, p, (e[1] - p[1], p[0] - e[0]))
            if len(q) < 3:
                continue
            t = z - 1.6 - 0.6 * (i % 2)
            k.prism(q, z - 3.9, t, TRIM, TRIM, TRIM)
            k.heaps[k.into][-1].f.pop(-2)
            if not k.near:
                continue
            m = middle(q)
            lu, lv = (w / leaves, d) if along else (d / leaves, w)
            last = i in (0, leaves - 1)
            half = lv / 2 - (c if last else 0) - 1.6
            with k.at(m[0] if along else u, v if along else m[1], 0, 0 if along else PI / 2):
                e = lu / 2 - 1.6
                s = max(2, round(2 * half / (15 if big else 12)))
                for j in range(s + 1):
                    y = lerp(-half, half, j / s)
                    bx(k, -e, e, y - 0.8, y + 0.8, t - 0.2, t + 0.75, STONE)
                    if j < s and big:
                        y = lerp(-half, half, (j + 0.5) / s)
                        bx(k, -e, e, y - 0.3, y + 0.3, t - 0.2, t + 0.4, MACHINE)
                for g in (-1, 1):
                    bx(k, g * e - 0.65, g * e + 0.65, -half, half, t - 0.2, t + 0.6, STONE)
                if big and s > 2:
                    for j in (1, s - 2):
                        y0, y1 = lerp(-half, half, j / s) + 1.6, lerp(-half, half, (j + 1) / s) - 1.6
                        bx(k, -e + 1.4, e - 1.4, y0, y1, t - 0.2, t + 0.3, HULL)
        if k.near:
            for p in o:
                l = math.dist(p, (u, v))
                f = 1 + (out + 3.4 * e_) / l
                spark(k, u + (p[0] - u) * f, v + (p[1] - v) * f, z - 0.1, 1.7 * e_, 1.3 * e_)


def marks(u, v, w, d, way, seed, big):
    """Paint and light round a door: bars at its threshold, strokes that count it, light round its cut corners."""
    r, out, e = random.Random(seed), [], 9.6 if big else 7.0
    o = octo(u, v, w, d, 0.15 * min(w, d))
    if way[1]:
        y0, y1 = sorted((v + way[1] * (d / 2 + e + 4), v + way[1] * (d / 2 + e + (15 if big else 11))))
        n = max(4, round(w / 11))
        out += [(rect(u - w * 0.42 + 0.62 * w * i / n, u - w * 0.42 + 0.62 * w * (i + 0.52) / n, y0, y1), STONE) for i in range(n)]
        out += [(rect(u + w * 0.27 + 5.0 * i, u + w * 0.27 + 5.0 * i + 2.8, y0, y1), HULL) for i in range(r.randint(2, 4))]
    else:
        x0, x1 = sorted((u + way[0] * (w / 2 + e + 4), u + way[0] * (w / 2 + e + (15 if big else 11))))
        n = max(4, round(d / 11))
        out += [(rect(x0, x1, v - d * 0.42 + 0.62 * d * i / n, v - d * 0.42 + 0.62 * d * (i + 0.52) / n), STONE) for i in range(n)]
        out += [(rect(x0, x1, v + d * 0.27 + 5.0 * i, v + d * 0.27 + 5.0 * i + 2.8), HULL) for i in range(r.randint(2, 4))]
    return out + (band(o, e, e + 2.2, LAMP) if big else corners(o, e, e + 1.7, LAMP, 0.3))


# ---- What is cut in them, what stands on them ----

def well(k, u, v, w, d, z, low, turn=0.0):
    """A well of light: deep, its corners cut, walls of cells, a glow at the bottom."""
    if k.far:
        return
    with k.at(u, v, 0, turn):
        o = octo(0, 0, w, d, 0.2 * min(w, d))
        with k.heap("cut"):
            k.loft([(grown(o, -1.5), low), (o, z + 1)], BANDS, TRIM, TRIM)
        with loose(k):
            kerb(k, grown(o, 3.0), grown(o, 0.05), z - 0.3, z + 0.5, z + 1.7)
            if not k.near:
                return
            for a, b in zip(o, o[1:] + o[:1]):
                l = math.dist(a, b)
                with k.wall(b, a):
                    # (Looking from inside.)
                    m = max(1, round(l / 5.5))
                    for i in range(m + (l > 8)):
                        x = l * i / m if l > 8 else l / 2
                        fin(k, min(max(x, 0.6), l - 0.6), 1.1, [(-0.6, low), (3.0, low), (1.0, z + 0.3), (-0.6, z + 0.3)])
                    for y in range(1, max(2, round((z - low) / 7))):
                        h = lerp(low, z, y / max(2, round((z - low) / 7)))
                        bx(k, 0, l, h - 0.5, h + 0.5, -0.8, 1.4, STONE, STONE)
                    bx(k, 1, l - 1, low + 0.6, low + 1.5, 0.8, 1.9, LAMP)


def coffers(k, x0, y0, nx, ny, pitch, z, deep):
    """A field of deep coffers, battered inside, light at the bottom of some."""
    a = pitch * 0.76
    if k.far:
        return [(rect(x0, x0 + nx * pitch, y0, y0 + ny * pitch), TRIM)]
    glow = []
    for i in range(nx):
        for j in range(ny):
            if (i, j) in ((0, ny - 1), (nx - 1, 0)):
                continue
            x, y = x0 + pitch * (i + 0.5), y0 + pitch * (j + 0.5)
            with k.heap("cut"):
                k.loft([(square(x, y, a * 0.62), z - deep), (square(x, y, a), z + 1)], STONE, TRIM, TRIM)
            glow.append((square(x, y, a * (0.40 if (i * 3 + j) % 4 else 0.2)), LAMP))
    if k.near:
        floor(k, z - deep, TRIM, glow)
    return []


def bunker(k, u, v, w, d, z, h, seed):
    """What serves the doors: a low house that sits down, a slit of light all along it, a hood; beside it what it feeds."""
    if k.far:
        return
    r = random.Random(seed)
    g, l, t = r.choice((-1, 1)), max(w, d), min(w, d)
    with loose(k), k.at(u, v, 0, (0 if w > d else PI / 2) + (PI if g < 0 else 0)):
        if not k.near:
            return battered(k, -l * 0.5, l * 0.15, -t / 2, t / 2, z - 0.3, z + h, 1.6)
        bx(k, -l / 2, l / 2, -t / 2, t / 2, z - 0.3, z + 0.6, STONE, STONE)
        battered(k, -l * 0.49, l * 0.08, -t * 0.47, t * 0.47, z + 0.5, z + h * 0.66, 0.24 * h, STONE)
        battered(k, -l * 0.40, -l * 0.08, -t * 0.34, t * 0.34, z + h * 0.6, z + h, 0.12 * h, PIERS)
        for s in (-1, 1):
            y = s * (t * 0.47 - 0.02 * h)
            bx(k, -l * 0.43, l * 0.02, y - 0.3, y + 0.3, z + h * 0.24, z + h * 0.36, TRIM)
            bx(k, -l * 0.42, l * 0.01, y - 0.36, y + 0.36, z + h * 0.36, z + h * 0.40, LAMP)
        for i in range(max(2, round(l * 0.36 / 4))):
            # Its cells of concrete, machines between them.
            x = lerp(l * 0.12, l * 0.47, i / (max(2, round(l * 0.36 / 4)) - 1))
            bx(k, x - 0.45, x + 0.45, -t * 0.42, t * 0.42, z + 0.4, z + h * 0.5, STONE)
            if r.random() < 0.8:
                bx(k, x + 0.4, x + 3.2, -t * 0.32, t * r.uniform(0, 0.32), z + 0.4, z + h * r.uniform(0.2, 0.42), MACHINE, TRIM)
        bx(k, -l * 0.2, -l * 0.2 + 0.5, -0.25, 0.25, z + h - 0.2, z + h + 8, TRIM)


def plant(k, x0, x1, y0, y1, z, h, r):
    """One machine of the trenches."""
    c = r.random()
    ym = (y0 + y1) / 2
    if c < 0.35:
        bx(k, x0, x1, y0, y1, z - 0.3, z + h * 0.75, MACHINE, TRIM)
        for i in range(max(2, int((x1 - x0) / 2.6))):
            x = lerp(x0, x1, (i + 0.5) / max(2, int((x1 - x0) / 2.6)))
            bx(k, x - 0.4, x + 0.4, y0 - 0.5, y1 + 0.5, z - 0.3, z + h * 0.8, STONE)
    elif c < 0.6:
        battered(k, x0, x1, y0, y1, z - 0.3, z + h, 1.4, PIERS)
        q = min(x1 - x0, y1 - y0) * 0.28
        k.lathe([(q, z + h - 0.2), (q, z + h + 1.2), (q * 0.7, z + h + 1.2), (0, z + h + 0.4)], 8, [TRIM, TRIM, MACHINE], ((x0 + x1) / 2, ym), flags=(0,))
    elif c < 0.82:
        q = min(y1 - y0, h) * 0.46
        k.pipe([(x0 + 0.4, ym, z + q + 0.8), (x1 - 0.4, ym, z + q + 0.8)], q, 8, PLATES)
        for f in (0.2, 0.8):
            x = lerp(x0, x1, f)
            bx(k, x - 0.8, x + 0.8, y0, y1, z - 0.3, z + q + 0.8, STONE)
    else:
        for i in range(3):
            battered(k, lerp(x0, x1, 0.14 * i), lerp(x1, x0, 0.08 * i), y0, y1, z - 0.3 + h * 0.32 * i, z + h * (0.36 + 0.32 * i), 0.8, (PIERS, STONE, MACHINE)[i])


def trench(k, a, b, w, z, top, seed):
    """Between two slabs: mains, machines, and portals of concrete that keep its walls apart."""
    if k.far:
        return
    r, l = random.Random(seed), math.dist(a, b)
    with loose(k), way_of(k, a, b):
        s = w * 0.40
        for i in range(k.by(5, 2, 0)):
            t = r.uniform(0.8, 1.7) if k.near else 2.0
            y, h = -s + (i + 0.5) * w * 0.5 / k.by(5, 2, 1), z + 2.6 + (0, 3.6, 1.2, 4.4, 0.8)[i]
            c = l * r.uniform(0.25, 0.7)
            k.pipe([(1, y, h), (c, y, h), (c + 4, y, h + r.choice((-1.5, 1.7, 0.01))), (l - 1, y, h)], t, k.by(6, 4, 3), (TRIM, PLATES, MACHINE, STONE, TRIM)[i])
        n = max(1, round(l / k.by(17, 40, 1)))
        for i in range(n + 1):
            # The portals.
            x = lerp(4, l - 4, i / n)
            h = top - (7.5 if i % 4 else 1.0)
            bx(k, x - 1.1, x + 1.1, -w / 2 + 2, w / 2 - 2, h - 2.6, h, STONE)
            if k.near:
                for g in (-1, 1):
                    with way_of(k, (x, g * w / 2), (x + 1, g * w / 2)) if g > 0 else k.at(x, -w / 2, 0, PI):
                        v = [(p, -q, e) for p in (-1.1, 1.1) for q, e in ((-3.4, z - 0.3), (6.0, z - 0.3), (3.0, h - 2), (-3.4, h - 2))]
                        k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(4)])
        if not k.near:
            return
        x = 6.0
        while x < l - 10:
            q = r.uniform(6, 14)
            if r.random() < 0.85:
                plant(k, x, min(x + q, l - 2), w * 0.12, w * 0.38, z, r.uniform(0.3, 0.75) * (top - z - 6), r)
            x += q + r.uniform(1, 3.5)
        for i in range(max(1, round(l / 26))):
            x = l * (i + 0.5) / max(1, round(l / 26))
            bx(k, x - 6, x + 6, w * 0.07, w * 0.07 + 0.9, z - 0.2, z + 0.6, LAMP)


def vents(k, u, v, z, nx, ny, s):
    """Heads of shafts, close together: stubs of concrete, a lid of steel over each."""
    if not k.near:
        return
    r = random.Random(s)
    with loose(k):
        bx(k, u - 1.2, u + nx * 5.4 - 0.4, v - 1.2, v + ny * 5.4 - 0.4, z - 0.3, z + 0.4, STONE)
        for i in range(nx):
            for j in range(ny):
                x, y, h = u + 5.4 * i, v + 5.4 * j, r.uniform(1.6, 3.2)
                if r.random() < 0.85:
                    battered(k, x, x + 3.8, y, y + 3.8, z + 0.3, z + h, 0.7, STONE, TRIM)
                    bx(k, x + 0.4, x + 3.4, y + 0.4, y + 3.4, z + h + 0.5, z + h + 0.8, TRIM)


def pylon(k, u, v, z, h, turn=0.0, always=False):
    """A mast of light: a blade that thins."""
    if not (k.near or always and not k.far):
        return
    with loose(k), k.at(u, v, 0, turn):
        k.loft([(rect(-2.4, 1.0, -0.9, 0.9), z - 0.3), (rect(-0.6, 0.4, -0.3, 0.3), z + h)], STONE, STONE, STONE)
        if not k.near:
            return
        bx(k, 0.4, 2.8, -0.9, 0.9, z + h - 1.2, z + h - 0.6, TRIM)
        bx(k, 0.6, 2.6, -0.8, 0.8, z + h - 1.8, z + h - 1.15, LAMP)


def baffle(k, a, b, z, h=5.0):
    """Blast walls: slabs of concrete that lean."""
    if not k.near:
        return
    l = math.dist(a, b)
    n = max(1, round(l / 9))
    with loose(k), k.wall(a, b):
        for i in range(n):
            x0, x1 = l * i / n + 0.35, l * (i + 1) / n - 0.35
            v = [(x, y, o) for x in (x0, x1) for o, y in ((1.6, z - 0.3), (0.0, z + h), (-0.8, z + h), (-1.2, z - 0.3))]
            k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), HULL if j == 1 and i % 2 else STONE, 0, None) for j in range(3)])
            fin(k, x1 + 0.35, 0.9, [(-0.8, z - 0.3), (-3.6, z - 0.3), (-0.8, z + h * 0.8)], STONE)


# ---- The dam ----

A, B, C, D = (-464, 45), (-130, 45), (95, 270), (464, 270)
CREST = 137.0
OUT = math.sqrt(0.5)


def along(a, b, s, out=0.0):
    """A point s metres on the way from a to b, so far to its right."""
    l = math.dist(a, b)
    x, y = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    return a[0] + x * s + y * out, a[1] + y * s - x * out


def dam(k):
    """Its core: a battered face before, terraces behind, down to the water."""
    if k.far:
        prof, mats = [(44, 60), (22, 136), (-13, 136), (-52, 100), (-52, 60)], [STONE, STONE, BANDS, BANDS, TRIM]
    else:
        prof = [(46, 60), (43, 90), (23, 133), (19, CREST), (-11, CREST), (-13, 127), (-24, 127), (-26, 117), (-37, 117), (-39, 107), (-50, 107), (-53, 60)]
        mats = [STONE, STONE, STONE, TRIM, BANDS, STONE, BANDS, STONE, BANDS, STONE, BANDS, TRIM]
    with k.heap("body"):
        sweep(k, [A, B, C, D], prof, mats)


def face(y):
    """How far out the battered face of the dam is at a height."""
    return lerp(43, 23, (y - 90) / 43) if y > 90 else lerp(46, 43, (y - 60) / 30)


def bays(k, a, b, x0, widths, z, seed):
    """Along one leg of the dam: great ribs, and between them hangars, their doors shut."""
    r = random.Random(seed)
    if k.far:
        with loose(k), k.wall(a, b):
            x = x0
            for w in [0] + list(widths):
                x += w
                fin(k, x, 10, [(20, z - 2), (68, z - 2), (30, CREST + 5), (16, CREST + 5)], STONE, 8)
        return
    with loose(k), k.wall(a, b):
        x = x0
        for i, w in enumerate(list(widths) + [None]):
            # A rib: it comes down from over the crest and steps out on the floor.
            fin(k, x, 9.6, [(20, z - 0.4), (70, z - 0.4), (70, z + 5), (31, CREST + 4), (28, CREST + 7), (14, CREST + 7), (14, CREST - 2)], STONE, 7.0)
            if k.near:
                fin(k, x, 13, [(30, z - 0.4), (61, z - 0.4), (61, z + 9), (54, z + 12), (30, z + 12)], PIERS, 12)
                k.bar((x, z + 6, 70.1), (x, CREST + 3, 31.9), 1.0, 0.5, LAMP)
            if w is None:
                break
            m, d, h = x + w / 2, w - 17, 40 if w > 80 else 29
            l0, l1 = m - d / 2, m + d / 2
            # The lintel, planed under and over; the walls beside the door.
            v = [(p, y, o) for p in (x + 3, x + w - 3) for o, y in ((20, z + h), (54, z + h + 1.5), (54, z + h + 6), (47, z + h + 11), (20, z + h + 11))]
            k.put(v, [((0, 1, 2, 3, 4), STONE, 0, None), ((9, 8, 7, 6, 5), STONE, 0, None)] + [((j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5), STONE, 0, None) for j in range(5)])
            for p, q in ((x + 3, l0), (l1, x + w - 3)):
                k.box(p, q, z - 0.4, z + h + 1, 20, 51, STONE)
            k.box(l0 - 0.5, l1 + 0.5, z - 0.4, z + h + 1, 20, 41, TRIM)
            if not k.near:
                x += w
                continue
            # The door: leaves of ribbed steel and concrete, a bar of paint low on it.
            n = 4 if w > 80 else 2
            for j in range(n):
                u0, u1 = lerp(l0, l1, j / n) + 0.4, lerp(l0, l1, (j + 1) / n) - 0.4
                o = 42.2 + 0.9 * (j % 2)
                bx(k, u0, u1, z, z + h + 0.5, 40.5, o, TRIM)
                t = max(3, round((u1 - u0) / 5))
                for i_ in range(t + 1):
                    u = lerp(u0 + 0.5, u1 - 0.5, i_ / t)
                    bx(k, u - 0.5, u + 0.5, z, z + h + 0.5, o - 0.2, o + 1.1, STONE if i_ in (0, t) else MACHINE)
                for f in (0.30, 0.66):
                    bx(k, u0, u1, z + h * f - 0.8, z + h * f + 0.8, o - 0.2, o + 1.3, STONE)
                bx(k, u0 + 1, u1 - 1, z + h * 0.07, z + h * 0.18, o - 0.2, o + 1.25, HULL)
            bx(k, l0 + 1, l1 - 1, z + h - 0.9, z + h - 0.1, 48, 49.4, LAMP)
            for p in (l0 - 0.9, l1 + 0.1):
                bx(k, p, p + 0.8, z + 2, z + h - 4, 50.8, 51.6, LAMP)
            # Over it: slots in the battered face, rooms thrown out of it, a gallery.
            y0, y1 = z + h + 11, CREST - 5
            if y1 - y0 > 3:
                n = round((w - 12) / 5)
                for j in range(n + 1):
                    u = lerp(x + 6, x + w - 6, j / n)
                    fin(k, u, 1.2, [(20, y0 - 1), (face(y0) + 3.6, y0 - 1), (face(y1) + 3.0, y1), (20, y1)])
                bx(k, x + 5, x + w - 5, y1 - 0.4, y1 + 1.4, 20, face(y1) + 4.0, STONE, STONE)
                bx(k, x + 6, x + w - 6, y1 - 0.9, y1 - 0.4, face(y1) + 2.6, face(y1) + 3.2, LAMP)
            x += w


TIERS = 5


def tier(i):
    """Of the terraces of the terminal: how far out, how high."""
    return 88 - 10.5 * i, 90 + 8.6 * (i + 1)


def terminal(k, r):
    """The middle leg: a long wall of cells in terraces, between two great ribs, split by the way that comes down from it."""
    s0, s1, mid = 34.0, 296.0, math.dist(B, C) / 2
    a, b = along(B, C, s0), along(B, C, s1)
    l = s1 - s0
    prof = [(20, 60), (tier(0)[0] + 1.5, 60)]
    mats = [TRIM]
    for i in range(TIERS):
        o, z = tier(i)
        prof += [(o, z), (tier(i + 1)[0] + 0.8 if i < TIERS - 1 else 20, z)]
        mats += [BANDS, STONE]
    if k.far:
        with loose(k):
            sweep(k, [a, b], [(20, 86), (90, 86), (tier(4)[0], tier(4)[1]), (20, tier(4)[1])], [TRIM, BANDS, STONE, TRIM], STONE, (0, 3))
    else:
        with k.heap("body"):
            sweep(k, [a, b], prof, mats + [TRIM])
    with loose(k), k.wall(a, b):
        for x in (0, l):
            fin(k, x, 13, [(20, 88), (96, 88), (96, 95), (36, CREST + 6), (32, CREST + 10), (12, CREST + 10), (12, CREST - 2)], STONE, 9)
        if k.far:
            return
        for i in range(TIERS):
            o, z = tier(i)
            y0 = z - 8.6
            # Uprights that lean, the lid over them, light under it; rooms thrown out here and there.
            n = round(l / k.by(6.4, 18, 1))
            for j in range(1, n):
                x = l * j / n
                if abs(x + s0 - mid) < 17:
                    continue
                g = (j * 7 + i * 3) % 11
                if k.near:
                    fin(k, x, 1.3 if j % 4 else 2.0, [(o - 1, y0 - 0.2), (o + 3.6, y0 - 0.2), (o + 2.2, z + 0.4), (o - 1, z + 0.4)])
                else:
                    fin(k, x, 2.4, [(o - 1, y0 - 0.2), (o + 3.6, y0 - 0.2), (o + 2.2, z + 0.4), (o - 1, z + 0.4)])
                if k.near and g in (2, 3, 7) and j < n - 1 and abs(x + 6 + s0 - mid) > 17:
                    bx(k, x + 0.4, x + l / n - 0.4, y0 + 2.4, y0 + 6.6, o - 0.5, o + 5.0 + (g == 3) * 1.6, STONE, MACHINE)
                    bx(k, x + 1.1, x + l / n - 1.1, y0 + 3.1, y0 + 5.9, o + 4.8 + (g == 3) * 1.6, o + 5.15 + (g == 3) * 1.6, BANDS)
            for x0, x1 in ((4, mid - s0 - 16), (mid - s0 + 16, l - 4)):
                bx(k, x0, x1, z - 0.5, z + 1.3, o - 1.4, o + 3.0, STONE)
                if k.near:
                    bx(k, x0, x1, z - 0.2, z + 0.5, o + 2.9, o + 3.25, LAMP)
                    bx(k, x0, x1, z - 1.5, z - 0.5, o - 0.6, o + 0.4, LAMP)
                    m = round((x1 - x0) / 13)
                    for j in range(m):
                        # On the terraces: benches of concrete, lights of glass.
                        x = lerp(x0, x1, (j + r.uniform(0.3, 0.7)) / m)
                        with k.upright():
                            bx(k, x - 3, x + 3, -o + 4.4, -o + 6.0, z - 0.2, z + 0.7, STONE)


def gates(k):
    """Where people come in: porches of concrete before the terraces, deep, lit from inside, steps down to the floor; ribs on what the
    folds of the dam leave bare."""
    if k.far:
        return
    mid = math.dist(B, C) / 2
    o, z = tier(0)[0], 94.0
    with loose(k), k.wall(B, C):
        for s, w, g in ((mid - 92, 30, 94), (mid - 42, 22, 94), (mid + 46, 22, 102), (mid + 94, 30, 102)):
            h, a = 11.0 if w > 25 else 8.5, o + 15
            v = [(x, y, q) for x in (s - w / 2 - 2, s + w / 2 + 2) for q, y in ((o - 2, g + h), (a, g + h + 1.6), (a, g + h + 4), (o - 2, g + h + 6.5))]
            k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(4)])
            n = 6 if w > 25 else 4
            for i in range(n):
                x = lerp(s - w / 2, s + w / 2, i / (n - 1))
                fin(k, x, 1.5, [(o - 2, g - 0.3), (a + 2.4, g - 0.3), (a - 0.6, g + h + 2), (o - 2, g + h + 2)], STONE, 1.1)
            bx(k, s - w / 2, s + w / 2, g, g + h, o - 2, o + 5.2, BANDS)
            if not k.near:
                continue
            bx(k, s - w / 2, s + w / 2, g + h - 0.6, g + h + 0.1, o + 5.0, o + 5.9, LAMP)
            bx(k, s - w / 2 - 1, s + w / 2 + 1, g + h + 2.4, g + h + 3.1, a - 0.1, a + 0.25, LAMP)
            for i in range(4):
                bx(k, s - w / 2 - 5 + i, s + w / 2 + 5 - i, g - 0.3, g + 0.35 * (i + 1), o, a + 9 - 1.4 * i, STONE)
            for i in range(3):
                bx(k, s - w / 2 + w * (i + 0.5) / 3 - 1.6, s - w / 2 + w * (i + 0.5) / 3 + 1.6, g + 1.2, g + 4.4, o + 5, o + 5.7, TRIM)
    for a, b, ss, z in ((A, B, (314, 322), 90), (B, C, (12, 21), 94), (B, C, (307,), 100), (C, D, (4, 12), 102)):
        with loose(k), k.wall(a, b):
            for s in ss:
                fin(k, s, 2.6, [(20, z - 6), (face(z) + 7, z - 6), (face(z) + 6, z + 8), (28, CREST + 1), (20, CREST + 1)], STONE, 1.8)
                if k.near:
                    k.bar((s + 3.4, z + 6, face(z + 6) + 0.1), (s + 3.4, 130, face(130) + 0.1), 0.6, 0.5, LAMP)


def crown(k, r):
    """On the crest: a road of concrete between low walls, heads of shafts, sheds of light; on the terraces behind, cells."""
    if k.far:
        return
    legs = ((A, B, 4, 262), (B, C, 10, 308), (C, D, 14, 362))
    for n, (a, b, s0, s1) in enumerate(legs):
        with loose(k):
            with k.wall(b, a):
                # (Behind, over the water: four terraces of cells.)
                l = math.dist(a, b)
                for o, y0, y1 in ((13, 127, CREST), (26, 117, 127), (39, 107, 117), (53, 84, 107)):
                    # (Longer round the outer fold, shorter in the inner one.)
                    e = 0.414 * o
                    q0, q1 = ((l - s1, l - s0), (2 - e, l - e - 4), (6, l + e - 3))[n]
                    m = round((q1 - q0) / (k.by(8.0, 24, 1) * (1.5 if y0 < 100 else 1)))
                    for i in range(m + 1):
                        x = lerp(q0, q1, i / m)
                        if n == 1 and o in (26, 39) and abs(x - l / 2) < 13:
                            continue
                        fin(k, x, 1.5 if y0 > 100 else 3.0, [(o - 3, y0 - 0.3), (o + (3.4 if y0 > 100 else 6), y0 - 0.3), (o + 0.8, y1 + 0.7), (o - 3, y1 + 0.7)])
                    if k.near:
                        bx(k, q0, q1, y1 - 0.6, y1 + 1.1, o - 3.0, o + 0.9, STONE)
                        bx(k, q0, q1, y1 - 0.2, y1 + 0.5, o + 0.8, o + 1.15, LAMP)
                        for i in range(m):
                            if r.random() < 0.22 and y0 > 100:
                                x = lerp(q0, q1, (i + 0.5) / m)
                                bx(k, x - 3, x + 3, y0 + 2.5, y0 + 8, o - 1.5, o + 4.2, STONE, MACHINE)
                                bx(k, x - 2.3, x + 2.3, y0 + 3.2, y0 + 7.3, o + 4.0, o + 4.35, BANDS)
            if not k.near:
                continue
            with k.wall(a, b), k.upright():
                # (x along, y = - out, z up.)
                for y in (-19.2, 9.6):
                    bx(k, s0, s1, y, y + 1.2, CREST - 0.3, CREST + 1.3, STONE)
                    bx(k, s0, s1, y + (2.0 if y < 0 else -3.2), y + (4.2 if y < 0 else -1.0), CREST - 0.2, CREST + 0.25, LAMP)
                x = s0 + 8
                while x < s1 - 16:
                    q = r.uniform(12, 30)
                    c = r.random()
                    if n == 1 and abs(x + q / 2 - 159) < 34:
                        x += 10
                        continue
                    if c < 0.4:
                        # A shed of light: leaning panes between blades.
                        for i in range(int(q / 5)):
                            u = x + 5 * i
                            v = [(u, -8, CREST - 0.2), (u + 4.4, -8, CREST - 0.2), (u + 4.4, 5, CREST - 0.2), (u, 5, CREST - 0.2), (u, -8, CREST + 3.6), (u, 5, CREST + 3.6)]
                            k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((1, 2, 5, 4), BANDS, 0, None), ((0, 4, 5, 3), STONE, 0, None), ((0, 1, 4), STONE, 0, None), ((2, 3, 5), STONE, 0, None)])
                            k.heaps[k.into][-1].f.pop(0)
                    elif c < 0.7:
                        battered(k, x, x + q * 0.7, -10, 4, CREST - 0.2, CREST + r.uniform(4, 8), 1.4, PIERS)
                        bx(k, x + 2, x + q * 0.7 - 2, -9.4, -8.6, CREST + 1.4, CREST + 2.0, LAMP)
                    else:
                        for i in range(int(q / 6)):
                            k.lathe([(2.6, CREST - 0.3), (2.0, CREST + 2.6), (1.4, CREST + 2.6), (0, CREST + 1.4)], 8, [STONE, STONE, TRIM], (x + 3 + 6 * i, -3 + 4 * (i % 2)), flags=(0,))
                    x += q + r.uniform(3, 9)


# ---- The way out ----

def ramp(k):
    """From the crest of the terminal one solid ramp goes down to the city: battered walls, blades against them, gates through its foot."""
    m = along(B, C, math.dist(B, C) / 2)
    l = 664.0
    e = along(B, C, math.dist(B, C) / 2, l)
    h = lambda s: lerp(CREST - 1.5, 104, min(max((s - 20) / (l - 60), 0), 1))
    with loose(k), k.wall(m, e):
        # (Seen from the south-west: x down the ramp, y up, z out to the right of it.)
        v = [(s, y, o) for s in (18, l - 40, l) for o, y in ((21, 60), (13.5, h(s)), (-13.5, h(s)), (-21, 60))]
        f = [((4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4), (STONE, TRIM, STONE, TRIM)[j], 0, None) for i in range(2) for j in range(3)]
        k.put(v, f + [((0, 1, 2, 3), STONE, 0, None), ((8, 11, 10, 9), STONE, 0, None)] + [((4 * i, 4 * i + 3, 4 * i + 7, 4 * i + 4), TRIM, 0, None) for i in range(2)])
        if k.far:
            return
        n = k.by(34, 12, 1)
        for i in range(n):
            s = lerp(100, l - 10, i / (n - 1))
            t = 1.9 if i % 4 else 4.0
            for g in (-1, 1):
                p = [(8, 61), (27, 61), (27, 64), (14.6, h(s) + 1.6), (8, h(s) + 1.6)]
                fin(k, s, t, p if g > 0 else [(-o, y) for o, y in p], STONE, t * 0.7)
        if not k.near:
            return
        for g in (-1, 1):
            for s0, s1 in ((22, 330), (332, l - 41)):
                k.put([(s, h(s) + y, g * o) for s in (s0, s1) for o, y in ((13.4, -0.6), (13.4, 1.4), (12.2, 1.4), (12.2, -0.6))],
                      [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(4)])
                k.put([(s, h(s) + y, g * o) for s in (s0, s1) for o, y in ((11.4, -0.1), (11.4, 0.25), (8.8, 0.25), (8.8, -0.1))],
                      [((0, 1, 2, 3), LAMP, 0, None), ((4, 7, 6, 5), LAMP, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), LAMP, 0, None) for j in range(4)])
        for i in range(24):
            # A line down its middle.
            s = lerp(30, l - 50, i / 23)
            k.put([(q, h(q) + y, o) for q in (s, s + 13) for o, y in ((0.7, -0.3), (0.7, 0.25), (-0.7, 0.25), (-0.7, -0.3))], [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(4)] + [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)])
        for g in (-1, 1):
            for i in range(9):
                s = 104 + 60 * i
                bx(k, s, s + 44, 60.6, 61.6, *sorted((g * 29.5, g * 31)), LAMP)
        for i in range(8):
            # Gates through it, from the floor of the trench.
            s = 128 + 69 * i
            for g in (-1, 1):
                for d, w, y, m_ in ((22.6, 15, 81, STONE), (22.9, 11, 78, TRIM)):
                    k.box(s - w / 2, s + w / 2, 60.5, y, *sorted((g * 8, g * d)), m_)
                bx(k, s - 5, s + 5, 77, 77.8, *sorted((g * 22.8, g * 23.6)), LAMP)


def abutment(k, s):
    """Where the ramp comes to the edge of the port: a bastion that takes it in, a gate of two blades over the road, a parapet to the
    city."""
    o = ccw([(463, -366), (463, -280), (438, -255), (395, -298)])
    with k.heap("body"):
        k.loft([(o, 61), (o, 104.7)] if not k.near else [(o, 61), (o, 104.0), (grown(o, -0.7), 104.7)], [STONE], STONE, TRIM, (0, 2))
    if k.far:
        return
    n = next(i for i in range(4) if {o[i], o[(i + 1) % 4]} == {(438, -255), (395, -298)})
    edged(k, o, 104.7, {i: None if i == n else 62 for i in range(4)}, s, 7.5)
    with loose(k), k.at(421, -281, 0, -PI / 4):
        # (x: down the road.)
        for g in (-1, 1):
            k.loft([(rect(6, 24, *sorted((g * 14, g * 21))), 104.4), (rect(10, 19, *sorted((g * 14.6, g * 18))), 124)], STONE, STONE, STONE)
            if k.near:
                bx(k, 9.4, 10.6, *sorted((g * 13.4, g * 14.6)), 106, 121, LAMP)
        k.box(11, 18, -16, 16, 115.5, 119, STONE)
        if k.near:
            bx(k, 10.6, 11.2, -13, 13, 115.0, 115.5, LAMP)
            for y in (-8.5, 8.5):
                bx(k, -4, 42, y - 0.7, y + 0.7, 104.5, 104.95, LAMP)
            for i in range(4):
                bx(k, -2 + 11 * i, 5 + 11 * i, -0.6, 0.6, 104.5, 104.95, TRIM)


def rails(k):
    """The other way, over the water: two rails of concrete on blades that stand in it."""
    m = along(B, C, math.dist(B, C) / 2)
    l = 424.0
    e = along(B, C, math.dist(B, C) / 2, -l)
    with loose(k), k.wall(m, e), k.upright():
        # (x out from the dam, z up.)
        z = 116.0
        for y in (-6, 6) if not k.far else (0,):
            k.box(10, l, y - (3.4 if not k.far else 9), y + (3.4 if not k.far else 9), z - 3.4, z, STONE, STONE)
            if k.near:
                for g in (-1, 1):
                    bx(k, 10, l, y + g * 1.2 - 0.25, y + g * 1.2 + 0.25, z - 0.1, z + 0.4, TRIM)
                    bx(k, 10, l, y + g * 3.0 - 0.35, y + g * 3.0 + 0.35, z - 0.1, z + 1.2, STONE)
                bx(k, 12, l - 2, y - 0.6, y + 0.6, z - 0.1, z + 0.2, LAMP)
        if k.far:
            return
        n = k.by(9, 9, 1)
        for i in range(n):
            x = lerp(74, l - 9, i / (n - 1))
            k.loft([(rect(x - 5.5, x + 5.5, -18, 18), 78), (rect(x - 2, x + 2, -11, 11), z - 3.2)], STONE, STONE, STONE)
            if k.near:
                bx(k, x - 1.2, x + 1.2, -11.6, 11.6, z - 3.4, z + 1.6, STONE)
                for g in (-1, 1):
                    bx(k, x - 0.5, x + 0.5, g * 10.8 - 0.4, g * 10.8 + 0.4, z + 1.5, z + 5.5, TRIM)
                    bx(k, x - 0.6, x + 0.6, g * 10.8 - 0.5, g * 10.8 + 0.5, z + 5.4, z + 6.3, LAMP)


# ---- The tower ----

# Of the blade, height by height (over its foot at 0, to its head at 1): its front edge, its back one, how thick it is, in shares of
# its own length and thickness at the foot.
BLADE = ((0.0, -0.56, 0.44, 1.0), (0.05, -0.50, 0.41, 0.94), (0.16, -0.355, 0.335, 0.80), (0.42, -0.200, 0.215, 0.60), (0.745, -0.110, 0.125, 0.43))


def cut_at(t):
    for a, b in zip(BLADE, BLADE[1:]):
        if t <= b[0]:
            break
    f = (t - a[0]) / (b[0] - a[0])
    return [lerp(p, q, f) for p, q in zip(a[1:], b[1:])]


def lens(u0, u1, t, nose0=True, nose1=True):
    """The plan of a blade: long, drawn to an edge before and behind."""
    e = min(0.55 * t, 0.3 * (u1 - u0))
    return [(u0 + (e if nose0 else 0), -t / 2), (u1 - (e if nose1 else 0), -t / 2), (u1, -t * 0.12), (u1, t * 0.12), (u1 - (e if nose1 else 0), t / 2), (u0 + (e if nose0 else 0), t / 2), (u0, t * 0.12), (u0, -t * 0.12)]


def keep(k, l, w, z0, z1, seed, root=0.0):
    """The control tower, along x, its foot at z0: a battered blade (l long, w thick at its foot), a slot right through it, cells in
    its flanks, blades up its edges; the watch, a band of light all round between the mass below and the one above; horns."""
    r = random.Random(seed)
    h = z1 - z0
    at = lambda t: z0 + h * t
    f = min(1.0, l / 130)

    def piece(t0, t1, f0=0.0, f1=1.0, steps=2, mat=STONE):
        ring_ = []
        for i in range(steps + 1):
            t = lerp(t0, t1, i / steps)
            a, b, c = cut_at(t)
            ring_.append((lens(lerp(a, b, f0) * l, lerp(a, b, f1) * l, c * w, f0 == 0, f1 == 1), at(t)))
        k.loft(ring_, mat, MACHINE, TRIM)
    slot = ((0.22, 0.70), (0.40, 0.56))
    with loose(k):
        if root:
            # (Its foot goes on down, under the water or the floor.)
            a, b, c = BLADE[0][1:]
            k.loft([(lens(a * l - 0.5, b * l + 0.5, c * w + 1), z0 - root), (lens(a * l, b * l, c * w), z0 + 0.1)], STONE, STONE, TRIM)
        if k.far:
            piece(0, 0.05, steps=1)
            piece(0.05, 0.745, steps=2)
        else:
            piece(0, 0.05, steps=1)
            piece(0.05, slot[0][0], steps=2)
            piece(slot[0][0], slot[0][1], 0, slot[1][0], k.by(3, 2, 1))
            piece(slot[0][0], slot[0][1], slot[1][1], 1, k.by(3, 2, 1))
            piece(slot[0][1], 0.745, steps=1)
        # The watch: a sill, panes that lean out, a lid, no wider than what carries it but by a step.
        a, b, c = cut_at(0.745)
        u0, u1, t = a * l, b * l, c * w
        y, d = at(0.745), h * 0.052
        o = lambda e: lens(u0 - e, u1 + e, t + 2 * e)
        g = 0.9 + 0.7 * f
        if k.far:
            k.loft([(o(0), y - 1), (o(g * 0.6), y + d)], BANDS, MACHINE, TRIM)
        else:
            k.loft([(o(-0.6), y - 1), (o(g * 0.8), y - 0.2), (o(g * 0.8), y + 0.9)], STONE, STONE, STONE)
            k.loft([(o(-1.5 * f), y + 0.8), (o(g * 0.55), y + d)], ENGINE, TRIM, TRIM)
            k.loft([(o(g * 0.9), y + d - 0.1), (o(g * 0.9), y + d + 1.2), (o(-0.8), y + d + 2.2)], STONE, MACHINE, STONE)
        y1 = y + d + 2.0
        # Over it the blade goes on, in two horns that part, the one before by far the taller.
        for a0, a1, b0, b1, top, th in ((0.0, 0.46, 0.13, 0.27, 0.975, 0.92), (0.60, 1.0, 0.66, 0.78, 0.885, 0.80)):
            q = lens(lerp(u0, u1, a0) + 0.6, lerp(u0, u1, a1) - 0.6, t * th)
            p = lens(lerp(u0, u1, b0), lerp(u0, u1, b1), t * th * 0.36)
            k.loft([(q, y1 - 0.4), (p, at(top))], STONE, STONE, STONE)
            if k.near:
                e = middle(p)
                bx(k, e[0] - 0.9, e[0] + 0.9, -0.9, 0.9, at(top) - 0.1, at(top) + 0.9, LAMP)
                for g_ in (-1, 1):
                    # A slit of light up each.
                    c = lambda v: (lerp(middle(q)[0], e[0], v), g_ * (lerp(t * th / 2, t * th * 0.18, v) + 0.1), lerp(y1, at(top), v))
                    k.bar(c(0.12), c(0.8), 0.5, 0.5, LAMP if top > 0.9 else TRIM)
        if k.far:
            return
        e = lerp(u0, u1, 0.44)
        k.loft([(square(e, 0, 1.0), y1 - 0.4), (square(e, 0, 0.3), z1)], TRIM, TRIM, TRIM)
        # The slot: rooms across it, a shaft of light at its heart.
        for i, q in enumerate((0.225, 0.30, 0.365, 0.47, 0.50, 0.61, 0.655)):
            a, b, c = cut_at(q)
            m = 2.0 if i % 3 else 6.4
            k.box(lerp(a, b, 0.39) * l, lerp(a, b, 0.57) * l, -c * w * 0.36, c * w * 0.36, at(q), at(q) + m, STONE if i % 3 else BANDS, STONE)
        q0, q1 = [(lerp(*cut_at(q)[:2], 0.48) * l, at(q)) for q in slot[0]]
        k.bar((q0[0], 0, q0[1] - 0.5), (q1[0], 0, q1[1] + 0.5), 1.1 * f + 0.4, 1.1 * f + 0.4, LAMP)
        # Down its front, as down every rib of the port, a line of light; another behind, shorter.
        for e, t0, t1 in ((-1, 0.012, 0.735), (1, 0.18, 0.735)):
            ts = [t0] + [q[0] for q in BLADE if t0 < q[0] < t1] + [t1]
            p = [((cut_at(q)[0] * l - 0.12) if e < 0 else (cut_at(q)[1] * l + 0.12), 0, at(q)) for q in ts]
            for q, v in zip(p, p[1:]):
                k.bar(q, v, 0.7 + 0.9 * f, 0.5, LAMP)
        fine = 2 if f < 0.8 and k.near else 1
        if k.near:
            # The frame of the panes.
            lo, hi = o(-1.5 * f), o(g * 0.55)
            for i in range(8):
                p, q, s, v = lo[i], lo[(i + 1) % 8], hi[i], hi[(i + 1) % 8]
                m = max(1, round(math.dist(s, v) / (2.0 + 1.0 * f)))
                for j in range(m):
                    c = j / m
                    k.bar((lerp(p[0], q[0], c), lerp(p[1], q[1], c), y + 0.8), (lerp(s[0], v[0], c), lerp(s[1], v[1], c), y + d), 0.35 if j else 0.7, 0.55, TRIM)
                # A rail round its sill.
                with k.wall(o(g * 0.75)[i], o(g * 0.75)[(i + 1) % 8]):
                    bx(k, 0, math.dist(s, v), y + 1.9, y + 2.05, -0.2, -0.05, TRIM)
        # Its flanks: ribs that go up with it, fields of cells between them, slits, rooms thrown out.
        for g_ in (-1, 1):
            def on(t_, x, out=0.0):
                # (Toward its edges the blade is thinner: as lens has it.)
                a, b, c = cut_at(t_)
                e = min(0.55 * c * w, 0.3 * (b - a) * l)
                half = c * w * lerp(0.12, 0.5, min(1.0, min(x, 1 - x) * (b - a) * l / e))
                return (lerp(a, b, x) * l, g_ * (half + out), at(t_))

            def leaf(t0, t1, x0, x1, out, mat, sink=0.6):
                # (In pieces where the blade bends, or it would stand off it or sink in it.)
                for q in BLADE[1:-1]:
                    if t0 + 0.004 < q[0] < t1 - 0.004:
                        leaf(t0, q[0], x0, x1, out, mat, sink)
                        return leaf(q[0], t1, x0, x1, out, mat, sink)
                a, b, c = cut_at((t0 + t1) / 2)
                e = min(0.55 * c * w / (b - a) / l, 0.3)
                for q in (e, 1 - e):
                    if x0 + 0.025 < q < x1 - 0.025:
                        leaf(t0, t1, x0, q, out, mat, sink)
                        return leaf(t0, t1, q, x1, out, mat, sink)
                p = [on(t_, x, q) for q in (-sink, out) for t_, x in ((t0, x0), (t0, x1), (t1, x1), (t1, x0))]
                k.put(p, [((0, 1, 2, 3), mat, 0, None), ((4, 7, 6, 5), mat, 0, None)] + [((i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4), mat, 0, None) for i in range(4)])
                k.heaps[k.into][-1].f.pop(0)
            u = 0.9 + 1.1 * f
            for x in (0.20, 0.385, 0.575, 0.80):
                for t0, t2 in ((0.0, 0.05), (0.05, 0.16), (0.16, 0.42), (0.42, 0.735)):
                    c = 0.011 + 0.006 * (1 - t0)
                    leaf(t0, t2, x - c, x + c, u * (1.5 - 0.8 * t0), STONE)
            for x0, x1, t0, t1, n in ((0.225, 0.36, 0.17, 0.40, 9), (0.60, 0.775, 0.07, 0.30, 9), (0.60, 0.775, 0.46, 0.66, 8), (0.225, 0.36, 0.52, 0.72, 8), (0.42, 0.54, 0.03, 0.19, 7)):
                leaf(t0, t1, x0, x1, 0.12, BANDS, 0.3)
                for t_ in (t0, t1):
                    leaf(t_ - 0.004, t_ + 0.004, x0 - 0.008, x1 + 0.008, u * 1.1, STONE)
                if not k.near:
                    continue
                n, m = round(n * (1.5 if fine > 1 else 1)), 4 + 2 * (fine - 1)
                for i in range(1, n):
                    q = lerp(t0, t1, i / n)
                    leaf(q - 0.0022, q + 0.0022, x0 - 0.006, x1 + 0.006, u * 0.8, STONE)
                for i in range(1, m):
                    x = lerp(x0, x1, i / m)
                    leaf(t0, t1, x - 0.004, x + 0.004, u * 0.6, STONE)
                for i in range(n):
                    if r.random() < 0.34 * fine:
                        q, x = lerp(t0, t1, i / n), lerp(x0, x1, r.randrange(m) / m)
                        out = u * r.uniform(1.0, 1.7)
                        leaf(q + 0.003, q + (t1 - t0) / n - 0.003, x + 0.003, x + (x1 - x0) / m - 0.003, out, STONE)
                        leaf(q + 0.0055, q + (t1 - t0) / n - 0.0055, x + 0.006, x + (x1 - x0) / m - 0.006, out + 0.06, BANDS, 0.0)
            for x, t0, t1 in ((0.09, 0.10, 0.34), (0.90, 0.12, 0.30), (0.10, 0.44, 0.70), (0.905, 0.44, 0.70), (0.29, 0.03, 0.14), (0.68, 0.335, 0.43))[:6 if k.near else 4]:
                leaf(t0, t1, x - 0.012, x + 0.012, 0.14, TRIM, 0.3)
                leaf(t0 + 0.004, t1 - 0.004, x - 0.007, x + 0.007, 0.34, LAMP, 0.2)
            for t0, t1, x, out, mat in ((0.700, 0.730, 0.0, 0.35, HULL), (0.428, 0.440, 0.05, u * 1.1, STONE), (0.155, 0.165, 0.05, u * 1.4, STONE)):
                leaf(t0, t1, x, 1 - x, out, mat)
            if fine > 1:
                # Lifts of the pour: a joint every so often; anchors in rows.
                for i in range(15):
                    q = lerp(0.02, 0.69, i / 14)
                    for x0, x1 in ((0.03, 0.185), (0.81, 0.97)):
                        leaf(q - 0.0011, q + 0.0011, x0, x1, 0.16, TRIM, 0.1)
                        for j in range(3):
                            x = lerp(x0, x1, (j + 0.5) / 3)
                            leaf(q + 0.014, q + 0.017, x - 0.006, x + 0.006, 0.42, STONE, 0.1)
        if not k.near:
            return
        # On the lid: ears, a bar that turns, thin masts.
        for x, y_, q, a in ((0.40, -0.3, 1.5, 2.6), (0.47, 0.34, 1.2, 0.8)):
            ear(k, lerp(u0, u1, x), y_ * t, y1, q * (0.7 + 0.6 * f), a)
        for x, y_, q in ((0.38, 0.36, 9), (0.50, -0.36, 13), (0.95, 0.0, 7), (0.05, 0.0, 6)):
            k.loft([(square(lerp(u0, u1, x), y_ * t, 0.45), y1 - 0.4), (square(lerp(u0, u1, x), y_ * t, 0.12), y1 + q)], TRIM, TRIM, TRIM)


def ear(k, x, y, z, r, turn):
    """A dish."""
    with k.at(x, y, z, turn):
        k.loft([(square(0, 0, r * 0.5), -0.4), (square(0, 0, r * 0.3), r)], STONE, STONE, STONE)
        n = 10
        a, b = ring(0, 0, r, n), (0.0, 0.0)
        c, s = math.cos(0.9), math.sin(0.9)
        p = [(q[0] * c + 0.42 * r * s, q[1], r * 1.3 - q[0] * s + 0.42 * r * c) for q in a] + [(0, 0, r * 1.05), (0.12 * r * s, 0, r * 1.3 + 0.1 * r * c)]
        k.put(p, [((i, (i + 1) % n, n), STONE, 0, None) for i in range(n)] + [(((i + 1) % n, i, n + 1), PLATES, 0, None) for i in range(n)])


# ---- The sides ----

def off(y):
    """How far the wall of the port stands out of the line of its top, at a height."""
    return lerp(8, 0, y / 62) if y > 0 else lerp(8, 13, -y / 105)


def flank(k, a, b, seed, plan, tops):
    """A side of the port: great ribs, and between them, bay by bay, what the plan says: a hangar (h), a wall of cells (c), a row of
    blades (b), a blind wall with rooms thrown out of it (r). plan: (kind, width) from left to right; tops: height of the floor over
    each stretch, or one for all."""
    if k.far:
        return
    r, l = random.Random(seed), math.dist(a, b)
    total = sum(w for _, w in plan)
    with loose(k), k.wall(a, b):
        x = 0.0
        for i, (c, w) in enumerate(plan):
            w *= l / total
            z = tops(x + w / 2) if callable(tops) else tops
            # The rib between two bays.
            if i:
                p = [(-1, -104.5), (17, -104.5), (17, -6), (12.5, 40), (3.0, z - 1), (1.0, z + 2.6), (-3, z + 2.6), (-3, z - 9)]
                fin(k, x, 7, p if k.near else p[:4] + p[5:], STONE, 5)
                if k.near:
                    fin(k, x, 10.5, [(-1, -104.5), (15.4, -104.5), (15.4, -30), (13, -22), (-1, -22)], PIERS, 9.5)
            x0, x1, m = x + (4 if i else 1), x + w - (4 if i < len(plan) - 1 else 1), x + w / 2
            bay(k, c, x0, x1, m, z, r)
            x += w
        # Ledges all along, and mains that go from bay to bay.
        for y, h, e in ((0, 3.4, 15.6), (-34, 4.4, 16.0), (-72, 4.4, 16.6)):
            k.box(0.5, l - 0.5, y - h, y, -0.4, e, STONE, STONE)
            if k.near:
                bx(k, 1, l - 1, y - h - 0.6, y - h, e - 2.2, e - 1.4, LAMP)
                bx(k, 1, l - 1, y, y + 1.2, e - 0.5, e - 0.2, STONE)
        if k.near:
            for y, t in ((-9, 1.3), (-12.4, 0.9), (-47, 1.6), (-51, 1.0), (-84, 1.6)):
                k.pipe([(3, y, 13.6), (l - 3, y, 13.6)], t, 6, r.choice((TRIM, PLATES, MACHINE)))


def bay(k, c, x0, x1, m, z, r):
    w = x1 - x0
    # Under the deck of the city all are walls of cells.
    if k.near:
        for y0, y1 in ((-101, -77), (-71, -39), (-33, -4)):
            n = max(1, round(w / 15))
            for i in range(n):
                u = lerp(x0, x1, (i + 0.5) / n)
                if r.random() < 0.28:
                    e = r.uniform(12, 15.5)
                    h = r.uniform(5, 9)
                    y = r.uniform(y0, y1 - h)
                    bx(k, u - w / n * 0.42, u + w / n * 0.42, y, y + h, 6, e, r.choice((STONE, BANDS, PIERS, BANDS, MACHINE)), MACHINE)
                if y0 == -101:
                    bx(k, u - w / n / 2 - 0.6, u - w / n / 2 + 0.6, -101, -4, 6, 13.5, STONE)
    if c == "h":
        # A hangar in the thick of the wall.
        h, y = min(40, w * 0.5), 10.0
        d = w - 12
        for p, q in ((x0 - 1, m - d / 2), (m + d / 2, x1 + 1)):
            bx(k, p, q, 0, y + h + 1, -0.4, 13, STONE)
        v = [(p, y_, o) for p in (x0 - 1, x1 + 1) for o, y_ in ((-1, y + h), (15, y + h + 1.6), (15, y + h + 5), (3.0, y + h + 13), (-1, y + h + 13))]
        k.put(v, [((0, 1, 2, 3, 4), STONE, 0, None), ((9, 8, 7, 6, 5), STONE, 0, None)] + [((j, j + 5, (j + 1) % 5 + 5, (j + 1) % 5), STONE, 0, None) for j in range(5)])
        bx(k, m - d / 2 - 0.5, m + d / 2 + 0.5, y - 2, y + h + 1, -0.4, 6.2 + off(y), TRIM)
        k.box(m - d / 2 - 1, m + d / 2 + 1, y - 7, y, -0.4, 17, STONE, STONE)
        if not k.near:
            return
        o = 6.2 + off(y)
        n = 4 if w > 70 else 2
        for j in range(n):
            u0, u1 = lerp(m - d / 2, m + d / 2, j / n) + 0.3, lerp(m - d / 2, m + d / 2, (j + 1) / n) - 0.3
            t = max(2, round((u1 - u0) / 7.5))
            for i in range(t + 1):
                u = lerp(u0 + 0.5, u1 - 0.5, i / t)
                bx(k, u - 0.5, u + 0.5, y, y + h, o - 0.2, o + 1.2, STONE if i in (0, t) else MACHINE)
            for f in (0.33, 0.68):
                bx(k, u0, u1, y + h * f - 0.8, y + h * f + 0.8, o - 0.2, o + 1.4, STONE)
            bx(k, u0 + 1, u1 - 1, y + h * 0.06, y + h * 0.17, o - 0.2, o + 1.5, HULL)
        bx(k, m - d / 2, m + d / 2, y + h - 0.9, y + h - 0.1, 10.5, 11.7, LAMP)
        for g in (-1, 1):
            bx(k, m + g * (d / 2 + 1.5) - 0.4, m + g * (d / 2 + 1.5) + 0.4, y + 2, y + h - 4, 12.8, 13.5, LAMP)
        bx(k, m - d / 2, m + d / 2, y - 1.8, y - 0.4, 16.8, 17.3, HULL)
        for i in range(3):
            fin(k, lerp(m - d * 0.36, m + d * 0.36, i / 2), 2.4, [(6, y - 22), (9, y - 22), (16.6, y - 7), (6, y - 7)])
        return
    if c == "b":
        # Blades side by side, close.
        n = max(2, round(w / k.by(7.6, 16, 1)))
        for i in range(n):
            u = lerp(x0 + 1.5, x1 - 1.5, i / (n - 1))
            fin(k, u, 1.8, [(-1, 2), (14.4, 2), (14.4, 7), (1.6, z - 8), (-1, z - 8)], STONE, 1.3)
        if k.near:
            for y in (18, 34, 50):
                bx(k, x0, x1, y, y + 1.2, -0.4, lerp(10, 3, y / 62), STONE, STONE)
                bx(k, x0, x1, y - 0.5, y, off(y) + 0.4, off(y) + 1.0, LAMP)
        return
    top = z - 12
    if c == "c":
        # Cells, storey over storey, each a step behind the one below.
        n = max(1, round((top - 4) / 10.5))
        for j in range(n):
            y0, y1 = lerp(3, top, j / n), lerp(3, top, (j + 1) / n)
            o = off(min(y0, 62)) + lerp(5.0, 2.4, j / n)
            bx(k, x0, x1, y1 - 1.8, y1, -0.4, o + 1.0, STONE, STONE)
            if not k.near:
                continue
            bx(k, x0, x1, y1 - 2.3, y1 - 1.8, o - 0.6, o, LAMP) if j % 2 else None
            t = max(2, round(w / 8.2))
            for i in range(t + 1):
                u = lerp(x0 + 0.6, x1 - 0.6, i / t)
                if j == 0:
                    fin(k, u, 1.3, [(-0.4, 2), (off(2) + 5.0, 2), (off(min(top, 62)) + 2.4, top - 1), (-0.4, top - 1)], STONE)
                if i < t and r.random() < 0.24:
                    bx(k, u + 1, u + w / t - 1, y0 + 1.6, y1 - 2.8, -0.4, o + r.uniform(1, 3), STONE, MACHINE)
        return
    # A blind wall, joints and slits; rooms thrown out, one great one.
    battered_ = [(-1, 2), (off(2) + 4.0, 2), (3.2, top), (-1, top)]
    fin(k, m, w - 2, battered_, PIERS if r.random() < 0.5 else STONE, w - 2)
    if not k.near:
        return
    for i in range(1, 4):
        y = lerp(2, top, i / 4)
        o = lerp(off(2) + 4, 3.2, i / 4)
        bx(k, x0 + 1, x1 - 1, y - 0.6, y + 0.6, 0, o + 0.8, STONE)
    for _ in range(max(2, round(w / 11))):
        u, q = r.uniform(x0 + 6, x1 - 6), r.uniform(4, 8)
        y = r.choice((8, 20, 32, 44))
        o = lerp(off(2) + 4, 3.2, y / top)
        bx(k, u - q / 2, u + q / 2, y, y + 6, 0, o + r.uniform(2.6, 5), STONE, MACHINE)
    for i in range(3):
        u = r.uniform(x0 + 3, x1 - 3)
        y0 = r.uniform(6, 24)
        for j in range(4):
            y = y0 + 6 * j
            bx(k, u - 0.4, u + 0.4, y, y + 5, 0, lerp(off(2) + 4, 3.2, (y + 1) / top) + 0.4, LAMP if j % 2 else TRIM)


def endwall(k, a, b, xc, way, z0):
    """Where the dam comes out in the side of the port: its section, seen from the city: ribs that follow it, rows of windows between
    them, a great gate. xc: where its middle is along the side; way: on which hand its battered face is."""
    if k.far:
        return
    steps = ((-53, 60), (-50, 107), (-39, 107), (-37, 117), (-26, 117), (-24, 127), (-13, 127), (-11, CREST), (19, CREST), (43, 90), (46, 60))

    def top(o):
        for (p, y), (q, v) in zip(steps, steps[1:]):
            if p <= o <= q:
                return min(y, v) if q - p < 4 else lerp(y, v, (o - p) / (q - p))
        return z0
    with loose(k), k.wall(a, b):
        os_ = (-44, -31, -18.5, -5, 7, 19, 29) if k.near else (-44, -18.5, 7, 29)
        for i, o in enumerate(os_):
            h = top(o) + (3.0 if i == 4 or not k.near and i == 2 else -1.5)
            fin(k, xc + way * o, 3.4 if i != 4 else 6, [(-3, z0), (6.0 if i != 4 else 9, z0), (2.4, h - 2), (1.4, h), (-3, h)], STONE, 2.4 if i != 4 else 4.4)
        if not k.near:
            return
        for o0, o1 in zip(os_, os_[1:]):
            h = min(top(o0 + 2), top(o1 - 2)) - 5
            x0, x1 = sorted((xc + way * (o0 + 1.6), xc + way * (o1 - 1.6)))
            y = z0 + 3
            while y + 5 < h:
                bx(k, x0, x1, y, y + 4.4, -1, 1.2, BANDS, STONE)
                bx(k, x0, x1, y + 4.4, y + 6.2, -1, 2.6, STONE)
                if int(y) % 2:
                    bx(k, x0, x1, y + 3.9, y + 4.4, 1.6, 2.3, LAMP)
                y += 7.6


def intake(k, x, y):
    """In the moat a tower that drinks: battered, ribbed, slots at the water, a crown of light; a mole of blades beside it."""
    z = MOATED
    if k.far:
        return
    with loose(k):
        a, b = octo(x, y, 34, 34, 8), octo(x, y, 25, 25, 6)
        k.loft([(a, z - 2), (b, z + 27)], STONE, TRIM, TRIM)
        if k.near:
            o = octo(x, y, 25.6, 25.6, 6)
            rim(k, o, grown(o, -1.6), z + 26.5, z + 28.6, STONE)
            for i in range(8):
                p, q = a[i], a[(i + 1) % 8]
                with k.wall(p, q):
                    l = math.dist(p, q)
                    for u in ((0.12, 0.37, 0.63, 0.88) if l > 14 else (0.5,)):
                        fin(k, l * u, 2.0, [(-6, z - 1.5), (2.6, z - 1.5), (2.2, z + 6), (-2.6, z + 29.4), (-6, z + 29.4)], STONE, 1.3)
                    if l > 14:
                        bx(k, l * 0.16, l * 0.84, z + 0.6, z + 5.6, -3, 0.4, TRIM)
                        bx(k, l * 0.16, l * 0.84, z + 5.6, z + 6.1, -3, 0.8, LAMP)
            battered(k, x - 6, x + 6, y - 6, y + 4, z + 26.8, z + 33, 1.4)
        for i in range(k.by(13, 6, 0)):
            u = x + 40 + i * 13 * (1 if k.near else 2.2)
            k.loft([(rect(u - 1.3, u + 1.3, y - 9, y + 9), z - 2), (rect(u - 0.7, u + 0.7, y - 2.5, y + 4.5), z + 9.5)], STONE, STONE, TRIM)
            if k.near:
                bx(k, u - 0.8, u + 0.8, y + 0.2, y + 1.8, z + 9.4, z + 9.8, LAMP)


def studs(k, a, b, z, every=12.0):
    """A line of small lights set on the floor."""
    if not k.near:
        return
    n = max(1, round(math.dist(a, b) / every))
    with loose(k):
        for i in range(n + 1):
            spark(k, lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), z - 0.1, 1.5, 0.7)


def tanks(k, x0, x1, y0, y1, z, s):
    """Fuel on the low quay: vessels of concrete, hooped, wider at their foot, in a basin of low walls, mains between them."""
    if k.far:
        return
    r = random.Random(s)
    with loose(k):
        o = octo((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, 12)
        rim(k, o, grown(o, -1.6), z - 0.3, z + 2.6, STONE)
        w = x1 - x0
        for x, y, q, h in ((0.36, 0.80, 0.27, 17), (0.80, 0.62, 0.14, 24), (0.27, 0.44, 0.19, 21), (0.70, 0.33, 0.22, 14), (0.24, 0.15, 0.15, 24), (0.62, 0.09, 0.09, 11), (0.84, 0.90, 0.10, 12)):
            x, y, q = lerp(x0, x1, x), lerp(y0, y1, y), q * w
            n = k.by(16, 7, 4)
            k.lathe([(q * 1.10, z - 0.3), (q, z + h), (q * 0.94, z + h + 0.6), (q * 0.30, z + h + 0.18 * q), (0, z + h + 0.18 * q)], n, [PIERS, STONE, STONE, TRIM], (x, y), flags=(1, 0, 0, 0))
            if not k.near:
                continue
            for i in range(8):
                a = PI * (2 * i + s % 2) / 8
                with k.at(x, y, 0, a):
                    v = [(p, g, e) for g in (-0.6, 0.6) for p, e in ((q * 0.9, z - 0.2), (q * 1.10 + 2.0, z - 0.2), (q + 0.8, z + h + 0.8), (q * 0.9, z + h + 0.8))]
                    k.put(v, [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(3)])
            k.hoop([(q * 1.02, z + h * 0.62), (q * 1.02 + 1.5, z + h * 0.62), (q * 1.02 + 1.5, z + h * 0.70), (q * 1.02, z + h * 0.70)], n, HULL if q > 0.18 * w else TRIM, (x, y))
            k.pipe([(x, y, z + 1.6), (x + q + 5, y, z + 1.6), (x + q + 5, y + r.choice((-1, 1)) * 14, z + 1.6)], 0.8, 6, TRIM)
        if k.near:
            for i in range(4):
                x = x0 + w * 0.5 + 2.3 * i
                k.pipe([(x, y0 + 4, z + 1.2 + 0.7 * (i % 2)), (x, y1 - 4, z + 1.2 + 0.7 * (i % 2))], 0.7, 6, (TRIM, MACHINE, STONE, TRIM)[i])


def span(k, a, b, za, zb, w=9.0):
    """From one slab to another: a bridge of concrete, thick, between its two walls; steps on it if it climbs."""
    if k.far:
        return
    l = math.dist(a, b)
    with loose(k), k.wall(a, b):
        # (x along it, y up, z across.)
        v = [(x, y, o) for x, h in ((0, za), (l, zb)) for o, y in ((w / 2, h - 2.6), (w / 2 + 1.0, h + 1.5), (w / 2, h + 1.5), (w / 2, h + 0.12), (-w / 2, h + 0.12), (-w / 2, h + 1.5), (-w / 2 - 1.0, h + 1.5), (-w / 2, h - 2.6))]
        k.put(v, [(tuple(range(8)), STONE, 0, None), (tuple(reversed(range(8, 16))), STONE, 0, None)] + [((j, j + 8, (j + 1) % 8 + 8, (j + 1) % 8), STONE, 0, None) for j in range(8)])
        if k.near:
            if abs(za - zb) > 2:
                n = max(3, round(abs(za - zb) / 0.9))
                for i in range(n):
                    x, h = l * (i + 0.5) / n, lerp(za, zb, (i + 0.5) / n)
                    bx(k, x - l / n / 2, x + l / n / 2, h - 0.6, h + 0.55, -w * 0.3, w * 0.3, STONE)
            for g in (-1, 1):
                k.bar((1, za - 0.4, g * (w / 2 + 0.85)), (l - 1, zb - 0.4, g * (w / 2 + 0.85)), 0.5, 0.6, LAMP)


# ---- The whole ----

def slabs():
    """The floors: outline, height, matter."""
    return dict(
        a=([(-463, 20), (-463, -205), (-433, -235), (-141, -235), (-141, 20)], 90, STONE),
        b=([(-117, 40), (-117, -212), (-94, -235), (292, -235), (310, -218), (0, 92)], 94, PIERS),
        c=([(463, 250), (100, 250), (40, 148), (443, -255), (463, -235)], 102, STONE),
        d=([(-328, -259), (330, -259), (463, -392), (463, -433), (433, -463), (-298, -463), (-328, -433)], 80, TRIM),
        e=([(-463, -259), (-352, -259), (-352, -463), (-433, -463), (-463, -433)], 69, STONE),
        f=([(-463, 206), (-196, 206), (39, 441), (39, 463), (-433, 463), (-463, 433)], 97, TRIM),
        g=([(112, 318), (463, 318), (463, 433), (433, 463), (112, 463)], 88, STONE),
    )


MOAT = [(-463, 90), (-152, 90), (70, 312), (112, 312), (112, 441), (39, 441), (-196, 206), (-463, 206)]
MOATED = 83.0

# (slab, x, y, width, depth, leaves, along, great, the side of its threshold)
DOORS = (("a", -362, -128, 160, 120, 6, True, True, (0, -1)), ("a", -212, -140, 75, 100, 4, False, False, (0, -1)),
         ("b", -58, -145, 75, 100, 4, False, False, (0, -1)), ("b", 42, -145, 75, 100, 4, False, False, (0, -1)), ("b", 132, -124, 60, 45, 2, True, False, (0, 1)), ("b", 132, -196, 60, 45, 2, True, False, (1, 0)),
         ("c", 384, 70, 120, 160, 6, False, True, (0, -1)), ("c", 236, 120, 100, 75, 4, True, False, (0, -1)), ("c", 252, 30, 60, 45, 2, True, False, (0, -1)), ("c", 398, -118, 75, 100, 4, False, False, (0, 1)),
         ("d", 52, -362, 160, 120, 6, True, True, (-1, 0)), ("d", -120, -318, 100, 75, 4, True, False, (-1, 0)), ("d", -120, -412, 100, 75, 4, True, False, (-1, 0)), ("d", -256, -320, 60, 45, 2, True, False, (0, -1)),
         ("f", -388, 282, 100, 75, 4, True, False, (1, 0)), ("f", -388, 392, 100, 75, 4, True, False, (1, 0)), ("f", -96, 402, 60, 45, 2, True, False, (-1, 0)),
         ("g", 236, 396, 100, 75, 4, True, False, (-1, 0)), ("g", 372, 396, 100, 75, 4, True, False, (-1, 0)))


def paint(k, t):
    """What is drawn on the floors: aprons in broken lines, long fields of paint that go with the ramp and the dam, lines of light."""
    p = {n: [] for n in t}
    if k.near:
        for n, (o, z, top) in t.items():
            u0, u1, v0, v1 = min(q[0] for q in o) - 7, max(q[0] for q in o) + 7, min(q[1] for q in o) - 7, max(q[1] for q in o) + 7
            dark = TRIM if top == STONE else STONE
            p[n] += [(rect(u, u + 0.7, v0, v1), dark) for u in [u0 + 36 + 48 * i for i in range(int((u1 - u0) / 48))]]
            if n == "d":
                # (Steel is laid in smaller plates.)
                p[n] += [(rect(u, u + 0.35, v0, v1), dark) for u in [u0 + 12 + 24 * i for i in range(int((u1 - u0) / 24))]]
            p[n] += [(rect(u0, u1, v, v + 0.7), dark) for v in [v0 + 31 + 48 * i for i in range(int((v1 - v0) / 48))]]
    # The long fields: before the dam; along the ramp, on both its sides; at the back of the port.
    p["a"] += [([(-470, -24), (-141, -24), (-141, -46), (-470, -46)], HULL), (rect(-470, -141, -52, -49.5), TRIM)]
    p["c"] += [([(68, 126), (443, -249), (463, -235), (463, -223), (91, 149)], HULL), ([(97, 155), (463, -211), (463, -205), (100, 158)], TRIM)]
    p["b"] += [([(14, 72), (301, -215), (277, -215), (2, 60)], STONE), ([(-4, 54), (265, -215), (260, -215), (-7, 51.5)], HULL)]
    p["d"] += [(rect(-212, -198, -470, -250), STONE), (rect(168, 182, -470, -290), STONE), ([(-335, -384), (-212, -384), (-212, -372), (-335, -372)], STONE)]
    p["d"] += [([(330, -259), (463, -392), (463, -424), (298, -259)], STONE), ([(290, -259), (463, -432), (463, -440), (282, -259)], HULL)]
    p["f"] += [([(-300, 200), (-206, 200), (-110, 296), (-262, 448), (-300, 448)], STONE), ([(-290, 214), (-212, 214), (-130, 296), (-268, 434), (-290, 434)], TRIM)]
    p["g"] += [(rect(112, 463, 332, 342), HULL)]
    # An apron to each group of doors.
    p["a"] += bordered([(-452, -58), (-270, -58), (-270, -200), (-290, -220), (-426, -220), (-452, -194)], TRIM, HULL, 3.0)
    p["a"] += bordered([(-260, -76), (-164, -76), (-164, -222), (-248, -222), (-260, -210)], PIERS, TRIM, 2.4)
    p["b"] += [([(-110, -70), (96, -70), (96, 0), (30, 66), (0, 80), (-110, -40)], STONE), ([(-104, -66), (90, -66), (90, -2), (26, 60), (0, 74), (-104, -42)], MACHINE)]
    p["b"] += bordered([(-106, -80), (90, -80), (90, -224), (-90, -224), (-106, -208)], TRIM, HULL, 3.0)
    p["c"] += bordered([(310, 164), (452, 164), (452, -30), (326, -30), (310, -14)], TRIM, HULL, 3.0)
    p["c"] += bordered([(176, 174), (298, 174), (298, 0), (246, 0), (176, 70)], PIERS, TRIM, 2.4)
    p["c"] += bordered([(352, -58), (446, -58), (446, -176), (384, -176), (352, -144)], PIERS, TRIM, 2.4)
    p["d"] += bordered([(-46, -276), (150, -276), (150, -430), (128, -452), (-24, -452), (-46, -430)], STONE, HULL, 3.0)
    p["d"] += bordered([(-184, -268), (-60, -268), (-60, -456), (-184, -456)], PIERS, STONE, 2.4)
    p["f"] += bordered([(-452, 226), (-324, 226), (-324, 446), (-430, 446), (-452, 424)], STONE, HULL, 3.0)
    p["g"] += bordered([(124, 350), (452, 350), (452, 428), (430, 450), (124, 450)], TRIM, HULL, 3.0)
    if k.near:
        p["b"] += [(q, TRIM) for q in dashes((20, 48), (276, -208), 3.0, 14, 10)]
        p["c"] += [(q, STONE) for q in dashes((96, 122), (440, -222), 3.0, 14, 10)] + [(chevron(399, -190 - 14 * i, 40, 7, PI / 2), HULL) for i in range(2)]
        p["a"] += [(q, STONE) for q in dashes((-450, -35), (-150, -35), 3.0, 14, 10)]
        p["d"] += [(chevron(186 + 18 * i, -300, 34, 7, 0), STONE) for i in range(4)] + [(q, LAMP) for q in dashes((172, -278), (270, -278), 3, 12, 8)]
        p["c"] += [(q, LAMP) for q in dashes((304, 160), (304, -20), 2.4, 9, 9)]
        p["a"] += [(q, LAMP) for q in dashes((-265, -62), (-265, -226), 2.4, 9, 9)]
        p["b"] += [(q, LAMP) for q in dashes((-8, -88), (-8, -220), 2.0, 8, 8)] + [(q, LAMP) for q in dashes((98, -86), (98, -226), 2.0, 8, 8)]
        p["f"] += [(q, LAMP) for q in dashes((-314, 226), (-314, 452), 2.4, 9, 9)] + [(chevron(-60 - 20 * i, 440, 18, 6, PI), HULL) for i in range(3)]
        p["g"] += [(q, LAMP) for q in dashes((304, 354), (304, 446), 2.4, 9, 9)]
    p["e"] += [(q, HULL) for q in slant(-458, -356, -276, -268, 14, 6)]
    if not k.far:
        for n, (o, z, top) in t.items():
            p[n] += band(ccw(o), -3.4, -6.2, TRIM if top == STONE else STONE) + band(ccw(o), -7.4, -9.0, LAMP)
    return p


def spatioport(k, p, s):
    r = random.Random(s)
    cutn = lambda h, c: [(-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c)]
    with k.heap("body"):
        # (Battered: its foot in the abyss is its widest.)
        k.loft([(cutn(475, 36), -105), (cutn(470, 34), 0), (cutn(462, 30), 62)], [UNDER, PIERS], MACHINE, UNDER)
        k.prism(ccw(MOAT), 60, MOATED, STONE, WATER, TRIM)
    t = slabs()
    for o, z, top in t.values():
        slab(k, o, z, top)
    dam(k)
    q = paint(k, t)
    q["d"] += coffers(k, 206, -448, 8, 3, 23, 80, 13)
    for i, (n, u, v, w, d, m, al, big, way) in enumerate(DOORS):
        z = t[n][1]
        if k.far:
            q[n] += [(octo(u, v, w + 14, d + 14, 0.15 * min(w, d) + 3), STONE if t[n][2] != STONE else TRIM), (octo(u, v, w, d, 0.15 * min(w, d)), MACHINE)]
        elif k.near:
            q[n] += marks(u, v, w, d, way, s + i, big)
        elif big:
            q[n] += band(octo(u, v, w, d, 0.15 * min(w, d)), 9.6, 11.8, LAMP)
        hatch(k, u, v, w, d, z, m, al, s + i, big)
    for n, (o, z, top) in t.items():
        floor(k, z, top, q[n])
    for u, v, w, d, n, low in ((-40, -40, 34, 34, "b", 68), (10, -8, 34, 34, "b", 68), (60, -40, 34, 34, "b", 68), (-150, 252, 30, 30, "f", 72), (-190, 300, 0, 0, "f", 72), (165, 205, 0, 0, "c", 72)):
        if w:
            well(k, u, v, w, d, t[n][1], low, PI / 4)
    bays(k, A, B, 10, (62, 62, 62, 62), 90, s + 1)
    bays(k, C, D, 22, (58, 108, 108, 58), 102, s + 2)
    terminal(k, r)
    gates(k)
    crown(k, r)
    ramp(k)
    abutment(k, s + 19)
    rails(k)
    with k.at(-176, 45, 0, PI / 2):
        keep(k, 150, 34, 86, 299, s + 5, 5.0)
    # (side of the outline, once it runs counter-clockwise -> how low its blades go.)
    edged(k, t["a"][0], 90, {0: None, 1: 62, 2: 62, 3: 62, 4: None}, s + 11)
    edged(k, t["b"][0], 94, {0: 62, 1: 62, 2: 62, 3: 62, 4: 62, 5: None}, s + 12)
    edged(k, t["c"][0], 102, {0: None, 1: None, 2: 62, 3: 62, 4: None}, s + 13)
    edged(k, t["d"][0], 80, {0: 62}, s + 14)
    edged(k, t["e"][0], 69, {}, s + 15)
    edged(k, t["f"][0], 97, {0: 82, 1: 82, 2: None}, s + 16)
    edged(k, t["g"][0], 88, {0: None}, s + 17)
    trench(k, (-129, -8), (-129, -236), 24, 62, 90, s + 41)
    trench(k, (-440, -247), (320, -247), 24, 62, 88, s + 42)
    trench(k, (-340, -262), (-340, -458), 24, 62, 78, s + 43)
    for i, (u, v, w, d, n, h) in enumerate(((-272, -210, 40, 12, "a", 8), (-160, -200, 14, 50, "a", 8), (-436, -30, 40, 16, "a", 9), (-8, -200, 9, 34, "b", 6), (180, -128, 14, 44, "b", 9), (90, -214, 50, 11, "b", 7),
                                             (308, 60, 12, 90, "c", 9), (200, 40, 16, 34, "c", 9), (430, -180, 30, 24, "c", 10), (300, -70, 34, 14, "c", 8), (170, -350, 18, 70, "d", 9), (-48, -400, 12, 60, "d", 8), (-200, -365, 14, 60, "d", 8), (-280, -420, 50, 34, "d", 11),
                                             (-440, 338, 34, 14, "f", 8), (-300, 340, 12, 60, "f", 8), (-30, 434, 60, 16, "f", 9), (142, 396, 14, 60, "g", 9), (304, 396, 10, 60, "g", 7), (440, 396, 12, 60, "g", 8))):
        bunker(k, u, v, w, d, t[n][1], h, s + 60 + i)
    for i, (u, v, n, nx, ny) in enumerate(((-126 + 12, -60, 'b', 2, 4), (150, -160, 'b', 4, 2), (-456, -218 + 6, 'a', 2, 3), (-150, -120, 'a', 1, 6), (166, -300 + 14, 'd', 2, 5), (-230, -440, 'd', 3, 3), (-318, -300, 'd', 3, 2), (-176, 446, 'f', 6, 2), (330, 210, 'c', 5, 2), (180, 190, 'c', 6, 2), (418, 176, 'c', 5, 2), (308, -40, 'c', 2, 3))):
        vents(k, u, v, t[n][1], nx, ny, s + 200 + i)
    intake(k, -400, 152)
    span(k, (-400, 95), (-400, 140), 107, 109.5, 6)
    for a, b, n in (((40, 64), (296, -192), "b"), ((60, 140), (440, -240), "c"), ((-455, -22), (-150, -22), "a"), ((-440, 214), (-215, 214), "f"), ((125, 337), (450, 337), "g")):
        studs(k, a, b, t[n][1], 13)
    side = [("b", 60), ("h", 84), ("h", 84), ("c", 74), ("r", 46), ("h", 116), ("b", 64), ("c", 92), ("h", 84), ("r", 56), ("c", 60)]
    h = 462.6
    flank(k, (-h + 30, -h), (h - 30, -h), s + 81, side, lambda x: 69 if x < 80 else 80)
    flank(k, (h, -h + 30), (h, h - 30), s + 82, side[4:] + side[:4], lambda x: 80 if x < 60 else 100 if x < 186 else 102 if x < 660 else 104 if x < 760 else 88)
    flank(k, (h - 30, h), (-h + 30, h), s + 83, side[2:] + side[:2], lambda x: 88 if x < 320 else 90 if x < 395 else 97)
    flank(k, (-h, h - 30), (-h, -h + 30), s + 84, side[6:] + side[:6], lambda x: 97 if x < 230 else 88 if x < 340 else 104 if x < 440 else 90 if x < 640 else 69)
    endwall(k, (-h, h - 30), (-h, -h + 30), h - 30 - 45, 1, 98)
    endwall(k, (h, -h + 30), (h, h - 30), 270 + h - 30, -1, 100)
    tanks(k, -454, -362, -448, -286, 69, s + 31)
    for a, b, x, y in (((-300, -228), (-300, -266), 90, 80), ((-190, -266), (-190, -228), 80, 90), ((20, -228), (20, -266), 94, 80), ((190, -266), (190, -228), 80, 94), ((-148, -34), (-110, -34), 90, 94), ((-148, -70), (-110, -70), 90, 94), ((-360, -430), (-320, -430), 69, 80), ((-320, -278), (-360, -278), 80, 69)):
        span(k, a, b, x, y, 12 if a[0] in (-300, 190) else 8)
    for u, v, n, a in [(-453, -60 - 34 * i, "a", 0) for i in range(5)] + [(-271 + 0.1 * i, -60 - 40 * i, "a", 0) for i in range(4)] + [(-104 + 52 * i, -76, "b", -PI / 2) for i in range(4)] + [(306, 160 - 44 * i, "c", 0) for i in range(5)] + [(456, 150 - 46 * i, "c", PI) for i in range(8)] + [(-190 + 48 * i, -455, "d", PI / 2) for i in range(9)] + [(-318, 236 + 44 * i, "f", PI) for i in range(5)] + [(130 + 64 * i, 455, "g", -PI / 2) for i in range(5)]:
        pylon(k, u, v, t[n][1], 13, a)
    baffle(k, (-60, -270), (160, -270), 80)
    baffle(k, (-446, -223), (-280, -223), 90)
    baffle(k, (102, -90), (102, -222), 94)
    baffle(k, (300, -8), (300, 160), 102)
    baffle(k, (-322, 440), (-322, 236), 97)
    for a, b in (((-h, -h + 30), (-h + 30, -h)), ((h - 30, -h), (h, -h + 30)), ((h, h - 30), (h - 30, h)), ((-h + 30, h), (-h, h - 30))):
        flank(k, a, b, s + 90, [("b", 1)], 80)


# ---- The tower that stands alone ----

def tour_port(k, p, s):
    """The control tower among the blocks of the port: the blade of the starport on a bastion of its own, two slabs slid over one
    another, their edges carried by sloping blades; a still basin, the door of a lift, a gate under a deep hood, ears."""
    r = random.Random(s)
    half = lambda h, c: octo(0, 0, 2 * h, 2 * h, c)
    low = ccw([(-39.4, -28), (-28, -39.4), (28, -39.4), (39.4, -28), (39.4, 7), (-39.4, 7)])
    top = ccw([(-39.4, 1), (39.4, 1), (39.4, 28), (28, 39.4), (-20, 39.4), (-39.4, 20)])
    if k.far:
        with k.heap("body"):
            k.loft([(half(42, 12), -91), (half(39, 12), 40)], [PIERS], STONE, UNDER)
        with loose(k):
            k.prism(low, 38, 46, STONE, TRIM, TRIM)
            k.prism(top, 38, 52, STONE, STONE, TRIM)
    else:
        with k.heap("body"):
            k.loft([(half(38, 10), -91), (half(36, 10), 0), (half(34, 10), 38)], [UNDER, PIERS], MACHINE, UNDER)
        slab(k, low, 46, TRIM, 34, 5.0, 3.0)
        slab(k, top, 52, STONE, 34, 5.0, 3.0)
    with k.at(1.6, 0, 0):
        keep(k, 70, 20, 44, 259, s + 5)
    if k.far:
        return
    pool = [(16, 17), (34, 17), (34, 26), (26, 34), (16, 34)]
    a = [(rect(-40, 40, -14.4, -13.8), STONE), (ccw([(-40, -26), (-28, -38), (-20, -38), (-40, -18)]), HULL), (ccw([(-15, -36.6), (21, -36.6), (21, -15), (-15, -15)]), STONE)]
    b = [(ccw([(-40, 14), (-40, 21), (-20, 41), (-13, 41)]), HULL), (rect(-12, 12, 12, 41), PIERS)]
    if k.near:
        a += [(rect(x, x + 0.4, -40, 8), STONE) for x in (-26, 28)] + [(q, HULL) for q in slant(-13, 1, -36, -33.4, 6, 1.4)]
        b += [(rect(x, x + 0.4, 0, 40), TRIM) for x in (-24, 13.4)] + [(q, LAMP) for q in dashes((0, 26), (0, 39), 0.9, 2.4, 2)]
    for o, q in ((low, a), (top, b)):
        q += band(o, -1.9, -3.0, STONE if q is a else TRIM) + band(o, -3.3, -4.4, LAMP)
    floor(k, 46, TRIM, a)
    floor(k, 52, STONE, b + [(pool, WATER)])
    hatch(k, 3, -26, 26, 14, 46, 2, True, s, False, 0.42)
    n = len(low)
    edged(k, low, 46, {i: 3 for i in range(n) if low[i][1] < 6 or low[(i + 1) % n][1] < 6}, s + 1, 6.4, 0.72, 6.6)
    edged(k, top, 52, {i: 3 for i in range(len(top)) if low and (top[i][1] > 2 or top[(i + 1) % len(top)][1] > 2)}, s + 2, 6.4, 0.72, 6.6)
    o = half(36, 10)
    for i in range(8):
        # Its foot in the abyss: ribs, storeys, mains, rooms thrown out.
        c, d = o[i], o[(i + 1) % 8]
        l = math.dist(c, d)
        with loose(k), k.wall(c, d):
            for u in ((0.0, 0.22, 0.5, 0.78, 1.0) if l > 20 else (0.5,)):
                fin(k, l * u, 4.2 if l > 20 and u in (0.22, 0.78) else 2.6, [(-1, -90.5), (7.6, -90.5), (7.6, -8), (3.6, 4), (-1, 4)], STONE)
            if l < 20:
                continue
            for y in (-4, -34, -64):
                k.box(0.4, l - 0.4, y - 2.6, y, -0.4, 6.4, STONE)
                if k.near:
                    bx(k, 1, l - 1, y - 3.1, y - 2.6, 4.4, 5.0, LAMP)
            if k.near:
                for y in (-8, -11):
                    k.pipe([(1, y, 4.6), (l - 1, y, 4.6)], 0.7, 6, (TRIM, PLATES)[i // 2 % 2])
                for _ in range(16):
                    u, y, w = r.uniform(0.06, 0.94) * l, r.choice((-84, -76, -58, -50, -42, -28, -20)), r.uniform(3, 7)
                    bx(k, u - w / 2, u + w / 2, y, y + r.uniform(3, 6), 0, r.uniform(3.4, 6), r.choice((BANDS, STONE, MACHINE, PLATES)), STONE)
    for u, v, z, q in ((-37, -8, 46, 0), (37, -8, 46, PI), (-22, 36, 52, -PI / 2), (22, 36, 52, -PI / 2), (-26, -36, 46, PI / 2), (26, -36, 46, PI / 2)):
        pylon(k, u, v, z, 8, q, True)
    if not k.near:
        return
    with loose(k):
        # The gate: a hall against the flank of the blade, its hood on blades, steps; a rim to the basin.
        for x in (-10, -5, 0, 5, 10):
            with k.wall((x - 1, 7), (x + 1, 7)), k.at(1, 0, 0):
                fin(k, 0, 1.0, [(-12.5, 51.8), (-14.6, 51.8), (-13.0, 61.5), (-9, 61.5), (-9, 51.8)][::-1], STONE, 0.7, False)
        bx(k, -10.6, 10.6, 5, 17, 51.8, 60, BANDS)
        k.put([(x, y, z) for x in (-12, 12) for y, z in ((5, 60), (21.5, 61.2), (21.5, 63), (5, 66))], [((0, 1, 2, 3), STONE, 0, None), ((4, 7, 6, 5), STONE, 0, None)] + [((j, j + 4, (j + 1) % 4 + 4, (j + 1) % 4), STONE, 0, None) for j in range(4)])
        bx(k, -10, 10, 17, 17.5, 59.4, 60, LAMP)
        for i in range(3):
            bx(k, -9 - i, 9 + i, 16, 23 + 1.2 * (2 - i), 51.8, 52.35 + 0.35 * i, STONE)
        rim(k, grown(pool, 1.3), pool, 51.7, 53.0, STONE)
        for i in range(4):
            battered(k, 18 + 4.4 * i, 19.4 + 4.4 * i, 27 - i, 31 - i, 51.6, 55.5 - 0.5 * i, 0.3)
        ear(k, -31, 14, 52, 4.2, 2.4)
        ear(k, 31, -20, 46, 3.4, -0.6)
    bunker(k, -27, -22, 9, 15, 46, 6, s + 7)
    bunker(k, 30, -30, 10, 7, 46, 5, s + 8)
    vents(k, 20, 6, 52, 3, 1, s + 9)
    baffle(k, (-14, -14.6), (22, -14.6), 46, 3.4)
    with loose(k):
        # Mains from the quays, up its corner.
        for g in range(3):
            k.pipe([(41.6 + 0.9 * g, 34 - 1.6 * g, 30), (36, 34 - 1.6 * g, 30)], 0.55, 6, (TRIM, STONE, TRIM)[g])
