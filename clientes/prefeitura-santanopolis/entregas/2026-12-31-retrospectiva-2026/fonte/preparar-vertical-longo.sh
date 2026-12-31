# nome fonte inicio dur x  (recorte vertical longo)
ffmpeg -v error -y -ss $3 -t $4 -threads 2 -i drive/$2.bin -an -map 0:v:0 -vf "fps=30,crop=ih*9/16:ih:(iw-ow)*$5:0,scale=1080:1920:flags=bicubic,format=yuv420p" -c:v libx264 -preset veryfast -crf 15 -g 15 -bf 0 -map_metadata -1 px2/$1.mp4 || echo FALHA $1
