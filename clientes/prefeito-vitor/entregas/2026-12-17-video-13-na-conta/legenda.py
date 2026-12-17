# gera legenda.srt e legenda.ass a partir da transcrição corrigida
import json,sys,re
r=json.load(open(sys.argv[1])); out=sys.argv[2]
words=[]
for s in r['segments']:
    for w in s['words']:
        words.append([w['word'].strip(),w['start'],w['end']])
# correções da transcrição
fix={'Posto,':'Povo,','seguimento':'discernimento','mano':'manda'}
res=[];i=0
while i<len(words):
    t,a,b=words[i]
    if t.startswith('Quintovo'): i+=1; continue          # trecho inaudível: sem legenda
    if t=='de' and i+1<len(words) and words[i+1][0]=='seguimento': i+=1; continue
    if t=='o' and i+1<len(words) and words[i+1][0]=='mano': i+=1; continue
    if t=='Senhor' and words[i+1][0]=='Natal,': res.append(['seu',a,b]); i+=1; continue
    if t=='nós,' and words[i+1][0]=='Santanópolis,': res.append(['nossa',a,b]); i+=1; continue
    if t=='absorvê' and words[i+1][0]=='-las,': res.append(['absorvê-las,',a,words[i+1][2]]); i+=2; continue
    res.append([fix.get(t,t),a,b]); i+=1
# blocos curtos
chunks=[];cur=[]
for w in res:
    cur.append(w)
    txt=' '.join(x[0] for x in cur)
    if len(cur)>=5 or len(txt)>=24 or re.search(r'[.,!?]$',w[0]) and len(cur)>=2:
        chunks.append(cur);cur=[]
if cur: chunks.append(cur)
def ts(t,ass=False):
    h=int(t//3600);m=int(t%3600//60);s=t%60
    return f"{h}:{m:02d}:{s:05.2f}" if ass else f"{h:02d}:{m:02d}:{int(s):02d},{int((s%1)*1000):03d}"
srt=[];ev=[]
for k,c in enumerate(chunks):
    a=c[0][1]; b=chunks[k+1][0][1] if k+1<len(chunks) else c[-1][2]+0.4
    b=min(b,c[-1][2]+0.6)
    txt=' '.join(x[0] for x in c).rstrip(',')
    srt.append(f"{k+1}\n{ts(a)} --> {ts(b)}\n{txt}\n")
    ev.append(f"Dialogue: 0,{ts(a,1)},{ts(b,1)},Leg,,0,0,0,,{{\\fad(60,60)\\t(0,120,\\fscx104\\fscy104)\\t(120,220,\\fscx100\\fscy100)}}{txt}")
open(out+'.srt','w').write('\n'.join(srt))
# legenda pequena, branca, contorno verde escuro do brief (#015927 -> BGR 275901), contraste 9:1
open(out+'.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Leg,Montserrat Thin ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H00275901,&H64000000,0,0,0,0,100,100,0,0,1,5,2,2,90,90,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n')
print(len(chunks),'blocos')
