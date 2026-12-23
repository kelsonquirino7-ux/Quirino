#!/usr/bin/env bash
# Monta o Reels: bash montar.sh <pasta com IMG_2176.mov, IMG_2177.mov e IMG_2178.mp4 (nome pode ter prefixo)> <pasta temporária> <saida.mp4>
set -euo pipefail
U=$1; S=$2; O=$3; A="$(cd "$(dirname "$0")" && pwd)"; VIN="$A/../../../modelos/vinheta-9x16.png"
mkdir -p "$S/q"   # apague q/ se mudar o lettering
a=$(ls "$U"/*2176.mov); b=$(ls "$U"/*2177.mov); c=$(ls "$U"/*2178.mp4)
# rosto do personagem principal no IMG_2177 (x,y em px do 4K ao longo do tempo)
FX="if(lt(t,1.25),2000+(-58.0)*(t-1.0)/0.25,if(lt(t,1.5),1942+(-86.0)*(t-1.25)/0.25,if(lt(t,1.75),1856+(-80.0)*(t-1.5)/0.25,if(lt(t,2),1776+(-57.0)*(t-1.75)/0.25,if(lt(t,2.25),1719+(-42.0)*(t-2)/0.25,if(lt(t,2.5),1677+(-19.0)*(t-2.25)/0.25,if(lt(t,2.75),1658+(11.0)*(t-2.5)/0.25,if(lt(t,3),1669+(36.0)*(t-2.75)/0.25,if(lt(t,3.25),1705+(52.0)*(t-3)/0.25,if(lt(t,3.5),1757+(61.0)*(t-3.25)/0.25,if(lt(t,3.75),1818+(65.0)*(t-3.5)/0.25,if(lt(t,4.0),1883+(63.0)*(t-3.75)/0.25,if(lt(t,4.3),1946+(54.0)*(t-4.0)/0.30,2000)))))))))))))"
FY="if(lt(t,1.25),1640+(6.2)*(t-1.0)/0.25,if(lt(t,1.5),1646+(7.5)*(t-1.25)/0.25,if(lt(t,1.75),1654+(5.0)*(t-1.5)/0.25,if(lt(t,2),1659+(-2.5)*(t-1.75)/0.25,if(lt(t,2.25),1656+(-5.0)*(t-2)/0.25,if(lt(t,2.5),1651+(-7.5)*(t-2.25)/0.25,if(lt(t,2.75),1644+(-19.5)*(t-2.5)/0.25,if(lt(t,3),1624+(-17.633)*(t-2.75)/0.25,if(lt(t,3.25),1604+(-13.0)*(t-3)/0.25,if(lt(t,3.5),1590+(-10.5)*(t-3.25)/0.25,if(lt(t,3.75),1580+(-10.0)*(t-3.5)/0.25,if(lt(t,4.0),1570+(-8.8)*(t-3.75)/0.25,if(lt(t,4.3),1561+(-6.2)*(t-4.0)/0.30,1555)))))))))))))"
SDR0="zscale=w=1080:h=1920:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,setsar=1"
SDR="fps=30,$SDR0"
N="hqdn3d=1:1:3:3,scale=1080:1920:flags=lanczos,cas=0.35,fps=30,setsar=1,format=yuv420p"
X="-an -c:v libx264 -preset ultrafast -crf 6 -v error -y"
if [ "$(ls "$S"/q | wc -l)" != 439 ]; then P=(); for k in 0 1 2 3; do node "$A/quadros.js" "$S/q" $k 4 & P+=($!); done; for x in "${P[@]}"; do wait $x; done; fi
[ "$(ls "$S"/q | wc -l)" = 439 ] || { echo "faltam quadros"; exit 1; }
# cada cena entra uma única vez; intermediários quase sem perda
P=()
# ele: recorte 1080x1920 nativo do 4K (sem ampliar), acompanha o rosto, câmera lenta 1,7x a partir de 60 fps
ffmpeg -copyts -ss 1.4 -t 2.78 -i "$b" -vf "crop=1080:1920:'min(iw-1080,$FX-540)':'$FY-1018',$SDR0,eq=gamma=1.05,setpts=(PTS-STARTPTS)*1.7,fps=30,tpad=stop=5:stop_mode=clone" -frames:v 141 $X "$S/p1.mp4" & P+=($!)
ffmpeg -t 2.4 -i "$a" -vf "$SDR,tpad=stop=5:stop_mode=clone" -frames:v 70 $X "$S/p2.mp4" & P+=($!)
ffmpeg -ss 4.6 -t 2.5 -i "$c" -vf "$N" -frames:v 69 $X "$S/p3.mp4" & P+=($!)
ffmpeg -ss 9.4 -t 2.9 -i "$c" -vf "$N" -frames:v 81 $X "$S/p4.mp4" & P+=($!)
ffmpeg -ss 15.2 -i "$c" -vf "$N" -frames:v 78 $X "$S/p5.mp4" & P+=($!)
for x in "${P[@]}"; do wait $x; done
for i in 1 2 3 4 5; do echo "file p$i.mp4"; done > "$S/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$S/l.txt" -c copy "$S/base.mp4"
# som ambiente contínuo do IMG_2178 + vinheta de 3 s
ffmpeg -v error -y -i "$S/base.mp4" -framerate 30 -i "$S/q/%04d.png" -i "$c" -loop 1 -framerate 30 -t 3 -i "$VIN" -filter_complex \
"[0:v]setpts=N/30/TB,settb=1/30[b];[1:v]settb=1/30[l];[b][l]overlay=shortest=1,format=yuv420p,setsar=1[m];[3:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p,fade=in:st=0:d=0.3[f];[m][f]concat=n=2:v=1:a=0[v];[2:a]aresample=48000,afade=out:st=13.9:d=0.73,loudnorm=I=-15:TP=-1.5,aresample=48000,apad=whole_dur=17.633,atrim=0:17.633[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$S/imagem.mp4"
bash "$A/som.sh" "$S/imagem.mp4" "$O"   # o som ambiente fica só em imagem.mp4
