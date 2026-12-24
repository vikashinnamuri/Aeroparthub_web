"""The hardware itself. Each function builds one part under its own pivot, in its ASSEMBLED position.

Units are roughly decimetres. These are illustrative prototype models made from the supplied battery picture and
general knowledge of multirotor hardware; they are not measured from, or copied from, any manufacturer's product.
"""
import math

from mathutils import Matrix, Vector

from kit import (TEX, box, circle, cyl, empty, lathe, mat, merge_by_material, mesh, os, palette, plate,
                 rounded_rect, screw, tube, bpy)

# Battery body, from the proportions in the reference picture.
BW, BH, BD = 1.24, 1.86, 0.74
ARM_R = 4.0                     # motor distance from the centre
CORNERS = {"FR": (1, 1), "FL": (-1, 1), "RL": (-1, -1), "RR": (1, -1)}
MOTOR_BASE_Y = 0.2
PROP_Y = 0.97
BATTERY_MOUNT_Y = 0.255 + 0.06 + BD / 2


def motor_xz(c):
    sx, sz = CORNERS[c]
    k = ARM_R / math.sqrt(2)
    return sx * k, sz * k


# ------------------------------------------------------------------ battery
def rounded_outline(w, h, top, bottom, n=8):
    """Front outline of the pack: broad shoulders at the top, tight corners below."""
    pts = []
    for sx, sy, a0, r in ((1, -1, -90, bottom), (1, 1, 0, top), (-1, 1, 90, top), (-1, -1, 180, bottom)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((sx * (w / 2 - r) + math.cos(a) * r, sy * (h / 2 - r) + math.sin(a) * r))
    return pts


def extruded_body(name, material, parent):
    bevel = 0.055
    rings = []  # (inset, z)
    for i in range(7):
        a = math.radians(90 * i / 6)
        rings.append((bevel * (1 - math.sin(a)), BD / 2 - bevel * (1 - math.cos(a))))
    rings = rings + [(inset, -z) for inset, z in reversed(rings)]
    verts, faces = [], []
    n = None
    for inset, z in rings:
        outline = rounded_outline(BW - inset * 2, BH - inset * 2, max(0.19 - inset, 0.02), max(0.07 - inset, 0.01))
        n = len(outline)
        verts += [(x, y, z) for x, y in outline]
    for r in range(len(rings) - 1):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            faces.append([a, b, b + n, a + n])
    faces.append(list(range(n)))
    faces.append([(len(rings) - 1) * n + i for i in range(n)][::-1])
    return mesh(name, verts, faces, material, parent, sharp=40)


def battery():
    P = palette()
    root = empty("battery")
    body = empty("batt_body", parent=root)
    shell = mat("battery_shell", "#17191f", rough=0.38, coat=0.3)
    extruded_body("shell", shell, body)

    # side seams and a base lip, so the case reads as a moulded two-part shell
    for x in (-BW / 2 - 0.002, BW / 2 + 0.002):
        box("seam", (0.008, BH - 0.22, 0.02), (x, -0.02, 0.06), P["rubber"], body, radius=0.002)

    # label: a rounded sheet with its own planar UVs
    lw, lh = 1.09, 1.56
    outline = rounded_outline(lw, lh, 0.035, 0.035, 5)
    z = BD / 2 + 0.004
    verts = [(x, y - 0.075, z) for x, y in outline]
    uvs = [(x / lw + 0.5, y / lh + 0.5) for x, y in outline]
    label_img = bpy.data.images.load(os.path.join(TEX, "label.png"))
    label_img.pack()
    label = mat("battery_label", rough=0.42, image=label_img)
    mesh("label", verts, [list(range(len(verts)))], label, body, uvs, flat=True)

    # hook-and-loop pad the strap comes out of
    box("pad", (0.68, 0.13, 0.42), (0, BH / 2 + 0.035, 0), mat("velcro", "#0c0d10", rough=1.0), body, radius=0.05)

    # carrying strap: a webbing band swept along the loop
    strap = empty("batt_strap", (0, BH / 2, 0), parent=root)
    ctrl = [(-0.5, 0.85), (-0.43, 0.96), (-0.34, 1.2), (-0.18, 1.46), (0.03, 1.555), (0.23, 1.45), (0.39, 1.2),
            (0.47, 0.99), (0.515, 0.85)]
    ext = [ctrl[0]] + ctrl + [ctrl[-1]]
    path = []
    for i in range(len(ctrl) - 1):
        p0, p1, p2, p3 = (Vector(ext[i + k]) for k in range(4))
        for s in range(8):
            t = s / 8
            path.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                               + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    path.append(Vector(ctrl[-1]))
    webbing = mat("strap_webbing", "#0a55e0", rough=0.82)
    stitch = mat("strap_stitch", "#3f86ff", rough=0.75)

    def band(name, offset, width, z0, material):
        verts, faces = [], []
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            normal = Vector((-t.y, t.x))
            for side, depth in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
                q = p + normal * (side * offset)
                verts.append((q.x, q.y, z0 + depth * width / 2))
        for i in range(len(path) - 1):
            for k in range(4):
                a, b = i * 4 + k, i * 4 + (k + 1) % 4
                faces.append([a, b, b + 4, a + 4])
        mesh(name, verts, faces, material, strap, sharp=50)

    band("webbing", 0.016, 0.27, 0.0, webbing)
    for z0 in (-0.108, -0.036, 0.036, 0.108):
        band("rib", 0.0195, 0.022, z0, stitch)

    # balance/power port on the side of the case
    port = empty("batt_port", parent=root)
    cyl("boss", 0.135, 0.075, (-BW / 2 - 0.1, 0.55, 0), P["rubber"], port)
    cyl("boss_ring", 0.108, 0.02, (-BW / 2 - 0.1, 0.595, 0), P["plastic"], port)
    box("boss_neck", (0.13, 0.08, 0.2), (-BW / 2 - 0.02, 0.55, 0), P["rubber"], port)
    for dx in (-0.155, -0.045):
        screw("port_screw", (-BW / 2 + dx, 0.595, 0), port, P["gunmetal"], 0.018)

    def leads(group, points):
        tube("lead_main", points, 0.052, P["rubber"], group, seg=14)
        tube("lead_red", [(p[0] - 0.004, p[1], p[2] + 0.064) for p in points[:-1]] +
             [(points[-1][0], points[-1][1], points[-1][2] + 0.02)], 0.022, P["red"], group)

    def connector(group, end, direction):
        d = Vector(direction).normalized()

        def piece(name, r0, r1, start, length, material, seg=24):
            lathe(name, [(0.001, start), (r0, start), (r1, start + length), (0.001, start + length)], end, material,
                  group, axis=tuple(d), seg=seg)

        piece("boot", 0.066, 0.076, -0.03, 0.17, P["rubber"])
        for i in range(5):
            piece("boot_rib", 0.084 + i * 0.003, 0.084 + i * 0.003, 0.13 + i * 0.036, 0.022, P["rubber"])
        piece("sleeve", 0.072, 0.072, 0.14, 0.2, P["rubber"])
        piece("flange", 0.104, 0.102, 0.33, 0.05, P["plastic"])
        piece("ring", 0.096, 0.096, 0.378, 0.075, P["yellow"])
        piece("plug", 0.102, 0.096, 0.452, 0.2, P["plastic"])
        piece("plug_face", 0.07, 0.07, 0.65, 0.012, P["gold"])

    # lead as it hangs on the bench
    show = empty("batt_lead_show", parent=root)
    x = -BW / 2
    hang = [(x - 0.12, 0.52, 0), (x - 0.165, 0.38, 0.01), (x - 0.245, 0.15, 0.015), (x - 0.29, -0.09, 0.008)]
    leads(show, hang)
    connector(show, hang[-1], (-0.19, -1, 0))

    # lead as routed when mounted: out, back past the top plate, then into the power board
    mount = empty("batt_lead_mount", parent=root)
    route = [(x - 0.12, 0.52, 0), (x - 0.34, 0.47, -0.08), (x - 0.62, 0.34, -0.36), (x - 0.62, 0.2, -0.64),
             (x - 0.34, 0.12, -0.72), (x + 0.02, 0.1, -0.72)]
    leads(mount, route)
    lathe("mount_plug", [(0.001, 0), (0.1, 0), (0.1, 0.16), (0.001, 0.16)], route[-1], P["yellow"], mount,
          axis=(1, 0, 0), seg=24)
    return root


# ------------------------------------------------------------------ airframe
def chamfered(half, cut):
    a = half - cut
    return [(half, a), (a, half), (-a, half), (-half, a), (-half, -a), (-a, -half), (a, -half), (half, -a)]


def centre_plate(name, y, holes):
    P = palette()
    root = empty(name, (0, y, 0))
    plate("plate", chamfered(1.18, 0.5), holes, y, 0.07, P["carbon"], root, uv_scale=0.9)
    for sx, sz in CORNERS.values():
        for dx, dz in ((0.62, 0.92), (0.92, 0.62), (0.34, 0.66), (0.66, 0.34)):
            screw("bolt", (sx * dx, y + 0.045, sz * dz), root, P["alu"])
    return root


def plate_top():
    holes = [circle(0, 0, 0.33, 32)] + [rounded_rect(sx * 0.82, 0, 0.16, 0.62, 0.07) for sx in (-1, 1)] + \
            [rounded_rect(0, sz * 0.82, 0.62, 0.16, 0.07) for sz in (-1, 1)]
    return centre_plate("plate_top", 0.22, holes)


def plate_bottom():
    holes = [rounded_rect(sx * 0.8, 0, 0.18, 0.7, 0.08) for sx in (-1, 1)]
    return centre_plate("plate_bottom", -0.22, holes)


def standoffs():
    P = palette()
    root = empty("standoffs")
    for x, z in ((1.0, 0.42), (0.42, 1.0), (-1.0, 0.42), (-0.42, 1.0), (1.0, -0.42), (0.42, -1.0), (-1.0, -0.42),
                 (-0.42, -1.0)):
        cyl("post", 0.052, 0.38, (x, 0, z), P["blue"], root, seg=16)
    return root


def battery_tray():
    P = palette()
    root = empty("battery_tray", (0, 0.29, 0))
    plate("tray", rounded_rect(0, 0, 1.34, 1.78, 0.14), [rounded_rect(0, 0, 0.74, 1.1, 0.16)], 0.285, 0.045,
          P["plastic"], root)
    for x in (-0.66, 0.66):
        box("rail", (0.07, 0.16, 1.5), (x, 0.36, 0), P["gunmetal"], root, radius=0.025)
    for z in (-0.5, 0.5):
        for x in (-0.69, 0.69):
            box("buckle", (0.06, 0.2, 0.18), (x, 0.42, z), P["blue"], root, radius=0.02)
    return root


def arm(c):
    P = palette()
    sx, sz = CORNERS[c]
    mx, mz = motor_xz(c)
    d = Vector((mx, 0, mz)).normalized()
    root = empty(f"arm_{c}", (d.x * 0.9, 0, d.z * 0.9))
    a, b = d * 0.55, Vector((mx, 0, mz)) - d * 0.3
    length = (b - a).length
    mid = (a + b) / 2
    cyl("tube", 0.17, length, tuple(mid), P["carbon"], root, axis=tuple(d), seg=32, uv_repeat=(4, 1.0))
    yaw = Matrix.Rotation(math.atan2(-d.z, d.x), 3, "Y")
    # root clamp
    box("clamp", (0.34, 0.37, 0.46), tuple(d * 1.34), P["gunmetal"], root, radius=0.05, rot=yaw)
    box("clamp_band", (0.07, 0.385, 0.475), tuple(d * 1.34), P["blue"], root, radius=0.012, rot=yaw)
    # motor mount
    box("mount_clamp", (0.56, 0.36, 0.44), tuple(Vector((mx, -0.01, mz)) - d * 0.12), P["gunmetal"], root,
        radius=0.09, rot=yaw)
    cyl("mount_plate", 0.5, 0.07, (mx, MOTOR_BASE_Y - 0.035, mz), P["gunmetal"], root, seg=40)
    cyl("mount_ring", 0.515, 0.02, (mx, MOTOR_BASE_Y - 0.045, mz), P["blue"], root, seg=40, bevel=0.004)
    # navigation light under the tip: white at the front, orange at the back
    light = mat("nav_front", "#ffffff", emission=("#cfe1ff", 2.0)) if sz > 0 else \
        mat("nav_rear", "#f47721", emission=("#f47721", 2.0))
    cyl("nav_light", 0.09, 0.07, (mx, -0.22, mz), light, root, seg=20)
    return root


def gear(side):
    P = palette()
    s = 1 if side == "R" else -1
    root = empty(f"gear_{side}", (s * 1.0, -0.25, 0))
    for z in (-0.62, 0.62):
        tube("leg", [(s * 0.82, -0.22, z), (s * 1.06, -0.55, z), (s * 1.34, -1.72, z * 1.12)], 0.085, P["carbon"],
             root, seg=16, samples=24)
        box("foot_clamp", (0.26, 0.2, 0.22), (s * 1.34, -1.73, z * 1.12), P["gunmetal"], root, radius=0.05)
        box("root_clamp", (0.3, 0.14, 0.24), (s * 0.82, -0.3, z), P["gunmetal"], root, radius=0.04)
    cyl("skid", 0.095, 3.2, (s * 1.34, -1.75, 0), P["carbon"], root, axis=(0, 0, 1), seg=20, uv_repeat=(3, 1.2))
    for z in (-1.66, 1.66):
        cyl("cap", 0.108, 0.18, (s * 1.34, -1.75, z), P["rubber"], root, axis=(0, 0, 1), seg=20, bevel=0.05)
    return root


# ------------------------------------------------------------------ propulsion
def motor(c):
    P = palette()
    mx, mz = motor_xz(c)
    y = MOTOR_BASE_Y
    root = empty(f"motor_{c}", (mx, y, mz))
    at = lambda h: (mx, y + h, mz)
    # stator: base, iron teeth and copper windings, visible between the bell's spokes
    cyl("base", 0.47, 0.08, at(0.04), P["gunmetal"], root, seg=48)
    cyl("hub", 0.2, 0.42, at(0.29), P["gunmetal"], root, seg=24)
    for i in range(12):
        a = i / 12 * math.tau
        rot = Matrix.Rotation(-a, 3, "Y")
        centre = lambda r, h: tuple(Vector(at(h)) + Vector((math.cos(a) * r, 0, math.sin(a) * r)))
        box("winding", (0.15, 0.26, 0.15), centre(0.31, 0.27), P["copper"], root, radius=0.055, rot=rot)
        box("tooth", (0.05, 0.3, 0.19), centre(0.41, 0.27), P["alu"], root, radius=0.01, rot=rot)

    bell = empty(f"bell_{c}", (mx, y, mz), parent=root)
    lathe("skirt", [(0.475, 0.095), (0.525, 0.11), (0.54, 0.15), (0.54, 0.19), (0.475, 0.19)], (mx, y, mz), P["blue"],
          bell, seg=56)
    lathe("shoulder", [(0.47, 0.41), (0.54, 0.41), (0.54, 0.49), (0.5, 0.535), (0.4, 0.545), (0.4, 0.51),
                       (0.47, 0.49), (0.47, 0.41)], (mx, y, mz), P["gunmetal"], bell, seg=56)
    for i in range(8):
        a = (i + 0.5) / 8 * math.tau
        rot = Matrix.Rotation(-a, 3, "Y")
        out = Vector((math.cos(a), 0, math.sin(a)))
        box("wall", (0.055, 0.24, 0.17), tuple(Vector(at(0.3)) + out * 0.51), P["gunmetal"], bell, radius=0.012,
            rot=rot)
        box("spoke", (0.34, 0.035, 0.1), tuple(Vector(at(0.53)) + out * 0.27), P["gunmetal"], bell, radius=0.012,
            rot=rot)
    cyl("cap", 0.17, 0.08, at(0.55), P["gunmetal"], bell, seg=32, bevel=0.025)
    cyl("accent", 0.546, 0.028, at(0.445), P["orange"], bell, seg=56, bevel=0.004)
    cyl("adapter", 0.13, 0.11, at(0.64), P["alu"], bell, seg=28, bevel=0.02)
    cyl("shaft", 0.045, 0.2, at(0.76), P["alu"], bell, seg=16)
    for i in range(3):
        tube("phase_wire", [(mx + (i - 1) * 0.07, y + 0.02, mz), (mx * 0.93 + (i - 1) * 0.07, y - 0.09, mz * 0.93),
                            (mx * 0.86, -0.05, mz * 0.86)], 0.022, P["rubber"], root, seg=8, samples=14)
    return root


def blade(name, hub, direction, spin, material, tip_material, parent, radius=2.35):
    """One twisted, tapered aerofoil blade, lofted section by section."""
    d = Vector((math.cos(direction), 0, math.sin(direction)))
    tangent = Vector((-d.z, 0, d.x)) * spin
    sections, points = 34, 16
    verts, faces, face_mats = [], [], []
    for s in range(sections + 1):
        t = s / sections
        r = 0.16 + (radius - 0.16) * t
        chord = 0.17 + 0.25 * math.sin(math.pi * min(1.0, t * 1.45) * 0.72) * (1 - t * 0.55)
        if t > 0.9:
            chord *= math.sqrt(max(0.05, 1 - ((t - 0.9) / 0.105) ** 2))
        twist = math.radians(24 - 17 * t)
        thick = 0.05 * (1 - 0.7 * t)
        sweep = -0.1 * t * t
        for k in range(points):
            a = k / points * math.tau
            u = math.cos(a) * 0.5
            camber = (1 - (2 * u) ** 2) * 0.03
            v = math.sin(a) * 0.5 * thick * (1.2 - u) + camber * (1 - t * 0.5)
            x = u * chord
            off_t = x * math.cos(twist) - v * math.sin(twist) + sweep
            off_y = x * math.sin(twist) + v * math.cos(twist)
            p = Vector(hub) + d * r + tangent * off_t + Vector((0, off_y + 0.03 * t * t, 0))
            verts.append(tuple(p))
    tip_from = int(sections * 0.86)
    body_faces, tip_faces = [], []
    for s in range(sections):
        for k in range(points):
            a, b = s * points + k, s * points + (k + 1) % points
            (tip_faces if s >= tip_from else body_faces).append([a, b, b + points, a + points])
    body_faces.append(list(range(points)))
    tip_faces.append([sections * points + k for k in range(points)])
    for label, group, m in (("body", body_faces, material), ("tip", tip_faces, tip_material)):
        used = sorted({i for f in group for i in f})
        remap = {old: new for new, old in enumerate(used)}
        mesh(f"{name}_{label}", [verts[i] for i in used], [[remap[i] for i in f] for f in group], m, parent, sharp=50)


def prop(c):
    P = palette()
    mx, mz = motor_xz(c)
    sx, sz = CORNERS[c]
    spin = 1 if sx * sz > 0 else -1
    root = empty(f"prop_{c}", (mx, PROP_Y, mz))
    blade_mat = mat("prop_blade", "#14161c", rough=0.26, metal=0.2, coat=0.5)
    start = math.atan2(mz, mx) + math.pi / 2 + 0.25 * spin
    for i in (0, 1):
        blade(f"blade{i}", (mx, PROP_Y, mz), start + i * math.pi, spin, blade_mat, P["orange"], root)
    cyl("hub", 0.19, 0.13, (mx, PROP_Y, mz), P["plastic"], root, seg=32, bevel=0.04)
    cyl("washer", 0.12, 0.03, (mx, PROP_Y + 0.08, mz), P["alu"], root, seg=32)
    lathe("nut", [(0.001, 0.09), (0.09, 0.095), (0.082, 0.16), (0.055, 0.2), (0.001, 0.215)], (mx, PROP_Y, mz),
          P["blue"], root, seg=28)
    return root


# ------------------------------------------------------------------ electronics, sensing, communication
def esc(c):
    P = palette()
    mx, mz = motor_xz(c)
    d = Vector((mx, 0, mz)).normalized()
    at = d * 2.45 + Vector((0, -0.31, 0))
    yaw = Matrix.Rotation(math.atan2(-d.z, d.x), 3, "Y")
    side = Vector((-d.z, 0, d.x))
    root = empty(f"esc_{c}", tuple(at))
    box("case", (0.82, 0.19, 0.42), tuple(at), P["gunmetal"], root, radius=0.035, rot=yaw)
    for i in range(7):
        box("fin", (0.6, 0.05, 0.02), tuple(at + side * ((i - 3) * 0.052) + Vector((0, -0.115, 0))), P["gunmetal"],
            root, radius=0.004, rot=yaw)
    box("plate", (0.5, 0.012, 0.3), tuple(at + Vector((0, 0.1, 0))), P["blue"], root, radius=0.003, rot=yaw)
    for end, m in ((-0.45, P["plastic"]), (0.45, P["plastic"])):
        box("end", (0.09, 0.15, 0.36), tuple(at + d * end), m, root, radius=0.025, rot=yaw)
    for i, m in ((-1, P["red"]), (0, P["rubber"]), (1, P["rubber"])):
        tube("wire", [tuple(at + d * -0.47 + side * (i * 0.08)),
                      tuple(at + d * -0.8 + side * (i * 0.07) + Vector((0, 0.06, 0))),
                      tuple(d * 1.3 + side * (i * 0.05) + Vector((0, -0.19, 0)))], 0.026, m, root, seg=8, samples=16)
    return root


def pdb():
    P = palette()
    root = empty("pdb", (0, -0.15, 0))
    plate("board", rounded_rect(0, 0, 1.2, 1.2, 0.14), [circle(sx * 0.48, sz * 0.48, 0.055, 14)
          for sx, sz in CORNERS.values()], -0.15, 0.04, P["pcb"], root, uv_scale=0.82)
    for sx, sz in CORNERS.values():
        box("pad", (0.3, 0.025, 0.12), (sx * 0.34, -0.12, sz * 0.4), P["gold"], root, radius=0.01)
        screw("bolt", (sx * 0.48, -0.12, sz * 0.48), root, P["alu"], 0.04)
    for x in (-0.14, 0.14):
        cyl("cap", 0.085, 0.14, (x, -0.06, 0.34), P["navy"], root, seg=20)
        cyl("cap_top", 0.07, 0.012, (x, 0.015, 0.34), P["alu"], root, seg=20)
    box("socket", (0.24, 0.1, 0.18), (-0.5, -0.08, 0), P["yellow"], root, radius=0.02)
    for i in range(4):
        box("reg", (0.13, 0.05, 0.13), (-0.2 + i * 0.15, -0.105, -0.36), P["plastic"], root, radius=0.01)
    return root


def flight_controller():
    P = palette()
    root = empty("flight_controller", (0, 0.02, 0))
    box("base", (0.82, 0.07, 0.82), (0, -0.065, 0), P["alu"], root, radius=0.03)
    box("case", (0.74, 0.19, 0.74), (0, 0.055, 0), P["plastic"], root, radius=0.07)
    box("top_plate", (0.46, 0.015, 0.46), (0, 0.155, 0), P["navy"], root, radius=0.004)
    plate("arrow", [(0, 0.17), (0.11, -0.02), (0.035, -0.02), (0.035, -0.15), (-0.035, -0.15), (-0.035, -0.02),
                    (-0.11, -0.02)], [], 0.17, 0.012, P["orange"], root)
    cyl("led", 0.035, 0.02, (0.24, 0.158, 0.24), P["led"], root, seg=12)
    for i in range(6):
        for x in (-0.385, 0.385):
            box("port", (0.05, 0.08, 0.085), (x, 0.03, -0.26 + i * 0.104), P["white"], root, radius=0.008)
    for i in range(4):
        box("pins", (0.1, 0.09, 0.05), (-0.21 + i * 0.14, 0.03, -0.38), P["gold"], root, radius=0.006)
    for sx, sz in CORNERS.values():
        cyl("damper", 0.065, 0.1, (sx * 0.34, -0.13, sz * 0.34), P["orange"], root, seg=16, bevel=0.03)
    return root


def gps():
    P = palette()
    x, z = -0.86, -0.96
    root = empty("gps", (x, 0.3, z))
    cyl("foot", 0.14, 0.09, (x, 0.3, z), P["gunmetal"], root)
    cyl("mast", 0.04, 1.15, (x, 0.9, z), P["carbon"], root, seg=14, uv_repeat=(1, 1))
    lathe("puck", [(0.001, 0), (0.28, 0.0), (0.36, 0.05), (0.37, 0.11), (0.31, 0.19), (0.18, 0.235), (0.001, 0.245)],
          (x, 1.45, z), P["plastic"], root, seg=40)
    cyl("puck_ring", 0.374, 0.02, (x, 1.53, z), P["blue"], root, seg=40, bevel=0.004)
    plate("arrow", [(x, z + 0.17), (x + 0.09, z + 0.01), (x - 0.09, z + 0.01)], [], 1.697, 0.01, P["orange"], root)
    return root


def rangefinder():
    P = palette()
    root = empty("rangefinder", (0, -0.36, -0.55))
    box("case", (0.52, 0.22, 0.36), (0, -0.36, -0.55), P["plastic"], root, radius=0.06)
    box("face", (0.44, 0.02, 0.28), (0, -0.475, -0.55), P["gunmetal"], root, radius=0.006)
    for x in (-0.11, 0.11):
        cyl("bezel", 0.09, 0.04, (x, -0.49, -0.55), P["blue"], root, seg=24)
        cyl("eye", 0.065, 0.05, (x, -0.497, -0.55), P["glass"], root, seg=24, bevel=0.02)
    return root


def antenna(root, base, tip, material):
    P = palette()
    cyl("sma", 0.055, 0.09, base, P["gold"], root, seg=12)
    mid = tuple((Vector(base) * 0.35 + Vector(tip) * 0.65))
    tube("stalk", [base, mid], 0.022, P["rubber"], root, seg=8, samples=6)
    tube("whip", [mid, tip], 0.045, material, root, seg=12, samples=6)


def telemetry():
    P = palette()
    root = empty("telemetry", (0.88, 0.36, -0.9))
    box("case", (0.5, 0.17, 0.62), (0.88, 0.345, -0.9), P["blue"], root, radius=0.045)
    box("lid", (0.34, 0.015, 0.44), (0.88, 0.437, -0.9), P["navy"], root, radius=0.004)
    for i in range(3):
        cyl("led", 0.022, 0.015, (0.8 + i * 0.08, 0.448, -0.72), P["led"], root, seg=8)
    antenna(root, (0.98, 0.45, -1.14), (1.34, 1.45, -1.34), P["rubber"])
    return root


def receiver():
    P = palette()
    root = empty("receiver", (0.9, 0.33, 0.88))
    box("case", (0.4, 0.13, 0.46), (0.9, 0.325, 0.88), P["plastic"], root, radius=0.04)
    box("tag", (0.24, 0.012, 0.28), (0.9, 0.396, 0.88), P["orange"], root, radius=0.003)
    for dx, dz in ((0.55, 0.12), (0.12, 0.55)):
        tube("wire", [(0.95, 0.36, 1.05), (0.9 + dx * 0.55, 0.46, 0.95 + dz * 0.7),
                      (0.9 + dx, 0.74, 1.0 + dz)], 0.018, P["rubber"], root, seg=8, samples=14)
        cyl("tip", 0.032, 0.16, (0.9 + dx, 0.78, 1.0 + dz), P["white"], root, seg=10)
    return root


def camera():
    P = palette()
    root = empty("camera", (0, -0.5, 1.02))
    box("damper_plate", (0.62, 0.05, 0.5), (0, -0.34, 1.02), P["carbon"], root, radius=0.015)
    for sx, sz in CORNERS.values():
        cyl("ball", 0.05, 0.11, (sx * 0.24, -0.3, 1.02 + sz * 0.18), P["orange"], root, seg=12, bevel=0.04)
    cyl("yaw_motor", 0.17, 0.16, (0, -0.45, 1.02), P["gunmetal"], root)
    box("yoke_top", (0.78, 0.09, 0.16), (0, -0.56, 1.0), P["gunmetal"], root, radius=0.03)
    for x in (-0.36, 0.36):
        box("yoke_arm", (0.08, 0.46, 0.15), (x, -0.78, 1.0), P["gunmetal"], root, radius=0.03)
        cyl("tilt_motor", 0.13, 0.11, (x, -0.95, 1.05), P["gunmetal"], root, axis=(1, 0, 0))
        cyl("tilt_cap", 0.075, 0.125, (x, -0.95, 1.05), P["blue"], root, axis=(1, 0, 0))
    box("body", (0.6, 0.48, 0.5), (0, -0.95, 1.07), P["plastic"], root, radius=0.11)
    cyl("lens_barrel", 0.19, 0.14, (0, -0.95, 1.37), P["gunmetal"], root, axis=(0, 0, 1), seg=40)
    cyl("lens_ring", 0.172, 0.02, (0, -0.95, 1.445), P["blue"], root, axis=(0, 0, 1), seg=40, bevel=0.005)
    lathe("lens", [(0.14, 0.0), (0.12, 0.035), (0.07, 0.06), (0.001, 0.07)], (0, -0.95, 1.44), P["glass"], root,
          axis=(0, 0, 1), seg=40)
    return root


def drone():
    """Every part except the battery, in assembled position."""
    roots = [plate_top(), plate_bottom(), standoffs(), battery_tray(), gear("L"), gear("R")]
    for c in CORNERS:
        roots += [arm(c), motor(c), prop(c), esc(c)]
    roots += [pdb(), flight_controller(), gps(), rangefinder(), telemetry(), receiver(), camera()]
    return roots


# ------------------------------------------------------------------ catalogue-only objects (product renders)
def charger():
    P = palette()
    root = empty("charger")
    box("case", (2.0, 0.72, 1.4), (0, 0, 0), P["gunmetal"], root, radius=0.16)
    box("band", (2.02, 0.12, 1.42), (0, -0.2, 0), P["blue"], root, radius=0.05)
    box("screen_bezel", (0.95, 0.05, 0.72), (-0.35, 0.37, -0.02), P["plastic"], root, radius=0.02)
    box("screen", (0.84, 0.02, 0.6), (-0.35, 0.4, -0.02), P["screen"], root, radius=0.006)
    for i, h in enumerate((0.34, 0.24, 0.42, 0.3)):
        box("bar", (0.1, 0.012, h), (-0.62 + i * 0.18, 0.416, 0.2 - h / 2), P["led"], root, radius=0.002)
    cyl("knob", 0.2, 0.14, (0.56, 0.42, 0.16), P["alu"], root, seg=40, bevel=0.03)
    box("mark", (0.04, 0.02, 0.14), (0.56, 0.49, 0.07), P["orange"], root, radius=0.005)
    for i in range(3):
        cyl("button", 0.08, 0.07, (0.34 + i * 0.23, 0.385, -0.34), P["plastic"], root, seg=20)
    for x, m in ((-0.5, P["red"]), (-0.2, P["plastic"]), (0.45, P["yellow"])):
        cyl("socket", 0.12, 0.09, (x, -0.02, 0.73), m, root, axis=(0, 0, 1), seg=24)
        cyl("hole", 0.055, 0.1, (x, -0.02, 0.735), P["rubber"], root, axis=(0, 0, 1), seg=16)
    for i in range(9):
        box("vent", (0.02, 0.36, 0.07), (1.0, 0.02, -0.45 + i * 0.112), P["rubber"], root, radius=0.004)
    return root
