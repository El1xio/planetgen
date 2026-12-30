"""The mason's tools, in Blender: closed solids in metres (x, y the plan, z up), laid in a frame that can be
moved and turned, on five heaps: body - cut + add - carve + last. finish.py makes one shell of them. Faces
carry their matter (30 on), a flag (0 flat, 1 round, 2 a planed edge) and, when round, their own uv."""
import math
import random
import sys
from contextlib import contextmanager
from mathutils import Matrix, Vector

PIERS, PLATES, STONE, BANDS, ROOF, DECK, SHELL, TRIM, MACHINE, UNDER, HULL, LAMP, ENGINE, WATER = range(30, 44)
TILE = dict(zip(range(30, 44), (24, 32, 32, 24, 48, 24, 40, 8, 16, 32, 8, 8, 8, 24)))
STOREYS = {PIERS, PLATES, STONE, BANDS, UNDER}  # matters whose v is a height
PI, TAU = math.pi, math.tau


# Outlines, counter-clockwise from above.
def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def square(cx, cy, w, d=None):
    d = w if d is None else d
    return rect(cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2)


def oval(cx, cy, rx, ry, n, a=0.0):
    return [(cx + rx * math.cos(a + TAU * k / n), cy + ry * math.sin(a + TAU * k / n)) for k in range(n)]


def ring(cx, cy, r, n, a=0.0):
    return oval(cx, cy, r, r, n, a)


def soft(cx, cy, w, d, r, k):
    """A rectangle with cut (k = 1) or rounded corners."""
    out = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        c = (cx + sx * (w / 2 - r), cy + sy * (d / 2 - r))
        out += [(c[0] + r * math.cos((q + j / k) * PI / 2), c[1] + r * math.sin((q + j / k) * PI / 2)) for j in range(k + 1)]
    return out


def grown(p, d):
    """A convex outline moved outward."""
    n, out = len(p), []

    def side(k):
        (ax, ay), (bx, by) = p[k % n], p[(k + 1) % n]
        l = math.hypot(bx - ax, by - ay) or 1.0
        return ((by - ay) / l, (ax - bx) / l)
    for k in range(n):
        a, b = side(k - 1), side(k)
        mx, my = a[0] + b[0], a[1] + b[1]
        s = 2 * d / max(mx * mx + my * my, 0.35)
        out.append((p[k][0] + mx * s, p[k][1] + my * s))
    return out


def facet(o, c):
    """A convex outline with its corners planed by `c` metres, and the flags of its sides."""
    out, n = [], len(o)
    for k in range(n):
        p, a, b = o[k], o[k - 1], o[(k + 1) % n]
        for q in (a, b):
            l = math.dist(p, q)
            t = min(c / l, 0.3)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out, [2, 0] * n


def turned(o, a, c=(0.0, 0.0)):
    s, t = math.sin(a), math.cos(a)
    return [(c[0] + (x - c[0]) * t - (y - c[1]) * s, c[1] + (x - c[0]) * s + (y - c[1]) * t) for x, y in o]


def curve(path, n):
    """A smooth way through points (of any size), in n steps of about equal length."""
    m = len(path)
    out, marks = [], [0.0]
    for a, b in zip(path, path[1:]):
        marks.append(marks[-1] + math.dist(a[:3], b[:3]))
    for i in range(n + 1):
        d = marks[-1] * i / n
        j = max(1, next((q for q in range(1, m) if marks[q] >= d - 1e-6), m - 1))
        t = (d - marks[j - 1]) / (marks[j] - marks[j - 1])
        p = [path[max(j - 2, 0)], path[j - 1], path[j], path[min(j + 1, m - 1)]]
        out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d_) * t * t + (3 * b - a - 3 * c + d_) * t ** 3) for a, b, c, d_ in zip(*p)))
    return out


def lerp(a, b, t):
    return a + (b - a) * t


def bent(path, thick, step=0.2, most=1e9):
    """A path and its thicknesses, each elbow turned in a curve (at most `step` radians a side) that lies inside it and
    begins no more than `most` metres before it. Its ends stay."""
    p = [Vector(q) for q in path]
    out, hs = [p[0]], [thick[0]]
    for i in range(1, len(p) - 1):
        a, b = p[i - 1] - p[i], p[i + 1] - p[i]
        n = math.ceil((PI - a.angle(b, PI)) / step)
        if n < 2:
            out.append(p[i])
            hs.append(thick[i])
            continue
        d = min(0.45 * min(a.length, b.length), most)
        s, t = d / a.length, d / b.length
        for j in range(n + 1):
            u = j / n
            out.append(p[i] + a * (s * (1 - u) ** 2) + b * (t * u * u))
            hs.append(thick[i] + (thick[i - 1] - thick[i]) * s * (1 - u) ** 2 + (thick[i + 1] - thick[i]) * t * u * u)
    return out + [p[-1]], hs + [thick[-1]]


class Solid:
    """Points of the world, faces (corners, matter, flag, uv or None), and its box."""
    __slots__ = ("v", "f", "lo", "hi")

    def __init__(self, v, f):
        self.v, self.f = v, f
        # Inside out (drawn from right to left): turned back.
        six = sum(v[c[0]].dot(v[c[i]].cross(v[c[i + 1]])) for c, *_ in f for i in range(1, len(c) - 1))
        if six < 0:
            self.f = [(tuple(reversed(c)), m, g, uv and list(reversed(uv))) for c, m, g, uv in f]
        self.lo = [min(p[k] for p in v) for k in range(3)]
        self.hi = [max(p[k] for p in v) for k in range(3)]

    def meets(self, o, gap=0.02):
        return all(self.lo[k] < o.hi[k] + gap and o.lo[k] < self.hi[k] + gap for k in range(3))


def EMPTY():
    return {"body": [], "cut": [], "add": [], "carve": [], "last": []}


class Mason:
    def __init__(self, lod, seed, style):
        self.style = style
        self.scale = 1.0  # of the hairs' breadths, less for small things
        self.lod, self.near, self.far = lod, lod == 0, lod == 2
        self.round = False  # near, what is round has as many sides as it takes not to see them (sortes.py: ronds)
        self.m = Matrix.Identity(4)
        self.heaps = EMPTY()
        self.into = "add"
        self.parts = []
        self.spent = {}
        self.inlays = []
        self.seed = seed
        self.rnd = random.Random(seed)
        self.slack = random.Random(seed + 1)

    def by(self, near, middle, far):
        return (near, middle, far)[self.lod]

    def sides(self, r, n, part=1.0):
        """How many sides to a round (or part of one) of this radius: its chords leave it by four centimetres at most."""
        return max(n, min(48, math.ceil(part * max(10, PI / math.sqrt(0.08 / max(r, 0.01)))))) if self.round else n

    @contextmanager
    def heap(self, name):
        was, self.into = self.into, name
        yield self
        self.into = was

    @contextmanager
    def part(self, late=False):
        """Something with heaps of its own: what is cut out of it is cut out of nothing else. late: put up
        once the great hollows are cut, as what stands in them must be."""
        was, self.heaps, into = self.heaps, EMPTY(), self.into
        yield self
        self.parts.append(self.heaps)
        self.heaps["late"] = late
        self.heaps, self.into = was, into

    @contextmanager
    def frame(self, m):
        was, self.m = self.m, self.m @ m
        yield self
        self.m = was

    def at(self, x=0.0, y=0.0, z=0.0, turn=0.0):
        return self.frame(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z"))

    def wall(self, a, b):
        """Work on the wall from a to b (left to right from outside): x along it, y up, z out of it."""
        x = Vector((b[0] - a[0], b[1] - a[1], 0.0)).normalized()
        m = Matrix((x, (0, 0, 1), (x.y, -x.x, 0.0))).transposed().to_4x4()
        m.translation = (a[0], a[1], 0.0)
        return self.frame(m)

    def upright(self):
        """On a wall, back to a plan: x along it, y into it, z up."""
        return self.frame(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1))))

    def side(self, n, h=50.0):
        """The four sides of a square: -y, +x, +y, -x."""
        c = rect(-h, h, -h, h)
        return self.wall(c[n], c[(n + 1) % 4])

    def put(self, v, f):
        # (All but the body a hair out of line: solids that touch along an edge or in a plane make bad seams.)
        o = Vector([0.0 if self.into == "body" else self.slack.uniform(-0.012, 0.012) * self.scale for _ in range(3)])
        self.heaps[self.into].append(Solid([self.m @ Vector(p) + o for p in v], f))
        # (Who spends the triangles.)
        q = sys._getframe(1)
        while q.f_code.co_filename == __file__:
            q = q.f_back
        self.spent[q.f_code.co_name] = self.spent.get(q.f_code.co_name, 0) + sum(len(c[0]) - 2 for c in f)

    def matter(self, c, v, wall, top, under):
        """The matter of a flat face, by which way it looks in the world."""
        p = [self.m @ Vector(v[i]) for i in c]
        n = Vector((0, 0, 0))
        for i in range(1, len(p) - 1):
            n += (p[i] - p[0]).cross(p[i + 1] - p[0])
        n.normalize()
        return top if n.z > 0.72 else under if n.z < -0.72 else wall

    def loft(self, rings, mats, top=None, under=None, flags=(0,), edges=None, sides=None):
        """A closed solid through outlines at their heights. mats, flags: one to a band. edges: a flag to
        each side of the outline; sides: a matter to some of them, from the second band up."""
        n = max(len(r[0]) for r in rings)
        bands = len(rings) - 1
        mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
        mats += [mats[-1]] * (bands - len(mats))
        flags = list(flags) + [flags[-1]] * (bands - len(flags))
        v, at = [], []
        for o, z in rings:
            if len(o) == 1:
                at.append([len(v)] * n)
                v.append((*o[0], z))
            else:
                at.append(list(range(len(v), len(v) + n)))
                v += [(x, y, z) for x, y in o]
        f, rise = [], 0.0
        base = (self.m @ Vector((0, 0, 0))).z

        def steps(o):
            return [math.dist(o[k], o[(k + 1) % n]) for k in range(n)] if len(o) > 1 else [0.0] * n
        for j in range(bands):
            sa, sb = steps(rings[j][0]), steps(rings[j + 1][0])
            s = sa if sum(sa) >= sum(sb) else sb
            tall = max(math.dist(v[at[j][k]], v[at[j + 1][k]]) for k in range(n))
            level = abs(rings[j + 1][1] - rings[j][1]) < 0.2 * tall
            tile = TILE[mats[j]]
            grow = round(sum(s) / tile) * tile / sum(s) if n >= 12 and sum(s) > 2 * tile else 1.0
            up = (rings[j][1] + base, rings[j + 1][1] + base) if mats[j] in STOREYS else (rise, rise + tall)
            u = 0.0
            for k in range(n):
                w = u + s[k] * grow
                c = (at[j][k], at[j][(k + 1) % n], at[j + 1][(k + 1) % n], at[j + 1][k])
                uv = [(u, up[0]), (w, up[0]), (w, up[1]), (u, up[1])]
                keep = [i for i in range(4) if c[i] != c[i - 1]]
                flag = max(flags[j], edges[k] if edges else 0)
                if flag == 1 and level and mats[j] != SHELL:
                    flag = 0  # (flat: the plan is its unwrap)
                if len(keep) > 2:
                    c, uv = tuple(c[i] for i in keep), [uv[i] for i in keep]
                    m = sides.get(k, mats[j]) if sides and j else mats[j]
                    if flag != 1 and top is not None:
                        m = self.matter(c, v, m, top, under or m)
                    f.append((c, m, flag, uv if flag == 1 else None))
                u = w
            rise += tall
        if len(rings[0][0]) > 1:
            f.append((tuple(reversed(at[0])), mats[0] if under is None else under, 0, None))
        if len(rings[-1][0]) > 1:
            f.append((tuple(at[-1]), mats[-1] if top is None else top, 0, None))
        self.put(v, f)

    def prism(self, o, z0, z1, wall, top=ROOF, under=TRIM, bevel=0.0, edges=None):
        """Straight up from an outline; near, the edge of its roof is planed."""
        if bevel and self.near:
            self.loft([(o, z0), (o, z1 - bevel), (grown(o, -bevel), z1)], [wall, STONE if wall in STOREYS else wall], top, under, (0, 2), edges)
        else:
            self.loft([(o, z0), (o, z1)], wall, top, under, edges=edges)

    def mass(self, x0, x1, y0, y1, z0, z1, wall, top=ROOF, bevel=0.6, foot=None, sides=None):
        """A great block, its corners and eaves planed. foot: where the matter of the street ends;
        sides: the matter of each side (-y, +x, +y, -x) over it."""
        c = bevel if self.near else 0.02 * min(x1 - x0, y1 - y0)
        o = soft((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, c, 1) if self.near else rect(x0, x1, y0, y1)
        where = (5, 7, 1, 3) if self.near else (0, 1, 2, 3)
        rings, mats, flags = [(o, z0)], [], []
        if foot is not None:
            rings.append((o, foot))
            mats.append(UNDER)
            flags.append(0)
        else:
            rings.append((o, z0 + 0.01))
            mats.append(wall)
            flags.append(0)
        rings.append((o, z1 - bevel if self.near else z1))
        mats.append(wall)
        flags.append(0)
        if self.near:
            rings.append((grown(o, -bevel), z1))
            mats.append(STONE)
            flags.append(2)
        self.loft(rings, mats, top, TRIM, flags, [2, 0] * 4 if self.near else None, {where[n]: m for n, m in enumerate(sides)} if sides else None)

    def box(self, x0, x1, y0, y1, z0, z1, wall, top=None, bevel=0.0):
        """A box in the frame one is in; its roof is what looks up in the world."""
        top = wall if top is None else top
        if bevel and self.near and self.m[2][2] > 0.99:
            return self.prism(rect(x0, x1, y0, y1), z0, z1, wall, top, wall if wall not in STOREYS else TRIM, bevel)
        v = [(x, y, z) for z in (z0, z1) for x, y in rect(x0, x1, y0, y1)]
        under = TRIM if wall in STOREYS else wall
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.put(v, [(c, self.matter(c, v, wall, top, under), 0, None) for c in f])

    def plate(self, o, z0, z1, side, cap, flags=None, top=None):
        """An outline of the frame drawn out along its z; near all of it flat, or round where flagged."""
        s = len(o)
        v = [(x, y, z) for z in (z0, z1) for x, y in o]
        f, u = [], 0.0
        for j in range(s):
            i = (j + 1) % s
            c, d = (j, i, s + i, s + j), math.dist(o[j], o[i])
            g = flags[j] if flags else 0
            m = side if g == 1 or top is None else self.matter(c, v, side, top, side)
            f.append((c, m, g, [(u, z0), (u + d, z0), (u + d, z1), (u, z1)] if g == 1 else None))
            u += d
        f.append((tuple(range(s, 2 * s)), cap, 0, None))
        f.append((tuple(reversed(range(s))), cap, 0, None))
        self.put(v, f)

    def lathe(self, prof, n, mats, c=(0.0, 0.0), top=None, turn=0.0, flags=(1,)):
        """Turned round z: (radius, height) from below to above, closed at both ends."""
        if 1 in flags:
            n = self.sides(max(r for r, _ in prof), n)
        self.loft([([c] if r < 1e-4 else ring(*c, r, n, turn), z) for r, z in prof], mats, top, None, flags)

    def hoop(self, prof, n, mats, c=(0.0, 0.0), a=None, squash=1.0):
        """A ring: a closed section (radius, height), counter-clockwise with the radius to the right, all
        round or from one angle to another; it may change with the angle (a function), and be an oval."""
        shape = prof if callable(prof) else lambda t: prof
        m, whole = len(shape((a or (0.0,))[0])), a is None
        a0, a1 = a or (0.0, TAU)
        n = self.sides(max(r for r, _ in shape(a0)), n, abs(a1 - a0) / TAU)
        mats = list(mats) if isinstance(mats, (list, tuple)) else [mats]
        mats += [mats[-1]] * (m - len(mats))
        steps = n if whole else n + 1
        v, f = [], []
        for k in range(steps):
            t = a0 + (a1 - a0) * k / n
            v += [(c[0] + r * math.cos(t), c[1] + r * math.sin(t) * squash, z) for r, z in shape(t)]
        base = (self.m @ Vector((0, 0, 0))).z
        for k in range(n):
            prof = shape(a0 + (a1 - a0) * k / n)
            for j in range(m):
                i, k1 = (j + 1) % m, (k + 1) % steps
                (r0, z0), (r1, z1) = prof[j], prof[i]
                r = max(r0, r1) * (a1 - a0) / n
                level = abs(z1 - z0) < 0.05 * abs(r1 - r0)
                uv = [(r * k, z0 + base), (r * (k + 1), z0 + base), (r * (k + 1), z1 + base), (r * k, z1 + base)]
                f.append(((k * m + j, k1 * m + j, k1 * m + i, k * m + i), mats[j], 0 if level else 1, None if level else uv))
        if not whole:
            f.append((tuple(range(m)), STONE, 0, None))
            f.append((tuple(reversed(range(n * m, n * m + m))), STONE, 0, None))
        self.put(v, f)

    def barrel(self, l0, l1, w, z0, spring, rise, wall, top, end, n=None):
        """A barrel vault along x, `w` wide: straight up from z0 to `spring`, then round."""
        n = self.sides(max(w / 2, rise), n or (self.by(12, 6, 4) if w > 9 else self.by(6, 4, 3)), 0.5)
        arc = [(w / 2 * math.cos(PI * k / n), spring + rise * math.sin(PI * k / n)) for k in range(n + 1)]
        sect = arc if spring - z0 < 1e-3 else [(-w / 2, z0), (w / 2, z0)] + arc
        s, first = len(sect), len(sect) - n - 1
        v = [(x, y, z) for x in (l0, l1) for y, z in sect]
        f, along = [], 0.0
        for j in range(s):
            i = (j + 1) % s
            c = (i, s + i, s + j, j)
            if first <= j < first + n:
                d = math.dist(sect[j], sect[i])
                f.append((c, top, 1, [(-l0, along + d), (-l1, along + d), (-l1, along), (-l0, along)]))
                along += d
            else:
                f.append((c, self.matter(c, v, wall, wall, TRIM), 0, None))
        f.append((tuple(range(s, 2 * s)), end, 0, None))
        f.append((tuple(reversed(range(s))), end, 0, None))
        self.put(v, f)

    def arch(self, x, w, y0, head, z0, z1, side, cap, crown=None, n=None):
        """In the frame of a wall: a block, or a cutter, with a round head, from z0 out to z1."""
        n = self.sides(w / 2, n or self.by(8, 4, 3), 0.5)
        r, h = w / 2, head - w / 2
        o = [(x - r, y0), (x + r, y0)] + [(x + r * math.cos(PI * k / n), h + r * math.sin(PI * k / n)) for k in range(n + 1)]
        self.plate(o, z0, z1, side, cap, [0, 0] + [1] * n + [0])
        if crown is not None:
            s = self.heaps[self.into][-1]
            s.f = [(c, crown if g == 1 else m, g, uv) for c, m, g, uv in s.f]

    def bar(self, a, b, w, h, mat, top=None):
        """A square bar between two points, w across (level) and h high."""
        a, d = Vector(a), Vector(b) - Vector(a)
        z = d.normalized()
        x = Vector((1, 0, 0)) if abs(z.z) > 0.99 else Vector((z.y, -z.x, 0)).normalized()
        m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
        m.translation = a
        with self.frame(m):
            self.box(-w / 2, w / 2, -h / 2, h / 2, 0, d.length, mat, top)

    def pipe(self, path, r, n, mat):
        """A pipe along a path, mitred at its elbows (or bent)."""
        if self.round:
            n, path = self.sides(r, n), bent(path, [r] * len(path), 0.3, 2.2 * r)[0]
        p = [Vector(q) for q in path]
        m = len(p)
        way = [(p[k + 1] - p[k]).normalized() for k in range(m - 1)]
        u = (Vector((1, 0, 0)) if abs(way[0].z) > 0.9 else Vector((0, 0, 1))).cross(way[0]).normalized()
        w = way[0].cross(u)
        v, f, along, s = [], [], 0.0, TAU * r / n
        for k in range(m):
            a, b = way[max(k - 1, 0)], way[min(k, m - 2)]
            plane = (a + b).normalized()
            for i in range(n):
                d = u * math.cos(TAU * i / n) + w * math.sin(TAU * i / n)
                v.append(tuple(p[k] + (d - a * (d.dot(plane) / max(a.dot(plane), 0.3))) * r))
            if 0 < k < m - 1:
                u, w = u - plane * (2 * u.dot(plane)), w - plane * (2 * w.dot(plane))
        for k in range(m - 1):
            l = (p[k + 1] - p[k]).length
            for i in range(n):
                j = (i + 1) % n
                f.append(((k * n + i, k * n + j, k * n + n + j, k * n + n + i), mat, 1, [(s * i, along), (s * i + s, along), (s * i + s, along + l), (s * i, along + l)]))
            along += l
        f.append((tuple(reversed(range(n))), mat, 0, None))
        f.append((tuple(range((m - 1) * n, m * n)), mat, 0, None))
        self.put(v, f)

    def beam(self, path, w, h, mat, side=None, edge=0.0):
        """A flat bar bent along a path of one plane: w across that plane, h thick in it (one, or one to
        each point). `side`: the way across, when the path is straight; `edge`: how much of its edges is worn off."""
        p = [Vector(q) for q in path]
        hs = list(h) if isinstance(h, (list, tuple)) else [h] * len(p)
        if self.round and len(p) > 2:
            p, hs = bent(p, hs)
        m = len(p)
        way = [(p[k + 1] - p[k]).normalized() for k in range(m - 1)]
        if side is None:
            side = max((a.cross(b) for a in way for b in way), key=lambda q: q.length)
            if side.length < 1e-3:
                side = way[0].cross(Vector((0, 0, 1)))
        s = Vector(side).normalized()
        v, f, along, q = [], [], 0.0, 8 if edge else 4
        for k in range(m):
            a, b = way[max(k - 1, 0)], way[min(k, m - 2)]
            t = (a + b).normalized()
            up = s.cross(t) * (hs[k] / 2 / max(a.dot(t), 0.4))
            c, d = 1 - 2 * edge / w, 1 - 2 * edge / hs[k]
            v += [tuple(p[k] + s * (x * w / 2) + up * y) for x, y in (((-c, -1), (c, -1), (1, -d), (1, d), (c, 1), (-c, 1), (-1, d), (-1, -d)) if edge else ((-1, -1), (1, -1), (1, 1), (-1, 1)))]
        # (Corners go round the way ahead: across, then up.)
        for k in range(m - 1):
            l = (p[k + 1] - p[k]).length
            for i in range(q):
                j = (i + 1) % q
                flat = i % (q // 2) != 0 or m == 2
                f.append(((q * k + j, q * k + i, q * k + q + i, q * k + q + j), mat, 2 if edge and i % 2 else 0 if flat else 1, None if flat else [(w, along), (0, along), (0, along + l), (w, along + l)]))
            along += l
        f.append((tuple(range(q)), mat, 0, None))
        f.append((tuple(reversed(range(q * m - q, q * m))), mat, 0, None))
        self.put(v, f)

    def mast(self, x, y, z, r, h, n=5):
        n = n if self.near else 3
        prof = [(r, 0), (r * 0.8, h * 0.45), (r * 0.45, h * 0.47), (0, h)] if self.near and h > 6 else [(r, 0), (0, h)]
        with self.at(x, y, z, 0.3):
            self.lathe(prof, n, TRIM, flags=(0,))

    def fin(self, turn, w, prof, mat):
        """A blade standing out at an angle: from one distance to another, height by height."""
        with self.at(turn=turn):
            self.loft([(rect(a, b, -w / 2, w / 2), z) for a, b, z in prof], mat, mat, mat)

    def inlay(self, z, base, shapes):
        """Other matters laid flush in the level faces of `base` at height z: outlines and their matters,
        the later over the earlier."""
        self.inlays.append((z, base, shapes))
