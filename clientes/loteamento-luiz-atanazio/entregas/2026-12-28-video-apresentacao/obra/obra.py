#!/usr/bin/env python3
"""Casas sendo construídas nos 25 lotes reais, sobre o vídeo aéreo DJI_0335.
Uso: python3 obra.py <DJI_0335> <saida.mp4> [--quadro t saida.png]
Os cantos dos lotes foram marcados nos marcos brancos visíveis no vídeo (quadro em 3 s, girado) e conferem com
identidade/planta-lotes-card.png: lotes 1-9 junto à estrada, 10-17 no meio, 18-25 à esquerda, uma rua só."""
import cv2,numpy as np,subprocess as sp,sys,multiprocessing as mp
from pathlib import Path
AQ=Path(__file__).resolve().parent
W,H,FPS,DUR,SS=1080,1920,30,5.8,3
c=lambda L:[((x/2.5+40)*1.5,(y/2.5+260)*1.5) for x,y in L]
ESQ=c([(135,250),(129,412),(120,612),(112,812),(104,1015),(95,1217),(85,1413),(78,1590),(70,1770)])
RE=c([(533,226),(520,417),(510,610),(497,802),(483,995),(473,1187),(463,1377),(455,1551),(441,1722)])
RD=c([(645,228),(635,419),(624,611),(612,800),(601,988),(590,1180),(580,1368),(571,1539),(561,1710)])
MEIO=c([(1060,98),(1048,244),(1034,427),(1019,608),(1003,790),(987,967),(971,1146),(953,1329),(937,1491),(921,1658)])
EST=c([(1474,85),(1458,245),(1441,420),(1425,595),(1408,768),(1387,940),(1368,1114),(1348,1289),(1333,1444),(1320,1600)])
lotes=[]  # (número, quad TL TR BR BL, frente: 1 direita, 0 esquerda)
for i in range(9): lotes.append((9-i,[MEIO[i],EST[i],EST[i+1],MEIO[i+1]],1))
for i in range(8): lotes.append((17-i,[RD[i],MEIO[i+1],MEIO[i+2],RD[i+1]],0))
for i in range(8): lotes.append((25-i,[ESQ[i],RE[i],RE[i+1],ESQ[i+1]],1))
assert sorted(l[0] for l in lotes)==list(range(1,26))
# casas recortadas da imagem gerada
G=cv2.imread(str(AQ/"casas-magnific.jpg")).astype(np.float32)
k=lambda x,y:(x/3.07+136,y/3.07+608)
ye=[38,443,855,1275,1695];C1l=[175,160,143,125,108];C1r=[768,755,745,738,727];C2l=[908,900,893,885,877];C2r=[1452,1449,1446,1443,1440]
SPR=[]
for l,r in((C1l,C1r),(C2l,C2r)):
    for i in range(4):
        q=np.float32([k(l[i]+14,ye[i]+24),k(r[i]-12,ye[i]+24),k(r[i+1]-14,ye[i+1]-6),k(l[i+1]+16,ye[i+1]-6)])
        SPR.append(cv2.warpPerspective(G,cv2.getPerspectiveTransform(q,np.float32([[0,0],[300,0],[300,200],[0,200]])),(300,200),flags=cv2.INTER_CUBIC))
ARV=[]  # copas de árvore da própria foto aérea
for x,y,q in((427,377,58),(767,141,56),(817,494,36),(1009,471,68)):
    a=G[y-q:y+q,x-q:x+q].copy();g=a[...,1]-(a[...,2]*.5+a[...,0]*.5);yq,xq=np.mgrid[-q:q,-q:q]/q
    ang=np.arctan2(yq,xq);rr=np.hypot(yq,xq)+.05*np.sin(7*ang)+.04*np.sin(11*ang+1)
    ARV.append(cv2.resize(np.dstack([a*1.12,np.clip((.86-rr)/.12,0,1)]).astype(np.float32),(120,120),interpolation=cv2.INTER_AREA))
yy,xx=np.mgrid[0:200,0:420].astype(np.float32)
rng=np.random.default_rng(7)
Z=lambda n=1:np.zeros((H,W,n),np.float32) if n>1 else np.zeros((H,W),np.float32)
FIN,FA,ROOF,SLAB,BRI,U,V=Z(3),Z(),Z(),Z(),Z(),Z(),Z();IDX=np.full((H,W),-1,np.int32);T0=np.zeros(26,np.float32)
def caixa(a,b,u0,u1,v0,v1): return ((a>=u0)&(a<=u1)&(b>=v0)&(b<=v1)).astype(np.float32)
for n,(num,q,fr) in enumerate(lotes):
    s=SPR[(num*5+num//8)%8].copy();q=np.float32(q)
    # lote de 25 m: casa na frente (300 px) e quintal no fundo com gramado, árvores e plantas, até o muro
    gr=cv2.GaussianBlur(rng.normal(0,1,(200,420)).astype(np.float32),(0,0),1.3)*26+cv2.GaussianBlur(rng.normal(0,1,(200,420)).astype(np.float32),(0,0),14)*190
    pic=np.float32([66,122,112])*rng.uniform(.92,1.08)+gr[...,None]*np.float32([.55,.8,.75])
    e=np.clip((xx-120)/26+gr/40,0,1)[...,None];frente=np.zeros_like(pic);frente[:,120:]=np.clip(s*1.16+6,0,255);pic=pic*(1-e)+frente*e
    for px,py,d in ((rng.integers(34,50),rng.integers(42,60),rng.integers(66,84)),(rng.integers(36,86),rng.integers(140,158),rng.integers(56,76)),(rng.integers(96,112),rng.integers(84,112),rng.integers(34,46))):
        a=ARV[rng.integers(len(ARV))];a=cv2.resize(np.rot90(a,rng.integers(4)).copy(),(int(d),int(d)),interpolation=cv2.INTER_AREA);x0,y0=max(3,int(px-d//2)),min(max(3,int(py-d//2)),197-int(d));px,py=x0+d//2,y0+d//2
        sh=np.zeros((200,420),np.float32);cv2.circle(sh,(int(px+6),int(py+9)),int(d*.42),1,-1);pic*=1-.42*cv2.GaussianBlur(sh,(0,0),4)[...,None]
        k_=a[...,3:];pic[y0:y0+int(d),x0:x0+int(d)]=pic[y0:y0+int(d),x0:x0+int(d)]*(1-k_)+a[...,:3]*k_
    pic=np.clip(pic,0,255);al=np.ones((200,420),np.float32)
    u=(xx-120)/300;v=yy/200
    hsv=cv2.cvtColor(pic.astype(np.uint8),cv2.COLOR_BGR2HSV)
    casa=caixa(u,v,.20,.87,.10,.76);miolo=caixa(u,v,.29,.84,.15,.70)
    par=miolo*(1-caixa(u,v,.315,.815,.19,.66))+miolo*(caixa(u,v,.54,.56,0,1)+caixa(u,v,.315,.56,.42,.45)+caixa(u,v,.56,.815,.36,.39));par=np.clip(par,0,1)
    if not fr: pic,al,casa,miolo,par,uu=[a[:,::-1].copy() for a in(pic,al,casa,miolo,par,u)]
    else: uu=u
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[420,0],[420,200],[0,200]]),q)
    w=lambda a:cv2.warpPerspective(a,M,(W,H),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
    m=w(np.ones((200,420),np.float32))>.5
    for dst,a in((FIN,pic),(FA,al),(ROOF,casa),(SLAB,miolo),(BRI,par),(U,uu),(V,v)): dst[m]=w(a)[m]
    IDX[m]=n
    cy=q[:,1].mean();T0[n]=.55+2.0*(cy-480)/950+rng.uniform(0,.35)
# muros (linha dos lotes) e rua
MU,MS=Z(),Z();RUA=Z()
MU8=np.zeros((H,W),np.uint8)  # suavização de linha só funciona em 8 bits
for _,q,_f in lotes: cv2.polylines(MU8,[np.int32(np.float32(q)*8)],True,255,3,cv2.LINE_AA,3)
MU=cv2.GaussianBlur(MU8.astype(np.float32)/255,(0,0),.6)
MS=cv2.GaussianBlur(np.roll(MU,(3,2),(0,1)),(0,0),1.8)
cv2.fillPoly(RUA,[np.int32(RE+RD[::-1])],1);RUA=cv2.GaussianBlur(RUA,(0,0),2)
ru=rng.normal(0,1,(H//3,W//3)).astype(np.float32);ru=cv2.GaussianBlur(cv2.resize(ru,(W,H)),(0,0),1.2)*7
trilha=Z()
for f in(.3,.7): cv2.polylines(trilha,[np.int32([(a[0]*(1-f)+b[0]*f,a[1]*(1-f)+b[1]*f) for a,b in zip(RE,RD)])],False,1,7,cv2.LINE_AA)
trilha=cv2.GaussianBlur(trilha,(0,0),4)
RC=np.dstack([np.full((H,W),v,np.float32) for v in(156,184,208)])+ru[...,None]+trilha[...,None]*14
sm=lambda x:(lambda y:y*y*(3-2*y))(np.clip(x,0,1))
def limpa(f0):
    """chão sem o galho seco e o monte de terra (copia terra vizinha)"""
    o=f0.copy()
    for (x,y,w,h),(dx,dy) in(((640,735,200,215),(-330,30)),((1165,655,105,165),(-150,-40)),((1145,1465,140,135),(-210,-60))):
        x0,y0=[int(a) for a in c([(x,y)])[0]];w2,h2=int(w*.6),int(h*.6);dx=int(dx*.6);dy=int(dy*.6)
        src=f0[y0+dy:y0+dy+h2,x0+dx:x0+dx+w2];mk=np.zeros((h2,w2),np.uint8);cv2.ellipse(mk,(w2//2,h2//2),(w2//2-3,h2//2-3),0,0,360,255,-1)
        o=cv2.seamlessClone(src,o,mk,(x0+w2//2,y0+h2//2),cv2.NORMAL_CLONE)
    d=(np.abs(o.astype(int)-f0).sum(2)>0).astype(np.float32);return o.astype(np.float32),cv2.GaussianBlur(d,(0,0),2)
def camada(t,limpo,lm):
    """cor e transparência acumuladas no plano do quadro inicial"""
    T=np.where(IDX>=0,t-T0[IDX],-9).astype(np.float32);D=(IDX>=0).astype(np.float32)
    C=limpo.copy();A=lm*sm(t/.5)
    def poe(cor,a):
        nonlocal C,A
        n=a+A*(1-a);C[:]=np.where(n[...,None]>1e-4,(cor*a[...,None]+C*(A*(1-a))[...,None])/np.maximum(n,1e-4)[...,None],C);A=n
    poe(RC,.8*RUA*sm((t*1.5-(np.mgrid[0:H,0:W][0]-480)/950)*2.5))
    poe(np.float32([40,46,52])*np.ones_like(C),.5*MS*sm((t-.35)/.6))
    poe(np.float32([168,172,174])+ru[...,None],D*SLAB*sm(T/.3)*.95)
    sb=np.roll(BRI,(4,2),(0,1));poe(np.float32([50,55,60])*np.ones_like(C),D*.45*sb*sm((T-.3)/.35))
    poe(np.float32([78,110,176])+2*ru[...,None],D*BRI*sm((T-.3)/.35)*.97)
    poe(FIN,D*FA*(ROOF*sm((T-.75-.4*U)/.12)+(1-ROOF)*sm((T-1.05)/.5)))
    poe(np.float32([226,232,236])*np.ones_like(C),.92*MU*sm((t-.35)/.6))
    return C,A
def quadros(src):
    p=sp.Popen(["ffmpeg","-v","error","-ss",str(SS),"-i",src,"-vf",f"fps={FPS},transpose=1,scale={W}:{H}:flags=lanczos","-t",str(DUR),"-f","rawvideo","-pix_fmt","bgr24","-"],stdout=sp.PIPE)
    while len(b:=p.stdout.read(W*H*3))==W*H*3: yield np.frombuffer(b,np.uint8).reshape(H,W,3)
def main():
    src,out=sys.argv[1:3];fr=list(quadros(src));f0=fr[0]
    g0=cv2.cvtColor(f0,cv2.COLOR_BGR2GRAY);orb=cv2.SIFT_create(4000);k0,d0=orb.detectAndCompute(g0,None);Hs=[]
    for i in range(0,len(fr)+5,6):          # segue o movimento do drone a cada 6 quadros
        i=min(i,len(fr)-1)
        if i==0: Hs.append((0,np.eye(3)));continue
        if Hs[-1][0]==i: break
        k1,d1=orb.detectAndCompute(cv2.cvtColor(fr[i],cv2.COLOR_BGR2GRAY),None)
        m=[a for a,b in cv2.BFMatcher().knnMatch(d0,d1,k=2) if a.distance<.7*b.distance]
        h,inl=cv2.findHomography(np.float32([k0[a.queryIdx].pt for a in m]),np.float32([k1[a.trainIdx].pt for a in m]),cv2.RANSAC,2);Hs.append((i,h/h[2,2]))
    print(len(fr),"quadros; pontos no último",int(inl.sum()))
    ix=[a for a,_ in Hs];hh=np.array([b.ravel() for _,b in Hs]);co=[np.polyfit(ix,hh[:,j],4) for j in range(9)]
    limpo,lm=limpa(f0)
    um=float(sys.argv[4]) if len(sys.argv)>4 else None
    if um is None: enc=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","15","-pix_fmt","yuv420p",out],stdin=sp.PIPE)
    fim=camada(9,limpo,lm)
    global faz
    def faz(i):
        t=i/FPS;C,A=fim if t>T0.max()+1.7 else camada(t,limpo,lm)
        h=np.array([np.polyval(p,i) for p in co]).reshape(3,3) if i else np.eye(3)
        C=cv2.warpPerspective(C,h,(W,H));A=cv2.warpPerspective(A,h,(W,H))[...,None]
        return np.clip(fr[i]*(1-A)+C*A,0,255).astype(np.uint8)
    if um is not None: cv2.imwrite(sys.argv[5],faz(round(um*FPS)));return
    cv2.setNumThreads(1)
    with mp.get_context("fork").Pool(min(4,mp.cpu_count())) as pool:
        for o in pool.imap(faz,range(len(fr)),2): enc.stdin.write(o.tobytes())
    enc.stdin.close();enc.wait()
if __name__=="__main__": main()
