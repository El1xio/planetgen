"""Style 6, "orgue": the great organ. Everything here is made of shafts, as an organ of pipes: eight-sided,
in ranks whose heads draw one rising curve, each cut to a point. Between two ranks a lancet tens of storeys
high, its tracery before a light of its own; from block to block flying ribs carry the thrust over the canyon.
Slate, basalt, copper gone green; at night the glass alone is alight."""
import math
import random
import kit
from kit import PI, TAU, curve, facet, grown, lerp, rect, ring, square
from vitrine import ABYSS

(PIERRE, SOMBRE, CUIVRE, OR, FENTES, DALLE, VITRAIL, VITRAIL2, LUEUR, FROID, DEEP, PLOMB, COQUE, BLANC, ROUGE, CLAIRE) = range(50, 66)
kit.TILE.update({m: 16 for m in range(50, 100)})
kit.STOREYS.update({FENTES, DEEP, VITRAIL, VITRAIL2})

GRIME, WORN, STAIN = (0.014, 0.015, 0.018), (0.44, 0.43, 0.41), (0.050, 0.062, 0.056)
CIERGE = ((0.0, (1.0, 0.56, 0.20)), (0.6, (1.0, 0.74, 0.42)), (0.88, (0.50, 0.70, 1.0)))
ROSE = ((0.0, (1.0, 0.36, 0.06)), (0.34, (1.0, 0.62, 0.20)), (0.58, (0.90, 0.10, 0.06)), (0.70, (0.10, 0.26, 1.0)), (0.88, (0.12, 0.62, 0.75)))
AZUR = ((0.0, (0.06, 0.20, 1.0)), (0.34, (0.10, 0.45, 1.0)), (0.6, (0.32, 0.10, 0.85)), (0.75, (0.10, 0.75, 0.80)), (0.9, (1.0, 0.55, 0.18)))

MATTERS = {
    PIERRE: ("wall", dict(color=(0.122, 0.126, 0.140), panel=(3.2, 1.6), joint=0.05, rough=0.72, jitter=0.16, streak=0.7, stain=0.5, wear=0.45)),
    CLAIRE: ("wall", dict(color=(0.205, 0.203, 0.202), panel=(2.4, 1.2), joint=0.04, rough=0.7, jitter=0.12, streak=0.7, stain=0.45, wear=0.4)),
    SOMBRE: ("wall", dict(color=(0.070, 0.073, 0.082), panel=(4, 2), joint=0.05, rough=0.6, jitter=0.2, streak=0.5, stain=0.4, wear=0.35)),
    CUIVRE: ("wall", dict(color=(0.115, 0.290, 0.235), panel=(1.1, 7), joint=0.06, rough=0.55, metal=0.15, jitter=0.2, streak=0.6, stain=0.5, wear=0.15)),
    PLOMB: ("wall", dict(color=(0.105, 0.115, 0.135), panel=(1.1, 6), joint=0.06, rough=0.45, metal=0.35, jitter=0.18, streak=0.5, stain=0.35, wear=0.3)),
    OR: ("wall", dict(color=(0.62, 0.36, 0.10), panel=(2, 2), joint=0.03, rough=0.32, metal=0.9, streak=0.4, stain=0.2, wear=0.4)),
    FENTES: ("wall", dict(color=(0.118, 0.122, 0.136), panel=(3.6, 2.0), joint=0.05, rough=0.72, streak=0.7, stain=0.5, windows=(1.8, 8.0, 0.75, 6.0, 1.0, 0.30, 4.5, CIERGE))),
    DALLE: ("deck", dict(color=(0.150, 0.152, 0.165), panel=(4, 4), wet=0.35, rough=0.55, joint=0.06, jitter=0.22, stain=0.35)),
    VITRAIL: ("glass", dict(color=(0.02, 0.012, 0.010), rough=0.18, cell=(0.9, 1.5), share=3.0, light=3.4, tints=ROSE, frame=(0.03, 0.03, 0.03), wave=0.05, rows=1.0)),
    VITRAIL2: ("glass", dict(color=(0.008, 0.012, 0.022), rough=0.18, cell=(0.9, 1.5), share=3.0, light=4.0, tints=AZUR, frame=(0.03, 0.03, 0.03), wave=0.05, rows=1.0)),
    LUEUR: ("neon", dict(color=(1.0, 0.50, 0.16), light=7.0, day=0.15)),
    FROID: ("neon", dict(color=(0.30, 0.58, 1.0), light=6.0, day=0.15)),
    BLANC: ("neon", dict(color=(1.0, 0.76, 0.48), light=11.0, day=0.12)),
    ROUGE: ("neon", dict(color=(1.0, 0.05, 0.02), light=20.0, day=0.5)),
    DEEP: ("wall", dict(color=(0.105, 0.108, 0.120), panel=(4, 2), streak=0.9, stain=0.6, windows=(5.0, 12.0, 1.4, 7.0, 2.0, 0.24, 6.0, CIERGE))),
    COQUE: ("wall", dict(color=(0.055, 0.06, 0.07), panel=(2, 2), joint=0.02, rough=0.3, metal=0.4)),
}
MATTERS.update({30: MATTERS[FENTES], 31: MATTERS[FENTES], 32: MATTERS[PIERRE], 33: MATTERS[FENTES], 34: MATTERS[DALLE], 35: MATTERS[DALLE], 36: MATTERS[CUIVRE], 37: MATTERS[SOMBRE],
                38: MATTERS[PLOMB], 39: MATTERS[DEEP], 40: MATTERS[COQUE], 41: MATTERS[LUEUR], 42: MATTERS[BLANC], 43: MATTERS[SOMBRE]})
STYLE = dict(numero=6, mur=PIERRE, fonds=(FENTES, FENTES), metal=OR)

DAY = dict(
    night=0.0, windows=0.14, sun=(-0.82, -0.40, 0.44), power=7.0, sunlight=(1.0, 0.82, 0.60), soft=1.0, fill=0.95,
    foot=(0.50, 0.55, 0.62), glow=(1.10, 0.95, 0.72), top=(0.14, 0.215, 0.33), cloud1=(0.30, 0.345, 0.41), cloud2=(1.15, 1.02, 0.84), cover=1.0, cloud=0.8, spread=3.0,
    haze=(1 / 3300, 280.0, 90.0), mist=(1 / 9000, 165.0, 30.0), deep=((0.014, 0.020, 0.032), (0.030, 0.020, 0.012)), lid=(0.050, 0.064, 0.084), well=(40.0, -520.0), lift=0.20,
    bloom=0.10, over=2.2, exposure=0.1, look="AgX - High Contrast")
NIGHT = dict(
    night=1.0, windows=1.0, sun=(0.35, 0.80, 0.42), power=0.55, sunlight=(0.55, 0.70, 1.0), soft=2.0, fill=3.0,
    foot=(0.050, 0.060, 0.085), glow=(0.200, 0.215, 0.260), top=(0.005, 0.009, 0.020), cloud1=(0.018, 0.024, 0.040), cloud2=(0.160, 0.180, 0.230), cover=1.0, cloud=0.8, spread=6.0,
    haze=(1 / 2700, 240.0, 90.0), mist=(1 / 8500, 165.0, 30.0), deep=((0.190, 0.072, 0.018), (0.020, 0.050, 0.110)), lid=(0.022, 0.024, 0.036), well=(-40.0, -680.0),
    quarters=((0.090, 0.054, 0.034), (0.034, 0.046, 0.080)), bloom=0.16, over=1.5, exposure=0.55, corner=0.4, look="AgX - High Contrast", streets=0.8)
DUSK = dict(
    night=1.0, windows=1.0, sun=(-0.92, 0.34, 0.16), power=2.8, sunlight=(1.0, 0.45, 0.20), soft=2.0, fill=1.25,
    foot=(0.250, 0.190, 0.215), glow=(1.35, 0.60, 0.25), top=(0.040, 0.065, 0.130), cloud1=(0.085, 0.085, 0.130), cloud2=(1.15, 0.46, 0.20), cover=1.0, cloud=0.8, spread=3.0,
    haze=(1 / 3000, 260.0, 90.0), mist=(1 / 8500, 165.0, 30.0), deep=((0.170, 0.066, 0.018), (0.020, 0.044, 0.090)), lid=(0.050, 0.044, 0.058), well=(-20.0, -600.0),
    bloom=0.13, over=1.9, exposure=0.35, corner=0.3, look="AgX - High Contrast", streets=0.6)
EARLY = dict(DUSK, sun=(-0.80, -0.42, 0.50), power=3.8, sunlight=(1.0, 0.62, 0.40), exposure=0.5)
MOODS = dict(nuit=NIGHT, jour=DAY, soir=DUSK, tantot=EARLY)


# ---- Words ----

def toit(k):
    """What a house is roofed with: green copper, or lead."""
    return PLOMB if k.seed % 5 in (2, 4) else CUIVRE


def ogive(w, h, n=6, x=0.0, y=0.0):
    """A pointed arch: from its foot, counter-clockwise from outside; h to the tip."""
    r = w * 1.15  # each side is struck from beyond the middle
    rise = math.sqrt(r * r - (r - w / 2) ** 2)
    a = math.atan2(rise, r - w / 2)
    right = [(x + w / 2 - r + r * math.cos(a * i / n), y + h - rise + r * math.sin(a * i / n)) for i in range(n + 1)]
    left = [(2 * x - p, q) for p, q in reversed(right[:-1])]
    return [(x - w / 2, y), (x + w / 2, y)] + right + left


def frame(k, inner, outer, z0, z1, mat, front=None):
    """What lies between two like outlines, drawn out from the wall."""
    n = len(inner)
    for i in range(1, n):
        j = (i + 1) % n
        if math.dist(outer[i], outer[j]) > 1e-3:
            q = [inner[i], outer[i], outer[j], inner[j]]
            if math.dist(q[0], q[3]) < 1e-3:
                q = q[:3]
            k.plate(q, z0, z1, mat, front or mat)


def lancet(k, x, w, y0, h, deep=1.2, glass=VITRAIL, bays=0, gable=True):
    """On a wall: a lancet. Splayed frame, mullions, smaller points in its head, an eye over them, a gable."""
    o = ogive(w, h, 6, x, y0)
    k.plate(o, -.2, .25, SOMBRE, glass)
    frame(k, o, ogive(w + 1.6, h + 1.5, 6, x, y0), -.2, deep + .5, PIERRE, CLAIRE)
    frame(k, ogive(w + 1.4, h + 1.3, 6, x, y0), ogive(w + 3.0, h + 3.0, 6, x, y0), -.2, deep * .5 + .2, PIERRE)
    bays = bays or max(2, round(w / 2.6))
    s = w / bays
    spring = y0 + h - w * 1.02
    for i in range(1, bays):
        k.box(x - w / 2 + i * s - .16, x - w / 2 + i * s + .16, y0, spring + s * .5, .1, deep * .8, CLAIRE)
    if h > w * 2:
        for i in range(bays):
            a = ogive(s - .2, s * 1.25, 3, x - w / 2 + (i + .5) * s, spring - s * .3)
            frame(k, a, ogive(s + .35, s * 1.25 + .4, 3, x - w / 2 + (i + .5) * s, spring - s * .3), .1, deep * .8, CLAIRE)
        for j in range(1, int((spring - y0) / 9)):
            k.box(x - w / 2, x + w / 2, y0 + 9 * j - .2, y0 + 9 * j + .2, .1, deep * .7, CLAIRE)
    if w > 5:
        eye(k, x, y0 + h - w * .47, w * .2, deep * .8, 6)
    if gable:
        t = y0 + h
        k.plate([(x - w * .5 - 1.4, t - w * .62), (x - w * .5 - .5, t - w * .62), (x, t + w * .55), (x, t + w * .55 + 1.7)], -.2, deep + .3, PIERRE, CLAIRE)
        k.plate([(x + w * .5 + .5, t - w * .62), (x + w * .5 + 1.4, t - w * .62), (x, t + w * .55 + 1.7), (x, t + w * .55)], -.2, deep + .3, PIERRE, CLAIRE)
        k.plate([(x - .35, t + w * .55 + 1.5), (x + .35, t + w * .55 + 1.5), (x, t + w * .55 + 5)], .1, .8, OR, OR)


def eye(k, x, y, r, out, n, glass=None):
    """A round window: its hoop and its spokes."""
    m = 20
    o, i = [(x + (r + .35) * math.cos(TAU * j / m), y + (r + .35) * math.sin(TAU * j / m)) for j in range(m)], [(x + r * .86 * math.cos(TAU * j / m), y + r * .86 * math.sin(TAU * j / m)) for j in range(m)]
    if glass:
        k.plate(o, -.2, .25, SOMBRE, glass)
    for j in range(m):
        q = (j + 1) % m
        k.plate([i[j], o[j], o[q], i[q]], .1, out, PIERRE, CLAIRE)
    for j in range(n):
        a = TAU * j / n + PI / n
        t = (-math.sin(a) * .16, math.cos(a) * .16)
        p, q = (x + r * .2 * math.cos(a), y + r * .2 * math.sin(a)), (x + r * .9 * math.cos(a), y + r * .9 * math.sin(a))
        k.plate([(p[0] - t[0], p[1] - t[1]), (q[0] - t[0], q[1] - t[1]), (q[0] + t[0], q[1] + t[1]), (p[0] + t[0], p[1] + t[1])], .1, out * .85, PIERRE, CLAIRE)


def pipe(k, x, y, r, z0, z1, head="point", mat=PIERRE, light=None, rings=0, turn=PI / 8, n=8):
    """A shaft of eight sides: its rings, its mouth, its head cut to a point (or aslant, or open)."""
    c = (x, y)
    k.lathe([(r, z0), (r, z1)], n, mat, c, top=DALLE, turn=turn, flags=(0,))
    for i in range(rings):
        z = lerp(max(z0, 20), z1, (i + 1) / (rings + 1))
        k.lathe([(r, z - .8), (r * 1.09 + .15, z), (r * 1.09 + .15, z + .5), (r, z + 1.0)], n, CLAIRE, c, turn=turn, flags=(0,))
    # A corbelled collar, then the head.
    k.lathe([(r, z1 - r * .9), (r * 1.16, z1 - r * .3), (r * 1.16, z1 + r * .1)], n, CLAIRE, c, top=DALLE, turn=turn, flags=(0,))
    if head == "point":
        h = r * 5.2
        k.lathe([(r * .98, z1), (r * .50, z1 + h * .46), (0, z1 + h)], n, toit(k), c, turn=turn, flags=(0,))
        k.lathe([(r * .06 + .08, z1 + h * .93), (r * .13 + .14, z1 + h * .97), (.03, z1 + h * 1.09)], 5, OR, c, flags=(0,))
    elif head == "open":
        # A lantern: eight props, light, its spire.
        for i in range(n):
            a = turn + TAU * i / n
            k.bar((x + r * .86 * math.cos(a), y + r * .86 * math.sin(a), z1), (x + r * .86 * math.cos(a), y + r * .86 * math.sin(a), z1 + r * 2.3), r * .17, r * .17, CLAIRE)
        k.lathe([(r * .42, z1), (r * .42, z1 + r * 2.2)], n, light or LUEUR, c, flags=(0,))
        k.lathe([(r * 1.08, z1 + r * 2.2), (r * 1.08, z1 + r * 2.5), (r * .92, z1 + r * 2.6), (r * .42, z1 + r * 5.0), (0, z1 + r * 8.6)], n, [CLAIRE, CLAIRE, toit(k)], c, turn=turn, flags=(0,))
        k.lathe([(r * .06 + .08, z1 + r * 8.2), (r * .13 + .14, z1 + r * 8.5), (.03, z1 + r * 9.4)], 5, OR, c, flags=(0,))
    else:
        # Cut like a quill.
        a = r * 1.0
        o = ring(x, y, a, n, turn)
        v = [(p[0], p[1], z1) for p in o] + [(p[0], p[1], z1 + .5 + (p[1] - y + a) * 1.6) for p in o]
        f = [(tuple(reversed(range(n))), mat, 0, None), (tuple(range(n, 2 * n)), light or SOMBRE, 0, None)] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), mat, 0, None) for i in range(n)]
        k.put(v, f)


def pinnacle(k, x, y, z, w, h):
    k.prism(square(x, y, w), z - .3, z + h * .42, PIERRE, CLAIRE, PIERRE)
    k.loft([(square(x, y, w * 1.2), z + h * .40), (square(x, y, w * 1.2), z + h * .46), (square(x, y, w * .2), z + h * .97), (square(x, y, w * .02), z + h)], [CLAIRE, CLAIRE, CLAIRE], CLAIRE, CLAIRE)


def flyer(k, a, b, rise, w=1.3, h=2.0, mat=PIERRE, rail=True):
    """A flying rib from a (low, outside) up to b, its back straight and raking, its belly a curve."""
    n = 7
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], math.sin(t * PI / 2)) + rise * math.sin(PI * t)))
    k.beam(pts, w, h, mat)
    if rail:
        k.bar((a[0], a[1], a[2] + h + rise * .8), (b[0], b[1], b[2] + h * .8), w * .8, h * .5, CLAIRE)
        for i in range(1, n):
            p = pts[i]
            t = i / n
            zz = lerp(a[2] + h + rise * .8, b[2] + h * .8, t)
            if zz - p[2] > 1.2:
                k.bar(p, (p[0], p[1], zz), w * .4, h * .3, CLAIRE)


def rank(k, a, b, n, r, z0, tops, heads=("point",), mat=PIERRE, rings=2, light=None):
    """A rank of pipes from a to b; tops: the curve of their heads, a function of 0 to 1."""
    for i in range(n):
        t = i / max(1, n - 1)
        pipe(k, lerp(a[0], b[0], t), lerp(a[1], b[1], t), r, z0, tops(t), heads[i % len(heads)], mat, light, rings)


def nave(k, x0, x1, y0, y1, z0, h, r, glass=VITRAIL):
    """A long hall under a steep copper roof, along y: walls of lancets between piers, a comb of gold on its ridge."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    top = z0 + h
    k.box(x0, x1, y0, y1, z0 - 1, top, PIERRE, DALLE)
    ridge = top + w * 1.05
    v = [(x, y, z) for y in (y0, y1) for x, z in ((x0 - .8, top - .3), (x1 + .8, top - .3), (cx, ridge))]
    k.put(v, [((0, 1, 2), PIERRE, 0, None), ((5, 4, 3), PIERRE, 0, None), ((1, 4, 5, 2), toit(k), 0, None), ((3, 0, 2, 5), toit(k), 0, None), ((0, 3, 4, 1), PIERRE, 0, None)])
    n = max(2, round((y1 - y0) / 7.5))
    for i in range(n + 1):
        y = lerp(y0, y1, i / n)
        # Ribs over the roof, piers down the walls, a point on each.
        for s, x in ((-1, x0), (1, x1)):
            k.box(x - 1.3 if s < 0 else x - .3, x + .3 if s < 0 else x + 1.3, y - .7, y + .7, z0 - 1, top + .5, PIERRE, CLAIRE)
            pinnacle(k, x + s * .6, y, top + .4, 1.5, 7)
            k.bar((x + s * .8, y, top - .2), (cx, y, ridge + .1), .7, .7, SOMBRE)
        k.lathe([(.28, ridge - .3), (.12, ridge + 1.6), (.3, ridge + 1.9), (.02, ridge + 3.0)], 5, OR, (cx, y), flags=(0,))
    k.box(cx - .25, cx + .25, y0, y1, ridge - .4, ridge + .35, OR)
    for q in ((x0, y1, x0, y0), (x1, y0, x1, y1)):
        with k.wall(q[:2], q[2:]):
            for i in range(n):
                l = (y1 - y0) / n
                lancet(k, l * (i + .5), l * .56, z0 + 1.0, h - 3.0, .7, glass, 2, False)
    # Dormers low on the roof.
    for i in range(n):
        y = lerp(y0, y1, (i + .5) / n)
        for s, x in ((-1, x0), (1, x1)):
            k.box(min(x - s * .5, x - s * 4), max(x - s * .5, x - s * 4), y - 1.1, y + 1.1, top, top + 3.0, toit(k) if i % 2 else PIERRE, toit(k))
            k.box(min(x - s * .3, x - s * .6), max(x - s * .3, x - s * .6), y - .7, y + .7, top + .8, top + 2.5, LUEUR if (i * 7 + s) % 3 else FROID)
    return ridge


def west(k, x, y, w, z0, h, turn, glass, r):
    """The end of a hall: one great lancet over a rose, ranks of pipes to each side, climbing away from it."""
    with k.at(x, y, 0, turn):
        k.box(-w / 2 - 1, w / 2 + 1, -1.6, 2, z0 - 1, z0 + h * .72, PIERRE, DALLE)
        with k.wall((-w / 2, -1.6), (w / 2, -1.6)):
            lancet(k, w / 2, w * .56, z0 + 1, h * .74, 1.8, glass, 4)
        for s in (-1, 1):
            for i in range(4):
                pipe(k, s * (w * .37 + i * 2.6), -1.4 + i * .5, 1.35, z0 - 1, z0 + h * (.60 + .13 * i), "point", CLAIRE if i % 2 else PIERRE, None, 3)


# ---- The megablock ----

def deeps(k, x0, x1, y0, y1, r, down=-1000.0, top=0.0):
    """The foundations: giant lancets one under another, piers without an end, galleries, candle light."""
    c = rect(x0, x1, y0, y1)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        n = 5
        with k.wall(a, b):
            for j in range(n + 1):
                with k.upright():
                    x = lerp(1.6, l - 1.6, j / n)
                    k.loft([(rect(x - 1.5, x + 1.5, -3.2, .3), down), (rect(x - 1.5, x + 1.5, -3.2, .3), top - 30), (rect(x - 1.2, x + 1.2, -2.4, .3), top - 26), (rect(x - 1.2, x + 1.2, -2.4, .3), top + 4), (rect(x - .9, x + .9, -.6, .3), top + 8)], PIERRE, CLAIRE, PIERRE)
            z = top
            while z > down:
                h = r.uniform(24, 34) * (1 - min(z, 0) / 500)
                z -= h + 5
                k.box(0, l, z + h + .5, z + h + 2.3, -.2, 2.6, CLAIRE if z > -100 else PIERRE, DALLE)
                for j in range(n):
                    x = lerp(1.6, l - 1.6, (j + .5) / n)
                    o = ogive(l / n - 6.5, h - 4, 4, x, z + 1)
                    lit = r.random()
                    k.plate(o, -.2, .3, SOMBRE, VITRAIL if lit < .22 else VITRAIL2 if lit < .34 else SOMBRE)
                    frame(k, o, ogive(l / n - 5.0, h - 2.6, 4, x, z + 1), -.2, 1.5, PIERRE)
                    if r.random() < .3:
                        k.box(x - 1.2, x + 1.2, z + .4, z + .8, .6, 1.6, LUEUR)


def chevet(k, p, s):
    """A block: two great halls that cross off the middle, a tower of pipes over the crossing, ranks of lesser
    pipes round the edge, and in one corner a cloister whose floor is missing."""
    r = random.Random(s * 19 + 5)
    h = p.get("haut", 64.0)
    e = 43.0
    glass, other = (VITRAIL, VITRAIL2) if s % 3 else (VITRAIL2, VITRAIL)
    cx, cy = r.uniform(-12, -4), r.uniform(2, 12)
    # The cloister: a hole in the south-east quarter.
    a0, a1, b0, b1 = cx + 21, e - 9, -e + 9, cy - 19
    for q in ((-e, a0, -e, e), (a1, e, -e, e), (a0, a1, -e, b0), (a0, a1, b1, e)):
        k.box(*q, ABYSS, h, DEEP, DALLE)
    deeps(k, -e, e, -e, e, r, top=14)
    c = rect(a0, a1, b0, b1)
    for i in range(4):
        a, b = c[(i + 1) % 4], c[i]
        l = math.dist(a, b)
        with k.wall(a, b):
            n = max(2, round(l / 5))
            z = h
            for j in range(7):
                t = 15 * (1 + j * .3)
                z -= t
                k.box(0, l, z + t - 1.6, z + t - .2, -.2, 2.2, CLAIRE, DALLE)
                for m in range(n):
                    x = l * (m + .5) / n
                    o = ogive(l / n - 1.6, t - 3.4, 4, x, z + .6)
                    k.plate(o, -.2, .3, SOMBRE, (glass if j % 2 == 0 else other) if r.random() < .75 else SOMBRE)
                    frame(k, o, ogive(l / n - .5, t - 2.4, 4, x, z + .6), -.2, 1.3, PIERRE, CLAIRE)
                k.box(.5, l - .5, z + t - 1.9, z + t - 1.6, 1.4, 2.0, LUEUR if j % 2 else FROID)
    # The outer walls: bays between piers that go on as pipes, a lancet to a bay, a gallery of light under the eaves.
    n = 6
    for i in range(4):
        a, b = rect(-e, e, -e, e)[i], rect(-e, e, -e, e)[(i + 1) % 4]
        with k.wall(a, b):
            l = 2 * e
            w = l / n
            for j in range(n):
                x = w * (j + .5)
                lancet(k, x, w - 6.4, 22, h - 31, 1.6, glass if (i + j + s) % 4 else other, 3, True)
                k.box(x - w / 2 + 2, x + w / 2 - 2, h - 5.6, h - 5.1, -.1, .5, LUEUR)
                k.box(x - w / 2, x + w / 2, h - 4.4, h - 2.6, -.2, 1.6, CLAIRE)
                k.box(x - w / 2, x + w / 2, h - 2.7, h + 1.6, .9, 1.4, PIERRE, CLAIRE)
                k.plate(ogive(w * .5, 9, 3, x, h - 1), .6, 1.5, PIERRE, CLAIRE)
        curve_ = r.choice((lambda t: 8 + 26 * t ** 2, lambda t: 8 + 26 * (1 - t) ** 2, lambda t: 8 + 22 * abs(2 * t - 1) ** 2, lambda t: 6 + 20 * math.sin(PI * t) ** 2))
        for j in range(n + 1):
            t = j / n
            x, y = lerp(a[0], b[0], t), lerp(a[1], b[1], t)
            out = {0: (0, -1), 1: (1, 0), 2: (0, 1), 3: (-1, 0)}[i]
            u = curve_(t)
            pipe(k, x + out[0] * 1.6, y + out[1] * 1.6, 1.9 if j not in (0, n) else 2.6, -26, h + u * (.7 if j % 2 else 1.0), "open" if j == n else "point", CLAIRE if j % 2 else PIERRE, FROID if s % 2 else LUEUR, 4)
    # The halls and their crossing.
    ht = p.get("nef", r.uniform(26, 34))
    wide = 19.0
    nave(k, cx - wide / 2, cx + wide / 2, -e + 3, e - 2, h, ht, r, glass)
    for sx, x0, x1 in ((-1, -e + 2, cx - wide / 2), (1, cx + wide / 2, e - 2)):
        k.box(x0, x1, cy - 7.5, cy + 7.5, h - 1, h + ht * .74, PIERRE, DALLE)
        t = h + ht * .74
        v = [(x, y, z) for x in (x0, x1) for y, z in ((cy - 8.2, t - .3), (cy + 8.2, t - .3), (cy, t + 16))]
        k.put(v, [((2, 1, 0), PIERRE, 0, None), ((3, 4, 5), PIERRE, 0, None), ((0, 3, 5, 2), toit(k), 0, None), ((1, 2, 5, 4), toit(k), 0, None), ((0, 1, 4, 3), PIERRE, 0, None)])
        k.box(x0, x1, cy - .25, cy + .25, t + 15.7, t + 16.4, OR)
        m = max(1, round((x1 - x0) / 7.5))
        for y, (u, v_) in ((cy - 7.5, (x0, x1)), (cy + 7.5, (x1, x0))):
            with k.wall((u, y), (v_, y)):
                for j in range(m):
                    lancet(k, abs(x1 - x0) * (j + .5) / m, 4.2, h + 1, ht * .74 - 3, .7, other, 2, False)
            for j in range(m + 1):
                pinnacle(k, lerp(x0, x1, j / m), y + (-.6 if y < cy else .6), h, 1.6, ht * .74 + 7)
    west(k, cx, -e + 2.4, wide + 3, h, ht + 22, 0, glass, r)
    west(k, cx, e - 1.4, wide + 3, h, ht + 14, PI, glass, r)
    west(k, e - 1.4, cy, 16, h, ht + 8, PI / 2, other, r)
    west(k, -e + 1.4, cy, 16, h, ht + 8, -PI / 2, other, r)
    # The tower of the crossing: pipes in two rings, higher and higher to the middle.
    up = p.get("tour", r.uniform(66, 104))
    for q, R, hh in ((8, 9.6, .52), (8, 6.2, .76)):
        for i in range(q):
            a = TAU * (i + .5 * (q == 8 and R > 8)) / q
            pipe(k, cx + R * math.cos(a), cy + R * math.sin(a), 2.5 if R > 8 else 2.3, h + ht * .6, h + ht * .6 + (up - ht * .6) * hh * (1 if i % 2 else .9), "point", CLAIRE if i % 2 else PIERRE, None, 3)
    pipe(k, cx, cy, 4.6, h + ht * .6, h + up * .92, "open", PIERRE, BLANC, 5)
    # Ribs from the outer pipes to the wall of the nave.
    for i in range(5):
        y = -e + 11 + i * 13.5
        if abs(y - cy) < 10:
            continue
        flyer(k, (-e - 1.4, y, h + 2), (cx - wide / 2 - .4, y, h + ht * .66), 5)
        if y > b1 + 2 or y < b0:
            flyer(k, (e + 1.4, y, h + 2), (cx + wide / 2 + .4, y, h + ht * .66), 5)
        else:
            flyer(k, (a0 - 1, y, h + 1), (cx + wide / 2 + .4, y, h + ht * .72), 1.5)
    # Low chapels in the corners that are left.
    for x0, x1, y0, y1 in ((-e + 4, cx - wide / 2 - 5, cy + 12, e - 5), (a0 + 3, e - 5, cy + 12, e - 5), (-e + 4, cx - wide / 2 - 5, -e + 5, cy - 13)):
        if x1 - x0 < 6 or y1 - y0 < 6:
            continue
        m, q = max(1, round((x1 - x0) / 10)), max(1, round((y1 - y0) / 10))
        for i in range(m):
            for j in range(q):
                x, y, R = lerp(x0, x1, (i + .5) / m), lerp(y0, y1, (j + .5) / q), 3.8
                k.lathe([(R, h - .5), (R, h + 5), (R * 1.1, h + 5.6), (R * .9, h + 6), (R * .3, h + 12), (0, h + 17)], 8, [FENTES, CLAIRE, CLAIRE, PLOMB if (i + j) % 2 else CUIVRE], (x, y), turn=PI / 8, flags=(0,))
    k.box(a0 - .5, a1 + .5, b0 - .6, b0, h, h + 1.5, CLAIRE)
    k.box(a0 - .5, a1 + .5, b1, b1 + .6, h, h + 1.5, CLAIRE)
    k.box(a1, a1 + .6, b0, b1, h, h + 1.5, CLAIRE)


# ---- Towers ----

def jeu(k, p, s):
    """The great organ: ranks of pipes on three lobes, the heads of each rank on one curve, all of them climbing
    to a sheaf of three spires; on each face, from the roofs to half its height, one lancet."""
    r = random.Random(s * 7 + 9)
    t = p.get("haut", 640.0)
    glass, other = (VITRAIL, VITRAIL2) if s % 2 == 0 else (VITRAIL2, VITRAIL)
    k.lathe([(46, ABYSS), (46, 62), (40, 70), (36, 78)], 12, [DEEP, CLAIRE, DEEP], top=DALLE, flags=(0,))
    k.lathe([(27, 40), (27, t * .52), (18, t * .56), (18, t * .70), (8, t * .74), (8, t * .87)], 12, [SOMBRE, CLAIRE, SOMBRE, CLAIRE, SOMBRE], top=DALLE, flags=(0,))
    # Three faces with a lancet, three sheaves between.
    for f in range(3):
        a = -PI / 2 + .35 + f * TAU / 3
        x, y = math.cos(a), math.sin(a)
        # (On a wall across the way of the face.)
        for z0, h, w, d, g in ((82, t * .40, 24, 29.5, glass), (t * .575, t * .15, 13, 21.5, other), (t * .785, t * .09, 8, 13, glass)):
            u, v = (x * d - y * -w / 2 * 1.5, y * d + x * -w / 2 * 1.5), (x * d - y * w / 2 * 1.5, y * d + x * w / 2 * 1.5)
            k.put([(u[0], u[1], z0 - 6), (v[0], v[1], z0 - 6), (0, 0, z0 - 6), (u[0], u[1], z0 + h - w * .3), (v[0], v[1], z0 + h - w * .3), (0, 0, z0 + h - w * .3)],
                  [((2, 1, 0), PIERRE, 0, None), ((3, 4, 5), DALLE, 0, None), ((0, 1, 4, 3), FENTES, 0, None), ((1, 2, 5, 4), FENTES, 0, None), ((2, 0, 3, 5), FENTES, 0, None)])
            with k.wall(u, v):
                lancet(k, w * .75, w, z0, h, 2.2, g, 5 if w > 20 else 3)
                if w > 20:
                    eye(k, w * .75, z0 + h - w * .47, w * .27, 2.6, 12, other)
        # Its own rank of small pipes, to each side of the glass, falling away.
        for q in (-1, 1):
            for i in range(5):
                b = a + q * (.50 + i * .115)
                R = 32.5 - i * .5
                pipe(k, R * math.cos(b), R * math.sin(b), 2.3, 50, t * (.40 + .035 * i), "point", CLAIRE if i % 2 else PIERRE, None, 6)
        # The sheaf: from the outside to the heart, higher and higher.
        b = a + PI / 3
        for i, (R, off, rr, top) in enumerate(((37, 0, 4.2, .36), (33.5, -.17, 3.4, .455), (33.5, .17, 3.4, .43), (29, 0, 4.4, .56), (25, -.24, 3.4, .63), (25, .24, 3.4, .60), (20.5, 0, 4.2, .71), (15.5, -.3, 3.0, .79), (15.5, .3, 3.0, .765))):
            pipe(k, R * math.cos(b + off), R * math.sin(b + off), rr, 40, t * top * r.uniform(.985, 1.015), "open" if i in (0, 3, 6) else "point", (PIERRE, CLAIRE, CLAIRE, PIERRE, CLAIRE, CLAIRE, PIERRE, CLAIRE, CLAIRE)[i], LUEUR if f != 1 else FROID, 8)
        # Great ribs outside, from pylons in the crust.
        x, y = math.cos(b), math.sin(b)
        pipe(k, x * 54, y * 54, 4.4, ABYSS, 128, "point", PIERRE, None, 5)
        flyer(k, (x * 54, y * 54, 104), (x * 39, y * 39, t * .30), 22, 2.6, 5)
        flyer(k, (x * 54, y * 54, 80), (x * 39, y * 39, t * .20), 12, 2.2, 4, rail=False)
    # The heart itself is a rank, all round, higher than what hides it.
    for R, n, rr, z0, a, b in ((21, 14, 3.1, .44, .60, .735), (13.5, 11, 2.7, .66, .78, .885)):
        for i in range(n):
            q = TAU * i / n
            pipe(k, R * math.cos(q), R * math.sin(q), rr, t * z0, t * lerp(a, b, .5 + .5 * math.cos(3 * q + .4)), "point", CLAIRE if i % 2 else PIERRE, None, 4)
    # Belts of tracery and light.
    for z, R in ((t * .52, 28),):
        k.lathe([(R, z - 2), (R + 2.2, z), (R + 2.2, z + 1.2), (R, z + 1.4)], 12, CLAIRE, flags=(0,))
        k.lathe([(R + 1.0, z - 1.6), (R + 2.35, z - .1), (R + 1.0, z)], 12, LUEUR, flags=(0,))
    # The sheaf of three.
    pipe(k, 2, -1, 7.0, t * .8, t * .875, "open", CLAIRE, BLANC, 2)
    pipe(k, -8.5, 5, 4.2, t * .74, t * .84, "open", PIERRE, LUEUR, 2)
    pipe(k, 8, 8, 3.6, t * .74, t * .80, "open", PIERRE, LUEUR, 2)
    k.mast(2, -1, t * .875 + 63, .6, 34, 6)


def fleche(k, p, s):
    """A spire one sees through: eight ribs drawn together over a lantern as high as a house, on a square foot
    with a pipe at each corner."""
    r = random.Random(s)
    t = p.get("haut", 440.0)
    k.box(-30, 30, -30, 30, ABYSS, 74, DEEP, DALLE)
    deeps(k, -30, 30, -30, 30, r, top=66)
    k.box(-22, 22, -22, 22, 70, t * .42, FENTES, DALLE)
    for i in range(4):
        a, b = rect(-22, 22, -22, 22)[i], rect(-22, 22, -22, 22)[(i + 1) % 4]
        with k.wall(a, b):
            lancet(k, 12.5, 14, 80, t * .26, 1.8, VITRAIL if s % 2 else VITRAIL2, 3)
            lancet(k, 31.5, 14, 80, t * .26, 1.8, VITRAIL if s % 2 else VITRAIL2, 3)
            for j in range(3):
                x = 22 * j
                k.box(x - 1.6, x + 1.6, 60, t * .42, -.3, 2.6, PIERRE)
        for q, (R, h) in enumerate(((22.5, .50), (29, .33))):
            sx, sy = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i]
            pipe(k, sx * R, sy * R, 4.0 - q * .6, 60, t * h, "open" if q == 0 else "point", CLAIRE, LUEUR, 6)
        flyer(k, (((-1, 1, 1, -1)[i]) * 29, ((-1, -1, 1, 1)[i]) * 29, t * .31), (((-1, 1, 1, -1)[i]) * 23, ((-1, -1, 1, 1)[i]) * 23, t * .39), 3)
    z0 = t * .42
    way = lambda q: 19.5 * (1 - q) ** 1.35 + .7
    for i in range(8):
        a = PI / 8 + TAU * i / 8
        k.beam([(way(q / 14) * math.cos(a), way(q / 14) * math.sin(a), lerp(z0, t, q / 14)) for q in range(15)], 1.7, [2.4 - 1.5 * q / 14 for q in range(15)], CLAIRE, (-math.sin(a), math.cos(a), 0))
        for q in range(1, 13):
            R = way(q / 14) + 1.4
            k.box(R * math.cos(a) - .5, R * math.cos(a) + .5, R * math.sin(a) - .5, R * math.sin(a) + .5, lerp(z0, t, q / 14), lerp(z0, t, q / 14) + 2.4, OR if q % 3 == 0 else CLAIRE)
    for q in range(1, 13):
        R, z = way(q / 14), lerp(z0, t, q / 14)
        k.hoop([(R - .8, z), (R + .5, z), (R + .5, z + 1.4), (R - .8, z + 1.4)], 8, CLAIRE, a=None)
    k.lathe([(9, z0 - 1), (8, z0 + 46), (3.0, z0 + t * .30), (0, t * .9)], 8, [BLANC if s % 2 else LUEUR, VITRAIL, VITRAIL], turn=PI / 8, flags=(0,))
    k.lathe([(.5, t - 2), (1.5, t + 2), (.1, t + 14)], 6, OR, flags=(0,))


def porte(k, p, s):
    """Two sheaves of pipes, unequal, and between them the highest pointed arch of the city, a hall in its spandrel."""
    r = random.Random(s * 3)
    t = p.get("haut", 420.0)
    for sx, h in ((-1, t), (1, t * .82)):
        X = sx * 44
        k.lathe([(25, ABYSS), (25, 60), (21, 72)], 10, [DEEP, CLAIRE], (X, 0), DALLE, flags=(0,))
        k.lathe([(15, 60), (13, h * .8)], 10, FENTES, (X, 0), DALLE, flags=(0,))
        for R, n, rr, top in ((19.5, 10, 3.2, .60), (14.5, 9, 3.2, .80), (8, 5, 3.4, .92)):
            for i in range(n):
                a = TAU * i / n + .2
                e = 1 + .16 * math.cos(a) * -sx
                pipe(k, X + R * math.cos(a), R * math.sin(a), rr, 50, h * top * e * r.uniform(.97, 1.02), "point" if (i + n) % 3 else "open", CLAIRE if i % 2 else PIERRE, LUEUR, 6)
        pipe(k, X, 0, 5.6, h * .7, h * .9, "open", PIERRE, BLANC, 2)
    n = 10
    for y in (-8, 0, 8):
        pts = [(q[0], y, q[1]) for q in ogive(62, t * .62, n)[2:]]
        k.beam(pts, 3.0, 5.0, CLAIRE if y else SOMBRE, (0, 1, 0))
    o = ogive(66, t * .64, n)[2:]
    for i in range(len(o) - 1):
        (a, b), (c, d) = o[i], o[i + 1]
        hi = t * .70
        k.put([(a, -6, b), (c, -6, d), (c, -6, hi), (a, -6, hi), (a, 6, b), (c, 6, d), (c, 6, hi), (a, 6, hi)],
              [((0, 1, 2, 3), FENTES, 0, None), ((7, 6, 5, 4), FENTES, 0, None), ((0, 4, 5, 1), PIERRE, 0, None), ((3, 2, 6, 7), DALLE, 0, None), ((1, 5, 6, 2), PIERRE, 0, None), ((4, 0, 3, 7), PIERRE, 0, None)])
    for i in range(9):
        pipe(k, lerp(-29, 29, i / 8), -7, 2.4, t * .66, t * (.74 + .05 * abs(i - 4) / 4), "point", CLAIRE if i % 2 else PIERRE, None, 1)
        pipe(k, lerp(-29, 29, i / 8), 7, 2.4, t * .66, t * (.74 + .05 * abs(i - 4) / 4), "point", CLAIRE if i % 2 else PIERRE, None, 1)
    with k.wall((-30, -6.2), (30, -6.2)):
        eye(k, 30, t * .672, 5.4, 1.6, 10, VITRAIL)


def campanile(k, p, s):
    """A middling sheaf that stands among the blocks."""
    r = random.Random(s * 23)
    t = p.get("haut", 190.0)
    k.box(-22, 22, -22, 22, ABYSS, 64, DEEP, DALLE)
    deeps(k, -22, 22, -22, 22, r, top=56)
    k.box(-13, 13, -13, 13, 60, t * .8, FENTES, DALLE)
    for i in range(4):
        a, b = rect(-13, 13, -13, 13)[i], rect(-13, 13, -13, 13)[(i + 1) % 4]
        with k.wall(a, b):
            lancet(k, 13, 11, 70, t * .42, 1.6, VITRAIL if (i + s) % 2 else VITRAIL2, 3)
        q = i * PI / 2 + PI / 4
        for R, off, rr, top in ((18, 0, 3.4, .92), (20, .32, 2.4, .72), (20, -.32, 2.4, .62), (23.5, 0, 2.6, .50)):
            pipe(k, R * math.cos(q + off), R * math.sin(q + off), rr, 50, t * top * (1 - .07 * ((i * 3 + s) % 4)), "open" if R == 18 and (i + s) % 2 else "point", CLAIRE if off else PIERRE, LUEUR, 4)
    pipe(k, 0, 0, 6, t * .78, t, "open", PIERRE, BLANC if s % 2 else FROID, 1)


# ---- Between ----

def pont(k, p, s):
    """Over the canyon: a pointed span with its walk, or two ribs that lean on each other."""
    l = p.get("long", 42.0)
    if s % 2:
        k.box(-l / 2, l / 2, -2.4, 2.4, 0, 1.0, CLAIRE, DALLE)
        for q in (-2.4, 2.4):
            k.box(-l / 2, l / 2, q - .2, q + .2, .9, 2.1, PIERRE)
            k.beam([(-l / 2, q * .8, -13), (-l * .3, q * .8, -5.5), (0, q * .8, -.6), (l * .3, q * .8, -5.5), (l / 2, q * .8, -13)], .9, 1.5, PIERRE, (0, 1, 0))
            for i in range(5):
                pinnacle(k, lerp(-l * .45, l * .45, i / 4), q, 1.8, .7, 4)
        k.box(-l * .44, l * .44, -2.75, -2.6, .1, .5, LUEUR)
    else:
        flyer(k, (-l / 2, 0, -4), (0, 0, 9), 3, 1.6, 2.4, rail=False)
        flyer(k, (l / 2, 0, -4), (0, 0, 9), 3, 1.6, 2.4, rail=False)
        pinnacle(k, 0, 0, 9, 1.8, 9)


def nef(k, p, s):
    """What flies: a black dart, a lamp ahead and one behind."""
    k.loft([([(-4.4, 0), (-3, -1.1), (3.2, -.7), (4.8, 0), (3.2, .7), (-3, 1.1)], .4), ([(-4.8, 0), (-3, -1.6), (3, -1.0), (5.6, 0), (3, 1.0), (-3, 1.6)], 1.0), ([(-4, 0), (-2.6, -.7), (.6, -.5), (1.6, 0), (.6, .5), (-2.6, .7)], 1.9)], COQUE, COQUE, COQUE)
    k.box(4.4, 5.2, -.4, .4, .7, 1.1, BLANC)
    k.box(-4.7, -4.2, -.8, .8, .9, 1.3, ROUGE)


# ---- Views ----

PAS = 126.0
NEFS = (0,)
GLOWS = ((1.0, 0.52, 0.18), (1.0, 0.62, 0.30), (0.30, 0.50, 1.0), (1.0, 0.36, 0.10))


def vue_bloc(st):
    r = random.Random(6)
    st.lay(st.piece("chevet", 1, tour=92.0), 0, 0, 10)
    blocks = [st.piece("chevet", i) for i in (0, 2, 3)]
    low = lambda i, j: -150 if j < 2 else -84 if j < 3 else -40
    st.city(r, blocks, 11, {c: (lambda x, y: None) for c in ((0, 0), (-1, -1), (0, -1), (1, -1), (-1, 0), (-2, -1), (-1, -2), (0, -2), (-2, 0), (-2, -2), (1, -2))}, lambda x, y: y > -300 and abs(x) < 700, low=low)
    st.lanes(r, [((-PAS / 2, -200), (-PAS / 2, 900)), ((-400, -PAS / 2), (400, -PAS / 2))], (-120, -60, 20, 50), 26)
    st.streets(r, [(i - 0.5) * PAS for i in range(-2, 4)], [(j - 0.5) * PAS for j in range(-1, 6)], (-50, 10), 0.35)
    st.look((-140, -214, 292), (2, 0, 72), 37)


def fond(st, r):
    st.lay(st.piece("jeu", 0), 0, 0)
    blocks = [st.piece("chevet", i) for i in range(6)]
    keep = {(0, 0): lambda x, y: None, (5, 6): lambda x, y: st.lay(st.piece("fleche", 1), x, y), (-4, 7): lambda x, y: st.lay(st.piece("porte", 0), x, y, 0, .2)}
    for i in range(16):
        q = r.choice((("jeu", 1), ("fleche", 0), ("porte", 0), ("fleche", 1)))
        keep[r.randrange(-15, 16), r.randrange(10, 26)] = lambda x, y, q=q: st.lay(st.piece(*q), x, y, r.uniform(-60, 30), r.uniform(-.5, .5))
    st.city(r, blocks, 28, keep, lambda x, y: y > -560 and abs(x) < 640 + (y + 500) * 1.0, [st.piece("campanile", 0), st.piece("campanile", 1, haut=160.0)], .07)
    st.lanes(r, [((-PAS / 2, -500), (-PAS / 2, 2200)), ((PAS / 2, -500), (PAS / 2, 2200)), ((-900, 190), (900, 190))], (60, 130, 240), 24)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 6)], [(j - 0.5) * PAS for j in range(-4, 8)], (-20, 60))
    for z in (110, 210, 320):
        st.glow((-30, -58, z), 3e5, GLOWS[0])


def vue_tour(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-250, -800, 225), (0, 0, 352), 39)


def vue_couronne(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-100, -190, 500), (0, 0, 545), 34)


def district(st):
    r = random.Random(33)
    blocks = [st.piece("chevet", i) for i in range(8)]
    none = lambda x, y: None
    hero = {(3, 8): lambda x, y: st.lay(st.piece("jeu", 0), x, y), (0, 9): lambda x, y: st.lay(st.piece("fleche", 1), x, y), (7, 9): lambda x, y: st.lay(st.piece("porte", 0), x, y, 0, -.35),
            (0, 2): none, (1, 2): none, (0, 3): none, (1, 3): none, (0, 1): none, (-1, 0): lambda x, y: st.lay(st.piece("chevet", 5), x, y, -60)}
    for i in range(24):
        q = r.choice((("jeu", 1), ("fleche", 0), ("porte", 0), ("fleche", 1), ("jeu", 0)))
        hero[r.randrange(-12, 26), r.randrange(12, 32)] = lambda x, y, q=q: st.lay(st.piece(*q), x, y, r.uniform(-60, 30), r.uniform(-.6, .6))
    st.look(EYE, AIM, 23)
    st.city(r, blocks, 34, hero, lambda x, y: y > -200 and -460 - y * .6 < x < 500 + y * 1.3, [st.piece("campanile", i, haut=h) for i, h in enumerate((190.0, 230.0, 160.0))], .1)
    st.lanes(r, [((-PAS / 2, -100), (-PAS / 2, 3600)), ((PAS * 1.5, -100), (PAS * 1.5, 3600)), ((PAS * 0.5, -100), (PAS * 0.5, 2600))], (30, 64, 110), 30)
    st.lanes(r, [((PAS * 0.35, 100), (PAS * 0.35, 600)), ((-600, PAS * 2.5), (900, PAS * 2.5))], (-220, -130, -60, 20, 130), 30)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 12)], [(j - 0.5) * PAS for j in range(0, 14)], (-30, 60))


EYE, AIM = (-104.0, -110.0, 208.0), (170.0, 520.0, 172.0)
VIEWS = dict(bloc=("tantot", vue_bloc), tour=("soir", vue_tour, (10, 10)), couronne=("soir", vue_couronne, (6, 10)), jour=("jour", district), nuit=("nuit", district))
