"""Ce que toute tour doit tenir, quel que soit son style : large en bas, plus fine en haut (jamais l'inverse),
et la même de loin que de près. Bibliothèque standard seulement : l'atelier s'en sert, et
« python tools/ville/generer.py --verifier » le demande aux paquets déjà faits."""
import math
import struct

TRANCHES = 60
VUES = [(math.cos(math.pi * k / 6), math.sin(math.pi * k / 6)) for k in range(6)]
# De combien une tour peut s'élargir au-dessus de ce qu'elle a eu de plus fin : corniches et balcons, pas de tête.
EVASE = 1.12
# Part de la largeur de près que gardent les maillages de loin.
RESTE = (0.80, 0.62)


def largeurs(points, triangles, haut):
    """La largeur (moyenne de six vues) à chaque tranche de hauteur ; points : (x, y, z), z vers le haut, en mètres."""
    lo, hi = [[1e9] * TRANCHES for _ in VUES], [[-1e9] * TRANCHES for _ in VUES]
    pas = haut / TRANCHES
    for t in triangles:
        q = [points[i] for i in t]
        z0, z1 = min(p[2] for p in q), max(p[2] for p in q)
        for n in range(max(0, math.ceil(z0 / pas - 0.5)), min(TRANCHES - 1, math.floor(z1 / pas - 0.5)) + 1):
            z = (n + 0.5) * pas
            for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[0])):
                if (a[2] < z) != (b[2] < z):
                    s = (z - a[2]) / (b[2] - a[2])
                    x, y = a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s
                    for k, (c, d) in enumerate(VUES):
                        e = x * c + y * d
                        lo[k][n], hi[k][n] = min(lo[k][n], e), max(hi[k][n], e)
    return [sum(max(hi[k][n] - lo[k][n], 0.0) for k in range(len(VUES))) / len(VUES) for n in range(TRANCHES)]


def evasement(w):
    """(De combien elle s'élargit au plus, à quelle part de sa hauteur.) Un collier ou un étranglement de moins
    d'un vingtième de la hauteur ne compte pas."""
    def fenetre(v, f):
        return [f(v[max(0, i - 1): i + 2]) for i in range(len(v))]
    w = fenetre(fenetre(w, min), max)  # sans les colliers
    w = fenetre(fenetre(w, max), min)  # sans les étranglements
    pire, ou, fin = 1.0, 0.0, max(w[0], 1e-3)
    for i, x in enumerate(w):
        # (Les flèches et les mâts, très fins, ont leurs nœuds.)
        if x > fin * pire and x - fin > 0.06 * max(w):
            pire, ou = x / fin, (i + 0.5) / len(w)
        if x > 0:
            fin = min(fin, x)
    return pire, ou


def reste(pres, loin):
    """(La plus petite part de sa largeur qu'elle garde de loin, à quelle hauteur), là où elle est large et sous sa cime."""
    pire, ou = 1.0, 0.0
    for i, (a, b) in enumerate(zip(pres, loin)):
        proche = max(loin[max(0, i - 1): i + 2])
        if i < 0.9 * len(pres) and a > 0.22 * max(pres) and proche / a < pire:
            pire, ou = proche / a, (i + 0.5) / len(pres)
    return pire, ou


def reproches(tour, profils):
    """Ce qui ne va pas, en clair ; profils : largeurs de près, à mi-distance, de loin."""
    out = []
    if tour:
        n, z = evasement(profils[0])
        if n > EVASE:
            out.append(f"s'élargit vers le haut (x {n:.2f} à {100 * z:.0f} % de sa hauteur) : une tour va du plus large, en bas, au plus fin")
    for nom, part, w in zip(("à mi-distance", "de loin"), RESTE, profils[1:]):
        n, z = reste(profils[0], w)
        if n < part:
            out.append(f"{nom}, ne garde que {100 * n:.0f} % de sa largeur à {100 * z:.0f} % de sa hauteur")
    return out


def maillages(octets):
    """Ceux d'un paquet : (numéro, niveau, style, octets tels que l'atelier les écrit), même s'il est serré (paquets.py)."""
    if octets[:4] == b"VIL2":
        import paquets
        for m in paquets.morceaux(octets):
            numero, niveau = struct.unpack_from("<2I", m)
            yield numero, niveau & 255, niveau >> 8, paquets.desserrer(m)
        return
    at = 8
    for _ in range(struct.unpack_from("<I", octets, 4)[0]):
        if at + 32 > len(octets):
            return
        numero, niveau, coins, indices = struct.unpack_from("<4I", octets, at)
        fin = at + 32 + coins * 14 + indices * (2 if coins < 65536 else 4)
        fin += -(fin - at) % 4
        yield numero, niveau & 255, niveau >> 8, octets[at:fin]
        at = fin


def profil(maillage, large, haut):
    coins, indices = struct.unpack_from("<2I", maillage, 8)
    p = [struct.unpack_from("<3H", maillage, 32 + 14 * i) for i in range(coins)]
    p = [((x - 32768) / 65536 * large, (z - 32768) / 65536 * large, (y - 16384) / 40960 * haut) for x, y, z in p]
    i = struct.unpack_from(f"<{indices}{'H' if coins < 65536 else 'I'}", maillage, 32 + 14 * coins)
    return largeurs(p, list(zip(i[::3], i[1::3], i[2::3])), haut)
