"""Style "acier": the homes in steps, six megablocks that stand for one another in the quarters where people live (sortes.py: gradin1 to
gradin6). They are built as all the rest of this world: great closed masses, long plates a hair before or behind one another, planed lips
over dark joints, decks worked in long strips; people live behind them, and all one sees of it is a few tiny windows and here and there one
thread of cold light. What makes them homes: tiers of two or three storeys that climb like a stair, each faced with long drawers of steel,
dwellings made in a works and pushed in, some further than others. Six figures: a valley, an octagon round a court, a mill of four slopes, a
frame on four feet, one great slope, four long houses that wind up round their courts. See recettes_acier.py for the matters and the words."""
import math
import random
from kit import BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, lerp, rect, ring
from recettes_neon import STALL, TUBE, laid, less, stand
from recettes_verre import line, raw, sheet, strip
from recettes_acier import AMBER, FLOOD, HALL, ICE, WARM, at_z, bay, crown, deckmass, gear, glare, ground, hull, kept, machined, mass, mast_, trench

F = 4.0  # a storey
WALLS = (PIERS, STONE, PLATES, PIERS, STONE)


# ---- Words ----

def climb(n, r):
    """n storeys in tiers of two or three, the lowest first."""
    out = []
    while sum(out) < n:
        out.append(min(r.choice((2, 2, 3)), n - sum(out)))
    if out[-1] == 1 and len(out) > 1:
        out[-2:] = [out[-2] + 1]
    return out


def face(k, a, b, u0, u1, z0, z1, d, mat):
    """On the wall from a to b (left to right from outside) a flat face, d out of it."""
    with k.wall(a, b):
        raw(k, [(u0, z0, d), (u1, z0, d), (u1, z1, d), (u0, z1, d)], [((0, 1, 2, 3), mat, 0, None)])


def thread(k, a, b, u, z0, z1, d, which=ICE, w=.32):
    """A thread of light, upright or lying, as its measures say: from (u, z0) to (u + w, z1)."""
    e = k.by(1, 1.8, 3)
    with k.wall(a, b), kept(k):
        if z1 - z0 > w:
            sheet(k, (u - w * e / 2, z0, d), (w * e, 0, 0), (0, z1 - z0, 0), TUBE, which, (1, 1))
        else:
            sheet(k, (u, z0, d), (w, 0, 0), (0, (z1 - z0) * e, 0), TUBE, which, (1, 1))


def tiny(k, r, a, b, u0, u1, z, n, d):
    """n windows no larger than a man, anywhere between two places of a wall and in its storeys (z: their floors)."""
    e = k.by(1, 1.6, 2)
    for _ in range(n):
        w, h = r.choice((.7, .7, .9, 2.0)) * e, r.choice((.8, 1.0)) * e
        u, y = r.uniform(u0, max(u0, u1 - w)), r.choice(z) + 1.3
        with kept(k):
            face(k, a, b, u, u + w, y, y + h, d, LAMP)


def drawers(k, r, a, b, z, h, pad=.3, busy=1.0, deep=2.4, few=1.0):
    """The front of a tier: long drawers of plate side by side, some further out, ribs on some, a file of windows on others, and dark gaps
    where one is missing; over all of them a planed lip."""
    l = math.dist(a, b)
    floors = [z + F * i for i in range(max(1, round(h / F)))]
    if k.far:
        if h * l > 120 and r.random() < .6 * few:
            tiny(k, r, a, b, l * .1, l * .9, floors, 1, .3)
        return
    x, was = pad, 0.0
    while x < l - pad - 1.5:
        w = min(r.choice((5.6, 9.0, 14.0, 18.0, 24.0) if k.near else (22.0, 32.0, 50.0)), l - pad - x)
        w = l - pad - x if l - pad - x - w < 3 else w
        q = r.random()
        if q < .17 and was:
            # A gap: the wall behind it, now and then somebody at home.
            if r.random() < .30 * busy:
                tiny(k, r, a, b, x + .6, x + w - .6, floors, 1, .1)
            x, was = x + w, 0.0
            continue
        d = r.uniform(.45, .8) if q < .5 else r.uniform(1.0, 1.6) if q < .82 else r.uniform(1.8, deep)
        t = z + h - .75 if q > .26 or h < 7 or not k.near else z + h - F * r.choice((1, .5)) - .4
        mat = r.choice((STONE, STONE, PIERS, PLATES, SHELL))
        if k.near or (d > .8 and w > 6):
            with k.wall(a, b), kept(k):
                k.box(x + .16, x + w - .16, z - .05, t, -.1, d, mat, STONE)
                less(k, 0)
        c = r.random()
        if k.near and c < .26 and w > 4:
            with k.wall(a, b):
                n = int(w / 1.7)
                for i in range(n):
                    u = x + w * (i + .5) / n
                    k.box(u - .17, u + .17, z + .4, t - .4, d - .1, d + .32, TRIM)
                    less(k, 0, 1)
        elif c < .40 and k.near:
            # A file of windows, a storey high: narrow, most of them dark (the matter knows which).
            f = r.choice(floors)
            u = r.uniform(x + .6, max(x + .6, x + w - 6))
            face(k, a, b, u, min(u + r.choice((3.0, 5.5)), x + w - .5), f + .1, min(f + F - .2, t - .2), d + .06, BANDS)
        elif c < .40 + .36 * busy and (k.near or c < .52):
            tiny(k, r, a, b, x + .5, x + w - .5, floors, r.choice((1, 1, 2, 3)) if k.near else 1, d + .08 if k.near or d > .8 and w > 6 else .1)
        x, was = x + w, d
    if k.near:
        # The lip: plates that stick out over the joint, its upper edge planed.
        x = 0.0
        with k.wall(a, b), kept(k):
            while x < l - .5:
                w = min(r.choice((17.0, 26.0, 34.0)), l - x)
                w = l - x if l - x - w < 6 else w
                e = r.uniform(.55, .95)
                y = z + h
                raw(k, [(x + .06, y - .62, 0), (x + w - .06, y - .62, 0), (x + w - .06, y - .62, e), (x + .06, y - .62, e), (x + w - .06, y - .1, e), (x + .06, y - .1, e), (x + w - .06, y + .34, e - .4), (x + .06, y + .34, e - .4), (x + w - .06, y + .34, -.5), (x + .06, y + .34, -.5), (x + w - .06, y - .02, -.5), (x + .06, y - .02, -.5)],
                    [((0, 1, 2, 3), TRIM, 0, None), ((3, 2, 4, 5), STONE, 0, None), ((5, 4, 6, 7), STONE, 0, None), ((7, 6, 8, 9), STONE, 0, None), ((9, 8, 10, 11), TRIM, 0, None)])
                x += w


def skin(k, r, a, b, z, tops, few=1.0, files=2, step=1.0, low=0.0):
    """A wall that goes straight up: long upright plates that begin and end anywhere, channels between them, a file or two of windows from top
    to bottom, a handful of tiny ones. tops(from, to): how high it is there; low: what it starts from."""
    l = math.dist(a, b)
    if k.far:
        return
    if not k.near:
        for i in range(max(1, int(l / 14 * few))):
            u = r.uniform(1, max(1, l - 9))
            t = tops(u, u + 8)
            if t - z > 8 and r.random() < .7:
                with k.wall(a, b), kept(k):
                    k.box(u, u + r.uniform(4, 8), max(z, low), t - r.uniform(1, 8), -.1, step * r.uniform(.9, 1.5), r.choice((STONE, PIERS)), STONE)
                    less(k, 0, 1)
            if t - z > 6 and r.random() < .7:
                tiny(k, r, a, b, u, u + 7, [z + F * j for j in range(max(1, int((t - z) / F) - 1))], 1, step * 1.6)
        return
    x = .5
    cuts = sorted(r.uniform(.1, .9) * l for _ in range(files if l > 9 else 0))
    while x < l - .8:
        w = min(r.uniform(2.4, 7.5), l - .4 - x)
        w = l - .4 - x if l - .4 - x - w < 1.4 else w
        t = tops(x, x + w)
        if t - z > 3:
            q = r.random()
            if cuts and x <= cuts[0] < x + w and w > 2.4:
                # The file: windows one over the other between two blades.
                cuts.pop(0)
                u = x + w / 2
                face(k, a, b, u - 1.05, u + 1.05, z + .2, t - 1.0, .10, BANDS)
                with k.wall(a, b):
                    for e in (-1.3, 1.05):
                        k.box(u + e, u + e + .25, z, t - r.uniform(.6, 2.0), -.1, step * .9, TRIM)
                        less(k, 0, 1)
            elif q > .14:
                h0 = z + (0 if r.random() < .6 else F * r.randrange(max(1, int((t - z) / F / 2))))
                h1 = t - (.5 if r.random() < .55 else r.uniform(1, (t - z) * .4))
                d = step * (r.uniform(.25, .5) if q < .55 else r.uniform(.6, 1.1))
                if h1 - h0 > 2:
                    with k.wall(a, b):
                        k.box(x + .1, x + w - .1, h0, h1, -.1, d, r.choice((STONE, PIERS, PIERS, PLATES)), STONE)
                        less(k, 0)
                    if r.random() < .30 * few:
                        tiny(k, r, a, b, x + .3, x + w - .3, [h0 + F * j for j in range(max(1, int((h1 - h0) / F)))], r.choice((1, 2, 3)), d + .07)
            elif t - z > 10:
                # A channel: a pipe in it, clamps.
                with k.wall(a, b):
                    u = x + w / 2
                    k.box(u - .3, u + .3, z, t - 2, -.1, .6, TRIM)
                    less(k, 0, 1)
                    for j in range(int((t - z) / 11)):
                        k.box(x + .2, x + w - .2, z + 5 + 11 * j, z + 5.9 + 11 * j, -.1, .85, MACHINE)
                        less(k, 0)
        x += w


def bank(k, r, z, T, x0, step, back, y0, y1, ends=None, busy=1.0, grain=.62, calm=.42, high=1.0, sides=(PLATES, PLATES), deep=2.4, lids=ROOF, last=True):
    """One house of a slope, in its frame: it climbs along +x from x0 in tiers of T storeys, each storey `step` further back; its back upright
    at `back`; from y0 to y1, each end moved by ends(x) (mitres). Its fronts are drawers, its terraces decks worked in long strips."""
    e_ = ends or (lambda x: 0.0)
    Y = lambda x: (y0 - e_(x), y1 + e_(x))
    if k.far:
        # (Two or three steps of it.)
        T = [sum(T[:m]) - sum(T[:n]) for n, m in ((0, (len(T) + 1) // 2), ((len(T) + 1) // 2, len(T)))]
    S = [sum(T[:i]) for i in range(len(T) + 1)]
    X = [x0 + step * s for s in S[:-1]]
    H = [z + F * s for s in S]
    prof = [(x0, z), (back, z), (back, H[-1])] + [p for i in range(len(T) - 1, -1, -1) for p in ((X[i], H[i + 1]), (X[i], H[i]))][:-1]
    m = len(prof)
    v = [(x, Y(x)[0], h) for x, h in prof] + [(x, Y(x)[1], h) for x, h in prof]
    f = [(tuple(range(m)), sides[0], 0, None), (tuple(reversed(range(m, 2 * m))), sides[1], 0, None)]
    for i in range(1, m):
        j = (i + 1) % m
        flat = abs(prof[i][1] - prof[j][1]) < .01
        f.append(((j, i, m + i, m + j), lids if flat else WALLS[i % 5], 0, None))
    with kept(k):
        k.put(v, f)
    for i, t in enumerate(T):
        u0, u1 = Y(X[i])
        drawers(k, r, (X[i], u1), (X[i], u0), H[i], F * t, .3 if not ends else 1.0, busy, deep)
        x1 = X[i + 1] if i + 1 < len(T) else back
        if k.far or not last and i == len(T) - 1 or x1 - X[i] < 3:
            continue
        # Its terrace, in long strips along the slope.
        q = (X[i] + 1.0, x1 - (deep + .3 if i + 1 < len(T) else .8), Y(X[i])[0] + .5, Y(X[i])[1] - .5)
        o = None
        if ends:
            q = (q[0], q[1], Y(q[1])[0] + .5, Y(q[1])[1] - .5)
            o = [(q[0], Y(q[0])[0] + 1.0), (q[1], Y(q[1])[0] + 1.0), (q[1], Y(q[1])[1] - 1.0), (q[0], Y(q[0])[1] - 1.0)]
        if k.near:
            machined(k, q, H[i + 1], r, grain, calm, high, False, o=o)
        elif q[1] - q[0] > 4 and i % 2 == 0:
            a = r.uniform(.1, .5)
            c = (q[0] + .6, lerp(q[0], q[1], .55), lerp(q[2], q[3], a), lerp(q[2], q[3], a + .4))
            if not o:
                stand(k, *c, H[i + 1], H[i + 1] + .9, STONE, ROOF)
    return X, H


def edge(k, pts, which=FLOOD, w=.24):
    """A thread of light let in a deck, along an edge."""
    with kept(k):
        strip(k, pts, (0, 0, 1), k.by(w, w * 2, w * 4.5), which)


def head(k, r, x0, x1, y0, y1, z, n=5):
    """What a last roof carries besides its strips: plant, tanks."""
    if min(x1 - x0, y1 - y0) > 3:
        gear(k, rect(x0, x1, y0, y1), z + .2, r, n, (.7, 2.0), 0, 0, 0)


def lane(k, r, z, n, x0, step, y0, y1, back, which=None, share=(.0, 1.0)):
    """Between two houses: a steep way of steel up to the roofs, dark, now and then a thread of light on part of it."""
    if k.far:
        return
    h = z + F * n
    with kept(k):
        hull(k, [[(x0, y0, z - .1), (back - .6, y0, z - .1), (back - .6, y1, z - .1), (x0, y1, z - .1)], [(x0 + .3, y0, z + .3), (back - .6, y0, h), (back - .6, y1, h), (x0 + .3, y1, z + .3)]], TRIM, DECK if k.near else TRIM)
        less(k, -2)
    if which is not None:
        a, b = share
        m = (y0 + y1) / 2
        p = lambda t: (lerp(x0 + .3, back - .6, t), m, lerp(z + .3, h, t) + .35)
        with kept(k):
            strip(k, [p(a), p(b)], (-F, 0, step), k.by(.26, .5, 1.0), which)
    if k.near:
        # Rungs.
        m = int(n * 2)
        for i in range(m):
            t = (i + .5) / m
            x, y = lerp(x0 + .3, back - .6, t), lerp(z + .3, h, t)
            k.box(x - .5, x + .5, y0, y1, y - .4, y + .28, STONE if i % 3 else TRIM)
            less(k, 0, 2, 4)


def pylon(k, r, q, z, top, files=.1, which=None, crowned=True):
    """A service shaft: a plated mass, blind, its head planed, its roof sunk."""
    c = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
    w, d = q[1] - q[0], q[3] - q[2]
    o1 = rect(c[0] - w * .46, c[0] + w * .46, c[1] - d * .46, c[1] + d * .46)
    if k.far:
        with kept(k):
            return stand(k, *q, z, top, PIERS, TRIM)
    mass(k, r, [(z, rect(*q)), (top - 1.8, o1)], wide=(1.8, 4.2), step=.35, files=files, wall=PIERS, mats=(None, STONE), over=1.0, low=z + 1)
    if crowned:
        crown(k, o1, top - 1.8, r, 1.8, .6, 1.4, None, n=3, masts=0)
    if which is not None:
        a, b = rect(*q)[0], rect(*q)[1]
        t = lerp(z, top, .62)
        thread(k, a, b, w * .5, t, min(t + 9, top - 4), .75, which)


def beam_(k, r, q, z, h, which=ICE, grain=.7, lit_=(.2, .6)):
    """A long house thrown across: a blind plated bar, a deck worked in strips on its back, one thread of light down part of its side."""
    v = q[1] - q[0] > q[3] - q[2]
    if not k.far:
        with kept(k):
            k.box(*q, z, z + 1.0, TRIM)
    deckmass(k, q, z + .3, z + h, r, .9, PIERS, .4, True, grain, .42, 1.0, v)
    c = rect(*q)
    for n in ((0, 2) if v else (1, 3)):
        a, b = c[n], c[(n + 1) % 4]
        l = math.dist(a, b)
        if which is not None and n < 2:
            thread(k, a, b, l * lit_[0], z + h * .34, z + h * .34 + .22, 1.05, which, l * (lit_[1] - lit_[0]))
        if not k.far:
            tiny(k, r, a, b, 3, l - 5, [z + F * i for i in range(int(h / F))], k.by(6, 3, 0), 1.0)
    if k.near:
        # Its belly: girders.
        for t in range(int((q[1] - q[0] if v else q[3] - q[2]) / 9)):
            u = 4 + 9 * t
            k.box(*((q[0] + u, q[0] + u + 1.0, q[2] + .8, q[3] - .8) if v else (q[0] + .8, q[1] - .8, q[2] + u, q[2] + u + 1.0)), z - 1.0, z + .1, TRIM)
            less(k, 1)


# ---- The blocks ----

def gradin1(k, p, s):
    """The valley: two slopes of tiers face each other over a trench where the cold light is; two long blind houses thrown across, shafts that
    stand out of the slopes."""
    r, z = random.Random(s * 7 + 811), 24
    ground(k, r, 90, z, files=.08)
    x0, step, back = 7.0, 3.3, 50.4
    E = [(-50.4, -16.0, 12), None, (-12.6, 21.0, 10), (21.0, 50.4, 12)]
    B = [(-50.4, -20.6, 8), (-20.6, 14.0, 11), None, (17.4, 50.4, 9)]
    with laid(k):
        for turn, L in ((0, E), (PI, B)):
            with k.at(0, 0, 0, turn):
                for i, q in enumerate(L):
                    e = random.Random(s * 31 + 7 * i + int(turn))
                    if q is None:
                        a, b = L[i - 1], L[i + 1]
                        lane(k, e, z, min(a[2], b[2]) - 1, x0 + 1, step, a[1], b[0], back, WARM if turn else None, (.05, .55))
                        continue
                    y0, y1, n = q
                    d = (0, 1.7, .8, 0)[i]
                    T = climb(n, e)
                    X, H = bank(k, e, z, T, x0 + d, step, back, y0, y1)
                    skin(k, e, (back, y0), (back, y1), z, lambda *_: H[-1], files=2)
                    f = lambda u: H[max(1, sum(1 for x in X if x <= u))] if u > X[0] else z
                    if y0 < -50:
                        skin(k, e, (X[0], y0), (back, y0), z, lambda u0, u1: f(X[0] + u0 + .2), files=1, step=.5)
                    if y1 > 50:
                        skin(k, e, (back, y1), (X[0], y1), z, lambda u0, u1: f(back - u1 + .2), files=1, step=.5)
                    if not k.far:
                        head(k, e, X[-1] + 2.5, back - 1.5, y0 + 3, y1 - 3, H[-1], 5)
        trench(k, (0, -50), (0, 50), 12, z, z + 8, r, ICE, True, .5, 2)
        for x, y, t in ((31, -8, 78), (-30, 34, 72), (-38, -36, 66)):
            pylon(k, r, (x - 4, x + 4, y - 3.2, y + 3.2), z + 10, t, .12, (AMBER, None, ICE)[(x > 0) + 2 * (y > 0)] if y < 0 else None)
        beam_(k, r, (-27, 27, -33.5, -23.5), z + F * 5, 9.0, FLOOD)
        mast_(k, 46, -46, z + 48, 14, r)
        mast_(k, -46, -8, z + 44, 11, r)
        if not k.far:
            beam_(k, r, (-23, 23, 25.5, 33), z + F * 3 + 1, 7.4, None)


def gradin2(k, p, s):
    """The octagon: tiers go down on seven sides to one round court, higher and higher away from the gate; over the gate a blind house closes
    the ring; in the four corners of the block stand plated stumps of four heights."""
    r, z = random.Random(s * 9 + 822), 20
    ground(k, r, 90, z, files=.08)
    t = math.tan(PI / 8)
    R0, step, back = 13.0, 3.4, 50.3
    N = (0, 6, 8, 10, 11, 10, 8, 6)
    with laid(k):
        for i, n in enumerate(N):
            if not n:
                continue
            with k.at(0, 0, 0, -PI / 2 + TAU * i / 8):
                e = random.Random(s * 41 + i)
                T = climb(n, e)
                X, H = bank(k, e, z, T, R0, step, back, 0, 0, lambda x: x * t, sides=(PIERS, PIERS), deep=1.5)
                w = back * t
                skin(k, e, (back, -w), (back, w), z, lambda *_: H[-1], files=1 + i % 2)
                if i in (3, 4, 5, 6):
                    # (The rim of the high half: one thread of light, broken where it goes up.)
                    u = back - 1.6
                    edge(k, [(u, -u * t + 1.2, H[-1] + k.by(.9, 1.2, 1.4)), (u, u * t - 1.2, H[-1] + k.by(.9, 1.2, 1.4))])
                if not k.far:
                    head(k, e, X[-1] + 3, back - 2, -X[-1] * t + 4, X[-1] * t - 4, H[-1], 3 + i % 3)
        for i, (x, y, h) in enumerate(((-1, -1, 50), (1, -1, 41), (1, 1, 65), (-1, 1, 58))):
            pylon(k, r, (*sorted((x * 37.4, x * 50.6)), *sorted((y * 37.4, y * 50.6))), z, h, .16, (None, ICE, AMBER, None)[i])
        mast_(k, 44, 0, z + 40, 12, r)
        N8 = lambda R: ring(0, 0, R, 8, PI / 8)
        # The gate: a trench of light under a blind house.
        trench(k, (0, -50.5), (0, -14), 9, z, z + 8, r, ICE, True, .45, 2)
        beam_(k, r, (-19, 19, -50.2, -39.5), z + F * 2.6, 11.0, None)
        if k.far:
            return
        for m in (-1, 1):
            q = sorted((m * 5.2, m * 13.5))
            deckmass(k, (*q, -37.5, -20 - 2.6 * (m > 0)), z, z + 5.5 + m, r, .7, STONE, .3, True, .6, .4, 1.0)
        # The court: black floor, one ring of light, a shaft down its middle.
        with kept(k):
            line(k, [(*q, z + .4) for q in N8(10.6) + N8(10.6)[:1]], k.by(.14, .3, .8), FLOOD)
            k.lathe([(5.4, z), (5.4, z + 1.1), (4.6, z + 1.5), (2.2, z + 1.5), (1.7, z + 9.0), (1.2, z + 9.6)], 8, [STONE, STONE, TRIM, PIERS, TRIM], (0, 0), top=TRIM, turn=PI / 8, flags=(0,))
            less(k, -2)


def gradin3(k, p, s):
    """The mill: four slopes turn round one core, each climbing toward the back of the next, with a deep alley between; the core is two blind
    slabs shoulder to shoulder, a slot of white light between them."""
    r, z = random.Random(s * 9 + 833), 24
    ground(k, r, 90, z, files=.08)
    x0, back, y1 = -50.2, 4.6, -10.4
    N = ((13, 11), (11, 13), (12, 10), (10, 12))
    with laid(k):
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                for j, (a, b) in enumerate(((-50.3, -29.4), (-26.4, y1))):
                    e = random.Random(s * 51 + 9 * i + j)
                    n = N[i][j]
                    step, d = 47.0 / n, 2.2 * j
                    T = climb(n, e)
                    X, H = bank(k, e, z, T, x0 + d, step, back, a, b, grain=.7)
                    if k.far:
                        continue
                    f = lambda u: H[max(1, sum(1 for x in X if x <= u))] if u > X[0] else z
                    skin(k, e, (back, a), (back, b), z, lambda *_: H[-1], files=1)
                    if j == 0:
                        skin(k, e, (X[0], a), (back, a), z, lambda u0, u1: f(X[0] + u0 + .2), files=1, step=.6)
                    else:
                        skin(k, e, (back, b), (X[0], b), z, lambda u0, u1: f(back - u1 + .2), files=1, step=.6)
                    head(k, e, X[-1] + 2, back - 1.5, a + 2, b - 2, H[-1], 3)
                if not k.far:
                    lane(k, r, z, min(N[i]) - 1, x0 + 2.5, 47.0 / min(N[i]), -29.4, -26.4, back, (WARM, None, ICE, None)[i], (.3, .85))
                    trench(k, (-50, -7.6), (-10, -7.6), 4.6, z, z + 9, r, (ICE, None)[i % 2], True, .4, 1)
        for x0_, x1_, t in ((-9.6, -1.1, 87.0), (1.1, 9.6, 84.0)):
            q = (x0_, x1_, -9.6, 9.6)
            if k.far:
                with kept(k):
                    stand(k, *q, z, t, PIERS, TRIM)
                continue
            mass(k, r, [(z, rect(*q)), (t - 2.4, rect(x0_, x1_, -8.8, 8.8))], wide=(2.4, 5.5), step=.5, files=.10, wall=PIERS, mats=(None, STONE), over=1.4, low=z + 30, blind=(1,) if x0_ < 0 else (3,))
            hull(k, [at_z(rect(x0_ - .3, x1_ + .3, -9.1, 9.1), t - 2.5), at_z(rect(x0_ + .7, x1_ - .7, -7.6, 7.6), t)], STONE, ROOF, TRIM)
        for a, b in (((-1.0, -7.4), (1.0, -7.4)), ((1.0, 7.4), (-1.0, 7.4))):
            thread(k, a, b, 1.0, 66, 81, 0, FLOOD, 1.1)
        mast_(k, -5, 5, 86.4, 2.6, r, red=False)


def gradin4(k, p, s):
    """The frame: four feet in tiers carry four long blind houses, two on two like the logs of a cabin; between them a deck cut by two trenches
    of light, a gantry astride one of them."""
    r, z = random.Random(s * 9 + 844), 24
    ground(k, r, 90, z, files=.06)
    c = 37.6
    with laid(k):
        for i in range(4):
            with k.at(0, 0, 0, PI / 2 * i):
                e = random.Random(s * 61 + i)
                T = (3, 3) if k.far else ((2, 3, 2), (3, 2, 2), (2, 2, 3), (3, 3))[i]
                X, H = bank(k, e, z, list(T), 14.0 + (i % 2) * 2.4, 4.0, 50.3, 21.0, 50.3, busy=1.3)
                if k.far:
                    continue
                f = lambda u: H[max(1, sum(1 for x in X if x <= u))] if u > X[0] else z
                skin(k, e, (50.3, 21.0), (50.3, 50.3), z, lambda *_: H[-1], files=1)
                skin(k, e, (50.3, 50.3), (X[0], 50.3), z, lambda u0, u1: f(50.3 - u1 + .2), files=1, step=.6)
                skin(k, e, (X[0], 21.0), (50.3, 21.0), z, lambda u0, u1: f(X[0] + u0 + .2), files=1, step=.8)
        for m in (-1, 1):
            beam_(k, r, (-50.7, 50.7, *sorted((m * (c - 7.4), m * (c + 7.4)))), z + 26.2, 11.6, (ICE, None)[m > 0], .9, (.28, .66))
            beam_(k, r, (*sorted((m * (c - 6.4), m * (c + 6.4))), -50.4, 50.4), z + 38.2, 11.0, (None, FLOOD)[m > 0], .9, (.36, .62))
            if m > 0:
                # Down the back of one of them two threads, as along a runway.
                for u in (-4.9, 4.9):
                    edge(k, [(c + u, -29, z + 49.2 + k.by(.9, 1.3, 1.4)), (c + u, 29, z + 49.2 + k.by(.9, 1.3, 1.4))])
            for n in (-1, 1):
                q = (m * c - 4.4, m * c + 4.4, n * c - 4.0, n * c + 4.0)
                pylon(k, r, q, z + 48, (80, 76, 83, 78)[(m > 0) + 2 * (n > 0)], .08)
        if k.far:
            sheet(k, (-1, -48, z + .4), (2, 0, 0), (0, 96, 0), TUBE, ICE, (1, 1))
            return
        # The deck: four plates, two trenches that cross.
        for x0, x1, y0, y1, h in ((-29, -4, -29, -3.6, 4.4), (4, 29, -29, -3.6, 6.2), (-29, -4, 3.6, 29, 6.8), (4, 29, 3.6, 29, 4.8)):
            deckmass(k, (max(x0, -20), min(x1, 20), max(y0, -20), min(y1, 20)), z, z + h, r, .8, STONE, .35, True, .8, .36, 1.3)
        trench(k, (0, -50), (0, 50), 7.6, z, z + 5, r, ICE, True, .55, 2)
        trench(k, (-50, 0), (50, 0), 6.8, z, z + 5, r, None, True, .5, 2)
        glare(k, -17, 17, z + 6.8, .8, 2.6, 1.4, FLOOD, 5)


def gradin5(k, p, s):
    """The cliff: one slope from the canyon to a crest sixty metres up, across the whole block, its terraces broad decks worked in strips;
    three houses that slid past one another, two dark lanes, one of them with a thread of light all the way."""
    r, z = random.Random(s * 7 + 855), 24
    ground(k, r, 90, z, files=.08)
    x0, back = -49.6, 50.0
    H_ = [(-50.4, -17.4, 14, 0), None, (-13.8, 15.2, 13, 3.4), None, (18.8, 50.4, 15, .8)]
    step = 5.7
    with laid(k):
        mast_(k, 44, -44, z + 56, 8, r)
        for i, q in enumerate(H_):
            e = random.Random(s * 37 + 7 * i)
            if q is None:
                a, b = H_[i - 1], H_[i + 1]
                lane(k, e, z, min(a[2], b[2]) - 1, x0 + 2, step, a[1], b[0], back, (ICE, None)[i > 2], (.02, .98))
                continue
            y0, y1, n, d = q
            X, H = bank(k, e, z, climb(n, e), x0 + d, step, back, y0, y1, grain=.95, calm=.36, high=1.25)
            skin(k, e, (back, y0), (back, y1), z, lambda *_: H[-1], files=3)
            f = lambda u: H[max(1, sum(1 for x in X if x <= u))] if u > X[0] else z
            if y0 < -50:
                skin(k, e, (X[0], y0), (back, y0), z, lambda u0, u1: f(X[0] + u0 + .2), files=3, step=.5)
            if y1 > 50:
                skin(k, e, (back, y1), (X[0], y1), z, lambda u0, u1: f(back - u1 + .2), files=3, step=.5)
            if not k.far:
                head(k, e, X[-1] + 3, back - 2, y0 + 3, y1 - 3, H[-1], 5)
        for y, t in ((-15.6, 87), (17.0, 84)):
            pylon(k, r, (42.6, 50.9, y - 3.4, y + 3.4), z + 30, t, .1, None)
        # Two houses that stand out of the slope.
        for x, y, h, w in ((-18, -36, 62, 11), (6, 36, 78, 12)):
            pylon(k, r, (x, x + w, y - 7, y + 7), z + 12, h, .22, (AMBER, None)[y > 0])


def gradin6(k, p, s):
    """The carpet: low and broad, four long houses that wind up round their courts, two storeys at the gate, nine at the end; a cross of
    trenches between them, and no two turn the same way."""
    r, z = random.Random(s * 9 + 866), 24
    ground(k, r, 90, z, files=.06)
    w, half = 13.4, 23.4
    # The wings, one after the other round the court: (x0, x1, y0, y1) and which sides are free of the next.
    P = [(-half, 2.0, -half, -half + w), (2.0, half, -half, -half + w), (half - w, half, -half + w, 6.0), (half - w, half, 6.0, half), (-6.0, half - w, half - w, half), (-half, -6.0, half - w, half)]
    SETS = ((2, 3, 4, 6, 7, 9), (3, 3, 5, 5, 7, 8), (2, 4, 4, 6, 6, 8), (3, 4, 6, 7, 7, 9))
    with laid(k):
        for m, (sx, sy, turn) in enumerate(((-1, -1, 0), (1, -1, 2), (1, 1, 1), (-1, 1, 3))):
            e = random.Random(s * 83 + 5 * m)
            H = SETS[m]
            with k.at(sx * 27.2, sy * 27.2, 0, turn * PI / 2):
                if k.far:
                    # (Three wings of it, the highest with its plant.)
                    for q, h in (((-half, half, -half, -half + w), H[1]), ((half - w, half, -half + w, half), H[3]), ((-half, half - w, half - w, half), H[5])):
                        with kept(k):
                            stand(k, *q, z, z + F * h, WALLS[(h + m) % 5], ROOF)
                    stand(k, -half + 2, -4, half - w + 2, half - 2, z + F * H[5], z + F * H[5] + 1.6, STONE, ROOF)
                for i, q in enumerate(P) if not k.far else ():
                    top = z + F * H[i]
                    with kept(k):
                        stand(k, *q, z, top, WALLS[(i + m) % 5], ROOF)
                        if not k.near and i in (3, 5):
                            stand(k, q[0] + 1.4, q[1] - 1.4, q[2] + 1.4, q[3] - 1.4, top, top + 1.6, STONE, ROOF)
                    c = rect(*q)
                    for n in range(4):
                        A, B = c[n], c[(n + 1) % 4]
                        M = ((A[0] + B[0]) / 2 + (0, .5, 0, -.5)[n], (A[1] + B[1]) / 2 + (-.5, 0, .5, 0)[n])
                        o = max([H[j] for j, p_ in enumerate(P) if p_[0] < M[0] < p_[1] and p_[2] < M[1] < p_[3]] or [0])
                        if o >= H[i]:
                            continue
                        if n in (0, 2) and math.dist(A, B) > 14 or (H[i] - o) < 4 or e.random() < .5:
                            h, y = H[i] - o, z + F * o
                            if h > 4:
                                # (Two tiers of drawers, one lip over the other.)
                                drawers(k, e, A, B, y, F * (h // 2), .3, .8, 1.6)
                                y, h = y + F * (h // 2), h - h // 2
                            drawers(k, e, A, B, y, F * h, .3, .8, 1.2)
                        else:
                            skin(k, e, A, B, z + F * o, lambda *_: top, 1.0, 1, .8)
                    if k.near:
                        machined(k, (q[0] + 1.0, q[1] - 1.0, q[2] + 1.0, q[3] - 1.0), top, e, 1.0, .42, 1.1)
                # Its court: black, one thread of light in the floor.
                edge(k, [(-half + 1.5, 0, z + .5), (half - w - 2, 0, z + .5)], (WARM, ICE, FLOOD, ICE)[m], .3)
                if m % 2 == 0:
                    # And one along the edge of its highest roof.
                    edge(k, [(-half + 1.4, half - 1.6, z + F * H[5] + k.by(1.0, 1.3, 1.4)), (-7.0, half - 1.6, z + F * H[5] + k.by(1.0, 1.3, 1.4))])
                mast_(k, half - 3, half - 3, z + F * H[3], 9 + 2 * m, r)
        trench(k, (0, -50), (0, 50), 7.4, z, z + 9, r, ICE, True, .45, 2)
        trench(k, (-50, 0), (50, 0), 7.4, z, z + 9, r, None, True, .45, 2)
        for x, y, h in ((-4.6, 34, 63), (30, -4.4, 56)):
            pylon(k, r, (x - 3.4, x + 3.4, y - 3.4, y + 3.4), z, h, .14, (None, AMBER)[x > 0])
