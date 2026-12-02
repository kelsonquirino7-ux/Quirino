# v2: trilha animada; uso: bash audio.sh <dir> <ganho_voz>
D=$1; SV=$2; cd $D
END=39.5
W=(2.85 11.36 17.36 19.40 23.37 27.36 33.35 35.90)
inputs="-ss 0 -t 8.49 -i bruto/obra/IMG_6669.MOV -ss 0 -t 2.4 -i bruto/obra/IMG_6672.MOV -ss 6.62 -t 41 -i trilha/trilha2.mp3 -i sfx/impact.wav"
V="highpass=f=90,afftdn=nf=-25,acompressor=threshold=-24dB:ratio=3.5:attack=5:release=120:makeup=2,volume=$SV"
fc="[0:a]$V,afade=t=out:st=8.25:d=0.24,adelay=3020|3020,apad[s1];[1:a]$V,afade=t=out:st=2.2:d=0.2,adelay=33530|33530,apad[s2];"
fc+="[2:a]aresample=48000,volume='1-0.86*(clip((t-2.8)/0.2,0,1)*clip((11.65-t)/0.25,0,1)+clip((t-33.3)/0.2,0,1)*clip((36.1-t)/0.3,0,1))':eval=frame,afade=t=out:st=38.2:d=1.3[m];[3:a]adelay=29500|29500,volume=0.9,apad[im];"
n=4; mix="[s1][s2][m][im]"; for w in "${W[@]}"; do inputs="$inputs -i sfx/whoosh.wav"; ms=$(python3 -c "print(int($w*1000))"); fc+="[$n:a]adelay=$ms|$ms,volume=0.35,apad[w$n];"; mix+="[w$n]"; n=$((n+1)); done
fc+="${mix}amix=inputs=$n:normalize=0:duration=longest,atrim=0:$END,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.2:LRA=9[a]"
ffmpeg -v error -y $inputs -filter_complex "$fc" -map "[a]" -ar 48000 -c:a pcm_s16le audio_final.wav
for w in "3.2 8" "12 17" "33.6 2"; do set -- $w; echo -n "$1+$2: "; ffmpeg -ss $1 -t $2 -i audio_final.wav -af volumedetect -f null - 2>&1 | grep mean_volume | awk '{print $5}'; done
