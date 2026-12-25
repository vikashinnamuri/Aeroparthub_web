"""The AeroPartHub battery and charger. The aircraft itself is built from real meshes in hardware.py.

Units are roughly decimetres. The battery's proportions come from the one supplied picture: it stays a prototype
until the client provides photographs and dimensions.
"""
import math

from mathutils import Vector

import hardware
import pbr
from kit import TEX, box, cyl, empty, lathe, mat, mesh, os, palette, screw, tube, bpy
from hardware import BATTERY_MOUNT_Y, CORNERS, MOTOR_BASE_Y, PROP_Y

# Battery body, from the proportions in the reference picture.
BW, BH, BD = 1.24, 1.86, 0.74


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
    shell = pbr.moulded("battery_shell", "#15171d", 0.4, 0.45)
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
    label = mat("battery_label", rough=0.36, image=label_img, coat=0.6)
    mesh("label", verts, [list(range(len(verts)))], label, body, uvs, flat=True)

    # hook-and-loop pad the strap comes out of
    box("pad", (0.68, 0.13, 0.42), (0, BH / 2 + 0.035, 0), pbr.webbing("velcro", "#101116"), body, radius=0.05)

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
    webbing = pbr.webbing("strap_webbing", "#0a55e0")
    stitch = pbr.webbing("strap_stitch", "#2a74f5")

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
        # fabric UVs: along the run of the strap, and across its width
        uvs, run = [], 0.0
        for i, p in enumerate(path):
            run += (p - path[i - 1]).length if i else 0.0
            for k in range(4):
                uvs.append((run / 0.3, (verts[i * 4 + k][2] - z0) / 0.3 + (verts[i * 4 + k][1] - p.y) / 0.3))
        mesh(name, verts, faces, material, strap, uvs, sharp=50)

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

    # lead as routed when mounted: the pack lies under the rails, port uppermost, feeding the power board
    mount = empty("batt_lead_mount", parent=root)
    route = [(x - 0.12, 0.55, 0), (x - 0.32, 0.66, 0.15), (x - 0.25, 0.68, 0.65), (x + 0.2, 0.62, 1.08)]
    leads(mount, route)
    lathe("mount_plug", [(0.001, 0), (0.1, 0), (0.1, 0.18), (0.001, 0.18)], route[-1], P["yellow"], mount,
          axis=(0.55, -0.05, 0.8), seg=24)
    return root


def drone():
    """Every part except the battery, in assembled position (see hardware.py)."""
    return hardware.drone(palette()["pcb"])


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
