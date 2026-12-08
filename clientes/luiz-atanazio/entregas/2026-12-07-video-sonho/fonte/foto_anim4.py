import sys, math, subprocess, pickle, json, numpy as np
from PIL import Image
import lotanim2
src,out,T,mode,mp=sys.argv[1:6]; T=float(T)
im=Image.open(src).convert('RGB')
if mp=='rot12':   # foto de cima girada 90° (o terreno inteiro cabe no vertical)
    Hh=im.size[1]; im=im.transpose(Image.ROTATE_270)
    fn=lambda P:np.array([(Hh-1-y,x) for x,y in P],float); field=fn(lotanim2.g['contorno'])
else:
    Wp=pickle.load(open(mp,'rb')); fn=lambda P:Wp(P); field=Wp.field
W,H=im.size; OW,OH=1080,1920
CX,CY=fn([lotanim2.PIN12])[0]; N=int(T*30)
def ease(p): return 0.5-0.5*math.cos(math.pi*min(max(p,0),1))
def cam(e):
    if mode=='mapa':   return 1.0+0.12*e, 1100, 1850
    if mode=='mapa2':  return 1.32-0.32*e, 1100, 1850-100*e
    if mode=='cidade': return 1.15+0.03*e, CX, CY-60*e
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for f in range(N):
    t=f/30; e=ease(f/(N-1)); z,cx,cy=cam(e)
    wh=H/z; ww=wh*9/16
    if ww>W: ww=W/z; wh=ww*16/9
    s=ww/OW
    cx=min(max(cx,ww/2+1),W-ww/2-1); cy=min(max(cy,wh/2+1),H-wh/2-1); x0=cx-ww/2; y0=cy-wh/2
    fr=im.transform((OW,OH),Image.AFFINE,(s,0,x0,0,s,y0),resample=Image.BICUBIC).convert('RGBA')
    fr.alpha_composite(lotanim2.overlay((OW,OH),fn,field,lambda q:((q[0]-x0)/s,(q[1]-y0)/s),t))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
