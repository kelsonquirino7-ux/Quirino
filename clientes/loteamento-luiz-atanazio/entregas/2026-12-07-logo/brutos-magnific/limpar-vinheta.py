import sys,numpy as np
from PIL import Image,ImageFilter
src,dst=sys.argv[1],sys.argv[2]
I=Image.open(src).convert('RGB');W,H=I.size
im=np.asarray(I).astype(np.float32);lum=im.mean(2);sat=im.max(2)-im.min(2)
yy,xx=np.mgrid[0:H,0:W];u=(xx-W/2)/(W/2);v=(yy-H/2)/(H/2)
bg=(sat<25)&(lum>90)
# ajuste polinomial 2D suave (grau 6, termos pares) do campo de luz
def feats(u,v):
  return np.stack([u**a*v**b for a in range(0,7,2) for b in range(0,7,2) if a+b<=8],-1)
sel=bg[::6,::6];A=feats(u[::6,::6][sel],v[::6,::6][sel]);y=lum[::6,::6][sel]
c,*_=np.linalg.lstsq(A,y,rcond=None)
field=feats(u,v)@c
bgcol=np.median(im[bg&(lum>232)],axis=0);t=bgcol.mean()
out=im*np.clip(t/np.maximum(field,1),1,2.2)[...,None]
# recorte central com transição suave para a cor de fundo
x0,x1,y0,y1=200,2500,250,1230;f=110
mx=np.clip(np.minimum(xx-x0,x1-xx)/f,0,1);my=np.clip(np.minimum(yy-y0,y1-yy)/f,0,1)
a=(mx*my)[...,None]
res=out*a+bgcol*(1-a)
Image.fromarray(np.clip(res,0,255).astype(np.uint8)).save(dst)
