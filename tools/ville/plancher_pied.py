"""Le pied des bâtiments de l'écuménopole à plancher : le trottoir et son arête, et sur chaque mur qui donne dehors un
rez-de-chaussée creusé dans la masse (boutiques, halls, locaux techniques), des socles, des contreforts et un joint creux au-dessus.

Tout ce qui est sous BASE mètres garde sa vraie hauteur quand le plan étire la maison (`settled` dans town.rs)."""
import math
import random
from kit import LAMP, MACHINE, STONE, TRIM, lerp
from mathutils import Vector
from recettes_acier import HALL, kept
from recettes_acier_dalle_lieux import vitrine
from recettes_mobilier import bent, rod
from recettes_neon import STALL, laid, less, tube
from recettes_verre import raw, sheet

BASE = 9.0
SOL = .18  # le dessus du trottoir
WARM, COLD = 2, 10


def bords(piece):
    """Les tours de son pied, vus du dessus, dans le sens inverse des aiguilles ; sans les points au milieu d'un mur."""
    v = piece.v
    foot = [c for c, _ in piece.f if all(abs(v[q].z) < .02 for q in c)]
    sides = {(a, b) for c in foot for a, b in zip(c, c[1:] + c[:1])}
    suite = {}
    for a, b in sides:
        if (b, a) not in sides:
            suite.setdefault(b, []).append(a)
    out = []
    while suite:
        a = next(iter(suite))
        tour = [a]
        while suite.get(tour[-1]):
            b = suite[tour[-1]].pop()
            if not suite[tour[-1]]:
                del suite[tour[-1]]
            if b == a:
                break
            tour.append(b)
        p = [Vector((v[i].x, v[i].y)) for i in tour]
        change = True
        while change and len(p) > 2:
            change = False
            for i in range(len(p)):
                a, b, c = p[i - 1], p[i], p[(i + 1) % len(p)]
                if (b - a).length < .25 or abs((b - a).normalized().cross((c - b).normalized() if (c - b).length > 1e-6 else (b - a).normalized())) < .02:
                    p.pop(i)
                    change = True
                    break
        if len(p) > 2:
            out.append(p)
    return out


def dehors(p, d):
    """Le même tour, poussé dehors de d mètres, ses angles aigus coupés."""
    out = []
    for i, b in enumerate(p):
        u, w = (b - p[i - 1]).normalized(), (p[(i + 1) % len(p)] - b).normalized()
        m, n = Vector((u.y, -u.x)), Vector((w.y, -w.x))
        s = m + n
        out.append(b + s * (d / max(s.length_squared / 2, .45)))
    return out


def trottoir(k, tours, large, haut):
    """La bande de pavé au pied des murs. Coupée près du mur : l'ombre du bâtiment s'y lit."""
    for p in tours:
        n = len(p)
        bandes = [(-.3, haut), (.45, haut), (large - .07, haut), (large, haut - .05), (large + .02, -.3)] if k.near else [(-.3, haut), (large, haut), (large, -.3)]
        lignes = [dehors(p, d) for d, _ in bandes]
        for i in range(n):
            j = (i + 1) % n
            m = max(1, round((p[j] - p[i]).length / 4)) if k.near else 1
            v = [(*lerp(l[i], l[j], q / m), z) for l, (_, z) in zip(lignes, bandes) for q in range(m + 1)]
            w = m + 1
            raw(k, v, [((r * w + q, (r + 1) * w + q, (r + 1) * w + q + 1, r * w + q + 1), STONE, 0, None) for r in range(len(bandes) - 1) for q in range(m)])


class Mur:
    """Un mur du pied, dans son repère : x le long, y vers le haut, z dehors. `creux(x, y)` : de combien il est en retrait là."""

    def __init__(self, a, b, piece):
        self.a, self.b, self.l = a, b, (b - a).length
        self.e = (b - a).normalized()
        self.n = Vector((self.e.y, -self.e.x))
        self.piece = piece

    def ou(self, x, z):
        return tuple(self.a + self.e * x + self.n * z)

    def creux(self, x, y):
        t = self.piece.tree.ray_cast(Vector((*self.ou(x, 1.2), y)), Vector((-self.n.x, -self.n.y, 0)))
        return t[3] - 1.2 if t[0] is not None else 99.0

    def fond(self, x, y, z):
        """L'épaisseur de matière derrière ce point."""
        t = self.piece.tree.ray_cast(Vector((*self.ou(x, z), y)), Vector((-self.n.x, -self.n.y, 0)))
        return t[3] if t[0] is not None else 0.0

    def libre(self, x, y):
        """Combien il y a de vide devant."""
        t = self.piece.tree.ray_cast(Vector((*self.ou(x, .15), y)), Vector((self.n.x, self.n.y, 0)))
        return t[3] if t[0] is not None else 99.0

    def retrait(self, x0, x1, y1):
        c = [self.creux(x, y) for x in (x0, (x0 + x1) / 2, x1) for y in (.4, y1 * .5, y1)]
        return min(c), max(c)


def coupe(k, m, x0, x1, y0, y1, z, mat=STONE):
    """Un creux à tailler dans la masse. Noté seulement : ce qui se pose (`laid`) a ses propres tas, on taille à la fin de `pied`."""
    k.creux.append((m, x0, x1, y0, y1, z, mat))


def coin(k, x0, x1, z, prof, haut):
    """Un contrefort : un coin de pierre, large au sol, qui se perd dans le mur."""
    v = [(x, y, c) for x in (x0, x1) for y, c in ((-.3, z - 1.5), (-.3, prof), (.7, prof), (haut, z + .12), (haut, z - 1.5))]
    f = [((4, 3, 2, 1, 0), STONE, 0, None), ((5, 6, 7, 8, 9), STONE, 0, None)]
    f += [((i, i + 1, i + 6, i + 5), STONE, 0, None) for i in range(4)]
    k.put(v, f)


def boutique(k, m, x0, x1, r, creux):
    lo, hi = creux
    d = r.choice((.7, 1.0, 1.5))
    z = -hi - d
    if k.near:
        coupe(k, m, x0, x1, SOL, 4.35, z)
    else:
        z = -lo + .12
    vitrine(k, m.ou(x0 + .06, z), m.ou(x1 - .06, z), SOL, 3.25, r)
    style = r.random()
    with k.wall(m.a, m.b):
        if not k.near:
            k.box(x0, x1, 3.5, 4.3, z - .1, z + .1, TRIM)
            less(k, 0)
            return
        # (Le bandeau où pend l'enseigne, en retrait sous l'arête.)
        k.box(x0, x1, 3.45, 4.35, z - .05, z + .22, TRIM)
        less(k, 0)
        if style < .55:
            s = r.choice((1.1, 1.6, 2.0))
            k.box(x0 - .25, x1 + .25, 4.42, 4.62, -hi - .4, -lo + s, MACHINE, bevel=0)
            k.box(x0 - .25, x1 + .25, 4.62, 4.70, -hi - .4, -lo + s - .12, TRIM)
            tube(k, (x0 + .2, 4.40, -lo + s - .25), (x1 - .2, 4.40, -lo + s - .25), .03, WARM)
            for x in (x0 + .1, x1 - .1):
                coude = [(x, 6.1, -hi - .1), (x, 4.66, -lo + s - .3)]
                k.pipe(coude, .03, 5, TRIM)
        elif style < .8:
            tube(k, (x0 + .15, 4.30, -hi - .18), (x1 - .15, 4.30, -hi - .18), .03, COLD)


def hall(k, m, x0, x1, r, creux):
    """L'entrée : un portique en avant du mur, un sas profond, des portes de verre, de la lumière au plafond."""
    lo, hi = creux
    d = r.choice((1.8, 2.6, 3.2))
    z = -hi - d if k.near else -lo + .15
    h = 4.6
    if k.near:
        coupe(k, m, x0, x1, SOL, h + .5, z)
    vitrine(k, m.ou(x0 + .06, z), m.ou(x1 - .06, z), SOL + (.16 if k.near else 0), h - .3, r, HALL + r.randrange(4))
    s = -lo + r.choice((.35, .7, 1.3))
    with k.wall(m.a, m.b):
        for a, b in ((x0 - .62, x0), (x1, x1 + .62)):
            k.box(a, b, -.2, h + .5, -hi - .4, s, STONE)
        k.box(x0 - .62, x1 + .62, h + .5, h + 1.5, -hi - .4, s + .02, STONE)
        if not k.near:
            return
        # Le seuil, les bandes de lumière, une plaque, un lecteur, deux bornes.
        k.box(x0, x1, SOL - .1, SOL + .16, z, z + 1.35, STONE)
        for q in range(max(1, round((x1 - x0) / 2.2))):
            x = lerp(x0, x1, (q + .5) / max(1, round((x1 - x0) / 2.2)))
            tube(k, (x, h + .48, z + .4), (x, h + .48, -hi - .1), .05, WARM)
        for x in (x0 + .02, x1 - .02):
            tube(k, (x, .5, -hi - .35), (x, h, -hi - .35), .025, COLD)
        x = x1 + .16
        k.box(x, x + .30, 1.15, 1.62, s - .02, s + .06, TRIM)
        k.box(x + .05, x + .25, 1.36, 1.56, s + .05, s + .075, LAMP)
        for x in (x0 - .3, x1 + .3):
            k.box(x - .11, x + .11, .1, 1.0, s + .55, s + .77, TRIM)
            k.box(x - .115, x + .115, .82, .88, s + .545, s + .775, LAMP)


def technique(k, m, x0, x1, r, creux):
    """Ce qui fait marcher la maison : un rideau de fer, des lames d'aération, une porte de service, des armoires, des tuyaux."""
    lo, hi = creux
    z = -hi - .55
    if not k.near:
        with k.wall(m.a, m.b):
            k.box(x0, x1, SOL, 3.8, -lo - .05, -lo + .08, TRIM)
            less(k, 0)
        return
    coupe(k, m, x0, x1, SOL, 3.9, z)
    with k.wall(m.a, m.b):
        parts, x = [], x0 + .1
        while x < x1 - 1.0:
            w = min(r.choice((1.15, 2.4, 3.2)), x1 - .1 - x)
            parts.append((x, x + w))
            x += w + .16
        for a, b in parts:
            w = b - a
            quoi = r.random()
            if w < 1.6:
                k.box(a, b, SOL, 2.45, z, z + .14, TRIM)
                k.box(a + .09, b - .09, SOL + .04, 2.34, z + .12, z + .19, MACHINE)
                k.box(b - .24, b - .15, .95, 1.25, z + .18, z + .26, TRIM)
                k.box(a + .1, b - .1, 2.62, 3.4, z, z + .1, MACHINE)
                k.box((a + b) / 2 - .16, (a + b) / 2 + .16, 2.62, 2.72, z + .08, z + .24, TRIM)
                k.box((a + b) / 2 - .13, (a + b) / 2 + .13, 2.60, 2.63, z + .1, z + .22, LAMP)
            elif quoi < .45:
                n = 15
                for i in range(n):
                    y = lerp(SOL, 3.55, i / n)
                    k.box(a, b, y + .015, y + .215, z, z + (.13 if i % 2 else .10), MACHINE)
                    less(k, 0)
                k.box(a - .06, b + .06, 3.5, 3.85, z, z + .42, TRIM)
                for x in (a - .03, b - .05):
                    k.box(x, x + .08, SOL, 3.55, z, z + .22, TRIM)
                k.box(a, b, SOL, SOL + .09, z, z + .2, LAMP if r.random() < .15 else TRIM)
            elif quoi < .8:
                n = 13
                k.box(a, b, SOL, .7, z, z + .3, STONE)
                for i in range(n):
                    y = lerp(.78, 3.6, i / n)
                    v = [(x, y + p, z + q) for x in (a, b) for p, q in ((.14, .02), (.17, .02), (.03, .30), (0, .30))]
                    k.put(v, [((0, 1, 2, 3), TRIM, 0, None), ((7, 6, 5, 4), TRIM, 0, None)] + [((i_, i_ + 4, (i_ + 1) % 4 + 4, (i_ + 1) % 4), TRIM, 0, None) for i_ in range(4)])
                for x in (a, b - .07):
                    k.box(x, x + .07, .7, 3.65, z, z + .34, MACHINE)
            else:
                x = a
                while x < b - .5:
                    w_ = r.uniform(.5, .9)
                    h = r.uniform(1.1, 2.1)
                    k.box(x, min(x + w_, b), SOL, SOL + h, z, z + r.uniform(.32, .5), MACHINE)
                    k.pipe([(x + w_ / 2, SOL + h - .1, z + .15), (x + w_ / 2, 3.95, z + .15)], .045, 6, TRIM)
                    x += w_ + .05
        k.box(x0, x1, 3.62, 3.78, z, z + .1, TRIM)


def aveugle(k, m, x0, x1, r, creux):
    """Un mur sans porte : des nervures, un banc creusé, ou des tuyaux qui montent."""
    lo, hi = creux
    quoi = r.random()
    with k.wall(m.a, m.b):
        if quoi < .40:
            n = max(3, round((x1 - x0) / 1.1))
            h = r.choice((3.4, 5.0, 5.8))
            for i in range(k.by(n, n // 2, 0)):
                x = lerp(x0 + .3, x1 - .3, i / max(1, k.by(n, n // 2, 0) - 1))
                k.box(x - .16, x + .16, -.2, h, -hi - .3, -lo + .34, STONE)
        elif not k.near:
            return
        elif quoi < .72:
            k.box(x0 + .3, x1 - .3, .52, .66, -hi - 1.0, -hi + .04, MACHINE)
            tube(k, (x0 + .35, 2.48, -hi - .85), (x1 - .35, 2.48, -hi - .85), .03, WARM)
            k.box(x0 + .5, x0 + .62, .1, .54, -hi - .9, -hi - .1, TRIM)
            k.box(x1 - .62, x1 - .5, .1, .54, -hi - .9, -hi - .1, TRIM)
        else:
            for i in range(r.randrange(2, 5)):
                x, d, h = x0 + .4 + i * .34, r.choice((.06, .09, .12)), r.uniform(4.6, 8.4)
                if m.creux(x, h) > hi + 1:
                    h = 4.8
                rod(k, bent([(x, .05, -lo + .2), (x, h, -m.creux(x, h) + .2), (x, h, -m.creux(x, h) - .5)], .3), d, 9)
                for y in (1.0, 2.9, 4.3):
                    k.box(x - d - .03, x + d + .03, y, y + .07, -hi - .2, -lo + .2 + d + .02, MACHINE)
            for i in range(r.randrange(1, 4)):
                x = x1 - .5 - i * .95
                if x < x0 + 2.4:
                    break
                y, h = r.uniform(.5, 1.0), r.uniform(.7, 1.3)
                k.box(x - .4, x + .4, y, y + h, -hi - .2, -lo + r.uniform(.22, .34), MACHINE)
                k.box(x - .34, x + .34, y + .06, y + h - .06, -hi - .2, -lo + .36, MACHINE)
    if k.near and .40 <= quoi < .72:
        coupe(k, m, x0, x1, SOL, 2.5, -hi - 1.0)


BOUTIQUES = .20  # la part des travées qui en ont une, sur les petits bâtiments seulement (demandé le 31 décembre 2026 : « pas très dense »)
PETIT = 95.0  # plus haut que cela, une maison n'a que ses entrées


def pied(k, piece, nom, tour=False):
    """Tout le pied d'une maison. À appeler une fois sa masse posée ; `piece` : sa forme d'origine, pas la réduite."""
    r = random.Random(f"pied {nom}")
    tours = bords(piece)
    large, haut = (3.0, SOL) if tour else (2.2, SOL - r.randrange(12) * .004)
    with laid(k), kept(k):
        if not k.far:
            trottoir(k, tours, large, haut)
    halls, k.creux = 0, []
    for p in tours:
        # (Le plus long mur d'abord : il a la grande entrée.)
        murs = sorted((Mur(a, b, piece) for a, b in zip(p, p[1:] + p[:1])), key=lambda m: -m.l)
        for m in murs:
            if m.l < 6.5:
                continue
            n = max(1, round((m.l - 2.4) / r.uniform(6.2, 8.4)))
            pas = (m.l - 2.4 + .9) / n
            milieu = n // 2
            for i in range(n):
                x0 = 1.2 + i * pas
                x1 = x0 + pas - .9
                sort, sorte = r.random(), aveugle
                if (i == milieu and (halls == 0 or r.random() < .35)):
                    sorte = hall
                elif sort < BOUTIQUES:
                    sorte = boutique if nom < PETIT else None
                elif sort < .42:
                    sorte = technique
                elif sort > .74:
                    sorte = None
                if sorte is None:
                    continue
                creux = m.retrait(x0, x1, 5.4)
                graine = random.Random(r.random())
                bon = creux[1] < 3.2 and creux[0] > -1.0 and creux[1] - creux[0] < 1.8
                if not bon or min(m.libre(x, 1.6) for x in (x0, (x0 + x1) / 2, x1)) < 3.4:
                    continue
                if min(m.fond(x, 2.0, -creux[1] - .05) for x in (x0, (x0 + x1) / 2, x1)) < 6.0:
                    sorte = aveugle
                    graine = random.Random(1)
                halls += sorte is hall
                if k.far:
                    if sorte in (boutique, hall) and i % 2 == 0:
                        with laid(k), kept(k), k.wall(m.a, m.b):
                            sheet(k, (x0, .6, -creux[0] + .25), (x1 - x0, 0, 0), (0, 3.0, 0), STALL, HALL + graine.randrange(4), (x1 - x0, 3.0))
                    continue
                with laid(k):
                    if sorte in (boutique, hall):
                        with kept(k):
                            sorte(k, m, x0, x1, graine, creux)
                    else:
                        sorte(k, m, x0, x1, graine, creux)
                if sorte is not hall and i + 1 < n and k.near:
                    # Entre deux travées : un socle, ou un contrefort.
                    with laid(k), k.wall(m.a, m.b):
                        a, b = x1 + .12, x1 + .78
                        if m.l > 24 and i % 2 == 0 and creux[1] < 1.4:
                            coin(k, a - .1, b + .1, -creux[1], large - .55, graine.uniform(6.4, 8.6))
                        else:
                            k.box(a, b, -.2, .85, -creux[1] - .2, -creux[0] + .16, STONE)
            # Le joint creux qui sépare le pied du reste.
            if k.near and m.l > 9:
                c = m.retrait(.6, m.l - .6, 6.5)
                q = [m.creux(x, 6.55) for x in (.5, m.l / 2, m.l - .5)]
                if max(q) < 6 and max(q) - min(q) < .5 and c[0] > -1:
                    coupe(k, m, .35, m.l - .35, 6.42, 6.72, -max(q) - .32, TRIM)
    for m, x0, x1, y0, y1, z, mat in k.creux:
        with k.wall(m.a, m.b), k.heap("cut"):
            k.box(x0, x1, y0, y1, z, 3.0, mat, STONE)
