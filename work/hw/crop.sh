#!/bin/zsh
# crop.sh name : full-screen capture, crop the ARMSX2 game picture (window minus toolbar/status bar)
REPO=$(cd "$(dirname "$0")/../.." && pwd)  # the project folder
S=${SHOTS:-/tmp}; B="$REPO/work/hw"
read x y w h <<< "$($B/wb)"
screencapture -x $S/_f.png; python3 -c "
from PIL import Image; im=Image.open('$S/_f.png'); k=im.size[0]/1512
im.crop((int($x*k),int(($y+90)*k),int(($x+$w)*k),int(($y+$h-24)*k))).save('$S/$1.png')"; rm $S/_f.png
