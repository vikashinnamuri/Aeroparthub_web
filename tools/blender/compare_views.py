"""Renders the aircraft from angles that match real photographs, for docs/COMPARISON.md.

    python tools/blender/compare_views.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hardware
import kit
import parts
import studio

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build/compare")
os.makedirs(OUT, exist_ok=True)


def shot(name, build, target, radius, az, el, size, lights, fill=1.0):
    kit.reset()
    build()
    studio.setup(*size, samples=64, transparent=False)
    kit.bpy.context.scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = kit.srgb("#eef0f4")
    studio.studio_lights(lights)
    studio.camera(target, radius, az, el, fill=fill)
    studio.render(os.path.join(OUT, f"{name}.png"))


def aircraft():
    parts.drone()
    studio.mounted_battery(parts.battery())


def motor():
    hardware.motor("FR", hardware.materials())


shot("front", aircraft, (0, -1.35, 0), 4.3, 2, 12, (1000, 800), 5)
shot("three-quarter", aircraft, (0, -1.35, 0), 4.2, 34, 18, (1000, 800), 5)
x = hardware.MOTOR_XZ
shot("motor", motor, (x, hardware.MOTOR_BASE_Y + 0.3, x), 0.75, 30, 25, (1000, 800), 1)
