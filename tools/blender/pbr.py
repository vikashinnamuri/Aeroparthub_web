"""Tileable PBR materials: colour, roughness and normal maps computed from surface height fields."""
import numpy as np

import bpy

from kit import _materials, image_from_array, srgb

N = 256


def _noise(cells_u, cells_v=None, seed=0):
    """Smooth, tileable value noise in 0..1."""
    cells_v = cells_v or cells_u
    g = np.random.default_rng(seed).random((cells_v, cells_u))
    y, x = np.mgrid[0:N, 0:N].astype(np.float64)
    fx, fy = x * cells_u / N, y * cells_v / N
    ix, iy = fx.astype(int), fy.astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    a = g[iy % cells_v, ix % cells_u]
    b = g[iy % cells_v, (ix + 1) % cells_u]
    c = g[(iy + 1) % cells_v, ix % cells_u]
    d = g[(iy + 1) % cells_v, (ix + 1) % cells_u]
    return (a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty


def _normal(height, strength):
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * strength
    dy = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(height)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


def _grey(a):
    return np.dstack([a, a, a]).astype(np.float32)


def _image(name, array, data=False):
    if name in bpy.data.images:          # materials with the same surface share one map
        return bpy.data.images[name]
    img = image_from_array(name, np.clip(array, 0, 1).astype(np.float32))
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def material(name, colour="#ffffff", base=None, rough=0.5, metal=0.0, roughness=None, height=None, strength=1.0,
             coat=0.0, coat_rough=0.08, surface=None):
    """A Principled material with optional maps. `base` and `roughness` are arrays; `height` becomes a normal map."""
    if name in _materials:
        return _materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tree = m.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = srgb(colour)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = coat_rough

    def tex(image):
        node = tree.nodes.new("ShaderNodeTexImage")
        node.image = image
        return node.outputs["Color"]

    if base is not None:
        tree.links.new(tex(_image(f"{name}_col", base)), bsdf.inputs["Base Color"])
    if roughness is not None:
        split = tree.nodes.new("ShaderNodeSeparateColor")
        tree.links.new(tex(_image(f"{name}_rgh", _grey(roughness), True)), split.inputs[0])
        tree.links.new(split.outputs["Green"], bsdf.inputs["Roughness"])
    if height is not None:
        normal = tree.nodes.new("ShaderNodeNormalMap")
        tree.links.new(tex(_image(f"{surface or name}_nrm", _normal(height, strength), True)), normal.inputs["Color"])
        tree.links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    _materials[name] = m
    return m


def carbon_twill(name="carbon_twill", relief=1.1, depth=1.0):
    """2x2 twill: 16 tows per tile, each a rounded bundle of fibres lying under a gloss resin coat."""
    cell = N // 16
    y, x = np.mgrid[0:N, 0:N]
    cx, cy = x // cell, y // cell
    warp = ((cx + cy) % 4) < 2
    across = np.where(warp, (x % cell) / cell, (y % cell) / cell)
    bulge = np.sin(np.pi * across) ** 0.6
    fibres = np.where(warp, _noise(128, 4, 1), _noise(4, 128, 2))
    height = bulge + fibres * 0.16
    shade = np.where(warp, 0.165, 0.085) * (0.7 + 0.3 * bulge) + (fibres - 0.5) * 0.05
    shade = 0.11 + (shade - 0.11) * depth
    return material(name, base=np.dstack([shade, shade * 1.02, shade * 1.07]), rough=0.34, metal=0.35,
                    roughness=np.where(warp, 0.28, 0.44) + (fibres - 0.5) * 0.12, height=height, strength=relief,
                    coat=0.6, coat_rough=0.06)


def anodised(name, colour, rough=0.34):
    streaks = _noise(6, 128, 3) * 0.6 + _noise(48, seed=4) * 0.4
    return material(name, colour, rough=rough, metal=1.0, height=streaks, strength=0.35, surface="brushed")


def moulded(name, colour, rough=0.52, grain=0.5):
    """Injection-moulded plastic: fine grain."""
    g = _noise(85, seed=5) * 0.6 + _noise(32, seed=6) * 0.4
    return material(name, colour, rough=rough, height=g, strength=grain, surface="grain")


def rubber(name="rubber_pbr", colour="#111216"):
    g = _noise(64, seed=7)
    return material(name, colour, rough=0.74, height=g, strength=0.8, surface="grain_rubber")


def foam():
    g = _noise(64, seed=8) * 0.6 + _noise(160, seed=9) * 0.4
    return material("foam", "#18191d", rough=0.95, height=g, strength=2.4)


def webbing(name, colour):
    """Flat-woven strap fabric."""
    cell = N // 32
    y, x = np.mgrid[0:N, 0:N]
    over = ((x // cell + y // cell) % 2) == 0
    height = np.where(over, np.sin(np.pi * (x % cell) / cell), np.sin(np.pi * (y % cell) / cell)) + _noise(256, seed=10) * 0.4
    r, g, b, _ = srgb(colour)
    def enc(v):
        return 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    shade = 0.8 + 0.25 * np.clip(height, 0, 1)
    base = np.dstack([shade * enc(r), shade * enc(g), shade * enc(b)])
    return material(name, base=base, rough=0.86, height=height, strength=1.8)


def heat_shrink():
    g = _noise(10, 90, 11) * 0.7 + _noise(200, seed=12) * 0.3
    return material("heat_shrink", "#15171c", rough=0.46, height=g, strength=0.9)
