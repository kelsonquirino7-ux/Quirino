"""Adapta a arte 4:5 para story 9:16 sem cortar nada e sem IA paga.
Textos e estrelas ficam intactos; so o fundo e as fitas crescem na vertical."""
import cv2, numpy as np, os
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=cv2.imread('original-4x5.png')[:,:,:3]
src=cv2.resize(src,(1600,2000),interpolation=cv2.INTER_AREA).astype(np.float32)
W,H,OH=1600,2000,2844
UP=390; EX=OH-H
def poly(p,f,h=H):
    m=np.zeros((h,W),np.uint8); cv2.fillPoly(m,[np.array(p)],255)
    return G(m.astype(np.float32)/255,f)
# decoracoes do topo (ficam presas na borda superior)
top=[[900,-60],[1700,-60],[1700,690],[1530,690],[1440,570],[1390,490],[1240,340],[1120,240],[930,130]]
limpa=[[800,-60],[1700,-60],[1700,662],[1420,650],[1345,500],[1250,465],[1130,420],[850,230]]
tl=[[-60,-60],[190,-60],[175,40],[90,120],[45,235],[-60,235]]
logo=[[625,1715],[985,1715],[985,1945],[625,1945]]
mdec=np.maximum(poly(limpa,9),poly([[-60,-60],[260,-60],[225,60],[110,170],[60,222],[-60,222]],8)); mlogo=poly(logo,8)
# deslocamento por coluna
def prof(a,b,D):
    y=np.arange(H,dtype=float); s=((y>=a)&(y<b)).astype(float)
    s=G1(s,28,mode='nearest'); s*=D/s.sum(); return y+UP+np.cumsum(s)
D=EX-UP
L,C,R=prof(830,1480,D),prof(1450,1700,D),prof(1445,1960,D)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
mapy=np.zeros((OH,W),np.float32); oy=np.arange(OH)
for x in range(W):
    l=1-ss(x,300,405); r=ss(x,1040,1165)
    f=L*l+R*r+C*(1-l-r)
    mapy[:,x]=np.interp(oy,f,np.arange(H),left=-1,right=H-1)
mapx=np.tile(np.arange(W,dtype=np.float32),(OH,1))
wr=lambda a:cv2.remap(a,mapx,np.clip(mapy,0,H-1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
out=wr(src)
hole=np.clip(np.maximum(wr(np.maximum(mdec,mlogo)),ss(-(oy[:,None]-UP-30.),0,30)*np.ones((1,W))),0,1)
# preenche os vazios com o proprio fundo (interpolacao suave) + grao do papel
k=8; sm=cv2.resize(out,(W//k,OH//k),interpolation=cv2.INTER_AREA)
hs=(cv2.resize(hole.astype(np.float32),(W//k,OH//k),interpolation=cv2.INTER_AREA)>.004)
hs=cv2.dilate(hs.astype(np.uint8),np.ones((3,3)))>0
f=sm.copy(); f[hs]=np.median(sm[~hs],axis=0)
for it in range(6000):
    p=cv2.copyMakeBorder(f,1,1,1,1,cv2.BORDER_REPLICATE)
    a=(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])/4
    f[hs]=a[hs]
fill=cv2.resize(f,(W,OH),interpolation=cv2.INTER_CUBIC)
pt=src[150:400,600:860]; pt=pt-cv2.GaussianBlur(pt,(0,0),12)
t=np.concatenate([pt,pt[:,::-1]],1); t=np.concatenate([t,t[::-1]],0)
gr=np.tile(t,(OH//t.shape[0]+1,W//t.shape[1]+1,1))[:OH,:W]
out=out*(1-hole[...,None])+(fill+gr)*hole[...,None]
def put(m,A):
    global out
    a=cv2.warpAffine(m.astype(np.float32),A,(W,OH))[...,None]
    s=cv2.warpAffine(src,A,(W,OH),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    out=out*(1-a)+s*a
z=1.22
put(poly(top,20),np.float32([[z,0,W*(1-z)],[0,z,0]]))
put(poly(tl,14),np.float32([[z,0,0],[0,z,0]]))
# logo: multiplica so a tinta, sem levar o fundo junto
b=src[1705:1955,615:995]; yy,xx=np.mgrid[:b.shape[0],:b.shape[1]]/100.
X=np.stack([yy**0,yy,xx,yy*xx,yy**2,xx**2],-1)
lum=G(b.mean(2),1); ok=cv2.erode((lum>228).astype(np.uint8),np.ones((9,9)))>0
bg=X@np.linalg.lstsq(X[ok],b[ok],rcond=None)[0]
ink=cv2.dilate((lum<=225).astype(np.uint8),np.ones((5,5))).astype(np.float32); ink=G(ink,1.2)[...,None]
print('fundo do logo',b[ok].min(),b[ok].mean())
reg=out[2245:2495,615:995]; reg[:]=reg*(1-ink)+reg*np.clip(b/bg,0,1.1)*ink
o=cv2.resize(np.clip(out,0,255).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_AREA)
cv2.imwrite('story-ano-novo.png',o)
