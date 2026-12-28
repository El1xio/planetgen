"""Ce qui tourne dans Blender pour une matière : modeler le panneau, le mouler par Cycles vu bien de face
(relief, pentes, occlusions, arêtes, pièces), puis lui donner son âge (patine.py)."""
import json
import os
import sys
import time

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PX = 1024


def mesh(p):
    me = bpy.data.meshes.new("panel")
    me.from_pydata(p.v, [], p.f)
    me.polygons.foreach_set("use_smooth", p.smooth)
    for name, data in (("stuff", p.stuff), ("look", p.look), ("own", p.own)):
        me.attributes.new(name, "FLOAT_VECTOR", "FACE").data.foreach_set("vector", np.asarray(data, np.float32).ravel())
    me.update()
    return me


def matter(side, sky):
    """Every signal the ageing needs, as shader outputs: what the part is, how worn an edge, how shut a corner."""
    m = bpy.data.materials.new("signals")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    new = t.nodes.new
    out = new("ShaderNodeOutputMaterial")
    t.links.new(new("ShaderNodeBsdfDiffuse").outputs[0], out.inputs[0])

    def aov(name, socket):
        n = new("ShaderNodeOutputAOV")
        n.aov_name = name
        t.links.new(socket, n.inputs["Color"])
        a = bpy.context.view_layer.aovs.add()
        a.name, a.type = name, "COLOR"

    def attribute(name):
        n = new("ShaderNodeAttribute")
        n.attribute_name = name
        return n.outputs["Vector"]

    def shade(distance, inside=False, lean=None):
        n = new("ShaderNodeAmbientOcclusion")
        n.samples, n.inside = 3, inside
        n.inputs["Distance"].default_value = distance
        if lean:
            n.inputs["Normal"].default_value = lean
            v = new("ShaderNodeCombineXYZ")
            for i, x in enumerate(lean):
                v.inputs[i].default_value = x
            t.links.new(v.outputs[0], n.inputs["Normal"])
        return n.outputs["AO"]

    def three(a, b, c):
        n = new("ShaderNodeCombineXYZ")
        for i, s in enumerate((a, b, c)):
            t.links.new(s, n.inputs[i])
        return n.outputs[0]

    k = side / 24.0
    geo = new("ShaderNodeNewGeometry")
    xyz = new("ShaderNodeSeparateXYZ")
    t.links.new(geo.outputs["Position"], xyz.inputs[0])
    for name in ("stuff", "look", "own"):
        aov(name, attribute(name))
    aov("shut", three(shade(0.30 * k), shade(3.0 * k), shade(4.0 * k, lean=sky)))
    aov("edge", three(shade(0.05 * k, True), shade(0.16 * k, True), xyz.outputs["Z"]))
    aov("turn", geo.outputs["Normal"])
    return m


def cast(p, sky, samples, folder):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    me, side = mesh(p), p.side
    me.materials.append(matter(side, sky))
    # The neighbours are the panel itself: what crosses an edge comes back at the other.
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            o = bpy.data.objects.new("panel", me)
            o.location = (i * side, j * side, 0.0)
            sc.collection.objects.link(o)
    cam = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
    cam.data.type, cam.data.ortho_scale = "ORTHO", side
    cam.data.clip_start, cam.data.clip_end = 0.1, 60.0
    cam.location = (0.5 * side, 0.5 * side, 20.0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    r, c = sc.render, sc.cycles
    r.engine = "CYCLES"
    c.device = "CPU"
    r.threads_mode, r.threads = "FIXED", 6
    r.resolution_x = r.resolution_y = PX
    r.resolution_percentage = 100
    c.use_adaptive_sampling = c.use_denoising = False
    c.max_bounces = 0
    c.pixel_filter_type = "BOX"
    r.image_settings.media_type = "MULTI_LAYER_IMAGE"
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    r.image_settings.color_depth = "32"
    r.film_transparent = False
    got = {}
    # Once with every pixel the mean of what it covers, once with the very middle of it: numbers do not mix.
    for tag, n, width in (("soft", samples, 1.0), ("sharp", 1, 0.01)):
        c.samples, c.filter_width = n, width
        r.filepath = os.path.join(folder, f"{tag}.exr")
        bpy.ops.render.render(write_still=True)
        got[tag] = read(r.filepath)
        os.remove(r.filepath)
    return got


def read(path):
    """The passes of the picture, one part of the file each. Rows from the bottom."""
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(path)
    out, part = {}, 0
    while f.seek_subimage(part, 0):
        spec = f.spec()
        a = np.asarray(f.read_image(part, 0, 0, spec.nchannels, oiio.FLOAT), np.float32).reshape(spec.height, spec.width, spec.nchannels)[::-1]
        for name in ("stuff", "look", "own", "shut", "edge", "turn"):
            order = {c.rsplit(".", 1)[-1]: i for i, c in enumerate(spec.channelnames) if f".{name}." in c or c.startswith(name + ".")}
            if order:
                out[name] = a[..., [order[x] for x in ("RGB" if "R" in order else "XYZ")]].copy()
        part += 1
    f.close()
    return out


def main():
    job = json.loads(sys.argv[sys.argv.index("--") + 1])
    import importlib

    import patine
    dessins = importlib.import_module(job.get("dessins", "dessins"))
    t = time.time()
    if job["nom"] == "grains":
        return patine.grains(job)
    if not os.path.exists(job["moule"]):
        p = getattr(dessins, job["nom"])(job["side"], job["graine"])
        print(f"{len(p.f)} faces, {time.time() - t:.1f} s", flush=True)
        g = cast(p, job["sky"], job["samples"], os.path.dirname(job["moule"]))
        np.savez_compressed(job["moule"] + ".tmp.npz", **{f"{n}_{k}": v.astype(np.float16 if n != "own" else np.float32) for k, d in g.items() for n, v in d.items()})
        os.replace(job["moule"] + ".tmp.npz", job["moule"])
        print(f"cast in {time.time() - t:.0f} s", flush=True)
    patine.age(job)
    print(f"done in {time.time() - t:.0f} s", flush=True)


main()
