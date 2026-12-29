"""Style "acier", the towns of steel: its starport, the cold anvil, and the control tower that goes with it. Floors of great
dark plates, bevelled, laid side by side in long straight rows; one straight trench of pale light that runs from one edge to the
other, down both cliffs too; the doors of the hangars, irises of armour, four leaves that turn round a square; blind blocks
lying along the trench; the tower astride it, two leaning halves with the same light between them."""
import math
import random
from kit import DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TRIM, UNDER, grown, lerp, rect, soft, turned
from mathutils import Vector
from recettes_neon import SCREEN, STALL, TUBE, coded, laid, less, stand
from recettes_neon_blocs import clip, shift, sides
from recettes_verre import dish, hem, line, raw, rod
from recettes_acier import FLOOD, HALL, ICE, at_z, beacon, dress, folded, hull, kept, machined, mast_, matters, pips, plating, shaft, slab, slot, spot, through
from recettes_acier_quartiers import globe_, holds_, lamp, radar, rail_, tank_

LOW, DEEP = 60.0, -105.0  # the floor of the trenches; the foot of it all
AXIS, HALF = 60.0, 26.0  # where the trench of light runs, all along y; half its width
W, E = AXIS - HALF, AXIS + HALF
# The floors: outline (third number: how much of a corner is cut), height, matter of its plates (the most of it, the rest), foot.
A = ((-448, -472, 40), (W, -472), (W, -21), (-190, -21), (-236, -67), (-448, -67, 22))
B = ((-472, -33, 20), (-250, -33), (-204, 13), (W, 13), (W, 472), (-472, 472, 92))
C = ((E, -472), (472, -472, 84), (472, -196), (426, -150), (E, -150))
D = ((E, -116), (440, -116), (476, -152), (476, 232, 36), (E, 232))
F = ((E, 266), (472, 266, 16), (472, 472, 60), (E, 472))
FLOORS = ((A, 94, (STONE, ROOF), 50), (B, 88, (PLATES, SHELL), 50), (C, 88, (PLATES, ROOF), 50), (D, 102, (STONE, PLATES), 50), (F, 80, (SHELL, PLATES), 50),
          # (Laid over those, a step higher.)
          (((-441, -424, 16), (-372, -424), (-372, -96, 20), (-441, -96)), 101, (HULL, HULL), 93), (((-466, 104), (-316, 104, 24), (-316, 372, 30), (-466, 372)), 95, (STONE, STONE), 87),
          (((338, -452, 14), (404, -452), (462, -394), (462, -208, 20), (338, -208)), 95, (STONE, STONE), 87), (((270, 160, 16), (470, 160), (470, 190), (434, 226), (270, 226)), 109, (HULL, HULL), 101))
# The doors: middle, width, depth, floor, quarter turns, which way they wind.
DOORS = (
    (-78, -166, 120, 160, 94, 0, 1), (-78, -362, 120, 160, 94, 0, -1), (300, 20, 120, 160, 102, 1, 1), (-92, 356, 120, 160, 88, 1, -1),
    (-206, -166, 75, 100, 94, 0, 1), (-206, -298, 75, 100, 94, 0, -1), (-96, 88, 75, 100, 88, 0, 1), (-96, 212, 75, 100, 88, 0, -1),
    (206, -300, 75, 100, 88, 0, 1), (374, 370, 75, 100, 80, 1, 1),
    (-316, -150, 45, 60, 94, 0, 1), (-316, -230, 45, 60, 94, 0, -1), (-392, 156, 45, 60, 95, 0, 1), (-392, 236, 45, 60, 95, 0, 1), (-392, 316, 45, 60, 95, 0, 1),
    (400, -256, 45, 60, 95, 0, 1), (400, -336, 45, 60, 95, 0, 1), (208, 372, 45, 60, 80, 0, 1))
# Fields of pale paint (plates of it, side by side) and bands of technique: floor, x0, x1, y0, y1.
PALE = ((88, -436, -312, 394, 456), (94, 0, 25, -466, -27), (88, 0, 25, 19, 466), (88, 276, 322, -440, -176), (102, 160, 186, -110, 150), (80, 150, 330, 290, 312))
WORKS = ((94, -366, -282, -462, -290), (94, -262, -158, -462, -372), (88, -290, -200, 300, 464), (88, -300, -270, -24, 90), (88, 150, 260, -466, -440), (102, 410, 468, -90, 150), (102, 150, 262, 176, 224), (80, 150, 430, 432, 464))


def poly(*pts):
    """An outline, its corners cut at 45 degrees by their third number."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        c = p[2] if len(p) > 2 else 0
        if not c:
            out.append((p[0], p[1]))
            continue
        for q in (pts[i - 1], pts[(i + 1) % n]):
            l = math.dist(p[:2], q[:2])
            out.append((p[0] + (q[0] - p[0]) * c / l, p[1] + (q[1] - p[1]) * c / l))
    return out


def moved(o, d):
    return shift(list(o), [d] * len(o))


# ---- Words: light and skins ----

def glow(k, pts, out, which=FLOOD, what=SCREEN):
    """Four corners alight, seen from the side `out` is on. (A screen is as bright lying as standing.)"""
    p = [Vector(q) for q in pts]
    if (p[1] - p[0]).cross(p[2] - p[0]).dot(Vector(out)) < 0:
        p.reverse()
    a, b = max(1.0, (p[1] - p[0]).length / 12), max(1.0, (p[2] - p[1]).length / 6)
    raw(k, [tuple(q) for q in p], [((0, 1, 2, 3), ENGINE, 1, coded(what * 17 + which, [(0, 0), (a, 0), (a, b), (0, b)] if what != TUBE else [(0, 0), (1, 0), (1, 1), (0, 1)]))])


def skin(k, loops, mats, lights=()):
    """Bands from loop to loop (points x, y, z), no lids: a ring that rises and comes down again. lights: the bands alight."""
    n, v, f = len(loops[0]), [tuple(p) for l in loops for p in l], []
    for b in range(len(loops) - 1):
        for j in range(n):
            i = (j + 1) % n
            c = (b * n + j, b * n + i, b * n + n + i, b * n + n + j)
            if b in lights:
                f.append((c, ENGINE, 1, coded(TUBE * 17 + lights[b], [(0, 0), (1, 0), (1, 1), (0, 1)])))
            else:
                f.append((c, mats[min(b, len(mats) - 1)], 0, None))
    raw(k, v, f)


# ---- Words: the plates of a floor ----

def tile(k, o, z, h, mat, bevel=.9):
    """One plate: its edge planed all round."""
    if len(o) < 3:
        return
    if k.near:
        k.loft([(o, z - .05), (o, z + h - .22), (moved(o, -bevel), z + h)], [TRIM, mat], mat, TRIM)
    else:
        k.loft([(o, z - .05), (o, z + h)], [TRIM], mat, TRIM)
    less(k, -2)


def pieces(o):
    """A floor of right and half right angles in convex pieces: it is cut along y where its outline turns inward."""
    n, turns = len(o), []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = o[i - 1], o[i], o[(i + 1) % n]
        if (bx - ax) * (cy - by) - (by - ay) * (cx - bx) < -1:
            turns.append(by)
    ys = sorted({min(p[1] for p in o) - 1, max(p[1] for p in o) + 1, *turns})
    return [tidy_(clip(clip(o, 0, 1, a), 0, -1, -b)) for a, b in zip(ys, ys[1:])]


def tidy_(o):
    """An outline without the points it says twice, or in the middle of a side."""
    o = [p for p, q in zip(o, o[-1:] + o[:-1]) if math.dist(p, q) > .05]
    return [b for a, b, c in zip(o[-1:] + o[:-1], o, o[1:] + o[:1]) if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > .01]


def free(box, used):
    """What is left of a box when others are taken out of it: boxes again, as tall as can be."""
    x0, x1, y0, y1 = box
    xs = sorted({x0, x1, *(min(max(u[i], x0), x1) for u in used for i in (0, 1))})
    out = []
    for a, b in zip(xs, xs[1:]):
        if b - a < .01:
            continue
        y, runs = y0, []
        for u in sorted((u for u in used if u[0] < b - .01 and u[1] > a + .01), key=lambda u: u[2]):
            if u[2] > y:
                runs.append((y, min(u[2], y1)))
            y = max(y, u[3])
        if y < y1:
            runs.append((y, y1))
        for r in runs:
            if r[1] - r[0] < .01:
                continue
            i = next((i for i, q in enumerate(out) if abs(q[1] - a) < .01 and (q[2], q[3]) == r), None)
            if i is None:
                out.append((a, b, *r))
            else:
                out[i] = (out[i][0], b, *r)
    return out


def paved(k, q, z, o, mats, r, wide=46.0, long=112.0, gap=1.7, h=.5, share=.3, even=False):
    """A box of the floor under plates: rows along the trench, broad ones and narrow ones, their corners cut here and there,
    what juts out of the outline o cut off."""
    x0, x1, y0, y1 = q
    if min(x1 - x0, y1 - y0) < 3:
        return
    xs = [x0]
    while xs[-1] < x1 - .1:
        w = wide if even else wide * r.choice((.34, .7, 1.0, 1.25))
        xs.append(x1 if x1 - xs[-1] - w < 13 else xs[-1] + w)
    for a, b in zip(xs, xs[1:]):
        slim = b - a < 20 and x1 - x0 > 40 and not even
        a, b = a + gap / 2, b - gap / 2
        y = y0
        while y < y1 - 1:
            l = min(long * r.choice((.5, .75, 1.0, 1.3)) * (.6 if slim else 1), y1 - y)
            l = y1 - y if y1 - y - l < 18 else l
            e = rect(a, b, y + gap / 2, y + l - gap / 2)
            if not slim and b - a > 22 and l > 34 and not even:
                c = [r.choice((0, 0, 0, 5, 9)) for _ in e]
                e = poly(*((*p, w) for p, w in zip(e, c)))
            for s, t in sides(o):
                nx, ny = t[1] - s[1], s[0] - t[0]
                m = math.hypot(nx, ny)
                if m > .1 and e:
                    e = clip(e, -nx / m, -ny / m, -(nx * s[0] + ny * s[1]) / m)
            e = tidy_(e)
            if len(e) > 2:
                m = mats[1] if r.random() < share else mats[0]
                g = h + r.choice((0, 0, .18, .3)) if k.near else h
                tile(k, e, z, g, m)
                if k.near:
                    fittings_(k, e, z + g, m, r)
            y += l


def fittings_(k, o, z, mat, r):
    """What one finds on a plate: lashing points along its edges, a hatch, a drain, wear."""
    x0, x1, y0, y1 = min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o)
    if len(o) != 4 or x1 - x0 < 12 or y1 - y0 < 14:
        return
    q = r.random()
    if q < .40:
        x, y, s = r.uniform(x0 + 4, x1 - 4), r.uniform(y0 + 5, y1 - 5), r.choice((1.2, 1.8))
        stand(k, x - s, x + s, y - s * .7, y + s * .7, z - .2, z + .12, r.choice((TRIM, PLATES, MACHINE)))
    elif q < .62:
        # A drain along a joint.
        x = r.choice((x0 + 2.6, x1 - 2.6))
        stand(k, x - .35, x + .35, y0 + 3, y1 - 3, z - .2, z + .1, MACHINE)
    elif q < .78:
        # Bars of paint, a code no one reads.
        x, y = r.choice((x0 + 3, x1 - 8)), r.choice((y0 + 3, y1 - 6))
        for i, w in enumerate(r.choice(((.5, 1.4, .5, .9), (1.4, .5, .5), (.9, .9, .5, 1.8)))):
            stand(k, x + i * 1.9, x + i * 1.9 + w, y, y + 3.2, z - .2, z + .1, HULL)


# ---- Words: the iris of a hangar ----

def leaves(k, w, l, c, h, z, spin, r, big, mats):
    """Four leaves that turn round a square of half side h: each lies along one side of the door and ends against the next."""
    turn = lambda q, x, y: turned([(x, y)], q * PI / 2)[0]
    for q in range(4):
        X, Y = (w / 2, l / 2) if q % 2 == 0 else (l / 2, w / 2)

        def lay(o):
            o = [turn(q, *p) for p in o]
            return o if spin > 0 else [(-x, y) for x, y in reversed(o)]
        g, t = .35, z + (.0, .45)[q % 2]
        o = [(-X + c, -Y), (h - g, -Y), (h - g, -h - g), (-X, -h - g), (-X, -Y + c)] if c else [(-X, -Y), (h - g, -Y), (h - g, -h - g), (-X, -h - g)]
        o = lay(o)
        k.loft([(o, z - 1.2), (o, t - .3), (moved(o, -.8), t)] if k.near else [(o, z - 1.2), (o, t)], [TRIM, mats[q % 2]], mats[q % 2], TRIM)
        less(k, -2)
        deep, long = Y - h, X + h
        # The bar of its closing edge, light along it: together they make a wheel.
        u = k.by(3.4, 3.8, 4) if big else 2.4
        e, i = lay(rect(-X + (c * .2 if c else 1), h - 1.2, -h - u, -h - 1.4)), None
        k.loft([(e, t - .05), (e, t + .55)], [STONE], HULL if big else STONE, TRIM)
        less(k, -2)
        a_, b_ = [turn(q, *p) for p in ((-X + 1, -h - .7), (h - 1, -h - .7))]
        if spin < 0:
            a_, b_ = (-a_[0], a_[1]), (-b_[0], b_[1])
        line(k, [(*a_, t + .12), (*b_, t + .12)], k.by(.42, .6, .8), ICE)
        if not k.near:
            continue
        # Ribs along it, hatches between, the rams that drive it.
        n = max(2, round((deep - 5) / (8.5 if big else 6.0)))
        for i in range(n):
            y = -h - 4.4 - (deep - 6) * (i + .5) / n
            x0 = -X + 1.6 + max(0.0, c - (y + Y)) if c else -X + 1.4
            e = lay(rect(x0, h - 2.0, y - .45, y + .45))
            k.loft([(e, t - .05), (e, t + (.7 if i % 3 else 1.0))], [TRIM], PLATES, TRIM)
            less(k, -2)
            if big and r.random() < .8:
                a = lerp(x0 + 3, h - 14, r.random())
                e = lay(rect(a, a + r.uniform(4, 11), y + .8, y + .8 + (deep - 6) / n * .55))
                k.loft([(e, t - .05), (e, t + .35)], [TRIM], r.choice((STONE, MACHINE, PLATES, ROOF)), TRIM)
                less(k, -2)
        for f in (.22, .62) if big else (.4,):
            x = lerp(-X + c + 2, h - 3, f)
            e = lay(rect(x - 1.1, x + 1.1, -Y + .4, -h - 4.2))
            k.loft([(e, t - .05), (e, t + 1.15)], [MACHINE], STONE, TRIM)
            less(k, -2)


def door(k, d, r):
    """The door of a hangar, shut: a collar plate of the floor, a heavy rim with light on its inner slope, and sunk in it the
    iris: one for the small ones, one within the other for the others."""
    x, y, w, l, z, q, spin = d
    big, size = w > 100, w > 60
    c, rim, q_ = w * .15, min(3.0 + w * .03, w * .095), min(1.0, w / 40)
    o = soft(0, 0, w, l, c, 1)
    with k.at(x, y, 0, q * PI / 2):
        f = lambda e: at_z_(moved(o, e))
        a = f(0)
        if k.far:
            skin(k, [a(rim * 1.6, z + .1), a(rim * 1.6, z + 1.4), a(0, z + 1.4)], [TRIM, HULL])
            skin(k, [a(1.6, z + 1.9), a(-1.2, z + 1.8)], [TRIM], {0: FLOOD})
            return
        # The collar, its corners cut wider than the door's.
        m = COLLAR(w)
        p = soft(0, 0, w + 2 * m, l + 2 * m, c + m * .75, 1)
        g = [(u, v) for u, v in p]
        i = moved(o, rim + 1.6 * q_)
        h = z + (.62 if k.near else .5)
        skin(k, [at_z(g, z - .05), at_z(g, h - .22), at_z(moved(g, -.9), h), at_z(moved(i, .5), h), at_z(i, z - .05)] if k.near else [at_z(g, z - .05), at_z(g, h), at_z(i, h)], [TRIM, STONE, STONE if size else PLATES, TRIM])
        # The rim.
        if k.near:
            skin(k, [a(rim, z - .1), a(rim, z + .7 * q_), a(rim - 1.3 * q_, z + 1.7 * q_), a(1.5 * q_, z + 1.7 * q_), a(1.15 * q_, z + 1.7 * q_), a(.15, z + .05), a(0, z - .2), a(0, z - 3.2)], [TRIM, STONE, HULL, TRIM, TRIM, TRIM, PLATES], {b: FLOOD if b and size else ICE for b in ((0, 4) if w > 30 else (4,))})
        else:
            skin(k, [a(rim, z - .1), a(rim - .3, z + 1.7), a(1.5, z + 1.7), a(0, z), a(0, z - 3.2)], [STONE, HULL, TRIM, PLATES], {0: ICE, 2: FLOOD if size else ICE})
        t = z - 1.9
        mats = (UNDER, MACHINE)
        h1 = min(w, l) * (.27 if size else .16)
        leaves(k, w - .6, l - .6, c, h1, t, spin, r, size, mats)
        if size:
            leaves(k, 2 * h1 - .6, 2 * h1 - .6, 0, h1 * .34, t + .9, -spin, r, False, (MACHINE, UNDER))
            hub, u = h1 * .34, t + 1.6
        else:
            hub, u = h1, t + .5
        # The square they turn round: a lid, light in the joint round it.
        e = rect(-hub, hub, -hub, hub)
        skin(k, [at_z(moved(e, -.2), u + .2), at_z(moved(e, -.9), u + 1.1), at_z(moved(e, -1.0), u + 1.1), at_z(moved(e, -1.5), u + 1.7)], [TRIM, TRIM, STONE], {0: ICE})
        k.loft([(moved(e, -1.5), u - 1), (moved(e, -1.5), u + 1.7)], TRIM, MACHINE, TRIM)
        less(k, -2)
        if not k.near or w < 30:
            return
        # Lamps on the cut corners of the rim, clamps along its sides, stripes at its two thresholds.
        for n, (s, e) in enumerate(sides(moved(o, rim * .5))):
            g = math.dist(s, e)
            tx, ty = (e[0] - s[0]) / g, (e[1] - s[1]) / g
            m = 1 if g < w * .3 else max(2, round(g / 14))
            for j in range(m):
                u, v = lerp(s[0], e[0], (j + .5) / m), lerp(s[1], e[1], (j + .5) / m)
                with k.at(u, v, 0, math.atan2(ty, tx)):
                    if m == 1:
                        stand(k, -2.4, 2.4, -1.2, 1.2, z + 1.6, z + 2.8, TRIM)
                        glow(k, [(-2.0, -1.25, z + 1.8), (2.0, -1.25, z + 1.8), (2.0, -1.25, z + 2.6), (-2.0, -1.25, z + 2.6)], (0, -1, 0), FLOOD, TUBE)
                        glow(k, [(-2.0, -.8, z + 2.85), (2.0, -.8, z + 2.85), (2.0, .8, z + 2.85), (-2.0, .8, z + 2.85)], (0, 0, 1), FLOOD)
                    else:
                        stand(k, -1.7, 1.7, -rim * .34, rim * .34, z + 1.6, z + 2.1, MACHINE if j % 2 else PLATES, PLATES)
        m = COLLAR(w)
        for s in (-1, 1):
            n = max(5, round(w * .56 / 5.5))
            for j in range(n):
                u = lerp(-w * .28, w * .28, (j + .5) / n)
                y0, y1 = l / 2 + rim + 2.6, l / 2 + m - 1.6
                if y1 - y0 > 2.4:
                    e = [(u - 1.2, s * y0), (u + 1.2, s * y0), (u + 1.2 + (y1 - y0) * .6, s * y1), (u - 1.2 + (y1 - y0) * .6, s * y1)]
                    e = e if s > 0 else e[::-1]
                    k.put([(*p, h + .26) for p in e], [((0, 1, 2, 3), HULL, 0, None)])


def at_z_(o):
    """An outline that waits for how far out and how high."""
    return lambda d, z: at_z(moved(o, d), z)


def COLLAR(w):
    return 14.0 if w > 100 else 10.0 if w > 60 else 7.0 if w > 30 else 3.0


def around_door(d, gap=0.0):
    x, y, w, l, z, q, _ = d
    m = COLLAR(w) + gap
    a, b = (w / 2 + m, l / 2 + m) if q % 2 == 0 else (l / 2 + m, w / 2 + m)
    return (x - a, x + a, y - b, y + b)


# ---- The trench of light ----

def lips():
    """The height of the floor on either side of the trench, by lengths of it: (side, y0, y1, z)."""
    return ((-1, -472, -21, 94), (-1, 13, 472, 88), (1, -472, -150, 88), (1, -116, 232, 102), (1, 266, 472, 80))


def canyon(k, r):
    """The trench from end to end: on its floor a ridge of light between kerbs, mains beside it, blades on its walls, light under
    its lips, beams across; at both ends it falls down the cliff."""
    y0, y1 = -462, 462
    w, v, z0, z1 = 12.0, 7.5, LOW + 3, 86.0
    with kept(k):
        n = k.by(31, 12, 1)
        for i in range(n):
            a, b = lerp(y0, y1, i / n) + (1.4 if n > 1 else 0), lerp(y0, y1, (i + 1) / n) - (1.4 if n > 1 else 0)
            for s in (-1, 1):
                glow(k, [(AXIS + s * w, a, z0), (AXIS + s * w, b, z0), (AXIS + s * v, b, z1), (AXIS + s * v, a, z1)], (s, 0, .3), FLOOD)
            glow(k, [(AXIS - v, a, z1), (AXIS + v, a, z1), (AXIS + v, b, z1), (AXIS - v, b, z1)], (0, 0, 1), FLOOD)
            for x in (-2.6, 2.6) if k.near else ():
                k.box(AXIS + x - .35, AXIS + x + .35, a, b, z1 - .1, z1 + .7, TRIM)
                less(k, 0)
            if n > 1:
                # A clamp of black steel over each joint of it.
                k.loft([(rect(AXIS - w - 2.4, AXIS + w + 2.4, b, b + 2.8), LOW), (rect(AXIS - v - 1.2, AXIS + v + 1.2, b, b + 2.8), z1 + 1.0)], TRIM, TRIM, TRIM)
                less(k, -2)
        # The two falls of light down the cliffs.
        for s in (-1, 1):
            y = s * 441
            glow(k, [(AXIS - 9, y, 5), (AXIS + 9, y, 5), (AXIS + 9, y, LOW + 1), (AXIS - 9, y, LOW + 1)], (0, s, 0), FLOOD)
            glow(k, [(AXIS - w, s * 462.2, z0), (AXIS + w, s * 462.2, z0), (AXIS + v, s * 462.2, z1), (AXIS - v, s * 462.2, z1)], (0, s, 0), FLOOD)
    for s, a, b, z in lips():
        x = AXIS + s * HALF
        with kept(k):
            # Under the lip a band of light, long as the floor.
            n = max(1, round((b - a) / k.by(60, 120, 900)))
            for i in range(n):
                u, v = lerp(a, b, i / n) + 2, lerp(a, b, (i + 1) / n) - 2
                glow(k, [(x - s * 1.3, u, z - 7.6), (x - s * 1.3, v, z - 7.6), (x - s * 1.3, v, z - 4.2), (x - s * 1.3, u, z - 4.2)], (-s, 0, 0), ICE)
        if k.far:
            continue
        # A pale kerb along it; under it blades against the light.
        for i in range(n):
            u, v = lerp(a, b, i / n) + .5, lerp(a, b, (i + 1) / n) - .5
            tile(k, rect(*sorted((x + s * 2.8, x + s * 6.6)), u, v), z, .8, HULL, .4)
        m = round((b - a) / k.by(12, 40, 1))
        for i in range(m + 1):
            y = lerp(a + 1, b - 1, i / m)
            o, t = (4.2, 1.5) if i % 5 == 0 else (2.4, .7)
            k.box(*sorted((x + s * .5, x - s * o)), y - t, y + t, LOW, z - (1.6 if i % 5 else 2.8), TRIM if i % 5 else PLATES, STONE)
            less(k, 0)
        if k.near:
            rail_(k, [(x + s * .4, a + 3), (x + s * .4, b - 3)], z, 1.1, 11)
            for h in (z - 9.5, LOW + 8):
                rod(k, [(x - s * 1.6, a + 2, h), (x - s * 1.6, b - 2, h)], .5, r.choice((STONE, TRIM)), 5)
    if k.far:
        return
    for s in (-1, 1):
        stand(k, *sorted((AXIS + s * (w + .3), AXIS + s * (w + 1.7))), y0, y1, LOW, LOW + 2.6, TRIM)
        for i, (u, R) in enumerate(((16.2, 1.3), (19.0, .9))[:k.by(2, 1, 0)]):
            rod(k, [(AXIS + s * u, y0, LOW + R + .8), (AXIS + s * u, y1, LOW + R + .8)], R, (STONE, SHELL)[i], k.by(6, 4, 3))
        for i in range(k.by(46, 0, 0)):
            y = lerp(y0 + 8, y1 - 8, (i + r.random() * .6) / 46)
            l = r.uniform(2, 8)
            stand(k, *sorted((AXIS + s * 20.6, AXIS + s * 24.6)), y, y + l, LOW, LOW + r.choice((2, 3, 5, 8)), r.choice((MACHINE, PLATES, STONE)), TRIM)
    # Beams from wall to wall, thin and dark, in pairs.
    n = k.by(15, 8, 0)
    for i in range(n):
        y = lerp(y0 + 14, y1 - 14, (i + .5) / n)
        for e in (-2.2, 2.2) if k.near else (0,):
            k.box(W - 1, E + 1, y + e - .6, y + e + .6, 66, 68, TRIM)
            less(k, 3, 5)


def fall(k, r):
    """Where the trench comes out at a cliff: blades each side of the light that falls, beams across it."""
    if k.far:
        return
    for s in (-1, 1):
        for e in (-1, 1):
            for i, u in enumerate((11.0, 15.5, 20.0)[:k.by(3, 1, 0)]):
                x = AXIS + e * u
                k.box(x - .8, x + .8, *sorted((s * 440, s * (446 + 6 * i))), DEEP, 76 - 5 * i, TRIM if i != 1 else PLATES)
                less(k, 0)
        for i in range(k.by(8, 3, 0)):
            z = lerp(10, 52, i / 7)
            k.box(AXIS - 11, AXIS + 11, *sorted((s * 440, s * 443.4)), z, z + 1.2, TRIM)


# ---- What lies along it ----

def slit(k, at, zs, j, f0, f1, z, h=1.0, which=FLOOD, out=.95):
    """A long level slit of light in side j of a mass, between two lips."""
    a, b = spot(at(z), j, f0, out), spot(at(z), j, f1, out)
    c, d = spot(at(z + h), j, f1, out), spot(at(z + h), j, f0, out)
    n = Vector(spot(at(z), j, f0, 1)) - Vector(spot(at(z), j, f0, 0))
    with kept(k):
        glow(k, [(*a, z), (*b, z), (*c, z + h), (*d, z + h)], (n.x, n.y, 0), which)
    if k.near:
        l = math.dist(a, b)
        for y in (z - .7, z + h):
            slab(k, at, zs, j, f0 - .8 / l, f1 + .8 / l, y, y + .7, out + .7, TRIM, 1.0, 0)


def monolith(k, q, z, h, r, slits, lean=3.0, ends=9.0, wide=(9, 26), top=True):
    """A blind block lying low: plated sides that lean in, ends that slope back more, slits of light, a sunk roof."""
    x0, x1, y0, y1 = q
    o = lambda d, e, c: soft((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 2 * d, y1 - y0 - 2 * e, c, 1)
    at = through([(z - 1, o(0, 0, 5)), (z + h * .62, o(lean * .45, ends * .35, 5)), (z + h, o(lean + 1.5, ends, 5))])
    zs = (z - 1, z + h * .62, z + h)
    shaft(k, at, zs, r, None, wide, .8, .14, .0, PLATES, (None, STONE, PIERS, None), over=.7 if k.near else .3, low=z + 1, pale=(STONE, PLATES, SHELL))
    for j, f0, f1, u, t, which in slits:
        slit(k, at, zs, j, f0, f1, z + u, t, which)
    if k.far:
        return
    # (Its roof: a rim, a long trough down the middle full of plant, plates each side.)
    e = at(z + h)
    hull(k, [at_z(e, z + h - .1), at_z(grown(e, -.8), z + h + .9), at_z(grown(e, -1.8), z + h + .9), at_z(grown(e, -2.0), z + h + .1)], [STONE, HULL, TRIM], ROOF, TRIM)
    less(k, -2)
    b = (min(p[0] for p in e) + 3.4, max(p[0] for p in e) - 3.4, min(p[1] for p in e) + 4, max(p[1] for p in e) - 4)
    machined(k, b, z + h + .1, r, 1.15, .4, 1.8, False)


def bridge_(k, y, w, z0, z1, r, which=ICE):
    """A way over the trench, closed: a blind tube of plates, a slit of light each side."""
    for s in (-1, 1) if not k.far else ():
        glow(k, [(W - 3, y + s * (w / 2 + .1), z0 + 2.2), (E + 3, y + s * (w / 2 + .1), z1 + 2.2), (E + 3, y + s * (w / 2 + .1), z1 + 3.2), (W - 3, y + s * (w / 2 + .1), z0 + 3.2)], (0, s, 0), which)
    a, b = (W - 4, y, z0 + 2.4), (E + 4, y, z1 + 2.4)
    k.bar(a, b, w, 5.4, PLATES, STONE)
    if k.near:
        for i in range(6):
            t = (i + .5) / 6
            x, z = lerp(a[0], b[0], t), lerp(a[2], b[2], t)
            k.box(x - .5, x + .5, y - w / 2 - .7, y + w / 2 + .7, z - 3.2, z + 3.3, TRIM)


def viaduct(k, r, z=112.0, y=-4.0):
    """The way of the trains, from the station to the west edge over the dark trench, on blades."""
    x0, x1 = -478.0, 104.0
    w = 15.0
    k.box(x0, x1, y - w / 2, y + w / 2, z - 3.4, z, PLATES, ROOF)
    for s in (-1, 1):
        with kept(k):
            glow(k, [(x0, y + s * (w / 2 + .75), z - 1.1), (x1, y + s * (w / 2 + .75), z - 1.1), (x1, y + s * (w / 2 + .75), z - .3), (x0, y + s * (w / 2 + .75), z - .3)], (0, s, 0), ICE)
        k.box(x0, x1, *sorted((y + s * (w / 2 - .9), y + s * (w / 2 + .7))), z - 2.4, z + 1.7, STONE, HULL)
    if k.far:
        return
    for i in range(k.by(9, 5, 0)):
        x = lerp(x0 + 26, 18, i / k.by(8, 4, 1))
        b = LOW if x > -470 else 40
        k.loft([(rect(x - 2.6, x + 2.6, y - 8, y + 8), b), (rect(x - 1.7, x + 1.7, y - 5, y + 5), z - 9), (rect(x - 2.2, x + 2.2, y - w / 2, y + w / 2), z - 3.3)], [PLATES, STONE], TRIM, TRIM)
        less(k, -1, -2)
    if k.near:
        for s in (-1, 1):
            for e in (-1, 1):
                u = y + s * 3.6 + e * .9
                k.box(x0, x1, u - .15, u + .15, z - .1, z + .3, TRIM)
                less(k, 0, 3, 5)


# ---- The cliffs ----

def mouth(k, x, w, y0, y1, r, sill=9.0):
    """In the frame of a wall: a hangar that opens on the void, shut: a frame with cut corners, four leaves with ribs, a sill."""
    c = 7.0
    o = lambda d: [(x + c - d * .4, y0 - d), (x + w - c + d * .4, y0 - d), (x + w + d, y0 + c - d * .4), (x + w + d, y1 - c + d * .4), (x + w - c + d * .4, y1 + d), (x + c - d * .4, y1 + d), (x - d, y1 - c + d * .4), (x - d, y0 + c - d * .4)]
    p = lambda d, z: [(a, b, z) for a, b in o(d)]
    if not k.near:
        skin(k, [p(4, -1), p(4, 4), p(0, 4), p(0, .3)], [TRIM, STONE, TRIM])
        k.put(p(0, .3), [(tuple(range(8)), PLATES, 0, None)])
        glow(k, [(x + c, y1 - 2.6, .6), (x + w - c, y1 - 2.6, .6), (x + w - c, y1 - .6, .6), (x + c, y1 - .6, .6)], (0, 0, 1), FLOOD)
        k.box(x - 2, x + w + 2, y0 - 5, y0 - 3, -1, sill - .5, TRIM, DECK)
        return
    skin(k, [p(4.4, -1), p(4.4, 3), p(3.2, 4.4), p(.9, 4.4), p(.5, 4.0), p(0, 3.4), p(0, .2)], [TRIM, STONE, HULL, TRIM, TRIM, PLATES], {4: ICE})
    n = 5
    for i in range(n):
        a, b = lerp(x, x + w, i / n) + .3, lerp(x, x + w, (i + 1) / n) - .3
        e = [q for q in o(0)]
        e = clip(clip(e, 1, 0, a), -1, 0, -b)
        d = .9 if i % 2 else 1.6
        k.plate(e, -.5, d, TRIM, PLATES if i % 2 else STONE)
        for j in range(3):
            u = lerp(a, b, (j + .5) / 3)
            k.box(u - .45, u + .45, y0 + 2 + c * (i in (0, n - 1)), y1 - 4 - c * (i in (0, n - 1)), d - .1, d + .8, TRIM)
            less(k, 0)
        k.box(a + .6, b - .6, lerp(y0, y1, .30), lerp(y0, y1, .30) + 1.6, d + .3, d + 1.1, HULL)
        less(k, 0)
    glow(k, [(x + c, y1 - 2.6, 2.0), (x + w - c, y1 - 2.6, 2.0), (x + w - c, y1 - .9, 2.0), (x + c, y1 - .9, 2.0)], (0, 0, 1), FLOOD)
    k.box(x - 2, x + w + 2, y0 - 7, y0 - 4.2, -1, sill, TRIM, DECK)
    for u in (x + 1, x + w - 1):
        k.box(u - .8, u + .8, y0 - 14, y0 - 6, -1, sill * .45, STONE)
        less(k, 0)
        k.box(u - .4, u + .4, y0 - 4.1, y0 - 2.0, sill - 1.4, sill - .6, LAMP)


def cliff(k, a, b, r, seq):
    """A side of the port over the void, from a to b: great blades from the deep to the floors; between them, in turn: "m" the
    mouth of a hangar, "l" banks of louvres, "p" mains, "." blind plates, with galleries and slits of light."""
    l = math.dist(a, b)
    n = len(seq)
    with k.wall(a, b):
        for i in range(n + 1):
            u = lerp(4, l - 4, i / n)
            with k.upright():
                k.loft([(rect(u - 3.4, u + 3.4, -8.4, 1), DEEP), (rect(u - 2.6, u + 2.6, -7, 1), 20), (rect(u - 1.8, u + 1.8, -3.6, 1), LOW + 3)], [UNDER, STONE], TRIM, TRIM)
            less(k, -2, 2, 6)
            if k.near:
                glow(k, [(u - .3, 6, 8.0), (u + .3, 6, 8.0), (u + .3, 20, 7.1), (u - .3, 20, 7.1)], (0, 0, 1), ICE, TUBE)
        for i, c in enumerate(seq):
            x0, x1 = lerp(4, l - 4, i / n) + 5, lerp(4, l - 4, (i + 1) / n) - 5
            w = x1 - x0
            # The gallery under the floors: a storey alight behind its rail, now and then a door.
            with kept(k):
                glow(k, [(x0, 51.5, 2.0), (x1, 51.5, 2.0), (x1, 53.0, 2.0), (x0, 53.0, 2.0)], (0, 0, 1), (ICE, FLOOD)[i % 2])
            if k.far:
                continue
            k.box(x0, x1, 48.4, 49.6, -1, 5.2, TRIM, DECK)
            less(k, 0)
            k.box(x0, x1, 54.4, 56.0, -1, 4.0, STONE)
            less(k, 0)
            if k.near:
                k.box(x0, x1, 50.6, 50.75, 5.0, 5.15, TRIM)
                for j in range(round(w / 7)):
                    u = lerp(x0 + 1, x1 - 1, j / max(1, round(w / 7) - 1))
                    k.box(u - .1, u + .1, 49.5, 54.6, 4.9, 5.2, TRIM)
                    less(k, 0)
            if c == "m":
                m = min(w - 14, 74)
                mouth(k, (x0 + x1 - m) / 2, m, 13, 40, r)
            elif c == "l":
                m = max(1, round(w / 26))
                for j in range(m):
                    u0, u1 = lerp(x0, x1, j / m) + 3, lerp(x0, x1, (j + 1) / m) - 3
                    k.box(u0, u1, 16, 42, -1, 2.4, TRIM)
                    less(k, 0)
                    for e in range(k.by(9, 0, 0)):
                        y = lerp(17.5, 39, e / 8)
                        k.box(u0 + .8, u1 - .8, y, y + 1.3, 2.3, 3.6, MACHINE if e % 3 else STONE)
                        less(k, 0)
            elif c == "p":
                for j in range(k.by(7, 3, 0)):
                    u, R = lerp(x0 + 4, x1 - 4, (j + r.random() * .5) / 6.5), r.choice((.7, 1.0, 1.5))
                    rod(k, [(u, 47, -1), (u, 45, 2 + R), (u, -100, 2 + R)], R, r.choice((STONE, TRIM, SHELL)), k.by(6, 4, 3))
                    if k.near:
                        for y in (34, 12, -20):
                            k.box(u - R - .5, u + R + .5, y, y + 1.2, -1, 2 + 2 * R + .4, TRIM)
                            less(k, 0)
            else:
                # A blind plate over the others, a slit of light standing in it.
                k.box(x0 + w * .08, x0 + w * .60, 8, 44, -1, 2.6, STONE)
                less(k, 0)
                k.box(x0 + w * .64, x0 + w * .94, 0, 37, -1, 3.4, PLATES)
                less(k, 0)
                glow(k, [(x0 + w * .615, 6, 2.0), (x0 + w * .63, 6, 2.0), (x0 + w * .63, 42, 2.0), (x0 + w * .615, 42, 2.0)], (0, 0, 1), FLOOD)
            if k.near:
                # Storeys lower down: ledges, short slits, boxes that cling.
                for j in range(4):
                    y, u = r.choice((-12, -34, -58, -80)), r.uniform(x0, x1 - 16)
                    k.box(u, u + r.uniform(10, 24) * min(1, w / 60), y, y + r.uniform(3, 9), -1, r.uniform(1.6, 3.6), r.choice((MACHINE, STONE, PLATES)), TRIM)
                    less(k, 0)
        for y, d in ((-2.0, 4.6), (-46.0, 3.4)) if not k.far else ():
            k.box(1, l - 1, y, y + 1.6, -1, d, TRIM, DECK)
            less(k, 0)


# ---- The tower ----

def tower(k, z0, z1, tall, low, r, under=6.0, mast=26.0):
    """Two plated blades astride the light, that lean on one another; one breaks off lower, its head the deck of the radars; the
    other goes on, and bears the watch room, a cold band all round. z1: the top of the taller; x across the trench. tall, low:
    their profiles: (share of the height, outer side, inner side, half depth)."""
    inner, deep = tall[0][2], tall[0][3]
    crotch, short = tall[1][0], low[-1][0]
    H = z1 - z0
    up = lambda t: z0 + H * t

    def outline(x0, x1, y, side):
        c = min(4.0, (x1 - x0) * .22, y * .5)
        o = soft((x0 + x1) / 2, 0, x1 - x0, 2 * y, c, 1)
        return o if side < 0 else [(-p, q) for p, q in reversed(o)]
    knots = lambda prof, side: [(up(t), outline(-a, -i, y, side)) for t, a, i, y in prof]
    watch = up(.80)
    made = []
    for prof, side in ((tall, -1), (low, 1)):
        ks = knots(prof, side)
        ks = [(ks[0][0] - under, ks[0][1])] + ks
        at, zs = through(ks), tuple(z for z, _ in ks)
        if side < 0:
            zs = zs[:-1] + (watch - 1.6,)
        shaft(k, at, zs, r, None, (3.5, 9), .6, .16, .09, PLATES, (None, STONE, PIERS, None), over=3.4 if k.near else .5, low=z0 + 1)
        made.append((at, zs))
        if not k.far:
            # Service decks: a dark cut, its lip, a slit of light in it, on the sloping face.
            j = 5 if side < 0 else 7
            for t in ((.20, .40, .60) if side < 0 else (.16, .34, .50)):
                z = up(t)
                o = at(z)
                hull(k, [at_z(grown(o, .35), z), at_z(grown(o, .5), z + .6), at_z(grown(o, .5), z + 1.8), at_z(grown(at(z + 2.4), .1), z + 2.4)], [TRIM, STONE, STONE], ROOF, TRIM)
                less(k, -1, -2)
                hem(k, grown(o, .55), z + .3, k.by(.13, .25, .4), ICE)
                if k.near:
                    e = grown(o, .42)
                    rail_(k, [*e, e[0]], z + 1.8, 1.0, 3.2)
                    for i in range(5):
                        # On the ledge: cabinets, ears, a lamp.
                        j, f = r.randrange(0, 8), r.uniform(.15, .75)
                        l = math.dist(o[j], o[(j + 1) % 8])
                        if l > 7:
                            slab(k, at, zs, j, f, f + r.uniform(1.2, 3.0) / l, z + 2.2, z + r.uniform(4, 7), r.uniform(.8, 1.5), r.choice((MACHINE, STONE, PLATES)), .6, .2)
            for j in (1, 3, 5, 7):
                pips(k, at, j, .15, .85, z0 + 6, zs[-1] - 8, r, 8)
    (at, zs), (at2, zs2) = made
    # The light between them, from the crotch up; over the lower one it goes on, up the bare side of the taller.
    a, b, c = up(crotch), up(short - .01), watch - 2
    depth = lambda z: min(max(p[1] for p in at(z)), max(p[1] for p in at2(min(z, zs2[-1]))))
    with kept(k):
        for s in (-1, 1):
            ks = [a, up((crotch + short) / 2), b]
            for u, v in zip(ks, ks[1:]):
                y0, y1 = s * (depth(u) - 1.6), s * (depth(v) - 1.6)
                glow(k, [(-2.2, y0, u), (2.2, y0, u), (2.2, y1, v), (-2.2, y1, v)], (0, s, 0), FLOOD)
            # The walls of the gate, a slot of light up each.
            for e in (-1, 1):
                p, q = (e * (inner - .6), s * deep * .45, up(.02)), (e * 2.4, s * deep * .40, a - 3)
                x = Vector((0, 1, 0)) * .6
                glow(k, [tuple(Vector(p) - x), tuple(Vector(p) + x), tuple(Vector(q) + x), tuple(Vector(q) - x)], (-e, 0, -.4), ICE)
        k.box(-2.2, .3, -1.3, 1.3, b - 1, c, TRIM)
        x_ = k.heaps[k.into][-1]
        x_.f = [(f[0], ENGINE, 1, coded(SCREEN * 17 + FLOOD, [(0, 0), (1, 0), (1, 6), (0, 6)])) for f in x_.f[2:]]
    # A slot of light up the outer side of each, from the foot to the head.
    for (at_, zs_), j in zip(made, (5, 7)):
        o_ = at_(zs_[1])
        j = min(range(len(o_)), key=lambda i: (o_[i][0] + o_[(i + 1) % len(o_)][0]) * (1 if at_ is at else -1))
        slot(k, at_, zs_, j, .5, zs_[0] + under + 6, zs_[-1] - 3, 1.3, FLOOD, 1.1, .9)
    # Down each of the two long faces the rails of a lift, its cabins, a light on each.
    if k.near:
        for (at_, zs_), s in zip(made, (-1, 1)):
            for m in (-1, 1):
                j = min(range(8), key=lambda i: (at_(zs_[1])[i][1] + at_(zs_[1])[(i + 1) % 8][1]) * m)
                hs = [zs_[0] + under] + [z for z in zs_[1:-1]] + [zs_[-1] - 2]
                for f in (.70, .80) if s < 0 else (.22, .32):
                    rod(k, [(*spot(at_(z), j, f, 1.1), z) for z in hs], .16, TRIM, 4)
                for i in range(9):
                    z = lerp(hs[0] + 3, hs[-1] - 6, i / 8)
                    f0, f1 = (.68, .82) if s < 0 else (.20, .34)
                    slab(k, at_, zs_, j, f0, f1, z, z + (.6 if i % 3 else 3.4), 1.3 if i % 3 else 2.0, TRIM if i % 3 else STONE, .5, 0)
                    if i % 3 == 0:
                        o_ = at_(z + 1.4)
                        lamp(k, *spot(o_, j, (f0 + f1) / 2, 2.1), z + 1.4, .22, ICE)
    # The deck of the radars, on the head of the lower one.
    e, z = at2(zs2[-1]), zs2[-1]
    if not k.far:
        hull(k, [at_z(e, z - .1), at_z(grown(e, .3), z + .5), at_z(grown(e, .3), z + 1.5), at_z(grown(e, -.5), z + 1.5), at_z(grown(e, -.6), z + .4)], [TRIM, STONE, HULL, TRIM], ROOF, TRIM)
        less(k, -2)
        hem(k, grown(e, .4), z + .9, k.by(.12, .25, .4), ICE)
        x0, x1, y1 = min(p[0] for p in e), max(p[0] for p in e), max(p[1] for p in e)
        w = x1 - x0
        globe_(k, x0 + w * .55, y1 * .52, z + .4, min(w * .30, y1 * .34))
        radar(k, x0 + w * .5, -y1 * .15, z + .4, w * .95, .5, 3.4)
        if k.near:
            dish(k, x0 + w * .62, -y1 * .66, z + .4, w * .20, -.6, .7)
            stand(k, x0 + w * .12, x0 + w * .34, -y1 * .8, -y1 * .3, z + .4, z + 2.6, MACHINE, TRIM)
            mast_(k, x0 + w * .82, y1 * .1, z + .4, H * .07, r, 2)
    # The watch room.
    o, h = at(watch), H * .036 + 1.2
    g = lambda d, zz: at_z(grown(o, d), zz)
    hull(k, [g(-.9, watch - 1.7), g(-.9, watch - .9), g(.2, watch - .5), g(.2, watch)], [TRIM, STONE, STONE], ROOF, TRIM)
    less(k, -2)
    if k.far:
        with kept(k):
            skin(k, [g(-.9, watch), g(0, watch + h)], [TRIM], {0: FLOOD})
    else:
        hull(k, [g(-1.6, watch - .1), g(-.8, watch + h + .1)], TRIM)
        less(k, -1, -2)
        lo, hi = grown(o, -1.3), grown(o, -.3)
        for j in range(8):
            p, q, s, t = lo[j], lo[(j + 1) % 8], hi[(j + 1) % 8], hi[j]
            l = math.dist(p, q)
            n_ = Vector((q[1] - p[1], p[0] - q[0], 0))
            with kept(k):
                glow(k, [(*p, watch + .5), (*q, watch + .5), (*s, watch + h - .1), (*t, watch + h - .1)], n_, FLOOD)
            m = max(1, round(l / k.by(1.9, 5, 5)))
            for i in range(m + 1 if k.near else m):
                u = i / m
                k.bar((lerp(p[0], q[0], u), lerp(p[1], q[1], u), watch), (lerp(t[0], s[0], u), lerp(t[1], s[1], u), watch + h), .22, .36, TRIM)
                less(k, 0, 1)
    v = watch + h
    hull(k, [g(-.8, v - .1), g(.25, v + .3), g(.25, v + 1.5), g(-.7, v + 2.0)], [TRIM, STONE, HULL], ROOF, TRIM)
    if not k.far:
        less(k, -2)
        hem(k, grown(o, .35), v + .7, k.by(.13, .25, .4), FLOOD)
        rail_(k, [*grown(o, -.8), grown(o, -.8)[0]], v + 2.0, 1.1, 2.6)
    # Its head: the blade goes on, finer, and is cut aslant.
    xs = [p[0] for p in o]
    x0, x1, y = min(xs), max(xs), max(p[1] for p in o)
    l0 = outline(x0 + 2.4, x1 - .2, y - 2.6, -1)
    l1 = outline(lerp(x0, x1, .52), x1 - .2, y * .42, -1)
    m = max(p[0] for p in l1)
    top = [(*p, z1 - (m - p[0]) * 1.5) for p in l1]
    hull(k, [at_z(l0, v + 1.8), top], [PLATES], STONE, TRIM)
    less(k, -2)
    with kept(k):
        a, b = Vector((x1 - .1, 0, v + 2.4)), Vector((m + .1, 0, z1 - 1.5))
        u = Vector((0, .5, 0))
        glow(k, [tuple(a - u), tuple(a + u), tuple(b + u), tuple(b - u)], (1, 0, 0), ICE)
    if not k.far:
        for t in (.3, .6):
            q = [(lerp(a_[0], b_[0], t), lerp(a_[1], b_[1], t)) for a_, b_ in zip(l0, l1)]
            zz = [lerp(v + 1.8, c_[2], t) for c_ in top]
            hull(k, [[(*p, z_) for p, z_ in zip(grown(q, .22), zz)], [(*p, z_ + .8) for p, z_ in zip(grown(q, .2), zz)]], TRIM)
            less(k, -1, -2)
        if k.near:
            stand(k, x0 + .9, x0 + 2.2, -y * .3, y * .3, v + 1.9, v + 4.4, MACHINE, TRIM)
            dish(k, x0 + 1.6, y * .62, v + 1.9, 1.2, 2.4, .5)
            mast_(k, x0 + 1.4, -y * .62, v + 1.9, H * .08, r, 2)
    k.cap = z1 + mast
    mast_(k, m - 1.0, 0, z1 - 2, mast, r, 3)
    if not k.far:
        mast_(k, m - 2.4, y * .22, z1 - 5, mast * .5, r, 1)


# ---- The port ----

def spatioport(k, p, s):
    r = random.Random(s * 197 + 64)
    outs = [(poly(*o), z, mats, foot) for o, z, mats, foot in FLOORS]
    base = poly((-464, -464, 62), (W, -464), (W, -440), (E, -440), (E, -464), (464, -464, 78), (464, 464, 56), (E, 464), (E, 440), (W, 440), (W, 464), (-464, 464, 92))
    with k.heap("body"):
        q = random.Random(7)
        P = [plating(q, math.dist(a, b), (9, 30), 1.6, .16, .09, (None, None, PIERS, STONE), 6) if math.dist(a, b) > 60 and not k.far else [(0.0, 1.0, 0.0, None)] for a, b in sides(base)]
        P = [[(a, b, d, m) for a, b, d, m in ps] for ps in P]
        hull(k, [folded(base, P, z) for z in (DEEP, 0, LOW)], [UNDER, PLATES], ROOF, TRIM, matters(P))
        for o, z, mats, foot in outs:
            ds = [-.4 if abs(a[0] - b[0]) < .1 and a[0] in (W, E) else -7.0 for a, b in sides(o)]
            i = shift(o, ds)
            if foot > 60:
                i = moved(o, -2.4)
                k.loft([(i, foot), (i, z - 4.6), (o, z - 3.4), (o, z - 1.6), (moved(o, -1.6), z)] if not k.far else [(o, foot), (o, z)], [TRIM, TRIM, STONE, HULL], MACHINE if k.near else mats[0], TRIM)
            elif k.far:
                k.loft([(o, 50), (o, z)], PLATES, mats[0], TRIM)
            else:
                k.loft([(i, 50), (i, z - 11), (o, z - 6.5), (o, z - 2.2), (moved(o, -2.2), z)], [PIERS, TRIM, PLATES, STONE], MACHINE if k.near else mats[0], TRIM)
    if not k.far:
        with k.heap("cut"):
            for d in DOORS:
                x, y, w, l, z, q, _ = d
                with k.at(x, y, 0, q * PI / 2):
                    o = soft(0, 0, w + .2, l + .2, w * .15, 1)
                    k.loft([(o, z - 3), (o, z + 5)], MACHINE, MACHINE, MACHINE)
    if k.near:
        # (So that what is under the plates is cut in sound triangles.)
        for o, z, _, _ in outs:
            k.inlay(z, MACHINE, [(rect(x, x + 58, y, y + 58), MACHINE) for x in range(-450, 450, 60) for y in range(-450, 450, 60) if all(holds_(o, u, v) for u in (x - 6, x + 64) for v in (y - 6, y + 64))])
    with laid(k):
        if k.near:
            dress(k, lambda z: base, (DEEP, 0, LOW), P, r, 1.6, .55, -96, 3, (STONE, PLATES, PIERS, SHELL))
        canyon(k, r)
        fall(k, r)
        for d in DOORS:
            door(k, d, random.Random(r.random()))
        floors(k, outs, r)
        along_it(k, r)
        with k.at(AXIS, 120, 0):
            tower(k, 90, 272, ((0, 52, 26.5, 22), (.22, 33, 2, 18), (.60, 20.5, 2, 13), (.80, 16.5, 2, 10.5)), ((0, 47, 26.5, 20), (.22, 29, 2, 16.5), (.62, 13.5, 2, 10)), r, 8, 24)
        viaduct(k, r)
        edges(k, outs, base, r)
        upon(k, r)


def floors(k, outs, r):
    """The plates of every floor, the pale fields among them, the bands of technique."""
    if k.far:
        for z, x0, x1, y0, y1 in PALE:
            k.put([(x, y, z + .5) for x, y in rect(x0, x1, y0, y1)], [((0, 1, 2, 3), HULL, 0, None)])
        return
    over = [(min(p[0] for p in o) - .8, max(p[0] for p in o) + .8, min(p[1] for p in o) - .8, max(p[1] for p in o) + .8, foot) for o, _, _, foot in outs if foot > 60]
    for o, z, mats, foot in outs:
        doors = [around_door(d, .8) for d in DOORS if d[4] == z]
        pale = [q[1:] for q in PALE if q[0] == z]
        works = [q[1:] for q in WORKS if q[0] == z]
        above = [q[:4] for q in over if abs(q[4] - z) < 2]
        for e in pieces(o):
            # (A hand's breadth inside its edge; the kerb of the trench keeps its place.)
            i = shift(e, [-7.4 if abs(a[0] - b[0]) < .1 and a[0] in (W, E) else -3.4 for a, b in sides(e)]) if foot < 60 else moved(e, -2.8)
            box = (min(p[0] for p in i), max(p[0] for p in i), min(p[1] for p in i), max(p[1] for p in i))
            if box[1] < box[0]:
                continue
            for q in free(box, [u for u in doors + pale + works + above if u[0] < box[1] and u[1] > box[0] and u[2] < box[3] and u[3] > box[2]]):
                paved(k, q, z, i, mats, r)
            for q in pale:
                q = (max(q[0], box[0]), min(q[1], box[1]), max(q[2], box[2]), min(q[3], box[3]))
                if q[1] - q[0] > 2 and q[3] - q[2] > 2:
                    paved(k, q, z, i, (HULL, HULL), r, 26, 84, 1.2, .55, even=True)
        for q in works:
            machined(k, q, z, r, 1.7, .30, 2.6)


def along_it(k, r):
    """The blind blocks on the banks of the trench; the ways across."""
    L, I = FLOOD, ICE
    for q, z, h, slits in (
            ((98, 140, -458, -166), 88, 28, ((7, .05, .95, 8, 1.6, L), (7, .3, .8, 17, 1.0, I), (3, .1, .9, 5, 3.6, L), (3, .1, .55, 16, 1.0, I))),
            ((102, 146, -106, 72), 102, 23, ((7, .08, .92, 7, 1.4, L), (3, .1, .9, 6, 3.0, L))),
            ((104, 138, 170, 226), 102, 14, ((7, .1, .9, 5, 1.2, L), (3, .2, .9, 5, 1.0, I))),
            ((98, 138, 280, 458), 80, 32, ((7, .06, .94, 9, 1.6, L), (7, .1, .5, 20, 1.0, I), (3, .1, .9, 5, 3.2, L)))):
        monolith(k, q, z, h, r, slits)
    for y, w, a, b in ((-404, 10, 97, 93), (-232, 13, 97, 93), (40, 9, 106, 106), (330, 11, 90, 86)):
        bridge_(k, y, w, a, b, r)
    canopy_(k, 141, -420, -210, 88, r)
    canopy_(k, 147, -90, 56, 102, r)
    canopy_(k, 139, 300, 440, 80, r)


def canopy_(k, x, y0, y1, z, r, deep=17.0, h=9.5):
    """Where people come out: a long plate that leans out of the block on blades, light under it."""
    v = [(x - 4, y0, z + h + 1.2), (x + deep, y0 + 8, z + h + 3.2), (x + deep, y1 - 8, z + h + 3.2), (x - 4, y1, z + h + 1.2)]
    hull(k, [v, [(a, b, c + 1.1) for a, b, c in v]], [STONE], HULL, TRIM)
    if k.far:
        return
    glow(k, [(x + deep + .1, y0 + 9, z + h + 3.4), (x + deep + .1, y1 - 9, z + h + 3.4), (x + deep + .1, y1 - 9, z + h + 4.0), (x + deep + .1, y0 + 9, z + h + 4.0)], (1, 0, 0), FLOOD)
    glow(k, [(x + 2, y0 + 6, z + h + 1.0), (x + 2, y1 - 6, z + h + 1.0), (x + 8, y1 - 6, z + h + 1.7), (x + 8, y0 + 6, z + h + 1.7)], (0, 0, -1), FLOOD)
    n = round((y1 - y0) / k.by(17, 40, 40))
    for i in range(n + 1):
        y = lerp(y0 + 8, y1 - 8, i / n)
        hull(k, [[(x - 3, y - .5, z - .1), (x + 5, y - .5, z - .1), (x + 5, y + .5, z - .1), (x - 3, y + .5, z - .1)], [(x - 3, y - .5, z + h + 1.2), (x + deep - 1, y - .5, z + h + 2.8), (x + deep - 1, y + .5, z + h + 2.8), (x - 3, y + .5, z + h + 1.2)]], TRIM)
        less(k, -1, -2)


def edges(k, outs, base, r):
    for o, z, _, foot in outs:
        dz = 4.6 if foot < 60 else 3.1
        for a, b in sides(o):
            if math.dist(a, b) < 14 or abs(a[0] - b[0]) < .1 and a[0] in (W, E):
                continue
            with kept(k):
                n = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized() * .12
                d = (Vector(b) - Vector(a)).normalized() * 3
                u, v = Vector((*a, 0)) + n + Vector((*d, 0)), Vector((*b, 0)) + n - Vector((*d, 0))
                glow(k, [(u.x, u.y, z - dz), (v.x, v.y, z - dz), (v.x, v.y, z - dz + k.by(1.1, 1.3, 1.6)), (u.x, u.y, z - dz + k.by(1.1, 1.3, 1.6))], n, ICE)
            i = moved([a, b, (b[0] + (a[1] - b[1]), b[1] + (b[0] - a[0])), (a[0] + (a[1] - b[1]), a[1] + (b[0] - a[0]))], -2.6)
            rail_(k, i[:2], z, 1.1, 11)
    seqs = {0: ".pm", 1: "", 5: "", 6: "lm.", 7: "", 8: ".mpml.", 9: "", 10: ".ml", 14: "pml.", 15: "", 16: ".lm.mp"}
    for j, (a, b) in enumerate(sides(base)):
        l = math.dist(a, b)
        if l < 60:
            continue
        n = max(1, round(l / 105))
        cliff(k, a, b, r, ("m" if l > 90 and l < 120 else "") or "".join(((".ml", "pm.", "lm.")[j % 3] * 5)[:n]))


def dado(k, a, b, z, r):
    """The wall under the lip of a floor, from the trench up: posts, between them slits of light, louvres, plates, a main."""
    l = math.dist(a, b)
    n = max(1, round(l / k.by(13, 40, 1)))
    with k.wall(a, b):
        for i in range(n):
            u, w, h = l * i / n, l / n, z - 11
            k.box(u, u + 1.3, LOW, h + 3.4, -1, 2.2 if i % 4 else 4.4, PLATES if i % 4 else STONE)
            less(k, 0, 1, 2)
            q = r.random()
            if q < .34:
                y = r.choice((LOW + 5, h - 3.4))
                glow(k, [(u + 2.6, y, .5), (u + w - 1.4, y, .5), (u + w - 1.4, y + 1.1, .5), (u + 2.6, y + 1.1, .5)], (0, 0, 1), r.choice((ICE, FLOOD)))
            elif not k.near:
                continue
            elif q < .62:
                y0, y1 = LOW + r.uniform(1, 4), h - r.uniform(0, 5)
                k.box(u + 2.2, u + w - 1.0, y0, y1, -1, r.uniform(.6, 1.5), r.choice((MACHINE, STONE, SHELL)))
                less(k, 0)
            elif q < .8:
                for e in range(3):
                    y = lerp(LOW + 3, h - 3, e / 2)
                    k.box(u + 2.0, u + w - .8, y, y + 1.6, -1, 1.2, TRIM)
                    less(k, 0)


def bars_(k, x0, x1, y, z, turn=False):
    """Three dark bars across a pale lane."""
    for d, w in ((0, 1.0), (2.4, 3.0), (6.8, 1.0)):
        q = (x0, x1, y + d, y + d + w) if not turn else (y + d, y + d + w, x0, x1)
        stand(k, *q, z, z + 1.0, TRIM, PLATES)


def arrow_(k, x, y, w, z, s=1):
    """A chevron of dark plates that looks up the trench (s: or down)."""
    for e in (-1, 1):
        o = [(x, y + s * w * .5), (x + e * w * .5, y), (x + e * w * .5, y - s * w * .26), (x, y + s * w * .24)]
        k.loft([(o if e * s < 0 else o[::-1], z), (o if e * s < 0 else o[::-1], z + 1.0)], TRIM, PLATES, TRIM)
        less(k, -2)


def gully(k, q, top, r):
    """What fills a dark trench: mains, tanks, plant shoulder to shoulder, a line of lamps along each wall."""
    if k.far:
        return
    x0, x1, y0, y1 = q
    machined(k, q, LOW, r, 1.9, .2, 5.0)
    if k.near:
        for u, R in ((.2, 1.4), (.3, 1.0), (.8, 1.2)):
            y = lerp(y0, y1, u)
            rod(k, [(x0, y, LOW + 6.5), (x1, y, LOW + 6.5)], R, r.choice((STONE, SHELL, TRIM)), 6)
        for i in range(round((x1 - x0) / 44)):
            x = x0 + 44 * i + r.uniform(6, 36)
            tank_(k, x, lerp(y0, y1, .55), LOW, 5.0, r.uniform(9, 15), r, i % 3)
    for i in range(round((x1 - x0) / 60)):
        x = x0 + 60 * i + 14
        k.box(x, x + 1.6, y0 - 6, y1 + 6, LOW + 14, LOW + 16, TRIM)


def guide(k, a, b, z, dash=0):
    """A line of light let into the floor, whole or in dashes, between two low blades."""
    l = math.dist(a, b)
    n = max(1, round(l / dash)) if dash else max(1, round(l / 120))
    with k.at(a[0], a[1], 0, math.atan2(b[1] - a[1], b[0] - a[0])):
        for i in range(n):
            u, v = l * i / n + .4, l * (i + (.42 if dash else 1)) / n - .4
            w = k.by(.5, .6, .8)
            glow(k, [(u, -w, z + 1.0), (v, -w, z + 1.0), (v, w, z + 1.0), (u, w, z + 1.0)], (0, 0, 1), ICE if dash else FLOOD)
            if k.near:
                stand(k, u - .3, v + .3, -w - .35, w + .35, z, z + .92, TRIM)


def upon(k, r):
    gully(k, (-440, -232, -58, -38), 88, r)
    gully(k, (-180, 24, -16, 8), 88, r)
    gully(k, (96, 418, -145, -121), 88, r)
    gully(k, (96, 462, 238, 261), 80, r)
    if k.far:
        return
    for o, z, _, foot in FLOORS:
        if foot > 60:
            continue
        o = poly(*o)
        i = shift(o, [-.4 if abs(a[0] - b[0]) < .1 and a[0] in (W, E) else -7.0 for a, b in sides(o)])
        for (a, b), (c, d) in zip(sides(o), sides(i)):
            if not (abs(a[0] - b[0]) < .1 and a[0] in (W, E)) and math.dist(c, d) > 20:
                dado(k, c, d, z, r)
    # The ledge at the west, under the first floor: plant all along.
    machined(k, (-462, -443, -396, -72), LOW, r, 1.7, .25, 3.4)
    # What is painted on the pale lanes and fields.
    for y in (-440, -370, -300, -230, -160, -90, 52, 190, 262, 334, 406):
        bars_(k, 1.4, 23.6, y, 94 if y < 0 else 88)
    for y in (-420, -330, -240):
        bars_(k, 277.4, 320.6, y, 88)
    for y in (-80, 0, 80):
        bars_(k, 161.4, 184.6, y, 102)
    for y in (-360, -330, -300, -200, -170, -140):
        arrow_(k, -406.5, y, 34, 101)
    for x in (300, 330, 360):
        bars_(k, 164, 222, x, 109, True)
    for y in (410, 428):
        arrow_(k, -374, y, 30, 88)
    # Lines of light along the lanes, and from them to the doors.
    for x, y0, y1, z, dash in ((-1.5, -466, -28, 94, 0), (-1.5, 20, 462, 88, 0), (274.4, -438, -178, 88, 0), (323.6, -438, -178, 88, 0), (158.4, -108, 148, 102, 0), (187.6, -108, 148, 102, 0),
                               (-156, -462, -60, 94, 20), (-262, -270, -26, 94, 16), (-150.6, 30, 276, 88, 20), (-306, 110, 376, 88, 20), (268, -440, -200, 88, 20), (404, -52, 92, 102, 16), (146, 282, 424, 80, 16)):
        guide(k, (x, y0), (x, y1), z, dash)
    for y, x0, x1, z, dash in ((314.6, 150, 330, 80, 0), (436, -186, 2, 88, 16), (-268, -300, -170, 94, 14), (-62, 200, 400, 102, 16)):
        guide(k, (x0, y), (x1, y), z, dash)
    # On the calm floor bars of paint side by side, none as long as the next: they lead where the trench leads.
    for x, w, y0, y1, z in ((-272, 2, 104, 262, 88), (-266, 5, 76, 278, 88), (-257, 2, 40, 286, 88), (-251, 9, 28, 250, 88), (-238, 2, 60, 290, 88), (-232, 4, 24, 236, 88), (-224, 2, 90, 270, 88),
                            (-278, 2, -440, -386, 94), (236, 2, -150 - 100, -160, 88)):
        k.loft([(rect(x, x + w, y0, y1), z), (rect(x, x + w, y0, y1), z + .98)], [TRIM], HULL, TRIM)
        less(k, -2)
        if w > 4:
            line(k, [(x + w + .9, y0 + 6, z + .95), (x + w + .9, y1 - 6, z + .95)], k.by(.3, .5, .7), ICE)
    # Blades that take the breath of what lifts off; masts one steers by.
    for x, y0, y1, z, h, s in ((400, -50, 90, 102, 13, 1), (-176, 290, 424, 88, 12, -1), (-150, -440, -290, 94, 9, -1), (330, -440, -216, 88, 10, -1), (440, 326, 414, 80, 11, 1)):
        n = round((y1 - y0) / k.by(8.5, 20, 40))
        for i in range(n):
            fin_(k, x, lerp(y0, y1, (i + .5) / n), z, h, 6.4 if k.near else 15, s)
        stand(k, x - 2, x + 2, y0, y1, z, z + 1.3, PLATES, STONE)
    for x, y, z, h in ((-272, -118, 94, 46), (-272, -196, 94, 40), (-272, -274, 94, 34), (-302, 392, 88, 52), (-302, 426, 88, 44), (-302, 460, 88, 36), (146, -132 + 24, 102, 38), (404, 150, 102, 56), (404, 118, 102, 46), (276, -456, 88, 42), (456, 458 - 40, 80, 40), (12, 452, 88, 48)):
        blade_(k, x, y, z, h, r)


def blade_(k, x, y, z, h, r):
    """A mast: a thin blade of plates that grows finer, a line of light up two of its sides, a red lamp."""
    o = lambda f: [(x - 1.1 * f, y - 4.4 * f), (x + 1.1 * f, y - 4.4 * f), (x + 1.1 * f, y + 2.2 * f), (x - 1.1 * f, y + 2.2 * f)]
    k.loft([(o(1), z), (o(.62), z + h * .55), (o(.22), z + h)], PLATES, STONE, TRIM)
    less(k, -2)
    for s in (-1, 1):
        glow(k, [(x + s * 1.16, y - 2.6, z + 4), (x + s * 1.16, y - 1.8, z + 4), (x + s * .74, y - 1.1, z + h * .55), (x + s * .74, y - 1.7, z + h * .55)], (s, 0, 0), ICE, TUBE)
    if k.near:
        stand(k, x - 2.6, x + 2.6, y - 6, y + 4, z, z + 1.6, PLATES, STONE)
        for f in (.3, .55, .8):
            u = lerp(1, .3, f)
            stand(k, x - 1.5 * u - .5, x + 1.5 * u + .5, y - 4.8 * u, y + 2.6 * u, z + h * f, z + h * f + .7, TRIM)
        beacon(k, x, y - .6, z + h + .3, .4)


def flight_(k, x0, x1, y0, y1, z0, z1):
    """Steps from y0 up to y1, their sides, a line of light at the foot of each side."""
    if not k.near:
        return
    n = round((z1 - z0) / .55)
    for i in range(n):
        a, b = sorted((lerp(y0, y1, i / n), y1))
        stand(k, x0, x1, a, b, z0, lerp(z0, z1, (i + 1) / n), TRIM, STONE)
        less(k, 2, 4)
    for x in (x0 - .35, x1 + .35):
        k.bar((x, y0, z0 + .5), (x, y1, z1 + .5), .5, 1.3, STONE)
        less(k, 0, 1)
        line(k, [(x, y0, z0 + 1.3), (x, y1, z1 + 1.3)], .1, ICE)


def tour_port(k, p, s):
    """The tower by itself, the sister of the one on the port: a foot of two floors of plates with cut corners, parted by the same
    trench of light, that falls down both sides of it; the two blades astride it, the watch room, the deck of the radars."""
    r = random.Random(s * 211 + 56)
    G = 8.0  # half the trench
    base = poly((-39.5, -42, 9), (-G, -42), (-G, -34), (G, -34), (G, -42), (42, -42, 9), (42, 42, 15), (G, 42), (G, 34), (-G, 34), (-G, 42), (-39.5, 42, 5))
    left, right = poly((-43, -43, 12), (-G, -43), (-G, 43), (-43, 43, 7)), poly((G, -43), (43, -43, 9), (43, 43, 15), (G, 43))
    hatch = (-27, -27, 18, 20, 47, 0, 1)
    with k.heap("body"):
        q = random.Random(5)
        P = [plating(q, math.dist(a, b), (4, 12), .8, .18, .12, (None, None, PIERS, STONE), 3) if math.dist(a, b) > 20 and k.near else [(0.0, 1.0, 0.0, None)] for a, b in sides(base)]
        hull(k, [folded(base, P, z) for z in (-91, 0, 32)], [UNDER, PLATES], ROOF, TRIM, matters(P))
        for o, z in ((left, 47), (right, 52)):
            i = shift(o, [-.3 if abs(a[0] - b[0]) < .1 and abs(a[0]) == G else -2.0 for a, b in sides(o)])
            k.loft([(i, 28), (i, z - 7), (o, z - 5), (o, z - 1.4), (moved(o, -1.4), z)] if not k.far else [(o, 28), (o, z)], [PIERS, TRIM, PLATES, STONE] if not k.far else PLATES, MACHINE if k.near else ROOF, TRIM)
    if not k.far:
        with k.heap("cut"):
            x, y, w, l, z = hatch[:5]
            o = soft(x, y, w + .2, l + .2, w * .15, 1)
            k.loft([(o, z - 3), (o, z + 5)], MACHINE, MACHINE, MACHINE)
    with laid(k):
        if k.near:
            dress(k, lambda z: base, (-91, 0, 32), P, r, .8, 2.4, -84, 27, (STONE, PLATES, PIERS, SHELL))
        # The light: a ridge between the two floors, a fall at each end.
        with kept(k):
            for e in (-1, 1):
                glow(k, [(e * 3.4, -34, 33), (e * 3.4, 34, 33), (e * 1.8, 34, 39), (e * 1.8, -34, 39)], (e, 0, .3), FLOOD)
                glow(k, [(-3.4, e * 34.3, 5), (3.4, e * 34.3, 5), (3.4, e * 34.3, 33), (-3.4, e * 34.3, 33)], (0, e, 0), FLOOD)
            glow(k, [(-1.8, -34, 39), (1.8, -34, 39), (1.8, 34, 39), (-1.8, 34, 39)], (0, 0, 1), FLOOD)
            for x, z in ((-G + .4, 47), (G - .4, 52)):
                glow(k, [(x, -41, z - 4.4), (x, 41, z - 4.4), (x, 41, z - 2.6), (x, -41, z - 2.6)], (-x, 0, 0), ICE)
        with k.at(0, 11, 0):
            tower(k, 49, 236, ((0, 38, 9.2, 26), (.20, 28.5, 1.8, 21), (.58, 19.5, 1.8, 14.5), (.80, 15.5, 1.8, 11)), ((0, 33.5, 9.2, 24), (.20, 25, 1.8, 19), (.60, 12.8, 1.8, 11)), r, 3, 22)
        if k.far:
            return
        for e in (-1, 1):
            for i, u in enumerate((4.6, 6.2)[:k.by(2, 1, 0)]):
                for m in (-1, 1):
                    k.box(m * u - .3, m * u + .3, *sorted((e * 34, e * (38 + 2 * i))), -91, 36 - 3 * i, TRIM)
                    less(k, 0)
            for i in range(k.by(6, 2, 0)):
                k.box(-4.4, 4.4, *sorted((e * 34, e * 35.2)), 8 + 4.6 * i, 8.7 + 4.6 * i, TRIM)
        for i in range(k.by(9, 4, 0)):
            y = lerp(-31, 31, i / k.by(8, 3, 1))
            k.loft([(rect(-4.4, 4.4, y - .6, y + .6), 32), (rect(-2.3, 2.3, y - .6, y + .6), 39.6)], TRIM, TRIM, TRIM)
            less(k, -2)
        # The floors: plates, a pale lane along the trench, rails, light under the edges.
        door(k, hatch, random.Random(3))
        for o, z, lane, used in ((left, 47, (-13.5, -G - 1.6), [around_door(hatch, .5)]), (right, 52, (G + 1.6, 13.5), [])):
            i = shift(o, [-1.8] * len(o))
            box = (min(p[0] for p in i), max(p[0] for p in i), -41, 41)
            tile(k, rect(*lane, -40.8, 40.8), z, .5, HULL, .4)
            box = (box[0], lane[0], *box[2:]) if lane[0] < 0 else (lane[1], box[1], *box[2:])
            for q in free(box, used):
                paved(k, q, z, i, (ROOF, STONE), r, 13, 26, .6, .35)
            for a, b in sides(o):
                n = Vector((b[1] - a[1], a[0] - b[0], 0)).normalized() * .1
                with kept(k):
                    glow(k, [(a[0] + n.x, a[1] + n.y, z - 3.4), (b[0] + n.x, b[1] + n.y, z - 3.4), (b[0] + n.x, b[1] + n.y, z - 2.7), (a[0] + n.x, a[1] + n.y, z - 2.7)], n, ICE)
                if math.dist(a, b) > 8:
                    rail_(k, [spot([a, b], 0, .04, -1.3), spot([a, b], 0, .96, -1.3)], z, 1.1, 3)
        # Up from one floor to the other, over the trench; the way in, in the foot of the tall blade.
        k.box(-G - 1, G + 1, -26, -21, 45.8, 47.4, TRIM, STONE)
        for y in (-26, -21):
            k.box(-G - 1, G + 1, y - .2, y + .2, 47, 48.5, STONE)
            glow(k, [(-G, y * 1.0 + (.3 if y > -23 else -.3), 46.3), (G, y + (.3 if y > -23 else -.3), 46.3), (G, y + (.3 if y > -23 else -.3), 46.8), (-G, y + (.3 if y > -23 else -.3), 46.8)], (0, 1 if y > -23 else -1, 0), ICE)
        with k.at(G + .2, -23.5, 0, -PI / 2):
            flight_(k, -2.2, 2.2, .6, 8.5, 47.2, 52.4)
        for x, z in ((-23, 47), (22, 52)):
            stand(k, x - 5.4, x + 5.4, -16.6, -8, z, z + 6.0, PLATES, STONE)
            glow(k, [(x - 3.6, -16.75, z + .3), (x + 3.6, -16.75, z + .3), (x + 3.6, -16.75, z + 4.2), (x - 3.6, -16.75, z + 4.2)], (0, -1, 0), HALL, STALL)
            hull(k, [[(x - 6, -20.4, z + 5.2), (x + 6, -20.4, z + 5.2), (x + 6, -8, z + 6), (x - 6, -8, z + 6)], [(x - 6, -20.4, z + 5.8), (x + 6, -20.4, z + 5.8), (x + 6, -8, z + 7), (x - 6, -8, z + 7)]], STONE, HULL, TRIM)
            glow(k, [(x - 5.8, -20.5, z + 5.3), (x + 5.8, -20.5, z + 5.3), (x + 5.8, -20.5, z + 5.7), (x - 5.8, -20.5, z + 5.7)], (0, -1, 0), FLOOD)
            for u in range(k.by(4, 0, 0)):
                k.box(x - 3.7 + 2.4 * u, x - 3.4 + 2.4 * u, -17.1, -16.5, z, z + 5.4, TRIM)
        # What stands on the floors: plant behind, fins, lamps on their masts.
        machined(k, (16, 34, 34.5, 41), 52.4, r, .7, .25, 2.2)
        machined(k, (-38, -16, 38, 41.5), 47.4, r, .7, .25, 1.8)
        machined(k, (28, 40, -38, -24), 52.4, r, .8, .25, 2.0)
        if k.near:
            for i in range(4):
                fin_(k, 18 + 3.4 * i, -36, 52, 9 - 1.4 * i, 3.6)
            for x, y, z in ((-39, -26, 47), (38, 20, 52), (-10.6, -39, 47)):
                k.box(x - .14, x + .14, y - .14, y + .14, z, z + 8, TRIM)
                glow(k, [(x - 1.1, y - .2, z + 8), (x + 1.1, y - .2, z + 8), (x + 1.1, y - .2, z + 8.4), (x - 1.1, y - .2, z + 8.4)], (0, -1, 0), FLOOD, TUBE)
        # The walls under them: the mouth of a hangar, slits, mains, blades.
        with k.wall((-39.5, 35), (-39.5, -30)):
            mouth(k, 14, 38, 5, 24, r, 5.0)
        with k.wall((42, -33), (42, 27)):
            for i in range(k.by(5, 2, 0)):
                rod(k, [(8 + 5 * i, 30, -1), (8 + 5 * i, 28.6, 1.3), (8 + 5 * i, -88, 1.3)], (1.1, .8, .8, 1.1, .6)[i], (STONE, TRIM, SHELL, STONE, TRIM)[i], k.by(6, 4, 3))
            k.box(38, 56, 8, 27, -1, 1.7, STONE)
            less(k, 0)
            glow(k, [(34.5, 6, 1.2), (35.2, 6, 1.2), (35.2, 28, 1.2), (34.5, 28, 1.2)], (0, 0, 1), FLOOD)
        for a, b in (((-30, -42), (-G, -42)), ((G, -42), (33, -42)), ((27, 42), (G, 42)), ((-G, 42), (-35, 42))):
            l = math.dist(a, b)
            with k.wall(a, b):
                k.box(1, l - 1, 26.2, 27, -1, 2.2, TRIM, DECK)
                glow(k, [(2, 28.4, .9), (l - 2, 28.4, .9), (l - 2, 29.6, .9), (2, 29.6, .9)], (0, 0, 1), (ICE, FLOOD)[a[1] > 0])
                k.box(l * .12, l * .5, 4, 22, -1, 1.6, STONE)
                less(k, 0)
                k.box(l * .56, l * .9, -6, 17, -1, 1.2, PLATES)
                less(k, 0)
        # The storey under the floors: long slits between two lips, plates over the joint.
        for o, z in ((left, 47), (right, 52)):
            q = shift(o, [-.3 if abs(a[0] - b[0]) < .1 and abs(a[0]) == G else -2.0 for a, b in sides(o)])
            for j, (a, b) in enumerate(sides(q)):
                l = math.dist(a, b)
                if l < 9 or abs(a[0] - b[0]) < .1 and abs(a[0]) < 10:
                    continue
                f = lambda _, q=q: q
                cut = r.uniform(.35, .65)
                for u0, u1, y in ((.06, cut - .03, z - 11.5), (cut + .03, .94, z - 14.5)):
                    slit(k, f, (28, z), j, u0, u1, y, 1.1, ICE if y > z - 12 else FLOOD, .7)
                if k.near:
                    for i in range(int(l / 7)):
                        u = r.uniform(.03, .85)
                        slab(k, f, (28, z - 7), j, u, min(.97, u + r.uniform(2.4, 6) / l), z - 19, z - r.uniform(16.4, 17.6), r.uniform(.4, .9), r.choice((STONE, PLATES, MACHINE)), .5, .4)
                        u = r.uniform(.03, .85)
                        slab(k, f, (28, z - 7), j, u, min(.97, u + r.uniform(1.4, 5) / l), z - 9.4, z - 7.2, r.uniform(.4, .8), r.choice((STONE, PLATES, TRIM)), .5, .4)
        # What ties it to the port: a closed gangway, two ducts.
        k.box(41, 44.7, -4, 3, 48.6, 53.6, PLATES, STONE)
        for y in (-4.15, 3.15):
            glow(k, [(43, y, 50.6), (44.6, y, 50.6), (44.6, y, 51.5), (43, y, 51.5)], (0, y, 0), ICE)
        for x in (-30, -26):
            k.box(x - 1.2, x + 1.2, 41, 44.7, 40, 43, STONE)


def fin_(k, x, y, z, h, w, s=1):
    """A wall that takes the breath of what lifts off, thin, leaning."""
    hull(k, [[(x - .4, y - w / 2, z), (x + .4, y - w / 2, z), (x + .4, y + w / 2, z), (x - .4, y + w / 2, z)], [(x + s * h * .3 - .2, y - w * .30, z + h), (x + s * h * .3 + .2, y - w * .30, z + h), (x + s * h * .3 + .2, y + w * .5, z + h), (x + s * h * .3 - .2, y + w * .5, z + h)]], PLATES, HULL, TRIM)
    less(k, -2)
