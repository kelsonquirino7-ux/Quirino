import sys, math, subprocess
from PIL import Image
src,out,T,mode=sys.argv[1],sys.argv[2],float(sys.argv[3]),sys.argv[4]
im=Image.open(src).convert('RGB'); W,H=im.size; OW,OH=1080,1920; N=int(T*30)
def ease(p): return 0.5-0.5*math.cos(math.pi*p)
p=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-crf','15','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for f in range(N):
    e=ease(f/(N-1))
    if mode=='abertura':   # zoom-in lento no loteamento
        z=1.0+0.14*e; cx=W*(0.42+0.02*e); cy=H*(0.5+0.03*e); ang=0
    elif mode=='cidade':   # zoom 1.15 e sobe do terreno para a cidade
        z=1.15+0.03*e; cx=W*0.62; cy=H*(0.60-0.18*e); ang=0
    elif mode=='revela':   # começa fechado no terreno e abre revelando o empreendimento
        z=1.30-0.30*e; cx=W*0.52; cy=H*(0.56-0.06*e); ang=0
    else:                  # aérea de cima: rotação lenta + zoom
        z=1.13+0.08*e; cx=W*0.47; cy=H*0.5; ang=math.radians(-3.0*e)
    wh=H/z; ww=wh*9/16; s=ww/OW  # unidades fonte por pixel saída
    cx=min(max(cx,ww/2+1),W-ww/2-1); cy=min(max(cy,wh/2+1),H-wh/2-1)
    ca,sa=math.cos(ang),math.sin(ang)
    # mapeamento saída->fonte
    a=s*ca; b=-s*sa; d=s*sa; e2=s*ca
    c=cx-a*OW/2-b*OH/2; f2=cy-d*OW/2-e2*OH/2
    fr=im.transform((OW,OH),Image.AFFINE,(a,b,c,d,e2,f2),resample=Image.BICUBIC)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('ok',out)
