"""Words of the art deco towers of style "faille" (agent a): stone piles that rise over the roofs and end in points, dark bands between
them, straight ornament of bronze, and the pieces that sculta has cut, set up in the city's own matters. All of it is said on a face:
x along it from its middle, y up, z out of it."""
import math
from contextlib import contextmanager
from kit import BANDS, LAMP, PI, ROOF, STONE, STOREYS, TRIM, UNDER, WATER, lerp
from recettes_neon import laid, less
from recettes_beton_gradins import kept
from sculta_pieces import forme, masse


def brut(k, v, f):
    """Faces as they are given: (corners, matter)."""
    f = [(tuple(c), m, 0, None) for c, m in f]
    k.put(v, f)
    k.heaps[k.into][-1].f = f


@contextmanager
def face(k, q, d, x=0.0):
    """The q-th of four sides, d metres from the middle: x along from its axis, y up, z out."""
    with k.at(turn=q * PI / 2), k.wall((x, -d), (x + 1, -d)):
        yield k


def quatre(k, d, x=0.0, qs=range(4)):
    for q in qs:
        with face(k, q, d, x):
            yield q


def pose(k, piece, pente=None, toit=ROOF, dessous=False):
    """A piece of sculta set on the rest. pente: the matter of what slopes; toit: of what lies level."""
    v, f = [tuple(p) for p in piece.v], []
    for (a, b, c), m in piece.f:
        n = (piece.v[b] - piece.v[a]).cross(piece.v[c] - piece.v[a]).normalized().z
        if n < -.98 and not dessous:
            continue
        f.append(((a, b, c), toit if n > .95 and m in STOREYS else pente if pente is not None and .12 < n <= .95 else m))
    if f:
        brut(k, v, f)


def fuseau(k, rings, mats, ferme=False):
    """Through sections (points left to right: x, out) at their heights, on a face. ferme: with a back to it."""
    n = len(rings[0][0])
    v = [(x, y, o) for s, y in rings for x, o in s]
    f = []
    for j in range(len(rings) - 1):
        m = mats[min(j, len(mats) - 1)]
        for i in range(n if ferme else n - 1):
            a, b = j * n + i, j * n + (i + 1) % n
            c = [a, b, b + n, a + n]
            c = [q for t, q in enumerate(c) if v[q] != v[c[t - 1]]]
            if len(c) > 2:
                f.append((c, m))
    e = (len(rings) - 1) * n
    if len({v[e + i] for i in range(n)}) > 2:
        f.append((range(e, e + n), mats[-1]))
    brut(k, v, f)


def section(u, w, out, back, c=0.0, proue=0.0):
    """Of a pile: flat, its edges planed by c; or drawn to an edge in front, proue metres further out."""
    a, b = u - w / 2, u + w / 2
    if proue:
        return [(a, -back), (a, out), (u, out + proue), (b, out), (b, -back)]
    if c:
        return [(a, -back), (a, out - c), (a + c, out), (b - c, out), (b, out - c), (b, -back)]
    return [(a, -back), (a, out), (b, out), (b, -back)]


def pile(k, u, w, out, z0, z1, mat=STONE, tete="biais", back=.3, c=0.0, proue=0.0, libre=False, haut=None, coiffe=None):
    """A pile against a face. tete: biais (planed back to the wall), pointe (a faceted point), gradins (three small steps and a
    point), plat. libre: it rises over the roof behind, so it has a back. haut: the height of its head."""
    c = c if k.near else 0.0
    s = section(u, w, out, back, c, proue)
    m = coiffe if coiffe is not None else mat
    if tete == "plat":
        return fuseau(k, [(s, z0), (s, z1)], [mat], libre)
    mid = (out - back) / 2 if libre else -back
    def vers(f):
        return [(lerp(u, x, f), lerp(mid, o, f)) for x, o in s]
    h = haut or w * 1.2
    if tete == "biais":
        t = [(x, min(o, -back + .01)) for x, o in s]
        return fuseau(k, [(s, z0), (s, z1 - h), (t, z1)], [mat, m], libre)
    if tete in ("degres", "cran") and not k.near:
        return fuseau(k, [(s, z0), (s, z1 - h * .4)], [mat], libre)
    if tete == "pointe" or not k.near:
        return fuseau(k, [(s, z0), (s, z1 - h), (vers(0), z1)], [mat, m], libre)
    y = z1 - h
    if tete == "cran":
        return fuseau(k, [(s, z0), (s, y), (vers(.72), y + .01), (vers(.55), z1)], [mat, mat, m, m], libre)
    if tete == "degres":
        # (Two flat steps, drawn in more in front than behind.)
        return fuseau(k, [(s, z0), (s, y), (vers(.78), y + .01), (vers(.78), y + h * .52), (vers(.55), y + h * .53), (vers(.42), z1)], [mat, mat, mat, mat, m, m], libre)
    fuseau(k, [(s, z0), (s, y), (vers(.72), y + .01), (vers(.72), y + h * .28), (vers(.44), y + h * .29), (vers(.44), y + h * .55), (vers(0), z1)], [mat, mat, mat, mat, mat, m, m], libre)


def plaque(k, x0, x1, y0, y1, out, mat, deep=.2):
    """A plate on a face: front and edges."""
    v = [(x, y, z) for z in (-deep, out) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    brut(k, v, [((4, 5, 6, 7), mat)] + [((i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i), mat) for i in range(4)])


def feuille(k, x0, x1, y0, y1, out, mat=LAMP):
    """The front of it only."""
    brut(k, [(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], [((0, 1, 2, 3), mat)])


def forme_plate(k, o, z0, z1, mat, bords=True):
    """An outline (counter-clockwise seen from outside, convex) drawn out of the face."""
    n = len(o)
    v = [(x, y, z) for z in (z0, z1) for x, y in o]
    brut(k, v, [(range(n, 2 * n), mat)] + ([((i, (i + 1) % n, n + (i + 1) % n, n + i), mat) for i in range(n)] if bords else []))


def chevron(k, u, y, w, h, t, out, mat=TRIM, deep=.2, sens=1):
    """Two arms that meet at the top (sens = 1) or at the foot: half as wide as w each side, h high, t thick upright."""
    a, b, c = y if sens > 0 else y + h, y + h if sens > 0 else y, 0
    for s in (-1, 1):
        o = [(u - w, a), (u, b), (u, b + t), (u - w, a + t)] if s < 0 else [(u, b), (u + w, a), (u + w, a + t), (u, b + t)]
        v = [(p, q, z) for z in (-deep, out) for p, q in o]
        f = [((4, 5, 6, 7), mat), ((0, 1, 5, 4), mat), ((2, 3, 7, 6), mat), ((3, 0, 4, 7) if s < 0 else (1, 2, 6, 5), mat)]
        brut(k, v, f if k.near else f[:1])


def eventail(k, *a, **b):
    """A sun of straight rays, never left out."""
    with premier(k):
        rayons(k, *a, **b)


def rayons(k, u, y, r0, r1, n, out, mat=TRIM, a0=0.0, a1=PI, part=.5, pic=None):
    """Straight rays from a point, each a blade with an edge along its middle. pic: how much longer the middle one is."""
    for i in range(n):
        a, d = lerp(a0, a1, (i + .5) / n), (a1 - a0) / n * part / 2
        r = r1 * (1 + (pic or 0) * (1 - abs(2 * (i + .5) / n - 1)))
        p = lambda q, b, z: (u + q * math.cos(b), y + q * math.sin(b), z)
        v = [p(r0, a - d, .0), p(r, a - d, .0), p(r * 1.04, a, .0), p(r, a + d, .0), p(r0, a + d, .0), p(r0, a, out), p(r * .98, a, out)]
        brut(k, v, [((0, 1, 6, 5), mat), ((5, 6, 3, 4), mat), ((1, 2, 6), mat), ((2, 3, 6), mat)])


def grille(k, w, h, z, n=4):
    """The leaves of a great door, w metres each side of the axis: bronze, that the program lights by night, barred up to h, chevrons over them up to z."""
    feuille(k, 1 - w, w - 1, 1, h, .4, TRIM)
    for i in range(n):
        pile(k, w * .62 * (2 * i / (n - 1) - 1), .7, 1.6, 0, z, TRIM, "plat")
    plaque(k, -w, w, h, h + 3, 2.2, TRIM)
    for i in range(int((z - h - 6) / 6)):
        chevron(k, 0, h + 4 + 6 * i, w - .2, w, 2.2, 2.4)


def alleges(k, x, w, z0, z1, pas=16.0, h=4.6, out=.5, mat=TRIM):
    """What makes a dark file of a wall of windows, as one thing: a dark jamb on either side, and plates of bronze between the
    storeys, one every four floors. What is left between them is glass."""
    if k.far or w < 1.5:
        return
    pas, bord = pas * k.by(1, 4, 1), w * .27
    v, f = [], []

    def feuillet(x0, x1, y0, y1, o, m):
        f.append((range(len(v), len(v) + 4), m))
        v.extend([(x0, y0, o), (x1, y0, o), (x1, y1, o), (x0, y1, o)])
    for a in (x - w / 2, x + w / 2 - bord):
        feuillet(a, a + bord, z0 - 8, z1 + 5, out * .6, UNDER)
    y = z0
    while k.near and y + h < z1 + 5:
        feuillet(x - w / 2, x + w / 2, y, y + h, out, mat)
        y += pas
    brut(k, v, f)


def travee(k, x, w, z0, z1, pas=16.0, h=4.0, out=.2):
    """A dark band between two piles, as one thing: small panes of dark glass, files of rooms between them, one column in two, and
    plates of bronze that cut it every four floors."""
    if k.far or w < 1.5 or z1 - z0 < 6:
        return
    v, f = [], []

    def feuillet(x0, x1, y0, y1, o, m):
        f.append((range(len(v), len(v) + 4), m))
        v.extend([(x0, y0, o), (x1, y0, o), (x1, y1, o), (x0, y1, o)])
    feuillet(x - w / 2, x + w / 2, z0, z1, out, WATER)
    if w > 6:
        for c in (-.26, .26):
            feuillet(x + w * (c - .11), x + w * (c + .11), z0, z1, out + .25, BANDS)
    else:
        feuillet(x - w * .26, x + w * .26, z0, z1, out + .25, BANDS)
    y, pas = z0 + pas - h, pas * k.by(1, 3, 1)
    while y + h < z1:
        feuillet(x - w / 2, x + w / 2, y, y + h, out + .5, TRIM)
        y += pas
    brut(k, v, f)


@contextmanager
def premier(k):
    """What is laid here goes before all the rest: a crown is never left out."""
    h = k.heaps[k.into]
    m = len(h)
    yield k
    for x in h[m:]:
        x.hi = [a + 3000.0 for a in x.hi]


def bloc(k, a, b, z0, z1, rangs, qs=range(4), out=1.6, haut=8, monte=5, c=.8, coiffe=None, trait=None, tete="degres", etages=0):
    """A block already there, a and b metres each side of its middle, dressed in piles. rangs: (place, width, how much higher than the
    others), shares of its half width, said once for both sides; etages: a plate every so many metres in its dark bands; trait: a rod of bronze in the middle of each dark band."""
    for q in qs:
        w, d = (a, b) if q % 2 == 0 else (b, a)
        with face(k, q, d):
            for i, (x, l, plus) in enumerate(rangs):
                for e in (-1, 1) if x else (1,):
                    pile(k, e * x * w, l * w, out * (1 if i == 0 else .75), z0, z1 + monte + plus, tete=tete, haut=haut, c=c if tete == "degres" else 0, libre=True, coiffe=coiffe)
            if etages:
                bords = sorted((x * w - l * w / 2, x * w + l * w / 2) for x, l, _ in rangs)
                if rangs[-1][0]:
                    travee(k, 0, 2 * bords[0][0], z0, z1 - 1, etages)
                for (_, g), (h, _) in zip(bords, bords[1:]):
                    for e in (-1, 1):
                        travee(k, e * (g + h) / 2, h - g, z0, z1 - 1, etages)
            if trait and not k.far:
                bords = sorted((x * w - l * w / 2, x * w + l * w / 2) for x, l, _ in rangs)
                for (_, g), (h, _) in zip(bords, bords[1:]):
                    if h - g > 3:
                        for e in (-1, 1):
                            pile(k, e * (g + h) / 2, trait, .8, z0, z1 - 2, TRIM, "plat")


def plumes(k, w, y0, y1, n, out, large=.8, mat=TRIM):
    """A row of blades of bronze on a face, w metres each side of the axis, the middle one the highest."""
    for i in range(n):
        f = 2 * i / (n - 1) - 1 if n > 1 else 0
        l = 2 * w / n
        pile(k, f * (w - l / 2), l * large, out * .4, y0, lerp(y0, y1, 1 - .42 * abs(f)), mat, "pointe", haut=l * 1.9, proue=out * .6, libre=True)


# ---- The towers ----

def tour11(k, p, s):
    """The spire of chevrons: a calm shaft of pale stone, and a crown of great bronze chevrons set one in another, closer and
    closer, up to a faceted point."""
    q, t = forme("deco_chevrons", k.lod), 940.0
    masse(k, q["masse"], t)
    with laid(k):
        with premier(k):
            for n in sorted(q):
                if k.far and n not in ("masse", "corps0", "corps2", "corps4", "pointe") or not k.near and n[:5] in ("clous", "cadre"):
                    continue
                if n[:5] == "corps":
                    pose(k, q[n], pente=TRIM, toit=TRIM)
                elif n != "masse":
                    pose(k, q[n], dessous=True)
        # Half widths and eaves of its stages (those of the source).
        etages = ((41, 706), (33.5, 746), (26.6, 780), (20.2, 809), (14.6, 834), (9.8, 856))
        if k.lod == 1:
            with premier(k):
                for w, e in etages:
                    for _ in quatre(k, w):
                        chevron(k, 0, e - .8 * w ** .8, w, 1.75 * w, .8 * w ** .8, .9)
        if k.far:
            for a, z0, z1 in ((56, 104, 298), (51, 300, 498), (47, 500, 643)):
                for _ in quatre(k, a):
                    feuille(k, -7, 7, z0, z1, .6, TRIM)
            return
        # The shaft in four stages, closer and closer: the axis between two strong piles, a band of windows, then broad smooth
        # corners in two steps, each ending over its own shoulder.
        for a, b, c, z0, z1, zc in ((59, 43, 54, 90, 292, 270), (55, 40, 50.5, 286, 452, 434), (51.5, 37, 47.5, 446, 572, 556), (48, 34, 44.5, 566, 652, 636)):
            for _ in quatre(k, a):
                with kept(k):
                    feuille(k, -.35, .35, max(z0, 116), z1 - 4 if a > 48 else 696, -6.8)
                    for e in (-1, 1):
                        pile(k, e * 8.4, 7.4, 4.6, z0, z1 + 13 if a > 48 else 722, tete="degres" if a == 48 else "cran", haut=14, c=.9, libre=True, back=5)
                        pile(k, e * (b - 4.2), 8.8, 4.0, z0, z1 + 8, tete="cran", haut=11, c=.9, libre=True)
                m, w = (12.1 + b - 8.6) / 2, b - 8.6 - 12.1
                for e in (-1, 1):
                    with kept(k):
                        travee(k, e * m, w, max(z0, 100), z1 - 1)
                    if k.near:
                        # Bronze at the head of each band.
                        for i in range(2):
                            chevron(k, e * m, z1 - 24 + 8 * i, w / 2, w * .52, 3.0 - .2 * i, 1.9)
            for _ in quatre(k, c):
                with kept(k):
                    for e in (-1, 1):
                        pile(k, e * (b + c - .6) / 2, c - b + 1.6, 3.2, z0, zc + 9, tete="cran", haut=12, c=.9, libre=True)
        for _ in quatre(k, 47):
            for e in (-1, 1):
                pile(k, e * 20.5, 8.4, 1.6, 640, 716, tete="cran", haut=11, libre=True)
        if k.near:
            for _ in quatre(k, 41):
                for e in (-1, 1):
                    pile(k, e * 38, 5, 1.0, 580, 704, tete="degres", haut=9, c=.6, libre=True)
                    pile(k, e * 30.5, 3, .8, 645, 700, tete="plat")
            # In each gable a second chevron, and blades of bronze under it.
            with premier(k):
                for i, (w, e) in enumerate(etages):
                    for _ in quatre(k, w):
                        f = .56
                        chevron(k, 0, e + 1.75 * w * .13, w * f, 1.75 * w * f, .22 * w ** .8, .9)
                        if i < 4:
                            for x in (-.24, 0, .24) if i < 3 else (0,):
                                plaque(k, x * w - .5, x * w + .5, e - 6, e + 1.75 * w * (.70 - abs(x)), .8, TRIM)
        # The foot: its piles, and the great door on each side.
        for _ in quatre(k, 80):
            with kept(k):
                for e in (-1, 1):
                    pile(k, e * 20.8, 6.6, 1.6, 0, 104, tete="degres", haut=9, c=.8, libre=True, back=4)
        for _ in quatre(k, 77):
            for e in (-1, 1):
                for x, w, z in ((34, 8, 58), (47, 8, 55), (58.5, 7, 52.5)):
                    pile(k, e * x, w, 2.2, 0, z, tete="cran", haut=6, libre=True)
        for _ in quatre(k, 73):
            for e in (-1, 1):
                for x, w, z in ((34, 7, 85), (48.5, 8, 81.5)):
                    pile(k, e * x, w, 1.8, 48, z, tete="cran", haut=6, libre=True)
        for _ in quatre(k, 66):
            for e in (-1, 1):
                for x, w, z in ((17, 6, 121), (28, 6, 118), (39, 7, 115)):
                    pile(k, e * x, w, 1.8, 76, z, tete="cran", haut=6, libre=True)
        if k.near:
            for _ in quatre(k, 67):
                grille(k, 6.8, 40, 64)
            for _ in quatre(k, 80):
                eventail(k, 0, 85.5, 1.5, 9, 7, 1.4, a0=0, a1=PI, part=.62, pic=.35)


def tour14(k, p, s):
    """The needle with four buttresses: thin stepped wings of stone round a dark core, that end two by two, and leave a lance of
    bronze to go on alone."""
    q, t = forme("deco_lance", k.lod), 980.0
    masse(k, q["masse"], t)
    # The steps of the wings: how far out, up to where; the second pair ends lower.
    haute = ((62, 196), (52, 372), (42, 548), (32, 724))
    ailes = haute, tuple((r, z - 48 - 16 * i) for i, (r, z) in enumerate(haute))
    with laid(k):
        with premier(k):
            for n in sorted(q):
                if n != "masse" and (n != "plumes" or not k.far):
                    pose(k, q[n], pente=TRIM, toit=TRIM)
        if k.far:
            return
        for w in range(4):
            aile, bas = ailes[w % 2], 60
            for i, (r, z) in enumerate(aile):
                with face(k, w, r), kept(k):
                    # Its edge: two broad piles with a cap of bronze, and between them the line of light.
                    for e in (-1, 1):
                        pile(k, e * 6.8, 6.8, 1.5, bas - 6 if i else 80, z + 14, tete="degres", haut=17, c=.8, libre=True, back=5, coiffe=TRIM)
                    feuille(k, -.35, .35, max(bas, 100), z - 5, -5.8)
                bas = z
        # The sides of the wings: to each step a broad smooth pile, and a file of windows behind it.
        for f in range(4):
            for sens in (-1, 1):
                aile = ailes[(f + 1) % 2]
                with face(k, f, 10):
                    for i, (r, z) in enumerate(aile):
                        inner = aile[i + 1][0] if i < 3 else 22
                        with kept(k):
                            pile(k, sens * ((r + inner) / 2 + 1.6), r - inner - 3.6, 1.2, 56, z + 6, tete="cran", haut=9, c=.7, libre=True, back=2)
                        feuille(k, sens * (inner + 1.4) - 1.4, sens * (inner + 1.4) + 1.4, 96, z - 3, .1, BANDS)
                        alleges(k, sens * (inner + 1.4), 2.8, 104, z - 8, out=.3)
        # The core: windows, drawn in bronze.
        for d, z0, z1 in ((26, 60, 560), (22, 556, 696)):
            for _ in quatre(k, d):
                m = (10 + d - 2.6) / 2
                for e in (-1, 1):
                    pile(k, e * (d - 1.2), 2.8, .8, z0, z1 + 5, TRIM, tete="pointe", haut=12, libre=True)
                    pile(k, e * m, 1.1, .9, z0, z1 - 4, TRIM, "plat")
                    with kept(k):
                        alleges(k, e * m, 2 * (m - 10), z0 + (110 if d == 26 else 14), z1 - (4 if d == 26 else 90))
                    if k.near:
                        for i in range(8):
                            chevron(k, e * m, (96 if d == 26 else 612) + 9 * i, m - 10.4, 6.5, 2.6, 1.3)
        # The foot.
        for _ in quatre(k, 57):
            for e in (-1, 1):
                for x, w, z in ((26.5, 7, 66), (36, 7, 63.5), (47, 8, 61)):
                    pile(k, e * x, w, 1.8, 0, z, tete="cran", haut=5, libre=True)
        for _ in quatre(k, 45):
            for e in (-1, 1):
                for x, w, z in ((25, 6, 98), (35.5, 7, 95)):
                    pile(k, e * x, w, 1.6, 54, z, tete="cran", haut=5, libre=True)
        for _ in quatre(k, 63.4):
            with kept(k):
                for e in (-1, 1):
                    pile(k, e * 16.6, 5.8, 1.5, 0, 91, tete="degres", haut=8, c=.8, libre=True, back=4)
            if k.near:
                eventail(k, 0, 75, 1.5, 8, 7, 1.4, a0=0, a1=PI, part=.62, pic=.35)
        if k.near:
            for _ in quatre(k, 53.4):
                grille(k, 5.4, 36, 58)


def tour13(k, p, s):
    """The twins: two equal shafts, joined by shoulders in steps and by a high panel of bronze, lit, under a sun of straight blades;
    two sister crowns of plumes."""
    q, t = forme("deco_jumelles", k.lod), 700.0
    masse(k, q["masse"], t)
    with laid(k):
        with premier(k):
            if not k.far:
                pose(k, q["coiffes"], pente=TRIM, toit=TRIM)
            pose(k, q["soleil"], pente=TRIM, toit=TRIM, dessous=True)
            pose(k, q["moyeu"], pente=TRIM, toit=TRIM)
        if k.far:
            for f in (0, 2):
                with face(k, f, 24):
                    feuille(k, -14, 14, 100, 340, .5, TRIM)
            return
        for sens in (-1, 1):
            dehors = 1 if sens > 0 else 3
            with k.at(sens * 49, 0, 0):
                # Broad corners, two piles, three dark bands.
                with kept(k):
                    bloc(k, 26, 28, 56, 540, ((.78, .44, 0), (0, .3, 7)), out=4, haut=11, etages=16)
                    bloc(k, 21.5, 23.5, 532, 584, ((.80, .38, 0),), out=1.5, haut=8, tete="cran")
                    # The crown: a sheaf of plumes to each side of each stage, over corners of stone, then of bronze.
                    for a, b, z0, z1, n in ((21.5, 23.5, 540, 606, 3), (17, 19, 584, 642, 3), (12.5, 14.5, 622, 670, 3)):
                        for f in range(4):
                            w, d = (a, b) if f % 2 == 0 else (b, a)
                            with face(k, f, d):
                                plumes(k, w * .62, z0, z1, n if k.near else 1, 3.4, .86)
                                for e in (-1, 1):
                                    if k.near and a < 20:
                                        pile(k, e * w * .84, w * .30, 1.2, z0, z1 - 14, TRIM, "pointe", haut=9, libre=True)
                if k.near:
                    for f in range(4):
                        with face(k, f, 28 if f % 2 == 0 else 26):
                            for i in range(6):
                                for x, l in ((-9.2, 5.2), (9.2, 5.2)) if f % 2 == 0 else ((-9.9, 5.6), (9.9, 5.6)):
                                    chevron(k, x, 484 + 8.5 * i, l, 6, 2.8, 1.6)
            for x, a, b, z, qs in ((53, 16, 34, 236, (0, 2)), (55.5, 26, 22, 336, (dehors,)), (61.5, 26, 16, 222, (dehors,))):
                with k.at(sens * x, 0, 0):
                    with kept(k):
                        bloc(k, a, b, 56, z, ((.775, .42, 0), (0, .26, 6)), qs, haut=8, tete="cran", etages=16)
                    bloc(k, a, b, 56, z, ((.905, .18, 0),), sorted({(q + i) % 4 for q in qs for i in (1, 3)}), haut=8, tete="cran", out=1.2)
        # Between them, the panel: bronze, its line of light, plates that rise on either side of it, in a frame in steps.
        for f in (0, 2):
            with face(k, f, 24):
                with kept(k):
                    for e in (-1, 1):
                        pile(k, e * 18, 6, 2.4, 90, 366, tete="degres", haut=9, c=.7, libre=True, back=2)
                    feuille(k, -.4, .4, 116, 334, -7.8)
                for e in (-1, 1):
                    pile(k, e * 3.0, 1.2, -3, 112, 340, TRIM, "plat", back=8.4)
                    for i in range(k.by(11, 0, 0)):
                        y = 112 + 19.6 * i
                        o = [(e * 4.4, y), (e * 13.8, y + 11), (e * 13.8, y + 20), (e * 4.4, y + 9)]
                        forme_plate(k, o if e > 0 else o[::-1], -7.8, -5.8, TRIM)
            with face(k, f, 21):
                for e in (-1, 1):
                    pile(k, e * 14, 4, 1.4, 350, 384, tete="cran", haut=6, libre=True)
        # The foot.
        for f in (0, 2):
            with face(k, f, 60), kept(k):
                for e in (-1, 1):
                    pile(k, e * 21.6, 7, 1.8, 0, 120, tete="degres", haut=9, c=.8, libre=True, back=4)
                if k.near:
                    eventail(k, 0, 95.5, 1.8, 11, 9, 1.6, a0=0, a1=PI, part=.62, pic=.3)
            with face(k, f, 56):
                for e in (-1, 1):
                    pile(k, e * 29.6, 5.4, 1.6, 0, 102, tete="cran", haut=7, libre=True)
            with face(k, f, 54):
                for e in (-1, 1):
                    for x, w in ((41, 8), (55, 8), (70, 10)):
                        pile(k, e * x, w, 1.8, 0, 82, tete="cran", haut=5, libre=True)
            if k.near:
                with face(k, f, 47), kept(k):
                    grille(k, 7.4, 42, 74, 5)
        for f in (1, 3):
            with face(k, f, 88.6):
                for x in (-39, -20, 0, 20, 39):
                    pile(k, x, 9, 1.0, 0, 66, tete="cran", haut=5, libre=True)


def large7(k, p, s):
    """The colossus: a mountain of pale stone, one immense mass with sharp edges, buttresses and shoulders that fall away from it
    like water on every side; four clefts of bronze from the great doors to a sober crown of steps under a bronze cap."""
    q, t = forme("deco_colosse", k.lod), 900.0
    masse(k, q["masse"], t)
    with laid(k):
        if k.near:
            with premier(k):
                pose(k, q["coiffe"], pente=TRIM, toit=TRIM)
                pose(k, q["socles"], pente=TRIM, toit=TRIM)
        if not k.far:
            with premier(k):
                pose(k, q["soleils"], pente=TRIM, toit=TRIM)
        if k.far:
            for _ in quatre(k, 86):
                feuille(k, -6, 6, 100, 500, .6, TRIM)
            return
        # The great mass: broad corners in two steps, dark bands on either side of the cleft.
        for _ in quatre(k, 70):
            with kept(k):
                for e in (-1, 1):
                    pile(k, e * 41.2, 16.4, 4, 300, 676, tete="degres", haut=14, c=1.2, libre=True)
                    pile(k, e * 18.5, 10, 4.6, 300, 690, tete="degres", haut=14, c=1.1, libre=True)
                    for x in (28.2,):
                        travee(k, e * x, 9.4, 380, 661, 20)
                    travee(k, e * 8.8, 9, 516, 661, 20)
            if k.near:
                for e in (-1, 1):
                    for i in range(4):
                        chevron(k, e * 28.2, 624 + 10 * i, 4.6, 5.6, 3.4, 2)
        for _ in quatre(k, 60):
            with kept(k):
                for e in (-1, 1):
                    pile(k, e * 53, 13, 1.8, 290, 612, tete="degres", haut=12, c=1, libre=True)
        # The crown: three steps with broad corners, on each side a sheaf of bronze between two dark bands.
        for a, z0, z1 in ((56, 654, 718), (43, 716, 762), (31, 760, 796)):
            for _ in quatre(k, a):
                with kept(k):
                    for e in (-1, 1):
                        pile(k, e * a * .76, a * .42, 2, z0, z1 + 7, tete="degres", haut=12, c=1, libre=True)
                        travee(k, e * a * .42, a * .18, z0, z1 - 4, 14)
                    plumes(k, a * .32, z0, z1 + (20 if a > 31 else 6), k.by(5, 1, 0), 4, .92)
        # The buttresses in the axis, one before the other, each with the cleft through it.
        for d, w, z0, z1 in ((86, 34, 230, 520), (101, 30, 130, 392), (115, 26, 126, 262)):
            for _ in quatre(k, d):
                with kept(k):
                    for e in (-1, 1):
                        pile(k, e * 12.4, 7.6, 3.6, z0, z1 + 9, tete="cran", haut=12, c=1, libre=True, back=4)
                        pile(k, e * (w - 4), 8, 3.0, z0, z1 + 2, tete="cran", haut=9, c=1, libre=True)
                        travee(k, e * (w + 8.2) / 2, w - 24.2, max(z0, 146), z1 - 1, 20)
                        travee(k, e * 6.3, 4.6, max(z0, 146), z1 - 1, 20)
        # The light, from step to step up the cleft.
        for _ in quatre(k, 58):
            with kept(k):
                feuille(k, -.4, .4, 526, 658, .25)
        for d, z0, z1 in ((74, 398, 512), (89, 268, 384), (103, 156, 254)):
            for _ in quatre(k, d):
                with kept(k):
                    feuille(k, -.4, .4, z0, z1, .25)
        # The shoulders on the diagonals: towers of plain stone, a dark joint in the middle of each side.
        for w in range(4):
            with k.at(turn=w * PI / 2):
                for x, y, a, z0, z1 in EPAULES:
                    with k.at(x, y, 0):
                        libres = (1, 2) if x == y and z0 < 100 else (0, 1, 2, 3) if x == y else (1, 2, 3) if x < y else (0, 1, 2)
                        with kept(k):
                            bloc(k, a, a, z0, z1, ((.61, .74, 0),), libres, out=1.8, haut=9, tete="cran", monte=4)
                            for f in libres:
                                with face(k, f, a):
                                    travee(k, 0, a * .48, max(z0, 88), z1 - 7, 20)
        # The foot, and the great door on each side.
        for _ in quatre(k, 132):
            with kept(k):
                for e in (-1, 1):
                    pile(k, e * 31.5, 11, 3, 0, 158, tete="cran", haut=14, c=1.2, libre=True, back=6)
                    pile(k, e * 43, 8, 1.8, 0, 122, tete="cran", haut=10, c=1, libre=True, back=6)
            if k.near:
                with kept(k):
                    eventail(k, 0, 126, 2.5, 15, 11, 2.2, a0=0, a1=PI, part=.62, pic=.3)
        if k.near:
            for _ in quatre(k, 110):
                with kept(k):
                    grille(k, 10, 58, 104, 6)
        for _ in quatre(k, 128):
            for e in (-1, 1):
                for x in (60, 81, 102) if k.near else ():
                    with kept(k):
                        pile(k, e * x, 15, 2, 0, 80, tete="cran", haut=7, libre=True)


# (Middle, half width, from what height, up to where; said once, turned four times.)
EPAULES = ((76, 76, 27, 60, 410), (76, 76, 20, 400, 452), (100, 100, 22, 60, 262), (100, 100, 16, 254, 292), (62, 100, 17, 64, 330), (100, 62, 17, 66, 331))
