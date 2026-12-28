"""Les outils du mouleur : des pièces pleines posées sur un panneau, en mètres. x va vers la droite, y monte
le long du mur, z sort du mur. Une pièce peut dépasser du panneau : elle revient de l'autre côté."""
import math
import random

# metal, glass, roughness, tone (0.5: that of the matter), kind (what patine.py makes of it)
STONE, BRONZE, GLASS, DARK, CONCRETE, STEEL, NEON, PAINT, MORTAR = range(9)
STUFF = {
    STONE: (0.0, 0.0, 0.78, 0.55),
    BRONZE: (0.85, 0.0, 0.42, 0.46),
    GLASS: (0.0, 1.0, 0.10, 0.40),
    DARK: (0.3, 0.0, 0.70, 0.24),
    CONCRETE: (0.0, 0.0, 0.84, 0.50),
    STEEL: (0.65, 0.0, 0.50, 0.46),
    NEON: (0.0, 1.0, 0.25, 0.45),
    PAINT: (0.15, 0.0, 0.55, 0.52),
    MORTAR: (0.0, 0.0, 0.95, 0.26),
}


class Panel:
    """A heap of solids, each with its matter, a number of its own, and for a window that of the room."""

    def __init__(self, side, seed):
        self.side, self.r = side, random.Random(seed)
        self.v, self.f, self.smooth, self.stuff, self.look, self.own = [], [], [], [], [], []

    def add(self, v, f, kind, tone=0.0, rough=0.0, own=None, part=None, smooth=False, turn=0.0):
        b = len(self.v)
        self.v += v
        m, g, ro, to = STUFF[kind]
        part = self.r.random() if part is None else part
        own = self.r.random() if own is None else own
        for c in f:
            self.f.append([i + b for i in c])
            self.smooth.append(smooth)
            self.stuff.append((m, g, min(max(ro + rough, 0.03), 1.0)))
            self.look.append((min(max(to + tone, 0.02), 0.98), part, float(kind)))
            self.own.append((own, turn, 0.0))

    # ------------------------------------------------ solids

    def prism(self, p, z0, z1, b=0.02, kind=STONE, tilt=(0.0, 0.0), rings=1, **k):
        """A plate of outline p (turning left), its upper edge planed by b, in one cut or more."""
        n = len(p)
        cx, cy = sum(q[0] for q in p) / n, sum(q[1] for q in p) / n
        def inset(d):
            out = []
            for i in range(n):
                (ax, ay), (x, y), (cx_, cy_) = p[i - 1], p[i], p[(i + 1) % n]
                ux, uy, wx, wy = x - ax, y - ay, cx_ - x, cy_ - y
                lu, lw = math.hypot(ux, uy) or 1.0, math.hypot(wx, wy) or 1.0
                n1, n2 = (-uy / lu, ux / lu), (-wy / lw, wx / lw)
                s = max(1.0 + n1[0] * n2[0] + n1[1] * n2[1], 0.2)
                out.append((x + d * (n1[0] + n2[0]) / s, y + d * (n1[1] + n2[1]) / s))
            return out
        lean = lambda q, z: (q[0], q[1], z + tilt[0] * (q[0] - cx) + tilt[1] * (q[1] - cy))
        v = [(q[0], q[1], z0) for q in p]
        for i in range(rings + 1):
            a = 0.5 * math.pi * i / rings
            v += [lean(q, z1 - b + b * math.sin(a)) for q in (inset(b * (1.0 - math.cos(a))) if i else p)]
        f = [[r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i] for r in range(rings + 1) for i in range(n)]
        f.append([(rings + 1) * n + i for i in range(n)])
        self.add(v, f, kind, **k)

    def box(self, x0, x1, y0, y1, z0, z1, b=0.02, kind=STONE, **k):
        if x1 - x0 < 0.004 or y1 - y0 < 0.004:
            return
        self.prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, min(b, 0.45 * (x1 - x0), 0.45 * (y1 - y0)), kind, **k)

    def soft(self, x0, x1, y0, y1, z0, z1, r, b=0.02, kind=STONE, seg=5, **k):
        """A box with round corners."""
        r = min(r, 0.49 * (x1 - x0), 0.49 * (y1 - y0))
        p = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
            p += [(cx + r * math.cos(math.radians(a0 + 90 * i / seg)), cy + r * math.sin(math.radians(a0 + 90 * i / seg))) for i in range(seg + 1)]
        self.prism(p, z0, z1, min(b, 0.8 * r), kind, **k)

    def disc(self, x, y, r, z0, z1, b=0.01, kind=BRONZE, n=20, **k):
        self.prism([(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)], z0, z1, min(b, 0.4 * r), kind, **k)

    def frame(self, x0, x1, y0, y1, w, z0, z1, b=0.015, kind=BRONZE, **k):
        part = self.r.random()
        for a in ((x0, x1, y0, y0 + w), (x0, x1, y1 - w, y1), (x0, x0 + w, y0 + w, y1 - w), (x1 - w, x1, y0 + w, y1 - w)):
            self.box(*a, z0, z1, b, kind, part=part, **k)

    def ground(self, z, kind):
        """The back of it all."""
        s = self.side
        self.add([(0, 0, z), (s, 0, z), (s, s, z), (0, s, z)], [[0, 1, 2, 3]], kind, part=0.5, own=0.5)

    def run(self, a, b, z0, z1, e=0.02, kind=STONE, upright=False, **k):
        """A bar that goes all round the tile, without end nor seam."""
        self.rail([(a, z0), (a, z1 - e), (a + e, z1), (b - e, z1), (b, z1 - e), (b, z0)], 0.0, self.side, kind, upright, caps=False, **k)

    def rail(self, profile, a, b, kind=STONE, upright=False, caps=True, **k):
        """A moulding: a profile of (across, z) points run from a to b, along x, or up."""
        n = len(profile)
        at = (lambda s, q: (q[0], s, q[1])) if upright else (lambda s, q: (s, q[0], q[1]))
        v = [at(a, q) for q in profile] + [at(b, q) for q in profile]
        f = [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)]
        if caps:
            f += [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        if not upright:
            f = [c[::-1] for c in f]
        self.add(v, f, kind, **k)

    def pipe(self, path, r, kind=STEEL, bend=None, n=14, caps=True, **k):
        """A tube along a broken line, its corners bent round."""
        bend = 1.8 * r if bend is None else bend
        pts = [path[0]]
        for a, q, c in zip(path, path[1:], path[2:]):
            u, w = [s - t for s, t in zip(a, q)], [s - t for s, t in zip(c, q)]
            lu, lw = math.dist(a, q), math.dist(c, q)
            d = min(bend, 0.48 * lu, 0.48 * lw)
            p0, p1 = [s + t * d / lu for s, t in zip(q, u)], [s + t * d / lw for s, t in zip(q, w)]
            for i in range(9):
                t = i / 8
                pts.append(tuple((1 - t) ** 2 * x + 2 * t * (1 - t) * y + t * t * z for x, y, z in zip(p0, q, p1)))
        pts.append(path[-1])
        v, f = [], []
        side = None
        for i, q in enumerate(pts):
            a, c = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            d = [t - s for s, t in zip(a, c)]
            l = math.hypot(*d) or 1.0
            d = [s / l for s in d]
            if side is None:
                side = [0.0, 0.0, 1.0] if abs(d[2]) < 0.9 else [1.0, 0.0, 0.0]
            dot = sum(s * t for s, t in zip(side, d))
            side = [s - dot * t for s, t in zip(side, d)]
            l = math.hypot(*side) or 1.0
            side = [s / l for s in side]
            up = [d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0]]
            for j in range(n):
                t = 2 * math.pi * j / n
                v.append(tuple(q[m] + r * (math.cos(t) * side[m] + math.sin(t) * up[m]) for m in range(3)))
        for i in range(len(pts) - 1):
            for j in range(n):
                f.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
        if caps:
            f += [list(range(n))[::-1], list(range(len(v) - n, len(v)))]
        self.add(v, f, kind, smooth=True, **k)

    # ------------------------------------------------ small parts

    def bolts(self, x0, x1, y0, y1, z, every=0.5, r=0.028, kind=STEEL, corners=False):
        def line(a, b):
            n = max(round((b - a) / every), 1)
            return [a + (b - a) * i / n for i in range(n + 1)]
        at = {(x, y) for x in ((x0, x1) if corners else line(x0, x1)) for y in (y0, y1)}
        if not corners:
            at |= {(x, y) for y in line(y0, y1) for x in (x0, x1)}
        part = self.r.random()
        for x, y in sorted(at):
            self.disc(x, y, r, z - 0.01, z + 0.6 * r, 0.4 * r, kind, n=6, part=part)

    def slats(self, x0, x1, y0, y1, z, pitch=0.16, deep=0.22, kind=STEEL, upright=False, **k):
        """Slats leaning out over a dark back: each throws the rain off the next."""
        self.box(x0, x1, y0, y1, z - deep - 0.05, z - deep, 0.0, DARK)
        a, b = (x0, x1) if upright else (y0, y1)
        n = max(round((b - a) / pitch), 1)
        w = (b - a) / n
        part = self.r.random()
        for i in range(n):
            c = a + i * w
            p = [(c + 0.02 * w, z), (c + 0.14 * w, z + 0.10 * w), (c + 0.95 * w, z - 0.75 * deep), (c + 0.80 * w, z - 0.85 * deep)]
            s, t = (y0, y1) if upright else (x0, x1)
            p = p if upright else [q for q in p]
            self.rail(p + [p[0]], s, t, kind, upright, part=part, tone=self.r.uniform(-0.02, 0.02) + k.get("tone", 0.0))

    def flanged(self, path, r, z_wall, every=3.0, kind=STEEL, tone=0.0, **k):
        """A pipe with its flanges, and saddles that hold it to the wall."""
        part = self.r.random()
        self.pipe(path, r, kind, tone=tone, part=part, **k)
        for a, c in zip(path, path[1:]):
            l = math.dist(a, c)
            d = [(t - s) / l for s, t in zip(a, c)]
            if abs(d[2]) > 0.5 or l < 6 * r:
                continue
            n = max(int(l / every), 1)
            for i in range(n):
                t = (i + 0.5) * l / n
                q = [s + u * t for s, u in zip(a, d)]
                e = 0.06 + 0.12 * r
                self.pipe([tuple(s - u * e for s, u in zip(q, d)), tuple(s + u * e for s, u in zip(q, d))], 1.20 * r + 0.01, kind, tone=tone + 0.04, part=part, n=20)
                if i % 2 == 0:
                    t += 0.25 * l / n
                    x, y, z = [s + u * t for s, u in zip(a, d)]
                    w, h = (0.5 * r + 0.05, 1.45 * r) if abs(d[0]) > 0.5 else (1.45 * r, 0.5 * r + 0.05)
                    self.box(x - w, x + w, y - h, y + h, z_wall - 0.3, z + 0.35 * r, 0.02, DARK, tone=0.08)
