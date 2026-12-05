#!/usr/bin/env python3
"""Lettering cinético estilo Reels: frases empilhadas, cada linha esticada até a largura
do bloco, palavras entrando uma a uma (pop + fade), com palavras em script (Kaushan Script)
e palavras "fantasma" (branco translúcido). Gera um .ass para queimar com ffmpeg/libass.

Roteiro (.txt), uma frase por linha:
    INICIO-FIM  LINHA / LINHA / LINHA
  - tempos em segundos ou M:SS(.d)
  - "~texto" = linha em script (minúscula, inclinada)
  - "°TEXTO" = linha fantasma (branco 58%)
  - "*TEXTO" = linha em caixa na cor do cliente (video.json "caixa")
  - "@1.2 TEXTO" = entra 1,2 s depois do início da frase (padrão: 0,32 s por linha)
  - linhas começando com # são ignoradas
Opções por frase (no fim, entre colchetes): [y=0.30 w=0.7 x=0.6] centro vertical, largura e centro horizontal do bloco
(frações da tela). Para texto atrás da cena, ponha o bloco no céu e use ferramentas/atras.py.

Uso: python3 ferramentas/lettering.py -c <cliente> -r roteiro.txt -o saida.ass [-f 9x16|16x9]
"""
import argparse, json, re, sys
from pathlib import Path
from fontTools.ttLib import TTFont
from PIL import ImageFont

RAIZ = Path(__file__).resolve().parent.parent
TTF = RAIZ / "ferramentas" / "fontes" / "ttf"
SCRIPT = ("Kaushan Script", TTF / "kaushan-script-latin-400-normal.ttf")


def seg(t):
    s = 0.0
    for x in t.strip().replace(",", ".").split(":"):
        s = s * 60 + float(x)
    return s


def ts(s):
    cs = int(round(max(0.0, s) * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def cor_ass(h, a="00"):
    h = h.lstrip("#")
    return f"&H{a}{h[4:6]}{h[2:4]}{h[0:2]}".upper()


class Fonte:
    """Mede a tinta do texto na mesma escala do libass (\\fs = winAscent + winDescent)."""

    def __init__(self, nome, arq):
        t = TTFont(arq)
        o = t["OS/2"]
        self.nome, self.upm = nome, t["head"].unitsPerEm
        self.asc, self.desc = o.usWinAscent, o.usWinDescent
        self.f = ImageFont.truetype(str(arq), size=self.upm)  # 1 unidade = 1 px

    def k(self, fs):  # px por unidade de fonte para um \fs
        return fs / (self.asc + self.desc)

    def tinta(self, txt, fs):
        """(largura de avanço, topo da tinta acima da base, base abaixo do topo da caixa)"""
        x0, y0, x1, y1 = self.f.getbbox(txt, anchor="ls")
        k = self.k(fs)
        return self.f.getlength(txt) * k, -y0 * k, self.asc * k, x0 * k, y1 * k


def ler_roteiro(arq):
    frases = []
    for n, l in enumerate(Path(arq).read_text(encoding="utf-8").splitlines(), 1):
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        m = re.match(r"^([\d:.,]+)\s*-\s*([\d:.,]+)\s+(.+?)\s*(\[[^\]]*\])?$", l)
        if not m:
            sys.exit(f"linha {n} fora do formato 'INICIO-FIM LINHA / LINHA': {l}")
        opc = dict(re.findall(r"(\w+)=([\w.\-]+)", m[4] or ""))
        linhas = []
        for i, p in enumerate(x.strip() for x in m[3].split("/")):
            atraso = None
            mm = re.match(r"^@([\d.]+)\s+(.*)$", p)
            if mm:
                atraso, p = float(mm[1]), mm[2]
            tipo = {"~": "script", "°": "fantasma", "*": "caixa"}.get(p[:1], "normal")
            if tipo != "normal":
                p = p[1:].strip()
            linhas.append(dict(txt=p if tipo == "script" else p.upper(), tipo=tipo,
                               atraso=atraso if atraso is not None else 0.32 * i))
        frases.append((seg(m[1]), seg(m[2]), linhas, opc))
    return frases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-c", required=True)
    ap.add_argument("-r", required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("-f", default="9x16")
    a = ap.parse_args()
    cfg = json.loads((RAIZ / "clientes" / a.c / "video.json").read_text(encoding="utf-8"))
    W, H = (1080, 1920) if a.f == "9x16" else (1920, 1080)
    base = Fonte(cfg["fonte"], TTF / cfg["arquivo_fonte"])
    scr = Fonte(*SCRIPT)
    caixa, tcaixa = cor_ass(cfg["caixa"]), cor_ass(cfg["texto_caixa"])

    BW0 = W * (0.80 if a.f == "9x16" else 0.46)      # largura padrão do bloco
    FS_MAX = H * 0.15                                   # linha curta não vira um muro
    ev = []
    for ini, fim, linhas, opc in ler_roteiro(a.r):
        cy = float(opc.get("y", 0.42)) * H
        BW = float(opc.get("w", BW0 / W)) * W
        X0 = float(opc.get("x", 0.5)) * W - BW / 2
        # 1) tamanho de cada linha: estica até a largura do bloco
        med = []
        for ln in linhas:
            f = scr if ln["tipo"] == "script" else base
            larg1 = f.tinta(ln["txt"], 100)[0] / 100
            fs = min(BW / larg1, FS_MAX * (1.15 if ln["tipo"] == "script" else 1))
            if ln["tipo"] == "script":
                fs *= 0.92
            if ln["tipo"] == "caixa":
                fs *= 0.86
            adv, topo, baseline, x0, desce = f.tinta(ln["txt"], fs)
            med.append((f, fs, adv, topo, baseline, x0, desce))
        # 2) empilha pelas bases, entrelinha apertada (script se sobrepõe às vizinhas)
        y, bases = 0.0, []
        for i, (ln, (f, fs, adv, topo, bl, x0, desce)) in enumerate(zip(linhas, med)):
            if i == 0:
                y = topo
            else:
                gap = topo * (0.14 if ln["tipo"] != "script" else -0.12)
                if linhas[i - 1]["tipo"] == "script":
                    gap = topo * 0.10
                if ln["tipo"] == "caixa" or linhas[i - 1]["tipo"] == "caixa":
                    gap = topo * 0.42
                y += gap + topo
            bases.append(y)
            if ln["tipo"] == "script":
                y += desce * 0.75
        total = bases[-1] + (med[-1][6] if linhas[-1]["tipo"] == "script" else 0)
        y0 = cy - total / 2
        # 3) eventos
        for i, (ln, (f, fs, adv, topo, bl, x0, desce)) in enumerate(zip(linhas, med)):
            t0 = ini + ln["atraso"]
            if t0 >= fim:
                continue
            yb = y0 + bases[i]
            top = yb - bl                      # topo da caixa do libass (\an7)
            if ln["tipo"] == "script":
                x = X0 + BW - adv - BW * 0.02
                giro = r"\frz7"
            else:
                x, giro = X0 - x0, ""
            ent = int(min(160, (fim - t0) * 400))
            pop = rf"\fscx135\fscy135\t(0,{ent},0.6,\fscx100\fscy100)"
            if ln["tipo"] == "script":
                pop = rf"\fscx70\fscy70\t(0,{ent + 60},0.6,\fscx100\fscy100)"
            fade = r"\fad(110,140)"
            org = rf"\org({x + adv / 2:.0f},{yb - topo / 2:.0f})"
            comum = rf"\an7\pos({x:.0f},{top:.0f}){org}\fn{f.nome}\fs{fs:.1f}{giro}\bord0\shad0"
            a_, z_ = ts(t0), ts(fim)
            if ln["tipo"] == "caixa":
                pad = topo * 0.32
                bx0, bx1 = x + x0 - pad, x + adv + pad * 0.6
                by0, by1 = yb - topo - pad, yb + pad
                desenho = f"m {bx0:.0f} {by0:.0f} l {bx1:.0f} {by0:.0f} l {bx1:.0f} {by1:.0f} l {bx0:.0f} {by1:.0f}"
                ev.append((1, a_, z_, rf"{{\an7\pos(0,0){org}\bord0\shad0\1c{caixa}{fade}"
                                       rf"\fscx135\fscy135\t(0,{ent},0.6,\fscx100\fscy100)\p1}}{desenho}"))
                ev.append((2, a_, z_, rf"{{{comum}\1c{tcaixa}{fade}{pop}}}{ln['txt']}"))
                continue
            alfa = "&H6A&" if ln["tipo"] == "fantasma" else "&H00&"
            # sombra suave (camada 0) para leitura sobre céu claro + texto (camada 2)
            ev.append((0, a_, z_, rf"{{{comum}\bord{fs * 0.06:.0f}\1c&H000000&\3c&H000000&\1a&H40&\3a&H78&\blur{fs * 0.12:.0f}{fade}{pop}}}{ln['txt']}"))
            ev.append((2, a_, z_, rf"{{{comum}\1c&HFFFFFF&\1a{alfa}{fade}{pop}}}{ln['txt']}"))

    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Letter,{base.nome},100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    Path(a.o).parent.mkdir(parents=True, exist_ok=True)
    Path(a.o).write_text(cab + "".join(f"Dialogue: {l},{s},{e},Letter,,0,0,0,,{t}\n" for l, s, e, t in ev),
                         encoding="utf-8")
    print(f"{a.o}: {len(ev)} eventos")


if __name__ == "__main__":
    main()
