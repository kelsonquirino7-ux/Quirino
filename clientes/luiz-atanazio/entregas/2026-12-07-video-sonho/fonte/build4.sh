#!/bin/bash
cd /tmp/claude-0/s/562358174659/scratchpad/edit; D=../drive; G=$(cat grade/filtro.txt)
n=$1 f=$2 s=$3 d=$4 t=$5 cx=$6
if [ $t = d ]; then
 x=$(python3 -c "print(int($cx*1920-304))")
 VF="setpts=N/30/TB,crop=608:1080:$x:0,scale=1080:1920:flags=lanczos,$G"
 ffmpeg -nostdin -v error -y -ss $s -i $D/$f -an -vf "$VF" -r 30 -frames:v $(python3 -c "print(round($d*30))") -c:v libx264 -crf 15 -pix_fmt yuv420p v3/$n.mp4
else
 ffmpeg -nostdin -v error -y -ss $s -t $d -i $D/$f -an -vf "scale=1080:1920,format=yuv420p,vidstabdetect=shakiness=6:accuracy=15:result=v3/$n.trf" -f null -
 VF="scale=1080:1920,format=yuv420p,vidstabtransform=input=v3/$n.trf:smoothing=45:zoom=6:optzoom=0:interpol=bicubic,setpts=N/30/TB,$G"
 ffmpeg -nostdin -v error -y -ss $s -t $d -i $D/$f -an -vf "$VF" -r 30 -c:v libx264 -crf 15 -pix_fmt yuv420p v3/$n.mp4
fi
echo "ok $n $(ffprobe -v error -show_entries format=duration -of csv=p=0 v3/$n.mp4)"
