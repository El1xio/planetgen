"""Refait les îlots de la ville plancher : python tools/ville/ilots/faire.py [0 1 ...] ; sans numéro, tous.
Plans dans target/ville/ilots (PLANS ; un fichier supprimé est tiré de nouveau), puis Blender, puis le paquet ville-plancher-ilots.bin.
--essai DOSSIER : n'écrit le paquet que là (le programme le lit avec PLANETGEN_VILLE=DOSSIER)."""
import os, struct, subprocess, sys
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, ".."))
import generer
from paquets import serrer
from silhouette import maillages
COMBIEN, PREMIER = 12, 135  # CityForm::Isle1 (flora_city.rs)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    vers = generer.PAQUETS
    if "--essai" in a:
        vers = a.pop(a.index("--essai") + 1)
        a.remove("--essai")
    d = os.environ.get("PLANS") or os.path.join(generer.RESERVE, "ilots")
    lesquels = [int(x) for x in a] or list(range(COMBIEN))
    subprocess.run([sys.executable, ICI + "/faire_plans.py", d, *map(str, lesquels)], check=True)
    for g in lesquels:
        r = subprocess.run([generer.blender(), "--background", "--factory-startup", "--python", ICI + "/atelier_ilot.py", "--", f"{d}/plan-{g}.pkl", f"{d}/ilot-{g}.mesh", str(PREMIER + g)], capture_output=True, text=True, encoding="utf-8", errors="replace")
        print(f"îlot {g}\n" + "\n".join(l for l in r.stdout.splitlines() if l[:2] == "  " or "Error" in l), flush=True)
        if r.returncode:
            sys.exit(r.stdout[-3000:] + r.stderr[-2000:])
    faits = []
    for g in range(COMBIEN):
        f = f"{d}/ilot-{g}.mesh"
        if os.path.exists(f):
            with open(f, "rb") as h:
                faits += [serrer(m) for _, _, _, m in maillages(b"VIL1" + struct.pack("<I", 3) + h.read())]
    sortie = os.path.join(vers, "ville-plancher-ilots.bin")
    with open(sortie, "wb") as h:
        h.write(b"VIL2" + struct.pack("<I", len(faits)) + b"".join(faits))
    print(f"{len(faits) // 3} îlots, {os.path.getsize(sortie) / 2**20:.1f} Mo")


if __name__ == "__main__":
    main()
