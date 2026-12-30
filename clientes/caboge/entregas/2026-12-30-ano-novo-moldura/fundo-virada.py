# Gera fundo-virada.jpg (fogos, confetes, serpentinas e ramos pequenos). Tudo desenhado em código.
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
def confete(d,x,y,L,w,an,fase,curva):
    n=12; P=[]
    for i in range(n+1):
        u=(i/n-.5)*L; v=math.sin(i/n*math.pi)*curva
        P.append((x+u*math.cos(an)-v*math.sin(an),y+u*math.sin(an)+v*math.cos(an)))
    nx,ny=-math.sin(an+.5)*w/2,math.cos(an+.5)*w/2
    for i in range(n):
        (a,b_),(e,f)=P[i],P[i+1]
        d.polygon([((a-nx)*S,(b_-ny)*S),((e-nx)*S,(f-ny)*S),((e+nx)*S,(f+ny)*S),((a+nx)*S,(b_+ny)*S)],fill=ouro(.5+.42*math.sin(fase+i/n*4.2)))
def serpentina(d,x,y,an,L,amp,voltas,w):
    n=260; Q=[]
    for i in range(n+1):
        t=i/n; f=t*voltas*2*math.pi; u=t*L+amp*.55*math.sin(f); v=amp*(.55+.45*t)*math.cos(f)
        Q.append((x+u*math.cos(an)-v*math.sin(an),y+u*math.sin(an)+v*math.cos(an),f))
    for frente in (0,1):
        for i in range(n):
            a,b_,f=Q[i]; e,g_,_=Q[i+1]
            if (math.sin(f)>0)!=bool(frente): continue
            h=w/2
            ox,oy=h*math.cos(an+.62),h*math.sin(an+.62); d.polygon([((a-ox)*S,(b_-oy)*S),((e-ox)*S,(g_-oy)*S),((e+ox)*S,(g_+oy)*S),((a+ox)*S,(b_+oy)*S)],fill=ouro((.62+.3*math.cos(f*1.0)) if frente else .26+.1*math.cos(f)))
def fogos(d,cx,cy,r,n):
    for i in range(n):
        a=i/n*2*math.pi+rng.normal(0,.03); l=r*(1 if i%2 else .72)*rng.uniform(.9,1.06); r0=r*.16
        m=26
        for q in range(m):
            t=q/m; u=r0+(l-r0)*t; g_=.10*r*t*t
            x,y=cx+u*math.cos(a),cy+u*math.sin(a)+g_; e=.5+1.15*t
            d.ellipse([(x-e)*S,(y-e)*S,(x+e)*S,(y+e)*S],fill=ouro(.22+.35*t)[:3]+(int(90+150*t),))
        x,y=cx+l*math.cos(a),cy+l*math.sin(a)+.10*r; e=2.7 if i%2 else 2
        d.ellipse([(x-e)*S,(y-e)*S,(x+e)*S,(y+e)*S],fill=ouro(.55))
        if i%2==0:
            x,y=cx+l*1.22*math.cos(a),cy+l*1.22*math.sin(a)+.13*r; d.ellipse([(x-1.3)*S,(y-1.3)*S,(x+1.3)*S,(y+1.3)*S],fill=ouro(.4))
im,d=camada()
fogos(d,150,140,118,30); fogos(d,372,62,58,20); fogos(d,1000,1128,58,22)
cola(im,1,2,2,.18)
R_=lambda *a,**k:ramo(d,*a,**k)
im,d=camada()                                              # ramos menores, só de apoio
R_(-18,322,.05,92,30,.3); R_(640,-22,1.25,92,30,.3); R_(1100,262,2.85,96,30,-.3); R_(-15,1118,-.35,70,26,.3)
R_(1100,1262,3.35,120,32,.25); R_(1010,1372,-2.0,110,32,.25); R_(238,1368,-1.15,78,28,.3)
cola(im,6,9,8,.36)
im,d=camada()
serpentina(d,1050,330,1.75,190,13,5,10); serpentina(d,26,640,1.4,170,12,4.5,10); serpentina(d,790,1330,-.35,170,12,4.5,10)
cola(im,5,8,6,.34)
im,d=camada()
zonas=[(20,60,370,470,9),(20,130,480,1010,13),(955,1062,400,1000,14),(470,840,14,165,13),(200,350,1175,1335,8),(730,900,1170,1335,10),(230,460,130,190,3),(950,1060,1015,1050,3)]
for x0,x1,y0,y1,n in zonas:
    for _ in range(n): confete(d,rng.uniform(x0,x1),rng.uniform(y0,y1),rng.uniform(9,22),rng.uniform(5,10),rng.uniform(0,6.28),rng.uniform(0,6.28),rng.uniform(-6,6))
cola(im,4,6,4,.36)
im,d=camada()                                              # confetes em primeiro plano, fora de foco
for x,y in ((30,455),(1050,705),(700,40),(880,1300)): confete(d,x,y,38,15,rng.uniform(0,3),rng.uniform(0,6),8)
cola(im,8,12,9,.25,2.6)
# brilho suave de luz
a=np.asarray(bg.convert('RGB')).astype(float)
g=np.exp(-(((xx-60)/330)**2+((yy-1300)/260)**2))+np.exp(-(((xx-1000)/330)**2+((yy-60)/260)**2)); a=255-(255-a)*(1-g[...,None]*np.array([.30,.24,.10]))
Image.fromarray(np.clip(a,0,255).astype('uint8')).save('fundo-virada.jpg',quality=95)
