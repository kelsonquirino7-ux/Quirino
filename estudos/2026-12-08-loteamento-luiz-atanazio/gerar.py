# Gera planta.html (Loteamento Luiz Atanázio) a partir das medidas do croqui de campo.
# Orientação igual à foto do drone: Estrada do Rodeador embaixo, estrada lateral à esquerda,
# cerca em cima, vizinho (casa) à direita. Medidas em metros. "c" = leitura a conferir.
import math, html

# Quadra 1 (frente para a Estrada do Rodeador): L1..L10 da esquerda p/ direita
r1x = [0, 9, 18, 28, 38, 48, 58, 68, 78, 88]
r1d = [24.80, 23.90, 24.10, 24.30, 24.40, 24.70, 24.90, 25.10, 25.30, 25.80]
L10_lat_dir, L10_fundo = 27.50, 7.20
# Quadra 2 (frente para a Rua de 6 m): L11..L19
r2d = [20.00, 20.40, 20.90, 21.10, 21.20, 21.30, 22.20, 22.40, 22.60, 22.40]
r2c = {2, 3, 4}          # índices com leitura duvidosa
RUA = 6.0
# Quadra 3 (frente para a Rua, fundo na cerca): L20..L28
r3fx = [0, 9, 19, 29, 39, 49, 59, 69, 79, 88.6]
r3bx = [0, 9, 18, 28, 38, 48, 58, 68, 76, 84]
r3d = [18.70, 18.90, 18.90, 18.80, 18.90, 19.10, 19.30, 19.60, 20.20, 21.20]
r3c = {2, 4, 5, 6}

P = lambda x, y: (x, y)
lots = []  # (nome, poligono, frente, fundo, lat_esq, lat_dir, duvidas)

# Quadra 1
for i in range(9):
    a, b = r1x[i], r1x[i + 1]
    lots.append((f"L{i+1}", [P(a, 0), P(b, 0), P(b, r1d[i + 1]), P(a, r1d[i])],
                 b - a, b - a, r1d[i], r1d[i + 1], set()))
y10 = math.sqrt(L10_lat_dir**2 - 2.8**2)
lots.append(("L10", [P(88, 0), P(98, 0), P(88 + L10_fundo, y10), P(88, r1d[9])],
             10, L10_fundo, r1d[9], L10_lat_dir, set()))

# Quadra 2 (fundo encosta no fundo da quadra 1)
rua_lo = [(r1x[i], r1d[i] + r2d[i]) for i in range(10)]
for i in range(9):
    a, b = r1x[i], r1x[i + 1]
    d = {k for k in (i, i + 1) if k in r2c}
    lots.append((f"L{i+11}", [P(a, r1d[i]), P(b, r1d[i + 1]), P(b, rua_lo[i + 1][1]), P(a, rua_lo[i][1])],
                 b - a, b - a, r2d[i], r2d[i + 1], d))

def rua_y(x, up=0):
    pts = rua_lo
    if x <= pts[0][0]: return pts[0][1] + up
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x <= x2: return y1 + (y2 - y1) * (x - x1) / (x2 - x1) + up
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    return y2 + (y2 - y1) * (x - x2) / (x2 - x1) + up

# Quadra 3
f = [(x, rua_y(x, RUA)) for x in r3fx]
bk = [(r3bx[i], f[i][1] + r3d[i]) for i in range(10)]
fr3 = [9, 10, 10, 10, 10, 10, 10, 10, 9.6]
fu3 = [9, 9, 10, 10, 10, 10, 10, 8, 8]
for i in range(9):
    d = {k for k in (i, i + 1) if k in r3c}
    lots.append((f"L{i+20}", [f[i], f[i + 1], bk[i + 1], bk[i]], fr3[i], fu3[i], r3d[i], r3d[i + 1], d))

def area(poly):
    s = 0
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]): s += x1 * y2 - x2 * y1
    return abs(s) / 2

# Limite externo
x_rua_dir = 88 + L10_fundo - 2.8 / y10 * (rua_y(95) - y10)
contorno = [P(0, 0), P(98, 0), P(88 + L10_fundo, y10), P(x_rua_dir, rua_y(x_rua_dir)),
            P(x_rua_dir - 0.6, rua_y(x_rua_dir, RUA)), bk[9], bk[0]]
remanescentes = [
    [P(88, r1d[9]), P(88 + L10_fundo, y10), P(x_rua_dir, rua_y(x_rua_dir)), P(88, rua_lo[9][1])],
    [f[9], P(x_rua_dir - 0.6, rua_y(x_rua_dir, RUA)), bk[9]],
]

# ---------- desenho ----------
S = 11.5; OX, OY = 110, 1060
def T(p): return (OX + p[0] * S, OY - p[1] * S)
def pts(poly): return " ".join(f"{T(p)[0]:.1f},{T(p)[1]:.1f}" for p in poly)
def mid(a, b): return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
fmt = lambda v: f"{v:.2f}".replace(".", ",")
fm = lambda v: (f"{v:g}" if v == int(v) else fmt(v)).replace(".", ",")

svg = []
add = svg.append
# estradas
add(f'<rect x="{OX-80}" y="{OY+8}" width="{98*S+160}" height="70" fill="#E8D9C2"/>')
add(f'<text x="{OX+49*S}" y="{OY+52}" class="via">ESTRADA DO RODEADOR</text>')
add(f'<rect x="{OX-80}" y="{OY-82*S}" width="70" height="{82*S+78}" fill="#E8D9C2"/>')
add(f'<text transform="translate({OX-40},{OY-38*S}) rotate(-90)" class="via">ESTRADA LATERAL [PREENCHER NOME]</text>')
# contorno + remanescentes + rua
add(f'<polygon points="{pts(contorno)}" fill="#F4F1EA" stroke="#0B1033" stroke-width="4"/>')
for r in remanescentes:
    add(f'<polygon points="{pts(r)}" fill="url(#hach)" stroke="#0B1033" stroke-width="1.5"/>')
rua = rua_lo + [(x_rua_dir, rua_y(x_rua_dir)), (x_rua_dir - 0.6, rua_y(x_rua_dir, RUA))] + \
      [(x, rua_y(x, RUA)) for x in reversed(r3fx)]
add(f'<polygon points="{pts(rua)}" fill="#D9CDB8" stroke="#0B1033" stroke-width="2"/>')
add(f'<text x="{T((30,0))[0]}" y="{T((0,rua_y(30,3)))[1]+9}" class="rua">RUA PROJETADA · 6 m</text>')

for nome, poly, fr, fu, le, ld, duv in lots:
    q = int(nome[1:])
    cor = "#FFFFFF" if q <= 10 else ("#EEF2FF" if q <= 19 else "#F2FBF6")
    add(f'<polygon points="{pts(poly)}" fill="{cor}" stroke="#0B1033" stroke-width="2"/>')
    cx = sum(p[0] for p in poly) / 4; cy = sum(p[1] for p in poly) / 4
    X, Y = T((cx, cy))
    add(f'<text x="{X}" y="{Y-4}" class="lote">{nome}</text>')
    add(f'<text x="{X}" y="{Y+16}" class="area">{fmt(area(poly))} m²</text>')
    # cotas: frente (lado de baixo do polígono na quadra 1/2, topo na 3)
    if q <= 10:   fa, fb, ba, bb = poly[0], poly[1], poly[3], poly[2]
    elif q <= 19: fa, fb, ba, bb = poly[3], poly[2], poly[0], poly[1]
    else:         fa, fb, ba, bb = poly[0], poly[1], poly[3], poly[2]
    m = T(mid(fa, fb)); dy = 14 if q <= 10 else (-6 if q <= 19 else 14)
    add(f'<text x="{m[0]}" y="{m[1]+dy}" class="cota">{fm(fr)}</text>')
    m = T(mid(ba, bb)); dy = -6 if q <= 10 else (14 if q <= 19 else -6)
    if q != 10: add(f'<text x="{m[0]}" y="{m[1]+dy}" class="cota fundo">{fm(fu)}</text>')
    else: add(f'<text x="{m[0]-6}" y="{m[1]-6}" class="cota fundo">{fm(fu)}</text>')

# cotas laterais (uma por divisa)
def lateral(a, b, v, duv):
    m = T(mid(a, b))
    c = " duv" if duv else ""
    add(f'<text transform="translate({m[0]+14},{m[1]}) rotate(-90)" class="lat{c}">{fmt(v)}{"*" if duv else ""}</text>')
for i in range(10):
    x = r1x[i]; lateral((x, 0), (x, r1d[i]), r1d[i], False)
    lateral((x, r1d[i]), (x, rua_lo[i][1]), r2d[i], i in r2c)
    lateral(f[i], bk[i], r3d[i], i in r3c)
m = T(mid((98, 0), (88 + L10_fundo, y10)))
add(f'<text transform="translate({m[0]+12},{m[1]}) rotate(-84)" class="lat">27,50</text>')

# legendas externas
add(f'<text x="{OX+42*S}" y="{T((0,bk[5][1]))[1]-62}" class="viz">CERCA · divisa com vegetação</text>')
add(f'<text transform="translate({OX+101*S},{OY-38*S}) rotate(-90)" class="viz">VIZINHO (casa)</text>')
X, Y = T((93.5, 38)); add(f'<text x="{X}" y="{Y}" class="rem">remanescente</text>')
# norte (croqui: N à direita c/ estrada no alto → aqui N à esquerda)
nx, ny = OX + 6 * S, OY - 86 * S
add(f'<g transform="translate({nx},{ny})"><circle r="30" fill="#fff" stroke="#0B1033" stroke-width="2"/>'
    f'<polygon points="-24,0 10,-9 10,9" fill="#2B4BFF"/><text x="-44" y="7" class="n">N</text></g>')
# escala
sx, sy = OX + 60 * S, OY - 86 * S
add(f'<g><rect x="{sx}" y="{sy}" width="{10*S}" height="8" fill="#0B1033"/>'
    f'<rect x="{sx+10*S}" y="{sy}" width="{10*S}" height="8" fill="#fff" stroke="#0B1033"/>'
    f'<text x="{sx}" y="{sy-8}" class="esc">0</text><text x="{sx+10*S}" y="{sy-8}" class="esc">10</text>'
    f'<text x="{sx+20*S}" y="{sy-8}" class="esc">20 m</text></g>')

# tabela
total = 0; linhas = []
for nome, poly, fr, fu, le, ld, duv in sorted(lots, key=lambda l: int(l[0][1:])):
    a = area(poly); total += a; q = int(nome[1:])
    qd = "Estrada" if q <= 10 else ("Rua" if q <= 19 else "Rua")
    flag = " *" if duv else ""
    linhas.append(f"<tr><td><b>{nome}</b></td><td>{qd}</td><td>{fm(fr)}</td><td>{fm(fu)}</td>"
                  f"<td>{fmt(le)}</td><td>{fmt(ld)}</td><td>{fmt(a)}{flag}</td></tr>")

doc = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="tamanho" content="2400x1300"><title>Loteamento Luiz Atanázio — planta</title>
<link rel="stylesheet" href="../../ferramentas/fontes.css">
<style>
body{{margin:0;width:2400px;height:1300px;background:#fff;font-family:Inter;color:#0B1033}}
.wrap{{display:flex;height:100%}}
.planta{{width:1420px;position:relative}}
h1{{font:800 34px Montserrat;margin:28px 0 0 40px}} .sub{{margin:4px 0 0 40px;font-size:17px}}
svg text{{font-family:Inter}}
.via{{font:700 20px 'Space Grotesk';letter-spacing:3px;text-anchor:middle;fill:#5B4630}}
.rua{{font:700 18px 'Space Grotesk';letter-spacing:4px;text-anchor:middle;fill:#0B1033}}
.lote{{font:800 22px Montserrat;text-anchor:middle;fill:#0B1033}}
.area{{font:600 13px Inter;text-anchor:middle;fill:#1E2A6B}}
.cota{{font:600 13px Inter;text-anchor:middle;fill:#0B1033}} .fundo{{fill:#4A4F6A}}
.lat{{font:600 13px Inter;text-anchor:middle;fill:#0B1033}} .duv{{fill:#B3261E;font-weight:600}}
.viz{{font:600 17px 'Space Grotesk';letter-spacing:2px;text-anchor:middle;fill:#4A4F6A}}
.rem{{font:600 11px Inter;text-anchor:middle;fill:#4A4F6A}}
.n{{font:800 22px Montserrat;fill:#0B1033}} .esc{{font:600 13px Inter;text-anchor:middle}}
.lado{{width:980px;padding:24px 36px 0 0;box-sizing:border-box}}
table{{border-collapse:collapse;width:100%;font-size:20px}}
th{{background:#0B1033;color:#fff;font-weight:600;padding:9px 8px;font-size:17px;text-align:right}}
td{{padding:8px 8px;border-bottom:1px solid #DDE2F0;text-align:right}}
th:nth-child(-n+2),td:nth-child(-n+2){{text-align:left}}
tr.tot td{{font-weight:600;border-top:2px solid #0B1033}}
.notas{{font-size:15px;line-height:1.4;margin-top:10px}}
.fotos{{display:flex;gap:12px;margin-top:12px}} .fotos img{{height:190px;border:1px solid #ccc}}
.fotos div{{font-size:12px}}
</style></head><body><div class="wrap">
<div class="planta"><h1>LOTEAMENTO LUIZ ATANÁZIO</h1>
<div class="sub">Planta dos lotes · Estrada do Rodeador · 28 lotes · 3 quadras · rua projetada de 6 m</div>
<svg width="1420" height="1180" viewBox="0 -40 1420 1180">
<defs><pattern id="hach" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="8" height="8" fill="#F4F1EA"/><line x1="0" y1="0" x2="0" y2="8" stroke="#9AA0B8" stroke-width="2"/></pattern></defs>
{''.join(svg)}</svg></div>
<div class="lado">
<table><tr><th>Lote</th><th>Frente p/</th><th>Frente (m)</th><th>Fundo (m)</th><th>Lat. esq. (m)</th><th>Lat. dir. (m)</th><th>Área aprox. (m²)</th></tr>
{''.join(linhas)}
<tr class="tot"><td>Total</td><td>28 lotes</td><td></td><td></td><td></td><td></td><td>{fmt(total)}</td></tr></table>

</div></div></body></html>"""
open("planta.html", "w").write(doc)
print("total", round(total, 1))

# ---- versões separadas: só o desenho e só a tabela ----
css = doc[doc.index("<style>"):doc.index("</style>") + 8]
cab = '<link rel="stylesheet" href="../../ferramentas/fontes.css">'
svg_body = doc[doc.index('<defs>'):doc.index('</svg>')]
VB = (25, 110, 1270, 1030); W = 1300
k = W / VB[2]; Hs = VB[3] * k; e10 = 10 * S * k
leg = "".join(f'<div class="lg"><i style="background:{c}"></i>{t}</div>' for c, t in [
    ("#FFFFFF", "L1 a L10 · frente para a Estrada do Rodeador"),
    ("#EEF2FF", "L11 a L19 · frente para a rua projetada"),
    ("#F2FBF6", "L20 a L28 · frente para a rua projetada"),
    ("url(#x)", "")][:3])
open("planta-desenho.html", "w").write(
    f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="tamanho" content="1754x1240">'
    f'<title>Loteamento Luiz Atanázio — planta</title>{cab}{css}'
    '<style>body{width:1754px!important;height:1240px!important}.pg{display:flex;height:100%;padding:50px 40px 40px 56px;box-sizing:border-box;gap:34px}'
    '.col{width:360px;display:flex;flex-direction:column}.col h1{margin:0;font-size:40px;line-height:1.08}'
    '.col .sub{margin:14px 0 0;font-size:19px;line-height:1.5}.dados{margin-top:34px;font-size:19px;line-height:1.7}'
    '.dados b{font-size:30px;font-family:Montserrat;font-weight:800;display:block;line-height:1.1}'
    '.lg{display:flex;align-items:center;gap:10px;font-size:16px;margin-top:10px}.lg i{width:30px;height:20px;border:2px solid #0B1033;flex:none}'
    '.ns{margin-top:auto}.ns .esc{font:600 15px Inter}.des{flex:1;display:flex;align-items:center}</style></head><body><div class="pg">'
    '<div class="col"><h1>LOTEAMENTO<br>LUIZ ATANÁZIO</h1><div class="sub">Planta dos lotes<br>Estrada do Rodeador</div>'
    f'<div class="dados"><b>28 lotes</b>3 quadras · rua projetada de 6 m<br>Área total dos lotes: <b>{fmt(total)} m²</b></div>'
    f'<div style="margin-top:28px">{leg}</div>'
    f'<div class="ns"><svg width="300" height="150"><g transform="translate(60,50)"><circle r="34" fill="#fff" stroke="#0B1033" stroke-width="2"/>'
    '<polygon points="-27,0 11,-10 11,10" fill="#2B4BFF"/><text x="-56" y="8" class="n">N</text></g>'
    f'<rect x="10" y="118" width="{e10}" height="9" fill="#0B1033"/><rect x="{10+e10}" y="118" width="{e10}" height="9" fill="#fff" stroke="#0B1033"/>'
    f'<text x="10" y="110" class="esc" text-anchor="middle">0</text><text x="{10+e10}" y="110" class="esc" text-anchor="middle">10</text>'
    f'<text x="{10+2*e10}" y="110" class="esc" text-anchor="middle">20 m</text></svg></div></div>'
    f'<div class="des"><svg width="{W}" height="{Hs:.0f}" viewBox="{VB[0]} {VB[1]} {VB[2]} {VB[3]}">{svg_body}</svg></div>'
    '</div></body></html>')
tb = doc[doc.index('<table>'):doc.index('</table>') + 8]
open("planta-tabela.html", "w").write(
    f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="tamanho" content="1240x1754">'
    f'<title>Loteamento Luiz Atanázio — tabela de lotes</title>{cab}{css}'
    '<style>body{width:1240px!important;height:1754px!important}.pg{padding:70px 80px}'
    'h1{margin:0}.sub{margin:6px 0 34px 0;font-size:20px}table{font-size:23px}'
    'th{font-size:20px;padding:14px 12px}td{padding:10.5px 12px}</style></head><body><div class="pg">'
    '<h1>LOTEAMENTO LUIZ ATANÁZIO</h1><div class="sub">Tabela de lotes · Estrada do Rodeador · 28 lotes</div>'
    f'{tb}</div></body></html>')
