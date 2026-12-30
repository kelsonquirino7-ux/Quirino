#!/usr/bin/env bash
# Corte da live de 29/12/2026: pergunta 1 e resposta sobre o balanço de 2026.
# Bruto: "2026-12-29 18-59-09.mp4" (Google Drive). Uso: bash corte.sh bruto.mp4
set -euo pipefail
A="$(cd "$(dirname "$0")" && pwd)"
INI=189.62; DUR=238.4   # 3:09,6 a 7:08,0 do bruto
RAIZ="$A/../../../.."
VIN="$A/vinheta.png"    # sem o @ (node ferramentas/render.js vinheta.html)
# legenda embaixo, logo acima da faixa OBRAS (acompanha a altura dela), abaixo da tarja da pergunta e das mãos
python3 "$RAIZ/ferramentas/efeitos.py" -c prefeito-vitor -f 9x16 -w "$A/palavras.tsv" -s 64 -z "0:1566:860,108.75:1768:860,121.9:1668:860,128:1716:860,145.6:1768:860" -o "$A/legenda-animada.ass"
# voz: tira grave/chiado, comprime de leve e leva a -14 LUFS (o bruto está em -36)
AUD="highpass=f=80,afftdn=nr=8:nf=-60,volume=16dB,acompressor=threshold=-18dB:ratio=2.5:attack=8:release=180,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.08,afade=t=out:st=$(echo "$DUR-0.5"|bc):d=0.5"
ffmpeg -hide_banner -loglevel error -y -ss $INI -t $DUR -i "$1" -loop 1 -t 3 -i "$VIN" -f lavfi -t 3 -i anullsrc=r=48000:cl=stereo \
 -filter_complex "[0:v]setsar=1,fps=30,ass='$A/legenda-animada.ass':fontsdir='$RAIZ/ferramentas/fontes/ttf',format=yuv420p[v];[1:v]scale=1080:1920:out_color_matrix=bt709:out_range=tv,setsar=1,fps=30,format=yuv420p,fade=t=in:d=0.4[f];[0:a]$AUD[a];[v][a][f][2:a]concat=n=2:v=1:a=1[vo][ao]" \
 -map "[vo]" -map "[ao]" -c:v libx264 -preset veryfast -crf 20 -maxrate 3000k -bufsize 6000k -c:a aac -b:a 160k -movflags +faststart "$A/video.mp4"
