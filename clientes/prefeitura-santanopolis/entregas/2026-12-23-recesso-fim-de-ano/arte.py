# Gera estrela.png (balão dourado) e fundo.jpg (cetim bege) por cálculo: arte própria, sem banco de imagens.
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.ndimage import zoom, gaussian_filter
P=os.path.dirname(os.path.abspath(__file__))
N=300; im=Image.new('L',(N*4,N*4),0); c=N*2; pts=[]
for k in range(10):
    r=N*1.85 if k%2==0 else N*.88
    pts.append((c+r*np.sin(k*np.pi/5), c+N*.12-r*np.cos(k*np.pi/5)))
ImageDraw.Draw(im).polygon(pts,fill=255)
im=im.filter(ImageFilter.GaussianBlur(20)).point(lambda v:255 if v>115 else 0)
m=np.array(im.resize((N,N),Image.LANCZOS))>127
m[0]=m[-1]=False; m[:,0]=m[:,-1]=False
n=m.sum(); idx=-np.ones((N,N),int); idx[m]=np.arange(n); ys,xs=np.nonzero(m)
R=[np.arange(n)];C=[np.arange(n)];V=[np.full(n,4.)]
for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
    j=idx[ys+dy,xs+dx]; k=j>=0; R.append(np.arange(n)[k]);C.append(j[k]);V.append(np.full(k.sum(),-1.))
u=spsolve(coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C)))).tocsc(),np.ones(n))
h=np.zeros((N,N)); h[m]=np.sqrt(np.maximum(u,0))*1.25
S=3; M=N*S; H=gaussian_filter(zoom(h,S,order=1),4)*S
yy,xx=np.mgrid[0:M,0:M]; cy=M/2+M*.03; a=np.arctan2(xx-M/2,-(yy-cy)); rr=np.hypot(xx-M/2,yy-cy)/M
H=H+np.exp(-H/(M*.035))*2.6*np.sin(a*46+3*np.sin(a*7))-7*np.exp(-(((a*5/(2*np.pi)+.5)%1-.5)/.035)**2)*np.clip(rr*3,0,1)
H=gaussian_filter(H,2.5); gy,gx=np.gradient(H); nz=1/np.sqrt(1+gx**2+gy**2); nx=-gx*nz; ny=-gy*nz
rx=2*nz*nx; ry=2*nz*ny
t=np.clip(.52-.40*ry-.22*rx+.13*np.sin(6*ry+4*rx)+.07*np.sin(13*rx-5*ry),0,1)
st=[0,.18,.36,.5,.62,.76,.9,1]
co=np.array([[58,20,4],[112,48,10],[164,82,22],[200,116,40],[226,152,72],[246,196,124],[255,234,192],[255,252,240]])
rgb=np.stack([np.interp(t,st,co[:,i]) for i in range(3)],-1)
def spec(lx,ly,p):
    l=np.array([lx,ly,1.]); l/=np.linalg.norm(l); return np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1)**p
rgb=np.clip(rgb+np.array([255,235,190])*(spec(-.5,-.7,60)+.35*spec(.7,.5,40))[...,None],0,255)
Image.fromarray(np.dstack([rgb.astype('uint8'),np.array(im.resize((M,M),Image.LANCZOS))]),'RGBA').save(P+'/estrela.png')
# fundo
W=1080; y,x=np.mgrid[0:W,0:W]/W
f=.93-.10*np.abs(x-.5)*2-.42*np.clip(y-.55,0,1)*1.6
f+=.13*np.exp(-((x-.42)**2+(y-.32)**2)/.10)
q=y+.42*x-.12*np.sin(3.2*x)
f+=(.07*np.sin(15*q)+.045*np.sin(31*q+2*x))*np.clip((y-.5)*3,0,1)
f-=.16*np.exp(-((x+.72*y-.32)/.07)**2)*(y<.6)*np.clip(1-y*1.7,0,1)*.6
f-=.30*np.clip((x+y-1.45)*1.8,0,1)
f=gaussian_filter(f,7)
b=np.array([[70,38,18],[120,82,50],[172,134,94],[212,184,146],[238,222,192],[250,243,224]])
g=np.stack([np.interp(f,[.1,.35,.58,.76,.92,1.06],b[:,i]) for i in range(3)],-1)
g+=np.random.default_rng(1).normal(0,1.6,(W,W,1))
Image.fromarray(np.clip(g,0,255).astype('uint8')).save(P+'/fundo.jpg',quality=94)
