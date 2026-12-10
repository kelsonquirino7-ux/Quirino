"""Aplica o brasão oficial + textos nas imagens geradas. Rodar desta pasta: python3 fontes/aplicar_brasao.py"""
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy import ndimage as nd
F="/home/user/Quirino/ferramentas/fontes/ttf/"; NAVY=(0,47,103)
L1="PREFEITURA DE SANTANÓPOLIS"; L2="SECRETARIA DE EDUCAÇÃO"
br=Image.open("../../identidade/brasao-colorido.png").convert("RGBA")
# fonte, caixa do brasão gerado pela IA (x0,x1,y0,y1), novo topo do brasão (None = mesmo lugar)
JOBS={"v1-faixas":("fontes/v1-faixas-careca-magnific.jpg",(1271,1418,465,613),410,"tecido"),
      "v2-onda":("fontes/v2-onda-corrigida.jpg",(1261,1400,394,531),None,"liso"),
      "v3-raglan":("fontes/v3-raglan-careca-magnific.jpg",(1264,1409,525,670),None,"liso")}
def font(name,size): return ImageFont.truetype(F+name,size)
for n,(src,(x0,x1,y0,y1),top,modo) in JOBS.items():
    a=np.array(Image.open(src).convert("RGB")).astype(float)
    cx,cy=(x0+x1)/2,(y0+y1)/2; d=int(max(x1-x0,y1-y0)*1.06)
    tone=np.median(a[int(cy-10):int(cy+10),int(x1+20):int(x1+40)].reshape(-1,3),0)
    H,W=a.shape[:2]; yy,xx=np.ogrid[:H,:W]
    hole=((xx-cx)**2+(yy-cy)**2)<=(d/2+10)**2; known=(~hole).astype(float); s=25
    smooth=np.stack([nd.gaussian_filter(a[...,c]*known,s) for c in range(3)],-1)/np.maximum(nd.gaussian_filter(known,s),1e-6)[...,None]
    src2=np.roll(a,220,1); tex=src2-np.stack([nd.gaussian_filter(src2[...,c],s) for c in range(3)],-1)
    m=nd.gaussian_filter(hole.astype(float),2)[...,None]
    fill=(smooth+tex*0.8) if modo=="tecido" else tone
    a=a*(1-m)+fill*m
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    if top is not None: cy=top+d/2
    arr=np.array(br.resize((d,d),Image.LANCZOS)).astype(float); arr[...,:3]*=tone/255
    b=Image.fromarray(arr.astype('uint8')); im.paste(b,(int(cx-d/2),int(cy-d/2)),b)
    dr=ImageDraw.Draw(im)
    f1=font("exo-2-latin-800-normal.ttf",int(d*0.10)); f2=font("exo-2-latin-700-normal.ttf",int(d*0.08))
    y=cy+d/2+7; dr.text((cx,y),L1,font=f1,fill=NAVY,anchor="mt")
    y+=f1.getbbox(L1)[3]+5; dr.text((cx,y),L2,font=f2,fill=NAVY,anchor="mt")
    im.save(f"exportados/{n}.jpg",quality=92)
    im.crop((int(cx-d*1.1),int(cy-d*0.65),int(cx+d*1.1),int(y+40))).save(f"/tmp/claude-0/s/449110476386/scratchpad/{n}-z.png")
    print(n,"largura linha 1:",int(f1.getlength(L1)),"px; brasão",d)
