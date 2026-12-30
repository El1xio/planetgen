"""Style "consortium", the yards, for the program: the 24 kinds of sortes.py said as ships are built. Steel
plates cut to one profile stand on edge side by side, a slot of light between two of them; prows lean out over
the canyon, backs rake away, and what leans is held by a lattice a long way off. Red-brown decks, gantries that
straddle them, stacks. (style_consortium.py: the pictures it was chosen from.)

Matters: PLATES dark steel, STONE pale steel, PIERS ribs and louvres, BANDS slits of light, SHELL the ochre of
leading edges, DECK landing decks, ROOF, TRIM lattices, HULL ships and freight; ENGINE hard white working light,
LAMP a warm one (looking up: the mouth of a stack)."""
import math
import random
from kit import BANDS, DECK, ENGINE, HULL, LAMP, MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, UNDER, facet, grown, lerp, rect, square
from mathutils import Matrix, Vector
from recettes_mobilier import bench, bent, bin_, bolt, cabinet, cooler, fine as small, footing, grille, railing, raw, rod, soft_box, trunk
from recettes_neon import laid, less, panel, stand

SUNK = 0.06  # how deep what is laid on goes into what bears it


# ---- Words ----

def tole(k, prof, y0, y1, side=PLATES, edge=None, top=DECK, under=TRIM):
    """A plate on edge: a profile (x, z), counter-clockwise seen from -y, as thick as from y0 to y1."""
    n, edge = len(prof), side if edge is None else edge
    v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]
    f = [(tuple(range(n)), side, 0, None), (tuple(reversed(range(n, 2 * n))), side, 0, None)]
    for i in range(n):
        j = (i + 1) % n
        c = (j, i, n + i, n + j)
        f.append((c, k.matter(c, v, edge, top, under), 0, None))
    k.put(v, f)


def across(prof, z):
    """Where a level cuts a profile: from x to x."""
    xs = [lerp(a[0], b[0], (z - a[1]) / (b[1] - a[1])) for a, b in zip(prof, prof[1:] + prof[:1]) if min(a[1], b[1]) <= z < max(a[1], b[1])]
    return (min(xs), max(xs)) if len(xs) > 1 else None


def band(k, a, b, y0, y1, mat=SHELL, thick=0.35, over=0.35):
    """A band laid along an edge of a plate, from a to b (x, z)."""
    y = (y0 + y1) / 2
    k.bar((a[0], y, a[1]), (b[0], y, b[1]), y1 - y0 + 2 * over, thick * 2, mat)


def fins(k, a, b, y0, y1, n, out, mat=TRIM, thick=0.7):
    """Blades across a leaning face, from a to b (x, z), standing out by `out` toward -x."""
    l = math.dist(a, b)
    nx, nz = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
    if nx > 0:
        nx, nz = -nx, -nz
    for i in range(n):
        y = lerp(y0 + 0.9, y1 - 0.9, i / max(1, n - 1))
        tole(k, [a, (a[0] + nx * out * .25, a[1] + nz * out * .25), (b[0] + nx * out, b[1] + nz * out), b], y - thick / 2, y + thick / 2, mat, mat, mat, mat)
        less(k, 5)


def lattice(k, a, b, w, h, n, mat=TRIM, r=0.35, ends=True):
    """A truss from a to b: four chords, a zigzag on each side. Far off, one bar."""
    a, d = Vector(a), Vector(b) - Vector(a)
    z = d.normalized()
    x = Vector((1, 0, 0)) if abs(z.z) > 0.99 else Vector((z.y, -z.x, 0)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = a
    l = d.length
    with k.frame(m):
        if not k.near:
            return k.box(-w * .32, w * .32, -h * .32, h * .32, 0, l, mat)
        c = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        for q in c:
            k.box(q[0] - r, q[0] + r, q[1] - r, q[1] + r, 0, l, mat)
            if not ends:
                less(k, 0, 1)
        for j in range(4):
            p, q = c[j], c[(j + 1) % 4]
            k.beam([(*(q if (i + j) % 2 else p), l * i / n) for i in range(n + 1)], r, r * 1.2, mat, (1, 0, 0) if j % 2 else (0, 1, 0))
            less(k, -1, -2)


def crane(k, x, y, z, h, reach, turn, r, mat=TRIM):
    """A tower crane: its mast, its boom, its stay, what hangs from it."""
    lattice(k, (x, y, z - SUNK), (x, y, z + h), 2.6, 2.6, max(4, int(h / 3.6)), mat, 0.26, False)
    with k.at(x, y, z + h, turn):
        k.box(-2.2, 2.2, -2.2, 2.2, -0.3, 2.4, TRIM, TRIM)
        lattice(k, (-reach * 0.34, 0, 3.0), (reach, 0, 3.0), 2.0, 2.2, max(5, int(reach * 1.34 / 3.4)), mat, 0.22)
        k.box(-reach * 0.35, -reach * 0.24, -1.9, 1.9, -1.2, 3.2, MACHINE, TRIM)
        if not k.near:
            return
        k.box(1.2, 4.2, -3.8, -1.6, -1.0, 1.7, HULL, TRIM)
        k.bar((0, 0, 2), (0, 0, 10), 0.8, 0.8, mat)
        for q in (reach * 0.6, reach * 0.92, -reach * 0.3):
            k.bar((0, 0, 9.8), (q, 0, 4.0), 0.2, 0.2, TRIM)
        q, d = reach * r.uniform(0.55, 0.85), r.uniform(6, 13)
        k.bar((q, 0, 2), (q, 0, 2 - d), 0.18, 0.18, TRIM)
        k.box(q - 3.4, q + 3.4, -1.2, 1.2, -d - 2.4, 2 - d, HULL)
        k.box(reach - .3, reach + .3, -.3, .3, 4.1, 4.8, LAMP)


def gantry(k, x, y0, y1, z, h, r, load=True):
    """What straddles a berth, across y: two pairs of raking legs, two girders, the trolley between."""
    for y in (y0, y1):
        for d in (-1, 1):
            k.bar((x + d * 7.4, y, z - SUNK), (x + d * 2.6, y, z + h + .4), 1.3, 1.3, SHELL)
        if k.near:
            stand(k, x - 8.8, x + 8.8, y - 1.0, y + 1.0, z, z + 1.5, SHELL, TRIM)
            k.box(x - 5.2, x + 5.2, y - 0.4, y + 0.4, z + h * 0.42, z + h * 0.42 + 1.0, SHELL)
    for d in (-2.7, 2.7):
        lattice(k, (x + d, y0 - 4, z + h + 1.2), (x + d, y1 + 4, z + h + 1.2), 1.5, 2.8, max(5, int((y1 - y0 + 8) / 4.0)), SHELL, 0.26)
    y = r.uniform(lerp(y0, y1, 0.35), lerp(y0, y1, 0.65))
    k.box(x - 4.4, x + 4.4, y - 2.8, y + 2.8, z + h + 2.4, z + h + 4.6, MACHINE, TRIM)
    if k.near:
        k.box(x - 1.6, x + 1.6, y - 5.4, y - 2.9, z + h - 2.6, z + h + 0.4, HULL, TRIM)
        k.box(x - 3.2, x + 3.2, y - 0.5, y + 0.5, z + h - 0.5, z + h - 0.1, ENGINE)
        if load:
            for d in (-2, 2):
                k.bar((x + d, y, z + h + 2.4), (x + d, y, z + h * 0.6), 0.16, 0.16, TRIM)
            k.box(x - 5, x + 5, y - 1.3, y + 1.3, z + h * 0.6 - 2.6, z + h * 0.6, HULL)


def stack(k, x, y, z, r, h, hoops=3):
    """A stack: its foot, its hoops, its ochre ring, a red mouth."""
    n = k.by(16, 7, 4)
    if k.far:
        return k.lathe([(r * 1.2, z - .3), (r * .9, z + h)], n, STONE, (x, y), top=LAMP, flags=(1,))
    prof = [(r * 1.45, z - .3), (r * 1.45, z + h * .09), (r, z + h * .19), (r * .87, z + h * .72), (r * .87, z + h * .80), (r * .85, z + h * .94), (r * 1.05, z + h * .95), (r * 1.05, z + h), (r * .78, z + h), (r * .7, z + h - r * .5)]
    mats = [STONE, STONE, PLATES, SHELL, PLATES, TRIM, TRIM, TRIM, TRIM]
    if not k.near:
        prof, mats = [prof[i] for i in (0, 2, 3, 4, 7, 9)], [STONE, PLATES, SHELL, PLATES, TRIM]
    k.lathe(prof, n, mats, (x, y), top=LAMP)
    if k.near:
        for i in range(hoops):
            q = lerp(0.3, 0.88, i / max(1, hoops - 1))
            a, b, c = r * lerp(1, 0.86, q), r * lerp(1, 0.86, q) + max(.7, r * .28), z + h * q
            k.hoop([(a - .1, c), (b, c), (b, c + .3), (a - .1, c + .3)], n, TRIM, (x, y))
        k.box(x - r * 1.1, x - r * 0.88, y - .3, y + .3, z, z + h * .94, TRIM)


PAINTS = (HULL, HULL, SHELL, STONE, TRIM)  # HULL: of a colour that changes from house to house


def container(k, x0, x1, y0, y1, z, mat, r):
    """One of them, to be stood beside: folded sides, corner posts, doors at one end."""
    stand(k, x0 + .05, x1 - .05, y0 + .05, y1 - .05, z, z + 2.62, mat, mat)
    for x in (x0, x1 - .22):
        for y in (y0, y1 - .22):
            stand(k, x, x + .22, y, y + .22, z, z + 2.7, TRIM)
    n = 9
    for y, s in ((y0, -1), (y1, 1)):
        for i in range(n):
            x = lerp(x0 + .9, x1 - .9, i / (n - 1))
            k.box(x - .34, x + .34, y + (-.02 if s < 0 else -.05), y + (.05 if s < 0 else .02), z + .24, z + 2.42, mat)
        k.box(x0 + .2, x1 - .2, y - .04, y + .04, z + 2.5, z + 2.66, TRIM)
    x, s = (x0, -1) if r.random() < .5 else (x1, 1)
    for f in (.2, .4, .62, .82):
        y = lerp(y0, y1, f)
        k.box(x - .05, x + .05, y - .04, y + .04, z + .1, z + 2.55, TRIM)
    k.box(x - .04, x + .04, lerp(y0, y1, .56), lerp(y0, y1, .9), z + 1.3, z + 1.85, BANDS)


def freight(k, p, z, r, most=3, share=0.75, fine=False):
    """Rows of freight; far off, a few heaps. fine: one walks among them."""
    x0, x1, y0, y1 = p
    nx, ny = max(1, int((x1 - x0) / 12.8)), max(1, int((y1 - y0) / 2.9))
    for i in range(nx):
        x = x0 + 12.8 * i
        if not k.near:
            if r.random() < share:
                stand(k, x, min(x + 12.2, x1), y0, y0 + 2.9 * ny - .4, z, z + 2.7 * r.randint(1, most), r.choice(PAINTS))
            continue
        j = 0
        while j < ny:
            run, t = min(r.choice((1, 1, 2, 3)), ny - j), r.randint(1, most)
            if fine:
                for m in range(run):
                    for q in range(max(1, t - r.randint(0, 1)) if r.random() < share else 0):
                        o, y = r.uniform(0, .35), y0 + 2.9 * (j + m)
                        container(k, x + o, min(x + 12.2, x1) + o - .35, y, y + 2.55, z + 2.7 * q, r.choice(PAINTS), r)
            elif r.random() < share:
                stand(k, x + r.uniform(0, .4), min(x + 12.2, x1), y0 + 2.9 * j, y0 + 2.9 * (j + run) - .35, z, z + 2.7 * t, r.choice(PAINTS))
            j += run


def ship(k, x, y, z, turn, s=1.0):
    """A freighter at rest: a low hull, square shoulders, four pods."""
    with k.at(x, y, z, turn), k.frame(Matrix.Scale(s, 4)):
        tole(k, [(-15, 3.2), (11, 2.6), (17, 4.6), (16, 6.2), (9, 8.4), (-13, 8.4), (-16.5, 6)], -4.2, 4.2, STONE, STONE, STONE, STONE)
        if k.far:
            return
        tole(k, [(-12, 3.6), (4, 3.6), (7, 5.6), (4, 7.2), (-12, 7.2)], -6.6, 6.6, SHELL, STONE, STONE, PLATES)
        for sx in (-10, 3):
            for sy in (-8.4, 8.4):
                k.box(sx - 3.8, sx + 3.8, sy - 1.9, sy + 1.9, 2.6, 6.6, PLATES)
                if k.near:
                    k.box(sx - .5, sx + .5, sy - .5, sy + .5, -0.1, 3, TRIM)
        if k.near:
            k.box(9.4, 14.0, -2.6, 2.6, 6.4, 7.5, BANDS, STONE)
            k.box(-17.0, -16.0, -3, 3, 4.2, 7.2, LAMP)
            k.box(-8, 3, -2.6, 2.6, 8.2, 9.6, MACHINE, TRIM)


def berth(k, p, z, full=True, turn=0.0):
    """A place to land: an ochre rim round a plate, a ring, lamps at the corners."""
    x0, x1, y0, y1 = p
    cx, cy, q = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0)
    if k.near:
        for a in ((x0, x1, y0, y0 + 1.0), (x0, x1, y1 - 1.0, y1), (x0, x0 + 1.0, y0 + 1, y1 - 1), (x1 - 1.0, x1, y0 + 1, y1 - 1)):
            stand(k, *a, z, z + .28, SHELL)
        k.hoop([(q * .28, z - .05), (q * .28 + .7, z - .05), (q * .28 + .7, z + .10), (q * .28, z + .10)], 20, SHELL, (cx, cy))
        for x in (x0 + .5, x1 - .5):
            for y in (y0 + .5, y1 - .5):
                stand(k, x - .4, x + .4, y - .4, y + .4, z, z + 1.1, TRIM)
                stand(k, x - .3, x + .3, y - .3, y + .3, z + 1.1, z + 1.4, ENGINE)
    if full:
        ship(k, cx, cy, z, turn, q / 27)


def flood(k, x, y, z, h):
    """A rack of hard lights on a pole."""
    if not k.near:
        return k.box(x - .35, x + .35, y - .35, y + .35, z, z + h, TRIM)
    k.loft([(square(x, y, .9), z - SUNK), (square(x, y, .4), z + h)], TRIM, TRIM, TRIM)
    k.box(x - 2.1, x + 2.1, y - .35, y + .35, z + h - .1, z + h + 1.3, TRIM)
    for i in range(3):
        k.box(x - 1.75 + 1.25 * i, x - .75 + 1.25 * i, y - .52, y - .3, z + h + .15, z + h + 1.05, ENGINE)


def mouth(k, x, w, y0, h, out):
    """On a wall: the mouth of a hall in its hood, bars and a door half up before the light."""
    if k.far:
        return
    panel(k, x - w / 2, x + w / 2, y0, y0 + h, .12, LAMP)
    for a, b in ((x - w / 2 - 1.6, x - w / 2), (x + w / 2, x + w / 2 + 1.6)):
        panel(k, a, b, y0 - 1.2, y0 + h + .1, out, PLATES)
    panel(k, x - w / 2 - 1.6, x + w / 2 + 1.6, y0 + h, y0 + h + 1.9, out + 1.0, SHELL)
    panel(k, x - w / 2, x + w / 2, y0 - 1.2, y0, out + 1.8, SHELL, DECK)
    if k.near:
        panel(k, x - w / 2, x + w / 2, y0 + h * .66, y0 + h, .6, PLATES)
        n = max(2, int(w / 3.2))
        for i in range(1, n):
            q = x - w / 2 + w * i / n
            panel(k, q - .2, q + .2, y0, y0 + h, .8, TRIM)
        k.box(x - w * .3, x + w * .3, y0 + h - .5, y0 + h - .1, out - .8, out - .2, ENGINE)


def flank(k, prof, y, face, z0, z1, r, step=17.0, halls=True, light=1.0):
    """The flat of a plate made to live: ledges, caissons that stand out more or less, ribs, slits of light, by
    storeys. y: where it lies, face: -1 looks to -y, +1 to +y."""
    if k.far:
        return
    z = z0
    with k.wall((0, y), (1, y)) if face < 0 else k.wall((0, y), (-1, y)):
        while z < z1 - 5:
            h = min(r.choice((9, 13, 17, 21)) * k.by(1, 2, 3), z1 - z)
            lo, hi = across(prof, z + .5), across(prof, z + h - .5)
            if not lo or not hi:
                z += h
                continue
            x0, x1 = max(lo[0], hi[0]) + 1.5, min(lo[1], hi[1]) - 1.5
            if face > 0:
                x0, x1 = -x1, -x0
            if x1 - x0 > 6:
                if k.near:
                    panel(k, x0 - .5, x1 + .5, z + h - 1.2, z + h - .1, 1.4, TRIM, ROOF)
                n = max(1, round((x1 - x0) / step / r.uniform(.8, 1.25) / k.by(1, 1.6, 1)))
                cuts = [x0] + sorted(lerp(x0, x1, (i + r.uniform(-.24, .24)) / n) for i in range(1, n)) + [x1]
                for p, q in zip(cuts, cuts[1:]):
                    w, what = q - p, r.random()
                    if w < 3.5:
                        continue
                    if what < .34 * light:
                        panel(k, p + .6, q - .6, z + .8, z + h - 1.8, r.uniform(1.0, 2.4), BANDS, ROOF)
                    elif what < .56:
                        panel(k, p + .6, q - .6, z + .8, z + h - 1.8, r.uniform(.8, 2.0), r.choice((PLATES, PLATES, PIERS, PIERS, STONE)), ROOF)
                    elif what < .68 and k.near:
                        m = max(2, int(w / 3.0))
                        for i in range(m):
                            c = lerp(p + 1, q - 1, (i + .5) / m)
                            panel(k, c - .4, c + .4, z + .3, z + h - 1.2, 1.7, TRIM)
                    elif what < .80 and w > 8 and h > 8 and halls and k.near:
                        mouth(k, (p + q) / 2, min(w - 5, 16), z + 1.7, min(h - 5.5, 8), 2.6)
                    elif what < .835 and k.near:
                        panel(k, p + .6, q - .6, z + .8, z + h - 1.8, .8, SHELL)
            z += h


def mains(k, path, r, mat=STONE):
    """A pipe of the yard."""
    if not k.far:
        k.pipe(path, r, k.by(9, 4, 3), mat)


def castle(k, back, d, top, y0, y1, w=14.0):
    """The raked face of a bridge, slits between lips; the glazed brow, its lid."""
    n = max(2, round((top - d) / 5.5))
    with laid(k):
        for j in range(n if k.near else 0):
            a, b = (j + .12) / n, (j + .70) / n
            xa, xb, za, zb = lerp(back - 4, back + 1, a), lerp(back - 4, back + 1, b), lerp(d, top - 5, a), lerp(d, top - 5, b)
            tole(k, [(xa + .1, za), (xb + .1, zb), (xb - 1.3, zb), (xa - 1.3, za)], y0 + 1, y1 - 1, PLATES, BANDS, ROOF)
            less(k, 2)
    k.box(back, back + w, y0 - .8, y1 + .8, top - 1, top + 2.6, BANDS, ROOF)
    k.box(back - 1.4, back + w + .6, y0 - 1.2, y1 + 1.2, top + 2.4, top + 3.3, PLATES, ROOF)


# ---- Megablocks ----

def keel(k, tall, h, half=49.0, foot=16.0):
    """The body of a block: a buried foot, the dark heart that shows in the slots."""
    with k.heap("body"):
        o = rect(-half, half, -half, half)
        k.loft([(o, -0.35 * tall), (o, 0.0), (o, foot)], [UNDER, PIERS], ROOF, TRIM)
        k.box(-half + 7, half - 5, -half + 2, half - 2, foot - 1, h, TRIM, ROOF)


def plate_of(d, nose, back, top, low=12.0):
    """The profile of a hull: raked foot, undercut prow, deck, castle at the back."""
    return [(-46, low), (47, low), (50.5, 26), (50.5, top - 12), (47, top), (back + 8, top), (back + 1, top - 5), (back - 4, d), (nose + 4.5, d), (nose, d - 3.6), (nose + 1.2, d - 10), (-47.5, 28)]


def slip(k, s, cuts, low, decks, castles, noses, crest):
    """Plates side by side: what the slip and the dry dock have in common. Gives (profile, deck, nose, castle, top)."""
    slots = list(zip(cuts[::2], cuts[1::2]))
    out = []
    for i, (y0, y1) in enumerate(slots):
        d, nose, back, top = decks[i], noses[i], castles[i], crest[i]
        prof = plate_of(d, nose, back, top)
        out.append((prof, d, nose, back, top))
        if k.far:
            tole(k, [prof[j] for j in (0, 1, 4, 5, 7, 9)], y0, y1, STONE if (i + s) % 2 else PLATES)
            continue
        tole(k, prof, y0, y1, STONE if (i + s) % 2 else PLATES)
        castle(k, back, d, top, y0, y1)
        with laid(k):
            band(k, (nose, d - 3.6), (nose + 1.2, d - 10), y0, y1)
            band(k, (nose + 4.5, d), (nose, d - 3.6), y0, y1)
            if k.near:
                fins(k, (-47.5, 28), (nose + 1.4, d - 10.4), y0, y1, max(3, int((y1 - y0) / 4)), 1.4)
                k.box(nose + 1.6, nose + 2.3, y0 + 1.5, y1 - 1.5, d - 10.9, d - 10.4, ENGINE if i in low else LAMP)
                # Its back: mains and fins, a storey of slits here and there.
                m = max(2, int((y1 - y0) / 5))
                for j in range(m):
                    y = lerp(y0 + 2, y1 - 2, j / max(1, m - 1))
                    if j % 2:
                        mains(k, [(51.6, y, 6), (51.6, y, top - 16), (48.6, y, top - 7)], .9)
                    else:
                        k.box(50.4, 52.4, y - .5, y + .5, 14, top - 13, TRIM)
                for z in range(30, int(top) - 18, 13):
                    k.box(50.44, 51.3, y0 + 1, y1 - 1, z, z + 5.4, BANDS if (z // 13 + i) % 3 else PIERS)
    if not k.far:
        with laid(k):
            for (_, b), (c, _) in zip(slots, slots[1:]):
                # The line of light down each slot, front and back.
                if c - b < 5:
                    for x in (-42.3, 43.8):
                        k.box(x, x + .7, (b + c) / 2 - .25, (b + c) / 2 + .25, 18, min(decks) - 9, LAMP)
    return out


def sides(k, first, last, r):
    """The two flats that look on the streets, castles and all."""
    for (prof, d, nose, back, top), y, face in ((first, -50, -1), (last, 50, 1)):
        flank(k, prof, y, face, 14, d - 5, r)
        flank(k, [(back - 1, d - 5), (50, d - 5), (50, top - 2), (back + 3, top - 2)], y, face, d - 5, top - 3, r, 10, False)
        if not k.far:
            k.bar((nose + 4, y + face * .1, d - 1.6), (back - 4, y + face * .1, d - 1.6), .7, 2.2, SHELL)


def court(k, p, s):
    """The slip: the middle plates lower, which makes a berth with a ship in it, a gantry astride it."""
    r = random.Random(s * 13 + 2)
    keel(k, 90, 40)
    pl = slip(k, s, [-50, -34, -31, -14, -11, 9, 12, 27, 30, 50], (1, 2), [62, 48, 48, 66, 58], [20, 30, 28, 16, 22], [-54, -52, -51, -54.4, -50.5], [82, 64, 66, 84, 76])
    with laid(k):
        sides(k, pl[0], pl[4], r)
        if not k.far:
            stand(k, -46, 23, -14.6, -10.4, 47, 48.05, TRIM, DECK)
            berth(k, (-46, -12, -30, 8), 48, True, .06)
            berth(k, (-7, 22, -30, 8), 48, False)
            gantry(k, 0, -38, 17, 62, 13, r)
            for i in range(k.by(5, 0, 0)):
                stand(k, lerp(-45, 16, i / 4), lerp(-45, 16, i / 4) + 1.0, -33.4, -32.6, 48, 48.8, ENGINE)
            # The high decks: tanks, freight, plant.
            for i in range(k.by(4, 2, 0)):
                k.lathe([(5.0, 65.9), (5.0, 73), (3.8, 75), (0, 75.6)], k.by(12, 6, 4), [STONE, TRIM, TRIM], (-38 + 13 * i, 19.5))
            mains(k, [(-43, 19.5, 76), (12, 19.5, 76)], .6, SHELL)
            freight(k, (-46, 14, -48, -36), 62, r, 2)
            for i, (x, w, t) in enumerate(((-42, 13, 4), (-26, 17, 7), (-6, 11, 3.4), (7, 9, 6))):
                stand(k, x, x + w, 33, 47.6, 58, 58 + t, (MACHINE, BANDS, STONE, PIERS)[i], ROOF)
            flood(k, -49, -47.8, 62, 10)
            flood(k, -49, 14, 66, 10)
        crane(k, 8, 32.5, 58, 21, 31, 2.4, r)
        for y, t in ((37, 9.0), (45, 7.4)):
            stack(k, 42, y, 76, 2.0, t + 4.4, 2)
    if not k.far:
        for x, y, z, t in ((30, -44, 85, 4.8), (36, -38, 85, 3.4), (26, 18, 87, 2.8)):
            k.mast(x, y, z, .25, t)


def terrace(k, p, s):
    """The dry dock: plates on three sides round a pit with no light at the bottom but its own, a hull in it on
    stocks; the castles rise round it from one to the next."""
    r = random.Random(s * 5 + 3)
    keel(k, 100, 44)
    pl = slip(k, s, [-50, -34, -31, -16.5, 17.5, 33, 36, 50], (), [58, 64, 70, 62], [14, 24, 16, 6], [-53, -54.4, -54.6, -51], [78, 86, 92, 84])
    # The back of the dock: a castle across, higher than all.
    tole(k, [(24, 14), (50.4, 14), (50.4, 88), (47, 94), (34, 94), (27, 86), (23, 60)], -18, 19, PLATES)
    with k.heap("cut"):
        k.box(-60, 22, -16.4, 17.4, 26, 43 if not k.far else 44.5, PIERS, DECK)
    if not k.far:
        k.box(30, 48, -15, 16, 93, 96.4, BANDS, ROOF)
        k.box(28.6, 48.8, -15.6, 16.6, 96.2, 97.2, PLATES, ROOF)
    with laid(k):
        sides(k, pl[0], pl[3], r)
        if not k.far:
            # In the dock: stocks, the hull half plated, ladders of light on its walls.
            tole(k, [(-44, 33), (8, 33), (12, 42), (4, 48), (-46, 48), (-50, 40)], -7, 8, STONE, STONE, TRIM, PLATES)
            tole(k, [(-38, 47.9), (-20, 47.9), (-23, 54), (-34, 54)], -4, 5, STONE, BANDS, STONE)
            for x in range(-44, 14, k.by(9, 20, 40)):
                for y in (-10, 11):
                    k.bar((x, y * 1.35, 26), (x, y * .62, 38), .8, .8, TRIM)
            for x in range(-46, 20, k.by(11, 33, 99)):
                k.box(x, x + .5, -16.46, -15.9, 28, 60, LAMP)
                k.box(x, x + .5, 16.9, 17.46, 28, 56, LAMP)
            gantry(k, -24, -22, 24, 70, 14, r)
            freight(k, (-46, 8, -48, -36), 58, r, 2)
            freight(k, (-46, 0, 38, 48.5), 62, r, 3)
            for i in range(k.by(3, 0, 0)):
                stand(k, -10 + 9 * i, -3 + 9 * i, 20, 31, 70, 73 + 2 * i, (MACHINE, STONE, PIERS)[i], ROOF)
            flood(k, -49, -20, 64, 10)
            flood(k, -48, 31, 70, 10)
        crane(k, 14, -24, 64, 24, 34, 2.7, r, SHELL)
    if not k.far:
        for x, y, t in ((44, -10, 2.6), (42, 8, 1.9)):
            k.mast(x, y, 97, .25, t)


def works(k, p, s):
    """The plant: a trench of great pipes, raked saw roofs on one side, stacks and tanks on the other."""
    r = random.Random(s * 3 + 11)
    keel(k, 85, 40)
    south = [(-47, 12), (47, 12), (50.5, 26), (50.5, 50), (46, 56), (-50, 56), (-54, 52), (-52, 44), (-48, 28)]
    north = [(-47, 12), (47, 12), (50.5, 26), (50.5, 44), (47, 50), (-49, 50), (-53, 46), (-51, 38), (-48, 28)]
    pick = (0, 1, 3, 4, 5, 7) if k.far else range(9)
    tole(k, [south[i] for i in pick], -50, -9, PLATES)
    tole(k, [north[i] for i in pick], 6, 50, STONE)
    n = k.by(5, 5, 2)
    for i in range(n):
        # Saws: each a raked plate, glass on its long side.
        x0, w = -44 + i * 88 / n, 88 / n
        tole(k, [(x0, 55), (x0 + w - 1.5, 55), (x0 + w - 1.5, 57.5), (x0 + 3.5, 68), (x0, 57)], -46, -13, STONE if i % 2 else PLATES, ROOF)
    with laid(k):
        flank(k, south, -50, -1, 14, 54, r)
        flank(k, north, 50, 1, 14, 48, r)
        if not k.far:
            for i in range(n):
                x0, w = -44 + i * 88 / n, 88 / n
                k.bar((x0 + 5, -29.5, 67.05), (x0 + w - 3, -29.5, 58.6), 29, .5, BANDS)
            band(k, (-54, 52), (-52, 44), -50, -9)
            band(k, (-50, 56), (-54, 52), -50, -9)
            band(k, (-53, 46), (-51, 38), 6, 50)
            band(k, (-49, 50), (-53, 46), 6, 50)
            for q, z in ((-6.4, 42), (-1.4, 43.5), (3.4, 42)):
                mains(k, [(-52, q, z), (52, q, z)], 1.9)
            mains(k, [(-52, -3.6, 49), (18, -3.6, 49), (18, 12, 49), (18, 12, 53)], 1.3, SHELL)
            for x in range(-46, 50, k.by(16, 48, 99)):
                k.box(x - .6, x + .6, -9.2, 6.2, 45.4, 47, TRIM)
            for x, y, q, t in ((-36, 18, 8, 12), (-37, 38, 7, 8), (-18, 32, 8.5, 15), (-19, 13.5, 5, 7)):
                k.lathe([(q, 49.9), (q, 50 + t * .8), (q * .75, 50 + t), (0, 50 + t * 1.05)], k.by(14, 7, 4), [STONE, TRIM, TRIM], (x, y))
                if k.near:
                    k.hoop([(q, 50 + t * .55), (q + .8, 50 + t * .55), (q + .8, 50 + t * .55 + .3), (q, 50 + t * .55 + .3)], 14, SHELL, (x, y))
            mains(k, [(-36, 18, 62), (-36, 24, 63), (-18, 24, 63), (-18, 32, 66)], .7, SHELL)
            stand(k, 0, 14, 28, 46, 50, 57, MACHINE, ROOF)
            stand(k, 3, 12, 30, 40, 57, 61, BANDS, ROOF)
            freight(k, (22, 48, 8, 18), 50, r, 2)
            lattice(k, (18, 47.6, 58), (48, 47.6, 58), 2.2, 2.6, 8, SHELL, .25)
            flood(k, -49, 47.6, 50, 11)
            flood(k, 47, -11, 56, 9)
        for x, y, q, t in ((25, 26, 3.6, 33), (36, 30, 3.0, 25), (43, 40, 3.8, 29), (29, 40, 2.4, 19)):
            stack(k, x, y, 50, q, t)


def vaults(k, p, s):
    """Halls side by side, each a raked shell of plates that slides out past the last over the canyon; a crane
    runs over all of them."""
    r = random.Random(s * 7 + 5)
    keel(k, 95, 46)
    halls = ((-50, -30, -49, 40, 74), (-27, -5, -51, 50, 82), (-2, 24, -49.6, 44, 70), (27, 50, -51, 50.5, 78))
    for i, (y0, y1, x0, x1, t) in enumerate(halls):
        m = (y0 + y1) / 2 + (3 if i % 2 else -3)
        # Seen from the canyon: a steep side, a long one.
        o = [(y0, 14), (y1, 14), (y1, t - 17), (m + 3, t), (m - 3, t), (y0, t - 13)]
        walls = [TRIM, PLATES, STONE if i % 2 else ROOF, ROOF, ROOF if i % 2 else STONE, PLATES]
        if k.far:  # A sharp ridge: what it saves pays for the gantry.
            o[3:5], walls[3:4] = [(m, t)], []
        v, n = [(x, y, z) for x in (x0, x1) for y, z in o], len(o)
        k.put(v, [(tuple(reversed(range(n))), PLATES, 0, None), (tuple(range(n, 2 * n)), PLATES, 0, None)] + [((j, (j + 1) % n, n + (j + 1) % n, n + j), walls[j], 0, None) for j in range(n)])
        if k.far:
            continue
        with laid(k):
            w = y1 - y0
            with k.wall((x0, y1), (x0, y0)):
                mouth(k, w / 2, w - 7, 33, t - 57, 1.9)
                panel(k, 1.5, w - 1.5, 24, 29, .7, BANDS)
            with k.wall((x1, y0), (x1, y1)):
                for z in range(22, int(t) - 22, 12):
                    panel(k, 1.5, w - 1.5, z, z + 7, .8, BANDS if (z // 12 + i) % 2 else PIERS, ROOF)
            # Ribs over the roof, a clerestory between them.
            for j in range(k.by(9, 3, 0)):
                x, mat = lerp(x0 + 2, x1 - 2, j / k.by(8, 2, 1)), SHELL if j == 0 else TRIM
                for a, b in (((y0 - .1, t - 13), (m - 3, t + .1)), ((m + 3, t + .1), (y1 + .1, t - 17))):
                    k.bar((x, *a), (x, *b), 1.1, 1.3, mat)
                k.box(x - .55, x + .55, m - 3.4, m + 3.4, t - .2, t + .8, mat)
            k.box(x0 + 4, x1 - 4, m - 2, m + 2, t - .06, t + 1.6, BANDS, ROOF)
    with laid(k):
        flank(k, [(-50, 14), (39, 14), (39, 60), (-50, 60)], -50, -1, 16, 60, r)
        flank(k, [(-50, 14), (49, 14), (49, 60), (-50, 60)], 50, 1, 16, 60, r)
        if not k.far:
            for y in (-28.5, -3.5, 25.5):
                k.box(-42.6, -41.9, y - .25, y + .25, 20, 45, LAMP)
            gantry(k, 14, -48, 48.4, 56, 32, r, False)
            for i, y in enumerate((-40, 11)):
                stand(k, 45, 52, y - 7, y + 7, 14, 50 + 6 * i, (PIERS, BANDS)[i], ROOF)
        else:
            # No room for its legs: the beam comes down to the ridges instead.
            k.box(11.2, 16.8, -52, 52.4, 82, 90, SHELL)


def box_of_goods(k, x0, x1, y0, y1, z, mat, back=False):
    """A freight box one stands beside: its sides folded like a screen, a frame, the castings by which it is lifted, two
    doors with their bars, keepers and handles at one end."""
    h, d = 2.60, .06
    for x in (x0, x1 - .16):
        for y in (y0, y1 - .16):
            k.box(x, x + .16, y, y + .16, z + .01, z + h, mat)
            less(k, 0, 1)
            for q in (0, h - .10):
                k.box(x - .008, x + .168, y - .008, y + .168, z + q, z + q + .115, TRIM)
                less(k, 0, 3 if x == x0 else 5, 4 if y == y0 else 2, *(() if q else (1,)))
    for y in (y0 + .02, y1 - .10):
        for q in (.03, h - .13):
            k.box(x0 + .16, x1 - .16, y, y + .08, z + q, z + q + .11, mat)
            less(k, 3, 5)
    a, b, n = x0 + .16, x1 - .16, 11
    for y, s in ((y0 + .03, 1), (y1 - .03, -1)):
        pts = [(a, 0.0)]
        for i in range(n):
            pts += [(lerp(a, b, (i + q) / n), e) for q, e in ((.40, 0.0), (.50, d), (.90, d), (1.0, 0.0))]
        v = [(x, y + s * e, z + q) for q in (.13, h - .12) for x, e in pts]
        m = len(pts)
        f = [((i, i + 1, m + i + 1, m + i), mat, 0, None) for i in range(m - 1)]
        raw(k, v, f if s > 0 else [(tuple(reversed(c)), *q) for c, *q in f])
    k.box(x0 + .05, x1 - .05, y0 + .05, y1 - .05, z + h - .06, z + h - .025, mat)
    less(k, 0, 2, 3, 4, 5)
    for x, s in ((x0, -1), (x1, 1)):
        e = x - s * .03
        k.put([(e, y, z + q) for y, q in ((y0 + .1, .1), (y1 - .1, .1), (y1 - .1, h - .1), (y0 + .1, h - .1))] + [(e - s * .02, y, z + q) for y, q in ((y0 + .1, .1), (y1 - .1, .1), (y1 - .1, h - .1), (y0 + .1, h - .1))], [((0, 1, 2, 3), mat, 0, None), ((7, 6, 5, 4), mat, 0, None), ((1, 0, 4, 5), mat, 0, None), ((2, 1, 5, 6), mat, 0, None), ((3, 2, 6, 7), mat, 0, None), ((0, 3, 7, 4), mat, 0, None)])
        less(k, 1, 2, 3, 4, 5)
        if (s > 0) == back:
            for i in range(5):
                y = lerp(y0 + .3, y1 - .3, i / 4)
                k.box(min(e, e + s * .035), max(e, e + s * .035), y - .11, y + .11, z + .14, z + h - .14, mat)
                less(k, 0, 1, 5 if s > 0 else 3)
            continue
        m = (y0 + y1) / 2
        k.box(min(e, e + s * .02), max(e, e + s * .02), m - .02, m + .02, z + .12, z + h - .12, TRIM)
        for y in (m - .82, m - .32, m + .32, m + .82):
            rod(k, [(e + s * .045, y, z + .10), (e + s * .045, y, z + h - .08)], .019, 6)
            for q in (h - .18,):
                k.box(min(e, e + s * .068), max(e, e + s * .068), y - .05, y + .05, z + q, z + q + .06, TRIM)
                less(k, 5 if s > 0 else 3)
            t = .30 if y < m else -.30
            k.box(min(e + s * .055, e + s * .075), max(e + s * .055, e + s * .075), min(y, y + t), max(y, y + t), z + 1.10, z + 1.14, TRIM)
            less(k, 5 if s > 0 else 3)
        for q in (.35, 1.2, 2.1):
            for y in (y0 + .14, y1 - .20):
                k.box(min(e, e + s * .03), max(e, e + s * .03), y, y + .06, z + q, z + q + .13, TRIM)
                less(k, 5 if s > 0 else 3)


def rows(k, p, z, r, most, share, mats=(HULL, SHELL, HULL, STONE)):
    """Freight one walks among: straight rows of whole boxes, one on the other."""
    x0, x1, y0, y1 = p
    for i in range(max(1, int((x1 - x0) / 12.8))):
        x = x0 + 12.8 * i
        for j in range(max(1, int((y1 - y0) / 2.9))):
            if r.random() < share:
                for q in range(r.randint(1, most)):
                    box_of_goods(k, x + .1 * (q % 2), min(x + 12.2, x1) + .1 * (q % 2) - .1, y0 + 2.9 * j, y0 + 2.9 * j + 2.44, z + 2.62 * q, mats[(i + j + q) % len(mats)], r.random() < .5)


def lit_mast(k, x, y, z, h):
    """A rack of hard lights on a pole one stands beside: a flange with its bolts and stiffeners, a collar, steps up it, each
    light in its hood."""
    k.lathe([(.52, z - .01), (.52, z + .035), (.50, z + .05)], 20, TRIM, (x, y), TRIM, flags=(2,))
    less(k, -2)
    for i in range(6):
        a = TAU * i / 6 + .2
        bolt(k, x + .42 * math.cos(a), y + .42 * math.sin(a), z + .05, .036, .03)
        with k.at(x, y, z, a + PI / 6):
            k.put([(q, e, w) for e in (-.012, .012) for q, w in ((.2, .05), (.47, .05), (.2, .42))], [((0, 1, 2), TRIM, 0, None), ((5, 4, 3), TRIM, 0, None), ((0, 3, 4, 1), TRIM, 0, None), ((1, 4, 5, 2), TRIM, 0, None), ((2, 5, 3, 0), TRIM, 0, None)])
            less(k, 2, 4)
    k.lathe([(.23, z + .03), (.20, z + 2.2), (.13, z + h + .2)], 14, SHELL, (x, y), TRIM)
    less(k, -2)
    k.lathe([(.25, z + 2.14), (.25, z + 2.26)], 14, TRIM, (x, y))
    soft_box(k, x - .13, x + .13, y - .36, y - .16, z + 1.05, z + 1.55, MACHINE, r=.02, under=True)
    for i in range(int((h - 3) / .6)):
        k.box(x - .34, x + .34, y - .014, y + .014, z + 2.7 + .6 * i, z + 2.728 + .6 * i, TRIM)
    k.box(x - 2.1, x + 2.1, y - .10, y + .10, z + h - .02, z + h + .10, TRIM)
    k.box(x - 2.1, x + 2.1, y - .10, y + .10, z + h + 1.10, z + h + 1.20, TRIM)
    for i in range(3):
        c = x - 1.25 + 1.25 * i
        soft_box(k, c - .56, c + .56, y - .30, y + .18, z + h + .08, z + h + 1.12, MACHINE, r=.05, under=True)
        k.box(c - .5, c + .5, y - .335, y - .28, z + h + .15, z + h + 1.05, ENGINE)
        less(k, 4)
        k.put([(u, y + q, z + h + w) for u in (c - .58, c + .58) for q, w in ((-.28, 1.13), (-.62, 1.05), (-.62, 1.08), (-.28, 1.17))], [((0, 1, 2, 3), TRIM, 0, None), ((7, 6, 5, 4), TRIM, 0, None)] + [((j, 4 + j, 4 + (j + 1) % 4, (j + 1) % 4), TRIM, 0, None) for j in range(4)])


def bollard(k, x, y, z, mat=SHELL):
    """What ships are tied to: a flange held by eight bolts, a waist, a round head."""
    k.lathe([(.58, z - .01), (.58, z + .04)], 24, TRIM, (x, y))
    less(k, -2)
    for i in range(6):
        bolt(k, x + .49 * math.cos(TAU * i / 6), y + .49 * math.sin(TAU * i / 6), z + .04, .036, .03)
    k.lathe([(.42, z + .03), (.33, z + .13), (.29, z + .30), (.29, z + .62), (.34, z + .76), (.46, z + .86), (.54, z + .93), (.55, z + 1.0), (.52, z + 1.06), (.45, z + 1.10), (.32, z + 1.12)], 19, mat, (x, y), mat)
    less(k, -2)


def hatch(k, x, y, w, d, z):
    """A cover over the deep: a curb, two leaves with folded ribs, hinges, rings to lift them by, blades round it."""
    soft_box(k, x, x + w, y, y + d, z - .02, z + .34, TRIM, r=.04, n=2)
    for i in range(2):
        a, b = x + .12 + i * (w - .20) / 2, x + .08 + (i + 1) * (w - .20) / 2
        soft_box(k, a, b, y + .12, y + d - .12, z + .33, z + .46, PLATES, r=.03)
        for j in range(3):
            q = lerp(a, b, (j + .5) / 3)
            soft_box(k, q - .10, q + .10, y + .30, y + d - .30, z + .45, z + .50, PLATES, r=.025)
        for q in (.2, .8):
            u, v = (x + .02, y + d * q) if i == 0 else (x + w - .30, y + d * q)
            soft_box(k, u, u + .28, v - .16, v + .16, z + .33, z + .52, SHELL, r=.03)
            rod(k, [(u + .14, v - .22, z + .50), (u + .14, v + .22, z + .50)], .035, 8, ends=True)
        c = (b - .22) if i == 0 else (a + .22)
        rod(k, bent([(c, y + d / 2 - .16, z + .45), (c, y + d / 2 - .16, z + .58), (c, y + d / 2 + .16, z + .58), (c, y + d / 2 + .16, z + .45)], .05, 2), .016, 6)
    for t in (0, PI):
        with k.at(x + w / 2, y + d / 2, z, t):
            k.box(-w * .4, w * .4, -d / 2 - .004, -d / 2 + .01, .08, .27, UNDER)
            less(k, 0, 1, 3, 4, 5)
            grille(k, -w * .4, w * .4, -d / 2 - .03, .08, .27, 3, TRIM, .02)


def flanged(k, x0, x1, y, z, r, mat, valve=None):
    """A pipe of the yard along x: it comes up out of the floor and goes back into it, joined by flanges; a valve on it."""
    up = z + .70
    k.pipe(bent([(x0, y, z - .02), (x0, y, up), (x1, y, up), (x1, y, z - .02)], 2.2 * r, 3), r, 18, mat)
    less(k, -1, -2)
    for x in (x0, x1):
        k.lathe([(r * 1.6, z - .01), (r * 1.6, z + .05), (r * 1.15, z + .06)], 16, TRIM, (x, y))
        less(k, -2)
    marks = [lerp(x0, x1, q) for q in (.16, .50, .84)]
    for x in marks:
        with k.frame(Matrix.Translation((x, y, up)) @ Matrix.Rotation(PI / 2, 4, "Y")):
            for q in (-.055, .008):
                k.lathe([(r * 1.42, q), (r * 1.42, q + .047)], 20, TRIM)
            for i in range(6):
                a = TAU * i / 6
                rod(k, [(r * 1.24 * math.cos(a), r * 1.24 * math.sin(a), -.09), (r * 1.24 * math.cos(a), r * 1.24 * math.sin(a), .09)], .018, 4, ends=True)
    if valve is not None:
        x = lerp(x0, x1, valve)
        with k.at(x, y):
            with k.frame(Matrix.Translation((0, 0, up)) @ Matrix.Rotation(PI / 2, 4, "Y")):
                k.lathe([(r * 1.1, -.30), (r * 1.45, -.16), (r * 1.45, .16), (r * 1.1, .30)], 16, SHELL)
            k.lathe([(r * .6, up + r), (r * .6, up + r * 1.9), (r * .3, up + r * 2.0), (.022, up + r * 2.1), (.022, up + r * 3.1)], 10, TRIM)
            k.hoop([(.21 + .02 * math.cos(q * TAU / 5), up + r * 3 + .02 * math.sin(q * TAU / 5)) for q in range(5)], 16, SHELL)
            for i in range(2):
                with k.at(turn=i * PI / 2 + .3):
                    k.box(-.20, .20, -.012, .012, up + r * 3 - .01, up + r * 3 + .012, SHELL)


def wicket(k, x, w, y0, h, mat=SHELL, glass=True):
    """On a wall: a door in its frame, its own panes, hinges, handle, a hood over it, a sill."""
    for a, b in ((x - w / 2 - .12, x - w / 2), (x + w / 2, x + w / 2 + .12)):
        soft_box(k, a, b, y0, y0 + h + .12, -.05, .14, TRIM, r=.015)
    soft_box(k, x - w / 2, x + w / 2, y0 + h, y0 + h + .12, -.05, .14, TRIM, r=.015)
    soft_box(k, x - w / 2 + .012, x + w / 2 - .012, y0 + .02, y0 + h - .012, -.05, .05, mat, r=.012)
    if glass:
        soft_box(k, x - w * .28, x + w * .28, y0 + h * .56, y0 + h * .86, .04, .068, TRIM, r=.01)
        k.box(x - w * .22, x + w * .22, y0 + h * .59, y0 + h * .83, .05, .074, BANDS)
        less(k, 0)
    soft_box(k, x - w * .32, x + w * .32, y0 + .14, y0 + h * .44, .04, .062, mat, r=.01)
    for q in (.16, .5, .84):
        rod(k, [(x - w / 2 + .03, y0 + h * q - .07, .06), (x - w / 2 + .03, y0 + h * q + .07, .06)], .018, 6, ends=True)
    rod(k, bent([(x + w * .36, y0 + h * .44, .05), (x + w * .36, y0 + h * .44, .11), (x + w * .36, y0 + h * .54, .11), (x + w * .36, y0 + h * .54, .05)], .03, 2), .013, 6)
    soft_box(k, x - w / 2 - .25, x + w / 2 + .25, y0 + h + .22, y0 + h + .30, -.05, .62, SHELL, r=.02)


def booth(k, x, y, z, turn):
    """Where the watchman sits: glazed on three sides over a panelled foot, a door behind, a roof that stands out, its lamp."""
    with k.at(x, y, z, turn):
        soft_box(k, -1.35, 1.35, -1.25, 1.25, -.02, .12, TRIM, r=.02)
        soft_box(k, -1.2, 1.2, -1.1, 1.1, .11, .98, STONE, r=.04, n=2)
        k.box(-1.12, 1.12, -1.02, 1.02, .97, 2.32, BANDS)
        less(k, 0, 1)
        for u in (-1.2, 1.08):
            for v in (-1.1, .98):
                soft_box(k, u, u + .12, v, v + .12, .97, 2.34, SHELL, r=.02)
        for a, l, n in ((0, 1.2, 3), (PI / 2, 1.1, 2), (-PI / 2, 1.1, 2)):
            with k.at(turn=a):
                d = -1.1 if a == 0 else -1.2
                for i in range(1, n):
                    u = lerp(-l, l, i / n)
                    k.box(u - .03, u + .03, d + .01, d + .10, .97, 2.33, TRIM)
                    less(k, 0, 1, 4)
                soft_box(k, -l + .1, l - .1, d - .03, d + .1, .96, 1.02, TRIM, r=.014)
                for i in range(n):
                    k.box(lerp(-l, l, i / n) + .10, lerp(-l, l, (i + 1) / n) - .10, d - .016, d + .02, .24, .86, STONE)
                    less(k, 4)
        soft_box(k, -1.5, 1.5, -1.5, 1.35, 2.32, 2.50, SHELL, r=.05, n=2, under=True)
        soft_box(k, -1.2, 1.2, -1.1, 1.0, 2.49, 2.58, TRIM, r=.03)
        cooler(k, -.5, .5, 2.62, 3.12, .5, .8)
        with k.wall((1, 1.1), (-1, 1.1)):
            wicket(k, 1.0, .85, .12, 2.05)


def flight_(k, x, y0, z0, n, w, rise=.19, run=.27):
    """Steps of grating between two stringers, up toward -y; a handrail; a landing at the top."""
    y1, z1 = y0 - n * run, z0 + n * rise
    for u in (x - w / 2 - .03, x + w / 2 + .03):
        k.put([(u + e, y, z) for e in (-.03, .03) for y, z in ((y0 + .05, z0), (y1, z1 - .12), (y1, z1 + .10), (y0 + .05, z0 + .24))], [((0, 1, 2, 3), SHELL, 0, None), ((7, 6, 5, 4), SHELL, 0, None)] + [((j, 4 + j, 4 + (j + 1) % 4, (j + 1) % 4), SHELL, 0, None) for j in range(4)])
        rod(k, bent([(u, y0 - .1, z0 + .1), (u, y0 - .1, z0 + 1.10), (u, y1, z1 + 1.05), (u, y1 - 1.3, z1 + 1.05)], .12, 2), .024, 8)
        for i in range(1, 5):
            t = i / 4
            rod(k, [(u, lerp(y0, y1, t), lerp(z0, z1, t) + .05), (u, lerp(y0, y1, t), lerp(z0, z1, t) + 1.05)], .018, 6)
    for i in range(n):
        y, z = y0 - run * (i + 1), z0 + rise * (i + 1)
        grating(k, x - w / 2, x + w / 2, y, y + run + .02, z, 4)
    grating(k, x - w / 2 - .06, x + w / 2 + .06, y1 - 1.3, y1, z1, 14)
    for q in ((x - w / 2, y1 - 1.2), (x + w / 2, y1 - 1.2), (x - w / 2, y1 - .1), (x + w / 2, y1 - .1)):
        rod(k, [(*q, z0), (*q, z1 - .04)], .045, 9)
        footing(k, *q, z0, .22, r=.018)
    return y1 - .65, z1


def grating(k, x0, x1, y0, y1, z, n):
    """Bars on edge in a frame, one sees between them; its top at z."""
    for y in (y0, y1 - .012):
        k.box(x0, x1, y, y + .012, z - .045, z, TRIM)
    for i in range(1, n):
        y = lerp(y0, y1, i / n)
        k.box(x0, x1, y - .005, y + .005, z - .03, z - .003, TRIM)
        less(k, 3, 5)
    for x in (x0, x1 - .012):
        k.box(x, x + .012, y0, y1, z - .045, z - .001, TRIM)


def gully(k, x0, x1, y, z):
    """A drain along the walk: two lips, bars across."""
    k.box(x0, x1, y - .13, y + .13, z - .02, z + .012, UNDER)
    less(k, 0, 2, 3, 4, 5)
    for d in (-.17, .13):
        k.box(x0, x1, y + d, y + d + .04, z - .02, z + .034, TRIM)
        less(k, 0)
    n = round((x1 - x0) / .55)
    for i in range(n):
        x = lerp(x0, x1, (i + .5) / n)
        k.box(x - .03, x + .03, y - .13, y + .13, z - .02, z + .028, TRIM)
        less(k, 0, 2, 4)


def track(k, x0, x1, y, z):
    """A rail for the crane: a sole, a head, clips by pairs."""
    k.box(x0, x1, y - .15, y + .15, z - .02, z + .03, TRIM)
    less(k, 0)
    soft_box(k, x0, x1, y - .055, y + .055, z + .02, z + .16, STONE, r=.018)
    n = round((x1 - x0) / 2.2)
    for i in range(n):
        x = lerp(x0, x1, (i + .5) / n)
        for d in (-.13, .07):
            k.box(x - .05, x + .05, y + d, y + d + .06, z + .028, z + .06, TRIM)
            less(k, 0)
    for x in (x0 + .15, x1 - .15):
        soft_box(k, x - .15, x + .15, y - .20, y + .20, z, z + .55, SHELL, r=.04, n=2)


def portal(k, x, y0, y1, z, h):
    """The crane that straddles the hatch: bogies on two rails, legs of plate with their flanges, a girder of box plate with
    walkway and rail, the trolley, a beam that grips the boxes, hung from four ropes."""
    if not k.near:
        for y in (y0, y1):
            for d in (-1, 1):
                k.bar((x + d * 3.6, y, z - SUNK), (x + d * 1.6, y, z + h), .8, .8, SHELL)
        k.box(x - 2.1, x + 2.1, y0 - 1.2, y1 + 1.2, z + h - .1, z + h + 1.7, SHELL)
        return
    for y, s in ((y0, 1), (y1, -1)):
        for d in (-1, 1):
            a, b = x + d * 3.6, x + d * 1.6
            # A bogie: two wheels in a case.
            soft_box(k, a - .95, a + .95, y - .30, y + .30, z + .42, z + .92, SHELL, r=.05, n=2, under=True)
            for u in (-.55, .55):
                with k.frame(Matrix.Translation((a + u, y, z + .40)) @ Matrix.Rotation(PI / 2, 4, "X")):
                    k.lathe([(.25, -.09), (.25, .09)], 18, TRIM)
                    k.lathe([(.29, .06), (.29, .10)], 18, TRIM)
                    k.lathe([(.08, -.33), (.08, .33)], 10, TRIM)
            with k.at(a, y - .30, z):
                grille(k, -.35, .35, -.012, .56, .78, 3, TRIM, .02)
            # A leg: four faces that lean, flanges down its corners.
            o = lambda c, w: rect(c - w, c + w, y - w, y + w)
            k.loft([(o(a, .36), z + .90), (o(a, .36), z + 1.02)], TRIM)
            k.loft([(o(a, .27), z + 1.0), (o(b, .27), z + h)], SHELL)
            less(k, -1, -2)
            for u in (-.27, .27):
                k.loft([(rect(a + u - .03, a + u + .03, y - .36, y + .36), z + 1.0), (rect(b + u - .03, b + u + .03, y - .36, y + .36), z + h)], SHELL)
                less(k, -1, -2)
            for i in range(4):
                bolt(k, a + (-.31, .31, -.31, .31)[i], y + (-.31, -.31, .31, .31)[i], z + 1.02, .032, .03)
        soft_box(k, x - 2.9, x + 2.9, y - .16, y + .16, z + h * .40, z + h * .40 + .42, SHELL, r=.02, under=True)
        # A ladder up one leg.
        if s > 0:
            for u in (-.22, .22):
                rod(k, [(x + 3.3 + u, y - .46, z + 1.2), (x + 1.65 + u, y - .46, z + h + 1.0)], .02, 6)
            for i in range(int((h - 1) / .32)):
                t = (.1 + .32 * i) / (h - .2)
                q = x + lerp(3.3, 1.65, t)
                k.box(q - .22, q + .22, y - .472, y - .448, z + 1.2 + (h - .2) * t, z + 1.224 + (h - .2) * t, TRIM)
                less(k, 3, 5)
    for d in (-1.5, 1.5):
        soft_box(k, x + d - .34, x + d + .34, y0 - 1.2, y1 + 1.2, z + h, z + h + 1.5, SHELL, r=.03, under=True)
        n = 12
        for i in range(n + 1):
            y = lerp(y0 - 1.0, y1 + 1.0, i / n)
            k.box(x + d - .385, x + d + .385, y - .02, y + .02, z + h + .06, z + h + 1.46, SHELL)
            less(k, 0, 1)
    for y in (y0 - 1.0, y1 + 1.0):
        soft_box(k, x - 1.2, x + 1.2, y - .2, y + .2, z + h + .2, z + h + 1.2, SHELL, r=.03, under=True)
    # Walkway outside, its rail.
    grating(k, x + 1.9, x + 2.6, y0 - 1.0, y1 + 1.0, z + h + .30, 60)
    for q in (.55, 1.05):
        rod(k, [(x + 2.58, y0 - 1, z + h + .3 + q), (x + 2.58, y1 + 1, z + h + .3 + q)], .022, 6, ends=True)
    for i in range(10):
        y = lerp(y0 - .95, y1 + .95, i / 9)
        rod(k, [(x + 2.58, y, z + h + .26), (x + 2.58, y, z + h + 1.35)], .018, 5)
        k.bar((x + 1.84, y, z + h + .04), (x + 2.6, y, z + h + .24), .05, .06, SHELL)
    # The trolley, its cabin, the ropes, the beam that grips.
    y = lerp(y0, y1, .42)
    soft_box(k, x - 1.9, x + 1.9, y - 1.5, y + 1.5, z + h + 1.52, z + h + 1.85, TRIM, r=.04, under=True)
    soft_box(k, x - .9, x + .5, y - 1.0, y + 1.0, z + h + 1.84, z + h + 2.7, MACHINE, r=.06, n=2)
    with k.frame(Matrix.Translation((x + 1.1, y, z + h + 2.25)) @ Matrix.Rotation(PI / 2, 4, "X")):
        k.lathe([(.48, -1.1), (.48, -1.02), (.34, -1.0), (.34, 1.0), (.48, 1.02), (.48, 1.1)], 16, TRIM)
    soft_box(k, x - .8, x + .8, y + 1.6, y + 3.2, z + h - 2.2, z + h - .1, BANDS, SHELL, r=.05, under=True)
    soft_box(k, x - .9, x + .9, y + 1.5, y + 3.3, z + h - 2.35, z + h - 2.0, STONE, r=.05, under=True)
    k.box(x - .5, x + .5, y - .5, y + .5, z + h - .22, z + h - .12, ENGINE)
    low = z + h * .52
    for a in (-1, 1):
        for b in (-1, 1):
            rod(k, [(x + a * .9, y + b * .8, z + h + 1.5), (x + a * .9, y + b * .8, low + .5)], .018, 4)
    soft_box(k, x - 1.2, x + 1.2, y - 1.0, y + 1.0, low + .12, low + .5, SHELL, r=.05, under=True)
    for b in (-1, 1):
        soft_box(k, x - 5.6, x + 5.6, y + b * .55 - .14, y + b * .55 + .14, low, low + .30, SHELL, r=.03, under=True)
        for a in (-1, 1):
            soft_box(k, x + a * 5.75 - .17, x + a * 5.75 + .17, min(y + b * .4, y + b * 1.22), max(y + b * .4, y + b * 1.22), low - .06, low + .32, SHELL, r=.03, under=True)
            k.box(x + a * 5.75 - .07, x + a * 5.75 + .07, y + b * 1.1 - .07, y + b * 1.1 + .07, low - .24, low - .04, TRIM)


def landing(k, p, z):
    """A place to come down, empty: a rim round a plate, a ring, lamps at the corners; shut doors over the hold under it."""
    x0, x1, y0, y1 = p
    cx, cy, q = (x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0)
    for a in ((x0, x1, y0, y0 + 1.0), (x0, x1, y1 - 1.0, y1), (x0, x0 + 1.0, y0 + 1.004, y1 - 1.004), (x1 - 1.0, x1, y0 + 1.004, y1 - 1.004)):
        soft_box(k, *a, z, z + .28, SHELL, r=.05, n=2)
    k.hoop([(q * .28, z - .03), (q * .28 + .7, z - .03), (q * .28 + .68, z + .035), (q * .28 + .02, z + .035)], 56, SHELL, (cx, cy))
    less(k, *range(0, 224, 4))
    # Two leaves, their seam, the plates of their hinges, sunk eyes.
    for s in (-1, 1):
        a, b = sorted((cx + s * .06, cx + s * 6.2))
        soft_box(k, a, b, cy - 5.2, cy + 5.2, z - .02, z + .07, PLATES, r=.03)
        for i in range(4):
            y = cy - 3.9 + 2.6 * i
            soft_box(k, min(b, a + 5.3) - .5 if s > 0 else a - .1, b + .1 if s > 0 else a + .9, y - .3, y + .3, z + .06, z + .13, TRIM, r=.02)
            for u in (.15, .6):
                bolt(k, (b - u) if s > 0 else (a + u), y, z + .13, .04, .03)
        soft_box(k, *sorted((cx + s * .10, cx + s * .42)), cy - 5.0, cy + 5.0, z + .06, z + .085, SHELL, r=.01)
    for x in (x0 + .5, x1 - .5):
        for y in (y0 + .5, y1 - .5):
            beacon(k, x, y, z, .4, 1.1, .3)


def beacon(k, x, y, z, w, h, lamp):
    """A low post of light: a foot, a panelled case, the light in a cage under its lid."""
    soft_box(k, x - w - .08, x + w + .08, y - w - .08, y + w + .08, z - .02, z + .32, SHELL, r=.04, n=2)
    soft_box(k, x - w * .92, x + w * .92, y - w * .92, y + w * .92, z + .31, z + h - .06, TRIM, r=.03)
    for a in range(4):
        with k.at(x, y, z, a * PI / 2):
            k.box(-w * .66, w * .66, -w * .92 - .018, -w * .9, .42, h - .30, SHELL)
            less(k, 4)
            grille(k, -w * .6, w * .6, -w * .92 - .02, h - .25, h - .11, 2, TRIM, .02)
    soft_box(k, x - w, x + w, y - w, y + w, z + h - .07, z + h, SHELL, r=.02, under=True)
    e = lamp / .3 * .3
    k.box(x - e, x + e, y - e, y + e, z + h - .01, z + h + lamp, ENGINE)
    less(k, 0)
    for a in (-1, 1):
        for b in (-1, 1):
            rod(k, [(x + a * (e + .035), y + b * (e + .035), z + h - .02), (x + a * (e + .035), y + b * (e + .035), z + h + lamp + .03)], .02, 6)
    soft_box(k, x - e - .09, x + e + .09, y - e - .09, y + e + .09, z + h + lamp + .004, z + h + lamp + .06, TRIM, r=.02, under=True)


def shelter(k, x0, x1, h):
    """The shelter along the north side, built: frames of plate with their flanges on bolted feet, struts, purlins, a folded
    roof, a glazed back in its posts, benches, lamps in their troughs."""
    way = [(48.6, -.05), (47.6, 5.4), (43, 7.6), (36.4, 8.9)]
    deep = [1.3, 1.1, .9, .4]
    for i in range(7):
        x = lerp(x0, x1, i / 6)
        k.beam([(x, y, h + z) for y, z in way], .07, deep, SHELL, (1, 0, 0))
        for s in (-1, 1):
            path = []
            for j, (y, z) in enumerate(way):
                a, b = way[max(j - 1, 0)], way[min(j + 1, 3)]
                l = math.dist(a, b)
                path.append((x, y + s * deep[j] / 2 * (b[1] - a[1]) / l, h + z - s * deep[j] / 2 * (b[0] - a[0]) / l))
            path[0] = (x, path[0][1], h)
            k.beam(path, .42, .05, SHELL, (1, 0, 0))
        footing(k, x, 48.55, h, .8, 1.75, thick=.045, r=.045)
        rod(k, [(x, 41.4, h), (x, 43.6, h + 7.3)], .13, 12)
        footing(k, x, 41.4, h, .5, thick=.035, r=.034)
        soft_box(k, x - .2, x + .2, 43.3, 43.95, h + 7.0, h + 7.14, SHELL, r=.02, under=True)
    for y, z in ((47.0, 5.95), (45.0, 6.92), (42.0, 8.10), (39.2, 8.68), (36.9, 9.10)):
        k.box(x0 - .6, x1 + .6, y - .07, y + .07, h + z, h + z + .22, TRIM)
        less(k, 1)
    n = 21
    prof = [(48.3, 5.85), (43, 8.35), (36, 9.55)]
    v, f = [], []
    for i in range(2 * n + 1):
        u = lerp(x0 - .8, x1 + .8, i / (2 * n))
        v += [(u, y, h + z + (.05 if i % 4 in (1, 2) else 0)) for y, z in prof]
    for i in range(2 * n):
        for j in range(2):
            f.append(((3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j), ROOF, 0, None))
    raw(k, v, [(tuple(reversed(c)), *q) for c, *q in f])
    raw(k, [(x, y, z - .02) for x, y, z in v], [(c, PLATES, *q) for c, _, *q in f])
    k.box(x0 - .85, x1 + .85, 35.9, 36.0, h + 9.40, h + 9.68, SHELL)
    stand(k, x0 + 1, x1 - 1, 47.0, 47.2, h, h + 5.2, BANDS)
    m = 11
    for i in range(m + 1):
        x = lerp(x0 + 1, x1 - 1, i / m)
        soft_box(k, x - .05, x + .05, 46.90, 47.02, h, h + 5.2, TRIM, r=.012)
    for z in (0, .95, 3.2, 5.12):
        k.box(x0 + 1, x1 - 1, 46.93, 47.01, h + z, h + z + .09, TRIM)
        less(k, 4)
    for i in range(4):
        a, b = x0 + 2.4 + 7 * i, x0 + 6.4 + 7 * i
        bench(k, (a + b) / 2, 45.6, h, PI, 4.0, SHELL)
        k.box(a, b, 42.0, 42.3, h + 7.62, h + 7.72, ENGINE)
        k.put([(u, 42.15 + p, h + q) for u in (a - .06, b + .06) for p, q in ((-.26, 7.60), (-.15, 7.80), (.15, 7.80), (.26, 7.60))], [((3, 2, 1, 0), TRIM, 0, None), ((4, 5, 6, 7), TRIM, 0, None)] + [((j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j), TRIM, 0, None) for j in range(4)])
        less(k, 5)
        for u in (a + .3, b - .3):
            rod(k, [(u, 42.15, h + 7.78), (u, 42.15, h + 8.12)], .014, 4)
    for i in range(3):
        bin_(k, x0 + 8.0 + 7 * i - .1, 45.6, h, SHELL)


def quay(k, h, r):
    """All that one stands beside on the quay (near)."""
    landing(k, (4, 48, 8, 44), h)
    for y in (10.6, 41.4):
        track(k, 6.2, 45.8, y, h)
    portal(k, 27.5, 10.6, 41.4, h, 11.5)
    shelter(k, -47, -18, h)
    # The control house: its steps with a nosing, the masses, then its doors, stairs, gutters, what cools it.
    for i in range(3):
        soft_box(k, -50, -24 + .8 * i, -50, -26 + .8 * i, h, h + .45 - .15 * i, PLATES, DECK, r=.025)
        k.box(-49.9, -24.03 + .8 * i, -26.10 + .8 * i, -26.03 + .8 * i, h + .44 - .15 * i, h + .457 - .15 * i, SHELL)
        k.box(-24.10 + .8 * i, -24.03 + .8 * i, -49.9, -26.12 + .8 * i, h + .44 - .15 * i, h + .457 - .15 * i, SHELL)
    z = h + .45
    tole(k, [(-46, z - .1), (-31, z - .1), (-29, z + 8.6), (-33, z + 12), (-46, z + 12)], -47, -36, PLATES, STONE, ROOF)
    tole(k, [(-47, z + 8.4), (-28.6, z + 8.4), (-27.2, z + 11), (-31, z + 13.2), (-47, z + 13.2)], -48, -35, BANDS, BANDS, ROOF)
    with k.wall((-31, -36), (-46, -36)):
        mouth(k, 7, 5, z + .1, 3.4, .7)
        wicket(k, 12.6, .95, z, 2.15)
        for u in (.9, 13.9):
            rod(k, [(u, z, .16), (u, z + 8.4, .16)], .075, 12, TRIM)
            for q in range(4):
                soft_box(k, u - .11, u + .11, z + .4 + 2.3 * q, z + .47 + 2.3 * q, 0, .25, TRIM, r=.012, under=False)
        for u in (3.55, 10.45):
            soft_box(k, u - .16, u + .16, z, z + .95, .75, 1.10, SHELL, r=.04, n=2)
        for q in range(3):
            # Plates riveted on, the joints one sees.
            soft_box(k, .25, 14.6, z + 5.75 + .95 * q, z + 5.83 + .95 * q, -.02, .035, TRIM, r=.01)
    y, top = flight_(k, -46.85, -36.6, z, 18, 1.0)
    with k.wall((-46, -36), (-46, -47)):
        wicket(k, -36 - y, .85, top, 2.05)
        for q in range(2):
            with k.upright():
                cooler(k, 8.6, 9.9, z + 1.0 + 1.6 * q, z + 1.95 + 1.6 * q, .02, .5)
    for q in (z + 8.4, z + 13.12):
        k.box(-47.1, -31, -35.03, -34.93, q - .02, q + .10, SHELL)
        less(k, 4)
    k.mast(-42, -42, z + 13.1, .2, 4)
    booth(k, -26.6, -28.8, z, PI / 2)
    cabinet(k, -30.6, -27.6, z, PI, 1.0, .5, 1.5, STONE)
    cabinet(k, -31.75, -27.6, z, PI, 1.0, .5, 1.5, STONE)
    # Freight in rows, by the south walk and in the west.
    r2 = random.Random(4)
    rows(k, (2, 28, -47, -38), h, r2, 2, .75)
    rows(k, (32, 46, -47, -32), h, r2, 3, .7, (SHELL, HULL, STONE, HULL))
    rows(k, (-49, -36, 8, 26), h, r2, 2, .55, (STONE, HULL, SHELL, HULL))
    for x in (4.5, 11.5, 17.5, 24.5):
        soft_box(k, x - .9, x + .9, -36.9, -36.66, h - .02, h + .17, SHELL, r=.05, n=2)
        for u in (-.7, .7):
            bolt(k, x + u, -36.78, h + .17, .034, .02)
    for i in range(9):
        bollard(k, 6 + 5 * i, 5.2, h)
    for x, y, w, d in ((-32, 10, 8, 6), (-30, 20, 6, 7), (12, -28, 9, 7)):
        hatch(k, x, y, w, d, h)
    for i in range(3):
        flanged(k, -34, -19.4, 29 + i * .85, h, .20, (STONE, SHELL, STONE)[i], (.33, None, .67)[i])
    for x in (-31.4, -22.0):
        soft_box(k, x - .10, x + .10, 28.55, 31.15, h, h + .49, TRIM, r=.02)
    trunk(k, -20.4, -19.0, 25.9, 26.7, h, .8, HULL)
    trunk(k, -22.0, -20.6, 25.9, 26.7, h, .8, STONE)
    for x, y in ((-18, -14), (0, -14), (-18, 6), (0.5, 48), (49, -14), (-49, 5)):
        lit_mast(k, x, y, h, 11)
    gully(k, 3, 48, 3.2, h)
    gully(k, -48, -17, 3.2, h)


def rim_of(k, h, e):
    """A rail of steel with an opening on each side, never in the middle; a post of light each side of it."""
    for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
        with k.at(turn=q * PI / 2):
            y, up = -e + .5, h + .02 * q
            for a, b in ((-e + .3, at - 7), (at + 7, e - .3)):
                if k.near:
                    with small(k):
                        railing(k, a, b, y, h, up, SHELL, .22)
                    continue
                stand(k, a, b, y - .3, y + .3, h, up + .22, SHELL)
                k.box(a, b, y - .12, y + .12, up + 1.02, up + 1.18, TRIM)
            for x in (at - 7, at + 7):
                if k.near:
                    with small(k):
                        beacon(k, x, y, h, .62, 1.9, .5)
                else:
                    stand(k, x - .7, x + .7, y - .7, y + .7, h, h + 1.9, SHELL, TRIM)


def plaza(k, p, s):
    """The quay: a square level with the deck, two broad walks free across it. An empty berth under its crane, freight, a
    raked shelter, the control house; hard lights over all of it. The deck is at the top."""
    h, r, e = 90.0, random.Random(s), 52.0
    with k.heap("body"):
        o = rect(-50, 50, -50, 50)
        k.loft([(o, -31.5), (o, 0), (o, h - 9)], [UNDER, PIERS], ROOF, TRIM)
        k.loft([(rect(-49.9, 49.9, -49.9, 49.9), h - 9.4), (rect(-51.2, 51.2, -51.2, 51.2), h - 3), (rect(-e, e, -e, e), h - 2.4), (rect(-e, e, -e, e), h)], [PLATES, SHELL, SHELL], DECK, TRIM)
    with laid(k):
        for i in range(4):
            with k.at(turn=i * PI / 2):
                flank(k, [(-49, 14), (49, 14), (49, 80), (-49, 80)], -50, -1, 16, 78, r)
        # A step out over the canyon at each opening of the rail.
        for q, at in enumerate((-9.6, -4.0, 9.6, 12.0)):
            with k.at(turn=q * PI / 2):
                o = [(at - 6, -e + .5), (at - 4.2, -54.8), (at + 4.2, -54.8), (at + 6, -e + .5)]
                k.loft([([(lerp(at, x, .8), lerp(-e + .5, y, .4)) for x, y in o], h - 2.3), (o, h - .6), (o, h)], SHELL, DECK, TRIM)
    walks = [(rect(-51.5, 51.5, -9.6, -9.0), SHELL), (rect(-51.5, 51.5, 1.6, 2.2), SHELL), (rect(-15.4, -14.8, -51.5, 51.5), SHELL), (rect(-4.4, -3.8, -51.5, 51.5), SHELL)]
    k.inlay(h, DECK, k.by(walks + [(rect(-51, 51, -8.6, -8.4), LAMP)], walks[:2], []))
    if k.far:
        k.box(-46, -18, 38, 48, h - .3, h + 9, PLATES, ROOF)
        with laid(k):
            return portal(k, 27.5, 10.6, 41.4, h, 11.5)
    with laid(k):
        rim_of(k, h, e)
        if k.near:
            with small(k):
                return quay(k, h, r)
        portal(k, 27.5, 10.6, 41.4, h, 11.5)
        # The shelter along the north side: raked frames that carry a roof of plates.
        x0, x1 = -47, -18
        for i in range(3):
            x = lerp(x0, x1, i / 2)
            k.beam([(x, 48.6, h - .05), (x, 47.6, h + 5.4), (x, 43, h + 7.6), (x, 36.4, h + 8.9)], .5, [1.3, 1.1, .9, .4], SHELL, (1, 0, 0))
            k.bar((x, 41.4, h - .05), (x, 43.6, h + 7.4), .3, .3, TRIM)
        o = [(48.2, 5.7), (43, 8.15), (36, 9.35), (36, 9.65), (43, 8.5), (48.4, 6.1)]
        v = [(x, y, h + z) for x in (x0 - .8, x1 + .8) for y, z in o]
        k.put(v, [(tuple(range(6)), TRIM, 0, None), (tuple(reversed(range(6, 12))), TRIM, 0, None)] + [((6 + j, 6 + (j + 1) % 6, (j + 1) % 6, j), ROOF if j in (3, 4) else PLATES, 0, None) for j in range(6)])
        stand(k, x0 + 1, x1 - 1, 47.0, 47.4, h, h + 5.2, BANDS)
        # The control house on its raised corner, three steps up.
        for i in range(3):
            stand(k, -50, -24 + .8 * i, -50, -26 + .8 * i, h, h + .45 - .15 * i, PLATES, DECK)
        z = h + .45
        tole(k, [(-46, z - .1), (-31, z - .1), (-29, z + 8.6), (-33, z + 12), (-46, z + 12)], -47, -36, PLATES, STONE, ROOF)
        tole(k, [(-47, z + 8.4), (-28.6, z + 8.4), (-27.2, z + 11), (-31, z + 13.2), (-47, z + 13.2)], -48, -35, BANDS, BANDS, ROOF)
        k.mast(-42, -42, z + 13.1, .2, 4)
        # Freight in rows, by the south walk and in the west.
        freight(k, (2, 28, -47, -36), h, r, 2)
        freight(k, (32, 46, -47, -30), h, r, 3)
        freight(k, (-49, -36, 8, 26), h, r, 2, .6)
        # Hatches.
        for x, y, w, d in ((-32, 10, 8, 6), (-30, 20, 6, 7), (12, -28, 9, 7)):
            stand(k, x, x + w, y, y + d, h, h + .5, TRIM, MACHINE)
        for x, y in ((-18, -14), (0, -14), (-18, 6), (0.5, 48), (49, -14), (-49, 5)):
            flood(k, x, y, h, 11)


# ---- Towers: from the floor of the streets up; the crust hides them to about 90 m ----

def rooted(k, o, z1, tall, wall=PIERS, top=DECK, apart=False):
    """What stands in the crust, its foot buried; apart: away from the rest."""
    with laid(k) if apart else k.heap("body"):
        k.loft([(o, -0.35 * tall), (o, 0), (o, z1)], [UNDER, wall], top, TRIM)


def legs(k, x, ys, z0, z1, w, r, n, tall, plates=()):
    """A pair of lattice legs and what ties them."""
    a, b = ys
    for y in ys:
        rooted(k, square(x, y, w + 5), z0, tall, PLATES, apart=True)
        with laid(k):
            lattice(k, (x, y, z0 - SUNK), (x, y, z1), w, w, n, TRIM, r, False)
            if not k.far:
                for z, m in plates:
                    k.box(x - w * .66, x + w * .66, y - w * .66, y + w * .66, z, z + 3.4, m, DECK)
    if k.near:
        with laid(k):
            z = z0 + 30
            while z < z1 - 20:
                k.bar((x, a, z), (x, b, z + (b - a) * .9), r * 2, r * 2, TRIM)
                k.bar((x, b, z), (x, a, z + (b - a) * .9), r * 2, r * 2, TRIM)
                k.bar((x, a, z), (x, b, z), r * 2.4, r * 2.4, TRIM)
                z += (b - a) * 1.8


def brow(k, x0, x1, y0, y1, z, t, r, masts, long, top):
    """The head of a plate: a bridge of slits, its lid, plant, aerials (none above `top`)."""
    k.box(x0 + 1, x1 - 1, y0 - .9, y1 + .9, z - 1, z + t, BANDS, ROOF)
    k.box(x0 - .5, x1 + .5, y0 - 1.5, y1 + 1.5, z + t - .2, z + t + 1.2, PLATES, ROOF)
    if k.far:
        return
    k.box(lerp(x0, x1, .25), lerp(x0, x1, .8), lerp(y0, y1, .2), lerp(y0, y1, .8), z + t + 1, z + t + 6, MACHINE, ROOF)
    for i in range(k.by(masts, 1, 0)):
        x, y, l = r.uniform(lerp(x0, x1, .1), lerp(x0, x1, .9)), r.uniform(y0 + 1, y1 - 1), long * r.uniform(.6, 1)
        k.mast(x, y, z + t + 1, max(.4, long / 60), min(l, top - z - t - 1.2), 5)


def raked(k, a, b, y0, y1, every, mat=BANDS):
    """Storeys that stand out of a raking back, from a to b (x, z), a deck on each."""
    n = max(1, int((b[1] - a[1]) / every))
    for j in range(n):
        f = (j + .5) / n
        x, z = lerp(a[0], b[0], f), lerp(a[1], b[1], f)
        k.box(x - 3, x + 4.0, y0, y1, z, z + 9, mat, DECK)


def head(q):
    """The top of a profile: its height, from x to x."""
    t = max(z for _, z in q)
    xs = [x for x, z in q if z == t]
    return t, min(xs), max(xs)


def deco(k, p, s):
    """The prow: three plates, the middle one the highest, that lean out over nothing; a pair of lattice legs,
    alone in front, takes the weight of the head. Between them a gate, ships on its deck."""
    # (Drawn a little wider than there is room for.)
    with k.frame(Matrix.Diagonal((.90, .92, 1, 1))):
        prow(k, s)


def prow(k, s):
    r = random.Random(s * 5 + 1)
    rooted(k, facet(rect(-14, 82, -56, 56), 8)[0] if not k.far else rect(-14, 82, -56, 56), 74, 900)

    def prof(f, d=0.0):
        o = ((26, 30), (84, 30), (80, 110), (60, 330), (48, 540), (42, 760), (28, 838), (-44, 838), (-76, 796), (-81, 716), (-70, 640), (-8, 390), (18, 180))
        return [(x + d, z * f if z > 30 else z) for x, z in ([o[i] for i in (0, 1, 3, 5, 6, 7, 9, 10, 11)] if k.far else o)]
    plates = (((-13, 13), prof(1.0), STONE), ((-39, -16.5), prof(.84, 4), PLATES), ((16.5, 37), prof(.91, 2), PLATES))
    with k.heap("body"):
        k.box(22, 42, -30, 30, 60, 640, TRIM, ROOF)
    for (y0, y1), q, m in plates:
        tole(k, q, y0, y1, m)
        t, a, b = head(q)
        brow(k, a + 4, b - 2, y0, y1, t, 6, r, 2, 46, 899)
        if k.far:
            continue
        with laid(k):
            for u in (7, 8, 9, 10):
                band(k, q[u], q[u + 1], y0, y1, SHELL, .5, .3)
            if k.near:
                fins(k, q[12], q[11], y0, y1, 4, 2.4, thick=1.0)
                fins(k, q[11], q[10], y0, y1, 4, 2.4, thick=1.0)
                for u in (2, 3, 4):
                    for y in (y0 + 4, y1 - 4):
                        mains(k, [(q[u][0] + 1.6, y, q[u][1]), (q[u + 1][0] + 1.6, y, q[u + 1][1])], 1.8)
                    raked(k, q[u], q[u + 1], y0 + 2, y1 - 2, 34)
    if not k.far:
        with laid(k):
            for y, face, q, z0 in ((-39, -1, plates[1][1], 78), (37, 1, plates[2][1], 78), (-13, -1, plates[0][1], 716), (13, 1, plates[0][1], 772)):
                flank(k, q, y, face, z0, head(q)[0] - 6, r, 24, z0 < 100, 1.1)
            for y in (-14.7, 14.7):
                for u, v in (((14, 210), (-8, 372)), ((-8, 372), (-64, 560))):
                    k.bar((u[0] + 9, y, u[1]), (v[0] + 12, y, v[1]), .9, .9, ENGINE)
                k.box(41.8, 42.6, y - .5, y + .5, 300, 640, LAMP)
    legs(k, -74, (-22, 22), 76, 652, 9, .8, 44, 900, ((210, SHELL), (360, PLATES), (500, PLATES)))
    k.box(-83, -64, -30, 31, 640, 655, PLATES, TRIM)
    # The gate: a deck across it.
    tole(k, [(-80, 261), (6, 261), (12, 268), (-84.5, 268)], -36, 36, PLATES, SHELL, DECK)
    if not k.far:
        with laid(k):
            berth(k, (-82, -46, -33, 3), 268, True)
            berth(k, (-40, -10, -32, 2), 268, True, 1.57)
            freight(k, (-44, -6, 10, 33), 268, r, 3)
            flood(k, -82, 33, 268, 16)
            for y in (-24, 0, 24):
                lattice(k, (-78, y, 258.5), (4, y, 258.5), 3, 5, 14, TRIM, .4)
    # The foot: castles and freight among the roofs.
    for x0, x1, y0, y1, a in ((-10, 24, -54, -42, 112), (44, 84, -52, -20, 128), (42, 80, 20, 54, 104), (-8, 34, 40, 55, 122)):
        k.box(x0, x1, y0, y1, 66, a, STONE if a > 115 else PLATES, DECK)
        if not k.far:
            with laid(k):
                k.box(x0 - .4, x1 + .4, y0 - .4, y1 + .4, a - 2.2, a + .06, SHELL, DECK)
                freight(k, (x0 + 2, x1 - 2, y0 + 2, y1 - 2), a + .06, r, 2)
                for i in range(k.by(4, 0, 0)):
                    u, v = rect(x0, x1, y0, y1)[i], rect(x0, x1, y0, y1)[(i + 1) % 4]
                    with k.wall(u, v):
                        for z in range(76, a - 9, 13):
                            panel(k, 1.5, math.dist(u, v) - 1.5, z, z + 8, 1.2, r.choice((BANDS, PIERS, BANDS)), ROOF)


def twin(k, p, s):
    """The gate: a raking plate and a lattice derrick, unequal, a freight hall hung from one through the other
    and on past it, over the void; the boom over all."""
    r = random.Random(s * 3 + 7)
    t = 560.0
    rooted(k, rect(8, 72, -32, 32), 74, 700)
    if k.far:
        rooted(k, rect(-73, -29, -28, 28), 68, 700, apart=True)
        with laid(k):
            for y0, y1, z, m in ((-26, -7, 521, PLATES), (-7, 27, 560, STONE)):
                tole(k, [(16, 60), (72, 60), (54, 350), (48, z), (14, z), (10, 350)], y0, y1, m)
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                k.bar((-51 + sx * 16, sy * 21, 66), (-51 + sx * 9, sy * 14, 480), 4, 4, TRIM)
            k.box(-73.6, 22, -18, 18, 336, 388, BANDS, DECK)
            k.box(-54, -48, -3, 3, 480, 666, SHELL)
            k.box(-74, 74, -2, 2, 626, 634, SHELL)
            k.bar((66, 0, 628), (66, 0, 548), 3, 3, HULL)
        return
    pr = [(16, 30), (72, 30), (68, 130), (54, 350), (56, t - 40), (48, t), (14, t), (4, t - 30), (10, 350), (24, 130)]
    for y0, y1, d, m in ((-26, -10, 0, PLATES), (-7, 9, 1, STONE), (12, 27, -1, PLATES)):
        q = [(x + d * 2, z * (1 + .07 * d) if z > 340 else z) for x, z in pr]
        tole(k, q, y0, y1, m)
        z, a, b = head(q)
        brow(k, a + 1, b - 1, y0, y1, z, 5, r, 2, 44, 699)
        with laid(k):
            band(k, q[8], q[7], y0, y1, SHELL, .5)
            band(k, q[7], q[6], y0, y1, SHELL, .5)
            if k.near:
                fins(k, q[9], q[8], y0, y1, 3, 2.2, thick=.9)
                raked(k, q[2], q[3], y0 + 1.5, y1 - 1.5, 42)
            mains(k, [(q[2][0] + 1.6, (y0 + y1) / 2, 76), (q[3][0] + 1.6, (y0 + y1) / 2, 350), (q[4][0] + 1.6, (y0 + y1) / 2, t - 44)], 1.7)
            if d < 1:
                flank(k, q, y0 if d == 0 else y1, -1 if d == 0 else 1, 78, z - 5, r, 18)
    with k.heap("body"):
        k.box(22, 46, -20, 20, 60, t - 60, TRIM, ROOF)
    with laid(k):
        for y in (-8.5, 10.5):
            k.box(20, 21, y - .4, y + .4, 120, t - 60, ENGINE)
    # The derrick: four legs drawn together, floors in it.
    rooted(k, rect(-73, -29, -28, 28), 68, 700, apart=True)
    h = 480.0
    with laid(k):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            lattice(k, (-51 + sx * 16, sy * 21, 66), (-51 + sx * 9, sy * 14, h), 5.4, 5.4, 34, TRIM, .6, False)
        for i in range(k.by(7, 3, 1)):
            f = (i + .6) / k.by(7, 3, 1)
            z, a, b = lerp(68, h, f), lerp(20, 13, f), lerp(24, 17, f)
            k.box(-51 - a, -51 + a, -b, b, z, z + 2, SHELL if i % 3 == 1 else TRIM, DECK)
            if i % 2 == 0:
                k.box(-51 - a * .66, -51 + a * .66, -b * .7, b * .7, z + 1.9, z + 15, BANDS if i % 4 else MACHINE, ROOF)
            if k.near:
                for sy in (-1, 1):
                    k.bar((-51 - a, sy * b, z), (-51 + a, sy * b, min(z + 54, h)), 1.0, 1.0, TRIM)
        k.box(-52, -50, -1, 1, 76, h - 4, ENGINE)
    # The hall through both.
    z = 336.0
    tole(k, [(-74.6, z + 10), (-66, z), (28, z), (28, z + 52), (-60, z + 52), (-74.6, z + 38)], -18, 18, BANDS, PLATES, DECK)
    with laid(k):
        for a, b in (((-70, -18), (18, -18)), ((18, 18), (-70, 18))):
            with k.wall(a, b):
                for i in range(k.by(11, 4, 0)):
                    c = lerp(5, 80, i / k.by(10, 3, 1))
                    panel(k, c - .8, c + .8, z + 3.2, z + 46, 2.2, TRIM)
                panel(k, 4, 84, z + 46, z + 51.6, 2.6, SHELL)
                panel(k, 4, 84, z + .2, z + 3.4, 2.6, SHELL)
                for i in range(k.by(3, 0, 0)):
                    panel(k, 9 + 24 * i, 24 + 24 * i, z + 6, z + 14, .5, LAMP)
        for x in (-64, -40, -20, 0):
            k.box(x - 1.6, x + 1.6, -6, 6, z - .7, z + .1, ENGINE)
        for x, d in ((-62, 70), (-14, 104), (2, 48)):
            for y in (-3, 3):
                k.bar((x, y, z + .2), (x, y, z - d), .4, .4, TRIM)
            k.box(x - 7, x + 7, -4.4, 4.4, z - d - 8, z - d, HULL)
        berth(k, (-34, -4, -15, 15), z + 52, True)
        freight(k, (-58, -36, -14, 14), z + 52, r, 3)
    # The boom over all.
    with laid(k):
        lattice(k, (-51, 0, h), (-51, 0, h + 60), 7, 7, 9, SHELL, .6)
        lattice(k, (-74, 0, h + 150), (74, 0, h + 150), 5, 6, 26, SHELL, .5)
        lattice(k, (-51, 0, h + 60), (-51, 0, h + 148), 5, 5, 14, SHELL, .5)
        if k.near:
            for x in (-70, 10, 60):
                k.bar((-51, 0, h + 186), (x, 0, h + 153), .6, .6, TRIM)
            k.bar((-51, 0, h + 152), (-51, 0, h + 188), 2.4, 2.4, SHELL)
        for x, d in ((66, 74), (-68, 60)):
            k.bar((x, 0, h + 148), (x, 0, h + 148 - d), k.by(.4, .8, 1), k.by(.4, .8, 1), TRIM)
            k.box(x - 6, x + 6, -2.4, 2.4, h + 142 - d, h + 148 - d, HULL)
        if k.near:
            k.box(73.4, 74.6, -.8, .8, h + 153, h + 154.6, LAMP)


def fin(k, p, s):
    """The keel set upright: a tall blade of three plates that draws in as it climbs, stayed by two lattices that
    leave the crust far from it and meet it at two thirds."""
    r = random.Random(s * 11)
    rooted(k, facet(rect(-34, 44, -36, 36), 8)[0] if not k.far else rect(-34, 44, -36, 36), 76, 800)
    pr = [(-24, 30), (40, 30), (37, 160), (26, 420), (20, 690), (12, 732), (-8, 732), (-20, 700), (-22, 640), (-12, 420), (-20, 160)]
    if k.far:
        pr = [pr[i] for i in (0, 1, 3, 5, 6, 8, 9)]
    made = []
    for y0, y1, f, d, m in ((-16, -5.5, .80, 2, PLATES), (-4, 5, 1.0, 0, STONE), (6.5, 16, .66, 4, PLATES)):
        q = [(x + d, z * f if z > 30 else z) for x, z in pr]
        made.append(q)
        tole(k, q, y0, y1, m)
        t, a, b = head(q)
        brow(k, a, b, y0, y1, t, 5, r, 1, 50, 799)
        if k.far:
            continue
        with laid(k):
            for u in (6, 7, 8):
                band(k, q[u], q[u + 1], y0, y1, SHELL, .45)
            if k.near:
                fins(k, q[10], q[9], y0, y1, 2, 2.0, thick=.9)
                for u in (2, 3):
                    mains(k, [(q[u][0] + 1.2, (y0 + y1) / 2, q[u][1]), (q[u + 1][0] + 1.2, (y0 + y1) / 2, q[u + 1][1])], 1.3)
                    raked(k, q[u], q[u + 1], y0 + 1, y1 - 1, 40)
    with k.heap("body"):
        k.box(-6, 18, -14, 14, 70, 440, TRIM, ROOF)
    if not k.far:
        with laid(k):
            flank(k, made[0], -16, -1, 80, 580, r, 16, False)
            flank(k, made[2], 16, 1, 80, 478, r, 16, False)
            flank(k, made[1], -4, -1, 592, 726, r, 16, False)
            flank(k, made[1], 5, 1, 490, 726, r, 16, False)
            for y in (-4.75, 5.75):
                k.box(-6.8, -5.9, y - .3, y + .3, 180, 436, ENGINE)
    # The stays, their shoes; decks where they meet the blade.
    for sy in (-1, 1):
        rooted(k, square(-44, sy * 40, 14), 92, 800, PLATES, apart=True)
        with laid(k):
            lattice(k, (-44, sy * 40, 91), (-10, sy * 6, 500), 5, 5, 40, TRIM, .6, False)
            for z in (190, 300, 405) if k.near else ():
                f = (z - 91) / 409
                x, y = lerp(-44, -10, f), sy * lerp(40, 6, f)
                k.box(x - 5, x + 5, y - 5, y + 5, z, z + 3, SHELL, DECK)
    for z, w in ((496, 21), (330, 26)):
        k.box(-27, 24, -w, w, z, z + 5, PLATES, DECK)
        if not k.far:
            with laid(k):
                k.box(-27.5, 24.5, -w - .5, w + .5, z + 2.6, z + 5.06, SHELL, DECK)
                for y in (-w + 1, w - 1):
                    flood(k, -25, y, z + 5, 9)
    k.mast(2, .5, 735, 1.2, 64.5, 6)


def arch(k, p, s):
    """The derrick: three plates as broad as the block at their foot, that rake back tier by tier to a narrow head; on it
    the winch house, the boom of a crane stood nearly upright, its load hung down the face of the plates."""
    r = random.Random(s * 13)
    rooted(k, rect(-43, 43, -40, 40), 68, 450)
    # From y to y, what goes on up of the profile, its matter; in front (-x) a stair of decks, behind a long rake.
    pr = [(-41, 30), (41, 30), (40, 96), (30, 214), (21, 330), (14, 352), (-11, 352), (-15, 300), (-19, 300), (-22, 222), (-28, 222), (-31, 146), (-38, 146), (-41, 74)]
    plates = ((-34, -15, .72, PLATES), (-11.5, 11.5, 1.0, STONE), (15, 34, .54, PLATES))
    if k.far:
        with laid(k):
            for y0, y1, f, m in ((-33, -12, .72, PLATES), (-12, 12, 1.0, STONE), (12, 33, .54, PLATES)):
                tole(k, [(-40, 60), (40, 60), (30, 214 * f), (14, 352 * f), (-11, 352 * f), (-31, 160 * f)], y0, y1, m)
            k.box(-10, 13, -9, 9, 351, 371, PLATES, ROOF)
            k.bar((6, 0, 368), (-15, 0, 440), 5, 5, SHELL)
            k.bar((10, 0, 368), (13, 0, 402), 3, 3, SHELL)
            k.mast(12, 0, 400, 1.2, 49)
            k.bar((-17, 0, 440), (-19.6, 0, 288), 1.6, 1.6, TRIM)
        return
    made = []
    for y0, y1, f, m in plates:
        q = [(x, z if z < 60 else 60 + (z - 60) * f) for x, z in pr]
        made.append(q)
        tole(k, q, y0, y1, m)
        t, a, b = head(q)
        if f < 1:
            brow(k, a, b, y0, y1, t, 5, r, 1, 24, 449)
        with laid(k):
            for u in (7, 9, 11):
                # The decks of the front: a lip, a ship or freight; blades up the riser over each.
                (x1, z), (x0, _) = q[u], q[u + 1]
                k.bar((x0 - .3, (y0 + y1) / 2, z - .7), (x0 + .5, (y0 + y1) / 2, z - .7), y1 - y0 + .8, 1.7, SHELL)
                if k.near:
                    fins(k, q[u + 2], q[u + 1], y0, y1, 4, 1.3, thick=.7)
            if k.near:
                raked(k, q[2], q[3], y0 + 1.5, y1 - 1.5, 30)
                raked(k, q[3], q[4], y0 + 1.5, y1 - 1.5, 30)
                for y in (y0 + .4, y1 - .4):
                    band(k, q[2], q[3], y - .7, y + .7, SHELL, .5, 0)
                    band(k, q[3], q[4], y - .7, y + .7, SHELL, .5, 0)
    with laid(k):
        for (y0, y1, *_), q, low in ((plates[0], made[0], 0), (plates[2], made[2], 0)):
            flank(k, q, y0 if y0 < 0 else y1, -1 if y0 < 0 else 1, 72, head(q)[0] - 4, r, 14)
        flank(k, made[1], -11.5, -1, head(made[0])[0] + 10, 346, r, 12, False)
        flank(k, made[1], 11.5, 1, head(made[2])[0] + 10, 346, r, 12, False)
        # The slots between the plates, lit.
        for y, z in ((-13.25, 262), (13.25, 206)):
            k.bar((-36, y, 72), (-20, y, z), .8, .8, ENGINE)
            k.bar((36, y, 72), (24, y, z), .8, .8, LAMP)
        # Decks thrown out of the front, ships on them.
        for y, z, x in ((0, 188, -27), (-24.5, 122, -34), (24.5, 104, -35)):
            tole(k, [(x - 12, z - 2.4), (x + 6, z - 5), (x + 6, z), (x - 12, z)], y - 9, y + 9, SHELL, SHELL, DECK) if x - 12 > -44.5 else tole(k, [(-44.4, z - 2.4), (x + 6, z - 5), (x + 6, z), (-44.4, z)], y - 9, y + 9, SHELL, SHELL, DECK)
            for e in (-6, 6):
                k.bar((x + 3, y + e, z - 22), (max(x - 9, -43), y + e, z - 3), 1.2, 1.2, TRIM)
            ship(k, max(x - 5, -38), y, z, 1.57, .5)
        for x0, y0 in ((-40, -39.5), (4, -39.5), (-40, 35.6), (4, 35.6)):
            freight(k, (x0, x0 + 34, y0, y0 + 3.4), 68, r, 3, .8)
    # The head: a ring it turns on, the winch house, the boom, its stays, its load.
    with k.heap("add"):
        k.lathe([(12.5, 351), (12.5, 355), (10, 358), (10, 361)], k.by(16, 8, 4), [SHELL, TRIM, PLATES], (1.5, 0), top=TRIM)
        tole(k, [(-9.5, 360), (13, 360), (14.5, 364), (13, 374), (2, 376), (-7, 371)], -9, 9, PLATES, BANDS, ROOF)
        if not k.near:
            k.bar((4, 0, 370), (-15, 0, 440), 4.4, 4.4, SHELL)
            k.bar((10, 0, 370), (13, 0, 402), 3, 3, SHELL)
    with laid(k):
        if not k.near:
            k.bar((-17, 0, 440), (-19.6, 0, 292), 1.2, 1.2, TRIM)
        k.box(-9.2, 13.6, -9.5, 9.5, 361.4, 364.4, SHELL, TRIM)
        if k.near:
            lattice(k, (4, 0, 372), (-15, 0, 440), 5, 4.4, 15, SHELL, .5)
            for y in (-4, 4):
                k.bar((8, y, 374), (13, y * .4, 403), 1.2, 1.2, SHELL)
                k.bar((13, y * .4, 403), (-14.6, y * .4, 439), .5, .5, TRIM)
                k.bar((13, y * .4, 403), (12, y, 375), .6, .6, TRIM)
                k.bar((-17, y * .4, 440), (-19.6, y * .4, 292), .3, .3, TRIM)
            k.box(-17.6, -14, -2, 2, 438.5, 442, TRIM)
            k.box(5, 12, -6, 6, 375.5, 380, MACHINE, ROOF)
            k.box(-16.4, -15, -.8, .8, 442, 443.6, LAMP)
        k.box(-24, -15.6, -4, 4, 283, 292, HULL)
        k.mast(13, 0, 402, .6, 46, 5)


def needle(k, p, s):
    """The flare: one stack as high as a tower, in the sleeve of its lattice; platforms, and fire at the top."""
    rooted(k, facet(square(0, 0, 39), 1.5)[0], 70, 900)
    if k.far:
        k.lathe([(9, 60), (4.4, 420), (3.6, 690), (3.4, 880)], 5, [STONE, PLATES, SHELL], top=LAMP)
        with laid(k):
            for i in range(4):
                c, q = math.cos(PI / 4 + i * PI / 2), math.sin(PI / 4 + i * PI / 2)
                k.bar((24 * c, 24 * q, 69), (9.6 * c, 9.6 * q, 520), 2.6, 2.6, TRIM)
                k.bar((9.6 * c, 9.6 * q, 519), (6 * c, 6 * q, 806), 2.0, 2.0, TRIM)
            k.mast(4.4, 0, 700, .5, 199, 5)
        return
    k.lathe([(9, 60), (6.4, 150), (4.4, 420), (3.6, 640), (3.6, 690), (3.0, 860), (4.0, 868), (4.0, 880), (2.6, 880), (2.4, 876)], k.by(14, 8, 5), [STONE, PLATES, STONE, SHELL, PLATES, TRIM, TRIM, TRIM, TRIM], top=LAMP)
    with laid(k):
        k.lathe([(5.0, 60), (3.4, 220), (2.8, 520), (2.8, 526)], k.by(10, 6, 4), [PLATES, STONE, TRIM], (9.5, 5), top=LAMP)
        k.lathe([(4.4, 60), (3.0, 180), (2.4, 372), (2.4, 378)], k.by(10, 6, 4), [STONE, PLATES, TRIM], (-5, 10.4), top=LAMP)
        for i in range(4):
            c, q = math.cos(PI / 4 + i * PI / 2), math.sin(PI / 4 + i * PI / 2)
            lattice(k, (24 * c, 24 * q, 69), (9.6 * c, 9.6 * q, 520), 3.2, 3.2, 44, TRIM, .42, False)
            lattice(k, (9.6 * c, 9.6 * q, 520), (5.6 * c, 5.6 * q, 806), 1.8, 1.8, 34, TRIM, .26, False)
        for j, z in enumerate((128, 210, 286, 360, 436, 520, 604, 690, 770)):
            R = lerp(23, 9.6, (z - 69) / 451) if z < 520 else lerp(9.6, 5.8, (z - 520) / 286)
            o = square(0, 0, R * 1.5)
            k.prism(o, z, z + 1.6, SHELL if j % 3 == 1 else TRIM, DECK, TRIM)
            if k.near:
                for a, b in zip(o, o[1:] + o[:1]):
                    k.bar((*a, z), (b[0] * .93, b[1] * .93, z + 62), .7, .7, TRIM)
                    k.bar((*b, z), (a[0] * .93, a[1] * .93, z + 62), .7, .7, TRIM)
                k.box(R * .3, R * .74, -R * .5, R * .3, z + 1.5, z + 7.5, BANDS if j % 2 else MACHINE, ROOF)
                k.box(-R * .74, -R * .66, -R * .74, -R * .66, z + 1.5, z + 3.4, ENGINE)
    with laid(k):
        k.mast(4.4, 0, 800, .5, 99, 5)


def lantern_tower(k, p, s):
    """The furnace: four stacks of unlike height in one cage, decks round them, halls open on the fire."""
    rooted(k, facet(rect(-54, 54, -50, 50), 9)[0] if not k.far else rect(-54, 54, -50, 50), 78, 550)
    foot = rect(-46, 46, -42, 42)
    k.loft([(foot, 76), (foot, 108), (rect(-34, 34, -30, 30), 156), (rect(-34, 34, -30, 30), 172)], [PLATES, STONE, PIERS], DECK, TRIM)
    with laid(k):
        for i in range(4 if not k.far else 0):
            a, b = foot[i], foot[(i + 1) % 4]
            l = math.dist(a, b)
            with k.wall(a, b):
                for j in range(3):
                    mouth(k, l * (j + .5) / 3, l / 3 - 9, 80, 18, 4.0)
                for j in range(k.by(4, 0, 0)):
                    x = min(max(l * j / 3, 1), l - 1)
                    with k.upright():
                        k.loft([(rect(x - 1, x + 1, -6, .06), 77.9), (rect(x - 1, x + 1, -2, .06), 108), (rect(x - 1, x + 1, 9.5, 12.5), 158)], TRIM, TRIM, TRIM)
        for x, y, q, h in ((-14, -11, 11, 540), (15, -13, 8.5, 430), (13, 13, 12, 486), (-16, 14, 7.5, 366)):
            stack(k, x, y, 172, q, h - 172, 4)
        top, n = 440.0, k.by(6, 3, 0)
        for i in range(n):
            z = 196 + i * (top - 206) / n
            a = 39 - (z - 170) * .035
            o = rect(-a, a, -a * .88, a * .88)
            for u, v in zip(o, o[1:] + o[:1]):
                k.bar((*u, z), (*v, z), 1.8, 1.8, SHELL if i in (2, 5) else TRIM)
                if k.near:
                    k.bar((*u, z), (v[0] * .96, v[1] * .96, z + 38), .9, .9, TRIM)
            if i % 2 == 0 and k.near:
                k.box(-a, -a * .1, -a * .86, a * .86, z, z + 1.4, TRIM, DECK)
                k.box(-a + 2, -a + 12, -a * .5, a * .4, z + 1.3, z + 11, BANDS, ROOF)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            lattice(k, (sx * 40, sy * 35, 150), (sx * 30, sy * 26, top), 4.6, 4.6, 28, TRIM, .55)
            if k.near:
                k.bar((sx * 45, sy * 41, 107), (sx * 40, sy * 35, 150), 3, 3, TRIM)
                k.box(sx * 30 - .8, sx * 30 + .8, sy * 26 - .8, sy * 26 + .8, top, top + 2, LAMP)
        for i in range(k.by(5, 0, 0)):
            c, q = math.cos(i * TAU / 5 + .3), math.sin(i * TAU / 5 + .3)
            mains(k, [(c * 33, q * 30, 166), (c * 49, q * 45, 146), (c * 52, q * 47, 76)], 2.4, SHELL if i == 2 else STONE)


def strata(k, p, s):
    """Landing decks, thrown out one over another from a core of two plates that rake back, wide at their foot; each deck
    is smaller than that under it and nearer to the core; ships on them."""
    r = random.Random(s * 3)
    o = rect(-92, 92, -72, 72)
    rooted(k, o if k.far else facet(o, 22)[0], 60, 320)
    pr = [(-72, 30), (74, 30), (70, 84), (50, 140), (44, 140), (28, 214), (23, 214), (15, 296), (-10, 296), (-20, 250), (-26, 250), (-42, 172), (-48, 172), (-68, 84)]
    for y0, y1, f, m in ((-26, -4, .90, PLATES), (4, 25, 1.0, STONE)):
        q = [(x, z if z < 60 else 60 + (z - 60) * f) for x, z in pr]
        if k.far:
            with laid(k):
                tole(k, [(-70, 58), (72, 58), (70, 84), (15, 60 + 236 * f), (-10, 60 + 236 * f), (-68, 84)], y0, y1, m)
            continue
        tole(k, q, y0, y1, m)
        t, a, b = head(q)
        brow(k, a, b, y0, y1, t, 4, r, 2, 20, 319.8)
        with laid(k):
            for u, v in ((3, 4), (5, 6), (9, 10), (11, 12)):
                x0, x1 = sorted((q[u][0], q[v][0]))
                k.box(x0 - .4, x1 + .4, y0 - .4, y1 + .4, q[u][1] - 1.7, q[u][1] + .12, SHELL, DECK)
            if k.near:
                for u, v in ((2, 3), (4, 5), (6, 7)):
                    raked(k, q[u], q[v], y0 + 2, y1 - 2, 26)
                for u, v in ((13, 12), (11, 10), (9, 8)):
                    fins(k, q[u], q[v], y0, y1, 5, 1.6, thick=.8)
            flank(k, q, y0 if y0 < 0 else y1, -1 if y0 < 0 else 1, 62, t - 4, r, 15)
    if not k.far:
        # What ties the plates: a wall of lifts in the slot, lit.
        with k.heap("body"):
            k.box(-34, 34, -5, 5, 50, 180, TRIM, ROOF)
        with laid(k):
            k.box(-64, -62.8, -.8, .8, 62, 92, ENGINE)
            k.box(-15, -13.8, -.8, .8, 182, 246, ENGINE)
            k.box(17, 18.2, -.8, .8, 182, 246, LAMP)
    # Height, middle, half width, which way the ship lies.
    decks = ((90, -50, -56, 36, .15), (112, 54, 52, 34, 1.7), (144, -34, 50, 31, 2.3), (176, 36, -42, 28, .9), (208, -22, -36, 23, 2.6), (238, 16, 32, 18, .4))
    for i, (z, cx, cy, q, a) in enumerate(decks):
        # A deck: an octagon of plates, an arm back to the core, raked struts under it.
        l = math.hypot(cx, cy)
        ux, uy = cx / l, cy / l
        if k.far:
            with laid(k):
                k.prism(square(cx, cy, q * 1.8), z - 6, z + 1, SHELL, DECK, TRIM)
            continue
        o = [(cx + x, cy + y) for x, y in facet(square(0, 0, q * 2), q * .5)[0]]
        k.loft([([(cx + (x - cx) * .62, cy + (y - cy) * .62) for x, y in o], z - 9), (grown(o, -1.0), z - 3), (o, z - 2.4), (o, z + 1)], [PLATES, SHELL, SHELL], DECK, TRIM)
        with k.at(turn=math.atan2(cy, cx)):
            k.box(0, l - q * .4, -7, 7, z - 4, z + .6, PLATES, DECK)
            with laid(k):
                for y in (-7, 7):
                    k.bar((l - q * .85, y, z - 32), (l + q * .25, y * 1.6, z - 5), 2.2, 2.2, TRIM)
        with laid(k):
            berth(k, (cx - q * .52, cx + q * .52, cy - q * .52, cy + q * .52), z + 1, i != 2, a)
            if i == 2:
                freight(k, (cx - 13, cx + 13, cy - 12, cy + 12), z + 1, r, 3)
            if k.near:
                for x, y in o[::3]:
                    x, y = x * .97 + cx * .03, y * .97 + cy * .03
                    stand(k, x - .6, x + .6, y - .6, y + .6, z + 1, z + 2.6, TRIM)
                    stand(k, x - .4, x + .4, y - .4, y + .4, z + 2.6, z + 3.1, ENGINE)
                x, y = cx - ux * q * .82, cy - uy * q * .82
                stand(k, x - 5, x + 5, y - 4, y + 4, z + 1, z + 7, BANDS, ROOF)
                flood(k, cx + uy * q * .8, cy - ux * q * .8, z + 1, 9)
    with laid(k):
        if not k.far:
            for x0, y0 in ((8, -68), (50, -58), (-84, 30), (-40, 60)):
                freight(k, (x0, x0 + 26, y0, y0 + 9), 60, r, 3)
            lattice(k, (6, 29, 59), (4, 27.4, 262), 5, 5, 26, TRIM, .5)


def cascade(k, p, s):
    """The bastion: raked plates one behind another up to a crest, a great stair of decks down their front, the
    offices and dwellings of the yard."""
    r = random.Random(s * 17 + 3)
    rooted(k, rect(-107, 107, -105, 105), 50, 300, PLATES)
    cuts = ((-104, -66, 206), (-62, -22, 262), (-17, 20, 284), (25, 62, 236), (66, 104, 178))
    for i, (y0, y1, t) in enumerate(cuts):
        # Seen from the side: a stair in front, a sheer raked back.
        n, w = k.by(5, 5, 2), y1 - y0
        x0, back, top = -103 + (i % 2) * 6, 78 + (i % 3) * 6, t - 14
        front = [(x0, 40), (x0 - 1.5, 58)]
        for j in range(n):
            x, z = lerp(x0, back - 46, j / n), lerp(62, top - 10, ((j + 1) / n) ** 1.15)
            front += [(x - 2.5, z - 4), (x + 1, z)] + ([(lerp(x0, back - 46, (j + 1) / n) - 3, z)] if j < n - 1 else [])
        prof = [(100, 40), (back + 8, t * .5), (back, top), (back - 8, t - 4), (back - 34, t - 4), (back - 42, top)]
        tole(k, prof + front[::-1], y0, y1, STONE if i % 2 else PLATES)
        if k.far:
            continue
        k.box(back - 33, back - 9, y0 - 1.4, y1 + 1.4, t - 5, t + 2, BANDS, ROOF)
        k.box(back - 35, back - 7, y0 - 2, y1 + 2, t + 1.8, t + 3.4, PLATES, ROOF)
        k.box(back - 28, back - 14, y0 + 6, y1 - 8, t + 3.2, t + 8, MACHINE, ROOF)
        with laid(k):
            for j in range(n):
                prev, a, b = front[1 + 3 * j], front[2 + 3 * j], front[3 + 3 * j]
                band(k, a, b, y0, y1, SHELL, .4)
                # The riser: slits between ribs; on the tread freight, sheds, a berth.
                zl, zh, m = prev[1] + 1.2, a[1] - 1.5, k.by(5, 2, 0)
                for q in range(m if zh - zl > 6 else 0):
                    c, d = lerp(y0 + 2, y1 - 2, q / m), lerp(y0 + 2, y1 - 2, (q + .86) / m)
                    xl, xh = lerp(prev[0], a[0], .1), lerp(prev[0], a[0], .9)
                    tole(k, [(xl - 1.6, zl), (xl + .2, zl), (xh + .2, zh), (xh - 1.6, zh)], c, d, PLATES, BANDS if (q + i + j) % 4 else PIERS, ROOF)
                if j == n - 1:
                    continue
                end = front[4 + 3 * j][0]
                if (i + j) % 3 == 0 and end - b[0] > 16:
                    berth(k, (b[0] + 2, end - 3, y0 + 5, y0 + 5 + min(w - 8, 24)), b[1], True)
                elif (i + j) % 3 == 1:
                    freight(k, (b[0] + 2, end - 3, y0 + 3, y1 - 3), b[1], r, 2, .6)
                else:
                    for q in range(k.by(3, 1, 0)):
                        y = lerp(y0 + 4, y1 - 12, q / 2)
                        stand(k, b[0] + 5, end - 4, y, y + 8, b[1], b[1] + r.uniform(4, 9), r.choice((BANDS, MACHINE, STONE)), ROOF)
            # The back: mains, decks.
            for q in range(k.by(4, 1, 0)):
                y = lerp(y0 + 4, y1 - 4, q / 3)
                mains(k, [(100.4, y, 48), (back + 9.4, y, t * .5), (back + 1.4, y, top - 4)], 1.5)
            raked(k, (99, 46), (back + 8, t * .5), y0 + 1.5, y1 - 1.5, k.by(24, 60, 99))
            raked(k, (back + 8, t * .5), (back, top), y0 + 1.5, y1 - 1.5, k.by(28, 70, 99))
    with laid(k):
        if not k.far:
            flank(k, [(-96, 50), (96, 50), (84, 100), (76, 150), (30, 160), (-60, 90)], -104, -1, 54, 150, r, 22)
            flank(k, [(-90, 50), (96, 50), (84, 90), (70, 130), (10, 130), (-60, 80)], 104, 1, 54, 130, r, 22)
            for a, b in zip(cuts, cuts[1:]):
                m, z = (a[1] + b[0]) / 2, min(a[2], b[2])
                k.box(-96, 88, m - 1.4, m + 1.4, 49.94, 52, LAMP)
                for x, q in ((-60, 86), (-10, 128), (40, z - 30)):
                    k.box(x, x + 5, a[1] - 1, b[0] + 1, q, q + 5, PLATES, DECK)
        for x, y, q, t in ((62, 80, 3.4, 40), (64, 94, 2.8, 30)):
            stack(k, x, y, 181, q, t, 2)
        crane(k, 58, -85, 214, 40, 62, 2.5, r, SHELL)


# ---- Landmarks ----

def shell(k, p, s):
    """The great hangar: long leaning frames of one profile, each lower than the last, plates between them; its
    mouths open on one side, ships before them."""
    r = random.Random(s)
    n = k.by(11, 6, 3)
    o = facet(rect(-206, 206, -150, 150), 40)[0]
    with k.heap("body"):
        k.loft([(o, -26), (o, 0), (o, 12), (grown(o, -4), 15)], [UNDER, PLATES, SHELL], DECK, TRIM)
    for i in range(n):
        x0, x1 = lerp(-176, 176, i / n), lerp(-176, 176, (i + 1) / n) - (5.0 if not k.far else 0)
        f = math.sin(PI * (i + .8) / (n + .6)) ** .6
        t, w = 15 + 54 * f, 132 * lerp(.72, 1, f)
        # Seen along x: a steep wall to the south, a long rake to the north.
        q = [(-w, 14), (w, 14), (w * .98, 24), (w * .30, t), (-w * .34, t), (-w * .86, t * .74), (-w * 1.03, 30)]
        v = [(x, y, z) for x in (x0, x1) for y, z in q]
        walls = (TRIM, PLATES, STONE if i % 2 else ROOF, ROOF, ROOF, PLATES, PIERS)
        k.put(v, [(tuple(reversed(range(7))), BANDS, 0, None), (tuple(range(7, 14)), BANDS, 0, None)] + [((j, (j + 1) % 7, 7 + (j + 1) % 7, 7 + j), walls[j], 0, None) for j in range(7)])
        if k.far:
            continue
        with laid(k):
            # The frame at its edge, ochre, standing over the plates.
            for a, b in zip(q[1:], q[2:]):
                l = math.dist(a, b)
                ny, nz = (b[1] - a[1]) / l, -(b[0] - a[0]) / l
                k.bar((x0 + 1.4, a[0] + ny, a[1] + nz), (x0 + 1.4, b[0] + ny, b[1] + nz), 3.2, 4.0, SHELL if i % 2 == 0 else TRIM)
            if k.near:
                for a, b, e in ((q[2], q[3], 5), (q[4], q[5], 2)):
                    for j in range(e):
                        y, z = lerp(a[0], b[0], (j + .5) / e), lerp(a[1], b[1], (j + .5) / e)
                        k.box(x0 + 8, x1 - 6, y - 5, y + 5, z - 1.4, z + 1.9, (MACHINE, BANDS, MACHINE)[j % 3], ROOF)
                with k.wall((x0, -w * 1.02), (x1, -w * 1.02)):
                    a, b = 5.5, x1 - x0 - 2
                    k.box(a, b, 16, 30, -9, 1.0, LAMP)
                    for c in (.2, .4, .6, .8):
                        k.box(lerp(a, b, c) - .5, lerp(a, b, c) + .5, 15, 31, -9, 1.8, TRIM)
                    k.box(a - 1, b + 1, 29, 33.5, -9, 6, SHELL)
    if k.far:
        return stack(k, 194, 40, 15, 5, 44)
    with laid(k):
        for x, a in ((-150, 1.4), (-104, 1.57), (-40, 1.57), (18, 1.8), (76, 1.57), (142, 1.4)):
            ship(k, x, -140 + (abs(x) > 140) * 12, 15, a, .6)
        for i in range(k.by(9, 3, 0)):
            flood(k, lerp(-160, 160, i / k.by(8, 2, 1)), -145 + (i in (0, 8)) * 8, 15, 14)
        freight(k, (-100, 100, 135, 145), 15, r, 3)
        for x, y, q, t in ((192, 40, 5, 44), (190, 58, 4, 34)):
            stack(k, x, y, 15, q, t, 2)


def assembly(k, p, s):
    """The great dock: a ring of raked plates, broken on one side, round a pit in which hulls are built; cranes stand on
    its rim, one gantry spans it from side to side."""
    r = random.Random(s * 7)
    n = k.by(30, 18, 8)
    with k.heap("body"):
        k.lathe([(438, -91), (438, 0), (438, 24)], k.by(36, 18, 8), [UNDER, PLATES], top=DECK, flags=(0,))
    for i in range(n - k.by(2, 1, 0)):
        a = TAU * (i + k.by(1.5, 1, .5)) / n - PI / 2
        h = 150 + 74 * math.sin(a + .6) + (22 if i % 3 == 0 else 0)
        # A sector: seen along the ring, the hull leans out over the city and steps down to the dock.
        prof = [(270, 23), (438, 23), (430, 60), (447, h - 26), (443, h - 8), (432, h), (398, h), (388, h - 12), (372, h * .62), (344, h * .60), (330, h * .34), (300, h * .32), (288, 40)]
        if k.far:
            prof = [prof[j] for j in (0, 1, 3, 5, 6, 8, 10)]
        d, m = TAU / n * .5 * (.88 if i % 3 else .95), len(prof)
        side = STONE if i % 3 == 0 else PLATES
        v = [(x * math.cos(a + e * d), x * math.sin(a + e * d), z) for e in (-1, 1) for x, z in prof]
        f = [(tuple(range(m)), PLATES, 0, None), (tuple(reversed(range(m, 2 * m))), PLATES, 0, None)]
        for j in range(m):
            t = ((j + 1) % m, j, m + j, m + (j + 1) % m)
            f.append((t, k.matter(t, v, BANDS if j in (2, 7, 9) and not k.far else side, DECK, TRIM), 0, None))
        k.put(v, f)
        if k.far:
            continue
        w = 430 * d * 2
        with laid(k), k.at(turn=a):
            # Ochre on the brow, fins on the overhang; on the terraces freight, sheds, light under each lip.
            c = math.cos(d)
            k.bar((446.4 * c, 0, h - 26), (442.6 * c, 0, h - 8), w * .97, 1.4, SHELL)
            k.bar((442.4 * c, 0, h - 8), (432 * c, 0, h + .3), w * .95, 1.2, SHELL)
            for j in range(k.by(3, 1, 0)):
                y = (j - 1) * w * .3 if k.near else 0
                k.bar((432 * c, y, 62), (446.4 * c, y, h - 30), 2.4, 4.0, TRIM)
            if k.near:
                y = r.uniform(-.2, .2) * w
                stand(k, 400, 428, y - 12, y + 12, h, h + 9, BANDS if i % 2 else MACHINE, ROOF)
                stand(k, 349, 366, -w * .28, w * .22, h * .60, h * .60 + r.choice((5, 8)), HULL if i % 2 else MACHINE, ROOF)
                stand(k, 304, 324, -w * .2, w * .26, h * .32, h * .32 + 5, HULL if i % 3 else BANDS, ROOF)
                k.box(344 * c, 346 * c, -w * .3, w * .3, h * .6 - 3, h * .6 - 2, LAMP)
                k.box(300 * c, 302 * c, -w * .26, w * .26, h * .32 - 3, h * .32 - 2, LAMP)
            if i % 7 == 2 and k.near and h < 215:
                crane(k, 412, 8, h, min(26, 258 - h - 14), 90, PI + r.uniform(-.5, .5), r, SHELL)
    # In the pit: three hulls on their stocks; the gantry over them.
    if k.far:
        return k.box(-130, 150, -20, 50, 23, 74, STONE)
    with laid(k):
        for x, y, a, q in ((-60, -110, .25, 5.4), (30, 20, .25, 7.6), (-20, 140, .25, 4.6)):
            ship(k, x, y, 24, a, q)
            with k.at(x, y, 24, a):
                for j in range(k.by(7, 0, 0)):
                    u = lerp(-13, 12, j / 6) * q
                    for g in (-1, 1):
                        k.bar((u, g * 13 * q, 0), (u, g * 8 * q, 5 * q), 2.2, 2.2, TRIM)
        for y in (-262, 262):
            for d in (-26, 26):
                k.bar((-70 + d * 1.6, y, 23), (-70 + d * .6, y, 168), 9, 9, SHELL)
        for d in (-16, 16):
            lattice(k, (-70 + d, -275, 172), (-70 + d, 275, 172), 9, 13, 26, SHELL, 1.4)
        k.box(-98, -42, -34, 4, 180, 194, MACHINE, ROOF)
        for y in (-22, -8):
            k.bar((-70, y, 180), (-70, y, 96), 1.2, 1.2, TRIM)
        k.box(-102, -38, -24, -6, 86, 98, HULL)
        for i in range(k.by(10, 4, 0)):
            x, y = 255 * math.cos(TAU * i / 10), 255 * math.sin(TAU * i / 10)
            k.box(x - 1.6, x + 1.6, y - 1.6, y + 1.6, 23.9, 70, TRIM)
            k.box(x - 7, x + 7, y - 2, y + 2, 70, 75, ENGINE)


def nave(k, p, s):
    """The slipway: a hull as long as a quarter, still between its frames, prow in the air over the city; gantries
    over it, higher and higher; at its foot the tower of those who build it."""
    r = random.Random(s * 5)
    with k.heap("body"):
        o = facet(rect(-342, 342, -150, 150), 30)[0]
        k.loft([(o, -147), (o, 0), (o, 46)], [UNDER, PLATES], DECK, TRIM)
        k.box(-300, 300, -112, 112, 45, 70, PIERS, DECK)
    if k.far:
        # (The same in few solids: a hull, three pairs of frames, the tower.)
        with laid(k):
            tole(k, [(-250, 92), (150, 128), (346, 246), (240, 236), (-190, 176), (-268, 130)], -48, 48, STONE, STONE, STONE, PLATES)
            for x, z in ((-235, 214), (13, 262), (262, 330)):
                for g in (-92, 92):
                    k.box(x - 7, x + 7, g - 7, g + 7, 60, z, STONE, ROOF)
                k.box(x - 5, x + 5, -118, 118, z - 2, z + 11, SHELL)
            k.box(254, 270, -14, 14, 341, 350, MACHINE)
            for y0, y1, z, m in ((104, 122, 338, PLATES), (125, 143, 390, STONE)):
                tole(k, [(-324, 40), (-262, 40), (-282, z), (-322, z), (-336, z * .92)], y0, y1, m)
        return
    # The hull, nose up: a keel plate, a broader one round it.
    hull = [(-250, 92), (150, 128), (300, 196), (346, 246), (330, 262), (240, 236), (150, 232), (120, 214), (-190, 176), (-262, 150), (-272, 112)]
    tole(k, hull, -34, 34, STONE, STONE, STONE, PLATES)
    tole(k, [(x * .9 - 6, z - 3 if z < 170 or x > 280 else z - 9) for x, z in hull], -58, 58, STONE, PLATES, STONE, PLATES)
    k.box(-200, -120, -20, 20, 69, 110, TRIM, TRIM)
    k.box(60, 130, -20, 20, 69, 130, TRIM, TRIM)
    if not k.far:
        tole(k, [(40, 190), (118, 212), (106, 262), (92, 270), (58, 266)], -20, 20, PLATES, BANDS, ROOF)
        k.box(-280, -262, -26, 26, 116, 148, TRIM, TRIM)
        with laid(k):
            for y in (-13, 13):
                k.box(-281, -279, y - 9, y + 9, 122, 142, LAMP)
    # The frames: raking legs, a girder on them; each pair taller than the one behind.
    n = k.by(9, 5, 3)
    for i in range(n):
        f = i / (n - 1)
        x, t = lerp(-235, 262, f), lerp(214, 330, f ** 1.3)
        solid = i % 2 == 0 or not k.near
        for g in (-92, 92):
            if solid:
                tole(k, [(x - 9, 60), (x + 9, 60), (x + 6, t), (x - 6, t)], g - 7, g + 7, STONE if i % 4 else PLATES, SHELL, ROOF)
        with laid(k):
            lattice(k, (x, -118, t + 5), (x, 118, t + 5), 9, 12, 14, SHELL, 1.1)
            y = r.uniform(-40, 40)
            k.box(x - 8, x + 8, y - 12, y + 12, t + k.by(11, 8, 8), t + 20, MACHINE, ROOF)
            if not k.near:
                continue
            for g in (-1, 1):
                if not solid:
                    lattice(k, (x, g * 92, 69.9), (x, g * 92, t), 11, 11, int(t / 13), TRIM, 1.0, False)
                k.bar((x, g * 92, lerp(92, 190, f)), (x, g * 56, lerp(108, 196, f)), 4, 4, TRIM)
                k.box(x - 9.6, x + 9.6, g * 92 - 10, g * 92 + 10, t * .55, t * .55 + 5, SHELL, DECK)
                k.box(x - 5, x + 5, g * 27 - 3, g * 27 + 3, t - 2, t - .4, ENGINE)
            if i % 3 == 1:
                for d in (-6, 6):
                    k.bar((x + d, y, t), (x + d, y, t - 32), .9, .9, TRIM)
                k.box(x - 16, x + 16, y - 7, y + 7, t - 44, t - 32, HULL)
    if not k.far:
        with laid(k):
            for g in (-104, 104):
                lattice(k, (-240, g, 212), (266, g, 330), 7, 8, 40, TRIM, .9)
            # The yard at its foot.
            for y, e, z0, z1, half in ((112, 1, 46, 70, 300), (112, -1, 46, 70, 300), (150, 1, 0, 46, 310), (150, -1, 0, 46, 310)):
                flank(k, [(-half, z0), (half, z0), (half, z1), (-half, z1)], y * e, e, z0 + 1.5, z1 - 1, r, 30)
            for x in (-280, -150, 30, 190):
                freight(k, (x, x + 80, -146, -122), 46, r, 3)
                freight(k, (max(x + 20, -230), x + 90, 122, 146), 46, r, 3)
            for x in (-60, 122):
                berth(k, (x, x + 34, -148, -116), 46, True)
    # The tower: two plates, the highest thing here.
    for y0, y1, f, m in ((104, 122, .88, PLATES), (125, 143, 1.0, STONE)):
        q = [(-324, 40), (-262, 40), (-270, 200), (-282, 372), (-296, 384), (-322, 384), (-336, 366), (-326, 200)]
        q = [(x, z * f if z > 40 else z) for x, z in ([q[i] for i in (0, 1, 3, 4, 5, 7)] if k.far else q)]
        tole(k, q, y0, y1, m)
        t, _, _ = head(q)
        brow(k, -322, -296, y0, y1, t, 6, r, 2, 26, 419)
        if not k.far:
            with laid(k):
                band(k, q[5], q[6], y0, y1, SHELL, .8)
                band(k, q[6], q[7], y0, y1, SHELL, .8)
                flank(k, q, y0 if m == PLATES else y1, -1 if m == PLATES else 1, 74, t - 8, r, 20, False, 1.3)


# ---- What flies, and small things ----

def pair(a, b):
    return (min(a, b), max(a, b))


def speeder(k, p, s):
    """A carrier of a few people: a wedge between two pods."""
    k.scale = .05
    if k.far:
        return tole(k, [(-3.2, .35), (3.3, .45), (.8, 1.7), (-3.0, 1.5)], -1.3, 1.3, HULL, HULL, HULL, HULL)
    tole(k, [(-2.6, .55), (2.3, .42), (3.45, .72), (3.3, .92), (1.5, 1.35), (-2.7, 1.35)], -.75, .75, HULL, HULL, HULL, HULL)
    tole(k, [(-1.7, 1.3), (1.4, 1.3), (.5, 1.92), (-1.3, 1.92)], -.62, .62, BANDS, BANDS, HULL)
    for g in (-1, 1):
        tole(k, [(-3.2, .3), (.7, .3), (1.5, .62), (.9, .98), (-3.2, .98)], *pair(g * .7, g * 1.45), HULL, HULL, HULL, HULL)
        k.box(-3.42, -3.1, *pair(g * .85, g * 1.3), .4, .88, ENGINE)
        if k.near:
            k.box(1.2, 1.55, *pair(g * .9, g * 1.25), .5, .74, LAMP)
            k.box(-2.4, -.4, *pair(g * .85, g * 1.3), .95, 1.1, TRIM)
            tole(k, [(-3.3, .9), (-2.3, .9), (-2.9, 1.75), (-3.4, 1.75)], *pair(g * 1.1, g * 1.22), HULL, HULL, HULL)
    if k.near:
        k.box(3.1, 3.46, -.5, .5, .72, .86, LAMP)
        k.box(-2.8, -2.5, -.5, .5, 1.0, 1.2, LAMP)
        k.box(-1.9, 1.2, -.3, .3, .2, .5, TRIM)
        # Seams and handles, ribs over the pods, a hatch, a ram.
        for g in (-1, 1):
            for x in (-1.5, -.2):
                k.box(x, x + .05, *pair(g * .60, g * .665), 1.32, 1.86, TRIM)
            for i in range(3):
                k.box(-2.2 + .55 * i, -2.0 + .55 * i, *pair(g * .80, g * 1.35), 1.05, 1.16, MACHINE)
            k.box(-2.8, .4, *pair(g * 1.40, g * 1.49), .56, .66, TRIM)
            k.box(-1.6, -.9, *pair(g * .9, g * 1.25), .24, .36, ENGINE)
            k.bar((1.5, g * .55, 1.36), (2.9, g * .40, 1.05), .05, .06, TRIM)
        k.box(-1.0, -.3, -.35, .35, 1.88, 1.96, TRIM)
        k.box(3.3, 3.48, -.62, .62, .56, .64, TRIM)


def barge(k, p, s):
    """A freighter: a spine, four pods, its load under the open."""
    k.scale = .4
    if k.far:
        return tole(k, [(-21, 2.4), (18, 2.4), (21, 5.4), (-21, 8.6)], -5, 5, HULL, HULL, HULL, HULL)
    tole(k, [(-21, 3.4), (15, 3.0), (21.6, 4.6), (22, 5.4), (17, 7.0), (12, 7.0), (10, 5.6), (-20, 5.6), (-22, 4.8)], -2.6, 2.6, HULL, HULL, HULL, HULL)
    for i in range(k.by(4, 2, 1)):
        x = -18 + i * k.by(6.8, 13.6, 0)
        for g in (-1, 1) if k.near else (0,):
            y, w = g * 2.45, k.by(2.2, 4.6, 0)
            k.box(x, x + k.by(6.2, 12.6, 0), y - w, y + w, 5.4, 8.2 + (i % 2) * .7, HULL)
    for sx in (-15, 7):
        for g in (-1, 1):
            k.box(sx - 4.4, sx + 4.4, *pair(g * 2.4, g * 6.2), 1.5, 4.6, HULL)
            k.box(sx - 4.9, sx - 4.3, *pair(g * 3.2, g * 5.4), 1.9, 4.2, ENGINE)
    tole(k, [(12.4, 6.9), (18.2, 6.6), (16.6, 9.0), (12.8, 9.0)], -2.2, 2.2, BANDS, BANDS, HULL)
    if k.near:
        k.box(21.4, 22.2, -1.6, 1.6, 4.7, 5.2, LAMP)
        for x in (-19, -5, 9.4):
            k.box(x - .3, x + .3, -5.2, 5.2, 5.0, 5.7, TRIM)
        k.mast(13.4, 0, 8.9, .12, 1.0, 4)


def mast(k, p, s):
    """A flood light of the quays: a post, a rack of hard lamps."""
    k.scale = .03
    if k.far:
        return k.box(-.16, .16, -.16, .16, -.4, 14, TRIM)
    if k.near:
        # On a flange with its bolts and stiffeners; joints, a switch box and its pipe, steps, each lamp in its hood.
        with k.heap("body"):
            k.lathe([(.27, -.4), (.25, 2.4), (.19, 7.6), (.12, 12.6)], 16, TRIM, top=TRIM)
        with laid(k), small(k):
            soft_box(k, -.46, .46, -.46, .46, -.02, .10, SHELL, r=.03, n=2)
            k.lathe([(.39, .09), (.39, .14)], 20, TRIM)
            less(k, -2)
            for i in range(8):
                a = TAU * i / 8
                bolt(k, .335 * math.cos(a), .335 * math.sin(a), .14, .026, .03)
            for i in range(4):
                with k.at(turn=i * PI / 2 + PI / 8):
                    k.put([(q, e, z) for e in (-.01, .01) for q, z in ((.2, .13), (.37, .13), (.2, .62))], [((0, 1, 2), SHELL, 0, None), ((5, 4, 3), SHELL, 0, None), ((0, 3, 4, 1), SHELL, 0, None), ((1, 4, 5, 2), SHELL, 0, None), ((2, 5, 3, 0), SHELL, 0, None)])
                    less(k, 2, 4)
            for r_, z in ((.262, 1.0), (.235, 5.0), (.205, 8.0)):
                k.lathe([(r_, z), (r_, z + .12)], 16, SHELL)
            soft_box(k, -.19, .19, -.44, -.17, 2.2, 3.1, SHELL, r=.025, n=2, under=True)
            soft_box(k, -.15, .15, -.455, -.42, 2.25, 3.05, SHELL, r=.012, under=True)
            rod(k, bent([(.10, -.32, 3.08), (.10, -.32, 3.4), (.10, -.21, 3.55), (.10, -.10, 12.4)], .08, 2), .018, 6)
            for i in range(9):
                k.box(-.36, .36, -.012, .012, 3.6 + .9 * i, 3.626 + .9 * i, TRIM)
            for z in (12.52, 13.20, 13.88):
                k.box(-.59, .59, -.06, .06, z, z + .07, TRIM)
            for i in range(2):
                for j in range(2):
                    x, z = -.52 + .55 * i, 12.62 + .68 * j
                    soft_box(k, x - .025, x + .515, -.20, .13, z - .02, z + .58, MACHINE, r=.035, under=True)
                    k.box(x, x + .49, -.24, -.18, z, z + .56, ENGINE)
                    less(k, 4)
                    k.box(x - .03, x + .52, -.38, -.19, z + .565, z + .585, TRIM)
        return
    with k.heap("body"):
        k.loft([(square(0, 0, .78), -.4), (square(0, 0, .78), .5), (square(0, 0, .34), .8), (square(0, 0, .2), 12.6)], [SHELL, SHELL, TRIM], TRIM, TRIM)
    k.box(-.58, .58, -.13, .13, 12.5, 13.98, TRIM)
    for i in range(2):
        k.box(-.52 + .55 * i, -.03 + .55 * i, -.24, -.1, 12.62, 13.82, ENGINE)


def bridge(k, p, s):
    """A lattice over the canyon, its deck, a walk under a lid on one side."""
    k.scale = .4
    if k.far:
        return k.box(-20, 20, -3, 3, 1.5, 6.6, PLATES, DECK)
    tole(k, [(-20, .6), (-14, 2.2), (14, 2.2), (20, .6), (20, 3.4), (-20, 3.4)], -3.6, 3.6, PLATES, SHELL, DECK)
    k.box(-20, 20, .6, 3.4, 3.3, 7.2, BANDS, ROOF)
    k.box(-20, 20, .2, 3.8, 7.0, 7.7, PLATES, ROOF)
    if k.near:
        with laid(k):
            for y in (-3.45, 3.9):
                k.beam([(lerp(-19.6, 19.6, i / 8), y, 3.4 if i % 2 else 8.4) for i in range(9)], .4, .45, TRIM, (0, 1, 0))
                k.box(-19.9, 19.9, y - .25, y + .25, 8.2, 8.8, TRIM)
            k.box(-19.5, 19.5, -3.72, -3.55, 2.5, 2.8, LAMP)
            for x in (-12, 0, 12):
                k.box(x - .7, x + .7, -.2, .3, 6.7, 7.05, ENGINE)


def rail(k, p, s):
    """The rail of the quays: an ochre kerb, posts, two bars."""
    k.scale = .03
    if k.far:
        return k.box(-4, 4, -.06, .06, -.1, 1.25, TRIM)
    with k.heap("body"):
        k.box(-4, 4, -.2, .2, -.1, .22, SHELL)
    k.box(-4, 4, -.07, .07, 1.16, 1.3, TRIM)
    k.box(-4, 4, -.035, .035, .66, .73, TRIM)
    for i in range(k.by(5, 2, 0)):
        x = lerp(-3.7, 3.7, i / k.by(4, 1, 1))
        k.box(x - .07, x + .07, -.09, .09, .2, 1.18, TRIM)
        if k.near:
            k.bar((x, .16, .2), (x, .05, .8), .05, .08, TRIM)


def statue(k, p, s):
    """The mark of the yard: a frame of a ship set upright, a plate caught in it."""
    k.scale = .05
    if k.far:
        with k.heap("body"):
            tole(k, [(-1.6, .5), (1.6, .5), (.6, 15.8), (-.4, 15.8)], -.4, .4, TRIM, TRIM, TRIM)
        with laid(k):
            return stand(k, -2.45, 2.45, -2.45, 2.45, -.34, 1.6, STONE, DECK)
    with k.heap("body"):
        k.prism(square(0, 0, 4.9), -.4, .9, STONE, DECK, STONE, .05)
    k.prism(square(0, 0, 3.8), .8, 1.7, PLATES, TRIM, TRIM, .04)
    for y in (-.75, .45):
        tole(k, [(-1.7, 1.6), (-1.0, 1.6), (-.2, 9.0), (1.4, 14.2), (.9, 15.4 + y), (-.9, 9.4)], y, y + .3, TRIM, SHELL, TRIM)
        tole(k, [(1.0, 1.6), (1.7, 1.6), (.9, 7.2), (.1, 7.8)], y, y + .3, TRIM, SHELL, TRIM)
    tole(k, [(-.55, 4.2), (.9, 4.0), (1.7, 11.4), (.5, 12.6)], -.5, .5, HULL, SHELL, HULL)
    if k.near:
        for z in (3.0, 5.6, 8.2, 11.0):
            k.box(-1.5 + z * .12, -.7 + z * .15, -.7, .7, z, z + .18, TRIM)
        with laid(k), small(k):
            # Stood on the plinth as a frame is: shoes with their bolts, a kerb to sit on, lamps in troughs.
            for a, b in ((-1.95, -.75), (.75, 1.95)):
                for y in (-.6, .6):
                    k.box(a, b, y - .36, y + .36, 1.69, 1.74, TRIM)
                    less(k, 0)
                    for u in (a + .10, b - .10):
                        for v in (-.27, .27):
                            bolt(k, u, y + v, 1.74, .035, .03)
            for i in range(4):
                with k.at(turn=i * PI / 2):
                    soft_box(k, -2.49, 2.49, -2.49, -2.36, .74, .915, SHELL, r=.035, n=2, under=True)
                    for j in range(3):
                        soft_box(k, -1.72 + 1.18 * j, -.64 + 1.18 * j, -1.935, -1.86, 1.0, 1.55, PLATES, r=.015)
            for x in (-2.0, 1.8):
                k.box(x, x + .3, -1.4, 1.4, .85, 1.06, ENGINE)
                less(k, 0)
                for u in (x - .05, x + .30):
                    k.box(u, u + .05, -1.46, 1.46, .88, 1.13, TRIM)
                    less(k, 0)


def ledge(k, p, s):
    """A dock on the wall of the canyon (the plane y = 23, behind it): the mouth of a hall, a deck on raked struts, a
    ship. Its deck is 6 m up."""
    k.scale = .4
    z, y = 6.0, 22.95
    if k.far:
        tole(k, [(-22, z - 2), (22, z - 2), (22.6, z), (-22.6, z)], -14, y, PLATES, SHELL, DECK)
        return k.box(-21, 21, y - 5, y, z - .2, 11.6, PLATES, ROOF)
    with k.heap("body"):
        tole(k, [(-22, z - 1.6), (22, z - 1.6), (22.7, z - .9), (22.7, z), (-22.7, z), (-22.7, z - .9)], -14, y, PLATES, SHELL, DECK)
        k.box(-21, 21, y - 5, y, z - .2, 11.6, PLATES, ROOF)
    with laid(k):
        with k.wall((-21, y - 5), (21, y - 5)):
            mouth(k, 14, 19, z + 1.21, 2.6, 1.6)
            panel(k, 28, 40, z + .8, 10.8, .8, BANDS)
        ship(k, -6, -2, z, .12, .54)
        if k.near:
            k.box(-22.8, 22.8, -14.3, -13.5, z - 1.4, z + .3, SHELL)
            for x in (-18, -6, 6, 18):
                k.bar((x, y - .5, .4), (x, -10, z - 1.5), .9, .9, TRIM)
            freight(k, (9, 21.6, 2, 11), z, random.Random(s), 2)
            for x in (-21.6, 21.6):
                stand(k, x - .3, x + .3, -13, -12.4, z, z + 1.2, TRIM)
                stand(k, x - .2, x + .2, -12.9, -12.5, z + 1.2, z + 1.5, ENGINE)


def steps(k, p, s):
    """The way up to a quay, from the front (y = -8, at the foot) to the back (y = 8, 4 m up): gratings between ochre
    cheeks, lights at their feet."""
    k.scale = .1
    across_ = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    n, l, top = k.by(25, 6, 1), 19.8, 4.0
    o = [(-8.0, 0.0), (8.0, 0.0), (8.0, top)]
    if k.far:
        o += [(4.0, top)]
    else:
        o += [q for i in reversed(range(n)) for q in ((lerp(-8, 4, i / n), top * (i + 1) / n), (lerp(-8, 4, i / n), top * i / n))][:-1]
    with k.heap("body"), k.frame(across_):
        k.plate(o, -l + .7, l - .7, PLATES, TRIM, None, DECK)
    if k.far:
        return
    for x0, x1, e in ((-l, -l + .8, .6), (-.35, .35, .3), (l - .8, l, .6)):
        with k.frame(across_):
            k.plate([(-8.0, 0.01), (7.98, 0.01), (7.98, top + e), (4.2, top + e), (-7.6, e + .1), (-8.0, e + .1)], x0, x1, SHELL, SHELL)
        if k.near:
            x = (x0 + x1) / 2
            for f in (0, .25, .5, .75, 1):
                y, z = lerp(-7.7, 4.1, f), lerp(e, top + e, f)
                k.box(x - .06, x + .06, y - .06, y + .06, z - .2, min(z + .5, 4.78), TRIM)
            k.bar((x, -7.7, e + .5), (x, 4.1 if e < .5 else 1.9, top + .75 if e < .5 else 4.74 - .06), .1, .08, TRIM)
            for f in (.1, .5, .85):
                y, z = lerp(-7.7, 4.1, f), lerp(e, top + e, f)
                for g in (x0 - .03, x1 - .03):
                    if abs(g) < l - .2:
                        k.box(g, g + .06, y, y + .5, z - .42, z - .30, LAMP)
