#!/usr/bin/env bash
# Versão do prefeito Vitor (perfil pessoal): mesmos cortes, frases e música da entrega da Prefeitura, identidade do Vitor.
# Uso: bash montagem.sh <pasta_dos_brutos> [so-cena saida.mp4]  (só a cena, sem texto, para testes)
set -euo pipefail
D=$1; E="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$E/../../../.." && pwd)"; T=$(mktemp -d)
# arquivo  início  duração  saturação (1 = cor normal)
CL=("IMG_6912.MOV 0.3 2.30 1"   # pessoal trabalhando: rolo de tinta branca
    "IMG_6915.MOV 2.2 2.10 1"
    "IMG_6914.MOV 0.5 2.25 1"   # pessoal trabalhando: meio-fio azul e branco
    "IMG_6921.MOV 2.55 8.75 1"
    "IMG_6922.MOV 0.2 7.2 1" "IMG_6928.mov 0.5 3.0 1" "IMG_6932.MOV 0.3 8.5 1")
IN=(); F=""; i=0; L=""
for c in "${CL[@]}"; do set -- $c; IN+=(-ss $2 -t $3 -i "$D/$1"); N=$(python3 -c "print(round($3*30))")
  F+="[$i:v]fps=30,scale=1620:2880,setpts=PTS-STARTPTS,zoompan=z='1+0.07*on/$N':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30,hue=s='$4',eq=contrast=1.05:saturation=1.08,setsar=1,format=yuv420p[v$i];"
  L+="[v$i]"; i=$((i+1)); done
ffmpeg -hide_banner -loglevel error -y "${IN[@]}" -filter_complex "${F}${L}concat=n=$i:v=1:a=0[c]" -map "[c]" -c:v libx264 -crf 12 -preset fast "$T/cena.mp4"
if [ "${2:-}" = so-cena ]; then mv "$T/cena.mp4" "$3"; rm -r "$T"; exit 0; fi
# lettering por cima da imagem (pedido do dono); para texto atrás da cena use ferramentas/atras.py
python3 "$R/ferramentas/lettering.py" -c prefeito-vitor -r "$E/roteiro.txt" -o "$E/lettering.ass"
ffmpeg -hide_banner -loglevel error -y -i "$T/cena.mp4" -vf "ass='$E/lettering.ass':fontsdir='$R/ferramentas/fontes/ttf'" -c:v libx264 -crf 14 -preset medium "$T/letter.mp4"
bash "$R/ferramentas/video.sh" -c prefeito-vitor -i "$T/letter.mp4" -o "$E/praca-boa-espera-vitor-9x16.mp4" -f 9x16 -V "$E/vinheta-sem-arroba.png"
# música (Magnific, Lyria 3 Pro, 35 s) esticada para os 37,1 s, fade no fim e volume -14 LUFS
OUT="$E/praca-boa-espera-vitor-9x16.mp4"; mv "$OUT" "$T/sem-musica.mp4"
ffmpeg -hide_banner -loglevel error -y -i "$T/sem-musica.mp4" -i "$E/musica.mp3" -filter_complex \
  "[1:a]atempo=0.9421,afade=t=out:st=35.4:d=1.7,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t 37.1 -movflags +faststart "$OUT"
rm -r "$T"
