#!/bin/zsh
# FIXT=1 run2.sh ... restores the original 2D view template (states saved with the old VU-squeeze patch keep its layout)
# run2.sh <slot> <pnach> <wait> <name>: install <pnach> as the PES2 patch, boot PES2 state <slot>, capture the window to shots/<name>.png
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
P="$REPO/work"
cp "$2" "$HOME/Library/Application Support/ARMSX2/patches/SLES-51114_768D7B3C_widescreen.pnach"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state $1 -- "$REPO/PES2/(2002-2) Pro Evolution Soccer 2.chd" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $P/tools/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done
T=$P/tools/pine.py; [ -n "$FIXT" ] && { sleep 1.5; python3 -I $T w 0179C670 44D80000; python3 -I $T w 0179C674 44E00000; python3 -I $T w 0179C678 0; python3 -I $T w 0179C67C 0; python3 -I $T w 018B1F84 0; }
sleep $3; W=$($P/pes3/wid); screencapture -x -o -l$W $P/pes2/shots/$4.png; sips -Z 1000 $P/pes2/shots/$4.png --out $P/pes2/shots/$4.png >/dev/null
