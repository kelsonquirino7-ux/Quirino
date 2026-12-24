# Gera os HTML do carrossel. Depois: node ferramentas/render.js <pasta>/*.html
P='../../fotos/produtos/natal/'
def img(n,x,y,w,r=0): return f'<img class="prod" src="{P}{n}.png" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg)">'
PB,PC,PT,Q,V='panettone-bauducco-frutas-400g','chocottone-bauducco-908g','panettone-tommy-frutas-400g','queijo-reino-tina','vinho-pergola-tinto-suave-750ml'
def so(*l): return ''.join(f'<i class="sombra" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></i>' for x,y,w,h in l)
sombra={'01-capa':so((170,940,360,60),(560,940,360,60),(165,1105,300,50),(450,1115,180,50),(600,1090,310,50)),
'02-panettone-bauducco':so((245,1085,600,65)),'03-chocottone-bauducco':so((245,1085,600,65)),
'04-panettone-tommy':so((235,1095,610,65)),'05-queijo-reino-tina':so((240,1115,340,50),(470,1000,380,60)),
'06-vinho-pergola':so((410,1115,260,55))}
cards=[
('01-capa','Feliz','Natal','Que não falte amor, união e mesa farta<br>na casa de cada família.',
 img(PC,190,640,320)+img(PB,575,640,320)+img(V,458,520,164)+img(PT,175,850,290)+img(Q,605,850,295),''),
('02-panettone-bauducco','Panettone','Bauducco','Com frutas · 400 g',img(PB,265,555,550),''),
('03-chocottone-bauducco','Chocottone','Bauducco','Com gotas de chocolate · 908 g',img(PC,265,555,550),''),
('04-panettone-tommy','Panettone','Tommy','Com frutas · 400 g',img(PT,250,560,580),''),
('05-queijo-reino-tina','Queijo Reino','Tina','O sabor que completa a ceia',img(Q,240,550,600),''),
('06-vinho-pergola','Vinho','Pérgola','Tinto suave · 750 ml',img(V,451,480,178),'<p class="aviso">Beba com moderação. Venda proibida para menores de 18 anos.</p>'),
]
for f,a,b,s,p,x in cards:
    open(f+'.html','w').write(f'''<!doctype html><meta charset="utf-8"><meta name="tamanho" content="1080x1350"><link rel="stylesheet" href="../../../../ferramentas/fontes.css"><link rel="stylesheet" href="estilo.css">
<div class="fundo"></div><div class="brilho"></div><i class="fio"></i><img class="festao" src="../../identidade/natal/festao.png"><img class="estrela" src="../../identidade/natal/estrela.png"><img class="bola" src="../../identidade/natal/bola.png">
<div class="t"><b class="p">{a}</b><b class="o">{b}</b></div><p class="s">{s}</p>
{sombra[f]}{p}<img class="logo" src="../../identidade/logo-itamar-3d-transparente.png">{x}
''')
