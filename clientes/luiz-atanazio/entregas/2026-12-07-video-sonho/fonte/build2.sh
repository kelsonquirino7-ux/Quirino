#!/bin/bash
# uso: build2.sh nome arquivo inicio dur_fonte tipo a b
cd /tmp/claude-0/s/562358174659/scratchpad/edit; D=../drive; G=$(cat grade/filtro.txt)
n=$1 f=$2 s=$3 d=$4 t=$5 a=$6 b=$7
MI="setpts=PTS/0.7,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
ffmpeg -nostdin -v error -y -ss $s -t $d -i $D/$f -an -vf "vidstabdetect=shakiness=5:result=v2/$n.trf" -f null -
if [ $t = d ]; then
 VF="vidstabtransform=input=v2/$n.trf:smoothing=30:zoom=4,fps=30,crop=608:1080:'(($a+($b-$a)*t/$d)*1920-304)':0,$MI,scale=1080:1920:flags=lanczos,$G"
else
 VF="vidstabtransform=input=v2/$n.trf:smoothing=30:zoom=4,fps=30,scale=1080:1920:flags=lanczos,$MI,scale=1188:2112:flags=lanczos,crop=1080:1920:54:'96+86*($a+($b-$a)*t/($d/0.7)-0.5)*2',$G"
fi
ffmpeg -nostdin -v error -y -ss $s -t $d -i $D/$f -an -vf "$VF" -c:v libx264 -crf 15 -pix_fmt yuv420p v2/$n.mp4 && echo "ok $n"
