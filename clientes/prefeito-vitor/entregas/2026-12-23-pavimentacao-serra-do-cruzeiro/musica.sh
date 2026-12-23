#!/usr/bin/env bash
# Coloca a trilha (trilha.py) sob a voz, baixando sozinha quando o prefeito fala. Não recodifica a imagem.
# Uso: bash musica.sh video-sem-musica.mp4 video.mp4     (precisa de fluidsynth + fluid-soundfont-gm + mido)
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; TMP=$(mktemp -d); trap 'rm -r "$TMP"' EXIT
python3 "$AQUI/trilha.py" "$TMP/t.mid"
fluidsynth -ni -q -g 0.6 -r 48000 -F "$TMP/t.wav" /usr/share/sounds/sf2/FluidR3_GM.sf2 "$TMP/t.mid"
ffmpeg -nostdin -v error -y -i "$TMP/t.wav" -t 51 -af "loudnorm=I=-24:TP=-3,aresample=48000,afade=t=in:d=0.8,afade=t=out:st=49.6:d=1.4,apad=whole_dur=51" -t 51 -c:a aac -b:a 192k "$AQUI/trilha.m4a"
ffmpeg -nostdin -v error -y -i "$1" -i "$AQUI/trilha.m4a" -filter_complex \
 "[0:a]asplit[v][k];[1:a]volume=${VOL:-4}dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=3:attack=60:release=700[d];[v][d]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]" \
 -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -movflags +faststart "$2"
