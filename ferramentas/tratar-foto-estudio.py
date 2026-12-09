# Tratamento 'estúdio' sem custo: rode após 'convert in.jpg -selective-blur 0x1.2+6% -depth 8 dn.png' (gera tratada.jpg)
import numpy as np
from PIL import Image, ImageFilter
im=Image.open('dn.png').convert('RGB')
W,H=im.size; im=im.resize((W*2,H*2),Image.LANCZOS)
a=np.asarray(im).astype(np.float32)/255
# linearize
lin=np.where(a<=0.04045,a/12.92,((a+0.055)/1.055)**2.4)
# white balance: partially neutralize warm bg
bg=lin[100:600,100:600].reshape(-1,3).mean(0)
target=bg.mean()*np.array([1.0,0.97,0.93])  # keep slight warmth
gain=target/bg; gain=1+(gain-1)*0.75
lin=lin*gain
# exposure +0.35 EV
lin*=2**0.28
# highlight shoulder to avoid clipping
lin=lin/(1+lin*0.18)*1.18
g=np.clip(lin,0,1); s=np.where(g<=0.0031308,g*12.92,1.055*g**(1/2.4)-0.055)
# S-curve contrast
s=np.clip(s,0,1); c=0.18; s=s+c*s*(1-s)*(2*s-1)*1.6
s=np.clip(s,0,1)
# vibrance (protect saturated)
mx=s.max(2,keepdims=True); mn=s.min(2,keepdims=True); sat=(mx-mn)
lum=(s*[0.299,0.587,0.114]).sum(2,keepdims=True)
v=0.18*(1-sat)**2-0.06*(sat>0.55)
s=np.clip(lum+(s-lum)*(1+v),0,1)
# studio light: soft radial glow behind subject + gentle vignette
yy,xx=np.mgrid[0:s.shape[0],0:s.shape[1]]
cx,cy=s.shape[1]*0.5,s.shape[0]*0.38
r=np.sqrt(((xx-cx)/s.shape[1])**2+((yy-cy)/s.shape[0])**2)
vig=1-0.16*np.clip((r-0.25)/0.5,0,1)**1.6
s=s*vig[...,None]
out=Image.fromarray((s*255+0.5).astype(np.uint8))
# clarity + sharpening
out=out.filter(ImageFilter.UnsharpMask(radius=30,percent=18,threshold=0))
out=out.filter(ImageFilter.UnsharpMask(radius=2.2,percent=70,threshold=3))
out.save('tratada.jpg',quality=95,subsampling=0)
b=np.asarray(out).astype(float)
print('bg',b[200:1200,100:600].mean((0,1)),'face',b[600:800,840:1120].mean((0,1)),'clip',(b>=254).mean())
