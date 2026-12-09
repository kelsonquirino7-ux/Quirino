# Integra a luz de uma pessoa recortada (PNG com alfa) a uma cena quente/vermelha.
# Uso: python3 ferramentas/integrar-luz-cena.py entrada.png saida.png
import sys, numpy as np
from PIL import Image, ImageFilter
im=Image.open(sys.argv[1]).convert('RGBA'); a=np.asarray(im).astype(np.float64)
rgb=a[...,:3]/255; al=a[...,3]/255; H,W=al.shape
lin=rgb**2.2
# 1) exposição um pouco menor e balanço quente (luz ambiente vermelha/dourada da cena)
lin*=2**-0.32
lin*=np.array([1.04,0.90,0.80])
# 2) sombras puxadas para o vermelho escuro do fundo
lum=(lin*[.2126,.7152,.0722]).sum(-1,keepdims=True)
sh=np.clip(1-lum/0.18,0,1)**1.5
lin=lin*(1-0.35*sh)+np.array([0.10,0.006,0.004])*0.35*sh
# 3) contraste levemente menor nos altos (pele/camisa menos "estourada" que o resto da arte)
lin=lin/(1+lin*0.25)*1.25
# 4) escurecer suavemente para baixo (o chão da cena é mais escuro)
yy=np.linspace(0,1,H)[:,None,None]
lin*=1-0.28*np.clip((yy-0.45)/0.55,0,1)
# 5) luz de recorte (rim) quente nas bordas, como reflexo das luzes do festão
A=Image.fromarray((al*255).astype(np.uint8))
inner=np.asarray(A.filter(ImageFilter.MinFilter(11))).astype(np.float64)/255
rim=np.clip(al-inner,0,1)
rim=np.asarray(Image.fromarray((rim*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))).astype(np.float64)/255
top=np.clip(1-yy[...,0]*1.3,0.25,1)          # mais forte em cima (luz vem do festão)
rimc=np.array([1.0,0.42,0.16])**2.2
lin=lin+(rim*top*0.30)[...,None]*rimc
out=np.clip(lin,0,1)**(1/2.2)
o=np.dstack([out*255,al*255]).astype(np.uint8)
Image.fromarray(o,'RGBA').save(sys.argv[2])
