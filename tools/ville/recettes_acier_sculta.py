"""Style "acier": four towers whose masses sculta has cut (tools/ville/sculta, sculta_pieces.py): hollows, stairs and struts that
the words of recettes_acier.py do not say. Their steel, their light and their feet are those of the others."""
import math
import random
from kit import MACHINE, PI, PIERS, PLATES, ROOF, SHELL, STONE, TAU, TRIM, rect, ring, soft
from recettes_neon import laid, less, stand
from recettes_acier import AMBER, FLOOD, ICE, at_z, bay, gear, hull, kept, mast_, root
from sculta_pieces import attaches, border, fil, forme, lueurs, masse, ponts, pose, rails


def tour19(k, p, s):
    """The gouge: a square spire, and in each of its faces one long hollow struck out by a round tool, each begun higher than the
    last; where they meet, a core laid bare that draws in to a slanted edge, and the corners are left as four blades that climb to it."""
    r, t = random.Random(s * 131 + 19), 940.0
    q = forme("tour19", k.lod)
    m = q["masse"]
    masse(k, m, t)
    with laid(k):
        with kept(k):
            pose(k, q["fut"])
        # The light: one thread up the deepest of the first hollow.
        with kept(k):
            fil(k, m, [((0, -200, z), (0, 1, 0)) for z in (190, 330, 470, 610)], k.by(1.3, 1.8, 3.2), FLOOD, 1.8)
        mast_(k, -2.5, 0, 880, 58, r, 2)
        root(k, soft(0, 0, 152, 152, 26, 1), r, 95)
        if k.far:
            return
        # Its faces plated as those of its neighbours; the hollows smooth, but for their joints.
        border(k, m, r, 95.5, (PIERS,), wide=(3, 7), long=(26, 150), step=.9, files=.08, chan=.16, bare=.12, mats=(None, None, PLATES))
        border(k, m, r, 95.5, (STONE,), wide=(3, 7), long=(120, 320), step=.4, files=.05, chan=.16, bare=.5, mats=(None,))
        border(k, q["fut"], r, 560, wide=(2.5, 5), long=(40, 160), step=.45, files=.10, chan=.12, bare=.3, mats=(None, STONE))
        lueurs(k, m, r, 90, 100, 600, (PIERS,))
        attaches(k, m, r, 170, 96, 640)


def large9(k, p, s):
    """The sheaths: three drums of steel with flat sides, solid, one standing out of another, the head of each cut down in broad decks
    and turned a third of the way round from the last, so that the steps wind up the whole; in the two outer ones a square-cut bay."""
    r, t = random.Random(s * 139 + 9), 700.0
    q = forme("large9", k.lod)
    m = q["masse"]
    masse(k, m, t)
    with laid(k):
        with kept(k):
            pose(k, q["milieu"])
            pose(k, q["noyau"])
            # One line of white up the shaft, over the bay of the drum under it.
            c, d = math.cos(math.radians(20)), math.sin(math.radians(20))
            fil(k, q["noyau"], [((12 + 200 * c, 10 + 200 * d, z), (-c, -d, 0)) for z in (430, 505, 580)], k.by(1.5, 2, 3.4), FLOOD, 1.6)
            # And one down the bottom of the lower bay.
            c, d = math.cos(math.radians(-100)), math.sin(math.radians(-100))
            fil(k, m, [((200 * c, 200 * d, z), (-c, -d, 0)) for z in (104, 160, 222)], k.by(1.3, 1.8, 3.2), ICE, 1.6)
        mast_(k, 12 + 26 * math.cos(math.radians(-40)), 10 + 26 * math.sin(math.radians(-40)), 610, 88, r, 3)
        if k.far:
            with kept(k):
                k.prism(ring(0, 0, 125, 8, math.radians(-77.5)), 20, 78, PLATES)
                return less(k, -2)
        root(k, ring(0, 0, 127, 8, math.radians(-77.5)), r, 78)
        ponts(k, list(q.values()), r, (-118, 118, -118, 118), 225, k.by(700, 60, 0))
        out, inner = (PIERS,), (PLATES, STONE)
        for x in q.values():
            border(k, x, r, 80, out, wide=(4, 11), long=(50, 200), step=.9, files=.05, chan=.13, bare=.16, mats=(None, None, STONE, PLATES))
            border(k, x, r, 98, inner, wide=(4, 10), long=(20, 90), step=.6, files=.16, chan=.12, bare=.3, mats=(None, STONE))
        for x, h in ((m, 330), (q["milieu"], 470), (q["noyau"], 580)):
            lueurs(k, x, r, 46, 100, h, out)
            attaches(k, x, r, 60, 96, h, out)


def tour24(k, p, s):
    """The quarry: a great blind block out of whose one corner deck after deck has been cut, square-edged, each wider and higher than
    the last; one thick wall and one thin hold a stair of eight decks with plant on every one of them, open to the corner."""
    r, t = random.Random(s * 149 + 24), 360.0
    m = forme("tour24", k.lod)["masse"]
    masse(k, m, t)
    steps = [(60, 48, 98), (82, 62, 126), (102, 80, 154), (121, 92, 182), (138, 110, 210), (154, 121, 238), (168, 137, 266), (180, 147, 294)]
    with laid(k):
        # The light: under the foot of three risers, a line that turns the corner with them.
        for i, w in ((1, AMBER), (3, FLOOD), (5, ICE)):
            X, Y, z = steps[i]
            if k.far and i != 3:
                continue
            z += k.by(2.2, 2.5, 4)
            with kept(k):
                fil(k, m, [((114 - X, -104 + Y * a, z), (-1, 0, 0)) for a in (.12, .97)], k.by(.8, 1.2, 2.6), w, 1.3, False)
                fil(k, m, [((104 - X * a, -114 + Y, z), (0, 1, 0)) for a in (.97, .12)], k.by(.8, 1.2, 2.6), w, 1.3, False)
        # On the thick wall: a house, and its mast.
        o = [(-84, 56), (-36, 56), (-36, 82), (-84, 82)]
        with kept(k):
            hull(k, [at_z(o, 329.5), at_z(o, 341), at_z([(x * .97 - 1.5, y * .97 + 1.5) for x, y in o], 344)], [PLATES, STONE], ROOF, TRIM)
            less(k, -2)
        mast_(k, -72, 72, 343, 16.5, r, 2)
        root(k, soft(0, 0, 226, 226, 16, 1), r, 78, gears=0)
        if k.far:
            return
        ponts(k, [m], r, (-92, 100, -100, 92), 90, k.by(520, 60, 0))
        border(k, m, r, 80, (PIERS,), wide=(4, 11), long=(50, 180), step=.9, files=.06, chan=.14, bare=.12, mats=(None, None, STONE, PLATES))
        border(k, m, r, 80, (PLATES,), wide=(3, 8), long=(30, 60), step=.6, files=.22, chan=.12, bare=.3, mats=(None, STONE))
        lueurs(k, m, r, 70, 90, 300, (PIERS,))
        attaches(k, m, r, 120, 90, 300, (PIERS,))


def large10(k, p, s):
    """The buttresses: a high blind keel of steel whose ridge climbs in one hollow line, and on either side four piers that lean on
    it with long bent struts, the sky under them; between their feet the gates of the halls."""
    r, t = random.Random(s * 151 + 10), 540.0
    q = forme("large10", k.lod)
    m = q["masse"]
    masse(k, m, t)
    ys = (-75, -25, 25, 75)
    with laid(k):
        if k.far:
            with kept(k):
                for y in ys:
                    for e in (0, PI):
                        with k.at(0, 0, 0, e):
                            k.box(106, 134, y - 6.5, y + 6.5, 0, 182, PLATES)
                            less(k, 0)
                            v = [(x, y + a, z) for a in (-6.5, 6.5) for x, z in ((106, 158), (134, 182), (24, 396), (18, 330), (74, 262))]
                            f = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (1, 6, 7, 2), (4, 9, 5, 0)]
                            k.put(v, [(c, PLATES, 0, None) for c in f])
        else:
            with kept(k):
                pose(k, q["arcs"], True)
        # The light: one white slot up the high end of the keel, one line along the foot of its ridge.
        with kept(k):
            fil(k, m, [((0, 300, z), (0, -1, 0)) for z in (150, 280, 460)], k.by(1.6, 2.2, 3.6), FLOOD, 1.8)
        mast_(k, 0, 66, 480, 58, r, 3)
        mast_(k, 0, -58, 405, 26, r, 2)
        root(k, soft(0, 0, 284, 214, 24, 1), r, 78)
        if k.far:
            return
        # Between the struts, in the flank of the keel, a hall lit from end to end, and bays over it.
        for e in (0, PI):
            with k.at(0, 0, 0, e):
                for i in range(3):
                    y = -50 + 50 * i
                    x = m.hit((100, y, 86), (-1, 0, 0))[0].x + 1.2
                    bay(k, (x, y - 15), (x, y + 15), 82, 8, r, 8 + i, .5)
        border(k, m, r, 79, (PIERS,), wide=(4, 11), long=(50, 200), step=.9, files=.07, chan=.14, bare=.14, mats=(None, None, STONE, PLATES))
        border(k, q["arcs"], r, 84, (PLATES,), wide=(4, 9), long=(30, 110), step=.4, files=0, chan=.08, bare=.5, mats=(None, STONE))
        lueurs(k, m, r, 90, 110, 400, (PIERS,))
        attaches(k, m, r, 120, 100, 400, (PIERS,))
        attaches(k, q["arcs"], r, 60, 90, 330)
        for x in (-11, 11):
            rails(k, m, [((x * (1 - i * .03), -70 + 14 * i, 600), (0, 0, -1)) for i in range(0, 11, k.by(1, 2, 5))], .9, 1.6)
