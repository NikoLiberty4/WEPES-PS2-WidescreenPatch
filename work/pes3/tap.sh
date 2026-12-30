#!/bin/zsh
# tap.sh <name> [count]: short press of a pad button (no auto-repeat)
typeset -A codes=(start 36 cross 40 circle 37 tri 34 square 38 up 126 down 125 left 123 right 124 r1 14 l1 12 select 51)
osascript -e 'tell application "ARMSX2" to activate' >/dev/null 2>&1; sleep 0.3
for i in $(seq ${2:-1}); do
osascript -e "tell application \"System Events\" to key down (key code ${codes[$1]})" -e 'delay 0.25' -e "tell application \"System Events\" to key up (key code ${codes[$1]})"; sleep 0.5
done
