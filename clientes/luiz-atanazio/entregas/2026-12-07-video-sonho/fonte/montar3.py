import subprocess,json
X=1.5
clips=[f"v3/s{i:02d}.mp4" for i in range(0,11)]+["v/c11.mp4"]
dur=[float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",c]).decode()) for c in clips]
start=[0.0]
for i in range(1,len(clips)): start.append(start[-1]+dur[i-1]-X)
total=start[-1]+dur[-1]
L=[]
for i,n in enumerate(["l01","l02","l03","l04","l05","l06","l07","l08","l09"],start=1):
    L.append((n,start[i]+0.9,start[i+1]+0.35))
s10,e10=start[10],start[11]; mid=(s10+e10)/2
L.append(("l10a",s10+0.9,mid-0.1)); L.append(("l10b",mid+0.3,e10+0.35))
inp=[]
for c in clips: inp+=["-i",c]
for n,_,_ in L: inp+=["-loop","1","-framerate","30","-t",f"{total:.2f}","-i",f"lt/{n}.png"]
fc=[]; prev="[0:v]"
for i in range(1,len(clips)):
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={start[i]:.3f}[x{i}]"); prev=f"[x{i}]"
for k,(n,a,b) in enumerate(L):
    idx=len(clips)+k
    fc.append(f"[{idx}:v]format=rgba,fade=in:st={a:.2f}:d=0.8:alpha=1,fade=out:st={b-0.6:.2f}:d=0.6:alpha=1[t{k}]")
    fc.append(f"{prev}[t{k}]overlay=x=0:y='24*(1-min(1,max(0,(t-{a:.2f})/1.0)))':eval=frame:enable='between(t,{a-0.05:.2f},{b+0.05:.2f})'[o{k}]"); prev=f"[o{k}]"
ridx=len(clips)+len(L); inp+=["-loop","1","-framerate","30","-t",f"{total:.2f}","-i","lt/rodape.png"]
r0=start[11]
fc.append(f"[{ridx}:v]format=rgba,fade=in:st=0.8:d=1.0:alpha=1,fade=out:st={r0:.2f}:d={X*0.6:.2f}:alpha=1[rod]")
fc.append(f"{prev}[rod]overlay=0:0:enable='lte(t,{r0+X:.2f})'[rr]")
fc.append(f"[rr]fade=out:st={total-0.7:.2f}:d=0.7,format=yuv420p[v]")
json.dump({"cenas":clips,"start":start,"dur":dur,"total":total,"letterings":L},open("timeline3.json","w"),indent=1)
cmd=["ffmpeg","-nostdin","-v","error","-y"]+inp+["-filter_complex",";".join(fc),"-map","[v]","-r","30","-c:v","libx264","-preset","slow","-b:v","9M","-maxrate","11M","-bufsize","18M","-pix_fmt","yuv420p","-profile:v","high","-movflags","+faststart","v3/reels3.mp4"]
subprocess.run(cmd,check=True); print("total",total)
