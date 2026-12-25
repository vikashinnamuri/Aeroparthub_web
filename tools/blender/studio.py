"""Studio lighting and camera for still renders (Cycles, CPU)."""
import math

import bpy
from mathutils import Vector

import kit
import parts


def setup(width, height, samples=48, transparent=True):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.render.resolution_x, scene.render.resolution_y = width, height
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("studio")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = kit.srgb("#b9c2d8")
    bg.inputs["Strength"].default_value = 0.75


def light(at, energy, size, colour="#ffffff", target=(0, 0, 0)):
    data = bpy.data.lights.new("area", "AREA")
    data.energy, data.size = energy, size
    data.color = kit.srgb(colour)[:3]
    o = bpy.data.objects.new("area", data)
    bpy.context.collection.objects.link(o)
    o.location = kit.B(at)
    o.rotation_euler = (kit.B(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def studio_lights(radius):
    k = radius * radius
    light((radius * 1.4, radius * 1.8, radius * 1.6), 55 * k, radius * 1.3)
    light((-radius * 2.0, radius * 0.6, radius * 0.4), 30 * k, radius * 0.6, "#cfe0ff")
    light((radius * 0.3, radius * 1.4, -radius * 1.8), 60 * k, radius * 0.5, "#8fb4ff")


def camera(target, radius, azimuth, elevation, fov=26, fill=0.9):
    data = bpy.data.cameras.new("cam")
    data.angle = math.radians(fov)
    cam = bpy.data.objects.new("cam", data)
    bpy.context.collection.objects.link(cam)
    scene = bpy.context.scene
    aspect = scene.render.resolution_x / scene.render.resolution_y
    half = math.tan(math.radians(fov) / 2)
    if aspect >= 1:          # sensor angle is horizontal, so the short side is vertical
        half /= aspect
    else:
        half *= aspect
    distance = radius / (half * fill)
    az, el = math.radians(azimuth), math.radians(elevation)
    offset = Vector((math.sin(az) * math.cos(el), math.sin(el), math.cos(az) * math.cos(el))) * distance
    cam.location = kit.B(Vector(target) + offset)
    cam.rotation_euler = (kit.B(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.camera = cam
    return cam


def mounted_battery(root):
    """Lays the pack flat in its mount, strap folded and the routed lead showing."""
    root.rotation_euler = (math.radians(-90), 0, 0)     # same turn as the website applies about x
    root.location = kit.B((0, parts.BATTERY_MOUNT_Y, 0))   # slung under the payload rails
    for child in root.children:
        if child.name.startswith("batt_strap"):
            child.scale = (1, 1, 0.16)                   # site y is Blender z
        if child.name.startswith("batt_lead_show"):
            hide(child)


def hide(o):
    o.hide_render = True
    for c in o.children:
        hide(c)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
