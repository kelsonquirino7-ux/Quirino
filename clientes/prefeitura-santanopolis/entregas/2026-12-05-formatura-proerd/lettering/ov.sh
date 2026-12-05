S=/tmp/claude-0/s/526377742307/scratchpad; OUT=$1
IN=(-i $S/base.mp4); F=""; cur="0:v"
while read n a z y; do d=$(python3 -c "print(round($z-$a,2))"); IN+=(-loop 1 -t $d -i $S/let/c$n.png)
 F+="[$n:v]format=rgba,fade=in:st=0:d=0.25:alpha=1,fade=out:st=$(python3 -c "print(round($d-0.3,2))"):d=0.3:alpha=1,setpts=PTS+$a/TB[l$n];"
 F+="[$cur][l$n]overlay=x=0:y='$y-h/2+60*max(0\,1-(t-$a)/0.3)':enable='between(t,$a,$z)':eof_action=pass[o$n];"; cur="o$n"
done < $S/pos.txt
ffmpeg -nostdin -hide_banner -loglevel error -y "${IN[@]}" -filter_complex "${F%;}" -map "[$cur]" -map 0:a -c:v libx264 -preset medium -crf 20 -c:a copy -movflags +faststart "$OUT"
