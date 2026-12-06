"""Camada de efeitos retrô do vídeo "Baile dos Idosos · Festa Retrô" (Prefeitura de Santanópolis).
Gera quadros RGBA 1080x1920 a 30 fps em stdout (rawvideo) para o ffmpeg sobrepor à montagem.
Uso: python3 efeitos_retro.py <pasta_segmentos> [--previa t1,t2,...  pasta_saida]
Linha do tempo (s): 0–1,5 contagem de filme · 1,5–65,5 imagens · 65,5–68,5 encerramento (sem @).
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..', '..'))
TTF = os.path.join(RAIZ, 'ferramentas', 'fontes', 'ttf')
W, H, FPS = 1080, 1920, 30
CONTA, CORPO, FIM = 1.5, 64.0, 3.0
TOTAL = CONTA + CORPO + FIM
SEG = sys.argv[1]

# cores do tema (decoração da festa: vermelho, creme, preto) + azul institucional no encerramento
CREME, VERM, PRETO, AZUL = (255, 241, 214), (198, 40, 40), (26, 22, 20), (0, 47, 103)

def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(TTF, nome), tam)
LILITA = lambda t: fonte('lilita-one-latin-400-normal.ttf', t)
MONT = lambda t: fonte('montserrat-latin-900-normal.ttf', t)
EXO = lambda t: fonte('exo-2-latin-700-normal.ttf', t)
NOTAS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 96)

def ease_back(x):  # entrada com "pulo"
    x = min(max(x, 0), 1); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def estrela(d, cx, cy, r, cor):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=cor)

def texto_3d(txt, f, prof=14, fill=CREME, sombra=VERM, contorno=PRETO, sw=10):
    """Letreiro retrô: texto creme com contorno e extrusão vermelha em diagonal."""
    l, t, r, b = f.getbbox(txt, stroke_width=sw)
    im = Image.new('RGBA', (r - l + prof + 20, b - t + prof + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); ox, oy = 10 - l, 10 - t
    for k in range(prof, 0, -1):
        d.text((ox + k, oy + k), txt, font=f, fill=sombra, stroke_width=sw, stroke_fill=contorno if k == prof else sombra)
    d.text((ox, oy), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=contorno)
    return im

def faixa(txt, f, cor=VERM, cor_txt=CREME, pad=(44, 20), estrelas=True):
    l, t, r, b = f.getbbox(txt)
    ex = 70 if estrelas else 0
    w, h = r - l + 2 * pad[0] + 2 * ex, b - t + 2 * pad[1]
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, w + 8, h + 8), 18, fill=PRETO)
    d.rounded_rectangle((0, 0, w, h), 18, fill=cor, outline=PRETO, width=5)
    d.text((pad[0] + ex - l, pad[1] - t), txt, font=f, fill=cor_txt)
    if estrelas:
        estrela(d, pad[0] + 22, h / 2, 24, cor_txt); estrela(d, w - pad[0] - 22, h / 2, 24, cor_txt)
    return im

def escala(im, s):
    if abs(s - 1) < 1e-3: return im
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)

def colar(tela, im, cx, cy, alfa=1.0):
    if alfa <= 0: return
    if alfa < 1:
        im = im.copy(); a = im.getchannel('A').point(lambda v: int(v * alfa)); im.putalpha(a)
    tela.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))

# ---------- sprites ----------
def disco(r=200):
    im = Image.new('RGBA', (2 * r, 2 * r), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=(18, 16, 16, 255))
    for rr in range(int(r * 0.95), int(r * 0.42), -9):
        d.ellipse((r - rr, r - rr, r + rr, r + rr), outline=(48, 44, 42, 255), width=2)
    d.pieslice((0, 0, 2 * r - 1, 2 * r - 1), 300, 330, fill=(70, 66, 62, 120))  # brilho
    rl = int(r * 0.38); d.ellipse((r - rl, r - rl, r + rl, r + rl), fill=VERM)
    d.ellipse((r - rl + 14, r - rl + 14, r + rl - 14, r + rl - 14), outline=CREME, width=3)
    estrela(d, r, r - rl * 0.5, 18, CREME); estrela(d, r - rl * 0.5, r + rl * 0.35, 12, CREME); estrela(d, r + rl * 0.5, r + rl * 0.35, 12, CREME)
    d.ellipse((r - 9, r - 9, r + 9, r + 9), fill=(18, 16, 16, 255))
    return im

def contagem(n, frac):
    """Quadro de 'líder de filme' antigo: círculos, mira e ponteiro girando."""
    im = Image.new('RGB', (W, H), (214, 196, 156)); d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2; R = 470
    ang = -90 + frac * 360
    d.pieslice((cx - 900, cy - 900, cx + 900, cy + 900), -90, ang, fill=(176, 156, 118))
    d.line((0, cy, W, cy), fill=(60, 48, 36), width=5); d.line((cx, 0, cx, H), fill=(60, 48, 36), width=5)
    for rr, wd in ((R, 12), (R - 60, 6)):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(40, 32, 24), width=wd)
    f = MONT(560); t = str(n); l, tt, r, b = f.getbbox(t)
    d.text((cx - (r + l) / 2, cy - (b + tt) / 2 - 10), t, font=f, fill=(34, 26, 18))
    vin = Image.new('L', (W, H), 0); ImageDraw.Draw(vin).ellipse((-250, -150, W + 250, H + 150), fill=255)
    vin = vin.filter(ImageFilter.GaussianBlur(160))
    im = Image.composite(im, Image.new('RGB', (W, H), (40, 30, 20)), vin)
    return im.convert('RGBA')

def polaroid(seg, t_local, ang, legenda):
    """Congela o quadro como foto antiga com moldura branca sobre fundo desfocado."""
    import subprocess
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(t_local), '-i', seg, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = Image.frombytes('RGB', (W, H), raw)
    fundo = fr.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.55)).convert('RGBA')
    foto = ImageOps.fit(fr, (820, 1020), centering=(0.5, 0.42))
    foto = Image.blend(foto, ImageOps.colorize(foto.convert('L'), (40, 26, 14), (255, 236, 200)), 0.45)
    mold = Image.new('RGBA', (foto.width + 70, foto.height + 250), (250, 246, 236, 255))
    mold.paste(foto, (35, 35)); d = ImageDraw.Draw(mold); f = LILITA(70)
    l, tt, r, b = f.getbbox(legenda)
    d.text(((mold.width - (r - l)) / 2 - l, foto.height + 35 + (215 - (b - tt)) / 2 - tt), legenda, font=f, fill=VERM)
    sombra = Image.new('RGBA', (mold.width + 80, mold.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rectangle((40, 40, 40 + mold.width, 40 + mold.height), fill=(0, 0, 0, 150))
    sombra = sombra.filter(ImageFilter.GaussianBlur(18)); sombra.alpha_composite(mold, (30, 26))
    rot = sombra.rotate(ang, resample=Image.BICUBIC, expand=True)
    return fundo, rot

def luz(cor=(255, 140, 40)):
    g = Image.new('L', (W // 4, H // 4), 0)
    ImageDraw.Draw(g).ellipse((-W // 8, H // 16, W // 6, H // 3), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(60)).resize((W, H), Image.BILINEAR)
    im = Image.new('RGBA', (W, H), cor + (0,)); im.putalpha(g)
    return im

def encerramento(frac):
    im = Image.new('RGBA', (W, H), AZUL + (255,))
    logo = Image.open(os.path.join(RAIZ, 'clientes', 'prefeitura-santanopolis', 'identidade', 'logo-prefeitura-branco.png')).convert('RGBA')
    lw = 880; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    s = 0.85 + 0.15 * ease_back(frac / 0.35); a = min(1, frac / 0.25)
    colar(im, escala(logo, s), W / 2, H / 2 - 40, a)
    f = EXO(46); txt = 'BAILE DOS IDOSOS · FESTA RETRÔ'; l, t, r, b = f.getbbox(txt)
    d = ImageDraw.Draw(im); a2 = int(255 * min(1, max(0, (frac - 0.25) / 0.2)))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).text(((W - (r - l)) / 2 - l, H / 2 + 170), txt, font=f, fill=(231, 238, 248, a2))
    im.alpha_composite(lay)
    return im

# ---------- roteiro ----------
DISCO = disco(210)
TIT_FAIXA = faixa('FESTA RETRÔ', MONT(64))
TIT_1 = texto_3d('BAILE DOS', LILITA(170), prof=16)
TIT_2 = texto_3d('IDOSOS', LILITA(230), prof=20)
LOOKS = faixa('LOOKS RETRÔ', LILITA(96))
DANCA1 = texto_3d('BORA', LILITA(200), prof=16)
DANCA2 = texto_3d('DANÇAR!', LILITA(220), prof=18)
ALEG1 = texto_3d('ALEGRIA', LILITA(190), prof=16)
ALEG2 = faixa('NÃO TEM IDADE', LILITA(92))
LUZ = luz()
LUZ_D = LUZ.transpose(Image.FLIP_LEFT_RIGHT)

# polaroides: (início global, fim global, segmento, t local, ângulo, legenda)
POLS = [(23.3, 24.5, '09.mp4', 1.8, 4, 'estilo é tudo'), (26.3, 27.5, '10.mp4', 1.8, -5, 'charme de época'),
        (60.3, 61.5, '21.mp4', 1.8, 3, 'que baile!')]
POL_IMG = {}
CORTES_LUZ = [5.5, 15.5, 33.5, 45.5, 54.5]

rnd = random.Random(60)
# notas musicais subindo: (nascimento, x, tamanho, glifo, cor, deriva)
PART = []
for faixa_t in ((1.6, 5.2), (33.5, 44.0), (48.5, 60.0), (61.6, 65.2)):
    t = faixa_t[0]
    while t < faixa_t[1]:
        lado = rnd.choice((0, 1)); x = rnd.uniform(60, 280) if lado == 0 else rnd.uniform(800, 1020)
        PART.append((t, x, rnd.uniform(0.6, 1.1), rnd.choice('♪♫♩♬'), rnd.choice((CREME, VERM, CREME)), rnd.uniform(-60, 60)))
        t += rnd.uniform(0.25, 0.5)
NOTA_CACHE = {}
def nota(g, cor):
    k = (g, cor)
    if k not in NOTA_CACHE:
        l, t, r, b = NOTAS.getbbox(g, stroke_width=6)
        im = Image.new('RGBA', (r - l + 4, b - t + 4), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((2 - l, 2 - t), g, font=NOTAS, fill=cor, stroke_width=6, stroke_fill=PRETO)
        NOTA_CACHE[k] = im
    return NOTA_CACHE[k]

CONT = {}
riscos = []  # riscos verticais vivos: [x, quadros_restantes, alfa]

def quadro(i):
    t = i / FPS
    if t < CONTA:
        n = 3 - int(t / 0.5); k = (n, round((t % 0.5) / 0.5, 2))
        tela = contagem(n, (t % 0.5) / 0.5)
    elif t >= CONTA + CORPO:
        return encerramento((t - CONTA - CORPO) / FIM)
    else:
        tela = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    # polaroides
    for (a, b, sg, tl, ang, leg) in POLS:
        if a <= t < b:
            if sg not in POL_IMG: POL_IMG[sg] = polaroid(os.path.join(SEG, sg), tl, ang, leg)
            fundo, foto = POL_IMG[sg]; tela.alpha_composite(fundo)
            p = (t - a); s = 1.25 - 0.25 * ease_back(p / 0.3)
            colar(tela, escala(foto, s), W / 2, H / 2 - 40)
            if p < 0.2:
                tela.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - p / 0.2)))))
    # título de abertura
    if 1.5 <= t < 5.5:
        p = t - 1.5; sai = max(0.0, (t - 5.15) / 0.35); al = 1 - sai
        ang = p * 140; dd = DISCO.rotate(-ang, resample=Image.BICUBIC)
        colar(tela, escala(dd, ease_back(p / 0.4) if p < 0.4 else 1), 930, 260, al)
        colar(tela, escala(TIT_FAIXA, ease_back((p - 0.05) / 0.35)), W / 2, 470, al)
        colar(tela, escala(TIT_1, ease_back((p - 0.2) / 0.35)), W / 2, 640, al)
        colar(tela, escala(TIT_2, ease_back((p - 0.35) / 0.35)), W / 2 + 10, 850, al)
    # "LOOKS RETRÔ" entra da esquerda
    if 15.7 <= t < 21.3:
        p = t - 15.7; x = -500 + (W / 2 + 500) * ease_back(p / 0.45); al = 1 - max(0, (t - 21.0) / 0.3)
        colar(tela, LOOKS, x, 1560, al)
    # "BORA DANÇAR!" com balanço
    if 33.6 <= t < 37.4:
        p = t - 33.6; al = 1 - max(0, (t - 37.1) / 0.3); bal = 4 * math.sin(p * 2 * math.pi * 2)
        colar(tela, escala(DANCA1, ease_back(p / 0.3)).rotate(bal, resample=Image.BICUBIC, expand=True), W / 2, 330, al)
        colar(tela, escala(DANCA2, ease_back((p - 0.15) / 0.3)).rotate(-bal, resample=Image.BICUBIC, expand=True), W / 2, 540, al)
    # "ALEGRIA NÃO TEM IDADE" no plano final
    if 61.6 <= t < 65.5:
        p = t - 61.6; al = 1 - max(0, (t - 65.2) / 0.3)
        colar(tela, escala(ALEG1, ease_back(p / 0.35)), W / 2, 360, al)
        colar(tela, escala(ALEG2, ease_back((p - 0.25) / 0.35)), W / 2, 560, al)
    # notas musicais
    for (t0, x, s, g, cor, dx) in PART:
        p = t - t0
        if 0 <= p < 2.2:
            im = nota(g, cor); im = escala(im, s)
            y = 1500 - p * 520; xx = x + dx * math.sin(p * 3)
            colar(tela, im.rotate(15 * math.sin(p * 4), resample=Image.BICUBIC, expand=True), xx, y, min(1, p / 0.2, (2.2 - p) / 0.4))
    # luz vazada nos cortes
    for k, c in enumerate(CORTES_LUZ):
        p = t - c + 0.2
        if 0 <= p < 0.6:
            a = math.sin(p / 0.6 * math.pi) * 0.75
            colar(tela, LUZ if k % 2 == 0 else LUZ_D, W / 2, H / 2, a)
    # poeira e riscos de película
    d = ImageDraw.Draw(tela)
    for _ in range(rnd.randint(0, 4)):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(1.5, 5)
        c = rnd.choice(((20, 16, 12, 170), (250, 245, 230, 140)))
        d.ellipse((x - r, y - r * rnd.uniform(0.6, 1.4), x + r, y + r), fill=c)
    if rnd.random() < 0.07:
        x, y = rnd.uniform(0, W), rnd.uniform(0, H); pts = [(x, y)]
        for _ in range(6): x += rnd.uniform(-14, 14); y += rnd.uniform(4, 22); pts.append((x, y))
        d.line(pts, fill=(20, 16, 12, 150), width=2)
    if rnd.random() < 0.04: riscos.append([rnd.uniform(80, W - 80), rnd.randint(8, 24), rnd.randint(50, 110)])
    for rk in riscos:
        rk[0] += rnd.uniform(-3, 3); d.line((rk[0], 0, rk[0] + rnd.uniform(-6, 6), H), fill=(235, 228, 210, rk[2]), width=2); rk[1] -= 1
    riscos[:] = [r for r in riscos if r[1] > 0]
    return tela

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == '--previa':
        ts = [float(v) for v in sys.argv[3].split(',')]; out = sys.argv[4]
        for tt in ts:
            quadro(int(tt * FPS)).save(os.path.join(out, f'ov_{tt:05.1f}.png'))
    else:
        o = sys.stdout.buffer
        for i in range(int(round(TOTAL * FPS))):
            o.write(quadro(i).tobytes())
