# usage: enc.sh out crf preset [vf]
cd /tmp/claude-0/s/180718969245/scratchpad/film2; ffmpeg -v error -y -framerate 30 -i frames/%05d.jpg -i music.mp3 -t 125.6 -vf "${4:-null},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset $3 -crf $2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart "$1"
