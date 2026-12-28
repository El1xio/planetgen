"""Style "verre", fourteen more towers (sortes.py: tour1 to tour10, large1 to large4), with the words of
recettes_verre.py. No two hold up in the same way, none is lit as another is."""
import math
import random
from kit import BANDS, HULL, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, WATER, facet, grown, lerp, rect, ring, soft, turned
from mathutils import Vector
from recettes_neon import LETTERS, SCREEN, SHEET, STALL, SUNK, TUBE, board, laid, less, panel, stand, tube
from recettes_verre import AMBER, BLUE, CAST, FIRE, FLOOD, GOLD, GREEN, HALL, HOUSE, ICE, NET, PALE, PINK, POOL, RED, ROSE, TEAL, VIOLET, WHITE
from recettes_verre import aerial, ball, bed, belt, blinker, cap_light, cooler, deck, fins, flats, grown_, hall, hem, hoist, inset, kerb, leafy, ledge_round, line, lit, name_on, net, one, oval_, porch, pool, raw, rise, rod, roof, round_, sheet, sides, skin, slab_, steps_of, strip, tree


def head(k, o, h, up, wall=WATER, hue=WHITE, r=.4):
    """The last of a tower, cut as `up` says at each corner; a hem of light on the cut."""
    n = len(o)
    v = [(*q, h - .5) for q in o] + [(*q, up(q)) for q in o]
    k.put(v, [((j, (j + 1) % n, n + (j + 1) % n, n + j), wall, 0, None) for j in range(n)] + [((n, n + j, n + j + 1), wall, 0, None) for j in range(1, n - 1)] + [(tuple(reversed(range(n))), TRIM, 0, None)])
    if hue is not None:
        line(k, [(*q, up(q) + .3) for q in [*o, o[0]]], r, hue)


def tour1(k, p, s):
    """A square that turns a third of the way round as it climbs; its four edges are lines of one colour; at its head they
    go on alone, four blades about a lit box."""
    r, t = random.Random(s * 17 + 1), 860.0
    n = k.by(16, 12, 8)

    def at(z, d=0.0):
        f = z / t
        R = 43 * (1 - .50 * f) + d
        out = []
        for i in range(n):
            u = TAU * i / n
            q = 1 / (abs(math.cos(u)) ** 3.4 + abs(math.sin(u)) ** 3.4) ** (1 / 3.4)
            out.append((R * q * math.cos(u), R * q * math.sin(u)))
        return turned(out, 2.1 * max(0, f - .08) + PI / 8)
    zs = [0, 72] + steps_of(72, 780, k.by(30, 14, 6))[1:]
    rise(k, at, zs, [PLATES, WATER], ROOF, t, True)
    with laid(k):
        porch(k, soft(0, 0, 116, 116, 24, k.by(3, 2, 1)), r, 86, HOUSE)
        c = [i for i in range(n) if (i * 8 / n) % 2 == 1]
        for i in c:
            pts = [(*at(z, .7)[i], z) for z in zs if z >= 72]
            if k.far:
                strip(k, pts, (*Vector(at(400)[i]).normalized(), 0), 2.0, HOUSE)
            else:
                line(k, pts, k.by(.5, .7, 1), HOUSE)
                # The blades that go on.
                a, b, e = at(780, .4)[i], at(780, .4)[i - 1], at(780, .4)[(i + 1) % n]
                k.loft([([tuple(Vector(a).lerp(Vector(b), .7)), a, tuple(Vector(a).lerp(Vector(e), .7)), tuple(Vector(a) * .93)], 779), ([(a[0] * .97 + g, a[1] * .97 + h) for g, h in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], 836)], TRIM, TRIM, TRIM)
                line(k, [(a[0] * 1.012, a[1] * 1.012, 780), (a[0] * .985, a[1] * .985, 836)], k.by(.4, .5, 1), HOUSE)
        cap_light(k, ring(0, 0, 13, 8, .4), 780, 22, FLOOD, step=5)
        if k.far:
            return
        for z in range(112, 776, k.by(40, 160, 999)):
            if z % 160 == 112:
                belt(k, at(z), at(z + 8), z, z + 8, .35)
            elif k.near:
                ledge_round(k, at(z), z, .55, .5)
        kerb(k, at(780), 780, 1.6, .6)
        aerial(k, 0, 0, 803, 52, r, 4)


def tour2(k, p, s):
    """A splinter: six panes of glass as high as the clouds lean on one another round a lit heart and end where they
    like; between every two a slit one sees the light through."""
    r, t = random.Random(s * 17 + 2), 720.0
    m = 6
    hs = (662, 706, 610, 560, 684, 520)
    R = lambda z: lerp(55, 5.0, (z / t) ** .92)
    rise(k, lambda z: ring(0, 0, R(z) * .84, m, 0), (0, 60, 330, 560) if not k.far else (0, 560), [PLATES, WATER, WATER], TRIM, t)
    with laid(k):
        for i in range(m):
            a, h = (i + .5) * TAU / m, hs[i]
            u, w = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))

            def at(z):
                x, y = R(z) * .93, R(z) * .40 + 1.2
                d = 2.6 * (1 - .6 * z / t)
                skew = 3.0 * math.sin(i * 2.4) * z / t
                return [tuple(u * (x + e) + w * (y * f + skew)) for e, f in ((-d, -1), (d, -.96), (d, .96), (-d, 1))]
            zs = [30, h - 34] if k.far else [30, 200, 400, h - 34]
            skin(k, [(at(z), z) for z in zs], [WATER, WATER if i % 2 else PLATES], TRIM, TRIM)
            o = at(h - 34)
            way = 1 if i % 2 else -1
            head(k, o, h - 34, lambda q: h - 17 + way * 17 * (Vector(q) - u * (R(h - 34) * .93)).dot(w) / (R(h - 34) * .40 + 1.2) * .98, WATER, None if k.far else WHITE, k.by(.3, .45, .9))
            # The slit: a thread of light in its depth, all its height.
            b = i * TAU / m
            z1 = min(h, hs[i - 1]) - 40
            q0, q1 = ((R(z) * .80 * math.cos(b), R(z) * .80 * math.sin(b), z) for z in (74, z1))
            if not k.far or i % 2:
                tube(k, tuple(v * 1.06 if e < 2 else v for e, v in enumerate(q0)), tuple(v * 1.06 if e < 2 else v for e, v in enumerate(q1)), k.by(.45, .7, 1.3), (WHITE, ICE)[i % 2])
            if k.near:
                for e in (1, 2):
                    rod(k, [(*(Vector(at(z)[e]) * 1.004), z) for z in zs], .32, TRIM, 3)
        if k.far:
            return porch(k, ring(0, 0, 76, 8, .2), r, 80, ICE)
        porch(k, ring(0, 0, 76, k.by(18, 10, 6), .2), r, 80, ICE)
        for z in range(140, 540, k.by(78, 156, 999)):
            o = [(x * 1.0, y * 1.0) for x, y in ring(0, 0, R(z) * .84, m, 0)]
            for i in range(m):
                a, b = Vector(o[i]), Vector(o[(i + 1) % m])
                c = (a + b) / 2 * 1.0
                with k.wall(tuple(a.lerp(b, .5) + (a - b) * .44 + c.normalized() * (R(z) * .127 + 2.7)), tuple(a.lerp(b, .5) - (a - b) * .44 + c.normalized() * (R(z) * .127 + 2.7))):
                    panel(k, 0, (b - a).length * .88, z, z + 8, .35, MACHINE, TRIM, 1.0)
        aerial(k, 0, 0, 560, 130, r, 4)


def tour3(k, p, s):
    """Three blades stand round nothing: a shaft of air one looks up through, rings that tie them, lifts of light on
    their inner sides."""
    r, t = random.Random(s * 17 + 3), 760.0
    foot = lambda z: ring(0, 0, 64 - .08 * z, k.by(18, 12, 6), .1)
    rise(k, foot, (0, 86), [PLATES], ROOF, t)
    hs = (730, 660, 580)
    d = lambda z: lerp(34, 13.5, (z / t) ** .9)
    with laid(k):
        for i, h in enumerate(hs):
            a = i * TAU / 3 + .35

            def at(z, g=0.0):
                f = z / t
                l, w, c = lerp(17, 7, f) + g, lerp(17, 9, f) + g, d(z)
                o = [(c - l * .8, -w * .55), (c - l * .1, -w), (c + l * .8, -w * .62), (c + l * 1.1, 0), (c + l * .8, w * .62), (c - l * .1, w), (c - l * .8, w * .55)]
                if k.far:
                    o = [o[0], o[2], o[4], o[6]]
                return turned(o, a)
            zs = steps_of(60, h - 40, k.by(7, 4, 2))
            skin(k, [(at(z), z) for z in zs], [WATER, PLATES, WATER, WATER], TRIM, TRIM)
            u = Vector((math.cos(a), math.sin(a)))
            c = d(h - 40)
            head(k, at(h - 40), h - 40, lambda q: h - 20 + 1.9 * (Vector(q).dot(u) - c), WATER, None if k.far else TEAL, k.by(.3, .45, .9))
            pts = [(*(u * (d(z) - lerp(17, 7, z / t) * .8 - .5)), z) for z in zs]
            if k.far:
                strip(k, pts, (*(-u), 0), 2.6, TEAL)
                strip(k, [(*(u * (d(z) + lerp(17, 7, z / t) * 1.15 + .3)), z) for z in zs], (*u, 0), 2.0, TEAL)
                continue
            line(k, pts, k.by(.55, .8, 1), TEAL)
            for z in range(130 + 30 * i, int(h) - 60, k.by(150, 150, 999)):
                belt(k, at(z), at(z + 8), z, z + 8, .35)
            if k.near:
                # The keel, in metal; cabins alight that go up inside.
                rod(k, [(*(u * (d(z) + lerp(17, 7, z / t) * 1.1 + .15)), z) for z in zs], .7, TRIM, 4)
                for j in range(5):
                    z = r.uniform(110, h - 80)
                    c = u * (d(z) - lerp(17, 7, z / t) * .8 - 1.1)
                    k.box(c.x - 1.3, c.x + 1.3, c.y - 1.3, c.y + 1.3, z, z + 4.5, TRIM)
                    lit(k, WHITE)
        for j, z in enumerate((178, 292, 406, 512)):
            R = d(z) - 1
            if k.far and j % 2:
                continue
            n = k.by(24, 12, 6)
            k.hoop([(R - 3.4, z), (R + 1.5, z), (R + 1.5, z + 5), (R - 3.4, z + 5)], n, [TRIM, WATER, ROOF, WATER])
            if not k.far:
                hem(k, ring(0, 0, R - 3.6, n), z + .4, k.by(.3, .45, .6), WHITE)
                hem(k, ring(0, 0, R + 1.8, n), z + .4, k.by(.3, .45, .6), WHITE)
        if k.far:
            return
        porch(k, soft(0, 0, 146, 146, 40, k.by(4, 3, 1)), r, 82, TEAL)
        pool(k, (-11, 11, -11, 11), 86, r)


def tour4(k, p, s):
    """A spire of eight sides wrapped in a net of white bars, a point of light at every knot, two spirals of amber that
    chase one another to the top; cut aslant over a hall for looking out."""
    r, t = random.Random(s * 17 + 4), 600.0
    m = 8
    R = lambda z: lerp(52, 15, (z / 560) ** 1.15)
    at = lambda z, d=0.0, a=0.0: ring(0, 0, R(z) + d, m, a)
    zs = steps_of(0, 548, k.by(8, 6, 2))
    rise(k, at, zs, [PLATES, SHELL], TRIM, t)
    with laid(k):
        head(k, at(548), 548, lambda q: 566 + 14 * q[0] / R(548), WATER, AMBER, k.by(.35, .5, .9))
        bands = 13
        step = [548 * (i / bands) for i in range(bands + 1)]
        for w in (1, -1):
            for q in range(m if k.near else 4 if not k.far else 1):
                # Each bar goes round half a side a band.
                pts = []
                for i in range(2, bands + 1):
                    a = TAU / m * ((q if k.near else 2 * q) + w * i / 2)
                    c = R(step[i]) * (1.0 if i % 2 == 0 else math.cos(PI / m)) + .8
                    pts.append((c * math.cos(a), c * math.sin(a), step[i]))
                if k.far:
                    line(k, pts[::3], 1.2, AMBER)
                elif q in (0, 4) and k.near or not k.near and q in (0, 2):
                    line(k, [(x * 1.02, y * 1.02, z) for x, y, z in pts], k.by(.45, .7, 1), AMBER)
                    k.near and rod(k, pts, .7, HULL, 4)
                else:
                    rod(k, pts, k.by(.7, .9, 1), HULL, 4)
                if k.near:
                    for i, (x, y, z) in enumerate(pts):
                        if w > 0:
                            k.box(x * 1.02 - .5, x * 1.02 + .5, y * 1.02 - .5, y * 1.02 + .5, z - .5, z + .5, TRIM)
                            lit(k, WHITE)
        if k.far:
            return porch(k, ring(0, 0, 64, 7, .2), r, 80, AMBER)
        porch(k, ring(0, 0, 66, k.by(16, 10, 6), .2), r, 80, AMBER)
        for z in (252, 420, 520):
            skin(k, [(at(z, .5), z), (at(z + 9, .5), z + 9)], TRIM, code=(STALL, HALL + 1), only=range(m))
            for e in (0, 9):
                ledge_round(k, at(z + e), z + e, 1.4, .7)
        aerial(k, -6, 0, 552, 46, r, 3)


def tour5(k, p, s):
    """Bones outside: four legs of steel that lean in from the ground to the head, great crosses between them as high as
    twenty storeys, lit along one arm of each; the glass hangs back behind."""
    r, t = random.Random(s * 17 + 5), 900.0
    W = lambda z: lerp(44, 16, (z / 850) ** .85)
    n = k.by(8, 8, 4)
    zs = [90 + 760 * (1 - (1 - i / 8) ** 1.12) for i in range(9)]
    body = lambda z: facet(rect(-W(z) + 5, W(z) - 5, -W(z) + 5, W(z) - 5), 4)[0] if not k.far else rect(-W(z) + 3, W(z) - 3, -W(z) + 3, W(z) - 3)
    rise(k, body, (0, 90, 300, 560, 812) if not k.far else (0, 90, 812), [PLATES, PLATES, WATER, PLATES] if not k.far else [PLATES, WATER], ROOF, t)
    with laid(k):
        porch(k, soft(0, 0, 108, 108, 10, k.by(2, 1, 1)), r, 84, HOUSE)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q = k.by(8, 4, 2)
            for i in range(q):
                a, b = zs[i * 8 // q], zs[(i + 1) * 8 // q]
                w, v = lerp(5.4, 2.6, a / 850), lerp(5.4, 2.6, b / 850)
                k.loft([(rect(sx * W(a) - w / 2, sx * W(a) + w / 2, sy * W(a) - w / 2, sy * W(a) + w / 2), a - 1), (rect(sx * W(b) - v / 2, sx * W(b) + v / 2, sy * W(b) - v / 2, sy * W(b) + v / 2), b)], HULL, HULL)
                less(k, -1, -2)
        for side in range(4 if not k.far else 2):
            with k.at(turn=side * PI / 2):
                for i in range(8):
                    a, b = zs[i], zs[i + 1]
                    w = lerp(2.6, 1.3, a / 850)
                    way = 1 if i % 2 else -1
                    p0, p1 = (-W(a) * way, -W(a), a), (W(b) * way, -W(b), b)
                    if k.far:
                        if i % 2 == 0:
                            strip(k, [(p0[0], p0[1] - 1.5, p0[2]), (p1[0], p1[1] - 1.5, p1[2])], (0, -1, 0), 2.6, HOUSE)
                        continue
                    k.bar(p0, p1, w, w, HULL)
                    tube(k, (p0[0], p0[1] - w * .6, p0[2]), (p1[0], p1[1] - w * .6, p1[2]), k.by(.35, .6, 1), HOUSE)
                    if k.near or i % 2:
                        k.bar((-p0[0], *p0[1:]), (-p1[0], *p1[1:]), w, w, HULL)
                    if i:
                        k.box(-W(a), W(a), -W(a) - w * .4, -W(a) + w * .4, a - w * .5, a + w * .5, HULL)
        o = rect(-W(812) + 3, W(812) - 3, -W(812) + 3, W(812) - 3)
        cap_light(k, o, 812, 26, FLOOD, HULL, 6)
        if k.far:
            return k.box(-.9, .9, -.9, .9, 838, 890, TRIM)
        for i in range(1, 8):
            z = zs[i]
            belt(k, body(z), body(z + 8), z - 4, z + 4, .4)
            if k.near:
                for j in range(4):
                    a, b = sides((-W(z) + 5, W(z) - 5, -W(z) + 5, W(z) - 5))[j]
                    hall(k, tuple(Vector(a).lerp(Vector(b), .2)), tuple(Vector(a).lerp(Vector(b), .8)), z + 5, 8, i + j, .3, False)
        for x, y, h in ((-7, -5, 58), (7, 5, 46)):
            aerial(k, x, y, 838, h, r, 5)


def tour6(k, p, s):
    """A pencil of white stone, a window to a room, all of them square; every twelfth storey is left out, and the wind,
    the lift and a lamp have it to themselves."""
    r, t = random.Random(s * 17 + 6), 700.0
    W = lambda z: 17.5 * (1 - .30 * z / t)
    q = lambda z, d=0.0: rect(-W(z) - d, W(z) + d, -W(z) - d, W(z) + d)
    k.cap = t
    with k.heap("body"):
        skin(k, [(q(0), -.35 * t), (q(0), 0), (q(0), 84)], [UNDER, STONE], TRIM, TRIM)
    with laid(k):
        skin(k, [(q(84, -6.5), 83), (q(680, -6.5), 667)], MACHINE, TRIM, TRIM)
        porch(k, soft(0, 0, 70, 70, 8, k.by(2, 1, 1)), r, 80, WHITE)
        m = 10
        tall = (668 - 84) / m
        for i in range(m):
            z, h = 84 + tall * i + 8, tall - 8
            skin(k, [(q(z), z), (q(z), z + h)] if k.far else [(q(z), z), (q(z), z + h / 2), (q(z), z + h)], (STONE, STONE, PLATES)[i % 3] if i % 3 != 2 else WATER, ROOF, TRIM)
            if k.far:
                if i % 2 == 0:
                    less(k, -1, -2)
                continue
            # The storey left out: posts, a lit core.
            hem(k, q(z, .1), z + .2, k.by(.16, .3, .5), WHITE)
            skin(k, [(q(z, -6.2), z - 8), (q(z, -6.2), z)], TRIM, code=(STALL, HALL + i % 8), only=range(4))
            for x, y in q(z, -1.2) if k.near else ():
                k.box(x - .7, x + .7, y - .7, y + .7, z - 8.1, z + .1, CAST)
                less(k, 0, 1)
            if k.near:
                for a, b in sides((-W(z), W(z), -W(z), W(z))):
                    # A grid of white posts and sills, that throws its shade on the panes.
                    fins(k, a, b, z, z + h, W(z) / 3, .65, .55, CAST)
                for j in range(1, 7):
                    ledge_round(k, q(z), z + h * j / 7, .5, .5, CAST)
                ledge_round(k, q(z), z + h, .9, .8, CAST)
                if i % 3 == 1:
                    for x in (-8, 8):
                        tree(k, x, -W(z) + 3, z - 7.9, 5.5, r)
        cap_light(k, q(668, -1.5), 668, 16, FLOOD, CAST, 4)
        if not k.far:
            aerial(k, 3, 3, 684, 15, r, 3)


def tour7(k, p, s):
    """Boxes set down one on the other by a hand that shook, each of another glass, a terrace wherever one stands
    back; a lit seam where they touch."""
    r, t = random.Random(s * 17 + 7), 480.0
    rise(k, lambda z: rect(-37, 37, -37, 37), (0, 70), [PLATES], ROOF, t)
    boxes = [((0, 0), 34, 30, 72, WATER), ((5, -4), 29, 31, 62, PLATES), ((-5, 4), 28, 25, 74, SHELL), ((5, 3), 23, 25, 58, BANDS), ((-3, -3), 21, 19, 66, WATER), ((3, 1), 16.5, 17, 40, PLATES)]
    with laid(k):
        z = 70.0
        for i, ((x, y), w, d, h, wall) in enumerate(boxes):
            q = (x - w, x + w, y - d, y + d)
            o = rect(*q)
            skin(k, [(o, z), (o, z + h - 5)], wall, ROOF, TRIM)
            e = inset(q, 2.2)
            if i < 5:
                k.box(*e, z + h - 5.1, z + h + .1, TRIM)
                less(k, 0, 1)
                lit(k, (AMBER, WHITE)[i % 2])
            if k.far:
                z += h
                continue
            ledge_round(k, o, z + .4, .5, .6)
            ledge_round(k, o, z + h - 5, .5, .6)
            m = z + 4 * round(h * r.uniform(.35, .6) / 4)
            belt(k, o, o, m, m + 4, .3)
            if k.near:
                kerb(k, o, z + h - 5, 1.1, .25, WATER)
                for j, (a, b) in enumerate(sides(q)):
                    if wall == PLATES:
                        fins(k, a, b, z, z + h - 5, 4, .7, .2)
                    elif wall == BANDS:
                        for v in range(1, 6):
                            j or ledge_round(k, o, z + 8 * v, .9, .3)
                    elif j == (i + 1) % 4:
                        hall(k, tuple(Vector(a).lerp(Vector(b), .15)), tuple(Vector(a).lerp(Vector(b), .7)), m + 10, 12, i, .2)
                if i < 5:
                    (x1, y1), w1, d1 = boxes[i + 1][:3]
                    free = [(x + w - (x1 + w1), (x1 + w1 + 1, x + w - 1, y - d + 2, y + d - 2)), ((x1 - w1) - (x - w), (x - w + 1, x1 - w1 - 1, y - d + 2, y + d - 2)), (y + d - (y1 + d1), (x - w + 2, x + w - 2, y1 + d1 + 1, y + d - 1)), ((y1 - d1) - (y - d), (x - w + 2, x + w - 2, y - d + 1, y1 - d1 - 1))]
                    for f, g in free:
                        if f > 6:
                            bed(k, g, z + h - 4.9, r, .6, 5, (5, 8))
            z += h
        top = boxes[-1]
        q = (top[0][0] - 16.5, top[0][0] + 16.5, top[0][1] - 17, top[0][1] + 17)
        cap_light(k, rect(*inset(q, 1.5)), z - 5, 15, AMBER, step=3.5)
        if k.far:
            return
        porch(k, soft(0, 0, 100, 96, 10, k.by(2, 1, 1)), r, 74, AMBER)
        roof(k, inset(q, 2), z + 10.4, r, ("plant", "pad"), 16, False)
        name_on(k, (q[1], q[2]), (q[1], q[3]), z - 22, 9, FIRE, r)
        aerial(k, q[0] + 5, q[3] - 5, z + 10, 26, r, 4)


def tour8(k, p, s):
    """A curved front that is one picture from the street to the sky, borne by two round shafts of glass, the taller with
    a ball of lights at its head; the cabins of its lifts run outside."""
    r, t = random.Random(s * 17 + 8), 520.0
    m = k.by(12, 8, 4)

    def front(z, d=0.0):
        f = z / t
        a, w = .78 - .16 * f, 78.0
        c = lerp(-52, -60, f)
        out = [(w * math.sin(lerp(-a, a, i / m)) * 1.0, c + 26 + (w + d) * (1 - math.cos(lerp(-a, a, i / m))) * .9 - d) for i in range(m + 1)]
        return out + [(x * .97, y + lerp(15, 10, f) + 2 * d) for x, y in reversed(out)]
    rise(k, lambda z: soft(0, 0, lerp(120, 114, z / 72), lerp(104, 98, z / 72), 24, k.by(4, 3, 1)), (0, 72), [PLATES], ROOF, t)
    with laid(k):
        zs = (70, 240, 408) if not k.far else (70, 408)
        o = front(408)
        skin(k, [(front(z), z) for z in zs], [WATER], TRIM, TRIM)
        # The picture.
        skin(k, [(front(z, .6), z) for z in ((92, 240, 384) if not k.far else (92, 384))], TRIM, code=(SCREEN, NET), only=range(m), cell=3.0)
        for x, y, R, h in ((-19, 11, 17.5, 470), (17, 13, 15.5, 356)):
            n = k.by(22, 12, 6)
            skin(k, [(ring(x, y, R, n), 70), (ring(x, y, R * .86, n), h)], [WATER, WATER], ROOF, TRIM, True)
            if k.far:
                continue
            for z in range(120, int(h) - 10, k.by(56, 112, 999)):
                u = R * lerp(1, .86, (z - 70) / (h - 70))
                k.lathe([(u + .4, z), (u + .4, z + 5)], n, MACHINE, (x, y), top=TRIM)
                k.lathe([(u + 1.0, z - .4), (u + 1.0, z + .1)], n, TRIM, (x, y))
            cap_light(k, ring(x, y, R * .8, k.by(16, 8, 6)), h, 8, ICE, step=3.5)
            for a in (.5, 2.4):
                c, e = math.cos(a), math.sin(a)
                k.bar((x + (R + 1) * c, y + (R + 1) * e, 74), (x + (R * .86 + 1) * c, y + (R * .86 + 1) * e, h), .5, .5, TRIM)
                for j in range(k.by(4, 2, 0)):
                    z = r.uniform(90, h - 30)
                    k.box(x + (R + 1.6) * c - 1.4, x + (R + 1.6) * c + 1.4, y + (R + 1.6) * e - 1.4, y + (R + 1.6) * e + 1.4, z, z + 5, TRIM)
                    lit(k, WHITE)
        # Under the ball a cup.
        k.lathe([(4, 470), (4, 482), (9, 489), (9.4, 490)], k.by(14, 8, 4), TRIM, (-19, 11))
        ball(k, -19, 11, 500, 13, 1)
        aerial(k, -19, 11, 512, 8, r, 0)
        if k.far:
            return
        for z in (90, 386):
            ledge_round_(k, front(z), z, .9, 1.4)
        hem(k, front(408, .4), 408.6, k.by(.3, .45, .6), ICE)
        x0, x1 = front(408, .2)[m // 2 - 2], front(408, .2)[m // 2 + 2]
        name_on(k, x0, x1, 409.4, 9.6, PALE, r)
        for i in range(k.by(4, 2, 0)):
            z = 150 + 60 * i
            k.box(-6, 6, -20, 6, z, z + 4.5, WATER, ROOF)
            k.box(-6.3, 6.3, -20, 6, z - .6, z, TRIM)
        kerb(k, soft(0, 0, 114, 98, 24, k.by(4, 3, 1)), 72, 1.2, .3, WATER)
        for x, y in soft(0, 0, 102, 86, 24, 3) if k.near else ():
            bed(k, (x - 3, x + 3, y - 3, y + 3), 72, r, .7, 1, (7, 10))


def ledge_round_(k, o, z, out, h, mat=TRIM):
    slab_(k, grown_(o, out), z - h / 2, z + h / 2, mat)


def tour9(k, p, s):
    """Where most people live: nine houses in a cross on one deck, close as reeds, highest at the middle; bridges with
    gardens tie them half way up."""
    r, t = random.Random(s * 17 + 9), 360.0
    n = k.by(3, 2, 1)
    rise(k, lambda z: soft(0, 0, 150, 150, 14, n), (0, 76), [PLATES], ROOF, t)
    hs = {(0, 0): 338, (-1, 0): 296, (0, 1): 306, (1, 0): 262, (0, -1): 246, (1, 1): 214, (-1, -1): 226, (-1, 1): 196, (1, -1): 176}
    with laid(k):
        for (i, j), h in hs.items():
            x, y, w = 45 * i, 45 * j, 17.5
            if k.far:
                k.box(x - w * .86, x + w * .86, y - w * .86, y + w * .86, 75, h + 2, PIERS, ROOF)
                less(k, 0)
                continue
            # Two bars crossed, a stair in their midst.
            for q, e in (((x - w, x + w, y - w * .40, y + w * .40), 0), ((x - w * .40, x + w * .40, y - w, y + w), .4)):
                stand(k, *q, 76, h - e, PIERS, ROOF)
                if k.near:
                    kerb(k, rect(*q), h - e, 1.2, .35, CAST)
                    for a, b in sides(q):
                        if math.dist(a, b) < w:
                            with k.wall(a, b):
                                l = math.dist(a, b)
                                for u in (l * .27, l * .73):
                                    k.box(u - 1.7, u + 1.7, 82, h - 5, -SUNK, 1.0, BANDS, TRIM)
                                    less(k, 0)
            stand(k, x - w * .52, x + w * .52, y - w * .52, y + w * .52, 76, h + 4.5, STONE, ROOF)
            o = [(x + a * w, y + b * w) for a, b in ((-1.03, -.43), (-.43, -.43), (-.43, -1.03), (.43, -1.03), (.43, -.43), (1.03, -.43), (1.03, .43), (.43, .43), (.43, 1.03), (-.43, 1.03), (-.43, .43), (-1.03, .43))]
            for z in range(112, int(h) - 8, 36 if k.near else 144):
                slab_(k, o, z - .3, z + .7, TRIM)
            line(k, [(*q, h - .6) for q in [*o, o[0]]], k.by(.16, .3, .4), (WHITE, AMBER, ROSE)[(i + 2 * j) % 3])
            if k.near:
                for a, b in ((-.7, 0), (.7, 0), (0, -.72), (0, .72)):
                    if r.random() < .5:
                        cooler(k, x + a * w, y + b * w, h, 1.2)
                    else:
                        k.lathe([(1.8, h - .1), (1.8, h + 3), (0, h + 3.5)], 8, [HULL, TRIM], (x + a * w, y + b * w))
                        less(k, -1)
            aerial(k, x, y, h + 4.5, r.uniform(9, 16) if (i, j) == (0, 0) else r.uniform(4, 6), r, 2)
        if k.far:
            return
        for (i, j), (a, b), z in (((0, 0), (1, 0), 190), ((0, 0), (-1, 0), 200), ((0, 0), (0, 1), 176), ((0, 0), (0, -1), 160), ((0, 1), (-1, 1), 148), ((1, 0), (1, -1), 136)):
            x0, y0, x1, y1 = 45 * i, 45 * j, 45 * a, 45 * b
            q = (min(x0, x1) + 16, max(x0, x1) - 16, y0 - 5, y0 + 5) if j == b else (x0 - 5, x0 + 5, min(y0, y1) + 16, max(y0, y1) - 16)
            k.box(*q, z, z + 4.4, WATER, ROOF)
            k.box(q[0] - .3, q[1] + .3, q[2] - .3, q[3] + .3, z - .8, z + .02, TRIM)
            if k.near:
                bed(k, inset(q, 1.2), z + 4.4, r, .5, 3, (4, 6))
        q = (-74, 74, -74, 74)
        kerb(k, soft(0, 0, 150, 150, 14, n), 76, 1.2, .3, WATER)
        hem(k, grown(soft(0, 0, 150, 150, 14, n), .4), 75.4, k.by(.2, .3, .4), AMBER)
        for i, (x, y) in enumerate(((-22, -22), (22, 22), (-22, 22), (22, -22))):
            deck(k, (x - 7, x + 7, y - 6, y + 6), 76, r, ("court", "pool", "garden", "garden")[i])


def tour10(k, p, s):
    """Two slabs lean together and share one roof: between them a hall as high as the house, behind a wall of lozenges;
    balconies planted from end to end, lifts of light in the void."""
    r, t = random.Random(s * 17 + 10), 320.0
    L = 78.0
    half = lambda z: lerp(54, 8, ((z - 0) / 300) ** .92) if z > 0 else 54
    long = lambda z: L * (1 - .30 * max(z, 0) / 300)
    leg = lambda z, m: rect(-long(z), long(z), *sorted((m * (half(z) - 4), m * (half(z) + 12 - 5 * z / 300))))
    k.cap = t
    with k.heap("body"):
        for m in (-1, 1):
            zs = (0, 60, 130, 200, 262, 300) if not k.far else (0, 60, 180, 300)
            skin(k, [(leg(0, m), -.35 * t)] + [(leg(z, m), z) for z in zs], [UNDER, PLATES, BANDS, PIERS, BANDS, BANDS], TRIM, TRIM)
        k.box(-L, L, -50, 50, -20, 58, PLATES, ROOF)
        k.box(-long(290), long(290), -14, 14, 284, 300, WATER, ROOF)
    with laid(k):
        # The ends of the hall.
        for e in (-1, 1):
            zs = steps_of(58, 286, k.by(6, 4, 2))
            v = [(e * (long(z) - 5), y * (half(z) - 3.8), z) for z in zs for y in (-1, 1)]
            f = [(tuple(2 * i + j for j in ((0, 1, 3, 2) if e > 0 else (1, 0, 2, 3))), SHELL, 1, [(v[2 * i + j][1], v[2 * i + j][2]) for j in ((0, 1, 3, 2) if e > 0 else (1, 0, 2, 3))]) for i in range(len(zs) - 1)]
            with one(k):
                k.put(v, [(c, m, g, uv) for c, m, g, uv in f])
            k.heaps[k.into][-1].f = f
            for y in (-1, 1):
                pts = [(e * (long(z) + .4), y * (half(z) - 4), z) for z in zs]
                strip(k, pts, (e, 0, 0), 2, ROSE) if k.far else line(k, pts, k.by(.4, .6, .8), ROSE)
        if k.far:
            return
        for m in (-1, 1):
            for z in range(66, 284, k.by(8, 24, 999)):
                # Balconies, a hedge on one in three.
                y = m * (half(z) + 12 - 5 * z / 300)
                l = long(z)
                k.box(-l, l, *sorted((y - m * .3, y + m * 2.0)), z - .3, z + .15, CAST)
                if k.near:
                    k.box(-l, l, *sorted((y + m * 1.85, y + m * 2.0)), z + .15, z + 1.1, WATER)
                    x = -l + r.uniform(0, 10)
                    while x < l - 9:
                        w = r.uniform(5, 13)
                        k.box(x, x + w, *sorted((y + m * 1.0, y + m * 2.4)), z + .1, z + r.uniform(1.0, 1.7), TRIM)
                        leafy(k)
                        x += w + r.uniform(8, 26)
            for x in (-.62, -.2, .25, .66):
                pts = [(x * long(z), m * (half(z) + 14.2 - 5 * z / 300), z) for z in steps_of(60, 292, k.by(7, 3, 1))]
                rod(k, pts, .5, TRIM, 4)
        for x in (-30, 0, 30):
            tube(k, (x, 0, 60), (x, 0, 284), k.by(.6, .8, 1), WHITE)
        q = (-long(300) + 1, long(300) - 1, -13, 13)
        hem(k, rect(-long(300), long(300), -14.2, 14.2), 299.4, k.by(.2, .3, .5), ROSE)
        roof(k, q, 300, r, ("plant", "garden", "pool", "pad", "dishes", "plant"), 13)
        name_on(k, (-26, -14.2), (26, -14.2), 287, 9, PINK, r)
        porch(k, soft(0, 0, 186, 176, 20, k.by(4, 3, 1)), r, 57, ROSE)


# ---- As wide as four blocks ----

def large1(k, p, s):
    """Four towers at the corners of one hall, no two of a height, a street in the sky that joins them all; under it a
    roof of glass hung like a sail."""
    r, t = random.Random(s * 19 + 1), 620.0
    rise(k, lambda z: soft(0, 0, 252, 252, 30, k.by(3, 2, 1)), (0, 84), [PLATES], ROOF, t)
    C = [((-66, -66), 604, WATER), ((68, -64), 470, PLATES), ((66, 68), 540, WATER), ((-68, 66), 400, BANDS)]
    with laid(k):
        for i, ((x, y), h, wall) in enumerate(C):
            sx, sy = math.copysign(1, x), math.copysign(1, y)

            def at(z):
                f = (z - 84) / (h - 84)
                w = lerp(37, 24, f)
                # (Its inner corner cut away, more and more.)
                c = lerp(6, 24, f)
                cx, cy = x * lerp(1, .93, f), y * lerp(1, .93, f)
                o = [(-w, -w), (w - 4, -w), (w, -w + 4), (w, w - c), (w - c, w), (-w + 4, w), (-w, w - 4)]
                if k.far:
                    o = [(-w, -w), (w, -w), (w, w - c), (w - c, w), (-w, w)]
                o = [(cx - sx * a, cy - sy * b) for a, b in o]
                return o if sx * sy > 0 else o[::-1]
            zs = (84, 260, h) if not k.far else (84, h)
            skin(k, [(at(z), z) for z in zs], [wall, WATER], TRIM, TRIM)
            up = 26 if i % 2 == 0 else 14
            o = at(h)
            d = [q[0] * sx + q[1] * sy for q in o]
            head(k, o, h, lambda q: min(h + up * (q[0] * sx + q[1] * sy - min(d)) / (max(d) - min(d)) * .6 + .6, t - 1), WATER, None if k.far else HOUSE, k.by(.4, .6, 1))
            if k.far:
                strip(k, [(*at(z)[2], z) for z in zs], (sx, sy, 0), 3, HOUSE)
                continue
            for z in range(140, int(h) - 40, k.by(88, 176, 999)):
                belt(k, at(z), at(z + 8), z, z + 8, .5)
            for j in (3, 4) if sx * sy > 0 else (2, 3):
                line(k, [(*grown(at(z), .7)[j], z) for z in zs], k.by(.5, .7, 1), HOUSE)
            if k.near:
                for j in range(7):
                    rod(k, [(*grown(at(z), .2)[j], z) for z in zs], .5, TRIM, 4)
                for z in range(100, int(h) - 6, 16):
                    if (z - 140) % 88 > 8:
                        ledge_round(k, at(z), z, .5, .4) if wall != WATER or z < 260 else None
            name_on(k, *(lambda o: (o[0], o[1]) if sx * sy > 0 else (o[5], o[6]))(at(h - 18)), h - 17, 11, (BLUE, FIRE, PALE, GOLD)[i], r)
        # The street in the sky.
        for i in range(4):
            (x0, y0), (x1, y1), z = *(C[i][0], C[(i + 1) % 4][0]), 321.0 + .15 * (i % 2)
            k.bar((x0 * .95, y0 * .95, z + 7), (x1 * .95, y1 * .95, z + 7), 15 if not k.far else 16, 14, WATER, ROOF)
            if k.far:
                continue
            k.bar((x0 * .95, y0 * .95, z - .6), (x1 * .95, y1 * .95, z - .6), 17, 1.6, TRIM)
            a, b = Vector((x0, y0)) * .95, Vector((x1, y1)) * .95
            out = Vector(((b - a).y, -(b - a).x)).normalized() * 8.8
            tube(k, (*(a + out), z - .4), (*(b + out), z - .4), k.by(.3, .5, .8), WHITE)
            tube(k, (*(a - out), z - .4), (*(b - out), z - .4), k.by(.3, .5, .8), WHITE)
            if k.near:
                for j in range(6):
                    c = a.lerp(b, .3 + .08 * j)
                    tree(k, c.x, c.y, z + 14, r.uniform(6, 9), r)
        # The sail over the hall.
        m = k.by(10, 6, 2)
        top = lambda u, w: 96 + 22 * (abs(u) ** 2 + abs(w) ** 2) - 6 * u * w
        v = [(62 * a, 62 * b, top(a, b)) for a in steps_of(-1, 1, m) for b in steps_of(-1, 1, m)]
        f = [((i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1), SHELL, 1, [(124 * i / m, 124 * j / m), (124 * (i + 1) / m, 124 * j / m), (124 * (i + 1) / m, 124 * (j + 1) / m), (124 * i / m, 124 * (j + 1) / m)]) for i in range(m) for j in range(m)]
        with one(k):
            k.put(v, f)
        k.heaps[k.into][-1].f = f
        if k.far:
            return
        for w in (-1, 1):
            line(k, [(62.3 * w, 62 * b, top(w, b) + .3) for b in steps_of(-1, 1, 10)], k.by(.35, .5, .7), HOUSE)
            line(k, [(62 * b, 62.3 * w, top(b, w) + .3) for b in steps_of(-1, 1, 10)], k.by(.35, .5, .7), HOUSE)
        kerb(k, soft(0, 0, 252, 252, 30, k.by(3, 2, 1)), 84, 1.3, .4, WATER)
        hem(k, grown(soft(0, 0, 252, 252, 30, k.by(3, 2, 1)), .5), 83.2, k.by(.3, .45, .6), WHITE)
        for i in range(k.by(12, 4, 0)):
            a = i * TAU / k.by(12, 4, 1)
            u, w = math.cos(a), math.sin(a)
            e = 108 / max(abs(u), abs(w))
            if min(abs(u), abs(w)) * e < 34:
                bed(k, (u * e - 8, u * e + 8, w * e - 5, w * e + 5), 84, r, .8, 4, (8, 12))
        aerial(k, -80, -80, 606, 12, r, 0)


def large2(k, p, s):
    """A cliff of glass bent like a wave, with three doors in it the size of a quarter where the wind goes through; each
    holds a garden, its rim one line of light."""
    r, t = random.Random(s * 19 + 2), 460.0
    m = k.by(20, 12, 6)
    L = lambda z: 132 * (1 - .20 * z / 440)
    w_ = lambda z: lerp(27, 13, z / 440)
    mid = lambda u, z: (L(z) * u, 26 * math.sin(u * 2.4) * (1 - .3 * z / 440))

    def way(u, z, e):
        a, b = Vector(mid(u - .01, z)), Vector(mid(u + .01, z))
        n = Vector((-(b - a).y, (b - a).x)).normalized() * e * w_(z)
        return tuple(Vector(mid(u, z)) + n)
    top = lambda u: 440 - 70 * (u + 1) / 2 * 1.0 - 34 * math.cos(u * 2.2) * .5
    doors = [(-.66, -.36, 128, 222), (-.12, .22, 226, 318), (.40, .70, 118, 196)]
    # (u where the wall is cut: at the sides of the doors too.)
    us = sorted(set([round(x, 3) for x in steps_of(-1, 1, m)] + [x for d in doors for x in d[:2]])) if not k.far else [-1, -.66, -.36, -.12, .22, .40, .70, 1]
    rise(k, lambda z: soft(0, 0, 290, 150, 40, k.by(4, 3, 1)), (0, 80), [PLATES], ROOF, t)
    with laid(k):
        walls = (WATER, PLATES, WATER, BANDS)
        inside = lambda u, z: any(a < u < b and c < z < d for a, b, c, d in doors)
        with one(k):
            for i in range(len(us) - 1):
                a, b = us[i], us[i + 1]
                c = (a + b) / 2
                cuts = [78.0]
                for d in doors:
                    if d[0] < c < d[1]:
                        cuts += [d[2], d[3]]
                for q in range(0, len(cuts), 2):
                    lo = cuts[q]
                    hi = cuts[q + 1] if q + 1 < len(cuts) else None
                    hs = [lo] + ([] if k.far else [z for z in (200, 300) if lo < z < (hi or 340)])
                    v, f = [], []
                    for z in hs:
                        v += [(*way(a, z, -1), z), (*way(b, z, -1), z), (*way(b, z, 1), z), (*way(a, z, 1), z)]
                    ta, tb = (hi, hi) if hi else (top(a), top(b))
                    v += [(*way(a, ta, -1), ta), (*way(b, tb, -1), tb), (*way(b, tb, 1), tb), (*way(a, ta, 1), ta)]
                    n = len(v) // 4
                    for j in range(n - 1):
                        for e in range(4):
                            x = (4 * j + e, 4 * j + (e + 1) % 4, 4 * j + 4 + (e + 1) % 4, 4 * j + 4 + e)
                            # (Walls between two lengths show only at the doors and the ends.)
                            if e in (1, 3):
                                at = b if e == 1 else a
                                if not (at in (-1, 1) or any(at in d[:2] for d in doors)):
                                    continue
                            uv = [(132 * (a if (e, g) in ((0, 0), (0, 3), (2, 1), (2, 2)) else b), v[x[g]][2]) if e in (0, 2) else (v[x[g]][1], v[x[g]][2]) for g in range(4)]
                            f.append((x, walls[(i // 3) % 4] if e in (0, 2) else BANDS, 1, uv))
                    f += [((3, 2, 1, 0), TRIM, 0, None), (tuple(range(4 * n - 4, 4 * n)), ROOF if hi else TRIM, 0, None)]
                    raw(k, v, f)
        for e in (-1, 1):
            pts = [(*way(u, top(u), e * 1.02), top(u) + .4) for u in us]
            strip(k, pts, (0, e, 0), 2.4, ICE) if k.far else line(k, pts, k.by(.4, .6, 1), ICE)
        for i, (a, b, c, d) in enumerate(doors):
            for e in (-1, 1):
                pts = [(*way(u, z, e * 1.03), z) for u, z in ((a, c), (b, c), (b, d), (a, d), (a, c))]
                if k.far:
                    if e < 0:
                        strip(k, [pts[0], pts[1]], (0, -1, 0), 3, WHITE)
                        strip(k, [pts[2], pts[3]], (0, -1, 0), 3, WHITE)
                    continue
                u = steps_of(a, b, 4)
                line(k, [(*way(q, c, e * 1.03), c) for q in u] + [(*way(q, d, e * 1.03), d) for q in reversed(u)] + [(*way(a, c, e * 1.03), c)], k.by(.5, .8, 1), (WHITE, AMBER, WHITE)[i])
            if k.near:
                for j in range(7):
                    x, y = way(lerp(a, b, (j + .5) / 7), c, r.uniform(-.7, .7))
                    tree(k, x, y, c, r.uniform(9, 15), r)
        if k.far:
            return
        for z in k.by((108, 172, 208, 276, 330), (172, 276), ()):
            # Belts of plant, broken at the doors.
            for i in range(len(us) - 1):
                c = (us[i] + us[i + 1]) / 2
                if inside(c, z + 2) or inside(c, z + 6) or top(us[i + 1]) < z + 14 or top(us[i]) < z + 14:
                    continue
                for e in (-1, 1):
                    a, b = way(us[i], z, e), way(us[i + 1], z, e)
                    with k.wall(a, b) if e < 0 else k.wall(b, a):
                        panel(k, 0, math.dist(a, b), z, z + 6, .7, MACHINE, TRIM, .6)
        kerb(k, soft(0, 0, 290, 150, 40, k.by(4, 3, 1)), 80, 1.3, .4, WATER)
        hem(k, grown(soft(0, 0, 290, 150, 40, k.by(4, 3, 1)), .5), 79.2, k.by(.3, .45, .6), WHITE)
        for i in range(k.by(14, 6, 0)):
            x = lerp(-112, 112, (i // 2 + .5) / k.by(7, 3, 1))
            y = 56 if i % 2 else -56
            if abs(y - mid(x / 132, 80)[1]) > 38:
                bed(k, (x - 12, x + 12, y - 6, y + 6), 80, r, .8, 4, (8, 12)) if i % 4 else pool(k, (x - 13, x + 13, y - 7, y + 7), 80, r)
        a, b = way(.76, 300, -1.02), way(.96, 300, -1.02)
        name_on(k, a, b, 322, 12, BLUE, r)


def large3(k, p, s):
    """Three houses in an L: a tall one at the corner like a drawn blade, two that lean on it from either side, lower and
    lower; in the angle a hall under terraces of water and trees."""
    r, t = random.Random(s * 19 + 3), 820.0
    foot = [(-134, -134), (134, -134), (134, -20), (108, 20), (20, 108), (-20, 134), (-134, 134)]
    rise(k, lambda z: foot, (0, 80), [PLATES], ROOF, t)
    c = Vector((-74, -74))
    with laid(k):
        # The blade at the corner.
        def tall(z):
            f = (z - 78) / (700 - 78)
            a = lerp(54, 26, f)
            o = [(-a, -a), (a * .4, -a * 1.04), (a, -a * .30), (a * .52, a * .06), (a * .06, a * .52), (-a * .30, a), (-a * 1.04, a * .4)]
            return [tuple(c + Vector(q) * 1.0) for q in o]
        zs = steps_of(78, 700, k.by(5, 3, 1))
        skin(k, [(tall(z), z) for z in zs], [WATER, PLATES, WATER, WATER, WATER], TRIM, TRIM)
        o = tall(700)
        lo, hi = min(q[0] + q[1] for q in o), max(q[0] + q[1] for q in o)
        head(k, o, 700, lambda q: 804 - 92 * (q[0] + q[1] - lo) / (hi - lo), WATER, None if k.far else WHITE, k.by(.5, .7, 1))
        for j in (0, 3, 4) if not k.far else (0, 3):
            pts = [(*(grown_(tall(z), .8)[j]), z) for z in zs]
            strip(k, pts, (-1, -1, 0) if j == 0 else (1, .4, 0), 3, WHITE) if k.far else line(k, pts, k.by(.6, .8, 1), WHITE)
        # The two that lean on it: steps of glass, a garden on each.
        for side in (0, 1):
            for i, (l, h, w) in enumerate(((60, 470, 30), (100, 330, 32), (134, 208, 34))):
                h -= 42 * side
                q = (-90, l, -128, -128 + 2 * w) if side == 0 else (-128, -128 + 2 * w, -90, l)
                z0 = 78 + .1 * i
                q = tuple(v + (.3 * i if v < 0 else -.3 * i) for v in q) if i else q
                k.box(*q, z0, h, (PLATES, WATER, BANDS)[(i + side) % 3], ROOF)
                less(k, 0)
                if k.far:
                    continue
                o = rect(*q)
                for z in range(130 + 22 * i + 9 * side, h - 20, k.by(68, 136, 999)):
                    belt(k, o, o, z, z + 6, .5)
                hem(k, grown(o, .5), h - .3, k.by(.3, .5, .7), (WHITE, ICE)[side])
                if k.near:
                    g = (l - 36, l - 2, q[2] + 3, q[3] - 3) if side == 0 else (q[0] + 3, q[1] - 3, l - 36, l - 2)
                    roof(k, g, h, r, (("garden", "pool"), ("pool", "garden"), ("garden", "garden"))[i], 24, False)
                    a, b = sides(q)[1 if side == 0 else 2]
                    hall(k, tuple(Vector(a).lerp(Vector(b), .08)), tuple(Vector(a).lerp(Vector(b), .92)), h - 14, 12, i, .3)
                    for a, b in (sides(q)[0], sides(q)[2]) if side == 0 else (sides(q)[1], sides(q)[3]):
                        u0 = .72 if (b[0] - a[0]) + (b[1] - a[1]) > 0 else 0
                        fins(k, tuple(Vector(a).lerp(Vector(b), u0)), tuple(Vector(a).lerp(Vector(b), u0 + .28)), 80, h, 8, 1.2, .5)
        # The hall in the angle.
        for i, (a, z) in enumerate(((112, 100), (88, 118), (62, 134))):
            q = (-66 + .4 * i, -66 + a, -66 + .4 * i, -66 + a)
            k.box(*q, 79, z, (WATER, BANDS, WATER)[i], ROOF)
            less(k, 0)
            if k.far:
                continue
            hem(k, grown(rect(*q), .4), z - .4, k.by(.25, .4, .6), AMBER)
            if k.near:
                w = 20
                bed(k, (q[1] - w + 4, q[1] - 3, -20, q[3] - 26), z, r, .8, 4, (8, 12))
                bed(k, (-20, q[1] - 26, q[3] - w + 4, q[3] - 3), z, r, .8, 4, (8, 12))
                pool(k, (q[1] - 22, q[1] - 5, q[3] - 22, q[3] - 5), z, r)
        if k.far:
            return
        for z in range(173, 690, k.by(104, 208, 999)):
            slab_(k, grown_(tall(z), .8), z, z + 7, MACHINE)
            slab_(k, grown_(tall(z), 1.4), z - .6, z + .1, TRIM)
            slab_(k, grown_(tall(z), 1.4), z + 6.9, z + 7.6, TRIM)
        # (A garden behind glass, three storeys high, on the side of the angle.)
        for z in (226, 434, 600) if k.near else ():
            a, b = tall(z)[3], tall(z)[4]
            a, b = Vector(a), Vector(b)
            n = Vector((1, 1)).normalized() * 1.0
            hall(k, tuple(a.lerp(b, .08) + n), tuple(a.lerp(b, .92) + n), z, 14, 5, .3)
        name_on(k, tall(676)[1], tall(676)[2], 678, 15, BLUE, r)
        aerial(k, -92, -92, 780, 38, r, 0)


def large4(k, p, s):
    """The highest: eight houses of glass stacked one on the other, six-sided, each a little less than the one below and
    turned a little; six columns that never stop; a ring of light and a town square behind glass at every joint."""
    r, t = random.Random(s * 19 + 4), 1000.0
    m = 6
    H = [80 + 860 * (1 - (1 - i / 8) ** 1.18) for i in range(9)]
    R = lambda z: lerp(74, 21, ((z - 80) / 860) ** .82) if z > 80 else 74

    def at(z, d=0.0, turn=None):
        i = max(j for j in range(9) if H[j] <= z + 1e-6) if turn is None else turn
        return ring(0, 0, R(z) + d, m, .16 * i)
    rise(k, lambda z: ring(0, 0, lerp(116, 110, z / 80), k.by(18, 12, 6), .1), (0, 80), [PLATES], ROOF, t)
    with laid(k):
        for i in range(8):
            a, b = H[i], H[i + 1]
            o, u = at(a, 0, i), ring(0, 0, R(b) + 1.5, m, .16 * i)
            skin(k, [(o, a), (u, b - 14 if not k.far else b)], (WATER, PLATES)[i % 2] if i % 4 != 3 else SHELL, ROOF, TRIM)
            if k.far:
                less(k, -1, -2)
                if i % 2:
                    hem(k, grown(u, 1), b, 1.8, HOUSE)
                continue
            # The joint: a square two storeys high behind glass, two sills, a ring of light.
            w = ring(0, 0, R(b) - 1, m, .16 * i)
            skin(k, [(w, b - 14.1), (w, b + .1)], TRIM, code=(STALL, HALL + i), only=range(m))
            ledge_round(k, u, b - 14, 1.6, 1.0)
            ledge_round(k, u, b - .3, 1.6, 1.0)
            hem(k, grown(u, 1.9), b - 13.9, k.by(.4, .6, 1), HOUSE)
            hem(k, grown(u, 1.9), b - .2, k.by(.4, .6, 1), HOUSE)
            for f in (.36, .70) if k.near else (.5,):
                z = lerp(a, b - 14, f)
                g = [tuple(Vector(x).lerp(Vector(y), f)) for x, y in zip(o, u)]
                belt(k, g, grown(g, -.3), z, z + 7, .5)
            if k.near:
                for q in range(m):
                    # The columns lean from joint to joint; a thin line up the middle of each side.
                    rod(k, [(*(Vector(o[q]) * 1.012), a - 14), (*(Vector(u[q]) * 1.012), b)], lerp(1.9, 1.0, i / 8), HULL, 4)
                    x, y = (Vector(o[q]) + Vector(o[(q + 1) % m])) / 2, (Vector(u[q]) + Vector(u[(q + 1) % m])) / 2
                    if i % 2 == 0:
                        rod(k, [(*(x * 1.006), a), (*(y * 1.006), b - 14)], .4, TRIM, 3)
                for j in range(6):
                    q = Vector(w[j]).lerp(Vector(w[(j + 1) % 6]), .5) * 1.0
                    tree(k, q.x * 1.02, q.y * 1.02, b - .2, 7, r) if i < 6 and j % 2 else None
        o = ring(0, 0, R(940) * .8, m, 1.28)
        cap_light(k, o, 940, 22, FLOOD, HULL, 5)
        k.loft([(ring(0, 0, 8, 6), 962), (ring(0, 0, 1.0, 6), 988)], TRIM, TRIM)
        aerial(k, 0, 0, 986, 13, r, 0)
        if k.far:
            return
        kerb(k, ring(0, 0, 110, k.by(18, 12, 6), .1), 80, 1.3, .4, WATER)
        hem(k, grown(ring(0, 0, 110, k.by(18, 12, 6), .1), .5), 79.2, k.by(.3, .45, .6), WHITE)
        for i in range(k.by(12, 6, 0)):
            a = TAU * i / k.by(12, 6, 1)
            x, y = 93 * math.cos(a), 93 * math.sin(a)
            bed(k, (x - 9, x + 9, y - 6, y + 6), 80, r, .8, 4, (8, 13)) if i % 3 else pool(k, (x - 9, x + 9, y - 6, y + 6), 80, r)
        name_on(k, *(lambda g: (g[4], g[5]))(at(H[7] + 40, 0, 7)), H[7] + 34, 13, PALE, r)
