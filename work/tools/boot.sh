#!/bin/zsh
# boot.sh <disc> : restart ARMSX2 with a disc (installed pnaches), wait for PINE
T=${0:h}; pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -- "$1" >/dev/null 2>&1 &
for i in {1..60}; do python3 -I $T/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.5; done
