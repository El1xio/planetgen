"""What one stands beside on a square, at the height of a man: things of the street said as they are built, their
edges rounded by a centimetre or two and shaded as such, their feet bolted down. For recettes_neon.py and
recettes_consortium.py (near only: from afar their own simpler words do). All of it is to be laid (`laid`), z up."""
import math
from contextlib import contextmanager
from kit import HULL, MACHINE, PI, TAU, TRIM, lerp, ring
from mathutils import Vector


@contextmanager
def fine(k):
    """Things made of small parts: each laid within a millimetre of its place, not a centimetre; and which way their faces
    look told from beside them (so far from the middle, kit.py loses it in the rounding for what is small)."""
    was, put, k.scale = k.scale, k.put, .06

    def near_put(v, f):
        put(v, f)
        o = v[0]
        six = 0.0
        for c, *_ in f:
            p = [[v[i][j] - o[j] for j in range(3)] for i in c]
            for (ax, ay, az), (bx, by, bz) in zip(p[1:], p[2:]):
                x, y, z = p[0]
                six += x * (ay * bz - az * by) + y * (az * bx - ax * bz) + z * (ax * by - ay * bx)
        k.heaps[k.into][-1].f = list(f) if six >= 0 else [(tuple(reversed(c)), m, g, uv and list(reversed(uv))) for c, m, g, uv in f]
    k.put = near_put
    yield k
    k.scale, k.put = was, put


def shed(k, *which):
    """The last solid without some of its faces: those nobody will see."""
    f = k.heaps[k.into][-1].f
    for i in sorted((w % len(f) for w in which), reverse=True):
        f.pop(i)


def soft_box(k, x0, x1, y0, y1, z0, z1, mat, top=None, r=.02, n=1, under=False, both=False):
    """A box whose edges are rounded, by `r` in n steps: those that stand and those over it; both: those under it too.
    No underside unless asked."""
    r = min(r, .45 * min(x1 - x0, y1 - y0), (.45 if both else .9) * (z1 - z0))
    v, known = [], {}

    def level(j, z):
        out, q = [], r * math.cos(j * PI / 2 / n)
        for c, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            cx, cy = (x1 - r if sx > 0 else x0 + r), (y1 - r if sy > 0 else y0 + r)
            for i in range(n + 1):
                a = (c + i / n) * PI / 2
                p = (round(cx + q * math.cos(a), 5), round(cy + q * math.sin(a), 5), round(z, 5))
                if p not in known:
                    known[p] = len(v)
                    v.append(p)
                out.append(known[p])
        return out
    low = [level(j, z0 + r - r * math.sin(j * PI / 2 / n)) for j in range(n, -1, -1)] if both else [level(0, z0)]
    rows = low + [level(j, z1 - r + r * math.sin(j * PI / 2 / n)) for j in range(n + 1)]
    m = 4 * (n + 1)
    f = [(tuple(dict.fromkeys(reversed(rows[0]))), mat, 0, None)]
    for a, (p, q) in enumerate(zip(rows, rows[1:])):
        for i in range(m):
            c = tuple(dict.fromkeys((p[i], p[(i + 1) % m], q[(i + 1) % m], q[i])))
            if len(c) > 2:
                flat = a == len(low) - 1 and i % (n + 1) == n
                f.append((c, k.matter(c, v, mat, mat if top is None else top, mat) if flat else mat, 0 if flat else 2, None))
    c = tuple(dict.fromkeys(rows[-1]))
    f.append((c, k.matter(c, v, mat, mat if top is None else top, mat), 0, None))
    k.put(v, f)
    if not under:
        shed(k, 0)


def rod(k, path, r, n=7, mat=TRIM, ends=False):
    """A bar or a pipe along a path, round to the eye with few sides."""
    k.pipe(path, r, n, mat)
    s = k.heaps[k.into][-1]
    if n < 9:
        s.f = [(c, m, 2 if g == 1 else g, None) for c, m, g, uv in s.f]
    if not ends:
        shed(k, -1, -2)


def bent(path, r, n=3):
    """A path with its corners taken round."""
    p, out = [Vector(q) for q in path], [tuple(path[0])]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = (a - b), (c - b)
        d = min(r, u.length * .45, w.length * .45)
        u, w = b + u.normalized() * d, b + w.normalized() * d
        out += [tuple(u * (1 - t) ** 2 + b * (2 * t * (1 - t)) + w * t * t) for t in (i / n for i in range(n + 1))]
    return out + [tuple(path[-1])]


def spun(k, prof, n, mats, c=(0.0, 0.0), top=None, whole=False):
    """Turned round z, no underside; what turns gently is shaded round."""
    k.lathe(prof, n, mats, c, top)
    if not whole and prof[0][0] > 1e-4:
        shed(k, -2 if prof[-1][0] > 1e-4 else -1)


def bolt(k, x, y, z, r=.02, h=.016, mat=TRIM):
    """A nut: of six sides if it is big enough for one to tell."""
    n = 6 if r > .021 else 4
    k.loft([(ring(x, y, r, n, .3), z - .004), (ring(x, y, r, n, .3), z + h)], mat)
    shed(k, -2)


def footing(k, x, y, z, w, d=None, mat=TRIM, thick=.02, bolts=4, r=.02):
    """A plate on the floor, bolted at its corners."""
    d = w if d is None else d
    k.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z - .02, z + thick, mat)
    shed(k, 0)
    e = r * 1.9
    for sx, sy in ((-1, -1), (1, 1), (1, -1), (-1, 1))[:bolts]:
        bolt(k, x + sx * (w / 2 - e), y + sy * (d / 2 - e), z + thick, r, r * .8, mat)


def grille(k, x0, x1, y, z0, z1, n, mat=TRIM, deep=.05, flip=1):
    """Leaning blades in an opening of a face that looks to -y."""
    t = (z1 - z0) / n
    for i in range(n):
        z = z0 + i * t
        v = [(x, y + a, z + b) for x in (x0, x1) for a, b in ((-.004, .10 * t), (-.004, .32 * t), (deep, .98 * t), (deep, .76 * t))]
        k.put(v, [((0, 3, 2, 1), mat, 0, None), ((4, 5, 6, 7), mat, 0, None), ((0, 1, 5, 4), mat, 0, None), ((1, 2, 6, 5), mat, 0, None), ((2, 3, 7, 6), mat, 0, None), ((3, 0, 4, 7), mat, 0, None)])
        shed(k, 0, 1, 4)


# ---- Things of the street ----

def stool(k, x, y, z, mat, h=.70, r=.17):
    """Round, on one leg; a high one has a bar for the feet."""
    k.lathe([(.19, z), (.18, z + .014)], 16, TRIM, (x, y))
    shed(k, -2)
    rod(k, [(x, y, z + .01), (x, y, z + h - .03)], .026, 7)
    if h > .6:
        for q in ((.15, .012), (.012, .15)):
            k.box(x - q[0], x + q[0], y - q[1], y + q[1], z + .27, z + .292, TRIM)
            shed(k, 0)
    k.lathe([(r, z + h - .05), (r * .96, z + h)], 14, mat, (x, y), mat, flags=(2,))
    shed(k, -2)


def bench(k, x, y, z, turn, l=3.0, mat=HULL):
    """Four slats on two bent feet, bolted down."""
    with k.at(x, y, z, turn):
        for i in range(3):
            soft_box(k, -l / 2, l / 2, -.245 + .168 * i, -.095 + .168 * i, .40, .445, mat, r=.012)
        for a in (-l * .38, l * .38):
            k.box(a - .035, a + .035, -.23, .23, .36, .402, TRIM)
            for s in (-1, 1):
                rod(k, [(a, s * .10, .37), (a, s * .19, .02)], .024, 7)
            footing(k, a, 0, 0, .10, .52, bolts=2, r=.014)


def bin_(k, x, y, z, mat, r=.24, h=.86):
    """A drum on a foot, a rim, a lid held over it."""
    k.lathe([(r * .84, z), (r * .84, z + .06)], 12, TRIM, (x, y))
    shed(k, -1, -2)
    k.lathe([(r * .97, z + .05), (r, z + .08), (r, z + h - .10)], 14, mat, (x, y), flags=(2, 1))
    shed(k, -1)
    k.lathe([(r * 1.07, z + h - .15), (r * 1.07, z + h - .09)], 14, TRIM, (x, y))
    k.lathe([(r * 1.04, z + h), (r * .98, z + h + .03), (r * .45, z + h + .085), (0, z + h + .10)], 14, mat, (x, y))
    for a in (0, 2.09, 4.19):
        rod(k, [(x + r * .9 * math.cos(a), y + r * .9 * math.sin(a), z + q) for q in (h - .1, h + .01)], .014, 3)


def crate(k, x0, x1, y0, y1, z, h, mat, full=None):
    """Of slats, open over what is heaped in it."""
    t = .018
    for i in range(2):
        a, b = z + h * (i + .06) / 2, z + h * (i + .88) / 2
        for q in ((x0, x1, y0, y0 + t), (x0, x0 + t, y0 + t, y1), (x1 - t, x1, y0 + t, y1)):
            k.box(*q, a, b, mat)
            shed(k, 0, 4)
    n, m = 5, 4
    v = [(lerp(x0 + t, x1 - t, i / n), lerp(y0 + t, y1, j / m), z + h * .74 + .055 * ((i * 7 + j * 5 + i * j) % 5) / 4 * (0 < i < n)) for j in range(m + 1) for i in range(n + 1)]
    raw(k, v, [((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i), full or mat, 2, None) for j in range(m) for i in range(n)])


def trunk(k, x0, x1, y0, y1, z, h, mat):
    """A shut case: its lid, two clasps on -y."""
    soft_box(k, x0, x1, y0, y1, z + .02, z + h * .74, mat, r=.02)
    soft_box(k, x0 - .008, x1 + .008, y0 - .008, y1 + .008, z + h * .755, z + h, mat, r=.028, n=2)
    for f in (.22, .78):
        x = lerp(x0, x1, f)
        k.box(x - .035, x + .035, y0 - .028, y0 + .01, z + h * .62, z + h * .84, TRIM)


def cabinet(k, x, y, z, turn, w, d, h, mat, feet=.08):
    """A box of the services: door in its frame, hinges, handle, blades to breathe by, a lid that throws the rain."""
    with k.at(x, y, z, turn):
        soft_box(k, -w / 2 + .03, w / 2 - .03, -d / 2 + .03, d / 2 - .02, -.02, feet + .01, TRIM, r=.006)
        soft_box(k, -w / 2, w / 2, -d / 2, d / 2, feet, h - .035, mat, r=.018, n=2, under=True)
        soft_box(k, -w / 2 - .025, w / 2 + .025, -d / 2 - .04, d / 2 + .02, h - .045, h, mat, r=.014, n=2, under=True)
        a, b, lo, hi = -w / 2 + .045, w / 2 - .045, feet + .05, h - .09
        with k.wall((0, -d / 2), (1, -d / 2)):
            soft_box(k, a, b, lo, hi, -.01, .016, mat, r=.007)
            for q in (.16, .84):
                rod(k, [(a - .004, lerp(lo, hi, q) - .05, .012), (a - .004, lerp(lo, hi, q) + .05, .012)], .011, 6, ends=True)
            soft_box(k, b - .07, b - .035, lerp(lo, hi, .46), lerp(lo, hi, .60), .01, .040, TRIM, r=.01)
        grille(k, lerp(a, b, .2), lerp(a, b, .8), -d / 2 - .030, lerp(lo, hi, .72), lerp(lo, hi, .90), 4, TRIM, .018)


def pole(k, x, y, z, h, r=.055, mat=TRIM, box=None):
    """A round pole on a bolted plate, a collar, an eye at its head; box: a switch box on it."""
    footing(k, x, y, z, .30, r=.02)
    spun(k, [(r * 1.9, z + .02), (r * 1.2, z + .13), (r * 1.15, z + 1.0), (r * .9, z + 1.05), (r * .75, z + h)], 9, mat, (x, y))
    if box is not None:
        with k.at(x, y, z, box):
            soft_box(k, -.10, .10, -r - .15, -r * .7, 1.28, 1.62, MACHINE, r=.016, under=True)
            k.box(-.08, .08, -r - .160, -r - .14, 1.31, 1.585, MACHINE)
            rod(k, [(.05, -r - .07, 1.61), (.05, -r - .07, 1.75), (.02, -r * .8, 1.82), (.02, -r * .8, 2.6)], .010, 4)


def cooler(k, x0, x1, z0, z1, y, d, mat=MACHINE, high=False):
    """An air cooler hung on a wall that looks to -y, `d` deep: its fan in a ring, blades, brackets, its pipe.
    high: never seen from close by."""
    a = y - d
    if high:
        soft_box(k, x0, x1, a, y - .02, z0, z1, mat, r=.03, under=True)
        with k.wall((0, a), (1, a)):
            r, c = .40 * (z1 - z0), (lerp(x0, x1, .36), (z0 + z1) / 2)
            spun(k, [(r, -.02), (r, .006)], 12, TRIM, c)
            k.hoop([(r * .5, .004), (r * .6, .004), (r * .55, .02)], 10, mat, c)
        return grille(k, lerp(x0, x1, .72), x1 - .06, a - .012, z0 + .08, z1 - .08, 3, TRIM, .02)
    soft_box(k, x0, x1, a, y - .06, z0, z1, mat, r=.022, n=2, under=True)
    r, cx, cz = .40 * (z1 - z0), lerp(x0, x1, .36), (z0 + z1) / 2
    with k.wall((0, a), (1, a)):
        k.hoop([(r * .97, -.006), (r * 1.08, -.006), (r * 1.06, .016), (r * .99, .016)], 16, TRIM, (cx, cz))
        spun(k, [(r, -.02), (r, .003)], 16, TRIM, (cx, cz))
        for q in (.35, .68):
            k.hoop([(r * q - .006, .010), (r * q + .006, .010), (r * q, .018)], 14, mat, (cx, cz))
        for q in range(2):
            c, t = math.cos(q * PI / 2 + .78) * r, math.sin(q * PI / 2 + .78) * r
            rod(k, [(cx - c, cz - t, .012), (cx + c, cz + t, .012)], .006, 3)
    grille(k, lerp(x0, x1, .72), x1 - .05, a - .012, z0 + .06, z1 - .06, 6, TRIM, .02)
    for x in (lerp(x0, x1, .12), lerp(x0, x1, .88)):
        k.bar((x, y + .02, z0 - .02), (x, a + .04, z0 - .02), .035, .035, TRIM)
        k.bar((x, y + .01, z0 - .30), (x, a + .10, z0 - .03), .025, .025, TRIM)
    rod(k, bent([(x1 - .10, y - .12, z0 + .02), (x1 - .10, y - .12, z0 - .22), (x1 - .10, y - .03, z0 - .30), (x1 - .10, y - .03, z0 - .9)], .06, 2), .016, 6)


def sheet(k, x0, x1, inner, outer, bays, mat, hem=.20, waves=0, sag=.045):
    """An awning's cloth, drawn over its ribs from `inner` to `outer` (y, z; it looks to -y): it sags between them, and
    hangs down in front. waves: how many times its hem goes up and down."""
    n = 2 * bays
    (ya, za), (yb, zb) = inner, outer
    rows = [(0.0, 0.0), (1.0, 0.0)]
    for d, m in ((0.0, mat), (-.012, TRIM)):
        v = []
        for t, up in rows:
            v += [(lerp(x0, x1, i / n), lerp(ya, yb, t) - (0 if d == 0 else -.006), lerp(za, zb, t) + up + d - (sag if i % 2 and t else 0)) for i in range(n + 1)]
        w = n + 1
        f = [((r_ * w + i + w, r_ * w + i + w + 1, r_ * w + i + 1, r_ * w + i), m, 2, None) for r_ in range(len(rows) - 1) for i in range(n)]
        raw(k, v, f if d == 0 else [(tuple(reversed(c)), *q) for c, *q in f])
        o = 3 * waves if waves and d == 0 else 1
        v = [(lerp(x0, x1, i / o), yb - (.004 if d == 0 else -.004), zb - .01 - q * hem * (.70 if waves and (d or i % 3 == 0) else 1.0)) for q in (1, 0) for i in range(o + 1)]
        f = [((i, i + 1, o + 2 + i, o + 1 + i), m, 0, None) for i in range(o)]
        raw(k, v, f if d == 0 else [(tuple(reversed(c)), *q) for c, *q in f])
    rod(k, [(x0 + .01, yb + .02, zb - .02), (x1 - .01, yb + .02, zb - .02)], .018, 5)


def raw(k, v, f):
    """Faces as they are given (a sheet has no inside to tell which way it looks)."""
    k.put(v, f)
    k.heaps[k.into][-1].f = list(f)


def goods(k, x0, x1, y0, y1, z, high, r, mats, few=.8):
    """What lies on a shelf, seen from -y: boxes, tins, bottles, side by side with gaps; never through one another."""
    x = x0 + r.uniform(.01, .06)
    while x < x1 - .10:
        if r.random() > few:
            x += r.uniform(.15, .40)
            continue
        what, m = r.random(), r.choice(mats)
        if what < .7:
            w = min(r.uniform(.16, .42), x1 - x - .01)
            h, y = high * r.uniform(.35, .92), r.uniform(y0, y0 + .05)
            k.box(x, x + w, y, y1 - .01, z, z + h, m)
            shed(k, 0, 4)
            x += w + r.uniform(.008, .05)
        else:
            q, h = r.uniform(.04, .06), high * r.uniform(.5, .9)
            for _ in range(r.choice((1, 2))):
                if x + 2 * q > x1:
                    break
                k.loft([(ring(x + q, y0 + q + .02, a, 6), z + t * h) for a, t in ((q, 0), (q, .70), (q * .36, 1))], m, flags=(2,))
                shed(k, -2)
                x += 2 * q + .012


def parasol(k, x, y, z, turn, mat, w=1.25, high=2.45):
    """A great umbrella on its foot: eight ribs and their stays, a sheet drawn between them, the crown where they meet."""
    with k.at(x, y, z, turn):
        rod(k, [(0, 0, 0), (0, 0, high + .02)], .022, 8)
        n = 16
        for d, m in ((0.0, mat), (-.014, TRIM)):
            v = [(0, 0, high + d)]
            for q_, drop in ((.40, .10), (.75, .26), (1.0, .46)):
                for i in range(n):
                    a, dip = TAU * i / n, i % 2
                    q = w * q_ * (.955 if dip else 1.0)
                    v.append((q * math.cos(a), q * math.sin(a), high + d - drop * w / 1.25 - (.02 * q_ if dip else 0)))
            c = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
            c += [(1 + b * n + i, 1 + b * n + n + i, 1 + b * n + n + (i + 1) % n, 1 + b * n + (i + 1) % n) for b in (0, 1) for i in range(n)]
            f = [(q, m, 1, [(v[j][0], v[j][1]) for j in q]) for q in c]  # (one unwrap, from above)
            raw(k, v, f if d == 0 else [(tuple(reversed(q)), m, g, uv[::-1]) for q, m, g, uv in f])
        for i in range(0, n, 2):
            a = TAU * i / n
            rod(k, [(0, 0, high - .62), (.5 * w * math.cos(a), .5 * w * math.sin(a), high - .165)], .008, 3)
        k.lathe([(.05, high - .67), (.05, high - .60)], 8, TRIM)
        k.lathe([(.05, high - .01), (.03, high + .05), (0, high + .10)], 8, TRIM)


def railing(k, a, b, y, h, up, mat=TRIM, kerb=.18):
    """Along the void, one length: a kerb with a round lip, flat posts on bolted plates, a round handrail, three wires."""
    soft_box(k, a, b, y - .3, y + .3, h, up + kerb, mat, r=.03)
    rod(k, [(a + .1, y + .02, up + 1.10), (b - .1, y + .02, up + 1.10)], .036, 10, ends=True)
    for z in (.40, .62, .84):
        rod(k, [(a + .1, y, up + z), (b - .1, y, up + z)], .011, 5)
    n = max(2, round((b - a) / 5.2))
    for i in range(n + 1):
        x = lerp(a + .5, b - .6, i / n)
        footing(k, x, y, up + kerb, .20, .19, bolts=2 if i in (0, n) else 0, r=.017)
        v = [(x + d, y + p, up + z) for d in (-.011, .011) for p, z in ((-.055, kerb), (.055, kerb), (.045, 1.075), (-.005, 1.075))]
        k.put(v, [((0, 3, 2, 1), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None), ((1, 2, 6, 5), TRIM, 0, None), ((3, 0, 4, 7), TRIM, 0, None)])
