#!/bin/sh
# Compresses the Blender output (.build/*.glb) into public/models: WebP textures, meshopt geometry.
set -e
cd "$(dirname "$0")/.."
mkdir -p public/models
cli="npx --yes @gltf-transform/cli@4.5.1"
for name in battery drone; do
  $cli webp .build/$name.glb .build/$name.webp.glb --quality 90
  $cli meshopt .build/$name.webp.glb public/models/$name.glb --level medium
done
ls -l public/models
