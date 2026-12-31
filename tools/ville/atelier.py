"""Runs in Blender, for one building: makes its three meshes and writes them, ready for the program.
blender --background --python atelier.py -- '{"nom": ..., "graine": ..., "sortie": ..., "apercu": ..., "blend": ...}'"""
import importlib.util
import json
import math
import os
import struct
import sys
import time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import finish
import recettes
import sans_vert
import silhouette
from kit import ENGINE, LAMP, STOREYS, WATER, Mason
from sortes import ACIERS, SUITES, TOURS, de
from styles import STYLES


def encode(a, lod, sort, style):
    """One mesh as the program reads it: y up, in a box one wide and one high, 14 bytes a corner. The
    style goes over the level: a reader that does not know it finds no such level."""
    w, t = sort["large"], sort["haut"]
    p, n = a["p"][:, [0, 2, 1]] * (1, 1, -1) / (w, t, w), a["n"][:, [0, 2, 1]] * (1, 1, -1)
    up = np.where(np.isin(a["mat"], list(STOREYS)), t, w)
    uv = np.column_stack([a["uv"][:, 0] / w, a["uv"][:, 1] / up])
    lo, span = uv.min(0), np.maximum(uv.max(0) - uv.min(0), 1e-6)
    # x, z: 65536 to the width; y: 40960 to the height, 1 and 0 exactly.
    q = np.column_stack([p[:, 0] * 65536 + 32768, p[:, 1] * 40960 + 16384, p[:, 2] * 65536 + 32768])
    n = n / np.abs(n).sum(1, keepdims=True)
    s = np.where(n[:, :2] >= 0, 1.0, -1.0)
    oct_ = np.where(n[:, 2:] < 0, (1 - np.abs(n[:, 1::-1])) * s, n[:, :2])
    rows = np.zeros(len(p), np.dtype([("p", "<u2", 3), ("uv", "<u2", 2), ("n", "i1", 2), ("m", "u1"), ("l", "u1")]))
    rows["p"] = np.clip(np.round(q), 0, 65535)
    rows["uv"] = np.round((uv - lo) / span * 65535)
    rows["n"] = np.round(oct_ * 127)
    rows["m"], rows["l"] = a["mat"], np.round(a["ao"] * 255)
    # (Light a shade apart is one corner.)
    rows["l"] = rows["l"] // 3 * 3
    seen, index = np.unique(rows, return_inverse=True)
    index = index.ravel().reshape(-1, 3)
    index = index[(index[:, 0] != index[:, 1]) & (index[:, 1] != index[:, 2]) & (index[:, 0] != index[:, 2])]
    head = struct.pack("<IIIIffff", sort["numero"], lod | style << 8, len(seen), index.size, *lo, *span)
    body = seen.tobytes() + index.astype("<u2" if len(seen) < 65536 else "<u4").tobytes()
    return head + body + b"\0" * (-len(body) % 4), len(seen), len(index)


def reduire(a, sort):
    """Brings a finished mesh down from the size its recipe draws to that of its kind: all of it narrower, what rises over
    its foot lower. (`brought_down` in plumes.rs does the same to its mouths.)"""
    large, haut, pied = sort["dessin"]
    w, t = sort["large"] / large, (sort["haut"] - pied) / (haut - pied)
    # (Under the ground, the same share of its height as before: the program draws it out from there.)
    down = lambda z: np.where(z > pied, pied + (z - pied) * t, np.where(z < 0, z * sort["haut"] / haut, z))
    p, n = a["p"].astype(float), a["n"].astype(float)
    over = p.reshape(-1, 3, 3)[:, :, 2].mean(1).repeat(3) > pied
    level, floors = np.abs(n[:, 2]) > 0.8, np.isin(a["mat"], list(STOREYS))
    uv = a["uv"].astype(float)
    uv[:, 1] = np.where(level, uv[:, 1] * w, np.where(floors, down(uv[:, 1]), uv[:, 1] * np.where(a["mat"] == ENGINE, w, np.where(over, t, 1.0))))
    uv[:, 0] *= w
    p[:, 2], p[:, :2] = down(p[:, 2]), p[:, :2] * w
    n = n / np.column_stack([np.full(len(n), w)] * 2 + [np.where(over, t, 1.0)])
    a["p"], a["n"], a["uv"] = p, n / np.linalg.norm(n, axis=1, keepdims=True), uv


def signs(a, wide):
    """What a sign of the racks is and says goes in place of its light, which it does not need; its uv, in letters,
    64 to the unit whatever the size of the house (neon_sign in ground_city_neon.wgsl)."""
    s = a["mat"] == ENGINE
    code = np.floor(a["uv"][s, 0] / 1000 + 0.5)
    a["uv"][s] = np.column_stack([a["uv"][s, 0] - 1000 * code, a["uv"][s, 1]]) * wide / 64
    a["ao"][s] = code * 3 / 255


def check(ob, a, sort):
    """What could be wrong with a mesh, in numbers: sides left open, faces against their normals, uv out
    of scale; and where its triangles are."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    open_ = [e for e in bm.edges if len(e.link_faces) == 1]
    loose = len(open_)
    if open_:
        print("  open at:", *(tuple(round(x, 1) for x in (e.verts[0].co + e.verts[1].co) / 2) for e in open_[:: max(1, loose // 6)]))
    bm.free()
    t, uv = a["p"].reshape(-1, 3, 3).astype(float), a["uv"].reshape(-1, 3, 2).astype(float)
    c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(c, axis=1)
    flip = ((a["n"].reshape(-1, 3, 3) * c[:, None]).sum(2) < 0).any(1) & (area > 1e-3)
    d, e = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
    scale = np.abs(d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]) / np.maximum(area, 1e-9)
    big = area > 0.02
    bad = big & ((scale < 0.5) | (scale > 2.0)) & (a["mat"][::3] < LAMP)
    m, half, top = t.mean(1), sort["large"] / 2, sort["toits"] or sort["haut"]
    zone = np.where(m[:, 2] > top - 7, 0, np.where(np.abs(m[:, 0]) > np.abs(m[:, 1]), np.where(m[:, 0] > 0, 2, 4), np.where(m[:, 1] > 0, 3, 1)))
    print("  open sides", loose, "| against normals", int(flip.sum()), "| uv out of scale", f"{100 * area[bad].sum() / area.sum():.1f} %", "| top, -y, +x, +y, -x:", *np.bincount(zone, minlength=5), flush=True)
    if m[:, 2].max() > sort["haut"] * (1.2 if sort.get("marche") else 1.0005) or np.abs(a["p"][:, :2]).max() > sort["large"] / 2 + 0.01:
        print("  OUT OF ITS BOX", a["p"].min(0), a["p"].max(0))
    if flip.any():
        print("  against, at:", *(tuple(round(float(x), 2) for x in q) for q in t[flip][0]), "normals", *(tuple(round(float(x), 2) for x in q) for q in a["n"].reshape(-1, 3, 3)[flip][0]))
    small = area / 2 < (sort["large"] * 0.004) ** 2
    print("  by matter:", *(f"{x} {c}" for x, c in zip(*np.unique(a["mat"][::3], return_counts=True))), "| smaller than", f"{(sort['large'] * 0.004) ** 2:.2f} m2:", int(small.sum()), "| by tenth of the height:", *np.histogram(m[:, 2], 10, (0, sort["haut"]))[0], flush=True)


def thin(k, share, sort):
    """Too many triangles: the least of the details go, small things and those deep in the streets first,
    until about this share of them all has gone."""
    top = sort["toits"] or sort["haut"]
    low = top - 40 if sort["toits"] else 85
    all_ = []
    for heaps in [k.heaps, *k.parts]:
        for name in ("cut", "add", "carve", "last"):
            for q in heaps[name]:
                if all(m == LAMP for _, m, _, _ in q.f):
                    continue
                d = sorted(q.hi[i] - q.lo[i] for i in range(3))
                # (Where people walk nothing is too small.)
                here = 1e4 if sort.get("marche") and q.hi[2] > top else 0.2 if q.hi[2] < low else 1.0
                all_.append((d[2] * d[1] * here, len(all_), sum(len(c[0]) - 2 for c in q.f), heaps[name], q))
    want, gone = share * sum(q[2] for q in all_), 0
    for q in sorted(all_, key=lambda q: q[:2]):
        if gone >= want:
            break
        q[3].remove(q[4])
        gone += q[2]
    # What held on to nothing but what has gone goes with it.
    left = [(q, h[name]) for h in [k.heaps, *k.parts] for name in ("add", "last") for q in h[name]]
    held = [q for h in [k.heaps, *k.parts] for q in h["body"]] or [max((x[0] for x in left), key=lambda q: math.dist(q.lo, q.hi))]
    while held:
        near = [x for x in left if any(x[0].meets(o) for o in held)]
        left = [x for x in left if not any(x is y for y in near)]
        held = [x[0] for x in near]
    for q, heap in left:
        heap.remove(q)


def lay(ob, solids, room, scale):
    """Sets on a finished shell what a recipe only laid on it (k.laid): no union, details for few triangles. Past
    the room there is, the least of them stay out."""
    import bmesh
    size = lambda s: sorted(s.hi[i] - s.lo[i] for i in range(3))
    count = lambda s: sum(len(c) - 2 for c, *_ in s.f)
    kept, spent = [], 0
    for s in sorted(solids, key=lambda s: -size(s)[2] * size(s)[1]):
        if spent + count(s) <= room:
            kept.append(s)
            spent += count(s)
    left = sum(map(count, solids)) - spent
    print("  laid on:", spent, "triangles," if not left else f"triangles, no room for {left} more,", len(ob.data.polygons), "under them")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv, flag = bm.loops.layers.uv["UVMap"], bm.faces.layers.int["flag"]
    new = []
    for s in kept:
        v = [bm.verts.new(p) for p in s.v]
        for c, m, g, own in s.f:
            c = [i for i, j in zip(c, c[1:] + c[:1]) if i != j]
            if bm.faces.get([v[i] for i in c]):
                # (A fold of a mesh made simpler: twice the same triangle.)
                continue
            f = bm.faces.new([v[i] for i in c])
            f.material_index, f[flag] = m - 30, g
            f.normal_update()
            if g == 1 and own is not None:
                for l, q in zip(f.loops, own):
                    l[uv].uv = q
                new.append(f)
                continue
            # (As finish.clean does.)
            n, wall = f.normal, m in STOREYS
            level = abs(n.z) > (0.8 if wall else 0.97)
            e = Vector((1, 0, 0)) if abs(n.z) > 0.999 else Vector((-n.y, n.x, 0)).normalized()
            up = n.cross(e)
            for l in f.loops:
                p = l.vert.co
                l[uv].uv = (p.x, -p.y) if level else (p.dot(e), p.z if wall else p.dot(up))
            new.append(f)
    bmesh.ops.triangulate(bm, faces=new, quad_method="SHORT_EDGE", ngon_method="EAR_CLIP")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


TONES = {}  # those of the style, if it has any (its table: tons)


def material(m, mode):
    """For the pictures only: tones, windows and joints drawn along the uv."""
    name = f"look-{mode}-{m}"
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    nt.nodes.clear()
    new = nt.nodes.new
    out = new("ShaderNodeOutputMaterial")
    uv = new("ShaderNodeUVMap")
    light = new("ShaderNodeAttribute")
    light.attribute_name = "ao"
    tone = {30: (0.44, 0.40, 0.35), 31: (0.35, 0.33, 0.30), 32: (0.50, 0.46, 0.40), 33: (0.42, 0.39, 0.35), 34: (0.40, 0.37, 0.33), 35: (0.55, 0.51, 0.45), 36: (0.46, 0.43, 0.39), 37: (0.15, 0.12, 0.095), 38: (0.25, 0.235, 0.215), 39: (0.22, 0.205, 0.19), 40: (0.4, 0.18, 0.1), 43: (0.012, 0.03, 0.035)}.get(m, (1, 0.8, 0.5))
    tone = TONES.get(m, tone)
    if mode == "uv":
        c = new("ShaderNodeTexChecker")
        c.inputs["Scale"].default_value = 0.25
        c.inputs["Color1"].default_value = (*tone, 1)
        c.inputs["Color2"].default_value = (*(1 - x for x in tone), 1)
        nt.links.new(uv.outputs[0], c.inputs["Vector"])
        color = c.outputs["Color"]
    elif mode == "ao":
        color = light.outputs["Color"]
    if mode != "lit" or m in (LAMP, ENGINE):
        em = new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*tone, 1)
        em.inputs["Strength"].default_value = 1.0 if mode != "lit" else 4.0
        if mode != "lit":
            nt.links.new(color, em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        return mat
    bs = new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.6 if m != WATER else 0.04
    dark = (0.03, 0.035, 0.045)
    # Joints or windows: (across, up, width of the line, its colour).
    a, b, line, c2 = {30: (3, 4, 0.9, dark), 33: (2, 4, 1.1, dark), 31: (8, 4, 0.12, dark), 32: (8, 4, 0.06, None), 34: (6, 4, 0.1, None), 35: (6, 6, 0.06, None), 36: (5, 10, 0.12, None), 39: (4, 4, 0.2, dark), 38: (3, 1, 0.2, dark)}.get(m, (4, 4, 0.0, None))
    k = new("ShaderNodeTexBrick")
    k.offset = 0.5 if m == 32 else 0.0
    k.inputs["Scale"].default_value = 1.0
    k.inputs["Brick Width"].default_value, k.inputs["Row Height"].default_value, k.inputs["Mortar Size"].default_value, k.inputs["Mortar Smooth"].default_value = a, b, line / 2, 0.0
    light_, deep = [tuple(x * f for x in tone) for f in (1.06, 0.9)]
    if m in (30, 33):
        k.inputs["Color1"].default_value = k.inputs["Color2"].default_value = (*dark, 1)
        k.inputs["Mortar"].default_value = (*tone, 1)
    else:
        k.inputs["Color1"].default_value, k.inputs["Color2"].default_value = (*light_, 1), (*deep, 1)
        k.inputs["Mortar"].default_value = (*(c2 or tuple(x * 0.6 for x in tone)), 1)
    nt.links.new(uv.outputs[0], k.inputs["Vector"])
    nt.links.new(k.outputs["Color"], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return mat


def object_of(a, name):
    n = len(a["p"])
    me = bpy.data.meshes.new(name)
    me.from_pydata(a["p"].tolist(), [], np.arange(n).reshape(-1, 3).tolist())
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", a["uv"].ravel())
    me.attributes.new("ao", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.column_stack([a["ao"]] * 3 + [np.ones(n)]).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * (n // 3))
    me.normals_split_custom_set(a["n"].tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def dress(ob, a, mode):
    me = ob.data
    me.materials.clear()
    for m in range(30, 44):
        me.materials.append(material(m, mode))
    me.polygons.foreach_set("material_index", (a["mat"][::3] - 30).astype(np.int32))
    me.update()


def pictures(made, sort, path, size=420):
    """A sheet: lit from the air and from the street, light alone, uv; below, the middle and far meshes."""
    sc = bpy.context.scene
    w, t, roofs = sort["large"], sort["haut"], sort["toits"]
    obs = [object_of(a, f"look{i}") for i, a in enumerate(made)]
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end = 1e5
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 6.5, 0.01, (1.0, 0.9, 0.76)
    sun.matrix_world = Vector((-0.75, -0.35, 0.62)).to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(sun)
    finish.white_sky()
    bg = next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND")
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (0.42, 0.52, 0.68, 1), 0.75
    finish.cycles(24)
    sc.view_settings.look = "AgX - High Contrast"
    sc.cycles.use_denoising, sc.cycles.max_bounces = True, 3
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    block = roofs is not None
    air = (25, 38, 1.75 * w, 0.84 * t) if block else (32, 14, 1.75 * max(t, w), 0.5 * t)
    low = (212, 16, 1.6 * w, 0.62 * t) if block else (215, 24, 2.4 * w, 0.84 * t)
    views = [(0, "lit", air), (0, "lit", low), (0, "ao", air), (0, "uv", (air[0] + 90, *air[1:]) if block else (32, 10, 2.2 * w, 0.2 * t)), (1, "lit", air), (2, "lit", air)]
    if sort["numero"] == 20:
        views[1] = (0, "lit", None)
    tiles = []
    for i, (lod, mode, view) in enumerate(views):
        for j, ob in enumerate(obs):
            ob.hide_render = j != lod
        dress(obs[lod], made[lod], mode)
        sun.hide_render = mode != "lit"
        cam.data.angle = math.radians(35)
        if view is None:
            # From the height of a man.
            eye, aim = Vector((14, 40, t + 1.7)), Vector((-24, -52, t + 1.0))
            cam.data.angle = math.radians(62)
        else:
            yaw, pitch, dist, z = view
            yaw, pitch, aim = math.radians(yaw), math.radians(pitch), Vector((0, 0, z))
            eye = aim + Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * dist
        cam.matrix_world = Matrix.Translation(eye) @ (eye - aim).to_track_quat("Z", "Y").to_matrix().to_4x4()
        sc.view_settings.view_transform = "AgX" if mode == "lit" else "Standard"
        sc.view_settings.look = "AgX - High Contrast" if mode == "lit" else "None"
        sc.render.filepath = f"{path}.{i}.png"
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sc.render.filepath)
        px = np.empty(size * size * 4, np.float32)
        im.pixels.foreach_get(px)
        tiles.append(px.reshape(size, size, 4))
        bpy.data.images.remove(im)
        os.remove(sc.render.filepath)
    sheet = np.vstack([np.hstack(tiles[3:]), np.hstack(tiles[:3])])
    im = bpy.data.images.new("sheet", size * 3, size * 2)
    im.pixels.foreach_set(sheet.ravel())
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()


def whole(ob, most, fine, wide, crust):
    """Cut for the shade, then mended. Splinters cut too often leave sides open: then a little less finely."""
    def torn():
        sides = np.zeros(len(ob.data.edges), np.int32)
        np.add.at(sides, np.array([l.edge_index for l in ob.data.loops]), 1)
        return int((sides == 1).sum())
    bare = ob.data.copy()
    # (Of what was laid on without its back, sides are open from the first.)
    last = 0 if torn() else 6
    for turn in range(last + 1):
        finish.refine(ob, int(most * (1 - 0.07 * turn)), fine, wide, crust)
        finish.mend(ob)
        if turn == last or not torn():
            break
        print("  sides left open:", torn(), "- again, less finely", flush=True)
        if turn < last:
            old, ob.data = ob.data, bare.copy()
            bpy.data.meshes.remove(old)
    bpy.data.meshes.remove(bare)


def recipe(style, name):
    """That of the style's own (recettes_<style>.py, _blocs.py, _tours.py, _quartiers.py), or else the city's said with its table."""
    for m in (f"recettes_{style}{end}" for end in SUITES):
        # (Its own, not a word of that name taken from another file.)
        own = getattr(importlib.import_module(m), name, None) if importlib.util.find_spec(m) else None
        if getattr(own, "__module__", None) == m:
            return own
    return getattr(recettes, name)


def main():
    job = json.loads(sys.argv[sys.argv.index("--") + 1])
    finish.THREADS = 6
    sort, style, begun = de(job["nom"], job["style"]), STYLES[job["style"]], time.time()
    real = sort
    if "dessin" in sort:
        sort = dict(sort, large=sort["dessin"][0], haut=sort["dessin"][1])
    TONES.update(style.get("tons", {}))
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    # Towers and landmarks stand in the crust too: blocks across the street hide their feet.
    # (On the floor of a plancher, only what is next door hides it: `autour`.)
    crust = sort.get("autour") or sort["toits"] or sort.get("croute")
    made, blobs, counts = [], [], []
    for lod in range(3):
        t = [time.time()]
        k = Mason(lod, job["graine"], style)
        k.scale = min(1.0, sort["large"] / 40)
        k.round = k.near and sort.get("ronds", False)
        sans_vert.guetter(k, job["style"], job["nom"])
        recipe(job["style"], job["nom"])(k, sort["params"], job["graine"])
        sans_vert.tailler(k, job["style"], job["nom"])
        most, spent = sort["triangles"][lod], sum(k.spent.values())
        for turn in range(12):
            ob = finish.shell(k, f"{job['nom']}-{lod}")
            finish.clean(ob, k.inlays, k.scale)
            if getattr(k, "laid", None):
                lay(ob, k.laid, int(most * 0.94) - len(ob.data.polygons), k.scale)
            bare = len(ob.data.polygons)
            if bare <= most * (0.94, 0.96, 1.0)[lod]:
                break
            print("  thinned from", bare)
            thin(k, 0.8 * (1 - 0.92 * most / bare) + 0.02, sort)
            finish.drop(ob)
        else:
            raise RuntimeError(f"mesh {lod}: more than {most} triangles whatever is left out")
        t.append(time.time())
        print("  spent:", *(f"{n} {c}" for n, c in sorted(k.spent.items(), key=lambda q: -q[1])[:12]))
        t.append(time.time())
        whole(ob, most, sort["fin"] * (1, 3, 8)[lod], sort["large"], crust)
        t.append(time.time())
        finish.shade(ob)
        a = finish.arrays(ob, finish.occlusion(ob, sort["large"], crust))
        if "autour" in sort:
            # (A pipe or a pane at one corner of a great face would darken all of it.)
            q, s = a["p"].reshape(-1, 3, 3), a["ao"].reshape(-1, 3)
            great = np.linalg.norm(q - np.roll(q, 1, 1), axis=2).max(1) > 5
            s[great] = np.maximum(s[great], .8 * s[great].max(1, keepdims=True))
            a["ao"] = s.ravel()
        if made:
            finish.match(a, made[0], lod == 2, sort["large"])
        t.append(time.time())
        made.append(a)
        check(ob, a, sort)
        if job["style"] in ("neon", "verre", "utopie", "acier", *ACIERS):
            signs(a, sort["large"])
        blobs.append(None)
        print("mesh", lod, "bare", bare, "of", most, "| s:", *(f"{b - a:.1f}" for a, b in zip(t, t[1:])), flush=True)
    # (Once all are made: the middle and far ones take after the near one.)
    sort = real
    for lod, a in enumerate(made):
        if "dessin" in sort:
            reduire(a, sort)
        if job["style"] in ACIERS:
            # (Made simpler, some come out of their box by a hand.)
            a["p"][:, :2] = np.clip(a["p"][:, :2], .01 - sort["large"] / 2, sort["large"] / 2 - .01)
            a["p"][:, 2] = np.minimum(a["p"][:, 2], sort["haut"])
            # (And of what is left of a splinter, the normal is that of its face.)
            q = a["p"].reshape(-1, 3, 3).astype(float)
            f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
            wrong = (a["n"].reshape(-1, 3, 3) * f[:, None]).sum(2).min(1) < 0
            a["n"].reshape(-1, 3, 3)[wrong] = (f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9))[wrong][:, None]
        blobs[lod], corners, tris = encode(a, lod, sort, style["numero"])
        counts.append(tris)
        print("mesh", lod, "triangles", tris, "corners", corners, flush=True)
    # The rule of all towers, whatever their style: widest at the foot, finest at the head; and as wide from afar.
    wide = [silhouette.largeurs(a["p"].tolist(), np.arange(len(a["p"])).reshape(-1, 3).tolist(), sort["haut"]) for a in made]
    print("  width by twentieth of the height:", *(round(x) for x in wide[0][1::3]), flush=True)
    wrong = silhouette.reproches(job["nom"] in TOURS and job["style"] not in ACIERS, wide) if job["nom"] in TOURS or sort["toits"] else []
    for r in wrong:
        print("REFUSED:", r, flush=True)
    if job.get("blend"):
        bpy.ops.wm.save_as_mainfile(filepath=job["blend"], copy=True)
    if job.get("apercu"):
        for ob in list(bpy.data.objects):
            ob.hide_render = True
        pictures(made, sort, job["apercu"])
    if wrong:
        raise RuntimeError("refused: " + " ; ".join(wrong))
    # (Written last and in one go: a file that is there is whole.)
    with open(job["sortie"] + ".tmp", "wb") as f:
        f.write(b"".join(blobs))
    os.replace(job["sortie"] + ".tmp", job["sortie"])
    print("done", json.dumps(dict(triangles=counts, secondes=round(time.time() - begun, 1))), flush=True)


try:
    main()
except BaseException:
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    os._exit(1)
