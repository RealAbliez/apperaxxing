#!/usr/bin/env bash
# Freeze the project for judged renders, so half-finished edits of a folder never reach a picture.
# tools/snapshot.sh DEST [folder=commit ...]   e.g. tools/snapshot.sh /tmp/snap arch-low=HEAD   takes src/arch-low from the last commit, all else from the working tree
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"; dest="$1"; shift
mkdir -p "$dest"; rm -rf "$dest/src" "$dest/tools" "$dest/node_modules"
cp -r "$root/src" "$root/tools" "$dest/"; cp "$root"/{index.html,lab.html,vite.config.ts,tsconfig.json,package.json} "$dest/"; [ -d "$root/public" ] && cp -r "$root/public" "$dest/" || true
cp -al "$root/node_modules" "$dest/node_modules" 2>/dev/null || cp -r "$root/node_modules" "$dest/node_modules"; rm -rf "$dest/node_modules/.vite"
[ -e "$dest/out" ] || ln -s "$root/out" "$dest/out"
for p in "$@"; do f="${p%%=*}"; c="${p#*=}"; rm -rf "$dest/src/$f"; (cd "$root" && git archive "$c" "src/$f") | tar -x -C "$dest"; echo "src/$f from $c"; done
(cd "$dest" && node_modules/.bin/tsc --noEmit) && echo "snapshot ok: $dest"
