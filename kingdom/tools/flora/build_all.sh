#!/bin/bash
# Everything green again, from the newest raw models (about a minute). Leave out the atlas unless atlas.py changed.
set -e; cd "$(dirname "$0")/../.."; PY=/opt/kingdom/venv/bin/python
[ "$1" = atlas ] && $PY tools/flora/atlas.py --jobs 2 --encode
[ "$1" = quick ] || $PY blender/flora/gate_tree.py gate; $PY tools/flora/trees.py; $PY blender/flora/small_trees.py
$PY tools/flora/grow_ivy.py; $PY blender/flora/ivy_stems.py; $PY tools/flora/scatter.py all; $PY blender/flora/fungus.py
