"""Shapes cut by sculta (tools/ville/sculta, a headless modeller), for the recipes: read from small OBJ files kept beside their
sources, so that a building is made again without sculta. A file to a level; in it a piece to a name, its faces under the
name of a matter of kit.py. `forme` reads one, `masse` and `pose` set it up, and the words below dress any of its faces, flat or
cut from a cylinder: each flat of it is a wall of its own, with an outline, that long plates follow to the very edge.

The matters and the uv are those of the kit: finish.py gives them by place, in metres, to all faces without uv of their own."""
import math
import os
import bmesh
import kit
from kit import BANDS, ENGINE, LAMP, MACHINE, PLATES, ROOF, STONE, STOREYS, TRIM, UNDER, lerp
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from recettes_neon import TUBE, coded, less
from recettes_verre import raw

ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sculta")


class Pan:
    """One flat of a piece: its matter, the way it looks, its outline as sides; places in it are (metres along, metres up)."""

    def __init__(self, matter, n, tris, v):
        self.matter, self.n, self.tris = matter, n, tris
        self.e = Vector((-n.y, n.x, 0)).normalized() if abs(n.z) < .999 else Vector((1, 0, 0))
        self.g = n.cross(self.e)
        self.o = n * v[tris[0][0]].dot(n)
        seen = {}
        for t in tris:
            for a, b in zip(t, t[1:] + t[:1]):
                seen[a, b] = 1
        flat = lambda i: (v[i].dot(self.e), v[i].dot(self.g))
        self.sides = [(flat(a), flat(b)) for a, b in seen if (b, a) not in seen]
        us, ws = [q[0][0] for q in self.sides], [q[0][1] for q in self.sides]
        self.u0, self.u1, self.w0, self.w1 = min(us), max(us), min(ws), max(ws)
        zs = [v[i].z for t in tris for i in t]
        self.z0, self.z1 = min(zs), max(zs)
        self.area = sum((v[b] - v[a]).cross(v[c] - v[a]).length / 2 for a, b, c in tris)

    def at(self, u, w, out=0.0):
        return tuple(self.o + self.e * u + self.g * w + self.n * out)

    def up(self, z):
        """How far up the flat a height is."""
        return (z - self.o.z) / self.g.z

    def spans(self, u):
        """From where to where the flat goes at u metres along."""
        w = sorted(a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]) for a, b in self.sides if (a[0] < u) != (b[0] < u))
        return list(zip(w[::2], w[1::2]))

    def clear(self, u0, u1, edge=.4):
        """The same, where a strip from u0 to u1 is inside from side to side."""
        out = [(-1e9, 1e9)]
        for i in range(5):
            s = self.spans(lerp(u0 + 1e-3, u1 - 1e-3, i / 4))
            out = [(max(a, c), min(b, d)) for a, b in out for c, d in s if min(b, d) - max(a, c) > 2 * edge]
        return [(a + edge, b - edge) for a, b in out if b - a > 2 * edge]


class Piece:
    def __init__(self, name, v, f):
        self.name, self.v, self.f = name, [Vector(p) for p in v], f
        self.tree = BVHTree.FromPolygons(self.v, [c for c, _ in f])
        self.pans = None

    def flats(self, low=-1e9, matters=None):
        """Its walls (not its roofs), the greatest first."""
        if self.pans is None:
            n = [(self.v[b] - self.v[a]).cross(self.v[c] - self.v[a]).normalized() for (a, b, c), _ in self.f]
            by = {(a, b): i for i, (t, _) in enumerate(self.f) for a, b in zip(t, t[1:] + t[:1])}
            left, self.pans = dict.fromkeys(range(len(self.f))), []
            while left:
                # (From a great face: a splinter does not know which way it looks.)
                i = max(left, key=lambda i: self.size(i)) if len(left) == len(self.f) else next(iter(left))
                left.pop(i)
                heap = [i]
                for j in heap:
                    t = self.f[j][0]
                    for a, b in zip(t, t[1:] + t[:1]):
                        q = by.get((b, a))
                        if q in left and self.f[q][1] == self.f[i][1] and (n[q].dot(n[i]) > .99995 or self.size(q) < .5):
                            left.pop(q)
                            heap.append(q)
                if max(map(self.size, heap)) > 2:
                    best = max(heap, key=self.size)
                    self.pans.append(Pan(self.f[i][1], n[best], [self.f[j][0] for j in heap], self.v))
            self.pans.sort(key=lambda p: (-round(p.area, 1), round(p.n.x, 3), round(p.n.y, 3)))
        return [p for p in self.pans if abs(p.n.z) < .75 and p.z1 > low + 4 and (matters is None or p.matter in matters)]

    def size(self, i):
        a, b, c = (self.v[q] for q in self.f[i][0])
        return (b - a).cross(c - a).length / 2

    def hit(self, p, d):
        """The first place on it from p, the way d looks: (place, the way its face looks), or None."""
        q = self.tree.ray_cast(Vector(p), Vector(d).normalized())
        return (q[0], q[1]) if q[0] is not None else None


def tidy(v, f):
    """One flat, one face again, then as few triangles as it takes: a boolean leaves many more. What comes out must be closed
    still: a face with a hole in it may be cut badly one way and well another."""
    best = None
    for angle, way in ((.004, "EAR_CLIP"), (.004, "BEAUTY"), (.0005, "EAR_CLIP"), (.0005, "BEAUTY"), (0, "")):
        bm = bmesh.new()
        p = [bm.verts.new(q) for q in v]
        for c, m in f:
            bm.faces.new([p[i] for i in c]).material_index = m
        if angle:
            bm.normal_update()
            bmesh.ops.dissolve_limit(bm, angle_limit=angle, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
            bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="SHORT_EDGE", ngon_method=way)
        bm.verts.index_update()
        bad = sum(len(e.link_faces) != 2 for e in bm.edges)
        if best is None or bad < best[0]:
            best = bad, [tuple(q.co) for q in bm.verts], [(tuple(q.index for q in g.verts), g.material_index) for g in bm.faces]
        bm.free()
        if not bad:
            break
    if best[0]:
        print("  shape with", best[0], "sides open or tangled")
    if angle != .004 or best[0]:
        print("  shape tidied at", angle, way, len(f), "->", len(best[2]))
    return best[1:]


def forme(name, lod):
    """The pieces of a shape at a level, by name."""
    v, pieces, matter = [], {}, None
    with open(os.path.join(ICI, f"{name}-{lod}.obj"), encoding="ascii") as f:
        for l in f:
            q = l.split()
            if not q or q[0] == "#":
                continue
            if q[0] == "v":
                v.append(tuple(map(float, q[1:4])))
            elif q[0] == "o":
                here = pieces[q[1]] = ({}, [])
            elif q[0] == "usemtl":
                matter = getattr(kit, q[1])
            elif q[0] == "f":
                here[1].append((tuple(here[0].setdefault(int(i), len(here[0])) for i in q[1:]), matter))
    return {n: Piece(n, *tidy([v[i - 1] for i in at], f)) for n, (at, f) in pieces.items()}


# ---- Words: setting it up ----

def roofed(piece):
    """Its faces for `put`: what lies level is no wall any more."""
    def level(c):
        a, b, d = (piece.v[i] for i in c)
        return (b - a).cross(d - a).normalized().z > .95
    return [(c, ROOF if m in STOREYS and level(c) else m, 0, None) for c, m in piece.f]


def masse(k, piece, tall):
    """The body of a tower: one closed piece that stands on z = 0, drawn down under the street."""
    k.cap = tall
    n, v, f = len(piece.v), [tuple(p) for p in piece.v], []
    foot = [i for i, (c, _) in enumerate(piece.f) if all(abs(v[q][2]) < .02 for q in c)]
    gone = set(foot)
    sides = {(a, b) for i in foot for a, b in zip(piece.f[i][0], piece.f[i][0][1:] + piece.f[i][0][:1])}
    down = {}
    for i in foot:
        for q in piece.f[i][0]:
            if q not in down:
                down[q] = n + len(down)
                v.append((v[q][0], v[q][1], -.35 * tall))
        f.append((tuple(down[q] for q in piece.f[i][0]), UNDER, 0, None))
    f += [((a, b, down[b], down[a]), UNDER, 0, None) for a, b in sorted(sides) if (b, a) not in sides]
    f += [q for i, q in enumerate(roofed(piece)) if i not in gone]
    with k.heap("body"):
        raw(k, v, f)


def pose(k, piece, under=False):
    """A piece as it is, set on the rest (inside `laid`). under: with the faces that look down."""
    v = [tuple(p) for p in piece.v]
    raw(k, v, [q for q in roofed(piece) if under or (piece.v[q[0][1]] - piece.v[q[0][0]]).cross(piece.v[q[0][2]] - piece.v[q[0][0]]).normalized().z > -.98])


# ---- Words: dressing it ----

def lame(k, p, u0, u1, w0, w1, out, mat, tip=.7, deep=.3):
    """A long plate on a flat, its two ends planed; no back to it."""
    t = min(tip * out, (w1 - w0) / 3)
    v = [p.at(u, w, -deep) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))] + [p.at(u, w, out) for u, w in ((u0, w0 + t), (u1, w0 + t), (u1, w1 - t), (u0, w1 - t))]
    raw(k, v, [((4, 5, 6, 7), mat, 0, None)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), mat, 0, None) for i in range(4)])


def bande(k, p, u0, u1, w0, w1, out, mat):
    """The same without a thickness."""
    raw(k, [p.at(u, w, out) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))], [((0, 1, 2, 3), mat, 0, None)])


def without(p, u0, u1, spans, balls):
    """What is left of a strip outside some balls."""
    for c, r in balls:
        c = Vector(c) - p.o
        x, y, far = c.dot(p.e), c.dot(p.g), abs(c.dot(p.n))
        d = max(u0 - x, x - u1, 0.0)
        if r * r <= far * far + d * d:
            continue
        h = math.sqrt(r * r - far * far - d * d)
        spans = [q for a, b in spans for q in ((a, min(b, y - h)), (max(a, y + h), b)) if q[1] - q[0] > 1]
    return spans


def border(k, piece, r, low=80, matters=None, wide=(3.5, 9.0), long=(40, 190), step=.8, files=.08, chan=.12, bare=.2, mats=(None, STONE), hide=()):
    """Steel on every wall of a piece above a height: long plates side by side, each a hair before or behind the next, dark
    channels, files of tiny windows, all cut where the flat ends. hide: balls, (middle, radius), where nothing goes."""
    for p in piece.flats(low, matters):
        u = p.u0 + .35
        base, before = p.up(low), None
        while u < p.u1 - 1.2:
            q, w = r.random(), r.uniform(*wide)
            kind = "chan" if q < chan else "file" if q < chan + files else "bare" if q < chan + files + bare else "plate"
            if kind in ("chan", "file"):
                w = r.choice((1.2, 1.6)) if kind == "chan" else 2.1
            w = min(w, p.u1 - .35 - u)
            if p.u1 - .35 - u - w < 1.3:
                w, kind = p.u1 - .35 - u, "plate" if kind != "bare" else kind
            phase, last = r.random(), 0
            for a, b in without(p, u, u + w, p.clear(u, u + w), hide):
                a = max(a, base)
                if b - a < 5:
                    continue
                if kind == "chan" or kind == "file":
                    if k.near:
                        bande(k, p, u, u + w, a, b, .12, MACHINE if kind == "chan" else BANDS)
                        # (Two side by side share the blade between them.)
                        for e in (u + w - .12,) if before in ("chan", "file") else (u - .12, u + w - .12):
                            lame(k, p, e, e + .24, a, b, step * .9, TRIM, .3)
                    elif w * (b - a) > 260:
                        bande(k, p, u - .3, u + w + .3, a, b, .25, MACHINE if kind == "chan" else BANDS)
                    continue
                if kind == "bare":
                    continue
                z = a - phase * long[0] * .5
                while z < b - 3:
                    h = r.uniform(*long) if last != 1 else r.uniform(long[0] * .3, long[0])
                    z0, z1 = max(z, a), min(z + h, b)
                    if b - z1 < 6:
                        z1 = b
                    last = r.random() < .3
                    d = step * r.choice((.45, .7, 1.0, 1.35))
                    m = r.choice(mats) or p.matter
                    big = (z1 - z0) * w
                    if z1 - z0 > 3 and big > k.by(12, 420, 1e9):
                        lame(k, p, u + .06, u + w - .06, z0 + .12, z1 - .12, d, m)
                    z += h
            u, before = u + w, kind


def attaches(k, piece, r, n, low, high, matters=None):
    """Boxes of plant that cling to the walls, the least of the details."""
    ps = [p for p in piece.flats(low, matters) if p.z0 < high and p.u1 - p.u0 > 4]
    for _ in range(n if k.near and ps else 0):
        p = r.choices(ps, [q.area for q in ps])[0]
        w, h, u = r.uniform(1.2, 3.4), r.uniform(1.6, 7), r.uniform(p.u0 + .5, p.u1 - 4)
        a = p.up(r.uniform(low, high))
        if any(c < a and a + h < d for c, d in p.clear(u, u + w)):
            lame(k, p, u, u + w, a, a + h, r.uniform(1.5, 2.6), r.choice((MACHINE, TRIM, PLATES)), .25)


def lueurs(k, piece, r, n, low, high, matters=None, s=(.8, 1.1)):
    """A handful of tiny lit windows, one or two to a storey, never in line."""
    ps = [p for p in piece.flats(low, matters) if p.z0 < high and p.u1 - p.u0 > 3]
    if not ps or k.far:
        return
    n, big = k.by(n, n // 3, 0), k.by(1, 1.8, 1)
    for _ in range(n):
        p = r.choices(ps, [q.area for q in ps])[0]
        for _ in range(12):
            z, u, w = 4 * r.randrange(int(low / 4), int(high / 4)) + 1.2, r.uniform(p.u0 + 1, p.u1 - 1), s[0] * r.choice((1, 1, 2.4)) * big
            a = p.up(z)
            if any(c < a and a + s[1] * big < d for c, d in p.clear(u - w / 2, u + w / 2)):
                bande(k, p, u - w / 2, u + w / 2, a, a + s[1] * big, 1.35, LAMP)
                break


def ponts(k, pieces, r, q, low, n):
    """Steel on every level deck of some pieces inside a box q, (x0, x1, y0, y1), above a height: flat plates and plant, square to
    the deck's own edges, each wholly on one deck. n: how many are tried."""
    def under(x, y):
        hs = [h for h in (p.hit((x, y, 2000), (0, 0, -1)) for p in pieces) if h]
        return max(hs, key=lambda h: h[0].z) if hs else None
    ways = [sorted({round(math.degrees(math.atan2(p.n.y, p.n.x)) % 90, 1) for p in x.flats(low) if p.matter == PLATES}) or [0.0] for x in pieces]
    done = []
    for i in range(n):
        flat = i % 3 == 0
        w, d = (r.uniform(4, 15), r.uniform(3, 9)) if flat else (r.uniform(1.6, 6.5), r.uniform(1.4, 4.2))
        tall, x, y, m = r.uniform(.5, 1.3) if flat else r.uniform(1.4, 6.5), r.uniform(*q[:2]), r.uniform(*q[2:]), r.choice((PLATES, STONE, MACHINE, STONE) if flat else (PLATES, MACHINE, STONE, PLATES))
        for h in range(len(pieces)):
            a = math.radians(ways[h][0])
            c, s = math.cos(a), math.sin(a)
            at = [under(x + c * u * (w + 1) - s * v * (d + 1), y + s * u * (w + 1) + c * v * (d + 1)) for u in (-.5, 0, .5) for v in (-.5, 0, .5)]
            here = pieces[h].hit((x, y, 2000), (0, 0, -1))
            if here and at[4] and all(g and g[1].z > .99 and abs(g[0].z - here[0].z) < .05 for g in at) and here[0].z > low:
                z, R = here[0].z, math.hypot(w, d) / 2
                if all(math.dist((x, y), g[:2]) > R + g[3] or abs(z - g[2]) > 1 for g in done):
                    done.append((x, y, z, R * .8))
                    with k.at(x, y, z, a):
                        k.box(-w / 2, w / 2, -d / 2, d / 2, -.3, tall, m, ROOF)
                        less(k, 0)
                break


def rails(k, piece, ways, w, h, mat=TRIM):
    """A bar bent along the skin of a piece: ways as for `fil`."""
    hs = [q + n * (h / 2 - .2) for q, n in (x for x in (piece.hit(p, d) for p, d in ways) if x)]
    for a, b in zip(hs, hs[1:]):
        k.bar(a, b, w, h, mat)
        less(k, 0, 1)


def fil(k, piece, ways, w, which, out=1.6, blades=True):
    """A line of light on the skin of a piece: ways, places and the way to look for it from each; it stands `out` metres off, between
    two blades."""
    hs = [h for h in (piece.hit(p, d) for p, d in ways) if h]
    pts = [q + n * out for q, n in hs]
    v, f, across = [], [], []
    for i, (q, n) in enumerate(hs):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized().cross(n).normalized()
        across.append(d)
        v += [tuple(pts[i] + d * w / 2), tuple(pts[i] - d * w / 2)]
    for i in range(len(pts) - 1):
        c = (2 * i + 1, 2 * i, 2 * i + 2, 2 * i + 3)
        a, b, e = (Vector(v[q]) for q in c[:3])
        if (b - a).cross(e - a).dot(hs[i][1]) < 0:
            c = tuple(reversed(c))
        f.append((c, ENGINE, 1, coded(TUBE * 17 + which, [(0, 0), (1, 0), (1, 1), (0, 1)])))
    raw(k, v, f)
    if blades and k.near:
        for s in (-1, 1):
            for i in range(len(pts) - 1):
                a, b = (hs[j][0] + across[j] * s * (w / 2 + .45) + hs[j][1] * (out / 2 + .3) for j in (i, i + 1))
                k.bar(a, b, .7, out + 1.4, TRIM)
                less(k, 0, 1)
