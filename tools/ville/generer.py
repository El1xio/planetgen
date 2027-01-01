"""Générateur de bâtiments des villes : python tools/ville/generer.py [sortes...|tout] [options]
Voir LISEZMOI.md. Ne refait que ce qui a changé, un bâtiment à la fois, sans peser sur le PC."""
import argparse
import ast
import glob
import hashlib
import json
import os
import shutil
import struct
import sys

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import menage
import paquets
import sans_vert
import silhouette
from sortes import ACIERS, SORTES, SUITES, TOURS, de

RACINE = os.path.dirname(os.path.dirname(ICI))
RESERVE = os.path.join(RACINE, "target", "ville")
DEFAUT = "faille"
PAQUETS = os.path.join(RACINE, "crates", "planetgen-render", "src", "assets")


def blender():
    dit = os.environ.get("BLENDER_EXE") or shutil.which("blender")
    if dit:
        return dit
    trouves = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender 5.*\blender.exe"))
    if not trouves:
        sys.exit("Blender 5 introuvable : l'installer, ou donner son chemin dans BLENDER_EXE.")
    return trouves[-1]


def table_des_styles():
    """(Lue sans l'importer : ses matières sont celles de l'atelier.) nom -> où elle est dite dans styles.py."""
    table = next(n.value for n in ast.parse(lire("styles.py")).body if isinstance(n, ast.Assign) and n.targets[0].id == "STYLES")
    return {c.value: (c, v) for c, v in zip(table.keys, table.values)}


def noms_des_styles():
    return list(table_des_styles())


def recettes_de(style, nom):
    """Le texte où est la recette : recettes_<style>.py si elle y est, ou _blocs.py, _tours.py, _quartiers.py, _gradins.py..., sinon celles de la ville."""
    for propre in (f"recettes_{style}{fin}.py" for fin in SUITES):
        if os.path.exists(os.path.join(ICI, propre)):
            texte = lire(propre)
            if any(isinstance(n, ast.FunctionDef) and n.name == nom for n in ast.parse(texte).body):
                return texte
    return lire("recettes.py")


def mot_emprunte(module, nom):
    """Un mot d'un autre fichier de recettes, ou de celui où ce fichier le prend lui-même."""
    source = lire(module + ".py")
    for n in ast.parse(source).body:
        if isinstance(n, ast.ImportFrom) and n.module.startswith("recettes"):
            for a in n.names:
                if (a.asname or a.name) == nom:
                    return mot_emprunte(n.module, a.name)
    return recettes_et_mots(source, nom)


def mots_empruntes(texte, recette):
    """Ce que la recette prend aux autres fichiers de recettes, par « from recettes... import »."""
    dits, out = {m.id for m in ast.walk(ast.parse(recette)) if isinstance(m, ast.Name)}, []
    for n in ast.parse(texte).body:
        if isinstance(n, ast.ImportFrom) and n.module.startswith("recettes"):
            out += [mot_emprunte(n.module, a.name) for a in sorted(n.names, key=lambda a: a.name) if (a.asname or a.name) in dits]
    return "\n".join(out)


def commande(travail):
    return [blender(), "--background", "--factory-startup", "-t", "6", "--python-exit-code", "1", "--python", os.path.join(ICI, "atelier.py"), "--", json.dumps(travail)]


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8") as f:
        return f.read()


def recettes_et_mots(texte, nom):
    """Une fonction et celles du même fichier qu'elle appelle."""
    toutes = {n.name: n for n in ast.parse(texte).body if isinstance(n, ast.FunctionDef)}
    vues, reste = [], [nom]
    while reste:
        n = reste.pop()
        if n in toutes and n not in vues:
            vues.append(n)
            reste += [m.id for m in ast.walk(toutes[n]) if isinstance(m, ast.Name)]
    return "\n".join(ast.get_source_segment(texte, toutes[n]) for n in sorted(vues))


def dit_du_style(style):
    """Ce que styles.py dit de celui-ci ; les autres n'y comptent pas."""
    texte, table = lire("styles.py"), table_des_styles()
    if style == DEFAUT:
        # (Le fichier tel qu'il était quand elle y était seule.)
        autres = {l for n, (c, v) in table.items() if n != style for l in range(c.lineno, v.end_lineno + 1)}
        return "".join(l for i, l in enumerate(texte.splitlines(True), 1) if i not in autres and "style_" not in l)
    v = table[style][1]
    if isinstance(v, ast.Attribute):
        # (La table d'une proposition est restée dans son fichier d'images.)
        ailleurs = lire(v.value.id + ".py")
        return next(ast.get_source_segment(ailleurs, n) for n in ast.parse(ailleurs).body if isinstance(n, ast.Assign) and n.targets[0].id == v.attr)
    return ast.get_source_segment(texte, v)


def empreinte(nom, graine, style):
    """Ce dont le résultat dépend : les outils communs, la recette elle-même, ses paramètres, la graine."""
    texte = recettes_de(style, nom)
    recette = recettes_et_mots(texte, nom)
    if not recette:
        sys.exit(f"Pas de recette « {nom} » pour le style {style}.")
    empruntes = mots_empruntes(texte, recette)
    recette += "\n" + empruntes if empruntes else ""
    if style != DEFAUT:
        # (Et les constantes de son fichier.)
        recette += "\n" + "\n".join(ast.get_source_segment(texte, n) for n in ast.parse(texte).body if isinstance(n, ast.Assign))
    # (De l'atelier, seulement ce qui écrit les maillages : pas les aperçus.)
    ecrit = recettes_et_mots(lire("assiette.py"), "encode")
    mots = "\n".join(recettes_et_mots(lire("grammaire.py"), m) for m in sorted({m.id for m in ast.walk(ast.parse(recette)) if isinstance(m, ast.Name)}))
    morceaux = [lire("kit.py"), lire("finish.py"), mots, ecrit, recette, style, dit_du_style(style), json.dumps(de(nom, style), sort_keys=True), str(graine)]
    if "peupler(" in recette:
        morceaux.append(lire("plancher_pied.py"))
    if sans_vert.touche(style, nom, recette):
        morceaux.append(lire("sans_vert.py"))
    # (Les formes taillées par sculta qu'elle lit, aux trois niveaux, et ce qui les pose : dans la recette même, forme("nom", ...).)
    formes = sorted({n.args[0].value for n in ast.walk(ast.parse(recette)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "forme" and isinstance(n.args[0], ast.Constant)})
    if formes:
        morceaux += [lire("sculta_pieces.py")] + [lire(os.path.join("sculta", f"{n}-{lod}.obj")) for n in formes for lod in range(3) if os.path.exists(os.path.join(ICI, "sculta", f"{n}-{lod}.obj"))]
    return hashlib.sha256("\0".join(m.replace("\r\n", "\n") for m in morceaux).encode()).hexdigest()[:16]


def fichier(nom, graine, style):
    return os.path.join(RESERVE, f"{nom}-{style}-{graine}-{empreinte(nom, graine, style)}.mesh")


def a_une_recette(style, nom):
    # (Ce qu'une des quatre autres villes d'acier n'a pas, le programme le prend à l'acier.)
    if style in ACIERS:
        return f"\ndef {nom}(" in lire(f"recettes_{style}.py")
    return any(isinstance(n, ast.FunctionDef) and n.name == nom for n in ast.parse(recettes_de(style, nom)).body)


def verifier():
    """Les tours de tous les paquets vont-elles du plus large au plus fin, et sont-elles les mêmes de loin ?"""
    mal = 0
    for style in noms_des_styles():
        serres = {struct.unpack_from("<2I", m): m for ms in paquets.lire(PAQUETS, style).values() for m in ms}
        faits = {(n, l & 255): m for (n, l), m in serres.items()}
        for nom, s in SORTES.items():
            if nom not in TOURS or (s["numero"], 0) not in faits:
                continue
            for r in silhouette.reproches(style not in ACIERS, [silhouette.profil(paquets.desserrer(faits[s["numero"], l]), s["large"], s["haut"]) for l in range(3)]):
                print(f"{style} {nom} : {r}")
                mal += 1
    print("Tout est en ordre." if not mal else f"{mal} reproches.")
    return mal


def paquet(graine, style):
    """Réunit les bâtiments déjà faits d'un style dans les fichiers que le programme embarque, un par famille."""
    os.makedirs(PAQUETS, exist_ok=True)
    # (Ce qui n'est plus dans la réserve reste comme il était dans les paquets.)
    faits, refaits = paquets.lire(PAQUETS, style), []
    for nom, sorte in SORTES.items():
        # (L'empreinte est longue à calculer : seulement pour ce qui peut être dans la réserve.)
        if not glob.glob(os.path.join(RESERVE, f"{nom}-{style}-{graine}-*.mesh")):
            continue
        f = fichier(nom, graine, style) if a_une_recette(style, nom) else ""
        if os.path.exists(f):
            with open(f, "rb") as g:
                faits[sorte["numero"]] = [paquets.serrer(m) for _, _, _, m in silhouette.maillages(b"VIL1" + struct.pack("<I", 3) + g.read())]
            refaits.append(nom)
    if not refaits:
        return
    changes = paquets.ecrire(PAQUETS, style, faits)
    print(f"{style} : {len(faits)} sortes, dont {len(refaits)} de la réserve ({', '.join(refaits)})")
    for nom in changes:
        print(f"  {nom} : {os.path.getsize(os.path.join(PAQUETS, nom)) / 2**20:.2f} Mo")
    if not changes:
        print("  aucun paquet ne change")


def main():
    # (Accents intacts dans un fichier ou un tuyau aussi.)
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description="Générateur de bâtiments des villes (dans Blender, sans fenêtre).")
    a.add_argument("sortes", nargs="*", help="sortes à faire, ou « tout » ; rien : la liste")
    a.add_argument("--graine", type=int, default=1, help="la même graine rend le même bâtiment (1)")
    a.add_argument("--style", default=DEFAUT, help="style d'architecture (styles.py) ; faille : celui de la ville")
    a.add_argument("--apercu", action="store_true", help="une petite planche PNG par bâtiment, dans target/ville")
    a.add_argument("--force", action="store_true", help="refaire même ce qui n'a pas changé")
    a.add_argument("--blend", action="store_true", help="garder aussi le fichier Blender, dans target/ville")
    a.add_argument("--sans-paquet", action="store_true", help="ne pas toucher aux paquets du programme (ville-<style>-<famille>.bin)")
    a.add_argument("--verifier", action="store_true", help="les tours des paquets : larges en bas, fines en haut, les mêmes de loin ?")
    o = a.parse_args()
    if o.verifier:
        sys.exit(1 if verifier() else 0)
    if not o.sortes:
        print("Sortes :", ", ".join(f"{n} ({s['large']} x {s['haut']} m)" for n, s in SORTES.items()))
        return
    noms = [n for n in SORTES if a_une_recette(o.style, n)] if "tout" in o.sortes else o.sortes
    for n in noms:
        if n not in SORTES:
            sys.exit(f"Sorte inconnue : {n}. Il y a : {', '.join(SORTES)}.")
    styles = noms_des_styles()
    if o.style not in styles:
        sys.exit(f"Style inconnu : {o.style}. Il y a : {', '.join(styles)}.")
    os.makedirs(RESERVE, exist_ok=True)
    rate = []
    for i, nom in enumerate(noms):
        f = fichier(nom, o.graine, o.style)
        souche = f[: -len(".mesh")]
        planche = souche + ".png"
        if os.path.exists(f) and not o.force and (not o.apercu or os.path.exists(planche)):
            print(f"[{i + 1}/{len(noms)}] {nom} : déjà fait")
            continue
        travail = dict(nom=nom, style=o.style, graine=o.graine, sortie=f, apercu=planche if o.apercu else None, blend=souche + ".blend" if o.blend else None)
        code = None
        while code is None:
            if not menage.deja_bride():
                menage.attendre_la_place()
            print(f"[{i + 1}/{len(noms)}] {nom}...", flush=True)
            code, secondes, pic = menage.lancer(commande(travail), souche + ".log")
            if code is None:
                print("  mémoire pleine : arrêté, je recommencerai quand il y aura de la place.")
        if code or not os.path.exists(f):
            rate.append(nom)
            print(f"  raté (code {code}), voir {souche}.log")
            continue
        for vieux in glob.glob(os.path.join(RESERVE, f"{nom}-{o.style}-{o.graine}-*")):
            if not vieux.startswith(souche):
                os.remove(vieux)
        print(f"  fait en {secondes:.0f} s, {pic:.0f} Mo au plus" + (f", planche {planche}" if o.apercu else ""))
    if not o.sans_paquet:
        paquet(o.graine, o.style)
    if rate:
        sys.exit(f"Ratés : {', '.join(rate)}")


if __name__ == "__main__":
    main()
