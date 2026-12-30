"""Quatre métiers de plus pour etals.py : le diner chromé, la pizzeria au feu de bois, la brasserie au comptoir de zinc, la fromagerie-boucherie.

The camera looks straight ahead: what lies flat is not seen, so dishes, pizzas and meats lean towards the street."""
import contextlib
import math
import random
import sys

METIERS = ["diner", "pizzeria", "brasserie", "cremerie"]
NOMS = [("#b5121b", "#fff1d6", "impact", "ROSIE'S DINER"), ("#0f5a34", "#fff3d9", "georgiaz", "Pizzeria Da Nonna"), ("#4a0f18", "#e9c46f", "georgiab", "BRASSERIE DU ZINC"), ("#f4efe2", "#a3161b", "georgiab", "FROMAGES & BOUCHERIE"),
        ("#0f6d73", "#ffe9c7", "ariblk", "MOONLIGHT DINER"), ("#a81a14", "#ffe08a", "impact", "FORNO A LEGNA"), ("#12301f", "#f0cf85", "georgiaz", "Café des Deux Quais"), ("#17324f", "#f6dfa4", "georgiab", "À LA BONNE MEULE")]
LAMPES = [((1, .90, .80), .95), ((1, .78, .54), .85), ((1, .80, .56), .85), ((1, .95, .88), 1.0)]


# ---------------------------------------------------------------- the small signs

def dessin_verre(d, x, y, e, c):
    """A milk-shake, `e` its height."""
    d.line((x + e * .10, y - e * .45, x + e * .24, y - e * 1.05), "#e23b3b", int(e * .05))
    d.polygon([(x - e * .22, y - e * .62), (x + e * .22, y - e * .62), (x + e * .13, y - e * .10), (x - e * .13, y - e * .10)], c)
    d.polygon([(x - e * .14, y - e * .58), (x - e * .08, y - e * .58), (x - e * .06, y - e * .14), (x - e * .10, y - e * .14)], "#ffffff")
    for a, b, q in ((-.13, -.66, .12), (.13, -.66, .12), (0, -.70, .15), (0, -.80, .10)):
        d.ellipse((x + (a - q) * e, y + (b - q) * e, x + (a + q) * e, y + (b + q) * e), "#fffaf0")
    d.ellipse((x - e * .055, y - e * .98, x + e * .055, y - e * .87), "#c4121c")
    d.rectangle((x - e * .03, y - e * .11, x + e * .03, y - e * .03), c), d.rounded_rectangle((x - e * .15, y - e * .04, x + e * .15, y), e * .02, c)


def dessin_pizza(d, x, y, R):
    d.ellipse((x - R, y - R, x + R, y + R), "#c98336"), d.ellipse((x - R * .86, y - R * .86, x + R * .86, y + R * .86), "#c4361c"), d.ellipse((x - R * .80, y - R * .80, x + R * .80, y + R * .80), "#f2c14e")
    for k in range(11):
        a, q = k * 2.4, R * .70 * ((k + .5) / 11) ** .5
        u, v = x + q * math.cos(a), y + q * math.sin(a)
        if k % 3:
            d.ellipse((u - R * .13, v - R * .13, u + R * .13, v + R * .13), "#a3221a", "#7d150f", 3)
        else:
            d.ellipse((u - R * .15, v - R * .07, u + R * .15, v + R * .07), "#2f7a35")
    for k in range(4):
        a = k * math.pi / 4 + .2
        d.line((x - R * math.cos(a), y - R * math.sin(a), x + R * math.cos(a), y + R * math.sin(a)), "#a8662a", 3)


def petit(im, d, k):
    from etals import police
    N = 512
    titre = lambda x, y, mot, c, nom, t: d.text((x, y), mot, c, police(nom, t), anchor="mm")
    def lignes(l, y, pas, nom, t, c, c2, x0=56):
        for i, (mot, prix) in enumerate(l):
            v = y + i * pas
            d.text((x0, v), mot, c, police(nom, t), anchor="lm"), d.text((N - x0, v), prix, c2, police(nom, t), anchor="rm")
            for q in range(int(x0 + d.textlength(mot, police(nom, t)) + 12), int(N - x0 - d.textlength(prix, police(nom, t)) - 12), 12):
                d.ellipse((q, v + t * .25, q + 3, v + t * .25 + 3), c2)
    if k == 0:
        im.paste("#b5121b", (0, 0, N, N)), d.ellipse((24, 24, 488, 488), "#fff1d6"), d.ellipse((40, 40, 472, 472), "#12777c")
        dessin_verre(d, 256, 352, 270, "#f4a3b4"), d.polygon([(0, 350), (512, 350), (480, 402), (512, 456), (0, 456), (32, 402)], "#b5121b"), titre(256, 402, "SHAKES", "#fff1d6", "impact", 92)
    elif k == 1:
        im.paste("#0f5a34", (0, 0, N, N)), d.rectangle((14, 14, 497, 497), None, "#fff3d9", 8), dessin_pizza(d, 256, 200, 155)
        titre(256, 425, "PIZZERIA", "#fff3d9", "georgiab", 82)
    elif k == 2:
        im.paste("#4a0f18", (0, 0, N, N)), d.ellipse((20, 50, 492, 462), "#e9c46f"), d.ellipse((32, 62, 480, 450), "#f6eedb"), d.ellipse((46, 76, 466, 436), None, "#4a0f18", 5)
        titre(256, 150, "CAFÉ", "#4a0f18", "georgiab", 92), titre(256, 370, "VINS", "#4a0f18", "georgiab", 66)
        d.chord((176, 160, 336, 330), 0, 180, "#4a0f18"), d.arc((310, 240, 370, 296), 270, 100, "#4a0f18", 10), d.rounded_rectangle((150, 322, 362, 332), 5, "#4a0f18")
        for q in (220, 256, 292):
            d.arc((q - 8, 200, q + 8, 222), 90, 270, "#8b5a3a", 4), d.arc((q - 8, 218, q + 8, 240), 270, 90, "#8b5a3a", 4)
    elif k == 3:
        im.paste("#f4efe2", (0, 0, N, N)), d.rectangle((14, 14, 497, 497), None, "#a3161b", 9)
        d.polygon([(90, 300), (400, 170), (430, 300)], "#f7cf5b"), d.polygon([(90, 300), (400, 170), (330, 130), (90, 270)], "#fbe7a6"), d.polygon([(90, 300), (430, 300), (430, 365), (90, 365)], "#eab33a")
        for x, y, R in ((170, 332, 18), (260, 325, 24), (350, 338, 16), (330, 250, 20), (395, 270, 12), (250, 278, 11)):
            d.ellipse((x - R, y - R * .8, x + R, y + R * .8), "#c98d22")
        titre(256, 82, "FROMAGES", "#a3161b", "georgiab", 72), titre(256, 435, "affinés ici", "#17324f", "georgiaz", 62)
    elif k == 4:
        im.paste("#fff1d6", (0, 0, N, N))
        for i in range(16):
            d.rectangle((i * 32, 0 if i % 2 else 16, i * 32 + 31, 15 if i % 2 else 31), "#17171a"), d.rectangle((i * 32, 480 if i % 2 else 496, i * 32 + 31, 495 if i % 2 else 511), "#17171a")
        titre(256, 84, "MILK-SHAKES", "#b5121b", "impact", 84)
        d.rectangle((0, 132, N, 300), "#12777c")
        for i, c in enumerate(("#f4a3b4", "#f7e3a8", "#8a5230", "#a8d8b0")):
            dessin_verre(d, 88 + i * 112, 292, 148, c)
        lignes([("Cherry pie", "5.50"), ("Pancakes", "7.00"), ("Bottomless coffee", "2.00")], 338, 48, "impact", 40, "#17171a", "#b5121b")
    elif k == 5:
        im.paste("#f6ead0", (0, 0, N, N)), d.rectangle((0, 0, 22, N), "#1f7a40"), d.rectangle((490, 0, N, N), "#b5231b")
        titre(256, 66, "LE PIZZE", "#b5231b", "georgiab", 74), dessin_pizza(d, 256, 212, 100)
        lignes([("Margherita", "9"), ("Diavola", "12"), ("Quattro formaggi", "13"), ("Calzone", "12")], 345, 42, "georgiab", 36, "#2a1a12", "#1f7a40", 50)
    elif k == 6:
        im.paste("#1a1f1d", (0, 0, N, N)), d.rectangle((0, 0, N - 1, N - 1), None, "#7a4c22", 24)
        titre(256, 84, "Le Midi", "#f6efdc", "georgiaz", 80), d.line((130, 134, 382, 134), "#f0c96a", 4)
        lignes([("Œuf mayo", "6"), ("Steak frites", "17"), ("Confit", "19"), ("Île flottante", "8"), ("Pichet rouge", "9")], 178, 60, "georgiai", 44, "#f6efdc", "#f0c96a")
    else:
        im.paste("#a3161b", (0, 0, N, N)), d.rectangle((16, 16, 495, 495), "#fbf6ea"), d.rectangle((16, 16, 495, 118), "#17324f")
        titre(256, 68, "AUJOURD'HUI", "#f6dfa4", "ariblk", 52)
        lignes([("Entrecôte", "32.00"), ("Saucisse", "14.50"), ("Jambon cru", "28.00"), ("Tomme", "21.00"), ("Bleu", "19.90")], 168, 66, "ariblk", 36, "#26201c", "#a3161b", 40)


# ---------------------------------------------------------------- in Blender

def modeler(o):
    # The tools of etals.modeler (boite, tourne, bloc, M...) become the names of this module.
    globals().update(o)
    return [diner, pizzeria, brasserie, cremerie]


LAITON, ZINC, ROUGE, ACAJOU, INOX = (.78, .53, .20), (.50, .52, .54), (.52, .018, .018), (.15, .045, .02), (.55, .56, .57)


@contextlib.contextmanager
def groupe(x, y, z, tilt=0.0, turn=0.0, e=1.0, roll=0.0):
    """What is made inside, around the origin, is then set there, leaning (`tilt`: towards the street)."""
    ici = bpy.context.scene.collection.objects
    n = len(ici)
    yield
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(roll, 4, "Z") @ Matrix.Scale(e, 4)
    for p in list(ici)[n:]:
        p.matrix_basis = m @ p.matrix_basis


def habille(ob, m):
    ob.data.materials[0] = m
    return ob


def veine(nom, autre, ech, a, b, rough=.45, relief=0.0, etire=(1, 1, 1)):
    """The colour of the object, veined with another one."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = matiere(nom, rough)
    t = m.node_tree
    s = t.nodes["Principled BSDF"]
    co, place, n, w, mix = [t.nodes.new("ShaderNode" + q) for q in ("TexCoord", "Mapping", "TexNoise", "MapRange", "Mix")]
    info = [q for q in t.nodes if q.type == "OBJECT_INFO"][0]
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = ech, 5
    place.inputs["Scale"].default_value = etire
    w.inputs["From Min"].default_value, w.inputs["From Max"].default_value = a, b
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (*autre, 1)
    mul = t.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 40
    for p, q in ((co.outputs["Object"], place.inputs[0]), (place.outputs[0], n.inputs["Vector"]), (info.outputs["Random"], mul.inputs[0]), (mul.outputs[0], n.inputs["W"]), (n.outputs[0], w.inputs["Value"]),
                 (w.outputs[0], mix.inputs[0]), (info.outputs["Color"], mix.inputs[6]), (mix.outputs[2], s.inputs["Base Color"])):
        t.links.new(p, q)
    if relief:
        bu = t.nodes.new("ShaderNodeBump")
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = relief, .01
        t.links.new(n.outputs[0], bu.inputs["Height"]), t.links.new(bu.outputs[0], s.inputs["Normal"])
    return m


def damier(nom, autre, ech, rough=.6):
    """Squares, of the colour of the object and of another: along x, y, z so many to the metre."""
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = matiere(nom, rough)
    t = m.node_tree
    co, place, n = [t.nodes.new("ShaderNode" + q) for q in ("TexCoord", "Mapping", "TexChecker")]
    place.inputs["Scale"].default_value, place.inputs["Location"].default_value = ech, (.5, .5, .5)
    n.inputs["Scale"].default_value, n.inputs["Color2"].default_value = 1, (*autre, 1)
    t.links.new(co.outputs["Object"], place.inputs[0]), t.links.new(place.outputs[0], n.inputs[0])
    t.links.new([q for q in t.nodes if q.type == "OBJECT_INFO"][0].outputs["Color"], n.inputs["Color1"])
    t.links.new(n.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def cristal():
    """Clear glass that lets the mask through: `verre` would be opaque."""
    m = bpy.data.materials.get("cristal")
    if m:
        return m
    m = matiere("cristal")
    t = m.node_tree
    f, a, b, x, c = [t.nodes.new("ShaderNode" + q) for q in ("LayerWeight", "BsdfTransparent", "BsdfGlossy", "MixShader", "MapRange")]
    f.inputs[0].default_value = .35
    a.inputs[0].default_value, b.inputs["Roughness"].default_value = (.94, .97, .97, 1), .05
    c.inputs["To Min"].default_value, c.inputs["To Max"].default_value = .07, .85
    t.links.new(f.outputs["Facing"], c.inputs["Value"]), t.links.new(c.outputs[0], x.inputs[0]), t.links.new(a.outputs[0], x.inputs[1]), t.links.new(b.outputs[0], x.inputs[2])
    t.links.new(x.outputs[0], [q for q in t.nodes if q.type == "OUTPUT_MATERIAL"][0].inputs[0])
    return m


def clair_(c, k):
    return tuple(min(q * k, 1) for q in c)


def peau_vive():
    """Skin: the colour of the object by that of its points, some light in its flesh."""
    m = bpy.data.materials.get("peau_vive")
    if not m:
        m = matiere("peau_vive", .46)
        t = m.node_tree
        b, info = t.nodes["Principled BSDF"], [q for q in t.nodes if q.type == "OBJECT_INFO"][0]
        a, x = t.nodes.new("ShaderNodeVertexColor"), t.nodes.new("ShaderNodeMix")
        a.layer_name, x.data_type, x.blend_type = "teint", "RGBA", "MULTIPLY"
        x.inputs["Factor"].default_value = 1
        t.links.new(info.outputs["Color"], x.inputs[6]), t.links.new(a.outputs[0], x.inputs[7]), t.links.new(x.outputs[2], b.inputs["Base Color"])
        b.inputs["Subsurface Weight"].default_value, b.inputs["Subsurface Radius"].default_value, b.inputs["Subsurface Scale"].default_value = .10, (.8, .3, .2), .02
    return m


def tube_neon():
    """Light in a tube: less of it than `neon`, which would burn to white and lose its colour."""
    return matiere("tube_neon", brille=1.7)


def assombrir(z, k, *veines):
    """What hangs right under the lamps of the ceiling is darker of itself, else it would burn."""
    for ob in bpy.context.scene.collection.objects:
        if ob.type in ("MESH", "FONT") and ob.location.z + (ob.data.vertices[0].co.z if ob.type == "MESH" and ob.location.length == 0 else 0) > z:
            ob.color = (*[q * k for q in ob.color[:3]], 1)
    for nom in veines:
        q = [n for n in bpy.data.materials[nom].node_tree.nodes if n.type == "MIX"][0].inputs[7]
        q.default_value = (*[v * k for v in q.default_value[:3]], 1)


def courbe(pts, n=8):
    """A smooth line through these points."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    r = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in (i / n for i in range(n))]
    return r + [p[-2]]


def cercle(x, y, z, R, a0=0.0, a1=360.0, n=40, haut=None):
    return [(x + R * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y, z + (haut or R) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def tube(pts, R, c, mat="laque", n=10):
    """A round bar along these points; R: its radius, or a function of 0 to 1."""
    p = [Vector(q) for q in pts]
    v, m, nrm = [], len(p), None
    for i, q in enumerate(p):
        t = (p[min(i + 1, m - 1)] - p[max(i - 1, 0)]).normalized()
        nrm = nrm or t.orthogonal()
        nrm = (nrm - t * nrm.dot(t)).normalized()
        b, e = t.cross(nrm), R(i / (m - 1)) if callable(R) else R
        v += [q + (nrm * math.cos(TAU * k / n) + b * math.sin(TAU * k / n)) * e for k in range(n)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]
    ob = objet(maille(v, f + [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))], ["laque" if mat == "neon" else mat], None, None, True), (0, 0, 0), c)
    return habille(ob, tube_neon()) if mat == "neon" else ob


def prisme(contour, y0, y1, c, mat="laque", rond=.008):
    """An outline (x, z), counterclockwise, as thick as y0 to y1, its front edge planed."""
    import bmesh
    n = len(contour)
    bm = bmesh.new()
    a, b = [bm.verts.new((x, y0, z)) for x, z in contour], [bm.verts.new((x, y1, z)) for x, z in contour]
    av = bm.faces.new(a)
    for i in range(n):
        bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
    if rond:
        bmesh.ops.bevel(bm, geom=list(av.edges), offset=rond, segments=2, profile=.5, affect="EDGES")
    me = bpy.data.meshes.new("p")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(M(mat))
    return objet(me, (0, 0, 0), c)


def arche(x, z, w, h, n=28):
    """The outline of an opening, round at the top, on its foot."""
    R = w / 2
    return [(x - R, z), (x + R, z)] + [(q[0], q[2]) for q in cercle(x, 0, z + h - R, R, 0, 180, n)]


def lettres(mot, x, y, z, h, c, mat="neon", nom="impact", trait=0.0, ep=.008):
    """Words in relief; with `trait`, only their outline, in tubes this thick."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.font, cu.size = mot, bpy.data.fonts.load(f"C:/Windows/Fonts/{nom}.ttf", check_existing=True), h
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    if trait:
        cu.fill_mode, cu.bevel_depth = "NONE", trait
    else:
        cu.extrude, cu.bevel_depth = ep, .0015
    cu.materials.append(tube_neon() if mat == "neon" else M(mat))
    ob = bpy.data.objects.new("t", cu)
    ob.location, ob.rotation_euler, ob.color = (x, y, z), (math.pi / 2, 0, 0), (*c, 1)
    bpy.context.scene.collection.objects.link(ob)


def lueur(x, y, z, c, e, R=.05):
    l = bpy.data.lights.new("p", "POINT")
    l.color, l.energy, l.shadow_soft_size = c, e, R
    ob = bpy.data.objects.new("p", l)
    ob.location, ob.visible_camera = (x, y, z), False
    bpy.context.scene.collection.objects.link(ob)


def rond(x, y, z, prof, c, mat="laque", n=32, tilt=0.0, plat=1.0):
    return objet(tourne(prof, [mat], n, None, plat), (x, y, z), c, tilt=tilt)


def carreaux(x0, x1, z0, z1, w, h, couleur, y=1.40, decale=False, mat="laque"):
    """A wall in tiles, their joints seen; `couleur(i, j)`."""
    me = boite(w - .006, .02, h - .006, mat, .004)
    for j in range(round((z1 - z0) / h)):
        d = w / 2 if decale and j % 2 else 0
        for i in range(-(d > 0), round((x1 - x0) / w)):
            x = x0 + (i + .5) * w + d
            if x0 - .01 <= x - w / 2 and x + w / 2 <= x1 + .01:
                objet(me, (x, y, z0 + j * h), couleur(i, j))
            else:
                a, b = max(x - w / 2, x0) + .003, min(x + w / 2, x1) - .003
                bloc(a, b, y, y + .02, z0 + j * h, z0 + (j + 1) * h - .006, couleur(i, j), mat, .004)


def personne(r, x, y, haut, bas=(.03, .032, .04), tablier=None, gilet=None, coiffe=None, peau=(.55, .34, .24), poil=(.03, .018, .012), mains=((-.27, -.26, 1.04), (.27, -.26, 1.04)), manches=.55, chignon=False, turn=0.0, moustache=False, rayures=False,
             z=0.0, veste=None, long=.72, jupe=None, col=None, echarpe=None, mannequin=False, barbe=False, longs=False, lunettes=False, visiere=None, chaussures=(.025, .026, .03), couvre=None):
    """Someone at work: shoulders, a face, sleeves turned up, hands where they are wanted (from their feet; a fourth number throws the elbow out).
    `veste`: a jacket over it, down to `long`; `col`: "roule" or "capuche"; `mannequin`: no face; `couvre`: the colour of the hat."""
    prof = [(.40, .185, .125), (.84, .178, .120), (1.02, .152, .105), (1.20, .176, .122), (1.34, .194, .118), (1.41, .180, .100), (1.445, .142, .086), (1.47, .092, .072), (1.49, .062, .060)]
    if chignon:
        prof = [(h, a * .90, b * .95) for h, a, b in prof]
    g = r.uniform(0, 9)
    def taille(h):
        for (h0, a0, b0), (h1, a1, b1) in zip(prof, prof[1:]):
            if h <= h1:
                t = max((h - h0) / (h1 - h0), 0)
                t = t * t * (3 - 2 * t)
                return a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
        return prof[-1][1:]
    def peau_de(a, h, e=0.0):
        A, B = taille(h)
        pli = 1 + .020 * math.sin(a * 5 + g + h * 9) * math.sin(h * 14 + g) + .012 * math.sin(a * 11 + h * 30)
        return ((A * pli + e) * math.cos(a), (B * pli + e) * math.sin(a), h)
    with groupe(x, y, z, turn=turn):
        for e in (-1, 1):
            tube(courbe([(e * .085, .01, .88), (e * .095, -.01, .5), (e * .10, .01, .06)]), lambda t: .092 - .034 * t, bas, "tissu", 18)
            objet(boite(.098, .29, .028, "mat", .012), (e * .10, -.19, 0), (.60, .58, .53) if sum(chaussures) > .12 else NOIR), objet(boule(.05, "laque"), (e * .10, -.105, .045), chaussures, scale=(.94, 1.68, .86)), objet(boule(.05, "laque"), (e * .10, .005, .065), chaussures, scale=(.88, 1.25, 1.25))
            for q in range(3):
                tube([(e * .10 - .024, -.095 - q * .024, .0885 - q * .006), (e * .10 + .024, -.105 - q * .024, .0865 - q * .006)], .0042, (.62, .60, .55), "mat", 6)
        objet(tole(1, 1, lambda s, t: peau_de(TAU * s, .80 + .685 * t), "tissu", (64, 40)), (0, 0, 0), haut)
        if gilet:
            for e in (-1, 1):
                objet(tole(1, 1, lambda s, t: peau_de(-math.pi / 2 + e * (.04 + .40 * max(t - .45, 0) + s * (1.25 - .40 * max(t - .45, 0))), .84 + .60 * t, .007), "tissu", (18, 24)), (0, 0, 0), gilet)
            for q in range(4):
                objet(boule(.008, "laque"), (.014, -.128, .92 + q * .07), LAITON)
        if jupe:
            ourlet, plis = .50, r.uniform(0, 9)
            def fx(s, t):
                a, h = TAU * s, ourlet + (.99 - ourlet) * t
                A, B = taille(max(h, .86))
                k = (1 - t) * (.075 + .022 * math.sin(a * 12 + plis) + .012 * math.sin(a * 5))
                return ((A + .008 + k) * math.cos(a), (B + .008 + k) * math.sin(a), h)
            objet(tole(1, 1, fx, "tissu", (140, 20)), (0, 0, 0), jupe), tube([peau_de(TAU * q / 40, .985, .012) for q in range(41)], .012, NOIR, "laque", 8)
        if veste:
            fente = lambda h: .045 + .52 * min(max((h - 1.10) / .34, 0), 1)
            for e in (-1, 1):
                def pan(s, t):
                    h = long + (1.468 - long) * t
                    q = fente(h)
                    return peau_de(-math.pi / 2 + e * (q + s * (math.pi - q)), h, .013 + .050 * max(1.0 - h, 0) + .010 * math.sin(s * 14 + g) * max(1.05 - h, 0) * 2)
                objet(tole(1, 1, pan, "tissu", (48, 40)), (0, 0, 0), veste)
                clair = tuple(min(k * 1.35 + .012, 1) for k in veste)
                if col != "capuche":
                    revers = lambda s, t: peau_de(-math.pi / 2 + e * (fente(1.09 + .365 * t) - .02 + s * .46 * (math.sin(math.pi * min(t * .80 + .06, 1)) ** .8 if t < .66 else .62 - .25 * (t - .66))), 1.09 + .365 * t, .021 + .010 * math.sin(math.pi * s))
                    objet(tole(1, 1, revers, "tissu", (8, 24)), (0, 0, 0), clair)
                tube([peau_de(-math.pi / 2 + e * fente(long + (1.40 - long) * k / 14), long + (1.40 - long) * k / 14, .016 + .050 * max(1.0 - long - (1.40 - long) * k / 14, 0)) for k in range(15)], .0045, clair, "tissu", 6)
                poche = .90 if long < .88 else .97
                objet(tole(1, 1, lambda s, t: peau_de(-math.pi / 2 + e * (.62 + .52 * s), poche + .034 * t + .010 * s, .020 + .050 * max(1.0 - poche, 0)), "tissu", (8, 3)), (0, 0, 0), clair)
                tube(courbe([(e * .070, .045, 1.490), (e * .082, -.020, 1.478), (e * .066, -.072, 1.455)]), .014, clair, "tissu", 10)
            for q in range(2 if long > .6 else 4):
                objet(boule(.010, "laque"), peau_de(-math.pi / 2 + .12, 1.06 - q * .10, .020 + .050 * max(q * .10 - .06, 0)), NOIR, scale=(1, .5, 1))
        if tablier:
            fx = lambda s, t: peau_de(-math.pi / 2 + (s - .5) * (2.5 if t < .62 else 2.5 - 1.25 * min((t - .62) / .10, 1)), .45 + .89 * t, .014 + .006 * math.sin(s * 22 + g) * (1 - t))
            ob = objet(tole(1, 1, fx, "tissu", (48, 40)), (0, 0, 0), tablier)
            if rayures:
                habille(ob, damier("rayures", (.72, .71, .68), (34, 0, 0), .9))
            for e in (-1, 1):
                tube([peau_de(-math.pi / 2 + e * .58, 1.33, .012), peau_de(-math.pi / 2 + e * .68, 1.39, .012), peau_de(-math.pi / 2 + e * .95, 1.44, .012), peau_de(-math.pi / 2 + e * 1.4, 1.465, .012)], .009, tablier, "tissu", 8)
            tube([peau_de(-math.pi / 2 + q / 10, .97, .018) for q in range(-15, 16)], .009, tuple(k * .7 for k in tablier), "tissu", 8)
        if col:
            grosseur, nb, z0 = (.030, 1, 1.462) if col == "capuche" else (.013, 4, 1.462)
            for q in range(nb):
                tube([((.074 + (.018 if col == "capuche" else 0)) * math.cos(TAU * k / 28), (.070 + (.026 if col == "capuche" else 0)) * math.sin(TAU * k / 28) + .008, z0 + q * .017 + (.016 * math.sin(TAU * k / 28) if col == "capuche" else 0)) for k in range(29)], grosseur, haut, "tissu", 12)
            if col == "capuche":
                for e in (-1, 1):
                    tube(courbe([(e * .040, -.088, 1.445), (e * .046, -.128, 1.38), (e * .042, -.140, 1.27)]), .0045, (.62, .60, .55), "mat", 6)
        if echarpe:
            for q in range(3):
                tube([((.082 + .008 * math.sin(k * .9 + q)) * math.cos(TAU * k / 28), (.080 + .008 * math.sin(k * .7)) * math.sin(TAU * k / 28) + .004, 1.455 + q * .022 + .010 * math.sin(TAU * k / 28 + q)) for k in range(29)], .019, tuple(k * (.85 + .15 * (q % 2)) for k in echarpe), "tissu", 12)
            objet(tole(1, 1, lambda s, t: (-.045 + .085 * (s - .5) - .02 * t + .006 * math.sin(t * 9), -.150 - .012 * math.cos(s * 9) - .012 * math.sin(math.pi * t), 1.02 + .45 * t), "tissu", (14, 20)), (0, 0, 0), echarpe)
            for q in range(9):
                tube([(-.085 + q * .010, -.156, 1.025), (-.087 + q * .0105, -.158, .985)], .0028, echarpe, "tissu", 5)
        for e in (-1, 1) if not col else ():
            tube(courbe([(e * .056, .04, 1.500), (e * .070, -.030, 1.486), (e * .046, -.088, 1.458), (e * .010, -.112, 1.418)]), lambda t: .013 + .004 * t, tuple(min(k * 1.15, 1) for k in haut), "tissu", 10)
        # Neck, head: a jaw, ears, a nose, brows.
        ici = bpy.context.scene.collection.objects
        debut = len(ici)
        rond(0, .008, 1.44, [(.056, 0), (.050, .05), (.050, .13)], peau, "peau", 20)
        # (Its own chance: that of the shop must not move.)
        rg, homme = random.Random(g), not (chignon or longs)
        jeune, joue, nez_, machoire = rg.random(), rg.uniform(.8, 1.25), rg.uniform(.85, 1.2), (1.03 if homme else .95) * rg.uniform(.97, 1.03)
        def bosse(x, z, u, v, a, b):
            return math.exp(-((x - u) / a) ** 2 / 2 - ((z - v) / b) ** 2 / 2)
        def relief(x, z):
            """How far the face stands out from the egg: brow, sockets, nose, cheeks, lips, chin (from the middle of the head)."""
            x = abs(x)
            q = min(max((.016 - z) / .034, 0), 1)
            nez = (.005 + .019 * q ** 1.3) * nez_ * math.exp(-(x / (.0060 + .0045 * q)) ** 2 / 2) * (1 if z > -.018 else math.exp(-((z + .018) / .0052) ** 2 / 2)) * (1 if z < .016 else math.exp(-((z - .016) / .012) ** 2 / 2))
            d = nez + .0085 * nez_ * bosse(x, z, .0115, -.0185, .0050, .0055) - .0100 * bosse(x, z, .030, .010, .0145, .0095) + (.0055 if homme else .0025) * bosse(x, z, .027, .030, .020, .0065) + .0060 * joue * bosse(x, z, .042, -.018, .017, .015)
            return d + .0058 * bosse(x, z, 0, -.0450, .015, .0042) + .0068 * bosse(x, z, 0, -.0545, .013, .0045) - .0050 * bosse(x, z, 0, -.0660, .017, .0050) + .0085 * bosse(x, z, 0, -.0880, .015, .011)
        def oeuf(a, b):
            c, h = math.cos(b), math.sin(b)
            m = 1 - .26 * max(-h, 0) ** 1.5
            large = 1 + (machoire - 1) * max(-h, 0) ** .5 * 1.4 - .05 * bosse(0, h, 0, .25, 1, .22) * abs(math.cos(a)) ** 4
            return (.078 * c * m * large * math.cos(a), .097 * c * (m if math.sin(a) > 0 else 1 - .10 * max(-h, 0)) * math.sin(a) - .012 * max(-h, 0), .122 * h)
        def tete(s, t):
            # (More of its points before than behind.)
            a, b = TAU * s - .60 * math.cos(TAU * s), math.pi * (t - .5)
            x, y, z = oeuf(a, b)
            return (x, y - (0 if mannequin else relief(x, z) * min(max(-math.sin(a) * 1.6, 0), 1)), 1.635 + z)
        def face(x, z, d=0.0):
            """That point of the skin, seen from before, `d` out of it."""
            b = math.asin(max(min(z / .122, 1), -1))
            bord = abs(oeuf(0, b)[0]) or 1e-6
            a = -math.acos(max(min(x / bord, 1), -1))
            return (x, oeuf(a, b)[1] - relief(x, z) - d, 1.635 + z)
        crane_ = objet(tole(1, 1, tete, "peau", (32, 24) if mannequin else (112, 120)), (0, 0, 0), peau)
        if not mannequin:
            # The skin: redder on the cheeks, the nose, the ears, darker round the eyes and where a beard was shaved.
            habille(crane_, peau_vive())
            teint = crane_.data.color_attributes.new("teint", "FLOAT_COLOR", "POINT")
            for p, v in zip(teint.data, crane_.data.vertices):
                x, z = abs(v.co.x), v.co.z - 1.635
                rouge = (.9 * bosse(x, z, .043, -.022, .015, .014) + .7 * bosse(x, z, 0, -.018, .011, .010)) if v.co.y < 0 else 0
                sombre = (.34 * bosse(x, z, .029, .012, .014, .011) + .30 * bosse(x, z, .007, -.0275, .006, .0022) + (.24 if homme and jeune < .7 else 0) * bosse(x, z, 0, -.075, .050, .026)) if v.co.y < 0 else 0
                p.color = (1 - sombre * .85, 1 - .30 * rouge - sombre, 1 - .34 * rouge - sombre * .95, 1)
            iris = rg.choice([(.10, .045, .018), (.07, .035, .015), (.09, .17, .24), (.10, .16, .07)] if sum(peau) > 1.05 else [(.06, .028, .012), (.035, .016, .008)])
            fard = tuple(min(k * q, 1) for k, q in zip(peau, (.92, .50, .48) if homme else (1.0, .30, .30)))
            for e in (-1, 1):
                # An ear: its rim, its hollow, its lobe.
                objet(boule(.02), (e * .078, .008, 1.628), clair_(peau, .82), scale=(.32, .70, 1.25))
                tube(courbe([(e * .077, -.008, 1.612), (e * .084, -.003, 1.606), (e * .087, .012, 1.622), (e * .090, .020, 1.646), (e * .087, .010, 1.662), (e * .080, -.006, 1.655)], 6), .0048, clair_(peau, 1.02), "peau", 8)
                # An eye: its white, the iris, a glint, lids that close on it, lashes.
                X, Z = e * .0295, .0105
                y0 = face(X, Z)[1]
                objet(boule(.02), (X, y0 + .0070, 1.635 + Z), (.70, .67, .63), scale=(.76, .62, .70))
                for R, c, d in ((.0076, clair_(iris, .40), .0), (.0065, clair_(iris, 1.25), .0006), (.0034, (.006, .005, .005), .0012)):
                    rond(X - e * .0006, y0 - .0052 - d, 1.635 + Z + .0002, [(R, 0), (R * .96, .0008), (.0005, .0012)], c, "laque", 20, math.pi / 2)
                objet(boule(.01, "lampe"), (X - .0022, y0 - .0078, 1.635 + Z + .0028), (1, 1, 1), scale=.12)
                def paupiere(haut_):
                    def fx(s, t):
                        u = (2 * s - 1)
                        q = (1 - u * u) ** .5 if abs(u) < 1 else 0
                        x = X + u * .0166
                        bord = (.0078 * q if haut_ else -.0058 * q) - .0012 * u * e * -1
                        z = Z + bord + (.0085 if haut_ else -.0065) * t
                        b = face(x, z, .0004)[1]
                        return (x, b + (y0 - .0062 * q ** 1.2 - b) * (1 - t) ** 1.4 * (q > 0) - .0006, 1.635 + z)
                    return fx
                for h_ in (True, False):
                    objet(tole(1, 1, paupiere(h_), "peau", (18, 6)), (0, 0, 0), clair_(peau, .80 if h_ else .88))
                f = paupiere(True)
                tube([(lambda p: (p[0], p[1] - .0010, p[2]))(f(k / 14, 0)) for k in range(15)], lambda t: .0009 + (.0013 if homme else .0021) * math.sin(math.pi * min(t * .75 + .15, 1) if e > 0 else math.pi * min((1 - t) * .75 + .15, 1)), (.012, .008, .006), "mat", 6)
                # Brows: hairs side by side.
                for k in range(11):
                    t = k / 10
                    x = e * (.0125 + .034 * t)
                    z = .0275 + .0075 * math.sin(math.pi * (.12 + .66 * t)) - .002 * t
                    p, q = face(x, z - .0022, .0008), face(x + e * .0065, z + .0024 - .0035 * t, .0014)
                    tube([p, q], lambda v: (.0021 if homme else .0014) * (1 - .55 * v) * (1 - .4 * t), poil, "mat", 5)
            # Lips: a bow above, fuller below; the line between them.
            L = .0215 if homme else .0205
            arc = lambda u: (1 - u * u) ** .7
            for z0_, z1_ in ((lambda u: -.0497 + .0012 * u * u, lambda u: -.0497 + .0012 * u * u + (.0064 if homme else .0080) * arc(u) * (1 - .22 * math.exp(-(u / .16) ** 2))), (lambda u: -.0503 + .0012 * u * u - (.0070 if homme else .0088) * arc(u), lambda u: -.0503 + .0012 * u * u)):
                objet(tole(1, 1, lambda s, t: face(L * (2 * s - 1), z0_(2 * s - 1) + (z1_(2 * s - 1) - z0_(2 * s - 1)) * t, .0010 * math.sin(math.pi * t) ** .5 + .0003), "laque", (24, 6)), (0, 0, 0), fard)
            tube([face(L * 1.06 * (k / 8 - 1), -.0500 + .0026 * (k / 8 - 1) ** 2, .0008) for k in range(17)], .0009, clair_(fard, .28), "mat", 5)
            if moustache or barbe:
                for e in (-1, 1):
                    for k in range(13):
                        t = k / 12
                        p = face(e * (.002 + .024 * t), -.0345 - .004 * t, .0020)
                        q = face(e * (.008 + .034 * t), -.0425 - (.004 if barbe else -.002) * t, .0055 - .002 * t)
                        tube(courbe([p, face(e * (.005 + .030 * t), -.0385 - .003 * t, .0065), q], 4), lambda v: .0030 * (1 - .7 * v), clair_(poil, rg.uniform(.8, 1.35)), "mat", 6)
        # Hair: a cap that follows the skull, then locks laid on it from the brow to the nape.
        court = homme and jeune < .30
        def lisiere(a):
            """How low it comes, all round."""
            avant = max(-math.sin(a), 0)
            tempe = math.exp(-((abs(math.cos(a)) - .93) / .10) ** 2) * (1 if math.sin(a) < 0 else 0)
            return (-.62 if chignon else -.20) - .40 * max(math.sin(a), 0) + (1.30 if chignon else 1.02) * min(avant * 1.5, 1) ** 2 - (.10 if homme else .1) * tempe + (.16 * (1 - min(abs(math.sin(a)) * 2, 1)) if homme else 0) + .05 * math.sin(a * 7 + g)
        def cheveux(s, t):
            a = TAU * s
            b = math.pi / 2 + (lisiere(a) - math.pi / 2) * (1 - t)
            e = 1.035 + .055 * min(t * 5, 1) * (.5 if court else 1) + .012 * math.sin(a * 22 + t * 5)
            return (.078 * e * math.cos(b) * math.cos(a), .097 * e * math.cos(b) * math.sin(a), 1.637 + .122 * e * math.sin(b))
        if not mannequin:
            objet(tole(1, 1, cheveux, "mat", (90, 16)), (0, 0, 0), poil)
            if coiffe in (None, "calot"):
                raie = rg.choice((-1, 1)) * rg.uniform(.012, .030) if not chignon else 0
                haut_ = .010 if chignon else (.004 if court else rg.uniform(.012, .022))
                boucle_ = homme and jeune > .72
                for k in range(0 if boucle_ else 74):
                    # (Each: a start along the brow, an end behind, a rise between.)
                    u = (k + .5) / 74 * 2 - 1
                    a = -math.pi / 2 + u * 1.75
                    b = lisiere(a) + .10
                    p = Vector((.080 * math.cos(b) * math.cos(a), .100 * math.cos(b) * math.sin(a), .125 * math.sin(b)))
                    cote = 1 if p.x > raie else -1
                    fin = Vector((0, .085, .062)) if chignon else Vector((cote * rg.uniform(.050, .082), rg.uniform(.02, .07), rg.uniform(.02, .07)))
                    m = (p + fin) / 2
                    m = m / math.sqrt((m.x / .083) ** 2 + (m.y / .102) ** 2 + (m.z / .127) ** 2) * (1 + haut_ / .1 * (.75 + .5 * rg.random()) * max(m.normalized().z, .15))
                    f = lambda v, h: v / math.sqrt((v.x / .080) ** 2 + (v.y / .099) ** 2 + (v.z / .1245) ** 2) * (1 + h)
                    tube([w + Vector((0, 0, 1.637)) for w in courbe([p, f(p.lerp(m, .45), .04 + haut_ * 4 * (.5 if chignon else 1)), m, f(m.lerp(fin, .55), .05), f(fin, .01)], 5)], lambda t: (.0062 if court else .0072) * math.sin(math.pi * min(.16 + t * .74, 1)) ** .7, clair_(poil, rg.uniform(.75, 1.45)), "mat", 7)
                if boucle_:
                    for k in range(150):
                        a, b = rg.uniform(0, TAU), 0
                        b = lisiere(a) + .06 + (math.pi / 2 - lisiere(a)) * rg.random() ** 1.3
                        objet(boule(.02, "mat"), (.086 * math.cos(b) * math.cos(a), .105 * math.cos(b) * math.sin(a), 1.640 + .132 * math.sin(b)), clair_(poil, rg.uniform(.7, 1.5)), scale=(rg.uniform(.55, .85),) * 3)
        if longs:
            objet(tole(1, 1, lambda s, t: ((.088 + .014 * (1 - t) ** 2 + .004 * math.sin(s * 40)) * math.cos(-.30 + s * (math.pi + .60)), (.100 + .012 * (1 - t) + .004 * math.sin(s * 40)) * math.sin(-.30 + s * (math.pi + .60)), 1.405 + .27 * t + .012 * math.sin(s * 23) * (1 - t)), "mat", (90, 12)), (0, 0, 0), poil)
            for e in (-1, 1):
                for q in range(6):
                    d = q * .016
                    tube(courbe([(e * (.070 + d * .10), -.040 + d * .9, 1.715), (e * .083, -.050 + d, 1.665), (e * (.086 + .003 * (q % 2)), -.050 + d, 1.590), (e * (.080 + .006 * (q % 3)), -.056 + d, 1.520), (e * (.090 + .005 * (q % 2)), -.066 + d, 1.462 - .008 * (q % 3))]), lambda t: .0125 * min(.35 + t * 4, 1) * (1 - t ** 6) + .0008, tuple(k * (.88 + .10 * (q % 3)) for k in poil), "mat", 10)
        if barbe:
            def poils(s, t):
                a, b = -math.pi / 2 + (s - .5) * 2.9, -1.35 + (1.02 + .32 * abs(2 * s - 1) ** 3) * t
                c, h = math.cos(b), math.sin(b)
                m = (1 - .26 * max(-h, 0) ** 1.5) * (1.09 + .018 * math.sin(s * 60) * math.sin(t * 9))
                return (.078 * c * m * math.cos(a), .099 * c * (1.09 - .04 * max(-h, 0)) * math.sin(a) - .012 * max(-h, 0), 1.628 + .132 * h)
            objet(tole(1, 1, poils, "mat", (60, 14)), (0, 0, 0), poil)
            for k in range(70):
                u, v = rg.uniform(.06, .94), rg.uniform(.25, .92)
                p, q = Vector(poils(u, v)), Vector(poils(u + (u - .5) * -.05, v - .22))
                tube([p, (p + q) / 2 + Vector((0, -.003, 0)), q + Vector((0, -.002, -.004))], lambda t: .0042 * math.sin(math.pi * (.15 + .75 * t)), clair_(poil, rg.uniform(.75, 1.5)), "mat", 5)
        if lunettes:
            for e in (-1, 1):
                tube([(e * .032 + .021 * math.cos(TAU * k / 20), -.106 + .006 * abs(math.cos(TAU * k / 20)), 1.647 + .018 * math.sin(TAU * k / 20)) for k in range(21)], .0028, NOIR, "laque", 6), tube([(e * .053, -.099, 1.650), (e * .080, 0, 1.650)], .0026, NOIR, "laque", 6)
            tube([(-.012, -.108, 1.650), (0, -.110, 1.653), (.012, -.108, 1.650)], .0026, NOIR, "laque", 6)
        if visiere:
            for q, h, c, m_ in ((1.12, .024, NOIR, "laque"), (1.15, .010, visiere, None)):
                ob = objet(tole(1, 1, lambda s, t: (.082 * q * math.cos(-math.pi + math.pi * s), .100 * q * math.sin(-math.pi + math.pi * s), 1.650 + h * (2 * t - 1)), m_ or "laque", (30, 4)), (0, 0, 0), c)
                if not m_:
                    habille(ob, tube_neon())
        if chignon and not longs and not mannequin:
            objet(boule(.05, "mat"), (0, .06, 1.775), poil, scale=(1.05, 1, .85))
        if coiffe == "calot":
            # A paper cap, folded, a red line round it.
            for z0, h, c in ((1.700, .060, (.75, .74, .70)), (1.712, .012, ROUGE)):
                objet(tole(1, 1, lambda s, t: ((.088 + .001 * (h < .02)) * math.cos(TAU * s) * (1 - .12 * (z0 - 1.70 + h * t) / .06), (.112 + .001 * (h < .02)) * math.sin(TAU * s), z0 + h * t + .022 * abs(math.cos(TAU * s)) * -1 + .02), "mat", (40, 4)), (0, 0, 0), c)
        elif coiffe == "toque":
            rond(0, .005, 1.700, [(.090, 0), (.092, .045), (.098, .050), (.112, .085), (.104, .118), (.06, .135), (.001, .138)], (.76, .75, .71), "tissu", 28)
        elif coiffe == "casquette":
            rond(0, .01, 1.695, [(.093, 0), (.095, .03), (.112, .055), (.098, .082), (.04, .094), (.001, .095)], (.06, .07, .10), "tissu", 28), objet(boule(.09, "tissu"), (0, -.075, 1.703), (.05, .06, .085), scale=(.85, .7, .10))
        elif coiffe == "visiere":
            c = couvre or ROUGE
            rond(0, .006, 1.690, [(.091, 0), (.094, .02), (.092, .055), (.072, .088), (.035, .104), (.001, .107)], c, "tissu", 32), objet(boule(.09, "tissu"), (0, -.090, 1.700), tuple(k * .8 for k in c), scale=(.86, .88, .085)), objet(boule(.012, "tissu"), (0, .006, 1.797), c)
            rond(0, -.100, 1.735, [(.026, 0), (.026, .006), (.001, .008)], (.76, .60, .16), "laque", 24, math.pi / 2)
        elif coiffe == "bonnet":
            c = couvre or (.45, .20, .05)
            objet(tole(1, 1, lambda s, t: ((.092 + .0035 * math.cos(s * TAU * 26)) * (1 - max(t - .35, 0) ** 2 * 2.2) ** .5 * math.cos(TAU * s), (.108 + .0035 * math.cos(s * TAU * 26)) * (1 - max(t - .35, 0) ** 2 * 2.2) ** .5 * math.sin(TAU * s) + .006, 1.690 + .115 * t), "tissu", (156, 14)), (0, 0, 0), c)
            tube([(.097 * math.cos(TAU * k / 30), .112 * math.sin(TAU * k / 30) + .006, 1.700) for k in range(31)], .016, tuple(k * 1.2 for k in c), "tissu", 12), objet(boule(.024, "tissu"), (0, .006, 1.800), tuple(k * 1.3 for k in c))
        elif coiffe == "feutre":
            c = couvre or (.10, .085, .07)
            objet(tole(1, 1, lambda s, t: ((.088 + .085 * t) * math.cos(TAU * s), (.105 + .085 * t) * math.sin(TAU * s), 1.712 + .030 * t * abs(math.cos(TAU * s)) ** 2 - .016 * t * max(-math.sin(TAU * s), 0)), "tissu", (48, 8)), (0, 0, 0), c)
            objet(tole(1, 1, lambda s, t: ((.090 - .016 * t) * math.cos(TAU * s) * (1 if t < .92 else .55), (.108 - .016 * t) * math.sin(TAU * s) * (1 if t < .92 else .55), 1.708 + .105 * t - .020 * t * abs(math.sin(TAU * s)) ** 3), "tissu", (48, 14)), (0, 0, 0), c)
            objet(tole(1, 1, lambda s, t: (.0915 * math.cos(TAU * s), .1095 * math.sin(TAU * s), 1.714 + .024 * t), "laque", (48, 3)), (0, 0, 0), NOIR)
        # (The head sits lower on the neck, and is a little larger than life.)
        m = Matrix.Translation((0, 0, 1.46)) @ Matrix.Scale(1.10, 4) @ Matrix.Translation((0, 0, -1.488))
        for q in list(ici)[debut:]:
            q.matrix_basis = m @ q.matrix_basis
        # Arms.
        for e, q in zip((-1, 1), mains):
            ep, ma = Vector((e * .168, .005, 1.385)), Vector(q[:3])
            co = (ep + ma) / 2 + Vector((e * (q[3] if len(q) > 3 else .055), .07, -.09))
            manche = veste or haut
            ligne = courbe([ep, co, ma], 14)
            k = max(int(len(ligne) * manches), 4)
            tube(ligne, lambda t: .043 - .016 * t, peau, "peau", 16)
            tube(ligne[:k], lambda t: .053 - .006 * t + .0025 * math.sin(t * 40), manche, "tissu", 18), objet(boule(.055, "tissu"), ep, manche, scale=(1, 1, .92))
            tube(ligne[k - 2:k + 1], .051, tuple(min(j * 1.12, 1) for j in manche), "tissu", 18)
            s = (ma - ligne[-3]).normalized()
            # A hand: palm, four fingers bent at each joint, a thumb.
            lat = s.cross(Vector((0, -.35, 1))).normalized() * (1 if s.cross(Vector((0, -.35, 1))).x > 0 else -1)
            dos = lat.cross(s).normalized()
            dos = dos if dos.z > 0 else -dos
            paume = objet(tole(1, 1, lambda u, v: tuple(ma + s * (-.012 + .072 * v) + (lat * (.021 + .010 * math.sin(math.pi * min(v * .8, 1))) * math.cos(TAU * u) + dos * .0135 * math.sin(TAU * u)) * (1 - abs(2 * v - 1) ** 5) ** .5), "peau", (20, 12)), (0, 0, 0), peau)
            for j in range(4):
                d, L_ = (j - 1.5) * .0145, (.052, .060, .057, .045)[j if e < 0 else 3 - j]
                a = ma + s * (.050 - .003 * abs(j - 1.5)) + lat * d
                p = [a, a + s * L_ * .42 + dos * .004 + lat * d * .12, a + s * L_ * .74 - dos * L_ * .20 + lat * d * .16, a + s * L_ * .84 - dos * L_ * .50 + lat * d * .16]
                tube(courbe(p, 5), lambda t: .0084 - .0022 * t + .0007 * math.sin(t * 13), clair_(peau, 1.0 - .05 * (j % 2)), "peau", 10), objet(boule(.0062), p[-1], peau)
            b = ma + s * .008 - lat * e * .024
            tube(courbe([b, b + s * .024 - lat * e * .016, b + s * .050 - lat * e * .012 - dos * .010], 5), lambda t: .0108 - .0030 * t, peau, "peau", 10), objet(boule(.0078), b + s * .050 - lat * e * .012 - dos * .010, peau)


# ---- What is eaten and drunk.

def gite(r, x, y, z, R, ouvert=False):
    """A pizza lying on its foot: a rim that has risen and burnt here and there, cheese, slices, leaves."""
    g = r.uniform(0, 9)
    with groupe(x, y, z, roll=0, turn=r.uniform(0, 6)):
        def bord(s, t):
            a, b = TAU * s, TAU * t
            e = R * (.115 + .022 * math.sin(a * 5 + g) + .014 * math.sin(a * 13 + g * 2))
            return ((R * .90 + e * math.cos(b)) * math.cos(a), (R * .90 + e * math.cos(b)) * math.sin(a), e * .85 * math.sin(b) + R * .09)
        habille(objet(tole(1, 1, bord, "mat", (64, 14)), (0, 0, 0), (.62, .33, .10)), veine("croute", (.10, .035, .012), 16, .54, .72, .7, .3))
        habille(rond(0, 0, 0, [(R * .9, 0), (R * .9, R * .08), (R * .5, R * .10), (.001, R * .10)], (.80, .42, .09), n=48), veine("garniture", (.50, .045, .015), 17, .46, .60, .28, .8))
        genre = r.randrange(4)
        def semer(n, q, f):
            pts = []
            for _ in range(400):
                a, d = r.uniform(0, TAU), R * .74 * r.random() ** .5
                p = (d * math.cos(a), d * math.sin(a))
                if all((p[0] - u) ** 2 + (p[1] - v) ** 2 > q * q for u, v in pts):
                    pts.append(p), f(*p)
                if len(pts) >= n:
                    break
        if genre in (0, 3):
            me = tourne([(R * .15, 0), (R * .16, R * .02), (R * .14, R * .035), (.001, R * .025)], ["laque"], 20)
            semer(13, R * .31, lambda u, v: habille(objet(me, (u, v, R * .10), teinte(r, (.45, .035, .018))), veine("salami", (.70, .42, .30), 90, .60, .68, .35)))
        else:
            semer(8, R * .36, lambda u, v: objet(boule(.03, "laque"), (u, v, R * .11), (.86, .80, .66), None, r.uniform(0, 3), scale=(R * r.uniform(4, 6), R * 4, R * 1.1)))
        if genre in (2, 3):
            me = tourne([(R * .055, 0), (R * .058, R * .03), (R * .030, R * .04), (R * .028, R * .02)], ["laque"], 16)
            semer(11, R * .24, lambda u, v: objet(me, (u, v, R * .12), (.018, .015, .02)))
        if genre == 1:
            semer(9, R * .3, lambda u, v: objet(boule(.03, "laque"), (u, v, R * .13), (.55, .03, .015), scale=(R * 2.6, R * 2.6, R * 1.6)))
        semer(7 if genre else 4, R * .34, lambda u, v: objet(boule(.03, "laque"), (u, v, R * .145), teinte(r, (.05, .22, .035)), None, r.uniform(0, 6), scale=(R * 5, R * 2.4, R * .7)))


def shake(r, x, y, z, e=1.0, c=None):
    c = c or r.choice([(.80, .30, .36), (.78, .62, .30), (.20, .085, .04), (.30, .62, .42), (.72, .14, .16)])
    with groupe(x, y, z, e=e, turn=r.uniform(0, 6)):
        rond(0, 0, 0, [(.040, 0), (.040, .006), (.012, .014), (.012, .030), (.026, .045), (.038, .15), (.046, .185), (.046, .19), (.001, .19)], c, n=36)
        for k in range(12):
            tube([(.0265 * math.cos(TAU * k / 12), .0265 * math.sin(TAU * k / 12), .046), (.0385 * math.cos(TAU * k / 12), .0385 * math.sin(TAU * k / 12), .15)], .0022, tuple(min(q * 1.5 + .08, 1) for q in c), "laque", 6)
        rond(0, 0, .186, [(.049, 0), (.050, .004), (.047, .007)], (.8, .8, .78), "chrome")
        def creme(s, t):
            a = TAU * s
            q = .047 * (1 - t) ** .75 * (1 + .16 * math.cos(6 * a + t * 9))
            return (q * math.cos(a), q * math.sin(a), .190 + .062 * t)
        objet(tole(1, 1, creme, "laque", (48, 18)), (0, 0, 0), (.82, .78, .70))
        objet(boule(.012, "laque"), (0, 0, .258), (.55, .01, .015)), tube(courbe([(0, 0, .268), (.004, 0, .285), (.014, 0, .297)], 4), .0014, (.10, .16, .03), "laque", 6)
        for k in range(8):
            a, b = [Vector((.018, 0, .20)).lerp(Vector((.058, 0, .335)), q / 8) for q in (k, k + 1)]
            tube([a, b], .0048, (.75, .73, .70) if k % 2 else (.60, .02, .02), "laque", 10)


def gateau(r, x, y, z, R=.12, h=.11):
    """A cake in layers, its icing run down the side, cream and cherries."""
    g, i = r.choice([((.14, .045, .02), (.76, .66, .50)), ((.60, .045, .04), (.80, .76, .68)), ((.62, .36, .12), (.78, .66, .42))])
    for k in range(5):
        q, e = R * (1 if k % 2 == 0 else .975), h / 5
        rond(x, y, z + e * k, [(q * .985, 0), (q, e * .2), (q, e * .8), (q * .985, e)], (g, i)[k % 2], "mat", 48)
    rond(x, y, z + h - .004, [(R * 1.02, 0), (R * 1.03, .006), (R, .013), (.001, .014)], g, n=48)
    for k in range(20):
        a, q = TAU * k / 20, h * r.uniform(.16, .48)
        tube([(x + R * 1.012 * math.cos(a), y + R * 1.012 * math.sin(a), z + h + .002 - q * t / 5) for t in range(6)], lambda t: R * (.050 + .022 * t ** 3), g, "laque", 10), objet(boule(.02, "laque"), (x + R * 1.012 * math.cos(a), y + R * 1.012 * math.sin(a), z + h + .002 - q), g, scale=R * 3.6)
    for k in range(10):
        a = TAU * (k + .5) / 10
        rond(x + R * .80 * math.cos(a), y + R * .80 * math.sin(a), z + h + .008, [(.017, 0), (.019, .006), (.011, .016), (.001, .020)], i, n=14), objet(boule(.010, "laque"), (x + R * .80 * math.cos(a), y + R * .80 * math.sin(a), z + h + .032), (.55, .015, .02))


def presentoir(r, x, y, z, quoi, R=.15, h=.12, cloche=True):
    """A stand of chrome, a cake or a tart, its bell of glass."""
    rond(x, y, z, [(R * .55, 0), (R * .5, .010), (.016, .022), (.013, h - .02), (.03, h - .008), (R, h - .006), (R * 1.02, h), (R, h + .006), (.001, h + .004)], INOX, "chrome", 40)
    if quoi == "tarte":
        with groupe(x, y, z + h + .012, tilt=.30):
            tarte(r, 0, 0, 0, R * .86)
            for k in range(4):
                for e in (0, 1):
                    q = (k - 1.5) * R * .36
                    L = (max((R * .80) ** 2 - q * q, 0)) ** .5
                    a, b = ((q, -L, .036), (q, L, .036)) if e else ((-L, q, .034), (L, q, .034))
                    tube([a, b], .008, (.62, .36, .13), "mat", 6)
    else:
        gateau(r, x, y, z + h + .005, R * .80, .115)
    if cloche:
        habille(rond(x, y, z + h + .004, [(R * .95, 0), (R * .95, .10), (R * .86, .155), (R * .58, .195), (R * .20, .212), (.001, .214)], BLANC, n=44), cristal())
        objet(boule(.016, "chrome"), (x, y, z + h + .235), INOX)


def tasse(x, y, z, e=1.0, c=(.74, .72, .67), cafe=True, turn=0.0):
    with groupe(x, y, z, e=e, turn=turn):
        rond(0, 0, 0, [(.035, 0), (.045, .004), (.068, .012), (.069, .015), (.001, .008)], c), rond(0, 0, .010, [(.020, 0), (.024, .004), (.037, .030), (.040, .058), (.038, .058), (.034, .050), (.001, .050)], c)
        tube(courbe([(.037, 0, .055), (.060, 0, .058), (.060, 0, .034), (.034, 0, .028)], 6), .0045, c, "laque", 8), rond(0, 0, .0605, [(.040, 0), (.0405, .002), (.039, .003)], (.35, .02, .02))


def carafe(x, y, z, c, e=1.0, plein=.6):
    with groupe(x, y, z, e=e):
        habille(rond(0, 0, 0, [(.045, 0), (.056, .02), (.058, .07), (.044, .13), (.022, .18), (.020, .22), (.032, .255)], BLANC), cristal())
        rond(0, 0, .004, [(.042, 0), (.053, .018), (.055, .066), (.044, .12), (.001, .121)] if plein > .5 else [(.042, 0), (.053, .018), (.054, .05), (.001, .051)], c)


def ballon(x, y, z, c=(.20, .005, .012), e=1.0):
    """A glass on its foot, some wine in it."""
    with groupe(x, y, z, e=e):
        habille(rond(0, 0, 0, [(.034, 0), (.030, .004), (.005, .010), (.004, .075), (.018, .085), (.038, .110), (.041, .135), (.034, .170)], BLANC), cristal())
        if c:
            rond(0, 0, .084, [(.010, 0), (.030, .018), (.0375, .038), (.001, .039)], c)


def fiasque(r, x, y, z, e=1.0, bougie=False):
    """A round bottle in its straw; a candle has run down it."""
    with groupe(x, y, z, e=e, turn=r.uniform(-.4, .4)):
        n = 11
        habille(rond(0, 0, 0, [(.050, 0)] + [(.066 * math.sin(math.pi * (.22 + .56 * k / n)) ** .8 + (.0025 if k % 2 else 0), .006 + .125 * k / n) for k in range(n + 1)], (.62, .40, .14), "mat"), damier("paille", (.36, .20, .055), (90, 90, 0), .8))
        rond(0, 0, .128, [(.048, 0), (.040, .025), (.018, .065), (.014, .13), (.017, .132), (.017, .146), (.013, .148)], (.03, .10, .03), "verre")
        tube(courbe([(-.055, 0, .10), (-.075, 0, .16), (-.03, 0, .225), (-.016, 0, .235)], 6), .004, (.60, .38, .13), "mat", 6)
        if bougie:
            rond(0, 0, .274, [(.012, 0), (.011, .08), (.004, .083)], (.78, .70, .52), "laque", 16)
            for k in range(7):
                a = TAU * k / 7
                tube(courbe([(.012 * math.cos(a), .012 * math.sin(a), .285), (.019 * math.cos(a), .019 * math.sin(a), .262), (.021 * math.cos(a), .021 * math.sin(a), .25 - .05 * r.random())], 4), .005, (.78, .70, .52), "laque", 8)
            objet(boule(.010, "neon"), (0, 0, .374), (1, .55, .15), scale=(.6, .6, 1.7))
        else:
            rond(0, 0, .275, [(.012, 0), (.012, .016), (.010, .018)], (.45, .27, .12), "mat", 14)


def ficelle(x, y, z0, z1):
    tube([(x, y, z0), (x, y, z1)], .0028, (.60, .50, .34), "mat", 6)


def saucisson(r, x, y, z, L, R, c=None, corde=.10):
    """It hangs from z: skin white with bloom, string round it."""
    c = c or teinte(r, (.36, .10, .07), (.52, .36, .28), (.42, .16, .08))
    g, k = r.uniform(0, 9), max(3, round(L / .055))
    b = r.uniform(-.012, .012)
    ficelle(x, y, z - corde, z)
    def fx(s, t):
        q = R * (1 - abs(2 * t - 1) ** 5) ** .5 * (1 - .10 * abs(math.cos(math.pi * t * k)) ** 14) * (1 + .03 * math.sin(TAU * s * 3 + g + t * 6))
        return (q * math.cos(TAU * s) + b * math.sin(math.pi * t), q * math.sin(TAU * s), -L + L * t)
    with groupe(x, y, z - corde, roll=r.uniform(0, 6)):
        habille(objet(tole(1, 1, fx, "mat", (24, 48)), (0, 0, 0), c), veine("fleur", (.70, .60, .50), 34, .52, .76, .6, .5))
        for q in range(1, k):
            v, u = -L * q / k, R * .93
            tube([(b * math.sin(math.pi * q / k) + u * math.cos(TAU * j / 18), u * math.sin(TAU * j / 18), v) for j in range(19)], .0022, (.68, .58, .40), "mat", 6)
        tube([(R * .3 * math.cos(1), 0, -L), (0, 0, -L - .03)], .003, (.62, .52, .36), "mat", 6)


def jambon(r, x, y, z, L=.62, corde=.10, cuit=False):
    """A whole ham by its foot: rind, a face of lean and fat towards the street."""
    prof = [(0, .001), (.03, .055), (.10, .098), (.24, .125), (.40, .118), (.55, .085), (.70, .050), (.84, .034), (.93, .036), (1, .020)]
    def rayon(t):
        for (a, u), (b, v) in zip(prof, prof[1:]):
            if t <= b:
                q = (t - a) / (b - a)
                return u + (v - u) * q * q * (3 - 2 * q)
        return .02
    ficelle(x, y, z - corde - .03 * L, z)
    e, g = L / .62, r.uniform(0, 9)
    with groupe(x, y, z - corde - L, turn=r.uniform(-.35, .35)):
        fx = lambda s, t: ((rayon(t) * e * (1.05 + .03 * math.sin(TAU * s * 2 + g))) * math.cos(TAU * s) - .05 * e * math.sin(math.pi * t) + .03 * e, rayon(t) * e * .72 * math.sin(TAU * s), L * t)
        habille(objet(tole(1, 1, fx, "laque", (32, 40)), (0, 0, 0), teinte(r, (.46, .19, .06), (.38, .13, .045))), veine("couenne", (.72, .48, .24), 11, .46, .70, .42, .5))
        # (The face, a leaf of fat round it.)
        for q, c, m in ((1.0, (.80, .62, .42), None), (.86, (.42, .055, .04), veine("maigre", (.80, .56, .44), 26, .56, .66, .3, .2, (1, 1, .35)))):
            ob = objet(boule(.1, "laque"), (.028 * e, -.080 * e - .004 * (q < 1), L * .25), c, tilt=.10, scale=(.98 * e * q, .16 * e, 1.30 * e * q))
            if m:
                me = ob.data = ob.data.copy()
                me.materials[0] = m
        objet(boule(.02, "mat"), (.045 * e, -.100 * e, L * .30), (.78, .70, .56), scale=(.8, .4, .9))
        tube([(.03 * e * 1, 0, L * .97), (.03 * e, 0, L + .02)], .014 * e, (.76, .68, .54), "mat", 12)
        for q in (.90, .915):
            tube([(rayon(q) * 1.1 * e * math.cos(TAU * j / 16) - .05 * e * math.sin(math.pi * q) + .03 * e, rayon(q) * .85 * e * math.sin(TAU * j / 16), L * q) for j in range(17)], .004, (.65, .55, .38), "mat", 6)


def ail(r, x, y, z, n=9):
    """A plait of garlic."""
    ficelle(x, y, z - .05, z)
    for e in (-1, 0, 1):
        tube([(x + .014 * math.sin(k * .9 + e * 2.1), y + .010 * math.cos(k * .9 + e * 2.1), z - .04 - k * .02) for k in range(int(n * .058 / .02) + 5)], .009, (.60, .48, .28), "mat", 8)
    for k in range(n * 2):
        a, h = r.uniform(-.2, .2) + (k % 3 - 1) * 1.0, z - .16 - k * .029
        with groupe(x + .043 * math.sin(a), y - .04 * math.cos(a), h, turn=r.uniform(0, 6), tilt=r.uniform(-.4, .4)):
            objet(tole(1, 1, lambda s, t: ((.034 * math.sin(math.pi * min(t * 1.25, 1) * .97 + .02) ** .7 * (1 + .09 * abs(math.cos(TAU * s * 3.5))) + .004) * math.cos(TAU * s), (.034 * math.sin(math.pi * min(t * 1.25, 1) * .97 + .02) ** .7 * (1 + .09 * abs(math.cos(TAU * s * 3.5))) + .004) * math.sin(TAU * s), -.026 + .078 * t), "laque", (28, 14)), (0, 0, 0), teinte(r, (.70, .64, .54), (.66, .52, .48)))


def piments(r, x, y, z, n=34):
    ficelle(x, y, z - .45, z)
    for k in range(n):
        a, h = k * 2.4, z - .06 - k * .012
        p = Vector((x, y, h))
        s = Vector((math.cos(a) * .045, math.sin(a) * .035, -.02))
        tube(courbe([p, p + s, p + s * 1.25 + Vector((0, 0, -.05)), p + s * 1.1 + Vector((0, 0, -.085))], 4), lambda t: .003 + .009 * math.sin(math.pi * min(t * .8 + .15, 1)), teinte(r, (.52, .015, .01), (.60, .05, .012)), "laque", 8)


def bouquet(r, x, y, z, n=26, R=.08, c=(.06, .24, .035)):
    """A pot of basil."""
    rond(x, y, z, [(R * .55, 0), (R * .78, R * 1.1), (R * .86, R * 1.1), (R * .86, R * 1.35), (R * .7, R * 1.35)], (.46, .17, .075), "mat")
    for _ in range(n * 2):
        a, h = r.uniform(0, TAU), r.uniform(0, 1)
        q = R * 1.25 * math.sin(math.pi * (.15 + .75 * h)) * r.uniform(.4, 1)
        ob = objet(boule(.03, "laque"), (x + q * math.cos(a), y + q * math.sin(a), z + R * 1.3 + h * R * 1.9), teinte(r, c), None, r.uniform(0, 6), r.uniform(-.8, .8), (.62, .85, .22))


def tomate(r, x, y, z, R=.035):
    objet(boule(.035, "laque"), (x, y, z + R * .82), teinte(r, (.60, .03, .012), (.62, .08, .015)), None, r.uniform(0, 6), r.uniform(-.3, .3), (R / .035, R / .035, R / .042))
    for k in range(5):
        a = TAU * k / 5
        tube([(x, y - R * .2, z + R * 1.60), (x + R * .55 * math.cos(a), y - R * .2 + R * .5 * math.sin(a), z + R * 1.52)], .0028, (.06, .20, .03), "mat", 5)


def balance(x, y, z, c=ROUGE, e=1.0):
    """A shopkeeper's scale: a dial towards us, a pan of chrome."""
    with groupe(x, y, z, e=e):
        bloc(-.15, .15, -.02, .24, 0, .05, c, "laque", .015)
        prisme([(-.13, .05), (.13, .05), (.07, .20), (-.07, .20)], .02, .18, c, "laque", .012)
        rond(0, .14, .31, [(.150, 0), (.155, .015), (.155, .09), (.145, .10)], c, "laque", 44, math.pi / 2), tube(cercle(0, .030, .31, .146, 0, 360, 48), .009, INOX, "chrome")
        rond(0, .036, .31, [(.138, 0), (.138, .008), (.001, .008)], (.78, .76, .70), "mat", 44, math.pi / 2)
        for k in range(24):
            a, q = TAU * k / 24, .105 if k % 3 == 0 else .116
            tube([(q * math.sin(a), .025, .31 + q * math.cos(a)), (.130 * math.sin(a), .025, .31 + .130 * math.cos(a))], .0032 if k % 3 == 0 else .002, NOIR, "mat", 5)
        tube([(-.02, .020, .285), (.075, .020, .395)], .0045, (.6, .02, .015), "laque", 6), objet(boule(.012, "chrome"), (0, .018, .31), INOX)
        rond(0, .10, .46, [(.02, 0), (.02, .03), (.06, .035), (.16, .06), (.19, .085), (.192, .09), (.15, .066), (.001, .042)], INOX, "chrome", 44)


def meule(r, x, y, z, R, h, c, debout=False, turn=0.0):
    """A whole cheese, its rind."""
    prof = [(R * .94, 0), (R * .995, h * .12), (R * 1.01, h * .5), (R * .995, h * .88), (R * .94, h), (R * .9, h * 1.005), (.001, h * 1.005)]
    ob = rond(0, 0, 0, prof, c, n=48)
    habille(ob, veine("croute_f", (.72, .62, .46), 20, .48, .76, .7, .5))
    ob.location, ob.rotation_euler = (x, y, z + (R if debout else 0)), (math.pi / 2 if debout else 0, 0, turn)
    if debout:
        # A paper label, printed.
        rond(x, y - h * 1.0, z + R, [(R * .52, 0), (R * .52, .003), (.001, .003)], (.72, .66, .50), "mat", 36, math.pi / 2)
        c = r.choice([(.45, .03, .02), (.03, .14, .07), (.03, .07, .22)])
        for q, e in ((.47, .010), (.30, .004)):
            tube(cercle(x, y - h - .004, z + R, R * q, 0, 360, 44), e * R / .15, c, "mat")
        lettres(r.choice(["TOMME", "ALPAGE", "FERMIER", "MONTAGNE"]), x, y - h - .005, z + R, R * .135, c, "mat", "georgiab", 0, .001)
        for k in range(12):
            a = TAU * k / 12
            objet(boule(.02, "mat"), (x + R * .385 * math.cos(a), y - h - .004, z + R + R * .385 * math.sin(a)), c, scale=(R, .1, R))


PATES = [("comte", (.80, .58, .24), (.34, .19, .07), "lisse"), ("gruyere", (.84, .64, .24), (.56, .34, .10), "trous"), ("bleu", (.78, .74, .62), (.62, .56, .44), "bleu"), ("mimolette", (.76, .24, .025), (.40, .24, .11), "lisse"),
         ("tomme", (.78, .67, .42), (.25, .21, .16), "lisse"), ("brie", (.84, .74, .48), (.80, .77, .69), "lisse"), ("gouda", (.82, .56, .14), (.55, .03, .015), "trous"), ("cendre", (.82, .79, .70), (.09, .09, .10), "lisse")]


def coupe(r, x, y, z, R, h, sorte=None, turn=0.0, angle=180.0):
    """Half a cheese, or a wedge: the cut face towards the street, its rind round it, holes or veins of blue."""
    nom, pate, croute, genre = sorte or r.choice(PATES)
    with groupe(x, y, z, turn=turn):
        n, a0 = 24, math.radians(90 - angle / 2)
        p = [(R * math.cos(a0 + math.radians(angle) * k / n), R * math.sin(a0 + math.radians(angle) * k / n)) for k in range(n + 1)]
        if angle < 179:
            p.append((0, 0))
        m = len(p)
        f = [(t, (t + 1) % m, (t + 1) % m + m, t + m) for t in range(m)] + [tuple(range(m, 2 * m)), tuple(reversed(range(m)))]
        habille(objet(maille([(u, v, 0) for u, v in p] + [(u, v, h) for u, v in p], f, ["mat"]), (0, 0, 0), croute), veine("croute_f", (.72, .62, .46), 20, .48, .76, .7, .5))
        # The faces that the knife made.
        mat = veine("persille", (.06, .13, .16), 30, .54, .62, .45, .4) if genre == "bleu" else veine("pate", (.88, .76, .50), 9, .45, .75, .42, .15)
        q = r.uniform(.012, .016)
        faces = [((-R, 0), (R, 0))] if angle > 179 else [(p[0], (0, 0)), ((0, 0), p[-2])]
        for a, b in faces:
            a, b = (Vector((*a, 0)), Vector((*b, 0))) if a[0] < b[0] else (Vector((*b, 0)), Vector((*a, 0)))
            L, s = (b - a).length, (b - a).normalized()
            t = math.atan2(s.y, s.x)
            d = Vector((s.y, -s.x, 0)) * .003
            habille(objet(boite(L - q * (2 if angle > 179 else 1), .004, h - q * 1.6, "laque", .001), (a + b) / 2 + d + Vector((0, 0, q * .8)), pate, None, t), mat)
            if genre == "trous":
                for _ in range(int(L * h * 900)):
                    e = r.uniform(.08, .92)
                    u = a.lerp(b, e) + d * 1.1
                    R_ = r.uniform(.05, .13) * h
                    objet(boule(.02, "mat"), (u.x, u.y, r.uniform(.2, .8) * h), tuple(k * .42 for k in pate), None, t, scale=(R_ / .02, .06, R_ / .02 * .8))


def prix(r, x, y, z, e=1.0):
    """A price on its pick."""
    with groupe(x, y, z, turn=r.uniform(-.15, .15), e=e):
        tube([(0, .004, -.05), (0, .004, .02)], .002, INOX, "chrome", 6), bloc(-.032, .032, 0, .004, .01, .055, (.78, .76, .70), "mat", .002)
        bloc(-.026, .026, -.001, 0, .040, .049, ROUGE, "mat", 0), bloc(-.020, .012, -.001, 0, .020, .032, NOIR, "mat", 0), bloc(.016, .024, -.001, 0, .024, .032, NOIR, "mat", 0)


def capiton(x0, x1, y, z0, z1, c, nx, nz, ep=.035):
    """Leather, buttoned in diamonds."""
    def creux(u, v):
        a, b = abs(math.sin(math.pi * (u + v) / 2)), abs(math.sin(math.pi * (u - v) / 2))
        return min(a, b) ** .55
    bord = lambda s: min(s / .04, (1 - s) / .04, 1)
    objet(tole(1, 1, lambda s, t: (x0 + (x1 - x0) * s, y - ep * creux(s * nx * 2, t * nz * 2) * max(bord(s), 0) ** .5 * max(bord(t), 0) ** .5, z0 + (z1 - z0) * t), "laque", (nx * 16, nz * 16)), (0, 0, 0), c)
    for i in range(nx * 2 + 1):
        for j in range(nz * 2 + 1):
            if (i + j) % 2 == 0 and 0 < i < nx * 2 and 0 < j < nz * 2:
                objet(boule(.010, "laque"), (x0 + (x1 - x0) * i / nx / 2, y - .006, z0 + (z1 - z0) * j / nz / 2), tuple(k * .8 for k in c))


def globe(x, y, z, R=.10, c=(1, .80, .52), bras_=None):
    """Opal glass in a ring of brass; on an arm from the wall, or hung."""
    objet(boule(round(R, 3), "lampe"), (x, y, z), c)
    if bras_:
        rond(x, y, z - R - .03, [(.018, 0), (.045, .012), (.050, .040), (.044, .045)], LAITON, "chrome"), tube(courbe([(x, y, z - R - .03), (x, y, z - R - .10), (x, y + .10, z - R - .16), (x, bras_, z - R - .07)]), .010, LAITON, "chrome")
        rond(x, bras_, z - R - .07, [(.05, 0), (.046, .012), (.02, .02)], LAITON, "chrome", 28, math.pi / 2)
    else:
        rond(x, y, z + R - .018, [(.050, 0), (.052, .02), (.030, .035), (.012, .06), (.010, .10)], LAITON, "chrome"), tube([(x, y, z + R + .05), (x, y, 3.2)], .007, LAITON, "chrome")


def cadre(x0, x1, z0, z1, y, c=LAITON, ep=.035, mat="chrome"):
    """A frame, moulded."""
    for e, q, d in ((ep, 0, .03), (ep * .45, ep * .3, .042)):
        for a in ((x0 + q, x1 - q, z0 + q, z0 + q + e), (x0 + q, x1 - q, z1 - q - e, z1 - q), (x0 + q, x0 + q + e, z0 + q, z1 - q), (x1 - q - e, x1 - q, z0 + q, z1 - q)):
            bloc(a[0], a[1], y - d, y, a[2], a[3], c, mat, .006)


def horloge(x, y, z, R, c=INOX, neon=None, heure=(10, 9)):
    rond(x, y, z, [(R, 0), (R * 1.03, .02), (R * .97, .05), (R * .90, .05), (R * .89, .035), (.001, .035)], c, "chrome", 56, math.pi / 2), rond(x, y - .034, z, [(R * .88, 0), (R * .88, .004), (.001, .004)], (.80, .77, .68), "lampe", 48, math.pi / 2)
    if neon:
        for q, k in zip((1.14, 1.27), neon):
            tube(cercle(x, y - .03, z, R * q, 0, 360, 64), .011, k, "neon")
    for k in range(12):
        a = TAU * k / 12
        tube([(x + R * q * math.sin(a), y - .042, z + R * q * math.cos(a)) for q in (.68 if k % 3 == 0 else .74, .82)], .008 if k % 3 == 0 else .005, NOIR, "mat", 6)
    for a, L, e in ((heure[0] / 12 + heure[1] / 144, .46, .009), (heure[1] / 12, .70, .006)):
        tube([(x, y - .046, z), (x + R * L * math.sin(a * TAU), y - .046, z + R * L * math.cos(a * TAU))], e, NOIR, "mat", 8)
    objet(boule(.012, "laque"), (x, y - .050, z), ROUGE)


def vinyle(x, y, z, R, c, tilt=math.pi / 2):
    prof = [(R, 0)] + [(R * (1 - .60 * k / 14), .006 + (.0012 if k % 2 else 0)) for k in range(15)] + [(R * .36, .006), (.001, .006)]
    rond(x, y, z, prof, (.012, .012, .014), "laque", 48, tilt), rond(x, y - .006, z, [(R * .35, 0), (R * .35, .003), (.001, .003)], c, "laque", 32, tilt), rond(x, y - .009, z, [(R * .05, 0), (R * .05, .002)], NOIR, "mat", 12, tilt)


def vitrine(e=20.0, z=1.35):
    """Small lamps on this side of the glass, for what is low."""
    for x in (.35, 1.05, 2.95, 3.65):
        lueur(x, -.35, z, (1, .86, .68), e, .15)


# ---------------------------------------------------------------- the American diner

def tabouret(x, y, c=ROUGE, h=.72):
    rond(x, y, 0, [(.17, 0), (.165, .015), (.06, .040), (.034, .07), (.030, h - .10), (.09, h - .07), (.09, h - .06)], INOX, "chrome", 36)
    rond(x, y, h - .06, [(.165, 0), (.176, .008), (.168, .016), (.176, .024), (.168, .032), (.176, .040), (.165, .048)], INOX, "chrome", 40), rond(x, y, h - .012, [(.166, 0), (.178, .018), (.172, .046), (.13, .066), (.001, .070)], c, "laque", 40)
    tube([(x + .135 * math.cos(TAU * k / 30), y + .135 * math.sin(TAU * k / 30), .26) for k in range(31)], .010, INOX, "chrome")
    for k in range(3):
        a = TAU * k / 3 + .5
        tube([(x, y, .26), (x + .135 * math.cos(a), y + .135 * math.sin(a), .26)], .007, INOX, "chrome")


def jukebox(r, x, y, z=0.0):
    """Arches of light round records, bars of chrome below."""
    with groupe(x, y, z):
        prisme(arche(0, 0, .86, 1.52, 40), 0, .40, (.22, .045, .018), "bois", .025), bloc(-.45, .45, -.03, .40, 0, .10, INOX, "chrome", .015)
        for R, c in ((.395, (1, .30, .02)), (.350, (1, .04, .16)), (.305, (.05, .75, .85))):
            tube([(-R, -.025, .12)] + [(q[0], q[1], q[2]) for q in reversed(cercle(0, -.025, 1.09, R, 0, 180, 40))] + [(R, -.025, .12)], .017, c, "neon", 12)
        for R in (.42, .372, .328, .280):
            tube([(-R, -.012, .12)] + [(q[0], q[1], q[2]) for q in reversed(cercle(0, -.012, 1.09, R, 0, 180, 40))] + [(R, -.012, .12)], .008, INOX, "chrome", 8)
        prisme(arche(0, .74, .54, .61, 32), -.012, 0, (.10, .025, .05), "laque", 0), lueur(0, -.12, 1.25, (1, .55, .5), 1.6)
        for k in range(9):
            q = (k - 4) * .05
            rond(q, -.02, 1.02, [(.115, 0), (.115, .004)], (.02, .02, .022), "laque", 32).rotation_euler = (0, math.pi / 2 - q * 1.2, .5)
        vinyle(0, -.075, 1.12, .125, (.70, .30, .04)), tube(courbe([(.18, -.09, 1.22), (.13, -.10, 1.20), (.075, -.10, 1.15)]), .007, INOX, "chrome")
        # Titles, keys, coins.
        with groupe(0, -.03, .75, tilt=-.45):
            bloc(-.27, .27, 0, .02, 0, .15, INOX, "chrome", .008)
            for i in range(5):
                for j in range(4):
                    bloc(-.255 + i * .103, -.160 + i * .103, -.004, 0, .012 + j * .034, .040 + j * .034, ((.80, .76, .62), (.75, .30, .28), (.35, .62, .62))[(i + j * 2) % 3], "lampe", .002)
        for i in range(14):
            bloc(-.268 + i * .0385, -.240 + i * .0385, -.055, -.03, .68, .70, (.78, .75, .68) if i % 5 else ROUGE, "laque", .005)
        bloc(-.28, .28, -.04, 0, .64, .67, INOX, "chrome", .006)
        bloc(-.27, .27, -.015, 0, .14, .63, (.35, .04, .02), "tissu", 0)
        for k in range(13):
            q = (k - 6) * .042
            tube([(q, -.03, .14), (q, -.045, .38), (q * .55, -.03, .63)], .0075, INOX, "chrome", 8)
        rond(0, -.045, .40, [(.085, 0), (.090, .01), (.07, .02), (.066, .012), (.001, .012)], LAITON, "chrome", 36, math.pi / 2), lettres("HITS", 0, -.060, .40, .062, (.10, .01, .01), "mat", "ariblk", 0, .003)


def mixeur(x, y, z, c=(.35, .60, .52)):
    """A mixer for milk-shakes, its beaker of steel."""
    with groupe(x, y, z):
        bloc(-.075, .075, 0, .16, 0, .035, c, "laque", .012), bloc(-.035, .035, .09, .14, .03, .36, c, "laque", .015), bloc(-.065, .065, -.01, .15, .33, .46, c, "laque", .035), tube([(0, .05, .33), (0, .05, .22)], .006, INOX, "chrome")
        rond(0, .045, .04, [(.032, 0), (.036, .01), (.046, .17), (.050, .175), (.046, .178)], INOX, "chrome"), objet(boule(.012, "laque"), (0, -.015, .40), ROUGE)
        bloc(-.05, .05, -.013, -.005, .425, .437, INOX, "chrome", .003)


def distributeur(x, y, z):
    """Napkins in chrome, sauces, salt and pepper."""
    bloc(x - .05, x + .05, y, y + .10, z, z + .13, INOX, "chrome", .012), bloc(x - .035, x + .035, y - .003, y, z + .02, z + .11, (.76, .75, .72), "mat", 0)
    for e, c in ((-.095, (.56, .02, .012)), (.095, (.78, .48, .03))):
        rond(x + e, y + .04, z, [(.026, 0), (.029, .01), (.029, .10), (.024, .115), (.012, .125), (.005, .165), (.003, .167)], c, n=24)
    for e in (.142, .182):
        rond(x + e, y + .05, z, [(.017, 0), (.019, .05), (.015, .055)], (.70, .69, .66), n=16), rond(x + e, y + .05, z + .052, [(.019, 0), (.017, .018), (.004, .024)], INOX, "chrome", 16)


def diner(r, plan):
    TURQ = (.045, .25, .26)
    carre = lambda i, j: (.022, .022, .025) if (i + j) % 2 else (.76, .74, .69)
    if plan == "fond":
        mur(TURQ, "laque")
        carreaux(0, 4, 2.96, 3.12, .08, .08, carre), carreaux(0, 4, 1.32, 1.48, .08, .08, carre)
        me = tourne([(.030, 0), (.030, .42)], ["metal"], 20)
        for i in range(67):
            objet(me, (.03 + i * .06, 1.41, .90), INOX)
        for z in (1.31, 1.49, 2.95, 3.13):
            bloc(0, 4, 1.375, 1.41, z - .008, z + .008, INOX, "chrome", .004)
        # The bar at the back.
        bloc(1, 4, 1.0, 1.4, 0, .88, INOX, "metal", 0), bloc(1, 4, .96, 1.42, .88, .93, INOX, "chrome", .012)
        for i in range(6):
            bloc(1.03 + i * .5, 1.47 + i * .5, .985, 1.0, .10, .82, ROUGE, "laque", .012), bloc(1.09 + i * .5, 1.41 + i * .5, .975, .99, .16, .64, (.74, .71, .64), "laque", .012), cadre(1.08 + i * .5, 1.42 + i * .5, .15, .65, .982, INOX, .014), tube([(1.12 + i * .5, .965, .74), (1.38 + i * .5, .965, .74)], .010, INOX, "chrome")
        jukebox(r, .5, .98), lueur(.5, .7, 1.7, (1, .45, .3), 3)
        horloge(.5, 1.40, 2.28, .25, INOX, ((1, .03, .05), (.04, .75, .9)))
        for x, z, R, c in ((.13, 1.78, .10, (.10, .4, .5)), (.87, 1.78, .10, (.7, .4, .05)), (.11, 2.78, .09, (.6, .05, .1)), (.89, 2.78, .09, (.1, .35, .15))):
            vinyle(x, 1.40, z, R, c)
        # The hatch of the kitchen: plates under the lamps, orders on their rail.
        bloc(1.10, 2.10, 1.385, 1.40, 1.60, 2.34, (.30, .16, .08), "mat", 0), lueur(1.6, 1.15, 2.2, (1, .55, .22), 7, .12)
        for k in range(8):
            x = 1.20 + k * .115
            tube([(x, 1.37, 2.28), (x, 1.37, 2.02 - .04 * (k % 3))], .005, INOX, "chrome", 6), rond(x, 1.36, 1.96 - .04 * (k % 3), [(.045, 0), (.045, .006), (.02, .02)] if k % 2 else [(.02, 0), (.028, .05), (.02, .07)], INOX, "chrome", 20, math.pi / 2 if k % 2 else 0)
        cadre(1.06, 2.14, 1.56, 2.38, 1.40, INOX, .045), bloc(1.04, 2.16, 1.12, 1.42, 1.56, 1.60, INOX, "chrome", .01)
        for k in range(4):
            x = 1.23 + k * .25
            with groupe(x, 1.22, 1.625, tilt=.25):
                rond(0, 0, 0, [(.06, 0), (.10, .012), (.102, .016), (.001, .010)], (.78, .76, .70), n=36)
            hamburger(r, x - .02, 1.20, 1.632, .052), frites(r, x + .058, 1.19, 1.625) if k % 2 else shake(r, x + .075, 1.19, 1.605, .7)
        for k in range(9):
            x = 1.16 + k * .112
            bloc(x - .034, x + .034, 1.34, 1.342, 2.19 + .02 * (k % 3), 2.335, ((.78, .74, .60), (.76, .56, .56), (.58, .72, .60))[k % 3], "mat", 0)
            for j in range(3):
                bloc(x - .026, x + .018 - .008 * j, 1.338, 1.34, 2.295 - j * .025, 2.301 - j * .025, NOIR, "mat", 0)
        tube([(1.10, 1.335, 2.335), (2.10, 1.335, 2.335)], .010, INOX, "chrome")
        # Shelves of glasses, one lit line under each.
        for j in range(3):
            z = 1.60 + j * .29
            bloc(2.24, 2.98, 1.16, 1.40, z - .015, z, INOX, "chrome", .004), bloc(2.27, 2.95, 1.18, 1.19, z - .026, z - .016, (.35, .9, 1), "neon", 0)
            for k in range(8):
                x = 2.29 + k * .092
                if j == 0:
                    shake(r, x, 1.24, z, .80)
                elif j == 1:
                    for q in range(3):
                        rond(x, 1.26, z + q * .045, [(.026, 0), (.036, .006), (.040, .06), (.038, .06), (.034, .010), (.001, .008)], ((.76, .74, .68), TURQ, (.62, .06, .05))[(k // 2) % 3], n=24)
                else:
                    rond(x, 1.26, z, [(.030, 0), (.028, .005), (.008, .012), (.008, .03), (.032, .06), (.040, .15), (.041, .152)], (.55, .68, .70), "verre", 24)
        # The board, and what stands on the bar.
        ardoise(3.08, .86, 1.36, 1.56, .82, 24), cadre(3.05, 3.97, 1.53, 2.41, 1.385, INOX, .03)
        for x, c in ((1.14, (.35, .60, .52)), (1.33, (.75, .72, .62)), (1.52, (.60, .10, .09))):
            mixeur(x, 1.05, .93, c)
        for x in (1.78, 2.02):
            rond(x, 1.17, .93, [(.095, 0), (.10, .02), (.095, .03), (.095, .30), (.10, .31), (.07, .36), (.02, .38), (.02, .40)], INOX, "chrome", 40), tube([(x, 1.07, 1.02), (x, 1.02, 1.02), (x, 1.02, .99)], .009, NOIR), rond(x, 1.074, 1.15, [(.028, 0), (.028, .008), (.001, .008)], (.78, .76, .70), "laque", 24, math.pi / 2)
        for k, x in enumerate((2.30, 2.62, 2.94)):
            presentoir(r, x, 1.14, .93, ("tarte", "gateau", "tarte")[k], .145, .09)
        for k in range(5):
            for q in range(4 - k % 2):
                rond(3.24 + k * .10, 1.12, .93 + q * .052, [(.028, 0), (.040, .008), (.043, .072), (.040, .072), (.036, .01), (.001, .010)], (.76, .74, .68), n=24)
        gateau(r, 3.84, 1.13, .955, .11, .12), rond(3.84, 1.13, .93, [(.13, 0), (.135, .02), (.001, .02)], INOX, "chrome")
        # The name in tubes, on enamel; bulbs all round.
        for x0, x1, c in ((1.10, 2.94, (.035, .012, .05)), (3.08, 3.94, (.012, .03, .05))):
            bloc(x0, x1, 1.36, 1.41, 2.50, 2.88, c, "laque", .02), cadre(x0 - .01, x1 + .01, 2.49, 2.89, 1.365, INOX, .022)
            n = round((x1 - x0) / .092)
            for k in range(n + 1):
                for z in (2.512, 2.868):
                    objet(boule(.012, "lampe"), (x0 + .02 + (x1 - x0 - .04) * k / n, 1.31, z), (1, .72, .35) if k % 2 else (1, .5, .16))
        lettres("DINER", 2.02, 1.32, 2.69, .33, (1, .02, .03), "neon", "ariblk", .0085), lettres("OPEN", 3.51, 1.32, 2.755, .17, (.02, .70, .9), "neon", "ariblk", .006), lettres("24 H", 3.51, 1.32, 2.61, .15, (1, .28, .02), "neon", "ariblk", .006)
        for e in (1.24, 2.80):
            etoile = [((.105 if k % 2 == 0 else .045) * math.sin(TAU * k / 10), (.105 if k % 2 == 0 else .045) * math.cos(TAU * k / 10)) for k in range(11)]
            tube([(e + u, 1.32, 2.69 + v) for u, v in etoile], .0085, (.02, .70, .9), "neon")
        lueur(2, 1.0, 2.65, (1, .15, .1), 3, .3)
    elif plan == "milieu":
        vitrine(7, 1.1)
        # The counter: chrome in lines, red between them, stools.
        bloc(0, 2.62, .52, .95, .10, .94, ROUGE, "laque", .01), bloc(0, 2.66, .44, .98, .94, 1.0, (.74, .72, .66), "laque", .01), bloc(0, 2.62, .56, .95, 0, .10, NOIR)
        for z in (.945, .965, .985):
            tube([(0, .44, z), (2.66, .44, z)], .0095, INOX, "chrome")
        for z in (.14, .19, .24, .80, .85):
            tube([(0, .515, z), (2.62, .515, z)], .016, INOX, "chrome")
        carreaux(0, 2.6, .30, .75, .10, .09, lambda i, j: (.76, .74, .69) if (i + j) % 2 else ROUGE, .505)
        for i in range(5):
            tabouret(.28 + i * .52, .20)
        personne(r, 1.42, .98, (.42, .66, .64), tablier=(.76, .74, .70), coiffe="calot", poil=(.24, .07, .02), chignon=True, mains=((-.30, -.24, 1.13), (.27, -.24, 1.10)), manches=.42)
        with groupe(1.12, .70, 1.17, tilt=.1):
            rond(0, 0, 0, [(.10, 0), (.13, .010), (.132, .014), (.001, .012)], INOX, "chrome", 40)
        shake(r, 1.06, .68, 1.18, .85, (.80, .30, .36)), shake(r, 1.17, .69, 1.18, .85, (.20, .085, .04))
        presentoir(r, .22, .66, 1.0, "gateau", .16, .11), presentoir(r, 2.40, .66, 1.0, "tarte", .16, .10)
        distributeur(.62, .56, 1.0), distributeur(1.98, .56, 1.0)
        hamburger(r, .90, .56, 1.012, .065), rond(.93, .57, 1.0, [(.09, 0), (.13, .012), (.001, .010)], (.78, .76, .70), n=36), frites(r, 1.0, .55, 1.012), tasse(1.62, .56, 1.0), shake(r, 1.76, .58, 1.0, .95, (.30, .62, .42))
        # A booth from its side: two benches, their backs in rolls, a table on its foot.
        for x, s in ((2.84, 1), (3.88, -1)):
            prisme([(x - .09, .02), (x + .09, .02), (x + .09, 1.12), (x + .06, 1.19), (x - .06, 1.19), (x - .09, 1.12)], .35, .95, ROUGE, "laque", .02)
            tube([(x - .09, .345, .04), (x - .09, .345, 1.12), (x - .06, .345, 1.19), (x + .06, .345, 1.19), (x + .09, .345, 1.12), (x + .09, .345, .04)], .010, INOX, "chrome")
            a, b = sorted((x + s * .07, x + s * .40))
            bloc(a, b, .36, .95, .10, .36, (.62, .60, .55), "laque", .01), bloc(a - .0, b + .02 * s, .34, .95, .36, .50, ROUGE, "laque", .045), bloc(a, b, .335, .345, .345, .365, INOX, "chrome", .003)
            for q in range(6):
                tube([(x + s * .10, .38 + q * .09, .52), (x + s * .115, .38 + q * .09, 1.08)], .045, tuple(k * 1.15 for k in ROUGE), "laque", 14)
            for q in range(3):
                bloc(x - .06, x + .06, .338, .35, .25 + q * .28, .45 + q * .28, (.74, .72, .66), "laque", .01)
        rond(3.36, .62, 0, [(.20, 0), (.19, .015), (.05, .05), (.035, .08), (.035, .72), (.12, .74)], INOX, "chrome", 40), bloc(3.02, 3.70, .32, .92, .74, .775, (.76, .74, .69), "laque", .01), bloc(3.01, 3.71, .312, .93, .745, .770, INOX, "chrome", .008)
        distributeur(3.36, .50, .775), shake(r, 3.14, .46, .775, 1.0, (.72, .14, .16)), shake(r, 3.60, .48, .775, 1.0, (.78, .62, .30)), hamburger(r, 3.24, .40, .787, .05), tasse(3.50, .40, .775)
    else:
        for x0 in (.04, 2.66):
            bloc(x0, x0 + 1.3, .10, .55, .44, .52, (.76, .74, .69), "laque", .008), carreaux(x0, x0 + 1.3, .44, .52, .05, .04, carre, .08), tube([(x0, .075, .525), (x0 + 1.3, .075, .525)], .009, INOX, "chrome")
        presentoir(r, .24, .32, .52, "gateau", .17, .16), presentoir(r, .66, .36, .52, "tarte", .15, .24)
        G = sys.modules["etals_gourmand"]
        G.crepes(r, 3.76, .30, .52, 10, .135), G.crepes(r, 3.42, .32, .52, 6, .115), rond(3.12, .36, .52, [(.075, 0), (.085, .02), (.085, .20), (.070, .23), (.045, .25)], (.16, .06, .02), "verre", 36), tube(courbe([(3.20, .36, .74), (3.27, .36, .72), (3.27, .36, .60), (3.20, .36, .57)]), .011, NOIR), tasse(3.24, .17, .52, 1.35, turn=.3)
        for x, e, c in ((.46, 1.25, (.80, .30, .36)), (.90, 1.15, (.30, .62, .42)), (1.03, 1.25, (.20, .085, .04)), (2.95, 1.3, (.72, .14, .16)), (3.57, 1.2, (.78, .62, .30))):
            shake(r, x, .20, .52, e, c)
        distributeur(1.18, .18, .52), hamburger(r, 2.78, .24, .54, .075), rond(2.78, .24, .52, [(.10, 0), (.13, .014), (.001, .012)], (.78, .76, .70), n=36)
        # Above: an awning in stripes, the name in tubes, lamps of chrome.
        for i in range(32):
            a, b = i * .125, (i + 1) * .125
            c = ROUGE if i % 2 else (.76, .74, .69)
            objet(tole(1, 1, lambda s, t: (a + (b - a) * s, .30 - .22 * (1 - t) ** 1.4, 3.0 + .20 * t), "tissu", (4, 8)), (0, 0, 0), c)
            prisme([(a, 3.0)] + [(q[0], q[2]) for q in cercle((a + b) / 2, 0, 2.94, .0625, 180, 360, 10)] + [(b, 3.0)], .075, .08, c, "tissu", 0)
        for x in (.22, 3.78):
            tube([(x, .40, 2.62), (x, .40, 3.2)], .006, INOX, "chrome"), rond(x, .40, 2.40, [(.16, 0), (.165, .015), (.14, .07), (.06, .13), (.05, .20), (.02, .22)], INOX, "chrome", 40), objet(boule(.05, "neon"), (x, .40, 2.41), (1, .75, .45))
            lueur(x, .30, 2.33, (1, .75, .5), 4)
        assombrir(2.93, .42), vitrine()


# ---------------------------------------------------------------- the pizzeria

def four(r, x=2.0):
    """The oven: a dome in mosaic, a mouth of bricks, a fire that burns."""
    brique = lambda i, j: teinte(r, (.36, .11, .05), (.42, .15, .07), (.28, .085, .045))
    bloc(x - .98, x + .98, 1.02, 1.42, 0, .86, (.36, .30, .24), "mat", 0), carreaux(x - .98, x + .98, .02, .86, .196, .07, brique, 1.0, True, "mat")
    # The wood in its niche.
    prisme(arche(x, .06, 1.0, .72), .985, 1.0, (.02, .012, .008), "mat", 0)
    for k in range(17):
        a = math.radians(180 * k / 16)
        with groupe(x + .495 * math.cos(a), .97, .28 + .495 * math.sin(a), 0):
            objet(boite(.100, .04, .10, "mat", .006), (0, 0, 0), brique(0, 0)).rotation_euler = (0, math.pi / 2 - a, 0)
    R = .052
    for j in range(6):
        for i in range(9):
            u, v = x + (i - 4 + (j % 2) * .5) * R * 2.03, .115 + j * R * 1.78
            if abs(u - x) < .455 and (v < .30 or (u - x) ** 2 + (v - .28) ** 2 < .20):
                q = R * r.uniform(.84, 1.02)
                habille(rond(u, .985, v, [(q, 0), (q * 1.02, .03), (q * .98, .05), (q * .9, .052)], (.12, .06, .035), "mat", 14, math.pi / 2), veine("ecorce", (.05, .028, .018), 30, .4, .6, .9, .8))
                for t, c in ((.90, (.58, .36, .17)), (.62, (.44, .24, .10)), (.54, (.60, .38, .18)), (.28, (.42, .22, .09))):
                    rond(u + (1 - t) * .01, .933 - (1 - t) * .004, v, [(q * t, 0), (q * t, .002), (.001, .002)], c, "mat", 14, math.pi / 2)
    bloc(x - 1.02, x + 1.02, .84, 1.42, .86, .94, (.62, .60, .56), "laque", .015)
    # The dome, tile by tile.
    A, B, C, zc = .95, .42, 1.06, .94
    objet(boule(1.0, "mat"), (x, 1.42, zc), (.36, .30, .24), scale=(A * .985, B * .97, C * .985))
    me = boite(.040, .012, .040, "laque", .004)
    n = 40
    for j in range(n):
        f = math.pi / 2 * (j + .5) / n
        m = max(int(math.pi * A * math.cos(f) / .046), 1)
        for i in range(m):
            t = math.pi * (i + .5) / m + math.pi
            p = Vector((A * math.cos(f) * math.cos(t), B * math.cos(f) * math.sin(t), C * math.sin(f)))
            if abs(p.x) < .42 and p.z < .56 and math.hypot(p.x, max(p.z - .18, 0)) < .42:
                continue
            nr = Vector((p.x / A ** 2, p.y / B ** 2, p.z / C ** 2)).normalized()
            d = j % 13
            c = teinte(r, (.72, .47, .13)) if d in (0, 3) else teinte(r, (.74, .68, .54)) if d in (1, 2) and (i // 2 + d) % 2 else teinte(r, (.45, .03, .02), (.52, .06, .025), (.36, .02, .02))
            objet(me, p + Vector((x, 1.42, zc)), c).rotation_euler = (-nr).to_track_quat("Y", "Z").to_euler()
    # The mouth.
    prisme(arche(x, .94, .70, .50), .93, 1.2, (.10, .025, .008), "mat", 0)
    for k in range(15):
        a = math.radians(180 * k / 14)
        objet(boite(.080, .16, .10, "mat", .008), (x + .35 * math.cos(a), .84, 1.09 + .35 * math.sin(a)), brique(0, 0)).rotation_euler = (0, math.pi / 2 - a, 0)
    for e in (-1, 1):
        for k in range(2):
            bloc(x + e * .40 - .05, x + e * .40 + .05, .84, 1.0, .942 + k * .072, 1.011 + k * .072, brique(0, 0), "mat", .008)
    for k in range(34):
        q = r.uniform(.015, .035)
        objet(boule(.03, "neon"), (x + r.uniform(-.28, .28), r.uniform(.88, .92), .955 + r.uniform(0, .02)), r.choice([(1, .10, .005), (1, .22, .01), (.35, .02, .0)]), scale=(q / .03, .5, q / .04))
    for a, b in (((-.20, .955), (.05, 1.03)), ((.20, .955), (-.05, 1.05)), ((-.10, .96), (.24, .985))):
        habille(tube([(x + a[0], .90, a[1] + .02), (x + b[0], .91, b[1] + .02)], .026, (.07, .035, .02), "mat", 12), veine("braise", (.9, .10, .01), 24, .56, .66, .9, .6))
    for k in range(13):
        q, h, g = x + (k - 6) * .036 + r.uniform(-.01, .01), r.uniform(.12, .30) * (1 - abs(k - 6) / 11), r.uniform(0, 9)
        for e, c, y in ((1, (1, .14, .004), .925), (.55, (1, .42, .03), .90)):
            objet(tole(1, 1, lambda s, t: ((s - .5) * .075 * e * math.sin(math.pi * (.18 + .82 * t)) ** .8 + .018 * math.sin(t * 5 + g) * t, 0, h * e * t), "neon", (6, 14)), (q, y, .98), c)
    lueur(x, .80, 1.10, (1, .36, .08), 13, .10)
    rond(x, 1.22, 1.93, [(.24, 0), (.20, .06), (.155, .10), (.15, .5), (.16, .505), (.16, .53), (.15, .535), (.15, 1.0), (.16, 1.0), (.16, 1.03), (.15, 1.03), (.15, 1.3)], (.62, .25, .10), "metal", 44)
    prisme([(x - .33, 1.50), (x + .33, 1.50), (x + .36, 1.565), (x + .33, 1.63), (x - .33, 1.63), (x - .36, 1.565)], .965, 1.02, (.03, .13, .06), "laque", .008)
    cadre(x - .335, x + .335, 1.505, 1.625, .967, LAITON, .010), lettres("FORNO A LEGNA", x, .955, 1.565, .075, (.80, .62, .28), "laque", "georgiab", 0, .004)


def pelle(r, x, y, z, R=.19, manche=.55, garnie=True):
    """A peel of wood against the wall, a pizza on it."""
    prisme([(x - .018, z + R * .9), (x - R, z + R * .35), (x - R * 1.08, z - R * .5), (x - R * .75, z - R * 1.08), (x + R * .75, z - R * 1.08), (x + R * 1.08, z - R * .5), (x + R, z + R * .35), (x + .018, z + R * .9)], y - .02, y, (.52, .30, .13), "bois", .006)
    tube([(x, y - .012, z + R * .8), (x, y - .012, z + R + manche)], .015, (.46, .25, .10), "bois", 12)
    if garnie:
        with groupe(x, y - .02, z - R * .1, tilt=math.pi / 2):
            gite(r, 0, 0, 0, R * .92)


def cartons(r, x, y, z, n, w=.33):
    """Boxes to take away, in a pile not quite straight."""
    for k in range(n):
        a, t = r.uniform(-.012, .012), r.uniform(-.05, .05)
        objet(boite(w, w, .036, "mat", .003), (x + a, y, z + k * .038), teinte(r, (.56, .38, .21), (.60, .42, .24)), None, t)
        with groupe(x + a, y, z + k * .038, turn=t):
            bloc(-w * .42, w * .42, -.0015, 0, .011, .017, (.50, .04, .02), "mat", 0), bloc(-w * .42, w * .42, -.0015, 0, .021, .024, (.05, .22, .08), "mat", 0), bloc(-.05, .05, -.003, 0, .004, .032, (.70, .64, .50), "mat", 0)


def bac(r, x, y, z, c, w=.13):
    """A dish of steel, what goes on a pizza heaped in it."""
    bloc(x - w / 2, x + w / 2, y, y + .16, z, z + .055, INOX, "chrome", .008)
    for _ in range(26):
        objet(boule(.02, "laque"), (x + r.uniform(-.43, .43) * w, y + r.uniform(.02, .13), z + .055 + r.uniform(0, .018)), teinte(r, c), None, r.uniform(0, 3), r.uniform(-.6, .6), (r.uniform(.6, 1), .5, .45))


def pizzeria(r, plan):
    PLATRE, OLIVIER = (.66, .47, .27), (.26, .13, .055)
    conserve = lambda r_, h: (tourne([(.050, 0), (.052, .004), (.050, .008), (.050, .122), (.052, .126), (.048, .13), (.001, .127)], ["film", "chrome"], 28, [1, 1, 0, 1, 1, 1], 1, (.008, .122)), .108, .13, INOX, True)
    vin = lambda r_, h: bouteille(r_, h, True)
    if plan == "fond":
        mur(PLATRE)
        habille(bloc(0, 4, 1.41, 1.42, 0, 3.2, PLATRE, "mat", 0), veine("platre", (.50, .31, .16), 3, .42, .72, .9, .25))
        # Glazed tiles, a flower on one of two.
        for x0, x1 in ((0, 1.04), (2.96, 4)):
            carreaux(x0, x1, .94, 1.46, .13, .13, lambda i, j: (.74, .70, .58) if (i + j) % 2 else (.05, .22, .17), 1.395)
            for i in range(8):
                for j in range(4):
                    if (i + j) % 2:
                        u, v = x0 + (i + .5) * .13, .94 + (j + .5) * .13 - .003
                        for k in range(4):
                            objet(boule(.02, "laque"), (u + .024 * math.cos(k * TAU / 4), 1.394, v + .024 * math.sin(k * TAU / 4)), (.05, .16, .38), scale=(1.0 if k % 2 == 0 else .5, .12, .5 if k % 2 == 0 else 1.0))
                        objet(boule(.02, "laque"), (u, 1.393, v), (.75, .42, .05), scale=(.45, .16, .45))
        four(r)
        for x0 in (0, 3.02):
            bloc(x0, x0 + .98, .96, 1.4, 0, .88, OLIVIER, "bois", .006), bloc(x0 - .02, x0 + 1.0, .92, 1.42, .88, .94, (.62, .60, .56), "laque", .012)
            for k in range(2):
                bloc(x0 + .04 + k * .47, x0 + .47 + k * .47, .945, .96, .08, .82, tuple(q * 1.35 for q in OLIVIER), "bois", .012), bloc(x0 + .11 + k * .47, x0 + .40 + k * .47, .938, .95, .16, .74, OLIVIER, "bois", .01), objet(boule(.015, "chrome"), (x0 + .43 + k * .10, .935, .50), LAITON)
        # Left: shelves. Right: boxes, then pizzas on their peels.
        for j in range(3):
            z = 1.56 + j * .32
            bloc(.03, 1.0, 1.10, 1.41, z - .035, z, OLIVIER, "bois", .005), bloc(.06, .97, 1.12, 1.13, z - .048, z - .036, (1, .62, .28), "neon", 0)
            for x in (.10, .90):
                tube(courbe([(x, 1.14, z - .035), (x, 1.32, z - .07), (x, 1.40, z - .17)]), .009, NOIR)
            if j == 0:
                rangee(r, .05, .98, 1.16, z, .29, [conserve], 2)
            elif j == 1:
                for k in range(6):
                    fiasque(r, .13 + k * .152, 1.22, z, .92)
            else:
                rangee(r, .05, .98, 1.16, z, .33, [bocal, vin, bocal], 2)
        for k, n in enumerate((13, 10)):
            cartons(r, 3.24 + k * .37, 1.0, .94, n)
        balance(.24, 1.0, .94, ROUGE, .82), bouquet(r, .52, 1.12, .94), fiasque(r, .70, 1.08, .94, 1.15), fiasque(r, .87, 1.10, .94, 1.0)
        pelle(r, 3.28, 1.40, 1.78, .21), pelle(r, 3.74, 1.40, 1.72, .19), pelle(r, 3.51, 1.36, 2.22, .19, .35)
        ardoise(1.06, .46, 1.36, 2.02, .46, 25), ardoise(2.48, .46, 1.36, 2.02, .46, 17)
        # What hangs: a beam, hooks.
        bloc(0, 4, 1.05, 1.22, 3.04, 3.20, OLIVIER, "bois", .015)
        for x in (.12, .56, 3.05, 3.92):
            ail(r, x, 1.08, 3.06, 7 if x < 1 else 8)
        for x in (3.19, 3.32, 3.45, 3.58, 3.71):
            saucisson(r, x, 1.05, 3.06, r.uniform(.20, .26), .030, corde=.06)
        for x in (1.62, 2.38):
            piments(r, x, 1.05, 3.06)
        lueur(.5, .6, 2.6, (1, .7, .4), 5), lueur(3.5, .6, 2.6, (1, .7, .4), 5)
    elif plan == "milieu":
        vitrine(7, 1.1)
        # A counter of marble and tiles; the pizzas lean towards us under a line of light.
        bloc(0, 2.72, .52, .98, 0, .86, (.36, .30, .24), "mat", 0), carreaux(0, 2.72, .06, .84, .136, .13, lambda i, j: (.50, .035, .02) if (j == 5 or j == 0) else (.74, .69, .57) if (i + j) % 2 else (.05, .24, .13), .50)
        habille(bloc(-.02, 2.75, .44, 1.0, .86, .92, (.72, .70, .66), "laque", .014), veine("marbre", (.30, .30, .32), 5, .54, .62, .2, 0, (1, 1, 3)))
        bloc(.10, 1.60, .60, .98, .92, .96, INOX, "chrome", .004), bloc(.10, 1.60, .96, .98, .92, 1.30, INOX, "metal", 0), bloc(.08, 1.62, .56, .98, 1.33, 1.355, INOX, "chrome", .006), bloc(.12, 1.58, .60, .62, 1.318, 1.33, (1, .70, .40), "neon", 0)
        for x in (.09, 1.60):
            tube([(x, .57, .92), (x, .57, 1.34)], .010, INOX, "chrome")
        for k in range(4):
            with groupe(.29 + k * .37, .74, 1.115, tilt=1.02):
                rond(0, 0, -.012, [(.17, 0), (.178, .008), (.001, .008)], (.46, .27, .12), "bois", 44), gite(r, 0, 0, 0, .165)
            prix(r, .29 + k * .37, .55, .935, .95)
        cartons(r, .33, .62, 1.355, 9, .34), balance(1.38, .68, 1.355, ROUGE, .82), bouquet(r, .72, .72, 1.355, 26, .075), fiasque(r, .92, .70, 1.355, 1.15), fiasque(r, 1.08, .72, 1.355, 1.0)
        personne(r, 2.08, 1.02, (.74, .72, .67), tablier=(.42, .03, .02), coiffe="toque", moustache=True, mains=((-.21, -.30, 1.10), (.21, -.30, 1.10)), manches=.45)
        with groupe(2.08, .64, 1.10, tilt=.55):
            habille(rond(0, 0, 0, [(.13, 0), (.165, .008), (.17, .022), (.155, .030), (.14, .018), (.001, .016)], (.80, .70, .52), "mat", 48), veine("pate_crue", (.70, .55, .34), 12, .5, .8, .8, .4))
        for k in range(4):
            rond(1.74 + k * .07, .54, .92, [(.02, 0), (.032, .012), (.030, .032), (.014, .045), (.001, .047)], (.78, .68, .50), "mat", 20)
        for k, c in enumerate(((.62, .04, .015), (.80, .74, .60), (.02, .016, .022), (.07, .24, .04))):
            bac(r, 2.14 + k * .145, .52, .92, c)
        tube([(1.70, .50, .945), (1.98, .50, .945)], .018, (.52, .30, .13), "bois", 14), tube([(1.66, .50, .945), (2.02, .50, .945)], .008, (.40, .20, .08), "bois", 10)
        # A table, its cloth in squares, a candle in its flask.
        rond(3.36, .60, 0, [(.18, 0), (.17, .02), (.04, .05), (.03, .10), (.03, .72)], NOIR, n=32)
        def nappe(s, t):
            a = TAU * s
            if t > .55:
                q = .36 * (1 - (t - .55) / .45)
                return (q * math.cos(a), q * math.sin(a), .755)
            k = 1 - t / .55
            q = .365 + (.03 + .035 * math.sin(a * 9)) * k
            return (q * math.cos(a), q * math.sin(a), .755 - .30 * k - .012 * math.sin(a * 4) * k)
        habille(objet(tole(1, 1, nappe, "tissu", (120, 20)), (3.36, .60, 0), (.55, .03, .02)), damier("vichy", (.76, .73, .66), (20, 20, 20), .85))
        fiasque(r, 3.36, .50, .757, 1.1, True), lueur(3.36, .38, 1.22, (1, .6, .25), .8)
        with groupe(3.17, .42, .80, tilt=.75):
            rond(0, 0, -.02, [(.08, 0), (.135, .012), (.137, .016), (.001, .012)], (.76, .74, .68), n=36), gite(r, 0, 0, 0, .115)
        ballon(3.51, .42, .757, (.22, .006, .012), 1.0), ballon(3.61, .50, .757, (.22, .006, .012), 1.0)
        for x, s in ((2.92, 1), (3.82, -1)):
            chaise(r, x, .66, s * 1.05, (.30, .13, .05), None)
    else:
        for x0 in (.04,):
            bloc(x0, x0 + 1.32, .12, .56, .44, .52, OLIVIER, "bois", .008), bloc(x0, x0 + 1.32, .30, .56, .52, .64, OLIVIER, "bois", .008)
            for k in range(3):
                x = x0 + .22 + k * .44
                with groupe(x, .40, .80, tilt=1.15):
                    rond(0, 0, -.014, [(.195, 0), (.20, .010), (.001, .010)], (.50, .29, .13), "bois", 48), gite(r, 0, 0, 0, .19)
                prix(r, x + .16, .22, .56, 1.25)
        for x in (.12, .20, .285, .16):
            tomate(r, x, .18, .52, .040)
        fiasque(r, .46, .18, .52, 1.05), bouquet(r, .84, .18, .52, 24, .06), fiasque(r, 1.24, .20, .52, 1.25, True)
        # On the other side: hard cheese, spaghetti in jars, a dish of what will go on, one pizza.
        bloc(2.64, 3.96, .12, .56, .44, .52, OLIVIER, "bois", .008), meule(r, 2.88, .42, .52, .20, .20, (.62, .40, .12)), coupe(r, 2.88, .36, .72, .17, .12, PATES[0]), prix(r, 2.88, .17, .56, 1.25)
        for k in range(3):
            rond(3.18 + k * .115, .40, .52, [(.042, 0), (.046, .008), (.046, .26), (.040, .275)], (.62, .68, .66), "verre", 26), rond(3.18 + k * .115, .40, .795, [(.044, 0), (.044, .024), (.001, .026)], OLIVIER, "bois", 24)
            for u in range(26):
                a, q = u * 2.4, .034 * ((u + .5) / 26) ** .5
                tube([(3.18 + k * .115 + q * math.cos(a), .395 + q * math.sin(a) - .012, .53), (3.18 + k * .115 + q * 1.05 * math.cos(a), .395 + q * math.sin(a) - .012, .76 + .015 * (u % 3))], .0032, ((.82, .62, .24), (.70, .20, .05), (.30, .42, .12))[k], "mat", 5)
        for k in range(9):
            tomate(r, 3.16 + (k % 5) * .078 + .035 * (k // 5), .20, .52 + .055 * (k // 5), .040)
        with groupe(3.74, .40, .75, tilt=1.15):
            rond(0, 0, -.014, [(.215, 0), (.22, .010), (.001, .010)], (.50, .29, .13), "bois", 48), gite(r, 0, 0, 0, .21)
        fiasque(r, 3.60, .17, .52, 1.0), bouquet(r, 3.84, .18, .52, 24, .06)
        for k in range(5):
            pain(r, 1.0 + k * .03, .17, .52 + (k % 3) * .02, .20, .022, 1.4)
        # A rail with all that dries, over it a frill in three colours.
        tube([(0, .30, 3.02), (4, .30, 3.02)], .014, NOIR)
        x = .10
        k = 0
        while x < 3.95:
            q = k % 6
            if q == 0:
                ail(r, x, .28, 3.02, 6)
            elif q == 1:
                jambon(r, x + .03, .28, 3.02, .50, .05)
            elif q == 3:
                piments(r, x, .28, 3.02, 32)
            else:
                saucisson(r, x, .28, 3.02, r.uniform(.26, .40), r.uniform(.028, .038), corde=.05)
            x += (.16, .20, .10, .14, .10, .12)[q]
            k += 1
        for i in range(40):
            a = i * .1
            prisme([(a, 3.2), (a, 3.10)] + [(q[0], q[2]) for q in cercle(a + .05, 0, 3.08, .05, 180, 360, 8)] + [(a + .1, 3.10), (a + .1, 3.2)], .10, .105, ((.04, .25, .08), (.76, .73, .66), (.50, .025, .02))[i % 3], "tissu", 0)
        assombrir(2.45, .50, "fleur", "couenne", "maigre"), vitrine()


# ---------------------------------------------------------------- the Parisian brasserie

def chaise(r, x, y, turn, c=(.50, .27, .10), toile=((.42, .03, .025), (.74, .68, .52))):
    """A bentwood chair; with `toile`, woven in two colours as on the terraces."""
    with groupe(x, y, 0, turn=turn):
        rond(0, 0, .44, [(.185, 0), (.20, .010), (.20, .026), (.185, .034), (.001, .032)], c, "bois", 36)
        for ex in (-1, 1):
            tube(courbe([(ex * .14, -.13, .44), (ex * .16, -.16, .2), (ex * .175, -.19, 0)]), .013, c, "bois"), tube(courbe([(ex * .155, .19, 0), (ex * .155, .165, .25), (ex * .165, .165, .46), (ex * .17, .20, .72), (ex * .135, .22, .87), (0, .225, .92)]), .013, c, "bois")
        tube([(.15 * math.cos(TAU * k / 24), .15 * math.sin(TAU * k / 24), .24) for k in range(25)], .009, c, "bois")
        if toile:
            m = damier("cannage" + str(toile[0]), toile[1], (62, 62, 62), .5)
            habille(rond(0, 0, .472, [(.176, 0), (.176, .008), (.001, .010)], toile[0], n=36), m)
            habille(prisme([(-.145, .56), (.145, .56), (.152, .70), (.12, .84), (.06, .895), (-.06, .895), (-.12, .84), (-.152, .70)], .195, .208, toile[0], "laque", .003), m)
        else:
            tube(courbe([(-.10, .19, .47), (-.095, .20, .70), (0, .21, .80), (.095, .20, .70), (.10, .19, .47)]), .010, c, "bois")


def gueridon(r, x, y, h=.74, R=.27):
    """Marble in a ring of brass, a foot of iron in scrolls."""
    habille(rond(x, y, h - .028, [(R, 0), (R, .024), (R * .98, .028), (.001, .028)], (.74, .72, .68), n=52), veine("marbre", (.30, .30, .32), 5, .54, .62, .2, 0, (1, 1, 3))), rond(x, y, h - .034, [(R + .004, 0), (R + .010, .008), (R + .010, .022), (R + .004, .028)], LAITON, "chrome", 52)
    rond(x, y, .10, [(.03, 0), (.045, .03), (.022, .07), (.020, .26), (.034, .30), (.020, .34), (.020, .52), (.05, h - .15), (.12, h - .134)], NOIR, n=24)
    for k in range(3):
        a = TAU * k / 3 + .35
        c, s = math.cos(a), math.sin(a)
        tube(courbe([(x + c * .02, y + s * .02, .26), (x + c * .10, y + s * .10, .22), (x + c * .15, y + s * .15, .08), (x + c * .23, y + s * .23, .02), (x + c * .25, y + s * .25, .045)]), .014, NOIR)


def percolateur(x, y, z, e=1.0):
    """The great machine of brass: a boiler that stands, a dome, dials, taps."""
    with groupe(x, y, z, e=e):
        rond(0, .12, 0, [(.24, 0), (.24, .04), (.20, .05), (.20, .09), (.185, .10), (.185, .46), (.205, .47), (.205, .50), (.185, .51), (.17, .58), (.10, .655), (.04, .69), (.035, .71), (.05, .73), (.03, .76), (.012, .775), (.012, .81)], LAITON, "chrome", 56)
        objet(boule(.030, "chrome"), (0, .12, .835), LAITON), rond(0, .12, .14, [(.188, 0), (.190, .004), (.190, .012), (.188, .016)], (.55, .18, .08), "chrome", 56), rond(0, .12, .43, [(.188, 0), (.190, .004), (.190, .012), (.188, .016)], (.55, .18, .08), "chrome", 56)
        rond(0, -.045, .345, [(.060, 0), (.062, .01), (.055, .016), (.001, .012)], LAITON, "chrome", 32, math.pi / 2), rond(0, -.060, .345, [(.051, 0), (.051, .003), (.001, .003)], (.45, .43, .37), "lampe", 32, math.pi / 2), tube([(-.006, -.066, .337), (.026, -.066, .372)], .0032, NOIR, "mat", 6)
        for k in range(9):
            a = math.radians(-120 + 30 * k)
            tube([(.038 * math.sin(a), -.064, .345 + .038 * math.cos(a)), (.047 * math.sin(a), -.064, .345 + .047 * math.cos(a))], .0018, NOIR, "mat", 5)
        for ex in (-1, 1):
            tube([(ex * .125, -.035, .20), (ex * .125, -.035, .42)], .009, (.55, .66, .66), "laque"), tube([(ex * .125, -.042, .20), (ex * .125, -.042, .33)], .006, (.30, .10, .03), "laque")
            for z_ in (.20, .42):
                rond(ex * .125, -.035, z_ - .01, [(.014, 0), (.016, .01), (.014, .02)], (.55, .18, .08), "chrome", 16)
            tube([(ex * .185, .10, .28), (ex * .29, .06, .28), (ex * .30, .05, .27), (ex * .30, .05, .16)], .009, LAITON, "chrome"), objet(boule(.018, "laque"), (ex * .30, .05, .30), NOIR)
        for k in range(3):
            q = (k - 1) * .115
            tube([(q, -.05 + abs(q) * .3, .20), (q, -.12, .20)], .018, LAITON, "chrome", 16), rond(q, -.13, .165, [(.030, 0), (.036, .012), (.036, .03), (.028, .04)], LAITON, "chrome", 24), tube([(q, -.15, .185), (q + .01, -.27, .170)], .011, (.05, .022, .012), "laque", 12), tasse(q, -.13, .065, .72)
        bloc(-.20, .20, -.20, -.03, .045, .062, LAITON, "chrome", .006)


def miroir(r, x0, x1, z0, z1, y, cintre=True):
    """A tall glass, gilt round it; the lamps of the room gleam in it."""
    w, x = x1 - x0, (x0 + x1) / 2
    contour = arche(x, z0, w, z1 - z0) if cintre else [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    habille(prisme(contour, y - .012, y, (.36, .29, .20), "chrome", .010), matiere("tain", .16, 1.0))
    for e in (-1, 1):
        for k, R in enumerate((.034, .023, .015)):
            rond(x + e * w * (.33 - .10 * k), y - .013, z1 - w * .5 - .03 + .010 * k, [(R, 0), (R, .001), (.001, .001)], tuple(q * (.75 - .15 * k) for q in (1, .74, .42)), "lampe", 24, math.pi / 2)
    p = [(a, y - .015, b) for a, b in contour]
    tube(p[2:] + p[:2] + [p[2]], .020, LAITON, "chrome", 12), tube([(a + (x - a) * .07, y - .02, b + ((z0 + z1) / 2 - b) * .035) for a, _, b in p[2:] + p[:2] + [p[2]]], .006, LAITON, "chrome", 8)


def boiserie(x0, x1, z0, z1, n, c, y=1.40):
    bloc(x0, x1, y - .02, y, z0, z1, c, "bois", 0)
    w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w
        bloc(a + .05, a + w - .05, y - .032, y - .02, z0 + .05, z1 - .05, tuple(k * .7 for k in c), "bois", .008), bloc(a + .075, a + w - .075, y - .045, y - .03, z0 + .075, z1 - .075, tuple(k * 1.35 for k in c), "bois", .014)


def brasserie(r, plan):
    LABS[:] = ALCOOLS
    aperitif = lambda r_, h: bouteille(r_, h, True)
    MOL = (.33, .022, .026)
    if plan == "fond":
        mur((.45, .30, .15)), boiserie(0, 4, .0, 1.0, 8, ACAJOU), boiserie(0, 4, 2.86, 3.14, 8, ACAJOU)
        for z, d in ((2.84, .05), (3.14, .09), (2.86, .03)):
            bloc(0, 4, 1.40 - d, 1.42, z, z + .025, LAITON if d < .04 else ACAJOU, "chrome" if d < .04 else "bois", .006)
        for x in (0, 1, 3, 4):
            a, b = max(x - .05, 0), min(x + .05, 4)
            bloc(a, b, 1.31, 1.42, 0, 2.86, tuple(k * 1.2 for k in ACAJOU), "bois", .01), bloc(max(x - .07, 0), min(x + .07, 4), 1.28, 1.42, 2.74, 2.86, LAITON, "chrome", .012), bloc(max(x - .065, 0), min(x + .065, 4), 1.29, 1.42, 0, .14, ACAJOU, "bois", .01)
        # The benches of leather against the wall, a rail of brass above.
        for x0 in (.06, 3.06):
            capiton(x0, x0 + .88, 1.24, .50, 1.14, MOL, 4, 2, .045), bloc(x0, x0 + .88, 1.24, 1.36, .48, 1.15, MOL, "laque", .02), bloc(x0 - .01, x0 + .89, 1.16, 1.40, 1.15, 1.20, ACAJOU, "bois", .012)
            bloc(x0, x0 + .88, .96, 1.30, .34, .50, MOL, "laque", .05), bloc(x0, x0 + .88, 1.0, 1.36, .06, .34, ACAJOU, "bois", .006), tube([(x0 + .01, .955, .34), (x0 + .87, .955, .34)], .008, LAITON, "chrome")
            for e in (.08, .44, .80):
                tube([(x0 + e, 1.22, 1.20), (x0 + e, 1.22, 1.31)], .008, LAITON, "chrome"), objet(boule(.015, "chrome"), (x0 + e, 1.22, 1.32), LAITON)
            tube([(x0, 1.22, 1.30), (x0 + .88, 1.22, 1.30)], .010, LAITON, "chrome")
            miroir(r, x0 + .10, x0 + .78, 1.40, 2.66, 1.39)
        ardoise(.30, .40, 1.34, 1.62, .46, 26), ardoise(3.30, .40, 1.34, 1.66, .40, 18)
        # Behind the bar: mirrors, three shelves of bottles, the machine between.
        bloc(1.05, 2.95, .98, 1.40, 0, .92, ACAJOU, "bois", .006), habille(bloc(1.03, 2.97, .94, 1.42, .92, .965, (.72, .70, .66), "laque", .012), veine("marbre", (.30, .30, .32), 5, .54, .62, .2, 0, (1, 1, 3)))
        for k in range(4):
            bloc(1.09 + k * .46, 1.51 + k * .46, .965, .98, .08, .86, tuple(q * 1.3 for q in ACAJOU), "bois", .012), cadre(1.13 + k * .46, 1.47 + k * .46, .13, .70, .968, tuple(q * 1.7 for q in ACAJOU), .028, "bois"), tube([(1.22 + k * .46, .95, .78), (1.38 + k * .46, .95, .78)], .007, LAITON, "chrome")
        for x0 in (1.09, 2.29):
            miroir(r, x0, x0 + .62, 1.0, 2.70, 1.39)
            for j in range(3):
                z = 1.42 + j * .40
                bloc(x0 + .01, x0 + .61, 1.16, 1.37, z - .014, z, (.40, .50, .48), "laque", .003), bloc(x0 + .02, x0 + .60, 1.17, 1.18, z - .024, z - .015, (1, .62, .28), "neon", 0)
                for e in (.02, .60):
                    tube([(x0 + e, 1.18, z), (x0 + e, 1.18, z + .06)], .006, LAITON, "chrome")
                rangee(r, x0 + .02, x0 + .61, 1.20, z, .36, [aperitif], 2, 1)
        percolateur(2.0, 1.10, .965, 1.05)
        for x0, n in ((1.12, 6), (2.36, 6)):
            for k in range(n):
                for q in range(2 + (k % 3 == 1)):
                    tasse(x0 + k * .096, 1.06, .965 + q * .058, .66, turn=.6)
        horloge(2.0, 1.40, 2.28, .20, LAITON, None, (8, 4)), lettres("Maison fondée en 2048", 2.0, 1.36, 2.60, .062, (.80, .56, .20), "laque", "georgiaz")
        for k in range(5):
            ballon(1.80 + k * .10, 1.24, 1.93 - .0, None, .75)
        bloc(1.74, 2.26, 1.16, 1.38, 1.915, 1.93, (.40, .50, .48), "laque", .003)
        for x in (.0, 1.0, 3.0, 4.0):
            q = min(max(x, .12), 3.88)
            globe(q, 1.14, 2.42, .095, bras_=1.31), lueur(q, .92, 2.42, (1, .72, .40), 3, .1)
    elif plan == "milieu":
        vitrine(7, 1.1)
        # The counter: zinc rolled over its edge, wood below, a foot rail.
        bloc(0, 2.30, .54, 1.0, 0, 1.0, ACAJOU, "bois", .006)
        for k in range(5):
            a = .02 + k * .456
            bloc(a + .03, a + .426, .525, .54, .18, .86, tuple(q * .7 for q in ACAJOU), "bois", .008), bloc(a + .055, a + .40, .51, .53, .205, .835, tuple(q * 1.4 for q in ACAJOU), "bois", .016)
            prisme([(a + .228 + q[0], q[2] + .52) for q in cercle(0, 0, 0, .07, 0, 356, 28, .11)], .500, .512, LAITON, "chrome", .004), prisme([(a + .228 + q[0], q[2] + .52) for q in cercle(0, 0, 0, .055, 0, 356, 28, .092)], .496, .505, MOL, "laque", .004)
        bloc(0, 2.32, .50, 1.0, 0, .13, tuple(q * .8 for q in ACAJOU), "bois", .008)
        zinc = veine("zinc", (.30, .32, .35), 7, .40, .75, .24, .05)
        zinc.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1
        habille(bloc(-.02, 2.36, .44, 1.02, 1.035, 1.075, ZINC, "metal", .015), zinc)
        for z, y, R in ((1.045, .445, .030), (.985, .475, .020), (.945, .50, .014), (.90, .515, .010)):
            habille(tube([(-.02, y, z), (2.36, y, z)], R, ZINC, "metal", 18), zinc)
        for x in (.2, 1.15, 2.1):
            tube(courbe([(x, .52, .20), (x, .42, .17), (x, .38, .22)]), .010, LAITON, "chrome")
        tube([(0, .38, .23), (2.32, .38, .23)], .019, LAITON, "chrome", 16)
        personne(r, 1.30, 1.10, (.76, .75, .72), gilet=(.022, .022, .026), tablier=None, moustache=True, mains=((-.25, -.30, 1.19), (.22, -.34, 1.24)), manches=.8, poil=(.04, .025, .018))
        for e in (-1, 1):
            objet(boule(.02, "tissu"), (1.30 + e * .024, .975, 1.430), NOIR, scale=(1.4, .5, .9))
        # Taps, glasses, cups, a stand of eggs, carafes.
        rond(.52, .68, 1.075, [(.055, 0), (.050, .02), (.030, .04), (.030, .26), (.05, .28), (.055, .32), (.04, .36), (.001, .38)], LAITON, "chrome", 36)
        for e in (-1, 0, 1):
            tube(courbe([(.52 + e * .02, .66, 1.36), (.52 + e * .075, .60, 1.36), (.52 + e * .085, .57, 1.31)]), .012, LAITON, "chrome"), rond(.52 + e * .085, .60, 1.385, [(.008, 0), (.012, .02), (.020, .08), (.014, .12), (.001, .125)], ((.42, .03, .02), (.74, .70, .58), (.03, .12, .06))[e + 1], n=20)
        for x in (.18, .30):
            rond(x, .58, 1.075, [(.030, 0), (.034, .01), (.036, .06), (.044, .13), (.042, .14)], (.70, .36, .05), n=28), rond(x, .58, 1.213, [(.043, 0), (.046, .010), (.038, .026), (.001, .030)], (.80, .75, .64), "mat", 24)
        for k in range(4):
            tasse(.74 + k * .105 if k < 2 else 1.62 + (k - 2) * .13, .56, 1.075, .85, turn=.5)
        ballon(1.08, .60, 1.075), ballon(1.50, .60, 1.075, (.72, .55, .20)), carafe(1.86, .62, 1.075, (.24, .008, .015), 1.0), carafe(2.0, .66, 1.075, (.60, .66, .66), .9, .4)
        rond(2.18, .64, 1.075, [(.05, 0), (.04, .01), (.006, .02), (.006, .26), (.018, .28)], INOX, "chrome", 24)
        for j, (R, n) in enumerate(((.085, 8), (.055, 5))):
            tube([(2.18 + R * math.cos(TAU * k / 24), .64 + R * math.sin(TAU * k / 24), 1.13 + j * .085) for k in range(25)], .004, INOX, "chrome", 6)
            for k in range(n):
                objet(boule(.022, "mat"), (2.18 + R * math.cos(TAU * k / n), .64 + R * math.sin(TAU * k / n), 1.155 + j * .085), teinte(r, (.70, .46, .30)), scale=(.9, .9, 1.2))
        # Two tables on the floor, chairs of the terraces.
        for x, y in ((2.80, .52), (3.62, .56)):
            gueridon(r, x, y)
        TOILE = ((.42, .03, .025), (.74, .68, .52)), ((.03, .13, .09), (.74, .68, .52))
        chaise(r, 2.52, .82, .55, toile=TOILE[0]), chaise(r, 3.12, .86, -.45, toile=TOILE[0]), chaise(r, 3.40, .98, .35, toile=TOILE[1]), chaise(r, 3.86, .92, -.5, toile=TOILE[1])
        tasse(2.70, .38, .74, .95, turn=.4), carafe(2.86, .46, .74, (.60, .66, .66), .85, .4), croissant(r, 2.95, .36, .75, .05), ballon(3.50, .40, .74), ballon(3.74, .40, .74), carafe(3.62, .46, .74, (.24, .008, .015), .95)
        with groupe(3.62, .34, .765, tilt=.6):
            rond(0, 0, 0, [(.05, 0), (.085, .008), (.001, .008)], (.76, .74, .68), n=32), rond(.0, 0, .010, [(.045, 0), (.042, .014), (.001, .016)], (.70, .34, .06), n=28)
    else:
        # Half curtains of velvet on brass, small tables behind the glass.
        for x0 in (.03, 2.72):
            tube([(x0, .10, 1.36), (x0 + 1.25, .10, 1.36)], .011, LAITON, "chrome")
            for e in (0, 1.25):
                objet(boule(.022, "chrome"), (x0 + e, .10, 1.36), LAITON)
            for a, b in ((0, .20), (1.05, 1.25)):
                g = r.uniform(0, 9)
                objet(tole(1, 1, lambda s, t: (x0 + a + (b - a) * s, .10 + .020 * math.sin(s * 34 + g + .6 * math.sin(t * 5)) * (1.1 - .3 * t), .485 + .845 * t), "tissu", (70, 20)), (0, 0, 0), (.30, .018, .025))
                for k in range(6):
                    tube([(x0 + a + (b - a) * (k + .5) / 6, .10 + .018 * math.cos(q * TAU / 12), 1.36 + .018 * math.sin(q * TAU / 12)) for q in range(13)], .003, LAITON, "chrome", 6)
                objet(tole(1, 1, lambda s, t: (x0 + a + (b - a) * s, .096 + .020 * math.sin(s * 34 + g) * 1.1, .485 + .035 * t), "tissu", (70, 3)), (0, 0, 0), (.72, .50, .18))
            x = x0 + .625
            with groupe(x0, 0, 0):
                boiserie(0, 1.26, 0, .45, 3, ACAJOU, .17)
            bloc(x0 - .02, x0 + 1.28, .06, .60, .44, .475, tuple(k * 1.5 for k in ACAJOU), "bois", .010), tube([(x0, .055, .458), (x0 + 1.26, .055, .458)], .007, LAITON, "chrome")
            gueridon(r, x, .42, .84, .23)
            with groupe(0, 0, .22):
                for e in (-1, 1):
                    chaise(r, x + e * .33, .66, -e * .30, toile=((.42, .03, .025), (.74, .68, .52)))
            if x0 < 1:
                tasse(x - .13, .30, .84, 1.05, turn=.3), carafe(x + .02, .40, .84, (.24, .008, .015), 1.15), ballon(x + .14, .32, .84, e=1.1), croissant(r, x - .02, .25, .85, .055)
            else:
                # (Oysters on their ice, white wine.)
                G = sys.modules["etals_gourmand"]
                rond(x - .06, .34, .84, [(.10, 0), (.17, .012), (.172, .020), (.001, .016)], INOX, "chrome", 44), rond(x - .06, .34, .857, [(.155, 0), (.13, .018), (.001, .022)], (.66, .76, .82), "laque", 40)
                for k in range(5):
                    G.bestiole(r, "citron" if k == 2 else "huitre", x - .18 + k * .060, .24 - .03 * (k in (1, 3)), .862, .85)
                ballon(x + .15, .30, .84, (.72, .55, .20), 1.15), carafe(x + .22, .42, .84, (.62, .50, .16), 1.05)
        # Gilt letters on the pane, globes in a row.
        lettres("CAFÉ  ·  VINS  ·  LIQUEURS", 2, .04, 2.92, .20, (.50, .27, .05), "lampe", "georgiab", 0, .004)
        for z in (2.77, 3.06):
            tube(courbe([(.16, .04, z), (1.1, .04, z + (.012 if z > 3 else -.012)), (2, .04, z), (2.9, .04, z + (.012 if z > 3 else -.012)), (3.84, .04, z)]), .005, (.50, .27, .05), "lampe", 8)
        for e, x in ((1, .16), (-1, 3.84)):
            for s in (-1, 1):
                tube(courbe([(x, .04, 2.915 + s * .145), (x - e * .07, .04, 2.915 + s * .11), (x - e * .06, .04, 2.915 + s * .04), (x - e * .015, .04, 2.915 + s * .05), (x - e * .03, .04, 2.915 + s * .085)]), .0055, (.50, .27, .05), "lampe", 8)
        for x in (.28, .72, 3.28, 3.72):
            globe(x, .42, 2.46, .115, (.80, .56, .30)), lueur(x, .22, 2.30, (1, .72, .40), 2.5, .1)
        vitrine()


# ---------------------------------------------------------------- cheeses and meats

def viande(r, x, y, z, sorte, e=1.0):
    """A cut lying on its foot, to be leaned towards us."""
    maigre = veine("maigre2", (.80, .60, .52), 30, .58, .66, .28, .25)
    with groupe(x, y, z, e=e, roll=r.uniform(-.25, .25)):
        if sorte == "entrecote":
            f = lambda q, g: lambda s, t: ((.075 * q * (1 + .14 * math.cos(2 * TAU * s) + .08 * math.sin(3 * TAU * s + 1)) * min(t * 6, 1) ** .4 * (1 if t < .5 else 2 * (1 - t))) * math.cos(TAU * s), .058 * q * (1 + .14 * math.cos(2 * TAU * s) + .08 * math.sin(3 * TAU * s + 1)) * min(t * 6, 1) ** .4 * (1 if t < .5 else 2 * (1 - t)) * math.sin(TAU * s), g + .022 * min(t * 2, 1))
            objet(tole(1, 1, f(1.12, 0), "laque", (36, 14)), (0, 0, 0), (.80, .66, .52)), habille(objet(tole(1, 1, f(1.0, .003), "laque", (36, 14)), (0, 0, 0), teinte(r, (.46, .035, .030))), maigre)
        elif sorte == "cote":
            objet(boule(.05, "laque"), (0, 0, .014), (.80, .66, .54), scale=(1.05, .80, .34))
            ob = objet(boule(.05, "laque"), (0, 0, .017), (.58, .13, .11), scale=(.92, .68, .34))
            ob.data = ob.data.copy()
            ob.data.materials[0] = maigre
            tube(courbe([(.03, .02, .015), (.08, .03, .018), (.13, .02, .016)]), .009, (.78, .70, .56), "mat")
        elif sorte == "saucisses":
            for k in range(5):
                q = (k - 2) * .030
                tube(courbe([(-.08, q, .015), (-.03, q + .006, .018), (.04, q + .005, .018), (.08, q - .002, .015)]), lambda t: .0145 * (1 - abs(2 * t - 1) ** 6) ** .5 + .001, teinte(r, (.50, .15, .10), (.44, .10, .065)), "laque", 14)
        elif sorte == "roti":
            c = teinte(r, (.42, .04, .035))
            ob = objet(tole(1, 1, lambda s, t: ((t - .5) * .19, .048 * (1 - abs(2 * t - 1) ** 6) ** .5 * (1 - .10 * abs(math.cos(math.pi * t * 6)) ** 10) * math.cos(TAU * s), .046 + .046 * (1 - abs(2 * t - 1) ** 6) ** .5 * (1 - .10 * abs(math.cos(math.pi * t * 6)) ** 10) * math.sin(TAU * s)), "laque", (28, 40)), (0, 0, 0), c)
            habille(ob, maigre)
            for k in range(1, 6):
                tube([((k / 6 - .5) * .19, .046 * math.cos(TAU * j / 18), .046 + .044 * math.sin(TAU * j / 18)) for j in range(19)], .0022, (.76, .70, .58), "mat", 6)
        elif sorte == "tranches":
            for k in range(6):
                rond((k - 2.5) * .028, (k % 2) * .008, .004 + k * .003, [(.044, 0), (.044, .004), (.001, .004)], (.80, .62, .54), n=28), rond((k - 2.5) * .028, (k % 2) * .008, .0055 + k * .003, [(.039, 0), (.039, .004), (.001, .004)], teinte(r, (.66, .26, .22)), n=28)
        elif sorte == "hache":
            for _ in range(120):
                a, q = r.uniform(0, TAU), .068 * r.random() ** .5
                p = Vector((q * math.cos(a), q * .8 * math.sin(a), .012 + .034 * (1 - (q / .068) ** 2)))
                tube(courbe([p, p + Vector((r.uniform(-.014, .014), r.uniform(-.014, .014), .006)), p + Vector((r.uniform(-.022, .022), r.uniform(-.022, .022), 0))], 3), .0042, teinte(r, (.50, .05, .04), (.56, .09, .07)), "laque", 6)


def persil(r, x, y, z, w):
    for _ in range(int(w * 130)):
        objet(boule(.012, "mat"), (x + r.uniform(0, w), y + r.uniform(-.008, .008), z + r.uniform(-.006, .012)), teinte(r, (.05, .24, .03), (.09, .32, .05)), None, r.uniform(0, 3), r.uniform(-.8, .8), (r.uniform(.6, 1.1), .5, r.uniform(.5, 1)))


def couteau(x, y, z, L, h, genre):
    """On its magnet, handle up."""
    if genre == "feuille":
        prisme([(x - h, z - L), (x + h * .9, z - L), (x + h, z), (x - h, z)], y, y + .005, INOX, "chrome", .001), rond(x - h * .6, y - .001, z - L + .025, [(.008, 0), (.008, .002)], NOIR, "mat", 14, math.pi / 2)
    else:
        prisme([(x + h * .3, z - L), (x + h * .8, z - L * .82), (x + h * .8, z), (x - h * .6, z), (x - h * .5, z - L * .7)], y, y + .004, INOX, "chrome", .001)
    prisme([(x - .015, z), (x + .015, z), (x + .013, z + .05), (x + .017, z + .115), (x - .013, z + .12), (x - .014, z + .05)], y - .010, y + .012, (.06, .028, .015), "bois", .005)
    for k in range(3):
        rond(x, y - .010, z + .02 + k * .035, [(.0045, 0), (.0045, .002)], LAITON, "chrome", 10, math.pi / 2)


def trancheuse(x, y, z):
    """The slicer: red enamel, a wheel, its blade towards us."""
    with groupe(x, y, z):
        bloc(-.28, .28, 0, .28, 0, .05, ROUGE, "laque", .02), prisme([(-.10, .05), (.18, .05), (.13, .22), (-.05, .22)], .08, .24, ROUGE, "laque", .02), bloc(-.30, .10, -.02, .06, .13, .15, INOX, "chrome", .004)
        rond(.05, .09, .27, [(.165, 0), (.168, .008), (.150, .014), (.146, .010), (.001, .012)], INOX, "chrome", 56, math.pi / 2), rond(.05, .075, .27, [(.075, 0), (.070, .02), (.03, .03), (.001, .03)], ROUGE, "laque", 36, math.pi / 2), rond(.05, .044, .27, [(.022, 0), (.018, .01), (.001, .012)], LAITON, "chrome", 20, math.pi / 2)
        tube(cercle(.05, .10, .27, .178, -20, 200, 40), .010, ROUGE, "laque")
        tube(cercle(.25, .16, .20, .075, 0, 360, 36), .009, INOX, "chrome")
        for k in range(5):
            a = TAU * k / 5
            tube([(.25, .16, .20), (.25 + .075 * math.cos(a), .16, .20 + .075 * math.sin(a))], .006, ROUGE, "laque", 8)
        ob = tube([(-.27, .03, .215), (-.06, .03, .215)], .062, (.44, .10, .065), "laque", 28)
        habille(ob, veine("fleur", (.70, .60, .50), 34, .52, .76, .6, .5))
        rond(-.17, -.0, .152, [(.05, 0), (.05, .003)], (.7, .3, .25), n=20)


def paillon(r, x0, x1, y, z, n=90):
    """Straw under the cheeses."""
    for _ in range(n):
        x, a = r.uniform(x0, x1), r.uniform(-.5, .5)
        L = r.uniform(.04, .10)
        tube([(x, y + r.uniform(-.015, .03), z + r.uniform(0, .012)), (min(x + L, x1 + .02), y + r.uniform(-.03, .02), z + a * .03 + .006)], .0022, teinte(r, (.70, .50, .18), (.60, .40, .12)), "mat", 5)


def cremerie(r, plan):
    TILLEUL, EMAIL = (.44, .25, .11), (.76, .76, .73)
    if plan == "fond":
        mur((.40, .40, .38))
        carreaux(0, 4, .0553, 3.2, .2, .0983, lambda i, j: teinte(r, (.42, .02, .02)) if j in (23, 25) else tuple(k * r.uniform(.94, 1.04) for k in EMAIL) if j != 24 else ((.05, .12, .24) if (i % 2) else EMAIL), 1.40, True)
        # The cheeses on boards: whole, standing, cut in two.
        for x0 in (0, 3):
            for x in (x0 + .02, x0 + .94):
                bloc(x, x + .04, 1.0, 1.40, .92, 2.36, TILLEUL, "bois", .006)
            for j in range(5):
                z = .95 + j * .345
                bloc(x0 + .02, x0 + .98, .98, 1.40, z - .035, z, TILLEUL, "bois", .006), bloc(x0 + .07, x0 + .93, 1.0, 1.01, z - .047, z - .036, (1, .80, .52), "neon", 0)
                if j == 4:
                    for k in range(4):
                        x = x0 + .16 + k * .225
                        rond(x, 1.15, z, [(.05, 0), (.075, .02), (.085, .09), (.060, .15), (.035, .17), (.045, .20)], ((.10, .16, .28), (.60, .42, .22), EMAIL)[k % 3], n=32), bloc(x - .035, x + .035, 1.065, 1.07, z + .06, z + .10, (.74, .70, .58), "mat", .002)
                    continue
                paillon(r, x0 + .08, x0 + .90, 1.03, z, 40)
                if (j + (x0 > 0)) % 3 == 0:
                    for k in range(3):
                        c = r.choice([(.34, .19, .07), (.25, .21, .16), (.60, .40, .15), (.55, .03, .015)])
                        meule(r, x0 + .21 + k * .285, 1.16, z, .132, .09, c, True)
                elif (j + (x0 > 0)) % 3 == 1:
                    for k in range(2):
                        R = .20
                        coupe(r, x0 + .27 + k * .45, 1.06, z + .012, R, .105, PATES[(j * 2 + k + (x0 > 0)) % 8]), meule(r, x0 + .27 + k * .45 + .01, 1.24, z + .125, .15, .075, r.choice([(.34, .19, .07), (.62, .56, .44), (.25, .21, .16)]))
                        prix(r, x0 + .27 + k * .45, 1.0, z + .012)
                else:
                    x = x0 + .13
                    while x < x0 + .90:
                        R = r.uniform(.045, .062)
                        c = r.choice([(.80, .77, .69), (.72, .40, .14), (.10, .10, .11), (.78, .70, .50)])
                        for q in range(r.choice((2, 3, 3))):
                            meule(r, x + r.uniform(-.006, .006), 1.08, z + .012 + q * .052, R, .050, c)
                        x += R * 2 + .02
            # On the floor: churns, a crate.
            for x, e in ((x0 + .24, 1.0), (x0 + .55, .86)):
                rond(x, 1.18, 0, [(.135 * e, 0), (.14 * e, .02), (.14 * e, .40 * e), (.13 * e, .45 * e), (.085 * e, .53 * e), (.080 * e, .60 * e), (.10 * e, .62 * e), (.105 * e, .65 * e), (.09 * e, .68 * e), (.03 * e, .70 * e)], INOX, "metal", 40)
                for q in (-1, 1):
                    tube(courbe([(x + q * .085 * e, 1.12, .59 * e), (x + q * .15 * e, 1.10, .57 * e), (x + q * .14 * e, 1.10, .46 * e)]), .009, INOX, "chrome")
                tube([(x + .141 * e * math.cos(TAU * k / 32), 1.18 + .141 * e * math.sin(TAU * k / 32), .10) for k in range(33)], .006, INOX, "metal")
            for j in range(3):
                bloc(x0 + .71, x0 + .99, 1.0, 1.02, .02 + j * .105, .11 + j * .105, TILLEUL, "bois", .004)
            for x in (x0 + .72, x0 + .95):
                bloc(x, x + .03, .985, 1.0, .02, .33, tuple(q * .7 for q in TILLEUL), "bois", .003)
            for k in range(3):
                rond(x0 + .775 + k * .078, 1.10, .20, [(.034, 0), (.036, .01), (.036, .20), (.014, .28), (.014, .31)], (.72, .72, .66), n=24), rond(x0 + .775 + k * .078, 1.10, .505, [(.017, 0), (.017, .014), (.001, .016)], ROUGE, n=16)
        # A counter of marble: the slicer, a mincer, jars; above it the knives.
        bloc(1, 3, .98, 1.40, 0, .88, EMAIL, "laque", .006), habille(bloc(.98, 3.02, .94, 1.42, .88, .94, (.74, .72, .69), "laque", .014), veine("marbre", (.30, .30, .32), 5, .54, .62, .2, 0, (1, 1, 3)))
        for k in range(4):
            bloc(1.04 + k * .49, 1.49 + k * .49, .965, .98, .08, .80, (.70, .70, .67), "laque", .012), cadre(1.09 + k * .49, 1.44 + k * .49, .13, .64, .968, (.42, .02, .02), .012, "laque"), tube([(1.16 + k * .49, .95, .72), (1.37 + k * .49, .95, .72)], .009, INOX, "chrome")
        trancheuse(1.36, 1.04, .94)
        with groupe(2.0, 1.12, .94):
            rond(0, 0, 0, [(.07, 0), (.06, .02), (.03, .05), (.03, .13)], INOX, "chrome"), rond(0, .10, .19, [(.060, 0), (.062, .16), (.075, .17), (.075, .20), (.066, .20), (.060, .195), (.001, .195)], INOX, "chrome", 36, math.pi / 2), rond(0, -.02, .23, [(.03, 0), (.035, .05), (.10, .10), (.105, .11)], INOX, "chrome", 36)
            for a in range(9):
                rond(.034 * math.cos(a * TAU / 9), -.093, .19 + .034 * math.sin(a * TAU / 9), [(.007, 0), (.007, .004)], (.50, .06, .05), "mat", 10, math.pi / 2)
            for _ in range(24):
                q = r.uniform(-.035, .035)
                tube(courbe([(q, -.10, .17), (q * 1.1, -.13, .10), (q * 1.4 + r.uniform(-.02, .02), -.13, .02)], 4), .005, teinte(r, (.52, .06, .05)), "laque", 6)
            rond(0, -.12, 0, [(.06, 0), (.09, .012), (.001, .010)], EMAIL)
        for k in range(4):
            x = 2.30 + k * .12
            rond(x, 1.10, .94, [(.045, 0), (.050, .01), (.050, .11), (.040, .13), (.042, .15)], ((.30, .26, .06), (.46, .06, .03), (.62, .44, .10), (.20, .07, .02))[k], n=28), rond(x, 1.10, 1.088, [(.044, 0), (.046, .02), (.001, .024)], LAITON, "chrome", 28)
        balance(2.84, 1.02, .94, (.10, .22, .34), .72)
        bloc(1.10, 2.06, 1.375, 1.395, 1.70, 1.75, (.10, .10, .11), "metal", .004)
        for k, (L, h, g) in enumerate(((.20, .052, "feuille"), (.27, .020, ""), (.23, .026, ""), (.18, .016, ""), (.30, .024, ""), (.17, .045, "feuille"), (.22, .018, ""))):
            couteau(1.19 + k * .13, 1.362, 1.76, L, h, g)
        ardoise(2.18, .74, 1.36, 1.44, .74, 27), cadre(2.15, 2.95, 1.41, 2.21, 1.385, (.40, .05, .04), .022, "laque")
        # Hams and sausages on their rail.
        tube([(0, 1.12, 3.10), (4, 1.12, 3.10)], .016, INOX, "chrome")
        for x in (.5, 1.5, 2.5, 3.5):
            tube([(x, 1.12, 3.10), (x, 1.40, 3.10)], .010, INOX, "chrome")
        for k in range(23):
            x = .10 + k * .165
            tube(courbe([(x, 1.13, 3.08), (x - .012, 1.12, 3.125), (x + .012, 1.11, 3.11), (x, 1.11, 3.06), (x + .010, 1.11, 3.03)], 5), .004, INOX, "chrome", 6)
            if 1 < x < 3:
                # (The hams hang in the window: here, pans of copper, ladles.)
                if k % 3 == 1:
                    R = .105 + .02 * (k % 2)
                    rond(x, 1.10, 2.74, [(R, 0), (R * 1.02, .06), (R * .97, .062), (R * .94, .010), (.001, .008)], (.72, .30, .13), "chrome", 44, math.pi / 2), tube([(x, 1.09, 2.74 + R), (x, 1.09, 3.03)], .010, LAITON, "chrome")
                else:
                    tube([(x, 1.09, 2.72), (x, 1.09, 3.03)], .006, INOX, "chrome", 8), rond(x, 1.08, 2.68, [(.036, 0), (.030, .020), (.001, .026)], INOX, "chrome", 28, math.pi / 2)
            else:
                saucisson(r, x, 1.09, 3.07, r.uniform(.24, .34), r.uniform(.024, .036), corde=.04)
    elif plan == "milieu":
        vitrine(7, 1.1)
        # The cold case: enamel, chrome, two steps of dishes that lean.
        bloc(0, 2.90, .52, 1.0, .06, .44, EMAIL, "laque", .015), bloc(.02, 2.88, .56, 1.0, 0, .06, NOIR)
        for z in (.12, .16, .40):
            tube([(0, .515, z), (2.90, .515, z)], .009, INOX, "chrome")
        lettres("Boucherie  ·  Fromages  ·  Affinage", 1.45, .505, .28, .135, (.45, .02, .02), "laque", "georgiaz", 0, .005)
        bloc(0, 2.90, .97, 1.0, .44, 1.16, (.60, .62, .62), "laque", 0), bloc(0, 2.90, .60, 1.02, 1.16, 1.20, (.72, .70, .66), "laque", .01), tube([(0, .60, 1.18), (2.90, .60, 1.18)], .014, INOX, "chrome"), bloc(.03, 2.87, .62, .635, 1.142, 1.158, (1, .88, .76), "neon", 0), bloc(.03, 2.87, .90, .91, .800, .812, (1, .88, .76), "neon", 0)
        for x in (.0, .965, 1.93, 2.88):
            bloc(x, x + .02, .60, 1.0, .44, 1.17, INOX, "chrome", .003)
        bloc(0, 2.90, .50, 1.0, .435, .455, INOX, "chrome", .004)
        sortes = ["entrecote", "cote", "saucisses", "roti", "tranches", "hache", "entrecote", "saucisses", "cote"]
        for k in range(6):
            x = .175 + k * .322
            for z0, y in ((.52, .60), (.86, .74)):
                s = sortes[(k + (4 if z0 > .6 else 0)) % 9]
                with groupe(x, y, z0, tilt=.95):
                    bloc(-.145, .145, -.06, .20, -.012, 0, (.74, .75, .74), "laque", .005)
                    for q in ((-.147, -.139), (.139, .147)):
                        bloc(*q, -.06, .20, -.012, .014, INOX, "chrome", .003)
                    if s in ("roti", "hache"):
                        viande(r, 0, .07, 0, s, 1.35)
                    else:
                        for v in ((0, .01), (0, .13)) if s == "saucisses" else ((-.068, .015), (.068, .015), (-.066, .125), (.066, .125)):
                            viande(r, *v, 0, s, .95 if s == "saucisses" else .86)
                persil(r, x - .14, y - .035, z0 - .045, .28), prix(r, x + .08, y - .05, z0 - .02, .85)
        for j, z in enumerate((.455, .815)):
            y = .60 if j == 0 else .74
            bloc(1.96, 2.87, y, .98, z, z + .02, TILLEUL, "bois", .003), paillon(r, 1.98, 2.82, y + .02, z + .02, 50)
            for k in range(4):
                coupe(r, 2.075 + k * .225, y + .04, z + .025, .105, (.13, .10, .15, .12)[k], PATES[(k * 2 + j * 3 + 1) % 8], r.uniform(-.08, .08)), prix(r, 2.075 + k * .225, y + .01, z + .155 + .01 * (k % 2), .8)
            if j == 0:
                for k in range(3):
                    meule(r, 2.15 + k * .28, .86, z + .02, .10, .24, (.34, .19, .07))
        # On top: the scale, a dome of glass, jars, bread.
        balance(1.50, .72, 1.20, ROUGE, .88), rond(.24, .78, 1.20, [(.16, 0), (.165, .02), (.001, .022)], TILLEUL, "bois", 44), coupe(r, .24, .74, 1.222, .13, .10, PATES[1]), habille(rond(.24, .78, 1.222, [(.155, 0), (.155, .10), (.13, .17), (.06, .205), (.001, .21)], BLANC, n=44), cristal()), objet(boule(.018, "laque"), (.24, .78, 1.445), LAITON)
        for k in range(3):
            rond(.52 + k * .095, .74, 1.20, [(.036, 0), (.040, .01), (.040, .09), (.033, .10), (.036, .105), (.036, .12), (.001, .122)], ((.46, .05, .03), (.62, .42, .08), (.26, .28, .07))[k], n=28)
        meule(r, 2.42, .80, 1.20, .19, .10, (.34, .19, .07)), meule(r, 2.43, .80, 1.303, .16, .09, (.60, .40, .15)), coupe(r, 2.42, .74, 1.395, .13, .09, PATES[3])
        saucisson(r, 1.92, .72, 1.60, .25, .032, corde=.05), saucisson(r, 2.02, .72, 1.60, .22, .028, corde=.05), saucisson(r, 1.82, .72, 1.60, .28, .030, corde=.05), tube([(1.74, .72, 1.20), (1.74, .72, 1.61), (2.10, .72, 1.61), (2.10, .72, 1.20)], .008, INOX, "chrome")
        personne(r, 1.06, 1.12, (.76, .76, .74), tablier=(.05, .10, .24), rayures=True, coiffe="casquette", moustache=True, poil=(.16, .13, .11), mains=((-.24, -.28, 1.28), (.23, -.30, 1.30)), manches=.5)
        # The block, a cleaver in it.
        for ex in (-1, 1):
            tube([(3.45 + ex * .30, .52, 0), (3.45 + ex * .30, .52, .5)], .045, TILLEUL, "bois", 18), tube([(3.45 + ex * .30, .86, 0), (3.45 + ex * .30, .86, .5)], .045, TILLEUL, "bois", 18)
        for i in range(8):
            for j in range(3):
                bloc(3.05 + i * .10, 3.147 + i * .10, .44, .94, .48 + j * .115, .592 + j * .115, teinte(r, (.50, .30, .14), (.42, .23, .10), (.56, .35, .17)), "bois", .004)
        for z in (.53, .77):
            bloc(3.04, 3.86, .43, .95, z, z + .022, INOX, "metal", .003)
        with groupe(3.24, .56, .845, tilt=.5):
            viande(r, 0, 0, 0, "entrecote", 1.45)
        with groupe(3.62, .60, .83, roll=0):
            prisme([(-.09, -.01), (.10, .06), (.045, .17), (-.13, .10)], 0, .006, INOX, "chrome", .001), tube([(.075, .003, .115), (.21, .003, .185)], .016, (.06, .028, .015), "bois", 12)
        jambon(r, 3.45, .75, 1.98, .60, .06), saucisson(r, 3.18, .75, 1.98, .42, .036), saucisson(r, 3.72, .75, 1.98, .46, .034), saucisson(r, 3.30, .78, 1.98, .30, .030), tube(courbe([(3.03, .93, .78), (3.03, .93, 1.80), (3.06, .82, 1.96), (3.12, .75, 1.975)]) + [(3.78, .75, 1.975)] + courbe([(3.80, .76, 1.975), (3.85, .82, 1.96), (3.88, .93, 1.80), (3.88, .93, .78)]), .012, INOX, "chrome")
        bloc(3.12, 3.78, .50, .88, .16, .19, TILLEUL, "bois", .004), rond(3.62, .66, .19, [(.10, 0), (.13, .16), (.135, .17)], INOX, "metal", 36), rond(3.32, .66, .19, [(.09, 0), (.10, .10), (.09, .11), (.001, .11)], (.72, .72, .68))
    else:
        for x0 in (.04,):
            bloc(x0, x0 + 1.30, .10, .56, .44, .52, TILLEUL, "bois", .008), bloc(x0, x0 + 1.30, .34, .56, .52, .72, TILLEUL, "bois", .008), paillon(r, x0 + .02, x0 + 1.26, .16, .52, 90), paillon(r, x0 + .02, x0 + 1.26, .38, .72, 70)
            g = x0 > 1
            for k in range(3):
                coupe(r, x0 + .23 + k * .42, .24, .53, .17 - .02 * (k % 2), .13, PATES[(k * 3 + g * 4) % 8], r.uniform(-.12, .12)), prix(r, x0 + .23 + k * .42, .15, .57, 1.2)
            meule(r, x0 + .25, .50, .73, .20, .10, (.34, .19, .07), True), meule(r, x0 + 1.06, .50, .73, .19, .10, (.55, .03, .015) if g else (.62, .56, .44), True)
            for q in range(3):
                meule(r, x0 + .66, .46, .73 + q * .092, .155 - q * .015, .088, ((.25, .21, .16), (.60, .40, .15), (.80, .77, .69))[q])
            coupe(r, x0 + .66, .42, 1.008, .11, .075, PATES[2 + g * 4], angle=110, turn=.5)
            for k in range(2):
                for q in range(3):
                    meule(r, x0 + .445 + k * .42, .14, .53 + q * .042, .036, .040, ((.80, .77, .69), (.10, .10, .11), (.72, .40, .14))[(q + k) % 3])
        # On the other side: a ham on its stand, sausage in slices, terrines, wine to go with it.
        bloc(2.66, 3.96, .10, .56, .44, .52, TILLEUL, "bois", .008), jambon(r, 2.88, .40, 1.14, .58, .0), bloc(2.70, 3.08, .30, .50, .52, .55, ACAJOU, "bois", .010), tube([(2.88, .46, .54), (2.88, .46, 1.12)], .012, INOX, "chrome")
        bloc(3.14, 3.92, .32, .56, .52, .70, TILLEUL, "bois", .008), bloc(3.14, 3.52, .13, .30, .52, .545, (.36, .18, .08), "bois", .006)
        for k in range(8):
            rond(3.18 + k * .040, .20, .590, [(.042, 0), (.042, .010), (.001, .010)], (.46, .08, .05), "laque", 26, math.pi / 2 - .25)
        for k in range(3):
            rond(3.62 + k * .125, .20, .52, [(.046, 0), (.052, .008), (.052, .10), (.046, .11), (.050, .135), (.001, .137)], ((.24, .30, .05), (.62, .42, .08), (.40, .12, .05))[k], n=28)
        for k in range(3):
            c = ((.30, .11, .05), (.46, .20, .10), (.10, .12, .20))[k]
            bloc(3.17 + k * .25, 3.40 + k * .25, .36, .52, .70, .79, c, "laque", .012), bloc(3.18 + k * .25, 3.39 + k * .25, .37, .51, .79, .815, ((.52, .24, .14), (.60, .34, .20), (.46, .20, .12))[k], "mat", .010), prix(r, 3.29 + k * .25, .33, .735, .9)
        coupe(r, 3.42, .44, .82, .12, .09, PATES[3]), meule(r, 3.74, .46, .82, .11, .09, (.55, .03, .015))
        tube([(0, .30, 3.08), (4, .30, 3.08)], .016, INOX, "chrome")
        x, k = .10, 0
        while x < 3.94:
            tube(courbe([(x, .31, 3.06), (x - .012, .30, 3.105), (x + .012, .29, 3.09), (x, .29, 3.03)], 5), .005, INOX, "chrome", 6)
            if k % 4 == 1:
                jambon(r, x, .27, 3.06, r.uniform(.56, .66), .05)
            else:
                saucisson(r, x, .28, 3.06, r.uniform(.30, .52), r.uniform(.028, .044), corde=.05)
            x += .165 if k % 4 in (0, 1) else .115
            k += 1
        assombrir(2.0, .50, "fleur", "couenne", "maigre"), vitrine()
