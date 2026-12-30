#!/bin/bash
# Gera o vídeo final. Uso: PY=<python com numpy+pillow> bash gerar.sh <pasta-temporaria>
set -e; cd "$(dirname "$0")"; T=$1; PY=${PY:-python3}; mkdir -p "$T"
$PY quadros.py "$T/enfeites.npz"; $PY base-video.py "$T/enfeites.npz" "$T/base.mkv"
node render-camada.js "$T/camada"
ffmpeg -v error -y -i "$T/base.mkv" -framerate 24 -loop 1 -i estrela-4k.png -framerate 24 -i "$T/camada/%04d.png" -filter_complex \
"[0]scale=3840:2160:flags=lanczos[a];[a][1]overlay=shortest=1:format=gbrp[b];[b][2]overlay=format=gbrp,noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,split[x][y];[y]scale=1920:1080:flags=lanczos[z]" \
 -map "[x]" -t 20 -c:v libx264 -preset fast -crf 16 -aq-mode 3 -maxrate 40M -bufsize 60M -level 5.1 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart tv-feliz-ano-novo-4k.mp4 \
 -map "[z]" -t 20 -c:v libx264 -preset fast -crf 17 -aq-mode 3 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart tv-feliz-ano-novo-fullhd.mp4
