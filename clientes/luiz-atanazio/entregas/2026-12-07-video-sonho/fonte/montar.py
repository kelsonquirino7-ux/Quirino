import subprocess,json
X=1.0
clips=[f"v/c{i:02d}.mp4" for i in range(1,12)]
dur=[float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",c]).decode()) for c in clips]
start=[0.0]
for i in range(1,len(clips)): start.append(start[-1]+dur[i-1]-X)
total=start[-1]+dur[-1]
# letterings: (png, inicio, fim)
L=[]
names=["l01","l02","l03","l04","l05","l06","l07","l08","l09"]
for i,n in enumerate(names):
    L.append((n,start[i]+0.45,start[i+1]+0.15))
s10,e10=start[9],start[10]
mid=s10+(e10-s10)/2
L.append(("l10a",s10+0.45,mid-0.05)); L.append(("l10b",mid+0.25,e10+0.15))
inp=[]; 
for c in clips: inp+=["-i",c]
for n,_,_ in L: inp+=["-loop","1","-framerate","30","-t",f"{total:.2f}","-i",f"lt/{n}.png"]
fc=[]; prev="[0:v]"
for i in range(1,len(clips)):
    off=start[i]; out=f"[x{i}]"
    fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}{out}"); prev=out
for k,(n,a,b) in enumerate(L):
    idx=len(clips)+k; fi=0.6; fo=0.4
    fc.append(f"[{idx}:v]format=rgba,fade=in:st={a:.2f}:d={fi}:alpha=1,fade=out:st={b-fo:.2f}:d={fo}:alpha=1[t{k}]")
    fc.append(f"{prev}[t{k}]overlay=x=0:y='28*(1-min(1,max(0,(t-{a:.2f})/0.8)))':eval=frame:enable='between(t,{a-0.05:.2f},{b+0.05:.2f})'[o{k}]"); prev=f"[o{k}]"
ridx=len(clips)+len(L); inp+=["-loop","1","-framerate","30","-t",f"{total:.2f}","-i","lt/rodape.png"]
r0=start[10]
fc.append(f"[{ridx}:v]format=rgba,fade=in:st=0.6:d=0.8:alpha=1,fade=out:st={r0:.2f}:d={X*0.6:.2f}:alpha=1[rod]")
fc.append(f"{prev}[rod]overlay=0:0:enable='lte(t,{r0+X:.2f})'[rr]"); prev="[rr]"
fc.append(f"{prev}fade=in:st=0:d=0.8,fade=out:st={total-0.6:.2f}:d=0.6,format=yuv420p[v]")
json.dump({"start":start,"dur":dur,"total":total,"letterings":L},open("timeline.json","w"),indent=1)
cmd=["ffmpeg","-nostdin","-v","error","-y"]+inp+["-filter_complex",";".join(fc),"-map","[v]","-r","30","-c:v","libx264","-crf","17","-preset","slow","-profile:v","high","-pix_fmt","yuv420p","-movflags","+faststart","v/montagem_sem_audio.mp4"]
subprocess.run(cmd,check=True); print(total)
