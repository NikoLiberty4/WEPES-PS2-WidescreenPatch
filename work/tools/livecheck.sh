#!/bin/zsh
# livecheck.sh <disc> <slot> <camera.pnach>
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
T="$REPO/work/tools"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state $2 -- "$1" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $T/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done
sleep 3; [ -n "$4" ] && { $T/key.sh cross 1 0.5 >/dev/null 2>&1; sleep 3; }; python3 $T/focalcheck.py "$3"
