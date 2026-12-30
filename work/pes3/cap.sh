#!/bin/zsh
# cap.sh <slot|file.p2s> <wait> <name>: boot PES3 from a slot or a state file and capture the window to shots/<name>.png
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
P="$REPO/work/pes3"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
if [[ $1 == *.p2s ]]; then a=(-statefile $1); else a=(-state $1); fi
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch $a -- "$REPO/PES3/(2003-2) Pro Evolution Soccer 3.chd" >/dev/null 2>&1 &
for i in {1..200}; do python3 -I $P/../tools/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.05; done
sleep $2; W=$($P/wid); screencapture -x -o -l$W $P/shots/$3.png
