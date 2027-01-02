"""Refait les formes que lit sculta_pieces.py, à partir des sources .sculta de ce dossier :
    python tools/ville/sculta/faire.py [tour19 ...] [--vue DOSSIER]
Les objets des boutiques (etals.py) sont dans boutiques/, un seul niveau : `mat` y donne une matière de etals.py et sa couleur, et le fait passer tel quel,
mat("bois", color=(.3, .15, .07)). Le devant regarde -y, le pied est à z = 0.

Il faut sculta (https://github.com/wrong-nebula/sculta, essayé en 0.6.0), dans SCULTA_EXE, le PATH ou ~/Tools/sculta/bin.
Le générateur, lui, n'en a pas besoin : les formes sont livrées avec lui.

Une source décrit les trois niveaux : `lod` (0 près, 1 moyen, 2 loin) et `by(a, b, c)` lui sont donnés. Ses pièces portent le
nom de leur matière dans kit.py, mat("PIERS") ; ce que coupe un outil prend la matière de l'outil. L'OBJ de sculta perd les
matières des faces : on passe donc par son GLB, relu ici, et l'on écrit un OBJ au millimètre, sans normales ni uv."""
import argparse
import glob
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
ENTETE = "lod = {0}\ndef by(a, b, c) = a if lod == 0 else (b if lod == 1 else c)\n"


def outil():
    chez = os.path.join(os.path.expanduser("~"), "Tools", "sculta", "bin", "sculta.exe")
    dit = os.environ.get("SCULTA_EXE") or shutil.which("sculta") or (chez if os.path.exists(chez) else None)
    return dit or sys.exit("sculta introuvable : donner son chemin dans SCULTA_EXE.")


def lire_glb(chemin, couleurs=False):
    """nom de la pièce -> [(matière, triangles en points (x, y, z), z vers le haut)]"""
    with open(chemin, "rb") as f:
        b = f.read()
    n = struct.unpack_from("<I", b, 12)[0]
    j, bin_ = json.loads(b[20:20 + n]), b[28 + n:]

    def lus(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        c, t = {"SCALAR": 1, "VEC3": 3}[a["type"]], {5121: "B", 5123: "H", 5125: "I", 5126: "f"}[a["componentType"]]
        d = struct.unpack_from(f"<{a['count'] * c}{t}", bin_, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return list(zip(*[iter(d)] * c)) if c > 1 else list(d)
    out = {}
    for q in j["nodes"]:
        if "mesh" not in q:
            continue
        if "matrix" in q or min(q.get("scale", (1,))) <= 0:
            sys.exit(f"{q['name']} : pièce déplacée par une matrice ou en miroir, à poser autrement (pas de inst).")
        # (Deux pièces pareilles n'ont qu'un maillage : chacune l'a tourné et posé par son nœud.)
        dx, dy, dz = q.get("translation", (0, 0, 0))
        (a, b, c, w), (sx, sy, sz) = q.get("rotation", (0, 0, 0, 1)), q.get("scale", (1, 1, 1))

        def tourne(x, y, z):
            x, y, z = x * sx, y * sy, z * sz
            tx, ty, tz = 2 * (b * z - c * y), 2 * (c * x - a * z), 2 * (a * y - b * x)
            return x + w * tx + b * tz - c * ty, y + w * ty + c * tx - a * tz, z + w * tz + a * ty - b * tx
        for p in j["meshes"][q["mesh"]]["primitives"]:
            v, i = [(x + dx, -(z + dz), y + dy) for x, y, z in (tourne(*t) for t in lus(p["attributes"]["POSITION"]))], lus(p["indices"])
            m = j["materials"][p["material"]]
            nom = m["name"] + (":" + ",".join(f"{x:.3f}" for x in m.get("pbrMetallicRoughness", {}).get("baseColorFactor", (1, 1, 1))[:3]) if couleurs else "")
            out.setdefault(q["name"], []).append((nom, [tuple(v[e] for e in i[a:a + 3]) for a in range(0, len(i), 3)]))
    return out


def ecrire(chemin, pieces):
    places, faces, n = {}, [], 0
    for nom, morceaux in pieces.items():
        faces.append(f"o {nom}")
        ici = {}  # (Chaque pièce a ses points : deux qui se touchent restent deux.)
        for matiere, tris in morceaux:
            faces.append(f"usemtl {matiere}")
            for t in tris:
                c = [ici.setdefault(tuple(round(x, 3) + 0.0 for x in p), len(places) + len(ici) + 1) for p in t]
                if len(set(c)) == 3:
                    faces.append("f {} {} {}".format(*c))
                    n += 1
        places.update({(nom, p): i for p, i in ici.items()})
    with open(chemin, "w", encoding="ascii", newline="\n") as f:
        f.write("# sculta/faire.py\n" + "".join("v {:.3f} {:.3f} {:.3f}\n".format(*p) for _, p in places) + "\n".join(faces) + "\n")
    return n


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("noms", nargs="*")
    a.add_argument("--vue", help="dossier où mettre l'aperçu de sculta de chaque forme, niveau près")
    o = a.parse_args()
    for source in sorted(glob.glob(os.path.join(ICI, "*.sculta")) + glob.glob(os.path.join(ICI, "boutiques", "*.sculta")) + (glob.glob(os.path.join(ICI, "plancher", "*.sculta")) if o.noms else [])):
        nom, seul = os.path.basename(source)[:-7], "boutiques" in source
        if o.noms and nom not in o.noms:
            continue
        with open(source, encoding="utf-8") as f:
            texte = f.read()
        for lod in range(1 if seul else 3):
            with tempfile.TemporaryDirectory() as d:
                t, glb = time.time(), os.path.join(d, "x.glb")
                cmd = [outil(), "eval", "--scene", "--strict", "--no-fs", "--out", glb] + (["--render", os.path.join(o.vue, nom + ".png"), "--size", "900"] if o.vue and not lod else []) + ["-"]
                r = subprocess.run(cmd, input=ENTETE.format(lod) + texte, capture_output=True, text=True, encoding="utf-8")
                if r.returncode:
                    sys.exit(f"{nom}, niveau {lod} :\n{r.stdout}{r.stderr}")
                t = time.time() - t
                vers = source[:-7] + ("" if seul else f"-{lod}") + ".obj"
                n = ecrire(vers, lire_glb(glb, seul))
            print(f"{nom} {lod} : {n} triangles, {os.path.getsize(vers) / 1024:.0f} Ko, {t * 1000:.0f} ms")
            if not lod:
                print("  " + "\n  ".join(l for l in r.stdout.splitlines() if l.startswith("- ")))


if __name__ == "__main__":
    main()
