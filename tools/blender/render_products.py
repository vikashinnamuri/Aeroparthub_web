"""Product-category renders and the still fallbacks used when real-time 3D is unavailable.

    python tools/blender/render_products.py [name ...]
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector

import hardware
import kit
import parts
import studio

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build/renders")
os.makedirs(OUT, exist_ok=True)


def move(root, dx=0.0, dy=0.0, dz=0.0):
    root.location += kit.B((dx, dy, dz))


def show_lead_only(root, keep="show"):
    drop = "batt_lead_mount" if keep == "show" else "batt_lead_show"
    for c in root.children:
        if c.name.startswith(drop):
            studio.hide(c)


def shot(name, build, target, radius, az=32, el=24, size=(800, 640), samples=32, lights=None, fill=0.92):
    if len(sys.argv) > 1 and name not in sys.argv[1:]:
        return
    kit.reset()
    build()
    studio.setup(*size, samples=samples)
    studio.studio_lights(lights or radius)
    studio.camera(target, radius, az, el, fill=fill)
    studio.render(os.path.join(OUT, f"{name}.png"))


def batteries():
    a = parts.battery()
    show_lead_only(a)
    kit.bpy.context.view_layer.update()
    b = parts.battery()
    show_lead_only(b)
    b.scale = (0.78, 0.78, 0.78)
    move(b, -1.55, -0.2, -0.7)


def corner_xz(c):
    sx, sz = hardware.CORNERS[c]
    return sx * hardware.MOTOR_XZ, sz * hardware.MOTOR_XZ


def motors():
    M = hardware.materials()
    a = hardware.motor("FR", M)
    x, z = corner_xz("FR")
    move(a, -x, -hardware.MOTOR_BASE_Y, -z)


def propellers():
    M = hardware.materials()
    for c, dx, dy, turn in (("FR", -0.35, 0.0, 0.25), ("FL", 0.45, 0.35, -0.55)):
        p = hardware.prop(c, M)
        p.location = kit.B((dx, dy, 0))
        p.rotation_euler = (0, 0, turn)


def escs():
    M = hardware.materials()
    for i, c in enumerate(("FR", "FL")):
        e = hardware.esc(c, M)
        e.location = kit.B((i * 0.25 - 0.1, 0, i * 0.75 - 0.35))
        x, z = corner_xz(c)
        e.rotation_euler = (0, 0, math.atan2(z, x))


def controller():
    M = hardware.materials()
    for f in hardware.frame(M):
        if f.name != "flight_controller":
            studio.hide(f)
        else:
            f.location = kit.B((0, 0, 0))


def sensors():
    M = hardware.materials()
    r = hardware.rangefinder(M)
    r.location = kit.B((0.45, 0.15, 0.35))
    r.rotation_euler = (-1.25, 0, 0)          # turn the two lenses towards the viewer
    g = hardware.gps(M)
    g.location = kit.B((-0.35, -0.9, -0.2))


def avionics():
    M = hardware.materials()
    hardware.pdb(M, kit.palette()["pcb"]).location = kit.B((-0.25, 0, -0.1))
    hardware.receiver(M).location = kit.B((0.75, -0.05, 0.3))


def charger():
    parts.charger()


def cameras():
    hardware.camera(hardware.materials()).location = kit.B((0, 0, 0))


def telemetry():
    M = hardware.materials()
    hardware.telemetry(M).location = kit.B((-0.35, 0, 0))
    hardware.telemetry(M).location = kit.B((0.4, -0.08, 0.55))


def frames():
    for f in hardware.frame(hardware.materials()):
        if f.name == "flight_controller":
            studio.hide(f)


shot("batteries", batteries, (-0.7, 0.15, -0.3), 1.75, az=24, el=10, size=(1200, 860), samples=48)
shot("motors", motors, (0, 0.28, 0), 0.72, el=28)
shot("propellers", propellers, (0.05, 0.2, 0), 2.1, az=8, el=55, lights=2.4)
shot("escs", escs, (0, 0, 0), 0.95, az=35, el=36)
shot("controllers", controller, (0, 0.02, 0), 0.6, el=34)
shot("sensors", sensors, (0, 0.2, 0), 0.95, az=28, el=20)
shot("avionics", avionics, (0.15, 0.12, 0.1), 1.05, az=24, el=40)
shot("chargers", charger, (0, 0, 0), 1.25, az=28, el=34)
shot("cameras", cameras, (0, 0.02, 0.1), 0.72, az=30, el=12)
shot("telemetry", telemetry, (0.1, 0.45, 0), 1.15, az=26, el=22)
shot("frames", frames, (0, 0, 0), 3.6, az=30, el=34, fill=1.0)


def hero_still():
    show_lead_only(parts.battery())


def drone_still():
    parts.drone()
    b = parts.battery()
    studio.mounted_battery(b)


EXPLODE = {"plate_bottom": (0, -0.5, 0), "plate_top": (0, 1.25, 0), "standoffs": (0, 0.45, 0),
           "battery_tray": (0, 1.9, 0), "gear_L": (-1.0, -1.5, 0), "gear_R": (1.0, -1.5, 0), "pdb": (0, -1.35, 0),
           "flight_controller": (0, 2.65, 0), "gps": (-0.7, 1.3, -0.7), "rangefinder": (0, -1.6, -1.2),
           "telemetry": (1.5, 1.3, -0.8), "receiver": (1.5, 1.0, 1.0), "camera": (0, -1.7, 1.6)}
PER_CORNER = {"arm": (1.1, 0.0), "motor": (1.25, 1.15), "prop": (1.25, 2.5), "esc": (0.55, -1.25)}


def exploded_still():
    roots = parts.drone()
    for r in roots:
        kind, _, corner = r.name.rpartition("_")
        if kind in PER_CORNER and corner[:2] in parts.CORNERS:
            out, up = PER_CORNER[kind]
            sx, sz = parts.CORNERS[corner[:2]]
            move(r, sx * out, up, sz * out)
        else:
            move(r, *EXPLODE.get(r.name.split(".")[0], (0, 0, 0)))
    b = parts.battery()
    show_lead_only(b)
    move(b, 0, 4.2, 0)


shot("still-battery", hero_still, (-0.14, 0.27, 0), 1.45, az=27, el=6, size=(900, 1100), samples=64, lights=2,
     fill=1.0)
shot("still-exploded", exploded_still, (0, 0.1, 0), 7.0, az=36, el=20, size=(1400, 1200), samples=40, fill=1.0)
shot("still-drone", drone_still, (0, -1.35, 0), 3.9, az=34, el=20, size=(1600, 1000), samples=48, lights=5, fill=1.0)
