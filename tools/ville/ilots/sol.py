"""La géométrie d'un îlot (plan.py) : sols, marches, passages, ville basse, murs et bâtiments, en mètres, la rue à z = 0, le milieu à l'origine.
Chaque colonne de 3 m est une pile de vides, [sol, plafond] aux quatre coins : tous les murs s'en déduisent, du bon côté. numpy seulement."""
import math
import numpy as np
from plan import ALLEE, BAS, FOND, N, RUE, TERRE
DECK, STONE, PLATES, PIERS, TRIM, ENGINE = 35, 32, 31, 30, 37, 42
CIEL = 1e3
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
ARETES = {(1, 0): (1, 2), (-1, 0): (3, 0), (0, 1): (2, 3), (0, -1): (0, 1)}  # les deux coins du côté ; de gauche à droite vu du dehors
VIS = {(1, 0): (0, 3), (-1, 0): (2, 1), (0, 1): (1, 0), (0, -1): (3, 2)}     # les mêmes points, comptés dans la maille d'en face


class Tas:
    """Des triangles, leurs matières, le bâtiment dont ils sont (-1 : aucun) et leurs uv s'ils ne sont pas ceux du mur."""

    def __init__(self):
        self.t, self.m, self.b = [], [], []

    def quad(self, q, m, b=-1):
        q = np.asarray(q, float)
        for t in (q[[0, 1, 2]], q[[0, 2, 3]]):
            if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-4:
                self.t.append(t)
                self.m.append(m)
                self.b.append(b)

    def boite(self, lo, hi, m, sans=()):
        (a, c, e), (b, d, f) = lo, hi
        faces = {"-x": ((a, d, e), (a, c, e), (a, c, f), (a, d, f)), "+x": ((b, c, e), (b, d, e), (b, d, f), (b, c, f)),
                 "-y": ((a, c, e), (b, c, e), (b, c, f), (a, c, f)), "+y": ((b, d, e), (a, d, e), (a, d, f), (b, d, f)),
                 "+z": ((a, c, f), (b, c, f), (b, d, f), (a, d, f)), "-z": ((a, d, e), (b, d, e), (b, c, e), (a, c, e))}
        for k, q in faces.items():
            if k not in sans:
                self.quad(q, m)

    def rendre(self):
        return np.array(self.t, float).reshape(-1, 3, 3), np.array(self.m, int), np.array(self.b, int)


def vides(p):
    """Par maille [y][x] : la liste des vides, (sol aux 4 coins, plafond aux 4 coins, genre) de bas en haut."""
    Z, CA, ZA, HP, LA, nat, basse, dessus = (p[k] for k in ("Z", "CA", "ZA", "HP", "LA", "nature", "basse", "dessus"))
    out = [[None] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            L, s = [], Z[y, x].astype(float)
            plaf = np.full(4, BAS + 3. * math.floor((dessus[y, x] - 3 - BAS) / 3))
            if nat[y, x] != FOND and basse[y, x] and plaf[0] - BAS >= 5.5 and (CA[y, x] != 1) and s.min() > BAS + 6:
                L.append((ZA[y, x].astype(float) if CA[y, x] == 2 else np.full(4, float(BAS)), plaf, "bas"))
            elif CA[y, x]:
                L.append((ZA[y, x].astype(float), ZA[y, x] + HP[y, x], "passage"))
            L.append((s, np.full(4, CIEL), ("rue", "terre", "allee", "fond")[nat[y, x]]))
            out[y][x] = L
    return out


def bati(p, M):
    """Le numéro du bâtiment qui occupe chaque maille de 3 m [y, x, z], -1 : aucun."""
    from assembler import prepare
    B = np.full((N, N, 80), -1, np.int16)
    for n, (nom, i, j, k, mi, z) in enumerate([*p["poses"], *p["bas"]]):
        v = prepare(M[nom], k, mi)["v"]
        ok = v[:, 2] + z < 80
        B[j + v[ok, 1], i + v[ok, 0], z + v[ok, 2]] = n
    return B


def solide(V):
    S = np.ones((N, N, 80), bool)
    zc = BAS + 3 * np.arange(80) + 1.5
    for y in range(N):
        for x in range(N):
            for lo, hi, _ in V[y][x]:
                S[y, x, (zc > lo.min() - 1.6) & (zc < hi.max() + 1.6)] = False
    return S


def marches(T, xy, z, m=DECK):
    """Une maille en pente raide : des marches de 30 cm, le dessus et le devant de chacune."""
    selon_x = abs(z[1] - z[0]) > abs(z[3] - z[0])
    a, b = z[0], (z[1] if selon_x else z[3])
    k = max(1, round(abs(b - a) / .3))
    (x, y), h = xy, (b - a) / k
    P = (lambda u, v, c: (x + u, y + v, c)) if selon_x else (lambda u, v, c: (x + v, y + u, c))
    def face(q):
        T.quad(q if selon_x else q[::-1], m)
    for i in range(k):
        u, v, c = 3 * i / k, 3 * (i + 1) / k, a + h * (i + (1 if h > 0 else 0))
        face([P(u, 0, c), P(v, 0, c), P(v, 3, c), P(u, 3, c)])
        if h > 0:
            face([P(u, 3, c - h), P(u, 0, c - h), P(u, 0, c), P(u, 3, c)])
        else:
            face([P(v, 0, c + h), P(v, 3, c + h), P(v, 3, c), P(v, 0, c)])


def terrain(p, V, B, fin):
    """Sols, plafonds, murs et garde-corps. Loin (`fin` faux), ni marches ni garde-corps."""
    T, clos = Tas(), p["clos"]
    plein = lambda x, y, z: 0 <= x < N and 0 <= y < N and B[y, x, min(max(int((z - BAS) // 3), 0), 79)] >= 0
    for y in range(N):
        for x in range(N):
            xy = ((3 * x, 3 * y), (3 * x + 3, 3 * y), (3 * x + 3, 3 * y + 3), (3 * x, 3 * y + 3))
            for lo, hi, g in V[y][x]:
                # (Sous un bâtiment, seulement là où il est entouré d'autres : au bord, ses angles taillés laissent voir le sol.)
                if not all(plein(x + i, y + j, lo.min() + 1) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if np.ptp(lo) > .5 and fin:
                        marches(T, xy[0], lo)
                    else:
                        T.quad([(*xy[k], lo[k]) for k in range(4)], DECK)
                if hi[0] < CIEL:
                    T.quad([(*xy[k], hi[k]) for k in (3, 2, 1, 0)], PLATES if g == "passage" else STONE)
                for dx, dy in DIRS:
                    u, v = x + dx, y + dy
                    i, j = ARETES[dx, dy]
                    a, b = VIS[dx, dy]
                    if not (0 <= u < N and 0 <= v < N):
                        if hi[0] < CIEL:
                            continue  # (Une porte : le voisin continue.)
                        # (Le flanc de la dalle, vu d'un vide voisin.)
                        bas = V[y][x][0][1][0] if V[y][x][0][2] == "bas" else float(BAS)
                        T.quad([(*xy[i], bas), (*xy[j], bas), (*xy[j], lo[j]), (*xy[i], lo[i])], PLATES)
                        continue
                    ferme = (y, x, dy, dx) in clos or (v, u, -dy, -dx) in clos
                    trous = []
                    for l2, h2, g2 in V[v][u]:
                        if g == "passage" or g2 == "passage":
                            if ferme or abs((l2[a] + l2[b] - lo[i] - lo[j]) / 2) > 2:
                                continue
                        trous.append((l2[a], l2[b], h2[a], h2[b]))
                    # Le mur : de mon sol à mon plafond, moins ce qui est ouvert en face.
                    ci, cj = lo[i], lo[j]
                    for l0, l1, h0, h1 in trous + [(CIEL, CIEL, CIEL, CIEL)]:
                        ti, tj = min(max(l0, ci), hi[i]), min(max(l1, cj), hi[j])
                        if ti < CIEL and tj < CIEL and (ti > ci + .01 or tj > cj + .01):
                            T.quad([(*xy[j], cj), (*xy[i], ci), (*xy[i], ti), (*xy[j], tj)], PLATES if g != "terre" else STONE)
                        ci, cj = max(ci, min(h0, hi[i])), max(cj, min(h1, hi[j]))
                    # Un garde-corps là où l'on tomberait.
                    if fin and hi[0] == CIEL and g != "fond" and V[v][u][-1][0].max() < lo.min() - 2.4 and not plein(x, y, lo.min() + 1) and not plein(u, v, lo.min() - 1.5) and not plein(u, v, lo.min() + 1):
                        # (Il suit la pente des marches.)
                        I, J = ((np.array((*xy[k], lo[k])), np.array((*xy[k], lo[k])) - (.28 * dx, .28 * dy, 0)) for k in (i, j))
                        for q in ((I[0], J[0]), (J[1], I[1]), (I[1], I[0]), (J[0], J[1])):
                            T.quad([q[0] - (0, 0, .1), q[1] - (0, 0, .1), q[1] + (0, 0, 1.1), q[0] + (0, 0, 1.1)], TRIM)
                        T.quad([q + (0, 0, 1.1) for q in (I[0], J[0], J[1], I[1])], TRIM)
    return T


def tranche(t, axe, v):
    """Coupe des triangles par un plan."""
    out = []
    for q in t:
        d = q[:, axe] - v
        if (d > -1e-4).all() or (d < 1e-4).all():
            out.append(q)
            continue
        for s in (1, -1):
            P = []
            for k in range(3):
                a, b, da, db = q[k], q[(k + 1) % 3], d[k] * s, d[(k + 1) % 3] * s
                if da >= 0:
                    P.append(a)
                if da * db < 0:
                    P.append(a + (b - a) * (da / (da - db)))
            out += [np.array((P[0], P[k], P[k + 1])) for k in range(1, len(P) - 1)]
    return out


def morcele(m, pas):
    """Le corps d'un module, coupé tous les `pas` mètres (et à 6 m du sol) : la lumière se pose aux coins, et ce que cache un voisin s'enlève."""
    if ("coupe", pas) not in m:
        T, M = [], []
        hi = [s * 3 for s in m["V"].shape]
        for t, mat in zip(m["c"], m["cm"]):
            q = [t.astype(float)]
            for axe in range(3):
                for v in ([6] if axe == 2 else []) + list(range(pas, hi[axe], pas)):
                    q = tranche(q, axe, v)
            T += q
            M += [mat] * len(q)
        m["coupe", pas] = np.array(T), np.array(M)
    return m["coupe", pas]


def pose(t, m, i, j, k, mi, z):
    """Un module à sa place : miroir, quarts de tour, puis le coin de sa boîte sur sa maille."""
    w, h = (3 * s for s in m["V"].shape[:2])
    t = np.array(t, float)
    if mi:
        t[..., 0] = w - t[..., 0]
        t = t[:, ::-1]
    for _ in range(k):
        t[..., 0], t[..., 1] = h - t[..., 1], t[..., 0].copy()
        w, h = h, w
    return t + np.array((3 * i, 3 * j, 3 * z + BAS))


def cache(t, b, B, S):
    """Les triangles que rien ne peut voir : à 1 m devant eux, un autre bâtiment ou la terre, partout."""
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    c = t.mean(1, keepdims=True)
    q = np.concatenate([c, c + (t - c) * 1.08], 1) + n[:, None] * 1.0
    i = np.floor((q - (0, 0, BAS)) / 3).astype(int)
    dans = ((i >= 0) & (i < (N, N, 80))).all(2)
    i = np.clip(i, 0, (N - 1, N - 1, 79))
    o = B[i[..., 1], i[..., 0], i[..., 2]]
    sol = S[i[..., 1], i[..., 0], i[..., 2]] & (b[:, None] >= 0)
    return ((((o >= 0) & (o != b[:, None])) | sol) & dans).all(1) | (c[:, 0, 2] < BAS - .01)


def recule(t, tb, de=.02):
    """Le terrain, dont les faces qui tombent dans le plan d'une façade (et tournées comme elle) passent derrière : sinon, elles scintillent."""
    def plans(t):
        f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
        r = {}
        for j, c in enumerate(zip(*np.round(f * 200).astype(int).T, np.round((f * t[:, 0]).sum(1) / .01).astype(int))):
            r.setdefault(tuple(map(int, c)), []).append(j)
        return f, r

    def dedans(c, T, n):
        ok = np.ones((len(c), len(T)), bool)
        for q in range(3):
            ok &= np.cross((T[:, (q + 1) % 3] - T[:, q])[None], c[:, None] - T[None, :, q]) @ n > 1e-5
        return ok
    (n, a), (_, b) = plans(t), plans(tb)
    t = t.copy()
    for (x, y, z, d), la in a.items():
        la = np.array(la)
        vus = np.zeros(len(la), bool)
        for e in (-1, 0, 1):
            lb = b.get((x, y, z, d + e))
            if lb:
                A, B = t[la], tb[lb]
                vus |= dedans(A.mean(1), B, n[la[0]]).any(1) | dedans(B.mean(1), A, n[la[0]]).any(0)
        t[la[vus]] -= n[la[vus], None] * de
    return t


def batiments(p, M, B, S, pas, fenetres):
    T, mats, num, F, FM = [], [], [], [], []
    for n, (nom, i, j, k, mi, z) in enumerate([*p["poses"], *p["bas"]]):
        m = M[nom]
        c, cm = morcele(m, pas) if pas else (m["c"], m["cm"])
        t, mt = pose(c, m, i, j, k, mi, z), np.array(cm, int)
        if fenetres and len(m["h"]):
            t, mt = np.concatenate([t, pose(m["h"], m, i, j, k, mi, z)]), np.concatenate([mt, m["hm"]])
        b = np.full(len(t), n)
        vu = ~cache(t, b, B, S)
        # (D'un bâtiment à l'autre la pierre change un peu : plaques, pierre ou piles.)
        mur = (None, {STONE: PLATES, PLATES: STONE}, None)[n * 7 % 3]
        if mur:
            mt = np.array([mur.get(int(x), int(x)) for x in mt])
        T.append(t[vu])
        mats.append(mt[vu])
        num.append(b[vu])
        if fenetres and len(m["f"]):
            f = pose(m["f"], m, i, j, k, mi, z)
            fv = ~cache(f[:, :3], np.full(len(f), n), B, S) & (f[:, :, 2].min(1) > BAS + 8)
            F.append(f[fv])
            FM.append(m["fm"][fv])
    return np.concatenate(T), np.concatenate(mats), np.concatenate(num), (np.concatenate(F), np.concatenate(FM)) if fenetres else None


def hauteurs(V, B):
    """Le haut de ce qu'il y a, bâtiments compris, par mailles de 6 m."""
    n = N // 2
    H = np.zeros((n, n))
    for y in range(n):
        for x in range(n):
            h = []
            for j in (2 * y, 2 * y + 1):
                for i in (2 * x, 2 * x + 1):
                    k = np.nonzero(B[j, i] >= 0)[0]
                    h.append(max(V[j][i][-1][0].mean(), BAS + 3 * k[-1] + 3 if len(k) else -99))
            H[y, x] = 6 * round(np.mean(sorted(h)[1:]) / 6)
    return H


def relief(H, pas, toit):
    """Un relief de mailles plates, leurs faces rassemblées ; `toit` : la matière au-dessus de la rue."""
    n = len(H)
    T = Tas()
    fait = np.zeros((n, n), bool)
    for y in range(n):
        for x in range(n):
            if fait[y, x]:
                continue
            a = x
            while a + 1 < n and H[y, a + 1] == H[y, x] and not fait[y, a + 1]:
                a += 1
            b = y
            while b + 1 < n and (H[b + 1, x:a + 1] == H[y, x]).all() and not fait[b + 1, x:a + 1].any():
                b += 1
            fait[y:b + 1, x:a + 1] = True
            z, x0, x1, y0, y1 = H[y, x], pas * x, pas * a + pas, pas * y, pas * b + pas
            T.quad([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], DECK if z <= 0 else toit)
    for (dx, dy) in DIRS:
        for l in range(n):
            deb = None
            for c in range(n + 1):
                i, j = (l, c) if dx else (c, l)
                u, v = i + dx, j + dy
                d = None
                if c < n:
                    o = H[v, u] if 0 <= u < n and 0 <= v < n else BAS
                    d = (H[j, i], o) if H[j, i] > o else None
                if deb and d != deb[1]:
                    (c0, (h, o)) = deb
                    s, e = pas * c0, pas * c
                    k = pas * (l + (dx + dy > 0))
                    q = [(k, s, o), (k, e, o), (k, e, h), (k, s, h)] if dx else [(e, k, o), (s, k, o), (s, k, h), (e, k, h)]
                    T.quad(q if dx + dy > 0 else q[::-1], STONE)
                    deb = None
                if d and not deb:
                    deb = (c, d)
    return T


if __name__ == "__main__":
    # (Une fosse de deux mailles dans un plat : tout s'y ferme, chaque côté deux fois, dans les deux sens.)
    Tt = Tas()
    for z in ([0, 1.5, 1.5, 0], [1.5, 0, 0, 1.5], [0, 0, 1.5, 1.5], [1.5, 1.5, 0, 0]):
        marches(Tt, (0, 0), np.array(z, float))
    t = Tt.rendre()[0]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    assert (n[abs(n[:, 2]) > 1e-3, 2] > 0).all()
    for (sx, sy), q in zip(((-1, 0), (1, 0), (0, -1), (0, 1)), np.split(n, 4)):
        q = q[abs(q[:, 2]) < 1e-3]
        assert (q @ (sx, sy, 0) > 0).all(), (sx, sy)
    b = Tas()
    b.boite((0, 0, 0), (1, 2, 3), STONE)
    t = b.rendre()[0]
    assert abs((np.cross(t[:, 0], t[:, 1]) * t[:, 2]).sum() / 6 - 6) < 1e-9
    print("bon")
