D=$1; E=$2; cd $D
python3 -I scripts/seg.py $D >/dev/null && python3 -I scripts/monta.py $D 2>&1 | grep -v "^\[" | tail -3
(cd prev && rm -rf $D/ov && node $D/scripts/grafismo.js grafismo.html $D/ov 39.5)
bash scripts/audio.sh $D 3.5
C=$(cat $E/fonte/correcao-cor-fria.txt)
ffmpeg -v error -y -i base.mp4 -framerate 30 -i ov/%05d.png -i audio_final.wav -filter_complex "[0:v]$C[b];[b][1:v]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -c:v libx264 -preset slow -crf 19 -profile:v high -c:a aac -b:a 192k -movflags +faststart -t 39.5 $E/video.mp4
echo FEITO; ls -la $E/video.mp4
