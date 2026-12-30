#!/bin/zsh
# shot3.sh <slot> <name> [wait]: boot PES3 state <slot>, capture window
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state $1 -- "$REPO/PES3/(2003-2) Pro Evolution Soccer 3.chd" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $REPO/work/tools/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done
sleep ${3:-1.5}; W=$($REPO/work/pes3/wid); screencapture -x -o -l$W $REPO/work/pes3/shots/$2.png; sips -Z 1200 $REPO/work/pes3/shots/$2.png --out $REPO/work/pes3/shots/$2.png >/dev/null
