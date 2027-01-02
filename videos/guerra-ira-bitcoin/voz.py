"""Gera as falas (Kokoro TTS), mede o tempo de cada palavra e monta timeline.json + voz.wav."""
import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from vosk import Model, KaldiRecognizer, SetLogLevel
M=sys.argv[1]; OUT=sys.argv[2]
SR=24000
k=Kokoro(f"{M}/kokoro-v1.0.onnx",f"{M}/voices-v1.0.bin")
# fala gerada um pouco lenta e reamostrada para cima: voz de bonequinho sem artefato
V={"A":("pm_alex",1.0,1.13),"B":("pf_dora",0.98,1.16)}
SetLogLevel(-1); wm=Model(f"{M}/vosk/vosk-model-small-pt-0.3")
L=json.load(open("roteiro.json")); t=0.35; prev=None; parts=[]
for i,l in enumerate(L):
    v,sp,p=V[l["w"]]
    a,_=k.create(l["t"],voice=v,speed=sp,lang="pt-br")
    idx=np.where(np.abs(a)>0.01)[0]; a=a[max(0,idx[0]-400):idx[-1]+1200]
    a=np.interp(np.arange(0,len(a)-1,p),np.arange(len(a)),a).astype(np.float32)
    a*=0.11/np.sqrt(np.mean(a[np.abs(a)>0.01]**2))
    if prev is not None: t+=0.62 if prev!=l["s"] else 0.16
    prev=l["s"]
    a16=np.interp(np.arange(0,len(a)-1,SR/16000),np.arange(len(a)),a).astype(np.float32)
    r=KaldiRecognizer(wm,16000); r.SetWords(True); ws=[]
    b16=(np.clip(a16,-1,1)*32767).astype(np.int16)
    for j in range(0,len(b16),4000):
        if r.AcceptWaveform(b16[j:j+4000].tobytes()): ws+=json.loads(r.Result()).get("result",[])
    ws+=json.loads(r.FinalResult()).get("result",[])
    l.update(start=round(t,3),dur=round(len(a)/SR,3),heard=[[w["word"],round(w["start"],2),round(w["end"],2)] for w in ws])
    h=800; l["env"]=[round(float(min(1,np.sqrt(np.mean(a[j:j+h]**2))/0.2)),2) for j in range(0,len(a),h)]
    parts.append((t,a)); t+=len(a)/SR
    print(f"{l['start']:6.2f} {l['w']} {l['dur']:5.2f} |",l["t"],"\n      OUVIDO:"," ".join(w[0] for w in l["heard"]))
T=t+1.9; y=np.zeros(int(T*SR),np.float32)
for s,a in parts: j=int(s*SR); y[j:j+len(a)]+=a
sf.write(f"{OUT}/voz.wav",y,SR); json.dump({"dur":round(T,3),"lines":L},open("timeline.json","w"),ensure_ascii=False)
print("TOTAL",T)
