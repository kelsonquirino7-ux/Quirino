# Vídeo de base 1920x1080 24 fps, 20 s, SEM a estrela (ela se move na camada animacao.html): fundo limpo -> enfeites dos cantos
# entram (5 a 7,5 s) -> movimento dos cantos feito no Magnific (parte 2, em laço).
# Uso: python base-video.py enfeites.npz saida.mp4   (enfeites.npz sai de quadros.py)
import sys, subprocess, numpy as np
z=np.load(sys.argv[1]); fundo,tl,br,conf=(z[k].astype(np.float32) for k in ('fundo','tl','br','conf')); limpo=z['limpo'].astype(np.float32)
W,H,F=1920,1080,24
raw=subprocess.run(['ffmpeg','-v','error','-i','magnific-parte2.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); n=len(v); X=12; passo=n-X
# iguala a cor do fundo da parte 2 ao quadro original (a IA desvia um pouco o tom)
from PIL import Image
d=(fundo+tl+br+conf-v[0].astype(np.float32)); g=np.median(d.reshape(9,H//9,16,W//16,3).transpose(0,2,1,3,4).reshape(9,16,-1,3),2).clip(-12,12)
cor=np.stack([np.asarray(Image.fromarray(g[...,c].astype(np.float32),mode='F').resize((W,H),Image.BICUBIC)) for c in range(3)],-1)
rng=np.random.default_rng(1); grao=[rng.triangular(-1.6,0,1.6,(H,W,1)).astype(np.float32) for _ in range(8)]   # grão fino: evita faixas no degradê
from PIL import ImageDraw, ImageFilter
mk=Image.new('L',(W,H),0); dr=ImageDraw.Draw(mk); dr.polygon([(-99,-99),(450,-99),(450,300),(165,372),(140,500),(-99,560)],fill=255); dr.rectangle((1400,500,2100,1200),fill=255)
mk=np.asarray(mk.filter(ImageFilter.GaussianBlur(14)),np.float32)[...,None]/255      # só os cantos do vídeo do Magnific
def laco(i):                                   # parte 2 em laço, com fusão de 12 quadros na emenda
    j=i%passo; a=v[j].astype(np.float32)
    if i>=passo and j<X: k=(j+1)/(X+1); a=a*k+v[passo+j]*(1-k)
    return limpo+(a+cor-limpo)*mk
def desl(r,dx,dy):
    o=np.zeros_like(r); dx,dy=int(round(dx)),int(round(dy))
    o[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=r[max(-dy,0):H-max(dy,0),max(-dx,0):W-max(dx,0)]; return o
sai=lambda x:1-(1-min(1,max(0,x)))**3
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264rgb','-crf','4','-preset','ultrafast',sys.argv[2]],stdin=subprocess.PIPE)
T0=7.5
for i in range(20*F):
    t=i/F
    if t<T0+.6:
        q=limpo
        if t>4.8:
            a,b,c=sai((t-4.8)/2.2),sai((t-5.3)/2.2),sai((t-5.8)/1.7)
            q=limpo+desl(tl,-420*(1-a),-420*(1-a))+desl(br,440*(1-b),440*(1-b))
    if t>=T0:
        p=laco(i-int(T0*F)); k=min(1,(t-T0)/.6); q=p if k>=1 else q*(1-k)+p*k
    ff.stdin.write((q+grao[i%8]+.5).clip(0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
