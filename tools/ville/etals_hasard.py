"""Des boutiques tirées au sort pour etals.py : deux ou trois métiers qui s'accordent dans une même boutique, montés avec leurs pièces d'un mètre
(MODULES), dans une palette, une lumière, un nom, une enseigne et une affiche de hasard. Une autre graine, d'autres boutiques :
    python tools/ville/etals.py --seul 40,41,42,43 --graine 7 --grains 32 --planche apercu.jpg
Les noms de hasard servent aussi à tous les autres métiers (`nom`)."""
import colorsys
import math
import os
import random
import sys

COMBIEN = 16
GRAINE = int(sys.argv[sys.argv.index("--graine") + 1]) if "--graine" in sys.argv else int(os.environ.get("ETALS_GRAINE", "1"))
os.environ["ETALS_GRAINE"] = str(GRAINE)
METIERS = [f"hasard{k}" for k in range(COMBIEN)]

# Each trade: what it sells (a French word, an English one), the company it keeps.
MOTS = {
    "superette": ("Épices", "GROCERY", "table"), "burger": ("Burgers", "BURGER", "vite"), "composants": ("Puces", "CHIPS", "machine"), "habits": ("Friperie", "THREADS", "mode"),
    "protheses": ("Remèdes", "PHARMA", "soin"), "boulangerie": ("Pains", "BREAD", "sucre"), "jeux": ("Jeux", "ARCADE", "machine"), "pub": ("Bières", "ALES", "boire"),
    "diner": ("Shakes", "DINER", "vite"), "pizzeria": ("Pizzas", "PIZZA", "vite"), "brasserie": ("Apéro", "BISTRO", "boire"), "cremerie": ("Fromages", "CHEESE", "table"),
    "barbier": ("Barbes", "BARBER", "corps"), "tatoueur": ("Encres", "INK", "corps"), "disquaire": ("Vinyles", "RECORDS", "loisir"), "quincaillerie": ("Outils", "TOOLS", "machine"),
    "coffee": ("Café", "COFFEE", "sucre"), "cafelivres": ("Livres", "BOOKS", "loisir"), "torrefacteur": ("Torréfaction", "ROASTERS", "sucre"), "glacier": ("Glaces", "GELATO", "sucre"),
    "patisserie": ("Gâteaux", "PASTRY", "sucre"), "chocolatier": ("Chocolats", "COCOA", "sucre"), "salondethe": ("Thés", "TEA", "sucre"), "grill": ("Grillades", "GRILL", "vite"),
    "cocktails": ("Cocktails", "COCKTAILS", "boire"), "caveavin": ("Vins", "WINE", "boire"), "primeur": ("Primeurs", "FRUIT", "table"), "poissonnerie": ("Marée", "FISH", "table"),
    "mobiles": ("Mobiles", "PHONES", "machine"), "opticien": ("Lunettes", "OPTICS", "mode"), "bd": ("Bulles", "COMICS", "loisir"), "jouets": ("Jouets", "TOYS", "loisir"),
    "musique": ("Guitares", "STRINGS", "loisir"), "atelier": ("Cycles", "BIKES", "machine"), "baskets": ("Baskets", "SNEAKERS", "mode"), "bijoutier": ("Bijoux", "GEMS", "mode"),
    "maroquinier": ("Cuirs", "LEATHER", "mode"), "coiffure": ("Coiffure", "HAIR", "corps"), "laverie": ("Laverie", "LAUNDRY", "corps"), "brocante": ("Trouvailles", "CURIOS", "loisir")}
# Who goes well with whom.
ACCORDS = {"sucre": ["loisir", "mode", "table", "sucre"], "boire": ["loisir", "corps", "table", "boire"], "loisir": ["sucre", "boire", "machine", "loisir"], "mode": ["sucre", "corps", "mode", "loisir"],
           "soin": ["sucre", "mode"], "corps": ["boire", "mode", "loisir"], "machine": ["loisir", "sucre", "machine"], "table": ["boire", "sucre", "table"], "vite": ["machine", "loisir", "boire"]}
GENS = "Margot Lucien Odette Basile Colette Anatole Suzon Marcel Violette Achille Rosa Émile Ninon Gaston Irma Félix Molly Oscar Ruby Hector Iris Jasper Nell Otto Pearl Silas".split()
LIEUX = ["du Quai 9", "des Toits", "de la Passerelle", "du Palier", "du Niveau 40", "des Ascenseurs", "de Minuit", "du Coin", "de la Dalle", "des Cheminées", "du Dernier Étage", "du Tram"]
CHOSES = ["Lune", "Boussole", "Clé", "Lanterne", "Plume", "Comète", "Cloche", "Vague", "Étoile", "Horloge", "Flèche", "Couronne"]
ADJ = ["Bleue", "d'Or", "Perdue", "Rousse", "de Cuivre", "Blanche", "Filante", "Tranquille", "Noire", "Curieuse"]
ANGLAIS = ["RUSTY", "MIDNIGHT", "LUCKY", "GOLDEN", "SILENT", "ELECTRIC", "LITTLE", "BRASS", "PAPER", "VELVET"]
BETES = ["FOX", "WHALE", "RAVEN", "HARE", "MOTH", "OWL", "BADGER", "HERON", "OTTER", "PIKE"]


def hexa(h, s, v):
    return "#%02x%02x%02x" % tuple(int(255 * c + .5) for c in colorsys.hsv_to_rgb(h % 1, s, v))


def nom(metiers, graine):
    """(ground, ink, font, words) of a sign, for one trade or several."""
    r = random.Random(f"{graine}-{'-'.join(metiers)}-{GRAINE}")
    a = MOTS[metiers[0]]
    b = MOTS[metiers[1]] if len(metiers) > 1 else None
    sortes = [lambda: f"Chez {r.choice(GENS)}", lambda: f"{a[0]} {r.choice(LIEUX)}", lambda: (lambda c: f"À l'{c}" if c[0] in "ÉH" else f"À la {c}")(r.choice(CHOSES)) + f" {r.choice(ADJ)}", lambda: f"THE {r.choice(ANGLAIS)} {r.choice(BETES)}", lambda: f"{a[1]} N° {r.randrange(3, 99)}",
              lambda: f"{r.choice(GENS)} & {r.choice(GENS)}", lambda: f"{a[0].upper()} {r.choice(GENS).upper()}"]
    if b:
        sortes = [lambda: f"{a[0]} & {b[0]}"] * 2 + [lambda: f"{a[1]} + {b[1]}", lambda: f"{b[0]}, {a[0].lower()}", lambda: f"{a[0]} {r.choice(LIEUX)}"] + sortes[:1] + sortes[2:4] + sortes[5:6]
    mot = r.choice(sortes)()
    h, mode = r.random(), r.random()
    if mode < .55:
        fond, encre = hexa(h, r.uniform(.40, .70), r.uniform(.16, .38)), hexa(h + r.choice((.08, .12, .5, .45)), r.uniform(.05, .5), r.uniform(.86, .98))
    elif mode < .85:
        fond, encre = hexa(h, r.uniform(.45, .70), r.uniform(.50, .72)), r.choice(("#fff6e2", "#14141a", "#fff6e2"))
    else:
        fond, encre = hexa(h, r.uniform(.05, .16), r.uniform(.86, .95)), hexa(h + r.choice((0, .5)), r.uniform(.65, .9), r.uniform(.25, .55))
    clarte = lambda c: sum(int(c[i:i + 2], 16) * q for i, q in ((1, .30), (3, .59), (5, .11))) / 255
    if abs(clarte(fond) - clarte(encre)) < .42:
        encre = "#14141a" if clarte(fond) > .5 else "#fff6e2"
    return fond, encre, r.choice(("impact", "ariblk", "georgiab", "georgiaz", "bahnschrift", "georgiab")), mot


def tirages():
    """The trades of all the shops: two or three that go together; those used the least come first."""
    r = random.Random(GRAINE * 7919)
    tous = list(MOTS)
    r.shuffle(tous)
    pris, out = dict.fromkeys(tous, 0), []
    for _ in range(COMBIEN):
        choix = [min(tous, key=lambda m: pris[m])]
        for _ in range(r.choice((1, 1, 2))):
            genres = ACCORDS[MOTS[choix[0]][2]]
            choix.append(min((m for m in r.sample(tous, len(tous)) if MOTS[m][2] in genres and m not in choix), key=lambda m: pris[m]))
        for m in choix:
            pris[m] += 1
        out.append(choix)
    return out


TIRAGES = tirages()
tirage = TIRAGES.__getitem__


NOMS = [nom(tirage(k), v) for v in (0, 1) for k in range(COMBIEN)]
LAMPES = [((lambda r: (r.choice([(1, .84, .62), (1, .92, .80), (.86, .95, 1), (1, .80, .74), (.80, .92, 1)]), r.uniform(.72, .92)))(random.Random(GRAINE * 31 + k))) for k in range(COMBIEN)]


def petit(im, d, k):
    """k < COMBIEN: an emblem of rings, rays and letters; then posters."""
    from PIL import ImageFont
    police = lambda n, t: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", max(int(t), 6))
    N, r = 512, random.Random(GRAINE * 101 + k)

    def titre(y, mot, c, n, t, large=440):
        while d.textlength(mot, police(n, t)) > large:
            t -= 3
        d.text((N / 2, y), mot, c, police(n, t), anchor="mm")
    if k < COMBIEN:
        fond, encre, p, mot = NOMS[k]
        im.paste(fond, (0, 0, N, N))
        forme = r.randrange(4)
        if forme == 0:
            for e, w in ((236, 14), (204, 4)):
                d.ellipse((256 - e, 256 - e, 256 + e, 256 + e), None, encre, w)
        elif forme == 1:
            for i in range(24):
                t = i / 24 * math.tau
                d.line([(256 + 190 * math.cos(t), 256 + 190 * math.sin(t)), (256 + 240 * math.cos(t), 256 + 240 * math.sin(t))], encre, 12)
            d.ellipse((80, 80, 432, 432), None, encre, 6)
        elif forme == 2:
            d.polygon([(256, 14), (498, 256), (256, 498), (14, 256)], None, encre, 12), d.polygon([(256, 48), (464, 256), (256, 464), (48, 256)], None, encre, 4)
        else:
            d.rounded_rectangle((18, 18, 494, 494), 60, None, encre, 14)
        a = [MOTS[m] for m in tirage(k)]
        titre(236, a[0][0][0] + "&" + a[1][0][0], encre, p, 170, 250), titre(338, a[0][0].upper(), encre, "ariblk", 44, 260)
        return
    # Posters: great flat shapes, a word, small print.
    h = r.random()
    cs = [hexa(h, .75, .30), hexa(h + .5, .65, .90), hexa(h + .08, .25, .96), hexa(h + .42, .8, .75)]
    r.shuffle(cs)
    im.paste(cs[0], (0, 0, N, N))
    forme = r.randrange(5)
    if forme == 0:
        for i in range(7):
            d.ellipse((256 - 250 + i * 34, 300 - 250 + i * 34, 256 + 250 - i * 34, 300 + 250 - i * 34), cs[1 + i % 3])
    elif forme == 1:
        for i in range(16):
            t = i / 16 * math.tau
            d.polygon([(256, 300)] + [(256 + 600 * math.cos(t + q), 300 + 600 * math.sin(t + q)) for q in (0, .2)], cs[1])
        d.ellipse((156, 200, 356, 400), cs[2])
    elif forme == 2:
        for i in range(9):
            x = 20 + i * 54
            d.rectangle((x, 420 - r.randrange(60, 270), x + 46, N), cs[1 + i % 3])
            for j in range(6):
                d.rectangle((x + 10, 430 - j * 30, x + 18, 440 - j * 30), cs[0])
    elif forme == 3:
        for i in range(8):
            for j in range(6):
                q = (i * 64, 130 + j * 64, i * 64 + 63, 193 + j * 64)
                a = r.choice((0, 90, 180, 270))
                d.pieslice((q[0] - (64 if a in (90, 180) else 0) * 0, q[1], q[2], q[3]), a, a + 180, cs[1 + (i + j) % 3])
    else:
        for i in range(6):
            pts = [(x, 190 + i * 56 + 26 * math.sin(x / 60 + i * .9)) for x in range(-20, 540, 12)]
            d.polygon(pts + [(540, 540), (-20, 540)], cs[1 + i % 3])
    d.rectangle((0, 0, N, 128), cs[0])
    clair = sum(int(cs[0][i:i + 2], 16) for i in (1, 3, 5)) > 390
    encre = "#16161c" if clair else "#fff6e2"
    titre(66, r.choice(["NUIT BLANCHE", "GRAND MARCHÉ", "BAL DES TOITS", "SOLDES", "CINÉ PLEIN CIEL", "NIGHT MARKET", "LE GRAND SAUT", "OPEN LATE", "FOIRE AUX DISQUES", "TOUT À 5", "LIVE TONIGHT", "FÊTE DU PALIER"]), encre, r.choice(("impact", "ariblk", "georgiab")), 96)
    d.rectangle((0, 462, N, N), cs[0])
    titre(488, r.choice(["samedi · niveau 40 · entrée libre", "tous les soirs jusqu'à l'aube", "quai 9 · dès 20 h", "vendredi 21 h · passerelle est"]), encre, "bahnschrift", 30)


def palette(r):
    """Colours that go together, linear: a dark or a pale room, wood, a strong touch, metal, light."""
    lin = lambda h, s, v: tuple(c ** 2.2 for c in colorsys.hsv_to_rgb(h % 1, s, v))
    h = r.random()
    sombre = r.random() < .55
    return {"mur": lin(h, r.uniform(.35, .7), r.uniform(.22, .42)) if sombre else lin(h, r.uniform(.12, .4), r.uniform(.68, .88)),
            "bois": r.choice([(.17, .075, .035), (.30, .15, .07), (.62, .36, .17), (.10, .055, .03), (.42, .25, .12)]), "accent": lin(h + r.choice((.45, .5, .55, .33)), r.uniform(.45, .72), r.uniform(.42, .72)),
            "metal": r.choice([(.78, .53, .20), (.55, .56, .57), (.80, .33, .15), (.05, .05, .055)]), "lueur": lin(h + r.choice((.5, .08)), r.uniform(.35, .75), 1.0)}


def modeler(o):
    globals().update({k: v for k, v in o.items() if not k.startswith("__")})
    # (What hangs is drawn out from under the lamps, which would burn it.)
    import etals_cafe
    return [etals_cafe.pendu(lambda r, plan, k=k: boutique(k, plan)) for k in range(COMBIEN)]


def pieces(metiers, sorte):
    """All the pieces of that sort these trades have, each with its trade."""
    import etals_gourmand, etals_loisirs, etals_mode
    return [(m, f) for m in metiers for p in (etals_gourmand, etals_loisirs, etals_mode) for f in p.MODULES.get(m, {}).get(sorte, [])]


def suite(r, choix, n):
    """n of them, never twice the same as long as there are others; the first trade the most."""
    out, reste = [], []
    while len(out) < n and choix:
        reste = reste or r.sample(choix, len(choix))
        a = reste.pop(0)
        if len(out) and len(choix) > 1 and a is out[-1]:
            continue
        out.append(a)
    return out


def boutique(k, plan):
    # (The room is the same for its three planes, what is in each has its own chance.)
    metiers, chambre = tirage(k), random.Random(GRAINE * 977 + k)
    p, r = palette(chambre), random.Random(f"{GRAINE}-{k}-{plan}")
    if plan == "fond":
        mur(p["mur"])
        for i, (m, f) in enumerate(suite(r, pieces(metiers, "mur"), 4)):
            f(r, float(i), p)
    elif plan == "milieu":
        n = r.choice((2, 3, 3))
        x = r.choice((0, 4 - n))
        for i, (m, f) in enumerate(suite(r, pieces(metiers, "comptoir"), n)):
            f(r, float(x + i), p)
        gens = pieces(metiers, "vendeur")
        if gens:
            r.choice(gens)[1](r, x + r.choice((.2, .5, n - 1.4)), p)
    else:
        cote = r.choice((0, 3))
        bas = suite(r, pieces(metiers, "vitrine"), 2)
        for i, (m, f) in enumerate(bas):
            # (The middle stays free: the way in, and what one sees through.)
            f(r, float((cote, 3 - cote)[i]), p)
        for x, (m, f) in zip(r.sample(range(4), r.choice((2, 3))), suite(r, pieces(metiers, "plafond"), 3)):
            f(r, float(x), p)


if __name__ == "__main__":
    # What the names and the choices are like.
    for k in range(COMBIEN):
        print(tirage(k), "|", NOMS[k][3], "|", NOMS[k + COMBIEN][3])
    assert len({tuple(tirage(k)) for k in range(COMBIEN)}) == COMBIEN and all(len(n) == 4 for n in NOMS)
