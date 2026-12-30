"""L'âge d'un panneau : du moule (relief, occlusions, arêtes, pièces) aux voies que lit le programme.
a : teinte, occlusion, rugosité, vitre. b : pentes, métal, numéro de la pièce éclairée. Ligne 0 : le bas."""
import math
import os

import numpy as np

N = 1024
STONE, BRONZE, GLASS, DARK, CONCRETE, STEEL, NEON, PAINT, MORTAR = range(9)


def noise(seed, side, long, short, fall=1.0, stretch=(1.0, 1.0)):
    """A field without seam nor grid: every wave between `long` and `short` metres, the long ones stronger.
    Mean 0, spread 1. `stretch`: how much longer it runs across, up."""
    r = np.random.default_rng(seed)
    f = np.fft.rfft2(r.standard_normal((N, N)))
    ky, kx = np.meshgrid(np.fft.fftfreq(N, 1.0 / N) * stretch[1], np.fft.rfftfreq(N, 1.0 / N) * stretch[0], indexing="ij")
    k = np.hypot(kx, ky) / side
    k[0, 0] = 1.0
    f *= k ** -(1.0 + fall) * np.exp(-(1.0 / (k * long)) ** 4 - (k * short) ** 2)
    f[0, 0] = 0.0
    out = np.fft.irfft2(f, (N, N)).astype(np.float32)
    return out / out.std()


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def blur(x, px):
    k = np.hypot(*np.meshgrid(np.fft.fftfreq(N), np.fft.rfftfreq(N), indexing="ij"))
    return np.fft.irfft2(np.fft.rfft2(x) * np.exp(-2.0 * (math.pi * k * px) ** 2), (N, N)).astype(np.float32)


def slab(field, part, turn):
    """The field as cut out of the block for each part: a place of its own, turned its own way."""
    y, x = np.mgrid[0:N, 0:N]
    ox, oy = (part * 7919.0 % 1.0 * N).astype(int), (part * 104.7 % 1.0 * N).astype(int)
    q = turn.astype(int)
    a, b = np.where(q % 2 == 0, x, y), np.where(q % 2 == 0, y, x)
    a, b = np.where(q >= 2, -a, a), np.where(q >= 2, b, b)
    return field[(b + oy) % N, (a + ox) % N]


def rain(h, side, seed, deep):
    """How much of the water off the ledges above has run over each place: threads of every length."""
    px = side / N
    broad = noise(seed + 1, side, 3.0, 0.25, 0.6, (1.0, 20.0))
    thin = noise(seed + 2, side, 0.6, 0.05, 0.2, (1.0, 45.0))
    fall = 0.35 + 1.3 * np.exp(0.55 * broad + 0.35 * thin)
    run = np.zeros((N, N), np.float32)
    for i in range(1, int(7.0 / px)):
        lip = step(0.02, deep, np.roll(h, -i, 0) - h)
        run = np.maximum(run, lip * np.exp(-i * px / fall))
    threads = step(-0.9, 1.1, 0.75 * thin + 0.65 * broad)
    return run, run * threads, step(0.9, 2.2, thin - 0.4 * broad) * run


def rooms(own, lit):
    """The number of each window carried a little over its frame: a dark one has no bright rim."""
    own, lit = own.copy(), lit.copy()
    for _ in range(3):
        for d, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            take = np.roll(lit, d, axis) & ~lit
            own[take] = np.roll(own, d, axis)[take]
            lit |= take
    return own


def slopes(g, h, side):
    n = g["turn_soft"].astype(np.float32)
    soft = n[..., :2] / np.maximum(n[..., 2:], 0.2)
    px = side / N
    # (A drop seen straight on has no face to show: the height tells.)
    drop = np.stack([np.roll(h, 1, 1) - np.roll(h, -1, 1), np.roll(h, 1, 0) - np.roll(h, -1, 0)], -1) / (2.0 * px)
    steep = step(0.7, 1.6, np.abs(drop))
    return np.clip(soft * (1.0 - steep) + np.clip(drop, -1.0, 1.0) * steep, -1.0, 1.0)


def age(job):
    g = dict(np.load(job["moule"]))
    side, seed = job["side"], job["graine"] * 100
    f = lambda k, i: g[k][..., i].astype(np.float32)
    kind = np.rint(f("look_sharp", 2)).astype(int)
    part, turn, own = f("look_sharp", 1), f("own_sharp", 1), f("own_sharp", 0)
    h = f("edge_soft", 2)
    lean = job["sky"][2] / math.hypot(*job["sky"])
    shut, far = f("shut_soft", 0), f("shut_soft", 1)
    light = np.clip((0.40 * far + 0.60 * f("shut_soft", 2) / (0.5 + 0.5 * lean)) * (0.55 + 0.45 * shut), 0.0, 1.0)
    edge, broad_edge = 1.0 - f("edge_soft", 0), 1.0 - f("edge_soft", 1)
    # (The program multiplies it by the shade of the whole building: a wall of deep parts must not go black.)
    light = light ** 0.62
    m = dict(side=side, seed=seed, kind=kind, part=part, turn=turn, h=h, shut=shut, far=far, edge=edge, wide=broad_edge,
             tone=f("look_soft", 0), rough=f("stuff_soft", 2), metal=f("stuff_soft", 0), glass=f("stuff_soft", 1), slope=slopes(g, h, side), light=light, own=rooms(own, np.isin(kind, (GLASS, NEON))))
    globals()[job.get("vieillit", job["nom"])](m)
    bare = 1.0 - m["glass"]
    a = np.stack([m["tone"], m["light"], m["rough"], m["glass"]], -1)
    b = np.stack([0.5 + 0.5 * m["slope"][..., 0], 0.5 + 0.5 * m["slope"][..., 1], m["metal"] * bare, m["own"]], -1)
    a, b = np.clip(a, 0.0, 1.0), np.clip(b, 0.0, 1.0)
    print("tone %.3f light %.3f rough %.3f glass %.4f slope %.3f %.3f metal %.3f" % (*a.mean((0, 1)), *b.mean((0, 1))[:3]), flush=True)
    # Few levels where the eye asks for few: the files are half as heavy.
    few = lambda x, n: np.rint(np.rint(x * n) * 255.0 / n)
    a = np.stack([few(a[..., 0], 127), few(a[..., 1], 63), few(a[..., 2], 42), few(a[..., 3], 51)], -1).astype(np.uint8)
    b = np.stack([np.rint(np.rint((b[..., 0] - 0.5) * 84) * 1.5 + 127.5), np.rint(np.rint((b[..., 1] - 0.5) * 84) * 1.5 + 127.5), few(b[..., 2], 31), few(b[..., 3], 255)], -1).astype(np.uint8)
    write(job["sortie"] + "_a.png", a)
    write(job["sortie"] + "_b.png", b)
    # Le relief, mesuré : de 1 m sous le nu du mur (0) à 0,9 m devant (255). Le programme y fait glisser le regard.
    write(job["sortie"] + "_h.png", np.rint(np.clip((h + 1.0) / 1.9, 0.0, 1.0) * 255.0).astype(np.uint8)[..., None])
    if job.get("apercu"):
        import apercu
        apercu.sheet(job, a, b)


def write(path, a):
    import OpenImageIO as oiio
    o = oiio.ImageOutput.create(path)
    s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8)
    s.attribute("oiio:UnassociatedAlpha", 1)
    s.attribute("png:compressionLevel", 9)
    o.open(path, s)
    o.write_image(np.ascontiguousarray(a))
    o.close()


# ---------------------------------------------------------------- what time does to each

def of(m, *kinds):
    return np.isin(m["kind"], kinds).astype(np.float32)


def fine(m, amount, long=0.5, seed=0):
    """Relief too fine to be modelled, in slopes."""
    a, b = noise(m["seed"] + 50 + seed, m["side"], long, 0.03, -0.2), noise(m["seed"] + 51 + seed, m["side"], long, 0.03, -0.2)
    m["slope"] = np.clip(m["slope"] + np.stack([a, b], -1) * np.asarray(amount)[..., None], -1.0, 1.0)


def walls(m, soot=1.0, wet=1.0, wear=1.0, moss=0.0):
    """What stone, concrete and metal outside go through: soot in the corners, rain off the ledges,
    edges knocked bright, whole stretches darker than others."""
    side, seed = m["side"], m["seed"]
    stone, metal, bare = of(m, STONE, CONCRETE, MORTAR), of(m, BRONZE, STEEL, DARK), 1.0 - m["glass"]
    cloud, blotch, chips = noise(seed + 10, side, 9.0, 0.15, 0.9), noise(seed + 11, side, 2.2, 0.06, 0.6), noise(seed + 12, side, 0.35, 0.045, 0.0)
    boards = slab(noise(seed + 13, side, 1.6, 0.05, 0.3, (14.0, 1.0)), m["part"], np.zeros_like(m["turn"]))
    bed = slab(noise(seed + 14, side, 2.5, 0.05, 0.7, (2.2, 1.0)), m["part"], np.zeros_like(m["turn"]))
    grain = noise(seed + 15, side, 0.12, 0.03, -0.5)
    t = m["tone"] + stone * (0.036 * bed + 0.022 * boards + 0.014 * grain + 0.020 * cloud) + metal * (0.022 * blotch + 0.012 * grain)
    # Soot: where little air passes, more in some places than others.
    dirt = soot * (0.95 * step(0.0, 0.85, 1.0 - m["shut"]) + 0.55 * step(0.15, 1.0, 1.0 - m["far"])) * (0.62 + 0.26 * blotch + 0.12 * cloud)
    dirt += soot * 0.16 * step(0.2, 1.8, cloud + 0.5 * blotch)
    dirt = np.clip(dirt, 0.0, 1.0)
    run, threads, pale = rain(m["h"], side, seed + 20, 0.09)
    # Threads on the open face too, faint, from ledges out of the picture.
    veil, hair = noise(seed + 23, side, 2.4, 0.10, 0.5, (1.0, 24.0)), noise(seed + 24, side, 0.5, 0.04, 0.0, (1.0, 50.0))
    face = 0.75 * step(-0.3, 2.0, veil + 0.35 * cloud + 0.30 * hair) + 0.14 * step(0.4, 1.8, hair)
    threads = np.maximum(threads, face * step(0.25, 0.9, m["far"])) * wet
    worn = wear * step(0.10, 0.42, m["edge"] + 0.20 * m["wide"]) * step(-0.2, 0.9, chips) * bare
    t *= 1.0 - 0.60 * dirt * (1.0 - 0.55 * m["glass"])
    t *= 1.0 - 0.60 * np.clip(threads, 0.0, 1.0) * bare
    t += (0.13 * worn + 0.05 * pale * wet * stone) * bare
    if moss:
        t *= 1.0 - moss * run * step(0.0, 1.5, blotch) * stone
    m["dirt"], m["threads"], m["worn"], m["cloud"], m["blotch"], m["grain"] = dirt, threads, worn, cloud, blotch, grain
    print("rain %.3f run %.3f soot %.3f wear %.3f" % (threads.mean(), run.mean(), dirt.mean(), worn.mean()), flush=True)
    m["tone"] = t
    m["rough"] = m["rough"] + bare * (0.16 * dirt + 0.10 * threads - 0.14 * worn + 0.030 * blotch + 0.025 * chips) + m["glass"] * 0.05 * np.abs(blotch)
    m["metal"] = np.clip(m["metal"] * (1.0 - 0.55 * dirt - 0.25 * threads) + 0.35 * worn * metal, 0.0, 1.0)
    fine(m, bare * (0.050 * stone + 0.020 * metal + 0.012))
    # Plates are never quite flat.
    fine(m, bare * 0.022 * of(m, STEEL, PAINT, BRONZE), 1.6, 5)


def level(m, want=0.5, keep=1.0):
    """The mean of the tones brought to neutral, on what is not glass."""
    bare = m["glass"] < 0.5
    m["tone"] = np.clip((m["tone"] - m["tone"][bare].mean()) * keep + want, 0.04, 0.96)


def piliers(m):
    walls(m, 1.1, 1.7, 0.9)
    level(m, 0.50, 1.15)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def fonds(m):
    walls(m, 1.15, 1.2, 0.7, 0.25)
    # Rust that weeps from what is bolted on.
    side, seed = m["side"], m["seed"]
    rust = step(0.6, 2.0, noise(seed + 30, side, 1.4, 0.05, 0.5) + 0.6 * m["dirt"]) * of(m, STEEL, DARK, PAINT)
    m["tone"] *= 1.0 - 0.28 * rust
    m["rough"] += 0.22 * rust
    m["metal"] *= 1.0 - 0.8 * rust
    level(m, 0.49, 1.15)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


def dalles(m):
    side, seed = m["side"], m["seed"]
    stone, bare = of(m, STONE), 1.0 - m["glass"]
    cut = lambda f: slab(f, m["part"], m["turn"])
    # Each slab out of a bed of its own: clouds, threads of quartz, grain.
    cloud = cut(noise(seed + 1, side, 2.4, 0.05, 0.9, (1.8, 1.0)))
    vein = 1.0 - np.abs(cut(noise(seed + 2, side, 2.0, 0.05, 1.15, (2.5, 1.0)))) / 0.10
    vein = np.clip(vein, 0.0, 1.0) ** 1.5 * step(-0.2, 1.2, cut(noise(seed + 3, side, 1.6, 0.2, 0.5)))
    fleck, sand = noise(seed + 4, side, 0.10, 0.03, -0.6), noise(seed + 5, side, 0.3, 0.03, -0.1)
    t = m["tone"] + stone * (0.036 * cloud + 0.085 * vein + 0.026 * fleck + 0.014 * sand)
    # Where feet pass: long bends, the stone duller and a little darker beside them, polished along them.
    way = np.abs(noise(seed + 6, side, 11.0, 1.2, 1.2))
    path, beside = step(0.55, 0.10, way), step(0.4, 1.5, way)
    soil = noise(seed + 7, side, 5.0, 0.12, 0.8)
    t += stone * (0.012 * path - 0.030 * beside * step(-0.8, 1.6, soil))
    # Water that stood and dried: rims.
    pool = noise(seed + 8, side, 2.6, 0.18, 1.1)
    rim = np.exp(-((pool - 1.25) / 0.10) ** 2) + 0.45 * step(1.25, 1.5, pool)
    t -= 0.028 * rim * bare
    # Joints: dirt, and it spreads a hand's breadth on the stone.
    near = np.clip(blur(1.0 - m["shut"], 3.5) * 2.4, 0.0, 1.0)
    gap = step(0.05, 0.55, 1.0 - m["shut"])
    t *= 1.0 - (0.42 * gap + 0.10 * near * (0.5 + 0.4 * soil)) * bare
    # Corners chipped, a hair crack in some of the slabs.
    chip = step(0.05, 0.30, m["wide"]) * step(1.2, 2.0, noise(seed + 9, side, 0.4, 0.05, 0.1))
    crack = np.clip(1.0 - np.abs(cut(noise(seed + 10, side, 3.0, 0.10, 1.3))) / 0.016, 0.0, 1.0) * (np.modf(m["part"] * 91.7)[0] < 0.10) * stone
    t += 0.05 * chip * stone - 0.13 * crack
    m["tone"] = t
    m["rough"] = m["rough"] + stone * (-0.05 * path + 0.10 * beside * step(-0.8, 1.6, soil) + 0.035 * rim + 0.018 * cloud - 0.05 * vein + 0.02 * sand) + bare * (0.30 * gap + 0.05 * near) + 0.12 * of(m, BRONZE) * np.clip(sand, 0, 2) * 0.5
    m["metal"] = m["metal"] * (1.0 - 0.35 * near)
    fine(m, 0.006 * stone * (1.0 + 1.5 * step(0.40, 0.48, m["rough"])), 0.2)
    level(m, 0.50, 1.10)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


def pierre(m):
    walls(m, 1.0, 1.15, 0.8)
    level(m, 0.50, 1.2)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def bandeaux(m):
    walls(m, 1.05, 1.25, 0.9)
    level(m, 0.50, 1.15)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def plaques(m):
    walls(m, 1.2, 1.3, 1.0)
    level(m, 0.50, 1.15)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def coque(m):
    walls(m, 1.0, 0.75, 1.0)
    level(m, 0.50, 1.10)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


def equipements(m, wet=1.6):
    """Des appareils sur un mur nu : lui ne garde que leurs coulures, le programme les ajoute au sien."""
    walls(m, 1.0, wet, 1.1)
    on = m["h"] > 0.012
    side, seed = m["side"], m["seed"]
    rust = step(0.7, 2.0, noise(seed + 30, side, 0.9, 0.03, 0.4) + 0.6 * m["dirt"]) * of(m, STEEL, DARK) * on
    m["tone"] *= 1.0 - 0.25 * rust
    m["rough"] += 0.2 * rust
    m["metal"] *= 1.0 - 0.8 * rust
    m["tone"] = np.where(on, (m["tone"] - m["tone"][on].mean()) * 1.25 + 0.52, m["tone"] - np.percentile(m["tone"][~on], 75) + 0.5)


def terrasses(m):
    # (Rien ne coule sur un toit.)
    equipements(m, 0.0)


def toits(m):
    """Nothing runs down a roof: water stands, dries, leaves its rims; soot spreads from what smokes."""
    side, seed = m["side"], m["seed"]
    # (Paint half gone, before the dirt goes over it.)
    gone = step(-0.7, 0.8, noise(seed + 40, side, 1.6, 0.06, 0.3) + 0.5 * noise(seed + 41, side, 7.0, 1.0, 0.5))
    flush = of(m, PAINT) * step(0.70, 0.76, m["tone"])
    m["tone"] = m["tone"] - flush * gone * 0.24
    walls(m, 1.25, 0.0, 0.9)
    pool = noise(seed + 42, side, 5.0, 0.25, 1.0)
    flat = step(0.80, 0.95, m["far"]) * of(m, CONCRETE, PAINT)
    m["tone"] *= 1.0 + 0.07 * noise(seed + 44, side, 3.0, 0.08, 0.6) * flat
    rim = np.exp(-((pool - 0.95) / 0.09) ** 2) + 0.65 * step(0.95, 1.35, pool)
    m["tone"] *= 1.0 - 0.30 * rim * flat
    m["rough"] -= 0.10 * step(0.95, 1.35, pool) * flat
    smoke = step(0.5, 2.0, noise(seed + 43, side, 6.0, 0.4, 0.9))
    m["tone"] *= 1.0 - 0.34 * smoke
    level(m, 0.50, 1.15)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


# ---------------------------------------------------------------- the grain, a step away

def crystals(seed, n):
    """Grains packed side by side, n across the tile: how near the edge of its grain, a number of the grain."""
    r = np.random.default_rng(seed)
    at, own = r.random((n, n, 2)).astype(np.float32) * 0.9 + 0.05, r.random((n, n)).astype(np.float32)
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) * (n / N)
    i, j = x.astype(int), y.astype(int)
    f1, f2, who = np.full((N, N), 9.0, np.float32), np.full((N, N), 9.0, np.float32), np.zeros((N, N), np.float32)
    for b in (-1, 0, 1):
        for a in (-1, 0, 1):
            c = at[(j + b) % n, (i + a) % n]
            d = np.hypot(i + a + c[..., 0] - x, j + b + c[..., 1] - y)
            near = d < f1
            f2 = np.where(near, f1, np.minimum(f2, d))
            who = np.where(near, own[(j + b) % n, (i + a) % n], who)
            f1 = np.where(near, d, f1)
    return f2 - f1, who


def holes(seed, many, least, most, side):
    """Pits of every size, many small ones, few large: depth 0 to 1, times their size in metres."""
    r = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    px = side / N
    for x, y, u in r.random((many, 3)):
        w = least * (most / least) ** (u ** 2.2)
        k = int(w / px) + 2
        a = np.arange(-k, k + 1)
        d = np.hypot(*np.meshgrid(a, a * r.uniform(0.8, 1.3))) * px / w
        at = np.ix_((int(y * N) + a) % N, (int(x * N) + a) % N)
        out[at] = np.maximum(out[at], np.sqrt(np.clip(1.0 - d * d, 0.0, 1.0)) * w)
    return out


def scratches(seed, many, side):
    r = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    for _ in range(many):
        x, y, long, turn = r.random() * N, r.random() * N, r.uniform(0.02, 0.35) * N / side, r.normal(0.0, 0.5) + (math.pi / 2 if r.random() < 0.25 else 0.0)
        t = np.arange(0.0, 1.0, 0.5 / long)
        bow = r.normal(0.0, 0.06) * long * t * t
        i, j = x + t * long * math.cos(turn) - bow * math.sin(turn), y + t * long * math.sin(turn) + bow * math.cos(turn)
        deep = r.random() ** 2 * np.sin(math.pi * t) ** 0.5
        np.maximum.at(out, (j.astype(int) % N, i.astype(int) % N), deep.astype(np.float32))
    return out


def grains(job):
    """Three close looks, 2 m a side: polished stone, cast concrete, brushed metal. r, g: slope, b: tone, a: roughness,
    all about a half: they are added to the tile under them."""
    side, seed, px = 2.0, job["graine"] * 1000, 2.0 / N
    out = {}
    # Stone: quartz, feldspar, mica; a few open pores, a hair of a vein.
    e1, big = crystals(seed + 1, 230)
    e2, small = crystals(seed + 2, 480)
    cloud, wave = noise(seed + 3, side, 0.7, 0.01, 0.6), noise(seed + 4, side, 0.25, 0.006, 0.2)
    mica, quartz = step(0.86, 0.90, small + 0.03 * cloud), step(0.80, 0.86, big)
    pores = holes(seed + 5, 520, 0.0008, 0.0045, side)
    vein = np.clip(1.0 - np.abs(noise(seed + 6, side, 0.9, 0.02, 1.0)) / 0.018, 0.0, 1.0) * step(0.0, 1.0, cloud)
    tone = 0.5 + 0.055 * (big - 0.5) + 0.085 * (small - 0.5) - 0.13 * mica + 0.055 * quartz + 0.020 * cloud - 0.35 * np.clip(pores / 0.003, 0, 1) + 0.09 * vein
    h = -0.45 * pores + 0.00006 * wave - 0.00010 * step(0.10, 0.0, e2) - 0.00012 * mica
    out["pierre"] = (h, tone, 0.5 + 0.10 * (small - 0.5) + 0.04 * mica - 0.05 * quartz + 0.035 * wave + 0.4 * step(0.0, 0.002, pores), 1.0)
    # Concrete: paste and sand, stones showing through, bubbles, a crack or two.
    sand, fine_ = noise(seed + 11, side, 0.02, 0.004, -0.3), noise(seed + 12, side, 0.3, 0.004, 0.2)
    lump, who = crystals(seed + 13, 74)
    bare = step(0.5, 1.5, noise(seed + 14, side, 0.6, 0.03, 0.5)) * step(0.10, 0.22, lump)
    bubble = holes(seed + 15, 620, 0.0012, 0.0085, side)
    crack = np.clip(1.0 - np.abs(noise(seed + 16, side, 1.1, 0.008, 0.9)) / 0.010, 0.0, 1.0) * step(0.9, 1.4, noise(seed + 17, side, 1.4, 0.3, 0.8))
    broad = noise(seed + 18, side, 1.2, 0.02, 0.7)
    tone = 0.5 + 0.026 * sand + 0.030 * fine_ + 0.030 * broad + bare * 0.13 * (who - 0.5) - 0.30 * np.clip(bubble / 0.005, 0, 1) - 0.18 * crack
    h = 0.00018 * sand + 0.00035 * fine_ - 0.75 * bubble + 0.0005 * bare * np.clip(lump, 0, 0.5) - 0.0012 * crack
    out["beton"] = (h, tone, 0.5 + 0.03 * sand + 0.05 * bare * (who - 0.5) + 0.02 * broad, 1.0)
    # Metal: brushed one way, scratched every way, dented, pitted where the water stays.
    brush = noise(seed + 21, side, 0.05, 0.003, -0.2, (30.0, 1.0))
    lines, dent = scratches(seed + 22, 520, side), noise(seed + 23, side, 0.5, 0.08, 1.0)
    smear, pits = noise(seed + 24, side, 0.8, 0.01, 0.5), holes(seed + 25, 420, 0.0007, 0.0030, side) * step(0.2, 1.4, noise(seed + 26, side, 0.7, 0.05, 0.5))
    tone = 0.5 + 0.022 * brush + 0.028 * smear + 0.10 * lines - 0.28 * np.clip(pits / 0.002, 0, 1)
    h = 0.000022 * brush - 0.00030 * lines + 0.0006 * dent - 0.5 * pits
    out["metal"] = (h, tone, 0.5 + 0.045 * brush + 0.070 * smear - 0.10 * lines + 0.3 * step(0.0, 0.0015, pits), 1.0)
    for name, (h, tone, rough, strong) in out.items():
        # (What lies lower gets less light.)
        shut = np.clip((blur(h, 5.0) - h) / 0.0016, 0.0, 1.0)
        tone = tone * (1.0 - 0.35 * shut)
        tone += 0.5 - tone.mean()
        rough += 0.5 - rough.mean()
        sx, sy = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * px), (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * px)
        few = lambda x, n: np.rint(np.rint(np.clip(x, 0, 1) * n) * 255.0 / n)
        half = lambda s: np.rint(np.rint(np.clip(s, -1, 1) * 63) * 2.0 + 127.5)
        a = np.stack([half(sx * 1.5), half(sy * 1.5), few(tone, 85), few(rough, 42)], -1).astype(np.uint8)
        print("tone %.3f rough %.3f slope %.3f of %s" % (tone.mean(), rough.mean(), np.abs(sx).mean(), name), flush=True)
        write(job["sortie"] + f"_{name}.png", a)
        n = np.stack([sx, sy, np.ones_like(sx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        lit = np.clip(n @ np.array([-0.60, 0.52, 0.60], np.float32), 0, 1) / 0.60
        v = (np.clip(0.42 * lit * (0.36 + 1.28 * tone), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
        write(job["sortie"] + f"_{name}_vu.png", np.repeat(v[::-1, :, None], 3, -1).copy())
