#!/usr/bin/env python3
"""Texto ATRÁS da cena: o lettering só aparece no céu, e tudo que está na frente do céu
(prédios, postes, árvores, fios, pérgola) passa por cima das letras.

Como funciona, quadro a quadro:
  1. máscara do céu por cor (nuvem clara/pouco saturada ou azul-céu claro), só as regiões
     ligadas à borda de cima da imagem; postes azuis saturados e escuros ficam de fora;
  2. opcional: escurecer o céu (--escurecer, padrão 0 = cor original);
  3. o texto (renderizado sobre preto e sobre branco para extrair o alfa) é aplicado
     multiplicado pela máscara do céu.

Uso:
  python3 ferramentas/atras.py -v cena.mp4 -t texto.ass -o saida.mp4 [-m mascara_ceu.mp4] [--escurecer 0]
  --quadro SEG  salva só um quadro de teste (máscara + resultado) em saida.png
"""
import argparse, subprocess, sys
from pathlib import Path
import numpy as np
import cv2

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "ferramentas" / "fontes" / "ttf"


def mascara_ceu(bgr):
    h, w = bgr.shape[:2]
    pequeno = cv2.resize(bgr, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(pequeno, cv2.COLOR_BGR2HSV)
    H, S, V = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
    nuvem = (V >= 135) & (S <= 65)
    azul = (H >= 92) & (H <= 122) & (V >= 115) & (S <= 210)  # poste azul é bem mais escuro (V~65)
    cand = (nuvem | azul).astype(np.uint8)
    # textura: céu é liso; fachadas/telhados claros têm bordas fortes
    cinza = cv2.cvtColor(pequeno, cv2.COLOR_BGR2GRAY)
    borda = cv2.morphologyEx(cinza, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    cand[borda > 60] = 0
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, rot, est, _ = cv2.connectedComponentsWithStats(cand, connectivity=4)
    topo = set(np.unique(rot[: max(2, rot.shape[0] // 25), :])) - {0}  # encosta na faixa de cima
    grandes = {i for i in topo if est[i, cv2.CC_STAT_AREA] > 400}
    m = np.isin(rot, list(grandes)).astype(np.uint8) * 255
    # céu só na metade de cima (evita vazar para calçada cinza clara)
    m[int(0.55 * m.shape[0]):] = 0
    # preenche buracos fechados dentro do céu (textura de nuvem); postes, fios e árvores
    # encostam na parte de baixo ou nas laterais e continuam na frente do texto
    inv = (255 - m)
    n2, rot2, est2, _ = cv2.connectedComponentsWithStats(inv, connectivity=8)
    borda_ids = set(np.unique(np.concatenate([rot2[0], rot2[-1], rot2[:, 0], rot2[:, -1]])))
    lim = 0.04 * m.size  # nuvens escuras fechadas no céu; postes encostam no chão e ficam fora
    for i in range(1, n2):
        if i not in borda_ids and est2[i, cv2.CC_STAT_AREA] < lim:
            m[rot2 == i] = 255
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    rampa = np.clip((0.55 * h - np.arange(h)) / (0.05 * h), 0, 1)[:, None]
    m = (m * rampa).astype(np.uint8)
    m = cv2.GaussianBlur(m, (5, 5), 0)
    return m.astype(np.float32) / 255.0


def ler(cmd, w, h, ch=3):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * ch
    while True:
        b = p.stdout.read(n)
        if len(b) < n:
            break
        yield np.frombuffer(b, np.uint8).reshape(h, w, ch)
    p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-v", required=True)
    ap.add_argument("-t", required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("--escurecer", type=float, default=0.0)
    ap.add_argument("-m", help="vídeo de máscara do céu (branco = céu), ex.: Magnific video_segment; sem ele, máscara por cor")
    ap.add_argument("--quadro", type=float)
    a = ap.parse_args()
    pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=width,height,r_frame_rate:format=duration", "-of", "csv=p=0", a.v],
                        capture_output=True, text=True).stdout.split()
    w, h, fr = pr[0].split(",")
    w, h = int(w), int(h)
    dur = float(pr[1])
    ass = f"ass='{Path(a.t).resolve()}':fontsdir='{FONTES}'"
    ss = ["-ss", str(a.quadro)] if a.quadro is not None else []
    nq = ["-frames:v", "1"] if a.quadro is not None else []

    def texto(cor):
        src = f"color={cor}:s={w}x{h}:r={fr}:d={dur}"
        # com -ss no lavfi o tempo do .ass acompanha (setpts mantém o relógio)
        filt = f"{ass}" if not ss else f"setpts=PTS+{a.quadro}/TB,{ass}"
        return ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", src, "-vf", filt, *nq,
                "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]

    cena = ["ffmpeg", "-v", "error", *ss, "-i", a.v, *nq, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    out = None
    if a.quadro is None:
        out = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                "-s", f"{w}x{h}", "-r", fr, "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                "-crf", "15", "-pix_fmt", "yuv420p", a.o], stdin=subprocess.PIPE)
    k = 0
    if a.m:
        masc = ler(["ffmpeg", "-v", "error", *ss, "-i", a.m, *nq, "-vf", f"scale={w}:{h},format=gray",
                    "-f", "rawvideo", "-pix_fmt", "gray", "-"], w, h, 1)
    else:
        masc = iter(lambda: None, 0)
    for f, tk, tw, mk in zip(ler(cena, w, h), ler(texto("black"), w, h), ler(texto("white"), w, h), masc):
        f = f.astype(np.float32)
        tk, tw = tk.astype(np.float32), tw.astype(np.float32)
        alfa = np.clip(1 - (tw - tk).mean(axis=2, keepdims=True) / 255.0, 0, 1)
        cor = np.where(alfa > 0.004, tk / np.maximum(alfa, 0.004), 0)
        if mk is not None:
            m = cv2.GaussianBlur(mk, (3, 3), 0).astype(np.float32)[..., None] / 255.0
        else:
            m = mascara_ceu(f.astype(np.uint8))[..., None]
        f = f * (1 - a.escurecer * m)
        al = alfa * m
        r = np.clip(f * (1 - al) + cor * al, 0, 255).astype(np.uint8)
        if out:
            out.stdin.write(r.tobytes())
        else:
            dest = Path(a.o).with_suffix(".png")
            cv2.imwrite(str(dest), np.hstack([r, cv2.cvtColor((m[..., 0] * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)]))
            print(dest)
        k += 1
    if out:
        out.stdin.close()
        out.wait()
        print(f"{a.o}: {k} quadros")


if __name__ == "__main__":
    main()
