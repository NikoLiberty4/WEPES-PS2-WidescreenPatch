#!/bin/zsh
# rec.sh <out.mp4> <secs>: record the screen at 60 fps (scaled to 960 wide)
ffmpeg -loglevel quiet -y -f avfoundation -framerate 60 -capture_cursor 0 -i "1:none" -t $2 -vf "scale=960:-1" -c:v libx264 -preset ultrafast -crf 18 $1
