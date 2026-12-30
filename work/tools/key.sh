#!/bin/zsh
# key.sh <name> [count] [delay]: press a pad button in ARMSX2 (keyboard bindings)
typeset -A codes=(start 36 cross 40 circle 37 tri 34 square 38 up 126 down 125 left 123 right 124 r1 14 l1 12 select 51)
n=${2:-1}; d=${3:-0.5}
osascript -e 'tell application "ARMSX2" to activate' >/dev/null 2>&1; sleep 0.4
osascript -e "tell application \"System Events\" to key code 105" ; sleep 0.3
for i in $(seq $n); do
osascript -e "tell application \"System Events\" to key down (key code ${codes[$1]})" -e 'delay 0.6' -e "tell application \"System Events\" to key up (key code ${codes[$1]})"
sleep $d
done
