"""Small modelling kit shared by the asset and render scripts.

All coordinates are given the way the website sees them (x right, y up, z towards the viewer) and converted to
Blender's z-up on the way in; the glTF exporter converts them back.
"""
import math
import os

import bpy  # must come first: it provides bmesh and mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "textures")


def B(p):
    return Vector((p[0], -p[2], p[1]))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _materials.clear()


# ---------------------------------------------------------------- materials
_materials = {}


def srgb(hex_colour):
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    h = hex_colour.lstrip("#")
    return tuple(lin(int(h[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def image_from_array(name, rgb):
    """rgb: float array (h, w, 3) in 0..1, top row first."""
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, alpha=True)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[:, :, :3] = rgb[::-1]
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def carbon_image():
    n, cell = 256, 16
    y, x = np.mgrid[0:n, 0:n]
    cx, cy = x // cell, y // cell
    warp = ((cx + cy) % 4) < 2
    along = np.where(warp, (x % cell) / cell, (y % cell) / cell)
    shade = 0.075 + 0.075 * np.sin(np.pi * along) + np.where(warp, 0.035, 0.0)
    return image_from_array("carbon", np.dstack([shade, shade * 1.03, shade * 1.12]).astype(np.float32))


def mat(name, colour="#ffffff", rough=0.5, metal=0.0, image=None, emission=None, alpha=1.0, coat=0.0):
    if name in _materials:
        return _materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(colour)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if image is not None:
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = image
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if emission:
        bsdf.inputs["Emission Color"].default_value = srgb(emission[0])
        bsdf.inputs["Emission Strength"].default_value = emission[1]
    if alpha < 1:
        bsdf.inputs["Alpha"].default_value = alpha
    _materials[name] = m
    return m


def palette():
    """The materials every model draws from, so the hardware reads as one family."""
    carbon = bpy.data.images.get("carbon") or carbon_image()
    pcb = bpy.data.images.get("pcb.png") or bpy.data.images.load(os.path.join(TEX, "pcb.png"))
    pcb.pack()
    return {
        "carbon": mat("carbon", rough=0.32, metal=0.25, image=carbon, coat=0.4),
        "plastic": mat("plastic", "#1a1c22", rough=0.42),
        "rubber": mat("rubber", "#101116", rough=0.7),
        "alu": mat("alu", "#b9bfca", rough=0.32, metal=1.0),
        "gunmetal": mat("gunmetal", "#3a404d", rough=0.34, metal=0.9),
        "blue": mat("anodised_blue", "#075cea", rough=0.3, metal=0.75),
        "orange": mat("anodised_orange", "#f47721", rough=0.36, metal=0.45),
        "navy": mat("navy", "#0b2260", rough=0.38, metal=0.3),
        "white": mat("white", "#eef0f5", rough=0.4),
        "copper": mat("copper", "#c4763a", rough=0.32, metal=1.0),
        "gold": mat("gold", "#d9ae52", rough=0.3, metal=1.0),
        "red": mat("red_wire", "#d81420", rough=0.38),
        "yellow": mat("yellow", "#ffa400", rough=0.4),
        "pcb": mat("pcb", rough=0.45, metal=0.2, image=pcb),
        "glass": mat("lens", "#06122c", rough=0.04, metal=0.6, coat=1.0),
        "led": mat("led", "#2f8bff", rough=0.3, emission=("#2f8bff", 3.0)),
        "screen": mat("screen", "#0b1d46", rough=0.1, emission=("#1552c4", 0.6)),
    }


# ---------------------------------------------------------------- objects
def empty(name, at=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = B(at)
    if parent:
        o.parent = parent
        o.location = B(at) - world(parent)
    return o


def world(o):
    p = Vector((0, 0, 0))
    while o:
        p += o.location
        o = o.parent
    return p


def mesh(name, verts, faces, material, parent=None, uvs=None, sharp=38, flat=False):
    """verts are absolute site coordinates; they are stored relative to the parent's pivot."""
    origin = world(parent) if parent else Vector((0, 0, 0))
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(v) - origin for v in verts], [], faces)
    me.materials.append(material)
    if uvs is not None:
        layer = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[me.loops[li].vertex_index]
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = not flat
    if not flat:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def box(name, size, at, material, parent=None, radius=0.02, segments=3, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    r = min(radius, min(size) * 0.45)
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=r, segments=segments, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    R = rot if rot is not None else Matrix.Identity(3)
    verts = [tuple(R @ v.co + Vector(at)) for v in bm.verts]
    bm.verts.index_update()
    faces = [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return mesh(name, verts, faces, material, parent, sharp=50)


def frame_from(axis):
    """Two unit vectors perpendicular to axis."""
    a = Vector(axis).normalized()
    ref = Vector((0, 1, 0)) if abs(a.y) < 0.9 else Vector((1, 0, 0))
    u = ref.cross(a).normalized()
    return a, u, a.cross(u).normalized()


def lathe(name, profile, at, material, parent=None, axis=(0, 1, 0), seg=40, sharp=35, uv_repeat=None):
    """Revolves [(radius, height), ...] about an axis through `at`."""
    a, u, v = frame_from(axis)
    verts, uvs, faces = [], [], []
    n = len(profile)
    for i in range(seg + 1):
        t = i / seg * math.tau
        radial = u * math.cos(t) + v * math.sin(t)
        for k, (r, h) in enumerate(profile):
            verts.append(tuple(Vector(at) + a * h + radial * r))
            if uv_repeat:
                uvs.append((i / seg * uv_repeat[0], h * uv_repeat[1]))
    for i in range(seg):
        for k in range(n - 1):
            p = i * n + k
            faces.append([p, p + n, p + n + 1, p + 1])
    return mesh(name, verts, faces, material, parent, uvs or None, sharp)


def cyl(name, radius, height, at, material, parent=None, axis=(0, 1, 0), seg=32, bevel=0.012, uv_repeat=None):
    b = min(bevel, radius * 0.4, height * 0.4)
    h = height / 2
    profile = [(0.0001, -h), (radius - b, -h), (radius, -h + b), (radius, h - b), (radius - b, h), (0.0001, h)]
    return lathe(name, profile, at, material, parent, axis, seg, 40, uv_repeat)


def tube(name, points, radius, material, parent=None, seg=10, samples=40):
    """A cable through the control points (Catmull-Rom)."""
    pts = [Vector(p) for p in points]
    ext = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    path = []
    spans = len(pts) - 1
    for s in range(samples + 1):
        f = s / samples * spans
        i = min(int(f), spans - 1)
        t = f - i
        p0, p1, p2, p3 = ext[i:i + 4]
        path.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                           + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    verts, faces = [], []
    side = None
    for i, p in enumerate(path):
        tangent = (path[min(i + 1, samples)] - path[max(i - 1, 0)]).normalized()
        # parallel transport: carry the previous side vector along so the tube never twists
        if side is None:
            side = frame_from(tangent)[1]
        side = (side - tangent * side.dot(tangent)).normalized()
        other = tangent.cross(side)
        for k in range(seg):
            a = k / seg * math.tau
            verts.append(tuple(p + (side * math.cos(a) + other * math.sin(a)) * radius))
    for i in range(samples):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append([a, b, b + seg, a + seg])
    faces.append(list(range(seg))[::-1])
    faces.append([samples * seg + k for k in range(seg)])
    return mesh(name, verts, faces, material, parent, sharp=60)


def circle(cx, cz, r, n=24, start=0.0):
    return [(cx + math.cos(start + i / n * math.tau) * r, cz + math.sin(start + i / n * math.tau) * r) for i in range(n)]


def rounded_rect(cx, cz, w, d, r, n=5):
    out = []
    for qx, qz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + qx * (w / 2 - r) + math.cos(a) * r, cz + qz * (d / 2 - r) + math.sin(a) * r))
    return out


def plate(name, outline, holes, y, thickness, material, parent=None, uv_scale=1.0, bevel=0.012):
    """A flat cut plate in the x-z plane, with holes and a chamfered edge."""
    loops = [outline] + list(holes)
    flat = [p for loop in loops for p in loop]
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in loop] for loop in loops])
    n = len(flat)
    top, bot = y + thickness / 2, y - thickness / 2
    verts = [(x, top, z) for x, z in flat] + [(x, bot, z) for x, z in flat]
    faces = [list(t) for t in tris] + [[i + n for i in t][::-1] for t in tris]
    start = 0
    for loop in loops:
        m = len(loop)
        for i in range(m):
            a, b = start + i, start + (i + 1) % m
            faces.append([a, b, b + n, a + n])
        start += m
    uvs = [(x * uv_scale, z * uv_scale) for x, z in flat] * 2
    return mesh(name, verts, faces, material, parent, uvs, sharp=30)


def screw(name, at, parent, material, r=0.045):
    cyl(name, r, 0.03, (at[0], at[1], at[2]), material, parent, seg=14, bevel=0.008)
    cyl(name + "_socket", r * 0.45, 0.012, (at[0], at[1] + 0.018, at[2]), palette()["rubber"], parent, seg=6, bevel=0)


def bake_and_export(path, roots):
    bpy.ops.object.select_all(action="DESELECT")

    def select(o):
        o.select_set(True)
        for c in o.children:
            select(c)

    for r in roots:
        select(r)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_image_format="AUTO", export_texcoords=True,
                              export_normals=True, export_animations=False, export_cameras=False, export_lights=False)


def merge_by_material(root):
    """Joins the meshes directly under `root` that share a material, to keep draw calls low."""
    groups = {}
    for child in [c for c in root.children if c.type == "MESH"]:
        groups.setdefault(child.data.materials[0].name, []).append(child)
    for name, objs in groups.items():
        if len(objs) > 1:
            bpy.ops.object.select_all(action="DESELECT")
            for o in objs:
                o.select_set(True)
            bpy.context.view_layer.objects.active = objs[0]
            bpy.ops.object.join()
        obj = objs[0]
        obj.name = f"{root.name}__{name}"
    for c in [c for c in root.children if c.type == "EMPTY"]:
        merge_by_material(c)
