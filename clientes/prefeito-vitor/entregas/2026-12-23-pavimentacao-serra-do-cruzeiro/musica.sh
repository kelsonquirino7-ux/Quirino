#!/usr/bin/env bash
# Coloca a música sob a voz, baixando sozinha quando o prefeito fala. Não recodifica a imagem.
# Uso: [VOL=0] bash musica.sh video-sem-musica.mp4 video.mp4 [musica]   (VOL em dB: mais ou menos música)
# Padrão: musica-lyria.mp3 (Magnific / Google Lyria 3 Pro). Reserva sem custo: trilha.m4a, composta em trilha.py.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; M="${3:-$AQUI/musica-lyria.mp3}"
INI=0; [ "$(basename "$M")" = musica-lyria.mp3 ] && INI=0.8   # acorde final cai na vinheta
ffmpeg -nostdin -v error -y -i "$1" -ss $INI -i "$M" -filter_complex \
 "[0:a]asplit[v][k];[1:a]aresample=48000,acompressor=threshold=0.1:ratio=3:attack=80:release=600,loudnorm=I=-20:TP=-3:LRA=7,aresample=48000,volume=${VOL:-0}dB,afade=t=in:d=0.4,afade=t=out:st=49.4:d=1.5[m];\
[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[d];[v][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$2"
