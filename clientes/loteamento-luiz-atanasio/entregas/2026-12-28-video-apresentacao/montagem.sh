#!/usr/bin/env bash
# Remonta o vídeo. Uso: bash montagem.sh <pasta com os brutos (IMG_4033, DJI_0333...)> <pasta temporária>
set -euo pipefail
AQ="$(cd "$(dirname "$0")" && pwd)"; W="$(realpath "$1")"; T="$2"; mkdir -p "$T"; T="$(realpath "$T")"
HDR="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=1.12:saturation=1.04"
DRO="eq=contrast=1.05:saturation=1.22,unsharp=5:5:0.5"
FIM="setsar=1,format=yuv420p"
# (apague a pasta temporária para refazer tudo; cenas já prontas são reaproveitadas)
# seg <n> <quadros> <arquivo> <início> <velocidade> <filtro>
seg(){ [ -f "$T/s$1.mp4" ] || ffmpeg -v error -y -ss "$4" -i "$W/$3" -an -vf "setpts=(PTS-STARTPTS)/$5,fps=30,$6,$FIM" -frames:v "$2" \
  -c:v libx264 -preset veryfast -threads 2 -crf 14 -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$T/s$1.mp4"; }
# repórter com aproximação fixa: rep <zoom> <centro-x 0-1> <topo-y 0-1>
rep(){ echo "crop=iw/$1:ih/$1:(iw-iw/$1)*$2:(ih-ih/$1)*$3,scale=1080:1920:flags=lanczos,$HDR"; }
# drone 16:9 -> 9:16 com deslize: dro <x inicial> <x por segundo>
dro(){ echo "scale=-2:1920:flags=lanczos,crop=1080:1920:'min(max(($1+$2*t)*2.6667,0),iw-1080)':0,$DRO"; }
VERT="scale=1080:1920:flags=lanczos,eq=contrast=1.03:saturation=1.1"
[ -f "$T/leg/0813.png" ] || node "$AQ/render-legenda.js" "$T/leg" &
seg 01 26 IMG_4033 0.80 1 "$(rep 1 0 0)" &
seg 02 36 DJI_0344 0.80 1.6 "$(dro 170 -40)" &
seg 03 51 IMG_4033 2.87 1 "$(rep 1.12 0.5 0.25)" &
seg 04 32 IMG_4037 0.65 1 "$(rep 1.45 0.55 0.32)" &
wait
seg 05 33 DJI_0333 2 3 "$(dro 420 60)" &
seg 06 37 DJI_0345 30.6 1 "$(dro 600 0)" &
seg 07 49 IMG_4037 4.05 1 "$(rep 1.45 0.55 0.32)" &
seg 08 76 IMG_3668 0.2 1.3 "$VERT" &
wait
seg 09 21 IMG_4051 0.45 1 "$(rep 1 0 0)" &
seg 10 37 DJI_0345 15 1.3 "$(dro 170 30)" &
seg 11 49 DJI_0335 2 3 "transpose=1,scale=1080:1920:flags=lanczos,$DRO" &
seg 12 45 IMG_4051 4.03 1 "$(rep 1 0 0)" &
wait
seg 13 49 IMG_4051 5.53 1 "$(rep 1.22 0.6 0.3)" &
seg 14 50 IMG_4055 1.00 1 "$(rep 1 0 0)" &
seg 15 42 DJI_0344 9.5 3 "$(dro 420 0)" &
seg 16 42 DJI_0334 10 2 "$(dro 420 40)" &
wait
seg 17 49 IMG_4055 5.47 1 "$(rep 1 0 0)" &
seg 18 90 DJI_0333 16 1.5 "$(dro 260 40)" &
# áudio: falas, limpeza de vento/ruído, volume de rede social
ffmpeg -v error -y -i "$W/IMG_4033" -i "$W/IMG_4037" -i "$W/IMG_4051" -i "$W/IMG_4055" -filter_complex "
[0:a:0]atrim=0.80:4.5667,asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo:sample_rates=48000,volume=0dB,afade=t=in:d=0.03,afade=t=out:st=3.70:d=0.05[a];
[1:a:0]atrim=0.65:8.2167,asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo:sample_rates=48000,afade=t=in:d=0.03,afade=t=out:st=7.5:d=0.05[b];
[2:a:0]atrim=0.45:7.15,asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo:sample_rates=48000,afade=t=in:d=0.03,afade=t=out:st=6.65:d=0.05[c];
[3:a:0]atrim=1.00:7.10,asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo:sample_rates=48000,volume=-5dB,afade=t=in:d=0.03,afade=t=out:st=5.8:d=0.3[d];
[a][b][c][d]concat=n=4:v=0:a=1,highpass=f=85,afftdn=nr=10:nf=-50,volume=18dB,acompressor=threshold=-20dB:ratio=3:attack=8:release=160,alimiter=limit=0.8:level=0,apad=whole_dur=27.1333" -c:a pcm_s16le "$T/fala0.wav" &
wait
M=$(ffmpeg -hide_banner -i "$T/fala0.wav" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "$T/fala0.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset)" -ar 48000 "$T/fala.wav"
for i in $(seq -w 1 18); do echo "file '$T/s$i.mp4'"; done > "$T/lista.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/lista.txt" -framerate 30 -i "$T/leg/%04d.png" -i "$T/fala.wav" \
 -filter_complex "[0:v][1:v]overlay=format=auto,fade=t=out:st=26.73:d=0.4,format=yuv420p[v]" -map "[v]" -map 2:a \
 -c:v libx264 -preset medium -crf 21 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart -t 27.1333 "$AQ/video.mp4"
