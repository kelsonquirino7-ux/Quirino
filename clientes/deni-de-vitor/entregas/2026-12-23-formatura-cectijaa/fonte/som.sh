#!/usr/bin/env bash
# Troca o som do Reels: trilha própria + efeito na entrada de cada texto. Uso: bash som.sh <video.mp4> <saida.mp4>
set -euo pipefail
A="$(cd "$(dirname "$0")" && pwd)/audio"
T=(30 2300 4700 7033 9333 12033)   # entradas dos textos em ms (iguais às cenas do lettering.html)
F="[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:1.2,afade=out:st=0.8:d=0.4,dynaudnorm=f=500:g=3:p=0.8:m=4,volume=0.3,asplit=${#T[@]}"
for i in "${!T[@]}"; do F+="[s$i]"; done; M=""
for i in "${!T[@]}"; do F+=";[s$i]adelay=${T[$i]}:all=1[e$i]"; M+="[e$i]"; done
F+=";${M}amix=inputs=${#T[@]}:normalize=0,apad=whole_dur=17.633,asplit[fx][k]"
F+=";[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:17.633,volume=0.75,afade=out:st=16.2:d=1.43[m]"
F+=";[m][k]sidechaincompress=threshold=0.05:ratio=1.5:attack=5:release=250[md];[md][fx]amix=inputs=2:normalize=0,volume=1.2,alimiter=limit=0.84:level=0,atrim=0:17.633[a]"
ffmpeg -v error -y -i "$1" -i "$A/trilha.mp3" -i "$A/efeito-texto.mp3" -filter_complex "$F" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 256k -movflags +faststart "$2"
