"""Style "acier": the homes in steps, six megablocks that stand for one another in the quarters where people live (sortes.py: gradin1 to
gradin6). One idea in all of them: slopes MADE of cells. A dwelling is a steel box out of a works, one like another; they are set side by
side on the steps of a slope, some drawn out, some in line, some missing (a loggia alight); the roof of each is the terrace of the one above.
Service shafts, stairs and bridges of cells hold the slopes together. Six figures: a valley, an octagon round a court, a mill of four
slopes, a frame on four feet, one great slope, a carpet of small spirals. See recettes_acier.py for the matters."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, TRIM, WATER, lerp, rect, ring
from mathutils import Vector
from recettes_neon import STALL, TUBE, coded, laid, less, stand
from recettes_verre import line, raw, sheet, strip
from recettes_acier import AMBER, HALL, ICE, WARM, ground, kept, mast_

F = 4.0    # a storey (that of the windows in BANDS: floors are at multiples of it)
W = 7.0    # a cell, along the slope
OUT = 1.8  # how far one is drawn out


# ---- Words: lights and panes ----

def pane(k, a, b, u0, u1, z0, z1, d, what):
    """On the wall from a to b (left to right from outside): a flat face, d out of it. what: a matter, or a light: "lamp" (small and
    soft), "room" (someone at home: a ceiling, a back wall), or the number of a line of light."""
    m, uv = what, None
    if what == "lamp":
        m = LAMP
    elif what == "room":
        m, uv = ENGINE, coded(STALL * 17 + HALL + int(abs(u0 * 7 + z0 * 3 + a[0] + a[1])) % 4, [(.1, 5.6), (2.6, 5.6), (2.6, 7.9), (.1, 7.9)])
    elif what < 30:
        m, uv = ENGINE, coded(TUBE * 17 + what, [(0, 0), (1, 0), (1, 1), (0, 1)])
    with k.wall(a, b):
        raw(k, [(u0, z0, d), (u1, z0, d), (u1, z1, d), (u0, z1, d)], [((0, 1, 2, 3), m, 1 if uv else 0, uv)])


def who(r, share=.5):
    """What is behind a window: more than half of them sleep."""
    if r.random() > share:
        return WATER
    return r.choice(("room", "room", "room", "lamp", "lamp", "lamp", WARM, WARM, AMBER, ICE))


def window(k, r, a, b, u0, u1, z, d, share=.5, frame=True):
    """The great window of a cell: dark metal round it, two sashes, one wider than the other."""
    if frame:
        pane(k, a, b, u0 - .3, u1 + .3, z + .55, z + 3.2, d + .05, TRIM)
    w = who(r, share)
    pane(k, a, b, u0, u1, z + .85, z + 2.9, d + .11, w)
    if w != WATER:
        m = lerp(u0, u1, r.choice((.34, .5, .66)))
        pane(k, a, b, m - .1, m + .1, z + .85, z + 2.9, d + .16, TRIM)


def band(k, x0, x1, y0, y1, z, mat=HULL):
    """A field of paint on a roof: what makes the figure of a block from high up, at all distances."""
    with kept(k):
        raw(k, [(x0, y0, z + .14), (x1, y0, z + .14), (x1, y1, z + .14), (x0, y1, z + .14)], [((0, 1, 2, 3), mat, 0, None)])


def side_(q, n):
    """The wall on side n (-y, +x, +y, -x) of a box (x0, x1, y0, y1)."""
    c = rect(*q)
    return c[n], c[(n + 1) % 4]


# ---- Words: the order of the cells ----

def rules(kind, r, gaps=.06):
    """How a house sets its cells, one rule from its foot to its head. rule(file, storey): 1 drawn out, 0 in line, -1 missing."""
    seed = r.randrange(10 ** 6)

    def rule(j, i):
        if gaps and random.Random(seed + 131 * j + i).random() < gaps:
            return -1
        return ((i + j) % 2, i // 2 % 2, (j + 1) % 2, int((i + j) % 3 == 0), int((i - j) % 4 < 2))[kind % 5]
    return rule


# ---- Words: slopes ----

def bank(k, r, z, n, x0, step, back, y0, y1, rule, ends=None, mat=STONE, wall=BANDS, sides=(PLATES, PLATES), share=.5, group=3, top=ROOF, out=OUT, shop=False, w_=W, dim=1.0, pad=0.0, pale=None, floor=DECK, things=False):
    """One house of a slope, in its frame: it climbs along +x from x0, one storey each `step`, n storeys; its back upright at `back`; from y0
    to y1, each end moved by ends(x) (mitres). Its front is made of cells. pale(file, storey): where the rail is painted, a line one sees
    from above."""
    e_ = ends or (lambda x: 0.0)
    Y = lambda x: (y0 - e_(x), y1 + e_(x))
    X = [x0 + step * i for i in range(n)]
    g = k.by(1, 2, group)
    low = list(range(0, n, g))
    H = z + F * n
    prof = [(x0, z), (back, z), (back, H), (X[low[-1]], H)]
    for a, b in zip(low[::-1], low[::-1][1:]):
        prof += [(X[a], z + F * a), (X[b], z + F * a)]
    m = len(prof)
    v = [(x, Y(x)[0], h) for x, h in prof] + [(x, Y(x)[1], h) for x, h in prof]
    f = [(tuple(range(m)), sides[0], 0, None), (tuple(reversed(range(m, 2 * m))), sides[1], 0, None)]
    for i in range(1, m):
        j = (i + 1) % m
        flat = abs(prof[i][1] - prof[j][1]) < .01
        f.append(((j, i, m + i, m + j), (top if i == 2 else floor) if flat else BANDS if i == 1 else wall, 0, None))
    with kept(k):
        k.put(v, f)
    if not k.near:
        for a in low:
            u0, u1 = Y(X[a])
            l, h = u1 - u0, z + F * a
            if pale and k.lod == 1 and any(pale(0, b) and pale(1, b) for b in range(a, a + g)):
                band(k, X[a] - .1, X[a] + 1.0, u0, u1, h + F * min(g, n - a) + .3)
            A, B = (X[a], u1), (X[a], u0)
            if k.far:
                with kept(k):
                    pane(k, A, B, l * .12, l * r.uniform(.5, .8), h + 1.0, h + 2.4, .4, "lamp")
                continue
            c = max(1, round(l / (2 * w_)))
            for j in range(c):
                # (From a hundred cells a few, and their lights.)
                a0 = l * j / c + r.uniform(.3, l / c * .4)
                if r.random() < .55:
                    with kept(k):
                        k.box(X[a] - out, X[a] + .1, u1 - a0 - w_ * .94, u1 - a0, h + F * r.choice((0, 1)), h + F * 2, mat, DECK)
                        less(k, 0, 3)
                    d = out + .12
                else:
                    d = .15
                q = who(r, .85 * dim)
                if q != WATER:
                    with kept(k):
                        b0 = a0 + r.uniform(.6, 2.4)
                        pane(k, A, B, b0, b0 + r.choice((2.4, 3.4, 5.0)), h + F + .8, h + F + 2.8, d, q)
                if r.random() < .4 * dim:
                    with kept(k):
                        pane(k, A, B, lerp(0, l, (j + .3) / c), lerp(0, l, (j + .75) / c), h + .8, h + 2.7, out + .2 if d > 1 else .15, who(r, 1))
        return
    for i in range(n):
        x, h = X[i], z + F * i
        u0, u1 = Y(x)[0] + pad, Y(x)[1] - pad
        m = max(1, round((u1 - u0) / w_))
        c = (u1 - u0) / m
        for j in range(m):
            a, e = u0 + c * j, rule(j, i)
            s = x - (out if e > 0 else 0)
            A, B = (s, a + c), (s, a)
            if e > 0:
                k.box(s, x + .1, a + .14, a + c - .14, h - .06, h + F, HULL if r.random() < .035 else mat, floor)
                less(k, 0, 3)
            if shop and i == 0:
                pane(k, A, B, .5, c - .5, h + .3, h + 3.3, .1, "room" if r.random() < .7 else AMBER)
            elif e < 0:
                pane(k, A, B, .3, c - .3, h + .15, h + 3.4, .08, r.choice(("room", "lamp", "room")))
            else:
                w = c * r.choice((.46, .58, .66))
                b = r.choice((.9, c - w - .9))
                window(k, r, A, B, b, b + w, h, 0, share, e > 0)
            if e >= 0 and i and (2 * i + 3 * j) % 7 == 0:
                # A shade over the terrace, painted.
                u = r.choice((.12, .3)) * c
                p = [(s - 1.7, a + u, h + 2.6), (s - .02, a + u, h + 3.25), (s - .02, a + u + c * .5, h + 3.25), (s - 1.7, a + u + c * .5, h + 2.6)]
                raw(k, p + [(x_, y_, z_ - .08) for x_, y_, z_ in p], [((0, 3, 2, 1), HULL, 0, None), ((4, 5, 6, 7), HULL, 0, None)])
            elif things and i and (3 * i + 5 * j) % 4 < 2:
                # What people keep on theirs: a cabin, a chest, a machine.
                u, w_b = c * r.choice((.15, .5)), r.choice((1.2, 1.9, 2.6))
                k.box(s - 2.6, s - 1.3, a + u, a + u + w_b, h - .05, h + r.choice((.9, 1.5, 2.3)), r.choice((mat, MACHINE, PLATES, HULL)), r.choice((STONE, TRIM, HULL)))
                less(k, 0)
            # The rail of the terrace over it: what one sees from the street, its hand rail, its inner side (some with a line of light).
            t, y = h + F, (a + .1, a + c - .1)
            v = [(s - .06, y[0], t - .5), (s - .06, y[1], t - .5), (s - .06, y[1], t + 1.0), (s - .06, y[0], t + 1.0), (s + .3, y[1], t + 1.0), (s + .3, y[0], t + 1.0), (s + .3, y[1], t), (s + .3, y[0], t)]
            k.put(v, [])
            q = k.heaps[k.into][-1]
            q.f = [((1, 0, 3, 2), STONE, 0, None), ((2, 3, 5, 4), HULL if pale and pale(j, i) else STONE, 0, None), ((4, 5, 7, 6), STONE, 0, None)]
            if r.random() < .30 * dim:
                b = y[0] + c * r.choice((.1, .4))
                raw(k, [(s + .36, b, t + .3), (s + .36, b + c * .45, t + .3), (s + .36, b + c * .45, t + .6), (s + .36, b, t + .6)], [((0, 1, 2, 3), LAMP, 0, None)])


def plugged(k, r, a, b, z, tops, rule, out=1.9, mat=STONE, w_=W, share=.45, few=1.0, low=0, skip=()):
    """Cells plugged in a wall, from a to b: the backs and the ends of the slopes, the stacks. tops(from, to): how many storeys the wall
    has there. skip: files where something else stands."""
    l = math.dist(a, b)
    m = max(1, round(l / w_))
    c = l / m
    if k.far:
        return
    for j in range(m):
        if j in skip:
            continue
        n = int(tops(c * j, c * (j + 1)))
        for i in range(low, n):
            e, h = rule(j, i), z + F * i
            if not k.near:
                if r.random() > .13 * few:
                    continue
                with k.wall(a, b), kept(k):
                    if e > 0:
                        k.box(c * j + .2, c * (j + 1) - .2, h + .1, min(h + 2 * F, z + F * n) - .1, -.1, out, mat, STONE)
                        less(k, 0, 1)
                q = who(r, .9)
                if q != WATER:
                    with kept(k):
                        pane(k, a, b, c * (j + .2), c * (j + .8), h + .9, h + 2.8, out + .1 if e > 0 else .12, q)
                continue
            if r.random() > few:
                continue
            if e > 0:
                with k.wall(a, b):
                    k.box(c * j + .18, c * (j + 1) - .18, h + .14, h + F - .14, -.1, out, HULL if r.random() < .04 else mat, STONE)
                    less(k, 0)
            if e < 0:
                pane(k, a, b, c * j + .5, c * (j + 1) - .5, h + .3, h + 3.4, .1, r.choice(("room", "lamp")))
                continue
            w = c * r.choice((.4, .55, .62))
            u = c * j + r.choice((.9, c - w - .9))
            window(k, r, a, b, u, u + w, h, out if e > 0 else .06, share, e > 0)


def roof(k, r, x0, x1, y0, y1, h, head=True, tanks=2, plant=3):
    """What stands on a last roof: a rail, a stair head with its door lit, tanks, plant in a row."""
    if k.far:
        return
    cap = getattr(k, "cap", 90) - .5
    if k.near:
        for q in ((x0, x1, y0, y0 + .3), (x0, x1, y1 - .3, y1), (x1 - .3, x1, y0, y1)):
            stand(k, *q, h, h + 1.0, STONE)
    w, d = x1 - x0, y1 - y0
    t = min(h + 3.3, cap)
    c = lerp(y0, y1, r.choice((.28, .72)))
    if head and w > 5 and d > 6:
        with kept(k):
            stand(k, x1 - 5.2, x1 - 1.4, c - 2.3, c + 2.3, h, t, PLATES, STONE)
        if k.near:
            pane(k, (x1 - 5.2, c + 2.3), (x1 - 5.2, c - 2.3), 1.0, 2.5, h + .1, h + 2.4, .08, WARM)
    e = lerp(y0, y1, .72 if c < (y0 + y1) / 2 else .22)
    for i in range(k.by(tanks, min(tanks, 1), 0)):
        k.lathe([(1.4, h + (.5 if k.near else -.1)), (1.4, min(h + 3.3, cap)), (.3, min(h + 3.9, cap))], k.by(9, 5, 4), [STONE if i % 2 else HULL, STONE], (x1 - 3, e + 3.4 * (i - (tanks - 1) / 2)), top=TRIM, flags=(1, 0))
        less(k, -2)
    if not k.near:
        return
    for i in range(plant):
        u = lerp(y0 + 1.6, y1 - 1.6, (i + .5) / plant)
        if x0 + 4 < x1 - 5.4 or not head:
            stand(k, x0 + 1.3, x0 + 3.4, u - 1.3, u + 1.1, h, h + (1.0, 1.7, 1.3)[i % 3], MACHINE, ROOF)


def flight(k, z, n, x0, step, y0, y1, which=WARM, back=None, tread=None):
    """The stair that climbs between two houses, from the street to the roofs, its line of light."""
    m = n * k.by(4, 1, 1)
    end = x0 + step * n + 2
    prof = [(x0, z), (end, z), (end, z + F * n)]
    if k.near:
        for i in range(m, 0, -1):
            a = x0 + step * (n * (i - 1) / m)
            prof += [(a, z + F * n * i / m), (a, z + F * n * (i - 1) / m)][:2 if i > 1 else 1]
    else:
        prof += [(x0 + step * n, z + F * n)]
    s = len(prof)
    v = [(x, y0, h) for x, h in prof] + [(x, y1, h) for x, h in prof]
    f = [((((i + 1) % s), i, s + i, s + (i + 1) % s), tread or (DECK if k.near else STONE), 0, None) for i in range(1, s)]
    with kept(k):
        raw(k, v, f)
        y = (y0 + y1) / 2
        strip(k, [(x0 + .3, y, z + (1.6 if k.near else .9)), (x0 + step * n, y, z + F * n + (1.6 if k.near else .9))], Vector((-F, 0, step)).normalized(), k.by(.3, .8, 1.2), which)
        if back:
            # Behind its head: a lift shaft that fills the gap, a slot of light down the back.
            stand(k, end - .1, back - .7, y0 - .05, y1 + .05, z, z + F * n + 3.4, PIERS, STONE)
            l = y1 - y0
            pane(k, (back - .7, y0), (back - .7, y1), l / 2 - k.by(.4, .7, .9), l / 2 + k.by(.4, .7, .9), z + 3, z + F * n + 1, .1, AMBER)
            if k.near:
                for i in range(1, n + 1):
                    pane(k, (back - .7, y0), (back - .7, y1), .3, l - .3, z + F * i - .25, z + F * i + .25, .18, TRIM)


def shaft_(k, q, z, top, sides=(0, 1, 2, 3), which=AMBER, w=.8, slim=True):
    """A service shaft: long plates, a slot of light up some of its sides with a landing at each storey, plant on its head."""
    with kept(k):
        stand(k, *q, z, top, PIERS, TRIM)
        for n in sides if not k.far else sides[:1]:
            a, b = side_(q, n)
            l = math.dist(a, b)
            pane(k, a, b, l / 2 - w / 2 * k.by(1, 1.3, 2), l / 2 + w / 2 * k.by(1, 1.3, 2), z + 2, top - 2, .1, which)
    if not k.near:
        return
    for n in sides:
        a, b = side_(q, n)
        l, y = math.dist(a, b), z + F
        while y < top - 2.5:
            pane(k, a, b, l / 2 - w / 2 - .1, l / 2 + w / 2 + .1, y - .2, y + .2, .16, TRIM)
            y += F
        with k.wall(a, b):
            for u in (l / 2 - w / 2 - .5, l / 2 + w / 2 + .1):
                k.box(u, u + .4, z, top + .6, -.1, .55, TRIM, STONE)
                less(k, 0)
    if slim:
        stand(k, q[0] + .8, q[1] - .8, q[2] + .8, q[3] - .8, top, top + 1.0, MACHINE, TRIM)


def bridge(k, r, a, b, w, z, n, rule, mat=STONE, few=1.0, belly=True, walk=True, share=.6, roof_=None):
    """A bridge of cells along x (from a to b, points of the plan), w wide, n storeys from the height z: plugged on both its sides, a walk
    on its back, girders and a line of light under it."""
    v = abs(b[0] - a[0]) > abs(b[1] - a[1])
    q = (min(a[0], b[0]), max(a[0], b[0]), a[1] - w / 2, a[1] + w / 2) if v else (a[0] - w / 2, a[0] + w / 2, min(a[1], b[1]), max(a[1], b[1]))
    H = z + F * n
    with kept(k):
        k.box(*q, z, H, BANDS, ROOF)
    if k.far:
        with kept(k):
            for i in ((0, 2) if v else (1, 3)):
                pane(k, *side_(q, i), 4, math.dist(a, b) - 6, z + 1, z + 2.6, .3, "lamp")
        if roof_:
            band(k, *q, H + .2, roof_)
        return
    for i in ((0, 2) if v else (1, 3)):
        plugged(k, r, *side_(q, i), z, lambda *_: n, rule, 1.6, mat, share=share, few=few)
    L = q[1] - q[0] if v else q[3] - q[2]
    along = lambda u0, u1, c0, c1: (q[0] + u0, q[0] + u1, (q[2] + q[3]) / 2 + c0, (q[2] + q[3]) / 2 + c1) if v else ((q[0] + q[1]) / 2 + c0, (q[0] + q[1]) / 2 + c1, q[2] + u0, q[2] + u1)
    if belly and k.near:
        for s in (-1, 1):
            k.box(*along(0, L, s * w * .32 - .4, s * w * .32 + .4), z - 1.1, z + .1, TRIM)
            less(k, 1)
        for i in range(int(L / 7)):
            k.box(*along(3.5 + 7 * i, 4.1 + 7 * i, -w * .3, w * .3), z - .8, z - .1, TRIM)
            less(k, 1)
    if roof_:
        band(k, *along(.4, L - .4, -w * .36, w * .36), H - .02, roof_)
    if walk:
        with kept(k):
            c = along(1, L - 1, -.25 * k.by(1, 2, 2), .25 * k.by(1, 2, 2))
            sheet(k, (c[0], c[2], H + .25), (c[1] - c[0], 0, 0), (0, c[3] - c[2], 0), TUBE, WARM, (1, 1))
    if k.near:
        for s in (-1, 1):
            e = sorted((s * (w / 2), s * (w / 2 - .3)))
            stand(k, *along(0, L, *e), H, H + 1.0, STONE)
        for i in range(int(L / 7)):
            u, s = 7 * i + 3.5, (-1, 1)[i % 2]
            c = sorted((s * w * .2, s * w * .42))
            stand(k, *along(u - 1.3, u + 1.3, *c), H, H + (1.1, 2.6, 1.5, 1.1)[i % 4], (MACHINE, PLATES, MACHINE, HULL)[i % 4], ROOF)


def way(k, a, b, w=2.4, which=WARM):
    """A footbridge: a deck, two rails, a line of light."""
    with kept(k):
        k.bar(a, b, w, .6, TRIM, DECK)
    if k.far:
        return
    a, b = Vector(a), Vector(b)
    d = (b - a).cross(Vector((0, 0, 1))).normalized() * w / 2
    u = Vector((0, 0, 1))
    if k.near:
        for m in (-1, 1):
            k.bar(a + d * m + u * .9, b + d * m + u * .9, .22, 1.1, STONE)
    with kept(k):
        strip(k, [tuple(a + u * .42), tuple(b + u * .42)], (0, 0, 1), k.by(.35, .8, 1), which)


def lamp_line(k, a, b, z, w=.5, which=WARM):
    """A line of light let in the floor of a street, along x or along y."""
    w = k.by(w, w * 1.7, w * 3)
    v = abs(b[0] - a[0]) > abs(b[1] - a[1])
    with kept(k):
        if v:
            sheet(k, (a[0], a[1] - w / 2, z + .3), (b[0] - a[0], 0, 0), (0, w, 0), TUBE, which, (1, 1))
        else:
            sheet(k, (a[0] - w / 2, a[1], z + .3), (w, 0, 0), (0, b[1] - a[1], 0), TUBE, which, (1, 1))


def stall(k, r, q, z, h=3.6, fronts=(0, 2), mat=PLATES, front="room"):
    """A cell of the market: its box, its open fronts alight, an awning."""
    with kept(k):
        stand(k, *q, z, z + h, mat, ROOF)
        for n in fronts:
            a, b = side_(q, n)
            l = math.dist(a, b)
            pane(k, a, b, .4, l - .4, z + .4, z + h - .7, .1, front if r.random() < .8 else AMBER)
            if k.near:
                with k.wall(a, b):
                    k.box(-.1, l + .1, z + h - .6, z + h - .35, -.1, 1.5, STONE)
                    less(k, 0)


# ---- The blocks ----

def gradin1(k, p, s):
    """The valley: two slopes of cells face each other over a lit market street, the east one higher; service shafts stand out of them, and
    three bridges of cells go across, each at a height of its own."""
    r, z = random.Random(s * 7 + 811), 24
    ground(k, r, 90, z, files=.08)
    x0, step, back = 5.4, 3.5, 50.4
    E = [(-50.4, -29.4, 12, 0, 0), (-29.4, -8.4, 10, 3, 1.75), None, (-3.6, 17.4, 12, 1, 0), (17.4, 31.4, 9, 2, 1.75), (31.4, 50.4, 11, 4, 0)]
    B = [(-50.4, -36.4, 8, 2, 1.75), (-36.4, -15.4, 10, 0, 0), None, (-10.6, 10.4, 9, 4, 1.75), (10.4, 24.4, 10, 1, 0), (24.4, 50.4, 7, 3, 1.75)]
    MATS = (STONE, PLATES, STONE, PIERS, PLATES, STONE)
    with laid(k):
        for turn, L in ((0, E), (PI, B)):
            with k.at(0, 0, 0, turn):
                if k.far:
                    bank(k, r, z, 12 if turn == 0 else 10, x0, step, back, -50.4, 4, None, group=3)
                    bank(k, r, z, 11 if turn == 0 else 8, x0 + 1, step, back, 4, 50.4, None, group=4)
                    continue
                for i, q in enumerate(L):
                    if q is None:
                        a, b = L[i - 1], L[i + 1]
                        flight(k, z, min(a[2], b[2]), x0, step, a[1], b[0], WARM, back)
                        continue
                    y0, y1, n, kind, d = q
                    e = random.Random(s * 31 + 7 * i + int(turn))
                    rule = rules(kind, e)
                    bank(k, e, z, n, x0 + d, step, back, y0, y1, rule, mat=MATS[i], shop=True, floor=(DECK, ROOF)[i % 2])
                    band(k, x0 + d + step * (n - 1) + 1, x0 + d + step * (n - 1) + 3.8, y0 + .4, y1 - .4, z + F * n)
                    plugged(k, e, (back, y0), (back, y1), z, lambda *_: n, rules(kind + 1, e), mat=MATS[i - 1], few=.8)
                    for y, w in ((y0, 0), (y1, 1)):
                        if abs(y) > 50:
                            # The end of the slope, on the canyon.
                            f = lambda u0, u1: max(0, min(n, int((min(u0, u1) - x0 - d) / step) + 1))
                            if w:
                                plugged(k, e, (back, y), (x0 + 3, y), z, lambda u0, u1: f(back - u0, back - u1), rules(0, e), mat=MATS[i - 1], out=.9)
                            else:
                                plugged(k, e, (x0 + 3, y), (back, y), z, lambda u0, u1: f(x0 + 3 + u0, x0 + 3 + u1), rules(0, e), mat=MATS[i - 1], out=.9)
                    roof(k, e, x0 + d + step * (n - 1), back, y0, y1, z + F * n)
        if k.far:
            lamp_line(k, (0, -50), (0, 50), z, 1.2)
            with kept(k):
                k.box(-22, 22, -30, -18, z + 20, z + 28, BANDS, HULL)
                for x, y in ((27, -29.4), (-34, -15.4), (38, 17.4)):
                    stand(k, x - 2.4, x + 2.4, y - 2.4, y + 2.4, z + 30, 75, PIERS, TRIM)
            return
        for y, x, t in ((-29.4, 27, 76), (17.4, 38, 72), (-15.4, -34, 71), (10.4, -29, 66)):
            shaft_(k, (x - 2.4, x + 2.4, y - 2.4, y + 2.4), z, t, (1, 3))
        for y, i, n, w, kind in ((-22, 5, 2, 9.6, 0), (24.5, 3, 2, 8.4, 2)):
            e = random.Random(s * 5 + i)
            u = x0 + step * i
            bridge(k, e, (-u - 2, y), (u + 2, y), w, z + F * i, n, rules(kind, e, 0), PLATES if i == 3 else STONE, roof_=HULL)
        way(k, (-25, 1, z + F * 6 + .4), (25, 1, z + F * 6 + .4))
        # The street: two lines of light, stalls between them.
        for x in (-3.4, 3.4):
            lamp_line(k, (x, -50), (x, 50), z, .35)
        for i in range(9):
            y = -44 + 11 * i
            stall(k, r, (-1.6, 1.6, y - 3.4, y + 3.4), z, 3.2, (1, 3), (PLATES, STONE)[i % 2])


def stack(k, r, q, z, n, rule, mat=STONE, few=1.0, out=1.6, w_=6.6, sides=(0, 1, 2, 3), top=ROOF, low=0):
    """A stack of cells, free on some of its sides."""
    with kept(k):
        stand(k, *q, z, z + F * n, BANDS, top)
    for i in sides:
        plugged(k, r, *side_(q, i), z, lambda *_: n, rule, out, mat, w_, few=few, low=low)


def gradin2(k, p, s):
    """The octagon: terraces of cells go down on seven sides to one lit court, higher and higher away from the gate; over the gate a bridge
    of cells closes the ring; in the four corners of the block stand stacks of cells of four heights."""
    r, z = random.Random(s * 9 + 822), 20
    ground(k, r, 90, z, files=.08)
    t = math.tan(PI / 8)
    R0, step, back = 12.0, 3.55, 50.3
    N = (0, 6, 8, 10, 9, 10, 8, 6)
    KIND = (0, 0, 2, 3, 0, 4, 1, 2)
    MATS = (None, STONE, PLATES, STONE, PIERS, STONE, PLATES, STONE)
    with laid(k):
        for i, n in enumerate(N):
            if not n:
                continue
            if k.far:
                n += n == 10
            with k.at(0, 0, 0, -PI / 2 + TAU * i / 8):
                e = random.Random(s * 41 + i)
                bank(k, e, z, n, R0, step, back, 0, 0, rules(KIND[i], e) if not k.far else None, lambda x: x * t, MATS[i], group=5 if n > 6 else 6, shop=True, pad=.7, sides=(BANDS, BANDS), pale=lambda j, l: l % 3 == 1)
                if k.far:
                    continue
                w = back * t
                plugged(k, e, (back, -w), (back, w), z, lambda *_: n, rules(KIND[i] + 1, e), mat=MATS[i])
                a = R0 + step * (n - 1)
                with kept(k):
                    # (The walk round the ring: a pale octagon, broken where the ring changes height.)
                    raw(k, [(a + .6, -(a + .6) * t, z + F * n + .14), (a + 3.4, -(a + 3.4) * t, z + F * n + .14), (a + 3.4, (a + 3.4) * t, z + F * n + .14), (a + .6, (a + .6) * t, z + F * n + .14)], [((0, 1, 2, 3), HULL, 0, None)])
                roof(k, e, a, back, -a * t + .4, a * t - .4, z + F * n, tanks=1 + i % 2, plant=4)
        q = [(x, y, n) for x, y, n in ((-1, -1, 7), (1, -1, 5), (1, 1, 11), (-1, 1, 9))]
        for i, (x, y, n) in enumerate(q):
            e = random.Random(s * 43 + i)
            b = sorted((x * 37.6, x * 50.6)) + sorted((y * 37.6, y * 50.6))
            stack(k, e, b, z, n, rules((2, 0, 1, 3)[i], e), (PLATES, STONE, STONE, PIERS)[i])
            if k.far:
                continue
            c = (x * 39.6, y * 39.6)
            top = min(z + F * n + 5, 65.5 + 2 * (n > 9))
            shaft_(k, (c[0] - 2.1, c[0] + 2.1, c[1] - 2.1, c[1] + 2.1), z + F * n - 8, top, (0, 1, 2, 3))
            if k.near:
                roof(k, e, b[0], b[1], b[2], b[3], z + F * n, head=False, tanks=0, plant=0)
                for m in (-1, 1):
                    u, w = x * (44.1 + m * 3.6), y * (44.1 - m * 3.6)
                    stand(k, u - 1.2, u + 1.2, w - 1.2, w + 1.2, z + F * n, z + F * n + (1.4, 2.4)[m > 0], (MACHINE, HULL)[m > 0], ROOF)
        N8 = lambda R: ring(0, 0, R, 8, PI / 8)
        if k.far:
            with kept(k):
                raw(k, [(*q, z + .6) for q in N8(R0 - 1)], [(tuple(range(8)), LAMP, 0, None)])
            return
        # The gate: a way of light between two rows of market cells, a bridge of homes over it.
        e = random.Random(s * 47)
        with kept(k):
            stand(k, -2.6, 2.6, -50, -R0 + 1, z, z + .3, STONE, DECK)
        for m in (-1, 1):
            lamp_line(k, (m * 2.9, -50.5), (m * 2.9, -R0 + 1), z, .35)
            for y, w in ((-22, 3.4), (-30, 6.4), (-38, 9.2)):
                x = sorted((m * 4.6, m * (4.6 + w)))
                stall(k, r, (*x, y - 3.2, y + 3.2), z, 4.4, (1 if m < 0 else 3, 0, 2))
        bridge(k, e, (-18, -45.4), (18, -45.4), 9.6, z + F * 3, 3, rules(0, e, .1), STONE, roof_=HULL)
        # The court: rings of light in its paving, a stand with steps, a tall lamp.
        with kept(k):
            for R in (10.8, 6.6):
                line(k, [(*q, z + .35) for q in N8(R) + N8(R)[:1]], k.by(.2, .5, 1), WARM)
            k.lathe([(4.2, z), (4.2, z + .5), (3.2, z + .5), (3.2, z + 1.0), (1.2, z + 1.0), (.5, z + 11), (.1, z + 15)], 8, [STONE, STONE, STONE, STONE, STONE, PIERS], (0, 0), top=STONE, turn=PI / 8, flags=(0,))
            less(k, -2)
            for u in (4, 7.5, 11):
                line(k, [(*q, z + u) for q in ring(0, 0, 1.5 - u * .05, 8) + ring(0, 0, 1.5 - u * .05, 8)[:1]], k.by(.14, .3, 1), WARM)


def gradin3(k, p, s):
    """The mill: four slopes of cells turn round one group of service shafts, each climbing toward the back of the next; between them four
    alleys, as deep as the slopes are high."""
    r, z = random.Random(s * 9 + 833), 24
    ground(k, r, 90, z, files=.08)
    x0, back, y1 = -50.2, 3.4, -8.6
    N = ((14, 12), (12, 14), (13, 11), (11, 13))
    KIND = ((0, 3), (2, 0), (1, 4), (4, 2))
    MATS = ((STONE, PLATES), (PLATES, STONE), (PIERS, STONE), (STONE, PIERS))
    with laid(k):
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                if k.far:
                    n = max(N[i])
                    bank(k, r, z, n, x0, 3.6, back, -50.3, y1, None, group=4)
                    continue
                for j, (a, b) in enumerate(((-50.3, -29.3), (-26.6, y1 + 3))):
                    e = random.Random(s * 51 + 9 * i + j)
                    n, step = N[i][j], (3.55, 3.75)[N[i][j] < 13]
                    d = 1.8 * j
                    bank(k, e, z, n, x0 + d, step, back, a, b, rules(KIND[i][j], e), mat=MATS[i][j], shop=True, floor=(DECK, ROOF)[(i + j) % 2])
                    plugged(k, e, (back, a), (back, b), z, lambda *_: n, rules(KIND[i][j] + 1, e), mat=MATS[i][1 - j], few=.8, share=.6, out=1.4)
                    f = lambda u: max(0, min(n, int((u - x0 - d) / step) + 1))
                    if j == 0:
                        plugged(k, e, (x0 + 2, a), (back, a), z, lambda u0, u1: f(x0 + 2 + u0), rules(0, e), mat=MATS[i][j], out=.8)
                    else:
                        plugged(k, e, (back, b), (x0 + 2, b), z, lambda u0, u1: f(back - u1), rules(0, e), mat=MATS[i][j], out=1.2, few=.6)
                    roof(k, e, x0 + d + step * (n - 1), back, a, b, z + F * n, tanks=2 - j)
                flight(k, z, min(N[i]), x0, 3.65, -29.3, -26.6, (WARM, ICE)[i % 2], back)
                lamp_line(k, (5.9, -50), (5.9, -8), z, .45, (WARM, AMBER)[i % 2])
        # The hub: over the roofs, round the shafts, a deck where all four slopes meet.
        m = k.by(24, 12, 6)
        with kept(k):
            k.lathe([(7.5, 79.0), (12.6, 80.4), (12.6, 81.6)], m, [TRIM, STONE], (0, 0), top=DECK, flags=(0,))
            k.lathe([(12.6, 81.5), (12.6, 81.8)], m, [HULL], (0, 0), top=HULL, flags=(0,))
            less(k, -2)
            if not k.far:
                k.lathe([(10.9, 81.6), (10.9, 81.95)], m, [TRIM], (0, 0), top=DECK, flags=(0,))
                less(k, -2)
                line(k, [(*q, 82.1) for q in ring(0, 0, 9.6, m) + ring(0, 0, 9.6, m)[:1]], k.by(.16, .4, 1), WARM)
        if k.far:
            with kept(k):
                return stand(k, -5, 5, -5, 5, z, 87, PIERS, TRIM)
        # The shafts in the middle, one in four heights, bridges from them to the roofs.
        for x, y, t in ((-1, -1, 82), (1, -1, 86.5), (1, 1, 80), (-1, 1, 84)):
            shaft_(k, (x * 3 - 2.7, x * 3 + 2.7, y * 3 - 2.7, y * 3 + 2.7), z, t, ((0, 3), (0, 1), (1, 2), (2, 3))[(x > 0) + 2 * (y > 0)] if y < 0 else ((2, 3), (1, 2))[x > 0])
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                way(k, (-3, -5, z + F * (min(N[i]) - 1) + .4), (-3, -12, z + F * (min(N[i]) - 1) + .4))
                way(k, (4, -4, z + F * 6 + .4), (10, -4, z + F * 6 + .4), 2.2)
        mast_(k, 3, -3, 86.6, 2.4, r, red=False)


def gradin4(k, p, s):
    """The frame: four feet in steps carry four long bridges of cells, two on two like the logs of a cabin; between them, open to the sky, a
    market deck; stacks of cells hang from the upper two over it."""
    r, z = random.Random(s * 9 + 844), 24
    ground(k, r, 90, z, files=.06)
    c, lo, hi, n = 37.4, 6, 9, 3
    with laid(k):
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                e = random.Random(s * 61 + i)
                h = (6, 5, 6, 5)[i] if not k.far else 6
                bank(k, e, z, 6, 13.0 + (i % 2) * 1.8, 3.8, 50.3, 22.5, 50.3, rules((0, 2, 1, 3)[i], e) if not k.far else None, mat=(STONE, PLATES, PIERS, STONE)[i], shop=True, group=6)
                if k.far:
                    continue
                plugged(k, e, (50.3, 22.5), (50.3, 50.3), z, lambda *_: 6, rules(i, e), mat=(PLATES, STONE)[i % 2])
                f = lambda u: max(0, min(6, int((u - 14) / 3.8) + 1))
                plugged(k, e, (50.3, 50.3), (13, 50.3), z, lambda u0, u1: f(50.3 - u1), rules(0, e), mat=STONE, out=1.0)
                plugged(k, e, (13, 22.5), (50.3, 22.5), z, lambda u0, u1: f(13 + u0), rules(2, e), mat=PLATES, out=1.4)
        for v in (0, 1):
            for m in (-1, 1):
                e = random.Random(s * 67 + 2 * v + (m > 0))
                y = z + F * (hi if v else lo) + (.4 if v else 0)
                a, b = ((m * c, -50.6), (m * c, 50.6)) if v else ((-50.6, m * c), (50.6, m * c))
                bridge(k, e, a, b, 13.4, y, n, rules((0, 3)[m > 0] if v else (2, 1)[m > 0], e), (STONE, PLATES)[v], few=.85, share=.5, roof_=HULL if v else None)
        if k.far:
            lamp_line(k, (-12, 0), (12, 0), z, 5)
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                with kept(k):
                    stand(k, x * c - 3, x * c + 3, y * c - 3, y * c + 3, 70, 76, PIERS, TRIM)
            return
        # Shafts where they cross.
        for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            with k.at(x * c, y * c):
                shaft_(k, (-3, 3, -3, 3), z + F * lo, (77, 74, 78, 75)[i], (0, 1, 2, 3), AMBER)
        # Two stacks hang from the upper bridges, over the square.
        for m, y, l in ((-1, -9, 4), (1, 7, 5)):
            e = random.Random(s * 71 + l)
            q = (*sorted((m * (c - 6.7), m * (c - 13.7))), y - 7, y + 7)
            with kept(k):
                k.box(*q, z + F * (hi + 1 - l), z + F * (hi + 1), BANDS, ROOF)
            for i in range(4):
                if i != (1 if m > 0 else 3):
                    plugged(k, e, *side_(q, i), z + F * (hi + 1 - l), lambda *_: l, rules(l, e), 1.5, STONE, few=.9, share=.7)
            if k.near:
                k.box(q[0] + 1, q[1] - 1, q[2] + 1, q[3] - 1, z + F * (hi + 1 - l) - 1.2, z + F * (hi + 1 - l) + .1, TRIM)
        # The square: ways of light on a grid, plates between them, market cells on some of them, one on another in the middle.
        for u in (-16.5, -5.5, 5.5, 16.5):
            lamp_line(k, (u, -50), (u, 50), z, .4)
            if abs(u) < 10:
                lamp_line(k, (-50, u), (50, u), z + .1, .4)
        for i in range(3):
            for j in range(-4, 5):
                x, y = -11 + 11 * i, 11 * j
                if abs(x) < 1 or abs(j) < 2:
                    if k.near:
                        stand(k, x - 4.6, x + 4.6, y - 4.6, y + 4.6, z, z + .45, (PLATES, DECK)[(i + j) % 2])
                    if (i, j) == (1, 0):
                        # In the middle a round stand, painted, a ring of light round it.
                        n_ = k.by(20, 12, 6)
                        with kept(k):
                            k.lathe([(5.0, z), (5.0, z + 1.0)], n_, [STONE], (x, y), top=HULL, flags=(0,))
                            less(k, -2)
                            k.lathe([(3.4, z + .9), (3.4, z + 1.7)], n_, [STONE], (x, y), top=DECK, flags=(0,))
                            less(k, -2)
                            for a, b in zip(ring(x, y, 5.6, n_), ring(x, y, 5.6, n_)[1:] + ring(x, y, 5.6, n_)[:1]):
                                strip(k, [(*a, z + .7), (*b, z + .7)], (0, 0, 1), k.by(.35, .8, 1), WARM)
                        shaft_(k, (x - 1.1, x + 1.1, y - 1.1, y + 1.1), z + 1.6, z + 15, (0, 2), WARM, .5)
                        continue
                    for m in (-1, 1):
                        # Market cells in pairs, one or two storeys, a room over some of them.
                        h = (3.4, 6.8, 3.4)[(m + 2 * j + i) % 3]
                        q = (x + m * 2.3 - 1.9, x + m * 2.3 + 1.9, y - 3.4, y + 3.4)
                        stall(k, r, q, z + .4, h, (0, 2), (STONE, PLATES)[(i + j + m) % 4 == 0])
                        if k.near and h > 5:
                            for n in (0, 2):
                                window(k, r, *side_(q, n), .8, 3.0, z + 3.6, .05, .8, False)
                        if k.near:
                            stand(k, q[0] + .5, q[1] - 1.0, y - 1.5, y + .8, z + .4 + h, z + .4 + h + (1.0, 1.8)[j % 2], (MACHINE, HULL)[(i + j) % 2], ROOF)


def snail(k, r, x, y, z, u, H, turn, mat, kind, few, pale=False):
    """A house of the carpet: seven stacks round a court, each a storey or two over the last, like a stair that goes round; the eighth side
    is its gate."""
    P = ((0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2))
    with k.at(x, y, 0, turn * PI / 2):
        high = {p: h for p, h in zip(P, H)}
        rule = rules(kind, r, .05)
        for a, (i, j) in enumerate(P):
            h = high[i, j]
            q = ((i - 1.5) * u + .08, (i - .5) * u - .08, (j - 1.5) * u + .08, (j - .5) * u - .08)
            top = z + F * h
            with kept(k):
                stand(k, *q, z, top, BANDS if (a + kind) % 3 else (PLATES, PIERS)[kind % 2], ROOF if pale else (DECK, TRIM)[a % 2])
            if pale:
                band(k, q[0] + .9, q[1] - .9, q[2] + .9, q[3] - .9, top)
            for n, (di, dj) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                o = high.get((i + di, j + dj), 0)
                if o >= h:
                    continue
                A, B = side_(q, n)
                inner = (i + di, j + dj) == (1, 1)
                if k.near:
                    # The rail of its roof, on the sides that are free.
                    with k.wall(A, B):
                        v = [(0, F * h + z - .3, .05), (u - .16, F * h + z - .3, .05), (u - .16, F * h + z + 1, .05), (0, F * h + z + 1, .05), (u - .16, F * h + z + 1, -.3), (0, F * h + z + 1, -.3), (u - .16, F * h + z, -.3), (0, F * h + z, -.3)]
                        raw(k, v, [((0, 1, 2, 3), STONE, 0, None), ((3, 2, 4, 5), HULL if a % 2 else STONE, 0, None), ((5, 4, 6, 7), STONE, 0, None)])
                    if o == 0 and r.random() < .5:
                        pane(k, A, B, .6, u - .9, z + .3, z + 3.2, .08, r.choice(("room", "room", "lamp", AMBER)))
                    plugged(k, r, A, B, z, lambda *_: h, lambda _, l: rule(a + n, l), .9 if inner else 1.3, mat, u, .5, few, max(o, 1))
                elif not k.far and r.random() < .75:
                    q_ = who(r, .95)
                    l = r.randrange(o, h)
                    if q_ != WATER:
                        with kept(k):
                            pane(k, A, B, u * .15, u * r.choice((.5, .85)), z + F * l + .8, z + F * l + 2.8, .15, q_)
            if k.near:
                b, c = r.choice((-1, 1)) * 1.5, r.choice((-1, 1)) * 1.5
                m = ((q[0] + q[1]) / 2, (q[2] + q[3]) / 2)
                w = (1.3, 1.6, 1.0)[a % 3]
                with k.at(*m):
                    if a % 4 == 3 and h > 3:
                        k.lathe([(1.4, top - .1), (1.4, top + 2.5), (.3, top + 2.9)], 8, [STONE, STONE], (b, c), top=TRIM, flags=(1, 0))
                        less(k, -2)
                    else:
                        o = (b - w, b + w, c - 1.3, c + 1.3)
                        stand(k, *o, top, top + (2.6, 1.1, 1.8)[a % 3], (mat, MACHINE, PLATES)[a % 3], ROOF)
                        if a % 3 == 0:
                            pane(k, *side_(o, 1 if b < 0 else 3), .6, 2.0, top + .1, top + 2.1, .08, WARM)


def gradin6(k, p, s):
    """The carpet: fifteen low houses on a strict grid of lit streets, each a stair of cells that goes round a court, from two storeys to seven;
    no two neighbours turn the same way; a small square with its market where the sixteenth would be."""
    r, z = random.Random(s * 9 + 866), 24
    ground(k, r, 90, z, files=.06)
    u, pitch = 6.7, 25.4
    SETS = ((2, 3, 3, 4, 5, 6, 7), (1, 2, 3, 3, 4, 4, 5), (3, 3, 4, 5, 5, 6, 6), (2, 2, 3, 4, 4, 5, 6), (3, 4, 4, 5, 6, 6, 7))
    with laid(k):
        for i in range(4):
            for j in range(4):
                x, y = (i - 1.5) * pitch, (j - 1.5) * pitch
                H = SETS[(2 * i + j * 3 + i * j) % 5]
                turn = (i + 2 * j + (i * j) % 3) % 4
                if (i, j) == (1, 2):
                    if not k.far:
                        with kept(k):
                            stand(k, x - 9.5, x + 9.5, y - 9.5, y + 9.5, z, z + .5, DECK, DECK)
                            sheet(k, (x - 8.5, y - .5, z + .6), (17, 0, 0), (0, 1, 0), TUBE, WARM, (1, 1))
                        for a in (-1, 1):
                            for b in (-1, 1):
                                stall(k, r, (x + a * 5 - 2.6, x + a * 5 + 2.6, y + b * 5 - 2.2, y + b * 5 + 2.2), z + .4, 3.4)
                        shaft_(k, (x - 1.6, x + 1.6, y + 1.2, y + 4.4), z, 57, (0, 2), WARM, .6)
                    continue
                if k.far:
                    with kept(k):
                        h = 7 if (i, j) in ((0, 0), (3, 3), (0, 3), (3, 0)) else H[-2]
                        stand(k, x - 10.2, x + 10.2, y - 10.2, y + 10.2, z, z + F * h, BANDS, (HULL, DECK)[(i + j) % 2])
                    continue
                e = random.Random(s * 83 + 5 * i + j)
                snail(k, e, x, y, z, u, H, turn, (STONE, PLATES, STONE, PIERS, STONE)[(i + 2 * j) % 5], (i + 2 * j) % 5, .8, (i + j) % 2 == 0)
                with kept(k):
                    sheet(k, (x - 2.4, y - 2.4, z + .35), (4.8, 0, 0), (0, 4.8, 0), TUBE, WARM, (1, 1)) if (i + j) % 2 else sheet(k, (x - .5, y - 3, z + .35), (1, 0, 0), (0, 6, 0), TUBE, WARM, (1, 1))
        for i in (-1, 0, 1):
            lamp_line(k, (i * pitch, -50), (i * pitch, 50), z, .45 if i else .8, AMBER if i == 0 else WARM)
            lamp_line(k, (-50, i * pitch), (50, i * pitch), z + .1, .45 if i else .8, WARM)
        if k.far:
            return
        for i, j, v, l in ((0, 1, 0, 3), (2, 0, 0, 3), (2, 3, 0, 4), (0, 2, 1, 3), (3, 1, 1, 3), (1, 0, 1, 2)):
            x, y = (i - 1.5) * pitch, (j - 1.5) * pitch
            a, b = ((x + 9.5, y - 6.7), (x + pitch - 9.5, y - 6.7)) if not v else ((x + 6.7, y + 9.5), (x + 6.7, y + pitch - 9.5))
            way(k, (*a, z + F * l + .3), (*b, z + F * l + .3), 2.0)


def gradin5(k, p, s):
    """The cliff: one slope from the canyon to a crest sixty metres up, across the whole block; houses slid half a step past one another, a
    great stair and the track of a lift all the way; its back a wall of plugged cells."""
    r, z = random.Random(s * 7 + 855), 24
    ground(k, r, 90, z, files=.08)
    x0, back = -49.6, 50.0
    H = [(-50.4, -29.4, 15, 0, 0), (-29.4, -15.4, 13, 2, 2.4), None, (-10.4, 10.6, 14, 1, 0), (10.6, 24.6, 12, 4, 2.4), None, (29.4, 50.4, 14, 3, 0)]
    MATS = (STONE, PLATES, None, STONE, PIERS, None, PLATES)
    step = 5.7
    with laid(k):
        if k.far:
            bank(k, r, z, 14, x0, step, back, -50.4, 0, None, group=3)
            bank(k, r, z, 14, x0 + 2, step, back, 0, 50.4, None, group=4)
            return
        for i, q in enumerate(H):
            if q is None:
                a, b = H[i - 1], H[i + 1]
                n = min(a[2], b[2])
                flight(k, z, n, x0, step, a[1], b[0], (WARM, ICE)[i > 3], back, HULL)
                continue
            y0, y1, n, kind, d = q
            e = random.Random(s * 37 + 7 * i)
            bank(k, e, z, n, x0 + d, step, back, y0, y1, rules(kind, e), mat=MATS[i], out=2.4, shop=True, pale=lambda j, l: l % 4 == 3, floor=(DECK, ROOF, DECK, PLATES, ROOF, DECK, DECK)[i], things=True)
            band(k, x0 + d + step * (n - 1) + 1, x0 + d + step * (n - 1) + 4.2, y0 + .4, y1 - .4, z + F * n)
            plugged(k, e, (back, y0), (back, y1), z, lambda *_: n, rules(kind + 2, e), mat=MATS[i], out=1.9)
            for y, w in ((y0, 0), (y1, 1)):
                if abs(y) > 50:
                    f = lambda u: max(0, min(n, int((u - x0 - d) / step) + 1))
                    if w:
                        plugged(k, e, (back, y), (x0 + 3, y), z, lambda u0, u1: f(back - u1), rules(0, e), mat=MATS[i], out=.9)
                    else:
                        plugged(k, e, (x0 + 3, y), (back, y), z, lambda u0, u1: f(x0 + 3 + u0), rules(0, e), mat=MATS[i], out=.9)
            roof(k, e, x0 + d + step * (n - 1), back, y0, y1, z + F * n)
        for y, t in ((-13, 86), (27, 82)):
            shaft_(k, (44.6, 50.9, y - 2.3, y + 2.3), z, t, (1, 3))
        # Stacks of cells that stand on the slope and out of it: the houses of those who wanted to see further.
        for x, y, n, m in ((-27, -43.4, 9, 7), (-9.5, 3.3, 11, 7), (5, 36.4, 14, 7), (-32, 17.3, 7, 7)):
            e = random.Random(s * 91 + n)
            low = int((x - x0) / step)
            stack(k, e, (x, x + 7, y, y + m), z, n, rules(n % 3, e), (PLATES, STONE)[n % 2], out=1.5, low=low)
            band(k, x + .5, x + 6.5, y + .5, y + m - .5, z + F * n)
            if k.near:
                stand(k, x + 1, x + 3.4, y + 1, y + 3.6, z + F * n, z + F * n + 2.6, PLATES, STONE)
                pane(k, (x + 3.4, y + 1), (x + 3.4, y + 3.6), .7, 1.9, z + F * n + .1, z + F * n + 2.2, .08, WARM)
