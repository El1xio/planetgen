"""Style "acier": where the slab of the quarters of affairs goes up or down by some two metres (`levels` in town/plan.rs). Three lengths of
edge, 40 m each, laid end to end round what is higher or lower: a wall with its parapet, a broad stair, seats in steps. The low side is
at -y, z = 0 its pavement; the high floor begins at y = 0, at z = 2.4. (The program stretches them to a rise of 2.0 to 2.8 m.) A post
stands at the end of each at -x alone, so that a corner has one and not two."""
import random
from kit import DECK, PI, PLATES, ROOF, STONE, TRIM, lerp, rect, square
from recettes_neon import TUBE, less, stand, tube
from recettes_verre import sheet, someone
from recettes_acier import FLOOD, WARM, kept
from recettes_acier_dalle_lieux import flanc, laid, marches

RISE = 2.4


def borne(k):
    """The post at the end of a length: a planed block, a slot of light toward each floor."""
    with k.heap("body"):
        k.prism(square(-20, 0, .9), 0, RISE + 1.35, STONE, STONE, TRIM)
    if k.near:
        with laid(k), kept(k):
            for y in (-.47, .47):
                tube(k, (-20, y, RISE + .35), (-20, y, RISE + 1.1), .035, FLOOD)


def mur(k, x0, x1, r):
    """A length of the wall that holds the high floor, and over it a folded parapet with a handrail."""
    top = RISE + 1.0
    with kept(k):
        if k.far:
            return stand(k, x0, x1, -.3, .3, 0, top, STONE)
        stand(k, x0, x1, -.28, .1, 0, RISE + .02, TRIM)
        flanc(k, x0, x1, [(-.42, RISE - .12), (.42, RISE - .12), (.42, RISE + .06), (.16, RISE + .12), (.04, top - .06), (-.02, top), (-.30, top), (-.42, top - .1)], STONE)
    # Long plates, each a hair before or behind the next.
    n = max(1, round((x1 - x0) / (3.6 if k.near else 9)))
    for i in range(n):
        d = r.choice((.36, .40, .45))
        stand(k, lerp(x0, x1, i / n) + .04, lerp(x0, x1, (i + 1) / n) - .04, -d, -.2, .22, RISE - .2, r.choice((STONE, PLATES, PLATES)))
    if not k.near:
        return
    tube(k, (x0 + .2, -.33, .12), (x1 - .2, -.33, .12), .03, WARM)
    k.box(x0 + .1, x1 - .1, .20, .27, top - .12, top - .05, TRIM)
    m = max(1, round((x1 - x0) / 2.4))
    for i in range(m + 1):
        x = lerp(x0 + .3, x1 - .3, i / m)
        k.box(x - .03, x + .03, .02, .22, top - .16, top - .11, TRIM)
        less(k, 0)


def siege(k, x0, x1, y, z):
    """A long seat of stone against what is behind it, a shadow under it."""
    stand(k, x0 + .2, x1 - .2, y + .2, y + .8, z, z + .3, TRIM)
    k.box(x0, x1, y, y + .9, z + .3, z + .46, STONE)
    if k.near:
        tube(k, (x0 + .3, y + .16, z + .24), (x1 - .3, y + .16, z + .24), .022, WARM)


def seuil(k, x0, x1):
    """The edge of the high floor where one comes up: a plate, and a rough strip that warns the foot."""
    k.box(x0, x1, -.02, 1.3, RISE - .1, RISE + .03, STONE)
    if k.near:
        for i in range(3):
            k.box(x0 + .2, x1 - .2, .5 + .2 * i, .6 + .2 * i, RISE, RISE + .05, TRIM)


def niveau_mur(k, p, s):
    """The wall between two floors: long plates of steel, a parapet over them, a seat at its foot."""
    r = random.Random(s * 7 + 132)
    k.scale = .1
    borne(k)
    with laid(k):
        mur(k, -19.55, 19.55, r)
        if k.far:
            return
        siege(k, -13, -3.5, -1.35, 0)
        siege(k, 5, 14.5, -1.35, 0)
        if k.near:
            for x, y, z, t in ((-6.5, -2.6, 0, 1.2), (-5.6, -2.5, 0, 2.6), (9, 1.1, RISE, -PI / 2), (16.2, 1.2, RISE, -1.9)):
                someone(k, x, y, z, t, r)


def niveau_marches(k, p, s):
    """The broad stair: two flights with a landing between, 22 m wide, two rails down the middle, a planed cheek on each side."""
    r = random.Random(s * 7 + 133)
    k.scale = .1
    w, y0, y1, y2, half = 11, -6.6, -4.2, -2.4, RISE / 2
    borne(k)
    with laid(k):
        with kept(k):
            marches(k, -w, w, y0, y1, 0, half, 7, STONE, WARM)
            k.box(-w, w, y1, y2 + .02, half - .2, half, STONE)
            less(k, 0)
            marches(k, -w, w, y2, 0, half, RISE, 7, STONE, WARM)
            seuil(k, -w, w)
            for e in (-1, 1):
                # (The cheek follows the flights.)
                x0, x1 = sorted((e * w, e * (w + .9)))
                flanc(k, x0, x1, [(y0 - .7, 0), (.42, 0), (.42, RISE + 1.0), (y2 + .2, RISE + 1.0), (y1 + .2, half + .75), (y0 - .4, .62), (y0 - .7, .5)], STONE)
        for a, b in ((-19.55, -w - .9), (w + .9, 19.55)):
            mur(k, a, b, r)
        if k.far:
            return
        for a, b in ((-18.6, -13.4), (13.4, 18.6)):
            siege(k, a, b, -1.35, 0)
        if not k.near:
            return
        for x in (-w / 3, w / 3):
            # A rail for the hand, both sides of its posts.
            line = [(y0 - .3, .95), (y0, .95), (y1, half + .95), (y2, half + .95), (0, RISE + .95), (.4, RISE + .95)]
            for e in (-.12, .12):
                for (a, b), (c, d) in zip(line, line[1:]):
                    k.bar((x + e, a, b), (x + e, c, d), .055, .055, TRIM)
            for y, z in ((y0 - .1, 0), (y1 + .1, half), (y2 - .1, half), (.25, RISE)):
                k.box(x - .05, x + .05, y - .05, y + .05, z, z + .93, TRIM)
                less(k, 0)
        for e in (-1, 1):
            tube(k, (e * (w - .03), y1 + .2, half + .3), (e * (w - .03), y2 - .1, half + .3), .03, FLOOD)
        for x, y, z, t in ((-7, y0 - 1.4, 0, 1.5), (-6.2, y0 - 1.5, 0, 1.6), (5.4, -3.3, half, -1.5), (1.2, 1.9, RISE, -1.4), (8.4, 2.2, RISE, 2.0)):
            someone(k, x, y, z, t, r)


def niveau_assises(k, p, s):
    """The seats: three deep steps of stone from end to end, on which one sits to look at the low floor, two narrow stairs through them."""
    r = random.Random(s * 7 + 134)
    k.scale = .1
    deep, high = 1.2, RISE / 4
    ways = ((-9.2, -6.2), (6.2, 9.2))
    borne(k)
    with laid(k):
        with kept(k):
            for i in range(3):
                stand(k, -19.55, 19.55, -deep * (3 - i), .1 if i == 2 else -deep * (2 - i) + .1, 0, high * (i + 1), STONE)
            seuil(k, -19.55, 19.55)
            for a, b in ways if not k.far else ():
                marches(k, a, b, -4 * deep, 0, 0, RISE, 16, STONE)
                for e in (a, b):
                    # (What closes each flight on its side.)
                    flanc(k, e - .12, e + .12, [(-4 * deep - .3, 0), (0, 0), (0, RISE + .12), (-4 * deep, .22), (-4 * deep - .3, .22)], TRIM)
        if k.far:
            return
        spans = ((-19.4, -9.5), (-5.9, 5.9), (9.5, 19.4))
        for i in range(3):
            y, z = -deep * (3 - i), high * (i + 1)
            for a, b in spans:
                # A plate on each to sit on, that stands out a little; light under it, here and there.
                m = k.by(max(1, round((b - a) / 4)), 1, 1)
                for j in range(m):
                    k.box(lerp(a, b, j / m) + .03, lerp(a, b, (j + 1) / m) - .03, y - .07, y + .62, z - .02, z + .05, r.choice((STONE, DECK, ROOF)) if k.near else DECK)
                if k.near:
                    tube(k, (a + .1, y - .03, z - .1), (b - .1, y - .03, z - .1), .02, WARM)
        if not k.near:
            return
        for x in (-7.7, 7.7):
            k.bar((x, -4 * deep, .95), (x, 0, RISE + .95), .06, .06, TRIM)
            for y, z in ((-4 * deep + .15, .08), (-2 * deep, RISE / 2), (-.15, RISE - .08)):
                k.box(x - .04, x + .04, y - .04, y + .04, z, z + .97, TRIM)
                less(k, 0)
        for x, y, z, t in ((-3, -5.8, 0, 1.4), (-2.2, -5.6, 0, 1.9), (12.5, -1.6, high * 2, -1.5), (-14, 2.0, RISE, -1.5), (3.5, 1.8, RISE, -1.7)):
            someone(k, x, y, z, t, r)
