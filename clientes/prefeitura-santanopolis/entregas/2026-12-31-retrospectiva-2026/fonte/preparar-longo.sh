n=$1; s=$2; f=drive/$n.bin
r=$(ffprobe -v error -select_streams v:0 -show_entries stream_side_data=rotation -of csv=p=0 $f | tr -d ',\n ')
sz=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 px/$n.mp4 | head -1 | tr "," ":")
ffmpeg -v error -y -threads 2 -ss $s -t 7 -i $f -an -map 0:v:0 -vf "fps=30,scale=$sz:force_original_aspect_ratio=increase:flags=bicubic,crop=$sz,format=yuv420p" -c:v libx264 -preset veryfast -crf 16 -g 15 -bf 0 -map_metadata -1 px2/t$n.mp4 && mv -f px2/t$n.mp4 px2/$n.mp4 || echo FALHA $n
