# gera a camada animada (letterings 3D + emojis + brilhos) em RGBA cru, 1080x1920 @30fps, para o stdout
import sys,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,30
DUR=float(sys.argv[1]); LET=sys.argv[2]
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def lettering(n,w=900):
    im=Image.open(f'{LET}/{n}.png'); return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
ef=ImageFont.truetype(EMO,109)
def emoji(ch,size):
    im=Image.new('RGBA',(150,150)); ImageDraw.Draw(im).text((10,10),ch,font=ef,embedded_color=True)
    im=im.crop(im.getbbox()); return im.resize((size,int(im.height*size/im.width)),Image.LANCZOS)
# (inicio, fim, imagem, centro x, centro y, tipo)
L={k:lettering(k) for k in ['novidade','13conta','presentinho','obras','gestao','melhor']}
items=[
 (15.6,18.1,L['gestao'],540,1330,'let'),
 (27.6,30.2,L['13conta'],540,1330,'let'),
 (33.1,35.0,L['novidade'],540,1330,'let'),
 (35.0,37.9,L['presentinho'],540,1330,'let'),
 (38.5,40.6,L['obras'],540,1330,'let'),
 (71.8,74.2,L['13conta'],540,1330,'let'),
 (77.9,80.9,L['melhor'],540,1330,'let'),
 (3.6,5.3,emoji('❤️',190),870,560,'emo'),
 (6.3,8.7,emoji('🙏',200),200,560,'emo'),
 (18.2,20.2,emoji('🙏',200),860,560,'emo'),
 (27.8,30.2,emoji('💰',190),880,1080,'emo'),
 (33.2,35.0,emoji('🎉',190),190,1080,'emo'),
 (34.3,37.9,emoji('🎁',200),880,1080,'emo'),
 (38.6,40.6,emoji('🏗️',200),190,1080,'emo'),
 (50.2,52.4,emoji('🎄',210),860,600,'emo'),
 (53.5,55.2,emoji('⚖️',190),200,600,'emo'),
 (61.1,63.6,emoji('💪',200),860,600,'emo'),
 (66.4,68.2,emoji('🚀',200),200,600,'emo'),
 (72.0,74.2,emoji('💰',190),880,1080,'emo'),
 (78.0,80.9,emoji('🚀',190),190,1080,'emo'),
]
def back(t):  # easeOutBack
    c1=1.9;c3=c1+1; t=t-1; return 1+c3*t**3+c1*t**2
def star(d,x,y,r,col):
    k=r*0.28
    pts=[(x,y-r),(x+k,y-k),(x+r,y),(x+k,y+k),(x,y+r),(x-k,y+k),(x-r,y),(x-k,y-k)]
    d.polygon(pts,fill=col,outline=(0,0,0,255),width=4)
N=int(DUR*FPS)+1; out=sys.stdout.buffer
blank=bytes(W*H*4)
for f in range(N):
    t=f/FPS; act=[it for it in items if it[0]<=t<it[1]]
    if not act: out.write(blank); continue
    fr=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(fr)
    for a,b,img,cx,cy,kind in act:
        lt=t-a; rem=b-t
        tin=0.40 if kind=='let' else 0.35
        s=back(min(lt/tin,1)) if lt<tin else 1.0
        if rem<0.25: s*=max(rem/0.25,0)**1.5
        if s<=0.01: continue
        wob=math.sin(lt*5.5)
        rot=(-14*(1-min(lt/tin,1)) + 2.2*wob) if kind=='let' else (10*math.sin(lt*7))
        s*=1+0.025*math.sin(lt*9)
        dy=8*math.sin(lt*4) if kind=='let' else 18*math.sin(lt*5)-max(0,0.3-lt)*120
        im=img.resize((max(1,int(img.width*s)),max(1,int(img.height*s))),Image.BILINEAR).rotate(rot,resample=Image.BICUBIC,expand=True)
        fr.alpha_composite(im,(int(cx-im.width/2),int(cy+dy-im.height/2)))
        if kind=='let' and lt>0.3 and rem>0.25:   # brilhos piscando em volta
            for j,(ox,oy) in enumerate([(-400,-200),(410,-150),(-380,190),(390,230),(0,-300)]):
                ph=(lt*3.2+j*0.37)%1
                r=int(34*math.sin(ph*math.pi))
                if r>4: star(d,cx+ox,cy+oy+dy,r,(255,192,0,255) if j%2 else (255,255,255,255))
    out.write(fr.tobytes())
