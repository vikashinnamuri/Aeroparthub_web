"""Bakes the finished aircraft's ground contact shadow (seen from above) for the website's ground plane.

    python tools/blender/bake_shadow.py      # writes .build/renders/ground-shadow.png
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import bpy

import hardware
import kit
import parts
import studio

SIZE = 11.0          # must match the plane in components/scene/Effects.tsx
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build/renders")
os.makedirs(OUT, exist_ok=True)

kit.reset()
roots = parts.drone()
battery = parts.battery()
studio.mounted_battery(battery)
studio.setup(512, 512, samples=256)
scene = bpy.context.scene


def invisible(o):
    o.visible_camera = False
    for c in o.children:
        invisible(c)


for r in roots + [battery]:
    invisible(r)

bpy.ops.mesh.primitive_plane_add(size=SIZE, location=kit.B((0, hardware.GROUND_Y - 0.01, 0)))
floor = bpy.context.object
floor.is_shadow_catcher = True
world = scene.world.node_tree.nodes["Background"]
world.inputs["Color"].default_value = (1, 1, 1, 1)
world.inputs["Strength"].default_value = 1.0

cam = bpy.data.objects.new("top", bpy.data.cameras.new("top"))
scene.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = SIZE
cam.location = kit.B((0, 6, 0))
cam.rotation_euler = (0, 0, 0)          # straight down, site -z at the top of the image
scene.camera = cam
raw = os.path.join(OUT, "ground-shadow-raw.png")
studio.render(raw)

# keep the alpha only, lift the faint ambient shadow and tint it brand navy
img = bpy.data.images.load(raw)
px = np.array(img.pixels[:], np.float32).reshape(512, 512, 4)
alpha = np.clip(px[:, :, 3] * 1.55, 0, 0.82)
gx, gy = np.meshgrid(*[(np.arange(512) - 255.5) / 256] * 2)
edge = np.clip((0.98 - np.hypot(gx, gy)) / 0.38, 0, 1)          # round fade, so the plane's square never shows
edge = edge * edge * (3 - 2 * edge)
px[:, :, 0], px[:, :, 1], px[:, :, 2] = 14 / 255, 30 / 255, 74 / 255
px[:, :, 3] = alpha * edge
out = bpy.data.images.new("shadow", 512, 512, alpha=True)
out.pixels.foreach_set(px.ravel())
out.filepath_raw = os.path.join(OUT, "ground-shadow.png")
out.file_format = "PNG"
out.save()
