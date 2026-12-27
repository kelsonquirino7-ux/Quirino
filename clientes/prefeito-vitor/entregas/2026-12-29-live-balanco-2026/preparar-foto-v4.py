# Gera as fotos tratadas do card v4 (contraste leve + banho de verde). Rodar da raiz do repositório.
from PIL import Image
import numpy as np, os
D=os.path.dirname(os.path.abspath(__file__))
im=Image.open(D+'/../../fotos/retratos/sem-fundo/vitor-polo-branca-sorrindo.png').convert('RGBA').resize((1063,1598),Image.LANCZOS)
a=np.asarray(im).astype(float);rgb=a[...,:3]/255;al=a[...,3:]
lum=(rgb@np.array([.3,.59,.11]))[...,None]
s=lambda x:x*x*(3-2*x)
# foto: contraste leve, sem mudar o tom de pele
f=rgb*.80+s(rgb)*.20
y=np.arange(rgb.shape[0])-152
k=s(np.interp(y,[640,900],[0,1]))[:,None,None]
claro=np.stack([np.interp(y,[700,1000,1330],v) for v in ([0,0,0],[.50,.36,.17],[.16,.12,.07])],1)[:,None,:]
duo=np.array([0,.07,.03])+(claro-np.array([0,.07,.03]))*lum**1.5
out=f*(1-k)+duo*k
Image.fromarray(np.concatenate([out*255,al],2).clip(0,255).astype('uint8')).save(D+'/vitor-v4.png',optimize=True)
# eco: mapa de degradê verde
g=s(np.clip(lum*1.1,0,1));e=np.array([0,.16,.06])*(1-g)+np.array([.10,.80,.16])*g
Image.fromarray(np.concatenate([e*255,al],2).clip(0,255).astype('uint8')).save(D+'/eco-v4.png',optimize=True)
