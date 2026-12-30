# Monta cena.jpg: foto original (sem IA na pele) + cenário desfocado, luz e grão unificados.
import numpy as np
from PIL import Image,ImageFilter
W,H=1080,1350
rs=Image.LANCZOS; G=ImageFilter.GaussianBlur
f=lambda im:np.asarray(im).astype(float)/255
# fundo: desfoque de lente, mais escuro e quente (casa com o flash da foto)
b=Image.open('fundo.jpg').convert('RGB').crop((0,0,1600,900)).resize((1510,850),rs)
b=b.crop((215,0,1295,850))
lin=f(b)**2.2
lum=lin.mean(2,keepdims=True); hot=np.clip((lum-.55)/.45,0,1)*(np.arange(1080)[None,:,None]<520)+np.clip((lum-.55)/.45,0,1)*(np.arange(1080)[None,:,None]>1000)
lin=lin*(1+5*hot**2)
lin=np.pad(lin,((14,14),(14,14),(0,0)),mode='edge')
acc=np.zeros_like(lin);n=0;R=13                     # desfoque em disco = bokeh real
for dy in range(-R,R+1,2):
    for dx in range(-R,R+1,2):
        if dx*dx+dy*dy<=R*R: acc+=np.roll(lin,(dy,dx),(0,1));n+=1
bg=np.ones((H,W,3)); bg[:850]=np.clip((acc/n)[14:-14,14:-14],0,1.3)**(1/2.2); bg[850:]=bg[849]
bg=bg**1.35*np.array([.97,.90,.79])
# pessoas: pixels da foto original, recorte só como máscara
w,h=1140,759; x,y=-20,150
o=Image.open('../../fotos/familia-original.jpg').convert('RGB').resize((w,h),rs)
a=Image.open('familia-recorte.png').getchannel('A').resize((w,h),rs).filter(G(.7))
p=f(o)
g=p.mean(2,keepdims=True); p=g+(p-g)*.86
p=p*np.array([1.03,.985,.90])
p=np.clip(p,0,1)**.80; p=p*.96+.025*np.array([1,.8,.55])
P=np.zeros((H,W,3));A=np.zeros((H,W,1))
P[y:y+h]=p[:,-x:-x+W]; A[y:y+h,:,0]=f(a)[:,-x:-x+W]
# sombra suave atrás e luz do fundo vazando na borda
Am=Image.fromarray((A[...,0]*255).astype('uint8'))
sh=f(Am.filter(G(30)))[...,None]; bg*=1-.22*sh
wrap=(1-f(Am.filter(G(7))))[...,None]*A
bb=np.dstack([f(Image.fromarray((np.clip(bg[...,i],0,1)*255).astype('uint8')).filter(G(22))) for i in range(3)])
P=1-(1-P)*(1-bb*wrap*.32)
im=bg*(1-A)+P*A
# névoa creme única sobre pessoas e fundo
yy=np.arange(H)[:,None,None]; t=np.clip((yy-610)/(880-610),0,1); t=t*t*(3-2*t)
cr=np.array([247,236,216])/255
im=im*(1-t)+cr*t
# poucos confetes nas bordas da área creme (sem os balões)
pl=f(Image.open('fundo.jpg').convert('RGB').resize((W,H),rs).filter(G(1.1)))
from PIL import ImageDraw
m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
for r in [(0,900,95,1140),(960,860,1080,994),(125,1190,330,1350),(615,1170,828,1350)]: d.rectangle(r,fill=255)
m=f(m.filter(G(9)))[...,None]
dif=np.abs(pl-np.array([244,226,197])/255).max(2,keepdims=True); k=np.clip((dif-.17)/.12,0,1)*m
im=im*(1-k)+pl*k
# vinheta e grão sobre tudo
gx=np.linspace(-1,1,W)[None,:,None]; im*=1-.10*gx**4*(1-t)
gr=np.random.default_rng(7).normal(0,1,(H,W,1)); gr=(gr+np.roll(gr,1,0)+np.roll(gr,1,1))/1.73
im+=gr*.006
Image.fromarray((np.clip(im,0,1)*255).astype('uint8')).save('cena.jpg',quality=95)
