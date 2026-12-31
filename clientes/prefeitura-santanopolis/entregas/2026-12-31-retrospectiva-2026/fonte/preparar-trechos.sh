n=$1; s=$2; f=drive/$n.bin
r=$(ffprobe -v error -select_streams v:0 -show_entries stream_side_data=rotation -of csv=p=0 $f | tr -d ',\n ')
if [ -n "$r" ]; then sz=1080:1920; else sz=1920:1080; fi
pre=""; [ $n = 34 ] && pre="zscale=t=linear:npl=203:p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
ffmpeg -v error -y -threads 2 -ss $s -t 5.2 -i $f -an -map 0:v:0 -vf "fps=30,scale=$sz:force_original_aspect_ratio=increase:flags=bicubic,crop=$sz,${pre}format=yuv420p" -c:v libx264 -preset veryfast -crf 15 -g 15 -bf 0 -threads 2 -map_metadata -1 px/t$n.mp4 2>log/$n && mv px/t$n.mp4 px/$n.mp4 || echo FAIL $n
