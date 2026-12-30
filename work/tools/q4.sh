#!/bin/zsh
# q4.sh <state.p2s> <test.pnach> <out.png> [delay]: install test pnach, boot PES4 from state, resave, extract screenshot
T=${0:h}; A="$HOME/Library/Application Support/ARMSX2"
F="$A/sstates/SLES-52760 (2E68B673).00.p2s"
cp "$2" "$A/patches/SLES-52760_2E68B673.pnach"; cp "$1" "$F"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state 0 -- "$REPO/PES4/(2004-2) Pro Evolution Soccer 4.chd" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $T/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done
sleep ${4:-2}
rm -f "$F"; python3 -I $T/pine.py save 0
for i in {1..50}; do [ -s "$F" ] && break; sleep 0.2; done
sleep 1; D=$(mktemp -d); python3 -I $T/p2sx.py "$F" $D Screenshot.png; mv $D/Screenshot.png "$3"; rm -rf $D
