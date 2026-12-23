#!/bin/bash
# filmall.sh IDS...  full-rate films, print files and gates, two toys at a time and at low priority
cd "$(dirname "$0")"; printf '%s\n' "$@" | nice -n 19 xargs -P2 -I{} ./try.sh -f {}
