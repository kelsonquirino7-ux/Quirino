import sys,subprocess,os
sys.path.insert(0,os.path.dirname(__file__)); from plano import SEG
D=sys.argv[1]
for i,(c,si,a,b,tr,d,z0,z1) in enumerate(SEG):
    hin=d/2 if tr else 0
    nxt=SEG[i+1] if i+1<len(SEG) else None
    hout=(nxt[5]/2 if nxt and nxt[4] else 0)
    start=si-hin; pad=0
    if start<0: pad=-start; start=0
    dur=(b-a)+hin+hout-pad
    N=int(round((b-a+hin+hout)*30))
    zexpr=f"({z0}+({z1}-{z0})*on/{N})"
    if tr=="punch": zexpr+=f"*(1+0.28*pow(max(0,1-on/9),2))"
    if nxt and nxt[4]=="punch": zexpr+=f"*(1+0.30*pow(max(0,(on-{N-7})/7),2))"
    ab=(c=="ABERT")
    vf=(f"fps=30,scale=2160:3840,tpad=start_duration={pad}:start_mode=clone,"
        f"zoompan=z='{zexpr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
        "eq=contrast=1.07:saturation=1.2:brightness=0.005,curves=preset=medium_contrast:interp=pchip,"
        "unsharp=5:5:0.4,vignette=PI/5,format=yuv420p")
    out=f"{D}/seg/s{i:02d}.mp4"
    if ab: vf=vf.replace("eq=contrast=1.07:saturation=1.2:brightness=0.005,curves=preset=medium_contrast:interp=pchip,","")
    src=f"{D}/abertura_comp.mp4" if ab else f"{D}/bruto/obra/IMG_{c}.MOV"
    cmd=["ffmpeg","-v","error","-y","-ss",str(start),"-t",f"{dur+0.1:.3f}","-i",src,
         "-vf",vf,"-frames:v",str(N),"-an","-c:v","libx264","-preset","fast","-crf","16",out]
    subprocess.run(cmd,check=True); print(out,N,flush=True)
