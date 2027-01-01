"""Ce qui est commun aux quatre autres villes d'acier (recettes_monolithes, _articulees, _bastions, _falaises.py) : leurs
bâtiments sont des formes de sculta d'un seul tenant, déjà à la taille de leur sorte, avec peu de pièces posées dessus."""
import bpy
import silhouette
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from kit import ENGINE, HULL, LAMP, ROOF, TRIM, UNDER
from plancher_pied import pied
from recettes_neon import TUBE, coded, laid
from recettes_acier import RED, kept
from recettes_verre import raw
from sculta_pieces import Piece, forme, masse, pose

FROIDE, CHAUDE, VITRE = 11, 12, (.78, .43)  # les fenêtres encastrées de l'écuménopole à plancher, et la moitié de leurs côtés, rebord
# compris : bien plus larges que hautes, car le plan étire les maisons et elles doivent rester des rectangles couchés
WARM, OWN = 2, 10  # une ligne chaude ; une de la couleur froide de la planète (town_hue dans ground_city_towns.wgsl)


def plein(q):
    """Ce que tient la masse, et ses deux coins."""
    v = sum(q.v[a].dot(q.v[b].cross(q.v[c])) for (a, b, c), _ in q.f) / 6
    return [v] + [f(p[i] for p in q.v) for i in range(3) for f in (min, max)]


def plus_simple(q, most, t, part=.72):
    """La même masse, vue de loin, en `most` triangles à peu près ; en plus s'il en faut pour garder son volume, sa boîte et
    cette part au moins de sa largeur à chaque hauteur (t : la sienne)."""
    large = lambda x: silhouette.largeurs([tuple(p) for p in x.v], [c for c, _ in x.f], t)
    seul = large(q)
    while len(q.f) > most:
        me = bpy.data.meshes.new("loin")
        me.from_pydata([tuple(v) for v in q.v], [], [c for c, _ in q.f])
        mats = sorted({m for _, m in q.f})
        for _ in mats:
            me.materials.append(None)
        me.polygons.foreach_set("material_index", [mats.index(m) for _, m in q.f])
        ob = bpy.data.objects.new("loin", me)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("d", "DECIMATE")
        mod.ratio, mod.use_collapse_triangulate = most / len(q.f), True
        got = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        low = [(v.co.x, v.co.y, 0.0 if v.co.z < 1.5 else v.co.z) for v in got.vertices]
        out = Piece(q.name, low, [(tuple(p.vertices), mats[p.material_index]) for p in got.polygons])
        bpy.data.objects.remove(ob)
        (v, *a), (w, *b) = plein(q), plein(out)
        if abs(w / v - 1) < .08 and max(abs(x - y) for x, y in zip(a, b)) < .06 * (a[1] - a[0]) and silhouette.reste(seul, large(out))[0] > part:
            return out
        most = int(most * 1.35)
    return q


def corps(q):
    """Ses morceaux qui ne se touchent pas (une tour fendue en a deux), celui du pied d'abord ; pas les creux fermés."""
    chef = list(range(len(q.v)))

    def tete(i):
        while chef[i] != i:
            chef[i] = i = chef[chef[i]]
        return i
    for (a, b, c), _ in q.f:
        chef[tete(a)] = chef[tete(b)] = tete(c)
    tas = {}
    for f in q.f:
        tas.setdefault(tete(f[0][0]), []).append(f)
    out = []
    for fs in tas.values():
        if sum(q.v[a].dot(q.v[b].cross(q.v[c])) for (a, b, c), _ in fs) > 0:
            ici = {i: n for n, i in enumerate(sorted({i for c, _ in fs for i in c}))}
            out.append(Piece(q.name, [q.v[i] for i in ici], [(tuple(ici[i] for i in c), m) for c, m in fs]))
    return sorted(out, key=lambda p: (min(v.z for v in p.v) > .1, -len(p.f)))


def batir(k, q, t):
    pied, *autres = corps(plus_simple(q["masse"], k.by(6000, 1700, 170), t, k.by(1, .88, .72)))
    masse(k, pied, t)
    with laid(k), kept(k):
        for x in autres:
            pose(k, x, True)
        for n, x in q.items():
            if n == "masse":
                continue
            lit = {m for _, m in x.f} & {ENGINE, LAMP, HULL}
            if not lit:
                if not k.far:
                    pose(k, x)
                continue
            if k.far and HULL in lit:
                continue
            f = []
            for c, m in x.f:
                a, b, d = (x.v[i] for i in c)
                w = (b - a).cross(d - a).normalized()
                e = (lambda v: (v.x * -w.y + v.y * w.x if abs(w.z) < .9 else v.x, v.z if abs(w.z) < .9 else v.y))
                f.append((c, ENGINE, 1, coded(TUBE * 17 + {ENGINE: OWN, LAMP: WARM, HULL: RED}.get(m, OWN), [e(x.v[i]) for i in c])))
            raw(k, [tuple(v) for v in x.v], f)


def mater(k, q, sorte):
    """Ses mâts tout droits (les pièces a, a1, m... des planches) changés en vraies antennes, au même pied et à la même hauteur : le
    plus haut en `sorte`, ceux d'à côté en petites hampes. Rend le reste du bâtiment."""
    antennes = {"treillis": lambda: forme("antenne_treillis", k.lod), "hampe": lambda: forme("antenne_hampe", k.lod), "faisceau": lambda: forme("antenne_faisceau", k.lod),
                "fouet": lambda: forme("antenne_fouet", k.lod), "toit": lambda: forme("antenne_toit", k.lod)}
    mats = {n: [(min(v[i] for v in x.v), max(v[i] for v in x.v)) for i in range(3)] for n, x in q.items() if n in ("a", "a1", "a2", "m", "m1", "m2")}
    haut = max(mats, key=lambda n: mats[n][2][1])
    # (Les petits écarts tirés au sort restent ceux d'avant : rien d'autre ne bouge dans le bâtiment.)
    ecarts = k.slack.getstate()
    with laid(k), kept(k):
        for n, ((x0, x1), (y0, y1), (z0, z1)) in mats.items():
            (x,) = antennes[sorte if n == haut else "fouet"]().values()
            e = (z1 - z0) / (max(v.z for v in x.v) + .5)
            # (Un mât très haut s'allonge plus qu'il ne grossit : il tient sur son toit.)
            g = min(e, 1.2)
            pose(k, Piece(n, [((x0 + x1) / 2 + v.x * g, (y0 + y1) / 2 + v.y * g, z0 + (v.z + .5) * e) for v in x.v], x.f), True)
    k.slack.setstate(ecarts)
    return {n: x for n, x in q.items() if n not in mats}


def garder(k, q, t):
    """Comme `batir`, mais ses grandes pièces sombres (une claie, une tête) restent de loin aussi : sans elles il serait tronqué."""
    batir(k, q, t)
    if k.far:
        with laid(k), kept(k):
            for n, x in q.items():
                if n != "masse" and not {m for _, m in x.f} & {ENGINE, LAMP, HULL}:
                    pose(k, x)


def vitres_de(x):
    """Ses vitres, chacune ses triangles."""
    coin, par = {}, []
    for c, m in x.f:
        # (Une vitre : deux triangles qui ont des coins en commun ; deux vitres n'en ont pas.)
        q = next((coin[j] for j in c if j in coin), None)
        if q is None:
            q = []
            par.append(q)
        q.append((c, m))
        coin.update({j: q for j in c})
    return par


def encastrer(k, x, arbre, large):
    """Les fenêtres de près, chacune ramenée sur le mur tel qu'il est vraiment (arbre : les murs une fois simplifiés) : le creux et
    la vitre teintée au fond sont dessinés par `floor_window` (ground_city_towns.wgsl), à qui leurs uv disent où on est dans la
    fenêtre. Rend ce qui n'est pas une fenêtre."""
    # (Devant le mur d'un rien, plus sur les plus grands : leurs coins sont écrits moins finement, et le test `no_flicker` y veille.)
    v, f, reste, perdues = [], [], [], 0
    for q in vitres_de(x):
        coins = [x.v[j] for j in {j for c, _ in q for j in c}]
        a, b, c = (x.v[j] for j in q[0][0])
        dehors = (b - a).cross(c - a).normalized()
        if len(coins) != 4 or abs(max(p.z for p in coins) - min(p.z for p in coins) - .95) > .15 or q[0][1] == HULL:
            reste += q
            continue
        mid = sum(coins, coins[0] * 0) / 4
        ou, mur, *_ = arbre.ray_cast(mid + dehors * 1.5, -dehors, 4.0)
        if ou is None or mur.dot(dehors) < .9:
            perdues += 1
            continue
        e = Vector((-mur.y, mur.x, 0)).normalized()
        g = mur.cross(e)
        # (Au-dessus du joint creux du pied : `pied`.)
        ou += g * max(0, 6.95 + VITRE[1] * g.z - ou.z) / g.z
        bouts = [(s * VITRE[0], t * VITRE[1]) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        pts = [ou + e * s + g * t for s, t in bouts]
        # (À cheval sur une arête, elle flotterait : elle n'y est pas.)
        la = [arbre.ray_cast(p + mur * .5, -mur, 1.0)[3] for p in pts]
        if any(d is None or abs(d - .5) > .02 for d in la):
            perdues += 1
            continue
        i = len(v)
        v += [tuple(p + mur * max(.04, large * 1.6e-4)) for p in pts]
        f.append(((i, i + 1, i + 2, i + 3), ENGINE, 1, coded(TUBE * 17 + (FROIDE if q[0][1] == ENGINE else CHAUDE), bouts)))
    print("  windows:", len(f), "set in the walls,", perdues, "left out")
    if f:
        raw(k, v, f)
    return Piece(x.name, x.v, reste)


def lueurs_de(k, x, part, plus):
    """Des vitres et des étages allumés, deux triangles chacun : de plus loin il y en a moins, plus grandes, pour autant de lumière."""
    code = {ENGINE: OWN, LAMP: WARM, HULL: RED}
    f, v = [], []
    for q in vitres_de(x)[::part]:
        m, pts = q[0][1], [x.v[j] for c, _ in q for j in c]
        coins = [x.v[j] for j in {j for c, _ in q for j in c}]
        mid = sum(coins, coins[0] * 0) / len(coins)
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        e = (lambda q: (q.x * -n.y + q.y * n.x if abs(n.z) < .9 else q.x, q.z if abs(n.z) < .9 else q.y))
        for t in (pts[i:i + 3] for i in range(0, len(pts), 3)):
            t = [mid + (q - mid) * plus for q in t]
            f.append(((len(v), len(v) + 1, len(v) + 2), ENGINE, 1, coded(TUBE * 17 + code.get(m, OWN), [e(q) for q in t])))
            v += [tuple(q) for q in t]
    if f:
        raw(k, v, f)


def peupler(k, q, t, most):
    """Un bâtiment de l'écuménopole à plancher : sa masse, ses antennes, puis ses fenêtres (sculta les a rendues sans épaisseur)."""
    pied_, *autres = corps(plus_simple(q["masse"], k.by(*most), t, k.by(1, .80, .66)))
    masse(k, pied_, t)
    murs = [pied_, *autres]
    if k.near:
        # (Une maison en deux morceaux : chacun a son rez-de-chaussée creusé.)
        for x in [x for x in autres if min(v.z for v in x.v) < .1]:
            autres.remove(x)
            masse(k, x, t)
    pied(k, q["masse"], t, t > 190)
    if k.near:
        sommets, faces = [], []
        for m in murs:
            faces += [tuple(len(sommets) + i for i in c) for c, _ in m.f]
            sommets += m.v
        arbre = BVHTree.FromPolygons(sommets, faces)
    with laid(k), kept(k):
        for x in autres:
            pose(k, x, True)
        # (Les tours et les grandes masses ; pas les maisons ni les immeubles.)
        if most[0] >= 8000:
            neons(k, q)
        for n, x in q.items():
            if n == "masse":
                continue
            lit = {m for _, m in x.f} & {ENGINE, LAMP, HULL}
            if lit:
                if k.near:
                    x = encastrer(k, x, arbre, max(p[i] for p in sommets for i in (0, 1)) * 2)
                if not (k.far and HULL in lit):
                    lueurs_de(k, x, k.by(1, 2, 5), k.by(1, 1.4, 2))
            elif not k.far:
                pose(k, x)
            else:
                # (De loin, un mât n'est plus qu'une baguette : sans elle la tête paraît tronquée.)
                for q_ in corps(x):
                    a, b = ([f(v[i] for v in q_.v) for i in range(3)] for f in (min, max))
                    if b[2] - a[2] > 8:
                        k.box(a[0], b[0], a[1], b[1], a[2], b[2], TRIM)


def neons(k, q):
    """Une ligne de lumière presque blanche au milieu des plus longues rainures (un fond sombre entre deux joues), sur un rail ;
    une par face, deux faces au plus ; elle s'arrête devant ce qui barre la rainure."""
    m = q["masse"]
    solides = [x for n, x in q.items() if n not in ("froides", "chaudes")]

    def libre(p, u, w):
        o = Vector(p.at(u, w, .05))
        return all(x.tree.ray_cast(o, p.n, 25)[0] is None for x in solides)

    def fond(p, u, w):
        """Jusqu'où les deux joues montent devant le fond."""
        d = 0
        while d < 14 and all(m.tree.ray_cast(Vector(p.at(u, w, d + .5)), p.e * s, p.u1 - p.u0 + 1)[0] is not None for s in (-1, 1)):
            d += .5
        return d
    lignes = []
    for p in m.flats(20, {TRIM}):
        large = p.u1 - p.u0
        if not 2 < large < 13 or p.g.z < .9:
            continue
        u = (p.u0 + p.u1) / 2
        for a, b in p.clear(u - .3, u + .3):
            debut = None
            for i in range(int(b - a) + 2):
                w = a + i
                ok = w < b and libre(p, u, w)
                if ok and debut is None:
                    debut = w
                elif not ok and debut is not None:
                    d = fond(p, u, (debut + w) / 2)
                    if w - debut > 45 and d >= 1.5:
                        lignes.append((w - debut, p, u, debut + 4, w - 5, large, d))
                    debut = None
    prises = []
    for l in sorted(lignes, key=lambda l: -l[0]):
        if len(prises) < 2 and all(l[1].n.dot(x[1].n) < .5 for x in prises):
            prises.append(l)
    # (Les petits écarts tirés au sort restent ceux d'avant : rien d'autre ne bouge dans le bâtiment.)
    ecarts = k.slack.getstate()
    for long, p, u, a, b, large, d in prises:
        o, e = min(d * .5, 3), max(.35, min(.8, large * .09)) * k.by(1, 1.15, 1.5)
        print(f"  neon: {long:.0f} m from {p.at(u, a)[2]:.0f} m up, groove {large:.1f} wide {d:.1f} deep, faces {p.n.x:.2f} {p.n.y:.2f}")
        for x, bas, haut, mat in ((e * .55, 0, o, TRIM), (e, o, o + e, ENGINE)):
            v = [p.at(u + s * x, w, c) for c in (bas, haut) for s, w in ((-1, a), (1, a), (1, b), (-1, b))]
            # (Des uv en mètres : `finish` refait celles des faces qui n'y ont pas d'étendue.)
            raw(k, v, [(c, mat, int(mat == ENGINE), coded(TUBE * 17 + 6, [(n if i == 0 else v[q][0] * .7 + v[q][1] * .7 + n * .3, v[q][2]) for n, q in zip((0, 1, 1, 0), c)]) if mat == ENGINE else None)
                       for i, c in enumerate(((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))])
        if k.far:
            continue
        # (Ce que le néon éclaire : le fond et les deux joues. uv : le chemin depuis le néon, en travers, et la hauteur ; code 7 le fond, 5 une joue.)
        h = large / 2 - .06
        for s in (-1, 1):
            for (x0, c0, s0), (x1, c1, s1), code in (((e * .6, .05, 0), (h, .05, h), 7), ((h, .05, -o), (h, d, d - o), 5)):
                for w0, w1, f0, f1 in ((a - 3.5, a, 14, 0), (a, b, 0, 0), (b, b + 4, 0, 14)):
                    pts = [(x0, c0, s0, w0, f0), (x1, c1, s1, w0, f0), (x1, c1, s1, w1, f1), (x0, c0, s0, w1, f1)]
                    pts = pts if s > 0 else pts[::-1]
                    raw(k, [p.at(u + s * x, w, c) for x, c, _, w, _ in pts], [((0, 1, 2, 3), ENGINE, 1, coded(TUBE * 17 + code, [(q + f, w) for _, _, q, w, f in pts]))])
    k.slack.setstate(ecarts)


def poser_seul(k, q, t, sol):
    """Une dalle du plancher, ou ce qui se pose dessus : sa forme est déjà taillée pour ce niveau."""
    if sol:
        masse(k, q["corps"], t)
        return
    pied, *autres = corps(q["corps"])
    with k.heap("body"):
        pose(k, pied, True)
    with laid(k), kept(k):
        for x in autres:
            pose(k, x, True)
        if "lueur" in q:
            lueurs_de(k, q["lueur"], 1, 1)
