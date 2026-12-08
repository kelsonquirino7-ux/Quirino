# Desenho dos lotes: mapa fn (foto12 -> imagem) + recorte pelo polígono do terreno (nada passa da cerca/estrada).
import json, math, numpy as np
from PIL import Image, ImageDraw, ImageChops
g=json.load(open('ov/lotes12.json'))
pino=Image.open('ov/pino.png'); PW,PH=pino.size
PCACHE={}
PIN12=(1781,1204); PINSC=2.2  # pino no centro do terreno (centroide do contorno)
def eout(p): p=min(max(p,0),1); return 1-(1-p)**3
def eback(p): p=min(max(p,0),1); c=1.7; return 1+(c+1)*(p-1)**3+c*(p-1)**2
def dense(a,b,n=16): return [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)]
def sub(P,k):
    out=[P[0]]; acc=0
    for i in range(len(P)-1):
        s=math.dist(P[i],P[i+1])
        if acc+s<=k: out.append(P[i+1]); acc+=s
        else:
            r=(k-acc)/s; out.append((P[i][0]+(P[i+1][0]-P[i][0])*r,P[i][1]+(P[i+1][1]-P[i][1])*r)); break
    return out
def dashes(a,b,k,dl=46,gl=30):
    L=math.dist(a,b); u=((b[0]-a[0])/L,(b[1]-a[1])/L); s=0; out=[]
    while s<min(k,L):
        e=min(s+dl,k,L); out.append(((a[0]+u[0]*s,a[1]+u[1]*s),(a[0]+u[0]*e,a[1]+u[1]*e))); s+=dl+gl
    return out
LOTS=[[L[i],L[i+1]] for L in g['linhas'] for i in range(len(L)-1)]+g['divisas']
C=g['contorno']+[g['contorno'][0]]; CL=sum(math.dist(C[i],C[i+1]) for i in range(len(C)-1))
def overlay(size,fn,field,toO,t,SS=2,done=False):
    """fn: foto12->imagem (lista de pts); field: polígono do terreno na imagem; toO: imagem->saída"""
    if done: t=99
    W,Hh=size; ov=Image.new('RGBA',(W*SS,Hh*SS),(0,0,0,0)); d=ImageDraw.Draw(ov)
    T=lambda pts:[(x*SS,y*SS) for x,y in (toO(q) for q in fn(pts))]
    fa=eout((t-2.2)/0.8)
    if fa>0:
        R=g['rua']; d.polygon(T(sum([dense(R[i],R[(i+1)%len(R)],8) for i in range(len(R))],[])),fill=(0x1F,0x5E,0x3B,int(95*fa)))
    for i,(a,b) in enumerate(LOTS):
        k=eout((t-1.4-0.02*i)/1.3)*math.dist(a,b)
        segs=[T(dense(p,q,4)) for p,q in dashes(a,b,k)]
        for s in segs: d.line(s,fill=(0,0,0,80),width=9*SS)
        for s in segs: d.line(s,fill=(255,255,255,235),width=4*SS)
    mk=Image.new('L',ov.size,0); ImageDraw.Draw(mk).polygon([(x*SS,y*SS) for x,y in (toO(q) for q in field)],fill=255)
    ov.putalpha(ImageChops.multiply(ov.split()[3],mk)); d=ImageDraw.Draw(ov)
    k=eout((t-0.3)/1.9)*CL
    if k>0:
        P=sub(C,k); pts=T(sum([dense(P[i],P[i+1],12)[:-1] for i in range(len(P)-1)],[])+[P[-1]])
        d.line(pts,fill=(0,0,0,80),width=14*SS,joint='curve'); d.line(pts,fill=(255,255,255,250),width=7*SS,joint='curve')
    ov=ov.resize(size,Image.LANCZOS)
    pa=(t-2.6)/0.7
    if pa>0:
        sc=PINSC*max(eback(pa),0.01); pw,ph=int(PW*sc),int(PH*sc)
        if pw>2:
            pi=PCACHE.get(pw) or PCACHE.setdefault(pw,pino.resize((pw,ph),Image.LANCZOS))
            if pa<1: pi=pi.copy(); pi.putalpha(pi.split()[3].point(lambda v:int(v*min(1,pa*2))))
            ax,ay=toO(fn([PIN12])[0]); dx,dy=ax-pw/2,ay-ph*0.42   # cabeça do pino no centro do terreno
            # posição subpixel (sem arredondar) para o pino acompanhar a câmera sem tremer
            ov.alpha_composite(pi.transform(size,Image.AFFINE,(1,0,-dx,0,1,-dy),resample=Image.BICUBIC))
    return ov
