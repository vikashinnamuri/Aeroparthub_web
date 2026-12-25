"""Loads COLLADA meshes (which Blender 5 no longer imports) as one object per source material."""
import collada
import numpy as np

import bpy


def load(path, name):
    """Returns [(object, material_name, colour)] in the file's own metres, z-up, with its UVs."""
    dae = collada.Collada(path, ignore=[collada.common.DaeUnsupportedError, collada.common.DaeBrokenRefError])
    scale = dae.assetInfo.unitmeter or 1.0
    groups = {}
    for bound in dae.scene.objects("geometry"):
        for prim in bound.primitives():
            tris = prim.triangleset() if hasattr(prim, "triangleset") else prim
            if getattr(tris, "vertex_index", None) is None or len(tris.vertex_index) == 0 or np.asarray(tris.vertex_index).shape[1] != 3:
                continue
            material = tris.material
            effect = getattr(material, "effect", None)
            colour = getattr(effect, "diffuse", None)
            colour = tuple(colour[:3]) if isinstance(colour, (tuple, list, np.ndarray)) else None
            key = getattr(material, "name", None) or bound.original.name or name
            g = groups.setdefault(key, {"v": [], "f": [], "uv": [], "n": 0, "colour": colour})
            verts = np.asarray(tris.vertex) * scale
            g["v"].append(verts)
            g["f"].append(np.asarray(tris.vertex_index) + g["n"])
            g["n"] += len(verts)
            if tris.texcoordset and len(tris.texcoordset):
                g["uv"].append(np.asarray(tris.texcoordset[0])[np.asarray(tris.texcoord_indexset[0])][..., :2])
            else:
                g["uv"].append(np.zeros((len(tris.vertex_index), 3, 2)))
    out = []
    for key, g in groups.items():
        me = bpy.data.meshes.new(f"{name}_{key}")
        faces = np.concatenate(g["f"])
        me.from_pydata(np.concatenate(g["v"]).tolist(), [], faces.tolist())
        layer = me.uv_layers.new()
        uv = np.concatenate(g["uv"]).reshape(-1, 2)
        if len(me.loops) == len(uv):
            layer.data.foreach_set("uv", uv.astype(np.float32).ravel())
        me.validate()
        obj = bpy.data.objects.new(me.name, me)
        bpy.context.collection.objects.link(obj)
        out.append((obj, key, g["colour"]))
    return out
