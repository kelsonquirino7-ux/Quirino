# Gera fundo-discreto.jpg (ramos pequenos, estrelas e poucos confetes). Tudo desenhado em código.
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
def estrela(d,cx,cy,r,ro):
    P=[(cx+(r if i%2==0 else r*.42)*math.cos(ro+i*math.pi/5),cy+(r if i%2==0 else r*.42)*math.sin(ro+i*math.pi/5)) for i in range(10)]
    for i in range(10):
        a,b_=P[i],P[(i+1)%10]; m=math.atan2((a[1]+b_[1])/2-cy,(a[0]+b_[0])/2-cx)
        d.polygon([(cx*S,cy*S),(a[0]*S,a[1]*S),(b_[0]*S,b_[1]*S)],fill=ouro(.5+.2*math.cos(m+2.3)+(.17 if i%2 else -.17)))
R_=lambda *a,**k:ramo(d,*a,**k)
im,d=camada()                                              # ramos menores, só de apoio
R_(-22,48,.28,150,34,.3); R_(196,-24,1.35,92,30,.3); R_(640,-22,1.25,92,30,.3); R_(838,-26,1.9,100,30,-.3)
R_(1100,250,2.9,104,30,-.3); R_(-18,322,.05,88,28,.3); R_(-20,1130,.1,96,30,.3); R_(238,1368,-1.15,84,28,.3)
R_(1100,1250,3.3,124,32,.25); R_(1010,1372,-2.0,110,32,.25)
cola(im,6,9,8,.36)
im,d=camada()
for x,y,r,o in ((62,404,13,.2),(1034,356,15,.5),(700,92,12,.3),(262,86,13,.7),(1046,1120,14,.1),(890,1296,15,.6),(306,1300,12,.4),(38,1040,12,.8)): estrela(d,x,y,r,o)
cola(im,4,6,5,.36)
im,d=camada()
zonas=[(24,60,470,990,6),(1010,1056,430,1000,6),(380,820,20,130,5),(760,960,1190,1330,3),(210,340,1190,1290,2)]
for x0,x1,y0,y1,n in zonas:
    for _ in range(n): confete(d,rng.uniform(x0,x1),rng.uniform(y0,y1),rng.uniform(9,22),rng.uniform(5,10),rng.uniform(0,6.28),rng.uniform(0,6.28),rng.uniform(-6,6))
cola(im,4,6,4,.36)
# brilho suave de luz
a=np.asarray(bg.convert('RGB')).astype(float)
g=np.exp(-(((xx-60)/330)**2+((yy-1300)/260)**2))+np.exp(-(((xx-1000)/330)**2+((yy-60)/260)**2)); a=255-(255-a)*(1-g[...,None]*np.array([.30,.24,.10]))
Image.fromarray(np.clip(a,0,255).astype('uint8')).save('fundo-discreto.jpg',quality=95)
