# Gera drone-area-lotes-2026-12-tratada.jpg: verde realçado + céu estendido 585 px acima (para cobrir o topo do card).
import numpy as np
from PIL import Image, ImageFilter
src=Image.open('drone-area-lotes-2026-12.jpg').convert('RGB')
W,H=src.size; EXT=585
# 1) realce do verde (vegetação), sem mexer no solo
hsv=np.asarray(src.convert('HSV')).astype(float)
h=hsv[...,0]*360/255; s=hsv[...,1]; v=hsv[...,2]
w=np.clip(1-np.abs(h-105)/55,0,1)            # peso: verde-amarelado a verde
w*=np.clip((s-18)/40,0,1)                     # ignora cinzas/solo claro
s2=np.clip(s*(1+0.95*w),0,255)
h2=h+8*w                                       # leve puxada p/ verde mais vivo
v2=np.clip(v*(1+0.06*w),0,255)
out=np.stack([h2*255/360%255,s2,v2],-1).astype(np.uint8)
img=Image.fromarray(out,'HSV').convert('RGB')
a=np.asarray(img).astype(float); a=np.clip((a-128)*1.06+128+2,0,255)  # contraste leve
img=Image.fromarray(a.astype(np.uint8))
# 2) céu estendido a partir das nuvens reais do topo da foto
strip=img.crop((0,0,W,70))
sky=strip.resize((W,EXT+70),Image.BICUBIC).filter(ImageFilter.GaussianBlur(14))
sa=np.asarray(sky).astype(float)
t=np.linspace(0,1,EXT+70)[:,None,None]
azul=np.array([150,185,225.]); sa=sa*(0.55+0.45*t)+azul*(0.45*(1-t))   # mais azul no alto
sky=Image.fromarray(np.clip(sa,0,255).astype(np.uint8))
canvas=Image.new('RGB',(W,H+EXT)); canvas.paste(sky,(0,0)); 
m=Image.fromarray((np.clip(np.linspace(0,1,60),0,1)[:,None]*np.ones((1,W))*255).astype(np.uint8))
mask=Image.new('L',(W,H),255); mask.paste(m,(0,0))
canvas.paste(img,(0,EXT),mask)
canvas.save('drone-area-lotes-2026-12-tratada.jpg',quality=92)
