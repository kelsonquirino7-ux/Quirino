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
.foto::after{content:"";position:absolute;inset:0;background:linear-gradient(#0000 70%,#0005)}
.emo{position:absolute;font-family:"Noto Color Emoji";line-height:1;filter:drop-shadow(0 8px 10px #0005)}
.logo{position:absolute;left:50%;bottom:70px;transform:translateX(-50%);width:330px;filter:drop-shadow(0 3px 8px #0008)}
.bloco{position:absolute;left:0;right:0;top:250px;display:flex;flex-direction:column;align-items:center}
.l{display:inline-block;line-height:1;padding:14px 20px 10px;letter-spacing:-.005em}
.l1{background:var(--ceu);color:#fff;font-size:118px}
.l1 b{color:var(--amarelo);font-weight:400}
.l2{background:var(--azul);color:#fff;font-size:168px;margin-top:-2px}
.l3{background:var(--amarelo);color:var(--azul);font-size:84px;margin-top:-2px}
.pin{margin-top:28px;display:flex;align-items:center;gap:18px;background:var(--ceu);border-radius:18px;padding:8px 30px 8px 8px;color:#fff;font-size:52px;box-shadow:0 6px 16px #0004}
.pin i{width:72px;height:72px;border-radius:14px;background:#fff;display:grid;place-items:center}
.depois .bloco{top:270px}
.bolha{position:relative;background:#fff;border-radius:22px;padding:10px 20px;font-family:"Noto Color Emoji";font-size:62px;letter-spacing:4px;box-shadow:0 6px 16px #0003;margin-bottom:-6px}
.bolha::after{content:"";position:absolute;right:46px;bottom:-22px;border:14px solid transparent;border-top:14px solid #fff;border-left:14px solid #fff}
.agora{color:var(--azul);font-size:270px;line-height:.95;text-shadow:0 0 2px #fff6,0 6px 18px #fff8}
.sim{color:var(--amarelo);font-size:300px;line-height:.9;margin-top:-10px;text-shadow:0 4px 0 #002F6733,0 8px 22px #0006}
</style>
"""
PIN = '<i><svg width="44" height="44" viewBox="0 0 24 24"><path fill="#2F7FD6" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.6A2.6 2.6 0 1 1 12 6.4a2.6 2.6 0 0 1 0 5.2z"/></svg></i>'
LOGO = '<img class="logo" src="../../identidade/logo-prefeitura-branco.png" alt="">'

def antes(rua, local, pos):
    return BASE + f"""<div class="foto" style="background-image:url('{FOTOS}{rua}-antes.jpg');background-position:{pos}"></div>
<div class="bloco">
  <span class="l l1">ESSA FOTO <b>NÃO</b></span>
  <span class="l l2">FICOU BOA,</span>
  <span class="l l3">VAMOS TIRAR OUTRA?</span>
  <span class="pin">{PIN}{local}</span>
</div>
<span class="emo" style="left:40px;top:440px;font-size:150px;transform:rotate(-8deg)">😢</span>
<span class="emo" style="right:40px;top:440px;font-size:150px;transform:rotate(8deg)">🥺</span>
{LOGO}"""

def depois(rua, pos):
    return BASE + f"""<body class="depois"><div class="foto" style="background-image:url('{FOTOS}{rua}-depois.jpg');background-position:{pos}"></div>
<div class="bloco">
  <span class="bolha">👏👏👏👏</span>
  <span class="agora">AGORA</span>
  <span class="sim">SIIIM!!</span>
</div>
<span class="emo" style="left:60px;top:640px;font-size:175px;transform:rotate(-10deg)">😍</span>
<span class="emo" style="right:50px;top:600px;font-size:150px;transform:rotate(10deg)">🤩</span>
<span class="emo" style="right:140px;top:330px;font-size:64px">❤️</span>
<span class="emo" style="right:70px;top:380px;font-size:56px">❤️</span>
<span class="emo" style="right:120px;top:440px;font-size:60px">❤️</span>
<span class="emo" style="left:90px;top:870px;font-size:56px">❤️</span>
<span class="emo" style="left:160px;top:840px;font-size:52px">❤️</span>
<span class="emo" style="left:140px;top:920px;font-size:62px">❤️</span>
{LOGO}"""

n = 1
for rua, local, pa, pd in PARES:
    (AQUI / f"slide-{n}-antes-{rua}.html").write_text(antes(rua, local, pa)); n += 1
    (AQUI / f"slide-{n}-depois-{rua}.html").write_text(depois(rua, pd)); n += 1
