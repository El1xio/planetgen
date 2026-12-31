"""Ce qui est commun aux quatre autres villes d'acier (recettes_monolithes, _articulees, _bastions, _falaises.py) : leurs
bâtiments sont des formes de sculta d'un seul tenant, déjà à la taille de leur sorte, avec peu de pièces posées dessus."""
import bpy
import silhouette
from kit import ENGINE, HULL, LAMP, ROOF, TRIM, UNDER
from plancher_pied import pied
from recettes_neon import TUBE, coded, laid
from recettes_acier import RED, kept
from recettes_verre import raw
from sculta_pieces import Piece, masse, pose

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


def garder(k, q, t):
    """Comme `batir`, mais ses grandes pièces sombres (une claie, une tête) restent de loin aussi : sans elles il serait tronqué."""
    batir(k, q, t)
    if k.far:
        with laid(k), kept(k):
            for n, x in q.items():
                if n != "masse" and not {m for _, m in x.f} & {ENGINE, LAMP, HULL}:
                    pose(k, x)


def lueurs_de(k, x, part, plus):
    """Des vitres et des étages allumés, deux triangles chacun : de plus loin il y en a moins, plus grandes, pour autant de lumière."""
    code = {ENGINE: OWN, LAMP: WARM, HULL: RED}
    f, v, coin, par = [], [], {}, []
    for c, m in x.f:
        # (Une vitre : deux triangles qui ont des coins en commun ; deux vitres n'en ont pas.)
        q = next((coin[j] for j in c if j in coin), None)
        if q is None:
            q = []
            par.append(q)
        q.append((c, m))
        coin.update({j: q for j in c})
    for q in par[::part]:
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
    if k.near:
        # (Une maison en deux morceaux : chacun a son rez-de-chaussée creusé.)
        for x in [x for x in autres if min(v.z for v in x.v) < .1]:
            autres.remove(x)
            masse(k, x, t)
    pied(k, q["masse"], t, t > 190)
    with laid(k), kept(k):
        for x in autres:
            pose(k, x, True)
        for n, x in q.items():
            if n == "masse":
                continue
            lit = {m for _, m in x.f} & {ENGINE, LAMP, HULL}
            if lit:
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
