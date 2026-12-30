# Versão dourada do logo oficial: mesma forma e mesmos degradês, só troca verde por dourado.
import numpy as np
from PIL import Image
a=np.asarray(Image.open('../../identidade/logo-caboge.png').convert('RGBA')).astype(float)
c=a[...,:3]; esc,cla=np.array([7,138,79.]),np.array([168,207,69.]); v=cla-esc
t=np.clip(((c-esc)@v)/(v@v),0,1)[...,None]; o=np.array([116,78,16])*(1-t)+np.array([205,158,66])*t
graf=(c.max(2)-c.min(2)<30)&(c.max(2)<120); o[graf]=[88,58,12]
Image.fromarray(np.dstack([o,a[...,3]]).astype('uint8')).save('../../identidade/logo-caboge-dourada.png')
