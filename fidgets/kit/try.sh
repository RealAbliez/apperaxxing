#!/bin/bash
# try.sh IDS...  builds, films (draft), shoots and gates the given toys side by side; try.sh -f IDS does the full film and print files
D=/home/user/apperaxxing/fidgets/toys; draft=--draft; [ "$1" = -f ] && { draft=; shift; }
for i in "$@"; do ( d=$(ls -d $D/$(printf %02d $((10#$i)))_*); o=$(fk anim $d $draft 2>&1 | grep -vE "^\S+ +step|^WARN" | tail -4; fk shot $d 2>&1 | grep -v ^Sheet; [ -z "$draft" ] && { fk print $d >/dev/null 2>&1; node $(dirname $0)/film.cjs $d; }; fk check $d 2>&1 | grep -E "^FAIL|^ALL|Error|^  \"(ERROR|WARN)|NOTE.*(fail|left)" | cut -c1-330); echo "== $d
$o" ) & done; wait
