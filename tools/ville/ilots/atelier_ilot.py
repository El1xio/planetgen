"""Dans Blender : un îlot (plan.py) devient les trois maillages que lit le programme.
blender --background --python atelier_ilot.py -- PLAN.pkl SORTIE.mesh NUMERO
Devantures, portes, lignes de lumière et passerelles sont posées ici, sur les murs tels qu'ils sont (un rayon les cherche). La lumière
cuite aux coins est celle du ciel et celle de ces lampes : c'est elle qui éclaire passages et rues basses."""
import os
import pickle
import random
import sys
import time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.join(ICI, "..")]
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import finish
import formes
import sol
from sol import BAS, CIEL, DECK, ENGINE, N, PLATES, STONE, TRIM

COTE, SOUS, HAUT = 240.0, 90.0, 240.0  # le côté ; la rue est à 90 m du bas de la boîte, haute de 240 (town.rs : DECK)
MACHINE, TUBE, STALL, HALL, CHAUD, FROID, LIGNE = 38, 0, 4, 8, 2, 10, 6
LUEUR = {"ligne": 60.0, "plafond": 34.0, "vitrine": 6.0, "vitre": 0.0}


class Habits(sol.Tas):
    """Ce qu'on pose, et les lumières : quatre coins, leurs uv, le numéro d'enseigne, leur force dans la lumière cuite."""

    def __init__(self):
        super().__init__()
        self.q, self.uv, self.code, self.fort, self.ors = [], [], [], [], []

    def lampe(self, q, uv, code, sorte):
        self.q.append(q)
        self.uv.append(uv)
        self.code.append(code)
        self.fort.append(LUEUR[sorte])


class Mur:
    """Un mur en face d'un passant : o, le point du sol au pied ; e, le long ; n, vers lui."""

    def __init__(self, arbre, c, d, z):
        self.ok = False
        o = Vector((*c, z + 1.6))
        p, n, *_ = arbre.ray_cast(o, Vector((*d, 0)), 3.3)
        if p is None or n.dot(Vector((*d, 0))) > -.97:
            return
        self.ok, self.arbre, self.n, self.e = True, arbre, Vector((-d[0], -d[1], 0)), Vector((d[1], -d[0], 0))
        self.e = Vector((-self.n.y, self.n.x, 0))
        self.o = Vector((p.x, p.y, z))

    def a(self, u, w, r):
        return self.o + self.e * u + Vector((0, 0, w)) + self.n * r

    def plan(self, u0, u1, w0, w1):
        """Le mur est-il d'un seul tenant derrière ce rectangle, et rien devant ?"""
        for u in (u0 + .05, (u0 + u1) / 2, u1 - .05):
            for w in (w0 + .05, (w0 + w1) / 2, w1 - .05):
                p = self.arbre.ray_cast(self.a(u, w, 1.0), -self.n, 1.3)
                if p[0] is None or abs(p[3] - 1.0) > .03:
                    return False
        return True

    def quad(self, u0, u1, w0, w1, r):
        return [tuple(self.a(u, w, r)) for u, w in ((u0, w0), (u1, w0), (u1, w1), (u0, w1))]

    def boite(self, T, u0, u1, w0, w1, r, m, sans=()):
        """Une boîte contre le mur : sa face, son dessus, son dessous et ses bouts."""
        f = lambda *c: [tuple(self.a(*q)) for q in c]
        T.quad(f((u0, w0, r), (u1, w0, r), (u1, w1, r), (u0, w1, r)), m)
        if "haut" not in sans:
            T.quad(f((u0, w1, r), (u1, w1, r), (u1, w1, 0), (u0, w1, 0)), m)
        if "bas" not in sans:
            T.quad(f((u0, w0, 0), (u1, w0, 0), (u1, w0, r), (u0, w0, r)), m)
        if "bouts" not in sans:
            T.quad(f((u0, w0, 0), (u0, w0, r), (u0, w1, r), (u0, w1, 0)), m)
            T.quad(f((u1, w0, r), (u1, w0, 0), (u1, w1, 0), (u1, w1, r)), m)


def devanture(H, m, rang, code):
    if not m.plan(-1.5, 1.5, .1, 3.5):
        return False
    m.boite(H, -1.5, 1.5, 3.0, 3.3, .30, TRIM)
    for s in (-1.35, 1.35):
        m.boite(H, s - .15, s + .15, 0, 3.0, .20, STONE, ("haut", "bas"))
    m.boite(H, -1.2, 1.2, 0, .35, .18, STONE, ("bas", "bouts"))
    m.boite(H, -.05, .05, .35, 3.0, .12, TRIM, ("haut", "bas"))
    u = rang * 3.0 + .2
    H.lampe(m.quad(-1.2, 1.2, .35, 3.0, .04), [(u, 0), (u + 2.4, 0), (u + 2.4, 2.65), (u, 2.65)], STALL * 17 + code, "vitrine")
    return True


def porte(H, m):
    if not m.plan(-1.0, 1.0, .1, 3.0):
        return False
    for s in (-.85, .85):
        m.boite(H, s - .15, s + .15, 0, 2.6, .28, TRIM, ("haut", "bas"))
    m.boite(H, -1.0, 1.0, 2.6, 2.95, .45, TRIM)
    H.quad(m.quad(-.7, .7, 0, 2.6, .05), MACHINE)
    return True


def ligne(H, m, w):
    """Une ligne de lumière à fleur de mur, au milieu d'une bande sombre qui se lit comme une gorge : rien ne dépasse."""
    H.quad(m.quad(-1.5, 1.5, w - .24, w + .24, .02), TRIM)
    H.lampe(m.quad(-1.5, 1.5, w - .07, w + .07, .035), [(0, 0), (1, 0), (1, 1), (0, 1)], TUBE * 17 + LIGNE, "ligne")


# Un autel de Malitia : une vraie niche dans le mur, à pans coupés en haut ; sa statue est celle des places, en petit (sculta/plancher).
NICHE = [(-.62, .72), (.62, .72), (.62, 2.42), (.30, 2.74), (-.30, 2.74), (-.62, 2.42)]
CREUX, OR, CIERGE = 1.05, 17, 18  # (les deux derniers : des codes que `meshes` change en or et en lampe, flora_city.rs)
AUTELS = dict(allee=7, passage=4, bas=2)
MALITIAS = ("linceul", "sentinelle", "linceul", "appel")


def creusable(m):
    """Un mur nu assez large et assez épais : rien derrière sa face jusqu'au fond de la niche."""
    return m.plan(-.95, .95, .1, 3.0) and all(m.arbre.ray_cast(m.a(u, w, -.06), -m.n, CREUX + .1)[0] is None for u in (-.55, 0, .55) for w in (.8, 1.7, 2.6))


def autel(H, m, nom):
    k = len(NICHE)
    f = lambda *c: [tuple(m.a(*q)) for q in c]
    H.quad(f(*[(u, w, -CREUX) for u, w in (NICHE[0], NICHE[1], NICHE[2], NICHE[5])]), TRIM)
    H.quad(f(*[(u, w, -CREUX) for u, w in (NICHE[5], NICHE[2], NICHE[3], NICHE[4])]), TRIM)
    bord = [(u * 1.24, w + (.16 if w > 1 else 0)) for u, w in NICHE]
    for i in range(k):
        (a, b), (c, d) = NICHE[i], NICHE[(i + 1) % k]
        H.quad(f((a, b, 0), (c, d, 0), (c, d, -CREUX), (a, b, -CREUX)), STONE)
        if i:
            # (Son encadrement, 6 cm devant le mur.)
            (p, q), (r, s) = bord[i], bord[(i + 1) % k]
            H.quad(f((a, b, .06), (p, q, .06), (r, s, .06), (c, d, .06)), TRIM)
            H.quad(f((p, q, .06), (p, q, 0), (r, s, 0), (r, s, .06)), TRIM)
            H.quad(f((c, d, .06), (c, d, 0), (a, b, 0), (a, b, .06)), TRIM)
    m.boite(H, -.80, .80, .58, .72, .24, TRIM)
    m.boite(H, -.55, .55, .0, .58, .12, STONE, ("haut", "bas"))
    # Une ligne de lumière à fleur du plafond, près du bord : elle éclaire la statue de face.
    feu = lambda q: H.lampe(q, [(0, 0), (1, 0), (1, 1), (0, 1)], CIERGE, "vitre")
    feu(f((-.24, 2.735, -.20), (.24, 2.735, -.20), (.24, 2.735, -.08), (-.24, 2.735, -.08)))
    # Des cierges sur la tablette.
    for u, h in ((-.68, .16), (-.56, .09), (-.44, .13), (.48, .10), (.60, .18), (.71, .07)):
        b, c = (u - .025, u + .025), (.10, .15)
        for w0, w1, lit in ((.72, .72 + h, False), (.72 + h, .76 + h, True)):
            for q in (f((b[0], w0, c[1]), (b[1], w0, c[1]), (b[1], w1, c[1]), (b[0], w1, c[1])), f((b[0], w0, c[0]), (b[0], w0, c[1]), (b[0], w1, c[1]), (b[0], w1, c[0])),
                      f((b[1], w0, c[1]), (b[1], w0, c[0]), (b[1], w1, c[0]), (b[1], w1, c[1])), f((b[0], w1, c[1]), (b[1], w1, c[1]), (b[1], w1, c[0]), (b[0], w1, c[0])),
                      f((b[1], w0, c[0]), (b[0], w0, c[0]), (b[0], w1, c[0]), (b[1], w1, c[0]))):
                feu(q) if lit else H.quad(q, PLATES)
    with open(os.path.join(ICI, "..", "sculta", "plancher", f"statue_{nom}-1.obj"), encoding="utf-8") as o:
        lignes = o.read().splitlines()
    P = np.array([l.split()[1:4] for l in lignes if l[:2] == "v "], float)
    P[:, :2] -= (P[:, :2].min(0) + P[:, :2].max(0)) / 2
    P *= min(1.72 / P[:, 2].max(), 1.0 / np.ptp(P[:, 0]), .97 / np.ptp(P[:, 1]))
    P = [tuple(m.a(x, .72 + z, -CREUX / 2 - y)) for x, y, z in P]
    for l in lignes:
        if l[:6] == "usemtl":
            dore = l.split()[1] == "ENGINE"
        elif l[:2] == "f ":
            a, b, c = (P[int(x.split("/")[0]) - 1] for x in l.split()[1:4])
            if dore:
                H.ors.append((a, b, c))
            else:
                H.quad((a, b, c, c), TRIM)


def percer(t, m, murs):
    """Les murs, moins l'ouverture de chaque niche : chaque triangle touché est recoupé le long des bords du trou."""
    for mur in murs:
        o, n, e = (np.array(x) for x in (mur.o, mur.n, mur.e))
        d = (t - o) @ n
        uw = np.stack([(t - o) @ e, t[:, :, 2] - o[2]], 2)
        sens = np.cross(uw[:, 1] - uw[:, 0], uw[:, 2] - uw[:, 0])
        vus = (abs(d) < .03).all(1) & (uw.min(1) < (.62, 2.74)).all(1) & (uw.max(1) > (-.62, .72)).all(1) & (sens > 1e-6)
        neufs, mats = [], []
        for q, r, k in zip(uw[vus], d[vus].mean(1), m[vus]):
            reste = list(q)
            for a, b in zip(NICHE, NICHE[1:] + NICHE[:1]):
                cote = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
                dedans, dehors = [], []
                for p, s in zip(reste, reste[1:] + reste[:1]):
                    x, y = cote(p), cote(s)
                    (dedans if x >= 0 else dehors).append(p)
                    if (x >= 0) != (y >= 0):
                        c = p + (s - p) * x / (x - y)
                        dedans.append(c), dehors.append(c)
                for i in range(1, len(dehors) - 1):
                    neufs.append([o + e * u + n * r + (0, 0, w) for u, w in (dehors[0], dehors[i], dehors[i + 1])])
                    mats.append(k)
                reste = dedans
                if len(reste) < 3:
                    break
        t, m = np.concatenate([t[~vus], np.array(neufs).reshape(-1, 3, 3)]), np.concatenate([m[~vus], np.array(mats, int)])
    return t, m


def habiller(p, V, arbre, R):
    H, comptes, libres = Habits(), {}, []
    sorte, lignes = {}, {}

    def note(k):
        comptes[k] = comptes.get(k, 0) + 1
    for y in range(N):
        for x in range(N):
            for lo, hi, g in V[y][x]:
                if g not in ("rue", "allee", "bas", "passage") or g == "bas" and not p["LA"][y, x]:
                    continue
                z, raide, c = float(lo.max()), np.ptp(lo), (3 * x + 1.5, 3 * y + 1.5)
                for d in sol.DIRS:
                    m = Mur(arbre, c, d, z)
                    if not m.ok:
                        continue
                    # (Trois mailles de suite font la même chose : une boutique de 9 m, une longue ligne.)
                    l = x if d[1] else y
                    k = (l // (4 if g in ("rue", "bas") else 3), (y if d[1] else x), d, int(z // 6))
                    if k not in sorte:
                        sorte[k] = (R.random(), R.randrange(8), R.randrange(4))
                    r, b, h = sorte[k]
                    vit, por, lig = dict(rue=(.34, .44, .56), allee=(.22, .36, .50), bas=(.30, .40, .74), passage=(.14, .34, .34))[g]
                    rang = l % 3 if d in ((0, -1), (1, 0)) else 2 - l % 3
                    if r < vit:
                        if raide < .7 and devanture(H, m, rang, b if b % 3 else HALL + h):
                            note("vitrines")
                            continue
                    elif r < por:
                        if raide < .4 and l % 3 == 1 and porte(H, m):
                            note("portes")
                            continue
                    elif r < lig + .1 and raide < .7:
                        # (Seulement longues : on les pose quand on connaît toutes leurs voisines.)
                        w = 5.2 if g == "bas" else 4.2
                        if m.plan(-1.5, 1.5, w - .4, w + .4):
                            lignes[d, round(z, 1), round(m.o.dot(m.n), 1), l] = (m, w)
                    if g in AUTELS and raide < .2:
                        libres.append((g, m))
                # Au plafond d'un passage, ou d'une rue basse pas trop haute : un pavé de lumière.
                if hi[0] < CIEL and (x + y) % (3 if g == "passage" else 4) == 0 and hi.min() - lo.max() < 13:
                    gr = g == "bas"
                    a, b = (.9, .9) if gr else (.35, .35)
                    P = lambda u, v, e: (c[0] + u, c[1] + v, float(hi[0] + (hi[1] - hi[0]) * (u / 3 + .5) + (hi[3] - hi[0]) * (v / 3 + .5)) - e)
                    if arbre.ray_cast(Vector(P(0, 0, 1.0)), Vector((0, 0, 1)), 1.3)[0] is not None:
                        H.quad([P(-a - .25, b + .25, .03), P(a + .25, b + .25, .03), P(a + .25, -b - .25, .03), P(-a - .25, -b - .25, .03)], TRIM)
                        H.lampe([P(-a, b, .06), P(a, b, .06), P(a, -b, .06), P(-a, -b, .06)], [(0, 0), (1, 0), (1, 1), (0, 1)], TUBE * 17 + (CHAUD if (x // 9 + y // 9) % 3 else FROID), "plafond")
                        note("plafonniers")
    for (d, z, mur, l), (m, w) in lignes.items():
        suite = 1 + sum(next(i for i in range(99) if (d, z, mur, l + s * (i + 1)) not in lignes) for s in (1, -1))
        if suite >= 3:
            ligne(H, m, w)
            note("lignes")
    # Des passerelles fermées au-dessus des ruelles, d'un mur à l'autre.
    faites = []
    ici = [(a, c) for a, A in enumerate(p["allees"]) for c in A if c[7] == 0 and (c[2] or c[3])]
    R.shuffle(ici)
    for _, (x, y, dx, dy, w, z0, z1, _c) in ici:
        if len(faites) >= 7:
            break
        large = 3 * w / 2
        c = (3 * x + (1.5 if dx else large), 3 * y + (1.5 if dy else large))
        z = 3 * round((max(z0, z1) + R.choice((9, 12, 18))) / 3)
        if any(abs(c[0] - q[0]) + abs(c[1] - q[1]) < 27 for q in faites):
            continue
        d = Vector((dy, dx, 0))
        t = Vector((dx, dy, 0))
        loin = []
        for s in (1, -1):
            l = [arbre.ray_cast(Vector((*c, z + w_)) + t * u, d * s, large + 3) for u in (-1.5, 0, 1.5) for w_ in (-.4, 1.5, 4)]
            loin.append(None if any(q[0] is None or q[1].dot(d * s) > -.9 for q in l) else max(q[3] for q in l))
        if None in loin:
            continue
        o, lo, hi = Vector((*c, 0)), [], []
        a, b = o + d * loin[0] + t * 1.5, o - d * loin[1] - t * 1.5
        lo, hi = [min(a[k], b[k]) for k in (0, 1)], [max(a[k], b[k]) for k in (0, 1)]
        bouts = ("-y", "+y") if dx else ("-x", "+x")
        H.boite((*lo, z), (*hi, z + 3.6), STONE, bouts)
        for k, (e0, e1) in enumerate(((z - .5, z), (z + 3.6, z + 3.95))):
            g = [(-.15 if dx else 0), (-.15 if dy else 0)]
            H.boite((lo[0] + g[0], lo[1] + g[1], e0), (hi[0] - g[0], hi[1] - g[1], e1), TRIM, bouts)
        code = formes.CHAUDE if R.random() < .5 else formes.FROIDE
        milieu, n = (loin[0] - loin[1]) / 2, int((loin[0] + loin[1]) // 2.2)
        for s in (1, -1):
            for k in range(n):
                q = o + d * (milieu + (k - (n - 1) / 2) * 2.2) + t * (s * 1.54) + Vector((0, 0, z + 1.9))
                e = Vector((-t.y * s, t.x * s, 0))
                H.lampe([tuple(q + e * (i * .78) + Vector((0, 0, j * .43))) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(i * .78, j * .43) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], code, "vitre")
        faites.append(c)
        note("passerelles")
    # Les autels, loin les uns des autres. (Leur propre hasard : le reste ne bouge pas.)
    D = random.Random(R.random())
    D.shuffle(libres)
    autels, reste = [], dict(AUTELS)
    for g, m in libres:
        if reste[g] and all((m.o - q.o).length > 20 for q in autels) and creusable(m):
            autel(H, m, MALITIAS[len(autels) % len(MALITIAS)])
            reste[g] -= 1
            autels.append(m)
            note("autels")
    print("  posés :", comptes, flush=True)
    # (Où se mettre devant : POINTS du test `stands_on_its_floor`, puis la hauteur du sol.)
    print("  autels :", *(f"{m.o.x + 3 * m.n.x:.1f},{m.o.y + 3 * m.n.y:.1f},{-m.n.x:.0f},{-m.n.y:.0f},{m.o.z:.1f}" for m in autels), flush=True)
    return H, autels


def matiere(nom, force):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    nt = m.node_tree
    nt.nodes.clear()
    o, e = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    e.inputs["Strength"].default_value = force
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m


def GRIS():
    """Les murs, qui renvoient la moitié de la lumière des lampes."""
    m = bpy.data.materials.get("gris")
    if not m:
        m = bpy.data.materials.new("gris")
        m.node_tree.nodes.clear()
        o, d = m.node_tree.nodes.new("ShaderNodeOutputMaterial"), m.node_tree.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs["Color"].default_value = (.6, .6, .6, 1)
        m.node_tree.links.new(d.outputs[0], o.inputs["Surface"])
    return m


def objet(nom, v, f, mats, quoi=None):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], f)
    for m in mats:
        me.materials.append(m)
    if quoi is not None:
        me.polygons.foreach_set("material_index", np.asarray(quoi, np.int32))
    ob = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def lumiere(t, lampes, forces, rayons):
    """Ce que chaque coin de chaque triangle reçoit du ciel, puis des lampes (comme finish.occlusion). Les lampes : rebonds compris."""
    sc, n = bpy.context.scene, len(t)
    nr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
    suite = lambda k, q: np.arange(k * q).reshape(k, q).tolist()
    obs = [objet("murs", t.reshape(-1, 3).tolist(), suite(n, 3), [GRIS()])]
    if len(lampes):
        niveaux = sorted(set(forces))
        obs.append(objet("lampes", np.asarray(lampes, float).reshape(-1, 3).tolist(), suite(len(lampes), 4), [matiere(f"l{f}", f) for f in niveaux], [niveaux.index(f) for f in forces]))
    # Autour : la rue, et à 6 m des voisins de 24 m ; rien n'entre par les portes du niveau -1.
    a, b, big = COTE / 2 + .02, COTE / 2 + 6, 3000
    bande = lambda r, s, zr, zs: ([(x * r, y * r, zr) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(x * s, y * s, zs) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)])
    for r, s, zr, zs in ((a, b, 0, 0), (b, b, 0, 24), (b, big, 24, 24), (a, a, -60, 0)):
        obs.append(objet("autour", *bande(r, s, zr, zs), [matiere("noir", 0)]))
    c = t.mean(1, keepdims=True) - t
    l = np.linalg.norm(c, axis=2, keepdims=True)
    q = t + c * np.minimum(.15 / np.maximum(l, 1e-6), .2) + nr[:, None] * .03
    blanc = bpy.data.materials.get("blanc") or bpy.data.materials.new("blanc")
    nt = blanc.node_tree
    nt.nodes.clear()
    d, o = nt.nodes.new("ShaderNodeBsdfDiffuse"), nt.nodes.new("ShaderNodeOutputMaterial")
    d.inputs["Color"].default_value = (1, 1, 1, 1)
    nt.links.new(d.outputs[0], o.inputs["Surface"])
    rec = objet("recoit", q.reshape(-1, 3).tolist(), suite(n, 3), [blanc])
    rec.visible_shadow = rec.visible_diffuse = False
    att = rec.data.color_attributes.new("ao", "FLOAT_COLOR", "CORNER")
    rec.data.color_attributes.active_color = att
    finish.white_sky()
    finish.cycles(rayons)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    rec.select_set(True)
    bpy.context.view_layer.objects.active = rec
    fond = next(x for x in sc.world.node_tree.nodes if x.type == "BACKGROUND").inputs["Strength"]
    lus = []
    for lampe in (False, True):
        v = np.zeros(n * 12, np.float32)
        if not lampe or len(lampes):
            fond.default_value = 0 if lampe else 1
            if len(lampes):
                obs[1].hide_render = not lampe
            sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 5 if lampe else 1
            assert bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"} if lampe else {"DIRECT"}, target="VERTEX_COLORS") == {"FINISHED"}
            rec.data.color_attributes["ao"].data.foreach_get("color", v)
        lus.append(np.clip(v.reshape(-1, 4)[:, 0], 0, 1))
    for x in [*obs, rec]:
        me = x.data
        bpy.data.objects.remove(x)
        bpy.data.meshes.remove(me)
    cle = np.column_stack([np.round(t.reshape(-1, 3) * 20), np.round(np.repeat(nr, 3, 0) * 30)]).astype(np.int32)
    _, inv = np.unique(cle, axis=0, return_inverse=True)
    inv = inv.ravel()
    return [(np.bincount(inv, v) / np.bincount(inv))[inv] for v in lus], nr


def maille(t, m, H, feux, rayons):
    """Tout en coins, comme les lit `encode` : lampes comprises."""
    (ciel, feu), nr = lumiere(t, *feux, rayons)
    n, p = np.repeat(nr, 3, 0), t.reshape(-1, 3)
    e = np.column_stack([-n[:, 1], n[:, 0], 0 * n[:, 0]])
    e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9)
    mat = np.repeat(m, 3)
    etages = np.isin(mat, (30, 31, 32, 33, 39))
    plat = abs(n[:, 2]) > np.where(etages, .8, .97)
    g = np.cross(n, e)
    uv = np.where(plat[:, None], np.column_stack([p[:, 0], -p[:, 1]]), np.column_stack([(p * e).sum(1), np.where(etages, p[:, 2], (p * g).sum(1))]))
    print("  lampes, du plus sombre au plus clair :", np.round(np.quantile(feu, (.1, .25, .5, .75, .9, .99)), 3), flush=True)
    feu = np.where(mat == TRIM, feu * .4, feu)
    # (Deux lumières dans un octet, neuf crans chacune : `found` de flora_city.rs.)
    cran = lambda x: np.round(np.sqrt(np.clip(x, 0, 1)) * 8)
    a = [p, n, uv, mat, (cran(ciel) * 9 + cran(feu * 18)) * 3 / 255]
    if H and H.ors:
        o = np.asarray(H.ors, float)
        nl = np.cross(o[:, 1] - o[:, 0], o[:, 2] - o[:, 0])
        nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-12)
        o = o.reshape(-1, 3)
        a = [np.concatenate(c) for c in zip(a, (o, np.repeat(nl, 3, 0), np.zeros((len(o), 2)), np.full(len(o), ENGINE), np.full(len(o), OR * 3 / 255)))]
    if H and len(H.q):
        six = [0, 1, 2, 0, 2, 3]
        q = np.asarray(H.q, float)
        nl = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        nl /= np.linalg.norm(nl, axis=1, keepdims=True)
        b = [q[:, six].reshape(-1, 3), np.repeat(nl, 6, 0), np.asarray(H.uv, float)[:, six].reshape(-1, 2) * COTE / 64, np.full(6 * len(q), ENGINE), np.repeat(np.asarray(H.code) * 3 / 255, 6)]
        a = [np.concatenate(c) for c in zip(a, b)]
    return dict(zip(("p", "n", "uv", "mat", "ao"), a))


def main():
    plan_, sortie, numero = sys.argv[sys.argv.index("--") + 1:]
    from assiette import encode
    finish.THREADS = 8
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    p, M, t0 = pickle.load(open(plan_, "rb")), formes.lire(), time.time()
    V, B = sol.vides(p), sol.bati(p, M)
    V1 = [[[c[-1]] for c in l] for l in V]
    morceaux, compte = [], []
    for lod in range(3):
        H = None
        if lod == 0:
            t, m, _ = sol.terrain(p, V, B, True).rendre()
            tb, mb, _, (fen, fm) = sol.batiments(p, M, B, sol.solide(V), 12, True)
            t, m = np.concatenate([sol.recule(t, tb), tb]), np.concatenate([m, mb])
            arbre = BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t) * 3).reshape(-1, 3).tolist())
            H, autels = habiller(p, V, arbre, random.Random(int(numero)))
            t, m = percer(t, m, autels)
            bouts = [(s * formes.VITRE[0], u * formes.VITRE[1]) for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for q, c in zip(fen, fm):
                H.lampe(q.tolist(), bouts, int(c), "vitre")
            th, mh, _ = H.rendre()
            t, m = np.concatenate([t, th]), np.concatenate([m, mh])
        elif lod == 1:
            Z = np.array([[3 * round(c[0][0].mean() / 3) for c in l] for l in V1], float)
            t, m, _ = sol.relief(Z, 3, DECK).rendre()
            tb, mb, _, (fen, fm) = sol.batiments(p, M, B, sol.solide(V1), 0, True)
            t, m = np.concatenate([t, tb]), np.concatenate([m, mb])
            # (Moins de fenêtres, plus grandes : autant de lumière.)
            H = Habits()
            for q, c in list(zip(fen, fm))[::3]:
                c0 = q.mean(0)
                H.lampe((c0 + (q - c0) * 1.7).tolist(), [(0, 0), (1, 0), (1, 1), (0, 1)], CHAUD if c == formes.CHAUDE else FROID, "vitre")
        else:
            t, m, _ = sol.relief(sol.hauteurs(V, B), 6, 34).rendre()
        # (Les éclats que laissent les coupes.)
        bon = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-3
        t, m = t[bon] - (COTE / 2, COTE / 2, 0), m[bon]
        if H:
            H.q = (np.asarray(H.q, float) - (COTE / 2, COTE / 2, 0)).tolist()
            H.ors = (np.asarray(H.ors, float).reshape(-1, 3, 3) - (COTE / 2, COTE / 2, 0)).tolist()
        # (De loin, les mêmes lampes, qu'on n'y voit plus, éclairent encore.)
        feux = (H.q, H.fort) if lod == 0 else feux
        a = maille(t, m, H, feux, (160, 48, 48)[lod])
        a["p"] = np.clip(a["p"], (-COTE / 2 + .01, -COTE / 2 + .01, BAS - .5), (COTE / 2 - .01, COTE / 2 - .01, HAUT - SOUS)) + (0, 0, SOUS)
        blob, coins, tris = encode(a, lod, dict(large=COTE, haut=HAUT, numero=int(numero)), 14)
        morceaux.append(blob)
        compte.append((tris, coins))
        print(f"  niveau {lod} : {tris} triangles, {coins} coins, {time.time() - t0:.0f} s", flush=True)
    with open(sortie + ".tmp", "wb") as f:
        f.write(b"".join(morceaux))
    os.replace(sortie + ".tmp", sortie)
    print("fini", flush=True)


try:
    main()
except BaseException:
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)
