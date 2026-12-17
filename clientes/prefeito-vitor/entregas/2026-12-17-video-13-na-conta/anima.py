# camada animada: letterings 3D (cores do Vitor) + emojis fora do rosto + brilhos. RGBA cru 1080x1920@30 no stdout
# uso: python3 anima.py DURACAO pasta_letterings rostos.json
import sys,math,json
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
DUR=float(sys.argv[1]); LET=sys.argv[2]; ROST=json.load(open(sys.argv[3]))
ROST={float(k):v for k,v in ROST.items() if v[2]>=350 and v[1]+v[3]/2<1100}
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
LCX,LCY,LW=540,1450,860
def lettering(n):
    im=Image.open(f'{LET}/{n}.png'); return im.resize((LW,int(im.height*LW/im.width)),Image.LANCZOS)
ef=ImageFont.truetype(EMO,109)
def emoji(ch,size=165):
    im=Image.new('RGBA',(150,150)); ImageDraw.Draw(im).text((10,10),ch,font=ef,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(im.height*size/im.width)),Image.LANCZOS)
import numpy as np
from scipy import ndimage as nd
L={k:lettering(k) for k in ['novidade','13conta','presentinho','obras','gestao','melhor']}
def mascara(im):
    a=np.array(im)[...,3]>100
    lab,n=nd.label(a); sz=nd.sum(a,lab,range(1,n+1))
    keep=np.isin(lab,[i+1 for i,v in enumerate(sz) if v>0.03*a.sum()])
    keep=nd.binary_dilation(keep,iterations=18)
    m=np.zeros((H,W),bool); x0=LCX-im.width//2; y0=LCY-im.height//2
    m[y0:y0+im.height,x0:x0+im.width]=keep; return m
MASK={k:mascara(v) for k,v in L.items()}
lets=[(15.6,18.1,'gestao'),(27.6,30.2,'13conta'),(33.1,35.0,'novidade'),(35.0,37.9,'presentinho'),
      (38.5,40.6,'obras'),(71.8,74.2,'13conta'),(77.9,80.9,'melhor')]
emos=[(3.6,5.4,'❤️🙏✨'),(6.3,8.7,'🙏🙌✨'),(15.6,18.1,'✅💪'),(18.2,20.2,'🙏✨'),
      (27.6,30.2,'💰💵🎉'),(33.1,35.0,'🎉🥳✨'),(35.0,37.9,'🎁🎀🎁'),(38.5,40.6,'🏗️🚧👷'),
      (50.2,52.4,'🎄🎅💰'),(53.5,55.2,'⚖️✅'),(55.4,56.9,'🤝💚'),(61.1,63.6,'💪🧠'),
      (66.4,68.2,'🚀📈'),(71.8,74.2,'💰💵🎉'),(77.9,80.9,'🚀📈💚')]
def split(s):
    out=[];i=0
    while i<len(s):
        c=s[i]; i+=1
        while i<len(s) and s[i] in '\ufe0f\u200d': i+=1
        out.append(c+('\ufe0f' if s[i-1:i]=='\ufe0f' else ''))
    return out
def face_boxes(a,b):
    bx=[v for t,v in ROST.items() if a-0.3<=t<=b+0.3]
    return [(x-20,y-0.30*h,x+w+20,y+h+0.10*h) for x,y,w,h in bx]
def hit(r,boxes): return any(not(r[2]<b[0] or r[0]>b[2] or r[3]<b[1] or r[1]>b[3]) for b in boxes)
CAND=[(x,y) for y in range(130,1661,35) for x in range(95,986,35)]
placed=[]
for a,b,s in emos:
    fb=face_boxes(a,b)
    act=[n for la,lb,n in lets if la<b and a<lb]
    obst=np.zeros((H,W),bool)
    for n in act: obst|=MASK[n]
    for R in ([85,72,62] if act else [95]):
        pts=[];scored=[]
        for x,y in CAND:
            r=(x-R,y-R,x+R,y+R)
            if hit(r,fb) or y+R>1715: continue
            if obst[max(0,y-R):y+R,max(0,x-R):x+R].any(): continue
            scored.append((abs(x-540)*0.5+abs(y-1300)*0.6,x,y))
        scored.sort()
        for sc,x,y in scored:
            if all((x-px)**2+(y-py)**2>(2.3*R)**2 for px,py in pts): pts.append((x,y))
            if len(pts)==len(split(s)): break
        if len(pts)>=2: break
    for k,(e,(x,y)) in enumerate(zip(split(s),pts)):
        placed.append((a+0.12*k,b,emoji(e,int(R*1.75)),x,y,'emo'))
    print(f'{a:5.1f} {s} -> {pts}',file=sys.stderr)
items=[(a,b,L[n],LCX,LCY,'let') for a,b,n in lets]+placed
def back(t):
    c1=1.9;c3=c1+1; t=t-1; return 1+c3*t**3+c1*t**2
def star(d,x,y,r,col):
    k=r*0.28
    d.polygon([(x,y-r),(x+k,y-k),(x+r,y),(x+k,y+k),(x,y+r),(x-k,y+k),(x-r,y),(x-k,y-k)],fill=col,outline=(0,0,0,255),width=4)
N=int(DUR*FPS)+1; out=sys.stdout.buffer; blank=bytes(W*H*4)
for f in range(N):
    t=f/FPS; act=[it for it in items if it[0]<=t<it[1]]
    if not act: out.write(blank); continue
    fr=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(fr)
    for a,b,img,cx,cy,kind in act:
        lt=t-a; rem=b-t; tin=0.40 if kind=='let' else 0.35
        s=back(min(lt/tin,1)) if lt<tin else 1.0
        if rem<0.25: s*=max(rem/0.25,0)**1.5
        if s<=0.01: continue
        rot=(-14*(1-min(lt/tin,1))+2.2*math.sin(lt*5.5)) if kind=='let' else 12*math.sin(lt*7+cx)
        s*=1+0.025*math.sin(lt*9)
        dy=8*math.sin(lt*4) if kind=='let' else 14*math.sin(lt*5+cy)
        im=img.resize((max(1,int(img.width*s)),max(1,int(img.height*s))),Image.BILINEAR).rotate(rot,resample=Image.BICUBIC,expand=True)
        fr.alpha_composite(im,(int(cx-im.width/2),int(cy+dy-im.height/2)))
        if kind=='let' and lt>0.3 and rem>0.25:
            for j,(ox,oy) in enumerate([(-380,-190),(390,-140),(-360,180),(370,220)]):
                ph=(lt*3.2+j*0.37)%1; r=int(32*math.sin(ph*math.pi))
                if r>4: star(d,cx+ox,cy+oy+dy,r,(10,165,20,255) if j%2 else (255,255,255,255))
    out.write(fr.tobytes())
