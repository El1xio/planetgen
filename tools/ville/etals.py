"""L'intérieur des boutiques : quarante métiers (huit ici, les autres dans les modules de PLUS) et seize boutiques tirées au sort (etals_hasard.py), modelés au hasard dans Blender (marchandises, meubles, vendeurs), photographiés bien de
face par Cycles en trois plans, que `shop_inside` (ground_city_shops.wgsl) remet en profondeur derrière chaque vitrine. Écrit
crates/planetgen-render/src/assets/etals-*.jpg et etals-masque.png. Aucune vraie marque.

    python tools/ville/etals.py [--grains 160] [--seul 1,4] [--planche apercu.jpg] [--graine 1] [--enseignes, qui ne refait que celles-ci]

Il faut Pillow et Blender 5.3 (BLENDER_EXE pour un autre)."""
import glob
import math
import os
import random
import subprocess
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "..", "..", "crates", "planetgen-render", "src", "assets")
sys.path.insert(0, ICI)
import etals_cafe
import etals_gourmand
import etals_hasard
import etals_loisirs
import etals_mode
import etals_rue
import etals_table

# Each of them: METIERS (n names), NOMS (their names over the doors, twice n), LAMPES, petit(im, d, k) that draws the small sign of the
# trade k (0 to n - 1) or a poster of its street (n to 2n - 1), modeler(o), which gives its n functions, `o` being all that `modeler` has here.
PLUS = [etals_table, etals_rue, etals_cafe, etals_gourmand, etals_loisirs, etals_mode, etals_hasard]
METIERS = ["superette", "burger", "composants", "habits", "protheses", "boulangerie", "jeux", "pub"] + [m for p in PLUS for m in p.METIERS]
# Metres of a picture, across and up (as in ground_city_shops.wgsl), then texels: the wall, what is before the window, the middle.
LARGE, HAUT, BAS = 4.0, 3.2, 2.0
PLANS = {"fond": (LARGE, HAUT, 1024, 1024), "devant": (LARGE, HAUT, 1024, 576), "milieu": (LARGE, BAS, 1024, 448)}
# The words on the wrappers: forty for what is eaten and drunk, eight for the chemist, sixteen for machines and games.
MOTS = ("SODA CHIPS CAFÉ THÉ COLA MIEL SAUCE GRILL BIÈRE CIDRE LAIT PÂTES SOUPE BISCUIT CHOCO PIMENT CITRON GIN ALE STOUT TONIC RHUM MENTHE OLIVES BEURRE FRITES CRACKERS JAM MOUTARDE RIZ SEL HUILE BACON POIVRE TOMATE CARAMEL GAUFRE NOIX PORTER BRIOCHE "
        "VITAMINE SIROP GEL PANSEMENT IODE BAUME SAVON TISANE RAM VOLT SYNTH LASER DRONE PIXEL TURBO ROBOT CODEC OPTIC SCORE TILT ZAP CIRCUIT BONUS LUNE").split()


# ---------------------------------------------------------------- outside of Blender

def police(nom, t):
    from PIL import ImageFont
    return ImageFont.truetype(f"C:/Windows/Fonts/{nom}.ttf", max(int(t), 6))


def burger(d, x, y, e):
    """A burger, `e` its half width."""
    d.pieslice((x - e, y - e * 1.05, x + e, y + e * .55), 180, 360, "#c9812f")
    d.pieslice((x - e * .8, y - e * .95, x + e * .5, y + e * .1), 190, 300, "#dd9c48")
    for i in range(7):
        d.ellipse((x + e * (-.6 + .19 * i), y - e * (.55 + .16 * (i % 3)), x + e * (-.53 + .19 * i), y - e * (.50 + .16 * (i % 3))), "#f6e3b5")
    d.rounded_rectangle((x - e * 1.06, y - e * .26, x + e * 1.06, y - e * .12), e * .07, "#5f9a34")
    d.rectangle((x - e * .98, y - e * .14, x + e * .98, y - e * .06), "#c23a22")
    d.polygon([(x - e, y - e * .07), (x + e, y - e * .07), (x + e * .7, y + e * .10), (x + e * .4, y - e * .02), (x, y + e * .13), (x - e * .5, y - e * .02)], "#f0b429")
    d.rounded_rectangle((x - e * 1.02, y - e * .02, x + e * 1.02, y + e * .20), e * .1, "#4a2413")
    d.polygon([(x - e, y - e * .04), (x + e, y - e * .04), (x + e * .7, y + e * .12), (x + e * .4, y), (x, y + e * .15), (x - e * .5, y)], "#f0b429")
    d.rounded_rectangle((x - e, y + e * .20, x + e, y + e * .48), e * .14, "#c07a2c")


# The names over the doors, two to each trade: ground, ink, font, word.
NOMS = [("#12573a", "#fff3d0", "ariblk", "ÉPICERIE DE NUIT"), ("#a81414", "#ffd21f", "impact", "BIG TONY'S BURGERS"), ("#0b1626", "#57d6ff", "bahnschrift", "PIÈCES & PUCES"), ("#17171a", "#f3efe6", "georgiab", "SECONDE PEAU"),
        ("#e9f4ee", "#0a8a43", "ariblk", "PHARMACIE"), ("#4a1c14", "#f4d28a", "georgiaz", "Boulangerie Lefèvre"), ("#1b0b33", "#ff3f9a", "impact", "SALLE DE JEUX"), ("#0f2a1e", "#e3b858", "georgiab", "THE RUSTY ANCHOR"),
        ("#f2c312", "#1c1c1c", "impact", "MINI MARKET 24/24"), ("#f3e7cf", "#b3201a", "impact", "SMASH & FRITES"), ("#1d1f22", "#ff8a2a", "ariblk", "BYTE & SONS"), ("#5b2233", "#f0dcc8", "georgiaz", "Friperie du Nord"),
        ("#0d2f36", "#bdf6ee", "bahnschrift", "MAINS NEUVES"), ("#7c1420", "#f7e6bf", "georgiab", "CAFÉ DES ASCENSEURS"), ("#0c1a3f", "#ffcf3a", "impact", "LUCKY TILT"), ("#2a0f12", "#dcae5c", "georgiab", "THE LAST LIFT")]


def petit(im, d, k):
    """Small signs, 512 a side: those of the eight trades here, slates, bills, the fronts of vending machines, menus lit from behind."""
    N, r = 512, random.Random(k + 3)
    titre = lambda y, mot, c, nom="impact", t=90: d.text((N / 2, y), mot, c, police(nom, t), anchor="mm")
    if k < 8:
        fond, encre = NOMS[k][:2]
        im.paste(fond, (0, 0, N, N))
        d.rectangle((14, 14, N - 15, N - 15), None, encre, 8)
        if k == 0:
            titre(180, "24/24", encre, "impact", 170), titre(350, "OUVERT", encre, "ariblk", 84)
        elif k == 1:
            burger(d, 256, 280, 180), titre(445, "MIAM", encre, "impact", 80)
        elif k == 2:
            for i in range(5):
                for q in ((130 + i * 63, 60, 142 + i * 63, 452), (60, 130 + i * 63, 452, 142 + i * 63)):
                    d.rectangle(q, encre)
            d.rectangle((110, 110, 402, 402), "#101c2c", encre, 8), titre(256, "0101", encre, "bahnschrift", 100)
        elif k == 3:
            d.line([(256, 150), (256, 200), (70, 330), (442, 330), (256, 200)], encre, 16, "curve"), d.arc((216, 80, 296, 160), 160, 90, encre, 16), titre(410, "OCCASION", encre, "georgiab", 62)
        elif k == 4:
            im.paste("#04140a", (0, 0, N, N))
            d.rectangle((40, 180, 472, 332), "#1fe070"), d.rectangle((180, 40, 332, 472), "#1fe070")
            d.rectangle((66, 206, 446, 306), "#04140a"), d.rectangle((206, 66, 306, 446), "#04140a"), titre(256, "+21°", "#1fe070", "bahnschrift", 92)
        elif k == 5:
            for i in range(5):
                d.ellipse((90 + i * 60, 150 - 22 * (2 - abs(i - 2)), 185 + i * 60, 300 - 6 * (2 - abs(i - 2))), "#d28a35", "#8a4f1a", 5)
            titre(390, "PAIN CHAUD", encre, "georgiab", 58)
        elif k == 6:
            d.polygon([(256, 60), (305, 190), (445, 195), (335, 280), (375, 415), (256, 335), (137, 415), (177, 280), (67, 195), (207, 190)], encre), titre(262, "JEUX", fond, "impact", 88)
        else:
            d.ellipse((221, 60, 291, 130), None, encre, 14), d.rectangle((246, 128, 266, 400), encre), d.rectangle((186, 160, 326, 178), encre)
            d.arc((110, 180, 402, 420), 15, 165, encre, 24), titre(455, "ALE & PIES", encre, "georgiab", 48)
    elif k in (8, 9):
        # Slates.
        im.paste("#1c201f", (0, 0, N, N)), d.rectangle((0, 0, N - 1, N - 1), None, "#6b4324", 26)
        titre(80, ("Plat du jour", "Today's Ales")[k - 8], "#f2ecd9", "georgiaz", 62)
        for i, l in enumerate((["Bœuf carottes  14", "Croque  9", "Soupe  6", "Tarte citron  7", "Café  2"], ["Old Boiler  6", "Black Tar Stout  7", "Fish & chips  15", "Steak pie  13", "Cider  5"])[k - 8]):
            d.text((60, 140 + i * 64), l, ("#f2ecd9", "#f0c96a", "#e9a0a0")[i % 3], police("georgiai", 42))
    elif k in (10, 11):
        # Bills.
        im.paste(("#d8421e", "#20304f")[k - 10], (0, 0, N, N))
        if k == 10:
            burger(d, 256, 300, 170), titre(90, "2 POUR 1", "#ffe36b", "impact", 120), titre(460, "JUSQU'À L'AUBE", "#fff", "impact", 56)
        else:
            d.ellipse((130, 130, 382, 382), "#f3c14a"), titre(256, "CONCERT", "#b3201a", "impact", 104), titre(70, "CE SOIR", "#f3efe6", "impact", 90), titre(450, "ENTRÉE LIBRE", "#f3efe6", "ariblk", 48)
    elif k in (12, 13):
        # A vending machine, as tall as two of these: this is its glass, squeezed.
        c = ("#b81d1d", "#1d4fa8")[k - 12]
        im.paste(c, (0, 0, N, N))
        d.rectangle((26, 60, 380, 440), "#eef4f6")
        for j in range(5):
            for i in range(7):
                q = ["#c22a20", "#e0a021", "#1f6f8f", "#2b8b4a", "#f1efe8", "#7a2f52", "#26282e"][(i // 2 + j * 3 + k) % 7]
                x, y = 38 + i * 49, 72 + j * 74
                d.rounded_rectangle((x, y, x + 36, y + 54), 7, q), d.rectangle((x, y + 18, x + 36, y + 32), "#fff"), d.rectangle((x + 5, y + 4, x + 9, y + 50), "#ffffff")
            d.rectangle((26, 130 + j * 74, 380, 137 + j * 74), "#9aa4aa")
        d.rectangle((400, 90, 486, 190), "#0b1a22", "#dfe6e8", 4), d.text((443, 140), "2.50", "#58ff9a", police("bahnschrift", 36), anchor="mm")
        for i in range(9):
            d.rectangle((406 + i % 3 * 27, 215 + i // 3 * 30, 426 + i % 3 * 27, 238 + i // 3 * 30), "#d9dde0")
        d.rectangle((26, 458, 380, 498), "#0c0d10"), titre(30, ("BOISSONS", "SNACKS")[k - 12], "#fff", "impact", 50)
    else:
        # A menu lit from behind.
        im.paste(("#fff4dc", "#26150e")[k - 14], (0, 0, N, N))
        encre = ("#8f1a12", "#ffd089")[k - 14]
        titre(48, ("NOS BURGERS", "CAFÉ · BRASSERIE")[k - 14], encre, ("impact", "georgiab")[k - 14], (70, 42)[k - 14])
        for j in range(3):
            for i in range(3):
                x, y = 90 + i * 166, 150 + j * 130
                if k == 14:
                    burger(d, x, y, 56)
                else:
                    d.ellipse((x - 58, y - 34, x + 58, y + 34), "#efe9dc"), d.ellipse((x - 38, y - 22, x + 38, y + 22), r.choice(["#8a4a1c", "#c9812f", "#5f7a34", "#a33422"]))
                d.text((x, y + 56), f"{r.randrange(5, 19)}.{r.choice('059')}0", encre, police("ariblk", 28), anchor="mm")


def sur_deux(noms, petit, ordre):
    """Two sheets: the names, sixteen bands of 8 to 1; then what hangs, stands and is stuck, four by four."""
    from PIL import Image, ImageDraw
    a, b = Image.new("RGB", (1024, 1024)), Image.new("RGB", (1024, 1024))
    for k, (fond, encre, nom, mot) in enumerate(noms):
        im = Image.new("RGB", (2048, 256), fond)
        d = ImageDraw.Draw(im)
        if nom.startswith("georgia"):
            d.rectangle((16, 16, 2031, 239), None, encre, 5)
            d.rectangle((30, 30, 2017, 225), None, encre, 2)
        if "burger" in ordre[k % 8]:
            for i in range(0, 2048, 64):
                d.rectangle((i, 224, i + 31, 255), encre)
        t = 170
        while d.textlength(mot, police(nom, t)) > 1500:
            t -= 4
        d.text((1130 if "burger" in ordre[k % 8] or mot == "PHARMACIE" else 1024, 122), mot, encre, police(nom, t), anchor="mm")
        if "burger" in ordre[k % 8]:
            burger(d, 150, 125, 92)
        if mot == "PHARMACIE":
            d.rectangle((110, 90, 270, 146), encre)
            d.rectangle((162, 38, 218, 198), encre)
        a.paste(im.resize((1024, 128), Image.LANCZOS).crop((0, 0, 1024, 128)).resize((1024, 64), Image.LANCZOS), (0, k * 64))
    N = 512
    for k in range(16):
        im = Image.new("RGB", (N, N), "#101114")
        petit(im, ImageDraw.Draw(im), k)
        b.paste(im.resize((256, 256), Image.LANCZOS), (k % 4 * 256, k // 4 * 256))
    return a, b


def enseignes():
    """All the sheets, three for eight trades: a first name and a second, a third and a fourth (etals_hasard.nom); own small signs, then as many posters."""
    noms, propres, affiches = [NOMS[:8], NOMS[8:]], [(petit, k) for k in range(8)], [(petit, k) for k in range(8, 16)]
    for m in PLUS:
        n = len(m.METIERS)
        noms = [noms[0] + m.NOMS[:n], noms[1] + m.NOMS[n:]]
        propres, affiches = propres + [(m.petit, k) for k in range(n)], affiches + [(m.petit, k) for k in range(n, 2 * n)]
    out = []
    for i in range(0, len(METIERS), 8):
        ici = lambda l: (l[i:i + 8] + [None] * 8)[:8]
        huit = ici(propres) + ici(affiches)
        rien = ("#101114", "#101114", "impact", "-")
        eux = (METIERS[i:i + 8] + ["-"] * 8)[:8]
        de = lambda m: etals_hasard.tirage(int(m[6:])) if m.startswith("hasard") else [m]
        tires = [etals_hasard.nom(de(m), v) if m != "-" else rien for v in (2, 3) for m in eux]
        a, b = sur_deux([n or rien for n in ici(noms[0]) + ici(noms[1])], lambda im, d, k: huit[k] and huit[k][0](im, d, huit[k][1]), eux)
        out += [a, sur_deux(tires, lambda *a: None, ["-"] * 8)[0], b]
    return out


def etiquettes(chemin):
    """Sixty-four wrappers, eight by eight: a ground, a shape, a word, small print."""
    from PIL import Image, ImageDraw
    f = lambda t: police("impact ariblk georgiab".split()[k % 3], t)
    r = random.Random(7)
    fonds = ["#b3261e", "#e8e2d2", "#e0a021", "#1f4e79", "#2b6b4a", "#f1efe8", "#d9622b", "#23252b", "#7a2f52", "#c9d6d8", "#5d3a22", "#e6c9b8", "#3a7d8c", "#8c1c2b", "#d8cfa8", "#40506b"]
    encres = ["#f6f1e4", "#1b1b1e", "#c22a20", "#f0c040"]
    N = 256
    tout = Image.new("RGB", (8 * N, 8 * N))
    for k in range(64):
        a = fonds[(k * 5 + r.randrange(3)) % len(fonds)]
        clair = sum(int(a[i:i + 2], 16) for i in (1, 3, 5)) > 380
        im = Image.new("RGB", (N, N), a)
        d = ImageDraw.Draw(im)
        b, encre = r.choice(fonds), "#1c1c20" if clair else "#f6f1e4"
        forme = k % 6
        if forme == 0:
            d.rectangle((0, N * .62, N, N), b)
        elif forme == 1:
            d.ellipse((N * .15, N * .38, N * .85, N * 1.02), b)
            burger(d, N * .5, N * .72, N * .24)
        elif forme == 2:
            for i in range(-8, 9, 2):
                d.polygon([(i * 32, N), (i * 32 + 32, N), (i * 32 + 32 + N, 0), (i * 32 + N, 0)], b)
            d.rectangle((N * .1, N * .16, N * .9, N * .66), a)
        elif forme == 3:
            for i in range(24):
                t = i / 24 * math.tau
                d.polygon([(N / 2, N * .55), (N / 2 + 300 * math.cos(t), N * .55 + 300 * math.sin(t)), (N / 2 + 300 * math.cos(t + .13), N * .55 + 300 * math.sin(t + .13))], b)
        elif forme == 4:
            d.rectangle((N * .08, N * .08, N * .92, N * .92), None, encre, 5)
        else:
            d.rectangle((0, 0, N * .28, N), b)
        mot = MOTS[k]
        t = min(110, int(330 / len(mot)))
        t = t if k % 3 != 1 else int(t * .78)
        d.text((N / 2, N * .32), mot, encre, f(t), anchor="mm")
        for i in range(r.randrange(2, 5)):
            d.rectangle((N * .12, N * (.74 + .05 * i), N * r.uniform(.4, .86), N * (.755 + .05 * i)), encre)
        if r.random() < .5:
            d.ellipse((N * .70, N * .04, N * .96, N * .30), encres[r.randrange(4)])
        tout.paste(im, (k % 8 * N, k // 8 * N))
    tout.save(chemin)


def photographier(tmp, qui, grains, bavard):
    blender = os.environ.get("BLENDER_EXE") or sorted(glob.glob("C:/Program Files/Blender Foundation/*/blender.exe"))[-1]
    subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", os.path.abspath(__file__), "--", tmp, ",".join(map(str, qui)), grains], check=True, stdout=None if bavard else subprocess.DEVNULL)


def main():
    from PIL import Image
    args = sys.argv[1:]
    lire = lambda nom, sinon: args[args.index(nom) + 1] if nom in args else sinon
    qui = [int(k) for k in lire("--seul", ",".join(map(str, range(len(METIERS))))).split(",")]
    tmp = lire("--dossier", os.path.join(tempfile.gettempdir(), "etals"))
    os.makedirs(tmp, exist_ok=True)
    etiquettes(os.path.join(tmp, "etiquettes.png"))
    feuilles = enseignes()
    for k in range(len(feuilles) // 3):
        feuilles[3 * k + 2].save(os.path.join(tmp, f"petits{k}.png"))
    if "--enseignes" not in args:
        photographier(tmp, qui, lire("--grains", "160"), "--bavard" in args)
    image = lambda k, plan: Image.open(os.path.join(tmp, f"{METIERS[k]}-{plan}.png"))
    planche = lire("--planche", None)
    if planche:
        p = Image.new("RGB", (len(qui) * 640, 512 + 512 + 256), "#303338")
        for i, k in enumerate(qui):
            y = 0
            for plan, h in (("fond", 512), ("devant", 512), ("milieu", 256)):
                im = image(k, plan).convert("RGBA").resize((640, h))
                p.paste(im, (i * 640, y), im)
                y += h
        p.save(planche, quality=90)
    if planche:
        t = Image.new("RGB", (3072, 1024 * (len(feuilles) // 3)))
        for k, im in enumerate(feuilles):
            t.paste(im, (k % 3 * 1024, k // 3 * 1024))
        t.save(planche.replace(".jpg", "-enseignes.jpg"), quality=90)
    if len(qui) < len(METIERS):
        return
    # Files of eight trades: city_shops.rs reads several at once, and one trade done again does not change them all.
    for n in range(0, len(METIERS), 8):
        e = Image.new("RGB", (1024, 3072))
        for k in range(3):
            e.paste(feuilles[n // 8 * 3 + k].transpose(Image.FLIP_TOP_BOTTOM), (0, k * 1024))
        # (The letters need their colours whole.)
        e.save(os.path.join(SORTIE, f"etals-enseignes-{n // 8}.jpg"), quality=90, subsampling=0)
        if "--enseignes" in args:
            continue
        fond, devant, masque = Image.new("RGB", (1024, 8192)), Image.new("RGB", (1024, 8192)), Image.new("L", (1024, 8192))
        for k in range(8):
            # (First row at the foot, as all the tiles.)
            pose = lambda plan: image(n + k, plan).transpose(Image.FLIP_TOP_BOTTOM)
            fond.paste(pose("fond").convert("RGB"), (0, k * 1024))
            for plan, y in (("milieu", 0), ("devant", 448)):
                im = pose(plan).convert("RGBA")
                # (Laid on black: what the mask lets through is already less.)
                noir = Image.new("RGBA", im.size, "black")
                noir.alpha_composite(im)
                devant.paste(noir.convert("RGB"), (0, k * 1024 + y))
                masque.paste(im.getchannel("A"), (0, k * 1024 + y))
        fond.save(os.path.join(SORTIE, f"etals-fonds-{n // 8}.jpg"), quality=88)
        devant.save(os.path.join(SORTIE, f"etals-devants-{n // 8}.jpg"), quality=88)
        masque.quantize(16).convert("L").save(os.path.join(SORTIE, f"etals-masque-{n // 8}.png"), optimize=True)


# ---------------------------------------------------------------- in Blender

def modeler():
    import bmesh
    import bpy
    from mathutils import Matrix, Vector

    tmp, qui, grains = sys.argv[sys.argv.index("--") + 1:]
    TAU = math.tau
    LABS = []
    sc = bpy.context.scene

    def vider():
        bpy.ops.wm.read_factory_settings(use_empty=True)

    # ---- What things are made of: the colour, the wrapper and the glow come from the object.
    def matiere(nom, rough=.5, metal=0.0, etiquette=False, brille=0.0, verre=False, tissu=False, bois=False):
        m = bpy.data.materials.get(nom)
        if m:
            return m
        m = bpy.data.materials.new(nom)
        m.use_nodes = True
        t = m.node_tree
        b = t.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
        info = t.nodes.new("ShaderNodeObjectInfo")
        couleur = info.outputs["Color"]
        if etiquette:
            uv = t.nodes.new("ShaderNodeUVMap")
            lab = t.nodes.new("ShaderNodeAttribute")
            lab.attribute_type, lab.attribute_name = "OBJECT", "lab"
            add = t.nodes.new("ShaderNodeVectorMath")
            add.operation = "ADD"
            t.links.new(uv.outputs[0], add.inputs[0])
            t.links.new(lab.outputs["Vector"], add.inputs[1])
            im = t.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(os.path.join(tmp, "etiquettes.png"), check_existing=True)
            t.links.new(add.outputs[0], im.inputs[0])
            couleur = im.outputs[0]
        if tissu or bois:
            co = t.nodes.new("ShaderNodeTexCoord")
            place = t.nodes.new("ShaderNodeMapping")
            place.inputs["Scale"].default_value = (240, 240, 240) if tissu else (3, 3, 40)
            n = t.nodes.new("ShaderNodeTexNoise")
            n.inputs["Detail"].default_value = 6
            t.links.new(co.outputs["Object"], place.inputs[0])
            t.links.new(place.outputs[0], n.inputs["Vector"])
            mul = t.nodes.new("ShaderNodeMix")
            mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
            mul.inputs["Factor"].default_value = .55
            t.links.new(couleur, mul.inputs[6])
            t.links.new(n.outputs[0], mul.inputs[7])
            couleur = mul.outputs[2]
        t.links.new(couleur, b.inputs["Base Color"])
        if brille:
            t.links.new(couleur, b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = brille
        if verre:
            b.inputs["Transmission Weight"].default_value = .75
            b.inputs["Coat Weight"].default_value = .5
        m.diffuse_color = (.5, .5, .5, 1)
        return m

    M = lambda n: {
        "laque": lambda: matiere("laque", .28), "mat": lambda: matiere("mat", .75), "carton": lambda: matiere("carton", .55, etiquette=True),
        "film": lambda: matiere("film", .22, etiquette=True), "metal": lambda: matiere("metal", .32, 1.0), "chrome": lambda: matiere("chrome", .12, 1.0),
        "verre": lambda: matiere("verre", .06, verre=True), "tissu": lambda: matiere("tissu", .9, tissu=True), "bois": lambda: matiere("bois", .5, bois=True),
        "neon": lambda: matiere("neon", brille=7.0), "lampe": lambda: matiere("lampe", brille=.9), "ecran": lambda: matiere("ecran", brille=1.5, etiquette=True),
        "papier": lambda: matiere("papier", brille=.9, etiquette=True), "peau": lambda: matiere("peau", .5), **{f"petits{q}": lambda q=q: petits_(q) for q in range(9)}}[n]()

    def petits_(quelle):
        m = matiere(f"petits{quelle}", .4, brille=.8)
        if len([n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]) == 0:
            t, b = m.node_tree, m.node_tree.nodes["Principled BSDF"]
            im = t.nodes.new("ShaderNodeTexImage")
            im.image = bpy.data.images.load(os.path.join(tmp, f"petits{quelle}.png"), check_existing=True)
            t.links.new(t.nodes.new("ShaderNodeUVMap").outputs[0], im.inputs[0])
            t.links.new(im.outputs[0], b.inputs["Base Color"]), t.links.new(im.outputs[0], b.inputs["Emission Color"])
        return m

    def objet(me, at=(0, 0, 0), c=(.5, .5, .5), lab=None, turn=0.0, tilt=0.0, scale=1.0):
        o = bpy.data.objects.new("o", me)
        o.location, o.rotation_euler = at, (tilt, 0, turn)
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
        o.color = (*c[:3], 1)
        if lab is not None:
            # (The first row of the picture is the last of the uv.)
            o["lab"] = [lab % 8 / 8, (7 - lab // 8) / 8, 0.0]
        bpy.context.scene.collection.objects.link(o)
        return o

    def maille(v, f, mats, qui_=None, uv=None, lisse=False):
        me = bpy.data.meshes.new("m")
        me.from_pydata([tuple(p) for p in v], [], f)
        for m in mats:
            me.materials.append(M(m))
        if qui_:
            for p, k in zip(me.polygons, qui_):
                p.material_index = k
        couche = me.uv_layers.new(name="uv")
        if uv:
            for p in me.polygons:
                for l in p.loop_indices:
                    couche.data[l].uv = [min(max(x, .02), .98) / 8 for x in uv(me.vertices[me.loops[l].vertex_index].co, p.index)]
        for p in me.polygons:
            p.use_smooth = lisse
        me.update()
        return me

    def boite(w, d, h, mat="carton", rond=.004):
        """A box on its foot, its front at y = 0, planed edges; the wrapper goes on its front and its sides."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, d / 2, h / 2)) @ Matrix.Diagonal((w, d, h, 1)))
        if rond:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(rond, w / 5, d / 5, h / 5), segments=2, profile=.5, affect="EDGES")
        uv = bm.loops.layers.uv.new("uv")
        for f in bm.faces:
            for l in f.loops:
                p = l.vert.co
                x = p.y / d if abs(f.normal.x) > .8 else p.x / w + .5
                l[uv].uv = [min(max(q, .02), .98) / 8 for q in (x, p.z / h if abs(f.normal.z) < .8 else p.y / d)]
        me = bpy.data.meshes.new("b")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(M(mat))
        return me

    def tourne(prof, mats, n=28, ou=None, plat=1.0, bande=None):
        """What is turned: (radius, height) from the foot up; `ou`: the matter of each ring; `bande`: heights between which the wrapper goes round."""
        v = [(r * math.cos(TAU * k / n), plat * r * math.sin(TAU * k / n), z) for r, z in prof for k in range(n)]
        f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
        q = [ou[i] if ou else 0 for i in range(len(prof) - 1) for k in range(n)]
        f += [tuple(reversed(range(n))), tuple(range((len(prof) - 1) * n, len(prof) * n))]
        q += [ou[0] if ou else 0, ou[-1] if ou else 0]
        z0, z1 = bande or (prof[0][1], prof[-1][1])
        def uv(p, i):
            k = i % n
            a = (math.atan2(p.y, p.x) / TAU) % 1
            if k == n - 1 and a < .5:
                a += 1
            return (a * 2) % 1.0001, (p.z - z0) / max(z1 - z0, 1e-4)
        return maille(v, f, mats, q, uv, True)

    def barre(a, b, r=.01, c=(.05, .05, .055), mat="laque", n=10):
        a, b = Vector(a), Vector(b)
        o = objet(tourne([(r, 0), (r, (b - a).length)], [mat], n), a, c)
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        return o

    def bloc(x0, x1, y0, y1, z0, z1, c, mat="laque", rond=.006, lab=None):
        return objet(boite(x1 - x0, y1 - y0, z1 - z0, mat, rond), ((x0 + x1) / 2, y0, z0), c, lab)

    def tole(w, h, fx, mat, n=(24, 24), lab=False):
        """A sheet, `fx(s, t)` says where each of its points is (0 to 1, twice)."""
        a, b = n
        v = [fx(i / a, j / b) for j in range(b + 1) for i in range(a + 1)]
        f = [(j * (a + 1) + i, j * (a + 1) + i + 1, (j + 1) * (a + 1) + i + 1, (j + 1) * (a + 1) + i) for j in range(b) for i in range(a)]
        me = maille(v, f, [mat], None, None, True)
        for p in me.polygons:
            for l in p.loop_indices:
                k = me.loops[l].vertex_index
                me.uv_layers[0].data[l].uv = (min(max(k % (a + 1) / a, .02), .98) / 8, min(max(k // (a + 1) / b, .02), .98) / 8)
        return me

    formes_ = {}

    def sculpte(nom, x, y, z, e=1.0, turn=0.0, tilt=0.0, c=None):
        """A shape of sculta/boutiques. `c`: other colours, by the name of a part or of a matter."""
        if nom not in formes_:
            points, parts, cle = [], {}, None
            for l in open(os.path.join(ICI, "sculta", "boutiques", nom + ".obj"), encoding="ascii"):
                q = l.split()
                if q[0] == "v":
                    points.append([float(a) for a in q[1:]])
                elif q[0] == "o":
                    piece = q[1]
                elif q[0] == "usemtl":
                    cle = (piece, *q[1].split(":"))
                elif q[0] == "f":
                    parts.setdefault(cle, []).append([int(a) - 1 for a in q[1:]])
            formes_[nom] = []
            for (piece, mat, coul), f in parts.items():
                la = {a: i for i, a in enumerate(sorted({a for t in f for a in t}))}
                me = maille([points[a] for a in la], [[la[a] for a in t] for t in f], [mat], lisse=True)
                me.set_sharp_from_angle(angle=math.radians(35))
                formes_[nom].append((piece, mat, tuple(map(float, coul.split(","))), me))
        c = c or {}
        return [objet(me, (x, y, z), c.get(piece, c.get(mat, coul)), None, turn, tilt, e) for piece, mat, coul, me in formes_[nom]]

    teinte = lambda r, *cs: (lambda c, k: tuple(min(x * k, 1) for x in c))(r.choice(cs), r.uniform(.75, 1.2))
    BLANC, NOIR, INOX, BOIS, SOMBRE = (.72, .71, .68), (.025, .026, .03), (.55, .56, .57), (.30, .15, .07), (.10, .055, .03)
    VIVES = [(.55, .05, .04), (.70, .33, .04), (.05, .19, .40), (.06, .30, .18), (.75, .72, .62), (.35, .06, .22), (.62, .50, .10), (.05, .33, .38)]
    TISSUS = [(.03, .032, .04), (.12, .13, .14), (.20, .17, .12), (.30, .27, .22), (.06, .08, .14), (.24, .05, .05), (.55, .53, .48), (.45, .20, .05), (.09, .12, .08)]

    # ---- The wares: each a function of chance, giving a mesh, how wide it is, how high, its colour, whether it bears a wrapper.
    def carton_(r, haut):
        w, h = r.uniform(.07, .20), haut / r.choice((1, 1, 2, 2, 3)) * r.uniform(.86, .98)
        return boite(w, r.uniform(.05, .12), h), w, h, BLANC, True

    def bouteille(r, haut, alcool=False):
        h = min(r.uniform(.22, .34), haut)
        R = h * r.uniform(.12, .17)
        e = r.uniform(.5, .66)
        prof = [(R * .92, 0), (R, .01), (R, h * .12), (R, h * e * .9), (R, h * e), (R * .82, h * (e + .08)), (R * .36, h * (e + .18)), (R * .34, h * .92), (R * .42, h * .925), (R * .42, h)]
        me = tourne(prof, ["verre" if alcool or r.random() < .5 else "laque", "film", "laque"], 24, [0, 0, 1, 0, 0, 0, 0, 2, 2], 1, (h * .12, h * e * .9))
        c = teinte(r, (.35, .13, .02), (.05, .20, .07), (.55, .56, .55), (.50, .24, .03), (.10, .28, .38)) if alcool else teinte(r, *VIVES)
        return me, R * 2.15, h, c, True

    def canette(r, haut):
        h, R = r.choice((.122, .168)), .033
        prof = [(R * .8, 0), (R, .012), (R, h - .014), (R * .84, h - .002), (R * .8, h - .006), (.001, h - .006)]
        return tourne(prof, ["film", "chrome"], 24, [1, 0, 1, 1, 1], 1, (.012, h - .014)), .069, h, INOX, True

    def bocal(r, haut):
        h = min(r.uniform(.14, .26), haut)
        R = h * r.uniform(.30, .42)
        prof = [(R * .9, 0), (R, .015), (R, h * .74), (R * .86, h * .82), (R * .9, h * .83), (R * .9, h * .97), (R * .84, h)]
        return tourne(prof, ["laque", "film", "metal"], 28, [0, 0, 0, 0, 2, 2], 1), R * 2.1, h, teinte(r, (.40, .16, .03), (.20, .24, .05), (.50, .33, .10), (.28, .05, .03), (.16, .09, .04), (.55, .48, .34)), False

    def sachet(r, haut):
        w, h = r.uniform(.15, .22), min(r.uniform(.22, .32), haut)
        e, g = r.uniform(.03, .05), r.uniform(0, 9)
        def fx(s, t):
            b = (max(4 * s * (1 - s), 0) * max(4 * t * (1 - t), 0)) ** .45
            return ((s - .5) * w * (1 - .06 * math.sin(math.pi * t)), .05 - e * b - .004 * math.sin(s * 23 + g) * math.sin(t * 17 + g) * b, t * h)
        return tole(w, h, fx, "film"), w * 1.02, h, BLANC, True

    def gobelet(r, haut):
        h = min(.12, haut)
        return tourne([(.036, 0), (.050, h * .94), (.054, h * .95), (.054, h), (.001, h)], ["carton", "laque"], 28, [0, 1, 1, 1], 1, (0, h * .94)), .11, h, BLANC, True

    def tranches(r, haut):
        """Books, tapes, discs: a dozen backs in a row."""
        w, h = r.uniform(.014, .034), min(r.uniform(.17, .26), haut)
        return boite(w, .14, h, "carton", .002), w * 1.03, h * r.uniform(.96, 1), BLANC, True

    def appareil(r, haut):
        w, h = r.uniform(.14, .34), min(r.uniform(.10, .22), haut)
        me = boite(w, .12, h, "laque", .008)
        e = boite(w * .8, .004, h * .66, "ecran", 0)
        return (me, e, h * .17), w, h, teinte(r, NOIR, (.12, .125, .13), (.45, .44, .40)), True

    def basket(r, haut):
        """A shoe, from its side."""
        def fx(s, t):
            a = TAU * t
            x = (s - .5) * .27
            hz = (.055 + .055 * (1 - s) ** 1.2 + .02 * math.sin(math.pi * s)) * math.sin(math.pi * min(max(s * .96 + .02, 0), 1)) ** .35
            return (x, .05 + .042 * math.sin(math.pi * (s * .9 + .08)) ** .4 * math.cos(a), .028 + max(hz * (.5 + .5 * math.sin(a)), 0))
        me = tole(1, 1, fx, "tissu", (22, 18))
        return (me, boite(.275, .10, .03, "mat", .012), None), .30, .13, teinte(r, *TISSUS, *VIVES), False

    def bras(r, haut):
        """An arm of metal, upright, its hand open."""
        prof = [(.048, 0), (.052, .02), (.044, .10), (.030, .15), (.034, .16), (.034, .185), (.030, .20), (.040, .26), (.034, .36), (.022, .40)]
        me = tourne(prof, ["laque", "chrome", "mat"], 24, [1, 0, 0, 2, 1, 2, 0, 0, 2], .85)
        return me, .16, .60, teinte(r, (.60, .58, .54), (.09, .095, .10), (.42, .10, .05), (.30, .33, .36)), False

    def poser(sorte, r, x, y, z, haut):
        """One of them there. How wide it is."""
        me, w, h, c, lab = sorte
        k = sorte_lab[id(me) if not isinstance(me, tuple) else id(me[0])]
        t = r.uniform(-.06, .06)
        if isinstance(me, tuple):
            corps, autre, up = me
            if up is None:
                objet(corps, (x, y, z), c, None, t)
                objet(autre, (x, y, z), (.75, .74, .70), None, t)
            else:
                objet(corps, (x, y, z), c, None, 0)
                objet(autre, (x, y - .003, z + up), BLANC, k, 0)
        else:
            objet(me, (x, y, z), c, k if lab else None, t)
        if h == .60:
            for j in range(5):
                a = (j - 2) * .16
                p = Vector((x + math.sin(a) * .03, y, z + .40))
                m = p + Vector((math.sin(a) * .06, -.012, math.cos(a) * (.05 if j else .02)))
                q = m + Vector((math.sin(a) * .03, -.03, math.cos(a) * .045))
                barre(p, m, .010, c)
                barre(m, q, .008, (.4, .41, .42), "chrome")
        return w
    sorte_lab = {}

    def rangee(r, x0, x1, y, z, haut, sortes, fond=2, plein=.975):
        """A shelf filled as in a shop: runs of the same thing side by side, some of them short of a few."""
        x = x0
        while x < x1 - .05:
            s = r.choice(sortes)(r, haut - .03)
            me = s[0][0] if isinstance(s[0], tuple) else s[0]
            sorte_lab[id(me)] = r.choice(LABS)
            w = s[1] + r.uniform(.003, .012)
            n = max(1, min(int(r.uniform(.18, .46) / w), int((x1 - x) / w)))
            if x + w > x1:
                x += .04
                continue
            for i in range(n):
                if r.random() > plein:
                    continue
                for j in range(r.randint(1, fond)):
                    # (Piled up, where it stands by itself and there is room.)
                    for t in range(max(1, int((haut - .02) / s[2]) - (r.random() < .25)) if s[4] and s[2] != .60 else 1):
                        poser(s, r, x + w * (i + .5), y + r.uniform(0, .012) + j * .11, z + t * s[2], haut)
            # (Its price, on the edge of the shelf.)
            if r.random() < .8:
                bloc(x + w * n / 2 - .025, x + w * n / 2 + .025, y - .022, y - .018, z - .035, z - .003, teinte(r, (.80, .78, .70), (.80, .62, .10), (.75, .10, .06)), "mat", 0)
            x += w * n + r.uniform(.004, .03)

    def etagere(r, x0, x1, z0, z1, n, sortes, y=1.0, d=.36, c=(.62, .62, .60), lumiere=(1, .93, .82), mat="laque"):
        """Shelves against the wall, a line of light under each."""
        bloc(x0, x1, y + d, y + d + .02, z0, z1, tuple(k * .8 for k in c), mat)
        for x in (x0, x1 - .03):
            bloc(x, x + .03, y - .02, y + d, z0, z1, c, mat)
        pas = (z1 - z0) / n
        for i in range(n + 1):
            z = z0 + pas * i
            bloc(x0, x1, y - .02, y + d, z - .03, z, c, mat)
            if i:
                bloc(x0 + .05, x1 - .05, y + .01, y + .025, z - .045, z - .031, lumiere, "neon", 0)
            if i < n:
                rangee(r, x0 + .035, x1 - .035, y, z, pas - .05, sortes)

    def affiche(x, y, z, w, h, r, mat="carton", lab=None, cadre=True):
        if cadre:
            bloc(x - .015, x + w + .015, y, y + .02, z - .015, z + h + .015, NOIR)
        bloc(x, x + w, y - .004, y, z, z + h, BLANC, mat, 0, r.choice(LABS) if lab is None else lab)

    def lanterne(x, y, z, R, c, r, lab=None):
        n = 9
        prof = [(R * .45, 0), (R * .5, .02)]
        for i in range(n * 2 + 1):
            t = i / (n * 2)
            prof.append((R * (math.sin(math.pi * (.14 + .72 * t)) ** .8 + (.03 if i % 2 else 0)), .02 + R * 2.5 * t))
        h = prof[-1][1]
        prof += [(R * .5, h), (R * .45, h + .02)]
        objet(tourne(prof, ["mat", "lampe"], 36, [0] + [1] * (len(prof) - 3) + [0]), (x, y, z), c)
        barre((x, y, z + h), (x, y, z + h + .3), .004)

    def corps(r, x, y, z, tete=True, manteau=None, jambes=None, peau=(.55, .36, .26), turn=0.0, visiere=False, tablier=False):
        """Someone at their work, or (no `tete`) a figure in a window."""
        etals_table.personne(r, x, y, manteau or teinte(r, *TISSUS), jambes or teinte(r, *TISSUS[:5]), tablier or None, peau=peau, turn=turn, z=z, visiere=(.05, .75, .95) if visiere else None, mannequin=not tete)

    boules = {}

    def boule(R, mat="peau"):
        if (R, mat) not in boules:
            n = 14
            boules[R, mat] = tourne([(max(R * math.sin(math.pi * i / n), 1e-4), -R * math.cos(math.pi * i / n)) for i in range(n + 1)], [mat], 24)
        return boules[R, mat]

    def penderie(r, x0, x1, y, z, haut=1.0):
        """Coats side by side on a rail, seen from their edge."""
        barre((x0, y, z + haut + .10), (x1, y, z + haut + .10), .013, INOX, "chrome")
        x = x0 + .06
        while x < x1 - .05:
            c, n = teinte(r, *TISSUS, *TISSUS, *VIVES[:4]), r.randint(1, 4)
            long = r.uniform(.62, .96) * haut
            for _ in range(n):
                if x > x1 - .05:
                    break
                g, e = r.uniform(0, 9), r.uniform(.016, .028)
                def fx(s, t):
                    a = TAU * s
                    w = e * (1 + .5 * (1 - t)) * (1 + .35 * math.sin(7 * t + g + 3 * a))
                    d = (.20 + .03 * math.sin(9 * a + g)) * (1 if t < .86 else 1 - (t - .86) * 4.4)
                    return (w * math.cos(a) + .012 * math.sin(4 * t + g), d * math.sin(a), haut + .03 - long * (1 - t))
                objet(tole(1, 1, fx, "tissu", (30, 26)), (x, y, z), c, None, r.uniform(-.10, .10))
                barre((x, y, z + haut), (x, y, z + haut + .12), .003, INOX, "chrome", 6)
                x += e * 2 + r.uniform(.012, .03)

    def cables(r, x0, x1, y, z0, z1, n):
        for _ in range(n):
            a, b = (r.uniform(x0, x1), y + r.uniform(0, .06), z1), (r.uniform(x0, x1), y + r.uniform(0, .06), z1 - r.uniform(0, .08))
            c, bas = teinte(r, NOIR, NOIR, (.35, .04, .03), (.05, .14, .30), (.5, .36, .05)), r.uniform(.2, 1) * (z1 - z0)
            p = [Vector(a).lerp(Vector(b), i / 14) - Vector((0, 0, bas * 4 * (i / 14) * (1 - i / 14))) for i in range(15)]
            for s, t in zip(p, p[1:]):
                barre(s, t, .006, c, "laque", 6)

    # ---- The trades. `plan`: which of the three pictures; y goes into the shop.
    def mur(c, mat="mat"):
        bloc(0, LARGE, 1.42, 1.46, 0, HAUT, c, mat, 0)
        bloc(0, LARGE, .0, 1.42, -.05, 0, tuple(x * .5 for x in c), "laque", 0)

    def rampe(c, z=3.02, n=3):
        for i in range(n):
            x = LARGE * (i + .5) / n
            bloc(x - .5, x + .5, .55, .60, z, z + .04, c, "neon")

    def comptoir(r, x0, x1, c, mat="bois", h=.98, y=.5):
        bloc(x0, x1, y, y + .5, 0, h - .05, c, mat)
        bloc(x0 - .04, x1 + .04, y - .06, y + .54, h - .05, h, tuple(min(k * 1.6, .8) for k in c), "laque", .015)
        n = max(1, round((x1 - x0) / .5))
        for i in range(n + 1):
            x = x0 + (x1 - x0 - .03) * i / n
            bloc(x, x + .03, y - .015, y, .05, h - .06, tuple(k * .6 for k in c), mat)

    def rideau(r, x0, x1, z0, z1, c, lab):
        """Cloth hung in the doorway, in strips."""
        barre((x0 - .1, .12, z1), (x1 + .1, .12, z1), .014, BOIS, "bois")
        n = max(2, round((x1 - x0) / .42))
        for i in range(n):
            a, b, g = x0 + (x1 - x0) * i / n + .008, x0 + (x1 - x0) * (i + 1) / n - .008, r.uniform(0, 9)
            fx = lambda s, t: (a + (b - a) * s, .12 + .022 * math.sin(s * 9 + g) * (1 - t), z0 + (z1 - z0) * t)
            objet(tole(1, 1, fx, "tissu", (24, 14)), (0, 0, 0), c)
            m = (a + b) / 2
            objet(tole(1, 1, lambda s, t: (m + .12 * (s - .5) * 2, .092 + .022 * math.sin((.2 + .6 * s) * 9 + g) * .5, z0 + (z1 - z0) * (.28 + .5 * t)), "carton", (10, 4)), (0, 0, 0), BLANC, lab)

    def hamburger(r, x, y, z, R):
        """A real one: two buns, leaves that stick out, cheese that hangs."""
        t = lambda prof, c, mat="mat", dz=0.0: objet(tourne([(a_ * R, b_ * R) for a_, b_ in prof], [mat], 32), (x, y, z + dz * R), c)
        t([(.86, 0), (.97, .08), (.98, .24), (.9, .30)], (.55, .27, .07))
        t([(.9, 0), (1.03, .04), (1.05, .20), (.95, .27)], (.10, .035, .015), dz=.30)
        objet(tole(1, 1, lambda s, t_: (R * 1.0 * (s * 2 - 1), R * (t_ * 2 - 1), .015 * R - .30 * R * max(abs(s * 2 - 1) ** 6, abs(t_ * 2 - 1) ** 6) * .6), "laque", (16, 16)), (x, y, z + .60 * R), (.85, .45, .04), None, .5)
        g = r.uniform(0, 9)
        objet(tole(1, 1, lambda s, t_: (R * (.3 + .82 * t_) * math.cos(TAU * s), R * (.3 + .82 * t_) * math.sin(TAU * s), .10 * R * t_ * math.sin(s * 60 + g)), "mat", (90, 6)), (x, y, z + .66 * R), (.16, .38, .05))
        t([(.93, 0), (.95, .05), (.93, .10)], (.55, .05, .03), "laque", .68)
        t([(.92, 0), (1.0, .10), (.97, .30), (.80, .55), (.45, .72), (.001, .78)], (.60, .29, .07), "laque", .78)
        for _ in range(26):
            a, q = r.uniform(0, TAU), r.uniform(.1, .72)
            objet(boule(.012, "mat"), (x + R * q * math.cos(a), y + R * q * math.sin(a), z + R * (.78 + .78 * (1 - q ** 2.6 * .55))), (.85, .72, .45), scale=(R * 3, R * 2, R * 1.5))

    def frites(r, x, y, z):
        objet(boite(.10, .05, .11, "laque", .008), (x, y, z), (.60, .03, .025))
        for _ in range(16):
            a = (x + r.uniform(-.042, .042), y + r.uniform(.008, .042), z + .06)
            barre(a, (a[0] + r.uniform(-.02, .02), a[1] + r.uniform(-.01, .01), z + r.uniform(.13, .18)), .005, (.80, .50, .10), "mat", 4)

    def miche(r, x, y, z, R):
        """A round loaf, floured, a cross cut in it."""
        c = teinte(r, (.46, .21, .06), (.55, .28, .09), (.36, .15, .04))
        objet(tourne([(R * .70, 0), (R * .95, R * .16), (R, R * .42), (R * .90, R * .72), (R * .66, R * .96), (R * .34, R * 1.08), (.001, R * 1.11)], ["mat"], 30), (x, y, z), c)
        a = r.uniform(0, 1.5)
        for t in (a, a + math.pi / 2):
            objet(boule(.02, "mat"), (x, y - R * .22, z + R * .92), (.80, .62, .36), None, t, scale=(R * 26, R * 4.5, R * 14))

    def pain(r, x, y, z, long, R, turn=0.0, debout=False, c=None):
        """A long loaf, cut before it was baked."""
        c, g = c or teinte(r, (.52, .25, .07), (.60, .32, .10), (.42, .19, .05)), r.uniform(0, 9)
        n = max(2, round(long / (R * 1.9)))
        def fx(s, t):
            e = (1 - abs(2 * s - 1) ** 3.2) ** .5
            k = .90 + .16 * abs(math.sin(math.pi * (s * n + .28 * math.sin(TAU * t)))) ** .5
            return ((s - .5) * long, R * e * k * math.cos(TAU * t), R * .82 * e * k * math.sin(TAU * t) + R * .8)
        o = objet(tole(1, 1, fx, "mat", (40, 20)), (x, y, z), c, None, turn)
        if debout:
            o.rotation_euler = (0, math.pi / 2 + r.uniform(-.10, .10), 0)
            o.location.z = z + long / 2
        return o

    def croissant(r, x, y, z, e=.075):
        def fx(s, t):
            a = math.pi * (.08 + .84 * s)
            q = e * .52 * math.sin(math.pi * (.05 + .9 * s)) ** .7 * (.86 + .20 * abs(math.sin(math.pi * s * 5.5)))
            return ((e + q * math.cos(TAU * t)) * math.cos(a), -(e + q * math.cos(TAU * t)) * math.sin(a) + e * .5, q * math.sin(TAU * t) + e * .42)
        objet(tole(1, 1, fx, "laque", (36, 14)), (x, y, z), teinte(r, (.55, .25, .05), (.62, .31, .08)), None, r.uniform(-.25, .25))

    def tarte(r, x, y, z, R):
        objet(tourne([(R * .85, 0), (R, .035), (R * .94, .035), (R * .92, .026), (.001, .028)], ["mat", "laque"], 32, [0, 0, 0, 1]), (x, y, z), (.58, .32, .11))
        c = r.choice([(.60, .03, .03), (.75, .52, .06), (.16, .03, .10), (.40, .16, .03)])
        for q, n in ((.72, 14), (.40, 8), (.05, 1)):
            for i in range(n):
                objet(boule(.018, "laque"), (x + R * q * math.cos(TAU * i / n), y + R * q * math.sin(TAU * i / n), z + .036), c, scale=R * 7)

    def chope(x, y, z, plein=True, c=(.62, .27, .03)):
        objet(tourne([(.034, 0), (.040, .02), (.046, .125)], ["laque"], 24), (x, y, z), c if plein else (.50, .52, .52))
        if plein:
            objet(tourne([(.047, 0), (.050, .012), (.046, .030), (.001, .034)], ["mat"], 24), (x, y, z + .122), (.80, .74, .60))
        barre((x + .045, y, z + .03), (x + .078, y, z + .04), .007, (.6, .6, .58), "verre"), barre((x + .078, y, z + .04), (x + .078, y, z + .10), .007, (.6, .6, .58), "verre"), barre((x + .078, y, z + .10), (x + .045, y, z + .11), .007, (.6, .6, .58), "verre")

    def ardoise(x, w, y, z, h, k):
        """One of the small signs (`petit`), as a picture; from 16 on, those of the second sheet, from 32 on of the third."""
        me = boite(w, .02, h, f"petits{k // 16}", .004)
        k %= 16
        for l in me.uv_layers[0].data:
            l.uv = (l.uv[0] * 2 + (k % 4) / 4, l.uv[1] * 2 + (3 - k // 4) / 4)
        objet(me, (x + w / 2, y, z), BLANC)

    def suspension(x, y, z, c, lampe=(1, .62, .30), h=3.2):
        barre((x, y, z + .2), (x, y, h), .004, NOIR)
        objet(tourne([(.17, 0), (.16, .03), (.07, .14), (.03, .20)], ["laque"], 32), (x, y, z), c)
        objet(boule(.05, "neon"), (x, y, z + .02), lampe)

    # ---- Pictures in pixels, for what has a screen: no words but figures and lines of a console.
    LETTRES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:.>-=/%_ ", (
        "010101111101101 110101110101110 011100100100011 110101101101110 111100110100111 111100110100100 011100101101011 101101111101101 111010010010111 001001001101010 101101110101101 100100100100111 101111111101101 110101101101101 "
        "010101101101010 110101110100100 010101101011001 110101110101101 011100010001110 111010010010010 101101101101111 101101101101010 101101111111101 101101010101101 101101010010010 111001010100111 "
        "111101101101111 010110010010111 110001010100111 110001010001110 101101111001001 111100110001110 011100111101111 111001010010010 111101111101111 111101111001110 "
        "000010000010000 000000000000010 100010001010100 000000111000000 000111000111000 001001010100100 101001010100101 000000000000111 000000000000000").split()))

    # The wrappers that a bottle may bear.
    ALCOOLS = [MOTS.index(m) for m in "BIÈRE CIDRE GIN ALE STOUT TONIC RHUM PORTER".split()]
    BOISSONS = ALCOOLS[:2] + [MOTS.index(m) for m in "SODA CAFÉ THÉ COLA LAIT CITRON TONIC MENTHE".split()]

    class Pixels:
        """A small sheet to draw on, its first row at the top."""
        def __init__(s, w, h, fond=(0, 0, 0)):
            import numpy
            s.w, s.h, s.a = w, h, numpy.ones((h, w, 4), "f")
            s.a[..., :3] = fond

        def r(s, x, y, w, h, c):
            x, y, w, h = int(x), int(y), int(w), int(h)
            s.a[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0), :3] = c

        def d(s, x, y, R, c):
            for j in range(-int(R), int(R) + 1):
                q = int((R * R - j * j) ** .5)
                s.r(x - q, y + j, 2 * q + 1, 1, c)

        def l(s, x0, y0, x1, y1, c, e=1):
            n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
            for k in range(n + 1):
                s.r(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, e, e, c)

        def t(s, x, y, mot, c, e=1):
            for k, q in enumerate(mot):
                for i, b in enumerate(LETTRES[q]):
                    if b == "1":
                        s.r(x + (k * 4 + i % 3) * e, y + i // 3 * e, e, e, c)

        def motif(s, x, y, lignes, cs, e=1):
            """A figure in rows of signs, each its colour."""
            for j, q in enumerate(lignes.split("/")):
                for i, b in enumerate(q):
                    if b in cs:
                        s.r(x + i * e, y + j * e, e, e, cs[b])

    def pixels_(nom, w, h, dessin, force=1.15):
        m = bpy.data.materials.get("px" + nom)
        if not m:
            p = Pixels(w, h)
            dessin(p)
            im = bpy.data.images.new("px" + nom, w, h)
            im.pixels.foreach_set(p.a[::-1].ravel())
            im.update()
            m = matiere("px" + nom, .25, brille=force)
            t = m.node_tree
            n = t.nodes.new("ShaderNodeTexImage")
            n.image, n.interpolation = im, "Closest"
            t.links.new(t.nodes.new("ShaderNodeUVMap").outputs[0], n.inputs[0])
            b = t.nodes["Principled BSDF"]
            for l in b.inputs["Base Color"].links:
                t.links.remove(l)
            b.inputs["Base Color"].default_value = (.01, .01, .012, 1)
            t.links.new(n.outputs[0], b.inputs["Emission Color"])
            b.inputs["Specular IOR Level"].default_value = .12
        return m

    def ecran_(x0, x1, y, z0, z1, nom, dessin, w=128, h=96, force=1.15):
        me = boite(x1 - x0, .008, z1 - z0, "laque", 0)
        for l in me.uv_layers[0].data:
            l.uv = ((l.uv[0] * 8 - .02) / .96, (l.uv[1] * 8 - .02) / .96)
        return etals_table.habille(objet(me, ((x0 + x1) / 2, y, z0)), pixels_(nom, w, h, dessin, force))

    VAISSEAU = "..a......../.aaab....../baaaaacc.../bbaaaaaaacc/baaaaacc.../.aaab....../..a........"
    ENNEMI = "..d...d../...ddd.../.ddeddd../dddddddf./.ddeddd../...ddd.../..d...d.."

    def jeu_espace(p):
        r = random.Random(4)
        for j in range(p.h):
            p.r(0, j, p.w, 1, (.03 + .10 * j / p.h, .02, .10 + .16 * j / p.h))
        for _ in range(90):
            p.r(r.randrange(p.w), r.randrange(p.h), 1, 1, r.choice([(1, 1, 1), (.5, .6, 1), (.8, .5, .7)]))
        p.d(98, 28, 17, (.72, .34, .30)), p.d(94, 24, 13, (.90, .52, .38)), p.l(74, 36, 124, 20, (.95, .85, .60), 2)
        for i in range(p.w):
            h = int(9 + 5 * math.sin(i * .13) + 3 * math.sin(i * .37))
            p.r(i, p.h - h, 1, h, (.16, .08, .28)), p.r(i, p.h - h, 1, 1, (.60, .30, .75))
        cs = {"a": (.85, .90, .95), "b": (.95, .35, .15), "c": (.20, .75, .95), "d": (.35, .90, .40), "e": (1, .9, .2), "f": (.95, .2, .2)}
        p.motif(8, 42, VAISSEAU, cs, 2)
        for x, y in ((74, 14), (92, 50), (104, 66), (66, 66), (108, 36)):
            p.motif(x, y, ENNEMI, cs, 2 if x == 92 else 1)
        for x in (34, 48, 62, 76):
            p.r(x, 48, 8, 2, (1, .95, .35))
        for R, c in ((8, (1, .35, .08)), (5, (1, .75, .15)), (2, (1, 1, .8))):
            p.d(56, 28, R, c)
        p.t(3, 3, "048250", (1, 1, 1)), p.r(100, 4, 24, 4, (.3, .05, .05)), p.r(100, 4, 17, 4, (.95, .2, .15))

    def jeu_briques(p):
        cs = [(.95, .25, .22), (.98, .60, .15), (.98, .90, .25), (.30, .85, .35), (.25, .65, .95), (.70, .35, .90)]
        for j in range(p.h):
            p.r(0, j, p.w, 1, (.03, .04 + .10 * j / p.h, .13 + .12 * j / p.h))
        for j in range(6):
            for i in range(10):
                if (i * 7 + j * 3) % 11 != 0 and not (j > 3 and 3 < i < 7):
                    x, y, c = 5 + i * 12, 14 + j * 7, cs[j]
                    p.r(x, y, 11, 6, c), p.r(x, y, 11, 1, tuple(min(k + .3, 1) for k in c)), p.r(x, y + 5, 11, 1, tuple(k * .55 for k in c))
        for k in range(6):
            p.d(66 + k * 3, 58 + k * 4, 1, (.25 + .1 * k,) * 3)
        p.d(84, 80, 2, (1, 1, 1)), p.r(68, 87, 26, 4, (.90, .92, .95)), p.r(68, 87, 5, 4, (.95, .3, .2)), p.r(89, 87, 5, 4, (.95, .3, .2))
        p.t(4, 4, "012900", (1, 1, 1))
        for k in range(3):
            p.d(108 + k * 7, 6, 2, (.95, .3, .35))

    def jeu_route(p):
        for j in range(44):
            p.r(0, j, p.w, 1, (.20 + .75 * j / 44, .08 + .38 * j / 44, .38 - .12 * j / 44))
        p.d(64, 34, 15, (1, .85, .35))
        for j in range(24, 44, 4):
            p.r(48, j, 33, 1, (.95, .45, .25))
        for i in range(0, p.w, 7):
            h = 6 + (i * 13) % 17
            if not 44 < i < 80:
                p.r(i, 44 - h, 6, h, (.14, .06, .22))
                for q in range(2, h, 4):
                    p.r(i + 1 + q % 3, 44 - h + q, 1, 1, (1, .8, .3))
        for j in range(44, p.h):
            k = (j - 43) / 53
            bande = int(9 / k) % 2
            w = 5 + 62 * k
            p.r(0, j, p.w, 1, (.10, .30, .20) if bande else (.13, .38, .24)), p.r(64 - w, j, 2 * w, 1, (.90, .90, .88) if bande else (.85, .15, .15)), p.r(64 - w * .88, j, 2 * w * .88, 1, (.20, .20, .24))
            if bande:
                p.r(64 - 2 * k, j, 1 + 4 * k, 1, (.95, .95, .85))
        p.r(46, 74, 36, 10, (.85, .12, .16)), p.r(52, 66, 24, 9, (.70, .08, .14)), p.r(55, 68, 18, 6, (.15, .25, .40)), p.r(47, 84, 8, 6, (.05, .05, .06)), p.r(73, 84, 8, 6, (.05, .05, .06)), p.r(48, 76, 6, 3, (1, .8, .3)), p.r(74, 76, 6, 3, (1, .8, .3))
        p.r(84, 52, 11, 6, (.20, .55, .85)), p.t(4, 4, "214 KM/H", (1, 1, 1)), p.t(100, 4, "2/8", (1, .9, .3))

    def jeu_grotte(p):
        r = random.Random(9)
        p.r(0, 0, p.w, p.h, (.07, .06, .12))
        for j in range(12):
            for i in range(16):
                plein = j in (0, 11) or i in (0, 15) or (j == 4 and i not in (3, 11)) or (j == 8 and i not in (6, 13)) or (i == 8 and j in (1, 2, 9))
                x, y = i * 8, j * 8
                if plein:
                    p.r(x, y, 8, 8, (.36, .34, .46)), p.r(x, y, 8, 1, (.56, .54, .68)), p.r(x + 3, y + 4, 5, 1, (.22, .20, .30)), p.r(x, y + 7, 8, 1, (.18, .16, .26))
                elif r.random() < .3:
                    p.r(x + r.randrange(6), y + r.randrange(6), 2, 1, (.13, .11, .20))
        for x, y in ((20, 10), (100, 10), (44, 42), (92, 74)):
            p.d(x + 1, y + 2, 5, (.30, .16, .10)), p.r(x, y + 2, 3, 4, (.55, .32, .15)), p.r(x, y - 1, 3, 4, (1, .65, .15)), p.r(x + 1, y - 2, 1, 2, (1, .95, .5))
        heros = "..hh../.hhhh./.pppp./.pppp./bbbbbb/pbbbbp/..bb../.jj.jj"
        p.motif(54, 50, heros, {"h": (.80, .25, .15), "p": (.95, .72, .52), "b": (.20, .45, .80), "j": (.40, .26, .14)}, 2)
        for x, y in ((24, 52), (104, 46)):
            p.motif(x, y, ".gggg./gwggwg/gggggg/gggggg/g.gg.g", {"g": (.40, .80, .45), "w": (1, 1, 1)}, 2)
        for x, y in ((14, 78), (32, 78), (112, 18), (76, 82)):
            p.d(x, y, 2, (1, .82, .20)), p.r(x - 1, y - 1, 1, 1, (1, 1, .8))
        p.r(108, 72, 9, 7, (.62, .36, .14)), p.r(108, 75, 9, 1, (.95, .80, .30))
        for k in range(3):
            p.motif(10 + k * 9, 1, "rr.rr/rrrrr/.rrr./..r..", {"r": (.95, .22, .28)})

    def jeu_foret(p):
        for j in range(p.h):
            p.r(0, j, p.w, 1, (.35 + .3 * j / p.h, .72 + .15 * j / p.h, .90))
        for x, y in ((20, 14), (78, 9), (108, 22)):
            p.d(x, y, 5, (1, 1, 1)), p.d(x + 7, y + 1, 4, (1, 1, 1)), p.d(x - 6, y + 2, 3, (1, 1, 1))
        for i in range(p.w):
            h = int(34 + 10 * math.sin(i * .06 + 1) + 5 * math.sin(i * .15))
            p.r(i, p.h - h, 1, h, (.42, .68, .62))
        for x in (6, 34, 70, 112):
            p.r(x + 5, 50, 4, 32, (.36, .22, .12)), p.d(x + 7, 46, 11, (.13, .42, .22)), p.d(x + 4, 43, 7, (.22, .58, .28))
        for x, y, w in ((0, 82, 52), (66, 82, 62), (44, 62, 22), (88, 50, 26)):
            p.r(x, y, w, p.h - y if y > 80 else 7, (.50, .32, .18)), p.r(x, y, w, 3, (.35, .75, .28))
            for q in range(x + 1, x + w, 4):
                p.r(q, y + 3, 1, 2, (.25, .60, .22))
        p.r(52, 88, 14, 8, (.20, .45, .80)), p.r(52, 88, 14, 1, (.8, .9, 1))
        p.motif(48, 44, ".oo...oo./.ooooooo./.owkowko./.ooooooo./..ccccc../.ccccccc./o.ccccc.o/...o.o.../..oo.oo..", {"o": (.90, .48, .14), "w": (1, 1, 1), "k": (.1, .08, .1), "c": (.98, .85, .60)}, 2)
        for x, y in ((74, 74), (84, 74), (94, 42), (102, 42), (28, 72)):
            p.motif(x, y, ".g../rrr./rrrr/.rr.", {"g": (.2, .6, .2), "r": (.92, .18, .22)}, 1)
        p.t(4, 4, "003170", (.1, .15, .3))

    JEUX = [jeu_espace, jeu_briques, jeu_route, jeu_grotte, jeu_foret]

    def fronton_(k):
        """The lit band over a cabinet: its figure between rays."""
        def f(p):
            a, b, c = (((.10, .05, .35), (.95, .25, .55), (.2, .85, 1)), ((.45, .06, .06), (1, .65, .1), (1, .95, .4)), ((.95, .35, .10), (.35, .08, .35), (1, .9, .3)), ((.12, .10, .22), (.45, .28, .62), (1, .7, .2)), ((.08, .35, .30), (.35, .75, .35), (1, .95, .7)))[k]
            for j in range(p.h):
                for i in range(p.w):
                    if int((math.atan2(j - p.h * .5, i - p.w * .5) + 7) * 5) % 2:
                        p.a[j, i, :3] = b
                    else:
                        p.a[j, i, :3] = a
            p.r(0, 0, p.w, 2, c), p.r(0, p.h - 2, p.w, 2, c), p.d(p.w / 2, p.h / 2, 13, a), p.d(p.w / 2, p.h / 2, 12, c), p.d(p.w / 2, p.h / 2, 11, tuple(q * .6 for q in a))
            x, y = p.w // 2, p.h // 2
            if k == 0:
                p.motif(x - 11, y - 7, VAISSEAU, {"a": (.95, .97, 1), "b": (1, .4, .15), "c": (.2, .8, 1)}, 2)
            elif k == 1:
                for q in range(9):
                    p.r(x - 9 + q % 3 * 6 + (q // 3 % 2) * 2, y - 7 + q // 3 * 5, 5, 4, ((.95, .25, .22), (.98, .85, .25), (.25, .65, .95))[q // 3])
            elif k == 2:
                p.r(x - 9, y, 18, 5, (.9, .15, .15)), p.r(x - 5, y - 4, 10, 4, (.8, .9, 1)), p.d(x - 5, y + 5, 2, (0, 0, 0)), p.d(x + 5, y + 5, 2, (0, 0, 0))
            elif k == 3:
                p.motif(x - 6, y - 8, "..hh../.hhhh./.pppp./.pppp./bbbbbb/pbbbbp/..bb../.jj.jj", {"h": (.9, .3, .15), "p": (.95, .72, .52), "b": (.25, .5, .9), "j": (.5, .3, .2)}, 2)
            else:
                p.motif(x - 9, y - 8, ".oo...oo./.ooooooo./.owkowko./.ooooooo./..ccccc../.ccccccc.", {"o": (.95, .5, .14), "w": (1, 1, 1), "k": (.1, .08, .1), "c": (.98, .85, .60)}, 2)
        return f

    def ec_courbes(p):
        p.r(0, 0, p.w, p.h, (.01, .06, .06))
        for i in range(0, p.w, 12):
            p.r(i, 0, 1, p.h, (.04, .20, .18))
        for j in range(0, p.h, 12):
            p.r(0, j, p.w, 1, (.04, .20, .18))
        for c, f, a, y in (((.25, 1, .55), .16, 18, 30), ((1, .75, .15), .07, 13, 62)):
            q = [y + a * math.sin(i * f) * (.6 + .4 * math.sin(i * .05)) + (6 * math.sin(i * .9) if c[0] > .5 else 0) for i in range(p.w)]
            for i in range(1, p.w):
                p.l(i - 1, q[i - 1], i, q[i], c, 2)
        p.t(3, 3, "CH1 2.0V", (.25, 1, .55)), p.t(3, p.h - 9, "CH2 50MS", (1, .75, .15)), p.r(92, 4, 32, 9, (.05, .25, .25)), p.t(95, 6, "48.1 K", (.9, 1, 1))

    def ec_console(p):
        r = random.Random(3)
        p.r(0, 0, p.w, p.h, (.02, .03, .05))
        for k, (q, c) in enumerate((("> SCAN PORT 7", 0), ("LINK OK  12 MS", 1), ("LOAD CORE 0 1 2 3", 2), ("CHECK 0X4F A2 9C", 2), ("CHECK 0X51 E8 03", 2), ("TEMP 41C  FAN 60%", 2), ("WARN CELL 3 LOW", 3), ("> PATCH --ALL", 0), ("38 OF 38 DONE", 1), ("MAP SECTOR 12.8", 2), ("> RUN", 0))):
            p.t(4, 4 + k * 8, q, ((.95, .95, .95), (.30, .95, .45), (.35, .65, .85), (1, .6, .15))[c])
        p.r(26, 84, 3, 5, (.95, .95, .95))
        for k in range(20):
            h = 2 + r.randrange(16)
            p.r(84 + k * 2, 92 - h, 1, h, (.30, .95, .45) if h < 13 else (1, .6, .15))

    def ec_circuit(p):
        r = random.Random(8)
        p.r(0, 0, p.w, p.h, (.02, .10, .09))
        for k in range(17):
            y, x = 5 + k * 5.4, 0
            a, b = 26 + r.randrange(20), 84 + r.randrange(22)
            z = y + r.choice((-8, -5, 5, 8))
            c = r.choice([(.20, .75, .55), (.85, .65, .20), (.15, .50, .70)])
            p.l(0, y, a, y, c), p.l(a, y, a + 8, z, c), p.l(a + 8, z, b, z, c), p.l(b, z, b + 6, y, c), p.l(b + 6, y, p.w, y, c), p.d(a, y, 1, (1, .9, .5)), p.d(b, z, 1, (1, .9, .5))
        for x, y, w, h in ((44, 30, 36, 36), (10, 12, 16, 12), (100, 60, 18, 14), (96, 10, 12, 20)):
            for q in range(1, w, 4):
                p.r(x + q, y - 2, 2, h + 4, (.80, .80, .75))
            for q in range(1, h, 4):
                p.r(x - 2, y + q, w + 4, 2, (.80, .80, .75))
            p.r(x, y, w, h, (.07, .08, .10)), p.r(x + 2, y + 2, w - 4, 1, (.25, .28, .32))
        p.r(52, 38, 20, 20, (.55, .20, .85)), p.r(55, 41, 14, 14, (.85, .55, 1)), p.r(59, 45, 6, 6, (1, 1, 1))

    def ec_mesures(p):
        p.r(0, 0, p.w, p.h, (.04, .04, .09))
        for k in range(9):
            h = 10 + int(26 * abs(math.sin(k * 1.3 + 1)))
            for q in range(0, h, 4):
                p.r(6 + k * 7, 44 - q, 5, 3, (.20, .85, .95) if q < 20 else (.95, .35, .65))
        for q, c in ((22, (.12, .14, .26)), (20, (.04, .04, .09)), (14, (.12, .14, .26)), (12, (.04, .04, .09))):
            p.d(98, 26, q, c)
        for k in range(150):
            a = k / 150 * TAU
            if k < 108:
                p.r(98 + 21 * math.sin(a), 26 - 21 * math.cos(a), 2, 2, (1, .65, .15))
            if k < 70:
                p.r(98 + 13 * math.sin(a), 26 - 13 * math.cos(a), 2, 2, (.35, .95, .5))
        p.t(91, 24, "72%", (1, 1, 1))
        for k in range(1, 116):
            f = lambda i: 74 - 9 * math.sin(i * .09) - 6 * math.sin(i * .23 + 1)
            p.r(6 + k, f(k), 1, 90 - f(k), (.18, .10, .32)), p.l(5 + k, f(k - 1), 6 + k, f(k), (.75, .45, 1), 2)
        p.t(6, 54, "FLUX", (.75, .45, 1))

    def ec_plan(p):
        """A drone in lines, turning on its sheet."""
        p.r(0, 0, p.w, p.h, (.02, .07, .20))
        for i in range(0, p.w, 8):
            p.r(i, 0, 1, p.h, (.05, .13, .30))
        for j in range(0, p.h, 8):
            p.r(0, j, p.w, 1, (.05, .13, .30))
        c = (.70, .90, 1)
        for x, y in ((30, 26), (98, 26), (30, 68), (98, 68)):
            p.l(64, 47, x, y, c, 2)
            for k in range(50):
                p.r(x + 16 * math.cos(k * TAU / 50), y + 9 * math.sin(k * TAU / 50), 1, 1, c)
            p.d(x, y, 2, (1, .7, .2)), p.l(x - 13, y - 3, x + 13, y + 3, (.4, .65, .9))
        p.r(50, 38, 28, 18, c), p.r(51, 39, 26, 16, (.04, .11, .28)), p.d(64, 47, 5, c), p.d(64, 47, 3, (1, .4, .2)), p.l(14, 86, 114, 86, (1, .7, .2)), p.t(52, 88, "38 CM", (1, .7, .2)), p.t(4, 4, "V-12", c)

    ECRANS = [ec_courbes, ec_console, ec_circuit, ec_mesures, ec_plan]

    def moniteur(x, y, z, w, k, cadre=(.03, .032, .036), pied=True):
        """A screen on its foot."""
        h, q = w * .75, k % 5
        if pied:
            etals_table.rond(x, y + .06, z, [(w * .22, 0), (w * .22, .008), (.02, .016), (.018, .06)], cadre, "metal", 28)
            z += .05
        bloc(x - w / 2, x + w / 2, y, y + .045, z, z + h, cadre, "laque", .010)
        ecran_(x - w / 2 + .014, x + w / 2 - .014, y - .004, z + .020, z + h - .014, ECRANS[q].__name__, ECRANS[q]), objet(boule(.004, "neon"), (x + w / 2 - .02, y - .002, z + .010), (.1, 1, .4))

    # ---- Clothes.
    def boucle(pts, n=6):
        """A closed smooth outline (x, z)."""
        p = [Vector((a, 0, b)) for a, b in pts]
        m = len(p)
        q = [.5 * (2 * p[i] + (p[(i + 1) % m] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[(i + 1) % m] - p[(i + 2) % m]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[(i + 1) % m] + p[(i + 2) % m]) * t ** 3) for i in range(m) for t in (k / n for k in range(n))]
        return [(v.x, v.z) for v in q]

    def tennis(r, x, y, z, e=1.0, sens=1, cs=None, haute=False):
        """A shoe for running, seen from its side: sole, toe, laces, heel."""
        c, d, s = cs or r.choice([((.66, .65, .61), (.45, .03, .03), (.72, .70, .66)), ((.04, .042, .05), (.70, .16, .02), (.72, .70, .66)), ((.05, .16, .34), (.70, .68, .62), (.72, .70, .66)), ((.50, .05, .04), (.70, .68, .62), (.04, .04, .045)), ((.10, .30, .24), (.72, .55, .12), (.72, .70, .66)), ((.62, .42, .06), (.04, .04, .05), (.72, .70, .66)), ((.42, .40, .37), (.06, .42, .50), (.10, .10, .11))])
        T = etals_table
        o_ = lambda pts: (lambda q: q if sens > 0 else q[::-1])([(sens * (a - .145), b) for a, b in pts])
        l_ = lambda pts, R, k, m="mat", n=8: T.tube(T.courbe([(sens * (a - .145), b, h) for a, b, h in pts], 5), R, k, m, n)
        h = .055 if haute else 0
        with T.groupe(x, y, z, e=e, turn=r.uniform(-.10, .10)):
            prisme_ = T.prisme
            prisme_(o_(boucle([(.004, .004), (.09, .002), (.20, .004), (.275, .010), (.294, .024), (.286, .037), (.20, .032), (.09, .034), (.002, .042), (-.002, .022)])), -.004, .104, s, "mat", .006)
            prisme_(o_(boucle([(.010, .034), (.10, .030), (.20, .030), (.278, .034), (.286, .050), (.266, .070), (.222, .084), (.178, .106), (.146, .134 + h), (.122, .138 + h), (.085, .112 + h), (.045, .114 + h), (.012, .126 + h), (.002, .112 + h), (.010, .075)])), .006, .094, c, "tissu", .016)
            prisme_(o_(boucle([(.120, .125 + h), (.150, .128 + h), (.166, .150 + h), (.142, .164 + h), (.126, .150 + h)], 4)), .030, .070, d, "tissu", .008)
            prisme_(o_(boucle([(.226, .034), (.284, .036), (.287, .050), (.266, .068), (.236, .072), (.222, .052)], 4)), .000, .012, s if sum(s) > 1 else d, "laque", .005)
            prisme_(o_(boucle([(.006, .040), (.062, .036), (.056, .070), (.030, .092), (.006, .088)], 4)), .000, .012, d, "laque", .005)
            prisme_(o_([(.128, .124 + h), (.120, .098 + h), (.196, .058), (.226, .066), (.222, .080), (.180, .100)]), .000, .012, d, "laque", .004)
            l_([(.010, .010, .122 + h), (.045, .004, .110 + h), (.085, .004, .108 + h), (.120, .010, .134 + h)], .008, tuple(k * .5 for k in d), "tissu")
            for k in range(5 + 2 * haute):
                t = k / (4 + 2 * haute)
                a, b = .210 - .072 * t, .078 + (.050 + h) * t
                l_([(a - .012, -.004, b - .020), (a, -.006, b - .004), (a + .010, .010, b + .008)], .0042, (.74, .73, .69), "mat", 6)
            l_([(.070, -.002, .046), (.100, -.004, .076), (.118, -.004, .050), (.150, -.004, .072), (.172, -.002, .046)], .0050, s if sum(s) > 1 else d, "laque")
            l_([(.004, -.005, .022), (.10, -.007, .016), (.20, -.007, .017), (.288, -.004, .027)], .0028, d, "laque")
            for k in range(14):
                bloc(*sorted((sens * (.012 + k * .019 - .145), sens * (.020 + k * .019 - .145))), -.006, 0, .001, .008, tuple(q * .6 for q in s), "mat", 0)

    def sac_(r, x, y, z, e=1.0, c=None, sorte=0):
        """0: of leather with its flap; 1: for the back; 2: of canvas; 3: round."""
        T, c = etals_table, c or teinte(r, (.30, .12, .05), (.40, .03, .03), (.05, .055, .07), (.10, .20, .17), (.52, .36, .18))
        f, k_ = tuple(k * .62 for k in c), tuple(min(k * 1.5 + .02, 1) for k in c)
        with T.groupe(x, y, z, e=e):
            if sorte == 0:
                T.prisme(boucle([(-.15, .005), (.15, .005), (.158, .06), (.135, .20), (-.135, .20), (-.158, .06)]), 0, .10, c, "laque", .014), T.prisme(boucle([(-.137, .205), (-.140, .13), (-.09, .088), (0, .078), (.09, .088), (.140, .13), (.137, .205)]), -.010, .02, f, "laque", .006)
                T.tube(T.courbe([(-.085, .04, .195), (-.075, .03, .28), (0, .02, .325), (.075, .03, .28), (.085, .04, .195)]), .009, f, "laque"), bloc(-.022, .022, -.018, -.006, .072, .108, (.75, .52, .20), "chrome", .004), objet(boule(.006, "chrome"), (0, -.020, .090), INOX)
                T.tube(T.courbe([(-.130, -.012, .19), (-.130, -.013, .135), (-.085, -.013, .097), (0, -.013, .088), (.085, -.013, .097), (.130, -.013, .135), (.130, -.012, .19)]), .0018, k_, "mat", 5)
            elif sorte == 1:
                T.prisme(boucle([(-.13, .005), (.13, .005), (.145, .10), (.135, .27), (.07, .345), (-.07, .345), (-.135, .27), (-.145, .10)]), 0, .14, c, "tissu", .03), T.prisme(boucle([(-.10, .02), (.10, .02), (.108, .08), (.095, .145), (-.095, .145), (-.108, .08)]), -.035, .02, f, "tissu", .012)
                T.tube(T.courbe([(-.125, -.004, .19), (-.10, -.008, .27), (0, -.010, .305), (.10, -.008, .27), (.125, -.004, .19)]), .0035, INOX, "chrome", 6), T.tube([(-.09, -.038, .125), (.09, -.038, .125)], .003, INOX, "chrome", 6), T.tube(T.courbe([(-.03, .05, .34), (-.02, .05, .385), (.02, .05, .385), (.03, .05, .34)]), .008, f, "tissu")
                for q in (-1, 1):
                    bloc(q * .055 - .010, q * .055 + .010, -.044, -.034, .04, .20, k_, "tissu", .003), bloc(q * .055 - .014, q * .055 + .014, -.048, -.040, .10, .125, INOX, "chrome", .003)
            elif sorte == 2:
                T.habille(objet(tole(1, 1, lambda s, t: ((s - .5) * (.27 + .03 * t), .012 * math.sin(s * 11) * (1 - t) - .012, .30 * t), "tissu", (20, 14)), (0, 0, 0), c), T.damier("cabas" + str(int(c[0] * 99)), (.70, .67, .58), (0, 0, 22), .9)), bloc(-.145, .145, .0, .05, .0, .29, f, "tissu", .012)
                T.tube(T.courbe([(-.075, -.018, .27), (-.065, -.02, .40), (0, -.02, .455), (.065, -.02, .40), (.075, -.018, .27)]), .008, (.40, .22, .10), "laque")
            else:
                T.rond(0, .07, .145, [(.13, 0), (.140, .012), (.140, .05), (.13, .06)], c, "laque", 44, math.pi / 2), T.tube(T.cercle(0, .006, .145, .122, 0, 360, 40), .003, k_, "mat", 6), T.rond(0, .012, .145, [(.045, 0), (.045, .008), (.036, .012)], (.75, .52, .20), "chrome", 32, math.pi / 2), T.tube(T.courbe([(-.12, .04, .20), (-.10, .04, .36), (0, .04, .42), (.10, .04, .36), (.12, .04, .20)]), .005, (.75, .52, .20), "chrome")

    def chapeau_(r, x, y, z, sorte=0, c=None, e=1.0):
        """0: felt; 1: knitted; 2: with a peak; on its little stand."""
        T, c = etals_table, c or teinte(r, (.10, .085, .07), (.32, .16, .07), (.25, .03, .035), (.06, .09, .16), (.38, .36, .31))
        f = tuple(k * .5 for k in c)
        with T.groupe(x, y, z, e=e):
            T.rond(0, 0, 0, [(.055, 0), (.050, .008), (.010, .014), (.010, .05), (.07, .065)], (.75, .52, .20), "chrome", 28)
            if sorte == 0:
                objet(tole(1, 1, lambda s, t: ((.082 + .075 * t) * math.cos(TAU * s), (.095 + .065 * t) * math.sin(TAU * s), .072 + .030 * t * abs(math.cos(TAU * s)) ** 2 - .012 * t * max(-math.sin(TAU * s), 0)), "tissu", (48, 8)), (0, 0, 0), c)
                objet(tole(1, 1, lambda s, t: ((.084 - .014 * t) * math.cos(TAU * s) * (1 if t < .92 else .5), (.097 - .014 * t) * math.sin(TAU * s) * (1 if t < .92 else .5), .070 + .110 * t - .022 * t * abs(math.sin(TAU * s)) ** 3), "tissu", (48, 14)), (0, 0, 0), c)
                T.rond(0, 0, .074, [(.0865, 0), (.0855, .026)], f, "laque", 48, plat=1.14), bloc(.045, .072, -.082, -.070, .076, .104, f, "laque", .004)
            elif sorte == 1:
                objet(tole(1, 1, lambda s, t: ((.092 + .004 * math.cos(s * TAU * 24)) * (1 - max(t - .3, 0) ** 2 * 2) ** .5 * math.cos(TAU * s), (.092 + .004 * math.cos(s * TAU * 24)) * (1 - max(t - .3, 0) ** 2 * 2) ** .5 * math.sin(TAU * s), .065 + .125 * t), "tissu", (144, 14)), (0, 0, 0), c)
                T.tube([(.095 * math.cos(TAU * k / 30), .095 * math.sin(TAU * k / 30), .078) for k in range(31)], .018, tuple(min(k * 1.4, 1) for k in c), "tissu", 12), objet(boule(.028, "tissu"), (0, 0, .200), tuple(min(k * 1.6 + .03, 1) for k in c))
            else:
                T.rond(0, 0, .068, [(.090, 0), (.093, .02), (.088, .055), (.066, .086), (.03, .100), (.001, .102)], c, "tissu", 36), objet(boule(.09, "tissu"), (0, -.085, .078), f, scale=(.86, .85, .10)), objet(boule(.010, "tissu"), (0, 0, .171), f), T.rond(0, -.086, .108, [(.024, 0), (.024, .006), (.001, .008)], (.70, .68, .60), "laque", 24, math.pi / 2)

    def veste_(r, x, y, z, sorte, c, e=1.0):
        """On its hanger, facing the street. `sorte`: blazer, cuir, jean, capuche, pull, manteau. z: the rail."""
        T, g = etals_table, r.uniform(0, 9)
        f, k_ = tuple(k * .55 for k in c), tuple(min(k * 1.45 + .012, 1) for k in c)
        L = {"manteau": 1.02, "cuir": .60, "jean": .62}.get(sorte, .74)
        with T.groupe(x, y, z, e=e, turn=r.uniform(-.09, .09)):
            T.tube(T.courbe([(.018, 0, .012), (.004, 0, .026), (-.012, 0, .012), (0, 0, -.018), (0, 0, -.075)]), .0035, INOX, "chrome", 8), T.tube(T.courbe([(-.185, 0, -.155), (-.09, 0, -.105), (0, 0, -.082), (.09, 0, -.105), (.185, 0, -.155)]), .010, (.36, .19, .08), "bois")
            haut_ = lambda s: -.100 - .072 * abs(s) ** 1.4 - (.030 * (1 - abs(s) / .30) if abs(s) < .30 else 0)
            def devant(s, t):
                u = 2 * s - 1
                w = .200 + .008 * math.cos(t * 7) + (.045 if sorte == "manteau" else .006) * (1 - t) - .034 * max(t - .80, 0) / .20
                bas_ = -.10 - L + .008 * math.sin(s * 15 + g)
                return (u * w, -.055 * max(1 - u * u, 0) ** .5 - .010 * math.sin(s * 17 + g + t * 2) * (1 - t) ** .7, bas_ + (haut_(u) - bas_) * t)
            objet(tole(1, 1, devant, "tissu" if sorte != "cuir" else "laque", (56, 30)), (0, 0, 0), c)
            for q in (-1, 1):
                m = T.courbe([(q * .118, -.004, -.150), (q * .172, -.006, -.192), (q * .216, -.014, -.33), (q * .232, -.02, -.50), (q * .224, -.035, -.69)], 10)
                T.tube(m, lambda t: (.030 + .20 * t if t < .12 else .0545 - .013 * t) + .0025 * math.sin(t * 22 + g), c, "tissu" if sorte != "cuir" else "laque", 18), T.tube(m[-3:], .0445, k_ if sorte in ("capuche", "pull", "jean") else f, "tissu", 18)
                if sorte in ("blazer", "manteau"):
                    T.prisme((lambda p: p if q > 0 else [(-a, b) for a, b in p][::-1])([(.004, -.44), (.070, -.285), (.098, -.262), (.070, -.245), (.082, -.215), (.052, -.110), (.034, -.120)]), -.066, -.052, k_, "tissu", .003), bloc(*sorted((q * .070, q * .155)), -.062, -.045, -.62, -.598, k_, "tissu", .003)
                if sorte == "cuir":
                    T.prisme((lambda p: p if q > 0 else [(-a, b) for a, b in p][::-1])([(.012, -.36), (.110, -.235), (.075, -.200), (.060, -.112), (.036, -.120)]), -.070, -.052, k_, "laque", .004), objet(boule(.006, "chrome"), (q * .095, -.072, -.238), INOX), T.tube([(q * .075, -.064, -.52), (q * .145, -.054, -.46)], .0045, INOX, "chrome", 6)
                if sorte == "jean":
                    T.prisme((lambda p: p if q > 0 else [(-a, b) for a, b in p][::-1])([(.008, -.155), (.070, -.200), (.100, -.150), (.056, -.105), (.030, -.120)]), -.064, -.050, k_, "tissu", .004)
                    bloc(*sorted((q * .055, q * .135)), -.064, -.046, -.38, -.285, k_, "tissu", .004), bloc(*sorted((q * .050, q * .140)), -.070, -.050, -.300, -.272, c, "tissu", .004), objet(boule(.006, "chrome"), (q * .095, -.072, -.288), (.75, .52, .20))
                    T.tube([(q * .040, -.056, -.40), (q * .070, -.054, -.69)], .0020, (.70, .45, .15), "mat", 5)
                if sorte == "capuche":
                    T.tube(T.courbe([(q * .030, -.070, -.150), (q * .036, -.078, -.24), (q * .030, -.080, -.33)]), .0045, (.70, .68, .62), "mat", 6)
            T.prisme([(0, -.42 if sorte in ("blazer", "manteau", "cuir") else -.20), (.040, -.112), (-.040, -.112)], -.058, -.046, (.70, .69, .65) if sorte in ("blazer", "manteau") else (.03, .03, .035), "tissu", .001)
            if sorte in ("blazer", "manteau"):
                T.tube([(.004, -.060, -.44), (.012, -.058, -.10 - L)], .0024, f, "mat", 5), T.prisme([(0, -.40), (.016, -.34), (.006, -.150), (-.006, -.150), (-.016, -.34)], -.068, -.058, teinte(r, (.35, .03, .03), (.05, .10, .25), (.10, .20, .12)), "laque", .001)
                for q in range(2 if sorte == "blazer" else 4):
                    objet(boule(.009, "laque"), (.016, -.066, -.49 - q * .10), NOIR, scale=(1, .5, 1))
            elif sorte in ("cuir", "jean"):
                T.tube([(.020 if sorte == "cuir" else 0, -.064, -.36 if sorte == "cuir" else -.16), (0, -.062, -.10 - L)], .0055, INOX if sorte == "cuir" else k_, "chrome" if sorte == "cuir" else "tissu", 8)
                if sorte == "jean":
                    for q in range(5):
                        objet(boule(.007, "chrome"), (.0, -.070, -.21 - q * .10), (.75, .52, .20), scale=(1, .5, 1))
                T.tube([devant(k / 20, .02)[:2] + (devant(k / 20, .02)[2] + .012,) for k in range(21)], .014, k_, "tissu" if sorte == "jean" else "laque", 10)
            elif sorte == "capuche":
                T.tube(T.courbe([(-.075, .0, -.095), (-.085, -.030, -.150), (0, -.075, -.200), (.085, -.030, -.150), (.075, .0, -.095)]), .024, k_, "tissu", 14), T.tube(T.courbe([(-.075, .02, -.125), (-.066, .02, -.065), (0, .02, -.040), (.066, .02, -.065), (.075, .02, -.125)]), .022, c, "tissu", 14)
                T.prisme(boucle([(-.110, -.70), (.110, -.70), (.115, -.62), (.070, -.53), (-.070, -.53), (-.115, -.62)]), -.070, -.045, k_, "tissu", .008)
            else:
                T.tube(T.courbe([(-.055, .0, -.105), (-.045, -.045, -.135), (0, -.064, -.150), (.045, -.045, -.135), (.055, .0, -.105)]), .012, k_, "tissu", 12)
                for q in range(6):
                    h = .16 + q * .115
                    T.tube([(p[0], p[1] - .0015, p[2]) for p in (devant(k / 24, h) for k in range(25))], .012, (.72, .70, .64), "tissu", 8)

    def portant(x0, x1, y, z):
        """A rail on its castors."""
        T = etals_table
        T.tube([(x0, y, z), (x1, y, z)], .014, INOX, "chrome")
        for x in (x0 + .01, x1 - .01):
            T.tube(T.courbe([(x, y, z), (x, y, .14)]), .014, INOX, "chrome"), T.tube([(x, y - .20, .09), (x, y + .20, .09)], .014, INOX, "chrome")
            T.tube([(x, y, .09), (x, y, .20)], .014, INOX, "chrome"), T.rond(x, y - .185, .035, [(.034, 0), (.034, .02)], NOIR, "mat", 24, math.pi / 2)
        T.tube([(x0, y, .16), (x1, y, .16)], .009, INOX, "chrome")

    def piles_(r, x0, x1, y, z, n, w=.24):
        """Clothes folded, one on the other."""
        x = x0
        while x + w <= x1 + .001:
            c = teinte(r, *TISSUS, *VIVES[:5])
            for k in range(n - r.randrange(3)):
                q = c if r.random() < .7 else teinte(r, *TISSUS)
                bloc(x + .006 + r.uniform(0, .006), x + w - .006 - r.uniform(0, .006), y + r.uniform(0, .008), y + .26, z + k * .033, z + k * .033 + .031, q, "tissu", .014), etals_table.tube([(x + .014, y - .002, z + k * .033 + .015), (x + w - .014, y - .002, z + k * .033 + .015)], .0022, tuple(v * .45 for v in q), "tissu", 5)
            x += w + .012

    # ---- Fruit.
    def fruit(r, x, y, z, sorte, e=1.0):
        T = etals_table
        if sorte == "tomate":
            T.tomate(r, x, y, z, .036 * e)
        elif sorte == "banane":
            # A hand of them, from one stalk.
            c = teinte(r, (.80, .55, .05), (.76, .58, .08))
            for k in range(6):
                q = (k - 2.5) / 2.5
                T.tube(T.courbe([(x + q * .010 * e, y, z + .100 * e), (x + q * .044 * e, y - .010 * e, z + .078 * e), (x + q * .068 * e, y - .026 * e, z + .042 * e), (x + q * .070 * e, y - .034 * e, z + .008 * e), (x + q * .058 * e, y - .034 * e, z - .014 * e)]), lambda t: (.0155 * math.sin(math.pi * (.16 + .74 * t)) ** .6 if .05 < t < .95 else .006) * e, tuple(v * (.90 + .05 * (k % 3)) for v in c), "laque", 8), objet(boule(.005, "mat"), (x + q * .057 * e, y - .034 * e, z - .016 * e), (.10, .06, .02))
            T.tube([(x, y, z + .094 * e), (x + .004, y, z + .120 * e)], .010 * e, (.38, .30, .06), "mat", 8)
        elif sorte == "raisin":
            c = r.choice([(.16, .04, .16), (.38, .48, .12)])
            for k in range(22):
                a, h = r.uniform(0, TAU), r.random()
                objet(boule(.012, "laque"), (x + .040 * e * (1 - h * .7) * math.cos(a), y + .03 * e * (1 - h * .7) * math.sin(a), z + (.075 - .07 * h) * e), teinte(r, c), scale=e)
            T.tube([(x, y, z + .075 * e), (x + .01, y, z + .10 * e)], .003, (.25, .22, .06), "mat", 5)
        else:
            c, s, h = {"orange": ((.80, .28, .02), (1, 1, .95), .038), "pomme": ((.52, .03, .025), (1, 1, .88), .037), "pommev": ((.34, .50, .07), (1, 1, .88), .037), "citron": ((.82, .66, .06), (1.35, .92, .92), .029), "poivron": ((.60, .06, .02), (.88, .88, 1.15), .036), "aubergine": ((.09, .02, .10), (.85, .85, 1.7), .032), "carotte": ((.78, .24, .02), (.55, .55, 2.2), .030)}[sorte]
            ob = objet(boule(.04, "laque"), (x, y, z + h * e * s[2]), teinte(r, c), None, r.uniform(-.5, .5), r.uniform(-.25, .25), tuple(h / .04 * e * q for q in s))
            if sorte in ("pomme", "pommev"):
                T.tube([(x, y, z + h * 1.65 * e), (x + .006, y, z + h * 2.05 * e)], .0025, (.16, .09, .04), "mat", 5)
            elif sorte == "orange":
                objet(boule(.004, "mat"), (x + .008, y - h * .85 * e, z + h * 1.5 * e), (.12, .22, .04))
            elif sorte in ("poivron", "aubergine", "carotte"):
                T.rond(x, y, z + h * 2 * s[2] * e - .008, [(.020 * e, 0), (.008, .010), (.004, .028)], (.08, .26, .05), "mat", 10)

    def cageot(r, x, y, z, w, sorte, tilt=.42, d=.34):
        """A crate that leans, full of one kind; its price."""
        T = etals_table
        bois_ = (.50, .32, .15)
        with T.groupe(x, y, z, tilt=tilt):
            bloc(-w / 2, w / 2, 0, d, 0, .012, bois_, "bois", .003)
            for h in (.012, .052, .092):
                bloc(-w / 2, w / 2, -.010, 0, h, h + .034, teinte(r, bois_), "bois", .003), bloc(-w / 2, w / 2, d, d + .01, h, h + .034, teinte(r, bois_), "bois", .003)
                for q in (-w / 2, w / 2 - .010):
                    bloc(q, q + .010, 0, d, h, h + .034, teinte(r, bois_), "bois", .003)
            for q in (-w / 2, w / 2 - .028):
                bloc(q, q + .028, -.016, -.008, 0, .135, tuple(k * .7 for k in bois_), "bois", .003)
            pas = {"banane": .155, "raisin": .085, "aubergine": .066, "carotte": .042, "citron": .074}.get(sorte, .076)
            m = max(1, int((w - .03) / pas))
            for j in range(int((d - .02) / (.10 if sorte == "banane" else pas * .92))):
                for i in range(m - j % 2 * (m > 2)):
                    fruit(r, (i - (m - 1 - j % 2 * (m > 2)) / 2) * pas + r.uniform(-.004, .004), .045 + j * (.10 if sorte == "banane" else pas * .92), .070 + r.uniform(0, .012), sorte)
        T.prix(r, x + w * .22, y - .03, z + .10, 1.5)

    # ---- What comes from the oven.
    def viennoise(r, x, y, z, e=.075, tilt=1.0, turn=None):
        """A croissant leaning towards us: a crescent rolled in steps, baked darker on its ridges."""
        T, a0 = etals_table, 7
        with T.groupe(x, y, z, tilt=tilt, turn=r.uniform(-.2, .2) if turn is None else turn):
            def fx(s, t):
                a = math.pi * (-.06 + 1.12 * s)
                v = abs(2 * s - 1)
                k = a0 * (1 - v) / 2 * 1.02
                marche = 1 - .22 * (1 - (k % 1)) ** 1.5 if v > .13 else 1
                q = e * (.72 * (1 - v ** 1.35) ** .85 + .075) * marche
                R = e * 1.02
                return ((R + q * .80 * math.cos(TAU * t)) * math.cos(a) * 1.06, (R + q * math.cos(TAU * t)) * math.sin(a) * .74 - e * .42, q * .90 * math.sin(TAU * t) + e * .46)
            T.habille(objet(tole(1, 1, fx, "laque", (112, 18)), (0, 0, 0), teinte(r, (.62, .30, .07), (.56, .25, .05))), T.veine("feuillete", (.24, .075, .012), 22, .48, .70, .30, .5))

    def miche_(r, x, y, z, R, tilt=.75, sorte=None):
        """A loaf leaning on its shelf: crust, flour, the cuts of the baker open and pale."""
        T, sorte = etals_table, r.choice("croix lames epi".split()) if sorte is None else sorte
        c = teinte(r, (.44, .20, .06), (.50, .25, .08), (.34, .14, .04))
        with T.groupe(x, y, z, tilt=tilt, roll=r.uniform(-.3, .3)):
            T.habille(objet(tole(1, 1, lambda s, t: (R * math.sin(math.pi * (.5 * t + .5)) ** .75 * math.cos(TAU * s), R * math.sin(math.pi * (.5 * t + .5)) ** .75 * math.sin(TAU * s), R * .62 * (1 - math.cos(math.pi * (.5 * t + .5)) - 1) + 0), "mat", (44, 18)), (0, 0, 0), c), T.veine("croute_p", (.76, .62, .42), 13, .50, .70, .75, .5))
            H = lambda u, v: R * .62 * max(1 - (math.hypot(u, v) / R) ** 2.6, 0) ** .5
            if sorte == "croix":
                L = [[(-.62, 0), (.62, 0)], [(0, -.62), (0, .62)]]
            elif sorte == "lames":
                L = [[(-.55 + k * .30, -.52 + abs(k - 1.5) * .12), (-.35 + k * .30, .52 - abs(k - 1.5) * .12)] for k in range(4)]
            else:
                L = [[(0, -.68), (0, .68)]] + [[(q * .06, -.40 + k * .30), (q * .42, -.16 + k * .30)] for k in range(3) for q in (-1, 1)]
            for (a, b), (c_, d) in L:
                p = [(R * (a + (c_ - a) * k / 10), R * (b + (d - b) * k / 10)) for k in range(11)]
                T.tube([(u, v, H(u, v) - .002) for u, v in p], lambda t: R * .085 * math.sin(math.pi * (.06 + .88 * t)) + .001, (.80, .62, .36), "mat", 8)
                T.tube([(u + R * .05, v + R * .03, H(u, v) + .001) for u, v in p], lambda t: R * .035 * math.sin(math.pi * (.06 + .88 * t)) + .0005, (.24, .085, .02), "mat", 6)

    def brioche_(r, x, y, z, R=.055):
        """With its head, in the folds of its mould."""
        T, c = etals_table, teinte(r, (.52, .23, .05), (.58, .28, .07))
        objet(tole(1, 1, lambda s, t: ((R * (.62 + .40 * t) * (1 + .055 * math.cos(s * TAU * 12))) * math.cos(TAU * s), (R * (.62 + .40 * t) * (1 + .055 * math.cos(s * TAU * 12))) * math.sin(TAU * s), R * .85 * t), "laque", (96, 6)), (x, y, z), c)
        objet(boule(.05, "laque"), (x, y, z + R * .84), tuple(k * .85 for k in c), scale=(R / .05 * 1.02, R / .05 * 1.02, R / .05 * .52)), objet(boule(.05, "laque"), (x + r.uniform(-.06, .06) * R, y - R * .05, z + R * 1.50), tuple(k * .72 for k in c), scale=R / .05 * .50)

    def douceur(r, x, y, z, sorte, e=1.0):
        """Small cakes of the case."""
        T = etals_table
        with T.groupe(x, y, z, e=e):
            if sorte == "fraise":
                with T.groupe(0, 0, .008, tilt=.62):
                    objet(tole(1, 1, lambda s, t: ((.050 + .010 * t) * (1 + .03 * math.cos(s * TAU * 22)) * math.cos(TAU * s), (.050 + .010 * t) * (1 + .03 * math.cos(s * TAU * 22)) * math.sin(TAU * s), .024 * t), "mat", (110, 4)), (0, 0, 0), (.58, .32, .11)), T.rond(0, 0, .016, [(.055, 0), (.001, .003)], (.80, .66, .34))
                    for k in range(8):
                        a, q = (TAU * k / 7, .037) if k else (0, 0)
                        objet(boule(.015, "laque"), (q * math.cos(a), q * math.sin(a), .028), teinte(r, (.62, .02, .02)), scale=(1, 1, 1.15))
            elif sorte == "eclair":
                with T.groupe(0, .02, .010, tilt=.50, roll=math.pi / 2):
                    pain(r, 0, 0, 0, .15, .026, c=(.56, .29, .09)), objet(boule(.02, "laque"), (0, 0, .038), r.choice([(.10, .035, .015), (.42, .22, .10), (.74, .70, .60)]), scale=(3.4, 1.05, .55))
            elif sorte == "religieuse":
                c = r.choice([(.10, .035, .015), (.44, .23, .11), (.62, .22, .28)])
                objet(boule(.04, "mat"), (0, 0, .030), (.56, .29, .09), scale=(1, 1, .78)), objet(boule(.04, "laque"), (0, 0, .043), c, scale=(.93, .93, .60)), objet(boule(.04, "mat"), (0, 0, .083), (.56, .29, .09), scale=(.60, .60, .55)), objet(boule(.04, "laque"), (0, 0, .091), c, scale=(.56, .56, .45))
                for k in range(12):
                    objet(boule(.006, "mat"), (.026 * math.cos(TAU * k / 12), .026 * math.sin(TAU * k / 12), .068), (.80, .74, .60), scale=(.9, .9, 1.6))
            elif sorte == "millefeuille":
                for k in range(5):
                    bloc(-.05, .05, -.025, .035, .002 + k * .013, .013 + k * .013, (.60, .32, .10) if k % 2 == 0 else (.82, .70, .40), "mat", .003)
                bloc(-.05, .05, -.025, .035, .067, .074, (.80, .78, .72), "laque", .003)
                for k in range(4):
                    T.tube([(-.04 + k * .025, -.026, .0745), (-.032 + k * .025, .034, .0745)], .002, (.10, .035, .015), "laque", 5), T.tube([(-.04 + k * .025, -.0255, .074), (-.042 + k * .025, -.0265, .062)], .003, (.10, .035, .015), "laque", 5)
            elif sorte == "fraisier":
                bloc(-.05, .05, -.03, .04, 0, .014, (.70, .48, .22), "mat", .003), bloc(-.05, .05, -.028, .04, .014, .058, (.82, .74, .56), "laque", .003), bloc(-.05, .05, -.03, .04, .058, .070, (.70, .48, .22), "mat", .003), bloc(-.05, .05, -.03, .04, .070, .076, (.66, .10, .13), "laque", .002)
                for k in range(4):
                    objet(boule(.012, "laque"), (-.036 + k * .024, -.026, .034), (.62, .03, .03), scale=(.85, .5, 1.35))
                objet(boule(.012, "laque"), (0, 0, .086), (.62, .02, .02))
            else:
                for t in range(2):
                    T.rond(0, t * .012, .003 + t * .040, [(.028, 0), (.033, .006), (.029, .010), (.029, .017), (.033, .021), (.030, .034), (.001, .036)], teinte(r, (.60, .14, .20), (.30, .42, .14), (.66, .44, .10), (.26, .10, .05), (.45, .30, .55)), "mat", 24)

    # ---- Limbs of metal, each joint of them.
    def main_(x, y, z, e=1.0, c=(.60, .58, .54), turn=0.0, tilt=0.0, pli=(.16, .42, .50), avant=True):
        """A hand that opens: a shell for the palm, three bones to a finger, balls between."""
        T = etals_table
        sombre = (.05, .055, .065)
        with T.groupe(x, y, z, e=e, turn=turn, tilt=tilt):
            b = 0.0
            if avant:
                T.rond(0, 0, 0, [(.052, 0), (.056, .008), (.056, .030), (.050, .036)], INOX, "chrome", 36, plat=.85), T.rond(0, 0, .034, [(.034, 0), (.034, .19), (.022, .205)], sombre, "metal", 28, plat=.85)
                for a0, a1 in ((-2.75, -.40), (.45, 2.70)):
                    objet(tole(1, 1, lambda s, t: ((.053 - .018 * t ** 1.4 + .004 * math.sin(math.pi * t)) * math.cos(a0 + (a1 - a0) * s), (.045 - .014 * t ** 1.4) * math.sin(a0 + (a1 - a0) * s), .046 + .165 * t + .012 * math.sin(math.pi * s) * (t - .5)), "laque", (28, 12)), (0, 0, 0), c)
                for q in (-1, 1):
                    T.tube([(q * .047, -.010, .044), (q * .034, -.012, .20)], .0055, INOX, "chrome", 10), T.tube([(q * .047, -.010, .044), (q * .041, -.011, .11)], .0085, sombre, "metal", 10)
                T.tube([(-.016, -.0445, .085), (.016, -.0445, .085)], .0028, (.05, .75, .95), "neon", 6), T.tube([(0, -.0425, .10), (0, -.036, .175)], .0022, sombre, "mat", 6)
                b = .228
            objet(boule(.024, "chrome"), (0, 0, b + .008), INOX), T.rond(0, 0, b + .018, [(.026, 0), (.030, .006), (.030, .014), (.024, .020)], sombre, "metal", 28, plat=.7)
            T.prisme(boucle([(-.026, b + .036), (.026, b + .036), (.042, b + .070), (.044, b + .122), (.030, b + .132), (-.030, b + .130), (-.042, b + .118), (-.038, b + .070)]), -.004, .016, sombre, "metal", .004)
            T.prisme(boucle([(-.020, b + .044), (.022, b + .044), (.036, b + .074), (.037, b + .108), (0, b + .116), (-.035, b + .106), (-.031, b + .072)]), -.016, .0, c, "laque", .006), T.rond(0, -.015, b + .080, [(.012, 0), (.011, .003), (.001, .004)], INOX, "chrome", 20, math.pi / 2)
            def doigt(p, ecart, longs_, R, plis_):
                a = 0.0
                for k, (l, w) in enumerate(zip(longs_, plis_)):
                    a += w
                    d = Vector((math.sin(ecart) * math.cos(a), -math.sin(a), math.cos(ecart) * math.cos(a)))
                    q = p + d * l * .96
                    objet(boule(.01, "chrome"), p, INOX, scale=R * 1.12 / .01), T.tube([p + d * l * .16, p + d * l * .30, p + d * l * .80, p + d * l * .92], lambda t: R * (.86 + .24 * math.sin(math.pi * t)), c if k < 2 else sombre, "laque", 14), T.tube([p, q], R * .55, INOX, "chrome", 8)
                    p = q
                objet(boule(.01, "mat"), p, sombre, scale=R * .92 / .01)
            for k in range(4):
                doigt(Vector(((k - 1.5) * .0225, .004, b + .130 - .004 * abs(k - 1.4))), (k - 1.5) * .10, [q * (.92, 1.06, 1.0, .80)[k] for q in (.044, .031, .026)], .0098, [q * (1 + .16 * k) for q in pli])
            doigt(Vector((-.040, -.004, b + .062)), -.85, (.040, .034, .028), .0112, (.35, .25, .15))

    def jambe_(x, y, z, e=1.0, c=(.60, .58, .54), turn=0.0):
        """From the foot to the socket: ankle, pistons, shin, knee."""
        T, sombre = etals_table, (.05, .055, .065)
        with T.groupe(x, y, z, e=e, turn=turn):
            bloc(-.044, .044, -.17, .075, 0, .018, sombre, "mat", .008), objet(boule(.05, "laque"), (0, -.075, .032), c, scale=(.84, 1.75, .62)), objet(boule(.05, "laque"), (0, .040, .038), c, scale=(.72, .72, .72))
            for k in range(4):
                bloc(-.040 + k * .0205, -.022 + k * .0205, -.185, -.13, .010, .030, sombre, "laque", .005)
            T.tube([(-.034, .015, .082), (.034, .015, .082)], .022, INOX, "chrome", 24), T.tube([(-.042, .015, .082), (.042, .015, .082)], .011, sombre, "metal", 18)
            T.tube([(0, .015, .09), (0, .010, .44)], .017, INOX, "chrome", 20)
            objet(tole(1, 1, lambda s, t: ((.036 + .022 * math.sin(math.pi * (t * .85 + .08))) * math.cos(-math.pi + math.pi * s), (.040 + .024 * math.sin(math.pi * (t * .8 + .05))) * math.sin(-math.pi + math.pi * s) + .012, .125 + .285 * t), "laque", (24, 20)), (0, 0, 0), c)
            for q in (-1, 1):
                T.tube([(q * .052, .022, .10), (q * .060, .022, .42)], .0062, INOX, "chrome", 12), T.tube([(q * .055, .022, .22), (q * .060, .022, .42)], .0105, sombre, "metal", 14)
                T.tube([(q * .012, -.050, .20), (q * .016, -.052, .34)], .0025, (.05, .75, .95) if q > 0 else sombre, "neon" if q > 0 else "mat", 6)
            T.tube([(-.058, .010, .468), (.058, .010, .468)], .040, INOX, "chrome", 32), T.tube([(-.066, .010, .468), (.066, .010, .468)], .022, sombre, "metal", 24), objet(boule(.05, "laque"), (0, -.026, .470), c, scale=(.82, .50, 1.0))
            T.rond(0, .010, .505, [(.030, 0), (.034, .02), (.060, .055), (.076, .12), (.086, .24), (.084, .262), (.078, .262), (.070, .20), (.001, .15)], c, "laque", 40, plat=.92), T.rond(0, .010, .752, [(.0845, 0), (.092, .008), (.092, .022), (.084, .030), (.074, .024)], sombre, "tissu", 40, plat=.92)
            T.tube([(.080 * math.cos(TAU * k / 32), .010 + .074 * math.sin(TAU * k / 32), .665) for k in range(33)], .005, INOX, "chrome", 8), bloc(-.020, .020, -.075, -.060, .69, .715, INOX, "chrome", .004)

    def oeil_(x, y, z, R, c, tilt=0.0):
        T = etals_table
        objet(boule(.05, "laque"), (x, y, z), (.74, .73, .70), scale=R / .05)
        T.rond(x, y - R * .84, z, [(R * .56, 0), (R * .52, R * .10), (.001, R * .13)], c, "lampe", 28, math.pi / 2), T.rond(x, y - R * .95, z, [(R * .24, 0), (R * .22, R * .06), (.001, R * .07)], NOIR, "laque", 20, math.pi / 2), objet(boule(.004, "neon"), (x - R * .2, y - R * 1.05, z + R * .22), (1, 1, 1), scale=R / .05)

    def peluche(r, x, y, z, e=1.0, c=None, sorte=None):
        """Seated, its belly paler, its ears of its kind."""
        c, sorte = c or teinte(r, (.42, .22, .09), (.62, .50, .34), (.60, .28, .34), (.22, .36, .50), (.40, .40, .42), (.50, .32, .55)), sorte or r.choice("ours lapin chat".split())
        T, p = etals_table, tuple(min(k * 1.5 + .10, .85) for k in c)
        B = lambda R, q, k, s=(1, 1, 1), m="tissu": objet(boule(.05, m), q, k, scale=tuple(R / .05 * v for v in s))
        with T.groupe(x, y, z, e=e, turn=r.uniform(-.25, .25), roll=0):
            B(.080, (0, 0, .078), c, (1, .88, 1.05)), B(.056, (0, -.036, .076), p, (.95, .75, 1.05)), B(.072, (0, -.008, .200), c, (1.05, .95, .95)), B(.034, (0, -.070, .182), p, (1.1, .75, .80))
            for q in (-1, 1):
                B(.034, (q * .064, -.070, .034), c, (.95, 1.35, .95)), B(.024, (q * .066, -.112, .036), p, (.95, .35, 1)), B(.026, (q * .084, -.030, .108), c, (.85, .95, 1.7)), B(.0085, (q * .028, -.074, .212), NOIR, m="laque")
                if sorte == "ours":
                    B(.027, (q * .056, 0, .262), c, (1, .6, 1)), B(.016, (q * .056, -.014, .262), p, (1, .5, 1))
                elif sorte == "lapin":
                    B(.022, (q * .030, 0, .312), c, (.9, .6, 2.9)), B(.012, (q * .030, -.012, .312), (.70, .38, .38), (.9, .4, 3.6))
                else:
                    T.rond(q * .046, -.004, .245, [(.026, 0), (.016, .024), (.001, .046)], c, "tissu", 16, plat=.6)
            B(.011, (0, -.098, .192), (.10, .03, .03), (1.2, .7, .85), "laque"), T.tube(T.courbe([(-.016, -.094, .172), (-.008, -.098, .168), (0, -.097, .176), (.008, -.098, .168), (.016, -.094, .172)], 4), .0022, NOIR, "mat", 5)
            T.tube([(.056 * math.cos(TAU * k / 20), .050 * math.sin(TAU * k / 20) - .006, .142) for k in range(21)], .007, (.55, .04, .04), "laque", 8)
            for q in (-1, 1):
                B(.016, (q * .018, -.062, .140), (.55, .04, .04), (1.2, .5, .8), "laque")

    def superette(r, plan):
        T = etals_table
        if plan == "fond":
            mur((.70, .71, .70))
            for i in range(2):
                etagere(r, i, i + 1, .12, 2.42, 6, [[carton_, sachet, gobelet], [bouteille, canette, bocal]][i], c=(.66, .67, .67), lumiere=(.90, .97, 1))
            tous, LABS[:] = LABS[:], BOISSONS
            # The cold cupboards: two doors of glass, light down their sides.
            bloc(2.02, 3.98, 1.38, 1.42, 0, 2.55, (.10, .13, .15), "mat", 0), bloc(2.0, 4.0, .98, 1.42, 0, .20, (.08, .09, .10), "laque", .01), bloc(2.0, 4.0, .98, 1.42, 2.28, 2.62, (.03, .16, .30), "laque", .02)
            for k in range(22):
                bloc(2.08 + k * .086, 2.13 + k * .086, .97, .98, .05, .15, NOIR, "mat", .003)
            for x in (2.0, 2.965, 3.93):
                bloc(x, x + .07, .98, 1.40, .20, 2.28, (.62, .64, .65), "metal", .008)
            for i in range(2):
                x0 = 2.08 + i * .965
                for x in (x0 + .002, x0 + .868):
                    bloc(x, x + .014, 1.01, 1.03, .24, 2.25, (.75, .92, 1), "neon", 0)
                for j in range(6):
                    z = .24 + j * .338
                    bloc(x0, x0 + .88, 1.05, 1.38, z - .012, z, (.70, .72, .73), "metal", .002), bloc(x0, x0 + .88, 1.035, 1.045, z - .022, z + .014, (.75, .77, .78), "laque", .002)
                    rangee(r, x0 + .03, x0 + .86, 1.07, z, .31, [[canette], [canette, bouteille], [bouteille]][min((j + i) % 3, 2)], 2, 1)
                T.cadre(x0 - .012, x0 + .895, .205, 2.275, 1.0, (.30, .32, .33), .030, "metal"), T.habille(bloc(x0 + .01, x0 + .87, .985, .99, .23, 2.25, BLANC, "laque", 0), T.cristal())
                q = x0 + (.835 if i == 0 else .045)
                T.tube(T.courbe([(q, .97, .95), (q, .925, .98), (q, .925, 1.55), (q, .97, 1.58)]), .012, INOX, "chrome")
                # (A star of frost.)
                for x in (x0 + (.20 if i == 0 else .68),):
                    for k in range(6):
                        a = TAU * k / 6
                        p = lambda q_, da=0: (x + q_ * math.sin(a + da), .972, 2.45 + q_ * math.cos(a + da))
                        T.tube([p(0), p(.085)], .006, (.45, .85, 1), "neon", 8), T.tube([p(.075, .30), p(.052), p(.075, -.30)], .0045, (.45, .85, 1), "neon", 8)
            LABS[:] = tous
            T.lettres("FRAIS", 3.0, .97, 2.45, .17, (.65, .92, 1), "lampe", "ariblk", 0, .006)
            for x, k in ((.10, 0), (1.10, 8)):
                ardoise(x, .80, 1.36, 2.50, .62, k)
            for i in range(9):
                cartoon = teinte(r, (.50, .34, .19), (.56, .40, .24))
                bloc(2.05 + i * .215, 2.05 + i * .215 + r.uniform(.17, .20), 1.05, 1.38, 2.62, 2.62 + r.uniform(.16, .36), cartoon, "mat", .006), bloc(2.05 + i * .215 + .075, 2.05 + i * .215 + .11, 1.045, 1.05, 2.63, 2.76, (.66, .56, .38), "mat", 0)
        elif plan == "milieu":
            T.vitrine(7, 1.1)
            # Fruit on its steps.
            for j, q in enumerate(("orange pomme aubergine".split(), "banane tomate citron".split(), "pommev raisin poivron".split())):
                for i in range(3):
                    x = .36 + i * .565
                    bloc(x - .28, x + .28, .46 + j * .24, .52 + j * .24, 0, .30 + j * .30, (.12, .24, .13), "bois", .004) if i or j else None
                    cageot(r, x, .42 + j * .24, .30 + j * .30, .53, q[i])
            bloc(.07, 1.78, .40, .46, 0, .28, (.12, .24, .13), "bois", .006), T.lettres("Fruits & Légumes", .92, .395, .13, .15, (.78, .72, .50), "laque", "georgiaz", 0, .004)
            for x in (.075, 1.775):
                T.tube([(x, 1.02, 0), (x, 1.02, 1.22)], .013, INOX, "chrome")
            T.balance(1.93, .60, .98, (.10, .32, .16), .80), bloc(1.83, 2.04, .52, .86, 0, .98, (.12, .24, .13), "bois", .006)
            # The till: a belt, a drawer, a screen, what tempts one at the last moment.
            bloc(2.25, 3.95, .50, 1.0, 0, .86, (.62, .63, .62), "laque", .012), bloc(2.22, 3.98, .46, 1.04, .86, .90, (.20, .22, .24), "laque", .010), bloc(2.30, 3.02, .47, .92, .90, .912, (.03, .03, .034), "mat", .003)
            bloc(2.25, 3.95, .492, .502, .78, .83, (.03, .30, .42), "laque", .003)
            for q in range(3):
                bloc(2.30, 3.90, .34, .50, .14 + q * .21, .155 + q * .21, (.70, .71, .70), "metal", .003), rangee(r, 2.31, 3.89, .36, .155 + q * .21, .19, [carton_, canette, carton_], 1)
            for x in (2.29, 3.90):
                bloc(x, x + .012, .33, .50, .02, .76, (.70, .71, .70), "laque", .003)
            for x, s in ((2.40, bouteille), (2.52, bocal), (2.66, sachet), (2.84, carton_)):
                q = s(r, .28)
                sorte_lab[id(q[0])] = r.choice(LABS)
                poser(q, r, x, .62, .912, .3)
            bloc(3.42, 3.82, .62, .95, .90, 1.00, (.10, .11, .12), "laque", .012), bloc(3.55, 3.69, .605, .62, .935, .955, INOX, "chrome", .003)
            with T.groupe(3.62, .66, 1.00, tilt=-.35):
                bloc(-.17, .17, 0, .03, 0, .24, (.10, .11, .12), "laque", .012)
                def total(p):
                    p.r(0, 0, p.w, p.h, (.04, .12, .16)), p.r(0, 0, p.w, 12, (.10, .45, .55)), p.t(4, 4, "CAISSE 2", (1, 1, 1))
                    for k, (a, b) in enumerate((("LAIT", "1.20"), ("POMMES", "2.85"), ("PAIN", "1.60"), ("CAFE", "4.90"))):
                        p.t(4, 17 + k * 8, a, (.75, .90, .92)), p.t(66, 17 + k * 8, b, (.75, .90, .92))
                    p.r(0, 50, p.w, 22, (.02, .06, .08)), p.t(6, 54, "10.55", (.35, 1, .50), 3)
                ecran_(-.155, .155, -.005, .018, .222, "total", total, 90, 72)
            bloc(3.22, 3.31, .52, .60, .90, .925, NOIR, "laque", .006)
            with T.groupe(3.265, .53, .925, tilt=-.5):
                bloc(-.038, .038, 0, .025, 0, .15, (.10, .11, .13), "laque", .010), bloc(-.028, .028, -.003, 0, .095, .138, (.35, .75, .60), "lampe", 0)
                for k in range(12):
                    bloc(-.028 + k % 3 * .020, -.012 + k % 3 * .020, -.004, 0, .015 + k // 3 * .018, .028 + k // 3 * .018, (.62, .62, .60), "laque", .002)
            T.personne(r, 3.14, 1.14, (.12, .36, .20), (.04, .05, .08), tablier=(.70, .68, .62), peau=(.30, .16, .09), poil=(.016, .010, .008), chignon=True, mains=((-.30, -.30, 1.00), (.26, -.26, 1.03)), manches=.52)
        else:
            T.vitrine()
            for j in range(2):
                for i in range(2):
                    bloc(.06 + i * .61, .66 + i * .61, .14 + .05 * i, .45, .44 + .19 * j, .625 + .19 * j, BLANC, "carton", .006, r.choice(LABS))
            rangee(r, .08, .62, .18, .82, .3, [canette, gobelet, sachet], 1), cageot(r, .98, .16, .84, .56, "orange", .55, .26)
            # On the other side: a tower of cans, a crate, jars in a row.
            for j in range(5):
                for i in range(5 - j):
                    T.rond(3.62 + (i - (4 - j) / 2) * .085, .30, .44 + j * .150, [(.030, 0), (.040, .010), (.040, .138), (.034, .149), (.001, .149)], ((.50, .03, .02), (.02, .20, .36))[j % 2], n=26), T.rond(3.62 + (i - (4 - j) / 2) * .085, .30, .485 + j * .150, [(.0405, 0), (.0405, .045)], (.76, .74, .68), "laque", 26)
            cageot(r, 3.02, .16, .44, .60, "tomate", .55, .26)
            for i in range(5):
                objet(*[(m, (2.80 + i * .11, .42, .70), c) for m, w, h, c, lab in [bocal(r, .24)]][0])
            for x in (1.0, 2.65):
                suspension(x, .30, 2.62, (.03, .16, .30), (.85, .95, 1))

    def burger_(r, plan):
        T = etals_table
        ROUGE, JAUNE = (.50, .025, .02), (.80, .50, .05)
        if plan == "fond":
            mur((.72, .70, .65), "laque")
            T.carreaux(0, 4, .92, 2.22, .10, .10, lambda i, j: ROUGE if (i + j) % 9 == 0 or j == 12 else tuple(k * r.uniform(.94, 1.03) for k in (.74, .73, .69)), 1.40)
            for i in (0, 2):
                etals_gourmand.panneau(f"burger{i}.png", .06 + i * 1.31, 1.32 + i * 1.31, 2.28, 3.0, NOIR, 1.06, .85)
            # (Between them the great burger hangs, in the picture of the window.)
            bloc(1.37, 2.63, 1.06, 1.09, 2.28, 3.0, ROUGE, "laque", .012), T.lettres("MENU GÉANT", 2, 1.05, 2.91, .125, (.80, .52, .05), "laque", "impact", 0, .004), T.lettres("14.90", 2, 1.05, 2.345, .09, (.80, .76, .66), "laque", "impact", 0, .004)
            bloc(0, 4, 1.02, 1.1, 2.20, 2.26, ROUGE), bloc(0, 4, 1.02, 1.1, 3.02, 3.08, ROUGE)
            # The bench of steel, its doors and drawers.
            bloc(0, LARGE, .95, 1.4, .08, .88, INOX, "metal", .004), bloc(0, LARGE, .92, 1.41, .88, .92, INOX, "chrome", .010), bloc(0, LARGE, 1.02, 1.4, 0, .08, NOIR, "mat", 0)
            for i in range(8):
                x = .02 + i * .4975
                if i in (2, 5):
                    for k in range(3):
                        bloc(x + .02, x + .475, .935, .95, .12 + k * .25, .35 + k * .25, INOX, "metal", .010), T.tube([(x + .13, .92, .31 + k * .25), (x + .36, .92, .31 + k * .25)], .009, INOX, "chrome")
                else:
                    bloc(x + .02, x + .475, .935, .95, .12, .84, INOX, "metal", .010), T.tube([(x + .13, .92, .77), (x + .36, .92, .77)], .009, INOX, "chrome")
                    for k in range(6):
                        bloc(x + .12, x + .37, .930, .936, .18 + k * .025, .188 + k * .025, NOIR, "mat", 0)
            # The hood, ducts, tickets on their rail.
            T.prisme([(.06, 1.74), (1.42, 1.74), (1.42, 1.80), (1.30, 2.10), (.18, 2.10), (.06, 1.80)], .97, 1.4, INOX, "metal", .010), bloc(.10, 1.38, .985, 1.0, 1.725, 1.742, (1, .62, .30), "neon", 0), T.tube([(.06, .965, 1.775), (1.42, .965, 1.775)], .010, INOX, "chrome")
            for k in range(6):
                bloc(.12 + k * .215, .315 + k * .215, .958, .968, 1.83, 1.99, (.42, .43, .44), "metal", .004)
                for q in range(5):
                    bloc(.135 + k * .215, .30 + k * .215, .952, .958, 1.845 + q * .028, 1.857 + q * .028, NOIR, "mat", 0)
            for k in range(8):
                x = .15 + k * .155
                bloc(x - .036, x + .036, .94, .942, 1.60 + .02 * (k % 3), 1.735, ((.78, .74, .60), (.76, .56, .56))[k % 2], "mat", 0)
                for j in range(3):
                    bloc(x - .026, x + .020 - .009 * j, .938, .94, 1.700 - j * .025, 1.707 - j * .025, NOIR, "mat", 0)
            # Fryers: baskets of wire over the oil.
            bloc(.08, .72, .97, 1.36, .92, 1.10, INOX, "metal", .012)
            for k in range(3):
                x = .20 + k * .205
                bloc(x - .085, x + .085, .955, .97, .935, .985, NOIR, "laque", .004), objet(boule(.012, "laque"), (x - .05, .950, .96), ROUGE), objet(boule(.006, "neon"), (x + .05, .950, .96), (.1, 1, .3))
                h = 1.13 + .03 * (k % 2)
                for q in range(7):
                    T.tube([(x - .080 + q * .0267, 1.02, h), (x - .070 + q * .0233, 1.02, h + .13)], .0028, INOX, "chrome", 5)
                for q in range(4):
                    T.tube([(x - .080, 1.02, h + q * .042), (x + .080, 1.02, h + q * .042)], .0030, INOX, "chrome", 5)
                T.tube(T.courbe([(x, 1.02, h + .12), (x, .95, h + .17), (x, .90, h + .18)]), .012, NOIR, "laque")
                for _ in range(34):
                    a = (x + r.uniform(-.070, .070), 1.05 + r.uniform(0, .05), h + .02 + r.uniform(0, .06))
                    barre(a, (a[0] + r.uniform(-.03, .03), a[1], a[2] + r.uniform(.05, .10)), .0055, teinte(r, (.80, .50, .10)), "mat", 4)
            # The grill leans a little: patties, some under their cheese.
            bloc(.78, 1.42, .97, 1.36, .92, 1.0, (.12, .125, .13), "metal", .008)
            with T.groupe(1.10, 1.0, 1.0, tilt=.55):
                bloc(-.31, .31, 0, .36, -.015, 0, (.06, .06, .065), "metal", .004)
                for j in range(3):
                    for i in range(5):
                        x, y = -.245 + i * .122, .06 + j * .115
                        T.habille(T.rond(x, y, 0, [(.045, 0), (.049, .006), (.048, .018), (.040, .022), (.001, .023)], teinte(r, (.13, .045, .02), (.20, .06, .035)), "laque", 24), T.veine("grille", (.035, .012, .006), 60, .45, .65, .5, .8))
                        if (i + j * 2) % 3 == 0:
                            objet(tole(1, 1, lambda s, t: ((s - .5) * .086, (t - .5) * .086, .026 - .020 * max(abs(2 * s - 1), abs(2 * t - 1)) ** 5), "laque", (10, 10)), (x, y, 0), (.85, .45, .04), None, .5)
            T.lueur(1.10, .80, 1.45, (1, .55, .25), 3)
            for j in range(2):
                bloc(1.52, 2.66, 1.0, 1.4, 1.20 + j * .29, 1.215 + j * .29, INOX, "metal", .003), bloc(1.54, 2.64, 1.01, 1.03, 1.445 + j * .29, 1.46 + j * .29, (1, .5, .18), "neon", 0)
                for i in range(9):
                    if r.random() < .9:
                        x, c, z = 1.53 + i * .125, r.choice([ROUGE, JAUNE, (.70, .68, .62)]), 1.215 + j * .29
                        bloc(x, x + .112, 1.03, 1.15, z, z + .045, c, "laque", .010), bloc(x + .003, x + .109, 1.032, 1.148, z + .045, z + .085, tuple(k * .85 for k in c), "laque", .014), T.rond(x + .056, 1.030, z + .045, [(.018, 0), (.018, .003)], (.80, .76, .66), "mat", 18, math.pi / 2)
            for x in (1.50, 2.66):
                T.tube([(x, 1.0, .92), (x, 1.0, 1.80)], .010, INOX, "chrome")
            for i in range(4):
                T.rond(1.68 + i * .27, 1.10, .92, [(.09, 0), (.115, .008), (.001, .010)], INOX, "chrome", 36), hamburger(r, 1.68 + i * .27, 1.1, .932, .085)
            for j, (x0, x1) in enumerate(((1.56, 2.60),)):
                bloc(x0, x1, 1.12, 1.40, 1.86, 1.88, INOX, "metal", .003)
                for k in range(6):
                    T.distributeur(x0 + .14 + k * .19, 1.16, 1.88) if k % 3 == 0 else T.rond(x0 + .10 + k * .19, 1.22, 1.88, [(.050, 0), (.055, .10), (.058, .11), (.050, .115)], INOX, "metal", 28)
            # The fountain: a tap to each drink, a drop of its colour over it.
            bloc(2.82, 3.94, 1.05, 1.4, .92, 1.80, (.07, .072, .08), "laque", .025), bloc(2.86, 3.90, 1.035, 1.05, 1.42, 1.74, (.76, .75, .70), "lampe", .008), bloc(2.86, 3.90, .96, 1.05, .92, .96, INOX, "chrome", .006), bloc(2.90, 3.86, 1.040, 1.05, 1.02, 1.36, (.025, .025, .03), "laque", .008)
            for i, c in enumerate(((.55, .03, .02), (.80, .42, .03), (.12, .45, .12), (.70, .62, .10), (.10, .30, .62), (.32, .06, .26))):
                x = 2.965 + i * .166
                T.rond(x, 1.034, 1.60, [(.064, 0), (.062, .008), (.001, .010)], c, "laque", 32, math.pi / 2)
                T.prisme(boucle([(x, 1.655), (x - .030, 1.595), (x - .018, 1.565), (x + .018, 1.565), (x + .030, 1.595)]), 1.018, 1.026, (.82, .82, .80), "laque", .002), bloc(x - .045, x + .045, 1.028, 1.036, 1.455, 1.495, c, "laque", .004)
                T.rond(x, 1.01, 1.30, [(.012, 0), (.016, .02), (.020, .08), (.014, .10)], INOX, "chrome", 20), bloc(x - .020, x + .020, .985, 1.0, 1.27, 1.34, c, "laque", .006)
            for i in range(5):
                x = 2.98 + i * .19
                for j in range(1 if i == 2 else 5):
                    objet(tourne([(.034, 0), (.046, .11), (.049, .112), (.049, .118), (.042, .112)], ["laque"], 24), (x, .99, .96 + j * .026), (ROUGE, (.74, .72, .67))[i % 2])
                if i == 2:
                    T.tube([(x + .01, .98, 1.05), (x + .035, .98, 1.20)], .005, (.76, .74, .68), "laque", 8)
            for x in (1.95, 3.40):
                T.lueur(x, .75, 1.95, (1, .80, .55), 3)
        elif plan == "milieu":
            T.vitrine(7, 1.1)
            comptoir(r, 0, 2.7, ROUGE, "laque", 1.02)
            bloc(0, 2.7, .42, .5, .30, .38, JAUNE), bloc(0, 2.7, .42, .5, .42, .46, (.75, .73, .68))
            for i in range(5):
                T.prisme([(.27 + i * .54 + .13 * q[0], .69 + .13 * q[1]) for q in [(math.cos(math.pi * k / 20), .62 * math.sin(math.pi * k / 20)) for k in range(21)]], .455, .482, (.62, .30, .07), "laque", .008), bloc(.13 + i * .54, .41 + i * .54, .45, .48, .645, .672, (.16, .38, .05), "laque", .008), bloc(.14 + i * .54, .40 + i * .54, .455, .48, .605, .643, (.13, .045, .02), "laque", .010), bloc(.14 + i * .54, .40 + i * .54, .455, .48, .555, .602, (.62, .30, .07), "laque", .014)
            def caisse_(p):
                p.r(0, 0, p.w, p.h, (.95, .93, .88)), p.r(0, 0, p.w, 9, (.70, .06, .05))
                for k in range(12):
                    x, y, c = 3 + k % 4 * 15, 12 + k // 4 * 12, ((.85, .45, .10), (.75, .12, .08), (.90, .70, .15), (.25, .50, .20))[(k * 5 + k // 4) % 4]
                    p.r(x, y, 13, 10, c), p.r(x + 3, y + 2, 7, 3, (.95, .80, .55)), p.r(x + 3, y + 6, 7, 2, (.95, .80, .55))
                p.r(65, 9, 28, 40, (.15, .16, .18)), p.t(67, 13, "12.50", (.4, 1, .5)), p.r(68, 36, 22, 9, (.2, .7, .3)), p.t(4, 2, "214", (1, 1, 1))
            for x in (.42, 1.30, 2.20):
                bloc(x - .05, x + .05, .60, .72, 1.02, 1.05, NOIR, "laque", .010), T.tube([(x, .66, 1.04), (x, .66, 1.10)], .015, NOIR)
                with T.groupe(x, .62, 1.08, tilt=-.22):
                    bloc(-.16, .16, 0, .03, 0, .24, NOIR, "laque", .012), ecran_(-.148, .148, -.004, .014, .226, "caisse", caisse_, 94, 50)
            for x in (.84, 1.76):
                bloc(x - .20, x + .20, .50, .78, 1.02, 1.032, (.30, .12, .05), "laque", .006), hamburger(r, x - .09, .60, 1.035, .072), frites(r, x + .035, .58, 1.032)
                T.rond(x + .135, .62, 1.032, [(.034, 0), (.046, .11), (.049, .112), (.049, .120), (.001, .122)], (.74, .72, .67), n=28), T.tube([(x + .135, .62, 1.15), (x + .155, .62, 1.24)], .005, ROUGE, "laque", 8)
            T.personne(r, .86, 1.12, ROUGE, (.05, .05, .06), tablier=(.10, .10, .11), coiffe="visiere", couvre=ROUGE, peau=(.58, .37, .26), poil=(.30, .12, .03), longs=True, chignon=True, mains=((-.26, -.36, 1.14), (.30, -.28, 1.10)), manches=.40)
            T.personne(r, 1.76, 1.12, ROUGE, (.05, .05, .06), tablier=(.10, .10, .11), coiffe="visiere", couvre=ROUGE, peau=(.20, .10, .055), poil=(.012, .010, .008), barbe=True, mains=((-.25, -.34, 1.12), (.30, -.18, 1.46, .16)), manches=.40)
            with T.groupe(2.10, .90, 1.475):
                T.rond(0, 0, 0, [(.13, 0), (.15, .010), (.001, .012)], (.30, .12, .05), n=36), hamburger(r, 0, 0, .014, .066)
            for x in (2.95, 3.5):
                bloc(x, x + .46, .4, .5, .25, 1.95, (.70, .69, .66), "laque", .03), etals_gourmand.tableau("burger3.png", x + .04, x + .42, .385, 1.36, 1.84, brille=.85), ardoise(x + .04, .38, .385, .92, .40, 1 if x < 3 else 10), bloc(x + .10, x + .36, .39, .4, .62, .78, NOIR, "laque", .010), bloc(x + .15, x + .31, .382, .392, .70, .712, (.2, .9, .4), "neon", 0), bloc(x - .02, x + .48, .36, .56, 0, .25, ROUGE, "laque", .015)
                bloc(x + .16, x + .30, .37, .40, .44, .58, (.05, .05, .055), "laque", .008), bloc(x + .20, x + .26, .345, .375, .36, .50, (.80, .79, .75), "mat", .002)
        else:
            T.vitrine()
            G = etals_gourmand
            bloc(.02, 1.32, .08, .55, .44, .5, INOX, "metal", .006), bloc(.02, 1.32, .07, .085, .45, .49, ROUGE, "laque", .004)
            for q in range(3):
                x = .26 + q * .41
                bloc(x - .19, x + .19, .14, .48, .50, .512, (.30, .12, .05), "laque", .006), hamburger(r, x - .075, .30, .515, .100), frites(r, x + .075, .26, .512)
                T.rond(x + .155, .36, .512, [(.036, 0), (.048, .13), (.052, .132), (.052, .142), (.001, .144)], (ROUGE, (.74, .72, .67), JAUNE)[q], n=30), T.tube([(x + .155, .36, .65), (x + .175, .36, .76)], .006, (.76, .74, .68) if q != 1 else ROUGE, "laque", 8)
            # On the other side: one that is a tower, cones of fries, milk-shakes.
            bloc(2.68, 3.98, .08, .55, .44, .5, INOX, "metal", .006), bloc(2.68, 3.98, .07, .085, .45, .49, ROUGE, "laque", .004)
            T.rond(2.98, .30, .50, [(.10, 0), (.08, .02), (.03, .04), (.03, .09), (.20, .11), (.21, .125), (.001, .12)], INOX, "chrome", 44), hamburger(r, 2.98, .30, .62, .19)
            for q in range(3):
                G.cornet_frites(r, 3.30 + q * .13, .36, .50, 1.35, (ROUGE, (.74, .71, .62), JAUNE)[q])
            for q in range(3):
                T.shake(r, 3.68 + q * .12, .26, .50, 1.15)
            hamburger(r, 2.0, .35, 2.30, .34)
            for x in (1.8, 2.2):
                barre((x, .35, 2.7), (x, .35, 3.2), .005, NOIR)
            T.assombrir(2.25, .72)

    # (`p`: the colours of a shop made up at random; those of the trade itself if there are none.)
    PIECES = dict(mur=(.075, .08, .09), bois=(.10, .105, .115), accent=(.60, .16, .03), metal=INOX, lueur=(.45, .80, 1))

    def carte_pc(r, x, y, z, w, h, c=None):
        """A board of circuits, upright: chips, their legs, capacitors, gold at its foot."""
        c = c or r.choice([(.02, .16, .09), (.02, .07, .20), (.03, .03, .035), (.22, .03, .03)])
        bloc(x, x + w, y, y + .006, z, z + h, c, "laque", .002)
        for k in range(int(w / .012)):
            bloc(x + .006 + k * .011, x + .013 + k * .011, y - .002, y, z + .002, z + .016, (.75, .52, .20), "chrome", 0)
        for _ in range(int(w * h * 420)):
            a, b, u, v = r.uniform(.05, .72) * w, r.uniform(.16, .74) * h, r.uniform(.10, .26) * w, r.uniform(.08, .20) * h
            bloc(x + a, x + min(a + u, w - .008), y - .010, y, z + b, z + b + v, (.03, .032, .036), "laque", .002), bloc(x + a - .004, x + min(a + u, w - .008) + .004, y - .003, y, z + b + v * .25, z + b + v * .75, INOX, "chrome", 0)
        for _ in range(int(w * h * 500)):
            etals_table.rond(x + r.uniform(.08, .92) * w, y, z + r.uniform(.16, .90) * h, [(.006, 0), (.006, .014), (.004, .016)], r.choice([INOX, (.05, .12, .35), (.55, .30, .05)]), "metal", 12, math.pi / 2)
        objet(boule(.004, "neon"), (x + w * .9, y - .003, z + h * .92), r.choice([(.1, 1, .3), (1, .2, .05), (.1, .6, 1)]))
    def ventilo_pc(x, y, z, R, c=(.05, .75, .95)):
        bloc(x - R * 1.12, x + R * 1.12, y, y + .03, z - R * 1.12, z + R * 1.12, (.035, .036, .04), "laque", .006), etals_table.rond(x, y + .001, z, [(R, 0), (R, .003), (.001, .003)], (.008, .008, .010), "mat", 36, math.pi / 2)
        for k in range(9):
            a = TAU * k / 9
            objet(tole(1, 1, lambda s, t: (x + R * (.25 + .70 * t) * math.sin(a + .55 * t + (s - .5) * .50), y - .006 - .008 * s, z + R * (.25 + .70 * t) * math.cos(a + .55 * t + (s - .5) * .50)), "laque", (5, 8)), (0, 0, 0), (.16, .17, .19))
        etals_table.tube(etals_table.cercle(x, y - .006, z, R * 1.0, 0, 360, 36), .004, c, "neon", 6), etals_table.rond(x, y - .004, z, [(R * .27, 0), (R * .24, .008), (.001, .010)], (.10, .105, .12), "laque", 24, math.pi / 2)

    def tour_pc(x, y, z, e=1.0, c=(.05, .75, .95)):
        """A machine whose flank is glass: its board, its fans, its pipes of light."""
        T = etals_table
        with T.groupe(x, y, z, e=e):
            bloc(-.17, .17, .02, .20, 0, .40, (.030, .032, .037), "laque", .010), bloc(-.150, .150, .012, .022, .020, .380, (.010, .011, .014), "mat", 0)
            carte_pc(random.Random(5), -.135, .006, .10, .17, .26, (.03, .035, .05)), bloc(-.120, .060, -.022, .004, .155, .200, (.16, .165, .18), "laque", .006), bloc(-.110, .050, -.024, -.021, .172, .182, c, "neon", 0), ventilo_pc(-.055, -.006, .285, .042, c)
            for q in range(3):
                ventilo_pc(.095, .000, .085 + q * .115, .043, (c, (.95, .10, .45), (1, .45, .05))[q])
            for q in range(2):
                T.tube(T.courbe([(-.02 + q * .02, -.012, .30), (.02 + q * .02, -.018, .355 - q * .012), (.045, -.014, .33), (.048, -.008, .10)]), .0055, c, "neon", 8)
            for q in (-.165, .153):
                bloc(q, q + .012, .000, .02, 0, .40, INOX, "chrome", .002)

    def rayon_pieces(r, x0, p=None):
        """Shelves of parts: boxes, boards, fans, screens, not in the same order twice."""
        p = p or PIECES
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "mat", 0), bloc(x0, x0 + 1, 1.36, 1.38, .1, 2.5, tuple(k * .85 for k in p["bois"]), "laque")
        for x in (x0, x0 + .97):
            bloc(x, x + .03, .98, 1.36, .1, 2.5, p["bois"], "laque")
        sortes = r.sample([0, 1, 2, 3, 4, 0, 1], 7)
        for j in range(8):
            z = .1 + j * .343
            bloc(x0, x0 + 1, .98, 1.36, z - .03, z, p["bois"], "laque")
            if j:
                bloc(x0 + .05, x0 + .95, 1.01, 1.025, z - .045, z - .031, p["lueur"], "neon", 0)
            if j == 7:
                break
            s = sortes[j]
            if s == 0:
                rangee(r, x0 + .04, x0 + .96, 1.0, z, .29, [carton_, tranches], 2)
            elif s == 1:
                for k in range(6):
                    carte_pc(r, x0 + .05 + k * .153, 1.02 + .01 * (k % 2), z, .135, r.uniform(.17, .25))
            elif s == 2:
                for k in range(4):
                    ventilo_pc(x0 + .16 + k * .226, 1.02, z + .108, .088, ((.05, .75, .95), (.95, .10, .45), (.10, .9, .3), (1, .45, .05))[(k + j) % 4])
            elif s == 3:
                for k in range(3):
                    moniteur(x0 + .19 + k * .31, 1.02, z, .27, k + j, pied=False)
            else:
                # Small machines, one beside the other.
                for k in range(4):
                    c = r.choice([NOIR, (.12, .125, .135), p["accent"], (.45, .44, .40)])
                    bloc(x0 + .06 + k * .228, x0 + .262 + k * .228, 1.02, 1.30, z, z + .20, c, "laque", .012), bloc(x0 + .08 + k * .228, x0 + .16 + k * .228, 1.012, 1.02, z + .10, z + .17, (.05, .55, .70) if k % 2 else (1, .45, .10), "lampe", .003)
                    for q in range(5):
                        bloc(x0 + .08 + k * .228 + q * .032, x0 + .10 + k * .228 + q * .032, 1.012, 1.02, z + .025, z + .075, tuple(b * .4 for b in c), "mat", .002)

    def panneau_pieces(r, x0, p=None):
        """A board of small parts on their hooks, over drawers."""
        T, p = etals_table, p or PIECES
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "mat", 0)
        x0 += .03
        T.cadre(x0 - .01, x0 + .95, 1.14, 2.61, 1.40, (.16, .165, .17), .018, "laque"), bloc(x0, x0 + .94, 1.36, 1.40, 1.15, 2.6, tuple(k * 1.3 for k in p["bois"]), "mat")
        sortes = r.sample(range(6), 6)
        for i in range(5):
            for j in range(4):
                x, z = x0 + .095 + i * .188, 1.24 + j * .35
                s = sortes[(i * 3 + j * 5) % 6]
                T.tube([(x, 1.36, z + .235), (x, 1.31, z + .235)], .004, INOX, "chrome", 6)
                if s == 0:
                    for q in range(5):
                        T.tube([(x + .060 * math.cos(TAU * k / 24), 1.32 + q * .006, z + .15 + .066 * math.sin(TAU * k / 24)) for k in range(25)], .0055, ((.45, .04, .03), (.04, .16, .42), (.55, .40, .04))[(i + j) % 3], "laque", 8)
                    bloc(x - .016, x + .016, 1.305, 1.35, z + .065, z + .10, NOIR, "laque", .004)
                elif s in (1, 4):
                    carte_pc(r, x - .062, 1.33, z + .02, .124, .19), bloc(x - .07, x + .07, 1.337, 1.35, z, z + .23, (.62, .60, .54), "mat", .004)
                elif s == 2:
                    bloc(x - .07, x + .07, 1.335, 1.35, z, z + .23, (.04, .16, .30), "mat", .004)
                    for k in range(12):
                        q, h = x - .048 + k % 4 * .032, z + .04 + k // 4 * .055
                        T.rond(q, 1.334, h, [(.011, 0), (.011, .012), (.006, .018), (.001, .019)], ((1, .1, .05), (.1, 1, .3), (.1, .5, 1), (1, .75, .1))[k % 4], "lampe", 14, math.pi / 2)
                elif s == 3:
                    for k in range(4):
                        T.tube([(x - .045 + k * .030, 1.325, z + .23), (x - .045 + k * .030, 1.325, z + .10)], .008, ((.60, .05, .03), (.70, .45, .04), (.05, .30, .40), (.06, .06, .07))[k], "laque", 12), T.tube([(x - .045 + k * .030, 1.325, z + .10), (x - .045 + k * .030, 1.325, z + .02)], .0032, INOX, "chrome", 8)
                else:
                    T.rond(x, 1.34, z + .12, [(.055, 0), (.055, .008), (.045, .010), (.044, .004), (.001, .004)], (.09, .095, .11), "laque", 32, math.pi / 2), T.rond(x, 1.335, z + .12, [(.036, 0), (.030, .010), (.001, .013)], ((.05, .35, .75), (.55, .05, .30), (.70, .45, .05))[j % 3], "lampe", 28, math.pi / 2), T.tube(T.cercle(x, 1.330, z + .12, .049, 0, 360, 32), .003, INOX, "chrome", 6)
                bloc(x - .025, x + .025, 1.30, 1.302, z + .245, z + .268, (.78, .72, .30), "mat", 0)
        for i in range(6):
            for j in range(7):
                c = teinte(r, (.10, .28, .42), (.42, .30, .06), (.30, .31, .32), (.38, .06, .04))
                x, z = x0 + .01 + i * .155, .12 + j * .142
                bloc(x, x + .145, 1.10, 1.38, z, z + .13, c, "laque", .008), bloc(x + .012, x + .133, 1.088, 1.10, z + .012, z + .074, tuple(k * .45 for k in c), "laque", .005), bloc(x + .038, x + .107, 1.09, 1.10, z + .086, z + .114, (.7, .68, .6), "mat", .002)
                for k in range(2):
                    bloc(x + .044, x + .092 - .016 * k, 1.088, 1.09, z + .104 - k * .010, z + .108 - k * .010, NOIR, "mat", 0)
                for k in range(5):
                    objet(boule(.010, "metal"), (x + .030 + k * .021, 1.092, z + .074 + r.uniform(0, .006)), r.choice([INOX, (.70, .40, .15), (.1, .1, .11)]))

    def baie_pieces(r, x0, p=None):
        """A rack of machines that work: their lamps by the hundred, their cords."""
        T, p = etals_table, p or PIECES
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "mat", 0), bloc(x0 + .04, x0 + .96, 1.10, 1.42, .04, 2.56, (.022, .024, .028), "laque", .008)
        for x in (x0 + .05, x0 + .90):
            bloc(x, x + .05, 1.04, 1.12, .05, 2.55, (.16, .165, .18), "metal", .004)
        for j in range(17):
            z, s = .08 + j * .144, r.choice((0, 0, 1, 2, 3))
            bloc(x0 + .105, x0 + .895, 1.065, 1.10, z, z + .134, (.055, .058, .066) if s else (.085, .09, .10), "laque", .004)
            for e in (x0 + .125, x0 + .875):
                T.tube([(e, 1.045, z + .03), (e, 1.045, z + .105)], .005, INOX, "chrome", 8)
            if s == 0:
                for i in range(12):
                    for q in range(2):
                        if r.random() < .82:
                            bloc(x0 + .16 + i * .042, x0 + .186 + i * .042, 1.060, 1.066, z + .030 + q * .045, z + .042 + q * .045, r.choice([(.1, 1, .35), (.1, 1, .35), p["lueur"], (1, .55, .08)]), "neon", 0)
                bloc(x0 + .70, x0 + .84, 1.060, 1.066, z + .03, z + .10, p["lueur"], "lampe", .002)
            elif s == 1:
                for i in range(15):
                    bloc(x0 + .16 + i * .045, x0 + .195 + i * .045, 1.055, 1.066, z + .015, z + .118, (.11, .115, .13), "laque", .003), objet(boule(.004, "neon"), (x0 + .178 + i * .045, 1.052, z + .10), (.1, 1, .35) if r.random() < .8 else (1, .2, .05))
            elif s == 2:
                for i in range(12):
                    bloc(x0 + .165 + i * .056, x0 + .200 + i * .056, 1.058, 1.066, z + .045, z + .085, (.01, .01, .012), "mat", 0)
                for _ in range(6):
                    a, b = x0 + .182 + r.randrange(12) * .056, x0 + .182 + r.randrange(12) * .056
                    T.tube(T.courbe([(a, 1.055, z + .06), (a, 1.02, z + .03), ((a + b) / 2, 1.0, z - r.uniform(.06, .16)), (b, 1.02, z + .03), (b, 1.055, z + .06)], 6), .006, r.choice([(.55, .05, .03), (.62, .42, .04), (.04, .22, .50), (.05, .30, .14), (.60, .22, .03)]), "laque", 6)
            else:
                for i in range(3):
                    ventilo_pc(x0 + .24 + i * .26, 1.035, z + .066, .046, r.choice([(.05, .75, .95), (.95, .10, .45), (1, .45, .05)]))
        bloc(x0 + .04, x0 + .96, 1.06, 1.42, 2.56, 2.60, p["bois"], "laque", .006)

    def etabli_pieces(r, x0, p=None, k=None):
        """A metre of the counter: drawers, or a screen behind glass."""
        T, p, k = etals_table, p or PIECES, r.randrange(3) if k is None else k
        bloc(x0, x0 + 1, .5, 1.0, .10, .95, p["bois"], "laque"), bloc(x0, x0 + 1, .44, 1.04, .95, 1.0, tuple(q * 2 for q in p["bois"]), "metal", .010), bloc(x0, x0 + 1, .56, 1.0, 0, .10, NOIR), T.tube([(x0, .435, .945), (x0 + 1, .435, .945)], .007, p["lueur"], "neon")
        if k == 0:
            bloc(x0 + .03, x0 + .97, .485, .50, .14, .90, (.055, .058, .064), "laque", .010)
            for q in range(2):
                bloc(x0 + .06 + q * .45, x0 + .48 + q * .45, .470, .487, .26, .80, NOIR, "laque", .010), ecran_(x0 + .08 + q * .45, x0 + .46 + q * .45, .466, .28, .78, ECRANS[q * 2].__name__, ECRANS[q * 2])
        else:
            for i in range(2):
                for q in range(4):
                    x = x0 + .03 + i * .48
                    bloc(x, x + .46, .474, .50, .18 + q * .175, .335 + q * .175, (.12, .125, .135) if (i + q + k) % 4 else p["accent"], "laque", .006), T.tube([(x + .12, .465, .30 + q * .175), (x + .34, .465, .30 + q * .175)], .006, INOX, "chrome"), bloc(x + .04, x + .11, .471, .475, .215 + q * .175, .245 + q * .175, (.70, .66, .40), "mat", 0)
        s = r.choice((0, 1))
        moniteur(x0 + (.24 if s else .76), .72, 1.0, .36, r.randrange(5)), carte_pc(r, x0 + .43, .70, 1.0, .15, .19)
        if k == 1:
            tour_pc(x0 + (.78 if s else .22), .68, 1.0, .82, p["lueur"])
        else:
            for q in range(3):
                carte_pc(r, x0 + (.62 if s else .06) + q * .09, .62 + q * .03, 1.0, .13, .16 + .02 * q)

    def etal_pieces(r, x0, p=None, k=None):
        """In the window: screens and boards, or an open machine beside its keyboard."""
        T, p, k = etals_table, p or PIECES, r.randrange(2) if k is None else k
        bloc(x0 + .02, x0 + .98, .10, .55, .44, .50, p["bois"], "laque", .006), T.tube([(x0 + .02, .09, .47), (x0 + .98, .09, .47)], .006, p["lueur"], "neon")
        if k == 0:
            moniteur(x0 + .28, .26, .50, .44, 0), moniteur(x0 + .72, .32, .50, .36, 3)
            for q in range(3):
                carte_pc(r, x0 + .80 + q * .02 - .04 * q, .16 + q * .05, .50, .15, .18 + .03 * q)
        else:
            tour_pc(x0 + .25, .26, .50, 1.35, p["lueur"]), tour_pc(x0 + .82, .34, .50, .88, (.95, .10, .45)), ventilo_pc(x0 + .60, .30, .60, .075)
        with T.groupe(x0 + (.40 if k == 0 else .66), .13, .505, tilt=.55):
            bloc(-.20, .20, 0, .12, -.012, 0, (.05, .052, .06), "laque", .005)
            for j in range(4):
                for i in range(14):
                    bloc(-.190 + i * .0272, -.167 + i * .0272, .008 + j * .028, .031 + j * .028, 0, .009, (p["accent"] if (i, j) in ((0, 3), (13, 1)) else (.16, .165, .18)), "laque", .003)

    def pendu_pieces(r, x0, p=None, k=None):
        """A chip in light, or a fan; cords, small lamps."""
        T, p, k = etals_table, p or PIECES, r.randrange(2) if k is None else k
        x, z, c = x0 + .5, 2.80, p["lueur"] if k == 0 else (.95, .10, .45)
        if k == 0:
            for e in (.13, .055):
                T.tube([(x + a * e, .14, z + b * e) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .008, c, "neon")
            for q in range(5):
                for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    u = (q - 2) * .048
                    T.tube([(x + (a * .13 if a else u), .14, z + (b * .13 if b else u)), (x + (a * .19 if a else u), .14, z + (b * .19 if b else u))], .006, (1, .45, .05), "neon")
        else:
            T.tube(T.cercle(x, .14, z, .18, 0, 360, 44), .008, c, "neon"), T.tube(T.cercle(x, .14, z, .04, 0, 360, 24), .007, (.05, .75, .95), "neon")
            for q in range(5):
                a = TAU * q / 5
                T.tube(T.courbe([(x + .05 * math.cos(a), .14, z + .05 * math.sin(a)), (x + .11 * math.cos(a + .25), .14, z + .11 * math.sin(a + .25)), (x + .155 * math.cos(a + .85), .14, z + .155 * math.sin(a + .85))]), .006, (.05, .75, .95), "neon")
        for u in (-.10, .10):
            T.tube([(x + u, .14, z + .15), (x + u, .14, 3.2)], .0025, NOIR, "mat", 5)
        cables(r, x0, x0 + 1, .1, 2.85, 3.2, 4)

    def composants(r, plan):
        T = etals_table
        if plan == "fond":
            mur((.075, .08, .09)), rayon_pieces(r, 0), panneau_pieces(r, 1), rayon_pieces(r, 2), baie_pieces(r, 3)
            for i, (n, d) in enumerate((("ec_mesures", ec_mesures), ("ec_plan", ec_plan))):
                bloc(1.02 + .98 * i, 1.98 + .98 * i, 1.2, 1.24, 2.62, 3.12, (.03, .032, .036), "laque", .012), ecran_(1.04 + .98 * i, 1.96 + .98 * i, 1.196, 2.64, 3.10, n, d)
            cables(r, .1, 1.1, 1.26, 2.55, 3.18, 6), cables(r, 2.9, 3.9, 1.26, 2.62, 3.18, 7)
        elif plan == "milieu":
            T.vitrine(5, 1.1)
            bloc(.2, 3.8, .5, 1.0, .10, .95, (.10, .105, .115), "laque"), bloc(.16, 3.84, .44, 1.04, .95, 1.0, (.20, .21, .22), "metal", .010), bloc(.25, 3.75, .56, 1.0, 0, .10, NOIR)
            T.tube([(.16, .435, .945), (3.84, .435, .945)], .007, (.05, .75, .95), "neon")
            for i in range(5):
                x = .26 + i * .705
                bloc(x, x + .66, .485, .50, .14, .90, (.055, .058, .064), "laque", .010)
                if i % 2 == 0:
                    bloc(x + .04, x + .62, .470, .487, .26, .80, NOIR, "laque", .010), ecran_(x + .06, x + .60, .466, .28, .78, ECRANS[i // 2].__name__, ECRANS[i // 2])
                else:
                    for k in range(4):
                        bloc(x + .04, x + .62, .474, .487, .18 + k * .175, .335 + k * .175, (.12, .125, .135), "laque", .006), T.tube([(x + .20, .465, .30 + k * .175), (x + .46, .465, .30 + k * .175)], .006, INOX, "chrome"), bloc(x + .07, x + .15, .471, .475, .215 + k * .175, .245 + k * .175, (.70, .66, .40), "mat", 0)
            # Under the magnifier: a small machine opened, an iron on its spring.
            for x, k, w in ((.46, 0, .34), (1.62, 1, .38)):
                moniteur(x, .72, 1.0, w, k)
            with T.groupe(1.04, .62, 1.002, tilt=.45):
                bloc(-.20, .20, 0, .24, -.006, 0, (.04, .20, .16), "mat", .004)
            carte_pc(r, .95, .66, 1.05, .19, .15, (.02, .16, .09)), T.rond(.80, .60, 1.0, [(.04, 0), (.035, .012), (.02, .02)], NOIR, n=24), T.tube([(.80 + .020 * math.cos(k * .9), .60 + .020 * math.sin(k * .9), 1.015 + k * .0022) for k in range(50)], .0025, INOX, "chrome", 6), T.tube([(.80, .60, 1.04), (.83, .56, 1.20)], .009, (.05, .30, .42), "laque")
            T.tube(T.courbe([(1.27, .80, 1.0), (1.29, .80, 1.22), (1.15, .74, 1.40), (1.05, .66, 1.34)]), .010, INOX, "chrome"), T.tube(T.cercle(1.04, .60, 1.27, .075, 0, 360, 36), .010, (.70, .70, .67), "laque"), T.habille(T.rond(1.04, .60, 1.27, [(.070, 0), (.050, .008), (.001, .011)], BLANC, n=36, tilt=math.pi / 2), T.cristal()), T.tube(T.cercle(1.04, .588, 1.27, .063, 0, 360, 36), .003, (.9, .95, 1), "neon")
            for k in range(3):
                carte_pc(r, 1.92 + k * .15, .60 + k * .03, 1.0, .13, .17 + .02 * k)
            # What flies: four rotors, an eye.
            with T.groupe(3.40, .66, 1.0):
                for q in (-1, 1):
                    T.tube(T.courbe([(q * .04, .02, .12), (q * .14, 0, .14), (q * .21, 0, .13)]), .010, (.09, .095, .10), "laque"), T.rond(q * .21, 0, .12, [(.020, 0), (.022, .04), (.012, .05)], INOX, "chrome", 20), T.rond(q * .21, 0, .172, [(.115, 0), (.115, .003)], (.25, .27, .30), "laque", 36), T.tube([(q * .21 + .118 * math.cos(TAU * k / 28), .118 * math.sin(TAU * k / 28), .165) for k in range(29)], .005, (.60, .16, .03), "laque", 8)
                    T.tube([(q * .06, 0, .09), (q * .09, 0, .0)], .006, NOIR)
                objet(boule(.05, "laque"), (0, 0, .125), (.60, .16, .03), scale=(1.6, 1.5, .85)), T.rond(0, -.068, .115, [(.028, 0), (.026, .014), (.018, .018), (.001, .012)], NOIR, "laque", 28, math.pi / 2), T.rond(0, -.080, .115, [(.012, 0), (.001, .003)], (.05, .75, .95), "neon", 16, math.pi / 2)
            T.personne(r, 2.72, 1.12, (.055, .06, .08), (.03, .03, .035), col="capuche", peau=(.50, .32, .22), poil=(.05, .32, .36), visiere=(.05, .80, .95), mains=((-.28, -.36, 1.12), (.24, -.34, 1.10)), manches=.9)
        else:
            T.vitrine(9), etal_pieces(r, .04, None, 0), etal_pieces(r, 2.96, None, 1), pendu_pieces(r, .02, None, 0), pendu_pieces(r, 2.98, None, 1)

    def habits(r, plan):
        T = etals_table
        if plan == "fond":
            mur((.20, .195, .19))
            bloc(0, 4, 1.38, 1.41, 0, .14, (.10, .055, .03), "bois", .006)
            for i in range(4):
                if i % 2:
                    c, lum = (.13, .07, .04), (1, .80, .56)
                    bloc(i, i + 1, 1.37, 1.39, .15, 2.18, (.15, .085, .05), "bois")
                    for x in (i, i + .97):
                        bloc(x, x + .03, .98, 1.37, .15, 2.18, c, "bois")
                    n = 6
                    for j in range(n + 1):
                        z = .15 + j * .333
                        bloc(i, i + 1, .98, 1.37, z - .03, z, c, "bois")
                        if j:
                            bloc(i + .05, i + .95, 1.01, 1.025, z - .045, z - .031, lum, "neon", 0)
                    for j in range(n):
                        z = .15 + j * .333
                        if i == 1 or j < 2:
                            for k in range(3):
                                tennis(r, i + .18 + k * .32, 1.05, z, 1.0, 1 if (j + k) % 2 else -1, None, (j + k) % 3 == 0)
                                T.prix(r, i + .18 + k * .32 + .10, 1.0, z + .01, .7) if k == 1 else None
                        elif j < 4:
                            for k in range(3):
                                sac_(r, i + .19 + k * .31, 1.10, z, .80 if (k + j) % 4 != 1 else .74, None, ((0, 1, 3), (2, 0, 1))[j - 2][k])
                        else:
                            for k in range(3):
                                chapeau_(r, i + .19 + k * .31, 1.18, z, (k + j) % 3)
                    # (No words on this wall: over one, hats on their pegs; over the other, boxes for them.)
                    if i == 1:
                        bloc(i + .08, i + .92, 1.34, 1.40, 2.36, 2.42, (.13, .07, .04), "bois", .006)
                        for k in range(3):
                            chapeau_(r, i + .22 + k * .28, 1.24, 2.33, 0, ((.32, .16, .07), (.06, .09, .16), (.25, .03, .035))[k], 1.05)
                    else:
                        for k, (u, z, R, h, c) in enumerate(((.24, 2.20, .17, .17, (.05, .12, .11)), (.24, 2.385, .14, .13, (.55, .47, .34)), (.66, 2.20, .20, .20, (.38, .05, .05)), (.66, 2.415, .16, .15, (.62, .56, .45)), (.66, 2.58, .12, .11, (.06, .09, .16)))):
                            T.rond(i + u, 1.18, z, [(R, 0), (R, h)], c, "mat", 48), T.rond(i + u, 1.18, z + h, [(R + .008, -.045), (R + .008, .004), (R - .004, .010), (.001, .010)], tuple(q * .7 for q in c), "mat", 48), T.tube([(i + u, 1.18 - R - .003, z), (i + u, 1.18 - R - .010, z + h)], .008, (.75, .52, .20), "tissu", 8), T.tube(T.courbe([(i + u - .05, 1.16 - R, z + h + .02), (i + u, 1.18 - R, z + h - .01), (i + u + .05, 1.16 - R, z + h + .02)]), .007, (.75, .52, .20), "tissu", 8)
                else:
                    # Coats facing the street, over them a lamp; below, the others from their edge.
                    T.tube([(i + .04, 1.16, 2.80), (i + .96, 1.16, 2.80)], .013, INOX, "chrome")
                    for x in (i + .08, i + .92):
                        T.tube([(x, 1.16, 2.80), (x, 1.41, 2.80)], .010, INOX, "chrome")
                    for k, (s, c) in enumerate((("cuir", (.030, .028, .030)), ("capuche", (.45, .20, .04))) if i == 0 else (("blazer", (.055, .075, .14)), ("jean", (.09, .17, .30)))):
                        veste_(r, i + .265 + k * .47, 1.10, 2.78, s, c, .92)
                    if i == 0:
                        penderie(r, i + .06, i + .94, 1.18, .42, 1.18)
                    else:
                        for j in range(4):
                            z = .16 + j * .43
                            bloc(i + .02, i + .98, 1.0, 1.38, z - .03, z, (.13, .07, .04), "bois", .004), piles_(r, i + .05, i + .97, 1.06, z, 9 if j < 3 else 5, .29)
                        for x in (i + .02, i + .95):
                            bloc(x, x + .03, 1.0, 1.38, .13, 1.47, (.13, .07, .04), "bois", .004)
                    T.rond(i + .5, 1.08, 3.02, [(.05, 0), (.045, .06), (.02, .07)], NOIR, n=24), objet(boule(.030, "neon"), (i + .5, 1.08, 3.02), (1, .80, .55)), T.lueur(i + .5, .82, 2.92, (1, .82, .60), 9)
        elif plan == "milieu":
            T.vitrine(8, 1.1)
            for x0, x1 in ((.14, 1.22), (2.86, 3.86)):
                portant(x0, x1, .66, 1.52), penderie(r, x0 + .06, x1 - .06, .66, .36, 1.06)
            # A table of oak: folded wool, two pairs, a bag.
            bloc(1.40, 2.64, .42, .95, .70, .75, (.36, .20, .09), "bois", .008)
            for x in (1.44, 2.54):
                for y in (.46, .86):
                    bloc(x, x + .06, y, y + .05, 0, .70, (.30, .16, .07), "bois", .006)
            bloc(1.46, 2.58, .48, .92, .20, .23, (.30, .16, .07), "bois", .006), piles_(r, 1.50, 2.56, .54, .23, 8, .25)
            piles_(r, 1.44, 1.98, .50, .75, 6, .26), tennis(r, 2.14, .47, .75, 1, 1, ((.66, .65, .61), (.45, .03, .03), (.72, .70, .66))), tennis(r, 2.20, .58, .75, 1, 1, ((.66, .65, .61), (.45, .03, .03), (.72, .70, .66))), sac_(r, 2.48, .56, .75, .85, (.36, .15, .06), 0)
            T.personne(r, 2.02, 1.10, (.62, .60, .55), (.05, .06, .10), col="roule", veste=(.24, .10, .05), long=.80, peau=(.36, .20, .12), poil=(.02, .012, .009), longs=True, chignon=True, lunettes=True, mains=((-.30, -.24, 1.0), (.16, -.24, 1.20, .12)), manches=.92)
            T.tube([(2.12, .82, 1.13), (2.24, .82, 1.13), (2.24, .82, 1.32), (2.12, .82, 1.32), (2.12, .82, 1.13)], .004, NOIR), bloc(2.12, 2.24, .825, .832, 1.13, 1.32, (.72, .70, .64), "mat", .003)
        else:
            T.vitrine(16, 1.7)
            tenues = [
                dict(haut=(.55, .53, .47), bas=(.11, .115, .13), col="roule", veste=(.045, .075, .16), long=.70, coiffe="feutre", couvre=(.10, .075, .055), mains=((-.24, -.06, .92), (.21, -.10, 1.00, .17)), chaussures=(.20, .085, .035)),
                dict(haut=(.03, .03, .034), bas=(.05, .045, .045), jupe=(.40, .035, .035), veste=(.42, .27, .12), long=.93, echarpe=(.60, .56, .46), chignon=True, mains=((-.20, -.08, 1.00, .17), (.26, -.05, .88)), chaussures=(.03, .03, .034)),
                dict(haut=(.46, .20, .03), bas=(.08, .14, .26), col="capuche", veste=(.05, .055, .06), long=.78, coiffe="bonnet", couvre=(.10, .28, .30), mains=((-.26, -.10, .88), (.25, -.12, .90)), chaussures=(.68, .66, .61), visiere=(.05, .80, .95)),
                dict(haut=(.60, .59, .55), bas=(.028, .029, .034), veste=(.035, .037, .042), long=.42, echarpe=(.35, .03, .03), mains=((-.22, -.04, .98, .15), (.24, -.08, .90)), chaussures=(.03, .03, .034), visiere=(.95, .08, .40))]
            for k, (x, q) in enumerate(zip((.42, 1.14, 2.92, 3.62), tenues)):
                q = dict(q)
                bloc(x - .28, x + .28, .10, .60, .44, .55, (.12, .12, .125), "laque", .01), bloc(x - .26, x + .26, .092, .102, .455, .465, (1, .78, .50), "neon", 0)
                T.personne(r, x, .36, q.pop("haut"), q.pop("bas"), mannequin=True, z=.55, manches=.94, peau=(.60, .57, .52) if k != 2 else (.035, .036, .040), turn=(.16, -.14, .14, -.16)[k], **q)
            sac_(r, 1.40, .34, .55, .72, (.34, .03, .04), 0)
            bloc(.70, .86, .12, .40, .44, .58, (.12, .12, .125), "laque", .008), tennis(r, .78, .14, .58, .80, 1), bloc(3.18, 3.36, .12, .40, .44, .60, (.12, .12, .125), "laque", .008), tennis(r, 3.27, .14, .60, .80, -1, ((.04, .042, .05), (.70, .16, .02), (.72, .70, .66)), True)
            # A rail of lamps, the sign of a hanger in light.
            T.tube([(.15, .30, 3.08), (3.85, .30, 3.08)], .012, NOIR)
            for x in (.42, 1.14, 2.92, 3.62):
                with T.groupe(x, .30, 2.98, tilt=.25):
                    T.rond(0, 0, -.10, [(.046, 0), (.050, .01), (.044, .13), (.02, .14)], NOIR, "laque", 28), objet(boule(.034, "neon"), (0, 0, -.095), (1, .82, .58))
            # (Over the hats, where the wall is calm.)
            with T.groupe(-.5, 0, 0):
                T.tube(T.courbe([(2.02, .10, 2.93), (1.98, .10, 2.98), (2.03, .10, 3.03), (2.07, .10, 2.97), (2.0, .10, 2.89), (2.0, .10, 2.84)]), .010, (1, .55, .15), "neon"), T.tube(T.courbe([(2.0, .10, 2.84), (2.36, .10, 2.64), (2.34, .10, 2.58), (2.0, .10, 2.575), (1.66, .10, 2.58), (1.64, .10, 2.64), (2.0, .10, 2.84)]), .010, (1, .55, .15), "neon")

    MEMBRES = dict(mur=(.62, .68, .68), bois=(.70, .72, .72), accent=(.10, .50, .45), metal=INOX, lueur=(.55, .95, 1))
    COQUES = [(.62, .60, .55), (.09, .095, .105), (.46, .12, .05), (.16, .30, .36), (.50, .33, .22)]

    def rayon_protheses(r, x0, p=None, haut=None):
        """Remedies below, hands and legs in their lit niches above, one or the other on top."""
        T, p, d, haut = etals_table, p or MEMBRES, r.randrange(5), r.random() < .5 if haut is None else haut
        h = 2.05 if haut else 2.37
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "laque", 0)
        etagere(r, x0, x0 + 1, .1, 1.40, 4, [carton_, bouteille, bocal], c=(.72, .74, .74), lumiere=(.75, 1, .97))
        # Hands in their niches; legs beside.
        bloc(x0, x0 + 1, 1.36, 1.40, 1.42, 2.95, (.07, .08, .09), "laque")
        for x in (x0, x0 + .97):
            bloc(x, x + .03, .98, 1.38, 1.40, 2.95, (.10, .11, .12))
        for z in (1.45, h, 2.95):
            bloc(x0, x0 + 1, .98, 1.38, z - .03, z, (.10, .11, .12))
        for j, z in enumerate((1.45, h)):
            bloc(x0 + .04, x0 + .96, 1.34, 1.355, (h if j == 0 else 2.95) - .065, (h if j == 0 else 2.95) - .05, (.55, .95, 1), "neon", 0)
            T.lueur(x0 + .5, .95, z + .45, (.70, .95, 1), 2.2)
        for k in range(4):
            main_(x0 + .15 + k * .235, 1.18, 1.45 if haut else 2.37, 1.0, COQUES[(k + d) % 5], r.uniform(-.25, .25), 0, (.10 + .10 * (k % 3), .30 + .15 * (k % 2), .40))
        for k in range(4):
            jambe_(x0 + .15 + k * .235, 1.18, 2.05 if haut else 1.45, .98, COQUES[(k + d + 2) % 5], (-.35, .35)[k % 2])

    def plan_protheses(r, x0, p=None, k_=None):
        """The plan of a hand, or of an eye, in lines of light; what it is about, below; drawers."""
        T, p, k_ = etals_table, p or MEMBRES, r.randrange(2) if k_ is None else k_
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "laque", 0)
        bloc(x0 + .03, x0 + .97, 1.33, 1.38, .9, 2.95, (.08, .09, .10))
        # Plans of a hand, in lines of light.
        def plan_main(p):
            p.r(0, 0, p.w, p.h, (.02, .08, .11))
            for k in range(0, p.w, 8):
                p.r(k, 0, 1, p.h, (.04, .16, .20))
            for k in range(0, p.h, 8):
                p.r(0, k, p.w, 1, (.04, .16, .20))
            c, d = (.45, .95, .95), (1, .65, .20)
            p.l(38, 92, 40, 62, c, 2), p.l(62, 92, 60, 62, c, 2), p.l(40, 62, 32, 50, c, 2), p.l(60, 62, 66, 40, c, 2), p.l(32, 50, 36, 38, c, 2)
            for k, (x, y, x1, y1) in enumerate(((36, 38, 28, 12), (45, 35, 43, 6), (54, 35, 57, 7), (63, 40, 72, 16), (32, 52, 14, 36))):
                for q in range(3):
                    a, b = x + (x1 - x) * q / 3, y + (y1 - y) * q / 3
                    p.l(a - 3, b, a - 3 + (x1 - x) / 3, b + (y1 - y) / 3, c), p.l(a + 3, b, a + 3 + (x1 - x) / 3, b + (y1 - y) / 3, c), p.d(a, b, 2, d)
                p.d(x1, y1, 3, c), p.d(x1, y1, 2, (.02, .08, .11))
            p.d(50, 50, 6, d), p.d(50, 50, 4, (.02, .08, .11)), p.d(50, 50, 2, d)
            for k, (y, t) in enumerate(((14, "24 AXES"), (28, "310 G"), (42, "48 H"), (56, "9 KG"))):
                p.l(76, y + 2, 82, y + 2, d), p.t(84, y, t, (.8, 1, 1))
            for k in range(1, 40):
                p.l(83 + k, 80 - 7 * math.sin(k * .5) * (k % 13 > 7), 84 + k, 80 - 7 * math.sin(k * .5 + .5) * ((k + 1) % 13 > 7), (.35, 1, .5))
        def plan_oeil(p):
            p.r(0, 0, p.w, p.h, (.02, .08, .11))
            for q, c in ((38, (.45, .95, .95)), (37, (.03, .12, .16)), (27, (1, .65, .20)), (26, (.05, .22, .28)), (14, (.45, .95, .95)), (13, (.01, .03, .05))):
                p.d(48, 48, q, c)
            for k in range(36):
                a = k * TAU / 36
                p.l(48 + 15 * math.cos(a), 48 + 15 * math.sin(a), 48 + 24 * math.cos(a), 48 + 24 * math.sin(a), (.20, .65, .75))
            p.d(43, 43, 3, (1, 1, 1)), p.l(75, 25, 92, 16, (1, .65, .2)), p.t(94, 14, "F 1.2", (.8, 1, 1)), p.l(84, 60, 92, 70, (1, .65, .2)), p.t(94, 68, "X 40", (.8, 1, 1))
        bloc(x0 + .05, x0 + .95, 1.30, 1.335, 2.18, 2.88, NOIR, "laque", .012), ecran_(x0 + .07, x0 + .93, 1.296, 2.20, 2.86, "main" if k_ == 0 else "oeil", plan_main if k_ == 0 else plan_oeil)
        if k_ == 0:
            for k in range(3):
                bloc(x0 + .10 + k * .28, x0 + .34 + k * .28, 1.20, 1.33, 1.18, 1.21, INOX, "chrome", .004), main_(x0 + .22 + k * .28, 1.25, 1.21, 1.12, COQUES[(k * 2) % 5], 0, 0, (.08 + .12 * k, .25 + .2 * k, .35 + .2 * k))
        else:
            # Eyes on their velvet, ears, a mask of plates.
            for j in range(4):
                with T.groupe(x0 + .5, 1.27, 1.24 + j * .225):
                    bloc(-.42, .42, 0, .05, 0, .175, (.03, .05, .12), "tissu", .010), T.cadre(-.43, .43, -.008, .183, .004, INOX, .010)
                    for k in range(6):
                        oeil_(-.345 + k * .138, -.012, .088, .043, ((.05, .35, .60), (.10, .45, .18), (.45, .22, .05), (.60, .06, .05), (.40, .42, .44), (.45, .10, .60))[(k * 2 + j * 3) % 6])
        bloc(x0 + .03, x0 + .97, 1.0, 1.38, 0, .86, (.70, .72, .72)), bloc(x0 + .01, x0 + .99, .97, 1.39, .86, .90, INOX, "chrome", .008)
        for k in range(3):
            bloc(x0 + .08, x0 + .92, .985, 1.0, .08 + k * .26, .30 + k * .26, (.60, .62, .62)), T.tube([(x0 + .36, .965, .24 + k * .26), (x0 + .64, .965, .24 + k * .26)], .008, INOX, "chrome")
            bloc(x0 + .13, x0 + .25, .980, .986, .20 + k * .26, .25 + k * .26, (.10, .50, .45), "laque", .003)
        if k_ == 0:
            for k in range(6):
                T.rond(x0 + .16 + k * .13, 1.12, .90, [(.040, 0), (.043, .008), (.043, .12), (.036, .13), (.036, .155), (.001, .157)], ((.30, .12, .03), (.10, .32, .18), (.62, .60, .54))[k % 3], n=26), bloc(x0 + .13 + k * .13, x0 + .19 + k * .13, 1.073, 1.078, .94, 1.0, (.74, .73, .69), "mat", .002)
        else:
            T.rond(x0 + .30, 1.14, .90, [(.10, 0), (.10, .02), (.03, .04), (.03, .10)], (.70, .71, .70), n=32), T.tube(T.courbe([(x0 + .30, 1.18, .98), (x0 + .38, 1.20, 1.10), (x0 + .32, 1.12, 1.20)]), .022, (.70, .71, .70)), T.tube([(x0 + .32, 1.12, 1.21), (x0 + .26, 1.05, 1.06)], .022, NOIR), T.tube([(x0 + .345, 1.14, 1.24), (x0 + .32, 1.12, 1.19)], .017, INOX, "chrome")
            main_(x0 + .68, 1.10, .90, .62, COQUES[1], .3, 0, (.2, .5, .5), False)

    def comptoir_protheses(r, x0, p=None):
        """White, the cross on its front; a hand that turns on its plate, or eyes on velvet, boxes."""
        T, p, s = etals_table, p or MEMBRES, r.choice((0, 1))
        bloc(x0, x0 + 1, .50, 1.0, 0, .95, p["bois"], "laque", .004), bloc(x0, x0 + 1, .44, 1.04, .95, 1.0, tuple(min(q * 1.1, .8) for q in p["bois"]), "laque", .012), T.tube([(x0, .435, .940), (x0 + 1, .435, .940)], .006, p["lueur"], "neon")
        T.prisme([(x0 + .5 + a * .15, .50 + b * .15) for a, b in ((-1, -.34), (-.34, -.34), (-.34, -1), (.34, -1), (.34, -.34), (1, -.34), (1, .34), (.34, .34), (.34, 1), (-.34, 1), (-.34, .34), (-1, .34))], .478, .50, p["accent"], "laque", .006)
        for q in (.06, .70):
            for k in range(3):
                bloc(x0 + q, x0 + q + .24, .486, .50, .12 + k * .27, .36 + k * .27, tuple(b * .9 for b in p["bois"]), "laque", .006), T.tube([(x0 + q + .06, .470, .30 + k * .27), (x0 + q + .18, .470, .30 + k * .27)], .006, INOX, "chrome")
        x = x0 + (.24 if s else .76)
        T.rond(x, .66, 1.0, [(.12, 0), (.12, .02), (.001, .022)], NOIR, n=36), main_(x, .66, 1.02, .92, r.choice(COQUES), r.uniform(-.3, .3), 0, (r.uniform(.05, .3), r.uniform(.2, .5), r.uniform(.3, .6)))
        rangee(r, x0 + (.42 if s else .06), x0 + (.94 if s else .58), .60, 1.0, .26, [carton_, bouteille, bocal], 1)

    def etal_protheses(r, x0, p=None, quoi=None):
        """In the window: limbs on plinths of several heights; an eye as large as a head."""
        T, p, quoi = etals_table, p or MEMBRES, quoi or r.choice(["main jambe main", "oeil main jambe", "jambe oeil main", "main main oeil"])
        h = r.sample((.60, .74, .86), 3)
        for k, q in enumerate(quoi.split()):
            x, z = x0 + .18 + k * .32, .56 if q == "jambe" else h[k]
            bloc(x - .15, x + .15, .12, .46, .44, z, (.09, .095, .10) if (k + int(x0)) % 2 else tuple(b * .95 for b in p["bois"]), "laque", .01), bloc(x - .12, x + .12, .112, .122, z - .035, z - .022, p["lueur"], "neon", 0)
            if q == "jambe":
                jambe_(x, .30, z, .98, r.choice(COQUES), r.choice((-.3, .3)))
            elif q == "main":
                main_(x, .28, z, 1.12 if z < .8 else .95, r.choice(COQUES), r.uniform(-.3, .3), 0, (r.uniform(0, .4), r.uniform(0, .6), r.uniform(0, .6)))
            else:
                T.rond(x, .30, z, [(.07, 0), (.06, .015), (.03, .03), (.055, .06)], INOX, "chrome", 36), oeil_(x, .30, z + .17, .125, r.choice([(.05, .35, .60), (.10, .45, .18), (.45, .22, .05), (.45, .10, .60)]))

    def pendu_protheses(r, x0, p=None):
        """The lamp of those who operate, on its arm."""
        T, x, z = etals_table, x0 + .5, 2.72
        T.tube(T.courbe([(x + .30, .30, 3.2), (x + .30, .30, 3.06), (x + .22, .28, 2.98), (x, .26, 2.98), (x, .26, 2.86)]), .016, (.70, .71, .70), "laque", 14)
        with T.groupe(x, .26, z, tilt=-.62):
            T.rond(0, 0, 0, [(.27, 0), (.275, .02), (.24, .07), (.10, .12), (.03, .13)], (.70, .71, .70), "laque", 52), T.rond(0, 0, -.004, [(.255, 0), (.255, .004)], (.10, .105, .115), "laque", 52)
            for k in range(19):
                R, a = (0, .10, .20)[(k > 0) + (k > 6)], TAU * k / 6 if k < 7 else TAU * (k - 7) / 12
                T.rond(R * math.cos(a), R * math.sin(a), -.010, [(.030, 0), (.030, .006)], (.78, .86, .84), "lampe", 20)
        T.tube([(x, .20, z - .02), (x, .16, z - .12)], .012, INOX, "chrome")

    def protheses(r, plan):
        T = etals_table
        if plan == "fond":
            mur((.62, .68, .68), "laque")
            rayon_protheses(r, 0, None, True), plan_protheses(r, 1, None, 0), rayon_protheses(r, 2, None, False), plan_protheses(r, 3, None, 1)
        elif plan == "milieu":
            T.vitrine(6, 1.1)
            # The chair: padded, on its column; an arm of the workshop bends over it.
            CUIR = (.06, .24, .26)
            T.tube([(.92, .70, .05), (.92, .70, .42)], .055, INOX, "chrome", 28), T.rond(.92, .70, 0, [(.34, 0), (.33, .02), (.10, .05), (.07, .07)], INOX, "metal", 44), bloc(.60, 1.26, .55, .85, .40, .46, (.10, .105, .115), "laque", .012)
            def coussin_(x0, z0, x1, z1, e, y0=.47, y1=.93):
                a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1))
                s = (b - a).normalized()
                n, q = Vector((-s.z, 0, s.x)) * e, s * e * .55
                L, k = (b - a).length, e * .72
                p = [a + s * (c + k * math.cos(t)) + n / e * (d + k * math.sin(t)) for c, d, t0 in ((k, -(e - k), math.pi), (L - k, -(e - k), -math.pi / 2), (L - k, e - k, 0), (k, e - k, math.pi / 2)) for t in (t0 + math.pi / 2 * h / 7 for h in range(8))]
                T.prisme([(v.x, v.z) for v in p] if (b - a).cross(n).y < 0 else [(v.x, v.z) for v in p][::-1], y0, y1, CUIR, "laque", .012)
                for h in (-.55, .55):
                    T.tube([(v.x, y0 - .002, v.z) for v in (a + q + n * h, b - q + n * h)], .0035, tuple(k * 1.9 for k in CUIR), "mat", 6)
            for q in ((1.24, .50, .93, .50, .060), (.92, .50, .61, .51, .060), (.585, .545, .505, .765, .060), (.500, .785, .420, 1.005, .060), (.415, 1.025, .335, 1.240, .058), (.315, 1.29, .265, 1.43, .062), (1.27, .475, 1.45, .300, .052), (1.465, .285, 1.64, .115, .050)):
                coussin_(*q)
            for p in ([(.62, .44), (1.25, .43), (1.68, .03)], [(.60, .46), (.33, 1.20), (.27, 1.36)]):
                T.tube(T.courbe([(a - .05 * (k > 0 and p[1][0] < 1), .60, b) for k, (a, b) in enumerate(p)]), .018, INOX, "chrome", 14)
            bloc(1.58, 1.74, .50, .90, .03, .055, (.10, .105, .115), "laque", .010)
            bloc(.70, 1.16, .42, .49, .70, .75, CUIR, "laque", .020), T.tube([(1.08, .455, .50), (1.08, .455, .70)], .013, INOX, "chrome")
            for a, b, R in (((.06, .95, 0), (.06, .95, 1.10), .035), ((.06, .95, 1.10), (.34, .85, 1.72), .030), ((.34, .85, 1.72), (.80, .70, 1.56), .024), ((.80, .70, 1.56), (.90, .62, 1.24), .018)):
                T.tube([a, b], R, (.70, .71, .70), "laque", 20), objet(boule(.05, "chrome"), b, INOX, scale=R / .05 * 1.5)
            T.rond(.06, .95, 0, [(.12, 0), (.12, .03), (.05, .06)], (.10, .105, .115), "laque", 32), T.tube([(.90, .62, 1.23), (.905, .60, 1.10)], .006, INOX, "chrome"), objet(boule(.008, "neon"), (.906, .60, 1.09), (.1, .8, 1)), T.tube(T.courbe([(.08, .90, .9), (.20, .80, 1.35), (.48, .74, 1.60), (.78, .64, 1.42)]), .007, NOIR)
            T.personne(r, 2.02, .92, (.10, .34, .36), (.55, .57, .57), veste=(.68, .70, .69), long=.50, peau=(.52, .33, .23), poil=(.30, .30, .31), longs=True, chignon=True, visiere=(.05, .85, .95), mains=((-.26, -.30, 1.10), (.20, -.28, 1.22, .12)), manches=.90)
            with T.groupe(2.24, .60, 1.17, turn=-.3):
                main_(0, 0, 0, .55, COQUES[2], 0, 0, (.15, .4, .5))
            comptoir(r, 2.5, 3.9, (.62, .66, .66), "laque", 1.0)
            for k in range(2):
                T.prisme([(2.86 + k * .66 + a * .13, .52 + b * .13) for a, b in ((-1, -.34), (-.34, -.34), (-.34, -1), (.34, -1), (.34, -.34), (1, -.34), (1, .34), (.34, .34), (.34, 1), (-.34, 1), (-.34, .34), (-1, .34))], .470, .490, (.03, .60, .25), "laque", .006)
            moniteur(3.62, .64, 1.0, .36, 0), T.rond(2.80, .66, 1.0, [(.13, 0), (.13, .02), (.001, .022)], NOIR, n=36), main_(2.80, .66, 1.02, .95, COQUES[0], .15), rangee(r, 3.02, 3.40, .56, 1.0, .3, [carton_, bouteille], 1)
        else:
            T.vitrine(14), etal_protheses(r, .02, None, "main jambe main"), etal_protheses(r, 2.98, None, "oeil main jambe"), pendu_protheses(r, .25)
            # The cross of the chemist, its tubes one in the other.
            for q, c, y in ((.30, (.0, .85, .05), .08), (.235, (.0, .85, .05), .075), (.17, (.0, .85, .05), .07)):
                a = q * .36
                T.tube([(2.14 + u, y, 2.78 + v) for u, v in ((-a, -q), (a, -q), (a, -a), (q, -a), (q, a), (a, a), (a, q), (-a, q), (-a, a), (-q, a), (-q, -a), (-a, -a), (-a, -q))], .012, c, "neon", 10)

    def boulangerie(r, plan):
        T = etals_table
        NOYER = (.24, .11, .05)
        if plan == "fond":
            mur((.62, .52, .38), "mat")
            for i in range(4):
                bloc(i, i + 1, 1.36, 1.40, .1, 2.35, NOYER, "bois")
                bloc(i, i + .04, 1.0, 1.4, .1, 2.35, BOIS, "bois")
                for z in (.95, 1.42, 1.89, 2.35):
                    bloc(i, i + 1, 1.0, 1.4, z - .03, z, BOIS, "bois"), bloc(i + .06, i + .94, 1.02, 1.03, z - .045, z - .031, (1, .68, .36), "neon", 0)
                if i % 2:
                    # Sticks of bread upright in their baskets.
                    for q in range(3):
                        x = i + .19 + q * .30
                        T.habille(T.rond(x, 1.13, .12, [(.105, 0), (.118, .12), (.128, .38), (.136, .39), (.136, .41), (.12, .41)], (.52, .32, .12), "mat", 36, plat=.85), T.damier("osier", (.26, .13, .04), (44, 44, 38), .8))
                        for h in (.13, .33, .52):
                            T.tube([(x + (.112 + .055 * (h - .13)) * math.cos(TAU * k / 28), 1.13 + (.098 + .045 * (h - .13)) * math.sin(TAU * k / 28), h) for k in range(29)], .009, (.40, .23, .08), "mat", 8)
                        for _ in range(10):
                            pain(r, x + r.uniform(-.075, .075), 1.12 + r.uniform(-.07, .09), .2, r.uniform(.62, .72), .032, 0, True)
                else:
                    for j in range(2):
                        bloc(i + .04, i + 1, 1.0, 1.4, .13 + j * .40, .16 + j * .40, BOIS, "bois", .004)
                        for q in range(5):
                            miche_(r, i + .15 + q * .182, 1.12, .20 + j * .40, .098, .95)
                for j, z in enumerate((.95, 1.42, 1.89)):
                    s = (i * 2 + j) % 5
                    if s == 0:
                        for q in range(3):
                            miche_(r, i + .20 + q * .315, 1.14, z + .07, .152, 1.0)
                    elif s == 1:
                        with T.groupe(0, 0, 0):
                            for t in range(2):
                                for q in range(5 - t):
                                    viennoise(r, i + .15 + (q + t * .5) * .185, 1.10 + t * .08, z + .062 + t * .118, .064, .85)
                    elif s == 2:
                        for q in range(6):
                            brioche_(r, i + .13 + q * .156, 1.09, z + .002, .064)
                            if q < 5:
                                brioche_(r, i + .21 + q * .156, 1.26, z + .115, .064)
                        bloc(i + .05, i + .99, 1.18, 1.36, z, z + .115, BOIS, "bois", .004)
                    elif s == 3:
                        for q in range(4):
                            x = i + .165 + q * .232
                            # A tin loaf, its crust split along the top.
                            c = teinte(r, (.50, .24, .07), (.44, .19, .05))
                            bloc(x - .098, x + .098, 1.05, 1.27, z, z + .115, c, "mat", .020)
                            H = lambda u: (1 - abs(2 * u - 1) ** 7) ** .4
                            dome = lambda u, t, g=0: (x + .106 * (2 * u - 1), 1.16 - (.125 + g) * math.cos(math.pi * t), z + .095 + (.090 + g) * math.sin(math.pi * t) * H(u))
                            T.habille(objet(tole(1, 1, dome, "mat", (40, 24)), (0, 0, 0), tuple(k * .70 for k in c)), T.veine("croute_m", (.20, .07, .015), 14, .48, .70, .45, .5))
                            for k in range(4):
                                T.tube([dome(.16 + k * .19 + .13 * v / 8, .10 + .30 * v / 8, .001) for v in range(9)], lambda t: .008 * math.sin(math.pi * (.08 + .84 * t)), (.78, .58, .30), "mat", 8)
                    else:
                        for q in range(4):
                            miche_(r, i + .15 + q * .235, 1.13, z + .05, .112, .95)
                    T.prix(r, i + .82, .99, z + .005, 1.1)
            for i in range(3):
                etals_gourmand.panneau(f"fournil{i}.png", .20 + i * 1.32, 1.16 + i * 1.32, 2.46, 3.10, BOIS, 1.30)
            for x in (.5, 1.5, 2.5, 3.5):
                T.lueur(x, .72, 1.7, (1, .74, .44), 3.2)
        elif plan == "milieu":
            T.vitrine(8, 1.1)
            # The case: three shelves of cakes under a lamp, each leaning on its tray.
            bloc(.1, 3.0, .5, 1.0, 0, .30, NOYER, "bois"), bloc(.08, 3.02, .47, 1.03, 1.20, 1.235, (.72, .69, .62), "laque", .012), bloc(.1, 3.0, .985, 1.0, .30, 1.20, (.60, .50, .36), "laque", 0)
            T.boiserie(.1, 3.0, .02, .30, 7, NOYER, .50)
            lignes = [["fraise", "eclair", "religieuse", "macaron"], ["fraisier", "croissant", "millefeuille", "brioche"], ["croissant", "fraise", "macaron", "eclair"]]
            for j, z in enumerate((.30, .60, .90)):
                bloc(.1, 3.0, .53, .99, z, z + .012, (.70, .72, .72)), bloc(.14, 2.96, .97, .98, z + .255, z + .268, (1, .82, .60), "neon", 0), T.tube([(.1, .515, z + .006), (3.0, .515, z + .006)], .007, (.75, .52, .20), "chrome")
                for b, s in enumerate(lignes[j]):
                    x0 = .17 + b * .71
                    T.rond(x0 + .32, .72, z + .013, [(.33, 0), (.335, .005), (.001, .006)], (.75, .73, .67), "laque", 48, plat=.50)
                    for t in range(2):
                        for q in range(5 if s != "croissant" else 4):
                            x, y = x0 + .06 + q * (.130 if s != "croissant" else .175), .64 + t * .15
                            h = z + .020 + t * .055
                            if t:
                                bloc(x - .066, x + .066, y - .03, y + .08, z + .012, h, (.75, .73, .67), "laque", .002)
                            if s == "croissant":
                                viennoise(r, x, y, h + .040, .056, .80)
                            elif s == "brioche":
                                brioche_(r, x, y, h, .050)
                            else:
                                douceur(r, x, y, h, s, 1.08)
                    T.prix(r, x0 + .58, .535, z + .03, .85)
            for x in (.1, 1.535, 2.97):
                T.tube([(x + .015, .515, .30), (x + .015, .515, 1.20)], .010, (.75, .52, .20), "chrome")
            T.presentoir(r, .34, .74, 1.235, "gateau", .15, .09), T.presentoir(r, 2.72, .74, 1.235, "tarte", .15, .09)
            for k in range(3):
                T.rond(.66 + k * .10, .70, 1.235, [(.036, 0), (.040, .01), (.040, .09), (.033, .10), (.036, .105), (.036, .12), (.001, .122)], ((.46, .05, .03), (.62, .32, .04), (.16, .03, .12))[k], n=28)
            T.personne(r, 1.62, 1.14, (.72, .70, .65), (.05, .06, .09), tablier=(.09, .13, .22), coiffe="toque", moustache=True, peau=(.60, .39, .28), poil=(.26, .14, .06), mains=((-.24, -.30, 1.30), (.24, -.30, 1.30)), manches=.42)
            with T.groupe(1.62, .78, 1.30, tilt=.35):
                T.habille(T.rond(0, 0, 0, [(.20, 0), (.235, .035), (.245, .045), (.22, .040), (.001, .02)], (.52, .32, .12), "mat", 44, plat=.62), T.damier("osier", (.26, .13, .04), (44, 44, 38), .8))
                for k in range(7):
                    viennoise(r, (k % 4 - 1.5) * .092 + .046 * (k // 4), -.02 + .05 * (k // 4), .055 + .045 * (k // 4), .046, .5)
            # The coffee machine.
            comptoir(r, 3.05, 4, NOYER, h=1.0)
            bloc(3.15, 3.88, .62, .95, 1.05, 1.44, INOX, "chrome", .04), bloc(3.19, 3.84, .60, .625, 1.32, 1.42, (.45, .04, .03), "laque", .010), bloc(3.13, 3.90, .58, .96, 1.0, 1.05, (.10, .105, .115), "laque", .010), T.tube([(3.17, .60, 1.47), (3.86, .60, 1.47)], .008, INOX, "chrome")
            for x in (3.36, 3.67):
                T.rond(x, .60, 1.22, [(.036, 0), (.040, .02), (.040, .06), (.034, .07)], INOX, "chrome", 28), T.tube([(x, .56, 1.22), (x, .42, 1.20)], .014, NOIR), T.tasse(x, .58, 1.055, .85), T.rond(x + .11, .598, 1.37, [(.026, 0), (.026, .008), (.001, .009)], (.78, .76, .70), "laque", 24, math.pi / 2)
            for k in range(6):
                T.tasse(3.24 + k * .11, .74, 1.445, .72, turn=.5)
            T.tube(T.courbe([(3.84, .60, 1.30), (3.92, .54, 1.26), (3.92, .52, 1.10)]), .006, INOX, "chrome")
        else:
            T.vitrine()
            for x0 in (.05,):
                g = x0 > 1
                bloc(x0, x0 + 1.33, .08, .55, .44, .5, (.55, .53, .49), "laque", .008), T.tube([(x0, .075, .47), (x0 + 1.33, .075, .47)], .006, (.75, .52, .20), "chrome")
                # A hill of croissants, a tart, a tower of small puffs under caramel.
                x = x0 + (.26 if not g else 1.07)
                T.habille(T.rond(x, .30, .50, [(.20, 0), (.24, .05), (.25, .06), (.22, .055), (.001, .03)], (.52, .32, .12), "mat", 44, plat=.7), T.damier("osier", (.26, .13, .04), (44, 44, 38), .8))
                for t, n in enumerate((4, 3, 2, 1)):
                    for q in range(n):
                        viennoise(r, x + (q - (n - 1) / 2) * .112, .22 + t * .035, .585 + t * .082, .056, .75)
                T.presentoir(r, x0 + (.67 if not g else .66), .32, .50, "tarte" if not g else "gateau", .16, .15, False)
                x = x0 + (1.08 if not g else .25)
                T.rond(x, .32, .50, [(.09, 0), (.02, .015), (.018, .06), (.17, .07), (.172, .078), (.001, .078)], (.75, .52, .20), "chrome", 40)
                for t in range(7):
                    n, R = max(9 - t * 1.4, 1), .125 * (1 - t / 6.6)
                    for q in range(int(n)):
                        a = TAU * (q + .5 * (t % 2)) / int(n) - math.pi / 2
                        objet(boule(.034, "laque"), (x + R * math.cos(a), .32 + R * math.sin(a), .608 + t * .052), teinte(r, (.58, .29, .07), (.52, .24, .05))), objet(boule(.034, "laque"), (x + R * 1.05 * math.cos(a), .32 + R * 1.05 * math.sin(a), .616 + t * .052), (.42, .15, .02), scale=(.75, .75, .75))
                for q in range(4):
                    g_ = r.uniform(0, 6)
                    T.tube([(x + (.165 - .155 * k / 40) * math.cos(g_ + k * .42), .32 + (.165 - .155 * k / 40) * math.sin(g_ + k * .42), .60 + k * .0088) for k in range(41)], .0013, (.80, .50, .12), "laque", 5)
                for q in range(4):
                    k = x0 + (.47 if not g else .46) + q * .13 + (.0 if q < 2 else .10)
                    brioche_(r, k if q < 2 else k, .14, .50, .046)
                T.prix(r, x0 + (.26 if not g else 1.07), .10, .515, 1.2)
                # Lace on its rod of brass.
                barre((x0, .08, 1.52), (x0 + 1.3, .08, 1.52), .010, (.75, .55, .25), "chrome")
                p = r.uniform(0, 9)
                objet(tole(1, 1, lambda s, t: (x0 + 1.3 * s, .08 + .018 * math.sin(s * 70 + p), 1.52 - .30 * (1 - t) + .02 * (1 - t) * abs(math.sin(s * 35))), "tissu", (220, 6)), (0, 0, 0), (.36, .34, .30))
            # On the other side: loaves as they come out, sticks in their basket, tarts.
            bloc(2.62, 3.95, .08, .55, .44, .5, (.55, .53, .49), "laque", .008), T.tube([(2.62, .075, .47), (3.95, .075, .47)], .006, (.75, .52, .20), "chrome")
            miche_(r, 2.90, .40, .71, .21, 1.05, "croix"), miche_(r, 2.78, .18, .57, .105, .95, "lames"), miche_(r, 3.02, .18, .57, .105, .95, "epi")
            T.habille(T.rond(3.74, .32, .50, [(.14, 0), (.16, .12), (.175, .30), (.185, .31), (.17, .31)], (.52, .32, .12), "mat", 44, plat=.8), T.damier("osier", (.26, .13, .04), (44, 44, 38), .8))
            for _ in range(13):
                pain(r, 3.74 + r.uniform(-.11, .11), .32 + r.uniform(-.08, .08), .55, r.uniform(.50, .64), .034, 0, True)
            T.presentoir(r, 3.34, .30, .50, "tarte", .17, .12, False)
            for q in range(3):
                brioche_(r, 3.20 + q * .14, .13, .50, .050)
            for x in (.5, 1.3, 2.7, 3.5):
                suspension(x, .4, 2.45, (.05, .13, .09))
            ardoise(1.55, .9, .05, 2.45, .62, 5)

    BORNES = dict(mur=(.09, .05, .13), bois=(.14, .05, .20), accent=(.42, .07, .20), metal=INOX, lueur=(1, .15, .5))

    def borne_(r, x, i):
        """A cabinet .72 wide, its left at x: the game i."""
        T, d = etals_table, JEUX[i]
        c = ((.06, .10, .34), (.40, .04, .05), (.42, .16, .03), (.20, .07, .30), (.05, .26, .16))[i]
        f, l1 = tuple(k * .35 for k in c), ((1, .15, .5), (1, .6, .1), (.1, .75, 1), (.7, .2, 1), (.2, 1, .4))[i]
        bloc(x + .04, x + .68, .98, 1.4, 0, .88, c, "laque", .010), bloc(x + .02, x + .70, .96, 1.4, 0, .07, NOIR, "laque", .006)
        # The door of its coins.
        bloc(x + .22, x + .50, .965, .985, .22, .60, (.05, .052, .06), "metal", .010)
        for q in (.31, .41):
            bloc(x + q - .028, x + q + .028, .955, .967, .42, .54, NOIR, "laque", .005), bloc(x + q - .004, x + q + .004, .950, .957, .465, .515, INOX, "chrome", 0), bloc(x + q - .018, x + q + .018, .952, .957, .435, .452, (1, .35, .05), "neon", .002)
        T.rond(x + .36, .964, .32, [(.020, 0), (.018, .008), (.001, .009)], INOX, "chrome", 20, math.pi / 2)
        # Bands on its flanks.
        for q in range(3):
            T.prisme([(x + .045 + q * .05, .10), (x + .075 + q * .05, .10), (x + .175 + q * .05, .86), (x + .145 + q * .05, .86)], .972, .981, (l1, (.75, .72, .62), tuple(k * 1.8 + .03 for k in c))[q], "laque", 0) if q * .05 < .1 else None
            T.prisme([(x + .645 - q * .05, .10), (x + .675 - q * .05, .10), (x + .575 - q * .05, .86), (x + .545 - q * .05, .86)], .972, .981, (l1, (.75, .72, .62), tuple(k * 1.8 + .03 for k in c))[q], "laque", 0) if q * .05 < .1 else None
        # The desk leans towards us: sticks and buttons for two.
        with T.groupe(x + .36, .80, .90, tilt=.62):
            bloc(-.35, .35, 0, .24, -.035, 0, NOIR, "laque", .010), bloc(-.33, .33, .012, .228, 0, .004, f, "laque", .002)
            for e in (-1, 1):
                q = e * .165 - .09
                T.rond(q, .115, .003, [(.030, 0), (.028, .005), (.001, .006)], NOIR, n=24), T.tube([(q, .115, 0), (q + .006, .115, .075)], .0065, INOX, "chrome"), objet(boule(.024, "laque"), (q + .007, .115, .092), (.65, .04, .03) if e < 0 else (.05, .20, .60))
                for k in range(6):
                    T.rond(q + .075 + k % 3 * .042, .080 + k // 3 * .050 + .010 * (k % 3), .003, [(.0185, 0), (.0185, .006), (.013, .007), (.013, .012), (.001, .013)], VIVES[(k + i) % 5], "lampe", 18)
        bloc(x + .01, x + .71, 1.06, 1.4, .90, 2.02, c, "laque", .012), bloc(x + .045, x + .675, 1.045, 1.065, 1.05, 1.66, NOIR, "laque", .014), bloc(x + .085, x + .635, 1.038, 1.05, 1.13, 1.60, (.02, .02, .024), "laque", .010)
        ecran_(x + .105, x + .615, 1.034, 1.145, 1.585, d.__name__, d, 128, 104, 1.35)
        bloc(x + .07, x + .65, 1.035, 1.048, 1.065, 1.105, f, "laque", .004)
        for q in range(16):
            bloc(x + .10 + q * .034, x + .115 + q * .034, 1.030, 1.036, 1.075, 1.095, NOIR, "mat", 0)
        bloc(x - .005, x + .725, .94, 1.40, 1.70, 1.96, f, "laque", .012), ecran_(x + .02, x + .70, .936, 1.725, 1.935, f"fronton{i}", fronton_(i), 96, 30, 1.5), bloc(x + .02, x + .70, .97, .99, 1.685, 1.700, (1, .85, .7), "neon", 0)
        for e in (x + .002, x + .708):
            T.tube(T.courbe([(e + .005, .945, .05), (e + .005, .945, .80), (e + .005, .80, .92), (e + .005, .96, 1.10), (e + .005, .97, 1.55), (e + .005, .935, 1.72), (e + .005, .935, 1.97)]), .007, l1, "neon", 8)
        T.lueur(x + .36, .55, .98, (.7, .7, 1), 1.6)

    def mur_bornes(r, x0, p=None):
        """A metre of the arcade: a cabinet between two columns of light, the best scores over it."""
        T, p, i = etals_table, p or BORNES, r.randrange(5)
        bloc(x0, x0 + 1, 1.42, 1.46, 0, 3.2, p["mur"], "mat", 0), borne_(r, x0 + .14, i)
        for e in (.03, .97):
            T.tube([(x0 + e, 1.38, .05), (x0 + e, 1.38, 2.95)], .010, p["lueur"], "neon"), T.tube([(x0 + e + (.035 if e < .5 else -.035), 1.38, .05), (x0 + e + (.035 if e < .5 else -.035), 1.38, 2.95)], .006, p["accent"], "neon")
        scores_(x0 + .14, x0 + .86, 2.16, 2.78, i)

    def scores_(x0, x1, z0, z1, k=0):
        def f(p):
            r = random.Random(k)
            p.r(0, 0, p.w, p.h, (.03, .02, .07)), p.r(0, 0, p.w, 2, (1, .2, .55)), p.r(0, p.h - 2, p.w, 2, (.1, .75, 1)), p.t(p.w // 2 - 48, 7, "HIGH SCORES"[:11], (1, .85, .2), 2)
            n = 987000 - k * 31000
            for i, m in enumerate(("ZOE", "MAX", "LILY", "TOM", "ADA", "IVAN")):
                y, c = 26 + i * 11, ((1, .85, .2), (.8, .9, 1), (1, .55, .2), (.35, .95, .5), (.35, .8, 1), (1, .4, .7))[i]
                p.t(p.w // 2 - 48, y, str(i + 1), c, 2), p.t(p.w // 2 - 34, y, r.choice(("ZOE", "MAX", "LILY", "TOM", "ADA", "IVAN", "NOE", "SAM")), c, 2), p.t(p.w // 2 + 4, y, str(n), c, 2)
                n -= r.randrange(9000, 90000)
        bloc(x0 - .02, x1 + .02, 1.36, 1.40, z0 - .02, z1 + .02, NOIR, "laque", .010), ecran_(x0, x1, 1.355, z0, z1, f"scores{k}", f, 112, 94, .9)

    def capsules_(r, x, j, c):
        """Balls with a surprise: a drum .22 wide, the lower or the upper."""
        T, z = etals_table, .04 + j * .56
        bloc(x, x + .22, .52, .86, z, z + .20, c, "laque", .015), bloc(x, x + .22, .52, .86, z + .48, z + .52, c, "laque", .012), bloc(x + .008, x + .212, .84, .86, z + .20, z + .48, (.70, .72, .74), "laque", 0)
        for _ in range(34):
            a, q = (x + r.uniform(.035, .185), r.uniform(.58, .80), z + .225 + r.uniform(0, .15)), r.choice(VIVES)
            objet(boule(.024, "laque"), a, q), T.tube([(a[0] + .0245 * math.cos(TAU * k / 14), a[1] + .0245 * math.sin(TAU * k / 14), a[2]) for k in range(15)], .0018, (.80, .79, .75), "laque", 5) if a[1] < .66 else None
        for e in (x + .004, x + .204):
            bloc(e, e + .012, .52, .535, z + .20, z + .48, INOX, "chrome", .002)
        T.rond(x + .11, .52, z + .125, [(.045, 0), (.045, .012), (.034, .020), (.001, .020)], INOX, "chrome", 28, math.pi / 2), bloc(x + .075, x + .145, .488, .502, z + .118, z + .132, INOX, "chrome", .004), bloc(x + .06, x + .16, .515, .525, z + .025, z + .070, NOIR, "laque", .006)

    def comptoir_boules(r, x0, p=None):
        for i in range(4):
            for j in range(2):
                capsules_(r, x0 + .04 + i * .235, j, r.choice([(.60, .06, .05), (.65, .63, .58), (.06, .28, .42), (.68, .45, .06), (.30, .08, .36)]))

    def manette_(x, y, z, c, e=1.0, tilt=1.1):
        """What one plays with: two handles, a cross, four buttons."""
        T = etals_table
        with T.groupe(x, y, z, tilt=tilt, e=e):
            objet(boule(.05, "laque"), (0, .045, 0), c, scale=(1.35, .72, .34))
            for s in (-1, 1):
                T.tube(T.courbe([(s * .045, .055, 0), (s * .070, .030, .002), (s * .078, -.020, 0)]), lambda t: .026 - .006 * t, c, "laque", 14), T.rond(s * .024, .024, .012, [(.012, 0), (.010, .012), (.013, .016), (.001, .018)], NOIR, n=18)
            bloc(-.062, -.034, .055, .062, .014, .021, NOIR, "laque", .001), bloc(-.052, -.044, .044, .073, .014, .021, NOIR, "laque", .001)
            for q in range(4):
                a = TAU * q / 4
                T.rond(.048 + .012 * math.cos(a), .058 + .012 * math.sin(a), .013, [(.0055, 0), (.005, .008), (.001, .009)], ((1, .15, .10), (.1, .9, .3), (.1, .5, 1), (1, .7, .1))[q], "lampe", 12)

    def etal_peluches(r, x0, p=None):
        """In the window: two rows of beasts to be won."""
        T, p = etals_table, p or BORNES
        bloc(x0 + .02, x0 + .98, .08, .60, .44, .50, p["bois"], "laque", .008), T.tube([(x0 + .02, .075, .47), (x0 + .98, .075, .47)], .007, p["lueur"], "neon"), bloc(x0 + .02, x0 + .98, .36, .60, .50, .68, p["bois"], "laque", .008)
        for q in range(5):
            peluche(r, x0 + .13 + q * .185, .24, .50, .78)
        for q in range(4):
            peluche(r, x0 + .18 + q * .215, .46, .68, 1.0 if q % 2 else 1.2)

    def etal_consoles(r, x0, p=None):
        """In the window: things to play with, a small cabinet, tokens in a heap."""
        T, p = etals_table, p or BORNES
        bloc(x0 + .02, x0 + .98, .08, .60, .44, .50, p["bois"], "laque", .008), T.tube([(x0 + .02, .075, .47), (x0 + .98, .075, .47)], .007, (.1, .75, 1), "neon")
        k, c = r.sample(range(5), 2), r.sample(VIVES, 5)
        for q, (x, e) in enumerate(((.24, 1.0), (.74, .80))):
            with T.groupe(x0 + x, .34, .50, e=e):
                bloc(-.17, .17, 0, .20, 0, .52, c[q], "laque", .014), bloc(-.145, .145, -.008, .002, .215, .425, NOIR, "laque", .010), ecran_(-.130, .130, -.014, .225, .415, JEUX[k[q]].__name__, JEUX[k[q]], 128, 104, 1.35), ecran_(-.155, .155, -.012, .440, .505, f"fronton{k[q]}", fronton_(k[q]), 96, 30, 1.4)
                with T.groupe(0, -.10, .13, tilt=.6):
                    bloc(-.17, .17, 0, .13, -.02, 0, NOIR, "laque", .006), T.tube([(-.09, .06, 0), (-.09, .06, .05)], .005, INOX, "chrome"), objet(boule(.017, "laque"), (-.09, .06, .06), (.65, .04, .03))
                    for a in range(4):
                        T.rond(.0 + a % 2 * .05 + .03, .035 + a // 2 * .05, 0, [(.016, 0), (.014, .010), (.001, .011)], VIVES[a], "lampe", 16)
        for q in range(3):
            manette_(x0 + .20 + q * .29, .17, .53, c[2 + q], 1.15)
        for _ in range(26):
            a, b = r.gauss(0, .05), r.uniform(0, 1)
            T.rond(x0 + .50 + a, .30 + r.uniform(-.04, .04), .50 + .05 * b * max(1 - abs(a) * 9, 0), [(.014, 0), (.014, .003), (.001, .003)], (.80, .52, .14), "chrome", 14, r.uniform(0, 1.2))

    def pendu_pixels(r, x0, p=None, k=None):
        """Figures of the old games, made of lit cubes, on their threads."""
        T, k = etals_table, r.randrange(3) if k is None else k
        COEUR, CHAT = ".rr.rr./rwrrrrr/rrrrrrr/.rrrrr./..rrr../...r...", "v.....v./vv...vv./vvvvvvv./vwkvwkv./vvvrvvv./.vvvvv.v/.vvvvv.v/.v.v.vv."
        cs = {"r": (.85, .05, .10), "w": (.90, .88, .84), "v": ((.05, .55, .75), (.80, .30, .04), (.62, .08, .42))[k], "k": (.03, .03, .06), "d": (.10, .70, .22), "e": (.85, .70, .06), "f": (.85, .08, .05)}
        for m, x, z, e in ((CHAT, .28, 2.86, .036), ((COEUR, ENNEMI, COEUR)[k], .75, 2.82, .036)):
            q = m.split("/")
            for j, l in enumerate(q):
                for i, b in enumerate(l):
                    if b in cs:
                        u, v = x0 + x + (i - len(l) / 2) * e, z + (len(q) / 2 - j) * e
                        bloc(u + .002, u + e - .002, .16, .16 + e, v + .002, v + e - .002, cs[b], "lampe", .003)
            for u in (-.06, .06):
                T.tube([(x0 + x + u, .18, z + .10), (x0 + x + u, .18, 3.2)], .0022, NOIR, "mat", 5)

    def jeux(r, plan):
        T = etals_table
        if plan == "fond":
            mur((.09, .05, .13))
            for i in range(5):
                borne_(r, i * .8 + .04, i)
            # The best scores in the middle, shapes of light about them.
            scores_(1.42, 2.58, 2.14, 3.08)
            for x in (.60, 3.40):
                for q in range(4):
                    T.tube([(x - .52 + q * .09, 1.36, 2.20 + q * .05), (x + .52 - q * .09, 1.36, 2.20 + q * .05), (x, 1.36, 2.78 - q * .10), (x - .52 + q * .09, 1.36, 2.20 + q * .05)], .008, ((1, .10, .45), (.05, .75, 1), (1, .55, .05), (.55, .15, 1))[q if x < 1 else 3 - q], "neon")
        elif plan == "milieu":
            T.vitrine(6, 1.1)
            # Two cranes: a heap of beasts behind glass, a claw on its cable.
            for x0, c, l1 in ((.06, (.50, .05, .26), (1, .15, .5)), (3.02, (.05, .22, .46), (.1, .75, 1))):
                x1 = x0 + .92
                bloc(x0, x1, .45, 1.05, .02, .72, c, "laque", .020), bloc(x0, x1, .43, 1.05, 1.66, 1.94, c, "laque", .025), bloc(x0 + .02, x1 - .02, 1.02, 1.05, .72, 1.66, tuple(k * .45 for k in c), "laque", 0)
                ecran_(x0 + .05, x1 - .05, .425, 1.70, 1.90, "fronton4" if x0 < 1 else "fronton0", fronton_(4 if x0 < 1 else 0), 96, 30, 1.4)
                for x in (x0 + .012, x1 - .012):
                    for y in (.46, 1.03):
                        T.tube([(x, y, .72), (x, y, 1.66)], .014, INOX, "chrome")
                    T.tube([(x, .440, .72), (x, .440, 1.66)], .007, l1, "neon")
                bloc(x0 + .04, x1 - .04, .50, .52, 1.640, 1.655, (1, .9, .8), "neon", 0), T.lueur((x0 + x1) / 2, .60, 1.55, (1, .85, .75), 2.5)
                if x0 > 1:
                    # (The second is full of balls and of small robots.)
                    for k in range(34):
                        c_ = r.choice(VIVES)
                        a, b, h = x0 + .10 + (k % 9) * .090 + .045 * (k // 9 % 2), .58 + .09 * (k // 9 % 3), .765 + .075 * (k // 9)
                        objet(boule(.05, "laque"), (min(a, x1 - .09), b, h), c_), T.tube([(min(a, x1 - .09) + .0505 * math.cos(TAU * q / 18), b + .0505 * math.sin(TAU * q / 18), h) for q in range(19)], .004, BLANC, "laque", 6)
                    for k in range(4):
                        sculpte("robot", x0 + .16 + k * .20, .52, .80 + .02 * (k % 2), .95, r.uniform(-.5, .5), c={"corps": VIVES[k * 2 % 8], "pieds": VIVES[k * 2 % 8]})
                for k in range(17 if x0 < 1 else 0):
                    peluche(r, x0 + .13 + (k % 6) * .132 + .06 * (k // 6 % 2) - .02 * (k // 12), .90 - .14 * (k // 6) + r.uniform(-.02, .02) if k // 6 < 2 else .60, .70 + .10 * (2 - k // 6) + r.uniform(0, .02), .62)
                x = x0 + .52
                T.tube([(x0 + .03, .74, 1.62), (x1 - .03, .74, 1.62)], .012, INOX, "chrome"), bloc(x - .05, x + .05, .70, .78, 1.57, 1.64, NOIR, "laque", .008), T.tube([(x, .74, 1.58), (x, .74, 1.42)], .005, NOIR), T.rond(x, .74, 1.36, [(.030, 0), (.038, .015), (.030, .055), (.010, .070)], INOX, "chrome", 28)
                for k in range(3):
                    a = TAU * k / 3 + .5
                    T.tube(T.courbe([(x + .025 * math.cos(a), .74 + .025 * math.sin(a), 1.37), (x + .085 * math.cos(a), .74 + .085 * math.sin(a), 1.32), (x + .075 * math.cos(a), .74 + .075 * math.sin(a), 1.25), (x + .030 * math.cos(a), .74 + .030 * math.sin(a), 1.22)]), .008, INOX, "chrome")
                bloc(x0 + .06, x0 + .40, .435, .452, .10, .44, (.02, .02, .024), "laque", .012), T.cadre(x0 + .05, x0 + .41, .09, .45, .447, INOX, .014)
                with T.groupe(x0 + .64, .36, .60, tilt=.5):
                    bloc(-.20, .20, 0, .14, -.03, 0, NOIR, "laque", .010), T.tube([(-.10, .07, 0), (-.10, .07, .07)], .007, INOX, "chrome"), objet(boule(.024, "laque"), (-.10, .07, .085), (.65, .04, .03)), T.rond(.06, .07, 0, [(.034, 0), (.034, .010), (.026, .018), (.001, .020)], (1, .35, .05), "lampe", 28)
                bloc(x0 + .54, x0 + .74, .437, .452, .18, .44, (.05, .052, .06), "metal", .008), bloc(x0 + .60, x0 + .608, .430, .438, .33, .39, INOX, "chrome", 0), bloc(x0 + .65, x0 + .69, .430, .438, .33, .37, (1, .35, .05), "neon", .002)
            for i in range(4):
                for j in range(2):
                    capsules_(r, 1.08 + i * .235, j, ((.60, .06, .05), (.65, .63, .58), (.06, .28, .42), (.68, .45, .06))[(i + j) % 4])
            T.personne(r, 2.46, .98, (.05, .055, .07), (.09, .15, .28), col="capuche", veste=(.42, .07, .20), long=.86, peau=(.55, .35, .25), poil=(.02, .22, .40), longs=True, chignon=True, coiffe="visiere", couvre=(.05, .05, .06), mains=((-.28, -.22, 1.10), (.24, -.22, 1.20, .12)), manches=.86, chaussures=(.68, .66, .61))
            with T.groupe(2.64, .70, 1.18):
                peluche(r, 0, 0, 0, .80, (.62, .50, .34), "ours")
            with T.groupe(2.20, .70, 1.11):
                T.rond(0, 0, 0, [(.045, 0), (.062, .11), (.066, .115), (.060, .115), (.001, .10)], (.70, .10, .08), n=28)
                for k in range(30):
                    a, q = r.uniform(0, TAU), r.uniform(0, .05)
                    objet(boule(.014, "mat"), (q * math.cos(a), q * math.sin(a), .115 + r.uniform(0, .035)), teinte(r, (.80, .70, .42), (.82, .78, .62)))
        else:
            T.vitrine(), etal_peluches(r, .04), etal_consoles(r, 2.96), pendu_pixels(r, .02, None, 0), pendu_pixels(r, 2.98, None, 1)

    def pub(r, plan):
        T = etals_table
        LABS[:] = ALCOOLS
        fl = lambda r_, h: bouteille(r_, h, True)
        VERT, ACAJOU, LAITON, CUIVRE = (.02, .07, .045), (.17, .055, .025), (.75, .52, .20), (.70, .26, .11)
        def chopine(x, y, z, e=1.0, c=CUIVRE):
            """A mug of copper, hoops and handle."""
            with T.groupe(x, y, z, e=e):
                T.rond(0, 0, 0, [(.040, 0), (.044, .006), (.040, .014), (.040, .095), (.044, .10), (.044, .112), (.038, .112), (.036, .02), (.001, .018)], c, "chrome", 32), T.tube([(.0415 * math.cos(TAU * k / 24), .0415 * math.sin(TAU * k / 24), .055) for k in range(25)], .003, LAITON, "chrome", 6)
                T.tube(T.courbe([(.040, 0, .092), (.072, 0, .094), (.078, 0, .055), (.064, 0, .026), (.040, 0, .022)]), .006, c, "chrome")
        def bouilloire(x, y, z, e=1.0):
            with T.groupe(x, y, z, e=e):
                T.rond(0, 0, 0, [(.085, 0), (.105, .02), (.108, .06), (.085, .115), (.050, .135), (.050, .142), (.044, .150), (.012, .160), (.010, .170), (.016, .180), (.001, .186)], CUIVRE, "chrome", 44), T.tube(T.courbe([(.095, 0, .05), (.150, 0, .075), (.165, 0, .135), (.190, 0, .145)]), lambda t: .020 - .010 * t, CUIVRE, "chrome", 16)
                T.tube(T.courbe([(-.075, 0, .125), (-.085, 0, .23), (0, 0, .275), (.085, 0, .23), (.075, 0, .125)]), .007, LAITON, "chrome")
        if plan == "fond":
            mur(VERT, "laque")
            for i in range(8):
                T.cadre(i * .5 + .03, i * .5 + .47, 2.62, 3.12, 1.42, ACAJOU, .035, "bois"), bloc(i * .5 + .09, i * .5 + .41, 1.385, 1.42, 2.68, 3.06, tuple(k * 1.25 for k in ACAJOU), "bois", .015)
            for i in range(4):
                if i in (1, 2):
                    # Behind the bar: mirrors, bottles, a cornice.
                    bloc(i + .03, i + .97, 1.36, 1.37, 1.0, 2.4, (.55, .50, .42), "chrome", 0)
                    for q in range(3):
                        z = 1.0 + q * .46
                        bloc(i, i + 1, 1.05, 1.36, z - .03, z, ACAJOU, "bois"), bloc(i + .04, i + .96, 1.06, 1.07, z + .40, z + .41, (1, .60, .26), "neon", 0), T.tube([(i + .05, 1.045, z + .035), (i + .95, 1.045, z + .035)], .004, LAITON, "chrome", 8)
                        rangee(r, i + .05, i + .96, 1.08, z, .40, [fl], 2)
                    for x in (i, i + .95):
                        bloc(x, x + .05, 1.02, 1.36, 0, 2.5, ACAJOU, "bois", .01), T.tube([(x + .025, 1.005, 1.0), (x + .025, 1.005, 2.42)], .012, tuple(k * 1.5 for k in ACAJOU), "bois")
                        if not 1.5 < x < 2.5:
                            objet(boule(.035, "chrome"), (x + .025, 1.0, 2.5), LAITON)
                else:
                    T.boiserie(i, i + 1, 0, 1.15, 3, ACAJOU, 1.38), bloc(i, i + 1, 1.30, 1.42, 1.15, 1.19, tuple(k * 1.3 for k in ACAJOU), "bois", .010)
            bloc(1, 3, 1.0, 1.4, 2.42, 2.56, ACAJOU, "bois", .03), bloc(1, 3, .92, 1.4, 0, .88, ACAJOU, "bois"), bloc(.98, 3.02, .88, 1.4, .88, .92, CUIVRE, "metal", .012), T.lettres("ALES  ·  STOUTS  ·  CIDERS", 2, .985, 2.49, .085, LAITON, "chrome", "georgiab", 0, .004)
            for k in range(6):
                bloc(1.03 + k * .325, 1.33 + k * .325, .905, .925, .08, .82, tuple(q * 1.3 for q in ACAJOU), "bois", .014)
            for i in range(4):
                chopine(1.16 + i * .15, .99, .92, 1.05), chopine(2.36 + i * .15, .99, .92, 1.05)
            bouilloire(2.0, 1.02, .92, 1.1)
            # The target: twenty beds, two rings, a bull; the numbers round it.
            X, Z, Y = .5, 1.80, 1.30
            T.rond(X, 1.38, Z, [(.34, 0), (.345, .02), (.33, .05), (.30, .06), (.001, .06)], (.03, .03, .032), "mat", 56, math.pi / 2)
            for a0, a1, cs in ((.018, .118, ((.03, .03, .03), (.62, .54, .38))), (.118, .134, ((.45, .025, .02), (.02, .22, .08))), (.134, .212, ((.03, .03, .03), (.62, .54, .38))), (.212, .228, ((.45, .025, .02), (.02, .22, .08)))):
                for c in (0, 1):
                    v, f = [], []
                    for k in range(c, 20, 2):
                        for q in range(5):
                            a = TAU * (k - .5 + q / 4) / 20
                            v += [(X + a0 * math.sin(a), Y + .016, Z + a0 * math.cos(a)), (X + a1 * math.sin(a), Y + .016, Z + a1 * math.cos(a))]
                        m = len(v) - 10
                        f += [(m + 2 * q, m + 2 * q + 1, m + 2 * q + 3, m + 2 * q + 2) for q in range(4)]
                    objet(maille(v, f, ["mat"]), (0, 0, 0), cs[c])
            for R in (.018, .118, .134, .212, .228):
                T.tube(T.cercle(X, Y + .014, Z, R, 0, 360, 48), .0013, INOX, "chrome", 5)
            for k in range(20):
                a = TAU * (k - .5) / 20
                T.tube([(X + .018 * math.sin(a), Y + .014, Z + .018 * math.cos(a)), (X + .228 * math.sin(a), Y + .014, Z + .228 * math.cos(a))], .0012, INOX, "chrome", 5)
                a = TAU * k / 20
                T.lettres(str((20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5)[k]), X + .266 * math.sin(a), Y + .014, Z + .266 * math.cos(a), .042, (.78, .76, .70), "mat", "ariblk", 0, .001)
            T.rond(X, Y + .018, Z, [(.018, 0), (.018, .004)], (.02, .22, .08), "mat", 24, math.pi / 2), T.rond(X, Y + .014, Z, [(.008, 0), (.008, .003)], (.45, .025, .02), "mat", 16, math.pi / 2)
            for u, v, c in ((.03, .125, (.55, .04, .03)), (-.05, .06, (.05, .12, .40)), (.10, -.04, (.55, .04, .03))):
                with T.groupe(X + u, Y + .01, Z + v, tilt=0, turn=.35):
                    T.tube([(0, 0, 0), (0, -.05, .004)], .0025, INOX, "chrome", 8), T.tube([(0, -.05, .004), (0, -.10, .008)], .0055, LAITON, "chrome", 10)
                    for k in range(3):
                        a = TAU * k / 3
                        objet(maille([(0, -.10, .008), (.026 * math.sin(a), -.125, .008 + .026 * math.cos(a)), (.026 * math.sin(a), -.155, .008 + .026 * math.cos(a)), (0, -.145, .008)], [(0, 1, 2, 3)], ["laque"]), (0, 0, 0), c)
            # Copper on the wall: pans for the bed, brasses of the horses; pictures in their frames.
            for x, z, w, h, k in ((3.06, 1.30, .40, .48, 7), (3.56, 1.28, .36, .36, 0), (3.60, 1.74, .34, .44, 1)):
                T.cadre(x, x + w, z, z + h, 1.40, LAITON, .028), ardoise(x + .03, w - .06, 1.36, z + .03, h - .06, k) if k == 7 else etals_gourmand.tableau(f"fournil{3 + k}.png", x + .03, x + w - .03, 1.36, z + .03, z + h - .03)
            for x, a in ((3.20, .20), (.13, 0)):
                if x > 1:
                    with T.groupe(x + .02, 1.36, 2.04, roll=0):
                        T.rond(0, 0, 0, [(.13, 0), (.135, .02), (.11, .035), (.10, .032), (.001, .040)], CUIVRE, "chrome", 44, math.pi / 2), T.tube(T.cercle(0, -.036, 0, .075, 0, 360, 36), .004, LAITON, "chrome"), T.tube([(0, -.01, .12), (0, -.01, .46)], .012, (.10, .045, .02), "bois")
                        for k in range(8):
                            objet(boule(.010, "chrome"), (.045 * math.cos(TAU * k / 8), -.040, .045 * math.sin(TAU * k / 8)), LAITON)
            bloc(.10, .16, 1.37, 1.39, 1.28, 2.30, (.05, .025, .015), "laque", .004), bloc(.86, .92, 1.37, 1.39, 1.28, 2.30, (.05, .025, .015), "laque", .004)
            for x in (.13, .89):
                for k in range(5):
                    T.rond(x, 1.37, 1.38 + k * .20, [(.042, 0), (.044, .006), (.030, .010), (.028, .004), (.001, .004)], LAITON, "chrome", 28, math.pi / 2)
                    T.prisme([(x + (.024 if q % 2 == 0 else .011) * math.sin(TAU * q / 10), 1.38 + k * .20 + (.024 if q % 2 == 0 else .011) * math.cos(TAU * q / 10)) for q in range(10)][::-1], 1.352, 1.360, LAITON, "chrome", .001)
            ardoise(.20, .60, 1.34, 2.22, .34, 9)
            # The barrel: staves, hoops, its tap.
            for k in range(26):
                a, b = TAU * k / 26, TAU * (k + .94) / 26
                q = lambda s, t: (lambda R, h: (3.5 + R * math.cos(a + (b - a) * s), 1.05 + R * .85 * math.sin(a + (b - a) * s), h))(.22 + .065 * math.sin(math.pi * t), .78 * t)
                objet(tole(1, 1, q, "bois", (3, 14)), (0, 0, 0), teinte(r, (.34, .17, .07)))
            for t in (.10, .28, .72, .90):
                R = .22 + .065 * math.sin(math.pi * t) + .003
                objet(tole(1, 1, lambda s, v: (3.5 + R * math.cos(TAU * s), 1.05 + R * .85 * math.sin(TAU * s), .78 * t + .035 * (v - .5)), "metal", (48, 2)), (0, 0, 0), (.30, .29, .28))
            T.rond(3.5, 1.05, .775, [(.215, 0), (.215, .01), (.001, .012)], (.30, .15, .06), "bois", 36), chopine(3.40, 1.0, .787), chopine(3.60, 1.02, .787, .95), T.tube([(3.5, .82, .30), (3.5, .74, .30)], .016, LAITON, "chrome"), T.tube([(3.5, .75, .30), (3.5, .75, .24)], .011, LAITON, "chrome"), T.tube([(3.47, .76, .335), (3.53, .76, .335)], .008, LAITON, "chrome")
            for x in (1.02, 2.98):
                T.globe(x, .86, 2.18, .075, (1, .62, .30), 1.02), T.lueur(x, .66, 2.12, (1, .60, .30), 4, .08)
            T.lueur(.5, .80, 2.35, (1, .70, .42), 4), T.lueur(3.5, .60, 1.95, (1, .65, .38), 4)
        elif plan == "milieu":
            T.vitrine(7, 1.1)
            comptoir(r, 0, 4, ACAJOU, h=1.10)
            T.boiserie(.02, 3.98, .16, 1.0, 9, ACAJOU, .50), bloc(0, 4, .43, 1.05, 1.075, 1.105, CUIVRE, "metal", .012), T.tube([(0, .432, 1.075), (4, .432, 1.075)], .016, CUIVRE, "chrome", 16)
            T.tube([(0, .38, .22), (4, .38, .22)], .024, LAITON, "chrome", 16)
            for x in (.1, 1.05, 2.0, 2.95, 3.9):
                T.tube([(x, .50, .20), (x, .38, .22)], .012, LAITON, "chrome"), T.rond(x, .358, .22, [(.034, 0), (.034, .01)], LAITON, "chrome", 20, math.pi / 2)
            # The pumps, their long handles.
            bloc(1.40, 2.22, .60, .72, 1.105, 1.20, tuple(k * 1.2 for k in ACAJOU), "bois", .012), bloc(1.38, 2.24, .59, .73, 1.20, 1.215, LAITON, "chrome", .004)
            for i in range(5):
                x = 1.49 + i * .16
                T.rond(x, .66, 1.215, [(.026, 0), (.022, .01), (.014, .03), (.014, .06)], LAITON, "chrome", 24)
                objet(tourne([(.012, 0), (.018, .05), (.030, .16), (.024, .26), (.010, .29)], ["laque"], 24), (x, .66, 1.27), ((.40, .03, .02), (.03, .10, .30), (.02, .02, .02), (.05, .22, .09), (.70, .65, .52))[i]), T.rond(x, .66, 1.265, [(.016, 0), (.018, .012), (.013, .02)], LAITON, "chrome", 20), T.rond(x, .66, 1.555, [(.012, 0), (.014, .012), (.001, .022)], LAITON, "chrome", 20)
                T.rond(x, .594, 1.160, [(.038, 0), (.038, .008), (.001, .010)], ((.40, .03, .02), (.03, .10, .30), (.70, .65, .52), (.05, .22, .09), (.60, .35, .05))[i], "laque", 28, math.pi / 2), T.tube(T.cercle(x, .584, 1.160, .037, 0, 360, 28), .003, LAITON, "chrome", 6)
                T.tube(T.courbe([(x, .60, 1.215), (x, .545, 1.235), (x, .530, 1.19)]), .008, LAITON, "chrome")
            T.personne(r, 2.68, 1.16, (.56, .54, .49), gilet=(.05, .10, .07), peau=(.60, .38, .28), poil=(.38, .10, .025), barbe=True, mains=((-.26, -.34, 1.22), (.24, -.32, 1.20)), manches=.50)
            T.personne(r, .84, 1.18, (.07, .16, .10), tablier=(.05, .045, .045), peau=(.62, .42, .32), poil=(.10, .04, .02), longs=True, chignon=True, mains=((-.24, -.34, 1.20), (.26, -.30, 1.30, .10)), manches=.55)
            chope(1.10, .86, 1.24, True, (.07, .025, .012)), chope(.58, .74, 1.105, True), chope(2.42, .76, 1.11, True), chopine(2.92, .78, 1.105)
            for i, x in enumerate((.22, .36, 1.24, 3.18, 3.34, 3.76)):
                chope(x, .60, 1.105, True, (.62, .27, .03) if i % 3 else (.07, .025, .012))
            T.rond(3.55, .66, 1.105, [(.07, 0), (.10, .012), (.001, .010)], (.75, .73, .67), n=32)
            for k in range(14):
                objet(boule(.016, "mat"), (3.55 + r.uniform(-.055, .055), .66 + r.uniform(-.03, .03), 1.125 + r.uniform(0, .02)), teinte(r, (.60, .36, .13)), None, r.uniform(0, 6), scale=(1.2, .8, .8))
            for i in range(6):
                x = .35 + .66 * i
                T.rond(x, .2, .73, [(.15, 0), (.172, .015), (.176, .045), (.155, .075), (.001, .085)], (.16, .035, .028), n=40), T.rond(x, .2, .715, [(.150, 0), (.162, .012), (.155, .022)], ACAJOU, "bois", 36)
                for k in range(18):
                    a = TAU * k / 18
                    objet(boule(.006, "chrome"), (x + .172 * math.cos(a), .2 + .172 * math.sin(a), .742), LAITON)
                for e in (-1, 1):
                    for y0, y1 in ((.10, .16), (.32, .24)):
                        T.tube(T.courbe([(x + e * .14, y0, 0), (x + e * .125, y0 + (y1 - y0) * .3, .20), (x + e * .10, y0 + (y1 - y0) * .7, .50), (x + e * .085, y1, .72)]), lambda t: .015 + .005 * math.sin(t * 12) ** 2, ACAJOU, "bois", 12)
                T.tube([(x + .130 * math.cos(TAU * k / 24), .21 + .115 * math.sin(TAU * k / 24), .24) for k in range(25)], .008, LAITON, "chrome")
        else:
            # Small panes in lead over the window, brass lamps, glasses at the sill.
            T.vitrine()
            for i in range(21):
                bloc(i * .2 - .006, i * .2 + .006, .05, .06, 2.60, 3.2, NOIR, "laque", 0)
            for j in range(1, 5):
                bloc(0, 4, .05, .06, 2.40 + j * .2 - .006, 2.40 + j * .2 + .006, NOIR, "laque", 0)
            for i in range(20):
                for j in range(1, 4):
                    if (i + j) % 5 == 0 or (i * 3 + j) % 11 == 0:
                        bloc(i * .2 + .006, i * .2 + .194, .055, .057, 2.406 + j * .2, 2.594 + j * .2, r.choice([(.45, .04, .02), (.05, .22, .10), (.62, .36, .05)]), "lampe", 0)
            for x in (1.0, 3.0, 3.65):
                T.tube([(x, .4, 2.50), (x, .4, 3.2)], .006, LAITON, "chrome"), T.rond(x, .4, 2.30, [(.17, 0), (.175, .010), (.160, .035), (.075, .135), (.035, .16), (.030, .20), (.012, .22)], CUIVRE, "chrome", 44), objet(boule(.05, "neon"), (x, .4, 2.32), (1, .62, .30)), T.lueur(x, .28, 2.22, (1, .62, .32), 4)
            for x0 in (.05,):
                g = x0 > 1
                bloc(x0, x0 + 1.25, .08, .5, .44, .5, ACAJOU, "bois", .008), T.tube([(x0, .075, .485), (x0 + 1.25, .075, .485)], .007, LAITON, "chrome")
                rangee(r, x0 + (.02 if not g else .62), x0 + (.62 if not g else 1.22), .26, .5, .34, [fl], 2)
                bouilloire(x0 + (.78 if not g else .20), .30, .50, 1.15)
                for q in range(3):
                    x = x0 + (.98 if not g else .40) + q * .115
                    chope(x, .24, .5, True, (.62, .27, .03) if q != 1 else (.07, .025, .012)) if q != 2 else chopine(x, .20, .5, 1.1)
                chopine(x0 + (.30 if not g else .86), .13, .5, 1.05), chope(x0 + (.12 if not g else 1.06), .14, .5, True)
            G = etals_gourmand
            G.pub_pintes(random.Random(2), 2.98, G.PALETTES["pub"]), G.tourte(r, 2.86, .32, .50, .12), chopine(2.80, .14, .5, 1.05), chopine(2.92, .14, .5, 1.05)
            bloc(2.70, 3.02, .08, .5, .44, .5, ACAJOU, "bois", .008)

    faire = [superette, burger_, composants, habits, protheses, boulangerie, jeux, pub]
    for plus in PLUS:
        faire += plus.modeler(dict(locals()))
    LUMIERES = [((.92, .97, 1), 1.0), ((1, .84, .64), .95), ((.62, .82, 1), .55), ((1, .86, .70), .8), ((.80, 1, .98), .95), ((1, .76, .50), .85), ((.85, .55, 1), .55), ((1, .62, .36), .55)] + [l for p in PLUS for l in p.LAMPES]
    for k in map(int, qui.split(",")):
        for p, (plan, (w, h, px, py)) in enumerate(PLANS.items()):
            vider()
            boules.clear()
            formes_.clear()
            sorte_lab.clear()
            LABS[:] = range(48, 64) if k in (2, 6) else range(40, 48) if k == 4 else range(40)
            sc = bpy.context.scene
            faire[k](random.Random(k * 31 + p * 7 + 5), plan)
            teinte_, fort = LUMIERES[k]
            # The lamps of its ceiling, a little of the street from before.
            for x, y, z, tx, e, c in ((1.0, .1, 3.15, 1.6, 40, teinte_), (3.0, .1, 3.15, 1.6, 40, teinte_), (2.0, -2.5, 2.4, 3.4, 60 if plan == "devant" else 34, teinte_)):
                l = bpy.data.lights.new("l", "AREA")
                l.shape, l.size, l.size_y, l.energy, l.color = "RECTANGLE", tx, .5, e * fort, c
                o = bpy.data.objects.new("l", l)
                o.location = (x, y, z)
                o.rotation_euler = (Vector((x, .9, 1.0)) - Vector((x, y, z))).to_track_quat("-Z", "Y").to_euler()
                o.visible_camera = False
                sc.collection.objects.link(o)
            monde = bpy.data.worlds.new("w")
            monde.use_nodes = True
            monde.node_tree.nodes["Background"].inputs[0].default_value = (*teinte_, 1)
            monde.node_tree.nodes["Background"].inputs[1].default_value = .12 * fort
            sc.world = monde
            cam = bpy.data.cameras.new("c")
            cam.type, cam.ortho_scale = "ORTHO", w
            # (A little from above, as one who stands sees shelves: their tops show.)
            o = bpy.data.objects.new("c", cam)
            o.location, o.rotation_euler = (w / 2, -4, h / 2), (math.pi / 2, 0, 0)
            sc.collection.objects.link(o)
            sc.camera = o
            q = sc.render
            q.engine, q.film_transparent = "CYCLES", plan != "fond"
            q.resolution_x, q.resolution_y = px, py
            # (The texels are not square: as wide as high in metres all the same.)
            q.pixel_aspect_x, q.pixel_aspect_y = 1.0, 1.0
            r_ = (h / py) / (w / px)
            if r_ >= 1:
                q.pixel_aspect_y = r_
            else:
                q.pixel_aspect_x = 1 / r_
            cam.sensor_fit = "HORIZONTAL"
            sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = int(grains), True, 6
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "OPTIX"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == "OPTIX"
            sc.cycles.device = "GPU"
            sc.view_settings.view_transform = "Standard"
            q.image_settings.file_format, q.image_settings.color_mode = "PNG", "RGBA"
            q.filepath = os.path.join(tmp, f"{METIERS[k]}-{plan}.png")
            bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    modeler() if "bpy" in sys.modules or "--background" in sys.argv else main()
