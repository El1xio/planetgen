"""Générateur des matières des villes : python tools/ville/matieres/matieres.py [matières...|tout] [options]
Chacune est un panneau modelé en vraies mesures dans Blender, moulé par Cycles, puis vieilli. Ne refait que ce qui
a changé, une à la fois, sans peser sur le PC. Voir LISEZMOI.md."""
import argparse
import glob
import hashlib
import json
import os
import struct
import sys

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.dirname(ICI)]
import menage
from dessins import CASES, MATIERES
from generer import RACINE, blender, recettes_et_mots

GRAINS = ("pierre", "beton", "metal")
RESERVE = os.path.join(RACINE, "target", "ville", "matieres")
PAQUET = os.path.join(RACINE, "crates", "planetgen-render", "src", "assets", "matieres.bin")


def lire(nom):
    with open(os.path.join(ICI, nom), encoding="utf-8") as f:
        return f.read().replace("\r\n", "\n")


def empreinte(*morceaux):
    return hashlib.sha256("\0".join(str(m) for m in morceaux).encode()).hexdigest()[:12]


def paquet(gardees):
    """Réunit les matières gardées en un fichier que le programme embarque ; les autres, il les dessine lui-même."""
    corps = []
    # (Les trois grains, vus de près, sous les numéros 100 à 102 : une seule image chacun.)
    for i, nom in enumerate(GRAINS if "grains" in gardees else ()):
        with open(os.path.join(RESERVE, f"grains_{nom}.png"), "rb") as f:
            corps.append(struct.pack("<III", 100 + i, os.path.getsize(f.name), 0) + f.read())
    for nom in [g for g in gardees if g != "grains"]:
        voies = []
        for s in ("_a.png", "_b.png"):
            with open(os.path.join(RESERVE, nom + s), "rb") as f:
                voies.append(f.read())
        corps.append(struct.pack("<III", MATIERES[nom][0], len(voies[0]), len(voies[1])) + voies[0] + voies[1])
    with open(PAQUET + ".tmp", "wb") as f:
        f.write(b"MAT1" + struct.pack("<I", len(corps)) + b"".join(corps))
    os.replace(PAQUET + ".tmp", PAQUET)
    print(f"matieres.bin : {', '.join(gardees)}, {os.path.getsize(PAQUET) / 2**20:.2f} Mo")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description="Générateur des matières des villes (dans Blender, sans fenêtre).")
    a.add_argument("matieres", nargs="*", help="matières à faire, ou « tout » ; rien : la liste")
    a.add_argument("--graine", type=int, default=1, help="la même graine rend la même matière (1)")
    a.add_argument("--essai", action="store_true", help="moulage rapide, pour juger le dessin")
    a.add_argument("--apercu", action="store_true", help="une planche PNG, dans target/ville/matieres")
    a.add_argument("--anciens", help="dossier des images de city_looks.rs (CITY_OUT), à mettre en regard")
    a.add_argument("--force", action="store_true", help="refaire même sans changement")
    a.add_argument("--ranger", action="store_true", help="réunir ces matières dans matieres.bin, que le programme embarque")
    o = a.parse_args()
    if not o.matieres:
        print("Matières : grains (vus de près, 2 m),", ", ".join(f"{n} (couche {m[0]}, {m[1]:.0f} m)" for n, m in MATIERES.items()))
        return
    noms = ["grains", *MATIERES] if "tout" in o.matieres else o.matieres
    os.makedirs(RESERVE, exist_ok=True)
    rates = []
    for nom in noms:
        if nom not in MATIERES and nom != "grains":
            sys.exit(f"Matière inconnue : {nom}. Il y a : {', '.join(MATIERES)}.")
        couche, side, sky, samples = MATIERES.get(nom, (100, 2.0, (0, 0, 1), 1))
        samples = 8 if o.essai else samples
        forme = empreinte(lire("pieces.py"), recettes_et_mots(lire("dessins.py"), nom), "" if nom == "grains" else lire("carreau.py"), side, sky, samples, o.graine)
        moule = os.path.join(RESERVE, f"{nom}-{o.graine}-{forme}.npz")
        sortie = os.path.join(RESERVE, nom)
        temoin = sortie + ".txt"
        fait = empreinte(forme, lire("patine.py"), lire("apercu.py") if o.apercu else "")
        if not o.force and os.path.exists(temoin) and open(temoin).read() == fait:
            print(f"{nom} : déjà fait")
        else:
            travail = dict(nom=nom, side=side, sky=sky, samples=samples, graine=o.graine, moule=moule, case=CASES.get(nom), sortie=sortie, apercu=sortie + "_planche" if o.apercu else None)
            vieux = glob.glob(os.path.join(o.anciens, f"{30 + couche}_*_raw.png")) if o.anciens else []
            travail["ancien"] = vieux[0] if vieux else None
            code = None
            while code is None:
                if not menage.deja_bride():
                    menage.attendre_la_place()
                print(f"{nom}...", flush=True)
                cmd = [blender(), "--background", "--factory-startup", "-t", "6", "--python-exit-code", "1", "--python", os.path.join(ICI, "carreau.py"), "--", json.dumps(travail)]
                code, secondes, pic = menage.lancer(cmd, sortie + ".log")
            with open(sortie + ".log", encoding="utf-8", errors="replace") as f:
                dit = [l.strip() for l in f if l.startswith(("tone", "cast", "Error", "rain")) or "Error:" in l or " faces" in l]
            print("  " + "\n  ".join(dit))
            if code:
                rates.append(nom)
                print(f"  raté (code {code}), voir {sortie}.log")
                continue
            for f in glob.glob(os.path.join(RESERVE, f"{nom}-{o.graine}-*.npz")):
                if f != moule:
                    os.remove(f)
            with open(temoin, "w") as f:
                f.write(fait)
            print(f"  fait en {secondes:.0f} s, {pic:.0f} Mo au plus, {sum(os.path.getsize(sortie + s) for s in ([f'_{g}.png' for g in GRAINS] if nom == 'grains' else ('_a.png', '_b.png'))) / 2**20:.2f} Mo de fichiers")
    if rates:
        sys.exit(f"Ratées : {', '.join(rates)}")
    if o.ranger:
        paquet(noms)


if __name__ == "__main__":
    main()
