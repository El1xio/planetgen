"""Le plan d'un îlot de la ville plancher : 240 m de côté, tiré d'une graine. Un tour de rue au niveau du plancher, et dedans des terrasses,
parfois un creux, des ruelles serrées, des descentes cachées sous les bâtiments et le niveau -1, dont les rues sortent toujours aux mêmes
endroits (PORTES) : deux îlots voisins, tournés d'un quart de tour ou non, se raccordent en bas. Rien n'est placé à la main.
python plan.py GRAINE : les chiffres et une carte en lettres."""
import math
import random
import sys
import numpy as np
import descentes as DE
import formes
from assembler import emboite
N, BAS, RIVE, TOUR = 80, -36, -24, 2  # mailles de 3 m ; le niveau -1 ; la dernière terrasse ; la demi-rue du tour, en mailles
NN = N // 4                           # la trame des chemins : un nœud tous les 12 m
PORTES = (4, 15)                      # les nœuds d'où sort une rue basse, sur chaque côté
RUE, TERRE, ALLEE, FOND = range(4)


def doux(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


def gonfle(m, n=1):
    for _ in range(n):
        o = m.copy()
        o[1:] |= m[:-1]
        o[:-1] |= m[1:]
        o[:, 1:] |= m[:, :-1]
        o[:, :-1] |= m[:, 1:]
        m = o
    return m


def bruit(G, pas):
    """Un bruit doux sur les mailles, de moyenne nulle et d'écart un : tiré tous les `pas` mailles."""
    n = N // pas + 4
    b, t = G.normal(size=(n, n)), np.arange(N) / pas + .5
    i, f = t.astype(int), doux(t - t.astype(int))
    a = b[i] * (1 - f)[:, None] + b[i + 1] * f[:, None]
    a = a[:, i] * (1 - f) + a[:, i + 1] * f
    return (a - a.mean()) / a.std()


def trace(pts, w):
    """Mailles d'un chemin de points en points : (x, y, direction) ; un tournant est un palier, sans direction."""
    L = []
    for k, ((x, y), (x2, y2)) in enumerate(zip(pts, pts[1:])):
        dx, dy = int(np.sign(x2 - x)), int(np.sign(y2 - y))
        if k:
            L.append((x, y, 0, 0))
        p, q = (x + (w if dx > 0 else -1 if dx < 0 else 0), y + (w if dy > 0 else -1 if dy < 0 else 0))
        while (dx > 0 and p < x2) or (dx < 0 and p >= x2 + w) or (dy > 0 and q < y2) or (dy < 0 and q >= y2 + w):
            L.append((p, q, dx, dy))
            p += dx
            q += dy
    L.append((*pts[-1], 0, 0))
    return L


def mailles(x, y, dx, dy, w):
    return [(x + i, y + j) for i in range(1 if dx else w) for j in range(1 if dy else w)]


def coins(z, dz, dx, dy):
    """Hauteur des quatre coins d'une maille (x0 y0, x1 y0, x1 y1, x0 y1) d'une marche qui va de z à z + dz."""
    t = lambda c, d: c if dx > 0 else 1 - c if dx < 0 else d if dy > 0 else 1 - d if dy < 0 else 0
    return [z + dz * t(c, d) for c, d in ((0, 0), (1, 0), (1, 1), (0, 1))]


def ilot(graine, M):
    for essai in range(99):
        p = tirer(graine * 100 + essai, graine, M)
        if p:
            import acces
            B = acces.sol.bati(p, M)
            acces.desservir(p, B)
            vu, _cours, atteint, perdu = acces.reste(p, B)
            assert vu < 900 and perdu < atteint / 10, (graine, vu, atteint, perdu)
            return p
    raise SystemExit(f"îlot {graine} : aucun tirage ne convient")


def tirer(gr, sorte, M):
    R, G = random.Random(11 + gr), np.random.default_rng(5 + gr)
    Y, X = np.mgrid[0:N, 0:N]
    bord = np.minimum(np.minimum(X, Y), np.minimum(N - 1 - X, N - 1 - Y))
    rue = bord < TOUR
    S = np.clip(4 + 9 * bruit(G, 16), -14, 20) * doux((bord - TOUR) / 14)
    # Un îlot sur trois a un grand creux qui s'ouvre sur le niveau -1, un autre des fentes, le troisième n'a que ses descentes.
    creux, voulu, fond = np.zeros((N, N)), np.zeros((N, N)), np.zeros((N, N), bool)
    cx, cy = R.randrange(36, 45), R.randrange(36, 45)
    D = np.maximum(abs(X - cx), abs(Y - cy)) * .55 + np.hypot(X - cx, Y - cy) * .45 + 1.6 * bruit(G, 8)
    quoi = sorte % 3
    if quoi == 0:
        r, r0 = 34, 8
        creux, voulu = (RIVE - S) * np.clip((r - D) / (r - r0 - 2), 0, 1), (BAS - S) * np.clip((r - D) / (r - r0 * .5), 0, 1)
        fond = (D < r0) & ((abs(Y - cy - 3 * R.choice((-1, 1))) >= 2) | (abs(X - cx) < 3))
    elif quoi == 1:
        s = R.choice((-1, 1))
        for a, b, c, e in ((-3, 3, -3, 12), (s * 8 - 4, s * 8 + 4, -14, -9), (-s * 13 - 3, -s * 13 + 3, -7, 5)):
            fond |= (X - cx >= a) & (X - cx < b) & (Y - cy >= c) & (Y - cy < e)
    gros = lambda a: np.repeat(np.repeat(a[2::4, 2::4], 4, 0), 4, 1)
    Ls, Lv = S + creux, S + voulu
    T, fond = 6 * np.floor(gros(Ls) / 6 + .15), gros(fond) & ~rue
    CA, ZA, LA, HP = np.zeros((N, N), np.uint8), np.zeros((N, N, 4)), np.zeros((N, N), bool), np.full((N, N), 7.5)
    nature = np.where(rue, RUE, np.where(fond, FOND, TERRE))
    Z = np.repeat(np.where(rue, 0., np.where(fond, BAS, T))[:, :, None], 4, 2)
    allees, clos = [], set()

    # ---- les ruelles : tronçons droits et coudes, par volées et paliers
    def bout(x, y, dx, dy):
        while 0 < x < N - 4 and 0 < y < N - 4 and not rue[y, x]:
            x += dx
            y += dy
        return x, y

    def cout(L, w):
        c = 0
        for x, y, dx, dy in L:
            for p, q in mailles(x, y, dx, dy, w):
                if not (0 <= p < N and 0 <= q < N):
                    return 1e9
                c += 3 * (nature[q, p] == ALLEE)
        return c

    def pose_allee(L, w, vers=None):
        """Celle d'un creux part du fond et remonte : elle arrive toujours en bas. Devant une rue ou une ruelle déjà là, elle se cale d'avance sur leur hauteur."""
        fixe = []
        for x, y, dx, dy in L:
            C = mailles(x, y, dx, dy, w)
            na = [nature[q, p] for p, q in C]
            fixe.append(0. if all(n == RUE for n in na) else float(np.mean([Z[q, p].mean() for (p, q), n in zip(C, na) if n == ALLEE])) if ALLEE in na else BAS if vers == BAS and FOND in na else None)
        f = [(k, v) for k, v in enumerate([vers] + fixe) if v is not None]
        if any(abs(b - a) > 1.15 * max(0, j - i - 2) + 1.6 for (i, a), (j, b) in zip(f, f[1:])):
            return
        z = fixe[0] if fixe[0] is not None else float(vers if vers is not None else Ls[L[0][1], L[0][0]])
        raides = plat = 0
        A = []
        for k, (x, y, dx, dy) in enumerate(L):
            C = mailles(x, y, dx, dy, w)
            if fixe[k] == BAS and vers == BAS:
                z, raides = BAS, 0
                A.append((x, y, dx, dy, w, BAS, BAS, 2))
                for p, q in C:
                    LA[q, p] = True
                continue
            if fixe[k] is not None:
                z, raides = fixe[k], 0
                continue
            v = float(np.mean([(Lv if vers is not None else Ls)[q, p] for p, q in C]))
            n = next(((j - k, fixe[j]) for j in range(k + 1, min(k + 45, len(L))) if fixe[j] is not None), None)
            if n:
                m = max(0, n[0] - 2) * 1.15
                v = min(max(v, n[1] - m), n[1] + m)
            dz = 0.
            if not dx and not dy:
                raides = 0
            elif plat:
                plat -= 1
            else:
                dz = float(np.clip(v - z, -1.5, 1.5))
                raides = raides + 1 if abs(dz) > .5 else 0
                if raides >= 7:
                    raides, plat = 0, 1
            # (À 9 m sous le terrain, elle passe dessous : les bâtiments se posent sur elle.)
            cov = int(vers == BAS and all(nature[q, p] == TERRE for p, q in C) and min(T[q, p] for p, q in C) - max(z, z + dz) >= 9)
            for p, q in C:
                if cov:
                    CA[q, p], ZA[q, p] = 1, coins(z, dz, dx, dy)
                else:
                    nature[q, p], Z[q, p] = ALLEE, coins(z, dz, dx, dy)
            A.append((x, y, dx, dy, w, z, z + dz, cov))
            z += dz
        allees.append(A)
    if quoi == 0:
        for dx, dy in DE.DIRS:
            best = None
            for _ in range(70):
                w, o, m = R.choice((2, 2, 3)), R.choice((-1, 1)) * R.randrange(4, 12), R.randrange(9, 14)
                a = (cx + dx * m, cy + dy * m)
                b = (a[0] + (o if dy else 0), a[1] + (o if dx else 0))
                e = bout(*b, dx, dy)
                L = trace([e, b, a, (cx, cy)], w)
                c = cout(L, w) + R.random() * 3
                if best is None or c < best[0]:
                    best = (c, L, w)
            if best[0] < 60:
                pose_allee([(x, y, -i, -j) for x, y, i, j in best[1][::-1]], best[2], BAS)
    for sens in (0, 1):
        for _n in range(1 if quoi == 0 else 2):
            best = None
            for _ in range(90):
                t, o, m = R.randrange(12, N - 12), R.choice((-1, 1)) * R.randrange(4, 15), R.randrange(16, N - 16)
                if not 9 < t + o < N - 9:
                    continue
                P = lambda l, t: (l, t) if sens else (t, l)
                d, a, b = P(1, 0), P(m, t), P(m, t + o)
                L = trace([bout(*a, -d[0], -d[1]), a, b, bout(*b, *d)], 2)
                c = cout(L, 2) + 2.5 * sum(creux[q, p] < -4 or nature[q, p] == FOND for x, y, i, j in L for p, q in mailles(x, y, i, j, 2)) + R.random()
                # (À moins de 27 m d'une ruelle qui file dans le même sens, le pâté serait trop mince.)
                c += sum(1.3 for x, y, i, j in L[::2] for s in (-7, -4, 4, 7) if 0 <= y + (s if i else 0) < N and 0 <= x + (s if j else 0) < N and nature[y + (s if i else 0), x + (s if j else 0)] == ALLEE)
                if best is None or c < best[0]:
                    best = (c, L)
            if best and best[0] < 50:
                pose_allee(best[1], 2)

    # ---- la ville basse : des portes au cœur, puis du bas de chaque descente à la rue la plus proche
    m3 = lambda n: (4 * n[0] + 1, 4 * n[1] + 1)
    bloc = lambda n, w: [(m3(n)[0] + i, m3(n)[1] + j) for i in range(w) for j in range(w)]

    def entre(a, b, w):
        return trace([m3(a), m3(b)], w), (b[0] - a[0], b[1] - a[1])

    def plein(p, q, z):
        return CA[q, p] > 0 or (nature[q, p] == ALLEE and Z[q, p].min() - z < 9) or (nature[q, p] == RUE and -z < 9)

    def bas_libre(a, b):
        return all(not CA[q, p] and not (nature[q, p] == ALLEE and Z[q, p].min() - BAS < 9) for x, y, i, j in entre(a, b, 2)[0] for p, q in mailles(x, y, i, j, 2))

    def rue_basse(P, avant=()):
        coudes = [P[0]] + [b for a, b, c in zip(P, P[1:], P[2:]) if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1])] + [P[-1]]
        L = list(avant) + [(*m3(P[0]), 0, 0)] + (trace([m3(n) for n in coudes], 2) if len(P) > 1 else [])
        for x, y, dx, dy in L:
            for p, q in mailles(x, y, dx, dy, 2):
                LA[q, p] = True
        allees.append([(x, y, dx, dy, 2, BAS, BAS, 2) for x, y, dx, dy in L])
    atteint = lambda n: any(LA[q, p] for p, q in bloc(n, 2))
    coeur = ((cx - 1) // 4, (cy - 1) // 4)
    for p, q in bloc(coeur, 3):
        LA[q, p] = True
    portes = [(d, n) for d in DE.DIRS for n in PORTES]
    R.shuffle(portes)
    for d, n in portes:
        u = ((2 if d[0] < 0 else NN - 3) if d[0] else n, (2 if d[1] < 0 else NN - 3) if d[1] else n)
        x, y = m3(u)
        avant = []
        while 0 <= (x + (1 if d[0] > 0 else 0)) < N and 0 <= (y + (1 if d[1] > 0 else 0)) < N:
            x, y = x + d[0], y + d[1]
            avant.append((x + (1 if d[0] > 0 else 0), y + (1 if d[1] > 0 else 0), d[0], d[1]))
        avant = [a for a in avant if 0 <= a[0] < N and 0 <= a[1] < N]
        P = DE.relie(u, atteint, bas_libre, R, NN, NN)
        if not P or any(CA[q, p] or nature[q, p] == ALLEE and Z[q, p].min() < BAS + 9 for a, b, i, j in avant for p, q in mailles(a, b, i, j, 2)):
            return None
        rue_basse(P, avant[::-1])

    # ---- les descentes cachées : au flanc d'une ruelle ou de la rue, près d'un coin
    descentes, departs = [], []
    for A in allees:
        for k, (x, y, dx, dy, w, z0, z1, cov) in enumerate(A):
            if cov or (dx, dy) == (0, 0) or abs(z1 - z0) > .2 or ((x if dx else y) - 1) % 4 or z0 < -20:
                continue
            coin = min(k, len(A) - 1 - k, *[abs(k - i) for i, c in enumerate(A) if c[2:4] == (0, 0)], 99)
            departs += [(coin + R.random() * 6, x, y, (0, s) if dx else (s, 0), w, z0) for s in (-1, 1)]
    for n in range(3, NN - 3):
        for (dx, dy) in DE.DIRS:
            a = TOUR - 1 if dx + dy > 0 else N - TOUR
            x, y = (a, 4 * n + 1) if dx else (4 * n + 1, a)
            departs.append((3 + R.random() * 9, x, y, (dx, dy), 1, 0.))
    departs.sort(key=lambda t: t[0])
    interdit = gonfle(CA > 0, 3)

    def passe(w):
        def ok(a, b, z, zz):
            if zz <= BAS + 6 and any(LA[q, p] for p, q in bloc(b, w)):
                return zz <= BAS + .01
            for x, y, i, j in entre(a, b, w)[0]:
                for p, q in mailles(x, y, i, j, w):
                    if plein(p, q, z) or interdit[q, p] or LA[q, p] or nature[q, p] == FOND or (nature[q, p] == TERRE and T[q, p] + 12 < z + 9):
                        return False
            return True
        return ok
    ess = 0
    for _, x, y, d, wa, z in departs:
        if len(descentes) >= 4 or ess > 110:
            break
        if any(math.hypot(x - g[0], y - g[1]) < 17 for g in descentes):
            continue
        ess += 1
        w = 1 if R.random() < .3 else 2
        u = (x + wa if d[0] > 0 else x - w if d[0] < 0 else x), (y + wa if d[1] > 0 else y - w if d[1] < 0 else y)
        nd = (math.ceil((u[0] - 1) / 4) if d[0] > 0 else (u[0] - 1) // 4, math.ceil((u[1] - 1) / 4) if d[1] > 0 else (u[1] - 1) // 4)
        if (d[0] and (y - 1) % 4) or (d[1] and (x - 1) % 4) or not (2 <= nd[0] < NN - 2 and 2 <= nd[1] < NN - 2):
            continue
        pre = [c for c in trace([(u[0] - d[0] * w, u[1] - d[1] * w), m3(nd)], w) if c[2:] != (0, 0)]
        if any(nature[q, p] != TERRE or plein(p, q, z) or interdit[q, p] or T[q, p] + 12 < z + 9 for a, b, i, j in pre + [(*m3(nd), 0, 0)] for p, q in mailles(a, b, i, j, w)):
            continue
        ok, best = passe(w), None
        for _k in range(160):
            m = DE.marche(nd, d, z, R, NN, NN, ok, BAS, w)
            if not m:
                continue
            P, al = m
            tours = sum((b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]) for a, b, c in zip(P, P[1:], P[2:]))
            s = -abs(tours - 4) - .35 * len(P) + R.random()
            if best is None or s > best[0]:
                best = (s, P, al)
        if not best:
            continue
        _s, P, al = best
        pris = {(q, p) for a, b in zip(P, P[1:]) for a_, b_, i, j in entre(a, b, w)[0] for p, q in mailles(a_, b_, i, j, w)}
        suite = DE.relie(P[-1], atteint, lambda a, b: bas_libre(a, b) and not any((q, p) in pris for a_, b_, i, j in entre(a, b, 2)[0] for p, q in mailles(a_, b_, i, j, 2)), R, NN, NN)
        if not suite or len(suite) > 16:
            continue
        # On creuse : le terrain se relève au besoin au-dessus de l'entrée, pour qu'un bâtiment la couvre dès la première marche.
        L, v_ = [(c, 1.5 if R.random() < .6 else .42) for c in pre] + [((*m3(nd), 0, 0), 0.)], None
        for i_, (a, b, p_) in enumerate(zip(P, P[1:], al)):
            e, v = entre(a, b, w)
            e, pal, (ax, ay) = e[:-1], e[-1], m3(a)
            if i_ and v == v_:
                e = [(ax + (k if v[0] > 0 else w - 1 - k if v[0] < 0 else 0), ay + (k if v[1] > 0 else w - 1 - k if v[1] < 0 else 0), *v) for k in range(w)] + e
            v_ = v
            droit = i_ + 2 < len(P) and (P[i_ + 2][0] - b[0], P[i_ + 2][1] - b[1]) == v
            L += [(c, p_) for c in e] + ([] if droit else [(pal, 0.)])
        A, z_, jour, hp = [], z, R.randrange(9, 15), R.choice((4.8, 6., 7.5))
        for (a, b, i, j), p_ in L:
            C = mailles(a, b, i, j, w)
            jour -= 1
            if z_ <= BAS + .01:
                A.append((a, b, i, j, w, BAS, BAS, 2))
                for p, q in C:
                    LA[q, p] = True
                continue
            if (i, j) == (0, 0):
                hp = R.choice((4.8, 6., 7.5))
            dz = -min(p_, z_ - BAS) if (i, j) != (0, 0) else 0.
            # (De loin en loin, un puits de jour : le plafond manque sur deux ou trois mailles.)
            ouvert = jour < 0 and all(nature[q, p] == TERRE and T[q, p] - z_ >= 9 for p, q in C) and (i, j) != (0, 0)
            if jour < -2:
                jour = R.randrange(10, 18)
            for p, q in C:
                if ouvert:
                    nature[q, p], Z[q, p] = ALLEE, coins(z_, dz, i, j)
                else:
                    CA[q, p], ZA[q, p], HP[q, p] = 1, coins(z_, dz, i, j), hp
                    if i or j:
                        clos |= {(q, p, 0, s) if j else (q, p, s, 0) for s in (-1, 1)}
                    if nature[q, p] == TERRE and T[q, p] < z_ + 9:
                        h, v = 6 * math.ceil((z_ + 9) / 6), (slice(max(q - 3, 0), q + 4), slice(max(p - 3, 0), p + 4))
                        T[v] = np.where((nature[v] == TERRE) & (T[v] < h), h, T[v])
            A.append((a, b, i, j, w, z_, z_ + dz, 0 if ouvert else 1))
            z_ += dz
        interdit = gonfle(CA > 0, 3)
        allees.append(A)
        descentes.append((x, y, d, wa, len(allees) - 1))
        if len(suite) > 1:
            rue_basse(suite)
    if len(descentes) < (2 if quoi == 0 else 3):
        return None
    basse = (gonfle(LA, 8) & (bord >= 3)) | LA
    # (Une descente cachée reste entre ses murs, sous son plafond, jusqu'aux dernières marches.)
    serre = np.zeros((N, N), bool)
    for *_r, ia in descentes:
        for c in allees[ia]:
            if c[7] == 1 and c[6] > BAS + 4:
                for p, q in mailles(*c[:5]):
                    serre[q, p] = True
    CA = np.where((CA > 0) & basse & ~serre, 2, CA).astype(np.uint8)
    # (Pas de cloison entre les deux files d'un passage large.)
    files = [set(mailles(*c[:5])) for *_r, ia in descentes for c in allees[ia]]
    clos = {c for c in clos if CA[c[0], c[1]] == 1 and not any((c[1], c[0]) in f and (c[1] + c[3], c[0] + c[2]) in f for f in files)}
    Z[nature == TERRE] = T[nature == TERRE][:, None]
    allees = [[(*c[:7], 2 if c[7] == 1 and all(CA[q, p] == 2 for p, q in mailles(*c[:5])) else c[7]) for c in A] for A in allees]
    for *_r, ia in descentes:
        A = allees[ia]
        assert all(abs(a[6] - b[5]) < .01 and abs(a[6] - a[5]) <= 1.51 for a, b in zip(A, A[1:])) and A[-1][6] <= BAS + .01, (graine_dite(gr), A[:3])

    # ---- les bâtiments : sur les terrasses, puis au niveau -1 ; sous le plancher ils s'arrêtent dessous, dans les fentes ils montent au travers
    haut = np.clip(34 + 20 * bruit(G, 9) + 1.0 * S, 14, 96) * (.45 + .55 * np.clip((D - 9) / 26, 0, 1) ** 1.3 if quoi == 0 else 1)
    niv = np.maximum(((np.where(nature == TERRE, T, 0) - BAS) // 3).astype(int), (RIVE - BAS) // 3)
    plafond = np.minimum(np.maximum(haut * 1.3 + 4, 30), 126 - np.maximum(T, 0))
    tun = np.where(CA > 0, np.ceil((ZA.max(2) + 8 - BAS) / 3), 0).astype(int)
    compte = {}
    poses, O, rempli = emboite(M, (nature == TERRE).T, haut.T, R, essais=30, niv=niv.T, plafond=plafond.T, menu=8, tun=tun.T, compte=compte)
    oc = np.zeros((N, N, 75), bool)
    O = O.transpose(1, 0, 2) > 0
    oc[:, :, :min(75, O.shape[2])] = O[:, :, :75]
    dessus = np.where((nature == RUE) | (nature == ALLEE), np.minimum(Z.min(2), np.where(nature == ALLEE, T, 0)), T)
    for _ in range(3):
        dessus = np.minimum.reduce([dessus, *[np.pad(dessus, 1, mode="edge")[1 + a:N + 1 + a, 1 + b:N + 1 + b] for a, b in DE.DIRS]])
    sol_bas = basse & ~LA & (CA == 0) & ~((nature == ALLEE) & (Z.min(2) < BAS + 13))
    sous = np.where(nature == FOND, 40, np.floor((dessus - 3 - BAS) / 3)).astype(int)
    bas, B, _ = emboite(M, sol_bas.T, np.where(nature == FOND, 44. + 16 * np.sin(X * .35), 27.).T, R, niv=np.zeros((N, N), int), sous=sous.T, compte={})
    B = B.transpose(1, 0, 2) > 0
    oc[:, :, :min(75, B.shape[2])] |= B[:, :, :75]
    return dict(graine=gr, quoi=quoi, Z=Z, T=T, nature=nature, CA=CA, ZA=ZA, LA=LA, HP=HP, basse=basse, dessus=dessus, clos=clos, allees=allees, descentes=descentes, poses=poses, bas=bas, oc=oc, rempli=rempli, R=R)


def graine_dite(gr):
    return f"tirage {gr}"


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    import time
    M = formes.lire()
    for g in map(int, sys.argv[1:] or ["0"]):
        t = time.time()
        p = ilot(g, M)
        print(f"îlot {g} (tirage {p['graine']}) : {len(p['poses'])} bâtiments et {len(p['bas'])} au -1, plein {p['rempli']:.2f}, {len(p['descentes'])} descentes, {p['LA'].sum() * 1.5:.0f} m de rue basse, sol {p['Z'].min():.0f} à {p['Z'].max():.0f}, {time.time() - t:.0f} s")
        if len(sys.argv) == 2:
            lettre = np.array(list(".#-o"))[p["nature"]]
            lettre[p["CA"] > 0] = "c"
            lettre[p["LA"] & (p["nature"] == TERRE) & (p["CA"] == 0)] = "b"
            print("\n".join("".join(l) for l in lettre[::2]))
