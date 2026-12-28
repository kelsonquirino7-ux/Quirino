#!/usr/bin/env python3
"""Remonta o vídeo: python3 montagem.py <pasta com os brutos> <pasta temporária>
Brutos sem extensão (IMG_4033, DJI_0333...) + IMG_xxxx.json (transcrição whisper com tempo por palavra)."""
import json,subprocess as sp,sys,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
AQ=Path(__file__).resolve().parent;W=Path(sys.argv[1]).resolve();T=Path(sys.argv[2]);T.mkdir(parents=True,exist_ok=True);T=T.resolve()
R=0.94      # ritmo da fala (1 = original)
FPS=30;X=0.27  # dissolvência entre cenas
# cena: (arquivo, início no bruto, duração em s no vídeo, tipo)  rep=repórter  v=vertical inteiro  h=horizontal inteiro em cima + o mesmo espelhado embaixo  r=drone de cima girado
CENAS=[("IMG_4033",.75,4.30,"rep"),("DJI_0333",4,4.90,"h"),("IMG_4037",3.98,1.85,"rep"),("IMG_3668",.2,3.60,"v"),
("DJI_0344",.3,2.75,"h"),("DJI_0335",3,2.75,"r"),("IMG_4051",3.98,3.55,"rep"),("IMG_4055",1.0,3.30,"rep"),
("DJI_0334",10,2.75,"h"),("IMG_4055",5.44,2.05,"rep")]
FIM=4.2
ini=[0]
for c in CENAS: ini.append(round((ini[-1]+c[2])*FPS)/FPS)
TOT=round((ini[-1]+FIM)*FPS)/FPS
lab=lambda k,src:ini[k]+(src-CENAS[k][1])/R          # sincronia labial
# fala: (arquivo, de, até, instante no vídeo)
FALA=[("4033",.85,4.65,lab(0,.85)),("4037",.70,2.32,ini[1]+.30),("4037",2.33,3.99,ini[1]+2.75),("4037",4.01,5.68,lab(2,4.01)),
("4037",5.69,8.30,ini[3]+.25),("4051",.50,3.98,ini[4]+.40),("4051",4.03,7.20,lab(6,4.03)),("4055",1.05,3.98,lab(7,1.05)),
("4055",4.12,5.48,ini[8]+.40),("4055",5.49,7.20,lab(9,5.49))]
PAL=[]
for a,b,c,t in FALA:
    for s in json.load(open(W/f"IMG_{a}.json"))["segments"]:
        for w in s["words"]:
            m=(w["start"]+w["end"])/2
            if b-.45<=m<c and not any(p[0]==(a,w["start"]) for p in PAL):
                PAL.append(((a,w["start"]),w["word"].strip(),max(w["start"],b),w["end"],b,t))
PAL=[[p[1],round(p[5]+(p[2]-p[4])/R,3),round(p[5]+(p[3]-p[4])/R,3)] for p in PAL]
(AQ/"tempos.json").write_text(json.dumps({"palavras":PAL,"fim":ini[-1],"total":TOT},ensure_ascii=False))
print(len(PAL),"palavras; duração",TOT)
run=lambda *a:sp.run([str(x) for x in a],check=True)
HDR="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=1.12:saturation=1.04"
DRO="eq=contrast=1.04:saturation=1.2"
V={"rep":f"[0:v]setpts=(PTS-STARTPTS)/{R},fps=30,scale=1080:1920:flags=lanczos,{HDR}",
"v":"[0:v]fps=30,scale=1080:1920:flags=lanczos,eq=contrast=1.03:saturation=1.1",
"r":f"[0:v]fps=30,transpose=1,scale=1080:1920:flags=lanczos,{DRO}",
"h":f"[0:v]fps=30,{DRO},split[a][b];[a]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,gblur=sigma=14,scale=1080:1920,eq=brightness=-0.10[f];[b]scale=1080:-2:flags=lanczos,split[n][m];[m]hflip[e];[n][e]vstack[p];[f][p]overlay=0:(H-h)/2"}
def cena(k):
    f,s,d,t=CENAS[k];o=T/f"c{k}.mp4"
    if o.exists(): return  # cena pronta é reaproveitada; apague o .mp4 para refazer
    n=round((ini[k+1]-ini[k]+(X if k<len(CENAS)-1 else FIM+.1))*FPS)
    run("ffmpeg","-v","error","-y","-ss",s,"-i",W/f,"-an","-filter_complex",V[t]+",setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=6[o]","-map","[o]","-frames:v",n,"-c:v","libx264","-preset","veryfast","-threads","2","-crf","14",o)
def fala(k):
    a,b,c,t=FALA[k];g,n0,n1={"4033":(18,.2,.8),"4037":(18,.1,.65),"4051":(17,.15,.5),"4055":(12,.15,.95)}[a]
    # aprende o ruído do próprio local, remove, abaixa as pausas; depois recorta
    run("ffmpeg","-v","error","-y","-i",W/f"IMG_{a}","-map","0:a:0","-ac","1","-ar","48000","-af",
     f"volume={g}dB,alimiter=limit=.95:level=0,highpass=f=90:p=2,asendcmd=c='{n0} afftdn sn start; {n1} afftdn sn stop',afftdn=nr=22:nf=-45:gs=6,afftdn=nr=10:nf=-55:tn=1,agate=threshold=0.022:ratio=2.5:range=0.12:attack=8:release=220:knee=6,"
     f"atrim={b}:{c},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,areverse,afade=t=in:d=0.06,areverse,atempo={R},"
     f"equalizer=f=280:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=2,adelay={round(t*1000)}:all=1",T/f"f{k}.wav")
with ThreadPoolExecutor(3) as ex:
    a=ex.submit(run,"node",AQ/"render-legenda.js",T/"leg") if "--sem-legenda" not in sys.argv and (shutil.rmtree(T/"leg",ignore_errors=True) or 1) else None
    list(ex.map(cena,range(len(CENAS))));list(ex.map(fala,range(len(FALA))));a and a.result()
n=len(FALA);e=[x for k in range(n) for x in("-i",T/f"f{k}.wav")]
MIX="".join(f"[{k}:a]" for k in range(n))+f"amix=inputs={n}:normalize=0:duration=longest,acompressor=threshold=-20dB:ratio=2.5:attack=10:release=180,apad=whole_dur={TOT}"
run("ffmpeg","-v","error","-y",*e,"-filter_complex",MIX,T/"m0.wav")
r=sp.run(["ffmpeg","-hide_banner","-i",T/"m0.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
run("ffmpeg","-v","error","-y","-i",T/"m0.wav","-af",f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}","-ar","48000","-ac","2",T/"fala.wav")
nc=len(CENAS);F="";at="0:v"
for k in range(1,nc): F+=f"[{at}][{k}:v]xfade=transition=fade:duration={0.07 if CENAS[k-1][3]==CENAS[k][3]=="rep" else X}:offset={ini[k]:.4f}[x{k}];";at=f"x{k}"
F+=f"[{at}][{nc}:v]overlay=eof_action=repeat,format=yuv420p[v]"
run("ffmpeg","-v","error","-y",*[x for k in range(nc) for x in("-i",T/f"c{k}.mp4")],"-framerate",FPS,"-i",T/"leg/%04d.png","-i",T/"fala.wav","-filter_complex",F,"-map","[v]","-map",f"{nc+1}:a",
 "-c:v","libx264","-preset","medium","-crf","21","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",TOT,AQ/"video.mp4")
