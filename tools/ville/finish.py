"""From heaps of solids to one lit shell: booleans, clean faces, inlays, uv in metres, cuts where the shade
changes fast, planed edges that catch the light (weighted normals), ambient occlusion by Cycles."""
import math
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from kit import LAMP, STOREYS, WATER

GROUND = 20.0  # metres over which the ground stops darkening what stands above it
THREADS = 4


def materials():
    return [bpy.data.materials.get(f"{m}") or bpy.data.materials.new(f"{m}") for m in range(30, 44)]


def mesh_of(solids, name):
    """Solids that do not touch one another, as one object."""
    v, f, mats, flags, uvs = [], [], [], [], []
    for s in solids:
        b = len(v)
        v += [tuple(p) for p in s.v]
        for c, m, g, uv in s.f:
            f.append([i + b for i in c])
            mats.append(m - 30)
            flags.append(g)
            uvs += uv if uv is not None else [(0.0, 0.0)] * len(c)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for m in materials():
        me.materials.append(m)
    me.polygons.foreach_set("material_index", mats)
    me.attributes.new("flag", "INT", "FACE").data.foreach_set("value", flags)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", [x for q in uvs for x in q])
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def layers(solids):
    """Sorts solids into sets whose boxes do not meet: each set is one operand."""
    out = []
    for s in solids:
        for l in out:
            if not any(s.meets(o) for o in l):
                l.append(s)
                break
        else:
            out.append([s])
    return out


def drop(ob):
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)


def box_of(me):
    a = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", a)
    a = a.reshape(-1, 3)
    return a.min(0), a.max(0)


def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.clear()
    return me


def boolean(ob, tool, op):
    (lo, hi), (a, b) = box_of(ob.data), box_of(tool.data)
    want = (np.minimum(lo, a), np.maximum(hi, b)) if op == "UNION" else (lo, hi)
    for solver in ("MANIFOLD", "EXACT"):
        mod = ob.modifiers.new("b", "BOOLEAN")
        mod.operation, mod.solver, mod.object = op, solver, tool
        me = evaluated(ob)
        good = len(me.polygons) > 0 and (op == "DIFFERENCE" or np.abs(np.concatenate(box_of(me)) - np.concatenate(want)).max() < 0.05)
        if good:
            old, ob.data = ob.data, me
            bpy.data.meshes.remove(old)
            break
        bpy.data.meshes.remove(me)
        print("boolean:", solver, "failed on", op, tool.name)
    drop(tool)


def pile(base, heaps, name, orders):
    for heap, op in orders:
        for n, l in enumerate(layers(heaps[heap])):
            ob = mesh_of(l, f"{name}-{heap}-{n}")
            if base is None:
                base = ob
            else:
                boolean(base, ob, op)
    return base


def shell(k, name):
    """The body and the parts, less what is cut, and so on: one closed skin."""
    after = (("cut", "DIFFERENCE"), ("add", "UNION"), ("carve", "DIFFERENCE"), ("last", "UNION"))
    base = pile(None, k.heaps, name, (("body", "UNION"),))
    for late, some in ((False, after[:2]), (True, after[2:])):
        for i, heaps in enumerate(k.parts):
            if heaps["late"] != late:
                continue
            ob = pile(None, heaps, f"{name}-part{i}", (("body", "UNION"),) + after)
            if base is None:
                base = ob
            else:
                boolean(base, ob, "UNION")
        base = pile(base, k.heaps, name, some)
    base.name = name
    return base


def holds(o, x, y):
    """Whether a point is inside an outline."""
    odd = False
    for (ax, ay), (bx, by) in zip(o, o[1:] + o[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            odd = not odd
    return odd


def inlay(bm, flag, z, base, shapes):
    """Lays the shapes in the level faces of one matter at one height."""
    faces = [f for f in bm.faces if f.material_index + 30 == base and abs(f[bm.faces.layers.float_vector["way"]].z) > 0.99 and all(abs(v.co.z - z) < 0.03 for v in f.verts)]
    if faces:
        retile(bm, flag, faces, Vector((0, 0, 1)), shapes)


def folded(e):
    """Two faces laid flat on each other, hinged on this side: the leftovers of a union."""
    return len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < -0.99999


def retile(bm, flag, faces, n, shapes=()):
    """Cuts the faces of one plane (n: the way it looks) into triangles anew, with the shapes in them. A
    spot is in them if more look one way over it than the other: unions leave flaps laid back to back, and
    merging faces round holes some that come back over the others."""
    way = bm.faces.layers.float_vector["way"]
    e_ = Vector((1, 0, 0)) if n.z > 0.99 else n.orthogonal().normalized()
    g_ = Vector((0, 1, 0)) if n.z > 0.99 else n.cross(e_)
    flat, deep = lambda p: Vector((p.dot(e_), p.dot(g_))), faces[0].verts[0].co.dot(n)
    base, kind = faces[0].material_index, faces[0][flag]
    whole = [(1 if f.normal.dot(n) > 0 else -1, [tuple(flat(v.co)) for v in f.verts]) for f in faces]
    inside = set(faces)
    # (Its border: the sides that lead out of it, and its folds.)
    edge = [e for e in {e for f in faces for e in f.edges} if sum(f in inside for f in e.link_faces) == 1 or folded(e)]
    verts = list({v for e in edge for v in e.verts})
    at = {v: i for i, v in enumerate(verts)}
    pts = [flat(v.co) for v in verts]
    lines = [(at[e.verts[0]], at[e.verts[1]]) for e in edge]
    for o, _ in shapes:
        b = len(pts)
        pts += [Vector(p) for p in o]
        lines += [(b + i, b + (i + 1) % len(o)) for i in range(len(o))]
    out, parts, tris, back, of, _ = delaunay_2d_cdt(pts, lines, [], 0, 1e-5)
    new = {i: next((verts[j] for j in src if j < len(verts)), None) for i, src in enumerate(back)}
    # Where a shape crosses the border, the faces beyond it are cut there too.
    on = {}
    for (a, b), src in zip(parts, of):
        for i in src:
            if i < len(edge):
                on.setdefault(i, set()).update((a, b))
    for i, points in on.items():
        e, (a, b) = edge[i], edge[i].verts
        start, was = flat(a.co), 0.0
        to = flat(b.co) - start
        for t, j in sorted(((out[j] - start).dot(to) / to.dot(to), j) for j in points if new[j] is None):
            _, v = bmesh.utils.edge_split(e, a, (t - was) / (1 - was))
            new[j], a, was = v, v, t
            e = next(q for q in v.link_edges if q.other_vert(v) is b)
    bmesh.ops.delete(bm, geom=faces, context="FACES_ONLY")
    for j, v in new.items():
        if v is None:
            new[j] = bm.verts.new(e_ * out[j].x + g_ * out[j].y + n * deep)
    for t in tris:
        m = (out[t[0]] + out[t[1]] + out[t[2]]) / 3
        side = sum(q for q, o in whole if holds(o, m.x, m.y))
        if side == 0:
            continue
        try:
            f = bm.faces.new([new[i] for i in t])
        except ValueError:
            continue
        f.material_index, f[flag], f[way] = base, kind, n * (1 if side > 0 else -1)
        for o, x in shapes:
            if side > 0 and holds(o, m.x, m.y):
                f.material_index = x - 30
        f.normal_update()
        if f.normal.dot(n) * side < 0:
            f.normal_flip()
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def untangle(bm, flag):
    """Planes where faces lie over one another, back to back or turned over by the merging, are cut anew."""
    way = bm.faces.layers.float_vector["way"]
    tried = set()

    def plane(f):
        n = f[way] if f[way].z + f[way].x * 0.1 + f[way].y * 0.01 > 0 else -f[way]
        return tuple(round(x, 2) for x in n) + (round(f.verts[0].co.dot(n), 2), f.material_index)
    while True:
        # (Each plane once: what is still folded then is a hair wide.)
        bad = next((f for f in bm.faces if len(f.verts) > 3 and f.normal.dot(f[way]) < 0 and plane(f) not in tried), None) or next((f for e in bm.edges if folded(e) for f in e.link_faces if f.calc_area() > 1e-6 and plane(f) not in tried), None)
        if bad is None:
            return
        tried.add(plane(bad))
        n = bad[way].normalized()
        deep = bad.verts[0].co.dot(n)
        heap, seen = [bad], {bad}
        for f in heap:
            for v in f.verts:
                for q in v.link_faces:
                    if q not in seen and q.material_index == bad.material_index and q[flag] == bad[flag] and abs(q[way].dot(n)) > 0.9999 and all(abs(u.co.dot(n) - deep) < 1e-3 for u in q.verts):
                        seen.add(q)
                        heap.append(q)
        if sum(f.calc_area() * f[way].dot(n) for f in heap) < 0:
            n = -n
        retile(bm, flag, heap, n)


def fill(bm, f, flag, uv):
    """Cuts a flat face of many sides into triangles, exactly, whatever its shape: Blender's own way lays
    some over others when the outline comes back on itself."""
    n = f.normal
    e = n.orthogonal().normalized()
    g = n.cross(e)
    pts = [Vector((l.vert.co.dot(e), l.vert.co.dot(g))) for l in f.loops]
    m = len(pts)
    out, _, tris, back, _, _ = delaunay_2d_cdt(pts, [(i, (i + 1) % m) for i in range(m)], [], 1, 1e-7)
    if len(out) != m or any(len(b) != 1 for b in back) or len(tris) != m - 2:
        return
    keep = [[back[i][0] for i in t] for t in tris]
    # (Each side of the outline on one triangle and one only.)
    sides = {}
    for t in keep:
        for i in range(3):
            q = frozenset((t[i], t[i - 1]))
            sides[q] = sides.get(q, 0) + 1
    verts, uvs, mat, g = [l.vert for l in f.loops], [l[uv].uv.copy() for l in f.loops], f.material_index, f[flag]
    if any(sides.get(frozenset((i, (i + 1) % m))) != 1 for i in range(m)) or any(bm.faces.get([verts[i] for i in t]) for t in keep):
        return
    bm.faces.remove(f)
    for t in keep:
        new = bm.faces.new([verts[i] for i in t])
        new.material_index, new[flag] = mat, g
        for l, i in zip(new.loops, t):
            l[uv].uv = uvs[i]
        new.normal_update()
        if new.normal.dot(n) < 0:
            new.normal_flip()


def clean(ob, inlays, scale=1.0):
    """Coplanar faces made one again, then triangles; uv of the flat faces by where they are."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    flag = bm.faces.layers.int["flag"]

    def count(what):
        q = [e for e in bm.edges if len(e.link_faces) > 2]
        if q:
            print("  tangled after", what, len(q), [tuple(round(x, 2) for x in (*e.verts[0].co, *e.verts[1].co)) for e in q[:3]])
        q = [e for e in bm.edges if len(e.link_faces) == 1]
        if q:
            print("  open after", what, len(q), [tuple(round(x, 2) for x in (*e.verts[0].co, *e.verts[1].co)) for e in q[:3]])
    count("booleans")
    purge(bm)
    # (Never welded: where two bodies touch, their corners are two.)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.002 * scale)
    count("welded")
    way = bm.faces.layers.float_vector.new("way")
    flag = bm.faces.layers.int["flag"]  # (a new layer moves the others)
    for f in bm.faces:
        f.normal_update()
        f[way] = f.normal
    for e in bm.edges:
        e.seam = len({f[flag] for f in e.link_faces}) > 1 or any(f[flag] == 1 for f in e.link_faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.004, use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"SEAM", "MATERIAL"})
    for f in bm.faces:
        f.normal_update()
    untangle(bm, flag)
    count("dissolved")
    for i in inlays:
        inlay(bm, flag, *i)
    count("inlaid")
    # (Before the triangles: a splinter does not know which way it faces.)
    uv = bm.loops.layers.uv["UVMap"]
    for f in bm.faces:
        f.normal_update()
        if f[flag] == 1:
            continue
        n, wall = f.normal.copy(), f.material_index + 30 in STOREYS
        for k in range(3):
            if abs(n[k]) > 0.9999:
                n = Vector([math.copysign(1, n[k]) if j == k else 0.0 for j in range(3)])
        # (A wall's matter laid flat, a ledge for one, has no storeys: the plan, in metres.)
        level = abs(n.z) > (0.8 if wall else 0.97)
        e = Vector((1, 0, 0)) if abs(n.z) > 0.999 else Vector((-n.y, n.x, 0)).normalized()
        g = n.cross(e)
        for l in f.loops:
            p = l.vert.co
            l[uv].uv = (p.x, -p.y) if level else (p.dot(e), p.z if wall else p.dot(g))
    for f in [f for f in bm.faces if len(f.verts) > 5]:
        fill(bm, f, flag, uv)
    # (Not the "beauty" way: it turns sides over onto others that are there.)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="SHORT_EDGE", ngon_method="EAR_CLIP")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.002 * scale)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    count("cut")
    bm.faces.layers.float_vector.remove(way)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def world(wide, crust):
    """What stands round: the ground; for a block, the blocks across the street; nothing for what flies."""
    if crust == "air":
        return []
    big = 40 * max(wide, 100)
    if crust == "mur":
        # (Hung on a wall, behind it.)
        return [([(-big, wide / 2, -big), (big, wide / 2, -big), (big, wide / 2, big), (-big, wide / 2, big)], [(0, 1, 2, 3)], "black")]
    if crust is None:
        return [([(-big, -big, 0), (big, -big, 0), (big, big, 0), (-big, big, 0)], [(0, 1, 2, 3)], "near")]
    a, b, z = wide / 2 + 13.0, big, crust
    v = [(x, y, h) for h in (0, z) for x, y in ((-a, -a), (a, -a), (a, a), (-a, a))] + [(x, y, z) for x, y in ((-b, -b), (b, -b), (b, b), (-b, b))]
    walls = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0), (0, 1, 2, 3)]
    return [(v, walls, "black"), (v, [(8, 9, 5, 4), (9, 10, 6, 5), (10, 11, 7, 6), (11, 8, 4, 7)], "near")]


def refine(ob, most, fine, wide, crust, rays=48):
    """Cuts the sides along which the light is furthest from a straight line."""
    me = ob.data
    dirs = []
    for k in range(rays):
        z = 1 - (k + 0.5) / rays * 2
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(2.399963 * k), r * math.sin(2.399963 * k), z)))
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    rest = [(BVHTree.FromPolygons([Vector(p) for p in v], f), kind == "black") for v, f, kind in world(wide, crust)]

    def light(p, n):
        s = g = 0.0
        for d in dirs:
            w = d.dot(n)
            if w < 0.03:
                continue
            s += w
            if tree.ray_cast(p, d)[3] is not None:
                continue
            best, black = None, False
            for t, b in rest:
                h = t.ray_cast(p, d)[3]
                if h is not None and (best is None or h < best):
                    best, black = h, b
            g += w if best is None else 0.0 if black else w * (1 - math.exp(-best / GROUND))
        return g / s if s else 1.0

    bm = bmesh.new()
    bm.from_mesh(me)
    known = {}

    def corner(f, v):
        n = f.normal
        key = (round(v.x * 50), round(v.y * 50), round(v.z * 50), round(n.x * 40), round(n.y * 40), round(n.z * 40))
        if key not in known:
            c = f.calc_center_median() - v
            known[key] = light(v + c * min(0.15 / max(c.length, 1e-6), 0.2) + n * 0.03, n)
        return known[key]
    for _ in range(9):
        room = (most - len(bm.faces)) // 2
        if room < 8:
            break
        found = []
        for e in bm.edges:
            l = e.calc_length()
            a, b = e.verts[0].co, e.verts[1].co
            if l < fine or len(e.link_faces) != 2 or max(a.z, b.z) < 0.01:
                continue
            m = (a + b) / 2
            err = max(abs(corner(f, m) - (corner(f, a) + corner(f, b)) / 2) for f in e.link_faces)
            if err > 0.035:
                found.append((err * math.sqrt(l), e))
        if not found:
            break
        found.sort(key=lambda q: -q[0])
        # (In turns, or the first found would take all the room.)
        bmesh.ops.subdivide_edges(bm, edges=[e for _, e in found[:max(8, int(room * 0.45))]], cuts=1, use_grid_fill=False)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="SHORT_EDGE", ngon_method="EAR_CLIP")
        for f in bm.faces:
            f.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()


def bodies(bm):
    """The separate skins of a mesh, each with the volume it holds (six times; below zero: a hollow)."""
    left, out = set(bm.faces), []
    while left:
        heap = [left.pop()]
        for f in heap:
            for e in f.edges:
                for q in e.link_faces:
                    if q in left:
                        left.remove(q)
                        heap.append(q)
        o = heap[0].verts[0].co
        six = sum((f.verts[0].co - o).dot((f.verts[i].co - o).cross(f.verts[i + 1].co - o)) for f in heap for i in range(1, len(f.verts) - 1))
        out.append((six, heap))
    return sorted(out, key=lambda q: -q[0])


def purge(bm):
    """Hollows closed on all sides are never seen, and nothing hangs in the air."""
    skins = bodies(bm)
    gone = [f for _, heap in skins[1:] for f in heap]
    for six, heap in skins[1:]:
        if six > 0:
            c = sum((f.calc_center_median() for f in heap), Vector()) / len(heap)
            print("  loose, left out of", len(bm.faces), "faces:", f"{six / 6:.2f} m3 at", tuple(round(x, 1) for x in c))
    bmesh.ops.delete(bm, geom=gone, context="FACES")


def mend(ob):
    """Splinters whose unwrap came to nothing get one of their own, in the plane they lie in; where two
    bodies touch along an edge, their corners are parted."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    uv, flag = bm.loops.layers.uv["UVMap"], bm.faces.layers.int["flag"]
    # A triangle without height, a corner on its own longest side: that side is turned the other way.
    for _ in range(4):
        flat = [f for f in bm.faces if f.calc_area() < min(1e-5, 2e-5 * max(e.calc_length() for e in f.edges) ** 2)]
        done = 0
        for f in flat:
            if not f.is_valid:
                continue
            e = max(f.edges, key=lambda e: e.calc_length())
            if len(e.link_faces) != 2:
                continue
            g = next(q for q in e.link_faces if q is not f)
            tip, far = (next(v for v in q.verts if v not in e.verts) for q in (f, g))
            if tip is far:
                bmesh.ops.delete(bm, geom=[f, g], context="FACES_ONLY")
                done += 1
                continue
            if (tip.co - far.co).length < 1e-4:
                # (Two faces back to back with nothing between them.)
                bmesh.ops.pointmerge(bm, verts=[tip, far], merge_co=tip.co)
                bmesh.ops.delete(bm, geom=[q for q in (f, g) if q.is_valid], context="FACES_ONLY")
                done += 1
                continue
            short = min(f.edges, key=lambda q: q.calc_length())
            if short.calc_length() < 2e-3:
                bmesh.ops.pointmerge(bm, verts=list(short.verts), merge_co=short.verts[0].co)
                done += 1
                continue
            d, n = far.co - tip.co, g.normal
            if bm.edges.get((tip, far)) or d.cross(e.verts[0].co - tip.co).dot(n) * (e.verts[1].co - tip.co).cross(d).dot(n) <= 0:
                continue
            keep = {l.vert: l[uv].uv.copy() for l in g.loops}
            a, b = e.verts
            t = max(0.0, min(1.0, (tip.co - a.co).dot(b.co - a.co) / max((b.co - a.co).length_squared, 1e-12)))
            keep[tip] = keep[a].lerp(keep[b], t)
            mat, kind = g.material_index, g[flag]
            new = bmesh.utils.edge_rotate(e, True)
            if new is None:
                continue
            for q in new.link_faces:
                q.material_index, q[flag] = mat, kind
                for l in q.loops:
                    l[uv].uv = keep[l.vert]
            done += 1
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        if not done:
            break
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.faces.index_update()
    bm.verts.index_update()
    for f in bm.faces:
        f.normal_update()
        a, b, c = (l[uv].uv.copy() for l in f.loops)
        if abs((b - a).cross(c - a)) * 0.5 < 0.05 * f.calc_area() or abs((b - a).cross(c - a)) < 4e-6 or f.calc_area() < 1e-6:
            p = [l.vert.co for l in f.loops]
            e = max((p[1] - p[0], p[2] - p[0], p[2] - p[1]), key=lambda q: q.length).normalized()
            g = f.normal.cross(e) if f.normal.length > 0.5 else e.orthogonal().normalized()
            for l, q in zip(f.loops, p):
                d = q - p[0]
                l[uv].uv = (a.x + d.dot(e), a.y + d.dot(g))
            if f.calc_area() < 1e-6:
                # (Without height: it is never seen, but its unwrap is to be one.)
                f.loops[2][uv].uv.y += 0.02 if abs(f.loops[2][uv].uv.y - a.y) < 0.01 else 0.0
    # Which faces go on into one another at each corner: over plain edges, and in pairs over the others.
    boss = {}

    def top(q):
        while boss.setdefault(q, q) != q:
            boss[q] = boss[boss[q]]
            q = boss[q]
        return q

    def join(e, f, g):
        for v in e.verts:
            boss[top((v.index, f.index))] = top((v.index, g.index))
    for e in bm.edges:
        n = len(e.link_faces)
        if n == 2:
            join(e, *e.link_faces)
        elif n > 2:
            v, w = e.verts
            d = (w.co - v.co).normalized()
            x = d.orthogonal().normalized()
            y = d.cross(x)
            fan = []
            for l in e.link_loops:
                u = l.link_loop_prev.vert.co - v.co
                fan.append((math.atan2(u.dot(y), u.dot(x)), l.vert is v, l.face))
            fan.sort(key=lambda q: q[0])
            for i, (_, ahead, f) in enumerate(fan):
                # (The body lies after a face that runs back along the edge, before one that runs along it.)
                if not ahead and fan[(i + 1) % n][1]:
                    join(e, f, fan[(i + 1) % n][2])
    at, co, tri, halves = {}, [], [], {}
    for e in bm.edges:
        # Two sheets that stay joined at both ends of the edge they share: one gets a corner of its own midway.
        v, w = e.verts
        if len(e.link_faces) == 4 and len({(top((v.index, f.index)), top((w.index, f.index))) for f in e.link_faces}) == 1:
            first = e.link_loops[0]
            ahead = first.vert is v
            halves[first.face.index, e.index] = e
            other = max((l for l in e.link_loops if (l.vert is v) != ahead), key=lambda l: -((l.link_loop_prev.vert.co - v.co).normalized() - (first.link_loop_prev.vert.co - v.co).normalized()).length)
            halves[other.face.index, e.index] = e
    mids, extra = {}, []
    for f in bm.faces:
        t = []
        for v in f.verts:
            q = top((v.index, f.index))
            if q not in at:
                at[q] = len(co)
                co.append(tuple(v.co))
            t.append(at[q])
        q = next((e for e in f.edges if (f.index, e.index) in halves), None)
        loops = [(l.vert, l[uv].uv.copy()) for l in f.loops]
        if q is None:
            tri.append(t)
            extra.append((f, [p for _, p in loops]))
            continue
        if q not in mids:
            mids[q] = len(co)
            co.append(tuple((q.verts[0].co + q.verts[1].co) / 2))
        i = next(i for i in range(3) if loops[i][0] in q.verts and loops[(i + 1) % 3][0] in q.verts)
        j, o = (i + 1) % 3, (i + 2) % 3
        half = (loops[i][1] + loops[j][1]) / 2
        tri += [[t[i], mids[q], t[o]], [mids[q], t[j], t[o]]]
        extra += [(f, [loops[i][1], half, loops[o][1]]), (f, [half, loops[j][1], loops[o][1]])]
    new = bpy.data.meshes.new(ob.name)
    new.from_pydata(co, [], tri)
    for m in ob.data.materials:
        new.materials.append(m)
    new.polygons.foreach_set("material_index", [f.material_index for f, _ in extra])
    new.attributes.new("flag", "INT", "FACE").data.foreach_set("value", [f[flag] for f, _ in extra])
    new.uv_layers.new(name="UVMap").data.foreach_set("uv", [x for _, p in extra for q in p for x in q])
    new.update()
    bm.free()
    old, ob.data = ob.data, new
    bpy.data.meshes.remove(old)
    # (Hollows that hung by an edge are on their own now.)
    bm = bmesh.new()
    bm.from_mesh(new)
    gone = [f for six, heap in bodies(bm) if six < 0 and all(len(e.link_faces) == 2 for f in heap for e in f.edges) for f in heap]
    if gone:
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(new)
        new.update()
    bm.free()


def shade(ob):
    """Which sides are sharp, then normals weighted by area: a planed edge shines from wall to roof."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    flag = bm.faces.layers.int["flag"]
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = False
        if len(e.link_faces) == 2:
            a, b = e.link_faces
            d, kinds = a.normal.dot(b.normal), {a[flag], b[flag]}
            e.smooth = d > 0.9999 or (2 in kinds and d > 0.6) or (kinds == {1} and d > 0.75)
    bm.to_mesh(me)
    bm.free()
    mod = ob.modifiers.new("w", "WEIGHTED_NORMAL")
    mod.mode, mod.keep_sharp, mod.weight = "FACE_AREA", True, 50
    ob.data = evaluated(ob)
    bpy.data.meshes.remove(me)


def emission(name, near):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out, em = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    em.inputs["Strength"].default_value = 0.0
    if near:
        # 1 - exp(-t / GROUND): the ground blocks only what is close to it.
        path, a, b, c = nt.nodes.new("ShaderNodeLightPath"), *(nt.nodes.new("ShaderNodeMath") for _ in range(3))
        a.operation, b.operation, c.operation = "DIVIDE", "EXPONENT", "SUBTRACT"
        a.inputs[1].default_value, c.inputs[0].default_value = -GROUND, 1.0
        nt.links.new(path.outputs["Ray Length"], a.inputs[0])
        nt.links.new(a.outputs[0], b.inputs[0])
        nt.links.new(b.outputs[0], c.inputs[1])
        nt.links.new(c.outputs[0], em.inputs["Strength"])
    return m


def white_sky():
    sc = bpy.context.scene
    sc.world = sc.world or bpy.data.worlds.new("sky")
    bg = next(q for q in sc.world.node_tree.nodes if q.type == "BACKGROUND")
    bg.inputs["Color"].default_value, bg.inputs["Strength"].default_value = (1, 1, 1, 1), 1.0


def cycles(samples):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device, c.samples, c.use_adaptive_sampling, c.max_bounces = "CPU", samples, False, 1
    sc.render.threads_mode, sc.render.threads = "FIXED", THREADS


def occlusion(ob, wide, crust, samples=96):
    """Cycles: how much of a white sky reaches each corner. The corners are those of a copy of each
    triangle drawn a little toward its middle and off the surface: none lies in the wall next to it."""
    sc, me = bpy.context.scene, ob.data
    n = len(me.polygons)
    co, idx, fn = np.empty(len(me.vertices) * 3, np.float32), np.empty(n * 3, np.int32), np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    me.loops.foreach_get("vertex_index", idx)
    me.polygons.foreach_get("normal", fn)
    p = co.reshape(-1, 3)[idx].reshape(n, 3, 3)
    c = p.mean(1, keepdims=True) - p
    l = np.linalg.norm(c, axis=2, keepdims=True)
    p = p + c * np.minimum(0.15 / np.maximum(l, 1e-6), 0.2) + fn.reshape(n, 1, 3) * 0.03
    rm = bpy.data.meshes.new("receiver")
    rm.from_pydata(p.reshape(-1, 3).tolist(), [], np.arange(n * 3).reshape(n, 3).tolist())
    white = bpy.data.materials.get("white") or bpy.data.materials.new("white")
    nt = white.node_tree
    nt.nodes.clear()
    d, o = nt.nodes.new("ShaderNodeBsdfDiffuse"), nt.nodes.new("ShaderNodeOutputMaterial")
    d.inputs["Color"].default_value = (1, 1, 1, 1)
    nt.links.new(d.outputs[0], o.inputs["Surface"])
    rm.materials.append(white)
    rm.color_attributes.active_color = rm.color_attributes.new("ao", "FLOAT_COLOR", "CORNER")
    extra = [bpy.data.objects.new("receiver", rm)]
    for v, f, kind in world(wide, crust):
        gm = bpy.data.meshes.new("round")
        gm.from_pydata(v, [], f)
        gm.materials.append(emission(kind, kind == "near"))
        extra.append(bpy.data.objects.new("round", gm))
    for g in extra:
        sc.collection.objects.link(g)
    kept = list(me.materials)
    for i in range(len(kept)):
        me.materials[i] = emission("black", False)
    white_sky()
    cycles(samples)
    for q in bpy.context.selected_objects:
        q.select_set(False)
    extra[0].select_set(True)
    bpy.context.view_layer.objects.active = extra[0]
    assert bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT"}, target="VERTEX_COLORS") == {"FINISHED"}
    ao = np.empty(n * 12, np.float32)
    rm.color_attributes["ao"].data.foreach_get("color", ao)
    for g in extra:
        drop(g)
    for i, m in enumerate(kept):
        me.materials[i] = m
    return np.clip(ao.reshape(-1, 4)[:, 0], 0, 1)


def arrays(ob, ao):
    """By corner: position, normal, uv (metres), matter, light: evened out between the corners of one
    point that look the same way."""
    me = ob.data
    n, faces = len(me.loops), len(me.polygons)
    idx, co, nn, uv, mat = np.empty(n, np.int32), np.empty(len(me.vertices) * 3, np.float32), np.empty(n * 3, np.float32), np.empty(n * 2, np.float32), np.empty(faces, np.int32)
    me.loops.foreach_get("vertex_index", idx)
    me.vertices.foreach_get("co", co)
    me.corner_normals.foreach_get("vector", nn)
    me.uv_layers["UVMap"].data.foreach_get("uv", uv)
    me.polygons.foreach_get("material_index", mat)
    p, nn, mat = co.reshape(-1, 3)[idx], nn.reshape(-1, 3), np.repeat(mat + 30, 3)
    _, inv = np.unique(np.column_stack([idx, np.round(nn * 30).astype(np.int32)]), axis=0, return_inverse=True)
    inv = inv.ravel()
    ao = (np.bincount(inv, ao) / np.bincount(inv))[inv].astype(np.float32)
    ao[(mat >= LAMP) & (mat != WATER)] = 1.0
    below = p[:, 2] < -0.01
    ao[below] = np.minimum(ao[below], 0.1)
    return dict(p=p, n=nn, uv=uv.reshape(-1, 2), mat=mat, ao=ao)


def surfaces(a):
    t = a["p"].reshape(-1, 3, 3)
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2
    ok = (t[:, :, 2].max(1) > 0.01) & (a["mat"][::3] < LAMP)
    return t.mean(1)[ok], a["n"].reshape(-1, 3, 3).mean(1)[ok], area[ok], a["ao"].reshape(-1, 3).mean(1)[ok]


def match(a, near, local, wide):
    """Gives a simpler mesh the light of the near one: no jump between them."""
    def kind(n):
        return np.where(n[:, 2] > 0.6, 0, np.where(n[:, 2] < -0.4, 1, 2))
    (p, n, s, l), (_, n1, s1, l1), ao = surfaces(near), surfaces(a), a["ao"]
    k, k1, ka = kind(n), kind(n1), kind(a["n"])
    for c in range(3):
        if (k == c).any() and (k1 == c).any():
            want, got = np.average(l[k == c], weights=s[k == c]), np.average(l1[k1 == c], weights=s1[k1 == c])
            ao[ka == c] *= np.clip(want / max(got, 0.02), 0.5, 1.6)
    if local:
        r = wide * 0.09
        for i in np.where(a["p"][:, 2] >= 0)[0]:
            w = s * np.clip(1 - ((p - a["p"][i]) ** 2).sum(1) / (r * r), 0, 1) * (n @ a["n"][i] > 0.6)
            own = r * r * 0.15
            ao[i] = (ao[i] * own + (w * l).sum()) / (own + w.sum())
    a["ao"] = np.clip(ao, 0, 1)
