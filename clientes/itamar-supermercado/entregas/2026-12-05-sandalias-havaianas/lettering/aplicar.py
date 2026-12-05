import subprocess,sys
E,S=sys.argv[1],sys.argv[2]
ins=['-i',f'{S}/base.mp4','-i',f'{S}/trilha.mp3']; f=''; cur='0:v'; W=980
for k,l in enumerate([x.split() for x in open(f'{E}/lettering/tempos.txt') if x.strip() and not x.startswith('#')]):
    n,a,z,pos=l[0],float(l[1]),float(l[2]),l[3]; d=z-a; idx=k+2
    ins+=['-loop','1','-t',f'{d:.2f}','-i',f'{E}/lettering/{n}.png']
    y=290 if pos=='cima' else 1330
    lado=-1 if k%2==0 else 1
    f+=f'[{idx}:v]scale={W}:-1,format=rgba,fade=t=out:st={d-0.2:.2f}:d=0.2:alpha=1,setpts=PTS-STARTPTS+{a}/TB[l{k}];'
    # entra deslizando do lado (0,25 s, ease-out) com leve passada do ponto
    p=f'min(1,(t-{a})/0.25)'
    x=f"(W-w)/2+({lado}*W)*pow(1-{p},3)-({lado}*30)*sin(PI*{p})"
    f+=f"[{cur}][l{k}]overlay=x='{x}':y={y}-h/2:eof_action=pass:enable='between(t,{a},{z})'[o{k}];"; cur=f'o{k}'
f+=("[0:a]asplit[v1][v2];[1:a]atrim=0:33.2,asetpts=PTS-STARTPTS,volume=0.55,afade=t=in:d=0.3,afade=t=out:st=31.4:d=1.8[m];"
    "[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[md];[v2][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',f,'-map',f'[{cur}]','-map','[a]','-t','33.29','-c:v','libx264','-crf','20','-preset','medium','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{E}/video.mp4'],check=True)
