# Vídeo de base 1920x1080 24 fps, 20 s: estrela sozinha -> enfeites entram (5 a 7,5 s) -> movimento do Magnific (parte 2, em laço).
# Uso: python base-video.py enfeites.npz saida.mp4   (enfeites.npz sai de quadros.py)
import sys, subprocess, numpy as np
z=np.load(sys.argv[1]); fundo,tl,br,conf=(z[k].astype(np.float32) for k in ('fundo','tl','br','conf'))
W,H,F=1920,1080,24
raw=subprocess.run(['ffmpeg','-v','error','-i','magnific-parte2.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout
v=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3); n=len(v); X=12; passo=n-X
def laco(i):                                   # parte 2 em laço, com fusão de 12 quadros na emenda
    j=i%passo; a=v[j].astype(np.float32)
    if i>=passo and j<X: k=(j+1)/(X+1); a=a*k+v[passo+j]*(1-k)
    return a
def desl(r,dx,dy):
    o=np.zeros_like(r); dx,dy=int(round(dx)),int(round(dy))
    o[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=r[max(-dy,0):H-max(dy,0),max(-dx,0):W-max(dx,0)]; return o
sai=lambda x:1-(1-min(1,max(0,x)))**3
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-c:v','libx264','-crf','10','-preset','veryfast','-pix_fmt','yuv444p',sys.argv[2]],stdin=subprocess.PIPE)
T0=7.5
for i in range(20*F):
    t=i/F
    if t<T0+.6:
        q=fundo
        if t>4.8:
            a,b,c=sai((t-4.8)/2.2),sai((t-5.3)/2.2),sai((t-5.8)/1.7)
            q=fundo+desl(tl,-420*(1-a),-420*(1-a))+desl(br,440*(1-b),440*(1-b))+desl(conf,0,-90*(1-c))*c
    if t>=T0:
        p=laco(i-int(T0*F)); k=min(1,(t-T0)/.6); q=p if k>=1 else q*(1-k)+p*k
    ff.stdin.write(q.clip(0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
