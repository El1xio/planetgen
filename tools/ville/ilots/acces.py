"""Aucune terrasse sans accès : ce que le plan d'un îlot (plan.py) laisse hors d'atteinte reçoit une volée de marches, ou se met de plain-pied avec la
ruelle voisine. Seul le sol change, pas les bâtiments. Restent les cours fermées de tous côtés par des murs, où l'on ne voit pas de chemin à prendre.
python acces.py PLAN.pkl ... : ce qui reste inaccessible, en m2."""
import math
import pickle
import sys
import numpy as np
import sol
from plan import ALLEE, BAS, N, RUE, TERRE, coins
PAS, PENTE = 1.3, 2.0  # ce qu'on enjambe (STEP, walls.rs) ; ce que monte une volée par maille de 3 m


def sols(p, B):
    """{(x, y, rang) : (sol, plafond, genre)} de tout sol où aucun bâtiment n'est posé."""
    V = sol.vides(p)
    libre = lambda x, y, z: B[y, x, min(max(int((z + .01 - BAS) // 3), 0), 79)] < 0
    return {(x, y, k): c for y in range(N) for x in range(N) for k, c in enumerate(V[y][x]) if libre(x, y, c[0].min() + .3) and libre(x, y, c[0].max() + .3)}


def voisins(S, clos, c, ecart=PAS):
    (x, y, _), lo = c, S[c][0]
    for d in sol.DIRS:
        u, v = x + d[0], y + d[1]
        ferme = (y, x, d[1], d[0]) in clos or (v, u, -d[1], -d[0]) in clos
        (i, j), (a, b) = sol.ARETES[d], sol.VIS[d]
        for k in range(2):
            o = S.get((u, v, k))
            if o and not (ferme and "passage" in (S[c][2], o[2])) and max(abs(o[0][a] - lo[i]), abs(o[0][b] - lo[j])) <= ecart:
                yield (u, v, k), d


def atteints(S, clos, depart):
    vus, reste = set(depart), list(depart)
    while reste:
        for c, _ in voisins(S, clos, reste.pop()):
            if c not in vus:
                vus.add(c)
                reste.append(c)
    return vus


def morceaux(p, B):
    """Les sols, ceux qu'on atteint à pied depuis la rue, et les autres par morceaux, les plus grands d'abord."""
    S = sols(p, B)
    vus = atteints(S, p["clos"], [c for c, s in S.items() if s[2] == "rue"])
    reste, L = set(S) - vus, []
    while reste:
        q = atteints(S, p["clos"], [min(reste)])
        L.append(q)
        reste -= q
    return S, vus, sorted(L, key=lambda q: (-len(q), min(q)))


def tient(p, B, neuf):
    """Ces mailles {(x, y) : quatre coins} peuvent-elles avoir ce sol ? Rend le nouveau `dessus`, ou None."""
    Z = p["Z"].copy()
    for (x, y), z in neuf.items():
        Z[y, x] = z
        # (De quoi passer la tête sous ce qui surplombe.)
        a, b = int((min(z) + .31 - BAS) // 3), int((max(z) + 2.8 - BAS) // 3)
        if (B[y, x, max(a, 0):b + 1] >= 0).any() or p["CA"][y, x] == 1 and (p["ZA"][y, x] + p["HP"][y, x]).max() > min(z) - .5:
            return None
    dessus = p["dessus"].copy()
    for (x, y), z in neuf.items():
        v = slice(max(y - 3, 0), y + 4), slice(max(x - 3, 0), x + 4)
        dessus[v] = np.minimum(dessus[v], min(z))
    plaf = 3 * np.floor((dessus - 3 - BAS) / 3)
    for y, x in np.argwhere((dessus < p["dessus"]) & p["basse"] & (p["CA"] != 1)):
        k = np.nonzero(B[y, x, :max(int((p["dessus"][y, x] - 3 - BAS) // 3), 0)] >= 0)[0]
        sous = (p["ZA"][y, x].max() - BAS if p["CA"][y, x] == 2 else 0) + 4.5
        if plaf[y, x] < max(6, sous, 3 * k[-1] + 3 if len(k) else 0):
            return None
    return dessus


def volee(q, ou, d, z, t):
    """Une volée droite de `z`, au bord de la maille `ou`, à `t`, vers `d` : ses mailles, si elles sont du morceau et s'il reste un palier au bout."""
    n = math.ceil(abs(t - z) / PENTE)
    L = [(ou[0] + d[0] * k, ou[1] + d[1] * k) for k in range(n + 1)]
    if not all(c in q for c in L):
        return None
    return {c: coins(z + (t - z) * k / n, (t - z) / n, *d) for k, c in enumerate(L[:n])}


def faisables(p, B, T, c, z):
    """Faute de mieux : autour de la maille c, celles du morceau qui peuvent venir à cette hauteur."""
    vus, L = {c}, [c]
    while L:
        x, y = L.pop()
        for d in sol.DIRS:
            o = (x + d[0], y + d[1])
            if o in T and o not in vus and tient(p, B, {o: [z] * 4}) is not None:
                vus.add(o)
                L.append(o)
    return {m: [z] * 4 for m in vus}


def desservir(p, B):
    """Change p sur place. Rend (volées, mises de plain-pied)."""
    fait, perdus, avant = [0, 0], set(), None
    for _ in range(400):
        S, vus, L = morceaux(p, B)
        for q in L:
            if min(q) in perdus or not all(S[c][2] in ("terre", "allee") for c in q):
                continue
            T = {c[:2]: float(S[c][0].mean()) for c in q}
            essais = []
            for c in sorted(q):
                for o, d in voisins(S, p["clos"], c, 99):
                    if o not in vus or S[o][2] not in ("rue", "allee", "terre"):
                        continue
                    a, b = sol.VIS[d]
                    bord = [float(S[o][0][k]) for k in (a, b)]
                    z = sum(bord) / 2
                    if abs(bord[0] - bord[1]) > 1.6:
                        continue
                    essais.append((abs(T[c[:2]] - z), c[:2], (-d[0], -d[1]), z))
            essais.sort()
            plat = max(T.values()) - min(T.values()) < .1
            for volees in ((1, 0, 2) if plat and len(q) >= 9 else (0, 2)):
                for _h, c, d, z in essais:
                    neuf = volee(T, c, d, z, T[c]) if volees == 1 else {m: [z] * 4 for m in T} if not volees else faisables(p, B, T, c, z)
                    dessus = tient(p, B, neuf) if neuf else None
                    if dessus is None:
                        continue
                    for (x, y), zs in neuf.items():
                        p["Z"][y, x] = zs
                    p["dessus"] = dessus
                    fait[volees != 1] += 1
                    break
                else:
                    continue
                break
            else:
                perdus.add(min(q))
                continue
            break
        else:
            # (Ce qui a changé depuis a pu ouvrir un chemin aux autres.)
            if not perdus or avant == fait:
                return fait
            avant = list(fait)
            perdus.clear()
    raise SystemExit("acces : n'en finit pas")


def reste(p, B):
    """En m2 : ce qu'on voit d'une ruelle sans pouvoir y aller, et les cours fermées."""
    S, vus, L = morceaux(p, B)
    L = [q for q in L if all(S[c][2] != "bas" for c in q)]
    vu = [q for q in L if any(o in vus and S[o][2] in ("rue", "allee", "terre") for c in q for o, _ in voisins(S, p["clos"], c, 99))]
    return 9 * sum(map(len, vu)), 9 * sum(map(len, L)) - 9 * sum(map(len, vu)), 9 * sum(S[c][2] == "bas" for c in vus), 9 * sum(S[c][2] == "bas" for c in set(S) - vus)


if __name__ == "__main__":
    import formes
    sys.stdout.reconfigure(encoding="utf-8")
    M = formes.lire()
    for f in sys.argv[1:]:
        p = pickle.load(open(f, "rb"))
        print(f, "vu sans accès %d m2, cours fermées %d, ville basse atteinte %d, perdue %d" % reste(p, sol.bati(p, M)), flush=True)
