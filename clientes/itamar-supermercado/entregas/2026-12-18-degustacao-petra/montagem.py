# Montagem "Degustação Petra" — a fala do Itamar comanda; cenas entram sincronizadas com as palavras.
# Uso: python3 montagem.py <pasta-dos-brutos>
import subprocess as sp, sys, os
B=sys.argv[1]; AQUI=os.path.dirname(os.path.abspath(__file__)); T=os.path.join(AQUI,'_tmp'); os.makedirs(T,exist_ok=True)
RAIZ=os.path.abspath(os.path.join(AQUI,'../../../..'))
src=lambda n: os.path.join(B,f'IMG_{n}.MOV')
# blocos de áudio (falas): (arquivo, início, fim)
AUDIO=[(7241,1.8,13.6),(7246,0.0,13.3),(7242,0.0,3.3),(7246,13.4,18.4)]
# cortes de imagem (arquivo, início, duração) — somam a duração de cada bloco de áudio
VIDEO=[
 (7241,1.8,4.6),   # Itamar: "Ê, você! Tô aqui no Itamar Supermercado, chega pra cá que hoje tem"
 (7239,0.0,2.3),   # "degustação da Petra" -> fardos e cooler
 (7244,0.0,1.6),   # "sem glúten, viu?" -> servindo no copo
 (7239,3.0,1.9),   # "nossa amiga vai apresentar pra você" -> promotora
 (7241,12.2,1.4),  # Itamar: "chega pra cá, vem!"
 (7246,0.0,6.3),   # promotora apresenta
 (7244,2.0,2.3),   # "super leve, sem glúten" -> cliente recebe
 (7246,8.6,4.7),   # "e o melhor: sexta-feira..."
 (7242,0.0,3.3),   # cliente: "tá aprovada"
 (7246,13.4,3.0),  # Itamar: "Ela fala baixinho, viu? Mas chega..."
 (7239,5.6,1.2),   # "que tem muita" -> cooler e fardos
 (7246,17.6,0.8),  # Itamar: "vem!"
]
VIN=2.0
def run(c): sp.run(c,check=True)
ff=['ffmpeg','-v','error','-y']
lst=open(f'{T}/v.txt','w')
for i,(n,s,d) in enumerate(VIDEO):
    o=f'{T}/v{i:02d}.mp4'
    run(ff+['-ss',str(s),'-t',str(d),'-i',src(n),'-an','-vf','scale=1080:1920,setsar=1,fps=30,format=yuv420p',
            '-c:v','libx264','-preset','veryfast','-crf','16',o]); lst.write(f"file '{o}'\n")
o=f'{T}/v99.mp4'
run(ff+['-loop','1','-t',str(VIN),'-i',os.path.join(AQUI,'vinheta-sem-arroba.png'),'-vf','scale=1080:1920,setsar=1,fps=30,format=yuv420p,fade=t=in:d=0.3',
        '-c:v','libx264','-preset','veryfast','-crf','16',o]); lst.write(f"file '{o}'\n"); lst.close()
alst=open(f'{T}/a.txt','w')
for i,(n,s,e) in enumerate(AUDIO):
    o=f'{T}/a{i}.wav'
    run(ff+['-ss',str(s),'-t',str(e-s),'-i',src(n),'-map','0:a:0','-ac','2','-ar','48000',
            '-af','afade=t=in:d=0.03,highpass=f=100,lowpass=f=9000,afftdn=nr=18:nf=-35:tn=1',o]); alst.write(f"file '{o}'\n")
o=f'{T}/a9.wav'; run(ff+['-f','lavfi','-t',str(VIN),'-i','anullsrc=r=48000:cl=stereo',o]); alst.write(f"file '{o}'\n"); alst.close()
tot=sum(e-s for _,s,e in AUDIO)+VIN
LYRIA=os.path.join(AQUI,'trilha-sextou-lyria.mp3')   # trilha gerada no Magnific (Lyria 3, 30 s)
if os.path.exists(LYRIA):
    # 30 s não cobrem o vídeo: emenda a trilha nela mesma (a partir de 6 s) com fusão de 2 s
    run(ff+['-i',LYRIA,'-ss','6','-i',LYRIA,'-filter_complex','[0:a][1:a]acrossfade=d=2:c1=tri:c2=tri,aresample=48000',
            '-t',str(tot),f'{T}/musica.wav'])
else:
    run(['python3',os.path.join(AQUI,'musica.py'),f'{T}/musica.wav',str(tot)])
# legenda pequena: branca, contorno fino vermelho do Itamar (#FF291E)
est=("FontName=Baloo 2 ExtraBold,FontSize=11,PrimaryColour=&H00FFFFFF,OutlineColour=&H001E29FF,"
     "BackColour=&H80000000,BorderStyle=1,Outline=1,Shadow=0.6,MarginV=55")
leg=os.path.join(AQUI,'legenda.srt'); fontes=os.path.join(RAIZ,'ferramentas/fontes/ttf')
F=(f"[0:v]subtitles='{leg}':fontsdir='{fontes}':force_style='{est}'[v];"
   "[1:a]loudnorm=I=-15:TP=-1.5:LRA=11,asplit[voz][sc];"
   f"[2:a]volume='0.55*(1-0.6*clip((t-11.4)/0.4,0,1)*clip((25.4-t)/0.4,0,1))':eval=frame,"   # fala da promotora (11,8–25,1 s): música mais baixa
   f"afade=t=out:st={tot-1.5}:d=1.5[mus];"
   "[mus][sc]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=400[musd];"
   "[voz][musd]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
run(ff+['-f','concat','-safe','0','-i',f'{T}/v.txt','-f','concat','-safe','0','-i',f'{T}/a.txt','-i',f'{T}/musica.wav',
        '-filter_complex',F,'-map','[v]','-map','[a]','-c:v','libx264','-preset','medium','-crf','20',
        '-c:a','aac','-b:a','192k','-movflags','+faststart',os.path.join(AQUI,'degustacao-petra.mp4')])
print('ok',tot)
