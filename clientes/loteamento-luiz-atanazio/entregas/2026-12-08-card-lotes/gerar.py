# Gera card.html com a demarcação (SVG) a partir de piquetes.json.
# Uso: python3 gerar.py [modelo.tpl.html saida.html]  (padrão: card.tpl.html card.html)
# Ex.: python3 gerar.py  →  depois: node ../../../../ferramentas/render.js card.html
import json, sys
TPL,OUT=(sys.argv[1],sys.argv[2]) if len(sys.argv)>2 else ('card.tpl.html','card.html')
P=json.load(open('piquetes.json'))
F,A,B,M,R=P['cerca'],P['rua_esq'],P['rua_dir'],P['fundo'],P['lateral']
def pts(l): return ' '.join(f'{x},{y}' for x,y in l)
def cen(q): return sum(p[0] for p in q)/4, sum(p[1] for p in q)/4
lotes=[]
# Numeração: quadra da direita primeiro, depois a do meio e a da esquerda;
# em cada quadra conta de baixo (frente) para cima (fundo).
for i in range(9): lotes.append([M[i],R[i],R[i+1],M[i+1]])
for i in range(8): lotes.append([B[i],M[i],M[i+1],B[i+1]])
for i in range(8): lotes.append([F[i],A[i],A[i+1],F[i+1]])
svg=[]
svg.append(f'<polygon class="rua" points="{pts(A+B[::-1])}"/>')
mid=[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in zip(A,B)]
svg.append(f'<polyline class="eixo" points="{pts(mid)}"/>')
for n,q in enumerate(lotes,1):
    svg.append(f'<polygon class="lote" points="{pts(q)}"/>')
for n,q in enumerate(lotes,1):
    x,y=cen(q); h=min(abs(q[3][1]-q[0][1]),abs(q[2][1]-q[1][1]))
    s=max(15,min(34,h*0.62))
    svg.append(f'<g class="num" transform="translate({x:.0f} {y:.0f})"><circle r="{s*0.78:.1f}"/><text font-size="{s:.1f}" dy="{s*0.36:.1f}">{n}</text></g>')
# rótulo da rua
(x0,y0),(x1,y1)=mid[2],mid[5]
import math; ang=math.degrees(math.atan2(y1-y0,x1-x0))
cx,cy=(mid[3][0]+mid[4][0])/2,(mid[3][1]+mid[4][1])/2
svg.append(f'<g transform="translate({cx:.0f} {cy:.0f}) rotate({ang:.1f})"><rect class="tagrua" x="-62" y="-19" width="124" height="38" rx="19"/><text class="txtrua" dy="10">RUA</text></g>')
todos=F+A+B+M+R
for x,y in todos: svg.append(f'<circle class="piq" cx="{x}" cy="{y}" r="6.5"/>')
html=open(TPL).read().replace('<!--DEMARCACAO-->','\n'.join(svg))
open(OUT,'w').write(html); print(len(lotes),'lotes,',len(todos),'piquetes')
