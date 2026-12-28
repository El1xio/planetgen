"""Pas d'espaces verts dans les villes : ce qui pousse est retiré des bâtiments après leur recette, sauf dans les parcs (eux ne
sont bâtis que si le réglage « Parcs et ceintures vertes » de la planète les demande) et dans le style utopie. Un arbre,
un buisson disparaît ; une pelouse, un toit planté devient un dallage. Bibliothèque standard seulement."""
import re
import sys

PARCS = ("parc", "parc2")
# Styles où les plantes sont des tubes numérotés (recettes_verre.py : LEAVES).
TUBES = {"verre": 15, "acier": 15}
# Ailleurs : les mots des recettes qui ne font que des plantes, et la matière de ces plantes.
MOTS = {
    "faille": ({"tree", "lump", "creeper"}, None),
    "consortium": ({"tree", "blob"}, None),
    "neon": ({"tree", "lump", "grove"}, None),
}
DITS = re.compile(r"LEAVES|\b(tree|lump|creeper|blob|grove|bed|garden|lawn|wood|bush|hedge|leafy|grows|mound|planted|shade_tree)\(")
DALLE = 34  # ROOF


def touche(style, nom, recette):
    """Cette recette a-t-elle des plantes à retirer ?"""
    return nom not in PARCS and (style in TUBES or style in MOTS) and bool(DITS.search(recette))


def _tas(k):
    listes = [h[n] for h in [k.heaps, *k.parts] for n in ("body", "cut", "add", "carve", "last")]
    return listes + ([k.laid] if getattr(k, "laid", None) else [])


def _aire(s, c):
    n = None
    for i in range(1, len(c) - 1):
        q = (s.v[c[i]] - s.v[c[0]]).cross(s.v[c[i + 1]] - s.v[c[0]])
        n = q if n is None else n + q
    return n.length if n is not None else 0.0


def guetter(k, style, nom):
    """Avant la recette : retient ce que posent les mots de plantes."""
    k.plantes = set()
    if style not in MOTS or nom in PARCS:
        return
    mots, poser = MOTS[style][0], k.put

    def put(v, f):
        poser(v, f)
        q = sys._getframe(1)
        while q:
            if q.f_code.co_name in mots:
                k.plantes.update(id(p) for p in k.heaps[k.into][-1].v)
                k.gardes = getattr(k, "gardes", []) + [k.heaps[k.into][-1].v]  # (leurs adresses restent à eux)
                return
            q = q.f_back
    k.put = put


def tailler(k, style, nom):
    """Après la recette."""
    if nom in PARCS or (style not in TUBES and style not in MOTS):
        return
    code = TUBES.get(style)
    otes = daller = 0
    for tas in _tas(k):
        for s in tas[:]:
            if code is None:
                verts = [c for c, *_ in s.f if all(id(s.v[i]) in k.plantes for i in c)]
            else:
                verts = [c for c, m, g, uv in s.f if m == 42 and uv and round(uv[0][0] / 1000) == code]
            if not verts:
                continue
            haut = max(p[2] for p in s.v) - min(p[2] for p in s.v)
            large = max(max(p[i] for p in s.v) - min(p[i] for p in s.v) for i in (0, 1))
            part = sum(_aire(s, c) for c in verts) / max(sum(_aire(s, c) for c, *_ in s.f), 1e-6)
            if code is None:
                if part > 0.4:
                    tas.remove(s)
                    otes += 1
                continue
            plat = haut < 0.30 * large or large > 18
            if part > 0.4 and not plat:
                tas.remove(s)
                otes += 1
            else:
                mis = {id(c) for c in verts}
                s.f = [(c, DALLE, 0, None) if id(c) in mis else (c, m, g, uv) for c, m, g, uv in s.f]
                daller += 1
    if otes or daller:
        print("  sans vert :", otes, "plantes ôtées,", daller, "pelouses dallées", flush=True)
