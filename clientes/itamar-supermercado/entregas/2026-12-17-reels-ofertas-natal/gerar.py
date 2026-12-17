#!/usr/bin/env python3
"""Reels Itamar — ofertas de Natal.
Gera legenda.ass (legenda palavra a palavra + lettering) e renderiza o vídeo final.
Uso: python3 gerar.py <bruto.mp4> <pasta_emojis_mov>
Emojis: Noto Animated Emoji (Google, licença CC BY 4.0), convertidos para .mov com alfa.
"""
import json, subprocess, sys, unicodedata
from fontTools.ttLib import TTFont
from pathlib import Path
from PIL import ImageFont

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
FONTE = RAIZ / "ferramentas/fontes/ttf/anton-regular.ttf"
VINHETA = RAIZ / "clientes/itamar-supermercado/modelos/vinheta-9x16.png"
W, H = 1080, 1920
VH = 1000                    # altura do vídeo principal (ampliado 1,39x com lanczos)
VY = 430                     # topo do vídeo principal
AMARELO, VERMELHO, MARROM, BRANCO = "#FFD302", "#FF291E", "#280E01", "#FFFFFF"


def c(hexa, a="00"):
    h = hexa.lstrip("#"); return f"&H{a}{h[4:6]}{h[2:4]}{h[0:2]}&"


def ts(s):
    cs = int(round(max(0, s) * 100))
    return f"{cs//360000}:{cs//6000%60:02d}:{cs//100%60:02d}.{cs%100:02d}"


_t = TTFont(FONTE); _o = _t["OS/2"]
EM = _t["head"].unitsPerEm / (_o.usWinAscent + _o.usWinDescent)   # libass: tamanho = altura da linha
fnt = {}
def larg(txt, size):
    px = round(size * EM * 4)
    if px not in fnt: fnt[px] = ImageFont.truetype(str(FONTE), px)
    return fnt[px].getlength(txt) / 4

def caber(txt, size, maxw):
    w = larg(txt, size) + len(txt)  # + espaçamento de 1px por letra
    return min(100, int(100 * maxw / w)) if w else 100

ev = []
# ---------- legenda palavra a palavra (blocos de até 3 palavras) ----------
segs = json.loads((AQUI / "transcricao.json").read_text())
LS, LY = 150, VY + VH + 150
for s in segs:
    ws = [(unicodedata.normalize("NFC", w["word"].strip()), w["start"], w["end"]) for w in s["words"]]
    blocos, b = [], []
    for w in ws:
        b.append(w)
        if len(b) == 3 or w[0][-1] in ",.?!": blocos.append(b); b = []
    if b: blocos.append(b)
    for bi, b in enumerate(blocos):
        fim_bloco = blocos[bi + 1][0][1] if bi + 1 < len(blocos) else s["end"] + 0.25
        for i, (p, a, z) in enumerate(b):
            fim = b[i + 1][1] if i + 1 < len(b) else fim_bloco
            partes = [(f"{{\\1c{c(AMARELO)}}}{q.upper().rstrip(',.')}{{\\1c{c(BRANCO)}}}" if j == i else q.upper().rstrip(',.'))
                      for j, (q, _, _) in enumerate(b)]
            pop = r"\fscx85\fscy85\t(0,90,\fscx100\fscy100)" if i == 0 else ""
            fx = caber(" ".join(q.rstrip(",.") for q, _, _ in b).upper(), LS, 940)
            ev.append((5, a, fim, "Legenda", f"{{\\an5\\pos({W//2},{LY})\\fscx{fx}\\fscy{fx}{pop}}}" + " ".join(partes)))

# ---------- lettering (frases de impacto) ----------
emojis = []
for linha in (AQUI / "lettering.txt").read_text().splitlines():
    if not linha.strip() or linha.startswith("#"): continue
    t, l1, l2, e1, e2 = [x.strip() for x in linha.split("|")]
    a, z = map(float, t.split("-"))
    s1, s2 = 190, 260
    f1, f2 = caber(l1, s1, 700), caber(l2, s2, 820)
    rot = r"\frz3"
    ent = r"\fscx{0}\fscy{0}\t(0,150,\fscx{1}\fscy{1})\t(150,230,\fscx{2}\fscy{2})\fad(0,150)"
    ev.append((7, a, z, "L1", f"{{\\an5\\pos({W//2},115){rot}" + ent.format(f1*0.4, f1*1.1, f1) + f"}}{l1}"))
    ev.append((7, a + 0.12, z, "L2", f"{{\\an5\\pos({W//2},295){rot}" + ent.format(f2*0.4, f2*1.12, f2) + f"}}{l2}"))
    emojis += [(e1, a + 0.15, z, 5, 345), (e2, a + 0.3, z, W - 235, 0)]

cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Legenda,Anton,{LS},{c(BRANCO)},{c(BRANCO)},{c(VERMELHO)},{c(MARROM,'60')},0,0,0,0,100,100,1,0,1,11,6,5,0,0,0,1
Style: L1,Anton,190,{c(VERMELHO)},{c(VERMELHO)},{c(BRANCO)},{c(MARROM,'40')},0,0,0,0,100,100,1,0,1,10,10,5,0,0,0,1
Style: L2,Anton,260,{c(AMARELO)},{c(AMARELO)},{c(MARROM)},{c(MARROM,'40')},0,0,0,0,100,100,1,0,1,12,12,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev.sort(key=lambda e: (e[1], e[0]))
(AQUI / "legenda.ass").write_text(cab + "".join(
    f"Dialogue: {l},{ts(a)},{ts(z)},{st},,0,0,0,,{t}\n" for l, a, z, st, t in ev), encoding="utf-8")

# ---------- render ----------
bruto, pasta_emo = sys.argv[1], Path(sys.argv[2])
ent = ["-i", bruto]
F = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.12[bg];"
     f"[b]scale=-2:{VH}:flags=lanczos,unsharp=5:5:0.4,crop={W}:{VH}[fg];[bg][fg]overlay=0:{VY},setsar=1[v0];")
atual = "v0"
for n, (cod, a, z, x, y) in enumerate(emojis, 1):
    ent += ["-stream_loop", "-1", "-itsoffset", f"{a}", "-i", str(pasta_emo / f"{cod}.mov")]
    F += (f"[{n}:v]trim=duration={z-a+0.1},setpts=PTS-STARTPTS+{a}/TB,"
          f"fade=t=in:st={a}:d=0.15:alpha=1,fade=t=out:st={z-0.15}:d=0.15:alpha=1[e{n}];"
          f"[{atual}][e{n}]overlay={x}:{y}:eof_action=pass:enable='between(t,{a},{z})'[w{n}];")
    atual = f"w{n}"
fd = str(RAIZ / "ferramentas/fontes/ttf")
F += f"[{atual}]subtitles='{AQUI/'legenda.ass'}':fontsdir='{fd}',format=yuv420p[vm];"
k = len(emojis) + 1
ent += ["-loop", "1", "-t", "3", "-i", str(VINHETA), "-f", "lavfi", "-t", "3", "-i", "anullsrc=r=48000:cl=stereo"]
F += (f"[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];"
      f"[{k}:v]scale={W}:{H},setsar=1,fps=30,format=yuv420p,fade=t=in:st=0:d=0.4[vf];"
      f"[vm][a0][vf][{k+1}:a]concat=n=2:v=1:a=1[vo][ao]")
saida = AQUI / "itamar-reels-ofertas-natal.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", F, "-map", "[vo]", "-map", "[ao]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-r", "30",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(saida)], check=True)
print("Pronto:", saida)
