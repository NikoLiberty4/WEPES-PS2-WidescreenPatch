#!/bin/zsh
# press.sh <keycode> [hold]: one attended pad press in ARMSX2 (brings it to the front in the same script and aborts if it
# isn't; a dummy key 105 first, as ARMSX2 drops the first key event after focusing)
osascript -e 'tell application "System Events"' -e 'tell process "ARMSX2" to set frontmost to true' -e 'delay 0.4' \
 -e 'set fp to name of first application process whose frontmost is true' \
 -e 'if fp is not "ARMSX2" then return "notfront " & fp' \
 -e 'key code 105' -e 'delay 0.3' \
 -e "key down (key code $1)" -e "delay ${2:-0.6}" -e "key up (key code $1)" -e 'end tell' -e 'return "ok"'
