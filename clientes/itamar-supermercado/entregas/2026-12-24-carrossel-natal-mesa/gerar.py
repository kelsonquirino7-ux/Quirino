# Gera os HTML do carrossel. Depois: node ferramentas/render.js <pasta>/*.html
P='../../fotos/produtos/natal/'
def img(n,x,y,w,r=0): return f'<img class="prod" src="{P}{n}.png" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)">'
# Capa: produto reduzido no tamanho exato e com nitidez reforçada (pasta capa/)
import os
from PIL import Image,ImageFilter,ImageEnhance
def nit(n,x,y,w):
    os.makedirs('capa',exist_ok=True); i=Image.open(P+n+'.png').convert('RGBA'); a=None
    i=i.resize((w,round(i.height*w/i.width)),Image.LANCZOS); a=i.getchannel('A')
    c=i.convert('RGB').filter(ImageFilter.UnsharpMask(1.1,95,2)); c=ImageEnhance.Contrast(c).enhance(1.06); c=ImageEnhance.Color(c).enhance(1.08)
    c.putalpha(a); c.save(f'capa/{n}.png')
    return f'<img class="prod" src="capa/{n}.png" style="left:{x}px;top:{y}px;width:{w}px">'
PB,PC,PT,Q,V='panettone-bauducco-frutas-400g','chocottone-bauducco-908g','panettone-tommy-frutas-400g','queijo-reino-tina','vinho-pergola-tinto-suave-750ml'
def so(*l): return ''.join(f'<i class="sombra" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></i>' for x,y,w,h in l)
sombra={'01-capa':so((110,960,410,60),(570,960,410,60),(100,1140,350,55),(440,1155,200,50),(630,1140,340,55)),
'02-panettone-bauducco':so((245,1085,600,65)),'03-chocottone-bauducco':so((245,1085,600,65)),
'04-panettone-tommy':so((235,1095,610,65)),'05-queijo-reino-tina':so((240,1115,340,50),(470,1000,380,60)),
'06-vinho-pergola':so((410,1115,260,55))}
cards=[
('01-capa','Feliz','Natal','Tudo para a sua ceia ficar completa você encontra aqui no Itamar.',
 nit(PC,122,598,380)+nit(PB,582,598,380)+nit(V,449,508,180)+nit(PT,104,830,346)+nit(Q,624,828,350),'<div class="chamada"><b>Antecipe suas compras!</b></div>'),
('02-panettone-bauducco','Panettone','Bauducco','Com frutas · 400 g',img(PB,265,555,550),''),
('03-chocottone-bauducco','Chocottone','Bauducco','Com gotas de chocolate · 908 g',img(PC,265,555,550),''),
('04-panettone-tommy','Panettone','Tommy','Com frutas · 400 g',img(PT,250,560,580),''),
('05-queijo-reino-tina','Queijo Reino','Tina','O sabor que completa a ceia',img(Q,240,550,600),''),
('06-vinho-pergola','Vinho','Pérgola','Tinto suave · 750 ml',img(V,451,480,178),'<p class="aviso">Beba com moderação. Venda proibida para menores de 18 anos.</p>'),
]
for f,a,b,s,p,x in cards:
    open(f+'.html','w').write(f'''<!doctype html><meta charset="utf-8"><meta name="tamanho" content="1080x1350"><link rel="stylesheet" href="../../../../ferramentas/fontes.css"><link rel="stylesheet" href="estilo.css"><body class="c{f[:2]}">
<div class="fundo"></div><div class="brilho"></div><i class="fio"></i><img class="festao" src="../../identidade/natal/festao.png"><img class="estrela" src="../../identidade/natal/estrela.png"><img class="bola" src="../../identidade/natal/bola.png">
<div class="t"><b class="p">{a}</b><b class="o">{b}</b></div><p class="s">{s}</p>
{sombra[f]}{p}<img class="logo" src="../../identidade/logo-itamar-3d-transparente.png">{x}
''')
