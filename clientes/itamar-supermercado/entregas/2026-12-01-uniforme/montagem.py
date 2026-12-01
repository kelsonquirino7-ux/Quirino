# Mockup do uniforme Itamar: logo oficial opaco, centralizado na parte superior das costas.
from PIL import Image
D='clientes/itamar-supermercado/entregas/2026-12-01-uniforme'
S=2  # amplia 2x para impressão
base=Image.open(D+'/mockup-original.jpg').convert('RGB')
# Recolore a camisa para as cores oficiais do logo (brief): vermelho #FF291E,
# amarelo #FFD302 e marrom #280E01 no lugar do preto. Mapa afim que leva as cores
# do mockup às oficiais e preserva sombras/dobras do tecido.
import numpy as np
src=np.array([[230,36,38],[252,204,60],[12,12,12],[255,255,255]],float)
tgt=np.array([[255,41,30],[255,211,2],[40,14,1],[255,255,255]],float)
M=np.linalg.solve(np.c_[src,np.ones(4)],tgt)          # 4x3
a=np.asarray(base).astype(float)
mx=a.max(2); mn=a.min(2); sat=(mx-mn)/(mx+1)
m=np.maximum(np.clip((sat-0.15)/0.2,0,1),np.clip((120-mx)/50,0,1))
m[:250]=0                                              # protege o título
rec=np.clip(np.c_[a.reshape(-1,3),np.ones(a.shape[0]*a.shape[1])]@M,0,255).reshape(a.shape)
a=a*(1-m[...,None])+rec*m[...,None]
base=Image.fromarray(a.round().astype('uint8'))
base=base.resize((base.width*S,base.height*S),Image.LANCZOS)
logo=Image.open('clientes/itamar-supermercado/identidade/logo-itamar-3d-transparente.png').convert('RGBA')
w=300*S; h=round(logo.height*w/logo.width)
logo=logo.resize((w,h),Image.LANCZOS)
cx,cy=1165*S,420*S   # centro horizontal das costas, parte superior (abaixo da gola)
out=base.copy(); out.paste(logo,(cx-w//2,cy-h//2),logo)
out.save(D+'/itamar-uniforme-costas.png')
W,H=3508,2480        # A4 deitado, 300 dpi
page=Image.new('RGB',(W,H),'white')
r=min((W-240)/out.width,(H-240)/out.height)
im=out.resize((round(out.width*r),round(out.height*r)),Image.LANCZOS)
page.paste(im,((W-im.width)//2,(H-im.height)//2))
page.save(D+'/itamar-uniforme.pdf','PDF',resolution=300,quality=95)
