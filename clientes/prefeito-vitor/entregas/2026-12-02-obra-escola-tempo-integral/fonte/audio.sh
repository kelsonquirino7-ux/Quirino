D=$1; SV=$2; cd $D
W=(2.80 11.25 16.06 20.70 23.84 28.48 30.88 37.95 39.25)
inputs="-ss 0 -t 8.4 -i bruto/obra/IMG_6669.MOV -ss 0 -t 2.35 -i bruto/obra/IMG_6672.MOV -ss 98.67 -t 44 -i trilha/trilha.mp3 -i sfx/impact.wav"
V="highpass=f=90,afftdn=nf=-25,acompressor=threshold=-24dB:ratio=3.5:attack=5:release=120:makeup=2,volume=$SV"
fc="[0:a]$V,afade=t=out:st=8.15:d=0.25,adelay=3000|3000,apad[s1];[1:a]$V,afade=t=out:st=2.15:d=0.2,adelay=33440|33440,apad[s2];"
fc+="[2:a]aresample=48000,volume='1-0.86*(clip((t-2.75)/0.25,0,1)*clip((11.6-t)/0.25,0,1)+clip((t-33.2)/0.2,0,1)*clip((35.9-t)/0.3,0,1))':eval=frame,afade=t=out:st=41.4:d=2.2[m];[3:a]adelay=33400|33400,volume=0.9,apad[im];"
n=4; mix="[s1][s2][m][im]"; for w in "${W[@]}"; do inputs="$inputs -i sfx/whoosh.wav"; ms=$(python3 -c "print(int($w*1000))"); fc+="[$n:a]adelay=$ms|$ms,volume=0.35,apad[w$n];"; mix+="[w$n]"; n=$((n+1)); done
fc+="${mix}amix=inputs=$n:normalize=0:duration=longest,atrim=0:43.633,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.2:LRA=9[a]"
ffmpeg -v error -y $inputs -filter_complex "$fc" -map "[a]" -ar 48000 -c:a pcm_s16le audio_final.wav
for w in "3.2 8" "12 21" "33.5 2"; do set -- $w; echo -n "$1+$2: "; ffmpeg -ss $1 -t $2 -i audio_final.wav -af volumedetect -f null - 2>&1 | grep mean_volume | awk '{print $5}'; done
