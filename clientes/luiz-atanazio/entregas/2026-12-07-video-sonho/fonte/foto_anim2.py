# Anima foto aérea (movimento subpixel) + contorno da área do loteamento desenhando-se + pino com a logo.
import sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw
src,out,T,mode=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
im=Image.open(src).convert('RGB'); W,H=im.size; OW,OH=1080,1920; N=int(T*30)
pino=Image.open('ov/pino.png'); PW,PH=pino.size
CFG={ # polígono da área limpa (coordenadas da foto 4000x2250) e ponto do pino
 'abertura':dict(poly=[(825,1462),(2262,1145),(3475,1350),(2512,2225),(1075,1750)],pin=(2150,1330)),
 'cidade':  dict(poly=[(1700,905),(3100,1025),(2990,1925),(725,1490)],pin=(2400,1250)),
 'revela':  dict(poly=[(825,1462),(2262,1145),(3475,1350),(2512,2225),(1075,1750)],pin=(2150,1330)),
}[mode]
def ease(p): return 0.5-0.5*math.cos(math.pi*min(max(p,0),1))
def eout(p): p=min(max(p,0),1); return 1-(1-p)**3
def eback(p):
    p=min(max(p,0),1); c=1.7; return 1+(c+1)*(p-1)**3+c*(p-1)**2
def cam(e):
    if mode=='abertura': return 1.0+0.14*e, W*0.50, H*(0.5+0.04*e)
    if mode=='cidade':   return 1.15+0.03*e, W*0.62, H*(0.60-0.10*e)
    return 1.30-0.30*e, W*0.52, H*(0.56-0.06*e)
P=CFG['poly']+[CFG['poly'][0]]
seg=[math.dist(P[i],P[i+1]) for i in range(len(P)-1)]; L=sum(seg)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
SS=2
for f in range(N):
    t=f/30; e=ease(f/(N-1)); z,cx,cy=cam(e)
    wh=H/z; ww=wh*9/16; s=ww/OW
    cx=min(max(cx,ww/2+1),W-ww/2-1); cy=min(max(cy,wh/2+1),H-wh/2-1)
    x0=cx-ww/2; y0=cy-wh/2
    fr=im.transform((OW,OH),Image.AFFINE,(s,0,x0,0,s,y0),resample=Image.BICUBIC).convert('RGBA')
    toO=lambda q:((q[0]-x0)/s*SS,(q[1]-y0)/s*SS)
    ov=Image.new('RGBA',(OW*SS,OH*SS),(0,0,0,0)); d=ImageDraw.Draw(ov)
    fa=eout((t-1.6)/1.4)
    if fa>0: d.polygon([toO(q) for q in CFG['poly']],fill=(0xE0,0x7B,0x45,int(26*fa)))
    k=eout((t-0.5)/2.4)*L  # comprimento já desenhado
    pts=[toO(P[0])]; acc=0
    for i in range(len(seg)):
        if acc+seg[i]<=k: pts.append(toO(P[i+1])); acc+=seg[i]
        else:
            r=(k-acc)/seg[i]; q=(P[i][0]+(P[i+1][0]-P[i][0])*r,P[i][1]+(P[i+1][1]-P[i][1])*r); pts.append(toO(q)); break
    if k>0 and len(pts)>1:
        d.line(pts,fill=(0,0,0,70),width=16*SS,joint='curve')
        d.line(pts,fill=(255,255,255,240),width=7*SS,joint='curve')
        for q in pts[:-1]: d.ellipse([q[0]-5*SS,q[1]-5*SS,q[0]+5*SS,q[1]+5*SS],fill=(255,255,255,255))
    ov=ov.resize((OW,OH),Image.LANCZOS); fr.alpha_composite(ov)
    pa=(t-2.3)/0.7
    if pa>0:
        sc=1.0*max(eback(pa),0.01); pw,ph=int(PW*sc),int(PH*sc)
        if pw>2:
            pi=pino.resize((pw,ph),Image.LANCZOS)
            if pa<1: a=pi.split()[3].point(lambda v:int(v*min(1,pa*2))); pi.putalpha(a)
            ax,ay=(CFG['pin'][0]-x0)/s,(CFG['pin'][1]-y0)/s
            fr.alpha_composite(pi,(int(ax-pw/2),int(ay-ph*0.92)))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
