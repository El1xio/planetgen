"""The towers of béton: ten more, four as wide as several blocks, and those of its first set that swelled as they
climbed, made anew. All sit down heavily and thin out as they rise: battered walls, buttresses, bodies set back on
the roofs of others, bundles that end one after the other. The words are those of recettes_beton.py, and these."""
import math
import random
from kit import (BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, UNDER, grown, lerp, rect, ring, soft, square)
from mathutils import Matrix, Vector
from grammaire import SINK, basin
from recettes_beton import (bed, cannon, cannons, halves, laid, rim, roofs, section, thrown, tie)


# ---- Words ----

def scaled(o, f, c=(0.0, 0.0)):
    return [(c[0] + (x - c[0]) * f, c[1] + (y - c[1]) * f) for x, y in o]


def on(a, b, z0, z1, n):
    """The wall over side n of a length of tower, from outline a to outline b: its corners, from the lower left."""
    m = (n + 1) % len(a)
    return (*a[n], z0), (*a[m], z0), (*b[m], z1), (*b[n], z1)


def lattice(k, q, cols, storey, deep=2.6, w=1.7, boxes=2, seed=0, middle=2, most=3.6, floors=True):
    """Deep cells on any flat wall, upright or battered: uprights that close in as it narrows, floors, rooms thrown
    out along a slant. q: its corners, from the lower left seen from outside; its foot is level; floors: or uprights alone."""
    if k.far:
        return
    bl, br, tr, tl = (Vector(p) for p in q)
    u = (br - bl).normalized()
    out, low, high = Vector((u.y, -u.x, 0.0)), bl.z, min(tl.z, tr.z)
    r = random.Random(seed)

    def across(z):
        # Where the wall begins and ends at a height: metres along its foot; and how far it has drawn back.
        s = (z - bl.z) / (tl.z - bl.z), (z - br.z) / (tr.z - br.z)
        a, b = bl.lerp(tl, s[0]) - bl, br.lerp(tr, s[1]) - bl
        return a.dot(u), b.dot(u), a.dot(out)

    def slab(p0, p1, half, back, front, up=0.0):
        # From one point of the wall to another, half as wide as said, along it or up it.
        e = Vector((0, 0, half)) if up == 0.0 else u * half
        f = e * 0.62 if up else e
        v = [p + s for p in (p0, p1) for s in (-e - out * back, e - out * back, f + out * front, -f + out * front)]
        k.put([tuple(p) for p in v], [(c, STONE, 0, None) for c in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))])
    with laid(k):
        m = cols if k.near else max(1, middle - 1)
        for i in range(m + 1) if k.near or middle else ():
            strong = i % 3 == 0 or i == m
            f = w * (0.62 if strong else 0.42)
            t = i / m
            push = f * 1.05 * (1 - 2 * t) if i in (0, m) else 0.0
            slab(bl.lerp(br, t) + u * push - Vector((0, 0, 0.3)), tl.lerp(tr, t) + u * push + Vector((0, 0, 0.2)), f, 0.6, deep * (1.0 if strong else 0.86), 1.0)
        if not k.near or not floors:
            return
        rows = max(1, round((high - low) / storey))
        at = [lerp(low, high, j / rows) for j in range(rows + 1)]
        for z in at:
            a, b, d = across(z)
            slab(bl + u * (a + 0.3) + out * d + Vector((0, 0, z - low)), bl + u * (b - 0.3) + out * d + Vector((0, 0, z - low)), min(0.05 * storey, 0.6), 0.8, deep * 0.78)
        rows_, way = min(boxes, math.lcm(cols, rows)), r.choice((-1, 1))
        first = r.randrange(cols), r.randrange(rows)
        with k.frame(Matrix(((u.x, 0, out.x, bl.x), (u.y, 0, out.y, bl.y), (0, 1, 0, 0), (0, 0, 0, 1)))):
            for n in range(rows_):
                i, j = (first[0] + way * n) % cols, (first[1] + n) % rows
                (a0, b0, d0), (a1, b1, d1) = across(at[j]), across(at[j + 1])
                x0, x1 = max(lerp(a0, b0, i / cols), lerp(a1, b1, i / cols)) + 0.7, min(lerp(a0, b0, (i + 1) / cols), lerp(a1, b1, (i + 1) / cols)) - 0.7
                if x1 - x0 < 2.4:
                    continue
                wide, tall = r.choice((1.0, 1.0, 0.62)), r.choice((1.0, 0.64))
                y0, y1 = at[j] + 0.7, at[j] + 0.7 + (at[j + 1] - at[j] - 1.4) * tall
                thrown(k, x0, x0 + (x1 - x0) * wide, y0, y1, max(d0, d1) + min(deep + r.uniform(0.7, 2.0), most), root=min(d0, d1) - 0.9)


def rooms(k, q, count, seed, size=(9.0, 7.0), out=2.4):
    """A blind wall, and the few rooms thrown out of it, along a slant."""
    if not k.near:
        return
    bl, br, tr, tl = (Vector(p) for p in q)
    u = (br - bl).normalized()
    o, r = Vector((u.y, -u.x, 0.0)), random.Random(seed)
    way, start = r.choice((-1, 1)), r.uniform(0.2, 0.8)
    with laid(k), k.frame(Matrix(((u.x, 0, o.x, bl.x), (u.y, 0, o.y, bl.y), (0, 1, 0, 0), (0, 0, 0, 1)))):
        for i in range(count):
            t = (i + 0.7) / (count + 0.4)
            h = size[1] * r.choice((1.0, 0.7, 1.4))
            z = lerp(bl.z, min(tl.z, tr.z) - h - 2, t)
            a, b = (bl.lerp(tl, (z - bl.z) / (tl.z - bl.z)) - bl), (br.lerp(tr, (z - br.z) / (tr.z - br.z)) - bl)
            l, x = b.dot(u) - a.dot(u), a.dot(u)
            s = abs((start + way * 0.31 * i) % 2 - 1)
            w = min(size[0] * r.choice((1.0, 0.7)), l * 0.6)
            x += lerp(1.6, l - w - 1.6, s)
            thrown(k, x, x + w, z, z + h, a.dot(o) + out + r.uniform(0, 1.2), root=a.dot(o) - 1.0 - 0.12 * h)


def tier(k, a, z0, b, z1, pitch=10.0, storey=12.0, deep=2.6, boxes=2, seed=0, blind=(), bare=(), plain=(), cap=3.0, wall=BANDS, middle=2, w=1.7, most=3.6, roof=ROOF):
    """A length of tower on any outline, finer at its head (b) than at its foot (a), in deep cells; blind: its sides
    in hammered ribs, rooms thrown out of them; plain: uprights alone; bare: those nobody sees; cap: the slab on its head."""
    with k.heap("body" if k.far else "add"):
        k.loft(([] if k.far else [(a, z0 - 0.6)]) + [(a, z0), (b, z1)], wall, roof, TRIM, sides={n: PIERS for n in blind})
    if k.far:
        return
    for n in range(len(a)):
        q = on(a, scaled_to(a, b, (z1 - cap - z0) / (z1 - z0)), z0, z1 - cap, n)
        l = math.dist(a[n], a[(n + 1) % len(a)])
        if n in bare or l < 4:
            continue
        if n in blind:
            rooms(k, q, boxes, seed + 11 * n)
        else:
            lattice(k, q, max(1, round(l / pitch)), storey, deep, w, boxes, seed + 11 * n, middle, most, n not in plain)
    if cap:
        with laid(k):
            k.prism(grown(b, 0.9), z1 - cap, z1 + 0.4, STONE, roof, STONE)


def scaled_to(a, b, t):
    return [(lerp(p[0], q[0], t), lerp(p[1], q[1], t)) for p, q in zip(a, b)]


def blade(k, pts, w, turn=0.0, c=(0.0, 0.0), mat=STONE, heap=None):
    """A buttress: its outline (how far out, height), standing along a ray from c."""
    def draw():
        with k.at(*c, 0, turn - PI / 2), section(k):
            k.plate(pts, -w / 2, w / 2, mat, mat)
    if heap:
        with k.heap(heap):
            draw()
    else:
        with laid(k):
            draw()


def foot(k, tall, s, half, top, z=56.0, c=(0.0, 0.0), near=34.0, count=4, open_=(), least=14.0, cells=True):
    """How it sits down: walls that come up battered out of the abyss, buttresses against them, one storey of deep
    cells under the first roofs. open_: sides (-y, +x, +y, -x) left plain, on a narrow street; near: what stands on its roof."""
    a, b, low = square(*c, 2 * half - 9), square(*c, 2 * top), -0.35 * tall
    with k.heap("body"):
        k.loft([(a, low), (a, 0), (b, z)], [UNDER, BANDS], ROOF, TRIM)
    if k.far:
        return
    mid = scaled_to(a, b, (z - 13) / z)
    for n in range(4):
        if n in open_:
            continue
        lattice(k, on(mid, scaled_to(a, b, (z - 0.8) / z), z - 13, z - 0.8, n), max(3, round(top / 7)), 6.2, 2.4, 1.8, 3, s + n, 0, floors=cells)
        m = k.by(count, 2, 0)
        for i in range(m):
            x = lerp(-half + 14, half - 14, i / max(1, m - 1))
            with k.at(*c, 0, (n - 1) * PI / 2):
                f = top / half
                blade(k, [(half - 24, low + 0.3), (half - 0.5, low + 0.3), (half - 0.5, 6), (top + 3.4, z - 14), (top + 1.6, z - 8), (top - 9, z - 8)], 3.4 if i % 2 else 5.0, 0, (0, x * lerp(1, f, 0.5)))
    o = (c[0] - top, c[0] + top, c[1] - top, c[1] + top)
    rim(k, o, z, 1.6, 1.0)
    skirt(k, o, (c[0] - near, c[0] + near, c[1] - near, c[1] + near), z, least, s + 40, 7)


def skirt(k, p, q, z, least, s, rise=5.0):
    """What stands on a roof (p) round what goes on up from it (q)."""
    strips = ((p[0] + 2, p[1] - 2, p[2] + 2, q[2] - 2), (p[0] + 2, p[1] - 2, q[3] + 2, p[3] - 2), (p[0] + 2, q[0] - 2, q[2] - 1, q[3] + 1), (q[1] + 2, p[1] - 2, q[2] - 1, q[3] + 1))
    for i, o in enumerate(strips):
        if min(o[1] - o[0], o[3] - o[2]) > 4.5:
            roofs(k, o, z, k.by(least, least * 1.6, 0), s + i, rise)


def pipes(k, x, y, w, d, z0, z1, turn=0.0, fine=0.84):
    """Stairs and pipes: a ribbed round-ended shaft split by a line of light, that thins as it climbs; its head is
    two steps back, never a hat."""
    h = w * 0.5
    with k.at(x, y, 0, turn):
        if not k.near:
            o = rect(-w / 2, w / 2, -d / 2, d / 2) if k.far else soft(0, 0, w, d, min(w, d) * 0.3, 1)
            with k.heap("body" if k.far else "add"):
                k.loft([(o, z0), (scaled(o, fine), z1)], PIERS, ROOF)
            return
        for o, p, up in zip(halves(w, d, w * 0.14, 4), halves(w * fine, d * fine, w * fine * 0.14, 4), (0.0, -w * 0.9)):
            k.loft([(o, z0), (p, z1 + up)], PIERS, ROOF, STONE, (0,), [1 if 0 < i < len(o) - 2 else 0 for i in range(len(o))])
        k.box(-w * 0.09, w * 0.09, -d * 0.32 * fine, d * 0.32 * fine, z0, z1 - w * 0.5, BANDS, ROOF)
        with laid(k):
            for g in (-1, 1):
                k.box(-w * 0.03, w * 0.03, *sorted((g * d * 0.30 * fine, g * d * 0.36 * fine)), max(z0 + 10, z1 - 130), z1 - w * 0.8, LAMP)
            e = fine * w / 2
            k.box(e * 0.18, e * 0.86, -d * 0.24, d * 0.24, z1 - SINK, z1 + h, STONE, ROOF)
            k.box(e * 0.3, e * 0.7, -d * 0.14, d * 0.14, z1 + h - SINK, z1 + h * 1.7, MACHINE, ROOF)


def lit(k, a, b, w=0.7):
    """A line of light between two points."""
    if not k.far:
        with laid(k):
            k.bar(a, b, 2 * w, 2 * w, LAMP)


# ---- Towers ----

def tour1(k, p, s):
    """A cross of four buttressed wings about a core: each wing climbs in three goes, each time nearer to the core,
    and each ends higher than the last: a stair that winds up the tower. Its head: four blades, none as high as another."""
    foot(k, 860, s, 79.5, 70, 58, near=66)
    wings = (((67, 55, 310), (47, 40, 500), (34, 29, 668)), ((66, 53, 242), (46, 39, 424), (33, 28, 590)),
             ((66, 52, 180), (45, 38, 346), (32, 27, 510)), ((67, 52, 128), (44, 37, 270), (31, 27, 432)))
    core = [square(0, 0, 2 * q) for q in (23.0, 19.0, 15.5)]
    if k.far:
        with k.heap("body"):
            k.loft([(core[0], 56), (core[2], 762)], BANDS, ROOF)
            k.loft([(square(0, 0, 20), 761), (square(0, 0, 12), 822)], PIERS, ROOF)
            for n, ((a, _, h), (b, _, i), (c, _, j)) in enumerate(wings):
                with k.at(turn=n * PI / 2):
                    k.loft([(rect(-20, 20, 3 - a, -9), 56), (rect(-17, 17, 11 - a, -9), h)], BANDS, ROOF)
                    k.loft([(rect(-16, 16, 1 - b, -8.5), 56), (rect(-13, 13, 1 - c, -8.5), (i + j) / 2)], BANDS, ROOF)
        return k.mast(0, 0, 821, 1.2, 38)
    tier(k, core[0], 57, core[1], 440, bare=(0, 1, 2, 3), cap=0)
    tier(k, core[1], 440, core[2], 762, 10, 14, 2.4, 5, s + 1)
    for n, goes in enumerate(wings):
        with k.at(turn=n * PI / 2):
            z = 57.0
            for i, (r0, r1, h) in enumerate(goes):
                g0, g1 = (20.5, 17.0, 13.6)[i], (17.6, 14.2, 11.6)[i]
                y0 = -9.0
                a, b = rect(-g0, g0, -r0, y0), rect(-g1, g1, -r1, y0)
                tier(k, a, z, b, h, (13, 11, 9)[i], (17, 15, 14)[i], (3.4, 3.0, 2.4)[i], (3, 2, 2)[i], s + 7 * n + i, bare=(2,), blind=(0,) if i == n % 3 else (), cap=5)
                # Its nose: two blades that lean on it.
                for x in (-1, 1):
                    blade(k, [(r0 - 6, z - 0.4), (r0 + 2.2, z - 0.4), (r1 + 2.2, h - 16), (r1 + 2.2, h + 7 - 3 * i), (r1 - 7, h + 7 - 3 * i)], 2.4, -PI / 2, (x * (g1 - 0.8), 0))
                nxt = goes[i + 1][0] if i < 2 else 16
                q = (-g1 + 3, g1 - 3, -r1 + 2, -nxt - 1)
                if k.near and q[3] - q[2] > 4.5:
                    roofs(k, q, h + 0.4, 7, s + n + 5 * i, 4)
                z = h
            lit(k, (22.8, -22.8, 62), (19.4, -19.4, goes[1][2] - 30), 0.8)
            if k.near:
                # On the crust, in the angle of two wings.
                roofs(k, (25, 67, -67, -25), 58, 17, s + 60 + n, 8)
                rim(k, (25, 68, -68, -25), 58, 1.2, 0.8)
            blade(k, [(4, 760), (15.2, 760), (13.0, 792 + 9 * n), (10.0, 796 + 9 * n), (4, 796 + 9 * n)], 3.0)
    tier(k, square(0, 0, 20), 762, square(0, 0, 17), 800, 6, 12, 1.8, 1, s + 90)
    if k.near:
        cannons(k, [(x, y, 2.2) for x in (-12, 12) for y in (-12, 12)], 762.4, 8, 0.8)
    k.mast(0, 0, 799, 1.2, 60, 5)


def tour2(k, p, s):
    """A stepped mountain drawn thin: at every go one side alone stands back, the next in turn, and up the ledge
    this leaves climbs a flight of stairs: a street that winds from the crust to the top."""
    foot(k, 720, s, 94.5, 82, 58, near=66, count=5)
    q, z, n = [-64.0, 64.0, -64.0, 64.0], 57.0, 14
    for i in range(n):
        h = lerp(55, 32, i / (n - 1))
        side = i % 4
        g = 0.7
        a = rect(*q)
        o = rect(q[0] + g, q[1] - g, q[2] + g, q[3] - g)
        l = q[1] - q[0]
        if k.far:
            if i % 3 == 0:
                top = z + sum(lerp(55, 32, j / (n - 1)) for j in range(i, min(n, i + 3)))
                with k.heap("body"):
                    k.loft([(a, z - 1), (scaled(a, 0.9, ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2)), top)], BANDS, ROOF, TRIM)
        else:
            tier(k, a, z, o, z + h, 15 if l > 60 else 11, 14, 3.0, 1, s + 5 * i, cap=3.4, middle=2 if i % 2 == 0 else 0)
        z += h
        # The side that stands back, and how far: less and less.
        back = (17.5, 15.5, 13.5, 11.5)[min(i // 4, 3)]
        q = [q[0] + g, q[1] - g, q[2] + g, q[3] - g]
        old = q[:]
        way = (2, 1, 3, 0)[side]
        q[way] += back if way in (0, 2) else -back
        if i == n - 1 or k.far:
            continue
        up = lerp(55, 32, (i + 1) / (n - 1))
        with k.at((old[0] + old[1]) / 2, (old[2] + old[3]) / 2, 0, side * PI / 2):
            # In the frame of that side, its ledge toward -y.
            half, reach = ((old[1] - old[0]) / 2, (old[3] - old[2]) / 2) if side % 2 == 0 else ((old[3] - old[2]) / 2, (old[1] - old[0]) / 2)
            y0, y1 = -reach + 1.2, -reach + back + 0.4
            wide = min(6.5, back * 0.5)
            with laid(k), k.frame(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))):
                x0, x1 = -half + 6, half - 2.0
                k.plate([(x0, z), (x1, z), (x1, z + up - 0.6), (x1 - 5, z + up - 0.6)], -y1, -(y1 - wide), STONE, STONE, None, DECK)
                if k.near:
                    k.plate([(x0 - 1.5, z + 0.1), (x0 + 1, z + 0.1), (x1, z + up + 1.2), (x1 - 5, z + up + 1.2)], -(y1 - wide) - 0.2, -(y1 - wide) + 0.7, STONE, STONE)
                    # Rooms under it, larger where it is higher.
                    for j, t in enumerate((0.42, 0.62, 0.82) if half > 24 else (0.66,)):
                        a, b = lerp(x0, x1, t) - 0.05 * half, lerp(x0, x1, t) + 0.09 * half
                        thrown(k, a, b, z + 3.5, z + up * (t - 0.10), 1.6 - y1 + wide + 0.5 * j, root=wide - y1 - 1.5)
            if k.near and i < 11:
                e = y1 - wide - 1.6
                if e - y0 > 3:
                    m = max(2, int(half / 11))
                    for j in range(m):
                        x = lerp(-half + 5, half - 5, (j + 0.5) / m)
                        if (i + j) % 3:
                            bed(k, (x - half / m * 0.7, x + half / m * 0.7, y0 + 0.4, e), z + 0.4, 1.1)
                        else:
                            cannon(k, x, (y0 + e) / 2, min(2.4, (e - y0) * 0.45), z + 0.4, 6, -PI / 2, 8)
    c = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
    # Its end: the head of the lifts, no more.
    pipes(k, *c, 10, 9, z - 1, 700 if not k.far else 706, 0.0, 0.8)
    k.mast(*c, 693, 0.7, 26.5, 5)


def tour3(k, p, s):
    """Two slabs of flats that lean on each other over a hall of air: the lifts go up alone between them, streets
    hang across; where they meet one ends, the other goes on upright."""
    foot(k, 760, s, 79.5, 71, 58, near=70)
    west = (rect(-67, -37, -26, 18), rect(-44, -18.4, -22.4, 15), rect(-23.6, 0.4, -19, 12.6), rect(-13.5, 8, -16.4, 10.6))
    east = (rect(39, 66, -17, 25), rect(18.6, 41, -14, 20.5), rect(3.4, 23, -11.4, 17))
    at_w, at_e = (57, 210, 346, 432), (57, 204, 334)
    if k.far:
        with k.heap("body"):
            k.loft([(west[0], 57), (west[2], 346), (west[3], 432), (rect(-11, 4.6, -11, 6), 690)], BANDS, ROOF)
            k.loft([(east[0], 57), (east[2], 334), (rect(1, 16, -8, 13), 392)], BANDS, ROOF)
        return k.mast(-6, -4, 689, 1.6, 70)
    for q, h, e in ((west, at_w, 0), (east, at_e, 40)):
        for i in range(len(q) - 1):
            tier(k, q[i], h[i], q[i + 1], h[i + 1], (10.5, 10, 9)[i], 13.5, 3.0, 4, s + e + 5 * i, blind=(1,) if e == 0 and i < 2 else (3,) if e else (), cap=4.5)
    # The lower one ends in a roof of gardens; the higher climbs on in two goes.
    tier(k, rect(4.6, 21.5, -9.6, 15), 334, rect(3.4, 17.6, -7.4, 12), 396, 8.5, 12, 2.4, 3, s + 61, bare=(3,))
    tier(k, rect(-13, 7, -15.4, 9.8), 432, rect(-11.6, 5.2, -12.4, 7.4), 572, 8.5, 13, 2.6, 5, s + 71, cap=4)
    walls = prow(k, rect(-10.6, 3.6, -11, 5), 572, rect(-9.2, 1.6, -8.6, 3.2), 712, 1.9)
    for n, w in enumerate(walls):
        lattice(k, w, (2, 2, 2, 2)[n], 13, 2.2, 1.6, 4, s + 81 + n, 2)
    k.mast(-3.8, 1.6, 712, 0.8, 47.5, 5)
    if k.near:
        for x in (-8.6, 1.0):
            with laid(k):
                k.bar((x, -8.8, 712 - 16.7 + 1.2), (x, 3.4, 712 + 6.5 + 1.2), 1.2, 3.0, STONE)
        for q in ((-68, 68, 31, 68), (-68, 68, -68, -33), (-30, 32, -30, -14), (-30, 32, 16, 30)):
            roofs(k, q, 58, 17, s + int(q[2]), 8)
    # Buttresses under the outer sides, along their slope.
    for x, y0, y1, t in ((-67, -26, 18, 1), (66, -17, 25, -1)):
        for y in (y0 + 3, (y0 + y1) / 2, y1 - 3):
            q, h = ((-44, -23.6), (210, 346)) if t > 0 else ((41, 23), (204, 334))
            f = [abs(x), abs(q[0]), abs(q[1])]
            blade(k, [(f[0] - 6, 57), (f[0] + 3.4, 57), (f[1] + 3.6, h[0]), (f[2] + 1.6, h[1] - 14), (f[2] - 5, h[1] - 14), (f[1] - 5, h[0])], 2.0, PI if t > 0 else 0, (0, y))
    # Between them: the lifts, and the streets that hang there, shorter and shorter.
    pipes(k, -2.4, 1, 13, 17, 50, 372, 0, 0.8)
    for i, (z, h) in enumerate(((92, 12), (146, 17), (212, 12), (262, 12))):
        def gap(z):
            return next(lerp(a[1][0], b[1][0], (z - u) / (v - u)) for a, b, u, v in zip(west, west[1:], at_w, at_w[1:]) if z <= v), next(lerp(a[0][0], b[0][0], (z - u) / (v - u)) for a, b, u, v in zip(east, east[1:], at_e, at_e[1:]) if z <= v)
        (a, b), (a1, b1), y = gap(z), gap(z + h), (-9, 11, -7, 9)[i]
        if i == 1:
            o, o1 = rect(a - 2, b + 2, y - 7, y + 7), rect(a1 - 2, b1 + 2, y - 7, y + 7)
            tier(k, o, z, o1, z + h, 9, 8.5, 2.0, 2, s + 90, bare=(1, 3), middle=0)
            if k.near:
                roofs(k, (a1 + 4, b1 - 4, y - 5, y + 5), z + h + 0.4, 8, s + 91, 4)
        else:
            tie(k, (a - 3, y), (b + 3, y), z, 8, 9)


def prow(k, o, z0, p, z1, slope):
    """A mass whose roof falls toward -y: o, p: its outlines at its foot and (at the height z1, over y = 0) its head.
    Gives the corners of its walls."""
    n = len(o)
    top = [(x, y, z1 + slope * y) for x, y in p]
    v = [(x, y, z0 - 1) for x, y in o] + [(x, y, z0) for x, y in o] + top
    f = [(tuple(reversed(range(n))), TRIM, 0, None), (tuple(range(2 * n, 3 * n)), ROOF, 0, None)]
    for i in range(n):
        j = (i + 1) % n
        f += [((i, j, n + j, n + i), BANDS, 0, None), ((n + i, n + j, 2 * n + j, 2 * n + i), BANDS, 0, None)]
    with k.heap("body" if k.far else "add"):
        k.put(v, f)
    return [((*o[i], z0), (*o[(i + 1) % n], z0), top[(i + 1) % n], top[i]) for i in range(n)]


def tour4(k, p, s):
    """Three prows back to back about a ribbed shaft, each cut aslant like a chisel, each lower than the last; the
    clefts between them are lit to the bottom."""
    foot(k, 600, s, 69.5, 60, 56, near=52)
    for i, h in enumerate((470, 372, 280)):
        with k.at(turn=PI / 6 + i * TAU / 3):
            # In three lengths, a belt between; the last one is the chisel.
            o = [(-17, -7), (-7.5, -56), (7.5, -56), (17, -7)]
            z, m = 55.0, (3, 2, 2)[i] if not k.far else 1
            for j in range(m):
                t = (j + 1) / m
                q = [(-lerp(17, 12.6, t), -7), (-lerp(7.5, 4.6, t), -lerp(56, 33, t)), (lerp(7.5, 4.6, t), -lerp(56, 33, t)), (lerp(17, 12.6, t), -7)]
                top = lerp(55, h, t)
                if j < m - 1:
                    tier(k, o, z, q, top, 11, 13, 3.0, 4, s + 9 * i + j, bare=(3,), blind=(1,), cap=4)
                    o = [(-lerp(17, 12.6, t) + 0.8, -7), (-lerp(7.5, 4.6, t) + 0.5, 2 - lerp(56, 33, t)), (lerp(7.5, 4.6, t) - 0.5, 2 - lerp(56, 33, t)), (lerp(17, 12.6, t) - 0.8, -7)]
                else:
                    walls = prow(k, o, z, q, top + 26, 1.35)
                    for n in (0, 2):
                        lattice(k, walls[n], 5 if j == 0 else 4, 13, 3.0, 1.7, 6, s + 9 * i + j + n)
                    rooms(k, walls[1], 3, s + i, (6, 9))
                    if k.near:
                        # Its roof: a slot of light down the slope, between two walls.
                        with laid(k):
                            for x, w, up in ((0, 1.1, 0.5), (-3.4, 0.5, 1.8), (3.4, 0.5, 1.8)):
                                a, b = (x, -30.0, top + 26 - 40.5), (x, -9.5, top + 26 - 12.8)
                                k.bar((a[0], a[1], a[2] + up / 2), (b[0], b[1], b[2] + up / 2), 2 * w, up + 0.8, LAMP if x == 0 else STONE)
                z = top
            # Its keel: one blade from the crust to the tip.
            if not k.far:
                blade(k, [(47, 55), (63, 55), (57, 90), (33 + 2.6, h - 14), (33 + 2.2, h + 5), (33 - 5, h + 5)], 2.6, -PI / 2)
        if not k.far:
            t = PI / 6 + i * TAU / 3 + PI / 6
            c, d = math.cos(t), math.sin(t)
            lit(k, (14.2 * c, 14.2 * d, 70), (14.2 * c, 14.2 * d, (330, 262, 262)[i]), 0.6)
            for z in (118, 196, 262)[: k.by(3, 1, 0)]:
                e = 26 - z * 0.03
                with laid(k), k.at(e * c, e * d, 0, t):
                    k.box(-6, 5, -9 + z * 0.012, 9 - z * 0.012, z, z + 7.5, BANDS, ROOF)
                    k.box(-6.4, 5.8, -9, 9, z - 1, z + 0.6, STONE)
                    k.box(-6.4, 5.8, -9, 9, z + 7, z + 8.4, STONE, ROOF)
    if k.near:
        for i, q in enumerate(((-57, -14, 26, 57), (-57, -14, -57, -26), (41, 57, -57, 57), (14, 38, -13, 13))):
            roofs(k, q, 56, 14, s + 70 + i, 8)
    n = k.by(20, 9, 6)
    r = ((13.2, 50), (11.6, 400), (9.6, 402), (8.6, 500), (6.6, 502), (5.8, 548), (0, 549))
    with k.heap("body" if k.far else "add"):
        k.lathe([(0, 50)] + [q for q in (r if not k.far else (r[0], r[3], r[5], r[6]))], n, [STONE, PIERS, STONE, PIERS, STONE, PIERS, ROOF] if not k.far else [STONE, PIERS, PIERS, ROOF], flags=(0, 1, 0, 1, 0, 1, 0) if not k.far else (0, 0, 0, 0))
    ledges(k, 11.3, 9.6, 404, 482, 26, n, 1.0)
    ledges(k, 7.2, 6.4, 514, 540, 13, n, 0.8)
    k.mast(0, 0, 548, 1.5, 51, 5)


def ledges(k, r0, r1, z0, z1, every, n, out=2.0, c=(0.0, 0.0), h=1.7, mat=STONE):
    """Rings about a round shaft: ledges."""
    if k.far:
        return
    m = max(1, round((z1 - z0) / (every * k.by(1, 3, 1))))
    with laid(k):
        for i in range(m + 1):
            r = lerp(r0, r1, i / m)
            z = lerp(z0, z1, i / m)
            k.hoop([(r - 1.8, z), (r + out, z), (r + out, z + h), (r - 1.8, z + h)] if out > 2.4 else [(r - 1.8, z - 0.4 * h), (r + out, z + h), (r - 1.8, z + h)], n, mat, c)


def tour5(k, p, s):
    """A needle in six ribbed drums, each let into the head of the one below; six buttresses hold it, that let go
    one after the other, and between them hang balconies."""
    foot(k, 900, s, 59.6, 52, 58, near=33, count=3, least=11)
    drums = ((25, 22.6, 56, 236), (19.6, 17.6, 236, 398), (15, 13.4, 398, 540), (11, 9.8, 540, 662), (7.6, 6.8, 662, 762), (4.4, 3.6, 762, 836))
    n = k.by(24, 10, 6)
    if k.far:
        with k.heap("body"):
            for r0, r1, z0, z1 in ((27, 21, 56, 300), (19, 14, 236, 500), (12.6, 8.6, 480, 690)):
                k.lathe([(0, z0), (r0, z0), (r1, z1), (0, z1 + 1)], n, [STONE, PIERS, ROOF], flags=(0,))
            for i in (0, 2, 4):
                blade(k, [(10, 56), (50, 56), (30, 230), (10, 300)], 5, i * TAU / 6, heap="body")
        return k.mast(0, 0, 688, 5.5, 211)
    ends = (322, 690, 452, 250, 590, 392)
    edge = lambda z: next(lerp(a, b, (z - u) / (v - u)) for a, b, u, v in drums if z <= v)
    for i, (r0, r1, z0, z1) in enumerate(drums):
        m = max(8, n - 3 * i) if k.near else max(6, n - i)
        with k.heap("add"):
            k.lathe([(0, z0 - 12), (r0, z0 - 12), (r1, z1), (r1 - 1.6, z1 + 1.8), (0, z1 + 1.8)], m, [STONE, PIERS if i % 2 == 0 else BANDS, STONE, ROOF], flags=(0, 1, 1, 0))
        # Under the head of each a deep gallery; beds of light on the ledge.
        ledges(k, r1 + 0.6, r1 + 0.2, z1 - 24, z1 - 1.5, 7.5, m, 1.9 - 0.15 * i)
        if k.near:
            with laid(k):
                for j in range(m if i < 4 else 0):
                    t = TAU * (j + 0.5) / m
                    with k.at(turn=t):
                        k.box(r1 - 1.0, r1 + 1.9 - 0.2 * i, -0.45, 0.45, z1 - 25, z1 - 1, STONE)
    for i, h in enumerate(ends):
        t = i * TAU / 6 + 0.2
        # The buttress: far out at the crust, along every drum, away.
        o = [(8, 57), (55.0, 57), (49, 92), (edge(200) + 9, 214), (edge(230) + 6, 238)]
        for a, b, u, v in drums[1:]:
            if v < h:
                o += [(b + 5.4, v)]
        o += [(edge(h) + 4.6, h - 12), (edge(h) + 2.4, h), (2, h)]
        blade(k, o, 2.8, t, mat=STONE)
        if k.near:
            lit(k, *(((edge(z) + 0.6) * math.cos(t + 0.10), (edge(z) + 0.6) * math.sin(t + 0.10), z) for z in (66, 208)), 0.5)
            # Balconies, from this buttress to the next, along a slant.
            for j in range(11):
                z = 84 + 47 * j + 15.6 * (i % 3)
                if z > min(620, max(h, ends[(i + 1) % 6]) + 60) or any(abs(z - v) < 28 for *_, v in drums):
                    continue
                r = edge(z)
                e = 4.6 - 0.004 * z
                with laid(k):
                    k.hoop([(r - 1.2, z - 2.8), (r + e, z + 1.0), (r + e, z + 3.0), (r - 1.2, z + 3.0)], 4, [STONE, STONE, DECK, STONE], a=(t + 0.09, t + TAU / 6 - 0.09))
                    if j % 2 == 0:
                        k.hoop([(r - 1.2, z + 2.9), (r + e - 1.8, z + 2.9), (r + e - 1.8, z + 8.4), (r - 1.2, z + 8.4)], 3, [STONE, BANDS, ROOF, STONE], a=(t + 0.2, t + 0.72))
    k.mast(0, 0, 836, 1.7, 63, 6)


def leaf(k, o, xa, xb, mat, heap="add"):
    """A standing sheet: its outline (y, z), its two faces at x = xa(z) and xb(z)."""
    n = len(o)
    v = [(f(z), y, z) for f in (xa, xb) for y, z in o]
    with k.heap(heap):
        k.put(v, [(tuple(range(n)), mat, 0, None), (tuple(reversed(range(n, 2 * n))), mat, 0, None)] + [((i, n + i, n + (i + 1) % n, (i + 1) % n), STONE, 0, None) for i in range(n)])


def tour6(k, p, s):
    """A sail: two blind walls whose one edge sweeps up from the crust, between them flats in steps, steeper and
    steeper, that look down the sweep; its back is upright, a shaft stands behind it."""
    foot(k, 700, s, 49.6, 44, 56, near=60, count=3)
    front = lambda z: -44 + 66 * (1 - max(0.0, 1 - (z - 56) / 604) ** 2.3)
    back, wide = lambda z: 38 - 0.008 * (z - 56), lambda z: lerp(15.5, 8.0, (z - 56) / 604)
    m = k.by(13, 8, 4)
    zs = [56 + 604 * (i / m) ** 1.1 for i in range(m + 1)]
    for g in (-1, 1):
        # (One sail a storey higher than the other.)
        top = 660 if g > 0 else 610
        h = [z for z in zs if z < top - 5] + [top]
        o = [(front(z) - 2.5, z) for z in h] + [(back(top), top + 9), (back(56), 56)]
        leaf(k, o, lambda z: g * wide(z), lambda z: g * (wide(z) - 3.2), PIERS, "body" if k.far else "add")
        # Along the sweep a kerb, belts across the wall, one slot of light down it.
        with laid(k):
            for i in range(0, len(h) - 1) if not k.far else ():
                (y0, z0), (y1, z1) = o[i], o[i + 1]
                a, b = (g * (wide(z0) + 0.7), y0 + 1.7, z0), (g * (wide(z1) + 0.7), y1 + 1.7, z1)
                k.bar(a, b, 3.4, 4.6 - 0.12 * i, STONE)
            for z in (150, 246, 342, 438, 534) if k.near else ():
                a, b = front(z) + 1, back(z) - 0.6
                k.box(*sorted((g * (wide(z) - 1), g * (wide(z) + 1.1))), a, b, z, z + 3.4, STONE)
        lit(k, (g * wide(64), 20 + 6 * g, 64), (g * wide(420), 23 + 5 * g, 420), 0.55)
        if k.near:
            r = random.Random(s + g)
            for i in range(17):
                # Rooms out of the blind wall, along two slants.
                z = 74 + 32 * i
                t = 0.18 + 0.3 * (i * g % 3 + (g < 0))
                y = lerp(front(z) + 3, back(z) - 11, min(t, 1.0) if z < 330 else 0.5 * (i % 2))
                w, h_ = r.choice((11.0, 8.5)), r.choice((8.0, 12.0, 6.0))
                if back(z) - front(z) < 14:
                    w = 5.5
                a, b = ((wide(z), y), (wide(z), y + 10)) if g > 0 else ((-wide(z), y + w), (-wide(z), y))
                with laid(k), k.wall(a, b):
                    thrown(k, 0, w, z, z + h_, 1.9 + 0.6 * (i % 2), root=-1.6)
    n = k.by(26, 13, 5)
    for i in range(n):
        # The flats: every step a tray for the one above.
        z0, z1 = lerp(55, 640, i / n), lerp(55, 640, (i + 1) / n)
        x, y0, y1 = wide(z1) - 2.4, front(z0) + 1.2, back(z1) - 2.2
        if k.far:
            leaf(k, [(front(z0) + 2, z0), (back(z0) - 2, z0), (back(z1) - 2, z1), (front(z1) + 2, z1)], lambda z: -wide(z) + 1.5, lambda z: wide(z) - 1.5, BANDS, "body")
            continue
        with k.heap("add"):
            k.box(-x, x, y0, y1, z0 - 0.5, z1, BANDS, DECK)
        if k.near:
            with laid(k):
                k.box(-x - 0.2, x + 0.2, y0 - 1.7, y0 + 0.5, z1 - 2.2, z1 + 1.3, STONE, DECK)
                k.box(-x, x, y0 - 0.9, y0 + 0.5, (z0 + z1) / 2 - 0.5, (z0 + z1) / 2 + 0.5, STONE)
                for e in (-0.36, 0.0, 0.34) if i % 2 else (-0.15, 0.17):
                    k.box(2 * x * e - 0.4, 2 * x * e + 0.4, y0 - 1.2, y0 + 0.4, z0 - 0.2, z1 - 2, STONE)
    if k.far:
        return k.mast(0, 28, 639, 1.8, 60)
    for i in range(5):
        # Its back: a wall of cells.
        z0, z1 = 57 + 110 * i, 57 + 110 * (i + 1) - 6
        a, b = (wide(z0) - 2.8, back(z0) - 2.4), (-wide(z0) + 2.8, back(z0) - 2.4)
        c, d = (wide(z1) - 2.8, back(z1) - 2.4), (-wide(z1) + 2.8, back(z1) - 2.4)
        lattice(k, ((*a, z0), (*b, z0), (*d, z1), (*c, z1)), 3, 13, 3.2, 1.5, 5, s + i, 0, 4.2)
        with laid(k):
            k.box(-wide(z1) + 0.4, wide(z1) - 0.4, back(z1) - 4, back(z1) + 1.6, z1, z1 + 5, STONE)
    pipes(k, 0, 43.4, 9.5, 9, 48, 470, 0, 0.8)
    for z in (180, 290, 400)[: k.by(3, 0, 0)]:
        tie(k, (0, 36), (0, 41), z, 6, 5)
    with laid(k):
        k.box(-5, 5, back(640) - 11, back(640) - 3, 639, 652, STONE, ROOF)
    if k.near:
        cannons(k, [(-3, front(640) + 6, 2.2), (3, front(640) + 6, 2.2)], 640, 9, -PI / 2)
        rim(k, (-43, 43, -43, 43), 56, 1.4, 1.0)
        roofs(k, (-42, -17, -40, 40), 56, 13, s + 3, 6)
        roofs(k, (17, 42, -40, 40), 56, 13, s + 4, 6)
    k.mast(0, back(640) - 7, 639, 1.3, 60, 5)


def tour7(k, p, s):
    """A gate cut in a gable: slabs side by side stand higher and higher toward the middle, and a tall vault goes
    through under the highest."""
    foot(k, 480, s, 54.5, 48, 55, near=60, count=3)
    strips = ((-47, -37, 15, 152), (-37, -26, 17, 232), (-26, -14, 19, 318), (-14, -1, 21.5, 398), (-1, 11, 20, 434), (11, 23, 18.5, 356), (23, 35, 17, 262), (35, 46.5, 15, 184))
    if k.far:
        with k.heap("body"):
            for x0, x1, d, h in ((-47, -26, 16, 190), (-26, -13, 18, 318), (23, 46, 16, 220), (13, 23, 18, 356)):
                k.loft([(rect(x0, x1, -d, d), 54), (rect(x0 + 1, x1, 2 - d, d - 2), h)], BANDS, ROOF)
            k.loft([(rect(-14, 14, -20, 20), 208), (rect(-10, 10, -15, 15), 425)], BANDS, ROOF)
        return k.mast(4, 0, 424, 1.4, 55)
    for i, (x0, x1, d, h) in enumerate(strips):
        g = 0.35
        a, b = rect(x0 + g, x1 - g, -d, d), rect(x0 + g + 0.5, x1 - g - 0.5, -d * 0.80, d * 0.80)
        blind = i % 2 == 0
        over = 199.0 if -15 < x0 < 10 else 0.0
        t = (over - 55) / (h - 55) if over else 0.0
        with k.heap("add"):
            k.loft([(scaled_to(a, b, t), over or 54), (b, h)], BANDS if not blind else PIERS, ROOF, TRIM)
        for n in range(4):
            q = on(a, b, 55, h - 3, n)
            if n % 2 == 0:
                if over:
                    q = on(scaled_to(a, b, t), b, over, h - 3, n)
                if blind:
                    rooms(k, q, 6 if h > 300 else 4, s + 3 * i + n, (7.5, 8))
                    with laid(k):
                        for e in (0.03, 0.97) if k.near else ():
                            u = [lerp(q[0][j], q[1][j], e) for j in range(2)], [lerp(q[3][j], q[2][j], e) for j in range(2)]
                            k.bar((*u[0], q[0][2]), (*u[1], q[3][2]), 1.1, 1.6, STONE)
                else:
                    lattice(k, q, 2, 11.5, 3.2, 1.6, 5, s + 3 * i + n, 2, 4.4)
            else:
                # Only what rises over its neighbour is seen.
                j = i + (1 if n == 1 else -1)
                low = strips[j][3] if 0 <= j < len(strips) else 55
                if h - low > 20:
                    q = on(scaled_to(a, b, (low - 55) / (h - 58)), b, low + 1, h - 3, n)
                    lattice(k, q, 3, 12, 2.0, 1.6, 3, s + 5 * i + n, 0, 3.0)
        with laid(k):
            k.prism(grown(b, 0.8 - 0.2 * (i % 2)), h - 3, h + 0.5 + 0.2 * (i % 2), STONE, ROOF, STONE)
            if k.near:
                y = d * 0.8
                bed(k, (x0 + 2, x1 - 2, -y + 1, -y + 7), h + 0.5, 1.2)
                cannons(k, [((x0 + x1) / 2, y - 5, 2.8)], h + 0.5, 8, PI / 2)
                k.box(x0 + 2.4, x1 - 2.4, -4, 5, h, h + 4.5, STONE, ROOF)
    # The vault that bears the middle.
    m = k.by(14, 6, 3)
    with k.heap("add"), k.wall((-14, 0), (12, 0)):
        o = [(-1.2, 168), (-1.2, 201), (27.2, 201), (27.2, 168), (25.9, 168)] + [(13 + 12.9 * math.cos(PI * i / m), 183 + 12.9 * math.sin(PI * i / m)) for i in range(m + 1)] + [(0.1, 168)]
        k.plate(o, -18.6, 17.0, STONE, STONE)
    # Ribs across it, a line of light, one bridge; its rim stands out.
    with laid(k), k.wall((-14, 0), (12, 0)):
        if k.near:
            for z in (-19.6, 17.4):
                m = 14
                for i in range(m):
                    a, b = PI * i / m, PI * (i + 1) / m
                    q = [(13 + r * math.cos(t), 183 + r * math.sin(t)) for r, t in ((12.6, a), (15.6, a), (15.6, b), (12.6, b))]
                    k.plate(q, z, z + 2.4, STONE, STONE)
                for x in (-1.0, 27.0):
                    k.box(x - 1.6, x + 1.6, 54, 183, z, z + 2.4, STONE)
            for z in (-12, -4, 4, 12):
                k.box(-0.3, 1.1, 60, 183, z - 0.8, z + 0.8, STONE)
                k.box(24.9, 26.3, 60, 183, z - 0.8, z + 0.8, STONE)
            k.box(12.2, 13.8, 194.8, 196.6, -15, 15, LAMP)
    tie(k, (-16, -4), (14, -4), 104, 9, 9)
    if k.near:
        for i, q in enumerate(((-46, -17, -46, -24), (15, 46, -46, -24), (-46, -17, 24, 46), (15, 46, 24, 46))):
            roofs(k, q, 55, 11, s + 30 + i, 7)
    k.mast(5, 0, 433.5, 1.0, 45.5, 5)


def tour8(k, p, s):
    """A pile of six-sided shafts, like basalt: the middle one the highest, those round it lower and lower, each cut
    aslant and open to the sky, light in its mouth."""
    foot(k, 520, s, 64.5, 58, 55, near=60)
    r = random.Random(s + 4)
    step, cells_ = 17.6, []
    for a in range(-3, 4):
        for b in range(-3, 4):
            c = max(abs(a), abs(b), abs(a + b))
            x, y = step * (a + b / 2), step * b * 0.8660254
            if c > 3 or c == 3 and (a + 2 * b) % 3 == 0:
                continue
            h = {0: 474, 1: 380, 2: 236, 3: 118}[c] + {0: 0, 1: 54, 2: 58, 3: 32}[c] * math.cos(math.atan2(y, x) - 1.1 - 0.5 * c) + r.uniform(-14, 14) * (c > 0)
            cells_.append((c, x, y, h))
    if k.far:
        with k.heap("body"):
            for q, h in ((54, 104), (39.5, 262), (23.5, 424), (9.5, 470)):
                k.loft([(ring(0, 0, q, 6, PI / 6), 54), (ring(0, 0, q * 0.92, 6, PI / 6), h)], PIERS if h > 300 else BANDS, ROOF)
        return k.mast(0, 0, 469, 1.0, 50)
    for i, (c, x, y, h) in enumerate(cells_):
        q0, q1 = 9.6, 8.3 - 0.4 * (c == 0)
        a, b = ring(x, y, q0, 6, PI / 6), ring(x, y, q1, 6, PI / 6)
        away = math.atan2(y, x) if c else 2.4
        slope = 0.62
        head = [(u, v, h - slope * ((u - x) * math.cos(away) + (v - y) * math.sin(away))) for u, v in b]
        n = 6
        inner = [(lerp(u, x, 0.2), lerp(v, y, 0.2), w) for u, v, w in head]
        floor = [(u, v, h - 11) for u, v, _ in inner]
        v = [(*u, 54) for u in a] + head
        blind = (i + c) % 3 == 0
        f = [(tuple(reversed(range(n))), TRIM, 0, None)] + [((j, (j + 1) % n, n + (j + 1) % n, n + j), PIERS if blind else BANDS, 0, None) for j in range(n)]
        if k.near:
            v += inner + floor
            f += [((n + j, n + (j + 1) % n, 2 * n + (j + 1) % n, 2 * n + j), STONE, 0, None) for j in range(n)]
            f += [((2 * n + j, 2 * n + (j + 1) % n, 3 * n + (j + 1) % n, 3 * n + j), STONE, 0, None) for j in range(n)] + [(tuple(range(3 * n, 4 * n)), LAMP, 0, None)]
        else:
            f.append((tuple(range(n, 2 * n)), ROOF, 0, None))
        with k.heap("add"):
            k.put(v, f)
        # Its sides that look out, over the roofs of the next ones.
        for j in range(6):
            t = PI / 6 + (j + 0.5) * TAU / 6
            nx, ny = x + step * math.cos(t), y + step * math.sin(t)
            low = max([g for _, u, w, g in cells_ if math.hypot(u - nx, w - ny) < 2] or [55.0]) + 2
            top = min(head[j][2], head[(j + 1) % 6][2]) - 3
            if top - low < 14 or not k.near:
                continue
            m = [scaled_to(a, b, (z - 54) / (h - 54)) for z in (low, top)]
            q = on(m[0], m[1], low, top, j)
            if blind:
                rooms(k, q, max(1, int((top - low) / 60)), s + i + j, (6, 8), 1.6)
            else:
                lattice(k, q, 1, 12.5, 1.9, 1.5, 1 if (i + j) % 2 else 2, s + i + 7 * j, 0, 3.2)
    if k.near:
        rim(k, (-57.5, 57.5, -57.5, 57.5), 55, 1.5, 1.0)
        for i, (x, y) in enumerate(((-46, -47), (46, -47), (47, 46), (-47, 46))):
            roofs(k, (x - 9, x + 9, y - 9, y + 9), 55, 9, s + i, 6)
    k.mast(0, 0, 460, 1.0, 59, 5)


def tour9(k, p, s):
    """A stack of great square trays, each smaller than the one below and turned a little further on it: the corners
    left free are gardens, that wind up the tower."""
    foot(k, 360, s, 89.5, 80, 54, near=70, count=5)
    n, z = 9, 54.0
    for i in range(n):
        q, h = lerp(57, 15.5, (i / (n - 1)) ** 0.9), 30.5 - 0.6 * i
        turn = 0.10 + i * 0.165
        if k.far:
            if i % 2 == 0:
                o = [square(0, 0, 2 * f) for f in (q, q * 0.9)]
                with k.at(turn=turn), k.heap("body"):
                    k.loft([(o[0], z - 1), (o[1], min(z + 2 * h, 326))], BANDS, ROOF)
            z += h
            continue
        with k.at(turn=turn):
            # A dark storey set back, blades in it; the tray over it.
            g = 6.0
            k.box(-q + 7, q - 7, -q + 7, q - 7, z - 0.5, z + g + 0.5, BANDS)
            a, b = square(0, 0, 2 * q), square(0, 0, 2 * q - 2.4)
            tier(k, a, z + g, b, z + h, (13, 12, 11, 10)[min(i // 2, 3)], 12, 3.2, 2 if i < 5 else 1, s + 5 * i, cap=3.2, middle=2, most=4.4)
            if k.near:
                with laid(k):
                    m = max(2, round(q / 9))
                    for t in range(4):
                        with k.at(turn=t * PI / 2):
                            for j in range(m):
                                x = lerp(-q + 3, q - 3, j / (m - 1))
                                k.box(x - 0.8, x + 0.8, -q + 1.2, -q + 8, z - 0.2, z + g + 0.4, STONE)
                            if i % 2 == t % 2:
                                k.box(-q + 6, q - 6, -q + 6.4, -q + 7.2, z + g - 1.2, z + g - 0.4, LAMP)
                r_ = lerp(57, 15.5, ((i + 1) / (n - 1)) ** 0.9) if i < n - 1 else 9
                # What the next leaves free: its four corners, and the ledge before them.
                e = q - 1.2
                for t in range(4):
                    with k.at(turn=t * PI / 2):
                        w = e - r_ * 0.84
                        if w > 5:
                            if (t + i) % 3 == 0:
                                cannons(k, [(e - w * 0.36, e - w * 0.36, min(3.4, w * 0.24))], z + h + 0.4, 9, PI / 4)
                                bed(k, (e - 2.2 * w, e - w * 0.8, e - w * 0.42, e - 1.4), z + h + 0.4, 1.3)
                            else:
                                bed(k, (e - w * 0.8, e - 1.4, e - w * 0.8, e - 1.4), z + h + 0.4, 1.3)
                                bed(k, (e - 1.9 * w, e - w * 0.95, e - w * 0.36, e - 1.4), z + h + 0.4, 1.1)
                rim(k, (-e, e, -e, e), z + h + 0.4, 1.4, 0.8)
        z += h
    # Its head: a well of light between four walls that climb on, one after the other.
    if k.far:
        return k.mast(0, 0, 324, 1.2, 35)
    with k.at(turn=0.10 + (n - 1) * 0.165):
        k.box(-5, 5, -5, 5, z - 0.5, z + 5, BANDS, LAMP)
        for i, h in enumerate((26, 19, 13, 9)):
            blade(k, [(4.4, z - 0.2), (9.5, z - 0.2), (7.2, z + h), (4.4, z + h)], 9.6 - 0.4 * i, i * PI / 2)
        k.mast(0, 0, z + 4, 0.9, 355 - z, 5)


def spur(k, x0, x1, y0, y1, z, h, n, s, fine=3.0, flanks=True):
    """A ridge of flats that comes down in steps toward -y: along its flanks a pilaster under every step, like pipes;
    over the steps, trays. y1: where its back is; h: its height there; fine: how much
    narrower each side is there; flanks: or something stands against them."""
    m = k.by(n, max(2, n // 3), 1)
    for i in range(m):
        t, u = i / m, (i + 1) / m
        top, y = lerp(z, h, u ** 0.92), lerp(y0, y1, t ** 1.12) if i else y0
        g = fine * t
        a = rect(x0 + g, x1 - g, y, y1)
        if k.far:
            # (One wedge does.)
            with k.heap("body"):
                return k.loft([(a, z - 1), (rect(x0 + fine, x1 - fine, lerp(y0, y1, 0.72), y1), h)], BANDS, DECK, TRIM)
        with k.heap("add"):
            k.prism(a, z - 0.6, top, BANDS, DECK, TRIM)
        with laid(k):
            for x in (x0 + g, x1 - g):
                k.box(x - 1.5, x + 1.5, y - 1.2, y + 1.6, z - 0.4, top + 2.2, STONE)
            if not k.near:
                continue
            k.box(x0 + g + 0.8, x1 - g - 0.8, y - 1.4, y + 0.7, top - 2.4, top + 1.5, STONE, DECK)
            c = max(1, round((x1 - x0 - 2 * g) / 9))
            low = lerp(z, h, t ** 0.92) if i else z
            for j in range(1, c):
                x = lerp(x0 + g, x1 - g, j / c)
                k.box(x - 0.5, x + 0.5, y - 1.1, y + 0.5, low - 0.2, top - 2.2, STONE)
            if top - low > 13:
                k.box(x0 + g + 1, x1 - g - 1, y - 0.8, y + 0.4, (low + top) / 2 - 0.5, (low + top) / 2 + 0.5, STONE)
            if i % 2 and i < m - 1:
                e = lerp(y0, y1, u ** 1.12)
                if e - y > 5:
                    bed(k, (x0 + g + 3, lerp(x0, x1, 0.62), y + 1.5, e - 2.2), top, 1.0)
            # Along both flanks: a floor that goes out, a room or two.
            if i % 2 == 0 and flanks:
                for q in (x0 + g, x1 - g):
                    k.box(q - 0.9, q + 0.9, y + 1, y1 - 0.5, top - 3.4, top - 2.2, STONE)
            if y1 - y > 16 and flanks:
                for g_, (a_, b_) in ((-1, ((x0 + g, y1), (x0 + g, y))), (1, ((x1 - g, y), (x1 - g, y1)))):
                    l = y1 - y
                    x = l * (0.12 + 0.34 * ((i * 2 + (g_ > 0)) % 3) / 2)
                    x = x if g_ > 0 else l - x - 8
                    with k.wall(a_, b_):
                        thrown(k, x, x + 8, max(z + 2, top - 17), top - 5.5, 1.6 + 0.8 * (i % 2), root=-1.4)


def tour10(k, p, s):
    """A star of five ridges of flats about one tower: each comes down to the crust in steps, none as high or as long
    as another; gardens lie between them."""
    foot(k, 320, s, 99.6, 90, 40, near=88, count=5)
    ridges = ((86, 208, 13), (68, 122, 8), (87, 164, 11), (64, 92, 6), (80, 142, 9))
    for i, (reach, h, n) in enumerate(ridges):
        with k.at(turn=i * TAU / 5 + 0.35):
            spur(k, -17, 17, -reach, -9, 40, h, n, s + i, 5.0)
            if k.near:
                # Between this one and the next: a court.
                with k.at(turn=TAU / 10):
                    if i % 2 == 0:
                        basin(k, soft(0, -58, 18, 30, 5, 2), 40, 1.0, 1.4, 0.4)
                    else:
                        cannons(k, [(-6, -46, 3.4), (5, -52, 3.0), (-2, -62, 2.6)], 40, 12, -PI / 2)
                    for x, y in ((-9, -78), (4, -78), (-14, -66)):
                        bed(k, (x, x + 9, y, y + 7), 40, 1.6)
    n = 5
    z = 40.0
    turn = 0.35 - PI / 2 + PI / 5
    for i, (r0, r1, h) in enumerate(((27, 25, 118), (23.5, 21, 196), (18, 15.6, 254), (12.4, 10.6, 288))):
        if k.far and i < 2:
            z = 40.0
            continue
        tier(k, ring(0, 0, r0, n, turn), z, ring(0, 0, r1, n, turn), h, 9, 12, 2.4, 3, s + 50 + i)
        if k.near and i < 3:
            for j in range(5):
                t = turn + (j + 0.5) * TAU / 5
                cannon(k, (r1 - 6.4) * math.cos(t), (r1 - 6.4) * math.sin(t), 1.9, h + 0.4, 7, t, 9)
        z = h
    pipes(k, 0, 0, 9, 8, 287, 304, turn, 0.86)
    k.mast(0, 0, 297, 0.6, 22.5, 5)


# ---- As wide as three or four blocks ----

def quarters(k, tall, s, off, half, top, z=56.0, near=40.0, count=4, least=16.0):
    """Four plots, two streets that cross between them, down to the abyss. From afar one foot does."""
    if k.far:
        w = off + half
        with k.heap("body"):
            return k.loft([(square(0, 0, 2 * w - 9), -0.35 * tall), (square(0, 0, 2 * w - 9), 0), (square(0, 0, 2 * (off + top)), z)], [UNDER, BANDS], ROOF, TRIM)
    for n, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        # (Its sides on the streets inside stay plain.)
        foot(k, tall, s + 7 * n, half, top, z, (x * off, y * off), near, count, ((0, 3), (0, 1), (1, 2), (2, 3))[n], least, False)
    # (Far down they are one.)
    w = off + half - 9
    with k.heap("body"):
        k.box(-w, w, -w, w, -0.35 * tall + 0.4, 4 - 0.33 * tall, UNDER, DECK)
    if k.near:
        with laid(k):
            for n in range(4):
                with k.at(turn=n * PI / 2):
                    for r, h in ((0.35, -9), (0.72, 12), (0.55, 34)):
                        w = off - top + 6
                        k.box(-w, w, r * (off + top) - 4, r * (off + top) + 4, h, h + 1.4, STONE, DECK)
                        k.box(-w, w, r * (off + top) - 0.4, r * (off + top) + 0.4, h - 0.5, h + 0.2, LAMP)


def large1(k, p, s):
    """Four quarters piled up about a crossing: each on its plot, in stepped bodies that lean toward the others; high
    over the streets they close into one tower, and the light of the crossing shows from the four sides."""
    quarters(k, 620, s, 66.5, 62.5, 56, 56, 53, 4)
    goes = ((156, 262, 372), (126, 214, 306), (172, 300, 436), (140, 238, 336))
    if k.far:
        with k.heap("body"):
            for n, hs in enumerate(goes):
                with k.at(turn=n * PI / 2):
                    k.loft([(rect(12, 116, 12, 116), 55), (rect(12, 106, 12, 106), hs[0])], BANDS, ROOF)
                    k.loft([(rect(12, 88, 12, 88), hs[0] - 1), (rect(12, 64, 12, 64), (hs[1] + hs[2]) / 2)], BANDS, ROOF)
            k.loft([(square(0, 0, 84), 236), (square(0, 0, 58), 456)], BANDS, ROOF)
            k.loft([(square(0, 0, 40), 455), (square(0, 0, 22), 590)], BANDS, ROOF)
        return k.mast(0, 0, 589, 1.6, 30)
    for n, hs in enumerate(goes):
        with k.at(turn=n * PI / 2):
            z, c = 55.6, 12.0
            for i, h in enumerate(hs):
                e0, e1 = (117, 91, 67)[i], (109, 84, 61)[i]
                a, b = rect(c, e0, c, e0), rect(c, e1, c, e1)
                tier(k, a, z, b, h, (15, 13, 12)[i], (17, 16, 15)[i], (4.2, 3.6, 3.0)[i], 2, s + 9 * n + i, blind=((2,), (1,), ())[(n + i) % 3], bare=(0, 3) if i == 2 else (), plain=(0, 3), cap=5, middle=2, most=5.4)
                nxt = (91, 67, 46)[i]
                if k.near:
                    # Its ledge, in an L about the next one.
                    roofs(k, (c + 2, e1 - 3, nxt + 2.5, e1 - 2.5), h + 0.4, 22 - 3 * i, s + 20 + 3 * n + i, 7)
                    if i == 0:
                        roofs(k, (nxt + 2.5, e1 - 2.5, c + 2, nxt), h + 0.4, 21, s + 40 + 3 * n, 7)
                    else:
                        bed(k, (nxt + 4, e1 - 3, c + 4, lerp(c, nxt, 0.55)), h + 0.4, 1.4)
                    rim(k, (c, e1, c, e1), h + 0.4, 1.8, 1.0)
                z = h
            # A buttress up the outer corner, set aslant.
            blade(k, [(140, 55.2), (166, 55.2), (156.5, hs[0] - 14), (156.5, hs[0] + 8), (150, hs[0] + 8), (121, hs[0] - 1), (121, hs[1] + 6), (113, hs[1] + 6), (112, 55.2)], 4.2, PI / 4)
            # Over the street: bridges, a line of light on each side of it.
            for i, z in enumerate((92, 138, 186)[: k.by(3, 1, 0)]):
                y = (88, 50, 28)[i] - 6 * (n % 2)
                with laid(k):
                    k.box(-13.5, 13.5, y - 7 + i, y + 7 - i, z, z + 11, BANDS, ROOF)
                    k.box(-13.2, 13.2, y - 7.8 + i, y + 7.8 - i, z - 1.6, z + 1.0, STONE)
                    k.box(-13.2, 13.2, y - 7.8 + i, y + 7.8 - i, z + 10, z + 12, STONE, ROOF)
            for g in (-1, 1):
                lit(k, (g * 11.6, 40, 60), (g * 11.6, 40, 226), 0.7)
    # Where they meet: a floor of coffers over the crossing, and the tower.
    with k.heap("add"):
        k.loft([(square(0, 0, 60), 226), (square(0, 0, 92), 240), (square(0, 0, 92), 250)], [PLATES, STONE], ROOF, PLATES)
        k.box(-8, 8, -8, 8, 224.5, 227, LAMP)
    pipes(k, 0, 0, 13, 15, -10, 228, 0.4, 0.9)
    z = 250
    for i, (q0, q1, h, cut) in enumerate(((46, 41, 352, 0), (36, 31, 448, 9), (25, 21, 530, 7), (15, 12, 588, 0))):
        def o(q):
            return square(0, 0, 2 * q) if not cut else soft(0, 0, 2 * q, 2 * q, cut * q / q0, 1)
        n = 4 if not cut else 8
        tier(k, o(q0), z, o(q1), h, (13, 11, 10, 8)[i], (16, 15, 14, 13)[i], (3.6, 3.2, 2.8, 2.2)[i], 3, s + 70 + i, blind=(1, 3, 5, 7) if n == 8 else (), cap=4.5, middle=2 if n == 4 else 0)
        if k.near and i < 3:
            m = (36, 25, 15)[i]
            for j in range(4):
                with k.at(turn=j * PI / 2):
                    if (i + j) % 2:
                        cannons(k, [(x, -(q1 + m) / 2, min(2.8, (q1 - m) * 0.36)) for x in (-m * 0.6, 0, m * 0.6)], h + 0.4, 9, -PI / 2)
                    else:
                        bed(k, (-m * 0.8, m * 0.8, -q1 + 1.6, -m - 1.4), h + 0.4, 1.2)
        z = h
    for n in range(4):
        blade(k, [(6, 587), (13.4, 587), (11, 602 + 3 * n), (6, 602 + 3 * n)], 2.6, n * PI / 2)
    k.mast(0, 0, 587.5, 1.2, 32, 5)


def large2(k, p, s):
    """A walled quarter: four keeps at the corners, none as high as another, ranges of flats between them that come down
    in steps to one court; the streets go in by four gates and cross in it, about a tower of lifts."""
    quarters(k, 460, s, 77.5, 71.5, 66, 56, 66, 5)
    keeps = ((214, 344, 440), (156, 214, 254), (182, 266, 326), (140, 186))
    walls = (150, 112, 132, 100)
    if k.far:
        with k.heap("body"):
            for n, hs in enumerate(keeps):
                with k.at(turn=n * PI / 2):
                    k.loft([(square(99, 99, 82), 55), (square(98, 98, 72), hs[0])], BANDS, ROOF)
                    k.loft([(square(97, 97, 60), hs[0] - 1), (square(96, 96, 36), hs[-1] + 12)], BANDS, ROOF)
                    k.loft([(rect(-64, 64, 62, 137), 55), (rect(-64, 64, 100, 130), walls[n])], BANDS, ROOF)
        return pipes(k, 0, 0, 20, 20, 50, 236)
    for n, hs in enumerate(keeps):
        with k.at(turn=n * PI / 2):
            z = 55.6
            for i, h in enumerate(hs):
                q0, q1, c0, c1 = (41, 31, 21)[i], (36.5, 27, 17.5)[i], (99, 98, 97)[i], (98.5, 97.5, 96.5)[i]
                tier(k, square(c0, c0, 2 * q0), z, square(c1, c1, 2 * q1), h, (16, 13, 11)[i], (20, 17, 15)[i], (4.0, 3.4, 2.6)[i], 2, s + 9 * n + i, blind=((1,), (2,), (0,))[(n + i) % 3] if i < 2 else (), plain=(0, 3) if i == 0 else (), cap=5)
                if k.near:
                    m = (31, 21, 9)[i]
                    if i < len(hs) - 1:
                        skirt(k, (c1 - q1, c1 + q1, c1 - q1, c1 + q1), (c1 - m, c1 + m, c1 - m, c1 + m), h + 0.4, 17, s + 30 + 5 * n + i, 6)
                    else:
                        # Before its head, cannons.
                        cannons(k, [(c1 + q1 * 0.42 * (j - 1), c1 - q1 * 0.6, 3.2) for j in range(3)], h + 0.4, 10, -PI / 2)
                    rim(k, (c1 - q1, c1 + q1, c1 - q1, c1 + q1), h + 0.4, 1.7, 1.0)
                if i == len(hs) - 1:
                    g = (c1 - q1 * 0.6, c1 + q1 * 0.6, c1 - q1 * 0.2, c1 + q1 * 0.7)
                    tier(k, rect(*g), h, rect(g[0] + 1, g[1] - 1, g[2] + 1, g[3] - 1), h + 15 - 3 * (n % 2), 8, 7.5, 1.6, 0, s + 33, cap=2, middle=0)
                z = h
            # A buttress up its outer corner.
            c = 98 * 1.4142
            blade(k, [(c + 40, 55.2), (c + 66, 55.2), (c + 56, hs[0] - 10), (c + 53.5, hs[0] + 9), (c + 44, hs[0] + 9)], 4.6, PI / 4)
            pipes(k, 97, 62 if n % 2 else 134, 13, 11, 50, (hs[0] + hs[1]) / 2, 0, 0.88)
            # The ranges on either side of the gate, stepping down to the court.
            for x0, x1, j in ((-60, -14, 0), (14, 60, 1)):
                h = walls[n] - 9 * j
                spur(k, x0, x1, 60, 131, 56, h, (5, 4, 4, 4)[n], s + 50 + 2 * n + j, 0.0, False)
                lattice(k, ((x1, 131, 56), (x0, 131, 56), (x0, 131, h - 1), (x1, 131, h - 1)), 4, 14, 4.4, 2.0, 2, s + 60 + 2 * n + j, 2, 6)
                with laid(k):
                    k.box(x0 - 0.4, x1 + 0.4, 127, 134.2, h - 3, h + 1.8, STONE, ROOF)
            # The gate: a street of rooms over the street.
            g = rect(-18, 18, 96, 128)
            tier(k, g, 98, scaled(g, 0.98, (0, 112)), walls[n] + 10, 12, 13, 3.0, 3, s + 80 + n, bare=(1, 3), cap=4)
            with laid(k):
                k.box(-13.4, 13.4, 98, 126, 96, 97.6, STONE)
                if k.near:
                    k.box(-1, 1, 99, 125, 95.2, 96.2, LAMP)
                    # In the court: beds, seats, a stair down to the crossing.
                    k.box(15, 56, 15, 17.4, 55, 57.6, STONE, DECK)
                    for i in range(5):
                        k.box(34 + 5 * i, 54.5 - 0.3 * i, 34 + 5 * i, 54.5 - 0.3 * i, 55.5 + 0.1 * i, 58 + 1.8 * i, STONE, DECK)
            if k.near:
                basin(k, soft(25, 25, 13, 13, 4, 2), 56, 0.9, 1.2, 0.3)
                bed(k, (19, 31, 37, 54), 56, 1.4)
                bed(k, (37, 54, 19, 31), 56, 1.4)
            tie(k, (0, 9), (0, 64), (84, 74, 80, 70)[n], 7, 8)
    pipes(k, 0, 0, 20, 21, -152, 236, 0.4, 0.8)
    ledges(k, 12, 10.6, 66, 200, 33, k.by(16, 8, 5), 3.4)
    k.mast(0, 0, 221, 1.0, 45, 5)


def large3(k, p, s):
    """Three quarters in an L: at the corner a tower in five goes, on either side of it a long hill of flats that comes
    down to the crust, a street through under each; in the angle a low square with a hall and water, in the sun."""
    off = 70.0
    quarters(k, 820, s, off, 65.5, 60.5, 56, 62, 4, 15)
    heads = (((-71, -71), 53, 48, 236), ((-68, -68), 42, 38, 392), ((-66, -66), 32, 28.5, 536), ((-65, -65), 22.5, 20, 656), ((-65, -65), 14, 11.5, 742))
    if k.far:
        with k.heap("body"):
            for (c, q0, q1, h), z in zip(heads[:4], (55, 55, 380, 530)):
                k.loft([(square(*c, 2 * q0), z), (square(*c, 2 * q1), h)], BANDS, ROOF)
            k.loft([(square(-65, -65, 28), 655), (square(-65, -65, 20), 760)], PIERS, ROOF)
            k.loft([(rect(-30, 131, -112, -30), 55), (rect(-30, 6, -105, -36), 296)], BANDS, ROOF)
            k.loft([(rect(-112, -30, -30, 131), 55), (rect(-105, -36, -30, -4), 214)], BANDS, ROOF)
        return k.mast(-65, -65, 759, 1.8, 60)
    z = 55.6
    for i, (c, q0, q1, h) in enumerate(heads):
        d = heads[i + 1][0] if i < 4 else c
        e = tuple(lerp(x, y, 0.3) for x, y in zip(c, d))
        tier(k, square(*c, 2 * q0), z, square(*e, 2 * q1), h, (15, 13, 11.5, 10, 9)[i], (17, 16, 15, 14, 13)[i], (4.4, 3.8, 3.4, 2.8, 2.2)[i], (5, 5, 5, 4, 3)[i], s + 7 * i, blind=((3,), (0,), (3,), (), ())[i], cap=5)
        if k.near and i < 4:
            m = heads[i + 1][1]
            skirt(k, (e[0] - q1, e[0] + q1, e[1] - q1, e[1] + q1), (d[0] - m, d[0] + m, d[1] - m, d[1] + m), h + 0.4, 12, s + 60 + i, 6)
            rim(k, (e[0] - q1, e[0] + q1, e[1] - q1, e[1] + q1), h + 0.4, 1.7, 1.0)
        z = h
    # Buttresses at its outer corner, one over the other; blades at its head.
    for i in range(3):
        c, q0, q1, h = heads[i]
        z0 = (55.2, 236, 392)[i]
        for g in (-1, 1):
            blade(k, [(q0 * 0.6, z0), (q0 + 9 - 2 * i, z0), (q1 + 3, h - 24), (q1 + 1.4, h + 8), (q1 * 0.6, h + 8)], 3.4 - 0.5 * i, PI, (c[0], c[1] + g * q1 * 0.42))
    for n in range(4):
        blade(k, [(5, 741), (12.8, 741), (10, 758 + 7 * n), (5, 758 + 7 * n)], 2.8, n * PI / 2, (-65, -65))
    k.mast(-65, -65, 741.5, 1.4, 78, 5)
    # The two hills, and over the street at the root of each a gate.
    for i, (turn, x, y, h, n, over) in enumerate(((PI / 2, 0, -71, 262, 9, 312), (PI, -71, 0, 184, 7, 236))):
        with k.at(x, y, 0, turn):
            spur(k, -42, 42, -131, -12, 56, h, n, s + 80 + i, 6.0)
            g = rect(-34, 34, -26, 30)
            tier(k, g, 118, scaled(g, 0.95, (0, 0)), over, 13, 15, 3.4, 5, s + 90 + i, bare=(2,), cap=4.5)
            if k.near:
                roofs(k, (-30, 30, -23, -4), over + 0.4, 11, s + 92 + i, 6)
            with laid(k):
                k.box(-33, 33, -11.8, 11.8, 115.5, 117.5, STONE)
                for g in (-24, 0, 24) if k.near else ():
                    k.box(g - 0.6, g + 0.6, -11, 11, 114.7, 115.8, LAMP)
            pipes(k, 45, -3, 12, 14, 0, over + 42, 0, 0.86)
    # The low square.
    with k.at(70, 70):
        if k.near:
            basin(k, rect(-44, 8, -44, -16), 56, 1.0, 1.6, 0.4)
            with laid(k):
                for i in range(4):
                    k.box(-40 + 12 * i, -33 + 12 * i, -40 + 5 * (i % 2), -34 + 5 * (i % 2), 55.5, 57.6, STONE, DECK)
        for i in range(k.by(4, 2, 0)):
            q = 4 / k.by(4, 2, 1)
            with k.heap("add"):
                k.box(-46 + 7 * i * q, 50 - 7 * i * q, -8 + 6 * i * q, 50 - 6 * i * q, 55, 55 + 4.6 * (i + 1) * q, BANDS if i % 2 else STONE, DECK)
        cannons(k, [(-18 + 13 * i, 14 + 13 * j, 4.2) for i in range(4) for j in range(2)], 73.4, 11, -2.2)
        if k.near:
            roofs(k, (16, 50, -48, -14), 56, 13, s + 98, 8)


def large4(k, p, s):
    """Four legs, a quarter each, that rise from their plots and bend to one another over the crossing of two streets;
    where they meet they are one tower, and each lets go of it in its turn, the core alone goes to the end."""
    quarters(k, 1000, s, 61, 58.5, 53, 56, 48, 4)
    way = ((74, 37, 56), (59.5, 30.5, 142), (47.5, 25.5, 234), (38.5, 21.8, 330), (32.5, 19, 424))
    ends = (560, 734, 652, 812)
    core = ((23, 424), (19.5, 640), (15.5, 860))
    if k.far:
        with k.heap("body"):
            for n in range(4):
                with k.at(turn=n * PI / 2):
                    k.loft([(square(c, c, 2 * q), z - (z < 60)) for c, q, z in (way[0], way[2], way[4])], BANDS, ROOF)
            # (Its shape as a whole: the legs' ends are drawn as steps.)
            for a, b, z, h in ((87, 74, 423, 600), (62, 56, 599, 720), (44, 34, 719, 860), (22, 14, 859, 934)):
                k.loft([(square(0, 0, a), z), (square(0, 0, b), h)], BANDS if a > 30 else PIERS, ROOF)
        return k.mast(0, 0, 933, 1.8, 66)
    for n in range(4):
        with k.at(turn=n * PI / 2):
            for i, ((c0, q0, z0), (c1, q1, z1)) in enumerate(zip(way, way[1:])):
                tier(k, square(c0, c0, 2 * q0), z0 - 0.4 * (i == 0), square(c1, c1, 2 * q1), z1, (15, 13, 12, 11)[i], (20, 19, 18, 17)[i], (4.4, 3.8, 3.2, 2.8)[i], 2, s + 8 * n + i, blind=(1,) if (n + i) % 2 else (2,), bare=(0, 3) if i == 3 else (), plain=(0, 3), cap=5, middle=2 if i % 2 == 0 else 0)
            # Its keel, along the curve.
            o = [(1.4142 * (c + q) + 4.5 - i, z) for i, (c, q, z) in enumerate(way)]
            blade(k, [(1.4142 * 74, 55.2)] + [(o[0][0], 55.2)] + o[1:4] + [(o[4][0], 436), (o[4][0] - 9, 436), (1.4142 * 38.5, 330), (1.4142 * 47.5, 234), (1.4142 * 59.5, 142)], 4.4, PI / 4)
            # What it is above the knot.
            z, h = 424, ends[n]
            m = max(1, round((h - z) / 170))
            f = lambda t: square(lerp(29, 23, t), lerp(29, 23, t), 2 * lerp(16.5, 12.0, t))
            for i in range(m):
                tier(k, f(i / m), lerp(z, h, i / m), f((i + 1) / m), lerp(z, h, (i + 1) / m), 11, 17, 2.8, 3, s + 40 + 4 * n + i, bare=(0, 3), cap=4)
            if k.near:
                cannons(k, [(18, 28, 2.8), (28, 28, 2.8), (28, 18, 2.8)], h + 0.4, 10, PI / 4)
                rim(k, (11.4, 34.6, 11.4, 34.6), h + 0.4, 1.6, 0.9)
            # From leg to leg: streets in the air, shorter and shorter.
            for i, (z, w, t) in enumerate(((150, 17, 18), (252, 14, 15), (344, 12, 30))):
                e = next(lerp(a[0] - a[1], b[0] - b[1], (z - a[2]) / (b[2] - a[2])) for a, b in zip(way, way[1:]) if z <= b[2]) + 2.5
                y = next(lerp(a[0], b[0], (z - a[2]) / (b[2] - a[2])) for a, b in zip(way, way[1:]) if z <= b[2])
                tier(k, rect(-e, e, y - w, y + w * 0.7), z, rect(-e, e, y - w + 1, y + w * 0.7 - 1), z + t, 14, 9, 2.6, 0, s + 60 + 3 * n + i, bare=(1, 3), cap=2.6, middle=0)
                with laid(k):
                    k.box(-e, e, y - w - 0.5, y + w * 0.7 + 0.5, z - 1.6, z + 1.0, STONE)
                    if k.near:
                        k.box(-e, e, y - 0.7, y + 0.7, z - 2.3, z - 1.4, LAMP)
    # The knot, and the core that goes on.
    tier(k, square(0, 0, 58), 336, square(0, 0, 50), 430, 11, 15, 2.6, 0, s + 80, bare=(0, 1, 2, 3), cap=0, middle=0)
    for i, ((q0, z0), (q1, z1)) in enumerate(zip(core, core[1:])):
        tier(k, square(0, 0, 2 * q0), z0, square(0, 0, 2 * q1), z1, 10, 15, 2.4, 4, s + 90 + i, cap=4)
    tier(k, square(0, 0, 22), 860, square(0, 0, 17), 918, 8, 13, 2.0, 3, s + 95)
    for n in range(4):
        blade(k, [(5, 859), (15, 859), (12, 886 + 14 * n), (9.4, 892 + 14 * n), (5, 892 + 14 * n)], 3.0, n * PI / 2)
    pipes(k, 0, 0, 15, 17, -60, 338, 0.4, 0.86)
    ledges(k, 9.2, 8.0, 76, 316, 60, k.by(12, 7, 5), 3.2)
    k.mast(0, 0, 917.5, 1.7, 82, 6)
