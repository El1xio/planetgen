"""Tire les plans des îlots (sans Blender) : python faire_plans.py DOSSIER 0 1 2 ... ; un fichier par îlot, qui n'est pas refait s'il est là."""
import os, pickle, sys
from concurrent.futures import ProcessPoolExecutor
import formes, plan


def un(a):
    d, g = a
    f = f"{d}/plan-{g}.pkl"
    if not os.path.exists(f):
        p = plan.ilot(g, formes.lire())
        pickle.dump({k: v for k, v in p.items() if k != "R"}, open(f, "wb"))
    p = pickle.load(open(f, "rb"))
    return f"îlot {g} : {len(p['poses'])} + {len(p['bas'])} bâtiments, plein {p['rempli']:.2f}, {len(p['descentes'])} descentes"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(sys.argv[1], exist_ok=True)
    with ProcessPoolExecutor(5) as e:
        for r in e.map(un, [(sys.argv[1], int(g)) for g in sys.argv[2:]]):
            print(r, flush=True)
