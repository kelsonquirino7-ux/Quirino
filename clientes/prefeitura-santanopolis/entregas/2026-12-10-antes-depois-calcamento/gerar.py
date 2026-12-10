# Gera os 6 slides do carrossel "antes x depois" (trend "Essa foto não ficou boa...").
# Uso: python3 gerar.py && node ../../../../ferramentas/render.js slide-*.html
# Troque LOCAL por bairro/rua de cada par quando o cliente enviar.
import pathlib
AQUI = pathlib.Path(__file__).parent
FOTOS = "../../fotos/obras/2026-12-10-calcamento-"
PARES = [  # (rua, local, posição da foto antes, posição da foto depois)
    ("rua1", "SANTANÓPOLIS", "45% 60%", "50% 50%"),
    ("rua2", "SANTANÓPOLIS", "50% 50%", "50% 50%"),
    ("rua3", "SANTANÓPOLIS", "50% 50%", "50% 50%"),
]
BASE = """<!doctype html><meta charset="utf-8"><meta name="tamanho" content="1080x1350">
<link rel="stylesheet" href="../../../../ferramentas/fontes.css">
<style>
:root{--azul:#002F67;--ceu:#2F7FD6;--amarelo:#FFD23F}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Anton,sans-serif;text-transform:uppercase}
.foto{position:absolute;inset:0;background-size:cover}
.foto::after{content:"";position:absolute;inset:0;background:linear-gradient(#0000 80%,#0004)}
.emo{position:absolute;filter:drop-shadow(0 6px 8px #0004)}
.logo{position:absolute;left:50%;bottom:44px;transform:translateX(-50%);width:250px;filter:drop-shadow(0 3px 8px #0008)}
.bloco{position:absolute;left:0;right:0;top:36px;display:flex;flex-direction:column;align-items:center}
.caixa{position:relative;display:flex;flex-direction:column;align-items:center}
.l{display:inline-block;line-height:1;padding:12px 20px 9px}
.l1{background:var(--ceu);color:#fff;font-size:122px}
.l1 b{color:var(--amarelo);font-weight:400}
.l2{background:var(--azul);color:#fff;font-size:178px;margin-top:-1px}
.l3{background:var(--amarelo);color:var(--azul);font-size:86px;margin-top:-1px}
.pin{margin-top:18px;display:flex;align-items:center;gap:12px;background:var(--ceu);border-radius:14px;padding:6px 22px 6px 6px;color:#fff;font-size:40px;box-shadow:0 6px 16px #0004}
.pin i{width:52px;height:52px;border-radius:10px;background:#fff;display:grid;place-items:center}
.bolha{position:relative;background:#fff;border-radius:18px;padding:6px 14px;display:flex;gap:2px;box-shadow:0 6px 16px #0003;margin-bottom:2px}
.bolha img{width:64px}
.bolha::after{content:"";position:absolute;left:44px;bottom:-18px;border:11px solid transparent;border-top:11px solid #fff;border-left:11px solid #fff}
.agora{color:var(--azul);font-size:236px;line-height:.93;text-shadow:0 0 18px #fff9}
.sim{color:var(--amarelo);font-size:262px;line-height:.88;margin-top:-4px;text-shadow:0 4px 0 #002F6740,0 8px 22px #0007}
</style>
"""
PIN = '<i><svg width="32" height="32" viewBox="0 0 24 24"><path fill="#2F7FD6" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z"/></svg></i>'
LOGO = '<img class="logo" src="../../identidade/logo-prefeitura-branco.png" alt="">'
E = "../../../../ferramentas/emoji-3d/"
def emo(cod, estilo): return f'<img class="emo" src="{E}{cod}.png" style="{estilo}">'

def antes(rua, local, pos):
    return BASE + f"""<div class="foto" style="background-image:url('{FOTOS}{rua}-antes.jpg');background-position:{pos}"></div>
<div class="bloco"><div class="caixa">
  <span class="l l1">ESSA FOTO <b>NÃO</b></span>
  <span class="l l2">FICOU BOA,</span>
  <span class="l l3">VAMOS TIRAR OUTRA?</span>
  {emo("1f622","left:-120px;top:110px;width:170px;transform:rotate(-10deg)")}
  {emo("1f97a","right:-120px;top:110px;width:170px;transform:rotate(10deg)")}
</div>
  <span class="pin">{PIN}{local}</span>
</div>
{LOGO}"""

def depois(rua, pos):
    return BASE + f"""<div class="foto" style="background-image:url('{FOTOS}{rua}-depois-hd.jpg');background-position:{pos}"></div>
<div class="bloco"><div class="caixa">
  <span class="bolha">{''.join(f'<img src="{E}1f44f.png">' for _ in range(4))}</span>
  <span class="agora">AGORA</span>
  <span class="sim">SIIIM!!</span>
  {emo("1f60d","left:-125px;top:300px;width:185px;transform:rotate(-12deg)")}
  {emo("1f929","right:-115px;top:250px;width:165px;transform:rotate(12deg)")}
  {emo("2764","right:-50px;top:85px;width:64px;transform:rotate(14deg)")}
  {emo("2764","right:-110px;top:135px;width:54px;transform:rotate(-8deg)")}
  {emo("2764","left:-80px;top:490px;width:58px;transform:rotate(-14deg)")}
  {emo("2764","left:-140px;top:520px;width:48px;transform:rotate(10deg)")}
</div></div>
{LOGO}"""

n = 1
for rua, local, pa, pd in PARES:
    (AQUI / f"slide-{n}-antes-{rua}.html").write_text(antes(rua, local, pa)); n += 1
    (AQUI / f"slide-{n}-depois-{rua}.html").write_text(depois(rua, pd)); n += 1
