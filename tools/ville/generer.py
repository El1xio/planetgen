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
from sortes import SORTES

RACINE = os.path.dirname(os.path.dirname(ICI))
RESERVE = os.path.join(RACINE, "target", "ville")
DEFAUT = "faille"
PAQUET = os.path.join(RACINE, "crates", "planetgen-render", "src", "assets", "ville.bin")


def blender():
    dit = os.environ.get("BLENDER_EXE") or shutil.which("blender")
    if dit:
        return dit
    trouves = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender 5.*\blender.exe"))
    if not trouves:
        sys.exit("Blender 5 introuvable : l'installer, ou donner son chemin dans BLENDER_EXE.")
    return trouves[-1]


def noms_des_styles():
    """(Lus sans les importer : leurs matières sont celles de l'atelier.)"""
    table = next(n.value for n in ast.parse(lire("styles.py")).body if isinstance(n, ast.Assign) and n.targets[0].id == "STYLES")
    return [c.value for c in table.keys]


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


def styles_et_table(style):
    """Ce que la table des styles donne à celui-ci ; les lignes des autres (style_<nom>.py) n'y comptent pas."""
    commun = "".join(l for l in lire("styles.py").splitlines(True) if "style_" not in l)
    propre = f"style_{style}.py"
    return commun + (lire(propre) if os.path.exists(os.path.join(ICI, propre)) else "")


def empreinte(nom, graine, style):
    """Ce dont le résultat dépend : les outils communs, la recette elle-même, ses paramètres, la graine."""
    texte = lire("recettes.py")
    recette = recettes_et_mots(texte, nom)
    if not recette:
        sys.exit(f"Pas de recette « {nom} » dans recettes.py.")
    # (De l'atelier, seulement ce qui écrit les maillages : pas les aperçus.)
    ecrit = recettes_et_mots(lire("atelier.py"), "encode")
    mots = "\n".join(recettes_et_mots(lire("grammaire.py"), m) for m in sorted({m.id for m in ast.walk(ast.parse(recette)) if isinstance(m, ast.Name)}))
    morceaux = [lire("kit.py"), lire("finish.py"), mots, ecrit, recette, style, styles_et_table(style), json.dumps(SORTES[nom], sort_keys=True), str(graine)]
    return hashlib.sha256("\0".join(m.replace("\r\n", "\n") for m in morceaux).encode()).hexdigest()[:16]


def fichier(nom, graine, style):
    return os.path.join(RESERVE, f"{nom}-{style}-{graine}-{empreinte(nom, graine, style)}.mesh")


def paquet(graine, styles):
    """Réunit les bâtiments déjà faits en un fichier que le programme embarque."""
    corps, compte, noms = [], 0, []
    for style in styles:
        for nom in SORTES:
            f = fichier(nom, graine, style)
            if os.path.exists(f):
                with open(f, "rb") as g:
                    corps.append(g.read())
                compte += 3
                noms.append(nom if style == DEFAUT else f"{nom} ({style})")
    if not corps:
        return
    os.makedirs(os.path.dirname(PAQUET), exist_ok=True)
    with open(PAQUET + ".tmp", "wb") as g:
        g.write(b"VIL1" + struct.pack("<I", compte) + b"".join(corps))
    os.replace(PAQUET + ".tmp", PAQUET)
    print(f"ville.bin : {len(noms)} sortes ({', '.join(noms)}), {os.path.getsize(PAQUET) / 2**20:.2f} Mo")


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
    a.add_argument("--sans-paquet", action="store_true", help="ne pas toucher à ville.bin")
    o = a.parse_args()
    if not o.sortes:
        print("Sortes :", ", ".join(f"{n} ({s['large']} x {s['haut']} m)" for n, s in SORTES.items()))
        return
    noms = list(SORTES) if "tout" in o.sortes else o.sortes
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
        paquet(o.graine, styles)
    if rate:
        sys.exit(f"Ratés : {', '.join(rate)}")


if __name__ == "__main__":
    main()
