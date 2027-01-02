"""Les trois statues de la déesse Malitia (malitia/*.sculta et leur kit) aux trois niveaux que lisent les recettes :
    python tools/ville/sculta/statues.py [sentinelle ...]
écrit plancher/statue_<nom>-0.obj (telle quelle), -1 et -2 (allégées), et dit les mesures à reporter dans sortes.py et `natural` (flora_city.rs).
Elles sont sculptées à 1,75 m ; ici `TAILLE` fois plus grandes, le programme les remet à l'échelle de chaque lieu."""
import glob
import os
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
from faire import ICI, ecrire, lire_glb, outil

TAILLE = 8
# Ce qui change dans le kit, de loin en loin : (ce qu'il dit, à mi-distance, au loin).
ALLEGE = [
    ("circle2d(0.545,segs=32)", "circle2d(0.545,segs=16)", "circle2d(0.56,segs=10)"),
    ("circle2d(0.47,segs=32)", "circle2d(0.47,segs=16)", "circle2d(0.43,segs=10)"),
    # Les rayons ondulés en trois pas au lieu de six, puis droits, deux fois moins nombreux et plus larges.
    ("for i in range(6)] + [_pt(a, g*_ond(1), 1)]", "for i in [0,2,4]] + [_pt(a, g*_ond(1), 1)]", None),
    ("for i in range(1,7)]", "for i in [2,4,6]]", None),
    ("for k in range(32)]", None, "for k in range(0,32,2)]"),
    ("_o(k,e) for k", None, "_d(k,e) for k"),
    ("(_d(k,e) if k%2==0 else _o(k,e))", None, "_d(k,e)"),
    ("_droit(2*pi*k/32,0.052)", None, "_droit(2*pi*k/32,0.085)"),
    ("| cut(union([cyl(4,40,segs=8,axis=y)]+[_e8(k) for k in range(8)]) | move(0,0,60.5))", None, ""),
    ("(0,1425)],segs=12)", "(0,1425)],segs=6)", "(0,1425)],segs=4)"),
]
GARDE = (1, .62, .24)


def evalue(texte):
    with tempfile.TemporaryDirectory() as d:
        glb = os.path.join(d, "x.glb")
        r = subprocess.run([outil(), "eval", "--scene", "--strict", "--no-fs", "--out", glb, "-"], input=texte, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            # (Une pièce que l'allègement retourne ou ouvre reste comme elle est.)
            rate = re.search(r"on '(\w+)'", r.stdout + r.stderr)
            ligne = rate and re.search(rf"^{rate[1]} = {rate[1]} \| decimate.*\n", texte, re.M)
            if not ligne:
                sys.exit(r.stdout + r.stderr)
            return evalue(texte.replace(ligne[0], ""))
        return lire_glb(glb)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    with open(os.path.join(ICI, "malitia", "kit.sculta"), encoding="utf-8") as f:
        kit = f.read()
    for source in sorted(glob.glob(os.path.join(ICI, "malitia", "*.sculta"))):
        nom = os.path.basename(source)[:-7]
        if nom == "kit" or sys.argv[1:] and nom not in sys.argv[1:]:
            continue
        with open(source, encoding="utf-8") as f:
            statue = f.read()
        pieces, dit = None, []
        for lod in range(3):
            k = kit
            for mots in ALLEGE:
                assert mots[0] in kit, mots[0]
                if lod and mots[lod] is not None:
                    k = k.replace(mots[0], mots[lod])
            # (La couronne et la lance sont allégées par le kit, le reste ici.)
            fin = "".join(f"{p} = {p} | decimate({GARDE[lod]}) | flat()\n" for p in pieces if p not in ("couronne", "lance", "socle")) if lod else ""
            q = evalue(k + "\n" + statue + "\n" + fin)
            pieces = pieces or list(q)
            q = {n: [("ENGINE" if m.startswith("or") else "TRIM", [tuple(tuple(c * TAILLE for c in p) for p in t) for t in tris]) for m, tris in morceaux] for n, morceaux in q.items()}
            if not lod:
                v = [p for ms in q.values() for _, tris in ms for t in tris for p in t]
                large, haut = 2 * max(max(abs(p[0]), abs(p[1])) for p in v) + .2, max(p[2] for p in v) + .05
            dit.append(ecrire(os.path.join(ICI, "plancher", f"statue_{nom}-{lod}.obj"), q))
        print(f'    ("{nom}", {large:.1f}, {haut:.1f}),  # {dit}')


if __name__ == "__main__":
    main()
