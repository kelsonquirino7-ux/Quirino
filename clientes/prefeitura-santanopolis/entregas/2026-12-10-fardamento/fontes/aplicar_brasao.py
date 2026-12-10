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
      "v3-raglan":("fontes/v3-raglan-careca-magnific.jpg",(1264,1409,525,670),None,"liso"),
      "v4-arcos":("fontes/v4-arcos-magnific.jpg",(1270,1417,497,645),None,"tecido")}
def font(name,size): return ImageFont.truetype(F+name,size)
for n,(src,(x0,x1,y0,y1),top,modo) in JOBS.items():
    a=np.array(Image.open(src).convert("RGB")).astype(float)
    cx,cy=(x0+x1)/2,(y0+y1)/2; d=int(max(x1-x0,y1-y0)*1.06)
    tone=np.median(a[int(cy-10):int(cy+10),int(x1+20):int(x1+40)].reshape(-1,3),0)
    if modo=="tecido": tone=np.percentile(a[int(y0):int(y1),int(x0-120):int(x0-20)].reshape(-1,3),75,0)
    H,W=a.shape[:2]; yy,xx=np.ogrid[:H,:W]
    hole=((xx-cx)**2+(yy-cy)**2)<=(d/2+10)**2; whit=(a.min(2)>175)&((a.max(2)-a.min(2))<20); known=((~hole)&whit).astype(float); s=18
    smooth=np.stack([nd.gaussian_filter(a[...,c]*known,s) for c in range(3)],-1)/np.maximum(nd.gaussian_filter(known,s),1e-6)[...,None]
    src2=np.roll(a,(-260,0),(0,1)) if n=="v4-arcos" else np.roll(a,220,1); tex=src2-np.stack([nd.gaussian_filter(src2[...,c],s) for c in range(3)],-1)
    m=nd.gaussian_filter(hole.astype(float),2)[...,None]
    fill=(smooth+tex*0.8) if modo=="tecido" else tone
    a=a*(1-m)+fill*m
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    if top is not None: cy=top+d/2
    arr=np.array(br.resize((d,d),Image.LANCZOS)).astype(float); arr[...,:3]*=tone/255
    b=Image.fromarray(arr.astype('uint8')); im.paste(b,(int(cx-d/2),int(cy-d/2)),b)
    dr=ImageDraw.Draw(im)
    # bloco de texto com a largura do brasão (diâmetro d), desenhado em 4x e reduzido
    K=4; D=d*K
    def fit(name,text,track):
        sz=400
        while True:
            f=font(name,sz); w=f.getlength(text)+track*sz*(len(text)-1)
            if w<=D: return f,sz
            sz-=1
    f1,s1=fit("exo-2-latin-800-normal.ttf",L1,0.02)
    f2,s2=fit("exo-2-latin-700-normal.ttf",L2,0.12)
    h1=f1.getbbox("PÓ")[3]; h2=f2.getbbox("ÇÃ")[3]; g=round(D*0.03)
    layer=Image.new("RGBA",(D,h1+g+h2+K*4),(0,0,0,0)); ld=ImageDraw.Draw(layer)
    def line(f,sz,text,track,y):
        ws=[f.getlength(c) for c in text]; gap=(D-sum(ws))/(len(text)-1)
        x=0
        for c,w in zip(text,ws):
            ld.text((x,y),c,font=f,fill=NAVY+(255,),anchor="ls"); x+=w+gap
    asc1=f1.getmetrics()[0]; line(f1,s1,L1,0.02,f1.getbbox("P")[3]-f1.getbbox("P")[1]+ (h1-(f1.getbbox("P")[3]-f1.getbbox("P")[1])))
    line(f2,s2,L2,0.12,h1+g+(f2.getbbox("S")[3]-f2.getbbox("S")[1])+(h2-(f2.getbbox("ÇÃ")[3]-f2.getbbox("S")[1]))*0)
    small=layer.resize((d,layer.height//K),Image.LANCZOS)
    im.paste(small,(int(cx-d/2),int(cy+d/2+round(d*0.06))),small)
    y=cy+d/2+small.height
    im.save(f"exportados/{n}.jpg",quality=92)
    im.crop((int(cx-d*1.1),int(cy-d*0.65),int(cx+d*1.1),int(y+40))).save(f"/tmp/claude-0/s/449110476386/scratchpad/{n}-z.png")
    print(n,"brasão",d)
