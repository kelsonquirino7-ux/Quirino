from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
EM = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
def emoji(ch, size, ang):
    im = Image.new("RGBA", (160, 160)); d = ImageDraw.Draw(im)
    d.text((80, 80), ch, font=EM, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)
    # sombra suave azul
    sh = Image.new("RGBA", im.size, (29, 79, 143, 0)); sh.putalpha(im.getchannel("A").point(lambda a: a * 0.5))
    base = Image.new("RGBA", (size + 16, size + 16)); base.alpha_composite(sh, (12, 12)); base.alpha_composite(im, (4, 4))
    return base.rotate(ang, expand=True, resample=Image.BICUBIC)
def vazar(im):
    a = np.array(im); al = a[..., 3]
    white = (a[..., 0] > 200) & (a[..., 1] > 200) & (a[..., 2] > 200) & (al > 100)
    m = Image.fromarray(np.where(white, 255, 0).astype(np.uint8))
    m = m.resize((m.width + 4, m.height + 4)); m = Image.new("L", (im.width + 4, im.height + 4)); m.paste(Image.fromarray(np.where(white, 255, 0).astype(np.uint8)), (2, 2))
    ImageDraw.floodfill(m, (0, 0), 128, thresh=10)
    inside = np.array(m)[2:-2, 2:-2] == 0
    a[..., 3] = np.where(inside, 0, al)
    return Image.fromarray(a)
itens = [  # arquivo, vazar?, emojis (esq, dir), largura do texto
    ("let/l1.png", False,  ("🎓", "⭐"), 820),
    ("let/l2.png", True,  ("🦁", "🎉"), 800),
    ("let/l3.png", False, ("📜", "👏"), 780),
    ("let/l4.png", True,  ("🏆", "🥇"), 780),
    ("let/l5.png", True,  ("🚫", "💙"), 800),
    ("let/l6.png", False, ("🙅", "✋"), 760),
]
for n, (f, vz, (e1, e2), lw) in enumerate(itens, 1):
    im = Image.open(f).convert("RGBA"); im = im.crop(im.getbbox())
    if vz: im = vazar(im)
    im = im.resize((lw, int(lw * im.height / im.width)), Image.LANCZOS)
    es = 120
    a, b = emoji(e1, es, 10), emoji(e2, es, -10)
    W = 1080; H = max(im.height, a.height) + 20
    out = Image.new("RGBA", (W, H)); x0 = (W - lw) // 2
    out.alpha_composite(im, (x0, (H - im.height) // 2))
    out.alpha_composite(a, (max(0, x0 - a.width + 30), (H - a.height) // 2 - 10))
    out.alpha_composite(b, (min(W - b.width, x0 + lw - 30), (H - b.height) // 2 - 10))
    out.save(f"let/c{n}.png"); print(n, out.size)
