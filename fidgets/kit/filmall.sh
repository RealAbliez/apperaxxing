#!/bin/bash
# filmall.sh IDS...  full-rate films, print files and gates, one toy at a time and at low priority, skipping those already done from the same source
for i in "$@"; do nice -n 19 $(dirname $0)/try.sh -f $i; done
