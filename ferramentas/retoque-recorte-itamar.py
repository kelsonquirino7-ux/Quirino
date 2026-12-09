import numpy as np
from PIL import Image, ImageFilter
S='/tmp/claude-0/s/104297363841/scratchpad/v3/'
a=np.asarray(Image.open(S+'tratada-suave.png').convert('RGB')).astype(np.float32)
sb=np.asarray(Image.open(S+'sb.png').convert('RGB')).astype(np.float32)
al=np.load('alpha.npy'); H,W=al.shape
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
OFF=80.0; xx=xx-OFF  # rosto deslocado 80 px (2x) na foto expandida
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
# 2b) cabelo: chave por luminância (fios finos com transparência parcial)
orig=np.asarray(Image.open(S+'tratada-suave.png').convert('RGB')).astype(np.float32)
al0=np.load('alpha.npy')
bgonly=(al0<0.02).astype(np.float32)
def nblur(img,r):
  return np.asarray(Image.fromarray(img.astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32)
Bn=np.dstack([nblur(orig[...,c]*bgonly,40) for c in range(3)]); Bd=nblur(bgonly*255,40)/255
B=Bn/np.maximum(Bd,1e-3)[...,None]
L=lambda z:(z*[.299,.587,.114]).sum(-1)
Lh=40.0
key=np.clip((L(B)-L(orig))/np.maximum(L(B)-Lh,1),0,1)
key=np.clip((key-0.08)/0.84,0,1)
# faixa da borda do cabelo (até 22 px para dentro e 30 px para fora do contorno antigo)
M=Image.fromarray((al0>0.5).astype(np.uint8)*255)
outer=np.asarray(M.filter(ImageFilter.MaxFilter(61))).astype(np.float32)/255
innr=np.asarray(M.filter(ImageFilter.MinFilter(45))).astype(np.float32)/255
zone=((yy>170)&(yy<600)&(xx>690)&(xx<1250)).astype(np.float32)
zone=nblur(zone*255,25)/255
band=outer*(1-innr)*zone
skin=((al0>0.5)&(L(orig)>105)).astype(np.float32)
skin=nblur(skin*255,2)/255
band=band*(1-skin)
key=nblur(key*255,0.7)/255
newal=np.where((innr>0.5)|((al0>0.5)&(L(orig)>105)),1.0,key)
al=al*(1-band)+newal*band
F=(orig-(1-key[...,None])*B)/np.maximum(key[...,None],0.15)
hairin=((L(orig)<90)&(al0>0.9)).astype(np.float32)
Fh=np.dstack([nblur(orig[...,c]*hairin,5) for c in range(3)])/np.maximum(nblur(hairin*255,5)/255,1e-3)[...,None]
Fh=np.clip(Fh,0,255)
F=0.55*Fh+0.45*np.minimum(orig,Fh+35)  # fios escuros, sem brilho de fundo
wb=np.clip(band*1.6,0,1)[...,None]; a=a*(1-wb)+F*wb
# 2c) brilho/reflexo claro no cabelo parecia fundo branco: escurecer para o tom do cabelo
Lc=L(a); sat=a.max(-1)-a.min(-1)
hairzone=nblur(((L(orig)<90)&(al0>0.5)).astype(np.float32)*255,0)
hz=np.asarray(Image.fromarray(hairzone.astype(np.uint8)).filter(ImageFilter.MaxFilter(15))).astype(np.float32)/255
hz*=(yy<600)
face=(xx>790)&(xx<1140)&(yy>440); hz[face]=0
hz=nblur(hz*255,3)/255
light=np.clip((Lc-55)/40,0,1)*np.clip((60-sat)/30,0,1)
hfull=((L(orig)<85)&(al0>0.5)).astype(np.float32)
Fh2=np.dstack([nblur(orig[...,c]*hfull,9) for c in range(3)])/np.maximum(nblur(hfull*255,9)/255,1e-3)[...,None]
w2=(hz*light*0.85)[...,None]
a=a*(1-w2)+np.minimum(Fh2+18,a)*w2
# 3) afinar o rosto (liquify horizontal suave em torno do centro do rosto)
cx=964.0; k=0.055
G=np.where(yy<780,np.exp(-((yy-780)/170)**2),np.exp(-((yy-780)/115)**2))
dx=xx-cx; Hx=np.clip((380-np.abs(dx))/130,0,1)
src_x=cx+dx*(1+k*G*Hx)+OFF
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
  pass
