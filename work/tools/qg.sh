#!/bin/zsh
# qg.sh <serial (crc)> <pnach basename> <chd> <state.p2s> <test.pnach> <out.png> [delay]: install a test pnach, boot from state (slot 0), resave, extract screenshot
T=${0:h}; A="$HOME/Library/Application Support/ARMSX2"
F="$A/sstates/$1.00.p2s"
cp "$5" "$A/patches/$2"; cp "$4" "$F"
pkill -x ARMSX2; for i in {1..30}; do pgrep -x ARMSX2 >/dev/null || break; sleep 0.3; done
nohup /Applications/ARMSX2.app/Contents/MacOS/ARMSX2 -batch -state 0 -- "$3" >/dev/null 2>&1 &
for i in {1..100}; do python3 -I $T/pine.py r 100000 1 >/dev/null 2>&1 && break; sleep 0.1; done
sleep ${7:-2}
rm -f "$F"; python3 -I $T/pine.py save 0
for i in {1..50}; do [ -s "$F" ] && break; sleep 0.2; done
sleep 1; D=$(mktemp -d); python3 -I $T/p2sx.py "$F" $D Screenshot.png; mv $D/Screenshot.png "$6"; rm -rf $D; rm -f "$F"
