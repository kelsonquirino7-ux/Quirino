#!/usr/bin/env bash
# Monta o vídeo "Baile dos Idosos · Festa Retrô" (9:16) a partir dos clipes brutos do Drive.
# Uso: bash montagem.sh <pasta_com_clipes_brutos> [pasta_temporaria]
# Brutos: https://drive.google.com/drive/folders/1hRNfPZ-YhUwQ_ryXxTeT3PLmchVoTBO6 (não versionados: ~750 MB)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"
RAW=${1:?pasta dos brutos}; TMP=${2:-$(mktemp -d)}; mkdir -p "$TMP/seg"
# 1) cortes no tempo da música (cortes.txt), já em 1080x1920 30 fps
i=0; grep -v '^#' "$AQUI/cortes.txt" | while read -r f ss d; do i=$((i+1)); n=$(printf %02d $i)
  [ -f "$TMP/seg/$n.mp4" ] || ffmpeg -nostdin -v error -y -ss "$ss" -t "$d" -i "$RAW/$f" -an \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,format=yuv420p" \
    -c:v libx264 -preset veryfast -crf 16 -frames:v $((d*30)) "$TMP/seg/$n.mp4"; done
# privacidade: pixeliza a placa do Fusca no plano de abertura
[ -f "$TMP/seg/01-ok" ] || { python3 "$AQUI/desfoca_placa.py" "$TMP/seg/01.mp4" "$TMP/seg01b.mp4" && mv "$TMP/seg01b.mp4" "$TMP/seg/01.mp4" && touch "$TMP/seg/01-ok"; }
ls "$TMP"/seg/[0-9][0-9].mp4 | sed "s/^/file '/; s/$/'/" > "$TMP/lista.txt"
# 2) trilha original (sintetizada) com timbre de vitrola
python3 "$AQUI/trilha.py" "$TMP/trilha.wav" 1.5 68.5 >/dev/null
# 3) imagem envelhecida + camada de efeitos (python → rawvideo) + granulação, cintilação e vinheta
GRADE="curves=r='0/0.06 0.5/0.55 1/0.96':g='0/0.04 0.5/0.5 1/0.93':b='0/0.08 0.5/0.43 1/0.82',eq=saturation=0.82:contrast=1.06"
RETRO="eq=brightness='0.03*(random(1)-0.5)':eval=frame:enable='lt(t,65.5)',noise=alls=9:allf=t:enable='lt(t,65.5)',vignette=angle=PI/4.2:enable='lt(t,65.5)'"
python3 "$AQUI/efeitos_retro.py" "$TMP/seg" | ffmpeg -nostdin -hide_banner -loglevel error -y \
  -f concat -safe 0 -i "$TMP/lista.txt" \
  -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - \
  -i "$TMP/trilha.wav" \
  -filter_complex "[0:v]$GRADE,tpad=start_duration=1.5:stop_duration=3:color=black,format=rgba[base];[base][1:v]overlay=0:0:shortest=1:format=auto,$RETRO,format=yuv420p[v];[2:a]highpass=f=60,lowpass=f=7500,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[v]" -map "[a]" -t 68.5 -c:v libx264 -preset medium -crf 23 -maxrate 12M -bufsize 24M -r 30 -c:a aac -b:a 192k -movflags +faststart \
  "$AQUI/video-baile-idosos-retro.mp4"
echo "Pronto: $AQUI/video-baile-idosos-retro.mp4"
