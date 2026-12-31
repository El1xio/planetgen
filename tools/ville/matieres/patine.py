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


def framed(m, end, sides):
    """1 inside the cases, 0 along their edges: a case meets any other, no stain may stop short there."""
    side, case = m["side"], m["case"]
    if not case:
        return np.ones((N, N), np.float32)
    y, x = (np.mgrid[0:N, 0:N] + 0.5) * side / N
    # (The piers may begin again at the foot of any storey.)
    wide, tall = case[0], 4.0 if m["nom"] == "piliers" else case[1]
    x, y = x % wide, y % tall
    return (step(0.0, sides, np.minimum(x, wide - x)) * step(0.0, end, y)).astype(np.float32)


def drips(m, lip, seed, long):
    """What runs down from the lips, thread by thread: it starts at a lip, more at its ends, thins out as it
    falls, and stops on the next ledge. `lip`: how much leaves each place. Rows from the bottom."""
    h, side = m["h"], m["side"]
    px = side / N
    far = max(int(0.10 / px), 2)
    ends = np.abs(np.roll(lip, far, 1) - np.roll(lip, -far, 1))
    least = max(0.05, 2.5 * px)
    much = 0.12 + 0.70 * step(-0.2, 1.6, noise(seed, side, 1.3, least, 0.1) + 0.45 * noise(seed + 1, side, 5.0, 1.0, 0.5))
    # (Here and there a broad one, where a gutter gave way.)
    much += 0.75 * step(1.1, 2.0, noise(seed + 3, side, 3.0, 0.22, 0.3))
    out_of = lip * np.clip(much + 0.45 * ends, 0.0, 1.0)
    falls = np.exp(-px / (long * np.exp(0.75 * noise(seed + 2, side, 1.0, 0.10, 0.2))))
    caught = 1.0 - 0.65 * step(0.06, 0.18, h - np.roll(h, -1, 0))
    tall = 0 if not m["case"] else round((4.0 if m["nom"] == "piliers" else m["case"][1]) / px)
    out = np.zeros((N, N), np.float32)
    w, keeps = np.zeros(N, np.float32), np.ones(N, np.float32)
    # (Twice round: what leaves by the foot comes in at the top.)
    for i in range(2 * N - 1, -1, -1):
        y = i % N
        if tall and (y + 1) % tall == 0:
            w[:] = 0.0
        w = (0.94 * w + 0.03 * (np.roll(w, 1) + np.roll(w, -1))) * keeps * caught[y]
        new = out_of[y] > w
        w, keeps = np.where(new, out_of[y], w), np.where(new, falls[y], keeps)
        out[y] = w
    return out * framed(m, 0.9, 0.12)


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
    m = dict(nom=job["nom"], case=job.get("case"), care=CARE.get(job.get("dessins", ""), 1.0), side=side, seed=seed, kind=kind, part=part, turn=turn, h=h, shut=shut, far=far, edge=edge, wide=broad_edge,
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

# How much of its dirt each town keeps: some are washed.
CARE = {"dessins_verre": 0.62, "dessins_utopie": 0.62, "dessins_acier": 0.80, "dessins_beton": 1.25, "dessins_neon": 1.45, "dessins_consortium": 1.35}


def lots(m, k):
    """A number of each part's own, -1 to 1."""
    return 2.0 * np.modf(m["part"] * k)[0] - 1.0


def of(m, *kinds):
    return np.isin(m["kind"], kinds).astype(np.float32)


def fine(m, amount, long=0.5, seed=0):
    """Relief too fine to be modelled, in slopes."""
    a, b = noise(m["seed"] + 50 + seed, m["side"], long, 0.03, -0.2), noise(m["seed"] + 51 + seed, m["side"], long, 0.03, -0.2)
    m["slope"] = np.clip(m["slope"] + np.stack([a, b], -1) * np.asarray(amount)[..., None], -1.0, 1.0)


def walls(m, soot=1.0, wet=1.0, wear=1.0, moss=0.0):
    """What stone, concrete and metal outside go through: soot in the corners, rain that runs from the ledges,
    edges chipped, no two pieces of one tone nor of one polish."""
    side, seed = m["side"], m["seed"]
    soot, wet = soot * (0.5 + 0.5 * m["care"]), wet * m["care"]
    stone, metal, bare = of(m, STONE, CONCRETE, MORTAR), of(m, BRONZE, STEEL, DARK), 1.0 - m["glass"]
    plate = of(m, STEEL, PAINT)
    cloud, blotch, chips = noise(seed + 10, side, 9.0, 0.15, 0.9), noise(seed + 11, side, 2.2, 0.06, 0.6), noise(seed + 12, side, 0.35, 0.045, 0.0)
    boards = slab(noise(seed + 13, side, 1.6, 0.05, 0.3, (14.0, 1.0)), m["part"], np.zeros_like(m["turn"]))
    bed = slab(noise(seed + 14, side, 2.5, 0.05, 0.7, (2.2, 1.0)), m["part"], np.zeros_like(m["turn"]))
    # (Sheet keeps the way it was rolled.)
    rolled = slab(noise(seed + 17, side, 1.2, 0.06, 0.3, (1.0, 9.0)), m["part"], np.zeros_like(m["turn"]))
    grain = noise(seed + 15, side, 0.12, 0.03, -0.5)
    t = m["tone"] + stone * (0.040 * bed + 0.022 * boards + 0.012 * grain + 0.020 * cloud) + metal * (0.008 * blotch + 0.020 * rolled + 0.008 * grain)
    # Each piece cut, cast or rolled on a day of its own; one in fourteen was replaced since.
    own = lots(m, 37.3)
    since = (np.modf(m["part"] * 53.7)[0] < 0.07).astype(np.float32)
    t += (0.095 * stone + 0.080 * plate + 0.035 * of(m, BRONZE, DARK)) * own + (0.060 * stone + 0.055 * plate) * since * np.sign(own)
    # Soot: where little air passes, more in some places than others.
    ragged = noise(seed + 16, side, 1.1, 0.05, 0.4)
    dirt = soot * (0.95 * step(0.02, 0.85, 1.0 - m["shut"]) + 0.55 * step(0.15, 1.0, 1.0 - m["far"])) * np.clip(0.62 + 0.20 * blotch + 0.12 * cloud + 0.16 * ragged, 0.1, 1.4)
    dirt += soot * 0.13 * step(0.2, 1.8, cloud + 0.5 * blotch)
    dirt = np.clip(dirt, 0.0, 1.0)
    threads, pale, rust = (np.zeros((N, N), np.float32) for _ in range(3))
    if wet > 0.0:
        h = m["h"]
        over = np.roll(h, -2, 0) - h
        # (A joint lets out little: only what stands out of the wall sheds its water. Grooves are filled first.)
        wide = max(int(0.16 / (side / N)), 2)
        full = h
        for i in range(1, wide + 1):
            full = np.maximum(full, np.roll(h, -i, 0))
        fill = full
        for i in range(1, wide + 1):
            fill = np.minimum(fill, np.roll(full, i, 0))
        ledge = step(0.014, 0.085, np.roll(fill, -2, 0) - fill)
        lip = np.maximum(ledge * (0.55 + 0.45 * ledge), 0.22 * step(0.014, 0.085, over))
        threads = drips(m, lip, seed + 20, 1.9) * (0.80 + 0.20 * np.clip(noise(seed + 27, side, 0.5, 0.05, 0.0, (1.0, 40.0)), -2, 2))
        pale = drips(m, lip, seed + 30, 0.9)
        # What is bolted on weeps on the stone under it.
        iron = np.roll(metal * bare, -2, 0) * (1.0 - metal) * step(0.004, 0.03, over)
        rust = drips(m, iron, seed + 40, 0.8) * (stone + 0.6 * of(m, PAINT))
        # The open face, faint: from ledges out of the picture.
        veil, hair = noise(seed + 23, side, 2.4, 0.10, 0.5, (1.0, 24.0)), noise(seed + 24, side, 0.5, 0.05, 0.0, (1.0, 50.0))
        face = 0.42 * step(-0.3, 2.0, veil + 0.35 * cloud + 0.30 * hair) + 0.06 * step(0.4, 1.8, hair)
        threads = np.maximum(threads, face * step(0.25, 0.9, m["far"])) * wet
        pale, rust = pale * wet, rust * wet
    # Edges: knocked off here and there, hardly brighter for it.
    worn = wear * step(0.10, 0.42, m["edge"] + 0.20 * m["wide"]) * step(-0.2, 0.9, chips) * bare
    lost = wear * step(0.06, 0.32, m["edge"] + 0.35 * m["wide"]) * step(0.9, 1.7, chips + 0.5 * ragged) * stone * bare
    t *= 1.0 - 0.60 * dirt * (1.0 - 0.55 * m["glass"])
    t *= 1.0 - 0.85 * np.clip(threads, 0.0, 1.0) * bare
    t *= 1.0 - 0.30 * np.clip(rust, 0.0, 1.0) * bare
    t += (0.07 * worn - 0.07 * lost + 0.10 * pale * (stone + 0.5 * plate) * (1.0 - np.clip(threads, 0.0, 1.0))) * bare
    if moss:
        t *= 1.0 - moss * np.clip(threads, 0.0, 1.0) * step(0.0, 1.5, blotch) * stone
    m["dirt"], m["threads"], m["worn"], m["cloud"], m["blotch"], m["grain"] = dirt, threads, worn, cloud, blotch, grain
    print("rain %.3f pale %.3f rust %.3f soot %.3f wear %.3f" % (threads.mean(), pale.mean(), rust.mean(), dirt.mean(), worn.mean()), flush=True)
    m["tone"] = t
    # A polish of its own to each piece: what makes a wall live when the light turns.
    polish = 0.060 * stone * lots(m, 71.9) + 0.120 * (metal + of(m, PAINT)) * lots(m, 71.9)
    m["rough"] = m["rough"] + bare * (polish + 0.16 * dirt + 0.13 * threads - 0.10 * worn + 0.06 * lost - 0.06 * pale + 0.15 * rust + 0.032 * blotch + 0.025 * chips + 0.030 * rolled * metal) + m["glass"] * 0.05 * np.abs(blotch)
    # (A breath of metal lends the stone the brown of its bronze: rust.)
    m["metal"] = np.clip(m["metal"] * (1.0 - 0.55 * dirt - 0.25 * threads) + 0.35 * worn * metal + 0.16 * rust * stone, 0.0, 1.0)
    fine(m, bare * (0.050 * stone + 0.020 * metal + 0.012 + 0.09 * lost))
    # Plates are never quite flat.
    fine(m, bare * 0.022 * of(m, STEEL, PAINT, BRONZE), 1.6, 5)


def level(m, want=0.5, keep=1.0):
    """The mean of the tones brought to neutral, on what is not glass."""
    bare = m["glass"] < 0.5
    m["tone"] = np.clip((m["tone"] - m["tone"][bare].mean()) * keep + want, 0.04, 0.96)


def piliers(m):
    walls(m, 1.1, 1.7, 0.9)
    level(m, 0.50, 1.25)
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


def net(m):
    """Les villes d'acier : une surface d'un seul ton, un voile qui descend, à peine ; toute l'ombre est dans les creux."""
    side, seed, bare = m["side"], m["seed"], 1.0 - m["glass"]
    veil = noise(seed + 10, side, 14.0, 0.6, 1.0, (1.0, 5.0))
    rolled = noise(seed + 17, side, 1.2, 0.06, 0.3, (1.0, 9.0))
    grooves = step(0.10, 0.80, 1.0 - m["shut"])
    m["tone"] = 0.5 + 0.011 * veil + 0.005 * rolled - 0.20 * grooves + 0.03 * step(0.10, 0.42, m["edge"]) * bare
    m["rough"] = m["rough"] + bare * (0.020 * veil + 0.012 * rolled + 0.10 * grooves)
    level(m, 0.50, 1.0)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


def pierre(m):
    walls(m, 1.0, 1.15, 0.8)
    level(m, 0.50, 1.32)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def bandeaux(m):
    walls(m, 1.05, 1.25, 0.9)
    level(m, 0.50, 1.25)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def plaques(m):
    walls(m, 1.2, 1.3, 1.0)
    level(m, 0.50, 1.25)
    m["tone"] = np.where(m["glass"] > 0.5, 0.40, m["tone"])


def coque(m):
    walls(m, 1.0, 0.75, 1.0)
    level(m, 0.50, 1.10)
    m["tone"] = np.where(m["glass"] > 0.5, 0.42, m["tone"])


def equipements(m, wet=1.6):
    """Des appareils sur un mur nu : lui ne garde que leurs coulures, le programme les ajoute au sien."""
    m["case"] = (4.0, 4.0)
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
    care = m["care"]
    # (Edges eaten into: no round clouds.)
    ragged = noise(seed + 45, side, 1.2, 0.06, 0.35)
    pool = noise(seed + 42, side, 4.0, 0.12, 0.9) + 0.22 * ragged
    flat = step(0.80, 0.95, m["far"]) * of(m, CONCRETE, PAINT)
    m["tone"] *= 1.0 + care * 0.05 * noise(seed + 44, side, 3.0, 0.08, 0.4) * flat
    lies = step(0.95, 1.7, pool)
    rim = np.exp(-((pool - 0.98) / 0.07) ** 2) * step(-0.6, 1.0, ragged)
    m["tone"] *= 1.0 - care * (0.16 * rim + 0.13 * lies) * flat
    m["rough"] -= 0.16 * lies * flat
    # Soot from what smokes, drawn out by the wind.
    smoke = step(0.3, 2.6, noise(seed + 43, side, 5.0, 0.10, 0.7, (2.2, 1.0)) + 0.25 * ragged)
    m["tone"] *= 1.0 - 0.30 * care * smoke
    level(m, 0.50, 1.25)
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


def holes(seed, many, least, most, side, where=None):
    """Pits of every size, many small ones, few large: depth 0 to 1, times their size in metres."""
    r = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    px = side / N
    for x, y, u in r.random((many, 3)):
        # (`where`: how likely, 0 to 1, a pit is there.)
        if where is not None and r.random() > where[int(y * N), int(x * N)]:
            continue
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
    tone = 0.5 + 0.085 * (big - 0.5) + 0.105 * (small - 0.5) - 0.15 * mica + 0.070 * quartz + 0.030 * cloud + 0.016 * wave - 0.35 * np.clip(pores / 0.003, 0, 1) + 0.09 * vein
    h = -0.45 * pores + 0.00006 * wave - 0.00010 * step(0.10, 0.0, e2) - 0.00012 * mica
    out["pierre"] = (h, tone, 0.5 + 0.12 * (small - 0.5) + 0.05 * mica - 0.10 * quartz + 0.045 * wave + 0.4 * step(0.0, 0.002, pores), 1.0)
    # Concrete: paste and sand, stones showing through, bubbles, a crack or two.
    sand, fine_ = noise(seed + 11, side, 0.02, 0.004, -0.3), noise(seed + 12, side, 0.3, 0.004, 0.2)
    lump, who = crystals(seed + 13, 74)
    bare = step(0.5, 1.5, noise(seed + 14, side, 0.6, 0.03, 0.5)) * step(0.10, 0.22, lump)
    # (Bubbles gather where the vibrator did not reach.)
    poor = step(-0.6, 1.6, noise(seed + 19, side, 0.7, 0.08, 0.6))
    bubble = holes(seed + 15, 1500, 0.0010, 0.0085, side, 0.06 + 0.94 * poor)
    wood = noise(seed + 20, side, 0.10, 0.004, 0.0, (1.0, 16.0))
    crack = np.clip(1.0 - np.abs(noise(seed + 16, side, 1.1, 0.008, 0.9)) / 0.010, 0.0, 1.0) * step(0.9, 1.4, noise(seed + 17, side, 1.4, 0.3, 0.8))
    broad = noise(seed + 18, side, 1.2, 0.02, 0.7)
    tone = 0.5 + 0.024 * sand + 0.032 * fine_ + 0.040 * broad + 0.014 * wood + bare * 0.13 * (who - 0.5) - 0.30 * np.clip(bubble / 0.005, 0, 1) - 0.18 * crack
    h = 0.00016 * sand + 0.00035 * fine_ + 0.00007 * wood - 0.75 * bubble + 0.0005 * bare * np.clip(lump, 0, 0.5) - 0.0012 * crack
    out["beton"] = (h, tone, 0.5 + 0.03 * sand + 0.05 * bare * (who - 0.5) + 0.05 * broad - 0.02 * wood, 1.0)
    # Metal: brushed one way, scratched every way, dented, pitted where the water stays.
    brush = noise(seed + 21, side, 0.05, 0.003, -0.2, (30.0, 1.0))
    lines, dent = scratches(seed + 22, 700, side), noise(seed + 23, side, 0.5, 0.08, 1.0)
    smear, pits = noise(seed + 24, side, 0.8, 0.01, 0.5), holes(seed + 25, 420, 0.0007, 0.0030, side) * step(0.2, 1.4, noise(seed + 26, side, 0.7, 0.05, 0.5))
    dull = noise(seed + 27, side, 0.18, 0.004, 0.2)
    tone = 0.5 + 0.018 * brush + 0.026 * smear + 0.016 * dull + 0.11 * lines - 0.28 * np.clip(pits / 0.002, 0, 1)
    h = 0.000022 * brush - 0.00030 * lines + 0.0006 * dent - 0.5 * pits
    out["metal"] = (h, tone, 0.5 + 0.040 * brush + 0.095 * smear + 0.045 * dull - 0.12 * lines + 0.3 * step(0.0, 0.0015, pits), 1.0)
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
