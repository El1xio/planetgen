"""More towers of béton: eight, and four as wide as several blocks. Each is one figure, read from the sky as well as
from the street: a triangle, a star, a sawn drum, a screw, a ladder, a wheel, a cleft hill, a forecourt, a clover, walls
within walls, a spine, a prow. All sit down heavily and thin out as they rise. The words are those of the other recipes
of béton, and these."""
import math
import random
from kit import BANDS, DECK, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, STONE, TAU, grown, lerp, rect, ring, soft, square, turned
from recettes_beton import laid, radial, roofs, tie
from recettes_beton_gradins import kept, less
from recettes_beton_tours import blade, foot, lattice, on, pipes, quarters, rooms, scaled, scaled_to, skirt, spur, tier


# ---- Words ----

def bulk(k, rings, mat=BANDS, top=ROOF):
    """A plain mass for the middle and far views: never dropped, no bottom."""
    with laid(k), kept(k):
        k.loft(rings, mat, top)
        less(k, -2)


def glow(k, a, b, w=1.4):
    """The one line of light of a tower, at all three levels; thicker from afar, or it is lost."""
    with laid(k), kept(k):
        k.bar(a, b, w * k.by(1, 1.3, 1.8), w * k.by(1, 1.3, 1.8), LAMP)


def huts(k, spots, z, h, turn):
    """Square heads of stairs on a roof, in two steps. (No round mouth to the sky.)"""
    if k.far:
        return
    with laid(k):
        for x, y, r in spots:
            with k.at(x, y, 0, turn):
                k.box(-r, r, -r, r, z - .3, z + .7 * h, STONE, ROOF)
                if k.near:
                    k.box(-.6 * r, .6 * r, -.6 * r, .6 * r, z + .6 * h, z + h, MACHINE, ROOF)


def ribbed(k, a, b, z0, z1, sides, every=12.0):
    """Over the blind sides of a length of tower: uprights alone, close together."""
    for n in sides:
        lattice(k, on(a, scaled_to(a, b, (z1 - z0 - 5) / (z1 - z0)), z0, z1 - 5, n), max(2, round(math.dist(a[n], a[(n + 1) % len(a)]) / every)), 20, 2.0, 1.9, 0, 1, 2, floors=False)


def plots(k, *a):
    """The four quarters, without the lamps that would hang under the crust, where all is drawn out for kilometres."""
    quarters(k, *a)
    if k.near:
        k.laid = [x for x in k.laid if x.lo[2] >= 0 or all(m != LAMP for _, m, *_ in x.f)]


# ---- Towers ----

def tour11(k, p, s):
    """The tripod: three great ribbed piers at the corners of a triangle lean together from the crust to the head; between
    them hang the flats, in five goes, each drawn in; one pier ends after the other."""
    foot(k, 940, s, 84.5, 75, 58, near=62, count=5)
    ends = (892, 806, 704)
    P = lambda z: lerp(63.0, 9.5, ((z - 57) / 835) ** 0.86)      # how far out the piers stand
    way = [PI / 2 + i * TAU / 3 for i in range(3)]

    def flats(inr, rho):
        # A triangle, its corners cut where the piers are.
        o, h = [], (2 * inr - rho) * math.sqrt(3)
        for t in way:
            c, d = math.cos(t), math.sin(t)
            o += [(rho * c + h * d, rho * d - h * c), (rho * c - h * d, rho * d + h * c)]
        return o
    goes = (57, 262, 440, 594, 724, 830)
    for i, (z0, z1) in enumerate(zip(goes, goes[1:])):
        a, b = flats(0.5 * P(z0) + 5.5 + 0.8 * (4 - i), P(z0) + 1), flats(0.5 * P(z1) + 4.6 + 1.5 * (4 - i), P(z1) + 1)
        if k.far:
            bulk(k, [(a, z0 - 1), (b, z1)])
        else:
            tier(k, a, z0, b, z1, (13, 12, 10.5, 9, 8)[i], (16, 15.5, 15, 14, 13)[i], (3.4, 3.2, 2.8, 2.4, 2.0)[i], 3, s + 7 * i, bare=(0, 2, 4), cap=4.5)
            if k.near and i < 4:
                # On the ledge of each side, huts in a row.
                for j in range(3):
                    with k.at(turn=way[j] + TAU / 6 + PI / 2):
                        r = 0.5 * P(z1) + 4.6 + 1.5 * (4 - i)
                        huts(k, [(x * (12 - 2 * i), -r + 3.0, 1.9) for x in (-1, 0, 1)], z1 + .4, 7, -PI / 2)
    for i, (t, h) in enumerate(zip(way, ends)):
        zs = [57 + (h - 57) * j / k.by(8, 5, 2) for j in range(k.by(8, 5, 2) + 1)]

        def pier(z, more=0.0):
            u = (z - 57) / 835
            w, d = lerp(27, 9, u) + more, lerp(29, 10, u) + more
            o = soft(0, 0, d, w, 0.24 * w, 1) if not k.far else rect(-d / 2, d / 2, -w / 2, w / 2)
            return [(x + P(z) * math.cos(t), y + P(z) * math.sin(t)) for x, y in turned(o, t)]
        if k.far:
            bulk(k, [(pier(z), z) for z in zs], PIERS)
        else:
            with k.heap("add"):
                k.loft([(pier(z), z) for z in zs], PIERS, ROOF, STONE)
            with laid(k):
                # Belts where the flats draw in; a head in two steps.
                for z in goes[1:]:
                    if z < h - 20:
                        k.prism(pier(z, 2.4), z - 4, z + 2.4, STONE, STONE, STONE)
                q = pier(h)
                c = (sum(x for x, _ in q) / len(q), sum(y for _, y in q) / len(q))
                k.prism(scaled(q, .7, c), h - 1, h + 6, STONE, ROOF, STONE)
                k.prism(scaled(q, .4, c), h + 5, h + 12, MACHINE, ROOF, STONE)
            if k.near:
                # Its outer face: windows of the stairs, one above the other.
                with laid(k):
                    for j in range(int((h - 90) / 34)):
                        z = 84 + 34 * j
                        with k.at(turn=t):
                            r = P(z) + lerp(29, 10, (z - 57) / 835) / 2
                            k.box(r - 2.4, r + .9, -2.0, 2.0, z, z + 9, STONE, STONE)
                            k.box(r - 1, r + 1.1, -.9, .9, z + 1.4, z + 7.6, BANDS, STONE)
    # In one angle between a pier and the flats, a line of light up the first two goes.
    t = way[0]
    for g in (1,):
        def spot(z):
            w, r = lerp(27, 9, (z - 57) / 835) / 2 + .5, P(z) + 1.6
            return (r * math.cos(t) - g * w * math.sin(t), r * math.sin(t) + g * w * math.cos(t), z)
        glow(k, spot(66), spot(430), 1.2)
    if k.near:
        for i, q in enumerate(((-73, -30, 40, 73), (30, 73, 40, 73), (-40, 40, -73, -56), (-73, -52, 0, 36), (52, 73, 0, 36))):
            roofs(k, q, 58, 13, s + 60 + i, 8)
    c = way[0]
    k.mast(P(892) * math.cos(c), P(892) * math.sin(c), 890, 0.9, 49.5, 5)


def tour12(k, p, s):
    """The star: two squares laid across each other make eight points; the one draws in where the other goes on, by turns,
    seven times, so the points of the star come and go up to a small eight-sided head."""
    foot(k, 640, s, 104.5, 93, 58, near=84, count=6)
    D = math.sqrt(2)
    # Of each square: half width at foot and head, heights.
    A = ((65, 60, 57, 206), (50.5, 47, 206, 392), (37, 34.2, 392, 528))
    B = ((65, 58, 57, 300), (46, 42.5, 300, 470), (30.5, 27, 470, 578))
    size = lambda G, z: next((lerp(a, b, (z - u) / (v - u)) for a, b, u, v in G if z <= v + .01), 0.0)
    for w, (G, O) in enumerate(((A, B), (B, A))):
        with k.at(turn=w * PI / 4):
            for i, (q0, q1, z0, z1) in enumerate(G):
                a, b = square(0, 0, 2 * q0), square(0, 0, 2 * q1)
                if k.far:
                    bulk(k, [(a, z0 - 1), (b, z1)])
                    continue
                with k.heap("add"):
                    k.loft([(a, z0 - .6 - .2 * w), (a, z0), (b, z1 - .5 * w)], BANDS, ROOF, STONE)
                with laid(k):
                    k.prism(grown(b, 1.0), z1 - 4.5 - .5 * w, z1 + .4 - .5 * w, STONE, ROOF, STONE)
                # Only the points stand out of the other square: they alone are worked.
                cuts = sorted({z0, z1 - 4.5} | {v for *_, v in O if z0 + 20 < v < z1 - 20})
                for j, (u, v) in enumerate(zip(cuts, cuts[1:])):
                    for n in range(4):
                        with k.at(turn=n * PI / 2):
                            u += 2.4 * (n == 0 and j > 0)      # (No two floors in one place.)
                            e0, e1 = size(G, u + .1), size(G, v)
                            h0, h1 = D * size(O, u + .1) - e0, D * size(O, v) - e1
                            if min(e0 - h0, e1 - h1) < 3.5:
                                continue
                            if max(h0, h1) < 4:
                                walls = [(-e0, e0, -e1, e1)]
                            else:
                                walls = [(-e0, -h0, -e1, -h1), (h0, e0, h1, e1)]
                            for g, (x0, x1, x2, x3) in enumerate(walls):
                                q = ((x0, -e0, u), (x1, -e0, u), (x3, -e1, v), (x2, -e1, v))
                                blind = (n + i + w + g) % 4 == 0 and x1 - x0 > 14
                                if blind:
                                    with laid(k), kept(k):
                                        o = 1.1
                                        k.put([(x, y + e, z) for e in (.8, -o) for x, y, z in q], [((4, 5, 6, 7), PIERS, 0, None)] + [((m, (m + 1) % 4, 4 + (m + 1) % 4, 4 + m), STONE, 0, None) for m in range(4)])
                                    rooms(k, [(x, y - o, z) for x, y, z in q], 4, s + 31 * n + 7 * i + g, (9, 8), 2.4)
                                else:
                                    lattice(k, q, max(1, round((x1 - x0) / 13)), 19, (3.6, 3.0, 2.4)[i], 1.8, 2, s + 31 * n + 7 * i + 3 * j + g + 50 * w, 2 if x1 - x0 > 12 else 0)
    # In four of the eight creases a line of light, on the first roofs' side only.
    for n in range(4):
        with k.at(turn=n * PI / 2):
            f = lambda z: (D * size(B, z) - size(A, z) + .7, -size(A, z) - .7, z)
            if n % 2 == 0 or not k.far:
                glow(k, f(64), f(198), .9)
    if k.near:
        for n in range(4):
            with k.at(turn=n * PI / 2):
                roofs(k, (30, 88, -89, -71), 58, 21, s + 60 + n, 8)
                roofs(k, (-88, -30, -89, -71), 58, 21, s + 70 + n, 8)
                # Where a square has drawn in, its four corners are free: a hut.
                for i, (q, m, z, t) in enumerate(((60, 50.5, 206, 0), (58, 46, 300, PI / 4), (47, 37, 392, 0), (42.5, 30.5, 470, PI / 4))):
                    with k.at(turn=t):
                        e = q - 5.5
                        huts(k, [(e, -e, 3.0)], z + .4 * (t == 0), 8, -PI / 4)
    # The head: eight sides, two steps.
    for a, b, z0, z1 in ((17, 14.5, 577, 604), (10, 8.5, 604, 618)):
        o, u = (ring(0, 0, r, 8, PI / 8) for r in (a, b))
        if k.far:
            bulk(k, [(square(0, 0, 1.8 * a), z0 - 1), (square(0, 0, 1.8 * b), z1)], PIERS)
        else:
            tier(k, o, z0, u, z1, 7, 9, 1.8, 0, s + 90, blind=(0, 2, 4, 6), cap=2.5, middle=0)
    k.mast(0, 0, 617, .9, 22, 5)


def tour13(k, p, s):
    """The sawn drum: one great round tower sawn in two from head to foot, the halves slid past each other; round outside
    and in steps, flat and blind within; the cut is lit to the bottom, bridges cross it, one half ends far sooner."""
    foot(k, 700, s, 89.5, 79, 58, near=70, count=5)
    n = k.by(9, 6, 4)
    south = ((61, 57, 57, 236), (49, 46, 236, 400), (37.5, 35, 400, 542), (25.5, 23, 542, 648))
    north = ((61, 57, 57, 184), (48, 45, 184, 330), (35, 32, 330, 452))
    for side, (G, c, turn) in enumerate(((south, (-13, -8.5), 0), (north, (13, 8.5), PI))):
        with k.at(*c, 0, turn):
            half = lambda r: [(r * math.cos(PI + PI * i / n), r * math.sin(PI + PI * i / n)) for i in range(n + 1)]
            for i, (r0, r1, z0, z1) in enumerate(G):
                a, b = half(r0), half(r1)
                if k.far:
                    bulk(k, [(a, z0 - 1), (b, z1)])
                    continue
                drum = (i + side) % 2 == 1
                if drum:
                    # In hammered ribs, galleries round it.
                    with k.heap("add"):
                        k.loft([(a, z0 - .6), (a, z0), (b, z1)], PIERS, ROOF, STONE)
                    with laid(k):
                        k.prism(grown(b, 1.2), z1 - 4.5, z1 + .4, STONE, ROOF, STONE)
                        m = k.by(7, 3, 0)
                        for j in range(m):
                            z = lerp(z0 + 8, z1 - 18, j / (m - 1))
                            r = lerp(r0, r1, (z - z0) / (z1 - z0))
                            k.hoop([(r - 2.4, z), (r + 2.8, z), (r + 2.8, z + 2.2), (r - 2.4, z + 2.2)], n, [STONE, STONE, DECK, STONE], a=(PI + .02, TAU - .02))
                            if k.near:
                                k.hoop([(r - 2.4, z + 2), (r + .5, z + 2), (r + .5, z + 7), (r - 2.4, z + 7)], n, [STONE, BANDS, STONE, STONE], a=(PI + .1, TAU - .1))
                else:
                    tier(k, a, z0, b, z1, 13, 15, 3.0 - .3 * i, 1, s + 9 * i + 40 * side, bare=(n,), cap=4.5, middle=1 + (i == 0))
                # The sawn face: bare ribs, one edge of each go in boards, rooms thrown out into the cut.
                q = on(a, b, z0, z1, n)
                with laid(k), kept(k):
                    k.put([(x, y + e, z) for e in (-.6, .7) for x, y, z in q], [((4, 5, 6, 7), PIERS, 0, None)] + [((m, (m + 1) % 4, 4 + (m + 1) % 4, 4 + m), STONE, 0, None) for m in range(4)])
                rooms(k, [(x, y + .7, z) for x, y, z in q], 5, s + 13 * i + side, (10, 7), 1.6)
                if k.near and i < len(G) - 1:
                    r = (r1 + G[i + 1][0]) / 2
                    for j in range(5):
                        t = PI + PI * (j + .5) / 5
                        huts(k, [(r * math.cos(t), r * math.sin(t), 2.4)], z1 + .4, 8, t)
            # Three fins on the round side, that let go one after the other.
            for j, t in enumerate((PI * 1.2, PI * 1.5, PI * 1.8)):
                z1, r1 = G[(1, 0, 1)[j]][3], G[(1, 0, 1)[j]][1]
                o = [(20, 57), (72, 57), (70, 90)] + ([(63, G[0][3] - 6)] if j != 1 else []) + [(r1 + 5, z1 - 12), (r1 + 5, z1 + 5), (r1 - 7, z1 + 5)]
                if not k.far:
                    with laid(k):
                        radial(k, o, t, 3.4)
    # In the cut: the light, and the bridges.
    glow(k, (0, 0, 60), (0, 0, 420), 1.5)
    for i, (z, x) in enumerate(((104, -24), (150, 20), (212, -12), (276, 16), (338, -4))):
        tie(k, (x, -9.5), (x, 9.5), z, 9, 10 if i % 2 else 7)
    if k.near:
        for i, q in enumerate(((-77, -44, 36, 77), (44, 77, -77, -36), (-77, -60, 6, 32), (60, 77, -32, -6))):
            roofs(k, q, 58, 13, s + 60 + i, 8)
    # The head of the higher half: steps, a mast.
    with k.at(-13, -8.5):
        for a, h0, h1 in ((13, 647, 660), (8, 659, 668)):
            o = rect(-a, a, -a * 1.1, -1)
            if k.far:
                bulk(k, [(o, h0), (o, h1)], PIERS)
            else:
                k.prism(o, h0, h1, PLATES, ROOF)
        k.mast(0, -6, 667, .9, 32, 5)


def tour14(k, p, s):
    """The screw: a square shaft that thins and turns half a round from its foot to its head, floor after floor; four great
    ribs run up its edges like a thread, along one of them a line of light; two of the ribs outlive the rest."""
    foot(k, 980, s, 64.5, 56, 58, near=50, count=3, least=11)
    top, whole = 896, PI * 1.02
    q = lambda z: lerp(37.5, 6.4, (max(z - 57, 0) / (top - 57)) ** .84)
    turn = lambda z: whole * (max(z - 57, 0) / (top - 57)) ** 1.05
    m = k.by(40, 16, 6)
    zs = [lerp(57, top, i / m) for i in range(m + 1)]
    o = lambda z, more=0.0: turned(square(0, 0, 2 * (q(z) + more)), turn(z))
    edge = lambda z, more=0.0, n=0: ((q(z) + more) * math.sqrt(2) * math.cos(turn(z) + PI / 4 + n * PI / 2), (q(z) + more) * math.sqrt(2) * math.sin(turn(z) + PI / 4 + n * PI / 2), z)
    if k.far:
        bulk(k, [(o(z), z) for z in zs])
    else:
        with k.heap("add"):
            k.loft([(o(z), z) for z in zs], BANDS, ROOF, STONE)
    # The ribs.
    if not k.far:
        with laid(k), kept(k):
            for n in range(4):
                h = (944, 896, 918, 896)[n]
                r = m if k.near else m // 2 * 2
                w = [lerp(56.5, h, i / r) for i in range(r + 1)]
                for z0, z1 in zip(w, w[1:]):
                    t = lerp(6.4, 2.6, (z0 - 57) / (h - 57))
                    k.bar(edge(min(z0, 950), -.8, n), edge(z1, -.8, n), t, t, STONE)
    # The thread of light: along the first of them, over the roofs of the town to two thirds.
    w = [lerp(84, 640, i / k.by(24, 12, 4)) for i in range(k.by(24, 12, 4) + 1)]
    for z0, z1 in zip(w, w[1:]):
        t = .5 * lerp(6.4, 2.6, (z0 - 57) / 880) + .5
        f = lambda z: (edge(z, .55)[0] - t * 1.05 * math.sin(turn(z) + PI / 4), edge(z, .55)[1] + t * 1.05 * math.cos(turn(z) + PI / 4), z)
        glow(k, f(z0), f(z1), .8)
    if not k.far:
        # Floors go out, every third deeper; uprights between them, a cell or two thrown out.
        r = random.Random(s + 3)
        z, i = 66.0, 0
        every = k.by(13.2, 39.6, 1)
        with laid(k):
            while z < top - 10:
                deep = i % 3 == 0 or k.by(0, 1, 0)
                k.prism(o(z, 1.9 if deep else 1.0), z, z + (2.2 if deep else 1.2), STONE, DECK, STONE)
                if k.near and z + every < top - 6:
                    c = 4 if q(z) > 26 else 3 if q(z) > 15 else 2
                    for n in range(4):
                        for j in range(1, c):
                            a, b = (tuple(lerp(u, v, j / c) for u, v in zip(edge(h, 0.35, n), edge(h, 0.35, n + 1))) for h in (z, z + every))
                            k.bar(a, b, 1.5, 1.7, STONE)
                        if (i + n) % 4 == 0 and q(z) > 9:
                            j = i // 4 % c
                            a, b = (tuple(lerp(u, v, (j + e) / c) for u, v in zip(edge(z + 1.6, 0, n + 1), edge(z + 1.6, 0, n))) for e in (.12, .88))
                            with k.wall(b, a):
                                l = math.dist(a, b)
                                k.box(0, l, z + 1.6, z + every * .82, -1, 3.4, STONE, ROOF)
                                k.box(.7, l - .7, z + 2.6, z + every * .82 - 1, 2, 3.55, BANDS, STONE)
                z += every
                i += 1
        # Its root: four buttresses in line with the ribs.
        for n in range(4):
            blade(k, [(40, 57), (72, 57), (64, 84), (52, 150), (46, 150)], 5.0, turn(90) + PI / 4 + n * PI / 2)
    with laid(k):
        k.prism(o(top, .8), top - 2, top + 2.5, STONE, ROOF, STONE)
    k.mast(0, 0, top - 1, 1.3, 980 - top + .5, 5)


def tour15(k, p, s):
    """The ladder: two tall legs lean toward each other, and from one to the other go streets of rooms like rungs, five of
    them, nearer and nearer as they climb, the sky in every gap; one leg ends a little over the last rung, the other goes on."""
    foot(k, 420, s, 69.5, 59.5, 56, near=60, count=4)
    ends = (356, 398)
    # Of a leg: how far out its outer side is, its inner side, how deep it is, at a height.
    u = lambda z: ((z - 55) / 343) ** .92 if z > 55 else 0.0
    outer, inner, deep = lambda z: lerp(58, 17, u(z)), lambda z: lerp(33, 4, u(z)), lambda z: lerp(24, 9.5, u(z))
    rungs = ((108, 130), (170, 189), (223, 239), (268, 282), (306, 319))
    for g, h in zip((-1, 1), ends):
        leg = lambda z: rect(*sorted((g * outer(z), g * inner(z))), -deep(z), deep(z))
        zs = [54.4] + [(a + b) / 2 for a, b in rungs] + [h]
        if k.far:
            bulk(k, [(leg(55), 54), (leg(196), 196), (leg(h), h)])
        else:
            for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
                # (Its outer side in ribs, the flats look before and behind; what faces the other leg is bare.)
                tier(k, leg(z0), z0, leg(z1), z1, 9.5, 12, 2.6, 2, s + 7 * i + (g > 0), blind=(1, 3), cap=1.6, middle=1 if i % 2 else 2)
            with laid(k):
                k.prism(grown(leg(h), 1.0), h - 4, h + .5, STONE, ROOF, STONE)
                # Kerbs up its four edges, so that the leg reads as one stroke.
                for y in (-1, 1):
                    for f in (outer, inner):
                        m = k.by(4, 2, 1)
                        for j in range(m):
                            a, b = lerp(56, h, j / m), lerp(56, h, (j + 1) / m)
                            w = lerp(4.4, 2.6, j / m)
                            k.bar((g * f(a), y * (deep(a) + .6), a), (g * f(b), y * (deep(b) + .6), b), w, w, STONE)
                e = rect(*sorted((g * (inner(h) + 3), g * (outer(h) - 4))), -deep(h) * .6, deep(h) * .6)
                k.prism(e, h, h + 8, PLATES, ROOF, STONE)
            # Two buttresses against its outer side.
            for y in (-.55, .55):
                blade(k, [(40, 56), (66, 56), (64, 70), (outer(196) + 4, 190), (outer(250) + 2, 250), (outer(250) - 4, 250)], 3.4, 0 if g > 0 else PI, (0, y * 24))
    for i, (z0, z1) in enumerate(rungs):
        e, d = inner(z0) + 3, deep(z1) * .78
        a, b = rect(-e, e, -d, d), rect(-inner(z1) - 3, inner(z1) + 3, -d + .6, d - .6)
        if k.far:
            bulk(k, [(a, z0), (b, z1)])
            continue
        tier(k, a, z0, b, z1, 9, (z1 - z0) / 2, 2.6, 3, s + 50 + i, bare=(1, 3), cap=2.4, middle=0)
        with laid(k):
            k.prism(grown(a, .9), z0 - 2, z0 + 1, STONE, STONE, STONE)
            for y in (-d * .55, d * .55) if k.near else ():
                # Brackets under it, out of both legs.
                for g in (-1, 1):
                    k.bar((g * (inner(z0 - 11) + .6), y, z0 - 11), (g * (inner(z0) - 7.5), y, z0 - 1.6), 1.8, 1.8, STONE)
        if k.near:
            w = inner(z1) - 4
            if w > 5:
                roofs(k, (-w, w, -d + 2, d - 2), z1 + .4, 8, s + 60 + i, 4)
    # Under the lowest rung, one line of light, over the street that goes through.
    z, w = rungs[0][0] - 2.6, 8.0
    glow(k, (-w * 2.6, 0, z), (w * 2.6, 0, z), 1.2)
    glow(k, (0, -d - 1.2, 311), (0, -d - 1.2, 317), 1.0)
    if k.near:
        for i, q in enumerate(((-60, 60, 32, 60), (-60, 60, -60, -32), (-26, 26, -26, 26))):
            roofs(k, q, 56, 14, s + 70 + i, 7)
    k.mast((inner(398) + outer(398)) / 2, 0, 396, .9, 23.5, 5)


def tour16(k, p, s):
    """The wheel: twelve tall fins stand like spokes about a round core, broad at the crust, swept in as they climb;
    between them trays of flats, smaller and smaller; at the top, behind the fins, a small room of light."""
    foot(k, 480, s, 74.5, 67, 56, near=64, count=4)
    top = 436
    sweep = lambda z: 13 + 50 * max(0.0, 1 - (z - 56) / (top - 40)) ** 1.75      # how far out a fin goes
    m = k.by(12, 12, 6)
    core = [(56, 118), (118, 186), (186, 262), (262, 340), (340, 408)]
    for i, (z0, z1) in enumerate(core):
        r0, r1 = sweep(z1) - 1.5 + 4 * (i < 3), sweep(z1) - 3 + 2 * (i < 3)
        n = k.by(24, 12, 6)
        if k.far:
            if i in (0, 2, 4):
                bulk(k, [(ring(0, 0, r1 + 1, n), z0 - 1), (ring(0, 0, r1, n), core[min(i + 1, 4)][1] if i < 4 else z1)])
            continue
        with k.heap("add"):
            k.lathe([(0, z0 - 1), (r0, z0 - 1), (r1, z1), (0, z1 + .01)], n, [STONE, BANDS, ROOF], flags=(0, 1, 0))
        with laid(k):
            # Floors: every other one goes out as a tray.
            c = k.by(max(3, round((z1 - z0) / 10)), 2, 0)
            for j in range(c):
                z = lerp(z0, z1, (j + 1) / c)
                r = lerp(r0, r1, (j + 1) / c)
                e = 2.6 if j % 2 or j == c - 1 else 1.3
                k.hoop([(r - 1.6, z - 1.4), (r + e, z - 1.4), (r + e, z + .5), (r - 1.6, z + .5)], n, [STONE, STONE, DECK, STONE])
    for i in range(m):
        t = TAU * (i + .5) / m
        h = top - (0 if i % 2 == 0 else 26) - 5 * (i % 3 == 0)
        c = k.by(9, 5, 2)
        zs = [lerp(74, h, (j / c) ** 1.1) for j in range(c + 1)]
        o = [(9, 55), (sweep(56) + .8, 55), (sweep(56) + .8, 74)] + [(sweep(z) + 2.8, z) for z in zs[1:]] + [(9, h)]
        with laid(k), kept(k):
            radial(k, o, t, k.by(3.4, 3.6, 6.0))
        if k.near:
            with laid(k):
                # Its edge, thicker; and along its foot a few rooms on the flank.
                for z0, z1 in zip(zs[1:], zs[2:]):
                    a, b = ((sweep(z) + 2.4) for z in (z0, z1))
                    k.bar((a * math.cos(t), a * math.sin(t), z0), (b * math.cos(t), b * math.sin(t), z1), 5.0, 3.0, STONE)
                with k.at(turn=t):
                    for j in range(3):
                        z = 72 + 31 * j + 9 * (i % 3)
                        r = sweep(z + 9) - 3
                        k.box(r - 9, r, -3.4, 3.4, z, z + 8, STONE, ROOF)
                        for g in (-1, 1):
                            k.box(r - 8.2, r - .8, *sorted((g * 3.3, g * 3.55)), z + 1.2, z + 6.6, BANDS, STONE)
    # The room of light, and what covers it: a step, a mast.
    with laid(k), kept(k):
        if k.far:
            k.box(-6, 6, -6, 6, 407, 419, LAMP, ROOF)
    with laid(k), kept(k):
        if not k.far:
            k.lathe([(0, 407), (6.4, 407), (6.0, 419), (0, 419.01)], k.by(12, 8, 6), [LAMP, LAMP, ROOF], flags=(0, 1, 0))
            k.lathe([(0, 418.9), (7.6, 418.9), (6.4, 424), (0, 424.01)], k.by(12, 8, 6), [STONE, STONE, ROOF], flags=(0,))
    with k.heap("add"):
        k.lathe([(0, 400), (3.6, 400), (3.0, 446), (0, 446.01)], k.by(8, 6, 4), [STONE, PIERS, ROOF], flags=(0,))
    k.mast(0, 0, 444, 1.0, 35.5, 5)
    if k.near:
        for i, (x, y) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
            roofs(k, (x * 55 - 9, x * 55 + 9, y * 55 - 9, y * 55 + 9), 56, 9, s + i, 6)


def tour17(k, p, s):
    """The cleft hill: a square hill of flats sawn from corner to corner by a lit street; each half is a stair of three-
    cornered terraces on the city's side and a sheer cliff on the street's, and one half stands far higher than the other."""
    foot(k, 300, s, 109.5, 99, 44, near=98, count=6)
    Q, D = 93.0, 11.0       # half the hill; half the street, along x
    # Of each half: how many steps, how high the first and the last are.
    for side, (steps, tall, reach) in enumerate(((11, 258, 66), (7, 166, 60))):
        with k.at(turn=side * PI):
            # (This one lies toward +x, -y; its cliff is the line x - y = D.)
            tri = lambda t: [(-Q + t + D, -Q + t), (Q - t, -Q + t), (Q - t, Q - t - D)]
            cut = [reach * (i / (steps - 1)) ** 1.0 + (1.8 if i % 3 == 0 and i else 0.0) for i in range(steps)]
            hs = [lerp(44, tall, (i / steps) ** .94) for i in range(steps + 1)]
            if k.far:
                pairs = ((0, 2), (3, 5), (6, 8), (9, 10)) if side == 0 else ((0, 2), (3, 4), (5, 6))
                for a, b in pairs:
                    bulk(k, [(tri(cut[a]), hs[a] - 1), (tri(cut[b]), hs[b + 1])])
                continue
            for i, t in enumerate(cut):
                a, b, z0, z1 = tri(t), tri(t + .5), hs[i], hs[i + 1]
                with k.heap("add"):
                    k.loft([(a, z0 - .6), (a, z0), (b, z1)], BANDS, ROOF, STONE, sides={2: PIERS})
                with laid(k):
                    l = 2 * (Q - t) - D
                    # The parapet of each terrace: two bars, on the city's side.
                    k.box(-Q + t + D + 3, Q - t + 1.4, -Q + t - 1.7, -Q + t + 1.0, z1 - 2.6, z1 + 1.4, STONE, DECK)
                    k.box(Q - t - 1.0, Q - t + 1.7, -Q + t + .5, Q - t - D - 3, z1 - 2.6, z1 + 1.4, STONE, DECK)
                    if k.near:
                        for n in (0, 1):
                            q = on(a, b, z0, z1 - 2.6, n)
                            lattice(k, q, max(2, round(l / 12.5)), 30, 2.4, 1.7, 1, s + 9 * i + n + 50 * side, 0, 3.6)
                            with k.wall(a[n], a[n + 1]):
                                k.box(3, l - 3, (z0 + z1) / 2 - .5, (z0 + z1) / 2 + .5, -.4, 1.5, STONE)
            z = hs[-1]
            # Up the cliff: ribs, a stair tower where the hill is highest, rooms thrown out over the street.
            e = lambda x: (x + D / 2, x - D / 2)
            with laid(k):
                for i in range(k.by(13, 11, 0)):
                    n = k.by(13, 11, 1)
                    x = lerp(-Q + 9, Q - 9, i / (n - 1))
                    h = max([hs[j + 1] for j, t in enumerate(cut) if -Q + t + 2 < x < Q - t - 2] or [hs[1]])
                    with k.at(*e(x), 0, PI / 4):
                        k.box(-1.1, 1.1, -1.5, 1.7, 44, h + 1.6, STONE)
                for i in range(k.by(9, 0, 0)):
                    x, z0 = lerp(-Q + 26, Q - 26, ((i * 4) % 9) / 8), 60 + (tall - 110) * i / 9
                    if any(-Q + t + 8 < x < Q - t - 8 and h > z0 + 10 for t, h in zip(cut, hs[1:])):
                        with k.at(*e(x), 0, PI / 4):
                            k.box(-4.6, 4.6, -1, 3.8, z0, z0 + 8, STONE, ROOF)
                            k.box(-3.9, 3.9, 3.6, 3.95, z0 + 1, z0 + 7, BANDS, STONE)
                # Belts along it, a storey deep: from afar it would be one bare sheet.
                for i in range(2, steps, 2):
                    a, b = e(-Q + cut[i] + 6), e(Q - cut[i] - 6)
                    k.bar((*a, hs[i]), (*b, hs[i]), 2.2, 3.0, STONE)
            if k.near:
                # One broad stair up each of the two hillsides.
                for n in (0, 1):
                    for i in range(1, steps):
                        t, z0 = cut[i], hs[i]
                        w = 5.0
                        for j in range(3):
                            f = (j + 1) / 4
                            y = -Q + t - (cut[i] - cut[i - 1]) * (1 - f)
                            with laid(k):
                                if n == 0:
                                    k.box(26 - w + .2 * j, 26 + w - .2 * j, y, -Q + t + .5 + .2 * j, hs[i] - .3 - .2 * j, hs[i] + (hs[i + 1] - hs[i]) * f * .9, STONE, DECK)
                                else:
                                    k.box(Q - t - .5 - .2 * j, -y, -26 - w + .2 * j, -26 + w - .2 * j, hs[i] - .3 - .2 * j, hs[i] + (hs[i + 1] - hs[i]) * f * .9, STONE, DECK)
                for i, t in enumerate(cut[:-1]):
                    if i % 3 == 2:
                        # On the wider terraces, huts.
                        huts(k, [(x, -Q + t + 4.4, 2.1) for x in (-30, -4, 52)], hs[i + 1], 6, -PI / 2)
            if side == 0:
                a = tri(cut[-1])
                pipes(k, a[1][0] - 13, a[1][1] + 13, 12, 12, 200, 279, PI / 4, .9)
                k.mast(a[1][0] - 13 + 3, a[1][1] + 13 + 3, 270, .8, 29, 5)
            elif k.near:
                a = tri(cut[-1])
                roofs(k, (a[1][0] - 22, a[1][0] - 3, a[1][1] + 3, a[1][1] + 14), z, 7, s + 90, 6)
    # The street: its light along the middle, bridges over it, none at one height.
    c = Q - 16
    glow(k, (-c, -c, 45.2), (c, c, 45.2), 1.5)
    for i, (x, z) in enumerate(((-38, 74), (24, 96), (-8, 126), (12, 152))):
        tie(k, (x - D / 2 - 1, x + D / 2 + 1), (x + D / 2 + 1, x - D / 2 - 1), z, 7, 7)
    if k.far:
        with laid(k), kept(k):
            c = Q - 66 - 13
            k.box(c - 5, c + 5, -c - 5, -c + 5, 257, 279, PIERS, ROOF)


def tour18(k, p, s):
    """The forecourt: a hill of flats at right angles on three sides of a broad square that lies open to the town; the two
    arms step down toward it, one far sooner than the other, and a straight stair climbs from the square to the crest behind."""
    foot(k, 360, s, 119.5, 110, 46, near=100, count=7)
    m, z0, z1 = k.by(12, 6, 4), 46.0, 316.0
    h = lambda i: lerp(z0, z1, (i / m) ** .95)
    deep = lambda f: lerp(30, 68, f)                    # where the range at the back begins, toward the square
    wide = lambda f: lerp(101, 50, f ** 1.7)            # how far it goes to either side
    prev = None
    for i in range(m):
        f = min(1.0, max(0.0, ((i + .5) / m * 12 - .5) / 11))
        u, v, y1 = h(i), h(i + 1), lerp(98, 92, f)
        w, d = wide(f), deep(f)
        # (Outline, its sides that are seen: -y, +x, +y, -x.)
        parts = [((-w, w, d, y1), (0, 1, 3))]
        for g, fast in ((-1, 1.75), (1, 1.2)):
            front, inner = lerp(-92, 60, min(1.0, f * fast)), lerp(38, 56, f)
            if front < d - 7 and inner < w - 14:
                a = (*sorted((g * inner, g * w)), front, d + .5)
                parts.append((a, (0, 1, 3)))
        for j, (q, seen) in enumerate(parts):
            up = v - .25 * j
            with laid(k), kept(k):
                k.box(*q, u - .8, up, BANDS, ROOF)
                less(k, 0)
            if k.far:
                continue
            o = rect(*q)
            for n in seen:
                a, b = o[n], o[(n + 1) % 4]
                l = math.dist(a, b)
                court = n == 0 or j and (n == 1) == (q[0] < 0)
                with laid(k), k.wall(a, b):
                    k.box(.2, l - .2, up - 2.8, up + 1.5, -1.0, 1.7 if court else 1.1, STONE, DECK)
                    if k.near:
                        k.box(.3, l - .3, (u + v) / 2 - .5, (u + v) / 2 + .5, -.6, 1.4 if court else .9, STONE)
                if k.near:
                    lattice(k, ((*a, u), (*b, u), (*b, up - 2.8), (*a, up - 2.8)), max(2, round(l / 13)), 40, 2.3, 1.7, 1 if court else 0, s + 9 * i + 3 * j + n, 0, 3.6)
        if prev is not None and not k.far:
            # The stair, in broad steps from one terrace to the next.
            c = k.by(4, 2, 0)
            with laid(k):
                for j in range(c):
                    k.box(-7 + .15 * j, 7 - .15 * j, lerp(prev, d, (j + .4) / c) if d - prev > 2 else d - 3 + .6 * j, d + .4 + .2 * j, u - .3 - .2 * j, lerp(u, v, (j + 1) / (c + 1)), STONE, DECK)
        prev = d
    # The back falls sheer: ribs, and between them leaning blades, higher toward the middle.
    for j in range(k.by(13, 7, 0)):
        x = lerp(-94, 94, j / (k.by(13, 7, 2) - 1))
        top = max([h(i + 1) for i in range(m) if wide(min(1.0, i / (m - 1))) > abs(x) + 1] or [h(1)])
        blade(k, [(88, 45), (114, 45), (111, 64), (99.6, top - 14), (99.6, top + 3), (90, top + 3)], 4.2 if j % 2 == 0 else 2.8, PI / 2, (x, 0))
    if k.near:
        # The square: three broad steps down to it from the town, low blocks to sit on.
        with laid(k):
            for i in range(3):
                k.box(-36 + 2.5 * i, 36 - 2.5 * i, -90 + 8 * i, 26 - .3 * i, 45.6 - .15 * i, 46.7 + .8 * i, STONE, DECK)
            for i in range(4):
                for g in (-1, 1):
                    k.box(*sorted((g * 14, g * 22)), -60 + 20 * i, -54 + 20 * i, 48, 50.4 + .6 * (i % 2), STONE, DECK)
    # One line of light on each side of the square, straight to the foot of the stair.
    for g in (-1, 1):
        glow(k, (g * 10.5, -72, 49.4), (g * 10.5, 26, 49.4), 1.1)
    if k.far:
        bulk(k, [(rect(-14, 2, 76, 90), 300), (rect(-13, 1, 77, 89), 340)], PIERS)
    else:
        pipes(k, -7, 83, 13, 12, 40, 338, 0, .92)
        pipes(k, 9, 83, 11, 11, 40, 329, 0, .92)
    k.mast(-10, 83, 322, .9, 37, 5)


# ---- As wide as three or four blocks ----

def large5(k, p, s):
    """The clover: four round towers of flats, one on each quarter, none as high as another; drum on drum they draw in and
    lean on a slim shaft over the crossing, galleries round them, bridges from the shaft to each like spokes."""
    plots(k, 700, s, 66.5, 62.5, 56, 56, 53, 4)
    drums = (((54, 49, 236), (42, 38.5, 412), (31, 28, 552), (20, 17.5, 640)), ((54, 49, 178), (41, 38, 296), (29, 26.5, 384)),
             ((54, 49, 206), (42, 38.5, 356), (30.5, 28, 484)), ((54, 49, 142), (40, 37, 232)))
    n = k.by(18, 10, 6)
    hammered = ("1", "02", "02", "0")      # of each tower, the drums in ribs
    mid = lambda i: (65, 60, 55, 51)[i]     # how far from the crossing, along x and y
    for q, goes in enumerate(drums):
        with k.at(turn=q * PI / 2):
            z = 56.0
            for i, (r0, r1, h) in enumerate(goes):
                c = (mid(i), mid(i))
                if k.far:
                    bulk(k, [(ring(*c, r0, n), z - 1), (ring(*c, r1, n), h)], PIERS if str(i) in hammered[q] else BANDS)
                    z = h
                    continue
                drum = str(i) in hammered[q]
                with k.heap("add"):
                    k.lathe([(0, z - .8), (r0, z - .8), (r1, h), (0, h + .01)], n, [STONE, PIERS if drum else BANDS, ROOF], c, flags=(0, 1, 0))
                with laid(k):
                    k.hoop([(r1 - 1.5, h - 5), (r1 + 1.4, h - 5), (r1 + 1.4, h + 1.6), (r1 - 1.5, h + 1.6)], n, [STONE, STONE, DECK, STONE], c)
                    if not k.near:
                        z = h
                        continue
                    if drum:
                        # Galleries, a few; rooms thrown out along a slant.
                        m = max(2, round((h - z) / 32))
                        for j in range(m):
                            y = lerp(z + 14, h - 24, j / (m - 1))
                            r = lerp(r0, r1, (y - z) / (h - z))
                            k.hoop([(r - 1.6, y), (r + 3.2, y), (r + 3.2, y + 2), (r - 1.6, y + 2)], n, [STONE, STONE, DECK, STONE], c)
                            k.hoop([(r - 1.6, y + 1.9), (r + .5, y + 1.9), (r + .5, y + 8), (r - 1.6, y + 8)], n, [STONE, BANDS, STONE, STONE], c)
                    else:
                        m = max(2, round((h - z) / 17))
                        for j in range(1, m):
                            y = lerp(z, h - 5, j / m)
                            r = lerp(r0, r1, (y - z) / (h - z))
                            k.hoop([(r - 1, y - .7), (r + 2.1, y - .7), (r + 2.1, y + .7), (r - 1, y + .7)], n, STONE, c)
                        with k.at(*c):
                            for j in range(n):
                                t = TAU * (j + .0) / n
                                radial(k, [(r0 - 2, z - .3), (r0 + 2.8, z - .3), (r1 + 2.8, h - 4), (r1 - 2, h - 4)], t, 1.7 if j % 2 else 2.6)
                if i < len(goes) - 1:
                    # On the ledge, huts.
                    e = (r1 + goes[i + 1][0]) / 2
                    d = mid(i) - mid(i + 1)
                    huts(k, [(c[0] + e * math.cos(t), c[1] + e * math.sin(t), 2.3) for t in (TAU * j / 4 + .3 for j in range(4)) if math.cos(t - PI / 4) > -.7], h + .1, 7, PI / 4)
                z = h
            c = (mid(len(goes) - 1),) * 2
            r = goes[-1][1]
            for f, a, b in ((.62, -1, 9), (.3, 8, 15)):
                if not k.far:
                    with laid(k):
                        k.lathe([(0, z + a), (r * f, z + a), (r * f, z + b), (0, z + b + .01)], k.by(12, 8, 5), [STONE, PIERS, ROOF], c, flags=(0, 1, 0))
            if k.near and q:
                huts(k, [(c[0] + .8 * r * math.cos(t), c[1] + .8 * r * math.sin(t), 2.2) for t in (.4, 1.6, 2.8, 4.0, 5.2)], z + .1, 7, PI / 4)
            # Its outer corner: a blade, two on each side of it.
            g = mid(0) * math.sqrt(2)
            with k.at(mid(0), mid(0)):
                for t in (0, PI / 4, PI / 2):
                    if not k.far:
                        with laid(k):
                            h = goes[0][2]
                            radial(k, [(44, 55.4), (63.5 if t == PI / 4 else 59.5, 55.4), (60, 90), (53.5, h - 14), (53.5, h + 6), (44, h + 6)], t, 3.6)
            # The spoke: a bridge from the shaft; two of them high up.
            hs = (120, 210, 330) if len(goes) > 2 else (120, 196)
            for i, y in enumerate(hs[: k.by(3, 2, 0)]):
                e = (28, 30, 34)[i] + 6
                tie(k, (5, 5), (e, e), y + 14 * (q % 2), 7, 8)
    # The shaft over the crossing, its light from the street to where the lowest tower ends.
    if k.far:
        bulk(k, [(square(0, 0, 17), 54), (square(0, 0, 12), 452)], PIERS)
    else:
        pipes(k, 0, 0, 16, 16, -100, 452, PI / 4, .8)
    glow(k, (0, -9.6, 60), (0, -8.8, 260), 1.3)
    k.far or glow(k, (0, 9.6, 60), (0, 8.8, 260), 1.3)
    c = mid(3)
    k.mast(c, c, 636, 1.1, 63, 5)


def large6(k, p, s):
    """Walls within walls: a square keep, round it a ring of flats, round that another, each lower than the one within; deep
    lit streets between them; every ring climbs by steps to one corner, never the same, and has a gate on each side."""
    plots(k, 380, s, 80.5, 78.5, 71, 52, 71, 5)
    z = 52.0
    outer, inner = (106, 146, 124, 172), (244, 186, 214, 160)
    for w, (R, d, tops, gate, over) in enumerate(((148, 34, outer, 13, 84), (92, 24, inner, 10, 96))):
        for n in range(4):
            with k.at(turn=n * PI / 2):
                # This corner (toward +x, +y) and the two arms that come from it, each in two heights.
                h = tops[n]
                r = R - d
                parts = ((rect(r, R, r, R), h, 0), (rect(gate, r + .5, r + 1, R - 2), h - 9, 1), (rect(r + 1, R - 2, gate, r + .5), h - 17, 2))
                for o, top, i in parts:
                    f = 1 - .035 * (top - z) / 100
                    c = ((o[0][0] + o[1][0]) / 2, (o[0][1] + o[2][1]) / 2)
                    b = [(c[0] + (x - c[0]) * (1 - .10 * (i == 0)), c[1] + (y - c[1]) * (1 - .10 * (i == 0))) for x, y in o]
                    if i == 1:
                        b = [(x, y + (1.6 if y < c[1] else -1.6)) for x, y in o]
                    if i == 2:
                        b = [(x + (1.6 if x < c[0] else -1.6), y) for x, y in o]
                    if k.far:
                        if i == 0:
                            bulk(k, [(o, z - 1), (b, top)])
                        elif i == 1:
                            # (From corner to corner: from afar the gates are not seen.)
                            with laid(k), kept(k):
                                k.box(-r, r, r + 1, R - 2, z - 1, (top + tops[(n + 1) % 4] - 17) / 2, BANDS, ROOF)
                                less(k, 0)
                        continue
                    bare = {0: (), 1: (1,), 2: (2,)}[i]
                    l = max(o[1][0] - o[0][0], o[2][1] - o[0][1])
                    tier(k, o, z - .35 - .15 * i, b, top, 17, 20, 3.2, 2, s + 20 * w + 5 * n + i, blind=((1,) if n % 2 else (2,)) if i == 0 else (), bare=bare, cap=4 - .4 * i, middle=2 if i == 0 else 0)
                    if k.near:
                        p_ = (b[0][0] + 3, b[1][0] - 3, b[0][1] + 3, b[2][1] - 3)
                        roofs(k, p_, top + .4, 26 if w == 0 else 18, s + 40 + 20 * w + 5 * n + i, 6)
                # Over the gate: a street of rooms.
                y0, y1 = r + 4, R - 5
                h2 = min(h - 9, tops[(n + 1) % 4] - 17) - 8
                o, b = rect(-gate - 1, gate + 1, y0, y1), rect(-gate - 1, gate + 1, y0 + .6, y1 - .6)
                if k.near:
                    tier(k, o, over, b, h2, 9, 11, 2.4, 1, s + 90 + n, bare=(1, 3), cap=2.4, middle=0)
                    with laid(k):
                        k.box(-gate - .6, gate + .6, y0 - 1, y1 + 1, over - 1.6, over + 1, STONE)
                else:
                    with laid(k), kept(k):
                        if not k.far:
                            k.box(*sorted((o[0][0], o[1][0])), y0, y1, over, h2, BANDS, ROOF)
                if not k.far and w == 0:
                    # The corner of the outer wall stands against the town: two blades on each of its sides.
                    for x in (r + 5, R - 6):
                        blade(k, [(R - 5, 51.6), (R + 9, 51.6), (R + 6, 74), (R - 1.4, h - 14), (R - 1.4, h + 3), (R - 5, h + 3)], 3.4, PI / 2, (x, 0))
                        blade(k, [(R - 5, 51.6), (R + 9, 51.6), (R + 6, 74), (R - 1.4, h - 14), (R - 1.4, h + 3), (R - 5, h + 3)], 3.4, 0, (0, x))
    # The two streets between the walls: a line of light on their floor.
    for w, e in enumerate((103, 60)):
        for n in range(4):
            if k.far and (w or n % 2):
                continue
            with k.at(turn=n * PI / 2):
                with laid(k), kept(k):
                    f = k.by(.8, 1.0, 1.6)
                    if k.far:
                        k.box(-e, e, -e - f, -e + f, z - .5, z + .8, LAMP)
                        less(k, 0)
                    else:
                        for x in ((-e, -14), (14, e)):
                            k.box(*x, -e - f, -e + f, z - .3, z + .7, LAMP)
        # Bridges over them, one on each side, none at one height.
        for n in range(4):
            with k.at(turn=n * PI / 2):
                a, b = ((92, 114.5), (45, 69))[w]
                x = (34, -40, 52, -28)[n] * (1 - .35 * w)
                tie(k, (x, a - 3), (x, b + 3), (82, 96, 74, 104)[n] + 26 * w, 8, 9)
    # The keep.
    goes = ((48, 43, 232), (36, 32.5, 292), (25, 22, 334), (13, 11.5, 356))
    a = z
    for i, (q0, q1, h) in enumerate(goes):
        o, b = square(0, 0, 2 * q0), square(0, 0, 2 * q1)
        if k.far:
            if i != 3:
                bulk(k, [(o, a - 1), (b, h)])
        else:
            tier(k, o, a - .4, b, h, (14, 12, 11, 8)[i], (17, 15, 14, 11)[i], (3.6, 3.0, 2.6, 1.8)[i], 3, s + 70 + i, blind=((1,), (2,), (), ())[i], cap=4)
            if k.near and i < 3:
                m = goes[i + 1][0]
                skirt(k, (-q1, q1, -q1, q1), (-m, m, -m, m), h + .4, 10, s + 80 + i, 5)
            for n in range(4) if i == 0 else ():
                # A blade in the middle of each side, up to the second roof.
                blade(k, [(40, a - .3), (56, a - .3), (54, 80), (46, h - 10), (46, h + 6), (35.6, h + 6), (35.6, 270), (31, 270)], 5.0, n * PI / 2)
        a = h
    k.mast(0, 0, 354, 1.0, 25.5, 5)


def large7(k, p, s):
    """The spine: one long wall of flats over the street climbs in steps from both ends to a crest off its middle; on both
    its sides houses lean on it like ribs, the longest near the crest, each a stair that comes down to the town."""
    plots(k, 900, s, 71.5, 68, 61.5, 56, 58, 4)
    # The wall, go on go: its two ends, half its width, its top.
    goes = ((-128, 124, 25, 176), (-98, 104, 22.5, 312), (-70, 84, 20, 446), (-45, 65, 17.5, 574), (-23, 47, 15, 690), (-4, 30, 12.5, 790))
    z = 56.0
    for i, (x0, x1, d, h) in enumerate(goes):
        g = 2.0
        a, b = rect(x0, x1, -d, d), rect(x0 + 2 * g, x1 - 2 * g, 1.2 - d, d - 1.2)
        if k.far:
            bulk(k, [(a, z - 1), (b, h)])
        else:
            tier(k, a, z - .5, b, h, 14, (17, 17, 16, 15, 15, 14)[i], (3.8, 3.4, 3.2, 3.0, 2.6, 2.4)[i], 4, s + 7 * i, blind=(1, 3) if i % 2 == 0 else (0, 2), cap=5, middle=3 if i < 4 else 2)
            ribbed(k, a, b, z, h, (0, 2) if i % 2 else ())
            if i < 5:
                u, v = goes[i + 1][0], goes[i + 1][1]
                if k.near:
                    for q in ((x0 + 5, u - 3, -d + 3, d - 3), (v + 3, x1 - 5, -d + 3, d - 3)):
                        roofs(k, q, h + .4, 11, s + 40 + i, 6)
                # On each end a pair of blades, like jambs.
                for e, t in ((x1, 0), (-x0, PI)):
                    for y in (-d * .62, d * .62):
                        blade(k, [(e - 6, z - .3), (e + 3.4, z - .3), (e - .4, h - 18), (e - .4, h + 7), (e - 8, h + 7)], 3.0, t, (0, y))
        z = h
    # The ribs: on one side, then on the other; none as long or as high as the next.
    ribs = ((-104, 40, 124, 4), (-66, 62, 214, 5), (-28, 80, 316, 6), (32, 88, 372, 7), (69, 68, 252, 5), (104, 44, 140, 4))
    for side in range(2):
        with k.at(turn=side * PI):
            for i, (x, reach, h, n) in enumerate(ribs):
                x = -x if side else x
                h, reach = h - 26 * side * (1 if i % 2 else -1) * .8, reach - 6 * side
                w = 11.5 if i in (2, 3) else 10
                if k.far:
                    bulk(k, [(rect(x - w, x + w, -24 - reach, -20), 55), (rect(x - w + 1, x + w - 1, -24 - reach * .40, -20), h * .94)])
                    continue
                spur(k, x - w, x + w, -24 - reach, -18 + .3 * (i % 2), 56, h, k.by(n, 6, 1), s + 60 + 9 * side + i, 2.0, i % 2 == 0)
                # Along its ridge a wall that is one blade with it, from the crest to the crust.
    # The slot of light: up the wall between the two highest ribs, on both sides.
    for g in (-1, 1):
        glow(k, (2 * g, g * 26.2, 62), (2 * g, g * 25.0, 170), 1.3)
        k.far or glow(k, (2 * g, g * 23.6, 184), (2 * g, g * 22.4, 300), 1.3)
    if k.near:
        for i, (x, y) in enumerate(((-86, -60), (-47, -84), (51, -84), (87, -66), (-86, 60), (-51, 80), (47, 84), (87, 60))):
            roofs(k, (x - 7, x + 7, y - 16, y + 16), 56, 12, s + 90 + i, 7)
    # The crest: two steps, a blade on either side that outlives them, a mast.
    c = 13
    for a, b, z0, z1 in ((10, 8.6, 789, 836), (6.4, 5.6, 836, 858)):
        o, u = rect(c - a * 1.2, c + a * 1.2, -a, a), rect(c - b * 1.2, c + b * 1.2, -b, b)
        if k.far:
            bulk(k, [(o, z0), (u, z1)], PIERS)
        else:
            tier(k, o, z0, u, z1, 8, 12, 2.0, 1, s + 99, blind=(1, 3), cap=3, middle=0)
    k.mast(c, 0, 856, 1.4, 43, 5)


def large8(k, p, s):
    """The prow: two long walls of flats run together to one sharp edge that rises sheer over the town; behind it the roof
    comes down in broad terraces between them to the back, a lit stair down the middle."""
    plots(k, 540, s, 76.5, 73, 66, 56, 62, 5)
    m = k.by(9, 9, 5)
    nose, back, tops = -128.0, 124.0, 476.0
    # From above a wedge: its nose at (0, nose), cut square, its back along x.
    f = lambda i: i / m
    slope = .50

    def wedge(y0, y1):
        w = lambda y: 7.0 + slope * (y - y0) * .92
        return [(-7.0, y0), (7.0, y0), (w(y1), y1), (-w(y1), y1)]
    steps = []
    for i in range(m):
        t = (i + .5) / m - .5 / 9
        u = min(1.0, max(0.0, t * 9 / 8))
        steps.append((nose + 26 * u, lerp(back, -34, u ** .92), lerp(56, tops, f(i) ** .95), lerp(56, tops, f(i + 1) ** .95)))
    for i, (y0, y1, z0, z1) in enumerate(steps):
        a, b = wedge(y0, y1), wedge(y0 + 2.2, y1 - .6)
        if k.far:
            bulk(k, [(a, z0 - 1), (b, z1)])
            continue
        # Its two long sides in cells, every third go in ribs; the back of each step is a front of flats.
        tier(k, a, z0 - .5, b, z1, 15 if i < 5 else 12, 16, 3.6 - .18 * i, 3, s + 7 * i, blind=(1,) if i % 3 == 1 else (3,) if i % 3 == 2 else (), bare=(0,), cap=5, middle=2)
        ribbed(k, a, b, z0, z1, (1,) if i % 3 == 1 else (3,) if i % 3 == 2 else ())
        if k.near:
            q = steps[i + 1][1] if i < m - 1 else y0 + 34
            w = b[2][0] - 6
            e = (y1 - q) / 2
            if y1 - q > 7:
                for g in (-1, 1):
                    roofs(k, (*sorted((g * 9, g * (w - 2 - .5 * (y1 - q)))), q + 2.5, y1 - 4), z1 + .4, 17, s + 30 + 2 * i + (g > 0), 6)
            # The stair: two cheeks and four broad steps, from one terrace up to the next.
        if i and not k.far:
            y2, zt = steps[i][1], z1
            run = min(15.0, steps[i - 1][1] - y2 - 3)
            c = k.by(5, 2, 1)
            with laid(k):
                for j in range(c):
                    k.box(.1 * j - 5.5, 5.5 - .1 * j, y2 - .8 - .1 * j, y2 + run * (1 - j / c), z0 - .3 - .1 * j, lerp(z0, zt - 2, (j + 1) / c), STONE, DECK)
    # The light: down the middle of the stair on every terrace but the last, a line on the back of each step.
    for i, (y0, y1, z0, z1) in enumerate(steps[1:7] if not k.far else steps[1:4]):
        run = min(15.0, 12.0)
        for g in (-1, 1) if not k.far else (0,):
            glow(k, (g * 6.6, y1 + .9, z0 + 2), (g * 6.6, y1 + .5, z1 - 5), .9)
    # The stem: one blade up the nose, from the crust to over the last roof.
    o = [(nose + 6, 55.4), (nose - 9, 55.4), (nose - 7, 84), (nose + 25.5, tops - 6), (nose + 26.5, tops + 26), (nose + 38, tops + 26), (nose + 46, tops - 2), (nose + 30, tops - 2)]
    with laid(k), kept(k):
        k.put([(x * 3.4 * lerp(1, .55, (z - 55) / 450), y, z) for x in (-1, 1) for y, z in o], [(tuple(range(8)), STONE, 0, None), (tuple(reversed(range(8, 16))), STONE, 0, None)] + [((i, 8 + i, 8 + (i + 1) % 8, (i + 1) % 8), STONE, 0, None) for i in range(8)])
    # Along both sides, buttresses at the foot; what stands on the roofs of the quarters beside it.
    if not k.far:
        a = wedge(nose, back)
        for g in (-1, 1):
            for j in range(k.by(7, 4, 0)):
                y = lerp(-96, 108, j / (k.by(7, 4, 2) - 1))
                x = 7 + slope * .92 * (y - nose)
                h = steps[0][3] if y > steps[1][1] - 6 else steps[1][3]
                if x + 14 < 140:
                    blade(k, [(x - 5, 55.4), (x + 13, 55.4), (x + 10, 74), (x - 1, h - 8), (x - 1, h + 3), (x - 6, h + 3)], 3.6, 0 if g > 0 else PI, (0, y))
        if k.near:
            for g in (-1, 1):
                for i, q in enumerate(((44, 136, -136, -92), (62, 136, -88, -46), (86, 136, -42, -10), (112, 136, 16, 60))):
                    roofs(k, (*sorted((g * q[0], g * q[1])), q[2], q[3]), 56, 21, s + 70 + i + 5 * (g > 0), 10)
    k.mast(0, nose + 36, tops - 3, 1.2, 66, 5)
