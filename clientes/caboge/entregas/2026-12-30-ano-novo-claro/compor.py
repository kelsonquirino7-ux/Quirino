# Gera parede.jpg (parede clara com luz de janela) e familia.png (foto original tratada, sem IA na pele)
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
W,H=1080,1350; G=ImageFilter.GaussianBlur
f=lambda im:np.asarray(im).astype(float)/255
u8=lambda a:Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8'))
rng=np.random.default_rng(3)
# --- pessoas
w,h=1250,832; x,y=-72,518
o=Image.open('../../fotos/familia-original.jpg').convert('RGB').resize((w,h),Image.LANCZOS)
al=Image.open('mascara.png').getchannel('A').resize((w,h),Image.LANCZOS)
al=al.filter(G(.7)); a=f(al)[...,None]
p=f(o)
q=p[125:180,1000:1070]; yl=((q[...,1]-q[...,2]>.11)&(q[...,0]-q[...,1]<.14))   # risco amarelo do painel sobre o cabelo
yl=f(u8(yl*1.).filter(ImageFilter.MaxFilter(3)).filter(G(.8)))[...,None]*(np.arange(125,180)[:,None,None]<172); q[:]=q*(1-yl)+np.array([.20,.16,.14])*yl
# contorno: troca a cor contaminada do fundo escuro pela cor de dentro
core=f(al.filter(ImageFilter.MinFilter(5)))[...,None]>.98
num=np.dstack([f(u8(p[...,i:i+1][...,0]*core[...,0]).filter(G(3))) for i in range(3)]); den=f(u8(core[...,0]*1.).filter(G(3)))[...,None]
inn=np.where(den>.03,num/np.maximum(den,.03),p); low=np.clip((np.arange(h)[:,None,None]-300)/30,0,1)*.65   # nunca mexer no cabelo/rosto
p=np.where(core,p,p*(1-low)+inn*low)
g=p.mean(2,keepdims=True); p=g+(p-g)*.80
p=np.clip(p*np.array([1.03,1.,.95]),0,1)**.84
p=p*.985+np.array([1,.9,.8])*.012
full=np.zeros((H,W)); full[y:]=a[:H-y,-x:-x+W,0]
soft=1-f(u8(full).filter(G(9))); wr=(soft*full)[y:,:,None]
P=p[:H-y,-x:-x+W]; P=1-(1-P)*(1-np.array([1,.92,.82])*wr*.10)
can=np.zeros((H,W,4)); can[y:,:,:3]=P; can[...,3]=full
u8(can).save('familia.png')
# --- parede
yy,xx=np.mgrid[0:H,0:W]
c1,c2=np.array([240,232,222])/255,np.array([214,199,184])/255
t=np.clip(np.hypot((xx-760)/1000,(yy-330)/1250),0,1)[...,None]
wall=c1*(1-t)+c2*t
m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m)               # luz de janela projetada
sk=lambda X,Y:(X-.34*Y+170,Y+.16*X-90)
for i in range(2):
    for j in range(3):
        X0,Y0=430+i*285,40+j*265
        d.polygon([sk(X0,Y0),sk(X0+255,Y0),sk(X0+255,Y0+238),sk(X0,Y0+238)],fill=255)
lt=f(m.filter(G(13)))[...,None]; wall=1-(1-wall)*(1-lt*np.array([.62,.52,.36]))
sm=Image.fromarray((full*255).astype('uint8'))
s1=np.roll(f(sm.filter(G(16))),(14,16),(0,1)); s1[:20]=0; s2=f(sm.filter(G(60)))
wall*=(1-(.16*s1+.10*s2)[...,None]*np.array([.8,.95,1.1]))
wall+=rng.normal(0,.006,(H,W,1))
u8(wall).save('parede.jpg',quality=95)
