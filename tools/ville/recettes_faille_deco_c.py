"""Mots de l'art deco pour la pierre de la faille, poses sur des masses taillees par sculta (sculta/*.sculta) : piles a amortissement,
meneaux, bandes sombres, chevrons, eventails a rayons droits, portes a gradins, fente de lumiere. Tout se pose (dans `laid`), en metres,
dans le repere d'un mur (x le long, y en haut, z dehors) sauf mention contraire."""
import math
from contextlib import contextmanager
from kit import BANDS, LAMP, MACHINE, ROOF, STONE, TRIM, lerp
from recettes_neon import laid, less
from recettes_acier import kept
from recettes_verre import raw
from sculta_pieces import forme, masse, pose

DEEP = .6


def sombre(piece):
    """Une masse aux murs sombres : ses terrasses prennent la matiere des toits."""
    def plat(c):
        a, b, d = (piece.v[i] for i in c)
        return (b - a).cross(d - a).normalized().z > .95
    piece.f = [(c, ROOF if m == MACHINE and plat(c) else m) for c, m in piece.f]
    return piece


def tas(k, rings, mat, cap=None, dos=0.0):
    """Une pile dressee contre un mur : des contours ouverts [(x, dehors), ...] de gauche a droite, chacun a sa hauteur, meme nombre de
    points. Une hauteur peut etre une fonction de x (tete en biais). Deux contours a la meme hauteur font un retrait. dos : la hauteur ou elle quitte le mur (son dos se voit au-dessus)."""
    n, v, f = len(rings[0][0]), [], []
    for o, y in rings:
        v += [(x, y(x) if callable(y) else y, z) for x, z in o]
    rings = [(o, y(o[0][0]) if callable(y) else y) for o, y in rings]
    for j in range(len(rings) - 1):
        a, b = j * n, (j + 1) * n
        flat = abs(rings[j][1] - rings[j + 1][1]) < 1e-6
        m = cap if flat and cap is not None else mat
        for i in range(n - 1):
            c = (a + i, a + i + 1, b + i + 1, b + i)
            q = [v[p] for p in c]
            c = tuple(p for p, r, s in zip(c, q, q[-1:] + q[:-1]) if math.dist(r, s) > 1e-4)
            if len(c) > 2:
                f.append((c, m, 0, None))
        if rings[j + 1][1] > dos and not flat:
            f.append(((a + n - 1, a, b, b + n - 1), m, 0, None))
    a = (len(rings) - 1) * n
    if math.dist(v[a], v[a + n - 1]) > 1e-3:
        f.append((tuple(range(a, a + n)), cap if cap is not None else mat, 0, None))
    raw(k, v, f)


def section(x, w, out, forme_="plat", back=DEEP):
    a, b = x - w / 2, x + w / 2
    if forme_ == "prou":        # une etrave
        return [(a, -back), (a, out * .55), (x, out), (b, out * .55), (b, -back)]
    if forme_ == "pan":         # coins abattus
        c = min(w * .22, out * .6)
        return [(a, -back), (a, out - c), (a + c, out), (b - c, out), (b, out - c), (b, -back)]
    return [(a, -back), (a, out), (b, out), (b, -back)]


def pile(k, x, w, y0, y1, out, mat=STONE, tete="gradins", haut=6.0, forme_="plat", dos=None, cap=None, back=DEEP):
    """Une pile et son amortissement au-dessus de y1 : gradins, pointe (facettes), biais, ou rien."""
    dos = y1 if dos is None else dos
    s = lambda f, g=None: section(x, w * f, out * (f if g is None else g), forme_, back)
    if k.far or tete == "rien" or not k.near and tete != "pointe":
        return tas(k, [(s(1), y0), (s(1), y1 + haut * .6 * (tete != "rien"))], mat, cap, dos)
    if tete == "pointe":
        e = [(x, lerp(-back, out, .35))] * len(s(1))
        return tas(k, [(s(1), y0), (s(1), y1), (e, y1 + haut)], mat, cap, dos)
    if tete == "biais":
        e = section(x, w, -back + .3, "plat", back) if forme_ == "plat" else [(p, min(q, -back + .3)) for p, q in s(1)]
        return tas(k, [(s(1), y0), (s(1), y1), (e, y1 + haut)], mat, cap, dos)
    tas(k, [(s(1), y0), (s(1), y1), (s(.72), y1), (s(.72), y1 + haut * .5), (s(.42), y1 + haut * .5), (s(.42), y1 + haut)], mat, cap, dos)


def lame_(k, x0, x1, y0, y1, out, mat, deep=.3, faces=3):
    """Une plaque : le devant et ses cotes (faces=3 : devant, deux flancs ; 5 : dessus et dessous aussi)."""
    v = [(x0, y0, -deep), (x1, y0, -deep), (x1, y1, -deep), (x0, y1, -deep), (x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)]
    f = [(4, 5, 6, 7), (0, 4, 7, 3), (5, 1, 2, 6), (7, 6, 2, 3), (0, 1, 5, 4)][:faces]
    raw(k, v, [(c, mat, 0, None) for c in f])


def nu(k, x0, x1, y0, y1, out, mat):
    """Une bande sans epaisseur."""
    raw(k, [(x0, y0, out), (x1, y0, out), (x1, y1, out), (x0, y1, out)], [((0, 1, 2, 3), mat, 0, None)])


def poly(k, o, out, mat, deep=.3):
    """Un contour en relief sur le mur (sens inverse des aiguilles)."""
    n = len(o)
    v = [(x, y, out) for x, y in o] + [(x, y, -deep) for x, y in o]
    raw(k, v, [(tuple(range(n)), mat, 0, None)] + [((i, n + i, n + (i + 1) % n, (i + 1) % n), mat, 0, None) for i in range(n)])


def chevron(k, x, y, w, h, t, out, mat=TRIM):
    """Un chevron pointe en haut, de largeur w, qui monte de h, epais de t ; en deux plaques convexes."""
    for s in (-1, 1):
        o = [(x, y + h), (x + s * w / 2, y), (x + s * w / 2, y + t), (x, y + h + t)]
        poly(k, o if s > 0 else o[::-1], out, mat)


def rayons(k, x, y, r, n, out, mat=TRIM, a0=10, a1=170, w=.10, r0=.16, court=.72, box=None):
    """Un soleil a rayons droits : n aretes en coin nees d'un point bas, une longue une courte. box : (demi-largeur, hauteur) ou elles
    s'arretent, au lieu d'un rayon."""
    for i in range(n):
        a = math.radians(lerp(a0, a1, i / (n - 1)))
        c, s = math.cos(a), math.sin(a)
        l = r if box is None else min(box[0] / max(abs(c), 1e-6), box[1] / max(s, 1e-6))
        l *= 1 if i % 2 == 0 else court
        b, h = l * r0, l * w
        p = lambda d, e, z: (x + c * d - s * e, y + s * d + c * e, z)
        v = [p(b, 0, 0), p(l * .93, -h, 0), p(l, 0, 0), p(l * .93, h, 0), p(l * .9, 0, out)]
        raw(k, v, [((0, 1, 4), mat, 0, None), ((1, 2, 4), mat, 0, None), ((2, 3, 4), mat, 0, None), ((3, 0, 4), mat, 0, None)])


def porte(k, x, w, h, out, pas=3, mats=(STONE, TRIM, STONE), fond=MACHINE, lum=1.0):
    """Une porte monumentale : des encadrements a gradins l'un dans l'autre, un fond sombre, une baie de lumiere a linteau droit."""
    for i in range(pas):
        f = 1 - i * .235
        a, y, z = w / 2 * f, h * (1 - .13 * i), out * (1 - i / pas)
        e = w * .12
        m = mats[i % len(mats)]
        for s in (-1, 1):
            q = sorted((x + s * a, x + s * (a - e)))
            lame_(k, *q, 0, y, z, m, faces=4)
        # Le linteau, plus haut au milieu.
        o = [(x - a, y - e), (x + a, y - e), (x + a, y), (x + a * .55, y), (x + a * .55, y + e * .8), (x - a * .55, y + e * .8), (x - a * .55, y), (x - a, y)]
        for u0, u1, b in ((-a, a, y), (-a * .55, a * .55, y + e * .8)):
            lame_(k, x + u0, x + u1, y - e + (.35 if b > y else 0), b, z + (.25 if b > y else 0), m, faces=5)
    f = w / 2 * (1 - (pas - 1) * .24) - w * .12
    y = h * (1 - .13 * (pas - 1)) - w * .12
    nu(k, x - f, x + f, 0, y, .35, fond)
    if lum:
        if not k.far:
            nu(k, x - f * .14, x + f * .14, 1.0, y * .9 * lum, .6, LAMP)


def faces(k, n=4):
    """Le meme dessin sur les quatre faces ; repere : x dehors."""
    for i in range(n):
        with k.at(turn=math.tau * i / n):
            yield i


def face(k, X, y0=0.0):
    """Le mur en x = X, regarde de dehors ; l'origine au milieu."""
    return k.wall((X, y0), (X, y0 + 1))


def travees(k, x0, x1, z0, z1, n, out=4.2, coins=(0, 0), axe=False, tete=8.0, pas=.44, fort=2, plein=False, h=None):
    """Un pan de facade : deux coins pleins, entre eux n travees sombres separees de piles ; une pile sur `fort` monte plus haut. Dans
    chaque travee un ruban de fenetres entre deux meneaux, et en tete un panneau de bronze a chevron. axe : celle du milieu est laissee."""
    for e, c in ((x0 + coins[0] / 2, coins[0]), (x1 - coins[1] / 2, coins[1])):
        if c and k.near:
            pile(k, e, c, z0, z1 + 1, out + 1.2, STONE, "gradins", tete * 1.3, "pan")
    a, b = x0 + coins[0], x1 - coins[1]
    l = (b - a) / n
    if not k.near:
        for i in range(n):
            if not (axe and i == n // 2):
                nu(k, a + l * (i + .28), a + l * (i + .72), z0, z1 - 7, 3.9, MACHINE)
        return
    for i in range(n + 1):
        if (i == 0 and coins[0]) or (i == n and coins[1]):
            continue
        d = l * .5 if i in (0, n) else 0
        w = l * pas * (.5 if d else 1)
        x = a + l * i + (w / 2 if i == 0 else -w / 2 if i == n else 0)
        haut = (i if i * 2 <= n else n - i) % fort == 0
        pile(k, x, w, z0, z1 + (4 if haut else 0), out * (1 if haut else .8), STONE, "gradins", tete * (1 if haut else .7))
    for i in range(n):
        if axe and i == n // 2:
            continue
        x, w = a + l * (i + .5), l * (1 - pas) + .4
        t = min(h or w * 1.1, (z1 - z0) * .3)
        nu(k, x - w * .5, x + w * .5, z0, z1 - t, .5, BANDS)
        for g in (-1, 1):
            pile(k, x + g * w * .27, w * .13, z0, z1 - t, 1.8, STONE, "rien")
        lame_(k, x - w / 2, x + w / 2, z1 - t, z1 + 2.5, 2.2, TRIM, faces=5)
        chevron(k, x, z1 - t * .82, w * .86, w * .42, w * .19, 3.0, STONE)


def pont(hx, hy, r, n, out=0.0):
    """Le contour d'un pont : un rectangle aux angles pleins et ronds."""
    o = []
    for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = math.pi / 2 * (q + i / n)
            o.append((sx * (hx - r) + (r + out) * math.cos(a), sy * (hy - r) + (r + out) * math.sin(a)))
    return o


def bandeau(k, dedans, dehors, z0, z1, mat, dessous=True):
    """Un bandeau qui fait le tour d'un pont : son devant (lisse dans les angles), son dessus, son dessous."""
    n, u = len(dehors), 0.0
    v = [(x, y, z0) for x, y in dehors] + [(x, y, z1) for x, y in dehors] + [(x, y, z1) for x, y in dedans] + [(x, y, z0) for x, y in dedans]
    f = []
    for i in range(n):
        j = (i + 1) % n
        l = math.dist(dehors[i], dehors[j])
        if l < 1e-3:
            continue
        f.append(((i, j, n + j, n + i), mat, 1, [(u, z0), (u + l, z0), (u + l, z1), (u, z1)]))
        f.append(((n + i, n + j, 2 * n + j, 2 * n + i), mat, 0, None))
        if dessous:
            f.append(((3 * n + i, 3 * n + j, j, i), mat, 0, None))
        u += l
    raw(k, v, f)


def filet(k, w, z0, z1, out, x=0.0):
    """La faille : une fente etroite et profonde, toute de bronze, sans lampe. La nuit le programme dore de lui-meme le bronze qui voit peu
    le ciel (cleft_light) ; une LAMP, elle, y est rouge et bat comme un feu d'avion des 150 m."""
    w = max(w, .9)
    nu(k, x - w, x + w, z0, z1, out, TRIM)
    for e in (-1, 1) if k.near else ():
        u, v = sorted((x + e * w, x + e * (w + .7)))
        lame_(k, u, v, z0, z1, out + w * 3.2, TRIM, deep=0, faces=4)


def allege(k, x0, x1, z0, z1, out, n, mat=TRIM, h=2.2):
    """Une colonne de fenetres coupee d'alleges de bronze."""
    nu(k, x0, x1, z0, z1, out, BANDS)
    for i in range(1, n) if k.near else ():
        z = lerp(z0, z1, i / n)
        lame_(k, x0, x1, z - h / 2, z + h / 2, out + .7, mat, deep=-out, faces=4)


def coupe(o, x0, x1):
    """Un contour convexe coupe entre deux verticales."""
    for lim, g in ((x0, 1), (x1, -1)):
        out = []
        for a, b in zip(o, o[1:] + o[:1]):
            da, db = (a[0] - lim) * g, (b[0] - lim) * g
            if da >= 0:
                out.append(a)
            if da * db < 0:
                t = da / (da - db)
                out.append((lerp(a[0], b[0], t), lerp(a[1], b[1], t)))
        o = out
    return o


def ruban(k, o, z0, z1, mat):
    """Un ruban de fenetres autour d'un pont, sans epaisseur."""
    v, f, u, n = [(x, y, z0) for x, y in o] + [(x, y, z1) for x, y in o], [], 0.0, len(o)
    for i in range(n):
        j = (i + 1) % n
        l = math.dist(o[i], o[j])
        if l > 1e-3:
            f.append(((i, j, n + j, n + i), mat, 1, [(u, z0), (u + l, z0), (u + l, z1), (u, z1)]))
            u += l
    raw(k, v, f)


# ---- The towers ----

def tour17(k, p, s):
    """La ziggourat : trois grands degres trapus aux angles pleins ; de chaque cote un eventail de rayons droits descend d'un large temple."""
    q = forme("deco_tour17", k.lod)
    W, Z, C, F = [102, 82, 61], [78, 136, 184], [23, 19, 15], 226
    masse(k, sombre(q["masse"]), 300)
    with laid(k):
        with kept(k):
            for n in ("rayons", "toit") if k.far else ("rayons", "angles", "socle", "cella", "toit"):
                pose(k, q[n])
            for _ in faces(k):
                for i in range(3):
                    z0, z1 = Z[i - 1] if i else 0, Z[i]
                    h = 4.2 + (F - (z0 + z1) / 2) * .035
                    with face(k, W[i] - 5 if k.near else W[i] + 2 if not k.far else 104.6):
                        if k.far:
                            if i == 0:
                                nu(k, -6, 6, 0, 134, 0, TRIM)
                                filet(k, 1.6, 30, 130, .4)
                            continue
                        # La faille : du bronze, une fente profonde.
                        o = k.by(5.5, 1, 1)
                        lame_(k, -h, h, z0, z1 + 4, o, TRIM, faces=4)
                        filet(k, 1.1, z0 + 3 if i else 56, z1 - 5, o + .5)
                        # La corniche du degre : une seule horizontale, pierre et filet de bronze.
                        c = W[i] - C[i]
                        o = k.by(6.6, 3, 1)
                        for e in (-1, 1):
                            u, v = sorted((e * h, e * (c + .5)))
                            lame_(k, u, v, z1 - 5, z1 + 3, o, STONE, faces=5)
                            lame_(k, u, v, z1 - 9, z1 - 6.5, o - .6, TRIM, faces=5)
                # Le temple : six grosses colonnes par face, la cella eclairee entre elles.
                with face(k, 28):
                    if not k.far:
                        for x in (-32, -20, -8, 8, 20, 32) if k.near else (-32, -11, 11, 32):
                            pile(k, x, 6.4, 202, 250, 7.4, TRIM, "rien", 0, "pan" if k.near else "plat")
                        for x in (-14, 0, 14):
                            nu(k, x - 3.2, x + 3.2, 204, 246, .5, BANDS)
        if k.far:
            return
        for _ in faces(k):
            with face(k, W[0]):
                porte(k, 0, 25, 56, 6)
            if not k.near:
                continue
            with face(k, 37):
                nu(k, -31, 31, 250.5, 262, .4, MACHINE)
                for x in range(-24, 25, 12):
                    chevron(k, x, 252, 11, 6, 2.8, 1.2, STONE)
            # Entre les rayons, des pans calmes, une colonne de fenetres qui suit le rayon.
            for i in range(3):
                # Au milieu de chaque rayon, une arete de bronze.
                with face(k, W[i]):
                    y0, y1, c = Z[i - 1] if i else 0, Z[i] + 4, W[i] - C[i] - 1
                    for a in (.235, .49, .78, 1.06):
                        for e in (-1, 1):
                            t = math.tan(a)
                            l = lambda y: .5 + (F - y) * .008
                            o = coupe([(e * t * (F - y0) - l(y0), y0 + .5), (e * t * (F - y0) + l(y0), y0 + .5), (e * t * (F - y1) + l(y1), y1), (e * t * (F - y1) - l(y1), y1)], -c, c)
                            if len(o) > 2:
                                poly(k, o, .9, TRIM)
                z0, z1, c = Z[i - 1] if i else 0, Z[i] - 9, W[i] - C[i] - 1.5
                with face(k, W[i] - 5):
                    for a in (.12, .36, .63, .915, 1.22):
                        for e in (-1, 1):
                            t, w = math.tan(a), 2.8 if a < .2 else 6.4
                            o = [(e * t * (F - z0) - w * (F - z0) / 100, z0 + .5), (e * t * (F - z0) + w * (F - z0) / 100, z0 + .5), (e * t * (F - z1) + w * (F - z1) / 100, z1), (e * t * (F - z1) - w * (F - z1) / 100, z1)]
                            o = coupe(o, -c, c)
                            if len(o) > 2:
                                raw(k, [(x, y, .5) for x, y in o], [(tuple(range(len(o))), BANDS, 0, None)])


def tour18(k, p, s):
    """La fontaine : un fut clair aux angles nus ; sur chacun des quatre axes tombent quatre grandes nappes en eventail, ourlees de bronze."""
    q = forme("deco_tour18", k.lod)
    T, B, L, X = [272, 204, 134, 66], [198, 126, 54, 0], [22, 32, 43, 56], [62, 78, 95, 112]
    masse(k, q["masse"], 360)

    def eventail(w, haut, pied, out, mat, sol=True, h=None):
        """Une nappe : de larges plumes nees d'un meme pied, en relief a deux pans, sous un ourlet de bronze a redents."""
        h = h or w * 1.05
        zc = haut - h
        c = lambda x, z, f=0.0: (x * w - math.copysign(f, x), zc + z * h - f)
        S = [(1, 0), (1, .45), (.66, .45), (.66, .78), (.32, .78), (.32, 1), (-.32, 1), (-.32, .78), (-.66, .78), (-.66, .45), (-1, .45), (-1, 0)]
        t = w * .055
        if sol:
            bas_ = pied
            for x, z in ((1, .45), (.66, .78), (.32, 1)):
                nu(k, -x * w + t, x * w - t, bas_, zc + z * h - t, .4, MACHINE)
                bas_ = zc + z * h - t
        # Les plumes, larges : une par redent et une au flanc.
        fz = pied - (haut - pied) * .12
        bas = (pied + (zc + .45 * h - pied) * .42 - zc) / h
        for e in (-1, 1):
            for (xa, za), (xb, zb) in (((.30, 1), (.05, 1)), ((.63, .78), (.35, .78)), ((.98, .45), (.69, .45)), ((1, bas), (1, .33))):
                a_, b_ = c(e * xa, za, t), c(e * xb, zb, t)
                if a_[1] < pied + 2:
                    continue
                d_ = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
                q_ = [(x * .15, max(lerp(fz, z, .15), pied + .2)) for x, z in (a_, b_, d_)]
                v = [(*a_, .4), (*b_, .4), (*d_, out), (*q_[1], .4), (*q_[0], .4), (*q_[2], out * .5)]
                f = [(4, 0, 2, 5), (5, 2, 1, 3), (0, 1, 2)]
                raw(k, v, [(x if e > 0 else x[::-1], mat, 0, None) for x in f])
        # L'ourlet : une bande a chaque cote des redents.
        o = out + 1.0
        if not k.near:
            for x, z in ((.32, 1), (1, .45)):
                lame_(k, -x * w, x * w, zc + z * h - t, zc + z * h + .6, o, TRIM, 1.0, faces=4)
            return
        for (xa, za), (xb, zb) in zip(S, S[1:]):
            (x0, y0), (x1, y1) = (xa * w, zc + za * h), (xb * w, zc + zb * h)
            if za == zb:
                lame_(k, min(x0, x1), max(x0, x1), y0 - t, y0 + .6, o, TRIM, 1.0, faces=5)
            else:
                g = 1 if xa > 0 else -1
                u, v = sorted((x0 + g * .6, x0 - g * t))
                lame_(k, u, v, pied if abs(xa) == 1 else min(y0, y1) - t, max(y0, y1) - t, o - .05, TRIM, 1.0, faces=3)
    with laid(k):
        with kept(k):
            pose(k, q["couronne"])
            for _ in faces(k):
                for i in range(4):
                    with face(k, X[i] if not k.far else X[i] - 1.6):
                        if k.far:
                            if i in (1, 3):
                                nu(k, -8, 8, B[i], T[i] - 9, 0, TRIM)
                            continue
                        eventail(L[i], T[i], B[i], 4.4, STONE, sol=k.near)
                        if i < 3:
                            filet(k, k.by(1.0, 1.6, 2), B[i] + 1, T[i] - L[i] * .12, k.by(4.8, 5.2, 5))
        if k.far:
            return
        for _ in faces(k):
            with face(k, 41):
                if k.near:
                    eventail(24, 342, 306, 3.0, TRIM, h=34)
            with face(k, X[3]):
                porte(k, 0, 24, 44, 6.6)
            # Les flancs des nappes : une ou deux colonnes de fenetres.
            for i in range(1, 4):
                z0 = T[i + 1] - .52 * L[i + 1] if i < 3 else 6
                z1 = T[i] - .60 * L[i] - 7
                for x in ((67.5,), (66, 81), (106,))[i - 1]:
                    for e in (-1, 1):
                        with k.wall((x, e * L[i]), (x - e, e * L[i])):
                            allege(k, -3.6, 3.6, max(z0, 48) if i < 3 else 34, z1 if i < 3 else 36, .4, max(1, round((z1 - z0) / 18)), h=3)
            # Le fut : entre l'axe et l'angle nu, deux colonnes de fenetres a alleges.
            with face(k, 57):
                for e in (-1, 1):
                    for x, z in ((29.5, 246), (39.5, 236)):
                        a, b = sorted((e * x - 4, e * x + 4))
                        allege(k, a, b, 48, z, .4, 12, h=3)
                        lame_(k, a - 1, b + 1, z, z + 4, 1.4, TRIM, faces=5)
            with face(k, 50):
                for e in (-1, 1):
                    a, b = sorted((e * 32.5 - 5, e * 32.5 + 5))
                    allege(k, a, b, 258, 280, .4, 2)
            # Le socle : des pans nus, de hautes fentes.
            with face(k, 100):
                for e in (-1, 1):
                    for x in (68, 80):
                        nu(k, e * x - 2.6, e * x + 2.6, 3, 24, .4, BANDS)
                    a, b = sorted((e * 60, e * 90))
                    lame_(k, a, b, 26.5, 29, 1, TRIM, faces=5)


def large6(k, p, s):
    """L'hotel de ville : deux ailes et deux avant-corps montent en escalier vers un corps central, sous une couronne octogonale de bronze."""
    q = forme("deco_large6", k.lod)
    masse(k, sombre(q["masse"]), 380)

    def axe(y, w, z0, z1, porte_=False):
        """La faille, sur un mur : bronze, deux cannelures, une fente profonde."""
        with k.wall((0, -y), (1, -y)):
            o = k.by(1.5, 5, 4)
            if k.far:
                nu(k, -w * .6, w * .6, z0, z1, o + 1, TRIM)
                return filet(k, 1.6, z0 + 4, z1 - 6, o + .5)
            lame_(k, -w / 2, w / 2, z0, z1 + 3, o, TRIM, faces=4)
            filet(k, w * .07, z0 + 3, z1 - 5, o + .5)
            for g in (-1, 1) if k.near else ():
                pile(k, g * w * .23, w * .13, z0, z1 + 8, 4.4, TRIM, "pointe", 8)
                pile(k, g * w * .42, w * .17, z0, z1 + 3, 6.0, STONE, "gradins", 9)
    with laid(k):
        with kept(k):
            for n in ("pylones", "frise", "toit"):
                if n in q and not (k.far and n == "pylones"):
                    pose(k, q[n])
            for t in (0, math.pi):
                with k.at(turn=t):
                    axe(50, 13, 252, 286)
                    axe(72, 16, 150, 226)
                    if not k.far:
                        axe(98, 15, 116, 150)
                        axe(124, 14.4, 84, 116)
                    axe(148, 14, 50, 84)
        if k.far:
            return
        for t in (0, math.pi):
            with k.at(turn=t):
                # Le corps, ses ailes, ses avant-corps, de face.
                with k.wall((0, -72), (1, -72)):
                    travees(k, -56, 56, 148, 226, 7, axe=True)
                for e in (-1, 1):
                    m = lambda a, b: (a, b) if e > 0 else (-b, -a)
                    for y, a, b, z0, z1, n, c in ((60, 76, 104, 50, 182, 2, 6), (52, 104, 128, 50, 146, 1, 9), (44, 128, 148, 50, 108, 1, 8)):
                        with k.wall((0, -y), (1, -y)):
                            travees(k, *m(a, b), z0, z1, n, coins=(0, c) if e > 0 else (c, 0))
                    for y, a, b, z0, z1, n, c in ((98, 7.5, 52, 116, 150, 2, 12), (124, 7.2, 44, 84, 116, 2, 11), (148, 7, 36, 0, 84, 1, 13)):
                        with k.wall((0, -y), (1, -y)):
                            travees(k, *m(a, b), z0, z1, n, coins=(0, c) if e > 0 else (c, 0))
                    # Les flancs des avant-corps, vus des cours.
                    for x, a, b, z0, z1, n in ((52, 72, 98, 50, 150, 2), (44, 98, 124, 50, 116, 2), (36, 124, 148, 50, 84, 2)):
                        with k.wall((e * x, 0), (e * x, e)):
                            travees(k, *((-b, -a) if e > 0 else (a, b)), z0, z1, n)
                # Le corps et les ailes, de cote.
                with k.wall((72, 0), (72, 1)):
                    travees(k, -56, 56, 182, 226, 7)
                with k.wall((104, 0), (104, 1)):
                    travees(k, -60, 60, 146, 182, 5, coins=(12, 12))
                with k.wall((128, 0), (128, 1)):
                    travees(k, -52, 52, 108, 146, 5, coins=(11, 11))
                with k.wall((148, 0), (148, 1)):
                    travees(k, -44, 44, 0, 108, 5, coins=(13, 13))
                with k.wall((0, -150), (1, -150)):
                    porte(k, 0, 29, 51, 8.4)
                # Le socle : de grands pans pleins, une fente entre deux.
                for a in (0, math.pi / 2):
                    with k.at(turn=a):
                        with k.wall((0, -150), (1, -150)):
                            for x in (-81, -61, 61, 81):
                                pile(k, x, 15, 0, 50 if abs(x) > 70 else 56, 3.4, STONE, "gradins", 9)
                            for e in (-1, 1):
                                lame_(k, e * 66 - 29 , e * 66 + 29, 43, 49, 1.6, TRIM, faces=5)
                                for x in (48, 71, 92):
                                    nu(k, e * x - 1.8, e * x + 1.8, 4, 40, .4, MACHINE)
                        for e in (-1, 1):
                            with k.wall((0, -131), (1, -131)):
                                lame_(k, e * 113 - 17.5, e * 113 + 17.5, 32, 37, 1.6, TRIM, faces=5)
                                for x in (103.5, 121):
                                    pile(k, e * x, 15, 0, 38 if x > 110 else 44, 3.4, STONE, "gradins", 8)
        # L'attique : des eclairs de bronze entre les pylones.
        for _ in faces(k):
            with face(k, 62):
                for x in (-36, -24, -12, 0, 12, 24, 36) if k.near else ():
                    chevron(k, x, 232, 11.4, 9, 3.4, 1.4, TRIM)
        # La couronne : a chaque angle une pile, entre deux de hautes baies ; sur la frise, des eclairs de pierre.
        R = 50 / math.cos(math.pi / 8)
        for i in range(8):
            with k.at(turn=math.pi / 4 * i + math.pi / 8):
                with k.wall((R - 1.6, 0), (R - 1.6, 1)):
                    pile(k, 0, 11, 238, 312, 5.4, STONE, "gradins", 15, "pan", back=6)
            with k.at(turn=math.pi / 4 * i):
                with k.wall((50, 0), (50, 1)):
                    for x in (-10.4, 10.4) if i % 4 == 2 else (-10.4, -3.5, 3.5, 10.4):
                        pile(k, x, 2.4, 244, 292, 2.0, TRIM if k.near else MACHINE, "rien")
                    if i % 4 != 2:
                        for x in (-7, 0, 7) if k.near else ():
                            nu(k, x - 2.4, x + 2.4, 254, 288, .4, BANDS)
                with k.wall((52.5, 0), (52.5, 1)):
                    for x in (-10.5, 0, 10.5) if k.near else ():
                        chevron(k, x, 295, 9.6, 7, 3.2, 1.5, STONE)


def large8(k, p, s):
    """La paquebot : cinq ponts aux angles pleins et ronds, rayes de bandeaux, contre une haute lame verticale de pierre et de bronze."""
    q = forme("deco_large8", k.lod)
    X, Y = [143, 130, 103, 77, 54], [138, 116, 95, 75, 57]
    Z = [54, 182, 264, 316, 346]
    A, B = [146, 126, 108, 92, 76, 58, 40], [70, 196, 300, 392, 446, 484, 506]
    masse(k, sombre(q["masse"]), 540)
    with laid(k):
        with kept(k):
            for n in ("ame", "joues", "aileron"):
                if n in q and not (k.far and n == "ame"):
                    pose(k, q[n])
            # La faille : une fente de bronze sur la tranche de l'aileron, de la porte a la crete.
            for t in (0, math.pi):
                with k.at(turn=t):
                    for i in range(7) if not k.far else (1, 3):
                        y = A[i] + 2 if not k.far else (118.4, 93.4)[i > 1]
                        with k.wall((0, -y), (1, -y)):
                            z0 = max(B[i - 1] + 14, 60) if i else 0
                            if i:
                                filet(k, k.by(.8, 1.2, 2), z0, B[i] + (4 if i < 6 else -2), .4)
        if k.far:
            return
        # Les ponts.
        for i in range(5):
            z0, z1, r = Z[i - 1] if i else 0, Z[i], .6 * Y[i]
            c = 8 if i < 3 else 7
            o = lambda out: pont(X[i], Y[i], r, k.by(c, 3, 1), out)
            if not k.near:
                m = max(1, round((z1 - z0) / 28))
                for j in range(m):
                    z = lerp(z0, z1, (j + .5) / m)
                    a = o(2.5)
                    for u, w in zip(a, a[1:] + a[:1]):
                        if math.dist(u, w) > 1:
                            raw(k, [(*u, z - 3), (*w, z - 3), (*w, z + 3), (*u, z + 3)], [((0, 1, 2, 3), MACHINE, 0, None)])
                continue
            # Tout en haut un parapet, dessous trois filets de bronze, puis des bandeaux de pierre entre des rubans sombres.
            bandeau(k, o(-2), o(2.2), z1 - 6, z1 + 3, STONE)
            for j in range(2 if i > 2 else 3):
                bandeau(k, o(0), o(1.5), z1 - 9.4 - 3 * j, z1 - 8 - 3 * j, TRIM, False)
            top = z1 - (14 if i > 2 else 17)
            if i == 1:
                # La grande coque : au milieu, un etage de bronze entre deux bandeaux hauts.
                z = z0
                for t, g in (("p", 8), ("f", 5), ("p", 8), ("f", 5), ("p", 15), ("b", 13), ("p", 15), ("f", 5), ("p", 8), ("f", 5), ("p", 8), ("f", 5), ("p", 6), ("f", 5)):
                    if t == "p":
                        bandeau(k, o(0), o(2.4 if g > 10 else 1.8), z, z + g, STONE, z > z0)
                        if g > 10:
                            ruban(k, o(2.65), z + 3.5, z + g - 3.5, BANDS)
                    elif t == "f":
                        pass
                    else:
                        bandeau(k, o(0), o(1.2), z + 1.2, z + 3.4, TRIM)
                        ruban(k, o(.25), z + 3.4, z + g - 3.4, BANDS)
                        bandeau(k, o(0), o(1.2), z + g - 3.4, z + g - 1.2, TRIM)
                    z += g
                continue
            m = max(1, round((top - z0) / 12.5))
            h = (top - z0) / m
            for j in range(m):
                bandeau(k, o(0), o(1.8), z0 + h * j if j else z0, z0 + h * (j + .58), STONE, j > 0)
                if i > 0:
                    ruban(k, o(2.05), z0 + h * (j + .10), z0 + h * (j + .48), BANDS)
        hz = lambda y: max([z for z, b in zip(Z, Y) if b > y + 1], default=0)
        for t in (0, math.pi):
            with k.at(turn=t):
                # De face : l'ame de verre sombre, ses meneaux ; les joues finissent en piles a gradins.
                for i in range(7):
                    z0, z1 = (B[i - 1] if i else 0), B[i]
                    with k.wall((0, -A[i] + 5), (1, -A[i] + 5)):
                        for e in (-1, 1) if i != 5 else ():
                            nu(k, e * 8 - 4.5, e * 8 + 4.5, z0 + (2 if i else 60), z1 - 6, .4, BANDS)
                            pile(k, e * 8, 1.6, z0 - 6 if i else 0, z1 - 1, 2.2, TRIM, "pointe", 5)
                    if i < 5:
                        with k.wall((0, -A[i] + 1.5), (1, -A[i] + 1.5)):
                            for e in (-1, 1):
                                pile(k, e * 16.5, 6.4, z0 - 6 if i else 0, z1 + 3, 3.4, STONE, "gradins", 12)
                # Le soleil de la proue, qui tourne l'angle avec ceux des flancs.
                with k.wall((0, -56.5), (1, -56.5)):
                    nu(k, -20.6, 20.6, 445.5, 483, .5, MACHINE)
                    lame_(k, -22, 22, 440, 445.5, 2.6, TRIM, faces=5)
                    lame_(k, -21, 21, 480.5, 484.3, 1.6, STONE, faces=5)
                    rayons(k, 0, 446, 0, 12 if k.near else 6, 3.0, TRIM, 12, 168, w=.075, r0=.12, court=.74, box=(19.5, 36))
                with k.wall((0, -146), (1, -146)):
                    porte(k, 0, 34, 54, 3.2)
                # De cote : la lame, ses piles et ses bandes sombres ; en tete un soleil a rayons droits.
                with k.wall((21, 0), (21, 1)):
                    travees(k, -58, 58, 344, 438, 7, out=3.0, tete=5)
                    nu(k, -57, 57, 444, 482.5, .5, MACHINE)
                    rayons(k, 0, 446, 0, 17 if k.near else 7, 2.6, TRIM, 6, 174, w=.06, r0=.12, court=.62, box=(55, 36))
                    lame_(k, -58, 58, 440, 445.5, 2.6, TRIM, faces=5)
                    with k.at(0, 0, -8):
                        for y in range(-3, 4):
                            pile(k, y * 11.5, 6.2, 482, 503 - 3 * abs(y), 2.6, TRIM, "pointe", 10, "prou")
                    for e in (-1, 1):
                        for a, b, z in ((58, 76, 446), (76, 92, 392), (92, 108, 300), (108, 126, 196)):
                            z0 = hz(b) - 2
                            travees(k, *((a, b) if e > 0 else (-b, -a)), z0, z, 1, out=2.6, coins=(0, 6) if e > 0 else (6, 0), tete=6)
