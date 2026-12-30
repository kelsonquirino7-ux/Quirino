# Gera fundo-story-alinhado.jpg: galhos finos, pinhas em 3D e flocos. Tudo desenhado em código.
import numpy as np, math
from PIL import Image,ImageDraw,ImageFilter
W,H,S=1080,1920,3; rng=np.random.default_rng(21); G=ImageFilter.GaussianBlur
yy,xx=np.mgrid[0:H,0:W]
b=np.array([247,246,244.])*np.ones((H,W,1)); r=np.hypot((xx-540)/760,(yy-920)/1330)[...,None]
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
    n=int(L/3.7); px,py,a=x,y,an; pts=[]
    for i in range(n):
        pts.append((px,py,a)); px+=3.7*math.cos(a); py+=3.7*math.sin(a); a+=curv/n
    if sub:
        for t,sd in ((.28,1),(.46,-1),(.62,1)):
            q=pts[int(t*n)]; ramo(d,q[0],q[1],q[2]+sd*rng.uniform(.65,.85),L*(.62-.35*t),nl*.85,-sd*.25,False)
    d.line([(p[0]*S,p[1]*S) for p in pts],fill=ouro(.22),width=int(2.3*S))
    d.line([((p[0]-.7)*S,(p[1]-.8)*S) for p in pts],fill=ouro(.55),width=int(.8*S))
    for i,(qx,qy,qa) in enumerate(pts):
        t=i/n; l=nl*(1-.35*t)*min(1,.45+t*4)
        for sd in (1,-1):
            if rng.random()<.9:
                ab=rng.uniform(.5,.95)*(1-.45*t); an2=qa+sd*ab
                agulha(d,qx,qy,an2,l*rng.uniform(.75,1.1),rng.uniform(1.25,1.85),.46+.18*math.cos(an2+2.3)+rng.normal(0,.12))
def pinha(d,cx,cy,an,L,Wd,vira=.38,giro=0.):
    # escamas em espiral (137,5 graus) sobre um ovoide 3D, com luz e profundidade
    N=74; luz=np.array([-.45,-.62,.64]); luz/=np.linalg.norm(luz)
    ex=np.array([math.cos(an)*math.cos(vira),math.sin(an)*math.cos(vira),math.sin(vira)])   # eixo base->ponta
    e1=np.array([-math.sin(an),math.cos(an),0.]); e2=np.cross(ex,e1); c0=np.array([cx,cy,0.]); fig=[]
    perf=lambda h:Wd/2*(math.sin(math.pi*min(1,.24+.66*h))**.7)*.52
    for q in range(26):                                     # miolo escuro
        h=q/25; r=perf(h)*1.02; p=c0+ex*L*(h-.5)*.9
        fig.append((p[2]-Wd*.3,[p[:2]+r*np.array([math.cos(a),math.sin(a)]) for a in np.linspace(0,6.28,24)],ouro(.0)))
    for i in range(N):
        h=(i/(N-1))**.92; f=i*2.39996+giro; rad=e1*math.cos(f)+e2*math.sin(f); tg=np.cross(ex,rad)
        be=.02+1.15*h**1.7; r=perf(h); le=Wd*.34*(1-.40*h)*(.72+.28*min(1,h*7)); w=Wd*.135*(1-.40*h)
        o=c0+ex*L*(h-.5)*.92+rad*r*.55; m=7; A=[];B=[];C=[]
        for s in range(m+1):
            u=s/m; b2=be+.55*u*u; dr=rad*math.cos(b2)+ex*math.sin(b2)
            lar=w*(.42+.75*u if u<.7 else (.945)*math.sqrt(max(0,1-((u-.7)/.33)**2))+.02)
            p=o+dr*le*u*1.12; A.append(p+tg*lar); B.append(p-tg*lar); C.append(p+dr*0+np.cross(tg,dr)*(-w*.10))
        for s in range(m):
            u=(s+.5)/m; dr=rad*math.cos(be+.5*u*u)+ex*math.sin(be+.5*u*u); nn=np.cross(tg,dr); nn=nn if nn[2]>0 else -nn
            for (P,Q,sg) in ((A,C,1),(C,B,-1)):
                n2=nn+tg*.38*sg; n2/=np.linalg.norm(n2); lam=max(0,float(n2@luz))
                lum=(.05+.80*lam)*(.06+.98*u**1.5)+.03
                if s==m-1: lum+=.24
                z=(P[s][2]+Q[s+1][2])/2
                fig.append((z+u*1.5,[P[s][:2],P[s+1][:2],Q[s+1][:2],Q[s][:2]],ouro(lum)))
        # borda grossa da escama
        for P in (A,B): fig.append(((P[m-1][2]+P[m][2])/2+2,[P[m-2][:2],P[m-1][:2],P[m][:2],P[m][:2]+np.array([.5,.7]),P[m-1][:2]+np.array([.6,.9])],ouro(.62+.2*rng.random() if rad[2]>-.2 else .2)))
    for z,p,c in sorted(fig,key=lambda v:v[0]): d.polygon([(float(a)*S,float(b_)*S) for a,b_ in p],fill=c)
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
P_=[]
for i in range(400):                                       # flocos nas bordas, sem encostar uns nos outros
    x,y,r=rng.uniform(12,1068),rng.uniform(20,1900),rng.choice([8,11,15,24,33],p=[.3,.28,.2,.14,.08])
    if len(P_)>=52: break
    if 78<x<1002 and 262<y<1650: continue
    if min(y,1920-y)<150 and 215<x<865 and not 490<x<590: continue          # sem flocos sob pinhas e galhos
    if min(y,1920-y)<255 and (x<235 or x>845): continue
    if all(math.hypot(x-a,y-b_)>r+c+22 for a,b_,c in P_): P_.append((x,y,r)); floco(d,x,y,r,rng.uniform(0,1))
cola(im,3,4,3.5,.38)
R_=lambda *a,**k:ramo(d,*a,**k)
im,d=camada()                                              # galhos finos, em pares equilibrados
R_(-30,95,.27,225,50,.2); R_(1110,95,math.pi-.27,225,50,-.2)
R_(448,-38,1.75,150,42,.3); R_(632,-38,math.pi-1.75,150,42,-.3)
R_(-35,1845,-.27,235,50,-.2); R_(1115,1845,math.pi+.27,235,50,.2)
R_(448,1958,-1.75,150,42,-.3); R_(632,1958,math.pi+1.75,150,42,.3)
cola(im,7,10,9,.36)
im,d=camada()
pinha(d,300,52,1.72,146,122,giro=.4); pinha(d,780,52,math.pi-1.72,146,122,giro=2.6)
pinha(d,300,1868,-1.72,146,122,giro=3.3); pinha(d,780,1868,math.pi+1.72,146,122,giro=1.1)
cola(im,8,12,9,.46)
# brilho suave de luz
a=np.asarray(bg.convert('RGB')).astype(float)
g=np.exp(-(((xx-60)/330)**2+((yy-1860)/260)**2))+np.exp(-(((xx-1000)/330)**2+((yy-60)/260)**2)); a=255-(255-a)*(1-g[...,None]*np.array([.30,.24,.10]))
Image.fromarray(np.clip(a,0,255).astype('uint8')).save('fundo-story-alinhado.jpg',quality=95)
