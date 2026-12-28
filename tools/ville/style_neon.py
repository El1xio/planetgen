"""Style 2, "neon": the racks. Nothing here was finished, it was filled: dark pylons come up from the deep,
trays of dwellings are hung between them, each further out than the last, so that the city is wider above than
below and hangs over its own streets. What people added is what one sees: closed balconies, awnings, tanks, huts on
the roofs, signs hung out on blades. Over it stand the sheer black slabs of those who own it, with one line of light."""
import math
import random
import kit
from kit import PI, TAU, curve, facet, grown, lerp, rect, ring, soft, square
from vitrine import ABYSS

(CONC, STEEL, TEAL, RUST, CREAM, FLAT, LOGGIA, MONO, WET, CLOTH, MAG, CYAN, ACID, WARM, G_MAG, G_CYAN, G_ACID, G_RED, SCREEN, SCREEN2, DEEP, PLUM, GROW, HULL2, WHITE, RED, FLAQUES) = range(50, 77)
kit.TILE.update({m: 16 for m in range(50, 100)})
kit.STOREYS.update({FLAT, LOGGIA, MONO, DEEP})

GRIME, WORN, STAIN = (0.018, 0.016, 0.016), (0.42, 0.40, 0.38), (0.09, 0.055, 0.035)
HOME = ((0.0, (1.0, 0.62, 0.30)), (0.42, (1.0, 0.80, 0.55)), (0.66, (0.62, 0.85, 1.0)), (0.80, (1.0, 0.28, 0.55)), (0.9, (0.25, 0.9, 0.85)))
SHOPS = ((0.0, (1.0, 0.70, 0.38)), (0.45, (1.0, 0.45, 0.22)), (0.62, (0.4, 0.95, 1.0)), (0.8, (1.0, 0.25, 0.6)))

MATTERS = {
    CONC: ("wall", dict(color=(0.235, 0.225, 0.215), panel=(7, 4), rough=0.6)),
    STEEL: ("wall", dict(color=(0.085, 0.088, 0.100), panel=(3.5, 8), rough=0.42, metal=0.35, stain=0.3)),
    TEAL: ("wall", dict(color=(0.045, 0.235, 0.245), panel=(2.6, 1.6), joint=0.05, rough=0.5, jitter=0.25, stain=0.55)),
    RUST: ("wall", dict(color=(0.50, 0.150, 0.045), panel=(2.6, 1.6), joint=0.05, rough=0.55, jitter=0.25, stain=0.55)),
    CREAM: ("wall", dict(color=(0.52, 0.47, 0.38), panel=(2.6, 1.6), joint=0.05, rough=0.55, jitter=0.2, stain=0.6)),
    PLUM: ("wall", dict(color=(0.30, 0.055, 0.12), panel=(2.6, 1.6), joint=0.05, rough=0.5, jitter=0.25, stain=0.5)),
    CLOTH: ("wall", dict(color=(0.42, 0.05, 0.10), panel=(1.2, 9), joint=0.03, rough=0.8, jitter=0.35, stain=0.5, wear=0.0)),
    FLAT: ("wall", dict(color=(0.215, 0.205, 0.200), panel=(6.8, 4), windows=(3.4, 4.0, 2.2, 2.1, 0.95, 0.30, 3.6, HOME))),
    LOGGIA: ("wall", dict(color=(0.13, 0.13, 0.135), panel=(3.0, 4), windows=(3.0, 4.0, 2.7, 2.9, 0.5, 0.42, 5.0, SHOPS))),
    MONO: ("glass", dict(color=(0.008, 0.010, 0.014), rough=0.06, cell=(3.0, 4.2), share=0.075, rows=0.95, light=1.3, tints=((0.0, (0.75, 0.88, 1.0)), (0.7, (1.0, 0.82, 0.6))))),
    WET: ("deck", dict(color=(0.105, 0.105, 0.112), wet=0.8)),
    FLAQUES: ("deck", dict(color=(0.085, 0.085, 0.092), panel=(3, 3), joint=0.04, wet=0.42, rough=0.32)),
    MAG: ("neon", dict(color=(1.0, 0.03, 0.38), light=15.0)),
    CYAN: ("neon", dict(color=(0.03, 0.75, 1.0), light=12.0)),
    ACID: ("neon", dict(color=(1.0, 0.62, 0.02), light=12.0)),
    RED: ("neon", dict(color=(1.0, 0.06, 0.02), light=14.0)),
    WARM: ("neon", dict(color=(1.0, 0.55, 0.22), light=9.0)),
    WHITE: ("neon", dict(color=(0.75, 0.9, 1.0), light=12.0)),
    G_MAG: ("glyphs", dict(color=(1.0, 0.04, 0.42), ground=(0.030, 0.0, 0.018))),
    G_CYAN: ("glyphs", dict(color=(0.04, 0.8, 1.0), ground=(0.0, 0.014, 0.028))),
    G_ACID: ("glyphs", dict(color=(1.0, 0.75, 0.03), ground=(0.02, 0.010, 0.0))),
    G_RED: ("glyphs", dict(color=(1.0, 0.09, 0.03), ground=(0.02, 0.002, 0.0))),
    SCREEN: ("screen", dict(tones=((0.05, 0.0, 0.16), (1.0, 0.02, 0.26), (0.03, 0.62, 1.0)), light=3.2)),
    SCREEN2: ("screen", dict(tones=((0.16, 0.01, 0.03), (1.0, 0.33, 0.0), (0.02, 0.30, 0.36)), light=3.0)),
    DEEP: ("wall", dict(color=(0.20, 0.19, 0.185), panel=(9, 6), streak=0.9, windows=(4.5, 6.0, 1.9, 2.0, 1.4, 0.20, 5.0, HOME))),
    GROW: ("glass", dict(color=(0.03, 0.01, 0.03), rough=0.2, cell=(1.5, 1.5), share=1.5, light=2.6, tints=((0.0, (1.0, 0.12, 0.75)), (0.6, (0.75, 0.10, 1.0))))),
    HULL2: ("wall", dict(color=(0.20, 0.20, 0.22), panel=(1.5, 1.5), joint=0.02, rough=0.3, metal=0.4)),
}
# (The words of grammaire.py use the city's own matters.)
MATTERS.update({30: MATTERS[FLAT], 31: MATTERS[FLAT], 32: MATTERS[CONC], 33: MATTERS[LOGGIA], 34: MATTERS[WET], 35: MATTERS[WET], 36: MATTERS[CREAM], 37: MATTERS[STEEL],
                38: ("wall", dict(color=(0.10, 0.10, 0.105), panel=(1.2, 0.5), joint=0.10, rough=0.5, metal=0.4)), 39: MATTERS[DEEP], 40: MATTERS[HULL2], 41: MATTERS[WARM], 42: MATTERS[WHITE], 43: MATTERS[MONO]})
STYLE = dict(numero=2, mur=CONC, fonds=(LOGGIA, FLAT), metal=STEEL)
PAINTS = (TEAL, RUST, CREAM, PLUM, STEEL, CONC)
SIGNS, TUBES = (G_MAG, G_CYAN, G_ACID, G_RED), (MAG, CYAN, ACID, RED)

NIGHT = dict(
    night=1.0, windows=1.0, sun=(-0.5, -0.6, 0.62), power=0.22, sunlight=(0.42, 0.60, 1.0), soft=14.0, fill=4.5,
    foot=(0.060, 0.034, 0.066), glow=(0.105, 0.040, 0.075), top=(0.004, 0.008, 0.022), cloud1=(0.018, 0.015, 0.034), cloud2=(0.120, 0.045, 0.070), cover=1.0, cloud=0.9, spread=2.0,
    haze=(1 / 2900, 240.0, 90.0), mist=(1 / 9000, 165.0, 30.0), deep=((0.170, 0.030, 0.075), (0.020, 0.105, 0.135)), lid=(0.030, 0.016, 0.042), well=(-40.0, -700.0),
    quarters=((0.105, 0.028, 0.072), (0.022, 0.058, 0.090)), bloom=0.16, over=1.6, exposure=0.65, corner=0.4, look="AgX - High Contrast", streets=1.0)
DAY = dict(
    night=0.0, windows=0.20, sun=(-0.86, -0.36, 0.50), power=9.0, sunlight=(1.0, 0.76, 0.50), soft=0.9, fill=0.9,
    foot=(0.62, 0.60, 0.50), glow=(1.15, 0.90, 0.56), top=(0.12, 0.27, 0.36), cloud1=(0.36, 0.41, 0.41), cloud2=(1.15, 0.98, 0.76), cover=1.0, cloud=0.9, spread=3.0,
    haze=(1 / 3900, 300.0, 90.0), mist=(1 / 9000, 165.0, 30.0), deep=((0.010, 0.017, 0.022), (0.035, 0.016, 0.014)), lid=(0.050, 0.068, 0.076), well=(40.0, -520.0), lift=0.20,
    bloom=0.08, over=2.5, exposure=0.1, look="AgX - High Contrast")
DUSK = dict(
    night=1.0, windows=1.0, sun=(-0.90, 0.30, 0.20), power=2.6, sunlight=(1.0, 0.42, 0.20), soft=2.0, fill=1.25,
    foot=(0.26, 0.155, 0.185), glow=(1.25, 0.46, 0.17), top=(0.030, 0.060, 0.125), cloud1=(0.080, 0.075, 0.125), cloud2=(1.0, 0.33, 0.16), cover=1.0, cloud=0.8, spread=3.0,
    haze=(1 / 3400, 260.0, 90.0), mist=(1 / 9000, 165.0, 30.0), deep=((0.150, 0.030, 0.070), (0.018, 0.085, 0.115)), lid=(0.050, 0.034, 0.062), well=(-20.0, -600.0),
    bloom=0.13, over=2.0, exposure=0.35, corner=0.3, look="AgX - High Contrast", streets=0.7)
# (The sun still high enough to reach into the streets.)
EARLY = dict(DUSK, sun=(-0.80, -0.42, 0.52), power=3.4, sunlight=(1.0, 0.56, 0.34), exposure=0.5)
MOODS = dict(nuit=NIGHT, jour=DAY, soir=DUSK, tantot=EARLY)


# ---- Words ----

def cable(k, a, b, sag, r=0.09, mat=STEEL, n=8):
    p = [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n), lerp(a[2], b[2], i / n) - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    k.pipe(p, r, 3, mat)


def front(k, l, z0, z1, r, full=0.75, deep=1.7, tube=None, step=None):
    """The face of a tray, in the frame of its wall: floors, party walls, and what each has made of its balcony."""
    floors = max(1, round((z1 - z0) / 4.0))
    t = (z1 - z0) / floors
    bays = max(1, round(l / (step or r.uniform(4.6, 6.4))))
    w = l / bays
    for j in range(floors + 1):
        k.box(0, l, z0 + j * t - 0.16, z0 + j * t + 0.16, -0.2, deep, CONC)
    for i in range(bays + 1):
        if i in (0, bays) or r.random() < 0.8:
            k.box(i * w - 0.14, i * w + 0.14, z0, z1, -0.2, deep * (1.0 if r.random() < 0.7 else 1.25), CONC)
    # Neighbours are alike: the paint goes by runs.
    paint = r.choice(PAINTS)
    for j in range(floors):
        y = z0 + j * t + 0.16
        for i in range(bays):
            if r.random() < 0.22:
                paint = r.choice(PAINTS)
            x0, x1, a = i * w + 0.14, (i + 1) * w - 0.14, r.random()
            if a > full:
                continue
            if a < full * 0.20:
                # Closed in, and pushed out a little.
                o = deep + r.uniform(0.1, 1.5)
                k.box(x0, x1, y, y + t - 0.35, 0, o, LOGGIA, paint)
                k.box(x0 - 0.05, x1 + 0.05, y, y + 0.95, 0.2, o + 0.12, paint)
            else:
                h = r.uniform(0.95, 1.3)
                k.box(x0, x1, y, y + h, deep - 0.14, deep, paint)
                if a < full * 0.36:
                    # An awning.
                    o = r.uniform(0.9, 1.7)
                    k.box(x0, x1, y + t - 0.75, y + t - 0.62, deep - 0.3, deep + o, r.choice((CLOTH, paint, TEAL, CREAM)))
                elif a < full * 0.58:
                    # A cooler on its bracket.
                    c = r.uniform(x0 + 0.7, x1 - 0.7)
                    k.box(c - 0.6, c + 0.6, y + 0.1, y + 1.1, deep, deep + 0.75, 38)
    if tube:
        k.box(0.1, l - 0.1, z0 - 0.42, z0 - 0.22, deep - 0.25, deep - 0.02, tube)


def blade(k, x, y, z0, z1, w, turn, sign, tube, thick=0.9):
    """A sign hung out from a wall: x, y its root, turn the way it goes."""
    with k.at(x, y, 0, turn):
        k.box(1.2, 1.2 + w, -thick / 2, thick / 2, z0, z1, sign, STEEL)
        for z in (z0 - 0.35, z1):
            k.box(1.0, 1.4 + w, -thick / 2 - 0.15, thick / 2 + 0.15, z, z + 0.35, STEEL)
        k.box(1.2 + w, 1.5 + w, -0.16, 0.16, z0 - 1.5, z1 + 1.5, tube)
        for i in range(max(2, int((z1 - z0) / 11))):
            z = lerp(z0 + 1, z1 - 1, i / max(1, int((z1 - z0) / 11) - 1))
            k.box(-1.0, 1.3, -0.2, 0.2, z - 0.2, z + 0.2, STEEL)


def screen(k, x, y, z, w, h, turn, mat, out=2.2):
    """A great screen on its frame, a metre or two before a wall that looks along `turn`."""
    with k.at(x, y, z, turn):
        k.box(out - 0.5, out, -w / 2, w / 2, 0, h, mat, STEEL)
        k.box(out - 1.0, out - 0.45, -w / 2 - 0.7, w / 2 + 0.7, -0.7, h + 0.7, STEEL)
        for a in (-0.36, 0, 0.36):
            k.box(-1.5, out - 0.9, a * w - 0.3, a * w + 0.3, h * 0.1, h * 0.1 + 0.6, STEEL)
            k.box(-1.5, out - 0.9, a * w - 0.3, a * w + 0.3, h * 0.88, h * 0.88 + 0.6, STEEL)
        k.box(out - 1.2, out + 0.9, -w / 2 - 0.7, w / 2 + 0.7, -1.5, -0.9, STEEL)


def pylon(k, x, y, w, z1, r, tube=None, head=True, z0=ABYSS):
    """What bears it all: a shaft with planed corners, its ribs, its cables, a head of frames and lamps."""
    o, e = facet(square(x, y, w), w * 0.2)
    k.prism(o, z0, z1, STEEL, WET, STEEL, 0.4, e)
    for a in range(4):
        with k.at(x, y, 0, a * PI / 2):
            k.box(-w * 0.13, w * 0.13, -w / 2 - 0.5, -w / 2 + 0.2, max(z0, -400), z1 - 2, CONC)
            if tube and a in (0, 2):
                k.box(-0.14, 0.14, -w / 2 - 0.66, -w / 2 - 0.48, 4, z1 - 3, tube)
    z = -40.0 if z0 < 0 else z0 + 10
    while z < z1 - 8:
        k.prism(grown(o, 0.55), z, z + 1.3, STEEL, STEEL, STEEL)
        z += r.uniform(17, 29)
    if head:
        q = w * 0.62
        k.prism(square(x, y, w + 2.4), z1 - 0.2, z1 + 0.5, CONC, WET, STEEL)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            k.box(x + sx * q - 0.3, x + sx * q + 0.3, y + sy * q - 0.3, y + sy * q + 0.3, z1, z1 + 7.5, STEEL)
        k.prism(square(x, y, w + 1.8), z1 + 7.0, z1 + 7.8, STEEL, STEEL, STEEL)
        k.box(x - w * 0.3, x + w * 0.3, y - w * 0.3, y + w * 0.3, z1, z1 + 5.0, 38)
        k.mast(x + w * 0.2, y - w * 0.1, z1 + 7.6, 0.32, r.uniform(9, 24))
        k.mast(x - w * 0.25, y + w * 0.2, z1 + 7.6, 0.2, r.uniform(5, 12))
        if tube:
            k.prism(square(x, y, w + 2.2), z1 + 7.15, z1 + 7.45, tube, STEEL, STEEL)


def tank(k, x, y, z, r, h):
    for a in range(4):
        k.box(x + math.cos(a * PI / 2 + .8) * r * .8 - .12, x + math.cos(a * PI / 2 + .8) * r * .8 + .12, y + math.sin(a * PI / 2 + .8) * r * .8 - .12, y + math.sin(a * PI / 2 + .8) * r * .8 + .12, z - .3, z + 2.2, STEEL)
    k.lathe([(0, z + 2), (r, z + 2), (r, z + 2 + h), (0, z + 2.4 + h + r * 0.35)], 12, [CREAM, CREAM, STEEL], (x, y))
    k.lathe([(r + 0.12, z + 2 + h * 0.62), (r + 0.12, z + 2 + h * 0.68)], 12, STEEL, (x, y))


def huts(k, p, z, r, tall=2):
    """People have built on the roof: a few rooms heaped up, sheets over them, a light."""
    x0, x1, y0, y1 = p
    w, d = x1 - x0, y1 - y0
    for j in range(tall):
        a, b = r.uniform(0, 0.22) * w, r.uniform(0, 0.22) * d
        q = (x0 + a, x1 - r.uniform(0, 0.25) * w, y0 + b, y1 - r.uniform(0, 0.25) * d)
        k.box(*q, z - 0.2, z + 3.6, LOGGIA if r.random() < 0.55 else FLAT, WET)
        k.box(q[0] - 0.5, q[1] + 0.6, q[2] - 0.7, q[3] + 0.4, z + 3.5, z + 3.75, r.choice(PAINTS))
        if r.random() < 0.6:
            k.box(q[0] - 0.12, q[1] * 0.4 + q[0] * 0.6, q[2] - 0.12, q[2], z + 0.1, z + 3.0, r.choice(PAINTS))
        z += 3.7
        if min(w, d) < 6:
            break
    return z


def roof(k, p, z, r, tube, rich=1.0):
    """The roof of a tray: a kerb, then lots with alleys between: huts, tanks, coolers, a glass house for plants."""
    x0, x1, y0, y1 = p
    for a, b, c, d in ((x0, x1, y0, y0 + .4), (x0, x1, y1 - .4, y1), (x0, x0 + .4, y0, y1), (x1 - .4, x1, y0, y1)):
        k.box(a, b, c, d, z - 0.2, z + 1.15, CONC)
    x0, x1, y0, y1 = x0 + 1.6, x1 - 1.6, y0 + 1.6, y1 - 1.6
    w, d = x1 - x0, y1 - y0
    n = max(1, round(max(w, d) / 13))
    kinds = ["huts", "coolers", "tanks", "grow", "huts", "plant", "open"]
    r.shuffle(kinds)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        q = (lerp(x0, x1, a) + 0.9, lerp(x0, x1, b) - 0.9, y0, y1) if w > d else (x0, x1, lerp(y0, y1, a) + 0.9, lerp(y0, y1, b) - 0.9)
        cx, cy, sx, sy = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2, q[1] - q[0], q[3] - q[2]
        what = kinds[i % len(kinds)]
        if what == "huts":
            m = q[2] + sy * r.uniform(0.45, 0.7)
            huts(k, (q[0], q[1], q[2], m), z, r, r.choice((2, 3)))
            if q[3] - m > 5:
                tank(k, cx, (m + q[3]) / 2 + 0.6, z, min(sx, q[3] - m) * 0.3, r.uniform(3, 5))
        elif what == "coolers":
            nx, ny = max(1, int(sx / 4.6)), max(1, int(sy / 6.0))
            for u in range(nx):
                for v in range(ny):
                    a, b = q[0] + (u + 0.5) * sx / nx, q[2] + (v + 0.5) * sy / ny
                    k.box(a - 1.7, a + 1.7, b - 2.3, b + 2.3, z + 0.4, z + 2.6, 38, STEEL)
                    k.lathe([(1.35, z + 2.5), (1.35, z + 3.0), (1.1, z + 3.0), (0, z + 2.75)], 10, [STEEL, STEEL, 38], (a, b))
            k.box(q[0], q[1], cy - 0.5, cy + 0.5, z + 0.2, z + 1.3, STEEL)
        elif what == "tanks":
            t = min(sx, sy) * 0.24
            for u, v in ((-0.24, -0.25), (0.25, -0.2), (0.0, 0.26)):
                tank(k, cx + u * sx, cy + v * sy, z, t * r.uniform(0.8, 1.1), r.uniform(3.5, 6.5))
        elif what == "grow":
            k.barrel(q[0], q[1], sy * 0.62, z, z + 1.6, 3.0, STEEL, GROW, GROW, 8) if sx > sy else k.box(q[0] + 1, q[1] - 1, q[2] + 1, q[3] - 1, z, z + 3.4, GROW, GROW)
        elif what == "plant":
            k.box(q[0], q[1], q[2], q[2] + sy * 0.5, z, z + 5.5, CONC, WET, bevel=0.3)
            k.box(q[0] + 1, q[1] - 1, q[2] - 0.2, q[2] + 0.2, z + 1, z + 4.6, 38)
            for u in range(3):
                k.pipe([(lerp(q[0], q[1], 0.25 + 0.25 * u), q[2] + sy * 0.4, z + 3 + u * .5), (lerp(q[0], q[1], 0.25 + 0.25 * u), q[3] - 1, z + 3 + u * .5), (lerp(q[0], q[1], 0.25 + 0.25 * u), q[3] - 1, z - 1)], 0.55, 8, r.choice((STEEL, RUST)))
            k.mast(q[0] + 1.5, q[2] + 1.5, z + 5.4, 0.3, r.uniform(12, 26))
        else:
            # A yard with its lamps on a string.
            for v in (0.1, 0.5, 0.9):
                cable(k, (q[0], lerp(q[2], q[3], v), z + 4), (q[1], lerp(q[2], q[3], v), z + 4), 0.7, 0.05, WARM, 5)
                for x in q[:2]:
                    k.box(x - .08, x + .08, lerp(q[2], q[3], v) - .08, lerp(q[2], q[3], v) + .08, z - .2, z + 4.1, STEEL)


def tray(k, p, z0, z1, r, open_=(1, 1, 1, 1), full=0.75, tube=None, wall=FLAT):
    """One tray: its body, its four faces (-y, +x, +y, -x) where they are open."""
    x0, x1, y0, y1 = p
    k.box(x0, x1, y0, y1, z0, z1, wall, WET)
    c = rect(x0, x1, y0, y1)
    for i in range(4):
        if open_[i]:
            a, b = c[i], c[(i + 1) % 4]
            with k.wall(a, b):
                front(k, math.dist(a, b), z0, z1, r, full, tube=tube)


# ---- The megablock ----

def deeps(k, x0, x1, y0, y1, r, tubes, down=-980.0, top=4.0):
    """The walls under the block, story under story: ledges, galleries, mains, a lamp here and there, thinning out."""
    c = rect(x0, x1, y0, y1)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        with k.wall(a, b):
            z = top
            while z > down:
                u, w, what = r.uniform(0, l * 0.5), r.uniform(0.3, 0.9) * l, r.random()
                e = min(l, u + w)
                if what < 0.45:
                    k.box(u, e, z, z + 1.3, -0.2, r.uniform(1.6, 3.4), r.choice((CONC, STEEL, RUST, CONC)), WET)
                    if r.random() < 0.5:
                        k.box(u + 0.5, e - 0.5, z - 0.35, z - 0.1, 0.9, 1.4, r.choice(tubes))
                elif what < 0.7:
                    for j in range(r.choice((1, 2, 3))):
                        k.pipe([(0, z - 1.8 * j, 1.0), (l, z - 1.8 * j, 1.0)], 0.7, 6, r.choice((STEEL, RUST, CREAM)))
                elif what < 0.9:
                    o = r.uniform(2, 5)
                    k.box(u, min(l, u + r.uniform(8, 22)), z, z + r.choice((4, 8, 12)), -0.2, o, LOGGIA, WET)
                else:
                    k.box(u, e, z, z + 6, -0.2, 0.8, 38)
                z -= r.uniform(6, 13) * (1 - min(z, 0) / 230)
            for j in range(3):
                u = r.uniform(3, l - 3)
                k.box(u - 0.9, u + 0.9, down, r.uniform(-30, 20), -0.2, r.uniform(0.8, 2), r.choice((STEEL, CONC)))


def casier(k, p, s):
    """Eight piles of trays round a well without a floor, no two of a height, leaning out more and more over
    the street; pylons, bridges over the well, signs hung out."""
    r = random.Random(s * 7 + 1)
    h = p.get("haut", 84.0)
    tube, tube2 = [(MAG, CYAN), (CYAN, WARM), (ACID, RED), (WARM, MAG), (RED, WARM), (CYAN, MAG), (WARM, ACID)][s % 7]
    e = 42.0
    cx, cy, w, d = r.uniform(-3, 4), r.uniform(-4, 3), r.uniform(36, 41), r.uniform(33, 38)
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    k.box(-e, x1, -e, y0, ABYSS, 8, DEEP, WET)
    k.box(x1, e, -e, y1, ABYSS, 8, DEEP, WET)
    k.box(x0, e, y1, e, ABYSS, 8, DEEP, WET)
    k.box(-e, x0, y0, e, ABYSS, 8, DEEP, WET)
    deeps(k, -e, e, -e, e, r, (tube, WARM, WARM, tube2))
    # The piles: (box, looks on the street -y +x +y -x).
    m = [r.uniform(0.38, 0.62) for _ in range(4)]
    a, b, c, f = lerp(-e, x1, m[0]), lerp(-e, y1, m[1]), lerp(x0, e, m[2]), lerp(y0, e, m[3])
    piles = [((-e, a, -e, y0), (1, 0, 0, 1)), ((a, x1, -e, y0), (1, 0, 0, 0)), ((x1, e, -e, b), (1, 1, 0, 0)), ((x1, e, b, y1), (0, 1, 0, 0)),
             ((c, e, y1, e), (0, 1, 1, 0)), ((x0, c, y1, e), (0, 0, 1, 0)), ((-e, x0, f, e), (0, 0, 1, 1)), ((-e, x0, y0, f), (0, 0, 0, 1))]
    ups = [-26, -18, -8, 0, 8, 18, 32, 50]
    r.shuffle(ups)
    ups = p.get("montee", ups)
    heads = []
    for i, (q0, out) in enumerate(piles):
        top, z, n = h + ups[i] * p.get("ecart", 1.0) + r.uniform(-3, 3), 8.0, 0
        q = q0
        while z < top - 6:
            fl = r.choice((2, 3, 3, 4, 5))
            z1 = z + 4.0 * fl
            # Out over the street, more and more; and a little into the well.
            o = 10.5 * max(0.0, (z - 20) / (h + 10)) ** 1.3 + r.uniform(-2.2, 2.2)
            o = max(-2.0, min(o, 12.0))
            back = r.uniform(-1.4, 1.8)
            g = 0.7
            q = (q0[0] - (o if out[3] else (back if q0[0] in (x1, ) else -g)), q0[1] + (o if out[1] else (back if q0[1] == x0 else -g)),
                 q0[2] - (o if out[0] else (back if q0[2] == y1 else -g)), q0[3] + (o if out[2] else (back if q0[3] == y0 else -g)))
            tray(k, q, z, z1, r, full=r.uniform(0.62, 0.92), tube=(tube if r.random() < 0.75 else tube2) if r.random() < 0.22 else None, wall=FLAT if r.random() < 0.8 else LOGGIA)
            # A dark storey between two trays: ducts run there; struts under what hangs out.
            k.box(q0[0] + 1.5, q0[1] - 1.5, q0[2] + 1.5, q0[3] - 1.5, z1 - 0.2, z1 + 2.4, 38, STEEL)
            if o > 4 and n:
                for side in range(4):
                    if out[side]:
                        pa, pb = rect(*q0)[side], rect(*q0)[(side + 1) % 4]
                        l = math.dist(pa, pb)
                        with k.wall(pa, pb):
                            for j in range(max(2, int(l / 11))):
                                u = l * (j + 0.5) / max(2, int(l / 11))
                                k.bar((u, z - 8.5, 0), (u, z - 0.2, o - 0.8), 0.9, 0.9, STEEL)
            z, n = z1 + 2.3, n + 1
        heads.append((q, z - 2.3))
        roof(k, q, z - 2.3, r, tube)
    # The pylons, on the street and at the well.
    hi = max(t[1] for t in heads)
    spots = [(-47, r.uniform(-20, -4)), (r.uniform(6, 22), -47), (47, r.uniform(-4, 14)), (r.uniform(-20, -4), 47), (x1 + 1, y0 - 1), (x0 - 1, y1 + 1)]
    for i, (x, y) in enumerate(spots):
        pylon(k, x, y, r.uniform(6, 8.5), hi + r.uniform(-34, 4) + (16 if i > 3 else 0), r, (tube if i % 2 else tube2) if i in (1, 4) else None)
    # Bridges over the well, one over another, going down.
    for i, z in enumerate((h - 22, h - 41, 24, 4, -22, -52, -90, -140, -210, -300)):
        a = r.random() < 0.5
        u = r.uniform(0.15, 0.85)
        q = (x0 - 1, x1 + 1, lerp(y0, y1, u) - 1.7, lerp(y0, y1, u) + 1.7) if a else (lerp(x0, x1, u) - 1.7, lerp(x0, x1, u) + 1.7, y0 - 1, y1 + 1)
        k.box(*q, z, z + 0.6, CONC, WET)
        for m in (0, 1):
            c = (q[0], q[1], q[2 + m] - 0.1, q[2 + m] + 0.1) if a else (q[m] - 0.1, q[m] + 0.1, q[2], q[3])
            k.box(*c, z + 0.5, z + 1.6, STEEL)
            k.box(*c, z - 0.12, z + 0.08, tube2 if i % 2 else WARM)
    # Galleries round the well, deeper and deeper, a light on some.
    z = 4.0
    while z > -900:
        for a, b, c, f in ((x0, x1, y0, y0 + 1.8), (x0, x1, y1 - 1.8, y1), (x0, x0 + 1.8, y0, y1), (x1 - 1.8, x1, y0, y1)):
            if r.random() < 0.75:
                k.box(a, b, c, f, z, z + 1.3, r.choice((CONC, STEEL, RUST)), WET)
                if r.random() < 0.45:
                    k.box(a + .3, b - .3, c + .1, f - .1, z - 0.22, z + 0.02, r.choice((tube, WARM, WARM, tube2)))
        z -= r.uniform(9, 15) * (1 - z / 300)
    # Signs: blades on the street, one great screen.
    for i in range(r.choice((3, 4, 5))):
        m, u, z = r.randrange(4), r.uniform(-36, 36), r.uniform(14, h - 30)
        x, y, turn = [(u, -47, -PI / 2), (47, u, 0), (u, 47, PI / 2), (-47, u, PI)][m]
        c = r.randrange(4)
        blade(k, x, y, z, z + r.uniform(18, 46), r.uniform(3.4, 6.0), turn, SIGNS[c], TUBES[c])
    m = p.get("ecran", r.randrange(4) if s % 3 else None)
    if m is not None:
        x, y, turn = [(r.uniform(-14, 6), -52, -PI / 2), (52, r.uniform(-24, -14), 0), (r.uniform(12, 24), 52, PI / 2), (-52, r.uniform(14, 24), PI)][m]
        w = r.uniform(17, 24)
        screen(k, x, y, h - 40, w, w * r.uniform(1.2, 1.6), turn, r.choice((SCREEN, SCREEN2)), 4)
    # Cables from head to head.
    for a, b in ((4, 1), (4, 2), (5, 3), (5, 0), (4, 5)):
        za = hi + r.uniform(-14, 2)
        cable(k, (*spots[a], za), (*spots[b], za - r.uniform(0, 12)), r.uniform(4, 9))


# ---- Towers ----

def mat_(k, p, s):
    """The rack as a tower: three pylons of unequal height, clusters of trays hung on them turn by turn, sky
    between the clusters; at the top one great blade of signs."""
    r = random.Random(s * 11 + 3)
    t = p.get("haut", 620.0)
    tube, tube2 = (MAG, CYAN) if s % 2 == 0 else (ACID, MAG)
    pyl = [(-15, -11, 13, t), (16, -8, 12, t * 0.91), (-1, 17, 12, t * 0.79)]
    for i, (x, y, w, h) in enumerate(pyl):
        pylon(k, x, y, w, h, r, tube if i == 0 else tube2 if i == 1 else None)
    # The lifts, a shaft of glass between the pylons.
    k.box(-6, 7, -5, 8, ABYSS, t * 0.80, LOGGIA, STEEL)
    # The foot: wide trays that take hold of the crust.
    z = 40.0
    for i in range(4):
        e = 47 - i * 5 + r.uniform(-2, 2)
        k.box(-e, e, -e * 0.86, e * 0.86, ABYSS if i == 0 else z - 3, z, DEEP if i == 0 else CONC, WET)
        tray(k, (-e - 1, e, -e * 0.88, e * 0.86), z, z + 12, r, full=0.8, tube=tube)
        z += 14.6
    roof(k, (-e - 1, e, -e * 0.88, e * 0.86), z - 2.6, r, tube)
    turn, z = r.uniform(0, TAU), z + 26
    n = 0
    while z < t * 0.88:
        # Clusters: small, great, small, further and further out up to two thirds of the height.
        f = z / t
        big = 0.62 + 0.55 * math.sin(PI * min(1, f * 1.15)) + r.uniform(-0.1, 0.1)
        cx, cy = 13 * math.cos(turn) * big, 13 * math.sin(turn) * big
        floors = r.choice((3, 4, 4, 5))
        for j in range(floors):
            w, d = 25 * big * r.uniform(0.86, 1.12), 22 * big * r.uniform(0.86, 1.12)
            q = (cx - w + r.uniform(-3, 3), cx + w + r.uniform(-3, 3), cy - d + r.uniform(-3, 3), cy + d + r.uniform(-3, 3))
            f_ = r.choice((2, 3, 3))
            tray(k, q, z, z + 4 * f_, r, full=0.8, tube=tube if j == 0 else tube2 if j == floors - 1 else None, wall=FLAT if r.random() < 0.7 else LOGGIA)
            k.box(q[0] + 3, q[1] - 3, q[2] + 3, q[3] - 3, z + 4 * f_ - 0.3, z + 4 * f_ + 2.2, 38, STEEL)
            z += 4 * f_ + 2.0
        roof(k, q, z - 2.0, r, tube)
        # Struts under it, back to the pylons.
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            b = (cx + sx * w * 0.8, cy + sy * d * 0.8, z - floors * 12.4)
            k.bar((sx * 7, sy * 7, b[2] - 22), b, 1.6, 1.6, STEEL)
        c = r.randrange(4)
        a = r.choice((0, PI / 2, PI, -PI / 2))
        blade(k, cx + math.cos(a) * (w - 1), cy + math.sin(a) * (d - 1), z - 44, z + 6, r.uniform(5, 7.5), a, SIGNS[c], TUBES[c], 1.4)
        if n in (1, 3):
            a = [-PI / 2, 0, PI][(n // 2 + s) % 3]
            screen(k, cx + math.cos(a) * (w + 1), cy + math.sin(a) * (d + 1), z - 40, 26, 34, a, SCREEN if n == 1 else SCREEN2, 3.5)
        z += r.uniform(15, 34)
        turn += r.uniform(1.7, 2.5)
        n += 1
    # The crown: a blade as high as a house, and hoops of light.
    x, y, w, h = pyl[0]
    blade(k, x + 5, y, h - 74, h + 34, 12, 0.35, G_MAG if tube == MAG else G_ACID, tube, 2.4)
    for i in range(3):
        k.hoop([(17 - i * 2.4, h - 30 + i * 13), (18.2 - i * 2.4, h - 30 + i * 13), (18.2 - i * 2.4, h - 28.8 + i * 13), (17 - i * 2.4, h - 28.8 + i * 13)], 30, [STEEL, tube2, STEEL, STEEL], (x, y))
        for a in range(3):
            with k.at(x, y, 0, a * TAU / 3 + i):
                k.box(4, 17 - i * 2.4, -0.3, 0.3, h - 29.8 + i * 13, h - 29.2 + i * 13, STEEL)
    k.mast(x, y, h + 6, 1.4, 70, 6)
    for i in range(7):
        a, b = r.sample(pyl, 2)
        z = r.uniform(120, t * 0.75)
        cable(k, (a[0], a[1], z), (b[0] * 2.4, b[1] * 2.4, z - r.uniform(20, 60)), 5, 0.16)


def dalle(k, p, s):
    """Those who own it: two black slabs without a sill or a seam, one slid along the other, each cut
    aslant; between them, from the deep to the sky, the only light they show."""
    r = random.Random(s)
    t = p.get("haut", 780.0)
    line = (WHITE, CYAN, RED)[s % 3]

    def slab(x0, x1, y0, y1, h, cut, lean):
        o, e = facet(rect(x0, x1, y0, y1), 3.2)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        def at(z, f):
            return [(cx + (x - cx) * f, cy + (y - cy) * f + lean * z / t) for x, y in o]
        n = len(o)
        rings = [(at(-10, 1.0), ABYSS), (at(0, 1.0), 60), (at(h * 0.45, 0.97), h * 0.45), (at(h, 0.86), h)]
        k.loft(rings, [DEEP, MONO, MONO], STEEL, STEEL, (0,), e)
        # Its head: a wedge cut aslant.
        top = at(h, 0.86)
        lo, hi = min(q[0] for q in top), max(q[0] for q in top)
        v = [(x, y, h - 0.5) for x, y in top] + [(x, y, h + (x - lo) / (hi - lo) * cut if cut > 0 else h + (hi - x) / (hi - lo) * -cut) for x, y in top]
        f = [(tuple(reversed(range(n))), STEEL, 0, None), (tuple(range(n, 2 * n)), MONO, 0, None)] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), MONO, 0, None) for i in range(n)]
        k.put(v, f)
        return at
    a = slab(-38, 34, -21, -3, t * 0.90, t * 0.10, 6)
    b = slab(-24, 44, 2, 20, t * 0.70, -t * 0.07, -5)
    # The light between them, seen where one stands back from the other.
    k.box(34.4, 35.6, -4.4, -2.4, 60, t * 0.69, line)
    k.box(-33, 30, -3.2, 2.2, ABYSS, t * 0.66, STEEL, STEEL)
    for x in (-31.5, 29.0):
        k.box(x - 0.8, x + 0.8, -1.5, 0.7, 60, t * 0.68, line)
    k.box(-29, 27, -1.2, 0.2, t * 0.66, t * 0.69, line)
    # Belts of plant, sunk in the skin: the only scale they give.
    for z, u in ((t * 0.23, a), (t * 0.47, a), (t * 0.665, a)):
        o = u(z, 0.985 if z < t * .5 else .955)
        k.prism(grown(o, 0.9), z, z + 1.1, STEEL, STEEL, STEEL)
        k.prism(grown(o, 0.9), z + 7, z + 8.1, STEEL, STEEL, STEEL)
        k.prism(grown(o, 0.5), z + 1, z + 7.1, 38, STEEL, STEEL)
    for z in (t * 0.34, t * 0.55):
        o = b(z, 0.975 if z < t * .5 else .93)
        k.prism(grown(o, 0.9), z, z + 1.1, STEEL, STEEL, STEEL)
        k.prism(grown(o, 0.5), z + 1, z + 5.1, 38, STEEL, STEEL)
        k.prism(grown(o, 0.9), z + 5, z + 6.1, STEEL, STEEL, STEEL)
    # The lift that climbs outside, its rails, its cabins alight.
    k.box(2, 3, -23, -20, 60, t * 0.84, STEEL)
    k.box(9, 10, -23, -20, 60, t * 0.84, STEEL)
    for i in range(9):
        z = r.uniform(80, t * 0.8)
        k.box(3.2, 8.8, -23.4, -20.4, z, z + 6, LOGGIA, STEEL)
    # A tall screen, narrow as a banner.
    k.box(-31, -15, -23.4, -22.0, t * 0.50, t * 0.645, SCREEN if s % 2 else SCREEN2, STEEL)
    k.box(-31.8, -14.2, -22.5, -18, t * 0.495, t * 0.65, STEEL)
    # The foot: steps of black plate among the roofs.
    for e, z in ((58, 74), (52, 88), (47, 100)):
        o, ee = facet(rect(-e, e, -e * 0.62, e * 0.62), 5)
        k.prism(o, ABYSS if z == 74 else z - 15, z, MONO if z != 74 else DEEP, WET, STEEL, 0.5, ee)
        k.prism(grown(o, 0.25), z - 1.3, z - 0.9, line, STEEL, STEEL)
    k.mast(30, -8, t * 0.985, 0.9, 60, 6)
    k.mast(24, -10, t * 0.97, 0.5, 36, 5)


def tambours(k, p, s):
    """Drums of unlike width piled askew on one shaft, each ringed with balconies; a ribbon of light winds
    round the whole."""
    r = random.Random(s * 5 + 2)
    t = p.get("haut", 400.0)
    k.lathe([(17, ABYSS), (17, 40), (13, 60), (12, t)], 20, [DEEP, DEEP, LOGGIA], top=WET)
    z, way = 46.0, []
    while z < t - 20:
        R = lerp(33, 17, z / t) * r.uniform(0.85, 1.2) + (10 if 0.55 < z / t < 0.72 else 0)
        c = (r.uniform(-5, 5), r.uniform(-5, 5))
        f = r.choice((4, 5, 6, 7))
        k.lathe([(R - 2.5, z - 2), (R, z), (R, z + 4 * f), (R - 1, z + 4 * f + 0.8)], 32, [STEEL, FLAT, STEEL], c, top=WET)
        for j in range(f):
            k.hoop([(R - 0.2, z + 4 * j - 0.15), (R + 1.7, z + 4 * j - 0.15), (R + 1.7, z + 4 * j + 1.1), (R - 0.2, z + 4 * j + 0.1)], 32, [CONC, r.choice(PAINTS), CONC, CONC], c)
        for j in range(14):
            a, q = r.uniform(0, TAU), r.randrange(f)
            with k.at(*c, z + 4 * q, a):
                k.box(R, R + r.uniform(2.0, 3.6), -2.2, 2.2, 0.1, 3.6, LOGGIA, r.choice(PAINTS))
        way.append((c, R + 3.2, z, z + 4 * f))
        for j in range(4):
            a = r.uniform(0, TAU)
            tank(k, c[0] + math.cos(a) * R * 0.6, c[1] + math.sin(a) * R * 0.6, z + 4 * f + .6, 2.0, 3.0)
        z += 4 * f + r.choice((4, 9, 14))
    n = 150
    path = []
    for i in range(n + 1):
        zz = lerp(50, t + 14, i / n)
        q = min(way, key=lambda q: abs((q[2] + q[3]) / 2 - zz))
        a = i / n * TAU * 4.5
        path.append((q[0][0] + math.cos(a) * (q[1] + 2), q[0][1] + math.sin(a) * (q[1] + 2), zz))
    path = [tuple(sum(path[max(0, min(n, i + j))][q] for j in range(-3, 4)) / 7 for q in range(3)) for i in range(n + 1)]
    k.pipe(path, 0.55, 5, (CYAN, ACID, MAG)[s % 3])
    k.pipe([(x, y, z - 1.4) for x, y, z in path], 0.8, 5, STEEL)
    for i in range(0, n, 6):
        x, y, z = path[i]
        k.bar((x * 0.5, y * 0.5, z - 1.4), (x, y, z - 1.4), 0.4, 0.4, STEEL)
    k.mast(0, 0, t, 2.0, 80, 6)
    for i in range(5):
        k.mast(r.uniform(-9, 9), r.uniform(-9, 9), t, 0.4, r.uniform(18, 44))
    c = s % 4
    blade(k, 10, 0, t - 60, t + 18, 9, 0.2, SIGNS[c], TUBES[c], 1.6)


def pile(k, p, s):
    """A middling thing: trays on a narrow foot, two or three pylons, a sign. Between the blocks and the towers."""
    r = random.Random(s * 3 + 5)
    t = p.get("haut", 200.0)
    tube = TUBES[s % 3]
    k.box(-17, 17, -15, 15, ABYSS, 60, DEEP, WET)
    deeps(k, -17, 17, -15, 15, r, (tube, WARM), top=54)
    z = 58.0
    while z < t - 6:
        f, o = r.choice((3, 4, 5)), lerp(17, 26, z / t) + r.uniform(-3, 3)
        q = (-o + r.uniform(-3, 3), o + r.uniform(-3, 3), -o * 0.85 + r.uniform(-3, 3), o * 0.85 + r.uniform(-3, 3))
        tray(k, q, z, z + 4 * f, r, full=0.85, tube=tube if r.random() < 0.5 else None)
        k.box(-13, 13, -11, 11, z + 4 * f - .2, z + 4 * f + 3.2, 38, STEEL)
        z += 4 * f + 3.0
    roof(k, q, z - 3.0, r, tube)
    pylon(k, -20, 6, 7, z + 14, r, tube)
    pylon(k, 19, -9, 6, z + 4, r, None)
    for i in range(3):
        c, m = r.randrange(4), r.randrange(4)
        a = m * PI / 2
        blade(k, math.cos(a) * 21, math.sin(a) * 18, r.uniform(70, t - 50), r.uniform(t - 34, t + 2), r.uniform(4.5, 6.5), a, SIGNS[c], TUBES[c])
    a = (s % 4) * PI / 2
    screen(k, math.cos(a) * 25, math.sin(a) * 21, t - 44, 22, 28, a, SCREEN if s % 2 else SCREEN2, 4)


# ---- Between ----

def pont(k, p, s):
    """A bridge of the deep, along x: a covered way, or a bundle of pipes with a walk on it."""
    r = random.Random(s)
    l = p.get("long", 36.0)
    if s % 3 == 0:
        k.box(-l / 2, l / 2, -2.6, 2.6, 0, 4.6, LOGGIA, WET)
        for i in range(8):
            x = lerp(-l / 2, l / 2, i / 7)
            k.box(x - .3, x + .3, -2.9, 2.9, -0.4, 5.0, STEEL)
        k.box(-l / 2, l / 2, -2.75, -2.6, 4.6, 4.8, r.choice(TUBES))
    elif s % 3 == 1:
        for i in range(4):
            k.pipe([(-l / 2, -2.4 + 1.6 * i, 0.6 * (i % 2)), (l / 2, -2.4 + 1.6 * i, 0.6 * (i % 2))], 0.75, 8, (STEEL, RUST, CREAM, STEEL)[i])
        k.box(-l / 2, l / 2, -1.2, 1.2, 1.6, 1.8, STEEL)
        for q in (-1.2, 1.2):
            k.box(-l / 2, l / 2, q - .05, q + .05, 2.6, 2.75, WARM if q > 0 else STEEL)
    else:
        k.box(-l / 2, l / 2, -3.4, 3.4, 0, 0.8, CONC, WET)
        for q in (-3.4, 3.4):
            k.box(-l / 2, l / 2, q - .12, q + .12, 0.7, 1.9, r.choice(PAINTS))
        k.box(-l / 2, l / 2, -3.62, -3.5, 0.1, 0.35, r.choice(TUBES))
        for i in range(4):
            x = lerp(-l * .4, l * .3, i / 3)
            k.box(x, x + 5, 0.4, 3, 0.7, 3.6, LOGGIA, r.choice(PAINTS))


def nef(k, p, s):
    """What flies: a low hull, white ahead, red behind."""
    k.loft([(soft(0, 0, 6.4, 2.3, 0.7, 2), 0.0), (soft(-0.1, 0, 6.8, 2.6, 0.8, 2), 0.7), (soft(-0.6, 0, 3.6, 1.7, 0.5, 2), 1.55)], [HULL2, MONO], HULL2, HULL2, (2,))
    k.box(3.05, 3.45, -1.0, 1.0, 0.25, 0.6, WHITE)
    k.box(-3.6, -3.3, -1.1, 1.1, 0.35, 0.65, RED)
    k.box(-1.6, 1.6, -0.5, 0.5, -0.2, 0.02, CYAN if s % 2 else MAG)


def passant(k, x, y, z, turn, r, shade=False):
    """Someone, for the scale: a long coat, a hood, perhaps an umbrella."""
    h = r.uniform(1.58, 1.88)
    coat = r.choice((STEEL, STEEL, CONC, PLUM, TEAL))
    with k.at(x, y, z, turn):
        for s in (-1, 1):
            k.box(-.09 + s * .05, .09 + s * .10, s * .11 - .075, s * .11 + .075, -.02, .5, STEEL)
        k.loft([(soft(0, 0, .44, .58, .15, 2), .32), (soft(0, 0, .36, .46, .14, 2), h * .60), (soft(0, 0, .33, .54, .14, 2), h * .80), (soft(0, 0, .18, .22, .08, 2), h * .87)], coat, coat, coat, (1,))
        k.lathe([(.0, h * .84), (.115, h * .88), (.13, h * .94), (.08, h * .99), (0, h)], 8, coat)
        if shade:
            k.box(.18, .205, -.012, .012, h * .6, h + .55, STEEL)
            k.lathe([(.62, h + .22), (.36, h + .45), (0, h + .55)], 10, r.choice((STEEL, PLUM, CLOTH, TEAL)), (.19, 0))


def terrasse(k, p, s):
    """A deck of the upper town, wet: stalls under the first tray, a street of signs, the rail over the void."""
    r = random.Random(s + 3)
    k.box(-40, 26, -46, 62, -3, 0, CONC, FLAQUES)
    k.box(-40, 24, -44, 60, ABYSS, -2.5, DEEP, WET)
    # The rail, posts, a line of light at its foot.
    for y in range(-46, 62, 3):
        k.box(25.4, 25.55, y - .05, y + .05, 0, 1.15, STEEL)
    for z in (.35, .62, .89, 1.12):
        k.box(25.42, 25.52, -46, 62, z - .02, z + .03, STEEL)
    k.box(25.1, 25.35, -46, 62, 0, .14, CONC)
    k.box(25.05, 25.10, -46, 62, .03, .09, CYAN)
    k.box(-40, 26, 61.4, 62, 0, 1.2, STEEL)
    # The house on the left: its stalls, then the trays with their balconies.
    z = 5.4
    for f, o in ((3, 0.0), (4, 2.2), (3, 3.4), (4, 5.0)):
        tray(k, (-38, -13 + o, -44, 58), z, z + 4 * f, r, (1, 1, 1, 0), .9, tube=MAG if o == 2.2 else None)
        k.box(-37, -15 + o, -42, 56, z + 4 * f - .1, z + 4 * f + 2.2, 38, STEEL)
        z += 4 * f + 2.1
    k.box(-38, -17.5, -44, 58, 0, 5.4, CONC, STEEL)
    y = -43.0
    i = 0
    while y < 54:
        l = r.uniform(5.0, 8.5)
        c = r.randrange(4)
        k.box(-17.6, -17.4, y + .3, y + l - .3, .2, 3.5, LOGGIA)
        k.box(-17.5, -12.6, y - .12, y + .12, 0, 5.4, r.choice(PAINTS))
        k.box(-14.2, -13.3, y + .5, y + l * r.uniform(.5, .75), 0, 1.05, r.choice(PAINTS))
        k.box(-14.3, -13.2, y + .45, y + l * .72, 1.03, 1.10, STEEL)
        for j in range(3):
            k.box(-17.3, -16.9, y + .6, y + l - .6, .9 + j * .8, .95 + j * .8, STEEL)
            for q in range(5):
                if r.random() < .75:
                    v = lerp(y + .7, y + l - 1.1, q / 4)
                    k.box(-17.3, -16.95, v, v + .35, .95 + j * .8, 1.25 + j * .8 + r.uniform(0, .25), r.choice(PAINTS))
        k.box(-13.2, -12.9, y + .3, y + l - .3, 3.7, 5.0, SIGNS[c], STEEL)
        k.box(-13.0, -10.7, y + .15, y + l - .15, 3.42, 3.50, r.choice((CLOTH, TEAL, RUST, PLUM, CREAM)))
        k.box(-10.75, -10.66, y + .15, y + l - .15, 3.18, 3.50, r.choice((CLOTH, TEAL, RUST, PLUM)))
        for q in (.3, .7):
            k.box(-15.2, -15.0, lerp(y, y + l, q) - .5, lerp(y, y + l, q) + .5, 3.2, 3.3, WARM)
        if i % 2 == 0:
            c = r.randrange(4)
            blade(k, -13.4, y + l * .5, r.uniform(5.2, 6.5), r.uniform(10, 17), r.uniform(1.6, 2.6), 0, SIGNS[c], TUBES[c], .35)
        if r.random() < .5:
            k.box(-12.2, -11.4, y + .4, y + 1.3, 0, 1.9, r.choice((TEAL, RUST, CREAM)))
            k.box(-11.42, -11.36, y + .5, y + 1.2, .7, 1.75, r.choice((G_CYAN, SCREEN, G_ACID)))
        y, i = y + l, i + 1
    # Strings of lamps over the walk, a mast to hold them; a great blade further on.
    for y in range(-34, 60, 11):
        k.box(23.6, 23.9, y - .14, y + .14, 0, 6.6, STEEL)
        cable(k, (23.7, y, 6.5), (-12.6, y + r.uniform(-3, 3), 7.4), 1.3, .035, STEEL, 10)
        for q in range(1, 9):
            t = q / 9
            k.box(lerp(23.7, -12.6, t) - .11, lerp(23.7, -12.6, t) + .11, y - .11, y + .11, lerp(6.5, 7.4, t) - 5.2 * t * (1 - t) - .42, lerp(6.5, 7.4, t) - 5.2 * t * (1 - t) - .12, WARM if q % 4 else RED)
    # What stands about: benches, a kiosk, crates, a tree-box of light; people.
    for y in (-20, 2, 27, 44):
        k.box(20.6, 21.3, y, y + 3.2, .38, .48, STEEL)
        k.box(20.7, 21.2, y + .2, y + .4, 0, .4, CONC)
        k.box(20.7, 21.2, y + 2.8, y + 3.0, 0, .4, CONC)
    k.box(6.5, 10.5, 33, 38, 0, 3.1, LOGGIA, TEAL)
    k.box(5.6, 11.4, 32.2, 38.8, 3.05, 3.25, RUST)
    k.box(6.4, 10.6, 32.3, 32.5, 3.3, 4.7, G_CYAN, STEEL)
    for i in range(46):
        x, y = r.choice((r.uniform(-10.3, -6), r.uniform(-7, 20), r.uniform(-7, 8))), r.uniform(-16, 58)
        passant(k, x, y, 0, r.uniform(0, TAU), r, r.random() < .45)


# ---- Views ----

PAS = 122.0
NEFS = (0, 1, 2)
GLOWS = ((1.0, 0.10, 0.38), (0.10, 0.72, 1.0), (1.0, 0.52, 0.16), (1.0, 0.20, 0.08), (0.35, 0.35, 1.0))


def vue_bloc(st):
    """The megablock among its likes, from above at three quarters."""
    r = random.Random(4)
    blocks = [st.piece("casier", i) for i in (1, 2, 3, 4)]
    st.lay(st.piece("casier", 0, ecran=0, haut=88.0, montee=(-24, -34, -14, 2, 24, 50, 30, 6)), 0, 0, 18)
    low = lambda i, j: -150 if j < 2 else -90 if j < 3 else -40
    st.city(r, blocks, 10, {c: (lambda x, y: None) for c in ((0, 0), (-1, -1), (0, -1), (1, -1), (-1, 0), (-2, -1), (-1, -2), (0, -2), (-2, 0), (-2, -2), (1, -2))}, lambda x, y: y > -300 and abs(x) < 640, low=low)
    st.lanes(r, [((-PAS / 2, -200), (-PAS / 2, 900)), ((PAS / 2, -200), (PAS / 2, 900)), ((-300, -PAS / 2), (300, -PAS / 2))], (-120, -60, 30, 60), 34)
    st.streets(r, [(i - 0.5) * PAS for i in range(-2, 4)], [(j - 0.5) * PAS for j in range(-1, 6)], (-50, 10), 0.35)
    # What lights its own well.
    st.glow((2, 0, 20), 4e5, (1.0, 0.42, 0.14), 5)
    st.glow((-2, 2, -70), 6e5, (1.0, 0.10, 0.34), 5)
    st.look((-138, -186, 330), (2, 4, 70), 39)


def vue_tour(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-250, -800, 235), (0, 0, 342), 40)


def vue_couronne(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-105, -190, 560), (3, 0, 592), 36)


def fond(st, r):
    st.lay(st.piece("mat_", 0), 0, 0)
    blocks = [st.piece("casier", i) for i in range(1, 8)]
    keep = {(0, 0): lambda x, y: None, (4, 6): lambda x, y: st.lay(st.piece("dalle", 1), x, y, 0, 0.6), (-5, 8): lambda x, y: st.lay(st.piece("tambours", 0), x, y)}
    for i in range(12):
        keep[r.randrange(-14, 15), r.randrange(11, 28)] = lambda x, y, q=r.choice((("dalle", 1), ("dalle", 0), ("tambours", 0), ("mat_", 0))): st.lay(st.piece(*q), x, y, r.uniform(-90, 30), r.uniform(0, 6))
    st.city(r, blocks, 30, keep, seen=lambda x, y: y > -520 and abs(x) < 620 + (y + 500) * 1.0, mids=[st.piece("pile", 1, haut=190.0), st.piece("pile", 2, haut=170.0)], chance=0.07)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 6)], [(j - 0.5) * PAS for j in range(-4, 8)], (-20, 60))
    for z in (150, 260, 380, 500):
        st.glow((-34, -52, z), 2.5e5, r.choice(GLOWS))
    st.lanes(r, [((-PAS / 2, -500), (-PAS / 2, 2200)), ((PAS / 2, -500), (PAS / 2, 2200)), ((-900, 180), (900, 180))], (60, 130, 200), 40)


def district(st):
    r = random.Random(21)
    blocks = [st.piece("casier", i) for i in range(9)]
    mids = [st.piece("pile", i, haut=h) for i, h in enumerate((190.0, 240.0, 160.0, 210.0))]
    none = lambda x, y: None
    hero = {(3, 8): lambda x, y: st.lay(st.piece("mat_", 0), x, y), (0, 10): lambda x, y: st.lay(st.piece("dalle", 1), x, y, 0, -0.35), (7, 12): lambda x, y: st.lay(st.piece("dalle", 0, haut=640.0), x, y, 0, 0.5),
            (-1, 7): lambda x, y: st.lay(st.piece("tambours", 0), x, y), (8, 9): lambda x, y: st.lay(st.piece("tambours", 1, haut=330.0), x, y),
            (0, 2): none, (1, 2): none, (0, 3): none, (1, 3): none, (0, 1): none, (-1, 0): lambda x, y: st.lay(st.piece("casier", 4), x, y, -60)}
    for i in range(22):
        c = (r.randrange(-12, 26), r.randrange(13, 34))
        hero[c] = lambda x, y, q=r.choice((("mat_", 0), ("mat_", 1), ("dalle", 1), ("dalle", 0), ("tambours", 0))): st.lay(st.piece(*q), x, y, r.uniform(-120, 30), r.uniform(0, 6))
    st.look(EYE, AIM, 23)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 12)], [(j - 0.5) * PAS for j in range(0, 14)], (-30, 60))
    st.city(r, blocks, 36, hero, seen=lambda x, y: y > -200 and -460 - y * 0.6 < x < 500 + y * 1.3, mids=mids, chance=0.09)
    st.lanes(r, [((-PAS / 2, -100), (-PAS / 2, 3600)), ((PAS * 1.5, -100), (PAS * 1.5, 3600)), ((PAS * 0.5, -100), (PAS * 0.5, 2600))], (30, 64, 110), 60)
    st.lanes(r, [((PAS * 0.35, 100), (PAS * 0.35, 600)), ((PAS * 0.7, 100), (PAS * 0.7, 600)), ((-600, PAS * 2.5), (900, PAS * 2.5))], (-320, -220, -130, -60, 20, 130), 60)
    for y in (4.5, 7.5):
        st.lanes(r, [((-1500, y * PAS), (2500, y * PAS))], (60, 150, 170), 30)


EYE, AIM = (-104.0, -110.0, 214.0), (170.0, 520.0, 178.0)


def vue_terrasse(st):
    """At the height of a man, on a wet deck."""
    r = random.Random(12)
    st.lay(st.piece("terrasse", 0), 0, 0, 90)
    blocks = [st.piece("casier", i) for i in range(1, 9)]
    keep = {(0, 0): lambda x, y: None, (0, -1): lambda x, y: None, (1, 5): lambda x, y: st.lay(st.piece("mat_", 0), x - 20, y), (3, 7): lambda x, y: st.lay(st.piece("dalle", 1), x, y, 0, -.35), (2, 3): lambda x, y: st.lay(st.piece("tambours", 0), x, y, -60),
            (0, 1): lambda x, y: st.lay(blocks[2], x, y, -52, PI)}
    st.city(r, blocks, 24, keep, lambda x, y: y > -200 and abs(x) < 500 + y, [st.piece("pile", 1, haut=190.0)], .08, rise=(-36, 0))
    st.lanes(r, [((PAS / 2 - 4, -200), (PAS / 2 - 4, 1500)), ((-600, PAS * 1.5), (900, PAS * 1.5)), ((-900, PAS * 4.4), (1200, PAS * 4.4))], (70, 98, 116, 150), 60)
    st.streets(r, [(i - 0.5) * PAS for i in range(0, 6)], [(j - 0.5) * PAS for j in range(1, 8)], (0, 90))
    for y, c in ((-24, GLOWS[0]), (-4, GLOWS[2]), (14, GLOWS[1]), (34, GLOWS[0]), (50, GLOWS[2])):
        st.glow((-9.5, y, 98), 5.5e3, c, 1.2)
    st.look((9.5, -30, 91.75), (3.0, 40, 98.5), 23)


VIEWS = dict(bloc=("tantot", vue_bloc), tour=("soir", vue_tour, (10, 10)), couronne=("soir", vue_couronne, (6, 10)), jour=("jour", district), nuit=("nuit", district), terrasse=("nuit", vue_terrasse))
