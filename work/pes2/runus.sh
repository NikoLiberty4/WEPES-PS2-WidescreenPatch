#!/bin/zsh

# run2.sh <slot> <pnach> <wait> <name>: install <pnach> as the PES2 patch, boot PES2 state <slot>, capture the window to shots/<name>.png
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
P="$REPO/work"
cp "$2" "$HOME/Library/Application Support/ARMSX2/patches/SLUS-20623_59D4DF34_widescreen.pnach"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state $1 -- "$REPO/PES2/WE6US_iso/World Soccer Winning Eleven 6 - International (USA).iso" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $P/tools/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done

sleep $3; W=$($P/pes3/wid); screencapture -x -o -l$W $P/pes2/shots/$4.png; sips -Z 1000 $P/pes2/shots/$4.png --out $P/pes2/shots/$4.png >/dev/null
