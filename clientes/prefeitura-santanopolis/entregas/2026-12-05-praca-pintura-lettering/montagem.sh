#!/usr/bin/env bash
# Monta o vídeo final: cortes dos brutos (Drive) + lettering atrás da praça + vinheta.
# Uso: bash montagem.sh <pasta_dos_brutos> [so-cena saida.mp4]  (só a cena, sem texto, para testes)
set -euo pipefail
D=$1; E="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$E/../../../.." && pwd)"; T=$(mktemp -d)
# arquivo  início  duração  saturação (1 = cor normal)
CL=("IMG_6915.MOV 0 4.40 1"
    "IMG_6921.MOV 0.3 11.0 1"
    "IMG_6922.MOV 0.2 7.2 1" "IMG_6928.mov 0.5 3.0 1" "IMG_6932.MOV 0.3 8.5 1")
IN=(); F=""; i=0; L=""
for c in "${CL[@]}"; do set -- $c; IN+=(-ss $2 -t $3 -i "$D/$1"); N=$(python3 -c "print(round($3*30))")
  F+="[$i:v]fps=30,scale=1620:2880,setpts=PTS-STARTPTS,zoompan=z='1+0.07*on/$N':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,hue=s='$4',eq=contrast=1.05:saturation=1.08,setsar=1,format=yuv420p[v$i];"
  L+="[v$i]"; i=$((i+1)); done
ffmpeg -hide_banner -loglevel error -y "${IN[@]}" -filter_complex "${F}${L}concat=n=$i:v=1:a=0[c]" -map "[c]" -c:v libx264 -crf 12 -preset fast "$T/cena.mp4"
if [ "${2:-}" = so-cena ]; then mv "$T/cena.mp4" "$3"; rm -r "$T"; exit 0; fi
# máscara do céu feita no Magnific (video_segment "the sky", trechos acima colados); sem ela, máscara por cor
M=(); [ -f "$E/mascara-ceu-magnific.mp4" ] && M=(-m "$E/mascara-ceu-magnific.mp4")
python3 "$R/ferramentas/atras.py" -v "$T/cena.mp4" "${M[@]}" -t "$E/lettering.ass" -o "$T/letter.mp4"
bash "$R/ferramentas/video.sh" -c prefeitura-santanopolis -i "$T/letter.mp4" -o "$E/praca-pintura-lettering-9x16.mp4" -f 9x16 -V "$E/vinheta-sem-arroba.png"
rm -r "$T"
