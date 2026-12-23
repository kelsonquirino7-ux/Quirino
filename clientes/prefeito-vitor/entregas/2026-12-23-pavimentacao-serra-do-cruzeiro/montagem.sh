#!/usr/bin/env bash
# Montagem: fala do prefeito (IMG_8244) contínua + cenas da obra com fusão suave + legenda animada + vinheta.
# Uso: bash montagem.sh <pasta com os .mov do Drive nomeados 8207.mov ... 8244.mov>
set -euo pipefail
RAW=$(realpath "$1"); AQUI="$(cd "$(dirname "$0")" && pwd)"; RAIZ="$(cd "$AQUI/../../../.." && pwd)"
F=0.5   # duração da fusão (s)
# clipe | início no bruto | entra no vídeo em | duração
CENAS=("8213 7.7 2.6 3.4" "8207 1.0 7.6 3.9" "8213 3.5 14.9 3.3" "8211 1.6 17.7 4.4" "8208 1.0 25.2 4.0"
       "8224 0.0 30.4 4.6" "8212 1.0 36.2 3.7" "8225 0.5 39.4 3.5")
FIM=47.4  # começa a fusão para a vinheta
python3 "$RAIZ/ferramentas/efeitos.py" -c prefeito-vitor -f 9x16 -y 0.78 -l "$AQUI/legenda.srt" -o "$AQUI/video-efeitos.ass"
N="scale=1080:1920:flags=bicubic,fps=30,setsar=1"
IN=(-i "$RAW/8244.mov"); G="[0:v]$N,format=yuv420p[b0];"; i=1
for c in "${CENAS[@]}"; do read -r arq ini t d <<<"$c"
  IN+=(-ss "$ini" -t "$d" -i "$RAW/$arq.mov")
  G+="[$i:v]$N,format=yuva420p,fade=t=in:st=0:d=$F:alpha=1,fade=t=out:st=$(echo "$d-$F-0.04"|bc):d=$F:alpha=1,setpts=PTS-STARTPTS+$t/TB[c$i];"
  G+="[b$((i-1))][c$i]overlay=eof_action=pass[b$i];"; i=$((i+1)); done
IN+=(-loop 1 -t 3.6 -i "$RAIZ/clientes/prefeito-vitor/modelos/vinheta-9x16.png")
G+="[b$((i-1))]ass='$AQUI/video-efeitos.ass':fontsdir='$RAIZ/ferramentas/fontes/ttf',trim=0:48,setpts=PTS-STARTPTS,settb=1/30[p];"
G+="[$i:v]$N,format=yuv420p,settb=1/30[vf];[p][vf]xfade=transition=fade:duration=0.6:offset=$FIM,format=yuv420p[v];"
G+="[0:a:0]highpass=f=80,afftdn=nr=8,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,atrim=0:48,afade=t=in:d=0.05,afade=t=out:st=47.2:d=0.7,apad=whole_dur=51[a]"
ffmpeg -nostdin -hide_banner -loglevel error -y "${IN[@]}" -filter_complex "$G" -map "[v]" -map "[a]" -t 51 \
  -c:v libx264 -preset fast -crf 20 -maxrate 12M -bufsize 24M -c:a aac -b:a 192k -movflags +faststart "$AQUI/video.mp4"
