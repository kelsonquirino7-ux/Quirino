#!/usr/bin/env python3
"""Montagem do Reels "UBS Jurema dos Milagres" (Vitor Prefeito do Povo).

Uso: python3 montagem.py <pasta_dos_brutos IMG_*.MOV> <trilha.mp3>
Gera, nesta pasta: video.mp4 (1080x1920), efeitos.ass (letterings + legenda, editável)
e encerramento.png. Brutos 4K do iPhone (Drive) não vão para o repositório.
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "../../../.."))
BRUTOS, TRILHA = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.environ.get("TMPDIR", "/tmp"), "montagem-ubs")
os.makedirs(TMP, exist_ok=True)
W, H, FPS = 1080, 1920, 30
LOGO = os.path.join(RAIZ, "clientes/prefeito-vitor/identidade/logo-vitor-prefeito-do-povo.png")

# (arquivo, início, fim, velocidade, tipo)  tipo: fala = som original alto; broll = ambiente baixo
# Segmento "vo" usa o vídeo indicado com o áudio da fala de 6691 por cima.
PLANOS = [
    ("6692", 1.25, 4.35, 1.0, "fala", "punch"),   # GANCHO: "Uma cidade cresce quando o trabalho chega..."
    ("6674", 0.80, 5.20, 1.6, "broll", "push"),   # estrada -> obra surgindo
    ("6676", 0.30, 2.30, 1.0, "broll", "push"),
    ("6679", 0.40, 2.40, 1.0, "broll", "punch"),  # picareta
    ("6678", 0.60, 2.10, 1.0, "broll", "push"),
    ("6685", 0.40, 2.20, 1.0, "broll", "push"),
    ("6686", 0.20, 2.20, 1.0, "broll", "push"),
    ("6681", 0.50, 2.20, 1.0, "broll", "push"),
    ("6687", 0.30, 2.10, 1.0, "broll", "push"),
    ("6675", 4.80, 6.60, 1.0, "broll", "push"),
    ("6691", 1.65, 9.60, 1.0, "fala", "punch"),   # "Alô Jurema dos Milagres..."
    ("6694", 0.30, 2.40, 1.0, "vo", "push"),      # REVELAÇÃO (voz: "Mais uma UBS...")
    ("6688", 1.90, 3.95, 1.0, "vo", "push"),
    ("6693", 0.15, 4.85, 1.0, "fala", "punch"),   # "Em Santanópolis estamos avançando..."
]
VO = ("6691", 9.60, 13.75)
FIM_DUR = 2.8


def sh(cmd):
    subprocess.run(cmd, check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).decode())


# ---------- 1) cortes em 1080x1920 com movimento ----------
segs, t = [], 0.0
for i, (cl, a, b, sp, tipo, mov) in enumerate(PLANOS):
    d = (b - a) / sp
    n = round(d * FPS)
    if mov == "punch":   # entra com zoom de impacto 1.14 -> 1.0 em 0,35 s e depois avança devagar
        z = f"if(lt(on,10),1.14-0.14*on/10,1+0.04*(on-10)/{n})"
    else:                # push-in suave
        z = f"1+0.07*on/{n}"
    vf = (f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},scale=1620:2880,"
          f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},"
          f"eq=contrast=1.06:saturation=1.12,setsar=1,format=yuv420p")
    out = os.path.join(TMP, f"s{i:02d}.mp4")
    if os.environ.get("REUSAR") and os.path.exists(out):
        segs.append((out, t, n / FPS, tipo)); t += n / FPS; continue
    vol = {"fala": "1.0", "broll": "0.22", "vo": "0"}[tipo]
    af = f"atempo={sp}," if sp != 1 else ""
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", f"{BRUTOS}/IMG_{cl}.MOV",
        "-vf", vf, "-af", f"{af}aresample=48000,aformat=channel_layouts=stereo,volume={vol}",
        "-frames:v", str(n), "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-c:a", "pcm_s16le",
        "-t", f"{n / FPS:.3f}", out])
    segs.append((out, t, n / FPS, tipo))
    t += n / FPS
T_FIM = t

# ---------- 2) encerramento: quadro final desfocado em verde + logo branco direto (sem tarja, sem @) ----------
logo_br = Image.open(LOGO).convert("RGBA")
_a = logo_br.getchannel("A")
logo_br = Image.merge("RGBA", (*[Image.new("L", logo_br.size, 255)] * 3, _a))
LOGO_BRANCO = os.path.join(TMP, "logo-branco.png")
logo_br.save(LOGO_BRANCO)
quadro = os.path.join(TMP, "ultimo.png")
sh(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", segs[-1][0], "-frames:v", "1", quadro])
fundo = Image.open(quadro).convert("RGB").filter(ImageFilter.GaussianBlur(28))
verde = Image.new("RGB", (W, H), (1, 89, 39))
fundo = Image.blend(fundo, verde, 0.55)
fundo = Image.blend(fundo, Image.new("RGB", (W, H), (0, 40, 18)), 0.35)
lw = 820
logo = logo_br.resize((lw, round(logo_br.height * lw / logo_br.width)), Image.LANCZOS)
lx, ly = (W - lw) // 2, H // 2 - logo.height // 2 - 40
sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sombra.paste((0, 30, 12, 170), (lx + 10, ly + 16), logo.getchannel("A"))
fundo = Image.alpha_composite(fundo.convert("RGBA"), sombra.filter(ImageFilter.GaussianBlur(14)))
fundo.alpha_composite(logo, (lx, ly))
d = ImageDraw.Draw(fundo)
d.rectangle((W // 2 - 90, ly + logo.height + 40, W // 2 + 90, ly + logo.height + 50), fill=(10, 165, 20))
fundo = fundo.convert("RGB")
enc_png = os.path.join(AQUI, "encerramento.png")
fundo.save(enc_png)
enc = os.path.join(TMP, "enc.mp4")
sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(FIM_DUR), "-i", enc_png,
    "-f", "lavfi", "-t", str(FIM_DUR), "-i", "anullsrc=r=48000:cl=stereo",
    "-vf", f"zoompan=z='1.06-0.06*on/{int(FIM_DUR * FPS)}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS},"
           f"fade=t=in:st=0:d=0.35,fade=t=out:st={FIM_DUR - 0.4}:d=0.4,format=yuv420p",
    "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-c:a", "pcm_s16le", "-shortest", enc])
segs.append((enc, T_FIM, FIM_DUR, "fim"))
TOTAL = T_FIM + FIM_DUR

lista = os.path.join(TMP, "lista.txt")
open(lista, "w").write("".join(f"file '{s[0]}'\n" for s in segs))
base = os.path.join(TMP, "base.mp4")
sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c:v", "copy", "-c:a", "pcm_s16le", base])
# Correção de cor: LUT "Cinematic Warm" 60% aplicado no Magnific (gratuito) em 2 partes de até 20 s
COR = [os.path.join(TMP, f"cor{p}.mp4") for p in (1, 2)]
if all(os.path.exists(c) for c in COR):
    lc = os.path.join(TMP, "lista-cor.txt")
    open(lc, "w").write("".join(f"file '{c}'\n" for c in COR) + f"file '{enc}'\n")
    vcor = os.path.join(TMP, "base-cor.mp4")
    sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lc, "-i", base, "-map", "0:v", "-map", "1:a",
        "-vf", f"fps={FPS},scale={W}:{H},setsar=1,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
        "-c:a", "copy", "-t", f"{TOTAL:.3f}", vcor])
    base = vcor

# ---------- 3) letterings + legenda (ASS) ----------
inicio = {}
for (cl, *_), s in zip(PLANOS, segs):
    inicio.setdefault(cl, s[1])
T_VO = segs[11][1]           # voz "Mais uma UBS" começa junto com o plano 6694
O91 = inicio["6691"] - 1.65  # deslocamento: tempo do bruto 6691 -> linha do tempo
O92 = inicio["6692"] - 1.25
O93 = inicio["6693"] - 0.15
OVO = T_VO - VO[1]           # bruto 6691 (trecho da voz em off)


def ts(x):
    x = max(0, x)
    return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"


# Legenda pequena na base (tempos no bruto de cada clipe)
LEG = [
    (O92, 1.40, 2.35, "Uma cidade cresce"),
    (O92, 2.35, 4.30, "quando o trabalho chega até as pessoas."),
    (O91, 1.80, 3.40, "Alô, Jurema dos Milagres,"),
    (O91, 3.40, 5.20, "mais investimento na saúde."),
    (O91, 5.20, 6.70, "Alô, Serrote! Você indicou,"),
    (O91, 6.70, 8.15, "a gente sonhou"),
    (O91, 8.15, 9.55, "e Deus tá realizando."),
    (OVO, 9.65, 12.00, "Mais uma UBS na zona rural do nosso município,"),
    (OVO, 12.00, 13.75, "na comunidade da Jurema dos Milagres."),
    (O93, 0.30, 2.30, "Em Santanópolis estamos avançando"),
    (O93, 2.30, 3.60, "com ações que fazem a diferença"),
    (O93, 3.60, 4.75, "na vida do nosso povo."),
]
# Letterings: (t0, t1, rótulo pequeno, palavra-chave, y, tamanho)
# Letterings só nas palavras-chave, no formato empilhado (cheio verde / vazado branco / linha de apoio),
# em áreas livres da cena: céu nas imagens abertas, peito/mãos nas falas (nunca sobre o rosto).
# (t0, t1, centro_y_do_bloco, [(texto, "cheio"|"vazado")...], linha_de_apoio)
o74, o86, o88 = inicio["6674"], inicio["6686"], inicio["6688"]
LET = [
    (O92 + 1.40, O92 + 4.35, 1330, [("CIDADE", "cheio"), ("CRESCE", "vazado")], None),
    (o74 + 0.20, o74 + 2.65, 560, [("JUREMA", "cheio"), ("DOS MILAGRES", "vazado")], "Santanópolis"),
    (o86 + 0.10, o86 + 1.95, 330, [("TRABALHO", "vazado")], "chega até as pessoas"),
    (O91 + 3.35, O91 + 5.20, 1360, [("MAIS", "vazado"), ("SAÚDE", "cheio")], None),
    (OVO + 9.65, OVO + 12.0, 560, [("MAIS", "cheio"), ("UMA", "vazado"), ("UBS", "cheio")], "na zona rural"),
    (OVO + 12.0, OVO + 13.75, 900, [("JUREMA", "cheio"), ("DOS MILAGRES", "vazado")], "comunidade"),
    (O93 + 3.55, O93 + 4.75, 1360, [("NOSSO", "vazado"), ("POVO", "cheio")], None),
]
# Variante IA: cena "MAIS UMA UBS" com letras 3D integradas pelo Magnific (Gemini Omni 1.2 Flash).
# Uso: IA_UBS=cena-ubs-ia.mp4 python3 montagem.py ...  -> gera video-ia.mp4 (o video.mp4 fica intacto)
IA_UBS = os.environ.get("IA_UBS")
SUFIXO = "-ia" if IA_UBS else ""
if IA_UBS:
    LET = [l for l in LET if ("UBS", "cheio") not in l[3]]
FLASH = [inicio["6674"], inicio["6691"], T_VO, inicio["6693"]]

VERDE_ESC = "&H00275901"   # #015927 (branco sobre ele = 9,6:1)
VERDE_VIVO = "&H0014A50A"  # #0AA514 (só detalhe gráfico, sem texto)
ass = [
    "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0",
    "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
    "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
    "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
    "Style: Legenda,Inter SemiBold,42,&H00FFFFFF,&H00FFFFFF,&H00275901,&H64000000,0,0,0,0,100,100,0,0,1,3.6,2,2,90,90,110,1",
    "Style: Poster,Inter Black,200,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00000000,0,0,0,0,74,100,-4,0,1,0,0,5,40,40,0,1",
    "Style: Apoio,Inter SemiBold,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,0,3,8,40,40,0,1",
    "Style: Flash,Montserrat Thin Black,10,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
    "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
]
for o, a, b, txt in LEG:
    ass.append(f"Dialogue: 5,{ts(o + a)},{ts(o + b)},Legenda,,0,0,0,,{{\\fad(60,60)}}{txt}")
from PIL import ImageFont
_fonte_black = ImageFont.truetype(os.path.join(RAIZ, "ferramentas/fontes/ttf/inter-latin-900-normal.ttf"), 100)
CONDENSA = 74            # Inter Black condensada (fscx) para o visual "poster"
LARG_MAX, FS_MAX = 900, 230
for a, b, yc, linhas, apoio in LET:
    tams = []
    for txt, _ in linhas:   # cada linha ocupa a mesma largura (até o teto), como na referência
        w100 = _fonte_black.getlength(txt) * CONDENSA / 100
        tams.append(min(FS_MAX, int(LARG_MAX * 100 / w100)))
    alt = [round(f * 0.80) for f in tams]            # entrelinha apertada: linhas quase se tocam
    total = sum(alt) + (64 if apoio else 0)
    y = yc - total / 2
    for k, ((txt, tipo), fs, h) in enumerate(zip(linhas, tams, alt)):
        ini = a + 0.09 * k
        yy = y + h / 2
        anim = (f"\\move({W / 2:.0f},{yy + 46:.0f},{W / 2:.0f},{yy:.0f},0,260)\\fscx{CONDENSA * 1.08:.0f}\\fscy108"
                f"\\t(0,260,\\fscx{CONDENSA}\\fscy100)\\fad(120,140)")
        if tipo == "cheio":
            look = f"\\1c{VERDE_VIVO}\\bord0\\shad5\\4c{VERDE_ESC}\\4a&H30&"
        else:
            look = "\\1a&HFF&\\3c&HFFFFFF&\\bord4.5\\shad0"
        ass.append(f"Dialogue: 4,{ts(ini)},{ts(b)},Poster,,0,0,0,,{{\\an5\\fs{fs}{anim}{look}}}{txt}")
        # halo escuro difuso por trás (legível sobre céu, parede ou camisa xadrez, sem tarja)
        ass.append(f"Dialogue: 3,{ts(ini)},{ts(b)},Poster,,0,0,0,,{{\\an5\\fs{fs}{anim}\\1c&H000000&\\1a&H{'B0' if tipo == 'cheio' else '90'}&"
                   f"\\3c&H000000&\\3a&H{'B0' if tipo == 'cheio' else '78'}&\\bord{12 if tipo == 'vazado' else 8}\\blur14\\shad0}}{txt}")
        y += h
    if apoio:
        ini = a + 0.09 * len(linhas) + 0.05
        ass.append(f"Dialogue: 4,{ts(ini)},{ts(b)},Apoio,,0,0,0,,{{\\an8\\move({W / 2:.0f},{y + 30:.0f},{W / 2:.0f},{y + 8:.0f},0,240)"
                   f"\\fad(140,140)}}{apoio}")
for f in FLASH:
    ass.append(f"Dialogue: 9,{ts(f)},{ts(f + 0.22)},Flash,,0,0,0,,"
               f"{{\\an7\\pos(0,0)\\alpha&H40&\\t(0,220,\\alpha&HFF&)\\p1}}m 0 0 l {W} 0 {W} {H} 0 {H}{{\\p0}}")
ASS = os.path.join(AQUI, f"efeitos{SUFIXO}.ass")
open(ASS, "w").write("\n".join(ass) + "\n")

# ---------- 4) áudio: falas + voz em off + trilha (com ducking) + whooshes ----------
fontes = os.path.join(RAIZ, "ferramentas/fontes/ttf")
fala_vo = os.path.join(TMP, "vo.wav")
sh(["ffmpeg", "-v", "error", "-y", "-ss", str(VO[1]), "-t", str(VO[2] - VO[1]), "-i", f"{BRUTOS}/IMG_{VO[0]}.MOV",
    "-vn", "-af", "aresample=48000,aformat=channel_layouts=stereo", fala_vo])
musica = os.path.join(TMP, "musica.wav")
if dur(TRILHA) >= TOTAL + 1:   # trilha longa (pagode baiano, 99 s): usa do início, o groove entra no 1º corte
    sh(["ffmpeg", "-v", "error", "-y", "-i", TRILHA, "-af",
        f"atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.5:.2f}:d=1.5,aresample=48000,aformat=channel_layouts=stereo", musica])
else:  # trilha de 30 s: drop (~4,5 s) cai no 1º corte; segunda volta cruzada
  sh(["ffmpeg", "-v", "error", "-y", "-i", TRILHA, "-i", TRILHA, "-filter_complex",
    "[0:a]atrim=start=1.6,asetpts=PTS-STARTPTS[m1];[1:a]atrim=start=6,asetpts=PTS-STARTPTS[m2];"
    f"[m1][m2]acrossfade=d=2,atrim=0:{TOTAL:.2f},afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2,aresample=48000[m]",
    "-map", "[m]", musica])
# envelope da trilha: baixa sob as falas, alta na montagem e no encerramento
fala_ini, fala_fim = segs[0][1], segs[0][1] + segs[0][2]
falas = [(segs[0][1], segs[0][1] + segs[0][2]), (inicio["6691"], T_VO + (VO[2] - VO[1])),
         (inicio["6693"], T_FIM)]
cond = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in falas)
vol_m = f"if({cond},0.16,0.85)"

whoosh = os.path.join(TMP, "whoosh.wav")
sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", "0.6", "-i", "anoisesrc=c=pink:r=48000:a=0.6",
    "-af", "highpass=f=600,lowpass=f=6000,afade=t=in:d=0.42:curve=exp,afade=t=out:st=0.45:d=0.15,"
           "aformat=channel_layouts=stereo", whoosh])
wh = [f - 0.45 for f in FLASH]

cmd = ["ffmpeg", "-v", "error", "-y", "-i", base, "-i", fala_vo, "-i", musica]
for _ in wh:
    cmd += ["-i", whoosh]
cmd += ["-i", LOGO_BRANCO]
il = 3 + len(wh)
v0 = "[0:v]"
if IA_UBS:
    cmd += ["-i", IA_UBS]
    dur_ubs = segs[11][2]
    fc_ia = (f"[{il + 1}:v]fps={FPS},trim=0:{dur_ubs:.3f},setpts=PTS-STARTPTS+{T_VO:.3f}/TB,scale={W}:{H},setsar=1[ia];"
             f"[0:v][ia]overlay=0:0:eof_action=pass:enable='between(t,{T_VO:.3f},{T_VO + dur_ubs - 0.02:.3f})'[v0ia];")
    v0 = "[v0ia]"
else:
    fc_ia = ""
fc = (fc_ia + f"{v0}ass='{ASS}':fontsdir='{fontes}'[va];"
      f"[{il}:v]scale=210:-1,format=rgba,colorchannelmixer=aa=0.72,split[lg][lgs];"
      "[lgs]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.35,boxblur=6[lsh];"
      f"[va][lsh]overlay=W-w-44:78:enable='lt(t,{T_FIM:.2f})'[vb];"
      f"[vb][lg]overlay=W-w-48:72:enable='lt(t,{T_FIM:.2f})'[vout];"
      "[0:a]acompressor=threshold=-24dB:ratio=3:makeup=2,volume=1.8[ab];"
      f"[1:a]acompressor=threshold=-24dB:ratio=3:makeup=2,volume=1.8,adelay={int(T_VO * 1000)}:all=1[avo];"
      f"[2:a]volume='{vol_m}':eval=frame[am];")
for k, w0 in enumerate(wh):
    fc += f"[{3 + k}:a]volume=0.35,adelay={int(w0 * 1000)}:all=1[w{k}];"
fc += ("[ab][avo][am]" + "".join(f"[w{k}]" for k in range(len(wh))) +
       f"amix=inputs={3 + len(wh)}:normalize=0:duration=first,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.5:LRA=9[aout]")
cmd += ["-filter_complex", fc, "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium",
        "-crf", "21", "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-ar", "48000", "-movflags", "+faststart", os.path.join(AQUI, f"video{SUFIXO}.mp4")]
sh(cmd)
print(f"Pronto: video.mp4 ({TOTAL:.1f}s)")
