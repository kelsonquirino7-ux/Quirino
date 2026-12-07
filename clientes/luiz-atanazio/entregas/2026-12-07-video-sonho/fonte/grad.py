import numpy as np
from PIL import Image
W,H=540,960; N=210
y,x=np.mgrid[0:H,0:W]/np.array([H,W])[:,None,None]*np.array([1,0.5625])[:,None,None]
yy,xx=np.mgrid[0:H,0:W]; xn=xx/W; yn=yy/H
base=np.array([0x1D,0x58,0x37],float)
# blobs: (cor, cx, cy, raio, amp, dx, dy) em coordenadas normalizadas (x 0-1, y 0-1)
blobs=[((0x16,0x44,0x2A),0.1,0.95,0.45,1.0, 0.05,-0.03),  # verde escuro
       ((0x2F,0x7A,0x50),0.5,0.45,0.42,0.9, 0.00, 0.03),  # verde médio centro
       ((0xD8,0x6A,0x35),1.05,0.05,0.42,0.95,-0.06,0.04), # terracota claro topo-dir
       ((0xB5,0x46,0x1F),1.05,0.98,0.40,0.95,-0.05,-0.04),# terracota baixo-dir
       ((0xF2,0xD3,0xA2),0.0,0.0,0.32,0.85, 0.05,0.04),   # bege topo-esq
       ((0xE8,0x9A,0x55),-0.05,0.62,0.22,0.55,0.04,0.0),  # laranja suave esq
       ((0x5C,0xAE,0x7C),0.75,0.30,0.30,0.6,-0.05,0.05)]  # verde claro
rng=np.random.default_rng(1)
cx0,cy0=0.5,760/1920
for f in range(N):
    t=f/30; s=np.sin(t/7*np.pi)  # deriva lenta
    c=np.broadcast_to(base,(H,W,3)).copy()
    for col,bx,by,r,a,dx,dy in blobs:
        px=bx+dx*s; py=by+dy*s
        d2=((xn-px)/1.0)**2+((yn-py)*1.78)**2
        w=a*np.exp(-d2/(r*r))
        c+= (np.array(col,float)-c)*w[...,None]
    # luz crescente só atrás da logo
    p=min(t/3.5,1); e=1-(1-p)**3; R=(120+330*e)/1080; I=0.2+0.7*e
    d=np.hypot(xn-cx0,(yn-cy0)*1.78*1.05)
    w=I*np.exp(-(d/R)**2.2)
    c+=(np.array([0x3E,0x8C,0x5D],float)-c)*w[...,None]
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC)
    a=np.asarray(im).astype(float)+rng.normal(0,6,(1920,1080,1))  # granulado
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'grad/g{f:03d}.png')
