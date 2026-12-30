#!/bin/zsh
# skey.sh <keycode> [hold_ms]: one press posted only to the ARMSX2 process (activated first)
P=$(pgrep -x ARMSX2) || { echo "no ARMSX2"; exit 1; }
osascript -e 'tell application "ARMSX2" to activate' >/dev/null; sleep 0.4
${0:h}/pk $P $1 ${2:-200} && echo pressed
