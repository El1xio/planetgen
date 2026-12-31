"""Les matières du style « acier » : brutalisme de science-fiction. De très grandes surfaces nues, froides, d'un seul ton, et
quelques traits justes : un joint d'un cheveu, une saignée, une plaque à pans coupés, une fente de lumière. Rien d'autre.

La règle de toutes : au bord d'une case la tôle est au nu du mur (z = 0), sans joint. Le programme redistribue les cases dans
n'importe quel ordre : un joint à leur bord dessinerait une grille sur toute la ville. Pas de vis, pas de trappes semées,
pas un ton par tôle. Mêmes noms, mêmes couches et mêmes cases que dessins.py ; la dalle (35) reste celle de tous."""
from dessins import OUT, UP
from pieces import DARK, GLASS, STEEL, Panel

NU = dict(kind=STEEL, tone=0.0, part=0.5)  # (une seule pièce, un seul ton)
CHEVEU = 0.045


# ---------------------------------------------------------------- mots

def tole(p, x0, x1, y0, y1, traits=(), z=0.0):
    """Une tôle d'un seul tenant où l'on creuse : (de, à, bas, haut, profondeur) pour chaque trait, chacun dans la tôle."""
    xs = sorted({x0, x1, *(v for t in traits for v in t[:2])})
    ys = sorted({y0, y1, *(v for t in traits for v in t[2:4])})
    for c, d in zip(ys, ys[1:]):
        de, creux = xs[0], None
        for a, b in [*zip(xs, xs[1:]), (x1, None)]:
            ici = None if b is None else max((t[4] for t in traits if t[0] <= a and b <= t[1] and t[2] <= c and d <= t[3]), default=0.0)
            if ici != creux:
                if creux is not None:
                    p.box(de, a, c, d, -1.3, z - creux, 0.0, **NU)
                de, creux = a, ici


def debout(x, y0, y1, w=CHEVEU, creux=0.05):
    return (x - w / 2, x + w / 2, y0, y1, creux)


def couche(y, x0, x1, w=CHEVEU, creux=0.05):
    return (x0, x1, y - w / 2, y + w / 2, creux)


def pans(p, x0, x1, y0, y1, c, z, b=0.03):
    """Une plaque à pans coupés, posée sur la tôle."""
    p.prism([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)], -0.2, z, b, **NU)


def fente(p, x0, x1, y0, y1, creux=0.30):
    """Ce qu'on voit au fond d'une fente : des vitres basses, par tronçons de quelques mètres (à creuser aussi dans la tôle)."""
    x = x0
    while x < x1 - 0.01:
        b = min(x + p.r.choice((0.8, 1.6, 1.6, 2.4)), x1)
        b = x1 if x1 - b < 0.5 else b
        p.box(x + 0.03, b - 0.03, y0 + 0.03, y1 - 0.03, -1.0, -creux, 0.0, GLASS)
        x = b
    return (x0, x1, y0, y1, creux + 0.02)


# ---------------------------------------------------------------- 30 : les grands montants

def piliers(side, seed):
    """Trois cases de 8 m qui montent d'un trait : une saignée, un pilastre plat, une tôle nue à peine jointée."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    tole(p, 0, 8, 0, side, [(5.4, 5.9, 0, side, 0.34), debout(2.4, 0, side)])
    tole(p, 8, 16, 0, side, [debout(10.6, 0, side), debout(13.4, 0, side)])
    p.run(10.9, 13.1, -0.2, 0.20, 0.03, STEEL, True, tone=0.0, part=0.5)
    tole(p, 16, 24, 0, side, [debout(21.2, 0, side), couche(17.9, 16.8, 21.2)])
    return p


# ---------------------------------------------------------------- 31 : le bordé

def plaques(side, seed):
    """Seize cases de 8 m : dix nues ou presque ; ailleurs un tracé en équerre, une plaque en creux ou en relief, une fente."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    genres = ["nu", "joint", "nu", "equerre", "nu", "creux", "nu", "joint", "nu", "relief", "nu", "fente", "joint", "nu", "equerre", "nu"]
    for k, genre in enumerate(genres):
        x, y = 8.0 * (k % 4), 8.0 * (k // 4)
        t = []
        if genre == "joint":
            t = [debout(x + (2.7 if k % 8 == 1 else 5.3), y, y + 8)]
        elif genre == "equerre":
            # (Un trait qui descend, tourne et s'arrête : les nervures des façades.)
            u, v = (x + 2.0, x + 6.4) if k == 3 else (x + 6.0, x + 1.8)
            t = [(u - 0.06, u + 0.06, y + 2.4, y + 7.2, 0.10), (min(u, v) - 0.06, max(u, v) + 0.06, y + 2.28, y + 2.40, 0.10), (v - 0.06, v + 0.06, y + 0.8, y + 2.4, 0.10)]
        elif genre == "creux":
            t = [(x + 2.2, x + 5.0, y + 0.9, y + 6.9, 0.16)]
        elif genre == "fente":
            t = [fente(p, x + 1.2, x + 6.8, y + 4.6, y + 5.05), couche(y + 4.2, x + 1.2, x + 6.8)]
        tole(p, x, x + 8, y, y + 8, t)
        if genre == "relief":
            p.box(x + 3.0, x + 5.6, y + 1.2, y + 7.0, -0.2, 0.14, 0.03, **NU)
    return p


# ---------------------------------------------------------------- 32 : les grandes feuilles

def pierre(side, seed):
    """Huit cases de 8 sur 16 m : la surface la plus calme de la ville. Des joints d'un cheveu, jamais deux fois au même endroit."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    for k in range(8):
        x, y = 8.0 * (k % 4), 16.0 * (k // 4)
        t = {0: [debout(x + 4.0, y, y + 16)], 2: [debout(x + 2.0, y, y + 16), debout(x + 6.0, y, y + 9.5), couche(y + 9.5, x + 2.0, x + 6.0)],
             5: [couche(y + 5.0, x + 1.0, x + 7.0), debout(x + 1.0, y + 5.0, y + 16)], 7: [debout(x + 5.4, y, y + 16)]}.get(k, [])
        tole(p, x, x + 8, y, y + 16, t)
    return p


# ---------------------------------------------------------------- 33 : les fentes

def bandeaux(side, seed):
    """Six étages : trois sont fendus d'un bout à l'autre par une ligne de vitres basses ; les autres pleins, une plaque à pans coupés
    dans l'un d'eux."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    for f in range(6):
        y = 4.0 * f
        for k in range(3):
            x = 8.0 * k
            t = []
            if f in (0, 2, 4):
                t = [fente(p, x, x + 8, y + 1.7, y + (2.10, 0, 2.25, 0, 2.0)[f])]
            elif k == 1:
                t = [debout(x + 4.0, y, y + 4)]
            tole(p, x, x + 8, y, y + 4, t)
            if f == 3:
                pans(p, x + 0.5, x + 7.5, y + 0.45, y + 3.55, 0.9, 0.09)
    return p


# ---------------------------------------------------------------- 34 : les terrasses

def toits(side, seed):
    """Neuf cases de 16 m : de grands ponts nus ; de longs traits parallèles, une dalle basse, une tranchée, un évent."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    genres = ["nu", "traits", "dalle", "traits", "nu", "tranchee", "traits", "nu", "event"]
    for k, genre in enumerate(genres):
        x, y = 16.0 * (k % 3), 16.0 * (k // 3)
        t = []
        if genre == "traits":
            t = [couche(y + v, x, x + 16, w, c) for v, w, c in {1: ((3.0, 0.08, 0.08), (4.0, 0.08, 0.08), (12.0, 0.08, 0.08)), 3: ((6.0, 0.30, 0.20), (9.0, 0.08, 0.08)), 6: ((4.0, 0.08, 0.08), (12.0, 0.30, 0.20))}[k]]
        elif genre == "tranchee":
            t = [(x + 1.5, x + 14.5, y + 6.6, y + 8.2, 0.42)]
        elif genre == "nu" and k:
            t = [couche(y + 4.0, x, x + 16, 0.08, 0.08)]
        tole(p, x, x + 16, y, y + 16, t)
        if genre == "dalle":
            pans(p, x + 2.0, x + 13.5, y + 3.0, y + 11.0, 1.6, 0.34, 0.06)
        elif genre == "tranchee":
            p.pipe([(x + 1.5, y + 7.1, -0.22), (x + 14.5, y + 7.1, -0.22)], 0.16, STEEL, caps=False, tone=0.0, part=0.5)
        elif genre == "event":
            p.box(x + 9.0, x + 12.0, y + 5.0, y + 8.0, -0.2, 0.42, 0.05, **NU)
            p.slats(x + 9.3, x + 11.7, y + 5.3, y + 7.7, 0.44, 0.30, 0.12, STEEL)
    return p


# ---------------------------------------------------------------- 36 : les lames

def coque(side, seed):
    """De hautes lames droites tous les 2,5 m, une plus forte tous les 10 ; entre elles la tôle nue, dans l'ombre."""
    p = Panel(side, seed)
    p.ground(-1.4, DARK)
    p.box(0, side, 0, side, -1.3, -0.30, 0.0, **NU)
    for i in range(round(side / 2.5)):
        w, z = (0.46, 0.60) if i % 4 == 0 else (0.26, 0.42)
        p.run(2.5 * i - w, 2.5 * i + w, -1.0, z, 0.05, STEEL, True, tone=0.0, part=0.5)
    return p


# nom : (couche, côté en mètres, d'où vient le jour, rayons)
MATIERES = {
    "piliers": (0, 24.0, UP, 48),
    "plaques": (1, 32.0, UP, 48),
    "pierre": (2, 32.0, UP, 48),
    "bandeaux": (3, 24.0, UP, 48),
    "toits": (4, 48.0, OUT, 48),
    "coque": (6, 40.0, UP, 48),
}
CASES = {"piliers": (8, 24), "plaques": (8, 8), "pierre": (8, 16), "bandeaux": (8, 4), "toits": (16, 16), "coque": (10, 10)}
# (Toutes vieillissent de même : à peine.)
PATINES = {n: "net" for n in MATIERES}
