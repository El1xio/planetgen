"""Les 50 bâtiments modulaires, lus par plan.py et sol.py. python formes.py : les retaille avec sculta (modules/*.sculta, mots.sculta) et
écrit formes.npz, livré avec le générateur ; sculta n'est donc pas nécessaire pour refaire les îlots. Règle d'emboîtement : REGLE.md."""
import glob, os, random, re, subprocess, sys, tempfile, zlib
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
U = 3.0  # la maille, mètres
MATIERES = dict(PIERS=30, PLATES=31, STONE=32, BANDS=33, ROOF=34, DECK=35, TRIM=37, MACHINE=38, UNDER=39)
FROIDE, CHAUDE, VITRE = 11, 12, (.78, .43)  # comme dans recettes_acier_da.py


def traverse(T, x, y):
    """Les hauteurs où la verticale de chaque point (x, y) perce les triangles T."""
    out = [[] for _ in x]
    for t in T:
        d = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])
        if abs(d) < 1e-7:
            continue
        u = ((x - t[0, 0]) * (t[2, 1] - t[0, 1]) - (y - t[0, 1]) * (t[2, 0] - t[0, 0])) / d
        v = ((y - t[0, 1]) * (t[1, 0] - t[0, 0]) - (x - t[0, 0]) * (t[1, 1] - t[0, 1])) / d
        for k in np.nonzero((u >= 0) & (v >= 0) & (u + v < 1))[0]:
            out[k].append(t[0, 2] + u[k] * (t[1, 2] - t[0, 2]) + v[k] * (t[2, 2] - t[0, 2]))
    return out


def volume(corps, n):
    """Maille pleine si ses quatre sondes le sont toutes : deux pentes complémentaires ne se gênent donc pas."""
    V, z = np.ones(n, bool), np.arange(n[2]) * U + .45
    i, j = [a.ravel() for a in np.meshgrid(range(n[0]), range(n[1]), indexing="ij")]
    for dx, dy in ((1.19, 1.21), (1.81, 1.18), (1.22, 1.79), (1.78, 1.83)):
        s = np.zeros(n, bool)
        for T in corps:
            for k, zs in enumerate(traverse(T, i * U + dx, j * U + dy)):
                s[i[k], j[k]] |= np.searchsorted(np.sort(zs), z) % 2 == 1
        V &= s
    return V


def fenetres(corps, V, R):
    """De petites vitres rares, en grappes, sur les faces verticales : quatre coins chacune, à 4 cm du mur."""
    F, out = {}, []
    for T in corps:
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
        a = np.linalg.norm(n, axis=1)
        n /= np.maximum(a, 1e-9)[:, None]
        for t, m, s in zip(T, n, a):
            if s > .5 and abs(m[2]) < .01:
                F.setdefault((round(m[0], 2), round(m[1], 2), round(float(m @ t[0]), 1)), []).append(t)
    for (a, b, d), ts in F.items():
        nr = np.array((a, b, 0.))
        nr /= np.linalg.norm(nr)
        u, ts = np.array((-nr[1], nr[0], 0)), np.array(ts)
        d, P = float(nr @ ts[0, 0]), np.stack([ts @ u, ts[:, :, 2]], -1)
        lo, hi = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)
        if hi[0] - lo[0] < 5 or hi[1] - lo[1] < 7:
            continue

        def dans(x, y):
            e = [(P[:, (k + 1) % 3, 0] - P[:, k, 0]) * (y - P[:, k, 1]) - (P[:, (k + 1) % 3, 1] - P[:, k, 1]) * (x - P[:, k, 0]) for k in range(3)]
            return bool((((e[0] >= -1e-6) & (e[1] >= -1e-6) & (e[2] >= -1e-6)) | ((e[0] <= 1e-6) & (e[1] <= 1e-6) & (e[2] <= 1e-6))).any())
        gr = {}
        for x in np.arange(lo[0] + 2.2, hi[0] - 1.6, 1.8):
            for z in np.arange(max(4, np.ceil(lo[1] / 4) * 4) + 2.3, hi[1] - 2.2, 4.):
                q = gr.setdefault((int((x - lo[0]) // 11), int(z // 16)), (R.choice((.0, .0, .0, .05, .25, .4)), R.random() < .6))
                if R.random() > q[0] or not all(dans(x + i, z + j) for i in (-1.3, 0, 1.3) for j in (-1.1, 1.1)):
                    continue
                p = nr * d + u * x + np.array((0, 0, z))
                o = np.floor((p + nr * 1.2) / U).astype(int)
                if (o >= 0).all() and (o < V.shape).all() and V[tuple(o)]:
                    continue
                out.append((CHAUDE if q[1] else FROIDE, [p + nr * .04 + u * s * VITRE[0] + np.array((0, 0, t * VITRE[1])) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    return out


def tailler():
    sys.path.insert(0, os.path.join(ICI, "..", "sculta"))
    from faire import lire_glb, outil
    mots, T = open(ICI + "/mots.sculta", encoding="utf-8").read(), {}
    for f in sorted(glob.glob(ICI + "/modules/*.sculta")):
        nom, src = os.path.basename(f)[:-7], open(f, encoding="utf-8").read()
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([outil(), "eval", "--scene", "--strict", "--no-fs", "--out", d + "/x.glb", "-"], input=mots + src, capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                sys.exit(f"{nom} : {r.stdout}{r.stderr}")
            pieces = lire_glb(d + "/x.glb")
        corps = [np.array([t for _, ts in p for t in ts]) for n, p in pieces.items() if n[0] == "a"]
        hi = np.concatenate(corps).reshape(-1, 3).max(0)
        if re.search(r"\b(sphere|revolve|torus)\(", src):
            sys.exit(f"{nom} : forme ronde")
        V = volume(corps, [int(round(v / U)) for v in hi])
        fen = fenetres(corps, V, random.Random(zlib.crc32(nom.encode())))
        for k, garde in (("c", True), ("h", False)):
            q = [(MATIERES[m], t) for n, p in pieces.items() if (n[0] == "a") == garde for m, ts in p for t in ts]
            T[f"{nom}/{k}"], T[f"{nom}/{k}m"] = np.array([t for _, t in q], np.float32).reshape(-1, 3, 3), np.array([m for m, _ in q], np.uint8)
        T[f"{nom}/V"], T[f"{nom}/p"] = V, np.array("# portique" in src)
        T[f"{nom}/f"], T[f"{nom}/fm"] = np.array([q for _, q in fen], np.float32).reshape(-1, 4, 3), np.array([m for m, _ in fen], np.uint8)
        print(nom, V.shape, len(T[f"{nom}/c"]), "+", len(T[f"{nom}/h"]), "triangles,", len(fen), "fenêtres", flush=True)
    np.savez_compressed(ICI + "/formes.npz", **T)


def lire():
    """nom -> V (ce qu'il occupe, mailles de 3 m), port (enjambe-t-il ?), c et h (corps et habillage, triangles), cm et hm (leurs matières), f et fm (vitres)."""
    z = np.load(ICI + "/formes.npz")
    return {n: dict(V=z[n + "/V"], port=bool(z[n + "/p"]), **{k: z[f"{n}/{k}"] for k in ("c", "cm", "h", "hm", "f", "fm")}) for n in sorted({k.split("/")[0] for k in z.files})}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    tailler()
