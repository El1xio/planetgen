"""The shop window: pictures of a style that is only proposed (style_<nom>.py), before any of it goes to the
program. Its buildings are said with the same mason (kit.py), but stand as heaps, nothing cut or merged; its
matters are shaders, its canyons bottomless, its air analytic (in the shaders: clean edges, no noise).
blender --background --factory-startup --python vitrine.py -- neon bloc,tour sortie-%.png [--large 1600] [--grains 200]
A style module gives MATTERS {number: (family, parameters)}, MOODS {name: air and light}, VIEWS {name: function
of a Stage} and its recipes."""
import importlib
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
from kit import Mason

ABYSS = -2600.0  # where the walls end, long since out of sight


# ---- Shaders, written as sums ----

class V:
    """A socket one can reckon with."""
    def __init__(self, n, s):
        self.n, self.s = n, s

    def __add__(self, o): return self.n.math("ADD", self, o)
    __radd__ = __add__
    def __sub__(self, o): return self.n.math("SUBTRACT", self, o)
    def __rsub__(self, o): return self.n.math("SUBTRACT", o, self)
    def __mul__(self, o): return self.n.math("MULTIPLY", self, o)
    __rmul__ = __mul__
    def __truediv__(self, o): return self.n.math("DIVIDE", self, o)
    def __rtruediv__(self, o): return self.n.math("DIVIDE", o, self)
    def __lt__(self, o): return self.n.math("LESS_THAN", self, o)
    def __gt__(self, o): return self.n.math("GREATER_THAN", self, o)
    def __pow__(self, o): return self.n.math("POWER", self, o)
    def floor(self): return self.n.math("FLOOR", self)
    def fract(self): return self.n.math("FRACT", self)
    def abs(self): return self.n.math("ABSOLUTE", self)
    def clamp(self): return self.n.math("ADD", self, 0.0, clamp=True)


class Net:
    def __init__(self, tree):
        self.t = tree

    def node(self, kind, **kw):
        q = self.t.nodes.new(kind)
        for a, b in kw.items():
            setattr(q, a, b)
        return q

    def put(self, socket, x):
        if isinstance(x, V):
            self.t.links.new(x.s, socket)
        elif isinstance(x, (tuple, list)) and socket.type == "RGBA":
            socket.default_value = (*x[:3], 1.0)
        else:
            socket.default_value = x

    def math(self, op, a, b=None, c=None, clamp=False):
        q = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b, c)):
            if x is not None:
                self.put(q.inputs[i], x)
        return V(self, q.outputs[0])

    def vmath(self, op, a, b=None, out="Vector"):
        q = self.node("ShaderNodeVectorMath", operation=op)
        self.put(q.inputs[0], a)
        if b is not None:
            self.put(q.inputs[1], b)
        return V(self, q.outputs[out])

    def vec(self, x=0.0, y=0.0, z=0.0):
        q = self.node("ShaderNodeCombineXYZ")
        for i, a in enumerate((x, y, z)):
            self.put(q.inputs[i], a)
        return V(self, q.outputs[0])

    def split(self, v):
        q = self.node("ShaderNodeSeparateXYZ")
        self.put(q.inputs[0], v)
        return [V(self, o) for o in q.outputs]

    def mix(self, t, a, b, blend="MIX"):
        """Of two colours."""
        q = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend, clamp_factor=True)
        self.put(q.inputs[0], t)
        self.put(q.inputs[6], a)
        self.put(q.inputs[7], b)
        return V(self, q.outputs[2])

    def lerp(self, t, a, b):
        return a + (b - a) * t if isinstance(b, V) or isinstance(a, V) else t * (b - a) + a

    def step(self, a, b, x):
        """Smoothly from 0 to 1 while x goes from a to b."""
        q = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(q.inputs[0], x)
        q.inputs[1].default_value, q.inputs[2].default_value = a, b
        return V(self, q.outputs[0])

    def white(self, v, w=None):
        q = self.node("ShaderNodeTexWhiteNoise", noise_dimensions="4D" if w is not None else "3D")
        self.put(q.inputs["Vector"], v)
        if w is not None:
            self.put(q.inputs["W"], w)
        return V(self, q.outputs["Value"]), V(self, q.outputs["Color"])

    def noise(self, v, scale=1.0, detail=3.0, rough=0.55, warp=0.0):
        q = self.node("ShaderNodeTexNoise")
        self.put(q.inputs["Vector"], v)
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value, q.inputs["Roughness"].default_value, q.inputs["Distortion"].default_value = scale, detail, rough, warp
        return V(self, q.outputs[0])

    def attr(self, name, out="Fac"):
        return V(self, self.node("ShaderNodeAttribute", attribute_name=name).outputs[out])

    def ramp(self, x, stops, sharp=False):
        q = self.node("ShaderNodeValToRGB")
        q.color_ramp.interpolation = "CONSTANT" if sharp else "LINEAR"
        while len(q.color_ramp.elements) < len(stops):
            q.color_ramp.elements.new(0.5)
        for e, (p, c) in zip(q.color_ramp.elements, stops):
            e.position, e.color = p, (*c, 1)
        self.put(q.inputs[0], x)
        return V(self, q.outputs[0])


class Dyer:
    """Makes the matters of a style for one mood."""
    def __init__(self, style, mood, eye):
        self.style, self.mood, self.eye = style, mood, eye
        self.made = {}
        self.air = self.make_air()

    # ---- The air ----
    def make_air(self):
        """A group: what is seen, behind the air between: haze over the city, mist in the deep that has its
        own light."""
        m = self.mood
        g = bpy.data.node_groups.new("air", "ShaderNodeTree")
        g.interface.new_socket("in", in_out="INPUT", socket_type="NodeSocketShader")
        g.interface.new_socket("out", in_out="OUTPUT", socket_type="NodeSocketShader")
        n = Net(g)
        a, b = n.node("NodeGroupInput"), n.node("NodeGroupOutput")
        pos = V(n, n.node("ShaderNodeNewGeometry").outputs["Position"])
        ray = n.vmath("SUBTRACT", pos, tuple(self.eye))
        dist = n.vmath("LENGTH", ray, out="Value")
        dx, dy, dz = n.split(ray)
        z1, z0 = n.split(pos)[2], self.eye.z
        thick = []
        for density, height, base in (m["haze"], m["mist"]):
            f0 = math.exp(-(z0 - base) / height)
            f1 = n.math("EXPONENT", (z1 - base) * (-1.0 / height))
            safe = n.math("MAXIMUM", dz.abs(), 0.5) * n.math("SIGN", dz + 1e-4)
            thick.append(dist * density * ((f0 - f1) * height / safe).abs())
        t1, t2 = thick
        see = n.math("EXPONENT", (t1 + t2) * -1.0)
        far = self.sky(n, n.vmath("NORMALIZE", ray), True)
        if "quarters" in m:
            # The haze takes the colour of the lights under it, quarter by quarter.
            a_, b_ = m["quarters"]
            local = n.mix(n.step(0.36, 0.64, n.noise(n.vmath("MULTIPLY", pos, (1.0, 1.0, 0.4)), 1 / 520, 2)), a_, b_)
            far = n.mix(n.step(420.0, 40.0, z1) * n.step(3800.0, 900.0, dist), far, local)
        color = n.mix(t2 / (t1 + t2 + 1e-9), far, self.deep(n, pos))
        e = n.node("ShaderNodeEmission")
        n.put(e.inputs["Color"], color)
        q = n.node("ShaderNodeMixShader")
        cam = V(n, n.node("ShaderNodeLightPath").outputs["Is Camera Ray"])
        n.put(q.inputs[0], (1.0 - see) * cam)
        g.links.new(a.outputs[0], q.inputs[1])
        g.links.new(e.outputs[0], q.inputs[2])
        g.links.new(q.outputs[0], b.inputs[0])
        return g

    def deep(self, n, pos):
        """The light of the deep: patches of unlike glow."""
        m = self.mood
        p = n.vmath("MULTIPLY", pos, (1.0, 1.0, 0.25))
        t = n.step(0.35, 0.68, n.noise(p, 1 / 260, 2))
        x, y, z = n.split(pos)
        glow = n.mix(t, m["deep"][0], m["deep"][1])
        # (It wells up from under: dimmer above.)
        return n.mix(n.step(*m.get("well", (60.0, -260.0)), z), m.get("lid", tuple(c * 0.25 for c in m["deep"][0])), glow)

    def sky(self, n, d, fog=False):
        """What is behind everything, by direction; the haze takes its colour from the foot of it."""
        m = self.mood
        x, y, z = n.split(d)
        s = Vector(m["sun"]).normalized()
        flat = Vector((s.x, s.y, 0.05)).normalized()
        near = n.math("MAXIMUM", n.vmath("DOT_PRODUCT", d, tuple(flat if fog else s), out="Value"), 0.0)
        foot = n.mix(near ** m.get("spread", 5.0), m["foot"], m["glow"])
        if fog:
            return foot
        up = n.math("MAXIMUM", z, 0.0)
        c = n.mix(n.step(0.0, 1.0, up ** 0.55), foot, m["top"])
        # Clouds: long flat banks, lit from the side of the sun.
        flatv = n.vec(x / (up + 0.12), y / (up + 0.12), 0.0)
        q = n.noise(flatv, m.get("cloud", 0.6), 7, 0.58, 0.4)
        lit = n.mix(near ** 2.0, m["cloud1"], m["cloud2"])
        c = n.mix(n.step(0.44, 0.66, q) * n.step(0.0, 0.10, up) * m.get("cover", 0.8), c, lit)
        return c

    def world(self):
        w = bpy.data.worlds.new("sky")
        bpy.context.scene.world = w
        n = Net(w.node_tree)
        w.node_tree.nodes.clear()
        d = V(n, n.node("ShaderNodeTexCoord").outputs["Generated"])
        cam = V(n, n.node("ShaderNodeLightPath").outputs["Is Camera Ray"])
        bg = n.node("ShaderNodeBackground")
        n.put(bg.inputs[0], self.sky(n, d))
        n.put(bg.inputs[1], cam * (1.0 - self.mood["fill"]) + self.mood["fill"])
        n.t.links.new(bg.outputs[0], n.node("ShaderNodeOutputWorld").inputs[0])

    # ---- The matters ----
    def __call__(self, m):
        if m not in self.made:
            family, more = self.style.MATTERS[m]
            mat = bpy.data.materials.new(f"{m}-{family}")
            mat.node_tree.nodes.clear()
            n = Net(mat.node_tree)
            out, air = n.node("ShaderNodeOutputMaterial"), n.node("ShaderNodeGroup", node_tree=self.air)
            sh, sampled, *cover = getattr(self, family)(n, **more)
            n.t.links.new(sh, air.inputs[0])
            seen = air.outputs[0]
            if cover:
                # (Where a card is clear, the air before it is clear too: it is reckoned with what lies behind.)
                q = n.node("ShaderNodeMixShader")
                n.put(q.inputs[0], cover[0])
                n.t.links.new(n.node("ShaderNodeBsdfTransparent").outputs[0], q.inputs[1])
                n.t.links.new(seen, q.inputs[2])
                seen = q.outputs[0]
            n.t.links.new(seen, out.inputs[0])
            # (Only true lamps are aimed at; the glow of windows and of the air is met by chance.)
            mat.cycles.emission_sampling = "FRONT_BACK" if sampled else "NONE"
            self.made[m] = mat
        return self.made[m]

    def base(self, n):
        uv = n.split(V(n, n.node("ShaderNodeUVMap").outputs[0]))
        return uv[0], uv[1], n.attr("own"), V(n, n.node("ShaderNodeObjectInfo").outputs["Random"])

    def finish(self, n, color, rough, metal, height=None, glow=None, spec=0.5, wear=0.25, dirt=0.55, tilt=None, near=True):
        """The body of most matters: grime where light does not come, bright worn edges, relief, glow."""
        geo = n.node("ShaderNodeNewGeometry")
        if dirt:
            ao = n.node("ShaderNodeAmbientOcclusion", samples=3)
            ao.inputs["Distance"].default_value = 7.0
            shade = V(n, ao.outputs["AO"])
            color = n.mix((1.0 - shade) * dirt, color, tuple(c for c in self.style.GRIME))
        bs = n.node("ShaderNodeBsdfPrincipled")
        normal = None
        if height is not None:
            bump = n.node("ShaderNodeBump")
            bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 1.0, 1.0
            n.put(bump.inputs["Height"], height)
            normal = V(n, bump.outputs[0])
        if wear:
            bev = n.node("ShaderNodeBevel", samples=3)
            bev.inputs["Radius"].default_value = 0.22
            edge = n.step(0.985, 0.85, n.vmath("DOT_PRODUCT", V(n, bev.outputs[0]), V(n, geo.outputs["Normal"]), out="Value"))
            pos = V(n, geo.outputs["Position"])
            edge = edge * n.step(0.35, 0.62, n.noise(pos, 0.35, 4))
            color = n.mix(edge * wear, color, self.style.WORN)
            rough = n.lerp(edge * wear, rough, 0.35) if isinstance(rough, V) else edge * wear * (0.35 - rough) + rough
        if tilt is not None:
            normal = n.vmath("NORMALIZE", n.vmath("ADD", V(n, geo.outputs["Normal"]) if normal is None else normal, tilt))
        n.put(bs.inputs["Base Color"], color)
        lift = self.mood.get("lift", 0.0)
        if lift:
            # Daylight that found its way down, wall to wall, further than the bounces reckoned here.
            z = n.split(V(n, geo.outputs["Position"]))[2]
            e = n.math("EXPONENT", n.math("MINIMUM", z - 30.0, 0.0) / 330.0) * n.step(90.0, -60.0, z) * lift
            n.put(bs.inputs["Emission Color"], n.mix(0.35, color, self.mood["foot"], "MULTIPLY"))
            n.put(bs.inputs["Emission Strength"], e)
        n.put(bs.inputs["Roughness"], rough)
        n.put(bs.inputs["Metallic"], metal)
        bs.inputs["Specular IOR Level"].default_value = spec
        if normal is not None:
            n.put(bs.inputs["Normal"], normal)
        if glow is None:
            return bs.outputs[0], False
        # (Its light is seen by the eye and by mirrors only: no noise.)
        lp = n.node("ShaderNodeLightPath")
        eye = n.math("MAXIMUM", V(n, lp.outputs["Is Camera Ray"]), V(n, lp.outputs["Is Glossy Ray"]))
        e = n.node("ShaderNodeEmission")
        n.put(e.inputs["Color"], glow[0])
        n.put(e.inputs["Strength"], glow[1] * (eye * 0.75 + 0.25))
        add = n.node("ShaderNodeAddShader")
        n.t.links.new(bs.outputs[0], add.inputs[0])
        n.t.links.new(e.outputs[0], add.inputs[1])
        return add.outputs[0], False

    def cells(self, n, u, v, w, h):
        """A grid: the number of the cell and where in it, in metres."""
        cu, cv = (u / w).floor(), (v / h).floor()
        return cu, cv, u - cu * w, v - cv * h

    def streaks(self, n, u, v, own):
        """Rain and rust have run down it."""
        p = n.vec(u * 0.9, v * 0.035, own * 37.0)
        return n.step(0.46, 0.74, n.noise(p, 1.0, 4, 0.6))

    def panels(self, n, u, v, own, color, panel, joint, jitter, streak, stain):
        """Sheets with joints, no two of a tone: colour and relief."""
        w, h = panel
        row = (v / h).floor()
        cu, cv, x, y = self.cells(n, u + n.white(n.vec(row, own * 91.0, 3.0))[0] * w, v, w, h)
        r = n.white(n.vec(cu, cv, own * 53.0))[0]
        gap = n.math("MINIMUM", n.math("MINIMUM", x, w - x), n.math("MINIMUM", y, h - y))
        line = n.step(joint, joint * 0.4, gap)
        c = n.mix(1.0, color, n.ramp(r, ((0.0, (1 - jitter,) * 3), (1.0, (1 + jitter,) * 3))), "MULTIPLY")
        big = n.noise(n.vec(u, v, own * 11.0), 0.045, 4)
        c = n.mix(n.step(0.42, 0.75, big) * stain, c, self.style.STAIN)
        c = n.mix(self.streaks(n, u, v, own) * streak, c, self.style.GRIME)
        c = n.mix(line * 0.75, c, self.style.GRIME)
        return c, line * -0.06 + r * 0.02, r

    def wall(self, n, color=(0.2, 0.2, 0.2), rough=0.55, metal=0.0, panel=(6, 4), joint=0.09, jitter=0.12, streak=0.5, stain=0.4, wear=0.3, windows=None, dirt=0.55):
        """Sheets or slabs; windows: (cell wide, cell high, glass wide, glass high, sill, share lit, light, colours)."""
        u, v, own, inst = self.base(n)
        c, h, r = self.panels(n, u, v, own, color, panel, joint, jitter, streak, stain)
        if not windows:
            return self.finish(n, c, r * 0.12 + rough - 0.06, metal, h, wear=wear, dirt=dirt)
        w, t, gw, gh, sill, share, light, tints = windows
        cu, cv, x, y = self.cells(n, u, v, w, t)
        inx, iny = (x - w / 2).abs() < gw / 2, (y - sill - gh / 2).abs() < gh / 2
        glass = inx * iny
        seed = n.vec(cu, cv, own * 17.0 + inst * 71.0)
        a, col = n.white(seed)
        b, c2, d = n.split(col)
        # Whole parts of the house are awake or asleep.
        crowd = n.step(0.36, 0.6, n.noise(n.vec(u * 0.035, v * 0.05, own * 9.0 + inst * 33.0), 1.0, 1))
        lit = a < (crowd * share * 1.7 + share * 0.15) * (0.4 + (inst * 7.3).fract() * 1.2)
        blind = (y - sill) / gh < b * 1.5 + 0.12
        inside = (0.45 + (y - sill) / gh * 0.75) * (0.35 + c2 * c2 * 1.3)
        mull = ((x / gw * 2.0).fract() - 0.5).abs() < 0.47
        col = n.ramp(d, tints, True)
        g = glass * lit * blind * mull * inside * light * self.mood["windows"]
        c = n.mix(glass, c, (0.012, 0.015, 0.02))
        ro = n.lerp(glass, r * 0.12 + rough - 0.06, 0.08)
        return self.finish(n, c, ro, (1.0 - glass) * metal, h - glass * 0.25, (col, g), wear=wear, dirt=dirt)

    def deck(self, n, color=(0.05, 0.05, 0.06), rough=0.5, panel=(9, 6), wet=0.6, joint=0.12, jitter=0.2, marks=None, stain=0.4, metal=0.0, wear=0.2):
        """What looks up: plates, puddles, worn paint."""
        u, v, own, inst = self.base(n)
        c, h, r = self.panels(n, u, v, own, color, panel, joint, jitter, 0.0, stain)
        if marks:
            # Lines a few metres in from each solid's own edge would need its size: a grid of lanes instead.
            tint, w, t, line = marks
            cu, cv, x, y = self.cells(n, u, v, w, t)
            edge = n.math("MINIMUM", n.math("MINIMUM", x, w - x), n.math("MINIMUM", y, t - y))
            keep = n.step(0.3, 0.55, n.noise(n.vec(u, v, own), 0.22, 5, 0.7))
            c = n.mix(((edge - 1.6).abs() < line / 2) * keep * 0.85, c, tint)
        pool = n.step(0.60 - wet * 0.22, 0.66 - wet * 0.22, n.noise(n.vec(u, v, own * 5.0 + inst * 9.0), 0.06, 5, 0.6)) if wet else 0.0
        c = n.mix(pool * 0.55, c, tuple(x * 0.35 for x in color)) if wet else c
        ro = n.lerp(pool, r * 0.15 + rough - 0.07, 0.03) if wet else r * 0.15 + rough
        return self.finish(n, c, ro, metal, h * (1.0 - pool) if wet else h, wear=wear, dirt=0.5)

    def glass(self, n, color=(0.01, 0.012, 0.016), rough=0.07, cell=(3.0, 4.0), share=0.12, light=2.0, tints=((0, (1, .8, .55)),), frame=(0.03, 0.03, 0.035), wave=0.012, rows=0.5):
        """A sheer skin of dark glass: its panes a hair out of true, some floors lit from end to end."""
        u, v, own, inst = self.base(n)
        w, t = cell
        cu, cv, x, y = self.cells(n, u, v, w, t)
        line = n.math("MAXIMUM", (x - w / 2).abs() > w / 2 - 0.09, (y - t / 2).abs() > t / 2 - 0.16)
        a, col = n.white(n.vec(cu, cv, own * 17.0 + inst * 71.0))
        f, _ = n.white(n.vec(3.0, cv, own * 5.0 + inst * 31.0))
        b, c2, d = n.split(col)
        zone, _ = n.white(n.vec((cu / 7.0).floor(), cv, own * 9.0 + inst))
        lit = n.math("MAXIMUM", a < share * (1.0 - rows) * 0.7, (f < share * rows) * (zone < 0.7))
        g = lit * (1.0 - line) * (0.25 + c2 * 0.9) * light * self.mood["windows"]
        c = n.mix(line, color, frame)
        tilt = n.vmath("SCALE", n.vmath("SUBTRACT", col, (0.5, 0.5, 0.5)), None)
        tilt.s.node.inputs["Scale"].default_value = wave
        return self.finish(n, c, line * 0.3 + rough, 0.0, None, (n.ramp(d, tints, True), g), spec=0.9, wear=0.0, dirt=0.0, tilt=tilt)

    def neon(self, n, color=(1, 0, 0.5), light=20.0, day=0.35):
        """A tube, a strip, a lamp."""
        e = n.node("ShaderNodeEmission")
        n.put(e.inputs["Color"], color)
        # Some are dying.
        own = n.attr("own")
        inst = V(n, n.node("ShaderNodeObjectInfo").outputs["Random"])
        a = n.white(n.vec(own, inst, 1.0))[0]
        n.put(e.inputs["Strength"], (0.35 + 0.65 * (a > 0.12)) * light * (1.0 if self.mood["night"] else day))
        return e.outputs[0], self.mood["night"]

    def glyphs(self, n, color=(1, 0, 0.5), ground=(0.01, 0.005, 0.01), light=9.0, day=0.3, ink=0.09):
        """A sign that says nothing: a few strokes in each cell, all hung from one line, so that no letter of ours
        comes out of it (uv: cells)."""
        u, v, own, inst = self.base(n)
        cu, cv, x, y = self.cells(n, u, v, 1.0, 1.0)
        on = 0.0
        x, y = (x - 0.14) / 0.72, (y - 0.12) / 0.76
        inx, iny = (x - 0.5).abs() < 0.5 + ink / 2, (y - 0.5).abs() < 0.5 + ink / 2
        for i in range(3):
            for k, (p, q) in enumerate(((x, y), (y, x))):
                # Three lines each way, each in two halves.
                bits = n.split(n.white(n.vec(cu + i * 7.0, cv + k * 13.0, (own * 40.0).floor() + (inst * 40.0).floor()))[1])
                half = n.math("MAXIMUM", (bits[0] < 0.62) * (p < 0.5 + ink / 2), (bits[1] < 0.62) * (p > 0.5 - ink / 2))
                on = n.math("MAXIMUM", ((q - i * 0.5).abs() < ink * (0.55 if k else 0.75)) * half, on)
        on = n.math("MAXIMUM", on * inx * iny, (y - 1.0).abs() < ink * 0.8)
        full = n.white(n.vec(cu, cv, own * 23.0))[0] > 0.08
        k = self.mood["night"] or day
        c = n.mix(on * full, ground, color)
        e = n.node("ShaderNodeEmission")
        n.put(e.inputs["Color"], c)
        e.inputs["Strength"].default_value = light * (1.0 if self.mood["night"] else day)
        return e.outputs[0], self.mood["night"]

    def screen(self, n, tones=((0.02, 0.0, 0.06), (1.0, 0.05, 0.4), (0.1, 0.9, 1.0)), light=5.0, day=0.35):
        """A great screen: slow shapes in two or three tones, its lines and dots (uv: 0 to 1, by its size)."""
        u, v, own, inst = self.base(n)
        s = own * 13.0 + inst * 29.0
        p = n.vec(u * 1.3, v * 1.3, s)
        warp = n.noise(p, 1.4, 2, 0.4, 1.5)
        r = n.vmath("LENGTH", n.vec(u - 0.5 - (s.fract() - 0.5) * 0.5, v - 0.55, 0.0), out="Value")
        rings = ((r * 9.0 + warp * 3.0).fract() - 0.5).abs() < 0.24
        disc = r < (s * 3.7).fract() * 0.16 + 0.2
        waves = n.step(0.45, 0.55, ((v * 5.0 + warp * 4.0) * 1.0).fract())
        kind = (s * 5.3).fract()
        a = n.lerp(kind < 0.5, waves, rings * disc)
        c = n.mix(a, n.mix(warp, tones[0], tones[1]), tones[2])
        c = n.mix(disc * (kind < 0.5) * (1.0 - rings), c, tones[1])
        # Bars and dots under it, a band of small strokes.
        cu, cv = (u * 26.0).floor(), (v * 40.0).floor()
        bar = (n.white(n.vec(cu * 0.0 + s, cv, 2.0))[0] > (u * 1.15)) * ((v * 40.0).fract() < 0.55) * (v < 0.2) * (v > 0.06) * (u > 0.08)
        c = n.mix(bar, c, tones[2])
        # Dots, coarser where it is dark, like a printed sheet.
        dx, dy = (u * 46.0).fract() - 0.5, (v * 56.0).fract() - 0.5
        dots = (dx * dx + dy * dy) < 0.05 + 0.20 * warp
        c = n.mix((1.0 - dots) * 0.55, c, tones[0])
        lines = 0.8 + 0.2 * ((v * 90.0).fract() > 0.3)
        edge = ((u - 0.5).abs() < 0.485) * ((v - 0.5).abs() < 0.485)
        e = n.node("ShaderNodeEmission")
        n.put(e.inputs["Color"], c)
        n.put(e.inputs["Strength"], lines * edge * light * (1.0 if self.mood["night"] else day))
        return e.outputs[0], self.mood["night"]

    def hazard(self, n, color=(0.75, 0.42, 0.03), dark=(0.02, 0.02, 0.02), wide=2.4, rough=0.5, worn=0.5):
        """Slanted stripes, half gone."""
        u, v, own, inst = self.base(n)
        a = ((u + v) / wide).fract() < 0.5
        c = n.mix(a, dark, color)
        c = n.mix(n.step(0.5, 0.66, n.noise(n.vec(u, v, own * 7.0), 0.5, 6, 0.7)) * worn, c, self.style.GRIME)
        c = n.mix(self.streaks(n, u, v, own) * 0.5, c, self.style.GRIME)
        return self.finish(n, c, rough, 0.0, wear=0.4)

    def smoke(self, n, color=(0.5, 0.4, 0.3), thick=0.8):
        """A puff on a card, thinning toward its edge (uv: 0 to 1)."""
        u, v, own, inst = self.base(n)
        r = n.vmath("LENGTH", n.vec(u - 0.5, v - 0.5, 0.0), out="Value") * 2.0
        q = n.noise(n.vec(u, v, own * 50.0 + inst * 50.0), 3.2, 6, 0.6, 0.6)
        a = (n.step(1.0, 0.25, r + (q - 0.5) * 1.3) * n.step(1.0, 0.75, r) * thick).clamp()
        d = n.node("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (*color, 1)
        t = n.node("ShaderNodeBsdfTranslucent")
        t.inputs[0].default_value = (*color, 1)
        both = n.node("ShaderNodeAddShader")
        n.t.links.new(d.outputs[0], both.inputs[0])
        n.t.links.new(t.outputs[0], both.inputs[1])
        return both.outputs[0], False, a


# ---- From heaps to a mesh ----

def mesh_of(k, name, style):
    """All the solids as they stand. uv in metres (signs: in cells, screens: 0 to 1); own: a number to each solid."""
    v, f, mats, smooth, uvs, own = [], [], [], [], [], []
    r = random.Random(name)
    used = {}
    for heaps in [k.heaps, *k.parts]:
        for heap in ("body", "add", "last"):
            for s in heaps[heap]:
                b, mine = len(v), r.random()
                v += [tuple(p) for p in s.v]
                for c, m, g, uv in s.f:
                    p = [s.v[i] for i in c]
                    nn = Vector((0, 0, 0))
                    for i in range(1, len(p) - 1):
                        nn += (p[i] - p[0]).cross(p[i + 1] - p[0])
                    if nn.length < 1e-9:
                        continue
                    nn.normalize()
                    family = style.MATTERS[m][0]
                    if uv is None or family in ("glyphs", "screen", "smoke"):
                        if abs(nn.z) > 0.72:
                            uv = [(q.x, q.y) for q in p]
                        else:
                            t = Vector((-nn.y, nn.x, 0)).normalized()
                            up = 1 / math.sqrt(max(1 - nn.z * nn.z, 0.05))
                            uv = [(q.dot(t), q.z * up) for q in p]
                        if family in ("glyphs", "screen", "smoke"):
                            lo = [min(q[i] for q in uv) for i in (0, 1)]
                            w, h = [max(max(q[i] for q in uv) - lo[i], 1e-3) for i in (0, 1)]
                            size = min(w, h) / max(1, round(min(w, h) / 9.0)) if family == "glyphs" else 1.0
                            nx, ny = (max(1, round(w / size)), max(1, round(h / size))) if family == "glyphs" else (1, 1)
                            if family == "glyphs" and min(w, h) < 1.2:
                                nx = ny = 0  # (the rim of a sign)
                            uv = [((q[0] - lo[0]) / w * nx, (q[1] - lo[1]) / h * ny) for q in uv]
                    f.append([i + b for i in c])
                    mats.append(used.setdefault(m, len(used)))
                    smooth.append(g == 1)
                    uvs += uv
                    own.append(mine)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("material_index", mats)
    me.polygons.foreach_set("use_smooth", smooth)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [x for q in uvs for x in q])
    me.attributes.new("own", "FLOAT", "FACE").data.foreach_set("value", own)
    me.set_sharp_from_angle(angle=math.radians(38))
    me["matters"] = list(used)
    if getattr(k, "stacks", None):
        me["stacks"] = [x for q in k.stacks for x in q]
    me.update()
    return me


class Stage:
    """Where a view is set up: pieces made once each, laid as often as one likes."""
    def __init__(self, style, mood):
        self.style, self.mood = style, style.MOODS[mood]
        self.meshes, self.count, self.air = {}, 0, random.Random(77)

    def piece(self, name, seed=0, **p):
        key = f"{name}-{seed}-{sorted(p.items())}"
        if key not in self.meshes:
            t = time.time()
            k = Mason(0, seed, dict(getattr(self.style, "STYLE")))
            getattr(self.style, name)(k, p, seed)
            me = self.meshes[key] = mesh_of(k, key, self.style)
            print(f"  {key}: {sum(len(q.vertices) - 2 for q in me.polygons)} triangles, {time.time() - t:.1f} s", flush=True)
        return self.meshes[key]

    def lay(self, me, x=0.0, y=0.0, z=0.0, turn=0.0, scale=1.0, tilt=0.0):
        ob = bpy.data.objects.new(me.name, me)
        ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Scale(scale, 4)
        bpy.context.scene.collection.objects.link(ob)
        self.count += 1
        for i in range(0, len(me.get("stacks", ())), 4):
            # What smokes: a plume of the style's own, that always faces the eye.
            px, py, pz, pr = me["stacks"][i:i + 4]
            if self.air.random() < self.style.FUME:
                self.lay(self.piece("fumee", self.air.randrange(5)), *(ob.matrix_world @ Vector((px, py, pz))), 0, pr * scale)
        return ob

    def look(self, eye, aim, lens=35.0, shift=(0.0, 0.0)):
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        cam.data.lens, cam.data.clip_start, cam.data.clip_end = lens, 0.5, 6e4
        cam.data.shift_x, cam.data.shift_y = shift
        eye, aim = Vector(eye), Vector(aim)
        cam.matrix_world = Matrix.Translation(eye) @ (eye - aim).to_track_quat("Z", "Y").to_matrix().to_4x4()
        bpy.context.scene.collection.objects.link(cam)
        bpy.context.scene.camera = cam
        self.eye = eye

    def light(self):
        m = self.mood
        sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
        sun.data.energy, sun.data.color, sun.data.angle = m["power"], m["sunlight"], math.radians(m.get("soft", 1.5))
        sun.matrix_world = Vector(m["sun"]).to_track_quat("Z", "Y").to_matrix().to_4x4()
        bpy.context.scene.collection.objects.link(sun)
        dyer = Dyer(self.style, m, self.eye)
        dyer.world()
        for me in self.meshes.values():
            for i in me["matters"]:
                me.materials.append(dyer(i))

    def lamp(self, at, color, power, size=8.0):
        """The light of a street, unseen itself."""
        o = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "POINT"))
        o.data.energy, o.data.color, o.data.shadow_soft_size = power, color, size
        o.location, o.visible_camera, o.visible_glossy = at, False, False
        bpy.context.scene.collection.objects.link(o)


    # ---- A city ----
    def lanes(self, r, ways, z, n):
        """Streams of what flies, both ways, n to a kilometre: ways = (from, to) in the plan."""
        for a, b in ways:
            l, turn = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])
            for back in (0, 1):
                for i in range(int(n * l / 1000)):
                    t, q = r.random(), (5.0 if back else -5.0) + r.uniform(-1.5, 1.5)
                    self.lay(self.piece("nef", r.choice(self.style.NEFS)), a[0] + (b[0] - a[0]) * t - math.sin(turn) * q, a[1] + (b[1] - a[1]) * t + math.cos(turn) * q, r.choice(z) + r.uniform(-1.4, 1.4) + back * 5.5, turn + math.pi * back, r.uniform(0.9, 1.7))

    def streets(self, r, xs, ys, z=(-30, 40), power=1.0):
        """The light that comes up out of the streets where they cross."""
        r = random.Random(len(xs) * 31 + len(ys))  # (its own: the city is the same by day)
        for x in xs:
            for y in ys:
                if self.mood.get("streets") and r.random() < 0.8:
                    at, color = (x + r.uniform(-6, 6), y + r.uniform(-20, 20)), r.choice(self.style.GLOWS)
                    self.glow((*at, r.uniform(*z)), 5.5e5 * power * r.uniform(0.5, 1.6), color, 6.0)
                    # And from far below.
                    self.glow((*at, r.uniform(-420, -170)), 4e5 * r.uniform(0.4, 1.4), r.choice(self.style.GLOWS), 8.0)

    def glow(self, at, power, color, size=8.0):
        if self.mood.get("streets"):
            self.lamp(at, color, power * self.mood["streets"], size)

    def city(self, r, blocks, half, keep=(), seen=None, mids=(), chance=0.1, turns=(0, 1, 2, 3), rise=(-20, 16), low=None):
        """Blocks as far as one sees, bridges over the streets between them; what stands in `keep` (cell ->
        function) comes instead of a block; low: how much lower a cell lies."""
        pas = self.style.PAS
        for i in range(-half, half + 1):
            for j in range(-half, half + 1):
                x, y = i * pas, j * pas
                if seen and not seen(x, y):
                    continue
                if (i, j) in keep:
                    keep[i, j](x, y)
                    continue
                me = r.choice(mids) if mids and r.random() < chance else r.choice(blocks)
                self.lay(me, x, y, r.uniform(*rise) + (low(i, j) if low else 0), r.choice(turns) * math.pi / 2)
                if abs(i) < 7 and abs(j) < 7:
                    for z in (-14, -48, -95, -150, -230, -330, -450, -600):
                        for along in (0, 1):
                            if r.random() < 0.6:
                                u = r.uniform(-36, 36)
                                self.lay(self.piece("pont", r.randrange(6)), x + (u if along else pas / 2), y + (pas / 2 if along else u), z + r.uniform(-14, 14), math.pi / 2 * along)


# ---- The picture ----

def render(path, wide, high, grains):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "OPTIX"
    cy = sc.cycles
    cy.device, cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = "GPU", grains, True, 0.015
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces = 5, 3, 3, 24
    cy.sample_clamp_indirect, cy.use_light_tree, cy.caustics_reflective = 6.0, True, False
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = wide, high, 100
    sc.render.image_settings.media_type = "IMAGE"
    sc.render.image_settings.file_format, sc.render.image_settings.color_depth = "OPEN_EXR", "16"
    sc.render.filepath = path + ".exr"
    bpy.ops.render.render(write_still=True)


def shrink(a):
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    a = a[:h, :w]
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def blur(a):
    for ax in (0, 1):
        p = np.pad(a, [(2, 2) if i == ax else (0, 0) for i in range(3)], "edge")
        n = a.shape[ax]
        t = lambda i: np.take(p, range(i, i + n), ax)
        a = (t(0) + 4 * t(1) + 6 * t(2) + 4 * t(3) + t(4)) / 16
    return a


def widen(a, h, w):
    y, x = np.clip((np.arange(h) + 0.5) * a.shape[0] / h - 0.5, 0, a.shape[0] - 1), np.clip((np.arange(w) + 0.5) * a.shape[1] / w - 0.5, 0, a.shape[1] - 1)
    y0, x0 = y.astype(int), x.astype(int)
    y1, x1 = np.minimum(y0 + 1, a.shape[0] - 1), np.minimum(x0 + 1, a.shape[1] - 1)
    fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    return (a[y0][:, x0] * (1 - fx) + a[y0][:, x1] * fx) * (1 - fy) + (a[y1][:, x0] * (1 - fx) + a[y1][:, x1] * fx) * fy


def develop(path, mood):
    """Halos round the lights (wet air), a slight vignette, then AgX."""
    sc = bpy.context.scene
    im = bpy.data.images.load(path + ".exr")
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)[..., :3].astype(np.float64)
    bright = np.minimum(np.maximum(px - mood.get("over", 1.0), 0), 40.0)
    out, a, total = np.zeros_like(px), bright, 0.0
    weights = mood.get("halo", (0.5, 0.35, 0.3, 0.25, 0.2, 0.15))
    for q in weights:
        a = blur(shrink(a))
        out += widen(blur(a), h, w) * q
    px = px + out * mood.get("bloom", 0.25)
    y, x = np.mgrid[0:h, 0:w]
    px *= (1 - mood.get("corner", 0.25) * (((x / w - 0.5) ** 2 + (y / h - 0.5) ** 2) * 2) ** 1.2)[..., None]
    new = bpy.data.images.new("out", w, h, float_buffer=True)
    new.pixels.foreach_set(np.dstack([px, np.ones((h, w))]).astype(np.float32).ravel())
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", mood.get("look", "AgX - Medium High Contrast")
    sc.view_settings.exposure = mood.get("exposure", 0.0)
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode, sc.render.image_settings.color_depth = "PNG", "RGB", "8"
    new.save_render(path, scene=sc)
    os.remove(path + ".exr")


def show(style, view, path, more):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t = time.time()
    mood, build, *shape = style.VIEWS[view]
    stage = Stage(style, more.get("heure", mood))
    if view == "bloc":
        # (One block is shown: the air closes in behind it.)
        d, h, base = stage.mood["haze"]
        stage.mood = dict(stage.mood, haze=(d * 1.5, h, base))
    build(stage)
    stage.light()
    print(f"{view}: set in {time.time() - t:.0f} s, {stage.count} objects", flush=True)
    if more.get("blend"):
        bpy.ops.wm.save_as_mainfile(filepath=more["blend"], copy=True)
    # (large: of a plain picture, 16 by 10; a view may ask for another shape.)
    t, one = time.time(), int(more.get("large", 1600)) / 16
    wide, high = shape[0] if shape else (16, 10)
    render(path, round(wide * one), round(high * one), int(more.get("grains", 160)))
    develop(path, stage.mood)
    print(f"done {path} in {time.time() - t:.0f} s", flush=True)


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    more = {a[i][2:]: a[i + 1] for i in range(3, len(a) - 1, 2)}
    # (Several views in one go: names with commas, a % in the path for the name.)
    for view in a[1].split(","):
        show(importlib.import_module("style_" + a[0]), view, os.path.abspath(a[2].replace("%", view)), more)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        import traceback
        traceback.print_exc()
        sys.stdout.flush()
        os._exit(1)
