#!/usr/bin/env python3
"""Remonta o vídeo: python3 montagem.py <pasta com os brutos> <pasta temporária>
Brutos sem extensão (IMG_4033, DJI_0333...). Tempo de cada palavra em transcricao/."""
import json,subprocess as sp,sys,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
AQ=Path(__file__).resolve().parent;W=Path(sys.argv[1]).resolve();T=Path(sys.argv[2]);T.mkdir(parents=True,exist_ok=True);T=T.resolve()
R=1.0       # ritmo da fala (1 = original; esticar a voz distorce)
FPS=30;X=0.5  # dissolvência entre cenas
# cena: (arquivo, início no bruto, duração em s no vídeo, tipo)  rep=repórter  v=vertical inteiro  h=horizontal em cima + o mesmo espelhado embaixo, tela cheia  r=drone de cima girado
# tomadas da repórter: (arquivo, de, até, onde a voz começa). O áudio de cada uma toca INTEIRO, sem cortes no meio.
TOM=[("4033",.55,5.10,.90),("4037",.45,8.55,.75),("4051",.25,7.60,.56),("4055",.75,7.50,1.10)]
# cenas por cima da fala: (tomada, segundo do bruto da repórter em que entra, imagem ou None = repórter, início da imagem, tipo)
MAPA=[(0,.55,None,0,"rep"),(1,.45,"DJI_0333",4,"h"),(1,4.02,None,0,"rep"),(1,5.70,"IMG_3668",.2,"v"),
(2,.25,"DJI_0344",.3,"h"),(2,2.42,"OBRA",0,"obra"),(3,.75,None,0,"rep"),(3,2.60,"DJI_0334",10,"h"),(3,5.50,None,0,"rep")]
FIM=4.6
q=lambda t:round(t*FPS)/FPS
T0=[0]
for a,b,c,_ in TOM: T0.append(q(T0[-1]+(c-b)/R))
pos=lambda k,src:T0[k]+(src-TOM[k][1])/R
ini=[q(pos(m[0],m[1])) for m in MAPA]+[T0[-1]];TOT=q(T0[-1]+FIM)
CENAS=[(f or f"IMG_{TOM[k][0]}",ss if f else TOM[k][1]+(ini[n]-T0[k])*R,0,t) for n,(k,src,f,ss,t) in enumerate(MAPA)]
PAL=[[w["word"].strip(),round(pos(k,max(w["start"],v)),3),round(pos(k,w["end"]),3)] for k,(a,b,c,v) in enumerate(TOM)
     for g in json.load(open(AQ/f"transcricao/IMG_{a}.json"))["segments"] for w in g["words"]]
(AQ/"tempos.json").write_text(json.dumps({"palavras":PAL,"fim":ini[-1],"total":TOT,"aviso":[ini[5],ini[6]]},ensure_ascii=False))
print(len(PAL),"palavras; duração",TOT)
run=lambda *a:sp.run([str(x) for x in a],check=True)
HDR="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=gamma=1.12:saturation=1.04"
DRO="eq=contrast=1.04:saturation=1.2"
V={"obra":"[0:v]fps=30,eq=contrast=1.04:saturation=1.12",  # feito por obra/obra.py sobre o DJI_0335
"rep":f"[0:v]setpts=(PTS-STARTPTS)/{R},fps=30,scale=1080:1920:flags=lanczos,{HDR}",
"v":"[0:v]fps=30,scale=1080:1920:flags=lanczos,eq=contrast=1.03:saturation=1.1",
"r":f"[0:v]fps=30,transpose=1,scale=1080:1920:flags=lanczos,{DRO}",
"h":f"[0:v]fps=30,{DRO},scale=-2:960:flags=lanczos,crop=1080:960:CX:0,split[n][m];[m]hflip[e];[n][e]vstack"}
CX={"DJI_0333":260,"DJI_0344":300,"DJI_0334":400}  # recorte lateral do drone (0 a 627)
def cena(k):
    f,s,d,t=CENAS[k];bruto=AQ/"obra/obra-ilustrativa.mp4" if f=="OBRA" else W/f;o=T/f"c{k}.mp4"
    if o.exists(): return  # cena pronta é reaproveitada; use outra pasta temporária para refazer
    n=round((ini[k+1]-ini[k]+(X if k<len(CENAS)-1 else FIM+.1))*FPS)
    run("ffmpeg","-v","error","-y","-ss",s,"-i",bruto,"-an","-filter_complex",V[t].replace("CX",str(CX.get(f,313)))+",setsar=1,format=yuv420p,tpad=stop_mode=clone:stop_duration=8[o]","-map","[o]","-frames:v",n,"-c:v","libx264","-preset","veryfast","-threads","2","-crf","14",o)
def fala(k):
    a,b,c,_=TOM[k];t=T0[k];g,n0,n1={"4033":(18,.2,.8),"4037":(18,.1,.65),"4051":(17,.15,.5),"4055":(12,.15,.95)}[a]
    # aprende o ruído do próprio local, remove; sem gate, para não comer final de palavra
    run("ffmpeg","-v","error","-y","-i",W/f"IMG_{a}","-map","0:a:0","-ar","48000","-af",
     # só o canal direito: somar os dois microfones do iPhone cancela agudos e distorce a voz
     f"pan=mono|c0=c1,volume={g-3}dB,highpass=f=90:p=2,asendcmd=c='{n0} afftdn sn start; {n1} afftdn sn stop',afftdn=nr=12:nf=-48:gs=10,"
     f"atrim={b}:{c},asetpts=PTS-STARTPTS,afade=t=in:d=0.12,areverse,afade=t=in:d=0.15,areverse,"
     f"adelay={round(t*1000)}:all=1",T/f"f{k}.wav")
with ThreadPoolExecutor(3) as ex:
    a=ex.submit(run,"node",AQ/"render-legenda.js",T/"leg") if "--sem-legenda" not in sys.argv and (shutil.rmtree(T/"leg",ignore_errors=True) or 1) else None
    list(ex.map(cena,range(len(CENAS))));list(ex.map(fala,range(len(TOM))));a and a.result()
n=len(TOM);e=[x for k in range(n) for x in("-i",T/f"f{k}.wav")]
MIX="".join(f"[{k}:a]" for k in range(n))+f"amix=inputs={n}:normalize=0:duration=longest,acompressor=threshold=-18dB:ratio=1.8:attack=20:release=250,apad=whole_dur={TOT}"
run("ffmpeg","-v","error","-y",*e,"-filter_complex",MIX,T/"m0.wav")
r=sp.run(["ffmpeg","-hide_banner","-i",T/"m0.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
run("ffmpeg","-v","error","-y","-i",T/"m0.wav","-af",f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}","-ar","48000","-ac","2",T/"fala.wav")
# trilha (Magnific): música com dois compassos repetidos para o acorde final cair na tela do logo; pássaros sem o zumbido grave.
# bem baixa durante a fala, sobe devagar quando ela termina
fv=ini[-1]-.25;sobe=lambda a,b:f"volume='pow(10,({a}+{b-a}*clip((t-{fv:.2f})/1.2,0,1))/20)':eval=frame"
run("ffmpeg","-v","error","-y","-i",T/"fala.wav","-i",AQ/"trilha/musica.mp3","-i",AQ/"trilha/passaros.mp3","-filter_complex",
 "[1:a]aresample=48000,asplit=3[a][b][c];[a]atrim=0:13.25,asetpts=PTS-STARTPTS[a1];[b]atrim=9.57:15.04,asetpts=PTS-STARTPTS[b1];[c]atrim=11.38,asetpts=PTS-STARTPTS[c1];"
 f"[a1][b1]acrossfade=d=0.06:c1=qsin:c2=qsin[ab];[ab][c1]acrossfade=d=0.06:c1=qsin:c2=qsin,{sobe(-20,-10)},afade=t=in:d=1.2[mu];"
 f"[2:a]aresample=48000,highpass=f=2500:p=2,highpass=f=2500:p=2,adelay=900:all=1,{sobe(9,14)}[pa];"
 f"[mu][pa]amix=inputs=2:normalize=0:duration=longest,atrim=0:{TOT},afade=t=out:st={TOT-1.6:.2f}:d=1.6,asplit[t1][t2];"
 "[0:a][t1]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=0[o]","-map","[o]","-ar","48000",T/"final.wav","-map","[t2]","-ar","48000",T/"trilha.wav")
if "--so-audio" in sys.argv:  # troca só o som do video.mp4 já montado
    run("ffmpeg","-v","error","-y","-i",AQ/"video.mp4","-i",T/"final.wav","-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",TOT,T/"novo.mp4")
    shutil.copy(T/"novo.mp4",AQ/"video.mp4");sys.exit()
nc=len(CENAS);F="";at="0:v"
for k in range(1,nc): F+=f"[{at}][{k}:v]xfade=transition=fade:duration={0.07 if CENAS[k-1][3]==CENAS[k][3]=="rep" else X}:offset={ini[k]:.4f}[x{k}];";at=f"x{k}"
F+=f"[{at}][{nc}:v]overlay=eof_action=repeat,format=yuv420p[v]"
run("ffmpeg","-v","error","-y",*[x for k in range(nc) for x in("-i",T/f"c{k}.mp4")],"-framerate",FPS,"-i",T/"leg/%04d.png","-i",T/"final.wav","-filter_complex",F,"-map","[v]","-map",f"{nc+1}:a",
 "-c:v","libx264","-preset","medium","-crf","21","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-c:a","aac","-b:a","192k","-movflags","+faststart","-t",TOT,AQ/"video.mp4")
