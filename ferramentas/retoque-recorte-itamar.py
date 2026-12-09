import numpy as np
from PIL import Image, ImageFilter
S='/tmp/claude-0/s/104297363841/scratchpad/'
a=np.asarray(Image.open(S+'tratada-suave.png').convert('RGB')).astype(np.float32)
sb=np.asarray(Image.open(S+'sb.png').convert('RGB')).astype(np.float32)
al=np.load('alpha.npy'); H,W=al.shape
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# 1) barba: suavizar granulado na região barba/queixo/bochechas baixas, poupando boca
e=((xx-964)/225)**2+((yy-805)/120)**2
beard=np.clip((1-e)*2.5,0,1)
mouth=np.clip((1-(((xx-962)/95)**2+((yy-735)/38)**2))*3,0,1)
m=np.clip(beard-mouth,0,1)
m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32)/255*0.75
a=a*(1-m[...,None])+sb*m[...,None]
# uniformizar barba: escurecer pontinhos claros/grisalhos falhados para a mediana local
med=np.asarray(Image.fromarray(a.clip(0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))).astype(np.float32)
lum=lambda z:(z*[.299,.587,.114]).sum(-1)
bright=np.clip((lum(a)-lum(med))/25,0,1)
mb=np.clip(beard*1.0-mouth,0,1); mb=np.asarray(Image.fromarray((mb*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.float32)/255
w=(mb*bright*0.85)[...,None]
a=a*(1-w)+med*w
# 2) recorte: alpha mais justo + "color bleed" para tirar halo claro
A=Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.3))
al=np.asarray(A).astype(np.float32)/255
inner=(al>0.97).astype(np.float32)
num=np.zeros_like(a); den=np.zeros((H,W),np.float32)
for r in (3,8,20):
  k=lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(r)))
  n=np.dstack([k((a[...,c]*inner).astype(np.uint8)).astype(np.float32) for c in range(3)])
  d=k((inner*255).astype(np.uint8)).astype(np.float32)/255
  upd=(den<0.05)&(d>0.05)
  num[upd]=n[upd]/d[upd][:,None]; den[upd]=1
bleed=np.where(den[...,None]>0,num,a)
edge=(al<0.97)[...,None]
a=np.where(edge,bleed,a)
# 3) afinar o rosto (liquify horizontal suave em torno do centro do rosto)
cx=964.0; k=0.055
G=np.where(yy<780,np.exp(-((yy-780)/170)**2),np.exp(-((yy-780)/115)**2))
dx=xx-cx; Hx=np.clip((380-np.abs(dx))/130,0,1)
src_x=cx+dx*(1+k*G*Hx)
def remap(img):
  x0=np.clip(np.floor(src_x).astype(int),0,W-2); f=(src_x-x0)
  yi=yy.astype(int)
  if img.ndim==3: f=f[...,None]
  return img[yi,x0]*(1-f)+img[yi,x0+1]*f
a=remap(a); al=remap(al)
out=np.dstack([np.clip(a,0,255),np.clip(al,0,1)*255]).astype(np.uint8)
Image.fromarray(out,'RGBA').save('itamar-recorte-v2.png')
for nm,c in (('r',(110,12,8)),):
  bg=Image.new('RGBA',(W,H),c+(255,));bg.alpha_composite(Image.fromarray(out,'RGBA'))
  bg.crop((600,150,1330,1000)).save(S+'v2zoom.png')
