n=$1 s=$2
ffmpeg -v error -y -ss $s -t 3.6 -threads 2 -i drive/$n.bin -an -vf "setpts=2*PTS,fps=30,scale=1080:1920,format=yuv420p" -c:v libx264 -preset veryfast -crf 15 -g 15 -bf 0 px/s$n.mp4
