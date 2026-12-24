"""Builds public/models/{battery,drone}.glb (uncompressed; tools/optimize-models.sh compresses them).

    python tools/blender/build_assets.py        # needs the `bpy` package (Blender as a module)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import parts

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.build")
os.makedirs(OUT, exist_ok=True)


def triangles(roots):
    total = 0

    def walk(o):
        nonlocal total
        if o.type == "MESH":
            total += sum(len(p.vertices) - 2 for p in o.data.polygons)
        for c in o.children:
            walk(c)

    for r in roots:
        walk(r)
    return total


stats = {}
for name, build in (("battery", lambda: [parts.battery()]), ("drone", parts.drone)):
    kit.reset()
    roots = build()
    kit.bpy.context.view_layer.update()
    for r in roots:
        kit.merge_by_material(r)
    stats[name] = {"triangles": triangles(roots), "nodes": [r.name for r in roots]}
    kit.bake_and_export(os.path.join(OUT, f"{name}.glb"), roots)

print("STATS", json.dumps(stats))
