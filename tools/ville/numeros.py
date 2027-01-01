"""Les numéros peints de l'écuménopole à plancher : où chaque bâtiment peut porter le sien, et les lettres.
    python tools/ville/numeros.py (Python ordinaire, avec numpy et Pillow)
À refaire quand un bâtiment du plancher change. Écrit assets/plancher-numeros.png, 1024 x 1024, que lit `numbered` (ground_city_marks.wgsl) :
- en haut, les lettres « Octogone » en cases de 128 (A à Z, 0 à 9), chacune un champ de distances : rouge, au pochoir ; vert, pleine ;
- à partir de la ligne 640, une ligne par sorte : jusqu'à PLACES places de quatre points, de deux nombres de 16 bits chacun :
  milieu x, hauteur ; milieu z, cap de la normale ; largeur, hauteur de la place ; pente, sens du texte (1 couché, 2 debout) et seize fois le nombre de places.
  Puis un point : combien le bâtiment est plus haut que large, au-dessus de son pied, sur 16.
- à partir de la ligne 800, les îlots (`ilots/`), côte à côte : 80 x 80 mailles de 3 m vues du dessus, chacune jusqu'à quatre bâtiments dont le numéro passe là
  (son rang + 1) ; à partir de la ligne 880, une ligne par îlot : la place de chacun, en quatre points comme ci-dessus, hauteurs comptées du bas de la boîte.
  Les plans viennent de target/ville/ilots (PLANS, comme ilots/faire.py). `ISLE_HOUSES` (floored.rs) est ce que ce programme dit à la fin.
Une place est un rectangle nu : un seul plan, ni fenêtre, ni rainure, rien devant à moins de 30 m, au-dessus de la rue."""
import math
import os
import pickle
import random
import re
import struct
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import generer
import paquets

SRC = os.path.join(ICI, "..", "..", "crates", "planetgen-render", "src")
COTE, CASE, TABLE, PLACES = 1024, 128, 640, 8
GRILLES, ILOTS = 800, 880
SUITE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
# Les mètres du pied qui gardent leur hauteur (SETTLED, town.rs).
PIED = 9.0
VITRES = (41, 42)
# Largeur d'une place pour sa hauteur : une ligne, deux lignes, une ligne debout.
FORMES = ((4.9, 1), (2.3, 1), (4.9, 2))

# ---------------------------------------------------------------- les lettres : des traits sur une grille de 4 x 6, y vers le bas
G = {
    "A": [[(0, 6), (0, 1), (1, 0), (3, 0), (4, 1), (4, 6)], [(0, 3.7), (4, 3.7)]],
    "B": [[(0, 0), (3, 0), (4, 1), (4, 2), (3.1, 2.9), (0, 2.9)], [(3.1, 2.9), (4, 3.8), (4, 5), (3, 6), (0, 6)], [(0, 0), (0, 6)]],
    "C": [[(4, 1.9), (4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 4.1)]],
    "D": [[(0, 0), (2.7, 0), (4, 1.3), (4, 4.7), (2.7, 6), (0, 6)], [(0, 0), (0, 6)]],
    "E": [[(4, 0), (0, 0)], [(0, 0), (0, 6)], [(0, 6), (4, 6)], [(0, 2.9), (3.3, 2.9)]],
    "F": [[(4, 0), (0, 0)], [(0, 0), (0, 6)], [(0, 3), (3.3, 3)]],
    "G": [[(4, 1.9), (4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.2)], [(4, 3.2), (2.3, 3.2)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(.9, 0), (3.1, 0)], [(.9, 6), (3.1, 6)]],
    "J": [[(4, 0), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.2)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (4, 1), (2, 3), (0, 3)], [(2, 3), (4, 5), (4, 6)]],
    "L": [[(0, 0), (0, 6)], [(0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 2.4), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "P": [[(0, 6), (0, 0)], [(0, 0), (3, 0), (4, 1), (4, 2.5), (3, 3.5), (0, 3.5)]],
    "Q": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)], [(2.6, 4.4), (4, 5.8)]],
    "R": [[(0, 6), (0, 0)], [(0, 0), (3, 0), (4, 1), (4, 2.3), (3, 3.3), (0, 3.3)], [(2.3, 3.3), (4, 5), (4, 6)]],
    "S": [[(4, 1.9), (4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (.9, 2.9), (3.1, 2.9), (4, 3.8), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.1)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (0, 3.6), (2, 6), (4, 3.6), (4, 0)]],
    "W": [[(0, 0), (0, 6), (2, 3.6), (4, 6), (4, 0)]],
    "X": [[(0, 0), (0, 1), (4, 5), (4, 6)], [(4, 0), (4, 1), (0, 5), (0, 6)]],
    "Y": [[(0, 0), (0, 1.4), (2, 3.4), (4, 1.4), (4, 0)], [(2, 3.4), (2, 6)]],
    "Z": [[(0, 0), (4, 0)], [(4, 0), (4, 1.2), (0, 4.8), (0, 6)], [(0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1), (1, 0)]],
    "1": [[(.9, 1.5), (2.4, 0)], [(2.4, 0), (2.4, 6)]],
    "2": [[(0, 1.9), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2.2), (0, 5.2), (0, 6)], [(0, 6), (4, 6)]],
    "3": [[(0, 1.9), (0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3.1, 2.9), (1.4, 2.9)], [(3.1, 2.9), (4, 3.8), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.1)]],
    "4": [[(2.4, 0), (0, 3.4), (0, 4.4)], [(0, 4.4), (4.3, 4.4)], [(3, 2.4), (3, 6)]],
    "5": [[(4, 0), (0, 0)], [(0, 0), (0, 2.6)], [(0, 2.6), (3, 2.6), (4, 3.6), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4.3)]],
    "6": [[(3.8, 1), (2.9, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5), (4, 3.7), (3, 2.7), (0, 2.7)]],
    "7": [[(0, 0), (4, 0)], [(4, 0), (4, 1.4), (1.5, 4.3), (1.5, 6)]],
    "8": [[(1, 0), (3, 0), (4, 1), (4, 2), (3.1, 2.9), (.9, 2.9), (0, 2), (0, 1), (1, 0)], [(3.1, 2.9), (4, 3.8), (4, 5), (3, 6), (1, 6), (0, 5), (0, 3.8), (.9, 2.9)]],
    "9": [[(.2, 5), (1.1, 6), (3, 6), (4, 5), (4, 1), (3, 0), (1, 0), (0, 1), (0, 2.3), (1, 3.3), (4, 3.3)]],
}
# Les ponts du pochoir : x, y0, y1.
PONTS = {k: [(2, -1, 7)] for k in "ABCDEGHOPQS0569" + "8"}
PONTS.update({"3": [(2, -1, 1), (2, 5, 7)], "R": [(1.6, -1, 7)], "Z": [(2, -1, .9), (2, 5.2, 7)], "2": [(2, -1, .9), (2, 5.2, 7)], "F": [(1.5, -1, 7)],
              "4": [(1.5, 3.5, 5.3)], "T": [(1.1, -1, .9), (2.9, -1, .9)], "7": [(2.2, -1, .9)], "L": [(1.5, 5, 7)]})
# Une capitale a 96 points de haut dans sa case, au milieu ; le champ va de -PORTEE à PORTEE points.
CAPITALE, PORTEE, FIN = 96, 12, 4


def lettre(c, gras, pochoir):
    """Son champ de distances, 128 x 128, 0,5 au bord, plus dedans."""
    u = CAPITALE * FIN / (6 + gras)
    ux, w, n = u * (.95 if pochoir else 1), gras * u / 2, CASE * FIN
    x0, y0 = (n - 4 * ux) / 2, (n - 6 * u) / 2
    im = Image.new("L", (n, n))
    d = ImageDraw.Draw(im)
    for tr in G[c]:
        q = [[x0 + x * ux, y0 + y * u] for x, y in tr]
        # (Un jambage va jusqu'au pied de la ligne, comme les barres.)
        for i, j in ((0, 1), (-1, -2)):
            if tr[i][1] in (0, 6) and tr[i][0] == tr[j][0]:
                q[i][1] += w if tr[i][1] else -w
        for (a, b), (x, y) in zip(q, q[1:]):
            h = math.hypot(x - a, y - b) or 1
            nx, ny = -(y - b) / h * w, (x - a) / h * w
            d.polygon([(a + nx, b + ny), (x + nx, y + ny), (x - nx, y - ny), (a - nx, b - ny)], fill=255)
        for i, (x, y) in enumerate(tr):
            a, b = x0 + x * ux, y0 + y * u
            bout = i in (0, len(tr) - 1) and tr[0] != tr[-1]
            if bout and sum(tr[i] in (t[0], t[-1]) for t in G[c]) > 1:
                d.rectangle([a - w, b - w, a + w, b + w], fill=255)
            elif not bout:
                k = w * math.tan(math.pi / 8)
                d.polygon([(a - k, b - w), (a + k, b - w), (a + w, b - k), (a + w, b + k), (a + k, b + w), (a - k, b + w), (a - w, b + k), (a - w, b - k)], fill=255)
    if pochoir:
        for x, a, b in PONTS.get(c, []):
            d.rectangle([x0 + x * ux - .17 * u, y0 + a * u, x0 + x * ux + .17 * u, y0 + b * u], fill=0)
    plein = np.asarray(im) > 127
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    by, bx = np.nonzero(bord)
    out = np.zeros((CASE, CASE))
    m = (np.arange(CASE) + .5) * FIN
    for j, y in enumerate(m):
        loin = np.sqrt(((m[:, None] - bx[None]) ** 2 + (y - by[None]) ** 2).min(1))
        out[j] = loin * np.where(plein[int(y), m.astype(int)], 1, -1)
    return np.clip(.5 + out / FIN / PORTEE / 2, 0, 1)


# ---------------------------------------------------------------- les places
def maisons():
    """numéro -> nom, côté de sa boîte, hauteur, maillage de près (HOUSES dans floored.rs)."""
    with open(os.path.join(SRC, "town", "plan", "floored.rs"), encoding="utf-8") as f:
        lus = re.findall(r'House \{ kind: (\d+), name: "([^"]+)", class: Class::\w+, wide: ([\d.]+), deep: ([\d.]+), tall: ([\d.]+)', f.read())
    faits = paquets.lire(os.path.join(SRC, "assets"), "plancher")
    return {int(k): (n, max(float(w), float(d)) + 6.4, float(h), paquets.desserrer(faits[int(k)][0])) for k, n, w, d, h in lus}


def triangles(m, large, haut):
    coins, indices = struct.unpack_from("<2I", m, 8)
    a = np.frombuffer(m, np.uint8, coins * 14, 32).reshape(coins, 14)
    q = a[:, :10].copy().view("<u2").astype(float)
    i = np.frombuffer(m, "<u2" if coins < 65536 else "<u4", indices, 32 + coins * 14).astype(int).reshape(-1, 3)
    p = np.stack([(q[:, 0] - 32768) / 65536 * large, (q[:, 1] - 16384) / 40960 * haut, (q[:, 2] - 32768) / 65536 * large], 1)
    t, sorte = p[i], a[:, 12].astype(int)[i[:, 0]]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    aire = np.linalg.norm(n, axis=1) / 2
    bons = (aire > 1e-4) & (t[:, :, 1].max(1) > .5)
    return t[bons], sorte[bons], (n / np.maximum(2 * aire, 1e-9)[:, None])[bons], aire[bons]


def axes(n):
    """Vers la droite du texte et vers son haut, sur un plan."""
    if n[1] > .98:
        c = math.atan2(n[2], n[0]) if abs(n[0]) + abs(n[2]) > .02 else 0
        v = np.array([math.cos(c), 0, math.sin(c)])
    else:
        v = np.array([0, 1, 0]) - n * n[1]
        v /= np.linalg.norm(v)
    return np.cross(v, n), v


def plans(t, sorte, n, aire):
    """Les plans nus les plus grands : (normale, distance, triangles)."""
    nus = np.nonzero(~np.isin(sorte, VITRES) & ((np.abs(n[:, 1]) < .5) | (n[:, 1] > .98)) & (aire > .05))[0]
    d = (n * t[:, 0]).sum(1)
    par = {}
    for i in nus:
        par.setdefault((*np.round(n[i] * 25).astype(int), round(d[i] / .2)), []).append(i)
    grands = sorted(par.values(), key=lambda q: -aire[q].sum())[:45]
    return [(n[q[0]] / np.linalg.norm(n[q[0]]), d[q[0]], q) for q in grands if aire[q].sum() > 9]


def trouver(t, sorte, n, aire, haut, siens=slice(None), pied=PIED + 1, recul=30):
    """Les places possibles sur les faces `siens`, bien notées d'abord ; rien devant à moins de `recul` mètres."""
    trouves, a_lui = [], np.zeros(len(t), bool)
    a_lui[siens] = True
    for normale, dist, _ in plans(t[siens], sorte[siens], n[siens], aire[siens]):
        u, v = axes(normale)
        pu, pv, pd = t @ u, t @ v, t @ normale - dist
        dans = (np.abs(pd).max(1) < .12) & (n @ normale > .97) & a_lui
        if not dans.any():
            continue
        u0, v0, u1, v1 = pu[dans].min(), pv[dans].min(), pu[dans].max(), pv[dans].max()
        pas = max(.2, max(u1 - u0, v1 - v0) / 900)
        taille = (int((u1 - u0) / pas) + 3, int((v1 - v0) / pas) + 3)
        nu, pris = Image.new("1", taille), Image.new("1", taille, 0)
        dn, dp = ImageDraw.Draw(nu), ImageDraw.Draw(pris)
        devant = (pd.max(1) > .12) & (pd.min(1) < recul) & (pd.max(1) > 0)
        vitre = np.isin(sorte, VITRES) & (np.abs(pd).max(1) < .5)
        dedans = (pu.max(1) > u0) & (pu.min(1) < u1) & (pv.max(1) > v0) & (pv.min(1) < v1)
        for i in np.nonzero(dedans & (dans | devant | vitre))[0]:
            pts = [((pu[i, k] - u0) / pas + 1, (pv[i, k] - v0) / pas + 1) for k in range(3)]
            (dn if dans[i] and not vitre[i] else dp).polygon(pts, fill=1, outline=1)
        libre = np.asarray(nu) & ~np.asarray(pris)
        # (Un peu d'air autour.)
        r = 2 * max(1, int(.4 / pas)) + 1
        libre = np.pad(np.asarray(Image.fromarray((libre * 255).astype("uint8")).filter(ImageFilter.MinFilter(r))) > 0, 1)[1:-1, 1:-1]
        libre[[0, -1]] = False
        libre[:, [0, -1]] = False
        bas = (np.arange(taille[1]) * pas + v0) * v[1] + (normale * dist)[1]
        if normale[1] < .9:
            libre[bas < pied] = False
        elif dist < pied:
            continue
        s = np.pad(libre.astype(np.int32).cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        for forme, sens in FORMES:
            h = 34.0
            while h > 1.3:
                w, k = h * forme, h
                if sens == 2:
                    w, k = k, w
                a, b = int(w / pas), int(k / pas)
                if a + 1 < taille[0] and b + 1 < taille[1] and min(a, b) > 2:
                    plein = s[b:, a:] - s[:-b, a:] - s[b:, :-a] + s[:-b, :-a] == a * b
                    y, x = np.nonzero(plein)
                    if len(y):
                        # Le plus haut, mais pas toujours au ras du sommet ; au milieu de ce qui est libre sur cette ligne.
                        for part in ((.93, .5) if normale[1] < .9 else (.5,)):
                            ligne = np.unique(y)[int((len(np.unique(y)) - 1) * part)]
                            xs = x[y == ligne]
                            x1 = xs[len(xs) // 2]
                            c = u * (u0 + (x1 - 1 + a / 2) * pas) + v * (v0 + (ligne - 1 + b / 2) * pas) + normale * dist
                            trouves.append(dict(c=c, n=normale, u=u, v=v, w=w, k=k, h=h, sens=sens, forme=forme))
                        break
                h *= .88
    # Les mieux placées : grandes et hautes, sur des murs différents ; et deux toits au plus, s'il en est d'assez nus.
    for p in trouves:
        p["note"] = min(p["h"], 20) ** .7 * (.25 + .75 * min(p["c"][1] / haut / .6, 1)) * (.8 if p["forme"] < 3 or p["sens"] == 2 else 1)
    trouves.sort(key=lambda p: -p["note"])
    return trouves


def places(t, sorte, n, aire, large, haut):
    trouves = trouver(t, sorte, n, aire, haut)

    def choisir(parmi, combien, moins):
        gardes = []
        for p in parmi:
            if len(gardes) == combien or gardes and p["note"] < moins * gardes[0]["note"] or len(gardes) > 3 and p["c"][1] < .38 * haut:
                break
            meme = [g for g in gardes if g["n"] @ p["n"] > .95]
            if len(meme) < 3 and all(np.linalg.norm(g["c"] - p["c"]) > .6 * max(p["w"], p["k"]) for g in meme):
                gardes.append(p)
        return gardes
    toits = choisir([p for p in trouves if p["n"][1] > .9 and p["h"] > 5 and p["sens"] == 1], 2, .6)
    return choisir([p for p in trouves if p["n"][1] < .9], PLACES - len(toits), .42) + toits


def range_(p, large, haut, combien, pied=PIED):
    """Une place, en huit nombres de 0 à 1 : parts de la boîte du bâtiment, comme il est étiré."""
    mur = p["n"][1] < .9
    droit = large if not mur else haut - pied
    return [p["c"][0] / large + .5, (p["c"][1] - pied) / (haut - pied), p["c"][2] / large + .5, math.atan2(p["v"][2] if not mur else p["n"][2], p["v"][0] if not mur else p["n"][0]) / math.tau % 1,
            p["w"] / large / 2, p["k"] / droit / 2, p["n"][1] * .5 + .5, (p["sens"] + 16 * combien) / 65535]


def ranger(img, y, x, mots):
    """Les huit nombres d'une place, dans quatre points."""
    n = np.round(np.clip(mots, 0, 1) * 65535).astype(int).reshape(4, 2)
    img[y, x:x + 4] = np.stack([n[:, 0] >> 8, n[:, 0] & 255, n[:, 1] >> 8, n[:, 1] & 255], 1)


# ---------------------------------------------------------------- les îlots : une centaine de bâtiments d'un seul tenant, une place à chacun
def ilots(img):
    sys.path.insert(0, os.path.join(ICI, "ilots"))
    import formes
    import sol
    from ilots.faire import COMBIEN, PREMIER
    cote, sous, haut = 240.0, 90.0, 240.0  # comme dans ilots/atelier_ilot.py
    d = os.environ.get("PLANS") or os.path.join(generer.RESERVE, "ilots")
    subprocess.run([sys.executable, os.path.join(ICI, "ilots", "faire_plans.py"), d, *map(str, range(COMBIEN))], check=True, stdout=subprocess.DEVNULL)
    with open(os.path.join(SRC, "assets", "ville-plancher-ilots.bin"), "rb") as f:
        pres = {k: m for m in paquets.morceaux(f.read()) for k, lod in [struct.unpack_from("<2I", m)] if lod & 255 == 0}
    M, combien = formes.lire(), []
    for g in range(COMBIEN):
        with open(f"{d}/plan-{g}.pkl", "rb") as f:
            p = pickle.load(f)
        B, S = sol.bati(p, M), sol.solide(sol.vides(p))
        # (Coupés aux mailles de 3 m, ce que cache un voisin n'y est plus.)
        t, m, b, _ = sol.batiments(p, M, B, S, 3, False)
        t = (t - (cote / 2, cote / 2, -sous))[:, :, [0, 2, 1]] * (1, 1, -1)
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        aire = np.linalg.norm(n, axis=1) / 2
        n /= np.maximum(2 * aire, 1e-9)[:, None]
        tout, sorte, nt, at = triangles(paquets.desserrer(pres[PREMIER + g]), cote, haut)
        bas, sommet = tout.min(1), tout.max(1)
        plein = (B >= 0) | S
        grille, faits, sans = img[GRILLES:GRILLES + 80, g * 80:g * 80 + 80], 0, []
        for k in range(len(p["poses"]) + len(p["bas"])):
            lui = np.nonzero((b == k) & (aire > 1e-4))[0]
            if not len(lui):
                continue  # (Rien n'en paraît.)
            lo, hi = t[lui].min((0, 1)), t[lui].max((0, 1))
            pres_ = ((sommet > lo - 5) & (bas < hi + 5)).all(1)
            T = np.concatenate([t[lui], tout[pres_]]), np.concatenate([m[lui], sorte[pres_]]), np.concatenate([n[lui], nt[pres_]]), np.concatenate([aire[lui], at[pres_]])
            for pied, recul in ((7, 4), (4, 2.5), (2.5, 1.5)):
                q = trouver(*T, haut, slice(len(lui)), lo[1] + pied, recul)
                if q:
                    break
            for c in q:
                # Ce qu'on voit de loin vaut mieux : du vide devant, jusqu'à 24 m ; un toit ne vaut que grand.
                o = (c["c"] + c["n"] * np.arange(1.5, 25, 1.5)[:, None]) * (1, 1, -1) + (cote / 2, -sous - sol.BAS, cote / 2)
                o = np.floor(o / 3).astype(int)
                dans = ((o >= 0) & (o < 80)).all(1)
                o = np.clip(o, 0, 79)
                mur = plein[o[:, 2], o[:, 0], o[:, 1]] & dans
                c["note"] *= (.3 + .7 * (np.argmax(mur) if mur.any() else 16) / 16) * (.8 if c["n"][1] > .9 else 1) * (c["n"][1] < .9 or c["h"] > 5 or .3)
            q.sort(key=lambda c: -c["note"])
            bons = [c for c in q if c["note"] > .7 * q[0]["note"]]
            random.Random(g * 1000 + k).shuffle(bons)
            for c in bons + q:
                i, j = np.meshgrid(np.linspace(-.5, .5, int(c["w"] * 2) + 2), np.linspace(-.5, .5, int(c["k"] * 2) + 2))
                u, v = (c["u"], c["v"])
                xz = (c["c"] + i.ravel()[:, None] * c["w"] * u + j.ravel()[:, None] * c["k"] * v)[:, [0, 2]]
                xz = np.concatenate([xz + e for e in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))])
                x, z = np.unique(np.clip(np.floor((xz + cote / 2) / 3).astype(int), 0, 79), axis=0).T
                if (grille[z, x, 3] == 0).all():
                    for y_, x_ in zip(z, x):
                        grille[y_, x_, np.argmin(grille[y_, x_] > 0)] = faits + 1
                    ranger(img, ILOTS + g, faits * 4, range_(c, cote, haut, 1, 0))
                    faits += 1
                    break
            else:
                sans.append((p["poses"] + p["bas"])[k][0])
        combien.append(faits)
        print(f"îlot {g} : {faits} numéros" + (f", sans place : {', '.join(sans)}" if sans else ""), flush=True)
    print("ISLE_HOUSES :", combien)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    img = np.zeros((COTE, COTE, 4), np.uint8)
    for i, c in enumerate(SUITE):
        y, x = i // 8 * CASE, i % 8 * CASE
        img[y:y + CASE, x:x + CASE, 0] = np.round(lettre(c, 1.3, True) * 255)
        img[y:y + CASE, x:x + CASE, 1] = np.round(lettre(c, 1.25, False) * 255)
    sans = []
    for k, (nom, large, haut, m) in maisons().items():
        q = places(*triangles(m, large, haut), large, haut)
        print(f"{k:3} {nom:20} {large:5.0f} x {haut:4.0f} m : " + ", ".join(f"{'toit' if p['n'][1] > .9 else 'mur'} {p['h']:.1f} à {p['c'][1] / haut * 100:.0f} %{' debout' if p['sens'] == 2 else ''}" for p in q))
        if not q:
            sans.append(nom)
        for j, p in enumerate(q):
            ranger(img, TABLE + k, j * 4, range_(p, large, haut, len(q)))
        r = round((haut - PIED) / large / 16 * 65535)
        img[TABLE + k, PLACES * 4, :2] = r >> 8, r & 255
    ilots(img)
    Image.fromarray(img).save(os.path.join(SRC, "assets", "plancher-numeros.png"), optimize=True)
    if sans:
        sys.exit("Sans place : " + ", ".join(sans))


if __name__ == "__main__":
    main()
