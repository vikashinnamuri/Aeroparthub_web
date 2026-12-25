#!/bin/sh
# Downloads the licensed third-party meshes the models are built from, at a pinned commit (BSD-3-Clause).
set -e
cd "$(dirname "$0")/.."
dest=.build/sources/px4-gazebo-models
commit=e5997f455e33ec071c7c677fc59a65781de496a4
[ -d "$dest/.git" ] || git clone -q https://github.com/PX4/px4-gazebo-models "$dest"
git -C "$dest" checkout -q "$commit"
echo "sources ready in $dest"
