# Tratamento "pôr do sol" (tom alaranjado) para fotos de drone. Uso: python3 ferramentas/tom-por-do-sol.py entrada.jpg saida.jpg
import sys,numpy as np
from PIL import Image,ImageFilter
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGB');a=np.asarray(im).astype(np.float32)/255
h,w,_=a.shape
r,g,b=a[...,0],a[...,1],a[...,2]
# sky mask: blue/white areas in the upper part
yy=np.linspace(0,1,h)[:,None]*np.ones((1,w))
sky=np.clip((b-r)*4+0.2,0,1)*np.clip((0.22-yy)/0.08+1,0,1)
sky=np.asarray(Image.fromarray((sky*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255
# 1) warm white balance + split toning (orange highlights, teal-ish soft shadows kept warm)
lum=0.299*r+0.587*g+0.114*b
out=np.stack([r*1.10+0.03, g*0.98+0.005, b*0.78],-1)
# 2) contrast S-curve
out=np.clip(out*0.94,0,1); out=out+0.26*(out-0.5)*(1-np.abs(2*out-1))*2
# 3) golden overlay (soft light) strength by luminance
gold=np.array([1.0,0.55,0.18])
sl=lambda base,blend:np.where(blend<.5,2*base*blend+base**2*(1-2*blend),2*base*(1-blend)+np.sqrt(np.clip(base,0,1))*(2*blend-1))
green=np.clip((g-r)*6+0.3,0,1)[...,None]
k=0.38*(1-0.6*green)
out=out*(1-k)+sl(out,gold)*k
soil=np.clip((r-b)*3-0.25,0,1)*(1-green[...,0])
out[...,0]+=0.05*soil; out[...,1]-=0.025*soil; out[...,2]-=0.04*soil
out[...,1]+=0.03*green[...,0]
# 4) sky: sunset gradient
top=np.array([0.98,0.55,0.22]);hor=np.array([1.0,0.80,0.45])
t=np.clip(yy/0.17,0,1)[...,None]
skycol=top*(1-t)+hor*t
skyc=skycol*(0.55+0.55*lum[...,None])
m=sky[...,None]*0.85
out=out*(1-m)+np.clip(skyc,0,1)*m
# 5) horizon haze glow
glow=np.exp(-((yy-0.16)/0.06)**2)[...,None]*np.array([0.35,0.17,0.04])
out=out+glow*0.5
sx,sy=0.80,0.155
d=np.sqrt(((xx_:=np.linspace(0,1,w)[None,:])-sx)**2*(w/h)**2+(yy-sy)**2)
sun=np.exp(-(d/0.03)**2)*0.9+np.exp(-(d/0.18)**2)*0.35
out=out+sun[...,None]*np.array([1.0,0.6,0.25])
# 6) saturation boost
l2=out.mean(-1,keepdims=True);out=l2+(out-l2)*1.28
# 7) vignette
xx=np.linspace(-1,1,w)[None,:];y2=np.linspace(-1,1,h)[:,None]
v=1-0.28*np.clip((xx**2*0.8+y2**2)-0.25,0,1.5)
out=out*v[...,None]
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).save(dst,quality=93)
