#!/bin/zsh
# burst.sh <name> <count>: capture the ARMSX2 window <count> times as fast as possible to shots/<name>_NN.png
W=$(../pes3/wid); for i in $(seq -w 1 $2); do screencapture -x -o -l$W shots/$1_$i.png; done
