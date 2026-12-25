"""The airframe, propulsion and imaging hardware, built from real, licensed meshes.

Frame, motors, propellers and flight controller come from the NXP HoverGames / Holybro X500 simulation model, the
depth camera from Luxonis OAK-D Lite and the rangefinder from a LightWare LW20 model: all from PX4-gazebo-models,
BSD-3-Clause (run tools/fetch-sources.sh). The airframe and propulsion are scaled up uniformly to an 800 mm class
aircraft; electronics and sensors keep their true size. Parts with no licensed mesh are marked STAND-IN.

Node names and pivot behaviour match what the website's animation expects.
"""
import math
import os

import numpy as np

import bpy
import bmesh
from mathutils import Matrix, Vector

import collada_io
import pbr
from kit import B, box, cyl, empty, lathe, mat, mesh, plate, rounded_rect, circle, screw, tube, world, HERE

SRC = os.environ.get("PX4_MODELS", os.path.join(HERE, "../../.build/sources/px4-gazebo-models/models"))
CORNERS = {"FR": (1, 1), "FL": (-1, 1), "RL": (-1, -1), "RR": (1, -1)}
MOTOR_XZ = 4.0 / math.sqrt(2)
AIR = MOTOR_XZ / 0.174          # metres in the source -> site units for the enlarged airframe
TRUE = 10.0                     # metres -> site units (decimetres) for electronics and sensors
Y0 = 0.25                       # height of the source frame's origin (its top plate)
GROUND_Y = Y0 - 0.253 * AIR
MOTOR_BASE_Y = Y0 + 0.007 * AIR - 0.11
PROP_Y = Y0 + 0.032 * AIR
BATTERY_MOUNT_Y = -1.3          # hangs under the payload platform of the frame
ARM_Y = Y0 - 0.013 * AIR


def materials():
    return {
        "carbon": pbr.carbon_twill(),
        "blade": pbr.carbon_twill("carbon_blade", relief=0.35, depth=0.55),   # moulded blades are smoother
        "gunmetal": pbr.anodised("ano_gunmetal", "#4a4f5c"),
        "black": pbr.anodised("ano_black", "#1d1f26", 0.4),
        "blue": pbr.anodised("ano_blue", "#075cea", 0.28),
        "alu": pbr.anodised("aluminium", "#c3c8d2", 0.3),
        "nylon": pbr.moulded("nylon", "#16181e", 0.55),
        "shell": pbr.moulded("fc_shell", "#d9dce3", 0.42, 0.35),
        "rubber": pbr.rubber(),
        "damper": pbr.moulded("damper_blue", "#0b49b8", 0.6),
        "foam": pbr.foam(),
        "shrink": pbr.heat_shrink(),
        "copper": pbr.material("copper_wire", "#c4763a", rough=0.28, metal=1.0),
        "gold": pbr.material("gold_pin", "#d9ae52", rough=0.26, metal=1.0),
        "orange": pbr.moulded("orange_tip", "#f47721", 0.36, 0.3),
        "red": pbr.moulded("red_silicone", "#c4101c", 0.45, 0.3),
        "glass": pbr.material("optic_glass", "#04060c", rough=0.03, metal=0.2, coat=1.0, coat_rough=0.02),
        "coating": pbr.material("lens_coating", "#0c1f57", rough=0.06, metal=0.8, coat=1.0, coat_rough=0.02),
    }


# ------------------------------------------------------------------ mesh handling
def components(obj):
    """Connected pieces of a source mesh as (verts Nx3 in source metres, faces)."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for start in bm.verts:
        if start.index in seen:
            continue
        stack, group = [start], []
        seen.add(start.index)
        while stack:
            v = stack.pop()
            group.append(v)
            for e in v.link_edges:
                other = e.other_vert(v)
                if other.index not in seen:
                    seen.add(other.index)
                    stack.append(other)
        faces = {f.index for v in group for f in v.link_faces}
        if not faces:
            continue
        index = {v.index: i for i, v in enumerate(group)}
        out.append((np.array([v.co for v in group]), [[index[v.index] for v in bm.faces[f].verts] for f in sorted(faces)]))
    bm.free()
    return out


def read(path):
    parts = collada_io.load(os.path.join(SRC, path), "src")
    out = []
    for obj, key, _ in parts:
        out += [(key, v, f) for v, f in components(obj)]
        bpy.data.objects.remove(obj)
    return out


def cut(verts, faces, point, normal):
    """Splits faces along a plane so a material boundary can follow it exactly."""
    bm = bmesh.new()
    made = [bm.verts.new(v) for v in verts]
    for f in faces:
        try:
            bm.faces.new([made[i] for i in f])
        except ValueError:        # a duplicate face in the source mesh
            pass
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=point, plane_no=normal)
    bm.verts.index_update()
    out = np.array([v.co for v in bm.verts]), [[v.index for v in f.verts] for f in bm.faces]
    bm.free()
    return out


def uvs_for(verts, faces, tile, mode):
    """Per-loop UVs at a physical tile size. 'tube' wraps round the piece's long axis, 'box' projects per face."""
    loops = []
    centre = verts.mean(0)
    if mode == "tube":
        _, _, vt = np.linalg.svd(verts - centre, full_matrices=False)
        axis, a, b = vt[0], vt[1], vt[2]
        rel = verts - centre
        along, pa, pb = rel @ axis, rel @ a, rel @ b
        ang = np.arctan2(pb, pa)
        radius = float(np.median(np.hypot(pa, pb))) or 0.1
        turns = max(1, round(2 * math.pi * radius / tile))
        for f in faces:
            angles = ang[f]
            if angles.max() - angles.min() > math.pi:
                angles = np.where(angles < 0, angles + 2 * math.pi, angles)
            loops += [(t / (2 * math.pi) * turns, s / tile) for t, s in zip(angles, along[f])]
    else:
        for f in faces:
            p = verts[f]
            n = np.abs(np.cross(p[1] - p[0], p[2] - p[0]))
            axes = [i for i in range(3) if i != int(np.argmax(n))]
            loops += [(v[axes[0]] / tile, v[axes[1]] / tile) for v in p]
    return loops


def place(name, verts, faces, material, parent, tile=0.6, mode="box", sharp=34):
    """verts are site coordinates; stored relative to the parent's pivot."""
    origin = world(parent)
    me = bpy.data.meshes.new(name)
    me.from_pydata([B(v) - origin for v in verts], [], faces)
    me.materials.append(material)
    layer = me.uv_layers.new()
    flat = np.array(uvs_for(np.asarray(verts), faces, tile, mode), np.float32)
    layer.data.foreach_set("uv", flat.ravel())
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(sharp))
    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    return obj


def decimate(obj, ratio):
    mod = obj.modifiers.new("d", "DECIMATE")
    mod.ratio = ratio
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    obj.modifiers.clear()
    obj.data = me


def site(verts, scale, offset=(0, 0, 0)):
    """Source axes (x forward, y left, z up) to site axes (x right, y up, z towards the viewer)."""
    return np.stack([verts[:, 1] * scale, verts[:, 2] * scale, verts[:, 0] * scale], 1) + np.array(offset)


def centre_of(pieces):
    pts = np.concatenate([p[0] for p in pieces])
    return (pts.min(0) + pts.max(0)) / 2


# ------------------------------------------------------------------ frame
def assign(key, c):
    """Which of the website's part names a piece of the source frame belongs to (source metres)."""
    x, y, z = c
    quadrant = lambda: "arm_" + {(1, 1): "FR", (-1, 1): "FL", (-1, -1): "RL", (1, -1): "RR"}[(1 if y > 0 else -1, 1 if x > 0 else -1)]
    if key.startswith("FMU"):
        return "flight_controller"
    if key.startswith("Landing"):
        return "gear_R" if y > 0 else "gear_L"
    if key == "CarbonFiber":
        if abs(x) > 0.08 and abs(y) > 0.08:
            return quadrant()
        if abs(y) > 0.06 and z < -0.05:
            return "gear_R" if y > 0 else "gear_L"
        if z > -0.006:
            return "plate_top"
        return "plate_bottom" if z > -0.03 else "battery_tray"
    if key == "Metal":
        if abs(x) > 0.12 and abs(y) > 0.12:
            return quadrant()
        return "battery_tray" if z < -0.03 else "standoffs"
    return "battery_tray"


def frame(M):
    groups = {}
    for key, v, f in read("x500_base/meshes/NXP-HGD-CF.dae"):
        c = (v.min(0) + v.max(0)) / 2
        groups.setdefault(assign(key, c), []).append((key, v, f))
    look = {"CarbonFiber": "carbon", "Metal": "gunmetal", "LandingFoam": "foam", "LandingRubber": "rubber",
            "LandingPlastic": "nylon", "RailsRubber": "rubber", "RailsAntennaHolder": "nylon"}
    # fastener positions: the source model's clamps and standoffs (screw heads are added detail)
    heads = {}
    for key, v, _ in [p for pieces in groups.values() for p in pieces]:
        c, size = (v.min(0) + v.max(0)) / 2, v.max(0) - v.min(0)
        if key == "Metal" and abs(c[2] + 0.008) < 0.002 and size[0] > 0.02:
            if abs(c[0]) > 0.12:
                owner, top = assign(key, c), -0.0025          # on the arm clamps
            else:
                owner, top = "plate_top", 0.0                 # through the top plate
            heads.setdefault(owner, []).append((c[1] * AIR, Y0 + top * AIR, c[0] * AIR))
    roots = []
    for name, pieces in groups.items():
        if name == "flight_controller":
            roots.append(flight_controller(pieces, M))
            continue
        placed = [(key, site(v, AIR, (0, Y0, 0)), f) for key, v, f in pieces]
        root = empty(name, tuple(centre_of([(v, f) for _, v, f in placed])))
        for key, v, f in placed:
            size = v.max(0) - v.min(0)
            long = sorted(size)[2] > 3 * sorted(size)[1] or name.startswith("arm_")
            material = M["blue"] if name == "standoffs" else M[look[key]]
            obj = place("piece", v, f, material, root, tile=0.34, mode="tube" if key == "CarbonFiber" and long else "box")
            if key.startswith("Rails"):
                decimate(obj, 0.4)
            if key == "LandingPlastic":
                decimate(obj, 0.22)
        for x, y, z in heads.get(name, []):
            cyl("screw_head", 0.05, 0.03, (x, y + 0.015, z), M["alu"], root, seg=12, bevel=0.006)
            cyl("screw_socket", 0.022, 0.004, (x, y + 0.031, z), M["black"], root, seg=6, bevel=0)
        roots.append(root)
    return roots


def flight_controller(pieces, M):
    """The frame model's own flight management unit (NXP FMUK66) on its dampers, at true size."""
    placed = [(key, site(v, TRUE, (0, Y0 + 0.045, 0)), f) for key, v, f in pieces]
    root = empty("flight_controller", tuple(centre_of([(v, f) for _, v, f in placed])))
    for key, v, f in placed:
        obj = place("piece", v, f, M["damper"] if key == "FMURubber" else M["shell"], root, tile=0.4)
        if key == "FMUK66":
            decimate(obj, 0.3)
    return root


# ------------------------------------------------------------------ propulsion
def motor(c, M):
    sx, sz = CORNERS[c]
    mx, mz = sx * MOTOR_XZ, sz * MOTOR_XZ
    y = MOTOR_BASE_Y
    root = empty(f"motor_{c}", (mx, y, mz))
    for _, v, f in read("x500_base/meshes/5010Base.dae"):
        place("base", site(v, AIR, (mx, y + 0.007 * AIR, mz)), f, M["black"], root, tile=0.3)
    # added detail: the stator winding that shows through the real bell's spokes
    for i in range(12):
        a = i / 12 * math.tau
        rot = Matrix.Rotation(-a, 3, "Y")
        at = lambda r, h: (mx + math.cos(a) * r, y + h, mz + math.sin(a) * r)
        box("winding", (0.13, 0.17, 0.11), at(0.31, 0.19), M["copper"], root, radius=0.04, rot=rot)
        box("tooth", (0.04, 0.2, 0.15), at(0.395, 0.19), M["alu"], root, radius=0.008, rot=rot)
    bell = empty(f"bell_{c}", (mx, y, mz), parent=root)
    top = y
    for key, v, f in read("x500_base/meshes/5010Bell.dae"):
        pts = site(v, AIR, (mx, y + 0.003 * AIR, mz))
        top = max(top, float(pts[:, 1].max()))
        place("can", pts, f, M["black"] if key == "Material.002" else M["gunmetal"], bell, tile=0.4)
    cyl("band", 0.493, 0.03, (mx, y + 0.003 * AIR + 0.0125 * AIR, mz), M["blue"], bell, seg=64, bevel=0.005)
    cyl("adapter", 0.11, 0.09, (mx, top + 0.035, mz), M["alu"], bell, seg=32, bevel=0.015)
    cyl("shaft", 0.042, PROP_Y - top, (mx, (PROP_Y + top) / 2 + 0.05, mz), M["alu"], bell, seg=16)
    d = Vector((mx, 0, mz)).normalized()
    side = Vector((-d.z, 0, d.x))
    for i in range(3):
        s = side * ((i - 1) * 0.06)
        tube("phase_wire", [tuple(Vector((mx, y + 0.06, mz)) - d * 0.2 + s), tuple(Vector((mx, ARM_Y - 0.14, mz)) - d * 0.55 + s),
                            tuple(Vector((mx, ARM_Y - 0.17, mz)) - d * 1.0 + s)], 0.022, M["rubber"], root, seg=8, samples=16)
    return root


def propeller_mesh(direction):
    """The real 13 x 4.5 propeller, centred on its hub, as source-axis metres at its true 330 mm diameter."""
    path = os.path.join(SRC, f"x500_base/meshes/1345_prop_{direction}.stl")
    bpy.ops.wm.stl_import(filepath=path)
    obj = bpy.context.selected_objects[0]
    pieces = components(obj)
    bpy.data.objects.remove(obj)
    everything = np.concatenate([v for v, _ in pieces])
    lo, hi = everything.min(0), everything.max(0)
    centre = (lo + hi) / 2
    scale = 0.330 / float((hi - lo)[:2].max())
    return [((v - centre) * scale, f) for v, f in pieces]


def prop(c, M):
    sx, sz = CORNERS[c]
    mx, mz = sx * MOTOR_XZ, sz * MOTOR_XZ
    spin = 1 if sx * sz > 0 else -1
    root = empty(f"prop_{c}", (mx, PROP_Y, mz))
    pieces = propeller_mesh("ccw" if spin > 0 else "cw")
    # turn the blades across their arm, the way a parked aircraft is photographed
    pts = np.concatenate([v for v, _ in pieces])
    far = pts[np.argmax(np.hypot(pts[:, 0], pts[:, 1]))]
    have = math.atan2(far[0], far[1])          # angle of the blade in the site x-z plane
    want = math.atan2(mz, mx) + math.pi / 2 + 0.25 * spin
    turn = want - have
    cos, sin = math.cos(turn), math.sin(turn)
    reach = float(np.hypot(pts[:, 0], pts[:, 1]).max()) * AIR
    for v, f in pieces:
        p = site(v, AIR)
        x, z = p[:, 0].copy(), p[:, 2].copy()
        p[:, 0], p[:, 2] = x * cos - z * sin + mx, x * sin + z * cos + mz
        p[:, 1] += PROP_Y
        # cut the blade cleanly where the painted tip begins
        span = Vector((math.cos(want), 0, math.sin(want)))
        p, f = cut(p, f, Vector((mx, PROP_Y, mz)) + span * (reach * 0.9), span)
        p, f = cut(p, f, Vector((mx, PROP_Y, mz)) - span * (reach * 0.9), span)
        tip, body = [], []
        for face in f:
            outer = np.hypot(*(p[face].mean(0)[[0, 2]] - (mx, mz))) > reach * 0.9
            (tip if outer else body).append(face)
        for faces, material in ((body, M["blade"]), (tip, M["orange"])):
            if faces:
                used = sorted({i for face in faces for i in face})
                remap = {old: new for new, old in enumerate(used)}
                obj = place("blade", p[used], [[remap[i] for i in face] for face in faces], material, root, tile=0.34, sharp=45)
                if len(faces) > 1500:
                    decimate(obj, 0.5)
    lathe("nut", [(0.001, 0), (0.13, 0.0), (0.12, 0.09), (0.07, 0.17), (0.001, 0.19)], (mx, PROP_Y + 0.14, mz), M["blue"],
          root, seg=32)
    return root


def esc(c, M):
    """STAND-IN: a heat-shrunk speed controller of typical 70 x 32 mm size, strapped under its arm."""
    sx, sz = CORNERS[c]
    d = Vector((sx, 0, sz)).normalized()
    side = Vector((-d.z, 0, d.x))
    at = d * 2.5 + Vector((0, ARM_Y - 0.225, 0))
    yaw = Matrix.Rotation(math.atan2(-d.z, d.x), 3, "Y")
    root = empty(f"esc_{c}", tuple(at))
    box("shrink", (0.7, 0.14, 0.32), tuple(at), M["shrink"], root, radius=0.055, rot=yaw)
    box("label", (0.36, 0.008, 0.22), tuple(at + Vector((0, -0.073, 0))), M["blue"], root, radius=0.002, rot=yaw)
    for end in (-0.37, 0.37):
        box("crimp", (0.07, 0.09, 0.26), tuple(at + d * end), M["rubber"], root, radius=0.03, rot=yaw)
    for off, material in ((-0.06, "red"), (0.06, "rubber")):
        tube("lead", [tuple(at + d * -0.39 + side * off), tuple(at + d * -0.75 + side * off + Vector((0, 0.05, 0))),
                      tuple(d * 1.15 + side * off + Vector((0, ARM_Y - 0.05, 0)))], 0.028, M[material], root, seg=8, samples=16)
    for i in (-1, 0, 1):
        tube("phase", [tuple(at + d * 0.39 + side * (i * 0.06)), tuple(at + d * 0.55 + side * (i * 0.06) + Vector((0, 0.05, 0)))],
             0.022, M["rubber"], root, seg=8, samples=6)
    return root


# ------------------------------------------------------------------ electronics, sensing, communication
def pdb(M, board):
    """STAND-IN: power distribution board between the two plates."""
    y = Y0 - 0.21
    root = empty("pdb", (0, y, 0))
    plate("board", rounded_rect(0, 0, 0.82, 0.82, 0.08), [], y, 0.02, board, root, uv_scale=1.2)
    for sx, sz in CORNERS.values():
        box("pad", (0.2, 0.012, 0.09), (sx * 0.24, y + 0.015, sz * 0.3), M["gold"], root, radius=0.004)
    for x in (-0.1, 0.1):
        cyl("cap", 0.06, 0.11, (x, y + 0.07, 0.24), M["black"], root, seg=24)
        cyl("cap_top", 0.05, 0.008, (x, y + 0.128, 0.24), M["alu"], root, seg=24)
    box("socket", (0.16, 0.08, 0.13), (-0.34, y + 0.05, 0), M["orange"], root, radius=0.015)
    for i in range(4):
        box("regulator", (0.09, 0.035, 0.09), (-0.14 + i * 0.1, y + 0.028, -0.24), M["nylon"], root, radius=0.006)
    return root


def gps(M):
    """STAND-IN: a 60 mm GNSS module on a folding carbon mast at the rear plate."""
    x, z, base = 0.0, -0.126 * AIR, Y0 - 0.025 * AIR
    root = empty("gps", (x, base, z))
    box("foot", (0.26, 0.09, 0.26), (x, base + 0.05, z), M["nylon"], root, radius=0.025)
    cyl("mast", 0.04, 1.45, (x, base + 0.8, z), M["carbon"], root, seg=20, uv_repeat=(1, 3))
    cyl("collar", 0.065, 0.11, (x, base + 0.17, z), M["gunmetal"], root, seg=24)
    lathe("puck", [(0.001, 0), (0.25, 0.0), (0.3, 0.035), (0.305, 0.085), (0.27, 0.13), (0.16, 0.16), (0.001, 0.168)],
          (x, base + 1.52, z), M["nylon"], root, seg=64)
    cyl("ring", 0.308, 0.012, (x, base + 1.58, z), M["blue"], root, seg=64, bevel=0.003)
    plate("arrow", [(x, z + 0.13), (x + 0.065, z + 0.01), (x - 0.065, z + 0.01)], [], base + 1.689, 0.006, M["orange"], root)
    return root


def telemetry(M):
    """STAND-IN: a 53 x 28 mm telemetry radio with its antenna."""
    x, y, z = 0.8, Y0 + 0.07, -0.55
    root = empty("telemetry", (x, y, z))
    box("case", (0.28, 0.11, 0.53), (x, y, z), M["black"], root, radius=0.025)
    box("label", (0.19, 0.006, 0.34), (x, y + 0.058, z), M["blue"], root, radius=0.002)
    cyl("sma", 0.045, 0.09, (x, y, z - 0.31), M["gold"], root, axis=(0, 0, 1), seg=16)
    tube("stalk", [(x, y, z - 0.35), (x + 0.03, y + 0.05, z - 0.46), (x + 0.12, y + 0.3, z - 0.52)], 0.026, M["rubber"], root, seg=12, samples=18)
    tube("whip", [(x + 0.12, y + 0.3, z - 0.52), (x + 0.34, y + 0.92, z - 0.66)], 0.042, M["rubber"], root, seg=16, samples=6)
    return root


def receiver(M):
    """STAND-IN: a radio receiver with two antennas."""
    x, y, z = -0.82, Y0 + 0.05, -0.6
    root = empty("receiver", (x, y, z))
    box("case", (0.24, 0.08, 0.36), (x, y, z), M["nylon"], root, radius=0.02)
    box("label", (0.16, 0.006, 0.22), (x, y + 0.042, z), M["orange"], root, radius=0.002)
    for dx, dz in ((-0.4, -0.15), (-0.1, -0.45)):
        tube("coax", [(x, y, z - 0.17), (x + dx * 0.55, y + 0.09, z - 0.2 + dz * 0.6), (x + dx, y + 0.3, z - 0.17 + dz)],
             0.012, M["rubber"], root, seg=8, samples=16)
        cyl("tip", 0.022, 0.13, (x + dx, y + 0.34, z - 0.17 + dz), M["alu"], root, seg=12)
    return root


def camera(M):
    """Luxonis OAK-D Lite depth camera at true size, on a bracket under the front of the frame."""
    x, y, z = 0.0, -0.66, 0.135 * AIR - 0.55
    pieces = read("OakD-Lite/meshes/OakDLite.dae")
    mid = centre_of([(v, f) for _, v, f in pieces])
    root = empty("camera", (x, y, z))
    for key, v, f in pieces:
        pts = site(v - mid, TRUE, (x, y, z))
        obj = place("oak", pts, f, M["glass"] if key.startswith("Glass") else M["gunmetal"], root, tile=0.4)
        if not key.startswith("Glass"):
            decimate(obj, 0.25)
    front = max(float(site(v - mid, TRUE, (x, y, z))[:, 2].max()) for _, v, _ in pieces)
    for dx, r in ((-0.375, 0.07), (0.0, 0.085), (0.375, 0.07)):    # the two stereo lenses and the colour camera
        cyl("lens_ring", r * 0.85, 0.008, (x + dx, y, front + 0.004), M["gunmetal"], root, axis=(0, 0, 1), seg=40, bevel=0.004)
        cyl("lens", r * 0.62, 0.012, (x + dx, y, front + 0.006), M["glass"], root, axis=(0, 0, 1), seg=40, bevel=0.006)
    top = y + 0.15
    under = Y0 - 0.051 * AIR + 0.2
    for dx in (-0.22, 0.22):
        box("strut", (0.06, under - top, 0.05), (x + dx, (under + top) / 2, z - 0.06), M["black"], root, radius=0.012)
    box("mount", (0.6, 0.06, 0.26), (x, top + 0.03, z - 0.04), M["black"], root, radius=0.015)
    return root


def rangefinder(M):
    """LightWare LW20 laser altimeter at true size, looking down."""
    x, y, z = 0.0, -0.76, -1.55
    pieces = read("LW20/meshes/LW20.dae")
    mid = centre_of([(v, f) for _, v, f in pieces])
    root = empty("rangefinder", (x, y, z))
    for _, v, f in pieces:
        r = v - mid
        pts = np.stack([r[:, 1] * TRUE + x, -r[:, 0] * TRUE + y, r[:, 2] * TRUE + z], 1)
        decimate(place("lw20", pts, f, M["nylon"], root, tile=0.3), 0.45)
    under = Y0 - 0.051 * AIR + 0.2
    box("strut", (0.16, under - (y + 0.2), 0.07), (x, (under + y + 0.2) / 2, z), M["black"], root, radius=0.015)
    return root


def drone(board):
    """Every part except the battery, in assembled position. `board` is the circuit-board material."""
    M = materials()
    roots = frame(M)
    for c in CORNERS:
        roots += [motor(c, M), prop(c, M), esc(c, M)]
    roots += [pdb(M, board), gps(M), telemetry(M), receiver(M), camera(M), rangefinder(M)]
    return roots
