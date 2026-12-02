import sys,subprocess,os
sys.path.insert(0,os.path.dirname(__file__)); from plano import SEG
D=sys.argv[1]
XF={"zoomin":"zoomin","whipL":"slideleft","whipR":"slideright","whipU":"slideup","hblur":"hblur"}
inp=[];fc=[];blur=[]
for i,(c,si,a,b,tr,d,z0,z1) in enumerate(SEG):
    hin=d/2 if tr else 0
    nxt=SEG[i+1] if i+1<len(SEG) else None
    hout=(nxt[5]/2 if nxt and nxt[4] else 0)
    N=int(round((b-a+hin+hout)*30))
    inp+=["-i",f"{D}/seg/s{i:02d}.mp4"]
    fc.append(f"[{i}:v]tpad=stop_duration=3:stop_mode=clone,trim=end_frame={N},setpts=PTS-STARTPTS,settb=1/30[v{i}]")
prev="v0"
for i in range(1,len(SEG)):
    c,si,a,b,tr,d,*_=SEG[i]
    if tr and tr!="punch":
        fc.append(f"[{prev}][v{i}]xfade=transition={XF[tr]}:duration={d}:offset={a-d/2:.4f},settb=1/30[x{i}]")
        if tr.startswith("whip"):
            ang=90 if tr=="whipU" else 0
            blur.append(f"dblur=angle={ang}:radius=60:enable='between(t,{a-d/2:.3f},{a+d/2:.3f})'")

    else:
        if tr=="punch": blur.append(f"gblur=sigma=9:enable='between(t,{a-0.1:.3f},{a+0.12:.3f})'")
        fc.append(f"[{prev}][v{i}]concat=n=2:v=1:a=0,settb=1/30,fps=30[x{i}]")
    prev=f"x{i}"
fc.append(f"[{prev}]"+(",".join(blur) if blur else "null")+",format=yuv420p[out]")
cmd=["ffmpeg","-v","error","-y"]+inp+["-filter_complex",";".join(fc),"-map","[out]","-c:v","libx264","-preset","fast","-crf","16",f"{D}/base.mp4"]
subprocess.run(cmd,check=True)
