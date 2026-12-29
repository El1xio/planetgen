"""The show window: pictures of an architectural style that is only proposed, before its buildings are made for
the program. Runs in Blender; nothing here touches the packs of the program.
  blender --background --factory-startup --python tools/ville/etalage.py -- '{"style": "beton", "vues": ["bloc", "tour", "jour", "nuit"],
          "sortie": "...", "echelle": 100, "grains": 96}'
A style (style_<nom>.py) gives its blocks, its towers, its matters and its views; this file gives what is common:
the graph of the matters, windows, air and abyss, plants, traffic, the city to the horizon, the camera."""
import importlib
import json
import math
import os
import random
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Matrix, Vector
import kit
from kit import LAMP, PI, TAU, UNDER, Mason, Solid

# Matters of the proposals only.
LEAF, GLASS, SKIN, RIB, GLOW, SOIL, WOOD, CAR, TAIL, HEAD, FROST, ACCENT = range(50, 62)
kit.TILE.update({m: 16 for m in range(50, 62)})
DEEP = -2600.0  # how far down the walls go


# ---- The mason, with plants ----

class Crew(Mason):
    def __init__(self, seed, table):
        super().__init__(0, seed, table)
        self.green, self.leafy = [], 1.0  # (leafy: share of the leaves, for what is seen from afar)

    def tree(self, x, y, z, h, r=None):
        self.green.append((*(self.m @ Vector((x, y, z))), h, r or h * 0.42, 0))

    def bush(self, x, y, z, h):
        self.green.append((*(self.m @ Vector((x, y, z))), h, h * 0.8, 1))

    def hedge(self, a, b, z, h, gap=1.6):
        """Bushes in a row, hanging a little over the edge they grow at."""
        l = math.dist(a, b)
        for i in range(max(1, int(l / gap))):
            t, s = (i + self.rnd.random()) / max(1, int(l / gap)), self.rnd.uniform(0.55, 1.25)
            if self.rnd.random() < 0.86:
                self.bush(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z, h * s)

    def skin(self, f, nu, nv, mat, uv=None, close=False, flag=1):
        """A smooth sheet: f(i / nu, j / nv) -> point; with `close` its first and last lines meet. mat may be
        a function of the patch. The sheet is one-sided: give it twice for a thickness."""
        v, faces, at = [], [], {}
        for j in range(nv + 1):
            for i in range(nu + 1):
                if close and i == nu:
                    at[i, j] = at[0, j]
                    continue
                at[i, j] = len(v)
                v.append(f(i / nu, j / nv))
        su, sv = [0.0], [0.0]
        for i in range(nu):
            su.append(su[-1] + math.dist(v[at[i, nv // 2]], v[at[i + 1, nv // 2]]))
        for j in range(nv):
            sv.append(sv[-1] + math.dist(v[at[nu // 3, j]], v[at[nu // 3, j + 1]]))
        for j in range(nv):
            for i in range(nu):
                c = (at[i, j], at[i + 1, j], at[i + 1, j + 1], at[i, j + 1])
                keep = [q for q in range(4) if v[c[q]] != v[c[q - 1]]]
                if len(keep) < 3:
                    continue
                w = [(su[i], sv[j]), (su[i + 1], sv[j]), (su[i + 1], sv[j + 1]), (su[i], sv[j + 1])]
                if uv:
                    w = [uv(a / nu, b / nv) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                m = mat(i, j) if callable(mat) else mat
                if m is not None:
                    faces.append((tuple(c[q] for q in keep), m, flag, [w[q] for q in keep]))
        s = Solid.__new__(Solid)
        s.v, s.f = [self.m @ Vector(p) for p in v], faces
        s.lo = [min(p[q] for p in s.v) for q in range(3)]
        s.hi = [max(p[q] for p in s.v) for q in range(3)]
        self.heaps["add"].append(s)


def mesh_of(k, name):
    """All solids as one mesh, not joined: uv in metres, and to each corner how far it is under the top of its
    face and over its foot (rain runs from there)."""
    solids = [s for h in [k.heaps, *k.parts] for n in ("body", "add", "last") for s in h[n]]
    v, loops, starts, mats, smooth, uvs, drop = [], [], [], [], [], [], []
    for s in solids:
        b = len(v)
        v += [p[:] for p in s.v]
        for c, m, g, uv in s.f:
            p = [s.v[i] for i in c]
            starts.append(len(loops))
            loops += [i + b for i in c]
            mats.append(m - 30)
            smooth.append(g == 1)
            top, low = max(q.z for q in p), min(q.z for q in p)
            drop += [(top - q.z, q.z - low) for q in p]
            if uv is None:
                n = Vector((0, 0, 0))
                for i in range(1, len(p) - 1):
                    n += (p[i] - p[0]).cross(p[i + 1] - p[0])
                n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
                if abs(n.z) > 0.8:
                    uv = [(q.x, q.y) for q in p]
                else:
                    t = Vector((-n.y, n.x, 0)).normalized()
                    uv = [(q.dot(t), q.z) for q in p]
            uvs += uv
    v = np.array(v, np.float32)
    nf, green = len(starts), leaves(k)
    if green is not None:
        gv, gm = green
        n = len(gv) // 3
        loops += range(len(v), len(v) + 3 * n)
        starts += range(len(uvs), len(uvs) + 3 * n, 3)
        mats += gm
        smooth += [False] * n
        uvs += [(0.0, 0.0)] * (3 * n)
        drop += [(0.0, 0.0)] * (3 * n)
        v = np.vstack([v, gv])
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", v.ravel())
    me.loops.add(len(loops))
    me.loops.foreach_set("vertex_index", np.array(loops, np.int32))
    me.polygons.add(len(starts))
    me.polygons.foreach_set("loop_start", np.array(starts, np.int32))
    me.polygons.foreach_set("material_index", np.array(mats, np.int32))
    me.polygons.foreach_set("use_smooth", np.array(smooth, bool))
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    me.attributes.new("drop", "FLOAT2", "CORNER").data.foreach_set("vector", np.array(drop, np.float32).ravel())
    me.update(calc_edges=True)
    print(f"  {name}: {sum(len(c[0]) - 2 for s in solids for c in s.f)} triangles built, {len(starts) - nf} of leaves, {len(k.green)} plants", flush=True)
    return me


def leaves(k):
    """Plants as clouds of small leaves on a few boughs."""
    if not k.green:
        return None
    r = np.random.default_rng(k.seed + 5)
    out, mats = [], []
    for x, y, z, h, w, kind in k.green:
        n = int(min(400, 120 + 28 * h) * k.leafy) if kind == 0 else int(32 * k.leafy)
        if kind == 0:
            c = r.normal(size=(7, 3)) * (w * 0.42, w * 0.42, h * 0.13) + (0, 0, h * 0.68)
            c[0] = (0, 0, h * 0.74)
            size = (w * 0.5, w * 0.5, h * 0.2)
            pick = c[r.integers(0, 7, n)]
            leaf = (0.072 * h + 0.18) / k.leafy ** 0.4
            t = 0.022 * h + 0.05
            q = np.array([(-t, 0, 0), (t, 0, 0), (0, 0, h * 0.75), (0, -t, 0), (0, t, 0), (0, 0, h * 0.75)]) + (x, y, z)
            out.append(q)
            mats += [WOOD - 30] * 2
        else:
            pick, size, leaf = np.array([(0, 0, h * 0.35)]), (w * 0.75, w * 0.75, h * 0.42), 0.24 * h + 0.05
        d = r.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        p = pick + d * size * r.uniform(0.75, 1.08, (n, 1))
        tri = p[:, None] + r.normal(size=(n, 3, 3)) * leaf * 0.62 + (x, y, z)
        out.append(tri.reshape(-1, 3))
        mats += [LEAF - 30] * n
    return np.vstack(out).astype(np.float32), mats


# ---- Words for the graphs of matters ----

class E:
    """A value of a graph, with the arithmetic of numbers."""
    def __init__(self, g, s):
        self.g, self.s = g, s

    def op(self, o, a, b):
        return self.g.math(o, a, b)

    def __add__(self, b): return self.op("ADD", self, b)
    def __radd__(self, b): return self.op("ADD", b, self)
    def __sub__(self, b): return self.op("SUBTRACT", self, b)
    def __rsub__(self, b): return self.op("SUBTRACT", b, self)
    def __mul__(self, b): return self.op("MULTIPLY", self, b)
    def __rmul__(self, b): return self.op("MULTIPLY", b, self)
    def __truediv__(self, b): return self.op("DIVIDE", self, b)
    def __rtruediv__(self, b): return self.op("DIVIDE", b, self)
    def __pow__(self, b): return self.op("POWER", self, b)
    def __gt__(self, b): return self.op("GREATER_THAN", self, b)
    def __lt__(self, b): return self.op("LESS_THAN", self, b)


class Graph:
    def __init__(self, tree):
        self.t = tree
        self.seen = {}

    def node(self, kind, **kw):
        n = self.t.nodes.new(kind)
        for a, b in kw.items():
            setattr(n, a, b)
        return n

    def put(self, sock, x):
        if isinstance(x, E):
            self.t.links.new(x.s, sock)
        elif isinstance(x, (tuple, list)):
            sock.default_value = (*x, 1.0)[:len(sock.default_value)]
        else:
            sock.default_value = x

    def math(self, o, *a, clamp=False):
        n = self.node("ShaderNodeMath", operation=o, use_clamp=clamp)
        for s, x in zip(n.inputs, a):
            self.put(s, x)
        return E(self, n.outputs[0])

    def floor(self, a): return self.math("FLOOR", a)
    def fract(self, a): return self.math("FRACT", a)
    def abs(self, a): return self.math("ABSOLUTE", a)
    def exp(self, a): return self.math("EXPONENT", a)
    def sin(self, a): return self.math("SINE", a)
    def min(self, a, b): return self.math("MINIMUM", a, b)
    def max(self, a, b): return self.math("MAXIMUM", a, b)
    def clamp(self, a): return self.math("ADD", a, 0.0, clamp=True)

    def smooth(self, x, a, b):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        for s, q in zip(n.inputs, (x, a, b, 0.0, 1.0)):
            self.put(s, q)
        return E(self, n.outputs[0])

    def xyz(self, x, y, z=0.0):
        n = self.node("ShaderNodeCombineXYZ")
        for s, q in zip(n.inputs, (x, y, z)):
            self.put(s, q)
        return E(self, n.outputs[0])

    def split(self, v):
        n = self.node("ShaderNodeSeparateXYZ")
        self.put(n.inputs[0], v)
        return [E(self, o) for o in n.outputs]

    def once(self, name, make):
        if name not in self.seen:
            self.seen[name] = make()
        return self.seen[name]

    @property
    def uv(self):
        return self.once("uv", lambda: self.split(E(self, self.node("ShaderNodeUVMap", uv_map="UVMap").outputs[0]))[:2])

    @property
    def at(self):
        """Where one is in the building."""
        return self.once("at", lambda: E(self, self.node("ShaderNodeTexCoord").outputs["Object"]))

    @property
    def world(self):
        return self.once("world", lambda: self.split(E(self, self.node("ShaderNodeNewGeometry").outputs["Position"])))

    @property
    def up(self):
        return self.once("up", lambda: self.split(E(self, self.node("ShaderNodeNewGeometry").outputs["True Normal"]))[2])

    @property
    def own(self):
        """A chance of the building's own."""
        return self.once("own", lambda: self.split(E(self, self.node("ShaderNodeObjectInfo").outputs["Color"]))[0])

    @property
    def drop(self):
        return self.once("drop", lambda: self.split(E(self, self.node("ShaderNodeAttribute", attribute_name="drop").outputs["Vector"]))[:2])

    def ao(self, d, samples=4):
        n = self.node("ShaderNodeAmbientOcclusion", samples=samples)
        self.put(n.inputs["Distance"], d)
        return E(self, n.outputs["AO"])

    def noise(self, p, scale=1.0, detail=3.0, rough=0.55):
        n = self.node("ShaderNodeTexNoise")
        self.put(n.inputs["Vector"], p)
        for s, q in (("Scale", scale), ("Detail", detail), ("Roughness", rough)):
            self.put(n.inputs[s], q)
        return E(self, n.outputs[0])

    def white(self, p):
        """(a chance, three more)"""
        n = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
        self.put(n.inputs["Vector"], p)
        c = self.node("ShaderNodeSeparateColor")
        self.t.links.new(n.outputs["Color"], c.inputs[0])
        return [E(self, n.outputs["Value"])] + [E(self, o) for o in c.outputs]

    def mix(self, f, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for i, q in ((0, f), (6, a), (7, b)):
            self.put(n.inputs[i], q)
        return E(self, n.outputs[2])

    def mix_(self, f, a, b):
        """The same, of numbers."""
        return a + (b - a) * f

    def shade(self, c, f):
        """A colour times a number."""
        return self.mix(1.0, c, self.xyz(f, f, f), "MULTIPLY")

    def bump(self, h, dist, strength=1.0, bevel=0.0):
        n = self.node("ShaderNodeBump")
        self.put(n.inputs["Height"], h)
        self.put(n.inputs["Distance"], dist)
        self.put(n.inputs["Strength"], strength)
        if bevel:
            b = self.node("ShaderNodeBevel", samples=4)
            b.inputs[0].default_value = bevel
            self.t.links.new(b.outputs[0], n.inputs["Normal"])
        return E(self, n.outputs[0])

    def surface(self, color, rough=0.7, metal=0.0, normal=None, glow=None, power=0.0, coat=0.0, spec=0.5, through=0.0):
        n = self.node("ShaderNodeBsdfPrincipled")
        for s, q in (("Base Color", color), ("Roughness", rough), ("Metallic", metal), ("Coat Weight", coat), ("Specular IOR Level", spec)):
            self.put(n.inputs[s], q)
        if normal is not None:
            self.put(n.inputs["Normal"], normal)
        if glow is not None:
            self.put(n.inputs["Emission Color"], glow)
            self.put(n.inputs["Emission Strength"], power)
        out = E(self, n.outputs[0])
        if through:
            t = self.node("ShaderNodeBsdfTranslucent")
            self.put(t.inputs[0], color)
            m = self.node("ShaderNodeMixShader")
            m.inputs[0].default_value = through
            self.put(m.inputs[1], out)
            self.t.links.new(t.outputs[0], m.inputs[2])
            out = E(self, m.outputs[0])
        return out


def windows(g, u, v, cw, ch, sky, frame=0.09, lit=None, warm=(1.0, 0.62, 0.30), cool=(0.75, 0.86, 1.0), dark=(0.018, 0.022, 0.027), metal=(0.06, 0.055, 0.05), blinds=0.25):
    """Rooms behind glass, cell by cell: (colour, roughness, light, its strength, 1 on a frame). Whole flats
    and floors are lit together, brighter under their ceilings."""
    i, j = g.floor(u / cw), g.floor(v / ch)
    fu, fv = g.fract(u / cw), g.fract(v / ch)
    chance, a, b, c = g.white(g.xyz(i, j, g.own * 91.0))
    flat = g.white(g.xyz(g.floor(i / 3.0), j, g.own * 37.0 + 5.0))[0]
    edge = g.max(g.math("MULTIPLY", g.abs(fu - 0.5), 2.0), 0.0) > (1.0 - 2 * frame)
    sill = g.max(fv < 0.12, fv > 0.93)
    on_frame = g.max(edge, sill)
    lit = sky["lit"] if lit is None else lit
    area = g.noise(g.at, 0.018, 1.0)
    on = (chance * 0.45 + flat * 0.55) < (lit * g.smooth(area, 0.3, 0.62) * 1.25)
    blind = (a < blinds) * (fv > (0.35 + 0.5 * b))
    glass = g.mix(blind, g.mix(b, dark, tuple(2.2 * x for x in dark)), (0.30, 0.29, 0.27))
    color = g.mix(on_frame, glass, metal)
    hue = g.mix(g.smooth(c, 0.72, 0.8), g.mix(b, warm, tuple(x * y for x, y in zip(warm, (1.0, 1.18, 1.5)))), cool)
    power = on * (1.0 - on_frame) * (0.25 + 0.75 * fv) * (0.35 + 0.65 * a) * (1.0 - blind * 0.5) * sky["rooms"]
    return color, g.max(on_frame * 0.55, 0.09 + blind * 0.3), hue, power, on_frame


def under(g, sky, stone, warm=(1.0, 0.5, 0.2), lamps=((1.0, 0.36, 0.1), (0.2, 0.75, 0.9))):
    """The walls of the abyss: storeys and galleries for ever, their windows rarer and rarer with the depth, then
    only a few coloured lamps."""
    u, v = g.uv
    z = g.world[2]
    deep = g.smooth(z, -40.0, -900.0)
    big = g.floor(v / 23.0)
    belt = g.white(g.xyz(big, 3.0, g.own * 17.0))
    ledge = g.fract(v / 23.0) < (0.07 + belt[1] * 0.12)
    bay = g.floor(u / 11.0)
    pane = g.white(g.xyz(bay, big, 1.0 + g.own * 11.0))
    rib = g.abs(g.fract(u / 11.0) - 0.5) > (0.42 + 0.06 * pane[2])
    tone = 0.55 + 0.5 * pane[0] - 0.25 * ledge
    run = g.noise(g.xyz(u * 0.5, v * 0.03, 0.0), 1.0, 4.0)
    color = g.mix(g.smooth(run, 0.45, 0.75) * 0.7, stone, tuple(x * 0.35 for x in stone))
    color = g.shade(color, g.max(tone, 0.2) * (1.0 - 0.25 * rib))
    i, j = g.floor(u / 2.6), g.floor(v / 4.0)
    fu, fv = g.fract(u / 2.6), g.fract(v / 4.0)
    inside = (g.abs(fu - 0.5) < 0.27) * (g.abs(fv - 0.52) < 0.2) * (1.0 - ledge) * (1.0 - rib) * (pane[3] > 0.42)
    ch = g.white(g.xyz(i, j, g.own * 53.0))
    share = (0.03 + 0.95 * sky["lit"]) * (1.0 - 0.8 * deep)
    on = inside * (ch[0] < share)
    color = g.mix(inside, color, (0.012, 0.014, 0.017))
    lamp = g.white(g.xyz(g.floor(u / 7.0), g.floor(v / 9.0), 7.0 + g.own * 23.0))
    dot = (g.abs(g.fract(u / 7.0) - 0.5) < 0.10) * (g.abs(g.fract(v / 9.0) - 0.5) < 0.035) * (lamp[0] < 0.05 + 0.07 * deep)
    hue = g.mix(dot, warm, g.mix(lamp[1] > 0.72, lamps[0], lamps[1]))
    h = ledge * 1.0 + rib * 0.6 - inside * 0.4
    return g.surface(color, 0.85, normal=g.bump(h, 1.2, 0.9), glow=hue, power=(on * (0.3 + ch[1]) * 2.4 + dot * 7.0) * sky["deep"])


def air_group(sky, eye):
    """What is between the eye and things: haze thinning with height, brighter toward the sun; and down in the
    streets a mist that takes the last kilometres, glowing from below."""
    t = bpy.data.node_groups.new("air", "ShaderNodeTree")
    t.interface.new_socket("Surface", in_out="INPUT", socket_type="NodeSocketShader")
    t.interface.new_socket("Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
    g = Graph(t)
    a, b = g.node("NodeGroupInput"), g.node("NodeGroupOutput")
    x, y, z = g.world
    dx, dy, dz = x - eye[0], y - eye[1], z - eye[2]
    d = g.math("SQRT", dx * dx + dy * dy + dz * dz)
    h = sky["haze_high"]
    # The mean of exp(-z / h) along the way, z no lower than the deck.
    z1, z0 = g.max(z, 0.0) / h, max(eye[2], 0.0) / h
    z1 = z1 + (g.abs(z1 - z0) < 0.002) * 0.004
    mean = (math.exp(-z0) - g.exp(0.0 - z1)) / (z1 - z0)
    # (Of the way, what is over the deck: under it the mist has its say.)
    far = 1.0 - g.exp(0.0 - d * (1.0 - g.max(0.0 - z, 0.0) / g.max(eye[2] - z, 1.0)) * mean * sky["haze"])
    sx, sy, sz = Vector(sky["sun"]).normalized()
    toward = g.max((dx * sx + dy * sy + dz * sz) / d, 0.0)
    low = sky["mist_from"]
    below = g.max(low - z, 0.0)
    share = below / g.max(eye[2] - z, 1.0)
    mist = 1.0 - g.exp(0.0 - g.min(d * share, 6000.0) * sky["mist"])
    deep = g.smooth(z, low - 40.0, low - 1000.0)
    patches = g.noise(g.xyz(x * 0.004, y * 0.004, z * 0.0015), 1.0, 2.0)
    glow = g.mix(deep, sky["mist_top"], sky["mist_low"])
    glow = g.shade(glow, 0.45 + 1.1 * patches)
    hz = g.mix(toward ** max(6.0, sky.get("glow_tight", 6.0) * 0.8), sky["haze_color"], sky["haze_sun"])

    def veil(s, f, color):
        e = g.node("ShaderNodeEmission")
        g.put(e.inputs[0], color)
        m = g.node("ShaderNodeMixShader")
        g.put(m.inputs[0], f)
        g.put(m.inputs[1], s)
        t.links.new(e.outputs[0], m.inputs[2])
        return E(g, m.outputs[0])
    eye_ray = E(g, g.node("ShaderNodeLightPath").outputs["Is Camera Ray"])
    s = veil(E(g, a.outputs[0]), mist * eye_ray, glow)
    s = veil(s, far * eye_ray, hz)
    g.put(b.inputs[0], s)
    return t


def world(sky):
    """The sky: a gradient, a glow toward the sun, high clouds; under the horizon what the mist gives."""
    w = bpy.data.worlds.new("sky")
    bpy.context.scene.world = w
    t = w.node_tree
    t.nodes.clear()
    g = Graph(t)
    dx, dy, dz = g.split(E(g, g.node("ShaderNodeTexCoord").outputs["Generated"]))
    up = g.max(dz, 0.0)
    c = g.mix(g.math("POWER", up, sky.get("sky_curve", 0.5)), sky["haze_color"], sky["zenith"])
    sx, sy, sz = Vector(sky["sun"]).normalized()
    toward = g.max(dx * sx + dy * sy + dz * sz, 0.0)
    c = g.mix(toward ** sky.get("glow_tight", 5.0) * sky.get("glow", 0.5), c, sky["haze_sun"])
    k = 1.0 / (up + 0.12)
    p = g.xyz(dx * k * sky.get("cloud_long", 1.0), dy * k, 0.3)
    n = g.noise(p, sky.get("cloud_scale", 1.1), 9.0, 0.6)
    thin = g.smooth(n, 1.0 - sky["clouds"], 1.17 - sky["clouds"])
    shadow = g.smooth(g.noise(g.xyz(dx * k * sky.get("cloud_long", 1.0) + sx * 0.12, dy * k + sy * 0.12, 0.3), sky.get("cloud_scale", 1.1), 5.0, 0.6), 0.4, 0.8)
    cl = g.mix(shadow, sky["cloud_lit"], sky["cloud_dark"])
    c = g.mix(thin * g.smooth(up, 0.0, 0.2) * sky.get("cloud_max", 0.85), c, cl)
    if sky.get("stars"):
        s = g.white(g.xyz(g.floor(dx * 420.0), g.floor(dy * 420.0), g.floor(dz * 420.0)))
        c = g.mix((s[0] > 0.9988) * (1.0 - thin) * g.smooth(up, 0.05, 0.4), c, (1.6, 1.7, 2.0))
    # Under the horizon, the far city lost in haze, then the bottom of the streets.
    c = g.mix(g.smooth(dz, -0.12, -0.5), c, tuple(x * 0.5 for x in sky["mist_low"]))
    bg = g.node("ShaderNodeBackground")
    g.put(bg.inputs[0], c)
    bg.inputs[1].default_value = 1.0
    # What lights is not quite what is seen.
    seen = E(g, g.node("ShaderNodeLightPath").outputs["Is Camera Ray"])
    g.put(bg.inputs[1], seen + (1.0 - seen) * sky.get("sky_light", 1.0))
    t.links.new(bg.outputs[0], g.node("ShaderNodeOutputWorld").inputs[0])


# ---- The set ----

class Set:
    """A style, its meshes made once, its matters made for each light."""
    def __init__(self, style):
        self.style, self.meshes, self.rnd = style, {}, random.Random(11)

    def mesh(self, make, *a):
        key = (make.__name__, *a)
        if key not in self.meshes:
            t = time.time()
            k = Crew(a[0] if a else 1, self.style.TABLE)
            make(k, *a)
            me = mesh_of(k, "-".join(map(str, key)))
            for i in range(30, 62):
                me.materials.append(None)
            self.meshes[key] = me
            print(f"    in {time.time() - t:.1f} s")
        return self.meshes[key]

    def add(self, me, x=0.0, y=0.0, z=0.0, turn=0.0, scale=1.0, own=None):
        ob = bpy.data.objects.new(me.name, me)
        ob.color = (self.rnd.random() if own is None else own, 0.0, 0.0, 1.0)
        ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Diagonal((*((scale,) * 3 if isinstance(scale, (int, float)) else scale), 1.0))
        bpy.context.scene.collection.objects.link(ob)
        return ob

    def clear(self):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob)

    def dress(self, sky, eye):
        for m in list(bpy.data.materials):
            bpy.data.materials.remove(m)
        for t in list(bpy.data.node_groups):
            bpy.data.node_groups.remove(t)
        air = air_group(sky, eye)
        used = set()
        for me in self.meshes.values():
            a = np.empty(len(me.polygons), np.int32)
            me.polygons.foreach_get("material_index", a)
            used |= set(np.unique(a).tolist())
        for i in sorted(used):
            mat = bpy.data.materials.new(f"{i + 30}")
            t = mat.node_tree
            t.nodes.clear()
            g = Graph(t)
            s = self.style.matter(g, i + 30, sky) or common(g, i + 30, sky)
            n = g.node("ShaderNodeGroup")
            n.node_tree = air
            g.put(n.inputs[0], s)
            out = g.node("ShaderNodeOutputMaterial")
            t.links.new(n.outputs[0], out.inputs["Surface"])
            for me in self.meshes.values():
                me.materials[i] = mat


def common(g, m, sky):
    """Matters all styles share."""
    if m == LEAF:
        n = g.noise(g.at, 0.35, 2.0)
        r = g.white(g.xyz(g.floor(g.split(g.at)[0] * 1.5), g.floor(g.split(g.at)[1] * 1.5), g.floor(g.split(g.at)[2] * 1.5)))[0]
        c = g.mix(n, (0.028, 0.060, 0.016), (0.10, 0.125, 0.035))
        return g.surface(g.shade(c, 0.6 + 0.8 * r), 0.6, spec=0.25, through=0.25)
    if m == WOOD:
        return g.surface((0.05, 0.04, 0.03), 0.9)
    if m == SOIL:
        return g.surface(g.mix(g.noise(g.at, 0.8), (0.035, 0.05, 0.018), (0.075, 0.075, 0.035)), 0.95)
    if m == LAMP:
        return g.surface((0.5, 0.45, 0.4), 0.5, glow=sky["lamp"], power=sky["lamps"])
    if m == CAR:
        r = g.own
        return g.surface(g.mix(r > 0.7, g.mix(r > 0.35, (0.35, 0.34, 0.32), (0.06, 0.065, 0.07)), (0.42, 0.13, 0.04)), 0.3, 0.3, coat=0.5)
    if m == GLASS:
        return g.surface((0.02, 0.028, 0.034), 0.08, coat=0.4, glow=(1.0, 0.75, 0.45), power=0.35 * sky["rooms"])
    if m in (TAIL, HEAD):
        return g.surface((0.1, 0.1, 0.1), 0.5, glow=(1.0, 0.10, 0.03) if m == TAIL else (1.0, 0.9, 0.75), power=sky["cars"])
    if m == kit.WATER:
        u, v = g.uv
        return g.surface((0.006, 0.014, 0.016), 0.03, normal=g.bump(g.noise(g.at, 0.7, 2.0), 0.03))
    return g.surface((0.3, 0.3, 0.3), 0.8)


def car(k, s):
    """A flying craft, seen small."""
    r = random.Random(s)
    l, w, h = r.uniform(5, 7.5), r.uniform(2.1, 2.7), r.uniform(1.2, 1.7)
    if s % 5 == 0:
        l, w, h = 22, 5, 4.4
    k.loft([(kit.soft(0, 0, l * 0.9, w * 0.8, w * 0.3, 2), 0), (kit.soft(0, 0, l, w, w * 0.4, 2), h * 0.35), (kit.soft(-l * 0.03, 0, l * 0.92, w * 0.92, w * 0.35, 2), h * 0.55), (kit.soft(-l * 0.08, 0, l * 0.5, w * 0.6, w * 0.25, 2), h)], [CAR, CAR, GLASS if s % 5 else CAR], CAR, CAR, (1,))
    if s % 5 == 0:
        # A bus: its windows, its roof plant, its keel, two pods.
        for y in (-1, 1):
            for i in range(7):
                x = -l * 0.36 + l * 0.105 * i
                k.box(x, x + l * 0.08, y * w * 0.485 - 0.15, y * w * 0.485 + 0.15, h * 0.42, h * 0.72, GLASS)
            k.box(-l * 0.44, -l * 0.18, y * w * 0.56 - 0.5, y * w * 0.56 + 0.5, h * 0.05, h * 0.32, kit.TRIM)
        k.box(-l * 0.30, -l * 0.02, -w * 0.16, w * 0.16, h * 0.95, h * 1.1, kit.TRIM)
        k.box(l * 0.02, l * 0.20, -w * 0.12, w * 0.12, h * 0.95, h * 1.04, GLASS)
        k.box(-l * 0.40, l * 0.34, -w * 0.10, w * 0.10, -h * 0.12, h * 0.1, kit.TRIM)
    k.box(l * 0.46, l * 0.53, -w * 0.38, w * 0.38, h * 0.26, h * 0.42, HEAD)
    k.box(-l * 0.53, -l * 0.46, -w * 0.38, w * 0.38, h * 0.26, h * 0.42, TAIL)


def lane(st, a, b, gap, seed, spread=1.5):
    """A string of craft from a to b."""
    r = random.Random(seed)
    a, b = Vector(a), Vector(b)
    d = b - a
    x, l = r.uniform(0, gap), d.length
    turn = math.atan2(d.y, d.x)
    while x < l:
        p = a + d * (x / l) + Vector([r.gauss(0, spread) for _ in range(3)])
        st.add(st.mesh(car, r.randrange(1, 11)), *p, turn, r.uniform(0.9, 1.15))
        x += gap * r.choice((0.35, 0.5, 0.8, 1.2, 2.2))


def city(st, pitch, blocks, towers, near, seed, reach=24, keep=(), wells=(), hills=16.0, free=None, front=-99, links=None):
    """Blocks to the horizon round a district laid out by hand: `near` gives {(i, j): (mesh, turn, z)}; towers,
    a list of meshes for the far clusters; keep: places left empty, wells: the same, for good."""
    r = random.Random(seed)

    def lift(i, j):
        # The crust has hills and dales of its own.
        return hills * (math.sin(i * 0.55 + seed) * math.cos(j * 0.47 + seed * 2) + 0.4 * math.sin(i * 1.7 + j * 1.3))
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            if (i, j) in wells or (i, j) in keep:
                continue
            if links and max(abs(i), abs(j)) < 9:
                for dx, dy in ((1, 0), (0, 1)):
                    if r.random() < 0.55 and not any(p in wells or p in keep for p in ((i, j), (i + dx, j + dy))):
                        for _ in range(r.choice((1, 1, 2, 3))):
                            off = r.uniform(-38, 38)
                            st.add(links, (i + dx / 2) * pitch + dy * off, (j + dy / 2) * pitch + dx * off, r.choice((44, 30, 4, -30, -70, -140, -240)), PI / 2 * dy + PI * r.randrange(2))
            if (i, j) in near:
                me, turn, z = near[i, j]
                st.add(me, i * pitch, j * pitch, z + (0 if me in towers else lift(i, j)), turn)
                continue
            q = max(abs(i), abs(j))
            c = math.sin(i * 0.41 + seed) + math.sin(j * 0.37 + i * 0.13) + math.sin((i - j) * 0.21)
            if q > 4 and j > front and c > 1.7 and r.random() < 0.42 and towers:
                s = r.uniform(0.65, 1.15)
                st.add(r.choice(towers), i * pitch, j * pitch, 0, r.randrange(4) * PI / 2, (s ** 0.5, s ** 0.5, s))
            elif q > 3 and j > front and towers and r.random() < 0.035:
                # Something between a block and a tower, here and there.
                s = r.uniform(0.30, 0.48)
                st.add(r.choice(towers), i * pitch, j * pitch, 0, r.randrange(4) * PI / 2, (0.62, 0.62, s))
            elif r.random() > 0.012:
                st.add(r.choice(blocks), i * pitch, j * pitch, lift(i, j) + r.uniform(-4, 4), r.choice(free) if free else r.randrange(4) * PI / 2)


def shoot(st, sky, view, path, size, samples):
    """One picture. view: eye, aim, angle (degrees across)."""
    sc = bpy.context.scene
    eye, aim = Vector(view["eye"]), Vector(view["aim"])
    st.dress(sky, eye)
    for w in list(bpy.data.worlds):
        bpy.data.worlds.remove(w)
    world(sky)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.clip_end, cam.data.clip_start = 6e4, 1.0
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.angle = math.radians(view["angle"])
    cam.data.shift_y = view.get("shift", 0.0)
    cam.matrix_world = Matrix.Translation(eye) @ (eye - aim).to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = sky["sun_power"], math.radians(sky.get("sun_wide", 0.6)), sky["sun_color"]
    sun.matrix_world = Vector(sky["sun"]).to_track_quat("Z", "Y").to_matrix().to_4x4()
    sc.collection.objects.link(sun)
    sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "OPTIX"
    p.refresh_devices()
    for d in p.devices:
        d.use = d.type == "OPTIX"
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.adaptive_threshold = "GPU", samples, True, 0.02
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 5, 3, 3, 3, 6
    c.sample_clamp_indirect = 4.0
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_use_gpu, c.denoising_prefilter, c.denoising_quality = True, "FAST", "BALANCED"
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = sky.get("look", "AgX - Medium High Contrast")
    sc.view_settings.exposure = view.get("exposure", sky.get("exposure", 0.0))
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format = "PNG"
    bloom(sc, sky.get("bloom", 0.25), sky.get("bloom_from", 1.5))
    sc.render.filepath = path
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"picture {path} in {time.time() - t:.0f} s", flush=True)
    for o in (cam, sun):
        bpy.data.objects.remove(o)


def bloom(sc, strength, start):
    t = bpy.data.node_groups.new("finish", "CompositorNodeTree")
    t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    a, gl, out = t.nodes.new("CompositorNodeRLayers"), t.nodes.new("CompositorNodeGlare"), t.nodes.new("NodeGroupOutput")
    for name, x in (("Type", "Bloom"), ("Quality", "High"), ("Threshold", start), ("Strength", strength), ("Size", 0.5)):
        if name in gl.inputs:
            gl.inputs[name].default_value = x
    t.links.new(a.outputs["Image"], gl.inputs["Image"])
    t.links.new(gl.outputs["Image"], out.inputs[0])
    sc.compositing_node_group = t


def main():
    job = json.loads(sys.argv[sys.argv.index("--") + 1])
    style = importlib.import_module("style_" + job["style"])
    os.makedirs(job["sortie"], exist_ok=True)
    st = Set(style)
    share = job.get("echelle", 100) / 100
    for name in job["vues"]:
        done = os.path.join(job["sortie"], f"{job['style']}_{name}.png")
        # (Begun again after a stop: what is made since `depuis`, a time in seconds, stays.)
        if os.path.exists(done) and os.path.getmtime(done) > job.get("depuis", 1e12):
            continue
        st.clear()
        sky, view, size = style.VUES[name](st)
        view.update(job.get("oeil", {}))
        shoot(st, sky, view, done, [int(x * share) for x in size], job.get("grains", 96))
    if job.get("blend"):
        bpy.ops.wm.save_as_mainfile(filepath=job["blend"], copy=True)


if __name__ == "__main__":
    try:
        # (The one the styles import, not a second one.)
        importlib.import_module("etalage").main()
    except BaseException:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
