# Gera fundo.jpg (branco, ramos dourados, flocos) e ouro.jpg (textura do título). Tudo desenhado em código.
import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter
W,H,S=1080,1350,3; rng=np.random.default_rng(12); G=ImageFilter.GaussianBlur
yy,xx=np.mgrid[0:H,0:W]
b=np.array([247,246,244.])*np.ones((H,W,1)); r=np.hypot((xx-540)/760,(yy-640)/950)[...,None]
b-=np.clip(r-.45,0,1)*np.array([17,18,21]); b+=rng.normal(0,.9,(H,W,1))
bg=Image.fromarray(np.clip(b,0,255).astype('uint8')).convert('RGBA')
DK,MD,LT,HI=[np.array(c,float) for c in ((92,58,14),(176,125,42),(226,182,92),(255,238,190))]
def ouro(t):
    t=float(np.clip(t,0,1)); a=[DK,MD,LT,HI]; i=min(int(t*3),2); f=t*3-i
    return tuple(int(v) for v in a[i]*(1-f)+a[i+1]*f)+(255,)
def camada(): im=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); return im,ImageDraw.Draw(im)
def cola(im,dx,dy,bl,op,blur=0):
    global bg
    im=im.resize((W,H),Image.LANCZOS)
    if blur: im=im.filter(G(blur))
    a=im.getchannel('A')
    for d,o,q in ((bl,op,1),(bl*.25,op*.7,.35)):
        s=Image.new('RGBA',(W,H),(92,72,52,0)); m=Image.new('L',(W,H),0); m.paste(a,(int(dx*q),int(dy*q)))
        s.putalpha(m.filter(G(d)).point(lambda v:int(v*o))); bg=Image.alpha_composite(bg,s)
    bg=Image.alpha_composite(bg,im)
def agulha(d,x,y,an,l,w,lum):
    c,s=math.cos(an),math.sin(an); k=rng.normal(0,.07)*l
    pts=[(0,0),(l*.35,k*.4),(l*.75,k*.9),(l,k)]; ws=[w*.6,w,w*.72,.15*w]
    P=lambda u,v:((x+u*c-v*s)*S,(y+u*s+v*c)*S)
    up=[P(u,v-q/2) for (u,v),q in zip(pts,ws)]; mi=[P(u,v) for u,v in pts]; lo=[P(u,v+q/2) for (u,v),q in zip(pts,ws)]
    lado=.16 if c>0 else -.16
    d.polygon(up+mi[::-1],fill=ouro(lum+lado)); d.polygon(mi+lo[::-1],fill=ouro(lum-lado))
def ramo(d,x,y,an,L,nl,curv=0.,sub=True):
    n=int(L/3.1); px,py,a=x,y,an; pts=[]
    for i in range(n):
        pts.append((px,py,a)); px+=3.1*math.cos(a); py+=3.1*math.sin(a); a+=curv/n
    if sub:
        for t,sd in ((.24,1),(.36,-1),(.52,1),(.64,-1)):
            q=pts[int(t*n)]; ramo(d,q[0],q[1],q[2]+sd*rng.uniform(.65,.85),L*(.62-.35*t),nl*.85,-sd*.25,False)
    d.line([(p[0]*S,p[1]*S) for p in pts],fill=ouro(.22),width=int(3.6*S))
    d.line([((p[0]-.7)*S,(p[1]-.8)*S) for p in pts],fill=ouro(.55),width=int(1.2*S))
    for i,(qx,qy,qa) in enumerate(pts):
        t=i/n; l=nl*(1-.35*t)*min(1,.45+t*4)
        for sd in (1,-1):
            if rng.random()<.9:
                ab=rng.uniform(.5,.95)*(1-.45*t); an2=qa+sd*ab
                agulha(d,qx,qy,an2,l*rng.uniform(.75,1.1),rng.uniform(2.2,3.2),.46+.18*math.cos(an2+2.3)+rng.normal(0,.12))
def floco(d,cx,cy,r,ro):
    for k in range(6):
        a=ro+k*math.pi/3; e=lambda u,o=0:((cx+u*math.cos(a+o))*S,(cy+u*math.sin(a+o))*S)
        w=max(2,int(r*.085*S)); d.line([e(0),e(r)],fill=(255,255,255,255),width=w)
        for t in (.42,.68):
            bx,by=cx+r*t*math.cos(a),cy+r*t*math.sin(a)
            for sd in (1,-1):
                q=a+sd*math.pi/3.2; l=r*(.40-.25*t+.05)
                d.line([(bx*S,by*S),((bx+l*math.cos(q))*S,(by+l*math.sin(q))*S)],fill=(255,255,255,255),width=w)
im,d=camada()
for i in range(46):
    x=rng.choice([rng.uniform(8,170),rng.uniform(910,1072)]) if i<34 else rng.uniform(170,910)
    y=rng.uniform(20,1335) if i<34 else rng.choice([rng.uniform(15,170),rng.uniform(1215,1335)])
    if y>1200 and 320<x<770: continue
    floco(d,x,y,rng.choice([8,11,15,24,34],p=[.3,.27,.2,.15,.08]),rng.uniform(0,1))
cola(im,3,4,3.5,.38)
R_=lambda *a,**k:ramo(d,*a,**k)
im,d=camada()
R_(-40,345,-.15,105,40,.3); R_(300,-45,1.25,140,44,.35); R_(1115,1120,2.75,130,42,.3)
cola(im,6,9,8,.38,.5)
im,d=camada()
R_(-30,70,.25,215,50,.25); R_(560,-35,1.0,170,46,-.5); R_(1110,235,3.5,200,50,-.3); R_(1100,60,2.5,150,46,.2)
R_(-30,1165,.62,215,50,.3); R_(265,1385,-1.35,130,44,.3); R_(1110,1290,3.05,190,48,.25); R_(860,-30,1.95,150,46,-.2)
cola(im,9,13,11,.42)
# brilho suave de luz
a=np.asarray(bg.convert('RGB')).astype(float)
g=np.exp(-(((xx-60)/330)**2+((yy-1300)/260)**2))+np.exp(-(((xx-1000)/330)**2+((yy-60)/260)**2)); a=255-(255-a)*(1-g[...,None]*np.array([.30,.24,.10]))
Image.fromarray(np.clip(a,0,255).astype('uint8')).save('fundo.jpg',quality=95)
# textura dourada com glitter fino (escura o bastante para contraste AA)
n=rng.normal(0,1,(420,900)); o=np.array([124,87,26])+n[...,None]*9; k=rng.random((420,900))>.985; o[k]=[196,156,84]
Image.fromarray(np.clip(o,0,255).astype('uint8')).save('ouro.png')
