"""Pixeliza placas de veículo (padrão Mercosul, faixa azul) num trecho 1080x1920: privacidade.
Uso: python3 desfoca_placa.py entrada.mp4 saida.mp4"""
import subprocess, sys, numpy as np
from PIL import Image
W, H = 1080, 1920
ent, sai = sys.argv[1:3]
rd = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', ent, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', sai], stdin=subprocess.PIPE)
ult = None; achados = 0; n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    a = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy(); n += 1
    s = a[900:1920, 200:1080].astype(int)
    m = (s[..., 2] > 140) & (s[..., 0] < 80) & (s[..., 2] - s[..., 1] > 40)
    ys, xs = np.nonzero(m)
    if len(xs) > 300:
        mx, my = np.median(xs), np.median(ys); k = (abs(xs - mx) < 140) & (abs(ys - my) < 70)
        x0, x1, y0, y1 = xs[k].min() + 200, xs[k].max() + 200, ys[k].min() + 900, ys[k].max() + 900
        hb = max(y1 - y0, 20)
        ult = (max(0, x0 - 30), max(0, y0 - 25), min(W, x1 + 30), min(H, int(y1 + hb * 2.6 + 30))); achados += 1
    if ult:  # mantém a última caixa se a detecção falhar num quadro
        x0, y0, x1, y1 = ult
        reg = Image.fromarray(a[y0:y1, x0:x1])
        reg = reg.resize((max(1, (x1 - x0) // 22), max(1, (y1 - y0) // 22)), Image.BILINEAR).resize((x1 - x0, y1 - y0), Image.NEAREST)
        a[y0:y1, x0:x1] = np.asarray(reg)
    wr.stdin.write(a.tobytes())
wr.stdin.close(); wr.wait()
print(f'placa encontrada em {achados}/{n} quadros')
