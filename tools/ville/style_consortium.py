"""Style 3, "consortium": the yards. The city is built as ships are: thick steel plates cut to one profile, set on edge
side by side, a slot of light between two of them. No wall of theirs is upright: prows lean out over the canyons,
backs rake away, and what leans is held by a lattice leg a long way off. On top, red-brown landing decks, gantries that
straddle them, stacks and their smoke. Ochre marks the edge that leads."""
import math
import random
import kit
from kit import PI, TAU, facet, grown, lerp, rect, ring, square
from vitrine import ABYSS

(TOLE, OCHRE, PONT, HAZARD, FER, SLIT, FORGE, HARD, ROUGE, AMBER, DUST, CUVE, BOX1, BOX2, BOX3, DEEP, FUMEE, BRIQUE, COQUE, BLEU, SOMBRE, BRAISE, GRISE) = range(50, 73)
kit.TILE.update({m: 16 for m in range(50, 100)})
kit.STOREYS.update({SLIT, DEEP, FORGE})

GRIME, WORN, STAIN = (0.020, 0.015, 0.011), (0.40, 0.36, 0.31), (0.155, 0.070, 0.028)
COLD = ((0.0, (0.80, 0.92, 1.0)), (0.55, (1.0, 0.86, 0.62)), (0.85, (1.0, 0.60, 0.25)))
FIRE = ((0.0, (1.0, 0.52, 0.16)), (0.6, (1.0, 0.72, 0.40)), (0.9, (0.85, 0.94, 1.0)))

MATTERS = {
    GRISE: ("wall", dict(color=(0.300, 0.285, 0.262), panel=(12, 5), joint=0.10, rough=0.55, metal=0.1, jitter=0.12, streak=0.75, stain=0.5, wear=0.4)),
    TOLE: ("wall", dict(color=(0.135, 0.128, 0.122), panel=(12, 5), joint=0.10, rough=0.48, metal=0.25, jitter=0.16, streak=0.65, stain=0.45, wear=0.5)),
    SOMBRE: ("wall", dict(color=(0.060, 0.057, 0.055), panel=(6, 3), joint=0.08, rough=0.5, metal=0.3, streak=0.4, stain=0.4, wear=0.4)),
    OCHRE: ("wall", dict(color=(0.66, 0.31, 0.022), panel=(30, 24), joint=0.05, rough=0.5, jitter=0.03, streak=0.35, stain=0.35, wear=0.7)),
    BRIQUE: ("wall", dict(color=(0.36, 0.085, 0.040), panel=(8, 4), joint=0.07, rough=0.55, jitter=0.14, streak=0.7, stain=0.4, wear=0.5)),
    PONT: ("deck", dict(color=(0.50, 0.135, 0.068), panel=(10, 10), wet=0.0, rough=0.62, joint=0.11, jitter=0.16, stain=0.35, marks=((0.62, 0.50, 0.36), 30.0, 30.0, 0.55), wear=0.25)),
    HAZARD: ("hazard", dict(color=(0.78, 0.40, 0.03))),
    FER: ("wall", dict(color=(0.085, 0.075, 0.066), panel=(5, 5), joint=0.05, rough=0.5, metal=0.4, streak=0.3, stain=0.55, wear=0.5, dirt=0.3)),
    SLIT: ("wall", dict(color=(0.120, 0.114, 0.108), panel=(12, 4), joint=0.09, rough=0.5, metal=0.2, streak=0.6, stain=0.4, wear=0.4, windows=(6.0, 4.0, 5.3, 0.95, 1.7, 0.24, 6.0, COLD))),
    FORGE: ("wall", dict(color=(0.05, 0.045, 0.04), panel=(4, 4), windows=(4.0, 4.0, 3.7, 3.6, 0.2, 1.6, 6.0, FIRE))),
    DUST: ("wall", dict(color=(0.31, 0.245, 0.180), panel=(9, 6), rough=0.7, streak=0.7, stain=0.5)),
    CUVE: ("wall", dict(color=(0.30, 0.27, 0.23), panel=(5, 3), joint=0.05, rough=0.45, metal=0.2, stain=0.6)),
    BOX1: ("wall", dict(color=(0.60, 0.28, 0.03), panel=(0.6, 20), joint=0.10, rough=0.55, jitter=0.03, stain=0.5)),
    BOX2: ("wall", dict(color=(0.30, 0.07, 0.035), panel=(0.6, 20), joint=0.10, rough=0.55, jitter=0.03, stain=0.5)),
    BOX3: ("wall", dict(color=(0.24, 0.235, 0.22), panel=(0.6, 20), joint=0.10, rough=0.55, jitter=0.03, stain=0.5)),
    BLEU: ("wall", dict(color=(0.07, 0.125, 0.15), panel=(0.6, 20), joint=0.10, rough=0.55, jitter=0.03, stain=0.5)),
    DEEP: ("wall", dict(color=(0.190, 0.165, 0.140), panel=(12, 8), streak=0.9, stain=0.6, windows=(9.0, 8.0, 4.6, 1.0, 3.0, 0.22, 9.0, FIRE))),
    HARD: ("neon", dict(color=(0.86, 0.95, 1.0), light=70.0, day=0.35)),
    AMBER: ("neon", dict(color=(1.0, 0.50, 0.08), light=16.0, day=0.5)),
    ROUGE: ("neon", dict(color=(1.0, 0.05, 0.015), light=26.0, day=0.6)),
    BRAISE: ("neon", dict(color=(1.0, 0.27, 0.035), light=26.0, day=0.6)),
    COQUE: ("wall", dict(color=(0.34, 0.33, 0.31), panel=(4, 3), joint=0.05, rough=0.4, metal=0.2, stain=0.35, wear=0.5)),
    FUMEE: ("smoke", dict(color=(0.55, 0.46, 0.38), thick=0.30)),
}
MATTERS.update({30: MATTERS[SLIT], 31: MATTERS[SLIT], 32: MATTERS[DUST], 33: MATTERS[SLIT], 34: MATTERS[SOMBRE], 35: MATTERS[PONT], 36: MATTERS[CUVE], 37: MATTERS[FER],
                38: ("wall", dict(color=(0.095, 0.088, 0.080), panel=(1.6, 0.6), joint=0.12, rough=0.5, metal=0.4, stain=0.5)), 39: MATTERS[DEEP], 40: MATTERS[COQUE], 41: MATTERS[AMBER], 42: MATTERS[HARD], 43: MATTERS[SOMBRE]})
STYLE = dict(numero=3, mur=TOLE, fonds=(SLIT, SLIT), metal=FER)
MACHINE = 38

DAY = dict(
    night=0.0, windows=0.30, sun=(-0.80, -0.34, 0.44), power=8.5, sunlight=(1.0, 0.76, 0.50), soft=1.6, fill=0.85,
    foot=(0.70, 0.545, 0.375), glow=(1.45, 1.02, 0.60), top=(0.22, 0.25, 0.27), cloud1=(0.40, 0.345, 0.28), cloud2=(1.35, 1.02, 0.66), cover=1.0, cloud=0.7, spread=3.0,
    haze=(1 / 3500, 260.0, 90.0), mist=(1 / 8500, 165.0, 30.0), deep=((0.070, 0.024, 0.008), (0.016, 0.013, 0.012)), lid=(0.090, 0.066, 0.044), well=(40.0, -520.0), lift=0.20,
    bloom=0.10, over=2.2, exposure=0.0, look="AgX - High Contrast")
NIGHT = dict(
    night=1.0, windows=1.0, sun=(-0.5, -0.6, 0.62), power=0.24, sunlight=(0.62, 0.68, 0.80), soft=14.0, fill=3.4,
    foot=(0.085, 0.042, 0.024), glow=(0.260, 0.095, 0.030), top=(0.010, 0.010, 0.014), cloud1=(0.030, 0.021, 0.018), cloud2=(0.170, 0.066, 0.026), cover=1.0, cloud=0.8, spread=2.0,
    haze=(1 / 2600, 240.0, 90.0), mist=(1 / 8500, 165.0, 30.0), deep=((0.330, 0.085, 0.014), (0.090, 0.028, 0.012)), lid=(0.040, 0.020, 0.012), well=(-40.0, -680.0),
    quarters=((0.140, 0.056, 0.020), (0.046, 0.038, 0.036)), bloom=0.15, over=1.6, exposure=0.6, corner=0.4, look="AgX - High Contrast", streets=1.0)
DUSK = dict(
    night=1.0, windows=1.0, sun=(-0.93, 0.10, 0.20), power=3.6, sunlight=(1.0, 0.44, 0.17), soft=2.5, fill=1.2,
    foot=(0.33, 0.175, 0.110), glow=(1.60, 0.66, 0.20), top=(0.055, 0.060, 0.085), cloud1=(0.120, 0.080, 0.075), cloud2=(1.35, 0.48, 0.15), cover=1.0, cloud=0.7, spread=3.0,
    haze=(1 / 2900, 260.0, 90.0), mist=(1 / 8500, 165.0, 30.0), deep=((0.280, 0.072, 0.013), (0.075, 0.028, 0.016)), lid=(0.070, 0.036, 0.024), well=(-20.0, -600.0),
    bloom=0.13, over=2.0, exposure=0.25, corner=0.3, look="AgX - High Contrast", streets=0.7)
MOODS = dict(nuit=NIGHT, jour=DAY, soir=DUSK)


# ---- Words ----

def tole(k, prof, y0, y1, side=TOLE, edge=TOLE, top=PONT):
    """A plate on edge: a profile (x, z), counter-clockwise seen from -y, as thick as from y0 to y1."""
    n = len(prof)
    v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
    f = [(tuple(range(n)), side, 0, None), (tuple(reversed(range(n, 2 * n))), side, 0, None)]
    for i in range(n):
        j = (i + 1) % n
        c = (j, i, n + i, n + j)
        f.append((c, k.matter(c, v, edge, top, SOMBRE), 0, None))
    k.put(v, f)


def across(prof, z):
    """Where a level cuts a profile: from x to x."""
    xs = [lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(prof, prof[1:] + prof[:1]) if min(a[1], b[1]) <= z < max(a[1], b[1])]
    return (min(xs), max(xs)) if len(xs) > 1 else None


def lattice(k, a, b, w, h, n, mat=FER, r=0.35):
    """A truss from a to b: four chords, the zigzag between them."""
    from mathutils import Matrix, Vector
    a, d = Vector(a), Vector(b) - Vector(a)
    z = d.normalized()
    x = Vector((1, 0, 0)) if abs(z.z) > 0.99 else Vector((z.y, -z.x, 0)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = a
    l = d.length
    with k.frame(m):
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        for q in c:
            k.box(q[0] - r, q[0] + r, q[1] - r, q[1] + r, 0, l, mat)
        for i in range(n):
            for j in range(4):
                p, q = c[j], c[(j + 1) % 4]
                if (i + j) % 2:
                    p, q = q, p
                k.bar((*p, l * i / n), (*q, l * (i + 1) / n), r * 1.1, r * 1.1, mat)
        for i in range(0, n + 1, 2):
            for j in range(4):
                p, q = c[j], c[(j + 1) % 4]
                k.bar((*p, min(l * i / n, l - .1)), (*q, min(l * i / n, l - .1)), r, r, mat)


def crane(k, x, y, z, h, reach, turn, r, paint=None):
    """A tower crane: its mast, its boom, its stay, what hangs from it."""
    paint = paint or r.choice((OCHRE, BRIQUE, FER))
    lattice(k, (x, y, z), (x, y, z + h), 3.4, 3.4, max(4, int(h / 4)), paint, 0.28)
    with k.at(x, y, z + h, turn):
        k.box(-2.6, 2.6, -2.6, 2.6, -0.3, 2.6, FER, FER)
        k.box(1.5, 5.0, -4.6, -2.0, -1.4, 1.8, COQUE, FER)
        lattice(k, (-reach * 0.34, 0, 3.2), (reach, 0, 3.2), 2.6, 2.6, int(reach / 3.4), paint, 0.24)
        k.box(-reach * 0.36, -reach * 0.24, -2.4, 2.4, -1.5, 3.6, SOMBRE, FER)
        k.bar((0, 0, 2), (0, 0, 13), 1.2, 1.2, OCHRE)
        for q in (reach * 0.55, reach * 0.9, -reach * 0.3):
            k.bar((0, 0, 13), (q, 0, 4.4), 0.22, 0.22, FER)
        q = reach * r.uniform(0.55, 0.85)
        d = r.uniform(12, 30)
        for s in (-0.7, 0.7):
            k.bar((q + s, 0, 2), (q + s, 0, 2 - d), 0.12, 0.12, FER)
        k.box(q - 1.6, q + 1.6, -1, 1, -d, 2 - d, HAZARD, FER)
        k.box(q - 5, q + 5, -1.6, 1.6, -d - 4.6, -d - 1.6, r.choice((BOX1, BOX2, BOX3)))
        k.box(reach - .3, reach + .3, -.3, .3, 4.6, 5.3, ROUGE)
        k.box(-.4, .4, -.4, .4, 13, 13.8, ROUGE)


def gantry(k, x, y0, y1, z, h, r, load=True):
    """What straddles a bay, across y: two pairs of raking legs, two girders, the trolley between."""
    for y, s in ((y0, -1), (y1, 1)):
        for d in (-1, 1):
            k.bar((x + d * 9, y, z), (x + d * 3.2, y, z + h), 1.7, 1.7, OCHRE)
        k.box(x - 10.5, x + 10.5, y - 1.2, y + 1.2, z - .2, z + 1.8, HAZARD, FER)
        k.box(x - 6.4, x + 6.4, y - 0.6, y + 0.6, z + h * 0.42, z + h * 0.42 + 1.3, OCHRE)
    for d in (-3.2, 3.2):
        lattice(k, (x + d, y0 - 8, z + h + 1.6), (x + d, y1 + 8, z + h + 1.6), 2.0, 3.6, int((y1 - y0 + 16) / 4.0), OCHRE, 0.3)
    y = r.uniform(lerp(y0, y1, 0.3), lerp(y0, y1, 0.7))
    k.box(x - 5.4, x + 5.4, y - 3.4, y + 3.4, z + h + 3.2, z + h + 6.0, SOMBRE, FER)
    k.box(x - 2, x + 2, y - 7, y - 3.6, z + h - 3.4, z + h + 0.2, COQUE, FER)
    for d in (-3, 3):
        k.box(x + d - .7, x + d + .7, y - 0.4, y + 0.4, z + h - 0.7, z + h - 0.2, HARD)
    if load:
        for d in (-2.5, 2.5):
            k.bar((x + d, y, z + h + 3), (x + d, y, z + h * 0.62), 0.14, 0.14, FER)
        k.box(x - 6, x + 6, y - 1.5, y + 1.5, z + h * 0.62 - 3, z + h * 0.62, r.choice((BOX1, BOX2, BLEU)))


def chimney(k, x, y, z, r0, h, smoke=1.0, r=None):
    """A stack: its foot, its hoops, its black mouth; smoke on cards that face the south."""
    r = r or random.Random(int(x * 13 + y * 7))
    prof = [(r0 * 1.5, z - 1), (r0 * 1.5, z + h * 0.10), (r0, z + h * 0.2), (r0 * 0.86, z + h * 0.93), (r0 * 1.06, z + h * 0.94), (r0 * 1.06, z + h), (r0 * 0.8, z + h), (r0 * 0.7, z + h - 1.5)]
    k.lathe(prof, 16, [DUST, DUST, TOLE, SOMBRE, SOMBRE, SOMBRE, BRAISE], (x, y))
    for i in range(3):
        q = lerp(0.32, 0.86, i / 2)
        R = r0 * lerp(1, 0.86, q)
        k.hoop([(R - .1, z + h * q), (R + 1.5, z + h * q), (R + 1.5, z + h * q + .35), (R - .1, z + h * q + .35)], 16, FER, (x, y))
        k.hoop([(R + 1.35, z + h * q + 1.2), (R + 1.5, z + h * q + 1.2), (R + 1.5, z + h * q + 1.35), (R + 1.35, z + h * q + 1.35)], 16, OCHRE, (x, y))
    k.hoop([(r0 * .885, z + h * .70), (r0 * .97, z + h * .70), (r0 * .95, z + h * .80), (r0 * .87, z + h * .80)], 16, OCHRE, (x, y))
    k.box(x - r0 * 1.12, x - r0 * 0.9, y - .5, y + .5, z, z + h * .95, FER)
    k.box(x - .5, x + .5, y - r0 * 1.12, y - r0 * 0.98, z + h * .955, z + h * .985, ROUGE)
    if smoke:
        k.stacks = getattr(k, "stacks", []) + [(x, y, z + h, r0 * smoke)]


def fumee(k, p, s):
    """A plume, for a stack one metre wide: cards one behind another, wider and thinner as the wind takes them."""
    r = random.Random(s)
    k.into = "body"
    lean, tall = r.uniform(5, 13), r.uniform(12, 20)
    for i in range(9):
        t = i / 8
        a = 1.5 + 5.0 * t
        cx, cz, cy, b = lean * t ** 1.5 + r.uniform(-.4, .4) * t, a * .5 + tall * t ** .85, i * .25, r.uniform(-.2, .2)
        k.put([(cx - a, cy - b * a, cz - a), (cx + a, cy + b * a, cz - a), (cx + a, cy + b * a, cz + a), (cx - a, cy - b * a, cz + a)], [((0, 1, 2, 3), FUMEE, 0, None)])


def boxes(k, p, z, r, most=4):
    """Rows of freight, by lots of one colour."""
    x0, x1, y0, y1 = p
    nx, ny = max(1, int((x1 - x0) / 12.8)), max(1, int((y1 - y0) / 2.9))
    for i in range(nx):
        c = r.choice((BOX1, BOX2, BOX3, BLEU, BOX3, BOX2))
        t = r.randint(1, most)
        for j in range(ny):
            if r.random() < 0.3:
                c = r.choice((BOX1, BOX2, BOX3, BOX3))
                t = r.randint(0, most)
            if t:
                x, y = x0 + 12.8 * i, y0 + 2.9 * j
                k.box(x, x + 12.2, y, y + 2.55, z - .1, z + 2.7 * t, c)


def ship(k, x, y, z, turn, r, s=1.0):
    """A freighter at rest: a low hull, square shoulders, four pods."""
    from mathutils import Matrix
    with k.at(x, y, z, turn), k.frame(Matrix.Scale(s, 4)):
        tole(k, [(-15, 3.2), (11, 2.6), (17, 4.6), (16, 6.2), (9, 8.4), (-13, 8.4), (-16.5, 6)], -4.2, 4.2, COQUE, COQUE, COQUE)
        tole(k, [(-12, 3.6), (4, 3.6), (7, 5.6), (4, 7.2), (-12, 7.2)], -6.6, 6.6, r.choice((OCHRE, BRIQUE, COQUE)), COQUE, COQUE)
        k.box(9.4, 14.0, -2.6, 2.6, 6.4, 7.5, SLIT, COQUE)
        for sx in (-10, 3):
            for sy in (-8.4, 8.4):
                k.box(sx - 3.8, sx + 3.8, sy - 1.9, sy + 1.9, 2.6, 6.6, SOMBRE, COQUE)
                k.box(sx - 2.6, sx + 2.6, sy - 1.2, sy + 1.2, 2.3, 2.7, FER)
                k.box(sx - .4, sx + .4, sy - .4, sy + .4, -0.1, 3, FER)
        k.box(-17.0, -16.0, -3, 3, 4.2, 7.2, BRAISE)
        k.box(-8, 3, -2.6, 2.6, 8.2, 9.6, MACHINE, FER)


def bay(k, p, z, r, full=True):
    """A place to land: a sunk plate, stripes at its rim, lamps at its corners."""
    x0, x1, y0, y1 = p
    k.box(x0, x1, y0, y1, z - .3, z + .25, HAZARD, HAZARD)
    k.box(x0 + 1.4, x1 - 1.4, y0 + 1.4, y1 - 1.4, z - .3, z + .32, PONT, PONT)
    cx, cy, q = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0) * 0.3
    k.hoop([(q, z + .3), (q + .8, z + .3), (q + .8, z + .37), (q, z + .37)], 28, COQUE, (cx, cy))
    k.box(cx - q, cx + q, cy - .35, cy + .35, z + .3, z + .36, OCHRE)
    for x in (x0 + .4, x1 - .4):
        for y in (y0 + .4, y1 - .4):
            k.box(x - .5, x + .5, y - .5, y + .5, z, z + 1.5, FER)
            k.box(x - .55, x + .55, y - .55, y + .55, z + 1.1, z + 1.4, AMBER)
    if full:
        ship(k, cx, cy, z + .3, r.choice((0, PI, .3)), r, min(x1 - x0, y1 - y0) / 27)


def mast(k, x, y, z, h):
    """A flood light: a lattice, a rack of lamps."""
    lattice(k, (x, y, z), (x, y, z + h), 1.3, 1.3, max(3, int(h / 3)), FER, 0.12)
    k.box(x - 2.3, x + 2.3, y - .5, y + .5, z + h, z + h + 1.5, FER)
    for i in range(3):
        k.box(x - 1.8 + 1.4 * i, x - .9 + 1.4 * i, y - .75, y - .45, z + h + .3, z + h + 1.2, HARD)


def mouth(k, x, w, y0, h, out, lit=FORGE):
    """On a wall: the mouth of a hall, deep in a hood, its door half up."""
    k.box(x - w / 2, x + w / 2, y0, y0 + h, -.3, .25, lit)
    k.plate([(x - w / 2 - 2, y0 - 1.5), (x - w / 2, y0 - 1.5), (x - w / 2, y0 + h), (x - w / 2 - 2, y0 + h + 2)], -.3, out, TOLE, TOLE)
    k.plate([(x + w / 2, y0 - 1.5), (x + w / 2 + 2, y0 - 1.5), (x + w / 2 + 2, y0 + h + 2), (x + w / 2, y0 + h)], -.3, out, TOLE, TOLE)
    k.plate([(x - w / 2 - 2, y0 + h + 2), (x - w / 2, y0 + h), (x + w / 2, y0 + h), (x + w / 2 + 2, y0 + h + 2)], -.3, out + 1.2, OCHRE, OCHRE)
    k.box(x - w / 2, x + w / 2, y0 - 1.5, y0, -.3, out + 2.0, HAZARD, PONT)
    k.box(x - w / 2, x + w / 2, y0 + h * .72, y0 + h, .2, .8, SOMBRE)
    for i in range(max(1, int(w / 7))):
        q = x - w / 2 + w * (i + .5) / max(1, int(w / 7))
        k.box(q - .25, q + .25, y0, y0 + h, .2, .6, FER)
        k.box(q - .9, q + .9, y0 + h - .6, y0 + h - .2, out - 1, out - .4, HARD)


def flank(k, prof, y, face, z0, z1, r, rich=1.0, step=17.0):
    """The flat of a plate made to live: raking ribs, sunk and standing caissons, slits of light, mains, by storeys.
    y: where it lies, face: -1 looks to -y, +1 to +y."""
    def put(x0, x1, a, b, d, mat):
        k.box(x0, x1, min(y - face * .3, y + face * d), max(y - face * .3, y + face * d), a, b, mat, SOMBRE)
    z = z0
    while z < z1 - 5:
        h = min(r.choice((9, 13, 17, 21)), z1 - z)
        lo, hi = across(prof, z + .5), across(prof, z + h - .5)
        if not lo or not hi:
            z += h
            continue
        x0, x1 = max(lo[0], hi[0]) + 1.5, min(lo[1], hi[1]) - 1.5
        if x1 - x0 > 6:
            # A ledge that runs from end to end.
            put(x0 - .5, x1 + .5, z + h - 1.2, z + h - .1, 1.5, SOMBRE)
            n = max(1, round((x1 - x0) / step / r.uniform(.8, 1.25)))
            cuts = [x0] + sorted(lerp(x0, x1, (i + r.uniform(-.24, .24)) / n) for i in range(1, n)) + [x1]
            for a, b in zip(cuts, cuts[1:]):
                w, what = b - a, r.random()
                if w < 3.5:
                    continue
                if what < .30:
                    put(a + .6, b - .6, z + .8, z + h - 1.8, r.uniform(1.0, 2.6), SLIT)
                elif what < .50:
                    d = r.uniform(.8, 2.2)
                    put(a + .6, b - .6, z + .8, z + h - 1.8, d, TOLE)
                    put(a + 1.6, b - 1.6, z + h * .35, z + h * .35 + 2.2, d + .5, MACHINE)
                elif what < .64:
                    m = max(2, int(w / 2.6))
                    for i in range(m):
                        q = lerp(a + 1, b - 1, (i + .5) / m)
                        put(q - .45, q + .45, z + .3, z + h - 1.2, 1.8, FER)
                elif what < .74:
                    for i in range(3):
                        q = lerp(a + 1.5, b - 1.5, i / 2)
                        k.pipe([(q, y + face * 1.0, z), (q, y + face * 1.0, z + h - .5)], .6, 7, r.choice((FER, CUVE, BRIQUE)))
                elif what < .82 and w > 8 and rich > .5:
                    c = [(0, 0), (1, 0)] if face < 0 else [(1, 0), (0, 0)]
                    with k.wall((c[0][0], y), (c[1][0], y)):
                        mouth(k, (a + b) / 2 * (1 if face < 0 else -1) + (0 if face < 0 else 1), min(w - 6, 18), z + 1.5, min(h - 5, 8), 3.4)
                elif what < .87:
                    put(a + .6, b - .6, z + .8, z + h - 1.8, .9, OCHRE if r.random() < .6 else BRIQUE)
        z += h


def edge(k, a, b, y0, y1, mat=OCHRE, thick=.5, inset=0.0):
    """A band laid along an edge of a plate, from a to b (x, z)."""
    k.bar((a[0], (y0 + y1) / 2, a[1]), (b[0], (y0 + y1) / 2, b[1]), y1 - y0 + .5 - 2 * inset, thick * 2, mat)


def ribs(k, a, b, y0, y1, n, out, mat=SOMBRE):
    """Fins across a leaning face, from a to b (x, z), standing out by `out` toward -x."""
    l = math.dist(a, b)
    nx, nz = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
    if nx > 0:
        nx, nz = -nx, -nz
    for i in range(n):
        y = lerp(y0 + .8, y1 - .8, i / max(1, n - 1))
        tole(k, [a, (a[0] + nx * out * .3, a[1] + nz * out * .3), (b[0] + nx * out, b[1] + nz * out), b], y - .35, y + .35, mat, mat, mat)


# ---- The megablock ----

def deeps(k, x0, x1, y0, y1, r, down=-1000.0, top=2.0):
    """The walls under the block: raking fins, mains, shelves of works, furnace light."""
    c = rect(x0, x1, y0, y1)
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        l = math.dist(a, b)
        with k.wall(a, b):
            for j in range(6):
                u = lerp(2, l - 2, j / 5)
                with k.upright():
                    k.loft([(rect(u - .9, u + .9, -1, .3), down), (rect(u - .9, u + .9, -5.5, .3), 6), (rect(u - .9, u + .9, -5.5, .3), 14), (rect(u - .9, u + .9, -1, .3), 24)], SOMBRE, SOMBRE, SOMBRE)
            z = top
            while z > down:
                u, w, what = r.uniform(0, l * .5), r.uniform(.3, .9) * l, r.random()
                e = min(l, u + w)
                if what < .4:
                    k.box(u, e, z, z + 1.6, -.2, r.uniform(2, 6), r.choice((SOMBRE, FER, BRIQUE)), SOMBRE)
                    if r.random() < .45:
                        k.box(u + .5, e - .5, z - .4, z - .1, 1.2, 1.7, AMBER)
                elif what < .7:
                    for j in range(r.choice((2, 3))):
                        k.pipe([(0, z - 2.6 * j, 1.4), (l, z - 2.6 * j, 1.4)], 1.1, 7, r.choice((FER, CUVE, BRIQUE, FER)))
                elif what < .86:
                    k.box(u, min(l, u + r.uniform(12, 34)), z, z + 8, -.2, 1.0, FORGE)
                    k.box(u - 1, min(l, u + 36), z + 8, z + 9.4, -.2, 4.5, SOMBRE)
                else:
                    k.box(u, e, z, z + 7, -.2, 2.2, MACHINE)
                z -= r.uniform(9, 17) * (1 - min(z, 0) / 230)


def cale(k, p, s):
    """The slip: five plates side by side, their prows out over the canyon at one end, their castles at the other;
    the middle ones lower, which makes a berth, a gantry astride it."""
    r = random.Random(s * 13 + 2)
    h = p.get("haut", 74.0)
    e = 43.0
    k.box(-e, e, -e, e, ABYSS, 22, DEEP, SOMBRE)
    deeps(k, -e, e, -e, e, r)
    cuts = [-46, -29, -25.5, -8.5, -5, 17, 20.5, 33, 36, 46] if s % 2 else [-46, -36, -33, -13, -9.5, 9, 12.5, 26, 29.5, 46]
    slots = list(zip(cuts[::2], cuts[1::2]))
    low = (1, 2) if s % 2 else (1, 2)
    # The heart of it, dark, seen in the slots; a line of light down each.
    k.box(-e + 6, e - 4, -44, 44, 10, h - 18, SOMBRE, SOMBRE)
    for (a, b), (c, d) in zip(slots, slots[1:]):
        k.box(-e + 2, -e + 6.5, (b + c) / 2 - .25, (b + c) / 2 + .25, 18, h - 12, AMBER if r.random() < .6 else HARD)
        k.box(e - 4.5, e - 3, (b + c) / 2 - .3, (b + c) / 2 + .3, 20, h - 12, AMBER)
        for i in range(4):
            k.pipe([(-e + 4, (b + c) / 2, h - 11 + i * 0.1 - i * 7), (e - 2, (b + c) / 2, h - 11 - i * 7)], .9, 6, FER)
    decks = []
    for i, (y0, y1) in enumerate(slots):
        berth = i in low
        d = h - 14 if berth else h + r.uniform(-4, 9)
        nose = -52 - (r.uniform(0, 3.5) if berth else r.uniform(-7, 2))
        back = r.uniform(16, 24) if not berth else r.uniform(27, 32)
        top = d + (r.uniform(24, 48) if not berth else r.uniform(12, 18))
        if i == p.get("tour", (s * 3) % 5):
            top += 26
        prof = [(-36, 14), (43, 14), (47, 30), (47, top - 14), (43, top), (back + 9, top), (back + 2, top - 6), (back - 4, d), (nose + 5, d), (nose, d - 4), (nose + 1.5, d - 12), (-43, 34)]
        tole(k, prof, y0, y1, *[GRISE if (i + s) % 2 else TOLE] * 2)
        decks.append((d, nose, back, top))
        # The leading edge: ochre; fins under it.
        edge(k, (nose, d - 4), (nose + 1.5, d - 12), y0, y1, OCHRE if not berth or s % 3 else HAZARD)
        edge(k, (nose + 5, d), (nose, d - 4), y0, y1, OCHRE)
        ribs(k, (-43, 34), (nose + 1.8, d - 13), y0, y1, max(3, int((y1 - y0) / 4)), 2.4)
        k.box(nose + 1.5, nose + 2.4, y0 + 1, y1 - 1, d - 12.6, d - 12.0, HARD if berth else AMBER)
        # The castle: a raked face of slits, a bridge on its brow.
        w = y1 - y0
        n = max(2, int((top - d) / 8))
        for j in range(n):
            a, b = j / n, (j + .62) / n
            xa, xb = lerp(back - 4, back + 2, a), lerp(back - 4, back + 2, b)
            za, zb = lerp(d, top - 6, a), lerp(d, top - 6, b)
            tole(k, [(xa + 3, za + .8), (xb + 3, zb), (xb - 1.4, zb), (xa - 1.4, za + .8)], y0 + 1.2, y1 - 1.2, TOLE, SLIT, SOMBRE)
        k.box(back + 1, back + 12, y0 - .8, y1 + .8, top - 1, top + 3.4, SLIT, SOMBRE)
        k.box(back - .5, back + 12.6, y0 - 1.3, y1 + 1.3, top + 3.2, top + 4.2, TOLE, SOMBRE)
        k.box(back + 10, 46, y0 + 1, y1 - 1, top - .2, top + 2.6, MACHINE, FER)
        for j in range(r.choice((1, 2, 3))):
            k.mast(r.uniform(back + 4, 42), r.uniform(y0 + 2, y1 - 2), top + 3, .4, r.uniform(9, 28))
        k.box(back + 6, back + 6.8, y0 + 1, y0 + 1.8, top + 4, top + 5, ROUGE)
        # The back of the ship: mains and fins down to the canyon.
        for j in range(max(2, int(w / 5))):
            y = lerp(y0 + 2, y1 - 2, j / max(1, int(w / 5) - 1))
            if j % 2:
                k.pipe([(48.2, y, 6), (48.2, y, top - 18), (44.5, y, top - 8)], 1.0, 8, r.choice((CUVE, BRIQUE, FER)))
            else:
                k.box(46.6, 49.4, y - .6, y + .6, 24, top - 15, FER)
        z = 34
        while z < top - 20:
            k.box(46.5, 48.2, y0 + .8, y1 - .8, z, z + 5, SLIT if r.random() < .5 else TOLE)
            z += 9
    # Flanks on the street (the outermost plates), and what shows of the castles over the berth.
    for i, face in ((0, -1), (4, 1)):
        d, nose, back, top = decks[i]
        prof = [(-36, 14), (43, 14), (47, 30), (47, top - 14), (43, top), (back + 9, top), (back + 2, top - 6), (back - 4, d), (nose + 5, d), (nose, d - 4), (nose + 1.5, d - 12), (-43, 34)]
        y = slots[i][0] if face < 0 else slots[i][1]
        flank(k, prof, y, face, 16, d - 6, r)
        flank(k, [(back - 2, d - 6), (46, d - 6), (46, top - 2), (back + 4, top - 2)], y, face, d - 6, top - 3, r, .4, 11)
        k.bar((nose + 3, y + face * .3, d - 2.2), (back - 3, y + face * .3, d - 2.2), .9, 2.6, OCHRE)
    # The berth: two landing places on the red deck, a ship on one; the gantry over them.
    b0, b1 = slots[low[0]], slots[low[1]]
    d = decks[low[0]][0]
    k.box(-48, 24, b0[1] - .5, b1[0] + .5, d - 3, d + .05, SOMBRE, PONT)
    y0, y1 = b0[0] + 2.0, b1[1] - 2.0
    bay(k, (-46, -14, y0 + 1, y1 - 1), d, r, True)
    bay(k, (-8, 22, y0 + 1, y1 - 1), d, r, s % 2 == 0)
    gantry(k, r.uniform(-12, -4), b0[0] - 5, b1[1] + 5, max(decks[0][0], decks[3][0]) - 1, 21, r)
    for j in range(6):
        k.box(lerp(-47, 20, j / 5), lerp(-47, 20, j / 5) + 1.2, y0 - 1.4, y0 - .4, d, d + .7, HARD if j % 2 else AMBER)
    # On the high plates: freight, tanks, plant.
    for i in (0, 3, 4):
        dd, nose, back, top = decks[i]
        y0, y1 = slots[i]
        k.box(nose + 5, back - 5, y0 + .1, y0 + .6, dd - .1, dd + 1.3, OCHRE if i != 3 else FER)
        k.box(nose + 5, back - 5, y1 - .6, y1 - .1, dd - .1, dd + 1.3, FER)
        w = y1 - y0
        kind = (s + i) % 3
        if kind == 0:
            boxes(k, (nose + 9, back - 8, y0 + 1.6, y1 - 1.2), dd, r)
        elif kind == 1:
            m = int((back - nose - 16) / (w * .62 + 1.5))
            for j in range(m):
                x = nose + 10 + (j + .5) * (w * .62 + 1.5)
                q = w * .30
                k.lathe([(q, dd - .2), (q, dd + 9), (q * .75, dd + 11), (0, dd + 11.6)], 14, [CUVE, CUVE, FER], (x, (y0 + y1) / 2))
                k.hoop([(q, dd + 6.2), (q + .9, dd + 6.2), (q + .9, dd + 6.5), (q, dd + 6.5)], 14, FER, (x, (y0 + y1) / 2))
            k.pipe([(nose + 9, (y0 + y1) / 2, dd + 12.4), (back - 2, (y0 + y1) / 2, dd + 12.4)], .7, 8, BRIQUE)
        else:
            x = nose + 10
            while x < back - 14:
                l = r.uniform(9, 16)
                k.box(x, x + l, y0 + 1.6, y1 - 1.6, dd - .2, dd + r.uniform(3, 8), r.choice((MACHINE, TOLE, SLIT, DUST)), SOMBRE, bevel=.4)
                x += l + 2.4
        mast(k, nose + 6.5, y0 + 1.4, dd, 13)
    crane(k, r.uniform(-6, 6), (slots[3][0] + slots[3][1]) / 2 + 1, decks[3][0], 40, 44, r.choice((PI * .8, -PI * .35, PI * 1.15)), r)
    # The stacks, behind the castles.
    if s % 3 != 1:
        i = 4 if s % 2 else 0
        y = (slots[i][0] + slots[i][1]) / 2
        for j in range(2):
            chimney(k, 38 - 10.5 * j, y + (1 if j else -1), decks[i][3], 3.2, 46 - 12 * j, 1.0, r)


# ---- Towers ----

def etrave(k, p, s):
    """The prow: three plates, the middle one the highest, leaning out four tenths of their height over nothing;
    a lattice leg, alone in front, takes the weight of the head. Between them, a gate for ships."""
    r = random.Random(s * 5 + 1)
    t = p.get("haut", 520.0)
    q = t / 520

    def prof(f, d, e=0.0):
        return [(x * 1.0 + d, z * q * f + e) for x, z in ((22, 0), (84, 0), (80, 60), (54, 210), (40, 330), (33, 470), (20, 520), (-46, 520), (-80, 490), (-86, 436), (-76, 392), (-14, 236), (12, 110))]
    k.box(-24, 82, -44, 44, ABYSS, 70, DEEP, PONT)
    plates = [((-10, 10), prof(1, 0)), ((-29, -13), prof(.86, 9)), ((13, 27), prof(.93, 4))]
    # The heart, seen in the slots, and its light.
    k.box(18, 38, -14, 14, 40, t * .80, SOMBRE, SOMBRE)
    for y in (-11.5, 11.5):
        a = [(8, 130), (-16, 236), (-72, 388)]
        for u, v in zip(a, a[1:]):
            k.bar((u[0] + 5, y, u[1] * q), (v[0] + 9, y, v[1] * q), .8, .8, HARD if s % 2 == 0 else AMBER)
        k.box(39, 40, y - .4, y + .4, 200 * q, 440 * q, AMBER)
    for (y0, y1), pr in plates:
        tole(k, pr, y0, y1, *[GRISE if y0 == -10 else TOLE] * 2)
        # The leading edge, from the knee to the brow.
        for u, v, m in ((9, 10, OCHRE), (8, 9, OCHRE), (7, 8, HAZARD), (10, 11, OCHRE)):
            a, b = pr[v], pr[u]
            edge(k, a, b, y0 + 2, y1 - 2, m, .5)
        ribs(k, pr[12], pr[11], y0, y1, max(3, int((y1 - y0) / 5)), 2.6)
        ribs(k, pr[11], pr[10], y0, y1, max(3, int((y1 - y0) / 5)), 2.6)
        # Its brow: a bridge of glass slits, plant, aerials.
        z = pr[6][1]
        k.box(pr[7][0] + 3, pr[6][0] - 2, y0 - 1.2, y1 + 1.2, z - 1, z + 5, SLIT, SOMBRE)
        k.box(pr[7][0] + 1.5, pr[6][0] - 1, y0 - 1.8, y1 + 1.8, z + 4.8, z + 6, TOLE, SOMBRE)
        k.box(pr[7][0] + 12, pr[6][0] - 8, y0 + 2, y1 - 2, z + 5.8, z + 13, MACHINE, SOMBRE)
        for j in range(4):
            k.mast(r.uniform(pr[7][0] + 6, pr[6][0] - 6), r.uniform(y0 + 2, y1 - 2), z + 6, .7, r.uniform(20, 62))
        # Down its back, buttress upon buttress and the great mains.
        for u, v in ((2, 3), (3, 4), (4, 5)):
            a, b = pr[u], pr[v]
            for j in range(3):
                y = lerp(y0 + 2.5, y1 - 2.5, j / 2)
                k.pipe([(a[0] + 1.4, y, a[1]), (b[0] + 1.4, y, b[1])], 1.3, 8, r.choice((CUVE, FER, BRIQUE)))
            for j in range(int((b[1] - a[1]) / 22)):
                f = (j + .5) / int((b[1] - a[1]) / 22)
                x, z = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
                k.box(x - 5, x + 4.6, y0 + 1, y1 - 1, z, z + 7, SLIT, PONT)
    # The flats that show.
    flank(k, plates[1][1], -29, -1, 72, plates[1][1][6][1] - 4, r, 1.0, 19)
    flank(k, plates[2][1], 27, 1, 72, plates[2][1][6][1] - 4, r, 1.0, 19)
    top1, top2 = plates[1][1][6][1], plates[2][1][6][1]
    cut = [(x, z) for x, z in plates[0][1]]
    flank(k, cut, -10, -1, top1 + 8, t - 6, r, .3, 16)
    flank(k, cut, 10, 1, top2 + 8, t - 6, r, .3, 16)
    # The leg: two lattices from the deep, shoes, ties back to the mass.
    for y in (-17, 17):
        lattice(k, (-74, y, -60), (-74, y, 400 * q * .97), 8, 8, 44, FER, .75)
        k.box(-79, -69, y - 5, y + 5, ABYSS, 74, DEEP, PONT)
        k.box(-80, -68, y - 6, y + 6, 74, 78, HAZARD, FER)
        for z in (150, 235, 320):
            k.box(-79.5, -68.5, y - 5.5, y + 5.5, z * q, z * q + 5, OCHRE if z == 235 else TOLE, PONT)
    for z in (118, 193, 278, 360):
        lattice(k, (-74, -13, z * q), (-74, 13, z * q), 4, 4, 8, FER, .4)
        k.bar((-74, -13, z * q - 30), (-74, 13, z * q), .9, .9, FER)
        k.bar((-74, 13, z * q - 30), (-74, -13, z * q), .9, .9, FER)
    k.box(-80, -66, -23, 23, 392 * q * .97, 404 * q * .97, SOMBRE, SOMBRE)
    # The gate: a deck across it, ships come and go; under it the yard.
    z = 172 * q
    tole(k, [(-96, z), (-91, z - 5), (2, z - 5), (6, z)], -30, 30, TOLE, OCHRE, PONT)
    for y in (-20, 0, 20):
        lattice(k, (-90, y, z - 7.5), (4, y, z - 7.5), 3, 4, 22, FER, .4)
    bay(k, (-94, -60, -28, 5), z, r, True)
    bay(k, (-46, -14, -28, 3), z, r, True)
    boxes(k, (-50, -12, 9, 27), z, r, 3)
    mast(k, -93, 26, z, 15)
    mast(k, -10, -29, z, 15)
    with k.wall((-2, 26), (-2, -26)):
        mouth(k, 26, 34, z + 1, 13, 5)
    # Decks and castles at the foot.
    for x0, x1, y0, y1, a in ((-20, 30, -44, -30, 104), (38, 84, -43, -14, 122), (36, 80, 14, 43, 96), (-18, 32, 29, 44, 118)):
        k.box(x0, x1, y0, y1, 60, a, TOLE, PONT)
        for i in range(4):
            u, v = rect(x0, x1, y0, y1)[i], rect(x0, x1, y0, y1)[(i + 1) % 4]
            with k.wall(u, v):
                l = math.dist(u, v)
                for zz in range(74, a - 8, 11):
                    k.box(1.5, l - 1.5, zz, zz + 7, -.2, 1.3, r.choice((SLIT, SLIT, MACHINE, TOLE)))
                k.box(-.4, l + .4, a - 2.4, a + 1.2, -.3, .5, OCHRE)
        boxes(k, (x0 + 3, x1 - 3, y0 + 3, y1 - 3), a, r, 3)
    crane(k, 48, -4, 96, 78, 62, -2.3, r)


def portique(k, p, s):
    """The gate: a raking plate and a lattice derrick, unequal, a freight hall hung from one through the other,
    going on past it over the void."""
    r = random.Random(s * 3 + 7)
    t = p.get("haut", 400.0)
    # The solid leg.
    pr = [(14, 0), (70, 0), (66, 90), (52, 250), (54, t - 30), (46, t), (12, t), (4, t - 22), (10, 250), (22, 90)]
    k.box(8, 74, -26, 26, ABYSS, 72, DEEP, PONT)
    for y0, y1, d in ((-21, -8, 0), (-5, 7, 1), (10, 22, -1)):
        q = [(x + d * 3, z * (1 + .05 * d) if z > 260 else z) for x, z in pr]
        tole(k, q, y0, y1, *[TOLE if d == 0 else GRISE] * 2)
        edge(k, q[8], q[7], y0 + 1.5, y1 - 1.5, OCHRE)
        edge(k, q[7], q[6], y0 + 1.5, y1 - 1.5, OCHRE)
        ribs(k, q[9], q[8], y0, y1, 3, 2.2)
        z = q[6][1]
        k.box(q[6][0] + 2, q[5][0] - 2, y0 - .8, y1 + .8, z - 1, z + 4, SLIT, SOMBRE)
        k.box(q[6][0] + 8, q[5][0] - 6, y0 + 2, y1 - 2, z + 3.8, z + 10, MACHINE, SOMBRE)
        k.mast(q[5][0] - 8, (y0 + y1) / 2, z + 9, .7, r.uniform(24, 50))
        k.pipe([(q[2][0] + 1.4, (y0 + y1) / 2, 70), (q[3][0] + 1.4, (y0 + y1) / 2, 250), (q[4][0] + 1.4, (y0 + y1) / 2, t - 32)], 1.5, 8, CUVE)
        if d == 0:
            flank(k, q, y0, -1, 74, z - 4, r, 1.0, 15)
        if d == -1:
            flank(k, q, y1, 1, 74, z - 4, r, 1.0, 15)
    for y in (-6.5, 8.5):
        k.box(16, 17, y - .3, y + .3, 100, t - 40, HARD)
    # The derrick: four legs drawn together, floors in it.
    k.box(-74, -34, -24, 24, ABYSS, 66, DEEP, PONT)
    h = t * .86
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lattice(k, (-54 + sx * 16, sy * 18, 60), (-54 + sx * 9, sy * 13, h), 5, 5, 40, FER, .55)
    for i in range(7):
        f = (i + .6) / 7
        z, a, b = lerp(66, h, f), lerp(18, 11, f), lerp(20, 15, f)
        k.box(-54 - a, -54 + a, -b, b, z, z + 1.6, OCHRE if i % 3 == 1 else FER, PONT)
        if i % 2 == 0:
            k.box(-54 - a * .7, -54 + a * .7, -b * .7, b * .7, z + 1.5, z + 11, SLIT if i % 4 else MACHINE, SOMBRE)
        for sy in (-1, 1):
            k.bar((-54 - a, sy * b, z), (-54 + a, sy * b, z + (h - 66) / 7), .9, .9, FER)
            k.bar((-54 + a, sy * b, z), (-54 - a, sy * b, z + (h - 66) / 7), .9, .9, FER)
    k.box(-54.8, -53.2, -1, 1, 70, h - 4, HARD)
    # The hall through both.
    z = t * .62
    body = [(-112, z + 8), (-104, z), (24, z), (24, z + 46), (-96, z + 46), (-112, z + 34)]
    tole(k, body, -16, 16, TOLE, SLIT, PONT)
    for y, face in ((-16, -1), (16, 1)):
        for i in range(11):
            x = lerp(-101, 14, i / 10)
            k.box(x - .8, x + .8, min(y, y + face * 2.4), max(y, y + face * 2.4), z - 1, z + 47, FER)
        for a, b in ((z + 6, z + 15), (z + 20, z + 27), (z + 32, z + 40)):
            k.box(-99, 12, min(y, y + face * 1.0), max(y, y + face * 1.0), a, b, FORGE if a < z + 8 else SLIT)
        k.box(-108, 16, min(y, y + face * 2.8), max(y, y + face * 2.8), z + 43, z + 47.5, OCHRE)
        k.box(-104, 16, min(y, y + face * 2.8), max(y, y + face * 2.8), z - 2, z + 1.4, HAZARD)
    k.box(-100, 10, -13, 13, z - 3, z + .2, SOMBRE)
    for x in (-94, -80, -30, -14, 0):
        k.box(x - 1.4, x + 1.4, -5, 5, z - 3.6, z - 3, HARD)
    for x, d in ((-92, 60), (-24, 92), (-8, 44)):
        for y in (-3, 3):
            k.bar((x, y, z - 2), (x, y, z - d), .22, .22, FER)
        k.box(x - 7, x + 7, -4.4, 4.4, z - d - 7, z - d, r.choice((BOX1, BOX2, BLEU)))
        k.box(x - 7.6, x + 7.6, -5, 5, z - d, z - d + 1, HAZARD)
    boxes(k, (-94, -70, -12, 12), z + 46, r, 3)
    bay(k, (-36, -8, -14, 14), z + 46, r, True)
    # The boom over all.
    lattice(k, (-54, 0, h), (-54, 0, h + 40), 7, 7, 8, OCHRE, .5)
    lattice(k, (30, 0, h + 34), (-150, 0, h + 34), 5, 6, 40, OCHRE, .45)
    for x in (-140, -100, 20):
        k.bar((-54, 0, h + 64), (x, 0, h + 37), .5, .5, FER)
    k.bar((-54, 0, h + 36), (-54, 0, h + 66), 2.4, 2.4, OCHRE)
    k.box(16, 32, -4, 4, h + 24, h + 33, SOMBRE, FER)
    for y in (-1, 1):
        k.bar((-126, y, h + 32), (-126, y, h - 60), .2, .2, FER)
    k.box(-132, -120, -2, 2, h - 66, h - 60, BOX1)
    k.box(-150.6, -149.6, -.6, .6, h + 37, h + 38.4, ROUGE)


def fourneau(k, p, s):
    """The furnace: four stacks of unlike height in one cage, decks round them, red-hot at the heart."""
    r = random.Random(s * 9 + 4)
    t = p.get("haut", 330.0)
    k.box(-44, 44, -40, 40, ABYSS, 74, DEEP, PONT)
    k.loft([(rect(-40, 40, -36, 36), 74), (rect(-30, 30, -26, 26), 128), (rect(-30, 30, -26, 26), 140)], [TOLE, SOMBRE], PONT, SOMBRE)
    for i in range(4):
        a, b = rect(-37, 37, -33, 33)[i], rect(-37, 37, -33, 33)[(i + 1) % 4]
        with k.wall(a, b):
            l = math.dist(a, b)
            for j in range(3):
                mouth(k, l * (j + .5) / 3, l / 3 - 8, 80, 15, 7, FORGE)
            for j in range(4):
                k.box(l * j / 3 - 1, l * j / 3 + 1, 74, 126, -8, 5, SOMBRE)
    for x, y, q, h in ((-14, -10, 9.5, t - 140), (13, -12, 7.5, (t - 140) * .74), (12, 12, 10.5, (t - 140) * .88), (-15, 13, 6.5, (t - 140) * .58)):
        chimney(k, x, y, 139, q, h, 1.3, r)
    for i in range(6):
        z = 156 + i * (t - 190) / 6
        a = 33 - i * 1.5
        for q in range(4):
            u, v = rect(-a, a, -a * .86, a * .86)[q], rect(-a, a, -a * .86, a * .86)[(q + 1) % 4]
            k.bar((*u, z), (*v, z), 1.6, 1.6, OCHRE if i in (2, 5) else FER)
            k.bar((*u, z), (v[0] * .95, v[1] * .95, z + (t - 190) / 6), .8, .8, FER)
        if i % 2 == 0:
            k.box(-a, a * .1, -a * .86, a * .86, z, z + 1.0, FER, PONT)
            k.box(-a + 2, -a + 12, -a * .5, a * .4, z + .9, z + 8, SLIT, SOMBRE)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        lattice(k, (sx * 34, sy * 29, 120), (sx * 24, sy * 21, t - 32), 4, 4, 32, FER, .45)
        k.box(sx * 24 - .6, sx * 24 + .6, sy * 21 - .6, sy * 21 + .6, t - 32, t - 30.6, ROUGE)
    for i in range(5):
        a = i * TAU / 5
        k.pipe([(math.cos(a) * 30, math.sin(a) * 26, 128), (math.cos(a) * 40, math.sin(a) * 36, 112), (math.cos(a) * 43, math.sin(a) * 39, 60), (math.cos(a) * 43, math.sin(a) * 39, -200)], 2.2, 10, r.choice((CUVE, BRIQUE, FER)))


def bastion(k, p, s):
    """A castle of plates, all raked the same way, that stands over the decks: offices of the yard."""
    r = random.Random(s * 17 + 3)
    t = p.get("haut", 200.0)
    k.box(-32, 40, -30, 30, ABYSS, 60, DEEP, PONT)
    deeps(k, -32, 40, -30, 30, r, top=46)
    y = -30.0
    n = 4
    for i in range(n):
        w = 60 / n
        h = t * (1.0, .82, .92, .7)[(i + s) % 4]
        d = r.uniform(-5, 5)
        pr = [(-30 + d, 30), (42 + d, 30), (36 + d, h * .5), (24 + d, h - 12), (18 + d, h), (-10 + d, h), (-26 + d, h - 14), (-34 + d, h - 26), (-22 + d, h * .5)]
        tole(k, pr, y + .9, y + w - .9, *[GRISE if (i + s) % 2 else TOLE] * 2)
        edge(k, pr[7], pr[6], y + 2, y + w - 2, OCHRE)
        ribs(k, pr[8], pr[7], y + 1, y + w - 1, 3, 1.8)
        for z in range(56, int(h) - 30, 13):
            a, b = across(pr, z), across(pr, z + 8)
            k.box(max(a[1], b[1]) - 3, max(a[1], b[1]) + 1.6, y + 1.8, y + w - 1.8, z, z + 8, SLIT, SOMBRE)
        k.box(-8 + d, 16 + d, y + .2, y + w - .2, h - 1, h + 4, SLIT, SOMBRE)
        k.box(-2 + d, 12 + d, y + 2, y + w - 2, h + 3.8, h + 9, MACHINE, SOMBRE)
        k.mast(4 + d, y + w / 2, h + 8, .5, r.uniform(14, 40))
        if i == 0:
            flank(k, pr, y + .9, -1, 58, h - 14, r, 1, 14)
        if i == n - 1:
            flank(k, pr, y + w - .9, 1, 58, h - 14, r, 1, 14)
        if i:
            k.box(-8, 10, y - .3, y + .3, 60, h * .8, AMBER if i % 2 else HARD)
        y += w


# ---- Between ----

def pont(k, p, s):
    r = random.Random(s)
    l = p.get("long", 40.0)
    if s % 3 == 0:
        lattice(k, (-l / 2, 0, 2.4), (l / 2, 0, 2.4), 6, 5, 10, FER, .4)
        k.box(-l / 2, l / 2, -2.6, 2.6, .2, .7, SOMBRE, PONT)
        k.box(-l / 2, l / 2, -3.4, -3.1, 4.6, 5.0, AMBER)
    elif s % 3 == 1:
        for i in range(3):
            k.pipe([(-l / 2, -4 + 4 * i, 0), (l / 2, -4 + 4 * i, 0)], 1.6, 10, (CUVE, BRIQUE, FER)[i])
        for i in range(5):
            x = lerp(-l * .4, l * .4, i / 4)
            k.box(x - .5, x + .5, -6, 6, -2.2, 2.2, FER)
    else:
        tole(k, [(-l / 2, 0), (-l * .3, -3), (l * .3, -3), (l / 2, 0), (l / 2, 6), (-l / 2, 6)], -4, 4, SLIT, TOLE, PONT)
        k.box(-l / 2, l / 2, -4.3, 4.3, 5.2, 6.3, OCHRE, PONT)


def nef(k, p, s):
    """What flies here carries something."""
    r = random.Random(s)
    if s == 3:
        ship(k, 0, 0, 0, 0, r)
        return boxes(k, (-11, 2, -2.6, 2.6), 9.6, r, 1)
    tole(k, [(-4, .6), (3, .4), (4.6, 1.2), (3.4, 2.1), (-4, 2.1)], -1.4, 1.4, (COQUE, OCHRE, BRIQUE)[s % 3], COQUE, COQUE)
    k.box(-3, 1, -1.9, 1.9, .2, 1.5, SOMBRE)
    k.box(4.0, 4.7, -1.1, 1.1, .8, 1.2, HARD)
    k.box(-4.3, -3.9, -1.2, 1.2, .9, 1.7, ROUGE)


# ---- Views ----

PAS = 124.0
NEFS = (0, 1, 2) * 6 + (3,)
FUME = 0.25  # the share of stacks at work
YARD = (0, 0, 0, 1, 2, 3)  # most prows look the same way
GLOWS = ((1.0, 0.36, 0.08), (1.0, 0.50, 0.18), (1.0, 0.20, 0.04), (0.80, 0.90, 1.0))


def vue_bloc(st):
    r = random.Random(5)
    st.lay(st.piece("cale", 1), 0, 0, 14)
    blocks = [st.piece("cale", i) for i in (0, 2, 3)]
    low = lambda i, j: -150 if j < 2 else -84 if j < 3 else -40
    st.city(r, blocks, 11, {c: (lambda x, y: None) for c in ((0, 0), (-1, -1), (0, -1), (1, -1), (-1, 0), (-2, -1), (-1, -2), (0, -2), (-2, 0), (-2, -2), (1, -2))}, lambda x, y: y > -300 and abs(x) < 700, turns=YARD, low=low)
    st.lanes(r, [((-PAS / 2, -200), (-PAS / 2, 900)), ((-400, -PAS / 2), (400, -PAS / 2))], (-120, -60, 20, 50), 26)
    st.streets(r, [(i - 0.5) * PAS for i in range(-2, 4)], [(j - 0.5) * PAS for j in range(-1, 6)], (-50, 10))
    st.look((-172, -196, 282), (2, 0, 62), 38)


def fond(st, r):
    st.lay(st.piece("etrave", 0), 0, 0)
    blocks = [st.piece("cale", i) for i in range(6)]
    keep = {(0, 0): lambda x, y: None, (-1, 0): lambda x, y: None, (5, 5): lambda x, y: st.lay(st.piece("fourneau", 0), x, y), (-4, 7): lambda x, y: st.lay(st.piece("portique", 0), x, y, 0, .3)}
    for i in range(14):
        q = r.choice((("etrave", 1), ("portique", 0), ("fourneau", 0), ("portique", 1)))
        keep[r.randrange(-15, 16), r.randrange(10, 26)] = lambda x, y, q=q: st.lay(st.piece(*q), x, y, r.uniform(-60, 30), r.choice((0, .4, PI, -.5)))
    st.city(r, blocks, 28, keep, lambda x, y: y > -560 and abs(x) < 640 + (y + 500) * 1.0, [st.piece("bastion", 0), st.piece("bastion", 1, haut=150.0)], .06, YARD)
    st.lanes(r, [((-PAS / 2, -500), (-PAS / 2, 2200)), ((PAS / 2, -500), (PAS / 2, 2200)), ((95, -400), (95, 900)), ((-900, 190), (900, 190))], (60, 130, 240), 26)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 6)], [(j - 0.5) * PAS for j in range(-4, 8)], (-20, 60))
    for z in (100, 200, 300):
        st.glow((-36, -34, z), 3.5e5, GLOWS[0])


def vue_tour(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-130, -720, 150), (-6, 0, 268), 45)


def vue_couronne(st):
    r = random.Random(9)
    fond(st, r)
    st.look((-178, -205, 400), (-22, 0, 432), 32)


def district(st):
    r = random.Random(33)
    blocks = [st.piece("cale", i) for i in range(8)]
    none = lambda x, y: None
    hero = {(3, 7): lambda x, y: st.lay(st.piece("etrave", 0), x, y), (0, 9): lambda x, y: st.lay(st.piece("fourneau", 0), x, y), (7, 9): lambda x, y: st.lay(st.piece("portique", 0), x, y, 0, -.25),
            (2, 7): none, (0, 2): none, (1, 2): none, (0, 3): none, (1, 3): none, (0, 1): none, (-1, 0): lambda x, y: st.lay(st.piece("cale", 5), x, y, -60)}
    for i in range(24):
        q = r.choice((("etrave", 1), ("portique", 0), ("fourneau", 0), ("portique", 1), ("etrave", 0)))
        hero[r.randrange(-12, 26), r.randrange(12, 32)] = lambda x, y, q=q: st.lay(st.piece(*q), x, y, r.uniform(-60, 30), r.choice((0, .4, PI, -.5, 2)))
    st.look(EYE, AIM, 24)
    st.city(r, blocks, 34, hero, lambda x, y: y > -200 and -460 - y * .6 < x < 500 + y * 1.3, [st.piece("bastion", i, haut=h) for i, h in enumerate((200.0, 160.0, 240.0))], .1, YARD)
    st.lanes(r, [((-PAS / 2, -100), (-PAS / 2, 3600)), ((PAS * 1.5, -100), (PAS * 1.5, 3600)), ((PAS * 0.5, -100), (PAS * 0.5, 2600))], (30, 64, 110), 34)
    st.lanes(r, [((PAS * 0.35, 100), (PAS * 0.35, 600)), ((-600, PAS * 2.5), (900, PAS * 2.5))], (-220, -130, -60, 20, 130), 34)
    st.streets(r, [(i - 0.5) * PAS for i in range(-4, 12)], [(j - 0.5) * PAS for j in range(0, 14)], (-30, 60))


EYE, AIM = (-104.0, -110.0, 204.0), (170.0, 520.0, 164.0)
VIEWS = dict(bloc=("jour", vue_bloc), tour=("soir", vue_tour, (10, 10)), couronne=("soir", vue_couronne, (6, 10)), jour=("jour", district), nuit=("nuit", district))
