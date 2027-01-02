"""Corta as gravações (vozes/*.mp3), intercala o diálogo e gera timeline.json + voz.wav.
uso: python voz.py <pasta do modelo vosk> <pasta de saída>"""
import json, sys, subprocess, numpy as np, soundfile as sf
from vosk import Model, KaldiRecognizer, SetLogLevel
import alinhar
MOD,OUT=sys.argv[1:3]; SR=48000; PAUSA=0.30   # pausa interna máxima
CORTES={"A":("vozes/laranja.mp3",[0,6.95,15.43,20.50,27.71,37.33,42.27,49.45,58.94,70.50,99]),
        "B":("vozes/azul.mp3",[0,4.10,5.61,10.30,12.70,15.58,20.12,22.95,99])}
def ler(f,sr): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True,check=True).stdout,np.float32)
def enxugar(a):
    h=480; e=np.array([np.sqrt(np.mean(a[i:i+h]**2)) for i in range(0,len(a)-h,h)])
    on=np.where(e>0.012)[0]; i0=max(0,on[0]-4); i1=min(len(e),on[-1]+10); keep=[]; i=i0
    while i<i1:
        if e[i]>0.012: keep.append((i,i+1)); i+=1; continue
        j=i
        while j<i1 and e[j]<=0.012: j+=1
        mx=int(PAUSA*100)
        if j-i>mx: keep+=[(i,i+mx//2+4),(j-mx//2+4,j)]
        else: keep.append((i,j))
        i=j
    # junta trechos contíguos e costura com crossfade curto
    m=[list(keep[0])]
    for a0,b0 in keep[1:]:
        if a0==m[-1][1]: m[-1][1]=b0
        else: m.append([a0,b0])
    y=a[m[0][0]*h:m[0][1]*h].copy(); f=240; r=np.linspace(0,1,f,dtype=np.float32)
    for a0,b0 in m[1:]:
        s=a[a0*h:b0*h].copy(); y[-f:]=y[-f:]*(1-r)+s[:f]*r; y=np.concatenate([y,s[f:]])
    r=np.linspace(0,1,480,dtype=np.float32); y[:480]*=r; y[-480:]*=r[::-1]; return y
SetLogLevel(-1); M=Model(MOD); it={}
for w,(f,c) in CORTES.items():
    a=ler(f,SR); it[w]=iter([enxugar(a[int(x*SR):int(y*SR)]) for x,y in zip(c,c[1:])])
L=json.load(open("roteiro.json")); t=0.25; prev=None; parts=[]
for l in L:
    a=next(it[l["w"]]); a=a*(0.13/np.sqrt(np.mean(a[np.abs(a)>0.01]**2)))
    if prev is not None: t+=0.60 if prev!=l["s"] else 0.14
    prev=l["s"]; l["start"]=round(t,3); l["dur"]=round(len(a)/SR,3)
    b=(np.clip(a[::3],-1,1)*32767).astype(np.int16); r=KaldiRecognizer(M,16000); r.SetWords(True); h=[]
    for j in range(0,len(b),4000):
        if r.AcceptWaveform(b[j:j+4000].tobytes()): h+=json.loads(r.Result()).get("result",[])
    h+=json.loads(r.FinalResult()).get("result",[])
    l["words"]=alinhar.words(l,[[x["word"],x["start"]] for x in h])
    q=SR//30; l["env"]=[round(float(min(1,np.sqrt(np.mean(a[j:j+q]**2))/0.24)),2) for j in range(0,len(a),q)]
    parts.append((t,a)); t+=len(a)/SR
    print(f"{l['start']:6.2f} {l['w']} {l['dur']:5.2f}"," ".join(f"{w}@{x:.1f}" for w,x in l["words"]))
    print("       ouvido:"," ".join(x["word"] for x in h))
T=t+2.6; y=np.zeros(int(T*SR),np.float32)
for s,a in parts: j=int(s*SR); y[j:j+len(a)]+=a
sf.write(f"{OUT}/voz.wav",y,SR); json.dump({"dur":round(T,3),"lines":L},open("timeline.json","w"),ensure_ascii=False)
print("TOTAL",round(T,2))
