import sys,numpy as np
from PIL import Image
import colorsys
from scipy import ndimage as nd
def hx(h): return np.array([int(h[i:i+2],16) for i in (1,3,5)],float)
FACE=hx('#0AA514'); EXT_A=hx('#B9F0BD'); EXT_B=hx('#015927')
for src,dst in zip(sys.argv[1::2],sys.argv[2::2]):
    im=np.array(Image.open(src).convert('RGBA')).astype(float)
    rgb=im[...,:3]/255; mx=rgb.max(2); mn=rgb.min(2); d=mx-mn
    sat=np.where(mx>0,d/np.maximum(mx,1e-6),0)
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    h=np.zeros_like(mx)
    m=d>1e-6
    h=np.where(m&(mx==r),((g-b)/np.where(m,d,1))%6,h)
    h=np.where(m&(mx==g),(b-r)/np.where(m,d,1)+2,h)
    h=np.where(m&(mx==b),(r-g)/np.where(m,d,1)+4,h)
    h=h*60
    col=sat>0.3
    yellow=col&(h>36)&(h<70)
    ext=col&~yellow
    out=im.copy()
    # face: verde vivo, mantendo o sombreamento pelo brilho
    k=(mx/1.0)[...,None]
    out[...,:3]=np.where(yellow[...,None],np.clip(FACE*k,0,255),out[...,:3])
    # volume: rosa(h~300) -> laranja(h~25) vira verde médio -> verde escuro
    # degradê vertical por linha de texto (como na referência)
    solid=(yellow|ext)
    lines=nd.binary_dilation(solid,structure=np.ones((3,121)))
    lab,n=nd.label(lines)
    t=np.zeros(mx.shape)
    for i,sl in enumerate(nd.find_objects(lab),1):
        m=(lab[sl]==i)&ext[sl]
        if not m.any(): continue
        ys=np.where(m.any(1))[0]; y0,y1=ys.min(),ys.max()
        yy=np.arange(lab[sl].shape[0])[:,None]*np.ones((1,lab[sl].shape[1]))
        tt=np.clip((yy-y0-(y1-y0)*0.15)/max((y1-y0)*0.8,1),0,1)
        t[sl]=np.where(m,tt,t[sl])
    t=t[...,None]
    extc=EXT_A*(1-t)+EXT_B*t
    out[...,:3]=np.where(ext[...,None],np.clip(extc*np.clip(k*1.1,0,1),0,255),out[...,:3])
    Image.fromarray(out.astype('uint8'),'RGBA').save(dst)
