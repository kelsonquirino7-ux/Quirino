import subprocess,json,os,sys
S="/tmp/claude-0/s/523978551744/scratchpad"; R="/home/user/Quirino"
OUT=sys.argv[1]; TR=1.3; VIN=3.0
TRCUT={}
NOTR={2}  # cena 2->3: movimento de câmera + fusão já embutidos em s2/23.mov (sem o blogueiro gerado por IA)
TRFILE={2:'t2v2'}  # t2 refeita: termina no quadro em que ele começa a falar (IMG_3699 0,75 s)
dur=lambda f: float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
scenes=[[1,2,3],[4,21,22,6],[23,8],[9,10,12],[13,14,15,16,17,18],[19,20]]
segs=[];t=0;start={}
for k,sc in enumerate(scenes):
    for n in sc:
        f=f"{S}/s2/{n:02d}.mov"; d=dur(f); start[n]=t; segs.append(("seg",f,d,0)); t+=d
    if k<5 and k+1 not in NOTR:
        src,dd=TRCUT.get(k+1,(5.083,TR))
        segs.append(("tr",f"{S}/tr/{TRFILE.get(k+1,f't{k+1}')}.mov",dd,src)); t+=dd
CONT=t; TOTAL=t+VIN
# legendas: (segmento, offset no fonte do segmento, [(ini,fim,texto) em tempo do arquivo original])
fala={1:(3.15,[(3.28,3.92,"Minha gente,"),(4.30,5.22,"hoje eu vim aqui no Itamar"),(5.22,6.44,"só comprar um pãozinho..."),(6.66,7.26,"mas eu acho que"),(7.26,8.15,"essa missão vai dar errado!")]),
 4:(1.0,[(1.18,2.38,"Olha isso, minha gente!"),(2.64,4.08,"Como é que alguém entra aqui"),(4.08,5.95,"e sai levando só um pão?")]),
 23:(0.10,[(0.80,2.58,"Tem opção para o café da manhã,"),(2.70,3.92,"para o lanche da tarde"),(3.92,5.66,"e até para aquela vontade"),(5.66,7.35,"de comer uma coisinha gostosa!")]),
 9:(1.3,[(1.46,3.36,"Agora eu vou precisar provar,"),(3.36,4.95,"porque só olhar não tá dando!")]),
 13:(0.6,[(0.78,2.42,"E não é só a padaria, não!"),(2.60,4.62,"Aqui você encontra variedade"),(4.62,6.06,"para fazer suas compras"),(6.06,6.85,"em um só lugar.")]),
 19:(0.0,[(0.25,1.76,"Agora me diga:"),(1.96,3.38,"você também conseguiria"),(3.38,4.24,"entrar aqui no Itamar"),(4.24,6.0,"e comprar só um pãozinho?"),(6.0,7.8,"Passa aqui e vem conferir!")])}
def ts(s): h=int(s//3600);m=int(s%3600//60);x=s%60; return f"{h:02d}:{m:02d}:{int(x):02d},{int(round((x%1)*1000))%1000:03d}"
cues=[]
for n,(off,ls) in fala.items():
    for a,b,tx in ls: cues.append((start[n]+a-off,start[n]+b-off,tx))
cues.sort()
srt="\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{tx}\n" for i,(a,b,tx) in enumerate(cues))
os.makedirs(os.path.dirname(OUT),exist_ok=True)
SRT=os.path.join(os.path.dirname(OUT),"legenda.srt"); open(SRT,"w").write(srt)
ASS=os.path.join(os.path.dirname(OUT),"legenda-efeitos.ass")
subprocess.run(["python3",f"{R}/ferramentas/efeitos.py","-c","itamar-supermercado","-f","9x16","-l",SRT,"-o",ASS],check=True,stdout=subprocess.DEVNULL)
# letterings: (arquivo, inicio, fim, largura)
let=[("K1",start[2]+0.3,start[2]+4.9,620,"(W-w)/2","1440"),
     ("K2",start[21]+0.2,start[22]+2.8,640,"(W-w)/2","60"),
     ("K3",start[8]+0.2,start[8]+5.3,470,"40","1380"),
     ("K5",start[14]+0.2,start[14]+2.9,620,"(W-w)/2","50"),
     ("K6",start[20]+0.9,start[20]+2.9,680,"(W-w)/2","120")]
inp=[];fc=[];vl=[];al=[]
for i,(kind,f,d,src) in enumerate(segs):
    inp+=["-i",f]
    if kind=="seg": fc.append(f"[{i}:v]setsar=1,fps=30,format=yuv420p[v{i}];[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
    else: fc.append(f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,trim=duration={src},setpts=(PTS-STARTPTS)/({src}/{d}),fps=30,format=yuv420p,trim=duration={d}[v{i}];anullsrc=r=48000:cl=stereo,atrim=duration={d}[a{i}]")
    vl.append(f"[v{i}][a{i}]")
n=len(segs)
inp+=["-loop","1","-t",str(VIN),"-i",f"{R}/clientes/itamar-supermercado/modelos/vinheta-9x16-sem-arroba.png"]
fc.append(f"[{n}:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p,fade=t=in:st=0:d=0.4[v{n}];anullsrc=r=48000:cl=stereo,atrim=duration={VIN}[a{n}]")
vl.append(f"[v{n}][a{n}]")
fc.append("".join(vl)+f"concat=n={n+1}:v=1:a=1[vc][voz]")
cur="vc"; idx=n+1
for j,(k,a,b,w,X,Y) in enumerate(let):
    inp+=["-loop","1","-t",str(TOTAL),"-i",f"{S}/mag/{k}.png"]
    fc.append(f"[{idx}:v]scale={w}:-1:flags=lanczos,format=rgba,fade=t=in:st={a:.2f}:d=0.45:alpha=1,fade=t=out:st={b-0.4:.2f}:d=0.4:alpha=1[l{j}]")
    fc.append(f"[{cur}][l{j}]overlay=x={X}:y='{Y}-40*max(0,1-(t-{a:.2f})/0.45)':enable='between(t,{a:.2f},{b:.2f})'[o{j}]"); cur=f"o{j}"; idx+=1
fc.append(f"[{cur}]ass='{ASS}':fontsdir='{R}/ferramentas/fontes/ttf',format=yuv420p[vout]")
inp+=["-i",f"{S}/mag/musica.mp3"]
fc.append(f"[voz]asplit[v1][v2];[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={TOTAL},volume=0.30,afade=t=in:d=1,afade=t=out:st={TOTAL-2.5:.2f}:d=2.5[mu];"
          f"[mu][v1]sidechaincompress=threshold=0.015:ratio=10:attack=120:release=700:makeup=1[mud];[v2][mud]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]")
open(f"{S}/fc.txt","w").write(";\n".join(fc))
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",*inp,"-filter_complex_script",f"{S}/fc.txt","-map","[vout]","-map","[aout]",
 "-c:v","libx264","-preset","slow","-crf","16","-profile:v","high","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",str(TOTAL),OUT],check=True)
print("timeline",{k:round(v,2) for k,v in start.items()},"total",round(TOTAL,2))
