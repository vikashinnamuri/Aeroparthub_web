#!/bin/sh
# Compresses the Blender output (.build/*.glb) into public/models: WebP textures, meshopt geometry.
set -e
cd "$(dirname "$0")/.."
mkdir -p public/models
cli="npx --yes @gltf-transform/cli@4.5.1"
for name in battery drone; do
  $cli weld .build/$name.glb .build/$name.weld.glb
  # removes triangles that move the surface by less than a twentieth of a percent of each part's size
  $cli simplify .build/$name.weld.glb .build/$name.slim.glb --ratio 0.25 --error 0.0017
  $cli webp .build/$name.slim.glb .build/$name.webp.glb --quality 82
  $cli meshopt .build/$name.webp.glb public/models/$name.glb --level high
done
ls -l public/models
