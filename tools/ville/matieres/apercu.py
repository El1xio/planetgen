"""Planche d'une matière : éclairée, répétée 2 x 2, puis de près ; à côté, celle qu'elle remplacerait."""
import math

import numpy as np

# Colours near those the city gives them: (matter, its metal).
HUES = {"plaques": ((0.30, 0.28, 0.255), (0.30, 0.29, 0.27)), "pierre": ((0.43, 0.385, 0.33), (0.26, 0.17, 0.095)), "bandeaux": ((0.33, 0.305, 0.27), (0.26, 0.19, 0.12)),
        "toits": ((0.36, 0.325, 0.28), (0.30, 0.29, 0.27)), "coque": ((0.31, 0.30, 0.285), (0.31, 0.30, 0.28)), "piliers": ((0.40, 0.355, 0.30), (0.26, 0.17, 0.095)), "dalles": ((0.27, 0.245, 0.215), (0.27, 0.18, 0.10)), "terrasses": ((0.42, 0.41, 0.39), (0.42, 0.41, 0.39)), "equipements": ((0.42, 0.41, 0.39), (0.42, 0.41, 0.39)), "fonds": ((0.20, 0.185, 0.17), (0.21, 0.20, 0.185))}


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def light(a, b, hue, night=False, sun=(-0.62, 0.55, 0.56), eye=(0.0, 0.0, 1.0)):
    """Rows from the bottom, as in the files. Shaded much as the program does."""
    a, b = a.astype(np.float32) / 255.0, b.astype(np.float32) / 255.0
    tone, ao, rough, glass = (a[..., i, None] for i in range(4))
    metal, own = b[..., 2, None], b[..., 3, None]
    lean = (b[..., :2] - 0.5) * 2.0
    lean = lean * (1.0 - glass) + glass * (np.concatenate([np.modf(own * 7.3)[0], np.modf(own * 13.7)[0]], -1) - 0.5) * 0.06
    n = unit(np.concatenate([lean, np.ones_like(tone)], -1))
    sun, eye = unit(np.array(sun, np.float32)), unit(np.array(eye, np.float32))
    half = unit(sun + eye)
    stone, bronze = (np.array(h, np.float32) for h in hue)
    alb = stone + (bronze - stone) * metal * 0.75
    alb = alb * np.clip(0.36 + 1.28 * tone, 0, 1.6)
    alb = alb * (1 - glass) + np.array([0.014, 0.018, 0.022], np.float32) * glass
    metal = metal * (1 - glass)
    rough = rough * (1 - glass) + 0.10 * glass
    f0 = 0.04 + (alb - 0.04) * metal
    ndl, ndh = np.clip((n * sun).sum(-1, keepdims=True), 0, 1), np.clip((n * half).sum(-1, keepdims=True), 0, 1)
    ndv = np.clip((n * eye).sum(-1, keepdims=True), 0.05, 1)
    q = np.maximum(rough, 0.08) ** 4
    d = q / (math.pi * (ndh * ndh * (q - 1) + 1) ** 2)
    k = 0.5 * rough ** 2
    vis = 0.25 / ((ndl * (1 - k) + k) * (ndv * (1 - k) + k))
    fres = f0 + (1 - f0) * (1 - ndv) ** 5
    day = np.array([3.4, 3.0, 2.45], np.float32) * (0.0 if night else 1.0)
    sky = np.array([0.50, 0.58, 0.72], np.float32) * (0.05 if night else 1.0)
    shade = np.clip(ao * 1.25 - 0.10, 0, 1)
    c = (alb / math.pi * (1 - metal) + np.minimum(d * vis, 6.0) * fres) * ndl * day * shade
    c = c + alb * (1 - metal) * sky * ao * (0.8 + 0.2 * n[..., 1:2]) + fres * sky * ao * (1.1 - 0.6 * rough)
    if night:
        c = c + glass * np.array([1.0, 0.60, 0.27], np.float32) * (own < 0.45) * (0.4 + 1.6 * own)
    c = c * 1.15
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14)
    return (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


def half(x):
    x = x.astype(np.float32)
    return ((x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4).astype(np.uint8)


def old(path):
    """The tile in service, from the picture city_looks.rs writes of its channels."""
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(path)
    x = np.asarray(f.read_image(oiio.UINT8)).reshape(f.spec().height, f.spec().width, -1)[..., 0]
    f.close()
    s = x.shape[1] // 4
    pick = lambda r: np.stack([x[r * s:(r + 1) * s, i * s:(i + 1) * s][::-1] for i in range(4)], -1)
    return pick(0), pick(1)


def walk(a, b, side, hue, high=1.8, w=1100, h=620, wide=62.0, down=17.0, sun=(0.25, 0.80, 0.42)):
    """The tile laid on the ground and seen by somebody standing on it."""
    s = 2
    f = math.tan(math.radians(wide / 2))
    x, y = np.meshgrid((np.arange(w * s) + 0.5) / (w * s) * 2 - 1, 1 - (np.arange(h * s) + 0.5) / (h * s) * 2)
    t = math.radians(down)
    d = np.stack([x * f, math.cos(t) + y * f * h / w * math.sin(t), -math.sin(t) + y * f * h / w * math.cos(t)], -1).astype(np.float32)
    k = high / np.maximum(-d[..., 2], 1e-3)
    p = d[..., :2] * k[..., None] / side * a.shape[0] + 300.5 - 0.5
    i = np.floor(p).astype(int)
    q = (p - i).astype(np.float32)
    n = a.shape[0]
    def pick(m):
        g = lambda u, v: m[(i[..., 1] + v) % n, (i[..., 0] + u) % n].astype(np.float32)
        u, v = q[..., 0, None], q[..., 1, None]
        return (g(0, 0) * (1 - u) + g(1, 0) * u) * (1 - v) + (g(0, 1) * (1 - u) + g(1, 1) * u) * v
    c = light(pick(a), pick(b), hue, sun=sun, eye=-d).astype(np.float32)
    sky = np.array([150, 170, 195], np.float32)
    far = np.where(d[..., 2] < -0.002, np.exp(-k / 400.0), 0.0)[..., None]
    c = c * far + sky * (1 - far)
    return c.reshape(h, s, w, s, 3).mean((1, 3)).astype(np.uint8)


def shuffled(job, x, rows, seed=5):
    """A wall two tiles wide of its cases, picked and turned round as the program does (`moved`, ground_city_tones.wgsl)."""
    n, r = x.shape[0], np.random.default_rng(seed)
    cw, ch = (c / job["side"] for c in job["case"])
    nx, ny = round(1 / cw), round(1 / ch)
    v, u = np.mgrid[0:2 * n, 0:2 * n] / n
    row = np.floor(v / ch).astype(int)
    if job["nom"] in ("plaques", "toits"):
        u = u + r.integers(0, 4, 2 * ny)[row] * 0.25 * cw
    col = np.floor(u / cw).astype(int)
    pick, floor_, back, down = r.integers(0, nx, (2 * ny, 3 * nx)), r.integers(0, ny, (2 * ny, 3 * nx)), r.random((2 * ny, 3 * nx)) < 0.5, r.random((2 * ny, 3 * nx)) < 0.5
    if job["nom"] == "piliers":
        pick[:], back[:] = pick[:1], back[:1]
    if job["nom"] == "bandeaux":
        floor_[:] = floor_[:, :1]
    lu, lv = u - col * cw, v - row * ch
    lu = np.where(back[row, col], cw - lu, lu)
    if job["nom"] == "toits":
        lv = np.where(down[row, col], ch - lv, lv)
    s, t = pick[row, col] * cw + lu, floor_[row, col] * ch + lv
    if job["nom"] == "piliers":
        feet = np.array([[0, 1, 3, 4], [0, 2, 3, 5], [0, 1, 3, 5]])
        t = t + feet[pick[row, col], r.integers(0, 4, (2 * ny, 3 * nx))[row, col]] / 6
    i, j = np.floor(np.clip(s, 0, 0.99999) * n).astype(int), np.floor(t * n).astype(int) % n
    out = x[j, i].copy()
    if rows:
        out[..., 0] = np.where(back[row, col], 255 - out[..., 0], out[..., 0])
        if job["nom"] == "toits":
            out[..., 1] = np.where(down[row, col], 255 - out[..., 1], out[..., 1])
        out[..., 3] = np.floor(np.modf(out[..., 3] / 255.0 + pick[row, col] * 0.13 + col * 0.379 + row * 0.217)[0] * 255)
    return out


def sheet(job, a, b):
    from patine import write
    hue = HUES[job["nom"]]
    rows = []
    for x, y in ([(a, b)] + ([old(job["ancien"])] if job.get("ancien") else [])):
        day, dark = light(x, y, hue)[::-1], light(x, y, hue, True)[::-1]
        two, night = half(np.tile(day, (2, 2, 1))), half(np.tile(dark, (2, 2, 1)))
        if not rows and job.get("case"):
            wall = shuffled(job, x, False), shuffled(job, y, True)
            two, night = half(light(*wall, hue)[::-1]), half(light(*wall, hue, True)[::-1])
        write(job["apercu"] + ("_lit.png" if not rows else "_old.png"), day)
        rows.append(np.concatenate([two, np.kron(day[330:842, 330:842], np.ones((2, 2, 1), np.uint8)), night], 1))
        if job["sky"][2] == 1.0:
            write(job["apercu"] + f"_pied{len(rows)}.png", np.ascontiguousarray(walk(x, y, job["side"], hue)))
    write(job["apercu"] + ".png", np.concatenate(rows, 0))
    c = np.concatenate([np.concatenate([x[::-1, :, i] for i in range(4)], 1) for x in (a, b)], 0)
    write(job["apercu"] + "_raw.png", half(np.repeat(c[..., None], 3, -1)))
