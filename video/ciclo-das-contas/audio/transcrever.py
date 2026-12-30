import json,numpy as np,difflib,unicodedata
from asr import rec,run
from scipy.io import wavfile
sr,y=wavfile.read('../el/v16.wav');y=y/32768.
e=np.sqrt(np.convolve(y**2,np.ones(320)/320,'same'))
# pausas
q=e<.006;S=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if j-i>.18*sr:S.append((i/sr,j/sr))
        i=j
    else:i+=1
# blocos de ~20 s cortados em pausas
cuts=[0.]
for a,b in S:
    m=(a+b)/2
    if m-cuts[-1]>14 and b-a>.3:cuts.append(m)
cuts.append(len(y)/sr);r=rec();tok=[];txt=[]
for a,b in zip(cuts,cuts[1:]):
    z=np.concatenate([np.zeros(4800),y[int(a*sr):int(b*sr)],np.zeros(4800)]);x=run(r,sr,z);txt.append((round(a,2),x.text))
    tok+=[(t,ts-.3+a) for t,ts in zip(x.tokens,x.timestamps)]
json.dump(dict(tok=tok,sil=S,dur=len(y)/sr),open('../el/asr.json','w'))
for t in txt:print(*t)
print('pausas',[(round(a,2),round(b-a,2)) for a,b in S])
