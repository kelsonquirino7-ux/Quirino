n=$1 s=$2 x=$3
ffmpeg -v error -y -ss $s -t 3.2 -threads 2 -i drive/$n.bin -an -vf "fps=30,crop=ih*9/16:ih:(iw-ow)*$x:0,scale=1080:1920:flags=bicubic,format=yuv420p" -c:v libx264 -preset veryfast -crf 15 -g 15 -bf 0 px/v$n.mp4
